#!/usr/bin/env python3
"""planer_karte.py — schon GEPLANTE Reels nachrüsten und prüfen (27.12.2026).

ANLASS (Betreiber 27.12.: «in youtube insta sind filme, kannst du auch produktbild ergänzen»): Neue Reels tragen Produktbild, Name und Preis
(produktkarte.py). Im Metricool-Planer standen aber schon rund 50 ältere Reels für die nächsten zwei Wochen, ohne Karte und ohne die neuen Tore
(Fremdmarke, gleiches Motiv wie das Shopbild, gleicher Film).

WEG je Reel, früheste Termine zuerst: produktkarte_lauf.bauen() (Karte + Meisterwerk-Tor + fremdmarke.py --karte)
  gelungen → CDN-Datei ersetzen, dann JEDEN geplanten Eintrag des Reels per PUT auf die neue Adresse setzen (die alte Adresse «?v=…» lieferte bei
             3 von 4 Messungen am 27.12. weiter das alte Video) und das Titelbild auf die Karte legen (nicht bei YouTube)
  gesperrt → social/_reel_sperre.tsv; der Planer-Prüfer (social_vorlauf.py --pruefen) zieht den Beitrag zurück und füllt den Platz neu
  sonst    → der Beitrag bleibt, wie er ist (Grund steht im Lauf)

  python3 automation/reel/planer_karte.py                 Trockenlauf: baut und prüft, ändert nichts
  SCHARF=1 python3 automation/reel/planer_karte.py        schreibt · NUR=cjreel-X einzeln · MAX=60 · BIS=2027-01-05
  python3 automation/reel/planer_karte.py --sperren cjreel-X «Grund»   von Hand gesehen: Film passt nicht zum Produkt
  SCHARF=1 python3 automation/reel/planer_karte.py --text cjreel-X «alter Satz» «neuer Satz»   Text in allen wartenden Beiträgen und in der Queue tauschen
  python3 automation/reel/planer_karte.py --selbsttest
"""
import concurrent.futures as cf, contextlib, csv, datetime as dt, fcntl, json, os, re, sys, urllib.error, urllib.parse, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HIER, '..', '..'))
os.chdir(REPO); sys.path[:0] = [HIER, os.path.join(REPO, 'automation')]
SPERRE = 'social/_reel_sperre.tsv'
NUMMERN = 'social/_planer_nummern.tsv'
SCHARF = os.environ.get('SCHARF') == '1'
VORLAUF_MIN = 40                                 # näher am Termin wird nichts mehr angefasst
BASE, NUTZER, MARKE = 'https://app.metricool.com/api', '4801419', '6227837'
BEHALTEN = ('id', 'uuid', 'publicationDate', 'text', 'firstCommentText', 'autoPublish', 'draft', 'shortener', 'smartLinkData', 'tiktokData', 'instagramData',
            'facebookData', 'youtubeData', 'mediaAltText')


def mc(pfad, methode='GET', body=None):
    import metricool_planer_wache as W
    url = f"{BASE}{pfad}{'&' if '?' in pfad else '?'}userId={NUTZER}&blogId={MARKE}"
    req = urllib.request.Request(url, method=methode, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'X-Mc-Auth': W.token(), 'Content-Type': 'application/json', 'User-Agent': 'luxestyle-planer/1'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: {e.read()[:260].decode("utf-8", "replace")}')
    try:
        return json.loads(t) if t.strip() else {}
    except ValueError:
        return t


def planer():
    a = dt.datetime.now(dt.timezone.utc)
    q = urllib.parse.urlencode({'start': a.strftime('%Y-%m-%dT00:00:00'), 'end': (a + dt.timedelta(days=24)).strftime('%Y-%m-%dT00:00:00'), 'timezone': 'Europe/Zurich'})
    return mc('/v2/scheduler/posts?' + q).get('data', [])


def termin(p):
    from zoneinfo import ZoneInfo
    d = p['publicationDate']
    return dt.datetime.fromisoformat(d['dateTime']).replace(tzinfo=ZoneInfo(d.get('timezone') or 'Europe/Zurich')).astimezone(dt.timezone.utc)


def netz(p):
    return '+'.join(x['network'] for x in p.get('providers') or [])


def auswahl(eintraege, zeilen, jetzt, fertig=()):
    """→ [(Zeile, [Einträge])] je Reel, frühester Termin zuerst. Nur wartende Videos eigener CJ-Reels, die weit genug weg sind."""
    je_id = {}
    for z in zeilen:
        for n in re.findall(r'\d{8,10}', z.get('post_url') or ''):
            je_id[n] = z
    g = {}
    for p in eintraege:
        z = je_id.get(str(p.get('id')))
        m = (p.get('media') or [''])[0] or ''
        if not z or not z['id'].startswith('cjreel-') or z['id'] in fertig or '.mp4' not in m or 'cdn.shopify.com' not in m:
            continue
        if any((x.get('status') or '') != 'PENDING' for x in p.get('providers') or []) or p.get('draft') or termin(p) < jetzt + dt.timedelta(minutes=VORLAUF_MIN):
            continue
        g.setdefault(z['id'], (z, []))[1].append(p)
    return sorted(((z, sorted(v, key=termin)) for z, v in g.values()), key=lambda x: termin(x[1][0]))


def put_koerper(p, url, cover_ms=0):
    """Der Eintrag wie er ist, nur mit neuem Video (und Titelbild). YouTube nimmt kein Titelbild an."""
    b = {k: p[k] for k in BEHALTEN if p.get(k) not in (None, [], {})}
    b['providers'] = [{'network': x['network']} for x in p['providers']]
    b['media'] = [url]
    if b.get('mediaAltText') in ([None], ['']):
        b.pop('mediaAltText')
    if cover_ms and 'youtube' not in netz(p):
        b['videoCoverMilliseconds'] = cover_ms
    return b


def eintrag_setzen(p, url, cover_ms):
    b = put_koerper(p, url, cover_ms); notiz = ''
    try:
        r = mc(f"/v2/scheduler/posts/{p['id']}", 'PUT', b)
    except RuntimeError as e:
        if 'videoCoverMilliseconds' not in b or not re.search(r'cover|thumbnail', str(e), re.I):
            raise
        b.pop('videoCoverMilliseconds'); notiz = ' (ohne Titelbild: abgelehnt)'
        r = mc(f"/v2/scheduler/posts/{p['id']}", 'PUT', b)
    d = r.get('data', r) if isinstance(r, dict) else {}
    return str(d.get('id') or p['id']), notiz


@contextlib.contextmanager
def pruefer_wartet():
    """Zwischen PUT und Nachtrag der neuen Nummer darf social_vorlauf.py --pruefen nicht lesen (hielte den Beitrag für verschwunden)."""
    import social_vorlauf as V
    with open(V.SPERRE_PRUEFER, 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def nummern_ersetzen(slots, paare):
    """{alt: neu} in den mc_ids der Slots; → Zahl der geänderten Slots (reine Funktion)."""
    n = 0
    for s in slots.values():
        neu = [paare.get(i, i) for i in s.get('mc_ids') or []]
        if neu != (s.get('mc_ids') or []):
            s['mc_ids'] = neu; n += 1
    return n


def nummer_nachtragen(alt, neu, rid=''):
    """GEMESSEN 27.12.: Metricool vergibt beim PUT eine NEUE Nummer (uuid und Termin bleiben). Steht im Plan noch die alte, gilt der Beitrag als
    verschwunden, der Platz wird neu gefüllt und es gibt einen Doppelpost. Darum sofort in Plan und Queue nachtragen."""
    alt, neu = str(alt), str(neu)
    if alt == neu:
        return
    import social_vorlauf as V
    from reel_neu_rendern import CSV, queue_umbauen
    plan = V.plan_laden()
    if nummern_ersetzen(plan['slots'], {int(alt): int(neu)}):
        war, V.SCHARF = V.SCHARF, True
        try:
            V.plan_speichern(plan)
        finally:
            V.SCHARF = war
    def aendern(rows):
        h = rows[0]; k = h.index('post_url'); n = 0
        for r in rows[1:]:
            if len(r) > k and re.search(rf'(?<!\d){alt}(?!\d)', r[k]):
                r[k] = re.sub(rf'(?<!\d){alt}(?!\d)', neu, r[k]); n += 1
        return rows if n else None
    queue_umbauen(CSV, aendern)
    leer = not os.path.exists(NUMMERN)
    with open(NUMMERN, 'a', encoding='utf-8') as f:
        if leer:
            f.write('zeit\tid\talte_nummer\tneue_nummer\n')
        f.write('\t'.join([dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), rid, alt, neu]) + '\n')


def sperren(rid, grund):
    neu = not os.path.exists(SPERRE)
    if not neu and any(z.split('\t')[1:2] == [rid] for z in open(SPERRE, encoding='utf-8')):
        return
    with open(SPERRE, 'a', encoding='utf-8') as f:
        if neu:
            f.write('zeit\tid\tgrund\n')
        f.write('\t'.join([dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), rid, re.sub(r'\s+', ' ', grund)[:240]]) + '\n')


def gesperrt():
    try:
        return {s[1]: s[2] for s in (z.rstrip('\n').split('\t') for z in open(SPERRE, encoding='utf-8')) if len(s) >= 3 and s[1] != 'id'}
    except OSError:
        return {}


def text_tauschen(rid, alt, neu):
    """27.12.2026: Der Autopilot plante ein Reel mit falschem Schutzversprechen ein. Film, Termin und Titelbild bleiben, nur der Satz wechselt."""
    from reel_neu_rendern import CSV, queue_umbauen
    zeilen = [z for z in csv.DictReader(open(CSV, encoding='utf-8')) if z['id'] == rid]
    nummern = set(re.findall(r'\d{8,10}', ' '.join(z.get('post_url') or '' for z in zeilen)))
    n = 0
    for p in planer():
        if str(p.get('id')) not in nummern or alt not in (p.get('text') or '') or any(x.get('status') != 'PENDING' for x in p['providers']):
            continue
        print(f"  {termin(p):%d.%m. %H:%M} {netz(p)} {p['id']}{'' if SCHARF else ' (Trockenlauf)'}"); n += 1
        if SCHARF:
            with pruefer_wartet():
                nid, notiz = eintrag_setzen({**p, 'text': p['text'].replace(alt, neu)}, p['media'][0], p.get('videoCoverMilliseconds') or 0)
                nummer_nachtragen(p['id'], nid, rid)
            print(f"    → {nid}{notiz}")
    if SCHARF:
        def aendern(rows):
            k, i = rows[0].index('caption'), rows[0].index('id'); m = 0
            for r in rows[1:]:
                if len(r) > k and r[i] == rid and alt in r[k]:
                    r[k] = r[k].replace(alt, neu); m += 1
            return rows if m else None
        queue_umbauen(CSV, aendern)
    print(f"TEXT {rid}: {n} geplante Beiträge {'geändert' if SCHARF else 'zu ändern'}")
    return n


def main():
    import produktkarte_lauf as pk
    import reel_neu_rendern as rn
    os.makedirs(pk.ARBEIT, exist_ok=True)
    zeilen = list(csv.DictReader(open('automation/reels_seed.csv', encoding='utf-8')))
    L = auswahl(planer(), zeilen, dt.datetime.now(dt.timezone.utc), set(gesperrt()) | {i for i in pk.erledigt()})
    if os.environ.get('NUR'):
        L = [x for x in L if x[0]['id'] == os.environ['NUR']]
    if os.environ.get('BIS'):
        L = [x for x in L if termin(x[1][0]).date().isoformat() <= os.environ['BIS']]
    L = L[:int(os.environ.get('MAX', '60'))]
    print(f"{len(L)} geplante Reels ohne Karte ({sum(len(v) for _, v in L)} Beiträge) · {'SCHARF' if SCHARF else 'Trockenlauf'}", flush=True)

    def eins(z, ps):
        m = re.search(r'luxestyle\.ch/products/([a-z0-9-]+)', z['caption'])
        p = pk.produkt(m[1]) if m else None
        if not p or p['status'] != 'ACTIVE':
            return z['id'], None, 'Produkt nicht gefunden' if not p else 'Status ' + p['status'], {}
        return pk.bauen({**z, 'video_url': ps[0]['media'][0]}, p)

    zahl = {'neu': 0, 'gesperrt': 0, 'bleibt': 0}
    with cf.ThreadPoolExecutor(int(os.environ.get('PARALLEL', '2'))) as ex:
        fut = {ex.submit(eins, z, ps): (z, ps) for z, ps in L}
        for f in cf.as_completed(fut):
            z, ps = fut[f]; wann = termin(ps[0]).strftime('%d.%m. %H:%M')
            try:
                rid, neu, was, j = f.result()
            except Exception as e:
                rid, neu, was, j = z['id'], None, f'Fehler {str(e)[:160]}', {}
            if not neu:
                art = 'gesperrt' if was.startswith('SPERRE ') else 'bleibt'; zahl[art] += 1
                print(f"  {'⛔' if art == 'gesperrt' else '–'} {wann} {rid} ({'/'.join(netz(p) for p in ps)}): {was}", flush=True)
                if SCHARF and art == 'gesperrt':
                    sperren(rid, was[7:])
                continue
            if not SCHARF:
                zahl['neu'] += 1; print(f"  ✓ {wann} {rid} ({'/'.join(netz(p) for p in ps)}): Karte ab {j['beginn_s']} s → {neu}", flush=True); continue
            try:
                url = rn.cdn_ersetzen(rid, rid[len('cjreel-'):], neu, ps[0]['media'][0])
                rn.zeile_ersetzen(rid, z['status'], z['status'], None, url)
                pk.merken(rid, True, j['beginn_s'], j['dauer_s'], j['bild'])
                cover = round((float(j['beginn_s']) + min(1.05, float(j['dauer_s']) * 0.6)) * 1000)
                teile = []
                for p in ps:
                    try:
                        with pruefer_wartet():
                            nid, notiz = eintrag_setzen(p, url, cover)
                            nummer_nachtragen(p['id'], nid, rid)
                        teile.append(f"{netz(p)} {p['id']}{'' if nid == str(p['id']) else ' → ' + nid}{notiz}")
                    except Exception as e:
                        teile.append(f"⚠️ {netz(p)} {p['id']}: {str(e)[:140]}")
                zahl['neu'] += 1; print(f"  ✅ {wann} {rid}: {' · '.join(teile)}", flush=True)
            except Exception as e:
                zahl['bleibt'] += 1; print(f"  ✗ {wann} {rid}: {str(e)[:180]} — alter Beitrag bleibt", flush=True)
    print(f"FERTIG: {zahl['neu']} mit Karte · {zahl['gesperrt']} gesperrt · {zahl['bleibt']} unverändert")


def selbsttest():
    f = []
    def g(n, ist, soll=True):
        if ist != soll:
            f.append(f'{n}: {ist!r} ≠ {soll!r}')
    j = dt.datetime(2026, 12, 27, 21, 0, tzinfo=dt.timezone.utc)
    e = lambda i, n, zeit, st='PENDING', m='https://cdn.shopify.com/a/reel_X.mp4?v=1', **k: {'id': i, 'providers': [{'network': n, 'status': st}], 'media': [m],
        'publicationDate': {'dateTime': zeit, 'timezone': 'Europe/Zurich'}, **k}
    z = lambda i, u: {'id': i, 'post_url': u, 'status': 'posted-tiktok', 'caption': ''}
    Z = [z('cjreel-A', 'metricool:479543336'), z('cjreel-B', 'metricool:478410541 fb:478410546'), z('bildreel-C', 'metricool:111111111'), z('cjreel-D', 'metricool:222222222')]
    E = [e(479543336, 'youtube', '2026-12-29T10:05:00'), e(478410546, 'facebook', '2026-12-28T12:15:00'), e(478410541, 'instagram', '2026-12-28T12:15:00'),
         e(111111111, 'youtube', '2026-12-29T10:05:00'), e(222222222, 'tiktok', '2026-12-27T22:30:00')]
    a = auswahl(E, Z, j)
    g('früheste zuerst, Bild-Reel und zu nahe fehlen', [x[0]['id'] for x in a], ['cjreel-B', 'cjreel-A'])
    g('beide Netze eines Reels', sorted(p['id'] for p in a[0][1]), [478410541, 478410546])
    g('fertige fehlen', [x[0]['id'] for x in auswahl(E, Z, j, {'cjreel-B'})], ['cjreel-A'])
    g('Fehlerstatus fehlt', auswahl([e(479543336, 'youtube', '2026-12-29T10:05:00', 'ERROR')], Z, j), [])
    g('fremde Ablage fehlt', auswahl([e(479543336, 'youtube', '2026-12-29T10:05:00', m='https://x.y/6227837-file-1.mp4')], Z, j), [])
    p = e(5, 'youtube', '2026-12-29T10:05:00', text='T', uuid='u', autoPublish=True, draft=False, mediaAltText=[None], youtubeData={'title': 't'}, creatorUserMail='x', hasNotReadNotes=False)
    b = put_koerper(p, 'NEU', 9000)
    g('YouTube ohne Titelbild', 'videoCoverMilliseconds' in b, False)
    g('Körper', (b['media'], b['id'], b['uuid'], b['providers'], b['youtubeData'], b['draft'], b['publicationDate']['dateTime']),
      (['NEU'], 5, 'u', [{'network': 'youtube'}], {'title': 't'}, False, '2026-12-29T10:05:00'))
    g('nichts Fremdes im Körper', {'creatorUserMail', 'hasNotReadNotes', 'mediaAltText'} & set(b), set())
    g('TikTok mit Titelbild', put_koerper(e(6, 'tiktok', '2026-12-29T10:05:00'), 'NEU', 9000)['videoCoverMilliseconds'], 9000)
    S = {'a': {'mc_ids': [1, 2]}, 'b': {'mc_ids': [3]}, 'c': {'mc_ids': []}}
    g('Nummer im Plan ersetzt', (nummern_ersetzen(S, {2: 9}), S['a']['mc_ids'], S['b']['mc_ids'], S['c']['mc_ids']), (1, [1, 9], [3], []))
    print('\n'.join(f) if f else 'SELBSTTEST OK (10 Fälle)'); return 1 if f else 0


if __name__ == '__main__':
    if '--sperren' in sys.argv:
        k = sys.argv.index('--sperren'); sperren(sys.argv[k + 1], sys.argv[k + 2]); print('gesperrt:', sys.argv[k + 1]); sys.exit(0)
    if '--text' in sys.argv:
        k = sys.argv.index('--text'); sys.exit(0 if text_tauschen(*sys.argv[k + 1:k + 4]) else 1)
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
