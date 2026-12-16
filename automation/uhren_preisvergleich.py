#!/usr/bin/env python3
"""uhren_preisvergleich.py — Uhren mit Besuch, aber ohne Warenkorb, gegen den Marktpreis prüfen (16.12.2026).

ANLASS: `dropship/VERKAUFSKLASSE-1612B.md` — 8 Uhren in den Top-20 Produktseiten (7 T) ohne Warenkorb, Traffic grossteils bezahlt
(Uhren-Test cpc); Rang 1 Automatik-Uhr 15 Sitzungen / 0 Warenkörbe. Frage: Ist unser Preis gegen den Shopping-Vergleich zu hoch?

ABLAUF
  1. Liste: Produkt-Landeseiten der letzten TAGE (14), nur Menschen aus CH/LI, DE+FR+Kollektionspfad je Handle zusammengezählt,
     ≥ MIN_SITZUNGEN (3) Sitzungen und 0 Warenkörbe, und das Produkt ist eine Uhr (Tag «uhr» oder Titel mit «uhr»/«Chronograph», ohne
     Smartwatch/Fitness-Armband/Uhrenarmband).
  2. Benchmark je Produkt aus `dropship/_uhren_benchmark.json` (handle → {benchmark_chf, quelle, vergleich, stand}). Die Werte holt die Sitzung
     (Merchant-Center price competitiveness, sonst Google Shopping für den GENAUEN Typ, nur vergleichbare Ware) und trägt sie dort ein —
     das Skript selbst ruft keine Fremd-API. Ohne Benchmark: «kein Benchmark», nichts geändert.
  3. Je Variante: Preis > FAKTOR (1.25) × Benchmark → Ziel = Benchmark aufgerundet auf .90. Boden = max(EK + 8 auf .90, Formel aus
     `preisfehler_varianten.py`/`cj_preis.mjs`) — EK = inventoryItem.unitCost. Ziel ≥ Boden → senken. Ziel < Boden → NUR melden.
     NIE anheben. Ohne EK, mit Streichpreis, nicht ACTIVE oder heute schon von der Preisfehler-Kette gesenkt (Ledger
     `dropship/_preisfehler_varianten.tsv`, UTC-Tag) → nicht anfassen, melden.
  4. Scharf (`--scharf`): Sicherung `dropship/_uhren_preis_vor_1612.json` (erste Sicherung gewinnt, je Lauf ergänzt), productVariantsBulkUpdate
     (nur price), Rücklesen (geänderte = Ziel, alle anderen unverändert), Ledger `dropship/_uhren_preisvergleich.tsv`.

    python3 automation/uhren_preisvergleich.py --selbsttest
    python3 automation/uhren_preisvergleich.py               # Trockenlauf (Standard): Liste + Plan, schreibt nichts
    python3 automation/uhren_preisvergleich.py --scharf      # senkt, sichert, liest zurück
    python3 automation/uhren_preisvergleich.py --liste       # nur die Kandidatenliste (für die Benchmark-Suche)

WÖCHENTLICH (noch NICHT im Cron): Montag `--liste` → fehlende Benchmarks in die JSON eintragen (Benchmarks älter als 30 T neu holen) →
Trockenlauf lesen → `--scharf`. Google Ads wird hier nie angefasst.
"""
import json, math, os, re, sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

TAGE = int(os.environ.get("TAGE", "14"))
MIN_SITZUNGEN = int(os.environ.get("MIN_SITZUNGEN", "3"))
FAKTOR = float(os.environ.get("FAKTOR", "1.25"))
BENCH = os.path.join(REPO, "dropship", "_uhren_benchmark.json")
SICHERUNG = os.environ.get("SICHERUNG", os.path.join(REPO, "dropship", "_uhren_preis_vor_1612.json"))
LEDGER = os.path.join(REPO, "dropship", "_uhren_preisvergleich.tsv")
PF_LEDGER = os.path.join(REPO, "dropship", "_preisfehler_varianten.tsv")

UHR_TITEL = re.compile(r"uhr|chronograph|watch", re.I)
KEINE_UHR = re.compile(r"smartwatch|smart\s*watch|fitness|smartband|schrittz|uhrenarmband|armband\s+f(ü|ue)r|uhrenbox|uhrenbeweger|wecker", re.I)


# ------------------------------------------------------------------ reine Funktionen (testbar)
def handle_aus_pfad(pfad):
    m = re.search(r"/products/([^/?#]+)", pfad or "")
    return m.group(1) if m else None


def summiere(rows):
    """ShopifyQL-Zeilen (landing_page_path) → {handle: {sitzungen, warenkorb, kauf}} (DE, FR und Kollektionspfad zusammen)."""
    out = {}
    for r in rows:
        h = handle_aus_pfad(r.get("landing_page_path"))
        if not h:
            continue
        o = out.setdefault(h, {"sitzungen": 0, "warenkorb": 0, "kauf": 0})
        o["sitzungen"] += int(r.get("sessions") or 0)
        o["warenkorb"] += int(r.get("sessions_with_cart_additions") or 0)
        o["kauf"] += int(r.get("sessions_that_completed_checkout") or 0)
    return out


def ist_uhr(prod):
    tags = [t.lower() for t in prod.get("tags") or []]
    t = prod.get("titel") or ""
    if KEINE_UHR.search(t):
        return False
    return "uhr" in tags or bool(UHR_TITEL.search(t))


def auf_neunzig(p):
    from preisfehler_varianten import auf_neunzig as a
    return a(p)


def boden(ek, gramm):
    """max(EK + 8 auf .90, Formel aus cj_preis.mjs) — dieselbe Funktion wie die Preisfehler-Kette."""
    from preisfehler_varianten import boden_variante
    return boden_variante({"ek": ek, "gramm": gramm})


def plane(prod, bm, gesperrt=False, faktor=None):
    """Plan je Variante: [{id, werte, alt, ek, boden, ziel, aktion, grund}]. aktion ∈ senken / melden / ok / aus."""
    faktor = FAKTOR if faktor is None else faktor
    out = []
    for v in prod["varianten"]:
        e = {"id": v["id"], "werte": v.get("werte"), "alt": v["preis"], "ek": v.get("ek"), "gramm": v.get("gramm"),
             "boden": None, "ziel": None, "aktion": "ok", "grund": ""}
        out.append(e)
        if prod.get("status") != "ACTIVE":
            e.update(aktion="aus", grund=f"Status {prod.get('status')}"); continue
        if gesperrt:
            e.update(aktion="aus", grund="heute schon von der Preisfehler-Kette bearbeitet"); continue
        if not bm or bm <= 0:
            e.update(aktion="aus", grund="kein Benchmark"); continue
        if v["preis"] <= faktor * bm + 1e-9:
            e.update(grund=f"≤ {faktor}× Benchmark ({v['preis']:.2f} ≤ {faktor * bm:.2f})"); continue
        if not v.get("ek") or v["ek"] <= 0:
            e.update(aktion="melden", grund="EK fehlt"); continue
        if v.get("streich"):
            e.update(aktion="melden", grund="Streichpreis gesetzt"); continue
        b = boden(v["ek"], v.get("gramm"))
        z = auf_neunzig(bm)
        e.update(boden=b, ziel=z)
        if z >= v["preis"] - 0.005:
            e.update(aktion="ok", grund="Ziel nicht tiefer"); continue
        if z + 1e-9 < b:
            e.update(aktion="melden", grund=f"Boden {b:.2f} > Ziel {z:.2f} (EK {v['ek']:.2f})"); continue
        e.update(aktion="senken", grund=f"{v['preis']:.2f} > {faktor}× Benchmark {bm:.2f} → {z:.2f} (Boden {b:.2f})")
    return out


def heute_gesperrt(pfad=PF_LEDGER, tag=None):
    tag = tag or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if not os.path.exists(pfad):
        return set()
    s = set()
    for z in open(pfad, encoding="utf-8"):
        f = z.split("\t")
        if z.startswith(tag) and len(f) > 2:
            s.add(f[1]); s.add(f[2])
    return s


# ------------------------------------------------------------------ Netz
def _ql(q):
    from kaufwille_zeile import gql
    t = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{columns{name} rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise RuntimeError("ShopifyQL " + str(t["parseErrors"])[:160])
    return (t.get("tableData") or {}).get("rows") or []


def besuche(tage=TAGE):
    return summiere(_ql("FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout GROUP BY landing_page_path "
                        "WHERE human_or_bot_session = 'human' AND session_country IN ('Switzerland', 'Liechtenstein') AND landing_page_type = 'Product' "
                        f"SINCE -{tage}d UNTIL today ORDER BY sessions DESC LIMIT 1000"))


def lies(handle):
    from preisfehler_varianten import lies as l
    from kaufwille_zeile import gql
    return l(handle, gql=lambda q, v=None: gql(q, v))


def kandidaten(tage=TAGE, min_s=MIN_SITZUNGEN):
    out = []
    for h, s in sorted(besuche(tage).items(), key=lambda x: -x[1]["sitzungen"]):
        if s["sitzungen"] < min_s or s["warenkorb"] > 0:
            continue
        p = lies(h)
        if p and ist_uhr(p):
            out.append((p, s))
    return out


def setze(produkt_id, paare):
    from kaufwille_zeile import gql
    r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){'
            'productVariants{id price} userErrors{field message}}}',
            {"p": produkt_id, "v": [{"id": vid, "price": f"{pr:.2f}"} for vid, pr in paare]})["productVariantsBulkUpdate"]
    if r["userErrors"]:
        raise RuntimeError(str(r["userErrors"]))


def sichern(prods):
    doc = json.load(open(SICHERUNG, encoding="utf-8")) if os.path.exists(SICHERUNG) else {
        "gesichert": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "quelle": "Shopify Admin API, live gelesen",
        "rueckweg": "Preise je Variante aus 'produkte' per productVariantsBulkUpdate zurücksetzen", "produkte": {}}
    for p in prods:
        doc["produkte"].setdefault(p["handle"], p)   # erste Sicherung gewinnt
    teil = SICHERUNG + ".teil"
    json.dump(doc, open(teil, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(teil, SICHERUNG)


def ledger(*f):
    with open(LEDGER, "a", encoding="utf-8") as d:
        d.write("\t".join(str(x).replace("\t", " ") for x in f) + "\n")


def lauf(scharf=False, nur_liste=False):
    bench = json.load(open(BENCH, encoding="utf-8")) if os.path.exists(BENCH) else {}
    gesperrt = heute_gesperrt()
    kand = kandidaten()
    print(f"Kandidaten (Uhr, ≥{MIN_SITZUNGEN} Sitzungen/{TAGE} T, 0 Warenkörbe): {len(kand)}")
    berichte = []
    for p, s in kand:
        b = bench.get(p["handle"]) or {}
        preise = sorted({v["preis"] for v in p["varianten"]})
        print(f"- {p['handle']} · {s['sitzungen']} S · Preis {preise[0]:.2f}{'–%.2f' % preise[-1] if len(preise) > 1 else ''} · "
              f"Benchmark {b.get('benchmark_chf', '—')}")
        if nur_liste:
            continue
        plan = plane(p, b.get("benchmark_chf"), gesperrt=(p["id"] in gesperrt or p["handle"] in gesperrt))
        for e in plan:
            print(f"    {e['aktion']:7} {e['werte'] or '-'}: {e['grund']}")
        berichte.append((p, s, b, plan))
        senk = [(e["id"], e["ziel"]) for e in plan if e["aktion"] == "senken"]
        if scharf and not senk:
            akt = sorted({e["aktion"] for e in plan})
            ledger(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), p["id"], p["handle"], "-", "-", f"{preise[0]:.2f}", "-", "-", "-",
                   b.get("benchmark_chf", ""), b.get("quelle", ""), "geprüft, keine Senkung: " + "/".join(akt) + " · " + plan[0]["grund"])
        if scharf and senk:
            sichern([p])
            setze(p["id"], senk)
            n = lies(p["handle"])
            soll = {e["id"]: (e["ziel"] if e["aktion"] == "senken" else e["alt"]) for e in plan}
            fehler = [v["id"] for v in n["varianten"] if abs(v["preis"] - soll.get(v["id"], -1)) > 0.005]
            jetzt = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            for e in plan:
                if e["aktion"] == "senken":
                    ledger(jetzt, p["id"], p["handle"], e["id"], e["werte"], f"{e['alt']:.2f}", f"{e['ziel']:.2f}", f"{e['ek']:.2f}",
                           f"{e['boden']:.2f}", b.get("benchmark_chf"), b.get("quelle", ""), "FEHLER Rücklesen" if fehler else "ok")
            print(f"    → geschrieben, Rücklesen {'FEHLER ' + str(fehler) if fehler else 'ok'}")
    return berichte


# ------------------------------------------------------------------ Selbsttest
def selbsttest():
    ok = True

    def t(name, bed):
        nonlocal ok
        print(("OK  " if bed else "FEHL") + " " + name)
        ok = ok and bed

    prod = {"status": "ACTIVE", "varianten": [{"id": "a", "preis": 59.90, "ek": 20.0, "gramm": 150, "werte": "Silber"}]}
    # Boden-Kanarie: EK 20 → Boden ≥ 28.90 (EK + 8), Benchmark 15 → Ziel 15.90 < Boden → NUR melden, nie senken
    e = plane(prod, 15.0)[0]
    t("Boden-Kanarie: Ziel unter Boden wird nur gemeldet", e["aktion"] == "melden" and e["boden"] >= 28.90)
    e = plane(prod, 35.0)[0]
    t("Senken auf Benchmark .90 über Boden", e["aktion"] == "senken" and e["ziel"] == 35.90 and e["ziel"] >= e["boden"])
    e = plane(prod, 50.0)[0]
    t("≤ 1.25× Benchmark bleibt", e["aktion"] == "ok")
    e = plane({"status": "ACTIVE", "varianten": [{"id": "a", "preis": 30.0, "ek": 10.0, "gramm": 100}]}, 20.0)[0]
    t("Nie anheben (Ziel 20.90 < 30 aber > 1.25×? 30 > 25 → senken auf 20.90 nur wenn ≥ Boden)", e["aktion"] in ("senken", "melden") and (e["ziel"] or 0) < 30)
    t("Gesperrt (Preisfehler-Kette heute)", plane(prod, 35.0, gesperrt=True)[0]["aktion"] == "aus")
    t("Kein EK → melden", plane({"status": "ACTIVE", "varianten": [{"id": "a", "preis": 59.9, "ek": None}]}, 30.0)[0]["aktion"] == "melden")
    t("Entwurf → aus", plane({"status": "DRAFT", "varianten": prod["varianten"]}, 35.0)[0]["aktion"] == "aus")
    t("Boden = Preisfehler-Formel", boden(20.0, 150) == max(28.90, boden(20.0, 150)))
    s = summiere([{"landing_page_path": "/products/x", "sessions": "2"}, {"landing_page_path": "/fr/products/x", "sessions": "1",
                  "sessions_with_cart_additions": "0"}, {"landing_page_path": "/collections/c/products/x", "sessions": "1"}])
    t("DE+FR+Kollektion je Handle", s["x"]["sitzungen"] == 4)
    t("Smartwatch ist keine Uhr", not ist_uhr({"titel": "Kinder-Smartwatch mit Alarm", "tags": ["uhr"]}))
    t("Automatik-Uhr ist Uhr", ist_uhr({"titel": "Herren-Uhr mit Automatikwerk", "tags": []}))
    print("SELBSTTEST", "grün" if ok else "ROT")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(0 if selbsttest() else 1)
    lauf(scharf="--scharf" in a, nur_liste="--liste" in a)
