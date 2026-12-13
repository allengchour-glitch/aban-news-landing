#!/usr/bin/env python3
"""Selbsttest shopify_takt (13.12.2026) — laeuft gegen KOPIEN in einem Wegwerf-Ordner, Zustand nie unter /tmp/shopify_takt.*.

Teile (jeder in eigenem Prozess, weil das Modul seine Umgebung beim Import liest):
  konkurrenz   zwei Prozesse reservieren je 10x 200 Punkte gleichzeitig: keine verlorene Buchung, Eimer nie unter dem Boden
  vorrang      Bestellpfad (Boden 0) kommt durch, wo andere warten; frische Vorrang-Datei hebt den Boden der anderen
  koeder       echte THROTTLED-Antwort vom 13.12. (ohne extensions.cost) -> Eimer gilt als leer -> naechste Reservierung wartet
  node         shopify_takt.mjs bucht im SELBEN Zustand wie Python (eine Buchfuehrung)
  ausgelistet  cj_ausgelistet_sichtbar.gql: 7x THROTTLED (Koeder aus dem Log) und dann Daten -> liefert Daten, stirbt nicht
  runner       website_hygiene_runner.sh: vor jedem der drei Shopify-Schritte steht takt_warten; --warten kehrt bei vollem Eimer sofort zurueck
Mutationsproben: dieselben Teile gegen absichtlich beschaedigte Kopien -> muessen ROT werden.
Aufruf: python3 automation/test_shopify_takt.py
"""
import io, json, os, shutil, subprocess, sys, tempfile, time

HIER = os.path.dirname(os.path.abspath(__file__))
KOEDER = {"errors": [{"message": "Throttled", "extensions": {"code": "THROTTLED",
                                                              "documentation": "https://shopify.dev/api/usage/rate-limits"}}]}


def _laden(modul_dir):
    sys.path.insert(0, modul_dir)
    import shopify_takt as st
    return st


def _zustand(st, **z):
    z.setdefault("t", time.time())
    json.dump(z, open(st.ZUSTAND, "w"))


# ---------------------------------------------------------------- Teile (laufen im Kindprozess)
def teil_konkurrenz(modul_dir):
    st = _laden(modul_dir)
    if os.environ.get("ROLLE") == "kind":
        out = []
        for _ in range(10):
            st.takt(kosten=200, vorrang=False)
            out.append(time.time())
        print(json.dumps(out)); return 0
    t0 = time.time()
    _zustand(st, avail=2000, max=2000, rate=1000, t=t0)
    env = dict(os.environ, ROLLE="kind", SHOPIFY_TAKT_TEST_PAUSE="0.02")
    ps = [subprocess.Popen([sys.executable, __file__, "--teil", "konkurrenz", "--modul", modul_dir], env=env,
                           stdout=subprocess.PIPE, text=True) for _ in range(2)]
    starts = sorted(sum((json.loads(p.communicate()[0]) for p in ps), []))
    z = json.load(open(st.ZUSTAND))
    fehler = []
    if z.get("reserviert") != 20:
        fehler.append(f"reserviert {z.get('reserviert')} statt 20 (verlorene Buchung)")
    for k, s in enumerate(starts, 1):
        erlaubt = 2000 - 600 + 1000 * (s - t0) + 60
        if 200 * k > erlaubt:
            fehler.append(f"Aufruf {k}: verbraucht {200 * k} > erlaubt {erlaubt:.0f}"); break
    dauer = starts[-1] - t0
    if dauer < 2.4:   # (4000 - 1400) / 1000 = 2.6 s Mindestdauer
        fehler.append(f"zu schnell fertig ({dauer:.2f} s < 2.4 s)")
    print("konkurrenz:", "OK" if not fehler else fehler, f"(Dauer {dauer:.2f} s)")
    return 1 if fehler else 0


def teil_vorrang(modul_dir):
    st = _laden(modul_dir)
    f = []
    _zustand(st, avail=1000, max=2000, rate=100)
    w = st.reservieren(200, vorrang=False)
    if w != 0: f.append(f"ohne Vorrang-Datei, Eimer 1000: Wartezeit {w} statt 0")
    open(st.VORRANG_DATEI, "w").write("cj_fulfill_engine.py")
    _zustand(st, avail=1000, max=2000, rate=100)
    w = st.reservieren(200, vorrang=False)
    if not 3.5 <= w <= 4.5: f.append(f"Vorrang frisch, Hygiene muss Boden 1200 halten: Wartezeit {w:.2f} statt ~4")
    os.remove(st.VORRANG_DATEI)
    _zustand(st, avail=500, max=2000, rate=100)
    w = st.reservieren(200, vorrang=True)
    if w != 0: f.append(f"Bestellpfad bei Eimer 500 muss sofort: Wartezeit {w:.2f}")
    if not os.path.exists(st.VORRANG_DATEI): f.append("Bestellpfad frischt Vorrang-Datei nicht auf")
    _zustand(st, avail=500, max=2000, rate=100)
    w = st.reservieren(200, vorrang=False)
    if not 8.5 <= w <= 9.5: f.append(f"Hygiene nach Bestellpfad (Boden 1200): Wartezeit {w:.2f} statt ~9")
    st._SKRIPT = "cj_fulfill_engine.py"
    if not st.ist_vorrang(): f.append("cj_fulfill_engine.py nicht als Vorrang erkannt")
    st._SKRIPT = "kollektion_prompttext_fix.py"
    if st.ist_vorrang(): f.append("kollektion_prompttext_fix.py faelschlich Vorrang")
    # Deckel: nie laenger als DECKEL warten (Bremse, keine Sperre)
    _zustand(st, avail=-50000, max=2000, rate=100)
    w = st.reservieren(200, vorrang=False)
    if w > st.DECKEL + 0.01: f.append(f"Deckel verletzt: {w}")
    print("vorrang:", "OK" if not f else f); return 1 if f else 0


def teil_koeder(modul_dir):
    st = _laden(modul_dir)
    f = []
    if os.path.exists(st.ZUSTAND): os.remove(st.ZUSTAND)
    if st.reservieren(100) != 0: f.append("ohne Messung darf nicht gewartet werden")
    w = st.melden(dict(KOEDER), "query{x}")
    if w <= 0: f.append("THROTTLED-Koeder: melden gibt keine Wartezeit")
    if st.reservieren(100, vorrang=False) <= 0: f.append("nach THROTTLED-Koeder wartet die naechste Reservierung nicht")
    # echte Antwort mit throttleStatus ersetzt die Schaetzung
    st.melden({"data": {}, "extensions": {"cost": {"requestedQueryCost": 72, "actualQueryCost": 10,
               "throttleStatus": {"maximumAvailable": 2000.0, "currentlyAvailable": 1990, "restoreRate": 100.0}}}}, "query{x}")
    s = st.stand()
    if not (s["geschaetzt"] and s["geschaetzt"] >= 1989): f.append(f"Messung ersetzt Schaetzung nicht: {s}")
    if json.load(open(st.ZUSTAND))["kosten"].get(st.abfrage_hash("query{x}")) != 72: f.append("Kosten je Abfrage nicht gemerkt")
    if s.get("gedrosselt") != 1: f.append(f"Drossel-Zaehler {s.get('gedrosselt')} statt 1")
    print("koeder:", "OK" if not f else f); return 1 if f else 0


def teil_node(modul_dir):
    st = _laden(modul_dir)
    f = []
    _zustand(st, avail=2000, max=2000, rate=1)
    js = os.path.join(os.path.dirname(st.ZUSTAND), "probe_node.mjs")
    open(js, "w").write(
        f"import {{ takt, melden }} from {json.dumps('file://' + os.path.join(modul_dir, 'shopify_takt.mjs'))};\n"
        "const w = await takt('query{n}', {kosten: 300});\n"
        f"const m = await melden({json.dumps(KOEDER)}, 'query{{n}}');\n"
        "console.log(JSON.stringify({w, m}));\n")
    r = subprocess.run(["/opt/node22/bin/node", js], capture_output=True, text=True, timeout=60)
    try:
        aus = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        print("node: Ausgabe unlesbar", r.stdout, r.stderr); return 1
    z = json.load(open(st.ZUSTAND))
    if aus["w"] != 0: f.append(f"Node-Reservierung bei vollem Eimer wartet {aus['w']}")
    if z.get("reserviert") != 1: f.append(f"Node-Buchung nicht im gemeinsamen Zustand (reserviert={z.get('reserviert')})")
    if not aus["m"] > 0 or z.get("avail") != 0: f.append(f"Node-melden(THROTTLED) wirkt nicht: m={aus['m']} avail={z.get('avail')}")
    print("node:", "OK" if not f else f); return 1 if f else 0


def teil_ausgelistet(modul_dir):
    """modul_dir enthaelt shopify_takt.py; AUSGELISTET_DIR die zu pruefende cj_ausgelistet_sichtbar.py."""
    sys.path.insert(0, HIER)
    sys.path.insert(0, modul_dir)
    sys.path.insert(0, os.environ["AUSGELISTET_DIR"])
    import cj_ausgelistet_sichtbar as m
    antworten = [json.dumps(KOEDER)] * 7 + [json.dumps({"data": {"product": {"status": "ACTIVE"}}})]
    aufrufe = []
    def urlopen(req, timeout=None):
        aufrufe.append(1)
        return io.BytesIO(antworten.pop(0).encode())
    m.urllib.request.urlopen = urlopen
    m.time.sleep = lambda s: None
    os.environ["SHOPIFY_ADMIN_TOKEN"] = "test"
    try:
        d = m.gql('query($id:ID!){product(id:$id){status}}', {"id": "gid://shopify/Product/1"})
    except SystemExit as e:
        print("ausgelistet: ROT — stirbt an Drossel:", e); return 1
    f = []
    if (d.get("product") or {}).get("status") != "ACTIVE": f.append(f"falsche Daten {d}")
    if len(aufrufe) != 8: f.append(f"{len(aufrufe)} Aufrufe statt 8")
    import shopify_takt as st
    s = st.stand()
    if s.get("gedrosselt") != 7: f.append(f"Drosseln nicht an den gemeinsamen Eimer gemeldet ({s})")
    if s.get("reserviert", 0) < 7: f.append(f"vor jedem Aufruf keine Reservierung ({s})")   # 1. Aufruf: nie gemessen -> keine Buchung
    print("ausgelistet:", "OK" if not f else f); return 1 if f else 0


def teil_runner(modul_dir):
    sh = open(os.environ["RUNNER"]).read()
    f = []
    for schritt in ("strip_supplier_leaks.mjs", "kollektion_prompttext_fix.py --pruefen", "bewertungsfotos_saeubern.py --scharf"):
        i = sh.find(schritt)
        i = sh.rfind("\n", 0, i)   # Zeilenanfang des Schritts
        davor = sh[:i].rstrip().splitlines()[-1].strip() if i > 0 else ""
        if davor != "takt_warten": f.append(f"vor «{schritt}» steht kein takt_warten (sondern «{davor}»)")
    if "shopify_takt.py --warten" not in sh: f.append("takt_warten ruft shopify_takt.py --warten nicht")
    if "flock -n 9" not in sh or "sleep 7200 9>&-" not in sh: f.append("Einzel-Sperre/9>&- entfernt")
    st = _laden(modul_dir)
    _zustand(st, avail=1900, max=2000, rate=100)
    t = time.time(); st.warten(1000, 5)
    if time.time() - t > 0.5: f.append("--warten blockiert bei vollem Eimer")
    _zustand(st, avail=800, max=2000, rate=1000)
    t = time.time(); st.warten(1000, 5); dt = time.time() - t
    if not 0.1 <= dt <= 1.5: f.append(f"--warten bei Eimer 800/Ziel 1000/rate 1000 wartet {dt:.2f} s statt ~0.3")
    print("runner:", "OK" if not f else f); return 1 if f else 0


TEILE = {"konkurrenz": teil_konkurrenz, "vorrang": teil_vorrang, "koeder": teil_koeder, "node": teil_node,
         "ausgelistet": teil_ausgelistet, "runner": teil_runner}


# ---------------------------------------------------------------- Ablauf (Eltern)
def _kopie(tmp, name, ersetzen=None):
    d = os.path.join(tmp, name); os.makedirs(d, exist_ok=True)
    for f in ("shopify_takt.py", "shopify_takt.mjs"):
        shutil.copy(os.path.join(HIER, f), d)
    a = os.path.join(d, "ausgelistet"); os.makedirs(a, exist_ok=True)
    shutil.copy(os.path.join(HIER, "cj_ausgelistet_sichtbar.py"), a)
    shutil.copy(os.path.join(HIER, "website_hygiene_runner.sh"), d)
    for datei, alt, neu in (ersetzen or []):
        p = os.path.join(d, datei) if datei != "cj_ausgelistet_sichtbar.py" else os.path.join(a, datei)
        s = open(p).read()
        assert s.count(alt) >= 1, f"Mutation greift nicht: {datei}: {alt[:60]}"
        open(p, "w").write(s.replace(alt, neu))
    return d


def _lauf(d, teil):
    zdir = tempfile.mkdtemp(prefix="zustand_", dir=d)
    env = dict(os.environ, SHOPIFY_TAKT_DIR=zdir, SHOPIFY_TAKT_BODEN="600", SHOPIFY_TAKT_VORRANG_BODEN="1200",
               SHOPIFY_TAKT_DECKEL="30", AUSGELISTET_DIR=os.path.join(d, "ausgelistet"),
               RUNNER=os.path.join(d, "website_hygiene_runner.sh"))
    for k in ("SHOPIFY_VORRANG", "SHOPIFY_TAKT_AUS", "SHOPIFY_TAKT_TEST_PAUSE", "EIMER_ZIEL"):
        env.pop(k, None)
    r = subprocess.run([sys.executable, __file__, "--teil", teil, "--modul", d], env=env, capture_output=True, text=True, timeout=180)
    zeilen = r.stdout.strip().splitlines() or r.stderr.strip().splitlines() or ["(keine Ausgabe)"]
    return r.returncode, zeilen[-1]


def main():
    tmp = tempfile.mkdtemp(prefix="shopify_takt_test_")
    rot = 0
    try:
        echt = _kopie(tmp, "echt")
        print("== Echte Dateien (Kopie unter", tmp, ") ==")
        for t in TEILE:
            rc, z = _lauf(echt, t)
            print(f"  [{'gruen' if rc == 0 else 'ROT'}] {z}")
            rot += rc != 0
        MUT = [
            ("ohne flock-Sperre", "konkurrenz", [("shopify_takt.py", "fcntl.flock(self.f, fcntl.LOCK_EX)", "pass")]),
            ("Vorrang-Boden 0 ausgebaut", "vorrang", [("shopify_takt.py", "boden = 0.0 if vr else", "boden = BODEN if vr else")]),
            ("frische Vorrang-Datei ignoriert", "vorrang", [("shopify_takt.py", "(VORRANG_BODEN if _vorrang_frisch(jetzt) else BODEN)", "BODEN")]),
            ("THROTTLED ohne cost ignoriert", "koeder", [("shopify_takt.py", 'z["avail"], z["t"] = 0.0, jetzt', "pass")]),
            ("Node ohne Buchfuehrung", "node", [("shopify_takt.mjs", "return cli(a);\n}", "return 0;\n}")]),
            ("ausgelistet: Drossel zaehlt wieder als Fehlversuch", "ausgelistet",
             [("cj_ausgelistet_sichtbar.py", "fehler < 5 and drossel < GQL_GEDULD", "fehler + drossel < 5")]),
            ("ausgelistet: kein takt vor dem Aufruf", "ausgelistet", [("cj_ausgelistet_sichtbar.py", "_st.takt(q)", "pass")]),
            ("Runner: takt_warten vor prompttext fehlt", "runner",
             [("website_hygiene_runner.sh", "  takt_warten\n  python3 automation/kollektion_prompttext_fix.py", "  python3 automation/kollektion_prompttext_fix.py")]),
        ]
        print("== Mutationsproben (muessen ROT sein) ==")
        for i, (name, teil, ers) in enumerate(MUT):
            d = _kopie(tmp, f"mut{i}", ers)
            rc, z = _lauf(d, teil)
            ok = rc != 0
            print(f"  [{'rot wie erwartet' if ok else 'FEHLER: bleibt gruen'}] {name}: {z}")
            rot += not ok
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"ERGEBNIS: {'ALLES GRUEN' if rot == 0 else f'{rot} FEHLER'}")
    return 1 if rot else 0


if __name__ == "__main__":
    if "--teil" in sys.argv:
        a = sys.argv
        sys.exit(TEILE[a[a.index("--teil") + 1]](a[a.index("--modul") + 1]))
    sys.exit(main())
