"""Unabhängige Prüfung 22.12.2026: Anker unter dem festen Kopf + Widerspruch «gut» / «locker schliessen» beheben. Ohne SCHARF=1 nur Prüfung."""
import json, os, re
from lib import *

H = 'id="ueber-nacht"'
HN = 'id="ueber-nacht" style="scroll-margin-top:90px"'
D, DN = "den Wickel gut schliessen, damit er nicht verrutscht", "den Wickel locker schliessen, damit er nichts einschnürt"
F, FN = "fermez bien la compresse pour qu'elle ne glisse pas", "fermez la compresse sans serrer"

s = stand()
g = json.load(open(os.path.join(HIER, "geschrieben.json")))
de, fr = s["art_de"], s["art_fr"]["body_html"]["value"]
assert de == g["art_de"] and fr == g["art_fr"], "seither geändert"
assert (de.count(H), fr.count(H), de.count(D), fr.count(F)) == (1, 1, 2, 2)
de, fr = de.replace(H, HN).replace(D, DN), fr.replace(H, HN).replace(F, FN)
if os.environ.get("SCHARF") != "1":
    raise SystemExit("TROCKEN ok")
art_body(de)
fr_setzen(ART, {"body_html": fr})
n = stand()
nd, nf = n["art_de"], n["art_fr"]["body_html"]["value"]
for t, neu in ((nd, DN), (nf, FN)):
    assert "scroll-margin-top" in t and t.count(neu) == 2
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S).group(1))
    assert len(ld["mainEntity"]) == 7
    for e in ld["mainEntity"]:
        assert f'<h3>{e["name"]}</h3><p>{e["acceptedAnswer"]["text"]}</p>' in t, e["name"]
assert not any(x["outdated"] for x in n["art_fr"].values())
g["art_de"], g["art_fr"] = nd, nf
json.dump(g, open(os.path.join(HIER, "geschrieben.json"), "w"), ensure_ascii=False, indent=1)
print("ok, zurückgelesen")
