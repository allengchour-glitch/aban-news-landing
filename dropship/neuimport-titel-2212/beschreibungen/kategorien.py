#!/usr/bin/env python3
"""Falsche Kategorie / Kollektionstags / Google-Felder / Rocklänge der berichtigten Produkte.
  python3 kategorien.py [--scharf]        python3 kategorien.py zurueck [--scharf]"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(H)))
sys.path.insert(0, R + "/automation")
from seo_autopilot import gql
ID = json.load(open(H + "/ids.json")); SICH = H + "/sicherung_kategorien.jsonl"
C = "Apparel & Accessories > Clothing > "
HEMD, DRESS, PULLI = "aa-1-13-7", "aa-1-4", "aa-1-13-12"
HH = "sort-herren-hemden"; HP = "sort-herren-pullover-cardigans sort-herren-pullover-strick such-herren-pullover"
KR = "kategorie-kleid sort-damen-kleider"
# n: (Kategorie, Tags weg, Tags dazu, Google-Kategorie)
P = {2: (HEMD, "", "", ""), 3: (HEMD, "such-herren-pullover", HH + " sort-herren-hemden-freizeit", ""), 6: (HEMD, "", "", ""),
 7: ("ap-2-17-4", "sort-tier-halsband-leine-sets sort-tier-sets-halsband", "", ""),
 8: ("lb-6", "sort-rucksaecke sort-wander-outdoor-rucksaecke sort-wasserdichte-rucksaecke", "", "Luggage & Bags > Duffel Bags"),
 9: ("aa-1-13-6", "kat-kinder-baby sort-kinder-baby sort-kinder-baby-kleider-oberteile", "", C + "Shirts & Tops"),
 10: (HEMD, "sort-herren-t-shirts", HH, ""), 12: (HEMD, HP, HH, ""), 13: (PULLI, "sort-damen-hoodies-hoodie", "", ""),
 14: ("aa-1-13-3", "kategorie-kleid", "", C + "Shirts & Tops"), 15: (DRESS, "sort-damen-tops", KR, C + "Dresses"),
 17: ("aa-1-13-6", "", "", ""), 18: (DRESS, "kategorie-rock sort-damen-roecke", KR, C + "Dresses"),
 19: (HEMD, "sort-herren-poloshirts", HH, ""), 21: ("aa-1-11", "kategorie-kleid", "", C + "Outfit Sets"),
 22: (HEMD, "", "", ""), 23: (HEMD, "", "", ""), 24: (DRESS, "kategorie-rock rock", "kategorie-kleid", C + "Dresses"),
 25: ("lb-1", "", "", ""),
 27: ("aa-1-10-2", "sort-herren-hemden sort-herren-hemden-business sort-herren-hemden-freizeit", "", C + "Outerwear > Coats & Jackets"),
 29: ("ap-2-32", "sort-tier-halsbaender", "", "Animals & Pet Supplies > Pet Supplies"),
 30: ("hb-3-2-7-2", "sort-nagellack-gel-lack", "", "Health & Beauty > Personal Care > Cosmetics > Nail Care > False Nails"),
 31: ("lb-1", "sort-damen-reisetaschen sort-herren-reisetaschen", "sort-rucksaecke", "Luggage & Bags > Backpacks"),
 33: ("aa-1-13-1", "sort-damen-t-shirts", "sort-damen-blusen-bluse", ""), 36: (HEMD, HP, HH, ""),
 39: ("", "sort-damen-roecke-maxi", "", C + "Skirts"), 40: ("aa-1-13-8", "hemd sort-herren-hemden sort-herren-hemden-freizeit", "sort-herren-t-shirts", ""),
 42: (PULLI, "sort-herren-hoodies sort-herren-hoodies-sweatshirts such-herren-jacken", "", ""),
 43: ("aa-1-13-14", "sort-damen-hoodies-hoodie weihnachten such-weihnachtspullover druckknoepfen", "", ""),
 45: (HEMD, "", "", ""), 46: (HEMD, "", "", ""), 47: (PULLI, "", "", ""), 48: (HEMD, "", "", ""), 49: ("", "", "", ""),
 51: ("aa-1-13-14", "", "", ""), 56: (DRESS, "kategorie-rock", "kategorie-kleid", C + "Dresses")}
ROCKLAENGE_WEG = {21, 39, 49}          # «Maxi (bodenlang)» bei Hose bzw. Minirock/Minikleid
FELDER = {9: {"age_group": "adult", "gender": "unisex"}}
Q = 'query($i:ID!){product(id:$i){title status tags productType category{id} metafields(first:60){nodes{namespace key type value}}}}'
UP = 'mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}'
TA = 'mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}'
TR = 'mutation($i:ID!,$t:[String!]!){tagsRemove(id:$i,tags:$t){userErrors{message}}}'
MS = 'mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}'
MD = 'mutation($m:[MetafieldIdentifierInput!]!){metafieldsDelete(metafields:$m){userErrors{message}}}'
cid = lambda x: "gid://shopify/TaxonomyCategory/" + x
mf = lambda p, ns, k: next((m for m in p["metafields"]["nodes"] if m["namespace"] == ns and m["key"] == k), None)
def run(q, v, k):
    e = gql(q, v)[k]["userErrors"]
    if e: raise RuntimeError(str(e))
def setze(pid, kat, weg, dazu, felder, loesche):
    """felder = [(ns,key,type,value)], loesche = [(ns,key)]"""
    if kat: run(UP, {"p": {"id": pid, "category": kat}}, "productUpdate")
    if weg: run(TR, {"i": pid, "t": weg}, "tagsRemove")
    if dazu: run(TA, {"i": pid, "t": dazu}, "tagsAdd")
    if felder: run(MS, {"m": [{"ownerId": pid, "namespace": a, "key": b, "type": c, "value": d} for a, b, c, d in felder]}, "metafieldsSet")
    if loesche: run(MD, {"m": [{"ownerId": pid, "namespace": a, "key": b} for a, b in loesche]}, "metafieldsDelete")
def main():
    scharf = "--scharf" in sys.argv; n_ok = 0
    if "zurueck" in sys.argv:
        for l in open(SICH):
            s = json.loads(l)
            if scharf:
                setze(s["id"], s["kat_alt"], s["dazu"], s["weg"], s["felder_alt"], s["neu_angelegt"])
            n_ok += 1
        print("zurueck", n_ok, "scharf" if scharf else "trocken"); return
    for n, (kat, weg, dazu, gk) in P.items():
        pid = "gid://shopify/Product/" + ID[n]; p = gql(Q, {"i": pid})["product"]
        if not p or p["status"] != "ACTIVE": print("nicht aktiv", n); continue
        alt_k = (p["category"] or {}).get("id")
        k = cid(kat) if kat and cid(kat) != alt_k else ""
        w = [t for t in weg.split() if t in p["tags"]]; d = [t for t in dazu.split() if t not in p["tags"]]
        felder, alt_f, neu_f, loesche = [], [], [], []
        soll = dict(FELDER.get(n, {}), **({"google_product_category": gk} if gk else {}))
        for key, v in soll.items():
            m = mf(p, "mm-google-shopping", key)
            if m and m["value"] == v: continue
            felder.append(("mm-google-shopping", key, m["type"] if m else "single_line_text_field", v))
            (alt_f.append(("mm-google-shopping", key, m["type"], m["value"])) if m else neu_f.append(("mm-google-shopping", key)))
        if n in ROCKLAENGE_WEG:
            m = mf(p, "shopify", "skirt-dress-length-type")
            if m: loesche.append(("shopify", "skirt-dress-length-type")); alt_f.append(("shopify", "skirt-dress-length-type", m["type"], m["value"]))
        if not (k or w or d or felder or loesche): continue
        print(n, p["title"][:50], "|", kat if k else "", "| -", " ".join(w), "| +", " ".join(d), "|", ",".join(soll) if felder else "", "Rocklänge weg" if loesche else "")
        if scharf:
            with open(SICH, "a") as f:
                f.write(json.dumps({"id": pid, "titel": p["title"], "kat_alt": alt_k if k else "", "weg": w, "dazu": d, "felder_alt": alt_f, "neu_angelegt": neu_f}, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
            setze(pid, k, w, d, felder, loesche)
            q = gql(Q, {"i": pid})["product"]
            assert (not k or q["category"]["id"] == k) and not set(w) & set(q["tags"]) and set(d) <= set(q["tags"]), ("Rücklesen", n)
        n_ok += 1
    print("Produkte", n_ok, "scharf" if scharf else "trocken")
main()
