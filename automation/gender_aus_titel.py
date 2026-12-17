#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gender_aus_titel.py — Google-Feld `gender` aus dem TITEL korrigieren (14.08.2026)

BEFUND (dropship/FEHLERSUCHE-14-08.md):
  * 716 aktive Produkte tragen «Herren» oder «Damen» im Titel, im Metafeld
    mm-google-shopping.gender steht aber `unisex`.
  * 42 melden sogar das UMGEKEHRTE Geschlecht (35 Herrenartikel als female,
    7 Damenartikel als male).
  Alle stehen im Google-Kanal — dem einzigen Kanal mit belegten Klicks. Bei
  `unisex` fällt das Produkt aus den geschlechtsgefilterten Suchen heraus
  («Herrenschuhe»), bei einem umgekehrten Wert wird es aktiv der falschen
  Zielgruppe ausgespielt, was schlimmer ist als gar keine Angabe.

ZAHLEN AUS DEM PROBELAUF (Voll-Export vom 12.08., 31'500 aktive Produkte):
  4'548 aktive Produkte haben «herren»/«damen» im Titel.
  davon  3'778 gender stimmt bereits          → nicht angefasst
           656 gender=unisex, Titel eindeutig  → zu korrigieren
            41 gender UMGEKEHRT                → zu korrigieren
            32 gender-Feld fehlt ganz          → mitgesetzt (dieselbe Wahrheit)
            40 «Damen UND Herren» im Titel     → bewusst NICHT angefasst
  (Der Befund nennt 716/42; die Differenz sind Produkte, die zwischen
   Export-Schnappschuss und Lauf schon korrekt waren — deshalb wird jeder Fall
   VOR dem Schreiben live nachgelesen und nur bei echter Abweichung geschrieben.)

FEHLTREFFER AUS DEM PROBELAUF (deutsche Zusammensetzungen, Regel 3):
  * «Herrenlose, gerade geschnittene Lange Hose» (ID 15449471058305) —
    «herrenlos» heisst OHNE BESITZER, nicht «für Herren». Der erste Entwurf
    hätte diese Damenhose auf `male` gedreht. → Ausnahme AUSNAHME_RE.
  * «Damensonnenbrille», «Damenperlen My Imenso» standen live auf `male`,
    weil automation/gfeed_fill.py:23 nach 'mens' OHNE Wortgrenze sucht und
    «Da-MENS-onnenbrille» / «My I-MENS-o» das enthalten (dieselbe Falle wie
    «IPL» in «L-IPL-iner»). Dieses Skript sucht nur "herren"/"damen" — der
    Substring 'mens' wird nie benutzt.
  * Geprüft und HARMLOS: alle 336 seltenen Wortformen im Katalog
    («Damenblau», «Damenlacke», «Herrenhalsband», «Haremsdamenkostüm»,
    «Herren-Haar- & Augenbrauenfärbe») sind echte Geschlechtsangaben.
    Es gibt im Katalog kein «Scheren-/Röhren-»-Wort, das «herren» enthält.

ENTSCHEIDUNGEN:
  * «Damen- und Herren»-Artikel (40 Stück) bleiben unangetastet — sie sind
    unisex; der Auftrag sagt ausdrücklich, dass sie bleiben. Auch die, die
    heute male/female tragen, werden NICHT gedreht (ausserhalb des Auftrags).
  * Es wird ausschliesslich das Metafeld geschrieben. Titel, Tags, Status und
    Kanalzugehörigkeit bleiben unberührt. Nichts wird gelöscht (Regel 2).
  * Ledger wird nach JEDER Zeile geflusht (Regel 5) und nur bei einer echten
    API-Antwort geschrieben (Regel 6) — ein Timeout lässt den Fall offen.

QUELLE MITREPARIERT (Regel 7) — sonst entsteht der Fehler täglich neu:
  * automation/cj_category_fill.mjs — leitete gender NUR aus den Tags ab und
    prüfte 'damen' vor 'herren'; ein falscher Tag `damen` an einem Herren-
    artikel gewann. Liest jetzt zuerst den Titel (mit denselben Regeln wie
    hier) und fällt erst danach auf die Tags zurück.
  * automation/gfeed_fill.py — 'mens' ohne Wortgrenze entfernt, Titel-Vorrang
    und «Damen und Herren» → unisex eingebaut.

NACHTRAG 16.12.2026 (Klasse Google-Geschlecht Mode): Bulk-Messung 63'906 aktive, davon 34'605 Mode (Google-Kategorie Apparel oder
Luggage & Bags): 352 meldeten ein Geschlecht gegen den Titel — 181 «Männer-…» auf unisex, 117 Damen/Frauen/Kleid/Rock/BH auf unisex,
49 ohne Feld, 4 Männer-Armbänder auf female, 1 «Denim-Kleid» auf male. Der Wächter oben prüfte nur Unisex-Titel und Herren→female.
Neue Regel geschlecht_mode() (= lib/gender_titel.mjs im Importer, Kanarien lib/gender_titel_faelle.json): zusätzlich «Männer/Maenner»,
«Frauen» als ganzes Wort und Kleid/Rock/BH → female (ohne Kleidung/Kleider, Barock, Schlafrock, Rock'n'Roll, ROCK, Familie/Puppe/Anzug).
Gilt NUR für Mode-Produkte (Tierkleid, «Kaffeetasse für Frauen» bleiben). --pruefen zählt die Klasse mit, --unisex korrigiert sie mit
(Deckel MODE_DECKEL=500) — so übernimmt die bestehende Tageszeile im Aufseher die Wache ohne Neustart.
         python3 automation/gender_aus_titel.py --mode [--dry]   (nur die Mode-Klasse, live)
         python3 automation/gender_aus_titel.py --selbsttest     (Kanarien Python + JS)

AUFRUF:  python3 automation/gender_aus_titel.py --dry      (zeigt nur)
         python3 automation/gender_aus_titel.py            (schreibt)
         python3 automation/gender_aus_titel.py --unisex [--dry]   (nur Titel mit «Unisex», live gesucht)
         python3 automation/gender_aus_titel.py --pruefen  (Wächter: zählt nur, schreibt nichts, Exit 1 bei Befund)

NACHTRAG 13.10.2026 (Kauf-Strecke Klasse 5, dropship/KAUFSTRECKE-SEITEN-2026-10-13.md): 50 von 168 Produkten mit «Unisex»
im Titel standen auf `female` (Editor-Shirt «Unisex T-Shirt» → Google-Geschlecht weiblich, Brotkrumen «Damen»). Regel jetzt:
\bunisex\b im Titel → `unisex` (geht vor Herren/Damen). Schreibt mit Altwert ins Ledger dropship/_gender_aus_titel_alt.tsv
(Rückweg), lässt Werbetest-Sperre und Aurora aus. --pruefen meldet «GENDER-TITEL: n Unisex-Titel ≠ unisex · m Herren-Titel
auf female» — läuft täglich (Aufseher), erfasst damit auch Neuimporte.
"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SHOP = 'au3j0y-hq.myshopify.com'
URL = f'https://{SHOP}/admin/api/2026-01/graphql.json'
TOK = os.environ.get('SHOPIFY_ADMIN_TOKEN') or (open('/tmp/cj_shop_token.txt').read().strip() if os.path.exists('/tmp/cj_shop_token.txt') else '')
NS, KEY = 'mm-google-shopping', 'gender'
LEDGER = os.path.join(os.path.dirname(__file__), '..', 'dropship', '_gender_aus_titel.txt')
EXPORT = '/tmp/export.jsonl'
DRY = '--dry' in sys.argv

# «herrenlos» = ohne Besitzer. Einzige im Katalog belegte Zusammensetzung, in
# der «herren» kein Geschlecht meint. Vor der Suche herausgeschnitten.
AUSNAHME_RE = re.compile(r'herrenlos', re.I)
HERREN_RE = re.compile(r'herren', re.I)
DAMEN_RE = re.compile(r'damen', re.I)
UNISEX_RE = re.compile(r'\bunisex\b', re.I)


def geschlecht_aus_titel(titel):
    """male / female / None. None heisst: Titel sagt es nicht eindeutig."""
    t = AUSNAHME_RE.sub(' ', titel or '')
    h, d = bool(HERREN_RE.search(t)), bool(DAMEN_RE.search(t))
    if UNISEX_RE.search(t):
        return 'unisex'      # 13.10.2026: Titel sagt selbst unisex → Google-Feld unisex (vorher: nicht angefasst, 50× female)
    if h and d:
        return None          # «Damen- und Herren» → unisex, bleibt
    if h:
        return 'male'
    if d:
        return 'female'
    return None


def gql(query, variables=None, versuche=5):
    """Gibt nur bei einer ECHTEN Antwort data zurück, sonst None (Regel 6)."""
    body = json.dumps({'query': query, 'variables': variables or {}})
    grund = ''
    for n in range(versuche):
        r = subprocess.run(['curl', '-s', '--max-time', '45', '-X', 'POST', URL,
                            '-H', 'X-Shopify-Access-Token: ' + TOK,
                            '-H', 'Content-Type: application/json',
                            '-d', body], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except Exception as e:  # noqa: BLE001
            grund = f'keine JSON-Antwort (curl Exit {r.returncode}): {type(e).__name__} {r.stderr.strip()[:80]}'
            time.sleep(2 + 2 * n)
            continue
        try:                                  # 16.12.2026: Eimer-Etikette für Massen-Schreiber
            from eimer_etikette import nachlauf
            nachlauf(d)
        except Exception as e:  # noqa: BLE001  — Eimer-Etikette ist Kür, der Grund wird aber festgehalten
            grund = f'eimer_etikette: {type(e).__name__}: {e}'[:120]
        if d.get('data') is not None and not any(
                'hrottl' in str(e) for e in d.get('errors', [])):
            return d['data']
        grund = str(d.get('errors') or 'keine Daten')[:120]
        time.sleep(3 + 3 * n)
    print(f'gender_aus_titel.gql: keine Antwort nach {versuche} Versuchen — {grund}', file=sys.stderr)
    return None


def kandidaten_live(seit):
    """Kandidaten direkt aus dem Shop holen — für Ware, die JÜNGER ist als der
    Export-Schnappschuss. Genau das war nötig: zwei Tage nach dem Export standen
    bereits 162 neue Produkte mit falschem gender im Katalog, weil der Importer
    den Fehler bis zur Reparatur täglich weiter erzeugte."""
    q = ('query($c:String){products(first:100,after:$c,query:"status:active '
         'created_at:>=%s"){pageInfo{hasNextPage endCursor}nodes{id title '
         'm:metafield(namespace:"%s",key:"%s"){value}}}}' % (seit, NS, KEY))
    ids, c = [], None
    while True:
        d = gql(q, {'c': c})
        if d is None:
            print('  ! Live-Suche ohne Antwort — Rest bleibt offen')
            break
        p = d['products']
        for n in p['nodes']:
            soll = geschlecht_aus_titel(n['title'])
            if soll and (n.get('m') or {}).get('value') != soll:
                ids.append(n['id'])
        if not p['pageInfo']['hasNextPage']:
            break
        c = p['pageInfo']['endCursor']
    return ids


AUSNAHMEN = {'gid://shopify/Product/15422934647169'}     # Aurora = Google-Ads-Testprodukt
ALT_LEDGER = os.path.join(os.path.dirname(__file__), '..', 'dropship', '_gender_aus_titel_alt.tsv')


def live_suche(suche):
    """[(id, titel, ist, soll)] aller aktiven Produkte zur Shopify-Suche, deren Titel-Geschlecht vom Metafeld abweicht."""
    q = ('query($c:String,$q:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor}nodes{id title '
         'm:metafield(namespace:"%s",key:"%s"){value}}}}' % (NS, KEY))
    out, c = [], None
    while True:
        d = gql(q, {'c': c, 'q': 'status:active AND (%s)' % suche})
        if d is None:
            raise RuntimeError('Live-Suche ohne Antwort')
        p = d['products']
        for n in p['nodes']:
            soll = geschlecht_aus_titel(n['title'])
            ist = (n.get('m') or {}).get('value')
            out.append((n['id'], n['title'], ist, soll))
        if not p['pageInfo']['hasNextPage']:
            return out
        c = p['pageInfo']['endCursor']


# ── 16.12.2026: Mode-Klasse (Zwilling von lib/gender_titel.mjs) ──────────────────────────────────────────────
M_HER = re.compile(r'\bherren|\bm(?:ä|ae)nner', re.I)   # 16.12. Prüfer: Komposita «Männerarmband» zählen (\b hält «Schneemänner» draussen)
M_DAM = re.compile(r'\bdamen|\bfrauen', re.I)   # «Frauensneaker» zählt
M_FAMILIE = re.compile(r'eltern|familie|partnerlook|pärchen|puppe|anzug|weihnachtsbaum', re.I)
M_KLEID = re.compile(r'kleid(?:chen)?(?![a-zäöüß])', re.I)
M_ROCK_WEG = re.compile(r"(?:ba|schutz|geh|morgen|haus|schotten|schlaf|punk|hard|glam|baum|hawaii|bast)rock(?![a-zäöüß])|"
                        r"rock\s*(?:['’&]|n(?![a-zäöüß])|and\b|roll|biker|band|star|musik|music|stil|style)", re.I)
M_ROCK = re.compile(r'rock(?![a-zäöüß])', re.I)
M_BH = re.compile(r'(?<![A-Za-zÄÖÜäöüß])BH(?![A-Za-zÄÖÜäöüß])')
FAELLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib', 'gender_titel_faelle.json')
MODE_DECKEL = int(os.environ.get('MODE_DECKEL', '500'))


def geschlecht_mode(titel):
    """male / female / unisex / None — für Mode-Produkte. None = Titel nicht eindeutig, nichts schreiben."""
    t = AUSNAHME_RE.sub(' ', titel or '')
    if UNISEX_RE.search(t):
        return 'unisex'
    h, d = bool(M_HER.search(t)), bool(M_DAM.search(t))
    if h and d:
        return None
    if h:
        return 'male'
    if d:
        return 'female'
    if M_FAMILIE.search(t):
        return None
    r = M_ROCK_WEG.sub(' ', t)
    if M_KLEID.search(t) or (M_ROCK.search(r) and 'ROCK' not in r) or (M_BH.search(t) and not re.search(r'baby', t, re.I)):
        return 'female'
    return None


def ist_mode(gk, cat):
    """Mode = Google-Kategorie bzw. Shopify-Kategorie «Apparel & Accessories» oder «Luggage & Bags»."""
    g, c = (gk or ''), (cat or '')
    return g.startswith('Apparel') or g.startswith('Luggage') or c.startswith('Apparel') or c.startswith('Luggage')


MODE_SUCHE = ' OR '.join('title:*%s*' % w for w in ('damen', 'Damen', 'herren', 'Herren', 'frauen', 'Frauen', 'männer',
                                                     'Männer', 'maenner', 'Maenner', 'kleid', 'Kleid', 'rock', 'Rock', 'BH'))


def mode_befunde():
    """[(id, titel, ist, soll)] aktiver Mode-Produkte, deren gender dem Titel widerspricht.
    Bulk-Export aller aktiven (die Shopify-Titelsuche findet nur WORTANFÄNGE: «Sommerkleid», «Faltenrock» fehlten
    gemessen 54 von 341). Nur wenn der Bulk scheitert, die Titelsuche als Notweg (meldet dann ehrlich weniger)."""
    try:
        return mode_befunde_bulk()
    except Exception as e:  # noqa: BLE001
        print(f'  ! Bulk für Mode-Klasse gescheitert ({type(e).__name__}: {str(e)[:80]}) — Notweg Titelsuche (nur Wortanfänge)')
        return mode_befunde_suche()


def mode_befunde_bulk():
    import tempfile
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from bulk_laden import bulk_laden
    q = ('{products(query:"status:active"){edges{node{id title m:metafield(namespace:"%s",key:"%s"){value} '
         'gk:metafield(namespace:"%s",key:"google_product_category"){value} category{fullName}}}}}' % (NS, KEY, NS))
    d = gql('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}', {'q': q})
    if d is None or d['bulkOperationRunQuery']['userErrors']:
        raise RuntimeError(str((d or {}).get('bulkOperationRunQuery', {}).get('userErrors', 'keine Antwort'))[:120])
    bid = d['bulkOperationRunQuery']['bulkOperation']['id']
    for _ in range(180):
        time.sleep(5)
        n = gql('query($id:ID!){node(id:$id){... on BulkOperation{status url errorCode}}}', {'id': bid})
        n = (n or {}).get('node') or {}
        if n.get('status') not in (None, 'CREATED', 'RUNNING'):
            break
    if n.get('status') != 'COMPLETED' or not n.get('url'):
        raise RuntimeError(f'Bulk {n.get("status")} {n.get("errorCode")}')
    ziel = os.path.join(tempfile.gettempdir(), 'gender_mode_bulk.jsonl')
    if not bulk_laden(n['url'], ziel):
        raise RuntimeError('Bulk-Datei nicht geladen')
    out = []
    with open(ziel, encoding='utf-8') as f:
        for z in f:
            r = json.loads(z)
            if not ist_mode((r.get('gk') or {}).get('value'), (r.get('category') or {}).get('fullName')):
                continue
            soll = geschlecht_mode(r.get('title'))
            ist = (r.get('m') or {}).get('value')
            if soll and ist != soll:
                out.append((r['id'], r['title'], ist, soll))
    return out


def mode_befunde_suche():
    """Notweg: Shopify-Titelsuche (findet nur Wortanfänge)."""
    q = ('query($c:String,$q:String){products(first:200,after:$c,query:$q){pageInfo{hasNextPage endCursor}nodes{id title '
         'm:metafield(namespace:"%s",key:"%s"){value} gk:metafield(namespace:"%s",key:"google_product_category"){value} '
         'category{fullName}}}}' % (NS, KEY, NS))
    out, c, gesehen = [], None, set()
    while True:
        d = gql(q, {'c': c, 'q': 'status:active AND (%s)' % MODE_SUCHE})
        if d is None:
            raise RuntimeError('Mode-Suche ohne Antwort')
        p = d['products']
        for n in p['nodes']:
            if n['id'] in gesehen:
                continue
            gesehen.add(n['id'])
            if not ist_mode((n.get('gk') or {}).get('value'), (n.get('category') or {}).get('fullName')):
                continue
            soll = geschlecht_mode(n['title'])
            ist = (n.get('m') or {}).get('value')
            if soll and ist != soll:
                out.append((n['id'], n['title'], ist, soll))
        if not p['pageInfo']['hasNextPage']:
            return out
        c = p['pageInfo']['endCursor']


def mode_korrigieren(dry):
    """Mode-Klasse schreiben (Deckel, Werbetest-Sperre, Aurora), Altwert-Ledger, Rücklesen per nodes(ids:)."""
    try:
        from werbetest_sperre import gesperrt
    except Exception:  # noqa: BLE001
        def gesperrt(_):
            return False
    bef = [x for x in mode_befunde() if x[0] not in AUSNAHMEN and not gesperrt(x[0])]
    print(f'MODE: {len(bef)} Befunde (Deckel {MODE_DECKEL}) · {"TROCKEN" if dry else "SCHARF"}')
    bef = bef[:MODE_DECKEL]
    if dry:
        for pid, t, ist, soll in bef:
            print(f'  [DRY] {pid.split("/")[-1]} {ist} -> {soll} | {t[:64]}')
        return 0
    ok = fehl = 0
    for j in range(0, len(bef), 25):
        teil = bef[j:j + 25]
        r = gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){metafields{id} userErrors{field message}}}',
                {'m': [{'ownerId': pid, 'namespace': NS, 'key': KEY, 'type': 'single_line_text_field', 'value': soll}
                       for pid, _, _, soll in teil]})
        if r is None or r['metafieldsSet']['userErrors']:
            print('  ! Paket nicht geschrieben:', (r or {}).get('metafieldsSet', {}).get('userErrors', 'keine Antwort'))
            fehl += len(teil)
            continue
        z = gql('query($ids:[ID!]!){nodes(ids:$ids){... on Product{id m:metafield(namespace:"%s",key:"%s"){value}}}}' % (NS, KEY),
                {'ids': [x[0] for x in teil]})
        zurueck = {n['id']: (n.get('m') or {}).get('value') for n in ((z or {}).get('nodes') or []) if n}
        with open(ALT_LEDGER, 'a', encoding='utf-8') as alt_led:
            for pid, t, ist, soll in teil:
                if zurueck.get(pid) == soll:
                    ok += 1
                    alt_led.write('\t'.join([time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), pid, str(ist), soll,
                                              ('mode ' + t).replace('\t', ' ')[:90]]) + '\n')
                else:
                    fehl += 1
                    print(f'  ! Rücklesen {pid.split("/")[-1]}: {zurueck.get(pid)} statt {soll}')
    print(f'MODE FERTIG: {ok} korrigiert und zurückgelesen · {fehl} offen')
    return 1 if fehl else 0


def selbsttest():
    import json as _j
    faelle = _j.load(open(FAELLE, encoding='utf-8'))['faelle']
    rot = [(t, s, geschlecht_mode(t)) for t, s in faelle if geschlecht_mode(t) != s]
    for t, s, i in rot:
        print(f'ROT  {t!r}: {i} statt {s}')
    assert ist_mode('Apparel & Accessories > Clothing', None) and ist_mode(None, 'Luggage & Bags > Backpacks')
    assert not ist_mode('Animals & Pet Supplies > Pet Apparel', 'Home & Garden')
    print(f'gender_aus_titel (Python): {len(faelle) - len(rot)}/{len(faelle)} grün')
    js = subprocess.run(['/opt/node22/bin/node', os.path.join(os.path.dirname(FAELLE), 'gender_titel_test.mjs')],
                        capture_output=True, text=True)
    print(js.stdout.strip()[-200:])
    return 1 if rot or js.returncode else 0


def pruefen():
    """Wächter (13.10.2026): Unisex-Titel ohne unisex, Herren-Titel (ohne Damen/Unisex) auf female. Schreibt nichts."""
    try:
        uni = [x for x in live_suche('title:*unisex* OR title:*Unisex*') if x[3] == 'unisex' and x[2] != 'unisex']
        her = [x for x in live_suche('title:*Herren* OR title:*herren*') if x[3] == 'male' and x[2] == 'female']
        mode = mode_befunde()          # 16.12.2026: Mode-Klasse (Männer/Frauen/Kleid/Rock/BH, alle Richtungen)
    except Exception as e:  # noqa: BLE001
        print(f'⚠️ GENDER-TITEL: unklar ({type(e).__name__}: {str(e)[:80]})')
        return 1
    zeile = (f'GENDER-TITEL: {len(uni)} Unisex-Titel ≠ unisex · {len(her)} Herren-Titel auf female · '
             f'{len(mode)} Mode-Titel ≠ gender')
    print(('⚠️ ' if uni or her or mode else '') + zeile + (' → python3 automation/gender_aus_titel.py --unisex' if uni or mode else ''))
    for x in (uni + her + mode)[:10]:
        print(f'   {x[0].split("/")[-1]} {x[2]} → {x[3]} | {x[1][:60]}')
    return 1 if uni or her or mode else 0


def kandidaten():
    """IDs aus dem Export vorauswählen — die Wahrheit kommt danach live."""
    ids = []
    if not os.path.exists(EXPORT):
        return ids
    for line in open(EXPORT):
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get('status') != 'ACTIVE':
            continue
        soll = geschlecht_aus_titel(d.get('title') or '')
        if not soll:
            continue
        mf = {m['key']: m['value'] for m in (d.get('mf') or {}).get('nodes', [])}
        if mf.get(KEY) != soll:
            ids.append(d['id'])
    return ids


def main():
    if '--pruefen' in sys.argv:
        sys.exit(pruefen())
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    if '--mode' in sys.argv:
        sys.exit(mode_korrigieren(DRY))
    erledigt = set()
    if os.path.exists(LEDGER):
        erledigt = set(open(LEDGER).read().split())
    if '--unisex' in sys.argv:          # 13.10.2026: nur Unisex-Titel, live; Ledger-Sperre gilt hier nicht
        kand = [x[0] for x in live_suche('title:*unisex* OR title:*Unisex*') if x[3] == 'unisex' and x[2] != 'unisex']
        erledigt = set()
    else:
        kand = kandidaten()
    try:
        from werbetest_sperre import gesperrt
    except Exception:  # noqa: BLE001
        def gesperrt(_):
            return False
    kand = [i for i in kand if i not in AUSNAHMEN and not gesperrt(i)]
    seit = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--seit=')), None)
    if seit:
        kand += kandidaten_live(seit)
    offen = [i for i in dict.fromkeys(kand) if i not in erledigt]
    print(f'Kandidaten: {len(offen)} offen ({len(erledigt)} im Ledger)')

    led = None if DRY else open(LEDGER, 'a')
    geaendert = zaehler_stimmt = zaehler_weg = 0
    for i in range(0, len(offen), 40):
        gruppe = offen[i:i + 40]
        d = gql('query($ids:[ID!]!){nodes(ids:$ids){... on Product{id title status '
                'm:metafield(namespace:"%s",key:"%s"){value}}}}' % (NS, KEY),
                {'ids': gruppe})
        if d is None:
            print('  ! keine Antwort für diese Gruppe — bleibt offen')
            continue
        schreiben, protokoll = [], []
        for p in d.get('nodes', []):
            if not p:
                zaehler_weg += 1
                continue
            if p.get('status') != 'ACTIVE':
                zaehler_weg += 1
                continue
            soll = geschlecht_aus_titel(p['title'])       # LIVE-Titel, nicht Export
            ist = (p.get('m') or {}).get('value')
            if not soll or ist == soll:
                zaehler_stimmt += 1
                continue
            schreiben.append({'ownerId': p['id'], 'namespace': NS, 'key': KEY,
                              'type': 'single_line_text_field', 'value': soll})
            protokoll.append((p['id'], ist, soll, p['title']))
        if not schreiben:
            continue
        if DRY:
            for pid, ist, soll, t in protokoll:
                print(f'  [DRY] {pid.split("/")[-1]} {ist} -> {soll} | {t[:64]}')
            geaendert += len(schreiben)
            continue
        # metafieldsSet nimmt HÖCHSTENS 25 Felder pro Aufruf. Grössere Pakete
        # scheitern mit «Exceeded the maximum metafields input limit of 25»;
        # der erste scharfe Lauf verlor so 18 Gruppen (sie blieben dank
        # Regel 6 korrekt offen und wurden im zweiten Lauf nachgeholt).
        for j in range(0, len(schreiben), 25):
            teil, prot = schreiben[j:j + 25], protokoll[j:j + 25]
            r = gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m)'
                    '{metafields{id} userErrors{field message}}}', {'m': teil})
            if r is None:
                print('  ! Schreiben ohne Antwort — Paket bleibt offen')
                continue
            fehler = r['metafieldsSet']['userErrors']
            if fehler:
                print('  ! userErrors:', fehler[:3])
                continue
            with open(ALT_LEDGER, 'a', encoding='utf-8') as alt_led:
                for pid, ist, soll, t in prot:
                    led.write(pid + '\n')
                    led.flush()                               # Regel 5
                    alt_led.write('\t'.join([time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), pid, str(ist), soll,
                                              t.replace('\t', ' ')[:90]]) + '\n')   # 13.10.2026: Altwert = Rückweg
                    geaendert += 1
        print(f'  {geaendert} geschrieben … zuletzt {protokoll[-1][3][:50]}')
    if led:
        led.close()
    print(f'FERTIG: {geaendert} korrigiert | {zaehler_stimmt} stimmten live schon '
          f'| {zaehler_weg} nicht mehr aktiv/weg')
    if '--unisex' in sys.argv:          # 16.12.2026: dieselbe Tageszeile korrigiert die Mode-Klasse mit (Deckel MODE_DECKEL)
        mode_korrigieren(DRY)


if __name__ == '__main__':
    main()
