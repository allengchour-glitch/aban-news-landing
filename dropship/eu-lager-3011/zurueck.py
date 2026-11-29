#!/usr/bin/env python3
"""Rücknahme der EU-Lager-Korrektur vom 30.11.2026 (Theme + 25 Produkte). Trockenlauf Vorgabe, SCHARF=1 schreibt.
  python3 dropship/eu-lager-3011/zurueck.py            # zeigt, was zurückgesetzt würde
  SCHARF=1 python3 dropship/eu-lager-3011/zurueck.py   # Theme-Dateien aus den *.vor-eu-3011-Sicherungen, Tags + Beschreibungen aus produkte.vor-eu-3011.json
ACHTUNG: stellt die Falschangabe «EU-Lager 3–10 Tage / Lieferung 2–7 Werktage» wieder her — nur nach belegter DE-Lieferung (CJ-Bestand DE + Fracht DE→CH + Bestell-Engine ab DE)."""
import json, os, sys, time
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from kaufwille_zeile import gql
import main_theme
D = os.path.dirname(os.path.abspath(__file__)) + '/'
SCHARF = os.environ.get('SCHARF') == '1'
tid = main_theme.gid(frisch=True)
for fn in ("templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json", "templates/cart.json"):
    p = D + fn.replace('/', '__') + '.vor-eu-3011'
    raw = open(p).read()
    print('Theme', fn, len(raw), 'Zeichen aus Sicherung')
    if SCHARF:
        r = gql('mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){userErrors{message}}}',
                {"id": tid, "f": [{"filename": fn, "body": {"type": "TEXT", "value": raw}}]})
        print('  ', r)
for p in json.load(open(D + 'produkte.vor-eu-3011.json')):
    print('Produkt', p['handle'], 'Tags', len(p['tags']))
    if SCHARF:
        gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": p['id'], "t": [t for t in ('eu-lager', 'schnelle-lieferung') if t in p['tags']]})
        gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {"p": {"id": p['id'], "descriptionHtml": p['descriptionHtml']}})
        time.sleep(0.4)
print('SCHARF' if SCHARF else 'TROCKEN')
