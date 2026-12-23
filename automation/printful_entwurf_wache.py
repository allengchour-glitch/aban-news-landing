#!/usr/bin/env python3
"""Printful-Entwürfe zu «Selbst gestalten»-Bestellungen: Druckdatei des Kunden einsetzen statt Muster (23.12.2026, Fall #1070).

ANLASS: Die Printful-App legt zu jeder bezahlten Bestellung sofort einen Entwurf an, aber mit der Musterdatei des Produkts («Dein Design»).
Das Kundenbild steht nur in den Bestelleigenschaften («🖼️ Druckdatei (default)»). Ohne Tausch würde das Muster gedruckt.
WAS: offene, bezahlte Bestellungen mit Druckdatei lesen, Entwurf bei Printful (external_id = Bestellnummer) vergleichen, mit SCHARF=1 die Datei tauschen
und zurücklesen. Es wird NIE bestätigt und nie bezahlt (kein /confirm): Der Betreiber gibt den Druck in Printful frei, dazu eine Meldung aufs Handy.
NICHT automatisch (nur Warnung): Stickerei/Strick/unbekannte Platzierung, fremder Datei-Host, doppelte Platzierung, kein passender Artikel, Status ≠ draft/failed.
Das Repo ist öffentlich: Dateiadressen und Kundendaten stehen weder in der Ausgabe noch in dropship/_printful_stand.json.
    python3 automation/printful_entwurf_wache.py              nur lesen + Stand schreiben
    SCHARF=1 python3 automation/printful_entwurf_wache.py     Datei im Entwurf tauschen
    python3 automation/printful_entwurf_wache.py --selbsttest [--mutation]
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
STAND = os.path.join(REPO, 'dropship/_printful_stand.json')
HOSTS = {'res.cloudinary.com', 'cdn.shopify.com'}
NAMEN = {'vorne': 'front', 'hinten': 'back', '': 'default'}
ERLAUBT = {'default', 'front', 'back', 'sleeve_left', 'sleeve_right', 'label_outside', 'front_large'}   # reine Druckflächen; Stickerei/Strick brauchen Garnfarben
GLEICH = {'front': 'default', 'default': 'default'}


def druckdateien(eigenschaften):
    """[{key,value}] → ({platzierung: url}, grund). grund ≠ '' = nicht automatisch."""
    aus = {}
    for a in eigenschaften or []:
        k = a.get('key') or ''
        if 'Druckdatei' not in k:
            continue
        m = re.search(r'\(([^)]*)\)', k); p = (m.group(1) if m else '').strip().lower()
        p = NAMEN.get(p, p); u = (a.get('value') or '').strip(); t = urllib.parse.urlsplit(u)
        if t.scheme != 'https' or t.hostname not in HOSTS:
            return {}, 'Datei-Adresse nicht erlaubt'
        if p not in ERLAUBT:
            return {}, f'Platzierung «{re.sub("[^a-z_ ]", "", p)[:30]}» von Hand'
        if GLEICH.get(p, p) in {GLEICH.get(x, x) for x in aus}:
            return {}, 'Platzierung doppelt'
        aus[p] = u
    return aus, ''


def dateien_im_entwurf(artikel):
    return {GLEICH.get(f.get('type') or 'default', f.get('type')): f.get('url') for f in artikel.get('files') or [] if f.get('type') != 'preview'}


def plane(positionen, auftrag):
    """positionen = [{id, attrs}] aus Shopify, auftrag = Printful-Auftrag oder None → (urteil, text, artikel-Liste für PUT oder None)."""
    soll = {}
    for p in positionen:
        d, grund = druckdateien(p['attrs'])
        if grund:
            return 'hand', grund, None
        if d:
            soll[str(p['id'])] = d
    if not soll:
        return 'ohne', '', None
    if not auftrag:
        return 'fehlt', 'kein Auftrag bei Printful', None
    art = {str(i.get('external_id')): i for i in auftrag.get('items') or []}
    if any(k not in art for k in soll):
        return 'hand', 'Artikel im Printful-Auftrag nicht gefunden', None
    falsch = [k for k, d in soll.items() if {GLEICH.get(p, p): u for p, u in d.items()} != dateien_im_entwurf(art[k])]
    if not falsch:
        return 'gut', 'Kundenbild drin', None
    if auftrag.get('status') not in ('draft', 'failed'):
        return 'falsch', f"Auftrag {auftrag.get('status')} OHNE Kundenbild", None
    neu = []
    for i in auftrag['items']:   # PUT ersetzt die Liste: jeden Artikel mitschicken, auch die ohne Druckdatei
        k = str(i.get('external_id')); d = soll.get(k)
        dat = [{'type': p, 'url': u} for p, u in d.items()] if k in falsch else [{'type': f['type'], 'id': f['id']} for f in i.get('files') or [] if f.get('type') != 'preview']
        e = {x: i[x] for x in ('id', 'external_id', 'variant_id', 'quantity', 'retail_price', 'name', 'sku') if i.get(x) is not None}
        opt = [o for o in i.get('options') or [] if o.get('value') not in (None, '', [])]
        neu.append({**e, 'files': dat, **({'options': opt} if opt else {})})
    return 'tauschen', 'Muster statt Kundenbild', neu


def pf(pfad, methode='GET', daten=None):
    q = urllib.request.Request('https://api.printful.com' + pfad, method=methode, data=json.dumps(daten).encode() if daten else None, headers={
        'Authorization': 'Bearer ' + os.environ['PRINTFUL_API_KEY'], 'X-PF-Store-Id': os.environ.get('PRINTFUL_STORE_ID', ''), 'User-Agent': 'curl/8', 'Content-Type': 'application/json'})
    try:
        return json.load(urllib.request.urlopen(q, timeout=30))['result']
    except urllib.error.HTTPError as e:
        if e.code == 404 and methode == 'GET':
            return None
        raise RuntimeError(f'Printful HTTP {e.code}')


def main():
    if not os.environ.get('PRINTFUL_API_KEY'):
        print('PRINTFUL-ENTWURF: unklar (kein Schlüssel)'); return 0
    sys.path.insert(0, HIER)
    from seo_autopilot import gql
    q = 'financial_status:paid AND status:open AND (fulfillment_status:unfulfilled OR fulfillment_status:partial OR fulfillment_status:in_progress)'
    r = gql('query($q:String!){orders(first:50,reverse:true,query:$q){nodes{name cancelledAt lineItems(first:50){nodes{legacyId:id currentQuantity customAttributes{key value}}}}}}', {'q': q})
    stand, scharf, melde = {}, os.environ.get('SCHARF') == '1', []
    for o in r['orders']['nodes']:
        nr = o['name'].lstrip('#')
        pos = [{'id': l['legacyId'].rsplit('/', 1)[-1], 'attrs': l['customAttributes']} for l in o['lineItems']['nodes'] if l['currentQuantity'] > 0]
        if o['cancelledAt'] or not any('Druckdatei' in (a.get('key') or '') for p in pos for a in p['attrs']):
            continue
        a = pf('/orders/@' + urllib.parse.quote(nr)); u, text, neu = plane(pos, a)
        if u == 'tauschen' and scharf:
            pf(f"/orders/{a['id']}", 'PUT', {'items': neu})
            for _ in range(5):
                time.sleep(4); a = pf(f"/orders/{a['id']}"); u, text, _n = plane(pos, a)
                if u == 'gut' and all(f.get('status') == 'ok' for i in a['items'] for f in i.get('files') or []):
                    break
        stand[nr] = {'urteil': u, 'status': (a or {}).get('status', ''), 'text': text, 'betrag': f"{a['costs']['total']} {a['costs']['currency']}" if a else '',
                     'fehler': re.sub(r'[^A-Za-zÄÖÜäöü .,-]', '', str((a or {}).get('error') or ''))[:60], 'id': (a or {}).get('id')}
        melde.append((nr, stand[nr]))
    json.dump(stand, open(STAND, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
    for nr, s in melde:
        t = zeile(s)
        print(f'PRINTFUL-ENTWURF: #{nr} {t}')
        if '⚠️' in t:
            try:
                from betreiber_push import senden
                senden(f"printful-{nr}-{s['urteil']}-{s['status']}", f'Bestellung #{nr} (Printful)', t.replace('⚠️ ', ''), f"https://www.printful.com/dashboard?order_id={s['id']}" if s['id'] else 'https://www.printful.com/dashboard', 'high', 'art')
            except Exception:
                pass
    if not melde:
        print('PRINTFUL-ENTWURF: nichts offen')
    return 0


def zeile(s):
    """Eine Zeile je Bestellung; auch die Bestell-Ampel zeigt sie."""
    if s['urteil'] == 'gut':
        if s['status'] == 'draft':
            return f"⚠️ Kundenbild drin, in Printful freigeben und bezahlen ({s['betrag']})"
        if s['status'] == 'failed':
            return f"⚠️ Kundenbild drin, Zahlung bei Printful gescheitert ({s['fehler'] or 'Karte prüfen'})"
        if s['status'] in ('onhold', 'canceled'):
            return f"⚠️ Printful: {s['status']}, dort nachsehen"
        return f"Printful: {'bezahlt, wartet auf Druck' if s['status'] == 'pending' else s['status']}"
    if s['urteil'] == 'tauschen':
        return '⚠️ Muster statt Kundenbild im Entwurf: nicht freigeben'
    return f"⚠️ {s['text']}: im Printful-Entwurf von Hand prüfen, nicht blind freigeben"


def selbsttest():
    U = 'https://res.cloudinary.com/x/a.png'; V = 'https://res.cloudinary.com/x/b.png'; M = 'https://files.cdn.printful.com/muster.png'
    D = lambda p, u=U: {'key': f'🖼️ Druckdatei ({p})' if p else '🖼️ Druckdatei', 'value': u}
    I = lambda k, *f, **z: {'id': 7, 'external_id': k, 'variant_id': 1, 'quantity': 2, 'files': [{'id': 9, 'type': t, 'url': u} for t, u in f] + [{'id': 8, 'type': 'preview', 'url': M}], **z}
    A = lambda st, *i: {'status': st, 'items': list(i)}
    P = lambda *a, k='11': [{'id': k, 'attrs': list(a)}]
    f = []
    def pr(n, ist, soll): f.append((n, ist == soll, ist))
    pr('Muster im Entwurf', plane(P(D('default')), A('draft', I('11', ('default', M))))[0], 'tauschen')
    pr('Kundenbild drin', plane(P(D('default')), A('draft', I('11', ('default', U))))[0], 'gut')
    pr('front = default', plane(P(D('Vorne')), A('draft', I('11', ('default', U))))[0], 'gut')
    pr('Rückseite fehlt', plane(P(D('front'), D('Hinten', V)), A('draft', I('11', ('front', U))))[0], 'tauschen')
    pr('Muster auf Rückseite bleibt übrig', plane(P(D('front')), A('draft', I('11', ('front', U), ('back', M))))[0], 'tauschen')
    pr('schon im Druck', plane(P(D('default')), A('inprocess', I('11', ('default', M))))[0], 'falsch')
    pr('schon bezahlt', plane(P(D('default')), A('pending', I('11', ('default', M))))[2], None)
    pr('Zahlung gescheitert', plane(P(D('default')), A('failed', I('11', ('default', M))))[0], 'tauschen')
    pr('Stickerei', plane(P(D('embroidery_chest_left')), A('draft', I('11', ('default', M))))[0], 'hand')
    pr('fremder Host', plane(P(D('default', 'https://boese.example/a.png')), A('draft', I('11', ('default', M))))[0], 'hand')
    pr('http', plane(P(D('default', U.replace('https', 'http'))), A('draft', I('11', ('default', M))))[0], 'hand')
    pr('doppelt', plane(P(D('front'), D('default', V)), A('draft', I('11', ('default', M))))[0], 'hand')
    pr('Artikel fehlt', plane(P(D('default')), A('draft', I('99', ('default', M))))[0], 'hand')
    pr('kein Auftrag', plane(P(D('default')), None)[0], 'fehlt')
    pr('ohne Druckdatei', plane(P({'key': 'x', 'value': 'y'}), None)[0], 'ohne')
    neu = plane(P(D('default')), A('draft', I('11', ('default', M), options=[{'id': 'a', 'value': []}, {'id': 'stitch_color', 'value': 'white'}]), I('12', ('default', V))))[2]
    pr('zweiter Artikel bleibt', [(x['external_id'], x['files']) for x in neu], [('11', [{'type': 'default', 'url': U}]), ('12', [{'type': 'default', 'id': 9}])])
    pr('Menge bleibt', neu[0]['quantity'], 2)
    pr('Option bleibt', neu[0]['options'], [{'id': 'stitch_color', 'value': 'white'}])
    S = lambda u, st, **z: {'urteil': u, 'status': st, 'text': 't', 'betrag': '1 USD', 'fehler': '', **z}
    pr('Entwurf mahnt', 'freigeben' in zeile(S('gut', 'draft')), True)
    pr('bezahlt ist still', '⚠️' in zeile(S('gut', 'pending')), False)
    pr('Zahlfehler mahnt', 'gescheitert' in zeile(S('gut', 'failed')), True)
    pr('Muster mahnt', 'nicht freigeben' in zeile(S('tauschen', 'draft')), True)
    pr('Halt mahnt', '⚠️' in zeile(S('gut', 'onhold')), True)
    q = open(os.path.abspath(__file__)).read()
    pr('nie bestätigen', bool(re.search(r"pf\([^\n]*confi" + "rm", q)), False)
    for n, ok, ist in f:
        if not ok: print('✗', n, ist)
    print(f"PRINTFUL-ENTWURF-SELBSTTEST: {sum(x[1] for x in f)}/{len(f)}")
    return 0 if all(x[1] for x in f) else 1


def mutation():
    import subprocess, tempfile
    q = open(os.path.abspath(__file__)).read()
    kopf, test = q.split('def selbsttest():', 1)
    M = [("t.scheme != 'https' or ", ''), (" or t.hostname not in HOSTS", ''), ("if p not in ERLAUBT:", "if False:"), ("in {GLEICH.get(x, x) for x in aus}", "in set()"),
         ("if any(k not in art for k in soll):", "if False:"), ("not in ('draft', 'failed')", "not in ('draft', 'failed', 'pending', 'inprocess')"), ("('draft', 'failed')", "('draft',)"),
         ("if k in falsch else", "if True else"), ("'quantity', ", ''), ("if o.get('value') not in (None, '', [])", ''), ("if f.get('type') != 'preview'}", '}'), ("if s['status'] == 'draft':", "if False:"),
         ("if s['status'] == 'failed':", "if False:"), ("if s['urteil'] == 'tauschen':", "if False:"), ("('onhold', 'canceled')", "()"), ("if not auftrag:", "if False:")]
    tot = 0
    for a, b in M:
        assert kopf.count(a) >= 1, a
        with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False) as t:
            t.write(kopf.replace(a, b, 1) + 'def selbsttest():' + test)
        r = subprocess.run([sys.executable, t.name, '--selbsttest'], capture_output=True, timeout=20); os.unlink(t.name)
        tot += r.returncode != 0
        if r.returncode == 0: print('überlebt:', a)
    print(f'MUTATION: {tot}/{len(M)} erkannt'); return 0 if tot == len(M) else 1


if __name__ == '__main__':
    sys.exit(mutation() if '--mutation' in sys.argv else selbsttest() if '--selbsttest' in sys.argv else main())
