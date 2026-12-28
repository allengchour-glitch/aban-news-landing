"""Bild 2 vorbereiten: Fleck am Hals weg, Haut kuehler, Lider halb und zu, Laterne als Lichtteil. Orte in echten Bildpunkten der Datei (1664 x 936)
Eingang: $ANIME_ORDNER/roh/bild-02.png (liegt im Drive des Besitzers, nie im Repo), Ausgang: $ANIME_ORDNER/bilder/*.png, Kontrolle: lider.jpg"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from gemaelde import *
TUSCHE = (24, 20, 22)
os.makedirs(f'{ORDNER}/bilder', exist_ok=True)
def ab(im, n): im.save(f'{ORDNER}/bilder/{n}.png', compress_level=1)
im = Image.open(f'{ORDNER}/roh/bild-02.png').convert('RGB')
# 1. Oranger Fleck am Hals: Farbe auf den Halsschatten daneben bringen, Korn bleibt
a = np.asarray(im, dtype=np.float32); quelle = a[695:715, 952:966].reshape(-1, 3).mean(0); ziel = a[672:690, 985:1010].reshape(-1, 3).mean(0); print('Fleck', quelle.round(), '-> Schatten', ziel.round())
m = np.zeros(a.shape[:2], bool); m[655:740, 925:1002] = (a[655:740, 925:1002, 0]-a[655:740, 925:1002, 2] > 52) & (a[655:740, 925:1002, 0] > 104); m = Image.fromarray((m*255).astype(np.uint8)); form = Image.new('L', im.size, 0); ImageDraw.Draw(form).polygon([(928, 668), (938, 662), (968, 668), (1002, 702), (970, 736), (950, 736), (946, 712)], fill=255); m = ImageChops.multiply(m, form).filter(ImageFilter.MaxFilter(5)); m = ImageChops.multiply(m, Image.fromarray(((a.max(-1) > 62)*255).astype(np.uint8)))
korn = np.random.default_rng(5).normal(128, 40, a.shape[:2]).clip(0, 255).astype(np.uint8); korn = (np.asarray(Image.fromarray(korn).filter(ImageFilter.GaussianBlur(.7)), dtype=np.float32)-128)[..., None]*.22
im.paste(Image.fromarray(np.clip(ziel+korn, 0, 255).astype(np.uint8)), (0, 0), m.filter(ImageFilter.GaussianBlur(.8)))
strich(im, [(933, 666), (943, 687), (951, 709), (956, 731)], 3.0, TUSCHE, .1, .1)
# 2. Haut im Mondlicht: weniger Orange, etwas mehr Violett. Nur Hautfarben im Gesicht, Hals und Ohr
haut = Image.new('L', im.size, 0); ImageDraw.Draw(haut).polygon([(640, 250), (700, 170), (900, 110), (1040, 200), (1100, 290), (1215, 300), (1215, 470), (1160, 480), (1228, 614), (1130, 634), (1060, 666), (1000, 716), (962, 742), (930, 740), (860, 700), (700, 500), (655, 380)], fill=255)
a = np.asarray(im, dtype=np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = np.clip((r-b-18)/22, 0, 1)*np.clip((r-78)/30, 0, 1)*(np.asarray(haut, dtype=np.float32)/255)
for form in ([(744, 372), (764, 366), (782, 374), (784, 392), (768, 404), (752, 398)], [(953, 312), (978, 304), (998, 312), (999, 334), (984, 350), (964, 348), (953, 332)]): m = m*(1-np.asarray(_m := (lambda f: (lambda k: (ImageDraw.Draw(k).polygon(f, fill=255), k)[1])(Image.new('L', im.size, 0)))(form), dtype=np.float32)/255)
m = np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)), dtype=np.float32)[..., None]/255
kuehl = a*np.array([.915, .945, 1.115]); im = Image.fromarray(np.clip(a*(1-m)+kuehl*m, 0, 255).astype(np.uint8)); ab(im, 's2_offen')
# 3. Lider
RECHTS = [(884, 342), (889, 322), (904, 306), (935, 296), (958, 289), (1000, 289), (1011, 297), (1012, 314), (1008, 330), (1006, 345), (993, 357), (960, 363), (915, 372), (891, 364)]
LINKS = [(703, 396), (703, 380), (716, 365), (735, 356), (760, 353), (781, 361), (793, 378), (789, 400), (770, 409), (740, 421), (722, 423), (707, 413)]
def zu(v):
    flicken(v, glatt(RECHTS), (-24, 84), 1.6, gleich=True); flicken(v, glatt(LINKS), (190, 92), 1.6, gleich=True)
    flicken(v, [(1007, 299), (1023, 302), (1022, 317), (1014, 327), (1005, 322)], (-2, 42), 1.2, gleich=True); flicken(v, [(877, 334), (884, 314), (905, 299), (927, 296), (931, 307), (905, 319), (891, 336)], (-20, 96), 1.6, gleich=True)
    strich(v, [(886, 349), (906, 362), (940, 366), (975, 360), (1008, 342)], 7.6, TUSCHE, .3, .3)
    for p, q in (((1000, 348), (1021, 350)), ((990, 355), (1008, 364)), ((978, 360), (992, 371))): strich(v, [p, ((p[0]+q[0])/2, (p[1]+q[1])/2+2), q], 5, TUSCHE, 0, .9)
    strich(v, [(898, 336), (922, 328), (955, 327), (984, 330)], 2.2, (92, 66, 70), .4, .5)                                                     # Lidfalte
    strich(v, [(700, 394), (716, 407), (742, 412), (768, 405), (788, 391)], 7, TUSCHE, .2, .35)
    for p, q in (((708, 402), (694, 411)), ((718, 408), (706, 419))): strich(v, [p, ((p[0]+q[0])/2, (p[1]+q[1])/2+1), q], 4.4, TUSCHE, 0, .9)
    return v
def halb(v):
    flicken(v, glatt([(884, 342), (889, 322), (904, 306), (935, 296), (958, 289), (1000, 289), (1011, 297), (1012, 314), (1007, 331), (975, 335), (930, 339), (893, 347)]), (-24, 84), 1.2, gleich=True)
    flicken(v, glatt([(703, 396), (703, 380), (716, 365), (735, 356), (760, 353), (781, 361), (793, 378), (788, 388), (760, 389), (730, 393), (708, 399)]), (190, 92), 1.2, gleich=True)
    strich(v, [(886, 350), (903, 340), (935, 335), (975, 332), (1010, 326)], 9.5, TUSCHE, .2, .25); strich(v, [(1002, 328), (1014, 325), (1023, 320)], 5, TUSCHE, 0, .9)
    strich(v, [(700, 397), (716, 392), (742, 388), (768, 386), (790, 388)], 8.5, TUSCHE, .2, .35)
    return v
ab(zu(im.copy()), 's2_zu'); ab(halb(im.copy()), 's2_halb')
# 4. Laterne als reines Licht ausheben (Unterschied zum Nebel daneben)
q = a[628:744, 226:316].copy(); rand = np.concatenate([q[:, :8].reshape(-1, 3), q[:, -8:].reshape(-1, 3)]).mean(0); l = np.clip(q-rand-6, 0, 255); yy, xx = np.mgrid[0:q.shape[0], 0:q.shape[1]]; f = np.clip(1-np.hypot((xx-45)/40, (yy-55)/50), 0, 1)**.6; Image.fromarray(np.clip(l*f[..., None], 0, 255).astype(np.uint8)).save(f'{ORDNER}/bilder/laterne.png')
# Kontrolle
def k(x0, y0, x1, y1, w): return [G_(n).crop((x0, y0, x1, y1)).resize((w, round(w*(y1-y0)/(x1-x0))), Image.LANCZOS) for n in ('s2_offen', 's2_halb', 's2_zu')]
G_ = lambda n: Image.open(f'{ORDNER}/bilder/{n}.png')
t = k(640, 240, 1100, 740, 760); s = Image.new('RGB', (760*3, t[0].size[1])); [s.paste(x, (760*i, 0)) for i, x in enumerate(t)]; s.save(f'{ORDNER}/lider.jpg', quality=92)
