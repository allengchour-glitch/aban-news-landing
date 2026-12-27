#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kollektion_landing_1612.py — Kollektions-Landeseiten aus ChatGPT/Google (CH+LI) kaufbereit halten (16.12.2026).

MESSUNG (ShopifyQL 16.12., menschliche Sitzungen CH+LI, 30 Tage, Einstieg /collections/…, Quelle chatgpt.com oder Google):
  weihnachtspyjama-familie 46/3 Körbe · damen-jacken-kunstfell 8/2 · kinder-familien-looks 7/2 · kochutensilien-sets 7/0 ·
  personalisierte-armbaender 6/1 · selbst-gestalten 6/0 · kinder-familie-weihnachten 5/1 · wandbilder-wanddeko 5/1 ·
  weihnachten-2026 5/1 · personalisierte-ketten 5/3 · punk-gothic-schmuck 4/3 · 🎁-geschenke-bis-chf-30 4/0
  (pc-gaming + herren-umhaengetaschen: landeseiten_saeubern_1612.py). Befund und Abgrenzung: dropship/KOLLEKTION-LANDING-1612.md.

KLASSEN (je Regel + Wächter):
  1. EINLEITUNG: Landeseiten ohne Einstieg mit Preis/Versand/Lieferzeit (kinder-familien-looks 22 Wörter, kinder-familie-weihnachten 7,
     geschenke-bis-chf-30 ohne Versand/Lieferzeit). Block <!--lx-landing-intro-1612-->…<!--/lx-landing-intro-1612--> VOR dem bestehenden Text
     (DE + FR). «ab CHF» = kleinster Einstiegspreis der AKTIVEN Mitglieder, der Weihnachtssatz nur bis 24.12. → der Tageslauf (FIX=1) zieht
     den Block nach, wenn der Preis wandert oder Weihnachten vorbei ist. Der restliche Text bleibt unberührt.
  2. FAMILIEN-LOOK: Ein Artikel auf «Familien-Looks»/«Weihnachts-Looks» muss Grössen für Erwachsene UND Kinder anbieten (Optionswerte).
     Gemessen: Strampler nur 3–12 M («Familienpaket … für Eltern und Kind»), «Mutter & Tochter» nur 8T–12T, zwei Sets nur S–3XL
     → Kundin sieht «Partnerlook», kann aber nur eine Hälfte kaufen. Tag sort-kinder-familien-looks / sort-kinder-familie-weihnachten weg.
  3. PERSONALISIERT: «Personalisierte Armbänder» — Pi-Xiu-/Sutra-/Feng-Shui-Ware ist nicht personalisierbar → Tag sort-personalisierte-armbaender weg.
  4. KOCHUTENSILIEN-SETS: oben stand ein einzelner Spatel, ein Fleischklopfer und ein Entwurf → Top 12 = kaufbare SETS, reihum nach Material.
  Kein Automat schreibt die drei sort-Tags (grep automation/: weder sort_tags_nachtragen.py noch sort_tags_regeln.json noch cat_tags.mjs)
  → Tag weg = bleibt weg. NICHT angefasst: weihnachten-2026 + weihnachtspyjama-familie (Reihenfolge und Text gehören anlass_lieferzeit_wache.py),
  geschenke-bis-chf-30 Mitglieder/Reihenfolge (geschenk_unterwelten.py täglich), selbst-gestalten (POD-Editor heilig).

  python3 automation/kollektion_landing_1612.py               # Trockenlauf (Plan + Kanarien)
  SCHARF=1 python3 automation/kollektion_landing_1612.py      # schreiben, Sicherung dropship/_kollektion_landing_vor_1612/, zurücklesen
  python3 automation/kollektion_landing_1612.py --wache       # nur lesen: Zeile «LANDING-KOLLEKTIONEN: …» (Exit 1 bei Befund)
  FIX=1 python3 automation/kollektion_landing_1612.py --wache # dazu Einleitungen nachziehen (Preis/Weihnachtssatz) — Tageslauf
  SCHARF=1 python3 automation/kollektion_landing_1612.py --zurueck
  python3 automation/kollektion_landing_1612.py --selbsttest
"""
import datetime as dt, html, json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER); sys.path.insert(0, HIER)
SICH = os.path.join(REPO, "dropship", "_kollektion_landing_vor_1612")
STAND = os.path.join(REPO, "dropship", "_kollektion_landing_stand.json")
MA, ME = "<!--lx-landing-intro-1612-->", "<!--/lx-landing-intro-1612-->"
BLOCK = re.compile(re.escape(MA) + r".*?" + re.escape(ME) + r"\n?", re.S)
VERSAND_DE = "Der Versand in die Schweiz kostet CHF 4.90, ab CHF 50 Bestellwert nach Abzug von Rabatten ist er gratis"
VERSAND_FR = "La livraison en Suisse coûte CHF 4.90 et elle est offerte dès CHF 50 de commande après déduction des rabais"

# ---------- Klasse 1: Einleitungen ----------
INTRO = {
    "kinder-familien-looks": {
        "de": ("<p><strong>Partnerlook für Eltern und Kinder ab CHF {ab}.</strong> Meist gilt der Preis für ein Teil in einer Grösse: Für jede Person "
               "wählst du die eigene Grösse im Auswahlfeld (zum Beispiel «Mama M» oder «Kinder 2Y») und legst sie einzeln in den Warenkorb, die Masstabelle "
               "steht auf der Produktseite. " + VERSAND_DE + "; im Direktversand rechnest du mit 10–20 Werktagen{xmas_de}, das voraussichtliche "
               "Lieferdatum steht bei jedem Artikel.</p>"),
        "fr": ("<p><strong>Looks assortis pour parents et enfants dès CHF {ab}.</strong> Le prix s’entend le plus souvent pour une pièce dans une taille : "
               "choisissez la taille de chaque personne dans le sélecteur (par exemple maman M ou enfant 2 ans) et ajoutez-la séparément au panier ; le "
               "guide des tailles figure sur la fiche produit. " + VERSAND_FR + " ; en envoi direct, comptez 10 à 20 jours ouvrables{xmas_fr}, la date "
               "de livraison estimée figure sur chaque article.</p>"),
        # FR-Übersetzung des bestehenden Restes (die Kollektion hatte am 16.12. KEINE FR-Beschreibung)
        "fr_rest": ("<p>Tenues assorties pour parents et enfants : pyjamas, ensembles d’intérieur, pulls, t-shirts et ensembles en look partenaire, dont de "
                    "nombreux looks de Noël.</p>\n<!-- ls-verwandt --><p class=\"ls-verwandt-eltern\">Vue d’ensemble : <a href=\"/collections/babykleidung\">"
                    "Vêtements bébé &amp; enfants</a></p><!-- /ls-verwandt -->"),
    },
    "kinder-familie-weihnachten": {
        "de": ("<p><strong>Weihnachts-Partnerlooks ab CHF {ab}:</strong> Pyjamas, Hausanzüge und Hoodies im gleichen Muster für Eltern und Kinder. Für jede "
               "Person wählst du die eigene Grösse im Auswahlfeld und legst sie einzeln in den Warenkorb. " + VERSAND_DE + "; die Looks kommen im "
               "Direktversand in 10–20 Werktagen{xmas_de}.</p>"),
        "fr": ("<p><strong>Looks de Noël assortis dès CHF {ab} :</strong> pyjamas, ensembles d’intérieur et sweats à capuche au même motif pour parents et "
               "enfants. Choisissez la taille de chaque personne dans le sélecteur et ajoutez-la séparément au panier. " + VERSAND_FR + " ; les looks "
               "arrivent en envoi direct en 10 à 20 jours ouvrables{xmas_fr}.</p>"),
        "fr_rest": "<p>Looks de Noël issus de notre sélection « Looks de famille » pour enfants.</p>",
    },
    "🎁-geschenke-bis-chf-30": {
        "de": ("<p><strong>Kleine Geschenke von CHF {ab} bis CHF 30:</strong> Schmuck, Nachtlichter und Lampen, Küchen- und Wohnideen, Uhren und "
               "Beauty-Helfer. " + VERSAND_DE + ". Im Direktversand rechnest du mit 10–20 Werktagen{xmas_de}, das voraussichtliche Lieferdatum "
               "steht bei jedem Artikel.</p>"),
        "fr": ("<p><strong>Petits cadeaux de CHF {ab} à CHF 30 :</strong> bijoux, veilleuses et lampes, idées pour la cuisine et la maison, montres et "
               "accessoires beauté. " + VERSAND_FR + ". En envoi direct, comptez 10 à 20 jours ouvrables{xmas_fr}, la date de livraison estimée figure "
               "sur chaque article.</p>"),
    },
}
# 27.12.2026: Vorlagen der zwei Familien-Seiten («Ab CHF x, Lieferung in 10–20 Werktagen» vorn, Weihnachten zeitlos) stehen in chatgpt_landeseiten_2712.py
from chatgpt_landeseiten_2712 import LANDING_INTRO as _NEU  # noqa: E402
for _h, _t in _NEU.items():
    INTRO[_h] = {**INTRO[_h], **_t}
XMAS_DE, XMAS_FR = ", eine Lieferung vor Weihnachten ist damit nicht garantiert", ", une livraison avant Noël n’est donc pas garantie"


def chf(x):
    return f"{x:.2f}"


def intro_soll(h, sprache, ab, heute):
    """Rein: Einleitungsblock für Kollektion h (de/fr) bei Einstiegspreis ab am Tag heute."""
    xmas = heute <= dt.date(heute.year, 12, 24) and heute >= dt.date(heute.year, 11, 15)
    t = INTRO[h][sprache].format(ab=chf(ab), xmas_de=XMAS_DE if xmas else "", xmas_fr=XMAS_FR if xmas else "")
    return MA + t + ME + "\n"


def mit_intro(body, block):
    """Rein: Block vorn einsetzen bzw. ersetzen; der Rest bleibt Byte für Byte."""
    body = body or ""
    return block + BLOCK.sub("", body, count=1) if BLOCK.search(body) else block + body


# ---------- Klasse 2: Familien-Look braucht Erwachsene UND Kinder ----------
ERW = re.compile(r"mama|papa|mutter|vater|herren|damen|erwachsen|eltern|aunties|\b(mom|dad|men|women)\b|\b(x{0,3}s|m|l|x{1,4}l|\d?xl)\b", re.I)
ERW_WORT = re.compile(r"mama|papa|mutter|vater|herren|damen|erwachsen|eltern|\b(mom|dad|men|women)\b", re.I)
# Prüfer 16.12.: Kindergrösse schlägt das Wort «Mama» — «Mama's-6/12M»/«Aunties-2/3T» sind Babygrössen (Aufdruck-Varianten), kein Erwachsenen-Teil
KIND_GR = re.compile(r"baby|strampler|\b\d{1,2}\s*(m|j|y|t|jahre)\b|\b\d{1,2}\s*[-/–]\s*\d{1,2}\s*[mtjy]\b|\b(80|90|100|110|120|130|140|150)(\s*cm)?\b", re.I)
KIND_WORT = re.compile(r"kind|junge|mädchen|maedchen|jungen", re.I)
KIND = re.compile(KIND_GR.pattern + "|" + KIND_WORT.pattern, re.I)


def seite(w):
    """Rein: 'k' (Kindergrösse), 'e' (Erwachsene) oder '' je Optionswert. Kindergrösse zuerst, dann Kinderwort ohne Elternwort, dann Erwachsene."""
    if KIND_GR.search(w):
        return "k"
    if KIND_WORT.search(w) and not ERW_WORT.search(w):
        return "k"
    return "e" if ERW.search(w) else ""


def familien_fehlt(werte):
    """Rein: '' wenn Erwachsene UND Kinder wählbar, sonst 'nur-kinder' / 'nur-erwachsene' / 'unklar' (je Optionswert beurteilt)."""
    s = {seite(w) for w in werte}
    e, k = "e" in s, "k" in s
    return "" if (e and k) else ("nur-kinder" if k else ("nur-erwachsene" if e else "unklar"))


FAMILIE = {"kinder-familien-looks": "sort-kinder-familien-looks", "kinder-familie-weihnachten": "sort-kinder-familie-weihnachten"}

# ---------- Klasse 3: personalisierte Armbänder ----------
PERS_HANDLE, PERS_TAG = "personalisierte-armbaender", "sort-personalisierte-armbaender"
PERS_RAUS = re.compile(r"pi ?xiu|sutra|feng ?shui", re.I)

# ---------- Klasse 4: Kochutensilien-Sets ----------
KO_HANDLE = "kochutensilien-sets"
KO_SET = re.compile(r"\d+\s*-?\s*teilig|\bset\b|-set\b|\d+er-set|\d+er\b", re.I)
KO_NICHT = re.compile(r"back|schüssel|schuessel|fleisch|steak|ofenhandschuh|messer", re.I)


def ko_material(t):
    t = t.lower()
    if "silikon" in t or "silicone" in t:
        return "silikon"
    if re.search(r"holz|teak|akazie|bambus|buche|oliven", t):
        return "holz"
    if re.search(r"edelstahl|stahl|metall", t):
        return "edelstahl"
    return "andere"


def ist_set(t):
    return bool(KO_SET.search(t)) and not KO_NICHT.search(t)


def kaufbar(p):
    return (p["status"] == "ACTIVE" and any(v["availableForSale"] for v in p["variants"]["nodes"]) and p["mediaCount"]["count"] >= 2)


def ko_top12(mit):
    """Rein: kaufbare Sets, reihum Silikon/Holz/Edelstahl/andere, innerhalb in bisheriger Reihenfolge."""
    eimer = {}
    for p in mit:
        if kaufbar(p) and ist_set(p["title"]):
            eimer.setdefault(ko_material(p["title"]), []).append(p)
    aus, reihe = [], [m for m in ("silikon", "holz", "edelstahl", "andere") if m in eimer]
    while len(aus) < 12 and any(eimer[m] for m in reihe):
        for m in reihe:
            if eimer[m] and len(aus) < 12:
                aus.append(eimer[m].pop(0))
    return aus


# ---------- Shopify ----------
Q_M = ('query($h:String!,$c:String){collectionByHandle(handle:$h){id descriptionHtml products(first:100,after:$c,sortKey:COLLECTION_DEFAULT){'
       'pageInfo{hasNextPage endCursor} nodes{id handle title status tags mediaCount{count} options{name values} '
       'priceRangeV2{minVariantPrice{amount}} variants(first:30){nodes{availableForSale}}}}}}')
Q_TR = 'query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest value} translations(locale:"fr"){key value}}}'
M_CU = 'mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id} userErrors{field message}}}'
M_TRR = ('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message}}}')
M_TR = 'mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{field message}}}'
M_TA = 'mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{field message}}}'
M_RO = 'mutation($id:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$id,moves:$m){job{id} userErrors{field message}}}'


def _d(r):
    return r.get("data", r) if isinstance(r, dict) else r


def koll(gql, h):
    aus, c, kopf = [], None, None
    while True:
        d = _d(gql(Q_M, {"h": h, "c": c}))["collectionByHandle"]
        if kopf is None:
            kopf = {"id": d["id"], "descriptionHtml": d["descriptionHtml"] or ""}
        aus += d["products"]["nodes"]
        if not d["products"]["pageInfo"]["hasNextPage"]:
            return kopf, aus
        c = d["products"]["pageInfo"]["endCursor"]


def fr_body(gql, cid):
    d = _d(gql(Q_TR, {"id": cid}))["translatableResource"]
    dig = next((c["digest"] for c in d["translatableContent"] if c["key"] == "body_html"), None)
    fr = next((t["value"] for t in d["translations"] if t["key"] == "body_html"), None)
    return dig, fr


def ab_preis(mit):
    pr = [float(p["priceRangeV2"]["minVariantPrice"]["amount"]) for p in mit if p["status"] == "ACTIVE"]
    return min(pr) if pr else None


def plan(gql, heute):
    """→ Liste der Aktionen (nichts geschrieben)."""
    akt = []
    for h in INTRO:
        kopf, mit = koll(gql, h)
        ab = ab_preis(mit)
        de_neu = mit_intro(kopf["descriptionHtml"], intro_soll(h, "de", ab, heute))
        dig, fr = fr_body(gql, kopf["id"])
        if fr:
            fr_neu = mit_intro(fr, intro_soll(h, "fr", ab, heute))
        else:
            fr_neu = intro_soll(h, "fr", ab, heute) + INTRO[h].get("fr_rest", "")
        akt.append({"art": "intro", "h": h, "id": kopf["id"], "ab": ab, "de_alt": kopf["descriptionHtml"], "de_neu": de_neu, "fr_alt": fr, "fr_neu": fr_neu,
                    "aendert": de_neu != kopf["descriptionHtml"] or fr_neu != fr})
    for h, tag in FAMILIE.items():
        _, mit = koll(gql, h)
        for p in mit:
            g = familien_fehlt([v for o in p["options"] for v in o["values"]])
            if g in ("nur-kinder", "nur-erwachsene") and tag in p["tags"]:  # «unklar» (nur Farbe/Default Title) = kein Eingriff
                akt.append({"art": "tag", "h": h, "id": p["id"], "handle": p["handle"], "title": p["title"], "status": p["status"], "grund": g, "tags": [tag]})
    _, mit = koll(gql, PERS_HANDLE)
    for p in mit:
        if PERS_RAUS.search(p["title"]) and PERS_TAG in p["tags"]:
            akt.append({"art": "tag", "h": PERS_HANDLE, "id": p["id"], "handle": p["handle"], "title": p["title"], "status": p["status"],
                        "grund": "nicht-personalisierbar", "tags": [PERS_TAG]})
    kopf, mit = koll(gql, KO_HANDLE)
    top = ko_top12(mit)
    akt.append({"art": "reihe", "h": KO_HANDLE, "id": kopf["id"], "alt": [p["id"] for p in mit], "top": [p["id"] for p in top],
                "top_titel": [f"{p['title']} · CHF {p['priceRangeV2']['minVariantPrice']['amount']} · {p['mediaCount']['count']} B · {ko_material(p['title'])}" for p in top],
                "aendert": [p["id"] for p in mit[:12]] != [p["id"] for p in top]})
    return akt


def intro_schreiben(gql, a):
    r = _d(gql(M_CU, {"i": {"id": a["id"], "descriptionHtml": a["de_neu"]}}))["collectionUpdate"]
    if r["userErrors"]:
        raise RuntimeError(f"{a['h']}: {r['userErrors']}")
    dig, _ = fr_body(gql, a["id"])
    r = _d(gql(M_TRR, {"id": a["id"], "t": [{"key": "body_html", "locale": "fr", "value": a["fr_neu"], "translatableContentDigest": dig}]}))["translationsRegister"]
    if r["userErrors"]:
        raise RuntimeError(f"{a['h']} FR: {r['userErrors']}")


def wache(gql, fix):
    heute = dt.date.today()
    bef, ok = [], 0
    for a in plan(gql, heute):
        if a["art"] == "intro":
            if not a["aendert"]:
                ok += 1; continue
            hat = MA in (a["de_alt"] or "")
            if fix and hat:  # nur nachziehen, wo der Block schon steht (erstes Einsetzen = SCHARF-Lauf)
                intro_schreiben(gql, a); ok += 1
                print(f"  nachgezogen {a['h']} (ab CHF {chf(a['ab'])})")
            else:
                bef.append(f"{a['h']}: Einleitung {'veraltet' if hat else 'fehlt'}")
        elif a["art"] == "tag":
            if a["status"] == "ACTIVE":
                bef.append(f"{a['h']}: {a['grund']} «{a['title'][:40]}»")
        elif a["art"] == "reihe":
            if a["aendert"]:
                bef.append(f"{a['h']}: Top 12 nicht mehr die kaufbaren Sets")
    json.dump({"zeit": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "ok_intros": ok, "befunde": bef}, open(STAND, "w"), ensure_ascii=False, indent=1)
    print(f"LANDING-KOLLEKTIONEN: {ok}/{len(INTRO)} Einleitungen aktuell · {len(bef)} Befunde" + (" ⚠️ " + " · ".join(bef[:4]) if bef else ""))
    return 1 if bef else 0


def selbsttest():
    f = []
    def g(n, ist, soll):
        if ist != soll:
            f.append(f"{n}: {ist!r} ≠ {soll!r}")
    # Familien-Kanarien (Werte wie gemessen 16.12.)
    g("strampler", familien_fehlt(["Kind Schwarz Strampler · 3M", "Kind Schwarz Strampler · 12M"]), "nur-kinder")
    g("mutter-tochter", familien_fehlt(["Pink · 8T", "Leopardenmuster Gelb · 12T"]), "nur-kinder")
    g("nur S-3XL", familien_fehlt(["Braun", "Grün", "S", "M", "L", "XL", "2XL"]), "nur-erwachsene")
    g("herbst-set", familien_fehlt(["Himmelblau-Herren Erwachsene Stil", "M", "3XL"]), "nur-erwachsene")
    g("papa+kind", familien_fehlt(["Blau · Papa S", "Blau · Kind 4Y"]), "")
    g("mama+kinder2Y", familien_fehlt(["Mama M", "Kinder 2Y"]), "")
    g("cheongsam", familien_fehlt(["Herren Oberteil", "Damen Shirt", "Jungen 90", "Jungen 120"]), "")
    g("herren+kinder2T", familien_fehlt(["Herren M", "Wie abgebildet A · Kinder 2T"]), "")
    g("aunties+mama L", familien_fehlt(["Aunties-6/12M", "Aunties-2/3T", "Mama L"]), "")
    # Prüfer 16.12. (Leoparden-Look, live): «Mama's-…/Aunties-…» sind nur Babygrössen 6M–4T
    g("leopard nur baby", familien_fehlt(["Aunties-6/12M", "Aunties-3/4T", "Mama's-6/12M", "Mama's-3/4T"]), "nur-kinder")
    g("eltern-kind-text + kind 110", familien_fehlt(["Rosa, Eltern Kind, Mutter M", "Rosa, Eltern Kind, Kind 110"]), "")
    g("110cm", familien_fehlt(["S", "110cm"]), "")
    g("kinder S", familien_fehlt(["Kinder S", "Kinder M"]), "nur-kinder")
    g("3M ist kein M", bool(ERW.search("Kind 3M")), False)
    g("nur Farbe = unklar (kein Eingriff)", familien_fehlt(["Rot", "Blau"]), "unklar")
    # Personalisiert
    g("pi xiu raus", bool(PERS_RAUS.search("Obsidian Pi Xiu Armband mit Sutra-Gravur")), True)
    for t in ("Buchstaben-Armband aus Edelstahl", "Armband «Just Breathe» · Edelstahl mit Gravur", "Graviertes Armband zum 12. Geburtstag"):
        g("pers bleibt " + t, bool(PERS_RAUS.search(t)), False)
    # Kochutensilien
    for t in ("24-teiliges Silikon Küchenhelfer-Set", "Kochlöffel-Set aus Holz, 5-teilig", "Teak Küchenutensilien 10er-Set", "Küchenhelfer-Set Teakholz",
              "2er-Set geschlitzte Wender aus Edelstahl"):
        g("set " + t, ist_set(t), True)
    for t in ("Spatel aus Akazienholz", "Fleischklopfer aus Edelstahl", "Ofenhandschuhe Baumwolle Silikon", "3-teiliges Backschüssel-Set",
              "Mini Backhelfer-Set Roségold · 5-teilig", "48-Pin Steak-Zartmacher", "Silikon-Kochschaufel mit Holzgriff", "Setzkasten"):
        g("kein set " + t, ist_set(t), False)
    g("material silikon+holzgriff", ko_material("Antihaft-Silikon-Spatel-Set mit Holzgriff"), "silikon")
    g("material teak", ko_material("Küchenhelfer-Set Teakholz"), "holz")
    g("material edelstahl", ko_material("6-teiliges Kochbesteck-Set aus Edelstahl"), "edelstahl")
    P = lambda t, s="ACTIVE", b=5, av=True: {"title": t, "status": s, "mediaCount": {"count": b}, "variants": {"nodes": [{"availableForSale": av}]}}
    top = ko_top12([P("24-teiliges Silikon Set"), P("Spatel aus Akazienholz"), P("Teak 10er-Set"), P("Stahl-Set 6-teilig", "DRAFT"),
                    P("Edelstahl-Set 7-teilig"), P("Silikon-Set 10-teilig", b=1), P("Silikon-Set 5-teilig")])
    g("ko reihum", [p["title"] for p in top], ["24-teiliges Silikon Set", "Teak 10er-Set", "Edelstahl-Set 7-teilig", "Silikon-Set 5-teilig"])
    # Einleitung: Weihnachtssatz nur bis 24.12., Rest bleibt, Block ersetzt statt verdoppelt
    a = intro_soll("kinder-familie-weihnachten", "de", 14.9, dt.date(2026, 12, 16))
    b = intro_soll("kinder-familie-weihnachten", "de", 14.9, dt.date(2026, 12, 27))
    g("xmas bis 24.12.", "Weihnachten" in a.split("Direktversand")[1], True)
    g("xmas weg ab 25.12.", "vor Weihnachten" in b, False)
    g("ab CHF", "ab chf 14.90" in a.lower(), True)
    rest = "<p>Alt</p>"
    eins = mit_intro(rest, a)
    g("rest bleibt", eins.endswith(rest), True)
    g("kein doppelter block", mit_intro(eins, b).count(MA), 1)
    g("ersetzt", mit_intro(eins, b) == b + rest, True)
    for h in INTRO:
        for s in ("de", "fr"):
            t = intro_soll(h, s, 15.9, dt.date(2026, 12, 16))
            g(f"{h}/{s} 4.90", "CHF 4.90" in t and "CHF 50" in t, True)
            g(f"{h}/{s} kein ß", "ß" in t, False)
            g(f"{h}/{s} html", html.unescape(re.sub("<[^>]+>", "", t)).count("{"), 0)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else "OK"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    if "--wache" in argv:
        return wache(gql, os.environ.get("FIX") == "1")
    if "--zurueck" in argv:
        s = json.load(open(os.path.join(SICH, "sicherung.json")))
        print(f"zurück: {len(s['intro'])} Einleitungen, {len(s['tags'])} Tags, {len(s['reihe'])} Reihenfolgen" + ("" if scharf else " (TROCKENLAUF, SCHARF=1)"))
        if not scharf:
            return 0
        for a in s["intro"]:
            _d(gql(M_CU, {"i": {"id": a["id"], "descriptionHtml": a["de_alt"]}}))
            dig, _ = fr_body(gql, a["id"])
            if a["fr_alt"]:
                gql(M_TRR, {"id": a["id"], "t": [{"key": "body_html", "locale": "fr", "value": a["fr_alt"], "translatableContentDigest": dig}]})
            else:
                gql('mutation($id:ID!){translationsRemove(resourceId:$id,translationKeys:["body_html"],locales:["fr"]){userErrors{message}}}', {"id": a["id"]})
        for t in s["tags"]:
            gql(M_TA, {"id": t["id"], "t": t["tags"]})
        for r in s["reihe"]:
            gql(M_RO, {"id": r["id"], "m": [{"id": pid, "newPosition": str(i)} for i, pid in enumerate(r["alt"][:250])]})
        return 0
    heute = dt.date.today()
    akt = plan(gql, heute)
    for a in akt:
        if a["art"] == "intro":
            print(f"\n== EINLEITUNG {a['h']} (ab CHF {chf(a['ab'])}, FR {'vorhanden' if a['fr_alt'] else 'FEHLT → neu mit Übersetzung des Restes'}) "
                  f"{'ÄNDERT' if a['aendert'] else 'schon aktuell'}")
            print("   DE:", re.sub("<[^>]+>", "", BLOCK.search(a["de_neu"]).group(0)))
            print("   FR:", re.sub("<[^>]+>", "", BLOCK.search(a["fr_neu"]).group(0)))
        elif a["art"] == "tag":
            print(f"   TAG RAUS [{a['grund']}] {a['h']}: {a['status'][:1]} {a['title'][:70]}  −{a['tags']}")
        else:
            print(f"\n== REIHE {a['h']} {'ÄNDERT' if a['aendert'] else 'schon richtig'}:")
            for i, t in enumerate(a["top_titel"]):
                print(f"   {i+1:2}. {t}")
    if not scharf:
        print("\nTROCKENLAUF — nichts geschrieben (SCHARF=1 zum Schreiben)")
        return 0
    os.makedirs(SICH, exist_ok=True)
    sich = {"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "intro": [{k: a[k] for k in ("h", "id", "de_alt", "fr_alt")} for a in akt if a["art"] == "intro" and a["aendert"]],
            "tags": [{k: a[k] for k in ("h", "id", "handle", "title", "grund", "tags")} for a in akt if a["art"] == "tag"],
            "reihe": [{"h": a["h"], "id": a["id"], "alt": a["alt"]} for a in akt if a["art"] == "reihe" and a["aendert"]]}
    if os.path.exists(os.path.join(SICH, "sicherung.json")):
        print("Sicherung existiert schon — wird NICHT überschrieben (Erststand bleibt)")
    else:
        json.dump(sich, open(os.path.join(SICH, "sicherung.json"), "w"), ensure_ascii=False, indent=1)
    for a in akt:
        if a["art"] == "intro" and a["aendert"]:
            intro_schreiben(gql, a)
        elif a["art"] == "tag":
            r = _d(gql(M_TR, {"id": a["id"], "t": a["tags"]}))["tagsRemove"]
            if r["userErrors"]:
                print("FEHLER", a["handle"], r["userErrors"]); return 3
        elif a["art"] == "reihe" and a["aendert"]:
            r = _d(gql(M_RO, {"id": a["id"], "m": [{"id": pid, "newPosition": str(i)} for i, pid in enumerate(a["top"])]}))["collectionReorderProducts"]
            if r["userErrors"]:
                print("FEHLER Reihe", r["userErrors"]); return 3
    print("geschrieben — Rücklesen in 25 s")
    time.sleep(25)
    return wache(gql, False)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
