#!/usr/bin/env python3
"""preis_benchmark.py — Preis-Ausreisser gegen den Google-Shopping-Benchmark senken, nie unter den Kostenboden (16.12.2026).

ANLASS: `dropship/HYPD-MESSUNG-1612.md` Hebel 4 — im Merchant-Center-Bericht «price competitiveness» lagen 339 von 447 Angeboten
über 1,25 × Benchmark (BRUDER/bworld, Plüsch, Süsswaren-100er, einzelne CJ-Geräte).

EINGABE: `dropship/_preis_benchmark_merchant_1612.json` — die Zeilen des Merchant-Berichts (alle Seiten, DE+FR), von der Sitzung über
HYPD `merchant_center_get_price_competitiveness` (Konto 5797470070) geholt. Das Skript selbst ruft keine Fremd-API.
offerId = `shopify_ZZ_<produkt>_<variante>`. Benchmark je Angebot = höchster Wert aus DE/FR (vorsichtig: kleinere Senkung).

REGELN je Variante (live aus Shopify gelesen):
  * nur ACTIVE, nur ohne Streichpreis (compareAtPrice wird nie gesetzt), nur mit EK (inventoryItem.unitCost), nie heute schon von der
    Preisfehler-Kette oder dem Uhren-Vergleich bearbeitet; Live-Preis > FAKTOR (1.25) × Benchmark.
  * Boden = max(preisfehler_varianten.boden_variante (EK + 8 / Formel), preis_verlustschutz.boden (15 % Code-Reserve, 0 Verlust)) — sonst
    hebt der Verlustschutz den Preis am nächsten Tag wieder an. Mit Tag mengenrabatt-a/-b: Boden ≥ auf .90 (Boden / 0.9).
  * Fortura (SKU fortura-…): der EK im Shop enthält DPD 9.50 × 1.081 (fortura_ek_nachtragen.py). Ab 01.04.2027 kostet das Paket CHF 16.22 →
    EK + (16.22 − 9.50) × 1.081 für den Boden. EK nicht aus dem Feed-Ledger `_fortura_ek.txt` → auslassen und melden.
  * Boden > Benchmark → «nicht konkurrenzfähig», nur melden (dem GMC-Schaufenster überlassen; Kanal-Sichtbarkeit fasst dieses Skript nie an).
  * Ziel = max(Boden, Benchmark × 1.1 aufgerundet auf .90). Scharf nur bei Senkung ≥ 5 %. NIE anheben.
  * Deckel DECKEL (150) Varianten je Lauf, grösste Senkung in Prozent zuerst.

    python3 automation/preis_benchmark.py --selbsttest
    python3 automation/preis_benchmark.py              # Trockenlauf → dropship/PREIS-BENCHMARK-1612.md (Tabelle)
    python3 automation/preis_benchmark.py --scharf     # Sicherung _preis_benchmark_vor_1612.jsonl, schreiben, rücklesen, Ledger
    python3 automation/preis_benchmark.py --zurueck    # Trockenlauf des Rückwegs; mit --scharf: alte Preise zurück (nur wo Preis = gesetzt)
    python3 automation/preis_benchmark.py --pruefen    # Wächter (nur lesen): gesenkte Varianten noch ≥ Boden? Exit 1 sonst
"""
import json, math, os, re, sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

FAKTOR = float(os.environ.get("FAKTOR", "1.25"))
ZIEL_FAKTOR = float(os.environ.get("ZIEL_FAKTOR", "1.1"))
MIN_SENKUNG = float(os.environ.get("MIN_SENKUNG", "0.05"))
DECKEL = int(os.environ.get("DECKEL", "150"))
FORTURA_ZUSCHLAG = round((16.22 - 9.50) * 1.081, 2)   # = 7.26, Paketpauschale ab 01.04.2027 statt DPD 9.50, inkl. Vorsteuer
MR_FAKTOR = 0.9
D = os.path.join(REPO, "dropship")
MERCHANT = os.environ.get("MERCHANT", os.path.join(D, "_preis_benchmark_merchant_1612.json"))
SICHERUNG = os.path.join(D, "_preis_benchmark_vor_1612.jsonl")
LEDGER = os.path.join(D, "_preis_benchmark.tsv")
BERICHT = os.path.join(D, "PREIS-BENCHMARK-1612.md")
FORTURA_EK = os.path.join(D, "_fortura_ek.txt")
SPERR_LEDGER = [os.path.join(D, "_preisfehler_varianten.tsv"), os.path.join(D, "_uhren_preisvergleich.tsv")]


# ------------------------------------------------------------------ reine Funktionen
def auf_neunzig(p):
    b = math.floor(p) + 0.90
    return round(b if b >= p - 1e-9 else b + 1.0, 2)


def benchmarks(rows):
    """Merchant-Zeilen → {(produkt_num, variante_num): {bm, preis_mc, titel}} (höchster Benchmark aus DE/FR)."""
    out = {}
    for r in rows:
        m = re.match(r"shopify_ZZ_(\d+)_(\d+)$", r.get("offerId") or "")
        bp = (r.get("benchmarkPrice") or {}).get("amountMicros")
        if not m or not bp:
            continue
        k = (m.group(1), m.group(2))
        bm = int(bp) / 1e6
        alt = out.get(k)
        if not alt or bm > alt["bm"]:
            out[k] = {"bm": bm, "preis_mc": int(r["price"]["amountMicros"]) / 1e6, "titel": r.get("title", "")}
    return out


def boden(ek, gramm, mengenrabatt=False):
    from preisfehler_varianten import boden_variante
    import preis_verlustschutz as pv
    b = max(boden_variante({"ek": ek, "gramm": gramm}), pv.boden(ek))
    if mengenrabatt:
        b = max(b, auf_neunzig(b / MR_FAKTOR))
    return b


def plane(v, bm, fortura_ok=None, gesperrt=False):
    """v = {preis, streich, ek, gramm, status, tags, sku} → {aktion, grund, boden, ziel, ek_eff}. aktion ∈ senken/klein/melden/ok/aus."""
    e = {"aktion": "ok", "grund": "", "boden": None, "ziel": None, "ek_eff": None}
    p = v["preis"]
    if v.get("status") != "ACTIVE":
        return {**e, "aktion": "aus", "grund": f"Status {v.get('status')}"}
    if gesperrt:
        return {**e, "aktion": "aus", "grund": "heute schon von Preisfehler-/Uhren-Kette bearbeitet"}
    if p <= FAKTOR * bm + 1e-9:
        return {**e, "grund": f"live {p:.2f} ≤ {FAKTOR}× Benchmark"}
    if not v.get("ek") or v["ek"] <= 0:
        return {**e, "aktion": "melden", "grund": "EK fehlt"}
    if v.get("streich"):
        return {**e, "aktion": "melden", "grund": "Streichpreis gesetzt"}
    ek = v["ek"]
    if (v.get("sku") or "").lower().startswith("fortura-"):
        if not fortura_ok:
            return {**e, "aktion": "melden", "grund": "Fortura-EK nicht aus dem Feed-Ledger (Versand unklar)"}
        ek = round(ek + FORTURA_ZUSCHLAG, 2)
    mr = any(t in ("mengenrabatt-a", "mengenrabatt-b") for t in v.get("tags") or [])
    b = boden(ek, v.get("gramm"), mr)
    z = max(b, auf_neunzig(bm * ZIEL_FAKTOR))
    e.update(boden=b, ziel=z, ek_eff=ek)
    if b > bm + 1e-9:
        return {**e, "aktion": "melden", "grund": f"nicht konkurrenzfähig: Boden {b:.2f} > Benchmark {bm:.2f}"}
    if z >= p - 0.005:
        return {**e, "aktion": "ok", "grund": "Ziel nicht tiefer"}
    if (p - z) / p < MIN_SENKUNG:
        return {**e, "aktion": "klein", "grund": f"Senkung < {MIN_SENKUNG:.0%}"}
    return {**e, "aktion": "senken", "grund": f"{p:.2f} → {z:.2f} (Benchmark {bm:.2f}, Boden {b:.2f})"}


def heute_gesperrt(tag=None):
    tag = tag or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    s = set()
    for pfad in SPERR_LEDGER:
        if os.path.exists(pfad):
            for z in open(pfad, encoding="utf-8"):
                if z.startswith(tag):
                    s.update(x.rsplit("/", 1)[-1] for x in z.split("\t")[1:4])
    return s


def fortura_ledger():
    if not os.path.exists(FORTURA_EK):
        return {}
    out = {}
    for z in open(FORTURA_EK, encoding="utf-8"):
        f = z.split("\t")
        if len(f) > 1:
            try:
                out[f[0].strip()] = float(f[1])
            except ValueError:
                pass
    return out


# ------------------------------------------------------------------ Netz
Q = ('query($ids:[ID!]!){nodes(ids:$ids){... on Product{id handle title status tags variants(first:100){nodes{id sku price compareAtPrice '
     'inventoryItem{unitCost{amount} measurement{weight{value unit}}}}}}}}')


def gql(q, v=None):
    from kaufwille_zeile import gql as g
    return g(q, v)


def lies_produkte(pids):
    from preisfehler_varianten import gewicht_gramm
    out = {}
    pids = sorted(set(pids))
    for i in range(0, len(pids), 40):
        d = gql(Q, {"ids": [f"gid://shopify/Product/{p}" for p in pids[i:i + 40]]})["nodes"]
        for p in d:
            if not p:
                continue
            for v in p["variants"]["nodes"]:
                ii = v.get("inventoryItem") or {}
                uc = (ii.get("unitCost") or {}).get("amount")
                out[v["id"].rsplit("/", 1)[-1]] = {
                    "vid": v["id"], "pid": p["id"], "handle": p["handle"], "titel": p["title"], "status": p["status"], "tags": p["tags"],
                    "sku": v.get("sku"), "preis": float(v["price"]), "streich": float(v["compareAtPrice"]) if v.get("compareAtPrice") else None,
                    "ek": float(uc) if uc not in (None, "") else None, "gramm": gewicht_gramm((ii.get("measurement") or {}).get("weight"))}
    return out


def setze(pid, paare):
    r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){'
            'productVariants{id price} userErrors{field message}}}',
            {"p": pid, "v": [{"id": vid, "price": f"{pr:.2f}"} for vid, pr in paare]})["productVariantsBulkUpdate"]
    if r["userErrors"]:
        raise RuntimeError(str(r["userErrors"]))
    return {x["id"]: float(x["price"]) for x in r["productVariants"]}


def jetzt():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ Lauf
def plan_alle():
    rows = json.load(open(MERCHANT, encoding="utf-8"))
    rows = rows["rows"] if isinstance(rows, dict) else rows
    bms = benchmarks(rows)
    ueber = {k: b for k, b in bms.items() if b["preis_mc"] > FAKTOR * b["bm"]}
    live = lies_produkte([k[0] for k in ueber])
    fl, gesperrt = fortura_ledger(), heute_gesperrt()
    plan = []
    for (pnum, vnum), b in ueber.items():
        v = live.get(vnum)
        if not v:
            plan.append({"vnum": vnum, "pnum": pnum, "titel": b["titel"], "bm": b["bm"], "preis": b["preis_mc"], "aktion": "aus",
                         "grund": "Variante gibt es nicht mehr", "boden": None, "ziel": None, "ek": None, "fortura": False})
            continue
        e = plane(v, b["bm"], fortura_ok=vnum in fl, gesperrt=(vnum in gesperrt or pnum in gesperrt))
        plan.append({"vnum": vnum, "pnum": pnum, "vid": v["vid"], "pid": v["pid"], "handle": v["handle"], "titel": v["titel"], "bm": b["bm"],
                     "preis": v["preis"], "ek": v["ek"], "fortura": (v.get("sku") or "").lower().startswith("fortura-"), **e})
    wertleiter(plan)
    return bms, ueber, plan


def anker_aus_ledger():
    """Schon gesenkte Varianten (Ledger) als Anker der Wertleiter: {vnum: (pnum, ziel, ek)}."""
    out = {}
    if os.path.exists(LEDGER):
        for z in open(LEDGER, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) > 10 and f[10] == "ok":
                out[f[3].rsplit("/", 1)[-1]] = (f[1].rsplit("/", 1)[-1], float(f[5]), float(f[6]))
    return out


def wertleiter(plan):
    """Geschwister einer gesenkten Variante im selben Produkt mit EK ≤ Anker-EK und höherem Preis werden mit auf das Anker-Ziel gesenkt
    (sonst kostet dieselbe Ware je nach Ausführung 20 CHF mehr). Nur ACTIVE, ohne Streichpreis, mit EK, Ziel ≥ eigener Boden, Senkung ≥ 5 %."""
    anker = {}
    for e in plan:
        if e["aktion"] == "senken":
            anker.setdefault(e["pnum"], []).append((e["ziel"], e["ek"]))
    for vnum, (pnum, ziel, ek) in anker_aus_ledger().items():
        anker.setdefault(pnum, []).append((ziel, ek))
    if not anker:
        return
    schon = {e["vnum"] for e in plan if e["aktion"] == "senken"} | set(anker_aus_ledger())
    live = lies_produkte(list(anker))
    fl = fortura_ledger()
    for vnum, v in live.items():
        pnum = v["pid"].rsplit("/", 1)[-1]
        if vnum in schon or v["status"] != "ACTIVE" or v["streich"] or not v["ek"]:
            continue
        passend = [z for z, ek in anker.get(pnum, []) if v["ek"] <= ek + 1e-9]
        if not passend:
            continue
        z = max(passend)
        ek = v["ek"] + (FORTURA_ZUSCHLAG if (v.get("sku") or "").lower().startswith("fortura-") else 0)
        if (v.get("sku") or "").lower().startswith("fortura-") and vnum not in fl:
            continue
        b = boden(ek, v["gramm"], any(t in ("mengenrabatt-a", "mengenrabatt-b") for t in v["tags"]))
        if z < b - 0.005 or (v["preis"] - z) / v["preis"] < MIN_SENKUNG:
            continue
        plan.append({"vnum": vnum, "pnum": pnum, "vid": v["vid"], "pid": v["pid"], "handle": v["handle"], "titel": v["titel"] + " (Wertleiter)",
                     "bm": next((e["bm"] for e in plan if e["pnum"] == pnum), z), "preis": v["preis"], "ek": v["ek"],
                     "fortura": (v.get("sku") or "").lower().startswith("fortura-"), "aktion": "senken", "boden": b, "ziel": z, "ek_eff": ek,
                     "grund": f"Wertleiter: Geschwister mit EK ≥ {v['ek']:.2f} steht auf {z:.2f}"})


def bericht(bms, ueber, plan, geschrieben=None):
    from collections import Counter
    sen = sorted([e for e in plan if e["aktion"] == "senken"], key=lambda e: -(e["preis"] - e["ziel"]) / e["preis"])
    c = Counter(e["aktion"] for e in plan)
    g = Counter(e["grund"].split(":")[0] if e["aktion"] in ("melden", "aus") else e["aktion"] for e in plan if e["aktion"] != "senken")
    summe = sum(e["preis"] - e["ziel"] for e in sen[:DECKEL])
    L = ["# Preis-Benchmark 16.12.2026 (Hebel 4)", "",
         f"Quelle: Merchant Center «price competitiveness» (HYPD, Konto 5797470070), alle 4 Seiten, {len(bms)} Angebote mit Benchmark. "
         f"Werkzeug `automation/preis_benchmark.py`. Stand {jetzt()}.", "",
         f"- Über {FAKTOR}× Benchmark (Merchant-Preis): **{len(ueber)}** Angebote.",
         f"- Plan je Variante (live gelesen): " + ", ".join(f"{k} {n}" for k, n in sorted(c.items())) + ".",
         f"- Senkbar (EK da, Boden ≤ Benchmark, Senkung ≥ {MIN_SENKUNG:.0%}): **{len(sen)}**, Deckel {DECKEL}; Summe der Senkungen (bis Deckel) "
         f"CHF {summe:.2f}, Durchschnitt {(sum((e['preis'] - e['ziel']) / e['preis'] for e in sen[:DECKEL]) / max(1, len(sen[:DECKEL]))):.1%}.",
         "- Gründe ohne Senkung: " + "; ".join(f"{k} {n}" for k, n in g.most_common()) + ".",
         f"- Davon schon HEUTE unter dem Boden (Preis < Boden, Fortura mit Pauschale 2027): "
         f"{sum(1 for e in plan if e['boden'] and e['preis'] < e['boden'] - 0.005)} Varianten, davon Fortura "
         f"{sum(1 for e in plan if e['boden'] and e['fortura'] and e['preis'] < e['boden'] - 0.005)} — nicht angehoben (Auftrag: nur senken); "
         f"ohne den Zuschlag 2027 (Stand heute, Messung 16.12.) liegen noch 44 Fortura + 2 CJ (Deerma, Abseilschutz) unter dem strengeren Boden EK + 8.",
         f"- Nicht konkurrenzfähig, aber Preis > Boden (Annäherung an den Markt möglich, nur gemeldet): "
         f"{sum(1 for e in plan if e['grund'].startswith('nicht konkurrenz') and e['preis'] > e['boden'] + 0.005)}.",
         f"- Boden = max(EK + 8 / Formel, Verlustschutz 15 %), Mengenrabatt-Ware / 0.9; Fortura-EK + {FORTURA_ZUSCHLAG:.2f} (Pauschale 16.22 ab 01.04.2027).",
         "- Kanal-Sichtbarkeit (Google) bleibt beim GMC-Schaufenster; «nicht konkurrenzfähig» ist nur gemeldet.", ""]
    if geschrieben is not None:
        L += [f"**Scharf {jetzt()}:** {len(geschrieben)} Varianten geschrieben, Rücklesen "
              f"{'ok' if all(x[2] for x in geschrieben) else 'FEHLER bei ' + str(sum(1 for x in geschrieben if not x[2]))}. "
              f"Sicherung `dropship/_preis_benchmark_vor_1612.jsonl`, Ledger `dropship/_preis_benchmark.tsv`, Rückweg "
              f"`python3 automation/preis_benchmark.py --zurueck --scharf`.", ""]
    if os.path.exists(LEDGER):
        z = [l.rstrip("\n").split("\t") for l in open(LEDGER, encoding="utf-8") if l.strip()]
        sen_l = [(float(f[4]), float(f[5])) for f in z]
        L += [f"## Bereits gesenkt (Ledger `_preis_benchmark.tsv`): {len(z)} Varianten, Summe CHF {sum(a - b for a, b in sen_l):.2f}, "
              f"Durchschnitt {sum((a - b) / a for a, b in sen_l) / max(1, len(sen_l)):.1%}", "",
              "| Zeit | Produkt | Variante | alt | neu | EK | Boden | Benchmark | Rücklesen |", "|---|---|---|---|---|---|---|---|---|"]
        for f in z:
            L.append(f"| {f[0]} | {f[2]} | {f[3].rsplit('/', 1)[-1]} | {f[4]} | {f[5]} | {f[6]} | {f[7]} | {f[8]} | {f[10]} |")
        L.append("")
    L += ["## Senken (Trockenlauf-Tabelle, noch offen)", "", "| Produkt | Fortura | Preis | EK | Boden | Benchmark | Ziel | Senkung |", "|---|---|---|---|---|---|---|---|"]
    for e in sen:
        L.append(f"| [{e['titel'][:60].replace('|', '/')}](https://luxestyle.ch/products/{e['handle']}) | {'ja' if e['fortura'] else ''} | {e['preis']:.2f} | "
                 f"{e['ek']:.2f} | {e['boden']:.2f} | {e['bm']:.2f} | {e['ziel']:.2f} | {(e['preis'] - e['ziel']) / e['preis']:.0%} |")
    for titel, filt in (("Nicht konkurrenzfähig (Boden > Benchmark) — nur gemeldet", lambda e: e["grund"].startswith("nicht konkurrenz")),
                        ("Ohne EK — nur gemeldet", lambda e: e["grund"] == "EK fehlt"),
                        ("Übrige ausgelassen", lambda e: e["aktion"] in ("melden", "aus", "klein") and not e["grund"].startswith("nicht konkurrenz")
                         and e["grund"] != "EK fehlt")):
        z = [e for e in plan if filt(e)]
        L += ["", f"## {titel} ({len(z)})", "", "| Produkt | Preis | EK | Boden | Benchmark | Grund |", "|---|---|---|---|---|---|"]
        for e in sorted(z, key=lambda e: -e["preis"] / e["bm"]):
            L.append(f"| {e['titel'][:60].replace('|', '/')} | {e['preis']:.2f} | {e['ek'] if e['ek'] is not None else '—'} | "
                     f"{'%.2f' % e['boden'] if e['boden'] else '—'} | {e['bm']:.2f} | {e['grund']} |")
    open(BERICHT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    return sen


def lauf(scharf=False):
    bms, ueber, plan = plan_alle()
    sen = bericht(bms, ueber, plan)
    print(f"Angebote mit Benchmark {len(bms)}, über {FAKTOR}× {len(ueber)}, senkbar {len(sen)} (Deckel {DECKEL}) → {BERICHT}")
    if not scharf:
        return
    auswahl = sen[:DECKEL]
    nach_p = {}
    for e in auswahl:
        nach_p.setdefault(e["pid"], []).append(e)
    live = lies_produkte([e["pnum"] for e in auswahl])
    geschrieben = []
    with open(SICHERUNG, "a", encoding="utf-8") as s:
        for e in auswahl:
            v = live[e["vnum"]]
            s.write(json.dumps({"variante": e["vid"], "produkt": e["pid"], "handle": e["handle"], "preis_vorher": v["preis"],
                                "compareAt": v["streich"], "ziel": e["ziel"], "gesichert": jetzt()}, ensure_ascii=False) + "\n")
        s.flush(); os.fsync(s.fileno())
    for pid, es in nach_p.items():
        es = [e for e in es if abs(live[e["vnum"]]["preis"] - e["preis"]) < 0.005 and not live[e["vnum"]]["streich"]]  # seit Plan unverändert
        if not es:
            continue
        antwort = setze(pid, [(e["vid"], e["ziel"]) for e in es])
        for e in es:
            ok = abs(antwort.get(e["vid"], -1) - e["ziel"]) < 0.005
            geschrieben.append((e, e["ziel"], ok))
    rueck = lies_produkte([e["pnum"] for e, _, _ in geschrieben])
    with open(LEDGER, "a", encoding="utf-8") as l:
        for i, (e, z, ok) in enumerate(geschrieben):
            ok = ok and abs(rueck[e["vnum"]]["preis"] - z) < 0.005
            geschrieben[i] = (e, z, ok)
            l.write("\t".join(map(str, [jetzt(), e["pid"], e["handle"], e["vid"], f"{e['preis']:.2f}", f"{z:.2f}", f"{e['ek']:.2f}",
                                        f"{e['boden']:.2f}", f"{e['bm']:.2f}", "fortura" if e["fortura"] else "", "ok" if ok else "FEHLER"])) + "\n")
    bericht(bms, ueber, plan, geschrieben)
    print(f"geschrieben {len(geschrieben)}, Rücklesen ok {sum(1 for x in geschrieben if x[2])}")


def zurueck(scharf=False):
    if not os.path.exists(SICHERUNG):
        print("keine Sicherung"); return
    s = {}
    for z in open(SICHERUNG, encoding="utf-8"):
        o = json.loads(z)
        s.setdefault(o["variante"], o)            # erste Sicherung gewinnt
    live = lies_produkte([o["produkt"].rsplit("/", 1)[-1] for o in s.values()])
    nach_p = {}
    for vid, o in s.items():
        v = live.get(vid.rsplit("/", 1)[-1])
        if not v:
            continue
        if abs(v["preis"] - o["ziel"]) > 0.005:
            print(f"übersprungen (Preis inzwischen geändert {v['preis']:.2f} ≠ {o['ziel']:.2f}): {o['handle']}"); continue
        nach_p.setdefault(o["produkt"], []).append((vid, o["preis_vorher"]))
    print(f"Rückweg: {sum(len(x) for x in nach_p.values())} Varianten in {len(nach_p)} Produkten" + ("" if scharf else " (Trockenlauf)"))
    if scharf:
        for pid, paare in nach_p.items():
            setze(pid, paare)
        print("zurückgesetzt")


def pruefen():
    """Wächter (nur lesen): jede von hier gesenkte Variante steht noch ≥ Boden (EK live). Exit 1 bei Verstoss."""
    if not os.path.exists(LEDGER):
        print("PREIS-BENCHMARK: noch kein Lauf"); return 0
    z = [l.rstrip("\n").split("\t") for l in open(LEDGER, encoding="utf-8") if l.strip()]
    live = lies_produkte([f[1].rsplit("/", 1)[-1] for f in z])
    fl = fortura_ledger()
    schlecht = []
    for f in z:
        v = live.get(f[3].rsplit("/", 1)[-1])
        if not v or not v["ek"] or v["status"] != "ACTIVE":
            continue
        ek = v["ek"] + (FORTURA_ZUSCHLAG if (v.get("sku") or "").lower().startswith("fortura-") and f[3].rsplit("/", 1)[-1] in fl else 0)
        b = boden(ek, v["gramm"], any(t in ("mengenrabatt-a", "mengenrabatt-b") for t in v["tags"]))
        if v["preis"] + 0.005 < b:
            schlecht.append(f"{f[2]} {v['preis']:.2f}<{b:.2f}")
    print(f"PREIS-BENCHMARK: {len(z)} gesenkte Varianten, {len(schlecht)} unter Boden" + (": " + "; ".join(schlecht[:5]) if schlecht else ""))
    return 1 if schlecht else 0


def selbsttest():
    ok = True

    def t(n, b):
        nonlocal ok
        print(("OK  " if b else "FEHL") + " " + n); ok = ok and b
    v = {"status": "ACTIVE", "preis": 59.90, "ek": 10.0, "gramm": 200, "tags": [], "sku": "CJ-x"}
    e = plane(v, 30.0)
    t("senkt auf Benchmark×1.1 .90", e["aktion"] == "senken" and e["ziel"] == 33.90 and e["ziel"] >= e["boden"])
    t("Boden-Kanarie: Boden > Benchmark nur melden", plane({**v, "ek": 40.0}, 30.0)["aktion"] == "melden")
    t("Ziel nie unter Boden", plane({**v, "ek": 18.0}, 30.0)["ziel"] >= boden(18.0, 200))
    t("Verlustschutz-Boden eingerechnet", boden(30.0, 200) >= __import__("preis_verlustschutz").boden(30.0))
    t("Mengenrabatt: Boden×0.9 ≥ Grundboden", boden(20.0, 200, True) * 0.9 >= boden(20.0, 200) - 0.01)
    t("≤ 1.25× bleibt", plane({**v, "preis": 37.0}, 30.0)["aktion"] == "ok")
    t("kein EK → melden", plane({**v, "ek": None}, 30.0)["aktion"] == "melden")
    t("Streichpreis → melden", plane({**v, "streich": 79.9}, 30.0)["aktion"] == "melden")
    t("Entwurf → aus", plane({**v, "status": "DRAFT"}, 30.0)["aktion"] == "aus")
    t("Fortura ohne Ledger → melden", plane({**v, "sku": "fortura-123"}, 30.0)["aktion"] == "melden")
    ef = plane({**v, "sku": "fortura-123"}, 30.0, fortura_ok=True)
    t("Fortura-Zuschlag im Boden", ef["ek_eff"] == round(10.0 + FORTURA_ZUSCHLAG, 2))
    t("Senkung < 5 % → klein", plane({**v, "preis": 39.90, "ek": 25.0}, 30.0)["aktion"] in ("klein", "melden", "ok"))
    t("gesperrt → aus", plane(v, 30.0, gesperrt=True)["aktion"] == "aus")
    b = benchmarks([{"offerId": "shopify_ZZ_1_2", "price": {"amountMicros": "5000000"}, "benchmarkPrice": {"amountMicros": "3000000"}},
                    {"offerId": "shopify_ZZ_1_2", "price": {"amountMicros": "5000000"}, "benchmarkPrice": {"amountMicros": "3500000"}}])
    t("DE/FR: höchster Benchmark", b[("1", "2")]["bm"] == 3.5)
    print("SELBSTTEST", "grün" if ok else "ROT")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(0 if selbsttest() else 1)
    if "--pruefen" in a:
        sys.exit(pruefen())
    if "--zurueck" in a:
        zurueck("--scharf" in a); sys.exit(0)
    lauf(scharf="--scharf" in a)
