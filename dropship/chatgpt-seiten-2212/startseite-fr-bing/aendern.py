#!/usr/bin/env python3
"""Landeseiten-Korrekturen 22.12.2026 (Startseite/FR/Bing-Paket). Sicherung, Rücklesen, Rückweg.
  python3 dropship/chatgpt-seiten-2212/startseite-fr-bing/aendern.py            # Trockenlauf
  python3 … --scharf [--nur SCHLUESSEL]    # schreiben (überspringt schon Geändertes)
  python3 … --zurueck [--nur SCHLUESSEL]   # Rückweg: stellt nur zurück, was seither niemand geändert hat
"""
import sys, json, os, re, time
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "..", "automation"))
from seo_autopilot import gql
SICH = os.path.join(HIER, "sicherung.json")
SCHARF, ZURUECK = "--scharf" in sys.argv, "--zurueck" in sys.argv
NUR = sys.argv[sys.argv.index("--nur") + 1] if "--nur" in sys.argv else None
def nach_erstem_absatz(neu): return ("NACH1", neu)
def vorn(neu): return ("VORN", neu)

WG_ALT_DE = "Die Lieferzeit kann je nach Produkt unterschiedlich sein. Prüfe deshalb die aktuelle Lieferangabe direkt auf der Produktseite und plane vor Weihnachten genügend Zeit ein."
WG_NEU_DE = "Artikel im Direktversand brauchen meist 10–20 Werktage. Das voraussichtliche Lieferdatum steht auf der Produktseite. Ohne Paketversand geht die digitale Geschenkkarte: Sie kommt per E-Mail."
WG_ALT_FR = "Le délai de livraison peut varier selon le produit. Vérifiez le délai indiqué sur la fiche produit et prévoyez une marge avant Noël."
WG_NEU_FR = "Les articles en expédition directe demandent en général 10 à 20 jours ouvrables. La date estimée figure sur la fiche produit. Sans colis, il y a la carte cadeau numérique : elle arrive par e-mail."

T = {
 "weihnachtsgeschenke": {"typ": "article", "id": "gid://shopify/Article/1001547137409",
  "de": [vorn('<p><strong>🎁 Geschenk ohne Paketversand:</strong> Die <a href="/products/luxestyle-gutschein">digitale LuxeStyle-Geschenkkarte</a> (CHF 25, 50 oder 100) kommt nach dem Kauf oder am gewählten Datum per E-Mail. Artikel im Direktversand brauchen meist 10–20 Werktage; das voraussichtliche Lieferdatum steht auf jeder Produktseite.</p>\n'),
         ('<a href="/collections/geschenke-unter-50-franken">Adventskalender</a>', '<a href="/collections/geschenke-unter-50-franken">Geschenke unter CHF 50</a>', 1), (WG_ALT_DE, WG_NEU_DE, 2)],
  "fr": [vorn('<p><strong>🎁 Un cadeau sans colis :</strong> la <a href="/fr/products/luxestyle-gutschein">carte cadeau numérique LuxeStyle</a> (CHF 25, 50 ou 100) arrive par e-mail après l’achat ou à la date choisie. Les articles en expédition directe demandent en général 10 à 20 jours ouvrables ; la date estimée figure sur chaque fiche produit.</p>\n'),
         ('<a href="/fr/collections/geschenke-unter-50-franken">Calendriers de l’Avent</a>', '<a href="/fr/collections/geschenke-unter-50-franken">Cadeaux à moins de CHF 50</a>', 1), (WG_ALT_FR, WG_NEU_FR, 3)]},
 "aroma": {"typ": "article", "id": "gid://shopify/Article/1001493791105",
  "de": [nach_erstem_absatz('<p><strong>Direkt zum Shop:</strong> <a href="/products/atherische-ole-set-14-dufte-187136">Ätherische Öle Set mit 14 Düften</a> · <a href="/collections/sub-aroma-diffuser">Aroma-Diffuser</a></p>'),
         ("RE", r'<h2>🎁 Unser 6er-Premium-Set</h2>.*?</ul>', '<h2>🎁 Ein Set zum Ausprobieren</h2><p>Für den Einstieg eignet sich das <a href="/products/atherische-ole-set-14-dufte-187136">Set mit 14 Düften</a> zu je 10 ml: Rose, Zitrone, Zimt, Weihrauch, Jasmin, Bergamotte, Grapefruit, Rosmarin, Eukalyptus, Teebaum, Zitronengras, Süssorange, Minze und Lavendel. Kamille und Sandelholz sind nicht dabei.</p>')],
  "fr": [nach_erstem_absatz('<p><strong>Vers la boutique :</strong> <a href="/fr/products/atherische-ole-set-14-dufte-187136">set d’huiles essentielles, 14 parfums</a> · <a href="/fr/collections/sub-aroma-diffuser">diffuseurs d’arômes</a></p>'),
         ("RE", r'<h2>🎁 Notre set Premium de 6</h2>.*?</ul>', '<h2>🎁 Un set pour essayer</h2><p>Pour débuter, le <a href="/fr/products/atherische-ole-set-14-dufte-187136">set de 14 parfums</a> de 10 ml chacun convient bien : rose, citron, cannelle, encens, jasmin, bergamote, pamplemousse, romarin, eucalyptus, arbre à thé, citronnelle, orange douce, menthe et lavande. La camomille et le bois de santal n’en font pas partie.</p>')]},
 "chronograph": {"typ": "article", "id": "gid://shopify/Article/1001933537665",
  "de": [nach_erstem_absatz('<p><strong>Direkt zu den Uhren:</strong><br>Automatik: <a href="/products/herren-uhr-mit-automatikwerk-614000">Herren-Uhr mit Automatikwerk und Edelstahlarmband</a>, <a href="/products/automatische-herrenuhr-640000">Automatische Herrenuhr in Roségold</a><br>Chronograph: <a href="/products/herren-chronograph-622200">Herren-Chronograph</a>, <a href="/products/sportuhr-chronograph-fe603b">Sportuhr Chronograph</a><br><a href="/collections/uhren-herren">Alle Herrenuhren</a></p>')],
  "fr": [nach_erstem_absatz('<p><strong>Voir directement les montres :</strong><br>Automatique : <a href="/fr/products/herren-uhr-mit-automatikwerk-614000">montre homme automatique, bracelet en acier inoxydable</a>, <a href="/fr/products/automatische-herrenuhr-640000">montre homme automatique, or rose</a><br>Chronographe : <a href="/fr/products/herren-chronograph-622200">chronographe homme</a>, <a href="/fr/products/sportuhr-chronograph-fe603b">montre de sport chronographe</a><br><a href="/fr/collections/uhren-herren">Toutes les montres homme</a></p>')]},
 "spa-hotels": {"typ": "page", "id": "gid://shopify/Page/697998639489",
  "de": [('<p><em>Lesezeit: 5 Min</em></p>', '<p>Die Zimmerpreise sind Richtwerte vom Mai 2026. Den aktuellen Preis nennt dir das Hotel. Für die Tasche: <a href="/products/weicher-bademantel-schnelltrocknend-saugstark-614800">Bademantel</a>, <a href="/products/reise-kulturbeutel-ultraleicht-wasserdicht-623300">Kulturbeutel</a> und <a href="/collections/damen-hausschuhe">Hausschuhe</a>.</p>', 1),
         ('<a href="/collections/sub-taschen">Crossbody-Bag</a>', '<a href="/collections/damen-reisetaschen">Reisetaschen</a>', 1),
         ('<a href="/collections/portemonnaie">Slim Kartenetui RFID</a>', '<a href="/collections/portemonnaie">Portemonnaies und Kartenetuis</a>', 1),
         ('<a href="/collections/sub-reise">Toilettentasche</a>', '<a href="/products/reise-kulturbeutel-ultraleicht-wasserdicht-623300">Kulturbeutel</a>', 1),
         ('<hr><p><em>📅 Mai 2026 · LuxeStyle CH</em></p>', '', 1)]},
 "last-minute": {"typ": "page", "id": "gid://shopify/Page/697998901633",
  "de": [("Tasse, Shirt oder Kissen mit eigenem Motiv", "Tasse, Shirt oder Stofftasche mit eigenem Motiv", 1),   # Prüfer 22.12.: Fotokissen ist Entwurf
         ("Bei Artikeln mit Paketversand prüfst du die Lieferangabe auf der Produktseite.", "Die Ideen 3 bis 9 kommen meist im Direktversand in 10–20 Werktagen; das Lieferdatum steht auf der Produktseite.", 1),
         ("<p>Universal-Geschenk für ihn.</p>", '<p>Universal-Geschenk für ihn. <a href="/collections/herren-geldboersen">Herren-Portemonnaies ansehen</a></p>', 1),
         ("<p>Halskette, Armband und Ohrringe im Set.</p>", '<p>Halskette, Armband und Ohrringe im Set. <a href="/collections/kombisets-kette-armband-ohrringe">Schmuck-Sets ansehen</a></p>', 1),
         ("<p>Premium-Wellness für guten Schlaf.</p>", '<p>Für Kissen mit 48 × 74 cm. <a href="/products/seiden-kissenbezug-aus-maulbeers-seide-8d20ef">Kissenbezug aus Maulbeerseide ansehen</a></p>', 1),
         ("<p>Reisepass-Hülle, Kartenetui und Toilettentasche.</p>", '<p>Zum Selbst-Zusammenstellen: <a href="/products/reisepasshulle-aus-rindsleder-171008">Reisepasshülle aus Rindsleder</a> und <a href="/products/reise-kulturbeutel-ultraleicht-wasserdicht-623300">Kulturbeutel</a>.</p>', 1),
         ("<p>Wohnzimmer-Highlight mit Premium-Düften.</p>", '<p>Für Wohn- und Schlafzimmer. <a href="/collections/sub-aroma-diffuser">Aroma-Diffuser ansehen</a></p>', 1)],
  "fr": [("Une tasse, un t-shirt ou un coussin avec", "Une tasse, un t-shirt ou un sac en tissu avec", 1),
         ("Pour les articles expédiés en colis, consulte le délai sur la fiche du produit.", "Les idées 3 à 9 arrivent en général en expédition directe, en 10 à 20 jours ouvrables ; la date figure sur la fiche du produit.", 1),
         ("<p>Une idée cadeau pour lui.</p>", '<p>Une idée cadeau pour lui. <a href="/fr/collections/herren-geldboersen">Voir les portefeuilles homme</a></p>', 1),
         ("<p>Un collier, un bracelet et des boucles d’oreilles réunis dans un ensemble.</p>", '<p>Un collier, un bracelet et des boucles d’oreilles réunis dans un ensemble. <a href="/fr/collections/kombisets-kette-armband-ohrringe">Voir les parures</a></p>', 1),
         ("<p>Une idée pour la maison et les moments de détente.</p>", '<p>Pour un coussin de 48 × 74 cm. <a href="/fr/products/seiden-kissenbezug-aus-maulbeers-seide-8d20ef">Voir la taie en soie de mûrier</a></p>', 1),
         ("<p>Un étui pour passeport, un porte-cartes et une trousse de toilette.</p>", '<p>À composer toi-même : <a href="/fr/products/reisepasshulle-aus-rindsleder-171008">étui à passeport en cuir de vachette</a> et <a href="/fr/products/reise-kulturbeutel-ultraleicht-wasserdicht-623300">trousse de toilette</a>.</p>', 1),
         ("<p>Une idée pour parfumer le salon.</p>", '<p>Une idée pour parfumer le salon. <a href="/fr/collections/sub-aroma-diffuser">Voir les diffuseurs</a></p>', 1)]},
 "sg-taschen": {"typ": "collection", "id": "gid://shopify/Collection/688590029185",
  "de": [("RE", r'^<p>Entdecke bei LuxeStyle unsere exklusive.*?</p>', '<p>Drei Taschen für dein eigenes Motiv: <a href="/products/bio-jutebeutel-selbst-gestalten">Beutel aus Bio-Baumwolle</a>, <a href="/products/allover-stoffbeutel-selbst-gestalten">Allover-Stoffbeutel</a> und <a href="/products/alltags-umhangetasche-selbst-gestalten">Alltags-Umhängetasche</a>. Modell wählen, Bild oder Text im Editor platzieren, Druckvorschau prüfen, bestellen. Gedruckt wird erst auf Bestellung, die Lieferung dauert 10–20 Werktage. In der Schweiz ist der Versand ab CHF 50 nach Rabatt gratis. Gestaltete Artikel sind von der Rückgabe ausgenommen, bei Druckfehlern gibt es Ersatz.</p>')]},
 "wichtel-text": {"typ": "collection", "id": "gid://shopify/Collection/687937257857",
  "de": [('gibt es die <a href="/products/keramiktasse-mit-schmetterlingsmuster-632400?variant=67681398522247">helle Tasse mit braunen Schmetterlingen</a> für CHF 24.90.', 'gibt es die <a href="/products/tasse-murmeli">Tasse «Murmeli»</a> ab CHF 16.90.', 1)],
  "fr": [('la <a href="/fr/products/keramiktasse-mit-schmetterlingsmuster-632400?variant=67681398522247">tasse claire aux papillons bruns</a> coûte CHF 24.90.', 'la <a href="/fr/products/tasse-murmeli">tasse « Murmeli »</a> est proposée dès CHF 16.90.', 1)]},
 "heizdecken-text": {"typ": "collection", "handle": "kuschel-heizdecken",
  "de": [("Unsere <strong>Heizdecken</strong> spenden Wärme für kalte Winterabende oder einfach zum Entspannen.", 'Mit Wärmefunktion gibt es zurzeit die <a href="/products/buro-heizdecke-mit-bauchstutze-629500">Büro-Heizdecke mit Bauchstütze</a> (USB-Anschluss, 19 W). Alle anderen Decken hier wärmen ohne Strom.', 1),
         ("Beheizbare Decken für wohlige Wärme", "Büro-Heizdecke mit USB-Anschluss", 1)],
  "fr": [("Nos <strong>couvertures chauffantes</strong> diffusent de la chaleur pendant les froides soirées d’hiver ou simplement pour se détendre.", 'Avec fonction chauffante, il y a actuellement la <a href="/fr/products/buro-heizdecke-mit-bauchstutze-629500">couverture chauffante de bureau</a> (prise USB, 19 W). Toutes les autres couvertures tiennent chaud sans électricité.', 1),
         ("Couvertures chauffantes pour une douce chaleur", "Couverture chauffante de bureau avec prise USB", 1)],
  "it": [("Le nostre <strong>termocoperte</strong> donano calore nelle fredde serate d'inverno o semplicemente per rilassarsi.", 'Con funzione riscaldante c\'è attualmente la <a href="/products/buro-heizdecke-mit-bauchstutze-629500">termocoperta da ufficio</a> (presa USB, 19 W). Tutte le altre coperte scaldano senza corrente.', 1),
         ("Coperte riscaldabili per un piacevole calore", "Termocoperta da ufficio con presa USB", 1)]},
 "strumpfhose": {"typ": "product", "handle": "thermo-strumpfhose-mit-fleece-futter-065536",
  "de": [nach_erstem_absatz('<p><strong>Welche passt?</strong> Für warme Beine nimm 220 g oder 300 g mit Fleece. Mehrere Bewertungen aus dem Lieferantenkatalog beschreiben den Schnitt als eng: Wiegst du zwischen 60 und 70 kg, nimm lieber die grosse Grösse («· gross»). «Hautfarben …» heisst bei den Fleece-Ausführungen: Das Futter hat einen Hautton, darum wirkt die Strumpfhose durchscheinend.</p>')],
  "fr": [nach_erstem_absatz('<p><strong>Lequel choisir ?</strong> Pour avoir chaud, prenez 220 g ou 300 g avec doublure polaire. Plusieurs avis du catalogue du fournisseur décrivent une coupe serrée : entre 60 et 70 kg, prenez plutôt la grande taille («· gross»). Pour les versions doublées, la mention « couleur chair » signifie que la doublure est de teinte chair, d’où l’effet transparent.</p>')]},
 "kristallzweig": {"typ": "product", "handle": "weihnachts-dekoration-acryl-kristallzweig-612400",
  "de": [nach_erstem_absatz('<h3>Die vier Ausführungen</h3><ul>\n<li><strong>Typ A:</strong> hängender Teil ca. 40 cm, Stiel ca. 40 cm, 84 g</li>\n<li><strong>Typ B:</strong> hängender Teil ca. 45 cm, Stiel ca. 40 cm, 63 g</li>\n<li><strong>Typ C:</strong> hängender Teil ca. 45 cm, Stiel ca. 35 cm, 80 g</li>\n<li><strong>Typ D:</strong> hängender Teil ca. 43 cm, Stiel ca. 40 cm, 60 g</li>\n</ul><p>Masse laut Lieferantenbild. Der Zweig wird zwischen die Äste des Baums gesteckt.</p>')],
  "it": [nach_erstem_absatz('<h3>Le quattro versioni</h3><ul>\n<li><strong>Tipo A:</strong> parte pendente ca. 40 cm, stelo ca. 40 cm, 84 g</li>\n<li><strong>Tipo B:</strong> parte pendente ca. 45 cm, stelo ca. 40 cm, 63 g</li>\n<li><strong>Tipo C:</strong> parte pendente ca. 45 cm, stelo ca. 35 cm, 80 g</li>\n<li><strong>Tipo D:</strong> parte pendente ca. 43 cm, stelo ca. 40 cm, 60 g</li>\n</ul><p>Misure secondo l\'immagine del fornitore. Il ramo si infila tra i rami dell\'albero.</p>')]},
}
FELD = {"article": "body", "page": "body", "collection": "descriptionHtml", "product": "descriptionHtml"}

def anwenden(alt, regeln):
    t = alt
    for r in regeln:
        if r[0] == "VORN": t = r[1] + t
        elif r[0] == "NACH1":
            i = t.find("</p>"); assert i > 0, "kein Absatz"
            t = t[:i + 4] + r[1] + t[i + 4:]
        elif r[0] == "RE":
            t, n = re.subn(r[1], lambda m: r[2], t, count=1, flags=re.S); assert n == 1, "Muster fehlt: " + r[1][:50]
        else:
            assert t.count(r[0]) == r[2], f"{t.count(r[0])}x statt {r[2]}x: {r[0][:70]}"
            t = t.replace(r[0], r[1])
    return t
def norm(s): return re.sub(r"\s+", "", s or "").replace("&nbsp;", "\xa0")
def finde(e):
    if "id" in e: return e["id"]
    k = e["typ"] + "ByHandle"
    return gql(f'query($h:String!){{{k}(handle:$h){{id}}}}', {"h": e["handle"]})[k]["id"]
def lies(typ, i):
    d = gql(f'query($i:ID!){{node(id:$i){{... on {typ.capitalize()}{{{FELD[typ]}}}}}translatableResource(resourceId:$i){{translatableContent{{key digest}} fr:translations(locale:"fr"){{key value}} it:translations(locale:"it"){{key value}}}}}}', {"i": i})
    r = d["translatableResource"]; o = {"de": d["node"][FELD[typ]], "digest": {c["key"]: c["digest"] for c in r["translatableContent"]}.get("body_html")}
    for l in ("fr", "it"): o[l] = next((x["value"] for x in r[l] if x["key"] == "body_html"), None)
    return o
def schreib(typ, i, wert):
    if typ == "product": r = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {"p": {"id": i, "descriptionHtml": wert}})["productUpdate"]
    elif typ == "collection": r = gql('mutation($p:CollectionInput!){collectionUpdate(input:$p){userErrors{message}}}', {"p": {"id": i, "descriptionHtml": wert}})["collectionUpdate"]
    elif typ == "article": r = gql('mutation($i:ID!,$p:ArticleUpdateInput!){articleUpdate(id:$i,article:$p){userErrors{message}}}', {"i": i, "p": {"body": wert}})["articleUpdate"]
    else: r = gql('mutation($i:ID!,$p:PageUpdateInput!){pageUpdate(id:$i,page:$p){userErrors{message}}}', {"i": i, "p": {"body": wert}})["pageUpdate"]
    assert not r["userErrors"], r
def uebersetze(i, digest, locale, wert):
    r = gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}', {"i": i, "t": [{"locale": locale, "key": "body_html", "value": wert, "translatableContentDigest": digest}]})["translationsRegister"]
    assert not r["userErrors"], r
S = json.load(open(SICH)) if os.path.exists(SICH) else {}
def merken(): json.dump(S, open(SICH, "w"), ensure_ascii=False, indent=1)

def reihen(k, handle, erst):
    """Produkt an Platz 1; Sicherung = volle alte Reihenfolge."""
    c = gql('query($h:String!){collectionByHandle(handle:$h){id sortOrder products(first:250){nodes{id handle}}}}', {"h": handle})["collectionByHandle"]
    ids = [p["id"] for p in c["products"]["nodes"]]; pid = next(p["id"] for p in c["products"]["nodes"] if p["handle"] == erst)
    if ZURUECK:
        if k not in S: return
        ziel, i = S[k]["platz"], pid
    else:
        print(k, "Platz jetzt", ids.index(pid) + 1, "→ 1")
        if not SCHARF or ids[0] == pid: return
        S.setdefault(k, {"platz": ids.index(pid), "reihenfolge": ids}); merken(); ziel, i = 0, pid
    r = gql('mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){userErrors{message}}}', {"i": c["id"], "m": [{"id": i, "newPosition": str(ziel)}]})["collectionReorderProducts"]
    assert not r["userErrors"], r
    time.sleep(6); c = gql('query($h:String!){collectionByHandle(handle:$h){products(first:250){nodes{id}}}}', {"h": handle})["collectionByHandle"]
    print(k, "zurückgelesen: Platz", [p["id"] for p in c["products"]["nodes"]].index(pid) + 1)
def tag_raus(k, handle, tag, grenze):
    if ZURUECK:
        for p in S.get(k, {}).get("produkte", []): gql('mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}', {"i": p[0], "t": [tag]}); print("zurück", p[1])
        return
    c = gql('query($h:String!){collectionByHandle(handle:$h){products(first:250){nodes{id title tags priceRangeV2{minVariantPrice{amount}}}}}}', {"h": handle})["collectionByHandle"]["products"]["nodes"]
    raus = [(p["id"], p["title"], p["priceRangeV2"]["minVariantPrice"]["amount"]) for p in c if tag in p["tags"] and float(p["priceRangeV2"]["minVariantPrice"]["amount"]) > grenze]
    print(k, raus); assert len(raus) <= 10
    if not SCHARF or not raus: return
    S.setdefault(k, {"tag": tag, "produkte": []}); S[k]["produkte"] += [list(x) for x in raus]; merken()
    for p in raus:
        r = gql('mutation($i:ID!,$t:[String!]!){tagsRemove(id:$i,tags:$t){userErrors{message}}}', {"i": p[0], "t": [tag]})["tagsRemove"]; assert not r["userErrors"], r
        assert tag not in gql('query($i:ID!){product(id:$i){tags}}', {"i": p[0]})["product"]["tags"]
    print("  Tag entfernt und zurückgelesen:", len(raus))

def main():
    for k, e in T.items():
        if NUR and NUR != k: continue
        i = finde(e); jetzt = lies(e["typ"], i); regeln = {l: e[l] for l in ("de", "fr", "it") if l in e}
        if ZURUECK:
            s = S.get(k)
            if not s or "nachher" not in s: continue
            for l in s["nachher"]:
                if norm(jetzt[l]) != norm(s["nachher"][l]): print("ÜBERSPRUNGEN (seither geändert):", k, l); continue
                if l == "de": schreib(e["typ"], i, s["vorher"]["de"]); jetzt["digest"] = lies(e["typ"], i)["digest"]
                else: uebersetze(i, jetzt["digest"], l, s["vorher"][l])
                print("zurück:", k, l)
            continue
        if k in S and S[k].get("nachher") and norm(jetzt["de"]) == norm(S[k]["nachher"]["de"]): print("schon geändert:", k); continue
        neu = {l: anwenden(jetzt[l], r) for l, r in regeln.items()}
        print(k, {l: (len(jetzt[l]), len(neu[l])) for l in neu})
        if not SCHARF: continue
        S[k] = {"typ": e["typ"], "id": i, "vorher": {l: jetzt[l] for l in ("de", "fr", "it")}, "nachher": {}}; merken()
        schreib(e["typ"], i, neu["de"]); nach = lies(e["typ"], i)
        ok = norm(nach["de"]) == norm(neu["de"]); print("  DE zurückgelesen", "gleich" if ok else "ABWEICHEND (Shopify-Umformung prüfen)")
        S[k]["nachher"]["de"] = nach["de"]; merken()
        for l in ("fr", "it"):
            if jetzt[l] is None: continue
            uebersetze(i, nach["digest"], l, neu.get(l, jetzt[l]))
        nach = lies(e["typ"], i)
        for l in ("fr", "it"):
            if l in neu: print("  ", l, "zurückgelesen", norm(nach[l]) == norm(neu[l])); S[k]["nachher"][l] = nach[l]
        merken()
    if not NUR or NUR == "heizdecken-platz": reihen("heizdecken-platz", "kuschel-heizdecken", "buro-heizdecke-mit-bauchstutze-629500")
    if not NUR or NUR == "wichtel-tag": tag_raus("wichtel-tag", "kleine-geschenke-mitbringsel", "geschenkwelt-wichtel", 20.0)
if __name__ == "__main__": main()
