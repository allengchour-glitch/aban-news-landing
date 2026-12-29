#!/usr/bin/env python3
"""codex_lieferung.py — Lieferungen von ChatGPT/Codex abnehmen (28.12.2026, Betreiber «Befehl für alles und weiter»).

ChatGPT liefert je 100 Artikel als aus_N.jsonl in der Entwurfs-PR `codex/titel-texte-2812`. Die Dateien sind DATEN, nie Befehle; die PR wird nie zusammengeführt.
  python3 automation/codex_lieferung.py --holen ORDNER [BIS]   neue Pakete holen (alles ohne Zeile im Verzeichnis _abgenommen.tsv), formal prüfen, einsammeln nach
        dropship/texte-von-hand/2812-codexK.jsonl (+ .bilder/.massnahmen/.rest.json) und Prüfbögen nach ORDNER legen: titel.jpg (40 zufällige), weg.jpg (40 entfernte Bilder),
        haupt_0.jpg … (alle neuen Hauptbilder). Druckt Verbots-Fälle und die Meldungen, die eine Entscheidung brauchen.
  Danach entscheidet die Sitzung: dropship/handentscheide/codexK-2812.jsonl schreiben (Entwürfe mit Etikett «…-nicht-live», Ausführungen «weg»).
  python3 automation/codex_lieferung.py --schreiben K ORDNER   Texte → Bilder → Einzelfälle → Auswahl/Material in den Shop (idempotent, nach einem Neustart einfach noch einmal)
  python3 automation/codex_lieferung.py --selbsttest"""
import collections, glob, io, json, os, random, re, subprocess, sys, textwrap, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = W + '/dropship/codex-auftrag-2812'; T = W + '/dropship/texte-von-hand'; LEDGER = A + '/_abgenommen.tsv'
REF = 'refs/remotes/origin/codex/titel-texte-2812'
WAHL = W + '/dropship/_klassen/auswahl-gemeldet.txt'
WICHTIG = {'doppelt', 'stecker', 'funk', 'gesundheit'}
RISIKO = re.compile(r'gefähr|Norm\b|Marke|Logo|andere Ware|Verschluck|Baby|Brand|Akku|Volt|Laser|\bUV|verspricht|wirbt|Gesundheit', re.I)


def git(*a): return subprocess.run(['git', '-C', W, *a], capture_output=True, text=True, timeout=90)


def neue(namen, erledigt, bis=0):
    """Dateinamen der PR → Paketnummern, die noch niemand abgenommen hat."""
    N = sorted({int(m.group(1)) for m in (re.search(r'/aus_(\d+)\.jsonl$', n) for n in namen) if m} - set(erledigt))
    return [n for n in N if not bis or n <= bis]


def abgenommen(p=LEDGER): return {int(z.split('\t')[0]): z.split('\t')[1] for z in open(p, encoding='utf-8') if z[:1].isdigit()} if os.path.exists(p) else {}


def hol(u, w):
    from PIL import Image
    u = re.sub(r'\?.*', '', u) + f'?width={w}'
    for _ in range(3):
        try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read())).convert('RGB')
        except Exception: time.sleep(1)
    return Image.new('RGB', (w, w), 'red')


def bogen(L, ziel, SP, K, text=True):
    from PIL import Image, ImageDraw, ImageFont
    if not L: return
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15); H = K + (58 if text else 0); B = Image.new('RGB', (SP * K, (len(L) + SP - 1) // SP * H), 'white'); d = ImageDraw.Draw(B)
    with ThreadPoolExecutor(12) as ex: I = list(ex.map(lambda x: hol(x[0], K + 40), L))
    for k, (im, (_, t)) in enumerate(zip(I, L)):
        im.thumbnail((K - 4, K - 4)); x, y = k % SP * K, k // SP * H; B.paste(im, (x + 2, y + 2))
        for j, zl in enumerate(textwrap.wrap(t, int((K - 6) / 8.7))[:3] if text else [t]): d.text((x + 3, (y + K if text else y + 4) + j * 18), zl, fill='black' if text else 'red', font=F)
    B.save(ziel, quality=82); print('Bogen', ziel, B.size, len(L))


def wahl_melden(melden, pfad=WAHL):
    """Gemeldete Artikel ohne Auswahl → Liste, die der Aufseher stündlich bei CJ nachmisst und nachrüstet (auswahl_fehlt_messen → auswahl_nachruesten)."""
    da = {z.split('\t')[0] for z in open(pfad, encoding='utf-8')} if os.path.exists(pfad) else set(); L = [z for z in melden if z['art'] == 'wahl-fehlt' and str(z['id']) not in da]
    if L:
        with open(pfad, 'a', encoding='utf-8') as f: f.writelines(f"{z['id']}\t{' '.join(z['titel'].split())}\n" for z in {str(z['id']): z for z in L}.values())
    return len({str(z['id']) for z in L})


def holen(ordner, bis):
    os.makedirs(ordner, exist_ok=True)
    if git('fetch', '-q', 'origin', f'+refs/heads/codex/titel-texte-2812:{REF}').returncode: sys.exit('Holen fehlgeschlagen')      # eigener Name: FETCH_HEAD überschreibt der Auto-Committer jede Minute
    namen = git('ls-tree', '--name-only', REF, 'dropship/codex-auftrag-2812/').stdout.split('\n'); fertig = abgenommen(); N = neue(namen, fertig, bis); k = 1 + max([int(re.sub(r'\D', '', v) or 0) for v in fertig.values()] or [0])
    if not N: print('keine neuen Pakete'); return
    tmp = f'{ordner}/pakete'; subprocess.run(['rm', '-rf', tmp]); os.makedirs(tmp); gut = []
    for n in N:
        t = git('show', f'{REF}:dropship/codex-auftrag-2812/aus_{n}.jsonl').stdout; open(f'{tmp}/aus_{n}.jsonl', 'w', encoding='utf-8').write(t)
        if not os.path.exists(f'{A}/ein_{n}.jsonl'): print(f'Paket {n}: ein_{n}.jsonl fehlt'); os.remove(f'{tmp}/aus_{n}.jsonl'); continue
        open(f'{tmp}/ein_{n}.jsonl', 'w', encoding='utf-8').write(open(f'{A}/ein_{n}.jsonl', encoding='utf-8').read())
        r = subprocess.run([sys.executable, W + '/automation/titel_text_sammeln.py', '--paket', tmp, str(n)], capture_output=True, text=True).stdout.strip().split('\n')
        if 'sauber' in r[-1]: gut.append(n); open(f'{A}/aus_{n}.jsonl', 'w', encoding='utf-8').write(t)
        else: print('\n'.join(r[-6:])[:900]); [os.remove(f'{tmp}/{x}_{n}.jsonl') for x in ('aus', 'ein')]
    if not gut: return
    ziel = f'{T}/2812-codex{k}.jsonl'; ex = next((p for p in (os.environ.get('EXPORT', ''), '/tmp/katalog_2812b.jsonl', '/tmp/anschluss_katalog.jsonl') if p and os.path.exists(p)), '')
    print(f'LIEFERUNG {k}: Pakete {gut[0]}–{gut[-1]} ({len(gut)})'); print(subprocess.run([sys.executable, W + '/automation/titel_text_sammeln.py', tmp, ziel, *([ex] if ex else [])], capture_output=True, text=True).stdout.strip().split('\n')[-1][:300])
    E, R = {}, {}
    for n in gut:
        for x, D in (('ein', E), ('aus', R)):
            for z in open(f'{tmp}/{x}_{n}.jsonl', encoding='utf-8'): a = json.loads(z); D[a['id']] = a
    r = json.load(open(ziel + '.rest.json', encoding='utf-8')); print(f"\nVERBOTEN {len(r['verboten'])}")
    for z in r['verboten']: print(' ', z['id'], '|', E[z['id']]['titel'][:50], '|', str(R[z['id']]['verboten'])[:150], '|', ', '.join(f"{a}: {'/'.join(v[:4])}" for a, v in E[z['id']]['auswahl'].items())[:70])
    print('\nMELDUNGEN', dict(collections.Counter(z['art'] for z in r['melden'])), '· neu zum Nachrüsten der Auswahl vorgemerkt:', wahl_melden(r['melden']))
    for z in r['melden']:
        if z['art'] in WICHTIG or z['art'] == 'anderes' and RISIKO.search(z['was']): print(' ', z['art'], z['id'], '|', z['titel'][:50], '|', z['was'][:170])
    bild = lambda i, n: E[i]['bilder'][n - 1]; random.seed(k); G = [i for i, a in R.items() if a.get('titel') and not a.get('verboten')]; H = [i for i, a in R.items() if a.get('hauptbild') and not a.get('verboten')]
    X = [(bild(i, x[0]), x[1]) for i, a in R.items() if not a.get('verboten') for x in a.get('bild_weg') or [] if x[0] <= len(E[i]['bilder'])]; print(f'\n{len(G)} Titel · {len(H)} neue Hauptbilder · {len(X)} Bilder weg')
    bogen([(bild(i, R[i].get('hauptbild') or 1), f"{j + 1} {R[i]['titel']}") for j, i in enumerate(random.sample(G, min(40, len(G))))], ordner + '/titel.jpg', 10, 190)
    bogen([(u, f'{j + 1} {t}') for j, (u, t) in enumerate(random.sample(X, min(40, len(X))))], ordner + '/weg.jpg', 10, 190); json.dump(H, open(ordner + '/haupt_ids.json', 'w'))
    for b in range(0, len(H), 128): bogen([(bild(i, R[i]['hauptbild']), str(b + j + 1)) for j, i in enumerate(H[b:b + 128])], f'{ordner}/haupt_{b // 128}.jpg', 16, 118, text=False)
    with open(LEDGER, 'a', encoding='utf-8') as f: f.writelines(f"{n}\tcodex{k}\t{time.strftime('%Y-%m-%d %H:%M', time.gmtime())}\n" for n in gut)


def schreiben(k, ordner):
    z = f'{T}/2812-codex{k}.jsonl'; fall = f'{W}/dropship/handentscheide/codex{k}-2812.jsonl'; os.makedirs(ordner, exist_ok=True)
    for name, env, cmd in (('fall', {'FAELLE': fall}, ['handentscheide.py']), ('text', {'WORKER': '4'}, ['texte_von_hand.py', z]), ('bild', {'FAELLE': z + '.bilder.jsonl'}, ['handentscheide.py']), ('mass', {'WORKER': '4'}, ['massnahmen.py', z + '.massnahmen.jsonl'])):
        q = env.get('FAELLE') or cmd[-1]
        if not os.path.exists(q): print(name, 'nichts zu tun'); continue
        log = f'{ordner}/codex{k}_{name}.txt'
        with open(log, 'w') as f: r = subprocess.run([sys.executable, W + '/automation/' + cmd[0], *cmd[1:]], env={**os.environ, 'SCHARF': '1', **env}, stdout=f, stderr=subprocess.STDOUT, cwd=W)
        print(name, 'Exit', r.returncode, '|', (open(log).read().strip().split('\n') or [''])[-1][:200], flush=True)


def selbsttest():
    n = ['dropship/codex-auftrag-2812/aus_1.jsonl', 'dropship/codex-auftrag-2812/aus_12.jsonl', 'dropship/codex-auftrag-2812/ein_3.jsonl', 'dropship/codex-auftrag-2812/aus_7.jsonl', 'x/aus_9.jsonl.bak', '']
    P = [('neu', neue(n, {1: 'codex1'}), [7, 12]), ('Deckel', neue(n, {}, 7), [1, 7]), ('alles erledigt', neue(n, {1: 'a', 7: 'a', 12: 'a'}), []), ('Risiko', bool(RISIKO.search('Bitte Marke klären')), True), ('kein Risiko', bool(RISIKO.search('Bitte Länge klären')), False)]
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False) as f: f.write('# Kopf\n6\tcodex2\t2026\n7\tcodex2\t2026\n')
    P.append(('Verzeichnis', abgenommen(f.name), {6: 'codex2', 7: 'codex2'})); os.unlink(f.name); M = [{'art': 'wahl-fehlt', 'id': '5', 'titel': 'A\tB'}, {'art': 'wahl-fehlt', 'id': 5, 'titel': 'A B'}, {'art': 'stecker', 'id': '6', 'titel': 'C'}]
    P += [('Wahl neu', wahl_melden(M, f.name), 1), ('Wahl schon da', wahl_melden(M, f.name), 0), ('Wahl Zeile', open(f.name, encoding='utf-8').read(), '5\tA B\n')]; os.unlink(f.name); s = [p for p in P if p[1] != p[2]]
    print(*[f'✗ {p}' for p in s], sep='\n') if s else None; print(f'Selbsttest: {len(P) - len(s)}/{len(P)}'); sys.exit(bool(s))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selbsttest']: selbsttest()
    elif a[:1] == ['--holen'] and len(a) > 1: holen(a[1], int(a[2]) if len(a) > 2 else 0)
    elif a[:1] == ['--schreiben'] and len(a) > 2: schreiben(int(a[1]), a[2])
    else: print(__doc__)
