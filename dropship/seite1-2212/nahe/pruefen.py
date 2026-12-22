#!/usr/bin/env python3
"""Liest alles live zurück und vergleicht mit texte.py und der Sicherung (nur lesend). Exit 1 bei Abweichung."""
import json, re, sys
from lib import *  # noqa
import texte as T
from anwenden import SICH, neu_produkt, neu_artikel, neu_aroma

s = json.load(open(SICH))
fehler = []
norm = lambda h: re.sub(r"\s+", "", h or "")


def p(ok, was):
    if not ok:
        fehler.append(was)


for h, soll in T.PRODUKTE.items():
    alt, ist = s["produkte"][h], produkt(h)
    p(norm(ist["descriptionHtml"]) == norm(neu_produkt(alt, soll)), h + " Text")
    p(ist["seo"] == {"title": soll["titel"], "description": soll["meta"]}, h + " SEO")
    p(ist["title"] == alt["title"], h + " Produkttitel verändert")
    preis = lambda x: sorted((v["id"], v["sku"], v["price"]) for v in x["variants"]["nodes"])
    p(preis(ist) == preis(alt), h + " SKU/Preis verändert")
    if "option" in soll:
        p([v["name"] for v in ist["options"][0]["optionValues"]] == [n for _, n in soll["option"]], h + " Optionswerte")
        print(h, "erste Variante:", ist["variants"]["nodes"][0]["title"])
    p(ist["options"][0]["name"] == soll.get("optname", alt["options"][0]["name"]), h + " Optionsname")
    if "alt" in soll:
        p([x["alt"] for x in ist["media"]["nodes"] if x] == soll["alt"], h + " Alt-Texte")
for h in (T.GLAETT["handle"], T.AROMA["handle"]):
    ist = koll(h)
    fr = {t["key"]: t for t in ist["translations"]}
    p(ist["descriptionHtml"].startswith("<p>") and norm(ist["descriptionHtml"]) == norm(T.GLAETT["html"] if h == T.GLAETT["handle"] else neu_aroma(s["kollektionen"][h]["descriptionHtml"])), h + " Text")
    p("body_html" in fr and not fr["body_html"]["outdated"], h + " FR")
    print(h, "FR veraltet:", [k for k, t in fr.items() if t["outdated"]])
    if h == T.GLAETT["handle"]:
        p(ist["seo"] == {"title": T.GLAETT["titel"], "description": T.GLAETT["meta"]}, h + " SEO")
    else:
        p(ist["seo"] == s["kollektionen"][h]["seo"], h + " SEO unverändert")
        p("ls-verwandt" in ist["descriptionHtml"], h + " ls-verwandt")
        jetzt = reihenfolge(ist["id"])
        vorne = [produkt(x)["id"] for x in T.AROMA["vorne"]]
        p(jetzt[:len(vorne)] == vorne, h + " Reihenfolge")
        p(jetzt == ziel_aroma(s["aroma_reihenfolge"], vorne), h + " Reihenfolge des Rests")
        p(sorted(jetzt) == sorted(s["aroma_reihenfolge"]), h + " Mitglieder")
art = artikel()
for h, (marke, absatz) in T.RATGEBER.items():
    p(norm(art[h]["body"]) == norm(neu_artikel(s["artikel"][h]["body"], marke, absatz)), h + " Ratgeber")
print("FEHLER: " + "; ".join(fehler) if fehler else "alles wie vorgesehen, 0 Abweichungen")
sys.exit(1 if fehler else 0)
