#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""c_suche.py — Auftrag C (08.12.2026), NUR LESEN, kein Netz: erschöpfende Suche über ALLE Teilmengen der 16 Menü-Familien des Teilbaums «Elektronik» (2^16 = 65'536).
Je Teilmenge S: Hub = Tag elektronik UND NICHT (alle Bedingungen der Familien in S). Gefragt: Reserve (≤ 3'680 sichtbar = 5 Tage bei 264/Tag, alle Neuen bleiben) und Kern
(12 Kategorien ≥ 75 %, fünf Beispiele je ≥ 50 %). Waisenfreiheit gilt für jede Teilmenge per Konstruktion (jedes ausgeklammerte Produkt erfüllt die positive Regel eines Kindes;
die UND-Nebenwirkung wird durch das Einzel-Tag abgefangen). Ergänzt c_rechnung.json um «familien_suche» und «optional_200_tags»."""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_rechnen as R

W, K = R.W, R.K
names = list(R.fam.keys())
fix = {p["id"] for p in R.BASIS_WAISEN}
famnots = {f: R.nots_fuer(hs) for f, hs in R.fam.items()}
SORT = R.SORT
kidx = {t: i for i, t in enumerate(SORT)}


def maske(p):
    m = 0
    for i, f in enumerate(names):
        if any(not K.trifft(p, c, r, k) for c, r, k in famnots[f]):
            m |= 1 << i
    return m


groups = collections.Counter()
for p in W.hub:
    if "elektronik" in p["_t"] or p["id"] in fix:
        groups[(maske(p), sum(1 << kidx[t] for t in SORT if t in p["_t"]))] += 1
alt_kern = [sum(1 for p in W.hub if t in p["_t"]) for t in SORT]
bsp = [SORT.index("sort-" + n) for n in ("kopfhoerer-ohrhoerer", "ladegeraete-netzteile", "tastaturen", "bluetooth-lautsprecher-boxen", "beamer-heimprojektoren")]
ok, ok_ohne_sw, ok_streng_nur_reserve = [], [], 0
for S in range(1 << len(names)):
    bleibt, kern = 0, [0] * len(SORT)
    for (m, km), n in groups.items():
        if m & S:
            continue
        bleibt += n
        for j in range(len(SORT)):
            if km >> j & 1:
                kern[j] += n
    if bleibt > 3680:
        continue
    ok_streng_nur_reserve += 1
    if sum(kern) / sum(alt_kern) >= 0.75 and min(kern[j] / alt_kern[j] for j in bsp) >= 0.5:
        fams = [names[i] for i in range(len(names)) if S >> i & 1]
        nn = sum(len(famnots[f]) for f in fams)
        ok.append({"familien": fams, "anzahl_familien": len(fams), "nicht_bedingungen": nn, "bleibt": bleibt, "kern_prozent": round(100.0 * sum(kern) / sum(alt_kern))})
ok.sort(key=lambda r: (r["nicht_bedingungen"], r["bleibt"]))
sw = "Smartwatches & Wearables"
ohne = [r for r in ok if sw not in r["familien"]]
einzel = [r for r in ok if r["anzahl_familien"] == 1]
suche = {"teilmengen": 1 << len(names), "reserve_5_tage_streng": ok_streng_nur_reserve, "reserve_und_kern": len(ok), "einzel_familien_die_alles_erfuellen": [r["familien"][0] for r in einzel],
         "ohne_smartwatch_familie": len(ohne), "kleinste_ohne_smartwatch": ohne[:3], "kleinste_mit_smartwatch": [r for r in ok if sw in r["familien"]][:3], "mindestzahl_familien_ohne_smartwatch": min((r["anzahl_familien"] for r in ohne), default=None),
         "mindestzahl_nicht_bedingungen_ohne_smartwatch": min((r["nicht_bedingungen"] for r in ohne), default=None)}
# Optional: Einzel-Tag `elektronik` an den sort-only-Produkten (UND-Nebenwirkung abfangen)
nA = R.nots_fuer(R.fam[sw])
b, f, _ = W.schnitt(nA)
rest_ids = {p["id"] for p in b} | fix
sort_only = [p for p in f if "elektronik" not in p["_t"] and p["id"] not in fix]
nicht_gaming = [p for p in sort_only if p["productType"] != "Gaming-Zubehör"]
def kern_mit(extra):
    ids = rest_ids | {p["id"] for p in extra}
    return sum(len(R.sortmem[t] & ids) for t in SORT), {t.replace("sort-", ""): [len(R.sortmem[t]), len(R.sortmem[t] & ids)] for t in SORT}
k_alle, kd_alle = kern_mit(sort_only)
k_ng, kd_ng = kern_mit(nicht_gaming)
opt = {"sort_only_produkte": len(sort_only), "davon_typ_gaming_zubehoer": len(sort_only) - len(nicht_gaming), "davon_andere_typen": len(nicht_gaming),
       "alle_200": {"hub_nachher": len(rest_ids) + len(sort_only), "kern": k_alle, "tage_11_je_h": round((5000 - len(rest_ids) - len(sort_only)) / 264.0, 1)},
       "nur_nicht_gaming": {"hub_nachher": len(rest_ids) + len(nicht_gaming), "kern": k_ng, "tage_11_je_h": round((5000 - len(rest_ids) - len(nicht_gaming)) / 264.0, 1),
                            "tastaturen": kd_ng["tastaturen"], "computer-maeuse": kd_ng["computer-maeuse"], "kopfhoerer-ohrhoerer": kd_ng["kopfhoerer-ohrhoerer"]}}
out = K.lade(os.path.join(K.HIER, "c_rechnung.json"))
out["familien_suche"] = suche
out["optional_sort_only_tags"] = opt
json.dump(out, open(os.path.join(K.HIER, "c_rechnung.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(suche, ensure_ascii=False, indent=1))
print(json.dumps(opt, ensure_ascii=False, indent=1))
