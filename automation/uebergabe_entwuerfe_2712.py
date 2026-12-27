#!/usr/bin/env python3
"""Übergabe der anderen KI, Prüfung 27.12.2026: Bündel und Altprodukte OHNE Lieferant.

TEIL=sperren   (Standard) neun Entwürfe, die am 24.12. 23:01 UTC vom «Shopify Muse Connector» veröffentlicht und am 25.12. 00:41 UTC
               zurückgesetzt wurden, bekommen den Tag «gesperrt-ohne-quelle». Status bleibt ENTWURF. Der Tag ist bewusst NICHT
               «keine-lieferanten-ref»: ohne_lieferantenref_guard.py REVIVE=1 würde LXSCH-GIFT-… damit wieder aktivieren.
TEIL=techhero  «Tech Hero Geschenkbox» (gleiche Klasse, heute AKTIV in 8 Kanälen, CHF 199.90, kein Lieferant) auf ENTWURF + Tag.
Probelauf ist Standard. SCHARF=1 schreibt, liest zurück und sichert vorher. --zurueck stellt Status und Tags wieder her.
"""
import datetime as dt, json, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SCHARF, TEIL, TAG = os.environ.get("SCHARF") == "1", os.environ.get("TEIL", "sperren"), "gesperrt-ohne-quelle"
SICHER = os.path.join(REPO, "dropship", "text-rueckbau-2712", "entwuerfe_sicherung.jsonl")
IDS = {"sperren": [15396404691329, 15406764917121, 15406765310337, 15406766227841, 15406766326145, 15406766653825, 15406766981505,
                   15406767276417, 15408458203521], "techhero": [15406765801857]}
Q = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status tags}}}"
M = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id status tags} userErrors{message}}}"


def main():
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        for z in (json.loads(l) for l in reversed(open(SICHER, encoding="utf-8").readlines())):
            print(("zurück " if SCHARF else "PROBE zurück ") + z["title"][:60], z["status"])
            if SCHARF: print("  ", gql(M, {"p": {"id": z["id"], "status": z["status"], "tags": z["tags"]}})["productUpdate"]["userErrors"] or "ok")
        return
    for d in gql(Q, {"i": [f"gid://shopify/Product/{x}" for x in IDS[TEIL]]})["nodes"]:
        if not d: continue
        if TEIL == "sperren" and d["status"] != "DRAFT": print("ACHTUNG, nicht mehr Entwurf:", d["title"], d["status"])
        neu = {"id": d["id"], "tags": sorted(set(d["tags"]) | {TAG}), "status": "DRAFT"}
        if d["status"] == "DRAFT" and TAG in d["tags"]: print("schon erledigt:", d["title"][:60]); continue
        print(("SCHREIBE " if SCHARF else "PROBE ") + d["title"][:60], d["status"], "→ DRAFT +", TAG)
        if SCHARF:
            with open(SICHER, "a", encoding="utf-8") as f:
                f.write(json.dumps(dict(d, zeit=dt.datetime.now(dt.timezone.utc).isoformat()[:19]), ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
            r = gql(M, {"p": neu})["productUpdate"]; p = r["product"] or {}
            print("  ", "ok" if p.get("status") == "DRAFT" and TAG in p.get("tags", []) else ("FEHLER", r["userErrors"]))


main()
