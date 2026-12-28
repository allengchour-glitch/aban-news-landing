"""Gemalte Schluesselbilder beleben: Wind in Haar, Stoff und Gras, Tiefe bei Kamerafahrten, Ausschneiden, Ausbessern, Schlagbilder.

Alle Orte stehen im Bildraum 1920 x 1080, gleich wie gross das Gemaelde wirklich ist. Kamera, Tiefe und Wind werden zu EINEM Netz verrechnet,
das Gemaelde wird also nur einmal umgerechnet und bleibt scharf. Grosses Beispiel: ein-schlag-gemalt/film.py"""
import math, os
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps
B, H, ZELLE = 1920, 1080, 30
ORDNER = os.environ.get('ANIME_ORDNER', '')
GX, GY = np.meshgrid(np.linspace(0, B, B//ZELLE+1), np.linspace(0, H, H//ZELLE+1))
def sanft(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)

@lru_cache(24)
def G(name): im = Image.open(f'{ORDNER}/bilder/{name}.png'); return im if im.mode in ('RGB', 'RGBA') else im.convert('RGBA' if 'A' in im.mode else 'RGB')

# --- Bewegung: jede Funktion liefert fuer die Netzpunkte (x, y) und die Windphase k (0..1) eine Verschiebung in Bildpunkten
def wedel(wurzel, spitze, breite, hub, phase=0.0, welle=.75, ab=.06):
    """Straehne, Band oder Stoffzipfel: an der Wurzel fest, zur Spitze hin schwingt es wie eine laufende Welle"""
    (ax, ay), (bx, by) = wurzel, spitze; l = math.hypot(bx-ax, by-ay); ux, uy = (bx-ax)/l, (by-ay)/l
    def f(x, y, k):
        s = ((x-ax)*ux+(y-ay)*uy)/l; d = np.abs(-(x-ax)*uy+(y-ay)*ux); g = np.clip((s-ab)/(1-ab), 0, 1.2)**1.3
        a = hub*g*(1-sanft((s-1.08)/.4))*np.exp(-1.2*(d/(breite*(.7+.5*np.clip(s, 0, 1))))**2)*np.sin(2*math.pi*(k-s*welle)+phase); return -uy*a, ux*a
    return f
def wiese(oben, unten, hub_fern, hub_nah, laenge=520, frei=None):
    """Grasfeld: Boeen laufen durch, vorne staerker als hinten. frei: Maske, die nicht mitschwingt (Figuren)"""
    def f(x, y, k):
        t = np.clip((y-oben)/(unten-oben), 0, 1); a = (hub_fern+(hub_nah-hub_fern)*t)*sanft((y-oben+26)/40)
        w = np.sin(2*math.pi*(k+x/laenge+t*.7))*.62+np.sin(2*math.pi*(2*k+x/(laenge*.37)-t*1.9))*.25+np.sin(2*math.pi*(k-x/(laenge*2.3)))*.35
        if frei is not None: a = a*(1-lies(frei, x, y))
        return a*w, np.abs(a*w)*-.12
    return f
def maske(formen, weich=18, name=None):
    """Weiche Maske aus Vielecken im Bildraum, als Feld in Viertelgroesse"""
    m = Image.new('L', (B//4, H//4), 0); d = ImageDraw.Draw(m)
    for f in formen: d.polygon([(x/4, y/4) for x, y in f], fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(weich/4)), dtype=np.float32)/255
def lies(m, x, y): return m[np.clip(y/4, 0, H//4-1).astype(int), np.clip(x/4, 0, B//4-1).astype(int)]

def netz(im, qx, qy, groesse=(B, H), ref=None):
    """Bild so umrechnen, dass der Netzpunkt (GX, GY) den Ort (qx, qy) des Bildraums zeigt. ref = Groesse des Gemaeldes, wenn die Folie breiter ist"""
    w, h = im.size; rw, rh = ref or im.size; s = max(B/rw, H/rh); u = np.clip((qx-B/2)/s+rw/2, 0, w-1); v = np.clip((qy-H/2)/s+rh/2, 0, h-1); m = []
    for j in range(u.shape[0]-1):
        for i in range(u.shape[1]-1):
            m.append(((i*ZELLE, j*ZELLE, (i+1)*ZELLE, (j+1)*ZELLE), (u[j, i], v[j, i], u[j+1, i], v[j+1, i], u[j+1, i+1], v[j+1, i+1], u[j, i+1], v[j, i+1])))
    return im.transform(groesse, Image.MESH, m, Image.BICUBIC)
def kamera(x=B/2, y=H/2, z=1.0, dreh=0.0, tiefe=None, zug=0.0, schub=(0, 0), wackel=(0, 0)):
    """Netzpunkte -> Orte im Gemaelde. x, y = Bildmitte, z = Zoom, tiefe = Maske (1 = nah), zug = wie viel staerker Nahes zoomt, schub = zusaetzliche Verschiebung des Nahen"""
    w = math.radians(dreh); px, py = GX-B/2-wackel[0], GY-H/2-wackel[1]; px, py = px*math.cos(w)+py*math.sin(w), -px*math.sin(w)+py*math.cos(w)
    if tiefe is None: return x+px/z, y+py/z
    d = lies(tiefe, x+px/z, y+py/z); zz = z*(1+zug*d); return x+px/zz-schub[0]*d, y+py/zz-schub[1]*d
def festhalten(winde, m):
    """Wind ausserhalb der Maske m wirken lassen. Fuer Gesichter immer noetig: sonst schwimmen Braue, Auge und Narbe mit den Haaren mit"""
    def fest(w):
        def f(x, y, k): a, b = w(x, y, k); q = 1-np.clip(lies(m, x, y)*1.25, 0, 1); return a*q, b*q
        return f
    return tuple(fest(w) for w in winde)
def messen(winde, punkte):
    """Groesste Wanderung einzelner Punkte ueber alle acht Windphasen, in Bildpunkten. Augen, Brauen, Mund: unter 0,5"""
    e = {}
    for n, (x, y) in punkte.items(): d = np.array([[sum(float(np.ravel(f(np.array([[float(x)]]), np.array([[float(y)]]), k/8)[i])[0]) for f in winde) for i in (0, 1)] for k in range(8)]); e[n] = round(float(np.hypot(*(d.max(0)-d.min(0)))), 1)
    return e
def ort(punkt, kam): """Punkt des Gemaeldes -> Punkt auf dem Bildschirm bei dieser Kamera (Woerterbuch mit x, y, z)"""; return (punkt[0]-kam['x'])*kam['z']+B/2, (punkt[1]-kam['y'])*kam['z']+H/2
def heben(m, dx, dy): return lambda x, y, k: (-dx*lies(m, x, y), -dy*lies(m, x, y))          # Bereich einer Maske verschieben (Kopf nickt)
def zeige(name, k=0.0, wind=(), staerke=1.0, ref=None, **kam):
    """Ein Gemaelde mit Kamera und Wind rendern. name: Datei in bilder/ oder fertiges Bild"""
    im = G(name) if isinstance(name, str) else name; qx, qy = kamera(**kam); dx = dy = 0
    for f in wind: a, b = f(qx, qy, k); dx = dx+a; dy = dy+b
    return netz(im, qx+dx*staerke, qy+dy*staerke, ref=ref)
def lege(g, name, x, y, gr=1.0, dreh=0.0, anker=(.5, .5), hell=1.0, deckung=1.0, stauch=1.0):
    """Ausgeschnittenes Teil (RGBA) frei auflegen: x, y = Ort des Ankers, gr = Groesse, stauch = Breite beim Drehen im Raum"""
    im = G(name) if isinstance(name, str) else name; w, h = im.size; a = math.radians(dreh); c, s = math.cos(a), math.sin(a); ax, ay = anker[0]*w, anker[1]*h; sx, sy = gr*stauch, gr
    r = math.hypot(w*abs(sx), h*sy)+4; x0, y0, x1, y1 = [int(q) for q in (max(0, x-r), max(0, y-r), min(B, x+r), min(H, y+r))]
    if x1 <= x0 or y1 <= y0 or abs(sx) < .02: return g
    # Ziel -> Quelle
    k = im.transform((x1-x0, y1-y0), Image.AFFINE, (c/sx, s/sx, ax-(c*(x-x0)+s*(y-y0))/sx, -s/sy, c/sy, ay-(-s*(x-x0)+c*(y-y0))/sy), Image.BICUBIC); al = k.getchannel('A')
    if deckung < 1: al = al.point(lambda v: int(v*deckung))
    k = k.convert('RGB'); g.paste(k if hell == 1 else k.point(lambda v: min(255, int(v*hell))), (x0, y0), al); return g

# --- einmalige Arbeit am Gemaelde, Orte in echten Bildpunkten der Datei
def ausschnitt(im, form, rand=1.3):
    """Vieleck mit glatter Kante ausschneiden -> RGBA in voller Groesse"""
    w, h = im.size; m = Image.new('L', (w*2, h*2), 0); ImageDraw.Draw(m).polygon([(x*2, y*2) for x, y in form], fill=255); m = m.resize((w, h), Image.BOX).filter(ImageFilter.GaussianBlur(rand/2)); r = im.convert('RGB').convert('RGBA'); r.putalpha(m); return r
def glatt(punkte, n=10, zu=True):
    """Weiche Kurve durch Punkte (Catmull-Rom)"""
    p = list(punkte); r = []; m = len(p)
    for i in range(m if zu else m-1):
        a, b, c, d = (p[(i+j) % m] if zu else p[min(m-1, max(0, i+j))] for j in (-1, 0, 1, 2))
        for q in range(n):
            t = q/n; r.append(tuple(.5*(2*b[e]+(c[e]-a[e])*t+(2*a[e]-5*b[e]+4*c[e]-d[e])*t*t+(3*b[e]-a[e]-3*c[e]+d[e])*t**3) for e in (0, 1)))
    return r if zu else r+[p[-1]]
def flicken(im, ziel, versatz, weich=8, spiegel=False, gleich=False):
    """Stelle mit einem Stueck von anderswo uebermalen. ziel = Vieleck, versatz = (dx, dy) zur Quelle, gleich = Farbe an die Umgebung angleichen"""
    x0, y0 = [int(min(p[i] for p in ziel)-weich*3) for i in (0, 1)]; x1, y1 = [int(max(p[i] for p in ziel)+weich*3) for i in (0, 1)]; dx, dy = versatz
    q = im.crop((x0+dx, y0+dy, x1+dx, y1+dy)); q = ImageOps.mirror(q) if spiegel else q
    m = Image.new('L', q.size, 0); ImageDraw.Draw(m).polygon([(x-x0, y-y0) for x, y in ziel], fill=255)
    if gleich:
        r = (np.asarray(m.filter(ImageFilter.MaxFilter(13))) > 0) & (np.asarray(m.filter(ImageFilter.MaxFilter(5))) == 0); z = np.asarray(im.crop((x0, y0, x1, y1)).convert('RGB'), dtype=np.float32); v = np.asarray(q.convert('RGB'), dtype=np.float32); q = Image.fromarray(np.clip(v+np.median((z-v)[r], axis=0), 0, 255).astype(np.uint8))
    im.paste(q, (x0, y0), m.filter(ImageFilter.GaussianBlur(weich))); return im
def _breite(g, frei):
    """Vom Startfeld g aus alles Zusammenhaengende in frei fuellen"""
    def zug(g, frei):                                                                          # entlang der Zeilen bis zur naechsten Linie weiterlaufen
        i = np.arange(g.shape[1])[None]; for_ = lambda q, f: f & (np.maximum.accumulate(np.where(q, i, -1), 1) > np.maximum.accumulate(np.where(f, -1, i), 1)); g = g | for_(g, frei); return g | for_(g[:, ::-1], frei[:, ::-1])[:, ::-1]
    n = -1
    while g.sum() != n: n = g.sum(); g = zug(g, frei); g = zug(g.T, frei.T).T
    return g
def fluten(im, saat, schwelle=118, dicht=1, sperre=()):
    """Hintergrund vom Rand her fluten, Tuschelinien und Dunkles halten auf -> Feld True = Hintergrund. sperre: Linien [(x, y), ...], die Luecken im Umriss schliessen"""
    a = np.asarray(im.convert('RGB')).max(-1); t = Image.fromarray(((a < schwelle)*255).astype(np.uint8)); d = ImageDraw.Draw(t)
    for l in sperre: d.line(l, fill=255, width=3)
    fest = np.asarray(t) > 0; frei = ~(np.asarray(t.filter(ImageFilter.MaxFilter(2*dicht+1)) if dicht else t) > 0); g = np.zeros_like(frei)
    for x, y in saat: g[y, x] = frei[y, x]
    g = _breite(g, frei)
    for _ in range(dicht): g = (np.asarray(Image.fromarray((g*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0) & ~fest
    return g
def figur(im, hinten, rand=.8, kern=None):
    """Figur aus dem gefluteten Hintergrund heben -> RGBA. kern = Punkt in der Figur: alles, was nicht mit ihm zusammenhaengt, faellt weg"""
    if kern: g = np.zeros_like(hinten); g[kern[1], kern[0]] = True; hinten = ~_breite(g, ~hinten)
    m = Image.fromarray((~hinten*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3)); m = ImageChops.lighter(m, Image.fromarray(((~hinten)*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))); r = im.convert('RGBA'); r.putalpha(m.filter(ImageFilter.GaussianBlur(rand))); return r
def verlauf_feld(im, quelle, grad=(2, 3)):
    """Glatter Farbverlauf ueber das ganze Bild, angepasst an die Punkte aus quelle (Feld True/False)"""
    w, h = im.size; a = np.asarray(im.convert('RGB'), dtype=np.float32); y, x = np.nonzero(quelle); n = np.linspace(0, len(y)-1, 20000).astype(int); y, x = y[n], x[n]
    f = lambda x, y: np.stack([(x/w)**i*(y/h)**j for i in range(grad[0]+1) for j in range(grad[1]+1)], -1); c = np.linalg.lstsq(f(x, y), a[y, x], rcond=None)[0]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); return (f(xx, yy) @ c).astype(np.float32)
def verlauf(im, m, quelle, grad=(2, 3), weich=5):
    """Maske m mit einem glatten Farbverlauf fuellen: fuer Sonne und klaren Himmel"""
    v = verlauf_feld(im, quelle, grad)+np.random.default_rng(1).normal(0, 2.2, im.size[::-1])[..., None]; im.paste(Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)), (0, 0), m.filter(ImageFilter.GaussianBlur(weich))); return im
def _ueber(im, punkte, farbe, ss=4):
    x0, y0 = [math.floor(min(p[i] for p in punkte))-3 for i in (0, 1)]; x1, y1 = [math.ceil(max(p[i] for p in punkte))+3 for i in (0, 1)]
    m = Image.new('L', ((x1-x0)*ss, (y1-y0)*ss), 0); ImageDraw.Draw(m).polygon([((x-x0)*ss, (y-y0)*ss) for x, y in punkte], fill=255); im.paste(farbe, (x0, y0), m.resize((x1-x0, y1-y0), Image.BOX)); return im
def flaeche(im, punkte, farbe, rund=True): return _ueber(im, glatt(punkte) if rund else punkte, farbe)
def strich(im, punkte, breite, farbe=(26, 16, 28), an=.35, ab=.35, duenn=.12):
    """Tuschestrich mit Druck: duenn anfangen, dick, duenn enden"""
    p = glatt(punkte, zu=False); n = len(p)-1; l, r = [], []
    for i, (x, y) in enumerate(p):
        t = i/n; dx, dy = p[min(n, i+1)][0]-p[max(0, i-1)][0], p[min(n, i+1)][1]-p[max(0, i-1)][1]; q = math.hypot(dx, dy) or 1
        w = breite/2*max(duenn, min(1, t/an if an else 1, (1-t)/ab if ab else 1)**.7); l.append((x-dy/q*w, y+dx/q*w)); r.append((x+dy/q*w, y-dx/q*w))
    return _ueber(im, l+r[::-1], farbe)
def ziehen(a, u):
    """Unbekannte Punkte (u = True) eines Feldes glatt aus den bekannten ergaenzen, grob nach fein"""
    g = (~u).astype(np.float32); ff, gg, ebenen = a*g[..., None], g, []
    while min(gg.shape) > 4:
        ebenen.append((ff, gg)); hh, ww = [n+n % 2 for n in gg.shape]; ff = np.pad(ff, ((0, hh-ff.shape[0]), (0, ww-ff.shape[1]), (0, 0)), 'edge'); gg = np.pad(gg, ((0, hh-gg.shape[0]), (0, ww-gg.shape[1])), 'edge')
        ff = (ff[::2, ::2]+ff[1::2, ::2]+ff[::2, 1::2]+ff[1::2, 1::2])/4; gg = (gg[::2, ::2]+gg[1::2, ::2]+gg[::2, 1::2]+gg[1::2, 1::2])/4
    v = ff/np.maximum(gg, 1e-4)[..., None]
    for ff, gg in reversed(ebenen):
        hh, ww = gg.shape; gross = np.stack([np.asarray(Image.fromarray(v[..., c]).resize((ww, hh), Image.BICUBIC)) for c in range(3)], -1); v = np.where(gg[..., None] > .999, ff, ff+(1-gg[..., None])*gross)
    return v
def _maske(im, form):
    if isinstance(form, Image.Image): return form
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([tuple(p) for p in form], fill=255); return m
def fuellen(im, form, weich=3):
    """Kleine Stelle glatt aus dem Rand heraus fuellen. form = Vieleck oder Maske (Bild, 255 = fuellen)"""
    w, h = im.size; m = _maske(im, form); x0, y0, x1, y1 = m.getbbox(); r = 60; k = (max(0, x0-r), max(0, y0-r), min(w, x1+r), min(h, y1+r)); a = np.asarray(im.crop(k).convert('RGB'), dtype=np.float32); u = np.asarray(m.crop(k).filter(ImageFilter.MaxFilter(5))) > 0
    kk = Image.fromarray(u.astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(weich)); im.paste(Image.fromarray(np.clip(ziehen(a, u), 0, 255).astype(np.uint8)), k[:2], kk); return im
def nahtlos(im, m, feld, weich=3, korn=2.0):
    """Vorschlag (Feld in Bildgroesse, auch im Ring um die Maske gueltig) einsetzen und am Rand farblich angleichen: keine sichtbare Naht"""
    a = np.asarray(im.convert('RGB'), dtype=np.float32); ring = (np.asarray(m.filter(ImageFilter.MaxFilter(15))) > 0) & ~(np.asarray(m.filter(ImageFilter.MaxFilter(3))) > 0); d = ziehen(a-feld, ~ring); v = feld+d+np.random.default_rng(1).normal(0, korn, ring.shape)[..., None]; im.paste(Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)), (0, 0), m.filter(ImageFilter.GaussianBlur(weich))); return im
def faerben(im, form, f, weich=2):
    """Farben in einem Vieleck umrechnen: f bekommt ein Feld (h, w, 3) mit 0..1 und gibt es veraendert zurueck"""
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([tuple(p) for p in form], fill=255); k = m.getbbox(); k = (max(0, k[0]-8), max(0, k[1]-8), min(im.size[0], k[2]+8), min(im.size[1], k[3]+8))
    a = np.asarray(im.crop(k).convert('RGB'), dtype=np.float32)/255; im.paste(Image.fromarray((np.clip(f(a), 0, 1)*255).astype(np.uint8)), k[:2], m.crop(k).filter(ImageFilter.GaussianBlur(weich))); return im
def raster(im, k, ziel, gr=1.0, schritt=50):
    """Ausschnitt mit Massgitter zum Ablesen von Orten speichern"""
    q = im.convert('RGB').crop(k); q = q.resize((int(q.size[0]*gr), int(q.size[1]*gr)), Image.LANCZOS); d = ImageDraw.Draw(q)
    for x in range((k[0]//schritt+1)*schritt, k[2], schritt): d.line([((x-k[0])*gr, 0), ((x-k[0])*gr, q.size[1])], fill=(0, 255, 255), width=1); d.text(((x-k[0])*gr+2, 1), str(x), fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
    for y in range((k[1]//schritt+1)*schritt, k[3], schritt): d.line([(0, (y-k[1])*gr), (q.size[0], (y-k[1])*gr)], fill=(0, 255, 255), width=1); d.text((2, (y-k[1])*gr+1), str(y), fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
    q.save(ziel, quality=92)

# --- Schlagbilder und Licht
def stempel(g, schwelle, dunkel, hell, mitte=None, schwelle2=None):
    """Bild auf zwei oder drei flache Farben reduzieren (Impact Frame)"""
    l = ImageOps.grayscale(g).filter(ImageFilter.GaussianBlur(1.6)); r = Image.new('RGB', g.size, dunkel)
    if mitte is not None: r.paste(mitte, (0, 0), l.point(lambda v: max(0, min(255, (v-schwelle2)*24+128))))
    r.paste(hell, (0, 0), l.point(lambda v: max(0, min(255, (v-schwelle)*24+128)))); return r
@lru_cache(64)
def _kreis(x, y, r): yy, xx = np.mgrid[0:H//6, 0:B//6]; return Image.fromarray((255*np.clip(1-np.hypot(xx*6-x, yy*6-y)/r, 0, 1)**2).astype(np.uint8)).resize((B, H), Image.BICUBIC)
def glut(g, x, y, r, farbe, st=1.0): return ImageChops.screen(g, Image.composite(Image.new('RGB', (B, H), farbe), Image.new('RGB', (B, H)), _kreis(int(x), int(y), int(r)).point(lambda v: int(v*st))))
def funkel(g, x, y, gr, dreh=.3, farbe=(255, 250, 235), st=1.0):
    """Vierstrahliger Lichtblitz auf Stahl"""
    r = int(gr)+8; l = Image.new('L', (2*r, 2*r), 0); d = ImageDraw.Draw(l)
    for i in range(4):
        a = dreh+i*math.pi/2; q = gr*(1 if i % 2 == 0 else .55); b = gr*.035+1.2; d.polygon([(r+math.cos(a)*q, r+math.sin(a)*q), (r-math.sin(a)*b, r+math.cos(a)*b), (r+math.sin(a)*b, r-math.cos(a)*b)], fill=255)
    d.ellipse((r-gr*.1, r-gr*.1, r+gr*.1, r+gr*.1), fill=255); l = ImageChops.lighter(l, l.filter(ImageFilter.GaussianBlur(gr*.05+1)).point(lambda v: min(255, int(v*1.5)))).point(lambda v: int(v*st)); g.paste(Image.new('RGB', l.size, farbe), (int(x)-r, int(y)-r), l); return g
def zusatz(g, licht, staerke=1.0): return ImageChops.screen(g, licht if staerke == 1 else licht.point(lambda v: int(v*staerke)))
def scharf(g, menge=70): return g.filter(ImageFilter.UnsharpMask(1.4, menge, 2))
