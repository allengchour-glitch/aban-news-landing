"""Räume als Luftkörper: jeder Raum ist ein geschlossener Körper, alle werden verschmolzen, danach zeigt die Haut nach innen."""
from teile import *

class Luft:
    def __init__(s): s.k = []; s.raeume = []

    def _ring(s, name, ringe, ms, st_an, st_zu, M=None, glatt=True):
        """Geschlossener Schlauch aus Ringen (gegen den Uhrzeigersinn gesehen gegen die Laufrichtung), Enden zu."""
        N = Netz(name); n = len(ringe[0][1]); um = [0.0]; P0 = ringe[0][1]
        for i in range(n): a, b = P0[i], P0[(i + 1) % n]; um.append(um[-1] + math.dist(a, b))
        for (la, A), (lb, B) in zip(ringe, ringe[1:]):
            for j in range(n):
                k = (j + 1) % n; st = ms[j]
                if st in BODEN: uv = [(A[j][0], la), (B[j][0], lb), (B[k][0], lb), (A[k][0], la)]
                else: uv = [(la, um[j]), (lb, um[j]), (lb, um[j + 1]), (la, um[j + 1])]
                N.flaeche([(A[j][0], la, A[j][1]), (B[j][0], lb, B[j][1]), (B[k][0], lb, B[k][1]), (A[k][0], la, A[k][1])], st, uv, glatt)
        for (l, R), st, um_ in ((ringe[0], st_an, 0), (ringe[-1], st_zu, 1)):
            P = [(x, l, z) for x, z in R]; N.flaeche(P if not um_ else list(reversed(P)), st, [(p[0], p[2]) for p in (P if not um_ else reversed(P))])
        o = N.fertig(); o.name = name
        if M is not None: o.data.transform(M); o.data.update()
        s.k.append(o); return o

    def gewoelbe(s, name, mitte, von, bis, halb, kaempfer, stich, achse='y', wand='beton', sockel='farbe', decke='decke', boden='boden', stirn='beton', band=True, teil=1.6, n=14):
        """Tonnengewölbe längs y (oder x). mitte = Querlage der Achse."""
        B = bogen(halb, kaempfer, stich, n); hoch = []
        if band and kaempfer > 1.5: hoch = [(.10, 'streifen'), (1.22, sockel), (1.29, 'streifen'), (kaempfer, wand)]
        elif band: hoch = [(.10, 'streifen'), (kaempfer, wand)]
        else: hoch = [(kaempfer, wand)]
        P = [(-halb, 0), (halb, 0)]; ms = [boden]; z0 = 0
        for z, st in hoch: P.append((halb, z)); ms.append(st); z0 = z
        for x, z in reversed(B[:-1]): P.append((x, z)); ms.append(decke)   # von rechts über den Scheitel nach links
        for (z, st), nach in zip(reversed(hoch), [h[0] for h in reversed(hoch[:-1])] + [0]):
            ms.append(st)
            if nach > 0: P.append((-halb, nach))
        k = max(1, round((bis - von) / teil)); R = [(von + (bis - von) * i / k, P) for i in range(k + 1)]
        M = Matrix.Translation((mitte, 0, 0)) if achse == 'y' else Matrix(((0, 1, 0, 0), (-1, 0, 0, mitte), (0, 0, 1, 0), (0, 0, 0, 1)))
        o = s._ring(name, R, ms, stirn, stirn, M); h = kaempfer + stich
        box = ((mitte - halb, von, 0), (mitte + halb, bis, h)) if achse == 'y' else ((von, mitte - halb, 0), (bis, mitte + halb, h)); s.raeume.append((name, box)); return o

    def fels(s, name, mitte, von, bis, halb, kaempfer, stich, wand='fels', boden='halle', stirn='beton', fein=.6, tief=.34, saat=3):
        """Gesprengte Kaverne längs Y: wie gewoelbe, aber die Haut ist ausgebeult; unten und an den Enden glatt."""
        B = [(halb, 0), (halb, kaempfer * .5)] + list(reversed(bogen(halb, kaempfer, stich, 30))) + [(-halb, kaempfer * .5), (-halb, 0)]; Q_ = []
        for a, b in zip(B, B[1:]): n = max(1, round(math.dist(a, b) / fein)); Q_ += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        Q_.append(B[-1]); nb = max(2, round(2 * halb / 2.4)); BO = [(-halb + 2 * halb * i / nb, 0) for i in range(1, nb)]; ny = max(3, round((bis - von) / fein)); R = []; cz = kaempfer
        for j in range(ny + 1):
            y = von + (bis - von) * j / ny; rand = min(1, min(j, ny - j) / 2); P = []
            for i, (x, z) in enumerate(Q_):
                a = Q_[max(i - 1, 0)]; b = Q_[min(i + 1, len(Q_) - 1)]; t = Vector((b[0] - a[0], b[1] - a[1])).normalized(); n = Vector((t.y, -t.x)); n = n if n.x * x + n.y * (z - cz) > 0 else -n; p = Vector((x * .5, y * .5, z * .5 + saat)); f = min(1, z / 1.2)
                d = (noise.multi_fractal(p, .9, 2.1, 5) * .5 + abs(noise.noise(p * 2.3)) * .5) * tief * rand * f; P.append((x + mitte + n.x * d, max(0, z + n.y * d)))
            R.append((y, P + [(x + mitte, z) for x, z in BO]))
        o = s._ring(name, R, [wand] * (len(Q_) - 1) + [boden] * nb, stirn, stirn); s.raeume.append((name, ((mitte - halb, von, 0), (mitte + halb, bis, kaempfer + stich)))); return o

    def kasten(s, name, a, b, wand='beton', boden='boden', decke='decke', raum=False, baender=None, feld=3.2):
        """Rechteckiger Raum oder Durchgang. baender: [(bis Höhe, Stoff), ...] für Sockel, darüber wand. Grosse Flächen werden in Felder geteilt."""
        N = Netz(name); x, y, z = a; X, Y, Z = b
        def teil(p, q): n = max(1, round(abs(q - p) / feld)); return [p + (q - p) * i / n for i in range(n + 1)]
        XX, YY = teil(x, X), teil(y, Y); H = [(z, None)] + [(z + h, st) for h, st in (baender or []) if z + h < Z] + [(Z, wand)]
        for i, j in ((i, j) for i in range(len(XX) - 1) for j in range(len(YY) - 1)):
            p, q, r, s_ = XX[i], XX[i + 1], YY[j], YY[j + 1]; N.flaeche([(p, s_, z), (q, s_, z), (q, r, z), (p, r, z)], boden); N.flaeche([(p, r, Z), (q, r, Z), (q, s_, Z), (p, s_, Z)], decke)
        for (h0, _), (h1, st) in zip(H, H[1:]):
            for r, s_ in zip(YY, YY[1:]): N.flaeche([(x, s_, h0), (x, r, h0), (x, r, h1), (x, s_, h1)], st); N.flaeche([(X, r, h0), (X, s_, h0), (X, s_, h1), (X, r, h1)], st)
            for p, q in zip(XX, XX[1:]): N.flaeche([(p, y, h0), (q, y, h0), (q, y, h1), (p, y, h1)], st); N.flaeche([(q, Y, h0), (p, Y, h0), (p, Y, h1), (q, Y, h1)], st)
        o = N.fertig(); o.name = name; s.k.append(o)
        if raum: s.raeume.append((name, (a, b)))
        return o

    def offen(s, o, test):
        """Flächen wegnehmen, deren Mitte den Test erfüllt (Himmel)."""
        bm = bmesh.new(); bm.from_mesh(o.data); F = [f for f in bm.faces if test(f.calc_center_median())]; bmesh.ops.delete(bm, geom=F, context='FACES'); bm.to_mesh(o.data); bm.free(); print('offen', len(F), flush=True)

    def verschmelzen(s, loeser='EXACT'):
        t = time.time(); c = bpy.data.collections.new('luft')
        for o in s.k[1:]: c.objects.link(o)
        a = s.k[0]; m = a.modifiers.new('b', 'BOOLEAN'); m.operation = 'UNION'; m.operand_type = 'COLLECTION'; m.collection = c; m.solver = loeser
        if loeser == 'EXACT': m.use_self = False; m.use_hole_tolerant = False; m.material_mode = 'TRANSFER'
        else: m.material_mode = 'TRANSFER'
        anwenden(a)
        for o in s.k[1:]: bpy.data.objects.remove(o, do_unlink=True)
        bm = bmesh.new(); bm.from_mesh(a.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-4); offen = sum(len(e.link_faces) != 2 for e in bm.edges); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(a.data); bm.free(); kanten(a, 35); a.name = 'huelle'
        print('Hülle:', len(a.data.polygons), 'Flächen,', offen, 'offene Kanten,', [m.name for m in a.data.materials], round(time.time() - t, 1), 's', flush=True); return a

BODEN = {'boden', 'bodenrand', 'halle', 'schnee', 'asphalt', 'kachel', 'riffel'}
