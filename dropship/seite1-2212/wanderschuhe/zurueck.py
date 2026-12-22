#!/usr/bin/env python3
"""Stellt Reihenfolge und (falls angewendet) Texte wieder her. --scharf schreibt."""
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from anwenden import lesen, ordnen
import text_ab_2912 as T

s = json.load(open(os.path.join(D, 'reihenfolge_vorher.json')))
ids, _ = lesen()
ziel = [p for p in s['ids'] if p in ids] + [p for p in ids if p not in s['ids']]
print('Positionen abweichend:', sum(a != b for a, b in zip(ids, ziel)))
if '--scharf' in sys.argv:
    ordnen(ziel)
    print('Reihenfolge zurück:', lesen()[0] == ziel)
tp = os.path.join(D, 'text_vorher.json')
if os.path.exists(tp):
    v = json.load(open(tp))
    print('Texte werden zurückgestellt')
    if '--scharf' in sys.argv:
        c, seite = v['collection'], v['seite']
        T.schreibe(c['descriptionHtml'], c['seo']['title'], c['seo']['description'], seite['id'], seite['body'])
        alt = {x['key']: x['value'] for x in v['fr']}
        weg = [k for k in ('body_html', 'meta_title', 'meta_description') if k not in alt]
        r = T.d(T.gql('mutation($i:ID!,$k:[String!]!){translationsRemove(resourceId:$i,translationKeys:$k,locales:["fr"]){userErrors{message}}}', {'i': T.CID, 'k': weg}))
        assert not r['translationsRemove']['userErrors'], r
        if alt:
            T.fr_schreiben(alt)
