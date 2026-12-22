#!/usr/bin/env python3
"""anwenden.py [--scharf]  – ohne Schalter Trockenlauf. Sichert vor dem ersten Schreiben nach sicherung/vorher.json (nie überschrieben)."""
import json, os, sys
from lib import *  # noqa
import texte as T

SCHARF = "--scharf" in sys.argv
SICH = os.path.join(HIER, "sicherung", "vorher.json")


def sichern():
    if os.path.exists(SICH):
        return json.load(open(SICH))
    art = artikel()
    s = {"produkte": {h: produkt(h) for h in T.PRODUKTE},
         "kollektionen": {h: koll(h) for h in (T.GLAETT["handle"], T.AROMA["handle"])},
         "artikel": {h: art[h] for h in T.RATGEBER}}
    s["aroma_reihenfolge"] = reihenfolge(s["kollektionen"][T.AROMA["handle"]]["id"])
    os.makedirs(os.path.dirname(SICH), exist_ok=True)
    json.dump(s, open(SICH, "w"), ensure_ascii=False, indent=1)
    return s


def neu_produkt(alt, p):
    html = alt["descriptionHtml"]
    i = html.index(p["schnitt"])
    return p["kopf"] + html[i:]


def plan_option(alt, p):
    if "option" not in p:
        return None
    o = alt["options"][0]
    ids = {v["name"]: v["id"] for v in o["optionValues"]}
    assert len(ids) == len(p["option"]), (alt["handle"], sorted(ids))
    return o["id"], [(ids[a], n) for a, n in p["option"]]


def neu_aroma(html):
    i = html.index("</p>") + 4
    assert html.startswith("<p>")
    return T.AROMA["kopf"] + html[i:]


def neu_artikel(body, marke, absatz):
    block = absatz
    if marke is None:
        return body.rstrip() + "\n" + block
    assert body.count(marke) >= 1, marke
    return body.replace(marke, block + marke, 1)


def main():
    s = sichern()
    for h, p in T.PRODUKTE.items():
        alt = s["produkte"][h]
        html, opt = neu_produkt(alt, p), plan_option(alt, p)
        medien = [x for x in alt["media"]["nodes"] if x]
        if "alt" in p:
            assert len(medien) == len(p["alt"]), (h, len(medien))
        assert "ß" not in html + p["titel"] + p["meta"] and len(p["titel"]) <= 62 and len(p["meta"]) <= 160, (h, len(p["meta"]))
        print("PRODUKT", h, len(p["titel"]), len(p["meta"]))
        if SCHARF:
            seo_setzen(alt["id"], html, p["titel"], p["meta"])
            if "alt" in p:
                alt_setzen([(x["id"], a) for x, a in zip(medien, p["alt"])])
            if opt:
                option_setzen(alt["id"], *opt)
            if "optname" in p:
                option_name(alt["id"], alt["options"][0]["id"], p["optname"])
    g, a = s["kollektionen"][T.GLAETT["handle"]], s["kollektionen"][T.AROMA["handle"]]
    print("KOLL", g["handle"], len(T.GLAETT["titel"]), len(T.GLAETT["meta"]))
    if SCHARF:
        koll_setzen(g["id"], T.GLAETT["html"], T.GLAETT["titel"], T.GLAETT["meta"])
        fr_setzen(g["id"], T.GLAETT["fr"])
    print("KOLL", a["handle"])
    if SCHARF:
        koll_setzen(a["id"], neu_aroma(a["descriptionHtml"]), a["seo"]["title"], a["seo"]["description"])
        fr = {t["key"]: t["value"] for t in a["translations"]}
        b = fr["body_html"]
        fr_setzen(a["id"], {"body_html": T.AROMA["kopf_fr"] + b[b.index("</p>") + 4:]})
    ids = [produkt(h) for h in T.AROMA["vorne"]]
    assert all(x and x["id"] in s["aroma_reihenfolge"] for x in ids)
    print("REIHENFOLGE", len(ids))
    if SCHARF:
        umordnen(a["id"], ziel_aroma(s["aroma_reihenfolge"], [x["id"] for x in ids]))
    for h, (marke, absatz) in T.RATGEBER.items():
        alt = s["artikel"][h]
        neu = neu_artikel(alt["body"], marke, absatz)
        assert "ß" not in absatz
        print("RATGEBER", h, len(neu) - len(alt["body"]))
        if SCHARF:
            artikel_setzen(alt["id"], neu)
    print("SCHARF geschrieben" if SCHARF else "Trockenlauf, nichts geschrieben")


if __name__ == "__main__":
    main()
