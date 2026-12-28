#!/usr/bin/env python3
"""groessen_ordnung.py — Grössen, Masse und Mengen in der Auswahl aufsteigend ordnen (28.12.2026).

ANLASS: 3'054 von 26'489 Grössenfeldern standen durcheinander («45, 44, 37, 40, 43, 38, 35 …», «M, XL, L»): Shopify zeigt die Werte in der Reihenfolge, in der der Lieferant sie liefert.
Geändert wird NUR die Reihenfolge (productOptionsReorder): Ausführungen, Preise, Bestand, SKU und Bilder bleiben.
 · Nur Felder mit einem Grössen-Namen und nur, wenn JEDER Wert lesbar ist (Buchstaben ODER Zahlen, nie gemischt) und kein Rang doppelt vorkommt («M Damen, L Damen, M Herren» bleibt so).
 · Shopify zeigt die Werte in der Reihenfolge, in der sie an den Ausführungen ZUERST vorkommen. Fehlt der ersten Farbe die kleinste Grösse, bleibt die Liste trotz Umordnen durcheinander
   («L, XL, XXL, 3XL, M»): dann kommt eine Farbe mit allen Grössen nach vorn, aber nur, wenn die Farbe auf dem Hauptbild dabei nicht nach hinten rutscht.
 · Vorher Sicherung nach dropship/groessen-ordnung/sicherung.jsonl, danach Rücklesen. Zweiter Lauf = «schon so».
    python3 automation/groessen_ordnung.py --selbsttest
    python3 automation/groessen_ordnung.py [EXPORT.jsonl|IDS.txt]            # Probelauf; ohne Datei die neuen Artikel der letzten 3 Tage (Tageslauf im Aufseher)
    SCHARF=1 [WORKER=4] [CAP=n] python3 automation/groessen_ordnung.py [EXPORT.jsonl|IDS.txt]
    python3 automation/groessen_ordnung.py --zurueck ID,ID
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
SICHER = os.path.join(os.path.dirname(HIER), "dropship", "groessen-ordnung", "sicherung.jsonl")
G = "gid://shopify/Product/"
FELD = re.compile(r"gr(ö|oe)sse|abmess|l(ä|ae)nge|^masse$|durchmesser|kapazit|volumen|speicher|menge|anzahl|stück|gewicht|breite|leistung|höhe", re.I)
BUCHSTABEN = {**{x: n for n, W in enumerate((("4xs", "xxxxs"), ("3xs", "xxxs"), ("2xs", "xxs"), ("xs",), ("s",), ("m",), ("l",), ("xl",), ("2xl", "xxl"), ("3xl", "xxxl"), ("4xl", "xxxxl"))) for x in W}, **{f"{k}xl": 6 + k for k in range(5, 16)}}
VORSATZ = r"^(?:eu|us|uk|gr\.?|grösse|nr\.?|ca\.?|ø|bis)?\s*"
BUCHSTABE = re.compile(VORSATZ + r"(x{1,4}[sl]|\d{1,2}x[sl]|[sml])(?![a-z0-9])")
EINHEIT = {"mm": .1, "cm": 1, "m": 100, "zoll": 2.54, "ml": 1, "cl": 10, "l": 1000, "mg": .001, "g": 1, "kg": 1000, "mb": .001, "gb": 1, "tb": 1000, "mah": 1, "w": 1, "kw": 1000, "monate": 1, "monat": 1, "jahre": 12, "jahr": 12}
ZAHL = re.compile(VORSATZ + r"(\d+(?:\.\d+)?)(?:\s*(?:bis|[-–—/x×*+])\s*(\d+(?:\.\d+)?))?(?:\s*[x×*]\s*(\d+(?:\.\d+)?))?\s*(" + "|".join(sorted(EINHEIT, key=len, reverse=True)) + r"|er(?:[- ]?(?:set|pack))?|stück|paar|\"|″)?(?![a-z0-9.,])")
FRAGE = "query($i:ID!){product(id:$i){id title status featuredMedia{id} options{id name optionValues{name hasVariants}} variants(first:250){pageInfo{hasNextPage} nodes{selectedOptions{name value} media(first:1){nodes{id}}}}}}"
KURZ = "query($i:ID!){product(id:$i){id title status options{id name optionValues{name hasVariants}}}}"


def rang(w):
    """('b', n) für S/M/L, ('z', a, b, c) für Zahlen in einer gemeinsamen Einheit, None wenn unlesbar."""
    s = re.sub(r"(\d),(\d)", r"\1.\2", w.strip().lower())
    s = re.sub(r"(\d)['’](\d{3})", r"\1\2", s)
    m = BUCHSTABE.match(s)
    if m:
        return ("b", BUCHSTABEN[m.group(1)]) if m.group(1) in BUCHSTABEN else None
    m = ZAHL.match(s)
    if not m:
        return None
    f = EINHEIT.get(m.group(4) or "", 1)
    return ("z",) + tuple(round(float(x or 0) * f, 4) for x in m.group(1, 2, 3))


def geordnet(werte):
    """Werte aufsteigend, oder None: unlesbar, gemischt, doppelter Rang oder schon geordnet."""
    r = [rang(w) for w in werte]
    if len(werte) < 2 or None in r or len({x[0] for x in r}) > 1 or len(set(r)) < len(r) or r == sorted(r):
        return None
    mit = {bool(re.search(r"[a-zäöü]", re.sub(VORSATZ, "", w.lower()))) for w in werte if rang(w)[0] == "z"}
    if len(mit) > 1:                      # «40» neben «40 cm» oder «250» neben «1 kg»: Einheit unklar, nicht raten
        return None
    return [w for _, w in sorted(zip(r, werte))]


def plan(optionen):
    """optionen = [(Name, [Werte])] → dieselbe Liste neu geordnet, oder None."""
    neu, anders = [], False
    for n, w in optionen:
        g = geordnet(w) if FELD.search(n) else None
        neu.append((n, g or w)); anders |= bool(g)
    return neu if anders else None


def sichtbar(optionen, V):
    """Reihenfolge, wie Shopify sie nach dem Umordnen zeigt: Ausführungen nach den Feldern sortiert, je Feld die Werte in der Folge ihres ersten Auftretens. V = [{Feld: Wert}]"""
    platz = [{w: k for k, w in enumerate(W)} for _, W in optionen]; S = sorted(V, key=lambda v: [platz[k][v[n]] for k, (n, _) in enumerate(optionen)])
    return [(n, list(dict.fromkeys(v[n] for v in S))) for n, _ in optionen]


def mit_farbe(optionen, V, bild, haupt):
    """(zu setzende Ordnung, sichtbare Ordnung danach) oder None. Nur die Grössenfelder müssen stimmen. bild = {(Feld, Wert): Bildnummer}, haupt = Hauptbild des Artikels."""
    def gut(o):
        x = sichtbar(o, V)
        return x if all(a == b for a, b in zip(o, x) if FELD.search(a[0])) else None
    if not V or gut(optionen):
        return optionen, (gut(optionen) if V else optionen)
    n, W = optionen[0]; vorn = bild.get((n, W[0])) == haupt and haupt is not None      # die erste Farbe ist die auf dem Hauptbild
    for w in sorted(W[1:], key=lambda x: bild.get((n, x)) != haupt):
        o = [(n, [w] + [x for x in W if x != w])] + optionen[1:]
        if gut(o) and (not vorn or bild.get((n, w)) == haupt):
            return o, gut(o)
    return None


def felder(p):
    """Werte mit Ausführung zuerst, leere Reste (hasVariants false) dahinter."""
    return [(o["name"], [v["name"] for v in o["optionValues"] if v.get("hasVariants", True)] + [v["name"] for v in o["optionValues"] if not v.get("hasVariants", True)]) for o in p["options"]]


def ordne(gql, i, scharf, sicher, warte=time.sleep):
    """→ (Ergebnis, Titel, Text)"""
    p = gql(FRAGE, {"i": G + str(i)})["product"]
    if not p or p["status"] != "ACTIVE":
        return "nicht aktiv", "", ""
    alt = felder(p); leer = any(not v.get("hasVariants", True) for o in p["options"] for v in o["optionValues"])
    voll = [(o["name"], [v["name"] for v in o["optionValues"] if v.get("hasVariants", True)]) for o in p["options"]]
    neu = plan(voll)
    if not neu:
        return "schon so", p["title"], ""
    if p["variants"]["pageInfo"]["hasNextPage"]:
        return "über 250 Ausführungen", p["title"], ""
    V = [{o["name"]: o["value"] for o in v["selectedOptions"]} for v in p["variants"]["nodes"]]; bild = {}
    for v, x in zip(V, p["variants"]["nodes"]):
        for m in x["media"]["nodes"][:1]:
            for n in v.items():
                bild.setdefault(n, m["id"])
    neu = mit_farbe(neu, V, bild, (p.get("featuredMedia") or {}).get("id"))
    if not neu:
        return "bliebe durcheinander", p["title"], ""
    neu, soll = neu
    rest = {n: [x for x in w if x not in dict(voll)[n]] for n, w in alt} if leer else {}
    zeig = " | ".join(f"{n}: {', '.join(a[:9])} ⇒ {', '.join(b[:9])}" for (n, a), (_, b) in zip(voll, neu) if a != b)
    if not scharf:
        return "offen", p["title"], zeig
    sicher({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": str(i), "titel": p["title"], "alt": [[o["name"], [v["name"] for v in o["optionValues"]]] for o in p["options"]]})
    e = setzen(gql, i, [(n, w + rest.get(n, [])) for n, w in neu])
    if e:
        return "Fehler", p["title"], e
    for k in range(4):
        q = gql(KURZ, {"i": G + str(i)})["product"]
        if [(o["name"], [v["name"] for v in o["optionValues"] if v.get("hasVariants", True)]) for o in q["options"]] == soll:
            return "geordnet", p["title"], zeig
        warte(1 + k)
    return "Fehler", p["title"], "Rücklesen abweichend"


def setzen(gql, i, optionen):
    r = gql("mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){userErrors{message}}}",
            {"p": G + str(i), "o": [{"name": n, "values": [{"name": x} for x in w]} for n, w in optionen]})["productOptionsReorder"]["userErrors"]
    return r[0]["message"][:140] if r else ""


def kandidaten(datei, gql):
    """IDs aus Export (nur wo der Export schon Unordnung zeigt), IDS.txt oder den letzten 3 Tagen."""
    if datei and datei.endswith(".jsonl"):
        A = []
        for l in open(datei, encoding="utf-8"):
            d = json.loads(l)
            if d.get("options") and plan([(o["name"], o.get("values") or [v["name"] for v in o.get("optionValues", [])]) for o in d["options"]]):
                A.append(d["id"].split("/")[-1])
        return A
    if datei:
        return re.findall(r"\b\d{12,}\b", open(datei, encoding="utf-8").read())
    A, c, seit = [], None, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3 * 86400))
    while True:
        q = gql("query($q:String,$c:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{id options{name values}}}}", {"q": f"status:active created_at:>='{seit}'", "c": c})["products"]
        A += [p["id"].split("/")[-1] for p in q["nodes"] if plan([(o["name"], o["values"]) for o in p["options"]])]; c = q["pageInfo"]["endCursor"]
        if not q["pageInfo"]["hasNextPage"]:
            return A


def zurueck(gql, ids):
    S = {}
    for l in open(SICHER, encoding="utf-8"):
        d = json.loads(l); S.setdefault(d["id"], d)      # die ERSTE Sicherung ist der Stand vor dem Werkzeug
    for i in ids:
        print(" ", i, setzen(gql, i, [(n, w) for n, w in S[i]["alt"]]) or "zurück" if i in S else "keine Sicherung")


def selbsttest():
    F = []; ok = lambda name, x: None if x else F.append(name)
    T = lambda s: s.split("|")
    ok("Schuhe", geordnet(T("45|44|37|40|36")) == T("36|37|40|44|45"))
    ok("Buchstaben", geordnet(T("S|M|XL|2XL|10XL|XXXL|L|XS")) == T("XS|S|M|L|XL|2XL|XXXL|10XL"))
    ok("Alter mit Monaten und Jahren", geordnet(T("2 Jahre|0–3 Monate|18 Monate|3–6 Monate")) == T("0–3 Monate|3–6 Monate|18 Monate|2 Jahre"))
    ok("Flächen", geordnet(T("230×300 cm|180×260 cm|230×260 cm")) == T("180×260 cm|230×260 cm|230×300 cm"))
    ok("Einheiten umgerechnet", geordnet(T("1 m|50 cm|1,5 m|80 mm")) == T("80 mm|50 cm|1 m|1,5 m") and geordnet(T("1 TB|256 GB|64 GB")) == T("64 GB|256 GB|1 TB") and geordnet(T("1 l|500 ml")) == T("500 ml|1 l"))
    ok("Arbeitsspeicher + Speicher", geordnet(T("8 + 256 GB|4 + 64 GB|4 + 128 GB")) == T("4 + 64 GB|4 + 128 GB|8 + 256 GB"))
    ok("Mengen", geordnet(T("3 Stück|1 Stück|10 Stück")) == T("1 Stück|3 Stück|10 Stück") and geordnet(T("4er-Set|2er-Set")) == T("2er-Set|4er-Set"))
    ok("Tausender", geordnet(T("1'000 Stück|500 Stück")) == T("500 Stück|1'000 Stück"))
    ok("schon geordnet", geordnet(T("S|M|L")) is None and geordnet(T("35|36")) is None)
    ok("absteigend wird aufsteigend", geordnet(T("L|M|S")) == T("S|M|L"))
    ok("unlesbar bleibt", geordnet(T("L|M|Einheitsgrösse")) is None and geordnet(T("Modell 3|Modell 1")) is None and geordnet(T("Gross|Klein")) is None)
    ok("gemischt bleibt", geordnet(T("L|M|38")) is None)
    ok("doppelter Rang bleibt", geordnet(T("M Damen|L Damen|M Herren")) is None and geordnet(T("38 Blau|36 Rot|38 Rot")) is None)
    ok("Einheit nur bei einem Teil: nicht raten", geordnet(T("250|1 kg|500")) is None and geordnet(T("40|36 cm")) is None)
    ok("Wort beginnt mit Grössenbuchstabe", rang("Lila") is None and rang("Schwarz") is None and rang("Mini") is None and rang("2XLlang") is None)
    ok("US und EU", geordnet(T("US 8|US 6|US 7")) == T("US 6|US 7|US 8") and geordnet(T("EU 40|EU 38")) == T("EU 38|EU 40"))
    ok("Zahl mit Rest", rang("16A") is None and rang("3D") is None and rang("40.5") == ("z", 40.5, 0, 0))
    ok("plan: nur Grössenfelder", plan([("Farbe", T("3 Rot|1 Blau")), ("Grösse", T("M|S"))]) == [("Farbe", T("3 Rot|1 Blau")), ("Grösse", T("S|M"))] and plan([("Modell", T("3|1"))]) is None)
    Z = {"o": [["Farbe", T("Rot|Blau")], ["Grösse", T("M|S|L")]], "leer": [], "stumm": False, "st": "ACTIVE"}; ges = []; log = []

    def gql(q, x):
        log.append(q[:8])
        if "Reorder" in q:
            if not Z["stumm"]:
                Z["o"] = [[o["name"], [v["name"] for v in o["values"]]] for o in x["o"]]
            return {"productOptionsReorder": {"userErrors": []}}
        A = [[]]
        for n, w in Z["o"]:
            A = [a + [{"name": n, "value": v}] for a in A for v in w if v not in Z["leer"]]
        return {"product": {"id": "g", "title": "T", "status": Z["st"], "featuredMedia": {"id": "h"}, "options": [{"id": n, "name": n, "optionValues": [{"name": v, "hasVariants": v not in Z["leer"]} for v in w]} for n, w in Z["o"]],
                            "variants": {"pageInfo": {"hasNextPage": Z.get("viele", False)}, "nodes": [{"selectedOptions": a, "media": {"nodes": []}} for a in A]}}}
    W = lambda *_: None
    ok("Probelauf schreibt nicht", ordne(gql, 1, False, ges.append, W)[0] == "offen" and not ges and "mutation" not in log)
    ok("scharf", ordne(gql, 1, True, ges.append, W)[0] == "geordnet" and Z["o"][1][1] == T("S|M|L") and Z["o"][0][1] == T("Rot|Blau") and ges[0]["alt"][1][1] == T("M|S|L"))
    ok("zweiter Lauf", ordne(gql, 1, True, ges.append, W)[0] == "schon so" and len(ges) == 1)
    Z.update(o=[["Grösse", T("M|XL|S")]], leer=["XL"])
    ok("leerer Rest dahinter", ordne(gql, 1, True, ges.append, W)[0] == "geordnet" and Z["o"][0][1] == T("S|M|XL"))
    Z.update(o=[["Grösse", T("M|S")]], leer=[], stumm=True)
    ok("Shopify nimmt es nicht an = Fehler", ordne(gql, 1, True, ges.append, W)[0] == "Fehler")
    Z.update(o=[["Grösse", T("M|S")]], stumm=False, viele=True); ok("zu viele Ausführungen", ordne(gql, 1, True, ges.append, W)[0] == "über 250 Ausführungen"); Z["viele"] = False
    V = [{"Farbe": f, "Grösse": g} for f, G_ in (("Blau", "L|XL"), ("Pink", "M|L|XL"), ("Rot", "M|L|XL")) for g in T(G_)]; o = [("Farbe", T("Blau|Pink|Rot")), ("Grösse", T("M|L|XL"))]
    ok("so zeigt es Shopify", sichtbar(o, V)[1][1] == T("L|XL|M"))
    f = lambda *a: (mit_farbe(*a) or [None])[0]
    ok("volle Farbe nach vorn", f(o, V, {}, "h") == [("Farbe", T("Pink|Blau|Rot")), o[1]])
    ok("volle Farbe mit dem Hauptbild geht vor", f(o, V, {("Farbe", "Rot"): "h", ("Farbe", "Blau"): "x"}, "h") == [("Farbe", T("Rot|Blau|Pink")), o[1]])
    ok("Farbe auf dem Hauptbild bleibt vorn", f(o, V, {("Farbe", "Blau"): "h", ("Farbe", "Pink"): "x"}, "h") is None)
    ok("Grösse als erstes Feld geht immer, Farben zeigt Shopify nach Auftreten", mit_farbe(o[::-1], V, {("Farbe", "Blau"): "h"}, "h") == (o[::-1], [o[1], ("Farbe", T("Pink|Rot|Blau"))]))
    ok("keine Farbe hat alle: bleibt", f(o, [{"Farbe": "Blau", "Grösse": "XL"}, {"Farbe": "Pink", "Grösse": "L"}, {"Farbe": "Rot", "Grösse": "M"}], {}, "h") is None)
    Z.update(st="DRAFT"); ok("Entwurf wird nicht angefasst", ordne(gql, 1, True, ges.append, W)[0] == "nicht aktiv")
    print("GROESSEN-ORDNUNG Selbsttest:", "OK (31)" if not F else "FEHLER " + ", ".join(F))
    return 1 if F else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        zurueck(gql, re.findall(r"\d{12,}", sys.argv[-1])); sys.exit(0)
    scharf = os.environ.get("SCHARF") == "1"; ids = kandidaten(next((a for a in sys.argv[1:] if not a.startswith("-")), None), gql)[:int(os.environ.get("CAP") or 10 ** 6)]
    os.makedirs(os.path.dirname(SICHER), exist_ok=True); S = threading.Lock(); n = Counter()

    def sicher(x):
        with S, open(SICHER, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")

    def eins(i):
        try:
            return i, *ordne(gql, i, scharf, sicher)
        except Exception as e:                # ein Netzfehler darf die übrigen Artikel nicht aufhalten
            return i, "Fehler", "", str(e)[:140]
    with ThreadPoolExecutor(int(os.environ.get("WORKER") or 2)) as ex:
        for i, k, t, z in ex.map(eins, ids):
            n[k] += 1
            if k == "Fehler" or (k in ("offen", "geordnet") and n[k] <= 40):
                print(f"  {'⚠️' if k == 'Fehler' else '→' if scharf else '·'} {i} {t[:44]} | {z[:170]}", flush=True)
    print("GROESSEN-ORDNUNG:", " · ".join(f"{v} {k}" for k, v in sorted(n.items())) or "nichts zu tun")
    sys.exit(1 if n["Fehler"] > max(3, len(ids) // 20) else 0)
