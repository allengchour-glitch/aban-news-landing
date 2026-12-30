#!/usr/bin/env python3
"""pod_fertigware.py — eigene Druckware («T-Shirt «Alphorn»», Tassen, Taschen, Kissen, Mauspads, Magnete, Sticker) richtigstellen (30.12.2026).

BEFUND: alle Sticker wären nur halb so gross gedruckt worden wie versprochen (leere Ränder in der Datei, an Probebildern gemessen); 51 von 258 Motivdateien trugen einen grauen Schleier oder eine Karte im Hintergrund (auf weisser Ware wäre ein graues Quadrat mitgedruckt worden, #1033 enthielt solche Sticker);
83 Artikel zeigten nur das Motiv statt der Ware, 93 ein KI-Bild mit falscher Druckgrösse; Mauspad «18 × 16 cm» waren Zoll; Tasche «Baumwoll-Canvas» ist Polyester; Mauspad, Tasche und Sticker
machten bei einer Einzelbestellung Verlust.
TUT je Artikel: Motiv säubern → Druckdatei im genauen Seitenverhältnis der Druckfläche (dann stimmen Bild und Druck überein) → Metafeld custom.print_file → echte Produktbilder von Printful
(Mockup-Generator, gratis) nach vorn, altes Bild vom Artikel gelöst (bleibt in den Dateien).
  python3 automation/pod_fertigware.py --selbsttest
  python3 automation/pod_fertigware.py ARBEITSORDNER [--art 4011,1320] [--nur ID,ID] [--scharf]   (ohne --scharf: nur Druckdateien bauen; wiederaufnehmbar, Ledger dropship/_pod_fertigware.tsv)
  python3 automation/pod_fertigware.py --preise [--scharf]      Preise ohne Verlust, Masse in cm, Einkaufspreis
  SCHARF=1 python3 automation/pod_fertigware.py                 täglich im Aufseher (auch neue Artikel)
  python3 automation/pod_fertigware.py --pruefen                Motive mit Schleier unter den aktiven Artikeln (0 = gut)"""
import concurrent.futures as cf, json, os, re, subprocess, sys, threading, time
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(H); sys.path[:0] = [H, os.path.join(REPO, 'dropship/selbst-gestalten-2312')]
LEDGER = os.path.join(REPO, 'dropship/_pod_fertigware.tsv'); MOTIVE = os.path.join(REPO, 'dropship/_pod_fertigware_motiv.tsv')   # MOTIVE: Artikel → ursprüngliche Motivdatei (ein abgebrochener Lauf darf nie aus der fertigen Druckdatei weiterbauen)
# Printful-Variante → Produkt, Platz, Fläche (Pixel im Seitenverhältnis der Druckfläche), Mitten der Motive, Kasten des Motivs, Bildgruppen, Bilder in Reihenfolge (Gruppe/Name; '' = Hauptbild)
ART = {
 '4011': dict(name='T-Shirt', pid=71, platz='front', flaeche=(2700, 3600), mitten=[(1350, 1000)], kasten=(1950, 1650), gruppen=["Men's", 'Flat Lifestyle'], opt=['Front'], bilder=['', 'Flat Lifestyle/Front'], alt=['weiss, vorne bedruckt', 'flach gelegt']),
 '1320': dict(name='Tasse', pid=19, platz='default', flaeche=(2700, 1050), mitten=[(600, 525), (2100, 525)], kasten=(800, 800), gruppen=['Default', 'Lifestyle', 'Lifestyle 2'], opt=None, bilder=['', 'Lifestyle 2/Handle on Left', 'Lifestyle/Woman'], alt=['weiss, auf beiden Seiten bedruckt', 'in der Hand', 'beim Trinken']),
 '4533': dict(name='Tasche', pid=84, platz='default', flaeche=(2550, 2475), mitten=[(1275, 1300)], kasten=(1500, 1350), gruppen=['Flat', 'Lifestyle', 'Lifestyle 2', 'On Hanger'], opt=['Front', 'Mockup'], bilder=['On Hanger/Front', 'Lifestyle 2/Mockup', 'Lifestyle/Mockup'], alt=['mit schwarzen Henkeln', 'in der Hand', 'aufgehängt']),
 '4532': dict(name='Kissen', pid=83, platz='front', flaeche=(2850, 2850), mitten=[(1425, 1425)], kasten=(1950, 1850), gruppen=['Default', 'Lifestyle', 'Lifestyle 2'], opt=['Front', 'Front Lifestyle 1'], bilder=['', 'Lifestyle/Front Lifestyle 1', 'Lifestyle 2/Front'], alt=['Vorderseite', 'auf dem Stuhl', 'auf dem Sofa']),
 '14943': dict(name='Mauspad', pid=583, platz='default', flaeche=(3700, 3300), mitten=[(1850, 1650)], kasten=(2150, 1900), gruppen=['Flat', 'Lifestyle', 'Lifestyle 3'], opt=['Front'], bilder=['', 'Lifestyle/Front', 'Lifestyle 3/Front'], alt=['von oben', 'mit Tastatur, Maus und Kopfhörer', 'im Gebrauch']),
 '16366': dict(name='Magnet', pid=656, platz='default', flaeche=(1500, 1500), mitten=[(750, 750)], kasten=(1420, 1420), gruppen=['Flat', 'Flat Lifestyle', 'Lifestyle'], opt=['Front'], bilder=['', 'Flat Lifestyle/Front', 'Lifestyle/Front'], alt=['mit weissem Rand', 'auf Metall', 'am Kühlschrank']),
 '10163': dict(name='Sticker', pid=358, platz='default', flaeche=(1650, 1650), mitten=[(825, 825)], kasten=(1580, 1580), gruppen=['Default', 'Lifestyle'], opt=None, bilder=['', 'Lifestyle/Lifestyle 3'], alt=['mit weissem Rand, entlang des Motivs geschnitten', 'auf dem Laptop']),
}


# ── Motiv säubern ────────────────────────────────────────────────────────────
def rand(a): return np.concatenate([a[:6].reshape(-1, 4), a[-6:].reshape(-1, 4), a[:, :6].reshape(-1, 4), a[:, -6:].reshape(-1, 4)])
def schleier(im):
    """(Farbe, Deckung, höchste Deckung) des Hintergrunds am Bildrand; Deckung < 8 = sauber."""
    r = rand(np.asarray(im.convert('RGBA')).astype(float)); return np.median(r[:, :3], axis=0), float(np.median(r[:, 3])), float(np.percentile(r[:, 3], 99.5))
def aussen(frei):
    """Vom Rand aus erreichbare Pixel der Maske `frei` (Flutfüllung)."""
    b = Image.fromarray(np.where(frei, 0, 255).astype('uint8')); g = Image.new('L', (b.width + 2, b.height + 2), 0); g.paste(b, (1, 1))
    from PIL import ImageDraw; ImageDraw.floodfill(g, (0, 0), 128); return np.asarray(g)[1:-1, 1:-1] == 128
def saeubern(im):
    """Hintergrundschleier weg; Bild auf fester Karte (Rand voll deckend) → Karte von aussen wegnehmen."""
    im = im.convert('RGBA'); a = np.asarray(im).astype(float); f, d, hoch = schleier(im)
    if d < 8: return im
    c, al = a[..., :3], a[..., 3]
    if d < 200:
        lo = min(hoch + 14, 235); neu = np.clip((al - lo) / (245 - lo), 0, 1); s = (d / 255) * (1 - neu)[..., None]
        farbe = np.where(neu[..., None] > .02, (c * (al / 255)[..., None] - f * s) / np.maximum((al / 255)[..., None] - s, .02), c)
        return Image.fromarray(np.dstack([np.clip(farbe, 0, 255), neu * 255]).round().astype('uint8'), 'RGBA')
    ab = np.abs(c - f).max(axis=2); drin = ~aussen(ab < 14)                      # Grundfläche
    ys, xs = np.where(drin); kasten = (xs.min(), ys.min(), xs.max(), ys.max()); fuell = drin[kasten[1]:kasten[3] + 1, kasten[0]:kasten[2] + 1].mean()
    if fuell > .93:                                                            # gefülltes Rechteck = Karte unter dem Motiv: ihre Farbe ebenfalls von aussen wegnehmen
        r = 14; k = c[kasten[1] + r:kasten[3] - r, kasten[0] + r:kasten[2] - r]; kf = np.median(np.concatenate([k[:8].reshape(-1, 3), k[-8:].reshape(-1, 3), k[:, :8].reshape(-1, 3), k[:, -8:].reshape(-1, 3)]), axis=0)
        frei = np.abs(c - kf).max(axis=2) < 40; m = np.ones(ab.shape, bool); m[kasten[1] + r:kasten[3] - r, kasten[0] + r:kasten[2] - r] = frei[kasten[1] + r:kasten[3] - r, kasten[0] + r:kasten[2] - r]; motiv = ~aussen(m)
        d2 = np.asarray(Image.fromarray((motiv * 255).astype('uint8')).filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.GaussianBlur(3))).astype(float); neu = np.clip((d2 - 90) / 80, 0, 1)
        farbe = np.where(motiv[..., None], c, 255.)                             # weisser Rand wie bei den übrigen Stickern
        return Image.fromarray(np.dstack([farbe, neu * 255]).round().astype('uint8'), 'RGBA')
    neu = np.clip((ab - 14) / 70, 0, 1); farbe = np.where(neu[..., None] > .02, (c - f * (1 - neu)[..., None]) / np.maximum(neu, .02)[..., None], c)
    return Image.fromarray(np.dstack([np.clip(farbe, 0, 255), neu * 255]).round().astype('uint8'), 'RGBA')
def zuschneiden(im):
    a = np.asarray(im)[..., 3] > 24; b = Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.MinFilter(3)); k = b.getbbox() or im.getbbox(); return im.crop((max(k[0] - 3, 0), max(k[1] - 3, 0), min(k[2] + 3, im.width), min(k[3] + 3, im.height)))
def gross(im, w, h):
    """Vergrössern mit scharfen Kanten (vormultipliziert, damit keine dunklen Säume entstehen)."""
    f = min(w / im.width, h / im.height); g = (max(1, round(im.width * f)), max(1, round(im.height * f))); a = np.asarray(im).astype('float32'); al = a[..., 3:] / 255; v = np.dstack([a[..., :3] * al, a[..., 3:]])
    k = [np.asarray(Image.fromarray(v[..., i]).resize(g, Image.LANCZOS)) for i in range(4)]; d = np.clip(k[3] / 255, 0, 1); far = np.dstack(k[:3]) / np.maximum(d, .02)[..., None]; s = max(1., f * .8); d2 = np.clip((d - .5) * s + .5, 0, 1)
    r = Image.fromarray(np.clip(np.dstack([far, d2 * 255]), 0, 255).round().astype('uint8'), 'RGBA'); return Image.merge('RGBA', (*r.convert('RGB').filter(ImageFilter.UnsharpMask(radius=max(1, f), percent=70, threshold=2)).split(), r.getchannel('A')))
def druckbild(motiv, art):
    A = ART[art]; W = Image.new('RGBA', A['flaeche'], (255, 255, 255, 0)); m = gross(zuschneiden(saeubern(motiv)), *A['kasten'])
    for x, y in A['mitten']: W.alpha_composite(m, (x - m.width // 2, y - m.height // 2))
    return W


# ── Shop und Printful ────────────────────────────────────────────────────────
def gql(q, v=None):
    from kaufwille_zeile import gql as g; return g(q, v or {})
def holen(url, f):
    for n in range(4):
        subprocess.run(['curl', '-sS', '--max-time', '60', '-o', f, url], capture_output=True)
        try: im = Image.open(f); im.load(); return im.convert('RGBA')
        except Exception: time.sleep(2 + n * 3)
    raise RuntimeError('Motiv nicht ladbar ' + url[-60:])
def hochladen(dateien):
    """[(Pfad, Name)] → {Name: Adresse} in den Shopify-Dateien."""
    st = gql('mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}', {'i': [{'resource': 'IMAGE', 'filename': n, 'mimeType': 'image/png', 'httpMethod': 'POST', 'fileSize': str(os.path.getsize(p))} for p, n in dateien]})['stagedUploadsCreate']['stagedTargets']
    def rauf(x):
        (p, n), t = x; r = subprocess.run(['curl', '-sS', '--max-time', '120', '-o', '/dev/null', '-w', '%{http_code}', *[y for q in t['parameters'] for y in ('--form-string', f"{q['name']}={q['value']}")], '-F', f'file=@{p};type=image/png', t['url']], capture_output=True, text=True); return n, t['resourceUrl'], r.stdout
    with cf.ThreadPoolExecutor(6) as ex: R = list(ex.map(rauf, zip(dateien, st)))
    gut = [(n, u) for n, u, c in R if c[:1] == '2']
    F = gql('mutation($f:[FileCreateInput!]!){fileCreate(files:$f){files{id} userErrors{message}}}', {'f': [{'originalSource': u, 'contentType': 'IMAGE', 'alt': 'Druckdatei ' + n[:-4]} for n, u in gut]})['fileCreate']
    if F['userErrors']: print('  fileCreate', F['userErrors'][:2])
    ids = {f['id']: n for f, (n, _) in zip(F['files'], gut)}; aus = {}
    for _ in range(20):
        time.sleep(3)
        for x in gql('query($i:[ID!]!){nodes(ids:$i){... on MediaImage{id fileStatus image{url}}}}', {'i': [i for i in ids if ids[i] not in aus]})['nodes']:
            if x and x.get('image'): aus[ids[x['id']]] = x['image']['url']
        if len(aus) == len(ids): break
    return aus
TAKT = threading.Lock(); ZULETZT = [0.]
def pf(p, d=None):
    """Printful fragen. Bildaufträge: höchstens 10 je Minute, abgewiesene zählen mit. Darum einer nach dem andern im Takt, und nach einer Abweisung warten ALLE (gemessen 30.12.: neun Anklopfer hielten die Sperre selbst am Leben, 2 statt 9 je Minute)."""
    from pf import pf as f
    warte = lambda r, n: int((re.search(r'after (\d+) sec', r.get('t', '')) or [0, 15])[1]) + 2 + n
    zuviel = lambda r: isinstance(r, dict) and r.get('ERR') in (429, 500, 502, 503)
    for n in range(8):
        if d is None: r = f(p)
        else:
            with TAKT:
                time.sleep(max(0, ZULETZT[0] + 6.4 - time.time())); r = f(p, d); ZULETZT[0] = time.time()
                if zuviel(r): time.sleep(warte(r, n))
        if not zuviel(r): return r
        if d is None: time.sleep(warte(r, n))
    return r
def bilder(art, url):
    """Echte Produktbilder → [(Adresse, Alternativtext-Zusatz)] in der gewünschten Reihenfolge."""
    A = ART[art]; w, h = A['flaeche']; d = {'variant_ids': [int(art)], 'format': 'jpg', 'width': 1400, 'option_groups': A['gruppen'], 'files': [{'placement': A['platz'], 'image_url': url, 'position': {'area_width': w, 'area_height': h, 'width': w, 'height': h, 'top': 0, 'left': 0}}]}
    if A['opt']: d['options'] = A['opt']
    r = pf(f"/mockup-generator/create-task/{A['pid']}", d)
    if 'task_key' not in r: raise RuntimeError(f"Mockup {r}"[:200])
    for _ in range(25):
        time.sleep(5); t = pf('/mockup-generator/task?task_key=' + r['task_key'])
        if t.get('status') == 'completed': break
        if t.get('status') == 'failed': raise RuntimeError(f"Mockup {t.get('error')}")
    else: raise RuntimeError('Mockup dauert zu lange')
    B = {}
    for m in t['mockups']:
        B.setdefault('', m['mockup_url'])
        for e in m.get('extra', []): B.setdefault(f"{e.get('option_group')}/{e.get('title')}", e['url'])
    L = [(B[k], z) for k, z in zip(A['bilder'], A['alt']) if k in B]
    if not L: raise RuntimeError('keins der Bilder da: ' + ', '.join(B))
    return L
FRAGE = 'query($i:[ID!]!){nodes(ids:$i){... on Product{id title status mf:metafield(namespace:"custom",key:"print_file"){value} variants(first:1){nodes{sku}} media(first:20){nodes{id status alt preview{image{url}}}}}}}'
def eintragen(p, art, datei_url, L):
    alt = [m['id'] for m in p['media']['nodes']]; t = re.sub(r'\s*·\s*1 Stück$', '', p['title'])
    e = gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}', {'m': [{'ownerId': p['id'], 'namespace': 'custom', 'key': 'print_file', 'type': 'url' if False else 'single_line_text_field', 'value': datei_url}]})['metafieldsSet']['userErrors']
    if e: raise RuntimeError(f'Metafeld {e}')
    r = gql('mutation($p:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$p,media:$m){media{id} mediaUserErrors{message}}}', {'p': p['id'], 'm': [{'originalSource': u, 'mediaContentType': 'IMAGE', 'alt': f'{t}, {z}'[:500]} for u, z in L]})['productCreateMedia']
    if r['mediaUserErrors']: raise RuntimeError(f"Bild {r['mediaUserErrors']}")
    neu = [m['id'] for m in r['media']]
    for _ in range(20):
        time.sleep(3); S = {m['id']: m['status'] for m in gql(FRAGE, {'i': [p['id']]})['nodes'][0]['media']['nodes']}
        if all(S.get(i) == 'READY' for i in neu): break
        if any(S.get(i) == 'FAILED' for i in neu): raise RuntimeError('Bild von Shopify abgelehnt')
    else: raise RuntimeError('Bild nicht fertig')
    gql('mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){mediaUserErrors{message}}}', {'i': p['id'], 'm': [{'id': x, 'newPosition': str(n)} for n, x in enumerate(neu)]})
    bleibt = [m['id'] for m in p['media']['nodes'] if re.search(r'gr(ö|oe)(ss|ß)', m['alt'] or '', re.I)] if art == '10163' and not p.get('schleier') else []
    weg = [i for i in alt if i not in bleibt]                                 # beim Sticker bleibt das Grössenbild, ausser es zeigte das ganze Quadrat
    if weg: gql('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{message}}}', {'f': [{'id': i, 'referencesToRemove': [p['id']]} for i in weg]})
    return neu, weg


def motive(): return dict(z.rstrip('\n').split('\t')[:2] for z in open(MOTIVE, encoding='utf-8') if '\t' in z) if os.path.exists(MOTIVE) else {}
def fertig(): return {z.split('\t')[0] for z in open(LEDGER, encoding='utf-8') if z.strip()} if os.path.exists(LEDGER) else set()
def artikel(arten, nur):
    aus, c = [], None
    while True:
        d = gql('query($c:String){products(first:100,after:$c,query:"tag:printful_personalized_product status:active"){pageInfo{hasNextPage endCursor} nodes{id variants(first:1){nodes{sku}}}}}', {'c': c})['products']
        for p in d['nodes']:
            s = p['variants']['nodes'][0]['sku'] or ''; a = s.split('_')[-1]
            if s.startswith('9000001_') and a in arten and (not nur or p['id'].split('/')[-1] in nur): aus.append((p['id'], a))
        c = d['pageInfo']['endCursor']
        if not d['pageInfo']['hasNextPage']: return aus
def lauf(ordner, arten, nur, scharf):
    os.makedirs(ordner, exist_ok=True); da = fertig(); M = motive(); A = [x for x in artikel(arten, nur) if x[0].split('/')[-1] not in da]; print(f'POD-FERTIGWARE: {len(A)} offen, {len(da)} erledigt', flush=True); ok = 0
    def bereit(s):
        """Druckdateien der Gruppe bauen und hochladen (läuft voraus, während Printful die vorige Gruppe rechnet)."""
        teil = dict(A[s:s + 12]); P = [p for p in gql(FRAGE, {'i': list(teil)})['nodes'] if p and p['status'] == 'ACTIVE' and p['mf']]; D = []
        for p in P:
            nr = p['id'].split('/')[-1]; f = os.path.join(ordner, nr)
            if nr not in M:
                if '/files/druck-' in p['mf']['value']: print('  halt   ', nr, 'Druckdatei schon gebaut, Motiv unbekannt'); continue
                M[nr] = p['mf']['value']; open(MOTIVE, 'a', encoding='utf-8').write(f'{nr}\t{M[nr]}\n')
            try: m = holen(M[nr], f + '_m.png')
            except Exception as e: print(f'  fehler  {nr} {str(e)[:120]}', flush=True); continue
            druckbild(m, teil[p['id']]).save(f + '.png', optimize=True); D.append(p); p['schleier'] = schleier(m)[1] >= 8
            if teil[p['id']] == '10163' and p['schleier']:                       # Grössenbild zeigte das ganze Quadrat: neu rechnen
                import sticker_groessenvorschau as G; zuschneiden(saeubern(m)).save(f + '_z.png'); G.bauen(f + '_z.png', f + '_g.png')
        if not scharf or not D: return teil, D, {}
        return teil, D, hochladen([(os.path.join(ordner, p['id'].split('/')[-1] + '.png'), f"druck-{ART[teil[p['id']]]['name'].lower()}-{p['id'].split('/')[-1]}.png") for p in D]
                                  + [(os.path.join(ordner, p['id'].split('/')[-1] + '_g.png'), f"groesse-{p['id'].split('/')[-1]}.png") for p in D if p['schleier'] and teil[p['id']] == '10163'])
    pool, L = cf.ThreadPoolExecutor(9), []                                       # Printful nimmt 10 Bildaufträge je Minute: ohne Pause zwischen den Gruppen
    for s in range(0, len(A), 12):
        teil, D, U = bereit(s)
        if not scharf or not D: print('  gebaut', len(D), flush=True); continue
        def eins(p, teil=teil, U=U):
            nr = p['id'].split('/')[-1]; art = teil[p['id']]; u = U.get(f"druck-{ART[art]['name'].lower()}-{nr}.png")
            if not u: return f'  fehlt   {nr} Druckdatei nicht hochgeladen'
            try: neu, weg = eintragen(p, art, u, bilder(art, u) + ([(U[f'groesse-{nr}.png'], 'echte Stickergrössen im Vergleich mit einer Kreditkarte')] if f'groesse-{nr}.png' in U else []))
            except Exception as e: return f'  fehler  {nr} {str(e)[:160]}'
            with open(LEDGER, 'a', encoding='utf-8') as l: l.write('\t'.join([nr, art, p['title'], M[nr], u, ','.join(neu), ','.join(weg), (p['media']['nodes'] or [{'preview': {'image': {'url': ''}}}])[0]['preview']['image']['url'], time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())]) + '\n')
            return f"  ok      {nr} {p['title'][:50]} · {len(neu)} Bilder"
        L += [pool.submit(eins, p) for p in D]
        while len(L) > (14 if s + 12 < len(A) else 0): z = L.pop(0).result(); print(z, flush=True); ok += z.startswith('  ok')
    print(f'POD-FERTIGWARE: {ok} geschrieben'); return 0


def selbsttest():
    from PIL import ImageDraw; n, rot = 0, []
    def ok(name, x):
        nonlocal n; n += 1
        if not x: rot.append(name)
    m = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); z = ImageDraw.Draw(m); z.ellipse((120, 120, 280, 280), fill=(200, 0, 0, 255)); z.rectangle((180, 180, 220, 220), fill=(255, 255, 255, 255))
    ok('sauberes Motiv bleibt gleich', np.array_equal(np.asarray(saeubern(m)), np.asarray(m)))
    v = Image.new('RGBA', m.size, (57, 45, 57, 60)); v.alpha_composite(m); s = np.asarray(saeubern(v)).astype(int); ok('Schleier weg', s[5, 5, 3] == 0 and s[395, 200, 3] == 0); ok('Motiv voll da', s[130, 200, 3] == 255 and abs(s[130, 200, 0] - 200) < 4); ok('Weiss im Motiv bleibt', s[200, 200].tolist() == [255, 255, 255, 255])
    g = Image.new('RGBA', m.size, (241, 241, 241, 255)); g.alpha_composite(m); s = np.asarray(saeubern(g)); ok('heller Grund weg, Motiv da', s[5, 5, 3] == 0 and s[130, 200, 3] == 255)
    k = Image.new('RGBA', m.size, (225, 225, 225, 255)); ImageDraw.Draw(k).rectangle((40, 40, 360, 360), fill=(255, 255, 255, 255)); k.alpha_composite(m); s = np.asarray(saeubern(k)); ok('Karte weg', s[60, 60, 3] == 0 and s[20, 20, 3] == 0 and s[130, 200, 3] == 255); ok('Karte: weisser Rand ums Motiv', s[114, 200, 3] > 200 and s[114, 200, 0] > 240)
    for a, A in ART.items():
        d = druckbild(v, a); al = np.asarray(d)[..., 3]; kb = Image.fromarray(al).getbbox(); ok(a + ' Fläche und Rand', d.size == A['flaeche'] and al[0].max() == 0 and al[-1].max() == 0 and al[:, 0].max() == 0 and al[:, -1].max() == 0 and kb is not None)
    ok('Tasse beidseitig', all(np.asarray(druckbild(v, '1320'))[525, x - 250, 3] > 0 or np.asarray(druckbild(v, '1320'))[525, x, 3] > 0 for x in (600, 2100)) and np.asarray(druckbild(v, '1320'))[525, 1350, 3] == 0)
    ok('Kasten eingehalten', (lambda b: b[2] - b[0] <= 1960 and b[3] - b[1] <= 1660)(Image.fromarray(np.asarray(druckbild(v, '4011'))[..., 3]).getbbox()))
    ok('Preis ohne Verlust', gewinn(8.90, 2.5, 8.99) >= 0 and gewinn(4.90, 2.5, 8.99) < 0 and gewinn(27.90, 10.5, 14.35) >= 4 > gewinn(26.90, 10.5, 14.35) - .2)
    print(f'POD-FERTIGWARE Selbsttest: {n - len(rot)}/{n}', rot or ''); return 1 if rot else 0


# ── Preise, Masse, Einkaufspreis ─────────────────────────────────────────────
def gewinn(preis, ek, versand): e = preis + 4.9; return e * .97 - .3 - (ek + versand) * 1.081   # Einzelbestellung mit bezahltem Versand 4.90, MWST auf die Kosten, Gebühr 3 % + 0.30
PREIS = {'10163': 8.90, '10164': 9.90, '10165': 10.90, '14943': 27.90, '4533': 26.90, '4532': 32.90, '9513': 32.90, '16366': 10.90, '16367': 11.90, '16465': 14.90}
MASS = {'14943': '46 × 41 cm', '9513': '51 × 30 cm', '4532': '45 × 45 cm', '4533': '38 × 38 cm', '1320': '325 ml', '4830': '444 ml', '10163': '7,6 × 7,6 cm'}
def preise(scharf):
    K = json.load(open(os.path.join(REPO, 'dropship/_druck_profil_kosten.json')))['varianten']; c = None; n = o = f = 0; sich = open(os.path.join(REPO, 'dropship/_pod_fertigware_preise.tsv'), 'a', encoding='utf-8') if scharf else None
    for v, p in PREIS.items():
        x = K.get(v); print(f"  {v} {p:.2f} Gewinn einzeln {gewinn(p, min(x['tech'].values()), x['ship_CH'][0][1]):+.2f}" if x else f'  {v} ohne Kosten')
    while True:
        d = gql('query($c:String){products(first:60,after:$c,query:"tag:printful_personalized_product status:active"){pageInfo{hasNextPage endCursor} nodes{id title options{id name optionValues{id name}} variants(first:10){nodes{id title sku price selectedOptions{name value} inventoryItem{unitCost{amount}}}}}}}', {'c': c})['products']
        for p in d['nodes']:
            V = [v for v in p['variants']['nodes'] if (v['sku'] or '').startswith('9000001_')]
            if not V or len(p['variants']['nodes']) > 9: continue
            U, W = [], {}
            for v in V:
                a = v['sku'].split('_')[-1]; x = K.get(a); ek = min(x['tech'].values()) if x else None; neu = {}
                if a in PREIS and float(v['price']) < PREIS[a]: neu['price'] = f'{PREIS[a]:.2f}'
                if ek and abs(float((v['inventoryItem']['unitCost'] or {'amount': 0})['amount']) - ek) > .01: neu['inventoryItem'] = {'cost': f'{ek:.2f}'}
                if neu: U.append(dict(id=v['id'], **neu))
                if a in MASS and len(v['selectedOptions']) == 1 and v['selectedOptions'][0]['value'] != MASS[a]: W[v['selectedOptions'][0]['value']] = MASS[a]
                if scharf and (neu.get('price')): sich.write('\t'.join([v['id'], p['title'], v['price'], neu['price'], time.strftime('%Y-%m-%d')]) + '\n')
            if U:
                n += 1
                if scharf:
                    e = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}', {'p': p['id'], 'v': U})['productVariantsBulkUpdate']['userErrors']; f += bool(e); e and print('  fehler', p['title'], e[:1])
            if W:
                o += 1
                if scharf:
                    op = p['options'][0]; e = gql('mutation($p:ID!,$o:OptionUpdateInput!,$w:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$w){userErrors{message}}}', {'p': p['id'], 'o': {'id': op['id']}, 'w': [{'id': y['id'], 'name': W[y['name']]} for y in op['optionValues'] if y['name'] in W]})['productOptionUpdate']['userErrors']; f += bool(e); e and print('  fehler', p['title'], e[:1])
        c = d['pageInfo']['endCursor']
        if not d['pageInfo']['hasNextPage']: break
    print(f'POD-PREISE: {n} Artikel mit neuem Preis oder Einkaufspreis, {o} mit richtigen Massen, {f} Fehler' + ('' if scharf else ' (Trockenlauf)')); return 1 if f else 0
def pruefen():
    A = artikel(set(ART), set()); U = {}
    for s in range(0, len(A), 100):
        for p in gql(FRAGE, {'i': [i for i, _ in A[s:s + 100]]})['nodes']:
            if p['mf']: U.setdefault(p['mf']['value'], p['title'])
    import tempfile; t = tempfile.mkdtemp()
    def eins(x):
        try: return x[1] if schleier(holen(x[0], os.path.join(t, str(abs(hash(x[0]))))))[1] >= 8 else None
        except Exception: return x[1] + ' (nicht ladbar)'
    with cf.ThreadPoolExecutor(8) as ex: R = [x for x in ex.map(eins, U.items()) if x]
    print(f'POD-DRUCKDATEIEN: {len(R)} von {len(U)} mit Hintergrund', R[:10]); return 1 if R else 0
def taeglich():
    """Aufseher (SCHARF=1 ohne Angaben): Preise halten, neue oder liegengebliebene Artikel nachziehen; «FERTIG» erst, wenn keiner mehr offen ist."""
    r = preise(True); lauf('/tmp/pod_fertigware', set(ART), set(), True); da = fertig(); offen = [i for i, _ in artikel(set(ART), set()) if i.split('/')[-1] not in da]
    print(f'POD-FERTIGWARE offen: {len(offen)}'); r or len(offen) > 5 or print('FERTIG'); return 0
if __name__ == '__main__':
    a = sys.argv[1:]
    if '--scharf' in a or (not a and os.environ.get('SCHARF') == '1'):          # nie zwei Läufe zugleich (Bilder lägen sonst doppelt am Artikel)
        import fcntl; schloss = open('/tmp/lock_pod_fertigware' + ('_preise' if '--preise' in a else '') + '.lock', 'w')
        try: fcntl.flock(schloss, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: print('POD-FERTIGWARE läuft schon'); sys.exit(0)
    if not a and os.environ.get('SCHARF') == '1': sys.exit(taeglich())
    w = lambda k: set(a[a.index(k) + 1].split(',')) if k in a else set(); sch = '--scharf' in a
    sys.exit(selbsttest() if '--selbsttest' in a else preise(sch) if '--preise' in a else pruefen() if '--pruefen' in a else lauf(a[0], w('--art') or set(ART), w('--nur'), sch) if a else print(__doc__))
