# Storefront-Probe DE/AT/FR/CH/LI (ohne Token, nur lesen; cartCreate legt nur einen anonymen Warenkorb an, keine Bestellung).
# Aufruf: python3 eu_storefront_probe.py [Varianten-GID] > datei.json
# Soll (solange kein EU-Markt aktiv ist): DE/AT/FR → localization.country = CH, availableCountries = [CH, LI], Warenkorb Menge 0
# ohne Versandoption; CH → Tarif «Standard» 4.90 (unter CHF 50) bzw. gratis; LI → 14.90.
import json, sys, urllib.request
URL = "https://au3j0y-hq.myshopify.com/api/2025-07/graphql.json"
def sf(q, v=None):
    req = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 luxe-probe"})
    return json.load(urllib.request.urlopen(req, timeout=40))
LAENDER = ["DE", "AT", "FR", "CH", "LI"]
ADR = {"DE": ("Berlin", "10115"), "AT": ("Wien", "1010"), "FR": ("Paris", "75001"), "CH": ("Zürich", "8001"), "LI": ("Vaduz", "9490")}
loc = '''query($c:CountryCode!) @inContext(country:$c){ localization{ country{isoCode currency{isoCode}} availableCountries{isoCode} market{handle} }
 products(first:1, query:"available_for_sale:true"){ nodes{ title variants(first:1){nodes{id price{amount currencyCode}}} } } }'''
cart = '''mutation($i:CartInput!){ cartCreate(input:$i){ cart{ id cost{totalAmount{amount currencyCode}} lines(first:2){nodes{quantity}}
 deliveryGroups(first:3){nodes{deliveryOptions{title estimatedCost{amount currencyCode}}}} buyerIdentity{countryCode} }
 userErrors{field message code} warnings{code message} } }'''
out = {}
for c in LAENDER:
    out["loc_" + c] = sf(loc, {"c": c})
vid = sys.argv[1] if len(sys.argv) > 1 else out["loc_CH"]["data"]["products"]["nodes"][0]["variants"]["nodes"][0]["id"]
out["variant"] = vid
for c in LAENDER:
    stadt, plz = ADR[c]
    i = {"lines": [{"merchandiseId": vid, "quantity": 1}], "buyerIdentity": {"countryCode": c, "deliveryAddressPreferences": [
        {"deliveryAddress": {"country": c, "city": stadt, "zip": plz, "address1": "Teststrasse 1", "firstName": "Test", "lastName": "Probe"}}]}}
    r = sf(cart, {"i": i})
    try:
        r["data"]["cartCreate"]["cart"]["id"] = "(entfernt)"
    except Exception:
        pass
    out["cart_" + c] = r
# Kurzurteil
kurz = {}
for c in LAENDER:
    l = out["loc_" + c]["data"]["localization"]
    k = (out["cart_" + c].get("data") or {}).get("cartCreate") or {}
    ca = k.get("cart") or {}
    kurz[c] = {"land": l["country"]["isoCode"], "waehrung": l["country"]["currency"]["isoCode"],
               "verfuegbar": [x["isoCode"] for x in l["availableCountries"]], "markt": (l.get("market") or {}).get("handle"),
               "menge": [n["quantity"] for n in (ca.get("lines") or {}).get("nodes", [])],
               "versand": [(o["title"], o["estimatedCost"]["amount"]) for g in (ca.get("deliveryGroups") or {}).get("nodes", []) for o in g["deliveryOptions"]],
               "warnungen": [w["code"] for w in k.get("warnings") or []]}
out["kurz"] = kurz
print(json.dumps(out, ensure_ascii=False, indent=1))
