"""Ton zu Sturmklinge: nur Geraeusche (CC0-Sammlung der eigenen Spiele) und selbst gerechnete Klaenge. Keine Musik, keine Stimme.
  python3 ton.py <ziel.wav>"""
import numpy as np, json, re, subprocess, sys, wave, os
from film import START, BOGEN, GANZ
SR = 48000; R = np.random.default_rng(7); REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')
def git(p): return open(os.path.join(REPO, p), 'rb').read()
def pcm(b):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'pipe:0', '-f', 'f32le', '-ac', '1', '-ar', str(SR), 'pipe:1'], input=b, capture_output=True); return np.frombuffer(r.stdout, np.float32).astype(np.float64)
Q = {'j': ('audio/neon-jump/effekte.mp3', 'js/neon-jump/klangplan.js'), 'n': ('audio/nexus-wacht/effekte.mp3', 'js/nexus-wacht/klangplan.js'), 't': ('audio/tempel/effekte.mp3', 'js/tempel-zwei/kampagne/klang.js')}
S = {}
for k, (a, p) in Q.items():
    t = git(p).decode(); m = (re.search(r'"plan"\s*:\s*(\{.*?\})', t, re.S) or re.search(r'PLAN\s*=\s*(\{.*?\})', t, re.S)).group(1)
    try: d = json.loads(m)
    except Exception: d = json.loads(re.sub(r'([{,]\s*)([A-Za-z_0-9]+)\s*:', r'\1"\2":', m).replace("'", '"'))
    S[k] = (pcm(git(a)), d)
def klang(n):
    k, x = n.split('.'); a, d = S[k]; s, l = d[x]; y = a[int(s*SR):int((s+l)*SR)].copy(); y[-600:] *= np.linspace(1, 0, 600); return y/(np.abs(y).max()+1e-9)
def tief(x, f):
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X/np.sqrt(1+(q/f)**6), len(x))
def hoch(x, f): return x-tief(x, f)
def tempo(x, v): i = np.arange(0, len(x)-1, v); return np.interp(i, np.arange(len(x)), x)
N = int((GANZ/24+.6)*SR); L = np.zeros(N); RE = np.zeros(N)
def setz(t, y, g=1.0, pan=0.0):
    i = int(t*SR); y = y[:max(0, N-i)]; w = (pan+1)*np.pi/4; L[i:i+len(y)] += y*g*np.cos(w)*1.2; RE[i:i+len(y)] += y*g*np.sin(w)*1.2
def huelle(n, an, ab): t = np.arange(n)/SR; return np.minimum(1, t/an)*np.exp(-t/ab)
def stahl(d=2.2, f0=1180, hart=1.0):
    """Klinge auf Klinge: unharmonische Teiltoene, die hohen klingen schneller aus, dazu ein kurzer Schlag"""
    n = int(d*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for v, a, ab in ((1, .7, .9), (1.51, .5, .8), (2.09, .8, .62), (2.76, .6, .5), (3.43, .75, .36), (4.61, .5, .25), (5.88, .42, .17), (7.9, .3, .1)):
        for s in (-1, 1): y += a*np.sin(2*np.pi*f0*v*(1+s*.0016)*t+R.uniform(0, 6))*np.exp(-t/(ab*d*.45))
    k = hoch(R.normal(size=n), 2600)*np.exp(-t/.013)*2.4*hart; y = y*np.minimum(1, t/.0008)+k; return y/np.abs(y).max()
def zug(d=.55, f0=2300):
    """Klinge gleitet: hohes Rauschen mit steigendem Ton"""
    n = int(d*SR); t = np.arange(n)/SR; r = hoch(R.normal(size=n), 3200); f = f0*(1+.5*t/d); y = r*.7+np.sin(2*np.pi*np.cumsum(f)/SR)*.35+np.sin(2*np.pi*np.cumsum(f*1.503)/SR)*.25
    y *= np.sin(np.pi*np.minimum(1, t/d*1.15))**1.5; return y/np.abs(y).max()
def schwung(d=.32, mitte=900):
    n = int(d*SR); t = np.arange(n)/SR; r = R.normal(size=n); y = np.zeros(n); g = np.exp(-((t/d-.55)/.2)**2); y = (tief(r, mitte*2.4)-tief(r, mitte*.5))*g; return y/np.abs(y).max()
def schleifen(d):
    n = int(d*SR); t = np.arange(n)/SR; r = R.normal(size=n); y = hoch(r, 3000)*(.5+.5*np.abs(tief(R.normal(size=n), 28))/.02).clip(0, 1.6); y += .25*np.sin(2*np.pi*2417*t+3*np.sin(2*np.pi*31*t))+.2*np.sin(2*np.pi*3640*t+3*np.sin(2*np.pi*23*t)); return y/np.abs(y).max()*np.minimum(1, t/.02)*np.minimum(1, (d-t)/.03)
def tropfen():
    n = int(.5*SR); t = np.arange(n)/SR; f = 900+700*np.exp(-t/.012)+500*(1-np.exp(-t/.05)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.055)
def bass(d=1.2, f=46):
    n = int(d*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(f+70*np.exp(-t/.03))/SR)*np.exp(-t/(d*.33))
def wasser(d=.6):
    n = int(d*SR); t = np.arange(n)/SR; r = R.normal(size=n); y = (tief(r, 5200)-tief(r, 500))*np.minimum(1, t/.012)*np.exp(-t/(d*.3)); return y/np.abs(y).max()
def bett(punkte, y):
    t = np.arange(N)/SR; return y*np.interp(t, [p[0] for p in punkte], [p[1] for p in punkte])
A = {c['n'][:2]: START[i]/24 for i, c in enumerate(BOGEN)}; T = lambda s, b=0: A[s]+b/24
# Regen: zwei ungleiche Spuren, laut in der Totalen, gedaempft in Nahaufnahmen, weg in der Stille
def regen():
    r = R.normal(size=N); a = hoch(tief(r, 7500), 700); p = np.zeros(N); i = R.integers(0, N-400, int(N/SR*260)); p[i] = R.random(len(i))**3; q = np.exp(-np.arange(260)/38)*np.sin(np.arange(260)*.62); p = np.convolve(p, q)[:N]; return a/np.std(a)*.5+p/np.std(p)*.42
P = [(0, 0), (.5, .85), (T('02'), .85), (T('02')+.05, .42), (T('03'), .42), (T('03')+.02, .8), (T('04', 9), .8), (T('04', 16), .3), (T('05', 5), .3), (T('05', 6), .0), (T('05', 14), .0), (T('06'), .35), (T('07'), .35), (T('07', 2), .85), (T('08'), .8), (T('08', 24), .7), (T('08', 26), .1), (T('08', 34), .1), (T('08', 37), .75), (T('09')-.02, .75), (T('09'), .05), (T('09', 6), .0), (T('09', 38), .0), (T('09', 40), .5), (T('10'), .75), (T('10', 25), .6), (T('11'), .75), (T('12'), .75), (T('13')-.03, .75), (T('13'), .0), (T('14', 6), .0), (T('14', 18), .35), (T('15'), .0), (T('15', 10), .0), (T('16'), .5), (T('17'), .6), (T('17', 46), .06), (T('17', 60), .0), (N/SR, 0)]
L += bett(P, regen())*.052; RE += bett(P, regen())*.052
wd = tempo(klang('j.wind'), .5); w = np.zeros(N)
for i in range(0, N, len(wd)//2): z = wd*np.hanning(len(wd)); w[i:i+len(z)] += z[:N-i]
w = bett([(0, .2), (2.5, .5), (T('02'), .3), (T('04'), .8), (T('05', 5), .9), (T('05', 6), 0), (T('07'), .5), (T('08'), .4), (T('09'), 0), (T('10'), .2), (T('11'), .9), (T('12', 8), 1), (T('13'), 0), (T('16'), .2), (T('17', 20), .5), (T('17', 80), .25), (N/SR, 0)], tief(w, 1500)); L += w*.16; RE += np.roll(w, 900)*.16
d = klang('j.donner'); g = klang('n.grollen')
setz(T('01', 34), tief(tempo(d, .8), 900), .34, .3); setz(T('01', 43), zug(.6), .10, .55); setz(T('01', 45), stahl(1.8, 1560, .3), .05, .55)
setz(T('02', 24), schwung(.2, 1800), .05); setz(T('02', 44), klang('n.blitz1'), .13, .2); setz(T('02', 44), bass(1.0, 52), .26)
setz(T('03', 13), klang('j.stampf'), .30); setz(T('03', 13), wasser(.7), .20, -.1); setz(T('03', 13), bass(.6, 58), .30)
setz(T('04'), schwung(.55, 700), .20, .4); setz(T('04', 9), zug(.5, 1900), .07, .2)
setz(T('05'), schwung(.3, 1100), .26, .1); setz(T('05', 6), klang('j.einschlag3'), .50); setz(T('05', 6), stahl(2.4, 1120), .30); setz(T('05', 6), bass(1.3, 44), .50)
setz(T('06'), schleifen(33/24), .10); setz(T('06', 15), stahl(1.0, 1420, .6), .09, -.2); setz(T('06'), tief(g, 260), .20)
setz(T('07'), klang('j.wumm'), .30); setz(T('07'), stahl(1.5, 1320), .19, .1); setz(T('07', 8), wasser(1.0), .24, .5)
setz(T('08', 9), schwung(.36, 1300), .36, .1); setz(T('08', 10), zug(.4, 2500), .07, -.2); setz(T('08', 16), wasser(.4), .10, .4); setz(T('08', 24), schwung(.2, 800), .16)
setz(T('08', 26), klang('j.einschlag1'), .46, -.1); setz(T('08', 26), wasser(.8), .30, -.1); setz(T('08', 26), bass(1.0, 50), .48); setz(T('08', 38), wasser(.9), .17, .3)
setz(T('09', 13), tropfen(), .10); setz(T('09', 26), tief(klang('n.herz'), 220), .30)
setz(T('09', 40), klang('j.blitz'), .24); setz(T('09', 41), tief(d, 2200), .36, -.2)
setz(T('10', 11), schwung(.25, 500), .08); setz(T('10', 25), klang('j.stampf'), .34, -.1); setz(T('10', 25), wasser(.7), .22, -.2); setz(T('10', 25), bass(.7, 56), .36)
setz(T('11'), schwung(.6, 800), .24, -.4); setz(T('11', 9), klang('n.blitz0'), .16, -.4); setz(T('11', 9), klang('j.impuls') if 'impuls' in S['j'][1] else klang('j.wumm'), .22, -.2)
setz(T('12'), schwung(.42, 1000), .28, -.5); setz(T('12', 1), schwung(.42, 900), .28, .5)
setz(T('14'), klang('j.einschlag4'), .62); setz(T('14'), klang('n.knall1'), .30); setz(T('14'), stahl(3.0, 1040), .36); setz(T('14'), bass(1.7, 40), .66)
setz(T('14', 15), schleifen(14/24), .08); setz(T('14', 12), tief(g, 500), .34)
setz(T('15'), klang('n.splittern'), .50); setz(T('15'), klang('j.glas'), .34, .2); setz(T('15'), bass(1.5, 42), .46); setz(T('15', 12), klang('n.scherbe'), .10, .4)
setz(T('16'), schwung(.3, 600), .12, .6); setz(T('16', 4), klang('j.stampf'), .30, .5); setz(T('16', 4), wasser(1.0), .28, .5)
setz(T('17', 50), tropfen(), .035, -.4); setz(T('17', 63), tropfen(), .028, .5)
Y = np.stack([L, RE], 1); Y = np.tanh(Y*1.15)/1.15; e = int(.35*SR); Y[-e:] *= np.linspace(1, 0, e)[:, None]; Y *= .84/np.abs(Y).max()
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((Y*32767).astype('<i2').tobytes())
print('Laenge', round(N/SR, 2), 's')
