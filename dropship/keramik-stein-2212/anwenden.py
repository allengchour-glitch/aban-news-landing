#!/usr/bin/env python3
"""Keramik-Ware mit «Material: Stein» berichtigen (22.12.2026). Liste: geplant.tsv. Nur die Materialzeile des Faktenblocks (und je ein gelisteter Satz).
  python3 anwenden.py [--von N --bis M]     Trockenlauf
  SCHARF=1 python3 anwenden.py ...          schreibt, sichert vorher (sicherung.jsonl) und liest zurück
  SCHARF=1 python3 anwenden.py --zurueck    nur wo der Text seither unverändert ist"""
import json, os, sys, csv, datetime as dt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "automation"))
from seo_autopilot import gql
SCHARF = os.environ.get("SCHARF") == "1"
SICH = os.path.join(H, "sicherung.jsonl")
Q = "query($i:ID!){node(id:$i){... on Product{id handle title status descriptionHtml seo{description}}}}"
M = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}"
G = lambda i: "gid://shopify/Product/" + i
lesen = lambda i: gql(Q, {"i": G(i)})["node"]


def schreiben(i, html):
    e = gql(M, {"p": {"id": G(i), "descriptionHtml": html}})["productUpdate"]["userErrors"]
    if e: raise RuntimeError(e)


def neu_html(h, r):
    a = "<strong>Material:</strong> %s</li>" % r["alt"]
    b = "<strong>Material:</strong> %s</li>" % r["neu"]
    if r["alt"]:                                          # leer = keine Materialzeile im Block, nur die gelistete Stelle (Tabelle)
        if h.count(a) != 1: return None
        h = h.replace(a, b)
    if r["satz_alt"]:
        if h.count(r["satz_alt"]) != 1: return None
        h = h.replace(r["satz_alt"], r["satz_neu"])
    return h


def arg(n, d):
    return int(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d


def main():
    if "--zurueck" in sys.argv:
        S = [json.loads(l) for l in open(SICH, encoding="utf-8")]
        for s in S[arg("--von", 0):arg("--bis", len(S))]:
            i = s["id"]; n = lesen(i)
            if n["descriptionHtml"] != s["neu"]:
                print("übersprungen (seither geändert):", i); continue
            if SCHARF:
                schreiben(i, s["alt"]); print(i, "zurück" if lesen(i)["descriptionHtml"] == s["alt"] else "PRÜFEN")
            else: print(i, "würde zurück")
        return
    R = list(csv.DictReader(open(os.path.join(H, "geplant.tsv"), encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    z = dict(ok=0, schon=0, nein=0)
    for r in R[arg("--von", 0):arg("--bis", len(R))]:
        n = lesen(r["id"]); h = n["descriptionHtml"]
        if (r["neu"] and "<strong>Material:</strong> %s</li>" % r["neu"] in h) or (not r["alt"] and r["satz_neu"] in h and r["satz_alt"] not in h): z["schon"] += 1; continue
        neu = neu_html(h, r) if n["status"] == "ACTIVE" else None
        if neu is None: z["nein"] += 1; print("übersprungen", r["id"], n["status"], r["titel"]); continue
        if "Stein" in (n["seo"]["description"] or ""): print("SEO nennt Stein", r["id"], n["seo"]["description"])
        if SCHARF:
            with open(SICH, "a", encoding="utf-8") as f:
                f.write(json.dumps({"id": r["id"], "handle": n["handle"], "zeit": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "alt": h, "neu": neu}, ensure_ascii=False) + "\n")
            schreiben(r["id"], neu)
            k = lesen(r["id"])
            if k["descriptionHtml"] != neu or (k["handle"], k["title"], k["status"]) != (n["handle"], n["title"], n["status"]):
                z["nein"] += 1; print("PRÜFEN", r["id"]); continue
        z["ok"] += 1
    print(("geschrieben+zurückgelesen" if SCHARF else "würde"), z)


main()
