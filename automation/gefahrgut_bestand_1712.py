#!/usr/bin/env python3
"""gefahrgut_bestand_1712.py — Bestandslauf zu Folgeaufgabe 34 (17.12.2026, Bericht dropship/GEFAHRGUT-WERKZEUG-1712.md).

Nur die KLAREN Fälle aus der Messung vom 17.12. (Liste unten, je Produkt Beleg im Bericht); jede Zeile wird vor dem
Schreiben live gegen automation/gefahrgut_regel.py geprüft (Feuerzeuge müssen «stark» sein, sonst übersprungen).
  python3 automation/gefahrgut_bestand_1712.py            DRY (zeigt nur)
  python3 automation/gefahrgut_bestand_1712.py --scharf   Sicherung dropship/_gefahrgut_sicherung_1712.json, schreiben, zurücklesen
  python3 automation/gefahrgut_bestand_1712.py --zurueck  Status/Typ/Tags aus der Sicherung zurück (nur Felder, die noch unseren Stand tragen)
Ändert: Status (DRAFT), productType, Tags. Keine Preise, nichts gelöscht, keine Kanal-Sichtbarkeit (das Tag
google-kanal-laser-klasse4 setzt google_sperrtags_durchsetzen um).
"""
import json, os, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kaufwille_zeile import gql
from gefahrgut_regel import gefahrgut

SICHERUNG = os.path.join(HIER, '..', 'dropship', '_gefahrgut_sicherung_1712.json')
G = 'gid://shopify/Product/'
FEUERZEUGE = ['15448845025665', '15449493733761', '15495149781377', '15501851459969', '15501851820417', '15512282562945',
              '15523863101825', '16767314887047', '16768090145159', '16775597228423', '16800030130567']
PLAN = [{'id': i, 'status': 'DRAFT', 'add': ['gefahrgut-kein-ch-versand'], 'remove': [], 'typ': None, 'muss': 'brennstoff_feuerzeug'}
        for i in FEUERZEUGE]
PLAN.append({'id': '16768255984007', 'status': None, 'add': ['google-kanal-laser-klasse4'], 'remove': [], 'typ': None, 'muss': 'laser_geraet'})
PLAN.append({'id': '16768253165959', 'status': None, 'add': ['gaming', 'gadgets', 'kat-handy'], 'remove': ['schmuck', 'uhr'],
             'typ': 'Gaming-Zubehör', 'muss': None})

LIES = 'query($id:ID!){product(id:$id){id title status productType tags descriptionHtml}}'
UPD = 'mutation($i:ProductInput!){productUpdate(input:$i){product{id status productType tags} userErrors{field message}}}'


def lies(i):
    return gql(LIES, {'id': G + i})['product']


def main(scharf, zurueck):
    if zurueck:
        sich = json.load(open(SICHERUNG))
        for z in sich['produkte']:
            p = lies(z['id']); plan = next(x for x in PLAN if x['id'] == z['id'])
            tags = set(p['tags'])
            tags -= set(a for a in plan['add'] if a not in z['tags'])
            tags |= set(r for r in plan['remove'] if r in z['tags'])
            inp = {'id': G + z['id'], 'tags': sorted(tags)}
            if plan['status'] and p['status'] == plan['status']: inp['status'] = z['status']
            if plan['typ'] and p['productType'] == plan['typ']: inp['productType'] = z['productType']
            r = gql(UPD, {'i': inp})['productUpdate']
            print('zurück', z['id'], p['title'][:50], r['userErrors'] or 'ok')
        return 0
    vorher, n = [], 0
    for x in PLAN:
        p = lies(x['id'])
        u = gefahrgut(p['title'], '', p.get('descriptionHtml') or '')
        if x['muss'] and (u['klasse'] != x['muss'] or (x['muss'] == 'brennstoff_feuerzeug' and u['stufe'] != 'stark')):
            print('ÜBERSPRUNGEN (Regel sagt', u['klasse'], u['stufe'], ')', x['id'], p['title']); continue
        if p['status'] != 'ACTIVE':
            print('ÜBERSPRUNGEN (nicht ACTIVE:', p['status'], ')', x['id'], p['title']); continue
        vorher.append({'id': x['id'], 'title': p['title'], 'status': p['status'], 'productType': p['productType'], 'tags': p['tags']})
        neu = sorted((set(p['tags']) | set(x['add'])) - set(x['remove']))
        print(('SCHARF ' if scharf else 'DRY    ') + x['id'], p['title'][:55], '|',
              (p['status'] + '→' + x['status']) if x['status'] else p['status'], '|',
              (p['productType'] + '→' + x['typ']) if x['typ'] else p['productType'], '| +', x['add'], '−', x['remove'])
        n += 1
    if not scharf:
        print(f'DRY: {n} Produkte würden geändert'); return 0
    if n > 30:
        print('ABBRUCH: mehr als 30'); return 1
    json.dump({'zeit': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'produkte': vorher},
              open(SICHERUNG, 'w'), ensure_ascii=False, indent=1)
    fehler = 0
    for z in vorher:
        x = next(y for y in PLAN if y['id'] == z['id'])
        inp = {'id': G + z['id'], 'tags': sorted((set(z['tags']) | set(x['add'])) - set(x['remove']))}
        if x['status']: inp['status'] = x['status']
        if x['typ']: inp['productType'] = x['typ']
        r = gql(UPD, {'i': inp})['productUpdate']
        if r['userErrors']: print('FEHLER', z['id'], r['userErrors']); fehler += 1
    time.sleep(2)
    for z in vorher:   # Rücklesen
        x = next(y for y in PLAN if y['id'] == z['id']); p = lies(z['id'])
        ok = (not x['status'] or p['status'] == x['status']) and (not x['typ'] or p['productType'] == x['typ']) \
            and set(x['add']) <= set(p['tags']) and not (set(x['remove']) & set(p['tags']))
        print('RÜCKLESEN', 'ok ' if ok else 'FALSCH', z['id'], p['status'], p['productType'], [t for t in p['tags'] if t in x['add'] + x['remove']])
        fehler += 0 if ok else 1
    print(f'SCHARF: {len(vorher)} geschrieben, {fehler} Fehler; Sicherung {os.path.relpath(SICHERUNG)}')
    return 1 if fehler else 0


if __name__ == '__main__':
    sys.exit(main('--scharf' in sys.argv, '--zurueck' in sys.argv))
