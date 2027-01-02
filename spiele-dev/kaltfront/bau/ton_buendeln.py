"""Bündelt vorhandene Geräusche der Arcade zu einer kleinen Datei, bis eigene Aufnahmen da sind, und schreibt js/kaltfront/tonplan.js.
Aufruf: python ton_buendeln.py <Repo>.  Eigene Dateien: audio/kaltfront/<name>.mp3 oder <name>-1.mp3, <name>-2.mp3 … gehen vor (Liste in TON-LISTE.md).
Hier wird kein Geräusch erzeugt, nur geschnitten. Quellen und Lizenzen: audio/neon-jump, prisma-rallye, nexus-wacht, tempel (QUELLEN.md)."""
import json, os, re, subprocess, sys
import numpy as np

R = sys.argv[1]; RATE = 44100
# Name im Spiel: [(Spiel, Ausschnitt, höchste Länge)], Tempo, Lautstärke, weitere Lage [(Name im Spiel, laut, Tempo)]
J, P, W, Z = 'neon-jump', 'prisma-rallye', 'nexus-wacht', 'tempel'
LISTE = dict(
    knall=([(P, 'schuss', .30)], 1, 1), riss=([(W, 'blitz0', .2), (W, 'blitz1', .2), (W, 'blitz2', .2)], 1, 1), wucht=([(W, 'knall2', .6)], 1, 1), fern=([(J, 'donner', 1.1)], 1, 1),
    einMetall=([(W, 'abprall0', .15), (W, 'abprall1', .15)], 1.35, .5), einStein=([(P, 'treffer', .16)], 1.1, .4), zisch=([(J, 'wusch', .34)], 2.1, .7), treffer=([(W, 'treffer0', .1), (W, 'treffer1', .1), (W, 'treffer2', .1)], 1.5, .9), trefferKopf=([(W, 'krit', .24)], 1.3, .9), au=([(W, 'autsch', .28)], 1, .7), faellt=([(Z, 'land', .5)], 1, .7), tot=([(W, 'beute5', .15)], 1, .8), serie=([(J, 'funkedoppel', .44)], 1, .7), zurueck=([(W, 'bereit', 1.3)], 1, .5),
    schritt=([(Z, f'schritt0{i}', .17) for i in range(4)], 1, .8), schrittMetall=([(J, f'schritth{i}', .08) for i in range(3)], .9, .8), schrittSchnee=([(J, f'schrittw{i}', .17) for i in range(3)], 1, .9), sprung=([(J, 'sprung0', .14), (J, 'sprung1', .14)], 1, .6), landung=([(J, 'landh', .18), (J, 'landm', .18)], 1, .9), rutsch=([(J, 'kratz', .56)], 1, .6),
    zieh=([(W, 'arm', .27)], 1.2, .6), leer=([(J, 'tack', .1)], 1, .7), magRaus=([(J, 'schnick', .13)], .8, .6), magRein=([(Z, 'klick', .2)], 1, .8), verschluss=([(W, 'platz', .12)], 1.1, .8), patrone=([(J, 'tick', .06)], 1, .7), pump=([(J, 'klatsch', .2)], .9, .6), kammer=([(J, 'ruecken', .2)], 1, .7), messer=([(J, 'wusch', .34)], 1.5, .8), wurf=([(W, 'wirft', .16)], 1, .7), abprall=([(P, 'rempler1', .2)], 1.6, .7),
    explosion=([(J, 'donner', 2.6)], 1, 1.2), blitz=([(J, 'blitz', .58)], 1, 1.1), rauch=([(Z, 'dampf', 2.4)], 1.2, .5), tippen=([(W, 'tick', .11)], 1.2, .7), gelegt=([(W, 'alarm', .69)], 1, .7), entschaerft=([(P, 'richtig7', .56)], 1, .8), pieps=([(J, 'zaehl', .07)], 1.2, .9), los=([(W, 'anpfiff', 2.1)], 1, .5), rundeGut=([(Z, 'lit', 1.9)], 1, .6), rundeWeh=([(Z, 'timeout', 1.3)], 1, .6), sieg=([(W, 'geschafft', 2.8)], 1, .7), niederlage=([(W, 'verloren', 3.3)], 1, .6), klick=([(J, 'klick', .05)], 1, .6), wahl=([(J, 'wahl', .05)], 1, .7))
LAGEN = dict(schuss_grat=(1.2, .8, [('riss', .55, 1.3)]), schuss_marder=(1.55, .6, [('riss', .45, 1.7)]), schuss_lawine=(.72, 1, [('wucht', .7, 1.5)]), schuss_firn=(.62, 1, [('fern', .8, 1.5), ('riss', .5, .9)]), schuss_foehn=(1.02, .9, [('riss', .6, 1.05)]), schuss_kauz=(1.42, .7, [('riss', .5, 1.35)]))


def plaene():
    o = {}
    for n in (J, P, W):
        t = open(f'{R}/js/{n}/klangplan.js', encoding='utf8').read(); i = t.index('"plan":') + 7; o[n] = json.JSONDecoder().raw_decode(t[i:])[0]
    t = open(f'{R}/js/tempel-zwei/kampagne/klang.js', encoding='utf8').read(); i = t.index('PLAN = ') + 7; o[Z] = json.JSONDecoder().raw_decode(t[i:])[0]; return o


if __name__ == '__main__':
    pl = plaene(); ton = {n: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/audio/{n}/effekte.mp3', '-f', 's16le', '-ac', '1', '-ar', str(RATE), '-'], check=True, capture_output=True).stdout, np.int16).astype(np.float32) / 32768 for n in pl}; teile = [np.zeros(int(.08 * RATE), np.float32)]; ort = {}; t = .08
    for name, (L, _, _) in LISTE.items():
        for s, a, d in L:
            k = (s, a, d)
            if k in ort: continue
            von, lang = pl[s][a]; lang = min(d, lang); x = ton[s][int(von * RATE):int((von + lang) * RATE)].copy(); n = min(len(x) // 3, int(.02 * RATE)); x[-n:] *= np.linspace(1, 0, n); x *= min(4, .82 / max(.05, np.abs(x).max())); teile += [x, np.zeros(int(.06 * RATE), np.float32)]; ort[k] = (round(t, 4), round(len(x) / RATE, 4)); t += len(x) / RATE + int(.06 * RATE) / RATE
    a = np.concatenate(teile); z = f'{R}/audio/kaltfront'; os.makedirs(z, exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ac', '1', '-ar', str(RATE), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '80k', f'{z}/vorlaeufig.mp3'], input=(np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes(), check=True)
    eigen = {}
    for f in sorted(os.listdir(z)):
        m = re.match(r'([A-Za-z_]+?)(?:-\d+)?\.(mp3|ogg|m4a|wav)$', f)
        if m and m[1] != 'vorlaeufig': eigen.setdefault(m[1], []).append('/audio/kaltfront/' + f)
    plan, laut = {}, {}; D = 'V'
    def eintrag(L, tempo): return [dict(datei=D, von=ort[k][0], lang=ort[k][1], tempo=tempo) for k in L]
    for n, (L, tempo, l) in LISTE.items():
        if n in eigen: plan[n] = [dict(datei=f) for f in eigen[n]]; laut[n] = 1
        else: plan[n] = eintrag(L, tempo); laut[n] = l
    lagen = {}
    for n, (tempo, l, M) in LAGEN.items():
        if n in eigen: plan[n] = [dict(datei=f) for f in eigen[n]]; laut[n] = 1
        else: plan[n] = eintrag(LISTE['knall'][0], tempo); laut[n] = l; lagen[n] = M
    zeile = lambda e: '{' + ', '.join(f'{k}: {"V" if v == "V" else json.dumps(v)}' for k, v in e.items()) + '}'
    o = ['// erzeugt von spiele-dev/kaltfront/bau/ton_buendeln.py: welcher Ausschnitt zu welchem Namen gehört.', "const V = '/audio/kaltfront/vorlaeufig.mp3';", 'export const PLAN = {'] + [f"  {n}: {{liste: [{', '.join(zeile(e) for e in L)}]" + (f", dazu: {json.dumps(lagen[n])}" if n in lagen else '') + '},' for n, L in plan.items()] + ['};', f'export const LAUT = {json.dumps(laut)};', f'export const EIGEN = {json.dumps(sorted(eigen))};', '']
    open(f'{R}/js/kaltfront/tonplan.js', 'w', encoding='utf8').write('\n'.join(o)); print('Ausschnitte', len(ort), 'Dauer', round(t, 1), 's', os.path.getsize(f'{z}/vorlaeufig.mp3') // 1000, 'kB, eigene:', sorted(eigen) or 'keine')
