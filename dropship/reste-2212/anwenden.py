#!/usr/bin/env python3
"""Einmal-Berichtigung «Reste» (22.12.2026). Jede Ersetzung muss genau einmal passen, sonst bleibt das Produkt unberührt.
  python3 anwenden.py              Trockenlauf
  SCHARF=1 python3 anwenden.py     schreibt und liest zurück (Sicherung: sicherung.jsonl, wird nie überschrieben)
  SCHARF=1 python3 anwenden.py --zurueck"""
import json, os, sys, time, datetime as dt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "automation"))
from seo_autopilot import gql
SCHARF = os.environ.get("SCHARF") == "1"
SICH, LOG = os.path.join(H, "sicherung.jsonl"), os.path.join(H, "ledger.tsv")

M = lambda alt, neu: ("<strong>Material:</strong> %s</li>" % alt, "<strong>Material:</strong> %s</li>" % neu)
WEG = lambda feld, wert: ("<li>\n<strong>%s:</strong> %s</li>\n" % (feld, wert), "")
TEXT = {
    "15452678783361": [M("Stein", "Keramik")], "15452676194689": [M("Stein", "Keramik")],
    "15498833527169": [M("Leder", "PVC")],
    "15497471689089": [M("Metall", "Gehäuse aus PC (Kunststoff), Leiter aus Phosphorkupfer")],
    "15452677472641": [M("Kunststoff", "Kunststoff, teilweise Kupfer")],
    "16742373785991": [WEG("Material", "Leder")], "15450214924673": [WEG("Material", "Carbon")],
    "15450301628801": [WEG("Material", "Leder")], "15452677767553": [WEG("Material", "Kunststoff")],
    "16613794120071": [WEG("Material", "Metall")], "16656662233479": [WEG("Fassungsvermögen", "20–35 l")],
    "16820415955335": [("\n<p>Gratis-Versand in der Schweiz ab CHF 50 · <strong>–10 % mit Code WELCOME10</strong></p>", "")],
    "15453745054081": [('<a href="/blogs/ratgeber/herren-hemden-richtig-kombinieren-business-bis-casual">Herren-Hemden richtig kombinieren: Business bis Casual</a>',
                        '<a href="/blogs/ratgeber/herren-basics-die-wichtigsten-kleidungsstucke-im-schrank">Herren-Basics: die wichtigsten Kleidungsstücke im Schrank</a>')],
    "15500160991617": [("Gehäuse in Roségold, Silber oder Ausführung Chang", "Gehäuse in Roségold, Silber oder Schwarz")],
    "15500285378945": [("Galvanisch beschichtet oder gebürstet; «Edel-Galvanik» ist das hohe Modell", "Glänzend galvanisiert oder gebürstet; dazu ein hohes Modell in Glänzend")],
    "15500076253569": [("Form «Olecranon» (Schnabel) in vier Grössen", "Form «Schnabel» in vier Grössen")],
    "15485423747457": [("Zwei Grössen: 12 oz oder 20 oz", "Zwei Grössen: 12 oz (ca. 355 ml) oder 20 oz (ca. 590 ml)")],
}
# Produkt: {alter Optionsname: (neuer Name, {alter Wert: neuer Wert})}
OPT = {
    "15501879148929": {"Grösse": ("Qualität", {"Slightly With Cotton": "Mit leichten Einschlüssen", "No Cotton": "Ohne Einschlüsse"}),
                       "Farbe": ("Perlengrösse", {"10MM Jinba Upgrade Glück": "10 mm", "8MM Jinba Upgrade Glück": "8 mm"})},
    "15500160991617": {"Farbe": ("Farbe", {"Roségold Hülle": "Roségold", "PNP Silber Gehäuse": "Silber", "Chang Hülle": "Schwarz"})},
    "15501882458497": {"Grösse": ("Grösse", {"0 × 50 mit Rahmen": "40 × 50 mit Rahmen"})},
    "15500285378945": {"Modell": ("Modell", {"Galvanik": "Glänzend", "Edel-Galvanik": "Glänzend, hohes Modell"})},
    "15500076253569": {"Ausführung": ("Ausführung", {f"Olecranon {g}": f"Schnabel {g}" for g in ("Winzig", "Klein", "Mittel", "Gross")})},
    "15500891685249": {"Modell": ("Modell", {"Jane Unterstützung": "2 Schwämme und Wollhaube"})},
    "15485423747457": {"Inhalt": ("Inhalt", {"12oz": "12 oz (ca. 355 ml)", "20oz": "20 oz (ca. 590 ml)"})},
}
TITEL = {"16656662233479": ("Velorucksack aus Polyester mit Reflektoren, 20–35 Liter", "Velorucksack aus Polyester mit Reflektoren, Schwarz oder Grau")}
FR = {
 "15452919366017": {
  "title": "Collier avec pendentif carré façon perle baroque et petits bras",
  "body_html": "<p>Deux petits bras entourent un pendentif irrégulier et anguleux à la surface chatoyante.</p><h3>En un coup d’œil</h3><ul>\n<li>Pendentif carré façon perle baroque</li>\n<li>Doré ou argenté</li>\n<li>Détail : motif d’étreinte</li>\n<li>Fine chaîne en métal</li>\n<li>Poids d’environ 6 à 7 g selon la version</li>\n</ul><p>À porter dans l’encolure d’un chemisier ou sur un col roulé lisse.</p><p><a href=\"/fr/collections/halsketten-alle\">Voir les colliers et pendentifs</a></p>",
  "meta_title": "Collier pendentif carré façon perle baroque | LuxeStyle",
  "meta_description": "Collier à pendentif carré façon perle baroque entouré de deux petits bras, doré ou argenté. Chez LuxeStyle, boutique suisse."},
 "15496271495553": {
  "title": "Coussin d’assise et coussin lombaire pour chaise de bureau, 2 pièces",
  "body_html": "<p>Un coussin pour l’assise en bas, un autre pour le dos en haut : les deux se placent sur ta chaise.</p><h3>En un coup d’œil</h3><ul>\n<li>2 pièces : coussin d’assise et coussin de dos</li>\n<li>Flanelle ou mesh</li>\n<li>Nombreux coloris, par exemple noir, bleu saphir, gris ou rose</li>\n</ul><p>Pour le télétravail, le bureau ou les longs trajets en voiture.</p>",
  "meta_title": "Coussin d’assise et de dos pour chaise de bureau | LuxeStyle",
  "meta_description": "Lot de coussin d’assise et de dos pour le bureau, en flanelle ou en mesh. Chez LuxeStyle, boutique suisse."},
}
ALLE = sorted(set(TEXT) | set(OPT) | set(TITEL) | set(FR))
G = lambda i: "gid://shopify/Product/" + i
Q = """query($i:ID!){node(id:$i){... on Product{id handle title status descriptionHtml seo{title description} options{id name optionValues{id name}}
 variants(first:100){nodes{id sku price inventoryPolicy selectedOptions{name value}}} media(first:30){nodes{... on MediaImage{id alt}}}
 translations(locale:"fr"){key value outdated}}}}"""
lesen = lambda i: gql(Q, {"i": G(i)})["node"]


def fest(n):
    return (n["handle"], n["status"], [(v["id"], v["sku"], v["price"], v["inventoryPolicy"]) for v in n["variants"]["nodes"]])


def fehler(r, k):
    e = r[k]["userErrors"]
    if e: raise RuntimeError(f"{k}: {e}")


def schreibe(i, titel, html):
    p = {"id": G(i)}
    if titel is not None: p["title"] = titel
    if html is not None: p["descriptionHtml"] = html
    fehler(gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": p}), "productUpdate")


def optionen(i, n, plan):
    for o in n["options"]:
        if o["name"] not in plan: continue
        name, werte = plan[o["name"]]
        upd = [{"id": v["id"], "name": werte[v["name"]]} for v in o["optionValues"] if v["name"] in werte]
        fehler(gql("""mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){userErrors{message}}}""",
                   {"p": G(i), "o": {"id": o["id"], "name": name}, "v": upd}), "productOptionUpdate")


def alts(n, alt, neu):
    f = [{"id": m["id"], "alt": m["alt"].replace(alt, neu)} for m in n["media"]["nodes"] if m.get("id") and alt in (m.get("alt") or "")]
    if f: fehler(gql("mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{message}}}", {"f": f}), "fileUpdate")


def fr(i, werte):
    d = gql("query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}", {"i": G(i)})
    dg = {c["key"]: c["digest"] for c in d["translatableResource"]["translatableContent"]}
    t = [{"locale": "fr", "key": k, "value": v, "translatableContentDigest": dg[k]} for k, v in werte.items() if k in dg]
    fehler(gql("mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}", {"i": G(i), "t": t}), "translationsRegister")


def gesichert():
    return {j["id"].split("/")[-1]: j for j in map(json.loads, open(SICH, encoding="utf-8"))} if os.path.exists(SICH) else {}


def zurueck():
    for i, a in gesichert().items():
        n = lesen(i); print(i, a["title"][:50])
        if not SCHARF: continue
        if i in TITEL or i in TEXT: schreibe(i, a["title"] if i in TITEL else None, a["descriptionHtml"] if i in TEXT else None)
        if i in OPT:
            alt = {o["id"]: o for o in a["options"]}
            optionen(i, n, {o["name"]: (alt[o["id"]]["name"], {v["name"]: w["name"] for v in o["optionValues"] for w in alt[o["id"]]["optionValues"] if w["id"] == v["id"]}) for o in n["options"]})
        if i in TITEL: alts(n, TITEL[i][1], TITEL[i][0])
        if i in FR: fr(i, {t["key"]: t["value"] for t in a["translations"]})


def main():
    if "--zurueck" in sys.argv: return zurueck()
    schon, ok, nein = gesichert(), 0, []
    for i in ALLE:
        n = lesen(i)
        html, neu = n["descriptionHtml"], n["descriptionHtml"]
        grund = []
        for a, b in TEXT.get(i, []):
            if neu.count(a) != 1: grund.append(f"Stelle {neu.count(a)}× statt 1×: {a[:60]!r}")
            neu = neu.replace(a, b)
        for name, (_, werte) in OPT.get(i, {}).items():
            o = next((o for o in n["options"] if o["name"] == name), None)
            if not o or not set(werte) <= {v["name"] for v in o["optionValues"]}: grund.append(f"Option {name} passt nicht")
        if i in TITEL and n["title"] != TITEL[i][0]: grund.append("Titel anders")
        if n["status"] != "ACTIVE": grund.append(n["status"])
        if grund: nein.append((i, grund)); continue
        print(i, n["title"][:55], "| Text" if neu != html else "", "| Optionen" if i in OPT else "", "| Titel" if i in TITEL else "", "| FR" if i in FR else "")
        if not SCHARF: ok += 1; continue
        if i not in schon:
            with open(SICH, "a", encoding="utf-8") as f: f.write(json.dumps({"zeit": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **n}, ensure_ascii=False) + "\n")
        vorher = fest(n)
        titel = TITEL[i][1] if i in TITEL else None
        if neu != html or titel: schreibe(i, titel, neu if neu != html else None)
        if i in OPT: optionen(i, n, OPT[i])
        if titel: alts(n, TITEL[i][0], titel)
        if i in FR: fr(i, FR[i])
        time.sleep(1)
        z = lesen(i); pr = []
        if fest(z) != vorher: pr.append("Handle/Status/SKU/Preis verändert")
        if neu != html and z["descriptionHtml"] != neu: pr.append("Text abweichend")
        if titel and z["title"] != titel: pr.append("Titel abweichend")
        for name, (nn, werte) in OPT.get(i, {}).items():
            o = next((o for o in z["options"] if o["name"] == nn), None)
            if not o or not set(werte.values()) <= {v["name"] for v in o["optionValues"]}: pr.append(f"Option {nn} abweichend")
        if i in FR:
            t = {x["key"]: x for x in z["translations"]}
            pr += [f"FR {k}" for k, v in FR[i].items() if k not in t or t[k]["value"] != v or t[k]["outdated"]]
        with open(LOG, "a", encoding="utf-8") as f: f.write(f"{i}\t{'ok' if not pr else '; '.join(pr)}\t{z['title']}\n")
        if pr: print("   PRÜFEN:", pr)
        else: ok += 1
    print(f"{'geschrieben+zurückgelesen' if SCHARF else 'würde'}: {ok}/{len(ALLE)} · übersprungen: {nein}")


main()
