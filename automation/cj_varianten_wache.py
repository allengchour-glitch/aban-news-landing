#!/usr/bin/env python3
"""cj_varianten_wache.py — Ghost-Sale-Schutz auf VARIANTEN-Ebene (21.09.2026).

ANLASS: Trainingsanzug CJWL2960714 — CJ hat die Farbe «Blau» (8 Varianten) gestrichen, das
Produkt lebt mit 32 anderen Varianten. `cj_verfuegbarkeit.py` fragt je Produkt EINE SKU (die
erste) und sah deshalb nur «Variante weg, Produkt da» — die 8 blauen Varianten standen mit
inventoryQuantity 0 + inventoryPolicy CONTINUE weiter kaufbar im Shop. Gemessen: 18'787
aktive CJ-Produkte sind mehrvariantig (~420k Varianten). Jede davon kann so eine Klasse tragen.

WAS ER TUT: je mehrvariantigem CJ-Produkt EINE CJ-Anfrage (productSku bzw. pid → ALLE lebenden
Varianten) und Vergleich mit den Shop-Varianten. Shop-Variante, die CJ nicht mehr fuehrt und
noch CONTINUE ist → inventoryPolicy DENY (zeigt «ausverkauft», nichts wird geloescht, jederzeit
umkehrbar). Fehlen ALLE Shop-Varianten bei CJ, ist das kein Befund, sondern ein Verdacht auf
falsche SKU-Ableitung → «unklar», nichts anfassen (Lehre 09.08./21.09.: ein «not found» aus der
falschen Anfrage beweist nichts). Produkt ganz weg (1602002) → bleibt `cj_verfuegbarkeit` ueberlassen.

KANARIENVOGEL: vor dem Lauf muss CJWL2960714 mit ≥30 Varianten antworten, sonst Abbruch — sonst
wuerde eine gedrosselte/kaputte CJ-Antwort «alle Varianten weg» fuer alles melden.

Ledger: dropship/_cj_varianten_wache.txt (pid, ts, ergebnis) — Wiedervorlage nach RECHECK_TAGE.
Env: LIMIT (Produkte je Lauf, Std. 300), DRY=1 (nur messen), RECHECK_TAGE (Std. 30).
"""
import os, sys, re, json, time, fcntl, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cj_takt import takt, frei   # EIN Takt fuer alle CJ-Verbraucher (21.09.)
import cj_sku                    # 20.10.2026: EINE Quelle fuer CJ-SKU-Formen

# ⚠️ Der Aufseher startet die /tmp-KOPIE (`python3 /tmp/cj_varianten_wache.py`); ein aus
# __file__ abgeleitetes REPO waere dann «/» — gemessen beim ersten Lauf: FileNotFoundError auf
# das Ledger. Fester Pfad, wie bei den anderen Reinigern.
REPO = os.environ.get("REPO", "/home/user/aban-news-landing")
os.chdir(REPO)
LEDGER = "dropship/_cj_varianten_wache.txt"
EXPORT = "/tmp/export.jsonl"
OPTS = "/tmp/opts_frisch.jsonl"
KANARIE = ("CJWL2960714", 30)
DRY = os.environ.get("DRY") == "1"
LIMIT = int(os.environ.get("LIMIT", "1500"))  # 21.09.: mit CJ-Takt ~1.8 s je Produkt → 600 = 18 min gemessen; 1500 ≈ 45 min, Punkte reichlich (63k frei)
RECHECK_S = int(os.environ.get("RECHECK_TAGE", "30")) * 86400
SHOP = "au3j0y-hq.myshopify.com"
TOKPFAD = "/tmp/cj_shop_token.txt"


def _nur_einmal():
    """flock auf FESTEM Pfad: /tmp-Kopie (Aufseher) und Repo-Fassung sind DERSELBE Waechter."""
    fd = os.open("/tmp/cj_varianten_wache.lock", os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("laeuft schon (Sperre /tmp/cj_varianten_wache.lock) — Ende"); sys.exit(0)
    globals()["_LOCK_FD"] = fd


def _cj_token():
    for p in ("/tmp/cj_token.json",):
        try:
            d = json.load(open(p)); t = d.get("accessToken") or d.get("token") or d.get("data", {}).get("accessToken")
            if t: return t
        except Exception: pass
    for p in ("/tmp/cj_creds.env",):
        try:
            for l in open(p):
                if l.startswith("CJ_TOKEN=") or l.startswith("export CJ_TOKEN="):
                    return l.split("=", 1)[1].strip().strip('"')
        except Exception: pass
    print("CJ-Token fehlt (/tmp/cj_token.json) — NICHT MESSBAR"); sys.exit(2)


CJTOK = _cj_token()


def cj(path):
    a = ["curl", "-s", "--max-time", "40", "-H", "CJ-Access-Token: " + CJTOK,
         "https://developers.cjdropshipping.com" + path]
    for att in range(5):
        takt()                                   # prozessuebergreifend 1 Anfrage/s
        out = subprocess.run(a, capture_output=True, text=True).stdout
        frei()
        try: d = json.loads(out)
        except Exception:
            time.sleep(2); continue
        if str(d.get("code")) in ("1600200", "1600201"):
            time.sleep(1.2); continue            # mit Takt selten; kurz statt 8/16/24 s
        return d
    # 22.09.: kein stilles None — der Aufrufer bekommt den Grund als Antwort (Regel «stille-null»)
    return {"code": "netz", "message": "keine lesbare CJ-Antwort nach 5 Versuchen (Netz/Drossel)", "data": None}


def gql(q, v=None):
    tok = open(TOKPFAD).read().strip()
    a = ["curl", "-s", "--max-time", "60", "-X", "POST", f"https://{SHOP}/admin/api/2026-01/graphql.json",
         "-H", "X-Shopify-Access-Token: " + tok, "-H", "Content-Type: application/json",
         "-d", json.dumps({"query": q, "variables": v or {}})]
    drossel = 0; versuche = 0; grund = ""
    while versuche < 4:
        out = subprocess.run(a, capture_output=True, text=True).stdout
        try: d = json.loads(out)
        except Exception:
            grund = "kein JSON: " + out[:80]; versuche += 1; time.sleep(3); continue
        errs = d.get("errors")
        if errs:
            grund = "[API] " + str(errs[0].get("message"))[:120]
            if "THROTTLED" in grund.upper():
                drossel += 1; wartezeit = 12.0
                try:
                    k = (d.get("extensions") or {}).get("cost") or {}; t = k.get("throttleStatus") or {}
                    fehlt = max(float(k.get("requestedQueryCost") or 0), 600.0) - float(t.get("currentlyAvailable") or 0)
                    rate = float(t.get("restoreRate") or 0)
                    if fehlt > 0 and rate > 0: wartezeit = min(30.0, fehlt / rate + 0.5)
                except Exception: pass
                time.sleep(wartezeit)
                if drossel < 12: continue
                grund = "12x gedrosselt (Eimer dauerhaft leer): " + grund; break
            versuche += 1; time.sleep(3); continue
        return d
    raise RuntimeError(f"Shopify antwortet nicht ({versuche} Versuche). Letzter Grund: {grund}")


_CJ_NAMEN = {}


def _norm(x):
    return re.sub(r'[^a-z0-9]', '', (x or '').lower())


def cj_varianten(sku):
    """-> (set lebender CJ-Varianten-SKUs, grund) — grund gesetzt = unklar/weg, Set leer."""
    s = (sku or "").strip(); kern = re.sub(r'^CJ-', '', s, flags=re.I)
    if re.fullmatch(r'[0-9]{10,}', kern):
        d = cj(f"/api2.0/v1/product/variant/query?pid={kern}")
        if d is None or str(d.get("code")) == "netz": return set(), "keine CJ-Antwort"
        if str(d.get("code")) == "16900500": return set(), "PUNKTE-LEER: " + str(d.get("message"))[:70]
        if str(d.get("code")) == "200" and isinstance(d.get("data"), list):
            return {v.get("variantSku") for v in d["data"] if v.get("variantSku")}, ""
        return set(), f"pid-Abfrage Code {d.get('code')}"
    m = re.match(r'([A-Za-z]{2,8}\d{5,}[A-Za-z]{0,3})', kern)
    if not m: return set(), f"SKU-Form nicht pruefbar: {s[:30]!r}"
    kern = m.group(1)
    # 21.09. (2. Lauf): Formen OHNE Buchstaben-Suffix («CJZJ25718660001») fielen als 1602001 durch —
    # gemessen ist die Produkt-SKU dort ebenfalls «minus vier Zeichen» (CJZJ2571866 → 200, 8 Varianten),
    # und variantSku=<voll> liefert dasselbe Produkt. Reihenfolge: variantSku, dann productSku-Formen.
    if re.search(r'\d{2}[A-Za-z]{2}$', kern):
        versuche = [("productSku", kern[:-4]), ("variantSku", kern)]
    else:
        versuche = [("variantSku", kern), ("productSku", kern[:-4] if len(re.sub(r'\D', '', kern)) >= 11 else kern), ("productSku", kern)]
    d = None; code = ""
    for art, wert in versuche:
        d = cj(f"/api2.0/v1/product/query?{art}={wert}")
        if d is None or str(d.get("code")) == "netz": return set(), "keine CJ-Antwort"
        code = str(d.get("code"))
        if code == "16900500": return set(), "PUNKTE-LEER: " + str(d.get("message"))[:70]
        if code != "1602001": break
    if code == "1602002": return set(), "PRODUKT-WEG (1602002) — cj_verfuegbarkeit zustaendig"
    if code != "200": return set(), f"CJ-Code {code}: {str(d.get('message'))[:50]}"
    vs = ((d.get("data") or {}).get("variants") or [])
    if not vs: return set(), "200 ohne Varianten"
    global _CJ_NAMEN
    # variantKey ist der reine Variantenname («English PackagingGray»), variantNameEn traegt den
    # Produktnamen davor — gemessen am Handsauger; beide Formen werden zum Abgleich angeboten.
    _CJ_NAMEN = {v.get("variantSku"): [v.get("variantKey") or "", v.get("variantNameEn") or ""] for v in vs if v.get("variantSku")}
    return {v.get("variantSku") for v in vs if v.get("variantSku")}, ""


def kandidaten(done):
    tags = {}
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 36 * 3600:
        print("Export fehlt/zu alt (/tmp/export.jsonl) — NICHT MESSBAR"); sys.exit(2)
    for l in open(EXPORT):
        try: p = json.loads(l)
        except Exception: continue
        if p.get("status") == "ACTIVE" and any(t == "cj-real" or t.startswith("cj-real") for t in (p.get("tags") or [])):
            tags[p["id"]] = 1
    out = []
    for l in open(OPTS):
        try: o = json.loads(l)
        except Exception: continue
        pid = o.get("id")
        if pid not in tags or pid in done: continue
        k = 1
        for op in o.get("options") or []: k *= max(1, len(op.get("optionValues") or []))
        if k > 1: out.append(pid)
    return out


def _roh(sku): return re.sub(r'^CJ-', '', sku or '', flags=re.I)


def _kern(sku):
    k = _roh(sku); m = re.match(r'([A-Za-z]{2,8}\d{5,}[A-Za-z]{0,3})', k)
    return m.group(1) if m else k


def vorhanden(sku, live, live_kern):
    """Steht diese Shop-SKU unter den lebenden CJ-Varianten? Roh trifft, sonst der Kern (Altform «…01AZ»).
    20.10.2026: Bei der Form MIT Optionsanhang («CJYDQXHB00011-BROWN-39», cj_sku-Form variante-b) IST der Anhang die Variante — der Kern
    ist dort der gemeinsame Stamm und trifft, sobald IRGENDEINE Variante lebt: eine bei CJ entfernte Variante galt als vorhanden und
    blieb kaufbar (Ghost-Sale). Hier zaehlt nur die ganze SKU, ohne Gross-/Kleinschreibung und Randleerzeichen."""
    r = _roh(sku)
    if r in live:
        return True
    if cj_sku.form(sku) == "variante-b":
        return r.strip().upper() in {(x or "").strip().upper() for x in live}
    return _kern(sku) in live_kern


def kern_zaehler(vs):
    """Wie oft kommt jeder Kern vor? Optionsanhang-SKUs teilen den Stamm BEABSICHTIGT und zaehlen nicht als «doppelter Kern»."""
    from collections import Counter
    return Counter(_kern(v["sku"]) for v in vs if cj_sku.form(v["sku"]) != "variante-b")


AB_PREIS_LOG = "dropship/_ab_preis_kippt.tsv"
AB_PREIS_FAKTOR = 1.2


def ab_preis_kippt(vs, gesperrt_ids):
    """17.12.2026 (TOP-SEITEN-OHNE-WARENKORB-1712, M22-Drohne): sperrt die Wache die GUENSTIGSTE Variante, wirbt das Produkt
    weiter mit ihr («ab 54.90», «4K oder 6K» in Titel/SEO/Text, Hauptbild), kaufbar ist aber erst 89.90. Rueckgabe
    (ab_alle, ab_kaufbar) wenn ab_kaufbar > AB_PREIS_FAKTOR × ab_alle, sonst None. Schreibt nichts — nur Meldung."""
    def pr(v):
        try: return float(v.get("price"))
        except (TypeError, ValueError): return None
    alle = [pr(v) for v in vs if pr(v) is not None]
    kauf = [pr(v) for v in vs if pr(v) is not None and v.get("availableForSale") and v.get("id") not in gesperrt_ids]
    if not alle or not kauf: return None
    a, k = min(alle), min(kauf)
    return (a, k) if k > a * AB_PREIS_FAKTOR else None


def ab_preis_eintragen(pid, titel, kipp, pfad=None):
    """17.12.2026: je Produkt-ID hoechstens EINE «offen»-Zeile. Die Wache sieht dieselben fehlenden Varianten bei jedem Durchlauf
    wieder; ohne diese Sperre haette sie dieselbe Zeile alle paar Stunden erneut angehaengt. Erledigt/zu (andere Status)
    blockiert nur bei GLEICHEN Preisen (ab_alle, ab_kaufbar) — kippt es spaeter anders, kommt wieder eine offen-Zeile.
    Rueckgabe True = geschrieben."""
    pfad = pfad or AB_PREIS_LOG
    try:
        with open(pfad) as fh:
            for z in fh:
                t = z.rstrip("\n").split("\t")
                if len(t) >= 6 and t[1] == str(pid) and (t[5] == "offen" or (t[3], t[4]) == (f"{kipp[0]:.2f}", f"{kipp[1]:.2f}")):
                    return False   # schon offen, oder genau diese Lage schon von Hand erledigt
    except FileNotFoundError:
        pass
    with open(pfad, "a") as al:
        al.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{pid}\t{(titel or '')[:80]}\t{kipp[0]:.2f}\t{kipp[1]:.2f}\toffen\n")
    return True


def selbsttest():
    f = []
    def ok(n, b): f.append((n, bool(b)))
    ls = lambda *a: {x for x in a}
    sk = lambda t: {"sku": t}
    live = ls("CJYDQXHB00011-BROWN-39", "CJYDQXHB00011-RED-39")
    lk = {_kern(x) for x in live}
    ok("Optionsanhang: entfernte Variante BROWN-40 fehlt", not vorhanden("CJYDQXHB00011-BROWN-40", live, lk))
    ok("Optionsanhang: lebende Variante bleibt vorhanden", vorhanden("CJYDQXHB00011-BROWN-39", live, lk) and vorhanden("CJ-CJYDQXHB00011-RED-39", live, lk))
    ok("Optionsanhang: Gross-/Kleinschreibung egal", vorhanden("CJYDQXHB00011-BROWN-39", ls("CJYDQXHB00011-Brown-39"), {"CJYDQXHB00011"}))
    ok("Optionsanhang mit Leerzeichen", vorhanden("CJXFJTDS00043-FILTER ELEMENT", ls("CJXFJTDS00043-Filter element"), {"CJXFJTDS00043"}))
    live2 = ls("CJYD292660001AZ", "CJYD292660002BY")
    lk2 = {_kern(x) for x in live2}
    ok("Altform: Kern trifft weiter (Name hinter der SKU)", vorhanden("CJ-CJYD292660001AZ-English PackagingGray", live2, lk2))
    ok("Altform: fehlende Variante fehlt weiter", not vorhanden("CJ-CJYD292660003CX", live2, lk2))
    ok("kern_zaehler: Optionsanhang-Stamm zaehlt nicht", not kern_zaehler([sk("CJYDQXHB00011-BROWN-39"), sk("CJYDQXHB00011-RED-39")]))
    ok("kern_zaehler: Altform-Doppel zaehlt weiter", kern_zaehler([sk("CJ-CJYD292660001AZ"), sk("CJ-CJYD292660001AZ-Rot")])["CJYD292660001AZ"] == 2)
    vv = [{"id": "a", "price": "54.90", "availableForSale": True}, {"id": "b", "price": "89.90", "availableForSale": True}]
    ok("ab_preis_kippt: guenstigste gesperrt → Meldung", ab_preis_kippt(vv, {"a"}) == (54.9, 89.9))
    ok("ab_preis_kippt: teure gesperrt → keine Meldung", ab_preis_kippt(vv, {"b"}) is None)
    ok("ab_preis_kippt: alles gesperrt → keine Meldung (Produkt-weg-Fall)", ab_preis_kippt(vv, {"a", "b"}) is None)
    ok("ab_preis_kippt: knapp (<20 %) → keine Meldung", ab_preis_kippt([{"id": "a", "price": "50", "availableForSale": False}, {"id": "b", "price": "55", "availableForSale": True}], set()) is None)
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        lp = os.path.join(td, "kippt.tsv")
        ok("ab_preis_eintragen: erste Meldung schreibt", ab_preis_eintragen("gid://P/1", "M22", (54.9, 89.9), lp))
        ok("ab_preis_eintragen: zweiter Lauf gleiche ID schreibt NICHT (Dedupe)", not ab_preis_eintragen("gid://P/1", "M22", (54.9, 89.9), lp))
        ok("ab_preis_eintragen: andere ID schreibt", ab_preis_eintragen("gid://P/2", "X", (10.0, 20.0), lp))
        roh = open(lp).read()
        open(lp, "w").write(roh.replace("gid://P/1\tM22\t54.90\t89.90\toffen", "gid://P/1\tM22\t54.90\t89.90\terledigt"))
        ok("ab_preis_eintragen: «erledigt» mit gleichen Preisen blockiert", not ab_preis_eintragen("gid://P/1", "M22", (54.9, 89.9), lp))
        ok("ab_preis_eintragen: nach «erledigt» neue Lage → wieder «offen»", ab_preis_eintragen("gid://P/1", "M22", (54.9, 99.9), lp))
        ok("ab_preis_eintragen: 3 Zeilen, davon 2 offen", len(open(lp).readlines()) == 3 and sum(1 for z in open(lp) if z.rstrip().endswith("\toffen")) == 2)
    for n, b in f:
        print(("  OK   " if b else "  FEHL ") + n)
    return 0 if all(b for _, b in f) else 1


def main():
    _nur_einmal()
    k = cj(f"/api2.0/v1/product/query?productSku={KANARIE[0]}") or {}
    nk = len(((k.get("data") or {}).get("variants") or []))
    if str(k.get("code")) != "200" or nk < KANARIE[1]:
        print(f"KANARIENVOGEL ROT: {KANARIE[0]} → {k.get('code')} / {nk} Varianten — Abbruch, kein Urteil"); sys.exit(2)
    done = {}; weg_pids = set()
    if os.path.exists(LEDGER):
        for l in open(LEDGER):
            t = l.rstrip("\n").split("\t")
            if len(t) > 2 and t[2] == "produkt-weg": weg_pids.add(t[0])   # schon gedraftet: nicht erneut
            if len(t) >= 2:
                if len(t) > 2 and (t[2] == "unklar" or (len(t) > 3 and "wuerde-" in t[3])):
                    continue                     # unklar = offen: jeder Lauf fragt neu (wenige Faelle, 2 s je Produkt)
                try: done[t[0]] = float(t[1])
                except ValueError: pass
    jetzt = time.time()
    # Fassungswechsel 21.09. 16:10 UTC: Doppel-SKU-Erkennung und roh-oder-Kern-Vergleich sind neu —
    # alles, was davor «ok» war, wurde ohne diese Fragen geprueft und ist wieder faellig.
    FASSUNG_TS = 1790003397
    frisch = {p for p, ts in done.items() if jetzt - ts < RECHECK_S and (ts >= FASSUNG_TS or p in weg_pids)}
    kand = kandidaten(frisch)
    if os.environ.get("NUR_PID"):          # Gegenprobe: ein bekannter Fall muss ein «1» ergeben
        kand = [os.environ["NUR_PID"]]
    print(f"Start | Ledger {len(done)} (frisch {len(frisch)}) | Kandidaten {len(kand)} | LIMIT {LIMIT} | DRY={DRY}", flush=True)
    class _Nix:
        def write(self, *_): pass
        def flush(self): pass
    fl = _Nix() if DRY else open(LEDGER, "a")   # DRY = Messung, kein Fortschritt: nichts ins Ledger
    n = deny = unklar = weg = 0
    arbeit = kand[:LIMIT]; produkte = {}
    # Shopify in 50er-Buendeln (nodes(ids:)) statt einer Abfrage je Produkt: 0,5 s → ~0,01 s je Produkt
    for i in range(0, len(arbeit), 50):
        try:
            d = gql('query($ids:[ID!]!){nodes(ids:$ids){... on Product{id title status variants(first:250){nodes{id sku title price inventoryPolicy availableForSale}}}}}', {"ids": arbeit[i:i+50]})
        except RuntimeError as e:
            print("ABBRUCH (Shopify):", e); break
        for p in (d.get("data") or {}).get("nodes") or []:
            if p and p.get("id"): produkte[p["id"]] = p
    for pid in arbeit:
        n += 1
        p = produkte.get(pid) or {}
        if p and p.get("status") != "ACTIVE":
            fl.write(f"{pid}\t{jetzt:.0f}\tnicht-aktiv\t{p.get('status')}\n"); fl.flush(); continue   # Export war aelter als der Draft
        vs = [v for v in ((p.get("variants") or {}).get("nodes") or []) if re.match(r'CJ-?', v.get("sku") or "", re.I)]
        if len(vs) < 2:
            fl.write(f"{pid}\t{jetzt:.0f}\tkeine-cj-mehrvarianten\n"); fl.flush(); continue
        live, grund = cj_varianten(vs[0]["sku"])
        # 23.09. 22:55 UTC (gemessen: 2'095 Fehlversuche in 21 min bei «Used today: 123'710, Remaining: 0»):
        # ein leerer CJ-Punkte-Eimer ist ein Zustand des KONTOS, nicht des Produkts. Weiterzufragen kostet
        # nur den gemeinsamen Takt (den auch der Bestell-Runner braucht) und schreibt «unklar» in Serie.
        # Deshalb: Lauf beenden, nichts ins Ledger, Exit 3 — der Aufseher startet ihn am naechsten Tag neu.
        if grund.startswith("PUNKTE-LEER"):
            print(f"PAUSE: CJ-Punkte-Eimer leer ({grund[13:]}) — Lauf beendet nach {n-1} Produkten, nichts geschrieben", flush=True)
            fl.flush(); sys.exit(3)
        if grund.startswith("PRODUKT-WEG"):
            # Gemessen 21.09.: 1602002 nennt die pid des einst existierenden Produkts, Garbage-SKUs
            # geben 1602001 — die Absage ist also eine Aussage ueber DIESES Produkt. Ein Produkt,
            # das CJ nicht mehr fuehrt und ACTIVE ist, ist ein Ghost-Sale (Klasse #1006/#1008/#1009);
            # cj_verfuegbarkeit fragt einmal geprueft nie wieder (Ledger anhaengend, datumslos),
            # deshalb wird hier gedraftet — gleiche Tag- und Ledger-Konvention, damit er nicht
            # erneut fragt.
            weg += 1
            if not DRY:
                r1 = gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}', {"i": {"id": pid, "status": "DRAFT"}})
                r2 = gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": pid, "t": ["cj-nicht-mehr-verfuegbar"]})
                e = ((r1.get("data") or {}).get("productUpdate") or {}).get("userErrors") or ((r2.get("data") or {}).get("tagsAdd") or {}).get("userErrors")
                if e:
                    print(f"  FEHLER Draft {pid}: {e}", flush=True); unklar += 1
                    fl.write(f"{pid}\t{jetzt:.0f}\tunklar\tDraft-Fehler {str(e)[:60]}\n"); fl.flush(); continue
                open("dropship/_cj_verfuegbarkeit.txt", "a").write(f"{pid}\tbei-cj-weg\t{vs[0]['sku']}\tvia-varianten-wache-{time.strftime('%Y-%m-%d')}\n")
            fl.write(f"{pid}\t{jetzt:.0f}\tprodukt-weg\t{'wuerde-draften' if DRY else 'gedraftet'} ({vs[0]['sku']})\n"); fl.flush()
            print(f"  {'DRY ' if DRY else ''}⛔ PRODUKT WEG: {p.get('title','')[:45]} [{vs[0]['sku']}] → {'wuerde draften' if DRY else 'DRAFT'}", flush=True); continue
        if grund:
            unklar += 1
            fl.write(f"{pid}\t{jetzt:.0f}\tunklar\t{grund}\n"); fl.flush()
            print(f"  ❔ {p.get('title','')[:45]} — {grund}", flush=True); continue
        # Shop-SKUs tragen teils den Variantennamen angehaengt («CJ-CJYD292660001AZ-English
        # PackagingGray», gemessen 21.09. am Akku-Handsauger) — verglichen wird der fuehrende
        # SKU-Block, sonst «fehlen» alle und der Verdachts-Zweig unten greift zu Unrecht.
        # 2. Lauf: CJs eigene variantSku traegt teils den Namen («CJXFJTDS00043-Filter element») —
        # dann stimmt die ROHE Shop-SKU, nicht der Kern. Vorhanden = roh ODER Kern trifft.
        live_kern = {_kern(x) for x in live}
        fehlend = [v for v in vs if not vorhanden(v["sku"], live, live_kern)]
        # DOPPELTER KERN (Handsauger, 21.09.): zwei Shop-Varianten tragen dieselbe CJ-SKU «…01AZ»,
        # CJ fuehrt 01AZ und 02BY. Die zweite bestellt beim Lieferanten die FALSCHE Farbe — ein
        # Ghost-Sale mit Lieferung. Reparatur nur bei eindeutigem Namens-Treffer bei CJ, sonst unklar.
        kerne = kern_zaehler(vs)
        # nur echte Doppel: gleicher Kern UND die rohe Shop-SKU ist selbst keine lebende CJ-SKU
        # (Wasserhahnfilter: «…00043-Filter element» / «…00043-Sliver» teilen den Kern und sind beide echt)
        doppelt = [v for v in vs if kerne[_kern(v["sku"])] > 1 and _roh(v["sku"]) not in live]
        if doppelt:
            namen = {}
            for sku, nms in _CJ_NAMEN.items():
                for nm in nms:
                    if nm: namen.setdefault(_norm(nm), sku)
            korr = []; offen = []
            for v in doppelt:
                such = [_norm(v["title"]), _norm(_roh(v["sku"])[len(_kern(v["sku"])):])]
                ziel = next((namen[x] for x in such if x and x in namen), None)
                if ziel and _roh(v["sku"]) != ziel and _kern(v["sku"]) != ziel: korr.append((v, ziel))
                elif not ziel: offen.append(v)
            if offen or not korr:
                unklar += 1
                fl.write(f"{pid}\t{jetzt:.0f}\tunklar\tSKU-DOPPELT: {len(doppelt)} Shop-Varianten teilen einen CJ-Kern, {len(offen)} ohne Namens-Treffer bei CJ\n"); fl.flush()
                print(f"  ❔ {p.get('title','')[:45]} — SKU-DOPPELT ({len(doppelt)}), {len(offen)} ohne Namens-Treffer", flush=True); continue
            if not DRY:
                r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}',
                        {"p": pid, "v": [{"id": v["id"], "inventoryItem": {"sku": "CJ-" + ziel}} for v, ziel in korr]})
                e = ((r.get("data") or {}).get("productVariantsBulkUpdate") or {}).get("userErrors")
                if e:
                    print(f"  FEHLER SKU-Korrektur {pid}: {e}", flush=True); unklar += 1
                    fl.write(f"{pid}\t{jetzt:.0f}\tunklar\tSKU-Korrektur-Fehler {str(e)[:60]}\n"); fl.flush(); continue
            fl.write(f"{pid}\t{jetzt:.0f}\tok\tSKU-korrigiert {len(korr)}: " + "; ".join(f"{v['title']}→{z}" for v, z in korr) + ("" if not DRY else " (DRY)") + "\n"); fl.flush()
            print(f"  {'DRY ' if DRY else ''}🔧 {p.get('title','')[:45]}: {len(korr)} Varianten-SKU per CJ-Name korrigiert: " + "; ".join(f"{v['title']}→{z}" for v, z in korr), flush=True)
            continue
        if len(fehlend) == len(vs):
            unklar += 1
            fl.write(f"{pid}\t{jetzt:.0f}\tunklar\tALLE {len(vs)} Shop-SKUs fehlen bei CJ ({len(live)} lebend) — Ableitung pruefen\n"); fl.flush()
            print(f"  ❔ {p.get('title','')[:45]} — alle {len(vs)} Shop-SKUs fehlen bei CJ ({len(live)} lebend): Ableitung?", flush=True); continue
        # 06.10.2026: nach KAUFBARKEIT, nicht nach Policy. CJ-Ware steht ab Import auf DENY + tracked:false und ist trotzdem
        # kaufbar — «nur CONTINUE sperren» liess genau diese fehlenden Varianten liegen, und ein reines DENY sperrte nichts
        # (177/179 «gesperrte» waren weiter kaufbar). ausverkauft.sperren = tracked + DENY + Menge 0, Rücklesen availableForSale.
        zu_deny = [v for v in fehlend if v.get("availableForSale")]
        if zu_deny and not DRY:
            import ausverkauft
            try:
                ist = ausverkauft.sperren(gql, pid, [v["id"] for v in zu_deny])
                if any(x is not False for x in ist.values()):
                    raise RuntimeError(f"Rücklesen: noch kaufbar {[k for k, x in ist.items() if x is not False][:3]}")
            except Exception as e:
                print(f"  FEHLER {pid}: {e}", flush=True); unklar += 1
                fl.write(f"{pid}\t{jetzt:.0f}\tunklar\tSPERR-Fehler {str(e)[:60]}\n"); fl.flush(); continue
        deny += len(zu_deny)
        fl.write(f"{pid}\t{jetzt:.0f}\tok\t{len(vs)} Shop / {len(live)} CJ / {len(fehlend)} fehlend / {len(zu_deny)} {'wuerde-DENY' if DRY else 'DENY'}\n"); fl.flush()
        kipp = ab_preis_kippt(vs, {v["id"] for v in fehlend}) if fehlend else None
        if kipp:
            print(f"  ⚠️ AB-PREIS: {p.get('title','')[:45]}: guenstigste Variante gesperrt, ab {kipp[0]:.2f} → kaufbar ab {kipp[1]:.2f} — Titel/SEO/Text/Hauptbild pruefen", flush=True)
            if not DRY:
                ab_preis_eintragen(pid, p.get('title', ''), kipp)
        if fehlend:
            print(f"  {'DRY ' if DRY else ''}⛔ {p.get('title','')[:45]}: {len(fehlend)} von {len(vs)} Varianten bei CJ weg → {len(zu_deny)} DENY: {[v['title'] for v in fehlend][:6]}", flush=True)
    print(f"FERTIG: {n} geprüft, {deny} Varianten {'wuerden' if DRY else ''} DENY, {weg} Produkt-weg, {unklar} unklar, Rest {max(0, len(kand)-n)}", flush=True)


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    main()
