"""Oberflächen für die Grafikkarte packen: bilder_packen.py <stoffe.json> <Ziel>
Je Satz drei Dateien: _d Farbe, _n Normale (x in Farbe, y in Alpha), _m Maske (Schatten, Rauheit, Metall oder Leuchten). Format KTX2 (Basis ETC1S)."""
import sys, json, os, subprocess, hashlib, tempfile
import numpy as np
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__)); Q = os.environ.get('KF_QUELLEN') or os.path.join(os.path.dirname(HIER), 'quellen'); J = json.load(open(sys.argv[1])); Z = sys.argv[2]; os.makedirs(Z, exist_ok=True)
GR = dict(g=1024, k=512, a=2048); tmp = tempfile.mkdtemp(); AUF = []
def auf(p): return Image.open(os.path.join(Q, p)).convert('RGB')
def finde(d, n):
    for e in ('jpg', 'png'):
        if os.path.exists(os.path.join(Q, 'tex', d, f'{n}.{e}')): return f'tex/{d}/{n}.{e}'
def dazu(name, art, a, q):
    """Nur neu packen, wenn sich das Bild geändert hat."""
    h, w = a.shape[:2]; s = hashlib.sha1(a.tobytes() + repr((art, q, 3)).encode()).hexdigest()[:16]; ziel = os.path.join(Z, f'{name}_{art}.ktx2'); m = ziel + '.stand'; M = os.path.join(tmp, f'{name}_{art}')
    if os.path.exists(ziel) and os.path.exists(STAND) and json.load(open(STAND)).get(f'{name}_{art}') == s: return
    a.astype(np.uint8).tofile(M); AUF.append(dict(roh=M, w=w, h=h, aus=ziel, art=art, q=q)); NEU[f'{name}_{art}'] = s
STAND = os.path.join(Z, 'stand.json'); NEU = {}
def rgba(a, b=255): return np.dstack([a, np.full(a.shape[:2], b, np.uint8) if np.isscalar(b) else b])
namen = {}
for satz, L in J['saetze'].items():
    for schl in L:
        s = next((v for k, v in J['stoffe'].items() if (v.get('tex') or k) == schl)); name = schl.replace('.', '_'); namen[schl] = name
        if satz == 's': dazu(name, 'd', np.asarray(Image.open(os.path.join(Q, finde(schl, 'diff'))).convert('RGBA')), 220); continue
        B = {k: finde(schl, k) for k in ('diff', 'nor', 'arm')} if s.get('tex') else s['bilder']; g = GR[satz]
        d = np.asarray(auf(B['diff']).resize((g, g), Image.LANCZOS)).copy() if B.get('diff') else np.full((g, g, 3), 255, np.uint8); n = np.asarray(auf(B['nor']).resize((g, g), Image.LANCZOS)) if B.get('nor') else np.full((g, g, 3), (128, 128, 255), np.uint8); m = np.asarray(auf(B['arm']).resize((g, g), Image.LANCZOS)).copy() if B.get('arm') else np.full((g, g, 3), (255, 150, 0), np.uint8)
        if B.get('glut'): e = np.asarray(auf(B['glut']).resize((g, g), Image.LANCZOS)).astype(np.float32); l = e.max(2); k = np.clip(l / 60, 0, 1)[..., None]; d = (d * (1 - k) + np.maximum(e / np.maximum(l[..., None], 1) * 255, 0) * k).astype(np.uint8); m[..., 2] = np.clip(l, 0, 255).astype(np.uint8)
        dazu(name, 'd', rgba(d), 200 if satz != 'k' else 170); dazu(name, 'n', np.dstack([n[..., 0]] * 3 + [n[..., 1]]), 200 if satz != 'k' else 150); dazu(name, 'm', rgba(m), 160 if satz != 'k' else 128)
for g in (1024, 512): dazu(f'glatt{g}', 'd', np.full((g, g, 4), 255, np.uint8), 128); dazu(f'glatt{g}', 'n', np.full((g, g, 4), 128, np.uint8), 128); dazu(f'glatt{g}', 'm', rgba(np.full((g, g, 3), (255, 128, 0), np.uint8)), 128)
if AUF:
    AUF.sort(key=lambda a: -a['w'] * a['h']); T = 4; P = []
    for i in range(T): f = os.path.join(tmp, f'auf{i}.json'); json.dump(AUF[i::T], open(f, 'w')); P.append(subprocess.Popen(['node', os.path.join(HIER, 'bilder_packen.mjs'), f], stdout=subprocess.DEVNULL))
    for p in P: assert p.wait() == 0, 'Packer fehlgeschlagen'
    alt = json.load(open(STAND)) if os.path.exists(STAND) else {}; alt.update(NEU); json.dump(alt, open(STAND, 'w'), indent=0, sort_keys=True)
D = [f for f in os.listdir(Z) if f.endswith('.ktx2')]; br = [f'{n}_{a}.ktx2' for s, L in J['saetze'].items() for l in L for n in [namen[l]] for a in ('d' if s == 's' else 'dnm')]; print('gepackt', len(AUF), '| Karte braucht', len(br), 'Dateien', round(sum(os.path.getsize(os.path.join(Z, f)) for f in br) / 1e6, 2), 'MB | im Ordner', len(D))
for s, L in J['saetze'].items(): print(' ', s, len(L), round(sum(os.path.getsize(os.path.join(Z, f'{namen[l]}_{a}.ktx2')) for l in L for a in ('d' if s == 's' else 'dnm')) / 1e6, 2), 'MB')
