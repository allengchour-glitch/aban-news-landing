#!/usr/bin/env python3
"""kostuem_motive.py — Motiv-Tags für Kostüme ab Schweizer Lager und die dazugehörigen Kategorie-Seiten (28.12.2026).

BEFUND (GEMESSEN 28.12.): «Fasnachtskostüme» wird in der Schweiz im Januar 27'100-mal und im Februar 18'100-mal gesucht, dazu einzelne Motive (Pirat 2'900, Wikinger 2'400,
Astronaut 1'900, Cowboy 1'600, Waggis 12'100 im Februar). Der Shop hatte rund 870 lieferbare Kostümartikel, aber keine Seite je Motiv: Wer «Piratenkostüm» suchte, fand höchstens
die Sammelseite auf Platz 25 bis 48.

REGEL in data/kostuem_motive.json: Titel-Muster (deutsche Wortgrenzen) oder Thema im Datenblatt des Lieferanten (Spalten Thema1DE/Thema2DE, wenn /tmp/fortura_feed.csv da ist).
Nur Ware mit Tag «ch-lager» und einem Kostüm-Tag bekommt ein Motiv, denn die Seiten sagen «ab Schweizer Lager».
    python3 automation/kostuem_motive.py --selbsttest
    python3 automation/kostuem_motive.py                 # Trockenlauf: Zahl und Beispiele je Motiv
    SCHARF=1 python3 automation/kostuem_motive.py        # Aufseher täglich: fehlende Tags setzen (neue Ware)
    SCHARF=1 python3 automation/kostuem_motive.py --seiten   # Kategorien anlegen/angleichen, mit der Fasnachts-Seite verknüpfen, veröffentlichen
    SCHARF=1 python3 automation/kostuem_motive.py --ordnen   # ganze Kostüme zuerst, dann Kleiderteile, Hüte/Perücken, Zubehör (Aufseher: läuft nach dem Taggen mit)
    SCHARF=1 python3 automation/kostuem_motive.py --zurueck  # Tags dieses Werkzeugs wieder weg (Ledger), Seiten bleiben
Ledger dropship/_kostuem_motive.tsv. Letzte Zeile = «KOSTUEM-MOTIVE: …».
"""
import collections
import csv
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
DATEN = json.load(open(os.path.join(HIER, "data", "kostuem_motive.json"), encoding="utf-8"))
LEDGER = os.path.join(os.path.dirname(HIER), "dropship", "_kostuem_motive.tsv")
FEED = os.environ.get("FORTURA_CSV", "/tmp/fortura_feed.csv")
SCHARF = os.environ.get("SCHARF") == "1"
for _m in DATEN["motive"]:
    _m["_re"] = re.compile(_m["regex"], re.I)
    _m["_nicht"] = re.compile(_m["nicht"], re.I) if _m["nicht"] else None
MINDEST = 6          # eine Seite mit weniger Artikeln wird nicht angelegt


def motive(titel, themen=()):
    """Titel + Themen aus dem Datenblatt → Liste der Motiv-Schlüssel (Reihenfolge der Datei)."""
    out = []
    for m in DATEN["motive"]:
        if m["_nicht"] and m["_nicht"].search(titel or ""):
            continue
        if m["_re"].search(titel or "") or set(themen) & set(m["thema"]):
            out.append(m["key"])
    return out


def feed_themen():
    """SKU → Themen. Fehlt das Datenblatt, entscheidet nur der Titel."""
    if not os.path.exists(FEED):
        return {}
    csv.field_size_limit(10 ** 9)
    with open(FEED, encoding="latin-1", newline="") as f:
        return {"fortura-" + r["ArtNr"]: [t for t in (r.get("Thema1DE"), r.get("Thema2DE")) if t] for r in csv.DictReader(f, delimiter="|") if r.get("ArtNr")}


def kostueme():
    from kaufwille_zeile import gql
    kern = " OR ".join("tag:'%s'" % t for t in DATEN["kern_tags"])
    c, out = None, []
    while True:
        d = gql("query($q:String!,$c:String){products(first:100,query:$q,after:$c){pageInfo{hasNextPage endCursor} nodes{id title tags variants(first:12){nodes{sku}}}}}",
                {"q": f"status:active AND tag:ch-lager AND ({kern})", "c": c})["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        c = d["pageInfo"]["endCursor"]


def plan(P, T):
    """[(Produkt, fehlende Motiv-Tags)] und Zählung je Motiv (Soll-Stand)."""
    offen, zahl = [], collections.defaultdict(list)
    for p in P:
        if "ch-lager" not in p["tags"]:
            continue
        th = {t for v in p["variants"]["nodes"] for t in T.get(v["sku"] or "", [])}
        soll = ["motiv-" + k for k in motive(p["title"], th)]
        for t in soll:
            zahl[t].append(p["title"])
        neu = [t for t in soll if t not in p["tags"]]
        if neu:
            offen.append((p, neu))
    return offen, zahl


def taggen():
    from kaufwille_zeile import gql
    P, T = kostueme(), feed_themen()
    offen, zahl = plan(P, T)
    for m in DATEN["motive"]:
        z = zahl[m["tag"]]
        print(f"  {len(z):4} {m['key']:12} {' · '.join(z[:5])[:170]}")
    n = f = 0
    if SCHARF:
        with open(LEDGER, "a", encoding="utf-8") as L:
            for p, neu in offen:
                e = gql("mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}", {"i": p["id"], "t": neu})["tagsAdd"]["userErrors"]
                if e:
                    f += 1
                    continue
                n += 1
                L.write(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\t{p['id'].split('/')[-1]}\t{','.join(neu)}\n")
                L.flush()
    print(f"KOSTUEM-MOTIVE: {len(P)} Kostümartikel · {len(offen)} ohne vollständige Motiv-Tags · {n} ergänzt{' · ⚠️ ' + str(f) + ' Fehler' if f else ''}{'' if SCHARF else ' (Trockenlauf)'}")


def zurueck():
    from kaufwille_zeile import gql
    n = 0
    for z in open(LEDGER, encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) == 3 and SCHARF:
            gql("mutation($i:ID!,$t:[String!]!){tagsRemove(id:$i,tags:$t){userErrors{message}}}", {"i": "gid://shopify/Product/" + t[1], "t": t[2].split(",")})
        n += 1
    print(f"KOSTUEM-MOTIVE: {n} Zeilen {'zurückgenommen' if SCHARF else 'würden zurückgenommen (Trockenlauf)'}")


def links(aktuell):
    """Querverweise am Ende jeder Motivseite (nur auf Seiten, die es gibt)."""
    t = [f'<a href="/collections/{DATEN["eltern"]}">Alle Kostüme</a>']
    t += [f'<a href="/collections/{m["handle"]}">{m["titel"].replace("&", "&amp;")}</a>' for m in DATEN["motive"] if m["handle"] != aktuell and m.get("_da", True)]
    return "<p><strong>Weitere Motive:</strong> " + " · ".join(t) + "</p>"


def seiten():
    from kaufwille_zeile import gql
    Q = "query($h:String!){c:collectionByHandle(handle:$h){id handle title descriptionHtml seo{title description} productsCount{count} image{url} ruleSet{rules{column relation condition}} metafields(first:20,namespace:\"lux\"){nodes{key value}} resourcePublicationsV2(first:20){nodes{publication{id name}}}}}"
    eltern = gql(Q, {"h": DATEN["eltern"]})["c"]
    pubs = [x["publication"]["id"] for x in eltern["resourcePublicationsV2"]["nodes"] if x["publication"]["name"] != "Google & YouTube"]
    P, T = kostueme(), feed_themen()
    zahl = collections.Counter(t for p in P for t in p["tags"] if t.startswith("motiv-"))
    for m in DATEN["motive"]:
        m["_da"] = zahl[m["tag"]] >= MINDEST
        print(f"  {zahl[m['tag']]:4} {m['handle']:32} {'' if m['_da'] else '→ zu wenige, keine Seite'}")
    if not SCHARF:
        print("KOSTUEM-MOTIVE: Trockenlauf, keine Seite geschrieben")
        return
    ids, n = [], 0
    for m in DATEN["motive"]:
        if not m["_da"]:
            continue
        alt = gql(Q, {"h": m["handle"]})["c"]
        ein = {"title": m["titel"], "descriptionHtml": m["text"] + links(m["handle"]), "seo": {"title": m["seo_titel"], "description": m["seo_text"]},
               "metafields": [{"namespace": "lux", "key": "eltern", "type": "collection_reference", "value": eltern["id"]}]}
        if alt:
            ein["id"] = alt["id"]
            r = gql("mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id} userErrors{field message}}}", {"i": ein})["collectionUpdate"]
        else:
            ein |= {"handle": m["handle"], "sortOrder": "BEST_SELLING", "ruleSet": {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": m["tag"]}]}}
            r = gql("mutation($i:CollectionInput!){collectionCreate(input:$i){collection{id} userErrors{field message}}}", {"i": ein})["collectionCreate"]
        if r["userErrors"]:
            print("  ⚠️", m["handle"], r["userErrors"])
            continue
        cid = r["collection"]["id"]
        ids.append(cid)
        e = gql("mutation($i:ID!,$p:[PublicationInput!]!){publishablePublish(id:$i,input:$p){userErrors{message}}}", {"i": cid, "p": [{"publicationId": x} for x in pubs]})["publishablePublish"]["userErrors"]
        n += 1
        print("  ✓", "neu" if not alt else "angeglichen", m["handle"], e or "")
    # Knöpfe auf der Fasnachts-Seite: erst die Motive, dann die bisherigen Unterkategorien
    alt_uf = next((json.loads(x["value"]) for x in eltern["metafields"]["nodes"] if x["key"] == "unterfilter"), [])
    rest = [gql("query($h:String!){c:collectionByHandle(handle:$h){id}}", {"h": h})["c"] for h in ("ft-kinderkostuem", "ft-damenkostuem", "ft-herrenkostuem", "ft-peruecke", "ft-kostuem-hut", "ft-maske", "ft-kostuem-accessoire")]
    soll = list(dict.fromkeys(ids + [x["id"] for x in rest if x] + alt_uf))
    e = gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}",
            {"m": [{"ownerId": eltern["id"], "namespace": "lux", "key": "unterfilter", "type": "list.collection_reference", "value": json.dumps(soll)}]})["metafieldsSet"]["userErrors"]
    print(f"KOSTUEM-MOTIVE: {n} Seiten geschrieben, {len(soll)} Knöpfe auf /collections/{DATEN['eltern']} {e or ''}")


GANZ = re.compile(r"kostüm(?!-?zubehör)|\boverall|onesie|kigurumi|-overall|anzug\b|\btrainer\b|\bkleid\b|dirndl", re.I)
TEIL = re.compile(r"mantel|jacke|hemd|hose|leggings|shorts|weste|gilet|\brock\b|jupe|tunika|umhang|\bcape\b|poncho|bluse|shirt|body|tutu|petticoat|korsett|frack|bolero|pullover|pulli", re.I)
KOPF = re.compile(r"hut\b|mütze|helm|perücke|krone|diadem|tiara|haarreif|maske|\bcap\b|zylinder|kopfschmuck", re.I)


def stufe(titel):
    """0 = ganzes Kostüm, 1 = Kleiderteil, 2 = Kopf (Hut, Perücke, Krone), 3 = Zubehör. Zubehör mit dem Wort «Kostüm» («Kostüm-Zubehör», «Hut zum Kostüm») zählt nicht als ganz."""
    t = titel or ""
    if KOPF.search(t) and not re.match(r"\W*(?:kinder|baby)?kostüm|^plüsch|.*kostüm\b.* mit ", t, re.I):
        return 2
    if GANZ.search(t):
        return 0
    return 1 if TEIL.search(t) else 3


HINTEN = re.compile(r"horror|evil|killer|zombie|halloween|blut|grinch|marsupilami|bankräuber|ohne hut|ohne kopf", re.I)     # gruselig oder Sonderfall: nie als Erstes


def reihenfolge(P):
    """Sortiert: Stufe, dann lieferbar vor knapp, dann abwechselnd Erwachsene und Kinder, damit beide oben vertreten sind."""
    out = []
    for s in range(4):
        G = sorted((p for p in P if stufe(p["title"]) == s), key=lambda p: (p["totalInventory"] < 3, bool(HINTEN.search(p["title"])), -min(p["totalInventory"], 60), p["title"]))
        K = [p for p in G if re.search(r"kinder|baby|kleinkind|mädchen|junge\b|jahre\b", p["title"], re.I)]
        E = [p for p in G if p not in K]
        while E or K:
            out += E[:2] + K[:1]
            E, K = E[2:], K[1:]
    return out


def ordnen():
    from kaufwille_zeile import gql
    n = 0
    for m in DATEN["motive"]:
        c = gql("query($h:String!){c:collectionByHandle(handle:$h){id sortOrder products(first:250){nodes{id title totalInventory status}}}}", {"h": m["handle"]})["c"]
        if not c:
            continue
        ist = c["products"]["nodes"]
        soll = reihenfolge([p for p in ist if p["status"] == "ACTIVE"]) + [p for p in ist if p["status"] != "ACTIVE"]
        if c["sortOrder"] == "MANUAL" and [p["id"] for p in ist] == [p["id"] for p in soll]:
            continue
        n += 1
        if not SCHARF:
            print(f"  {m['handle']:32} oben: {' · '.join(p['title'][:28] for p in soll[:5])}")
            continue
        if c["sortOrder"] != "MANUAL":
            gql("mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}", {"i": {"id": c["id"], "sortOrder": "MANUAL"}})
        e = gql("mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){userErrors{message}}}",
                {"i": c["id"], "m": [{"id": p["id"], "newPosition": str(k)} for k, p in enumerate(soll)]})["collectionReorderProducts"]["userErrors"]
        print("  ✓" if not e else "  ⚠️", m["handle"], e or "")
    print(f"KOSTUEM-MOTIVE: {n} von {len(DATEN['motive'])} Seiten {'neu geordnet' if SCHARF else 'zu ordnen (Trockenlauf)'}")


def selbsttest():
    F = [("Kinderkostüm Pirat · Hemd, Hose, Gurt & Stirnband (Widmann)", ["pirat"]), ("Mantel Piratenlady", ["pirat"]), ("Hexenkostüm für Mädchen", ["hexe"]), ("Kostüm Cowgirl", ["cowboy"]), ("Klassisches Krankenschwesternkostüm", ["beruf"]),
         ("Harlekin-Perücke mit Zöpfen", ["clown"]), ("Kostüm Löwe", ["tier"]), ("Löwen-Overall aus Plüsch", ["tier"]), ("Tigerkostüm Kinder", ["tier"]), ("Kostüm Hai · Damen-Kleid mit Kapuze", ["tier"]),
         ("Party-Jacke Regenbogen-Leopard für Damen", []), ("Kostüm Schaffner", []), ("Kostüm Schaf", ["tier"]), ("Kostüm Astronaut Overall · Kindergrösse", ["weltall"]), ("Kostüm Römischer Soldat", ["antike"]),
         ("Kostüm Polizist · Kindergrösse", ["beruf"]), ("Kostüm Charleston Kleid silber", ["20er"]), ("Waggishose kurz, gelb", ["waggis"]), ("Kostüm 80er Jahre Aerobic", ["80er"]), ("Kostüm Ritter", ["mittelalter"]),
         ("Kostüm Wikinger mit Cape", ["mittelalter"]), ("Kostüm Hippie Gilet", ["hippie"]), ("Mausefalle", []), ("Kostüm Meerjungfrau · mehrfarbig", ["maerchen"]), ("Bärtiger Mann", []), ("Kunstpelzmantel Fuchsia", []), ("Kostüm Fuchs", ["tier"]), ("Kostüm-Doppelholster schwarz", []), ("Steampunk Zylinder mit Brille", []), ("Tutu rosa", []),
         ("Neon Tutu", ["80er"]), ("Kostüm Piratenkapitän", ["pirat"])]
    f = [(t, motive(t), s) for t, s in F if motive(t) != s]
    if motive("Steampunk Maske", ["Wilder Westen"]):
        f.append("Ausschluss gilt auch gegen das Datenblatt")
    if motive("Kostüm Jack", ["Piraten"]) != ["pirat"]:
        f.append("Thema aus dem Datenblatt zählt nicht")
    P = [{"id": "1", "title": "Kostüm Pirat", "tags": ["ch-lager"], "variants": {"nodes": []}}, {"id": "2", "title": "Kostüm Pirat", "tags": [], "variants": {"nodes": []}},
         {"id": "3", "title": "Kostüm Pirat", "tags": ["ch-lager", "motiv-pirat"], "variants": {"nodes": []}}]
    S = [("Kostüm Löwe", 0), ("Kinderkostüm Pirat · Hemd, Hose, Gurt & Stirnband (Widmann)", 0), ("Mantel Piratenlady", 1), ("Piratenhut mit Feder", 2), ("Perücke Meerjungfrau", 2), ("Roter Papagei", 3),
         ("Cowboyhut weiss mit Kinnband für Fasnacht", 2), ("Bauarbeiterhelm Gelb als Kostüm-Zubehör für Fasnacht", 2), ("Trainingsanzug 80er", 0), ("Hexenkostüm für Mädchen, violett mit Hut", 0), ("Kostüm Königin mit Krone", 0),
         ("Plüsch-Overall Löwe", 0), ("Neon Tutu", 1), ("Umhang Einhorn rosa Tüll", 1), ("Kostüm Charleston Kleid silber", 0)]
    f += [(a, stufe(a), b) for a, b in S if stufe(a) != b]
    r = [p["title"] for p in reihenfolge([{"title": "Piratenhut", "totalInventory": 90}, {"title": "Kostüm Pirat", "totalInventory": 1}, {"title": "Kostüm Korsar", "totalInventory": 9}, {"title": "Kinderkostüm Pirat", "totalInventory": 9}])]
    if r != ["Kostüm Korsar", "Kostüm Pirat", "Kinderkostüm Pirat", "Piratenhut"]:
        f.append(("Reihenfolge", r))
    if [p["id"] for p, _ in plan(P, {})[0]] != ["1"]:
        f.append("Plan: nur CH-Lager-Ware ohne Tag")
    for m in DATEN["motive"]:
        if len(m["seo_titel"]) > 60 or len(m["seo_text"]) > 155 or "ß" in m["text"]:
            f.append(("Länge/ß", m["key"]))
    print("KOSTUEM-MOTIVE Selbsttest: " + (f"{len(f)} FEHLER {f}" if f else f"{len(F) + 19 + len(DATEN['motive'])}/{len(F) + 19 + len(DATEN['motive'])} grün"))
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zurueck" in sys.argv:
        zurueck()
    elif "--seiten" in sys.argv:
        seiten()
    elif "--ordnen" in sys.argv:
        ordnen()
    else:
        if SCHARF:
            ordnen()
        taggen()
