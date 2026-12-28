#!/usr/bin/env python3
"""fasnacht_anlegen.py — lieferbare Kostüm-Sets des Schweizer Lieferanten, die im Shop fehlen, als EIN Artikel mit allen Grössen anlegen (28.12.2026).

BEFUND (GEMESSEN 28.12.): 144 Sets mit 261 Ausführungen lagen beim Lieferanten an Lager (nach Puffer) und waren im Shop nicht kaufbar: 65 nie angelegt, der Rest einzeln je Grösse
angelegt und als «Dublette» stillgelegt. fortura_import_grouped.mjs hätte sie mit Fehlern angelegt: Der Titel kam immer vom ERSTEN Eintrag des Sets («Grösse S/M»), auch wenn nur
Grösse XL lieferbar ist, und eine einzelne lieferbare Grösse stand nirgends.

EINGABE: auswahl.json (Gruppen aus dem Datenblatt, fasnacht_luecken) + texte_*.jsonl (Titel, Text, Motive, Startbild je Nummer, von Hand/Schreiber geprüft).
    python3 automation/fasnacht_anlegen.py ORDNER                 # Trockenlauf
    SCHARF=1 python3 automation/fasnacht_anlegen.py ORDNER [CAP=200]
    python3 automation/fasnacht_anlegen.py --selbsttest
SCHUTZ: vor dem Anlegen prüft das Werkzeug live, ob eine der Artikelnummern schon AKTIV im Shop steht (dann keine Anlage). Preis = Formel des Importers (Verkaufspreis des Lieferanten,
mindestens Einkauf + Paket 9.50 + 6). Bestand = Lager des Lieferanten minus 1, DENY. Nie Google-Shopping (Hausregel Kostüme). Ledger dropship/_fasnacht_angelegt.tsv.
Letzte Zeile = «FASNACHT-ANLEGEN: …».
"""
import glob
import html
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
LEDGER = os.path.join(os.path.dirname(HIER), "dropship", "_fasnacht_angelegt.tsv")
LAGER_ORT = "gid://shopify/Location/109350125953"
KANAELE = ["301970915713", "301971014017", "302566834561", "302994456961", "391626359175", "302032716161"]   # wie die übrigen Kostüme: ohne «Google & YouTube»
PAKET, MINDESTGEWINN = 9.50, 6.0
SCHARF = os.environ.get("SCHARF") == "1"
MOTIV = {"pirat": "pirat", "hexe": "hexe", "cowboy": "cowboy", "clown": "clown", "hippie": "hippie", "80er": "80er", "20er": "20er", "tier": "tier", "einhorn": "tier", "beruf": "beruf",
         "prinzessin": "maerchen", "maerchen": "maerchen", "meerjungfrau": "maerchen", "mittelalter": "mittelalter", "wikinger": "mittelalter", "weltall": "weltall", "roemer": "antike", "waggis": "waggis"}
FOLGE = ["XS", "S", "S/M", "M", "M/L", "L", "L/XL", "XL", "XXL", "XXXL"]


def preis(vp1, vp2, ve=1):
    """Dieselbe Rechnung wie fortura_import_grouped.priceOf: Verkaufspreis des Lieferanten, nie unter Einkauf + Paket + 6; auf 90 Rappen gerundet."""
    p = max(vp2 * ve, vp1 * ve + PAKET + MINDESTGEWINN)
    r = int(p) + 0.9
    return round(r if r >= p - 0.11 else r + 1, 2)


def groesse(v):
    """Grösse einer Ausführung in lesbarer Form: «116 cm», «S/M», «1–2 Jahre», «42»; '' wenn es keine gibt."""
    g = (v.get("gr") or "").strip()
    b = v.get("bez2") or ""
    d = re.search(r"Gr(?:ö|oe)sse\s+([0-9A-Z]{1,5}\s*/\s*[0-9A-Z]{1,5})\b", b)       # das Feld ist im Datenblatt abgeschnitten («M» statt «M/L»)
    if d and (not g or g in d.group(1).replace(" ", "").split("/")):
        g = d.group(1).replace(" ", "")
    if not g:
        m = re.search(r"Gr(?:ö|oe)?(?:sse|\.)?\s*(\d{2,3}(?:\s*[/-]\s*\d{2,3})?)", b)
        g = m.group(1).replace(" ", "") if m else ""
    if not g:
        m = re.search(r"(\d{1,2})\s*-\s*(\d{1,2})\s*J", b)
        g = f"{m.group(1)}-{m.group(2)} Jahre" if m else ""
    if re.fullmatch(r"one ?size", g, re.I):
        return "Einheitsgrösse"
    g = re.sub(r"(\d+)\s*bis\s*(\d+)\s*Jahre", r"\1–\2 Jahre", g)
    g = re.sub(r"(\d+)-(\d+) Jahre", r"\1–\2 Jahre", g)
    g = re.sub(r"^(\d{2,3})\s*cm$", r"\1 cm", g)
    if re.fullmatch(r"\d{2,3}", g) and 74 <= int(g) <= 190 and int(g) not in (75,):
        g += " cm"
    if g == "75 cm" or g == "75":
        g = "76 cm"
    if g == "80/92":
        g = "80–92 cm"
    return g


def rang(g):
    if g in FOLGE:
        return (0, FOLGE.index(g))
    z = re.match(r"\d+", g)
    return (1, int(z.group())) if z else (2, 0)


def ausfuehrungen(gr):
    """[(Grösse, Ausführung)] ohne doppelte Grössen, sortiert."""
    out = {}
    for v in gr["v"]:
        g = groesse(v)
        if g not in out:
            out[g] = v
    return sorted(out.items(), key=lambda x: rang(x[0]))


def beschreibung(t, gr, groessen):
    p = "".join(f"<li>{html.escape(x)}</li>" for x in t["punkte"])
    d = [("Grössen", ", ".join(groessen)) if len(groessen) > 1 else ("Grösse", groessen[0]) if groessen and groessen[0] else None, ("Masse", gr["mass"]) if gr["mass"] else None]
    dl = "".join(f"<li><strong>{k}:</strong> {html.escape(w)}</li>" for k, w in filter(None, d))
    return (f"<p>{html.escape(t['kopf'])}</p><ul>{p}</ul>" + (f"<h4>Details</h4><ul>{dl}</ul>" if dl else "")
            + "<h4>Warum bei LuxeStyle kaufen?</h4><ul><li>🇨🇭 <strong>Versand ab Schweizer Lager</strong> mit DPD, in 5–20 Werktagen bei dir</li>"
              "<li>🚚 Bestellst du nur Artikel ab Schweizer Lager, ist der Versand in die Schweiz gratis</li><li>↩️ 30 Tage Rückgaberecht</li>"
              "<li>🔒 Kauf auf Rechnung mit Klarna · TWINT · Karten · PayPal · Apple Pay</li><li>💬 Schweizer Support: info@luxestyle.ch</li></ul>")


def tags(t, gr):
    g, f = gr["grp"].lower(), gr["fuer"]
    out = ["fortura", "dropship", "ch-lager", "profil-ch-lager", "schweiz-versand", "neu", "kostueme", "fasnacht", "kostuem-ch-front", "kostuem", "bild-ok"]
    if "kinder" in g:
        out.append("kinderkostuem")
    elif "kostüme" in g:
        out.append({"Frauen": "damenkostuem", "Mädchen": "damenkostuem", "Männer": "herrenkostuem"}.get(f) or ("damenkostuem" if re.search(r"dame|kleid|korsett|rock\b|jupe|bluse|petticoat|dirndl", t["titel"], re.I)
                   else "herrenkostuem" if re.search(r"herren", t["titel"], re.I) else "unisexkostuem"))
    if "hüte" in g:
        out.append("kostuem-hut")
    if "perücke" in g:
        out.append("peruecke")
    if "maske" in g:
        out.append("maske")
    if "accessoires" in g:
        out.append("kostuem-accessoire")
    if "tracht" in t.get("motive", []):
        out.append("trachten")
    return out + sorted({"motiv-" + MOTIV[m] for m in t.get("motive", []) if m in MOTIV})


def handle(titel, key):
    x = titel.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("é", "e")):
        x = x.replace(a, b)
    x = re.sub(r"[^a-z0-9]+", "-", x).strip("-")[:58].strip("-")
    return x + "-ch" + re.sub(r"[^a-z0-9]", "", key.lower())[1:9]


def artikel(t, gr):
    V = ausfuehrungen(gr)
    G = [g for g, _ in V if g]
    mit = bool(G) and len(G) == len(V)
    seo = t["titel"] if len(t["titel"]) > 48 else t["titel"] + " | LuxeStyle"
    bilder = list(gr["bilder"])
    k = min(max(1, int(t.get("startbild") or 1)), max(1, len(bilder))) - 1
    bilder = bilder[k:k + 1] + bilder[:k] + bilder[k + 1:]
    varianten = []
    for g, v in (V if mit else V[:1]):
        varianten.append({"optionValues": [{"optionName": "Grösse" if mit else "Title", "name": g if mit else "Default Title"}], "price": f"{preis(v['vp1'], v['vp2'], v['ve']):.2f}",
                          "barcode": v["ean"] if re.fullmatch(r"\d{8,14}", v["ean"] or "") else None, "inventoryPolicy": "DENY",
                          "inventoryItem": {"sku": "fortura-" + v["art"], "tracked": True, "cost": f"{(v['vp1'] * v['ve'] + PAKET) * 1.081:.2f}"},
                          "inventoryQuantities": [{"locationId": LAGER_ORT, "name": "available", "quantity": max(0, v["lager"] // v["ve"] - 1)}]})
    return {"title": t["titel"], "handle": handle(t["titel"], gr["key"]), "productType": "Kostüme & Verkleidung", "vendor": "LuxeStyle", "status": "ACTIVE", "tags": tags(t, gr),
            "descriptionHtml": beschreibung(t, gr, G if mit else []), "seo": {"title": seo[:70], "description": t["seo_text"][:155]},
            "productOptions": [{"name": "Grösse" if mit else "Title", "values": [{"name": x} for x in (G if mit else ["Default Title"])]}], "variants": varianten,
            "files": [{"originalSource": u.replace("http://", "https://").strip(), "contentType": "IMAGE", "alt": t["titel"]} for u in bilder]}


def laden(ordner):
    A = {g["n"]: g for g in json.load(open(os.path.join(ordner, "auswahl.json")))}
    T = {}
    for d in sorted(glob.glob(os.path.join(ordner, "texte_*.jsonl"))):
        for z in open(d, encoding="utf-8"):
            if z.strip():
                x = json.loads(z)
                T[x["n"]] = x
    return A, T


def lauf(ordner):
    from kaufwille_zeile import gql
    A, T = laden(ordner)
    raus = [(n, T[n]["raus"]) for n in A if n in T and T[n].get("raus")]
    da = [n for n in A if n in T and not T[n].get("raus")]
    cap = int(os.environ.get("CAP", "200"))
    fertig = {z.split("\t")[1] for z in open(LEDGER, encoding="utf-8")} if os.path.exists(LEDGER) else set()
    M = "mutation($i:ProductSetInput!){productSet(synchronous:true,input:$i){product{id handle} userErrors{field message}}}"
    neu = schon = fehler = 0
    for n in da:
        gr, t = A[n], T[n]
        if gr["key"] in fertig:
            schon += 1
            continue
        q = " OR ".join("sku:fortura-" + v["art"] for v in gr["v"])
        akt = [x for x in gql("query($q:String!){productVariants(first:40,query:$q){nodes{sku product{id status}}}}", {"q": q})["productVariants"]["nodes"] if x["product"]["status"] == "ACTIVE"]
        if akt:
            schon += 1
            continue
        e = artikel(t, gr)
        if not SCHARF:
            print(f"  {n:3} {e['title'][:60]:60} {'/'.join(o['name'] for o in e['productOptions'][0]['values'])[:44]:44} CHF {e['variants'][0]['price']} {len(e['files'])}B {[x for x in e['tags'] if x.startswith('motiv')]}")
            neu += 1
            continue
        if neu >= cap:
            break
        r = gql(M, {"i": e})["productSet"]
        if r["userErrors"]:
            print("  ⚠️", n, e["title"], r["userErrors"][:2])
            fehler += 1
            continue
        pid = r["product"]["id"]
        gql("mutation($i:ID!,$p:[PublicationInput!]!){publishablePublish(id:$i,input:$p){userErrors{message}}}", {"i": pid, "p": [{"publicationId": "gid://shopify/Publication/" + k} for k in KANAELE]})
        neu += 1
        with open(LEDGER, "a", encoding="utf-8") as L:
            L.write(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\t{gr['key']}\t{pid.split('/')[-1]}\t{e['title']}\n")
        print("  ✓", n, e["title"], len(e["variants"]))
    print(f"FASNACHT-ANLEGEN: {len(A)} Sets · {neu} {'angelegt' if SCHARF else 'anlegbar (Trockenlauf)'} · {schon} schon da · {len(raus)} bewusst weggelassen · {len(A) - len(da) - len(raus)} ohne Text"
          + (f" · ⚠️ {fehler} Fehler" if fehler else ""))
    for n, g in raus:
        print("   weggelassen:", n, A[n]["titel"][:50], "|", g)


def selbsttest():
    f = []

    def gl(n, a, b):
        if a != b:
            f.append((n, a, b))
    gl("Preis Lieferant", preis(33.5, 58.0), 58.9)
    gl("Preisboden", preis(19.9, 19.5), 35.9)
    gl("Preis 38", preis(21.5, 38.0), 38.9)
    gl("Grösse cm", groesse({"gr": "116cm", "bez2": "Kleid"}), "116 cm")
    gl("Grösse nackt", groesse({"gr": "104", "bez2": "Kleid mit Hut"}), "104 cm")
    gl("Konfektion bleibt", groesse({"gr": "54", "bez2": "Gr. 54,echtes Leder"}), "54")
    gl("Jahre", groesse({"gr": "4 bis 6 Jahre", "bez2": ""}), "4–6 Jahre")
    gl("Jahre aus Zusatz", groesse({"gr": "", "bez2": "1-2 Jahre Kleid"}), "1–2 Jahre")
    gl("aus Bez2", groesse({"gr": "", "bez2": "Grösse 42, 100% Baumwolle"}), "42")
    gl("Doppelgrösse aus Zusatz", groesse({"gr": "M", "bez2": "Grösse M/L Kleid"}), "M/L")
    gl("ohne", groesse({"gr": "", "bez2": "schwarz 120 cm"}), "")
    v = lambda g, a="1": {"gr": g, "bez2": "", "art": a, "vp1": 10, "vp2": 30, "ve": 1, "lager": 5, "ean": "", "bild": ""}
    gr = {"key": "S:S-1", "v": [v("XL", "b"), v("S/M", "a"), v("XL", "c")], "grp": "Verkleidung Kostüme Erwachsene", "fuer": "Frauen", "mass": "", "bilder": ["http://x/1.jpg", "http://x/2.jpg"]}
    t = {"titel": "Tigerkostüm als Plüsch-Overall", "kopf": "A.", "punkte": ["B"], "seo_text": "C", "motive": ["tier", "einhorn"], "startbild": 2}
    e = artikel(t, gr)
    gl("Grössen sortiert, ohne Dublette", [o["name"] for o in e["productOptions"][0]["values"]], ["S/M", "XL"])
    gl("Artikelnummer zur Grösse", [x["inventoryItem"]["sku"] for x in e["variants"]], ["fortura-a", "fortura-b"])
    gl("Startbild zuerst", [x["originalSource"] for x in e["files"]], ["https://x/2.jpg", "https://x/1.jpg"])
    gl("Bestand mit Puffer", e["variants"][0]["inventoryQuantities"][0]["quantity"], 4)
    gl("Motiv einmal", [x for x in e["tags"] if x.startswith("motiv")], ["motiv-tier"])
    gl("eine Grösse bleibt sichtbar", artikel(t, gr | {"v": [v("M")]})["productOptions"][0]["values"], [{"name": "M"}])
    gl("nie Google", "302872297857" in KANAELE, False)
    print("FASNACHT-ANLEGEN Selbsttest: " + (f"{len(f)} FEHLER {f}" if f else "18/18 grün"))
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    lauf(sys.argv[1])
