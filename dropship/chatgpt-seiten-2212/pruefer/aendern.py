#!/usr/bin/env python3
"""Prüfer 22.12.2026, falsche Sätze in Kollektionstexten:
- selbst-gestalten (IT): «Magneti da CHF 16.90», der Magnet ist aber Entwurf → Aufkleber ab CHF 17.90
- bestseller-premium-heroes (DE): nannte Bügeltransfers, die es nicht mehr gibt; IT versprach «7-14 giorni lavorativi» → Fassung wie DE
Trockenlauf ohne Schalter; --scharf schreibt; --zurueck [--scharf] stellt sicherung.json zurück (nur Texte, die noch unseren Stand tragen)."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../automation"))
from seo_autopilot import gql
F = os.path.join(H, "sicherung.json"); S = json.load(open(F)) if os.path.exists(F) else {}
IT_BEST = ('<p>Scopri una selezione di prodotti del nostro assortimento, tra cui adesivi, illuminazione e tecnologia per la vita di tutti i giorni. Confronta le versioni e i dati sulla rispettiva pagina prodotto.</p>'
           '<p>🚚 Tempi di consegna su ogni pagina prodotto · Spedizione gratuita in Svizzera da CHF 50 · ↩️ 30 giorni per il reso · –10 % con il codice WELCOME10</p>')
T = [("selbst-gestalten", "it", lambda v: v.replace("Magneti da CHF 16.90, tazze da", "Adesivi da CHF 17.90, tazze da")),
     ("bestseller-premium-heroes", "de", lambda v: v.replace("darunter Sticker und Bügeltransfers, Beleuchtung und Technik", "darunter Sticker, Beleuchtung und Technik")),
     ("bestseller-premium-heroes", "it", lambda v: IT_BEST)]
def lies(h, l):
    c = gql('query($h:String!){collectionByHandle(handle:$h){id descriptionHtml}}', {"h": h})["collectionByHandle"]
    t = gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest} translations(locale:"it"){key value outdated}}}', {"i": c["id"]})["translatableResource"]
    x = next((y for y in t["translations"] if y["key"] == "body_html"), {"value": None, "outdated": None})
    return c["id"], c["descriptionHtml"] if l == "de" else x["value"], l == "it" and x["outdated"], next(k["digest"] for k in t["translatableContent"] if k["key"] == "body_html")
def schreib(h, l, n):
    i, _, _, dg = lies(h, l)
    if l == "de": r = gql('mutation($c:CollectionInput!){collectionUpdate(input:$c){userErrors{message}}}', {"c": {"id": i, "descriptionHtml": n}})["collectionUpdate"]
    else: r = gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}', {"i": i, "t": [{"locale": l, "key": "body_html", "value": n, "translatableContentDigest": dg}]})["translationsRegister"]
    assert not r["userErrors"], r
    _, w, o, _ = lies(h, l); print("  zurückgelesen", w == n, "· veraltet:", o)
zu, scharf = "--zurueck" in sys.argv, "--scharf" in sys.argv
for h, l, f in T:
    v, k = lies(h, l)[1], f"{h}/{l}"
    if zu: n = S[k] if k in S and v == f(S[k]) else None
    else: n = f(v) if f(v) != v else None
    print(k, "nichts zu tun" if n is None else ("zurück" if zu else "ändern") + ("" if scharf else " (Trockenlauf)"))
    if n is None or not scharf: continue
    if not zu: S.setdefault(k, v); json.dump(S, open(F, "w"), ensure_ascii=False, indent=1)
    schreib(h, l, n)
