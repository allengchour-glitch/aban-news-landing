#!/usr/bin/env python3
"""fortura_groesse_ergaenzen.py — Grössen, die beim Schweizer Lieferanten an Lager liegen, im aktiven Artikel aber fehlen, als Ausführung ergänzen (28.12.2026).

BEFUND (GEMESSEN 28.12.): 33 Nummern an Lager neben einem aktiven Geschwister desselben Sets, z. B. Kostüm S.W.A.T. nur in XXL kaufbar, obwohl S, M, L und XL lieferbar waren. Der Importer
legt nur an, was am Importtag an Lager ist; kommt eine Grösse später dazu, sah sie niemand mehr.
    python3 automation/fortura_groesse_ergaenzen.py                 # Trockenlauf
    SCHARF=1 python3 automation/fortura_groesse_ergaenzen.py [CAP=40]   # täglich nach dem Bestandsabgleich
    SCHARF=1 python3 automation/fortura_groesse_ergaenzen.py --zurueck  # ergänzte Ausführungen wieder löschen
    python3 automation/fortura_groesse_ergaenzen.py --selbsttest
REGEL: gleiches Set UND gleicher Artikelname bis auf die Grösse (Farben bleiben draussen), Bestand = Lager Fortura in Bündeln minus Puffer (wie fortura_bestand_sync.mjs), DENY.
Preis = Preis des Geschwisters mit gleichem Lieferantenpreis, sonst die Formel des Importers. Titel «… · Gr. XL» verliert die Grösse. Ledger dropship/_fortura_groesse_ergaenzt.tsv.
Letzte Zeile = «GROESSE-ERGAENZEN: …»."""
import collections
import os
import re
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from fasnacht_anlegen import LAGER_ORT, PAKET, groesse, preis, rang                      # noqa: E402
from fortura_groesse_zeigen import PLATZHALTER, feed, norm, setzen                       # noqa: E402

_gql = None
LEDGER = os.path.join(os.path.dirname(HIER), "dropship", "_fortura_groesse_ergaenzt.tsv")
SCHARF = os.environ.get("SCHARF") == "1"
PUFFER = int(os.environ["FORTURA_PUFFER"]) if os.environ.get("FORTURA_PUFFER", "").isdigit() else 1
BU = r"(?:X{0,4}[SL]|SMM|M|[2-6]XL)"
TEIL = re.compile(rf"[,·]?\s*(?:Gr(?:ö|oe)?(?:sse|\.)\s*:?\s*)(?:{BU}(?:\s*[/-]\s*{BU})?|\d{{2,3}}(?:\s*[/–-]\s*\d{{2,3}})?(?:\s*cm)?)(?![A-Za-z0-9])|\b\d{{2,3}}\s*cm\b|[,\s]+{BU}\s*[/-]\s*{BU}(?![A-Za-z])", re.I)
F_QUERY = ("query($c:String){products(first:40,query:\"status:active AND tag:fortura\",after:$c){pageInfo{hasNextPage endCursor} nodes{id title descriptionHtml seo{title description} "
           "options{id name optionValues{id name}} variants(first:80){nodes{id sku price selectedOptions{name value}}}}}}")


def zahl(x):
    try:
        return float(str(x).replace(",", ".") or 0)
    except ValueError:
        return 0.0


def ve(r):
    return max(1, round(zahl(r.get("Internet_VE")) or 1))


def bestand(r):
    return max(0, int(max(0, zahl(r.get("Lagerbestand Fortura"))) // ve(r)) - PUFFER)


def gr(r):
    return groesse({"gr": r.get("GrösseDE"), "titel": r.get("ArtikelTitelDE"), "bez1": r.get("Bez1DE"), "bez2": r.get("Bez2DE")})


def kern(r):
    """Artikelname ohne Grösse, aus Artikeltitel oder, wenn der leer ist, der Bezeichnung."""
    t = (r.get("ArtikelTitelDE") or "").strip() or (r.get("Bez1DE") or "")
    return re.sub(r"[\s,.·]+", " ", TEIL.sub(" ", t)).strip().lower()


def bez(r):
    """Kurzbezeichnung ohne Grösse (Bez1 + Bez2): trennt Farben, die im Artikeltitel fehlen."""
    return re.sub(r"[\s,.·&+]+", " ", TEIL.sub(" ", f"{r.get('Bez1DE') or ''} {r.get('Bez2DE') or ''}")).strip().lower()


def plan(p, F, SETS, aktiv):
    """→ {"platzhalter": Grösse|None, "neu": [{sku, groesse, preis, menge, r, werte}], "titel": neuer Titel|None} oder None."""
    O, V = p["options"], p["variants"]["nodes"]
    platz = len(V) == 1 and len(O) == 1 and (O[0]["name"], O[0]["optionValues"][0]["name"]) in PLATZHALTER
    feld = next((o for o in O if o["name"] == "Grösse"), None)
    if not feld and not platz:
        return None
    da = {norm(w["name"]) for w in feld["optionValues"]} if feld and len(O) == 1 else set()
    eigene = [(v, F[v["sku"]]) for v in V if v["sku"] in F]
    if len(eigene) != len(V):
        return None                                                                      # fremde Nummern im Artikel: von Hand
    selbst = gr(eigene[0][1]) if platz else None
    if platz and not selbst:
        return None
    if platz:
        da = {norm(selbst)}
    neu = []
    for s in dict.fromkeys(r.get("Set-Nummer") for _, r in eigene):
        G = [(v, r) for v, r in eigene if r.get("Set-Nummer") == s]
        andere = {tuple((o["name"], o["value"]) for o in v["selectedOptions"] if o["name"] != "Grösse") for v, _ in G} if not platz else {()}
        if not s or len(andere) != 1:
            continue
        rest = next(iter(andere))
        hat = {norm(next(o["value"] for o in v["selectedOptions"] if o["name"] == "Grösse")) for v, _ in G} if len(O) > 1 else da
        for r in SETS.get(s, []):
            sku = "fortura-" + r["ArtNr"]; g = gr(r)
            if sku in aktiv or not g or norm(g) in hat or bestand(r) < 1:
                continue
            if bez(r) not in {bez(x) for _, x in G} and (kern(r) not in {kern(x) for _, x in G} or not re.search(r"\S", r.get("ArtikelTitelDE") or "")):
                continue                                                                # gleicher Name ohne Grösse, in der Bezeichnung (mit Farbe) oder im Artikeltitel
            gleich = [zahl(v["price"]) for v, x in G if (zahl(x["VP1"]), zahl(x["VP2"]), ve(x)) == (zahl(r["VP1"]), zahl(r["VP2"]), ve(r))]
            hat = hat | {norm(g)}
            neu.append({"sku": sku, "groesse": g, "preis": max(gleich) if gleich else max([preis(zahl(r["VP1"]), zahl(r["VP2"]), ve(r))] + [min(zahl(v["price"]) for v, _ in G)]),
                        "menge": bestand(r), "kosten": round((zahl(r["VP1"]) * ve(r) + PAKET) * 1.081, 2), "ean": r.get("EAN") or "", "werte": rest})
    if not neu:
        return None
    titel = re.sub(r"\s{2,}", " ", TEIL.sub("", p["title"])).strip(" ·,") if len(V) == 1 and TEIL.search(p["title"]) else None
    return {"platzhalter": selbst, "neu": sorted(neu, key=lambda x: rang(x["groesse"])), "titel": titel}


def text_neu(html_, groessen):
    """Detailzeile «Grösse: XL» → «Grössen: S, M, XL»; sonst unverändert."""
    return re.sub(r"<li>\s*<strong>\s*Grössen?:\s*</strong>[^<]*</li>", f"<li><strong>Grössen:</strong> {', '.join(groessen)}</li>", html_, count=1)


def schreiben(p, z, gql):
    pid = p["id"]
    if z["platzhalter"]:
        o = p["options"][0]
        e = setzen(pid, o["id"], o["optionValues"][0]["id"], "Grösse", z["platzhalter"])
        if e:
            return e, []
    V = [{"optionValues": [{"optionName": "Grösse", "name": x["groesse"]}] + [{"optionName": a, "name": b} for a, b in x["werte"]], "price": f"{x['preis']:.2f}", "inventoryPolicy": "DENY",
          "barcode": x["ean"] if re.fullmatch(r"\d{8,14}", x["ean"]) else None, "inventoryItem": {"sku": x["sku"], "tracked": True, "cost": f"{x['kosten']:.2f}"},
          "inventoryQuantities": [{"locationId": LAGER_ORT, "availableQuantity": x["menge"]}]} for x in z["neu"]]
    r = gql("mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkCreate(productId:$p,variants:$v){productVariants{id sku price inventoryQuantity} userErrors{field message}}}",
            {"p": pid, "v": V})["productVariantsBulkCreate"]
    if r["userErrors"]:
        return r["userErrors"], []
    q = gql("query($i:ID!){product(id:$i){title descriptionHtml seo{title description} options{name optionValues{name}}}}", {"i": pid})["product"]
    e = gql("mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){userErrors{message}}}",
            {"p": pid, "o": [{"name": o["name"], "values": [{"name": w} for w in (sorted((x["name"] for x in o["optionValues"]), key=rang) if o["name"] == "Grösse" else [x["name"] for x in o["optionValues"]])]}
                             for o in q["options"]]})["productOptionsReorder"]["userErrors"]
    G = sorted((x["name"] for o in q["options"] if o["name"] == "Grösse" for x in o["optionValues"]), key=rang)
    neu = {"id": pid}
    if z["titel"]:
        neu["title"] = z["titel"]
        if q["seo"]["title"]:
            neu["seo"] = {"title": re.sub(r"\s{2,}", " ", TEIL.sub("", q["seo"]["title"])).strip(" ·,"), "description": q["seo"]["description"]}
    t = text_neu(q["descriptionHtml"], G)
    if t != q["descriptionHtml"]:
        neu["descriptionHtml"] = t
    if len(neu) > 1:
        e += gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": neu})["productUpdate"]["userErrors"]
    return e or None, r["productVariants"]


def lauf(gql, F=None, P=None, melde=print):
    F = F or feed(); SETS = collections.defaultdict(list)
    for r in F.values():
        if r.get("Set-Nummer"):
            SETS[r["Set-Nummer"]].append(r)
    if P is None:
        P, c = [], None
        while True:
            d = gql(F_QUERY, {"c": c})["products"]; P += d["nodes"]; c = d["pageInfo"]["endCursor"]
            if not d["pageInfo"]["hasNextPage"]:
                break
    aktiv = {v["sku"] for p in P for v in p["variants"]["nodes"]}; n = f = 0; cap = int(os.environ.get("CAP", "40")); Z = []
    for p in P:
        z = plan(p, F, SETS, aktiv)
        if z:
            Z.append((p, z)); aktiv |= {x["sku"] for x in z["neu"]}
    for p, z in Z:
        text = " · ".join(f"{x['groesse']}{' / ' + x['werte'][0][1] if x['werte'] else ''} CHF {x['preis']:.2f} ({x['menge']} Stk.)" for x in z["neu"])
        melde(f"  {p['id'].split('/')[-1]} {p['title'][:52]}{' → «' + z['titel'] + '»' if z['titel'] else ''}: + {text}")
        if not SCHARF or n >= cap:
            continue
        e, neu = schreiben(p, z, gql)
        if e:
            f += 1; melde("   ⚠️", e)
        with open(LEDGER, "a", encoding="utf-8") as L:
            for v, x in zip(neu, z["neu"]):
                n += 1; L.write(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\t{p['id'].split('/')[-1]}\t{v['id'].split('/')[-1]}\t{x['sku']}\t{x['groesse']}\t{v['price']}\t{v['inventoryQuantity']}\t{p['title']}\n")
    if n and gql is _gql:                                                                # neue Ausführungen landen im «General profile»: Kasse verlangte 4.90 und zeigte das Datum aus Asien (28.12.2026: 283 Stück)
        e = subprocess.run([sys.executable, os.path.join(HIER, "ch_lager_profil.py"), "--scharf"], capture_output=True, text=True, timeout=900).stdout.strip().splitlines()
        melde("  Versandprofil:", (e or ["⚠️ keine Ausgabe"])[-1])
    melde(f"GROESSE-ERGAENZEN: {sum(len(z['neu']) for _, z in Z)} lieferbare Grössen fehlten in {len(Z)} von {len(P)} Artikeln · {n} ergänzt{f' · ⚠️ {f} Fehler' if f else ''}{'' if SCHARF else ' (Trockenlauf)'}")
    return 1 if f else 0


def zurueck(gql):
    je = collections.defaultdict(list)
    for l in open(LEDGER, encoding="utf-8"):
        t = l.split("\t"); je[t[1]].append("gid://shopify/ProductVariant/" + t[2])
    for pid, V in je.items():
        print(pid, len(V), gql("mutation($p:ID!,$v:[ID!]!){productVariantsBulkDelete(productId:$p,variantsIds:$v){userErrors{message}}}", {"p": "gid://shopify/Product/" + pid, "v": V})["productVariantsBulkDelete"]["userErrors"] if SCHARF else "Trockenlauf")


def selbsttest():
    f, zahl_ = [], 0

    def gl(name, a, b):
        nonlocal zahl_
        zahl_ += 1
        if a != b:
            f.append((name, a, b))
    Z = lambda n, t, g="", lager="9", vp=("30", "50"), s="S-1", b2="", v="1": {"ArtNr": n, "ArtikelTitelDE": t, "Bez1DE": t, "Bez2DE": b2, "GrösseDE": g, "Lagerbestand Fortura": lager, "Lagerbestand Total": "99", "VP1": vp[0], "VP2": vp[1], "Set-Nummer": s, "Internet_VE": v, "EAN": "3661652158883"}
    A = lambda werte, titel="Kostüm Swat", feld="Grösse", preis_="52.90": {"id": "gid://shopify/Product/1", "title": titel, "options": [{"id": "o", "name": feld, "optionValues": [{"id": w, "name": w} for w, _ in werte]}],
                                                                       "variants": {"nodes": [{"id": s, "sku": "fortura-" + s, "price": preis_, "selectedOptions": [{"name": feld, "value": w}]} for w, s in werte]}}
    R = [Z("a", "Swat Kostüm, Grösse XXL", "XXL"), Z("b", "Swat Kostüm, Grösse M", "M"), Z("c", "Swat Kostüm, Grösse L", "L", lager="1"), Z("d", "Swat Kostüm blau, Grösse S", "S"), Z("e", "Swat Kostüm, Grösse S-M", "S"),
         Z("f", "Swat Kostüm, Grösse XL", "XL", vp=("40", "70")), Z("g", "Anderes, Grösse S", "S", s="S-2")]
    F = {"fortura-" + r["ArtNr"]: r for r in R}; SE = {"S-1": R[:6], "S-2": R[6:]}
    P = plan(A([("XXL", "a")]), F, SE, {"fortura-a"})
    gl("fehlende Grössen, Lager über Puffer, gleiche Farbe", [(x["groesse"], x["menge"]) for x in P["neu"]], [("S/M", 8), ("M", 8), ("XL", 8)])
    gl("Preis: Geschwister, sonst Formel", [x["preis"] for x in P["neu"]], [52.9, 52.9, 70.9])
    gl("aktive Nummer nie doppelt", [x["groesse"] for x in plan(A([("XXL", "a")]), F, SE, {"fortura-a", "fortura-b", "fortura-e"})["neu"]], ["XL"])
    gl("gleiche Grösse nie doppelt", plan(A([("XXL", "a"), ("M", "b"), ("S/M", "e"), ("XL", "f")]), F, SE, set()), None)
    gl("Platzhalter bekommt eigene Grösse", plan(A([("Default Title", "a")], feld="Title"), F, SE, {"fortura-a"})["platzhalter"], "XXL")
    gl("Titel ohne Grösse", plan(A([("XXL", "a")], titel="Trainingsjacke Retro · Gr. XXL"), F, SE, {"fortura-a"})["titel"], "Trainingsjacke Retro")
    gl("andere Auswahl bleibt", plan(A([("rot", "a")], feld="Farbe"), F, SE, {"fortura-a"}), None)
    gl("fremde Nummer: von Hand", plan(A([("XXL", "x")]), F, SE, set()), None)
    gl("Bündel zählen", bestand(Z("h", "x", lager="25", v="12")), 1)
    F2 = {**F, "fortura-a": {**R[0], "ArtikelTitelDE": "", "Bez1DE": "Shirt", "Bez2DE": "rot Grösse XXL"}, "fortura-b": {**R[1], "ArtikelTitelDE": "", "Bez1DE": "Shirt", "Bez2DE": "blau Grösse M"}}
    gl("Farbe in der Bezeichnung trennt", plan(A([("XXL", "a")]), F2, {"S-1": [F2["fortura-a"], F2["fortura-b"]]}, {"fortura-a"}), None)
    zwei = A([("XXL", "a")]); zwei["options"].append({"id": "p", "name": "Design", "optionValues": [{"id": "1", "name": "Rot"}]}); zwei["variants"]["nodes"][0]["selectedOptions"].append({"name": "Design", "value": "Rot"})
    gl("zweite Auswahl wird mitgegeben", plan(zwei, F, SE, {"fortura-a"})["neu"][0]["werte"], (("Design", "Rot"),))
    gl("Detailzeile", text_neu("<ul><li><strong>Grösse:</strong> XL</li></ul>", ["S", "XL"]), "<ul><li><strong>Grössen:</strong> S, XL</li></ul>")
    log = []

    def gql(q, v):
        log.append(q)
        if "BulkCreate" in q: return {"productVariantsBulkCreate": {"userErrors": [], "productVariants": [{"id": "gid://shopify/ProductVariant/9", "sku": x["inventoryItem"]["sku"], "price": x["price"], "inventoryQuantity": 1} for x in v["v"]]}}
        if "Reorder" in q: log.append([w["name"] for w in v["o"][0]["values"]]); return {"productOptionsReorder": {"userErrors": []}}
        if "productUpdate" in q: log.append(v["p"]); return {"productUpdate": {"userErrors": []}}
        return {"product": {"title": "x", "descriptionHtml": "<li><strong>Grösse:</strong> XXL</li>", "seo": {"title": "Jacke Gr. XXL | LuxeStyle", "description": "d"}, "options": [{"name": "Grösse", "optionValues": [{"name": "XXL"}, {"name": "M"}, {"name": "S/M"}]}]}}
    P["titel"] = "Jacke"; e, neu = schreiben(A([("XXL", "a")]), P, gql)
    gl("schreibt, ordnet, passt Text an", (e, len(neu), log[3], log[5]["title"], log[5]["seo"]["title"], log[5]["descriptionHtml"]), (None, 3, ["S/M", "M", "XXL"], "Jacke", "Jacke | LuxeStyle", "<li><strong>Grössen:</strong> S/M, M, XXL</li>"))
    print("GROESSE-ERGAENZEN Selbsttest:", f"{len(f)} FEHLER {f}" if f else f"{zahl_}/{zahl_} grün")
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    from kaufwille_zeile import gql as _gql
    sys.exit(zurueck(_gql) if "--zurueck" in sys.argv else lauf(_gql))
