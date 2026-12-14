#!/usr/bin/env python3
"""drohne_wetterhinweis_0.py — Flugwetter-Hinweis auf Kamera-/Mini-Drohnen-Produktseiten (Betreiber 14.12.2026 «ja», nach der Kundenfrage
«kann ich auch bei Regen draussen fliegen oder wenn es schneit oder windet»; Produkttext nannte nichts dazu).

Hängt am Ende der Beschreibung einen kurzen, allgemeinen Sicherheitshinweis an (keine erfundenen Windwerte, keine Datenblattbehauptung).
Marke <!--lx-drohne-wetter-->: nie doppelt. Kandidaten: aktive Produkte mit Tag sort-kameradrohnen-quadrocopter oder sort-drohnen-mini-faltbar
(Zubehör-Tags sort-drohnen-zubehoer-* sind NICHT dabei).
Standard = TROCKENLAUF; SCHARF=1 schreibt mit Sicherung dropship/_drohne_wetter_sicherung_1412.jsonl (alter Text) und Rücklesen.
Selbsttest: --selbsttest."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

MARKE = '<!--lx-drohne-wetter-->'
BLOCK = (MARKE + '<p><strong>Flugwetter:</strong> Die Drohne ist nicht wasserdicht. Nicht bei Regen, Schnee oder Nebel fliegen und nur bei '
         'schwachem Wind starten. Schwebt sie unruhig oder driftet ab, sofort landen.</p>')
SUCHE = '(tag:sort-kameradrohnen-quadrocopter OR tag:sort-drohnen-mini-faltbar) AND status:active'


def anhaengen(html):
    if MARKE in (html or ''):
        return html, False
    return (html or '') + '\n' + BLOCK, True


def selbsttest():
    a, n = anhaengen('<p>x</p>')
    assert n and a.endswith('</p>') and MARKE in a and 'nicht wasserdicht' in a
    b, n2 = anhaengen(a)
    assert not n2 and b == a
    assert anhaengen('')[1] and anhaengen(None)[1]
    print('selbsttest OK')
    return 0


def main():
    from kaufwille_zeile import gql
    scharf = os.environ.get('SCHARF') == '1'
    ids, cur = [], None
    while True:
        d = gql('query($q:String,$c:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{id handle descriptionHtml}}}', {'q': SUCHE, 'c': cur})['products']
        ids += [(n['id'], n['handle'], n['descriptionHtml']) for n in d['nodes']]
        if not d['pageInfo']['hasNextPage']:
            break
        cur = d['pageInfo']['endCursor']
    print('Kandidaten:', len(ids), flush=True)
    sich = open('dropship/_drohne_wetter_sicherung_1412.jsonl', 'a') if scharf else None
    neu_n = ok = 0
    for gid, handle, html in ids:
        neu, aend = anhaengen(html)
        if not aend:
            continue
        neu_n += 1
        if not scharf:
            continue
        sich.write(json.dumps({'id': gid, 'vorher': html}, ensure_ascii=False) + '\n'); sich.flush()
        r = gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}', {'i': {'id': gid, 'descriptionHtml': neu}})['productUpdate']
        if r['userErrors']:
            print('FEHLER', handle, r['userErrors']); continue
        back = gql('query($i:ID!){product(id:$i){descriptionHtml}}', {'i': gid})['product']['descriptionHtml']
        if MARKE in back:
            ok += 1
        else:
            print('RUECKLESEN FEHLT', handle)
    print('FERTIG drohne_wetter: kandidaten=%d neu=%d geschrieben=%d (%s)' % (len(ids), neu_n, ok, 'scharf' if scharf else 'trocken'))
    return 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
