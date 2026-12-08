#!/usr/bin/env python3
"""e_unbeteiligt.py — Prüfung E (08.12.2026), NUR LESEN: (8) nichts Unbeteiligtes im Shop geändert? Eigener Code.
Liest: Kollektionen mit updatedAt ≥ 05:30 UTC (alle, nicht nur Elektronik), Themes (updatedAt, Dateien mit updatedAt ≥ 05:30), das Vorarbeit-Produkt (Tags, updatedAt),
Tag-Zähler der 13 ODER-Tags gegen die Plan-Zahlen. Schreibt e_belege/e8_unbeteiligt.json."""
import json, os, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/e0812"
GRENZE = "2026-12-08T05:30:00Z"      # eine Viertelstunde vor der ersten Schreibaktion des Ausführers (05:42)
erg = {"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "grenze_utc": GRENZE}

# (a) Kollektionen, die seit der Grenze verändert wurden (ALLE im Shop)
cs, cur = [], None
while True:
    d = gql('query($c:String){ collections(first:100, after:$c, query:"updated_at:>=%s"){ pageInfo{hasNextPage endCursor} nodes{ id handle title updatedAt sortOrder ruleSet{ appliedDisjunctively rules{ column relation condition } } } } }' % GRENZE, {"c": cur})["data"]["collections"]
    cs += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]: break
    cur = d["pageInfo"]["endCursor"]
erg["kollektionen_seit_grenze"] = [{"handle": c["handle"], "updatedAt": c["updatedAt"], "regeln": len((c.get("ruleSet") or {}).get("rules") or [])} for c in sorted(cs, key=lambda x: x["updatedAt"])]
erg["kollektionen_gesamt_im_shop"] = gql("{ collectionsCount(limit:null){ count } }")["data"]["collectionsCount"]["count"]

# (b) Themes
th = gql("{ themes(first:20){ nodes{ id name role updatedAt createdAt } } }")["data"]["themes"]["nodes"]
erg["themes"] = [{"name": t["name"], "role": t["role"], "updatedAt": t["updatedAt"], "id": t["id"].split("/")[-1]} for t in th]
live = next((t for t in th if t["role"] == "MAIN"), None)
erg["live_theme_updatedAt_nach_grenze"] = bool(live and live["updatedAt"] >= GRENZE)
geaendert = []
if live:
    cur = None
    while True:
        d = gql('query($i:ID!,$c:String){ theme: node(id:$i){ ... on OnlineStoreTheme { files(first:250, after:$c){ pageInfo{hasNextPage endCursor} nodes{ filename updatedAt } } } } }', {"i": live["id"], "c": cur})["data"]["theme"]["files"]
        geaendert += [n for n in d["nodes"] if n["updatedAt"] >= GRENZE]
        if not d["pageInfo"]["hasNextPage"]: break
        cur = d["pageInfo"]["endCursor"]
erg["live_theme_dateien_seit_grenze"] = sorted((n["filename"], n["updatedAt"]) for n in geaendert)

# (c) Vorarbeit-Produkt: einzige beabsichtigte Produktschreibung
p = gql('{ product(id:"gid://shopify/Product/15523186475393"){ id handle title status tags updatedAt } }')["data"]["product"]
erg["vorarbeit_produkt"] = {"handle": p["handle"], "status": p["status"], "updatedAt": p["updatedAt"], "tags": sorted(p["tags"])}

# (d) Tag-Zähler der 13 ODER-Tags jetzt (aktiv) — Vergleich mit den Plan-/Vorher-Zahlen
TAGS = ["elektronik", "sort-powerbanks", "sort-ladegeraete-netzteile", "sort-kabellos-laden", "sort-ladekabel-datenkabel", "sort-tastaturen", "sort-computer-maeuse",
        "sort-kopfhoerer-ohrhoerer", "sort-bluetooth-lautsprecher-boxen", "sort-beamer-heimprojektoren", "sort-fernbedienungen-universal", "sort-smart-home-geraete",
        "sort-konsolen-zubehoer-ladestationen", "sort-smartwatches", "sort-fitness-tracker-smartbands", "sort-uhrenarmbaender-smartwatch", "sort-smartwatch-zubehoer", "sort-smartebrillen", "such-smartband"]
erg["tag_zaehler_aktiv_jetzt"] = {}
for t in TAGS:
    erg["tag_zaehler_aktiv_jetzt"][t] = gql('query($q:String!){ productsCount(query:$q, limit:null){ count } }', {"q": 'tag:"%s" status:active' % t})["data"]["productsCount"]["count"]
os.makedirs(os.path.join(HIER, "e_belege"), exist_ok=True)
json.dump(erg, open(os.path.join(HIER, "e_belege", "e8_unbeteiligt.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(erg, ensure_ascii=False, indent=1))
