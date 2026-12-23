#!/usr/bin/env python3
"""«Selbst gestalten»: Übersichtsseiten auf echte Suchbegriffe, falsche Versprechen raus, DE + FR (23.12.2026).
ohne Schalter = Trockenlauf · --scharf · --zurueck (stellt nur zurück, was seither niemand geändert hat). Bericht: BERICHT.md"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../automation'))
from seo_autopilot import gql
SICH = os.path.join(H, 'vorher.json'); P = '/products/'; IPH = P + 'hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten'
def a(h, t, fr=False): return f'<a href="{"/fr" if fr else ""}{h}">{t}</a>'
DE_ENDE = ('<p>So geht es: Produkt und Ausführung wählen, Foto oder Text im Editor platzieren, Druckvorschau prüfen, bestellen. Gedruckt wird ab einem Stück und erst nach deiner Bestellung. '
           'Die Lieferung in der Schweiz dauert 10–20 Werktage, der Versand ist ab CHF 50 nach Rabatt gratis. Gestaltete Artikel sind von der Rückgabe ausgenommen, bei Druckfehlern gibt es Ersatz.</p>')
FR_ENDE = ('<p>Comment faire : choisis le produit et la version, place ta photo ou ton texte dans l’éditeur, vérifie l’aperçu et commande. Chaque article est imprimé à la commande, dès une pièce. '
           'La livraison en Suisse prend 10 à 20 jours ouvrables ; elle est gratuite dès CHF 50 après réduction. Les articles personnalisés ne sont pas repris, mais remplacés en cas de défaut d’impression.</p>')
T = {
 'sg-accessoires': {
  'title': 'Handyhülle & Sticker selbst gestalten', 'seo': ('Handyhülle selbst gestalten: iPhone & Samsung | LuxeStyle', 'Handyhülle selbst gestalten mit eigenem Foto oder Text: iPhone 14 bis 17 und Samsung Galaxy S20 bis S26. Druckvorschau prüfen, ab einem Stück bestellen.'),
  'html': f'<p>Gestalte deine Handyhülle mit einem Foto, einem Namen oder deinem Motiv. Die {a(IPH, "iPhone-Hülle")} gibt es für Modelle vom iPhone 14 bis zum iPhone 17 als Hartschale, als Hartschale mit MagSafe und als klare Hülle. Die {a(P+"samsung-huelle-selbst-gestalten", "Samsung-Hülle")} passt je nach Auswahl auf Galaxy S20 bis S26. Dazu gibt es {a(P+"kiss-cut-aufkleber-selbst-gestalten", "Aufkleber mit Konturschnitt")} in vier Grössen.</p>' + DE_ENDE,
  'fr': {'title': 'Coque & stickers à personnaliser', 'meta_title': 'Coque personnalisée iPhone & Samsung | LuxeStyle', 'meta_description': 'Crée ta coque avec ta photo ou ton texte : iPhone 14 à 17 et Samsung Galaxy S20 à S26. Vérifie l’aperçu et commande dès une pièce.',
   'body_html': f'<p>Personnalise ta coque avec une photo, un prénom ou ton propre motif. La {a(IPH, "coque iPhone", 1)} existe pour les modèles iPhone 14 à iPhone 17 : coque rigide, coque rigide avec MagSafe ou coque transparente. La {a(P+"samsung-huelle-selbst-gestalten", "coque Samsung", 1)} convient, selon le choix, aux Galaxy S20 à S26. Il y a aussi des {a(P+"kiss-cut-aufkleber-selbst-gestalten", "stickers découpés à la forme", 1)} en quatre formats.</p>' + FR_ENDE}},
 'sg-trinken': {
  'title': 'Tasse & Trinkflasche selbst gestalten', 'seo': ('Tasse bedrucken & Trinkflasche personalisieren | LuxeStyle', 'Tasse bedrucken mit Foto oder Text in 325, 444 oder 591 ml, dazu eine Edelstahl-Trinkflasche mit eigenem Motiv. Druckvorschau prüfen, ab einem Stück.'),
  'html': f'<p>Bedrucke eine Tasse mit deinem Foto, einem Namen oder einem Spruch. Die {a(P+"tasse-zum-selbstgestalten", "Tasse zum Selbstgestalten")} gibt es mit 325 und 444 ml, die {a(P+"keramik-tasse-selbst-gestalten", "Keramik-Tasse")} zusätzlich mit 591 ml. Für unterwegs personalisierst du die {a(P+"edelstahl-trinkflasche-mit-strohhalm-selbst-gestalten", "Edelstahl-Trinkflasche mit Strohhalm")}.</p>' + DE_ENDE,
  'fr': {'title': 'Tasse & gourde à personnaliser', 'meta_title': 'Tasse personnalisée & gourde avec photo | LuxeStyle', 'meta_description': 'Tasse personnalisée avec photo ou texte en 325, 444 ou 591 ml, et gourde en acier inoxydable avec ton motif. Aperçu avant impression, dès une pièce.',
   'body_html': f'<p>Imprime une tasse avec ta photo, un prénom ou une phrase. La {a(P+"tasse-zum-selbstgestalten", "tasse à personnaliser", 1)} existe en 325 et 444 ml, la {a(P+"keramik-tasse-selbst-gestalten", "tasse en céramique", 1)} aussi en 591 ml. Pour les déplacements, personnalise la {a(P+"edelstahl-trinkflasche-mit-strohhalm-selbst-gestalten", "gourde en acier inoxydable avec paille", 1)}.</p>' + FR_ENDE}},
 'sg-bekleidung': {
  'title': 'T-Shirt & Hoodie selbst gestalten', 'seo': ('T-Shirt bedrucken, Pullover & Hoodie gestalten | LuxeStyle', 'T-Shirt bedrucken ab einem Stück: eigenes Foto oder Text im Editor platzieren und Vorschau prüfen. Dazu Sweatshirt und Bio-Hoodie, je nach Modell bis 5XL.'),
  'html': f'<p>Bedrucke ein T-Shirt, einen Pullover oder einen Hoodie mit deinem Foto, Text oder Motiv. Das {a(P+"shirt-zum-selbstgestalten", "T-Shirt in Weiss, Schwarz oder Marineblau")} gibt es von S bis 2XL, das {a(P+"klassisches-unisex-t-shirt-selbst-gestalten", "weisse Unisex-T-Shirt")} von S bis 5XL. Beim {a(P+"unisex-t-shirt-selbst-gestalten", "Unisex-T-Shirt")} wählst du zwischen Ringgarn-, Bio- und Heavyweight-Baumwolle. Für kühlere Tage gibt es {a(P+"unisex-hoodie-selbst-gestalten", "Sweatshirt und Bio-Hoodie")}.</p>' + DE_ENDE,
  'fr': {'title': 'T-shirt & hoodie à personnaliser', 'meta_title': 'T-shirt personnalisé, sweat & hoodie | LuxeStyle', 'meta_description': 'T-shirt personnalisé dès une pièce : place ta photo ou ton texte et vérifie l’aperçu. Sweatshirt et hoodie bio aussi, tailles jusqu’à 5XL selon le modèle.',
   'body_html': f'<p>Imprime un t-shirt, un sweat ou un hoodie avec ta photo, ton texte ou ton motif. Le {a(P+"shirt-zum-selbstgestalten", "t-shirt blanc, noir ou bleu marine", 1)} existe de S à 2XL, le {a(P+"klassisches-unisex-t-shirt-selbst-gestalten", "t-shirt unisexe blanc", 1)} de S à 5XL. Pour le {a(P+"unisex-t-shirt-selbst-gestalten", "t-shirt unisexe", 1)}, tu choisis entre coton ringspun, coton bio et coton épais. Pour les jours plus frais, il y a le {a(P+"unisex-hoodie-selbst-gestalten", "sweatshirt et le hoodie bio", 1)}.</p>' + FR_ENDE}},
 'sg-wohnen': {
  'title': 'Poster, Notizbuch & Mauspad selbst gestalten', 'seo': ('Poster drucken, Notizbuch & Mauspad gestalten | LuxeStyle', 'Poster mit eigenem Foto drucken: Papier, Leinwand oder mit Rahmen. Dazu ein personalisiertes Notizbuch und ein Mauspad mit deinem Motiv, ab einem Stück.'),
  'html': f'<p>Bring dein Foto an die Wand oder auf den Schreibtisch. Das {a(P+"poster-zum-selbstgestalten", "Poster")} gibt es auf mattem Papier, Fotopapier, Leinwand oder mit Rahmen, je nach Ausführung von 30 × 40 bis 70 × 100 cm. Beim {a(P+"spiral-notizbuch-selbst-gestalten", "Spiral-Notizbuch")} gestaltest du Vorder- und Rückseite, das {a(P+"mauspad-selbst-gestalten", "Mauspad")} bedruckst du mit Foto, Text oder Motiv.</p>' + DE_ENDE,
  'fr': {'title': 'Poster, carnet & tapis de souris à personnaliser', 'meta_title': 'Poster photo, carnet & tapis de souris | LuxeStyle', 'meta_description': 'Poster avec ta photo : papier, toile ou cadre. Et un carnet personnalisé ou un tapis de souris avec ton motif, dès une pièce.',
   'body_html': f'<p>Mets ta photo au mur ou sur ton bureau. Le {a(P+"poster-zum-selbstgestalten", "poster", 1)} existe sur papier mat, papier photo, toile ou avec cadre, selon la version de 30 × 40 à 70 × 100 cm. Pour le {a(P+"spiral-notizbuch-selbst-gestalten", "carnet à spirale", 1)}, tu crées la couverture et le dos ; le {a(P+"mauspad-selbst-gestalten", "tapis de souris", 1)} s’imprime avec une photo, un texte ou un motif.</p>' + FR_ENDE}},
 'sg-taschen': {'title': 'Stofftasche & Umhängetasche selbst gestalten', 'seo': ('Stofftasche bedrucken & Taschen gestalten | LuxeStyle', 'Stofftasche bedrucken mit eigenem Foto oder Text: Beutel aus Bio-Baumwolle, Allover-Stoffbeutel oder Umhängetasche. Druckvorschau prüfen, ab einem Stück.'),
  'fr': {'title': 'Sac en tissu & sac bandoulière à personnaliser'}},
 'selbst-gestalten-1': {'title': 'Personalisierte Geschenke selbst gestalten', 'seo': ('Personalisierte Geschenke mit Foto oder Text | LuxeStyle', 'Personalisierte Geschenke selbst gestalten: Handyhülle, Tasse, T-Shirt, Poster oder Notizbuch mit deinem Foto oder Text. Druckvorschau prüfen und bestellen.'),
  'fr': {'title': 'Cadeaux personnalisés à créer'}},
}
WOHNEN = ['mauspad-selbst-gestalten', 'spiral-notizbuch-selbst-gestalten']
Q = 'query($h:String!){collectionByHandle(handle:$h){id title descriptionHtml seo{title description} translations(locale:"fr"){key value outdated}}}'
lies = lambda h: gql(Q, {'h': h})['collectionByHandle']
def fehler(r, k):
    e = r[k]['userErrors']
    if e: sys.exit(str(e))
def fr_setzen(gid, werte):
    d = {c['key']: c['digest'] for c in gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}', {'i': gid})['translatableResource']['translatableContent']}
    fehler(gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}', {'i': gid, 't': [{'locale': 'fr', 'key': k, 'value': v, 'translatableContentDigest': d[k]} for k, v in werte.items() if k in d]}), 'translationsRegister')
def main():
    scharf, zur = '--scharf' in sys.argv, '--zurueck' in sys.argv
    for h, t in T.items():
        s, m = t['seo']; assert len(s) <= 60 and len(m) <= 160, (h, len(s), len(m))
        f = t['fr']; assert len(f.get('meta_title', '')) <= 60 and len(f.get('meta_description', '')) <= 160, h
        assert 'ß' not in json.dumps(t, ensure_ascii=False)
        if not (scharf or zur): print(h, len(s), len(m), len(f.get('meta_title', '')), len(f.get('meta_description', '')))
    if not (scharf or zur): return
    if scharf and not os.path.exists(SICH): json.dump({h: lies(h) for h in T}, open(SICH, 'w'), ensure_ascii=False, indent=1)
    S = json.load(open(SICH))
    for h, t in T.items():
        c = lies(h); w = S[h]
        if zur and c['title'] != t['title']: print(h, 'inzwischen geändert, übersprungen'); continue
        ein = {'id': c['id'], 'title': w['title'] if zur else t['title'], 'seo': w['seo'] if zur else {'title': t['seo'][0], 'description': t['seo'][1]}}
        if 'html' in t: ein['descriptionHtml'] = w['descriptionHtml'] if zur else t['html']
        fehler(gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}', {'i': ein}), 'collectionUpdate')
        alt = {x['key']: x['value'] for x in w['translations']}
        neu = alt if zur else {**{k: v for k, v in alt.items() if k in ('body_html', 'meta_title', 'meta_description')}, **t['fr']}
        if zur:
            weg = [k for k in t['fr'] if k not in alt]
            if weg: fehler(gql('mutation($i:ID!,$k:[String!]!){translationsRemove(resourceId:$i,translationKeys:$k,locales:["fr"]){userErrors{message}}}', {'i': c['id'], 'k': weg}), 'translationsRemove')
        fr_setzen(c['id'], neu); n = lies(h); fr = {x['key']: x for x in n['translations']}
        print(h, 'DE', n['title'] == ein['title'] and n['seo']['title'] == ein['seo']['title'], 'FR', all(fr.get(k, {}).get('value') == v and not fr[k]['outdated'] for k, v in neu.items()))
    for p in WOHNEN:
        i = gql('query($h:String!){productByHandle(handle:$h){id}}', {'h': p})['productByHandle']['id']; k = 'tagsRemove' if zur else 'tagsAdd'
        fehler(gql('mutation($i:ID!,$t:[String!]!){%s(id:$i,tags:$t){userErrors{message}}}' % k, {'i': i, 't': ['sg-wohnen']}), k)
if __name__ == '__main__': main()
