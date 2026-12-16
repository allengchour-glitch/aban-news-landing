#!/usr/bin/env python3
"""seiten1_produktpruefung_1612.py — Kundinnen-Prüfung von 8 meistbesuchten Produktseiten (16.12.2026, Auftrag «seiten1»).

Chirurgische Korrekturen, jede nur mit Beleg (CJ-Datenblatt product/query bzw. Bild der Variante):
  rizinus   SEO-Text «aus Baumwolle … waschbar» (CJ: nur «Cloth») → Stoff; Gewicht = Produktgewicht 27–150 g (DE+FR)
  blush     «sechs Farbtöne» bei 5 Varianten; Floskeln («passt sich jedem Hautton an», «verbessert sichtbar»); Variantennamen
            Kauderwelsch/ß («Froströse», «Honigsüßtee»)
  strumpf   Grössentabelle (300 g gross fehlte), «Stk.»-Hinweis passte nicht zur Option «Menge», «Höhe 7 cm» = Bundhöhe,
            google gender unisex → female (DE+FR)
  drohne    Titel/Text versprachen «4K Dual-Kamera» für alle, 720p-/4K-Varianten haben keine; Variantennamen; Lieferumfang
  led       «quadratisch = aufladbar» (Variantenbild: «Plug-in», nur Holzsockel «Charging»); Stromversorgung «Batterie/Akku»;
            Sets 1–11 ohne Inhalt benannt (Variantenbilder: Kristallkugel Mond/Galaxie/Saturn/Sonnensystem bzw. Sternenprojektor);
            1 Bild ohne Alt-Text (DE+FR inkl. Optionswerte)
  halter    «zuverlässig» / «ohne sich Sorgen … machen zu müssen» → Spritzwasser, nicht untertauchen (wie FR); Farbnamen
  shirt     google gender female → unisex; fremder Ratgeber-Link «Reise-Gadgets» entfernt (Editor-Block unberührt)
Sicherung vorher: dropship/_produktseiten_vor_1612/<handle>.json.   python3 automation/seiten1_produktpruefung_1612.py [--schreiben]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql  # noqa: E402

SCHREIBEN = "--schreiben" in sys.argv
SICH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dropship", "_produktseiten_vor_1612")

Q = '''query($h:String!){productByHandle(handle:$h){id title descriptionHtml seo{title description}
 options{id name optionValues{id name}} media(first:30){nodes{id ... on MediaImage{image{altText}}}}}}'''


def live(h):
    return gql(Q, {"h": h})["productByHandle"]


def ersetze(text, paare, wo):
    for alt, neu in paare:
        n = text.count(alt)
        if n != 1:
            raise SystemExit(f"ABBRUCH {wo}: Ausschnitt {n}× statt 1× gefunden: {alt[:70]!r}")
        text = text.replace(alt, neu)
    return text


def fr_lesen(rid):
    d = gql('''query($id:ID!){translatableResource(resourceId:$id){translatableContent{key value digest}
      translations(locale:"fr"){key value outdated}}}''', {"id": rid})["translatableResource"]
    return {c["key"]: c for c in d["translatableContent"]}, {t["key"]: t for t in d["translations"]}


def fr_setzen(rid, werte):
    """werte: {key: neuer FR-Wert oder None (= bestehenden FR-Wert mit frischem Digest neu registrieren)}"""
    inhalt, fr = fr_lesen(rid)
    tr = []
    for k, v in werte.items():
        if k not in inhalt:
            raise SystemExit(f"ABBRUCH FR {rid}: Schlüssel {k} nicht übersetzbar")
        if v is None:
            if k not in fr:
                continue
            v = fr[k]["value"]
        tr.append({"locale": "fr", "key": k, "value": v, "translatableContentDigest": inhalt[k]["digest"]})
    if not tr:
        return
    print(f"  FR {rid.split('/')[-1]}: {[t['key'] for t in tr]}")
    if SCHREIBEN:
        r = gql('''mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){
          userErrors{field message}}}''', {"id": rid, "t": tr})
        e = r["translationsRegister"]["userErrors"]
        if e:
            raise SystemExit(f"FR-Fehler {rid}: {e}")


def produkt(pid, **felder):
    print(f"  productUpdate {pid.split('/')[-1]}: {list(felder)}")
    if SCHREIBEN:
        r = gql('''mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}''',
                {"p": {"id": pid, **felder}})
        if r["productUpdate"]["userErrors"]:
            raise SystemExit(f"Fehler {pid}: {r['productUpdate']['userErrors']}")


def optionswerte(p, optname, mapping):
    o = next(o for o in p["options"] if o["name"] == optname)
    upd = []
    for v in o["optionValues"]:
        if v["name"] in mapping:
            upd.append({"id": v["id"], "name": mapping[v["name"]]})
    fehlt = set(mapping) - {v["name"] for v in o["optionValues"]}
    if fehlt:
        raise SystemExit(f"ABBRUCH Optionswerte fehlen: {fehlt}")
    neu = [mapping.get(v["name"], v["name"]) for v in o["optionValues"]]
    if len(set(neu)) != len(neu):
        raise SystemExit("ABBRUCH: neue Optionswerte nicht eindeutig")
    print(f"  Optionswerte {optname}: {len(upd)} umbenannt")
    if SCHREIBEN:
        r = gql('''mutation($pid:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){
          productOptionUpdate(productId:$pid,option:$o,optionValuesToUpdate:$v){userErrors{field message}}}''',
                {"pid": p["id"], "o": {"id": o["id"]}, "v": upd})
        if r["productOptionUpdate"]["userErrors"]:
            raise SystemExit(f"Optionsfehler: {r['productOptionUpdate']['userErrors']}")
    return {u["id"]: u["name"] for u in upd}


def metafeld(pid, ns, key, wert):
    print(f"  metafield {ns}.{key} = {wert}")
    if SCHREIBEN:
        r = gql('''mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{field message}}}''',
                {"m": [{"ownerId": pid, "namespace": ns, "key": key, "type": "single_line_text_field", "value": wert}]})
        if r["metafieldsSet"]["userErrors"]:
            raise SystemExit(f"Metafeld-Fehler: {r['metafieldsSet']['userErrors']}")


def sicherung_da(h):
    if not os.path.exists(os.path.join(SICH, h + ".json")):
        raise SystemExit(f"ABBRUCH: keine Sicherung für {h}")


# ---------------------------------------------------------------- Rizinusöl-Wickel
def rizinus():
    h = "rizinusol-wickel-wiederverwendbar-bauch-nacken"; sicherung_da(h); p = live(h); print(h)
    body = ersetze(p["descriptionHtml"], [("ca. 95–170 g (je nach Ausführung)", "ca. 27–150 g (je nach Ausführung)")], h)
    produkt(p["id"], descriptionHtml=body, seo={"title": p["seo"]["title"], "description":
            "Rizinusöl-Wickel aus Stoff für Bauch oder Nacken: wiederverwendbar, mit Knöpfen, Klett oder Gummiband, "
            "auch als Set. Versand in der Schweiz ab CHF 4.90, gratis ab CHF 50."})
    inhalt, fr = fr_lesen(p["id"])
    frb = ersetze(fr["body_html"]["value"], [("env. 95–170 g (selon le modèle)", "env. 27–150 g (selon le modèle)")], h + " FR")
    fr_setzen(p["id"], {"body_html": frb, "meta_description": None})


# ---------------------------------------------------------------- Blush
BLUSH_TEXT = ('<!-- ls-var-v1 --><p>Der Flower Knows Unicorn Relief Puder-Blush ist ein gepresstes Rouge mit Relief-Prägung. '
    'Die feine Textur lässt sich gut auftragen und verblenden und gibt deinen Wangen einen frischen Farbton. Du wählst aus '
    'fünf Farbtönen, von hellem Perlton bis zu Pfirsich- und Rosatönen. Das Döschen misst 72 × 60 × 21 mm und passt in jede '
    'Handtasche.</p><h3>Das zeichnet es aus</h3><ul>\n<li>Gepresster Puder-Blush mit Relief-Prägung</li>\n'
    '<li>Fünf Farbtöne: Schneeperle, Kirschblüte, Honigtee, Halbreifer Pfirsich, Frostrose</li>\n'
    '<li>Kompakt: 72 × 60 × 21 mm</li>\n<li>Lieferumfang: 1 Puderdose</li>\n</ul>\n')


def blush():
    h = "flower-knows-unicorn-relief-puder-blush-203584"; sicherung_da(h); p = live(h); print(h)
    alt = p["descriptionHtml"]
    i = alt.index('<div style="background:#f7faf7')          # Vertrauensbox und alles danach bleibt
    if not alt.startswith("<!-- ls-var-v1 --><p>Der Flower Knows"):
        raise SystemExit("ABBRUCH blush: Text hat sich seit der Sicherung geändert")
    produkt(p["id"], descriptionHtml=BLUSH_TEXT + alt[i:])
    optionswerte(p, "Farbe", {"Schneefrostperle": "Schneeperle", "Kirschblütenallee": "Kirschblüte",
                              "Honigsüßtee": "Honigtee", "Halbreifpfirsich": "Halbreifer Pfirsich", "Froströse": "Frostrose"})


# ---------------------------------------------------------------- Thermo-Strumpfhose
TH = 'style="text-align:left;font-weight:600;padding:6px 10px 6px 0;border-bottom:1px solid #ece7de;vertical-align:top;"'
TD = 'style="padding:6px 0;border-bottom:1px solid #ece7de;"'


def tabelle(kopf, zeilen):
    t = '<table style="border-collapse:collapse;width:100%;font-size:14px;line-height:1.45;margin:6px 0 10px;"><tr>'
    t += "".join(f"<th {TH}>{k}</th>" for k in kopf) + "</tr>"
    for z in zeilen:
        t += "<tr>" + "".join(f"<td {TD}>{x}</td>" for x in z) + "</tr>"
    return t + "</table>"


STR_DE_ALT = ('<h4>Grösse</h4><p>Die Normalgrösse passt für 40 bis 70 kg und ist für Körpergrössen von 155 bis 175 cm gedacht. '
              'Die grosse Grösse gibt es in 80 g für 60 bis 90 kg und in 220 g für 60 bis 100 kg.</p><h4>Auswahl</h4><p>Die Auswahl '
              'kombiniert Farbe (Schwarz, Kaffeebraun, Grau), Fussform (mit Füssen oder mit Fusssteg) und Stärke in einer Zeile. Neben '
              'einzelnen Strumpfhosen gibt es Sets mit 2, 3 oder 5 Stück – die Stückzahl steht in der Auswahl vorne, zum Beispiel «3 Stk.».</p>')
STR_DE_NEU = ('<h4>Grössentabelle</h4>' + tabelle(["Stärke", "Normalgrösse", "Grosse Grösse («· gross»)"], [
    ["80 g ohne Fleece", "40–70 kg", "60–90 kg"], ["220 g Fleece", "40–70 kg", "60–100 kg"],
    ["300 g dickes Fleece", "40–70 kg", "60–100 kg"]]) +
    '<p>Die Normalgrösse ist laut Lieferant für Körpergrössen von 155 bis 175 cm gedacht. Für die grosse Grösse nennt der '
    'Lieferant nur den Gewichtsbereich.</p><h4>Auswahl</h4><p>Du wählst in drei Schritten: <strong>Menge</strong> (1, 2, 3 oder '
    '5 Stück), <strong>Farbe &amp; Fuss</strong> (Schwarz, Kaffeebraun, Grau oder ein Mix aus allen drei, mit Füssen oder mit '
    'Fusssteg) und <strong>Stärke</strong>. Nicht jede Kombination ist in jeder Menge erhältlich.</p>')
STR_FR_ALT = ('<h4>Choisir la taille</h4><p>Selon la fiche du fournisseur, la taille standard convient aux personnes de 155 à 175 cm '
              'pesant 40 à 70 kg. Les grandes tailles sont proposées en 80 g pour 60 à 90 kg et en 220 g pour 60 à 100 kg.</p>'
              '<h4>Choisir la version</h4><p>Le sélecteur indique la couleur, la forme du pied et l’épaisseur. Les lots de 2, 3 ou 5 '
              'collants portent la quantité au début du libellé. Les couleurs et les mesures peuvent légèrement varier.</p>')
STR_FR_NEU = ('<h4>Guide des tailles</h4>' + tabelle(["Épaisseur", "Taille standard", "Grande taille («· gross»)"], [
    ["80 g sans doublure", "40–70 kg", "60–90 kg"], ["220 g doublure polaire", "40–70 kg", "60–100 kg"],
    ["300 g doublure polaire épaisse", "40–70 kg", "60–100 kg"]]) +
    '<p>Selon le fournisseur, la taille standard convient aux personnes de 155 à 175 cm. Pour la grande taille, il indique '
    'seulement la plage de poids.</p><h4>Choisir la version</h4><p>Vous choisissez la quantité (1, 2, 3 ou 5 pièces), la couleur '
    'et la forme du pied (noir, café, gris ou un mix des trois, avec pieds ou avec étriers) et l’épaisseur. Toutes les '
    'combinaisons ne sont pas proposées dans chaque quantité. Les couleurs peuvent légèrement varier.</p>')


def strumpf():
    h = "thermo-strumpfhose-mit-fleece-futter-065536"; sicherung_da(h); p = live(h); print(h)
    body = ersetze(p["descriptionHtml"], [
        (STR_DE_ALT, STR_DE_NEU),
        ("Die Taille ist hoch geschnitten und 7 cm hoch.", "Die Taille ist hoch geschnitten, der Bund ist 7 cm breit."),
        (f'vertical-align:top;">Höhe</th>', f'vertical-align:top;">Bundbreite</th>'),
        ("bei den Varianten mit «2 Stk.», «3 Stk.» oder «5 Stk.» entsprechend 2, 3 oder 5 Strumpfhosen",
         "bei der Menge «2 Stück», «3 Stück» oder «5 Stück» entsprechend 2, 3 oder 5 Strumpfhosen"),
    ], h)
    produkt(p["id"], descriptionHtml=body)
    metafeld(p["id"], "mm-google-shopping", "gender", "female")
    _, fr = fr_lesen(p["id"])
    fr_setzen(p["id"], {"body_html": ersetze(fr["body_html"]["value"], [(STR_FR_ALT, STR_FR_NEU)], h + " FR")})


# ---------------------------------------------------------------- Drohne
DROHNE_TEXT = ('<!-- ls-var-v1 --><p>Dieser faltbare Quadrocopter nimmt Fotos und Videos aus der Luft auf. Je nach Ausführung hat er '
    'eine 720p-Kamera, eine 4K-Kamera oder eine 4K-Dual-Kamera (zwei Kameras). Der modulare Akku (3.7 V, 1800 mAh) reicht laut '
    'Hersteller für 13 bis 15 Minuten Flugzeit. Drei Geschwindigkeitsstufen (langsam, mittel, schnell) erleichtern den Einstieg. '
    'Zusammengeklappt misst die Drohne 12.5 × 8.1 × 5.3 cm und lässt sich gut mitnehmen.</p><h3>Das zeichnet es aus</h3><ul>\n'
    '<li>Kamera nach Wahl: 720p, 4K oder 4K-Dual-Kamera</li>\n<li>Flugzeit 13–15 Minuten pro Akku (Herstellerangabe)</li>\n'
    '<li>Faltbar: 12.5 × 8.1 × 5.3 cm zusammengeklappt, 25 × 25 × 5.5 cm aufgeklappt</li>\n'
    '<li>Drei Geschwindigkeitsstufen</li>\n<li>4K-Dual auch mit 2 oder 3 Akkus erhältlich</li>\n</ul>\n'
    '<div class="ls-produktdetails">\n<h4>Produktdetails</h4>\n<ul>\n<li><strong>Material:</strong> Kunststoff</li>\n'
    '<li><strong>Akku:</strong> 3.7 V, 1800 mAh, modular</li>\n'
    '<li><strong>Gewicht laut Lieferant:</strong> 340–691 g je nach Ausführung (Versandangabe; das Fluggewicht der Drohne allein nennt der Lieferant nicht, siehe Hinweis unten)</li>\n'
    '<li><strong>Lieferumfang:</strong> Drohne, Fernsteuerung, Akku (bei «2 Akkus»/«3 Akkus» entsprechend mehr), '
    'Ersatzpropeller, USB-Kabel, Schraubendreher, Anleitung</li>\n</ul>\n</div>\n')


def drohne():
    h = "faltbarer-hd-quadrocopter-mit-dual-kamera-b9dfb4"; sicherung_da(h); p = live(h); print(h)
    alt = p["descriptionHtml"]
    if not alt.startswith("<!-- ls-var-v1 --><p>Dieser faltbare Quadrocopter ist dein idealer Begleiter"):
        raise SystemExit("ABBRUCH drohne: Text hat sich seit der Sicherung geändert")
    i = alt.index('<div style="background:#f7faf7')
    produkt(p["id"], title="Faltbarer Quadrocopter mit Kamera · 720p, 4K oder 4K-Dual", descriptionHtml=DROHNE_TEXT + alt[i:],
            seo={"title": "Faltbarer Quadrocopter mit Kamera | LuxeStyle CH", "description":
                 "Faltbarer Quadrocopter mit 720p-, 4K- oder 4K-Dual-Kamera, 1800-mAh-Akku und 13–15 Minuten Flugzeit. "
                 "Auf Wunsch mit 2 oder 3 Akkus. Versand in die Schweiz."})
    optionswerte(p, "Farbe", {"Schwarz 720P": "Schwarz · 720p-Kamera", "Schwarz 4K DUAL": "Schwarz · 4K-Dual-Kamera",
                              "Schwarz 4K DUAL 3 Stück Akku": "Schwarz · 4K-Dual-Kamera · 3 Akkus",
                              "Schwarz 4K DUAL 2 Stück Akku": "Schwarz · 4K-Dual-Kamera · 2 Akkus",
                              "Grau 720P": "Grau · 720p-Kamera", "Grau 4K DUAL": "Grau · 4K-Dual-Kamera",
                              "Schwarz 4K": "Schwarz · 4K-Kamera", "Grau 4K": "Grau · 4K-Kamera"})


# ---------------------------------------------------------------- LED-Wasserwellen
LED_DE = [
    ("Die Leuchte hat eine Leistung von 3 W und wird über USB mit Strom versorgt. Die quadratische Ausführung ist aufladbar und lässt "
     "sich deshalb ohne feste Stromquelle aufstellen, die Kronenform wird direkt eingesteckt.",
     "Die Leuchte hat eine Leistung von 3 W und wird über ein USB-Kabel mit Strom versorgt. Laut Lieferant hat nur die quadratische "
     "Ausführung mit Holzsockel einen Akku und leuchtet auch ohne Kabel."),
    ("Du kannst zwischen der quadratischen Form und der Kronenform wählen, jeweils mit einem bis zu drei Stück, und es gibt auch "
     "eine Ausführung mit Sockel aus Holz. Geliefert werden ein Nachtlicht und eine Fernbedienung.",
     "Du wählst zwischen der quadratischen Form und der Kronenform, einzeln oder im Pack mit 2 oder 3 Stück, dazu eine "
     "quadratische Ausführung mit Holzsockel. Die Sets enthalten zusätzlich eine Kristallkugel-Leuchte (Mond, Galaxie, Saturn "
     "oder Sonnensystem) oder einen Sternenprojektor. Zu jeder Leuchte gehört eine Fernbedienung."),
    ("<strong>Gewicht:</strong> ca. 318 g – 1.6 kg (je nach Variante)", "<strong>Gewicht:</strong> ab ca. 318 g (1 Stück), Packs und Sets schwerer"),
    ("<strong>Masse:</strong> 110 × 110mm", "<strong>Masse:</strong> ca. 110 × 110 mm"),
    ("<strong>Stromversorgung:</strong> Batterie/Akku", "<strong>Stromversorgung:</strong> USB-Kabel (Ausführung mit Holzsockel: Akku)"),
]
LED_FR = [
    ("La lampe a une puissance de 3 W et s'alimente via USB. La version carrée est rechargeable et peut donc être placée sans source "
     "d'alimentation fixe, tandis que la forme couronne se branche directement.",
     "La lampe a une puissance de 3 W et s'alimente par câble USB. Selon le fournisseur, seule la version carrée avec socle en bois "
     "possède une batterie et fonctionne aussi sans câble."),
    ("Vous pouvez choisir entre la forme carrée et la forme couronne, chacune en lot de une à trois pièces, et il existe également "
     "une version avec socle en bois. La livraison comprend une veilleuse et une télécommande.",
     "Vous choisissez entre la forme carrée et la forme couronne, à l'unité ou en lot de 2 ou 3, ainsi qu'une version carrée avec "
     "socle en bois. Les sets contiennent en plus une boule de cristal lumineuse (lune, galaxie, Saturne ou système solaire) ou "
     "un projecteur d'étoiles. Chaque lampe est livrée avec une télécommande."),
    ("<strong>Poids :</strong> env. 318 g – 1.6 kg (selon la variante)", "<strong>Poids :</strong> dès env. 318 g (1 pièce), lots et sets plus lourds"),
    ("<strong>Alimentation :</strong> Pile/batterie", "<strong>Alimentation :</strong> câble USB (version socle en bois : batterie)"),
]
LED_OPT = {  # DE, FR — Inhalt der Sets aus den Variantenbildern (CJ variantImage), 16.12.2026
    "3W-16 Farben, Stecker quadratisch, 1 Stück": ("Quadratisch · 1 Stück", "Carrée · 1 pièce"),
    "3W-16 Farben, Stecker quadratisch, 2 Stück": ("Quadratisch · 2 Stück", "Carrée · 2 pièces"),
    "3W-16 Farben, Stecker quadratisch, 3 Stück": ("Quadratisch · 3 Stück", "Carrée · 3 pièces"),
    "3W-16 Farben, Stecker Krone, 1 Stück": ("Krone · 1 Stück", "Couronne · 1 pièce"),
    "3W-16 Farben, Stecker Krone, 2 Stück": ("Krone · 2 Stück", "Couronne · 2 pièces"),
    "3W-16 Farben, Stecker Krone, 3 Stück": ("Krone · 3 Stück", "Couronne · 3 pièces"),
    "3W-16 Farben, quadratischer Holzsockel, 1 Stück": ("Quadratisch mit Holzsockel und Akku · 1 Stück",
                                                        "Carrée, socle en bois et batterie · 1 pièce"),
    "3 W-Set 1-1 Stück": ("Set: Krone + Kristallkugel Mond", "Set : couronne + boule de cristal lune"),
    "3 W-Set 2-1 Stück": ("Set: Krone + Kristallkugel Galaxie", "Set : couronne + boule de cristal galaxie"),
    "3 W-Set 3-1 Stück": ("Set: Krone + Kristallkugel Saturn", "Set : couronne + boule de cristal Saturne"),
    "3 W-Set 4-1 Stück": ("Set: Krone + Kristallkugel Sonnensystem", "Set : couronne + boule de cristal système solaire"),
    "3 W-Set 5-1 Stück": ("Set: Quadratisch + Kristallkugel Mond", "Set : carrée + boule de cristal lune"),
    "3 W-Set 6-1 Stück": ("Set: Quadratisch + Kristallkugel Galaxie", "Set : carrée + boule de cristal galaxie"),
    "3 W-Set 7-1 Stück": ("Set: Quadratisch + Kristallkugel Saturn", "Set : carrée + boule de cristal Saturne"),
    "3 W-Set 8-1 Stück": ("Set: Quadratisch + Kristallkugel Sonnensystem", "Set : carrée + boule de cristal système solaire"),
    "3 W-Set 9-1 Stück": ("Set 9: Quadratisch + Sternenprojektor", "Set 9 : carrée + projecteur d'étoiles"),
    "3 W-Set 10-1 Stück": ("Set 10: Quadratisch + Sternenprojektor", "Set 10 : carrée + projecteur d'étoiles"),
    "3 W-Set 11-1 Stück": ("Set 11: Quadratisch + Sternenprojektor", "Set 11 : carrée + projecteur d'étoiles"),
}


def led():
    h = "led-wasserwellen-projektionsleuchte-677504"; sicherung_da(h); p = live(h); print(h)
    produkt(p["id"], descriptionHtml=ersetze(p["descriptionHtml"], LED_DE, h))
    _, fr = fr_lesen(p["id"])
    fr_setzen(p["id"], {"body_html": ersetze(fr["body_html"]["value"], LED_FR, h + " FR")})
    neu = optionswerte(p, "Ausführung", {k: v[0] for k, v in LED_OPT.items()})
    o = next(o for o in p["options"] if o["name"] == "Ausführung")
    for v in o["optionValues"]:
        if v["id"] in neu:
            fr_setzen(v["id"], {"name": LED_OPT[v["name"]][1]})
    ohne = [m["id"] for m in p["media"]["nodes"] if m.get("image") is not None and not m["image"].get("altText")]
    print(f"  Bilder ohne Alt-Text: {len(ohne)}")
    if ohne and SCHREIBEN:
        r = gql('''mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}''',
                {"f": [{"id": i, "alt": "LED Wasserwellen Projektionsleuchte – Wasserwellen an der Wand | LuxeStyle"} for i in ohne]})
        if r["fileUpdate"]["userErrors"]:
            raise SystemExit(f"Alt-Fehler: {r['fileUpdate']['userErrors']}")


# ---------------------------------------------------------------- Smartphone-Halter
HALTER_DE = [
    ("Er schützt dein Mobiltelefon zuverlässig vor Spritzwasser, während du entspannt ein Bad nimmst oder duschst.",
     "Die geschlossene Box mit Klarsichtfront schützt dein Smartphone vor Spritzwasser, während du badest oder duschst. "
     "Halte sie aus dem direkten Wasserstrahl und tauche sie nicht unter."),
    ("Dank des starken Saugnapfes lässt sich der Halter einfach und ohne Bohren an glatten Oberflächen befestigen und hält dein "
     "Gerät sicher an Ort und Stelle. Geniesse deine Lieblingsserien oder Musik, ohne sich Sorgen um dein Smartphone machen zu müssen.",
     "Der Saugnapf hält ohne Bohren an glatten, sauberen Flächen wie Fliesen oder Glas. Prüfe den Halt, bevor du das Smartphone "
     "hineinlegst. So kannst du beim Duschen Musik hören oder eine Serie schauen."),
    ("<li>Wasserdichtes Design schützt dein Smartphone</li>", "<li>Geschlossene Box mit Klarsichtfront gegen Spritzwasser</li>"),
    ("<li>Hält bis zu 3 kg Gewicht</li>", "<li>Belastbar bis 3 kg (Angabe Lieferant)</li>"),
]


def halter():
    h = "wasserdichter-smartphone-halter-fur-badezimmer-648600"; sicherung_da(h); p = live(h); print(h)
    produkt(p["id"], descriptionHtml=ersetze(p["descriptionHtml"], HALTER_DE, h), seo={"title": p["seo"]["title"], "description":
            "Smartphone-Box mit Saugnapf fürs Badezimmer: Klarsichtfront gegen Spritzwasser, Montage ohne Bohren, "
            "in Cremegelb, Zartgrau oder Elfenbeinweiss."})
    fr_setzen(p["id"], {"body_html": None, "meta_description": None})
    neu = optionswerte(p, "Farbe", {"Creme / Gelb": "Cremegelb", "Elfenbein / Weiss": "Elfenbeinweiss"})
    for vid in neu:
        fr_setzen(vid, {"name": None})


# ---------------------------------------------------------------- T-Shirt (POD)
SHIRT_RATGEBER = ('<div style="border-left:3px solid #d9e7d9;padding:8px 0 8px 12px;margin:14px 0;font-size:14px;line-height:1.5;">\n'
                  '📖 <strong>Passend dazu im Ratgeber:</strong> <a href="/blogs/magazin/reise-gadgets-2026-7-must-haves-fur-jeden-trip">'
                  'Reise-Gadgets 2026: 7 Must-Haves für jeden Trip</a>\n</div>\n\n')


def shirt():
    h = "shirt-zum-selbstgestalten"; sicherung_da(h); p = live(h); print(h)
    alt = p["descriptionHtml"]
    neu = ersetze(alt, [(SHIRT_RATGEBER, "")], h)
    a, b = alt.index("<!-- lx-v63-editor:start"), alt.index("<!-- lx-v63-editor:end -->")
    if neu[a:b] != alt[a:b]:
        raise SystemExit("ABBRUCH shirt: Editor-Block würde verändert")
    produkt(p["id"], descriptionHtml=neu)
    metafeld(p["id"], "mm-google-shopping", "gender", "unisex")


if __name__ == "__main__":
    print("SCHREIBEN" if SCHREIBEN else "TROCKENLAUF")
    nur = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in (rizinus, blush, strumpf, drohne, led, halter, shirt):
        if not nur or f.__name__ in nur:
            f()
