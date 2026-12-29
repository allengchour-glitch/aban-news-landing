#!/usr/bin/env python3
"""kissen_fuellung_wache.py — «Kissen mit Füllung», das nur 200 g wiegt, ist ein Bezug (28.12.2026).

BEFUND: 61 Deko-Kissen (40–60 cm) versprachen «Füllung aus PP-Baumwolle» oder «inklusive Kern», wogen beim Lieferanten aber 70–300 g; 20 weitere hiessen
«Kissen» und sagten nichts. Ein Kissen 45 × 45 cm mit Füllung wiegt über 450 g (Füllung allein 350–500 g). Geliefert wird also nur die Hülle.
REGEL: Deko-Kissen, jede Ausführung mit bekanntem Gewicht ≤ 300 g, keine Auswahl «mit/ohne Füllung» → Text verliert jedes Füllungsversprechen und sagt im
ersten Absatz «Geliefert wird der Bezug ohne Innenkissen.»; heisst der Titel «Kissen», wird daraus «Kissenbezug».
NIE: Nacken-, Reise-, Sitz-, Baby-, Tier-, Memory-, Formkissen (Herz, Wolke, 3D …) — dort sagt das Gewicht nichts über eine fehlende Füllung.
    python3 automation/kissen_fuellung_wache.py --selbsttest
    python3 automation/kissen_fuellung_wache.py             # Probelauf (Exit 2 = etwas zu tun)
    SCHARF=1 python3 automation/kissen_fuellung_wache.py    # schreiben, Sicherung dropship/_kissen_fuellung_vorher.jsonl
    python3 automation/kissen_fuellung_wache.py --zurueck ID,ID
"""
import fcntl
import html as H
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from seo_titel_grenze import seo_titel                                                      # noqa: E402  ohne Shop-Zusatz, sobald der Autopilot auf main repariert ist
SICHER = os.path.join(os.path.dirname(HIER), "dropship", "_kissen_fuellung_vorher.jsonl")
GRENZE = 300
SATZ = "Geliefert wird der Bezug ohne Innenkissen."
KEIN = re.compile(r"nacken|reise|baby|memory|schaum|sitzkissen|stuhl|sitzauflage|\bauto|massage|camping|knie|bein(?:kissen|ruhe)|po-?kissen|fuss|ringkissen|wärm|katze[nr]?(?:kissen|minze|bett)|hunde?(?:kissen|bett)|haustier|puff|usb|stoff für|"
                  r"aufblas|kopfst[üu]tz|lordose|lenden(?:wirbel|stütz)|rücken|still|schwanger|ohr(?:loch|kissen)|latex|hirse|buchweizen|dinkel|tatami|boden|meditation|yoga|handgelenk|maus|kühl|schlafkissen|kopfkissen|kinderkissen|wickel|spannbett|"
                  r"bettwäsche|duvet|decke\b|matratze|pilates|uhr\b|spielzeug|plüsch(?:tier|kissen)|kuschel|hülle für|\bset\b.*(?:decke|teppich)|stempel|nadelkissen|gel-?kissen|heiz|"
                  r"herz(?:kissen|förm)|luftkissen|tischkissen|sommerkissen|wolke|baumstamm|ballon|dreieck|\b3d kissen|melone|frucht|tier(?:form|kissen)|stern(?:kissen|förm)|donut|kugel|knoten|rolle|zylind|schutzkissen|gesäss|perücke|armband|schmuck", re.I)
BEZUG = re.compile(r"bez[uü]g|h[üu]lle|überz[uü]g|husse", re.I)
WAHL = re.compile(r"(?:mit|ohne|inkl\w*|samt|with|without|no) ?\W*(?:\w+ )?(?:füll|kern|innen|core|insert|inner)|füllung|kissenkern|innenkissen|\bkern\b|\bcore\b|nur bezug", re.I)
VERSPRICHT = re.compile(r"(?:mit|inklusive|inkl\.?|samt|und)\s(?:[\wäöüÄÖÜ&%-]+[ ,]){0,4}(?:füllung|innenkissen|kissenkern|kern|kissenfüllung)\b|gefüllt|füllung (?:aus|besteht|sorgt|ist|:)|füllung:|füllmaterial|füllgehalt|füllanteil|baumwoll-?(?:füllung|innenkissen|kern)|"
                        r"cotton-?(?:füllung|kern)|innenkissen aus|wattiert|vakuumverpackt|kernmaterial|\bfüllung\b", re.I)
SAGT_BEZUG = re.compile(r"ohne (?:[\wäöü]+ ){0,2}(?:kissen)?(?:füll\w*|kern|innenkissen|einlage|inlett|inlay)(?! oder)|ungefüllt|kernlos(?! und wird)|kein\w* (?:[\wäöü]+ )?(?:füllung|füllmaterial|kissenkern|kern|innenkissen)|separat erhältlich|"
                        r"(?:geeignet|konzipiert|kombinier\w*|empfohlen)[^.<]{0,60}füll|füll[^.<]{0,60}(?:geeignet|konzipiert|empfohlen)|(?:füllung|innenkissen|kern|inlett)\b[^.<]{0,45}(?:nicht|separat|kein)|nur (?:der |den |die )?(?:kissen)?(?:bezug|hülle)|nicht (?:im lieferumfang )?enthalten", re.I)
FRAGE = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status tags descriptionHtml seo{title description} options{name optionValues{name}} variants(first:100){nodes{title inventoryItem{measurement{weight{value unit}}}}}}}}"
GRAMM = {"GRAMS": 1, "KILOGRAMS": 1000, "OUNCES": 28.35, "POUNDS": 453.6}


def klar(h):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", h or "")))


def eigen(h):
    """Nur der eigene Text: ohne Sorglos-Kasten und Querverweise."""
    return klar(re.split(r"🛡️|<!-- ls-xsell", h or "")[0])


def gewichte(p):
    aus = []
    for v in p["variants"]["nodes"]:
        w = (((v.get("inventoryItem") or {}).get("measurement") or {}).get("weight")) or {}
        aus.append(round((w.get("value") or 0) * GRAMM.get(w.get("unit"), 0)))
    return aus


def urteil(p):
    """'falsch' (verspricht Füllung) | 'schweigt' | '' (in Ordnung oder nicht zuständig)."""
    t, x, g = p["title"], eigen(p["descriptionHtml"]), gewichte(p)
    if not re.search(r"kissen", t, re.I) or KEIN.search(t) or not g or min(g) <= 0 or max(g) > GRENZE:
        return ""
    if re.search(r"anti-?rutsch|rutschfest|noppen", x, re.I):                                 # Sofa- und Sitzauflagen heissen beim Lieferanten auch «Sofakissen»
        return ""
    if any(WAHL.search(v["title"]) for v in p["variants"]["nodes"]) or any(WAHL.search(o["name"]) for o in p["options"]):
        return ""
    if VERSPRICHT.search(t) and not SAGT_BEZUG.search(t):
        return "falsch"
    if any(VERSPRICHT.search(s) and not SAGT_BEZUG.search(s) for s in stuecke(p["descriptionHtml"])):
        return "falsch"
    return "" if SAGT_BEZUG.search(x) or BEZUG.search(t) else "schweigt"


def stuecke(h):
    """Sätze und Listenpunkte des eigenen Textes."""
    k = re.split(r"🛡️|<!-- ls-xsell", h or "")[0]
    for m in re.finditer(r"<li\b[^>]*>(.*?)</li>|<p\b[^>]*>(.*?)</p>", k, re.S):
        if m.group(1) is not None:
            yield klar(m.group(1))
        else:
            yield from re.split(r"(?<=[.!?])\s+", klar(m.group(2)))


MASS = re.compile(r"(\d{2,3}) ?(?:cm)? ?[x×*] ?(\d{2,3})(?: ?cm)?", re.I)


def text(h):
    """Füllungsversprechen Satz für Satz und Punkt für Punkt heraus, SATZ in den ersten Absatz. Stand das Mass nur im entfernten Satz, kommt es in SATZ."""
    vorher = {tuple(m) for m in MASS.findall(eigen(h))}
    teile = re.split(r"(🛡️|<!-- ls-xsell)", h, maxsplit=1); k, rest = teile[0], "".join(teile[1:])
    weg = lambda s: VERSPRICHT.search(klar(s)) and not SAGT_BEZUG.search(klar(s))
    k = re.sub(r"\s*<li\b[^>]*>(?:(?!</li>).)*</li>", lambda m: "" if weg(m.group(0)) else m.group(0), k, flags=re.S)

    def absatz(m):
        auf, innen, zu = m.groups()
        if "<" in innen and weg(innen) and not re.fullmatch(r"(?:[^<]|</?(?:strong|em|b|i|br)\b[^>]*>)*", innen):
            return m.group(0)
        saetze = [s for s in re.split(r"(?<=[.!?])\s+", innen.strip()) if s and not weg(s)]
        return f"{auf}{' '.join(saetze)}{zu}" if saetze else ""
    k = re.sub(r"(<p\b[^>]*>)(.*?)(</p>)", absatz, k, flags=re.S)
    k = re.sub(r"<(ul|ol)\b[^>]*>\s*</\1>", "", k); k = re.sub(r"<h[34]\b[^>]*>[^<]*</h[34]>\s*(?=<h[34]|<div style|$)", "", k)
    fehlt = sorted(vorher - {tuple(m) for m in MASS.findall(klar(k))})
    if not SAGT_BEZUG.search(klar(k)) or fehlt:
        satz = SATZ[:-1] + (", Grösse " + " oder ".join(f"{a} × {b} cm" for a, b in fehlt[:3]) if fehlt else "") + "."
        m = re.search(r"<p\b(?![^>]*ls-liefer)[^>]*>(?:(?!</p>).)*</p>", k, re.S)
        k = k[:m.end() - 4] + " " + satz + k[m.end() - 4:] if m else f"<p>{satz}</p>" + k
    return k + rest


def titel(t):
    """«Nordisches Kissen mit Karomuster» → «Nordischer Kissenbezug mit Karomuster»."""
    t = re.sub(r"\s*(?:\(|,)?\s*(?:mit|inkl\.?|inklusive) (?:Füllung|Innenkissen|Kern)\)?", "", t)
    if BEZUG.search(t):
        return t
    m = re.search(r"([\wäöüÄÖÜ-]*?)kissen\b", t, re.I)
    if not m:
        return t
    vor = re.sub(r"\b([A-ZÄÖÜ][\wäöüß]*?|[a-zäöü]+?)es\b(?=(?:,? [\wäöüÄÖÜ-]+es)*,?\s*$)", r"\1er", t[:m.start()])
    while True:
        neu = re.sub(r"\b([\wÄÖÜäöü-]+?)es\b(?=(?:,? [\wäöüÄÖÜ-]+er)+,?\s*$)", r"\1er", vor)
        if neu == vor: break
        vor = neu
    return re.sub(r"\s+", " ", vor + m.group(0) + "bezug" + t[m.end():]).strip()


def seo(s, alt="", neu=""):
    d = s.get("description") or ""
    d = d.replace(alt, neu) if alt and neu else d
    if VERSPRICHT.search(d) and not SAGT_BEZUG.search(d):
        d = " ".join(x for x in re.split(r"(?<=[.!?])\s+", d) if not VERSPRICHT.search(x))
    if d and not SAGT_BEZUG.search(d) and len(d) + 31 <= 160:
        d = (d.rstrip() + " Bezug ohne Innenkissen.").strip()
    return d if len(d) >= 75 or not neu else f"{neu}, Bezug ohne Innenkissen. Lieferung 10–20 Werktage, 30 Tage Rückgabe, Schweizer Online-Shop."[:160]


def selbsttest():
    F = []; ok = lambda n, a, b: None if a == b else F.append(f"{n}: {a!r} ≠ {b!r}")
    P = lambda t, d, g, v=("Rot",), o=("Farbe",): {"title": t, "descriptionHtml": d, "options": [{"name": x, "optionValues": []} for x in o], "variants": {"nodes": [{"title": w, "inventoryItem": {"measurement": {"weight": {"value": g, "unit": "GRAMS"}}}} for w in v]}}
    f, s = "<p>Schönes Muster. Die Füllung aus PP-Baumwolle sorgt für Komfort.</p><ul><li>45 × 45 cm</li><li>Füllung aus PP-Baumwolle</li></ul>", "<p>Schönes Muster.</p>"
    ok("falsch", urteil(P("Nordisches Kissen mit Karomuster", f, 190)), "falsch"); ok("schwer genug", urteil(P("Nordisches Kissen", f, 520)), ""); ok("ohne Gewicht", urteil(P("Nordisches Kissen", f, 0)), "")
    ok("schweigt", urteil(P("Besticktes Kissen", s, 120)), "schweigt"); ok("sagt es schon", urteil(P("Besticktes Kissen", "<p>Es wird ohne Innenkissen geliefert.</p>", 120)), "")
    ok("Bezug ohne Versprechen", urteil(P("Kissenbezug Leinen", s, 120)), ""); ok("Bezug mit falschem Versprechen", urteil(P("Kissenbezug Leinen", f, 120)), "falsch")
    ok("Wahl mit Füllung", urteil(P("Nordisches Kissen", f, 190, ("45 cm / mit Füllung", "45 cm / Bezug"))), ""); ok("Nackenkissen", urteil(P("Nackenkissen in U-Form", f, 150)), ""); ok("Formkissen", urteil(P("Herzkissen mit Rüschen", f, 100)), "")
    ok("andere Ware", urteil(P("Tischläufer", f, 150)), "")
    ok("Sofa-Auflage", urteil(P("Sofakissen 70 × 70 cm", "<p>Rückseite rutschfest.</p>", 250)), "")
    ok("Titel mit Füllung", urteil(P("Kissenhülle mit Füllung", s, 140)), "falsch")
    ok("Text", text(f + '<div style="x">🛡️ Füllung</div>'), "<p>Schönes Muster. " + SATZ + "</p><ul><li>45 × 45 cm</li></ul>" + '<div style="x">🛡️ Füllung</div>')
    ok("Text zweimal", text(text(f)), text(f)); ok("Text ohne Absatz", text("<ul><li>gefüllt</li></ul>"), f"<p>{SATZ}</p>")
    ok("nur Füllungssatz", text("<p>Gefüllt mit Watte.</p><p>Weich.</p>"), "<p>Weich. " + SATZ + "</p>")
    ok("leere Überschrift", text('<p>A.</p><h3>Vorteile</h3><ul><li>gefüllt</li></ul><div style="b">🛡️</div>'), "<p>A. " + SATZ + '</p><div style="b">🛡️</div>')
    ok("ehrlicher Satz bleibt", text("<p>A. Lieferung ohne Füllung.</p>"), "<p>A. Lieferung ohne Füllung.</p>")
    ok("ehrliche Sätze", [bool(SAGT_BEZUG.search(x)) for x in ("Lieferung ohne Füllmaterial", "kein Kissenkern enthalten", "wird ungefüllt geliefert", "Geeignet für PP-Baumwoll-Füllungen", "Bezug ist kernlos und wird mit einer Füllung geliefert", "Kissenbezug ohne oder mit 500g Füllung", "Füllung aus Watte")], [True] * 4 + [False] * 3)
    ok("Mass bleibt", text("<p>Schön. Es misst 45 × 45 cm und ist mit Watte gefüllt.</p>"), "<p>Schön. Geliefert wird der Bezug ohne Innenkissen, Grösse 45 × 45 cm.</p>")
    ok("Mass steht noch da", text("<p>Schön. Gefüllt, 45x45 cm.</p><ul><li>45x45 cm</li></ul>"), "<p>Schön. " + SATZ + "</p><ul><li>45x45 cm</li></ul>")
    ok("Suchtext mit altem Titel", seo({"description": "Kissenhülle mit Füllung – bei LuxeStyle."}, "Kissenhülle mit Füllung", "Kissenhülle")[:43], "Kissenhülle, Bezug ohne Innenkissen. Liefer")
    for a, b in (("Nordisches Kissen mit Karomuster", "Nordischer Kissenbezug mit Karomuster"), ("Kleines rundes Kissen", "Kleiner runder Kissenbezug"), ("Samt-Kissen mit Bommeln", "Samt-Kissenbezug mit Bommeln"), ("Dekoratives Sofakissen mit Rauten", "Dekorativer Sofakissenbezug mit Rauten"),
                 ("Kissenhülle mit Füllung", "Kissenhülle"), ("Kissen 45 × 45 cm", "Kissenbezug 45 × 45 cm"), ("Kissenbezug «Hase»", "Kissenbezug «Hase»")):
        ok("Titel " + a, titel(a), b); ok("Titel zweimal " + a, titel(titel(a)), titel(a))
    ok("Suchtext", seo({"description": "Schönes Kissen. Mit Füllung aus Watte."}), "Schönes Kissen. Bezug ohne Innenkissen.")
    ok("nach dem Schreiben still", urteil(P(titel("Nordisches Kissen"), text(f), 190)), "")
    print("KISSEN-FÜLLUNG Selbsttest:", "OK" if not F else "FEHLER\n  " + "\n  ".join(F)); return 1 if F else 0


def bestand(gql):
    """Aus dem Tagesexport (die Shopify-Suche findet «Sofakissen» unter *kissen* nicht); ohne Export aus der Suche."""
    kat, ids = "/tmp/anschluss_katalog.jsonl", {}
    if os.path.exists(kat):
        for l in open(kat, encoding="utf-8"):
            if "issen" in l:
                d = json.loads(l); ids[d["id"]] = d["title"]
    c = None
    while True:
        r = gql("query($c:String){products(first:250,after:$c,sortKey:CREATED_AT,reverse:true,query:\"status:active title:*kissen*\"){pageInfo{hasNextPage endCursor} nodes{id title}}}", {"c": c})["products"]
        ids.update({n["id"]: n["title"] for n in r["nodes"]})
        if not r["pageInfo"]["hasNextPage"]: break
        c = r["pageInfo"]["endCursor"]
    ids = [i for i, t in ids.items() if re.search("kissen", t, re.I) and not KEIN.search(t)]
    if len(ids) < 300: raise RuntimeError(f"nur {len(ids)} Kissen gefunden — Suche kaputt?")
    for i in range(0, len(ids), 20):
        yield from (p for p in gql(FRAGE, {"i": ids[i:i + 20]})["nodes"] if p and p["status"] == "ACTIVE" and not any(t.endswith("-nicht-live") for t in p["tags"]))


def main():
    from kaufwille_zeile import gql
    scharf, n, gesehen = os.environ.get("SCHARF") == "1", {"falsch": 0, "schweigt": 0, "geschrieben": 0, "Fehler": 0}, 0
    NEU = {}
    f = os.path.join(HIER, "data", "kissen_titel.json")
    if os.path.exists(f): NEU = json.load(open(f, encoding="utf-8"))                       # von Hand geprüfte Titel
    schloss = None
    for p in bestand(gql):
        gesehen += 1; u = urteil(p)
        if u and scharf:                                                                       # erst jetzt das Textschloss nehmen (Lesen dauert eine Minute) und den Artikel frisch lesen
            if schloss is None:
                schloss = open("/tmp/lock_produkttext.lock", "w"); fcntl.flock(schloss, fcntl.LOCK_EX)
            p = gql(FRAGE, {"i": [p["id"]]})["nodes"][0]; u = urteil(p) if p and p["status"] == "ACTIVE" else ""
        if not u: continue
        n[u] += 1; i = p["id"].split("/")[-1]; t = NEU.get(i) or titel(p["title"])
        soll = {"title": t, "descriptionHtml": text(p["descriptionHtml"]), "seo": {"title": seo_titel(t) if t != p["title"] and len(t) <= 55 else p["seo"]["title"], "description": seo(p["seo"], p["title"], t)}}
        print(f"  {u:8} {i} {max(gewichte(p))} g | {p['title']} ⇒ {t}")
        if "--lang" in sys.argv: print("     vorher:", eigen(p["descriptionHtml"])[:420], "\n     nachher:", eigen(soll["descriptionHtml"])[:420], "\n     Suche:", soll["seo"]["description"])
        if not scharf: continue
        with open(SICHER, "a", encoding="utf-8") as fh: fh.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "vorher": {k: p[k] for k in ("id", "title", "descriptionHtml", "seo")}}, ensure_ascii=False) + "\n")
        r = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": {"id": p["id"], **soll}})["productUpdate"]["userErrors"]
        q = gql(FRAGE, {"i": [p["id"]]})["nodes"][0]; ok = not r and q["title"] == t and not urteil(q)
        n["geschrieben" if ok else "Fehler"] += 1
        if not ok: print("     ⚠️", r or "Rücklesen: noch ein Versprechen im Text")
    print(f"KISSEN-FÜLLUNG: {gesehen} Kissen geprüft · {n['falsch']} versprechen Füllung, {n['schweigt']} schweigen" + (f" · {n['geschrieben']} berichtigt, {n['Fehler']} Fehler" if scharf else " (Probelauf)"))
    if scharf and not n["Fehler"]: print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: KISSEN-FÜLLUNG")
    return 1 if n["Fehler"] else 0 if scharf or not n["falsch"] + n["schweigt"] else 2


def zurueck(ids):
    from kaufwille_zeile import gql
    alt = {}
    for l in open(SICHER, encoding="utf-8"):
        v = json.loads(l)["vorher"]; alt.setdefault(v["id"].split("/")[-1], v)
    for i in ids: print(i, gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": alt[i]})["productUpdate"]["userErrors"] or "zurück" if i in alt else "keine Sicherung")


if __name__ == "__main__":
    if "--selbsttest" in sys.argv: sys.exit(selbsttest())
    if "--zurueck" in sys.argv:
        schloss = open("/tmp/lock_produkttext.lock", "w"); fcntl.flock(schloss, fcntl.LOCK_EX)
    if "--zurueck" in sys.argv: zurueck(sys.argv[sys.argv.index("--zurueck") + 1].split(","))
    else: sys.exit(main())
