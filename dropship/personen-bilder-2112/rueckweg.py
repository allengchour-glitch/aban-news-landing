#!/usr/bin/env python3
"""Rückweg Personen-Bilder 21.12.2026: setzt die Originalfotos wieder ein (gleiche Medien-ID, Position, Alt-Text, Varianten).

  python3 dropship/personen-bilder-2112/rueckweg.py                 # Trockenlauf: zeigt, was zurückgesetzt würde
  python3 dropship/personen-bilder-2112/rueckweg.py --los           # alle 15 Bilder zurück + Metafeld luxe.ki_medien leeren
  python3 dropship/personen-bilder-2112/rueckweg.py --los --nur 78624255213959   # nur ein Medium

Quelle = die unverknüpften Sicherungsdateien in Shopify (Inhalte > Dateien, «sicherung-personen-2112-…»); ihre
Original-Bytes werden geladen, gegen die Prüfsumme in sicherung.json geprüft, hochgeladen und per fileUpdate eingesetzt.
Derselbe Schreibweg (Upload + fileUpdate) wurde am 21.12. an Steppjacke Pos. 1 hin und zurück getestet.
Zugang: Admin-Token in /tmp/cj_shop_token.txt (wie die übrigen Werkzeuge). Der Theme-Hinweis verschwindet von selbst,
sobald die Medien-ID nicht mehr im Metafeld steht.
"""
import json, ssl, urllib.request, time, os, sys, hashlib, tempfile
import requests
HIER = os.path.dirname(os.path.abspath(__file__))
TOK = open("/tmp/cj_shop_token.txt").read().strip()
CA = "/root/.ccr/ca-bundle.crt"
CTX = ssl.create_default_context(cafile=CA)
API = "https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json"
def gql(q, v=None):
    req = urllib.request.Request(API, data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    d = json.loads(urllib.request.urlopen(req, context=CTX, timeout=90).read())
    if d.get("errors"): sys.exit(json.dumps(d["errors"])[:500])
    return d["data"]
NODE = "query($id:ID!){node(id:$id){... on MediaImage{id fileStatus image{url} originalSource{url}}}}"
def main():
    los = "--los" in sys.argv
    nur = sys.argv[sys.argv.index("--nur") + 1] if "--nur" in sys.argv else None
    liste = [x for x in json.load(open(os.path.join(HIER, "sicherung.json"))) if not nur or x["media_id"].endswith(nur)]
    fertig = []
    for x in liste:
        s = gql(NODE, {"id": x["sicherung_file_id"]})["node"]
        b = urllib.request.urlopen(s["originalSource"]["url"], context=CTX, timeout=90).read()
        ok = hashlib.sha256(b).hexdigest() == x["original_sha256"]
        print(("ZURÜCK " if los else "würde zurücksetzen ") + f"{x['produkt'][-6:]} Pos. {x['pos']} {x['media_id']} · Sicherung geprüft: {ok}")
        if not ok: sys.exit("Prüfsumme der Sicherung stimmt nicht – Abbruch")
        if not los: continue
        vor = gql(NODE, {"id": x["media_id"]})["node"]["image"]["url"]
        name = x["sicherung_name"].replace("sicherung-", "original-")
        t = gql("mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}",
                {"i": [{"filename": name, "mimeType": "image/jpeg", "resource": "IMAGE", "httpMethod": "POST", "fileSize": str(len(b))}]})["stagedUploadsCreate"]["stagedTargets"][0]
        r = requests.post(t["url"], data={p["name"]: p["value"] for p in t["parameters"]}, files={"file": (name, b, "image/jpeg")}, verify=CA, timeout=120)
        if r.status_code not in (200, 201, 204): sys.exit(f"Upload {r.status_code}")
        d = gql("mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id} userErrors{message code}}}", {"f": [{"id": x["media_id"], "originalSource": t["resourceUrl"]}]})["fileUpdate"]
        if d["userErrors"]: sys.exit(str(d["userErrors"]))
        for _ in range(40):
            n = gql(NODE, {"id": x["media_id"]})["node"]
            if n["fileStatus"] == "READY" and n.get("image") and n.get("originalSource") and n["image"]["url"] != vor: break
            time.sleep(3)
        zurueck = hashlib.sha256(urllib.request.urlopen(n["originalSource"]["url"], context=CTX, timeout=90).read()).hexdigest() == x["original_sha256"]
        print(f"   {n['fileStatus']} · Original zurückgelesen: {zurueck} · {n['image']['url']}")
        if zurueck: fertig.append(x)
    if los:
        for pid in sorted({x["produkt_id"] for x in fertig}):
            m = gql('query($id:ID!){product(id:$id){metafield(namespace:"luxe",key:"ki_medien"){value}}}', {"id": pid})["product"]["metafield"]
            rest = [i for i in json.loads(m["value"]) if i not in {x["media_id"].split("/")[-1] for x in fertig}] if m else []
            if rest:
                d = gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}", {"m": [{"ownerId": pid, "namespace": "luxe", "key": "ki_medien", "type": "list.single_line_text_field", "value": json.dumps(rest)}]})
            elif m:
                d = gql("mutation($m:[MetafieldIdentifierInput!]!){metafieldsDelete(metafields:$m){userErrors{message}}}", {"m": [{"ownerId": pid, "namespace": "luxe", "key": "ki_medien"}]})
            print("Metafeld", pid, "Rest:", rest)
if __name__ == "__main__":
    main()
