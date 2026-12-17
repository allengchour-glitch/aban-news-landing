#!/usr/bin/env python3
"""teil_als_geraet.py — Teil/Ersatzteil/Zubehör als komplettes Gerät beschrieben (16.12.2026).

ANLASS: «Tiger Power FPV Racing Drohne» (15481842729345) stand für CHF 113.90 als komplette Drohne
«inklusive Akku, sofort einsatzbereit» im Shop; die CJ-Ware ist eine T-Motor F7 Mini Flugsteuerung
(Platine, 5.1 g, CJ-Name «Flight Controller Tiger Power FPV Racing Drone …»). Ein Käufer hätte eine
Platine bekommen. Die Groq-Übersetzung nahm die Gerätewörter aus dem CJ-Namen und liess das Teilwort weg.

REGEL (EINE Quelle: automation/data/teil_als_geraet_regel.json, JS-Zwilling teil_als_geraet.mjs):
  1. Der deutsche Titel BEHAUPTET ein Gerät: Klassenwort (Drohne, Beamer, Kamera …) nicht nach «für/zu»
     und kein Zubehörwort im Titel (Zubehörwörter nach «mit/inkl./und» zählen nicht: «Drohne mit Ersatzakku»).
  2. Signal b — CJ-Englischname trägt ein Teilwort (flight controller, motor, frame, PCB, case, lens,
     propeller, charger …), nicht nach «with/including/spare/and» und nicht in einer Merkmalsfloskel
     («brushless motor», «charging case», «dual lens», «battery life»).
  2b. Packliste der CJ-Beschreibung («Packing list: Rack * 1») nennt ein Teilwort und kein Gerätewort → stark.
       stark   = Teilwort in den ersten 3 Wörtern, direkt nach dem Gerätewort («Drone Propeller»)
                 — ODER Teilwort irgendwo + Signal a. (CJ-Kategorie «Accessories & Parts» allein
                 ist zu laut: CJ hängt «Accessories» an echte Geräte an — Astronaut-Lautsprecher 1.1 kg.)
  3. Signal a — Gewicht (Shopify-Variante oder CJ productWeight) > 0 und unter dem Klassen-Mindestgewicht.
       verdacht = nur a, oder nur ein schwaches b.
Rückgabe teil_als_geraet(titel, en, kat, gramm) → {'stufe': 'stark'|'verdacht'|'', 'klasse', 'grund'}.

AUFRUF
  python3 automation/teil_als_geraet.py --selbsttest          Kanarien (Exit 1 bei Abweichung)
  python3 automation/teil_als_geraet.py --wache [--stunden 48] Neue aktive CJ-Produkte (createdAt) mit
        Signal a+b prüfen; CJ-Name aus Caches, sonst CJ-API Zusatzkonto 2 (Deckel 120 Aufrufe/Lauf).
        Exit 0 = still, Exit 2 = ⚠️ Treffer (Zeile «TEIL-ALS-GERÄT: …»), Exit 3 = Messung unmöglich.
"""
import json, os, re, sys, time, urllib.request, urllib.error, urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HIER, 'data', 'teil_als_geraet_regel.json'), encoding='utf-8'))
KL = {k: (re.compile(v['de'], re.I), re.compile(v['en'], re.I), v['min_g']) for k, v in R['klassen'].items()}
ZUB = re.compile(R['zubehoer_de'], re.I)
FUER = re.compile(R['fuer_vor'], re.I)
MIT_DE = re.compile(R['mit_kontext_de'], re.I)
TEIL = re.compile(R['teil_en'], re.I)
MIT = re.compile(R['mit_kontext'], re.I)
NICHT = re.compile(R['nicht_teil_en'], re.I)
KAT = re.compile(R['kat_teil'], re.I)
KOPF = int(R.get('kopf_woerter', 3))
ENDE = re.compile(R['kompositum_ende'], re.I)
PACK = re.compile(R['packliste'], re.I | re.S)
GENERISCH = re.compile(R['geraet_generisch_en'], re.I)


def geraete_klasse(titel):
    """Klasse, die der Titel als Gerät behauptet, sonst None."""
    t = (titel or '').lower()
    for m in ZUB.finditer(t):
        if not MIT_DE.search(t[max(0, m.start() - 40):m.start()]):
            return None          # Titel sagt selbst Zubehör/Teil
    for k, (de, _en, _g) in KL.items():
        for m in de.finditer(t):
            if not ENDE.match(t, m.end()):
                continue         # «Laptopfach», «Kameratasche»: Gerätewort ist nur Wortanfang
            if FUER.search(t[max(0, m.start() - 40):m.start()]):
                continue         # «… für Drohnen» = Zubehör
            return k
    return None


def teil_treffer(en, klasse):
    """Liste (wort, kopf:bool) der Teilwörter im CJ-Namen nach Abzug von Merkmal-/mit-Kontext."""
    s = ' ' + re.sub(r'\s+', ' ', (en or '').lower()) + ' '
    s = NICHT.sub(lambda m: ' ' * len(m.group(0)), s)   # Positionen erhalten
    gen = KL[klasse][1] if klasse in KL else None
    raus = []
    kopf_ende = 0
    woerter = [m for m in re.finditer(r'\S+', s)]
    if len(woerter) >= KOPF:
        kopf_ende = woerter[KOPF - 1].end()
    else:
        kopf_ende = len(s)
    for m in TEIL.finditer(s):
        vor = s[max(0, m.start() - 40):m.start()]
        if MIT.search(vor):
            continue
        nach = s[m.end():m.end() + 6]
        direkt_nach_geraet = bool(gen and re.search(r'(?:' + gen.pattern + r')\s*$', vor.strip(), re.I))
        kopf = m.start() < kopf_ende or direkt_nach_geraet
        if m.group(0).strip().startswith('accessor') and m.start() >= kopf_ende:
            kopf = False         # «… Bluetooth Speaker Accessories» am Namensende = CJ-Katalograuschen (1.1-kg-Lautsprecher)
        raus.append((m.group(0).strip(), kopf))
    return raus


def packliste_teil(beschreibung, klasse):
    """Teilwort aus der CJ-Packliste, wenn sie KEIN Gerätewort der Klasse nennt, sonst ''."""
    t = re.sub(r'<[^>]+>', ' ', beschreibung or '')
    t = re.sub(r'\s+', ' ', t)
    m = PACK.search(t)
    if not m:
        return ''
    liste = re.split(r'product\s+image|\bnote\b', m.group(1), flags=re.I)[0].lower()
    if KL[klasse][1].search(liste) or GENERISCH.search(liste):
        return ''
    # NUR eine einzige Position zählt («Rack * 1»): CJ-Packlisten nennen oft nur das Zubehör und lassen das Gerät
    # weg («USB cable, screwdriver, battery, manual» bei einer echten 800-g-Drohne, gemessen 16.12.).
    teile = [x for x in re.split(r'[,+;/，]|\band\b|\*\s*\d+\s*\w*|\b[x×]\s*\d+\s*\w*|\b\d+\s*[x×*]', liste) if re.search(r'[a-z]{3}', x)]
    if len(teile) != 1 or len(teile[0].split()) > 3:
        return ''
    s = NICHT.sub(' ', teile[0])
    w = TEIL.search(s)
    return w.group(0).strip() if w else ''


def teil_als_geraet(titel, en='', kat='', gramm=None, beschreibung=''):
    k = geraete_klasse(titel)
    if not k:
        return {'stufe': '', 'klasse': None, 'grund': ''}
    pk = packliste_teil(beschreibung, k) if beschreibung else ''
    if pk:
        return {'stufe': 'stark', 'klasse': k, 'grund': 'packliste:' + pk}
    min_g = KL[k][2]
    klein = gramm is not None and 0 < float(gramm) < min_g
    tt = teil_treffer(en, k) if en else []
    kat_teil = bool(KAT.search(kat or ''))
    gr = []
    if tt: gr.append('cj-teil:' + '/'.join(w for w, _ in tt[:3]))
    if klein: gr.append(f'gewicht:{gramm:g}<{min_g}')
    if kat_teil and tt: gr.append('kat-teil')
    if any(kp for _, kp in tt) or (tt and klein):
        return {'stufe': 'stark', 'klasse': k, 'grund': ' '.join(gr)}
    if klein or tt:
        return {'stufe': 'verdacht', 'klasse': k, 'grund': ' '.join(gr)}
    return {'stufe': '', 'klasse': k, 'grund': ''}


def kanarien_fehler():
    f = []
    for t, en, kat, g, soll, besch in R['kanarien']:
        ist = teil_als_geraet(t, en, kat, g, besch)['stufe']
        if ist != soll:
            f.append((t, en, soll, ist))
    return f


# ---------- Wächter ----------
CACHE_DIRS = ['/tmp/cj_details_cache', os.environ.get('TEIL_CJ_CACHE', '/tmp/teil_als_geraet_cjcache')]
DECKEL = int(os.environ.get('TEIL_CJ_DECKEL', '120'))
_cj = {'n': 0, 't': 0.0}


def _cj_detail(pid=None, sku=None):
    key = ('CJ-' + pid) if pid else ('SKU-' + sku)
    for d in CACHE_DIRS:
        f = os.path.join(d, key + '.json')
        if os.path.exists(f):
            try:
                return json.load(open(f))
            except Exception:
                pass
    if _cj['n'] >= DECKEL:
        return None
    try:
        tok = json.load(open('/tmp/cj_konten_token.json'))['2']['accessToken']   # NUR Zusatzkonto 2
    except Exception:
        return None
    for _ in range(4):
        w = 1.25 - (time.time() - _cj['t'])
        if w > 0: time.sleep(w)
        _cj['t'] = time.time(); _cj['n'] += 1
        q = f'pid={pid}' if pid else 'productSku=' + urllib.parse.quote(sku)
        try:
            r = urllib.request.Request('https://developers.cjdropshipping.com/api2.0/v1/product/query?' + q,
                                       headers={'CJ-Access-Token': tok})
            d = json.load(urllib.request.urlopen(r, timeout=40))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(10); continue
            return None
        except Exception:
            return None
        if d.get('code') == 200:
            os.makedirs(CACHE_DIRS[-1], exist_ok=True)
            json.dump(d, open(os.path.join(CACHE_DIRS[-1], key + '.json'), 'w'))
        return d
    return None


def _cj_sku():
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    import cj_sku   # EINE Quelle für CJ-SKU-Formen (17.12.2026, Regel «eigene-cj-sku-regel» im zweiten Gehirn)
    return cj_sku


def basis_sku(s):
    """CJ-Produkt-SKU-Stamm für product/query?productSku=… (cj_sku.stamm), sonst None."""
    return _cj_sku().stamm(s)


def pid_aus_sku(skus):
    cs = _cj_sku()
    for s in skus:
        a = cs.abfrage(s)
        if a and a[0] == 'pid': return a[1], None
    for s in skus:
        b = basis_sku(s)
        if b: return None, b
    return None, None


def wache(stunden=48):
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    seit = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(time.time() - stunden * 3600))
    Q = '''query($c:String,$q:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor}
      nodes{id title createdAt variants(first:5){nodes{sku inventoryItem{measurement{weight{value unit}}}}}}}}'''
    cur, prod = None, []
    try:
        while True:
            d = gql(Q, {'c': cur, 'q': f'status:active created_at:>{seit}'})['products']
            prod += d['nodes']
            if not d['pageInfo']['hasNextPage']: break
            cur = d['pageInfo']['endCursor']
    except Exception as e:
        print(f'TEIL-ALS-GERÄT: unklar — Shopify {e}'[:160]); return 3
    stark, verd, geprueft = [], [], 0
    for p in prod:
        k = geraete_klasse(p['title'])
        if not k: continue
        skus = [v['sku'] or '' for v in p['variants']['nodes']]
        if not any(s.startswith('CJ') for s in skus): continue
        ws = []
        for v in p['variants']['nodes']:
            w = ((v.get('inventoryItem') or {}).get('measurement') or {}).get('weight') or {}
            if w.get('value'): ws.append(w['value'] * {'GRAMS': 1, 'KILOGRAMS': 1000, 'OUNCES': 28.35, 'POUNDS': 453.6}.get(w.get('unit'), 1))
        pid, b = pid_aus_sku(skus)
        d = _cj_detail(pid=pid) if pid else (_cj_detail(sku=b) if b else None)
        x = (d or {}).get('data') or {}
        g = max(ws) if ws else None
        try:
            cjg = float(x.get('productWeight') or 0)
        except Exception:
            cjg = 0
        if cjg and (g is None or cjg < g): g = cjg
        geprueft += 1
        u = teil_als_geraet(p['title'], x.get('productNameEn') or '', x.get('categoryName') or '', g, x.get('description') or '')
        zeile = f"{p['id'].split('/')[-1]} «{p['title'][:50]}» {u['grund']}"
        if u['stufe'] == 'stark': stark.append(zeile)
        elif u['stufe'] == 'verdacht': verd.append(zeile)
    if stark:
        print(f"TEIL-ALS-GERÄT: ⚠️ {len(stark)} neue CJ-Geräte sind laut CJ ein Teil ({stunden} h, {geprueft} geprüft, CJ {_cj['n']} Aufrufe)")
        for z in stark[:10]: print('  ', z)
        for z in verd[:5]: print('   verdacht', z)
        return 2
    print(f"TEIL-ALS-GERÄT: ok — {geprueft} neue Geräte-Titel ({stunden} h), 0 stark, {len(verd)} Verdacht, CJ {_cj['n']} Aufrufe")
    for z in verd[:5]: print('   verdacht', z)
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--selbsttest' in a:
        f = kanarien_fehler()
        for t, en, soll, ist in f: print(f'  ✗ «{t}» / «{en}» soll «{soll}», ist «{ist}»')
        print(f"Kanarien {len(R['kanarien']) - len(f)}/{len(R['kanarien'])}")
        sys.exit(1 if f else 0)
    if '--wache' in a:
        h = int(a[a.index('--stunden') + 1]) if '--stunden' in a else 48
        sys.exit(wache(h))
    print(__doc__)
