#!/usr/bin/env python3
"""Holt die Ergebnisse der Workflow-Läufe aus den Journalen und schreibt die Dateien für die nächste Stufe.
  extrahieren.py sichtung <runid> [<runid> …]      → befunde_alle.jsonl, seiten_urteile.jsonl
  extrahieren.py buendel  <runid>                  → buendel/<id>.json, buendel_pruefen.jsonl, buendel_ungeprueft.jsonl, pruefen_ids.json
  extrahieren.py verdikte <runid> [<runid> …]      → verdikte.jsonl
Nur lesen/schreiben im eigenen Ordner."""
import json, os, sys, collections

HIER = os.path.dirname(os.path.abspath(__file__))
WFDIR = '/root/.claude/projects/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/subagents/workflows'
RANG = {'hoch': 0, 'mittel': 1, 'niedrig': 2}
MAXP = int(os.environ.get('MAXP', '24'))


def journal(runid):
    p = os.path.join(WFDIR, runid, 'journal.jsonl')
    start, res = {}, []
    if not os.path.exists(p):
        return res
    for l in open(p):
        try:
            j = json.loads(l)
        except Exception:
            continue
        if j.get('type') == 'started':
            start[j['key']] = j.get('label')
        elif j.get('type') == 'result':
            r = j.get('result')
            if isinstance(r, str):
                try:
                    r = json.loads(r)
                except Exception:
                    pass
            res.append((start.get(j['key']), r))
    return res


def schreibe_jsonl(name, zeilen):
    """Schreibt ein eingerücktes JSON-Array (Dateiendung .json) — kurze Zeilen, damit das Read-Werkzeug nichts abschneidet."""
    name = name.replace('.jsonl', '.json')
    with open(os.path.join(HIER, name), 'w') as f:
        json.dump(zeilen, f, ensure_ascii=False, indent=1)
    zeil = open(os.path.join(HIER, name)).read().split('\n')
    laengste = max((len(z) for z in zeil), default=0)
    print(f'{name}: {len(zeilen)} Einträge, {len(zeil)} Zeilen, längste Zeile {laengste} Zeichen' + ('  ⚠️ >1900' if laengste > 1900 else ''))


def sichtung(runids):
    chunks_soll = [c['chunk'] for c in json.load(open(os.path.join(HIER, 'chunks.json')))]
    befunde, seiten, gesehen = [], [], set()
    for rid in runids:
        for label, r in journal(rid):
            if not isinstance(r, dict) or 'chunk' not in r:
                continue
            gesehen.add(r['chunk'])
            for s in r.get('seiten', []):
                seiten.append({**s, 'chunk': r['chunk']})
            for b in r.get('befunde', []):
                befunde.append({**b, 'chunk': r['chunk']})
    fehlt = [c for c in chunks_soll if c not in gesehen]
    print(f'Chunks mit Ergebnis: {len(gesehen)}/{len(chunks_soll)}; fehlen: {fehlt}')
    ids = [b['id'] for b in befunde]
    dups = [i for i, n in collections.Counter(ids).items() if n > 1]
    if dups:
        print('⚠️ doppelte Befund-IDs:', dups)
    z = collections.Counter(b['schweregrad'] for b in befunde)
    print(f'{len(befunde)} Befunde: hoch {z["hoch"]} · mittel {z["mittel"]} · niedrig {z["niedrig"]}; {len(seiten)} Seiten-Urteile')
    schreibe_jsonl('befunde_alle.jsonl', befunde)
    schreibe_jsonl('seiten_urteile.jsonl', seiten)
    json.dump({'zahl': len(befunde), 'ids': ids}, open(os.path.join(HIER, 'befunde_ids.json'), 'w'))
    u = collections.Counter(s['urteil'] for s in seiten)
    print('Seiten-Urteile:', dict(u))


def buendel(runid):
    befunde = {}
    for b in json.load(open(os.path.join(HIER, 'befunde_alle.json'))):
        befunde[b['id']] = b
    liste = []
    for label, r in journal(runid):
        if isinstance(r, dict) and 'buendel' in r:
            liste = r['buendel']
    if not liste:
        print('KEIN Bündel-Ergebnis im Journal'); return
    # Abdeckung prüfen
    zaehl = collections.Counter(i for b in liste for i in b['befund_ids'])
    fehlend = [i for i in befunde if i not in zaehl]
    doppelt = [i for i, n in zaehl.items() if n > 1]
    unbekannt = [i for i in zaehl if i not in befunde]
    print(f'{len(liste)} Bündel; Befunde ohne Bündel: {fehlend}; mehrfach: {doppelt}; unbekannte IDs: {unbekannt}')
    nummer = max([int(b['id'][1:]) for b in liste if b['id'][:1] == 'B' and b['id'][1:].isdigit()] + [0])
    for i in fehlend:  # Einzelbündel für Übersehenes
        b = befunde[i]
        nummer += 1
        liste.append({'id': f'B{nummer:02d}', 'titel': b['titel'], 'schweregrad': b['schweregrad'], 'kategorie': b['kategorie'], 'befund_ids': [i],
                      'betroffene_urls': [b['url']], 'beleg': b['beleg'], 'vermutete_ursache': b.get('vermutete_ursache', ''), 'repraesentative_urls': [b['url']]})
    os.makedirs(os.path.join(HIER, 'buendel'), exist_ok=True)
    voll = []
    for b in liste:
        b['befunde'] = [befunde[i] for i in b['befund_ids'] if i in befunde]
        json.dump(b, open(os.path.join(HIER, 'buendel', b['id'] + '.json'), 'w'), ensure_ascii=False, indent=1)
        voll.append(b)
    pruefen_alle = [b for b in voll if b['schweregrad'] != 'niedrig' or len(b['betroffene_urls']) >= 3]
    pruefen_alle.sort(key=lambda b: (RANG[b['schweregrad']], -len(b['betroffene_urls'])))
    pruefen = pruefen_alle[:MAXP]
    pid = {b['id'] for b in pruefen}
    ungeprueft = [b for b in voll if b['id'] not in pid]
    print(f'zu prüfen: {len(pruefen)} (von {len(pruefen_alle)} geeigneten; Deckel {MAXP}); ungeprüft: {len(ungeprueft)}')
    for b in pruefen:
        print(f"  {b['id']} {b['schweregrad']:8} {b['kategorie']:18} {len(b['betroffene_urls'])} URLs | {b['titel'][:90]}")
    schreibe_jsonl('buendel_pruefen.jsonl', pruefen)
    schreibe_jsonl('buendel_ungeprueft.jsonl', ungeprueft)
    json.dump([b['id'] for b in pruefen], open(os.path.join(HIER, 'pruefen_ids.json'), 'w'))
    print('IDS =', json.dumps([b['id'] for b in pruefen]))


def verdikte(runids):
    v = []
    for rid in runids:
        for label, r in journal(rid):
            if isinstance(r, dict) and 'buendel_id' in r and 'linse' in r:
                v.append(r)
    schreibe_jsonl('verdikte.jsonl', v)
    pro = collections.defaultdict(dict)
    for x in v:
        pro[x['buendel_id']][x['linse']] = x
    for bid in sorted(pro):
        rp, us = pro[bid].get('reproduktion'), pro[bid].get('ursache')
        f = lambda x: '—' if not x else ('echt ' if x['echt'] else 'nicht') + '/' + x['sicherheit'][:3] + ('/bekannt' if x.get('absichtlich_oder_bekannt') else '')
        print(f'  {bid}: repro {f(rp):18} ursache {f(us)}')


if __name__ == '__main__':
    modus = sys.argv[1] if len(sys.argv) > 1 else ''
    if modus == 'sichtung':
        sichtung(sys.argv[2:])
    elif modus == 'buendel':
        buendel(sys.argv[2])
    elif modus == 'verdikte':
        verdikte(sys.argv[2:])
    else:
        print(__doc__)
