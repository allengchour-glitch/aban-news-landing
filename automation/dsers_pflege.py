#!/usr/bin/env python3
"""dsers_pflege.py — Artikel aus der App DSers (AliExpress) erkennen, absichern und melden (29.12.2026)

ANLASS: In der Nacht auf den 29.12. kamen neun AliExpress-Artikel über die App DSers in den Shop. Kein Automat kennt ihre Artikelnummern («14:193», «136:173#Black;200000531:…»):
kein Bestellweg, verkaufbar auch bei Lager 0, der Einkaufspreis stand als Streichpreis öffentlich in den Artikeldaten, zwei Preise unter der Verlustgrenze, Auswahl «Ships From: China Mainland»,
und ohne_lieferantenref_guard.py hätte sie am selben Nachmittag still aus dem Verkauf genommen.

WAS ES TUT (stündlich im Aufseher):
  1. neue Artikel an der Form der Artikelnummer erkennen (cj_sku.aliexpress_form) → Verzeichnis dropship/_dsers_artikel.tsv; wer dort steht, gilt für die anderen Wachen als belegt
  2. je Ausführung: nur verkaufen, was am Lager ist; Streichpreis, der nicht über dem Preis liegt, weg; Preis unter der Verlustgrenze → Hauspreis (nie tiefer)
  3. Auswahlfeld «Ships From» mit einem einzigen Wert weg
  4. nichts mehr am Lager → Entwurf mit Tag dsers-ausverkauft, wieder am Lager → zurück in den Verkauf
  5. /tmp/dsers_stand.txt: welche Artikel noch von Hand gepflegt werden müssen (deutsche Auswahl, Kategorie, Warengruppe)
Bestellen kann diese Ware nur ein Mensch in DSers; das sagt die Bestell-Ampel bei jeder Bestellung. Ablauf der Handpflege: dropship/dsers/LIESMICH.md

  python3 automation/dsers_pflege.py                              Probelauf
  SCHARF=1 python3 automation/dsers_pflege.py                     schreiben
  [SCHARF=1] python3 automation/dsers_pflege.py --pflege DATEI    {ID: {"felder_weg": ["Ships From"], "kategorie": "hg-1-15", "handle": "…", "preis": 30.9 | {"SKU": 30.9}, "kanaele": true}}
  python3 automation/dsers_pflege.py --selbsttest
"""
import datetime
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
import cj_sku

VERZ = os.path.join(REPO, "dropship", "_dsers_artikel.tsv")
SICHER = os.path.join(REPO, "dropship", "dsers", "sicherung.jsonl")
STAND = "/tmp/dsers_stand.txt"
SEIT = "2026-12-28"
TAG_AUS = "dsers-ausverkauft"
KANAELE = ["301970915713", "301971014017", "302032716161", "302566834561", "302872297857", "302994456961"]   # wie PUBS in cj_publish.mjs
ENGLISCH = re.compile(r"\b(?:colou?r|size|ships? from|plug|wattage|battery|emitting|body|material|quantity|type|style|bundle|specification)\b", re.I)
FELDER = """id title handle status tags productType createdAt category{id} options{id name optionValues{name}} resourcePublicationsCount{count}
 variants(first:100){nodes{id sku price compareAtPrice inventoryQuantity inventoryPolicy inventoryItem{tracked unitCost{amount}}}}"""


def ist_dsers(p):
    return any(cj_sku.aliexpress_form(v["sku"]) for v in p["variants"]["nodes"])


def ek(v):
    return float(((v.get("inventoryItem") or {}).get("unitCost") or {}).get("amount") or 0)


def plan(p, boden, soll):
    """Reine Funktion: Artikel → {"varianten": [Änderungen], "felder": [IDs], "status": None|"DRAFT"|"ACTIVE"}"""
    V, var = p["variants"]["nodes"], []
    for v in V:
        u, preis, kosten = {}, float(v["price"]), ek(v)
        if v["inventoryPolicy"] != "DENY":
            u["inventoryPolicy"] = "DENY"
        if not (v.get("inventoryItem") or {}).get("tracked"):
            u["inventoryItem"] = {"tracked": True}
        if kosten and preis < boden(kosten):
            preis = max(soll(kosten), boden(kosten))
            u["price"] = "%.2f" % preis
        if v.get("compareAtPrice") and float(v["compareAtPrice"]) <= preis:
            u["compareAtPrice"] = None
        if u:
            var.append(dict(u, id=v["id"]))
    felder = [o["id"] for o in p["options"] if re.fullmatch(r"\s*ships? from\s*", o["name"], re.I) and len(o["optionValues"]) == 1]
    # Lager: zählt nur, was höchstens doppelt so viel kostet wie die günstigste Ausführung (das Nachtlicht führte dasselbe Teil zu 3.82 mit 0 Stück und zu 13.99 mit 1 Stück)
    kosten = [ek(v) for v in V if ek(v)]
    grenze = 2 * min(kosten) if kosten else 0
    da = any((v.get("inventoryQuantity") or 0) > 0 and (not grenze or not ek(v) or ek(v) <= grenze) for v in V)
    status = "DRAFT" if p["status"] == "ACTIVE" and not da else "ACTIVE" if p["status"] == "DRAFT" and TAG_AUS in p["tags"] and da else None
    return {"varianten": var, "felder": felder, "status": status}


def offen(p):
    """Was fehlt noch von Hand? (Artikel im Verkauf)"""
    r = []
    if any(ENGLISCH.search(o["name"]) for o in p["options"]):
        r.append("Auswahl englisch")
    if not p.get("category"):
        r.append("Kategorie")
    if not p.get("productType"):
        r.append("Warengruppe")
    return r


def verzeichnis():
    try:
        return {z.split("\t")[0] for z in open(VERZ, encoding="utf-8") if z[:1].isdigit()}
    except OSError:
        return set()


def fehler(antwort):
    f = [e["message"] for v in antwort.values() for e in (v or {}).get("userErrors", [])]
    return "; ".join(f)


def lesen(gql, ids):
    r = []
    for k in range(0, len(ids), 20):
        r += [p for p in gql("query($i:[ID!]!){nodes(ids:$i){... on Product{%s}}}" % FELDER, {"i": ["gid://shopify/Product/" + i for i in ids[k:k + 20]]})["nodes"] if p]
    return r


def suchen(gql):
    r, a = [], None
    while True:
        x = gql("query($a:String,$q:String!){products(first:40,after:$a,query:$q,sortKey:CREATED_AT){pageInfo{hasNextPage endCursor} nodes{id variants(first:3){nodes{sku}}}}}",
                {"a": a, "q": "created_at:>=%s -tag:cj-real" % SEIT})["products"]
        r += [p["id"].split("/")[-1] for p in x["nodes"] if ist_dsers(p)]
        a = x["pageInfo"]["endCursor"]
        if not x["pageInfo"]["hasNextPage"]:
            return r


def anwenden(gql, p, pl):
    """Schreiben + Rücklesen; liefert '' oder den Fehler."""
    g = p["id"]
    if pl["varianten"]:
        f = fehler(gql("mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){a:productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}", {"p": g, "v": pl["varianten"]}))
        if f:
            return f
    if pl["felder"]:
        f = fehler(gql("mutation($p:ID!,$o:[ID!]!){a:productOptionsDelete(productId:$p,options:$o,strategy:DEFAULT){userErrors{message}}}", {"p": g, "o": pl["felder"]}))
        if f:
            return f
    if pl["status"]:
        f = fehler(gql("mutation($p:ProductUpdateInput!,$i:ID!,$t:[String!]!){a:productUpdate(product:$p){userErrors{message}} b:%s(id:$i,tags:$t){userErrors{message}}}"
                       % ("tagsAdd" if pl["status"] == "DRAFT" else "tagsRemove"), {"p": {"id": g, "status": pl["status"]}, "i": g, "t": [TAG_AUS]}))
        if f:
            return f
    return ""


def sichern(p, grund):
    os.makedirs(os.path.dirname(SICHER), exist_ok=True)
    with open(SICHER, "a", encoding="utf-8") as h:
        h.write(json.dumps({"t": datetime.datetime.now(datetime.timezone.utc).strftime("%FT%TZ"), "grund": grund, "artikel": p}, ensure_ascii=False) + "\n")


def pflege(gql, datei, scharf):
    """Handpflege aus einer Datei: Auswahlfelder weg, Kategorie, Adresse, Preis, Kanäle."""
    D = json.load(open(datei, encoding="utf-8"))
    n = schlecht = 0
    for p in lesen(gql, list(D)):
        i = p["id"].split("/")[-1]
        w, tun = D[i], []
        weg = [o for o in p["options"] if o["name"] in w.get("felder_weg", [])]
        mehr = [o["name"] for o in weg if len(o["optionValues"]) != 1]
        if mehr:
            print("  halt", i, "Feld hat mehrere Werte:", mehr); schlecht += 1; continue
        if weg:
            tun.append(("Felder weg: " + ", ".join(o["name"] for o in weg), "mutation($p:ID!,$o:[ID!]!){a:productOptionsDelete(productId:$p,options:$o,strategy:DEFAULT){userErrors{message}}}",
                        {"p": p["id"], "o": [o["id"] for o in weg]}))
        u = {}
        if w.get("kategorie") and (p.get("category") or {}).get("id", "").split("/")[-1] != w["kategorie"]:
            u["category"] = "gid://shopify/TaxonomyCategory/" + w["kategorie"]
        if w.get("handle") and p["handle"] != w["handle"]:
            u.update(handle=w["handle"], redirectNewHandle=True)
        if u:
            tun.append(("Artikel: " + ", ".join(sorted(u)), "mutation($p:ProductUpdateInput!){a:productUpdate(product:$p){userErrors{message}}}", {"p": dict(u, id=p["id"])}))
        if w.get("preis"):
            neu = [{"id": v["id"], "price": "%.2f" % x} for v in p["variants"]["nodes"] for x in [w["preis"].get(v["sku"]) if isinstance(w["preis"], dict) else w["preis"]] if x and abs(float(v["price"]) - x) > .004]
            if neu:
                tun.append(("Preis %s" % neu[0]["price"], "mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){a:productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}", {"p": p["id"], "v": neu}))
        if w.get("kanaele") and p["resourcePublicationsCount"]["count"] < len(KANAELE):
            tun.append(("Kanäle", "mutation($p:ID!,$k:[PublicationInput!]!){a:publishablePublish(id:$p,input:$k){userErrors{message}}}",
                        {"p": p["id"], "k": [{"publicationId": "gid://shopify/Publication/" + k} for k in KANAELE]}))
        print(" ", i, p["title"][:44], "|", " · ".join(t[0] for t in tun) or "schon so")
        if tun and scharf:
            sichern(p, "Handpflege")
            for text, q, v in tun:
                f = fehler(gql(q, v))
                if f:
                    print("    FEHLER", text, "|", f); schlecht += 1
            n += 1
    print("DSERS HANDPFLEGE: %d geändert, %d Fehler%s" % (n, schlecht, "" if scharf else " (Probelauf)"))
    return 1 if schlecht else 0


CJ_ORT = "gid://shopify/Location/109530415489"      # Lagerort «cjdropshipping» = Versanddienst der App «CJdropshipping: Much Faster»
CJ_FRAGE = '{location(id:"%s"){inventoryLevels(first:60,reverse:true){nodes{item{variant{product{id title status createdAt tags}}}}}}}' % CJ_ORT


def cj_app_ware(antwort, heute):
    """29.12.2026: Artikel, die über die CJ-App in den Shop kamen, sind an deren Lagerort gebucht; eine Bestellung ginge an die App UND an unsere Automatik.
    → [(ID, Titel, Status)] für alles im Verkauf und für junge Entwürfe ohne Etikett. Ablauf: Journal 29.12. 🧵"""
    P = {}
    for n in (((antwort or {}).get("location") or {}).get("inventoryLevels") or {}).get("nodes") or []:
        p = (((n.get("item") or {}).get("variant")) or {}).get("product")
        jung = p and (datetime.date.fromisoformat(heute) - datetime.date.fromisoformat(p["createdAt"][:10])).days <= 30
        if p and (p["status"] == "ACTIVE" or p["status"] == "DRAFT" and jung and not p["tags"]):
            P[p["id"]] = (p["id"].split("/")[-1], p["title"], p["status"])
    return list(P.values())


def lauf(scharf):
    from kaufwille_zeile import gql
    from preis_verlustschutz import boden
    from preisfehler_varianten import sollpreis_aus_ek
    alt = verzeichnis()
    neu = [i for i in suchen(gql) if i not in alt]
    P = lesen(gql, sorted(alt | set(neu)))
    if neu:
        heute = datetime.datetime.now(datetime.timezone.utc).strftime("%F")
        if scharf:
            kopf = "" if os.path.exists(VERZ) else "# Artikel aus der App DSers (AliExpress): ID, aufgenommen, Titel. Bestellung nur von Hand in DSers. dsers_pflege.py\n"
            with open(VERZ, "a", encoding="utf-8") as h:
                h.write(kopf + "".join("%s\t%s\t%s\n" % (p["id"].split("/")[-1], heute, p["title"]) for p in P if p["id"].split("/")[-1] in neu))
    geaendert = schlecht = 0
    for p in P:
        pl = plan(p, boden, lambda e: sollpreis_aus_ek(e, None))
        if not (pl["varianten"] or pl["felder"] or pl["status"]):
            continue
        print(" ", p["id"].split("/")[-1], p["title"][:44], "| Ausführungen", len(pl["varianten"]), [v["price"] for v in pl["varianten"] if "price" in v] or "", "| Felder", len(pl["felder"]), "|", pl["status"] or "-")
        if scharf:
            sichern(p, "stündlich")
            f = anwenden(gql, p, pl)
            if f:
                print("    FEHLER", f); schlecht += 1
            else:
                geaendert += 1
    if scharf and geaendert:
        P = lesen(gql, [p["id"].split("/")[-1] for p in P])
        rest = [p["id"].split("/")[-1] for p in P if any(plan(p, boden, lambda e: sollpreis_aus_ek(e, None)).values())]
        if rest:
            print("  RÜCKLESEN abweichend:", rest); schlecht += 1
    of = [(p["id"].split("/")[-1], offen(p)) for p in P if p["status"] == "ACTIVE" and offen(p)]
    zeile = "DSERS: %d Artikel aus DSers (%d im Verkauf), Bestellung nur von Hand in DSers" % (len(P), sum(p["status"] == "ACTIVE" for p in P))
    if of:
        zeile += " · ⚠️ %d ungepflegt: %s → dropship/dsers/LIESMICH.md" % (len(of), ", ".join("%s (%s)" % (i, "/".join(x)) for i, x in of[:6]))
    try:
        app = cj_app_ware(gql(CJ_FRAGE), datetime.datetime.now(datetime.timezone.utc).strftime("%F"))
    except Exception as e:                                      # die DSers-Pflege selbst hängt nicht an dieser Zusatzfrage
        app = []; print("  CJ-App-Lagerort nicht lesbar:", str(e)[:120])
    if app:
        zeile += " · ⚠️ CJ-APP: %d Artikel am Lagerort der App: %s → aufbereiten und lösen (Journal 29.12. 🧵)" % (len(app), ", ".join("%s «%s»" % (i, t[:40]) for i, t, _ in app[:5]))
    print(zeile + " | neu %d, geändert %d, Fehler %d%s" % (len(neu), geaendert, schlecht, "" if scharf else " (Probelauf)"))
    if scharf:
        open(STAND, "w", encoding="utf-8").write(zeile + "\n" if P and (of or neu) or app else "")
    return 1 if schlecht else 0


def selbsttest():
    def v(sku="14:193", vk="24.90", st=None, e=8.0, lager=5, pol="DENY", tr=True):
        return {"id": "v" + sku, "sku": sku, "price": vk, "compareAtPrice": st, "inventoryQuantity": lager, "inventoryPolicy": pol, "inventoryItem": {"tracked": tr, "unitCost": {"amount": e} if e else None}}
    def a(*V, status="ACTIVE", tags=(), opt=(("Farbe", 2),), kat=True, typ="Beleuchtung"):
        return {"id": "gid://shopify/Product/1", "status": status, "tags": list(tags), "productType": typ, "category": {"id": "x"} if kat else None,
                "options": [{"id": "o%d" % k, "name": n, "optionValues": [{"name": str(z)} for z in range(w)]} for k, (n, w) in enumerate(opt)], "variants": {"nodes": list(V)}}
    B, S = (lambda e: round(e * 1.25, 2)), (lambda e: round(e + 8, 2))
    pl = lambda *V, **k: plan(a(*V, **k), B, S)
    F = [
        ("CJ-App: im Verkauf zählt, junger Entwurf zählt, alter und etikettierter nicht", [x[0] for x in cj_app_ware({"location": {"inventoryLevels": {"nodes": [{"item": {"variant": {"product": {"id": "g/%d" % n, "title": "T", "status": st, "createdAt": c, "tags": tg}}}}
            for n, st, c, tg in ((1, "ACTIVE", "2026-07-08T00:00:00Z", ["x"]), (2, "DRAFT", "2026-12-29T18:22:54Z", []), (3, "DRAFT", "2026-07-04T00:00:00Z", []), (4, "DRAFT", "2026-12-29T00:00:00Z", ["klinge-nicht-live"]), (2, "DRAFT", "2026-12-29T18:22:54Z", []))]}}}, "2026-12-29")] == ["1", "2"]),
        ("CJ-App: leere Antwort", cj_app_ware({"location": None}, "2026-12-29") == [] and cj_app_ware({"location": {"inventoryLevels": {"nodes": [{"item": {"variant": None}}]}}}, "2026-12-29") == []),
        ("sauberer Artikel: nichts zu tun", pl(v()) == {"varianten": [], "felder": [], "status": None}),
        ("CONTINUE → DENY", pl(v(pol="CONTINUE"))["varianten"] == [{"inventoryPolicy": "DENY", "id": "v14:193"}]),
        ("ohne Lagerführung → an", pl(v(tr=False))["varianten"][0]["inventoryItem"] == {"tracked": True}),
        ("Einkaufspreis als Streichpreis → weg", pl(v(st="7.42"))["varianten"] == [{"compareAtPrice": None, "id": "v14:193"}]),
        ("Streichpreis gleich Preis → weg", pl(v(st="24.90"))["varianten"] != []),
        ("echter Streichpreis bleibt", pl(v(st="39.90"))["varianten"] == []),
        ("Preis unter der Verlustgrenze → Hauspreis", pl(v(vk="24.90", e=22.15))["varianten"][0]["price"] == "30.15"),
        ("Preis an der Grenze bleibt", pl(v(vk="10.00", e=8.0))["varianten"] == []),
        ("ohne Einkaufspreis kein Preis", pl(v(vk="1.00", e=0))["varianten"] == []),
        ("Hauspreis unter der Grenze → Grenze", plan(a(v(vk="5", e=100)), B, lambda e: 1)["varianten"][0]["price"] == "125.00"),
        ("Ships From mit einem Wert → weg", pl(v(), opt=(("Farbe", 2), ("Ships From", 1)))["felder"] == ["o1"]),
        ("Ships From mit zwei Werten bleibt", pl(v(), opt=(("Ships From", 2),))["felder"] == []),
        ("Mischfeld «Wattage|Ships From» bleibt für die Handpflege", pl(v(), opt=(("Wattage|Ships From", 1),))["felder"] == []),
        ("alles leer → Entwurf", pl(v(lager=0), v("14:29", lager=0))["status"] == "DRAFT"),
        ("eine Ausführung da → bleibt", pl(v(lager=0), v("14:29", lager=2))["status"] is None),
        ("nur die viermal so teure da → Entwurf (Nachtlicht 3.82 / 13.99)", pl(v(e=3.82, lager=0), v("136:1", vk="22.90", e=13.99, lager=1))["status"] == "DRAFT"),
        ("Entwurf mit Tag und Lager → zurück", pl(v(), status="DRAFT", tags=[TAG_AUS])["status"] == "ACTIVE"),
        ("Entwurf ohne Tag bleibt Entwurf", pl(v(), status="DRAFT")["status"] is None),
        ("Entwurf mit Tag ohne Lager bleibt", pl(v(lager=0), status="DRAFT", tags=[TAG_AUS])["status"] is None),
        ("erkannt an der Artikelnummer", ist_dsers(a(v("136:173#Black;200000531:193#4000K"))) and not ist_dsers(a(v("CJYD385792501AZ"))) and not ist_dsers(a(v("")))),
        ("offen: englisch, Kategorie, Warengruppe", offen(a(v(), opt=(("Emitting Color", 2),), kat=False, typ="")) == ["Auswahl englisch", "Kategorie", "Warengruppe"]),
        ("offen: gepflegt", offen(a(v(), opt=(("Länge", 4), ("Farbe", 2)))) == [] and offen(a(v(), opt=(("Title", 1),))) == []),
        ("Fehler werden gelesen", fehler({"a": {"userErrors": [{"message": "x"}]}, "b": {"userErrors": []}}) == "x" and fehler({"a": {"userErrors": []}}) == ""),
        ("Kanäle wie beim CJ-Import", KANAELE == re.findall(r"'(\d{12})'", open(os.path.join(HIER, "cj_publish.mjs"), encoding="utf-8").read().split("export const PUBS = [")[1].split("]")[0])),
    ]
    import ohne_lieferantenref_guard as G
    q = {"id": "gid://shopify/Product/77", "variants": {"nodes": [{"sku": "14:193"}]}}
    F += [("Quelle belegt nur über das Verzeichnis", G.hat_quelle(q, {"77"}) and not G.hat_quelle(q, set()) and G.hat_quelle({"id": "1", "variants": {"nodes": [{"sku": "CJYD385792501AZ"}]}}, set()))]
    gut = sum(bool(x[1]) for x in F)
    for n, ok in F:
        if not ok:
            print("  FALSCH", n)
    print("DSERS-SELBSTTEST %d/%d" % (gut, len(F)))
    return 0 if gut == len(F) else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    scharf = os.environ.get("SCHARF") == "1"
    if "--pflege" in sys.argv:
        from kaufwille_zeile import gql
        sys.exit(pflege(gql, sys.argv[sys.argv.index("--pflege") + 1], scharf))
    sys.exit(lauf(scharf))
