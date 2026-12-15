#!/usr/bin/env python3
"""fr_theme_luecken.py — sichtbare Theme-Texte ohne französische Übersetzung (15.12.2026).

Anlass: auf /fr/ standen «Ähnliche Produkte», «Versand & Lieferung», «Rückgabe & Umtausch», «Mehr aus … ansehen» (Produktvorlagen
lxszene + viele-varianten), der 404-Text und «Alle anzeigen» auf Deutsch, dazu «ne peux pas» im Warenkorb-Fehlertext.
13 Lücken + 1 Grammatikfehler am 15.12. geschlossen (dropship/_fr_theme_luecken_1512.json).

Zählt Schlüssel des Live-Themes, deren Quelle sichtbarer deutscher Text ist (Überschrift/Text/Knopf, keine Bilder/Links/Listen/
Liquid-Platzhalter, keine unbenutzten Vorlagen) und die KEINE fr-Übersetzung haben. Schreibt nichts.
  python3 tools/fr_theme_luecken.py              → letzte Zeile «FR-THEME: n Lücken» (⚠️ davor bei n > 0)
  python3 tools/fr_theme_luecken.py --selbsttest → Filter gegen echte Fälle (kein Netz)
"""
import re, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "automation"))

THEME = "gid://shopify/OnlineStoreTheme/214565814663"
NICHT_KEY = re.compile(r'(image|video|_url|\.link|logo|collection_exclude|lxh_freisteller|poster_|legacy|password\.json|^shopify\.|^settings)', re.I)
DE_WORT = re.compile(r'[äöüÄÖÜ]|\b(und|mit|aus|alle|anzeigen|ansehen|unsere?|ähnliche|versand|lieferung|rückgabe|umtausch|oder|direkt|mehr|jetzt|entdecken|warenkorb|kaufen)\b', re.I)


def sichtbar_deutsch(key, wert):
    if NICHT_KEY.search(key) or key.endswith('_fr') or re.search(r'\.fr:', key):
        return False
    t = re.sub(r'<[^>]+>', ' ', wert or '')
    t = re.sub(r'\{\{.*?\}\}|\{%.*?%\}', ' ', t)
    return bool(re.search(r'[A-Za-zÄÖÜäöü]{3}', t)) and bool(DE_WORT.search(t))


def selbsttest():
    faelle = [
        ("section.product.lxszene.json.product_recommendations_qggXJq.text_cbcgyb.text:2tx", "<h3>Ähnliche Produkte</h3>", True),
        ("section.product.viele-varianten.json.main.product-details__accordion_xfeWHx__accordion_row_rnWFPw.heading:1", "Versand & Lieferung", True),
        ("section.404.json.main.text_kat404.text:2uy", "<p>Oder direkt zu: <a href='/x'>Damenmode</a></p>", True),
        ("section.page.selbst-gestalten.json.pod_produkte.static-header__product_list_button_MWeP9V.label:2e", "Alle anzeigen", True),
        ("section.product.json.main.product-details__group_icgrde__text_xrnftG.text:3i", "{{ closest.product.title }}", False),
        ("section.index.json.luxe_home.worlds_men_image:3b", "shopify://shop_images/x.png", False),
        ("section.product.json.product_recommendations_qggXJq.collection_exclude:12", "frontpage,all,alle-produkte", False),
        ("section.index.lxstory.json.lx_story.kapitel_1.zeile_fr:1z", "Une lumière chaleureuse", False),
        ("section.page.outfit-helfer.json.main.piece_d0.fr:4v", "Haut bleu ciel", False),
        ("section.password.json.main.text.text:24", "Opening soon", False),
    ]
    f = [(k, w) for k, w, soll in faelle if sichtbar_deutsch(k, w) != soll]
    print("SELBSTTEST", "OK" if not f else f"FEHLER {f}", f"({len(faelle)} Fälle)")
    return 0 if not f else 1


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    from kaufwille_zeile import gql
    try:
        q = gql('query($id:ID!){translatableResource(resourceId:$id){translatableContent{key value} translations(locale:"fr"){key}}}', {"id": THEME})
        r = q["translatableResource"]
    except Exception as e:
        print(f"FR-THEME: unklar (Abfrage: {e})"); sys.exit(2)
    fr = {t["key"] for t in r["translations"]}
    alle = {c["key"].split(":")[0] for c in r["translatableContent"]}
    def hat_fr_zwilling(k):   # Felder mit eigenem FR-Feld (lx_story …_fr, outfit-helfer piece_x.de/.fr) wählt das Theme selbst
        b = k.split(":")[0]
        return (b + "_fr") in alle or (b.endswith(".de") and b[:-3] + ".fr" in alle)
    luecken = [c for c in r["translatableContent"] if c["key"] not in fr and sichtbar_deutsch(c["key"], c["value"]) and not hat_fr_zwilling(c["key"])]
    for c in luecken[:20]:
        print(f"  {c['key'][:90]} | {re.sub('<[^>]+>', ' ', c['value'])[:60]}")
    print(f"{'⚠️ ' if luecken else ''}FR-THEME: {len(luecken)} Lücken (sichtbarer deutscher Theme-Text ohne fr-Übersetzung)")


if __name__ == "__main__":
    main()
