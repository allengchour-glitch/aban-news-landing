#!/usr/bin/env python3
"""fr_stand.py — misst den Stand der französischen Übersetzung (05.10.2026, Plan Punkt 10).

Nur lesen. Druckt EINE Ampel-Zeile «FR: …» für den Aufseher:
  - Menü/Links/Policies: fehlende oder veraltete (outdated) fr-Felder
  - ECHTE /fr/-Landeseiten (ShopifyQL, 90 T, Menschen): Produkt/Kollektion/Artikel/Seite ohne, mit unvollständiger oder veralteter fr-Übersetzung
    (seit 01.12.2026; vorher «Top-58 Produkte» nach deutschen Besuchen + Durchsicht aller 740 Menü-Kollektionen — beides nur noch mit FR_ALT=1)
  - WebPresence luxestyle.ch: ob fr als alternateLocale veröffentlicht ist
Veraltet («outdated») heisst: der deutsche Text wurde geändert, die Übersetzung hinkt hinterher.
Aufruf: python3 automation/fr_stand.py   (Shopify-Token wie kaufwille_zeile)."""
import sys, os, re, json
from urllib.parse import unquote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

POD = re.compile(r'pod|printful|selbst-gestalten', re.I)


def stand(typ):
    fehl = outd = 0; after = None
    while True:
        d = gql('query($t:TranslatableResourceType!,$a:String){ translatableResources(first:100,resourceType:$t,after:$a){ pageInfo{hasNextPage endCursor} edges{ node{ translatableContent{ key value } translations(locale:"fr"){ key outdated } } } } }', {"t": typ, "a": after})['translatableResources']
        for e in d['edges']:
            n = e['node']
            keys = {c['key'] for c in n['translatableContent'] if (c['value'] or '').strip()} - {'handle'}
            have = {x['key'] for x in n['translations']}
            fehl += len(keys - have); outd += sum(1 for x in n['translations'] if x['outdated'])
        if not d['pageInfo']['hasNextPage']:
            break
        after = d['pageInfo']['endCursor']
    return fehl, outd


def top_produkte(n_soll=58):
    q = ("FROM sessions SHOW sessions GROUP BY landing_page_path WHERE human_or_bot_session = 'human' "
         "AND landing_page_type = 'Product' SINCE -90d UNTIL today ORDER BY sessions DESC LIMIT 200")
    rows = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows}}}', {"q": q})['shopifyqlQuery']['tableData']['rows']
    hs = []
    for r in rows:
        m = re.search(r'/products/([^/?#]+)', r.get('landing_page_path') or '')
        if m and m.group(1) not in hs:
            hs.append(m.group(1))
    luecken = []; gezaehlt = 0
    for i in range(0, len(hs), 10):
        ch = hs[i:i + 10]
        d = gql('{' + ' '.join(f'p{j}: productByIdentifier(identifier:{{handle:"{h}"}}){{ handle status tags translations(locale:"fr"){{ key outdated }} }}' for j, h in enumerate(ch)) + '}')
        for j, h in enumerate(ch):
            p = d.get(f'p{j}')
            if not p or p['status'] != 'ACTIVE' or any(POD.search(t) for t in p['tags']):
                continue
            gezaehlt += 1
            if len(p['translations']) < 3 or any(t['outdated'] for t in p['translations']):
                luecken.append(h)
            if gezaehlt >= n_soll:
                return gezaehlt, luecken
    return gezaehlt, luecken


def fr_landungen(tage=90):
    """01.12.2026: das EHRLICHE Mass — welche /fr/-Seiten besuchen Französisch-Leser wirklich (ShopifyQL, Menschen), und tragen sie eine vollständige,
    aktuelle fr-Übersetzung? (Das alte «Top-58 Produkte» zählte die meistbesuchten Seiten der DEUTSCHEN Besucher; gemessen 01.12.: von 78 französischen
    Sitzungen in 90 T lagen 28 auf dem Rizinus-Ratgeber + -Produkt, die alte Zahl «54 ohne fr» sagte darüber nichts.)
    → (sitzungen, seiten, luecken[(sitzungen, art, handle, grund)])"""
    q = ("FROM sessions SHOW sessions GROUP BY landing_page_path WHERE human_or_bot_session = 'human' "
         f"SINCE -{tage}d UNTIL today ORDER BY sessions DESC LIMIT 400")
    rows = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows}}}', {"q": q})['shopifyqlQuery']['tableData']['rows']
    seiten, summe = [], 0
    for r in rows:
        p = (r.get('landing_page_path') or '').split('?')[0]
        if not (p == '/fr' or p.startswith('/fr/')):
            continue
        s = int(float(r['sessions'])); summe += s
        for art, rx in (('produkt', r'^/fr/products/([^/]+)'), ('kollektion', r'^/fr/collections/([^/]+)'),
                        ('artikel', r'^/fr/blogs/[^/]+/([^/]+)'), ('seite', r'^/fr/pages/([^/]+)')):
            m = re.match(rx, p)
            if m:
                seiten.append((s, art, unquote(m.group(1)))); break
    ids = {}
    for s, art, h in seiten:
        if art == 'produkt':
            d = gql('query($h:String!){x:productByIdentifier(identifier:{handle:$h}){id status}}', {"h": h})['x']
            if d and d['status'] == 'ACTIVE':
                ids[d['id']] = (s, art, h)
        elif art == 'kollektion':
            d = gql('query($h:String!){x:collectionByIdentifier(identifier:{handle:$h}){id}}', {"h": h})['x']
            if d:
                ids[d['id']] = (s, art, h)
        elif art == 'artikel':
            d = gql('query($q:String!){x:articles(first:1,query:$q){nodes{id}}}', {"q": f"handle:{h}"})['x']['nodes']
            if d:
                ids[d[0]['id']] = (s, art, h)
        else:
            d = gql('query($q:String!){x:pages(first:1,query:$q){nodes{id}}}', {"q": f"handle:{h}"})['x']['nodes']
            if d:
                ids[d[0]['id']] = (s, art, h)
    luecken = []
    lst = list(ids)
    for i in range(0, len(lst), 10):
        t = gql('query($ids:[ID!]!){ translatableResourcesByIds(first:10,resourceIds:$ids){ nodes{ resourceId translatableContent{ key value } translations(locale:"fr"){ key outdated } } } }',
                {"ids": lst[i:i + 10]})['translatableResourcesByIds']['nodes']
        for n in t:
            soll = {c['key'] for c in n['translatableContent'] if (c['value'] or '').strip()} - {'handle'}
            have = {x['key'] for x in n['translations']}
            if not have:
                grund = 'ohne fr'
            elif not soll <= have:
                grund = 'unvollständig'
            elif any(x['outdated'] for x in n['translations']):
                grund = 'veraltet'
            else:
                continue
            s, art, h = ids[n['resourceId']]
            luecken.append((s, art, h, grund))
    luecken.sort(reverse=True)
    return summe, len(seiten), luecken


def menu_kollektionen():
    handles = menu_handles()
    return len(handles), kollektionen_stand(handles)


def menu_handles():
    menus = gql('{ menus(first:20){ nodes{ items{ url items{ url items{ url } } } } } }')['menus']['nodes']
    urls = []
    def walk(items):
        for it in items:
            urls.append(it.get('url') or ''); walk(it.get('items') or [])
    for m in menus:
        walk(m['items'])
    # Menü-URLs tragen Emoji-Handles %-kodiert («%F0%9F%8E%81-geschenke-bis-chf-30»); collectionByIdentifier
    # kennt nur den dekodierten Handle («🎁-…») und gab für die rohe Form None — das wurde bis 05.10. still
    # übersprungen (Blindstelle, Prüferbefund). Jetzt: dekodieren, und None = Lücke, nie Erfolg.
    return sorted({unquote(re.search(r'/collections/([^/?#]+)', u).group(1)) for u in urls if '/collections/' in u})


def kollektionen_stand(handles):
    """Liste der Handles mit Lücke: nicht auflösbar, fehlendes fr-Feld oder veraltet. Kanarienvogel: ein
    erfundener Handle MUSS als «(nicht auflösbar)» zurückkommen."""
    fehl = []
    for i in range(0, len(handles), 10):
        ch = handles[i:i + 10]
        d = gql('query(' + ','.join(f'$h{j}:String!' for j in range(len(ch))) + '){' + ' '.join(f'c{j}: collectionByIdentifier(identifier:{{handle:$h{j}}}){{ id }}' for j in range(len(ch))) + '}',
                {f'h{j}': h for j, h in enumerate(ch)})
        ids = {}
        for j, h in enumerate(ch):
            c = d.get(f'c{j}')
            if not c:
                fehl.append(h + '(nicht auflösbar)')
            else:
                ids[c['id']] = h
        if not ids:
            continue
        # Soll = die DE-Felder, die wirklich Text tragen (ohne handle); Ist = fr-Keys, keiner veraltet
        t = gql('query($ids:[ID!]!){ translatableResourcesByIds(first:10,resourceIds:$ids){ nodes{ resourceId translatableContent{ key value } translations(locale:"fr"){ key outdated } } } }', {"ids": list(ids)})
        for n in t['translatableResourcesByIds']['nodes']:
            soll = {c['key'] for c in n['translatableContent'] if (c['value'] or '').strip()} - {'handle'}
            have = {x['key'] for x in n['translations']}
            if not soll <= have or any(x['outdated'] for x in n['translations']):
                fehl.append(ids[n['resourceId']])
    return fehl


def main():
    teile = []; warn = False
    for typ, name in (('MENU', 'Menü'), ('LINK', 'Links'), ('SHOP_POLICY', 'Policies'), ('FILTER', 'Filter')):   # 03.12.2026: Filter-Beschriftungen (Search & Discovery) — 4 von 8 hatten keine fr-Übersetzung (B12), automation/fr_filter_0312.py
        f, o = stand(typ)
        if f or o:
            warn = True; teile.append(f'{name} fehlt {f}/veraltet {o}')
    # 01.12.2026: ehrliches Mass = echte /fr/-Landeseiten (90 T). Das frühere «Top-58 Produkte ohne fr» (nach DEUTSCHEN Besuchen) und die Durchsicht aller
    # 740 Menü-Kollektionen (≈150 Abfragen, brach im Aufseher regelmässig nach 200 s ab → «FR: unklar») sind nur noch auf Wunsch da (FR_ALT=1).
    sitz, nseiten, luecken = fr_landungen()
    if luecken:
        warn = True
        gs = sum(x[0] for x in luecken)
        teile.append(f'/fr-Landeseiten {len(luecken)} von {nseiten} mit Lücke ({gs} von {sitz} Sitzungen/90 T): '
                     + ', '.join(f'{h[:34]}×{s} {g}' for s, a, h, g in luecken[:4]))
    n = nk = 0
    if os.environ.get('FR_ALT') == '1':
        n, alt_luecken = top_produkte()
        nk, fehl = menu_kollektionen()
        teile.append(f'(Info) Top-{n} DE-Produkte {len(alt_luecken)} ohne fr; Menü-Kollektionen {len(fehl)}/{nk} ohne fr')
    wp = [w for w in gql('{ webPresences(first:10){ nodes{ alternateLocales{locale} domain{ host } } } }')['webPresences']['nodes'] if w['domain'] and w['domain']['host'] == 'luxestyle.ch']
    alt = [l['locale'] for l in wp[0]['alternateLocales']] if wp else []
    live = 'fr' in alt
    if not live:
        teile.append(f'/fr NICHT veröffentlicht (WebPresence {alt}) — Betreiber-Klick oder webPresenceUpdate')
    print(('⚠️ ' if warn else '') + 'FR: ' + ('; '.join(teile) if teile else f'vollständig (Menü, Links, Policies, Filter; alle {nseiten} /fr-Landeseiten der letzten 90 T = {sitz} Sitzungen), /fr live'))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f'FR: unklar ({type(e).__name__}: {str(e)[:80]})')
