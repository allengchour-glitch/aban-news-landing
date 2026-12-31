#!/usr/bin/env python3
"""titelbild_ausfuehrung.py — Das Titelbild zeigt die Ware, die CJ schickt (31.12.2026).

ANLASS: Eine Wandleuchte zeigte vorn einen gewellten Schirm, geliefert wird nur der mit grünen Blättern. Gemessen: Bei 3'601 von 66'451 aktiven
Artikeln haben ALLE Ausführungen dasselbe Bild (die Kundin wählt nur die Grösse), und es ist nicht das Titelbild. Bei rund 980 sieht das Titelbild
deutlich anders aus: schwarze Stiefel vorn, beige geliefert; braunes Kleid vorn, weisses geliefert; bei «Malen nach Zahlen» eine leere Leinwand.
Das Bild an der Ausführung stammt von CJ und zeigt, was verschickt wird.

ABLAUF: Export (Ausführungen mit Bild) → Artikel mit genau EINEM gemeinsamen Ausführungsbild, das nicht vorn steht → Farbvergleich der Bildmitte
(Lab-Histogramm, 1 = gleich) → unter GRENZE und ohne Werbetext/Massangabe (bildtext_pruefen) → dieses Bild an Stelle 1. Es wird nur umsortiert, nichts gelöscht.
Ledger dropship/_titelbild_ausfuehrung.tsv: ID, altes Titelbild, Ausführungsbild, Ähnlichkeit, Urteil (gleich | text | bewusst | getauscht | fehler), Datum. Dasselbe Bildpaar wird nie zweimal geprüft.

Titelbilder, die von Hand oder von ChatGPT nach dem Ansehen gewählt wurden (Dateien in texte-von-hand und handentscheide), bleiben vorn: Urteil «bewusst» (31.12.: 13 von 26 Stichproben zeigten dieselbe Ware schöner).

  python3 automation/titelbild_ausfuehrung.py --selbsttest
  python3 automation/titelbild_ausfuehrung.py [--export DATEI] [--cap N]             Probelauf
  SCHARF=1 python3 automation/titelbild_ausfuehrung.py [--export DATEI] [--cap N]     umsortieren (täglich im Aufseher)
  python3 automation/titelbild_ausfuehrung.py --zurueck ID [ID ..]                    altes Titelbild wieder nach vorn (mit SCHARF=1)
"""
import concurrent.futures as cf, io, json, os, subprocess, sys, tempfile, time, urllib.request
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W + '/automation')
LEDGER = W + '/dropship/_titelbild_ausfuehrung.tsv'; GRENZE = 0.6
ABFRAGE = '{products(query:"status:active"){edges{node{id title featuredMedia{id} variants{edges{node{id title media(first:1){edges{node{id}}}}}}}}}}'
G = 'gid://shopify/'


def lesen(zeilen):
    """Export-Zeilen → {ID: (titel, titelbild, ausführungsbild)} für Artikel, deren Ausführungen (mindestens zwei) alle dasselbe Bild tragen und bei denen es nicht vorn steht."""
    P, V = {}, {}
    for l in zeilen:
        z = json.loads(l); i = z['id']
        if '/Product/' in i: P[i] = [z['title'], (z.get('featuredMedia') or {}).get('id'), {}]
        elif '/ProductVariant/' in i: V[i] = z['__parentId']; P[z['__parentId']][2][i] = None
        elif z.get('__parentId') in V: P[V[z['__parentId']]][2][z['__parentId']] = i
    return {i.split('/')[-1]: (t, h, next(iter(v.values()))) for i, (t, h, v) in P.items() if h and len(v) >= 2 and len(set(v.values())) == 1 and next(iter(v.values())) and h not in v.values()}


def merkmal(im):
    """Farbbild der Mitte ohne Hintergrund, als normiertes Histogramm."""
    import numpy as np
    im = im.convert('RGB'); im.thumbnail((120, 120)); a = np.asarray(im.convert('LAB')).astype(int).copy(); a[:, :, 1:] = (a[:, :, 1:] + 128) % 256; h, w = a.shape[:2]   # Pillow legt a und b mit Vorzeichen ab
    rand = np.concatenate([a[:3].reshape(-1, 3), a[-3:].reshape(-1, 3), a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)]); y, x = np.mgrid[0:h, 0:w]
    mitte = np.exp(-(((x - w / 2) / (w * .33)) ** 2 + ((y - h / 2) / (h * .36)) ** 2)); m = (np.abs(a - np.median(rand, 0)).sum(2) > 26) * mitte
    if m.sum() < 60: m = mitte
    a = np.clip(a, [0, 88, 88], [255, 167, 167]); H, _ = np.histogramdd(a.reshape(-1, 3), bins=(6, 10, 10), range=((0, 256), (88, 168), (88, 168)), weights=m.reshape(-1)); g = H.copy()
    for ax in range(3): g = g + 0.5 * (np.roll(H, 1, ax) + np.roll(H, -1, ax))
    return g / np.linalg.norm(g)


def aehnlich(a, b): return round(float((merkmal(a) * merkmal(b)).sum()), 3)


def bild(url):
    from PIL import Image
    for k in range(3):
        try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url + ('&' if '?' in url else '?') + 'width=160', headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read())).convert('RGB')
        except Exception: time.sleep(.7 * (k + 1))
    return None


def stand(p=LEDGER):
    """(ID, Titelbild, Ausführungsbild) → Urteil; Fehler gelten nicht als geprüft."""
    if not os.path.exists(p): return {}
    return {(t[0], t[1], t[2]): t[4] for t in (z.rstrip('\n').split('\t') for z in open(p, encoding='utf-8')) if len(t) == 6 and t[4] != 'fehler'}


def bewusst(ordner=(W + '/dropship/texte-von-hand', W + '/dropship/handentscheide')):
    """{(ID, Medien-Nummer)}, die jemand nach dem Ansehen als Titelbild gewählt hat."""
    B = set()
    for o in ordner:
        for f in os.listdir(o) if os.path.isdir(o) else []:
            if not f.endswith('.jsonl'): continue
            for l in open(o + '/' + f, encoding='utf-8'):
                try: z = json.loads(l)
                except ValueError: continue
                e = z.get('erstes') or z.get('hauptbild') if isinstance(z, dict) else None
                if e: B.add((str(z.get('id')).split('/')[-1], str(e).split('/')[-1]))
    return B


def nach_vorn(gql, pid, mid, warte=time.sleep):
    """Bild an Stelle 1 und zurücklesen → True/False."""
    r = gql('mutation($p:ID!,$v:[MoveInput!]!){productReorderMedia(id:$p,moves:$v){mediaUserErrors{message}}}', {'p': G + 'Product/' + pid, 'v': [{'id': mid, 'newPosition': '0'}]})['productReorderMedia']['mediaUserErrors']
    for _ in range(6):
        if r: return False
        M = gql('query($i:ID!){product(id:$i){media(first:1){nodes{id}}}}', {'i': G + 'Product/' + pid})['product']['media']['nodes']
        if M and M[0]['id'] == mid: return True
        warte(2)
    return False


def export(gql, ziel, abfrage=None):
    i = gql('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}', {'q': abfrage or ABFRAGE})['bulkOperationRunQuery']['bulkOperation']['id']
    for _ in range(150):                                                   # immer die EIGENE Nummer fragen, nie «currentBulkOperation»
        time.sleep(8); n = gql('query($i:ID!){node(id:$i){... on BulkOperation{status url}}}', {'i': i})['node']
        if n['status'] == 'COMPLETED': return subprocess.run(['curl', '-sS', '--fail', '-o', ziel, n['url']], check=True)
        if n['status'] in ('FAILED', 'CANCELED', 'EXPIRED'): break
    raise SystemExit('Export nicht fertig: ' + n['status'])


def lauf(K, gql, urls, holen, textfrei, scharf, schreib, tausch=nach_vorn, wahl=frozenset()):
    """K = {ID: (titel, titelbild, ausführungsbild)} → Zählung."""
    n = {}
    def eins(i):
        t, h, b = K[i]
        if (i, h.split('/')[-1]) in wahl: return i, 1, 'bewusst'
        A, B = (holen(urls[x]) if x in urls else None for x in (h, b))
        if A is None or B is None: return i, 0, 'fehler'
        s = aehnlich(A, B)
        if s >= GRENZE: return i, s, 'gleich'
        f = textfrei(urls[b]); return i, s, 'fehler' if f is None else ('tausch' if f else 'text')
    with cf.ThreadPoolExecutor(8) as ex:
        for i, s, u in ex.map(eins, K):
            t, h, b = K[i]
            if u == 'tausch' and scharf: u = 'getauscht' if tausch(gql, i, b) else 'fehler'
            n[u] = n.get(u, 0) + 1
            if scharf: schreib([i, h.split('/')[-1], b.split('/')[-1], str(s), u, time.strftime('%Y-%m-%d')])
            if u in ('tausch', 'getauscht'): print(f'  {u:9} {i} {s} {t[:60]}', flush=True)
    return n


def main():
    from kaufwille_zeile import gql
    from bildtext_pruefen import von_url_hauptbild
    A = sys.argv[1:]; scharf = os.environ.get('SCHARF') == '1'
    if '--zurueck' in A:
        alt = {}
        for z in open(LEDGER, encoding='utf-8'):
            t = z.rstrip('\n').split('\t')
            if len(t) == 6 and t[4] == 'getauscht': alt[t[0]] = t[1]
        for i in (a for a in A if a.isdigit()): print(i, 'altes Titelbild', alt.get(i), (nach_vorn(gql, i, G + 'MediaImage/' + alt[i]) if scharf else 'Probelauf') if i in alt else 'nicht im Ledger')
        return 0
    cap = int(A[A.index('--cap') + 1]) if '--cap' in A else 10 ** 9; tmp = None
    if '--export' in A: q = A[A.index('--export') + 1]
    else: tmp = q = tempfile.mktemp(suffix='.jsonl', prefix='titelbild_'); export(gql, q)
    try:
        with open(q, encoding='utf-8') as f: K = lesen(f)
    finally:
        if tmp and os.path.exists(tmp): os.remove(tmp)
    da = stand(); ges = len(K); K = dict([(i, x) for i, x in K.items() if (i, x[1].split('/')[-1], x[2].split('/')[-1]) not in da][:cap]); U = {}; I = sorted({m for x in K.values() for m in x[1:]})
    for k in range(0, len(I), 200):
        for m in gql('query($i:[ID!]!){nodes(ids:$i){... on MediaImage{id image{url}}}}', {'i': I[k:k + 200]})['nodes']:
            if m and m.get('image'): U[m['id']] = m['image']['url']
    def textfrei(u):
        w, m = von_url_hauptbild(u + ('&' if '?' in u else '?') + 'width=900'); return None if w < 0 else (w < 4 and not m)
    def schreib(z):
        with open(LEDGER, 'a', encoding='utf-8') as f: f.write('\t'.join(z) + '\n')
    n = lauf(K, gql, U, bild, textfrei, scharf, schreib, wahl=bewusst())
    print(f'TITELBILD-AUSFÜHRUNG: {ges} Artikel mit einem gemeinsamen Ausführungsbild, {len(K)} neu geprüft: ' + (' · '.join(f'{v} {k}' for k, v in sorted(n.items())) or 'nichts'))
    return 0


def selbsttest():
    from PIL import Image, ImageDraw
    F = []; ok = lambda name, x: None if x else F.append(name)
    def ding(farbe, grund='white', wo=(40, 40, 120, 130)):
        im = Image.new('RGB', (160, 160), grund); ImageDraw.Draw(im).rectangle(wo, fill=farbe); return im
    ok('gleiches Bild = 1', aehnlich(ding('red'), ding('red')) > 0.99)
    ok('gleiche Ware, anderer Hintergrund bleibt gleich', aehnlich(ding((150, 20, 30)), ding((150, 20, 30), (225, 225, 220))) >= GRENZE)
    ok('schwarz gegen beige ist verschieden', aehnlich(ding((25, 25, 25)), ding((200, 180, 150))) < GRENZE)
    ok('rot gegen grün ist verschieden', aehnlich(ding((190, 20, 30)), ding((20, 140, 50))) < GRENZE)
    ok('blau gegen violett zählt (a/b mit Vorzeichen richtig gelesen)', aehnlich(ding((40, 60, 200)), ding((200, 40, 180))) < GRENZE)
    p = lambda i, h: json.dumps({'id': G + f'Product/{i}', 'title': f'T{i}', 'featuredMedia': {'id': h} if h else None}); v = lambda i, e: json.dumps({'id': G + f'ProductVariant/{i}', 'title': 'S', '__parentId': G + f'Product/{e}'})
    m = lambda b, e: json.dumps({'id': b, '__parentId': G + f'ProductVariant/{e}'})
    X = [p(1, 'h1'), v(11, 1), m('b1', 11), v(12, 1), m('b1', 12), p(2, 'b2'), v(21, 2), m('b2', 21), v(22, 2), m('b2', 22), p(3, 'h3'), v(31, 3), m('b3', 31), v(32, 3), m('b4', 32), p(4, 'h4'), v(41, 4), m('b5', 41), p(5, 'h5'), v(51, 5), m('b6', 51), v(52, 5), p(6, None), v(61, 6), m('b7', 61), v(62, 6), m('b7', 62)]
    ok('nur gemeinsames Bild, das nicht vorn steht (nicht: schon vorn, zwei Bilder, eine Ausführung, eine ohne Bild, ohne Titelbild)', lesen(X) == {'1': ('T1', 'h1', 'b1')})
    B = {'u_schwarz': ding((25, 25, 25)), 'u_beige': ding((200, 180, 150))}; K = {'1': ('Stiefel', 'x/s', 'x/b'), '2': ('gleich', 'x/s', 'x/s2'), '3': ('kaputt', 'x/s', 'x/k')}; U = {'x/s': 'u_schwarz', 'x/s2': 'u_schwarz', 'x/b': 'u_beige', 'x/k': 'u_weg'}; L, T = [], []
    n = lauf(K, None, U, B.get, lambda u: True, True, L.append, lambda g, i, b: T.append((i, b)) or True); ok('tauscht nur den falschen, Ladefehler ist kein Urteil', n == {'getauscht': 1, 'gleich': 1, 'fehler': 1} and T == [('1', 'x/b')] and sorted(z[4] for z in L) == ['fehler', 'getauscht', 'gleich'])
    T.clear(); L.clear(); n = lauf({'1': K['1']}, None, U, B.get, lambda u: False, True, L.append, lambda g, i, b: T.append(i) or True); ok('Bild mit Werbetext kommt nicht nach vorn', n == {'text': 1} and not T)
    n = lauf({'1': K['1']}, None, U, B.get, lambda u: None, True, L.append, lambda g, i, b: T.append(i) or True); ok('Text nicht lesbar = kein Tausch', n == {'fehler': 1} and not T)
    L.clear(); n = lauf({'1': K['1']}, None, U, B.get, lambda u: True, False, L.append, lambda g, i, b: T.append(i) or True); ok('Probelauf schreibt nichts', n == {'tausch': 1} and not T and not L)
    T.clear(); ok('bewusst gewähltes Titelbild bleibt', lauf({'1': K['1']}, None, U, B.get, lambda u: True, True, L.append, lambda g, i, b: T.append(i) or True, {('1', 's')}) == {'bewusst': 1} and not T)
    with tempfile.TemporaryDirectory() as o:
        open(o + '/a.jsonl', 'w').write('{"id":"5","erstes":"77"}\nkaputt\n{"id":"6","hauptbild":"gid://shopify/MediaImage/88"}\n{"id":"7"}\n'); ok('bewusste Wahl aus den Dateien', bewusst((o, o + '/fehlt')) == {('5', '77'), ('6', '88')})
    ok('Tausch nicht angekommen = Fehler', lauf({'1': K['1']}, None, U, B.get, lambda u: True, True, L.append, lambda g, i, b: False) == {'fehler': 1})
    with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False) as f: f.write('1\th\tb\t0.1\tgetauscht\t2026-12-31\n2\th\tb\t0\tfehler\t2026-12-31\n')
    ok('Fehler werden wieder geprüft', stand(f.name) == {('1', 'h', 'b'): 'getauscht'}); os.remove(f.name)
    Z = {'erst': 'h'}
    def g2(q, x):
        if 'Reorder' in q: Z['erst'] = x['v'][0]['id']; return {'productReorderMedia': {'mediaUserErrors': []}}
        return {'product': {'media': {'nodes': [{'id': Z['erst']}]}}}
    ok('Umsortieren mit Rücklesen', nach_vorn(g2, '1', 'b', lambda s: None) and Z['erst'] == 'b')
    ok('Rücklesen zeigt anderes Bild = nicht geschafft', not nach_vorn(lambda q, x: {'productReorderMedia': {'mediaUserErrors': []}} if 'Reorder' in q else {'product': {'media': {'nodes': [{'id': 'h'}]}}}, '1', 'b', lambda s: None))
    print('TITELBILD-AUSFÜHRUNG Selbsttest:', 'OK (17)' if not F else 'FEHLER ' + ' | '.join(F)); return 1 if F else 0


if __name__ == '__main__': sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
