#!/usr/bin/env python3
"""handentscheide.py — Einzelfälle nach dem Blick aufs Bild sicher vollstrecken: Artikel auf Entwurf oder einzelne Ausführungen weg (28.12.2026).

Eine Zeile JSON je Fall in dropship/handentscheide/faelle.jsonl:
  {"id", "grund", "entwurf": ["marken-faelschung-nicht-live"]}             ganzer Artikel vom Netz (Tag endet auf -nicht-live, damit ihn nichts wiederbelebt)
  {"id", "grund", "weg": ["Wert der Ausführung" | "Wert / Wert", ..]}      nur diese Ausführungen entfernen (eine Kombination mit « / »), samt ihren Bildern, die keine andere Ausführung braucht
Schranken: nie bei offener Bestellung auf der Ausführung, nie alle Ausführungen, alle Seiten der Ausführungsliste gelesen, Sicherung vor dem Löschen, Rücklesen danach. Zweiter Lauf = «schon so».
    python3 automation/handentscheide.py --selbsttest
    python3 automation/handentscheide.py [ID ..]             # Probelauf
    SCHARF=1 python3 automation/handentscheide.py [ID ..]    # vollstrecken
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
D = os.path.join(os.path.dirname(HIER), "dropship", "handentscheide")
G = "gid://shopify/Product/"
FRAGE = "query($i:ID!,$c:String){product(id:$i){id title status tags variants(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id title sku price selectedOptions{name value} media(first:3){nodes{id}}}}}}"


def lesen(gql, gid):
    """Artikel mit ALLEN Ausführungen (Shopify gibt höchstens 100 je Seite)."""
    p, c, V = None, None, []
    while True:
        q = gql(FRAGE, {"i": gid, "c": c})["product"]
        if not q:
            return None
        p = p or q; V += q["variants"]["nodes"]; s = q["variants"].get("pageInfo") or {}
        if not s.get("hasNextPage"):
            return {**p, "variants": {"nodes": V}}
        c = s["endCursor"]


def plan(p, z, offen=()):
    """→ (was, Einzelheiten): 'entwurf' | 'weg' | 'schon' | 'halt'."""
    if not p:
        return "halt", "Artikel fehlt"
    if z.get("entwurf"):
        if not all(t.endswith("-nicht-live") for t in z["entwurf"]):
            return "halt", "Tag muss auf -nicht-live enden"
        return ("entwurf", z["entwurf"]) if p["status"] == "ACTIVE" else ("schon", p["status"])
    V = p["variants"]["nodes"]; werte = set(z.get("weg") or [])
    x = [v for v in V if any(o["value"] in werte for o in v["selectedOptions"]) or " / ".join(o["value"] for o in v["selectedOptions"]) in werte]
    if not x:
        return "schon", "keine der Ausführungen mehr da"
    if len(x) == len(V):
        return "halt", "alle Ausführungen betroffen → Entwurf statt Entfernen"
    ids, skus = {v["id"] for v in x}, {(v["sku"] or "").upper() for v in x} - {""}
    if any(o.get("vid") in ids or (o.get("sku") or "").upper() in skus for o in offen):
        return "halt", "offene Bestellung auf einer der Ausführungen"
    bild = {m["id"] for v in x for m in v["media"]["nodes"]} - {m["id"] for v in V if v not in x for m in v["media"]["nodes"]}
    return "weg", {"varianten": x, "bilder": sorted(bild), "rest": len(V) - len(x)}


def lauf(faelle, gql, offene, entwurf, scharf, sicher, melde=print):
    n = {}
    offen = offene() if any(z.get("weg") for z in faelle) else []
    for z in faelle:
        i = str(z["id"]).split("/")[-1]; p = lesen(gql, G + i); was, e = plan(p, z, offen)
        n[was] = n.get(was, 0) + 1
        if was != "schon":
            melde(f"  {was:8} {i} {(p or {}).get('title', '')[:50]} | {z['grund'][:90]} | " + (f"{len(e['varianten'])} Ausführungen weg, {len(e['bilder'])} Bilder, {e['rest']} bleiben" if was == "weg" else str(e)))
        if not scharf or was in ("schon", "halt"):
            continue
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        sicher({"t": ts, "id": p["id"], "titel": p["title"], "grund": z["grund"], "was": was, "tags": p["tags"], "varianten": e["varianten"] if was == "weg" else None})
        if was == "entwurf":
            ok, w = entwurf(gql, p["id"], e)
        else:
            r = gql("mutation($p:ID!,$v:[ID!]!){productVariantsBulkDelete(productId:$p,variantsIds:$v){userErrors{message}}}", {"p": p["id"], "v": [v["id"] for v in e["varianten"]]})["productVariantsBulkDelete"]["userErrors"]
            if e["bilder"] and not r:
                gql("mutation($p:ID!,$m:[ID!]!){productDeleteMedia(productId:$p,mediaIds:$m){deletedMediaIds mediaUserErrors{message}}}", {"p": p["id"], "m": e["bilder"]})
            q = lesen(gql, G + i); ok, w = not r and len(q["variants"]["nodes"]) == e["rest"], r or f"{len(q['variants']['nodes'])} übrig"
        if not ok:
            n["Fehler"] = n.get("Fehler", 0) + 1; melde(f"    ⚠️ {w}")
    return n


def selbsttest():
    F = []; ok = lambda name, x: None if x else F.append(name)
    v = lambda i, w, m=(), sku="": {"id": i, "title": w, "sku": sku, "price": "1", "selectedOptions": [{"name": "Farbe", "value": w}], "media": {"nodes": [{"id": x} for x in m]}}
    P = lambda *V, st="ACTIVE": {"id": G + "1", "title": "T", "status": st, "tags": [], "variants": {"nodes": list(V)}}
    A, B, C = v("a", "Rot", ["m1"], "CJ1"), v("b", "Blau", ["m2", "m3"], "CJ2"), v("c", "Grün", ["m3"], "CJ3")
    ok("Entwurf", plan(P(A), {"entwurf": ["x-nicht-live"]}) == ("entwurf", ["x-nicht-live"]))
    ok("Entwurf ohne Sperrtag hält an", plan(P(A), {"entwurf": ["marke"]})[0] == "halt")
    ok("schon Entwurf", plan(P(A, st="DRAFT"), {"entwurf": ["x-nicht-live"]})[0] == "schon")
    w, e = plan(P(A, B, C), {"weg": ["Blau"]})
    ok("eine weg, geteiltes Bild bleibt", w == "weg" and [x["id"] for x in e["varianten"]] == ["b"] and e["bilder"] == ["m2"] and e["rest"] == 2)
    k = lambda i, a_, b_: {**v(i, a_), "selectedOptions": [{"name": "Farbe", "value": a_}, {"name": "Grösse", "value": b_}]}
    w, e = plan(P(k("1", "Rot", "S"), k("2", "Rot", "M"), k("3", "Blau", "S")), {"weg": ["Rot / S"]})
    ok("Kombination trifft nur diese eine", w == "weg" and [x["id"] for x in e["varianten"]] == ["1"])
    ok("alle weg hält an", plan(P(A, B), {"weg": ["Rot", "Blau"]})[0] == "halt")
    S = [{**P(*[v(str(k), str(k)) for k in range(100)])}, {**P(v("100", "100"), v("101", "101"))}]
    S[0]["variants"] = {**S[0]["variants"], "pageInfo": {"hasNextPage": True, "endCursor": "x"}}
    ok("alle Seiten gelesen", len(lesen(lambda q, x: {"product": S[1 if x["c"] == "x" else 0]}, "g")["variants"]["nodes"]) == 102)
    ok("offene Bestellung (Variante)", plan(P(A, B), {"weg": ["Rot"]}, [{"vid": "a", "sku": None}])[0] == "halt")
    ok("offene Bestellung (SKU)", plan(P(A, B), {"weg": ["Rot"]}, [{"vid": "z", "sku": "cj1"}])[0] == "halt")
    ok("leere SKU ist kein Treffer", plan(P(v("a", "Rot"), B), {"weg": ["Rot"]}, [{"vid": "z", "sku": ""}])[0] == "weg")
    ok("schon entfernt", plan(P(A), {"weg": ["Blau"]})[0] == "schon")
    Z = {"p": P(A, B)}; log, gesichert = [], []

    def gql(q, x):
        log.append(q[:40])
        if "BulkDelete" in q:
            Z["p"] = P(B); return {"productVariantsBulkDelete": {"userErrors": []}}
        return {"productDeleteMedia": {}} if "DeleteMedia" in q else {"product": Z["p"]}
    ein = [{"id": "1", "grund": "g", "weg": ["Rot"]}]
    n = lauf(ein, gql, lambda: [], None, False, gesichert.append, lambda *_: None); ok("Probelauf schreibt nicht", n == {"weg": 1} and not gesichert and not any("mutation" in q for q in log))
    n = lauf(ein, gql, lambda: [], None, True, gesichert.append, lambda *_: None); ok("scharf mit Sicherung und Rücklesen", n == {"weg": 1} and len(gesichert) == 1 and gesichert[0]["varianten"][0]["id"] == "a")
    ok("zweiter Lauf", lauf(ein, gql, lambda: [], None, True, gesichert.append, lambda *_: None) == {"schon": 1})
    print("HANDENTSCHEIDE Selbsttest:", "OK (14)" if not F else "FEHLER " + ", ".join(F))
    return 1 if F else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    from kaufwille_zeile import gql
    from fuellstoff_wache import auf_entwurf
    import cj_stecker_ch_heilen as H
    os.makedirs(D, exist_ok=True); nur = {a for a in sys.argv[1:] if a.isdigit()}
    faelle = [z for z in map(json.loads, open(os.path.join(D, "faelle.jsonl"), encoding="utf-8")) if not nur or str(z["id"]) in nur]

    def sicher(x):
        with open(os.path.join(D, "sicherung.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    n = lauf(faelle, gql, H.offene, auf_entwurf, os.environ.get("SCHARF") == "1", sicher)
    print("HANDENTSCHEIDE:", " · ".join(f"{v} {k}" for k, v in sorted(n.items())))
    sys.exit(1 if n.get("Fehler") else 0)
