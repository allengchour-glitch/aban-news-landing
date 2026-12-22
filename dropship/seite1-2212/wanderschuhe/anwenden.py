#!/usr/bin/env python3
"""Reihenfolge der MANUAL-Kollektion wanderschuhe-trekking (22.12.). Ohne --scharf Trockenlauf. Sicherung: reihenfolge_vorher.json."""
import sys, os, json, time
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', '..', '..', 'automation'))
from seo_autopilot import gql

CID = 'gid://shopify/Collection/755393364359'
# Nummern = Position vor der Änderung (Sichtung der Kontaktbögen + Datenblatt-Text)
VORN = [8, 11, 19, 88, 103, 39, 44, 92, 91, 45, 16, 13, 26, 4, 110, 32, 49, 86, 112, 5, 64, 30, 58, 35]
KINDER = [50, 66, 67, 68, 69]
# Rennvelo-Schuh, Watschuh-Sandale, Gamaschen, Ballerina-Slipper, Sandale
FALSCH = [72, 85, 87, 94, 63]


def lesen():
    ids, handles, cur = [], [], None
    while True:
        r = gql('query($i:ID!,$c:String){collection(id:$i){sortOrder products(first:100,after:$c,sortKey:COLLECTION_DEFAULT){pageInfo{hasNextPage endCursor} nodes{id handle}}}}', {'i': CID, 'c': cur})
        c = (r.get('data') or r)['collection']
        assert c['sortOrder'] == 'MANUAL'
        ids += [n['id'] for n in c['products']['nodes']]
        handles += [n['handle'] for n in c['products']['nodes']]
        if not c['products']['pageInfo']['hasNextPage']:
            return ids, handles
        cur = c['products']['pageInfo']['endCursor']


def ordnen(ziel):
    moves = [{'id': pid, 'newPosition': str(i)} for i, pid in enumerate(ziel)]
    r = gql('mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){job{id done} userErrors{message}}}', {'i': CID, 'm': moves})
    r = (r.get('data') or r)['collectionReorderProducts']
    assert not r['userErrors'], r['userErrors']
    job = r['job']
    for _ in range(60):
        if job['done']:
            return
        time.sleep(2)
        q = gql('query($i:ID!){job(id:$i){id done}}', {'i': job['id']})
        job = (q.get('data') or q)['job']
    raise SystemExit('Job nicht fertig')


if __name__ == '__main__':
    ids, handles = lesen()
    sich = os.path.join(D, 'reihenfolge_vorher.json')
    if os.path.exists(sich):
        raise SystemExit('Sicherung existiert schon — nicht noch einmal anwenden (zurueck.py).')
    nodes = dict(zip(handles, ids))
    vorn = [ids[n - 1] for n in VORN]
    ende = [ids[n - 1] for n in KINDER] + [ids[n - 1] for n in FALSCH]
    ziel = vorn + [p for p in ids if p not in vorn and p not in ende] + ende
    assert sorted(ziel) == sorted(ids) and len(ziel) == len(set(ziel))
    for i, p in enumerate(ziel[:24]):
        print(i + 1, handles[ids.index(p)])
    print('Ende:', [handles[ids.index(p)][:30] for p in ende])
    if '--scharf' not in sys.argv:
        raise SystemExit('Trockenlauf.')
    json.dump({'zeit': time.strftime('%FT%TZ', time.gmtime()), 'ids': ids, 'handles': handles}, open(sich, 'w'), ensure_ascii=False, indent=1)
    ordnen(ziel)
    neu, nh = lesen()
    json.dump({'ids': neu, 'handles': nh}, open(os.path.join(D, 'reihenfolge_nachher.json'), 'w'), ensure_ascii=False, indent=1)
    print('Rücklesen gleich Ziel:', neu == ziel, len(neu))
