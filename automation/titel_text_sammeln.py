#!/usr/bin/env python3
"""titel_text_sammeln.py — prüft die Ausgabe des Ablaufs titel-text-schreiben und legt sie für texte_von_hand.py ab.

  python3 automation/titel_text_sammeln.py --paket ORDNER P      ein Paket prüfen (ruft der Schreiber selbst auf)
  python3 automation/titel_text_sammeln.py ORDNER ZIEL.jsonl [EXPORT.jsonl]   alle Pakete sammeln; doppelte Titel (untereinander und im Bestand) unterscheiden
  python3 automation/titel_text_sammeln.py --selbsttest"""
import sys, os, re, json, glob, collections
FLOSKEL = re.compile(r'\b(hochwertig\w*|perfekt\w*|ideal\w*|stilvoll\w*|elegant\w*|hingucker|sorgt für|sorgen für|unverzichtbar\w*|zuverlässig\w*|langlebig\w*|must-have|edel|edle[rsn]?|trendig\w*|multifunktional\w*)\b', re.I)
SCHLUSS = 'Lieferung 10–20 Werktage, 30 Tage Rückgabe.'
norm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss'))

def maengel(z):
    if z.get('lassen') or z.get('verboten'): return []
    F = []; t = z.get('titel') or ''; k = z.get('kopf') or ''; P = z.get('punkte') or []; s = z.get('seo_text') or ''; st = z.get('seo_titel') or ''
    if not 18 <= len(t) <= 65: F.append(f'Titel {len(t)} Zeichen')
    if len(t) > 55 and not st: F.append('seo_titel fehlt (Titel über 55)')
    if len(st) > 55: F.append(f'seo_titel {len(st)}')
    if not 30 <= len(k) <= 480: F.append(f'Kopf {len(k)} Zeichen')
    if not 2 <= len(P) <= 6: F.append(f'{len(P)} Punkte')
    if not 100 <= len(s) <= 158 or not s.endswith(SCHLUSS): F.append(f'seo_text {len(s)} Zeichen' + ('' if s.endswith(SCHLUSS) else ', falscher Schluss'))
    a = ' '.join([t, k, *P, *(x for w in z.get('wissen') or [] for x in w), s.replace(SCHLUSS, ''), st])
    if 'ß' in a: F.append('ß')
    if re.search(r'\s[–—-]\s', a): F.append('Gedankenstrich')
    m = FLOSKEL.search(a)
    if m: F.append('Floskel «' + m.group(0) + '»')
    if re.search(r'<[a-z/]', a, re.I): F.append('HTML im Text')
    if re.search(r'\b(CJ|Lieferant|Datenblatt|Dropship\w*)\b', a): F.append('Lieferantenwort')
    if re.search(r'\d\s?x\s?\d', a): F.append('x statt × bei Massen')
    if re.search(r'\d,\d', a): F.append('Dezimalkomma')
    if t.count(',') > 2: F.append('zu viele Kommas im Titel')
    return F

def lade(f):
    L = []
    for n, z in enumerate(open(f, encoding='utf-8'), 1):
        if z.strip():
            try: L.append(json.loads(z))
            except Exception as e: print(f'  Zeile {n}: kein JSON ({e})'); L.append(None)
    return L

def paket(o, p):
    E = lade(f'{o}/ein_{p}.jsonl'); A = lade(f'{o}/aus_{p}.jsonl') if os.path.exists(f'{o}/aus_{p}.jsonl') else []
    f = sum(a is None for a in A); A = [a for a in A if a]; ids = collections.Counter(a.get('id') for a in A); nr = {e['id']: e['nr'] for e in E}; T = collections.defaultdict(list)
    for a in A:
        if a.get('id') not in nr: print('  fremde id', a.get('id')); f += 1; continue
        m = maengel(a)
        if m: print(f"  nr {nr[a['id']]} {a['id']}: " + ' · '.join(m)); f += 1
        if a.get('titel'): T[norm(a['titel'])].append(nr[a['id']])
    for t, n in T.items():
        if len(n) > 1: print('  gleicher Titel bei nr', n); f += 1
    for i, n in ids.items():
        if n > 1: print('  doppelt:', i); f += 1
    fehlt = [e['nr'] for e in E if e['id'] not in ids]
    if fehlt: print('  fehlt nr', fehlt[:40], '…' if len(fehlt) > 40 else ''); f += 1
    print(f'Paket {p}: {len(A)} von {len(E)} Artikeln, ' + ('sauber' if not f else f'{f} Mängel')); return f

def anhang(e):
    """Unterscheidungsmerkmal aus der Auswahl: Grössenspanne oder Zahl der Farben/Motive."""
    for n, V in (e.get('auswahl') or {}).items():
        V = [v for v in V if v != '…']
        if re.search(r'gr(ö|oe)sse', n, re.I) and len(V) > 1 and all(len(v) <= 5 for v in (V[0], V[-1])): return f', {V[0]} bis {V[-1]}'
    for n, V in (e.get('auswahl') or {}).items():
        if len(V) > 1 and '…' not in V and re.search(r'farbe|motiv|muster|modell', n, re.I): return f", {len(V)} {'Motive' if re.search('motiv|muster', n, re.I) else 'Modelle' if re.search('modell', n, re.I) else 'Farben'}"
    return ''

def sammeln(o, ziel, export):
    bestand = collections.Counter()
    if export:
        for z in open(export, encoding='utf-8'):
            x = json.loads(z)
            if 'title' in x: bestand[norm(x['title'])] += 1
    E, A = {}, []
    for f in sorted(glob.glob(f'{o}/ein_*.jsonl')): E.update({e['id']: e for e in lade(f)})
    for f in sorted(glob.glob(f'{o}/aus_*.jsonl')): A += [a for a in lade(f) if a and a.get('id') in E]
    raus = [a for a in A if a.get('verboten')]; lassen = sum(bool(a.get('lassen')) for a in A); gut, schlecht, bild, gesehen, dop = [], 0, [], collections.Counter(), 0
    for a in A:
        if a.get('verboten') or a.get('lassen'): continue
        if maengel(a): schlecht += 1; continue
        alt = norm(E[a['id']]['titel']); t = a['titel']
        belegt = lambda x: gesehen[norm(x)] or (bestand[norm(x)] - (norm(x) == alt)) > 0
        if belegt(t):
            n = anhang(E[a['id']]); dop += 1
            if n and len(t + n) <= 70 and t.count(',') < 2 and not belegt(t + n): t += n
        gesehen[norm(t)] += 1
        z = {'id': a['id'], 'titel': t, 'kopf': a['kopf'], 'punkte': a['punkte'], 'seo_titel': a.get('seo_titel') or (t if len(t) <= 55 else a['titel']), 'seo_text': a['seo_text']}
        if len(z['seo_titel']) > 55: z['seo_titel'] = a['titel'][:55].rsplit(' ', 1)[0].rstrip(',')
        if a.get('wissen'): z['wissen'] = a['wissen']
        gut.append(z)
        if a.get('hauptbild'): bild.append({'id': a['id'], 'hauptbild': a['hauptbild']})
    open(ziel, 'w', encoding='utf-8').write(''.join(json.dumps(z, ensure_ascii=False) + '\n' for z in gut))
    json.dump({'verboten': [{'id': a['id'], 'grund': a['verboten'], 'titel': E[a['id']]['titel']} for a in raus], 'hauptbild': bild}, open(ziel + '.rest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(A)} von {len(E)} Artikeln · {len(gut)} zu schreiben · {lassen} bleiben · {len(raus)} gemeldet als verboten · {schlecht} mit Mängeln · {dop} gleiche Titel · {len(bild)} mit besserem Hauptbild')

def selbsttest():
    g = {'id': '1', 'titel': 'Strickjacke für Damen mit Knöpfen', 'kopf': 'Strickjacke zum Durchknöpfen. Du wählst Farbe und Grösse.', 'punkte': ['a', 'b', 'c'], 'seo_text': 'Strickjacke für Damen mit Knopfleiste und zwei Taschen, in vier Farben und den Grössen S bis XL. ' + SCHLUSS}
    F = [('gut', {}, 0), ('kurz', {'titel': 'Jacke'}, 1), ('ß', {'kopf': 'Große Jacke zum Durchknöpfen für Damen.'}, 1), ('Floskel', {'punkte': ['hochwertige Naht', 'b', 'c']}, 1), ('Strich', {'kopf': 'Strickjacke – zum Durchknöpfen für dich.'}, 1), ('Schluss', {'seo_text': g['seo_text'].replace('Rückgabe.', 'Rückgabe')}, 1),
         ('lang', {'titel': 'Strickjacke für Damen mit Knöpfen, Taschen und langem Schnitt'}, 1), ('Masse', {'kopf': 'Decke 45x45 cm für das Sofa und die Bank.'}, 1), ('Komma', {'kopf': 'Decke 2,5 cm dick für das Sofa und die Bank.'}, 1), ('lassen', {'lassen': True, 'titel': 'x'}, 0), ('verboten', {'verboten': 'Messer', 'titel': 'x'}, 0)]
    ok = sum(bool(maengel({**g, **d})) == bool(s) for _, d, s in F)
    for n, d, s in F:
        if bool(maengel({**g, **d})) != bool(s): print('✗', n, maengel({**g, **d}))
    H = [({'auswahl': {'Grösse': ['S', 'M', 'L']}}, ', S bis L'), ({'auswahl': {'Farbe': ['Rot', 'Blau']}}, ', 2 Farben'), ({'auswahl': {'Farbe': ['Rot']}}, ''), ({'auswahl': {'Motiv': ['1', '2', '3']}}, ', 3 Motive')]
    ok += sum(anhang(e) == s for e, s in H); n = len(F) + len(H); print(f'Selbsttest: {ok}/{n}'); sys.exit(0 if ok == n else 1)

if __name__ == '__main__':
    A = sys.argv[1:]
    if '--selbsttest' in A: selbsttest()
    elif A and A[0] == '--paket': sys.exit(1 if paket(A[1], A[2]) else 0)
    elif len(A) >= 2: sammeln(A[0], A[1], A[2] if len(A) > 2 else None)
    else: print(__doc__)
