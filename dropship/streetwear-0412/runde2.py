#!/usr/bin/env python3
"""Streetwear-Regal, Runde 2 (04.12.2026, Betreiber «und viele mehr»): 263 weitere Stücke (97 stark = A, 166 solide = B) nach Bildsichtung von 820 Kandidaten.

Auswahl: dropship/streetwear-0412/auswahl2.json (aus pool_bauen.py + Kontaktbögen, Sichtung einzeln durch die Sitzung, kein Workflow — der wurde vom Berechtigungssystem abgelehnt).
  python3 dropship/streetwear-0412/runde2.py            Trockenlauf: frisch gegen den Shop prüfen, Reihenfolge und Startseiten-Pool berechnen
  LIVE=1 python3 dropship/streetwear-0412/runde2.py     Tags setzen (look-streetwear + start-geprueft-0412; die 48 der Startseite zusätzlich look-streetwear-start),
                                                        Pool-Regel auf look-streetwear-start umstellen, beide Sammlungen sortieren, nachzählen
  ZURUECK=1 LIVE=1 python3 …                            nimmt die Tags der Runde 2 wieder weg und stellt die Pool-Regel auf look-streetwear (Stand Runde 1)
Startseite: der Pool zeigt höchstens die ersten 50 Positionen (lx_pool_n at_most 50) — darum eine eigene Pool-Regel mit den 48 besten, nicht die ganze Sammlung.
"""
import json, os, re, sys, time, urllib.request, collections

HIER = os.path.dirname(os.path.abspath(__file__))
SHOP = "au3j0y-hq.myshopify.com"
TOKEN = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
LIVE, ZURUECK = os.environ.get("LIVE") == "1", os.environ.get("ZURUECK") == "1"
TAG, TAG2, TAGP = "look-streetwear", "start-geprueft-0412", "look-streetwear-start"
STOPS = 'google-policy-flag,nicht-live,18plus,adult,gmc-adult,compliance-pruefen,verdeckte-ueberwachung,medizinprodukt,social-pause,-raus-,geprueft-gesperrt,marge-verlust,verlust-auto,us-netzteil,nicht-versendbar,nicht-bewerben,klinge,waffe,lizenz,kostuem,halloween'.split(',')
GRUPPEN = ["hoodie", "hemd", "strick", "shirt", "jacke"]
VORN = 11  # die ersten elf der Runde 1 («stärkste zuerst»)


def gql(q, v=None, tries=8):
    for i in range(tries):
        r = urllib.request.Request(f"https://{SHOP}/admin/api/2025-10/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN})
        d = json.load(urllib.request.urlopen(r, timeout=90))
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d.get("errors", [])):
            time.sleep(3 * (i + 1)); continue
        return d
    return d


def rundlauf(items, grenzen=None):
    """Gruppen reihum (hoodie, hemd, strick, shirt, jacke); grenzen = {gruppe: höchstens n}."""
    eimer = {g: [x for x in items if x["gruppe"] == g] for g in GRUPPEN}
    out, n = [], collections.Counter()
    while any(eimer.values()):
        for g in GRUPPEN:
            if eimer[g]:
                if grenzen and n[g] >= grenzen.get(g, 10**9): eimer[g] = []; continue
                out.append(eimer[g].pop(0)); n[g] += 1
    return out


def pruefen(items):
    ids = [x["id"] for x in items]; ok, schlecht = [], []
    for i in range(0, len(ids), 25):
        d = gql('query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id title status tags featuredMedia{ id } variants(first:30){ nodes{ availableForSale } } } } }', {"ids": ids[i:i+25]})
        for n in d["data"]["nodes"]:
            if not n: continue
            tt = "|".join(n["tags"]).lower()
            hit = [s for s in STOPS if s in tt]
            if n["status"] != "ACTIVE" or hit or not n["featuredMedia"] or not any(v["availableForSale"] for v in n["variants"]["nodes"]):
                schlecht.append((n["id"], n["title"][:50], n["status"], hit))
            else: ok.append(n["id"])
        time.sleep(1)
    return set(ok), schlecht


def main():
    alt = json.load(open(f"{HIER}/auswahl.json"))
    neu = json.load(open(f"{HIER}/auswahl2.json"))
    if ZURUECK:
        zurueck(neu); return
    ok, schlecht = pruefen(neu)
    print(f"Prüfung: {len(ok)} von {len(neu)} gültig; ausgeschieden {len(schlecht)}")
    for s in schlecht[:10]: print("   ✗", s)
    neu = [x for x in neu if x["id"] in ok]
    A = rundlauf([x for x in neu if x["tier"] == "A"])
    B = rundlauf([x for x in neu if x["tier"] == "B"])
    pool_neu = rundlauf(A, {"hoodie": 9, "hemd": 7, "strick": 8, "shirt": 8, "jacke": 5})[:48 - VORN]
    pool = alt[:VORN] + pool_neu
    seite = alt[:VORN] + A + alt[VORN:] [:0] + rundlauf(B + [dict(x, gruppe=gr(x["title"])) for x in alt[VORN:]])
    print(f"Seite: {len(seite)} Stücke ({VORN} Runde-1-Spitze + {len(A)} A + {len(seite) - VORN - len(A)} B/Rest) · Startseiten-Pool: {len(pool)}")
    print("Pool-Gruppen:", dict(collections.Counter(x.get('gruppe', 'alt') for x in pool)))
    if not LIVE:
        print("Trockenlauf — nichts geschrieben."); return
    alle = {x["id"] for x in seite}
    ids_neu = [x["id"] for x in neu]; ids_pool = {x["id"] for x in pool}
    # 1) Tags
    for i in range(0, len(ids_neu), 20):
        teil = ids_neu[i:i+20]
        q = "mutation{ " + " ".join(f'a{j}: tagsAdd(id:"{pid}", tags:["{TAG}","{TAG2}"{(chr(44) + chr(34) + TAGP + chr(34)) if pid in ids_pool else ""}]){{ userErrors{{ message }} }}' for j, pid in enumerate(teil)) + " }"
        d = gql(q); fehl = [e for e in (d.get("errors") or [])] + [u for v in (d.get("data") or {}).values() for u in (v or {}).get("userErrors", [])]
        print(f"Tags {i+1}-{i+len(teil)}:", "ok" if not fehl else fehl); time.sleep(1)
    alt_ids = [x["id"] for x in alt[:VORN]]
    q = "mutation{ " + " ".join(f'a{j}: tagsAdd(id:"{pid}", tags:["{TAGP}"]){{ userErrors{{ message }} }}' for j, pid in enumerate(alt_ids)) + " }"
    print("Pool-Tag Runde-1-Spitze:", gql(q).get("errors") or "ok")
    # 2) Pool-Regel umstellen
    ids = json.load(open(f"{HIER}/sammlungen.json"))
    r = gql('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ collection{ id } userErrors{ message } } }',
            {"i": {"id": ids["startseite-pool-streetwear"], "ruleSet": {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": TAGP}]}}})
    print("Pool-Regel:", r["data"]["collectionUpdate"]["userErrors"] or "ok")
    # 3) nachzählen
    soll = {"streetwear-grafik": len(seite), "startseite-pool-streetwear": len(pool)}
    for _ in range(12):
        time.sleep(10)
        z = {h: gql('query($id:ID!){ collection(id:$id){ productsCount{ count } } }', {"id": ids[h]})["data"]["collection"]["productsCount"]["count"] for h in soll}
        print("Mitglieder:", z, "erwartet", soll)
        if all(z[h] >= soll[h] for h in soll) and z["startseite-pool-streetwear"] == soll["startseite-pool-streetwear"]: break
    # 4) Reihenfolge
    for h, liste in (("streetwear-grafik", seite), ("startseite-pool-streetwear", pool)):
        moves = [{"id": x["id"], "newPosition": str(i)} for i, x in enumerate(liste)]
        for k in range(0, len(moves), 100):
            d = gql('mutation($id:ID!,$m:[MoveInput!]!){ collectionReorderProducts(id:$id, moves:$m){ job{ id } userErrors{ field message } } }', {"id": ids[h], "m": moves[k:k+100]})
            print("sortiert", h, k, d["data"]["collectionReorderProducts"]["userErrors"] or "ok"); time.sleep(2)
    json.dump({"seite": [x["id"] for x in seite], "pool": [x["id"] for x in pool]}, open(f"{HIER}/stand_runde2.json", "w"))


def gr(t):
    if re.search(r'Hoodie|Kapuzenpullover|Kapuzen|Zip-?Up|Sweatjacke', t, re.I): return "hoodie"
    if re.search(r'Jacke|Weste|Bomber|Mantel', t, re.I): return "jacke"
    if re.search(r'Hemd|Hawaii', t, re.I): return "hemd"
    if re.search(r'T-?Shirt|Langarmshirt|Kurzarmshirt|Oberteil|Shirt', t, re.I): return "shirt"
    return "strick"


def zurueck(neu):
    ids = json.load(open(f"{HIER}/sammlungen.json"))
    r = gql('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ userErrors{ message } } }',
            {"i": {"id": ids["startseite-pool-streetwear"], "ruleSet": {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": TAG}]}}})
    print("Pool-Regel zurück auf", TAG, r["data"]["collectionUpdate"]["userErrors"] or "ok")
    alle = [x["id"] for x in neu] + [x["id"] for x in json.load(open(f"{HIER}/auswahl.json"))[:VORN]]
    for i in range(0, len(alle), 20):
        q = "mutation{ " + " ".join(f'a{j}: tagsRemove(id:"{pid}", tags:["{TAG}","{TAG2}","{TAGP}"]){{ userErrors{{ message }} }}' for j, pid in enumerate(alle[i:i+20])) + " }"
        gql(q); time.sleep(1)
    # Runde-1-Stücke behalten look-streetwear + start-geprueft (wurden oben für die Neuen mit entfernt, falls identisch — Runde 1 neu setzen):
    alt = [x["id"] for x in json.load(open(f"{HIER}/auswahl.json"))]
    for i in range(0, len(alt), 20):
        q = "mutation{ " + " ".join(f'a{j}: tagsAdd(id:"{pid}", tags:["{TAG}","{TAG2}"]){{ userErrors{{ message }} }}' for j, pid in enumerate(alt[i:i+20])) + " }"
        gql(q); time.sleep(1)
    print("Runde-2-Tags entfernt:", len(neu), "· Runde-1-Tags erneuert:", len(alt))


if __name__ == "__main__":
    main()
