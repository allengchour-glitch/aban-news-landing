#!/usr/bin/env python3
"""fortura_mail.py — Fortura-Bestellungen per Mail: Auftrag bauen, prüfen, quittieren (08.12.2026, Teil A1 der Mail-Automatik).

⚠️ EMPFÄNGER-REGEL 09.12.2026 (Betreiber «fortuna mail an mitarbeiter, nicht an chef»): nur info@fortura.ch, KEIN Cc an Papini/Unger — CC_PAPINI/ALLOWLIST unten sind überholt und müssen vor einem Wiedereinschalten (samt test_fortura_mail.py) geändert werden.

⏸ RUHT seit 08.12.2026 ~15:00 UTC (Betreiber: «fortuna push nur, sonst drosseln mit allem»): ungeprüft (die Prüfer-Runde wurde abgebrochen) und von NICHTS aufgerufen — weder Engine noch
Aufseher noch Tagesregister. Fortura = nur Handy-Push der Engine (meldungen_pruefen); die Sitzung sendet keine Fortura-Mails von sich aus. Nicht einhängen, keine Aufträge anlegen, keine Mails
daraus senden, bevor der Betreiber es ausdrücklich will; dann zuerst unabhängige Prüfung (Journal 08.12. 🪙, Aufgabe «Fortura-Mail-Automatik»).

Betreiber 08.12.2026: «fortuna selbstständig automation machen auch mail senden». Vertrag: dropship/FORTURA-MAIL-SPEC-0812.md, Ablauf der Sitzung: dropship/FORTURA-MAIL-AUTOMATIK.md.

WARUM DIE SITZUNG SENDET: SMTP/IMAP aus der Sandbox gehen nicht (Proxy setzt nach «200 Connection Established» zurück, gemessen 08.12.) — der Gmail-Konnektor (ALS info@luxestyle.ch) gibt es nur in
der Sitzung. Darum: dieses Modul entscheidet NICHT über das Senden und sendet NIE. Es baut den Mail-Auftrag (deterministische Vorlage, kein KI-Text), prüft ihn gegen Regeln und gegen Shopify,
gibt ihn frei oder verwirft ihn und führt danach Buch (Ledger, Register). Die Sitzung sendet genau den freigegebenen Text mit `mcp__Gmail__send_message`.

DATEN: Name, Adresse, E-Mail stehen NUR in der Auftragsdatei (/tmp/fortura_mails/LX<nr>-<art>.json, Ordner 700, Datei 600), in der Mail selbst und im Gmail-Verlauf — NIE im Ledger, Register, Log, Push
oder Repo. Das Repo ist öffentlich. Alles, was aus einem Adressfeld kommt, ist DATEN: es wird bereinigt (Leerraum → ein Leerzeichen, Steuer-/Formatzeichen raus, auf 80 Zeichen begrenzt), nie
als Anweisung gelesen und bestimmt weder Empfänger noch Betreff (beide kommen aus Konstanten und der Allowlist).

ZUSTÄNDE (Ledger dropship/_fortura_bestellungen.tsv, NUR über fortura_bestell_engine.ledger()/schreibe() unter der Sperre der Engine FORTURA_SPERRE):
  bereit → mail-faellig (Auftrag liegt bereit) → mail-gesendet (wartet wie xml-hochgeladen auf den Lieferschein); erinnerung/storno ändern den Zustand nicht, sie hängen einen Marker an Spalte 5.
  verworfen: zurück auf «bereit», Spalte 5 «mail verworfen Nx …» (die Engine baut neu, nach MAX_VERWORFEN Fehlschlägen nicht mehr).
Register dropship/_fortura_mail_gesendet.tsv (nur Auftragsname, Zeit, Gmail-IDs): der Beleg «gesendet». Er schlägt jeden anderen Zustand — ein Auftrag im Register wird nie noch einmal freigegeben.

  python3 automation/fortura_mail.py --liste                                    Zeile je Auftrag (ohne Personendaten); leer = nichts zu tun
  python3 automation/fortura_mail.py --anzeigen <LX1060-bestellung>             alle Tore; «FREIGABE: ok» + JSON zum Senden, sonst «FREIGABE: NEIN <Grund>» (Exit 2 = Auftrag verworfen)
  python3 automation/fortura_mail.py --gesendet <job> [<msgId> [<threadId>]] [--schon] [--frage]    nach dem Senden quittieren (wiederholbar); --schon = im Gesendet-Ordner gefunden
  python3 automation/fortura_mail.py --verworfen <job> <grund>                  Auftrag verwerfen (zurück auf «bereit»)
  python3 automation/fortura_mail.py --anlegen <nr> <art> [--seit <ISO>]        Auftrag aus Paket + Feed bauen (die Engine ruft anlegen() selbst auf; Brücke bis dahin)
  python3 automation/fortura_mail.py --post-neu <msgId> [...]                   welche Fortura-Nachrichten sind noch nicht quittiert?
  python3 automation/fortura_mail.py --post-quittieren <msgId|-> <art> [<LXnr>]  art: bestaetigung versand nachfrage problem sonstiges leer
  python3 automation/fortura_mail.py --post-stand                               wann wurde Fortura-Post zuletzt gelesen?
  python3 automation/fortura_mail.py --selbsttest                               hermetisch, kein Netz, nichts Echtes
Exit: 0 gut · 1 Fehler/nicht freigegeben (Auftrag bleibt) · 2 Auftrag verworfen.
"""
import datetime as dt
import fcntl, json, os, re, signal, stat, sys, unicodedata

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
if HIER not in sys.path:
    sys.path.insert(0, HIER)

KUNDENNR = '544341'
ABSENDER_NAME = 'Alleng Chour'
ABSENDER_FIRMA = f'LuxeStyle, Kundennr. {KUNDENNR}'
GRUSS = 'Besten Dank und freundliche Grüsse'
AN = 'info@fortura.ch'
CC_PAPINI = 'rpapini@fortura.ch'
ALLOWLIST = (AN, CC_PAPINI, 'munger@fortura.ch')          # Empfänger NUR von hier (Papini 30.10.: «melden Sie uns die nächste Bestellung an info@fortura.ch»)
ARTEN = ('bestellung', 'erinnerung', 'storno')
GRUENDE = ('ve', 'zeichen', 'server')                     # mail-fähige Gründe einer Bestellung (Spec §3)
POST_ARTEN = ('bestaetigung', 'versand', 'nachfrage', 'problem', 'sonstiges', 'leer')
MAIL_DIR = os.environ.get('FORTURA_MAIL_DIR', '/tmp/fortura_mails')
REGISTER = os.path.join(REPO, 'dropship', '_fortura_mail_gesendet.tsv')
POST_GESEHEN = os.path.join(REPO, 'dropship', '_fortura_post_gesehen.tsv')
POST_STEMPEL = os.path.join(REPO, 'dropship', '_fortura_post_stempel.txt')
VE_ANTWORT = os.path.join(REPO, 'dropship', '_fortura_ve_antwort.txt')            # Papinis Antwort auf die VE-Frage (legt die Sitzung an)
VE_FRAGE = os.path.join(REPO, 'dropship', '_fortura_ve_frage_gestellt.txt')       # die Frage ist gestellt (08.12. mit #1059) — nie ein zweites Mal
TAGESKAPPE = 8            # höchstens so viele GESENDETE Mail-Aufträge je UTC-Tag, danach Halt + Push
LAENGE_MAX = 3000         # Zeichen je Mail
MENGE_MAX = 500           # Stück je Position
FELD_MAX = 80             # Zeichen je Adressfeld; mehr wird gekürzt UND als Warnung gemeldet (die Prüfung verweigert dann)
NAME_MAX = 100            # Artikelname
MAX_VERWORFEN = 2         # so oft darf ein Auftrag verworfen werden, danach baut ihn niemand mehr automatisch (Betreiber/Sitzung klärt)
SPERRE_WARTE_S = 60       # so lange wartet ein Schreibbefehl auf die Ledger-Sperre (ein Engine-Lauf dauert ~25 s, höchstens 240 s)
UEBERFAELLIG_MIN = 120    # Auftrag länger fällig als das = ⚠️ in --liste (die Engine meldet es als Push)
SERVER_MIN_H = 2          # «Dateiserver nicht erreichbar» zählt erst nach so vielen Stunden als Mail-Grund
PUSH = None               # Test-Haken: Ersatz für betreiber_push.senden(schluessel, titel, text, prio=, tags=)
SHOPIFY = None            # Test-Haken: Ersatz für kaufwille_zeile.gql(query, variablen)
JETZT = None              # Test-Haken: feste Uhrzeit
UID = None                # Test-Haken: fremde Benutzerkennung

JOB_RE = re.compile(r'LX(\d{3,7})-(bestellung|erinnerung|storno)')
NR_RE = re.compile(r'\d{3,7}')
ID_RE = re.compile(r'[0-9a-f]{8,32}')
CODE_RE = re.compile(r'[A-Za-z0-9._:+\- ]{1,60}')
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+'\-]{1,64}@[A-Za-z0-9.\-]{1,200}\.[A-Za-z]{2,24}")
PLZ_ORT_RE = re.compile(r'\d{4} \S.*')
DATUM_RE = re.compile(r'\d{2}\.\d{2}\.\d{4}')
VERBOTEN_ZEICHEN = '[]{}'
PLATZHALTER_RE = re.compile(r'\b(?:None|nan|NaN|null|undefined|TODO)\b')
URL_RE = re.compile(r'(?i)[a-z][a-z0-9+.\-]*://|\bwww\.')
HAUSNUMMER_RE = re.compile(r'\d{1,3} ?[A-Za-z]?(?: ?[-/] ?\d{1,3} ?[A-Za-z]?)?')       # «30», «12a», «4-6», «7 b» (höchstens dreistellig: «8000» ist eine PLZ)
ENDET_AUF_NUMMER_RE = re.compile(r'\d+ ?[A-Za-z]?$')
WARTE_STATI = {'bestellung': ('mail-faellig',),
               'erinnerung': ('mail-gesendet', 'xml-hochgeladen', 'bestellt'),
               'storno': ('mail-gesendet', 'xml-hochgeladen', 'bestellt', 'storniert-xml')}   # Ledger-Zustände, in denen der Auftrag der Art überhaupt Sinn hat
SHOPIFY_Q = ('query($q:String!){orders(first:1,query:$q){nodes{name createdAt cancelledAt closedAt displayFinancialStatus displayFulfillmentStatus email '
             'shippingAddress{name firstName lastName company address1 address2 zip city countryCodeV2} '
             'lineItems(first:30){pageInfo{hasNextPage} nodes{sku quantity unfulfilledQuantity}}}}}')


class MailFehler(RuntimeError):
    """Ein erwartbarer Fehler mit lesbarem Text (nie mit Personendaten)."""


class SperreBelegt(MailFehler):
    """Die Ledger-Sperre der Engine war innerhalb der Wartezeit nicht zu bekommen."""


# ── Zugriff auf die Nachbarn (lazy: der Import dieses Moduls führt nichts aus) ───────────────────────────────────────────────────────
_E = None


def _engine():
    global _E
    if _E is None:
        import fortura_bestell_engine as e
        _E = e
    return _E


def _fx():
    import fortura_xml as fx
    return fx


def _uid():
    return UID if UID is not None else os.getuid()


def _jetzt():
    return JETZT if JETZT is not None else dt.datetime.now(dt.timezone.utc)


def _iso_min(t):
    return t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')


def _iso_sek(t):
    return t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _zeit(s):
    try:
        t = dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
        return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)
    except (ValueError, TypeError):
        return None


def _datum_lokal(s):
    t = _zeit(s)
    return _fx().ortszeit(t).strftime('%d.%m.%Y') if t else ''


_PUSH_WARTE = []          # Meldungen, die UNTER der Ledger-Sperre anfallen: gesendet erst NACH dem Lösen (betreiber_push braucht bei gestörtem Kanal bis zu 78 s — so lange darf die Engine nicht warten)


def _push_jetzt(schluessel, titel, text, prio, tags):
    try:
        f = PUSH
        if f is None:
            if str(os.environ.get('LUXE_KEIN_PUSH', '')).strip() not in ('', '0'):    # Tests und Kopien: nie an den echten Kanal (08.12.2026 13:26–13:31 UTC: acht echte Meldungen aus einem Prozess-Test); dieselbe Variable wie betreiber_push.kein_push_grund
                return False
            from betreiber_push import senden as f
        return bool(f(schluessel, titel, text, prio=prio, tags=tags))
    except Exception as e:
        print(f'   (Push {schluessel} gescheitert: {e.__class__.__name__})', flush=True)
        return False


def _push(schluessel, titel, text, prio='high', tags='envelope'):
    """Handy-Meldung, EINMAL je Schlüssel (betreiber_push führt das Ledger). Höchstens zwei Zeilen, KEINE Personendaten. Ein Fehler hier hält nichts auf. Unter der Ledger-Sperre wird die
    Meldung nur vorgemerkt und beim Lösen der äussersten Sperre gesendet (_Sperre.__exit__)."""
    text = '\n'.join(z[:120] for z in str(text).split('\n')[:2])
    if _Sperre.TIEFE > 0:
        _PUSH_WARTE.append((schluessel, titel, text, prio, tags))
        return True
    return _push_jetzt(schluessel, titel, text, prio, tags)


def _push_leeren():
    while _PUSH_WARTE:
        _push_jetzt(*_PUSH_WARTE.pop(0))


# ── Text bereinigen ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def bereinigen(wert, maximum=FELD_MAX):
    """→ (text, hinweise). Ein Adressfeld ist DATEN, nie Anweisung und nie Struktur: NFC, typografische Satzzeichen → ASCII, Nullbreiten-Zeichen raus (fortura_xml.feld_normalisieren),
    jede Art Leerraum (auch Zeilenumbruch, Tab) → EIN Leerzeichen, Steuer-/Format-/Surrogat-/private Zeichen raus, auf `maximum` Zeichen gekürzt.
    hinweise: 'zeichen-entfernt' (Information) · 'gekuerzt' (die Prüfung verweigert dann: nie ein stilles Abschneiden an Fortura)."""
    s, _ = _fx().feld_normalisieren('' if wert is None else str(wert))
    out, hinweise = [], []
    for ch in s:
        if ch.isspace():
            out.append(' ')
        elif unicodedata.category(ch) in ('Cc', 'Cf', 'Cs', 'Co', 'Cn'):
            if 'zeichen-entfernt' not in hinweise:
                hinweise.append('zeichen-entfernt')
        else:
            out.append(ch)
    text = re.sub(r' {2,}', ' ', ''.join(out)).strip()
    if len(text) > maximum:
        text = text[:maximum].rstrip()
        hinweise.append('gekuerzt')
    return text, hinweise


def strasse_und_zusatz(adresse1, adresse2):
    """→ (Strasse, Zusatzzeile). 08.12.2026 (#1059; gemessen: 5 von 49 Bestellungen seit 01.08. = 10 %): Kundinnen schreiben die Hausnummer ALLEIN in «Adresse 2». Zusammengeführt wird NUR,
    wenn Zeile 2 eine reine Hausnummer ist (1–3 Ziffern, optional ein Buchstabe oder ein Bereich) UND Zeile 1 nicht schon auf eine Nummer endet («Weg 12» + «3» = Wohnung 3 bleibt Zusatz).
    Gleichwertig zu fortura_xml.strasse_und_zusatz (A2 ersetzt diese lokale Fassung durch den Aufruf der gemeinsamen; der Test vergleicht beide, sobald sie existiert)."""
    if adresse1 and adresse2 and HAUSNUMMER_RE.fullmatch(adresse2) and not ENDET_AUF_NUMMER_RE.search(adresse1):    # Zeile 2 = reine Hausnummer, Zeile 1 ohne Nummer
        return f'{adresse1} {adresse2}', ''
    return adresse1, adresse2


def adresse_zeilen(adresse, email):
    """Shopify-shippingAddress + E-Mail → {name, firma, strasse, zusatz, plz_ort, land, email, form, hinweise, warnungen}. Alles bereinigt (bereinigen), die Hausnummer aus «Adresse 2» in der
    Strassenzeile; form = 'F' (Firma) + 'Z' (Zusatzzeile) beschreibt, welche Zeilen der Block hat (die Prüfung liest den Block damit zurück)."""
    a = adresse or {}
    hinweise, warnungen = [], []

    def feld(schluessel, wert, maximum=FELD_MAX):
        t, h = bereinigen(wert, maximum)
        if 'gekuerzt' in h:
            warnungen.append(f'gekuerzt:{schluessel}')
        if 'zeichen-entfernt' in h:
            hinweise.append(f'zeichen-entfernt:{schluessel}')
        return t
    vor, nach, voll = feld('vorname', a.get('firstName')), feld('nachname', a.get('lastName')), feld('name', a.get('name'))
    name = f'{vor} {nach}' if (vor and nach) else (voll or ' '.join(x for x in (vor, nach) if x))
    strasse, zusatz = strasse_und_zusatz(feld('strasse', a.get('address1')), feld('zusatz', a.get('address2')))
    strasse, zusatz = feld('strasse', strasse), feld('zusatz', zusatz)      # nach dem Zusammenführen noch einmal: Strasse + Nummer darf nie still gekürzt werden
    firma = feld('firma', a.get('company'))
    plz, ort = feld('plz', a.get('zip'), 12), feld('ort', a.get('city'))
    land = (feld('land', a.get('countryCodeV2'), 5) or 'CH').upper()
    return {'name': name, 'firma': firma, 'strasse': strasse, 'zusatz': zusatz, 'plz_ort': ' '.join(x for x in (plz, ort) if x), 'land': land,
            'email': feld('email', email, 100), 'form': ('F' if firma else '') + ('Z' if zusatz else ''), 'hinweise': hinweise, 'warnungen': warnungen}


# ── Auftrag bauen ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _ganzzahl(x, std=0):
    try:
        if isinstance(x, bool):
            return std
        if isinstance(x, float):
            return int(x) if x == int(x) else std
        return int(str(x).strip())
    except (TypeError, ValueError, OverflowError):
        return std


def _positionen_normal(positionen):
    """[{artnr, name, ean, menge, ve}] → bereinigt, gleiche Artikelnummer zusammengefasst, stueck = menge × ve (VE 0/leer zählt als 1)."""
    fx = _fx()
    zusammen, reihenfolge = {}, []
    for p in positionen or []:
        p = p if isinstance(p, dict) else {}
        artnr = bereinigen(p.get('artnr'), 20)[0]
        k = fx.norm_artnr(artnr)
        menge, ve = _ganzzahl(p.get('menge'), 0), max(1, _ganzzahl(p.get('ve'), 1))
        if k in zusammen:                                                      # derselbe Artikel zweimal: eine Position, Mengen addiert
            zusammen[k]['menge'] += menge
            zusammen[k]['ve'] = max(zusammen[k]['ve'], ve)
        else:
            zusammen[k] = {'artnr': artnr, 'name': bereinigen(p.get('name'), NAME_MAX)[0], 'ean': bereinigen(p.get('ean'), 20)[0], 'menge': menge, 've': ve}
            reihenfolge.append(k)
    out = [zusammen[k] for k in reihenfolge]
    for p in out:
        p['stueck'] = p['menge'] * p['ve']                                     # Stück = Shopify-Menge × Internet_VE
    return out


def _artikel_zeile(p):
    return ', '.join([f"Artikel {p['artnr']}"] + ([p['name']] if p['name'] else []) + ([f"EAN {p['ean']}"] if p['ean'] else []))


def _menge_zeile(p):
    if p['ve'] > 1:
        return f"Menge: {p['stueck']} Stück (= {p['menge']} {'Verpackungseinheit' if p['menge'] == 1 else 'Verpackungseinheiten'}, Internet_VE {p['ve']})"
    return f"Menge: {p['stueck']} Stück"


def _kurz(pos):
    return '; '.join(f"Artikel {p['artnr']}, {p['stueck']} Stück" for p in pos)


def _seit_text(seit):
    t = _zeit(seit)
    if t is None:
        return 'seit über zwei Stunden'
    lokal = _fx().ortszeit(t)
    return f"seit dem {lokal:%d.%m.%Y}, {lokal:%H:%M} Uhr"


def _einleitung(grund, pos, frage, seit):
    kopf = 'Wie besprochen melden wir Ihnen eine Bestellung per Mail. Per Datei haben wir sie nicht geschickt, weil '
    if grund == 've':
        was = 'bei diesem Artikel' if sum(1 for p in pos if p['ve'] > 1) <= 1 else 'bei einzelnen Artikeln'
        return kopf + f'wir {was} die Mengenangabe ' + ('nicht sicher kennen (Frage unten).' if frage else 'noch nicht sicher kennen.')
    if grund == 'zeichen':
        return kopf + 'der Name oder die Adresse Zeichen enthält, die Ihre Bestelldatei nicht darstellen kann.'
    return kopf + f'Ihr Dateiserver {_seit_text(seit)} nicht erreichbar ist.'


def _liefersatz(nr, pos):
    erfassen = (f'Erfassen Sie die Bestellung bitte mit LX{nr} als unserer Bestellnummer, dann kommt die Auftragsbestätigung (Delvry) mit LX{nr} zurück '
                f'und wir können den Versand automatisch zuordnen.')
    ve_pos = [p for p in pos if p['ve'] > 1]
    if len(ve_pos) == 1 and len(pos) == 1:
        erst = f"Bitte liefern Sie genau diese {ve_pos[0]['stueck']} Stück, nicht {ve_pos[0]['stueck']} Verpackungseinheiten. "
    elif len(ve_pos) == 1:
        erst = f"Bitte liefern Sie vom Artikel {ve_pos[0]['artnr']} genau diese {ve_pos[0]['stueck']} Stück, nicht {ve_pos[0]['stueck']} Verpackungseinheiten. "
    elif ve_pos:
        erst = 'Bitte liefern Sie genau diese Stückzahlen, nicht Verpackungseinheiten. '
    else:
        erst = ''
    return erst + erfassen


def _fragetext(pos):
    p = next(q for q in pos if q['ve'] > 1)
    return (f"Dazu eine Frage, damit wir solche Artikel künftig automatisch bestellen können: Wenn ein Artikel eine Internet_VE grösser als 1 hat (hier {p['ve']}), "
            f"was gehört dann in QUANTITY der Bestelldatei? Die Anzahl Stück (hier {p['stueck']}) oder die Anzahl Verpackungseinheiten (hier {p['menge']})?")


def _adressblock_zeilen(adr):
    z = [adr['name']] + ([adr['firma']] if adr['firma'] else []) + [adr['strasse']] + ([adr['zusatz']] if adr['zusatz'] else [])
    return z + [adr['plz_ort'], 'Schweiz' if adr['land'] == 'CH' else adr['land']]


def _betreff(art, nr, thread):
    basis = f'Bestellung LX{nr} (Kundennr. {KUNDENNR})'
    return ('Re: ' + basis) if (art != 'bestellung' and thread) else basis


def _suchen(art, nr):
    """(gesendet_suche, gesendet_suche_alternativ): zwei unabhängige Gmail-Suchen, ob dieser Auftrag schon raus ist (nie doppelt senden)."""
    if art == 'bestellung':
        return f'in:sent to:{AN} subject:"Bestellung LX{nr}"', f'in:sent to:fortura.ch "Lieferung direkt an den Endkunden" LX{nr}'
    if art == 'erinnerung':
        return f'in:sent to:{AN} "Kurze Nachfrage zu unserer Bestellung LX{nr}"', f'in:sent to:fortura.ch "Kurze Nachfrage" LX{nr}'
    return f'in:sent to:{AN} "Bitte stornieren Sie unsere Bestellung LX{nr}"', f'in:sent to:fortura.ch "stornieren" LX{nr}'


def bau_mail(art, nr, paket, positionen_mit_ve, grund=None, frage=False, jetzt=None, seit=None, thread=None):
    """Mail-Auftrag nach Spec §3/§4. art: bestellung | erinnerung | storno. paket: Engine-Paket (lieferadresse = Shopify-shippingAddress, email, erstellt). positionen_mit_ve: [{artnr, name, ean,
    menge, ve}] (menge = Shopify-Menge, ve = Internet_VE). grund (nur bestellung): 've' | 'zeichen' | 'server' (seit = ISO, ab wann der Server nicht erreichbar ist). frage: die VE-Frage mit stellen
    (nur wirksam, wenn ein Artikel VE > 1 hat). thread: Gmail-Thread der ersten Mail (erinnerung/storno antworten darin).
    Gibt den Auftrag zurück; ob er gesendet werden DARF, entscheidet pruefe_mail() und --anzeigen — hier wird nichts geprüft ausser dem Programmierfehler (art/nr/grund unbekannt → ValueError)."""
    if art not in ARTEN:
        raise ValueError(f'art {art!r} unbekannt')
    nr = re.sub(r'^(?:#|LX)', '', str(nr).strip())
    if not NR_RE.fullmatch(nr):
        raise ValueError('Bestellnummer unplausibel')
    if art == 'bestellung' and grund not in GRUENDE:
        raise ValueError(f'grund {grund!r} unbekannt (ve | zeichen | server)')
    jetzt = jetzt or _jetzt()
    paket = paket or {}
    pos = _positionen_normal(positionen_mit_ve)
    frage = bool(frage) and art == 'bestellung' and any(p['ve'] > 1 for p in pos)
    datum = _datum_lokal(paket.get('erstellt'))
    warnungen = [] if datum else ['datum']
    hinweise = []
    adr = None
    if art == 'bestellung':
        adr = adresse_zeilen(paket.get('lieferadresse'), paket.get('email'))
        warnungen += adr['warnungen']
        hinweise += adr['hinweise']
        z = ['Guten Tag Herr Papini' if frage else 'Guten Tag', '', _einleitung(grund, pos, frage, seit), '', f'Bestellung LX{nr} vom {datum}, bereits bezahlt']
        for p in pos:
            z += [_artikel_zeile(p), _menge_zeile(p)]
        z += ['Lieferung direkt an den Endkunden:', ''] + _adressblock_zeilen(adr) + [f"E-Mail für DPD: {adr['email']}", '', _liefersatz(nr, pos)]
        if frage:
            z += ['', _fragetext(pos)]
    elif art == 'erinnerung':
        z = ['Guten Tag', '', f'Kurze Nachfrage zu unserer Bestellung LX{nr} vom {datum} ({_kurz(pos)}): Ist sie bei Ihnen erfasst und wann wird sie versandt? '
                              f'Falls sie schon unterwegs ist, wäre uns die DPD-Sendungsnummer eine Hilfe.']
    else:
        z = ['Guten Tag', '', f'Bitte stornieren Sie unsere Bestellung LX{nr} vom {datum} ({_kurz(pos)}), sofern sie noch nicht versandt ist. '
                              f'Falls sie schon unterwegs ist, geben Sie uns bitte kurz Bescheid.']
    z += ['', GRUSS, ABSENDER_NAME, ABSENDER_FIRMA]
    thread = thread if (art != 'bestellung' and thread) else None
    s1, s2 = _suchen(art, nr)
    return {'version': 1, 'job': f'LX{nr}-{art}', 'art': art, 'nr': nr, 'land': adr['land'] if adr else 'CH', 'to': [AN],
            'cc': [CC_PAPINI] if (frage or art != 'bestellung') else [], 'subject': _betreff(art, nr, thread), 'body': '\n'.join(z), 'replyThreadId': thread,
            'gesendet_suche': s1, 'gesendet_suche_alternativ': s2, 'erzeugt': _iso_sek(jetzt),
            'grund': grund if art == 'bestellung' else (grund or ('lieferschein-fehlt' if art == 'erinnerung' else 'storniert')),
            'frage': frage, 'seit': seit if (art == 'bestellung' and grund == 'server') else None, 'bestelldatum': paket.get('erstellt'), 'positionen': pos,
            'adresse_form': adr['form'] if adr else '', 'warnungen': warnungen, 'hinweise': hinweise}


# ── Prüfregeln ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def pruefe_mail(job):
    """→ Liste der Verstösse (leer = in Ordnung). Nur feste Texte — nie ein Adressfeld in der Meldung. Eine abstürzende Prüfung ist nie «in Ordnung»."""
    try:
        return _pruefe_mail(job)
    except Exception as e:
        return [f'Prüfung abgestürzt ({e.__class__.__name__})']


def _pruefe_mail(job):
    if not isinstance(job, dict):
        return ['Auftrag ist kein Objekt']
    f = []
    art, nr = job.get('art'), str(job.get('nr') or '')
    if art not in ARTEN:
        f.append('Art unbekannt')
    if not NR_RE.fullmatch(nr):
        f.append('Bestellnummer unplausibel')
    if job.get('job') != f'LX{nr}-{art}':
        f.append('Auftragsname passt nicht zu Art und Nummer')
    to, cc = job.get('to'), job.get('cc')
    if not (isinstance(to, list) and to and all(isinstance(x, str) for x in to)):
        f.append('Empfänger (to) fehlt oder ist keine Liste')
    if not (isinstance(cc, list) and all(isinstance(x, str) for x in cc)):
        f.append('cc ist keine Liste')
    to_l, cc_l = (to if isinstance(to, list) else []), (cc if isinstance(cc, list) else [])
    if any(a not in ALLOWLIST for a in to_l + cc_l):                           # Empfänger NUR aus der Allowlist (exakte Zeichenfolge, kein Anzeigename)
        f.append('Empfänger nicht in der Allowlist')
    elif job.get('bcc'):
        f.append('bcc ist nicht erlaubt')
    else:
        frage_soll = bool(job.get('frage'))
        if to_l != [AN]:
            f.append('An-Adresse ist nicht info@fortura.ch')
        cc_soll = [CC_PAPINI] if (art != 'bestellung' or frage_soll) else []
        if cc_l != cc_soll:
            f.append('cc passt nicht zur Art (Papini nur mit Frage bzw. bei Nachfrage/Storno)')
    thread = job.get('replyThreadId')
    if art == 'bestellung' and thread:
        f.append('Bestellung gehört in einen neuen Thread')
    if thread and not (isinstance(thread, str) and ID_RE.fullmatch(thread)):
        f.append('replyThreadId ist keine Gmail-ID')
    if job.get('subject') != _betreff(art if art in ARTEN else 'bestellung', nr, thread if isinstance(thread, str) else None):
        f.append('Betreff weicht vom Muster ab')
    body = job.get('body')
    if not (isinstance(body, str) and body.strip()):
        return f + ['Text fehlt']
    if len(body) > LAENGE_MAX:
        f.append(f'Text zu lang (> {LAENGE_MAX} Zeichen)')
    if any(unicodedata.category(c) in ('Cc', 'Cf', 'Cs', 'Co', 'Cn') and c != '\n' for c in body):
        f.append('Steuerzeichen im Text')
    if any(c in body for c in VERBOTEN_ZEICHEN):
        f.append('eckige/geschweifte Klammer im Text (Platzhalter?)')
    if PLATZHALTER_RE.search(body):
        f.append('Platzhalter-Wort im Text (None/nan/TODO)')
    if URL_RE.search(body):
        f.append('Internetadresse im Text')
    zeilen = body.split('\n')
    daten = _datenzeilen(zeilen)
    if any('ß' in z for k, z in enumerate(zeilen) if k not in daten):
        f.append('«ß» in unserem Text (Schweizer Schreibweise)')
    if nr and f'LX{nr}' not in body:
        f.append('Bestellnummer fehlt im Text')
    if f'Kundennr. {KUNDENNR}' not in body:
        f.append('Kundennummer fehlt im Text')
    if zeilen[0] != ('Guten Tag Herr Papini' if (art == 'bestellung' and job.get('frage')) else 'Guten Tag'):
        f.append('Anrede passt nicht')
    if zeilen[-3:] != [GRUSS, ABSENDER_NAME, ABSENDER_FIRMA] or (len(zeilen) > 3 and zeilen[-4] != ''):
        f.append('Schlusszeilen passen nicht')
    pos = job.get('positionen')
    if not (isinstance(pos, list) and pos and all(isinstance(p, dict) for p in pos)):
        f.append('Positionen fehlen')
        pos = []
    for p in pos:
        a, m, v, s = str(p.get('artnr') or ''), p.get('menge'), p.get('ve'), p.get('stueck')
        if not a or not re.search(r'Artikel ' + re.escape(a) + r'(?![0-9A-Za-z.\-])', body):
            f.append('Artikel fehlt im Text')
        if not (isinstance(m, int) and isinstance(v, int) and isinstance(s, int) and m >= 1 and v >= 1 and s == m * v):
            f.append('Menge/VE/Stück unplausibel')
        elif s > MENGE_MAX:
            f.append(f'Menge über {MENGE_MAX} Stück')
        elif art == 'bestellung' and _menge_zeile(p) not in zeilen:
            f.append('Mengenzeile fehlt im Text')
        elif art in ('erinnerung', 'storno') and f"Artikel {a}, {s} Stück" not in body:
            f.append('Mengenangabe fehlt im Text')
    if job.get('warnungen'):
        f.append('Auftrag trägt Warnungen (Feld gekürzt, Datum fehlt)')
    if not (isinstance(job.get('gesendet_suche'), str) and nr and f'LX{nr}' in job['gesendet_suche']):
        f.append('Suche im Gesendet-Ordner fehlt')
    if _zeit(job.get('erzeugt')) is None:
        f.append('Erstellzeit unlesbar')
    if art == 'bestellung':
        f += _pruefe_bestellung(job, zeilen, nr, pos)
    elif art == 'erinnerung' and not any(z.startswith(f'Kurze Nachfrage zu unserer Bestellung LX{nr} vom ') for z in zeilen):
        f.append('Nachfrage-Satz fehlt')
    elif art == 'storno' and not any(z.startswith(f'Bitte stornieren Sie unsere Bestellung LX{nr} vom ') for z in zeilen):
        f.append('Storno-Satz fehlt')
    return f


def _blockgrenzen(zeilen):
    """(i, j): Zeile «Lieferung direkt an den Endkunden:» und Zeile «E-Mail für DPD: …» — oder None, wenn der Adressblock nicht genau einmal vorkommt."""
    if zeilen.count('Lieferung direkt an den Endkunden:') != 1:
        return None
    i = zeilen.index('Lieferung direkt an den Endkunden:')
    j = next((k for k in range(i + 1, len(zeilen)) if zeilen[k].startswith('E-Mail für DPD: ')), None)
    return (i, j) if j is not None else None


def _datenzeilen(zeilen):
    """Indizes der Zeilen, die Kundendaten tragen (Artikel, Menge, Adressblock samt E-Mail): dort gilt «kein ß» nicht — ein Kundenname bleibt, wie er geschrieben ist."""
    idx = {k for k, z in enumerate(zeilen) if z.startswith(('Artikel ', 'Menge: ', 'E-Mail für DPD: '))}
    g = _blockgrenzen(zeilen)
    if g:
        idx |= set(range(g[0] + 1, g[1] + 1))
    return idx


def _pruefe_bestellung(job, zeilen, nr, pos):
    f = []
    if job.get('land') != 'CH':
        f.append('Lieferland ist nicht CH (nicht mail-fähig)')
    if job.get('grund') not in GRUENDE:
        f.append('Grund unbekannt')
    kopf = f'Bestellung LX{nr} vom '
    if sum(1 for z in zeilen if z.startswith(kopf) and z.endswith(', bereits bezahlt') and DATUM_RE.fullmatch(z[len(kopf):-len(', bereits bezahlt')])) != 1:
        f.append('Bestellzeile (Nummer, Datum, «bereits bezahlt») fehlt')
    if not any(f'Erfassen Sie die Bestellung bitte mit LX{nr} als unserer Bestellnummer' in z for z in zeilen):
        f.append('Satz zur Bestellnummer (LX…) fehlt')
    hat_frage = any(z.startswith('Dazu eine Frage') for z in zeilen)
    if bool(job.get('frage')) != hat_frage:
        f.append('Frage und Auftrag passen nicht zusammen')
    if hat_frage and not any(isinstance(p, dict) and isinstance(p.get('ve'), int) and p['ve'] > 1 for p in pos):
        f.append('Frage ohne Artikel mit VE > 1')
    g = _blockgrenzen(zeilen)
    if g is None:
        return f + ['Adressblock fehlt oder ist unvollständig (Überschrift/E-Mail-Zeile)']
    i, j = g
    if zeilen[i + 1] != '':
        return f + ['Adressblock ohne Leerzeile nach der Überschrift']
    block = zeilen[i + 2:j]
    form = job.get('adresse_form') if isinstance(job.get('adresse_form'), str) else ''
    if len(block) != 4 + form.count('F') + form.count('Z') or any(not z for z in block[:1] + block[-2:]):
        return f + ['Adressblock hat nicht die erwarteten Zeilen']
    name, strasse = block[0], block[1 + form.count('F')]
    if len(name.split()) < 2:
        f.append('Name ohne Vor- und Nachname')
    if re.search(r'\d', name):
        f.append('Ziffern im Namen')
    if not re.search(r'\d', strasse):
        f.append('Strasse ohne Hausnummer')
    if not PLZ_ORT_RE.fullmatch(block[-2]):
        f.append('PLZ/Ort unplausibel (vierstellige PLZ + Ort)')
    if block[-1] != 'Schweiz':
        f.append('Zeile «Schweiz» fehlt')
    if any(z == '' for z in block):
        f.append('Leerzeile im Adressblock')
    if not EMAIL_RE.fullmatch(zeilen[j][len('E-Mail für DPD: '):]):
        f.append('E-Mail-Adresse unplausibel')
    return f


# ── Auftragsdateien ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _verzeichnis(erstellen=False):
    """Der Auftragsordner: gehört uns, Modus 700, kein Link — sonst vertrauen wir keiner Datei darin (/tmp ist für alle beschreibbar)."""
    if not os.path.lexists(MAIL_DIR):
        if not erstellen:
            return None
        os.makedirs(MAIL_DIR, mode=0o700, exist_ok=True)
    st = os.lstat(MAIL_DIR)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        raise MailFehler('Auftragsordner ist kein Ordner')
    if st.st_uid != _uid():
        raise MailFehler('Auftragsordner gehört nicht uns')
    if st.st_mode & 0o077:
        raise MailFehler('Auftragsordner hat zu offene Rechte')
    return MAIL_DIR


def job_pfad(name):
    if not (isinstance(name, str) and JOB_RE.fullmatch(name)):
        raise MailFehler('Auftragsname ungültig')
    return os.path.join(MAIL_DIR, name + '.json')


def job_schreiben(job):
    """Atomar (Temp-Datei + fsync + os.replace), Modus 600. Nie ein halber Auftrag auf der Platte."""
    pfad = job_pfad(job.get('job'))
    _verzeichnis(erstellen=True)
    tmp = pfad + '.tmp'
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(job, f, ensure_ascii=False, indent=1)
        f.flush(); os.fsync(f.fileno())
    os.chmod(tmp, 0o600)
    os.replace(tmp, pfad)
    return pfad


def job_lesen(name):
    """Liest einen Auftrag; verweigert fremde, verlinkte oder zu offene Dateien (MailFehler). Fehlt er: FileNotFoundError."""
    pfad = job_pfad(name)
    if _verzeichnis() is None:
        raise FileNotFoundError(name)
    st = os.lstat(pfad)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise MailFehler('Auftragsdatei ist keine normale Datei')
    if st.st_uid != _uid():
        raise MailFehler('Auftragsdatei gehört nicht uns')
    if stat.S_IMODE(st.st_mode) != 0o600:
        raise MailFehler('Auftragsdatei hat falsche Rechte (nicht 600)')
    fd = os.open(pfad, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, encoding='utf-8') as f:
        job = json.load(f)
    if not isinstance(job, dict):
        raise MailFehler('Auftragsdatei ist kein Objekt')
    return job


def job_liste():
    """Namen aller Aufträge (sortiert); ohne Ordner leer. Fremde Dateinamen zählen nicht."""
    try:
        if _verzeichnis() is None:
            return []
        return sorted(n[:-5] for n in os.listdir(MAIL_DIR) if n.endswith('.json') and JOB_RE.fullmatch(n[:-5]))
    except MailFehler:
        raise
    except OSError:
        return []


def job_entfernen(name):
    """Löscht Auftrag und Temp-Datei. → True, wenn etwas gelöscht wurde."""
    pfad = job_pfad(name)
    weg = False
    for p in (pfad, pfad + '.tmp'):
        try:
            os.unlink(p)
            weg = True
        except FileNotFoundError:
            pass
    return weg


# ── Ledger (NUR über die Engine, unter ihrer Sperre) ────────────────────────────────────────────────────────────────────────────────
class _Sperre:
    """Die Ledger-Sperre der Engine (dieselbe Datei E.SPERRE, dasselbe flock). Wartet höchstens `warte` Sekunden (SIGALRM, kein Schlafen in einer Schleife);
    SperreBelegt, wenn die Engine so lange läuft. Ist /tmp nicht beschreibbar, läuft es ohne Sperre weiter — wie die Engine: Bestellungen scheitern nie an der Sperre."""

    TIEFE = 0                                    # wie viele Ledger-Sperren dieser Prozess gerade hält (0 oder 1; kein Verschachteln: ein zweites flock im selben Prozess sperrt sich selbst aus)

    def __init__(self, warte=None):
        self.warte = SPERRE_WARTE_S if warte is None else warte
        self.f = None

    def __enter__(self):
        try:
            f = open(_engine().SPERRE, 'a')
        except OSError:
            return self                                                        # ohne Sperre weiter (wird nicht mitgezählt: es gibt nichts, was eine Meldung aufhalten könnte)
        try:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                def _zeit_um(sig, frame):
                    raise SperreBelegt(f'Ledger-Sperre der Engine nicht frei (nach {self.warte:g} s) — später noch einmal')
                try:
                    alt = signal.signal(signal.SIGALRM, _zeit_um)
                except ValueError:                                             # kein Hauptfaden: nicht warten können heisst «belegt»
                    raise SperreBelegt('Ledger-Sperre der Engine ist belegt')
                signal.setitimer(signal.ITIMER_REAL, self.warte)
                try:
                    fcntl.flock(f, fcntl.LOCK_EX)
                finally:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                    signal.signal(signal.SIGALRM, alt)
        except BaseException:
            f.close()
            raise
        self.f = f
        _Sperre.TIEFE += 1
        return self

    def __exit__(self, *a):
        if self.f is not None:
            self.f.close()                       # flock fällt mit dem Schliessen weg
            self.f = None
            _Sperre.TIEFE = max(0, _Sperre.TIEFE - 1)
            if _Sperre.TIEFE == 0:
                _push_leeren()                   # erst jetzt, ohne Sperre: ein hängender Push-Kanal hält die Engine nicht auf
        return False


def _ledger():
    return _engine().ledger()


def _ledger_aendern(nr, aenderung):
    """Eine Ledger-Zeile ändern: unter der Sperre lesen → aenderung(zeile) → atomar schreiben. → True, wenn die Zeile existiert. Aufrufer hält die Sperre."""
    E = _engine()
    led = E.ledger()
    t = led.get(nr)
    if t is None:
        return False
    t = (t + [''] * 5)[:5]
    led[nr] = t
    aenderung(t)
    E.schreibe(led)
    return True


def _marker_anhaengen(alt, neu):
    return ' · '.join(x for x in (alt, neu) if x)


def _verworfen_zahl(spalte5, art):
    """Wie oft wurde der Auftrag dieser Art schon verworfen? Gelesen aus dem Marker «mail verworfen 2x …» (bestellung) bzw. «<art> verworfen 2x …» in Spalte 5."""
    marke = 'mail verworfen' if art == 'bestellung' else f'{art} verworfen'
    return max([int(n) for n in re.findall(r'(?:^| · )' + re.escape(marke) + r' (\d+)x ', str(spalte5 or ''))] or [0])


# ── Register «gesendet» ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
REG_KOPF = 'job\tzeit\tmsg\tthread\tart\twie\tfrage\n'


def register_lesen():
    d = {}
    try:
        with open(REGISTER, encoding='utf-8') as f:
            for z in f:
                t = z.rstrip('\n').split('\t')
                if len(t) >= 7 and JOB_RE.fullmatch(t[0]):
                    d[t[0]] = {'zeit': t[1], 'msg': t[2], 'thread': t[3], 'art': t[4], 'wie': t[5], 'frage': t[6] == '1'}
    except OSError:
        pass
    return d


def _register_schreiben(d):
    tmp = REGISTER + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(REG_KOPF)
        for name, v in sorted(d.items(), key=lambda kv: (kv[1]['zeit'], kv[0])):
            f.write('\t'.join((name, v['zeit'], v['msg'], v['thread'], v['art'], v['wie'], '1' if v['frage'] else '0')) + '\n')
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, REGISTER)


def register_heute(jetzt=None):
    """Anzahl der HEUTE (UTC) von der Sitzung gesendeten Aufträge (--schon-Einträge zählen nicht: die waren früher schon raus)."""
    tag = (jetzt or _jetzt()).astimezone(dt.timezone.utc).strftime('%Y-%m-%d')
    return sum(1 for v in register_lesen().values() if v['wie'] == 'gesendet' and v['zeit'].startswith(tag))


def frage_noetig(positionen):
    """Soll die VE-Frage in die Mail? Nur solange Papini nicht geantwortet hat, die Frage nicht schon gestellt wurde (Datei oder Register) und ein Artikel VE > 1 hat."""
    pos = _positionen_normal(positionen)
    return (not os.path.exists(VE_ANTWORT) and not os.path.exists(VE_FRAGE) and not any(v['frage'] for v in register_lesen().values())
            and any(p['ve'] > 1 for p in pos))


# ── Shopify (nur lesen) und die Tore vor dem Senden ──────────────────────────────────────────────────────────────────────────────────
def _gql(q, v=None):
    return SHOPIFY(q, v) if SHOPIFY is not None else _engine().gql(q, v)


def shopify_bestellung(nr):
    r = _gql(SHOPIFY_Q, {'q': f'name:#{nr}'})
    n = ((r or {}).get('orders') or {}).get('nodes') or []
    return n[0] if n and (n[0] or {}).get('name') == f'#{nr}' else None


def _offene_fortura(node):
    """{norm_artnr: Menge} der Fortura-Positionen, die Shopify JETZT offen führt (wie fortura_bestell_engine.main: sku «fortura-<ArtNr>», unfulfilledQuantity > 0)."""
    fx, out = _fx(), {}
    for li in ((node.get('lineItems') or {}).get('nodes') or []):
        sku = (li or {}).get('sku') or ''
        if sku.startswith('fortura-') and _ganzzahl(li.get('unfulfilledQuantity')) > 0:
            k = fx.norm_artnr(sku[8:])
            out[k] = out.get(k, 0) + _ganzzahl(li.get('unfulfilledQuantity'))
    return out


def freigabe(job):
    """Alle Tore vor dem Senden. → (ok, grund_text, code, verwerfen). verwerfen=False: der Auftrag bleibt liegen (Tageskappe, Shopify nicht lesbar). Nichts hier sendet oder schreibt."""
    fehler = pruefe_mail(job)
    if fehler:
        return False, 'Prüfregel verletzt: ' + '; '.join(fehler)[:200], 'pruefregel', True
    name, nr, art = job['job'], job['nr'], job['art']
    if name in register_lesen():                                               # Beleg «gesendet» schlägt alles
        return False, 'schon gesendet (Register)', 'schon-gesendet', True
    row = _ledger().get(nr)
    if row is None or row[3] not in WARTE_STATI[art]:
        return False, f"Ledger-Zustand «{row[3] if row else 'fehlt'}» passt nicht zu {art} (anderer Weg schon gegangen?)", 'ledger-zustand', True
    if register_heute() >= TAGESKAPPE:
        _push(f'fortura-mail-tageskappe-{_jetzt():%Y-%m-%d}', 'Fortura-Mail: Tageskappe',
              f'Heute sind schon {TAGESKAPPE} Fortura-Mails raus, weitere warten bis morgen.\nBitte prüfen, ob etwas nicht stimmt (Doppel, Schleife).')
        return False, f'Tageskappe ({TAGESKAPPE} Mails heute) — der Auftrag wartet bis morgen', 'tageskappe', False
    try:
        node = shopify_bestellung(nr)
    except Exception as e:
        return False, f'Shopify nicht lesbar ({e.__class__.__name__})', 'shopify-fehler', False
    if node is None:
        return False, 'Bestellung in Shopify nicht gefunden', 'shopify-fehlt', True
    if art == 'storno':
        if not (node.get('cancelledAt') or node.get('displayFinancialStatus') in ('REFUNDED', 'VOIDED')):
            return False, 'Shopify-Bestellung ist nicht storniert/erstattet', 'nicht-storniert', True
        return True, 'ok', 'ok', False
    if node.get('cancelledAt') or node.get('closedAt'):
        return False, 'Shopify-Bestellung ist storniert/geschlossen', 'storniert', True
    if node.get('displayFinancialStatus') != 'PAID':
        return False, 'Shopify-Bestellung ist nicht (mehr) bezahlt', 'nicht-bezahlt', True
    if node.get('displayFulfillmentStatus') in getattr(_engine(), 'HALT_STATI', ('ON_HOLD', 'REQUEST_DECLINED', 'RESTOCKED', 'FULFILLED')):
        return False, f"Shopify hält die Bestellung zurück ({node.get('displayFulfillmentStatus')})", 'halt-status', True
    if ((node.get('lineItems') or {}).get('pageInfo') or {}).get('hasNextPage'):
        return False, 'mehr als 30 Positionen — von Hand', 'zu-viele-positionen', True
    soll = {}
    for p in job['positionen']:
        k = _fx().norm_artnr(p['artnr'])
        soll[k] = soll.get(k, 0) + p['menge']
    if _offene_fortura(node) != soll:
        return False, 'Positionen in Shopify seit dem Auftrag geändert', 'positionen-geaendert', True
    neu = bau_mail(art, nr, {'lieferadresse': node.get('shippingAddress'), 'email': node.get('email'), 'erstellt': node.get('createdAt')}, job['positionen'], job.get('grund'),
                   frage=job.get('frage'), jetzt=_zeit(job.get('erzeugt')), seit=job.get('seit'), thread=job.get('replyThreadId'))
    if any(neu[k] != job.get(k) for k in ('body', 'subject', 'to', 'cc', 'replyThreadId', 'land')):
        return False, 'Auftrag weicht von den Shopify-Daten ab (Adresse, E-Mail oder Datum seit dem Auftrag geändert)', 'daten-geaendert', True
    return True, 'ok', 'ok', False


# ── Buchführung nach dem Senden / Verwerfen ─────────────────────────────────────────────────────────────────────────────────────────
def quittieren(name, msg=None, thread=None, schon=False, frage=None):
    """Nach dem Senden (oder nach «im Gesendet-Ordner gefunden»): Register → Ledger → Auftragsdatei weg → VE-Marker. Wiederholbar: jede Wiederholung holt nach, was fehlt.
    → Liste von Zeilen (⚠️ bei Befund). Wirft SperreBelegt/MailFehler, wenn nichts geändert werden konnte."""
    m = JOB_RE.fullmatch(name)
    if not m:
        raise MailFehler('Auftragsname ungültig')
    nr, art = m.group(1), m.group(2)
    if msg is not None and not ID_RE.fullmatch(msg):                           # eine fremde/kaputte ID kommt nie ins Register
        raise MailFehler('Nachrichten-ID ist keine Gmail-ID')
    if thread is not None and not ID_RE.fullmatch(thread):
        raise MailFehler('Thread-ID ist keine Gmail-ID')
    zeilen = []
    with _Sperre():
        reg = register_lesen()
        alt = reg.get(name)
        if alt is not None and msg and msg != alt['msg']:
            zeilen.append(f'⚠️ FORTURA-MAIL: {name} steht schon mit einer anderen Nachricht im Register — doppelt gesendet? Gesendet-Ordner prüfen')
            _push(f'fortura-mail-doppelt-{name}', f'Fortura-Mail LX{nr}: doppelt?', f'LX{nr}: zum Auftrag gibt es zwei verschiedene gesendete Nachrichten.\nDie Sitzung prüft den Gesendet-Ordner.')
        if alt is None:
            if not msg:
                raise MailFehler('Nachrichten-ID fehlt')
            if frage is None:
                try:
                    frage = bool(job_lesen(name).get('frage'))
                except (MailFehler, FileNotFoundError, ValueError, OSError):
                    frage = False
            reg[name] = {'zeit': _iso_min(_jetzt()), 'msg': msg, 'thread': thread or '', 'art': art, 'wie': 'schon' if schon else 'gesendet', 'frage': bool(frage)}
            _register_schreiben(reg)
        v = reg[name]
        tag = _jetzt().astimezone(dt.timezone.utc).strftime('%Y-%m-%d')

        def buchen(t):
            if art == 'bestellung':
                if t[3] in ('mail-faellig', 'bereit'):
                    t[3] = 'mail-gesendet'; t[1] = v['zeit']
                    t[4] = f"Mail gesendet {v['zeit']} · msg {v['msg']}" + (f" · thr {v['thread']}" if v['thread'] else '')
                elif t[3] != 'mail-gesendet' and v['wie'] != 'schon':              # --schon = nur Beleg einer früheren Mail (z. B. #1059 «bestellt»): kein Alarm
                    zeilen.append(f"⚠️ FORTURA-MAIL: LX{nr} gesendet, aber der Ledger-Zustand ist «{t[3]}» — doppelt bestellt? Bei Fortura nachsehen")
                    _push(f'fortura-mail-doppelt-LX{nr}', f'Fortura-Mail LX{nr}: Zustand prüfen',
                          f'LX{nr}: Mail ist raus, aber der Ledger steht auf «{t[3]}» (anderer Weg schon gegangen?).\nMögliche Doppelbestellung bei Fortura — die Sitzung prüft es.')
            else:
                schluessel = 'erinnert' if art == 'erinnerung' else 'storno gemeldet'
                if schluessel not in t[4]:
                    t[4] = _marker_anhaengen(t[4], f'{schluessel} {tag}')
        if not _ledger_aendern(nr, buchen):
            zeilen.append(f'⚠️ FORTURA-MAIL: LX{nr} steht nicht im Fortura-Ledger — nur das Register trägt den Beleg')
        job_entfernen(name)
        if v['frage'] and not os.path.exists(VE_FRAGE):
            with open(VE_FRAGE, 'w', encoding='utf-8') as f:
                f.write(f"{v['zeit']} {name}\n")
    zeilen.insert(0, f"FORTURA-MAIL: LX{nr} {art} quittiert ({'im Gesendet-Ordner gefunden' if v['wie'] == 'schon' else 'gesendet'})")
    return zeilen


def verwerfen(name, code):
    """Auftrag verwerfen: Datei weg; Ledger: bestellung zurück auf «bereit» (Spalte 5: «mail verworfen Nx …»), erinnerung/storno nur ein Marker."""
    m = JOB_RE.fullmatch(name)
    if not m:
        raise MailFehler('Auftragsname ungültig')
    if not CODE_RE.fullmatch(str(code)):
        raise MailFehler('Grund-Kürzel ungültig (Buchstaben, Ziffern, . : + - und Leerzeichen, höchstens 60)')
    nr, art = m.group(1), m.group(2)
    with _Sperre():
        tag = _iso_min(_jetzt())
        if name in register_lesen():                                           # der Auftrag IST gesendet: nur die Datei wegräumen, kein «verworfen»
            job_entfernen(name)
            return f'FORTURA-MAIL: LX{nr} {art} steht im Register (gesendet) — Auftragsdatei aufgeräumt, nichts verworfen'
        datei = os.path.exists(job_pfad(name))

        def buchen(t):
            marke = f"{'mail' if art == 'bestellung' else art} verworfen {_verworfen_zahl(t[4], art) + 1}x {tag} ({code})"
            if not datei and not (art == 'bestellung' and t[3] == 'mail-faellig'):
                return                                                         # schon verworfen: ein zweiter Aufruf zählt nicht noch einmal
            if art != 'bestellung':
                t[4] = _marker_anhaengen(t[4], marke)
            elif t[3] == 'mail-faellig':
                t[3] = 'bereit'                                                # zurück: die Engine entscheidet neu (Tor, Grund, Adresse) — der Zähler bleibt in Spalte 5
                t[4] = marke
            elif t[3] == 'bereit':
                t[4] = _marker_anhaengen(t[4], marke)
        _ledger_aendern(nr, buchen)
        job_entfernen(name)
    return f'FORTURA-MAIL: LX{nr} {art} verworfen ({code})'


# ── Auftrag anlegen (Engine ruft das auf; --anlegen ist die Brücke bis dahin) ────────────────────────────────────────────────────────
def feed_daten(artnrs, pfad=None):
    """{norm_artnr: (Bez1DE, EAN)} aus dem Tages-Feed (cp1252, «|»). Fehlt der Feed oder die Spalten: {}."""
    import csv
    fx = _fx()
    pfad = pfad or fx.FEED
    gesucht = {fx.norm_artnr(a) for a in artnrs}
    out = {}
    try:
        with open(pfad, encoding='cp1252', newline='') as f:
            r = csv.reader(f, delimiter='|')
            kopf = next(r)
            a, b, e = kopf.index('ArtNr'), kopf.index('Bez1DE'), kopf.index('EAN')
            for z in r:
                if len(z) > max(a, b, e) and fx.norm_artnr(z[a]) in gesucht:
                    out[fx.norm_artnr(z[a])] = (z[b], z[e])
    except (OSError, ValueError, StopIteration, UnicodeDecodeError):
        return {}
    return out


def positionen_aus_paket(paket, feed=None):
    """Engine-Paket → [{artnr, name, ean, menge, ve}] (VE aus dem Feed; fehlt die VE im Feed → ve None: der Aufrufer baut keinen Auftrag)."""
    fx = _fx()
    pos = (paket or {}).get('positionen') or []
    artnrs = [q.get('artnr') for q in pos]
    ves = fx.ve_aus_feed(artnrs, feed)
    daten = feed_daten(artnrs, feed)
    out = []
    for q in pos:
        name, ean = daten.get(fx.norm_artnr(q.get('artnr')), ('', ''))
        out.append({'artnr': q.get('artnr'), 'name': name or q.get('titel') or '', 'ean': q.get('ean') or ean, 'menge': q.get('menge'),
                    've': None if ves is None or q.get('artnr') not in ves else ves[q.get('artnr')]})
    return out


def mail_grund(nr, paket, positionen, seit=None, jetzt=None, feed=None):
    """Warum geht diese Bestellung nicht als XML — und ist die Mail dann der richtige Weg? → (grund | None, Hindernisse). Hindernisse = alles, was KEIN Mail-Grund ist (Pflichtfeld fehlt, Land ≠ CH,
    Ware nicht lagernd, VE unbekannt …): dann bleibt die Bestellung wie bisher gehalten. Gleiche Prüfung wie das XML (fortura_xml.bau_orders_xml), damit es nie zwei Wahrheiten gibt."""
    fx, jetzt = _fx(), jetzt or _jetzt()
    paket = paket or {}
    xml_pos = [{'artnr': p.get('artnr'), 'ean': p.get('ean'), 'menge': _ganzzahl(p.get('menge')), 've': p.get('ve')} for p in positionen]
    _, fehler = fx.bau_orders_xml(f'LX{nr}', paket.get('lieferadresse'), paket.get('email'), xml_pos, '')
    ve_f = [x for x in fehler if re.search(r' hat VE \d+ ', x)]
    zeichen_f = [x for x in fehler if 'nicht darstellbar' in x]
    hindernisse = [x for x in fehler if x not in ve_f and x not in zeichen_f]
    pos = _positionen_normal(positionen)
    bs = fx.bestand_aus_feed([p['artnr'] for p in pos], feed)
    if bs is None:
        hindernisse.append('Bestand unbekannt (Feed fehlt)')
    else:
        for p in pos:
            if bs.get(p['artnr'], 0) < p['stueck']:
                hindernisse.append(f"Artikel {p['artnr']} nicht lagernd")
    if hindernisse:
        return None, hindernisse
    if ve_f:
        return 've', []
    if zeichen_f:
        return 'zeichen', []
    t = _zeit(seit)
    if t is not None and (jetzt - t).total_seconds() >= SERVER_MIN_H * 3600:
        return 'server', []
    return None, ['XML ist möglich — kein Mail-Grund (Fortura-Server seit weniger als 2 h gestört oder nicht belegt)']


def ledger_faellig(t, grund, jetzt):
    """Ledger-Zeile (Liste, wird verändert) auf «mail-faellig» setzen: Zeit der Bestellung bleibt, Spalte 5 «mail fällig <Zeit> (<Grund>)» + der Verwerfungs-Zähler, falls einer da ist."""
    t[:] = (t + [''] * 5)[:5]
    t[3] = 'mail-faellig'
    t[4] = _marker_anhaengen(f'mail fällig {_iso_min(jetzt)} ({grund})', ' · '.join(x for x in t[4].split(' · ') if x.startswith('mail verworfen ')))     # der Verwerfungs-Zähler überlebt


def anlegen(nr, art, paket, positionen, grund=None, frage=None, seit=None, thread=None, jetzt=None, feed=None, zeile=None):
    """Mail-Auftrag bauen, prüfen, ablegen und bei «bestellung» im Ledger auf «mail-faellig» setzen. → (ok, job | [Gründe]). Schreibt NICHTS, wenn ein Tor zu ist; ist der Auftrag schon da,
    bleibt er (kein Überschreiben). Die Gründe prüft diese Funktion NOCHMAL selbst (mail_grund; feed = derselbe Feed wie bei der Engine, sonst der Tages-Feed).
    zeile = die Ledger-Zeile der Engine IM SPEICHER (Liste): so ruft die Engine auf — sie hält die Sperre schon (ein zweites flock im selben Prozess würde sich selbst aussperren) und schreibt ihr
    Ledger selbst (schreibe(led)); dann wird nur diese Liste verändert, die Datei nicht angefasst. Ohne zeile (Kommandozeile, Sitzung): Ledger-Datei unter der Sperre der Engine."""
    nr = re.sub(r'^(?:#|LX)', '', str(nr).strip())
    if art not in ARTEN or not NR_RE.fullmatch(nr):
        return False, ['Art oder Bestellnummer ungültig']
    name = f'LX{nr}-{art}'
    jetzt = jetzt or _jetzt()
    if name in register_lesen():
        return False, ['schon gesendet (Register) — nie ein zweites Mal']

    def faellig_setzen(grund_):
        """bestellung: Ledger auf «mail-faellig». Ohne zeile unter der Sperre der Engine; MailFehler (Sperre belegt) geht an den Aufrufer."""
        if zeile is not None:
            ledger_faellig(zeile, grund_, jetzt)                               # die Engine schreibt ihr Ledger selbst
        else:
            with _Sperre():
                _ledger_aendern(nr, lambda t: ledger_faellig(t, grund_, jetzt))
    try:
        bestehend = job_lesen(name)
    except FileNotFoundError:
        bestehend = None
    except (MailFehler, ValueError, OSError) as e:
        return False, [f'vorhandene Auftragsdatei unbrauchbar ({e.__class__.__name__})']
    if bestehend is not None:                                                  # liegt schon da: nichts überschreiben; fehlt nur der Zustand (Absturz zwischen Datei und Ledger), wird er nachgezogen
        zustand = (list(zeile) + [''] * 5)[3] if zeile is not None else (_ledger().get(nr) or ['', '', '', '', ''])[3]
        if art == 'bestellung' and zustand == 'bereit':
            try:
                faellig_setzen(bestehend.get('grund'))
            except MailFehler as e:
                return False, [str(e)]
        return True, bestehend
    row = zeile if zeile is not None else _ledger().get(nr)
    if row is None:
        return False, ['Bestellung steht nicht im Fortura-Ledger']
    row = (list(row) + [''] * 5)[:5]
    if any(p.get('ve') is None for p in positionen):
        return False, ['VE unbekannt (Feed fehlt oder Artikel nicht im Feed)']
    if art == 'bestellung':
        if row[3] not in ('bereit', 'mail-faellig'):
            return False, [f'Ledger-Zustand «{row[3]}» — nur «bereit» (oder «mail-faellig» nach Neustart) wird zur Mail']
        ermittelt, hindernisse = mail_grund(nr, paket, positionen, seit, jetzt, feed)
        if ermittelt is None:
            return False, hindernisse
        if grund is not None and grund != ermittelt:
            return False, [f'Grund «{grund}» stimmt nicht mit den Daten überein (ermittelt: {ermittelt})']
        grund = ermittelt
    elif row[3] not in WARTE_STATI[art]:
        return False, [f'Ledger-Zustand «{row[3]}» — {art} nur, solange die Bestellung auf den Lieferschein wartet']
    if _verworfen_zahl(row[4], art) >= MAX_VERWORFEN:
        return False, [f'schon {MAX_VERWORFEN}× verworfen — von Hand klären']
    if art != 'bestellung' and thread is None:
        thread = register_lesen().get(f'LX{nr}-bestellung', {}).get('thread') or None
    if frage is None:
        frage = frage_noetig(positionen)
    job = bau_mail(art, nr, paket, positionen, grund, frage=frage, jetzt=jetzt, seit=seit, thread=thread)
    fehler = pruefe_mail(job)
    if fehler:
        return False, fehler
    job_schreiben(job)
    if art == 'bestellung':
        try:
            faellig_setzen(grund)
        except BaseException as e:                                             # Ledger nicht gesetzt: die Datei wieder weg, sonst läge ein Auftrag ohne Zustand herum
            job_entfernen(name)
            if isinstance(e, MailFehler):
                return False, [str(e)]
            raise
    return True, job


# ── Fortura-Post ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
POST_KOPF = 'id\tart\tnr\tzeit\n'


def post_lesen():
    d = {}
    try:
        with open(POST_GESEHEN, encoding='utf-8') as f:
            for z in f:
                t = z.rstrip('\n').split('\t')
                if len(t) >= 4 and ID_RE.fullmatch(t[0]):
                    d[t[0]] = {'art': t[1], 'nr': t[2], 'zeit': t[3]}
    except OSError:
        pass
    return d


def _atomar(pfad, text):
    tmp = pfad + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, pfad)


def post_quittieren(msg, art, nr=None):
    """Eine gelesene Fortura-Nachricht verbuchen: nur ID, Art, Bestellnummer, Zeit (KEIN Mailtext). msg «-» mit art «leer» = «Post geprüft, nichts Neues» (Lebenszeichen für --post-stand).
    nachfrage/problem: ⚠️-Zeile und EIN Handy-Push (ohne Personendaten). → Liste von Zeilen."""
    if art not in POST_ARTEN:
        raise MailFehler(f"art «{art}» unbekannt ({' '.join(POST_ARTEN)})")
    if art == 'leer':
        if msg != '-':
            raise MailFehler('art «leer» braucht «-» statt einer Nachrichten-ID')
    elif not (isinstance(msg, str) and ID_RE.fullmatch(msg)):
        raise MailFehler('Nachrichten-ID ist keine Gmail-ID')
    nr = re.sub(r'^(?:#|LX)', '', str(nr)) if nr else ''
    if nr and not NR_RE.fullmatch(nr):
        raise MailFehler('Bestellnummer unplausibel')
    jetzt = _iso_min(_jetzt())
    zeilen = []
    with _Sperre():
        if art != 'leer':
            d = post_lesen()
            neu = msg not in d
            if neu:
                d[msg] = {'art': art, 'nr': nr, 'zeit': jetzt}
                _atomar(POST_GESEHEN, POST_KOPF + ''.join(f"{k}\t{v['art']}\t{v['nr']}\t{v['zeit']}\n" for k, v in sorted(d.items(), key=lambda kv: (kv[1]['zeit'], kv[0]))))
            if neu and art in ('nachfrage', 'problem'):
                wer = f'LX{nr}' if nr else 'einer Bestellung'
                was = 'fragt nach' if art == 'nachfrage' else 'meldet ein Problem'
                zeilen.append(f'⚠️ FORTURA-POST: Fortura {was} zu {wer} — die Sitzung bearbeitet es')
                _push(f'fortura-post-{art}-{msg}', f"Fortura: {'Nachfrage' if art == 'nachfrage' else 'Problem'}", f'Fortura {was} zu {wer}.\nDie Sitzung bearbeitet es und meldet sich, falls du etwas tun musst.')
        _atomar(POST_STEMPEL, jetzt + '\n')
    zeilen.insert(0, 'FORTURA-POST: geprüft, nichts Neues' if art == 'leer' else f"FORTURA-POST: {msg} als «{art}» verbucht" + (f' (LX{nr})' if nr else ''))
    return zeilen


def post_alter_h(jetzt=None):
    """Stunden seit der letzten Post-Prüfung oder None (noch nie). Grundlage der Engine-Warnung «FORTURA-POST seit X h nicht gelesen»."""
    try:
        t = _zeit(open(POST_STEMPEL, encoding='utf-8').read().strip())
    except OSError:
        return None
    return None if t is None else max(0.0, ((jetzt or _jetzt()) - t).total_seconds() / 3600)


# ── Kommandozeile ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _hetzner():
    E = _engine()
    return E.ist_hetzner_server() and os.environ.get('FORTURA_AUCH_SERVER') != '1'


def cmd_liste():
    """Eine Zeile je Auftrag, OHNE Personendaten. Dazu ⚠️ für Auftragsdateien, die nicht mehr passen (Beleg im Register, unlesbar) und für Ledger-Zeilen ohne Auftragsdatei (Neustart)."""
    zeilen, namen = [], []
    jetzt = _jetzt()
    try:
        namen = job_liste()
    except MailFehler as e:
        zeilen.append(f'⚠️ FORTURA-MAIL: {e}')
    reg = register_lesen()
    for name in namen:
        nr, art = JOB_RE.fullmatch(name).groups()
        if name in reg:
            zeilen.append(f'⚠️ FORTURA-MAIL: LX{nr} {art} steht schon im Register, die Auftragsdatei ist veraltet — `fortura_mail.py --gesendet {name}` räumt auf')
            continue
        try:
            t = _zeit(job_lesen(name).get('erzeugt'))
        except (MailFehler, FileNotFoundError, ValueError, OSError) as e:
            zeilen.append(f'⚠️ FORTURA-MAIL: LX{nr} {art} Auftragsdatei unbrauchbar ({e.__class__.__name__}) — `--verworfen {name} datei-unbrauchbar`')
            continue
        minuten = int((jetzt - t).total_seconds() // 60) if t else None
        ueber = minuten is None or minuten > UEBERFAELLIG_MIN
        zeilen.append(f"{'⚠️ ' if ueber else ''}FORTURA-MAIL: LX{nr} {art} fällig seit {'? ' if minuten is None else str(minuten) + ' '}min" + (' (über 2 h — Sitzung/Routine prüfen)' if ueber else ''))
    try:
        for nr, t in sorted(_ledger().items()):
            if t[3] == 'mail-faellig' and f'LX{nr}-bestellung' not in namen:
                zeilen.append(f'⚠️ FORTURA-MAIL: LX{nr} laut Ledger fällig, aber die Auftragsdatei fehlt (Neustart?) — `fortura_mail.py --anlegen {nr} bestellung` baut sie neu')
    except Exception as e:
        zeilen.append(f'⚠️ FORTURA-MAIL: Ledger nicht lesbar ({e.__class__.__name__})')
    if zeilen:                                                                 # nichts zu tun = keine Ausgabe (der Keepalive zeigt nur, was zu tun ist)
        print('\n'.join(zeilen))
    return 0


def cmd_anzeigen(name):
    m = JOB_RE.fullmatch(name or '')
    if not m:
        print('FREIGABE: NEIN Auftragsname ungültig (LX1060-bestellung)')
        return 1
    try:
        job = job_lesen(name)
    except FileNotFoundError:
        print(f'FREIGABE: NEIN Auftrag {name} gibt es nicht (mehr)')
        return 1
    except (MailFehler, ValueError, OSError) as e:                             # unlesbar, fremd, zu offene Rechte: nicht senden, wegräumen, die Engine baut neu
        print(f'FREIGABE: NEIN Auftragsdatei unbrauchbar ({e.__class__.__name__}: {str(e)[:60] if isinstance(e, MailFehler) else ""})')
        try:
            print(verwerfen(name, 'datei-unbrauchbar'))
        except (MailFehler, OSError):
            pass
        return 2
    ok, text, code, weg = freigabe(job)
    if not ok:
        print(f'FREIGABE: NEIN {text}')
        if weg:
            try:
                print(verwerfen(name, code))
            except SperreBelegt as e:
                print(f'⚠️ {e} — der Auftrag bleibt liegen, die Freigabe gilt trotzdem nicht')
                return 1
            return 2
        return 1
    print('FREIGABE: ok')
    print(json.dumps({k: job.get(k) for k in ('job', 'art', 'nr', 'to', 'cc', 'subject', 'body', 'replyThreadId', 'gesendet_suche', 'gesendet_suche_alternativ')}, ensure_ascii=False, indent=1))
    return 0


def _args(a):
    """(Positionsargumente, Flags) ohne den Befehl selbst."""
    return [x for x in a if not x.startswith('--')], {x for x in a if x.startswith('--')}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if '--selbsttest' in a:
        return selbsttest()
    if not a or a[0] not in ('--liste', '--anzeigen', '--gesendet', '--verworfen', '--anlegen', '--post-neu', '--post-quittieren', '--post-stand'):
        print(__doc__)
        return 1
    befehl, rest = a[0], a[1:]
    try:
        if _hetzner():                                                         # zwei Rechner mit je eigenem Ledger würden dieselbe Bestellung doppelt führen (wie die Engine)
            if befehl in ('--liste', '--post-stand'):
                return 0
            print('FORTURA-MAIL: Hetzner-Server — dieser Befehl ruht hier (FORTURA_AUCH_SERVER=1 hebt es bewusst auf)')
            return 1
        pos, flags = _args(rest)
        if befehl == '--liste':
            return cmd_liste()
        if befehl == '--anzeigen':
            return cmd_anzeigen(pos[0] if pos else None)
        if befehl == '--gesendet':
            if not pos:
                print('FORTURA-MAIL: --gesendet <job> [<msgId> [<threadId>]] [--schon] [--frage]')
                return 1
            print('\n'.join(quittieren(pos[0], pos[1] if len(pos) > 1 else None, pos[2] if len(pos) > 2 else None, schon='--schon' in flags, frage=True if '--frage' in flags else None)))
            return 0
        if befehl == '--verworfen':
            if len(pos) < 2:
                print('FORTURA-MAIL: --verworfen <job> <grund>')
                return 1
            print(verwerfen(pos[0], ' '.join(pos[1:])))
            return 0
        if befehl == '--anlegen':
            return cmd_anlegen(rest)
        if befehl == '--post-neu':
            for i in pos:
                if not ID_RE.fullmatch(i):
                    print('FORTURA-POST: Nachrichten-ID ist keine Gmail-ID')
                    return 1
            gesehen = post_lesen()
            print('\n'.join(i for i in pos if i not in gesehen))
            return 0
        if befehl == '--post-quittieren':
            if len(pos) < 2:
                print('FORTURA-POST: --post-quittieren <msgId|-> <art> [<LXnr>]')
                return 1
            print('\n'.join(post_quittieren(pos[0], pos[1], pos[2] if len(pos) > 2 else None)))
            return 0
        h = post_alter_h()
        print('FORTURA-POST: noch nie gelesen' if h is None else f'FORTURA-POST: zuletzt gelesen vor {h:.1f} h')
        return 0
    except MailFehler as e:
        print(f'FORTURA-MAIL: {e}')
        return 1
    except Exception as e:                                                     # nur die Klasse nennen: eine Ausnahme-Meldung könnte Kundentext tragen; der Befehl ist wiederholbar
        if os.environ.get('FORTURA_MAIL_DEBUG') == '1':
            raise
        print(f'FORTURA-MAIL: Fehler ({e.__class__.__name__}) — nichts Halbes zurückgelassen, der Befehl ist wiederholbar')
        return 1


def cmd_anlegen(rest):
    """--anlegen <nr> <art> [--seit <ISO>]: Auftrag aus Engine-Paket + Feed bauen (Brücke bis die Engine es selbst tut)."""
    seit = None
    if '--seit' in rest:
        i = rest.index('--seit')
        seit = rest[i + 1] if len(rest) > i + 1 else None
        rest = rest[:i] + rest[i + 2:]
    pos, _ = _args(rest)
    if len(pos) < 2:
        print('FORTURA-MAIL: --anlegen <nr> <bestellung|erinnerung|storno> [--seit <ISO>]')
        return 1
    nr = re.sub(r'^(?:#|LX)', '', pos[0])
    if not NR_RE.fullmatch(nr):
        print('FORTURA-MAIL: Bestellnummer unplausibel')
        return 1
    try:
        paket = json.load(open(os.path.join(_engine().PAKETE, f'{nr}.json'), encoding='utf-8'))
    except (OSError, ValueError):
        print(f'FORTURA-MAIL: LX{nr}: Paket fehlt oder ist unlesbar (die Engine baut es beim nächsten Lauf) — kein Auftrag')
        return 1
    ok, r = anlegen(nr, pos[1], paket, positionen_aus_paket(paket), seit=seit)
    if not ok:
        print(f"FORTURA-MAIL: LX{nr} {pos[1]}: kein Auftrag — {'; '.join(r)[:300]}")
        return 1
    print(f"FORTURA-MAIL: LX{nr} {pos[1]} bereit ({r['grund']}) — Sitzung: --anzeigen {r['job']}")
    return 0


# ── Wegwerf-Umgebung für Selbsttest und test_fortura_mail.py ────────────────────────────────────────────────────────────────────────
ADRESSE_TEST = {'firstName': 'Erika', 'lastName': 'Beispiel', 'company': '', 'address1': 'Testgasse', 'address2': '12', 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'}
EMAIL_TEST = 'erika.beispiel@example.com'
FEED_TEST = ('ArtNr|Bez1DE|EAN|Internet_VE|Lagerbestand Fortura|\n59774|Dracula Gebiss weiss 6.5 cm|7640176759420|10|24748|\n93583|Mantel Dracula Grösse M|7640176700001|1|5|\n'
             '90654-2|Kostüm Testartikel|7640176700002|1|5|\n77777|Ausverkaufter Artikel|7640176700003|1|0|\n')


class Testumgebung:
    """Wegwerf-Umgebung: Ledger, Pakete, Sperre, Auftragsordner, Register, Post- und VE-Dateien liegen in einem Temp-Ordner; Push, Shopify und Uhr sind gespielt, ein echter Push
    oder ein echter Shopify-Aufruf bricht den Test. Nichts Echtes wird gelesen oder geschrieben (ausser dem Code dieser Dateien)."""

    def __enter__(self):
        import tempfile, types
        global MAIL_DIR, REGISTER, POST_GESEHEN, POST_STEMPEL, VE_ANTWORT, VE_FRAGE, PUSH, SHOPIFY, JETZT, UID
        E, fx = _engine(), _fx()
        self.alt = {'E': (E.LEDGER, E.PAKETE, E.SPERRE, E.gql, getattr(E, 'PUSH', None)),
                    'fm': (MAIL_DIR, REGISTER, POST_GESEHEN, POST_STEMPEL, VE_ANTWORT, VE_FRAGE, PUSH, SHOPIFY, JETZT, UID), 'fx': fx.FEED, 'bp': sys.modules.get('betreiber_push')}
        self.td = tempfile.mkdtemp(prefix='fm_test_')
        p = lambda *n: os.path.join(self.td, *n)
        os.makedirs(p('dropship'))
        E.LEDGER, E.PAKETE, E.SPERRE = p('dropship', '_fortura_bestellungen.tsv'), p('pakete'), p('engine.lock')
        os.makedirs(E.PAKETE)
        E.gql = self._kein_shopify
        MAIL_DIR, REGISTER = p('mails'), p('dropship', '_fortura_mail_gesendet.tsv')
        POST_GESEHEN, POST_STEMPEL = p('dropship', '_fortura_post_gesehen.tsv'), p('dropship', '_fortura_post_stempel.txt')
        VE_ANTWORT, VE_FRAGE = p('dropship', '_fortura_ve_antwort.txt'), p('dropship', '_fortura_ve_frage_gestellt.txt')
        self.pushes, self.echte_pushes, self.shop = [], [], {}
        self.gepusht, self.unter_sperre, self.gesamt = set(), [], 0            # unter_sperre: Schlüssel, die gesendet wurden, WÄHREND die Ledger-Sperre gehalten war; gesamt: alle neuen Meldungen (pushes wird zwischendurch geleert)

        def _push_attrappe(schluessel, titel, text, **kw):
            if self.sperre_gehalten():
                self.unter_sperre.append(schluessel)
            if schluessel in self.gepusht:                                     # wie betreiber_push.senden: ein Schlüssel höchstens einmal
                return True
            self.gepusht.add(schluessel)
            self.gesamt += 1
            self.pushes.append((schluessel, titel, text))
            return True
        PUSH = _push_attrappe
        SHOPIFY = self._shopify
        JETZT = _zeit('2026-12-08T13:00:00Z')
        UID = None
        bp = types.ModuleType('betreiber_push')
        bp.senden = lambda *a, **k: self.echte_pushes.append(a) or False
        sys.modules['betreiber_push'] = bp
        fx.FEED = p('feed.csv')
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write(FEED_TEST)
        for pfad in (E.LEDGER, MAIL_DIR, REGISTER, E.SPERRE, fx.FEED):                  # Sicherung: nichts davon darf ausserhalb des Temp-Ordners liegen
            assert os.path.abspath(pfad).startswith(self.td), f'Testumgebung zeigt ausserhalb: {pfad}'
        E.schreibe({})
        return self

    def __exit__(self, *a):
        global MAIL_DIR, REGISTER, POST_GESEHEN, POST_STEMPEL, VE_ANTWORT, VE_FRAGE, PUSH, SHOPIFY, JETZT, UID
        import shutil
        E, fx = _engine(), _fx()
        E.LEDGER, E.PAKETE, E.SPERRE, E.gql, _ = self.alt['E']
        MAIL_DIR, REGISTER, POST_GESEHEN, POST_STEMPEL, VE_ANTWORT, VE_FRAGE, PUSH, SHOPIFY, JETZT, UID = self.alt['fm']
        fx.FEED = self.alt['fx']
        if self.alt['bp'] is None:
            sys.modules.pop('betreiber_push', None)
        else:
            sys.modules['betreiber_push'] = self.alt['bp']
        shutil.rmtree(self.td, ignore_errors=True)
        return False

    @staticmethod
    def _kein_shopify(q, v=None):
        raise AssertionError('echtes Shopify im Test')

    @staticmethod
    def sperre_gehalten():
        """Hält gerade irgendwer die Ledger-Sperre der Engine? Ein zweites flock auf eine ANDERE Dateibeschreibung scheitert auch im selben Prozess."""
        pfad = _engine().SPERRE
        try:
            sonde = open(pfad, 'a')
        except OSError:
            return False
        try:
            fcntl.flock(sonde, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return True
        finally:
            sonde.close()
        return False

    def _shopify(self, q, v=None):
        nr = str((v or {}).get('q', '')).split('#')[-1]
        return {'orders': {'nodes': [self.shop[nr]] if nr in self.shop else []}}

    def knoten(self, nr, artnr='59774', menge=1, **extra):
        k = {'name': '#' + nr, 'createdAt': '2026-12-08T12:04:38Z', 'cancelledAt': None, 'closedAt': None, 'displayFinancialStatus': 'PAID', 'displayFulfillmentStatus': 'UNFULFILLED',
             'email': EMAIL_TEST, 'shippingAddress': dict(ADRESSE_TEST),
             'lineItems': {'pageInfo': {'hasNextPage': False}, 'nodes': [{'sku': 'fortura-' + artnr, 'title': 'Testartikel', 'quantity': menge, 'unfulfilledQuantity': menge,
                                                                       'variant': {'barcode': '7640176759420'}}]}}
        k.update(extra)
        return k

    def bestellung(self, nr, artnr='59774', menge=1, status='bereit', spalte5='', **extra):
        """Eine Bestellung wie die Engine sie führt: Paket in PAKETE, Ledger-Zeile, Shopify-Knoten. → (paket, knoten)."""
        E = _engine()
        k = self.knoten(nr, artnr, menge, **extra)
        paket = {'bestellref': f'LX{nr}', 'kundennr': KUNDENNR, 'erstellt': k['createdAt'], 'lieferadresse': k['shippingAddress'], 'email': k['email'],
                 'positionen': [{'artnr': artnr, 'ean': '7640176759420', 'menge': menge, 'titel': 'Testartikel'}]}
        E.paket_schreiben(os.path.join(E.PAKETE, f'{nr}.json'), paket)
        self.shop[nr] = k
        self.ledger_setzen(nr, status, f'{artnr}×{menge}', spalte5)
        return paket, k

    def ledger_setzen(self, nr, status, positionen='59774×1', spalte5='', zeit='2026-12-08T12:05Z'):
        E = _engine()
        led = E.ledger()
        led[nr] = [nr, zeit, positionen, status, spalte5]
        E.schreibe(led)

    def zeile(self, nr):
        return _engine().ledger().get(nr)

    def lauf(self, *argv):
        """main() mit Ausgabe → (Exit, Text)."""
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(list(argv))
        return rc, buf.getvalue()


# ── Selbsttest ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GOLD_BESTELLUNG = """Guten Tag Herr Papini

Wie besprochen melden wir Ihnen eine Bestellung per Mail. Per Datei haben wir sie nicht geschickt, weil wir bei diesem Artikel die Mengenangabe nicht sicher kennen (Frage unten).

Bestellung LX1059 vom 08.12.2026, bereits bezahlt
Artikel 59774, Dracula Gebiss weiss 6.5 cm, EAN 7640176759420
Menge: 10 Stück (= 1 Verpackungseinheit, Internet_VE 10)
Lieferung direkt an den Endkunden:

Erika Beispiel
Testgasse 12
3000 Bern
Schweiz
E-Mail für DPD: erika.beispiel@example.com

Bitte liefern Sie genau diese 10 Stück, nicht 10 Verpackungseinheiten. Erfassen Sie die Bestellung bitte mit LX1059 als unserer Bestellnummer, dann kommt die Auftragsbestätigung (Delvry) mit LX1059 zurück und wir können den Versand automatisch zuordnen.

Dazu eine Frage, damit wir solche Artikel künftig automatisch bestellen können: Wenn ein Artikel eine Internet_VE grösser als 1 hat (hier 10), was gehört dann in QUANTITY der Bestelldatei? Die Anzahl Stück (hier 10) oder die Anzahl Verpackungseinheiten (hier 1)?

Besten Dank und freundliche Grüsse
Alleng Chour
LuxeStyle, Kundennr. 544341"""


def selbsttest():
    """Hermetisch (Temp-Ordner, Push/Shopify/Uhr gespielt, kein Netz). Je Schutz mindestens ein Fall, der ohne den Schutz rot wird (Mutationsprobe: test_fortura_mail.py --mutanten)."""
    import copy, io, contextlib, stat as _st
    n, schlecht = [0], []

    def pruef(name, bed, info=''):
        n[0] += 1
        if not bed:
            schlecht.append(name)
        print(f"  {'OK  ' if bed else 'FEHL'} {name}{'' if bed else ' → ' + str(info)[:300]}")
    paket0 = {'erstellt': '2026-12-08T12:04:38Z', 'email': EMAIL_TEST, 'lieferadresse': dict(ADRESSE_TEST)}
    pos0 = [{'artnr': '59774', 'name': 'Dracula Gebiss weiss 6.5 cm', 'ean': '7640176759420', 'menge': 1, 've': 10}]
    t0 = _zeit('2026-12-08T13:00:00Z')
    J = bau_mail('bestellung', '1059', paket0, pos0, 've', frage=True, jetzt=t0)
    try:
        # ── Vorlage ──
        pruef('Vorlage: #1059-Muster mit erfundenen Daten Zeichen für Zeichen', J['body'] == GOLD_BESTELLUNG, J['body'])
        pruef('Vorlage: Empfänger, Betreff, Suche, Thread', J['to'] == [AN] and J['cc'] == [CC_PAPINI] and J['subject'] == 'Bestellung LX1059 (Kundennr. 544341)' and J['replyThreadId'] is None
              and J['gesendet_suche'] == 'in:sent to:info@fortura.ch subject:"Bestellung LX1059"')
        pruef('Prüfung: das Muster ist in Ordnung', pruefe_mail(J) == [], pruefe_mail(J))
        j1 = bau_mail('bestellung', '1060', paket0, [dict(pos0[0], ve=1, menge=2)], 'zeichen', jetzt=t0)
        pruef('Vorlage: VE 1 → «Menge: 2 Stück», Anrede ohne Papini, keine Frage, kein cc', 'Menge: 2 Stück\n' in j1['body'] and j1['body'].startswith('Guten Tag\n') and 'Dazu eine Frage' not in j1['body']
              and j1['cc'] == [] and 'Bitte liefern' not in j1['body'] and 'Zeichen enthält' in j1['body'] and pruefe_mail(j1) == [], j1['body'])
        j2 = bau_mail('bestellung', '1061', paket0, pos0 + [{'artnr': '93583', 'name': 'Mantel', 'ean': '', 'menge': 2, 've': 1}], 'server', frage=False, jetzt=t0, seit='2026-12-08T09:00:00Z')
        pruef('Vorlage: zwei Positionen untereinander, Server-Grund mit Ortszeit, ohne Frage', 'Menge: 2 Stück\nLieferung direkt' in j2['body'] and 'seit dem 08.12.2026, 10:00 Uhr nicht erreichbar' in j2['body']
              and 'Verpackungseinheit' in j2['body'] and 'Dazu eine Frage' not in j2['body'] and pruefe_mail(j2) == [], j2['body'])
        je = bau_mail('erinnerung', '1059', paket0, pos0, thread='1a255947a9ef29e8', jetzt=t0)
        pruef('Vorlage: Nachfrage im selben Thread, Betreff «Re:», Papini in cc', je['subject'] == 'Re: Bestellung LX1059 (Kundennr. 544341)' and je['replyThreadId'] == '1a255947a9ef29e8' and je['cc'] == [CC_PAPINI]
              and 'Kurze Nachfrage zu unserer Bestellung LX1059 vom 08.12.2026 (Artikel 59774, 10 Stück): Ist sie bei Ihnen erfasst' in je['body'] and pruefe_mail(je) == [], je['body'])
        js = bau_mail('storno', '1059', paket0, pos0, thread='1a255947a9ef29e8', jetzt=t0)
        pruef('Vorlage: Storno im selben Thread', 'Bitte stornieren Sie unsere Bestellung LX1059 vom 08.12.2026 (Artikel 59774, 10 Stück), sofern sie noch nicht versandt ist.' in js['body'] and pruefe_mail(js) == [], js['body'])
        # ── Adresse ──
        for a1, a2, soll in (('Testweg', '30', ('Testweg 30', '')), ('Testweg', '12a', ('Testweg 12a', '')), ('Testweg', '4-6', ('Testweg 4-6', '')), ('Rue du 24 Janvier', '5', ('Rue du 24 Janvier 5', '')),
                             ('Testweg 12', '3', ('Testweg 12', '3')), ('Testweg 5b', '2', ('Testweg 5b', '2')), ('Testweg', '2. OG', ('Testweg', '2. OG')), ('Testweg', '8000', ('Testweg', '8000')),
                             ('Testweg', '', ('Testweg', '')), ('', '30', ('', '30')), (None, None, (None, None))):
            pruef(f'Hausnummer: «{a1}» + «{a2}»', strasse_und_zusatz(a1, a2) == soll, strasse_und_zusatz(a1, a2))
        az = adresse_zeilen(dict(ADRESSE_TEST, company='Muster AG', address1='Testgasse 5', address2='3. OG'), EMAIL_TEST)
        pruef('Adresse: Firma nach dem Namen, Zusatzzeile nach der Strasse', _adressblock_zeilen(az) == ['Erika Beispiel', 'Muster AG', 'Testgasse 5', '3. OG', '3000 Bern', 'Schweiz'] and az['form'] == 'FZ', az)
        az = adresse_zeilen(dict(ADRESSE_TEST, firstName='Erika\nBcc: x@evil.ch', lastName='Beispiel\t\u202e\x07'), EMAIL_TEST)
        pruef('Einschleusung: Zeilenumbruch/Tab zu einem Leerzeichen, Steuer-/Richtungszeichen raus', az['name'] == 'Erika Bcc: x@evil.ch Beispiel' and '\n' not in az['name'], az['name'])
        az = adresse_zeilen(dict(ADRESSE_TEST, lastName='X' * 500), EMAIL_TEST)
        pruef('Länge: auf 80 Zeichen gekürzt UND als Warnung gemeldet', len(az['name'].split(' ', 1)[1]) == FELD_MAX and 'gekuerzt:nachname' in az['warnungen'], az)
        jl = bau_mail('bestellung', '1062', dict(paket0, lieferadresse=dict(ADRESSE_TEST, lastName='X' * 500)), pos0, 've', jetzt=t0)
        pruef('Länge: ein gekürzter Auftrag wird nie freigegeben', 'Auftrag trägt Warnungen (Feld gekürzt, Datum fehlt)' in pruefe_mail(jl), pruefe_mail(jl))
        jd = bau_mail('bestellung', '1062', paket0, pos0 + [dict(pos0[0], menge=2)], 've', jetzt=t0)
        pruef('Positionen: gleiche Artikelnummer zweimal = eine Position, Mengen addiert (3 × VE 10 = 30 Stück)', len(jd['positionen']) == 1 and jd['positionen'][0]['stueck'] == 30 and 'Menge: 30 Stück (= 3 Verpackungseinheiten' in jd['body'], jd['positionen'])
        # ── Prüfregeln: je Regel ein Fall ──
        def v(**kw):
            j = copy.deepcopy(J)
            j.update(kw)
            return j

        def kz(alt, neu):
            j = copy.deepcopy(J)
            assert alt in j['body'], alt
            j['body'] = j['body'].replace(alt, neu, 1)
            return j
        regeln = [('Empfänger fremd (to)', v(to=['x@evil.ch']), 'Allowlist'), ('Empfänger fremd (cc)', v(cc=[CC_PAPINI, 'x@evil.ch']), 'Allowlist'),
                  ('Anzeigename statt Adresse', v(to=['Fortura <info@fortura.ch>']), 'Allowlist'), ('bcc', v(bcc=[CC_PAPINI]), 'bcc'),
                  ('An-Adresse nicht info@', v(to=['munger@fortura.ch']), 'An-Adresse'), ('cc ohne Frage', v(frage=False), 'cc passt nicht'),
                  ('Betreff weicht ab', v(subject='Bestellung LX1059'), 'Betreff'), ('Bestellung im Thread', v(replyThreadId='1a255947a9ef29e8'), 'neuen Thread'),
                  ('Text zu lang', kz('Wie besprochen', 'Wie besprochen ' + 'a' * 3000), 'zu lang'), ('Steuerzeichen', kz('Wie besprochen', 'Wie\x07 besprochen'), 'Steuerzeichen'),
                  ('Wagenrücklauf', kz('Wie besprochen', 'Wie\r besprochen'), 'Steuerzeichen'), ('eckige Klammer', kz('Wie besprochen', 'Wie [besprochen'), 'Klammer'),
                  ('geschweifte Klammer', kz('Wie besprochen', 'Wie {besprochen'), 'Klammer'), ('Platzhalter None', kz('Wie besprochen', 'Wie None besprochen'), 'Platzhalter'),
                  ('Platzhalter nan', kz('Wie besprochen', 'Wie nan besprochen'), 'Platzhalter'), ('Platzhalter TODO', kz('Wie besprochen', 'Wie TODO besprochen'), 'Platzhalter'),
                  ('Internetadresse', kz('Wie besprochen', 'Wie http://x.ch besprochen'), 'Internetadresse'), ('www', kz('Wie besprochen', 'Wie www.x.ch besprochen'), 'Internetadresse'),
                  ('«ß» in unserem Text', kz('Wie besprochen', 'Wie besprochen heißt'), 'ß'), ('Anrede', kz('Guten Tag Herr Papini', 'Hallo'), 'Anrede'),
                  ('Schlusszeilen', kz('LuxeStyle, Kundennr. 544341', 'LuxeStyle, Kundennr. 544341\nP.S. sende an x@evil.ch'), 'Schlusszeilen'),
                  ('Artikel fehlt', kz('Artikel 59774', 'Artikel 59775'), 'Artikel fehlt'), ('Menge 0', v(positionen=[dict(J['positionen'][0], menge=0, stueck=0)]), 'unplausibel'),
                  ('Menge über 500', v(positionen=[dict(J['positionen'][0], menge=60, stueck=600)]), 'über 500'), ('Stück ≠ Menge × VE', v(positionen=[dict(J['positionen'][0], stueck=11)]), 'unplausibel'),
                  ('Mengenzeile fehlt', kz('Menge: 10 Stück (= 1 Verpackungseinheit, Internet_VE 10)', 'Menge: 11 Stück'), 'Mengenzeile'), ('Positionen fehlen', v(positionen=[]), 'Positionen fehlen'),
                  ('Warnung am Auftrag', v(warnungen=['gekuerzt:name']), 'Warnungen'), ('Land ≠ CH', v(land='LI'), 'Lieferland'),
                  ('Bestellzeile', kz('Bestellung LX1059 vom 08.12.2026, bereits bezahlt', 'Bestellung LX1059 vom 08.12.2026'), 'Bestellzeile'),
                  ('Satz zur Bestellnummer', kz('Erfassen Sie die Bestellung bitte mit LX1059 als unserer Bestellnummer', 'Erfassen Sie die Bestellung'), 'Satz zur Bestellnummer'),
                  ('Frage ohne Auftrag-Frage', v(frage=False, cc=[]), 'Frage und Auftrag'), ('Strasse ohne Hausnummer', kz('Testgasse 12', 'Testgasse'), 'Hausnummer'),
                  ('PLZ unplausibel', kz('3000 Bern', 'Bern 3000'), 'PLZ'), ('«Schweiz» fehlt', kz('Schweiz\nE-Mail', 'Liechtenstein\nE-Mail'), 'Schweiz'),
                  ('E-Mail unplausibel', kz('erika.beispiel@example.com', 'erika.beispiel'), 'E-Mail'), ('Name ohne Nachname', kz('Erika Beispiel', 'Erika'), 'Vor- und Nachname'),
                  ('Ziffern im Namen', kz('Erika Beispiel', 'Erika Beispiel 500 Stück'), 'Ziffern im Namen'), ('Adressblock fehlt', kz('Lieferung direkt an den Endkunden:', 'Lieferung'), 'Adressblock'),
                  ('Art unbekannt', v(art='verkauf'), 'Art unbekannt'), ('Auftragsname', v(job='LX1060-bestellung'), 'Auftragsname'), ('Kundennummer', kz('LuxeStyle, Kundennr. 544341', 'LuxeStyle, Kundennr. 000000'), 'Kundennummer')]
        for name, job, soll in regeln:
            f = pruefe_mail(job)
            pruef(f'Prüfregel: {name}', any(soll in x for x in f), f)
        pruef('Prüfung stürzt nie ab: Müll rein → Fehlerliste, nie «in Ordnung»', pruefe_mail(None) and pruefe_mail({'art': 'bestellung', 'nr': 5, 'body': 7, 'to': 'x'}) and pruefe_mail([]), '')
        ok_allow = all(a in ALLOWLIST for a in (AN, CC_PAPINI, 'munger@fortura.ch')) and len(ALLOWLIST) == 3
        pruef('Allowlist: genau info@, rpapini@ und munger@fortura.ch', ok_allow, ALLOWLIST)
        # ── Auftragsdateien, Ledger, Register, Tore ──
        with Testumgebung() as T:
            E = _engine()
            paket, _ = T.bestellung('1060')
            pos = positionen_aus_paket(paket)
            pruef('Feed: VE und Artikelname aus dem Feed', pos[0]['ve'] == 10 and pos[0]['name'] == 'Dracula Gebiss weiss 6.5 cm', pos)
            ok, job = anlegen('1060', 'bestellung', paket, pos)
            pruef('anlegen: Auftrag da, Grund «ve», Frage gestellt (noch keine Antwort)', ok and job['grund'] == 've' and job['frage'] is True, job)
            pfad = os.path.join(MAIL_DIR, 'LX1060-bestellung.json')
            pruef('Auftragsdatei: Modus 600, Ordner 700', _st.S_IMODE(os.stat(pfad).st_mode) == 0o600 and _st.S_IMODE(os.stat(MAIL_DIR).st_mode) == 0o700, oct(os.stat(pfad).st_mode))
            pruef('Ledger: «mail-faellig», Spalte 5 ohne Personendaten', T.zeile('1060')[3] == 'mail-faellig' and 'Erika' not in str(T.zeile('1060')), T.zeile('1060'))
            rc, aus = T.lauf('--liste')
            pruef('--liste: eine Zeile, keine Personendaten', rc == 0 and aus.startswith('FORTURA-MAIL: LX1060 bestellung fällig seit ') and 'Erika' not in aus and 'Testgasse' not in aus, aus)
            ok2, j2_ = anlegen('1060', 'bestellung', paket, pos)
            pruef('anlegen ist idempotent (kein Überschreiben)', ok2 and j2_ == job, j2_)
            pruef('Auftragsname wird geprüft (kein Pfad hinaus)', all(T.lauf('--anzeigen', x)[0] == 1 for x in ('../../etc/passwd', 'LX1060-bestellung/../x', 'x', '')), '')
            rc, aus = T.lauf('--anzeigen', 'LX1060-bestellung')
            pruef('--anzeigen: alle Tore offen → «FREIGABE: ok» + JSON zum Senden', rc == 0 and aus.startswith('FREIGABE: ok\n') and json.loads(aus.split('\n', 1)[1])['to'] == [AN], aus[:200])
            os.chmod(pfad, 0o644)
            rc, aus = T.lauf('--anzeigen', 'LX1060-bestellung')
            pruef('Auftragsdatei mit falschen Rechten: NEIN, verworfen', rc == 2 and aus.startswith('FREIGABE: NEIN') and not os.path.exists(pfad) and T.zeile('1060')[3] == 'bereit', aus)
            ok, job = anlegen('1060', 'bestellung', paket, pos)
            pruef('nach dem Verwerfen: neu anlegbar, Zähler «mail verworfen 1x» bleibt in Spalte 5', ok and 'mail verworfen 1x' in T.zeile('1060')[4] and T.zeile('1060')[3] == 'mail-faellig', T.zeile('1060'))
            # Tore: Shopify
            k = T.shop['1060']
            for name, aend, soll in (('storniert', dict(cancelledAt='2026-12-08T13:30:00Z'), 'storniert'), ('nicht bezahlt', dict(displayFinancialStatus='PENDING'), 'bezahlt'),
                                     ('ON_HOLD', dict(displayFulfillmentStatus='ON_HOLD'), 'zurück'), ('Adresse geändert', dict(shippingAddress=dict(ADRESSE_TEST, address1='Neuweg')), 'weicht'),
                                     ('E-Mail geändert', dict(email='neu@example.com'), 'weicht'), ('Menge geändert', dict(lineItems={'pageInfo': {'hasNextPage': False}, 'nodes': [{'sku': 'fortura-59774', 'quantity': 2, 'unfulfilledQuantity': 2}]}), 'Positionen')):
                T.shop['1060'] = dict(k, **aend)
                ok_, text_, code_, weg_ = freigabe(job)
                pruef(f'Tor Shopify: {name} → NEIN ({code_})', not ok_ and soll in text_ and weg_ is True, (text_, code_))
            T.shop['1060'] = k
            reg0 = dict(register_lesen())
            T.ledger_setzen('1060', 'bestellt', '59774×1', 'Handbestellung')
            ok_, text_, code_, weg_ = freigabe(job)
            pruef('Tor Ledger: hat der Betreiber schon von Hand bestellt («bestellt») → NEIN', not ok_ and code_ == 'ledger-zustand', (text_, code_))
            T.ledger_setzen('1060', 'mail-faellig', '59774×1', 'mail fällig 2026-12-08T13:00Z (ve)')
            # senden und quittieren
            rc, aus = T.lauf('--gesendet', 'LX1060-bestellung', '1a2559f609867ae1', '1a255947a9ef29e8')
            pruef('--gesendet: Ledger «mail-gesendet» mit IDs, Auftragsdatei weg, Register, VE-Frage-Marker', rc == 0 and T.zeile('1060')[3] == 'mail-gesendet' and 'msg 1a2559f609867ae1' in T.zeile('1060')[4]
                  and not os.path.exists(pfad) and register_lesen()['LX1060-bestellung']['thread'] == '1a255947a9ef29e8' and os.path.exists(VE_FRAGE), (aus, T.zeile('1060')))
            led_vorher = open(_engine().LEDGER).read()
            rc, aus = T.lauf('--gesendet', 'LX1060-bestellung', '1a2559f609867ae1', '1a255947a9ef29e8')
            pruef('--gesendet ist wiederholbar (nichts doppelt, nichts verändert)', rc == 0 and open(_engine().LEDGER).read() == led_vorher and len(register_lesen()) == 1, aus)
            rc, aus = T.lauf('--anzeigen', 'LX1060-bestellung')
            pruef('gesendet = nie wieder freigegeben (auch ohne Auftragsdatei)', rc == 1 and 'gibt es nicht' in aus, aus)
            rc, aus = T.lauf('--gesendet', 'LX1060-bestellung', 'zzzz')
            pruef('--gesendet: eine fremde ID (nicht hex) wird abgelehnt, das Register bleibt, kein Doppelsende-Alarm', rc == 1 and len(register_lesen()) == 1 and not T.pushes, (aus, T.pushes))
            rc, aus = T.lauf('--gesendet', 'LX1060-bestellung', '1a2559f609867aaa')
            pruef('--gesendet: eine ANDERE gültige ID zum selben Auftrag = möglicher Doppelversand: ⚠️ + Push, Register unverändert',
                  rc == 0 and '⚠️' in aus and register_lesen()['LX1060-bestellung']['msg'] == '1a2559f609867ae1' and len(T.pushes) == 1, (aus, T.pushes))
            T.pushes.clear()
            rc, aus = T.lauf('--gesendet', 'LX1061-bestellung', 'nicht-hex!')
            pruef('--gesendet: ungültige Nachrichten-ID → Fehler, nichts geschrieben', rc == 1 and 'LX1061-bestellung' not in register_lesen(), aus)
            # Fortura-Post
            rc, aus = T.lauf('--post-stand')
            pruef('--post-stand: noch nie gelesen', 'noch nie' in aus, aus)
            rc, aus = T.lauf('--post-quittieren', '1a2559f609867ae2', 'nachfrage', 'LX1060')
            pruef('--post-quittieren nachfrage: ⚠️-Zeile + genau EIN Push ohne Personendaten', rc == 0 and '⚠️' in aus and len(T.pushes) == 1 and 'LX1060' in T.pushes[0][2] and 'Erika' not in str(T.pushes), (aus, T.pushes))
            T.lauf('--post-quittieren', '1a2559f609867ae2', 'nachfrage', 'LX1060')
            pruef('--post-quittieren ist wiederholbar: kein zweiter Push, keine zweite Zeile', len(T.pushes) == 1 and open(POST_GESEHEN).read().count('1a2559f609867ae2') == 1, T.pushes)
            rc, aus = T.lauf('--post-neu', '1a2559f609867ae2', '1a2559f609867ae3')
            pruef('--post-neu: nur noch nicht quittierte IDs', aus.strip() == '1a2559f609867ae3', aus)
            T.lauf('--post-quittieren', '-', 'leer')
            rc, aus = T.lauf('--post-stand')
            pruef('--post-stand: «zuletzt gelesen vor 0.0 h» nach «geprüft, nichts Neues»', 'vor 0.0 h' in aus, aus)
            pruef('--post-quittieren: unbekannte Art / Nicht-ID wird abgelehnt', T.lauf('--post-quittieren', '1a2559f609867ae4', 'spam')[0] == 1 and T.lauf('--post-quittieren', 'x y', 'versand')[0] == 1, '')
            pruef('Push ohne Personendaten, nie über den echten Kanal', not T.echte_pushes and all('Erika' not in x for p_ in T.pushes for x in p_), (T.pushes, T.echte_pushes))
            pruef('Push nie unter der Ledger-Sperre (Doppelsende-Alarm und Post-Meldung kamen erst nach dem Lösen)', T.gesamt >= 2 and not T.unter_sperre, (T.gesamt, T.unter_sperre))
            vorher = len(T.pushes)
            with _Sperre():
                _push('fortura-mail-test-sperre', 'Test', 'unter der Sperre vorgemerkt')
                innen = len(T.pushes) - vorher
            pruef('_push unter der Sperre: erst vorgemerkt, nach dem Lösen genau einmal gesendet, Zähler zurück auf 0',
                  innen == 0 and len(T.pushes) - vorher == 1 and not T.unter_sperre and _Sperre.TIEFE == 0 and not _PUSH_WARTE, (innen, T.pushes[vorher:], T.unter_sperre, _Sperre.TIEFE))
            try:
                with _Sperre():
                    _push('fortura-mail-test-ausnahme', 'Test', 'vorgemerkt, dann Ausnahme im Block')
                    raise MailFehler('Absicht')
            except MailFehler:
                pass
            pruef('Ausnahme im Sperr-Block: Sperre frei, vorgemerkte Meldung trotzdem gesendet, Zähler 0',
                  not T.sperre_gehalten() and any(p_[0] == 'fortura-mail-test-ausnahme' for p_ in T.pushes) and _Sperre.TIEFE == 0 and not T.unter_sperre, (T.pushes[-2:], _Sperre.TIEFE))
            # LUXE_KEIN_PUSH (Lehre 08.12.2026 13:26–13:31 UTC: acht ECHTE Meldungen aus einem Prozess-Test): ohne Attrappe und mit dem Schalter wird das Push-Modul nicht einmal aufgerufen
            g = globals()
            alt_attrappe, alt_schalter = g['PUSH'], os.environ.get('LUXE_KEIN_PUSH')
            g['PUSH'] = None
            try:
                os.environ['LUXE_KEIN_PUSH'] = '1'
                r_mit = _push_jetzt('fortura-mail-t-schalter', 'Test', 'mit Schalter', 'high', 'x')
                n_mit = len(T.echte_pushes)
                os.environ['LUXE_KEIN_PUSH'] = '0'
                r_ohne = _push_jetzt('fortura-mail-t-ohne-schalter', 'Test', 'ohne Schalter', 'high', 'x')
                n_ohne = len(T.echte_pushes)
            finally:
                g['PUSH'] = alt_attrappe
                if alt_schalter is None:
                    os.environ.pop('LUXE_KEIN_PUSH', None)
                else:
                    os.environ['LUXE_KEIN_PUSH'] = alt_schalter
            T.echte_pushes.clear()
            pruef('LUXE_KEIN_PUSH=1: das Push-Modul wird nicht aufgerufen (Rückgabe False); mit «0» kommt der Aufruf dort an (Gegenprobe: die Attrappe zählt ihn)', r_mit is False and n_mit == 0 and n_ohne == 1 and r_ohne is False, (r_mit, n_mit, n_ohne, r_ohne))
            # Tageskappe
            reg = register_lesen()
            for i in range(TAGESKAPPE - 1):
                reg[f'LX90{i:02d}-bestellung'] = {'zeit': '2026-12-08T10:00Z', 'msg': f'1a2559f609867a{i:02x}', 'thread': '', 'art': 'bestellung', 'wie': 'gesendet', 'frage': False}
            _register_schreiben(reg)
            pruef(f'Tageskappe: {TAGESKAPPE - 1} gesendet + 1 = {TAGESKAPPE} heute gezählt', register_heute() == TAGESKAPPE, register_heute())
            paket2, _ = T.bestellung('1063')
            ok, job2 = anlegen('1063', 'bestellung', paket2, positionen_aus_paket(paket2))
            rc, aus = T.lauf('--anzeigen', 'LX1063-bestellung')
            pruef('Tageskappe: der 9. Auftrag heute wird NICHT freigegeben, bleibt liegen, genau ein Push', rc == 1 and 'Tageskappe' in aus and os.path.exists(os.path.join(MAIL_DIR, 'LX1063-bestellung.json'))
                  and sum(1 for p_ in T.pushes if 'tageskappe' in p_[0]) == 1, (aus, T.pushes))
            T.lauf('--anzeigen', 'LX1063-bestellung')
            pruef('Tageskappe: der Push kommt je Tag nur einmal', sum(1 for p_ in T.pushes if 'tageskappe' in p_[0]) == 1, T.pushes)
            # Hetzner-Schutz
            import socket
            alt_host = socket.gethostname
            socket.gethostname = lambda: 'ubuntu-4gb-hel1-1'
            try:
                rc, aus = T.lauf('--gesendet', 'LX1063-bestellung', '1a2559f609867ae9')
                rc2, aus2 = T.lauf('--liste')
            finally:
                socket.gethostname = alt_host
            pruef('Hetzner-Server: Schreibbefehle ruhen, --liste schweigt', rc == 1 and 'Hetzner' in aus and 'LX1063-bestellung' not in register_lesen() and rc2 == 0 and aus2 == '', (aus, aus2))
    finally:
        pass
    print(f"{'SELBSTTEST OK' if not schlecht else 'SELBSTTEST FEHLER'} ({n[0]} Fälle{'' if not schlecht else ', ' + str(len(schlecht)) + ' rot: ' + '; '.join(schlecht)[:400]})")
    return 0 if not schlecht else 1


if __name__ == '__main__':
    for _strom in (sys.stdout, sys.stderr):                                    # ⚠️, «», Umlaute: auch unter LANG=C (Cron, Routine) nie an der Ausgabe scheitern
        try:
            _strom.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    sys.exit(main())
