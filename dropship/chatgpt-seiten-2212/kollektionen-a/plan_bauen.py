#!/usr/bin/env python3
"""Baut plan.json aus den Kontaktbogen-Nummern (Nummer = n-tes aktives Produkt im Export vom 22.12. ~11:30 UTC). Aufruf: plan_bauen.py <ordner mit *.voll.json>. Einmalig benutzt; der Lockenstab-Satz (16805108416903) wurde danach direkt in plan.json ergänzt. Nicht erneut starten."""
import json, os, sys
K = sys.argv[1]; D = os.path.dirname(os.path.abspath(__file__))
a = lambda h: [p for p in json.load(open(f"{K}/{h}.voll.json"))["nodes"] if p["status"] == "ACTIVE"]
def ids(h, nr):
    assert len(nr) == len(set(nr)), (h, "doppelt"); l = a(h); return [l[i - 1]["id"].split("/")[-1] for i in nr]
front = {
 "pc-gaming": [1, 2, 5, 17, 3, 12, 4, 6, 14, 10, 102, 11, 7, 97, 15, 13, 19, 47],
 "kochutensilien-sets": [5, 8, 2, 4, 23, 6, 9, 14, 10, 7, 56, 71, 62, 66, 45, 21, 12, 49, 25, 47, 11, 32, 3, 1],
 "make-up-sets": [3, 1, 9, 2, 11, 64, 16, 15, 44, 7, 67, 12, 43, 35, 57, 75, 39, 26],
 "nachtwaesche-pyjamas": [7, 1, 5, 14, 4, 3, 38, 34, 27, 6, 28, 15, 19, 16, 22, 39, 20, 12, 10, 2, 9],
 "sets-bundles": [1, 73, 40, 48, 138, 7, 18, 8, 111, 120, 45, 50, 35, 20, 108, 85, 39, 30, 118, 42, 41, 52, 22, 17],
 "geschenke-unter-50-franken": [2, 1, 4, 28, 10, 42, 22, 16, 30, 46, 44, 21, 47, 40, 62, 53, 66, 50, 26, 61, 41, 43, 9, 12],
 "wandbilder-wanddeko": [34, 101, 57, 1, 39, 60, 99, 31, 13, 4, 29, 98, 17, 47, 77, 3, 28, 15, 68, 88, 82, 92, 19, 44],
 "halloween": [77, 90, 93, 89, 94, 86, 72, 79, 96, 81, 88, 69, 67, 74, 97, 80, 68, 92, 84, 78, 76, 71, 73, 83, 91, 75, 65, 95, 85, 63, 57, 60, 58, 64, 66, 61, 62, 6, 10, 16, 17, 5, 22, 23, 109, 110, 111, 112]}
hinten = {"pc-gaming": [8, 9], "wandbilder-wanddeko": [2, 6, 8, 9, 11, 23, 79, 51, 61], "nachtwaesche-pyjamas": [21, 8, 17, 18],
 "halloween": [25, 13, 18, 20, 107, 103, 108, 28, 31, 32, 33, 35, 39]}
veto = {"geschenke-unter-50-franken": {5: "Karo-/Monogrammmuster nahe an Luxusmarken (Bild 6), Werbetext «NEW COLLECTION» im Bild", 8: "Titel «Heiztasse», Bilder zeigen eine Kaffeemaschine",
   11: "Hülle ohne Stofftiere, Bild zeigt gefüllten Sessel – als Geschenk missverständlich", 15: "Bausatz ohne Batterien, kein fertiges Geschenk", 23: "Krokodilleder (Artenschutz ungeklärt)",
   35: "Titel «Displaytisch», Bilder zeigen ein Wandregal", 37: "Stoff als Meterware, Titel klingt nach Teddybär"},
 "sets-bundles": {6: "Tennisrucksack, kein Geschenk-Set", 24: "Titel «Salzbeutel», Bilder zeigen Klebeband-Rollen", 29: "Titel «Gewürz-Set», Bilder zeigen eine Bratenspritze", 90: "Zangen-Set, kein Geschenk-Set"}}
plan = {"front": {h: ids(h, n) for h, n in front.items()}, "hinten": {h: ids(h, n) for h, n in hinten.items()}}
k = json.load(open(f"{K}/kos.voll.json"))["nodes"]
n = [5, 84, 9, 25, 6, 47, 96, 90, 19, 80, 83, 22, 10, 57, 12, 102, 77, 56, 45, 75, 86, 20, 109, 82, 67, 31, 1, 91, 107, 66, 68, 7, 33, 11, 112, 49]
plan["front"]["kostueme-ch-lager"] = [k[i - 1]["id"].split("/")[-1] for i in n]
F = '<p>{}</p>'
plan["texte"] = {
 "halloween": {
  "de": [["Gruselig gut: Kostüme, Masken, Deko, Kürbis-Lichter und Party-Zubehör für Halloween, vieles ab Schweizer Lager. Das genaue Lieferdatum steht auf jeder Produktseite.", "Kostüme, Masken und Deko für Halloween am 31. Oktober. Viele Kostüme passen auch zur Fasnacht oder zur Motto-Party, vieles kommt ab Schweizer Lager. Das voraussichtliche Lieferdatum steht auf jeder Produktseite."]],
  "fr": [["Délicieusement effrayant : costumes, masques, déco, lumières citrouille et accessoires de fête pour Halloween, beaucoup depuis l’entrepôt suisse. La date de livraison exacte figure sur chaque page produit.", "Costumes, masques et déco pour Halloween, le 31 octobre. Beaucoup de costumes conviennent aussi au carnaval ou à une soirée à thème, et une grande partie est expédiée depuis l’entrepôt suisse. La date de livraison prévue figure sur chaque page produit."]],
  "it": [["Paurosamente belli: costumi, maschere, decorazioni, luci a forma di zucca e accessori per feste di Halloween, molti dal magazzino in Svizzera. La data di consegna esatta è indicata su ogni pagina prodotto.", "Costumi, maschere e decorazioni per Halloween, il 31 ottobre. Molti costumi vanno bene anche per il carnevale o per una festa a tema e molti articoli partono dal magazzino in Svizzera. La data di consegna prevista è indicata su ogni pagina prodotto."]]},
 "kostueme-ch-lager": {
  "de": [["Perfekt, wenn die Fasnacht (ab 11.11.), ein Maskenball oder die Motto-Party vor der Tür steht.", "Passend für Fasnacht, Maskenball und Motto-Party."]],
  "fr": [["Idéal quand le carnaval (dès le 11.11.), un bal masqué ou une soirée à thème approche.", "Pour le carnaval, un bal masqué ou une soirée à thème."]],
  "it": [["Perfetti quando il carnevale (dall'11.11.), un ballo in maschera o una festa a tema sono alle porte.", "Per il carnevale, un ballo in maschera o una festa a tema."]]},
 "geschenke-unter-50-franken": {
  "de": [['<!--lx-vor-weihnachten--><p><strong>🎁 Muss es vor Weihnachten da sein?</strong> <a href="/collections/spielzeug-vor-weihnachten">Spielzeug ab Schweizer Lager</a> kommt meist in 2–3 Werktagen. Viele andere Artikel kommen im Direktversand (10–20 Werktage).</p>',
    '<p><strong>🎁 Geschenk in letzter Minute?</strong> Die <a href="/products/luxestyle-gutschein">digitale Geschenkkarte</a> (CHF 25, 50 oder 100) kommt sofort per E-Mail. Die meisten anderen Artikel kommen im Direktversand (10–20 Werktage).</p>']],
  "fr": [['<!--lx-vor-weihnachten--><p><strong>🎁 Ça doit arriver avant Noël ?</strong> Les <a href="/fr/collections/spielzeug-vor-weihnachten">jouets depuis l’entrepôt suisse</a> arrivent généralement en 2–3 jours ouvrables. Beaucoup d’autres articles sont livrés en expédition directe (10–20 jours ouvrables).</p>',
    '<p><strong>🎁 Un cadeau de dernière minute ?</strong> La <a href="/fr/products/luxestyle-gutschein">carte cadeau numérique</a> (CHF 25, 50 ou 100) arrive tout de suite par e-mail. La plupart des autres articles sont livrés en expédition directe (10–20 jours ouvrables).</p>']],
  "it": [['<!--lx-vor-weihnachten--><p><strong>🎁 Deve arrivare prima di Natale?</strong> <a href="/collections/spielzeug-vor-weihnachten">I giocattoli dal magazzino in Svizzera</a> arrivano di solito in 2–3 giorni lavorativi. Molti altri articoli arrivano con spedizione diretta (10–20 giorni lavorativi).</p>',
    '<p><strong>🎁 Un regalo dell\'ultimo minuto?</strong> La <a href="/products/luxestyle-gutschein">carta regalo digitale</a> (CHF 25, 50 o 100) arriva subito via e-mail. La maggior parte degli altri articoli arriva con spedizione diretta (10–20 giorni lavorativi).</p>']]}}
def titel(alt, neu): return [["title", alt, neu], ["seo.title", alt + " | LuxeStyle CH", neu], ["seo.description", alt, neu]]
plan["produkte"] = {
 "15454048878977": titel("Weiches Seidengewebtes Nachthemd", "Langes Nachthemd mit V-Ausschnitt und Glockenärmeln") + [["descriptionHtml", "<strong>Material:</strong> Seide</li>", "<strong>Material:</strong> Milchfaser, Mesh</li>"]],
 "15453896147329": titel("Einheitsweisse Bademantel", "Einfarbiger Bademantel aus Baumwolle"),
 "16788377338247": titel("Mini-Beamer mit -Unterstützung, 20–80 Zoll", "Mini-Beamer mit HDMI und USB, 20–80 Zoll")[:2],
 "16778308157831": [[f, "Zum Muttertag schenkst du mit dieser ewigen Rose eine haltbare Deko fürs Zuhause.", "Mit dieser ewigen Rose verschenkst du eine haltbare Deko fürs Zuhause."] for f in ("descriptionHtml", "seo.description")]}
plan["tags_weg"] = {"15453728932225": ["kat-nachtwaesche"]}
for h, v in veto.items():
    for i in v:
        plan["tags_weg"][ids(h, [i])[0]] = ["geschenkwelt-unter50", "geschenkwelt-sets", "geschenkwelt-alle"]
json.dump(plan, open(os.path.join(D, "plan.json"), "w"), ensure_ascii=False, indent=1)
R = os.path.join(D, "..", "..", "..", "data"); vf = os.path.join(R, "geschenk_veto.json"); d = json.load(open(vf)); da = {x["id"] for x in d["veto"]}
for h, v in veto.items():
    for i, g in v.items():
        p = a(h)[i - 1]
        if p["id"] not in da: d["veto"].append({"id": p["id"], "handle": p["handle"], "titel": p["title"], "grund": g, "datum": "2026-12-22"})
open(vf, "w").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
json.dump({"_zweck": "Von Hand am Kontaktbogen gewählte erste Plätze je Geschenkwelt (geschenk_unterwelten.py: stehen vor der automatischen Reihe, nur solange die Regel sie noch wählt). 22.12.2026, dropship/chatgpt-seiten-2212/kollektionen-a.",
  "sets": ["gid://shopify/Product/" + x for x in plan["front"]["sets-bundles"]], "unter50": ["gid://shopify/Product/" + x for x in plan["front"]["geschenke-unter-50-franken"]]}, open(os.path.join(R, "geschenk_fest.json"), "w"), ensure_ascii=False, indent=1)
