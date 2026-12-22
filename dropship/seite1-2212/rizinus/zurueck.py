"""Stellt den Stand vor anwenden.py wieder her. Ohne SCHARF=1 nur Plan. Seit dem Schreiben Geändertes bleibt stehen."""
import json, os
from lib import *

s = json.load(open(os.path.join(HIER, "sicherung.json")))
g = json.load(open(os.path.join(HIER, "geschrieben.json")))
n = stand()
scharf = os.environ.get("SCHARF") == "1"
teile = [
    ("Ratgeber DE", n["art_de"], g["art_de"], lambda: art_body(s["art_de"])),
    ("Ratgeber FR", n["art_fr"]["body_html"]["value"], g["art_fr"], lambda: fr_setzen(ART, {"body_html": s["art_fr"]["body_html"]["value"]})),
    ("Ratgeber SEO-Titel", n["art_titel"], g["art_titel"], lambda: art_titel(s["art_titel"])),
    ("Produkt DE", n["prod_de"], g["prod_de"], lambda: prod_body(s["prod_de"])),
    ("Produkt FR", n["prod_fr"]["body_html"]["value"], g["prod_fr"], lambda: fr_setzen(PID, {"body_html": s["prod_fr"]["body_html"]["value"]})),
]
frei = [(name, f) for name, ist, soll, f in teile if ist == soll]
for name, ist, soll, _ in teile:
    print(name, "→ zurück" if ist == soll else "→ seither geändert, bleibt")
print("FR-Meta des Ratgebers → entfernen; Weiterleitung", PFAD, "→ löschen")
if scharf:
    for _, f in frei:
        f()
    # DE-Änderungen machen die FR-Fassung «veraltet»: FR mit frischem Digest nachziehen
    m = stand()
    fr_setzen(ART, {"body_html": m["art_fr"]["body_html"]["value"]})
    fr_setzen(PID, {"body_html": m["prod_fr"]["body_html"]["value"]})
    ok(q('mutation($i:ID!){translationsRemove(resourceId:$i,translationKeys:["meta_title","meta_description"],locales:["fr"]){userErrors{field message}}}', {"i": ART})["translationsRemove"])
    for r in n["redirects"]:
        ok(q("mutation($i:ID!){urlRedirectDelete(id:$i){userErrors{field message}}}", {"i": r["id"]})["urlRedirectDelete"])
    print("zurückgesetzt")
