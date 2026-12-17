import json, sys, os
sys.path.insert(0, "/home/user/aban-news-landing/automation")
from kaufwille_zeile import gql
SICH = "/home/user/aban-news-landing/dropship/eu-1712/sicherung"
ZUSTAND = '''{markets(first:50){nodes{id name handle status type conditions{regionsCondition{regions(first:250){nodes{... on MarketRegionCountry{code}}}}}
 currencySettings{baseCurrency{currencyCode} localCurrencies roundingEnabled} priceInclusions{inclusiveTaxPricingStrategy inclusiveDutiesPricingStrategy}
 catalogs(first:5){nodes{id title status}} webPresences(first:5){nodes{id}}}}
 catalogs(first:50,type:MARKET){nodes{id title status publication{id autoPublish products(first:1){nodes{id}}} priceList{id name currency parent{adjustment{type value} settings{compareAtMode}} fixedPricesCount}}}
 priceLists(first:50){nodes{id name currency parent{adjustment{type value}} catalog{id}}}
 shop{enabledPresentmentCurrencies currencyCode}
 publications(first:50){nodes{id name catalog{id}}}}'''
def zustand(datei):
    r = gql(ZUSTAND)
    json.dump(r, open(os.path.join(SICH, datei), "w"), ensure_ascii=False, indent=1)
    return r.get("data") or r
LAND = {"AT": ("Österreich (Entwurf)", "at-entwurf", "AT-Entwurf Katalog", "AT-Entwurf EUR"),
        "FR": ("Frankreich (Entwurf)", "fr-entwurf", "FR-Entwurf Katalog", "FR-Entwurf EUR")}
def bau(land):
    name, handle, ktitel, pname = LAND[land]
    z = zustand(f"zustand_vor_{land.lower()}.json")
    vorh = [m for m in z["markets"]["nodes"] if m["handle"] == handle]
    if vorh and vorh[0]["catalogs"]["nodes"]:
        print(land, "Markt + Katalog existieren schon — nichts angelegt"); return
    if vorh:
        assert vorh[0]["status"] == "DRAFT", vorh[0]
        mid = vorh[0]["id"]; print(land, "Markt existiert (DRAFT), weiter mit Katalog", mid)
        return weiter(land, mid, ktitel, pname)
    if any(land in [c["code"] for c in m["conditions"]["regionsCondition"]["regions"]["nodes"]] for m in z["markets"]["nodes"]):
        print(land, "steht schon in einem Markt — Abbruch"); sys.exit(2)
    inp = {"name": name, "handle": handle, "status": "DRAFT", "conditions": {"regionsCondition": {"regions": [{"countryCode": land}]}},
           "currencySettings": {"baseCurrency": "EUR", "localCurrencies": False, "baseCurrencyManualRate": "1.0723", "roundingEnabled": True},
           "priceInclusions": {"taxPricingStrategy": "INCLUDES_TAXES_IN_PRICE"}}
    r = gql('''mutation($i:MarketCreateInput!){marketCreate(input:$i){market{id name handle status type
      conditions{regionsCondition{regions(first:5){nodes{... on MarketRegionCountry{code}}}}}
      currencySettings{baseCurrency{currencyCode} localCurrencies roundingEnabled} priceInclusions{inclusiveTaxPricingStrategy inclusiveDutiesPricingStrategy}}
      userErrors{field message code}}}''', {"i": inp})
    json.dump({"input": inp, "antwort": r}, open(os.path.join(SICH, f"markt_{land.lower()}_anlegen.json"), "w"), ensure_ascii=False, indent=1)
    d = (r.get("data") or r).get("marketCreate") or {}
    if d.get("userErrors") or not d.get("market"):
        print(land, "marketCreate FEHLER", r); sys.exit(2)
    mid = d["market"]["id"]
    if d["market"]["status"] != "DRAFT":
        print(land, "⚠️ Status nicht DRAFT → sofort löschen", d["market"]["status"])
        print(gql('mutation($id:ID!){marketDelete(id:$id){deletedId userErrors{message}}}', {"id": mid})); sys.exit(2)
    return weiter(land, mid, ktitel, pname)
def D(r):
    return r.get("data") or r
def weiter(land, mid, ktitel, pname):
    out = {}
    r = gql('''mutation($i:CatalogCreateInput!){catalogCreate(input:$i){catalog{id title status ... on MarketCatalog{markets(first:3){nodes{id status}}}} userErrors{field message}}}''',
            {"i": {"title": ktitel, "status": "DRAFT", "context": {"marketIds": [mid]}}})
    out["catalogCreate"] = r
    cid = D(r)["catalogCreate"]["catalog"]["id"]
    r = gql('''mutation($i:PublicationCreateInput!){publicationCreate(input:$i){publication{id autoPublish catalog{id}} userErrors{field message}}}''',
            {"i": {"catalogId": cid, "defaultState": "EMPTY", "autoPublish": False}})
    out["publicationCreate"] = r
    r = gql('''mutation($i:PriceListCreateInput!){priceListCreate(input:$i){priceList{id name currency parent{adjustment{type value} settings{compareAtMode}} catalog{id}} userErrors{field message code}}}''',
            {"i": {"name": pname, "currency": "EUR", "catalogId": cid,
                   "parent": {"adjustment": {"type": "PERCENTAGE_INCREASE", "value": 20}, "settings": {"compareAtMode": "ADJUSTED"}}}})
    out["priceListCreate"] = r
    json.dump(out, open(os.path.join(SICH, f"katalog_publikation_preisliste_{land.lower()}.json"), "w"), ensure_ascii=False, indent=1)
    fehler = [k for k, v in out.items() if D(v).get(k, {}).get("userErrors") or "errors" in v]
    print(land, "Markt", mid, "Katalog", cid, "Fehler:", fehler or "—")
    print(json.dumps(out, ensure_ascii=False)[:1500])
if __name__ == "__main__":
    for l in sys.argv[1:]:
        bau(l)
    zustand("zustand_nach_bau.json")
