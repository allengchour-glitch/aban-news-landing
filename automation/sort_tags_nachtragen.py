#!/usr/bin/env python3
"""Unterkategorie-Tags (sort-*/kat-*/kategorie-*) für neue Produkte ohne solche Tags nachtragen.
Nur ADDITIV (tagsAdd). Regeln: Typ-Tag nur wo bei älteren Produkten desselben productType >=90 % verbreitet,
Untertags nur per Titel-Wort mit Wortgrenzen. Trockenlauf Standard; --schreiben sichert nach
dropship/_sort_tags_sicherung.jsonl und liest zurück; --zurueck entfernt genau die gesicherten Zusätze.
Eingabe: JSON-Liste {id,title,productType,tags} (Standard /tmp/claude-0/ohne_sort.json)."""
import json, re, sys, collections
sys.path.insert(0, __file__.rsplit('/',1)[0])
SICH = __file__.rsplit('/',2)[0] + '/dropship/_sort_tags_sicherung.jsonl'

TYP = {  # productType -> immer (bei älteren >=90 %)
 'Haustierbedarf': ['kat-haustier', 'sort-haustier'],
 'Schmuck': ['sort-schmuck'],
 'Taschen': ['kat-taschen'],
 'Spielzeug & Spiele': ['kat-kinder-baby', 'sort-kinder-baby'],
 'Spass-Elektronik': ['kat-kinder-baby', 'sort-kinder-baby'],
 'Wellness & Aromatherapie': ['kat-aroma'],
}
W = lambda s: re.compile(s, re.I)
TITEL = [  # (productType oder None, Muster, Tags)
 ('Haustierbedarf', W(r'\b(hund\w*|welpe\w*)'), ['kat-hunde', 'sort-hunde']),
 ('Haustierbedarf', W(r'\b(katze\w*|kater\w*|kätzchen)'), ['kat-katzen']),
 ('Schmuck', W(r'\barmb[aä]nd(er)?\b|\barmreif'), ['kat-armbaender', 'sort-armbaender', 'kategorie-armband']),
 ('Schmuck', W(r'\bohrring|\bohrstecker|\bcreolen?\b'), ['kat-ohrringe', 'sort-ohrringe']),
 ('Herrenmode', W(r'\b(jacke|mantel|parka|weste)\b|\w+(jacke|mantel)\b'), ['sort-herren-jacken-maentel']),
 ('Herrenmode', W(r'\bhemd\b|\w+hemd\b(?<!unterhemd)'), ['sort-herren-hemden']),
 ('Damenmode', W(r'\bkleid\b|\w+kleid\b'), ['sort-damen-kleider', 'kategorie-kleid']),
 ('Damenmode', W(r'\b(schal|tuch|halstuch|stola)\b'), ['sort-damen-schals-tuecher']),
 ('Make-up', W(r'\bwimpern'), ['sort-kuenstliche-wimpern', 'sort-make-up']),
 ('Make-up', W(r'\blidschatten'), ['sort-lidschatten-paletten', 'sort-augen-make-up', 'sort-make-up']),
 ('Make-up', W(r'\b(lippenstift|lipgloss|lippen\w*)'), ['sort-lippen-make-up', 'sort-make-up']),
 ('Nageldesign', W(r'kunstn[aä]gel|press[- ]?on|n[aä]gel zum aufkleben|nageltips'), ['sort-kunstnaegel']),
 ('Nageldesign', W(r'nagelsticker|nail[- ]?art'), ['sort-nagelsticker-nail-art']),
 ('Büro & Home Office', W(r'laptop|tastatur|\bmaus\b|monitor|heftger|notizbuch|schul|ordner|stift|papier|schreib'), ['sort-buero', 'kat-buero']),
]
# Geprüfte Regeln aus Workflow wf_daaf43d8-7a5 (13.12.2026): Präzision >=0.9, Stütze >=8 im Altbestand, unabhängig nachgerechnet
try:
    for _ty, _m, _t in json.load(open(__file__.rsplit('/',1)[0] + '/sort_tags_regeln.json')):
        TITEL.append((_ty, re.compile(_m, re.I), _t))
except FileNotFoundError:
    pass
# Fallen (9b): kein Tier-Tag für Menschen-Ware mit Tiermotiv
NICHT = W(r'\b(motiv|print|aufdruck|druck|t-?shirt|pullover|hoodie|tasse|kissen)\b')

def vorschlag(p):
    t, typ, alt = p['title'], p.get('productType') or '', set(p['tags'])
    neu = list(TYP.get(typ, []))
    for ty, m, tags in TITEL:
        if ty and ty != typ: continue
        if ty == 'Haustierbedarf' and NICHT.search(t): continue
        if m.search(t): neu += tags
    return [x for x in dict.fromkeys(neu) if x not in alt]

def main():
    a = sys.argv[1:]
    if '--zurueck' in a:
        from kaufwille_zeile import gql
        for z in open(SICH):
            r = json.loads(z)
            gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}', {'id': r['id'], 't': r['neu']})
        print('zurück: fertig'); return
    if '--abrufen' in a:  # Aufseher: die 400 neuesten aktiven selbst holen
        from kaufwille_zeile import gql
        q = 'query($c:String){products(first:200,after:$c,sortKey:CREATED_AT,reverse:true,query:"status:active"){pageInfo{endCursor} nodes{id title productType tags}}}'
        ps, c = [], None
        for _ in range(2):
            d = gql(q, {'c': c})['products']; ps += d['nodes']; c = d['pageInfo']['endCursor']
        ps = [p for p in ps if not any(t.startswith(('sort-', 'kategorie-', 'kat-')) for t in p['tags'])]
    else:
        src = next((x for x in a if not x.startswith('--')), '/tmp/claude-0/ohne_sort.json')
        ps = json.load(open(src))
    plan = [(p, vorschlag(p)) for p in ps]
    plan = [(p, n) for p, n in plan if n]
    c = collections.Counter(x for _, n in plan for x in n)
    print(f'{len(plan)} von {len(ps)} Produkten bekommen Tags'); print(c.most_common())
    for p, n in plan[:(0 if '--schreiben' in a else 25)]: print(' ', p['productType'], '|', p['title'][:60], '->', n)
    if '--schreiben' not in a: print('TROCKENLAUF'); return
    from kaufwille_zeile import gql
    ok = 0
    with open(SICH, 'a') as f:
        for p, n in plan:
            f.write(json.dumps({'id': p['id'], 'neu': n}, ensure_ascii=False) + '\n'); f.flush()
            r = gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){node{... on Product{tags}} userErrors{message}}}', {'id': p['id'], 't': n})
            tags = set(((r.get('tagsAdd') or {}).get('node') or {}).get('tags') or [])
            ok += set(n) <= tags
    print(f'geschrieben+zurückgelesen: {ok}/{len(plan)}')

if __name__ == '__main__': main()
