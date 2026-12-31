#!/usr/bin/env python3
"""gleichfoto_wache.py — «Weiss» zeigte das schwarze Shirt: Der Lieferant druckt nur den Farbnamen auf ein und dasselbe Foto (31.12.2026).

ANLASS: Beim Kunstleder 15503148286337 zeigten alle 19 Farben dasselbe Foto, nur mit «White», «Coral», «black» darauf. Dateinamen und Farbmessung merken das nicht: Jede Ausführung hat ihre eigene Datei.
GEMESSEN wird in zwei Schritten: Erst Bildpaare eines Artikels, die bei 96 Pixeln (fast) gleich sind, dann bei 400 Pixeln, ob sich nur dünne Schriftstriche unterscheiden. Kleine echte Unterschiede (Zeiger, Steine, Nähte) sind Flächen.
GEMELDET wird je Artikel die Gruppe der Werte mit demselben Foto; geändert wird nichts. Der Blick aufs Bild entscheidet: handentscheide.py mit «bilder_weg» und «auch_verknuepft» (lieber kein eigenes Bild als ein falsches).
Neue Bilder prüft variantenbild_nachladen.py schon beim Laden (nur_text gegen die Bilder der anderen Werte).

  python3 automation/gleichfoto_wache.py --selbsttest
  python3 automation/gleichfoto_wache.py --export DATEI [--alle]       DATEI aus farbname_bild_wache.py --nur-export; ohne --alle nur Artikel, die noch nicht im Ledger stehen
Ledger dropship/_gleichfoto.tsv: ID, Urteil (gleich | sauber), Feld, Werte und Bildnummern der Gruppe, Datum."""
import collections, concurrent.futures as cf, io, itertools, json, os, re, sys, threading, time, urllib.request
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LEDGER = W + '/dropship/_gleichfoto.tsv'
FELD = re.compile(r'(?i)farb|color|ausf|modell|variante|design|muster|stil|style|typ|motiv')
MASS = re.compile(r'(?i)^\W*(?:\d|x{0,3}[sml]\b|gr(?:oss|öss)|klein|mittel|nr|no\b|set|einzel)|\d\s?(?:stück|stk|cm|mm|ml|l|w|watt|gb|kg|m|pc)\b|\b(?:set|paar|weisses licht|warmweiss|kaltweiss)\b')


def lesen(zeilen, nur=None):
    """Export → {ID: (Titel, Feld, [(Wert, Bildnummer, URL)])}: je Wert das erste Bild, verschiedene Dateien, ohne Grössen und Mengen."""
    P, V = {}, {}
    for l in zeilen:
        if 'ProductVariant' in l[:60]: z = json.loads(l); V[z['id']] = (z['__parentId'], z['title'])
        elif 'MediaImage' in l[:60]:
            z = json.loads(l)
            if z.get('image') and z.get('__parentId') in V: p, t = V[z['__parentId']]; P.get(p, (0, 0, {}))[2].setdefault(t, (z['id'].split('/')[-1], z['image']['url']))
        else:
            z = json.loads(l)
            if '/Product/' in z.get('id', '') and (not nur or z['id'].split('/')[-1] in nur): P[z['id']] = (z['title'], [o['name'] for o in z.get('options') or []], collections.OrderedDict())
    R = {}
    for i, (t, O, B) in P.items():
        for n, o in enumerate(O):
            if not FELD.search(o): continue
            F = collections.OrderedDict()
            for x, m in B.items():
                y = x.split(' / ')
                if n < len(y) and not MASS.search(y[n]): F.setdefault(y[n], m)
            L, da = [], set()
            for w, m in F.items():
                if m[0] not in da: L.append((w, *m)); da.add(m[0])
            if len(L) >= 2: R[i.split('/')[-1]] = (t, o, L)
            break
    return R


def holen(url, breite):
    from PIL import Image
    for k in range(3):
        try:
            im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url + ('&' if '?' in url else '?') + f'width={breite}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read()))
            return im.convert('RGBA').convert('RGB') if im.mode == 'P' else im.convert('RGB')
        except Exception: time.sleep(.5 * (k + 1))
    return None


def nah(a, b):
    """Fast dasselbe Bild bei 96 × 96 Pixeln?"""
    import numpy as np
    if a is None or b is None: return False
    d = np.abs(np.asarray(a.resize((96, 96))).astype(int) - np.asarray(b.resize((96, 96))).astype(int)).max(2); return bool(d.mean() < 4 and (d > 40).mean() < .05)


def nur_text(a, b):
    """True = dieselbe Aufnahme, unterschiedlich ist nur aufgedruckte Schrift (oder gar nichts).

    Schrift erkennt man an den Farben der abweichenden Punkte: Wo «White» und «Black» stehen, liegt in beiden Bildern dieselbe Schriftfarbe neben demselben Hintergrund, nur an anderen Stellen.
    Ein farbiger Zeiger, Reissverschluss oder Stein sitzt dagegen an derselben Stelle und hat in jedem Bild eine andere Farbe."""
    import numpy as np
    from PIL import Image, ImageFilter
    if a is None or b is None or abs(a.width / a.height - b.width / b.height) > .02: return False
    b = b.resize(a.size); A, B = (np.asarray(i.filter(ImageFilter.GaussianBlur(.8))).astype(int) for i in (a, b)); x = np.abs(A - B).max(2); m = x > 36; f = m.mean()
    if f > .05: return False
    maske = Image.fromarray((m * 255).astype('uint8')); weit = np.asarray(maske.filter(ImageFilter.MaxFilter(7))) > 0
    if x[~weit].mean() > 2.2: return False                                          # neben der Schrift muss das Foto dasselbe sein
    if m.sum() < 12: return bool(np.abs(np.asarray(a.filter(ImageFilter.GaussianBlur(3))).astype(int) - np.asarray(b.filter(ImageFilter.GaussianBlur(3))).astype(int)).max() < 14)      # gar kein Unterschied: dasselbe Foto in zwei Dateien
    if (np.asarray(maske.filter(ImageFilter.MinFilter(9))) > 0).sum() > .03 * m.sum(): return False                                                                                    # Schrift besteht aus dünnen Strichen, ein farbiger Stein ist eine Fläche
    ha, hb = (np.bincount((z[m] // 52 * (1, 5, 25)).sum(1), minlength=125) / m.sum() for z in (A, B))
    if np.minimum(ha, hb).sum() > .42: return True                                  # Schrift gegen Schrift: dieselben Farben an vertauschten Stellen
    for z, i in ((A, a), (B, b)):                                                   # nur eines trägt Schrift: neutral gefärbt, das andere hat dort nichts
        o, oi = (B, b) if z is A else (A, a); s = z[m]; bunt = (s.max(1) - s.min(1)).mean(); leer = np.abs(o - np.asarray(oi.filter(ImageFilter.MedianFilter(15))).astype(int)).max(2)[m].mean()
        if bunt < 26 and leer < 9: return True
    return False


def gruppen(L, klein, gross):
    """L = [(Wert, Nummer, URL)], klein/gross(URL) → Bild. → Gruppen von mindestens zwei Werten mit demselben Foto."""
    K = [klein(u) for _, _, u in L]; paare = [(i, j) for i, j in itertools.combinations(range(len(L)), 2) if nah(K[i], K[j])]
    if not paare: return []
    G_ = {k: gross(L[k][2]) for k in sorted({x for p in paare for x in p})}; e = {i: i for i in G_}
    def wurzel(i):
        while e[i] != i: i = e[i]
        return i
    for i, j in paare:
        if wurzel(i) != wurzel(j) and nur_text(G_[i], G_[j]): e[wurzel(j)] = wurzel(i)
    R = collections.defaultdict(list); [R[wurzel(i)].append(L[i]) for i in G_]
    return [g for g in R.values() if len(g) > 1]


def main():
    A = sys.argv[1:]; datei = A[A.index('--export') + 1]; da = set()
    if os.path.exists(LEDGER) and '--alle' not in A: da = {z.split('\t')[0] for z in open(LEDGER, encoding='utf-8')}
    R = {i: x for i, x in lesen(open(datei, encoding='utf-8')).items() if i not in da}; print(f'GLEICHES FOTO: {len(R)} Artikel zu prüfen', flush=True); sch, n, tag = threading.Lock(), collections.Counter(), time.strftime('%Y-%m-%d', time.gmtime())
    def eins(i):
        t, o, L = R[i]; g = gruppen(L[:10], lambda u: holen(u, 96), lambda u: holen(u, 400))
        with sch:
            n['gleich' if g else 'sauber'] += 1; s = sum(n.values())
            with open(LEDGER, 'a', encoding='utf-8') as f: f.write('\t'.join([i, 'gleich' if g else 'sauber', o.replace('\t', ' ') if g else '', ' ## '.join(' | '.join(f'{w}={m}' for w, m, _ in x) for x in g).replace('\t', ' '), tag]) + '\n')
            if s % 1000 == 0: print(f'  {s} von {len(R)}  {dict(n)}', flush=True)
    with cf.ThreadPoolExecutor(int(os.environ.get('WORKER', '20'))) as ex: list(ex.map(eins, R))
    print(f"FERTIG: {n['gleich']} Artikel zeigen für mehrere Werte dasselbe Foto, {n['sauber']} sauber")


def selbsttest():
    from PIL import Image, ImageDraw, ImageFont
    zahl, F = [0], []
    def ok(n, x): zahl[0] += 1; F.append(n) if not x else None
    S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 30)
    def bild(farbe='black', schrift=None, stein=None, grund='white'):
        im = Image.new('RGB', (400, 400), grund); d = ImageDraw.Draw(im); d.rectangle((120, 90, 280, 330), fill=farbe); [d.line((130, y, 270, y), fill='#555') for y in range(110, 320, 14)]
        if stein: d.ellipse((180, 180, 220, 220), fill=stein)
        if schrift: d.text((285, 30), schrift, fill='black', font=S)
        return im
    ok('nur Schrift', nur_text(bild(schrift='White'), bild(schrift='Black'))); ok('eine ohne Schrift', nur_text(bild(), bild(schrift='Grey'))); ok('dasselbe Bild', nur_text(bild(), bild()))
    ok('andere Farbe', not nur_text(bild(), bild('red'))); ok('farbiger Stein', not nur_text(bild(stein='red'), bild(stein='blue'))); ok('anderer Hintergrund', not nur_text(bild(), bild(grund='#f0f0f0')))
    z = lambda f: (lambda im: (ImageDraw.Draw(im).line((200, 200, 200, 120), fill=f, width=3), ImageDraw.Draw(im).line((200, 200, 250, 230), fill=f, width=3), im)[2])(bild()); ok('farbige Zeiger', not nur_text(z('red'), z('#2a6cff'))); ok('farbige Zeiger gegen keine', not nur_text(z('red'), bild())); ok('rote Schrift gegen rote Schrift', nur_text(*[(lambda im: (ImageDraw.Draw(im).text((130, 180), w, fill='red', font=S), im)[1])(bild('#e8d8c8')) for w in ('Ice Blue', 'Lavender')]))
    ok('Stein und Schrift', not nur_text(bild(stein='red', schrift='Red'), bild(stein='blue', schrift='Blue'))); ok('fehlendes Bild', not nur_text(None, bild())); ok('nah: Schrift', nah(bild(schrift='White'), bild())); ok('nah: Farbe', not nah(bild(), bild('red')))
    B = {'a': bild(schrift='Black'), 'b': bild(schrift='White'), 'c': bild('red'), 'd': bild(schrift='Grey')}; h = lambda u: B.get(u)
    g = gruppen([('Schwarz', '1', 'a'), ('Weiss', '2', 'b'), ('Rot', '3', 'c'), ('Grau', '4', 'd')], h, h); ok('Gruppe', len(g) == 1 and [w for w, _, _ in g[0]] == ['Schwarz', 'Weiss', 'Grau']); ok('keine Gruppe', gruppen([('Schwarz', '1', 'a'), ('Rot', '3', 'c')], h, h) == [])
    Z = [json.dumps(x) for x in ({'id': 'gid://shopify/Product/9', 'title': 'T', 'options': [{'name': 'Farbe'}, {'name': 'Grösse'}]}, {'id': 'gid://shopify/ProductVariant/1', 'title': 'Rot / S', '__parentId': 'gid://shopify/Product/9'}, {'id': 'gid://shopify/MediaImage/5', 'image': {'url': 'u5'}, '__parentId': 'gid://shopify/ProductVariant/1'},
        {'id': 'gid://shopify/ProductVariant/2', 'title': 'Rot / M', '__parentId': 'gid://shopify/Product/9'}, {'id': 'gid://shopify/MediaImage/5', 'image': {'url': 'u5'}, '__parentId': 'gid://shopify/ProductVariant/2'}, {'id': 'gid://shopify/ProductVariant/3', 'title': 'Blau / S', '__parentId': 'gid://shopify/Product/9'}, {'id': 'gid://shopify/MediaImage/6', 'image': {'url': 'u6'}, '__parentId': 'gid://shopify/ProductVariant/3'})]
    ok('Export lesen', lesen(Z) == {'9': ('T', 'Farbe', [('Rot', '5', 'u5'), ('Blau', '6', 'u6')])}); ok('Mengen zählen nicht', bool(MASS.search('2 Stück') and MASS.search('30 cm') and MASS.search('Set A')) and not MASS.search('Hellgrün') and not MASS.search('Schwarz'))
    print(f'GLEICHES FOTO Selbsttest: {"OK" if not F else "FEHLER " + "; ".join(F)} ({zahl[0] - len(F)}/{zahl[0]})'); return not F


if __name__ == '__main__': sys.exit(0 if (selbsttest() if '--selbsttest' in sys.argv else main() or True) else 1)
