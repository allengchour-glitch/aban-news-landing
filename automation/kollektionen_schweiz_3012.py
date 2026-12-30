#!/usr/bin/env python3
"""Einmal-Lauf 30.12.2026: Kollektionen zur eigenen Druckware auf Suchbegriffe (Google CH je Monat: «schweiz t-shirt» 590, im Juni/Juli 1'900; «schweizer souvenirs» 480; «laptop sticker» 320;
«mitbringsel aus der schweiz» 210; «schweizer tasse» 110) mit wahren Angaben. Sicherung dropship/_kollektionen_schweiz_3012.json. SCHARF=1 schreibt, --zurueck stellt die drei alten Texte wieder her."""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); SICH = os.path.join(H, '../dropship/_kollektionen_schweiz_3012.json')
from kaufwille_zeile import gql
P = lambda h, t: f'<a href="/products/{h}">{t}</a>'
K = lambda h, t: f'<a href="/collections/{h}">{t}</a>'
N = {
 'schweiz-edition': dict(title='Schweizer Souvenirs & Mitbringsel', st='Schweizer Souvenirs & Mitbringsel mit Mundart', sd='Mitbringsel aus der Schweiz: T-Shirts, Tassen, Magnete, Kissen und Sticker mit Matterhorn, Edelweiss und Mundart wie «Grüezi mitenand».',
  html=f'''<p>Souvenirs mit Motiven, die man hier kennt: Matterhorn, Edelweiss, Steinbock, Alphorn und Kuhglocke. Dazu Mundart, über die auch Freunde im Ausland schmunzeln: «Grüezi mitenand», «Chuchichäschtli» oder einfach «Hä?».</p>
<h2>Welches Mitbringsel passt?</h2>
<ul><li><strong>Für den Koffer:</strong> {K('sticker-aufkleber', 'Sticker')} und Magnete sind klein, leicht und gehen nicht kaputt.</li>
<li><strong>Bei Heimweh:</strong> Eine {K('tassen-kaffeebecher-motive', 'Tasse mit Mundart')}, auf beiden Seiten bedruckt.</li>
<li><strong>Zum Anziehen:</strong> {K('schweiz-t-shirts', 'Schweiz T-Shirts')} aus Baumwolle, von S bis 2XL.</li>
<li><strong>Für zu Hause:</strong> Kissen und Poster mit Bergen, Chalet oder Fondue.</li></ul>
<h2>Gut zu wissen</h2>
<p>Die Motive auf T-Shirts, Tassen, Taschen, Kissen und Stickern haben wir selbst gestaltet. Bedruckt wird erst nach deiner Bestellung. Plane darum 10 bis 20 Werktage ein, T-Shirts sind meist nach 7 bis 14 Werktagen da. Wir liefern in die Schweiz und nach Liechtenstein.</p>'''),
 'tassen-kaffeebecher-motive': dict(title='Schweizer Tassen mit Motiv', st='Schweizer Tassen mit Motiv & Mundart', sd='Schweizer Tassen mit Matterhorn, Edelweiss, Bernhardiner oder Mundart wie «Hoi zäme». Keramik, 325 oder 444 ml, auf beiden Seiten bedruckt.',
  html=f'''<p>Weisse Keramiktassen mit Schweizer Motiven: Matterhorn, Edelweiss, Steinbock, Bernhardiner oder ein Wort in Mundart. Das Motiv ist auf beiden Seiten gedruckt, du siehst es also mit der linken und der rechten Hand.</p>
<h2>Welche Grösse?</h2>
<ul><li><strong>325 ml:</strong> 9,6 cm hoch, für Kaffee und Tee am Morgen.</li><li><strong>444 ml:</strong> 11,9 cm hoch, für alle, die gern eine grosse Tasse vor sich haben.</li></ul>
<h2>Gut zu wissen</h2>
<p>Die Tassen dürfen in die Spülmaschine und in die Mikrowelle. Sie werden erst nach deiner Bestellung bedruckt und sind nach 10 bis 20 Werktagen da. Mehr mit Schweizer Motiven: {K('schweiz-edition', 'Souvenirs & Mitbringsel')} und {K('schweiz-t-shirts', 'Schweiz T-Shirts')}.</p>'''),
 'sticker-aufkleber': dict(title='Sticker & Aufkleber', st='Laptop-Sticker & Aufkleber mit über 250 Motiven', sd='Laptop-Sticker aus Vinyl: Tiere, Blumen, Sprüche und Schweizer Motive. Entlang des Motivs geschnitten, in 7,6, 10 und 14 cm.',
  html=f'''<p>Über 250 Sticker mit eigenen Motiven: Tiere, Blumen, Essen, Sternzeichen, Sprüche und typisch Schweizerisches wie Steinbock, Edelweiss und «Grüezi mitenand».</p>
<h2>So sind die Sticker</h2>
<ul><li><strong>Schnitt:</strong> Sie sind entlang des Motivs geschnitten und haben einen schmalen weissen Rand.</li><li><strong>Grösse:</strong> 7,6, 10 oder 14 cm. Das Mass gilt für die längere Seite, die genaue Grösse zeigt das Bild mit der Kreditkarte.</li><li><strong>Material:</strong> Blickdichtes Vinyl.</li></ul>
<h2>Wo halten sie?</h2>
<p>Auf glatten, sauberen Flächen: Laptop, Notizbuch, Koffer, Handyhülle. Die Sticker werden erst nach deiner Bestellung gedruckt und sind nach 10 bis 20 Werktagen da. Mit eigenem Bild geht es auch: {K('sg-accessoires', 'Sticker selbst gestalten')}.</p>
<!-- ls-verwandt --><p class="ls-verwandt-eltern">Zur Übersicht: <a href="/collections/basteln-diy">Basteln &amp; DIY</a></p><!-- /ls-verwandt -->'''),
 'schweiz-t-shirts': dict(title='Schweiz T-Shirts', st='Schweiz T-Shirts für Damen & Herren', sd='T-Shirts mit Schweizer Motiven: Matterhorn, Steinbock, Edelweiss und Mundart. 100 % Baumwolle, Unisex, S bis 2XL, Versand gratis.',
  html=f'''<p>Weisse T-Shirts mit Schweizer Motiven: Steinbock, Edelweiss, Matterhorn, Bernhardiner oder ein Wort, das nur wir verstehen. Alle sind aus reiner Baumwolle und haben einen Unisex-Schnitt.</p>
<h2>Welches Shirt wofür?</h2>
<ul><li><strong>Für den 1. August:</strong> {P('shirt-1-august', '«1. August» mit Bergen und Feuerwerk')} oder {P('shirt-edelweiss-line', '«Edelweiss»')}.</li>
<li><strong>Für deine Stadt:</strong> {P('shirt-baern', '«Bärn»')}, {P('shirt-basel', '«Basel»')} und {P('shirt-es-git-nu-eis-zueri', '«Es git nu eis Züri»')}.</li>
<li><strong>Zum Schmunzeln:</strong> {P('shirt-buenzli', '«Bünzli»')}, {P('shirt-chuchichaeschtli', '«Chuchichäschtli»')} und {P('shirt-gopfertami', '«Göpfertami»')}.</li>
<li><strong>Für Tierfreunde:</strong> {P('shirt-bernhardiner', 'Bernhardiner')} und {P('shirt-steinbock', 'Steinbock')}.</li></ul>
<h2>Welche Grösse?</h2>
<p>Flach gelegt, Breite × Länge: S 46 × 71 cm, M 51 × 74 cm, L 56 × 76 cm, XL 61 × 79 cm, 2XL 66 × 81 cm. Miss ein T-Shirt, das dir gut passt, und vergleiche.</p>
<h2>Gut zu wissen</h2>
<p>Jedes Shirt wird erst nach deiner Bestellung bedruckt und ist meist nach 7 bis 14 Werktagen da. Der Versand in die Schweiz ist gratis. Dazu passen {K('tassen-kaffeebecher-motive', 'Schweizer Tassen')} und {K('schweiz-edition', 'weitere Souvenirs')}.</p>'''),
}
FELD = 'id handle title descriptionHtml seo{title description}'
lies = lambda h: gql('query($h:String!){collectionByHandle(handle:$h){%s productsCount{count} resourcePublicationsV2(first:30){nodes{publication{id name}}}}}' % FELD, {'h': h})['collectionByHandle']
def setze(i, d): return gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}', {'i': dict(id=i, **d)})['collectionUpdate']['userErrors']
if __name__ == '__main__':
    if '--zurueck' in sys.argv:
        for h, c in json.load(open(SICH)).items(): print(h, setze(c['id'], {'title': c['title'], 'descriptionHtml': c['descriptionHtml'], 'seo': c['seo']}))
        sys.exit()
    S = {h: lies(h) for h in N}; scharf = os.environ.get('SCHARF') == '1'
    for h, n in N.items():
        assert len(n['st']) <= 60 and len(n['sd']) <= 160 and 'ß' not in n['html'], (h, len(n['st']), len(n['sd'])); print(h, 'neu' if not S[h] else S[h]['title'], '⇒', n['title'], len(n['st']), len(n['sd']))
    if not scharf: sys.exit()
    if not os.path.exists(SICH): json.dump({h: c for h, c in S.items() if c}, open(SICH, 'w'), ensure_ascii=False, indent=1)
    if not S['schweiz-t-shirts']:
        n = N['schweiz-t-shirts']; r = gql('mutation($i:CollectionInput!){collectionCreate(input:$i){collection{id} userErrors{message}}}', {'i': {'title': n['title'], 'handle': 'schweiz-t-shirts', 'descriptionHtml': n['html'], 'seo': {'title': n['st'], 'description': n['sd']}, 'sortOrder': 'BEST_SELLING', 'ruleSet': {'appliedDisjunctively': False, 'rules': [{'column': 'TYPE', 'relation': 'EQUALS', 'condition': 'T-Shirt'}, {'column': 'TAG', 'relation': 'EQUALS', 'condition': 'schweiz-edition'}]}}})['collectionCreate']; print('angelegt', r)
        pub = [x['publication']['id'] for x in S['tassen-kaffeebecher-motive']['resourcePublicationsV2']['nodes']]
        print('Kanäle', len(pub), gql('mutation($i:ID!,$p:[PublicationInput!]!){publishablePublish(id:$i,input:$p){userErrors{message}}}', {'i': r['collection']['id'], 'p': [{'publicationId': x} for x in pub]})['publishablePublish']['userErrors'])
    for h, n in N.items():
        if S[h]: print(h, setze(S[h]['id'], {'title': n['title'], 'descriptionHtml': n['html'], 'seo': {'title': n['st'], 'description': n['sd']}}))
    time.sleep(4)
    for h in N: c = lies(h); print(h, '|', c['title'], '|', c['productsCount'], '|', len(c['resourcePublicationsV2']['nodes']), 'Kanäle')
