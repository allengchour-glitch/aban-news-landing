#!/usr/bin/env python3
"""massnahmen.py — geprüfte Einzelkorrekturen an Artikeln sicher in den Shop bringen (28.12.2026).

ANLASS: Die Bildprüfung von rund 430 Artikeln meldete Hunderte kleine Fehler, die kein Text heilt: «Himmelblau» ist auf dem Bild weiss, keine Ausführung hat ein Bild,
ein Spannbettlaken steht bei «Aufbewahrung & Organizer», eine Drohne ab 14 Jahren in der Baby-Kategorie.

Eine Zeile JSON je Artikel (dropship/massnahmen/*.jsonl), alle Teile ausser id und grund freiwillig:
  {"id", "grund",
   "umbenennen": [{"feld": "Farbe", "feld_neu": "Ausführung", "werte": {"alt": "neu"}}],      Auswahlfeld oder Werte umbenennen (Ausführung, Preis und SKU bleiben)
   "bild_zu": {"Wert" | "Wert / Wert": "Bildnummer"},                                         Ausführungen ein Bild aus der eigenen Galerie zuordnen (Werte NACH dem Umbenennen)
   "tags_weg": [..], "tags_dazu": [..], "typ": "Warengruppe",
   "google": {"gender": "unisex", "age_group": "adult", "material": "Mesh"}}                  Google-Felder (mm-google-shopping); "" löscht das Feld
Bilder oder Ausführungen LÖSCHEN und Artikel sperren macht handentscheide.py, Texte texte_von_hand.py.
Schranken: nur aktive Artikel, Bild muss zum Artikel gehören, Warengruppe muss es schon geben, nie zwei gleiche Werte, nie ein Sperr-Tag entfernen. Sicherung vorher, Rücklesen nachher, zweiter Lauf = «schon so».
    python3 automation/massnahmen.py DATEI.jsonl [ID ..]             # Probelauf
    SCHARF=1 [WORKER=4] python3 automation/massnahmen.py DATEI.jsonl [ID ..]
    python3 automation/massnahmen.py --selbsttest
"""
import json
import os
import re
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
D = os.path.join(os.path.dirname(HIER), "dropship", "massnahmen")
TYPEN = {"Küche & Bar", "Wohnen & Deko", "Haushalt & Wohnen", "Heimtextilien", "Beleuchtung", "Garten & Pflanzen", "Elektronik", "Sport & Outdoor", "Accessoires", "Baby & Kinder", "Spielzeug & Spiele",
         "Basteln & DIY", "Schmuck", "Uhren", "Auto-Zubehör", "Haustierbedarf", "Büro & Home Office", "Wellness & Aromatherapie", "Partydeko & Ballone", "Kostüme & Verkleidung", "Handy-Zubehör",
         "Gaming-Zubehör", "Werkzeug & Heimwerken", "Beauty & Pflege", "Beauty-Tools", "Hautpflege", "Make-up", "Nageldesign", "Taschen", "Musikinstrumente", "Raucherzubehör", "Damenmode", "Herrenmode",
         "Damenschuhe", "Herrenschuhe", "Kinderschuhe", "Sportschuhe", "Hüte & Caps", "Aufbewahrung & Organizer"}
GOOGLE = {"gender": {"male", "female", "unisex", ""}, "age_group": {"adult", "kids", "toddler", "infant", "newborn", ""}, "material": None}
BLEIBT = re.compile(r"-nicht-live$|^cj-|^profil-|^markt-|^gesperrt|^duplikat|^hype-|^pod$|^printful", re.I)      # Steuer-Tags der Automatik: nie von Hand entfernen
FRAGE = ("query($i:ID!,$c:String){product(id:$i){id title status tags productType media(first:100){nodes{id}} options{id name optionValues{name}} "
         "g:metafields(first:30,namespace:\"mm-google-shopping\"){nodes{key value type}} "
         "variants(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id title selectedOptions{name value} media(first:1){nodes{id}}}}}}")


def lesen(gql, i):
    p, c, V = None, None, []
    while True:
        q = gql(FRAGE, {"i": "gid://shopify/Product/" + i, "c": c})["product"]
        if not q:
            return None
        p = p or q; V += q["variants"]["nodes"]
        if not q["variants"]["pageInfo"]["hasNextPage"]:
            return {**p, "variants": {"nodes": V}}
        c = q["variants"]["pageInfo"]["endCursor"]


def fehler(z):
    """Formfehler der Eingabezeile (ohne Netz)."""
    f = []
    if z.get("typ") and z["typ"] not in TYPEN:
        f.append(f"Warengruppe «{z['typ']}» gibt es nicht")
    f += [f"Tag «{t}» steuert die Automatik" for t in z.get("tags_weg") or [] if BLEIBT.search(t)]
    f += [f"Tag «{t}» nicht erlaubt" for t in z.get("tags_dazu") or [] if BLEIBT.search(t) or not re.fullmatch(r"[a-zäöü0-9][a-zäöü0-9 &+-]{1,60}", t)]
    for k, w in (z.get("google") or {}).items():
        if k not in GOOGLE or (GOOGLE[k] is not None and w not in GOOGLE[k]):
            f.append(f"Google-Feld {k}={w}")
    for u in z.get("umbenennen") or []:
        for w in [u.get("feld_neu") or "Farbe"] + list((u.get("werte") or {}).values()):
            if not w.strip() or len(w) > 60 or "ß" in w or w != w.strip():
                f.append(f"Wert «{w[:40]}»")
    return f


def plan(p, z):
    """→ (Schritte, Grund). Schritte: umbenennen [(feld, neu, {alt: neu})], bild {ausführung: bild}, weg, dazu, typ, google."""
    if not p or p["status"] != "ACTIVE":
        return None, "nicht aktiv"
    f = fehler(z)
    if f:
        return None, ", ".join(f)
    s, opt = {}, {o["name"]: [v["name"] for v in o["optionValues"]] for o in p["options"]}
    um = []; name = {}
    for u in z.get("umbenennen") or []:
        n_neu = u.get("feld_neu") or u["feld"]; w = u.get("werte") or {}
        feld = u["feld"] if u["feld"] in opt else n_neu if n_neu in opt else None
        if not feld:
            return None, f"Feld «{u['feld']}» fehlt"
        alt = opt[feld]; m = {a: b for a, b in w.items() if a in alt and a != b}
        if w and all(b in alt for b in w.values()) and not any(a in alt for a in w if a not in w.values()): m = {}      # Kette (Weiss → Gelb, Grau → Weiss) ist schon umbenannt
        fremd = [a for a in w if a not in alt and w[a] not in alt]
        if fremd:
            return None, f"Wert «{fremd[0]}» gibt es nicht"
        soll = [m.get(a, a) for a in alt]
        if len({x.lower() for x in soll}) != len(soll):
            return None, "zwei gleiche Werte nach dem Umbenennen"
        if n_neu != feld and n_neu in opt:
            return None, f"Feld «{n_neu}» gibt es schon"
        if m or n_neu != feld:
            um.append((feld, n_neu, m))
        name[feld] = m
    if um:
        s["umbenennen"] = um
    M = {x["id"].split("/")[-1]: x["id"] for x in p["media"]["nodes"]}; b = {}
    for v in p["variants"]["nodes"]:
        w = [name.get(o["name"], {}).get(o["value"], o["value"]) for o in v["selectedOptions"]]
        nr = (z.get("bild_zu") or {}).get(" / ".join(w)) or next((n for k, n in (z.get("bild_zu") or {}).items() if k in w), None)
        if nr and str(nr) not in M:
            return None, f"Bild {nr} gehört nicht zum Artikel"
        if nr and [x["id"] for x in v["media"]["nodes"]] != [M[str(nr)]]:
            b[v["id"]] = M[str(nr)]
    kein = [k for k in z.get("bild_zu") or {} if not any(k in (w := [name.get(o["name"], {}).get(o["value"], o["value"]) for o in v["selectedOptions"]]) or k == " / ".join(w) for v in p["variants"]["nodes"])]
    if kein:
        return None, f"bild_zu: «{kein[0]}» gibt es nicht"
    if b:
        s["bild"] = b
    weg, dazu = [t for t in z.get("tags_weg") or [] if t in p["tags"]], [t for t in z.get("tags_dazu") or [] if t not in p["tags"]]
    if weg: s["weg"] = weg
    if dazu: s["dazu"] = dazu
    if z.get("typ") and z["typ"] != p["productType"]: s["typ"] = z["typ"]
    g = {x["key"]: x["value"] for x in p["g"]["nodes"]}; go = {k: w for k, w in (z.get("google") or {}).items() if (g.get(k) or "") != w}
    if go: s["google"] = go
    return s, ""


def ausfuehren(gql, p, s, setzen):
    F = []; pid = p["id"]; nimm = lambda r, k: F.extend(x["message"] for x in r[k]["userErrors"])
    for a, n, m in s.get("umbenennen") or []:
        r = setzen(gql, pid, a, n, m)
        if r != "ok": F.append(f"{a}: {r}")
    B = [{"id": v, "mediaId": m} for v, m in (s.get("bild") or {}).items()]
    for k in range(0, len(B), 100):
        nimm(gql("mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}", {"p": pid, "v": B[k:k + 100]}), "productVariantsBulkUpdate")
    if s.get("weg"): nimm(gql("mutation($p:ID!,$t:[String!]!){tagsRemove(id:$p,tags:$t){userErrors{message}}}", {"p": pid, "t": s["weg"]}), "tagsRemove")
    if s.get("dazu"): nimm(gql("mutation($p:ID!,$t:[String!]!){tagsAdd(id:$p,tags:$t){userErrors{message}}}", {"p": pid, "t": s["dazu"]}), "tagsAdd")
    if s.get("typ"): nimm(gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": {"id": pid, "productType": s["typ"]}}), "productUpdate")
    setz = [{"ownerId": pid, "namespace": "mm-google-shopping", "key": k, "type": "single_line_text_field", "value": w} for k, w in (s.get("google") or {}).items() if w]
    lee = [{"ownerId": pid, "namespace": "mm-google-shopping", "key": k} for k, w in (s.get("google") or {}).items() if not w]
    if setz: nimm(gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}", {"m": setz}), "metafieldsSet")
    if lee: nimm(gql("mutation($m:[MetafieldIdentifierInput!]!){metafieldsDelete(metafields:$m){userErrors{message}}}", {"m": lee}), "metafieldsDelete")
    return F


def lauf(zeilen, gql, scharf, setzen, sicher, melde=print, warte=time.sleep):
    n = {}; plus = lambda k: n.__setitem__(k, n.get(k, 0) + 1)
    for z in zeilen:
        i = str(z["id"]).split("/")[-1]; p = lesen(gql, i); s, g = plan(p, z)
        if s is None:
            plus("halt"); melde(f"  ↷ {i} {(p or {}).get('title', '')[:44]}: {g}"); continue
        if not s:
            plus("schon so"); continue
        melde(f"  {'→' if scharf else '·'} {i} {p['title'][:44]} | " + " · ".join(f"{k}: {len(v) if isinstance(v, (dict, list)) else v}" for k, v in s.items()))
        if not scharf:
            plus("offen"); continue
        sicher({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": p["id"], "titel": p["title"], "grund": z.get("grund", ""), "schritte": s, "vorher": {
            "tags": p["tags"], "typ": p["productType"], "google": {x["key"]: x["value"] for x in p["g"]["nodes"]}, "bild": {v["id"]: [x["id"] for x in v["media"]["nodes"]] for v in p["variants"]["nodes"] if v["id"] in (s.get("bild") or {})}}})
        F = ausfuehren(gql, p, s, setzen)
        for k in range(4):
            rest, g = plan(lesen(gql, i), z)
            if rest == {}:
                break
            warte(2)
        if F or rest != {}:
            plus("Fehler"); melde(f"    ⚠️ {F or rest or g}")
        else:
            plus("erledigt")
    return n


def nebeneinander(zeilen, k, tun):
    """Die Liste in k Teile, jeder Teil in einem eigenen Faden (ein Artikel braucht rund 5 Sekunden); derselbe Artikel nie in zwei Teilen."""
    teile = [[] for _ in range(max(1, min(k, 6)))]; platz = {}
    for z in zeilen:
        teile[platz.setdefault(str(z["id"]), len(platz) % len(teile))].append(z)
    with ThreadPoolExecutor(len(teile)) as ex:
        summe = Counter()
        for n in ex.map(tun, [t for t in teile if t]):
            summe.update(n)
    return dict(summe)


def selbsttest():
    F = []; ok = lambda name, x: None if x else F.append(name)
    M = lambda n: f"gid://shopify/MediaImage/{n}"
    V = lambda i, a, b, m=None: {"id": i, "title": f"{a} / {b}", "selectedOptions": [{"name": "Farbe", "value": a}, {"name": "Grösse", "value": b}], "media": {"nodes": [{"id": M(m)}] if m else []}}

    def shop(st="ACTIVE"):
        return {"id": "g/1", "title": "T", "status": st, "tags": ["hund", "cj-real", "x-nicht-live"], "productType": "Schmuck", "media": {"nodes": [{"id": M(1)}, {"id": M(2)}]},
                "options": [{"id": "o1", "name": "Farbe", "optionValues": [{"name": "Rot"}, {"name": "Blau"}]}, {"id": "o2", "name": "Grösse", "optionValues": [{"name": "S"}, {"name": "M"}]}],
                "g": {"nodes": [{"key": "gender", "value": "male", "type": "x"}]}, "variants": {"pageInfo": {"hasNextPage": False}, "nodes": [V("a", "Rot", "S"), V("b", "Rot", "M", 1), V("c", "Blau", "S")]}}
    P = lambda z, **k: plan(shop(**k), {"id": "1", "grund": "g", **z})
    ok("umbenennen", P({"umbenennen": [{"feld": "Farbe", "werte": {"Rot": "Weinrot"}}]})[0] == {"umbenennen": [("Farbe", "Farbe", {"Rot": "Weinrot"})]})
    ok("Feldname", P({"umbenennen": [{"feld": "Farbe", "feld_neu": "Ausführung"}]})[0] == {"umbenennen": [("Farbe", "Ausführung", {})]})
    ok("Feldname gibt es schon", P({"umbenennen": [{"feld": "Farbe", "feld_neu": "Grösse"}]})[0] is None)
    ok("Kette schon umbenannt", (lambda q: plan({**q, "options": [{"id": "o", "name": "Farbe", "optionValues": [{"name": "Gelb"}, {"name": "Weiss"}]}], "variants": {"nodes": []}}, {"id": "1", "grund": "g", "umbenennen": [{"feld": "Farbe", "werte": {"Weiss": "Gelb", "Grau": "Weiss"}}]}))({"status": "ACTIVE", "tags": [], "productType": "", "media": {"nodes": []}, "g": {"nodes": []}, "id": "p", "title": "t"}) == ({}, ""))
    ok("zwei gleiche Werte", P({"umbenennen": [{"feld": "Farbe", "werte": {"Rot": "blau"}}]})[0] is None)
    ok("unbekannter Wert", P({"umbenennen": [{"feld": "Farbe", "werte": {"Grün": "Oliv"}}]})[0] is None)
    ok("schon umbenannt", P({"umbenennen": [{"feld": "Farbe", "werte": {"Purpur": "Rot"}}]}) == ({}, ""))
    ok("Bild je Farbe, nur wo es fehlt", P({"bild_zu": {"Rot": "1"}})[0] == {"bild": {"a": M(1)}})
    ok("Bild je Kombination geht vor", P({"bild_zu": {"Rot": "1", "Rot / S": 2}})[0] == {"bild": {"a": M(2)}})
    ok("Bild nach dem Umbenennen", P({"umbenennen": [{"feld": "Farbe", "werte": {"Blau": "Navy"}}], "bild_zu": {"Navy": "2"}})[0]["bild"] == {"c": M(2)})
    ok("fremdes Bild", P({"bild_zu": {"Rot": "9"}})[0] is None)
    ok("Bild für unbekannten Wert", P({"bild_zu": {"Grün": "1"}})[0] is None)
    ok("Tags", P({"tags_weg": ["hund", "katze"], "tags_dazu": ["sort-x", "hund"]})[0] == {"weg": ["hund"], "dazu": ["sort-x"]})
    ok("Sperr- und Steuer-Tags bleiben", all(P({"tags_weg": [t]})[0] is None for t in ("x-nicht-live", "cj-real", "profil-ch-lager")) and P({"tags_dazu": ["markt-de-test"]})[0] is None)
    ok("Warengruppe", P({"typ": "Uhren"})[0] == {"typ": "Uhren"} and P({"typ": "Krimskrams"})[0] is None and P({"typ": "Schmuck"}) == ({}, ""))
    ok("Google-Feld", P({"google": {"gender": "unisex", "material": ""}})[0] == {"google": {"gender": "unisex"}} and P({"google": {"gender": "mann"}})[0] is None and P({"google": {"brand": "x"}})[0] is None)
    ok("Google-Feld löschen", P({"google": {"gender": ""}})[0] == {"google": {"gender": ""}})
    ok("Entwurf wird nicht angefasst", P({"typ": "Uhren"}, st="DRAFT")[0] is None)
    ok("ß und Leerraum im Wert", P({"umbenennen": [{"feld": "Farbe", "werte": {"Rot": "Weiß"}}]})[0] is None and P({"umbenennen": [{"feld": "Farbe", "werte": {"Rot": " Rosa"}}]})[0] is None)
    Z = {"p": shop()}; ges = []; log = []

    def gql(q, x):
        log.append(q[:30]); p = Z["p"]
        if "BulkUpdate" in q:
            for v in x["v"]: next(y for y in p["variants"]["nodes"] if y["id"] == v["id"])["media"]["nodes"] = [{"id": v["mediaId"]}]
            return {"productVariantsBulkUpdate": {"userErrors": []}}
        if "tagsRemove" in q: p["tags"] = [t for t in p["tags"] if t not in x["t"]]; return {"tagsRemove": {"userErrors": []}}
        if "tagsAdd" in q: p["tags"] += x["t"]; return {"tagsAdd": {"userErrors": []}}
        if "productUpdate(" in q: p["productType"] = x["p"]["productType"]; return {"productUpdate": {"userErrors": []}}
        if "metafieldsSet" in q: p["g"]["nodes"] = [{"key": m["key"], "value": m["value"]} for m in x["m"]]; return {"metafieldsSet": {"userErrors": []}}
        return {"product": p}

    def setzen(gql, pid, a, n, m):
        for o in Z["p"]["options"]:
            if o["name"] == a: o["name"] = n; o["optionValues"] = [{"name": m.get(v["name"], v["name"])} for v in o["optionValues"]]
        for v in Z["p"]["variants"]["nodes"]:
            for o in v["selectedOptions"]:
                if o["name"] == a: o["name"] = n; o["value"] = m.get(o["value"], o["value"])
        return "ok"
    ein = [{"id": "1", "grund": "g", "umbenennen": [{"feld": "Farbe", "feld_neu": "Muster", "werte": {"Blau": "Navy"}}], "bild_zu": {"Navy": "2", "Rot": "1"}, "tags_weg": ["hund"], "tags_dazu": ["neu"], "typ": "Uhren", "google": {"gender": "unisex"}}]
    r = lauf(ein, gql, False, setzen, ges.append, lambda *_: None, lambda *_: None); ok("Probelauf schreibt nicht", r == {"offen": 1} and not ges and not any("mutation" in x for x in log))
    r = lauf(ein, gql, True, setzen, ges.append, lambda *_: None, lambda *_: None); ok("scharf mit Sicherung und Rücklesen", r == {"erledigt": 1} and ges[0]["vorher"]["typ"] == "Schmuck" and ges[0]["vorher"]["bild"] == {"a": [], "c": []} and Z["p"]["options"][0]["name"] == "Muster")
    ok("zweiter Lauf", lauf(ein, gql, True, setzen, ges.append, lambda *_: None, lambda *_: None) == {"schon so": 1} and len(ges) == 1)
    Z["p"] = shop(); stumm = lambda q, x: {"product": Z["p"]} if q.startswith("query") else {k: {"userErrors": []} for k in ("tagsRemove", "tagsAdd", "productUpdate")}
    ok("Shopify nimmt nichts an = Fehler", lauf([{"id": "1", "grund": "g", "typ": "Uhren"}], stumm, True, setzen, ges.append, lambda *_: None, lambda *_: None) == {"Fehler": 1})
    tl = []; r = nebeneinander([{"id": str(i % 7)} for i in range(20)], 3, lambda t: tl.append(t) or {"offen": len(t)})
    ok("Teile: alle Zeilen, kein Artikel doppelt", r == {"offen": 20} and len(tl) == 3 and all(len({j for j, t in enumerate(tl) if any(z["id"] == str(i) for z in t)}) == 1 for i in range(7)))
    ok("leere Liste und ein Faden", nebeneinander([], 4, lambda t: {"x": 1}) == {} and nebeneinander([{"id": "1"}], 1, lambda t: {"x": len(t)}) == {"x": 1})
    print("MASSNAHMEN Selbsttest:", "OK (24)" if not F else "FEHLER " + ", ".join(F))
    return 1 if F else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    from kaufwille_zeile import gql
    from einheiten_wache import setzen
    os.makedirs(D, exist_ok=True); nur = {a for a in sys.argv[2:] if a.isdigit()}
    Z = [z for z in map(json.loads, filter(str.strip, open(sys.argv[1], encoding="utf-8"))) if not nur or str(z["id"]) in nur]

    schloss = threading.Lock()

    def sicher(x):
        with schloss, open(os.path.join(D, "sicherung.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    n = nebeneinander(Z, int(os.environ.get("WORKER") or 1), lambda t: lauf(t, gql, os.environ.get("SCHARF") == "1", setzen, sicher, lambda x: print(x, flush=True)))
    print("MASSNAHMEN:", " · ".join(f"{v} {k}" for k, v in sorted(n.items())))
    sys.exit(1 if n.get("Fehler") else 0)
