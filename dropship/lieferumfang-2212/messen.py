#!/usr/bin/env python3
"""Bestandsmessung Lieferumfang (22.12.2026). Schreibt NICHTS in den Shop.
  python3 dropship/lieferumfang-2212/messen.py [--export PFAD] [--cj N]
Zusagen aller aktiven CJ-Produkte (automation/lib/lieferumfang_tor.mjs --stdin) gegen CJ-Texte: cj_texte.jsonl (Zwischenspeicher) + höchstens N (≤400) neue Abfragen,
Produkte mit Verkäufen/Besuchern und im Google-Kanal zuerst, Stopp unter 2'000 CJ-Restpunkten (Bestellungen gehen vor). Ergebnis: urteile.tsv (je Zusage) — «unklar» nie ändern,
«widerspruch» von Hand prüfen und in berichtigungen.json eintragen."""
import collections, json, os, re, subprocess, sys, tempfile, time, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from seo_autopilot import gql

CJ_DATEI = os.path.join(HIER, "cj_texte.jsonl")
TOR = os.path.join(REPO, "automation", "lib", "lieferumfang_tor.mjs")


def tor(saetze):
    r = subprocess.run(["/opt/node22/bin/node", TOR, "--stdin"], input="".join(json.dumps(s, ensure_ascii=False) + "\n" for s in saetze), capture_output=True, text=True, timeout=900, check=True)
    z = [json.loads(x) for x in r.stdout.splitlines() if x.strip()]
    if not z or z[-1].get("geprueft") != len(saetze):
        raise SystemExit("Tor-Leser: nicht alle Sätze gesehen")
    return z[:-1]


def export(pfad):
    q = '{products(query:"status:active"){edges{node{id handle title descriptionHtml variants{edges{node{id sku}}}}}}}'
    r = gql("mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}", {"q": q})["bulkOperationRunQuery"]
    if not r["bulkOperation"]:
        raise SystemExit("Bulk abgelehnt " + json.dumps(r["userErrors"]))
    while True:
        time.sleep(20)
        n = gql("query($i:ID!){node(id:$i){... on BulkOperation{status url}}}", {"i": r["bulkOperation"]["id"]})["node"]
        if n["status"] not in ("CREATED", "RUNNING"):
            break
    if n["status"] != "COMPLETED":
        raise SystemExit("Bulk " + n["status"])
    urllib.request.urlretrieve(n["url"], pfad)


def laden(pfad):
    P = {}
    for z in open(pfad, encoding="utf-8"):
        o = json.loads(z)
        if "__parentId" in o:
            P[o["__parentId"]].setdefault("skus", []).append(o.get("sku") or "")
        else:
            P[o["id"]] = o
    return {i: p for i, p in P.items() if any(s.startswith("CJ") for s in p.get("skus", []))}


def rangfolge(P, ids):
    q = "FROM sessions SHOW sessions GROUP BY landing_page_path WHERE human_or_bot_session = 'human' AND landing_page_type = 'Product' SINCE -90d UNTIL today ORDER BY sessions DESC LIMIT 1000"
    t = gql("query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}", {"q": q})["shopifyqlQuery"]
    S = collections.Counter()
    for r in (t.get("tableData") or {}).get("rows") or []:
        p = r.get("landing_page_path") or ""
        if "/products/" in p:
            S[p.split("/products/")[1].split("?")[0]] += int(r["sessions"])
    g = [x["id"] for x in gql("{publications(first:20){nodes{id name}}}")["publications"]["nodes"] if "Google" in x["name"]][0]
    G = set()
    for a in range(0, len(ids), 100):
        for n in gql("query($i:[ID!]!,$g:ID!){nodes(ids:$i){... on Product{id publishedOnPublication(publicationId:$g)}}}", {"i": ids[a:a + 100], "g": g})["nodes"]:
            if n and n["publishedOnPublication"]:
                G.add(n["id"])
    V = collections.Counter(l["product"]["id"] for o in gql("{orders(first:100,sortKey:CREATED_AT,reverse:true){nodes{lineItems(first:30){nodes{product{id}}}}}}")["orders"]["nodes"] for l in o["lineItems"]["nodes"] if l["product"])
    return sorted(ids, key=lambda i: (V[i], S[P[i]["handle"]], i in G), reverse=True)


def cj_holen(P, ids, have, n):
    import cj_verfuegbarkeit as c
    rufe = 0
    with open(CJ_DATEI, "a", encoding="utf-8") as f:
        for i in ids:
            if i in have:
                continue
            if rufe >= n or (c._punkte["rest"] is not None and c._punkte["rest"] < 2000):
                break
            s = P[i]["skus"][0]
            s = s[3:] if s.startswith("CJ-") else s
            d = c.cj("/api2.0/v1/product/query?" + ("pid=" if re.fullmatch(r"\d{15,}|[0-9A-Fa-f]{8}-[0-9A-Fa-f-]{27}", s) else "variantSku=") + s)
            rufe += 1
            dat = (d or {}).get("data") or {}
            if not dat:
                if str((d or {}).get("code")) == "16900500":
                    break
                continue
            r = {"id": i, "name": dat.get("productNameEn") or "", "text": dat.get("description") or ""}
            have[i] = r
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"CJ-Aufrufe {rufe}, Restpunkte {c._punkte['rest']}")


def main():
    a = sys.argv[1:]
    pfad = a[a.index("--export") + 1] if "--export" in a else os.path.join(tempfile.gettempdir(), f"lieferumfang_{os.getpid()}.jsonl")
    if "--export" not in a:
        export(pfad)
    P = laden(pfad)
    if len(P) < 20000:
        raise SystemExit(f"ABBRUCH: nur {len(P)} CJ-Produkte im Export")
    claims = {x["id"]: x["zusagen"] for x in tor([{"id": i, "titel": p["title"], "html": p["descriptionHtml"]} for i, p in P.items()])}
    have = {}
    if os.path.exists(CJ_DATEI):
        for z in open(CJ_DATEI, encoding="utf-8"):
            r = json.loads(z)
            have[r["id"]] = r
    n = min(400, int(a[a.index("--cj") + 1])) if "--cj" in a else 0
    if n:
        cj_holen(P, rangfolge(P, list(claims)), have, n)
    ges = [i for i in claims if i in have]
    urt = {x["id"]: x["zusagen"] for x in tor([{"id": i, "titel": P[i]["title"], "html": P[i]["descriptionHtml"], "name": have[i]["name"], "quelle": have[i]["text"]} for i in ges])}
    zahl, teil = collections.Counter(), collections.Counter()
    with open(os.path.join(HIER, "urteile.tsv"), "w", encoding="utf-8") as f:
        f.write("id\thandle\tteil\turteil\tsatz\n")
        for i, z in claims.items():
            for k in {x["teil"] for x in z}:
                teil[k] += 1
            for x in urt.get(i, z):
                u = x["urteil"] if i in urt else "ungeprueft"
                zahl[u] += 1
                f.write("\t".join([i.split("/")[-1], P[i]["handle"], x["teil"], u, " ".join(x["satz"].split())]) + "\n")
    print(f"aktive CJ-Produkte {len(P)} · mit Zusage {len(claims)} {dict(teil)} · mit CJ-Text {len(ges)} · Zusagen {dict(zahl)}")


if __name__ == "__main__":
    main()
