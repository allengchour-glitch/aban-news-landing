#!/usr/bin/env python3
"""titel_bild_boegen.py — Kontaktbögen «Titel gegen Hauptbild» für den Ablauf .claude/workflows/titel-bild-abgleich.js

  python3 automation/titel_bild_boegen.py EXPORT.jsonl ORDNER [GOOGLE=1] [MAX=20000] [KANTE=166]
     EXPORT = Katalog-Export (je Zeile id, title, status, productType, tags, google, featuredMedia.preview.image.url)
     ORDNER bekommt s_1.jpg … (144 Artikel je Bogen, 12 Spalten, Nummer im Bild), s_1.txt (Nummer, Titel, Warengruppe) und s_1.ids
  python3 automation/titel_bild_boegen.py --auswerten ORDNER
     liest s_fund_*.jsonl, ordnet die Nummern den Artikeln zu, schreibt ORDNER/befunde.jsonl und das Prüfbuch dropship/_titel_bild_geprueft.tsv

Warum: 28.12.2026 zeigten zwei Zufallsbögen, dass 8 bis 17 % der Titel eine andere Ware nennen als das Bild oder kein deutsches Wort sind.
Das Prüfbuch sorgt dafür, dass ein Artikel nur einmal geprüft wird; die nächste Runde nimmt den Rest."""
import sys, os, io, re, json, time, glob, urllib.request, concurrent.futures as F
JE, SP = 144, 12
BUCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dropship', '_titel_bild_geprueft.tsv')
AUS = {'fortura', 'profil-ch-lager', 'bild-geprueft', 'pod', 'fertig-sticker'}

def geprueft():
    if not os.path.exists(BUCH): return set()
    return {z.split('\t')[0] for z in open(BUCH, encoding='utf-8') if z[:1].isdigit()}

def auswahl(zeilen, nur_google, schon, hoechstens):
    L = []
    for x in zeilen:
        if 'title' not in x or x.get('status') != 'ACTIVE': continue
        i = x['id'].split('/')[-1]
        if i in schon or {t.lower() for t in x.get('tags') or []} & AUS: continue
        if nur_google and not x.get('google'): continue
        u = (((x.get('featuredMedia') or {}).get('preview') or {}).get('image') or {}).get('url')
        if u: L.append([i, x['title'], x.get('productType') or '', u])
    L.sort(key=lambda a: (a[2], re.sub(r'[^a-zäöü ]', '', a[1].lower())))
    return L[:hoechstens]

def hol(u, kante):
    from PIL import Image
    for v in range(4):
        try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u + ('&' if '?' in u else '?') + f'width={kante*2}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read())).convert('RGB')
        except Exception: time.sleep(.6 * (v + 1))

def bogen(a):
    from PIL import Image, ImageDraw, ImageFont
    n, T, ordner, K = a
    ziel = f'{ordner}/s_{n}'
    try: schrift = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    except Exception: schrift = ImageFont.load_default()
    B = Image.new('RGB', (K * SP, K * ((len(T) + SP - 1) // SP)), 'white'); d = ImageDraw.Draw(B); leer = 0
    with F.ThreadPoolExecutor(10) as ex:
        for k, im in enumerate(ex.map(lambda t: hol(t[3], K), T)):
            x, y = (k % SP) * K, (k // SP) * K
            if im is None: leer += 1; d.text((x + 30, y + 70), 'KEIN BILD', fill='red', font=schrift)
            else: im.thumbnail((K - 2, K - 2)); B.paste(im, (x + (K - im.width) // 2, y + (K - im.height) // 2))
            s = str(k + 1); d.rectangle((x, y, x + 11 * len(s) + 6, y + 19), fill='black'); d.text((x + 3, y + 1), s, fill='yellow', font=schrift)
    B.save(ziel + '.jpg', quality=86)
    open(ziel + '.txt', 'w', encoding='utf-8').write('\n'.join(f'{k+1}\t{t[1]}\t{t[2]}' for k, t in enumerate(T)) + '\n')
    json.dump([t[0] for t in T], open(ziel + '.ids', 'w'))
    return n, len(T), leer

def auswerten(ordner):
    ids = {int(re.search(r's_(\d+)\.ids$', f).group(1)): json.load(open(f)) for f in glob.glob(f'{ordner}/s_*.ids')}
    titel = {n: [z.rstrip('\n').split('\t') for z in open(f'{ordner}/s_{n}.txt', encoding='utf-8')] for n in ids}
    fund, fehler, gelesen = {}, 0, set()
    for f in sorted(glob.glob(f'{ordner}/s_fund_*.jsonl')):
        for z in open(f, encoding='utf-8'):
            if not z.strip(): continue
            try: a = json.loads(z); b, k = int(a['b']), int(a['k']); i = ids[b][k - 1]
            except Exception: fehler += 1; continue
            gelesen.add(b)
            if a.get('art') == 'ok': continue
            fund[i] = {'id': i, 'titel': titel[b][k - 1][1], 'gruppe_alt': titel[b][k - 1][2] if len(titel[b][k - 1]) > 2 else '', **{s: a[s] for s in ('art', 'ware', 'neu', 'grund', 'sicher', 'gruppe') if a.get(s)}, 'bogen': b, 'k': k}
    return ids, fund, fehler, gelesen

def main():
    A = [a for a in sys.argv[1:] if '=' not in a]; E = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    if A and A[0] == '--auswerten':
        ids, fund, fehler, gelesen = auswerten(A[1])
        open(f'{A[1]}/befunde.jsonl', 'w', encoding='utf-8').write(''.join(json.dumps(v, ensure_ascii=False) + '\n' for v in fund.values()))
        schon = geprueft(); tag = time.strftime('%Y-%m-%d', time.gmtime()); neu = 0
        with open(BUCH, 'a', encoding='utf-8') as g:
            for b in sorted(gelesen):
                for i in ids[b]:
                    if i not in schon: g.write(f"{i}\t{tag}\t{fund[i]['art'] if i in fund else 'ok'}\n"); neu += 1
        from collections import Counter
        print('TITEL-BILD:', len(gelesen), 'Bögen gelesen von', len(ids), '·', sum(len(ids[b]) for b in gelesen), 'Artikel ·', len(fund), 'Befunde', dict(Counter(v['art'] for v in fund.values())), '·', fehler, 'unlesbare Zeilen ·', neu, 'neu im Prüfbuch')
        fehlt = sorted(set(ids) - gelesen)
        if fehlt: print('  ohne jede Zeile (nicht gelesen oder fehlerfrei):', fehlt)
        return
    if len(A) < 2: print(__doc__); sys.exit(2)
    os.makedirs(A[1], exist_ok=True)
    L = auswahl((json.loads(z) for z in open(A[0], encoding='utf-8')), E.get('GOOGLE') == '1', geprueft(), int(E.get('MAX', 10**9)))
    K = int(E.get('KANTE', 166)); P = [(n // JE + 1, L[n:n + JE], A[1], K) for n in range(0, len(L), JE)]
    P = [p for p in P if not os.path.exists(f'{A[1]}/s_{p[0]}.ids')]
    print(len(L), 'Artikel,', len(P), 'Bögen zu bauen', flush=True)
    with F.ProcessPoolExecutor(int(E.get('PROZESSE', 4))) as ex:
        for n, m, leer in ex.map(bogen, P):
            if leer or n % 20 == 0: print('Bogen', n, m, 'Artikel,', leer, 'ohne Bild', flush=True)
    print('FERTIG')

if __name__ == '__main__': main()
