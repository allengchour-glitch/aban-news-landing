#!/usr/bin/env python3
"""weihnachtsseite_zeitlos_2712.py — Seite «weihnachtsgeschenke-last-minute» nach dem Fest zeitlos fassen (27.12.2026).

ANLASS: letzter Weihnachtsrest laut saison_wache.py --reste weihnachten. Adresse bleibt (Links, Google), nur Titel, erste Überschrift und Suchtexte
werden zeitlos, DE und FR. Ohne SCHARF=1 nur Anzeige. Rückweg: SCHARF=1 … --zurueck (Sicherung dropship/_weihnachtsseite_zeitlos_2712.json).
"""
import json, os, re, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import heilversprechen_wache as hw
SICH = os.path.join(HIER, '..', 'dropship', '_weihnachtsseite_zeitlos_2712.json')
SEITE = 'gid://shopify/Page/698005782913'
NEU = {'title': 'Last-Minute-Geschenke: Geschenkkarte und Ideen',
       'title_tag': 'Last-Minute-Geschenke: Karte per E-Mail | LuxeStyle CH',
       'description_tag': 'Kurzfristig ein Geschenk gesucht? Digitale Geschenkkarte per E-Mail, dazu Geschenkideen mit Lieferung in 10–20 Werktagen.'}
FR = {'title': 'Cadeaux de dernière minute : carte cadeau et idées',
      'meta_title': 'Cadeaux de dernière minute : carte par e-mail | LuxeStyle',
      'meta_description': 'Encore un cadeau à choisir ? Carte cadeau numérique par e-mail et idées de cadeaux avec livraison en 10 à 20 jours ouvrables.'}
ERSTE = re.compile(r'\s*<h2>[^<]*(?:Weihnacht|Noël)[^<]*</h2>')
Q = 'query($i:ID!){page(id:$i){title body metafields(first:20,namespace:"global"){nodes{key value}}} translatableResource(resourceId:$i){translatableContent{key digest} translations(locale:"fr"){key value outdated}}}'


def g(q, v):
    r = hw.gql(q, v)
    if r.get('errors'):
        raise RuntimeError(str(r['errors'])[:300])
    return r['data']


def lesen():
    d = g(Q, {'i': SEITE}); t = d['translatableResource']
    return {'title': d['page']['title'], 'body': d['page']['body'], **{m['key']: m['value'] for m in d['page']['metafields']['nodes']},
            'fr': {x['key']: x['value'] for x in t['translations']}}, {c['key']: c['digest'] for c in t['translatableContent']}, any(x['outdated'] for x in t['translations'])


def schreiben(z):
    e = g('mutation($i:ID!,$p:PageUpdateInput!){pageUpdate(id:$i,page:$p){userErrors{field message}}}', {'i': SEITE, 'p': {'title': z['title'], 'body': z['body'],
        'metafields': [{'namespace': 'global', 'key': k, 'type': 'single_line_text_field' if k == 'title_tag' else 'multi_line_text_field', 'value': z[k]} for k in ('title_tag', 'description_tag')]}})
    assert not e['pageUpdate']['userErrors'], e
    _, dig, _ = lesen()                                   # Prüfsummen NACH dem deutschen Schreiben
    e = g('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}',
          {'i': SEITE, 't': [{'key': k, 'locale': 'fr', 'value': v, 'translatableContentDigest': dig[k]} for k, v in z['fr'].items() if k in dig]})
    assert not e['translationsRegister']['userErrors'], e
    jetzt, _, alt = lesen()
    assert jetzt['title'] == z['title'] and jetzt['title_tag'] == z['title_tag'] and jetzt['fr']['title'] == z['fr']['title'] and not alt, 'zurückgelesen anders'
    print('geschrieben und zurückgelesen:', jetzt['title'], '|', jetzt['fr']['title'])


ist, _, _ = lesen()
if '--zurueck' in sys.argv:
    soll = json.load(open(SICH, encoding='utf-8'))
else:
    soll = {**ist, **NEU, 'body': ERSTE.sub('', ist['body'], count=1), 'fr': {**ist['fr'], **FR, 'body_html': ERSTE.sub('', ist['fr']['body_html'], count=1)}}
for k in ('title', 'title_tag', 'description_tag'):
    print(f'{k}: {ist.get(k)} → {soll[k]}')
print('Text DE beginnt:', soll['body'][:110]); print('Text FR beginnt:', soll['fr']['body_html'][:110])
print('Weihnachten im neuen Text:', len(re.findall(r'Weihnacht|Noël', json.dumps(soll, ensure_ascii=False))))
if os.environ.get('SCHARF') == '1':
    if '--zurueck' not in sys.argv and not os.path.exists(SICH):
        json.dump(ist, open(SICH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    schreiben(soll)
