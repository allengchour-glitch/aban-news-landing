#!/usr/bin/env python3
"""codex_paket_bauen.py — Schreibpakete für ChatGPT/Codex (28.12.2026, Betreiber «kann ChatGPT dir helfen», «deine nutzungsdaten sind bald fertig»).

Dieselben Artikelkarten wie titel_text_paket.py, aber mit BILDADRESSEN statt Bildbögen: Wer nur das öffentliche Repo sieht, kann damit Titel und Text neu schreiben. Nur Angaben, die ohnehin im Shop stehen.
  python3 automation/codex_paket_bauen.py BEFUNDE.jsonl ORDNER [JE=100] [ARTEN=wort] [OHNE=erledigt.jsonl,…]
     schreibt ORDNER/ein_N.jsonl; Ergebnisse kommen als ORDNER/aus_N.jsonl zurück und werden mit titel_text_sammeln.py --paket ORDNER N geprüft.
     AB=35 = Nummer des ersten Pakets (nie eine vorhandene Datei überschreiben) · OHNE_NEU=1 = auch Befunde ohne Titelvorschlag (Art «bild»; Art «neu» = Artikel, die noch niemand mit dem Bild verglichen hat)
     BILDER=10 = alle Galeriebilder statt höchstens vier · GELIEFERT=1 = Feld «geliefert»: Bild 1 zeigt, was verschickt wird (Art «farbe», Befunde aus titelbild_ausfuehrung.py)"""
import concurrent.futures as F, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from titel_text_paket import Q, bilder, karte


def main():
    A = [a for a in sys.argv[1:] if '=' not in a]; E = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    if len(A) < 2: print(__doc__); sys.exit(2)
    from kaufwille_zeile import gql
    je, arten, weg = int(E.get('JE', 100)), set(E.get('ARTEN', 'wort').split(',')), set()
    for p in filter(None, E.get('OHNE', '').split(',')): weg |= {json.loads(z)['id'].split('/')[-1] for z in open(p, encoding='utf-8') if z.strip()}
    B = {b['id']: b for b in map(json.loads, open(A[0], encoding='utf-8')) if b['art'] in arten and (b.get('neu') or E.get('OHNE_NEU')) and b['id'] not in weg}
    I = sorted(B, key=lambda i: B[i].get('sicher') != 'hoch'); K = []; ab = int(E.get('AB', 1))
    if os.path.exists(f'{A[1]}/ein_{ab}.jsonl'): sys.exit(f'ein_{ab}.jsonl gibt es schon: AB=… höher setzen')
    def lies(b): return gql(Q, {'i': ['gid://shopify/Product/' + i for i in b]})['nodes']
    with F.ThreadPoolExecutor(3) as ex:
        for r in ex.map(lies, [I[k:k + 12] for k in range(0, len(I), 12)]):
            for p in r:
                if not p or p['status'] != 'ACTIVE' or any(t.endswith('-nicht-live') for t in p['tags']): continue
                b = B[p['id'].split('/')[-1]]
                if p['title'] != b['titel'] and b['art'] != 'neu': continue
                k, U = karte(p, b); k.pop('bild_ids', None); k.update({'befund': ''} if b['art'] == 'neu' else {}); alle = [(m['id'].split('/')[-1], m['image']['url']) for m in p['media']['nodes'] if m.get('image')][:int(E['BILDER'])] if E.get('BILDER') else bilder(p); U = [u for _, u in alle]; k.update({'geliefert': {'ausfuehrung': '', 'bild': 1}} if E.get('GELIEFERT') else {}); K.append((B[k['id']].get('sicher') != 'hoch', {**k, 'bild_ids': [i for i, _ in alle], 'bilder': [u.split('?')[0] + '?width=500' for u in U]}))
    K.sort(key=lambda a: (a[0], a[1]['gruppe'], a[1]['vorschlag'])); os.makedirs(A[1], exist_ok=True); n = 0
    for q in range(0, len(K), je):
        n += 1
        with open(f'{A[1]}/ein_{ab + n - 1}.jsonl', 'x', encoding='utf-8') as f:
            for k, (_, z) in enumerate(K[q:q + je]): f.write(json.dumps({'nr': k + 1, **z}, ensure_ascii=False) + '\n')
    print(len(K), 'Artikel in', n, 'Paketen', f'({ab}–{ab + n - 1})')


if __name__ == '__main__': main()
