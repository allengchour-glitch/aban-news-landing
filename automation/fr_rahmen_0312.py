#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_rahmen_0312.py — der französische Rahmen um den Kaufweg: Lieferart-Namen, Geschenkkarten-Leiste, Warenkorb, 404, Kontakt-Knopf (03.12.2026, Betreiber «maximum push bis jemand einkauft»).

HERKUNFT: Workflow wf_5533c3eb-6ab (7 Spähtrupps + Skeptiker), Skeptiker-Plan Punkt fr-1; Spähtrupp «Französisch» (Lieferart-Definitionen CH/LI ohne fr: 16 von 16, GEMESSEN 03.12.).
BEFUND: 4 von 31 Bestellungen seit 01.10. (13 %) kamen über /fr/-Seiten (#1046 und #1052 zuletzt); im französischen Kaufweg standen noch deutsche Stellen: die Lieferart-Namen in der Kasse
(«Standard», «Kostenloser Versand»), die Leiste «Geschenkkarte», der Warenkorb-Titel, die 404-Seite und der Kontakt-Knopf. NUR Übersetzungen (translationsRegister) — keine Theme-Datei.

  python3 automation/fr_rahmen_0312.py              # Trockenlauf: zählt und zeigt, was geschrieben würde (nur lesen)
  python3 automation/fr_rahmen_0312.py --live       # registriert (digest-basiert), Liste für den Rückweg nach dropship/fr-rahmen-0312-liste.json, liest zurück
  python3 automation/fr_rahmen_0312.py --zurueck    # entfernt genau diese Einträge wieder (translationsRemove)
  python3 automation/fr_rahmen_0312.py --selbsttest # ohne Netz

REGELN: Sie-Form («vous»), kein Eszett, KEINE neue Zusage (jeder französische Text sagt dasselbe wie der deutsche — Leiste «Geschenkkarte»: digital, kommt per E-Mail; keine Fristen, keine Preise ausser dem
bereits sichtbaren «dès CHF 25»). Bestehende fr-Übersetzungen werden NIE überschrieben (nur Lücken); ein Eintrag, dessen deutscher Wortlaut nicht mehr genau dem erwarteten entspricht (Digest/Text geändert),
wird übersprungen und gemeldet — nie geraten.
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
LISTE = os.path.join(REPO, "dropship", "fr-rahmen-0312-liste.json")

# Lieferart-Namen (DELIVERY_METHOD_DEFINITION, Schlüssel «name») → Französisch
LIEFER = {
    "Standard": "Livraison standard",
    "Standard Liechtenstein": "Livraison standard Liechtenstein",
    "Kostenloser Versand": "Livraison gratuite",
    "[Free Shipping]": "Livraison gratuite",
}

# Theme-Ressourcen (Live-Theme, Stand 03.12.2026): Ressource → {deutscher Wortlaut (gestrippt): Französisch}
THEME_ID = "214565814663"
THEME = {
    "gid://shopify/OnlineStoreThemeSectionGroup/header-group?theme_id=" + THEME_ID: {
        "🎁 Geschenkkarte ab CHF 25 – kommt sofort per E-Mail, ideal für kurzfristige Geschenke":
        "🎁 Carte cadeau dès CHF 25 – envoyée aussitôt par e-mail, idéale pour les cadeaux de dernière minute",
    },
    "gid://shopify/OnlineStoreThemeJsonTemplate/cart?theme_id=" + THEME_ID: {
        "Warenkorb": "Panier",
        "<h3>Das könnte dir auch gefallen</h3>": "<h3>Cela pourrait aussi vous plaire</h3>",
        "Alle anzeigen": "Tout afficher",
    },
    "gid://shopify/OnlineStoreThemeJsonTemplate/404?theme_id=" + THEME_ID: {
        "<h1>Seite nicht gefunden</h1>": "<h1>Page introuvable</h1>",
        "<p>Der Link ist womöglich fehlerhaft oder die Seite wurde entfernt.</p>": "<p>Le lien est peut-être erroné ou la page a été supprimée.</p>",
        "Weiter einkaufen": "Continuer vos achats",
    },
    "gid://shopify/OnlineStoreThemeJsonTemplate/page.contact?theme_id=" + THEME_ID: {
        "Anfrage senden": "Envoyer la demande",
    },
}

Q_LIEFER = ('query($a:String,$l:String!){ translatableResources(first:100, resourceType:DELIVERY_METHOD_DEFINITION, after:$a){ pageInfo{hasNextPage endCursor} '
            'nodes{ resourceId translatableContent{ key value digest } translations(locale:$l){ key value } } } }')
Q_EINE = 'query($i:ID!,$l:String!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:$l){ key value } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'
M_WEG = 'mutation($i:ID!,$k:[String!]!){ translationsRemove(resourceId:$i, translationKeys:$k, locales:["fr"]){ userErrors{ message field } } }'


def plane_lieferarten(knoten):
    """knoten: Liste von translatableResources-Knoten → (Plan, Fremde). Plan = [(resourceId, key, digest, deutsch, französisch)]; Fremde = Namen ohne Zuordnung (nur melden)."""
    plan, fremde = [], []
    for n in knoten:
        have = {t["key"] for t in n.get("translations") or []}
        for c in n.get("translatableContent") or []:
            if c["key"] != "name":
                continue
            v = (c["value"] or "").strip()
            if "name" in have:
                continue
            if v in LIEFER:
                plan.append((n["resourceId"], "name", c["digest"], v, LIEFER[v]))
            else:
                fremde.append(v)
    return plan, fremde


def plane_theme(rid, ressource, mapping):
    """ressource: Antwort von translatableResource → (Plan, nicht gefundene deutsche Wortlaute)."""
    plan = []
    have = {t["key"] for t in ressource.get("translations") or []}
    gefunden = set()
    for c in ressource.get("translatableContent") or []:
        v = (c["value"] or "").strip()
        if v in mapping:
            gefunden.add(v)
            if c["key"] not in have:
                plan.append((rid, c["key"], c["digest"], v, mapping[v]))
    return plan, sorted(set(mapping) - gefunden)


def pruefe_text(de, fr):
    """Rein: Gründe, warum der französische Text nicht geschrieben werden darf (leer = in Ordnung)."""
    g = []
    if "ß" in fr:
        g.append("Eszett")
    if not fr.strip():
        g.append("leer")
    if de.count("<") != fr.count("<") or de.count(">") != fr.count(">"):
        g.append("HTML-Zeichen weichen ab")
    for wort in ("nur noch", "seulement", "dernières pièces", "dernière chance", "offre limitée", "aujourd'hui seulement", "garanti avant", "avant noël"):
        if wort in fr.lower():
            g.append(f"neue Zusage «{wort}»")
    if "tu " in " " + fr.lower() + " " or " ton " in fr.lower() or " ta " in fr.lower():
        g.append("du-Form (Sie-Form verlangt)")
    return g


def alle_plaene(gql):
    """Liest live (nur lesen) → (plan, fremde, fehlende_ressourcen, fehlende_woerter)."""
    knoten, a = [], None
    while True:
        d = gql(Q_LIEFER, {"a": a, "l": "fr"})["translatableResources"]
        knoten += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        a = d["pageInfo"]["endCursor"]
    plan, fremde = plane_lieferarten(knoten)
    n_lief = len(plan)
    fehlende_res, fehlende_w = [], {}
    for rid, mapping in THEME.items():
        r = gql(Q_EINE, {"i": rid, "l": "fr"})["translatableResource"]
        if not r:
            fehlende_res.append(rid)
            continue
        p, fehlt = plane_theme(rid, r, mapping)
        plan += p
        if fehlt:
            fehlende_w[rid] = fehlt
    return plan, fremde, fehlende_res, fehlende_w, len(knoten), n_lief


def selbsttest():
    f = []
    ok = lambda b, t: b or f.append(t)
    kn = [{"resourceId": "r1", "translatableContent": [{"key": "name", "value": "Standard", "digest": "d1"}], "translations": []},
          {"resourceId": "r2", "translatableContent": [{"key": "name", "value": "Kostenloser Versand", "digest": "d2"}], "translations": [{"key": "name", "value": "schon"}]},
          {"resourceId": "r3", "translatableContent": [{"key": "name", "value": "Express Irgendwas", "digest": "d3"}], "translations": []},
          {"resourceId": "r4", "translatableContent": [{"key": "name", "value": "[Free Shipping]", "digest": "d4"}, {"key": "andere", "value": "Standard", "digest": "x"}], "translations": []}]
    plan, fremde = plane_lieferarten(kn)
    ok([p[0] for p in plan] == ["r1", "r4"], f"Lieferarten-Plan {plan}")
    ok(plan[0][4] == "Livraison standard" and plan[1][4] == "Livraison gratuite", "Übersetzungen der Lieferarten")
    ok(fremde == ["Express Irgendwas"], f"Fremde {fremde}")
    ok(all(p[1] == "name" for p in plan), "nur Schlüssel name")
    rid = "gid://shopify/OnlineStoreThemeJsonTemplate/cart?theme_id=" + THEME_ID
    res = {"translatableContent": [{"key": "a", "value": " Warenkorb ", "digest": "1"}, {"key": "b", "value": "<h3>Das könnte dir auch gefallen</h3>", "digest": "2"},
                                   {"key": "c", "value": "Alle anzeigen", "digest": "3"}], "translations": [{"key": "c", "value": "vorhanden"}]}
    p, fehlt = plane_theme(rid, res, THEME[rid])
    ok([x[1] for x in p] == ["a", "b"], f"Theme-Plan {p}")
    ok(fehlt == [], f"nichts Fehlendes {fehlt}")
    p2, fehlt2 = plane_theme(rid, {"translatableContent": [], "translations": []}, THEME[rid])
    ok(p2 == [] and len(fehlt2) == 3, f"Wortlaut weg → gemeldet {fehlt2}")
    # alle Texte bestehen die Textprüfung
    for ziel, de_fr in [("Lieferart", LIEFER)] + [(r.split("/")[-1], m) for r, m in THEME.items()]:
        for de, fr in de_fr.items():
            g = pruefe_text(de, fr)
            ok(not g, f"{ziel}: «{fr}» → {g}")
    # Prüfung schlägt an
    ok(pruefe_text("x", "Nur noch heute seulement"), "Knappheit nicht erkannt")
    ok(pruefe_text("x", "Straße"), "Eszett nicht erkannt")
    ok(pruefe_text("<h1>a</h1>", "<h1>b"), "HTML-Abweichung nicht erkannt")
    ok(pruefe_text("x", "Merci pour ton achat"), "du-Form nicht erkannt")
    ok(len(set(LIEFER.values())) == 3, "Lieferart-Werte")
    ok(sum(len(m) for m in THEME.values()) == 8, "8 Theme-Texte erwartet")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print("Selbsttest OK")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    live = "--live" in sys.argv
    if "--zurueck" in sys.argv:
        if not os.path.exists(LISTE):
            print("FR-RAHMEN: keine Liste — nichts zu entfernen")
            return 2
        eintraege = json.load(open(LISTE, encoding="utf-8"))
        je = {}
        for rid, key, _dig, _de, _fr in eintraege:
            je.setdefault(rid, []).append(key)
        for rid, keys in je.items():
            r = gql(M_WEG, {"i": rid, "k": keys})["translationsRemove"]
            print(f"  {rid.split('/')[-1][:60]}: {keys} → {'✗ ' + str(r['userErrors']) if r['userErrors'] else '✓ entfernt'}")
        return 0
    plan, fremde, fehlende_res, fehlende_w, n_kn, n_lief = alle_plaene(gql)
    print(f"{n_kn} Lieferart-Definitionen gelesen · {n_lief} ohne fr (zuordenbar) + {len(plan) - n_lief} Theme-Texte ohne fr")
    if fremde:
        print(f"  Lieferart-Namen OHNE Zuordnung (nicht geschrieben, bitte ansehen): {sorted(set(fremde))}")
    for r in fehlende_res:
        print(f"  Ressource fehlt: {r}")
    for r, w in fehlende_w.items():
        print(f"  Wortlaut nicht mehr gefunden in {r.split('/')[-1][:40]}: {w}")
    bad = []
    for rid, key, dig, de, fr in plan:
        g = pruefe_text(de, fr)
        print(f"  {rid.split('/')[-1][:44]:46} {key[:34]:36} «{de[:42]}» → «{fr[:60]}»" + (f"  ✗ {g}" if g else ""))
        if g:
            bad.append((rid, key, g))
    if bad:
        print("FR-RAHMEN: nichts geschrieben — Textprüfung schlug an:", bad)
        return 2
    if not live:
        print("TROCKEN — --live schreibt" if plan else "nichts zu tun")
        return 0
    if not plan:
        print("nichts zu tun")
        return 0
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} fr_rahmen_0312", flush=True)
    vorher = json.load(open(LISTE, encoding="utf-8")) if os.path.exists(LISTE) else []
    json.dump(vorher + [list(p) for p in plan], open(LISTE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fehler = 0
    for rid, key, dig, de, fr in plan:
        r = gql(M_REG, {"i": rid, "t": [{"locale": "fr", "key": key, "value": fr, "translatableContentDigest": dig}]})["translationsRegister"]
        if r["userErrors"]:
            fehler += 1
            print(f"  ✗ {rid.split('/')[-1][:40]} {key}: {r['userErrors']}")
    # zurücklesen
    knoten, a = [], None
    while True:
        d = gql(Q_LIEFER, {"a": a, "l": "fr"})["translatableResources"]
        knoten += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        a = d["pageInfo"]["endCursor"]
    p2, _ = plane_lieferarten(knoten)
    offen = len(p2)
    for rid, mapping in THEME.items():
        r = gql(Q_EINE, {"i": rid, "l": "fr"})["translatableResource"]
        if r:
            offen += len(plane_theme(rid, r, mapping)[0])
    print(f"  zurückgelesen: {len(plan)} geschrieben, {fehler} Fehler, noch ohne fr: {offen}")
    rc = 0 if fehler == 0 and offen == 0 else 3
    print(f"FERTIG rc={rc} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main())
