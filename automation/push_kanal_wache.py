#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""push_kanal_wache.py — Wächter «PUSH-KANAL»: kommt der Handy-Push der Bestellungen überhaupt an? (07.12.2026)

ANLASS («1055 push», Betreiber 07.12.2026): Bestellung #1055 war in 12 Minuten bei CJ angelegt, aber der Handy-Push fehlte seit dem 24.10.
Ursache: `betreiber_push.py` fällt OHNE ntfy-Thema still auf «nur Log» zurück (Rückgabe False, ein Satz im Log). Sechs Wochen lang ging jede
Bestellung ohne Nachricht an den Betreiber; erst er merkte es. Ein Ausweichkanal, der still zurückfällt, ist kein Kanal — dieser Wächter fragt
in jeder Aufseher-Runde, ob der Kanal überhaupt stehen kann.

AUSGABE: GENAU EINE Zeile, Exit 0 (Exit ≠ 0 nur bei einem Programmfehler, Exit 2 bei fremden Argumenten):
  (a) ⚠️ PUSH-KANAL: kein ntfy-Thema — …           kein Thema (Env NTFY_TOPIC, /etc/luxe/secrets.env, /tmp/ntfy_topic): kein Netzzugriff
  (b) ⚠️ PUSH-KANAL: ntfy.sh nicht erreichbar (…)    Thema da, aber GET https://ntfy.sh/ liefert nach 2 Versuchen (je 10 s) nicht 200
  (c) PUSH-KANAL: ok · Thema vorhanden, ntfy.sh erreichbar · letzte Zustellung <Datum> (vor n Tagen)
  Sonderfall: ⚠️ PUSH-KANAL: unklar (Themen-Quelle nicht lesbar: <Klasse>) — betreiber_push.thema() wirft.
«Zustellung» = neuester Zeitstempel (Spalte 2) in dropship/_betreiber_push.txt, also die letzte Meldung MIT Schlüssel, die ntfy.sh angenommen
hat (HTTP 200). Das ist NICHT «auf dem Handy angekommen»: ntfy nimmt auch ohne Abonnenten an, und Antworten des Bots tragen keinen Schlüssel.
Zeitstempel in der Zukunft (mehr als 10 min nach jetzt) zählen nicht und werden in der Zeile genannt; fehlt das Ledger oder ist es leer/kaputt,
steht «noch keine» — nie ein Absturz.

SENDET NIE: kein Aufruf von senden(), kein POST — nur ein GET auf die Startseite (ohne Thema in der Anfrage). Das Thema selbst steht NIE in
einer Ausgabe, auch nicht in Fehlertexten (Fehlergründe sind Klassennamen/Codes und laufen zusätzlich durch bereinigt()).

BEFEHLE:
  python3 automation/push_kanal_wache.py               # die Zeile (Aufseher: engine_keepalive.sh)
  python3 automation/push_kanal_wache.py --selbsttest  # offline: Netz, Thema, Ledger ersetzt; Köder, Gegenproben
  python3 automation/push_kanal_wache.py --mutation    # Mutanten gegen Kopien an anderem Pfad; die unmutierte Kopie muss grün sein
  python3 automation/push_kanal_wache.py --inventar    # statisch: alle Aufrufe von melde/_push/senden in den fünf Aufrufern (Exit 3 bei Personen-Platzhalter)
Umgebung: PUSH_KANAL_LEDGER ersetzt den Ledger-Pfad (Test/Notfall). Hintergrund, Grenzen, Rückweg: dropship/PUSH-KANAL-WACHE-0712.md;
Inventar der Push-Texte: dropship/PUSH-TEXTE-INVENTAR-0712.md.
"""
import ast
import contextlib
import datetime
import importlib.util
import io
import os
import re
import socket
import signal
import subprocess
import sys
import tempfile
import types
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
if HIER not in sys.path:
    sys.path.insert(0, HIER)      # betreiber_push liegt neben diesem Skript (auch für Kopien, die aus einem anderen Pfad geladen werden)

NTFY_URL = "https://ntfy.sh/"
VERSUCHE = 2          # so oft wird ntfy.sh gefragt, bevor «nicht erreichbar» gilt
TIMEOUT_S = 10        # je Versuch
PAUSE_S = 2           # zwischen den Versuchen
ZUKUNFT_S = 600       # Uhrenabweichung zwischen Rechnern, die noch als «jetzt» zählt
GRUND_MAX = 60        # Länge des Fehlergrunds in der Zeile

ZEILE_KEIN_THEMA = ("⚠️ PUSH-KANAL: kein ntfy-Thema — Bestell-Pushes gehen nur ins Log "
                    "(Thema steht in /tmp/ntfy_topic, nie im Repo; der Betreiber muss es in der ntfy-App abonnieren)")
BEKANNT = ("--selbsttest", "--mutation", "--inventar", "--help", "-h")

TS_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2}))?Z")


def ledger_pfad():
    """Das Ledger, das betreiber_push.senden() beschreibt (dropship/_betreiber_push.txt) — derselbe Pfad wie beim Schreiber, nicht ein zweites Mal getippt."""
    ersatz = os.environ.get("PUSH_KANAL_LEDGER")
    if ersatz:
        return ersatz
    import betreiber_push
    return betreiber_push.LEDGER


def thema_lesen():
    """Einzige Quelle der Wahrheit: betreiber_push.thema() (Env NTFY_TOPIC, /etc/luxe/secrets.env, /tmp/ntfy_topic)."""
    import betreiber_push
    return betreiber_push.thema()


def bereinigt(text, thema=""):
    """Fremder Text für die Ausgabe: Thema raus, nur harmlose Zeichen (keine Zeilenumbrüche), höchstens GRUND_MAX Zeichen."""
    t = str(text if text is not None else "")
    if thema:
        t = t.replace(thema, "(Thema)")
    t = re.sub(r"[^A-Za-z0-9_ ./:()+,=-]", "?", t)
    return t[:GRUND_MAX]


def holen(url, timeout, opener=None):
    """Ein GET auf url, ohne Body und ohne Thema. → (Status oder None, Grund). Der Grund besteht nur aus Klassennamen/Codes, nie aus Fehlertext."""
    opener = opener or urllib.request.urlopen
    req = urllib.request.Request(url, headers={"User-Agent": "luxestyle-push-kanal-wache"}, method="GET")
    try:
        with opener(req, timeout=timeout) as r:
            code = getattr(r, "status", None)
            return int(code if code is not None else r.getcode()), ""
    except urllib.error.HTTPError as e:
        return e.code, f"HTTP {e.code}"
    except urllib.error.URLError as e:
        return None, f"URLError/{type(e.reason).__name__}"
    except Exception as e:
        return None, type(e).__name__


def letzte_zustellung(pfad, jetzt):
    """→ (neueste Zustellung als UTC-datetime oder None, Anzahl Zeitstempel in der Zukunft). Liest nur; fehlt/leer/kaputt = (None, 0)."""
    neueste, zukunft = None, 0
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            for zeile in f:
                teile = zeile.rstrip("\r\n").split("\t")
                if len(teile) < 2:
                    continue
                m = TS_RE.fullmatch(teile[1].strip())
                if not m:
                    continue
                try:
                    ts = datetime.datetime(*(int(x) for x in m.groups(default="0")), tzinfo=datetime.timezone.utc)
                except ValueError:
                    continue
                if ts > jetzt + datetime.timedelta(seconds=ZUKUNFT_S):
                    zukunft += 1
                    continue
                if neueste is None or ts > neueste:
                    neueste = ts
    except OSError:
        return None, 0
    return neueste, zukunft


def pruefe(thema_fn=None, http_fn=None, ledger=None, jetzt=None, warte=None):
    """Die EINE Zeile. Sendet nichts. Alle Abhängigkeiten sind ersetzbar (Selbsttest): Thema-Quelle, Netz, Ledger-Pfad, Uhr, Pause."""
    thema_fn = thema_fn or thema_lesen
    http_fn = http_fn or holen
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    warte = warte or time.sleep
    try:
        thema = (thema_fn() or "").strip()
    except Exception as e:
        return f"⚠️ PUSH-KANAL: unklar (Themen-Quelle nicht lesbar: {type(e).__name__}) — Bestell-Pushes gehen vermutlich nur ins Log"
    if not thema:
        return ZEILE_KEIN_THEMA
    status, grund = None, ""
    for versuch in range(VERSUCHE):
        try:
            status, grund = http_fn(NTFY_URL, TIMEOUT_S)
        except Exception as e:
            status, grund = None, type(e).__name__
        if status == 200:
            break
        if versuch + 1 < VERSUCHE:
            warte(PAUSE_S)
    if status != 200:
        grund = bereinigt(grund or (f"HTTP {status}" if status else "keine Antwort"), thema)
        return f"⚠️ PUSH-KANAL: ntfy.sh nicht erreichbar ({grund}, {VERSUCHE} Versuche) — Bestell-Pushes kommen so nicht an"
    neueste, zukunft = letzte_zustellung(ledger or ledger_pfad(), jetzt)
    if neueste is None:
        teil = "letzte Zustellung noch keine"
    else:
        tage = max(0, int((jetzt - neueste).total_seconds() // 86400))
        teil = f"letzte Zustellung {neueste:%d.%m.%Y %H:%M} UTC (vor {tage} {'Tag' if tage == 1 else 'Tagen'})"
    if zukunft:
        teil += f" · {zukunft} Zeitstempel in der Zukunft ignoriert"
    return f"PUSH-KANAL: ok · Thema vorhanden, ntfy.sh erreichbar · {teil}"


# ───────────────────────── Inventar der Push-Aufrufstellen (statisch, nur lesen) ─────────────────────────
AUFRUFER = ("cj_order_engine.py", "cj_fulfill_engine.py", "cj_zahlung_offen.py", "cj_autozahlung.py", "paket_waechter.py", "handy_bot.py")
SENDE_NAMEN = ("melde", "_push", "senden")
# Bezeichner und Schlüssel, die in einem Push-Text nach Kundendaten aussehen (Kleinschreibung). `name` allein gehört NICHT dazu:
# in Shopify ist `o['name']` die Bestellnummer; Kundenname wäre `sa.get('name')`/`shippingAddress` — das fängt `sa`/`shippingaddress`.
PERSON_TOKENS = frozenset({
    "sa", "cust", "customer", "kunde", "kundin", "kunden", "kundenname", "shippingaddress", "billingaddress", "defaultaddress",
    "address", "address1", "address2", "adresse", "strasse", "street", "city", "ort", "zip", "plz", "postcode", "phone", "tel",
    "telefon", "handy", "mobile", "email", "e_mail", "mail", "firstname", "lastname", "fullname", "vorname", "nachname",
    "shippingcustomername", "shippingphone", "shippingzip", "shippingcity", "fallback_tel"})


def _aufrufname(aufruf):
    f = aufruf.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def _tokens(knoten):
    """Bezeichner, Attribute und Schlüssel (obj['key'], obj.get('key')) eines Ausdrucks, klein geschrieben."""
    t = set()
    for n in ast.walk(knoten):
        if isinstance(n, ast.Name):
            t.add(n.id.lower())
        elif isinstance(n, ast.Attribute):
            t.add(n.attr.lower())
        elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str):
            t.add(n.slice.value.lower())
        elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args
              and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)):
            t.add(n.args[0].value.lower())
    return t


def aufrufstellen(quelltext):
    """→ [{zeile, name, schluessel, titel, text, person, unaufloesbar}] je Aufruf von melde(...)/_push(...)/senden(...)/x.senden(...), nach Zeile.
    person = bekannte Personen-Bezeichner in irgendeinem Argument; unaufloesbar = der Text ist eine Variable/ein Aufruf, kein Ausdruck aus Text und Platzhaltern."""
    baum = ast.parse(quelltext)
    stellen = []
    for n in ast.walk(baum):
        if not (isinstance(n, ast.Call) and _aufrufname(n) in SENDE_NAMEN):
            continue
        args = list(n.args) + [k.value for k in n.keywords]
        person = sorted(set().union(*(_tokens(a) for a in args)) & PERSON_TOKENS) if args else []
        text = n.args[2] if len(n.args) > 2 else None
        stellen.append({
            "zeile": n.lineno,
            "name": _aufrufname(n),
            "schluessel": ast.unparse(n.args[0]) if len(n.args) > 0 else "",
            "titel": ast.unparse(n.args[1]) if len(n.args) > 1 else "",
            "text": ast.unparse(text) if text is not None else "",
            "person": person,
            "unaufloesbar": isinstance(text, (ast.Name, ast.Call, ast.Attribute, ast.Subscript)),
        })
    return sorted(stellen, key=lambda s: s["zeile"])


def inventar(pfade=None, out=None):
    """Druckt alle Aufrufstellen der fünf Aufrufer. Exit 0 = kein bekannter Personen-Platzhalter; 3 = mindestens einer; 2 = Datei nicht lesbar."""
    out = out or sys.stdout
    pfade = list(pfade) if pfade else [os.path.join(HIER, n) for n in AUFRUFER]
    gesamt, person, offen, rc = 0, 0, 0, 0
    for p in pfade:
        try:
            with open(p, encoding="utf-8") as f:
                stellen = aufrufstellen(f.read())
        except (OSError, SyntaxError, ValueError) as e:
            out.write(f"{os.path.basename(p)}: NICHT LESBAR ({type(e).__name__})\n")
            rc = max(rc, 2)
            continue
        out.write(f"{os.path.basename(p)}: {len(stellen)} Aufrufstelle(n)\n")
        for s in stellen:
            marke = "PERSON " + ",".join(s["person"]) if s["person"] else ("unaufloesbar" if s["unaufloesbar"] else "nein")
            out.write(f"  Z.{s['zeile']:<4} {s['name']:<7} [{marke}] titel={s['titel'][:70]} | text={s['text'][:90]}\n")
        gesamt += len(stellen)
        person += sum(1 for s in stellen if s["person"])
        offen += sum(1 for s in stellen if s["unaufloesbar"])
    out.write(f"FUNDSTELLEN: {gesamt} in {len(pfade)} Dateien · Personen-Platzhalter: {person} · Text nicht statisch auflösbar: {offen}\n")
    return 3 if person else rc


def main(argv=None, out=None, **kw):
    argv = list(sys.argv[1:] if argv is None else argv)
    fremd = [a for a in argv if a not in BEKANNT]
    if fremd:
        sys.stderr.write("push_kanal_wache: fremde Argumente abgelehnt (%s) — bekannt: %s\n" % (", ".join(a[:20] for a in fremd), " ".join(BEKANNT)))
        return 2
    if "--help" in argv or "-h" in argv:
        print(__doc__)
        return 0
    if "--selbsttest" in argv:
        return selbsttest()
    if "--mutation" in argv:
        return mutation()
    if "--inventar" in argv:
        return inventar()
    out = out or sys.stdout
    zeile = pruefe(**kw)
    out.write(zeile + "\n")
    return 0


# ==== TESTCODE AB HIER — die Mutationsprobe verändert nur den Teil davor, die Anker stehen dort genau einmal ====
KOEDER_THEMA = "TESTTHEMA-koeder-0712-qx7zk"        # bekanntes Köder-Thema der Tests: darf in KEINER Ausgabe vorkommen
KOEDER_QUELLE = '''
def melde(*a, **k):
    pass

def lauf(o, sa, cust, text, daten):
    melde("k1", "Titel", f"Bestellung {o['name']} CHF {o['betrag']}")
    melde("k2", "Titel", f"Kunde {sa.get('name')} Tel {cust['phone']}")
    bp.senden(None, f"Hallo {o['shippingAddress']['name']}", "x")
    senden("k4", "Titel", text)
    _push("k5", "Titel", "Nur Text")
    melde("k6", "Titel", f"Nr {daten.get('email')}")
'''


class _Antwort:
    """Gefälschte urlopen-Antwort (Kontextmanager mit .status)."""
    def __init__(self, status):
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def getcode(self):
        return self.status


def _prozess(cmd, env, timeout):
    """Kindprozess in EIGENER Prozessgruppe: bei Zeitüberschreitung stirbt die ganze Gruppe (subprocess.run(timeout=…) tötet nur das direkte Kind, Enkel bleiben als Waisen stehen — Zwischenfall 07.12.2026).
    → Objekt mit returncode/stdout/stderr (Zeitüberschreitung: returncode 124)."""
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", start_new_session=True)
    try:
        o, e = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        o, e = p.communicate()
        return types.SimpleNamespace(returncode=124, stdout=o or "", stderr=e or "")
    return types.SimpleNamespace(returncode=p.returncode, stdout=o, stderr=e)


def _pruefungen(m, tmp, e2e=False):
    """Alle Prüfungen gegen das Modul m (das echte ODER ein Mutant) → [(Name, bestanden)]. Offline: Netz, Thema und Ledger sind ersetzt; nichts wird gesendet."""
    res = []
    T = KOEDER_THEMA
    utc = datetime.timezone.utc
    jetzt = datetime.datetime(2026, 12, 7, 12, 0, tzinfo=utc)
    nop = lambda s: None

    def chk(name, ok):
        res.append((name, bool(ok)))

    def datei(name, inhalt):
        p = os.path.join(tmp, name)
        if isinstance(inhalt, bytes):
            with open(p, "wb") as f:
                f.write(inhalt)
        else:
            with open(p, "w", encoding="utf-8") as f:
                f.write(inhalt)
        return p

    L_ok = datei("ok.txt", "tagesbericht-2026-12-04\t2026-12-04T10:00Z\nLX1055-erinnerung-2026-12-07\t2026-12-07T08:54Z\nLX1028-angelegt\t2026-10-24T09:10Z\n")
    L_leer = datei("leer.txt", "")
    L_fehlt = os.path.join(tmp, "gibt-es-nicht.txt")
    L_kaputt = datei("kaputt.txt", "nur-ein-feld\nk\t\nk\tkaputt\nk\t2026-13-45T99:99Z\n\t\t\nk\t2026-12-05T12:00Z\nk2\t2026-12-02T12:00Z\n")
    L_zukunft = datei("zukunft.txt", "k\t2026-12-10T08:54Z\n")
    L_gemischt = datei("gemischt.txt", "k\t2026-12-06T08:00Z\nz\t2027-01-01T00:00Z\n")
    L_toleranz = datei("toleranz.txt", "k\t2026-12-07T12:05Z\n")
    L_sekunden = datei("sekunden.txt", "k\t2026-12-06T08:54:30Z\n")
    L_leck = datei("leck.txt", f"{T}\t{T}\n{T}\t2026-12-03T08:00Z\n")
    L_bin = datei("bin.txt", b"\xff\xfe\x00k\t2026-12-01T10:00Z\n\xff\xff\n\x00\x00\n")
    fixturen = [L_ok, L_leer, L_kaputt, L_zukunft, L_gemischt, L_toleranz, L_sekunden, L_leck, L_bin]
    vorher = {p: open(p, "rb").read() for p in fixturen}

    def http_fest(status, grund=""):
        calls = []

        def f(url, timeout):
            calls.append((url, timeout))
            return status, grund
        f.calls = calls
        return f

    def http_folge(*antworten):
        calls, it = [], iter(antworten)

        def f(url, timeout):
            calls.append((url, timeout))
            return next(it)
        f.calls = calls
        return f

    def http_wirft(exc):
        calls = []

        def f(url, timeout):
            calls.append((url, timeout))
            raise exc
        f.calls = calls
        return f

    ausgaben = []          # alles, was die Läufe ausgeben (stdout + stderr), für die Köder-Prüfung

    def lauf(argv=None, **kw):
        buf, err = io.StringIO(), io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                rc = m.main(argv or [], out=buf, **kw)
        except Exception as e:             # ein Mutant, der abstürzt, soll nur diese Prüfung kippen, nicht alle folgenden
            rc = -1
            err.write(f"AUSNAHME {type(e).__name__}")
        ausgaben.append(buf.getvalue() + err.getvalue())
        return rc, buf.getvalue(), err.getvalue()

    def zeile(thema_fn, http_fn, ledger=L_ok, jetzt_=None):
        pausen = []
        rc, o, e = lauf(thema_fn=thema_fn, http_fn=http_fn, ledger=ledger, jetzt=jetzt_ or jetzt, warte=pausen.append)
        z = o.rstrip("\n")
        return rc, z, o, pausen

    OK = "PUSH-KANAL: ok · Thema vorhanden, ntfy.sh erreichbar · "
    import betreiber_push as bp
    gesendet = []
    gesehen = []
    alt = (bp.senden, bp.thema, urllib.request.urlopen, sys.dont_write_bytecode, bp.LEDGER)
    alt_test = (m.selbsttest, m.mutation, m.inventar)

    def _sperre(*_a, **_k):   # Zwischenfall 07.12.2026: eine falsche Weiche in main() darf hier weder selbsttest() noch mutation() erreichen (Selbst-Rekursion) — die Prüfung scheitert stattdessen
        raise AssertionError("main() hat selbsttest()/mutation() erreicht, wo nur die Prüfung laufen darf")
    m.selbsttest = m.mutation = _sperre
    bp.senden = lambda *a, **k: gesendet.append((a, k)) or True
    bp.thema = lambda: T
    bp.LEDGER = L_sekunden          # «das Ledger des Schreibers» für die Standard-Pfad-Prüfung (nie das echte)
    urllib.request.urlopen = lambda req, timeout=None, **k: (gesehen.append((req.get_method(), req.full_url, req.data, timeout, dict(req.header_items()))) or _Antwort(200))
    sys.dont_write_bytecode = True
    try:
        # ── (a) kein Thema: kein Netzzugriff, genau der vorgegebene Satz
        for name, tf in (("leer", lambda: ""), ("nur Leerraum", lambda: "  \n\t"), ("None", lambda: None)):
            h = http_fest(200)
            rc, z, o, p = zeile(tf, h)
            chk(f"(a) Thema {name}: genau der Satz «kein ntfy-Thema»", z == ZEILE_KEIN_THEMA)
            chk(f"(a) Thema {name}: kein Netzzugriff", h.calls == [])
            chk(f"(a) Thema {name}: Exit 0, eine Zeile", rc == 0 and o.count("\n") == 1)
        chk("(a) Satz nennt Ablageort und Abo-Pflicht", "/tmp/ntfy_topic" in ZEILE_KEIN_THEMA and "abonnieren" in ZEILE_KEIN_THEMA and ZEILE_KEIN_THEMA.startswith("⚠️ PUSH-KANAL: kein ntfy-Thema"))
        # ── Themen-Quelle kaputt: «unklar», kein Köder im Text, kein Netz
        h = http_fest(200)
        rc, z, o, p = zeile(lambda: (_ for _ in ()).throw(ValueError(f"kaputt {T}")), h)
        chk("Themen-Quelle wirft: «unklar», nicht still und nicht «ok»", z.startswith("⚠️ PUSH-KANAL: unklar (Themen-Quelle nicht lesbar: ValueError)") and rc == 0)
        chk("Themen-Quelle wirft: kein Netzzugriff", h.calls == [])
        # ── (b) nicht erreichbar
        h = http_fest(503, "HTTP 503")
        rc, z, o, p = zeile(lambda: T, h)
        chk("(b) 503: Zeile «ntfy.sh nicht erreichbar (…)»", z.startswith("⚠️ PUSH-KANAL: ntfy.sh nicht erreichbar (") and "HTTP 503" in z and "2 Versuche" in z)
        chk("(b) genau 2 Versuche, je Timeout 10 s", h.calls == [("https://ntfy.sh/", 10)] * 2)
        chk("(b) genau eine Pause zwischen den Versuchen", p == [2])
        chk("(b) Exit 0, eine Zeile", rc == 0 and o.count("\n") == 1)
        h = http_folge((503, "HTTP 503"), (200, ""))
        rc, z, o, p = zeile(lambda: T, h)
        chk("(b→c) erster Versuch scheitert, zweiter klappt: ok", z.startswith(OK) and len(h.calls) == 2)
        h = http_folge((200, ""))
        rc, z, o, p = zeile(lambda: T, h)
        chk("(c) erster Versuch klappt: nur 1 Anfrage, keine Pause", len(h.calls) == 1 and p == [])
        for code in (204, 301, 404, 500):
            rc, z, o, p = zeile(lambda: T, http_fest(code))
            chk(f"(b) Status {code} ≠ 200 gilt als nicht erreichbar", z.startswith("⚠️ PUSH-KANAL: ntfy.sh nicht erreichbar (") and f"HTTP {code}" in z)
        rc, z, o, p = zeile(lambda: T, http_wirft(RuntimeError(f"boom {T}")))
        chk("(b) Ausnahme im Netz: «nicht erreichbar», nur Klassenname", z.startswith("⚠️ PUSH-KANAL: ntfy.sh nicht erreichbar (RuntimeError") and T not in z)
        rc, z, o, p = zeile(lambda: T, http_fest(None, f"URLError https://ntfy.sh/{T} abgelehnt {T}"))
        chk("(b) Grund mit Thema (Köder): Thema wird entfernt", T not in z and "(Thema)" in z and z.startswith("⚠️ PUSH-KANAL: ntfy.sh nicht erreichbar ("))
        rc, z, o, p = zeile(lambda: T, http_fest(None, "a\nb\r\nc\x00d" + "x" * 200))
        chk("(b) Grund mit Zeilenumbruch/Müll/200 Zeichen: eine Zeile, höchstens 60 Zeichen Grund", "\n" not in z and "\r" not in z and len(z) < 200 and o.count("\n") == 1)
        # ── (c) ok und letzte Zustellung
        h = http_fest(200)
        rc, z, o, p = zeile(lambda: T, h)
        chk("(c) Ledger mit Zustellung am selben Tag: genau der Satz", z == OK + "letzte Zustellung 07.12.2026 08:54 UTC (vor 0 Tagen)")
        chk("(c) Exit 0, eine Zeile, eine Anfrage", rc == 0 and o.count("\n") == 1 and len(h.calls) == 1)
        rc, z, o, p = zeile(lambda: T, http_fest(200), jetzt_=datetime.datetime(2026, 12, 10, 12, 0, tzinfo=utc))
        chk("(c) Datum 3 Tage zurück: «vor 3 Tagen» (Vorzeichen)", z == OK + "letzte Zustellung 07.12.2026 08:54 UTC (vor 3 Tagen)")
        rc, z, o, p = zeile(lambda: T, http_fest(200), jetzt_=datetime.datetime(2026, 12, 8, 12, 0, tzinfo=utc))
        chk("(c) Datum 1 Tag zurück: «vor 1 Tag»", z == OK + "letzte Zustellung 07.12.2026 08:54 UTC (vor 1 Tag)")
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_leer)
        chk("(c) leeres Ledger: «noch keine»", z == OK + "letzte Zustellung noch keine" and rc == 0)
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_fehlt)
        chk("(c) fehlendes Ledger: «noch keine», kein Absturz", z == OK + "letzte Zustellung noch keine" and rc == 0)
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_kaputt)
        chk("(c) Ledger mit kaputten Zeilen: nimmt die gültige (05.12., vor 2 Tagen)", z == OK + "letzte Zustellung 05.12.2026 12:00 UTC (vor 2 Tagen)")
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=tmp)
        chk("(c) Ledger-Pfad ist ein Ordner: «noch keine», kein Absturz", z == OK + "letzte Zustellung noch keine")
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_zukunft)
        chk("(c) nur Datum in der Zukunft: nicht als Zustellung gezählt, genannt, nie «vor -»", z == OK + "letzte Zustellung noch keine · 1 Zeitstempel in der Zukunft ignoriert" and "vor -" not in z)
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_gemischt)
        chk("(c) gültiges Datum plus Zukunft: das gültige gilt, die Zukunft wird genannt", z == OK + "letzte Zustellung 06.12.2026 08:00 UTC (vor 1 Tag) · 1 Zeitstempel in der Zukunft ignoriert")
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_toleranz)
        chk("(c) 5 min in der Zukunft (Uhrenabweichung): gilt, «vor 0 Tagen», nie negativ", z == OK + "letzte Zustellung 07.12.2026 12:05 UTC (vor 0 Tagen)")
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_sekunden)
        chk("(c) Zeitstempel mit Sekunden wird gelesen", z == OK + "letzte Zustellung 06.12.2026 08:54 UTC (vor 1 Tag)")
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_leck)
        chk("(c) Ledger mit Thema als Schlüssel/Spalte (Köder): Thema steht nicht in der Zeile", T not in z and z.startswith(OK) and "03.12.2026" in z)
        rc, z, o, p = zeile(lambda: T, http_fest(200), ledger=L_bin)
        chk("(c) Ledger mit Binärmüll: kein Absturz, gültige Zeile gilt", z == OK + "letzte Zustellung 01.12.2026 10:00 UTC (vor 6 Tagen)")
        alt_env = os.environ.get("PUSH_KANAL_LEDGER")
        os.environ["PUSH_KANAL_LEDGER"] = L_ok      # NICHT dieselbe Datei wie der Standardpfad (bp.LEDGER = L_sekunden, 06.12.): sonst bliebe die Prüfung auch grün, wenn die Variable ignoriert wird
        try:
            buf = io.StringIO()
            m.main([], out=buf, thema_fn=lambda: T, http_fn=http_fest(200), jetzt=jetzt, warte=nop)
            chk("(c) Ledger-Pfad per Umgebungsvariable PUSH_KANAL_LEDGER ersetzbar", "07.12.2026 08:54" in buf.getvalue() and "06.12.2026" not in buf.getvalue())
            ausgaben.append(buf.getvalue())
        finally:
            if alt_env is None:
                os.environ.pop("PUSH_KANAL_LEDGER", None)
            else:
                os.environ["PUSH_KANAL_LEDGER"] = alt_env
        alt_env = os.environ.pop("PUSH_KANAL_LEDGER", None)
        try:
            chk("Standard-Ledger ist das des Schreibers (betreiber_push.LEDGER), nicht ein zweites getipptes", m.ledger_pfad() == L_sekunden)
            buf = io.StringIO()
            m.main([], out=buf, thema_fn=lambda: T, http_fn=http_fest(200), jetzt=jetzt, warte=nop)       # ohne ledger=: der Standardweg
            chk("Standardweg ohne Ledger-Angabe liest das Ledger des Schreibers", "06.12.2026 08:54" in buf.getvalue())
            ausgaben.append(buf.getvalue())
        finally:
            if alt_env is not None:
                os.environ["PUSH_KANAL_LEDGER"] = alt_env
        # ── Weichen von main(): jede Schalterstellung ruft GENAU ihre Funktion (Prüfung 2, 07.12., Mangel 3) — mit Attrappen, ohne Prozess
        m.selbsttest, m.mutation, m.inventar = (lambda: 11), (lambda: 12), (lambda: 13)
        try:
            chk("main(['--selbsttest']) ruft selbsttest() und gibt dessen Rückgabe weiter", m.main(["--selbsttest"]) == 11)
            chk("main(['--mutation']) ruft mutation() und gibt dessen Rückgabe weiter", m.main(["--mutation"]) == 12)
            chk("main(['--inventar']) ruft inventar() und gibt dessen Rückgabe weiter (und --inventar ist ein bekannter Schalter)", m.main(["--inventar"]) == 13)
            buf = io.StringIO()
            rc = m.main([], out=buf, thema_fn=lambda: T, http_fn=http_fest(200), jetzt=jetzt, warte=nop, ledger=L_ok)
            chk("main([]) ruft keine der drei Funktionen, sondern die Prüfung: Exit 0 und genau eine Zeile", rc == 0 and buf.getvalue().count("\n") == 1)
        finally:
            m.selbsttest = m.mutation = _sperre
            m.inventar = alt_test[2]
        # ── Argumente: Fremdes wird abgelehnt (Lehre 07.12.: erfundene Schalter)
        rc, o, e = lauf(["--erfunden"])
        chk("fremdes Argument: Exit 2, nichts auf stdout", rc == 2 and o == "" and "abgelehnt" in e)
        # ── Echtweg: die echte holen()-Funktion gegen ein gefälschtes urlopen — nur GET, nur die Startseite, nie das Thema
        gesehen.clear()
        buf = io.StringIO()
        rc = m.main([], out=buf, thema_fn=lambda: T, ledger=L_ok, jetzt=jetzt, warte=nop)
        ausgaben.append(buf.getvalue())
        chk("Echtweg: genau 1 Anfrage, GET, ohne Body, an https://ntfy.sh/, Timeout 10 s", [g[:4] for g in gesehen] == [("GET", "https://ntfy.sh/", None, 10)])
        chk("Echtweg: das Thema steht nicht in der Anfrage (URL, Header)", all(T not in repr(g) for g in gesehen))
        chk("Echtweg: Zeile ok, Exit 0", buf.getvalue().startswith(OK) and rc == 0)
        chk("Thema-Quelle ist betreiber_push.thema()", m.thema_lesen() == T)
        gesehen.clear()
        h, g = m.holen("https://ntfy.sh/", 7, opener=lambda req, timeout=None: (_ for _ in ()).throw(urllib.error.HTTPError(req.full_url, 503, "x", {}, None)))
        chk("holen(): HTTP-Fehler → (503, «HTTP 503»)", (h, g) == (503, "HTTP 503"))
        h, g = m.holen("https://ntfy.sh/", 7, opener=lambda req, timeout=None: (_ for _ in ()).throw(urllib.error.URLError(OSError(f"tunnel {T}"))))
        chk("holen(): Netzfehler → Klassenname, nie der Fehlertext", h is None and g == "URLError/OSError" and T not in g)
        h, g = m.holen("https://ntfy.sh/", 7, opener=lambda req, timeout=None: (_ for _ in ()).throw(TimeoutError(f"zeit {T}")))
        chk("holen(): Zeitüberschreitung → Klassenname", h is None and g == "TimeoutError")
        chk("bereinigt(): Thema raus, Umbruch raus, höchstens 60 Zeichen, None → leer", T not in m.bereinigt(f"x {T} y\nz", T) and "(Thema)" in m.bereinigt(f"x {T} y", T)
            and "\n" not in m.bereinigt("a\nb") and len(m.bereinigt("x" * 500)) <= 60 and m.bereinigt(None) == "")
        # ── Inventar-Scanner (Köder-Quelle)
        st = m.aufrufstellen(KOEDER_QUELLE)
        chk("Inventar: 6 Aufrufstellen (melde, melde, bp.senden, senden, _push, melde), die Funktionsdefinition zählt nicht", [s["name"] for s in st] == ["melde", "melde", "senden", "senden", "_push", "melde"])
        chk("Inventar: Köder mit Kundenname/Telefon schlägt an (sa, cust, phone)", st and st[1]["person"] == ["cust", "phone", "sa"])
        chk("Inventar: Köder über Lieferadresse (bp.senden) schlägt an", len(st) > 2 and st[2]["person"] == ["shippingaddress"])
        chk("Inventar: Köder über .get('email') auf fremdem Wörterbuch schlägt an", len(st) == 6 and st[5]["person"] == ["email"])
        chk("Inventar: saubere Aufrufe (Bestellnummer, Betrag, Nur Text) schlagen NICHT an", len(st) == 6 and st[0]["person"] == [] and st[4]["person"] == [] and st[3]["person"] == [])
        chk("Inventar: Text als Variable ist «nicht auflösbar», f-Strings nicht", len(st) == 6 and [s["unaufloesbar"] for s in st] == [False, False, False, True, False, False])
        puf = io.StringIO()
        kp = datei("koeder_aufrufer.py", KOEDER_QUELLE)
        rc_inv = m.inventar([kp], out=puf)
        chk("Inventar: Exit 3 bei Personen-Platzhalter, Zählzeile stimmt", rc_inv == 3 and "FUNDSTELLEN: 6 in 1 Dateien · Personen-Platzhalter: 3 · Text nicht statisch auflösbar: 1" in puf.getvalue())
        puf = io.StringIO()
        rc_inv = m.inventar([os.path.join(tmp, "fehlt.py")], out=puf)
        chk("Inventar: fehlende Datei → «NICHT LESBAR», Exit 2", rc_inv == 2 and "NICHT LESBAR" in puf.getvalue())
        # ── nichts gesendet, nichts geschrieben, Thema nirgends
        chk("senden() wurde in keinem Lauf aufgerufen", gesendet == [])
        chk("Ledger-Dateien nach allen Läufen unverändert (nur gelesen)", all(open(p, "rb").read() == vorher[p] for p in fixturen))
        chk("Köder-Thema steht in KEINER Ausgabe (stdout/stderr aller Läufe)", all(T not in a for a in ausgaben) and len(ausgaben) > 20)
        # ── Ende-zu-Ende: das Skript als Prozess, mit totem Proxy (offline) — nur für das echte Modul und die unmutierte Kopie
        if e2e:
            s = socket.socket()
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
            s.close()
            proxy = f"http://127.0.0.1:{port}"
            env = {"PATH": os.environ.get("PATH", ""), "NTFY_TOPIC": T, "HTTPS_PROXY": proxy, "https_proxy": proxy, "NO_PROXY": "", "no_proxy": "",
                   "PUSH_KANAL_LEDGER": L_ok, "PUSH_KANAL_TESTEBENE": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8",
                   "PYTHONPATH": HIER}      # HIER = Ordner des ECHTEN Skripts: auch eine Kopie an anderem Pfad findet dort betreiber_push
            t0 = time.time()
            r = _prozess([sys.executable, m.__file__], env, 90)
            chk("Prozess: Exit 0, genau eine Zeile «nicht erreichbar» (toter Proxy, offline)", r.returncode == 0 and r.stdout.count("\n") == 1
                and r.stdout.startswith("⚠️ PUSH-KANAL: ntfy.sh nicht erreichbar (URLError/") and time.time() - t0 < 60)
            chk("Prozess: Köder-Thema weder in stdout noch in stderr", T not in r.stdout and T not in r.stderr)
            r = _prozess([sys.executable, m.__file__, "--erfunden"], env, 30)
            chk("Prozess: erfundener Schalter → Exit 2, stdout leer", r.returncode == 2 and r.stdout == "")
    finally:
        bp.senden, bp.thema, urllib.request.urlopen, sys.dont_write_bytecode, bp.LEDGER = alt
        m.selbsttest, m.mutation, m.inventar = alt_test
    return res


def _verschachtelt(was):
    """Zwischenfall 07.12.2026 (Selbst-Rekursion): ein Test startet nie einen Test. Die Kinder der Prozess-Tests bekommen PUSH_KANAL_TESTEBENE; kippt in einer Kopie die Weiche in main(), lehnen
    selbsttest() und mutation() hier ab, statt neue Prozesse zu starten."""
    if os.environ.get("PUSH_KANAL_TESTEBENE"):
        print(f"{was} ABGELEHNT: verschachtelter Aufruf (PUSH_KANAL_TESTEBENE ist gesetzt) — nichts gestartet", file=sys.stderr)
        return True
    return False


def selbsttest():
    if _verschachtelt("SELBSTTEST"):
        return 2
    modul = sys.modules[__name__]
    with tempfile.TemporaryDirectory(prefix="push_kanal_test_") as tmp:
        try:
            res = _pruefungen(modul, tmp, e2e=True)
        except Exception as e:
            print(f"  FEHL Ausnahme im Selbsttest: {type(e).__name__}: {str(e)[:200]}")
            print("SELBSTTEST FEHLER (Ausnahme)")
            return 1
    for name, ok in res:
        print(("  OK   " if ok else "  FEHL ") + name)
    schlecht = [n for n, ok in res if not ok]
    print("SELBSTTEST", "OK" if not schlecht else f"FEHLER ({len(schlecht)})", f"— {len(res)} Prüfungen")
    return 0 if not schlecht else 1


# Mutanten: (Name, Anker im Teil VOR dem Testcode — muss genau einmal vorkommen, Ersatz). Jeder muss mindestens eine Prüfung zum Scheitern bringen.
MUTANTEN = [
    ("Themenprüfung entfernt (kein Thema läuft ins Netz)", "    if not thema:\n        return ZEILE_KEIN_THEMA\n", "    if False:\n        return ZEILE_KEIN_THEMA\n"),
    ("Thema in der Ausgabe (ok-Zeile nennt es)", "PUSH-KANAL: ok · Thema vorhanden, ntfy.sh erreichbar · {teil}\"", "PUSH-KANAL: ok · Thema vorhanden ({thema}), ntfy.sh erreichbar · {teil}\""),
    ("Erreichbarkeitsprüfung entfernt", "    if status != 200:\n        grund = bereinigt(", "    if False:\n        grund = bereinigt("),
    ("Datumsvorzeichen vertauscht", "int((jetzt - neueste).total_seconds() // 86400)", "int((neueste - jetzt).total_seconds() // 86400)"),
    ("Exit-Code 1 bei Warnung", "    out.write(zeile + \"\\n\")\n    return 0\n", "    out.write(zeile + \"\\n\")\n    return 1 if \"⚠️\" in zeile else 0\n"),
    ("Ausgabe zweizeilig", "    out.write(zeile + \"\\n\")\n    return 0\n", "    out.write(zeile + \"\\n\" + zeile + \"\\n\")\n    return 0\n"),
    ("nur 1 Versuch", "VERSUCHE = 2 ", "VERSUCHE = 1 "),
    ("Weiche: --selbsttest liefert Exit 0 ohne eine Prüfung", '    if "--selbsttest" in argv:\n        return selbsttest()\n', '    if "--selbsttest" in argv:\n        return 0\n'),
    ("Weiche: --inventar liefert Exit 0 ohne Inventar", '    if "--inventar" in argv:\n        return inventar()\n', '    if "--inventar" in argv:\n        return 0\n'),
    ("Weiche: --mutation wird bei jedem Aufruf OHNE Schalter ausgelöst (Selbst-Rekursion)", '    if "--mutation" in argv:\n        return mutation()\n', '    if "--mutation" not in argv:\n        return mutation()\n'),
    ("Weiche: --selbsttest wird bei jedem Aufruf OHNE Schalter ausgelöst (Selbst-Rekursion)", '    if "--selbsttest" in argv:\n        return selbsttest()\n', '    if "--selbsttest" not in argv:\n        return selbsttest()\n'),
    ("--inventar steht nicht unter den bekannten Schaltern", 'BEKANNT = ("--selbsttest", "--mutation", "--inventar", "--help", "-h")', 'BEKANNT = ("--selbsttest", "--mutation", "--help", "-h")'),
    ("Timeout 60 s statt 10 s", "TIMEOUT_S = 10 ", "TIMEOUT_S = 60 "),
    ("Zukunft wird nicht ignoriert", "                if ts > jetzt + datetime.timedelta(seconds=ZUKUNFT_S):\n", "                if False:\n"),
    ("Grund nicht bereinigt (Thema im Fehlertext)", "grund = bereinigt(grund or (f\"HTTP {status}\" if status else \"keine Antwort\"), thema)", "grund = grund or (f\"HTTP {status}\" if status else \"keine Antwort\")"),
    ("ältestes statt neuestes Datum", "if neueste is None or ts > neueste:", "if neueste is None or ts < neueste:"),
    ("sendet (POST statt GET)", "headers={\"User-Agent\": \"luxestyle-push-kanal-wache\"}, method=\"GET\")", "headers={\"User-Agent\": \"luxestyle-push-kanal-wache\"}, data=b\"x\", method=\"POST\")"),
    ("ruft senden() auf", "    if not thema:\n        return ZEILE_KEIN_THEMA\n", "    import betreiber_push as _b\n    _b.senden(\"x\", \"t\", \"t\")\n    if not thema:\n        return ZEILE_KEIN_THEMA\n"),
    ("Themen-Quelle fest verdrahtet", "    return betreiber_push.thema()\n", "    return \"FESTES-THEMA\"\n"),
    ("schreibt ins Ledger", "    neueste, zukunft = letzte_zustellung(ledger or ledger_pfad(), jetzt)\n", "    open(ledger or ledger_pfad(), \"a\").write(\"x\\t2026-12-07T00:00Z\\n\")\n    neueste, zukunft = letzte_zustellung(ledger or ledger_pfad(), jetzt)\n"),
    ("Netz-Ausnahme nicht abgefangen", "        except Exception as e:\n            status, grund = None, type(e).__name__\n", "        except KeyError as e:\n            status, grund = None, type(e).__name__\n"),
    ("Themen-Quelle-Ausnahme nicht abgefangen", "    except Exception as e:\n        return f\"⚠️ PUSH-KANAL: unklar (Themen-Quelle", "    except KeyError as e:\n        return f\"⚠️ PUSH-KANAL: unklar (Themen-Quelle"),
    ("Fehlertext statt Klassenname (Leck im unklar-Satz)", "nicht lesbar: {type(e).__name__})", "nicht lesbar: {e})"),
    ("fremde Argumente nicht abgelehnt", "    if fremd:\n", "    if False:\n"),
    ("Alter kann negativ werden (Klammer max(0, …) fehlt)", "tage = max(0, int((jetzt - neueste).total_seconds() // 86400))", "tage = int((jetzt - neueste).total_seconds() // 86400)"),
    ("Uhrenabweichung-Toleranz 0 statt 10 min", "ZUKUNFT_S = 600 ", "ZUKUNFT_S = 0 "),
    ("keine Pause zwischen den Versuchen", "PAUSE_S = 2 ", "PAUSE_S = 0 "),
    ("bereinigt() entfernt das Thema nicht", "        t = t.replace(thema, \"(Thema)\")\n", "        pass\n"),
    ("bereinigt() lässt Umbrüche/Sonderzeichen durch", "    t = re.sub(r\"[^A-Za-z0-9_ ./:()+,=-]\", \"?\", t)\n", "    pass\n"),
    ("bereinigt() kürzt nicht", "    return t[:GRUND_MAX]\n", "    return t\n"),
    ("holen() gibt den Fehlertext statt des Klassennamens aus", "        return None, f\"URLError/{type(e.reason).__name__}\"\n", "        return None, f\"URLError/{e.reason}\"\n"),
    ("Standard-Ledger ist ein zweites, falsch getipptes", "    return betreiber_push.LEDGER\n", "    return os.path.join(REPO, \"dropship\", \"_push_ledger.txt\")\n"),
    ("Ziel-URL zeigt auf ein Unterthema", "NTFY_URL = \"https://ntfy.sh/\"\n", "NTFY_URL = \"https://ntfy.sh/health\"\n"),
    ("fehlendes Ledger lässt den Wächter abstürzen", "    except OSError:\n        return None, 0\n", "    except KeyError:\n        return None, 0\n"),
    ("Ledger mit Binärmüll lässt den Wächter abstürzen (errors=replace weg)", "with open(pfad, encoding=\"utf-8\", errors=\"replace\") as f:", "with open(pfad, encoding=\"utf-8\") as f:"),
    ("ungültiges Datum (Monat 13) lässt den Wächter abstürzen", "                except ValueError:\n                    continue\n", "                except KeyError:\n                    continue\n"),
    ("«vor 1 Tag» steht immer im Plural", "{'Tag' if tage == 1 else 'Tagen'}", "{'Tagen'}"),
    ("Inventar: Text als Variable gilt als auflösbar", "\"unaufloesbar\": isinstance(text, (ast.Name, ast.Call, ast.Attribute, ast.Subscript)),", "\"unaufloesbar\": False,"),
    ("Inventar: Schlüssel in obj['key'] nicht gelesen", "        elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str):\n            t.add(n.slice.value.lower())\n", ""),
    ("Inventar: .get('key') nicht gelesen", "        elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == \"get\" and n.args\n              and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)):\n            t.add(n.args[0].value.lower())\n", ""),
    ("Inventar: Personen-Erkennung aus", "person = sorted(set().union(*(_tokens(a) for a in args)) & PERSON_TOKENS) if args else []", "person = []"),
    ("Inventar: Aufrufe über Attribute (bp.senden) nicht gezählt", "    if isinstance(f, ast.Attribute):\n        return f.attr\n", "    if isinstance(f, ast.Attribute):\n        return None\n"),
    ("Inventar: _push nicht gezählt", "SENDE_NAMEN = (\"melde\", \"_push\", \"senden\")", "SENDE_NAMEN = (\"melde\", \"senden\")"),
]


def _lade(pfad, name):
    spec = importlib.util.spec_from_file_location(name, pfad)
    modul = importlib.util.module_from_spec(spec)
    sys.modules[name] = modul
    try:
        spec.loader.exec_module(modul)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return modul


def mutation():
    if _verschachtelt("MUTATION"):
        return 2
    pfad = os.path.abspath(__file__)
    with open(pfad, encoding="utf-8") as f:
        quelle = f.read()
    marke = "# ==== " + "TESTCODE AB HIER"
    schnitt = quelle.index(marke)
    produktiv, test = quelle[:schnitt], quelle[schnitt:]
    fehler = 0
    with tempfile.TemporaryDirectory(prefix="push_kanal_mut_") as wurzel:
        def lauf_kopie(nr, name, text, e2e):
            ordner = os.path.join(wurzel, f"kopie{nr}")           # ANDERER Pfad als das Original
            os.makedirs(ordner)
            kp = os.path.join(ordner, "push_kanal_wache.py")
            with open(kp, "w", encoding="utf-8") as f:
                f.write(text)
            try:
                compile(text, kp, "exec")
            except SyntaxError as e:
                return None, f"Mutant ungültig (SyntaxError Zeile {e.lineno})"
            modname = f"push_kanal_wache_kopie{nr}"
            try:
                modul = _lade(kp, modname)
            except Exception as e:
                return None, f"Kopie lädt nicht ({type(e).__name__})"
            try:
                with tempfile.TemporaryDirectory(prefix="push_kanal_fix_", dir=ordner) as fix:
                    return _pruefungen(modul, fix, e2e=e2e), ""
            except Exception as e:
                return [(f"Ausnahme {type(e).__name__}", False)], ""
            finally:
                sys.modules.pop(modname, None)
                if ordner in sys.path:
                    sys.path.remove(ordner)

        basis_gruen = False
        res, grund = lauf_kopie(0, "unmutiert", quelle, True)
        if res is None:
            print(f"  FEHL unmutierte Kopie: {grund}")
            fehler += 1
        else:
            schlecht = [n for n, ok in res if not ok]
            basis_gruen = not schlecht
            print(f"  {'OK  ' if not schlecht else 'FEHL'} unmutierte Kopie an anderem Pfad: {len(res) - len(schlecht)}/{len(res)} grün")
            for n in schlecht:
                print(f"       nicht grün: {n}")
            fehler += bool(schlecht)
        erkannt = 0
        for i, (name, alt, neu) in enumerate(MUTANTEN, 1):
            n = produktiv.count(alt)
            if n != 1:
                print(f"  FEHL Mutant {i} «{name}»: Anker steht {n}× im Produktivteil (muss genau 1× stehen)")
                fehler += 1
                continue
            res, grund = lauf_kopie(i, name, produktiv.replace(alt, neu, 1) + test, False)
            if res is None:
                print(f"  FEHL Mutant {i} «{name}»: {grund}")
                fehler += 1
                continue
            schlecht = [n_ for n_, ok in res if not ok]
            if schlecht:
                erkannt += 1
                print(f"  erkannt     {i:>2} {name} — {len(schlecht)} Prüfung(en) schlagen an, z. B. «{schlecht[0][:70]}»")
            else:
                fehler += 1
                print(f"  ÜBERLEBT    {i:>2} {name} — keine Prüfung schlägt an")
    print(f"MUTATION: {erkannt}/{len(MUTANTEN)} erkannt, unmutierte Kopie {'grün' if basis_gruen else 'NICHT grün'}"
          + ("" if fehler == 0 else f" — FEHLER ({fehler})"))
    return 0 if fehler == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
