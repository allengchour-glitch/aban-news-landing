#!/usr/bin/env python3
"""farbname_bild_wache.py — «Schwarz» zeigt den roten Schuh, «Rot» den schwarzen: vertauschte Bilder zweier Farben finden und tauschen (31.12.2026).

ANLASS: Seit jede Farbe ihr Lieferantenbild zeigt (variantenbild_galerie.py), wird sichtbar, dass der Lieferant manchmal zwei Bilder vertauscht hat (Halbschuh 15450751959425: «Black» = roter Schuh, «Red» = schwarzer).
Bestellt wird nach dem NAMEN der Ausführung, also gehört das Bild zum Namen, nicht umgekehrt.

MESSUNG: Farbanteile der Ware in der Bildmitte (Hintergrund = Randfarbe abgezogen), eingeteilt in elf Klassen. Nur eindeutige Fälle: Bei zwei Farben A und B passt auf keinem der beiden Bilder der eigene Name (< EIGEN),
aber jeweils der andere (> FREMD). Einseitige Widersprüche werden nur gemeldet, nie geändert.
  python3 automation/farbname_bild_wache.py --selbsttest
  python3 automation/farbname_bild_wache.py --neu 3                                täglich im Aufseher: nur Artikel der letzten 3 Tage messen, neue Verdachtsfälle nach dropship/_farbname_bild_verdacht.tsv
  python3 automation/farbname_bild_wache.py --nur-export DATEI                     Bulk-Export mit Bildadressen (kostet keine Abfragepunkte)
  python3 automation/farbname_bild_wache.py --export DATEI [--ids DATEI] [--bericht AUS.tsv]      messen, nichts ändern
  SCHARF=1 python3 automation/farbname_bild_wache.py --tauschen AUS.tsv [ID ..]     vertauschte Bilder nach dem Ansehen tauschen (nur die genannten IDs, sonst alle «vertauscht»)
  python3 automation/farbname_bild_wache.py --vorschlag AUS.tsv --nach ZIEL.jsonl [ID ..]     für jeden Widerspruch das passende Bild in der Galerie suchen (auch Ketten über drei und mehr Farben);
                                                                                             nach dem Ansehen als «variante_bild» mit handentscheide.py schreiben
Ledger der Tausche: dropship/_farbname_bild.tsv."""
import collections, concurrent.futures as cf, io, json, os, re, sys, threading, time, urllib.request
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W + '/automation')
G = 'gid://shopify/'; LEDGER = W + '/dropship/_farbname_bild.tsv'; VERDACHT = W + '/dropship/_farbname_bild_verdacht.tsv'; EIGEN, FREMD = 0.10, 0.30
ABFRAGE = '{products(query:"status:active"){edges{node{id title options{name} variants{edges{node{id title media(first:1){edges{node{id ... on MediaImage{image{url}}}}}}}}}}}}'
NAME = [('schwarz', r'schwarz|black|anthrazit'), ('weiss', r'weiss|white|milchig|elfenbein'), ('rot', r'\brot|weinrot|dunkelrot|bordeaux|burgund|ziegelrot|\bred\b'), ('blau', r'blau|navy|marine|\bblue\b|jeans'), ('gruen', r'grün|oliv|mint|\bgreen\b|khakigrün'),
        ('gelb', r'gelb|senf|\byellow\b'), ('pink', r'pink|rosa|\brose\b|fuchsia'), ('lila', r'lila|violett|lavendel|purple|flieder'), ('orange', r'orange'), ('braun', r'braun|kaffee|schoko|kamel|cognac'), ('grau', r'\bgrau|hellgrau|dunkelgrau|silbergrau')]
NICHT = re.compile(r'(?i)[+/&]| und | mit |set\b|leopard|gestreift|karier|muster|gemustert|bunt|farbig|transparent|gold|silber|\d')


def klasse(name):
    """Farbname → Klasse, nur wenn genau EINE Farbe genannt ist («Schwarz-Rot», «Weiss mit Gold» sagen nichts Eindeutiges)."""
    n = name.strip().lower()
    if NICHT.search(n) or '-' in n: return None
    T = [k for k, r in NAME if re.search(r, n)]
    return T[0] if len(T) == 1 else ('rot' if set(T) == {'rot', 'pink'} and 'rosenrot' not in n else None)


def anteile(im):
    """Anteile der Farbklassen an der Ware in der Bildmitte."""
    import numpy as np
    im = im.convert('RGB'); im.thumbnail((110, 110)); a = np.asarray(im).astype(float) / 255; h, w = a.shape[:2]
    rand = np.median(np.concatenate([a[:3].reshape(-1, 3), a[-3:].reshape(-1, 3), a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)]), 0)
    y, x = np.mgrid[0:h, 0:w]; mitte = np.exp(-(((x - w / 2) / (w * .30)) ** 2 + ((y - h / 2) / (h * .33)) ** 2)); vor = np.abs(a - rand).max(2) > .10; g = mitte * vor
    if g.sum() < .06 * mitte.sum(): g = mitte                                    # weisse Ware auf weissem Grund
    mx, mn = a.max(2), a.min(2); v, d = mx, mx - mn; s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0); r, gr, b = a[..., 0], a[..., 1], a[..., 2]; D = np.maximum(d, 1e-6)
    t = np.where(mx == r, ((gr - b) / D) % 6, np.where(mx == gr, (b - r) / D + 2, (r - gr) / D + 4)) * 60
    K = {'schwarz': (v < .24) | ((v < .34) & (s < .28)), 'weiss': (v > .82) & (s < .13), 'grau': (s < .15) & (v >= .34) & (v <= .82)}; bunt = ~(K['schwarz'] | K['weiss'] | K['grau'])
    K.update({'rot': bunt & ((t < 14) | (t > 342)) & (s > .45), 'pink': bunt & (((t > 300) & (t <= 342) & (s > .13)) | (((t < 14) | (t > 342)) & (s <= .45) & (v > .55))), 'orange': bunt & (t >= 14) & (t < 42) & (s > .55) & (v > .60),
              'braun': bunt & (t >= 8) & (t < 48) & (s > .22) & (v <= .62), 'gelb': bunt & (t >= 42) & (t < 70) & (s > .38) & (v > .5), 'gruen': bunt & (t >= 70) & (t < 172) & (s > .13), 'blau': bunt & (t >= 172) & (t < 256) & (s > .17), 'lila': bunt & (t >= 256) & (t <= 300) & (s > .13)})
    return {k: round(float((g * m).sum() / g.sum()), 3) for k, m in K.items()}


def urteil(P):
    """P = {Farbname: (Klasse, Anteile)} → [('vertauscht', A, B) | ('widerspruch', A, sichtbare Klasse)]"""
    R, weg = [], set(); L = list(P)
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            (ka, sa), (kb, sb) = P[a], P[b]
            if ka != kb and sa[ka] < EIGEN and sb[kb] < EIGEN and sa[kb] > FREMD and sb[ka] > FREMD: R.append(('vertauscht', a, b)); weg |= {a, b}
    for a in L:
        k, s = P[a]; o = max((x for x in s if x not in (k, 'weiss', 'grau')), key=s.get)
        if a not in weg and k in ('schwarz', 'rot', 'blau', 'gruen', 'gelb', 'pink', 'lila') and s[k] < .03 and s[o] > .55 and {k, o} not in ({'schwarz', 'blau'}, {'rot', 'pink'}, {'rot', 'orange'}, {'rot', 'braun'}, {'gelb', 'orange'}, {'gelb', 'braun'}, {'lila', 'blau'}, {'lila', 'pink'}, {'gruen', 'blau'}, {'schwarz', 'braun'}, {'gruen', 'braun'}, {'gruen', 'gelb'}, {'gruen', 'schwarz'}): R.append(('widerspruch', a, o))
    return R


def lesen(zeilen, nur=None):
    """Export → {ID: (titel, Feldname, Feldnummer, {Farbname: (Medien-ID, URL)})}: Artikel mit mindestens zwei eindeutigen Farben und verschiedenen Bildern."""
    P, V = {}, {}
    for l in zeilen:
        z = json.loads(l); i = z['id']
        if '/Product/' in i:
            if not nur or i.split('/')[-1] in nur: P[i] = (z['title'], [o['name'] for o in z.get('options') or []], collections.OrderedDict())
        elif '/ProductVariant/' in i:
            if z['__parentId'] in P: V[i] = (z['__parentId'], z['title'])
        elif z.get('__parentId') in V and z.get('image'):
            p, t = V[z['__parentId']]; P[p][2].setdefault(t, (i, z['image']['url']))
    R = {}
    for i, (t, O, B) in P.items():
        for n, o in enumerate(O):
            if not re.match(r'(?i)farb|color|ausführung|modell|variante', o): continue
            F = collections.OrderedDict()
            for x, m in B.items():
                y = x.split(' / ')
                if n < len(y) and klasse(y[n]): F.setdefault(y[n], m)
            if len({klasse(f) for f in F}) >= 2 and len({m for m, _ in F.values()}) >= 2: R[i.split('/')[-1]] = (t, o, n, F); break
    return R


def bild(url):
    from PIL import Image
    for k in range(3):
        try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url + ('&' if '?' in url else '?') + 'width=140', headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read())).convert('RGB')
        except Exception: time.sleep(.6 * (k + 1))
    return None


def tauschen(gql, pid, feld, a, b, scharf):
    """Bilder der Farben a und b am Artikel tauschen (alle Grössen) und zurücklesen."""
    lies = lambda: gql('query($i:ID!){product(id:$i){variants(first:250){nodes{id selectedOptions{name value} media(first:1){nodes{id}}}}}}', {'i': G + 'Product/' + pid})['product']['variants']['nodes']
    V = lies(); f = lambda v: next((o['value'] for o in v['selectedOptions'] if o['name'] == feld), None); m = lambda v: v['media']['nodes'][0]['id'] if v['media']['nodes'] else None
    A, B = [v for v in V if f(v) == a], [v for v in V if f(v) == b]; ma, mb = {m(v) for v in A}, {m(v) for v in B}
    if len(ma) != 1 or len(mb) != 1 or None in ma | mb or ma == mb: return 'uneinheitlich'
    ma, mb = ma.pop(), mb.pop(); um = [(v['id'], ma, mb) for v in A] + [(v['id'], mb, ma) for v in B]
    if not scharf: return f'würde {len(um)} tauschen'
    r = gql('mutation($p:ID!,$v:[ProductVariantDetachMediaInput!]!){productVariantDetachMedia(productId:$p,variantMedia:$v){userErrors{message}}}', {'p': G + 'Product/' + pid, 'v': [{'variantId': v, 'mediaIds': [x]} for v, x, _ in um]})['productVariantDetachMedia']['userErrors']
    r += gql('mutation($p:ID!,$v:[ProductVariantAppendMediaInput!]!){productVariantAppendMedia(productId:$p,variantMedia:$v){userErrors{message}}}', {'p': G + 'Product/' + pid, 'v': [{'variantId': v, 'mediaIds': [n]} for v, _, n in um]})['productVariantAppendMedia']['userErrors']
    ist = {v['id']: m(v) for v in lies()}; return 'getauscht' if not r and all(ist.get(v) == n for v, _, n in um) else f'FEHLER {r[:1]}'


def vorschlaege(farben, bilder):
    """farben = {Name: Medien-ID heute}, bilder = {Medien-ID: Anteile} → [(Name, alt, neu, Anteil)]. Bilder, die zu einer stimmigen Farbe gehören, bleiben bei ihr."""
    falsch, fest = [], set()
    for f, m in farben.items():
        k = klasse(f); s = bilder.get(m)
        if not k or not s: continue
        o = max((x for x in s if x != k), key=s.get)
        if s[k] < EIGEN and s[o] > .40: falsch.append((f, m, k))
        else: fest.add(m)
    R, weg = [], set()
    for f, m, k in sorted(falsch, key=lambda z: -max((s[z[2]] for b, s in bilder.items() if b not in fest), default=0)):
        K = sorted(((s[k], b) for b, s in bilder.items() if b not in fest | weg and b != m), reverse=True)
        if K and K[0][0] >= .35: R.append((f, m, K[0][1], K[0][0])); weg.add(K[0][1])
    return R


def galerie(gql, pid, feld):
    p = gql('query($i:ID!){product(id:$i){title status media(first:200){nodes{id ... on MediaImage{image{url}}}} variants(first:250){nodes{selectedOptions{name value} media(first:1){nodes{id}}}}}}', {'i': G + 'Product/' + pid})['product']
    F = collections.OrderedDict()
    for v in p['variants']['nodes']:
        w = next((o['value'] for o in v['selectedOptions'] if o['name'] == feld), None)
        if w and v['media']['nodes']: F.setdefault(w, v['media']['nodes'][0]['id'])
    return p, F, {m['id']: m['image']['url'] for m in p['media']['nodes'] if m.get('image')}


def main():
    from kaufwille_zeile import gql
    A = sys.argv[1:]
    if '--nur-export' in A:
        from titelbild_ausfuehrung import export
        export(gql, A[A.index('--nur-export') + 1], ABFRAGE); return 0
    if '--neu' in A:
        from titelbild_ausfuehrung import export
        seit = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 86400 * int(A[A.index('--neu') + 1]))); q, b = '/tmp/farbname_bild_neu.jsonl', '/tmp/farbname_bild_neu.tsv'
        export(gql, q, ABFRAGE.replace('status:active', f"status:active created_at:>='{seit}'")); sys.argv = [sys.argv[0], '--export', q, '--bericht', b]; main()
        da = {tuple(z.split('\t')[:4]) for z in open(VERDACHT, encoding='utf-8')} if os.path.exists(VERDACHT) else set(); n = 0
        with open(VERDACHT, 'a', encoding='utf-8') as f:
            for z in open(b, encoding='utf-8'):
                t = z.rstrip('\n').split('\t')
                if tuple(t[:4]) not in da: n += 1; f.write('\t'.join(t[:6] + [time.strftime('%Y-%m-%d')]) + '\n')
        print('FARBNAME-BILD:', f'⚠️ {n} neue Verdachtsfälle, ansehen: {VERDACHT}' if n else 'keine neuen Verdachtsfälle'); return 0
    if '--tauschen' in A:
        k = A.index('--tauschen'); nur = {x for x in A[k + 2:] if x.isdigit()}; scharf = os.environ.get('SCHARF') == '1'; n = collections.Counter()
        for z in open(A[k + 1], encoding='utf-8'):
            t = z.rstrip('\n').split('\t')
            if t[1] != 'vertauscht' or (nur and t[0] not in nur): continue
            u = tauschen(gql, t[0], t[2], t[3], t[4], scharf); n[u.split()[0]] += 1; print(' ', t[0], t[5][:50], t[3], '↔', t[4], u, flush=True)
            if scharf: open(LEDGER, 'a', encoding='utf-8').write('\t'.join([t[0], t[2], t[3], t[4], u, time.strftime('%Y-%m-%d')]) + '\n')
        print('FARBNAME-BILD:', dict(n)); return 0
    if '--vorschlag' in A:
        Z = {t[0]: t[2] for t in (z.rstrip('\n').split('\t') for z in open(A[A.index('--vorschlag') + 1], encoding='utf-8'))}; nur = {x for x in A if x.isdigit()}; n = collections.Counter()
        def eins(i):
            p, F, B = galerie(gql, i, Z[i]); M = {b: anteile(im) for b, im in ((b, bild(u)) for b, u in B.items()) if im}
            return i, p, F, B, vorschlaege(F, M)
        with open(A[A.index('--nach') + 1], 'w', encoding='utf-8') as aus, cf.ThreadPoolExecutor(int(os.environ.get('WORKER', '8'))) as ex:
            for i, p, F, B, R in ex.map(eins, [i for i in Z if not nur or i in nur]):
                n['mit Vorschlag' if R else 'ohne'] += 1
                if R and p['status'] == 'ACTIVE': aus.write(json.dumps({'id': i, 'titel': p['title'], 'feld': Z[i], 'tausch': [{'farbe': f, 'alt': a.split('/')[-1], 'neu': b.split('/')[-1], 'anteil': s, 'url_alt': B[a].split('?')[0] if a in B else '', 'url_neu': B[b].split('?')[0]} for f, a, b, s in R]}, ensure_ascii=False) + '\n')
        print('FARBNAME-BILD Vorschläge:', dict(n)); return 0
    nur = {z.split('\t')[0].strip() for z in open(A[A.index('--ids') + 1], encoding='utf-8')} if '--ids' in A else None
    with open(A[A.index('--export') + 1], encoding='utf-8') as f: K = lesen(f, nur)
    aus = A[A.index('--bericht') + 1] if '--bericht' in A else '/tmp/farbname_bild.tsv'; da = {t[0] for t in (z.split('\t') for z in open(LEDGER, encoding='utf-8'))} if os.path.exists(LEDGER) else set(); n = collections.Counter(); L = threading.Lock()
    def eins(i):
        t, o, nr, F = K[i]; P = {}
        for name, (_, u) in F.items():
            im = bild(u)
            if im is None: n['ladefehler'] += 1; continue
            P[name] = (klasse(name), anteile(im))
        for art, a, b in urteil(P):
            with L: n[art] += 1; open(aus, 'a', encoding='utf-8').write('\t'.join([i, art, o, a, b, t, F[a][1].split('?')[0], F[b][1].split('?')[0] if b in F else '']) + '\n')
        n['geprüft'] += 1
    open(aus, 'w').close()
    with cf.ThreadPoolExecutor(int(os.environ.get('WORKER', '16'))) as ex: list(ex.map(eins, [i for i in K if i not in da]))
    print('FARBNAME-BILD:', len(K), 'Artikel mit Farbwahl ·', ' · '.join(f'{v} {k}' for k, v in n.most_common()), '· Bericht', aus); return 0


def selbsttest():
    from PIL import Image, ImageDraw
    F = []; ok = lambda n, x: None if x else F.append(n)
    ok('Farbklassen', [klasse(x) for x in ('Schwarz', 'Dunkelrot', 'Himmelblau', 'Olivgrün', 'Rosa', 'Kaffeebraun', 'Weiss')] == ['schwarz', 'rot', 'blau', 'gruen', 'pink', 'braun', 'weiss'])
    ok('nichts Eindeutiges', all(klasse(x) is None for x in ('Schwarz-Rot', 'Weiss mit Gold', 'Blau 2', 'Schwarz und Weiss', 'Leopard', 'Roségold', 'Modell 1', 'Brotfarben', 'Blaugrün')))
    def ding(f, g='white'): im = Image.new('RGB', (140, 140), g); ImageDraw.Draw(im).ellipse((30, 30, 110, 110), fill=f); return anteile(im)
    for f, k in (((20, 20, 22), 'schwarz'), ((150, 20, 35), 'rot'), ((40, 70, 170), 'blau'), ((60, 120, 60), 'gruen'), ((240, 170, 190), 'pink'), ((110, 70, 45), 'braun'), ((240, 205, 40), 'gelb'), ((130, 80, 170), 'lila')): ok(f'Messung {k}', max(ding(f), key=ding(f).get) == k)
    ok('weisse Ware auf Weiss', ding((252, 252, 252))['weiss'] > .9)
    s, r, b = ding((20, 20, 22)), ding((150, 20, 35)), ding((40, 70, 170))
    ok('vertauscht erkannt', urteil({'Schwarz': ('schwarz', r), 'Rot': ('rot', s), 'Blau': ('blau', b)}) == [('vertauscht', 'Schwarz', 'Rot')])
    ok('richtig = still', urteil({'Schwarz': ('schwarz', s), 'Rot': ('rot', r)}) == [])
    ok('einseitig = nur Meldung', urteil({'Schwarz': ('schwarz', s), 'Rot': ('rot', b)}) == [('widerspruch', 'Rot', 'blau')])
    ok('Dunkelblau als Schwarz gemessen ist kein Widerspruch', urteil({'Dunkelblau': ('blau', s), 'Rot': ('rot', r)}) == [])
    p = lambda i, *o: json.dumps({'id': f'{G}Product/{i}', 'title': 'T', 'options': [{'name': x} for x in o]}); v = lambda i, e, t: json.dumps({'id': f'{G}ProductVariant/{i}', 'title': t, '__parentId': f'{G}Product/{e}'}); m = lambda b, e: json.dumps({'id': b, 'image': {'url': 'u' + b}, '__parentId': f'{G}ProductVariant/{e}'})
    X = [p(1, 'Farbe', 'Grösse'), v(1, 1, 'Schwarz / S'), m('a', 1), v(2, 1, 'Schwarz / M'), m('a', 2), v(3, 1, 'Rot / S'), m('b', 3), p(2, 'Farbe'), v(4, 2, 'Schwarz'), m('c', 4), v(5, 2, 'Weiss'), m('c', 5), p(3, 'Grösse'), v(6, 3, 'S'), m('d', 6)]
    ok('Export: nur Farben mit verschiedenen Bildern', {k: list(x[3]) for k, x in lesen(X).items()} == {'1': ['Schwarz', 'Rot']})
    class Laden:
        def __init__(s): s.b = {'v1': 'a', 'v2': 'a', 'v3': 'b'}
        def __call__(s, q, x):
            if 'DetachMedia' in q: [s.b.update({z['variantId']: None}) for z in x['v']]; return {'productVariantDetachMedia': {'userErrors': []}}
            if 'AppendMedia' in q: [s.b.update({z['variantId']: z['mediaIds'][0]}) for z in x['v']]; return {'productVariantAppendMedia': {'userErrors': []}}
            f = {'v1': 'Schwarz', 'v2': 'Schwarz', 'v3': 'Rot'}; return {'product': {'variants': {'nodes': [{'id': k, 'selectedOptions': [{'name': 'Farbe', 'value': f[k]}], 'media': {'nodes': [{'id': b}] if b else []}} for k, b in s.b.items()]}}}
    l = Laden(); ok('Tausch über alle Grössen', tauschen(l, '1', 'Farbe', 'Schwarz', 'Rot', True) == 'getauscht' and l.b == {'v1': 'b', 'v2': 'b', 'v3': 'a'})
    l = Laden(); ok('Probelauf ändert nichts', tauschen(l, '1', 'Farbe', 'Schwarz', 'Rot', False).startswith('würde 3') and l.b['v1'] == 'a')
    y, g = ding((240, 205, 40)), ding((60, 120, 60)); pk = ding((240, 130, 175)); li = ding((130, 80, 170))
    ok('Kette über vier Farben', {(f, b) for f, _, b, _ in vorschlaege({'Gelb': 'p', 'Grün': 'l', 'Rosa': 'y', 'Lila': 'g', 'Schwarz': 's'}, {'p': pk, 'l': li, 'y': y, 'g': g, 's': s})} == {('Gelb', 'y'), ('Grün', 'g'), ('Rosa', 'p'), ('Lila', 'l')})
    ok('unverknüpftes Bild der Galerie', vorschlaege({'Rot': 'b', 'Schwarz': 's'}, {'b': b, 's': s, 'frei': r})[0][:3] == ('Rot', 'b', 'frei'))
    ok('Bild einer stimmigen Farbe bleibt dort', vorschlaege({'Rot': 'b', 'Weinrot': 'r'}, {'b': b, 'r': r}) == [])
    print('FARBNAME-BILD Selbsttest:', 'OK (22)' if not F else 'FEHLER ' + ' | '.join(F)); return 1 if F else 0


if __name__ == '__main__': sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
