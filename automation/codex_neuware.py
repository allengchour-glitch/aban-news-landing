#!/usr/bin/env python3
"""codex_neuware.py — aus den neuen CJ-Artikeln wird täglich ein Schreibpaket für ChatGPT/Codex (29.12.2026).

ANLASS: In der Nacht zum 29.12. legte der Import 77 Artikel an. Die Gratis-Text-KI schrieb «Kurzärmiger Wollmantel» über eine langärmlige Kunstfelljacke und
«Acryl-Latzchen-Jacke» über eine Steppjacke. Neue Ware steht zuoberst im Shop, die Pakete aus dem alten Export enthielten sie nie.
  python3 automation/codex_neuware.py            trocken: zählt, was in kein Paket gehört hat
  SCHARF=1 python3 automation/codex_neuware.py   baut dropship/codex-auftrag-2812/ein_N.jsonl (N = nächste freie Nummer), sobald MIN (25) Artikel warten
Gemerkt wird über die Pakete selbst (jede ID in ein_*.jsonl) und die Texte von Hand, nicht über einen Zeitstempel: ein ausgefallener Tag geht nicht verloren.
Wer startet DICH? fixer_keepalive.sh täglich mit SCHARF=1. Abnehmen: codex_lieferung.py --holen (wie jedes andere Paket)."""
import datetime, glob, json, os, re, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W + '/automation'); A = W + '/dropship/codex-auftrag-2812'
TAGE, MIN, JE = int(os.environ.get('TAGE', 14)), int(os.environ.get('MIN', 25)), int(os.environ.get('JE', 100))
AB_ERST = '2026-12-28T09:50:00Z'   # bis hierhin hat der Titel-Bild-Abgleich den ganzen Bestand gelesen (Export 28.12.), ältere Artikel sind geprüft oder schon in einem Paket
JETZT = lambda: datetime.datetime.now(datetime.timezone.utc)
Q = 'query($a:String,$q:String!){products(first:100,after:$a,query:$q,sortKey:CREATED_AT){pageInfo{hasNextPage endCursor} nodes{id title status tags}}}'


def ids(muster):
    """Alle Artikelnummern aus JSON-Zeilen-Dateien (Feld id, mit oder ohne gid)."""
    r = set()
    for f in glob.glob(muster):
        for z in open(f, encoding='utf-8'):
            m = re.search(r'"id"\s*:\s*"?(?:gid://shopify/Product/)?(\d{12,16})"?', z)
            if m: r.add(m.group(1))
    return r


def waehle(P, schon):
    """Aktive CJ-Artikel ohne Sperrmarke, die in keinem Paket und in keinem Handtext stehen."""
    return [p for p in P if p['status'] == 'ACTIVE' and 'cj-real' in p['tags'] and not any(t.endswith('-nicht-live') for t in p['tags']) and p['id'].split('/')[-1] not in schon]


def nummer(namen): return 1 + max([int(m.group(1)) for n in namen for m in [re.search(r'(?:ein|aus)_(\d+)\.jsonl$', n)] if m] or [0])


def selbsttest():
    import tempfile
    p = lambda i, s='ACTIVE', t=('cj-real',): {'id': f'gid://shopify/Product/{i}', 'title': 'x', 'status': s, 'tags': list(t)}
    d = tempfile.mkdtemp(); open(d + '/ein_1.jsonl', 'w').write('{"nr": 1, "id": "16853763359111"}\n{"nr": 2, "id": "gid://shopify/Product/16853763359112"}\n')
    F = [('IDs mit und ohne gid', ids(d + '/ein_*.jsonl') == {'16853763359111', '16853763359112'}),
         ('schon im Paket → weg', waehle([p(16853763359111)], {'16853763359111'}) == []), ('neu → bleibt', len(waehle([p(16853763359113)], {'16853763359111'})) == 1),
         ('Entwurf → weg', waehle([p(1, 'DRAFT')], set()) == []), ('Sperrmarke → weg', waehle([p(1, t=('cj-real', 'klinge-nicht-live'))], set()) == []),
         ('fremder Lieferant → weg', waehle([p(1, t=('fortura',))], set()) == []), ('Nummer', nummer(['a/ein_9.jsonl', 'a/ein_77.jsonl', 'a/aus_80.jsonl', 'LIESMICH.md']) == 81), ('leer', nummer([]) == 1)]
    for n, b in F: print('  ok  ' if b else 'FALSCH', n)
    print(sum(b for _, b in F), 'von', len(F)); sys.exit(0 if all(b for _, b in F) else 1)


def main():
    if '--selbsttest' in sys.argv: selbsttest()
    from kaufwille_zeile import gql
    ab = max(AB_ERST, (JETZT() - datetime.timedelta(days=TAGE)).strftime('%Y-%m-%dT%H:%M:%SZ')); P, a = [], None
    while True:
        r = gql(Q, {'a': a, 'q': f'created_at:>={ab} status:active tag:cj-real'})['products']; P += r['nodes']; a = r['pageInfo']['endCursor']
        if not r['pageInfo']['hasNextPage']: break
    schon = ids(A + '/ein_*.jsonl') | ids(W + '/dropship/texte-von-hand/*.jsonl'); N = waehle(P, schon); jetzt = JETZT().strftime('%Y-%m-%dT%H:%MZ')
    if len(N) < MIN or os.environ.get('SCHARF') != '1':
        print(f'FERTIG {jetzt}: CODEX-NEUWARE {len(P)} neue Artikel seit {ab[:10]}, {len(N)} ohne Paket' + (f' (unter {MIN}, wartet)' if len(N) < MIN else ' (trocken)')); return
    import subprocess, tempfile
    n = nummer(os.listdir(A)); f = tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8')
    for p in N: f.write(json.dumps({'id': p['id'].split('/')[-1], 'titel': p['title'], 'art': 'neu', 'neu': '', 'sicher': 'hoch'}, ensure_ascii=False) + '\n')
    f.close(); r = subprocess.run([sys.executable, W + '/automation/codex_paket_bauen.py', f.name, A, f'JE={JE}', 'ARTEN=neu', 'OHNE_NEU=1', f'AB={n}'], capture_output=True, text=True); os.unlink(f.name)
    if r.returncode or not os.path.exists(f'{A}/ein_{n}.jsonl'): print('⚠️ CODEX-NEUWARE Paketbau gescheitert:', (r.stderr or r.stdout)[-300:]); sys.exit(1)
    print(r.stdout.strip()); print(f'FERTIG {jetzt}: CODEX-NEUWARE {len(N)} neue Artikel ab Paket {n} für ChatGPT bereit')


if __name__ == '__main__': main()
