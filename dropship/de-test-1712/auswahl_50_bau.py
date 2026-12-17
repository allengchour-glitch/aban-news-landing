#!/usr/bin/env python3
"""auswahl_50_bau.py — DE-Test: die ≤50 Produkte aus auswahl_50.tsv in den DRAFT-Katalog bringen (17.12.2026).

Schritte (nur mit SCHARF=1 schreibend; ohne = Trockenlauf + Sicherung):
  1. Tag «markt-de-test» per tagsAdd (sonst nichts an den Produkten).
  2. publicationUpdate(publishablesToAdd) in die Katalog-Publikation 412380397959 (Katalog bleibt DRAFT).
  3. priceListFixedPricesAdd in die Preisliste 54021292423: EUR = ceil(CH/0.9326*1.19-0.9)+0.9 je Variante,
     compareAtPrice nur wenn CH einen (> Preis) hat, gleiche Formel.
  Danach Zurücklesen von Tag-Menge, Publikation und Festpreisen.
Aufruf:  python3 auswahl_50_bau.py            (Trockenlauf)
         SCHARF=1 python3 auswahl_50_bau.py   (schreiben)
Rückweg: auswahl_50_bau.md §Rückweg.
"""
import json, os, sys, datetime as dt
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from kaufwille_zeile import gql            # noqa: E402
from markt_de_sortiment import eur_preis   # noqa: E402

TAG = "markt-de-test"
PUB = "gid://shopify/Publication/412380397959"
PL = "gid://shopify/PriceList/54021292423"
MARKT = "gid://shopify/Market/129884422535"
SICH = os.path.join(HIER, "sicherung")
SCHARF = os.environ.get("SCHARF") == "1"
STEMPEL = dt.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

ids = [l.split("\t")[0] for l in open(os.path.join(HIER, "auswahl_50.tsv"), encoding="utf-8").read().splitlines()[1:] if l.strip()]
assert len(ids) == len(set(ids)) and 0 < len(ids) <= 50, len(ids)


def lies_produkte():
    out = []
    for pid in ids:
        vs, cur = [], None
        while True:
            d = gql("""query($id:ID!,$c:String){ product(id:$id){ id handle title status tags
                 variants(first:100, after:$c){ pageInfo{hasNextPage endCursor} nodes{ id title price compareAtPrice } } } }""",
                    {"id": pid, "c": cur})
            p = d["product"]
            vs += p["variants"]["nodes"]
            if not p["variants"]["pageInfo"]["hasNextPage"]:
                break
            cur = p["variants"]["pageInfo"]["endCursor"]
        p["variants"] = vs
        out.append(p)
    return out


def festpreise_lesen():
    res, cur = {}, None
    while True:
        d = gql("""query($c:String){ priceList(id:"%s"){ prices(first:250, after:$c, originType:FIXED){ pageInfo{hasNextPage endCursor}
             nodes{ variant{id} price{amount currencyCode} compareAtPrice{amount currencyCode} } } } }""" % PL, {"c": cur})
        pr = d["priceList"]["prices"]
        for n in pr["nodes"]:
            res[n["variant"]["id"]] = (n["price"]["amount"], n["compareAtPrice"]["amount"] if n["compareAtPrice"] else None)
        if not pr["pageInfo"]["hasNextPage"]:
            return res
        cur = pr["pageInfo"]["endCursor"]


def tag_traeger():
    res, cur = [], None
    while True:
        d = gql("""query($c:String){ products(first:250, after:$c, query:"tag:'%s'"){ pageInfo{hasNextPage endCursor} nodes{id} } }""" % TAG, {"c": cur})
        res += [n["id"] for n in d["products"]["nodes"]]
        if not d["products"]["pageInfo"]["hasNextPage"]:
            return res
        cur = d["products"]["pageInfo"]["endCursor"]


def in_pub(pids):
    d = gql("""query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product{ id pub:publishedOnPublication(publicationId:"%s") } } }""" % PUB, {"ids": pids})
    return {n["id"]: n["pub"] for n in d["nodes"] if n}


def zustand_markt():
    return gql("""{ m:market(id:"%s"){status enabled handle} pub:publication(id:"%s"){autoPublish catalog{id status}}
               pl:priceList(id:"%s"){fixedPricesCount currency} }""" % (MARKT, PUB, PL))


def soll_preise(prods):
    soll = {}
    for p in prods:
        for v in p["variants"]:
            pr = eur_preis(v["price"])
            ca = None
            if v["compareAtPrice"] and float(v["compareAtPrice"]) > float(v["price"]):
                ca = eur_preis(v["compareAtPrice"])
                if ca <= pr:
                    ca = None
            soll[v["id"]] = (pr, ca)
    return soll


def main():
    os.makedirs(SICH, exist_ok=True)
    prods = lies_produkte()
    vorher = {"zeit": STEMPEL, "markt": zustand_markt(), "tag_traeger": tag_traeger(), "festpreise": festpreise_lesen(),
              "in_publikation": in_pub(ids), "produkte": prods}
    pfad = os.path.join(SICH, f"auswahl50_vorher_{STEMPEL}.json")
    json.dump(vorher, open(pfad, "w"), ensure_ascii=False, indent=1)
    m = vorher["markt"]
    assert m["m"]["status"] == "DRAFT" and m["m"]["enabled"] is False, m
    assert m["pub"]["catalog"]["status"] == "DRAFT", m
    nicht_aktiv = [p["handle"] for p in prods if p["status"] != "ACTIVE"]
    fremd = [x for x in vorher["tag_traeger"] if x not in ids]
    soll = soll_preise(prods)
    print(f"Sicherung: {pfad}")
    print(f"Produkte {len(prods)}, Varianten {len(soll)}, nicht aktiv {nicht_aktiv}, fremde Tag-Träger {fremd}")
    print(f"Tag fehlt bei {sum(TAG not in p['tags'] for p in prods)}; in Publikation schon {sum(vorher['in_publikation'].values())}; "
          f"Festpreise vorher {len(vorher['festpreise'])}")
    print(f"EUR-Preis min {min(s[0] for s in soll.values())} max {max(s[0] for s in soll.values())}; mit compareAt {sum(1 for s in soll.values() if s[1])}")
    json.dump({k: list(v) for k, v in soll.items()}, open(os.path.join(SICH, f"auswahl50_soll_preise_{STEMPEL}.json"), "w"), indent=1)
    if nicht_aktiv or fremd:
        print("STOPP: nicht aktiv oder fremde Tag-Träger"); sys.exit(2)
    if not SCHARF:
        print("Trockenlauf — nichts geschrieben."); return

    log = {"zeit": STEMPEL, "tagsAdd": [], "publicationUpdate": None, "priceListFixedPricesAdd": []}
    # 1 Tag
    for p in prods:
        if TAG in p["tags"]:
            continue
        r = gql("""mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id, tags:$t){ userErrors{field message} } }""", {"id": p["id"], "t": [TAG]})
        log["tagsAdd"].append([p["id"], r["tagsAdd"]["userErrors"]])
    # 2 Publikation
    r = gql("""mutation($id:ID!,$i:PublicationUpdateInput!){ publicationUpdate(id:$id, input:$i){ userErrors{field message} } }""",
            {"id": PUB, "i": {"publishablesToAdd": ids}})
    log["publicationUpdate"] = r["publicationUpdate"]["userErrors"]
    # 3 Festpreise
    eintraege = []
    for vid, (pr, ca) in soll.items():
        e = {"variantId": vid, "price": {"amount": f"{pr:.2f}", "currencyCode": "EUR"}}
        if ca:
            e["compareAtPrice"] = {"amount": f"{ca:.2f}", "currencyCode": "EUR"}
        eintraege.append(e)
    for i in range(0, len(eintraege), 250):
        r = gql("""mutation($pl:ID!,$p:[PriceListPriceInput!]!){ priceListFixedPricesAdd(priceListId:$pl, prices:$p){
                  prices{ variant{id} } userErrors{field message code} } }""", {"pl": PL, "p": eintraege[i:i + 250]})
        x = r["priceListFixedPricesAdd"]
        log["priceListFixedPricesAdd"].append({"n": len(x["prices"] or []), "fehler": x["userErrors"]})
    json.dump(log, open(os.path.join(SICH, f"auswahl50_schreiblog_{STEMPEL}.json"), "w"), ensure_ascii=False, indent=1)

    # Zurücklesen
    traeger = tag_traeger()
    pub = in_pub(ids)
    fp = festpreise_lesen()
    abw = [vid for vid, (pr, ca) in soll.items()
           if vid not in fp or float(fp[vid][0]) != pr or (float(fp[vid][1]) if fp[vid][1] else None) != ca]
    nachher = {"markt": zustand_markt(), "tag_traeger": traeger, "in_publikation": pub, "festpreise_n": len(fp), "abweichungen": abw}
    json.dump(nachher, open(os.path.join(SICH, f"auswahl50_nachher_{STEMPEL}.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"tag_traeger": len(traeger), "tag_traeger_fremd": [x for x in traeger if x not in ids],
                      "in_pub": sum(pub.values()), "festpreise": len(fp), "abweichungen": len(abw),
                      "markt": nachher["markt"], "fehler_tag": [x for x in log["tagsAdd"] if x[1]],
                      "fehler_pub": log["publicationUpdate"], "fehler_preise": [x for x in log["priceListFixedPricesAdd"] if x["fehler"]]},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
