#!/usr/bin/env python3
"""variantenbild_nachladen.py — «Rosa» zeigte den gelben Schirm: fehlende Bilder einzelner Farben beim Lieferanten nachladen (31.12.2026).

ANLASS: Bei 1'467 aktiven Artikeln teilen sich mehrere Werte der Auswahl ein Bild, bei 255 davon verschiedene Farben («Rosa», «Gelb» und «Grün» zeigen alle den gelben Schirm; ein früherer Lauf hatte die
nächstähnliche Farbe eingesetzt). Der Lieferant hat für jede Farbe ein eigenes Bild, in unserer Galerie fehlt es. variantenbild_galerie.py verknüpft nur, was schon da ist; dieses Werkzeug holt den Rest.
Den Bildserver des Lieferanten erreicht dieser Container nicht, Shopify schon: Das Bild wird mit seiner Adresse angelegt und danach aus dem Shop geprüft.

ANGEFASST wird eine Ausführung nur, wenn sie (a) kein Bild hat, (b) das Bild einer ANDEREN Ausführung zeigt (Dateiname beim Lieferanten) oder (c) nachweislich eine andere Farbe zeigt oder ihr Bild mit einem anderen Wert
teilt, obwohl der Lieferant für beide verschiedene Bilder führt und die gemessene Farbe ihren Namen nicht bestätigt. Von Hand gewählte Bilder (handentscheide «variante_bild») bleiben.
ABGELEHNT wird ein neues Bild, wenn wir es schon einmal entfernt haben (Dateiname in einem Entfern-Ledger), wenn es Werbetext oder eine fremde Marke trägt oder wenn die Farbe nicht zum Namen passt; es wird dann wieder gelöscht.
Liegt dieselbe Aufnahme schon in der Galerie, wird sie verknüpft statt ein zweites Mal geladen; steht sie dort für einen anderen Wert (der Lieferant druckt nur «White» darauf), bleibt die Ausführung ohne eigenes Bild.
Bleibt eine Farbe ohne eigenes Bild und zeigt sie das einer anderen, wird es abgehängt: lieber kein Bild als ein falsches. Zeigt schon der LIEFERANT unter dem Namen eine andere Farbe, ist oft unsere Übersetzung falsch
(«Sweetened Bean Paste» = Salbeigrün, nicht Altrosa): Das meldet farbname_bild_wache.py, hier bleibt es unverändert.

  python3 automation/variantenbild_nachladen.py --selbsttest
  python3 automation/variantenbild_nachladen.py --export DATEI [--cap N] [ID ..]          Probelauf (DATEI aus farbname_bild_wache.py --nur-export)          SCHARF=1 … schreibt
Ledger dropship/_variantenbild_nachladen.tsv: ID, neu geladen, umgehängt, abgelehnt, abgehängt, Urteil, Gründe, neue Medien (Nummern), Datum. «fehler» wird wiederholt."""
import collections, concurrent.futures as cf, glob, json, os, re, sys, threading, time, urllib.request
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W + '/automation')
import farbname_bild_wache as fb, gleichfoto_wache as gw, variantenbild_galerie as vg
LEDGER = W + '/dropship/_variantenbild_nachladen.tsv'; G = 'gid://shopify/'; WORTE = 14; HOECHSTENS = 40
MARKE = re.compile(r'(?i)\b(chanel|dior|gucci|prada|balenciaga|celine|c[eé]line|louis ?vuitton|herm[eè]s|versace|fendi|burberry|givenchy|rolex|cartier|omega|nike|adidas|puma|reebok|new ?balance|converse|supreme|disney|marvel|pok[eé]mon|hello ?kitty|tik ?tok|playboy|lego|barbie|starbucks|coca[- ]?cola|tiffany|swarovski|pandora|michael ?kors|tommy|lacoste|ralph ?lauren|calvin ?klein|mercedes|bmw|audi|porsche|ferrari|tesla)\b')

NAH = [set(x.split()) for x in ('schwarz blau', 'schwarz braun', 'schwarz rot', 'schwarz lila', 'schwarz gruen', 'schwarz grau', 'weiss grau', 'rot pink', 'rot orange', 'rot braun', 'gelb orange', 'gelb braun', 'gelb weiss', 'pink weiss',
                                'pink braun', 'lila blau', 'lila pink', 'lila grau', 'gruen blau', 'gruen braun', 'gruen grau', 'blau grau', 'braun grau', 'braun orange', 'orange pink')]      # Farbtöne, die am Foto ineinander laufen


def entfernt(muster=None):
    """Dateistämme aller Bilder, die wir je entfernt haben (aus den Entfern-Ledgern)."""
    R = set()
    for p in glob.glob(W + '/dropship/**/*', recursive=True) if muster is None else muster:
        n = os.path.basename(p)
        if not os.path.isfile(p) or not (re.search(r'(?i)entfernt|_weg|abgehaengt|fremdmarke|fremdbilder|lizenz', n) or p.endswith('handentscheide/sicherung.jsonl')): continue
        for u in re.findall(r'files/([^"\s?\\]+)', open(p, encoding='utf-8', errors='replace').read()): R.add(vg.stamm(u))
    return R - {''}


def von_hand():
    """Artikel, deren Farbbild ein Mensch gewählt hat."""
    R = set()
    for p in glob.glob(W + '/dropship/handentscheide/*.jsonl'):
        for z in open(p, encoding='utf-8', errors='replace'):
            if '"variante_bild"' in z:
                try: R.add(str(json.loads(z)['id']).split('/')[-1])
                except Exception: pass
    return R


def wert(optionen):
    """Auswahlwert ohne Grössen und Masse: das, woran die Kundin das Bild misst."""
    return ' / '.join(o['value'] for o in optionen if not vg.MASS.match(o['name']))


def farbe_ok(name, s):
    """True = Farbe bestätigt, False = nachweislich eine andere, None = nicht entscheidbar."""
    k = next((x for x in map(fb.klasse, name.split(' / ')) if x), None)
    if not k or not s: return None
    if s[k] >= fb.EIGEN: return True
    o = max(s, key=s.get); return False if s[k] < .03 and s[o] > .55 and {k, o} not in NAH else None


def plan(V, cj, medien, messen):
    """V = [{id, sku, wert, bild}], cj = CJ-Ausführungen, medien = [(ID, URL)], messen(ID) → Farbanteile.
    → (umhaengen {Variante: Medien-ID}, laden {Stamm: {'url', 'varianten': [..], 'wert'}}, falsch {Variante: Medien-ID}): falsch = zeigt heute nachweislich eine andere Farbe."""
    gal = {}; [gal.setdefault(vg.stamm(u), i) for i, u in medien if vg.stamm(u)]; stem = {i: vg.stamm(u) for i, u in medien}
    S = {(c.get('variantSku') or '').upper(): c.get('variantImage') for c in cj}; K = {' '.join((c.get('variantKey') or '').lower().split()): c.get('variantImage') for c in cj}; Z = {}
    for v in V:
        r = re.sub(r'(?i)^cj-', '', (v['sku'] or '').strip()); u = S.get(r.upper())
        if u is None:
            k = re.sub(r'(?i)^(?:[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}|[^-]+)-', '', r); u = K.get(' '.join(k.lower().split())) if k != r else None
        Z[v['id']] = u
    alle = {vg.stamm(u) for u in Z.values() if u} - {''}
    if len(alle) < 2: return {}, {}, {}
    G_ = collections.defaultdict(set); [G_[v['bild']].add((v['wert'], vg.stamm(Z[v['id']]))) for v in V if v['bild']]
    um, lade, falsch = {}, collections.OrderedDict(), {}
    for v in V:
        s = vg.stamm(Z[v['id']]); ist = v['bild']; si = stem.get(ist, '')
        geteilt = ist and len({w for w, _ in G_[ist]}) > 1 and len({x for _, x in G_[ist] if x}) > 1; farbe = farbe_ok(v['wert'], messen(ist)) if ist else None
        if farbe is False and geteilt and s != si: falsch[v['id']] = ist
        if not s or s == si: continue
        if not (ist is None or si in alle or farbe is False or geteilt and farbe is not True): continue
        if s in gal: um[v['id']] = gal[s]
        else: lade.setdefault(s, {'url': Z[v['id']], 'varianten': [], 'wert': v['wert']})['varianten'].append(v['id'])
    return um, lade, falsch


def anlegen(gql, pid, L, warte=time.sleep):
    """L = {Stamm: {'url','alt'}} → {Stamm: (Medien-ID, URL im Shop) | None}; Shopify holt die Bilder selbst, ein Fehlschlag wird einmal wiederholt."""
    R = {}
    for versuch in range(2):
        offen = [s for s in L if s not in R]
        if not offen: break
        ids = {}
        for k in range(0, len(offen), 10):
            T = offen[k:k + 10]; r = gql('mutation($p:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$p,media:$m){media{id} mediaUserErrors{message}}}', {'p': pid, 'm': [{'originalSource': L[s]['url'], 'mediaContentType': 'IMAGE', 'alt': L[s]['alt'][:500]} for s in T]})['productCreateMedia']
            if len(r['media'] or []) == len(T): ids.update(zip(T, [m['id'] for m in r['media']]))
        weg = []
        for _ in range(20):
            wart = [s for s in ids if s not in R and ids[s] not in weg]
            if not wart: break
            warte(3)
            for m in gql('query($i:[ID!]!){nodes(ids:$i){id ... on MediaImage{status image{url}}}}', {'i': [ids[s] for s in wart]})['nodes']:
                s = next((x for x in wart if m and ids[x] == m['id']), None)
                if s and m.get('status') == 'READY' and m.get('image'): R[s] = (m['id'], m['image']['url'])
                elif s and m.get('status') == 'FAILED': weg.append(m['id'])
        weg = [i for s, i in ids.items() if s not in R]
        if weg: gql('mutation($p:ID!,$m:[ID!]!){productDeleteMedia(productId:$p,mediaIds:$m){deletedMediaIds mediaUserErrors{message}}}', {'p': pid, 'm': weg})
    return {s: R.get(s) for s in L}


def gleiches(neu, bilder, holen=gw.holen):
    """Bildnummer in der Galerie, die dieselbe Aufnahme zeigt wie das neue Bild (höchstens ein anderer Schriftzug) | None."""
    k = holen(neu, 96); nah = [(i, u) for i, u in bilder if u != neu and gw.nah(k, holen(u, 96))] if k else []
    if not nah: return None
    g = holen(neu, 400); return next((i for i, u in nah if gw.nur_text(g, holen(u, 400))), None)


def eins(pid, gql, cj_holen, pruefen, messen, sperre, scharf, warte=time.sleep, gleich=None):
    """→ (geladen, umgehängt, abgelehnt, abgehängt, Urteil, Gründe, neue Medien)"""
    N = (0, 0, 0, 0); Q = 'query($i:ID!,$c:String){product(id:$i){id title status variants(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id sku selectedOptions{name value} media(first:1){nodes{id}}}} media(first:250){nodes{id ... on MediaImage{image{url}}}}}}'
    def lesen():
        V, c = [], None
        while True:
            p = gql(Q, {'i': G + 'Product/' + pid, 'c': c})['product']
            if not p: return None, []
            V += [{'id': v['id'], 'sku': v['sku'], 'wert': wert(v['selectedOptions']), 'bild': vg.bild_von(v)} for v in p['variants']['nodes']]
            if not p['variants']['pageInfo']['hasNextPage']: return p, V
            c = p['variants']['pageInfo']['endCursor']
    p, V = lesen()
    if not p or p['status'] != 'ACTIVE': return (*N, 'nicht-aktiv', '', [])
    M = [(m['id'], m['image']['url']) for m in p['media']['nodes'] if m.get('image')]; url = dict(M); sku = next((v['sku'] for v in V if (v['sku'] or '').upper().startswith('CJ')), None); C = cj_holen(sku) if sku else []
    if C is None: return (*N, 'fehler', 'CJ nicht erreicht', [])
    if not C: return (*N, 'cj-ohne-daten', '', [])
    um, lade, falsch = plan(V, C, M, lambda i: messen(url[i]) if i in url else None); gruende = collections.Counter(); neu = {}
    for s in list(lade):
        if s in sperre: gruende['schon einmal entfernt'] += 1; del lade[s]
    if len(lade) > HOECHSTENS: gruende['zu viele'] += len(lade) - HOECHSTENS; lade = collections.OrderedDict(list(lade.items())[:HOECHSTENS])
    if not scharf: return (len(lade), len(um), sum(gruende.values()), len([v for v in falsch if v not in um and not any(v in x['varianten'] for x in lade.values())]), 'probe', ', '.join(f'{v} {k}' for k, v in gruende.items()), [])
    weg = []
    for s, x in anlegen(gql, p['id'], {s: {'url': z['url'], 'alt': f"{p['title']} – {z['wert']}"} for s, z in lade.items()}, warte).items():
        if not x: gruende['nicht ladbar'] += 1; continue
        g = pruefen(x[1]) or ('Farbe passt nicht' if farbe_ok(lade[s]['wert'], messen(x[1])) is False else None)
        if g: gruende[g] += 1; weg.append(x[0]); continue
        z = gleich(x[1], M + [(i, url[i]) for i in neu.values()]) if gleich and not g else None
        if z:                                                                       # dieselbe Aufnahme liegt schon in der Galerie
            weg.append(x[0]); ist_ = {v['id']: v['bild'] for v in V}
            if {v['wert'] for v in V if um.get(v['id'], ist_[v['id']]) == z} - {lade[s]['wert']}: gruende['dasselbe Foto wie ein anderer Wert'] += 1
            else: gruende['schon in der Galerie'] += 1; um.update({v: z for v in lade[s]['varianten']})
            continue
        url[x[0]] = x[1]
        neu[s] = x[0]; um.update({v: x[0] for v in lade[s]['varianten']})
    if weg: gql('mutation($p:ID!,$m:[ID!]!){productDeleteMedia(productId:$p,mediaIds:$m){deletedMediaIds mediaUserErrors{message}}}', {'p': p['id'], 'm': weg})
    ist = {v['id']: v['bild'] for v in V}; ab = {v: m for v, m in falsch.items() if v not in um}; r = []; U = list(um.items()); D = [(v, ist[v]) for v, _ in U if ist[v]] + list(ab.items())
    for k in range(0, len(D), 100): r += gql('mutation($p:ID!,$v:[ProductVariantDetachMediaInput!]!){productVariantDetachMedia(productId:$p,variantMedia:$v){userErrors{message}}}', {'p': p['id'], 'v': [{'variantId': v, 'mediaIds': [m]} for v, m in D[k:k + 100]]})['productVariantDetachMedia']['userErrors']
    for k in range(0, len(U), 100): r += gql('mutation($p:ID!,$v:[ProductVariantAppendMediaInput!]!){productVariantAppendMedia(productId:$p,variantMedia:$v){userErrors{message}}}', {'p': p['id'], 'v': [{'variantId': v, 'mediaIds': [m]} for v, m in U[k:k + 100]]})['productVariantAppendMedia']['userErrors']
    if U or ab:
        nach = {v['id']: v['bild'] for v in lesen()[1]}
        if r or any(nach.get(v) != m for v, m in U) or any(nach.get(v) for v in ab): return (len(neu), 0, sum(gruende.values()), 0, 'fehler', str(r[:1])[:80], [m.split('/')[-1] for m in neu.values()])
    return (len(neu), len(U), sum(gruende.values()), len(ab), 'erledigt' if U or ab else 'nichts', ', '.join(f'{v} {k}' for k, v in gruende.items()), [m.split('/')[-1] for m in neu.values()])


def kandidaten(zeilen, dazu=()):
    """Artikel, bei denen verschiedene Werte ein Bild teilen (Artikel mit verschiedenen Farbklassen zuerst), dazu die mit bekannten Lücken."""
    P, V = {}, {}
    for l in zeilen:
        z = json.loads(l); i = z['id']
        if '/Product/' in i: P[i] = ([o['name'] for o in z.get('options') or []], collections.defaultdict(set))
        elif '/ProductVariant/' in i: V[i] = (z['__parentId'], z['title'])
        elif z.get('__parentId') in V:
            p, t = V[z['__parentId']]; O, B = P[p]; x = t.split(' / '); B[i].add(' / '.join(x[n] for n, o in enumerate(O) if n < len(x) and not vg.MASS.match(o)))
    A, B2 = [], []
    for i, (O, B) in P.items():
        g = [w for w in B.values() if len(w) > 1]
        if len(B) < 2 or not g: continue
        (A if any(len({k for x in w for k in map(fb.klasse, x.split(' / ')) if k}) > 1 for w in g) else B2).append(i.split('/')[-1])
    return A, [i for i in dazu if i not in set(A) | set(B2)], B2


def main():
    from kaufwille_zeile import gql
    from cj_stecker_pruefen import cj, cj_url
    from auswahl_fehlt_messen import CACHE, _cache_speichern
    import bildtext_pruefen as bt
    A = sys.argv[1:]; scharf = os.environ.get('SCHARF') == '1'; cap = int(A[A.index('--cap') + 1]) if '--cap' in A else 10 ** 9; ids = [x for x in A if re.fullmatch(r'\d{12,}', x)]; L = threading.Lock(); n = collections.Counter(); T = collections.Counter(); Mz = {}
    def zeilen(p): return [z.rstrip('\n').split('\t') for z in open(p, encoding='utf-8')] if os.path.exists(p) else []
    da = {t[0] for t in zeilen(LEDGER) if len(t) == 9 and t[5] != 'fehler'}; hand = von_hand()
    if ids: I = ids
    else:
        with open(A[A.index('--export') + 1], encoding='utf-8') as f: a, b, c = kandidaten(f, [t[0] for t in zeilen(vg.LEDGER) if len(t) == 8 and t[6] in ('teilweise', 'kein-treffer')])
        print(f'VARIANTENBILD-NACHLADEN: {len(a)} mit verschiedenen Farben auf einem Bild · {len(b)} mit Lücken · {len(c)} mit geteiltem Bild', flush=True); I = [i for i in a + b + c if i not in da and i not in hand][:cap]
    sperre = entfernt(); print(len(I), 'Artikel offen ·', len(sperre), 'Bilder stehen in Entfern-Listen', flush=True)
    def holen(sku):
        c = CACHE.get(sku)
        if c and any(v.get('variantImage') for v in (c['d'].get('data') or {}).get('variants') or []): return c['d']['data']['variants']
        u = cj_url(sku); d = cj(u) if u else {}
        if not d: return None if u else []
        with L: CACHE[sku] = {'t': time.time(), 'd': d}
        return (d.get('data') or {}).get('variants') or []
    def messen(u):
        if u not in Mz: im = fb.bild(u.split('?')[0]); Mz[u] = fb.anteile(im) if im else None
        return Mz[u]
    def pruefen(u):
        try: w = [x if isinstance(x, str) else x[0] for x in bt.woerter(urllib.request.urlopen(urllib.request.Request(u + ('&' if '?' in u else '?') + 'width=900', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())]
        except Exception: return 'nicht lesbar'
        return 'fremde Marke' if MARKE.search(' '.join(w)) else 'Werbetext' if len(w) >= WORTE else None
    def tun(i):
        try: r = eins(i, gql, holen, pruefen, messen, sperre, scharf, gleich=gleiches)
        except Exception as e: r = (0, 0, 0, 0, 'fehler', str(e)[:80], [])
        with L:
            n[r[4]] += 1; T.update({'geladen': r[0], 'umgehängt': r[1], 'abgelehnt': r[2], 'abgehängt': r[3]})
            if scharf: open(LEDGER, 'a', encoding='utf-8').write('\t'.join([i, *map(str, r[:4]), r[4], r[5].replace('\t', ' '), ','.join(r[6]), time.strftime('%Y-%m-%d')]) + '\n')
            if ids or sum(n.values()) % 25 == 0: print(' ', sum(n.values()), 'von', len(I), i if ids else '', r[:6] if ids else dict(n), dict(T), flush=True)
            if sum(n.values()) % 50 == 0: _cache_speichern()
    with cf.ThreadPoolExecutor(int(os.environ.get('WORKER', '4'))) as ex: list(ex.map(tun, I))
    _cache_speichern(); print('VARIANTENBILD-NACHLADEN:', dict(n), dict(T), '' if scharf else '(Probelauf)'); return 0


def selbsttest():
    F = []; zahl = [0]
    def ok(n, x): zahl[0] += 1; F.append(n) if not x else None
    U = lambda c: f'{c * 8}-{c * 4}-{c * 4}-{c * 4}-{c * 12}'; f = lambda k: {**{x: 0.0 for x, _ in fb.NAME}, k: .9}
    gelb, gruen, rosa, rot = (f(x) for x in ('gelb', 'gruen', 'pink', 'rot'))
    cj = [{'variantSku': s, 'variantKey': k, 'variantImage': f'https://cf/{U(c)}.jpg'} for s, k, c in (('CJ1', 'Yellow', 'a'), ('CJ2', 'Pink', 'b'), ('CJ3', 'Green', 'c'), ('CJ4', 'Red', 'd'))]
    v = lambda i, s, w, b: {'id': i, 'sku': s, 'wert': w, 'bild': b}; farb = {'m1': gelb, 'm4': rot, 'm3': gruen}
    # gelber Schirm für drei Farben, eigene Dateinamen: Gelb bleibt, Rosa und Grün werden geladen
    V = [v('v1', 'CJ-CJ1', 'Gelb', 'm1'), v('v2', 'CJ-CJ2', 'Rosa', 'm1'), v('v3', 'CJ-CJ3', 'Grün', 'm1'), v('v4', 'CJ-CJ4', 'Rot', 'm4')]; M = [('m1', 'https://cdn/files/eigenesbild1.jpg'), ('m4', 'https://cdn/files/eigenesbild4.jpg')]
    um, la, fa = plan(V, cj, M, farb.get); ok('Rosa und Grün laden, Gelb und Rot bleiben', not um and [z['varianten'] for z in la.values()] == [['v2'], ['v3']] and set(fa) == {'v2', 'v3'})
    um, la, fa = plan(V, cj, M + [('m3', f'https://cdn/files/{U("c")}_trans.jpg?v=1')], farb.get); ok('liegt es in der Galerie, wird umgehängt', um == {'v3': 'm3'} and list(la) == [U('b')])
    um, la, fa = plan([v('v1', 'CJ-CJ1', 'Gelb', 'm9'), v('v2', 'CJ-CJ2', 'Rosa', 'm8')], cj, [('m9', f'https://cdn/files/{U("b")}.jpg'), ('m8', 'https://cdn/files/vonhandgesetzt.jpg')], lambda i: None); ok('Bild einer anderen Ausführung: laden; eigenes einzelnes Bild bleibt', [z['varianten'] for z in la.values()] == [['v1']] and not um)
    ok('CJ mit nur einem Bild: nichts', plan(V, [{**c, 'variantImage': cj[0]['variantImage']} for c in cj], M, farb.get) == ({}, {}, {}))
    um, la, fa = plan([v('v1', 'CJ-CJ1', 'Modell 1', None), v('v2', 'CJ-CJ2', 'Modell 2', 'm1')], cj, M, farb.get); ok('ohne Bild wird geladen', [z['varianten'] for z in la.values()] == [['v1']])
    um, la, fa = plan([v('v1', 'CJ-CJ1', 'Rosa', 'm9'), v('v2', 'CJ-CJ2', 'Gelb', 'm1')], [{**cj[0]}, {**cj[1]}], [('m9', f'https://cdn/files/{U("a")}.jpg'), ('m1', M[0][1])], lambda i: gelb); ok('Widerspruch beim Lieferanten selbst bleibt unverändert', not um and not la and not fa)
    um, la, fa = plan([v('v1', 'CJ-CJ1', 'Gelb', 'm1'), v('v2', 'CJ-CJ4', 'Rosa', 'm3')], cj, [('m1', M[0][1]), ('m3', 'https://cdn/files/eigenesbild3.jpg')], farb.get); ok('einzelnes Bild in falscher Farbe: laden, aber nicht abhängen', [z['varianten'] for z in la.values()] == [['v2']] and not fa)
    ok('Farburteil', farbe_ok('Rosa', gelb) is False and farbe_ok('Gelb', gelb) is True and farbe_ok('Modell 1', gelb) is None and farbe_ok('Weinrot', f('schwarz')) is None and farbe_ok('Gelb / Leder', gelb) is True)
    ok('Wert ohne Grösse', wert([{'name': 'Farbe', 'value': 'Rosa'}, {'name': 'Grösse', 'value': 'S'}]) == 'Rosa')
    class Laden:
        def __init__(s, kaputt=()): s.b = {'v1': 'm1', 'v2': 'm1', 'v3': 'm1', 'v4': 'm4'}; s.m = dict(M); s.k = 0; s.kaputt = set(kaputt); s.weg = []
        def __call__(s, q, x):
            if 'productCreateMedia' in q:
                R = []
                for z in x['m']: s.k += 1; s.m[f'n{s.k}'] = z['originalSource']; R.append({'id': f'n{s.k}'})
                return {'productCreateMedia': {'media': R, 'mediaUserErrors': []}}
            if 'nodes(ids' in q: return {'nodes': [{'id': i, 'status': 'FAILED' if i in s.kaputt else 'READY', 'image': {'url': s.m[i]}} for i in x['i']]}
            if 'productDeleteMedia' in q: s.weg += x['m']; [s.m.pop(i, 0) for i in x['m']]; return {'productDeleteMedia': {'deletedMediaIds': x['m'], 'mediaUserErrors': []}}
            if 'DetachMedia' in q: [s.b.update({z['variantId']: None}) for z in x['v']]; return {'productVariantDetachMedia': {'userErrors': []}}
            if 'AppendMedia' in q: [s.b.update({z['variantId']: z['mediaIds'][0]}) for z in x['v']]; return {'productVariantAppendMedia': {'userErrors': []}}
            return {'product': {'id': 'p', 'title': 'Schirm', 'status': 'ACTIVE', 'variants': {'pageInfo': {'hasNextPage': False, 'endCursor': None}, 'nodes': [{'id': z['id'], 'sku': z['sku'], 'selectedOptions': [{'name': 'Farbe', 'value': z['wert']}], 'media': {'nodes': [{'id': s.b[z['id']]}] if s.b[z['id']] else []}} for z in V]}, 'media': {'nodes': [{'id': i, 'image': {'url': u}} for i, u in s.m.items()]}}}
    misst = lambda u: gelb if 'bild1' in u else rot if 'bild4' in u else rosa if U('b') in u else gruen
    lauf = lambda l, pr=lambda u: None, sp=set(), me=misst, sch=True: eins('1', l, lambda s: cj, pr, me, sp, sch, lambda s: None)
    l = Laden(); r = lauf(l); ok('laden, prüfen, verknüpfen, zurücklesen', r[:5] == (2, 2, 0, 0, 'erledigt') and l.b['v2'] == 'n1' and l.b['v3'] == 'n2' and l.b['v1'] == 'm1' and not l.weg)
    l = Laden(['n1']); r = lauf(l); ok('Fehlschlag wird wiederholt und aufgeräumt', r[0] == 2 and l.weg == ['n1'] and l.b['v2'] == 'n3')
    l = Laden(); r = lauf(l, lambda u: 'Werbetext' if U('b') in u else None); ok('Werbetext: neues Bild gelöscht, falsches abgehängt', r[:4] == (1, 1, 1, 1) and l.weg == ['n1'] and l.b['v2'] is None and l.b['v3'] == 'n2')
    l = Laden(); r = lauf(l, sp={U('b')}); ok('schon entferntes Bild kommt nicht zurück', r[:4] == (1, 1, 1, 1) and l.b['v2'] is None and 'schon einmal entfernt' in r[5])
    l = Laden(); r = lauf(l, me=lambda u: gelb if 'bild1' in u else rot if 'bild4' in u else gruen); ok('falsche Farbe beim Lieferanten wird abgelehnt', r[2] == 1 and l.b['v2'] is None and l.b['v3'] == 'n2')
    l = Laden(); r = lauf(l, sch=False); ok('Probelauf ändert nichts', r[4] == 'probe' and r[:2] == (2, 0) and l.b['v2'] == 'm1' and l.k == 0)
    dop = lambda l, z: eins('1', l, lambda s: cj, lambda u: None, misst, set(), True, lambda s: None, lambda u, b: z if U('b') in u and z in dict(b) else None)
    l = Laden(); r = dop(l, 'm1'); ok('dasselbe Foto steht schon für einen anderen Wert: kein Bild statt eines falschen', r[:4] == (1, 1, 1, 1) and l.b['v2'] is None and l.weg == ['n1'] and 'anderer Wert' in r[5])
    l = Laden(); l.m['m7'] = 'https://cdn/files/frei.jpg'; r = dop(l, 'm7'); ok('dasselbe Foto liegt frei in der Galerie: verknüpfen statt doppelt laden', l.b['v2'] == 'm7' and l.weg == ['n1'] and r[:2] == (1, 2) and 'schon in der Galerie' in r[5])
    ok('CJ nicht erreicht = Fehler', eins('1', Laden(), lambda s: None, None, misst, set(), True)[4] == 'fehler')
    p = lambda i, *o: json.dumps({'id': f'{G}Product/{i}', 'title': 'T', 'options': [{'name': x} for x in o]}); w = lambda i, e, t: json.dumps({'id': f'{G}ProductVariant/{i}', 'title': t, '__parentId': f'{G}Product/{e}'}); m = lambda b, e: json.dumps({'id': b, '__parentId': f'{G}ProductVariant/{e}'})
    X = [p(1, 'Farbe', 'Grösse'), w(1, 1, 'Rot / S'), m('a', 1), w(2, 1, 'Rot / M'), m('a', 2), w(3, 1, 'Blau / S'), m('b', 3), p(2, 'Farbe'), w(4, 2, 'Rot'), m('c', 4), w(5, 2, 'Blau'), m('c', 5), w(6, 2, 'Weiss'), m('d', 6), p(3, 'Modell'), w(7, 3, 'Modell 1'), m('e', 7), w(8, 3, 'Modell 2'), m('e', 8), w(9, 3, 'Modell 3'), m('f', 9)]
    ok('Kandidaten: Grössen teilen erlaubt, Farben nicht', kandidaten(X, ['3', '77']) == (['2'], ['77'], ['3']))
    ok('Marken', MARKE.search('CHANEL paris') and not MARKE.search('channel'))
    print('VARIANTENBILD-NACHLADEN Selbsttest:', f'OK ({zahl[0]})' if not F else 'FEHLER ' + ' | '.join(F)); return 1 if F else 0


if __name__ == '__main__': sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
