#!/usr/bin/env python3
"""Zwei Ratgeberartikel verlinken neu auf /collections/wanderschuhe-trekking (29.12.2026). Grund: text_ab_2912.py setzte den Link auf die Seite
wanderziele-schweiz-2026, die seit dem 28.12. zurückgezogen ist und auf einen Artikel umleitet. Ohne --scharf Trockenlauf, --zurueck stellt die Sicherung her."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', '..', '..', 'automation'))
from kaufwille_zeile import gql
SICH = os.path.join(D, 'artikel_vorher.json')
SCHUHE = ('<p>Passende Modelle findest du bei den <a href="/collections/wanderschuhe-trekking">Wanderschuhen und Trekkingschuhen</a>, getrennt auch für '
          '<a href="/collections/herren-wanderschuhe">Herren</a> und <a href="/collections/damen-wanderschuhe">Damen</a>. Für kalte Tage im Alltag gibt es '
          '<a href="/collections/sub-stiefel-boots">Stiefel und Boots</a>.</p>')
TOUR = '<p>Schuhe für die Tour findest du bei den <a href="/collections/wanderschuhe-trekking">Wanderschuhen und Trekkingschuhen</a>.</p>'


def neu(i, b):
    if 'wanderschuhe-trekking' in b: return b
    if i == 1001926852993:
        k = b.rindex('<p>Wir hoffen, dieser Ratgeber'); assert 'sub-stiefel-boots' in b[k:] and b[k:].count('</p>') == 1
        return b[:k] + SCHUHE
    return b.rstrip() + '\n\n' + TOUR


def lies(i): return gql('query($i:ID!){article(id:$i){id title body}}', {'i': f'gid://shopify/Article/{i}'})['article']


def schreib(i, body):
    r = gql('mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){userErrors{message}}}', {'i': f'gid://shopify/Article/{i}', 'a': {'body': body}})['articleUpdate']['userErrors']
    print(i, r or 'geschrieben')


if __name__ == '__main__':
    if '--zurueck' in sys.argv:
        for a in json.load(open(SICH, encoding='utf-8')): schreib(a['id'].split('/')[-1], a['body'])
        raise SystemExit
    A = [lies(i) for i in (1001926852993, 1001931899265)]
    for a in A: print(a['title'], '|', neu(int(a['id'].split('/')[-1]), a['body'])[-420:], '\n')
    if '--scharf' in sys.argv:
        if not os.path.exists(SICH): json.dump(A, open(SICH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for a in A:
            i = int(a['id'].split('/')[-1]); schreib(i, neu(i, a['body'])); print('Rücklesen:', 'wanderschuhe-trekking' in lies(i)['body'])
