#!/usr/bin/env python3
"""teil_als_geraet_1612.py — Bestandslauf 16.12.2026: echte Fälle «Teil als Gerät» auf DRAFT setzen.

Nur die von Hand (Bild + CJ-Name + CJ-Beschreibung) bestätigten IDs in FAELLE. Sicherung VOR jeder Änderung nach
dropship/_falsch_beschrieben_vor_1612.jsonl (Titel, Status, Tags, Beschreibung), dann status DRAFT + Tags
falsch-beschrieben-teil, kompatibilitaet-unklar, danach Zurücklesen. Deckel 40 Schreibvorgänge.
  python3 automation/teil_als_geraet_1612.py            Trockenlauf (zeigt nur)
  SCHARF=1 python3 automation/teil_als_geraet_1612.py   schreibt
  python3 automation/teil_als_geraet_1612.py --zurueck  Status/Tags aus der Sicherung zurück (nur bei SCHARF=1)
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SICH = os.path.join(REPO, 'dropship', '_falsch_beschrieben_vor_1612.jsonl')
TAGS = ['falsch-beschrieben-teil', 'kompatibilitaet-unklar']
DECKEL = 40
# ID → Befund (von Hand bestätigt, Bericht dropship/TEIL-ALS-GERAET-1612.md)
FAELLE = json.load(open(os.path.join(REPO, 'dropship', '_teil_als_geraet_faelle_1612.json')))

scharf = os.environ.get('SCHARF') == '1'
Q = 'query($id:ID!){product(id:$id){id title status tags descriptionHtml}}'
M = 'mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id status tags} userErrors{field message}}}'

if '--zurueck' in sys.argv:
    for z in open(SICH):
        a = json.loads(z)
        print('zurück', a['id'], a['status'])
        if scharf:
            r = gql(M, {'p': {'id': a['id'], 'status': a['status'], 'tags': a['tags']}})
            print('  ', r['productUpdate']['userErrors'] or 'ok')
    sys.exit(0)

n = 0
for pid, befund in FAELLE.items():
    if n >= DECKEL:
        print('DECKEL erreicht'); break
    p = gql(Q, {'id': pid})['product']
    if not p:
        print('fehlt', pid); continue
    if p['status'] == 'DRAFT' and all(t in p['tags'] for t in TAGS):
        print('schon erledigt', pid, p['title']); continue
    print(('SCHREIBE' if scharf else 'DRY'), pid, '«%s»' % p['title'], p['status'], '→ DRAFT |', befund)
    if not scharf:
        continue
    with open(SICH, 'a') as f:
        f.write(json.dumps({'id': p['id'], 'title': p['title'], 'status': p['status'], 'tags': p['tags'],
                            'descriptionHtml': p['descriptionHtml'], 'befund': befund, 'zeit': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}, ensure_ascii=False) + '\n')
    r = gql(M, {'p': {'id': pid, 'status': 'DRAFT', 'tags': sorted(set(p['tags']) | set(TAGS))}})
    if r['productUpdate']['userErrors']:
        print('  FEHLER', r['productUpdate']['userErrors']); continue
    n += 1
    zur = gql(Q, {'id': pid})['product']
    ok = zur['status'] == 'DRAFT' and all(t in zur['tags'] for t in TAGS)
    print('  zurückgelesen:', zur['status'], 'ok' if ok else '⚠️ ABWEICHUNG')
print('geschrieben', n)
