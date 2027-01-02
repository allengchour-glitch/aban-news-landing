"""Packt Zahlenfelder für das Spiel in eine Datei. Ohne Blender nutzbar."""
import gzip, json, os, struct
import numpy as np


class Packung:
    """Eine Datei: gzip( Laenge des Kopfs, Kopf als JSON, Zahlenfelder )."""
    def __init__(s): s.kopf = {}; s.b = bytearray()

    def feld(s, a):
        while len(s.b) % 4: s.b.append(0)
        o = len(s.b); s.b += a.tobytes(); return dict(o=o, n=int(a.size), t=a.dtype.str[1:])

    def netz(s, D):
        """Ecken auf kleine Zahlen: Ort 16 bit im Kasten, Normale/Tangente 8 bit, UV 16 bit mit Massstab."""
        aus = []
        for d in D:
            lo, hi = d['co'].min(0), d['co'].max(0); gr = np.maximum(hi - lo, 1e-4); ulo, uhi = d['uv'].min(0), d['uv'].max(0); ugr = np.maximum(uhi - ulo, 1e-5); n = len(d['co']); q = lambda a: np.clip(np.round(a), 0, 65535).astype(np.uint16); s8 = lambda a: np.clip(np.round(a * 127), -127, 127).astype(np.int8)
            e = dict(stoff=d['stoff'], zone=d['zone'], n=n, lo=[float(x) for x in lo], gr=[float(x) for x in gr], ulo=[float(x) for x in ulo], ugr=[float(x) for x in ugr], p=s.feld(np.concatenate([q((d['co'] - lo) / gr * 65535), np.zeros((n, 1), np.uint16)], 1)), no=s.feld(np.concatenate([s8(d['no']), np.zeros((n, 1), np.int8)], 1)), ta=s.feld(s8(d['ta'])), uv=s.feld(q((d['uv'] - ulo) / ugr * 65535)), i=s.feld(d['i'].astype(np.uint16 if n < 65536 else np.uint32)))
            if d['u2'].any(): e['u2'] = s.feld(q(d['u2'] * 65535))
            if d['f'].shape[1]: e['f'] = s.feld(rgbm(d['f']))
            aus.append(e)
        return aus

    def schreiben(s, pfad):
        k = json.dumps(s.kopf, separators=(',', ':')).encode(); k += b' ' * (-(len(k) + 4) % 4); b = gzip.compress(struct.pack('<I', len(k)) + k + bytes(s.b), 9); open(pfad, 'wb').write(b); print('Packung', os.path.basename(pfad), round(len(b) / 1e6, 2), 'MB', flush=True)


def rgbm(a, mx=16.0):
    """Linear -> 4 Byte: Wurzel(Farbe / (M * mx)) und M."""
    a = np.clip(a, 0, mx); m = np.clip(np.ceil(a.max(-1, keepdims=True) / mx * 255) / 255, 1 / 255, 1); return np.concatenate([np.round(np.sqrt(np.clip(a / (m * mx), 0, 1)) * 255), np.round(m * 255)], -1).astype(np.uint8)
