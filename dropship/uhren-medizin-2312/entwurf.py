#!/usr/bin/env python3
"""24 Uhren/Armbänder, die beim Lieferanten Blutzucker-, Harnsäure- oder Blutfett-Messgeräte sind → Entwurf (23.12.2026). Rückweg: --zurueck."""
import sys, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); sys.path.insert(0, 'automation')
from seo_autopilot import gql
V = json.load(open('dropship/uhren-medizin-2312/vorher.json')); Z = '--zurueck' in sys.argv
soll = 'ACTIVE' if Z else 'DRAFT'
for n in V:
    g = 'gid://shopify/Product/' + n['legacyResourceId']
    r = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {'p': {'id': g, 'status': soll}})['productUpdate']['userErrors']
    m = 'tagsRemove' if Z else 'tagsAdd'
    r += gql('mutation($i:ID!,$t:[String!]!){%s(id:$i,tags:$t){userErrors{message}}}' % m, {'i': g, 't': ['medizinprodukt-pruefen', 'medizin-zweck-stoffwechselwerte']})[m]['userErrors']
    if r: print(n['legacyResourceId'], r)
L = gql('query($i:[ID!]!){nodes(ids:$i){... on Product{status tags}}}', {'i': ['gid://shopify/Product/' + n['legacyResourceId'] for n in V]})['nodes']
print('zurückgelesen:', sum(x['status'] == soll for x in L), 'von', len(V), soll, '· Tag', sum('medizinprodukt-pruefen' in x['tags'] for x in L))
