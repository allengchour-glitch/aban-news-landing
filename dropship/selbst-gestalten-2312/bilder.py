#!/usr/bin/env python3
"""«Selbst gestalten»: Druckbeispiele (Printful-Mockups, eigenes Motiv) an den Anfang der Galerie stellen.
python3 bilder.py <mk.json> [--scharf] | --zurueck  (Rückweg: neue Bilder weg, alte Reihenfolge)"""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../automation'))
from seo_autopilot import gql
SICH = os.path.join(H, 'bilder_vorher.json')
W = {'unisex-t-shirt-selbst-gestalten': [('shirt', 1, 'T-Shirt')], 'shirt-zum-selbstgestalten': [('shirt', 0, 'T-Shirt')],
 'unisex-hoodie-selbst-gestalten': [('sweat', 1, 'Rundhals-Sweatshirt'), ('hoodie', 2, 'Bio-Hoodie'), ('sweat', 2, 'Rundhals-Sweatshirt, getragen')],
 'klassisches-unisex-t-shirt-selbst-gestalten': [('klassik', 1, 'Weisses Unisex-T-Shirt, getragen'), ('klassik', 0, 'Weisses Unisex-T-Shirt')],
 'bio-jutebeutel-selbst-gestalten': [('tote', 1, 'Beutel aus Bio-Baumwolle'), ('tote', 0, 'Beutel aus Bio-Baumwolle, getragen')],
 'keramik-tasse-selbst-gestalten': [('tasse', 7, 'Tasse in der Hand'), ('tasse', 1, 'Tasse')], 'tasse-zum-selbstgestalten': [('tasse', 4, 'Tasse'), ('tasse', 5, 'Tasse am Arbeitsplatz')],
 'hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten': [('iphone', 3, 'iPhone-Hülle'), ('iphone', 0, 'iPhone-Hülle von hinten')],
 'samsung-huelle-selbst-gestalten': [('samsung', 2, 'Samsung-Hülle'), ('samsung', 0, 'Samsung-Hülle von hinten')],
 'edelstahl-trinkflasche-mit-strohhalm-selbst-gestalten': [('flasche', 1, 'Trinkflasche'), ('flasche', 0, 'Trinkflasche von vorn')],
 'kiss-cut-aufkleber-selbst-gestalten': [('sticker', 5, 'Aufkleber auf dem Laptop'), ('sticker', 0, 'Aufkleber mit Konturschnitt')],
 'allover-stoffbeutel-selbst-gestalten': [('beutel', 3, 'Allover-Stoffbeutel'), ('beutel', 1, 'Allover-Stoffbeutel von vorn')],
 'poster-zum-selbstgestalten': [('rahmen', 5, 'Poster mit schwarzem Rahmen'), ('poster', 3, 'Poster ohne Rahmen')],
 'mauspad-selbst-gestalten': [('mauspad', 2, 'Mauspad'), ('mauspad', 0, 'Mauspad von oben')],
 'spiral-notizbuch-selbst-gestalten': [('notiz', 2, 'Spiral-Notizbuch'), ('notiz', 1, 'Spiral-Notizbuch auf dem Schreibtisch')]}
lies = lambda h: gql('query($h:String!){productByHandle(handle:$h){id media(first:100){nodes{id alt status}}}}', {'h': h})['productByHandle']
def ordne(pid, ids): 
    r = gql('mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){mediaUserErrors{message}}}', {'i': pid, 'm': [{'id': x, 'newPosition': str(n)} for n, x in enumerate(ids)]})
    if r['productReorderMedia']['mediaUserErrors']: print(r)
def main():
    if '--zurueck' in sys.argv:
        for h, s in json.load(open(SICH)).items():
            jetzt = lies(h); neu = [m['id'] for m in jetzt['media']['nodes'] if m['id'] not in s['alt'] and (m['alt'] or '').startswith('Beispiel: ')]
            if neu: print(h, gql('mutation($i:ID!,$m:[ID!]!){productDeleteMedia(productId:$i,mediaIds:$m){deletedMediaIds mediaUserErrors{message}}}', {'i': s['id'], 'm': neu}))
        return
    mk = json.load(open(sys.argv[1])); S = json.load(open(SICH)) if os.path.exists(SICH) else {}
    for h, L in W.items():
        p = lies(h)
        if any((m['alt'] or '').startswith('Beispiel: ') for m in p['media']['nodes']): print(h, 'schon da'); continue
        M = []
        for n, i, t in L:
            m = mk[n]['mockups'][0]; u = ([m['mockup_url']] + [e['url'] for e in m.get('extra', [])])[i]
            M.append({'originalSource': u, 'mediaContentType': 'IMAGE', 'alt': f'Beispiel: eigenes Motiv mit Namen – {t}'})
        if '--scharf' not in sys.argv: print(h, len(p['media']['nodes']), [x['alt'] for x in M]); continue
        S[h] = {'id': p['id'], 'alt': [m['id'] for m in p['media']['nodes']]}; json.dump(S, open(SICH, 'w'), ensure_ascii=False, indent=1)
        r = gql('mutation($i:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$i,media:$m){media{id} mediaUserErrors{message}}}', {'i': p['id'], 'm': M})['productCreateMedia']
        if r['mediaUserErrors']: print(h, r); continue
        ordne(p['id'], [m['id'] for m in r['media']]); print(h, 'ok', len(r['media']))
if __name__ == '__main__': main()
