# Messung für «Häufige Fragen» Runde 3 (30.11.2026): Preise + Titelwörter je Kollektion, nur ACTIVE und im Onlineshop veröffentlicht. Liest nur.
import json, sys, re, urllib.request, statistics, collections
tok = open('/tmp/cj_shop_token.txt').read().strip()
def gq(q, v=None):
    r = urllib.request.Request("https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(), headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=90))
Q = '''query($h:String!,$a:String){collectionByHandle(handle:$h){title products(first:250,after:$a){pageInfo{hasNextPage endCursor} nodes{title status tags priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}}}}}}'''
def holen(h):
    a = None; out = []
    while True:
        d = gq(Q, {"h": h, "a": a})["data"]["collectionByHandle"]
        out += d["products"]["nodes"]
        if not d["products"]["pageInfo"]["hasNextPage"]: return d["title"], out
        a = d["products"]["pageInfo"]["endCursor"]
for h in sys.argv[1:]:
    t, ps = holen(h)
    ps = [p for p in ps if p["status"] == "ACTIVE"]
    mins = sorted(float(p["priceRangeV2"]["minVariantPrice"]["amount"]) for p in ps)
    maxs = [float(p["priceRangeV2"]["maxVariantPrice"]["amount"]) for p in ps]
    med = statistics.median(mins)
    print(f"\n=== {h} «{t}»  aktiv+veröffentlicht: {len(ps)}")
    print(f"ab {mins[0]:.2f}  bis(max Variante) {max(maxs):.2f}  Median Einstieg {med:.2f}  unter 50: {sum(1 for m in mins if m<50)/len(mins):.0%}  unter 25: {sum(1 for m in mins if m<25)/len(mins):.0%}")
    ch = sum(1 for p in ps if 'profil-ch-lager' in p['tags']); print(f"mit profil-ch-lager: {ch}")
    wc = collections.Counter(w for p in ps for w in set(re.findall(r"[A-Za-zÄÖÜäöüß\-]{4,}", p["title"].lower())))
    print(", ".join(f"{w}:{n}" for w, n in wc.most_common(45)))
