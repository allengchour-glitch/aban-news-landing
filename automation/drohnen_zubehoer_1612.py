#!/usr/bin/env python3
"""drohnen_zubehoer_1612.py — Nachbearbeitung der drei FPV-Teile vom 16.12.2026 (Betreiber «ersatzteile in shop … nicht von mir»).

cj_sku_import.mjs legt EINE Variante «Default Title» an und schrieb hier Groq-Texte (die Sitzungs-Vorgabe wurde nicht gelesen,
weil der Lauf aus automation/ startete: VORGABEN_DATEI ist relativ zum Repo-Wurzelverzeichnis). Dieses Skript setzt
Titel/Text/Typ/Tags/Google-Kategorie und baut die echten CJ-Varianten (Farbe bzw. Ausführung) mit exakter CJ-Varianten-SKU,
EK und Variantenbild. Idempotent: ein Produkt mit schon gebauter Option wird nur noch in Text/Tags nachgezogen.
Aufruf: python3 automation/drohnen_zubehoer_1612.py [--trocken]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

TROCKEN = '--trocken' in sys.argv
KAT = 'Toys & Games > Toys > Remote Control Toy Accessories'
TAGS_WEG = ['damen', 'schmuck', 'trend', 'viral', 'video-hit', 'auswahl-offen']
TAGS_NEU = ['drohnen-zubehoer', 'ersatzteil', 'elektronik', 'sort-drohnen-zubehoer-fpv', 'sort-drohnen-fpv', 'passt-5-zoll-fpv']
FUSS = '<p>🚚 Gratis-Versand ab CHF 50 · 30 Tage Rückgabe · 🇨🇭 LuxeStyle</p>'
KOLL = '<a href="/collections/drohnen-zubehoer-fpv">Drohnen-Zubehör &amp; FPV-Teile</a>'

P = {
 '16807928398215': dict(pid='2504110623201625500', titel='Dreiblatt-Propeller 5,1 Zoll für FPV-Drohnen · 4 Stück', option='Farbe',
   seo='Dreiblatt-Propeller 5,1 Zoll für FPV-Drohnen · 4 Stück | LuxeStyle',
   snippet='Ersatzpropeller 5,1 × 3,6 Zoll mit drei Blättern für 5-Zoll-FPV-Drohnen: 2 rechts- und 2 linksdrehend, 5-mm-Bohrung. Versand in die Schweiz.',
   html=('<p>Ersatzpropeller für 5-Zoll-FPV-Drohnen: drei Blätter, 5,1 Zoll Durchmesser und 3,6 Zoll Steigung (Bezeichnung 5136). '
         'Im Set sind 4 Propeller, 2 rechts- und 2 linksdrehend – ein kompletter Satz für einen Quadcopter. Die Nabe hat eine 5-mm-Bohrung, '
         'ein Propeller wiegt laut Datenblatt 4,1 g und ist aus PC-Kunststoff.</p>'
         '<p><strong>Passt zu:</strong> FPV-Drohnen und -Rahmen für 5-Zoll-Propeller mit 5-mm-Motorwelle (bei LuxeStyle: '
         '<a href="/products/{h_rahmen}">5-Zoll-FPV-Rahmen für Racing-Drohnen</a>, Schutz dazu: '
         '<a href="/products/{h_schutz}">Propellerschutz für 5-Zoll-FPV-Drohnen</a>). Für die Kamera-Drohnen mit Klapparmen sind diese '
         'Propeller nicht gedacht, die haben eigene Steckpropeller. Weitere Teile findest du unter ' + KOLL + '.</p>'
         '<h3>Das zeichnet es aus</h3><ul><li>Komplettsatz: 2 × rechtsdrehend, 2 × linksdrehend</li><li>5,1 × 3,6 Zoll, drei Blätter</li>'
         '<li>5-mm-Nabenbohrung, 4,1 g pro Stück</li><li>Drei Farben: Grau, Gelb, Blau-Weiss</li></ul>'
         '<div class="ls-produktdetails"><h4>Produktdetails</h4><ul><li><strong>Material:</strong> PC-Kunststoff</li>'
         '<li><strong>Grösse:</strong> 5,1 × 3,6 Zoll, 3 Blätter, Bohrung 5 mm</li><li><strong>Lieferumfang:</strong> 4 Propeller (2 CW, 2 CCW), ohne Drohne</li></ul></div>'),
   varianten=[('Grau', 'CJYD235139401AZ'), ('Gelb', 'CJYD235139402BY'), ('Blau-Weiss', 'CJYD235139403CX')]),
 '16807928562055': dict(pid='2605110350551633100', titel='Propellerschutz für 5-Zoll-FPV-Drohnen · 4 Stück', option='Farbe',
   seo='Propellerschutz für 5-Zoll-FPV-Drohnen · 4 Stück | LuxeStyle',
   snippet='Vier Schutzringe aus Kunststoff für Drohnen mit 5-Zoll-Propellern, Montage unter dem Motor. In Schwarz, Rot oder Hellgrün. Versand in die Schweiz.',
   html=('<p>Vier Schutzringe aus Kunststoff für Drohnen mit 5-Zoll-Propellern. Auf den Produktbildern wird der Ring unter dem Motor am Arm '
         'mitverschraubt und umschliesst den Propeller seitlich. Das schützt Wände, Möbel und Äste bei ersten Übungsflügen oder in der Halle – '
         'und die Propeller selbst.</p>'
         '<p><strong>Passt zu:</strong> FPV-Drohnen mit 5-Zoll-Propellern (bei LuxeStyle: '
         '<a href="/products/{h_prop}">Dreiblatt-Propeller 5,1 Zoll für FPV-Drohnen</a>). Der Lieferant nennt kein Lochbild für die Befestigung; '
         'prüfe vor dem Kauf auf den Bildern, ob die Bohrungen zu deiner Motorbefestigung passen. Weitere Teile findest du unter ' + KOLL + '.</p>'
         '<h3>Das zeichnet es aus</h3><ul><li>Set mit 4 Schutzringen für einen Quadcopter</li><li>Für 5-Zoll-Propeller</li>'
         '<li>Leichter Kunststoff, rund 8 g pro Ring</li><li>Drei Farben: Schwarz, Rot, Hellgrün</li></ul>'
         '<div class="ls-produktdetails"><h4>Produktdetails</h4><ul><li><strong>Material:</strong> Kunststoff</li>'
         '<li><strong>Gewicht:</strong> ca. 32 g (4 Ringe)</li><li><strong>Lieferumfang:</strong> 4 Schutzringe, ohne Propeller und Schrauben</li></ul></div>'),
   varianten=[('Schwarz', 'CJYD287696201AZ'), ('Rot', 'CJYD287696202BY'), ('Hellgrün', 'CJYD287696203CX')]),
 '16807928725895': dict(pid='2503031202111613100', titel='5-Zoll-FPV-Rahmen für Racing-Drohnen', option='Ausführung',
   seo='5-Zoll-FPV-Rahmen für Racing-Drohnen | LuxeStyle',
   snippet='Rahmen in X-Form für den Bau oder die Reparatur einer 5-Zoll-FPV-Drohne, wahlweise mit 3D-Druckteilen. Ohne Elektronik. Versand in die Schweiz.',
   html=('<p>Rahmen für den Bau oder die Reparatur einer 5-Zoll-FPV-Drohne. Die Bilder zeigen einen flachen Plattenrahmen in X-Form mit vier Armen '
         'und Motoraufnahmen in Carbon-Optik; als Material nennt der Lieferant Metall. In der Ausführung «mit 3D-Druckteilen» kommen Kunststoff-Halterungen '
         'dazu. Motoren, Propeller, Flugsteuerung, Kamera und Akku gehören nicht dazu.</p>'
         '<p><strong>Passt zu:</strong> 5-Zoll-Propellern (bei LuxeStyle: <a href="/products/{h_prop}">Dreiblatt-Propeller 5,1 Zoll für FPV-Drohnen</a>). '
         'Nach einem Absturz mit gebrochenem Arm ersetzt du so den ganzen Rahmen. Weitere Teile findest du unter ' + KOLL + '.</p>'
         '<h3>Das zeichnet es aus</h3><ul><li>Rahmen für 5-Zoll-FPV-Drohnen</li><li>Flache X-Bauweise mit vier Armen</li>'
         '<li>Rahmengewicht laut Datenblatt rund 134 g</li><li>Wahlweise mit 3D-Druckteilen</li></ul>'
         '<div class="ls-produktdetails"><h4>Produktdetails</h4><ul><li><strong>Material:</strong> laut Lieferant Metall (Bilder: Carbon-Optik)</li>'
         '<li><strong>Grösse:</strong> für 5-Zoll-Propeller</li><li><strong>Lieferumfang:</strong> Rahmen (ohne Elektronik, Motoren und Propeller)</li></ul></div>'),
   varianten=[('Nur Rahmen', 'CJYD231414701AZ'), ('Rahmen mit 3D-Druckteilen', 'CJYD231414702BY')]),
}
# Preise/EK je CJ-Variante: cj_preis.mjs (chf/kosten) mit Variantenpreis und -gewicht, nachgerechnet 16.12. per Node.
PREIS = {'CJYD235139401AZ': ('16.90', 6.90, 20), 'CJYD235139402BY': ('16.90', 6.90, 20), 'CJYD235139403CX': ('16.90', 6.90, 20),
         'CJYD287696201AZ': ('16.90', 6.39, 62), 'CJYD287696202BY': ('16.90', 6.39, 62), 'CJYD287696203CX': ('16.90', 6.39, 62),
         'CJYD231414701AZ': ('39.90', 31.46, 174), 'CJYD231414702BY': ('45.90', 36.25, 193)}
# Variantenbild = Index in der CJ-Bildliste (= Reihenfolge der Produktmedien, so legt der Importer sie an)
BILD = {'CJYD235139401AZ': 2, 'CJYD235139402BY': 0, 'CJYD235139403CX': 3, 'CJYD287696201AZ': 5, 'CJYD287696202BY': 0,
        'CJYD287696203CX': 2, 'CJYD231414701AZ': 3, 'CJYD231414702BY': 0}

Q = '''query($id:ID!){product(id:$id){id handle title tags options{name values} media(first:30){edges{node{id}}}
 variants(first:20){edges{node{id title sku selectedOptions{name value}}}}}}'''
cur = {pid: gql(Q, {'id': 'gid://shopify/Product/' + pid})['product'] for pid in P}
H = {'h_prop': cur['16807928398215']['handle'], 'h_schutz': cur['16807928562055']['handle'], 'h_rahmen': cur['16807928725895']['handle']}
os.makedirs('dropship', exist_ok=True)
with open('dropship/_drohnen_zubehoer_neu_vor_1612.jsonl', 'a') as f:
    for pid, p in cur.items(): f.write(json.dumps(p, ensure_ascii=False) + '\n')

for pid, cfg in P.items():
    p = cur[pid]
    tags = sorted((set(p['tags']) - set(TAGS_WEG)) | set(TAGS_NEU))
    inp = {'id': p['id'], 'title': cfg['titel'], 'productType': 'Drohnen-Zubehör', 'vendor': 'LuxeStyle',
           'descriptionHtml': cfg['html'].format(**H) + '\n' + FUSS, 'tags': tags,
           'seo': {'title': cfg['seo'][:70], 'description': cfg['snippet'][:320]}}
    print(pid, '→', cfg['titel'], '| Tags', len(tags))
    if TROCKEN: continue
    r = gql('mutation($i:ProductInput!){productUpdate(input:$i){product{id}userErrors{field message}}}', {'i': inp})
    assert not r['productUpdate']['userErrors'], r
    r = gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}',
            {'m': [{'ownerId': p['id'], 'namespace': 'mm-google-shopping', 'key': 'google_product_category', 'type': 'single_line_text_field', 'value': KAT},
                   {'ownerId': p['id'], 'namespace': 'mm-google-shopping', 'key': 'age_group', 'type': 'single_line_text_field', 'value': 'adult'},
                   {'ownerId': p['id'], 'namespace': 'mm-google-shopping', 'key': 'gender', 'type': 'single_line_text_field', 'value': 'unisex'}]})
    assert not r['metafieldsSet']['userErrors'], r
    werte = [w for w, _ in cfg['varianten']]
    if p['options'][0]['name'] == 'Title':
        r = gql('''mutation($id:ID!,$o:[OptionCreateInput!]!){productOptionsCreate(productId:$id,options:$o,variantStrategy:CREATE){
                 product{variants(first:20){edges{node{id selectedOptions{name value}}}}} userErrors{field message}}}''',
                {'id': p['id'], 'o': [{'name': cfg['option'], 'values': [{'name': w} for w in werte]}]})
        assert not r['productOptionsCreate']['userErrors'], r
        vs = [e['node'] for e in r['productOptionsCreate']['product']['variants']['edges']]
        # Platzhalter-Option «Title» weg (CREATE lässt sie stehen, wenn sie zusätzlich existiert)
        cur2 = gql(Q, {'id': p['id']})['product']
        if any(o['name'] == 'Title' for o in cur2['options']):
            print('  ⚠ Title-Option steht noch:', cur2['options'])
    else:
        vs = [e['node'] for e in p['variants']['edges']]
    media = [e['node']['id'] for e in gql(Q, {'id': p['id']})['product']['media']['edges']]
    upd = []
    for v in vs:
        wert = next(o['value'] for o in v['selectedOptions'] if o['name'] == cfg['option'])
        sku = dict(cfg['varianten'])[wert]
        preis, ek, g = PREIS[sku]
        u = {'id': v['id'], 'price': preis, 'inventoryPolicy': 'CONTINUE',
             'inventoryItem': {'sku': sku, 'cost': ek, 'tracked': False, 'measurement': {'weight': {'value': g, 'unit': 'GRAMS'}}}}
        if BILD[sku] < len(media): u['mediaId'] = media[BILD[sku]]
        upd.append(u)
    r = gql('''mutation($id:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$id,variants:$v){
             productVariants{id title sku price} userErrors{field message}}}''', {'id': p['id'], 'v': upd})
    assert not r['productVariantsBulkUpdate']['userErrors'], r
    for v in r['productVariantsBulkUpdate']['productVariants']: print('   ', v['title'], v['sku'], v['price'])
