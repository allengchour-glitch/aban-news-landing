#!/usr/bin/env python3
"""variantenbild_galerie.py — Wer «Weiss» wählt, sieht Weiss: Ausführungen mit den Bildern verknüpfen, die schon in der Galerie liegen (31.12.2026).

GEMESSEN: 2'571 aktive Artikel mit Farb- oder Modellwahl haben an KEINER Ausführung ein Bild, weitere rund 860 zeigen bei jeder Wahl dasselbe («Muster 1–5» am Armband,
fünf Bilder in der Galerie, alle Ausführungen auf Bild 1). 2'439 davon trugen das Dauer-Urteil «bild-urls-tot» aus cj_variantenbild.mjs: Dort wurde das Bild beim Lieferanten
abgefragt, BEVOR in die eigene Galerie geschaut wurde, und den Bildserver erreicht dieser Container nicht. Stichprobe 8 Artikel: 165 von 166 Bildern lagen längst in der Galerie.

BELEG statt Schätzung: CJ nennt je Ausführung (variantSku = unsere SKU ohne «CJ-») ihr Bild; derselbe Dateiname steht an unserem Galeriebild. Nach dieser SKU wird bestellt.
Es wird nur verknüpft: kein neues Bild, nichts gelöscht, Reihenfolge unverändert. Fehlt das Bild in der Galerie, wird es NICHT nachgeladen: Vielleicht haben wir es wegen einer fremden Marke entfernt.
Beschriftete Bilder zählen mit: Bis 31.12. galt ab 10 Wörtern «nicht verknüpfen», damit blieb jeder fünfte Artikel ohne Bild je Farbe (Hosen, Lampen, Uhren mit Beschriftung am Rand). Google meldet sie selten
(Oktober: 31 Meldungen bei rund 5'000 beschrifteten Hauptbildern), darum kümmert sich google_variantenbild_overlay.py. Nur reine Textseiten (WORTE und mehr) bleiben draussen.
Ledger dropship/_variantenbild_galerie.tsv: ID, Klasse (ohne | eines | luecken = einzelnen Ausführungen fehlt das Bild), Ausführungen, verknüpft, verschiedene Bilder, ohne Treffer, Urteil, Datum.
  verknuepft = alle · teilweise = einige ohne Treffer oder nur Werbetext · gleich = CJ hat selbst nur ein Bild · kein-treffer · cj-ohne-daten. «fehler» gilt nicht als erledigt.

  python3 automation/variantenbild_galerie.py --selbsttest
  python3 automation/variantenbild_galerie.py [--export DATEI] [--cap N]           Probelauf      SCHARF=1 … schreibt (täglich im Aufseher, CAP über --cap)
  python3 automation/variantenbild_galerie.py --zaehlen --export DATEI              nur zählen      --nur-export DATEI   nur den Export holen (reicht auch für titelbild_ausfuehrung.py)
CJ-Verbrauch 10 Punkte je Artikel, vorher /tmp/auswahl_cj_cache.json. ROH=/pfad.jsonl sammelt Namen und Beschreibung ausserhalb des Repos."""
import collections, concurrent.futures as cf, json, os, re, sys, tempfile, threading, time
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W + '/automation')
LEDGER = W + '/dropship/_variantenbild_galerie.tsv'; G = 'gid://shopify/'; WORTE = 80
ABFRAGE = '{products(query:"status:active"){edges{node{id title options{name} featuredMedia{id} variants{edges{node{id title sku media(first:1){edges{node{id}}}}}}}}}}'
MASS = re.compile(r'(?i)^(title|grösse|größe|size|taille|ringgrösse|schuhgrösse|abmessung|menge|anzahl|länge|gewicht|inhalt|volumen|stärke|stecker|anschluss|spannung|speicher|körbchen|packung)')


def kandidaten(zeilen):
    """Export → {ID: Klasse}. «ohne» = keine Ausführung hat ein Bild, «eines» = alle zeigen dasselbe, «luecken» = einigen fehlt es; nur Artikel mit mindestens zwei Farben, Modellen oder Motiven (nicht bloss Grössen)."""
    P, V = {}, {}
    for l in zeilen:
        z = json.loads(l); i = z['id']
        if '/Product/' in i: P[i] = ([o['name'] for o in z.get('options') or []], {}, {})
        elif '/ProductVariant/' in i:
            p = z['__parentId']; V[i] = p; P[p][1][i] = None; P[p][2][i] = (z['title'], z.get('sku') or '')
        elif z.get('__parentId') in V: P[V[z['__parentId']]][1][z['__parentId']] = i
    R = {}
    for i, (O, B, T) in P.items():
        F = [n for n, o in enumerate(O) if not MASS.match(o)]
        if not F or len(B) < 2: continue
        wahl = {tuple(t.split(' / ')[n] for n in F if n < len(t.split(' / '))) for t, _ in T.values()}
        if len(wahl) < 2 or not any(s.upper().startswith('CJ') for _, s in T.values() if s) and any(s for _, s in T.values()): continue
        b = set(B.values())
        if b == {None}: R[i.split('/')[-1]] = 'ohne'
        elif len(b) == 1: R[i.split('/')[-1]] = 'eines'
        elif None in b: R[i.split('/')[-1]] = 'luecken'
    return R


def stamm(url):
    """Dateistamm ohne Endung, ohne Shopifys Anhang «_<uuid>» und «_trans»; zu kurze Namen («1.jpg») belegen nichts."""
    n = (url or '').split('?')[0].rsplit('/', 1)[-1].rsplit('.', 1)[0].lower(); u = '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
    m = re.match(u, n); n = m[0] if m else re.sub(rf'_{u}$', '', n)
    return n if len(n) >= 8 else ''


def zuordnen(shop, cj, medien):
    """shop = [(Varianten-ID, SKU)], cj = CJ-Ausführungen, medien = [(Medien-ID, URL)] → {Varianten-ID: Medien-ID}. Nachschlagen über die SKU, bei alten SKUs («CJ-<erste SKU>-<Name>») über den CJ-Namen."""
    S = {(v.get('variantSku') or '').upper(): stamm(v.get('variantImage')) for v in cj}; K = {' '.join((v.get('variantKey') or '').lower().split()): stamm(v.get('variantImage')) for v in cj}
    M = {}
    for i, u in medien:
        s = stamm(u)
        if s: M.setdefault(s, i)
    R = {}
    for i, sku in shop:
        r = re.sub(r'(?i)^cj-', '', (sku or '').strip()); s = S.get(r.upper())
        if s is None:
            k = re.sub(r'(?i)^(?:[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}|[^-]+)-', '', r); s = K.get(' '.join(k.lower().split())) if k != r else None
        if s and s in M: R[i] = M[s]
    return R


def erledigt(p=LEDGER):
    return {t[0] for t in (z.rstrip('\n').split('\t') for z in open(p, encoding='utf-8')) if len(t) == 8 and t[6] not in ('fehler', 'nur-werbetext')} if os.path.exists(p) else set()


def lesen(gql, pid):
    """Live-Stand: (Artikel, Ausführungen, Medien)."""
    V, c = [], None
    while True:
        p = gql('query($i:ID!,$c:String){product(id:$i){id title status variants(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id sku media(first:1){nodes{id}}}} media(first:100){nodes{id ... on MediaImage{image{url}}}}}}', {'i': G + 'Product/' + pid, 'c': c})['product']
        if not p: return None, [], []
        V += p['variants']['nodes']
        if not p['variants']['pageInfo']['hasNextPage']: return p, V, [(m['id'], m['image']['url']) for m in p['media']['nodes'] if m.get('image')]
        c = p['variants']['pageInfo']['endCursor']


def bild_von(v): return v['media']['nodes'][0]['id'] if v['media']['nodes'] else None


def eins(pid, klasse, gql, cj_holen, worte, scharf):
    """→ (Ausführungen, verknüpft, verschiedene, ohne Treffer, Urteil)"""
    p, V, M = lesen(gql, pid)
    if not p or p['status'] != 'ACTIVE': return 0, 0, 0, 0, 'nicht-aktiv'
    b = {bild_von(v) for v in V}
    if not (None in b or (len(b) == 1 and klasse == 'eines')): return len(V), 0, 0, 0, 'inzwischen-anders'
    sku = next((v['sku'] for v in V if (v['sku'] or '').upper().startswith('CJ')), None); C = cj_holen(sku) if sku else []
    if C is None: return len(V), 0, 0, 0, 'fehler'
    if not C: return len(V), 0, 0, 0, 'cj-ohne-daten'
    Z = zuordnen([(v['id'], v['sku']) for v in V], C, M); ohne = len(V) - len(Z)
    if not Z: return len(V), 0, 0, ohne, 'kein-treffer'
    if None not in b and len(set(Z.values())) < 2: return len(V), 0, 1, ohne, 'gleich'
    url = dict(M); text = {m for m in set(Z.values()) if worte(url[m]) >= WORTE}; Z = {v: m for v, m in Z.items() if m not in text}; ohne = len(V) - len(Z)
    if not Z: return len(V), 0, 0, ohne, 'nur-werbetext'
    # Lücken werden nur gefüllt, vorhandene Bilder bleiben (sie können von Hand gesetzt sein)
    um = [(v['id'], bild_von(v), Z[v['id']]) for v in V if v['id'] in Z and (bild_von(v) is None or None not in b) and bild_von(v) != Z[v['id']]]; r = []
    if not um: return len(V), 0, 0, ohne, 'kein-treffer'
    if scharf:
        for k in range(0, len(um), 100):
            T = um[k:k + 100]; alt = [{'variantId': v, 'mediaIds': [a]} for v, a, _ in T if a]
            if alt: r += gql('mutation($p:ID!,$v:[ProductVariantDetachMediaInput!]!){productVariantDetachMedia(productId:$p,variantMedia:$v){userErrors{message}}}', {'p': p['id'], 'v': alt})['productVariantDetachMedia']['userErrors']
            r += gql('mutation($p:ID!,$v:[ProductVariantAppendMediaInput!]!){productVariantAppendMedia(productId:$p,variantMedia:$v){userErrors{message}}}', {'p': p['id'], 'v': [{'variantId': v, 'mediaIds': [n]} for v, _, n in T]})['productVariantAppendMedia']['userErrors']
        ist = {v['id']: bild_von(v) for v in lesen(gql, pid)[1]}
        if r or any(ist.get(v) != n for v, _, n in um):
            print('  Fehler', pid, r[:1], sum(ist.get(v) != n for v, _, n in um), 'nicht angekommen', flush=True); return len(V), 0, 0, ohne, 'fehler'
    return len(V), len(um), len(set(Z.values())), ohne, 'teilweise' if ohne else 'verknuepft'


def main():
    from kaufwille_zeile import gql
    from cj_stecker_pruefen import cj, cj_url
    from auswahl_fehlt_messen import CACHE, _cache_speichern
    from bildtext_pruefen import von_url
    from titelbild_ausfuehrung import export
    A = sys.argv[1:]; scharf = os.environ.get('SCHARF') == '1'; cap = int(A[A.index('--cap') + 1]) if '--cap' in A else 10 ** 9; tmp = None; roh = os.environ.get('ROH'); L = threading.Lock()
    if '--nur-export' in A: export(gql, A[A.index('--nur-export') + 1], ABFRAGE); return 0
    if '--export' in A: q = A[A.index('--export') + 1]
    else: tmp = q = tempfile.mktemp(suffix='.jsonl', prefix='variantenbild_'); export(gql, q, ABFRAGE)
    try:
        with open(q, encoding='utf-8') as f: K = kandidaten(f)
    finally:
        if tmp and os.path.exists(tmp): os.remove(tmp)
    print('VARIANTENBILD-GALERIE:', dict(collections.Counter(K.values())), flush=True)
    if '--zaehlen' in A: return 0
    da = erledigt(); I = sorted((i for i in K if i not in da), key=lambda i: (('ohne', 'eines', 'luecken').index(K[i]), -int(i)))[:cap]; n = collections.Counter(); T = {'v': 0}
    def holen(sku):
        c = CACHE.get(sku)
        if c and any(v.get('variantImage') for v in (c['d'].get('data') or {}).get('variants') or []) and not roh: return c['d']['data']['variants']
        u = cj_url(sku)
        if not u: return []
        d = cj(u)
        if not d: return None                                          # nicht erreicht ist kein «hat keine Bilder»
        D = d.get('data') or {}; F = [{k: v.get(k) for k in ('vid', 'variantSku', 'variantKey', 'variantImage', 'variantSellPrice')} for v in D.get('variants') or []]
        with L:
            if F: CACHE[sku] = {'t': time.time(), 'd': {'code': d.get('code'), 'data': {'variants': F}}}
            if roh and F: open(roh, 'a', encoding='utf-8').write(json.dumps({'sku': sku, 'en': D.get('productNameEn'), 'be': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', D.get('description') or ''))[:2500], 'v': [(v['variantSku'], v['variantKey']) for v in F]}, ensure_ascii=False) + '\n')
        return F
    W_ = {}
    def worte(u):
        if u not in W_: W_[u] = von_url(u + ('&' if '?' in u else '?') + 'width=900')
        return W_[u]
    ende = []
    def arbeit(i):
        if ende: return
        try: r = eins(i, K[i], gql, holen, worte, scharf)
        except SystemExit as e: ende.append(str(e)); return
        except Exception as e: r = (0, 0, 0, 0, 'fehler'); print('  Fehler', i, str(e)[:120], flush=True)
        with L:
            n[r[4]] += 1; T['v'] += r[1]
            if scharf: open(LEDGER, 'a', encoding='utf-8').write('\t'.join([i, K[i], *map(str, r), time.strftime('%Y-%m-%d')]) + '\n')
            if sum(n.values()) % 50 == 0: print(' ', sum(n.values()), 'von', len(I), dict(n), T['v'], 'Ausführungen', flush=True); _cache_speichern()
    with cf.ThreadPoolExecutor(int(os.environ.get('WORKER', '6'))) as ex: list(ex.map(arbeit, I))
    _cache_speichern()
    print(f"{'PAUSE ' + ende[0] if ende else 'FERTIG'} VARIANTENBILD-GALERIE: {sum(n.values())} von {len(I)} Artikeln, {T['v']} Ausführungen mit eigenem Bild · " + (' · '.join(f'{v} {k}' for k, v in n.most_common()) or 'nichts offen'))
    return 0


def selbsttest():
    F = []; ok = lambda name, x: None if x else F.append(name)
    p = lambda i, *o: json.dumps({'id': f'{G}Product/{i}', 'title': 'T', 'options': [{'name': x} for x in o]}); v = lambda i, e, t, s='CJ-CJAA1': json.dumps({'id': f'{G}ProductVariant/{i}', 'title': t, 'sku': s, '__parentId': f'{G}Product/{e}'}); m = lambda b, e: json.dumps({'id': b, '__parentId': f'{G}ProductVariant/{e}'})
    X = [p(1, 'Farbe', 'Grösse'), v(11, 1, 'Rot / S'), v(12, 1, 'Blau / S'), p(2, 'Muster'), v(21, 2, 'Muster 1'), m('b', 21), v(22, 2, 'Muster 2'), m('b', 22), p(3, 'Grösse'), v(31, 3, 'S'), v(32, 3, 'M'), p(4, 'Farbe'), v(41, 4, 'Rot'), m('b', 41), v(42, 4, 'Blau'), m('c', 42),
         p(5, 'Farbe', 'Grösse'), v(51, 5, 'Rot / S'), v(52, 5, 'Rot / M'), p(6, 'Farbe'), v(61, 6, 'Rot', 'BB-1'), v(62, 6, 'Blau', 'BB-2'), p(7, 'Farbe'), v(71, 7, 'Rot'), m('b', 71), v(72, 7, 'Blau'), p(8, 'Abmessung'), v(81, 8, '1 m'), v(82, 8, '2 m')]
    ok('Klassen: ohne, eines, luecken; nicht: nur Grösse oder Mass, eigene Bilder, eine Farbe, anderer Lieferant', kandidaten(X) == {'1': 'ohne', '2': 'eines', '7': 'luecken'})
    u1, u2 = '65691805-399c-4839-83a0-eba2e9e97611', 'f93d4cc0-e82d-4d6d-a8d4-4587340e571e'
    ok('Dateistamm', stamm(f'https://cdn/x/{u1}_{u2}.jpg?v=1') == u1 and stamm(f'https://cdn/2435993274459_{u2}.jpg') == '2435993274459' and stamm('https://cf/2435993274459.JPG') == '2435993274459' and stamm('https://x/1.jpg') == '' and stamm(f'https://x/{u1}_trans.jpeg') == u1)
    C = [{'variantSku': 'CJAA101AZ', 'variantKey': 'Red-S', 'variantImage': f'https://cf/{u1}.jpg'}, {'variantSku': 'CJAA102BY', 'variantKey': 'Army Green', 'variantImage': f'https://cf/{u2}.jpg'}, {'variantSku': 'CJAA103CX', 'variantKey': 'Black', 'variantImage': 'https://cf/fehlt1234.jpg'}]
    M = [('h', 'https://cdn/haupt9999.jpg'), ('r', f'https://cdn/{u1}.jpg'), ('g', f'https://cdn/{u2}.jpg?v=2'), ('kopie', f'https://cdn/{u1}_{u2}.jpg')]
    ok('SKU → Bild, Kopie nicht bevorzugt, ohne Galeriebild kein Treffer', zuordnen([('v1', 'CJ-CJAA101AZ'), ('v2', 'CJ-CJAA102BY'), ('v3', 'CJ-CJAA103CX')], C, M) == {'v1': 'r', 'v2': 'g'})
    ok('alte SKU über den Namen, auch mit UUID', zuordnen([('v1', 'CJ-CJAA101AZ-Army Green'), ('v2', f'CJ-{u1.upper()}-Red-S'), ('v3', 'CJ-CJAA101AZ-Violet')], C, M) == {'v1': 'g', 'v2': 'r'})
    class Laden:
        def __init__(s, bilder, kaputt=False): s.b, s.kaputt, s.ruf = dict(bilder), kaputt, []
        def __call__(s, q, x):
            if 'DetachMedia' in q: s.ruf.append('ab'); [s.b.update({z['variantId']: None}) for z in x['v']]; return {'productVariantDetachMedia': {'userErrors': []}}
            if 'AppendMedia' in q:
                s.ruf.append('an'); [s.b.update({z['variantId']: z['mediaIds'][0]}) for z in x['v'] if not s.kaputt]; return {'productVariantAppendMedia': {'userErrors': []}}
            sk = {'v1': 'CJ-CJAA101AZ', 'v2': 'CJ-CJAA102BY', 'v3': 'CJ-CJAA103CX'}
            return {'product': {'id': 'P', 'title': 'T', 'status': 'ACTIVE', 'variants': {'pageInfo': {'hasNextPage': False, 'endCursor': None}, 'nodes': [{'id': k, 'sku': sk[k], 'media': {'nodes': [{'id': b}] if b else []}} for k, b in s.b.items()]}, 'media': {'nodes': [{'id': i, 'image': {'url': u}} for i, u in M]}}}
    L = Laden({'v1': None, 'v2': None}); ok('ohne Bild → verknüpft', eins('1', 'ohne', L, lambda s: C, lambda u: 0, True) == (2, 2, 2, 0, 'verknuepft') and L.b == {'v1': 'r', 'v2': 'g'} and L.ruf == ['an'])
    L = Laden({'v1': None, 'v2': None, 'v3': None}); ok('eine ohne Treffer → teilweise', eins('1', 'ohne', L, lambda s: C, lambda u: 0, True) == (3, 2, 2, 1, 'teilweise') and L.b['v3'] is None)
    L = Laden({'v1': 'h', 'v2': 'h'}); ok('eines für alle → abhängen und neu', eins('1', 'eines', L, lambda s: C, lambda u: 0, True)[4] == 'verknuepft' and L.ruf == ['ab', 'an'] and L.b == {'v1': 'r', 'v2': 'g'})
    L = Laden({'v1': 'h', 'v2': None}); ok('Lücke füllen, vorhandenes Bild bleibt', eins('1', 'luecken', L, lambda s: C, lambda u: 0, True)[4] == 'verknuepft' and L.b == {'v1': 'h', 'v2': 'g'} and L.ruf == ['an'])
    L = Laden({'v1': 'h', 'v2': 'r'}); ok('inzwischen eigene Bilder → unberührt', eins('1', 'ohne', L, lambda s: C, lambda u: 0, True)[4] == 'inzwischen-anders' and not L.ruf)
    L = Laden({'v1': 'h', 'v2': 'h'}); ok('CJ hat nur ein Bild → gleich, unberührt', eins('1', 'eines', L, lambda s: [{**c, 'variantImage': C[0]['variantImage']} for c in C], lambda u: 0, True)[4] == 'gleich' and not L.ruf)
    L = Laden({'v1': None, 'v2': None}); ok('reine Textseite bleibt draussen', eins('1', 'ohne', L, lambda s: C, lambda u: 99 if u1 in u else 12, True) == (2, 1, 1, 1, 'teilweise') and L.b == {'v1': None, 'v2': 'g'})
    L = Laden({'v1': None, 'v2': None}); ok('CJ nicht erreicht = Fehler, kein Urteil', eins('1', 'ohne', L, lambda s: None, lambda u: 0, True)[4] == 'fehler' and not L.ruf)
    L = Laden({'v1': None, 'v2': None}, kaputt=True); ok('nicht angekommen = Fehler', eins('1', 'ohne', L, lambda s: C, lambda u: 0, True)[4] == 'fehler')
    L = Laden({'v1': None, 'v2': None}); ok('Probelauf schreibt nicht', eins('1', 'ohne', L, lambda s: C, lambda u: 0, False)[1] == 2 and not L.ruf)
    with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False) as f: f.write('1\tohne\t2\t2\t2\t0\tverknuepft\t2026-12-31\n2\tohne\t2\t0\t0\t0\tfehler\t2026-12-31\n3\tohne\t2\t0\t0\t2\tnur-werbetext\t2026-12-31\n')
    ok('Fehler und alte Werbetext-Urteile werden wiederholt', erledigt(f.name) == {'1'}); os.remove(f.name)
    print('VARIANTENBILD-GALERIE Selbsttest:', 'OK (15)' if not F else 'FEHLER ' + ' | '.join(F)); return 1 if F else 0


if __name__ == '__main__': sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
