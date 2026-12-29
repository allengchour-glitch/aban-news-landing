#!/usr/bin/env python3
"""geliefert.py — Artikel ohne Auswahl: Welche Ausführung schickt CJ wirklich, und zeigt sie unser Hauptbild? (29.12.2026)

ANLASS: Beim Bildvergleich meldete ChatGPT 117 Artikel, deren Bilder mehrere Farben zeigen, ohne dass man wählen kann. Bei 67 von 81
gemessenen führt CJ nur EINE Ausführung («Gold»). Ihr Bild stand oft an Stelle 3 bis 6, vorne lag eine Farbe, die niemand liefert.
Ohne Auswahl bestellt der Bestell-Automat die einzige CJ-Ausführung; also muss das Hauptbild sie zeigen und der Text sie nennen.

  --messen LISTE [N]   LISTE = Datei oder «pakete» (alle Artikel ohne Auswahl in den offenen ChatGPT-Paketen). Zeilen «<Produkt-ID>[\\t…]»: je Artikel (aktiv, 1 Shop-Variante, SKU «CJ-<pid>») eine CJ-Abfrage (10 Punkte), höchstens N
                       (Std. 700). Genau eine CJ-Ausführung → Zeile in dropship/_geliefert.tsv: ID, CJ-Name, Dateistamm des CJ-Bildes,
                       Stelle unter unseren Bildern (0 = fehlt), Datum. Mehrere → Meldeliste auswahl-gemeldet.txt (Nachrüsten). Idempotent.
  --pakete [AB]        schreibt «geliefert» in die offenen ChatGPT-Pakete (ein_N ohne angenommenes aus_N, ab Nummer AB)
  --bogen ZIEL [LISTE] Kontaktbogen links Hauptbild, rechts CJ-Bild, für alle mit Stelle ≠ 1 (nur ansehen, schreibt nichts)
  --selbsttest
Keine Preise in der Datei (öffentliches Repo).
"""
import json, os, re, sys, time
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W + '/automation')
AUS = W + '/dropship/_geliefert.tsv'; PAKETE = W + '/dropship/codex-auftrag-2812'
KEIN_NAME = re.compile(r'^(?:\*.*|(?:as\s+)?(?:photo|picture|pictures?|shown?|default|random|mixed)\b.*|\d*\s*style\s*\d*|style\s*\w{0,2}|set|\d+\s*pcs?|one\s*size|free\s*size|[A-Z]{0,3}\d+[A-Z]?)$', re.I)


def stand(p=AUS):
    """ID → [Name, Stamm, Stelle, Datum]; die letzte Zeile gilt."""
    if not os.path.exists(p): return {}
    return {t[0]: t[1:] for t in (z.rstrip('\n').split('\t') for z in open(p, encoding='utf-8')) if len(t) == 5 and t[0].isdigit()}


def urteil(sku, anzahl, varianten, bilder, stamm):
    """→ ('eine', name, stamm, stelle) | ('mehrere',) | ('uebergehen', grund). bilder = Dateistämme unserer Bilder in Reihenfolge."""
    if anzahl != 1: return ('uebergehen', 'hat eine Auswahl')
    if not varianten: return ('uebergehen', 'CJ ohne Ausführung')
    if len(varianten) > 1: return ('mehrere',)
    s = stamm(varianten[0].get('variantImage') or '')
    return ('eine', ' '.join((varianten[0].get('variantKey') or '').split()), s, bilder.index(s) + 1 if s and s in bilder else 0)


def hinweis(name, stamm_, bilder):
    """Feld «geliefert» für ein Paket: Name nur, wenn er etwas sagt; Bild = Nummer im Paket oder 0."""
    return {'ausfuehrung': '' if KEIN_NAME.match(name) else name, 'bild': bilder.index(stamm_) + 1 if stamm_ in bilder else 0}


def offene(ab=0):
    """Offene Pakete: [(Datei, Zeilen)] zu ein_N.jsonl ohne angenommenes aus_N, ab Nummer AB, der Reihe nach."""
    from codex_lieferung import abgenommen
    fertig = abgenommen(); N = sorted(int(m[1]) for m in (re.fullmatch(r'ein_(\d+)\.jsonl', f) for f in os.listdir(PAKETE)) if m and int(m[1]) not in fertig and int(m[1]) >= ab)
    return [(f'ein_{k}.jsonl', [json.loads(z) for z in open(f'{PAKETE}/ein_{k}.jsonl', encoding='utf-8')]) for k in N]


def messen(liste, n):
    from auswahl_fehlt_messen import CACHE, _cache_speichern, stamm
    from cj_stecker_pruefen import cj, cj_url
    from kaufwille_zeile import gql
    from codex_lieferung import wahl_melden
    da = stand(); I = [a['id'] for _, L in offene() for a in L if all(len(v) < 2 for v in a['auswahl'].values())] if liste == 'pakete' else [z.split('\t')[0].strip().split('/')[-1] for z in open(liste, encoding='utf-8') if z.strip()]; I = [i for i in dict.fromkeys(I) if i.isdigit() and i not in da]
    P, zahl, mehr = [], {'eine': 0, 'mehrere': 0, 'uebergehen': 0}, []
    for k in range(0, len(I), 40):
        P += [p for p in gql('{nodes(ids:[%s]){... on Product{id title status variantsCount{count} variants(first:1){nodes{sku}} media(first:60){nodes{... on MediaImage{image{url}}}}}}}' % ','.join(f'"gid://shopify/Product/{i}"' for i in I[k:k + 40]))['nodes'] if p and p['status'] == 'ACTIVE' and p['variantsCount']['count'] == 1 and re.match(r'CJ-', p['variants']['nodes'][0]['sku'] or '', re.I)]
        if len(P) >= n: break
    print(f'{len(I)} neu in der Liste, {len(P[:n])} zu messen', flush=True)
    for j, p in enumerate(P[:n], 1):
        sku = p['variants']['nodes'][0]['sku']; c = CACHE.get(sku); d = c['d'] if c else None
        if not d:
            if not cj_url(sku): zahl['uebergehen'] += 1; continue
            d = cj(cj_url(sku))
            if d is None: print('CJ antwortet nicht, Rest im nächsten Lauf'); break
            if d.get('code') != 200 or not isinstance(d.get('data'), dict): zahl['uebergehen'] += 1; continue
            CACHE[sku] = {'t': time.time(), 'd': {'code': 200, 'data': {'variants': [{f: v.get(f) for f in ('vid', 'variantSku', 'variantKey', 'variantImage', 'variantSellPrice')} for v in d['data'].get('variants') or []]}}}
        u = urteil(sku, 1, d['data'].get('variants') or [], [stamm(m['image']['url']) for m in p['media']['nodes'] if m.get('image')], stamm); i = p['id'].split('/')[-1]; zahl[u[0]] += 1
        z = [u[1], u[2], str(u[3])] if u[0] == 'eine' else ['*' + u[0], '', '-']                  # «*…» = gemessen, aber keine einzelne Ausführung: nicht wieder fragen
        with open(AUS, 'a', encoding='utf-8') as f: f.write('\t'.join([i, *z, time.strftime('%Y-%m-%d', time.gmtime())]) + '\n')
        if u[0] == 'mehrere': mehr.append({'art': 'wahl-fehlt', 'id': i, 'titel': p['title']})
        if j % 25 == 0: print(f'{j}/{len(P[:n])} {zahl}', flush=True); _cache_speichern()
    _cache_speichern(); print(f"FERTIG {zahl}, {wahl_melden(mehr)} zum Nachrüsten vorgemerkt")


def pakete(ab):
    from auswahl_fehlt_messen import stamm
    from kaufwille_zeile import gql
    da, n = stand(), 0
    for f, L in offene(ab):
        k = 0
        fehlt = [a['id'] for a in L if a['id'] in da and da[a['id']][2] not in '0-' and da[a['id']][1] not in [stamm(b) for b in a['bilder']]]; M = {}
        for q in range(0, len(fehlt), 40):                                             # geliefertes Bild ist keines der vier im Paket: als weiteres Bild anhängen
            for p in gql('{nodes(ids:[%s]){... on Product{id media(first:60){nodes{id ... on MediaImage{image{url}}}}}}}' % ','.join(f'"gid://shopify/Product/{i}"' for i in fehlt[q:q + 40]))['nodes']:
                if p: M[p['id'].split('/')[-1]] = p['media']['nodes']
        for a in L:
            if a['id'] in da:
                x = next((m for m in M.get(a['id'], []) if m.get('image') and stamm(m['image']['url']) == da[a['id']][1]), None)
                if x and len(a['bilder']) == len(a['bild_ids']): a['bilder'].append(x['image']['url'].split('?')[0]); a['bild_ids'].append(x['id'].split('/')[-1])
                h = hinweis(da[a['id']][0], da[a['id']][1], [stamm(b) for b in a['bilder']])
                if h['ausfuehrung'] or h['bild']: a['geliefert'] = h; k += 1
        if k: open(f'{PAKETE}/{f}', 'w', encoding='utf-8').writelines(json.dumps(a, ensure_ascii=False) + '\n' for a in L); n += k
    print(f'«geliefert» in {n} offenen Artikeln eingetragen')


def bogen(ziel, liste=''):
    from auswahl_fehlt_messen import stamm
    from kaufwille_zeile import gql
    from codex_lieferung import bogen as malen
    da = stand(); I = [i for i, v in da.items() if v[2] != '1' and v[1]]
    if liste: L = {z.split('\t')[0].strip() for z in open(liste, encoding='utf-8')}; I = [i for i in I if i in L]
    P = []
    for k in range(0, len(I), 40): P += [p for p in gql('{nodes(ids:[%s]){... on Product{id title media(first:60){nodes{... on MediaImage{image{url}}}}}}}' % ','.join(f'"gid://shopify/Product/{i}"' for i in I[k:k + 40]))['nodes'] if p]
    Z, T = [], []
    for j, p in enumerate(P, 1):
        i = p['id'].split('/')[-1]; B = [m['image']['url'] for m in p['media']['nodes'] if m.get('image')]; v = next((b for b in B if stamm(b) == da[i][1]), '')
        if B: Z += [(B[0], f"{j} {p['title'][:34]}"), (v or B[0], f"{j} → {da[i][0]}" if v else f'{j} CJ-Bild fehlt: {da[i][0]}')]; T.append(f"{j}\t{i}\t{da[i][0]}\t{da[i][2]}\t{p['title']}")
    malen(Z, ziel, 12, 160); open(ziel + '.tsv', 'w', encoding='utf-8').write('\n'.join(T) + '\n'); print(len(T), 'Paare →', ziel)


def selbsttest():
    st = lambda u: (u or '').rsplit('/', 1)[-1].split('.')[0].lower(); V = lambda k, b='': {'variantKey': k, 'variantImage': b}
    P = [('eine, Stelle 3', urteil('CJ-1', 1, [V('Gold', 'x/c.jpg')], ['a', 'b', 'c'], st), ('eine', 'Gold', 'c', 3)), ('Bild fehlt', urteil('CJ-1', 1, [V('Gold', 'x/z.jpg')], ['a'], st), ('eine', 'Gold', 'z', 0)),
         ('CJ ohne Bild', urteil('CJ-1', 1, [V('Gold')], ['a'], st), ('eine', 'Gold', '', 0)), ('mehrere', urteil('CJ-1', 1, [V('Rot'), V('Blau')], ['a'], st), ('mehrere',)), ('hat Auswahl', urteil('CJ-1', 2, [V('Rot')], ['a'], st)[0], 'uebergehen'), ('leer', urteil('CJ-1', 1, [], ['a'], st)[0], 'uebergehen'),
         ('Hinweis', hinweis('Dark brown', 'c', ['a', 'b', 'c']), {'ausfuehrung': 'Dark brown', 'bild': 3}), ('Name sagt nichts', hinweis('Photo Color', 'a', ['a']), {'ausfuehrung': '', 'bild': 1}), ('Name sagt nichts 2', hinweis('1style', 'q', ['a']), {'ausfuehrung': '', 'bild': 0}), ('Name sagt etwas', hinweis('Set', 'a', ['a'])['ausfuehrung'], ''), ('mehrere kein Hinweis', hinweis('*mehrere', '', ['a']), {'ausfuehrung': '', 'bild': 0}), ('Style mit Farbe bleibt', hinweis('Black style', 'a', ['a'])['ausfuehrung'], 'Black style')]
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False) as f: f.write('5\tRot\ta\t2\t2026-12-29\nkaputt\n5\tRot\ta\t1\t2026-12-30\n')
    P.append(('letzte Zeile gilt', stand(f.name), {'5': ['Rot', 'a', '1', '2026-12-30']})); os.unlink(f.name); s = [p for p in P if p[1] != p[2]]
    for p in s: print('✗', p)
    print(f'Selbsttest: {len(P) - len(s)}/{len(P)}'); sys.exit(bool(s))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selbsttest']: selbsttest()
    elif a[:1] == ['--messen'] and len(a) > 1: messen(a[1], int(a[2]) if len(a) > 2 else 700)
    elif a[:1] == ['--pakete']: pakete(int(a[1]) if len(a) > 1 else 0)
    elif a[:1] == ['--bogen'] and len(a) > 1: bogen(a[1], a[2] if len(a) > 2 else '')
    else: print(__doc__)
