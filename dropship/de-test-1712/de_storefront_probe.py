# Storefront-Probe DE/CH (ohne Token): Aufruf python3 de_storefront_probe.py [Varianten-GID] — DE muss [CH,LI] + Menge 0 zeigen.
import json, sys, urllib.request, os
URL="https://au3j0y-hq.myshopify.com/api/2025-07/graphql.json"
def sf(q, v=None):
    req=urllib.request.Request(URL, data=json.dumps({"query":q,"variables":v or {}}).encode(),
        headers={"Content-Type":"application/json","User-Agent":"Mozilla/5.0 luxe-probe"})
    return json.load(urllib.request.urlopen(req, timeout=40))
out={}
loc='''query($c:CountryCode!) @inContext(country:$c){ localization{ country{isoCode currency{isoCode}} availableCountries{isoCode} market{handle} } products(first:1, query:"available_for_sale:true"){ nodes{ title variants(first:1){nodes{id price{amount currencyCode}}} } } }'''
for c in ["DE","CH"]:
    out["loc_"+c]=sf(loc,{"c":c})
vid=sys.argv[1] if len(sys.argv)>1 else out["loc_CH"]["data"]["products"]["nodes"][0]["variants"]["nodes"][0]["id"]
cart='''mutation($i:CartInput!){ cartCreate(input:$i){ cart{ id cost{totalAmount{amount currencyCode}} lines(first:2){nodes{quantity merchandise{... on ProductVariant{id}}}} deliveryGroups(first:3){nodes{deliveryOptions{title estimatedCost{amount currencyCode}}}} buyerIdentity{countryCode} } userErrors{field message code} warnings{code message} } }'''
adr={"DE":{"country":"DE","city":"Berlin","zip":"10115","address1":"Teststrasse 1","firstName":"Test","lastName":"Probe"},
     "CH":{"country":"CH","city":"Zürich","zip":"8001","address1":"Teststrasse 1","firstName":"Test","lastName":"Probe"}}
for c in ["DE","CH"]:
    i={"lines":[{"merchandiseId":vid,"quantity":1}],"buyerIdentity":{"countryCode":c,
        "deliveryAddressPreferences":[{"deliveryAddress":adr[c]}]}}
    r=sf(cart,{"i":i})
    try: r["data"]["cartCreate"]["cart"]["id"]="(entfernt)"
    except Exception: pass
    out["cart_"+c]=r
out["variant"]=vid
print(json.dumps(out,ensure_ascii=False,indent=1))
