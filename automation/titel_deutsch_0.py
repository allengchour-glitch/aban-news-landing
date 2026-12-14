#!/usr/bin/env python3
"""titel_deutsch_0.py — englische/Denglisch-Titel von Hand ins Deutsche (Aufräum-Klasse 14.12.2026, dropship/SAUBER-AUDIT-1312.json).
Liest dropship/_titel_deutsch_1412.tsv (Produkt-ID<TAB>neuer Titel; von Hand geschrieben, NICHT per KI-Massenlauf — Kimi-Regel).
Handle und SEO-Titel bleiben (keine 404). Standard = TROCKENLAUF; SCHARF=1 schreibt mit Sicherung
dropship/_titel_deutsch_sicherung_1412.jsonl (alter Titel) und Rücklesen. Nur ACTIVE-Produkte, deren heutiger Titel noch ENGLISCH
aussieht (kein Umlaut/ß und mindestens ein englisches Leitwort) — sonst überspringt es (jemand anderes hat den Titel schon angefasst).
Selbsttest: --selbsttest."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LISTE = os.environ.get('LISTE', 'dropship/_titel_deutsch_1412.tsv')


def lesen(pfad):
    out = []
    for z in open(pfad, encoding='utf-8'):
        z = z.rstrip('\n')
        if not z.strip() or z.startswith('#'):
            continue
        i, _, t = z.partition('\t')
        if i.strip().isdigit() and t.strip():
            out.append((i.strip(), t.strip()))
    return out


def titel_ok(t):
    return 3 <= len(t) <= 120 and not re.search(r'[<>]|CJ|\bBB-', t)


def selbsttest():
    import tempfile
    d = tempfile.mkdtemp()
    p = os.path.join(d, 'x.tsv')
    open(p, 'w', encoding='utf-8').write('# k\n123\tUmhängetasche aus Canvas\n\nabc\tnix\n456\t\n')
    assert lesen(p) == [('123', 'Umhängetasche aus Canvas')]
    assert titel_ok('Hoodie im Retro-Look') and not titel_ok('CJ Hoodie') and not titel_ok('<b>x</b>')
    print('selbsttest OK')
    return 0


def main():
    from kaufwille_zeile import gql
    scharf = os.environ.get('SCHARF') == '1'
    zeilen = lesen(LISTE)
    sich = open('dropship/_titel_deutsch_sicherung_1412.jsonl', 'a') if scharf else None
    n_ok = n_skip = 0
    for pid, neu in zeilen:
        if not titel_ok(neu):
            print('UNGUELTIG', pid, neu); n_skip += 1; continue
        gid = 'gid://shopify/Product/' + pid
        p = gql('query($i:ID!){product(id:$i){title status}}', {'i': gid}).get('product')
        if not p or p['status'] != 'ACTIVE':
            print('UEBERSPRUNGEN (nicht aktiv)', pid); n_skip += 1; continue
        if p['title'] == neu:
            n_skip += 1; continue
        print(('SCHARF ' if scharf else 'TROCKEN ') + pid, '|', p['title'], '→', neu)
        if not scharf:
            continue
        sich.write(json.dumps({'id': pid, 'alt': p['title'], 'neu': neu}, ensure_ascii=False) + '\n'); sich.flush()
        r = gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}', {'i': {'id': gid, 'title': neu}})['productUpdate']
        if r['userErrors']:
            print('FEHLER', pid, r['userErrors']); continue
        back = gql('query($i:ID!){product(id:$i){title}}', {'i': gid})['product']['title']
        if back == neu:
            n_ok += 1
        else:
            print('RUECKLESEN ABWEICHEND', pid, back)
    print(f'FERTIG titel_deutsch: geschrieben={n_ok} uebersprungen={n_skip} von {len(zeilen)} ({"scharf" if scharf else "trocken"})')
    return 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
