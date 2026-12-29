#!/usr/bin/env python3
"""fortura_bestell_engine.py — jede bezahlte Bestellung mit Fortura-Ware löst die Fortura-Bestellung aus (05.10.2026).

Betreiber 05.10.: «jeder kauf muss auch automatisch auslösen bei fortuna». Bis heute: Fortura-Verkauf = Handbestellung im
Portal, die Ampel zeigte nur «KEIN CJ-Auftrag ⚠️». Fortura nimmt Bestellungen als XML (Opacc.ORDERS) im Ordner /home/ORDERS
auf webtransfer.fortura.ch (SYNO-FileStation über Port 443, dieselben Zugangsdaten wie der Feed) und legt Versandmeldungen
nach /home/DESADV. Die MUSTERDATEIEN hat Fortura nie geschickt (angefragt 22.07.) — ohne sie wird KEINE XML-Datei geraten.

STUFEN
  1 (jetzt, Standard): erkennen + vorbereiten. Je neue bezahlte, offene Bestellung mit `fortura-<ArtNr>`-Positionen:
    - Positionen (ArtNr = SKU ohne «fortura-», EAN, Menge) + Lieferadresse → /tmp/fortura_bestellungen/<nr>.json (600; Adresse
      NIE ins Repo — öffentlich), Ledger dropship/_fortura_bestellungen.tsv (nr, zeit, ArtNr×Menge, status — ohne Personendaten),
    - Ampel-Zeile «FORTURA: #nr bereit — im Portal bestellen: ArtNr×Menge …» (bis der Betreiber «bestellt» quittiert:
      `python3 automation/fortura_bestell_engine.py --bestellt <nr> [Fortura-Auftragsnr]`).
  2 (AKTIV seit 06.10.2026, Schalter dropship/_fortura_xml_aktiv; Muster von Fortura 06.10. in dropship/fortura/):
    `fortura_xml.bau_orders_xml` baut Opacc.ORDERS (DOC_NO = LX<nr>), prüft Pflichtfelder + Gerüst gegen das Template und legt
    ORDERS_LX<nr>.xml per SYNO.FileStation.Upload nach /home/ORDERS (overwrite=false; vorher Liste → nie doppelt).
    Status «xml-hochgeladen»; jeder Lauf liest /home/DESADV (Opacc.DELVRY, ORDER_NO = LX<nr>) → Status «versandt» + DPD-Tracking
    in der Ampel. Fehlt ein Pflichtfeld/Zugang → KEIN Upload, Ampel «⚠️ … im Portal bestellen» wie Stufe 1.
Gemischte Bestellungen (CJ + Fortura): nur die Fortura-Positionen hier; CJ-Teil bleibt beim CJ-Automaten.
Endstatus nach Lieferschein (13.10.2026): erfuellt · teilgeliefert (fehlt …) · abweichend (Ersatzartikel/fremde Nummer/unlesbare
Menge/Mehrlieferung — Shopify-Position bleibt offen, ⚠️-Zeile in JEDEM Lauf bis `--geklaert <nr>`).
  python3 automation/fortura_bestell_engine.py            → Ampel-Zeile(n), schreibt Ledger/Pakete
  python3 automation/fortura_bestell_engine.py --geklaert <nr>   → «abweichend» von Hand geklärt (Zeile verschwindet)
  python3 automation/fortura_bestell_engine.py --geklaert <nr>   → auch für «teilgeliefert»/«versandt»/«storniert-xml» (Storno-Mail an Fortura geschickt)
  python3 automation/fortura_bestell_engine.py --erneut <nr>     → «xml-unterwegs» (Absturz zwischen Senden und Quittung) von Hand freigeben: neu senden
  python3 automation/fortura_bestell_engine.py --selbsttest      → Stufe 2 ohne Netz (Fortura + Shopify gespielt)

HÄRTUNG 20.10.2026 (Prüferbefunde zu #1027, Runde «weiter»): (1) Upload-TOR: XML nur für Bestellungen, die JETZT in Shopify bezahlt+offen sind
und deren Positionen dem Paket gleichen (`offen` aus main) — storniert/erstattet/teilerstattet/geändert → NICHT senden, Warnzeile; (2) AT-MOST-ONCE:
Ledger «xml-unterwegs» wird VOR dem Upload geschrieben (ein Absturz/Timeout nach dem Senden hätte sonst beim nächsten Lauf, wenn Fortura die Datei
schon abgeholt hat, eine zweite Bestellung ausgelöst); (3) Feed-Plausibilität (≥ FEED_MIN_ZEILEN Zeilen, ≤ FEED_MAX_ALTER_H alt) und KEIN Rückfall
auf den Tages-Feed, wenn der frische Feed lesbar ist, aber die Spalte fehlt; (4) Abruf-Timeout unter dem Aufrufer-Timeout (120 s) mit Prozessgruppen-Kill;
(5) die Verfolgung endet nur mit Erstattungsbeleg; (6) die 24-h-Warnung zählt Werktage (Fortura arbeitet Mo–Fr).

HÄRTUNG 08.12.2026 (Betriebs-Prüfer, dropship/automation-verbessern-0812/FORTURA-PRUEFUNG-0812.md → Bau: FORTURA-BAU-0812.md): (F1) Handy-Meldungen über betreiber_push (einmal je Schlüssel):
«bereit»/«xml-unterwegs» länger als 45 min, Ware nicht lagernd, Zugang weg/abgelehnt, kein Lieferschein (24 Werktags-h; ab 15.12. 12 Werktags-h, spätestens 23.12. 10 Uhr Ortszeit), Land LI —
dazu der Totmann-Wächter fortura_totmann_wache.py (Lauf-Stempel STEMPEL); (F4) Zeitgrenzen an einer Stelle (fortura_xml.ZEIT_*, Aufrufer `timeout 240`), Upload-Fehlerbild als Zustandsmaschine
(nachweislich nichts angekommen → zurück auf «bereit»; unklar → «xml-unterwegs vN», eine einzige belegte Wiederholung); (F5) Sendung auch ohne Trackingnummer; (F6) auf dem Hetzner-Server ruht
die Engine; (F8) Land LI wird gehalten, nicht darstellbare Zeichen blockieren. Passwort nie in argv (F7): fortura_xml.anmelden() und fortura_fetch_feed.sh.

NACHBESSERUNG RUNDE 1 (08.12.2026, Prüfer-Bericht FORTURA-PRUEFUNG-0812.md): (1) «nicht lagernd» wird in JEDEM Lauf neu vorgemerkt (ein Kanalausfall im Übergangslauf verlor die Meldung für immer);
(2) alle Handy-Meldungen werden nur VORGEMERKT und ZULETZT gesendet (push_senden: nach Bestellschleife, Lieferscheinen, Ledger, Ausgabe und Lauf-Stempel), in einem eigenen Prozess mit hartem
Zeitbudget fortura_xml.ZEIT_PUSH für ALLE zusammen, nach dem ersten Fehlschlag wird der Rest des Laufs übersprungen; (5) ein abgelehntes/gesperrtes Login wird für dieselben Zugangsdaten 6 h
nicht wiederholt (fortura_zugang.login_sperre); (6) die automatische Upload-Wiederholung wartet mindestens UPLOAD_WIEDERHOLEN_MIN_ALTER_MIN Minuten.
"""
import json, os, re, socket, sys, time, datetime as dt
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from kaufwille_zeile import gql
import fortura_xml as _fxm      # Zeitgrenzen und Fristen stehen dort an EINER Stelle (ZEIT_*, LIEFERSCHEIN_*)

LEDGER = os.path.join(REPO, 'dropship', '_fortura_bestellungen.tsv')
PAKETE = '/tmp/fortura_bestellungen'
SPERRE = os.environ.get('FORTURA_SPERRE', '/tmp/fortura_engine.lock')
FEED_MIN_ZEILEN = 15000        # echter Feed: 20'228 Zeilen (20.10.2026); ein abgeschnittener/leerer Feed ist kein Bestandsbeweis
FEED_MAX_ALTER_H = 30          # der Tages-Feed kommt täglich; älter als 30 h = Abruf ist ausgefallen → Bestand unbekannt
FEED_FRISCH = '/tmp/fortura_feed_bestellung.csv'
FEED_ABRUF_TIMEOUT = _fxm.ZEIT_FEED   # Sekunden (30; gesund 17 s); MUSS weit unter dem Aufrufer-Timeout liegen (engine_keepalive.sh: timeout 240 = fortura_xml.ZEIT_ENGINE). Länger → Rückfall auf den plausiblen Tages-Feed
STEMPEL = os.environ.get('FORTURA_STEMPEL', '/tmp/fortura_engine_lauf.json')    # Lauf-Stempel (600) für den Totmann-Wächter: gestartet / beendet / rc / zugang / offen
HALT_STATI = ('ON_HOLD', 'REQUEST_DECLINED', 'RESTOCKED', 'FULFILLED')   # Fulfillment-Status, bei dem NICHT bestellt wird (Betreiber hält die Ware zurück / schon erledigt)
# Reihenfolge der Zustände: bei doppelten Ledger-Zeilen (git-merge --union zweier Rechner) gewinnt der WEITERE Zustand, nie «bereit» über «xml-hochgeladen»
RANG = {'bereit': 0, 'nicht-lagernd': 1, 'xml-unterwegs': 2, 'xml-hochgeladen': 3, 'bestellt': 3, 'versandt': 4, 'teilgeliefert': 5, 'abweichend': 5,
        'erfuellt': 6, 'geklaert': 6, 'storniert-xml': 6, 'storniert': 7}
Q = ('{orders(first:30,query:"financial_status:paid AND status:open AND created_at:>=2026-10-01",sortKey:CREATED_AT,reverse:true){pageInfo{hasNextPage} nodes{'
     'name createdAt cancelledAt closedAt displayFulfillmentStatus email shippingAddress{name firstName lastName company address1 address2 zip city countryCodeV2 phone} '
     'lineItems(first:30){pageInfo{hasNextPage} nodes{sku title quantity unfulfilledQuantity variant{barcode}}}}}}')


def _sperre_holen():
    """28.10.2026 (Zweitmeinung Codex, am echten Code nachgestellt): NUR EIN Lauf zugleich auf diesem Rechner. Zwei überlappende Läufe (Stundenlauf + Handlauf) lasen beide «bereit»,
    der zweite lud dieselbe Bestellung noch einmal hoch, sobald Fortura die erste Datei abgeholt hatte (Ordner leer, `overwrite=false` greift nur bei vorhandener Datei) = zweite Lieferantenbestellung.
    flock fällt mit dem Prozess weg (auch bei Kill/Timeout, `engine_keepalive.sh: timeout 120`). Rückgabe: offene Datei (festhalten!), None = anderer Lauf aktiv,
    'ohne' = Sperre nicht möglich (z. B. /tmp nicht beschreibbar): dann weiterlaufen, Bestellungen dürfen nicht an der Sperre scheitern.
    GRENZE: gilt je Rechner. Zwei Rechner mit eigenem Ledger schützt dies nicht; dort bleibt der frisch gelesene Ordner und das Ledger (siehe eine()).
    08.12.2026: auf dem Hetzner-Server (Hostname ubuntu-4gb-*) beendet sich die Engine VOR dieser Sperre (ist_hetzner_server, FORTURA_AUCH_SERVER=1 hebt es auf), bis ein gemeinsamer Shopify-Marker existiert."""
    try:
        import fcntl
        f = open(SPERRE, 'a')
    except (OSError, ImportError):
        return 'ohne'
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def ledger():
    d = {}
    if os.path.exists(LEDGER):
        for z in open(LEDGER, encoding='utf-8'):
            t = z.rstrip('\n').split('\t')
            if len(t) >= 4 and t[0] != 'nr':
                # 20.10.2026 (Prüfer): zwei Zeilen derselben Bestellung (git-merge --union) → der weitere Zustand gewinnt, bei Gleichstand die spätere
                if t[0] not in d or RANG.get(t[3], 0) >= RANG.get(d[t[0]][3], 0):
                    d[t[0]] = t
    return d


def schreibe(d):
    """Atomar (Temp-Datei im selben Ordner + fsync + os.replace): ein Kill/ENOSPC mitten im Schreiben darf das Ledger nie leeren — es ist der
    einzige Schutz gegen eine zweite Bestellung bei Fortura (20.10.2026, Prüfer)."""
    tmp = LEDGER + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write('nr\tzeit\tpositionen\tstatus\tfortura_auftrag\n')
        for t in sorted(d.values()):
            f.write('\t'.join((t + [''] * 5)[:5]) + '\n')
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, LEDGER)


def paket_schreiben(p, paket):
    """Paket (Adresse!) atomar ablegen, 600."""
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(paket, f, ensure_ascii=False, indent=1)
        f.flush(); os.fsync(f.fileno())
    os.chmod(tmp, 0o600)
    os.replace(tmp, p)


SCHALTER = os.path.join(REPO, 'dropship', '_fortura_xml_aktiv')
NOTIFY = os.environ.get('NOTIFY', '1') == '1'     # wie cj_fulfill_engine: Shopifys normale Versandbestätigung an die Kundin


def sendung_eintragen(nr, tracking, geliefert, nur_pruefen=False, mail=True):
    """06.10.2026: DPD-Tracking aus dem Fortura-Lieferschein als Sendung in Shopify — NUR die Fortura-Positionen
    (gemischte Bestellungen: CJ-Teil bleibt offen für den CJ-Automaten), Menge = geliefert laut DELVRY.
    geliefert: {artnr: menge}. Rückgabe (ok, text).
    08.12.2026 (Prüfer F5): Der ECHTE Lieferschein von Fortura hat eine leere Trackingliste (`<TRACKING_NO></TRACKING_NO>`). Bisher legte die Engine dann KEINE Sendung an
    (nur_pruefen) — die Kundin bekam keine Versandmail. Jetzt wird die Sendung auch OHNE Nummer angelegt (fulfillmentCreate, notifyCustomer wie im Pfad mit Nummer,
    nur ohne trackingInfo), sobald die gelieferten Mengen es tragen. Idempotent: ist keine Fortura-Position mehr offen (Sendung von Hand oder von einem früheren Lauf
    eingetragen), ist das erledigt (ok) — es wird nie ein zweites Mal angelegt; ist nichts geliefert (alle Mengen 0), wird keine Sendung angelegt (nicht ok).
    nur_pruefen=True schreibt nichts (nur noch für Trockenläufe; die Engine selbst übergibt es nicht mehr).
    Vorgeschichte 25.11.2026 (#1031): Lieferschein ohne Tracking + Sendung schon von Hand eingetragen = erledigt statt Dauerwarnung — diese Regel («keine offene Position → ok») bleibt."""
    q = ('query($q:String!){orders(first:1,query:$q){nodes{id name fulfillmentOrders(first:10){nodes{id status '
         'lineItems(first:50){nodes{id remainingQuantity lineItem{sku}}}}}}}}')
    o = (gql(q, {'q': f'name:#{nr}'})['orders']['nodes'] or [None])[0]
    if not o:
        return False, 'Bestellung nicht gefunden'
    gruppen = []
    rest = {k: int(v) for k, v in geliefert.items()}     # 28.10.2026 (Zweitmeinung Codex): die gelieferte Menge je Nummer wird verbraucht, nicht jeder gleichen SKU-Position voll zugeteilt
    for fo in o['fulfillmentOrders']['nodes']:
        if fo['status'] not in ('OPEN', 'IN_PROGRESS', 'SCHEDULED'):
            continue
        teile = []
        for li in fo['lineItems']['nodes']:
            sku = (li['lineItem'] or {}).get('sku') or ''
            # 13.10.2026 Nachtrag (N2): geliefert ist nach norm_artnr geschlüsselt (führende Nullen/Leerraum egal)
            key = _fx().norm_artnr(sku[8:]) if sku.startswith('fortura-') else None
            menge = min(rest.get(key, 0), li['remainingQuantity']) if key is not None else 0
            if menge > 0:
                rest[key] -= menge
                teile.append({'id': li['id'], 'quantity': menge})
        if teile:
            gruppen.append({'fulfillmentOrderId': fo['id'], 'fulfillmentOrderLineItems': teile})
    if nur_pruefen:
        return (False, 'Lieferschein ohne Tracking — Fortura-Position in Shopify noch offen') if gruppen else (True, 'bereits eingetragen (Lieferschein ohne Tracking)')
    if not gruppen:
        if not tracking:
            if not any(int(v) > 0 for v in geliefert.values()):
                return False, 'Lieferschein ohne gelieferte Menge (alle Mengen 0)'
            return True, 'bereits eingetragen (Lieferschein ohne Tracking)'
        return False, 'keine offene Fortura-Position'
    m = ('mutation($f:FulfillmentInput!){fulfillmentCreate(fulfillment:$f){fulfillment{status trackingInfo{number company}} '
         'userErrors{message}}}')
    sendung = {'lineItemsByFulfillmentOrder': gruppen, 'notifyCustomer': bool(NOTIFY and mail)}
    if tracking:
        sendung['trackingInfo'] = {'company': 'DPD', 'numbers': tracking}
    r = gql(m, {'f': sendung})['fulfillmentCreate']
    if r['userErrors']:
        return False, r['userErrors'][0]['message'][:120]
    return True, f"Sendung {r['fulfillment']['status']}" + (f" · DPD {','.join(tracking)}" if tracking else ' · ohne Trackingnummer')


def _fx():
    import fortura_xml
    return fortura_xml


def _tage_seit(datum, heute=None):
    """Lieferschein-Datum «12.12.2026» → Tage bis heute; unlesbar → 0 (dann gilt der Normalweg mit Versandmail)."""
    try:
        tag = dt.datetime.strptime(str(datum or '').strip(), '%d.%m.%Y').date()
    except ValueError:
        return 0
    return ((heute or dt.datetime.now(dt.timezone.utc).date()) - tag).days


def feed_pruefen(pfad, jetzt=None):
    """Ist dieser Feed als Bestandsbeweis brauchbar? → (ok, Grund). Prüft Zeilenzahl (≥ FEED_MIN_ZEILEN) und Alter (≤ FEED_MAX_ALTER_H)."""
    try:
        alter_h = ((jetzt or time.time()) - os.path.getmtime(pfad)) / 3600
        with open(pfad, 'rb') as f:
            zeilen = sum(1 for _ in f)
    except OSError as e:
        return False, f'nicht lesbar ({e.__class__.__name__})'
    if zeilen < FEED_MIN_ZEILEN:
        return False, f'nur {zeilen} Zeilen (< {FEED_MIN_ZEILEN}, abgeschnitten?)'
    if alter_h > FEED_MAX_ALTER_H:
        return False, f'{alter_h:.0f} h alt (> {FEED_MAX_ALTER_H} h, Abruf ausgefallen?)'
    return True, ''


def frischer_feed():
    """20.10.2026: frischer Feed für die Bestandsprüfung VOR dem XML-Upload (der Tages-Feed ist bis 24 h alt). Pfad oder None.
    Ein gescheiterter oder unplausibler Abruf ist kein Fehler: dann prüft stufe2 gegen den vorhandenen Tages-Feed (selbst geprüft).
    Härtung: Timeout unter dem Aufrufer-Timeout, Prozessgruppe wird bei Zeitüberschreitung beendet (kein verwaister curl), Ziel vorher gelöscht
    (nie ein alter Feed unter frischem Namen), Zeilenzahl/Alter geprüft."""
    import subprocess, signal
    ziel = FEED_FRISCH
    try:
        if os.path.exists(ziel):
            os.remove(ziel)
        pr = subprocess.Popen(['bash', os.path.join(HIER, 'fortura_fetch_feed.sh'), ziel], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            rc = pr.wait(timeout=FEED_ABRUF_TIMEOUT)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(pr.pid, signal.SIGKILL)
            except OSError:
                pass
            pr.wait()
            return None
        return ziel if rc == 0 and os.path.getsize(ziel) > 1_000_000 and feed_pruefen(ziel)[0] else None
    except Exception:
        return None


OFFEN_STATI = ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'bestellt', 'versandt', 'storniert-xml')   # «offen» für Stufe 2 UND für den Totmann-Wächter (fortura_totmann_wache.py pinnt dieselbe Liste per Test)
# 29.12.2026 (#1059): «bestellt» (per Mail/von Hand bestellt) gehört dazu. Ohne das las niemand den Lieferschein: er lag ab 10.12. samt DPD-Nummer bei Fortura, der Shop zeigte 19 Tage «offen».
WARTET_AUF_LIEFERSCHEIN = ('xml-hochgeladen', 'xml-unterwegs', 'bestellt')   # die Bestellung liegt bei Fortura, der Lieferschein fehlt noch
VERSANDMAIL_MAX_TAGE = 4                # Lieferschein älter als das: Sendung OHNE Shopify-Versandmail eintragen («unterwegs» wäre falsch, das Paket ist längst da; DPD meldet sich bei der Kundin selbst)
ABSICHT = ('haelt-shopify', 'li')       # Gründe, aus denen eine «bereit»-Bestellung ABSICHTLICH nicht gesendet wird (storniert/zurückgehalten; LI hat seinen eigenen Push): kein «hängt»-Alarm
PUSH = None                             # Test-Haken (im Prozess): Ersatz für den ganzen Versand — betreiber_push.senden(schluessel, titel, text, prio=, tags=) → True/False
PUSH_BEFEHL = None                      # Test-Haken: argv-Liste des Versand-Kindprozesses statt des echten (z. B. ein hängender Prozess = ausgefallener Kanal)
PUSH_ORT = os.environ.get('FORTURA_PUSH_ORT') or None   # Ordner, aus dem der Kindprozess betreiber_push importiert (None = HIER); nur für Tests (Wegwerf-Ordner mit einer Attrappe)
PUSH_WARTE = []                         # Handy-Meldungen DIESES Laufs [(schluessel, titel, text, prio, tags)]: gesendet wird erst in push_senden(), ganz am Ende
PUSH_STAND = {'grund': ''}              # warum die letzte Meldung nicht zugestellt wurde (für die eine Zeile am Ende)
PUSH_RESERVE_S = 10                     # so viele Sekunden vor ZEIT_ENGINE beginnt keine Meldung mehr: der Lauf beendet sich selbst, der Aufrufer-Timeout erschlägt ihn nie beim Senden
PUSH_MIN_REST_S = 1.0                   # weniger Restzeit als das: keinen Versuch mehr anfangen
LETZTER_LAUF = {}                       # was stufe2() dem Lauf-Stempel in main() mitgibt (zugang: ok|weg|abgelehnt|gesperrt|unklar|netz)
# Der Versand-Kindprozess (derselbe Text steht in fortura_totmann_wache.py; ein Test pinnt beide): betreiber_push.senden macht bis zu 3 Versuche mit je 20 s Zeitgrenze und 3+6+9 s Pause (bis 78 s
# JE Meldung). In einem EIGENEN Prozess lässt sich das hart begrenzen (SIGKILL der Prozessgruppe) — ein Signal im eigenen Prozess unterbräche eine hängende Namensauflösung nicht.
PUSH_KIND = ('import sys\n'
             'sys.path.insert(0, sys.argv[1])\n'
             'from betreiber_push import senden\n'
             'sys.exit(0 if senden(sys.argv[2], sys.argv[3], sys.argv[4], prio=sys.argv[5], tags=sys.argv[6]) else 1)\n')


def _push_kind(schluessel, titel, text, prio, tags, frist):
    """betreiber_push.senden in einem eigenen Prozess (eigene Sitzung), nach `frist` Sekunden mit SIGKILL beendet. True = zugestellt (oder schon früher zugestellt),
    False = nicht zugestellt (PUSH_STAND['grund'] sagt warum: Zeitgrenze, oder die letzte Ausgabezeile des Prozesses — Ausgabe UND Fehlerausgabe —, z. B. «kein ntfy-Thema» oder die Ausnahme eines Absturzes)."""
    import subprocess, signal
    befehl = PUSH_BEFEHL or [sys.executable, '-B', '-c', PUSH_KIND, PUSH_ORT or HIER, schluessel, titel, text, prio, tags]
    pr = subprocess.Popen(befehl, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True, text=True, errors='replace')
    try:
        aus, _ = pr.communicate(timeout=max(float(frist), 0.1))
    except subprocess.TimeoutExpired:
        try:
            os.killpg(pr.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            pr.communicate(timeout=5)
        except Exception:
            pass
        PUSH_STAND['grund'] = f'Zeitgrenze {float(frist):.0f} s erreicht'
        return False
    if pr.returncode == 0:
        return True
    zeilen = [z.strip() for z in (aus or '').splitlines() if z.strip()]
    PUSH_STAND['grund'] = zeilen[-1][:100] if zeilen else f'Versand endete mit Code {pr.returncode}'
    return False


def _push(schluessel, titel, text, prio='high', tags='package', frist=None):
    """EINE Handy-Meldung SOFORT senden, EINMAL je Schlüssel (betreiber_push führt das Ledger dropship/_betreiber_push.txt). Höchstens zwei Zeilen. Jeder Fehler hier hält die Engine nie auf
    (Rückgabe False); der echte Versand ist durch `frist` (Standard fortura_xml.ZEIT_PUSH) hart begrenzt. Die Engine selbst ruft das nie mitten im Lauf auf, sondern über _push_vormerken/push_senden."""
    text = '\n'.join(z[:120] for z in str(text).split('\n')[:2])
    try:
        if PUSH is not None:
            return bool(PUSH(schluessel, titel, text, prio=prio, tags=tags))
        return _push_kind(schluessel, titel, text, prio, tags, _fxm.ZEIT_PUSH if frist is None else frist)
    except Exception as e:
        print(f'   (Push {schluessel} gescheitert: {e.__class__.__name__})', flush=True)
        return False


def _push_vormerken(schluessel, titel, text, prio='high', tags='package'):
    """Meldung für das ENDE des Laufs vormerken (nie mitten in der Bestellschleife senden: ein ausgefallener Kanal darf keine Bestellung aufhalten). Je Schlüssel höchstens einmal je Lauf."""
    if not any(p[0] == schluessel for p in PUSH_WARTE):
        PUSH_WARTE.append((schluessel, titel, text, prio, tags))


def push_senden(bis=None):
    """Sendet die vorgemerkten Handy-Meldungen dieses Laufs — ZULETZT. Alle zusammen höchstens fortura_xml.ZEIT_PUSH Sekunden (und nie über `bis` = Zeitpunkt time.monotonic(), die Engine
    übergibt ZEIT_ENGINE − Reserve); nach dem ersten Fehlschlag wird der Rest dieses Laufs übersprungen (der Kanal ist dann gestört, der nächste Lauf versucht es mit denselben Schlüsseln erneut:
    betreiber_push vermerkt nur Zugestelltes). Rückgabe: Anzahl zugestellt. Nichts vorgemerkt → keine Ausgabe."""
    liste = list(PUSH_WARTE)
    PUSH_WARTE.clear()
    if not liste:
        return 0
    budget = _fxm.ZEIT_PUSH
    ende = time.monotonic() + budget
    if bis is not None:
        ende = min(ende, bis)
    zugestellt = 0
    PUSH_STAND['grund'] = ''
    for schluessel, titel, text, prio, tags in liste:
        rest = ende - time.monotonic()
        if rest < PUSH_MIN_REST_S:
            PUSH_STAND['grund'] = PUSH_STAND['grund'] or 'Zeitbudget des Laufs verbraucht'
            break
        if not _push(schluessel, titel, text, prio, tags, frist=rest):
            PUSH_STAND['grund'] = PUSH_STAND['grund'] or 'Kanal gestört'
            break
        zugestellt += 1
    if zugestellt < len(liste):
        print(f"   (Handy-Meldungen: {len(liste) - zugestellt} von {len(liste)} nicht zugestellt — {PUSH_STAND['grund']}; der nächste Lauf versucht es erneut)", flush=True)
    return zugestellt


def _t1(t):
    """Zeitpunkt aus Ledger-Spalte 2 («2026-12-08T10:15Z») oder None."""
    try:
        return dt.datetime.fromisoformat(str(t[1]).replace('Z', '+00:00'))
    except (ValueError, IndexError, TypeError):
        return None


def _unterwegs(t4):
    """Ledger-Spalte 5 eines «xml-unterwegs»: «ORDERS_LX1234.xml · v2 · angekommen» → (Dateiname, Versuche, Synology-hat-bestätigt).
    Alt-Zeilen (nur der Dateiname) zählen als EIN Versuch mit unbekanntem Ausgang."""
    teile = [x.strip() for x in str(t4 or '').split(' · ')]
    v = 1
    for x in teile[1:]:
        m = re.fullmatch(r'v(\d+)', x)
        if m:
            v = int(m.group(1))
    return teile[0], v, 'angekommen' in teile[1:]


def _unterwegs_text(name, versuch, angekommen=False):
    return f'{name} · v{versuch}' + (' · angekommen' if angekommen else '')


def _aelteste_offene(led):
    """(nr, Anzahl) der ältesten offenen Fortura-Bestellung (nach Ledger-Zeit) oder (None, 0)."""
    offene = sorted((str(t[1]), nr) for nr, t in led.items() if t[3] in OFFEN_STATI)
    return (offene[0][1], len(offene)) if offene else (None, 0)


URSACHEN = {'paket-fehlt': 'Bestellpaket fehlt', 'haelt-paket': 'Bestellung seit dem Paket geändert/unvollständig', 'bestand-unbekannt': 'Bestand nicht prüfbar',
            'xml-fehler': 'XML unvollständig oder Zeichen nicht darstellbar', 'nicht-gesendet': 'Upload scheitert', 'unklar': 'Upload ohne lesbare Antwort',
            'nicht-zurueckgelesen': 'Datei nicht zurücklesbar', 'fehler': 'Verarbeitungsfehler', 'ledger-fremd': 'anderer Lauf aktiv'}


def meldungen_pruefen(led, gruende, zugang, jetzt=None, server_lesbar=True):
    """Handy-Meldungen dieses Laufs (08.12.2026, Prüfer F1/R1) VORMERKEN (push_senden sendet sie zuletzt, mit Zeitbudget). Schlüssel fest je Ereignis und Bestellung → jede Meldung höchstens einmal (nie Dauerfeuer):
      fortura-zugang-<weg|abgelehnt|gesperrt>-<Datum>-LX<älteste offene>   Zugang weg/abgelehnt, solange mindestens eine Bestellung offen ist (je Tag einmal)
      fortura-LX<nr>-haengt-bereit | -haengt-xml-unterwegs                «bereit»/«xml-unterwegs» länger als PUSH_HAENGT_MIN (Standard 45 min), nicht absichtlich gehalten
      fortura-LX<nr>-kein-lieferschein                                     Frist überschritten (24 Werktags-h; ab 15.12. 12 Werktags-h, spätestens 23.12. 10 Uhr)
    «nicht-lagernd» (jeden Lauf neu vorgemerkt, solange die Bestellung so steht: main()) und «LI» (eine()) kommen aus ihren eigenen Stellen (fortura-LX<nr>-nicht-lagernd / -land-LI). Rechnet nur mit Ledger, Zeit und den Gründen dieses Laufs:
    braucht den Fortura-Server NICHT (er kann ja gerade das Problem sein). Text je Meldung höchstens zwei Zeilen: was los ist + «die Sitzung kümmert sich»."""
    import fortura_xml as fx
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    heute = jetzt.strftime('%Y-%m-%d')
    art = (zugang or {}).get('art')
    aelteste, anzahl = _aelteste_offene(led)
    if art in ('weg', 'abgelehnt', 'gesperrt') and aelteste:
        satz = {'weg': 'Fortura-Zugang fehlt (Zugangsdatei weg)', 'abgelehnt': 'Fortura lehnt das Passwort ab',
                'gesperrt': 'Fortura sperrt unsere IP (Auto-Block)'}[art]
        todo = 'Die Sitzung wartet und meldet sich nicht erneut an.' if art == 'gesperrt' else 'Die Sitzung stellt ihn aus der Zugangsmail wieder her.'
        _push_vormerken(f'fortura-zugang-{art}-{heute}-LX{aelteste}', 'Fortura: Zugang', f'{satz} — {anzahl} Bestellung(en) offen, älteste #{aelteste}.\n{todo}')
    for nr, t in sorted(led.items()):
        t0 = _t1(t)
        if t[3] in ('bereit', 'xml-unterwegs') and t0 is not None and gruende.get(nr) not in ABSICHT:
            minuten = (jetzt - t0).total_seconds() / 60
            if minuten >= fx.PUSH_HAENGT_MIN:
                if t[3] == 'bereit':
                    ursache = URSACHEN.get(gruende.get(nr)) or ('Fortura nicht erreichbar oder Zugang' if art not in (None, 'ok') else 'Ursache siehe Aufseher-Zeile')
                    text = f'#{nr} wartet seit {minuten:.0f} Min. auf den Versand an Fortura ({ursache}).\nDie Sitzung kümmert sich.'
                else:
                    text = f'#{nr}: Bestelldatei vor {minuten:.0f} Min. gesendet, Eingang bei Fortura unklar.\nNichts doppelt bestellen — die Sitzung prüft es.'
                _push_vormerken(f'fortura-LX{nr}-haengt-{t[3]}', f'Fortura #{nr}: hängt', text)
        if t[3] in ('xml-hochgeladen', 'bestellt') and t0 is not None:
            ueber, frist = fx.lieferschein_ueberfaellig(t0, jetzt)
            if ueber:
                std = fx.werktag_stunden(t0, jetzt)
                zusatz = '' if server_lesbar else ' (Fortura-Server nicht lesbar)'
                _push_vormerken(f'fortura-LX{nr}-kein-lieferschein', f'Fortura #{nr}: kein Lieferschein',
                                f'#{nr}: seit {std:.0f} Werktags-Std. kein Lieferschein{zusatz} — {frist}.\nDie Sitzung bereitet die Nachfrage bei Fortura vor, du sendest sie.')


def stufe2(led, zeilen, offen, gehalten=None, push_am_ende=False):
    """XML-Upload für «bereit», DESADV-Rücklauf für «xml-hochgeladen». Ersetzt die Stufe-1-Zeilen der betroffenen Bestellungen.
    offen = {nr: {norm_artnr: menge}} der Bestellungen, die JETZT in Shopify bezahlt+offen sind und Fortura-Positionen offen haben (aus main()).
    gehalten = {nr: Grund} für Bestellungen, die zwar in der Liste stehen, aber nicht bestellt werden dürfen (storniert/geschlossen/ON_HOLD …).
    `offen` ist ein Pflicht-Parameter (kein Default): wer das Tor vergisst, bekommt einen TypeError statt eines stillen Uploads.
    08.12.2026: danach (auch bei Ausnahme und bei gescheitertem Login) die Handy-Meldungen dieses Laufs (meldungen_pruefen) — vorgemerkt, nie mitten in der Schleife gesendet.
    push_am_ende=False (Direktaufruf, Tests): stufe2 sendet sie selbst am Schluss (push_senden). main() übergibt True und sendet NACH Ledger, Ausgabe und Lauf-Stempel (Prüfer-Nachbesserung Mangel 2)."""
    gehalten = gehalten or {}
    gruende, zugang = {}, {}
    LETZTER_LAUF.clear()
    for nr_, t_ in led.items():                    # absichtliche Halte kennen wir auch ohne Fortura-Server (Storno/ON_HOLD/nicht mehr bezahlt): kein «hängt»-Alarm dafür
        if t_[3] == 'bereit' and ((nr_ in gehalten and not gehalten[nr_].startswith('PAKET:')) or offen.get(nr_) is None):
            gruende[nr_] = 'haelt-shopify'
    try:
        return _stufe2(led, zeilen, offen, gehalten, gruende, zugang)
    finally:
        LETZTER_LAUF['zugang'] = zugang.get('art', 'nicht-geprueft')
        try:
            meldungen_pruefen(led, gruende, zugang, server_lesbar=zugang.get('art') == 'ok')
        except Exception as e:                      # eine Meldung darf den Lauf nie kippen
            print(f'   (Handy-Meldungen gescheitert: {e.__class__.__name__}: {str(e)[:80]})', flush=True)
        if not push_am_ende:
            push_senden()


def _zugang_zeile(art, e):
    t = str(e)
    if art == 'weg':                      # 08.12.2026: fehlende/unvollständige Zugangsdatei ist NICHT «Server nicht erreichbar»; der Weg zurück steht ungekürzt im Text
        return f'⚠️ FORTURA-XML: {t} — Stufe-1-Zeilen gelten'
    if art in ('abgelehnt', 'gesperrt'):
        was = 'sperrt unsere IP (Auto-Block)' if art == 'gesperrt' else 'lehnt den Zugang ab'
        if getattr(e, 'marke', False):         # 08.12.2026 (Nachbesserung Mangel 5): gar nicht angefragt — dieselben Zugangsdaten sind als abgelehnt/gesperrt gemerkt
            hinweis = f'seit {e.seit:%d.%m. %H:%M} UTC; kein neuer Versuch mit denselben Zugangsdaten vor {e.bis:%d.%m. %H:%M} UTC'
        else:
            hinweis = f'{t[:80]}; neuer Versuch erst mit geänderten Zugangsdaten oder in {_fxm._fz().LOGIN_SPERRE_STUNDEN} h'
        return (f'⚠️ FORTURA-XML: Fortura {was} ({hinweis}) — Wiederherstellung: dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md — Stufe-1-Zeilen gelten')
    if art == 'unklar':
        return f'⚠️ FORTURA-XML: Anmeldung bei Fortura unklar ({t[:90]}) — Stufe-1-Zeilen gelten'
    return f'⚠️ FORTURA-XML: Server nicht erreichbar ({t[:90]}) — Stufe-1-Zeilen gelten'


def _stufe2(led, zeilen, offen, gehalten, gruende, zugang):
    import fortura_xml as fx
    try:
        sid = fx.anmelden()
        zugang['art'] = 'ok'
    except Exception as e:
        zugang['art'] = fx.login_art(e)
        return zeilen + [_zugang_zeile(zugang['art'], e)]
    neu = {}
    frisch = []                                   # 20.10.2026: frischer Feed höchstens EINMAL je Lauf holen (erst bei der ersten «bereit»-Bestellung)
    verbraucht = {}                               # norm_artnr → in DIESEM Lauf schon zugesagte Menge (Feed-Bestand sinkt mit jedem Upload)

    def jetzt_iso():
        return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')

    def unklar_zeile(nr, t, grund):
        return (f'⚠️ FORTURA: #{nr} Upload unklar ({grund}) — Status «xml-unterwegs»: NICHT im Portal bestellen, bei Fortura/Webtransfer nachsehen; '
                f'`--erneut {nr}` sendet neu, `--bestellt {nr}` quittiert eine Handbestellung')

    class _Halt(Exception):
        """Die Bestellung darf jetzt nicht gesendet werden: code (für die Meldungen), kurz (Kurztext), zeile (Zeile für «bereit»)."""
        def __init__(self, code, kurz, zeile):
            super().__init__(kurz)
            self.code, self.kurz, self.zeile = code, kurz, zeile

    def tor(nr, t):
        """Paket laden + Upload-Tor (Härtung 1, 20.10.2026) → (Paket, {norm: menge}, {norm: Original}) oder _Halt."""
        p = os.path.join(PAKETE, f'{nr}.json')
        if not os.path.exists(p):
            raise _Halt('paket-fehlt', 'Paket fehlt', f'⚠️ FORTURA: #{nr} Paket fehlt in {PAKETE} (Neustart?) — im Portal bestellen: {t[2]}')
        try:
            pk = json.load(open(p, encoding='utf-8'))
            pk['positionen'][0]['artnr']
        except (ValueError, OSError, KeyError, IndexError, TypeError) as e:
            try:
                os.remove(p)                      # abgeschnitten/leer (Kill im Schreiben): löschen — main() baut es aus Shopify neu
            except OSError:
                pass
            raise _Halt('paket-fehlt', f'Paket unlesbar ({e.__class__.__name__})',
                        f'⚠️ FORTURA: #{nr} Paket unlesbar ({e.__class__.__name__}) und gelöscht — der nächste Lauf baut es aus Shopify neu; {t[2]}')
        # 20.10.2026 (Härtung 1) UPLOAD-TOR: nur für Bestellungen, die JETZT bezahlt+offen sind und deren Fortura-Positionen dem Paket gleichen.
        # Storniert/erstattet/zurückgehalten (ON_HOLD)/von Hand erfüllt/teilerstattet/Menge geändert → NICHT senden (Fortura würde Ware ausliefern,
        # die wir erstattet haben bzw. die der Betreiber zurückhält).
        if nr in gehalten and gehalten[nr].startswith('PAKET:'):
            raise _Halt('haelt-paket', gehalten[nr][6:], f'⚠️ FORTURA: #{nr} XML NICHT gesendet — {gehalten[nr][6:]}; {t[2]}')
        if nr in gehalten:
            raise _Halt('haelt-shopify', f'Shopify-Status {gehalten[nr]}',
                        f'⚠️ FORTURA: #{nr} XML NICHT gesendet — Shopify-Status {gehalten[nr]} (storniert/geschlossen/zurückgehalten/erledigt) — freigeben '
                        f'oder von Hand bestellen (`--bestellt {nr}`). {t[2]}')
        jetzt_pos = offen.get(nr)
        if jetzt_pos is None:
            raise _Halt('haelt-shopify', 'in Shopify nicht (mehr) bezahlt/offen',
                        f'⚠️ FORTURA: #{nr} XML NICHT gesendet — in Shopify nicht (mehr) bezahlt/offen mit Fortura-Position (storniert, erstattet, '
                        f'erfüllt?) — prüfen; von Hand bestellt: `--bestellt {nr}`. {t[2]}')
        paket_pos, roh = {}, {}
        for q in pk['positionen']:
            k = fx.norm_artnr(q['artnr']); paket_pos[k] = paket_pos.get(k, 0) + int(q['menge']); roh.setdefault(k, q['artnr'])
        if paket_pos != jetzt_pos:
            raise _Halt('haelt-paket', 'seit dem Paket geändert',
                        f'⚠️ FORTURA: #{nr} XML NICHT gesendet — Bestellung seit dem Paket geändert (Paket {paket_pos} ≠ Shopify {jetzt_pos}); '
                        f'Paket {PAKETE}/{nr}.json löschen baut es aus Shopify neu, danach läuft es von selbst')
        return pk, paket_pos, roh

    def hochladen_schritt(nr, t, name, x, versuch):
        """Der eigentliche Upload, mit allen Übergängen (Zustandsmaschine, 08.12.2026 Prüfer F4). Rückgabe None = Datei liegt bei Fortura (Aufrufer setzt «xml-hochgeladen»),
        sonst die Zeile des Laufs. Vorher steht «xml-unterwegs vN» schon auf der Platte (AT-MOST-ONCE, 20.10.2026):
          nachweislich nichts angekommen (curl 5/6/7/35 oder lesbarer Synology-Fehler wie 119 «SID nicht gefunden»), erster Versuch → zurück auf «bereit» (Uhr wie vorher):
              der nächste Lauf versucht es von selbst noch einmal;
          unklar (Zeitüberschreitung, Abbruch, unlesbare Antwort NACH dem Senden) → bleibt «xml-unterwegs»: der nächste Lauf prüft den Ordner und wiederholt höchstens EINMAL, nur
              wenn die Datei fehlt UND der Ordner seit vor dem Versuch unverändert ist (wiederholen());
          Synology bestätigt (success) → Marke «angekommen», dann Zurücklesen."""
        t1_alt = t[1]
        t[3] = 'xml-unterwegs'; t[4] = _unterwegs_text(name, versuch); t[1] = jetzt_iso(); schreibe(led)
        try:
            fx.hochladen(sid, '/home/ORDERS', name, x)
        except Exception as e:
            if fx.upload_klasse(e) == 'nicht-gesendet' and versuch == 1:
                t[3] = 'bereit'; t[4] = ''; t[1] = t1_alt; schreibe(led)
                gruende[nr] = 'nicht-gesendet'
                return f'⚠️ FORTURA: #{nr} Upload nicht gesendet ({str(e)[:70]}) — nächster Lauf versucht es erneut; {t[2]}'
            gruende[nr] = 'unklar'                # unklar — oder die Wiederholung (v2) kam nicht an, der erste Versuch bleibt aber unklar
            return unklar_zeile(nr, t, str(e)[:70])
        t[4] = _unterwegs_text(name, versuch, angekommen=True); schreibe(led)       # der Server hat «success» gesagt: nie wieder blind senden
        if name not in set(fx.liste(sid, '/home/ORDERS')):
            gruende[nr] = 'nicht-zurueckgelesen'
            return f'⚠️ FORTURA: #{nr} Upload nicht zurücklesbar ({name}) — Status «xml-unterwegs», nächster Lauf prüft den Ordner; {t[2]}'
        return None

    def eine(nr, t, vorhanden, wiederholung=False):
        """Eine «bereit»-Bestellung (oder, mit wiederholung=True, ein unklarer «xml-unterwegs»-Upload ein zweites Mal) → Warn-/Statuszeile oder None.
        Wirft nie über die Bestellung hinaus (der Aufrufer fängt und meldet mit Nummer)."""
        try:
            pk, paket_pos, roh = tor(nr, t)
        except _Halt as h:
            gruende[nr] = h.code
            return unklar_zeile(nr, t, f'Wiederholung gestoppt: {h.kurz}') if wiederholung else h.zeile
        name = f'ORDERS_LX{nr}.xml'
        artnrs = [q['artnr'] for q in pk['positionen']]
        if not wiederholung:
            # 08.12.2026 (Prüfer F8): Lieferung nach LI läuft nicht über Fortura-Tagesversand (das Format hat kein Länderfeld, keine Zusage) → gehalten und gemeldet,
            # nie blind hochgeladen. Status bleibt «bereit»; die Zeile steht in jedem Lauf, der Push kommt sofort (einmal).
            land = str(((pk.get('lieferadresse') or {}).get('countryCodeV2')) or 'CH').strip().upper()
            if land == 'LI':
                gruende[nr] = 'li'
                _push_vormerken(f'fortura-LX{nr}-land-LI', f'Fortura #{nr}: Lieferung nach LI',
                                f'#{nr}: {fx.LI_TEXT}, Bestellung gehalten.\nDie Sitzung klärt es mit Fortura per Mail.')
                return (f'⚠️ FORTURA: #{nr} GEHALTEN — {fx.LI_TEXT} (das Fortura-Format hat kein Länderfeld); KEIN Upload, Status «bereit» — '
                        f'bei Fortura klären oder von Hand bestellen (`--bestellt {nr}`). {t[2]}')
            # 20.10.2026 (#1027): hat Fortura die Ware JETZT im eigenen Lager («Lagerbestand Fortura», nicht Bazar/Total)? Nein → kein XML,
            # Status «nicht-lagernd», Dauerzeile bis die Bestellung erstattet/geschlossen ist (der Betreiber entscheidet; die Engine erstattet nie).
            bs, feed_grund, quelle = None, '', fx.FEED
            if not frisch:
                frisch.append(frischer_feed())
            # 20.10.2026 (Härtung 3): EINE Quelle, kein Mischbetrieb — für Bestand UND Verpackungseinheit (VE). Frischer Feed lesbar → nur er (fehlt die Spalte,
            # ist das ein Formatwechsel von heute, kein Grund, einen älteren Feed zu glauben). Sonst der Tages-Feed, aber nur plausibel (Zeilenzahl, Alter).
            if frisch[0]:
                quelle = frisch[0]; bs = fx.bestand_aus_feed(artnrs, quelle); feed_grund = 'frischer Feed ohne Spalte «Lagerbestand Fortura»'
            elif os.path.exists(fx.FEED):
                fok, fgrund = feed_pruefen(fx.FEED)
                if fok:
                    bs = fx.bestand_aus_feed(artnrs, fx.FEED); feed_grund = 'Feed ohne Spalte «Lagerbestand Fortura»'
                else:
                    feed_grund = f'Tages-Feed unbrauchbar: {fgrund}'
            if bs is None and (frisch[0] or os.path.exists(fx.FEED)):
                gruende[nr] = 'bestand-unbekannt'
                return f'⚠️ FORTURA: #{nr} XML NICHT gesendet (Bestand unbekannt: {feed_grund}) — im Portal prüfen: {t[2]}'
            if bs is not None:
                # Härtung (Prüfer): Bedarf je ArtNr SUMMIERT (zwei Positionen derselben Nummer) und abzüglich dessen, was dieser Lauf schon zugesagt hat
                knapp = []
                for k, m in paket_pos.items():
                    lager = bs.get(roh[k], 0) - verbraucht.get(k, 0)
                    if lager < m:
                        knapp.append(f'{roh[k]} Fortura-Lager {lager} < {m}')
                if knapp:
                    t[3] = 'nicht-lagernd'; t[4] = '; '.join(knapp)
                    gruende[nr] = 'nicht-lagernd'
                    _nicht_lagernd_push(nr, t)
                    return _nicht_lagernd_zeile(nr, t)
            ve = fx.ve_aus_feed(artnrs, quelle)                  # 13.10.: Bündel (VE>1) nie raten — aus derselben Quelle wie der Bestand
        else:
            ve = None           # Wiederholung: Bestand und VE hat der erste Versuch geprüft — unsere eigene Bestellung kann den Fortura-Bestand inzwischen gesenkt haben
        # 13.10.2026 Nachtrag (N4): Feed fehlt (None) oder Artikel nicht im Feed → 've': None → bau_orders_xml lehnt ab (fail-closed)
        x, fehler = fx.bau_orders_xml(f'LX{nr}', pk.get('lieferadresse'), pk.get('email'),
                                      [dict({'artnr': q['artnr'], 'ean': q.get('ean'), 'menge': int(q['menge'])}, **({} if wiederholung else {'ve': (ve or {}).get(q['artnr'])}))
                                       for q in pk['positionen']],
                                      f'LuxeStyle Dropship #{nr} - neutraler Versand an Endkundin')
        if fehler:
            gruende[nr] = 'xml-fehler'
            if wiederholung:
                return unklar_zeile(nr, t, f'Wiederholung gestoppt: {"; ".join(fehler)[:60]}')
            return f'⚠️ FORTURA: #{nr} XML NICHT gesendet ({"; ".join(fehler)[:120]}) — im Portal bestellen: {t[2]}'
        if name not in vorhanden:
            # 28.10.2026 (Zweitmeinung Codex): `vorhanden` und `led` stammen vom Laufanfang, der Feed-Abruf davor dauert bis 80 s. Ein anderer Lauf kann die Bestellung inzwischen
            # gesendet haben, und Fortura holt Dateien ab (Ordner dann leer): nur das Ledger weiss es. Darum JETZT Ledger und Ordner frisch lesen.
            aktuell = ledger().get(nr)
            erwartet = 'xml-unterwegs' if wiederholung else 'bereit'
            if aktuell is not None and aktuell[3] != erwartet:
                t[:] = (aktuell + [''] * 5)[:5]          # den fremden Stand übernehmen: das abschliessende schreibe(led) in main() darf ihn nicht auf «bereit» zurückdrehen
                gruende[nr] = 'ledger-fremd'
                return (f'⚠️ FORTURA: #{nr} XML NICHT gesendet — das Ledger steht inzwischen auf «{aktuell[3]}» (anderer Lauf?), '
                        f'der nächste Lauf prüft es; {t[2]}')
            if name in set(fx.liste(sid, '/home/ORDERS')):
                t[3] = 'xml-hochgeladen'; t[4] = name; schreibe(led)
                return f'FORTURA: #{nr} {name} liegt bereits bei Fortura (frisch gelesen, nicht noch einmal gesendet) — wartet auf Lieferschein'
            z = hochladen_schritt(nr, t, name, x, (_unterwegs(t[4])[1] + 1) if wiederholung else 1)
            if z is not None:
                return z
        t[3] = 'xml-hochgeladen'; t[4] = name; schreibe(led)
        for k, m in paket_pos.items():
            verbraucht[k] = verbraucht.get(k, 0) + m
        gruende[nr] = 'ok'
        hinweis = fx.zeichen_hinweise(pk.get('lieferadresse'), pk.get('email'))
        return (f'FORTURA: #{nr} als {name} an Fortura übermittelt ({t[2]}) — wartet auf Lieferschein'
                + (f' · Satzzeichen normalisiert ({"; ".join(hinweis)[:80]})' if hinweis else ''))

    def wiederholen(nr, t, name, versuch):
        """Ein unklarer Upload («xml-unterwegs», Datei fehlt im Ordner) → höchstens EINMAL noch einmal senden. Doppelbestellung = doppelte Ware, darum nur mit Beleg, dass der
        erste Versuch nichts bewirkt hat: (1) noch nicht zu oft versucht, (2) der Versuch ist mindestens UPLOAD_WIEDERHOLEN_MIN_ALTER_MIN (ein langsamer Server kann die erste Datei erst NACH unserem
        Abbruch bei 60 s ablegen — ein Lauf kurz danach, z. B. Stundenroutine neben dem Aufseher, hätte sonst sofort ein zweites Mal gesendet) und höchstens UPLOAD_WIEDERHOLEN_FENSTER_MIN her, (3) der Ordner /home/ORDERS selbst
        ist seit vor dem Versuch unverändert (kam die Datei an, hätte sich seine Änderungszeit bewegt; holte Fortura sie ab, ebenso) — fehlt dieser Beleg, entscheidet der Betreiber
        (`--erneut`). Rückgabe: Zeile oder None (= keine Wiederholung → «Upload unklar»)."""
        if versuch >= fx.UPLOAD_WIEDERHOLEN_MAX_VERSUCHE or os.environ.get('FORTURA_UPLOAD_WIEDERHOLEN', '1') == '0':
            return None
        t0 = _t1(t)
        jetzt_ = dt.datetime.now(dt.timezone.utc)
        if t0 is None:
            return None
        alter_s = (jetzt_ - t0).total_seconds()
        if 0 <= alter_s < fx.UPLOAD_WIEDERHOLEN_MIN_ALTER_MIN * 60:
            gruende[nr] = 'unklar'
            return unklar_zeile(nr, t, f'{name} nicht im Ordner — die Engine wiederholt frühestens {fx.UPLOAD_WIEDERHOLEN_MIN_ALTER_MIN} Min. nach dem Versuch, höchstens einmal')
        if not (0 <= alter_s <= fx.UPLOAD_WIEDERHOLEN_FENSTER_MIN * 60):
            return None
        try:
            geaendert = fx.ordner_geaendert(sid, '/home/ORDERS')
        except Exception:
            geaendert = None
        if geaendert is None or geaendert >= t0.timestamp() - fx.ORDNER_MARGE_S:
            return None
        return eine(nr, t, set(), wiederholung=True)

    try:
        vorhanden = set(fx.liste(sid, '/home/ORDERS'))
        # 20.10.2026 (Härtung 2): «xml-unterwegs» = Absturz/Timeout/unklare Antwort zwischen Senden und Quittung. Liegt die Datei im Ordner → bestätigt;
        # 08.12.2026 (F4): fehlt sie, wiederholt der Lauf höchstens einmal — aber nur mit Beleg (wiederholen()); sonst entscheidet der Betreiber.
        for nr, t in sorted(led.items()):
            if t[3] != 'xml-unterwegs':
                continue
            name, versuch, angekommen = _unterwegs(t[4])
            if name in vorhanden:
                t[3] = 'xml-hochgeladen'; t[4] = name; schreibe(led)
                neu[nr] = f'FORTURA: #{nr} als {name} bei Fortura (Upload nachträglich bestätigt) — wartet auf Lieferschein'
            elif angekommen:
                # Synology hat den Upload mit «success» bestätigt; dass die Datei jetzt fehlt, heisst: Fortura hat sie abgeholt (der Normalfall, nur schneller als unser Zurücklesen)
                t[3] = 'xml-hochgeladen'; t[4] = name; schreibe(led)
                neu[nr] = f'FORTURA: #{nr} {name} von Fortura bestätigt und bereits abgeholt — wartet auf Lieferschein'
            else:
                try:
                    z = wiederholen(nr, t, name, versuch)
                except Exception as e:
                    gruende[nr] = 'fehler'
                    z = unklar_zeile(nr, t, f'{e.__class__.__name__}: {str(e)[:60]}')
                neu[nr] = z or unklar_zeile(nr, t, f'{name} nicht im Ordner, kein Lieferschein')
                if z is None:
                    gruende[nr] = 'unklar'
        for nr, t in sorted(led.items()):
            if t[3] != 'bereit':
                continue
            try:
                z = eine(nr, t, vorhanden)
            except Exception as e:                # eine kaputte Bestellung darf weder die übrigen noch die Lieferscheine blockieren
                gruende[nr] = 'fehler'
                z = (unklar_zeile(nr, t, f'{e.__class__.__name__}: {str(e)[:60]}') if t[3] == 'xml-unterwegs'
                     else f'⚠️ FORTURA: #{nr} Fehler in der Verarbeitung ({e.__class__.__name__}: {str(e)[:80]}) — die übrigen Bestellungen laufen weiter; {t[2]}')
            if z:
                neu[nr] = z
        # DESADV: Lieferscheine von Fortura
        for datei in fx.liste(sid, '/home/DESADV'):
            try:
                docs = fx.lies_delvry(fx.herunterladen(sid, '/home/DESADV/' + datei))
                if not docs:
                    # 13.10.2026 Nachtrag (N1): unlesbarer Lieferschein war still [] → kein Tracking, nach 48 h «noch kein Lieferschein».
                    neu[f'_{datei}'] = f'⚠️ FORTURA: Lieferschein {datei} unlesbar — von Hand öffnen (Tracking/Bestellnr. fehlen sonst)'
                    continue
                for d in docs:
                    nr = d['order_no'].upper().lstrip('LX')
                    if nr in led and led[nr][3] == 'storniert-xml':
                        # Härtung (Prüfer): Storno/Erstattung kam NACH dem Upload — Fortura hat trotzdem versandt. Shopify bleibt unberührt.
                        neu[nr] = (f"⚠️ FORTURA: #{nr} Fortura hat trotz Storno/Erstattung VERSANDT {d['datum']} · DPD {','.join(d['tracking']) or 'ohne Trackingnummer'} "
                                   f"(Lieferschein {d['doc_no']}) — Sendung abfangen/Rücknahme klären; danach `--geklaert {nr}`")
                        continue
                    if nr in led and led[nr][3] in WARTET_AUF_LIEFERSCHEIN + ('versandt',):
                        trk = ','.join(d['tracking']) or 'ohne Trackingnummer'
                        if led[nr][3] in WARTET_AUF_LIEFERSCHEIN:
                            led[nr][4] = f"{led[nr][4]} · Lieferschein {d['doc_no']} {d['datum']} · DPD {trk}"
                        # 13.10.2026 Nachtrag (N2/N3): Abgleich gegen UNSERE Bestellung (Ledger), Artikelnummer normalisiert, Mengen
                        # numerisch. Früher: Text «2» ≠ «2.000» → falscher Teillieferungs-Alarm, «2,000» → Absturz, Ersatzartikel mit
                        # anderer ARTICLE_NO → still «erfuellt», das bestellte Teil blieb in Shopify offen.
                        bestellt_ = fx.positionen_aus_text(led[nr][2])
                        geliefert, teil, fremd = fx.abgleich(bestellt_, d['positionen'], fx.ve_aus_feed(list(bestellt_)))
                        led[nr][3] = 'versandt'; schreibe(led)       # Härtung: Zustand VOR der Shopify-Sendung sichern (Kill danach darf nicht zur Dauer-Falschmeldung werden)
                        # 08.12.2026 (Prüfer F5): der echte Lieferschein hat eine LEERE Trackingliste — die Sendung wird trotzdem angelegt (Versandmail an die Kundin);
                        # Idempotenz: der Ledger-Zustand «versandt» steht schon, und eine offene Position gibt es nach der Sendung nicht mehr (zweiter Lauf legt nichts an).
                        spaet = _tage_seit(d['datum']) > VERSANDMAIL_MAX_TAGE
                        ok, info = sendung_eintragen(nr, d['tracking'], geliefert, **({'mail': False} if spaet else {}))
                        if ok and spaet:
                            info += ' · ohne Versandmail (Lieferschein schon alt)'
                        if fremd and (ok or info == 'keine offene Fortura-Position'):
                            led[nr][3] = 'abweichend'
                        elif ok:
                            # 13.10.2026 (Trockenlauf): eine Teillieferung wurde «erfuellt» — main() überspringt das, die Warnung
                            # stand genau EINMAL da, der fehlende Artikel blieb danach still offen. Jetzt eigener Endstatus mit Dauerzeile.
                            led[nr][3] = 'teilgeliefert' if teil else 'erfuellt'
                        if led[nr][3] in ('abweichend', 'teilgeliefert'):
                            led[nr][4] = (f"{led[nr][4]}" + (f" · fehlt {', '.join(teil)}" if teil else '')
                                          + (f" · fremd {'; '.join(fremd)}" if fremd else ''))
                        schreibe(led)
                        neu[nr] = (f"{'' if ok and not fremd else '⚠️ '}FORTURA: #{nr} versandt {d['datum']} · DPD {trk} · "
                                   f"{'Shopify: ' + info if ok else 'Shopify-Sendung NICHT eingetragen: ' + info}"
                                   + (f" · ⚠️ Teillieferung {', '.join(teil)}" if teil else '')
                                   + (f" · ⚠️ ABWEICHEND {'; '.join(fremd)} — Ersatz prüfen, Shopify-Position bleibt offen" if fremd else ''))
            except Exception as e:           # 28.10.2026: ein defekter Download/Shopify-Fehler bei EINEM Lieferschein darf die übrigen nicht blockieren (Warnzeile mit Dateiname)
                neu[f'_{datei}'] = (f'⚠️ FORTURA-XML: Lieferschein {datei} nicht verarbeitet ({e.__class__.__name__}: {str(e)[:80]}) — '
                                    f'die übrigen laufen weiter, der nächste Lauf versucht es erneut')
        for nr, t in led.items():
            if t[3] in ('xml-hochgeladen', 'bestellt') and nr not in neu:
                t0 = dt.datetime.fromisoformat(t[1].replace('Z', '+00:00')); jetzt = dt.datetime.now(dt.timezone.utc)
                alter = (jetzt - t0).total_seconds() / 3600
                # 20.10.2026 (#1027): Fortura stornierte nach 20,7 h per MAIL (kein Rückkanal im Ordner: /home/ORDERS und /home/DESADV leer,
                # kein ORDRSP) — die Warnschwelle sinkt von 48 auf 24 h, damit ein Storno am nächsten Tag auffällt, nicht erst am übernächsten.
                # Härtung 6: gezählt werden Werktage-Stunden (Fortura arbeitet Mo–Fr): Freitag-Abend-Bestellung warnt nicht am Samstag.
                # 08.12.2026 (Prüfer F1): ab 15.12. 12 Werktags-Stunden, spätestens 23.12. 10 Uhr Ortszeit (fx.lieferschein_ueberfaellig); sonst wie bisher 24.
                warn, frist = fx.lieferschein_ueberfaellig(t0, jetzt)
                neu[nr] = (f"{'⚠️ ' if warn else ''}FORTURA: #{nr} {'Mail-Bestellung' if t[3] == 'bestellt' else 'XML'} seit {alter:.0f} h bei Fortura, noch kein Lieferschein"
                           + (f' ({frist}) — Posteingang info@luxestyle.ch auf Storno-Mail von fortura.ch prüfen, sonst nachfragen' if warn else ''))
    except Exception as e:
        neu['_'] = f'⚠️ FORTURA-XML: {str(e)[:140]}'
    finally:
        fx.abmelden(sid)
    alt = [z for z in zeilen if not any(f'#{nr} ' in z for nr in neu)]
    return alt + list(neu.values())


def _ist_beendet(nr):
    """20.10.2026 (#1027): ist die Shopify-Bestellung abgeschlossen? Nur dann endet die Verfolgung. Unbekannt/Fehler → False (konservativ: eine
    teilerstattete Bestellung mit laufender Lieferung darf nicht aus der Ampel fallen). Fragt EINE Bestellung per Name.
    Härtung 5: «cancelledAt» allein genügt nicht — eine stornierte Bestellung OHNE Erstattung schuldet der Kundin noch Geld, die Dauerzeile
    («Kundin erstatten») muss stehen bleiben. Beendet ist: Finanzstatus REFUNDED/VOIDED, oder storniert UND eine REFUND-Transaktion
    (SUCCESS oder PENDING — Shopify Payments hält Erstattungen tagelang auf «pending», #1027) existiert."""
    try:
        r = gql('query($q:String){orders(first:1,query:$q){nodes{name cancelledAt displayFinancialStatus transactions(first:30){kind status}}}}',
                {'q': f'name:#{nr}'})
        n = (((r or {}).get('orders') or {}).get('nodes') or [])
        if not n or n[0].get('name') != f'#{nr}':
            return False
        o = n[0]
        if o.get('displayFinancialStatus') in ('REFUNDED', 'VOIDED'):
            return True
        erstattet = any(tr.get('kind') == 'REFUND' and tr.get('status') in ('SUCCESS', 'PENDING') for tr in (o.get('transactions') or []))
        return bool(o.get('cancelledAt')) and erstattet
    except Exception:
        return False


def _nicht_lagernd_push(nr, t):
    """Handy-Meldung «nicht lagernd» VORMERKEN (echte Betreiber-Entscheidung: Erstattung oder Ersatz). Gleicher Text beim Übergang (eine()) und bei der Wiederholung in jedem Lauf (main(), solange der
    Status «nicht-lagernd» steht): fiel der Kanal im Übergangslauf aus, geht die Meldung so nie verloren — betreiber_push vermerkt nur Zugestelltes und stellt je Schlüssel genau einmal zu."""
    _push_vormerken(f'fortura-LX{nr}-nicht-lagernd', f'Fortura #{nr}: nicht lagernd',
                    f'#{nr}: Ware bei Fortura nicht lagernd ({str(t[4])[:60]}), die Bestellung kann nicht raus.\n'
                    f'Erstattung oder Ersatz entscheidest du — die Sitzung bereitet beides vor.')


def _nicht_lagernd_zeile(nr, t):
    return (f'⚠️ FORTURA: #{nr} NICHT bestellt — {t[4]} (Feed «Lagerbestand Fortura»; Bazar-Bestand zählt nicht) · Kundin erstatten '
            f'(Betreiber) oder Ersatz · die Zeile endet, sobald die Bestellung geschlossen ist; sonst `--geklaert {nr}`')


def _abweichend_zeile(nr, t):
    return (f'⚠️ FORTURA: #{nr} ABWEICHEND — {t[4]} · Lieferschein ≠ Bestellung (Ersatzartikel?): Shopify-Position bleibt offen, '
            f'bei Fortura/Kundin klären · danach `python3 automation/fortura_bestell_engine.py --geklaert {nr}`')


def ist_hetzner_server(host=None):
    """08.12.2026 (Prüfer F6): Hetzner-Server = Hostname ubuntu-4gb-* — dieselbe Erkennung wie cj_order_engine.ist_server und engine_keepalive.sh (ein Test liest die Quelle
    von cj_order_engine und prüft das). Alles andere ist die Cloud."""
    return (host if host is not None else socket.gethostname()).startswith('ubuntu-4gb-')


def stempel_schreiben(**felder):
    """Lauf-Stempel (08.12.2026, Prüfer F1/R1): der Totmann-Wächter (fortura_totmann_wache.py) liest ihn. gestartet = ein Lauf hat begonnen; beendet + rc = er ist
    bis zum Ende durchgekommen (nur das zählt als Lebenszeichen: ein hängender oder abgestürzter Lauf lässt «beendet» stehen). Atomar, 600; ein Fehler hier hält die Engine nie auf."""
    try:
        alt = {}
        try:
            alt = json.load(open(STEMPEL, encoding='utf-8'))
        except (OSError, ValueError):
            pass
        alt.update(felder)
        tmp = STEMPEL + '.tmp'
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(alt, f, ensure_ascii=False)
        os.replace(tmp, STEMPEL)
    except Exception:
        pass


def _jetzt_s():
    return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def main():
    led = ledger()
    if '--bestellt' in sys.argv:
        nr = sys.argv[sys.argv.index('--bestellt') + 1].lstrip('#')
        auftrag = sys.argv[sys.argv.index('--bestellt') + 2] if len(sys.argv) > sys.argv.index('--bestellt') + 2 else ''
        if nr not in led:
            print(f'#{nr} nicht im Fortura-Ledger'); return 1
        led[nr][3] = 'bestellt'; led[nr] = (led[nr] + [''] * 5)[:5]; led[nr][4] = auftrag
        schreibe(led); print(f'#{nr} als bei Fortura bestellt quittiert {auftrag}'); return 0
    if '--erneut' in sys.argv:
        nr = sys.argv[sys.argv.index('--erneut') + 1].lstrip('#')
        if nr not in led or led[nr][3] != 'xml-unterwegs':
            print(f'#{nr} steht nicht auf «xml-unterwegs»'); return 1
        led[nr][3] = 'bereit'; led[nr][4] = ''; schreibe(led)
        print(f'#{nr} freigegeben: der nächste Lauf sendet das XML neu (nur nach Rückfrage bei Fortura, dass KEINE Bestellung LX{nr} vorliegt)'); return 0
    if '--geklaert' in sys.argv:
        nr = sys.argv[sys.argv.index('--geklaert') + 1].lstrip('#')
        if nr not in led or led[nr][3] not in ('abweichend', 'nicht-lagernd', 'teilgeliefert', 'versandt', 'storniert-xml'):
            print(f'#{nr} steht nicht auf «abweichend»/«nicht-lagernd»/«teilgeliefert»/«versandt»/«storniert-xml»'); return 1
        led[nr][3] = 'geklaert'; schreibe(led); print(f'#{nr} Abweichung als geklärt quittiert'); return 0
    start = time.monotonic()
    stempel_schreiben(gestartet=_jetzt_s(), host=socket.gethostname())
    bestellungen = gql(Q)['orders']
    nodes = bestellungen['nodes']
    os.makedirs(PAKETE, mode=0o700, exist_ok=True)
    zeilen, gesehen, offen, gehalten = [], set(), {}, {}
    if (bestellungen.get('pageInfo') or {}).get('hasNextPage'):
        # 28.10.2026 (Zweitmeinung Codex): die Abfrage liest nur die 30 neuesten; ältere offene Bestellungen blieben ohne Ledger-Eintrag und ohne Meldung
        zeilen.append('⚠️ FORTURA: mehr als 30 bezahlte offene Bestellungen — die ältesten wurden NICHT gelesen (weder Paket noch Ledger noch XML); im Portal prüfen')
    for o in nodes:
        nr = o['name'].lstrip('#')
        pos = [(li['sku'][8:], (li.get('variant') or {}).get('barcode') or '', li['unfulfilledQuantity'], li['title'])
               for li in o['lineItems']['nodes'] if (li.get('sku') or '').startswith('fortura-') and li['unfulfilledQuantity'] > 0]
        if not pos:
            continue
        gesehen.add(nr)
        if ((o['lineItems'].get('pageInfo')) or {}).get('hasNextPage'):
            gehalten[nr] = 'PAKET:mehr als 30 Positionen — Paket wäre unvollständig, von Hand bestellen (`--bestellt {nr}`)'.replace('{nr}', nr)
        # Härtung (Prüfer): das Tor verlässt sich nicht nur auf den Such-Filter (financial_status:paid AND status:open) — storniert/geschlossen/
        # ON_HOLD wird hier selbst erkannt (#1027: cancelledAt gesetzt, Finanzstatus weiter PAID)
        if o.get('cancelledAt') or o.get('closedAt'):
            gehalten[nr] = 'storniert/geschlossen'
        elif o.get('displayFulfillmentStatus') in HALT_STATI:
            gehalten[nr] = o['displayFulfillmentStatus']
        offen[nr] = {}
        for a, _, m, _ in pos:                 # Upload-Tor (stufe2): die Fortura-Positionen, die Shopify JETZT offen führt
            k = _fx().norm_artnr(a); offen[nr][k] = offen[nr].get(k, 0) + int(m)
        txt = ', '.join(f'{a}×{m}' for a, _, m, _ in pos)
        p = os.path.join(PAKETE, f'{nr}.json')
        if nr not in led or not os.path.exists(p):     # 06.10.: /tmp stirbt beim Neustart → Paket aus Shopify neu bauen
            paket = {'bestellref': f'LX{nr}', 'kundennr': '544341', 'erstellt': o['createdAt'], 'positionen':
                     [{'artnr': a, 'ean': e, 'menge': m, 'titel': t} for a, e, m, t in pos],
                     'lieferadresse': o.get('shippingAddress'), 'email': o.get('email'), 'versand': 'neutral (Dropship), Absender LuxeStyle'}
            paket_schreiben(p, paket)
            if nr in led and led[nr][3] == 'bereit':
                led[nr][2] = txt               # Ledger-Positionen = die jetzt gesendeten (sonst falscher Teillieferungs-Alarm nach «Paket löschen», Prüfer)
        elif nr in led and led[nr][3] == 'bereit':
            # Härtung (Prüfer): Adresse/E-Mail ändern sich bis zum Senden — das Paket zieht sie bei JEDEM Lauf aus Shopify nach (das Tor prüft nur Positionen)
            try:
                paket = json.load(open(p, encoding='utf-8'))
            except (ValueError, OSError):
                paket = None                   # unlesbares Paket: stufe2 löscht es und meldet es mit Bestellnummer
            if paket is not None and (paket.get('lieferadresse') != o.get('shippingAddress') or paket.get('email') != o.get('email')):
                paket['lieferadresse'], paket['email'] = o.get('shippingAddress'), o.get('email')
                try:
                    paket_schreiben(p, paket)
                except OSError as e:
                    # 28.10.2026 (Zweitmeinung Codex): ein Schreibfehler hier liess das Paket mit der ALTEN Adresse stehen, stufe2 sendete sie (das Tor prüft nur Positionen)
                    gehalten[nr] = f'PAKET:Adresse im Paket nicht aktualisierbar ({e.__class__.__name__}) — nächster Lauf versucht es erneut'
        if nr not in led:
            led[nr] = [nr, dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), txt, 'bereit', '']
        st = led[nr][3]
        if st == 'versandt':
            zeilen.append(f'⚠️ FORTURA: #{nr} versandt — {led[nr][4]} (Sendung in Shopify noch offen, nächster Lauf versucht es)'); continue
        if st == 'erfuellt':
            continue
        if st == 'teilgeliefert':
            zeilen.append(f'⚠️ FORTURA: #{nr} Teillieferung — {led[nr][4]} · Rest bei Fortura klären oder erstatten'); continue
        if st == 'abweichend':
            zeilen.append(_abweichend_zeile(nr, led[nr])); continue
        if st == 'nicht-lagernd':
            zeilen.append(_nicht_lagernd_zeile(nr, led[nr]))
            _nicht_lagernd_push(nr, led[nr])           # in JEDEM Lauf neu vormerken (Dedup über das Push-Ledger = genau eine Zustellung): ein Kanalausfall im Übergangslauf verliert sie nicht
            continue
        if st == 'bereit':
            alter = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(o['createdAt'].replace('Z', '+00:00'))).total_seconds() / 3600
            zeilen.append(f"⚠️ FORTURA: #{nr} ({alter:.0f} h) bereit — im Fortura-Portal bestellen: {txt} · danach "
                          f"`python3 automation/fortura_bestell_engine.py --bestellt {nr}`")
    # 13.10.2026 Nachtrag (N2): «abweichend» meldet sich in JEDEM Lauf — auch wenn Shopify die Bestellung inzwischen nicht mehr
    # als offen führt (von Hand erfüllt/geschlossen): erst `--geklaert <nr>` beendet die Zeile.
    zeilen += [_abweichend_zeile(nr, t) for nr, t in sorted(led.items()) if t[3] == 'abweichend' and nr not in gesehen]
    # 20.10.2026 (#1027): eine storniert/erstattete Bestellung steht nicht mehr in der offenen Liste — ihr Ledger-Status «xml-hochgeladen»/
    # «bereit»/«nicht-lagernd» machte sonst für immer «XML seit n h, noch kein Lieferschein» (ab 24 h mit ⚠️). Beendet wird nur bei
    # belegtem Storno/voller Erstattung (_ist_beendet), nie, weil die Bestellung bloss nicht in der Liste auftaucht.
    for nr, t in sorted(led.items()):
        if t[3] in ('bereit', 'xml-hochgeladen', 'xml-unterwegs', 'bestellt', 'nicht-lagernd') and nr not in gesehen and _ist_beendet(nr):
            if t[3] in WARTET_AUF_LIEFERSCHEIN:
                # Härtung (Prüfer): das XML liegt bei Fortura — «storniert» wäre still, Fortura liefert trotz Erstattung. Dauerzeile bis `--geklaert`.
                t[3] = 'storniert-xml'; t[4] = f"{t[4]} · Shopify storniert/erstattet {dt.datetime.now(dt.timezone.utc):%Y-%m-%d}, XML lag bei Fortura"
            else:
                t[3] = 'storniert'; t[4] = f"{t[4]} · Shopify-Bestellung storniert/erstattet (Ledger {dt.datetime.now(dt.timezone.utc):%Y-%m-%d})"
    # Dauerzeile für «storniert-xml» (Storno/Erstattung NACH dem Upload): die Datei liegt bei Fortura, es gibt keinen Storno-Kanal ausser Mail —
    # unabhängig vom Schalter, bis `--geklaert <nr>`; ein eintreffender Lieferschein ersetzt sie in stufe2 durch «trotz Storno VERSANDT».
    zeilen += [(f'⚠️ FORTURA: #{nr} storniert/erstattet, aber das XML (LX{nr}) liegt bei Fortura — dort per Mail stornieren, sonst wird trotz Erstattung '
                f'geliefert; ein Lieferschein meldet sich hier; danach `python3 automation/fortura_bestell_engine.py --geklaert {nr}`')
               for nr, t in sorted(led.items()) if t[3] == 'storniert-xml']
    LETZTER_LAUF.clear()
    if os.path.exists(SCHALTER) and any(t[3] in OFFEN_STATI for t in led.values()):
        zeilen = stufe2(led, zeilen, offen, gehalten, push_am_ende=True)
    schreibe(led)
    print('\n'.join(zeilen) if zeilen else 'FORTURA: 0 offen', flush=True)
    stempel_schreiben(beendet=_jetzt_s(), rc=0, zugang=LETZTER_LAUF.get('zugang', 'nicht-geprueft'), offen=sum(1 for t in led.values() if t[3] in OFFEN_STATI))
    # ZULETZT (Prüfer-Nachbesserung Mangel 2): die Handy-Meldungen. Ledger, Ausgabe (geflusht) und Lauf-Stempel stehen schon — ein hängender oder ausgefallener Push-Kanal kann keinen davon mehr verhindern;
    # das Zeitbudget ist ZEIT_PUSH und nie mehr, als bis ZEIT_ENGINE − PUSH_RESERVE_S übrig ist (der Lauf beendet sich selbst, der Aufrufer-Timeout 240 trifft ihn nicht beim Senden).
    push_senden(bis=start + _fxm.ZEIT_ENGINE - PUSH_RESERVE_S)
    return 0


def selbsttest():
    """13.10.2026 Nachtrag (Prüfer N1–N4): Stufe 2 + main() ohne Netz. Fortura (Login/Liste/Download/Upload) und Shopify (gql)
    werden gespielt, Ledger/Pakete/Feed liegen in einem Temp-Ordner, `curl` wird nie aufgerufen."""
    import tempfile, shutil
    import fortura_xml as fx
    global LEDGER, PAKETE, SCHALTER, gql, frischer_feed, FEED_MIN_ZEILEN, FEED_MAX_ALTER_H, HIER, FEED_FRISCH, FEED_ABRUF_TIMEOUT, SPERRE, paket_schreiben, STEMPEL, PUSH, NOTIFY, PUSH_BEFEHL, PUSH_ORT
    feed_alt = (FEED_MIN_ZEILEN, FEED_MAX_ALTER_H)
    frischer_echt, hier_alt, frisch_alt, timeout_alt = frischer_feed, HIER, FEED_FRISCH, FEED_ABRUF_TIMEOUT
    FEED_MIN_ZEILEN = 1               # Test-Feeds sind winzig; die Plausibilitätsfälle (P6) setzen die Schwelle selbst
    alt = (LEDGER, PAKETE, SCHALTER, gql, frischer_feed, fx.FEED, fx.anmelden, fx.abmelden, fx.liste, fx.herunterladen, fx.hochladen, fx._curl, sys.argv)
    alt2 = (STEMPEL, PUSH, NOTIFY, fx.ordner_geaendert, sys.modules.get('betreiber_push'), os.environ.get('FORTURA_UPLOAD_WIEDERHOLEN'))
    # 08.12.2026: der Selbsttest prüft den ECHTEN senden()-Pfad in einer Wegwerf-Kopie gegen Attrappen (kein Netz, PUSH_ORT leer, Merker «echter_push») und sichert sich damit selbst;
    # ein von aussen gesetztes LUXE_KEIN_PUSH (Bauer-Aufträge, Betreiber-Schutz) macht sonst sechs F1-Fälle rot = Fehlalarm. Darum für die Dauer des Tests weg, danach zurück.
    kein_push_vorher = os.environ.pop('LUXE_KEIN_PUSH', None)
    import fortura_zugang as _fz_t
    alt3 = (PUSH_BEFEHL, PUSH_ORT, fx.ZEIT_PUSH, fx.ZEIT_ENGINE, _fz_t.LOGIN_MARKE, fx._zugang, list(PUSH_WARTE), dict(PUSH_STAND))
    td = tempfile.mkdtemp(prefix='fbe_test_')
    datetime_echt = dt.datetime
    LEDGER, PAKETE, SCHALTER = os.path.join(td, 'led.tsv'), os.path.join(td, 'pakete'), os.path.join(td, 'schalter')
    os.makedirs(PAKETE); open(SCHALTER, 'w').close()
    fx.FEED = os.path.join(td, 'feed.csv')
    with open(fx.FEED, 'w', encoding='cp1252') as f:
        f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|1|5|\n90654-2|1|5|\n042156|1|5|\n59774|10|5|\n77777|1|0|\n88888|1|2|\n')
    desadv, hoch, gesendet, shop = {}, [], [], {}

    def _kein_curl(*a, **k):
        raise AssertionError('curl im Selbsttest')
    fx._curl = _kein_curl
    fx.anmelden = lambda: 'SID'
    fx.abmelden = lambda sid: None
    fx.liste = lambda sid, o: sorted(desadv) if o.endswith('DESADV') else [n for n, _ in hoch]
    fx.herunterladen = lambda sid, pfad: desadv[pfad.rsplit('/', 1)[1]]
    fx.hochladen = lambda sid, o, n, x: hoch.append((n, x)) or True
    # 08.12.2026: NIE ein echter Push aus dem Selbsttest. PUSH ist ein Merker (einmal je Schlüssel, wie betreiber_push.senden mit seinem Ledger); sollte je ein Aufruf an der
    # Attrappe vorbei den echten Kanal erreichen, landet er in `echter_push` und der letzte Fall wird rot.
    import types
    gepusht, echter_push, schon_gepusht = [], [], set()

    def _push_attrappe(schluessel, titel, text, **kw):
        if schluessel in schon_gepusht:
            return True
        schon_gepusht.add(schluessel); gepusht.append((schluessel, titel, text))
        return True
    PUSH = _push_attrappe
    bp_fake = types.ModuleType('betreiber_push')
    bp_fake.senden = lambda *a, **k: echter_push.append(a) or False
    bp_fake.CJ_BESTELLUNGEN = ''
    sys.modules['betreiber_push'] = bp_fake
    STEMPEL = os.path.join(td, 'lauf.json')
    echter_marker = os.path.join(td, 'echter_push.marker')
    PUSH_ORT = os.path.join(td, 'kein-betreiber-push-hier')          # ein leerer Ordner: der echte Kindprozess findet betreiber_push NIE (Import scheitert → nichts wird gesendet)
    os.makedirs(PUSH_ORT)
    PUSH_BEFEHL = [sys.executable, '-c', 'import sys\nopen(sys.argv[1], "a").write("echter Push\\n")\nsys.exit(1)', echter_marker]   # Netz und Schutz in einem: ein Marker, wenn je einer an der Attrappe vorbeikäme
    fx.ordner_geaendert = lambda sid, o: None          # Standard: Ordner-Änderungszeit unbekannt → keine Upload-Wiederholung (die Fälle F4 setzen sie selbst)
    os.environ.pop('FORTURA_UPLOAD_WIEDERHOLEN', None)
    gesendet_voll = []

    def _gql(q, v=None):
        if 'fulfillmentCreate' in q:
            gesendet.append(v['f']['lineItemsByFulfillmentOrder'])
            gesendet_voll.append(v['f'])
            return {'fulfillmentCreate': {'fulfillment': {'status': 'SUCCESS', 'trackingInfo': []}, 'userErrors': []}}
        if 'fulfillmentOrders' in q:
            nr = v['q'].split('#')[1]
            return {'orders': {'nodes': [{'id': 'o', 'name': '#' + nr, 'fulfillmentOrders': {'nodes': [{'id': 'fo' + nr, 'status': 'OPEN',
                    'lineItems': {'nodes': [{'id': f'li-{s}', 'remainingQuantity': m, 'lineItem': {'sku': s}}
                                            for s, m in shop.get(nr, [])]}}]}}]}}
        return {'orders': {'nodes': []}}
    gql = _gql
    frischer_feed = lambda: None          # 20.10.2026: kein Netz im Selbsttest — geprüft wird gegen den Test-Feed

    def lief(nr, pos, kod='utf-8', kopf='<?xml version="1.0"?>'):
        x = (f'{kopf}<Opacc.DELVRY><DOC><HEADER><DOC_NO>LS{nr}</DOC_NO><ORDER_NO>LX{nr}</ORDER_NO><DELIVERYDATE>15.10.2026'
             f'</DELIVERYDATE></HEADER><TRACKINGLIST><TRACKING_NO>0150{nr}</TRACKING_NO></TRACKINGLIST><POSITIONS>'
             + ''.join(f'<POS><ARTICLE_NO>{a}</ARTICLE_NO><ARTICLE_NAME>Kostüm Grösse M</ARTICLE_NAME><ORDER_QUANTITY>{b}'
                       f'</ORDER_QUANTITY><DELVRY_QUANTITY>{g}</DELVRY_QUANTITY><TEXT>{t}</TEXT></POS>' for a, b, g, t in pos)
             + '</POSITIONS></DOC></Opacc.DELVRY>')
        return x.encode(kod)

    ok, n = True, 0

    def pruef(name, bed, info=''):
        nonlocal ok, n
        n += 1; ok = ok and bool(bed)
        print(f"  {'OK  ' if bed else 'FEHL'} {name}{'' if bed else ' → ' + str(info)[:300]}")
    def offen_aus_paketen(l):
        """Shopify gespielt: die offenen Fortura-Positionen jeder «bereit»-Bestellung = ihr Paket (der Normalfall — Tor offen)."""
        o = {}
        for nr_, t_ in l.items():
            pp = os.path.join(PAKETE, f'{nr_}.json')
            if t_[3] == 'bereit' and os.path.exists(pp):
                for q in json.load(open(pp, encoding='utf-8'))['positionen']:
                    k = fx.norm_artnr(q['artnr']); o.setdefault(nr_, {}); o[nr_][k] = o[nr_].get(k, 0) + int(q['menge'])
        return o
    try:
        # 08.12.2026: Zugang weg ≠ «Server nicht erreichbar»; der Weg zur Wiederherstellung steht ungekürzt im Text
        _anm_alt = fx.anmelden

        def _zugang_weg():
            raise RuntimeError('FORTURA-ZUGANG WEG (/tmp/fortura_env.sh fehlt) — Wiederherstellung: dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md')

        def _curl_sechs():
            raise RuntimeError('curl 6: Could not resolve host')
        try:
            fx.anmelden = _zugang_weg
            z0 = stufe2({}, [], {})
            pruef('Zugang weg → eigene Warnzeile mit dem Weg zurück (ungekürzt)', len(z0) == 1 and z0[0].startswith('⚠️ FORTURA-XML: FORTURA-ZUGANG WEG')
                  and 'FORTURA-ZUGANG-WIEDERHERSTELLEN.md' in z0[0] and 'Server nicht erreichbar' not in z0[0], z0)
            fx.anmelden = _curl_sechs
            z0 = stufe2({}, [], {})
            pruef('curl-Fehler bleibt «Server nicht erreichbar»', len(z0) == 1 and 'Server nicht erreichbar (curl 6' in z0[0], z0)
        finally:
            fx.anmelden = _anm_alt
        led = {'1031': ['1031', '2026-10-13T10:00Z', '93583×1, 90654-2×1', 'xml-hochgeladen', 'ORDERS_LX1031.xml'],
               '1032': ['1032', '2026-10-13T10:00Z', '042156×2', 'xml-hochgeladen', 'ORDERS_LX1032.xml'],
               '1033': ['1033', '2026-10-13T10:00Z', '93583×2', 'xml-hochgeladen', 'ORDERS_LX1033.xml'],
               '1034': ['1034', '2026-10-13T10:00Z', '93583×1', 'bereit', '']}
        shop.update({'1031': [('fortura-93583', 1), ('fortura-90654-2', 1)], '1032': [('fortura-042156', 2)],
                     '1033': [('fortura-93583', 2)]})
        # N2 Ersatzartikel (UTF-8) · N1+N2+N3 führende Null, Latin-1 ohne Kodierungsangabe, «2,000» · N3 echte Teillieferung «1.000»
        desadv['D1031.xml'] = lief('1031', [('93583', '1.000', '1.000', ''), ('99999', '1', '1', 'Ersatzartikel für 90654-2')])
        desadv['D1032.xml'] = lief('1032', [('42156', '2,000', '2,000', '')], 'latin-1')
        desadv['D1033.xml'] = lief('1033', [('93583', '2.000', '1.000', '')], 'cp1252')
        desadv['KAPUTT.xml'] = b'<?xml version="1.0"?><Opacc.DELVRY><DOC>abgeschnitten'
        # N4: Paket für 1034 da, aber der Feed fehlt → kein XML
        json.dump({'positionen': [{'artnr': '93583', 'ean': '', 'menge': 1}], 'lieferadresse': {'firstName': 'A', 'lastName': 'B',
                   'address1': 'Weg 1', 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'}, 'email': 'test@example.ch'},
                  open(os.path.join(PAKETE, '1034.json'), 'w'))
        os.rename(fx.FEED, fx.FEED + '.weg')
        z = stufe2(led, [], offen_aus_paketen(led))
        alles = '\n'.join(z)
        pruef('N2 Ersatzartikel → abweichend', led['1031'][3] == 'abweichend', led['1031'])
        pruef('N2 nur 93583 erfüllt, 90654-2 bleibt offen', gesendet and gesendet[0][0]['fulfillmentOrderLineItems'] == [{'id': 'li-fortura-93583', 'quantity': 1}], gesendet[:1])
        pruef('N2 Warnzeile ABWEICHEND', any('#1031' in x and 'ABWEICHEND' in x and '99999' in x for x in z), alles)
        pruef('N1+N2+N3 Latin-1 ohne Angabe, «042156»=«42156», «2,000»=2 → erfuellt', led['1032'][3] == 'erfuellt', led['1032'])
        pruef('N1 Tracking aus Latin-1-Lieferschein', 'DPD 01501032' in led['1032'][4], led['1032'])
        pruef('N3 «1.000» von «2.000» → teilgeliefert 1/2', led['1033'][3] == 'teilgeliefert' and 'fehlt 93583 1/2' in led['1033'][4], led['1033'])
        pruef('N1 kaputte Datei → Warnzeile', any('KAPUTT.xml unlesbar' in x for x in z), alles)
        pruef('N4 Feed fehlt → kein Upload', led['1034'][3] == 'bereit' and not hoch, (led['1034'], hoch))
        pruef('N4 Warnzeile VE unbekannt', any('#1034' in x and 'NICHT gesendet' in x and 'VE unbekannt' in x for x in z), alles)
        os.rename(fx.FEED + '.weg', fx.FEED)
        z = stufe2(led, [], offen_aus_paketen(led))
        pruef('N4 Feed wieder da → XML hochgeladen', led['1034'][3] == 'xml-hochgeladen' and hoch and hoch[0][0] == 'ORDERS_LX1034.xml', (led['1034'], hoch))
        # 20.10.2026 (#1027): Bestandsprüfung VOR dem Upload — «Lagerbestand Fortura», nicht Bazar/Total
        def paket(nr, art, m):
            json.dump({'positionen': [{'artnr': art, 'ean': '', 'menge': m}], 'lieferadresse': {'firstName': 'A', 'lastName': 'B',
                       'address1': 'Weg 1', 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'}, 'email': 'test@example.ch'},
                      open(os.path.join(PAKETE, f'{nr}.json'), 'w'))
        led['1035'] = ['1035', '2026-10-20T10:00Z', '77777×1', 'bereit', '']; paket('1035', '77777', 1)
        led['1036'] = ['1036', '2026-10-20T10:00Z', '88888×2', 'bereit', '']; paket('1036', '88888', 2)
        hoch.clear()
        z = stufe2(led, [], offen_aus_paketen(led))
        alles = '\n'.join(z)
        pruef('O1 Fortura-Lager 0 → «nicht-lagernd», KEIN Upload', led['1035'][3] == 'nicht-lagernd' and not any(n == 'ORDERS_LX1035.xml' for n, _ in hoch), (led['1035'], hoch))
        pruef('O1 Warnzeile nennt Artikel, Lager und Menge', any('#1035' in x and '77777 Fortura-Lager 0 < 1' in x and 'NICHT bestellt' in x for x in z), alles)
        pruef('O1 genau ausreichend (2 von 2) → XML hochgeladen', led['1036'][3] == 'xml-hochgeladen' and any(n == 'ORDERS_LX1036.xml' for n, _ in hoch), (led['1036'], hoch))
        # O2 Bestand reicht NUR im Bazar: der Feed hat die Spalte «Lagerbestand Bazar» 5, «Lagerbestand Fortura» 0 — es zählt Fortura
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Bazar|Lagerbestand Fortura|Lagerbestand Total|\n99001|1|5|0|5|\n')
        led['1037'] = ['1037', '2026-10-20T10:00Z', '99001×1', 'bereit', '']; paket('1037', '99001', 1)
        stufe2(led, [], offen_aus_paketen(led))
        pruef('O2 nur im Bazar (Bazar 5, Fortura 0, Total 5) → «nicht-lagernd» (der Fall #1027)', led['1037'][3] == 'nicht-lagernd', led['1037'])
        # O3 Feed ohne Spalte «Lagerbestand Fortura» → kein Upload, KEIN Rückfall auf Total
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Total|\n99002|1|9|\n')
        led['1038'] = ['1038', '2026-10-20T10:00Z', '99002×1', 'bereit', '']; paket('1038', '99002', 1)
        z = stufe2(led, [], offen_aus_paketen(led))
        pruef('O3 Spalte fehlt → kein Upload, Status bleibt «bereit»', led['1038'][3] == 'bereit' and not any(n == 'ORDERS_LX1038.xml' for n, _ in hoch), led['1038'])
        pruef('O3 Warnzeile «Bestand unbekannt»', any('#1038' in x and 'Bestand unbekannt' in x for x in z), '\n'.join(z))
        # O4 frischer Feed hat Vorrang vor dem Tages-Feed
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n99003|1|5|\n')
        frisch_pfad = os.path.join(td, 'frisch.csv')
        with open(frisch_pfad, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n99003|1|0|\n')
        frischer_feed = lambda: frisch_pfad
        led['1039'] = ['1039', '2026-10-20T10:00Z', '99003×1', 'bereit', '']; paket('1039', '99003', 1)
        stufe2(led, [], offen_aus_paketen(led))
        pruef('O4 frischer Feed (0) schlägt Tages-Feed (5) → «nicht-lagernd»', led['1039'][3] == 'nicht-lagernd', led['1039'])
        frischer_feed = lambda: None
        with open(fx.FEED, 'w', encoding='cp1252') as f:      # Test-Feed für die folgenden Fälle wiederherstellen
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|1|5|\n90654-2|1|5|\n042156|1|5|\n59774|10|5|\n')
        # nicht-lagernd: Dauerzeile solange die Bestellung offen ist; --geklaert beendet sie; geschlossene Bestellung (nicht in Shopify-Liste) schweigt
        schreibe(led)
        import io, contextlib
        sys.argv = ['x', '--geklaert', '1035']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main()
        pruef('O5 --geklaert beendet «nicht-lagernd»', rc == 0 and ledger()['1035'][3] == 'geklaert', (rc, buf.getvalue()))
        # O6 (#1027): storno/erstattete Bestellung beendet die Verfolgung — nur bei BELEGTEM Storno
        led['1040'] = ['1040', '2026-10-19T10:00Z', '93583×1', 'xml-hochgeladen', 'ORDERS_LX1040.xml']
        led['1041'] = ['1041', '2026-10-19T10:00Z', '93583×1', 'xml-hochgeladen', 'ORDERS_LX1041.xml']
        schreibe(led)
        gql_alt = gql
        def _gql_storno(q, v=None):
            if v and str(v.get('q', '')) == 'name:#1040':
                return {'orders': {'nodes': [{'name': '#1040', 'cancelledAt': '2026-10-20T14:09:51Z', 'displayFinancialStatus': 'PAID',
                                              'transactions': [{'kind': 'SALE', 'status': 'SUCCESS'}, {'kind': 'REFUND', 'status': 'PENDING'}]}]}}
            if v and str(v.get('q', '')) == 'name:#1041':
                return {'orders': {'nodes': [{'name': '#1041', 'cancelledAt': None, 'displayFinancialStatus': 'PARTIALLY_REFUNDED', 'transactions': []}]}}
            return gql_alt(q, v)
        gql = _gql_storno
        sys.argv = ['x']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main()
        gql = gql_alt
        pruef('O6 storniert NACH dem Upload (XML liegt bei Fortura) → «storniert-xml» + Dauerzeile «bei Fortura stornieren» (kein stilles «storniert»)',
              ledger()['1040'][3] == 'storniert-xml' and '#1040' in buf.getvalue() and 'liegt bei Fortura' in buf.getvalue(), (ledger()['1040'], buf.getvalue()))
        pruef('O6 nur teilerstattet (nicht storniert) → bleibt «xml-hochgeladen»', ledger()['1041'][3] == 'xml-hochgeladen', ledger()['1041'])
        pruef('O6 Shopify-Antwort fehlt/unbekannt → nicht beenden', _ist_beendet('9999') is False)
        # ================= 20.10.2026 HÄRTUNG (P1–P12) =================
        hoch.clear()
        # P1 TOR: Bestellung in Shopify nicht mehr bezahlt+offen (storniert/erstattet/erfüllt) → KEIN Upload
        led['1050'] = ['1050', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1050', '93583', 1)
        z = stufe2(led, [], {})
        pruef('P1 nicht mehr offen in Shopify → KEIN Upload, Status bleibt «bereit»', led['1050'][3] == 'bereit' and not any(nm == 'ORDERS_LX1050.xml' for nm, _ in hoch), (led['1050'], hoch))
        pruef('P1 Warnzeile «nicht (mehr) bezahlt/offen» mit Hinweis --bestellt', any('#1050' in x and 'nicht (mehr) bezahlt/offen' in x and '--bestellt 1050' in x for x in z), z)
        # P2 TOR: Menge seit dem Paket geändert (Teilerstattung) → KEIN Upload
        led['1051'] = ['1051', '2026-10-20T10:00Z', '93583×2', 'bereit', '']; paket('1051', '93583', 2)
        z = stufe2(led, [], {'1051': {'93583': 1}})
        pruef('P2 Menge geändert (Paket 2, Shopify 1) → KEIN Upload', led['1051'][3] == 'bereit' and not any(nm == 'ORDERS_LX1051.xml' for nm, _ in hoch), (led['1051'], hoch))
        pruef('P2 Warnzeile «seit dem Paket geändert»', any('#1051' in x and 'seit dem Paket geändert' in x for x in z), z)
        # P3 TOR offen: gleiche Positionen (norm_artnr: «093583» = «93583») → Upload; P5 Ledger steht SOFORT auf Platte (ohne main()/schreibe danach)
        z = stufe2(led, [], {'1051': {'93583': 2}})
        pruef('P3 Shopify = Paket → XML hochgeladen', led['1051'][3] == 'xml-hochgeladen' and any(nm == 'ORDERS_LX1051.xml' for nm, _ in hoch), (led['1051'], hoch))
        pruef('P5 Ledger auf Platte sofort «xml-hochgeladen» (kein späteres schreibe nötig)', ledger().get('1051', [None] * 5)[3] == 'xml-hochgeladen', ledger().get('1051'))
        # P4 AT-MOST-ONCE: Absturz beim Senden → «xml-unterwegs» auf der Platte, nie automatisch wiederholt
        led['1052'] = ['1052', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1052', '93583', 1)
        orig_hoch = fx.hochladen
        def _absturz(sid, o, nm, x):
            raise RuntimeError('Verbindung weg')
        fx.hochladen = _absturz
        z = stufe2(led, [], {'1052': {'93583': 1}})
        fx.hochladen = orig_hoch
        pruef('P4 Absturz im Upload → Platte zeigt «xml-unterwegs» (VOR dem Senden geschrieben)', ledger().get('1052', [None] * 5)[3] == 'xml-unterwegs', ledger().get('1052'))
        n_vor = len(hoch)
        z = stufe2(led, [], {'1052': {'93583': 1}})
        pruef('P4 nächster Lauf: KEIN zweiter Upload (Datei nicht im Ordner → Upload unklar)', len(hoch) == n_vor and led['1052'][3] == 'xml-unterwegs' and any('#1052' in x and 'Upload unklar' in x and '--erneut 1052' in x for x in z), (hoch, z))
        hoch.append(('ORDERS_LX1052.xml', b'<x/>'))
        z = stufe2(led, [], {'1052': {'93583': 1}})
        pruef('P4 Datei liegt im Ordner → «xml-hochgeladen» (nachträglich bestätigt)', led['1052'][3] == 'xml-hochgeladen' and any('nachträglich bestätigt' in x for x in z), (led['1052'], z))
        led['1053'] = ['1053', '2026-10-20T10:00Z', '93583×1', 'xml-unterwegs', 'ORDERS_LX1053.xml']
        schreibe(led)
        sys.argv = ['x', '--erneut', '1053']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main()
        pruef('P4 --erneut gibt «xml-unterwegs» wieder frei (→ «bereit»)', rc == 0 and ledger()['1053'][3] == 'bereit', (rc, buf.getvalue()))
        sys.argv = ['x', '--erneut', '1031']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main()
        pruef('P4 --erneut lehnt andere Status ab', rc == 1, (rc, buf.getvalue()))
        led.pop('1053', None); schreibe(led)
        # P6 FEED-PLAUSIBILITÄT: zu wenig Zeilen / zu alt → Bestand unbekannt, KEIN Upload
        led['1054'] = ['1054', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1054', '93583', 1)
        FEED_MIN_ZEILEN = 100
        z = stufe2(led, [], {'1054': {'93583': 1}})
        pruef('P6 Feed mit zu wenig Zeilen → «Bestand unbekannt», KEIN Upload', led['1054'][3] == 'bereit' and any('#1054' in x and 'Bestand unbekannt' in x and 'Zeilen' in x for x in z) and not any(nm == 'ORDERS_LX1054.xml' for nm, _ in hoch), (led['1054'], z))
        FEED_MIN_ZEILEN = 1
        t_alt = time.time() - 40 * 3600
        os.utime(fx.FEED, (t_alt, t_alt))
        z = stufe2(led, [], {'1054': {'93583': 1}})
        pruef('P6 Tages-Feed 40 h alt → «Bestand unbekannt … alt», KEIN Upload', led['1054'][3] == 'bereit' and any('#1054' in x and 'h alt' in x for x in z), (led['1054'], z))
        os.utime(fx.FEED, None)
        pruef('P6 feed_pruefen: frischer Test-Feed ist brauchbar', feed_pruefen(fx.FEED)[0], feed_pruefen(fx.FEED))
        # P7 KEIN RÜCKFALL: frischer Feed lesbar, aber ohne Spalte → Bestand unbekannt, obwohl der Tages-Feed die Spalte hat
        ohne_spalte = os.path.join(td, 'frisch_ohne.csv')
        with open(ohne_spalte, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Bestand|\n93583|1|9|\n')
        frischer_feed = lambda: ohne_spalte
        z = stufe2(led, [], {'1054': {'93583': 1}})
        pruef('P7 frischer Feed ohne Spalte → KEIN Rückfall auf den Tages-Feed', led['1054'][3] == 'bereit' and any('#1054' in x and 'frischer Feed ohne Spalte' in x for x in z) and not any(nm == 'ORDERS_LX1054.xml' for nm, _ in hoch), (led['1054'], z))
        frischer_feed = lambda: None
        z = stufe2(led, [], {'1054': {'93583': 1}})
        pruef('P7 Gegenprobe: ohne frischen Feed gilt der plausible Tages-Feed → Upload', led['1054'][3] == 'xml-hochgeladen', (led['1054'], z))
        # P8 ERSTATTUNGSBELEG: Verfolgung endet nur mit Beleg
        gql_p8 = gql
        def _gql_b(q, v=None):
            nm = str((v or {}).get('q', '')).split('#')[-1]
            tab = {'1060': {'cancelledAt': 'x', 'displayFinancialStatus': 'PAID', 'transactions': [{'kind': 'SALE', 'status': 'SUCCESS'}]},
                   '1061': {'cancelledAt': 'x', 'displayFinancialStatus': 'PAID', 'transactions': [{'kind': 'REFUND', 'status': 'SUCCESS'}]},
                   '1062': {'cancelledAt': None, 'displayFinancialStatus': 'REFUNDED', 'transactions': []},
                   '1063': {'cancelledAt': None, 'displayFinancialStatus': 'VOIDED', 'transactions': []},
                   '1064': {'cancelledAt': None, 'displayFinancialStatus': 'PAID', 'transactions': [{'kind': 'REFUND', 'status': 'PENDING'}]},
                   '1065': {'cancelledAt': 'x', 'displayFinancialStatus': 'PAID', 'transactions': [{'kind': 'REFUND', 'status': 'FAILURE'}]}}
            return {'orders': {'nodes': [dict(name='#' + nm, **tab[nm])] if nm in tab else []}}
        gql = _gql_b
        pruef('P8 storniert OHNE Erstattung → NICHT beendet (Kundin wartet auf Geld)', _ist_beendet('1060') is False)
        pruef('P8 storniert + REFUND SUCCESS → beendet', _ist_beendet('1061') is True)
        pruef('P8 REFUNDED / VOIDED → beendet', _ist_beendet('1062') is True and _ist_beendet('1063') is True)
        pruef('P8 Teilerstattung (nicht storniert) → nicht beendet', _ist_beendet('1064') is False)
        pruef('P8 storniert + gescheiterte Erstattung → nicht beendet', _ist_beendet('1065') is False)
        gql = gql_p8
        # P9 WERKTAGE: Freitag-Abend → Montag früh ist keine Warn-Frist
        U = dt.timezone.utc
        pruef('P9 Fr 16:00 → Mo 10:00 = 18 Werktage-Stunden', abs(fx.werktag_stunden(dt.datetime(2026, 10, 23, 16, tzinfo=U), dt.datetime(2026, 10, 26, 10, tzinfo=U)) - 18) < 1e-6)
        pruef('P9 Sa → So = 0 · Mo 08 → Mo 20 = 12', fx.werktag_stunden(dt.datetime(2026, 10, 24, 6, tzinfo=U), dt.datetime(2026, 10, 25, 22, tzinfo=U)) == 0
              and abs(fx.werktag_stunden(dt.datetime(2026, 10, 19, 8, tzinfo=U), dt.datetime(2026, 10, 19, 20, tzinfo=U)) - 12) < 1e-6)
        # P10 EXAKTE ArtNr zuerst: «0123» und «123» sind im Feed zwei Artikel
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n0123|1|7|\n123|4|2|\n')
        pruef('P10 «123» → exakte Zeile (Bestand 2, VE 4)', fx.bestand_aus_feed(['123']) == {'123': 2} and fx.ve_aus_feed(['123']) == {'123': 4}, (fx.bestand_aus_feed(['123']), fx.ve_aus_feed(['123'])))
        pruef('P10 «0123» → exakte Zeile (Bestand 7, VE 1)', fx.bestand_aus_feed(['0123']) == {'0123': 7} and fx.ve_aus_feed(['0123']) == {'0123': 1})
        pruef('P10 «00123» (nur lockere Treffer) → kleinerer Bestand 2, grössere VE 4', fx.bestand_aus_feed(['00123']) == {'00123': 2} and fx.ve_aus_feed(['00123']) == {'00123': 4})
        with open(fx.FEED, 'w', encoding='cp1252') as f:      # Test-Feed für die folgenden Fälle wiederherstellen
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|1|5|\n90654-2|1|5|\n042156|1|5|\n59774|10|5|\n')
        # P11 main() reicht das Tor durch: Shopify-Liste → offen → Upload; Menge geändert / nicht mehr in der Liste → Halt
        def _knoten(nr_, menge):
            return {'name': '#' + nr_, 'createdAt': '2026-10-20T10:00:00Z', 'displayFulfillmentStatus': 'UNFULFILLED', 'email': 't@e.ch',
                    'shippingAddress': {'firstName': 'A', 'lastName': 'B', 'address1': 'Weg 1', 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'},
                    'lineItems': {'nodes': [{'sku': 'fortura-93583', 'title': 'T', 'quantity': menge, 'unfulfilledQuantity': menge,
                                             'variant': {'barcode': '123'}}]}}
        liste = [_knoten('1070', 1), _knoten('1071', 2)]
        gql_m = gql
        def _gql_q(q, v=None):
            if 'financial_status:paid' in q:
                return {'orders': {'nodes': liste}}
            return gql_m(q, v)
        gql = _gql_q
        led = ledger()
        led['1071'] = ['1071', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1071', '93583', 1)     # Paket: 1 — Shopify führt jetzt 2
        led['1072'] = ['1072', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1072', '93583', 1)     # nicht mehr in der Liste (storniert)
        schreibe(led)
        hoch.clear(); sys.argv = ['x']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main()
        out = buf.getvalue()
        pruef('P11 main(): #1070 (neu, bezahlt+offen) → XML hochgeladen', ledger()['1070'][3] == 'xml-hochgeladen' and any(nm == 'ORDERS_LX1070.xml' for nm, _ in hoch), (ledger().get('1070'), hoch))
        pruef('P11 main(): #1071 Menge geändert → KEIN Upload, Zeile «geändert»', ledger()['1071'][3] == 'bereit' and not any(nm == 'ORDERS_LX1071.xml' for nm, _ in hoch) and 'seit dem Paket geändert' in out, out)
        pruef('P11 main(): #1072 nicht mehr offen (ohne Erstattungsbeleg) → KEIN Upload, Zeile «nicht (mehr) bezahlt/offen»', ledger()['1072'][3] == 'bereit' and not any(nm == 'ORDERS_LX1072.xml' for nm, _ in hoch) and '#1072' in out and 'nicht (mehr) bezahlt/offen' in out, out)
        gql = gql_m
        led = ledger()
        for k in ('1070', '1071', '1072'):
            led.pop(k, None)
        schreibe(led)
        # P12 DESADV löst auch eine «xml-unterwegs»-Bestellung auf (der Upload kam an, nur die Quittung ging verloren); Timeout-Invariante
        led['1080'] = ['1080', '2026-10-20T10:00Z', '93583×1', 'xml-unterwegs', 'ORDERS_LX1080.xml']
        desadv['D1080.xml'] = lief('1080', [('93583', '1', '1', '')])
        shop['1080'] = [('fortura-93583', 1)]
        stufe2(led, [], {})
        pruef('P12 Lieferschein für «xml-unterwegs» → «erfuellt» (Tracking trotz verlorener Quittung)', led['1080'][3] == 'erfuellt' and 'DPD 01501080' in led['1080'][4], led['1080'])
        desadv.pop('D1080.xml', None)
        pruef('P12 Abruf-Timeout liegt unter dem Aufrufer-Timeout (engine_keepalive.sh: timeout 120)', FEED_ABRUF_TIMEOUT < 120, FEED_ABRUF_TIMEOUT)
        # ================= 20.10.2026 HÄRTUNG, Prüfer-Runde (Q1–Q14) =================
        def _liste_gql(knoten):
            basis = gql
            def _g(q, v=None):
                if 'financial_status:paid' in q:
                    return {'orders': {'nodes': knoten}}
                return basis(q, v)
            return _g

        def _lauf(*argv):
            sys.argv = ['x', *argv]; b = io.StringIO()
            with contextlib.redirect_stdout(b):
                rc_ = main()
            return rc_, b.getvalue()

        def _knoten2(nr_, menge=1, **extra):
            k = {'name': '#' + nr_, 'createdAt': '2026-10-20T10:00:00Z', 'cancelledAt': None, 'closedAt': None, 'displayFulfillmentStatus': 'UNFULFILLED',
                 'email': 't@e.ch', 'shippingAddress': {'firstName': 'A', 'lastName': 'B', 'address1': 'Weg 1', 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'},
                 'lineItems': {'nodes': [{'sku': 'fortura-93583', 'title': 'T', 'quantity': menge, 'unfulfilledQuantity': menge, 'variant': {'barcode': '123'}}]}}
            k.update(extra)
            return k
        gql_basis = gql
        led = ledger()

        # Q1 Storno NACH dem Upload: XML liegt bei Fortura → «storniert-xml» + Dauerzeile (nie stilles «storniert»), Lieferschein → «trotz Storno VERSANDT»
        led['1100'] = ['1100', '2026-10-20T10:00Z', '93583×1', 'xml-hochgeladen', 'ORDERS_LX1100.xml']; schreibe(led)
        def _gql_q1(q, v=None):
            if v and str(v.get('q', '')) == 'name:#1100':
                return {'orders': {'nodes': [{'name': '#1100', 'cancelledAt': '2026-10-20T14:00:00Z', 'displayFinancialStatus': 'REFUNDED',
                                              'transactions': [{'kind': 'REFUND', 'status': 'SUCCESS'}]}]}}
            return gql_basis(q, v)
        gql = _gql_q1
        _, out = _lauf()
        pruef('Q1 Storno nach Upload → «storniert-xml» + Dauerzeile «bei Fortura stornieren»', ledger()['1100'][3] == 'storniert-xml' and '#1100' in out and 'per Mail stornieren' in out, (ledger()['1100'], out))
        _, out = _lauf()
        pruef('Q1 Dauerzeile steht in JEDEM Lauf', '#1100' in out and 'per Mail stornieren' in out, out)
        n_sendungen = len(gesendet)
        desadv['D1100.xml'] = lief('1100', [('93583', '1', '1', '')])
        shop['1100'] = [('fortura-93583', 1)]
        led_voll = {k_: list(v_) for k_, v_ in ledger().items()}
        schreibe({'1100': led_voll['1100']})                  # NUR diese Zeile: stufe2 muss allein wegen «storniert-xml» laufen
        _, out = _lauf()
        schreibe(led_voll)
        pruef('Q1 Lieferschein trotz Storno → ⚠️ «VERSANDT», Shopify unberührt, Status bleibt', 'trotz Storno/Erstattung VERSANDT' in out and ledger()['1100'][3] == 'storniert-xml' and len(gesendet) == n_sendungen, (out, ledger()['1100']))
        desadv.pop('D1100.xml', None)
        rc_, out = _lauf('--geklaert', '1100')
        pruef('Q1 --geklaert beendet «storniert-xml»', rc_ == 0 and ledger()['1100'][3] == 'geklaert', (rc_, out))
        gql = gql_basis

        # Q2 Adresse/E-Mail ändern sich bis zum Senden: das Paket zieht sie nach, das XML trägt die NEUE Adresse
        led = ledger()
        led['1101'] = ['1101', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1101', '93583', 1); schreibe(led)
        k = _knoten2('1101'); k['shippingAddress'] = dict(k['shippingAddress'], address1='Neuweg 9')
        gql = _liste_gql([k]); hoch.clear()
        _lauf()
        xml_1101 = next((x for nm, x in hoch if nm == 'ORDERS_LX1101.xml'), '')
        pruef('Q2 geänderte Lieferadresse → XML trägt «Neuweg 9», nicht «Weg 1»', 'Neuweg 9' in xml_1101 and '>Weg 1<' not in xml_1101, xml_1101[:200])
        gql = gql_basis

        # Q3 TOR gegen zurückgehaltene/stornierte Bestellungen in der Liste (der Such-Filter allein genügt nicht)
        led = ledger()
        for nr_ in ('1102', '1103'):
            led[nr_] = [nr_, '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket(nr_, '93583', 1)
        schreibe(led)
        gql = _liste_gql([_knoten2('1102', displayFulfillmentStatus='ON_HOLD'), _knoten2('1103', cancelledAt='2026-10-20T14:00:00Z')]); hoch.clear()
        _, out = _lauf()
        pruef('Q3 ON_HOLD → KEIN XML, Zeile nennt den Status', ledger()['1102'][3] == 'bereit' and not any(nm == 'ORDERS_LX1102.xml' for nm, _ in hoch) and 'ON_HOLD' in out, out)
        pruef('Q3 cancelledAt gesetzt (Finanzstatus PAID!) → KEIN XML', ledger()['1103'][3] == 'bereit' and not any(nm == 'ORDERS_LX1103.xml' for nm, _ in hoch) and 'storniert/geschlossen' in out, out)
        gql = _liste_gql([_knoten2('1102')]); _lauf()
        pruef('Q3 Gegenprobe: ON_HOLD aufgehoben (UNFULFILLED) → XML hochgeladen', ledger()['1102'][3] == 'xml-hochgeladen', ledger()['1102'])
        gql = gql_basis

        # Q4 EINE kaputte Bestellung blockiert weder die übrigen noch die Lieferscheine (Paket abgeschnitten → gelöscht, Zeile mit Nummer)
        led = ledger()
        led['1104'] = ['1104', '2026-10-20T10:00Z', '93583×1', 'bereit', '']
        open(os.path.join(PAKETE, '1104.json'), 'w').write('{"positionen": [{"artnr": "9358')
        led['1105'] = ['1105', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1105', '93583', 1)
        led['1106'] = ['1106', '2026-10-20T10:00Z', '93583×1', 'xml-hochgeladen', 'ORDERS_LX1106.xml']
        desadv['D1106.xml'] = lief('1106', [('93583', '1', '1', '')]); shop['1106'] = [('fortura-93583', 1)]
        hoch.clear()
        z = stufe2(led, [], {'1104': {'93583': 1}, '1105': {'93583': 1}})
        pruef('Q4 kaputtes Paket → Zeile mit «#1104», Datei gelöscht (Neubau im nächsten Lauf)', any('#1104' in x and 'Paket unlesbar' in x for x in z) and not os.path.exists(os.path.join(PAKETE, '1104.json')), z)
        pruef('Q4 die gesunde Bestellung #1105 läuft trotzdem durch', led['1105'][3] == 'xml-hochgeladen', led['1105'])
        pruef('Q4 und der Lieferschein #1106 wird trotzdem verarbeitet', led['1106'][3] == 'erfuellt', led['1106'])
        desadv.pop('D1106.xml', None)
        led['1103b'] = ['1103b', '2026-10-20T10:00Z', '93583×1', 'bereit', '']
        json.dump({'positionen': [{'artnr': '93583', 'ean': ''}], 'lieferadresse': {}, 'email': ''}, open(os.path.join(PAKETE, '1103b.json'), 'w'))   # «menge» fehlt → KeyError tief in der Verarbeitung
        led['1103c'] = ['1103c', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1103c', '93583', 1)
        z = stufe2(led, [], {'1103b': {'93583': 1}, '1103c': {'93583': 1}})
        pruef('Q4 unerwartete Ausnahme in #1103b → Zeile mit Nummer, #1103c läuft trotzdem durch', any('#1103b' in x and 'Fehler in der Verarbeitung' in x for x in z) and led['1103c'][3] == 'xml-hochgeladen', (z, led['1103c']))
        led.pop('1103b'); led.pop('1103c'); schreibe(led)

        # Q5 Upload-Fehler nach Klasse: DNS/Verbindung (curl 6/7) = nichts gesendet → zurück auf «bereit»; Timeout (curl 28) = unklar → «xml-unterwegs»
        led = ledger()
        led['1107'] = ['1107', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1107', '93583', 1)
        led['1108'] = ['1108', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1108', '93583', 1)
        orig_hoch = fx.hochladen
        def _fehler(msg, nur):
            def f_(sid, o, nm, x):
                if nm == f'ORDERS_LX{nur}.xml':
                    raise RuntimeError(msg)
                return orig_hoch(sid, o, nm, x)
            return f_
        fx.hochladen = _fehler('curl 7: Failed to connect', '1107')
        z = stufe2(led, [], {'1107': {'93583': 1}})
        pruef('Q5 curl 7 (nicht verbunden) → zurück auf «bereit», Zeile «nicht gesendet»', led['1107'][3] == 'bereit' and any('#1107' in x and 'nicht gesendet' in x for x in z), (led['1107'], z))
        fx.hochladen = _fehler('curl 28: Operation timed out', '1108')
        z = stufe2(led, [], {'1108': {'93583': 1}})
        pruef('Q5 curl 28 (Timeout) → «xml-unterwegs», Zeile «NICHT im Portal bestellen»', led['1108'][3] == 'xml-unterwegs' and any('#1108' in x and 'NICHT im Portal bestellen' in x for x in z), (led['1108'], z))
        fx.hochladen = orig_hoch

        # Q6 Bestandsprüfung: Bedarf je ArtNr SUMMIERT, und was dieser Lauf schon zugesagt hat, zählt (zwei Bestellungen um den letzten Artikel)
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|1|3|\n')
        led = ledger()
        led['1109'] = ['1109', '2026-10-20T10:00Z', '93583×2, 93583×2', 'bereit', '']
        json.dump({'positionen': [{'artnr': '93583', 'ean': '', 'menge': 2}, {'artnr': '93583', 'ean': '', 'menge': 2}],
                   'lieferadresse': {'firstName': 'A', 'lastName': 'B', 'address1': 'Weg 1', 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'}, 'email': 't@e.ch'},
                  open(os.path.join(PAKETE, '1109.json'), 'w'))
        z = stufe2(led, [], {'1109': {'93583': 4}})
        pruef('Q6 zwei Positionen derselben ArtNr (2+2) bei Lager 3 → «nicht-lagernd»', led['1109'][3] == 'nicht-lagernd' and 'Fortura-Lager 3 < 4' in led['1109'][4], (led['1109'], z))
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|1|1|\n')
        for nr_ in ('1110', '1111'):
            led[nr_] = [nr_, '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket(nr_, '93583', 1)
        z = stufe2(led, [], {'1110': {'93583': 1}, '1111': {'93583': 1}})
        pruef('Q6 zwei Bestellungen um den LETZTEN Artikel: die erste geht raus, die zweite ist «nicht-lagernd»', led['1110'][3] == 'xml-hochgeladen' and led['1111'][3] == 'nicht-lagernd', (led['1110'], led['1111']))
        with open(fx.FEED, 'w', encoding='cp1252') as f:      # Test-Feed für die folgenden Fälle wiederherstellen
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|1|5|\n90654-2|1|5|\n042156|1|5|\n59774|10|5|\n')

        # Q7 VE aus DERSELBEN Quelle wie der Bestand: frischer Feed VE 10 (Bündel) schlägt den Tages-Feed VE 1 — keine Einzelstück-Bestellung eines Bündels
        frisch_ve = os.path.join(td, 'frisch_ve.csv')
        with open(frisch_ve, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|10|50|\n')
        frischer_feed = lambda: frisch_ve
        led = ledger()
        led['1112'] = ['1112', '2026-10-20T10:00Z', '93583×1', 'bereit', '']; paket('1112', '93583', 1)
        hoch.clear()
        z = stufe2(led, [], {'1112': {'93583': 1}})
        pruef('Q7 frischer Feed meldet VE 10 → KEIN XML mit Menge 1 (Bündel), Zeile «NICHT gesendet»', led['1112'][3] == 'bereit' and not any(nm == 'ORDERS_LX1112.xml' for nm, _ in hoch) and any('#1112' in x and 'NICHT gesendet' in x for x in z), (led['1112'], z, hoch))
        frischer_feed = lambda: None

        # Q8 doppelte Ledger-Zeilen (git merge --union zweier Rechner): der WEITERE Zustand gewinnt, nie «bereit» über «xml-hochgeladen»
        led_vor_q8 = {k_: list(v_) for k_, v_ in ledger().items()}
        with open(LEDGER, 'w', encoding='utf-8') as f:
            f.write('nr\tzeit\tpositionen\tstatus\tfortura_auftrag\n1120\tx\t93583×1\txml-hochgeladen\tORDERS_LX1120.xml\n1120\tx\t93583×1\tbereit\t\n'
                    '1121\tx\t93583×1\tbereit\t\n1121\tx\t93583×1\tversandt\tx\n')
        pruef('Q8 «xml-hochgeladen» dann «bereit» (Union) → xml-hochgeladen', ledger()['1120'][3] == 'xml-hochgeladen', ledger()['1120'])
        pruef('Q8 «bereit» dann «versandt» → versandt', ledger()['1121'][3] == 'versandt', ledger()['1121'])
        led = {k_: list(v_) for k_, v_ in led_vor_q8.items()}
        schreibe(led)

        # Q9 ATOMARES Schreiben: stirbt der Lauf mitten im Schreiben (fsync wirft), bleibt das alte Ledger vollständig
        vorher = open(LEDGER, encoding='utf-8').read()
        fsync_alt = os.fsync
        def _kaputt(fd):
            raise OSError('Platte voll')
        os.fsync = _kaputt
        try:
            schreibe({'9999': ['9999', 'x', 'y', 'bereit', '']})
            geworfen = False
        except OSError:
            geworfen = True
        finally:
            os.fsync = fsync_alt
        pruef('Q9 Schreibfehler → altes Ledger unverändert (kein Abschneiden)', geworfen and open(LEDGER, encoding='utf-8').read() == vorher, open(LEDGER, encoding='utf-8').read()[:120])
        pruef('Q9 erfolgreiches Schreiben hinterlässt keine .tmp-Datei', (schreibe(led), not os.path.exists(LEDGER + '.tmp'))[1])

        # Q10 «Paket löschen» (Abhilfe des Tors): die Ledger-Positionen ziehen mit — sonst falscher Teillieferungs-Alarm
        led = ledger()
        led['1130'] = ['1130', '2026-10-01T10:00Z', '93583×2, 90654-2×1', 'bereit', '']; schreibe(led)
        gql = _liste_gql([_knoten2('1130', 2)]); hoch.clear()
        _lauf()
        pruef('Q10 Paket neu gebaut → Ledger-Positionen = «93583×2» (nicht mehr «…, 90654-2×1»)', '90654-2' not in ledger()['1130'][2] and ledger()['1130'][2] == '93583×2', ledger()['1130'])
        gql = gql_basis

        # Q11 die Uhr der 24-h-Warnung startet mit dem SENDEN (t[1]), nicht mit der Erstsichtung
        heute_ = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d')
        pruef('Q11 Zeitstempel nach Upload = heute (Erstsichtung war 01.10. 10:00)', ledger()['1130'][1].startswith(heute_) and ledger()['1130'][3] == 'xml-hochgeladen', ledger()['1130'])

        # Q12 Warnschwelle IN DER ENGINE (Werktage): Freitag-Abend-Upload warnt am Wochenende nicht, am Montagabend schon
        class _FixDT(datetime_echt):
            fix = None
            @classmethod
            def now(cls, tz=None):
                return cls.fix
        dt.datetime = _FixDT
        try:
            led = {'1140': ['1140', '2026-10-23T16:00Z', '93583×1', 'xml-hochgeladen', 'ORDERS_LX1140.xml']}
            def _zeile(jetzt_):
                _FixDT.fix = jetzt_
                zz = stufe2(led, [], {})
                return next((x for x in zz if '#1140 ' in x), '')
            U = dt.timezone.utc
            sa = _zeile(datetime_echt(2026, 10, 24, 20, 0, tzinfo=U))
            mo = _zeile(datetime_echt(2026, 10, 26, 20, 0, tzinfo=U))
            led['1140'][1] = '2026-10-20T10:00Z'
            mi_fruh = _zeile(datetime_echt(2026, 10, 21, 9, 0, tzinfo=U))
            mi_spaet = _zeile(datetime_echt(2026, 10, 21, 12, 0, tzinfo=U))
        finally:
            dt.datetime = datetime_echt
        pruef('Q12 Fr 16:00 Upload → Sa 20:00 (8 Werktage-h): KEINE Warnung', sa.startswith('FORTURA') and 'Storno-Mail' not in sa, sa)
        pruef('Q12 Fr 16:00 Upload → Mo 20:00 (28 Werktage-h): Warnung + Hinweis Storno-Mail', mo.startswith('⚠️') and 'Storno-Mail' in mo, mo)
        pruef('Q12 Di 10:00 → Mi 09:00 (23 h): keine Warnung · Mi 12:00 (26 h): Warnung', mi_fruh.startswith('FORTURA') and mi_spaet.startswith('⚠️'), (mi_fruh, mi_spaet))

        # Q13 frischer_feed() mit Attrappenskript: Erfolg · Hänger (Prozessgruppe wird beendet) · rc≠0 · keine Datei (alter Feed wird NICHT wiederverwendet) · zu wenig Zeilen
        import stat as _stat, time as _t
        skriptdir = os.path.join(td, 'skript'); os.makedirs(skriptdir)
        sk = os.path.join(skriptdir, 'fortura_fetch_feed.sh')
        with open(sk, 'w') as f:
            f.write('#!/bin/bash\ncase "$FAKE_MODE" in\n'
                    ' ok) yes "93583|1|5|aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" | head -n 20000 > "$1" ;;\n'
                    ' wenig) yes "$(head -c 700 /dev/zero | tr "\\0" a)" | head -n 2000 > "$1" ;;\n'
                    ' haenger) sleep 60 & echo $! > "$FAKE_PIDFILE"; wait ;;\n'
                    ' fehler) yes "x" | head -n 900000 > "$1"; exit 3 ;;\n'
                    ' keine) exit 0 ;;\nesac\n')
        os.chmod(sk, os.stat(sk).st_mode | _stat.S_IXUSR)
        HIER, FEED_FRISCH, FEED_ABRUF_TIMEOUT = skriptdir, os.path.join(td, 'frisch_echt.csv'), 2
        FEED_MIN_ZEILEN = 10000
        pid_datei = os.path.join(td, 'kind.pid'); os.environ['FAKE_PIDFILE'] = pid_datei
        try:
            os.environ['FAKE_MODE'] = 'ok'
            pruef('Q13 Abruf ok (20000 Zeilen, > 1 MB) → Pfad', frischer_echt() == FEED_FRISCH and os.path.getsize(FEED_FRISCH) > 1_000_000)
            os.environ['FAKE_MODE'] = 'keine'
            pruef('Q13 Skript ohne Datei → None, der ALTE Feed wird nicht wiederverwendet (vorher gelöscht)', frischer_echt() is None and not os.path.exists(FEED_FRISCH))
            os.environ['FAKE_MODE'] = 'fehler'
            pruef('Q13 Skript rc=3 (obwohl Datei da) → None', frischer_echt() is None)
            os.environ['FAKE_MODE'] = 'wenig'
            pruef('Q13 > 1 MB aber nur 2000 Zeilen (< 10000) → None', frischer_echt() is None)
            os.environ['FAKE_MODE'] = 'haenger'
            t0_ = _t.time(); ergebnis = frischer_echt(); dauer = _t.time() - t0_
            _t.sleep(0.5)
            kind_tot = True
            try:
                kind = int(open(pid_datei).read().strip())
                zustand_ = open(f'/proc/{kind}/stat').read().rsplit(')', 1)[1].split()[0]     # 'Z' = beendet, nur nicht abgeholt (Container ohne init-Reaper)
                kind_tot = zustand_ == 'Z'
            except (ProcessLookupError, FileNotFoundError, ValueError, OSError):
                pass
            pruef('Q13 Hänger → None nach Timeout (2 s) UND das Kind-Prozess (sleep 60) ist beendet', ergebnis is None and dauer < 10 and kind_tot, (ergebnis, dauer, kind_tot))
        finally:
            HIER, FEED_FRISCH, FEED_ABRUF_TIMEOUT = hier_alt, frisch_alt, timeout_alt
            FEED_MIN_ZEILEN = 1
            os.environ.pop('FAKE_MODE', None)

        # Q14 Tor-Normalisierung: Paket «042156», Shopify-Position «42156» → gleiche Ware, Upload
        led = ledger()
        led['1150'] = ['1150', '2026-10-20T10:00Z', '042156×1', 'bereit', '']; paket('1150', '042156', 1)
        z = stufe2(led, [], {'1150': {fx.norm_artnr('42156'): 1}})
        pruef('Q14 «042156» im Paket = «42156» in Shopify → XML hochgeladen', led['1150'][3] == 'xml-hochgeladen', (led['1150'], z))
        led = ledger()
        schreibe(led)
        gql = gql_basis

        # Q15 Kill NACH der Shopify-Sendung: der Zustand «versandt» steht schon auf der Platte (sonst Dauer-Falschmeldung «Sendung NICHT eingetragen»)
        led = ledger()
        led['1160'] = ['1160', '2026-10-20T10:00Z', '93583×1', 'xml-hochgeladen', 'ORDERS_LX1160.xml']; schreibe(led)
        desadv['D1160.xml'] = lief('1160', [('93583', '1', '1', '')])
        global sendung_eintragen
        sendung_alt = sendung_eintragen
        def _stirbt(nr_, tracking, geliefert):
            raise RuntimeError('Container-Neustart mitten in der Sendung')
        sendung_eintragen = _stirbt
        try:
            stufe2(led, [], {})
        finally:
            sendung_eintragen = sendung_alt
            desadv.pop('D1160.xml', None)
        pruef('Q15 Absturz in der Shopify-Sendung → Platte zeigt schon «versandt» (Zustand VOR der Sendung gesichert)', ledger()['1160'][3] == 'versandt', ledger().get('1160'))
        led = ledger(); led.pop('1160', None); schreibe(led)

        # main(): «abweichend» meldet sich in jedem Lauf (Shopify führt #1031 nicht mehr als offen), bis --geklaert
        schreibe(led)
        import io, contextlib
        for runde in (1, 2):
            sys.argv = ['x']; buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main()
            pruef(f'main() Lauf {runde}: Zeile ABWEICHEND #1031', 'ABWEICHEND' in buf.getvalue() and '#1031' in buf.getvalue(), buf.getvalue())
        sys.argv = ['x', '--geklaert', '1031']
        with contextlib.redirect_stdout(io.StringIO()):
            main()
        sys.argv = ['x']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main()
        pruef('--geklaert beendet die Zeile', '#1031' not in buf.getvalue() and ledger()['1031'][3] == 'geklaert', buf.getvalue())

        # ================= 28.10.2026 HÄRTUNG (R1–R8, Zweitmeinung Codex; jeder Fall vorher am alten Code nachgestellt) =================
        gql_ende = gql
        sperre_alt, SPERRE = SPERRE, os.path.join(td, 'engine.lock')
        s1 = _sperre_holen(); s2 = _sperre_holen()
        pruef('R1 Sperre: der erste Lauf bekommt sie, ein zweiter gleichzeitiger NICHT', s1 not in (None, 'ohne') and s2 is None, (s1, s2))
        import subprocess
        zweiter = subprocess.run([sys.executable, '-B', os.path.abspath(__file__)], env={'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'FORTURA_SPERRE': SPERRE, 'HOME': td},
                                 capture_output=True, text=True, timeout=60)
        pruef('R1 zweiter PROZESS (echter Aufruf) meldet «ein anderer Lauf ist noch aktiv», Exit 0, tut nichts',
              zweiter.returncode == 0 and 'ein anderer Lauf ist noch aktiv' in zweiter.stdout, (zweiter.returncode, zweiter.stdout, zweiter.stderr[-200:]))
        s1.close(); s3 = _sperre_holen()
        pruef('R1 nach dem Ende des ersten Laufs ist die Sperre wieder frei', s3 not in (None, 'ohne'), s3)
        s3.close()
        SPERRE = os.path.join(td, 'gibt-es-nicht', 'engine.lock')
        pruef('R1 Sperre nicht möglich (Ordner fehlt) → «ohne»: der Lauf darf trotzdem laufen', _sperre_holen() == 'ohne')
        SPERRE = sperre_alt

        # R2: ein anderer Lauf sendet während unseres Feed-Abrufs (Ledger auf der Platte springt auf «xml-hochgeladen»)
        hoch.clear(); led = ledger()
        led['2001'] = ['2001', '2026-10-28T08:00Z', '93583×1', 'bereit', '']; paket('2001', '93583', 1); schreibe(led)
        def _anderer_lauf_sendet():
            fremd = ledger(); fremd['2001'][3] = 'xml-hochgeladen'; fremd['2001'][4] = 'ORDERS_LX2001.xml'; schreibe(fremd)
            return None
        frischer_feed = _anderer_lauf_sendet
        z = stufe2(led, [], offen_aus_paketen({'2001': led['2001']}))
        frischer_feed = lambda: None
        schreibe(led)                                    # wie das Ende von main(): der in-memory-Stand darf den fremden NICHT zurückdrehen
        pruef('R2 anderer Lauf hat inzwischen gesendet → KEIN zweiter Upload', not any(n_ == 'ORDERS_LX2001.xml' for n_, _ in hoch), hoch)
        pruef('R2 Warnzeile nennt das Ledger', any('#2001' in x and 'Ledger steht inzwischen' in x for x in z), z)
        pruef('R2 das abschliessende schreibe() dreht den fremden Stand nicht auf «bereit» zurück', ledger()['2001'][3] == 'xml-hochgeladen', ledger().get('2001'))
        led = ledger(); led['2002'] = ['2002', '2026-10-28T08:00Z', '93583×1', 'bereit', '']; paket('2002', '93583', 1); schreibe(led)
        z = stufe2(led, [], offen_aus_paketen({'2002': led['2002']}))
        pruef('R2 Gegenprobe: ohne anderen Lauf wird genau einmal hochgeladen', [n_ for n_, _ in hoch].count('ORDERS_LX2002.xml') == 1 and led['2002'][3] == 'xml-hochgeladen', (hoch, led['2002']))

        # R3: die Datei liegt beim frischen Lesen schon im Ordner (anderer Rechner war schneller)
        led = ledger(); led['2003'] = ['2003', '2026-10-28T08:00Z', '93583×1', 'bereit', '']; paket('2003', '93583', 1); schreibe(led)
        frischer_feed = lambda: hoch.append(('ORDERS_LX2003.xml', b'x')) or None
        n_vor = len(hoch)
        z = stufe2(led, [], offen_aus_paketen({'2003': led['2003']}))
        frischer_feed = lambda: None
        pruef('R3 Datei liegt frisch gelesen schon im Ordner → nicht noch einmal gesendet, Status «xml-hochgeladen»', len(hoch) == n_vor + 1 and led['2003'][3] == 'xml-hochgeladen', (hoch[-2:], led['2003']))
        pruef('R3 Zeile «liegt bereits bei Fortura»', any('#2003' in x and 'liegt bereits bei Fortura' in x for x in z), z)

        # R4: ein defekter Lieferschein (Download-Fehler) stoppt die übrigen nicht
        led = ledger(); led['2004'] = ['2004', '2026-10-28T08:00Z', '93583×1', 'xml-hochgeladen', 'ORDERS_LX2004.xml']; schreibe(led)
        shop['2004'] = [('fortura-93583', 1)]
        desadv.clear(); desadv['A_DEFEKT.xml'] = b'x'; desadv['B2004.xml'] = lief('2004', [('93583', '1', '1', '')])
        her_alt = fx.herunterladen
        def _her(sid, pfad):
            if pfad.endswith('A_DEFEKT.xml'):
                raise RuntimeError('curl 56: Recv failure')
            return her_alt(sid, pfad)
        fx.herunterladen = _her
        z = stufe2(led, [], {})
        fx.herunterladen = her_alt
        pruef('R4 defekter Download bei A → B wird trotzdem verarbeitet (Status «erfuellt»)', led['2004'][3] == 'erfuellt', led['2004'])
        pruef('R4 Warnzeile nennt die Datei und die Ursache', any('A_DEFEKT.xml' in x and 'nicht verarbeitet' in x and 'curl 56' in x for x in z), z)
        desadv.clear()

        # R5: Adresse im Paket nicht aktualisierbar (Schreibfehler) → NICHT mit der alten Adresse senden
        import io, contextlib
        def _bestellung(nr_, strasse, pos_extra=None, seite=False, pos_seite=False, sku='fortura-93583'):
            return {'orders': {'pageInfo': {'hasNextPage': seite}, 'nodes': [{'name': '#' + nr_, 'createdAt': '2026-10-28T08:00:00Z', 'cancelledAt': None, 'closedAt': None,
                    'displayFulfillmentStatus': 'UNFULFILLED', 'email': 'test@example.ch',
                    'shippingAddress': {'firstName': 'A', 'lastName': 'B', 'address1': strasse, 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'},
                    'lineItems': {'pageInfo': {'hasNextPage': pos_seite}, 'nodes': [{'sku': sku, 'title': 'Kostüm', 'quantity': 1, 'unfulfilledQuantity': 1,
                                                                                   'variant': {'barcode': ''}}]}}]}}
        def _gql_bestellung(antwort):
            def g(q, v=None):
                return antwort if 'financial_status:paid' in q else gql_ende(q, v)
            return g
        hoch.clear(); led = ledger(); led['2005'] = ['2005', '2026-10-28T08:00Z', '93583×1', 'bereit', '']; schreibe(led); paket('2005', '93583', 1)   # Paket: «Weg 1»
        gql = _gql_bestellung(_bestellung('2005', 'NEU 2'))
        pw_alt = paket_schreiben
        def _pw_kaputt(pfad, inhalt):
            raise PermissionError('Paketordner nicht beschreibbar')
        paket_schreiben = _pw_kaputt
        sys.argv = ['x']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main()
        paket_schreiben = pw_alt
        pruef('R5 Adresse im Paket nicht aktualisierbar → KEIN Upload mit der alten Adresse', not any(n_ == 'ORDERS_LX2005.xml' for n_, _ in hoch), hoch)
        pruef('R5 Warnzeile «Adresse im Paket nicht aktualisierbar» (sauber formuliert, kein «Shopify-Status PAKET:»)', '#2005' in buf.getvalue() and 'Adresse im Paket nicht aktualisierbar' in buf.getvalue()
              and 'Shopify-Status' not in buf.getvalue() and 'PAKET:' not in buf.getvalue(), buf.getvalue())
        sys.argv = ['x']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main()
        pruef('R5 Gegenprobe: schreibbar → das XML trägt die NEUE Adresse', any(n_ == 'ORDERS_LX2005.xml' and 'NEU 2' in str(x_) for n_, x_ in hoch), [n_ for n_, _ in hoch])

        # R6: gelieferte Menge wird über mehrere Positionen derselben Nummer VERBRAUCHT
        shop['2006'] = [('fortura-93583', 1), ('fortura-93583', 1)]
        gesendet.clear()
        ok6, info6 = sendung_eintragen('2006', ['TR6'], {'93583': 1})
        teile6 = [t_ for g_ in gesendet[-1] for t_ in g_['fulfillmentOrderLineItems']] if gesendet else []
        pruef('R6 geliefert 1, zwei offene Positionen derselben SKU → insgesamt 1 erfüllt (nicht 2)', ok6 and sum(t_['quantity'] for t_ in teile6) == 1, (ok6, teile6))
        shop['2007'] = [('fortura-93583', 1), ('fortura-93583', 1)]
        gesendet.clear()
        sendung_eintragen('2007', ['TR7'], {'93583': 2})
        teile7 = [t_ for g_ in gesendet[-1] for t_ in g_['fulfillmentOrderLineItems']] if gesendet else []
        pruef('R6 Gegenprobe: geliefert 2, zwei Positionen → beide erfüllt', sum(t_['quantity'] for t_ in teile7) == 2, teile7)

        # R8 (25.11.2026, #1031): Lieferschein ohne Tracking — schon eingetragen = erledigt, noch offen = Warnung, nie ein Schreibversuch
        shop['2010'] = []
        gesendet.clear()
        ok8, info8 = sendung_eintragen('2010', [], {'93583': 1}, nur_pruefen=True)
        pruef('R8 ohne Tracking, nichts mehr offen → ok, kein fulfillmentCreate', ok8 and not gesendet and 'bereits eingetragen' in info8, (ok8, info8, gesendet))
        shop['2011'] = [('fortura-93583', 1)]
        ok8b, info8b = sendung_eintragen('2011', [], {'93583': 1}, nur_pruefen=True)
        pruef('R8 Gegenprobe: ohne Tracking, Position offen → Warnung, kein fulfillmentCreate', not ok8b and not gesendet and 'noch offen' in info8b, (ok8b, info8b, gesendet))

        # R7: Seitengrenze der Shopify-Abfrage wird sichtbar
        gql = _gql_bestellung(_bestellung('2008', 'Weg 1', seite=True))
        sys.argv = ['x']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main()
        pruef('R7 mehr als 30 offene Bestellungen → Warnzeile', 'mehr als 30 bezahlte offene Bestellungen' in buf.getvalue(), buf.getvalue())
        hoch.clear(); led = ledger(); led['2009'] = ['2009', '2026-10-28T08:00Z', '93583×1', 'bereit', '']; schreibe(led); paket('2009', '93583', 1)
        gql = _gql_bestellung(_bestellung('2009', 'Weg 1', pos_seite=True))
        sys.argv = ['x']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main()
        pruef('R7 Bestellung mit mehr als 30 Positionen → KEIN Upload (Paket wäre unvollständig), Warnzeile', not any(n_ == 'ORDERS_LX2009.xml' for n_, _ in hoch)
              and 'mehr als 30 Positionen' in buf.getvalue() and 'Shopify-Status' not in buf.getvalue() and 'PAKET:' not in buf.getvalue(), (hoch, buf.getvalue()))
        # ================= 08.12.2026 FORTURA-PRÜFER: F1 Push+Totmann · F4 Zustandsmaschine · F5 Sendung ohne Nummer · F6 Hostname · F8 echte Form =================
        # Jeder Fall ist am ALTEN Stand rot (Mutationsprobe: automation/test_fortura_mutanten.py). Frisches Ledger, eigene Nummern 3xxx; NIE ein echter Push, Upload oder Shopify-Aufruf.
        U = dt.timezone.utc

        def iso_vor(minuten=0):
            return (dt.datetime.now(U) - dt.timedelta(minutes=minuten)).strftime('%Y-%m-%dT%H:%MZ')

        def neu_ledger():
            l_ = {}
            schreibe(l_); hoch.clear(); desadv.clear(); gesendet.clear(); gesendet_voll.clear(); gepusht.clear(); schon_gepusht.clear(); shop.clear(); PUSH_WARTE.clear()
            return l_

        def paket_adr(nr_, art_='93583', m_=1, **adr):
            a_ = {'firstName': 'Anna', 'lastName': 'Beispiel', 'address1': 'Testweg 1', 'zip': '3000', 'city': 'Bern', 'countryCodeV2': 'CH'}
            a_.update(adr)
            json.dump({'positionen': [{'artnr': art_, 'ean': '', 'menge': m_}], 'lieferadresse': a_, 'email': 'test@example.ch'}, open(os.path.join(PAKETE, f'{nr_}.json'), 'w'))

        def bestelle(l_, nr_, status='bereit', alt_min=0, t4='', art_='93583', m_=1, **adr):
            l_[nr_] = [nr_, iso_vor(alt_min), f'{art_}×{m_}', status, t4]
            paket_adr(nr_, art_, m_, **adr); schreibe(l_)

        def offen_fuer(*nrs_, art_='93583', m_=1):
            return {x_: {fx.norm_artnr(art_): m_} for x_ in nrs_}

        def anzahl_uploads(nr_):
            return sum(1 for n_, _ in hoch if n_ == f'ORDERS_LX{nr_}.xml')

        def wirft(exc_):
            def f_(sid, o, nm, x):
                raise exc_
            return f_

        def login_wirft(exc_):
            def f_():
                raise exc_
            return f_
        def p_(schluessel):
            return [x for x in gepusht if x[0] == schluessel]

        orig_hochladen, orig_anmelden = fx.hochladen, fx.anmelden
        heute_ = dt.datetime.now(U).strftime('%Y-%m-%d')

        def alter_ordner(sid, o):
            return (dt.datetime.now(U) - dt.timedelta(hours=5)).timestamp()          # der Ordner wurde zuletzt vor 5 h angefasst: lange vor jedem Versuch
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|1|50|\n90654-2|1|50|\n042156|1|50|\n77777|1|0|\n')
        frischer_feed = lambda: None
        FEED_MIN_ZEILEN = 1
        os.utime(fx.FEED, None)

        # ---------- F4: Zustandsmaschine des Uploads, jeder Übergang ----------
        led = neu_ledger(); bestelle(led, '3001')
        beob = {}

        def hoch_beobachtet(sid, o, nm, x):
            beob['platte'] = ledger().get('3001')
            return orig_hochladen(sid, o, nm, x)
        fx.hochladen = hoch_beobachtet
        stufe2(led, [], offen_fuer('3001'))
        fx.hochladen = orig_hochladen
        pruef('F4 Normalweg: VOR dem Senden steht «xml-unterwegs · v1» auf der Platte, danach «xml-hochgeladen» mit reinem Dateinamen, genau ein Upload',
              (beob.get('platte') or [None] * 5)[3] == 'xml-unterwegs' and beob['platte'][4] == 'ORDERS_LX3001.xml · v1' and ledger()['3001'][3] == 'xml-hochgeladen'
              and ledger()['3001'][4] == 'ORDERS_LX3001.xml' and anzahl_uploads('3001') == 1, (beob, ledger().get('3001')))

        led = neu_ledger(); bestelle(led, '3002', alt_min=30)
        t1_vorher = led['3002'][1]
        fx.hochladen = wirft(fx.UploadFehler("Upload ORDERS_LX3002.xml: {'code': 119}", gesendet=False))
        z = stufe2(led, [], offen_fuer('3002'))
        fx.hochladen = orig_hochladen
        pruef('F4 Synology-Fehler 119 (lesbares success:false) → zurück auf «bereit» mit der alten Uhr und leerem Text — NICHT «xml-unterwegs/unklar»',
              ledger()['3002'][3] == 'bereit' and ledger()['3002'][4] == '' and ledger()['3002'][1] == t1_vorher and anzahl_uploads('3002') == 0, ledger().get('3002'))
        pruef('F4 … die Zeile sagt «nicht gesendet» und «nächster Lauf versucht es erneut»', any('#3002' in x and 'nicht gesendet' in x and 'nächster Lauf versucht es erneut' in x for x in z), z)
        stufe2(led, [], offen_fuer('3002'))
        pruef('F4 … der nächste Lauf sendet sie von selbst (genau ein Upload)', ledger()['3002'][3] == 'xml-hochgeladen' and anzahl_uploads('3002') == 1, ledger().get('3002'))

        for code_, soll_ in ((5, 'bereit'), (6, 'bereit'), (7, 'bereit'), (35, 'bereit'), (28, 'xml-unterwegs'), (52, 'xml-unterwegs'), (55, 'xml-unterwegs'), (56, 'xml-unterwegs'), (18, 'xml-unterwegs')):
            nr_ = f'31{code_:02d}'
            led = neu_ledger(); bestelle(led, nr_)
            fx.hochladen = wirft(RuntimeError(f'curl {code_}: Fehler'))                    # Alt-/Attrappenform «curl N:»
            stufe2(led, [], offen_fuer(nr_))
            fx.hochladen = orig_hochladen
            pruef(f'F4 curl {code_} ({"Verbindung/TLS nie aufgebaut" if soll_ == "bereit" else "Antwort offen"}) → «{soll_}»', ledger()[nr_][3] == soll_, ledger().get(nr_))
        led = neu_ledger(); bestelle(led, '3150')
        fx.hochladen = wirft(fx.CurlFehler(7, 'Failed to connect'))
        stufe2(led, [], offen_fuer('3150'))
        fx.hochladen = orig_hochladen
        pruef('F4 typisierter CurlFehler 7 → «bereit»', ledger()['3150'][3] == 'bereit', ledger().get('3150'))

        led = neu_ledger(); bestelle(led, '3003')
        fx.hochladen = wirft(fx.UploadFehler('Upload ORDERS_LX3003.xml: Antwort unlesbar', gesendet=True))
        z = stufe2(led, [], offen_fuer('3003'))
        fx.hochladen = orig_hochladen
        pruef('F4 Antwort unlesbar NACH dem Senden → bleibt «xml-unterwegs · v1»; Zeile «NICHT im Portal bestellen»',
              ledger()['3003'][3] == 'xml-unterwegs' and ledger()['3003'][4] == 'ORDERS_LX3003.xml · v1' and any('#3003' in x and 'NICHT im Portal bestellen' in x for x in z), (ledger().get('3003'), z))
        hoch.append(('ORDERS_LX3003.xml', b'x'))
        stufe2(led, [], offen_fuer('3003'))
        pruef('F4 nächster Lauf: Datei liegt im Ordner → «xml-hochgeladen», KEIN zweiter Upload', ledger()['3003'][3] == 'xml-hochgeladen' and anzahl_uploads('3003') == 1, ledger().get('3003'))

        led = neu_ledger(); bestelle(led, '3004', status='xml-unterwegs', alt_min=10, t4='ORDERS_LX3004.xml · v1')
        fx.ordner_geaendert = alter_ordner
        stufe2(led, [], offen_fuer('3004'))
        pruef('F4 unklarer Upload, Datei FEHLT, Ordner seit vor dem Versuch unverändert → GENAU EIN zweiter Versuch → «xml-hochgeladen»',
              ledger()['3004'][3] == 'xml-hochgeladen' and anzahl_uploads('3004') == 1, (ledger().get('3004'), hoch))
        stufe2(led, [], offen_fuer('3004'))
        stufe2(led, [], offen_fuer('3004'))
        pruef('F4 … und danach nie wieder (kein dritter, kein zweiter Upload in späteren Läufen)', anzahl_uploads('3004') == 1, hoch)

        led = neu_ledger(); bestelle(led, '3017', status='xml-unterwegs', alt_min=10, t4='ORDERS_LX3017.xml · v1', art_='77777')       # Fortura-Bestand 0: unsere eigene Bestellung kann ihn gesenkt haben
        fx.ordner_geaendert = alter_ordner
        stufe2(led, [], offen_fuer('3017', art_='77777'))
        pruef('F4 die Wiederholung prüft den Bestand NICHT noch einmal (der erste Versuch hat ihn geprüft; unsere eigene Bestellung kann ihn gesenkt haben) → Upload, KEIN «nicht-lagernd»',
              anzahl_uploads('3017') == 1 and led['3017'][3] == 'xml-hochgeladen' and not p_('fortura-LX3017-nicht-lagernd'), (led.get('3017'), hoch, gepusht))
        fx.ordner_geaendert = lambda sid, o: None

        def retry_gesperrt(nr_, wie, alt_min=10, t4=None, mtime=None, offen_=True, env_=None, erwarte_zeile='Upload unklar'):
            """Ein unklarer Upload, bei dem die Wiederholung NICHT erlaubt sein darf: kein zweiter Upload, Status bleibt, Zeile nennt den Grund."""
            l_ = neu_ledger()
            bestelle(l_, nr_, status='xml-unterwegs', alt_min=alt_min, t4=t4 or f'ORDERS_LX{nr_}.xml · v1')
            t0_ = dt.datetime.fromisoformat(l_[nr_][1].replace('Z', '+00:00')).timestamp()
            fx.ordner_geaendert = (lambda sid, o: None) if mtime is None else (lambda sid, o: t0_ + mtime)
            if env_ is not None:
                os.environ['FORTURA_UPLOAD_WIEDERHOLEN'] = env_
            try:
                z_ = stufe2(l_, [], offen_fuer(nr_) if offen_ else {})
            finally:
                os.environ.pop('FORTURA_UPLOAD_WIEDERHOLEN', None)
            pruef(f'F4 keine Wiederholung: {wie}', anzahl_uploads(nr_) == 0 and ledger()[nr_][3] == 'xml-unterwegs' and any(f'#{nr_}' in x and erwarte_zeile in x for x in z_),
                  (ledger().get(nr_), z_, hoch))
        retry_gesperrt('3005', 'Ordner wurde NACH dem Versuch angefasst (Datei könnte angekommen und schon abgeholt sein)', mtime=+120)
        retry_gesperrt('3006', 'Ordner-Änderungszeit unlesbar (None)', mtime=None)
        retry_gesperrt('3007', 'Versuch länger als das Fenster her (3 h)', alt_min=180, mtime=-3600)
        retry_gesperrt('3008', 'schon zwei Versuche (v2)', t4='ORDERS_LX3008.xml · v2', mtime=-3600)
        retry_gesperrt('3009', 'Schalter FORTURA_UPLOAD_WIEDERHOLEN=0', mtime=-3600, env_='0')
        retry_gesperrt('3010', 'Bestellung inzwischen nicht mehr offen in Shopify (storniert) → Tor hält, Status bleibt «xml-unterwegs»', mtime=-3600, offen_=False, erwarte_zeile='Wiederholung gestoppt')
        retry_gesperrt('3011', 'Grenze: Ordner 299 s VOR dem Versuch (innerhalb der 300-s-Marge)', mtime=-299)
        led = neu_ledger(); bestelle(led, '3012', status='xml-unterwegs', alt_min=10, t4='ORDERS_LX3012.xml · v1')
        t0_ = dt.datetime.fromisoformat(led['3012'][1].replace('Z', '+00:00')).timestamp()
        fx.ordner_geaendert = lambda sid, o: t0_ - 301
        stufe2(led, [], offen_fuer('3012'))
        pruef('F4 Grenze: Ordner 301 s VOR dem Versuch → Wiederholung erlaubt', anzahl_uploads('3012') == 1 and ledger()['3012'][3] == 'xml-hochgeladen', (ledger().get('3012'), hoch))

        fx.ordner_geaendert = alter_ordner
        led = neu_ledger(); bestelle(led, '3013', status='xml-unterwegs', alt_min=10, t4='ORDERS_LX3013.xml · v1 · angekommen')
        z = stufe2(led, [], offen_fuer('3013'))
        pruef('F4 «angekommen» (Synology sagte success) und die Datei ist weg = Fortura hat sie abgeholt → «xml-hochgeladen», NIE ein zweiter Upload',
              ledger()['3013'][3] == 'xml-hochgeladen' and anzahl_uploads('3013') == 0 and ledger()['3013'][4] == 'ORDERS_LX3013.xml', (ledger().get('3013'), z))

        led = neu_ledger(); bestelle(led, '3014')
        fx.hochladen = lambda sid, o, nm, x: True                      # Synology sagt «success», die Datei erscheint aber nicht im Ordner
        z = stufe2(led, [], offen_fuer('3014'))
        fx.hochladen = orig_hochladen
        pruef('F4 Upload «success», Datei nicht zurücklesbar → «xml-unterwegs · v1 · angekommen», Zeile «nicht zurücklesbar»',
              ledger()['3014'][3] == 'xml-unterwegs' and ledger()['3014'][4] == 'ORDERS_LX3014.xml · v1 · angekommen' and any('#3014' in x and 'nicht zurücklesbar' in x for x in z), (ledger().get('3014'), z))
        stufe2(led, [], offen_fuer('3014'))
        pruef('F4 … der nächste Lauf wiederholt das NIE (Marke «angekommen») und schliesst auf «xml-hochgeladen»', ledger()['3014'][3] == 'xml-hochgeladen' and anzahl_uploads('3014') == 0, ledger().get('3014'))

        led = neu_ledger(); bestelle(led, '3015', status='xml-unterwegs', alt_min=10, t4='ORDERS_LX3015.xml · v1')
        fx.hochladen = wirft(fx.UploadFehler("Upload ORDERS_LX3015.xml: {'code': 119}", gesendet=False))
        stufe2(led, [], offen_fuer('3015'))
        pruef('F4 zweiter Versuch kommt nachweislich nicht an → bleibt «xml-unterwegs · v2» (der erste Versuch ist ja weiter unklar), NICHT «bereit»',
              ledger()['3015'][3] == 'xml-unterwegs' and ledger()['3015'][4] == 'ORDERS_LX3015.xml · v2', ledger().get('3015'))
        fx.hochladen = orig_hochladen
        stufe2(led, [], offen_fuer('3015'))
        pruef('F4 … und es gibt keinen dritten Versuch', anzahl_uploads('3015') == 0 and ledger()['3015'][3] == 'xml-unterwegs', (ledger().get('3015'), hoch))

        class _Kill(BaseException):
            pass
        led = neu_ledger(); bestelle(led, '3016')
        fx.hochladen = wirft(_Kill())
        try:
            stufe2(led, [], offen_fuer('3016'))
        except _Kill:
            pass
        fx.hochladen = orig_hochladen
        pruef('F4 Kill mitten im Upload (Prozess stirbt) → die Platte zeigt «xml-unterwegs · v1»', ledger()['3016'][3] == 'xml-unterwegs' and ledger()['3016'][4] == 'ORDERS_LX3016.xml · v1', ledger().get('3016'))
        led = ledger()
        fx.ordner_geaendert = alter_ordner
        stufe2(led, [], offen_fuer('3016'))
        pruef('F4 … der Lauf DIREKT danach wartet noch (Mindestalter 10 Min., Nachbesserung Mangel 6): kein zweiter Upload, Status «xml-unterwegs · v1»',
              anzahl_uploads('3016') == 0 and ledger()['3016'][3] == 'xml-unterwegs' and ledger()['3016'][4] == 'ORDERS_LX3016.xml · v1', (ledger().get('3016'), hoch))
        led = ledger(); led['3016'][1] = iso_vor(15); schreibe(led)
        stufe2(led, [], offen_fuer('3016'))
        pruef('F4 … 15 Min. später wiederholt der nächste Lauf genau einmal (Beleg: Ordner unverändert, Datei fehlt)', anzahl_uploads('3016') == 1 and ledger()['3016'][3] == 'xml-hochgeladen', (ledger().get('3016'), hoch))
        fx.ordner_geaendert = lambda sid, o: None

        pruef('F4 Zeitbudget: Feed 30 s, Upload 60 s — alle Grenzen an EINER Stelle (fortura_xml.ZEIT_*), die Summe des längsten gesunden Pfads liegt unter dem Engine-Timeout 240',
              FEED_ABRUF_TIMEOUT == fx.ZEIT_FEED == 30 and fx.ZEIT_UPLOAD == 60 and fx.ZEIT_ENGINE == 240
              and 6 * fx.ZEIT_ABFRAGE + fx.ZEIT_FEED + fx.ZEIT_UPLOAD + fx.ZEIT_DOWNLOAD < fx.ZEIT_ENGINE, (FEED_ABRUF_TIMEOUT, fx.ZEIT_FEED, fx.ZEIT_UPLOAD, fx.ZEIT_ENGINE))
        import inspect
        pruef('F4 hochladen() nimmt ZEIT_UPLOAD, keine eingebaute 300', 'ZEIT_UPLOAD' in inspect.getsource(alt[10]) and '300' not in inspect.getsource(alt[10]))

        # ---------- F1: Handy-Meldungen (einmal je Schlüssel, höchstens zwei Zeilen, «die Sitzung kümmert sich») ----------
        gepusht.clear(); schon_gepusht.clear()
        _push('kappe-test', 'T', 'eins\nzwei\ndrei\nvier')
        _push('kappe-test-lang', 'T', 'x' * 500)
        pruef('F1 _push kappt jeden Text auf höchstens zwei Zeilen zu je 120 Zeichen (nie ein langer Absatz aufs Handy)', gepusht[0][2] == 'eins\nzwei' and len(gepusht[1][2]) == 120, gepusht)
        gepusht.clear(); schon_gepusht.clear()
        PUSH_vorher = PUSH
        PUSH = (lambda s_, t_, x_, **k_: (_ for _ in ()).throw(RuntimeError('ntfy kaputt')))
        pruef('F1 ein Fehler im Push-Kanal hält die Engine nie auf (Rückgabe False, keine Ausnahme)', _push('fehler-test', 'T', 'x') is False)
        PUSH = PUSH_vorher
        def text_ok(x):
            return len(x[2].splitlines()) <= 2 and all(len(z_) <= 120 for z_ in x[2].splitlines()) and 'Sitzung' in x[2]
        led = neu_ledger(); bestelle(led, '3101', alt_min=100); bestelle(led, '3102', alt_min=20)
        fx.hochladen = wirft(fx.UploadFehler("Upload: {'code': 119}", gesendet=False))
        stufe2(led, [], offen_fuer('3101', '3102'))
        stufe2(led, [], offen_fuer('3101', '3102'))
        fx.hochladen = orig_hochladen
        pruef('F1 «bereit» seit 100 Min. (Upload scheitert) → genau EIN Push «haengt-bereit» (auch nach zwei Läufen), ≤ 2 Zeilen, «Sitzung kümmert sich»',
              len(p_('fortura-LX3101-haengt-bereit')) == 1 and text_ok(p_('fortura-LX3101-haengt-bereit')[0]), gepusht)
        pruef('F1 «bereit» erst seit 20 Min. → noch KEIN Push (Schwelle 45 Min.)', not p_('fortura-LX3102-haengt-bereit'), gepusht)
        pruef('F1 Ursache steht im Text («Upload scheitert»)', 'Upload scheitert' in p_('fortura-LX3101-haengt-bereit')[0][2], p_('fortura-LX3101-haengt-bereit'))

        led = neu_ledger(); bestelle(led, '3103', status='xml-unterwegs', alt_min=100, t4='ORDERS_LX3103.xml · v1'); bestelle(led, '3104', status='xml-unterwegs', alt_min=20, t4='ORDERS_LX3104.xml · v1')
        stufe2(led, [], offen_fuer('3103', '3104'))
        pruef('F1 «xml-unterwegs» seit 100 Min. → Push «haengt-xml-unterwegs» mit «nichts doppelt bestellen»; seit 20 Min. noch keiner',
              len(p_('fortura-LX3103-haengt-xml-unterwegs')) == 1 and text_ok(p_('fortura-LX3103-haengt-xml-unterwegs')[0]) and 'doppelt' in p_('fortura-LX3103-haengt-xml-unterwegs')[0][2]
              and not p_('fortura-LX3104-haengt-xml-unterwegs'), gepusht)

        led = neu_ledger(); bestelle(led, '3105', art_='77777')
        z = stufe2(led, [], offen_fuer('3105', art_='77777'))
        stufe2(led, [], offen_fuer('3105', art_='77777'))
        pruef('F1 Ware bei Fortura nicht lagernd → «nicht-lagernd» + EIN Push sofort (einmal), Text nennt «nicht lagernd» und die Entscheidung',
              led['3105'][3] == 'nicht-lagernd' and len(p_('fortura-LX3105-nicht-lagernd')) == 1 and text_ok(p_('fortura-LX3105-nicht-lagernd')[0])
              and 'nicht lagernd' in p_('fortura-LX3105-nicht-lagernd')[0][2] and 'Erstattung' in p_('fortura-LX3105-nicht-lagernd')[0][2], (led.get('3105'), gepusht))

        led = neu_ledger(); bestelle(led, '3106')
        fx.anmelden = login_wirft(RuntimeError('FORTURA-ZUGANG WEG (/tmp/fortura_env.sh fehlt) — Wiederherstellung: dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md'))
        z = stufe2(led, [], offen_fuer('3106'))
        z2 = stufe2(led, [], offen_fuer('3106'))
        pruef('F1 Zugangsdatei weg, eine Bestellung offen → EIN Push «zugang-weg» (je Tag einmal), nennt die älteste offene Bestellung',
              len(p_(f'fortura-zugang-weg-{heute_}-LX3106')) == 1 and text_ok(p_(f'fortura-zugang-weg-{heute_}-LX3106')[0]) and '#3106' in p_(f'fortura-zugang-weg-{heute_}-LX3106')[0][2], gepusht)
        fx.anmelden = login_wirft(fx.LoginFehler("Fortura-Login: {'code': 400}", 'abgelehnt', 400))
        z = stufe2(led, [], offen_fuer('3106'))
        pruef('F1 Fortura lehnt das Passwort ab → EIN Push «zugang-abgelehnt», Zeile nennt den Weg zurück (nicht «Server nicht erreichbar»)',
              len(p_(f'fortura-zugang-abgelehnt-{heute_}-LX3106')) == 1 and any('lehnt den Zugang ab' in x and 'FORTURA-ZUGANG-WIEDERHERSTELLEN.md' in x for x in z) and not any('Server nicht erreichbar' in x for x in z), (gepusht, z))
        fx.anmelden = login_wirft(fx.LoginFehler("Fortura-Login: {'code': 407}", 'gesperrt', 407))
        z = stufe2(led, [], offen_fuer('3106'))
        pruef('F1 IP gesperrt (407) → EIN Push «zugang-gesperrt» mit «nicht erneut anmelden»', len(p_(f'fortura-zugang-gesperrt-{heute_}-LX3106')) == 1
              and 'nicht erneut' in p_(f'fortura-zugang-gesperrt-{heute_}-LX3106')[0][2], gepusht)
        led = neu_ledger(); bestelle(led, '3107', status='erfuellt', t4='ORDERS_LX3107.xml')
        fx.anmelden = login_wirft(RuntimeError('FORTURA-ZUGANG WEG (/tmp/fortura_env.sh fehlt)'))
        stufe2(led, [], {})
        pruef('F1 Zugang weg, aber NICHTS offen (nur eine erledigte Bestellung) → kein Push', not gepusht, gepusht)
        led = neu_ledger(); bestelle(led, '3108', alt_min=100)
        fx.anmelden = login_wirft(fx.CurlFehler(6, 'Could not resolve host'))
        z = stufe2(led, [], offen_fuer('3108'))
        pruef('F1 Server nicht erreichbar (curl 6) ist KEIN «Zugang»-Push, aber die «bereit»-Bestellung meldet sich nach 45 Min. («Fortura nicht erreichbar»)',
              not [x for x in gepusht if x[0].startswith('fortura-zugang')] and len(p_('fortura-LX3108-haengt-bereit')) == 1 and 'nicht erreichbar' in p_('fortura-LX3108-haengt-bereit')[0][2]
              and any('Server nicht erreichbar' in x for x in z), (gepusht, z))
        fx.anmelden = orig_anmelden

        for nr_, was_, kw_ in (('3109', 'ON_HOLD (vom Betreiber zurückgehalten)', {'gehalten': {'3109': 'ON_HOLD'}, 'offen': True}),
                               ('3110', 'storniert/geschlossen', {'gehalten': {'3110': 'storniert/geschlossen'}, 'offen': True}),
                               ('3111', 'nicht mehr bezahlt/offen (erstattet)', {'gehalten': {}, 'offen': False})):
            led = neu_ledger(); bestelle(led, nr_, alt_min=100)
            stufe2(led, [], offen_fuer(nr_) if kw_['offen'] else {}, kw_['gehalten'])
            pruef(f'F1 absichtlich gehalten ({was_}) → KEIN «hängt»-Push, auch nach 100 Min.', not gepusht and ledger()[nr_][3] == 'bereit', (gepusht, ledger().get(nr_)))

        def ueber_(t1_, jetzt_):
            l_ = {'3120': ['3120', t1_, '93583×1', 'xml-hochgeladen', 'ORDERS_LX3120.xml']}
            gepusht.clear(); schon_gepusht.clear()
            PUSH_WARTE.clear()
            meldungen_pruefen(l_, {}, {'art': 'ok'}, jetzt=jetzt_)
            push_senden()
            return p_('fortura-LX3120-kein-lieferschein')
        D_ = lambda *a: dt.datetime(*a, tzinfo=U)
        pruef('F1 kein Lieferschein, NORMAL: 23,9 Werktags-Std. (Mo→Di) → kein Push · 24,1 → Push', not ueber_('2026-11-02T08:00Z', D_(2026, 11, 3, 7, 54)) and len(ueber_('2026-11-02T08:00Z', D_(2026, 11, 3, 8, 6))) == 1)
        pruef('F1 … Freitag-Abend-Upload warnt nicht am Samstag (Werktage)', not ueber_('2026-11-06T16:00Z', D_(2026, 11, 7, 20, 0)))
        pruef('F1 kein Lieferschein, WEIHNACHT (ab 15.12.): 11,9 Werktags-Std. → kein Push · 12,1 → Push', not ueber_('2026-12-17T08:00Z', D_(2026, 12, 17, 19, 54)) and len(ueber_('2026-12-17T08:00Z', D_(2026, 12, 17, 20, 6))) == 1)
        pruef('F1 … Beginn 15.12. 00:00 Ortszeit: 14.12. 22:59 UTC noch 24-h-Regel (kein Push) · 23:01 UTC (= 00:01 Ortszeit) schon 12 h → Push',
              not ueber_('2026-12-14T10:00Z', D_(2026, 12, 14, 22, 59)) and len(ueber_('2026-12-14T10:00Z', D_(2026, 12, 14, 23, 1))) == 1)
        pruef('F1 … spätestens 23.12. 10:00 Ortszeit (= 09:00 UTC): vorher kein Push, danach auch für einen erst am Vorabend Hochgeladenen',
              not ueber_('2026-12-22T22:00Z', D_(2026, 12, 23, 8, 59)) and len(ueber_('2026-12-22T22:00Z', D_(2026, 12, 23, 9, 1))) == 1)
        pruef('F1 … ab 24.12. 00:00 Ortszeit wieder die normale Frist (Upload 28.12. 08:00, nach 12 h noch kein Push, nach 24 h Push)',
              not ueber_('2026-12-28T08:00Z', D_(2026, 12, 28, 20, 0)) and len(ueber_('2026-12-28T08:00Z', D_(2026, 12, 29, 8, 6))) == 1)
        push_ = ueber_('2026-11-02T08:00Z', D_(2026, 11, 3, 8, 6))
        pruef('F1 Text «kein Lieferschein»: ≤ 2 Zeilen, «Sitzung bereitet die Nachfrage vor, du sendest sie»', push_ and text_ok(push_[0]) and 'Nachfrage' in push_[0][2], push_)
        pruef('F1 Schwelle konfigurierbar (Umgebung FORTURA_LIEFERSCHEIN_H / _WEIHNACHT_H), kaputte Werte fallen auf den Standard zurück',
              fx.LIEFERSCHEIN_FRIST_H == 24 and fx.LIEFERSCHEIN_FRIST_WEIHNACHT_H == 12 and fx._zahl_aus_umgebung('FORTURA_NIE_GESETZT_XYZ', 7) == 7.0)
        os.environ['FORTURA_NIE_GESETZT_XYZ'] = 'abc'
        pruef('F1 … «abc» → Standard', fx._zahl_aus_umgebung('FORTURA_NIE_GESETZT_XYZ', 7) == 7.0)
        os.environ['FORTURA_NIE_GESETZT_XYZ'] = '-3'
        pruef('F1 … «-3» → Standard', fx._zahl_aus_umgebung('FORTURA_NIE_GESETZT_XYZ', 7) == 7.0)
        os.environ.pop('FORTURA_NIE_GESETZT_XYZ', None)
        led = neu_ledger(); led['3121'] = ['3121', iso_vor(60 * 30), '93583×1', 'xml-hochgeladen', 'ORDERS_LX3121.xml']; schreibe(led)
        fx.anmelden = login_wirft(fx.CurlFehler(7, 'Failed to connect'))
        stufe2(led, [], {})
        fx.anmelden = orig_anmelden
        pruef('F1 Fortura-Server nicht lesbar, Lieferschein seit 30 Std. überfällig → der Push kommt trotzdem (rechnet nur mit Ledger und Zeit) und sagt es',
              len(p_('fortura-LX3121-kein-lieferschein')) == 1 and 'nicht lesbar' in p_('fortura-LX3121-kein-lieferschein')[0][2], gepusht)

        # die ECHTE Schnittstelle betreiber_push.senden im ECHTEN Versand-Kindprozess (Prüfer-Nachbesserung Mangel 2): eine KOPIE von betreiber_push.py in einem Wegwerf-Ordner, in der nur
        # Thema, Ledger und der Netzaufruf ersetzt sind — nie der echte Kanal, nie das echte Push-Ledger (PUSH_ORT zeigt dorthin; der echte Ordner steht in diesem Test nirgends auf dem Pfad)
        bp_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'betreiber_push.py'), encoding='utf-8').read()
        bp_anker = ('def thema():\n', 'LEDGER = os.path.join(REPO, "dropship", "_betreiber_push.txt")\n', 'urllib.request.urlopen(req, timeout=20)')
        bp_form_ok = all(bp_src.count(a_) == 1 for a_ in bp_anker)
        pruef('F1 betreiber_push.py hat die Form, die dieser Test für seine Kopie braucht (drei Anker, je genau einmal)', bp_form_ok, [bp_src.count(a_) for a_ in bp_anker])
        bp_ort = os.path.join(td, 'bp_kopie')
        os.makedirs(bp_ort)
        bp_ledger, bp_anfragen, bp_modus = (os.path.join(td, x_) for x_ in ('bp_ledger.txt', 'bp_anfragen.jsonl', 'bp_modus.txt'))
        BP_STUB = '''

def _test_urlopen(req, timeout=0):
    import json as _j
    modus = open(@@MODUS@@).read().strip()
    open(@@ANFRAGEN@@, 'a').write(_j.dumps([req.full_url, req.data.decode('utf-8'), {k.lower(): v for k, v in req.headers.items()}]) + '\\n')
    if modus == 'haengt':
        time.sleep(60)
    if modus == 'fehler':
        raise OSError('Netz weg')

    class _A:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False
    return _A()
'''

        def bp_kopie(thema_wert='TESTTHEMA-nie-echt', modus='ok', absturz=False):
            for p_ in (bp_ledger, bp_anfragen):
                if os.path.exists(p_):
                    os.remove(p_)
            open(bp_modus, 'w').write(modus)
            q_ = (bp_src.replace(bp_anker[0], "def thema():\n    raise RuntimeError('boom im Push-Modul')\n" if absturz else f'def thema():\n    return {thema_wert!r}\n', 1).replace(bp_anker[1], f'LEDGER = {bp_ledger!r}\n', 1)
                  .replace(bp_anker[2], '_test_urlopen(req, timeout=20)', 1) + BP_STUB.replace('@@MODUS@@', repr(bp_modus)).replace('@@ANFRAGEN@@', repr(bp_anfragen)))
            open(os.path.join(bp_ort, 'betreiber_push.py'), 'w', encoding='utf-8').write(q_)

        def bp_anfragen_lesen():
            return [json.loads(z_) for z_ in open(bp_anfragen).read().splitlines()] if os.path.exists(bp_anfragen) else []
        PUSH_alt, PUSH_ORT_alt, PUSH_BEFEHL_alt = PUSH, PUSH_ORT, PUSH_BEFEHL
        PUSH, PUSH_ORT, PUSH_BEFEHL = None, bp_ort, None
        try:
            if bp_form_ok:
                bp_kopie()
                led = neu_ledger(); bestelle(led, '3130', art_='77777')
                stufe2(led, [], offen_fuer('3130', art_='77777'))
                stufe2(led, [], offen_fuer('3130', art_='77777'))
                anfragen = bp_anfragen_lesen()
                ledger_text = open(bp_ledger).read() if os.path.exists(bp_ledger) else ''
                pruef('F1 echter Versand-Kindprozess mit dem echten senden(): genau EINE Anfrage an ntfy (zweiter Lauf: Schlüssel schon im Ledger), Titel/Priorität gesetzt, Text unverändert',
                      len(anfragen) == 1 and anfragen[0][0] == 'https://ntfy.sh/TESTTHEMA-nie-echt' and 'nicht lagernd' in anfragen[0][1] and anfragen[0][2].get('priority') == 'high'
                      and 'nicht lagernd' in anfragen[0][2].get('title', ''), anfragen)
                pruef('F1 … der Schlüssel «fortura-LX3130-nicht-lagernd» steht im Push-Ledger der Kopie', ledger_text.startswith('fortura-LX3130-nicht-lagernd\t'), ledger_text)
                # Kanal AUS (Netz weg): senden() versucht es dreimal mit 3+6+9 s Pause — der Kindprozess wird nach der Frist hart beendet, der Schlüssel NICHT vermerkt
                bp_kopie(modus='fehler')
                t0_ = time.time()
                r_ = _push('fortura-LX3131-nicht-lagernd', 'T', 'x', frist=2)
                dauer_ = time.time() - t0_
                pruef('F1 Kanal ausgefallen (Netz weg): das echte senden() mit 3 Versuchen und Pausen wird nach der Frist (2 s) hart beendet → False, Schlüssel nicht im Ledger',
                      r_ is False and dauer_ < 6 and 'Zeitgrenze' in PUSH_STAND['grund'] and not os.path.exists(bp_ledger), (r_, dauer_, PUSH_STAND))
                bp_kopie(modus='haengt')
                t0_ = time.time()
                r_ = _push('fortura-LX3132-nicht-lagernd', 'T', 'x', frist=2)
                dauer_ = time.time() - t0_
                pruef('F1 Kanal hängt (Antwort kommt nie): nach der Frist (2 s) beendet, nicht nach 3 × 20 s Zeitgrenze + Pausen', r_ is False and dauer_ < 6 and len(bp_anfragen_lesen()) == 1, (r_, dauer_, bp_anfragen_lesen()))
                bp_kopie(absturz=True)
                r_ = _push('fortura-LX3134-nicht-lagernd', 'T', 'x', frist=10)
                pruef('F1 das Push-Modul stürzt ab (Traceback auf der Fehlerausgabe): False, der Grund nennt die Ausnahme — stderr wird mitgelesen', r_ is False and 'boom im Push-Modul' in PUSH_STAND['grund'], PUSH_STAND)
                bp_kopie(thema_wert='')
                r_ = _push('fortura-LX3133-nicht-lagernd', 'T', 'x', frist=10)
                pruef('F1 kein ntfy-Thema: sofort False, der Grund steht in PUSH_STAND (letzte Ausgabezeile von senden())', r_ is False and 'kein ntfy-Thema' in PUSH_STAND['grund'], PUSH_STAND)
        finally:
            PUSH, PUSH_ORT, PUSH_BEFEHL = PUSH_alt, PUSH_ORT_alt, PUSH_BEFEHL_alt

        # ---------- Lauf-Stempel (Futter des Totmann-Wächters) ----------
        if os.path.exists(STEMPEL):
            os.remove(STEMPEL)
        led = neu_ledger(); bestelle(led, '3140', status='xml-hochgeladen', t4='ORDERS_LX3140.xml')
        gql_vor_stempel = gql
        gql = lambda q, v=None: {'orders': {'pageInfo': {'hasNextPage': False}, 'nodes': []}} if 'financial_status:paid' in q else gql_vor_stempel(q, v)
        fx.anmelden = login_wirft(RuntimeError('FORTURA-ZUGANG WEG (/tmp/x fehlt)'))
        sys.argv = ['x']
        with contextlib.redirect_stdout(io.StringIO()):
            main()
        fx.anmelden = orig_anmelden
        st_ = json.load(open(STEMPEL))
        pruef('F1 Lauf-Stempel nach einem Lauf: gestartet + beendet + rc 0 + zugang «weg» + 1 offene Bestellung', all(k in st_ for k in ('gestartet', 'beendet', 'rc', 'zugang', 'offen'))
              and st_['rc'] == 0 and st_['zugang'] == 'weg' and st_['offen'] == 1 and oct(os.stat(STEMPEL).st_mode & 0o777) == '0o600', st_)
        vorher_beendet = st_['beendet']

        def _gql_kaputt(q, v=None):
            raise RuntimeError('Shopify nicht erreichbar')
        gql = _gql_kaputt
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                main()
        except RuntimeError:
            pass
        st2_ = json.load(open(STEMPEL))
        pruef('F1 ein Lauf, der abstürzt (Shopify weg): «gestartet» wird neu, «beendet» bleibt der alte Wert — das ist das Lebenszeichen, das dem Totmann fehlt',
              st2_['beendet'] == vorher_beendet and st2_['gestartet'] >= st_['gestartet'], (st_, st2_))
        gql = gql_vor_stempel

        # ---------- F5: Sendung OHNE Trackingnummer (Lieferschein in ECHTER Form) ----------
        POS1 = (('93583', 'Testartikel Kostüm Grösse M', '4000000000001', '1', '1'),)
        heute_ch = dt.datetime.now(U).strftime('%d.%m.%Y')            # 29.12.2026: Lieferschein von heute — ein alter wird ohne Versandmail eingetragen (eigene Fälle weiter unten)
        lief_bytes = fx.desadv_fixture(order_no='LX3201', positionen=POS1, lieferdatum=heute_ch)
        d_ = fx.lies_delvry(lief_bytes)
        pruef('F8 Parser liest den Lieferschein in echter Form (Wurzel Opacc.DESADV, UTF-8-BOM ohne Deklaration, ORDER_DATE, leere Trackingliste)',
              lief_bytes.startswith(b'\xef\xbb\xbf<Opacc.DESADV>') and d_ and d_[0]['order_no'] == 'LX3201' and d_[0]['tracking'] == [] and d_[0]['order_datum'] == '01.12.26'
              and d_[0]['datum'] == heute_ch and d_[0]['positionen'][0][:3] == ('93583', '1', '1'), d_)
        led = neu_ledger(); led['3201'] = ['3201', iso_vor(60 * 30), '93583×1', 'xml-hochgeladen', 'ORDERS_LX3201.xml']; schreibe(led)
        desadv['20261201-100000_FO_M10_DESADV_SND_V00001'] = lief_bytes
        shop['3201'] = [('fortura-93583', 1)]
        z = stufe2(led, [], {})
        pruef('F5 Lieferschein OHNE Trackingnummer → genau EINE Sendung (fulfillmentCreate) für die gelieferte Menge, OHNE trackingInfo, notifyCustomer wie im Pfad mit Nummer',
              len(gesendet_voll) == 1 and 'trackingInfo' not in gesendet_voll[0] and gesendet_voll[0]['notifyCustomer'] is NOTIFY
              and gesendet_voll[0]['lineItemsByFulfillmentOrder'][0]['fulfillmentOrderLineItems'] == [{'id': 'li-fortura-93583', 'quantity': 1}], gesendet_voll)
        pruef('F5 … Ledger «erfuellt», Zeile «ohne Trackingnummer» (ohne ⚠️)', led['3201'][3] == 'erfuellt' and any('#3201' in x and 'ohne Trackingnummer' in x and not x.startswith('⚠️') for x in z) and 'DPD ohne Trackingnummer' in led['3201'][4], (led['3201'], z))
        z = stufe2(led, [], {})
        stufe2(led, [], {})
        pruef('F5 Idempotenz: weitere Läufe legen KEINE zweite Sendung an', len(gesendet_voll) == 1, gesendet_voll)
        led = neu_ledger(); led['3202'] = ['3202', iso_vor(600), '93583×1', 'versandt', 'ORDERS_LX3202.xml']; schreibe(led)
        desadv['20261201-110000_FO_M10_DESADV_SND_V00002'] = fx.desadv_fixture(order_no='LX3202', positionen=POS1)
        shop['3202'] = []                                         # die Sendung besteht schon (ein früherer Lauf starb zwischen Shopify und Ledger / von Hand eingetragen)
        stufe2(led, [], {})
        pruef('F5 Sendung besteht schon (Zustand «versandt», keine offene Position) → «erfuellt» ohne ein zweites Anlegen', led['3202'][3] == 'erfuellt' and not gesendet_voll, (led['3202'], gesendet_voll))
        led = neu_ledger(); led['3203'] = ['3203', iso_vor(600), '93583×2', 'xml-hochgeladen', 'ORDERS_LX3203.xml']; schreibe(led)
        desadv.clear(); desadv['20261201-120000_FO_M10_DESADV_SND_V00003'] = fx.desadv_fixture(order_no='LX3203', positionen=(('93583', 'Testartikel', '4000000000001', '2', '1'),))
        shop['3203'] = [('fortura-93583', 2)]
        stufe2(led, [], {})
        pruef('F5 Teillieferung (1 von 2) ohne Nummer → Sendung für 1, Endstatus «teilgeliefert» (Dauerzeile bleibt)', led['3203'][3] == 'teilgeliefert' and len(gesendet_voll) == 1
              and gesendet_voll[0]['lineItemsByFulfillmentOrder'][0]['fulfillmentOrderLineItems'][0]['quantity'] == 1 and 'fehlt 93583 1/2' in led['3203'][4], (led['3203'], gesendet_voll))
        led = neu_ledger(); led['3204'] = ['3204', iso_vor(600), '93583×1', 'xml-hochgeladen', 'ORDERS_LX3204.xml']; schreibe(led)
        desadv['20261201-130000_FO_M10_DESADV_SND_V00004'] = fx.desadv_fixture(order_no='LX3204', positionen=(('93583', 'Testartikel', '4000000000001', '1', '0'),))
        shop['3204'] = [('fortura-93583', 1)]
        z = stufe2(led, [], {})
        pruef('F5 Lieferschein ohne gelieferte Menge (alles 0) → KEINE Sendung, Warnzeile «ohne gelieferte Menge»', not gesendet_voll and led['3204'][3] == 'versandt'
              and any('#3204' in x and 'ohne gelieferte Menge' in x for x in z), (led['3204'], z))
        led = neu_ledger(); led['3205'] = ['3205', iso_vor(600), '93583×1', 'xml-hochgeladen', 'ORDERS_LX3205.xml']; schreibe(led)
        desadv.clear(); desadv['20261201-140000_FO_M10_DESADV_SND_V00005'] = fx.desadv_fixture(order_no='LX3205', tracking=('0150912345678',), positionen=POS1, lieferdatum=heute_ch)
        shop['3205'] = [('fortura-93583', 1)]
        stufe2(led, [], {})
        pruef('F5 Gegenprobe: MIT Nummer bleibt alles wie heute (trackingInfo DPD + Nummer, notifyCustomer)', len(gesendet_voll) == 1 and gesendet_voll[0].get('trackingInfo') == {'company': 'DPD', 'numbers': ['0150912345678']}
              and gesendet_voll[0]['notifyCustomer'] is NOTIFY and 'DPD 0150912345678' in led['3205'][4], (gesendet_voll, led['3205']))
        led = neu_ledger(); led['3206'] = ['3206', iso_vor(600), '93583×1', 'xml-hochgeladen', 'ORDERS_LX3206.xml']; schreibe(led)
        desadv.clear(); desadv['20261201-150000_FO_M10_DESADV_SND_V00006'] = fx.desadv_fixture(order_no='LX3206', positionen=POS1, lieferdatum=heute_ch)
        shop['3206'] = [('fortura-93583', 1)]
        NOTIFY_alt, NOTIFY = NOTIFY, False
        try:
            stufe2(led, [], {})
        finally:
            NOTIFY = NOTIFY_alt
        pruef('F5 NOTIFY=0 schaltet die Versandmail auch ohne Nummer ab (notifyCustomer False)', len(gesendet_voll) == 1 and gesendet_voll[0]['notifyCustomer'] is False, gesendet_voll)
        desadv.clear()

        # ---------- 29.12.2026 (#1059): Mail-Bestellung («bestellt»), Packungseinheit 10, alter Lieferschein ----------
        feed_vorher_1059 = open(fx.FEED, encoding='cp1252').read()
        with open(fx.FEED, 'w', encoding='cp1252') as f:
            f.write('ArtNr|Internet_VE|Lagerbestand Fortura|\n93583|1|50|\n59774|10|50|\n')
        gql_vor_1059 = gql
        beendet_ = set()                                          # Nummern, die Shopify als voll erstattet führt

        def _gql_1059(q, v=None):
            if 'financial_status:paid' in q:
                return {'orders': {'pageInfo': {'hasNextPage': False}, 'nodes': []}}
            if 'displayFinancialStatus' in q:
                nr_ = v['q'].split('#')[1]
                return {'orders': {'nodes': [{'name': '#' + nr_, 'cancelledAt': None, 'displayFinancialStatus': 'REFUNDED' if nr_ in beendet_ else 'PAID', 'transactions': []}]}}
            return _gql(q, v)
        gql = _gql_1059

        def tag_vor(n_):
            return (dt.datetime.now(U) - dt.timedelta(days=n_)).strftime('%d.%m.%Y')

        def zehn(menge_, art_='59774'):
            return ((art_, 'Testartikel', '4000000000002', '10', str(menge_)),)

        def lauf_1059(nr_, menge_, datum_, pos_='59774×1', status_='bestellt', lief_=True, alt_min=60 * 24 * 21):
            """Ein ganzer main()-Lauf: im Ledger steht NUR diese eine Bestellung. Rückgabe: Ausgabe."""
            l_ = neu_ledger(); l_[nr_] = [nr_, iso_vor(alt_min), pos_, status_, 'Mail an den Lieferanten']; schreibe(l_)
            shop[nr_] = [('fortura-' + pos_.split('×')[0], int(pos_.split('×')[1]))]
            if lief_:
                desadv['20261210-074804_FO_M10_DESADV_SND_V0009.XML'] = fx.desadv_fixture(order_no='LX' + nr_, tracking=('06085100000001',), positionen=zehn(menge_), lieferdatum=datum_)
            sys.argv = ['x']; b_ = io.StringIO()
            with contextlib.redirect_stdout(b_):
                main()
            return b_.getvalue()
        try:
            a_ = lauf_1059('4001', 10, tag_vor(17))
            pruef('#1059 main(): die einzige offene Bestellung ist per MAIL bestellt («bestellt») → der Lieferschein wird gelesen, genau eine Sendung mit DPD-Nummer, Ledger «erfuellt»',
                  ledger()['4001'][3] == 'erfuellt' and len(gesendet_voll) == 1 and gesendet_voll[0]['trackingInfo'] == {'company': 'DPD', 'numbers': ['06085100000001']}
                  and 'DPD 06085100000001' in ledger()['4001'][4] and 'Lieferschein' in ledger()['4001'][4], (ledger().get('4001'), gesendet_voll, a_))
            pruef('#1059 zehn Stück auf dem Lieferschein = EINE Verkaufseinheit «· 10 Stück» (Packungseinheit 10): Menge 1, weder «zu viel» noch Warnzeile',
                  gesendet_voll and gesendet_voll[0]['lineItemsByFulfillmentOrder'][0]['fulfillmentOrderLineItems'] == [{'id': 'li-fortura-59774', 'quantity': 1}] and '⚠️' not in a_ and 'zu viel' not in a_, (gesendet_voll, a_))
            pruef('#1059 Lieferschein 17 Tage alt → Sendung OHNE Versandmail, die Zeile sagt es', gesendet_voll and gesendet_voll[0]['notifyCustomer'] is False and 'ohne Versandmail' in a_, (gesendet_voll, a_))
            lauf_1059('4002', 10, tag_vor(VERSANDMAIL_MAX_TAGE))
            pruef('#1059 Grenze: Lieferschein genau so alt wie erlaubt → Versandmail wie immer', len(gesendet_voll) == 1 and gesendet_voll[0]['notifyCustomer'] is NOTIFY, gesendet_voll)
            lauf_1059('4003', 10, tag_vor(VERSANDMAIL_MAX_TAGE + 1))
            pruef('#1059 Grenze: ein Tag älter → ohne Versandmail', len(gesendet_voll) == 1 and gesendet_voll[0]['notifyCustomer'] is False, gesendet_voll)
            lauf_1059('4004', 10, 'unlesbar')
            pruef('#1059 Datum unlesbar → Normalweg mit Versandmail', len(gesendet_voll) == 1 and gesendet_voll[0]['notifyCustomer'] is NOTIFY, gesendet_voll)
            lauf_1059('4005', 1, tag_vor(1))
            pruef('#1059 Fortura zählt Einheiten statt Stück (1 von 1) → ebenfalls voll geliefert', ledger()['4005'][3] == 'erfuellt' and len(gesendet_voll) == 1, (ledger().get('4005'), gesendet_voll))
            a_ = lauf_1059('4006', 5, tag_vor(1))
            pruef('#1059 Gegenprobe: 5 von 10 Stück → KEINE volle Einheit, keine Sendung, Warnzeile «Teillieferung 59774 5/10 Stück»', not gesendet_voll and '⚠️' in a_ and '59774 5/10 Stück' in a_, (gesendet_voll, a_))
            lauf_1059('4007', 20, tag_vor(1))
            pruef('#1059 Gegenprobe: 20 Stück statt 10 → «abweichend» (zu viel)', ledger()['4007'][3] == 'abweichend' and 'zu viel' in ledger()['4007'][4], ledger().get('4007'))
            lauf_1059('4008', 10, tag_vor(1), pos_='93583×1')
            pruef('#1059 Gegenprobe: fremde Artikelnummer auf dem Lieferschein bleibt «abweichend»', 'nicht bestellt' in ledger()['4008'][4] or ledger()['4008'][3] in ('abweichend', 'versandt'), ledger().get('4008'))
            os.rename(fx.FEED, fx.FEED + '.weg')
            lauf_1059('4009', 10, tag_vor(1))
            os.rename(fx.FEED + '.weg', fx.FEED)
            pruef('#1059 ohne Feed keine Packungseinheit → strenge Regel wie bisher («abweichend», 10/1 zu viel)', ledger()['4009'][3] == 'abweichend' and '10/1 zu viel' in ledger()['4009'][4], ledger().get('4009'))
            a_ = lauf_1059('4010', 0, '', lief_=False)
            pruef('#1059 per Mail bestellt, seit 21 Tagen kein Lieferschein → Warnzeile «Mail-Bestellung seit …» und EIN Push «kein-lieferschein»',
                  '⚠️ FORTURA: #4010 Mail-Bestellung seit' in a_ and 'noch kein Lieferschein' in a_ and len([x_ for x_ in gepusht if x_[0] == 'fortura-LX4010-kein-lieferschein']) == 1, (a_, gepusht))
            a_ = lauf_1059('4011', 0, '', lief_=False, alt_min=5)
            pruef('#1059 Gegenprobe: vor 5 Minuten per Mail bestellt → Zeile ohne ⚠️, kein Push', 'FORTURA: #4011 Mail-Bestellung seit' in a_ and '⚠️' not in a_ and not gepusht, (a_, gepusht))
            beendet_.add('4012')
            a_ = lauf_1059('4012', 0, '', lief_=False)
            pruef('#1059 per Mail bestellt, in Shopify voll erstattet → «storniert-xml» (Fortura liefert sonst trotzdem), Dauerzeile', ledger()['4012'][3] == 'storniert-xml', (ledger().get('4012'), a_))
        finally:
            gql = gql_vor_1059
            open(fx.FEED, 'w', encoding='cp1252').write(feed_vorher_1059)
        desadv.clear()

        # ---------- F8: Land LI, nicht darstellbare Zeichen, typografische Satzzeichen ----------
        led = neu_ledger(); bestelle(led, '3301', countryCodeV2='LI')
        z = stufe2(led, [], offen_fuer('3301'))
        pruef('F8 Land LI → KEIN Upload, Status bleibt «bereit», Zeile «Lieferung nach LI nicht über Fortura-Tagesversand zugesagt» (GEHALTEN)',
              anzahl_uploads('3301') == 0 and ledger()['3301'][3] == 'bereit' and any('#3301' in x and 'Lieferung nach LI nicht über Fortura-Tagesversand zugesagt' in x and 'GEHALTEN' in x for x in z), (ledger().get('3301'), z))
        pruef('F8 … sofort EIN Push «land-LI» (≤ 2 Zeilen, Sitzung klärt es mit Fortura)', len(p_('fortura-LX3301-land-LI')) == 1 and text_ok(p_('fortura-LX3301-land-LI')[0]), gepusht)
        led['3301'][1] = iso_vor(100); schreibe(led)
        stufe2(led, [], offen_fuer('3301'))
        pruef('F8 … auch nach 100 Min. kein zweiter Push («hängt» ist für LI absichtlich still, es gibt den eigenen Push)', len(gepusht) == 1 and not p_('fortura-LX3301-haengt-bereit'), gepusht)
        x_li, f_li = fx.bau_orders_xml('LX3302', {'firstName': 'A', 'lastName': 'B', 'address1': 'Weg 1', 'zip': '9490', 'city': 'Vaduz', 'countryCodeV2': 'LI'}, 'a@b.ch', [{'artnr': '93583', 'menge': 1}])
        pruef('F8 bau_orders_xml selbst lehnt LI ab (zweite Schicht): derselbe Wortlaut', any('Lieferung nach LI nicht über Fortura-Tagesversand zugesagt' in e for e in f_li), f_li)

        led = neu_ledger(); bestelle(led, '3303', alt_min=100, firstName='Anna \U0001F600')
        z = stufe2(led, [], offen_fuer('3303'))
        pruef('F8 Emoji im Vornamen → KEIN Upload (nicht still ersetzt), Zeile nennt Feld und Zeichen, Status «bereit»',
              anzahl_uploads('3303') == 0 and ledger()['3303'][3] == 'bereit' and any('#3303' in x and 'FIRSTNAME' in x and 'nicht darstellbar (Latin-1)' in x and 'U+1F600' in x for x in z), (ledger().get('3303'), z))
        pruef('F8 … und nach 45 Min. meldet der Push «hängt» mit der Ursache «Zeichen nicht darstellbar»', len(p_('fortura-LX3303-haengt-bereit')) == 1 and 'Zeichen nicht darstellbar' in p_('fortura-LX3303-haengt-bereit')[0][2], gepusht)
        led = neu_ledger(); bestelle(led, '3304', lastName='Łukasz')
        z = stufe2(led, [], offen_fuer('3304'))
        pruef('F8 «Ł» (nicht Latin-1) blockiert ebenfalls; «é ü ö ä è à ç ñ» gehen durch', anzahl_uploads('3304') == 0 and any('LASTNAME' in x and 'U+0141' in x for x in z), z)
        led = neu_ledger(); bestelle(led, '3305', lastName='Zoë Müller-Rodríguez', address1='Rue de l’Orée – 5 a', city='Genève')
        z = stufe2(led, [], offen_fuer('3305'))
        xml_3305 = next((x_ for n_, x_ in hoch if n_ == 'ORDERS_LX3305.xml'), '')
        pruef('F8 typografische Satzzeichen (’ – NBSP) werden zu «\' - Leerzeichen» normalisiert und MIT Hinweis gemeldet; Umlaute/Akzente bleiben',
              anzahl_uploads('3305') == 1 and "Rue de l'Orée - 5 a" in xml_3305 and 'Zoë Müller-Rodríguez' in xml_3305 and 'Genève' in xml_3305
              and any('#3305' in x and 'Satzzeichen normalisiert' in x for x in z), (xml_3305[:400], z))

        # ---------- F6: Hostname-Schutz ----------
        pruef('F6 ist_hetzner_server: «ubuntu-4gb-nbg1-1» ja · Cloud-Namen und Ähnliches nein', ist_hetzner_server('ubuntu-4gb-nbg1-1') and ist_hetzner_server('ubuntu-4gb-') and not ist_hetzner_server('vm')
              and not ist_hetzner_server('xubuntu-4gb-x') and not ist_hetzner_server('ubuntu-8gb-nbg1-1') and not ist_hetzner_server(''))
        quelle_cj = open(os.path.join(HIER, 'cj_order_engine.py'), encoding='utf-8').read() if os.path.exists(os.path.join(HIER, 'cj_order_engine.py')) else ''
        pruef('F6 gleiche Erkennung wie cj_order_engine.ist_server (Präfix «ubuntu-4gb-» in dessen Quelle)', not quelle_cj or 'startswith("ubuntu-4gb-")' in quelle_cj)
        import subprocess
        site_srv, site_cloud = os.path.join(td, 'site_srv'), os.path.join(td, 'site_cloud'); os.makedirs(site_srv); os.makedirs(site_cloud)
        kopf_ = "import socket, sys, types\nm = types.ModuleType('betreiber_push')\nm.senden = lambda *a, **k: False\nm.CJ_BESTELLUNGEN = ''\nsys.modules['betreiber_push'] = m\n"     # nie der echte Push-Kanal
        open(os.path.join(site_srv, 'sitecustomize.py'), 'w').write(kopf_ + "socket.gethostname = lambda: 'ubuntu-4gb-nbg1-1'\n")
        open(os.path.join(site_cloud, 'sitecustomize.py'), 'w').write(kopf_ + "socket.gethostname = lambda: 'vm'\n")
        sperre_pfad = os.path.join(td, 'f6.lock'); stempel_pfad = os.path.join(td, 'f6_stempel.json')

        def start_(argv_, server_, extra_=None):
            env_ = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': td, 'FORTURA_SPERRE': sperre_pfad, 'FORTURA_STEMPEL': stempel_pfad, 'SHOPIFY_ADMIN_TOKEN': 'x',
                    'HTTPS_PROXY': 'http://127.0.0.1:9', 'HTTP_PROXY': 'http://127.0.0.1:9', 'NO_PROXY': '', 'FORTURA_PUSH_ORT': PUSH_ORT}   # PUSH_ORT: der leere Ordner — der Kindprozess fände betreiber_push nie
            env_['PYTHONPATH'] = site_srv if server_ else site_cloud          # der Hostname wird in jedem Fall gespielt: der Test hängt nicht davon ab, auf welchem Rechner er läuft
            env_.update(extra_ or {})
            return subprocess.run([sys.executable, '-B', os.path.abspath(__file__)] + argv_, env=env_, capture_output=True, text=True, timeout=60)
        r_ = start_([], True)
        pruef('F6 Hetzner-Hostname (gespielt): Exit 0, klare Zeile, KEIN Lauf (weder Sperre noch Stempel noch Ledger angefasst)',
              r_.returncode == 0 and 'Hetzner-Server' in r_.stdout and 'FORTURA_AUCH_SERVER=1' in r_.stdout and not os.path.exists(sperre_pfad) and not os.path.exists(stempel_pfad), (r_.returncode, r_.stdout, r_.stderr[-200:]))
        r_ = start_(['--bestellt', '9999'], True)
        pruef('F6 … auch die Handbefehle (--bestellt) ruhen dort: Exit 0, Zeile, nichts geschrieben', r_.returncode == 0 and 'Hetzner-Server' in r_.stdout and '#9999' not in r_.stdout, (r_.returncode, r_.stdout))
        r_ = start_(['--bestellt', '9999'], True, {'FORTURA_AUCH_SERVER': '1'})
        pruef('F6 FORTURA_AUCH_SERVER=1 hebt es bewusst auf (der Befehl läuft: «#9999 nicht im Fortura-Ledger»)', 'Hetzner-Server' not in r_.stdout and '#9999 nicht im Fortura-Ledger' in r_.stdout, (r_.returncode, r_.stdout, r_.stderr[-200:]))
        r_ = start_(['--bestellt', '9999'], False)
        pruef('F6 Cloud (echter Hostname): kein Schutz, der Befehl läuft', 'Hetzner-Server' not in r_.stdout and '#9999 nicht im Fortura-Ledger' in r_.stdout, (r_.returncode, r_.stdout, r_.stderr[-200:]))
        for wert_, soll_ in (('/wegwerf/ort', '/wegwerf/ort'), (None, 'None')):
            env_pu = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': td}
            if wert_:
                env_pu['FORTURA_PUSH_ORT'] = wert_
            r_ = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import fortura_bestell_engine as E; print(E.PUSH_ORT)', os.path.dirname(os.path.abspath(__file__))],
                                env=env_pu, capture_output=True, text=True, timeout=60)
            pruef(f'FORTURA_PUSH_ORT ({wert_}) wird aus der Umgebung gelesen: der Versand-Prozess findet betreiber_push nur dort (Test-Haken für Unterprozesse)', r_.stdout.strip() == soll_, (r_.stdout, r_.stderr[-200:]))

        # ================= 08.12.2026 NACHBESSERUNG RUNDE 1 (Prüfer-Mängel 1–7, FORTURA-PRUEFUNG-0812.md): jeder Fall ist am Stand VOR der Nachbesserung rot (Mutationsprobe M90 ff.) =================
        def lebt_(pid_):
            try:
                zustand_ = open(f'/proc/{int(pid_)}/stat').read().rsplit(')', 1)[1].split()[0]
            except (OSError, ValueError, IndexError):
                return False
            return zustand_ != 'Z'                          # 'Z' = beendet, nur noch nicht abgeholt
        orig_herunterladen = fx.herunterladen
        gql_n_start = gql
        _push_ok_attrappe = PUSH
        guard_befehl = PUSH_BEFEHL                              # der Schutz-Befehl aus dem Testanfang (Marker, wenn je ein Versand an der Attrappe vorbeikäme)

        # ---------- Mangel 1: «nicht lagernd» geht auch zu, wenn der Push-Kanal im Übergangslauf ausgefallen war ----------
        led = neu_ledger()
        gql = _gql_bestellung(_bestellung('3401', 'Weg 1', sku='fortura-77777'))
        PUSH = lambda *a_, **k_: False                       # Kanal AUS im Übergangslauf
        sys.argv = ['x']; buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main()
        PUSH = _push_ok_attrappe
        pruef('N1 Übergang auf «nicht-lagernd» bei ausgefallenem Push-Kanal: Status steht, noch keine Zustellung, eine Zeile sagt es',
              ledger()['3401'][3] == 'nicht-lagernd' and not p_('fortura-LX3401-nicht-lagernd') and 'nicht zugestellt' in buf.getvalue(), (ledger().get('3401'), gepusht, buf.getvalue()[-300:]))
        for runde_ in (2, 3, 4):
            sys.argv = ['x']; buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main()
        pruef('N1 … die Läufe danach (Kanal wieder da) stellen sie zu: GENAU EINE Zustellung über drei Läufe, Text mit der Entscheidung',
              len(p_('fortura-LX3401-nicht-lagernd')) == 1 and 'Erstattung' in p_('fortura-LX3401-nicht-lagernd')[0][2] and text_ok(p_('fortura-LX3401-nicht-lagernd')[0]), gepusht)
        pruef('N1 … die Dauerzeile steht unverändert weiter', '#3401' in buf.getvalue() and 'NICHT bestellt' in buf.getvalue(), buf.getvalue())
        sys.argv = ['x', '--geklaert', '3401']
        with contextlib.redirect_stdout(io.StringIO()):
            main()
        gepusht.clear(); schon_gepusht.clear(); PUSH_WARTE.clear()
        sys.argv = ['x']
        with contextlib.redirect_stdout(io.StringIO()):
            main()
        pruef('N1 … nach --geklaert (Entscheidung gefallen) wird nichts mehr gemeldet', not p_('fortura-LX3401-nicht-lagernd') and ledger()['3401'][3] == 'geklaert', (gepusht, ledger().get('3401')))
        gql = gql_n_start

        # ---------- Mangel 2: Reihenfolge — die Meldungen kommen NACH der Bestellschleife und den Lieferscheinen, nie mittendrin ----------
        led = neu_ledger(); bestelle(led, '3501', countryCodeV2='LI'); bestelle(led, '3502', art_='77777'); bestelle(led, '3503')
        led['3504'] = ['3504', iso_vor(600), '93583×1', 'xml-hochgeladen', 'ORDERS_LX3504.xml']; schreibe(led)
        desadv['D3504.xml'] = lief('3504', [('93583', '1', '1', '')]); shop['3504'] = [('fortura-93583', 1)]
        ereignisse = []
        PUSH = lambda s_, t_, x_, **k_: ereignisse.append(('push', s_)) or True
        fx.hochladen = lambda sid, o, nm, x: ereignisse.append(('upload', nm)) or orig_hochladen(sid, o, nm, x)
        fx.herunterladen = lambda sid, pfad: ereignisse.append(('lieferschein', pfad)) or orig_herunterladen(sid, pfad)
        stufe2(led, [], {**offen_fuer('3501', '3503'), **offen_fuer('3502', art_='77777')})
        fx.hochladen, fx.herunterladen = orig_hochladen, orig_herunterladen
        PUSH = _push_ok_attrappe
        i_push = [i_ for i_, e_ in enumerate(ereignisse) if e_[0] == 'push']
        i_arbeit = [i_ for i_, e_ in enumerate(ereignisse) if e_[0] != 'push']
        pruef('N2 die Arbeit war da (Upload 3503, Lieferschein 3504) und beide Meldungen (LI 3501, nicht lagernd 3502) wurden gesendet', ('upload', 'ORDERS_LX3503.xml') in ereignisse
              and any(e_[0] == 'lieferschein' for e_ in ereignisse) and ('push', 'fortura-LX3501-land-LI') in ereignisse and ('push', 'fortura-LX3502-nicht-lagernd') in ereignisse, ereignisse)
        pruef('N2 … alle Meldungen kommen NACH Bestellschleife (LI-Bestellung 3501 steht VOR 3503) und Lieferscheinen — keine mitten im Lauf', i_push and i_arbeit and max(i_arbeit) < min(i_push), ereignisse)

        # ---------- Mangel 2: ausgefallener Kanal — alle Meldungen eines Laufs zusammen höchstens ZEIT_PUSH, nach dem ersten Fehlschlag kein weiterer Versuch ----------
        marker_bh = os.path.join(td, 'push_versuche.txt')
        schlaf_ = "import os, sys, time\nopen(sys.argv[1], 'a').write(str(os.getpid()) + '\\n')\ntime.sleep(8)\n"
        PUSH, PUSH_BEFEHL = None, [sys.executable, '-c', schlaf_, marker_bh]
        zeit_push_alt = fx.ZEIT_PUSH
        fx.ZEIT_PUSH = 2                                    # im Test 2 s statt 20 s (die Konstante selbst pinnt der Verdrahtungstest)
        PUSH_WARTE.clear()
        for i_ in range(5):
            _push_vormerken(f'fortura-bh-{i_}', 'T', 'x')
        _push_vormerken('fortura-bh-0', 'T', 'x')            # gleicher Schlüssel im selben Lauf: nur einmal vorgemerkt
        pruef('N2 je Schlüssel höchstens einmal vorgemerkt (6 Aufrufe, 5 Schlüssel → 5 Einträge)', len(PUSH_WARTE) == 5, len(PUSH_WARTE))
        buf = io.StringIO(); t0_ = time.time()
        with contextlib.redirect_stdout(buf):
            n_zu = push_senden()
        dauer_ = time.time() - t0_
        pids_ = open(marker_bh).read().split() if os.path.exists(marker_bh) else []
        pruef('N2 Kanal hängt: fünf vorgemerkte Meldungen kosten höchstens ZEIT_PUSH (2 s im Test), nicht 5 × 8 s', n_zu == 0 and 1.5 < dauer_ < 5, (n_zu, dauer_))
        pruef('N2 … genau EIN Versuch (nach dem ersten Fehlschlag wird der Rest des Laufs übersprungen), und der Kindprozess ist beendet (nicht verwaist)', len(pids_) == 1 and not lebt_(pids_[0]), (pids_, [lebt_(x_) for x_ in pids_]))
        pruef('N2 … eine Zeile nennt Zahl und Grund («5 von 5 nicht zugestellt», Zeitgrenze) und die Vormerkliste ist leer', '5 von 5 nicht zugestellt' in buf.getvalue() and 'Zeitgrenze' in buf.getvalue() and not PUSH_WARTE, (buf.getvalue(), PUSH_WARTE))
        fx.ZEIT_PUSH = zeit_push_alt

        # der erste Fehlschlag überspringt den Rest — aber nichts geht verloren: der nächste Lauf versucht alle erneut
        versuche_ = []
        PUSH, PUSH_BEFEHL = (lambda s_, t_, x_, **k_: versuche_.append(s_) or False), guard_befehl
        for i_ in range(4):
            _push_vormerken(f'fortura-sw-{i_}', 'T', 'x')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            n_zu = push_senden()
        pruef('N2 erster Fehlschlag → die übrigen drei Meldungen werden in diesem Lauf nicht mehr versucht, eine Zeile sagt «4 von 4 nicht zugestellt»',
              versuche_ == ['fortura-sw-0'] and n_zu == 0 and '4 von 4 nicht zugestellt' in buf.getvalue(), (versuche_, n_zu, buf.getvalue()))
        PUSH = _push_ok_attrappe; gepusht.clear(); schon_gepusht.clear()
        for i_ in range(4):
            _push_vormerken(f'fortura-sw-{i_}', 'T', 'x')
        with contextlib.redirect_stdout(io.StringIO()):
            n_zu = push_senden()
        pruef('N2 … der nächste Lauf stellt dieselben vier zu (nichts ging verloren)', n_zu == 4 and [x_[0] for x_ in gepusht] == [f'fortura-sw-{i_}' for i_ in range(4)], (n_zu, gepusht))
        # die Restzeit des Laufs (ZEIT_ENGINE − Reserve) begrenzt das Senden zusätzlich: der Lauf beendet sich selbst, der Aufrufer-Timeout erschlägt ihn nie beim Senden
        gepusht.clear(); schon_gepusht.clear()
        _push_vormerken('fortura-bis-1', 'T', 'x')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            n_zu = push_senden(bis=time.monotonic() + 0.5)
        pruef('N2 weniger als 1 s Restzeit des Laufs → KEIN Versuch, Grund «Zeitbudget des Laufs verbraucht»', n_zu == 0 and not gepusht and 'Zeitbudget' in buf.getvalue(), (n_zu, gepusht, buf.getvalue()))
        _push_vormerken('fortura-bis-1', 'T', 'x')
        with contextlib.redirect_stdout(io.StringIO()):
            n_zu = push_senden(bis=time.monotonic() + 60)
        pruef('N2 … genug Restzeit → zugestellt', n_zu == 1 and len(gepusht) == 1, (n_zu, gepusht))
        # EIN gemeinsames Budget für alle Meldungen eines Laufs (nicht je Meldung): langsame, aber erfolgreiche Zustellungen erschöpfen ZEIT_PUSH gemeinsam
        fx.ZEIT_PUSH = 3

        def _langsam(s_, t_, x_, **k_):
            time.sleep(1.4)
            return _push_attrappe(s_, t_, x_)
        PUSH = _langsam; gepusht.clear(); schon_gepusht.clear()
        for i_ in range(4):
            _push_vormerken(f'fortura-lg-{i_}', 'T', 'x')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            n_zu = push_senden()
        fx.ZEIT_PUSH = zeit_push_alt
        PUSH = _push_ok_attrappe
        pruef('N2 gemeinsames Budget: bei ZEIT_PUSH 3 s und 1,4 s je Zustellung kommen nur 2 von 4 durch (die Restzeit reicht danach nicht mehr), die Zeile nennt «2 von 4 nicht zugestellt» und das Zeitbudget',
              n_zu == 2 and len(gepusht) == 2 and '2 von 4 nicht zugestellt' in buf.getvalue() and 'Zeitbudget' in buf.getvalue(), (n_zu, gepusht, buf.getvalue()))

        # main(): Ledger, Ausgabe und Lauf-Stempel stehen VOR dem ersten Push-Versuch; die Restzeit (ZEIT_ENGINE − 10 s) deckelt das Senden
        class _Aus(io.StringIO):
            geflusht = 0

            def flush(self):
                self.geflusht = len(self.getvalue())
                super().flush()

        def drei_haengende():
            l_ = neu_ledger()
            for nr_ in ('3601', '3602', '3603'):
                l_[nr_] = [nr_, iso_vor(100), '93583×1', 'bereit', '']; paket_adr(nr_)
            schreibe(l_)
            return l_
        gql = lambda q, v=None: ({'orders': {'pageInfo': {'hasNextPage': False}, 'nodes': [_bestellung(n_, 'Weg 1')['orders']['nodes'][0] for n_ in ('3601', '3602', '3603')]}}
                                 if 'financial_status:paid' in q else gql_ende(q, v))
        fx.anmelden = login_wirft(fx.CurlFehler(7, 'Failed to connect'))      # Fortura nicht erreichbar: drei «bereit»-Bestellungen > 45 Min. = drei «hängt»-Meldungen
        led = drei_haengende()
        stand_ = {}
        aus_ = _Aus()

        def _push_beobachtet(s_, t_, x_, **k_):
            if 'erster' not in stand_:
                try:
                    st_ = json.load(open(STEMPEL))
                except (OSError, ValueError):
                    st_ = {}
                stand_['erster'] = {'beendet': st_.get('beendet'), 'gestartet': st_.get('gestartet'), 'rc': st_.get('rc'), 'ausgabe': aus_.getvalue(), 'geflusht': aus_.geflusht,
                                    'ledger': (ledger().get('3601') or [None] * 5)[3]}
            return _push_attrappe(s_, t_, x_)
        PUSH = _push_beobachtet
        vor_lauf = _jetzt_s()
        sys.argv = ['x']
        with contextlib.redirect_stdout(aus_):
            main()
        e_ = stand_.get('erster') or {}
        pruef('N2 main(): beim ERSTEN Push-Versuch steht der Lauf-Stempel «beendet» (rc 0, DIESER Lauf) schon auf der Platte', bool(e_) and (e_.get('beendet') or '') >= vor_lauf and e_.get('rc') == 0 and (e_.get('gestartet') or '') >= vor_lauf, e_)
        pruef('N2 … und die Ausgabe ist da UND geflusht (ein Kill beim Senden nimmt die Bestellzeilen nicht mit), das Ledger steht', e_.get('geflusht') == len(e_.get('ausgabe') or '') > 0 and '#3601' in (e_.get('ausgabe') or '') and e_.get('ledger') == 'bereit', e_)
        pruef('N2 … und die drei «hängt»-Meldungen kamen danach', len([x_ for x_ in gepusht if x_[0].endswith('-haengt-bereit')]) == 3, gepusht)
        # dasselbe mit hängendem Kanal: der Lauf dauert höchstens ZEIT_PUSH länger, der Stempel stand beim Versuch schon da
        marker_m = os.path.join(td, 'push_main.txt')
        snap_ = ("import os, sys, time\ns = open(sys.argv[2]).read() if os.path.exists(sys.argv[2]) else 'KEIN-STEMPEL'\n"
                 "open(sys.argv[1], 'a').write(s.replace(chr(10), ' ') + chr(10))\ntime.sleep(8)\n")
        PUSH, PUSH_BEFEHL = None, [sys.executable, '-c', snap_, marker_m, STEMPEL]
        fx.ZEIT_PUSH = 2
        led = drei_haengende(); aus_ = _Aus()
        t0_ = time.time(); vor_lauf = _jetzt_s()
        with contextlib.redirect_stdout(aus_):
            rc_ = main()
        dauer_ = time.time() - t0_
        zeilen_m = open(marker_m).read().splitlines() if os.path.exists(marker_m) else []
        pruef('N2 main() bei hängendem Kanal: Rückgabe 0, Dauer < ZEIT_PUSH + 3 s (nicht 3 × 78 s), nur EIN Versuch', rc_ == 0 and dauer_ < 5 and len(zeilen_m) == 1, (rc_, dauer_, zeilen_m))
        pruef('N2 … der Stempel stand beim Versuch schon da (beendet, rc 0) und die letzte Ausgabezeile nennt den Ausfall',
              len(zeilen_m) == 1 and '"rc": 0' in zeilen_m[0] and '"beendet": "' in zeilen_m[0] and 'nicht zugestellt' in aus_.getvalue().splitlines()[-1], (zeilen_m, aus_.getvalue()[-200:]))
        # ZEIT_ENGINE − Reserve deckelt: bei ZEIT_ENGINE = 10 bleibt gar keine Zeit zum Senden — kein Versuch, Grund «Zeitbudget»
        PUSH, PUSH_BEFEHL = _push_beobachtet, guard_befehl
        stand_.clear(); gepusht.clear(); schon_gepusht.clear()
        zeit_engine_alt = fx.ZEIT_ENGINE
        fx.ZEIT_ENGINE = 10
        led = drei_haengende(); aus_ = _Aus()
        with contextlib.redirect_stdout(aus_):
            main()
        fx.ZEIT_ENGINE = zeit_engine_alt
        pruef('N2 main() übergibt dem Senden die Restzeit des Laufs (ZEIT_ENGINE − Reserve): bei ZEIT_ENGINE 10 s kein einziger Versuch, die Zeile nennt das Zeitbudget',
              not stand_ and not gepusht and 'Zeitbudget' in aus_.getvalue(), (stand_, gepusht, aus_.getvalue()[-200:]))
        fx.ZEIT_PUSH = zeit_push_alt
        fx.anmelden = orig_anmelden
        PUSH, PUSH_BEFEHL = _push_ok_attrappe, guard_befehl
        gql = gql_n_start

        # ---------- Mangel 3: drei Schutzstellen der Meldungen, die kein Test belegt hatte ----------
        for nr_, was_, gh_, off_ in (('3801', 'storniert/geschlossen', {'3801': 'storniert/geschlossen'}, True), ('3802', 'ON_HOLD', {'3802': 'ON_HOLD'}, True),
                                     ('3803', 'in Shopify nicht mehr bezahlt/offen', {}, False)):
            led = neu_ledger(); bestelle(led, nr_, alt_min=100)
            fx.anmelden = login_wirft(fx.CurlFehler(7, 'Failed to connect'))
            stufe2(led, [], offen_fuer(nr_) if off_ else {}, gh_)
            fx.anmelden = orig_anmelden
            pruef(f'N3a absichtlich gehalten ({was_}) UND Login scheitert, «bereit» seit 100 Min. → KEIN «hängt»-Push (die Gründe stehen schon vor dem Login fest)', not p_(f'fortura-LX{nr_}-haengt-bereit'), gepusht)
        led = neu_ledger(); bestelle(led, '3804', alt_min=100)
        fx.anmelden = login_wirft(fx.CurlFehler(7, 'Failed to connect'))
        stufe2(led, [], offen_fuer('3804'), {})
        fx.anmelden = orig_anmelden
        pruef('N3a Gegenprobe: dieselbe Lage ohne Halt meldet «hängt»', len(p_('fortura-LX3804-haengt-bereit')) == 1, gepusht)

        led = neu_ledger(); led['3810'] = ['3810', '2026-12-08T10:15', '93583×1', 'bereit', '']; schreibe(led); paket_adr('3810')       # Ledger-Zeit OHNE Zeitzone: die Rechnung in meldungen_pruefen wirft TypeError
        gql = _gql_bestellung(_bestellung('3810', 'Weg 1'))
        fx.anmelden = login_wirft(fx.CurlFehler(7, 'Failed to connect'))                                                                  # damit der Lauf die Zeit nicht selbst auf eine gültige umschreibt
        sys.argv = ['x']; buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                rc_ = main()
        except Exception as e_:
            rc_ = f'Ausnahme {e_.__class__.__name__}'
        fx.anmelden = orig_anmelden
        st_ = json.load(open(STEMPEL))
        pruef('N3b meldungen_pruefen wirft (Ledger-Zeit ohne Zeitzone) → der Lauf endet trotzdem mit rc 0, Stempel «beendet», eine Zeile «Handy-Meldungen gescheitert»',
              rc_ == 0 and st_.get('rc') == 0 and st_.get('beendet') and 'Handy-Meldungen gescheitert' in buf.getvalue(), (rc_, st_, buf.getvalue()[-300:]))
        gql = gql_n_start

        led = neu_ledger()
        for nr_, st3_ in (('3820', 'erfuellt'), ('3821', 'versandt'), ('3822', 'abweichend'), ('3823', 'geklaert')):
            led[nr_] = [nr_, iso_vor(60 * 24 * 10), '93583×1', st3_, 'x']
        meldungen_pruefen(led, {}, {'art': 'ok'}); push_senden()
        pruef('N3c alte erledigte Bestellungen (erfuellt/versandt/abweichend/geklaert, 10 Tage) melden NIE «kein Lieferschein»', not [x_ for x_ in gepusht if 'kein-lieferschein' in x_[0]], gepusht)
        led['3824'] = ['3824', iso_vor(60 * 24 * 10), '93583×1', 'xml-hochgeladen', 'ORDERS_LX3824.xml']
        meldungen_pruefen(led, {}, {'art': 'ok'}); push_senden()
        pruef('N3c Gegenprobe: eine offene «xml-hochgeladen» daneben meldet, die erledigten schweigen weiter', [x_[0] for x_ in gepusht if 'kein-lieferschein' in x_[0]] == ['fortura-LX3824-kein-lieferschein'], gepusht)

        # ---------- Mangel 6: Mindestalter der automatischen Upload-Wiederholung (Grenze 9,5 / 10,5 Min.; die Ledger-Uhr selbst ist minutengenau, der Test schreibt Sekunden) ----------
        fx.ordner_geaendert = alter_ordner
        for sek_, soll_ in ((9 * 60 + 30, False), (10 * 60 + 30, True)):
            nr_ = f'39{sek_ // 60:02d}'
            led = neu_ledger()
            led[nr_] = [nr_, (dt.datetime.now(U) - dt.timedelta(seconds=sek_)).strftime('%Y-%m-%dT%H:%M:%SZ'), '93583×1', 'xml-unterwegs', f'ORDERS_LX{nr_}.xml · v1']
            paket_adr(nr_); schreibe(led)
            z = stufe2(led, [], offen_fuer(nr_))
            pruef(f'N6 unklarer Versuch vor {sek_ / 60:.1f} Min., Datei fehlt, Ordner unverändert → {"genau EIN zweiter Versuch" if soll_ else "noch KEINE Wiederholung"}',
                  (anzahl_uploads(nr_) == 1 and ledger()[nr_][3] == 'xml-hochgeladen') if soll_ else (anzahl_uploads(nr_) == 0 and ledger()[nr_][3] == 'xml-unterwegs' and ledger()[nr_][4] == f'ORDERS_LX{nr_}.xml · v1'),
                  (ledger().get(nr_), hoch))
            if not soll_:
                pruef('N6 … die Zeile sagt «wiederholt frühestens 10 Min. nach dem Versuch, höchstens einmal» und warnt weiter «NICHT im Portal bestellen»',
                      any(f'#{nr_}' in x_ and 'frühestens 10 Min.' in x_ and 'NICHT im Portal bestellen' in x_ for x_ in z), z)
                pruef('N6 … und kein Push «hängt» für einen 9-Minuten-Versuch', not p_(f'fortura-LX{nr_}-haengt-xml-unterwegs'), gepusht)
        fx.ordner_geaendert = lambda sid, o: None

        # ---------- Mangel 5: Login-Urteil — mit denselben abgelehnten Zugangsdaten meldet sich die Engine nicht in jedem Lauf neu an ----------
        zugang_alt, curl_alt, marke_alt = fx._zugang, fx._curl, _fz_t.LOGIN_MARKE
        _fz_t.LOGIN_MARKE = os.path.join(td, 'login_urteil.json')
        pw_ = {'wert': 'test-passwort-eins'}
        fx._zugang = lambda: ('544341', pw_['wert'])
        login_n = []
        login_antwort = {'json': json.dumps({'success': False, 'error': {'code': 400}})}

        def _curl_login(args, timeout=0, roh=False, eingabe=None):
            login_n.append(1)
            return login_antwort['json']
        fx._curl = _curl_login
        fx.anmelden = alt[6]                                 # die ECHTE anmelden() (gegen die Attrappe _curl_login)
        try:
            led = neu_ledger(); bestelle(led, '3901', alt_min=100)
            z1 = stufe2(led, [], offen_fuer('3901'))
            z2 = stufe2(led, [], offen_fuer('3901'))
            z3 = stufe2(led, [], offen_fuer('3901'))
            pruef('N5 abgelehntes Passwort: drei Läufe (= drei Aufseher-Läufe), EIN Login-Versuch bei Fortura', len(login_n) == 1, len(login_n))
            pruef('N5 … die erste Zeile sagt «neuer Versuch erst mit geänderten Zugangsdaten oder in 6 h», die folgenden «kein neuer Versuch mit denselben Zugangsdaten vor …» (ohne Passwort)',
                  any('lehnt den Zugang ab' in x_ and 'erst mit geänderten Zugangsdaten oder in 6 h' in x_ for x_ in z1) and all(any('lehnt den Zugang ab' in x_ and 'kein neuer Versuch mit denselben Zugangsdaten vor' in x_ for x_ in zz_) for zz_ in (z2, z3))
                  and not any(pw_['wert'] in x_ for x_ in z1 + z2 + z3), (z1, z2, z3))
            pruef('N5 … die Meldungen bleiben (Push «zugang-abgelehnt» genau einmal, Stempel-Art «abgelehnt»)', len(p_(f'fortura-zugang-abgelehnt-{heute_}-LX3901')) == 1 and LETZTER_LAUF.get('zugang') == 'abgelehnt', (gepusht, LETZTER_LAUF))
            pw_['wert'] = 'test-passwort-zwei'
            stufe2(led, [], offen_fuer('3901'))
            pruef('N5 geänderte Zugangsdaten → sofort wieder ein Versuch (der Betreiber hat das Passwort gewechselt)', len(login_n) == 2, len(login_n))
            _fz_t.login_sperre_setzen('544341', pw_['wert'], 'abgelehnt', jetzt=dt.datetime.now(U) - dt.timedelta(hours=6, minutes=2))
            stufe2(led, [], offen_fuer('3901'))
            pruef('N5 Marke älter als 6 h → genau EIN neuer Versuch (ein behobener Auto-Block fällt so von selbst auf)', len(login_n) == 3, len(login_n))
            _fz_t.login_sperre_loeschen(); login_antwort['json'] = '<html>Wartung</html>'
            stufe2(led, [], offen_fuer('3901')); stufe2(led, [], offen_fuer('3901'))
            pruef('N5 Wartungsseite («unklar») setzt KEINE Marke: jeder Lauf fragt neu', len(login_n) == 5 and not os.path.exists(_fz_t.LOGIN_MARKE), (len(login_n), os.path.exists(_fz_t.LOGIN_MARKE)))
            login_antwort['json'] = json.dumps({'success': False, 'error': {'code': 407}})
            z4 = stufe2(led, [], offen_fuer('3901')); z5 = stufe2(led, [], offen_fuer('3901'))
            pruef('N5 IP gesperrt (407): ein Versuch, dann gemerkt; die Zeile sagt «sperrt unsere IP» und nennt die Wartezeit', len(login_n) == 6 and any('sperrt unsere IP' in x_ for x_ in z4)
                  and any('sperrt unsere IP' in x_ and 'kein neuer Versuch mit denselben Zugangsdaten vor' in x_ for x_ in z5), (len(login_n), z4, z5))
            login_antwort['json'] = json.dumps({'success': True, 'data': {'sid': 'SIDTEST'}})
            _fz_t.login_sperre_setzen('544341', pw_['wert'], 'gesperrt', jetzt=dt.datetime.now(U) - dt.timedelta(hours=7))
            stufe2(led, [], offen_fuer('3901'))
            pruef('N5 angenommenes Login räumt die Marke weg; der Lauf läuft weiter', len(login_n) == 7 and not os.path.exists(_fz_t.LOGIN_MARKE) and LETZTER_LAUF.get('zugang') == 'ok', (len(login_n), LETZTER_LAUF))
        finally:
            fx._zugang, fx._curl, _fz_t.LOGIN_MARKE = zugang_alt, curl_alt, marke_alt
            fx.anmelden = orig_anmelden

        pruef('Kein einziger Selbsttest-Push ging an den echten Kanal betreiber_push.senden (weder im Prozess noch als Kindprozess)', not echter_push and not os.path.exists(echter_marker), (echter_push, os.path.exists(echter_marker)))
        gql = gql_ende
    finally:
        SPERRE = sperre_alt if 'sperre_alt' in locals() else SPERRE
        if 'pw_alt' in locals():
            paket_schreiben = pw_alt
        (LEDGER, PAKETE, SCHALTER, gql, frischer_feed, fx.FEED, fx.anmelden, fx.abmelden, fx.liste, fx.herunterladen, fx.hochladen, fx._curl, sys.argv) = alt
        STEMPEL, PUSH, NOTIFY, fx.ordner_geaendert, bp_vorher, wdh_vorher = alt2
        PUSH_BEFEHL, PUSH_ORT, fx.ZEIT_PUSH, fx.ZEIT_ENGINE, _fz_t.LOGIN_MARKE, fx._zugang, _warte_alt, _stand_alt = alt3
        PUSH_WARTE[:] = _warte_alt
        PUSH_STAND.clear(); PUSH_STAND.update(_stand_alt)
        if bp_vorher is None:
            sys.modules.pop('betreiber_push', None)
        else:
            sys.modules['betreiber_push'] = bp_vorher
        if wdh_vorher is None:
            os.environ.pop('FORTURA_UPLOAD_WIEDERHOLEN', None)
        else:
            os.environ['FORTURA_UPLOAD_WIEDERHOLEN'] = wdh_vorher
        if kein_push_vorher is not None:
            os.environ['LUXE_KEIN_PUSH'] = kein_push_vorher
        shutil.rmtree(td, ignore_errors=True)
        FEED_MIN_ZEILEN, FEED_MAX_ALTER_H = feed_alt
        HIER, FEED_FRISCH, FEED_ABRUF_TIMEOUT = hier_alt, frisch_alt, timeout_alt
        dt.datetime = datetime_echt
    print(f"SELBSTTEST {'OK' if ok else 'FEHLER'} ({n} Fälle)")
    return 0 if ok else 1


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    if ist_hetzner_server() and os.environ.get('FORTURA_AUCH_SERVER') != '1':
        # 08.12.2026 (Prüfer F6): Die Sperre oben gilt je Rechner. Läuft der Hetzner-Server wieder (Zugang FORTURA_FTP_* steht in seiner secrets.env), führen zwei Rechner mit je eigenem Ledger
        # DIESELBE Bestellung aus → doppelte Ware. Bis ein Shopify-Marker beide verbindet, ruht die Engine dort: Exit 0, kein Upload, kein Ledger-Schreiben.
        print('FORTURA: Hetzner-Server — die Bestell-Engine ruht hier (zwei Rechner mit je eigenem Ledger würden dieselbe Bestellung doppelt an Fortura senden; '
              'ein gemeinsamer Shopify-Marker fehlt noch). Bewusst aufheben: FORTURA_AUCH_SERVER=1')
        sys.exit(0)
    _sperre = _sperre_holen()
    if _sperre is None:
        print(f'FORTURA: ein anderer Lauf ist noch aktiv (Sperre {SPERRE}) — diesmal nichts getan')
        sys.exit(0)
    sys.exit(main())
