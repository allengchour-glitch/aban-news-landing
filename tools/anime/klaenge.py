"""Selbst gerechnete Geraeusche fuer Anime-Szenen (keine Aufnahmen, keine Musik, keine Stimme). 48 kHz."""
import numpy as np, wave
SR = 48000; R = np.random.default_rng(11)
def zeit(d): return np.arange(int(d*SR))/SR
def tief(x, f, o=6): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X/np.sqrt(1+(q/f)**o), len(x))
def hoch(x, f, o=6): return x-tief(x, f, o)
def norm(y): return y/(np.abs(y).max()+1e-9)
def rausch(d): return R.normal(size=int(d*SR))
def raum(y, d=1.6, anteil=.25, hell=5000):
    """Nachhall aus abklingendem Rauschen"""
    n = int(d*SR); h = tief(R.normal(size=n), hell)*np.exp(-np.arange(n)/(n/5.5)); h[:240] = 0; L = len(y)+n; q = np.fft.irfft(np.fft.rfft(y, L)*np.fft.rfft(h, L), L); y = np.concatenate([y, np.zeros(n)]); return y*(1-anteil)+q/(np.abs(q).max()+1e-9)*np.abs(y).max()*anteil*1.6
def stahl(d=2.6, f0=1180, schlag=1.0):
    t = zeit(d); y = np.zeros(len(t))
    for v, a, ab in ((1, .6, .95), (1.51, .5, .8), (2.09, .8, .6), (2.76, .6, .5), (3.43, .7, .35), (4.61, .5, .25), (5.88, .4, .16), (7.9, .3, .1)):
        for s in (-1, 1): y += a*np.sin(2*np.pi*f0*v*(1+s*.0013)*t+R.uniform(0, 6))*np.exp(-t/(ab*d*.42))
    return norm(y*np.minimum(1, t/.0008)+hoch(rausch(d), 2600)*np.exp(-t/.011)*2.2*schlag)
def zug(d=.5, f0=2300, auf=.6):
    t = zeit(d); f = f0*(1+auf*t/d); y = hoch(rausch(d), 3400)*.7+np.sin(2*np.pi*np.cumsum(f)/SR)*.3+np.sin(2*np.pi*np.cumsum(f*1.503)/SR)*.22; return norm(y*np.sin(np.pi*np.minimum(1, t/d*1.1))**1.6)
def schwung(d=.35, mitte=900, spitze=.55): t = zeit(d); r = rausch(d); return norm((tief(r, mitte*2.4)-tief(r, mitte*.5))*np.exp(-((t/d-spitze)/.19)**2))
def bass(d=1.2, f=46): t = zeit(d); return np.sin(2*np.pi*np.cumsum(f+70*np.exp(-t/.03))/SR)*np.exp(-t/(d*.33))
def klick(hell=1.0):
    t = zeit(.16); y = np.zeros(len(t))
    for v0, a in ((0, .7), (.028, 1.0)):
        i = int(v0*SR); u = t[:len(t)-i]; y[i:] += a*(np.sin(2*np.pi*2650*u)*np.exp(-u/.007)+.8*np.sin(2*np.pi*4130*u)*np.exp(-u/.005)+.7*np.sin(2*np.pi*860*u)*np.exp(-u/.012)+hoch(R.normal(size=len(u)), 3000)*np.exp(-u/.0035)*hell)
    return norm(y)
def herz():
    t = zeit(.9); y = np.zeros(len(t))
    for v0, a in ((0, 1), (.21, .7)): i = int(v0*SR); u = t[:len(t)-i]; y[i:] += a*np.sin(2*np.pi*np.cumsum(44+34*np.exp(-u/.03))/SR)*np.exp(-u/.10)
    return norm(y)
def wind(d, tiefe=420):
    t = zeit(d); r = rausch(d); m = .55+.45*np.interp(t, np.linspace(0, d, max(3, int(d/1.1))), R.random(max(3, int(d/1.1)))); return norm((tief(r, tiefe*(1.6))-tief(r, tiefe*.35))*m)
def rascheln(d, dichte=70):
    """Gras: viele kurze, helle Reiber in Wellen"""
    n = int(d*SR); y = np.zeros(n); t = zeit(d); w = .5+.5*np.sin(2*np.pi*t/2.3+R.uniform(0, 6))*np.sin(2*np.pi*t/3.7+1)
    for i in R.integers(0, max(1, n-4000), int(d*dichte)): l = R.integers(900, 3800); y[i:i+l] += hoch(R.normal(size=l), 2600)*np.hanning(l)*R.random()**2*(.25+.75*w[i])
    return norm(tief(y, 9000))
def zikade(d=3.0, f=3650):
    """Abendzikade (kana-kana-kana): heller Ton in schnellen Stoessen, wird langsamer und leiser"""
    t = zeit(d); takt = np.cumsum(8.6-3.0*t/d)/SR; h = np.maximum(0, np.sin(2*np.pi*takt))**.7; huelle = np.minimum(1, t/.25)*np.exp(-t/(d*.55)); y = np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*takt)))/SR)+.35*np.sin(2*np.pi*np.cumsum(2*f*(1+.01*np.sin(2*np.pi*takt)))/SR); return norm(y*h*huelle)
def reissen(d=.5):
    """trockenes Stroh bricht"""
    n = int(d*SR); y = np.zeros(n)
    for i in np.sort(R.integers(0, n-900, 70)): l = R.integers(90, 700); y[i:i+l] += hoch(R.normal(size=l), 1500)*np.exp(-np.arange(l)/(l/4))*R.random()*(1-i/n*.7)
    return norm(y)
def schritte(d, takt=9.5, schwer=.5):
    """Rennen durch hohes Gras: jeder Schritt ein kurzer Reiber mit dumpfem Tritt"""
    n = int(d*SR); y = np.zeros(n); t0 = 0.0
    while t0 < d-.12:
        i = int(t0*SR); l = int(.11*SR); u = np.arange(l)/SR; q = hoch(R.normal(size=l), 1800)*np.sin(np.pi*np.minimum(1, u/.11))**1.5*.8+schwer*3.2*tief(R.normal(size=l), 160)*np.exp(-u/.03); y[i:i+l] += q[:max(0, n-i)]*R.uniform(.75, 1); t0 += 1/takt*R.uniform(.93, 1.07)
    return norm(y)
def glockengrille(d=3.0, f=4250):
    """Glockengrille (suzumushi): feines, helles Klingeln in der Daemmerung"""
    t = zeit(d); h = np.maximum(0, np.sin(2*np.pi*13.5*t))**1.5*(.55+.45*np.sin(2*np.pi*.62*t-1.2)); return norm(np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*27*t))*h*np.minimum(1, t/.5)*np.minimum(1, (d-t)/.7))
class Spur:
    def __init__(s, d): s.n = int(d*SR); s.a = np.zeros((s.n, 2))
    def setz(s, t, y, g=1.0, pan=0.0):
        i = int(t*SR); y = y[:max(0, s.n-i)]; w = (pan+1)*np.pi/4; s.a[i:i+len(y), 0] += y*g*np.cos(w)*1.41; s.a[i:i+len(y), 1] += y*g*np.sin(w)*1.41
    def flug(s, t, y, g, von, bis):
        i = int(t*SR); y = y[:max(0, s.n-i)]; w = (np.linspace(von, bis, len(y))+1)*np.pi/4; s.a[i:i+len(y), 0] += y*g*np.cos(w)*1.41; s.a[i:i+len(y), 1] += y*g*np.sin(w)*1.41
    def bett(s, y, punkte, g, versatz=0):
        h = np.interp(np.arange(s.n)/SR, [p[0] for p in punkte], [p[1] for p in punkte]); y = y[:s.n]; s.a[:, 0] += y*h*g; s.a[:, 1] += np.roll(y, versatz)*h*g
    def daempfen(s, von, bis, rest=.03):
        """Alles bisher Gesetzte ab hier wegnehmen (harte Stille nach dem Schlag); spaeter Gesetztes bleibt"""
        i, j = int(von*SR), int(bis*SR); s.a[i:j] *= np.linspace(1, rest**.5, j-i)[:, None]**2; s.a[j:] *= rest
    def schreiben(s, pfad, spitze=.86, aus=.4):
        y = np.tanh(s.a*1.1)/1.1; e = int(aus*SR); y[-e:] *= np.linspace(1, 0, e)[:, None]; y *= spitze/np.abs(y).max()
        with wave.open(pfad, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y*32767).astype('<i2').tobytes())
        return y
