"""Schneidetisch fuer Anime: Kamera, Regen, Linien, Einschlagbild, Licht und Korn. Baustein fuer Filme aus fertigen Zeichnungen.
Zeichnungen stehen auf Zweiern und Dreiern oder als Standbild; Kamera, Regen und Bildwackeln laufen auf Einsern oder Zweiern."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance, ImageOps
FPS = 24; B, H = 1280, 720; SS = 1.5
def laden(pfad):
    im = Image.open(pfad).convert('RGB').resize((int(B*SS), int(H*SS)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(1.6, 70, 2))
def weich(t): return t*t*(3-2*t)
def kamera(im, x=0.5, y=0.5, z=1.0, dx=0.0, dy=0.0, dreh=0.0):
    """Ausschnitt: Mitte x,y (0..1), Zoom z, Versatz in Bildpunkten, Drehung in Grad."""
    bw, bh = im.size; s = bw/B/z; w = math.radians(dreh); c, si = math.cos(w)*s, math.sin(w)*s
    hw, hh = bw/z/2, bh/z/2; cx = min(max(x*bw, hw), bw-hw); cy = min(max(y*bh, hh), bh-hh)
    mx, my = B/2+dx, H/2+dy
    return im.transform((B, H), Image.AFFINE, (c, -si, cx-c*mx+si*my, si, c, cy-si*mx-c*my), Image.BICUBIC)
def regen(n, staerke, neigung=-0.24, saat=0):
    """Regen als eigene Ebene, neue Lage bei jedem Zweier, drei Tiefen."""
    r = random.Random(9000+n//2*7+saat); l = Image.new('L', (B, H), 0)
    for zahl, lang, dick, hell, unsch in ((150, 34, 1, 70, 0), (70, 78, 1, 110, 0), (14, 210, 3, 85, 1.6)):
        e = Image.new('L', (B, H), 0); d = ImageDraw.Draw(e)
        for _ in range(int(zahl*staerke)):
            x, y = r.uniform(-80, B+160), r.uniform(-120, H); q = lang*r.uniform(0.7, 1.3)
            d.line((x, y, x+neigung*q, y+q), fill=int(hell*r.uniform(0.6, 1)), width=dick)
        l = ImageChops.lighter(l, e.filter(ImageFilter.GaussianBlur(unsch)) if unsch else e)
    return l
def linien(n, winkel, zahl, farbe=255, saat=0, frei=None):
    """Geschwindigkeitslinien (Ryusen) in einer Richtung, jedes Bild neu."""
    r = random.Random(500+n*13+saat); l = Image.new('L', (B, H), 0); d = ImageDraw.Draw(l); w = math.radians(winkel); cx, sx = math.cos(w), math.sin(w)
    for _ in range(zahl):
        x, y = r.uniform(-200, B), r.uniform(-60, H+60); q = r.uniform(180, 760); k = r.choice((1, 1, 2, 2, 3, 5))
        if frei and abs(y-frei[1]*H) < frei[2]*H and x < frei[0]*B+200 and r.random() < 0.8: continue
        d.polygon([(x, y), (x+cx*q*0.5, y+sx*q*0.5-k/2), (x+cx*q, y+sx*q), (x+cx*q*0.5, y+sx*q*0.5+k/2)], fill=int(farbe*r.uniform(0.35, 1)))
    return l
def strahlen(n, x, y, innen=0.34, zahl=84, breite=1.0, saat=0):
    """Konzentrationslinien (Shuchusen): Keile von aussen auf den Treffpunkt, neue Zeichnung bei jedem Zweier."""
    r = random.Random(70+n//2*11+saat); l = Image.new('L', (B, H), 0); d = ImageDraw.Draw(l); cx, cy = x*B, y*H
    for i in range(zahl):
        a = (i+r.uniform(-0.45, 0.45))/zahl*2*math.pi; b = r.uniform(0.004, 0.022)*breite; i0 = innen*H*r.uniform(0.75, 1.7)
        d.polygon([(cx+math.cos(a)*i0, cy+math.sin(a)*i0*0.8), (cx+math.cos(a-b)*1700, cy+math.sin(a-b)*1700), (cx+math.cos(a+b)*1700, cy+math.sin(a+b)*1700)], fill=255)
    return l
def glanz(im, staerke=0.35, ab=150, radius=13):
    """Durchlicht (Tokako): nur helle Stellen strahlen aus."""
    g = im.resize((B//2, H//2), Image.BILINEAR); m = ImageOps.grayscale(g).point(lambda v: 0 if v < ab else min(255, int((v-ab)*255/(255-ab))))
    s = Image.composite(g, Image.new('RGB', g.size), m).filter(ImageFilter.GaussianBlur(radius/2)).resize((B, H), Image.BILINEAR)
    return ImageChops.screen(im, s.point(lambda v: int(v*staerke)))
def _rand():
    k = Image.new('L', (B//8, H//8)); p = k.load()
    for y in range(H//8):
        for x in range(B//8):
            q = math.hypot((x-B/16)/(B/16), (y-H/16)/(H/16)); p[x, y] = int(255*(1-0.34*max(0, q-0.62)**1.4))
    return k.resize((B, H), Image.BICUBIC)
_R = None
def rand(im):
    global _R
    if _R is None: _R = Image.merge('RGB', (_rand(),)*3)
    return ImageChops.multiply(im, _R)
def korn(im, n, menge=7):
    r = random.Random(n//2); g = Image.effect_noise((B//1, H//1), menge*2.2); ox, oy = r.randrange(B), r.randrange(H)
    g = ImageChops.offset(g, ox, oy); return Image.blend(im, ImageChops.overlay(im, Image.merge('RGB', (g,)*3)), 0.5)
def ton2(im, schwelle=92, umkehr=False, dunkel=(6, 8, 18), hell=(246, 250, 255), kante=True):
    """Einschlagbild: Zeichnung auf zwei Toene, harte Kante."""
    g = ImageOps.autocontrast(ImageOps.grayscale(im).filter(ImageFilter.MedianFilter(5)), cutoff=1); t = g.point(lambda v: 255 if v > schwelle else 0)
    if kante:
        k = g.filter(ImageFilter.GaussianBlur(1.2)).filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 26 else 0).filter(ImageFilter.MaxFilter(3))
        t = ImageChops.difference(t, k)
    t = t.filter(ImageFilter.MedianFilter(3))
    if umkehr: t = ImageOps.invert(t)
    return Image.composite(Image.new('RGB', im.size, hell), Image.new('RGB', im.size, dunkel), t)
def licht(x, y, radius, farbe, kraft):
    k = Image.new('L', (B//8, H//8)); p = k.load()
    for j in range(H//8):
        for i in range(B//8):
            q = math.hypot(i*8-x*B, j*8-y*H)/(radius*H); p[i, j] = int(255*kraft*max(0, 1-q)**2)
    k = k.resize((B, H), Image.BICUBIC); return Image.composite(Image.new('RGB', (B, H), farbe), Image.new('RGB', (B, H)), k)
def ebene(im, maske, farbe=(214, 232, 255), kraft=1.0):
    return Image.composite(Image.new('RGB', (B, H), farbe), im, maske.point(lambda v: int(v*kraft)))
