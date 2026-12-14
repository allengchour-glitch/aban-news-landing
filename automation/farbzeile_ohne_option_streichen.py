#!/usr/bin/env python3
"""farbzeile_ohne_option_streichen.py — Teil (b) der Aufräum-Klasse «Faktenblock Farbe: mit rohen CJ-Codes» (14.12.2026).
Produkte OHNE Farb-Option, deren Zeile «<strong>Farbe:</strong> …» rohe Lieferantencodes oder englische Farbnamen trägt: das <li> wird entfernt
(nicht geraten). produktdetails_wahrheit.py fasst solche Produkte nicht an. Standard = TROCKENLAUF; SCHARF=1 schreibt (mit Sicherung
dropship/_farbzeile_ohne_option_sicherung_1412.jsonl und Rücklesen). LISTE = ID-Datei (Standard dropship/_klassen/farbe_roh.txt).
Selbsttest: --selbsttest."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LI = re.compile(r'<li>\s*<strong>\s*Farben?:\s*</strong>([^<]*)</li>\s*', re.I)
CODE = re.compile(r'\b[A-Z]{1,4}\s?\d{4,}|\b(?:Black|White|Gray|Grey|Picture Colou?r)\b|\b\d+\s?to\s?\d+\s?Y\b')
FARB_OPT = re.compile(r'^(?:farbe|farben|color|colour|couleur|ausführung|design|variante|motiv)$', re.I)

def streichen(html):
    """(neu, n) — entfernt nur <li>-Farbzeilen mit Code-Wert."""
    n = 0
    def f(m):
        nonlocal n
        if CODE.search(m.group(1)):
            n += 1
            return ''
        return m.group(0)
    return LI.sub(f, html or ''), n

def selbsttest():
    a = '<ul><li>\n<strong>Farbe:</strong> LDP260325331, LDP260325332</li>\n<li><strong>Material:</strong> Baumwolle</li></ul>'
    neu, n = streichen(a); assert n == 1 and 'Baumwolle' in neu and 'LDP' not in neu, neu
    b = '<ul><li><strong>Farbe:</strong> Schwarz, Weiss</li></ul>'
    assert streichen(b) == (b, 0)
    c = '<li><strong>Farbe:</strong> Black Belt Black Shell</li>'
    assert streichen(c)[1] == 1
    print('selbsttest OK'); return 0

def main():
    from kaufwille_zeile import gql
    scharf = os.environ.get('SCHARF') == '1'
    liste = os.environ.get('LISTE', 'dropship/_klassen/farbe_roh.txt')
    ids = [l.split()[0] for l in open(liste) if l.strip()]
    gefunden = geschrieben = 0
    sich = open('dropship/_farbzeile_ohne_option_sicherung_1412.jsonl', 'a') if scharf else None
    for i in ids:
        gid = 'gid://shopify/Product/' + i
        p = gql('query($i:ID!){product(id:$i){title status descriptionHtml options{name}}}', {'i': gid}).get('product')
        if not p or p['status'] != 'ACTIVE':
            continue
        if any(FARB_OPT.match(o['name']) for o in p['options']):
            continue   # hat eine Farb-Option: Sache von produktdetails_wahrheit.py (spiegel)
        neu, n = streichen(p['descriptionHtml'])
        if not n:
            continue
        gefunden += 1
        print(('SCHARF ' if scharf else 'TROCKEN ') + i, p['title'][:60])
        if scharf:
            sich.write(json.dumps({'id': i, 'vorher': p['descriptionHtml']}, ensure_ascii=False) + '\n'); sich.flush()
            r = gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}', {'i': {'id': gid, 'descriptionHtml': neu}})['productUpdate']
            if r['userErrors']:
                print('FEHLER', i, r['userErrors']); continue
            back = gql('query($i:ID!){product(id:$i){descriptionHtml}}', {'i': gid})['product']['descriptionHtml']
            if streichen(back)[1] == 0 and len(back) < len(p['descriptionHtml']):
                geschrieben += 1
            else:
                print('RUECKLESEN FEHLT', i)
    print(f'FERTIG farbzeile_ohne_option: gefunden={gefunden} geschrieben={geschrieben} ({"scharf" if scharf else "trocken"})')
    return 0

if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else main())
