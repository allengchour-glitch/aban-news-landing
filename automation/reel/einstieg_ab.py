#!/usr/bin/env python3
"""einstieg_ab.py — gepaarte Messung «Einstiegsbild alt gegen neu» am Urteil der Gemini-Jury (16.12.2026).

Dieselbe Quelle, dieselbe Musik, derselbe Text, dieselbe Caption — nur SCHNITT_EINSTIEG=alt bzw. neu (automation/reel/einstieg.py).
Jedes Reel geht durch automation/gemini_jury.py (Schwelle unverändert 7,0, Mehrheit im Grenzband). Ergebnis je Paar als Zeile in
dropship/_reel_einstieg_ab.tsv (Datum, Kennung, Arm, ok, Schnitt, erstes_bild, Gründe) — nichts wird gepostet, keine Queue, kein Ledger.

Quellen: Shopify-Produktvideos (ACTIVE, ≥ CHF 14.90, Video-Medium) — sie liegen dauerhaft im CDN und kosten keine CJ-Punkte.
  python3 automation/reel/einstieg_ab.py --n 12 [--samen 1612] [--arbeit /tmp/einstieg_ab]
"""
import argparse, json, os, random, re, subprocess, sys, time, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, '..', '..'))
LEDGER = os.path.join(REPO, 'dropship', '_reel_einstieg_ab.tsv')
SHOP = 'au3j0y-hq.myshopify.com'
MUSIK = ['luxe-cinematic-house.wav', 'luxe-house2.wav', 'luxe-hype2.wav', 'luxe-epic-glamour.wav', 'luxe-epic-tech.wav',
         'luxe-hype1.wav', 'luxe-house1.wav', 'luxe-epic-warm.wav']


def gql(q, v=None):
    tok = open('/tmp/cj_shop_token.txt').read().strip()
    r = urllib.request.Request(f'https://{SHOP}/admin/api/2025-01/graphql.json', data=json.dumps({'query': q, 'variables': v or {}}).encode(),
                               headers={'Content-Type': 'application/json', 'X-Shopify-Access-Token': tok})
    return json.load(urllib.request.urlopen(r, timeout=60))


def quellen(n, samen):
    """Produkte mit angehängtem Lieferantenvideo (Ledger dropship/_cj_video_backfill.txt, Status ok/ok-lokal/hat-schon-video)."""
    ids = []
    for z in open(os.path.join(REPO, 'dropship', '_cj_video_backfill.txt')):
        g, _, st = z.rstrip('\n').partition('\t')
        if g and st.strip() in ('ok', 'ok-lokal', 'hat-schon-video') and g not in ids:
            ids.append(g)
    random.Random(samen).shuffle(ids)
    out = []
    for i in range(0, len(ids), 50):
        j = gql('''query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { handle title status priceRangeV2{minVariantPrice{amount}}
          media(first:25){ nodes{ mediaContentType ... on Video{ status originalSource{ url width height } } } } } } }''', {'ids': ids[i:i + 50]})
        for p in j['data']['nodes']:
            if not p or p.get('status') != 'ACTIVE' or float(p['priceRangeV2']['minVariantPrice']['amount']) < 14.9:
                continue
            v = [m['originalSource'] for m in p['media']['nodes'] if m.get('mediaContentType') == 'VIDEO' and m.get('status') != 'FAILED'
                 and (m.get('originalSource') or {}).get('url')]
            if not v:
                continue
            s = max(v, key=lambda s: min(s.get('width') or 0, s.get('height') or 0))
            out.append(dict(handle=p['handle'], titel=p['title'].strip(), preis=float(p['priceRangeV2']['minVariantPrice']['amount']), url=s['url'],
                            kurz=min(s.get('width') or 0, s.get('height') or 0)))
        if len(out) >= 3 * n:
            break
    return out


def zeilen(t):
    t = re.sub(r'\s+', ' ', t)
    w = t.split(' ')
    z1, z2 = '', ''
    for x in w:
        if len(z1) + len(x) + 1 <= 26 and not z2:
            z1 = (z1 + ' ' + x).strip()
        elif len(z2) + len(x) + 1 <= 30:
            z2 = (z2 + ' ' + x).strip()
    return z1, z2


def hook_aus(t):
    w = re.sub(r'[^\wäöüÄÖÜß -]', ' ', t).split()
    h = ''
    for x in w:
        if len(h) + len(x) + 1 > 22:
            break
        h = (h + ' ' + x).strip()
    return h or 'Neu bei LuxeStyle'


def render(src, out, arm, q, musik, start, arbeit):
    env = {**os.environ, 'SCHNITT_EINSTIEG': arm, 'SCHNITT_TESSDATA': '/tmp/schnitt_tessdata', 'OMP_THREAD_LIMIT': '1'}
    z1, z2 = zeilen(q['titel'])
    args = ['python3', os.path.join(HIER, 'schnitt.py'), '--render', src, '--musik', musik, '--einstieg', str(start), '--out', out,
            '--titel', z1, '--titel2', z2, '--preis', f"CHF {q['preis']:.2f}", '--hook', hook_aus(q['titel']),
            '--arbeitsordner', os.path.join(arbeit, f'schnitt_{arm}'), '--json']
    r = subprocess.run(args, capture_output=True, text=True, env=env, timeout=900)
    log = {}
    try:
        log = json.loads((r.stdout.strip().splitlines() or ['{}'])[-1])
    except Exception:
        pass
    return r.returncode, (r.stdout + r.stderr)[-300:], log


def jury(datei, caption):
    r = subprocess.run(['python3', os.path.join(REPO, 'automation', 'gemini_jury.py'), datei, '--caption', caption, '--typ', 'reel'],
                       capture_output=True, text=True, timeout=900)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {'ok': None, 'fehler': (r.stdout + r.stderr)[-200:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=12); ap.add_argument('--samen', type=int, default=1612)
    ap.add_argument('--arbeit', default='/tmp/einstieg_ab')
    a = ap.parse_args()
    os.makedirs(a.arbeit, exist_ok=True)
    einst = json.load(open(os.path.join(REPO, 'automation', 'music', '_einstiege.json')))
    fertig = 0
    for i, q in enumerate(quellen(a.n, a.samen)):
        if fertig >= a.n:
            break
        src = os.path.join(a.arbeit, f'src_{q["handle"][:40]}.mp4')
        if not os.path.exists(src):
            subprocess.run(['curl', '-s', '-L', '--fail', '--max-time', '180', '-o', src, q['url']])
        if not os.path.exists(src) or os.path.getsize(src) < 200000:
            print(f'{q["handle"]}: Download leer'); continue
        musik = MUSIK[i % len(MUSIK)]
        start = (einst.get(musik, {}).get('einstiege') or [0])[0]
        caption = f"{hook_aus(q['titel'])} ✨\n{q['titel']} — CHF {q['preis']:.2f}\n🔗 luxestyle.ch · Link in Bio"
        res = {}
        for arm in ('alt', 'neu'):
            out = os.path.join(a.arbeit, f'{arm}_{q["handle"][:40]}.mp4')
            rc, txt, log = render(src, out, arm, q, musik, start, a.arbeit)
            if rc != 0 or not os.path.exists(out):
                res[arm] = dict(rc=rc, grund=txt.strip().splitlines()[-1][:160] if txt.strip() else '')
                continue
            j = jury(out, caption)
            res[arm] = dict(rc=0, ok=j.get('ok'), schnitt=j.get('schnitt'), erstes=(j.get('noten') or {}).get('erstes_bild'),
                            gruende=(j.get('gruende') or '')[:200])
        if any(res.get(x, {}).get('rc') != 0 for x in ('alt', 'neu')):
            print(f'{q["handle"]}: Render-Ausfall {res}'); continue
        fertig += 1
        with open(LEDGER, 'a') as f:
            for arm in ('alt', 'neu'):
                x = res[arm]
                f.write('\t'.join([time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), q['handle'], arm, str(x['ok']), str(x['schnitt']),
                                   str(x['erstes']), x['gruende'].replace('\t', ' ').replace('\n', ' ')]) + '\n')
        print(f'{fertig:2d} {q["handle"][:45]:45s} alt {res["alt"]["ok"]} {res["alt"]["schnitt"]} (erstes {res["alt"]["erstes"]}) · '
              f'neu {res["neu"]["ok"]} {res["neu"]["schnitt"]} (erstes {res["neu"]["erstes"]})', flush=True)


if __name__ == '__main__':
    main()
