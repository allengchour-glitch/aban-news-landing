#!/usr/bin/env python3
"""ausreisser_preis_0.py — absurde Einzel-Variantenpreise finden (Aufräum-Klasse 14.12.2026, dropship/SAUBER-AUDIT-1312.json).

Befund 13.12.: 27 Varianten in 14 aktiven Produkten kosten mehr als das 4-fache des Medians ihrer Geschwister (z. B. Sandale CHF 1'180.90
neben CHF 64.90); CJ liefert bei einzelnen Varianten einen falschen Einkaufspreis, der Preislauf rechnet ihn 1:1 hoch.

Dieses Werkzeug SCHREIBT STANDARDMÄSSIG NICHTS:
  python3 automation/ausreisser_preis_0.py --export    startet den Bulk-Export (Varianten, Preis, EK) und wartet; Ergebnis /tmp/ausreisser_export.jsonl
  python3 automation/ausreisser_preis_0.py --liste     Regel anwenden, Liste nach dropship/_ausreisser_preis_1412.tsv + Ausgabe
  SCHARF=1 python3 automation/ausreisser_preis_0.py --sperren   die Treffer unverkäuflich machen (inventoryPolicy DENY, Menge 0), Sicherung vorher
Regel: Preis > 4 × Median der Geschwister UND Preis − Median > 60 CHF, Titel ohne Set/Bundle/Stück/Pack. Verkauf wird gesperrt, NICHT der Preis
auf den Median gesenkt (ist der CJ-EK wirklich so hoch, wäre ein gesenkter Preis ein Verlust von mehreren hundert CHF je Bestellung).
Selbsttest: --selbsttest."""
import json, os, re, statistics, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

EXPORT = '/tmp/ausreisser_export.jsonl'
LISTE = 'dropship/_ausreisser_preis_1412.tsv'
SICHERUNG = 'dropship/_ausreisser_preis_sicherung_1412.jsonl'
MENGE = re.compile(r'\b(set|bundle|pack|stück|stuck|pcs|er[- ]set|\d+\s?(?:er|x|stk))\b', re.I)


def ausreisser(varianten):
    """varianten: [(id, titel, preis)] eines Produkts → [(id, titel, preis, median)] der Ausreisser."""
    if len(varianten) < 3:
        return []
    out = []
    for i, (vid, t, p) in enumerate(varianten):
        rest = [x[2] for j, x in enumerate(varianten) if j != i]
        med = statistics.median(rest)
        if p > 4 * med and p - med > 60 and not MENGE.search(t or ''):
            out.append((vid, t, p, med))
    return out


def selbsttest():
    v = [('a', 'Grau / 37', 1180.90), ('b', 'Blau / 38', 64.90), ('c', 'Blau / 39', 70.90), ('d', 'Rot / 40', 138.90)]
    assert [x[0] for x in ausreisser(v)] == ['a']
    assert ausreisser([('a', 'x', 30.0), ('b', 'y', 20.0), ('c', 'z', 25.0)]) == []
    assert ausreisser([('a', '10er Set', 300.0), ('b', '1 Stück', 30.0), ('c', '2 Stück', 50.0)]) == []
    assert ausreisser([('a', 'L', 100.0), ('b', 'M', 20.0)]) == []          # zu wenige Geschwister
    assert ausreisser([('a', 'L', 61.0), ('b', 'M', 20.0), ('c', 'S', 20.0)]) == []   # Abstand ≤ 60
    print('selbsttest OK')
    return 0


def export():
    from kaufwille_zeile import gql
    q = '''{ products(query: "status:active") { edges { node { id handle title
      variants { edges { node { id title price inventoryItem { id unitCost { amount } } } } } } } } }'''
    r = gql('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id status} userErrors{message}}}', {'q': q})['bulkOperationRunQuery']
    if r['userErrors']:
        print('FEHLER', r['userErrors']); return 1
    bid = r['bulkOperation']['id']
    print('Bulk gestartet', bid, flush=True)
    while True:
        time.sleep(30)
        n = gql('query($i:ID!){node(id:$i){... on BulkOperation{status errorCode objectCount url}}}', {'i': bid})['node']
        print(n['status'], n.get('objectCount'), flush=True)
        if n['status'] in ('COMPLETED', 'FAILED', 'CANCELED', 'EXPIRED'):
            break
    if n['status'] != 'COMPLETED' or not n.get('url'):
        print('FEHLER Bulk', n); return 1
    from bulk_laden import bulk_laden
    return 0 if bulk_laden(n['url'], EXPORT) else 3


def lesen():
    prod = {}
    titel = {}
    for l in open(EXPORT):
        d = json.loads(l)
        if '__parentId' in d:
            prod.setdefault(d['__parentId'], []).append((d['id'], d.get('title') or '', float(d['price']), (((d.get('inventoryItem') or {}).get('unitCost')) or {}).get('amount'), (d.get('inventoryItem') or {}).get('id')))
        else:
            titel[d['id']] = (d.get('handle'), d.get('title'))
    return prod, titel


def liste():
    prod, titel = lesen()
    n = 0
    with open(LISTE, 'w') as f:
        for pid, vs in prod.items():
            for vid, t, p, med in ausreisser([(v[0], v[1], v[2]) for v in vs]):
                ek = next((v[3] for v in vs if v[0] == vid), None)
                f.write('\t'.join([pid, titel.get(pid, ('?',))[0], vid, t, '%.2f' % p, '%.2f' % med, str(ek)]) + '\n')
                print(titel.get(pid, ('?',))[0], '|', t, '|', p, 'statt', med, '| EK', ek)
                n += 1
    print('FERTIG ausreisser_preis: %d Varianten in %d Produkten' % (n, len({l.split('\t')[0] for l in open(LISTE)})))
    return 0


def sperren():
    from kaufwille_zeile import gql
    scharf = os.environ.get('SCHARF') == '1'
    zeilen = [l.rstrip('\n').split('\t') for l in open(LISTE) if l.strip()]
    sich = open(SICHERUNG, 'a') if scharf else None
    loc = gql('{locations(first:1){nodes{id}}}')['locations']['nodes'][0]['id']
    ok = 0
    for pid, handle, vid, t, p, med, ek in zeilen:
        print(('SPERRE ' if scharf else 'TROCKEN ') + handle, t, p)
        if not scharf:
            continue
        info = gql('query($i:ID!){productVariant(id:$i){price inventoryPolicy inventoryItem{id tracked}}}', {'i': vid})['productVariant']
        if not info or abs(float(info['price']) - float(p)) > 0.01:
            print('  ÜBERSPRUNGEN (Preis hat sich geändert)'); continue
        sich.write(json.dumps({'variant': vid, 'preis': info['price'], 'policy': info['inventoryPolicy'], 'tracked': info['inventoryItem']['tracked']}) + '\n'); sich.flush()
        gql('mutation($i:ID!,$in:InventoryItemInput!){inventoryItemUpdate(id:$i,input:$in){userErrors{message}}}', {'i': info['inventoryItem']['id'], 'in': {'tracked': True}})
        r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}', {'p': pid, 'v': [{'id': vid, 'inventoryPolicy': 'DENY'}]})['productVariantsBulkUpdate']
        r2 = gql('mutation($in:InventorySetQuantitiesInput!){inventorySetQuantities(input:$in){userErrors{message}}}',
                 {'in': {'reason': 'correction', 'name': 'available', 'ignoreCompareQuantity': True, 'quantities': [{'inventoryItemId': info['inventoryItem']['id'], 'locationId': loc, 'quantity': 0}]}})['inventorySetQuantities']
        back = gql('query($i:ID!){productVariant(id:$i){inventoryPolicy inventoryQuantity}}', {'i': vid})['productVariant']
        if not r['userErrors'] and not r2['userErrors'] and back['inventoryPolicy'] == 'DENY' and back['inventoryQuantity'] == 0:
            ok += 1
        else:
            print('  FEHLER', r['userErrors'], r2['userErrors'], back)
    print('FERTIG sperren: %d von %d gesperrt (%s)' % (ok, len(zeilen), 'scharf' if scharf else 'trocken'))
    return 0


if __name__ == '__main__':
    a = sys.argv[1:] or ['--liste']
    sys.exit(selbsttest() if '--selbsttest' in a else export() if '--export' in a else sperren() if '--sperren' in a else liste())
