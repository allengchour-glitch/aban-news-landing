#!/usr/bin/env python3
"""sperre_loesen.py — gibt Ausführungen wieder frei, die der Verlustschutz gesperrt hat, obwohl ihr Preis längst die Kosten deckt (28.12.2026).

BEFUND (28.12.2026, live gemessen): preis_verlustschutz sperrt eine Ausführung (DENY, Bestand geführt, Menge 0 = «ausverkauft»), wenn der alte
Preis weniger als halb so hoch war wie der kostendeckende. Seit dem 02.10. setzt es dabei den richtigen Preis, die Sperre blieb aber für immer
stehen: 3'728 Ausführungen in 439 aktiven Artikeln (40 % ihrer Auswahl), meist ganz normale Fälle wie «Hoodie-Set, Grösse 2XL, CHF 30.90».

REGEL, je Ausführung (alles live gelesen):
  1. Sie steht als «sperren» im Protokoll des Verlustschutzes und ist heute noch gesperrt. Fremde Sperren (kein CJ-Bestand, Rücknahme) bleiben.
  2. Ihr Preis deckt die Kosten (preis_verlustschutz.boden).
  3. Der Preis passt zu den offenen Ausführungen: höchstens 1.8-mal die teuerste. Grössere Sprünge gehen nur durch, wenn das Gewicht sie erklärt
     (grosse Decke, Set) — nie bei Kleidern und Schuhen: dort ist ein Sprung ein Datenfehler bei CJ (Schuh in 41 mit 5.9 kg), und CJ rechnet die
     Fracht nach genau diesem Gewicht ab.
Danach: CONTINUE + ohne Bestandsführung, wie die Geschwister. Den Lagerstand prüft cj_lager_abgleich im normalen Umlauf weiter.

  python3 automation/sperre_loesen.py                Trockenlauf
  SCHARF=1 [CAP=500] python3 automation/sperre_loesen.py
  SCHARF=1 python3 automation/sperre_loesen.py --zurueck     alles aus dem eigenen Protokoll wieder sperren
  python3 automation/sperre_loesen.py --selbsttest"""
import os, sys, json, time, collections, concurrent.futures as F
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
PROTOKOLL = os.path.join(REPO, 'dropship', '_preis_verlustschutz.txt')
LAGER = os.path.join(REPO, 'dropship', '_cj_lager.tsv')
BUCH = os.path.join(REPO, 'dropship', '_sperre_geloest.tsv')
SPRUNG, SPRUNG_SCHWER, PREIS_MAX, GRAMM_MAX = 1.8, 4.5, 300.0, 10000
KLEIDER = ('mode', 'schuh', 'kleid', 'shirt', 'kostüm', 'sneaker', 'jacke', 'hose', 'bademode', 'shorts', 'cardigan', 'blazer')

def gesperrt(v):
    return v['inventoryPolicy'] == 'DENY' and v['inventoryItem']['tracked'] and (v.get('inventoryQuantity') or 0) <= 0

def gramm(v):
    w = ((v['inventoryItem'].get('measurement') or {}).get('weight') or {})
    g = float(w.get('value') or 0)
    return g * 1000 if w.get('unit') == 'KILOGRAMS' else g

def urteil(v, offen, typ, boden):
    """('frei'|'bleibt', Grund)"""
    uc = (v['inventoryItem'].get('unitCost') or {}).get('amount')
    if uc is None: return 'bleibt', 'kein Einkaufspreis'
    preis = float(v['price'])
    if preis < boden(float(uc)) - 0.01: return 'bleibt', 'Preis deckt die Kosten nicht'
    if not offen: return 'bleibt', 'keine offene Ausführung zum Vergleich'
    t = max(offen, key=lambda x: float(x['price'])); q = preis / float(t['price'])
    if gramm(v) > GRAMM_MAX: return 'bleibt', f'{gramm(v)/1000:.1f} kg: Fracht frisst den Preis'
    if q <= SPRUNG: return 'frei', f'Preis {q:.2f}× der teuersten offenen'
    if any(k in typ.lower() for k in KLEIDER): return 'bleibt', f'Kleidung/Schuhe mit Preissprung {q:.2f}× (Gewicht bei CJ falsch)'
    if preis > PREIS_MAX or gramm(v) > GRAMM_MAX or q > SPRUNG_SCHWER: return 'bleibt', f'Preissprung {q:.2f}×, CHF {preis:.0f}, {gramm(v)/1000:.1f} kg'
    if not gramm(t) or gramm(v) / gramm(t) < q * 0.8: return 'bleibt', f'Preissprung {q:.2f}× ohne Mehrgewicht'
    if gramm(v) / gramm(t) > 5: return 'bleibt', f'Gewicht {gramm(v)/gramm(t):.1f}× der offenen (Datenfehler?)'
    return 'frei', f'Preis {q:.2f}×, Gewicht {gramm(v)/gramm(t):.2f}× der offenen'

def aus_protokoll():
    S = set()
    for z in open(PROTOKOLL, encoding='utf-8'):
        a = z.split('\t', 2)
        if len(a) > 1 and a[1] == 'sperren': S.add('gid://shopify/ProductVariant/' + a[0])
    return S

def ohne_lager():
    """Ausführungen, die der Lagerabgleich selbst gesperrt und nicht wieder freigegeben hat."""
    zu = set()
    if not os.path.exists(LAGER): return zu
    for z in open(LAGER, encoding='utf-8'):
        if 'deny:g' not in z and 'zurueck:g' not in z: continue
        for a in z.rstrip('\n').split('\t'):
            if a.startswith('deny:'): zu |= {x for x in a[5:].split(',') if x}
            elif a.startswith('zurueck:'): zu -= {x for x in a[8:].split(',') if x}
    return zu

Q = '''query($i:[ID!]!){nodes(ids:$i){... on Product{id title handle status productType variants(first:250){nodes{id title sku price inventoryPolicy inventoryQuantity
 inventoryItem{tracked unitCost{amount} measurement{weight{value unit}}}}}}}}'''
M = '''mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){productVariants{id inventoryPolicy inventoryItem{tracked}} userErrors{field message}}}'''

def selbsttest():
    boden = lambda ek: ek * 1.25
    V = lambda preis, ek, g=300, zu=False: {'price': str(preis), 'inventoryPolicy': 'DENY' if zu else 'CONTINUE', 'inventoryQuantity': 0,
        'inventoryItem': {'tracked': zu, 'unitCost': None if ek is None else {'amount': str(ek)}, 'measurement': {'weight': {'value': g, 'unit': 'GRAMS'}}}}
    F_ = [('normale Grösse', V(30.9, 22), [V(28.9, 20)], 'Damenmode', 'frei'),
          ('Preis unter den Kosten', V(20.9, 22), [V(28.9, 20)], 'Damenmode', 'bleibt'),
          ('ohne Einkaufspreis', V(30.9, None), [V(28.9, 20)], 'Damenmode', 'bleibt'),
          ('nichts offen', V(30.9, 22), [], 'Damenmode', 'bleibt'),
          ('Schuh mit 5.9 kg', V(130.9, 100, 5900), [V(29.9, 20, 730)], 'Herrenschuhe', 'bleibt'),
          ('Kleid, Sprung mit passendem Gewicht', V(60.9, 45, 1000), [V(29.9, 20, 400)], 'Damenmode', 'bleibt'),
          ('grosse Decke', V(96.9, 70, 3250), [V(30.9, 22, 750)], 'Heimtextilien', 'frei'),
          ('Sprung ohne Mehrgewicht', V(96.9, 70, 760), [V(30.9, 22, 750)], 'Heimtextilien', 'bleibt'),
          ('Gewicht 18-fach', V(94.9, 70, 4140), [V(22.9, 15, 220)], 'Gadget', 'bleibt'),
          ('zu teuer', V(431.9, 300, 9000), [V(226.9, 150, 4000)], 'Sport & Outdoor', 'bleibt'),
          ('zu schwer', V(268.9, 200, 11000), [V(126.9, 90, 4600)], 'Sport & Outdoor', 'bleibt'),
          ('Sprung über 4.5', V(168.9, 130, 5850), [V(30.9, 22, 1200)], 'Heimtextilien', 'bleibt'),
          ('schwer ohne Sprung', V(221.9, 170, 10050), [V(180.9, 140, 8020)], 'Sport & Outdoor', 'bleibt'),
          ('genau 1.8', V(54.0, 40), [V(30.0, 22)], 'Damenmode', 'frei')]
    ok = 0
    for name, v, offen, typ, soll in F_:
        ist = urteil(v, offen, typ, boden)[0]; ok += ist == soll
        if ist != soll: print('✗', name, 'soll', soll, 'ist', urteil(v, offen, typ, boden))
    G = [(V(1, 1, zu=True), True), ({**V(1, 1, zu=True), 'inventoryQuantity': 3}, False), (V(1, 1), False)]
    for v, soll in G: ok += gesperrt(v) == soll
    n = len(F_) + len(G); print(f'Selbsttest: {ok}/{n}'); sys.exit(0 if ok == n else 1)

def main():
    if '--selbsttest' in sys.argv: selbsttest()
    from kaufwille_zeile import gql
    from preis_verlustschutz import boden
    scharf = os.environ.get('SCHARF') == '1'; cap = int(os.environ.get('CAP', 10**6)); zurueck = '--zurueck' in sys.argv
    if zurueck:
        P = collections.defaultdict(list)
        for z in open(BUCH, encoding='utf-8'):
            a = z.rstrip('\n').split('\t')
            if len(a) > 3 and a[1].startswith('gid'): P[a[1]].append(a[2])
        n = 0
        for p, vs in P.items():
            if scharf:
                r = gql(M, {'p': p, 'v': [{'id': v, 'inventoryPolicy': 'DENY', 'inventoryItem': {'tracked': True}} for v in vs]})['productVariantsBulkUpdate']
                if r['userErrors']: print('✗', p, r['userErrors'][:1]); continue
            n += len(vs)
        print('SPERREN-LÖSEN zurück:', n, 'Ausführungen', '' if scharf else '(Trockenlauf)'); return
    S = aus_protokoll() - ohne_lager(); I = sorted(S)
    eigene = {z.split('\t')[2] for z in open(BUCH, encoding='utf-8') if z.count('\t') > 3} if os.path.exists(BUCH) else set()
    def stand(b): return gql('query($i:[ID!]!){nodes(ids:$i){... on ProductVariant{id inventoryPolicy inventoryQuantity inventoryItem{tracked} product{id status}}}}', {'i': b})['nodes']
    P = set()
    with F.ThreadPoolExecutor(3) as ex:
        for r in ex.map(stand, [I[k:k+100] for k in range(0, len(I), 100)]):
            P |= {x['product']['id'] for x in r if x and x['product']['status'] == 'ACTIVE' and gesperrt(x)}
    P = sorted(P); st = collections.Counter(); gruende = collections.Counter(); plan = []
    def lies(b): return gql(Q, {'i': b})['nodes']
    with F.ThreadPoolExecutor(3) as ex:
        for r in ex.map(lies, [P[k:k+10] for k in range(0, len(P), 10)]):
            for p in r:
                # Vergleich nur mit Ausführungen, die NIE gesperrt waren: sonst hebt jede Freigabe die Latte, und der nächste Tageslauf gibt die
                # nächstteurere frei (28.12.: Kettlebell 24 kg für CHF 519.90 kam erst im zweiten Lauf durch).
                V = p['variants']['nodes']; offen = [v for v in V if not gesperrt(v) and v['id'] not in eigene] or [v for v in V if not gesperrt(v)]; frei = []
                for v in V:
                    if not gesperrt(v) or v['id'] not in S: continue
                    u, g = urteil(v, offen, p['productType'], boden); st[u] += 1; gruende[(u, g.split(' ')[0] + ' ' + (g.split(' ')[1] if ' ' in g else ''))] += 1
                    if u == 'frei': frei.append((v, g))
                    elif '-v' in sys.argv: print('  bleibt', p['id'][-14:], p['title'][:40], '|', v['title'][:30], v['price'], '|', g)
                if frei: plan.append((p, frei))
    print(f"{len(P)} aktive Artikel mit gesperrten Ausführungen · frei {st['frei']} in {len(plan)} Artikeln · bleibt {st['bleibt']}", flush=True)
    n = f = 0
    def schreib(a):
        p, frei = a
        r = gql(M, {'p': p['id'], 'v': [{'id': v['id'], 'inventoryPolicy': 'CONTINUE', 'inventoryItem': {'tracked': False}} for v, _ in frei]})['productVariantsBulkUpdate']
        ist = {x['id']: x for x in r['productVariants'] or []}
        falsch = r['userErrors'] or [v['id'] for v, _ in frei if (ist.get(v['id']) or {}).get('inventoryPolicy') != 'CONTINUE' or ist[v['id']]['inventoryItem']['tracked']]
        return p, frei, falsch
    if scharf:
        with F.ThreadPoolExecutor(3) as ex, open(BUCH, 'a', encoding='utf-8') as g:
            for p, frei, falsch in ex.map(schreib, plan[:cap]):
                if falsch: f += 1; print('  ✗', p['id'][-14:], str(falsch)[:160], flush=True); continue
                for v, grund in frei: g.write('\t'.join([time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), p['id'], v['id'], v['price'], grund, v['title'].replace('\t', ' ')]) + '\n')
                n += len(frei)
        print(f"SPERREN-LÖSEN: {n} Ausführungen in {min(cap, len(plan)) - f} Artikeln wieder kaufbar, {f} Fehler, {st['bleibt']} bleiben gesperrt" + (' ⚠️' if f else ''))
        if not f and len(plan) <= cap: print('FERTIG ' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    else: print('SPERREN-LÖSEN (Trockenlauf): nichts geschrieben')

if __name__ == '__main__': main()
