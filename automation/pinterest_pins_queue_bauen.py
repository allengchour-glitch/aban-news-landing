#!/usr/bin/env python3
"""Baut auftraege/pinterest_pins_queue.tsv — die Warteschlange für pinterest_pin_erstellen.mjs (Hetzner-Agent).

ANLASS (22.09.2026, Betreiber «push mehr» Besucher): Pinterest ist der einzige organische Kanal, den wir
selbst anschieben dürfen (nicht unter dropship/_SOCIAL_STOPP). Der erste Pin lief am 22.09. 12:56 UTC
durch und wurde auf der Pinnwand nachgelesen.

Auswahl: kaufbare aktive Produkte aus Kollektionen mit Verkehr, ≥2 Bilder, ab CHF 19, keine Risiko-Tags
(Kostüm/18plus/Medizinprodukt/Klinge/…), Text in du-Form (Sie-Form wird ausgeschlossen), Board nach Titel/
Typ/Tags auf die sechs Pinnwände. Das Skript liest nur aus dem Shop; wer schon gepinnt ist, entscheidet der
Agent aus auftraege/erledigt (Quittung) und der Pinnwand selbst (Plattform-Wahrheit).
  MAX=n je Kollektion (Standard 8) · Ausgabe überschreibt die TSV (Kopf: handle board title url bild text)
"""
import time
import json, os, re, html, urllib.request
from collections import Counter

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "auftraege", "pinterest_pins_queue.tsv")  # 01.10.2026: der Server-Klon ist seit 23.09. sparse (server, auftraege, automation/browser) — unter dropship/ sah er 0 Zeilen
MAX = int(os.environ.get("MAX", "8"))
TOK = open('/tmp/cj_shop_token.txt').read().strip()
KOLL = ['sub-kleider', 'hype-jetzt', 'bestseller', 'neu-eingetroffen', 'trends-gadgets', 'wohnen-dekoration', 'schmuck-uhren',
        'beauty-pflege', 'damen-mode', 'fur-ihn', 'herrenuhren-schmuck', 'herren-schuhe', 'schuhe-sneaker', 'sub-haustier',
        'sub-kueche', 'lampen-leuchten', 'sub-ohrringe', 'sub-halsketten', 'sub-ringe', 'uhren', 'wellness-massage',
        'weihnachten-2026', 'premium-schmuck', 'wasserfester-schmuck']
BOARDS = {'herren': 'Herrenmode Schweiz', 'schmuck': 'Schmuck & Accessoires', 'damen': 'Sommerkleider & Damenmode 2026',
          'wellness': 'Wellness & Beauty', 'home': 'Home & Geschenkideen', 'schuhe': 'Schuhe & Sandalen'}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from social_tor import social_tor  # noqa: E402
RISK = re.compile(r'kost|18plus|erotik|medizinprodukt|nicht-bewerben|klinge|waffen|raucher|kiffer|duplikat|heilversprechen|verdeckte|abhoer', re.I)
SIE = re.compile(r"\b(Sie|Ihnen|Ihr|Ihre|Ihrem|Ihren|Ihrer)\b")


def gql(q, v=None):
    r = urllib.request.Request('https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json',
                               data=json.dumps({'query': q, 'variables': v or {}}).encode(),
                               headers={'X-Shopify-Access-Token': TOK, 'Content-Type': 'application/json'})
    for versuch in range(8):  # 01.10.2026: THROTTLED liess 13 von 25 Kollektionen still aus (Warteschlange 10 statt ~110)
        d = json.load(urllib.request.urlopen(r, timeout=90))
        if not any((e.get('extensions') or {}).get('code') == 'THROTTLED' for e in d.get('errors') or []):
            return d
        time.sleep(4 + versuch * 4)
    return d


def board(p):
    t = (p['title'] + ' ' + (p['productType'] or '') + ' ' + ' '.join(p['tags'])).lower()
    if re.search(r'schuh|sandale|sneaker|stiefel|pantoffel|slipper|pumps', t): return BOARDS['schuhe']
    if re.search(r'ohrring|halskette|armband|ring\b|schmuck|uhr\b|uhren|kette|anhänger', t): return BOARDS['schmuck']
    if re.search(r'herren|männer|for-him|fur-ihn', t): return BOARDS['herren']
    if re.search(r'kleid|damen|bluse|rock\b|jupe|leggings|top\b|bikini|damenmode|women', t): return BOARDS['damen']
    if re.search(r'beauty|wellness|massage|haut|pflege|kosmetik|make-up|makeup|haar|zahn|aroma|diffuser|yoga|fitness', t): return BOARDS['wellness']
    return BOARDS['home']


def txt(h):
    # 01.10.2026 («push shop mehr»): Pinterest zeigt nur die ersten ~60 Zeichen. Alle 114 Pins begannen mit dem Lieferzeit-Kasten
    # («📦 Lieferzeit Schweiz: 10–20 Werktage …») statt mit dem Produkt → Kästen (Lieferzeit, Sorglos, Ratgeber, Produktdetails)
    # vor dem Text entfernen; die Lieferzeit steht auf der Produktseite.
    h = re.sub(r'<p[^>]*class="ls-liefer"[^>]*>.*?</p>', ' ', h or '', flags=re.S)
    h = re.sub(r'<div[^>]*class="ls-(?:produktdetails|feed-details)"[^>]*>.*?</div>', ' ', h, flags=re.S)
    h = re.sub(r'<div[^>]*>(?:(?!</div>).)*?(?:Sorglos shoppen|Passend dazu im Ratgeber|So trägst du)(?:(?!</div>).)*</div>', ' ', h, flags=re.S)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', h))).strip()
    return re.sub(r'^📦\s*Lieferzeit[^·]*(?:·[^·.]*){0,3}', '', t).strip()


def main():
    kand, vorrang = {}, set()
    # Der Server-Pinner sieht dropship/ nicht (sparse) → Metricool-Pins hier ausschliessen, sonst doppelt auf Pinterest
    lp = os.path.join(REPO, 'dropship', '_pinterest_pins.txt')
    schon_metricool = {z.split('\t')[1] for z in open(lp).read().split('\n') if z.count('\t') >= 1} if os.path.exists(lp) else set()
    FELDER = 'handle title status productType tags mediaCount{count} descriptionHtml featuredMedia{preview{image{url}}} priceRangeV2{minVariantPrice{amount}} variants(first:1){nodes{availableForSale}}'
    # 01.10.2026 (Betreiber «nur luxestyle push»): zuerst, was nachweislich Kaufwillen hat (gekauft / Warenkorb / Kasse)
    quellen = [('VORRANG', gql('{products(first:60,query:"status:active AND (tag:kunden-liebling OR tag:nachfrage-liebling)"){nodes{%s}}}' % FELDER))]
    for coll in KOLL:
        quellen.append((coll, gql('query($h:String!){collectionByHandle(handle:$h){products(first:40,sortKey:BEST_SELLING){nodes{%s}}}}' % FELDER, {'h': coll})))
    for coll, d in quellen:
        c = (d.get('data') or {}).get('products') if coll == 'VORRANG' else ((d.get('data') or {}).get('collectionByHandle') or {}).get('products')
        if c is None:
            print("  Kollektion fehlt:", coll, (d.get('errors') or '')); continue
        n = 0
        for p in c['nodes']:
            if p['status'] != 'ACTIVE' or p['handle'] in kand or p['handle'] in schon_metricool: continue
            if (p['mediaCount']['count'] or 0) < 2 or float(p['priceRangeV2']['minVariantPrice']['amount']) < 19: continue
            if not p['variants']['nodes'] or not p['variants']['nodes'][0]['availableForSale']: continue
            if RISK.search(' '.join(p['tags']) + ' ' + p['title']): continue
            if social_tor({'titel': p['title'], 'handle': p['handle'], 'tags': p['tags']}): continue   # 22.12.2026 Social-Tor
            # 13.10.2026 (Richter «mehr Käufer» S4): Halloween-Ware nur ab Schweizer Lager (Tag profil-ch-lager) — CJ-Halloween
            # (10–20 WT) käme nach dem 31.10. an; gleiche Regel wie metricool_pinterest_pin.mjs halloweenOhneChLager().
            tl = [t.lower() for t in p['tags']]
            if ('halloween' in tl or re.search(r'halloween', p['title'], re.I)) and 'profil-ch-lager' not in tl: continue
            img = ((p['featuredMedia'] or {}).get('preview') or {}).get('image', {}).get('url')
            if not img: continue
            t = txt(p['descriptionHtml']); s = re.split(r'(?<=[.!?])\s+', t)
            beschr = ' '.join(s[:2])[:380].rstrip()
            if SIE.search(beschr): beschr = s[0][:200]
            if SIE.search(beschr) or len(beschr) < 40: continue
            preis = float(p['priceRangeV2']['minVariantPrice']['amount'])
            beschr = f"{beschr} · CHF {preis:.2f} bei LuxeStyle CH — Gratis-Versand ab CHF 50, Kauf auf Rechnung mit Klarna oder TWINT."
            kand[p['handle']] = [p['handle'], board(p), p['title'][:95], f"https://luxestyle.ch/products/{p['handle']}?utm_source=pinterest&utm_medium=social&utm_campaign=pins-{board(p).split()[0].lower()}",
                                 img.split('?')[0] + '?width=1200', beschr.replace('\t', ' ').replace('\n', ' ')]
            n += 1
            if coll == 'VORRANG': vorrang.add(p['handle'])
            if coll != 'VORRANG' and n >= MAX: break
    # Reihum über die Pinnwände, damit nicht 18 Home-Pins vor dem ersten Schmuck-Pin kommen
    je_board = {}
    reihe = [k for h, k in kand.items() if h in vorrang]
    for h, k in kand.items():
        if h not in vorrang: je_board.setdefault(k[1], []).append(k)
    while any(je_board.values()):
        for b in list(je_board):
            if je_board[b]: reihe.append(je_board[b].pop(0))
    with open(OUT, 'w') as f:
        f.write("handle\tboard\ttitle\turl\tbild\ttext\n")
        for k in reihe: f.write('\t'.join(k) + '\n')
    print("Warteschlange:", len(kand), "davon Vorrang", len(vorrang), dict(Counter(k[1] for k in kand.values())))


if __name__ == "__main__":
    main()
