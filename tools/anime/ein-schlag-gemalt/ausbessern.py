"""Malfehler der Schluesselbilder ausbessern und bewegliche Teile ausschneiden. Eingang: gemalt/*.webp, Ausgang: $ANIME_ORDNER/bilder/*.png
Orte in echten Bildpunkten der Datei. Ein einzelnes Bild: python3 ausbessern.py klinge"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from gemaelde import *
TUSCHE = (28, 17, 22)
HIER = os.path.dirname(os.path.abspath(__file__))
def auf(n): return Image.open(f'{HIER}/gemalt/{n}.webp').convert('RGB')
def ab(im, n): im.save(f'{ORDNER}/bilder/{n}.png', compress_level=1)

def sayo():
    """Lider: offen ist gemalt, halb und zu werden aus Haut und Tusche ergaenzt"""
    o = auf('sayo'); ab(o, 'sayo_offen')
    def haut(im, form, weich=2): return flicken(im, glatt(form), (-6, 128), weich)
    def schatten(im, form): return flicken(im, form, (-58, 62), 1.2)
    def hinten(im, form, wimpern):
        c = np.median(np.asarray(o.crop((1790, 700, 1840, 735))).reshape(-1, 3), axis=0); l = np.median(np.asarray(o.crop((1866, 660, 1876, 672))).reshape(-1, 3), axis=0); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(glatt(form), fill=255)
        k = m.getbbox(); n = np.random.default_rng(4).normal(0, 5, (k[3]-k[1], k[2]-k[0], 1)); im.paste(Image.fromarray(np.clip(c+n, 0, 255).astype(np.uint8)), k[:2], m.crop(k).filter(ImageFilter.GaussianBlur(1.2)))
        if wimpern: im.paste(tuple(int(v) for v in l), (0, 0), ausschnitt(im, [(1868, 594), (1893, 598), (1890, 618), (1883, 650), (1861, 652), (1866, 622)], 3).getchannel('A'))
        return im
    # zu
    z = o.copy(); haut(z, [(1402, 560), (1450, 551), (1520, 549), (1570, 556), (1602, 574), (1600, 616), (1586, 648), (1540, 662), (1470, 660), (1424, 648), (1396, 622), (1388, 590)]); hinten(z, [(1750, 640), (1762, 610), (1790, 592), (1830, 587), (1862, 594), (1868, 612), (1864, 650), (1858, 684), (1820, 692), (1776, 688), (1754, 668)], True)
    schatten(z, [(1360, 560), (1452, 545), (1441, 575), (1434, 604), (1430, 630), (1404, 652), (1385, 672), (1355, 676)])
    strich(z, [(1396, 612), (1424, 632), (1466, 646), (1516, 648), (1560, 637), (1594, 616)], 13, TUSCHE, .12, .3)
    for a, b in (((1406, 618), (1374, 624)), ((1420, 630), (1390, 646)), ((1440, 639), (1418, 660))): strich(z, [a, ((a[0]+b[0])/2, (a[1]+b[1])/2+3), b], 8, TUSCHE, 0, .9)
    strich(z, [(1762, 652), (1786, 668), (1814, 675), (1842, 670), (1866, 654)], 11, TUSCHE, .25, .12)
    for a, b in (((1858, 660), (1884, 668)), ((1846, 668), (1868, 684))): strich(z, [a, ((a[0]+b[0])/2, (a[1]+b[1])/2+2), b], 7, TUSCHE, 0, .9)
    ab(z, 'sayo_zu')
    # halb
    v = o.copy(); haut(v, [(1402, 560), (1450, 551), (1520, 549), (1570, 556), (1602, 574), (1604, 604), (1584, 606), (1540, 603), (1480, 601), (1430, 602), (1392, 604), (1388, 584)], 1); hinten(v, [(1754, 634), (1764, 608), (1790, 592), (1830, 587), (1862, 594), (1870, 612), (1866, 628), (1836, 627), (1800, 629), (1766, 638)], True)
    schatten(v, [(1360, 560), (1452, 545), (1441, 575), (1436, 600), (1392, 606), (1355, 610)])
    strich(v, [(1392, 604), (1430, 600), (1480, 599), (1540, 601), (1582, 611), (1604, 628)], 17, TUSCHE, .1, .4)
    for a, b in (((1404, 604), (1368, 598)), ((1412, 606), (1380, 616))): strich(v, [a, ((a[0]+b[0])/2, (a[1]+b[1])/2+2), b], 9, TUSCHE, 0, .9)
    strich(v, [(1752, 648), (1772, 636), (1802, 629), (1836, 628), (1866, 634), (1884, 644)], 13, TUSCHE, .3, .2)
    ab(v, 'sayo_halb')
def weit():
    im = auf('weit')
    flicken(im, [(668, 662), (711, 662), (711, 742), (668, 742)], (46, -2), 5)                                            # drei fremde Gestalten
    flicken(im, [(1070, 600), (1160, 596), (1160, 640), (1070, 648)], (-92, -20), 4)
    flicken(im, [(1026, 676), (1060, 634), (1112, 622), (1158, 612), (1160, 756), (1026, 756)], (-136, 8), 4)
    zopf(im, 0, 0); ab(im, 'weit')
def zopf(im, dx, dy):
    """Pferdeschwanz weg, in den Nahaufnahmen hat er kurzes Haar"""
    flicken(im, [(x+dx, y+dy) for x, y in ((1423, 350), (1446, 335), (1455, 345), (1479, 345), (1488, 366), (1478, 370), (1505, 375), (1502, 388), (1485, 393), (1496, 420), (1484, 424), (1474, 412), (1467, 402), (1460, 399), (1458, 388), (1442, 385), (1441, 376), (1429, 371))], (74, -8), 1.2, gleich=True)
    strich(im, [(x+dx, y+dy) for x, y in ((1426, 370), (1441, 375), (1443, 385), (1458, 388), (1462, 399), (1470, 407), (1476, 424))], 3.4, TUSCHE, .1, .1, .6)
def lauf_sie():
    """Zweiter Schwertgriff weg, die Scheide ist leer"""
    im = auf('lauf_sie'); a = np.asarray(im).astype(np.float32); q = im.copy(); z = a[690:822, 1344:1360].mean(1, keepdims=True); t = np.linspace(0, 1, 290)[None, :, None]; korn = a[690:822, 1344:1634]; korn = korn-np.asarray(Image.fromarray(korn.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)
    q.paste(Image.fromarray(np.clip(z+korn*.8+t*0, 0, 255).astype(np.uint8)), (1060, 690)); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([(1085, 698), (1346, 694), (1346, 816), (1083, 816), (1086, 786), (1080, 742), (1096, 728), (1097, 712)], fill=255); im.paste(q, (0, 0), m.filter(ImageFilter.GaussianBlur(1.2)))
    flaeche(im, [(1070, 736), (1090, 733), (1099, 738), (1102, 757), (1098, 777), (1090, 783), (1071, 783)], (62, 56, 60), False); flaeche(im, [(1089, 735), (1099, 740), (1102, 757), (1098, 776), (1089, 781), (1085, 758)], (22, 15, 20))
    strich(im, [(1070, 735), (1092, 732), (1101, 742), (1103, 757), (1100, 774), (1091, 784), (1072, 784)], 3.6, TUSCHE, 0, 0); strich(im, [(1070, 736), (1073, 758), (1071, 783)], 3, TUSCHE, 0, 0)
    strich(im, [(1040, 704), (1062, 712), (1086, 711), (1096, 714), (1094, 727), (1072, 736)], 3.4, TUSCHE, .1, .2); ab(im, 'lauf_sie')
def schwarz(a):
    r = a[..., 0]/np.maximum(a[..., 1:].max(-1), .02); m = sanft((r-1.5)/.5)[..., None]; l = a.mean(-1, keepdims=True); return a*(1-m)+m*np.concatenate([l*.52+.03, l*.47+.02, l*.62+.05], -1)
def lauf_er(): im = auf('lauf_er'); faerben(im, [(1005, 730), (1090, 735), (1250, 760), (1804, 860), (1804, 940), (1230, 850), (1060, 835), (1010, 800)], schwarz); ab(im, 'lauf_er')
def klinge():
    """Drei Lagen: Gras, Schwert (gleitet), Scheide mit Hand"""
    im = auf('klinge')
    def wickel(a): l = a.mean(-1, keepdims=True); s = a.max(-1, keepdims=True)-a.min(-1, keepdims=True); m = sanft((l-.36)/.12)*sanft((.30-s)/.08); return a*(1-m)+m*(l**1.5*np.array([.36, .33, .44])+np.array([.02, .015, .035]))
    faerben(im, [(1240, 296), (1300, 288), (1804, 128), (1804, 352), (1330, 520), (1290, 480)], wickel, 1)
    # Schwert auf breiterer Leinwand, der Griff wird nach rechts verlaengert (Muster wiederholt sich alle 95 / -27)
    w = Image.new('RGB', (2200, 1003)); w.paste(im, (0, 0)); st = im.crop((1500, 0, 1804, 1003)); w.paste(st.crop((14, 0, 304, 1003)), (1799, -81)); w.paste(st.crop((14, 0, 304, 1003)), (2084, -162))
    f = [(806, 441), (996, 381), (1008, 372), (1017, 372), (1016, 330), (1026, 280), (1046, 232), (1074, 200), (1106, 185), (1140, 188), (1172, 208), (1202, 244), (1228, 292), (1300, 282), (1420, 254), (1560, 211), (1800, 134), (2198, 16), (2198, 236), (1800, 354), (1600, 413), (1480, 460), (1392, 490), (1322, 522), (1296, 520), (1293, 580), (1284, 634), (1264, 676), (1236, 700), (1200, 709), (1160, 698), (1124, 668), (1094, 622), (1076, 582), (1050, 585), (852, 643)]
    ab(ausschnitt(w, f), 'klinge_schwert')
    h = [(0, 200), (32, 236), (100, 282), (170, 330), (330, 330), (470, 332), (560, 350), (640, 362), (744, 356), (792, 350), (812, 368), (812, 396), (792, 418), (778, 424), (796, 434), (818, 462), (846, 536), (862, 612), (864, 664), (850, 688), (812, 698), (746, 716), (742, 752), (716, 786), (668, 812), (634, 822), (612, 806), (622, 768), (606, 806), (580, 838), (536, 862), (496, 866), (506, 850), (470, 880), (420, 890), (392, 880), (374, 902), (330, 912), (290, 900), (268, 878), (0, 968)]
    ab(ausschnitt(im, h), 'klinge_hand')
    for z, v in (([(1030, 470), (1340, 470), (1340, 730), (1030, 730)], (330, 130)), ([(770, 400), (1100, 330), (1130, 640), (840, 664)], (0, 334)), ([(980, 170), (1330, 170), (1330, 390), (980, 390)], (262, -118)), ([(1180, 300), (1330, 225), (1560, 160), (1810, 70), (1810, 400), (1330, 560), (1180, 570)], (0, 350))): flicken(im, z, v, 14)
    ab(im, 'klinge_gras')
def blatt():
    im = auf('blatt'); w, h = im.size; k = (640, 220, 1180, 780); v = np.asarray(im, dtype=np.float32); a = v[k[1]:k[3], k[0]:k[2]]; s = im.copy(); z = Image.new('L', im.size, 0)
    ImageDraw.Draw(z).polygon([(670, 452), (756, 376), (834, 284), (960, 312), (1036, 240), (1096, 240), (1066, 350), (1138, 446), (1144, 604), (1050, 588), (962, 752), (924, 752), (896, 668), (696, 700)], fill=255); zone = np.asarray(z) > 0
    sonne = (v[..., 0] > 243) & (v[..., 1] > 196) & (v[..., 2] > 112) & ~(np.asarray(z.filter(ImageFilter.MaxFilter(41))) > 0); sonne[:150] = False; sonne[770:] = False; sonne[:, :520] = False; sonne[:, 1290:] = False
    verlauf(s, z.filter(ImageFilter.MaxFilter(21)), sonne, weich=16); ab(s, 'blatt_himmel')
    g = np.asarray(s, dtype=np.float32)[k[1]:k[3], k[0]:k[2]]; al = (np.clip((np.abs(a-g).max(-1)-26)/76, 0, 1)*zone[k[1]:k[3], k[0]:k[2]])[..., None]; f = np.clip((a-(1-al)*g)/np.maximum(al, .3), 0, 255); ab(Image.fromarray(np.concatenate([f, al*255], -1).astype(np.uint8), 'RGBA'), 'blatt')
HUT = [(587, -4), (471, 95), (366, 190), (300, 253), (252, 288), (184, 361), (152, 388), (129, 406), (125, 430), (138, 453), (174, 471), (233, 482), (302, 490), (378, 496), (392, 489), (402, 473), (423, 466), (431, 473), (438, 490), (465, 497), (547, 494), (628, 487), (698, 480), (791, 470), (884, 459), (988, 445), (1081, 424), (1163, 406), (1256, 384), (1349, 363), (1430, 338), (1512, 308), (1541, 294), (1628, 268), (1698, 236), (1750, 206), (1780, 176), (1784, 151), (1776, 128), (1752, 116), (1738, 107), (1674, 76), (1605, 44), (1547, 14), (1510, -4)]
def hut():
    """Hut aus der Nahaufnahme, Spitze oben ergaenzt, an einer schraegen Linie geteilt"""
    im = auf('hut_zu'); w, h = im.size; o = 300; g = Image.new('RGB', (w, h+o)); g.paste(im, (0, o)); a = np.asarray(im); sp = np.zeros((o, w, 3), np.uint8); xs = np.arange(w)
    for y in range(1, o+1):                                                                                           # Kegel nach oben spiegeln, zur Spitze (913, -289) hin schmaler
        f = max(.02, (289-y)/(289+y)); q = np.clip(913+(xs-913)/f, 0, w-1).astype(int); sp[o-y] = a[y, q]
    g.paste(Image.fromarray(sp), (0, 0)); form = [(x, y+o) for x, y in HUT if y > 0]; l = [(x, y) for x, y in HUT[:12] if y > 0][:9]; re = [(x, y) for x, y in HUT[::-1] if y > 0][:12]
    kante = lambda q: [(913+(x-913)*(289-y)/(289+y), o-y) for x, y in q if y < 283]; links, rechts = [(587, o)]+kante(l), [(1508, o)]+kante(re); form = links[::-1]+form+rechts; g2 = ausschnitt(g, form)
    for p in (links, rechts): strich(g2, p, 7, TUSCHE+(255,), 0, 0)
    schnitt = [(1150, -20), (1010, 330), (846, 620), (700, 830)]; rand = glatt(schnitt, 14, False); halb = Image.new('L', g.size, 0); ImageDraw.Draw(halb).polygon(rand+[(0, 1200), (0, -20)], fill=255); al = g2.getchannel('A')
    riemen = Image.new('L', g.size, 0); ImageDraw.Draw(riemen).polygon([(x, y+o) for x, y in ((808, 708), (822, 712), (845, 728), (868, 726), (890, 718), (915, 722), (945, 716), (1005, 692), (1070, 662), (1130, 628), (1150, 600), (1148, 580), (1160, 572), (1165, 400), (1198, 398), (1196, 575), (1212, 565), (1235, 528), (1250, 532), (1225, 580), (1188, 612), (1170, 650), (1135, 690), (1095, 722), (1062, 748), (1055, 742), (1090, 712), (1125, 680), (1145, 648), (1140, 640), (1075, 676), (1012, 708), (955, 734), (925, 738), (890, 736), (868, 744), (845, 752), (828, 748), (812, 726))], fill=255)
    for n, m in (('hut_links', halb), ('hut_rechts', ImageOps.invert(halb))):
        t = g2.copy(); strich(t, schnitt, 9, (247, 222, 160, 255), 0, 0); strich(t, [(x+(-7 if n == 'hut_links' else 7), y) for x, y in schnitt], 3, TUSCHE+(255,), 0, 0); v = ImageChops.multiply(al, m); t.putalpha(v if n == 'hut_links' else ImageChops.lighter(v, ImageChops.subtract(riemen.filter(ImageFilter.GaussianBlur(.7)), al))); ab(t, n)
    ab(im, 'hut_zu'); a = np.asarray(im).astype(np.float32); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([(852, 656), (846, 676), (770, 708), (660, 768), (622, 800), (600, 905), (470, 1010), (380, 1010), (380, 930), (470, 800), (600, 770), (700, 722), (800, 672)], fill=255)
    al = np.clip((212-a[..., 0])/26, 0, 1)*(np.asarray(m)/255); al[:, 838:] *= .0; ab(Image.fromarray(np.concatenate([a, al[..., None]*255], -1).astype(np.uint8), 'RGBA').crop((370, 640, 860, 1011)), 'halm')
SCHWEBER = [(226, 452, 318, 566), (312, 570, 362, 672), (958, 566, 1032, 656), (1482, 602, 1566, 688), (640, 360, 716, 390), (836, 552, 894, 594), (1748, 530, 1780, 564)]        # im Bildraum
def danach():
    im = auf('danach'); w = np.asarray(im.crop((1281, 457, 1299, 484))).reshape(-1, 3); haut = tuple(int(v) for v in np.percentile(w, 62, axis=0)); flaeche(im, [(1280, 455), (1290, 457), (1296, 462), (1299, 474), (1298, 484), (1290, 485), (1281, 484)], haut); strich(im, [(1279, 448), (1281, 466), (1279, 486)], 2.6, TUSCHE, .1, .1); teile = []
    for q, k in enumerate(SCHWEBER):
        x0, y0, x1, y1 = [int(v) for v in ((k[0]-960)/1.0682+899, k[1]/1.0682, (k[2]-960)/1.0682+899, k[3]/1.0682)]; c = im.crop((x0, y0, x1, y1)); a = np.asarray(c).astype(np.float32); u = np.asarray(c.filter(ImageFilter.MedianFilter(15))).astype(np.float32); al = np.clip((np.abs(a-u).max(-1)-22)/40, 0, 1)
        m = Image.new('L', im.size, 0); m.paste(Image.fromarray((al*255).astype(np.uint8)), (x0, y0)); ab(Image.fromarray(np.concatenate([a, al[..., None]*255], -1).astype(np.uint8), 'RGBA'), f'schweber{q}'); teile.append(m)
    for m in teile: fuellen(im, m.point(lambda v: 255 if v > 24 else 0).filter(ImageFilter.MaxFilter(9)), 2)
    ab(im, 'danach')
def ende():
    """Der kleine Mann traegt keinen Hut mehr, die Haelften liegen im Gras"""
    im = auf('ende'); flicken(im, [(554, 306), (556, 290), (597, 254), (607, 254), (656, 270), (656, 284), (632, 297), (600, 300), (588, 306)], (-96, 0), 1.6, gleich=True); haar = (22, 19, 34)
    flaeche(im, [(593, 303), (590, 291), (592, 280), (600, 284), (604, 300)], (150, 108, 92)); flaeche(im, [(597, 288), (591, 280), (593, 270), (601, 262), (612, 259), (624, 261), (632, 268), (636, 279), (635, 291), (630, 302), (615, 306), (603, 304), (602, 294)], haar)
    for p, b in (([(603, 264), (594, 263), (588, 268)], 5), ([(598, 268), (590, 273), (587, 281)], 6), ([(622, 262), (630, 259), (638, 262)], 5), ([(631, 268), (639, 271), (643, 279)], 6), ([(634, 280), (640, 288), (641, 297)], 7), ([(631, 290), (636, 300), (635, 308)], 7), ([(622, 298), (625, 307), (622, 313)], 7), ([(612, 300), (613, 308), (609, 313)], 6)): strich(im, p, b, haar, 0, .8)
    for p in ([(606, 266), (602, 275), (603, 286)], [(616, 264), (615, 276), (618, 290)], [(626, 268), (628, 280), (626, 292)]): strich(im, p, 2.2, (62, 54, 84), .4, .5)
    strich(im, [(593, 281), (590, 291), (593, 303)], 2, TUSCHE, .1, .1); ab(im, 'ende')
def schlag():
    """Mit und ohne Lichtbogen, gespiegelt: sie kommt von links"""
    im = auf('schlag'); a = np.asarray(im).astype(int); w, h = im.size; m = np.zeros((h, w), bool); oben = a.min(-1) > 222; oben[:, :540] = False; oben[175:474, 872:] = False; oben[474:, 1040:] = False; oben[540:] = False; oben[430:474, 700:1040] |= a[430:474, 700:1040].min(-1) > 190; m |= oben
    ring = (a.min(-1) > 172) & (a.mean(-1) > 205); ring[:455] = False; ring[:, 880:1215] &= np.arange(h)[:, None] > 640; ring[455:530, 540:900] = False; gross = Image.fromarray((oben*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(39)); klein = Image.fromarray((ring*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))
    schutz = ImageDraw.Draw(gross); schutz.polygon([(884, 262), (930, 240), (985, 200), (1215, 175), (1215, 760), (900, 700), (955, 470), (1030, 448), (1000, 440), (920, 430), (918, 350), (890, 300)], fill=0); leer = im.copy(); fuellen(leer, gross, 4); fuellen(leer, klein, 3); yy, xx = np.mgrid[0:h, 0:w]; innen = (xx-690)**2+(yy-438)**2 < 362**2; f = a.astype(np.float32); sonne = innen & (f[..., 0] > 243) & (f[..., 1] > 176) & (f[..., 2] > 88) & (f[..., 2] < 200) & (np.asarray(gross.filter(ImageFilter.MaxFilter(25))) == 0); sonne[470:] = False
    zone = np.asarray(gross).copy(); zone[~innen] = 0; zone[486:] = 0; verlauf(leer, Image.fromarray(zone), sonne, weich=7)
    ab(ImageOps.mirror(im), 'schlag'); ab(ImageOps.mirror(leer), 'schlag_leer')
def laeufer():
    """Laufende Figuren vom Streifenhintergrund trennen, dazu die Streifen als endlose Bahn"""
    for n, dunkel, saat in (('lauf_sie', 112, [(20, 20), (900, 20), (1780, 20), (1780, 500), (1780, 980), (1500, 700), (200, 420), (300, 700), (60, 900), (20, 480), (560, 180)]), ('lauf_er', 112, [(20, 20), (900, 20), (1780, 20), (60, 500), (100, 980), (20, 800), (1780, 700), (1300, 60)])):
        im = Image.open(f'{ORDNER}/bilder/{n}.png').convert('RGB'); hi = fluten(im, saat, dunkel)
        if n == 'lauf_er':                                                                                             # dunkle Streifen, die wie Tusche aussehen: Zonen ohne Figur (Bildraum)
            z = Image.new('L', im.size, 0)
            for f in ([(0, 0), (1920, 0), (1920, 400), (1870, 300), (1840, 250), (1610, 245), (1590, 168), (1470, 162), (1340, 210), (1300, 160), (1230, 170), (1130, 250), (1100, 156), (880, 84), (620, 68), (550, 110), (340, 420), (320, 445), (0, 445)], [(1690, 1090), (1600, 985), (1560, 925), (1930, 1012), (1930, 1090)], [(1550, 850), (1745, 700), (1765, 625), (1930, 545), (1930, 955), (1560, 880)], [(-5, 950), (440, 960), (505, 1002), (560, 990), (870, 1012), (815, 1090), (-5, 1090)]): ImageDraw.Draw(z).polygon([((x-960)/1.0682+902, y/1.0682) for x, y in f], fill=255)
            hi |= (np.asarray(z) > 0) & (np.asarray(im).max(-1) > 90)
        ab(figur(im, hi, kern=(900, 600) if n == 'lauf_sie' else (1000, 640)), n+'_figur'); a = np.asarray(im, dtype=np.float32); g = np.random.default_rng(7); w, h = im.size
        b = np.zeros((h, 2400, 3), np.float32); zeilen = [np.nonzero(hi[y])[0] for y in range(h)]
        for y in range(h):                                                                                             # jede Zeile: echte Farben der Zeile, waagrecht gestreckt
            q = zeilen[y] if len(zeilen[y]) > 60 else zeilen[min(range(h), key=lambda k: abs(k-y) if len(zeilen[k]) > 60 else 1e9)]; b[y] = a[y if len(zeilen[y]) > 60 else 0, q].mean(0)
        k = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)); d = ImageDraw.Draw(k, 'RGBA')
        for _ in range(420):
            y, x, l, dick = g.integers(0, h), g.integers(-500, 2400), g.integers(180, 1300), float(g.choice([1.5, 2, 3, 4, 7, 12])); c = tuple(int(v) for v in np.clip(b[min(h-1, max(0, y+g.integers(-70, 70))), 0]*g.uniform(.86, 1.22), 0, 255))
            for o in (0, -2400, 2400): d.polygon([(x+o, y), (x+o+l*.2, y-dick/2), (x+o+l*.8, y-dick/2), (x+o+l, y), (x+o+l*.8, y+dick/2), (x+o+l*.2, y+dick/2)], fill=c+(150,))
        ab(k, n+'_bahn')
def sprung():
    """Springerin freistellen, Himmel dahinter ergaenzen (Sonne als Verlauf, Rest aus der Umgebung)"""
    im = auf('sprung'); w, h = im.size; hi = fluten(im, [(10, 10), (600, 10), (900, 10), (1360, 10), (300, 300), (1000, 300), (20, 600), (700, 700), (610, 560), (500, 120), (693, 640), (520, 500), (652, 130), (642, 165), (730, 186), (729, 172)], 128); s = im.copy(); v = np.asarray(im, dtype=np.float32)
    z = Image.new('L', im.size, 0); ImageDraw.Draw(z).polygon([(560, -5), (740, -5), (930, 40), (930, 180), (830, 230), (800, 360), (910, 560), (900, 580), (830, 620), (750, 680), (690, 740), (620, 740), (530, 660), (525, 560), (600, 400), (540, 200), (600, 90)], fill=255); hi |= np.asarray(z) == 0; f = figur(im, hi, kern=(690, 430)); o = 280; g = Image.new('RGBA', (w, h+o), (60, 50, 60, 0)); g.paste(f, (0, o)); k = [(671.5, 300), (671, 120), (672, 60), (676, 18), (684.5, 62), (685, 120), (684.5, 300)]
    flaeche(g, k, (222, 220, 226, 255), False); flaeche(g, [(679.5, 300), (679.5, 120), (679, 60), (677, 26), (684.5, 62), (685, 120), (684.5, 300)], (150, 146, 164, 255), False)
    for q in ([(671.5, 302), (671, 120), (672, 60), (676, 18)], [(676, 18), (684.5, 62), (685, 120), (684.5, 302)]): strich(g, q, 3, TUSCHE+(255,), 0, 0)
    ab(g, 'sprung_figur')
    m = f.getchannel('A').point(lambda q: 255 if q > 20 else 0).filter(ImageFilter.MaxFilter(33)); weg = np.asarray(m) > 0; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot(xx-684, yy-440); innen = r < 370; sonne = innen & ~weg & (v[..., 0] > 246) & (v[..., 1] > 188) & (v[..., 2] > 96); sonne[725:] = False
    P = verlauf_feld(im, sonne); R_ = P.copy(); offen = np.asarray(m.filter(ImageFilter.MaxFilter(19))) > 0                                # aussen: Schein um die Sonne ist rund, also aus gleichem Abstand holen
    for grad in (38, 52, 66):
        a = math.radians(grad)*np.where(xx < 684, -1, 1); qx = np.rint(684+(xx-684)*np.cos(a)-(yy-440)*np.sin(a)).astype(int); qy = np.rint(440+(xx-684)*np.sin(a)+(yy-440)*np.cos(a)).astype(int); ok = offen & (yy < 300) & (qx >= 0) & (qx < w) & (qy >= 0) & (qy < h); ok[ok] = ~weg[qy[ok], qx[ok]]; R_[ok] = v[qy[ok], qx[ok]]; offen &= ~ok
    t = (sanft((r-336)/18)*(yy < 300))[..., None]; nahtlos(s, m, P*(1-t)+R_*t); ab(s, 'sprung_himmel'); ab(im, 'sprung')
def rest():
    for n in ('hut_auf', 'ruhig', 'hieb'): ab(auf(n), n)
if __name__ == '__main__':
    os.makedirs(f'{ORDNER}/bilder', exist_ok=True); alle = dict(sayo=sayo, weit=weit, lauf_sie=lauf_sie, lauf_er=lauf_er, klinge=klinge, blatt=blatt, hut=hut, danach=danach, ende=ende, schlag=schlag, sprung=sprung, rest=rest)
    from multiprocessing import Pool
    n = [x for x in sys.argv[1:] if x != 'laeufer'] if sys.argv[1:] else list(alle)
    with Pool(4) as p:
        for q in [p.apply_async(alle[x]) for x in n]: q.get()
    if not sys.argv[1:] or 'laeufer' in sys.argv: laeufer()
    print('fertig:', ', '.join(n))
