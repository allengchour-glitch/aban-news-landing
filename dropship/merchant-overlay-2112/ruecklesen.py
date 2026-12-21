#!/usr/bin/env python3
"""ruecklesen.py — liest Ledger-Zeilen (zuschneiden/tauschen) von heute ab Zeitpunkt X zurück: Medium READY, Variante am neuen Medium,
Produkt ACTIVE + Google-Kanal. Schreibt je Variante eine Zeile JSONL (Beleg nachher2.jsonl), nur mit --schreiben."""
import json, sys, os, time
REPO="/home/user/aban-news-landing"
sys.path.insert(0, REPO+"/automation")
from kaufwille_zeile import gql
G="gid://shopify/Publication/302872297857"
handles=set(sys.argv[1].split(",")) if len(sys.argv)>1 and sys.argv[1] else None
zeilen=[l.rstrip("\n").split("\t") for l in open(REPO+"/dropship/_google_variantenbild_overlay.tsv",encoding="utf-8") if l.strip()]
zeilen=[z for z in zeilen if z[0]=="2026-12-21" and z[3] in ("zuschneiden","tauschen") and z[7].startswith("sichtung") and (handles is None or z[1] in handles)]
out=[]; fehler=0
for z in zeilen:
    h,pid,art,alt,neu,vids=z[1],z[2],z[3],z[4],z[5],z[6].split(",")
    p=gql("query($id:ID!,$g:ID!){product(id:$id){handle status onG:publishedOnPublication(publicationId:$g)}}",{"id":"gid://shopify/Product/"+pid,"g":G})["product"]
    m=gql("query($id:ID!){node(id:$id){... on MediaImage{id status image{url width height}}}}",{"id":neu})["node"] or {}
    for v in vids:
        vn=gql("query($id:ID!){node(id:$id){... on ProductVariant{id title media(first:1){nodes{id}}}}}",{"id":"gid://shopify/ProductVariant/"+v})["node"]
        ist=((vn or {}).get("media") or {}).get("nodes") or [{}]
        ok = p["status"]=="ACTIVE" and p["onG"] and m.get("status")=="READY" and ist[0].get("id")==neu
        fehler += not ok
        out.append({"gelesen":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"handle":h,"pid":pid,"vid":v,"variante":(vn or {}).get("title"),
                    "art":art,"alt_media":alt,"neu_media":neu,"neu_status":m.get("status"),"neu_url":(m.get("image") or {}).get("url"),
                    "variante_am_neuen":ist[0].get("id")==neu,"produkt_status":p["status"],"google_kanal":p["onG"],"ok":ok})
        print(("OK    " if ok else "FEHLER"), h[:44], v, (vn or {}).get("title","")[:28], art, alt[-8:], "→", neu[-8:], m.get("status"), p["status"], "G" if p["onG"] else "-")
print(f"RUECKLESEN: {len(out)} Varianten · {fehler} Fehler")
if "--schreiben" in sys.argv:
    ziel=sys.argv[sys.argv.index("--schreiben")+1]
    with open(ziel,"a",encoding="utf-8") as f:
        for o in out: f.write(json.dumps(o,ensure_ascii=False)+"\n")
    print("geschrieben", ziel)
