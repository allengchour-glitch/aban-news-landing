"""Korrektur der Gesichter (wie die Animationsleitung): Iris und Pupille von Hand in die Folie setzen. Nur auf dem Augenweiss.
A: je Zeichnung (x, y, halbe Breite, halbe Hoehe, Farbe) im Raster 1920x1080; Lage am vergroesserten Ausschnitt ablesen."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
O = (214, 122, 30); V = (134, 78, 196)   # Held: Bernstein, Gegner: Violett
A = {295: [(764, 469, 10, 14, O), (1229, 511, 10, 13, V)], 301: [(736, 413, 11, 15, O), (1212, 441, 13, 17, V)], 309: [(707, 427, 9, 13, O), (1264, 495, 11, 15, V)],
     312: [(661, 437, 9, 14, O), (1375, 562, 11, 15, V)], 319: [(671, 433, 9, 14, O), (1428, 560, 11, 15, V)], 84: [(923, 407, 9, 11, V)], 299: [(853, 399, 9, 13, O)]}
def augen(k, im):
    if k not in A: return im
    im = im.copy()
    for x, y, rx, ry, f in A[k]:
        s = 6; w, h = 80, 80; box = (x-40, y-40, x+40, y+40); st = im.crop(box); g = np.asarray(st.convert('L'), np.float32)
        weiss = Image.fromarray(((g > 128)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7))
        l = Image.new('RGB', (w*s, h*s)); m = Image.new('L', (w*s, h*s), 0); d = ImageDraw.Draw(l); e = ImageDraw.Draw(m); c = 40*s
        dunkel = tuple(int(v*.42) for v in f); q = lambda a, b, dx=0, dy=0: (c+(dx-a)*s, c+(dy-b)*s, c+(dx+a)*s, c+(dy+b)*s)
        e.ellipse(q(rx, ry), fill=255); d.rectangle((0, 0, w*s, h*s), fill=dunkel); d.ellipse(q(rx-1.6, ry-1.8, 0, 1.2), fill=f); d.rectangle((0, 0, w*s, c-ry*s*.35), fill=dunkel); d.ellipse(q(rx*.40, ry*.46), fill=(12, 10, 20))
        l, m = l.resize((w, h), Image.LANCZOS), m.resize((w, h), Image.LANCZOS); m = Image.fromarray((np.asarray(m, np.float32)*np.asarray(weiss, np.float32)/255).astype(np.uint8))
        st = Image.composite(l, st, m); d2 = Image.new('L', (w*s, h*s), 0); ImageDraw.Draw(d2).ellipse(q(rx*.24, ry*.22, -rx*.35, -ry*.45), fill=255); d2 = d2.resize((w, h), Image.LANCZOS)
        im.paste(Image.composite(Image.new('RGB', (w, h), (255, 255, 255)), st, d2), box[:2])
    return im
