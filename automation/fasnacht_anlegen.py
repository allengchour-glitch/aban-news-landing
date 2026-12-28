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
BUCHST = r"(?:X{0,3}S|M|X{0,4}L|[2-6]XL)"
FOLGE = ["XS", "S", "S/M", "M", "M/L", "L", "L/XL", "XL", "XXL", "XXXL"]


def preis(vp1, vp2, ve=1):
    """Dieselbe Rechnung wie fortura_import_grouped.priceOf: Verkaufspreis des Lieferanten, nie unter Einkauf + Paket + 6; auf 90 Rappen gerundet."""
    p = max(vp2 * ve, vp1 * ve + PAKET + MINDESTGEWINN)
    r = int(p) + 0.9
    return round(r if r >= p - 0.11 else r + 1, 2)


def paar(a, b, zeilen=()):
    """Zwei Werte lesbar: Buchstaben «S/M», Kindergrösse «98–104 cm», Kinderalter «10–12 Jahre», Schuhspanne «39–42», Konfektion «40/42»."""
    if not a.isdigit():
        return f"{a}/{b}"
    x, y = int(a), int(b)
    if 74 <= x < y <= 190 and y - x <= 24 and x % 2 == y % 2 == 0:                      # Startnummern «101-150» sind keine Kindergrösse
        return f"{a}–{b} cm"
    if y <= 16:
        return f"{a}–{b}" + (" Jahre" if any(re.search(r"Jahr|\bJ\b", z) for z in zeilen) else "")
    return f"{a}–{b}" if y - x > 2 else f"{a}/{b}"


def einig(zeilen):
    """Grösse, die mindestens zwei Zeilen des Datenblatts gleich nennen («Grösse XL» in Titel und Zusatz); '' wenn nur eine oder verschiedene. Schlägt ein falsches Grössenfeld (XL mit Feld «S», 28.12.2026)."""
    L = [m.group(1) for m in (re.search(rf"Gr(?:ö|oe)?(?:sse|\.)\s*({BUCHST}|\d{{2,3}})(?![A-Za-z0-9]|\s*[/-]\s*(?:{BUCHST}|\d))", b) for b in zeilen) if m]
    return L[0] if len(L) >= 2 and len(set(L)) == 1 else ""


def groesse(v):
    """Grösse einer Ausführung in lesbarer Form: «116 cm», «S/M», «1–2 Jahre», «42»; '' wenn es keine gibt. Quelle in dieser Reihenfolge: Artikeltitel («…, Grösse S-M»), Bez1, Bez2, Grössenfeld —
    das Feld ist im Datenblatt bei Doppelgrössen abgeschnitten («S» statt «S-M», «XXL» statt «XXL-XXXL», «48» statt «48-50»)."""
    g = (v.get("gr") or "").strip()
    zeilen = [re.sub(r"\bSMM\b", "S/M", v.get(k) or "") for k in ("titel", "bez1", "bez2")]
    for b in zeilen:
        d = re.search(rf"(?:Gr(?:ö|oe)?(?:sse|\.)\s*|(?<![A-Za-z/-]))({BUCHST})\s*[/-]\s*({BUCHST})(?![A-Za-z/-])", b) or re.search(r"Gr(?:ö|oe)?(?:sse|\.)\s*(\d{2})\s*[/-]\s*(\d{2})(?!\d|\s*cm)", b)
        if d and (not g or re.sub(r"\s", "", g) in (d.group(1), d.group(2), f"{d.group(1)}/{d.group(2)}", f"{d.group(1)}-{d.group(2)}")):
            return paar(d.group(1), d.group(2), zeilen)
    e = einig(zeilen)
    if e and g and e != re.sub(r"\s|cm", "", g):
        g = e
    if not g:
        m = re.search(r"Gr(?:ö|oe)?(?:sse|\.)\s*(\d{2,3})\s*cm", zeilen[0])                   # «Einhorn Kostüm aus Plüsch, Grösse 86 cm»
        g = m.group(1) + " cm" if m else ""
    if not g:                                                                          # «Bordeauxrot, Grösse XL» ohne Eintrag im Grössenfeld
        for b in zeilen:
            m = re.search(rf"Gr(?:ö|oe)?(?:sse|\.)\s*({BUCHST})(?![A-Za-z/-])", b)
            if m:
                return m.group(1)
    b = zeilen[2]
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
    m = re.fullmatch(r"(\d{1,4})\s*[/-]\s*(\d{1,4})(?:\s*cm)?", g)
    if m:
        g = paar(m.group(1), m.group(2), zeilen)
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
    folge = [k] + list(range(k + 1, len(bilder))) + list(range(k - 1, -1, -1))        # Startbild, dann die folgenden; Verpackungskarte (Bild 1) und Textcollage ans Ende
    weg = {int(x) - 1 for x in t.get("bilder_weg") or []}
    bilder = list(t.get("bilder_vorn") or []) + [bilder[i] for i in folge if i < len(bilder) and i not in weg]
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
    f, zahl = [], 0

    def gl(n, a, b):
        nonlocal zahl
        zahl += 1
        if a != b:
            f.append((n, a, b))
    import subprocess
    proben = json.load(open(os.path.join(HIER, "data", "fortura_groesse_proben.json"), encoding="utf-8"))      # 67 Schreibweisen aus dem Datenblatt; Zwilling für die Importer in lib/fortura_groesse.mjs
    gl("Proben Python", [groesse({"gr": x["GrösseDE"], "titel": x["ArtikelTitelDE"], "bez1": x["Bez1DE"], "bez2": x["Bez2DE"]}) for x in proben], [x["soll"] for x in proben])
    js = subprocess.run(["/opt/node22/bin/node", os.path.join(HIER, "lib", "fortura_groesse.mjs"), "--stdin"], input=json.dumps(proben), capture_output=True, text=True).stdout
    gl("Proben Zwilling (Importer)", json.loads(js or "[]"), [x["soll"] for x in proben])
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
    gl("S statt S/M", groesse({"gr": "S", "bez2": "Overall mit Kapuze, S/M"}), "S/M")
    gl("Gr. S/M", groesse({"gr": "S", "bez2": "mit Jungem, Gr. S/M"}), "S/M")
    gl("Tippfehler SMM", groesse({"gr": "S", "bez2": "Overall Grösse SMM"}), "S/M")
    gl("Feld leer, XL im Zusatz", groesse({"gr": "", "bez2": "Bordeauxrot, Grösse XL"}), "XL")
    gl("andere Doppelgrösse im Text ändert XXL nicht", groesse({"gr": "XXL", "bez2": "Overall S/M"}), "XXL")
    gl("Artikeltitel S-M schlägt Feld S", groesse({"gr": "S", "titel": "Schlaghose schwarz, Grösse S-M ", "bez1": "", "bez2": "95 % Baumwolle"}), "S/M")
    gl("XXL-XXXL", groesse({"gr": "XXL", "titel": "Kostüm Baronin für Damen, Grösse XXL-XXXL ", "bez2": ""}), "XXL/XXXL")
    gl("48-50", groesse({"gr": "48", "titel": "", "bez2": "weinrot, Grösse 48-50 Kleid"}), "48/50")
    gl("36-38 einheitlich", groesse({"gr": "36-38", "bez2": "rot, Grösse 36-38 Kleid"}), "36/38")
    gl("Baby 80 cm bleibt Spanne", groesse({"gr": "80/92", "titel": "Löwe Kostüm für Babys, Grösse 80-92 cm", "bez2": "Overall mit Kapuze Grösse 80cm"}), "80–92 cm")
    gl("Kindergrösse Paar", groesse({"gr": "98/104", "titel": "", "bez2": ""}), "98–104 cm")
    gl("Konfektion Paar", groesse({"gr": "40/42", "titel": "", "bez2": ""}), "40/42")
    gl("Kindergrösse aus dem Titel", groesse({"gr": "86/92", "titel": "Pinguin, Grösse 86-92", "bez2": ""}), "86–92 cm")
    gl("Alter", groesse({"gr": "10-12", "titel": "Arztkittel, Grösse 10-12 Jahre", "bez2": ""}), "10–12 Jahre")
    gl("Schuhspanne", groesse({"gr": "39-42", "titel": "Clownschuhe, Grösse 39-42 ", "bez2": ""}), "39–42")
    gl("einfaches XL bleibt", groesse({"gr": "XL", "titel": "Klempner Kostüm, Grösse XL ", "bez2": "rot/blau Hose, Shirt"}), "XL")
    gl("kein Fund in Wörtern", groesse({"gr": "", "bez2": "Set mit LED / Maske"}), "")
    v = lambda g, a="1": {"gr": g, "bez2": "", "art": a, "vp1": 10, "vp2": 30, "ve": 1, "lager": 5, "ean": "", "bild": ""}
    gr = {"key": "S:S-1", "v": [v("XL", "b"), v("S/M", "a"), v("XL", "c")], "grp": "Verkleidung Kostüme Erwachsene", "fuer": "Frauen", "mass": "", "bilder": ["http://x/1.jpg", "http://x/2.jpg"]}
    t = {"titel": "Tigerkostüm als Plüsch-Overall", "kopf": "A.", "punkte": ["B"], "seo_text": "C", "motive": ["tier", "einhorn"], "startbild": 2}
    e = artikel(t, gr)
    gl("Grössen sortiert, ohne Dublette", [o["name"] for o in e["productOptions"][0]["values"]], ["S/M", "XL"])
    gl("Artikelnummer zur Grösse", [x["inventoryItem"]["sku"] for x in e["variants"]], ["fortura-a", "fortura-b"])
    gl("Startbild zuerst", [x["originalSource"] for x in e["files"]], ["https://x/2.jpg", "https://x/1.jpg"])
    b5 = gr | {"bilder": [f"http://x/{i}.jpg" for i in range(1, 6)]}
    gl("Bildfolge", [x["originalSource"][-5] for x in artikel(t | {"startbild": 4}, b5)["files"]], ["4", "5", "3", "2", "1"])
    gl("Bilder weg und eigenes vorn", [x["originalSource"] for x in artikel(t | {"startbild": 2, "bilder_weg": [1, 3, 4, 5], "bilder_vorn": ["https://c/z.jpg"]}, b5)["files"]], ["https://c/z.jpg", "https://x/2.jpg"])
    gl("Bestand mit Puffer", e["variants"][0]["inventoryQuantities"][0]["quantity"], 4)
    gl("Motiv einmal", [x for x in e["tags"] if x.startswith("motiv")], ["motiv-tier"])
    gl("eine Grösse bleibt sichtbar", artikel(t, gr | {"v": [v("M")]})["productOptions"][0]["values"], [{"name": "M"}])
    gl("nie Google", "302872297857" in KANAELE, False)
    print("FASNACHT-ANLEGEN Selbsttest: " + (f"{len(f)} FEHLER {f}" if f else f"{zahl}/{zahl} grün"))
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    lauf(sys.argv[1])
