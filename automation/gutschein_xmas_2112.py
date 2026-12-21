#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gutschein_xmas_2112.py — «Zu spät für die Post?»: Geschenkkarte auf den Weihnachts-Landeseiten (21.12.2026, Betreiber «mach mehr verkäufe»).

BEFUND (dropship/MEHR-VERKAEUFE-2112.md): seit 18.12. 0 Käufe; die Produktseiten sagen «nicht vor dem 24. Dez.». Die Geschenkkarte
(/products/luxestyle-gutschein, CHF 25/50/100, kommt sofort per E-Mail) ist das einzige Produkt, das rechtzeitig ankommt — sie stand auf keiner
der Top-Landeseiten, in weihnachten-2026 auf Platz 5 hinter Plüsch-/Kostüm-Ware aus dem CH-Lager (Betreiber: «ch lager sind doofe produkten»).
Dazu: premium-schmuck versprach «Moissanite mit Zertifikat und Edelsteine» — alle diese Stücke sind DRAFT (gemessen 21.12.: 0 aktive).

  python3 automation/gutschein_xmas_2112.py                       Trockenlauf (zeigt Plan, schreibt nichts)
  SCHARF=1 python3 automation/gutschein_xmas_2112.py              Hebel 1 + Text-Fehler premium-schmuck: sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/gutschein_xmas_2112.py --nach-weihnachten   ab 25.12.: Hebel 1 zurück + Hebel 2 («für dich / Januar»-Satz, Sortierung)
  SCHARF=1 python3 automation/gutschein_xmas_2112.py --zurueck    alles zurück auf den Stand vor dem 21.12. (Sicherung)
  python3 automation/gutschein_xmas_2112.py --pruefen             Wache (nur lesen), Schlusszeile «GUTSCHEIN-XMAS: ok …» / «⚠️ GUTSCHEIN-XMAS: …»
  python3 automation/gutschein_xmas_2112.py --selbsttest          ohne Netz, mit Gegenproben

Sicherung: dropship/mehr-verkaeufe-2112/sicherung_gutschein_xmas.json (DE-Text, FR-Text, volle Reihenfolge, Sortierung je Kollektion — wird nie überschrieben).
Schreibstand: dropship/mehr-verkaeufe-2112/stand_gutschein_xmas.json (was geschrieben wurde; der Rückweg entfernt nur, was wir schrieben, wenn sich der Text seither geändert hat).
"""
import datetime
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
ORDNER = os.path.join(HIER, "..", "dropship", "mehr-verkaeufe-2112")
SICH = os.path.join(ORDNER, "sicherung_gutschein_xmas.json")
STAND = os.path.join(ORDNER, "stand_gutschein_xmas.json")

GK_HANDLE = "luxestyle-gutschein"
MARKE = "lx-gutschein-xmas-2112"
MARKE2 = "lx-nach-xmas-2512"
ALT_BLOCK = "<!--lx-vor-weihnachten-->"  # Block «Spielzeug ab Schweizer Lager kommt in 2–3 Werktagen» (16.12.) — CH-Lager nicht mehr bewerben, und ab 21.12. nachmittags zu spät
LETZTER_TAG = datetime.date(2026, 12, 24)
WN = "weihnachten-2026"
UHREN = "uhren-auswahl"
SCHMUCK = "premium-schmuck"
PYJAMA = "weihnachtspyjama-familie"
# Kollektionen mit Gutschein-Satz: 4 Top-Landeseiten + 2 ChatGPT-Landeseiten mit «vor Weihnachten nicht garantiert» (Hebel 3)
KOLL = [WN, SCHMUCK, UHREN, PYJAMA, "kinder-familien-looks", "kinder-familie-weihnachten"]
TIPP = {PYJAMA: ("Tipp: Geschenkkarte jetzt, Pyjama-Set im Januar.", "Astuce : la carte cadeau maintenant, le pyjama en janvier."),
        UHREN: ("Tipp: Geschenkkarte unter den Baum – die Uhr sucht sich die beschenkte Person selbst aus.",
                "Astuce : la carte cadeau sous le sapin – la personne choisit elle-même sa montre.")}


def block_de(h):
    t = TIPP.get(h, ("", ""))[0]
    # <p> ohne Attribut + Marke am <strong>: lx-collection-welten nimmt den ersten Teil mit «<p>» als Kopftext (gekürzt auf ganze Sätze, ~24 Wörter)
    # → die Lösung (Geschenkkarte) steht im ersten Satz nach der Frage, sonst schnitte die Kürzung sie ab.
    return (f'<p><strong class="{MARKE}">🎁 Zu spät für die Post?</strong> Schenke die <a href="/products/{GK_HANDLE}">digitale LuxeStyle-Geschenkkarte</a> '
            f'(CHF 25, 50 oder 100) – sie kommt sofort per E-Mail. Was du jetzt im Direktversand bestellst, kommt nicht mehr vor dem 24. Dezember an; '
            f'die Karte lässt sich ausdrucken und unter den Baum legen.{" " + t if t else ""}</p>')


def block_fr(h):
    t = TIPP.get(h, ("", ""))[1]
    return (f'<p><strong class="{MARKE}">🎁 Trop tard pour la poste ?</strong> Offrez la <a href="/fr/products/{GK_HANDLE}">carte cadeau numérique LuxeStyle</a> '
            f'(CHF 25, 50 ou 100) – elle arrive immédiatement par e-mail. Ce que vous commandez maintenant en expédition directe n’arrivera plus avant le 24 décembre ; '
            f'la carte peut être imprimée et posée sous le sapin.{" " + t if t else ""}</p>')


# Hebel 2 (ab 25.12.): ehrliches Lieferfenster statt Geschenk-Ton
NACH = {
    SCHMUCK: ("Für dich selbst oder als Nachgeschenk: Lieferung in die Schweiz meist in 10–20 Werktagen, das genaue Datum steht auf jeder Produktseite. TWINT, Klarna, 30 Tage Rückgabe.",
              "Pour vous ou en cadeau après les fêtes : livraison en Suisse généralement en 10–20 jours ouvrables, la date exacte figure sur chaque fiche produit. TWINT, Klarna, 30 jours pour retourner."),
    UHREN: ("Für dich selbst oder als Nachgeschenk: Lieferung in die Schweiz meist in 10–20 Werktagen, das genaue Datum steht auf jeder Produktseite. TWINT, Klarna, 30 Tage Rückgabe.",
            "Pour vous ou en cadeau après les fêtes : livraison en Suisse généralement en 10–20 jours ouvrables, la date exacte figure sur chaque fiche produit. TWINT, Klarna, 30 jours pour retourner."),
    PYJAMA: ("Für Weihnachten 2027 vormerken oder schon jetzt für gemütliche Winterabende: Lieferung meist in 10–20 Werktagen, das genaue Datum steht auf jeder Produktseite.",
             "À noter pour Noël 2027 ou dès maintenant pour les soirées d’hiver : livraison généralement en 10–20 jours ouvrables, la date exacte figure sur chaque fiche produit."),
    WN: ("Weihnachten 2026 ist vorbei – was hier steht, ist Restposten und Vorrat für Weihnachten 2027. Lieferung meist in 10–20 Werktagen, das genaue Datum steht auf jeder Produktseite.",
         "Noël 2026 est passé – ce qui reste ici, ce sont des fins de série et de quoi préparer Noël 2027. Livraison généralement en 10–20 jours ouvrables, la date exacte figure sur chaque fiche produit."),
}
UHREN_ALT = "meist 10–20 Werktage, vor Weihnachten nicht garantiert."
UHREN_NEU = "meist 10–20 Werktage."
SCHMUCK_ALT = "Premium-Schmuck mit feiner Verarbeitung — Moissanite-Schmuck mit Zertifikat und ausgewählte Stücke mit Edelsteinen."
SCHMUCK_NEU = "Schmuck mit feiner Verarbeitung — Ketten, Ohrringe und Armbänder in Gold- und Silberoptik, mit Perlen oder Zirkonia."
SCHMUCK_ALT_FR = "bijoux premium à la finition soignée — bijoux en moissanite avec certificat et pièces choisies avec pierres précieuses."
SCHMUCK_NEU_FR = "des bijoux à la finition soignée — colliers, boucles d’oreilles et bracelets façon or et argent, avec perles ou zircons."
UHREN_FR_VOLL = ("<p>Notre sélection de montres : modèles à quartz, en bois et chronographes dès CHF 17.90. Les détails de chaque montre figurent sur sa fiche produit.</p>"
                 "<p>Expédition directe depuis l’Asie : généralement 10–20 jours ouvrables, livraison avant Noël non garantie. 30 jours pour retourner. "
                 "Paiement avec TWINT, carte, PayPal ou Klarna.</p>")
VERSPRECHEN = ("moissanit", "edelstein", "zertifikat")  # Kollektionstext darf das nur sagen, wenn ein aktives Produkt der Kollektion es im Titel trägt
NICHT_OBEN = ("profil-ch-lager", "ch-lager", "kostuem", "pluesch")


def gql(q, v=None):
    from kaufwille_zeile import gql as g
    return g(q, v)


# ---------- reine Funktionen (Selbsttest) ----------
def block_weg(html, marke):
    # Ein Absatz <p class="MARKE">…</p> (kein Kommentar-Paar: die Anlass-Wache setzt ihren Satz hinter das ERSTE </p> — er darf nie zwischen zwei Marken landen)
    m = re.escape(marke)
    return re.sub(r'(<p class="' + m + r'">|<p><strong class="' + m + r'">).*?</p>\n?', "", html, flags=re.S)


def altblock_weg(html):
    """<!--lx-vor-weihnachten--><p>…</p> am Anfang entfernen (nur der erste Absatz nach der Marke)."""
    i = html.find(ALT_BLOCK)
    if i < 0:
        return html
    j = html.find("</p>", i)
    return html[:i] + html[j + 4:] if j > 0 else html


INTRO_ENDE = "<!--/lx-landing-intro-1612-->"  # kollektion_landing_1612.py hält seinen Block vorn (FIX täglich) → unser Absatz direkt dahinter, sonst schiebt er täglich um


def mit_block(html, block, marke):
    rest = altblock_weg(block_weg(html, marke))
    if rest.startswith("<!--lx-landing-intro-1612-->") and INTRO_ENDE in rest:
        j = rest.index(INTRO_ENDE) + len(INTRO_ENDE)
        if rest[j:j + 1] == "\n":
            j += 1
        return rest[:j] + block + rest[j:]
    return block + rest


def zielordnung(nodes, gk_id, n_oben=48):
    """Geschenkkarte zuerst, dann aktive Ware ohne CH-Lager/Kostüm/Plüsch in alter Reihenfolge — nur die Spitze (n_oben)."""
    ist = [n["id"] for n in nodes]
    gut = [n["id"] for n in nodes if n["id"] != gk_id and n["status"] == "ACTIVE" and not any(t in n["tags"] for t in NICHT_OBEN)
           and not re.search(r"plusch|kostum", n["handle"])]
    spitze = ([gk_id] if gk_id in ist else []) + gut[:n_oben - 1]
    return spitze + [i for i in ist if i not in set(spitze)]


def moves_fuer(ist, soll):
    k = 0
    while k < min(len(ist), len(soll)) and ist[k] == soll[k]:
        k += 1
    if k == len(soll):
        return []
    pos = {p: i for i, p in enumerate(ist)}
    letzte = max((i for i, p in enumerate(soll) if pos.get(p) != i), default=-1)
    return [{"id": soll[i], "newPosition": str(i)} for i in range(k, letzte + 1)]


def versprechen_ohne_ware(text, aktive_titel):
    t = re.sub(r"<[^>]+>", " ", text or "").lower()
    alle = " ".join(aktive_titel).lower()
    return [w for w in VERSPRECHEN if w in t and w not in alle]


def phase(heute):
    return "xmas" if heute <= LETZTER_TAG else "danach"


def heute_zh():
    return (datetime.datetime.utcnow() + datetime.timedelta(hours=1)).date()


# ---------- Shop lesen / schreiben ----------
Q_K = ('query($h:String!){collectionByHandle(handle:$h){id handle sortOrder ruleSet{rules{column}} descriptionHtml '
       'translations(locale:"fr"){key value outdated}}}')


def koll(h):
    return gql(Q_K, {"h": h})["collectionByHandle"]


def koll_produkte(h):
    out, cur = [], None
    while True:
        d = gql('query($h:String!,$a:String){collectionByHandle(handle:$h){products(first:100,after:$a){pageInfo{hasNextPage endCursor} '
                'nodes{id handle title status tags}}}}', {"h": h, "a": cur})["collectionByHandle"]["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]


def fr_body(c):
    return next((t["value"] for t in c["translations"] if t["key"] == "body_html"), None)


def gk():
    return gql('query($h:String!){productByHandle(handle:$h){id status variants(first:5){nodes{availableForSale}}}}', {"h": GK_HANDLE})["productByHandle"]


def de_schreiben(cid, html):
    r = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id} userErrors{field message}}}', {"i": {"id": cid, "descriptionHtml": html}})
    if r["collectionUpdate"]["userErrors"]:
        raise SystemExit(f"collectionUpdate {r['collectionUpdate']['userErrors']}")


def sort_schreiben(cid, s):
    r = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id sortOrder} userErrors{field message}}}', {"i": {"id": cid, "sortOrder": s}})
    if r["collectionUpdate"]["userErrors"]:
        raise SystemExit(f"collectionUpdate sort {r['collectionUpdate']['userErrors']}")


def fr_schreiben(cid, html):
    tc = gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}', {"i": cid})["translatableResource"]["translatableContent"]
    dg = next(t["digest"] for t in tc if t["key"] == "body_html")
    r = gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}',
            {"i": cid, "t": [{"key": "body_html", "locale": "fr", "value": html, "translatableContentDigest": dg}]})
    if r["translationsRegister"]["userErrors"]:
        raise SystemExit(f"translationsRegister {r['translationsRegister']['userErrors']}")


def fr_entfernen(cid):
    gql('mutation($i:ID!){translationsRemove(resourceId:$i,translationKeys:["body_html"],locales:["fr"]){userErrors{message}}}', {"i": cid})


def umordnen(cid, soll):
    ist = [n["id"] for n in koll_produkte_ids(cid)]
    m = moves_fuer(ist, [p for p in soll if p in set(ist)] + [p for p in ist if p not in set(soll)])
    for s in range(0, len(m), 250):
        r = gql('mutation($id:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$id,moves:$m){job{id} userErrors{field message}}}',
                {"id": cid, "m": m[s:s + 250]})["collectionReorderProducts"]
        if r["userErrors"]:
            raise SystemExit(f"Reorder {r['userErrors']}")
        time.sleep(4)
    return len(m)


def koll_produkte_ids(cid):
    out, cur = [], None
    while True:
        d = gql('query($i:ID!,$a:String){collection(id:$i){products(first:100,after:$a){pageInfo{hasNextPage endCursor} nodes{id}}}}',
                {"i": cid, "a": cur})["collection"]["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]


def sichern():
    if os.path.exists(SICH):
        return json.load(open(SICH))
    s = {"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "koll": {}}
    for h in KOLL:
        c = koll(h)
        s["koll"][h] = {"id": c["id"], "sortOrder": c["sortOrder"], "de": c["descriptionHtml"], "fr": fr_body(c),
                        "fr_outdated": next((t["outdated"] for t in c["translations"] if t["key"] == "body_html"), None),
                        "order": [n["id"] for n in koll_produkte(h)] if h in (WN, UHREN) else None}
    os.makedirs(ORDNER, exist_ok=True)
    json.dump(s, open(SICH, "w"), ensure_ascii=False, indent=1)
    return s


def plan_hebel1(s):
    p = []
    for h in KOLL:
        k = s["koll"][h]
        de = mit_block(k["de"], block_de(h), MARKE)
        if h == SCHMUCK:
            de = de.replace(SCHMUCK_ALT, SCHMUCK_NEU)
        fr = None
        if h == UHREN and not k["fr"]:
            fr = block_fr(h) + UHREN_FR_VOLL
        elif k["fr"]:
            fr = mit_block(k["fr"], block_fr(h), MARKE)
            if h == SCHMUCK:
                fr = fr.replace(SCHMUCK_ALT_FR, SCHMUCK_NEU_FR)
        p.append((h, de, fr))
    return p


def anwenden(scharf):
    s = sichern()
    g = gk()
    if g["status"] != "ACTIVE" or not any(v["availableForSale"] for v in g["variants"]["nodes"]):
        raise SystemExit("Geschenkkarte nicht kaufbar — abgebrochen")
    alt_stand = json.load(open(STAND)) if os.path.exists(STAND) else {}
    stand = {"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "de": {}, "fr": {}, "uhren_gk_neu": bool(alt_stand.get("uhren_gk_neu")), "sort": {}}
    for h, de, fr in plan_hebel1(s):
        print(f"{h}: DE {len(s['koll'][h]['de'])}→{len(de)} Zeichen, FR {'neu' if fr else '—'}")
        if scharf:
            de_schreiben(s["koll"][h]["id"], de); stand["de"][h] = de
            if fr:
                fr_schreiben(s["koll"][h]["id"], fr); stand["fr"][h] = fr
    # weihnachten-2026: Geschenkkarte oben, CH-Lager/Kostüm/Plüsch aus den ersten 48
    nodes = koll_produkte(WN)
    soll = zielordnung(nodes, g["id"])
    print(f"{WN}: {len(moves_fuer([n['id'] for n in nodes], soll))} Moves (Spitze 48)")
    # uhren-auswahl: Geschenkkarte hinzufügen und an Platz 1
    u = s["koll"][UHREN]
    if g["id"] not in (u["order"] or []):
        print(f"{UHREN}: Geschenkkarte hinzufügen + Platz 1")
    # premium-schmuck: Sortierung BEST_SELLING statt neueste ungetestete Importe zuerst
    print(f"{SCHMUCK}: sortOrder {s['koll'][SCHMUCK]['sortOrder']} → BEST_SELLING")
    if not scharf:
        print("Trockenlauf — nichts geschrieben (SCHARF=1 zum Schreiben)")
        return 0
    print("  Moves geschrieben:", umordnen(s["koll"][WN]["id"], soll))
    if g["id"] not in [n["id"] for n in koll_produkte_ids(u["id"])]:
        r = gql('mutation($i:ID!,$p:[ID!]!){collectionAddProducts(id:$i,productIds:$p){userErrors{field message}}}', {"i": u["id"], "p": [g["id"]]})
        if r["collectionAddProducts"]["userErrors"]:
            raise SystemExit(f"collectionAddProducts {r['collectionAddProducts']['userErrors']}")
        stand["uhren_gk_neu"] = True
        time.sleep(3)
    print("  uhren Moves:", umordnen(u["id"], [g["id"]] + [i for i in (u["order"] or []) if i != g["id"]]))
    sort_schreiben(s["koll"][SCHMUCK]["id"], "BEST_SELLING"); stand["sort"][SCHMUCK] = "BEST_SELLING"
    json.dump(stand, open(STAND, "w"), ensure_ascii=False, indent=1)
    time.sleep(5)
    return pruefen(ausgabe=True)


def zurueck_hebel1(s, stand, nur_xmas):
    """Unseren Block entfernen. Text unverändert seit unserem Schreiben → Original aus der Sicherung (inkl. lx-vor-weihnachten), sonst nur Block weg."""
    for h in KOLL:
        k, c = s["koll"][h], koll(h)
        de_ist = c["descriptionHtml"]
        if nur_xmas:
            neu = block_weg(de_ist, MARKE)
            neu = altblock_weg(neu)  # Lieferhinweis «vor Weihnachten» ist nach dem 24.12. überholt
        else:
            neu = k["de"] if de_ist == stand.get("de", {}).get(h) else block_weg(de_ist, MARKE).replace(SCHMUCK_NEU, SCHMUCK_ALT)
        if neu != de_ist:
            de_schreiben(k["id"], neu)
        fr_ist = fr_body(koll(h))
        if h == UHREN and not k["fr"]:
            if nur_xmas and fr_ist:
                fr_schreiben(k["id"], altblock_weg(block_weg(fr_ist, MARKE)))
            elif fr_ist:
                fr_entfernen(k["id"])
        elif fr_ist:
            if nur_xmas:
                fr_neu = altblock_weg(block_weg(fr_ist, MARKE))
            else:
                fr_neu = k["fr"] if fr_ist == stand.get("fr", {}).get(h) else block_weg(fr_ist, MARKE).replace(SCHMUCK_NEU_FR, SCHMUCK_ALT_FR)
            fr_schreiben(k["id"], fr_neu)
        print(f"{h}: Block weg (DE{' + FR' if fr_ist else ''})")
    g = gk()
    if stand.get("uhren_gk_neu"):
        gql('mutation($i:ID!,$p:[ID!]!){collectionRemoveProducts(id:$i,productIds:$p){userErrors{message}}}', {"i": s["koll"][UHREN]["id"], "p": [g["id"]]})
        print(f"{UHREN}: Geschenkkarte entfernt")


def nach_weihnachten(scharf):
    s, stand = json.load(open(SICH)), json.load(open(STAND))
    if not scharf:
        print("Trockenlauf: Gutschein-Block weg (6 Kollektionen DE/FR), Geschenkkarte aus uhren-auswahl, Hebel-2-Satz in 4 Kollektionen")
        return 0
    zurueck_hebel1(s, stand, nur_xmas=True)
    for h, (de_s, fr_s) in NACH.items():
        c = koll(h)
        de = c["descriptionHtml"].replace(UHREN_ALT, UHREN_NEU) if h == UHREN else c["descriptionHtml"]
        de = mit_block(de, f'<p><strong class="{MARKE2}">Nach Weihnachten:</strong> {de_s}</p>', MARKE2)
        de_schreiben(c["id"], de)
        fr = fr_body(koll(h))
        if fr:
            fr = fr.replace(", livraison avant Noël non garantie.", ".")
            fr_schreiben(c["id"], mit_block(fr, f'<p><strong class="{MARKE2}">Après Noël :</strong> {fr_s}</p>', MARKE2))
        print(f"{h}: Hebel-2-Satz gesetzt")
    stand["nach_xmas"] = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
    json.dump(stand, open(STAND, "w"), ensure_ascii=False, indent=1)
    return pruefen(ausgabe=True)


def zurueck(scharf):
    s, stand = json.load(open(SICH)), json.load(open(STAND))
    if not scharf:
        print("Trockenlauf: Texte/Reihenfolge/Sortierung zurück auf Sicherung", s["stand"])
        return 0
    zurueck_hebel1(s, stand, nur_xmas=False)
    for h in NACH:
        c = koll(h)
        if MARKE2 in c["descriptionHtml"]:
            de_schreiben(c["id"], block_weg(c["descriptionHtml"], MARKE2))
    print(WN, "Moves:", umordnen(s["koll"][WN]["id"], s["koll"][WN]["order"]))
    sort_schreiben(s["koll"][SCHMUCK]["id"], s["koll"][SCHMUCK]["sortOrder"])
    print("zurück fertig")
    return 0


# ---------- Wache ----------
def pruefen(ausgabe=False, heute=None):
    heute = heute or heute_zh()
    ph, f, info = phase(heute), [], []
    g = gk()
    for h in KOLL:
        c = koll(h)
        de, fr = c["descriptionHtml"], fr_body(c) or ""
        hat = MARKE in de
        if ph == "xmas" and not hat:
            f.append(f"{h}: Gutschein-Satz fehlt")
        if ph == "danach" and (hat or MARKE in fr):
            f.append(f"{h}: Gutschein-Satz steht noch (nach 24.12. → --nach-weihnachten)")
        if fr and hat and MARKE not in fr:
            f.append(f"{h}: FR ohne Gutschein-Satz")
        if h in (SCHMUCK, UHREN, PYJAMA, WN):
            titel = [n["title"] for n in koll_produkte(h) if n["status"] == "ACTIVE"]
            ov = versprechen_ohne_ware(de, titel)
            if ov:
                f.append(f"{h}: Text verspricht {ov}, kein aktives Produkt dazu")
            if h in (WN, UHREN):
                ist = koll_produkte_ids(c["id"])
                if ph == "xmas" and (not ist or ist[0]["id"] != g["id"]):
                    f.append(f"{h}: Geschenkkarte nicht auf Platz 1")
                if ph == "danach" and h == UHREN and any(n["id"] == g["id"] for n in ist):
                    f.append(f"{UHREN}: Geschenkkarte steht noch drin")
    if ph == "xmas" and (g["status"] != "ACTIVE" or not any(v["availableForSale"] for v in g["variants"]["nodes"])):
        f.append("Geschenkkarte nicht kaufbar")
    zeile = (f"⚠️ GUTSCHEIN-XMAS: {'; '.join(f)}" if f else
             f"GUTSCHEIN-XMAS: ok ({ph}, {len(KOLL)} Kollektionen geprüft, Geschenkkarte {'kaufbar' if g['status'] == 'ACTIVE' else g['status']})")
    print(zeile)
    return 1 if f else 0


def selbsttest():
    fe, zahl = [], [0]

    def ok(n, ist, soll):
        zahl[0] += 1
        if ist != soll:
            fe.append(f"{n}: {ist!r} ≠ {soll!r}")
    alt = ALT_BLOCK + "<p>Spielzeug ab Schweizer Lager 2–3 Werktage</p><p>Rest</p>"
    ok("Altblock weg", altblock_weg(alt), "<p>Rest</p>")
    ok("ohne Altblock unverändert (Gegenprobe)", altblock_weg("<p>Rest</p>"), "<p>Rest</p>")
    b = block_de(UHREN)
    neu = mit_block(alt, b, MARKE)
    ok("Block vorn", neu.startswith(f'<p><strong class="{MARKE}">'), True)
    ok("Kopftext-Regel: Block-Teil enthält '<p>'", "<p>" in b.split("</p>")[0], True)
    ok("Altformat (class am <p>) wird auch entfernt", block_weg('<p class="' + MARKE + '">x</p><p>R</p>', MARKE), "<p>R</p>")
    ok("Geschenkkarte im 2. Satz (Kopf-Kürzung)", re.sub("<[^>]+>", "", b).split(". ")[0].count("Geschenkkarte"), 1)
    ok("Block hinter Landing-Intro", mit_block("<!--lx-landing-intro-1612--><p>I</p><!--/lx-landing-intro-1612-->\n<p>R</p>", b, MARKE),
       "<!--lx-landing-intro-1612--><p>I</p><!--/lx-landing-intro-1612-->\n" + b + "<p>R</p>")
    anl = neu.replace("</p>", '</p><p data-lux-anlass="x">Satz</p>', 1)
    ok("Anlass-Satz hinter erstem </p> überlebt Block weg", block_weg(anl, MARKE), '<p data-lux-anlass="x">Satz</p><p>Rest</p>')
    ok("Block einmal (idempotent)", mit_block(neu, b, MARKE).count(MARKE), 1)
    ok("Block weg → Rest", block_weg(neu, MARKE), "<p>Rest</p>")
    ok("Block nennt 25/50/100 + Link", ("CHF 25, 50 oder 100" in b, f"/products/{GK_HANDLE}" in b), (True, True))
    ok("FR-Link mit /fr/", f"/fr/products/{GK_HANDLE}" in block_fr(PYJAMA), True)
    ok("Pyjama-Tipp", "Pyjama-Set im Januar" in block_de(PYJAMA), True)
    nodes = [{"id": "a", "handle": "kostum-x", "status": "ACTIVE", "tags": ["kostuem"]}, {"id": "b", "handle": "girlande", "status": "ACTIVE", "tags": []},
             {"id": "c", "handle": "hut-aus-plusch", "status": "ACTIVE", "tags": []}, {"id": "g", "handle": GK_HANDLE, "status": "ACTIVE", "tags": []},
             {"id": "d", "handle": "baer", "status": "ACTIVE", "tags": ["profil-ch-lager"]}, {"id": "e", "handle": "kugel", "status": "DRAFT", "tags": []},
             {"id": "f", "handle": "kerze", "status": "ACTIVE", "tags": []}]
    z = zielordnung(nodes, "g", 3)
    ok("Zielordnung Spitze", z[:3], ["g", "b", "f"])
    ok("Zielordnung vollständig", sorted(z), sorted(n["id"] for n in nodes))
    ok("Moves: gleiche Ordnung → 0", moves_fuer(list("abc"), list("abc")), [])
    m = moves_fuer(list("abcd"), list("cabd"))
    ok("Moves: c nach vorn", [x["id"] for x in m], ["c", "a", "b"])
    ok("Versprechen ohne Ware", versprechen_ohne_ware("<p>Moissanite mit Zertifikat</p>", ["Ring Gold"]), ["moissanit", "zertifikat"])
    ok("Versprechen mit Ware (Gegenprobe)", versprechen_ohne_ware("<p>Moissanit</p>", ["Moissanit-Ring"]), [])
    ok("Schmuck-Text ohne Versprechen", versprechen_ohne_ware(SCHMUCK_NEU, []), [])
    ok("Phase 24.12.", phase(datetime.date(2026, 12, 24)), "xmas")
    ok("Phase 25.12.", phase(datetime.date(2026, 12, 25)), "danach")
    ok("Uhren-Satz ersetzbar", UHREN_ALT in "Direktversand aus Asien: meist 10–20 Werktage, vor Weihnachten nicht garantiert. 30", True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fe) if fe else f"OK ({zahl[0]} Prüfungen)"))
    return 1 if fe else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    scharf = os.environ.get("SCHARF") == "1"
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--pruefen" in a:
        sys.exit(pruefen())
    if "--nach-weihnachten" in a:
        sys.exit(nach_weihnachten(scharf))
    if "--zurueck" in a:
        sys.exit(zurueck(scharf))
    sys.exit(anwenden(scharf))
