#!/usr/bin/env python3
"""Titel/Meta/Kopftext/FAQ + FR + Ratgeber-Link für /collections/wanderschuhe-trekking.
ERST AB 29.12.2026: bis 28.12. läuft der Zufallsversuch Kollektionstexte; herren-wanderschuhe (behandelt) und
damen-wanderschuhe (Kontrolle) konkurrieren mit dieser Seite um dieselben Anfragen. Ohne --scharf Trockenlauf."""
import sys, os, json, time, datetime, hashlib
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', '..', '..', 'automation'))
from seo_autopilot import gql

CID = 'gid://shopify/Collection/755393364359'
SEITE = 'wanderziele-schweiz-2026'
# FR-Gegenstück zum DE-Block «ls-verwandt», sonst verliert die FR-Seite den Link zur Übersicht
VERWANDT_FR = '<!-- ls-verwandt --><p class="ls-verwandt-eltern">Vers la vue d\'ensemble : <a href="/fr/collections/sneaker-sportschuhe">Sneakers &amp; chaussures de sport</a></p><!-- /ls-verwandt -->'
FUSS = '<hr><p><em>📅'  # Fusszeile der Ratgeberseite, der Link gehört davor

ALT_BLOCK_AB = '<!-- ls-verwandt -->'

DE = {
 'meta_title': 'Wanderschuhe Herren & Damen: Trekkingschuhe | LuxeStyle',
 'meta_description': 'Wanderschuhe für Herren und Damen: Halbschuhe, Stiefel und Outdoor-Sneaker. Preise in CHF, Lieferung in 10–20 Werktagen, 30 Tage Rückgabe.',
 'body_html': '''<p>Wanderschuhe und Trekkingschuhe für Herren und Damen: Halbschuhe, knöchelhohe Stiefel und Outdoor-Sneaker. Hier geht es direkt zu den <a href="/collections/herren-wanderschuhe">Wanderschuhen für Herren</a> und den <a href="/collections/damen-wanderschuhe">Wanderschuhen für Damen</a>.</p>
<h2>Häufige Fragen zu Wander- und Trekkingschuhen</h2>
<h3>Halbschuh oder knöchelhoch?</h3>
<p>Für Spaziergänge, Waldwege und kurze Ausflüge reicht meist ein leichter Halbschuh. Auf steinigen Wegen oder mit Rucksack stützt ein knöchelhoher Schuh mit fester Profilsohle besser. Angaben zu Steigeisenfestigkeit oder Schutznormen gibt es bei diesen Artikeln nicht, plane sie deshalb nicht für Hochtouren ein.</p>
<h3>Sind die Schuhe wasserdicht?</h3>
<p>Nicht alle. Wasserdicht oder wasserabweisend sind nur Modelle, bei denen die Produktseite das nennt. Es handelt sich um Angaben des Lieferanten, wir haben sie nicht selbst geprüft.</p>
<h3>Welche Grösse soll ich nehmen?</h3>
<p>Die wählbaren Grössen stehen auf jeder Produktseite. Miss deinen Fuss am Abend mit den Socken, die du zum Wandern trägst, und rechne vor den Zehen etwa eine Daumenbreite dazu. Passt der Schuh nicht, gilt das Rückgaberecht von 30 Tagen.</p>
<h3>Wie lange dauert die Lieferung?</h3>
<p>10–20 Werktage in die Schweiz, der Versand erfolgt aus dem Lieferantenlager in China. Ab CHF 50 nach Rabatt ist der Versand in die Schweiz gratis, darunter kostet er CHF 4.90.</p>
'''}

FR = {
 'title': 'Chaussures de randonnée & de trekking',
 'meta_title': 'Chaussures de randonnée homme & femme | LuxeStyle',
 'meta_description': 'Chaussures de randonnée pour homme et femme : basses, montantes et sneakers outdoor. Prix en CHF, livraison en 10 à 20 jours ouvrables, retour 30 jours.',
 'body_html': '''<p>Chaussures de randonnée et de trekking pour homme et femme : modèles bas, montants et sneakers outdoor. Accès direct aux <a href="/fr/collections/herren-wanderschuhe">chaussures pour homme</a> et aux <a href="/fr/collections/damen-wanderschuhe">chaussures pour femme</a>.</p>
<h2>Questions fréquentes</h2>
<h3>Chaussure basse ou montante ?</h3>
<p>Pour les promenades, les chemins forestiers et les courtes sorties, une chaussure basse et légère suffit le plus souvent. Sur les sentiers caillouteux ou avec un sac à dos, une chaussure montante à semelle crantée tient mieux le pied. Aucune indication sur la compatibilité avec des crampons ni sur une norme de protection : ne les prévoyez pas pour la haute montagne.</p>
<h3>Les chaussures sont-elles imperméables ?</h3>
<p>Pas toutes. Seuls les modèles dont la fiche produit le mentionne sont imperméables ou déperlants. Il s'agit d'indications du fournisseur, que nous n'avons pas vérifiées nous-mêmes.</p>
<h3>Quelle pointure choisir ?</h3>
<p>Les pointures disponibles figurent sur chaque fiche produit. Mesurez votre pied le soir avec les chaussettes de randonnée et ajoutez environ la largeur d'un pouce devant les orteils. Si la chaussure ne convient pas, vous disposez de 30 jours pour la retourner.</p>
<h3>Quel est le délai de livraison ?</h3>
<p>10 à 20 jours ouvrables vers la Suisse, expédition depuis l'entrepôt du fournisseur en Chine. La livraison en Suisse est gratuite dès CHF 50 après remise, sinon elle coûte CHF 4.90.</p>
'''}

LINK_DE = '<p>Passende Schuhe für diese Touren findest du bei den <a href="/collections/wanderschuhe-trekking">Wanderschuhen und Trekkingschuhen</a>.</p>'


def d(r):
    return r.get('data') or r


def stand():
    c = d(gql('query($i:ID!){collection(id:$i){descriptionHtml seo{title description}} translatableResource(resourceId:$i){translatableContent{key digest} translations(locale:"fr"){key value}}}', {'i': CID}))
    p = d(gql('{pages(first:5,query:"handle:%s"){nodes{id handle body}}}' % SEITE))['pages']['nodes']
    return c, [x for x in p if x['handle'] == SEITE][0]


def schreibe(body, title, desc, seite_id, seite_body):
    r = d(gql('mutation($c:CollectionInput!){collectionUpdate(input:$c){userErrors{message}}}', {'c': {'id': CID, 'descriptionHtml': body, 'seo': {'title': title, 'description': desc}}}))
    assert not r['collectionUpdate']['userErrors'], r
    r = d(gql('mutation($i:ID!,$p:PageUpdateInput!){pageUpdate(id:$i,page:$p){userErrors{message}}}', {'i': seite_id, 'p': {'body': seite_body}}))
    assert not r['pageUpdate']['userErrors'], r


def fr_schreiben(werte):
    dig = {x['key']: x['digest'] for x in d(gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}', {'i': CID}))['translatableResource']['translatableContent']}
    t = [{'locale': 'fr', 'key': k, 'value': v, 'translatableContentDigest': dig[k]} for k, v in werte.items()]
    r = d(gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}', {'i': CID, 't': t}))
    assert not r['translationsRegister']['userErrors'], r


if __name__ == '__main__':
    c, seite = stand()
    col = c['collection']
    alt = col['descriptionHtml']
    rest = alt[alt.index(ALT_BLOCK_AB):] if ALT_BLOCK_AB in alt else ''
    neu = DE['body_html'] + rest
    fr = dict(FR)
    fr['body_html'] = FR['body_html'] + (VERWANDT_FR if rest else '')
    print(DE['meta_title'], '|', DE['meta_description'], '\n', neu)
    if '--scharf' not in sys.argv:
        raise SystemExit('Trockenlauf.')
    if datetime.date.today() < datetime.date(2026, 12, 29):
        raise SystemExit('Gesperrt bis 28.12. (laufender Zufallsversuch).')
    sich = os.path.join(D, 'text_vorher.json')
    if os.path.exists(sich):
        raise SystemExit('Sicherung existiert schon.')
    assert 'wanderschuhe-trekking' not in seite['body'], 'Seite verlinkt schon'
    assert seite['body'].count(FUSS) == 1, 'Fusszeile der Seite nicht gefunden'
    json.dump({'collection': col, 'fr': c['translatableResource']['translations'], 'seite': seite}, open(sich, 'w'), ensure_ascii=False, indent=1)
    schreibe(neu, DE['meta_title'], DE['meta_description'], seite['id'], seite['body'].replace(FUSS, LINK_DE + FUSS))
    fr_schreiben(fr)
    c2, s2 = stand()
    k = c2['collection']
    print('Rücklesen DE:', k['seo'] == {'title': DE['meta_title'], 'description': DE['meta_description']}, k['descriptionHtml'].startswith('<p>'), 'FAQ' if '<h3>' in k['descriptionHtml'] else 'FEHLT')
    print('FR:', sorted(x['key'] for x in c2['translatableResource']['translations']), 'Seite:', LINK_DE in s2['body'])
