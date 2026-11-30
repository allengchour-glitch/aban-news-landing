#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""eu_lager_de_messen.py — Schritt 2 der EU-Lager-Korrektur (30.11.2026): liegen die 25 Artikel bei CJ in DEUTSCHLAND, und gibt es DE→CH eine Fracht-Linie?
NUR LESEN (product/query, product/stock/queryByVid, logistic/freightCalculate). Kein Schreiben in Shopify, keine Bestellung.
Ausgabe: dropship/eu-lager-3011/CJ-DE-MESSUNG.md + .json. Marge = (Ware USD + Fracht USD) × USD_CHF gegen den Shop-Preis der Variante."""
import json, os, re, sys, time, urllib.parse, urllib.request
REPO = '/home/user/aban-news-landing'
sys.path.insert(0, REPO + '/automation')
from cj_takt import takt
from kaufwille_zeile import gql
D = REPO + '/dropship/eu-lager-3011/'
USD_CHF = float(os.environ.get('USD_CHF', '0.82435'))
TOK = json.load(open('/tmp/cj_token.json'))['accessToken']


def cj(path, body=None):
    for att in range(4):
        takt()
        try:
            req = urllib.request.Request('https://developers.cjdropshipping.com' + path, headers={'CJ-Access-Token': TOK, 'Content-Type': 'application/json'},
                                         data=json.dumps(body).encode() if body is not None else None)
            d = json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:
            d = {'code': 'fehler', 'message': str(e)[:80]}
        if str(d.get('code')) in ('1600200', '1600201', 'fehler'):
            time.sleep(6 * (att + 1)); continue
        return d
    return d


def varianten(sku):
    s = sku.strip()
    m = re.match(r'^CJ-([0-9]{10,}|[0-9A-F-]{36})$', s.upper())
    q = (f'/api2.0/v1/product/query?pid={m.group(1)}' if m else '/api2.0/v1/product/query?variantSku=' + urllib.parse.quote(re.sub(r'^CJ-', '', s, flags=re.I))) + '&features=enable_inventory'   # ohne features ist inventories None (cj_lager_abgleich.py, 06.10.)
    d = cj(q)
    data = d.get('data')
    return d, ((data or {}).get('variants') or []) if isinstance(data, dict) else []


rows = []
produkte = json.load(open(D + 'produkte.vor-eu-3011.json'))
preis = {}
for p in produkte:
    r = gql('query($id:ID!){product(id:$id){title variants(first:3){nodes{sku price}}}}', {'id': p['id']})['product']
    preis[p['id']] = r
for i, p in enumerate(produkte, 1):
    pr = preis[p['id']]; v0 = pr['variants']['nodes'][0]
    sku, vk = v0['sku'], float(v0['price'])
    d, vs = varianten(sku)
    row = {'handle': p['handle'], 'sku': sku, 'vk_chf': vk, 'cj_code': d.get('code'), 'varianten': len(vs), 'de_bestand': None, 'optionen': [], 'marge_chf': None, 'urteil': ''}
    if not vs:
        row['urteil'] = f"bei CJ nicht lesbar ({d.get('code')} {str(d.get('message') or '')[:40]})"; rows.append(row); print(i, row['handle'][:40], row['urteil'], flush=True); continue
    # die Variante des Shops: bei variantSku exakt, sonst die erste
    v = next((x for x in vs if (x.get('variantSku') or '').upper() == re.sub(r'^CJ-', '', sku, flags=re.I).upper()), vs[0])
    vid = v.get('vid'); ek = float(v.get('variantSellPrice') or 0)
    inv = v.get('inventories')
    if not isinstance(inv, list) or not inv:
        row['urteil'] = 'Bestand UNBEKANNT (inventories fehlt/leer) — nicht als 0 werten'; rows.append(row); print(i, row['handle'][:40], '|', row['urteil'], flush=True); continue
    row['lager_laender'] = {}
    for x in inv:
        row['lager_laender'][str(x.get('countryCode'))] = row['lager_laender'].get(str(x.get('countryCode')), 0) + int(x.get('totalInventory') or 0)
    row['de_bestand'] = row['lager_laender'].get('DE', 0)
    if row['de_bestand'] > 0:
        fr = cj('/api2.0/v1/logistic/freightCalculate', {'startCountryCode': 'DE', 'endCountryCode': 'CH', 'products': [{'quantity': 1, 'vid': vid}]})
        opts = [o for o in (fr.get('data') or []) if o.get('logisticPrice') is not None]
        row['optionen'] = [{'name': o.get('logisticName'), 'usd': o.get('logisticPrice'), 'tage': o.get('logisticAging')} for o in opts]
        row['fracht_code'] = fr.get('code')
        if opts:
            b = min(opts, key=lambda o: float(o['logisticPrice']))
            row['marge_chf'] = round(vk - (ek + float(b['logisticPrice'])) * USD_CHF, 2)
            row['urteil'] = 'ab DE lieferbar' + ('' if row['marge_chf'] >= 0 else ' (Marge NEGATIV)')
        else:
            row['urteil'] = f"DE-Bestand {row['de_bestand']}, aber keine Linie DE→CH ({fr.get('code')})"
    else:
        row['urteil'] = 'kein Bestand in DE (Lager: ' + ', '.join(f'{k}={n}' for k, n in row['lager_laender'].items() if n) + ')' if row['lager_laender'] else 'kein Bestand in DE'
    rows.append(row)
    print(i, row['handle'][:40], '|', row['urteil'], flush=True)
json.dump(rows, open(D + 'CJ-DE-MESSUNG.json', 'w'), ensure_ascii=False, indent=1)
ok = [r for r in rows if r['urteil'].startswith('ab DE lieferbar')]
with open(D + 'CJ-DE-MESSUNG.md', 'w', encoding='utf-8') as f:
    f.write(f"# CJ-Messung DE-Lager für die 25 EU-Lager-Artikel ({time.strftime('%d.%m.%Y %H:%M', time.gmtime())} UTC)\n\nNur gelesen. **{len(ok)} von {len(rows)}** ab DE nach CH lieferbar.\n\n| Artikel | DE-Bestand | Linie DE→CH (USD · Tage) | Marge CHF | Urteil |\n|---|---:|---|---:|---|\n")
    for r in rows:
        o = '; '.join(f"{x['name']} {x['usd']} · {x['tage']}" for x in r['optionen'][:3]) or '–'
        f.write(f"| {r['handle'][:46]} | {r['de_bestand'] if r['de_bestand'] is not None else '–'} | {o} | {r['marge_chf'] if r['marge_chf'] is not None else '–'} | {r['urteil']} |\n")
print(f"FERTIG: {len(ok)} von {len(rows)} ab DE lieferbar")
