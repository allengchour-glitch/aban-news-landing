#!/usr/bin/env python3
"""codex_namen_paket.py — Pakete für ChatGPT/Codex: Ausführungen, die nur «Modell 1, 2, 3» heissen, nach ihrem Bild benennen (31.12.2026).

ANLASS: Eine elektrische Vorhangschiene für CHF 125 bis 214 bot «Modell 1–9» an; auf den Bildern steht «2M» bis «6M». Eine Ladeschale für Volvo bot «Modell 1–5» statt V60 bis XC90.
Gemessen: 1'864 aktive Artikel mit solchen Nummern, bei 1'575 hat jede Nummer ihr eigenes Bild. CJ kennt meist selbst nur «Style 1», also hilft nur der Blick aufs Bild.

  python3 automation/codex_namen_paket.py EXPORT.jsonl AB=81 [JE=60] [CAP=99999]     schreibt dropship/codex-auftrag-2812/ein_N.jsonl (nie über eine vorhandene Datei)
  python3 automation/codex_namen_paket.py --selbsttest
EXPORT = Zeilen aus titelbild_ausfuehrung.ABFRAGE (Artikel, Ausführungen, erstes Bild). Karten wie codex_paket_bauen.py, dazu «wert_bild»: Wert → Nummer des Bildes. Artikel in offenen Paketen fallen weg."""
import collections, concurrent.futures as cf, json, os, re, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W + '/automation'); O = W + '/dropship/codex-auftrag-2812'
NUMMER = re.compile(r'^(?:Modell|Stil|Variante|Typ|Design|Ausführung|Muster|Motiv|Set)\s?0?\d{1,3}$')
SPAETER = re.compile(r'(?i)ohr(ring|steck|häng|clip)|kette|armband|armreif|\bringe?\b|nägel|nagel|kissen|wimper|lippen|schal\b|kleid|bluse|shirt|hemd|hose|pullover|brosche|puzzle|baustein|sticker|poster|wandbild|vorhangstoff|socken|strumpf|kostüm|weihnacht|stoff\b|diamond|malen')

VORNE = ('Elektronik', 'Werkzeug & Heimwerken', 'Auto-Zubehör', 'Gadget', 'Spass-Elektronik', 'Gaming-Zubehör', 'Beleuchtung', 'Büro & Home Office', 'Bürobedarf', 'Musikinstrumente', 'Küche & Bar', 'Haushalt & Wohnen', 'Aufbewahrung & Organizer', 'Haustierbedarf', 'Sport & Outdoor')


def reihe(k):
    """Geräte, Werkzeug und Haushalt zuerst: Dort bestellt man mit einer Nummer am ehesten das Falsche. Mode, Schmuck und Motive zuletzt."""
    return bool(SPAETER.search(k['titel'])), VORNE.index(k['gruppe']) if k['gruppe'] in VORNE else 99, k['gruppe'] or '', k['titel']


def kandidaten(zeilen):
    """→ {ID: {Wert: Bild}} für Artikel mit mindestens zwei Nummern-Werten, die fast alle ein eigenes Bild haben."""
    V, P = {}, collections.defaultdict(lambda: collections.defaultdict(set))
    for l in zeilen:
        z = json.loads(l); i = z['id']
        if '/ProductVariant/' in i: V[i] = (z['__parentId'].split('/')[-1], z['title'])
        elif z.get('__parentId') in V:
            p, t = V[z['__parentId']]
            for w in t.split(' / '):
                if NUMMER.match(w): P[p][w].add(i.split('/')[-1])
    R = {}
    for p, werte in P.items():
        W_ = {w: next(iter(b)) for w, b in werte.items() if len(b) == 1}
        if len(werte) >= 2 and len(set(W_.values())) >= 2 and len(set(W_.values())) >= .8 * len(werte): R[p] = W_
    return R


def karte_namen(p, werte, karte, urls):
    """Artikelkarte mit Hauptbild und einem Bild je Nummer; None, wenn die Nummern inzwischen weg sind."""
    k, _ = karte(p, {'art': 'namen', 'grund': '', 'ware': ''}); da = {v['name'] for o in p['options'] for v in o['optionValues'] if v['hasVariants']}; werte = {w: b for w, b in werte.items() if w in da and b in urls}
    if len(werte) < 2: return None
    B = [m['id'].split('/')[-1] for m in p['media']['nodes'] if m['id'].split('/')[-1] in urls][:1]
    for b in werte.values():
        if b not in B: B.append(b)
    k.pop('bild_ids', None); k['auswahl'] = {o['name']: [v['name'] for v in o['optionValues'] if v['hasVariants']] for o in p['options'] if o['name'] != 'Title'}
    return {**k, 'vorschlag': '', 'befund': 'namen: Die Ausführungen heissen nur nach Nummern, benenne sie nach ihrem Bild', 'wert_bild': {w: B.index(b) + 1 for w, b in werte.items()}, 'bild_ids': B, 'bilder': [urls[b].split('?')[0] + '?width=500' for b in B]}


def main():
    from kaufwille_zeile import gql
    from titel_text_paket import Q, karte
    from codex_lieferung import abgenommen
    A = [a for a in sys.argv[1:] if '=' not in a]; E = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); ab, je, cap = int(E['AB']), int(E.get('JE', 60)), int(E.get('CAP', 99999)); fertig = abgenommen()
    if os.path.exists(f'{O}/ein_{ab}.jsonl'): sys.exit(f'ein_{ab}.jsonl gibt es schon: AB höher setzen')
    offen = {json.loads(z)['id'] for f in os.listdir(O) if (m := re.fullmatch(r'ein_(\d+)\.jsonl', f)) and int(m[1]) not in fertig for z in open(f'{O}/{f}', encoding='utf-8')}
    with open(A[0], encoding='utf-8') as f: R = {i: w for i, w in kandidaten(f).items() if i not in offen}
    I = list(R); K = []; q = Q.replace('media(first:30)', 'media(first:100)')
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(lambda b: gql(q, {'i': ['gid://shopify/Product/' + i for i in b]})['nodes'], [I[k:k + 8] for k in range(0, len(I), 8)]):
            for p in r:
                if not p or p['status'] != 'ACTIVE' or any(t.endswith('-nicht-live') for t in p['tags']): continue
                k = karte_namen(p, R[p['id'].split('/')[-1]], karte, {m['id'].split('/')[-1]: m['image']['url'] for m in p['media']['nodes'] if m.get('image')})
                if k: K.append(k)
    K.sort(key=reihe); K = K[:cap]; n = 0
    for a in range(0, len(K), je):
        with open(f'{O}/ein_{ab + n}.jsonl', 'x', encoding='utf-8') as f:
            for nr, k in enumerate(K[a:a + je]): f.write(json.dumps({'nr': nr + 1, **k}, ensure_ascii=False) + '\n')
        n += 1
    print(f'{len(K)} Artikel mit {sum(len(k["wert_bild"]) for k in K)} Nummern in {n} Paketen ({ab}–{ab + n - 1}); {len(I) - len(K)} fielen weg')


def selbsttest():
    F = []; ok = lambda n, x: None if x else F.append(n); G = 'gid://shopify/'
    v = lambda i, e, t: json.dumps({'id': f'{G}ProductVariant/{i}', 'title': t, '__parentId': f'{G}Product/{e}'}); m = lambda b, e: json.dumps({'id': f'{G}MediaImage/{b}', '__parentId': f'{G}ProductVariant/{e}'})
    X = [v(1, 9, 'Modell 1 / S'), m('a', 1), v(2, 9, 'Modell 1 / M'), m('a', 2), v(3, 9, 'Modell 2 / S'), m('b', 3), v(4, 8, 'Modell 1'), m('c', 4), v(5, 8, 'Modell 2'), m('c', 5), v(6, 7, 'Rot'), m('d', 6), v(7, 7, 'Blau'), m('e', 7), v(8, 6, 'Modell 1'), m('f', 8), v(9, 6, 'Modell 2')]
    ok('eigenes Bild je Nummer; nicht: gleiches Bild, Farbnamen, Nummer ohne Bild', kandidaten(X) == {'9': {'Modell 1': 'a', 'Modell 2': 'b'}})
    ok('Nummer erkannt', all(NUMMER.match(x) for x in ('Modell 1', 'Stil 12', 'Set 3', 'Motiv 07')) and not any(NUMMER.match(x) for x in ('Modell 570, 2 Blätter', 'Set', '2 m', 'Modell A')))
    p = {'options': [{'name': 'Modell', 'optionValues': [{'name': 'Modell 1', 'hasVariants': True}, {'name': 'Modell 2', 'hasVariants': True}]}], 'media': {'nodes': [{'id': G + 'MediaImage/h'}, {'id': G + 'MediaImage/a'}, {'id': G + 'MediaImage/b'}]}}
    k = karte_namen(p, {'Modell 1': 'a', 'Modell 2': 'b'}, lambda p, b: ({'id': '9', 'titel': 'T', 'gruppe': '', 'bild_ids': []}, []), {'h': 'uh?v=1', 'a': 'ua', 'b': 'ub'})
    ok('Karte: Hauptbild zuerst, Nummern zeigen auf ihr Bild', k['bild_ids'] == ['h', 'a', 'b'] and k['wert_bild'] == {'Modell 1': 2, 'Modell 2': 3} and k['bilder'][0] == 'uh?width=500')
    ok('inzwischen umbenannt = keine Karte', karte_namen({**p, 'options': [{'name': 'Farbe', 'optionValues': [{'name': 'Rot', 'hasVariants': True}]}]}, {'Modell 1': 'a', 'Modell 2': 'b'}, lambda p, b: ({}, []), {'a': 'x', 'b': 'y'}) is None)
    r = [reihe({'titel': t, 'gruppe': g}) for t, g in (('Ladegerät', 'Elektronik'), ('Gürtel', 'Damenmode'), ('Damenkleid', 'Elektronik'))]; ok('Geräte vor Mode vor Motiven', r == sorted(r))
    print('CODEX-NAMEN-PAKET Selbsttest:', 'OK (5)' if not F else 'FEHLER ' + ' | '.join(F)); return 1 if F else 0


if __name__ == '__main__': sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
