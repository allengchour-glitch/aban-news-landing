#!/usr/bin/env python3
"""Warenkorb-Reihe «Für CHF X mehr gratis liefern»: Formulare für fremde Skripte unsichtbar machen (23.12.2026).
Der Gestalter nimmt das ERSTE form[action*="/cart/add"]; mit kleinem Artikel im Korb war das die Reihe → «noch nicht eingerichtet».
--scharf | --zurueck (Sicherung korbreihe_vorher.liquid)"""
import hashlib, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../automation'))
from seo_autopilot import gql
F = 'snippets/lx-warenkorb-ergaenzung.liquid'; SICH = os.path.join(H, 'korbreihe_vorher.liquid')
T = gql('{themes(first:1,roles:MAIN){nodes{id}}}')['themes']['nodes'][0]['id']
def lies(): return gql('query($i:ID!,$f:[String!]){theme(id:$i){files(filenames:$f){nodes{body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {'i': T, 'f': [F]})['theme']['files']['nodes'][0]['body']['content']
ERS = [('action="{{ routes.cart_add_url }}" class="lx-wke__form"', 'action="{{ routes.cart_url }}" class="lx-wke__form"'),
       ("fetch(f.getAttribute('action')+'.js'", "fetch('{{ routes.cart_add_url }}.js'"),
       ('<button type="submit" class="lx-wke__knopf"', '<button type="submit" formaction="{{ routes.cart_add_url }}" class="lx-wke__knopf"')]
def neu(a):
    for x, y in ERS:
        assert a.count(x) == 1, x; a = a.replace(x, y)
    return a
if __name__ == '__main__':
    alt = lies()
    if '--zurueck' in sys.argv: v = open(SICH).read(); assert alt == neu(v), 'inzwischen geändert'
    else:
        if ERS[2][1] in alt: sys.exit('schon geändert')
        v = neu(alt)
        if '--scharf' not in sys.argv: sys.exit('Trockenlauf ok')
        open(SICH, 'w').write(alt)
    r = gql('mutation($i:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$i,files:$f){userErrors{message}}}', {'i': T, 'f': [{'filename': F, 'body': {'type': 'TEXT', 'value': v}}]})
    print(r, 'zurückgelesen:', lies() == v)
