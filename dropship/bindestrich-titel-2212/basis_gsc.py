#!/usr/bin/env python3
"""Basis je Versuchsprodukt aus dropship/_gsc_seiten.json (nur lesen): DE = ohne /fr/, FR getrennt. → basis_gsc.tsv"""
import collections, json, os, re, urllib.parse
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "..", "_gsc_seiten.json")))
c = collections.Counter()
for z in d["zeilen"]:
    m = re.search(r"luxestyle\.ch/(fr/)?products/([^/?#]+)", z["page"])
    if m:
        k = (urllib.parse.unquote(m.group(2)), "fr" if m.group(1) else "de")
        c[k + ("i",)] += z["impressions"]; c[k + ("k",)] += z["clicks"]
rows = [l.split("\t") for l in open(os.path.join(H, "gruppen.tsv"), encoding="utf-8").read().split("\n")[1:] if l]
with open(os.path.join(H, "basis_gsc.tsv"), "w", encoding="utf-8") as f:
    f.write(f"# Search Console {d['von']} bis {d['bis']}\ngruppe\tpid\tde_impr\tde_klicks\tfr_impr\tfr_klicks\n")
    for r in rows:
        h = r[4]
        f.write("\t".join(map(str, [r[0], r[1], c[h, "de", "i"], c[h, "de", "k"], c[h, "fr", "i"], c[h, "fr", "k"]])) + "\n")
for g in "BK":
    v = [c[r[4], "de", "i"] for r in rows if r[0] == g]
    print(g, "DE-Impr", sum(v), "sichtbar", sum(x > 0 for x in v), "FR-Impr", sum(c[r[4], "fr", "i"] for r in rows if r[0] == g), "Klicks", sum(c[r[4], l, "k"] for r in rows if r[0] == g for l in ("de", "fr")))
