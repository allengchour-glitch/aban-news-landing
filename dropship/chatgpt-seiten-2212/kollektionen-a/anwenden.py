#!/usr/bin/env python3
"""ChatGPT-Landeseiten Gruppe A (22.12.2026): Reihenfolge, Texte, Tags. Trocken ohne SCHARF=1.
  SCHARF=1 python3 dropship/chatgpt-seiten-2212/kollektionen-a/anwenden.py [NUR=handle|produkte|texte|tags]
  SCHARF=1 python3 …/anwenden.py --zurueck      alles auf den Stand der Sicherung (nur Felder, die noch unseren Stand tragen)
  python3 …/anwenden.py --zurueck               Rückweg im Trockenlauf
  python3 …/anwenden.py --pruefen               Rücklesen: Reihenfolge, Texte, Tags, Titel
Sicherung sicherung.json (vor dem ersten Schreiben je Objekt, nie überschrieben). plan.json = Soll.
"""
import json, os, sys, time
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(D, "..", "..", "..")); sys.path.insert(0, os.path.join(R, "automation"))
from seo_autopilot import gql
SCHARF = os.environ.get("SCHARF") == "1"; NUR = os.environ.get("NUR", "").split(",") if os.environ.get("NUR") else None
SF = os.path.join(D, "sicherung.json"); S = json.load(open(SF)) if os.path.exists(SF) else {"koll": {}, "text": {}, "prod": {}, "tag": {}}
P = json.load(open(os.path.join(D, "plan.json")))
G = "gid://shopify/Product/"


def sichern():
    json.dump(S, open(SF + ".neu", "w"), ensure_ascii=False, indent=1); os.replace(SF + ".neu", SF)


def reihe(h):
    out, c = [], None
    while True:
        k = gql('query($h:String!,$c:String){collectionByHandle(handle:$h){id sortOrder products(first:250,after:$c,sortKey:COLLECTION_DEFAULT){pageInfo{hasNextPage endCursor} nodes{id status}}}}', {"h": h, "c": c})["collectionByHandle"]
        out += k["products"]["nodes"]
        if not k["products"]["pageInfo"]["hasNextPage"]:
            return k["id"], k["sortOrder"], out
        c = k["products"]["pageInfo"]["endCursor"]


def fehler(d):
    for v in d.values():
        if isinstance(v, dict) and v.get("userErrors"):
            raise SystemExit(f"userErrors {v['userErrors']}")
    return d


def job(j):
    for _ in range(40):
        if not j or gql('query($i:ID!){job(id:$i){done}}', {"i": j})["job"]["done"]:
            return
        time.sleep(3)


def ordnen(cid, ids):
    """ids nacheinander auf 0..n-1 (≤ 250 je Aufruf)."""
    for a in range(0, len(ids), 250):
        d = fehler(gql('mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){job{id} userErrors{message}}}',
                       {"i": cid, "m": [{"id": x, "newPosition": str(a + n)} for n, x in enumerate(ids[a:a + 250])]}))
        job((d["collectionReorderProducts"]["job"] or {}).get("id"))


def sort(cid, wert):
    fehler(gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}', {"i": {"id": cid, "sortOrder": wert}})); time.sleep(4)


def lies_text(h):
    c = gql('query($h:String!){collectionByHandle(handle:$h){id descriptionHtml}}', {"h": h})["collectionByHandle"]
    t = gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest} fr:translations(locale:"fr"){key value} it:translations(locale:"it"){key value}}}', {"i": c["id"]})["translatableResource"]
    f = lambda l: next((x["value"] for x in t[l] if x["key"] == "body_html"), None)
    return c["id"], c["descriptionHtml"], f("fr"), f("it"), next((x["digest"] for x in t["translatableContent"] if x["key"] == "body_html"), None)


def schreib_text(cid, h, de, fr, it):
    fehler(gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}', {"i": {"id": cid, "descriptionHtml": de}}))
    time.sleep(3); dg = lies_text(h)[4]
    for l, v in (("fr", fr), ("it", it)):
        if v:
            fehler(gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}',
                       {"i": cid, "t": [{"locale": l, "key": "body_html", "value": v, "translatableContentDigest": dg}]}))


def lies_prod(i):
    return gql('query($i:ID!){product(id:$i){title descriptionHtml tags seo{title description}}}', {"i": G + i})["product"]


def schreib_prod(i, p):
    fehler(gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}',
               {"p": {"id": G + i, "title": p["title"], "descriptionHtml": p["descriptionHtml"], "seo": {"title": p["seo"]["title"], "description": p["seo"]["description"]}}}))


def tag(i, t, dazu):
    m = "tagsAdd" if dazu else "tagsRemove"
    fehler(gql('mutation($i:ID!,$t:[String!]!){%s(id:$i,tags:$t){userErrors{message}}}' % m, {"i": G + i, "t": [t]}))


def main():
    pr, zu = "--pruefen" in sys.argv, "--zurueck" in sys.argv
    for h, front in P["front"].items():
        if NUR and h not in NUR:
            continue
        cid, so, ist = reihe(h); ids = [x["id"] for x in ist]
        soll = [G + x for x in front if G + x in ids]; hinten = [G + x for x in P["hinten"].get(h, []) if G + x in ids]
        aktiv = [x["id"] for x in ist if x["status"] == "ACTIVE"]
        if zu:
            if h in S["koll"] and not SCHARF:
                a = S["koll"][h]; print("würde zurück", h, a["sortOrder"], "· noch Mitglied", len(set(a["ids"]) & set(ids)), "/", len(a["ids"]))
            if h in S["koll"] and SCHARF:
                a = S["koll"][h]; sort(cid, "MANUAL"); ordnen(cid, [x for x in a["ids"] if x in set(ids)][:600]); sort(cid, a["sortOrder"]); print("zurück", h, a["sortOrder"])
            continue
        gut = [x for x in soll if x in set(aktiv)]
        if pr or not SCHARF:
            n = next((k for k, (x, y) in enumerate(zip(aktiv, gut)) if x != y), len(gut)); print(f"{h}: {so} · {n}/{len(gut)} Frontplätze wie Soll · fehlend {len(front) - len(soll)}"); continue
        if h not in S["koll"]:
            S["koll"][h] = {"id": cid, "sortOrder": so, "ids": ids}; sichern()
        if so != "MANUAL":
            sort(cid, "MANUAL")
        rest = [x for x in ids if x not in set(soll) | set(hinten)]
        ordnen(cid, (soll + rest + hinten)[:700] if (so != "MANUAL" or hinten) else soll)
        _, so2, neu = reihe(h); a2 = [x["id"] for x in neu if x["status"] == "ACTIVE"]
        print(h, so, "→", so2, "OK" if a2[:len(gut)] == gut else "ABWEICHUNG", len(ids), len(neu), flush=True)
    if not NUR or "texte" in NUR:
        for h, ers in P["texte"].items():
            cid, de, fr, it, _ = lies_text(h)
            if zu:
                if h in S["text"] and not SCHARF: print("Text würde zurück" if de == S["text"][h]["neu_de"] else "Text inzwischen anders:", h)
                if h in S["text"] and SCHARF:
                    if de == S["text"][h]["neu_de"]:
                        schreib_text(cid, h, *[S["text"][h][k] for k in ("de", "fr", "it")]); print("zurück Text", h)
                    else: print("Text inzwischen anders, nicht angefasst:", h)
                continue
            neu = {}
            for l, v in (("de", de), ("fr", fr), ("it", it)):
                n = v
                for a, b in ers.get(l, []):
                    if n and a in n: n = n.replace(a, b, 1)
                    elif n and b not in n: print("  ⚠️ Stelle fehlt", h, l, a[:50])
                neu[l] = n
            if neu["de"] == de: print("Text", h, "schon Soll"); continue
            print("Text", h, "ändern"); 
            if SCHARF and not pr:
                S["text"].setdefault(h, {"de": de, "fr": fr, "it": it}); S["text"][h]["neu_de"] = neu["de"]; sichern()
                schreib_text(cid, h, neu["de"], neu["fr"], neu["it"]); r = lies_text(h)
                S["text"][h]["neu_de"] = r[1]; sichern()
                print("  gelesen", r[1] == neu["de"], r[2] == neu["fr"], r[3] == neu["it"], flush=True)
    if not NUR or "produkte" in NUR:
        for i, e in P["produkte"].items():
            p = lies_prod(i)
            if zu:
                if i not in S["prod"]: continue
                alt, n, tun = S["prod"][i], json.loads(json.dumps(p)), []
                for f in dict.fromkeys(x[0] for x in e):   # nur Felder, die noch genau unseren Stand tragen
                    k = f.split(".")[-1]; q, z = (alt["seo"], n["seo"]) if f.startswith("seo.") else (alt, n); soll = q[k] or ""
                    for g, a, b in e:
                        if g == f: soll = soll.replace(a, b)
                    if (z[k] or "") == soll: z[k] = q[k]; tun.append(f)
                    else: print("  seither geändert, bleibt:", i, f)
                print("zurück" if SCHARF else "würde zurück", i, tun)
                if SCHARF and tun: schreib_prod(i, n)
                continue
            n = json.loads(json.dumps(p))
            for f, a, b in e:
                o = n["seo"] if f.startswith("seo.") else n; k = f.split(".")[-1]
                if o[k] and b in o[k]: continue
                if o[k] and a in o[k]: o[k] = o[k].replace(a, b)
                elif f == "seo.title" and o[k] is None: o[k] = b
                elif not (o[k] and b in o[k]) and not (f == "seo.title" and o[k] is None): print("  ⚠️ Stelle fehlt", i, f, a[:40])
            if n == p: print("Produkt", i, "schon Soll"); continue
            print("Produkt", i, p["title"], "→", n["title"], n["seo"])
            if SCHARF and not pr:
                S["prod"].setdefault(i, {k: p[k] for k in ("title", "descriptionHtml", "seo")}); sichern(); schreib_prod(i, n); r = lies_prod(i)
                print("  gelesen", r["title"] == n["title"], r["descriptionHtml"] == n["descriptionHtml"], r["seo"], flush=True)
    if not NUR or "tags" in NUR:
        for i, ts in P["tags_weg"].items():
            ist = lies_prod(i)["tags"]
            for t in ts:
                if zu:
                    if t in S["tag"].get(i, []) and not SCHARF: print("Tag würde zurück", i, t)
                    if t in S["tag"].get(i, []) and SCHARF: tag(i, t, True); print("zurück Tag", i, t)
                    continue
                if t not in ist: print("Tag", i, t, "schon weg"); continue
                print("Tag weg", i, t)
                if SCHARF and not pr:
                    S["tag"].setdefault(i, []); S["tag"][i].append(t); sichern(); tag(i, t, False); print("  gelesen", t not in lies_prod(i)["tags"], flush=True)


main()
