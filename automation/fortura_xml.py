#!/usr/bin/env python3
"""fortura_xml.py — Fortura-Bestellung als Opacc.ORDERS-XML bauen, hochladen, Versandmeldungen (DELVRY) lesen (06.10.2026).

Quelle des Formats: Musterdateien von Fortura (R. Papini, Mail 06.10.2026 14:56) — `dropship/fortura/Opacc_Orders_Template.xml`,
`Opacc_Orders_Muster.xml`, `Opacc_Delvry_Template.xml`. Pflichtfelder laut Template:
  HEADER/DOC_NO (unsere Auftragsnummer) · CUSTOMER/CUST_NO (544341) · DELIVERYADDR/FIRSTNAME, LASTNAME, STREET, ZIP, CITY, EMAIL
  («für DPD-PRO») · POSITIONS/POS/ARTICLE_NO + QUANTITY (je Position). Optional: SHIPMENT (nur «EXPRESS»), DELIVERYDATE,
  HEADER/TEXT (nicht auf dem Lieferschein), COMPANY, EXTRALINE, POS_NO, EAN, POS/TEXT.
Ablage: SYNO.FileStation über https://webtransfer.fortura.ch (Port 443, Zugang /tmp/fortura_env.sh) — Bestellungen nach
/home/ORDERS, Fortura legt Lieferscheine nach /home/DESADV (Format Opacc.DELVRY: ORDER_NO = unsere DOC_NO, TRACKING_NO DPD).

  python3 automation/fortura_xml.py --selbsttest     # baut aus einem Testpaket, prüft gegen das Template (kein Netz)
  python3 automation/fortura_xml.py --liste          # zeigt /home/ORDERS und /home/DESADV (nur lesen)
"""
import datetime as dt
import json, os, re, subprocess, sys, tempfile, time, unicodedata
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
TEMPLATE = os.path.join(REPO, 'dropship', 'fortura', 'Opacc_Orders_Template.xml')
KUNDENNR = '544341'
BASIS = 'https://webtransfer.fortura.ch'
PFLICHT_ADR = ('FIRSTNAME', 'LASTNAME', 'STREET', 'ZIP', 'CITY', 'EMAIL')
ARTNR = r'[0-9A-Z][0-9A-Z.\-]{2,19}'      # Feed 13.10.: 59774, 90404-2, BO01520, CK-404, OR47166.01, 042156 (20'198 ArtNr, 0 klein → «fortura-x» bleibt unplausibel)
FEED = '/tmp/fortura_feed.csv'

# ── ZEITBUDGET (08.12.2026, Prüfer F4): ALLE Zeitgrenzen der Fortura-Kette an EINER Stelle ─────────────────────────────────────
# Vorher: Aufrufer `timeout 120`, Feed-Abruf bis 80 s, jeder curl-Aufruf bis 120 s, Upload 300 s — ein einziger hängender Schritt frass das ganze
# Budget, ein Kill nach dem Senden hinterliess «xml-unterwegs». Jetzt: Summe des längsten gesunden Pfads «ein Upload» < ZEIT_ENGINE (Test),
# gemessen gesund: Feed 17 s, Login + Listen zusammen 4 s. engine_keepalive.sh trägt dieselbe Zahl (`timeout 240`, per Test gegen diese Konstante geprüft).
ZEIT_ENGINE = 240        # Sekunden, Gesamtlauf der Engine (engine_keepalive.sh: timeout 240)
ZEIT_FEED = 30           # frischer Feed (engine.frischer_feed: Prozessgruppen-Kill nach so vielen Sekunden; Rückfall = plausibler Tages-Feed)
ZEIT_UPLOAD = 60         # ein XML-Upload (curl --max-time)
ZEIT_ABFRAGE = 20        # Login, Liste, Abmelden (je Aufruf)
ZEIT_DOWNLOAD = 15       # ein Lieferschein (kleine XML-Datei, ~0,5 KB)
# ZEIT_PUSH (Nachbesserung Runde 1, Prüfer-Mangel «Push-Wartezeit unbegrenzt»): ALLE Handy-Meldungen eines Laufs zusammen, in Engine und Wache je EIN Budget. betreiber_push.senden macht
# 3 Versuche mit je 20 s Zeitgrenze und 3+6+9 s Pause (18 s bei sofortigem Fehler, 78 s bei Zeitüberschreitung — JE Meldung): vier hängende Schlüssel rissen den Lauf durch `timeout 240`.
# Jetzt läuft der Versand zuletzt (nach Ledger, Ausgabe und Lauf-Stempel), in einem eigenen Prozess, der nach ZEIT_PUSH hart beendet wird, und nach dem ersten Fehlschlag wird der Rest des
# Laufs übersprungen. Er gehört darum NICHT in die Summe des längsten gesunden Arbeitspfads unten — er kann die Arbeit nie verkürzen (der Aufrufer-Timeout trifft höchstens noch das Senden).
ZEIT_PUSH = 20
# Wartezeit einer Bestellung, bevor die Engine den Betreiber auf dem Handy warnt (Minuten): «bereit»/«xml-unterwegs» länger als das = hängt
PUSH_HAENGT_MIN = 45
# Wiederholung eines UNKLAREN Uploads (Antwort unlesbar/Zeitüberschreitung NACH dem Senden): höchstens EINMAL, nur wenn die Datei im Ordner FEHLT und der
# unklare Versuch mindestens MIN_ALTER und höchstens FENSTER Minuten her ist (davor könnte ein langsamer Server die erste Datei erst NACH unserem Abbruch bei 60 s ablegen — Doppelbestellung;
# danach kann Fortura die Datei längst abgeholt haben → nie blind ein zweites Mal senden). Die Ledger-Uhr ist minutengenau.
UPLOAD_WIEDERHOLEN_MAX_VERSUCHE = 2
UPLOAD_WIEDERHOLEN_MIN_ALTER_MIN = 10
UPLOAD_WIEDERHOLEN_FENSTER_MIN = 60


def _t(x):
    return escape(str(x or '').strip())


# ── ZEICHEN (08.12.2026, Prüfer F8): Forturas System (Opacc, DPD-Etikett; der Feed ist cp1252) bekommt nur Latin-1-Zeichen ───────────
# Vorher ging ein Emoji im Namen als UTF-8 durch (Prüfer, 13 Randfälle offline) — auf dem Etikett wäre «?» oder Müll gelandet. Jetzt: ein Zeichen
# ausserhalb Latin-1 (oder ein Steuerzeichen) BLOCKIERT die Bestellung mit Feld und Zeichen (kein stilles Ersetzen durch «?»); sie bleibt «bereit», die Zeile
# nennt es, der Push meldet es nach 45 min. Einzige Ausnahme, bewusst und mit Hinweis in der Meldung: die typografischen Satzzeichen, die iPhone/Mac
# selbst erzeugen («l’Orée», «Müller – Söhne», «O’Brien») — sie haben eine eindeutige ASCII-Entsprechung und würden sonst jede 30. Bestellung von Hand halten.
_TYPOGRAFIE = {}
for _z in '‘’‚‛ʼ′':
    _TYPOGRAFIE[_z] = "'"
for _z in '“”„‟″':
    _TYPOGRAFIE[_z] = '"'
for _z in '‐‑‒–—―−':
    _TYPOGRAFIE[_z] = '-'
_TYPOGRAFIE['…'] = '...'
_LEERRAUM = '               　\t\n\r'      # alle Arten Leerraum → ein Leerzeichen (still: kein Inhalt)
_UNSICHTBAR = '­​‌‍‎‏⁠﻿'         # Weichtrennung, Nullbreiten-Zeichen, Richtungsmarken: unsichtbar → entfernt (mit Hinweis)


def feld_normalisieren(wert):
    """→ (text, ersetzt). NFC (macOS tippt «é» zerlegt), typografische Satzzeichen → ASCII, Nullbreiten-Zeichen raus, Leerraum zu einem Leerzeichen; ersetzt = Liste
    «’→'» / «U+200B entfernt» der tatsächlich geänderten Zeichen (für die Meldung). Alles andere bleibt unverändert und wird von zeichen_fehler() geprüft."""
    s = unicodedata.normalize('NFC', str(wert or ''))
    out, ersetzt = [], []
    for ch in s:
        if ch in _LEERRAUM:
            out.append(' ')
        elif ch in _UNSICHTBAR:
            out.append('')
            h = f'U+{ord(ch):04X} entfernt'
            if h not in ersetzt:
                ersetzt.append(h)
        elif ch in _TYPOGRAFIE:
            out.append(_TYPOGRAFIE[ch])
            h = f'{ch}→{_TYPOGRAFIE[ch]}'
            if h not in ersetzt:
                ersetzt.append(h)
        else:
            out.append(ch)
    return re.sub(r' {2,}', ' ', ''.join(out)).strip(), ersetzt


def zeichen_fehler(feld, text):
    """Nicht darstellbare Zeichen in einem schon normalisierten Text → Liste von Fehlertexten (leer = alles in Ordnung): Latin-1 und druckbar."""
    schlecht = []
    for ch in text:
        if (ord(ch) > 0xFF or not ch.isprintable()) and ch not in schlecht:
            schlecht.append(ch)
    if not schlecht:
        return []
    zeigen = ', '.join((f'«{c}» (U+{ord(c):04X})' if c.isprintable() else f'U+{ord(c):04X}') for c in schlecht[:3])
    return [f'{feld}: Zeichen {zeigen} nicht darstellbar (Latin-1) — in Shopify bereinigen']


_HAUSNUMMER = re.compile(r'\d{1,3} ?[A-Za-z]?(?: ?[-/] ?\d{1,3} ?[A-Za-z]?)?')     # «30», «12a», «4-6», «7 b» (höchstens dreistellig: «8000» ist eine PLZ, keine Hausnummer)
_ENDET_AUF_NUMMER = re.compile(r'\d+ ?[A-Za-z]?$')


def strasse_und_zusatz(adresse1, adresse2):
    """→ (STREET, EXTRALINE). 08.12.2026 (#1059; gemessen: 5 von 49 Bestellungen seit 01.08. = 10 %): Kundinnen schreiben die Hausnummer ALLEIN in «Adresse 2». Die Vorlage verlangt in STREET
    «Strasse + Nr.»; ohne Zusammenführen bekäme DPD «Strasse» ohne Nummer und eine Zusatzzeile «30». Zusammengeführt wird NUR, wenn Zeile 2 eine reine Hausnummer ist (1–3 Ziffern, optional
    ein Buchstabe oder ein Bereich) UND Zeile 1 nicht schon auf eine Nummer endet («Weg 12» + «3» = Wohnung 3 bleibt Zusatz). Alles andere bleibt unverändert, auch None."""
    n1, n2 = feld_normalisieren(adresse1)[0], feld_normalisieren(adresse2)[0]
    if n1 and n2 and _HAUSNUMMER.fullmatch(n2) and not _ENDET_AUF_NUMMER.search(n1):
        return f'{adresse1} {adresse2}', ''
    return adresse1, adresse2


def _adress_felder(adresse, email):
    a = adresse or {}
    vor, nach = (a.get('firstName') or '').strip(), (a.get('lastName') or '').strip()
    if not (vor and nach) and a.get('name'):
        teile = a['name'].strip().split()
        vor, nach = vor or ' '.join(teile[:-1]) or teile[0], nach or teile[-1]
    strasse, zusatz = strasse_und_zusatz(a.get('address1'), a.get('address2'))
    return {'COMPANY': a.get('company'), 'FIRSTNAME': vor, 'LASTNAME': nach, 'EXTRALINE': zusatz,
            'STREET': strasse, 'ZIP': a.get('zip'), 'CITY': a.get('city'), 'EMAIL': email}


def zeichen_hinweise(adresse, email):
    """Welche Satzzeichen hat feld_normalisieren() in dieser Adresse geändert? → [«STREET: ’→'»] (leer = nichts). Die Engine hängt es an die Erfolgsmeldung."""
    out = []
    for k, v in _adress_felder(adresse, email).items():
        _, e = feld_normalisieren(v)
        out += [f'{k}: {x}' for x in e]
    return out


LI_TEXT = 'Lieferung nach LI nicht über Fortura-Tagesversand zugesagt'


def bau_orders_xml(nr, adresse, email, positionen, text=''):
    """adresse: Shopify shippingAddress (firstName,lastName,company,address1,address2,zip,city,countryCodeV2);
    positionen: [{'artnr','ean','menge'}]. Gibt (xml_text, fehlerliste) zurück — bei Fehlern NICHT hochladen."""
    a = adresse or {}
    fehler_zeichen = []
    felder = {}
    for k, v in _adress_felder(adresse, email).items():
        felder[k] = feld_normalisieren(v)[0]
        fehler_zeichen += zeichen_fehler(k, felder[k])
    text_n = feld_normalisieren(text)[0]
    fehler_zeichen += zeichen_fehler('HEADER/TEXT', text_n)
    fehler = [f'{k} fehlt' for k in PFLICHT_ADR if not str(felder.get(k) or '').strip()]
    land = str(a.get('countryCodeV2') or 'CH').strip().upper()
    if land == 'LI':
        # 08.12.2026 (Prüfer F8): das Fortura-Format hat KEIN Länderfeld; ob DPD ab Forturas Tagesversand nach LI geht, ist nicht zugesagt (Mail an Fortura offen).
        # Nie blind hochladen: die Bestellung wird gehalten und gemeldet (Engine: eigene Zeile + Push).
        fehler.append(LI_TEXT)
    elif land != 'CH':
        fehler.append(f"Lieferland {a.get('countryCodeV2')} ≠ CH")
    if not positionen:
        fehler.append('keine Positionen')
    eans = []
    for p in positionen:
        # 13.10.2026 (Trockenlauf): hier stand `\d{3,8}` — 2'442 von 4'003 aktiven Fortura-Varianten (Kostüm-Grössen «90404-2»,
        # «BO01520», «CK9999M», «PC28601» …) wären als «unplausibel» NIE per XML gegangen. Form wie im Feed (Spalte ArtNr).
        if not re.fullmatch(ARTNR, str(p.get('artnr') or '')):
            fehler.append(f"Artikelnummer «{p.get('artnr')}» unplausibel")
        if not (isinstance(p.get('menge'), int) and p['menge'] > 0):
            fehler.append(f"Menge «{p.get('menge')}» unplausibel")
        # 13.10.2026: Internet_VE > 1 = der Shop verkauft das Bündel (Draculagebiss «10 Stück»), VP1 ist ein STÜCKpreis. Ob
        # QUANTITY in Stück oder in VE zählt, sagt das Template nicht → bis Fortura es bestätigt: kein Raten, Portal-Weg.
        # 13.10.2026 Nachtrag (N4): «ve» vorhanden, aber None = Feed fehlt oder Artikel nicht im Feed → VE unprüfbar → kein XML.
        if 've' in p and p['ve'] is None:
            fehler.append(f"Artikel {p.get('artnr')}: VE unbekannt (Feed {FEED} fehlt oder Artikel nicht im Feed)")
        elif (p.get('ve') or 1) > 1:
            fehler.append(f"Artikel {p.get('artnr')} hat VE {p['ve']} — QUANTITY Stück oder VE? bei Fortura klären")
        ean, _ = feld_normalisieren(p.get('ean'))
        fehler_zeichen += zeichen_fehler('EAN', ean)
        eans.append(ean)
    adr = '\n'.join(f'\t\t\t<{k}>{_t(v)}</{k}>' for k, v in felder.items())
    pos = '\n'.join(
        f'\t\t\t<POS>\n\t\t\t\t<POS_NO>{(i + 1) * 10}</POS_NO>\n\t\t\t\t<ARTICLE_NO>{_t(p["artnr"])}</ARTICLE_NO>\n'
        f'\t\t\t\t<EAN>{_t(eans[i])}</EAN>\n\t\t\t\t<QUANTITY>{int(p["menge"])}</QUANTITY>\n\t\t\t\t<TEXT></TEXT>\n\t\t\t</POS>'
        for i, p in enumerate(positionen))
    x = ('<?xml version="1.0" encoding="UTF-8"?>\n<Opacc.ORDERS>\n\t<DOC>\n\t\t<HEADER>\n'
         f'\t\t\t<DOC_NO>{_t(nr)}</DOC_NO>\n\t\t\t<SHIPMENT></SHIPMENT>\n\t\t\t<DELIVERYDATE></DELIVERYDATE>\n'
         f'\t\t\t<TEXT>{_t(text_n)}</TEXT>\n\t\t</HEADER>\n\t\t<CUSTOMER>\n\t\t\t<CUST_NO>{KUNDENNR}</CUST_NO>\n\t\t</CUSTOMER>\n'
         f'\t\t<DELIVERYADDR>\n{adr}\n\t\t</DELIVERYADDR>\n\t\t<POSITIONS>\n{pos}\n\t\t</POSITIONS>\n\t</DOC>\n</Opacc.ORDERS>\n')
    fehler += fehler_zeichen
    fehler += gegen_template(x)
    return x, fehler


def _pfade(el, p=''):
    out = set()
    for c in el:
        q = f'{p}/{c.tag}'
        out.add(q); out |= _pfade(c, q)
    return out


def gegen_template(xml_text):
    """Jeder Pfad im Ergebnis muss im Fortura-Template vorkommen und umgekehrt (gleiches Gerüst)."""
    try:
        neu = ET.fromstring(xml_text.encode('utf-8'))
    except ET.ParseError as e:
        return [f'XML ungültig: {e}']
    tpl = ET.parse(TEMPLATE).getroot()
    if neu.tag != tpl.tag:
        return [f'Wurzel {neu.tag} ≠ {tpl.tag}']
    a, b = _pfade(neu), _pfade(tpl)
    return [f'Pfad fehlt: {x}' for x in sorted(b - a)] + [f'Pfad fremd: {x}' for x in sorted(a - b)]


# ── SYNO.FileStation ────────────────────────────────────────────────────────────────────────────────────────────────────
class ForturaFehler(RuntimeError):
    """Basisklasse der Fehler dieses Moduls (ein RuntimeError mit lesbarem Text, wie bisher)."""


class CurlFehler(ForturaFehler):
    """curl selbst ist gescheitert (Exit ≠ 0). Text wie bisher «curl N: …»; code = Exit-Code."""
    def __init__(self, code, text):
        super().__init__(f'curl {code}: {text}')
        self.code = code


class LoginFehler(ForturaFehler):
    """Der Server hat LESBAR geantwortet, nimmt den Login aber nicht an (oder die Antwort ist unlesbar).
    art: 'abgelehnt' (falsches Konto/Passwort …) · 'gesperrt' (407: unsere IP wegen Fehlversuchen gesperrt) · 'unklar' (anderer Code/Wartungsseite).
    marke=True: es wurde GAR NICHT angefragt — dieselben Zugangsdaten sind seit `seit` (UTC) als abgelehnt/gesperrt gemerkt, ein neuer Versuch erst `bis` (oder mit anderen Zugangsdaten)."""
    marke, seit, bis = False, None, None

    def __init__(self, text, art, code=None):
        super().__init__(text)
        self.art, self.code = art, code


class UploadFehler(ForturaFehler):
    """Ein Upload ist gescheitert. gesendet=False: nachweislich NICHTS angekommen (Verbindung/TLS nicht aufgebaut oder der Server hat mit einem
    lesbaren JSON-Fehler geantwortet, z. B. Synology 119 «SID nicht gefunden»). gesendet=True: die Datei KÖNNTE angekommen sein (Zeitüberschreitung,
    Abbruch, unlesbare Antwort NACH dem Senden) — dann nie blind ein zweites Mal hochladen (Doppelbestellung = doppelte Ware)."""
    def __init__(self, text, gesendet):
        super().__init__(text)
        self.gesendet = gesendet


# curl-Exit-Codes, bei denen die Anfrage NIE beim Server ankam: 5/6 Proxy/Host nicht auflösbar, 7 Verbindung abgelehnt, 35 TLS-Aufbau gescheitert
# (03.12. ClientHello → RST). Alles andere (28 Zeitüberschreitung, 52 leere Antwort, 55/56 Senden/Empfangen abgebrochen, 18 …) = unklar.
CURL_VOR_DEM_SENDEN = (5, 6, 7, 35)


def upload_klasse(e):
    """→ 'nicht-gesendet' | 'unklar'. Für jede Ausnahme eines Uploads: typisiert (UploadFehler/CurlFehler) oder, für Attrappen und Alt-Code,
    am Text «curl N:». Alles Unbekannte ist 'unklar' (die sichere Richtung: dann wird nie automatisch blind wiederholt)."""
    if isinstance(e, UploadFehler):
        return 'unklar' if e.gesendet else 'nicht-gesendet'
    code = e.code if isinstance(e, CurlFehler) else None
    if code is None:
        m = re.match(r'curl (\d+):', str(e))
        code = int(m.group(1)) if m else None
    return 'nicht-gesendet' if code in CURL_VOR_DEM_SENDEN else 'unklar'


def login_art(e):
    """→ 'weg' (Zugangsdatei fehlt/unvollständig) · 'abgelehnt' · 'gesperrt' · 'unklar' · 'netz' (Server/Verbindung). Auch für Attrappen-Ausnahmen (Text «FORTURA-ZUGANG …»)."""
    if isinstance(e, LoginFehler):
        return e.art
    return 'weg' if str(e).startswith('FORTURA-ZUGANG') else 'netz'


def _fz():
    # 08.12.2026: EIN Leser/Schreiber für den Zugang (automation/fortura_zugang.py, shlex statt Regex)
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    import fortura_zugang
    return fortura_zugang


def _zugang():
    # 08.12.2026: EIN Leser für den Zugang (automation/fortura_zugang.py, shlex statt Regex): ein Passwort mit « ! $ ' » kam mit der
    # alten Regex samt Rückstrichen an und wurde von Fortura abgelehnt. «Datei fehlt» nennt dort auch den Weg zur Wiederherstellung.
    return _fz().lesen()


def _curl(args, timeout=ZEIT_ABFRAGE, roh=False, eingabe=None):
    # roh=True → Bytes. 13.10.2026: Fortura liefert den Feed in cp1252; ein DELVRY in ISO-8859-1 mit «ä» hätte text=True mit
    # UnicodeDecodeError abgebrochen (ganzer Stufe-2-Lauf ⚠️, kein Tracking). Bytes gibt ET.fromstring selbst die Kodierung.
    # eingabe = Text für die Standardeingabe (`-K -` liest die curl-Konfiguration von dort): 08.12.2026 (Prüfer F7) — ein Passwort steht so nie in der
    # Prozessliste (`ps`/`/proc/<pid>/cmdline`). TLS-Prüfung bleibt aus (`-k`, Sandkasten-Proxy, bewusst unverändert; vermerkt in FORTURA-BAU-0812.md).
    try:
        r = subprocess.run(['curl', '-sS', '-k', '--max-time', str(timeout)] + args, capture_output=True, text=not roh,
                           input=(eingabe.encode('utf-8') if (roh and isinstance(eingabe, str)) else eingabe), timeout=timeout + 15)
    except subprocess.TimeoutExpired:
        raise CurlFehler(28, 'Prozess hing über die Zeitgrenze hinaus (abgebrochen)')
    if r.returncode:
        err = r.stderr if not roh else r.stderr.decode('utf-8', 'replace')
        raise CurlFehler(r.returncode, err[:160])
    return r.stdout


def anmelden():
    u, p = _zugang()
    fz = _fz()
    # 08.12.2026 (Prüfer-Nachbesserung Mangel 5): ein abgelehntes/gesperrtes Login wird für DIESE Zugangsdaten gemerkt (fortura_zugang.login_sperre) — die Engine meldet sich damit nicht in jedem Lauf
    # (alle 20–23 Min) erneut an: 70 Fehlversuche am Tag lassen die Synology die IP selbst sperren (Code 407) und verlängern die Wiederherstellung. Neuer Versuch: andere Zugangsdaten oder nach 6 h.
    urteil = fz.login_sperre(u, p)
    if urteil:
        art, seit = urteil
        e = LoginFehler(f'nicht erneut angemeldet (Marke {seit:%d.%m. %H:%M} UTC, gleiche Zugangsdaten, {fz.LOGIN_SPERRE_STUNDEN} h)', art, None)
        e.marke, e.seit, e.bis = True, seit, seit + dt.timedelta(hours=fz.LOGIN_SPERRE_STUNDEN)
        raise e
    antwort = _curl(['-K', '-'], ZEIT_ABFRAGE, eingabe=fz._login_config(BASIS, u, p))    # 08.12.2026 F7: Konfiguration über die Standardeingabe, Passwort nie in argv
    try:
        d = json.loads(antwort)
    except ValueError:
        raise LoginFehler('Fortura-Login: Antwort kein JSON (Wartungs-/Fehlerseite?)', 'unklar')
    if not isinstance(d, dict) or not d.get('success'):
        code = ((d.get('error') or {}).get('code') if isinstance(d, dict) and isinstance(d.get('error'), dict) else None)
        art = 'gesperrt' if code == 407 else ('abgelehnt' if code in fz.ABGELEHNT_CODES else 'unklar')
        if art in ('abgelehnt', 'gesperrt'):
            fz.login_sperre_setzen(u, p, art)          # nur ein ENDGÜLTIGES Urteil; 'unklar' (Wartungsseite, anderer Code) und Netzfehler setzen nie eine Marke
        raise LoginFehler(f'Fortura-Login: {d.get("error") if isinstance(d, dict) else "unerwartete Antwort"}', art, code)
    sid = (d.get('data') or {}).get('sid')
    if not sid:
        raise LoginFehler('Fortura-Login: ohne Sitzungs-ID beantwortet', 'unklar')
    fz.login_sperre_loeschen()                          # angenommen: jede alte Marke ist hinfällig
    return sid


def abmelden(sid):
    try:
        _curl([f'{BASIS}/webapi/entry.cgi?api=SYNO.API.Auth&version=1&method=logout&session=FileStation&_sid={sid}'], ZEIT_ABFRAGE)
    except Exception:
        pass


def liste(sid, ordner):
    d = json.loads(_curl(['-G', f'{BASIS}/webapi/entry.cgi', '--data-urlencode', 'api=SYNO.FileStation.List',
                          '--data-urlencode', 'version=2', '--data-urlencode', 'method=list', '--data-urlencode', f'folder_path={ordner}',
                          '--data-urlencode', '_sid=' + sid], ZEIT_ABFRAGE))
    if not d.get('success'):
        raise RuntimeError(f'Liste {ordner}: {d.get("error")}')
    return [f['name'] for f in d['data']['files'] if not f['isdir']]


ORDNER_MARGE_S = 300     # Sicherheitsabstand (Sekunden) zwischen unserer Uhr und der des Fortura-Servers beim Vergleich der Ordner-Änderungszeit


def ordner_geaendert(sid, ordner):
    """Zeitpunkt (Unix-Sekunden, Uhr des Fortura-Servers) der letzten Änderung des Ordners SELBST — kommt eine Datei dazu oder wird eine abgeholt/gelöscht, bewegt er sich.
    Gemessen 08.12.2026 am echten Server: /home/ORDERS stand auf 28.10.2026 07:05:01 MEZ — 7 h 09 min nach unserem Upload von #1031 (23:56), dem Zeitpunkt, an dem Fortura die Datei
    abgeholt hat; der Server-Zeitstempel einer Datei stimmte auf die Sekunde mit dem Dateinamen von Fortura überein. None = nicht lesbar (dann gilt: keine Wiederholung)."""
    eltern, _, name = ordner.rstrip('/').rpartition('/')
    d = json.loads(_curl(['-G', f'{BASIS}/webapi/entry.cgi', '--data-urlencode', 'api=SYNO.FileStation.List',
                          '--data-urlencode', 'version=2', '--data-urlencode', 'method=list', '--data-urlencode', f'folder_path={eltern or "/"}',
                          '--data-urlencode', 'additional=["time"]', '--data-urlencode', '_sid=' + sid], ZEIT_ABFRAGE))
    if not d.get('success'):
        return None
    for f in d['data']['files']:
        if f.get('isdir') and f.get('name') == name:
            try:
                return int(((f.get('additional') or {}).get('time') or {})['mtime'])
            except (KeyError, TypeError, ValueError):
                return None
    return None


def hochladen(sid, ordner, name, inhalt):
    """Lädt eine XML-Datei hoch (overwrite=false). Wirft UploadFehler: gesendet=False = nachweislich nichts angekommen (→ die Engine setzt die Bestellung auf
    «bereit» zurück), gesendet=True = unklar (→ «xml-unterwegs», nächster Lauf prüft den Ordner)."""
    with tempfile.TemporaryDirectory() as td:
        pfad = os.path.join(td, name)
        with open(pfad, 'w', encoding='utf-8') as f:
            f.write(inhalt)
        try:
            roh = _curl(['-X', 'POST', f'{BASIS}/webapi/entry.cgi?api=SYNO.FileStation.Upload&version=2&method=upload&_sid={sid}',
                         '-F', f'path={ordner}', '-F', 'create_parents=false', '-F', 'overwrite=false',
                         '-F', f'file=@{pfad};filename={name};type=application/xml'], ZEIT_UPLOAD)
        except CurlFehler as e:
            raise UploadFehler(str(e), gesendet=e.code not in CURL_VOR_DEM_SENDEN)
    try:
        d = json.loads(roh)
    except ValueError:
        raise UploadFehler(f'Upload {name}: Antwort unlesbar ({str(roh)[:40]!r}) — Datei könnte angekommen sein', gesendet=True)
    if not isinstance(d, dict):
        raise UploadFehler(f'Upload {name}: unerwartete Antwort — Datei könnte angekommen sein', gesendet=True)
    if not d.get('success'):
        raise UploadFehler(f'Upload {name}: {d.get("error")}', gesendet=False)
    return True


def herunterladen(sid, pfad):
    return _curl(['-G', f'{BASIS}/webapi/entry.cgi', '--data-urlencode', 'api=SYNO.FileStation.Download',
                  '--data-urlencode', 'version=2', '--data-urlencode', 'method=download', '--data-urlencode', f'path={pfad}',
                  '--data-urlencode', 'mode=download', '--data-urlencode', '_sid=' + sid], ZEIT_DOWNLOAD, roh=True)


def norm_artnr(a):
    """13.10.2026 Nachtrag (N2): Vergleichsform einer Fortura-Artikelnummer — ohne Leerraum, gross, ohne führende Nullen
    («042156» = «42156», « 93583 » = «93583»). Nur zum VERGLEICHEN; ins XML geht immer die Nummer wie im Feed."""
    return re.sub(r'\s+', '', str(a or '')).upper().lstrip('0') or '0'


def werktag_stunden(von, bis):
    """20.10.2026 (Härtung 6): Stunden zwischen zwei Zeitpunkten OHNE Samstag/Sonntag (UTC-Kalendertage; Fortura arbeitet Mo–Fr). Beide
    Zeitpunkte mit Zeitzone (oder beide ohne). Eine Freitag-Abend-Bestellung soll nicht am Samstag «seit 24 h ohne Lieferschein» melden."""
    import datetime as _dt
    if bis <= von:
        return 0.0
    gesamt, t = 0.0, von
    while t < bis:
        naechster_tag = (t + _dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        ende = min(bis, naechster_tag)
        if t.weekday() < 5:
            gesamt += (ende - t).total_seconds() / 3600
        t = ende
    return gesamt


# ── «KEIN LIEFERSCHEIN»-FRIST (08.12.2026, Prüfer F1/F5) ──────────────────────────────────────────────────────────────────────────
# Normal gilt LIEFERSCHEIN_FRIST_H Werktags-Stunden nach dem Upload (Fortura arbeitet Mo–Fr; #1031 brauchte rund 62 h bis zur Lieferschein-Datei, der Alarm ist also im
# Normalfall eine Rückfrage, kein Fehler). Vor Weihnachten ist jede Stunde knapp: ab 15.12. (Ortszeit Zürich) gelten LIEFERSCHEIN_FRIST_WEIHNACHT_H Werktags-Stunden, und
# am 23.12. um 10:00 Ortszeit ist spätestens Schluss — wer dann noch keinen Lieferschein hat, ist überfällig, auch wenn er erst Minuten vorher hochgeladen wurde.
# Ab 24.12. 00:00 gilt wieder die normale Frist. Konfigurierbar per Umgebung (FORTURA_LIEFERSCHEIN_H / FORTURA_LIEFERSCHEIN_WEIHNACHT_H).
def _zahl_aus_umgebung(name, std):
    try:
        w = float(os.environ.get(name, std))
        return w if w > 0 else float(std)
    except (TypeError, ValueError):
        return float(std)


LIEFERSCHEIN_FRIST_H = _zahl_aus_umgebung('FORTURA_LIEFERSCHEIN_H', 24)
LIEFERSCHEIN_FRIST_WEIHNACHT_H = _zahl_aus_umgebung('FORTURA_LIEFERSCHEIN_WEIHNACHT_H', 12)
WEIHNACHT_AB = (12, 15)                  # (Monat, Tag), 00:00 Ortszeit
WEIHNACHT_SPAETESTENS = (12, 23, 10)     # (Monat, Tag, Stunde), Ortszeit: bis dahin muss der Lieferschein da sein
WEIHNACHT_BIS = (12, 24)                 # (Monat, Tag), 00:00 Ortszeit: ab da wieder die normale Frist


def ortszeit(t):
    """Zeitpunkt mit Zeitzone → Europe/Zurich. Ohne Zeitzonen-Datenbank: fester Winteroffset +01:00 (die Weihnachtsfrist liegt im Dezember, da stimmt er)."""
    try:
        import zoneinfo
        return t.astimezone(zoneinfo.ZoneInfo('Europe/Zurich'))
    except Exception:
        return t.astimezone(dt.timezone(dt.timedelta(hours=1)))


def lieferschein_ueberfaellig(t0, jetzt):
    """Ist ein hochgeladener Auftrag ohne Lieferschein überfällig? t0 = Upload-Zeitpunkt, jetzt = Prüfzeitpunkt (beide mit Zeitzone).
    → (überfällig, Begründung/Fristtext)."""
    lokal = ortszeit(jetzt)
    tz = lokal.tzinfo
    j = lokal.year
    beginn = dt.datetime(j, WEIHNACHT_AB[0], WEIHNACHT_AB[1], tzinfo=tz)
    ende = dt.datetime(j, WEIHNACHT_BIS[0], WEIHNACHT_BIS[1], tzinfo=tz)
    stunden = werktag_stunden(t0, jetzt)
    if beginn <= lokal < ende:
        frist = dt.datetime(j, WEIHNACHT_SPAETESTENS[0], WEIHNACHT_SPAETESTENS[1], WEIHNACHT_SPAETESTENS[2], tzinfo=tz)
        if stunden > LIEFERSCHEIN_FRIST_WEIHNACHT_H:
            return True, f'Weihnachtsfrist {LIEFERSCHEIN_FRIST_WEIHNACHT_H:g} Werktags-Std. überschritten'
        if lokal >= frist and ortszeit(t0) < frist:
            return True, f'Weihnachtsfrist: bis {frist:%d.%m. %H:%M} Uhr kein Lieferschein'
        return False, f'Weihnachtsfrist {LIEFERSCHEIN_FRIST_WEIHNACHT_H:g} Werktags-Std., spätestens {frist:%d.%m. %H:%M} Uhr'
    if stunden > LIEFERSCHEIN_FRIST_H:
        return True, f'Frist {LIEFERSCHEIN_FRIST_H:g} Werktags-Std. überschritten'
    return False, f'Frist {LIEFERSCHEIN_FRIST_H:g} Werktags-Std.'


def ve_aus_feed(artnrs, pfad=None):
    """{artnr: Internet_VE} aus dem täglichen Feed (cp1252, «|»). Artikel, die im Feed fehlen, fehlen auch im Ergebnis.
    13.10.2026 Nachtrag (N4): Feed fehlt/unlesbar → None (früher {} = keine VE-Sperre, fail-open). Aufrufer: None → kein XML."""
    import csv
    pfad = pfad or FEED                       # zur Laufzeit lesen (Selbsttest der Engine biegt FEED um)
    exakt, locker, gesucht = {}, {}, {norm_artnr(a): a for a in artnrs}
    try:
        with open(pfad, encoding='cp1252', newline='') as f:
            r = csv.reader(f, delimiter='|'); kopf = next(r); a, v = kopf.index('ArtNr'), kopf.index('Internet_VE')
            for z in r:
                if len(z) > v and norm_artnr(z[a]) in gesucht:
                    ziel = gesucht[norm_artnr(z[a])]
                    try:
                        ve = max(1, round(float(z[v].replace(',', '.') or 1)))
                    except ValueError:
                        ve = 1
                    if z[a].strip() == str(ziel).strip():
                        exakt[ziel] = ve                          # 20.10.2026: Treffer auf die EXAKTE Nummer schlägt jeden normalisierten
                    else:
                        locker[ziel] = max(locker.get(ziel, 1), ve)    # mehrere lockere Treffer (0123/123): die grössere VE gilt (Bündel nie unterschätzen)
    except (OSError, ValueError, StopIteration, UnicodeDecodeError):
        return None
    return {**locker, **exakt}


def bestand_aus_feed(artnrs, pfad=None):
    """{artnr: Lagerbestand Fortura} aus dem Feed (cp1252, «|»); Artikel, die im Feed fehlen, fehlen auch im Ergebnis.
    20.10.2026 (Bestellung #1027): NUR die Spalte «Lagerbestand Fortura» — «Lagerbestand Total» enthält den Bazar-Bestand (Fortura-
    eigener Laden), den Fortura nicht ausliefert (Schwingerhose: Bazar 2 / Fortura 0 / Total 2 → Storno «nicht mehr an Lager»).
    Feed fehlt/unlesbar oder Spalte fehlt → None (fail-closed, nie Rückfall auf Total)."""
    import csv
    pfad = pfad or FEED
    exakt, locker, gesucht = {}, {}, {norm_artnr(a): a for a in artnrs}
    try:
        with open(pfad, encoding='cp1252', newline='') as f:
            r = csv.reader(f, delimiter='|'); kopf = next(r)
            a, b = kopf.index('ArtNr'), kopf.index('Lagerbestand Fortura')
            for z in r:
                if len(z) > b and norm_artnr(z[a]) in gesucht:
                    zahl = menge_zahl(z[b])
                    zahl = zahl if zahl is not None else 0         # unlesbar = 0 (sichere Richtung)
                    ziel = gesucht[norm_artnr(z[a])]
                    if z[a].strip() == str(ziel).strip():
                        exakt[ziel] = zahl                         # 20.10.2026: exakte Nummer schlägt jeden normalisierten Treffer
                    else:
                        locker[ziel] = min(locker.get(ziel, zahl), zahl)    # mehrere lockere Treffer (0123/123): der kleinere Bestand gilt
    except (OSError, ValueError, StopIteration, UnicodeDecodeError):
        return None
    return {**locker, **exakt}


def menge_zahl(s):
    """13.10.2026 Nachtrag (N3/O2): Mengenfeld aus dem Lieferschein → int, sonst None (nie Absturz).
    «2», «2.0», «2.000», «2,000» → 2 (ein einzelnes Trennzeichen = Dezimalzeichen: Opacc schreibt Mengen mit Nachkommastellen,
    1000 Stück sind bei Dropship-Einzelbestellungen unplausibel); «1'000» / «1.000,00» / «1,000.00» → 1000 (Tausender eindeutig);
    «2,5», «», «abc» → None."""
    t = re.sub(r"\s+", '', str(s or '')).replace("'", '').replace('’', '')
    if not t:
        return None
    if ',' in t and '.' in t:
        dez = ',' if t.rindex(',') > t.rindex('.') else '.'
        t = t.replace('.' if dez == ',' else ',', '').replace(dez, '.')
    elif t.count(',') + t.count('.') > 1:
        t = t.replace(',', '').replace('.', '')          # 1.234.567 → Tausender
    else:
        t = t.replace(',', '.')
    try:
        from decimal import Decimal, InvalidOperation
        d = Decimal(t)
    except (InvalidOperation, ValueError):
        return None
    return int(d) if d == d.to_integral_value() and d >= 0 else None


def positionen_aus_text(txt):
    """Ledger-Spalte «93583×2, 90654-2×1» → {'93583': 2, '90654-2': 1} (unsere Bestellung, Grundlage des Abgleichs)."""
    out = {}
    for teil in str(txt or '').split(','):
        teil = teil.strip()
        if '×' in teil:
            a, m = teil.rsplit('×', 1)
            out[a.strip()] = out.get(a.strip(), 0) + (menge_zahl(m) or 0)
    return out


def abgleich(bestellt, positionen, ve=None):
    """13.10.2026 Nachtrag (N2/N3): Lieferschein gegen UNSERE Bestellung — nie die Mengen des Lieferscheins gegen sich selbst.
    bestellt: {artnr: menge} (Ledger); positionen: lies_delvry()[i]['positionen'].
    → (geliefert {norm_artnr: menge} NUR für bestellte Artikel, fehlt [«A g/b»], fremd [«…»]).
    fremd = Position mit unbekannter Artikelnummer (Ersatzartikel), unlesbare Menge oder Mehrlieferung → Status «abweichend».
    29.12.2026 (#1059): ve = {artnr: Packungseinheit} aus dem Feed. Wir verkaufen «· 10 Stück» als EINE Einheit, Fortura zählt auf dem Lieferschein je nach Artikel Stück (10)
    oder Einheiten (1; schriftlich bestätigt 09.12.). Beides ist eine volle Lieferung; dazwischen (5 von 10) ist eine Teillieferung. Ohne ve gilt die strenge Regel wie bisher."""
    packung = {norm_artnr(a): int(v) for a, v in (ve or {}).items() if v and int(v) > 1}
    soll = {}
    for a, m in bestellt.items():
        soll[norm_artnr(a)] = (a, soll.get(norm_artnr(a), (a, 0))[1] + m)
    geliefert, fremd = {}, []
    for a, _b, g, text in positionen:
        n, gz = norm_artnr(a), menge_zahl(g)
        if gz is None:
            fremd.append(f"{a or '?'} Menge «{g}» unlesbar"); continue
        if n not in soll:
            if gz > 0:
                fremd.append(f"{a or '?'}×{gz} nicht bestellt{(' (' + text[:40] + ')') if text else ''}")
            continue
        geliefert[n] = geliefert.get(n, 0) + gz
    fehlt = []
    for n, (a, m) in soll.items():
        g = geliefert.get(n, 0)
        if n in packung and g > m:              # in Stück gezählt → in unsere Verkaufseinheiten umrechnen
            stueck = m * packung[n]
            if g <= stueck:
                geliefert[n] = g // packung[n]
                if g < stueck:
                    fehlt.append(f'{a} {g}/{stueck} Stück')
                continue
        if g < m:
            fehlt.append(f'{a} {g}/{m}')
        elif g > m:
            fremd.append(f'{a} {g}/{m} zu viel')
    return geliefert, fehlt, fremd


def _xml_wurzel(roh):
    """13.10.2026 Nachtrag (N1): Forturas Vorlage beginnt mit «<?xml version="1.0"?>» — OHNE Kodierungsangabe. Kommen dann
    cp1252/Latin-1-Bytes (ARTICLE_NAME ist Pflicht und hat Umlaute), lehnt expat die Datei ab: früher still [] = kein Tracking.
    Reihenfolge: (1) Bytes wie deklariert, (2) scheitert das: als UTF-8, sonst cp1252, sonst Latin-1 dekodieren und mit
    überschriebener Kodierung parsen (Deklaration bleibt im Text unverändert). None = wirklich unlesbar."""
    if isinstance(roh, str):
        texte = [roh]
    else:
        try:
            return ET.fromstring(roh)
        except ET.ParseError:
            pass
        texte = []
        for kod in ('utf-8', 'cp1252', 'latin-1'):
            try:
                texte = [roh.decode(kod)]; break
            except UnicodeDecodeError:
                continue
    for t in texte:
        try:
            p = ET.XMLParser(encoding='utf-8')
            p.feed(t.lstrip('\ufeff').encode('utf-8'))
            return p.close()
        except ET.ParseError:
            pass
    return None


def lies_delvry(xml_text):
    """→ [{'order_no','doc_no','datum','tracking':[...],'positionen':[(artnr, bestellt, geliefert, text)]}]"""
    out = []
    w = _xml_wurzel(xml_text)
    if w is None:
        return out          # Aufrufer meldet «Lieferschein unlesbar» (fortura_bestell_engine)
    for doc in w.iter('DOC'):
        h = doc.find('HEADER')
        g = lambda e, k: ((e.findtext(k) if e is not None else '') or '').strip()
        out.append({'order_no': g(h, 'ORDER_NO'), 'doc_no': g(h, 'DOC_NO'), 'datum': g(h, 'DELIVERYDATE'), 'order_datum': g(h, 'ORDER_DATE'),
                    'tracking': [t.text.strip() for t in doc.iter('TRACKING_NO') if (t.text or '').strip()],
                    'positionen': [(g(p, 'ARTICLE_NO'), g(p, 'ORDER_QUANTITY'), g(p, 'DELVRY_QUANTITY'), g(p, 'TEXT'))
                                   for p in doc.iter('POS')]})
    return out


def desadv_fixture(order_no='LX9101', doc_no='700001', order_datum='01.12.26', lieferdatum='04.12.2026', tracking=(),
                   positionen=(('90001', 'Testartikel Kostüm Grösse M', '4000000000001', '1', '1'),), bom=True, deklaration=False):
    """TEST-FIXTURE (08.12.2026, Prüfer F8): ein Lieferschein in der ECHTEN Form von Fortura, gebaut aus erfundenen Teilen — nie echte Nummern, Namen oder Adressen.
    Gemessen am echten Lieferschein vom 30.10.2026 (nur Struktur, keine Werte): Wurzel `Opacc.DESADV` (die Vorlage heisst `Opacc.DELVRY`), UTF-8-BOM, KEINE XML-Deklaration,
    CRLF, `ORDER_DATE` (TT.MM.JJ) neben `DELIVERYDATE` (TT.MM.JJJJ), `TRACKINGLIST` mit EINEM leeren `TRACKING_NO`, je Position POS_NO/ORDER_POS_NO/ARTICLE_NO/ARTICLE_NAME/EAN/
    ORDER_QUANTITY/DELVRY_QUANTITY/TEXT. positionen: [(artnr, name, ean, bestellt, geliefert)]. Rückgabe: Bytes (UTF-8)."""
    trk = ''.join(f'<TRACKING_NO>{t}</TRACKING_NO>\r\n' for t in tracking) or '<TRACKING_NO></TRACKING_NO>\r\n'
    pos = ''.join(f'<POS>\r\n<POS_NO>{i}</POS_NO>\r\n<ORDER_POS_NO>{i * 10}</ORDER_POS_NO>\r\n<ARTICLE_NO>{a}</ARTICLE_NO>\r\n<ARTICLE_NAME>{escape(n)}</ARTICLE_NAME>\r\n'
                  f'<EAN>{e}</EAN>\r\n<ORDER_QUANTITY>{b}</ORDER_QUANTITY>\r\n<DELVRY_QUANTITY>{g}</DELVRY_QUANTITY>\r\n<TEXT></TEXT>\r\n</POS>\r\n'
                  for i, (a, n, e, b, g) in enumerate(positionen, 1))
    text = ((('<?xml version="1.0" encoding="UTF-8"?>\r\n') if deklaration else '') +
            '<Opacc.DESADV>\r\n<DOC>\r\n<HEADER>\r\n'
            f'<DOC_NO>{doc_no}</DOC_NO>\r\n<ORDER_NO>{order_no}</ORDER_NO>\r\n<ORDER_DATE>{order_datum}</ORDER_DATE>\r\n<DELIVERYDATE>{lieferdatum}</DELIVERYDATE>\r\n</HEADER>\r\n'
            f'<TRACKINGLIST>\r\n{trk}</TRACKINGLIST>\r\n<POSITIONS>\r\n{pos}</POSITIONS>\r\n</DOC>\r\n</Opacc.DESADV>\r\n')
    return (b'\xef\xbb\xbf' if bom else b'') + text.encode('utf-8')


def selbsttest():
    adr = {'firstName': 'Anna', 'lastName': 'Müller & Söhne', 'address1': 'Bahnhofstrasse 1', 'address2': '', 'zip': '3000',
           'city': 'Bern', 'countryCodeV2': 'CH', 'company': ''}
    x, f = bau_orders_xml('LX9999', adr, 'test@example.ch', [{'artnr': '20564', 'ean': '194099102445', 'menge': 2}], 'Test')
    assert not f, f
    assert '&amp;' in x and '<CUST_NO>544341</CUST_NO>' in x and '<QUANTITY>2</QUANTITY>' in x
    _, f = bau_orders_xml('LX9999', dict(adr, address1=''), '', [{'artnr': 'fortura-x', 'menge': 0}])
    assert 'STREET fehlt' in f and 'EMAIL fehlt' in f and any('Artikelnummer' in e for e in f) and any('Menge' in e for e in f), f
    _, f = bau_orders_xml('LX9999', dict(adr, countryCodeV2='DE'), 'a@b.ch', [{'artnr': '20564', 'menge': 1}])
    assert any('Lieferland' in e for e in f)
    muster = open(os.path.join(REPO, 'dropship', 'fortura', 'Opacc_Orders_Muster.xml'), encoding='utf-8').read()
    assert gegen_template(muster) == [], gegen_template(muster)
    d = lies_delvry('<?xml version="1.0"?><Opacc.DELVRY><DOC><HEADER><DOC_NO>L1</DOC_NO><ORDER_NO>LX1023</ORDER_NO>'
                    '<DELIVERYDATE>07.10.2026</DELIVERYDATE></HEADER><TRACKINGLIST><TRACKING_NO>0123</TRACKING_NO></TRACKINGLIST>'
                    '<POSITIONS><POS><POS_NO>1</POS_NO><ARTICLE_NO>20564</ARTICLE_NO><ORDER_QUANTITY>2</ORDER_QUANTITY>'
                    '<DELVRY_QUANTITY>2</DELVRY_QUANTITY></POS></POSITIONS></DOC></Opacc.DELVRY>')
    assert d[0]['order_no'] == 'LX1023' and d[0]['tracking'] == ['0123'] and d[0]['positionen'][0][:3] == ('20564', '2', '2')
    # 13.10.2026: Feed-Formen der Artikelnummer, VE-Sperre, DELVRY als ISO-8859-1-Bytes
    for a in ('90404-2', 'BO01520', 'CK-404', 'OR47166.01', '042156', '86727M'):
        _, f = bau_orders_xml('LX9999', adr, 'a@b.ch', [{'artnr': a, 'menge': 1}])
        assert not f, (a, f)
    _, f = bau_orders_xml('LX9999', adr, 'a@b.ch', [{'artnr': '59774', 'menge': 1, 've': 10}])
    assert any('VE 10' in e for e in f), f
    lat = ('<?xml version="1.0" encoding="ISO-8859-1"?><Opacc.DELVRY><DOC><HEADER><ORDER_NO>LX1030</ORDER_NO></HEADER><POSITIONS><POS>'
           '<ARTICLE_NO>94097</ARTICLE_NO><ARTICLE_NAME>Zähne</ARTICLE_NAME><ORDER_QUANTITY>3</ORDER_QUANTITY>'
           '<DELVRY_QUANTITY>3</DELVRY_QUANTITY></POS></POSITIONS></DOC></Opacc.DELVRY>').encode('latin-1')
    assert lies_delvry(lat)[0]['positionen'][0][:3] == ('94097', '3', '3')
    n = 10
    # ── Nachtrag 13.10.2026 (Prüfer N1–N4) ──
    # N1: Forturas Vorlagen-Kopfzeile OHNE Kodierung + cp1252/Latin-1-Bytes (Umlaut, Gedankenstrich) → gelesen, nicht still []
    roh = ('<?xml version="1.0"?>\r\n<Opacc.DELVRY><DOC><HEADER><DOC_NO>LS1</DOC_NO><ORDER_NO>LX1031</ORDER_NO></HEADER>'
           '<TRACKINGLIST><TRACKING_NO>01505012345678</TRACKING_NO></TRACKINGLIST><POSITIONS><POS><ARTICLE_NO>93583</ARTICLE_NO>'
           '<ARTICLE_NAME>Mantel Dracula – Grösse M, Zähne</ARTICLE_NAME><ORDER_QUANTITY>1</ORDER_QUANTITY>'
           '<DELVRY_QUANTITY>1</DELVRY_QUANTITY></POS></POSITIONS></DOC></Opacc.DELVRY>')
    for kod in ('cp1252', 'latin-1'):
        try:
            b = roh.encode(kod)
        except UnicodeEncodeError:
            b = roh.replace('–', '-').encode(kod)
        d = lies_delvry(b)
        assert d and d[0]['order_no'] == 'LX1031' and d[0]['tracking'] == ['01505012345678'], (kod, d); n += 1
    assert lies_delvry(roh.encode('utf-8'))[0]['order_no'] == 'LX1031'; n += 1                         # UTF-8 ohne Angabe
    assert lies_delvry(roh.replace('<?xml version="1.0"?>', '<?xml version="1.0" encoding="ISO-8859-1"?>'))[0]['order_no'] == 'LX1031'
    assert lies_delvry(b'<?xml version="1.0"?><Opacc.DELVRY><DOC>kaputt') == []; n += 2                  # echt kaputt → [] (Engine warnt)
    # N2: Ersatzartikel / führende Nullen / Leerzeichen
    g, fehlt, fremd = abgleich({'042156': 1, '90654-2': 1},
                               [('42156', '1', '1', ''), ('99999', '1', '1', 'Ersatzartikel für 90654-2')])
    assert g == {'42156': 1} and fehlt == ['90654-2 0/1'] and len(fremd) == 1 and '99999×1 nicht bestellt' in fremd[0], (g, fehlt, fremd)
    g, fehlt, fremd = abgleich({'93583': 2}, [(' 093583 ', '2', '2', '')])
    assert g == {'93583': 2} and not fehlt and not fremd, (g, fehlt, fremd); n += 2
    assert positionen_aus_text('93583×2, 90654-2×1') == {'93583': 2, '90654-2': 1}; n += 1
    # N3/O2: Mengenformate numerisch, kein Absturz, kein falscher Teillieferungs-Alarm
    for s, w in (('2', 2), ('2.0', 2), ('2.000', 2), ('2,000', 2), (' 2 ', 2), ("1'000", 1000), ('1.000,00', 1000),
                 ('1,000.00', 1000), ('2,5', None), ('', None), ('abc', None), ('-1', None)):
        assert menge_zahl(s) == w, (s, menge_zahl(s), w)
    for s in ('2', '2.0', '2.000', '2,000'):
        assert abgleich({'93583': 2}, [('93583', s, s, '')]) == ({'93583': 2}, [], []), s
    assert abgleich({'93583': 2}, [('93583', '2', '1,000', '')])[1] == ['93583 1/2']                    # echte Teillieferung bleibt
    assert 'unlesbar' in abgleich({'93583': 2}, [('93583', '2', 'zwei', '')])[2][0]; n += 4
    # N4: Feed fehlt → None → kein XML; Artikel nicht im Feed → None; Feed vorhanden → VE
    assert ve_aus_feed(['93583'], '/nicht/da.csv') is None
    _, f = bau_orders_xml('LX9999', adr, 'a@b.ch', [{'artnr': '93583', 'menge': 1, 've': None}])
    assert any('VE unbekannt' in e for e in f), f
    with tempfile.NamedTemporaryFile('w', encoding='cp1252', suffix='.csv', delete=False) as tf:
        tf.write('Grp|ArtNr|Bez1DE|Internet_VE|\n1|93583|Mantel Dracula|1|\n1|59774|Draculagebiss|10|\n1|042156|Krone|1|\n')
    try:
        assert ve_aus_feed(['93583', '59774', '42156', '11111'], tf.name) == {'93583': 1, '59774': 10, '42156': 1}
    finally:
        os.unlink(tf.name)
    n += 3
    # 08.12.2026: _zugang liest über fortura_zugang (shlex) — Sonderzeichen-Passwort kommt unverändert an, fehlende Datei nennt den Weg
    import fortura_zugang as _fz
    _alt = _fz.PFAD
    with tempfile.TemporaryDirectory() as _td:
        _fz.PFAD = os.path.join(_td, 'env.sh')
        try:
            try:
                _zugang()
                raise AssertionError('fehlende Zugangsdatei nicht gemeldet')
            except RuntimeError as e:
                assert 'FORTURA-ZUGANG WEG' in str(e) and 'WIEDERHERSTELLEN' in str(e), e
            _pw = 'x!y$z ' + "'" + 'q"'
            _fz.schreiben('544341', _pw)
            assert _zugang() == ('544341', _pw), 'Sonderzeichen-Passwort verändert'
        finally:
            _fz.PFAD = _alt
    n += 3
    # ── 08.12.2026 FORTURA-PRÜFER (F4 Fehlerbild · F7 Passwort nie in argv · F8 echte Form) — echtes curl gegen einen lokalen Attrappen-Server auf 127.0.0.1, kein Fremdnetz ──
    def chk(bed, name):
        nonlocal n
        assert bed, name
        n += 1
    import http.server, threading, time, urllib.parse, socket as _so
    import inspect
    _quelle = inspect.getsource
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    import fortura_zugang as _fz_modul
    # F8: Lieferschein in echter Form (aus erfundenen Teilen gebaut)
    lf = desadv_fixture(order_no='LX9101', doc_no='700001', positionen=(('90001', 'Testartikel Kostüm Grösse M', '4000000000001', '1', '1'),))
    chk(lf.startswith(b'\xef\xbb\xbf<Opacc.DESADV>\r\n<DOC>') and b'<?xml' not in lf and b'<TRACKING_NO></TRACKING_NO>' in lf and b'<ORDER_DATE>01.12.26</ORDER_DATE>' in lf,
        'Fixture hat die echte Form: UTF-8-BOM, KEINE Deklaration, Wurzel Opacc.DESADV, ORDER_DATE, leeres TRACKING_NO')
    dd = lies_delvry(lf)
    chk(len(dd) == 1 and dd[0]['order_no'] == 'LX9101' and dd[0]['doc_no'] == '700001' and dd[0]['tracking'] == [] and dd[0]['order_datum'] == '01.12.26'
        and dd[0]['datum'] == '04.12.2026' and dd[0]['positionen'] == [('90001', '1', '1', '')], f'Parser liest den echten Aufbau: {dd}')
    dd2 = lies_delvry(desadv_fixture(tracking=('0150000000001', '0150000000002'), bom=False, deklaration=True))
    chk(dd2[0]['tracking'] == ['0150000000001', '0150000000002'], 'Parser: zwei Trackingnummern, ohne BOM mit Deklaration')
    chk(lies_delvry(desadv_fixture(positionen=(('1', 'a', '1', '2', '1'), ('2', 'b', '2', '1', '1'))))[0]['positionen'][1][:3] == ('2', '1', '1'), 'Parser: zwei Positionen')
    # F8: nicht darstellbare Zeichen blockieren, typografische Satzzeichen werden normalisiert (mit Hinweis), Akzente bleiben
    adr0 = {'firstName': 'Anna', 'lastName': 'Beispiel', 'address1': 'Testweg 1', 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'}
    pos0 = [{'artnr': '90001', 'ean': '4000000000001', 'menge': 1}]
    for feld, wert, zeichen in (('firstName', 'Anna \U0001F600', 'U+1F600'), ('lastName', 'Łukasz', 'U+0141'), ('address1', 'Weg \x01 1', 'U+0001'), ('city', 'Zürich €', 'U+20AC'),
                                ('address1', 'Улица 1', 'U+0423'), ('lastName', 'Smi\u0085th', 'U+0085')):
        x_, f_ = bau_orders_xml('LX9102', dict(adr0, **{feld: wert}), 'a@b.ch', pos0)
        chk(any('nicht darstellbar (Latin-1)' in e and zeichen in e for e in f_), f'Zeichen {zeichen} in {feld} blockiert: {f_}')
    x_, f_ = bau_orders_xml('LX9102', dict(adr0, lastName='Zoë Müller-Rodríguez', city='Genève', address1='Çelik Å-Weg 5 ñ'), 'a@b.ch', pos0)
    chk(not f_, f'Latin-1-Akzente gehen durch: {f_}')
    x_, f_ = bau_orders_xml('LX9102', dict(adr0, address1='Rue de l’Orée – 5 a​', lastName='O’Brien'), 'a@b.ch', pos0)
    chk(not f_ and "Rue de l'Orée - 5 a" in x_ and "O'Brien" in x_, f'typografische Satzzeichen normalisiert: {f_}')
    hw_ = zeichen_hinweise(dict(adr0, address1='l\u2019Or\u00e9e', lastName='X\u200b'), 'a@b.ch')
    chk(hw_ == ['LASTNAME: U+200B entfernt', "STREET: \u2019→'"], f'Hinweise: {hw_}')
    # 08.12.2026 (#1059): Hausnummer allein in «Adresse 2» (5 von 49 Bestellungen seit 01.08. = 10 %) → STREET «Strasse Nr», EXTRALINE leer; alles andere bleibt, wie es ist
    def _sz(a1, a2):
        d_ = _adress_felder(dict(adr0, address1=a1, address2=a2), 'a@b.ch')
        return d_['STREET'], d_['EXTRALINE']
    for a1_, a2_, soll_ in (('Testweg', '30', ('Testweg 30', '')), ('Testweg', '12a', ('Testweg 12a', '')), ('Testweg', '4-6', ('Testweg 4-6', '')), ('Testweg', '7 b', ('Testweg 7 b', '')),
                            ('Rue du 24 Janvier', '5', ('Rue du 24 Janvier 5', '')), ('Testweg', ' 30 ', ('Testweg  30 ', '')),
                            ('Testweg 12', '3', ('Testweg 12', '3')), ('Testweg 5b', '2', ('Testweg 5b', '2')), ('Testweg', '2. OG', ('Testweg', '2. OG')),
                            ('Testweg', 'c/o Müller', ('Testweg', 'c/o Müller')), ('Testweg', '8000', ('Testweg', '8000')), ('Testweg', '', ('Testweg', '')),
                            ('Testweg', None, ('Testweg', None)), ('', '30', ('', '30')), (None, None, (None, None))):
        chk(_sz(a1_, a2_) == soll_, f'Adresse 2 «{a2_}» zu «{a1_}»: {_sz(a1_, a2_)} statt {soll_}')
    x_, f_ = bau_orders_xml('LX9103', dict(adr0, address1='Testweg', address2='30'), 'a@b.ch', pos0)
    chk(not f_ and '<STREET>Testweg 30</STREET>' in x_ and '<EXTRALINE></EXTRALINE>' in x_, f'XML: Hausnummer in STREET, EXTRALINE leer: {f_}')
    x_, f_ = bau_orders_xml('LX9103', dict(adr0, address1='Testweg 12', address2='3. OG'), 'a@b.ch', pos0)
    chk(not f_ and '<STREET>Testweg 12</STREET>' in x_ and '<EXTRALINE>3. OG</EXTRALINE>' in x_, f'XML: Wohnungszusatz bleibt EXTRALINE: {f_}')
    hw2_ = zeichen_hinweise(dict(adr0, address1='l\u2019Or\u00e9e', address2='5'), 'a@b.ch')
    chk(hw2_ == ["STREET: \u2019→'"], f'Hinweis bleibt nach dem Zusammenführen: {hw2_}')
    x_, f_ = bau_orders_xml('LX9102', dict(adr0, lastName='Müller'), 'a@b.ch', pos0)
    chk(not f_ and 'Müller' in x_, f'zerlegtes ü (macOS) wird zu ü: {f_}')
    x_, f_ = bau_orders_xml('LX9102', dict(adr0, firstName='​​'), 'a@b.ch', pos0)
    chk(any('FIRSTNAME fehlt' in e for e in f_), f'nur Nullbreiten-Zeichen = leer = fehlt: {f_}')
    _, f_ = bau_orders_xml('LX9102', dict(adr0, firstName='Anna'), 'a@b.ch', [{'artnr': '90001', 'ean': '40000\U0001F600', 'menge': 1}])
    chk(any('EAN' in e and 'nicht darstellbar' in e for e in f_), f'EAN geprüft: {f_}')
    _, f_ = bau_orders_xml('LX9102', adr0, 'a@b.ch', pos0, text='Test \U0001F600')
    chk(any('HEADER/TEXT' in e for e in f_), f'Kopftext geprüft: {f_}')
    _, f_ = bau_orders_xml('LX9102', adr0, 'zoë@b.ch', pos0)
    chk(not f_, f'Latin-1-E-Mail: {f_}')
    # F8: Land LI (Fortura-Format hat kein Länderfeld, keine Zusage) und andere Länder
    _, f_ = bau_orders_xml('LX9102', dict(adr0, countryCodeV2='LI', zip='9490', city='Vaduz'), 'a@b.ch', pos0)
    chk(f_ == ['Lieferung nach LI nicht über Fortura-Tagesversand zugesagt'], f'LI: genau der vereinbarte Wortlaut: {f_}')
    _, f_ = bau_orders_xml('LX9102', dict(adr0, countryCodeV2='li'), 'a@b.ch', pos0)
    chk(LI_TEXT in f_, 'LI in Kleinbuchstaben ebenso')
    _, f_ = bau_orders_xml('LX9102', dict(adr0, countryCodeV2='DE'), 'a@b.ch', pos0)
    chk(f_ == ['Lieferland DE ≠ CH'], f'andere Länder wie bisher: {f_}')
    _, f_ = bau_orders_xml('LX9102', dict(adr0, countryCodeV2=None), 'a@b.ch', pos0)
    chk(not f_, 'ohne Länderangabe gilt CH (wie bisher)')
    # F1/F5: Frist «kein Lieferschein» an den Grenzen (Zürich = UTC+1 im Dezember)
    U_ = dt.timezone.utc
    D_ = lambda *a: dt.datetime(*a, tzinfo=U_)
    chk(lieferschein_ueberfaellig(D_(2026, 11, 2, 8), D_(2026, 11, 3, 7, 54))[0] is False and lieferschein_ueberfaellig(D_(2026, 11, 2, 8), D_(2026, 11, 3, 8, 6))[0] is True, 'normal: 24 Werktags-Std.')
    chk(lieferschein_ueberfaellig(D_(2026, 12, 17, 8), D_(2026, 12, 17, 19, 54))[0] is False and lieferschein_ueberfaellig(D_(2026, 12, 17, 8), D_(2026, 12, 17, 20, 6))[0] is True, 'Weihnacht: 12 Werktags-Std.')
    chk(lieferschein_ueberfaellig(D_(2026, 12, 14, 10), D_(2026, 12, 14, 22, 59))[0] is False and lieferschein_ueberfaellig(D_(2026, 12, 14, 10), D_(2026, 12, 14, 23, 1))[0] is True, 'Beginn 15.12. 00:00 Ortszeit')
    chk(lieferschein_ueberfaellig(D_(2026, 12, 22, 22), D_(2026, 12, 23, 8, 59))[0] is False and lieferschein_ueberfaellig(D_(2026, 12, 22, 22), D_(2026, 12, 23, 9, 1))[0] is True, 'spätestens 23.12. 10:00 Ortszeit')
    chk(lieferschein_ueberfaellig(D_(2026, 12, 23, 9, 30), D_(2026, 12, 23, 15))[0] is False, 'nach dem Stichtag Hochgeladenes: 12 Werktags-Std. (nicht sofort überfällig)')
    chk(lieferschein_ueberfaellig(D_(2026, 12, 28, 8), D_(2026, 12, 28, 21))[0] is False and lieferschein_ueberfaellig(D_(2026, 12, 28, 8), D_(2026, 12, 29, 8, 6))[0] is True, 'ab 24.12. wieder 24 Werktags-Std. (13 Std. sind nicht überfällig)')
    chk(lieferschein_ueberfaellig(D_(2026, 12, 24, 6), D_(2026, 12, 24, 20))[0] is False and lieferschein_ueberfaellig(D_(2026, 12, 23, 6), D_(2026, 12, 23, 20))[0] is True,
        'Ende 24.12. 00:00 Ortszeit: am 23.12. gilt 12 (14 Std. überfällig), am 24.12. wieder 24 (14 Std. nicht)')
    chk(lieferschein_ueberfaellig(D_(2027, 12, 22, 22), D_(2027, 12, 23, 9, 1))[0] is True, 'gilt jedes Jahr, nicht nur 2026')
    # Klassifikation
    chk(upload_klasse(UploadFehler('x', gesendet=False)) == 'nicht-gesendet' and upload_klasse(UploadFehler('x', gesendet=True)) == 'unklar', 'upload_klasse typisiert')
    chk([upload_klasse(RuntimeError(f'curl {c}: x')) for c in (5, 6, 7, 35, 28, 52, 55, 56, 18)] == ['nicht-gesendet'] * 4 + ['unklar'] * 5, 'upload_klasse nach curl-Code')
    chk(upload_klasse(RuntimeError('irgendwas')) == 'unklar' and upload_klasse(ValueError('x')) == 'unklar' and upload_klasse(CurlFehler(7, 'x')) == 'nicht-gesendet', 'upload_klasse: Unbekanntes ist unklar')
    chk(login_art(RuntimeError('FORTURA-ZUGANG WEG (/tmp/x)')) == 'weg' and login_art(RuntimeError('curl 6: x')) == 'netz' and login_art(LoginFehler('x', 'abgelehnt', 400)) == 'abgelehnt', 'login_art')
    # ZEITBUDGET: alle Grenzen hier, Summe des längsten gesunden Pfads (Login, 4 Listen, Abmelden, Feed, Upload, 1 Lieferschein) unter dem Engine-Timeout
    chk((ZEIT_ENGINE, ZEIT_FEED, ZEIT_UPLOAD) == (240, 30, 60) and 6 * ZEIT_ABFRAGE + ZEIT_FEED + ZEIT_UPLOAD + ZEIT_DOWNLOAD < ZEIT_ENGINE, 'Zeitbudget')
    # Nachbesserung Runde 1: das Push-Budget (alle Handy-Meldungen eines Laufs zusammen) ist ein EIGENER Posten NACH der Arbeit; Mindestalter vor der Upload-Wiederholung
    chk(ZEIT_PUSH == 20 and ZEIT_PUSH < ZEIT_ENGINE, 'ZEIT_PUSH = 20 s für ALLE Meldungen eines Laufs zusammen (nicht je Meldung), eigener Posten hinter der Arbeit')
    chk(UPLOAD_WIEDERHOLEN_MIN_ALTER_MIN == 10 and UPLOAD_WIEDERHOLEN_MIN_ALTER_MIN < UPLOAD_WIEDERHOLEN_FENSTER_MIN and UPLOAD_WIEDERHOLEN_MAX_VERSUCHE == 2, 'Wiederholung: frühestens nach 10, spätestens nach 60 Min., höchstens ein zweiter Versuch')
    chk('ZEIT_UPLOAD' in _quelle(hochladen) and '300' not in _quelle(hochladen) and 'ZEIT_ABFRAGE' in _quelle(anmelden) and 'ZEIT_DOWNLOAD' in _quelle(herunterladen), 'keine eingebauten Zeitgrenzen mehr')

    # Attrappen-Server (HTTP, 127.0.0.1): Login prüft Konto + Passwort, Upload in mehreren Betriebsarten, Ordnerliste mit Änderungszeit
    zu_ = {'login': [], 'uploads': [], 'anfragen': [], 'upload': 'ok', 'mtime': 1793167501, 'sid': 'SIDLOKAL', 'erwartet': None, 'login_modus': 'ok'}
    teile_ = ['Ab', '!c', '$d', " 'e", '"f', '\\g', '#h', '&i', ';j', '`k', '%l', 'ä', '€']
    PW_ = ''.join(teile_)
    USER_ = '5' + '4' + '0001'

    class H(http.server.BaseHTTPRequestHandler):
        def _json(self, d, code=200, typ='application/json'):
            b = (d if isinstance(d, str) else json.dumps(d)).encode('utf-8')
            self.send_response(code); self.send_header('Content-Type', typ); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
            zu_['anfragen'].append((self.command, self.path))
            if 'method=upload' in self.path:
                zu_['uploads'].append((self.path, body))
                m = zu_['upload']
                if m == 'ok':
                    return self._json({'success': True, 'data': {'blSkip': False, 'file': 'x'}})
                if m == 'fehler119':
                    return self._json({'success': False, 'error': {'code': 119}})
                if m == 'html':
                    return self._json('<html>502 Bad Gateway</html>', 502, 'text/html')
                if m == 'haengt':
                    time.sleep(4)
                    return self._json({'success': True})
                if m == 'abbruch':
                    self.close_connection = True
                    return
            form = urllib.parse.parse_qs(body.decode('utf-8'), keep_blank_values=True)
            zu_['login'].append(((form.get('account') or [None])[0], (form.get('passwd') or [None])[0]))
            if zu_['login_modus'] == 'html':
                return self._json('<html>Wartung</html>', 503, 'text/html')
            if zu_['login_modus'] == 'ohnesid':
                return self._json({'success': True, 'data': {}})
            if zu_['login_modus'] == '407':
                return self._json({'success': False, 'error': {'code': 407}})
            if zu_['login_modus'] == 'fremdcode':
                return self._json({'success': False, 'error': {'code': 999}})
            ok_ = zu_['erwartet'] is None or zu_['login'][-1] == zu_['erwartet']
            self._json({'success': True, 'data': {'sid': zu_['sid']}} if ok_ else {'success': False, 'error': {'code': 400}})

        def do_GET(self):
            zu_['anfragen'].append((self.command, self.path))
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if q.get('method') == ['logout']:
                return self._json({'success': True})
            if q.get('method') == ['list']:
                zu_['letzte_liste'] = q
                if q.get('folder_path') == ['/home']:
                    return self._json({'success': True, 'data': {'files': [{'name': 'DESADV', 'isdir': True, 'additional': {'time': {'mtime': 1793364791}}},
                                                                            {'name': 'ORDERS', 'isdir': True, 'additional': {'time': {'mtime': zu_['mtime']}}},
                                                                            {'name': 'Art_DataFeed.CSV', 'isdir': False}]}})
                return self._json({'success': True, 'data': {'files': [{'name': 'A.xml', 'isdir': False}, {'name': 'unterordner', 'isdir': True}]}})
            self._json({'success': True})

        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    alt_basis, alt_np, alt_run = BASIS, {k_: os.environ.get(k_) for k_ in ('NO_PROXY', 'no_proxy', 'HTTP_PROXY', 'http_proxy')}, subprocess.run
    alt_pfad, alt_up, alt_login_marke = _fz_modul.PFAD, ZEIT_UPLOAD, _fz_modul.LOGIN_MARKE
    os.environ['NO_PROXY'] = os.environ['no_proxy'] = '127.0.0.1'
    for k_ in ('HTTP_PROXY', 'http_proxy'):
        os.environ.pop(k_, None)
    argv_log = []

    def run_beobachtet(cmd, *a, **k):
        argv_log.append(list(cmd))
        return alt_run(cmd, *a, **k)
    td_ = tempfile.mkdtemp(prefix='fx_test_')
    try:
        globals()['BASIS'] = f'http://127.0.0.1:{srv.server_address[1]}'
        _fz_modul.PFAD = os.path.join(td_, 'env.sh')
        _fz_modul.LOGIN_MARKE = os.path.join(td_, 'login_urteil.json')          # hermetisch: nie die echte Marke der Engine (/tmp/fortura_login_urteil.json)
        _fz_modul.schreiben(USER_, PW_)
        zu_['erwartet'] = (USER_, PW_)
        subprocess.run = run_beobachtet
        try:
            sid_ = anmelden()
        except Exception as e_:
            subprocess.run = alt_run
            chk(False, f'Rundreise mit Sonderzeichen-Passwort (echtes curl): anmelden() scheitert ({e_.__class__.__name__}: {str(e_)[:100]}) — kam die Konfiguration über die Standardeingabe an?')
        subprocess.run = alt_run
        chk(sid_ == 'SIDLOKAL' and zu_['login'] == [(USER_, PW_)], f'Rundreise mit Sonderzeichen-Passwort (echtes curl): der Server bekommt Konto und Passwort buchstabengenau: {zu_["login"]}')
        chk(len(argv_log) == 1 and PW_ not in ' '.join(argv_log[0]) and USER_ not in ' '.join(argv_log[0]) and not any(t in ' '.join(argv_log[0]) for t in ('passwd', 'account')), f'Passwort/Konto in KEINER Argumentliste: {argv_log}')
        chk(argv_log[0][-2:] == ['-K', '-'] and argv_log[0][:1] == ['curl'], f'der Login läuft über «curl … -K -» (Konfiguration von der Standardeingabe): {argv_log[0]}')
        # Fehlerbilder des Logins
        zu_['erwartet'] = (USER_, PW_ + 'x')
        try:
            anmelden(); chk(False, 'falsches Passwort muss scheitern')
        except LoginFehler as e:
            chk(e.art == 'abgelehnt' and e.code == 400 and PW_ not in str(e), f'falsches Passwort → LoginFehler abgelehnt/400, Text ohne Passwort: {e}')
        chk(os.path.exists(_fz_modul.LOGIN_MARKE) and _fz_modul.login_sperre(USER_, PW_) is not None, 'abgelehnt (400) → Login-Urteil gemerkt (Nachbesserung Mangel 5)')
        zu_['erwartet'] = None
        for modus, art_ in (('407', 'gesperrt'), ('html', 'unklar'), ('ohnesid', 'unklar'), ('fremdcode', 'unklar')):
            zu_['login_modus'] = modus
            _fz_modul.login_sperre_loeschen()
            try:
                anmelden(); chk(False, f'{modus} muss scheitern')
            except LoginFehler as e:
                chk(e.art == art_ and e.marke is False, f'Login-Antwort «{modus}» → {art_}: {e.art}')
            urteil_ = _fz_modul.login_sperre(USER_, PW_)
            chk((urteil_ is not None and urteil_[0] == 'gesperrt') if art_ == 'gesperrt' else (urteil_ is None and not os.path.exists(_fz_modul.LOGIN_MARKE)),
                f'«{modus}»: nur ein ENDGÜLTIGES Urteil (407 → gesperrt) wird gemerkt; Wartungsseite, fehlende Sitzungs-ID und ein fremder Fehlercode («unklar») nie — auch keine Datei mit Art «unklar»: {urteil_}')
        zu_['login_modus'] = 'ok'
        # Login-Urteil (Nachbesserung Runde 1, Mangel 5): mit denselben abgelehnten Zugangsdaten wird Fortura NICHT noch einmal gefragt
        _fz_modul.login_sperre_loeschen()
        zu_['erwartet'] = (USER_, PW_ + 'x')
        n_login_ = len(zu_['login'])
        try:
            anmelden(); chk(False, 'abgelehnt (erster Versuch)')
        except LoginFehler as e:
            chk(e.art == 'abgelehnt' and e.marke is False and len(zu_['login']) == n_login_ + 1, f'erster Versuch fragt den Server: {e}')
        n_anf_ = len(zu_['anfragen'])
        for _runde in (1, 2, 3):
            try:
                anmelden(); chk(False, 'abgelehnt (gemerkt)')
            except LoginFehler as e:
                chk(e.art == 'abgelehnt' and e.marke is True and e.seit is not None and e.bis - e.seit == dt.timedelta(hours=6) and 'nicht erneut angemeldet' in str(e) and PW_ not in str(e),
                    f'Lauf {_runde} danach: gemerkt, KEIN Netzzugriff, Text nennt die Marke: {e}')
        chk(len(zu_['login']) == n_login_ + 1 and len(zu_['anfragen']) == n_anf_, f'… der Server sah keine einzige weitere Anfrage: {len(zu_["login"]) - n_login_} Logins')
        # 407 ebenso: gesperrt wird gemerkt und nicht erneut versucht
        _fz_modul.login_sperre_loeschen(); zu_['erwartet'] = None; zu_['login_modus'] = '407'
        for _ in range(2):
            try:
                anmelden()
            except LoginFehler:
                pass
        n_407_ = sum(1 for _l in zu_['login'])
        try:
            anmelden()
        except LoginFehler as e:
            chk(e.art == 'gesperrt' and e.marke is True and sum(1 for _l in zu_['login']) == n_407_, f'IP gesperrt (407): auch das wird gemerkt und nicht erneut angefragt: {e}')
        zu_['login_modus'] = 'ok'
        # andere Zugangsdaten (Datei geändert) → sofort wieder ein Versuch, und ein angenommener Login räumt die Marke weg
        _fz_modul.login_sperre_setzen(USER_, PW_ + 'alt', 'abgelehnt')
        zu_['erwartet'] = None
        chk(anmelden() == 'SIDLOKAL' and _fz_modul.login_sperre(USER_, PW_ + 'alt') is None and not os.path.exists(_fz_modul.LOGIN_MARKE),
            'andere Zugangsdaten als die gemerkten → Versuch erlaubt; angenommen → Marke gelöscht')
        # nach LOGIN_SPERRE_STUNDEN genau ein neuer Versuch
        _fz_modul.login_sperre_setzen(USER_, PW_, 'abgelehnt', jetzt=dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6, minutes=1))
        n_alt_ = len(zu_['login'])
        chk(anmelden() == 'SIDLOKAL' and len(zu_['login']) == n_alt_ + 1, 'Marke älter als 6 h → ein neuer Versuch (und er gelingt)')
        _fz_modul.login_sperre_setzen(USER_, PW_, 'abgelehnt', jetzt=dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=5, minutes=50))
        n_jung_ = len(zu_['login'])
        try:
            anmelden(); chk(False, 'Marke jünger als 6 h')
        except LoginFehler as e:
            chk(e.marke is True and len(zu_['login']) == n_jung_, 'Marke jünger als 6 h → kein Versuch')
        _fz_modul.login_sperre_loeschen()
        # Listen, Ordner-Änderungszeit, Download-Aufruf
        chk(liste('S', '/home/ORDERS') == ['A.xml'], 'liste() ohne Unterordner')
        chk(ordner_geaendert('S', '/home/ORDERS') == 1793167501 and zu_['letzte_liste'].get('folder_path') == ['/home'] and zu_['letzte_liste'].get('additional') == ['["time"]'],
            f'ordner_geaendert liest die Änderungszeit des Ordners ORDERS aus der Liste von /home: {zu_["letzte_liste"]}')
        chk(ordner_geaendert('S', '/home/GIBTSNICHT') is None, 'unbekannter Ordner → None')
        # Upload in allen Betriebsarten (echtes curl)
        zu_['upload'] = 'ok'
        chk(hochladen('S', '/home/ORDERS', 'ORDERS_LX9.xml', '<Opacc.ORDERS>ä</Opacc.ORDERS>') is True and b'ORDERS_LX9.xml' in zu_['uploads'][-1][1] and 'ä'.encode('utf-8') in zu_['uploads'][-1][1]
            and b'overwrite' in zu_['uploads'][-1][1] and b'/home/ORDERS' in zu_['uploads'][-1][1], 'Upload ok: Datei, Pfad und overwrite=false kommen an')
        for modus, soll in (('fehler119', False), ('html', True), ('abbruch', True)):
            zu_['upload'] = modus
            try:
                hochladen('S', '/home/ORDERS', 'ORDERS_LX9.xml', '<x/>'); chk(False, f'Upload {modus} muss scheitern')
            except UploadFehler as e:
                chk(e.gesendet is soll and upload_klasse(e) == ('unklar' if soll else 'nicht-gesendet'), f'Upload «{modus}» → gesendet={soll}: {e}')
        globals()['ZEIT_UPLOAD'] = 1
        zu_['upload'] = 'haengt'
        t0_ = time.time()
        try:
            hochladen('S', '/home/ORDERS', 'ORDERS_LX9.xml', '<x/>'); chk(False, 'hängender Upload muss scheitern')
        except UploadFehler as e:
            chk(e.gesendet is True and 'curl 28' in str(e) and time.time() - t0_ < 3.5, f'Upload hängt (Zeitgrenze ZEIT_UPLOAD) → curl 28, gesendet=True, nach ~1 s abgebrochen: {e}')
        globals()['ZEIT_UPLOAD'] = alt_up
        s_ = _so.socket(); s_.bind(('127.0.0.1', 0)); tot_ = s_.getsockname()[1]; s_.close()
        globals()['BASIS'] = f'http://127.0.0.1:{tot_}'
        try:
            hochladen('S', '/home/ORDERS', 'ORDERS_LX9.xml', '<x/>'); chk(False, 'Upload ins Leere muss scheitern')
        except UploadFehler as e:
            chk(e.gesendet is False and 'curl 7' in str(e), f'Verbindung abgelehnt (Port zu) → curl 7, gesendet=False: {e}')
        try:
            anmelden(); chk(False, 'Login ins Leere muss scheitern')
        except CurlFehler as e:
            chk(e.code == 7 and login_art(e) == 'netz' and not os.path.exists(_fz_modul.LOGIN_MARKE), 'Login ins Leere → CurlFehler 7 = «netz», KEINE Marke (nur ein Urteil des Servers zählt)')
        # _curl mit Standardeingabe
        globals()['BASIS'] = f'http://127.0.0.1:{srv.server_address[1]}'
        chk(json.loads(_curl(['-K', '-'], 10, eingabe=f'url = "{BASIS}/webapi/entry.cgi?method=logout"\n'))['success'] is True, '_curl(eingabe=…) reicht die Konfiguration an curl weiter')
        # 4 Ordner-Anfragen im Bild: das Passwort stand nie in einer Anfrage-URL
        chk(not any(PW_ in p or urllib.parse.quote(PW_) in p for _, p in zu_['anfragen']), 'das Passwort stand nie in einer URL')
    finally:
        subprocess.run = alt_run
        globals()['BASIS'], globals()['ZEIT_UPLOAD'] = alt_basis, alt_up
        _fz_modul.PFAD = alt_pfad
        _fz_modul.LOGIN_MARKE = alt_login_marke
        for k_, v_ in alt_np.items():
            if v_ is None:
                os.environ.pop(k_, None)
            else:
                os.environ[k_] = v_
        srv.shutdown()
        srv.server_close()
        import shutil
        shutil.rmtree(td_, ignore_errors=True)
    print(f'Selbsttest {n}/{n}')


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        selbsttest()
    elif '--liste' in sys.argv:
        s = anmelden()
        try:
            for o in ('/home/ORDERS', '/home/DESADV'):
                print(o, liste(s, o))
        finally:
            abmelden(s)
