"""«Ein Schlag»: eigene kurze Anime-Szene, ganz aus Code. Befehle stehen in ../szene.py; Ton: python3 ton.py ton.wav"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from szene import *
E = [('01 Abend', 96), ('02 Wanderer', 60), ('03 Sayo', 60), ('04 Klinge', 34), ('05 Blatt', 64), ('06 Augen', 12), ('07 Sprung', 10), ('08 Schlag', 13), ('09 Stille', 82), ('10 Hut', 86), ('11 Scheide', 32), ('12 Ende', 104)]
START, GANZ = zeiten(E)
def bild(n):
    c = max(k for k, s in enumerate(START) if s <= n); i = n-START[c]; l = E[c][1]; w = i//3 % 8; t = i/l
    if c == 0:   # langsame Fahrt hinein, Gras vorn schneller
        g, v = totale(i, w, (f'sa_{w}', f'wa_{w}'), 1.0+.055*weich(t), .5, .485+.02*weich(t)); g = staub(g, n, 46, 2, .9, .52); auf(g, v); g = nachher(g, n, .42)
        return Image.blend(Image.new('RGB', g.size, (18, 8, 24)), g, weich((i+1)/16)) if i < 16 else g
    if c == 1:   # Hut tief, dann gibt er den Blick frei
        g = nah_hg(.60, .50, 1.18); k = 1.02+.035*t
        if i < 33: f, dy = f'hut0_{w}', 0
        elif i < 35: f, dy = f'hut0_{w}', -34
        else: f, dy = f'hut1_{w}', max(0, 8-(i-35)*4)
        auf(g, blick(F(f), .5, .5, k, 0, dy)); g = schein(g, 'links', lambda x, y: .42*max(0, 1-math.hypot(x*1.1, (y-.55)*1.2)/.8)**1.6, (255, 150, 70)); return nachher(staub(g, n, 26, 5, .8), n)
    if c == 2:   # Augen zu, ein Zwischenbild, offen
        g = nah_hg(.40, .50, 1.18); k = 1.0+.05*weich(t); f = f'auge0_{w}' if i < 27 else 'auge1_0' if i < 30 else f'auge2_{w}'
        auf(g, blick(F(f), .5, .5, k)); g = schein(g, 'rechts', lambda x, y: .40*max(0, 1-math.hypot((1-x)*1.1, (y-.5)*1.2)/.8)**1.6, (255, 150, 70)); return nachher(staub(g, n, 26, 9, .8), n)
    if c in (3, 10):   # Daumen schiebt die Klinge frei; am Ende dieselben Folien rueckwaerts
        f = ('hand_0' if i < 14 else 'hand_1' if i < 16 else 'hand_2') if c == 3 else ('hand_2' if i < 9 else 'hand_1' if i < 11 else 'hand_0'); r = random.Random(n); a = 5*math.exp(-(i-(16 if c == 3 else 11))/2) if i >= (16 if c == 3 else 11) else 0
        g = nah_hg(.46, .56, 1.3); auf(g, blick(F(f), .5, .5, 1.03+.02*t, r.choice((-1, 1))*a, r.choice((-1, 1))*a)); g = schein(g, 'rechts', lambda x, y: .40*max(0, 1-math.hypot((1-x)*1.1, (y-.5)*1.2)/.8)**1.6, (255, 150, 70))
        return nachher(g, n, .5 if c == 3 and 16 <= i < 22 else .3)
    if c == 4:   # Wind weg, ein Blatt faellt
        k = min(2, i//3); g, v = totale(i, 0, (f'sa_h{k}', f'wa_h{k}'), 1.16, .5, .515, still=True, halb=i < 5); q = i/3; y = 150+(i//3*3)*11.0; x = 1010+92*math.sin(q*.55); auf(g, v); frei(g, F(f'blatt_{int(q*.8)%8}'), x, y, .24, 18*math.cos(q*.55)); return nachher(g, n, .42)
    if c == 5:   # zwei Augenpaare, oben und unten
        g = Image.new('RGB', (B, H), (8, 4, 12)); a = nah_hg(.6, .5, 1.3); auf(a, blick(F('hut1_0'), .43, .565, 1.75)); b = nah_hg(.4, .5, 1.3); auf(b, blick(F('auge2_3'), .555, .515, 1.45)); k = i*1.6
        g.paste(a.crop((0, 360, B, 720)), (int(-k), 130)); g.paste(b.crop((0, 360, B, 720)), (int(k), 590)); d = ImageDraw.Draw(g); d.rectangle((0, 490, B, 590), fill=(8, 4, 12)); return nachher(g, n, .2)
    if c == 6:   # beide gleichzeitig, Diagonale
        a = linien(n, 150, False, ((44, 22, 60), (120, 60, 110), (255, 150, 90), (255, 214, 160), (30, 14, 44)), 1); auf(a, blick(F(f'spr_w{i//2%2}'), .5, .5, 1.0, 150-i*44, -215)); b = linien(n, 150, True, ((60, 22, 52), (190, 70, 80), (255, 170, 90), (255, 226, 170), (36, 12, 40)), 2); auf(b, blick(F(f'spr_s{i//2%2}'), .5, .5, 1.0, -170+i*46, 210))
        m = Image.new('L', (B, H), 0); ImageDraw.Draw(m).polygon([(0, 620), (B, 470), (B, H), (0, H)], fill=255); g = Image.composite(b, a, m); ImageDraw.Draw(g).polygon([(0, 612), (B, 462), (B, 478), (0, 628)], fill=(255, 248, 230)); return nachher(g, n, .3)
    if c == 7:   # der Schlag: ein einziges Einschlagbild, danach Stillstand
        def paar(farbe, g):
            for f, x in (('sn_2', .600), ('wn_2', .450)): auf(g, ton(blick(F(f), x, .695, 1.85), farbe))
            return g
        if i < 2: g = Image.new('RGB', (B, H), (4, 3, 8)); auf(g, F('sichel_0')); return g
        if i < 5: g = Image.new('RGB', (B, H), (4, 3, 8)); auf(g, F('sichel_1')); return g
        if i < 7: g = paar((8, 5, 14), strahlen(n, .5, .55, .34, 90, (8, 5, 14), Image.new('RGB', (B, H), (252, 250, 244)))); auf(g, ton(F('sichel_0'), (8, 5, 14))); return g
        if i < 9: g = paar((252, 250, 244), strahlen(n, .5, .55, .34, 90, (252, 250, 244), Image.new('RGB', (B, H), (8, 5, 14)))); auf(g, F('sichel_0')); return g
        if i < 11: g = paar((10, 4, 12), Image.new('RGB', (B, H), (186, 28, 40))); auf(g, F('sichel_2')); return g
        return Image.new('RGB', (B, H), (255, 252, 244))
    if c == 8:   # vollkommen still, dann loesen sich die Grasspitzen und der Wind kommt zurueck
        still = i < 44; k = 'h%d' % (0 if i < 12 else 1 if i < 16 else 2 if i < 40 else 1 if i < 44 else 0) if 8 <= i < 48 else ('2' if i < 8 else str(w)); g, v = totale(i, w, (f'sn_{k}', f'wn_{k}'), 1.05-.02*weich(t), .5, .50, still=still, halb=44 <= i < 50); auf(g, v)
        if i < 8: g = Image.blend(Image.new('RGB', g.size, (255, 250, 236)), g, auslauf((i+1)/8, 2))
        if i >= 38: g = spitzen(g, i-38, 46, 3)
        return nachher(g, n, .42)
    if c == 9:   # der Hut: Strich, Halt, zwei Haelften
        g = nah_hg(.60, .50, 1.18); k = 1.02+.02*t; auf(g, blick(F(f'hut2_{w}'), .5, .5, k))
        if i < 66:
            s = max(0, i-30)//2*2; p = s*s*1.55; u = 3.6*s
            for h, r in ((0, -1), (1, 1)): auf(g, blick(F(f'halb_{h}'), .5, .5, k, r*u*2.2, p, r*s*1.0))
            if i < 14: d = Image.new('RGBA', (B, H)); auf(g, blick(F('naht'), .5, .5, k))
        g = schein(g, 'links', lambda x, y: .42*max(0, 1-math.hypot(x*1.1, (y-.55)*1.2)/.8)**1.6, (255, 150, 70)); return nachher(staub(g, n, 26, 5, .8), n)
    g, v = totale(i, w, (f'se_{w}', f'we_{w}'), 1.10-.10*weich(t*1.1), .5, .505-.02*weich(t)); auf(g, v); g = spitzen(g, i+44, 34, 8); g = nachher(staub(g, n, 34, 2, .9, .52), n, .42)
    return Image.blend(g, Image.new('RGB', g.size, (12, 5, 18)), weich((i-l+20)/17)) if i > l-20 else g
def spitzen(g, i, zahl, saat):
    r = random.Random(saat); j = i//2*2
    for k in range(zahl):
        x, d, v, h, q, s = r.uniform(.02, 1.05), r.uniform(0, 10), r.uniform(3, 9), r.uniform(8, 22), r.randrange(8), r.uniform(.07, .20); u = j-d
        if u <= 0: continue
        X = x*B-v*u-.05*u*u*.6; Y = 850+90*r.random()-h*18*auslauf(u/34, 2)+.10*max(0, u-26)**1.7+10*math.sin(u*.3+k)
        if -60 < X < B+60: frei(g, F(f'spitze_{(q+int(u/4))%8}'), X, Y, s*1.5)
    return g
def liste():
    """Alle Folien: Name, Zeichenfunktion, Regler. W = Phase des Winds (acht Zeichnungen, auf Dreiern), WIND = Staerke fuer Haar und Stoff, STILL = Gras steht"""
    G = dict(b=2304, h=1296); L = []; neu = lambda n, f, p, **k: L.append(dict(n=n, f=f, p=p, **k))
    for w in range(8):
        W = dict(W=w/8)
        for l in (1, 2, 3): neu(f'gras{l}_{w}', 'gras', l, fenster=W, **G)
        for n, f, p, s in (('sa', 'sayoweit', 0, [560, 1070, 400]), ('wa', 'wandererweit', 0, [1740, 1070, 430]), ('sn', 'sayoweit', 1, [1600, 1090, 420]), ('wn', 'wandererweit', 2, [760, 1070, 430]), ('se', 'sayoweit', 0, [1640, 1080, 410])): neu(f'{n}_{w}', f, p, setze=s, fenster=W, **G)
        neu(f'we_{w}', 'wandererweit', 1, setze=[740, 1056, 480], fenster=dict(OHNEHUT=True, **W), **G)
        for n, f, p in (('auge0', 'sayo', 0), ('auge2', 'sayo', 2), ('hut0', 'hut', 0), ('hut1', 'hut', 1), ('hut2', 'hut', 2)): neu(f'{n}_{w}', f, p, fenster=W)
        neu(f'blatt_{w}', 'blatt', w); neu(f'spitze_{w}', 'spitze', w)
    for l in (1, 2, 3): neu(f'gras{l}_still', 'gras', l, fenster=dict(W=.2, STILL=1), **G); neu(f'gras{l}_halb', 'gras', l, fenster=dict(W=.2, STILL=.5), **G)
    for k, v in enumerate((.6, .25, 0)):
        for n, f, p, s in (('sa', 'sayoweit', 0, [560, 1070, 400]), ('wa', 'wandererweit', 0, [1740, 1070, 430]), ('sn', 'sayoweit', 1, [1600, 1090, 420]), ('wn', 'wandererweit', 2, [760, 1070, 430])): neu(f'{n}_h{k}', f, p, setze=s, fenster=dict(W=.25, WIND=v), **G)
    neu('auge1_0', 'sayo', 1, fenster=dict(W=.4))
    for i, p in enumerate((0, .35, 1)): neu(f'hand_{i}', 'hand', p)
    for i in (0, 1): neu(f'spr_s{i}', 'sprung_sayo', i); neu(f'spr_w{i}', 'sprung_wanderer', i); neu(f'halb_{i}', 'huthaelfte', i)
    for i in range(3): neu(f'sichel_{i}', 'sichel', i)
    return L
def naht():
    x = Image.open(f'{ORDNER}/bilder/halb_0.png').convert('RGBA').crop((985, 0, 1000, 1080)); o = Image.new('RGBA', (1920, 1080)); o.paste(x.transpose(Image.FLIP_LEFT_RIGHT), (999, 0)); o.save(f'{ORDNER}/bilder/naht.png')   # deckt die Schnittlinie zu, solange der Hut noch ganz ist
if __name__ == '__main__': lauf(os.path.dirname(os.path.abspath(__file__)), E, bild, liste, ('sayo.js', 'weit.js', 'nah.js', 'aktion.js'), naht)
