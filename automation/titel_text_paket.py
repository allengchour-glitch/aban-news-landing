#!/usr/bin/env python3
"""titel_text_paket.py — Pakete für den Ablauf .claude/workflows/titel-text-schreiben.js: aus den Befunden des Titel-Bild-Abgleichs werden knappe Artikelkarten und Bildbögen.

  python3 automation/titel_text_paket.py BEFUNDE.jsonl ORDNER PAKETE [JE=150] [ARTEN=falsch,merkmal,wort] [VORRANG=ids.json]
     BEFUNDE = ORDNER/befunde.jsonl aus titel_bild_boegen.py --auswerten (id, titel, art, ware, neu, grund, sicher)
     schreibt je Paket p: ein_p.jsonl (id, Nummer, alter und vorgeschlagener Titel, Auswahl, Text, Fakten) und b_p_n.jpg (36 Artikel je Bogen, 4 Bilder je Artikel, Nummer im ersten Bild)
  bild_ids = Medien-Nummern der vier gezeigten Bilder (für «hauptbild» 2–4, siehe titel_text_sammeln.py).
  Artikel, deren Titel sich seit der Prüfung geändert hat oder die nicht mehr aktiv sind, fallen heraus. VORRANG = Liste von IDs, die zuerst drankommen."""
import sys, os, re, io, json, time, html, urllib.request, concurrent.futures as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ENDEN = ('<div class="ls-produktdetails"', '<!-- ls-fakten-v1 -->', '<div class="ls-fakten"', '<div style="background:#f7faf7', "<h3>Versand &amp; Lieferung</h3>", "<h3>Versand & Lieferung</h3>", '<!-- ls-xsell')
Q = '''query($i:[ID!]!){nodes(ids:$i){... on Product{id title status productType tags descriptionHtml options{name optionValues{name hasVariants}} variantsCount{count}
 media(first:30){nodes{id ... on MediaImage{image{url}}}} variants(first:60){nodes{selectedOptions{name value} media(first:1){nodes{id}} inventoryItem{measurement{weight{value unit}}}}}}}}'''
KLAR = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t or ''))).strip()

def bilder(p):
    """Hauptbild, dann Bilder verschiedener Ausführungen, dann die übrigen — höchstens vier."""
    M = [m for m in p['media']['nodes'] if m.get('image')]; U = {m['id']: m['image']['url'] for m in M}; erst = [M[0]['id']] if M else []
    for v in p['variants']['nodes']:
        for m in v['media']['nodes']:
            if m['id'] in U and m['id'] not in erst: erst.append(m['id'])
    n = len(erst); weit = erst[:1] + (erst[1::max(1, (n - 1) // 3)][:3] if n > 1 else [])
    for m in M:
        if len(weit) >= 4: break
        if m['id'] not in weit: weit.append(m['id'])
    return [(i.split('/')[-1], U[i]) for i in weit[:4]]

def karte(p, b):
    d = p['descriptionHtml'] or ''; k = min([d.index(e) for e in ENDEN if e in d] or [len(d)])
    f = re.search(r'<div class="ls-(?:produktdetails|fakten)"[^>]*>.*?</div>', d, re.S)
    W = bilder(p); G = sorted({round((((v['inventoryItem'].get('measurement') or {}).get('weight') or {}).get('value') or 0)) for v in p['variants']['nodes']} - {0})
    return {'id': p['id'].split('/')[-1], 'titel': p['title'], 'vorschlag': b.get('neu', ''), 'befund': f"{b['art']}: {b.get('grund','')} (Bild 1 zeigt: {b.get('ware','')})", 'gruppe': p['productType'],
            'auswahl': {o['name']: [v['name'] for v in o['optionValues'] if v['hasVariants']][:14] + (['…'] if sum(v['hasVariants'] for v in o['optionValues']) > 14 else []) for o in p['options'] if o['name'] != 'Title'},
            'text': KLAR(d[:k])[:900], 'fakten': KLAR(f.group(0))[:500] if f else '', 'gramm': (f'{G[0]}–{G[-1]}' if len(G) > 1 else str(G[0])) if G else '',
            **({'tabelle': True} if re.search(r'<(?:table|img|iframe|video)\b', d[:k], re.I) else {}), 'bild_ids': [i for i, _ in W]}, [u for _, u in W]

def bogen(a):
    from PIL import Image, ImageDraw, ImageFont
    ziel, T, K = a; SP = 12; JE = 3
    try: schrift = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
    except Exception: schrift = ImageFont.load_default()
    B = Image.new('RGB', (K * SP + 2 * 8, (K + 6) * ((len(T) + JE - 1) // JE)), 'white'); d = ImageDraw.Draw(B)
    def hol(u):
        for v in range(4):
            try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u + ('&' if '?' in u else '?') + f'width={K*2}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read())).convert('RGB')
            except Exception: time.sleep(.6 * (v + 1))
    L = [(k, j, u) for k, (n, U) in enumerate(T) for j, u in enumerate(U)]
    with F.ThreadPoolExecutor(10) as ex:
        for (k, j, _), im in zip(L, ex.map(lambda x: hol(x[2]), L)):
            x, y = (k % JE) * (4 * K + 8) + j * K, (k // JE) * (K + 6)
            if im is None: continue
            im.thumbnail((K - 2, K - 2)); B.paste(im, (x + (K - im.width) // 2, y + (K - im.height) // 2))
    for k, (n, _) in enumerate(T):
        x, y = (k % JE) * (4 * K + 8), (k // JE) * (K + 6); s = str(n); d.rectangle((x, y, x + 12 * len(s) + 8, y + 22), fill='black'); d.text((x + 4, y + 1), s, fill='yellow', font=schrift)
        d.rectangle((x, y, x + 4 * K - 2, y + K - 1), outline='#999')
    B.save(ziel, quality=86)

def main():
    A = [a for a in sys.argv[1:] if '=' not in a]; E = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    if len(A) < 3: print(__doc__); sys.exit(2)
    from kaufwille_zeile import gql
    O, n, je = A[1], int(A[2]), int(E.get('JE', 150)); arten = set(E.get('ARTEN', 'falsch,merkmal,wort').split(',')); os.makedirs(O, exist_ok=True)
    B = {b['id']: b for b in map(json.loads, open(A[0], encoding='utf-8')) if b['art'] in arten and b.get('neu')}
    vor = {str(i): k for k, i in enumerate(json.load(open(E['VORRANG'])))} if E.get('VORRANG') else {}
    I = sorted(B, key=lambda i: (vor.get(i, 10**9), {'falsch': 0, 'merkmal': 1, 'wort': 2}[B[i]['art']]))[:int(n * je * 1.05) + 5]
    def lies(b): return gql(Q, {'i': ['gid://shopify/Product/' + i for i in b]})['nodes']
    K = []
    with F.ThreadPoolExecutor(3) as ex:
        for r in ex.map(lies, [I[k:k + 12] for k in range(0, len(I), 12)]):
            for p in r:
                if not p or p['status'] != 'ACTIVE' or any(t.endswith('-nicht-live') for t in p['tags']): continue
                b = B[p['id'].split('/')[-1]]
                if p['title'] != b['titel']: continue
                K.append(karte(p, b))
    K = K[:n * je]; K.sort(key=lambda a: (a[0]['gruppe'], a[0]['vorschlag'])); auftraege = []
    for q in range(n):
        T = K[q * je:(q + 1) * je]
        if not T: continue
        with open(f'{O}/ein_{q+1}.jsonl', 'w', encoding='utf-8') as f:
            for k, (z, _) in enumerate(T): f.write(json.dumps({'nr': k + 1, **z}, ensure_ascii=False) + '\n')
        for s in range(0, len(T), 36): auftraege.append((f'{O}/b_{q+1}_{s//36+1}.jpg', [(s + j + 1, u) for j, (_, u) in enumerate(T[s:s + 36])], 160))
        print('Paket', q + 1, len(T), 'Artikel', T[0][0]['gruppe'], '…', T[-1][0]['gruppe'], flush=True)
    with F.ProcessPoolExecutor(4) as ex: list(ex.map(bogen, auftraege))
    print('FERTIG', len(K), 'Artikel,', len(auftraege), 'Bögen')

if __name__ == '__main__': main()
