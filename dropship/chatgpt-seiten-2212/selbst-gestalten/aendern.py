#!/usr/bin/env python3
"""Zwei falsche Sätze in Kollektionstexten (DE + FR). Vorgabe Trockenlauf; --scharf schreibt, --zurueck stellt vorher.json wieder her."""
import sys, json, os
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '../../../automation'))
from seo_autopilot import gql
SICH = os.path.join(HIER, 'vorher.json')
SCHARF, ZURUECK = '--scharf' in sys.argv, '--zurueck' in sys.argv
TAUSCH = {
 'selbst-gestalten': {
  'de': [('Magnete gibt es ab CHF 16.90, Tassen ab', 'Aufkleber gibt es ab CHF 17.90, Tassen ab')],
  'fr': [('Les aimants sont proposés dès CHF 16.90, les mugs', 'Les autocollants sont proposés dès CHF 17.90, les mugs')]},
 'sg-accessoires': {
  'de': [('Ob eine persönliche Hardcase iPhone®-Hülle mit MagSafe®, individuelle Kiss-Cut Aufkleber oder kreative Bügeltransfers –',
          'Ob eine persönliche iPhone®-Hülle, eine Samsung-Hülle oder individuelle Aufkleber –')], 'fr': []},
}
def g(q, v):
    r = gql(q, v); return r.get('data') or r
def lies(h):
    c = g('query($h:String!){collectionByHandle(handle:$h){id descriptionHtml}}', {'h': h})['collectionByHandle']
    t = g('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest} translations(locale:"fr"){key value outdated}}}', {'i': c['id']})['translatableResource']
    fr = next((x for x in t['translations'] if x['key'] == 'body_html'), None)
    return {'id': c['id'], 'de': c['descriptionHtml'], 'fr': fr and fr['value'], 'fr_veraltet': fr and fr['outdated'],
            'digest': next(x['digest'] for x in t['translatableContent'] if x['key'] == 'body_html')}
def schreib(h, de, fr):
    s = lies(h)
    if s['de'] != de:
        r = g('mutation($c:CollectionInput!){collectionUpdate(input:$c){userErrors{message}}}', {'c': {'id': s['id'], 'descriptionHtml': de}})
        assert not r['collectionUpdate']['userErrors'], r
    if fr:
        r = g('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}',
              {'i': s['id'], 't': [{'locale': 'fr', 'key': 'body_html', 'value': fr, 'translatableContentDigest': lies(h)['digest']}]})
        assert not r['translationsRegister']['userErrors'], r
    n = lies(h)
    print(h, 'DE', 'ok' if n['de'] == de else 'ABWEICHUNG', '· FR', 'ok' if n['fr'] == fr and not n['fr_veraltet'] else 'ABWEICHUNG')
alt = json.load(open(SICH)) if os.path.exists(SICH) else {}
for h, tt in TAUSCH.items():
    s = lies(h)
    if ZURUECK:
        neu = {'de': alt[h]['de'], 'fr': alt[h]['fr']}
        # nur eigene Änderung zurückdrehen: aktueller Text muss Altstand + Tausch sein
        for l in ('de', 'fr'):
            erw = neu[l]
            for a, b in tt[l]: erw = erw.replace(a, b)
            if s[l] != erw: sys.exit(f'{h}/{l}: inzwischen anders geändert, von Hand prüfen')
        if SCHARF: schreib(h, neu['de'], neu['fr'])
        else: print(h, 'würde zurückstellen')
        continue
    neu = {'de': s['de'], 'fr': s['fr']}
    fehlt = False
    for l in ('de', 'fr'):
        for a, b in tt[l]:
            if neu[l].count(a) != 1: print(h, l, 'Fundstellen:', neu[l].count(a)); fehlt = True; continue
            neu[l] = neu[l].replace(a, b)
    print(h, 'FR heute:', (s['fr'] or '-')[:600] if h == 'sg-accessoires' else 'vorhanden', '| veraltet', s['fr_veraltet'])
    if fehlt: continue
    if SCHARF:
        if h not in alt:
            alt[h] = s; json.dump(alt, open(SICH, 'w'), ensure_ascii=False, indent=1)
        schreib(h, neu['de'], neu['fr'])
