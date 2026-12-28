"""Hintergrund wie mit Gouache gemalt: Verlauf, Wolkenbaenke in drei Toenen, Sonne, Bergketten im Dunst. 2304x1296.
  python3 himmel.py <ziel.png>"""
import numpy as np, sys, os
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from folie import kuwahara
B, H = 2304, 1296; R = np.random.default_rng(12)
def rauschen(sx, sy, okt=5, saat=1):
    r = np.random.default_rng(saat); out = np.zeros((H, B), np.float32); a = 1.0; s = 0
    for o in range(okt):
        n = r.random((max(2, int(H/sy*2**o))+2, max(2, int(B/sx*2**o))+2)).astype(np.float32); out += a*np.asarray(Image.fromarray((n*255).astype(np.uint8)).resize((B, H), Image.BICUBIC), np.float32)/255; s += a; a *= .52
    return out/s
def hexf(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
def rampe(t, st):
    out = np.zeros(t.shape+(3,), np.float32); xs = [a for a, _ in st]; cs = np.stack([hexf(c) for _, c in st])
    for k in range(3): out[..., k] = np.interp(t, xs, cs[:, k])
    return out
def bau(ziel, sx=1152, sy=800, sr=250):
    Y, X = np.mgrid[0:H, 0:B].astype(np.float32); hz = 890
    h = rampe(np.clip(Y/hz+(rauschen(900, 500, 3, 4)-.5)*.16, 0, 1.2), [(0, '#241f4e'), (.28, '#4a2f6e'), (.52, '#97406f'), (.74, '#dd6045'), (.92, '#ff9d4a'), (1.05, '#ffc671')])
    d = np.hypot(X-sx, (Y-sy)); h += (np.exp(-(d/520)**1.5)[..., None]*np.array([95, 62, 18], np.float32))
    for lage, (sxw, syw, saat, schw, oben, unten, f_koerper, f_dunkel, f_licht) in enumerate((
        (900, 120, 21, .56, 40, 470, '#5b3473', '#3c2760', '#f08a58'), (620, 70, 33, .57, 380, 760, '#a5486a', '#74366a', '#ffb765'), (520, 40, 47, .60, 640, 880, '#c95750', '#93406a', '#ffd488'))):
        n = rauschen(sxw, syw, 6, saat); band = np.clip((Y-oben)/90, 0, 1)*np.clip((unten-Y)/90, 0, 1); n = n*band+(1-band)*.2
        m = np.clip((n-schw)/.016, 0, 1); licht = np.clip((np.roll(n, -16, 0)-n)/.02+.15, 0, 1)*np.clip(1-(n-schw)/.075, 0, 1); dk = np.clip((n-schw-.055)/.018, 0, 1)
        f = hexf(f_koerper)*(1-dk[..., None])+hexf(f_dunkel)*dk[..., None]; f = f*(1-licht[..., None])+hexf(f_licht)*licht[..., None]; naehe = np.exp(-(d/640)**2)[..., None]; f = f+(naehe*np.array([70, 38, 6], np.float32))
        h = h*(1-m[..., None]*.93)+f*m[..., None]*.93
    s = np.clip((sr-d)/2.2+.5, 0, 1)[..., None]; h = h*(1-s)+(hexf('#fff3c4')*(1-np.clip((Y-sy+sr)/(2*sr), 0, 1)[..., None]*.55)+hexf('#ffc05e')*np.clip((Y-sy+sr)/(2*sr), 0, 1)[..., None]*.55)*s
    n = rauschen(760, 60, 5, 71); str_ = np.clip((n-.575)/.012, 0, 1)*np.clip((Y-sy+40)/80, 0, 1)*np.clip((sr*1.5-d)/40, 0, 1); h = h*(1-str_[..., None]*.85)+hexf('#e9744a')*str_[..., None]*.85   # Wolkenstreifen vor der Sonne
    for basis, amp, saat, farbe, dunst in ((815, 150, 5, '#a04a63', .42), (862, 96, 9, '#6f3560', .30), (905, 60, 15, '#47264e', .16)):
        r = np.random.default_rng(saat); x = np.arange(B); k = np.zeros(B); a = 1.0
        for o in range(7): p = r.random(int(B/620*2**o)+3); k += a*np.interp(x/B*(len(p)-1), np.arange(len(p)), p); a *= .5
        k = basis-amp*(k/k.max()-.45); m = np.clip((Y-k[None])/1.6+.5, 0, 1)[..., None]; tief = np.clip((Y-k[None])/170, 0, 1)[..., None]*dunst*2; f = hexf(farbe)*(1-tief)+hexf('#f08c55')*tief; g = np.exp(-(np.abs(X-sx)/520)**2)[..., None]*.35; f = f*(1-g)+hexf('#ff9f58')*g; h = h*(1-m)+f*m
    boden = np.clip((Y-930)/60, 0, 1)[..., None]; h = h*(1-boden)+rampe(np.clip((Y-930)/366, 0, 1), [(0, '#c7683f'), (.3, '#7a3a44'), (1, '#2a1530')])*boden
    h = np.clip(h, 0, 255); k = kuwahara(h, 5); k = k*.82+h*.18; Image.fromarray(np.clip(k, 0, 255).astype(np.uint8)).save(ziel)
bau(sys.argv[1])
