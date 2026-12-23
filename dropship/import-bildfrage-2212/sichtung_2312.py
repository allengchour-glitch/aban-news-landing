#!/usr/bin/env python3
"""Sichtung 23.12.2026: 88 Produkte mit Tag bild-pruefen (je 4 Fotos) und 50 zufällige Neuimporte von Hand angesehen.
Trockenlauf; --scharf schreibt und liest zurück; --zurueck stellt Status/Tags/Text/Bildreihenfolge her (Sicherung sichtung_2312_vorher.json)."""
import json, os, sys, time
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, 'automation'))
from seo_autopilot import gql
S = os.path.join(R, 'dropship/import-bildfrage-2212/sichtung_2312_vorher.json'); G = 'gid://shopify/Product/'
TAG = 'marke-lizenz-pruefen'
ENTWURF = {  # id: (Grund, Tag)
 16827518189959: ('Bob Marley: Person/Lizenz', TAG), 16825881395591: ('Zigarettenschachtel im Marlboro-Stil', TAG), 16825855050119: ('Le Petit Prince: Lizenz', TAG),
 16826760561031: ('Zwilling-Logo und -Karte', TAG), 16826247250311: ('VITA/VITAPAN Zahnfarbskala, Laborbedarf', TAG), 16826253214087: ('XPG/ADATA-SSD, Echtheit offen', TAG),
 16826205733255: ('Anua Heartleaf Pads', TAG), 16826240943: ('', ''), 16825765626247: ('TUMI-Anhänger auf Foto 3', TAG), 16825921143175: ('Top King Boxing', TAG),
 16826254229895: ('Seitenstreifen wie Vans Knu Skool', TAG), 16825985663367: ('«Steel Giant» = Iron Giant', TAG),
 16825890668935: ('Fotos versprechen Hilfe bei Haarausfall', 'heilversprechen-bild'), 16825202475399: ('nur GSM/2G, in der Schweiz abgeschaltet', 'mobilfunk-ohne-4g'),
 16827433615751: ('Text (11 Schmetterlingsfeilen) und Fotos (Politur-Set) widersprechen sich', 'inhalt-unklar'), 16828699443591: ('CHF 31.90 für eine 10×15-Platte, Text nennt 12 Grössen, Marke Pébéo', 'inhalt-unklar')}
ENTWURF.pop(16826240943); ENTWURF[16826243940743] = ('Tapout-Logo, drei verschiedene Drucke', TAG)
VORN = {16826213826951: 2, 16826259931527: 2}  # Hauptbild: Foto-Index, das die ganze Ware zeigt
TEXT = {16826213826951: [('Der Pullover ist antibakteriell, hautfreundlich und atmungsaktiv. ', ''), ('Antibakterielle Behandlung', '')]}
F = 'id legacyResourceId title status tags descriptionHtml media(first:30){nodes{id}}'
def lies(ids): return {int(n['legacyResourceId']): n for n in gql('query($i:[ID!]!){nodes(ids:$i){...on Product{%s}}}' % F, {'i': [G+str(i) for i in ids]})['nodes']}
def setz(i, **k):
    e = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {'p': {'id': G+str(i), **k}})['productUpdate']['userErrors']
    if e: print('FEHLER', i, e)
def vorn(i, medium):
    e = gql('mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){mediaUserErrors{message}}}', {'i': G+str(i), 'm': [{'id': medium, 'newPosition': '0'}]})['productReorderMedia']['mediaUserErrors']
    if e: print('FEHLER', i, e)
ids = json.load(open(os.path.join(R, 'dropship/import-bildfrage-2212/sichtung_2312_ids.json')))
if '--zurueck' in sys.argv:
    for i, p in json.load(open(S)).items():
        setz(i, status=p['status'], tags=p['tags'], descriptionHtml=p['descriptionHtml']); 
        if int(i) in VORN: vorn(i, p['media']['nodes'][0]['id'])
    sys.exit('zurückgesetzt')
alle = sorted(set(ids) | set(ENTWURF) | set(VORN)); v = {}
for a in range(0, len(alle), 40): v.update(lies(alle[a:a+40]))
if '--scharf' in sys.argv and not os.path.exists(S): json.dump({str(i): p for i, p in v.items()}, open(S, 'w'), ensure_ascii=False)
n = 0
for i, p in v.items():
    k, t = {}, [x for x in p['tags'] if x != 'bild-pruefen']
    if i in ENTWURF: k['status'] = 'DRAFT'; t.append(ENTWURF[i][1])
    elif 'bild-pruefen' in p['tags']: t.append('bild-geprueft')
    if set(t) != set(p['tags']): k['tags'] = t
    if i in TEXT:
        h = p['descriptionHtml']
        for a, b in TEXT[i]: h = h.replace(a, b)
        h = h.replace('<li></li>', '').replace('<li>\n</li>', ''); k['descriptionHtml'] = h
    if i in ENTWURF or i in VORN: print(i, p['title'][:50], '→', ENTWURF.get(i, ('Hauptbild',))[0])
    if '--scharf' in sys.argv:
        if k: setz(i, **k); n += 1
        if i in VORN: vorn(i, p['media']['nodes'][VORN[i]]['id'])
if '--scharf' in sys.argv:
    time.sleep(4); w = {}
    for a in range(0, len(alle), 40): w.update(lies(alle[a:a+40]))
    print('geschrieben', n, '· Entwurf', sum(w[i]['status'] == 'DRAFT' for i in ENTWURF), '/', len(ENTWURF), '· noch bild-pruefen', sum('bild-pruefen' in x['tags'] for x in w.values()),
          '· Hauptbild ok', [w[i]['media']['nodes'][0]['id'] == v[i]['media']['nodes'][k]['id'] for i, k in VORN.items()], '· antibakteriell' , 'ntibakteriell' in w[16826213826951]['descriptionHtml'])
