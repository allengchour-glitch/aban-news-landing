#!/usr/bin/env python3
"""ohrloch_piercing_1712.py — zwei «ohne Piercing»-Falschversprechen korrigieren (17.12.2026, Prüfer-Befund zu Folgeaufgabe 24).
Fotos einzeln gesichtet (Kontaktbogen): Papillon = Ohrstecker (Rose/Schmetterling, kein Cuff), Herz-Clip = Klapp-Huggies (Scharnier, Bild 1/6).
Standard = Trockenlauf. SCHARF=1 schreibt (Sicherung dropship/ohrclip-rest-1712/piercing_vorher.json), --zurueck spielt die Sicherung zurück."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql
SICH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dropship", "ohrclip-rest-1712", "piercing_vorher.json")
Q = '{product(id:"%s"){id handle title tags seo{title description} descriptionHtml media(first:20){nodes{id alt}}}}'
M_P = 'mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id title} userErrors{field message}}}'
M_M = 'mutation($pid:ID!,$m:[UpdateMediaInput!]!){productUpdateMedia(productId:$pid,media:$m){mediaUserErrors{field message}}}'
ERSATZ = {
 "gid://shopify/Product/15412964786561": {"titel": ("Ear-Cuffs «Papillon» – blauer Schmetterling", "Ohrstecker «Papillon» – blauer Schmetterling"),
   "text": [("<strong>Ohne Piercing, voller Wirkung.</strong> Die «Papillon»-Ear-Cuffs", "<strong>Kleine Stecker, volle Wirkung.</strong> Die «Papillon»-Ohrstecker"),
            ("<li>📎 Ear-Cuff ohne Piercing</li>", "<li>📎 Ohrstecker für Ohrlöcher</li>")],
   "seo": ("Ohrstecker «Papillon» – blauer Schmetterling", "Ohrstecker Papillon · blauer Schmetterling und Rose, für Ohrlöcher. Gratis-Versand ab CHF 50, 30 Tage Rückgabe."),
   "alt": ("Ear-Cuffs", "Ohrstecker"), "tags_weg": ["sort-creolen-ohrclips"]},
 "gid://shopify/Product/16767162777991": {"titel": ("Herzförmiger Strass-Ohrknochen-Clip", "Herzförmige Strass-Huggie-Ohrringe"),
   "text": [("Für einen dezenten Glanz am Ohr brauchst du diesen Clip, der ohne Piercing getragen wird.", "Für einen dezenten Glanz am Ohr: Huggie-Ohrringe mit Klappverschluss, für Ohrlöcher."),
            ("Der Clip eignet sich für den Ohrknochen und wird als Paar geliefert.", "Die Huggies sitzen eng am Ohrläppchen und werden als Paar geliefert."),
            ("<li>Kein Piercing nötig</li>", "<li>Klappverschluss, für Ohrlöcher</li>")],
   "seo": ("Herzförmige Strass-Huggie-Ohrringe | LuxeStyle CH", "Huggie-Ohrringe mit Klappverschluss für Ohrlöcher: Herz- und Kreis-Motiv mit Strasssteinen, Edelstahl vergoldet."),
   "alt": ("Herzförmiger Strass-Ohrknochen-Clip", "Herzförmige Strass-Huggie-Ohrringe"), "tags_weg": ["sonnenbrille"]},
}
def lies(i): return gql(Q % i)["product"]
def main():
    scharf = os.environ.get("SCHARF") == "1"
    if "--zurueck" in sys.argv:
        alt = json.load(open(SICH))
        for i, p in alt.items():
            print("zurück", p["handle"])
            if scharf:
                gql(M_P, {"p": {"id": i, "title": p["title"], "descriptionHtml": p["descriptionHtml"], "seo": p["seo"], "tags": p["tags"]}})
                gql(M_M, {"pid": i, "m": [{"id": n["id"], "alt": n["alt"]} for n in p["media"]["nodes"]]})
        return
    vorher = {i: lies(i) for i in ERSATZ}
    for i, e in ERSATZ.items():
        p = vorher[i]; assert p["title"] == e["titel"][0], p["title"]
        h = p["descriptionHtml"]
        for a, n in e["text"]:
            assert h.count(a) == 1, (p["handle"], a); h = h.replace(a, n)
        tags = [t for t in p["tags"] if t not in e["tags_weg"]]
        media = [{"id": n["id"], "alt": (n["alt"] or "").replace(*e["alt"])} for n in p["media"]["nodes"] if e["alt"][0] in (n["alt"] or "")]
        print(p["handle"], "→", e["titel"][1], "| Textstellen", len(e["text"]), "| Alts", len(media), "| Tags weg", e["tags_weg"])
        if not scharf: continue
        os.makedirs(os.path.dirname(SICH), exist_ok=True); json.dump(vorher, open(SICH, "w"), ensure_ascii=False, indent=1)
        r = gql(M_P, {"p": {"id": i, "title": e["titel"][1], "descriptionHtml": h, "seo": {"title": e["seo"][0], "description": e["seo"][1]}, "tags": tags}})
        assert not r["productUpdate"]["userErrors"], r
        if media:
            r = gql(M_M, {"pid": i, "m": media}); assert not r["productUpdateMedia"]["mediaUserErrors"], r
        n = lies(i)
        ok = n["title"] == e["titel"][1] and n["descriptionHtml"] == h and all(e["alt"][0] not in (m["alt"] or "") for m in n["media"]["nodes"]) and not set(e["tags_weg"]) & set(n["tags"])
        print("  zurückgelesen:", "gleich" if ok else "ABWEICHUNG")
if __name__ == "__main__": main()
