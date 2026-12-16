#!/usr/bin/env python3
"""16.12.2026: Typ «Hautpflege» → passender Typ bei den 9 Nicht-Pflege-Masken (Folgeaufgabe 9, Nachtrag);
zwei Titel ohne «Gesichtsmaske» (Titelregeln der Kollektionen hautpflege/beauty-hautpflege zogen sie sonst herein);
Latex-Kopfmaske: Tag adult-nicht-bewerben (wie die Schwester latex-gesichtsmaske-mit-kopfband) und raus aus arbeitsschutz-masken.
Sicherung: dropship/_hautpflege_masken_vor_1612.jsonl (vor dem Tag-Lauf geschrieben, enthält Titel/Typ/Tags).
Aufruf: python3 automation/hautpflege_masken_typ_1612.py  (DRY)   ·   SCHARF=1 … (schreiben + zurücklesen)
Rückweg: Titel/Typ/Tags aus der Sicherung zurücksetzen."""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from kaufwille_zeile import gql

PLAN = {
  'all-in-one-ersatzmaske-620300': {'typ': 'Elektronik'},
  'farbwechsel-sturmhaube-fur-outdoor-cycling-608800': {'typ': 'Sport & Outdoor'},
  'kinder-ski-gesichtsschutz-set-609792': {'typ': 'Sport & Outdoor'},
  'sport-visier-fur-kinder-444352': {'typ': 'Sport & Outdoor'},
  'gesichtsmaske-mit-rand-957e64': {'typ': 'Sport & Outdoor', 'titel': 'Transparentes Gesichtsschild mit Rand'},
  'farbiges-diamant-mask-3f8557': {'typ': 'Accessoires'},
  '3d-gesichtsmaske-atmungsaktiv-613300': {'typ': 'Accessoires', 'titel': '3D Latex-Kopfmaske Lila',
      'tags_plus': ['adult-nicht-bewerben'], 'tags_minus': ['sort-arbeitsschutz-masken']},
  'sturmhaube-wind-und-wasserfest-45a551': {'typ': 'Sport & Outdoor'},
}
SCHARF = os.environ.get('SCHARF') == '1'
def q(h):
    d = gql('query($q:String){products(first:1,query:$q){nodes{id title productType tags seo{title}}}}', {'q': 'handle:' + h})
    return d.get('data', d)['products']['nodes'][0]
fehl = 0
for h, z in PLAN.items():
    p = q(h)
    inp = {'id': p['id']}
    if p['productType'] != z['typ']: inp['productType'] = z['typ']
    if z.get('titel') and p['title'] != z['titel']:
        inp['title'] = z['titel']
        if (p['seo']['title'] or '').find(p['title']) >= 0: inp['seo'] = {'title': p['seo']['title'].replace(p['title'], z['titel'])}
    print(('SCHREIBE ' if SCHARF else 'DRY ') + h, {k: v for k, v in inp.items() if k != 'id'}, '+', z.get('tags_plus', []), '-', z.get('tags_minus', []))
    if not SCHARF: continue
    if len(inp) > 1:
        r = gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}', {'i': inp}); r = r.get('data', r)
        if r['productUpdate']['userErrors']: print('  FEHLER', r['productUpdate']['userErrors']); fehl += 1
    if z.get('tags_plus'): gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {'id': p['id'], 't': z['tags_plus']})
    if z.get('tags_minus'): gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}', {'id': p['id'], 't': z['tags_minus']})
    n = q(h)
    ok = n['productType'] == z['typ'] and (not z.get('titel') or n['title'] == z['titel']) \
        and all(t in n['tags'] for t in z.get('tags_plus', [])) and not any(t in n['tags'] for t in z.get('tags_minus', [])) \
        and 'hautpflege' not in [t.lower() for t in n['tags']]
    print('  zurückgelesen', 'ok' if ok else 'ABWEICHUNG', n['title'], '|', n['productType']); fehl += (not ok)
print(f'HAUTPFLEGE-MASKEN-TYP: {len(PLAN)} geplant, Fehler {fehl}')
sys.exit(1 if fehl else 0)
