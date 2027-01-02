"""Waffen, Arme und Figuren einpacken: modell_packen.py <Ordner mit Modellen> <assets/kaltfront> [Namen ...]
Aus <Name>/diff|nor|arm.png werden w_<Name>_d|n|m.ktx2, die Packung <Name>.bin kommt nach waffen/."""
import sys, os, json, shutil, subprocess, tempfile, hashlib
import numpy as np
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__)); Q, A = sys.argv[1:3]; N = sys.argv[3:] or sorted(d for d in os.listdir(Q) if os.path.exists(os.path.join(Q, d + '.bin'))); Z = os.path.join(A, 'bild'); W = os.path.join(A, 'waffen'); os.makedirs(Z, exist_ok=True); os.makedirs(W, exist_ok=True); tmp = tempfile.mkdtemp(); AUF = []; STAND = os.path.join(Z, 'stand.json'); alt = json.load(open(STAND)) if os.path.exists(STAND) else {}
GR = {'arm': 2048, 'kauz': 1024, 'klein': 1024}
for n in N:
    nur = n == 'figur_b'   # zweite Farbe der Figur: nur das Farbbild
    if not os.path.exists(os.path.join(Q, n, 'diff.png' if nur else 'nor.png')): print('fehlt', n); continue
    if not nur: shutil.copy(os.path.join(Q, n + '.bin'), os.path.join(W, n + '.bin'))
    if n == 'figur': shutil.copy(os.path.join(Q, 'figur_nah.bin'), os.path.join(W, 'figur_nah.bin'))   # feine Fassung, lädt nach dem Start
    for art, f, q in (('d', 'diff', 190), ('n', 'nor', 190), ('m', 'arm', 150))[:1 if nur else 3]:
        i = Image.open(os.path.join(Q, n, f + '.png')).convert('RGB'); g = min(i.size[0], GR.get(n, 2048)); g = g // 2 if art == 'm' and g > 1024 else g; a = np.asarray(i.resize((g, g), Image.LANCZOS) if i.size[0] != g else i).copy(); a = np.dstack([a[..., 0]] * 3 + [a[..., 1]]) if art == 'n' else np.dstack([a, np.full((g, g), 255, np.uint8)]); s = hashlib.sha1(a.tobytes() + repr((art, q, 4)).encode()).hexdigest()[:16]; k = f'w_{n}_{art}'; ziel = os.path.join(Z, k + '.ktx2')
        if alt.get(k) == s and os.path.exists(ziel): continue
        M = os.path.join(tmp, k); a.astype(np.uint8).tofile(M); AUF.append(dict(roh=M, w=g, h=g, aus=ziel, art=art, q=q)); alt[k] = s
P = []
for i in range(3):
    if AUF[i::3]: f = os.path.join(tmp, f'{i}.json'); json.dump(AUF[i::3], open(f, 'w')); P.append(subprocess.Popen(['node', os.path.join(HIER, 'bilder_packen.mjs'), f], stdout=subprocess.DEVNULL))
for p in P: assert p.wait() == 0, 'Packer fehlgeschlagen'
json.dump(alt, open(STAND, 'w'), indent=0, sort_keys=True)
for n in N: B = [os.path.join(Z, f'w_{n}_{a}.ktx2') for a in 'dnm']; m = os.path.join(W, n + '.bin'); print(n, 'Modell', round(os.path.getsize(m) / 1e3) if os.path.exists(m) else '-', 'kB, Bilder', [round(os.path.getsize(b) / 1e3) for b in B if os.path.exists(b)], 'kB')
