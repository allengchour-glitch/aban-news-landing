#!/usr/bin/env python3
"""handentscheide.py — Einzelfälle nach dem Blick aufs Bild sicher vollstrecken: Artikel auf Entwurf oder einzelne Ausführungen weg (28.12.2026).

Eine Zeile JSON je Fall in dropship/handentscheide/faelle.jsonl:
  {"id", "grund", "entwurf": ["marken-faelschung-nicht-live"]}             ganzer Artikel vom Netz (Tag endet auf -nicht-live, damit ihn nichts wiederbelebt)
  {"id", "grund", "weg": ["Wert der Ausführung" | "Wert / Wert", ..]}      nur diese Ausführungen entfernen (eine Kombination mit « / »), samt ihren Bildern, die keine andere Ausführung braucht
  {"id", "grund", "bilder_weg": ["Bild-Nummer", ..], "erstes": "Bild-Nummer"}   einzelne Bilder aus der Galerie (fremde Marke, verbotenes Gerät), «erstes» = wird Hauptbild; nie alle, nie das Bild einer Ausführung
  {"id", "grund", "variante_bild": {"Schwarz": "Bild-Nummer", ..}}         Ausführung bekommt ein anderes Bild aus der Galerie (vertauscht oder das alte muss weg); zusammen mit bilder_weg möglich (seit 31.12.2026)
  {"id", "grund", "bilder_weg": [..], "auch_verknuepft": true}             auch Bilder einer Ausführung löschen; sie zeigt danach das Hauptbild (lieber kein eigenes Bild als ein falsches, z. B. 19-mal dasselbe Foto mit aufgedrucktem Farbnamen)
Schranken: nie bei offener Bestellung auf der Ausführung, nie alle Ausführungen, alle Seiten der Ausführungsliste gelesen, Sicherung vor dem Löschen, Rücklesen danach. Zweiter Lauf = «schon so».
    python3 automation/handentscheide.py --selbsttest
    python3 automation/handentscheide.py [ID ..]             # Probelauf
    SCHARF=1 python3 automation/handentscheide.py [ID ..]    # vollstrecken
    FAELLE=datei.jsonl …                                     # andere Eingabedatei (Workflow massnahmen-umsetzen)
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
D = os.path.join(os.path.dirname(HIER), "dropship", "handentscheide")
G = "gid://shopify/Product/"
FRAGE = "query($i:ID!,$c:String){product(id:$i){id title status tags media(first:100){nodes{id ... on MediaImage{image{url}}}} variants(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id title sku price selectedOptions{name value} media(first:3){nodes{id}}}}}}"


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
    if z.get("bilder_weg") or z.get("erstes") or z.get("variante_bild"):                                            # «erstes» allein galt bis 28.12.2026 still als «schon» (150 Hauptbilder nicht gesetzt)
        M = [m["id"] for m in (p.get("media") or {}).get("nodes") or []]; will = {str(b) for b in z.get("bilder_weg") or []}; nr = lambda m: m.split("/")[-1]
        x = [m for m in M if nr(m) in will]; erstes = next((m for m in M if nr(m) == str(z.get("erstes"))), None)
        if z.get("erstes") and (not erstes or erstes in x):
            return "halt", "Hauptbild «erstes» fehlt in der Galerie oder soll selbst weg"
        um = {}
        for wert, b in (z.get("variante_bild") or {}).items():
            ziel = next((m for m in M if nr(m) == str(b)), None); tr = [v for v in V if wert in [o["value"] for o in v["selectedOptions"]] + [" / ".join(o["value"] for o in v["selectedOptions"])]]
            if not ziel or ziel in x or not tr:
                return "halt", f"Ausführung «{wert}» oder ihr neues Bild fehlt"
            um.update({v["id"]: ([m["id"] for m in v["media"]["nodes"]], ziel) for v in tr if [m["id"] for m in v["media"]["nodes"]] != [ziel]})
        if not x and not um and (not erstes or M[0] == erstes):
            return "schon", "keines der Bilder mehr da"
        if len(x) == len(M):
            return "halt", "alle Bilder betroffen"
        if not z.get("auch_verknuepft") and set(x) & {m["id"] for v in V if v["id"] not in um for m in v["media"]["nodes"]}:
            return "halt", "Bild gehört zu einer Ausführung → zuerst die Ausführung klären"
        return "bilder", {"bilder": x, "urls": [m.get("image", {}).get("url") for m in p["media"]["nodes"] if m["id"] in x], "erstes": erstes, "rest": len(M) - len(x), "um": um}
    if not werte:
        return "halt", "Zeile ohne Auftrag (entwurf, weg, bilder_weg oder erstes)"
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


def lauf(faelle, gql, offene, entwurf, scharf, sicher, melde=print, warte=time.sleep):
    n = {}
    offen = offene() if any(z.get("weg") for z in faelle) else []
    for z in faelle:
        i = str(z["id"]).split("/")[-1]; p = lesen(gql, G + i); was, e = plan(p, z, offen)
        n[was] = n.get(was, 0) + 1
        if was != "schon":
            melde(f"  {was:8} {i} {(p or {}).get('title', '')[:50]} | {z['grund'][:90]} | " + (f"{len(e['varianten'])} Ausführungen weg, {len(e['bilder'])} Bilder, {e['rest']} bleiben" if was == "weg" else
                  f"{len(e['bilder'])} Bilder weg, {e['rest']} bleiben" + (", neues Hauptbild" if e["erstes"] else "") if was == "bilder" else str(e)))
        if not scharf or was in ("schon", "halt"):
            continue
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        sicher({"t": ts, "id": p["id"], "titel": p["title"], "grund": z["grund"], "was": was, "tags": p["tags"], "varianten": e["varianten"] if was == "weg" else None, **({"hauptbild_alt": p["media"]["nodes"][0]["id"]} if was == "bilder" and e["erstes"] else {}), **({"bilder": list(zip(e["bilder"], e["urls"]))} if was == "bilder" else {})})
        if was == "entwurf":
            ok, w = entwurf(gql, p["id"], e)
        elif was == "bilder":
            r = []
            for art, L in (("Detach", [{"variantId": a, "mediaIds": b[0]} for a, b in e["um"].items() if b[0]]), ("Append", [{"variantId": a, "mediaIds": [b[1]]} for a, b in e["um"].items()])):
                if L and not r:
                    r += gql(f"mutation($p:ID!,$v:[ProductVariant{art}MediaInput!]!){{productVariant{art}Media(productId:$p,variantMedia:$v){{userErrors{{message}}}}}}", {"p": p["id"], "v": L})[f"productVariant{art}Media"]["userErrors"]
            if e["bilder"] and not r:
                r += gql("mutation($p:ID!,$m:[ID!]!){productDeleteMedia(productId:$p,mediaIds:$m){deletedMediaIds mediaUserErrors{message}}}", {"p": p["id"], "m": e["bilder"]})["productDeleteMedia"]["mediaUserErrors"]
            if e["erstes"] and not r:
                r += gql("mutation($p:ID!,$v:[MoveInput!]!){productReorderMedia(id:$p,moves:$v){mediaUserErrors{message}}}", {"p": p["id"], "v": [{"id": e["erstes"], "newPosition": "0"}]})["productReorderMedia"]["mediaUserErrors"]
            for k in range(6):      # Löschen und Umsortieren laufen bei Shopify nach
                q = lesen(gql, G + i); M = [m["id"] for m in q["media"]["nodes"]]
                um_ok = all([m["id"] for m in v["media"]["nodes"]] == [e["um"][v["id"]][1]] for v in q["variants"]["nodes"] if v["id"] in e["um"])
                if um_ok and not set(M) & set(e["bilder"]) and (not e["erstes"] or M[0] == e["erstes"]):
                    break
                warte(3)
            ok, w = not r and um_ok and len(M) == e["rest"] and (not e["erstes"] or M[0] == e["erstes"]), r or f"{len(M)} Bilder übrig, Hauptbild {M[:1]}"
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
    PM = {**P(A, B), "media": {"nodes": [{"id": x} for x in ("m1", "m2", "m3", "m9")]}}
    w, e = plan(PM, {"variante_bild": {"Rot": "m9"}, "bilder_weg": ["m1"]})
    ok("Bild gewechselt, altes darf weg", w == "bilder" and e["um"] == {"a": (["m1"], "m9")} and e["bilder"] == ["m1"] and e["rest"] == 3)
    ok("ohne Wechsel bleibt das Bild der Ausführung", plan(PM, {"bilder_weg": ["m1"]})[0] == "halt")
    w, e = plan(PM, {"bilder_weg": ["m1"], "auch_verknuepft": True})
    ok("mit Schalter geht das Bild einer Ausführung weg", w == "bilder" and e["bilder"] == ["m1"] and e["um"] == {} and e["rest"] == 3)
    ok("auch mit Schalter nie alle Bilder", plan(PM, {"bilder_weg": ["m1", "m2", "m3", "m9"], "auch_verknuepft": True})[0] == "halt")
    ok("neues Bild soll selbst weg", plan(PM, {"variante_bild": {"Rot": "m9"}, "bilder_weg": ["m9"]})[0] == "halt")
    ok("unbekannte Ausführung hält an", plan(PM, {"variante_bild": {"Lila": "m9"}})[0] == "halt")
    ok("Wechsel schon gemacht", plan(PM, {"variante_bild": {"Rot": "m1"}})[0] == "schon")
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
    # einzelne Bilder
    m = lambda n: {"id": f"gid://shopify/MediaImage/{n}", "image": {"url": f"u{n}"}}
    g = lambda *n: {**P(v("a", "Rot", ["gid://shopify/MediaImage/9"])), "media": {"nodes": [m(k) for k in n]}}
    w, e = plan(g(1, 2, 3), {"bilder_weg": ["1", 2], "erstes": "3"})
    ok("zwei Bilder weg, drittes wird Hauptbild", w == "bilder" and [x[-1] for x in e["bilder"]] == ["1", "2"] and e["urls"] == ["u1", "u2"] and e["erstes"].endswith("/3") and e["rest"] == 1)
    ok("alle Bilder hält an", plan(g(1, 2), {"bilder_weg": ["1", "2"]})[0] == "halt")
    ok("Bild einer Ausführung hält an", plan(g(9, 2), {"bilder_weg": ["9"]})[0] == "halt")
    ok("Hauptbild fehlt oder soll weg", plan(g(1, 2), {"bilder_weg": ["1"], "erstes": "7"})[0] == "halt" and plan(g(1, 2), {"bilder_weg": ["1"], "erstes": "1"})[0] == "halt")
    ok("Bilder schon weg", plan(g(3), {"bilder_weg": ["1"]})[0] == "schon" and plan(g(3, 4), {"bilder_weg": ["1"], "erstes": "3"})[0] == "schon" and plan(g(4, 3), {"bilder_weg": ["1"], "erstes": "3"})[0] == "bilder")
    w, e = plan(g(1, 2, 3), {"erstes": "3"})
    ok("nur neues Hauptbild", w == "bilder" and not e["bilder"] and e["erstes"].endswith("/3") and e["rest"] == 3 and plan(g(3, 1), {"erstes": 3})[0] == "schon")
    ok("Zeile ohne Auftrag hält an", plan(g(1), {})[0] == "halt" and plan(g(1), {"bilder_weg": []})[0] == "halt")
    Y = {"n": [1, 2, 3], "zaeh": 0}

    def gql2(q, x):
        if "DeleteMedia" in q:
            Y["n"] = [k for k in Y["n"] if f"gid://shopify/MediaImage/{k}" not in x["m"]]; return {"productDeleteMedia": {"mediaUserErrors": []}}
        if "ReorderMedia" in q:
            k = int(x["v"][0]["id"].split("/")[-1]); Y["n"] = [k] + [j for j in Y["n"] if j != k]; return {"productReorderMedia": {"mediaUserErrors": []}}
        return {"product": g(*Y["n"])}
    zb = [{"id": "1", "grund": "g", "bilder_weg": ["1"], "erstes": "3"}]; ges = []
    ok("Bilder: Probelauf schreibt nicht", lauf(zb, gql2, lambda: [], None, False, ges.append, lambda *_: None) == {"bilder": 1} and Y["n"] == [1, 2, 3] and not ges)
    ok("Bilder: scharf, Sicherung mit Adresse", lauf(zb, gql2, lambda: [], None, True, ges.append, lambda *_: None, lambda s_: None) == {"bilder": 1} and Y["n"] == [3, 2] and ges[0]["bilder"] == [("gid://shopify/MediaImage/1", "u1")])
    ok("Bilder: Shopify löscht nicht = Fehler", lauf([{"id": "1", "grund": "g", "bilder_weg": ["2"]}], lambda q, x: {"productDeleteMedia": {"mediaUserErrors": []}} if "DeleteMedia" in q else {"product": g(3, 2)}, lambda: [], None, True, ges.append, lambda *_: None, lambda s_: None) == {"bilder": 1, "Fehler": 1})
    print("HANDENTSCHEIDE Selbsttest:", "OK (22)" if not F else "FEHLER " + ", ".join(F))
    return 1 if F else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    from kaufwille_zeile import gql
    from fuellstoff_wache import auf_entwurf
    import cj_stecker_ch_heilen as H
    os.makedirs(D, exist_ok=True); nur = {a for a in sys.argv[1:] if a.isdigit()}
    faelle = [z for z in map(json.loads, open(os.environ.get("FAELLE") or os.path.join(D, "faelle.jsonl"), encoding="utf-8")) if not nur or str(z["id"]) in nur]

    def sicher(x):
        with open(os.path.join(D, "sicherung.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    n = lauf(faelle, gql, H.offene, auf_entwurf, os.environ.get("SCHARF") == "1", sicher)
    print("HANDENTSCHEIDE:", " · ".join(f"{v} {k}" for k, v in sorted(n.items())))
    sys.exit(1 if n.get("Fehler") else 0)
