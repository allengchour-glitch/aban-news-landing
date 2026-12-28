#!/usr/bin/env python3
"""titel_text_sammeln.py — prüft die Ausgabe des Ablaufs titel-text-schreiben und legt sie für texte_von_hand.py ab.

  python3 automation/titel_text_sammeln.py --paket ORDNER P      ein Paket prüfen (ruft der Schreiber selbst auf)
  python3 automation/titel_text_sammeln.py ORDNER ZIEL.jsonl [EXPORT.jsonl]   alle Pakete sammeln; doppelte Titel (untereinander und im Bestand) unterscheiden
     dazu ZIEL.jsonl.massnahmen.jsonl (Auswahlwerte, Google-Material → massnahmen.py), ZIEL.jsonl.bilder.jsonl (besseres Hauptbild → handentscheide.py) und ZIEL.jsonl.rest.json (verboten, melden)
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

MELDEN = {'doppelt', 'wahl-fehlt', 'stecker', 'funk', 'fremdes-bild', 'lieferumfang', 'gesundheit', 'anderes'}

def zusatz(z, e):
    """Mängel der freiwilligen Felder fakten, auswahl_neu und melden, gemessen an der Artikelkarte e."""
    F = []
    if z.get('fakten') is not None:
        if not isinstance(z['fakten'], dict): F.append('fakten ist kein Objekt')
        else:
            for k, w in z['fakten'].items():
                if not isinstance(w, str): F.append(f'fakten «{k}»: Wert ist kein Text')
                elif not re.search(rf'(?<![\wäöüÄÖÜ]){re.escape(k)}:', e.get('fakten') or ''): F.append(f'fakten «{k}» steht nicht auf der Karte')
                elif 'ß' in w or re.search(r'\d,\d|\d\s?x\s?\d', w): F.append(f'fakten «{k}»: Schreibweise «{w}»')
    for u in z.get('auswahl_neu') or []:
        V = (e.get('auswahl') or {}).get(u.get('feld'))
        if V is None: F.append(f"auswahl_neu: Feld «{u.get('feld')}» gibt es nicht"); continue
        W = u.get('werte') or {}; offen = '…' in V; fremd = [a for a in W if a not in V]
        if fremd and not offen: F.append(f'auswahl_neu: Wert «{fremd[0]}» gibt es nicht')
        neu = [W.get(v, v).strip().lower() for v in V if v != '…']
        if len(set(neu)) < len(neu): F.append(f"auswahl_neu: zwei gleiche Werte im Feld «{u.get('feld')}»")
        for w in [*W.values(), u.get('feld_neu') or 'x']:
            if not w.strip() or len(w) > 60 or 'ß' in w or re.search(r'\d,\d', w): F.append(f'auswahl_neu: «{w}»')
        if not W and not u.get('feld_neu'): F.append('auswahl_neu ohne Änderung')
    for m in z.get('melden') or []:
        if not (isinstance(m, list) and len(m) == 2 and m[0] in MELDEN and str(m[1]).strip()): F.append(f'melden: {str(m)[:60]} (erlaubt: {", ".join(sorted(MELDEN))})')
    if z.get('hauptbild') is not None and z['hauptbild'] not in range(2, 1 + max(4, len(e.get('bild_ids') or []))): F.append(f"hauptbild {z['hauptbild']}")
    B, weg = len(e.get('bild_ids') or []), z.get('bild_weg') or []                            # [[Bildnummer, Grund], …]: Zusatzbild mit fremder Marke, Heilversprechen, fremder Adresse
    for w in weg:
        if not (isinstance(w, list) and len(w) == 2 and w[0] in range(1, B + 1) and str(w[1]).strip()): F.append(f'bild_weg: {str(w)[:60]} (erlaubt: [Bildnummer, "Grund"])')
    N = {w[0] for w in weg if isinstance(w, list) and w}
    if weg and len(N) >= B: F.append('bild_weg: es bleibt kein Bild übrig')
    if z.get('hauptbild') in N: F.append(f"hauptbild {z['hauptbild']} soll gleichzeitig weg")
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
    f = sum(a is None for a in A); A = [a for a in A if a]; ids = collections.Counter(a.get('id') for a in A); nr = {e['id']: e['nr'] for e in E}; K = {e['id']: e for e in E}; T = collections.defaultdict(list)
    for a in A:
        if a.get('id') not in nr: print('  fremde id', a.get('id')); f += 1; continue
        m = maengel(a) + zusatz(a, K[a['id']])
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
    raus = [a for a in A if a.get('verboten')]; lassen = sum(bool(a.get('lassen')) for a in A); gut, schlecht, bild, gesehen, dop, mass, melden = [], 0, [], collections.Counter(), 0, [], []
    for a in A:
        e = E[a['id']]; melden += [{'id': a['id'], 'titel': a.get('titel') or e['titel'], 'art': m[0], 'was': m[1]} for m in a.get('melden') or [] if not zusatz({'melden': [m]}, e)]
        if a.get('verboten'): continue
        g = (a.get('fakten') or {}).get('Material')
        if not zusatz(a, e) and (a.get('auswahl_neu') or g is not None):
            mass.append({'id': a['id'], 'grund': 'Titel-Bild-Abgleich: Auswahl oder Material passt nicht zur Ware', **({'umbenennen': a['auswahl_neu']} if a.get('auswahl_neu') else {}), **({'google': {'material': g}} if g is not None else {})})
        h, w, B = a.get('hauptbild'), a.get('bild_weg') or [], e.get('bild_ids') or []
        if (h or w) and not zusatz({'hauptbild': h, 'bild_weg': w}, e) and len(B) >= (h or 1):
            weg = {x[0] for x in w}; h = h or (next(n for n in range(1, len(B) + 1) if n not in weg) if 1 in weg else None)
            bild.append({'id': a['id'], **({'erstes': B[h - 1]} if h else {}), **({'bilder_weg': [B[n - 1] for n in sorted(weg)]} if weg else {}),
                         'grund': 'Titel-Bild-Abgleich: ' + ('Bild entfernt, ' + ', '.join(str(x[1]) for x in w) if w else 'dieses Bild zeigt die Ware klarer')})
        if a.get('lassen'):
            if a.get('fakten') and not zusatz(a, e): gut.append({'id': a['id'], 'fakten': a['fakten']})
            continue
        if maengel(a) or zusatz(a, e): schlecht += 1; continue
        alt = norm(E[a['id']]['titel']); t = a['titel']
        belegt = lambda x: gesehen[norm(x)] or (bestand[norm(x)] - (norm(x) == alt)) > 0
        if belegt(t):
            n = anhang(E[a['id']]); dop += 1
            if n and len(t + n) <= 70 and t.count(',') < 2 and not belegt(t + n): t += n
        gesehen[norm(t)] += 1
        z = {'id': a['id'], 'titel': t, 'kopf': a['kopf'], 'punkte': a['punkte'], 'seo_titel': a.get('seo_titel') or (t if len(t) <= 55 else a['titel']), 'seo_text': a['seo_text']}
        if len(z['seo_titel']) > 55: z['seo_titel'] = a['titel'][:55].rsplit(' ', 1)[0].rstrip(',')
        if a.get('wissen'): z['wissen'] = a['wissen']
        if a.get('fakten'): z['fakten'] = a['fakten']
        gut.append(z)
    open(ziel, 'w', encoding='utf-8').write(''.join(json.dumps(z, ensure_ascii=False) + '\n' for z in gut))
    json.dump({'verboten': [{'id': a['id'], 'grund': a['verboten'], 'titel': E[a['id']]['titel']} for a in raus], 'melden': melden}, open(ziel + '.rest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for endung, L in (('massnahmen', mass), ('bilder', bild)): open(f'{ziel}.{endung}.jsonl', 'w', encoding='utf-8').write(''.join(json.dumps(z, ensure_ascii=False) + '\n' for z in L))
    print(f'{len(A)} von {len(E)} Artikeln · {len(gut)} zu schreiben · {lassen} bleiben · {len(raus)} gemeldet als verboten · {schlecht} mit Mängeln · {dop} gleiche Titel · {len(bild)} mit besserem Hauptbild · {len(mass)} Auswahl/Material · {len(melden)} Meldungen')

def selbsttest():
    g = {'id': '1', 'titel': 'Strickjacke für Damen mit Knöpfen', 'kopf': 'Strickjacke zum Durchknöpfen. Du wählst Farbe und Grösse.', 'punkte': ['a', 'b', 'c'], 'seo_text': 'Strickjacke für Damen mit Knopfleiste und zwei Taschen, in vier Farben und den Grössen S bis XL. ' + SCHLUSS}
    F = [('gut', {}, 0), ('kurz', {'titel': 'Jacke'}, 1), ('ß', {'kopf': 'Große Jacke zum Durchknöpfen für Damen.'}, 1), ('Floskel', {'punkte': ['hochwertige Naht', 'b', 'c']}, 1), ('Strich', {'kopf': 'Strickjacke – zum Durchknöpfen für dich.'}, 1), ('Schluss', {'seo_text': g['seo_text'].replace('Rückgabe.', 'Rückgabe')}, 1),
         ('lang', {'titel': 'Strickjacke für Damen mit Knöpfen, Taschen und langem Schnitt'}, 1), ('Masse', {'kopf': 'Decke 45x45 cm für das Sofa und die Bank.'}, 1), ('Komma', {'kopf': 'Decke 2,5 cm dick für das Sofa und die Bank.'}, 1), ('lassen', {'lassen': True, 'titel': 'x'}, 0), ('verboten', {'verboten': 'Messer', 'titel': 'x'}, 0)]
    ok = sum(bool(maengel({**g, **d})) == bool(s) for _, d, s in F)
    for n, d, s in F:
        if bool(maengel({**g, **d})) != bool(s): print('✗', n, maengel({**g, **d}))
    H = [({'auswahl': {'Grösse': ['S', 'M', 'L']}}, ', S bis L'), ({'auswahl': {'Farbe': ['Rot', 'Blau']}}, ', 2 Farben'), ({'auswahl': {'Farbe': ['Rot']}}, ''), ({'auswahl': {'Motiv': ['1', '2', '3']}}, ', 3 Motive')]
    ok += sum(anhang(e) == s for e, s in H)
    e = {'fakten': 'Produktdetails Material: Glas Gewicht: ca. 180 g', 'auswahl': {'Farbe': ['Rot', 'Blau'], 'Modell': ['A', '…']}, 'bild_ids': ['1', '2', '3']}
    Z = [('Fakt', {'fakten': {'Material': 'Keramik', 'Gewicht': ''}}, 0), ('Fakt fremd', {'fakten': {'Muster': 'Karo'}}, 1), ('Fakt Zahl', {'fakten': {'Gewicht': 'ca. 1,5 kg'}}, 1), ('Fakt Teilwort', {'fakten': {'terial': 'x'}}, 1),
         ('Wert', {'auswahl_neu': [{'feld': 'Farbe', 'werte': {'Rot': 'Dunkelrot'}}]}, 0), ('Wert fremd', {'auswahl_neu': [{'feld': 'Farbe', 'werte': {'Grün': 'x'}}]}, 1), ('Wert gleich', {'auswahl_neu': [{'feld': 'Farbe', 'werte': {'Rot': 'blau'}}]}, 1),
         ('Feld fremd', {'auswahl_neu': [{'feld': 'Grösse', 'werte': {'Rot': 'x'}}]}, 1), ('Feld neu', {'auswahl_neu': [{'feld': 'Farbe', 'feld_neu': 'Motiv'}]}, 0), ('nichts', {'auswahl_neu': [{'feld': 'Farbe'}]}, 1), ('gekürzte Liste', {'auswahl_neu': [{'feld': 'Modell', 'werte': {'Z': 'Gross'}}]}, 0),
         ('melden', {'melden': [['stecker', 'US-Stecker im Bild']]}, 0), ('melden Art', {'melden': [['egal', 'x']]}, 1), ('Bild', {'hauptbild': 3}, 0), ('Bild 1', {'hauptbild': 1}, 1), ('Bild 5', {'hauptbild': 5}, 1),
         ('Bild weg', {'bild_weg': [[3, 'fremdes Logo']]}, 0), ('Bild weg ohne Grund', {'bild_weg': [[3, ' ']]}, 1), ('Bild weg fremd', {'bild_weg': [[4, 'x']]}, 1), ('alle weg', {'bild_weg': [[1, 'x'], [2, 'x'], [3, 'x']]}, 1), ('Hauptbild weg', {'hauptbild': 2, 'bild_weg': [[2, 'x']]}, 1)]
    for n, d, s in Z:
        if bool(zusatz(d, e)) != bool(s): print('✗', n, zusatz(d, e))
    ok += sum(bool(zusatz(d, e)) == bool(s) for _, d, s in Z)
    import tempfile, contextlib
    with tempfile.TemporaryDirectory() as o:
        T = {'kopf': g['kopf'], 'punkte': g['punkte'], 'seo_text': g['seo_text']}
        open(o + '/ein_1.jsonl', 'w', encoding='utf-8').write(''.join(json.dumps({'nr': i, 'id': str(i), 'titel': 'Alt', **e}, ensure_ascii=False) + '\n' for i in range(1, 6)))
        L = [{'id': '1', 'titel': 'Strickjacke für Damen mit Knöpfen', **T, 'fakten': {'Material': 'Keramik'}, 'auswahl_neu': [{'feld': 'Farbe', 'werte': {'Rot': 'Dunkelrot'}}], 'hauptbild': 2, 'melden': [['doppelt', 'gleich wie 2']]},
             {'id': '2', 'lassen': True, 'fakten': {'Gewicht': ''}}, {'id': '3', 'verboten': 'Messer', 'hauptbild': 2}, {'id': '4', 'titel': 'Strickjacke für Damen mit Zopfmuster', **T, 'fakten': {'Muster': 'x'}}, {'id': '5', 'lassen': True, 'bild_weg': [[1, 'Logo'], [3, 'Werbung']]}]
        open(o + '/aus_1.jsonl', 'w', encoding='utf-8').write(''.join(json.dumps(z, ensure_ascii=False) + '\n' for z in L))
        with contextlib.redirect_stdout(None): sammeln(o, o + '/z.jsonl', None)
        liest = lambda x: [json.loads(z) for z in open(o + '/z.jsonl' + x, encoding='utf-8')]; r = json.load(open(o + '/z.jsonl.rest.json', encoding='utf-8'))
        P = [('Texte', [(z['id'], z.get('fakten')) for z in liest('')], [('1', {'Material': 'Keramik'}), ('2', {'Gewicht': ''})]), ('Massnahmen', [(z['id'], z.get('google'), bool(z.get('umbenennen'))) for z in liest('.massnahmen.jsonl')], [('1', {'material': 'Keramik'}, True)]),
             ('Bilder', [(z['id'], z.get('erstes'), z.get('bilder_weg')) for z in liest('.bilder.jsonl')], [('1', '2', None), ('5', '2', ['1', '3'])]), ('Rest', ([z['id'] for z in r['verboten']], [z['art'] for z in r['melden']]), (['3'], ['doppelt']))]
        for n, a, s in P:
            if a != s: print('✗', n, a, s)
        ok += sum(a == s for _, a, s in P)
    n = len(F) + len(H) + len(Z) + len(P); print(f'Selbsttest: {ok}/{n}'); sys.exit(0 if ok == n else 1)

if __name__ == '__main__':
    A = sys.argv[1:]
    if '--selbsttest' in A: selbsttest()
    elif A and A[0] == '--paket': sys.exit(1 if paket(A[1], A[2]) else 0)
    elif len(A) >= 2: sammeln(A[0], A[1], A[2] if len(A) > 2 else None)
    else: print(__doc__)
