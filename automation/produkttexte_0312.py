#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""produkttexte_0312.py — vier kleine, belegte Textfehler auf Produktseiten (03.12.2026, Top-Landeseiten-QA, Bündel B26, Nachprüfung am Live-Stand und an der Admin-API).

  · Gaming-Mauspad XXL «mit Motiv zur Wahl»: der Text beschreibt EIN Pad («misst 40 × 60 cm … Pflanzen- und Blumenmuster»), die Seite bietet 5 Motive × 5 Grössen (40 × 60 bis 50 × 80 cm), vorgewählt «Dunkle Geometrie».
  · «Plüsch Alligator»: Beschreibung nur «1 Stück», Titel ohne Grösse (Nachbarn «Plüsch Hai 29 cm», «Plüsch Elefant 20 cm»); das Datenblatt der Seite sagt «Masse: 30cm», Marke Unitoys, Farbe grün.
  · «Boho Resort-Set»: «9 Farben» im Text, Wähler und Auswahl haben 8; im Datenblatt steht «Hellgrau» (nicht wählbar; der Wähler hat «Hellgrün»). DE und FR (FR-Übersetzung aktuell, wird mit neuem Digest nachgezogen).
  · «Weihnachts-Dekoration Acryl-Kristallzweig»: «ist als Weidenzweig-Schere gestaltet» (Maschinenübersetzung, «Schere» ist Unsinn).
  · «Latein-Tanzstiefel» (nachmittags ergänzt, B43/B44): erster Satz «Latinen-Tanzstiefel mit weichem Sohlen …» und Stichpunkt «Speziell für Latinen-Tanz …»; der Titel wurde schon mit `titel_korrektur_0312.py` korrigiert.
Erneuter Lauf ist sicher: was schon im Zielzustand steht, wird nicht angefasst und der Vorher-Zustand im Ledger NICHT überschrieben (das war bis zur Ergänzung der Tanzstiefel anders).
Nur diese Sätze; Editor-/Preis-/Lieferangaben bleiben. Vorher-Zustand je Produkt im Ledger `dropship/produkttexte-0312.json`; Rückweg `--zurueck` (stellt Titel und Beschreibung wieder her; FR: vorherigen Text neu registrieren).

  python3 automation/produkttexte_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/produkttexte_0312.py      # schreibt, liest zurück
  SCHARF=1 python3 automation/produkttexte_0312.py --zurueck
  python3 automation/produkttexte_0312.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "produkttexte-0312.json")

S = "[   ]"      # schmales/normales Leerzeichen, wie in den Lieferantentexten
H = "[‑-]"            # geschützter Bindestrich oder normaler

PLAN = [
    {"handle": "mauspad-mit-us-dollar-muster-40-60-cm-628900", "id": "gid://shopify/Product/16638858232199", "titel": None,
     "de": [(re.compile(r"Das rechteckige Pad misst 40" + S + "cm" + S + "×" + S + "60" + S + "cm und ist aus zweiter Generation Diatom" + H + r"Oil gefertigt\. Das Pflanzen" + H + r" und Blumenmuster wird im modernen, simplen Stil gedruckt\."),
             "Das rechteckige Pad gibt es in fünf Motiven (Dunkle Geometrie, Sternennacht, Blumen, Weltkarte, Höhenlinien) und fünf Grössen von 40 × 60 bis 50 × 80 cm. Das gewählte Motiv wird im modernen, schlichten Stil gedruckt.", "fünf Motiven"),
            (re.compile(" und ist aus zweiter Generation Diatom" + H + "Oil gefertigt"), "", "50 × 80 cm. Das gewählte Motiv")],
     "fr": None},
    {"handle": "plusch-alligator-fga88595", "id": "gid://shopify/Product/15470078394753", "titel": ("Plüsch Alligator", "Plüsch Alligator 30 cm"),
     "de": [(re.compile(r"^<p>1 Stück</p><h4>Details</h4>"), "<p>Plüsch-Alligator von Unitoys in Grün, ca. 30 cm. Lieferumfang: 1 Stück.</p><h4>Details</h4>")],
     "fr": None},
    {"handle": "boho-resort-set-2-teilig-sommer-kollektion-2026-top-hose", "id": "gid://shopify/Product/15413083242881", "titel": None,
     "de": [(re.compile(r"🎨 9 Farben · Grössen S–5XL"), "🎨 8 Farben · Grössen S–5XL"),
            (re.compile(r"Weiss, Schwarz, Hellgrau, Pink, Orangerot, Weinrot, Dunkelblau, Hellblau u\. a\."), "Weiss, Schwarz, Pink, Orangerot, Weinrot, Dunkelblau, Hellblau, Hellgrün")],
     "fr": [(re.compile(r"🎨 9 couleurs · Tailles S–5XL"), "🎨 8 couleurs · Tailles S–5XL"),
            (re.compile(r"Blanc, Noir, Gris clair, Rose, Orange" + H + r"rouge, Bordeaux, Bleu foncé, Bleu clair, etc\."), "Blanc, Noir, Rose, Orange‑rouge, Bordeaux, Bleu foncé, Bleu clair, Vert clair")]},
    {"handle": "weihnachts-dekoration-acryl-kristallzweig-612400", "id": "gid://shopify/Product/16603987476871", "titel": None,
     "de": [(re.compile(r"ist als Weidenzweig-Schere gestaltet\."), "ist als Weidenzweig gestaltet.")],
     "fr": None},
    # 03.12. nachmittags (B43/B44): der Titel wurde mit `titel_korrektur_0312.py` zu «Latein-Tanzstiefel mit weichen Sohlen»; die Beschreibung trug denselben Fehler im ersten Satz und «Latinen-Tanz» in der Stichpunktliste.
    {"handle": "latinen-tanzstiefel-mit-weichem-sohlen-832000", "id": "gid://shopify/Product/15453894115713", "titel": None,
     "de": [(re.compile(r"^<p>Latinen-Tanzstiefel mit weichem Sohlen eignen sich ideal"), "<p>Latein-Tanzstiefel mit weichen Sohlen eignen sich ideal"),
            (re.compile(r"<li>Speziell für Latinen-Tanz und Fitness-Training</li>"), "<li>Speziell für Lateintanz und Fitness-Training</li>")],
     "fr": None},
    # 03.12. mittags (B26, Nachprüfung 10:35 UTC): Fliesstext und Stichpunkte nennen die rohen Lieferanten-Farbwörter (Hellrosa, Apricot, Kaffee, Tiefrosa) und «XXL»; die Auswahl hat Rosa, Aprikose, Braun, Dunkelrosa und «2XL».
    # Die Faktenzeile «Farbe:» spiegelt die Optionen schon; der Fliesstext nicht. FR wird mit neuem Digest nachgezogen (sonst «veraltet»).
    {"handle": "elegante-damenbluse-mit-ruschen-und-knopfleist-606400", "id": "gid://shopify/Product/15447929389441", "titel": None,
     "de": [(re.compile(r"darunter Hellrosa, Apricot, Weiss, Rot, Schwarz, Kaffee, Himmelblau, Tiefrosa und Khaki,"), "darunter Rosa, Aprikose, Weiss, Rot, Schwarz, Braun, Himmelblau, Dunkelrosa und Khaki,"),
            (re.compile(r"in Grössen von XS bis XXL verfügbar"), "in Grössen von XS bis 2XL verfügbar"),
            (re.compile(r"<li>Erhältlich in neun attraktiven Farben: Hellrosa, Apricot, Weiss, Rot, Schwarz, Kaffee, Himmelblau, Tiefrosa, Khaki\.</li>"), "<li>Erhältlich in neun attraktiven Farben: Rosa, Aprikose, Weiss, Rot, Schwarz, Braun, Himmelblau, Dunkelrosa, Khaki.</li>"),
            (re.compile(r"<li>Verfügbare Grössen: XS, S, M, L, XL, XXL\.</li>"), "<li>Verfügbare Grössen: XS, S, M, L, XL, 2XL.</li>")],
     "fr": [(re.compile(r"dont rose clair, abricot, blanc, rouge, noir, café, bleu ciel, rose profond et kaki,"), "dont rose, abricot, blanc, rouge, noir, brun, bleu ciel, rose foncé et kaki,"),
            (re.compile(r"dans les tailles de XS à XXL"), "dans les tailles de XS à 2XL"),
            (re.compile(r"rose clair, abricot, blanc, rouge, noir, café, bleu ciel, rose profond, kaki\.</li>"), "rose, abricot, blanc, rouge, noir, brun, bleu ciel, rose foncé, kaki.</li>"),
            (re.compile(r"Tailles disponibles" + S + r": XS, S, M, L, XL, XXL\.</li>"), "Tailles disponibles\u202f: XS, S, M, L, XL, 2XL.</li>")]},
    # B26: «besteht aus Stoff» im Text, im Datenblatt «Material: Kunststoff, Metall» (zwei Lieferantenangaben zum selben Produkt) → beide Angaben nennen. Keine FR-Übersetzung vorhanden.
    {"handle": "usb-gewitterwolken-licht-mit-app-musik-sync-105984", "id": "gid://shopify/Product/15450831520129", "titel": None,
     "de": [(re.compile(r"<strong>Material:</strong> Kunststoff, Metall</li>"), "<strong>Material:</strong> Stoff, Kunststoff, Metall</li>")],
     "fr": None},
]

Q_P = 'query($i:ID!){ product(id:$i){ id handle title descriptionHtml } }'
M_P = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'
Q_TR = 'query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'


def anwenden(text, paare):
    """Jede Regel muss GENAU einmal treffen (oder schon im Zielzustand stehen). Wirft ValueError."""
    for regel in paare:
        rx, neu = regel[0], regel[1]
        ziel = regel[2] if len(regel) > 2 else neu     # Merkmal «schon im Zielzustand» (Standard: der Ersatz selbst)
        n = len(rx.findall(text))
        if n == 1:
            text = rx.sub(lambda m: neu, text, count=1)
        elif n == 0 and ziel and ziel in text:
            continue
        else:
            raise ValueError(f"{n}× statt 1×: {rx.pattern[:70]!r}")
    return text


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
        except ValueError:
            return
        f.append(f"{name}: hätte ValueError werfen müssen")
    mp = PLAN[0]["de"]
    t = "<p>Für den Arbeitsplatz. Das rechteckige Pad misst 40 cm × 60 cm und ist aus zweiter Generation Diatom‑Oil gefertigt. Das Pflanzen‑ und Blumenmuster wird im modernen, simplen Stil gedruckt. Lieferumfang: 1x.</p>"
    neu = anwenden(t, mp)
    gleich("Mauspad: neuer Satz", "fünf Motiven" in neu and "Pflanzen" not in neu, True)
    gleich("Mauspad: zweiter Lauf = unverändert", anwenden(neu, mp), neu)
    gleich("Mauspad: Rest des Absatzes bleibt", "Lieferumfang: 1x." in neu and neu.startswith("<p>Für den Arbeitsplatz."), True)
    wirft("Mauspad: Fundstelle fehlt", lambda: anwenden("nichts", mp))
    al = PLAN[1]["de"]
    gleich("Alligator: nur der Kopf-Absatz", anwenden("<p>1 Stück</p><h4>Details</h4><li>Lieferumfang: 1 Stück</li>", al).count("1 Stück"), 2)
    gleich("Alligator: Titel mit Grösse", PLAN[1]["titel"][1], "Plüsch Alligator 30 cm")
    bo = PLAN[2]["de"]
    gleich("Boho DE: 8 Farben und Hellgrün statt Hellgrau", ("Hellgrau" in anwenden("🎨 9 Farben · Grössen S–5XL Weiss, Schwarz, Hellgrau, Pink, Orangerot, Weinrot, Dunkelblau, Hellblau u. a.", bo)), False)
    frb = PLAN[2]["fr"]
    gleich("Boho FR: 8 couleurs ohne «Gris clair»", "Gris clair" in anwenden("🎨 9 couleurs · Tailles S–5XL Blanc, Noir, Gris clair, Rose, Orange‑rouge, Bordeaux, Bleu foncé, Bleu clair, etc.", frb), False)
    kz = PLAN[3]["de"]
    gleich("Kristallzweig: kein «Schere» mehr", "Schere" in anwenden("und ist als Weidenzweig-Schere gestaltet.", kz), False)
    tz = PLAN[4]["de"]
    t_tz = "<p>Latinen-Tanzstiefel mit weichem Sohlen eignen sich ideal für Tanzsport und Fitness. Die Schuhe bestehen aus echtem Seidenfutter.</p><h3>Das zeichnet es aus</h3><ul>\n<li>Speziell für Latinen-Tanz und Fitness-Training</li>\n<li>Obermaterial: Echte Seide</li></ul>"
    n_tz = anwenden(t_tz, tz)
    gleich("Tanzstiefel: kein «Latinen» und kein «weichem Sohlen» mehr", ("Latinen" in n_tz or "weichem" in n_tz), False)
    gleich("Tanzstiefel: Rest bleibt (Seide, Fitness)", ("Obermaterial: Echte Seide" in n_tz and "Tanzsport und Fitness" in n_tz and "Lateintanz und Fitness-Training" in n_tz), True)
    gleich("Tanzstiefel: zweiter Lauf = unverändert", anwenden(n_tz, tz), n_tz)
    wirft("Tanzstiefel: Fundstelle doppelt (Satzanfang nur am Textanfang)", lambda: anwenden("<p>x</p>" + t_tz, tz))
    # --- Mauspad: «Diatom‑Oil» weg, auch in einem schon (früher) geschriebenen Text
    t_alt = "<p>Für den Arbeitsplatz. Das rechteckige Pad gibt es in fünf Motiven (Dunkle Geometrie, Sternennacht, Blumen, Weltkarte, Höhenlinien) und fünf Grössen von 40 × 60 bis 50 × 80 cm und ist aus zweiter Generation Diatom\u2011Oil gefertigt. Das gewählte Motiv wird im modernen, schlichten Stil gedruckt. Lieferumfang: 1x.</p>"
    n_alt = anwenden(t_alt, mp)
    gleich("Mauspad: schon geschriebener Text verliert «Diatom»", "Diatom" in n_alt, False)
    gleich("Mauspad: Satz endet bei «50 × 80 cm.» und der nächste beginnt", "bis 50 × 80 cm. Das gewählte Motiv" in n_alt, True)
    gleich("Mauspad: Frischtext (Original) ohne «Diatom»", "Diatom" in neu, False)
    gleich("Mauspad: zweiter Lauf nach Entfernung = unverändert", anwenden(n_alt, mp), n_alt)
    # --- Damenbluse DE/FR
    bl = next(p for p in PLAN if p["handle"].startswith("elegante-damenbluse"))
    t_bl = ("<p>Sie ist in einer breiten Palette von Farben erhältlich, darunter Hellrosa, Apricot, Weiss, Rot, Schwarz, Kaffee, Himmelblau, Tiefrosa und Khaki, sodass du wählen kannst. Die Bluse ist in Grössen von XS bis XXL verfügbar und bietet Slim-Fit.</p><ul>\n"
            "<li>Erhältlich in neun attraktiven Farben: Hellrosa, Apricot, Weiss, Rot, Schwarz, Kaffee, Himmelblau, Tiefrosa, Khaki.</li>\n<li>Verfügbare Grössen: XS, S, M, L, XL, XXL.</li>\n<li>Figurbetonter Slim-Fit-Schnitt.</li></ul>")
    n_bl = anwenden(t_bl, bl["de"])
    gleich("Bluse DE: keine rohen Farbwörter und kein XXL mehr", any(w in n_bl for w in ("Hellrosa", "Apricot", "Kaffee", "Tiefrosa", "XXL")), False)
    gleich("Bluse DE: Hausfarbwörter und 2XL stehen", all(w in n_bl for w in ("Aprikose", "Dunkelrosa", "Braun", "2XL")), True)
    gleich("Bluse DE: zweiter Lauf = unverändert", anwenden(n_bl, bl["de"]), n_bl)
    wirft("Bluse DE: Fundstelle doppelt", lambda: anwenden(t_bl + t_bl, bl["de"]))
    t_fr = ("<p>Elle est disponible dans une large gamme de couleurs, dont rose clair, abricot, blanc, rouge, noir, café, bleu ciel, rose profond et kaki, afin que vous puissiez choisir. La blouse est disponible dans les tailles de XS à XXL et offre une coupe slim-fit.</p><ul>\n"
            "<li>Disponible en neuf couleurs attrayantes\u202f: rose clair, abricot, blanc, rouge, noir, café, bleu ciel, rose profond, kaki.</li>\n<li>Tailles disponibles\u202f: XS, S, M, L, XL, XXL.</li>\n<li>Coupe ajustée.</li></ul>")
    n_fr = anwenden(t_fr, bl["fr"])
    gleich("Bluse FR: kein «rose clair», «café», «rose profond», «XXL» mehr", any(w in n_fr for w in ("rose clair", "café", "rose profond", "XXL")), False)
    gleich("Bluse FR: «brun», «rose foncé», «2XL» stehen, Leerzeichen vor «:» bleibt U+202F", all(w in n_fr for w in ("brun", "rose foncé", "2XL", "attrayantes\u202f:", "disponibles\u202f:")), True)
    gleich("Bluse FR: zweiter Lauf = unverändert", anwenden(n_fr, bl["fr"]), n_fr)
    # --- Gewitterwolken
    gw = next(p for p in PLAN if p["handle"].startswith("usb-gewitterwolken"))
    t_gw = "<li>\n<strong>Material:</strong> Kunststoff, Metall</li>\n<li>\n<strong>Gewicht:</strong> ca. 608 g</li>"
    n_gw = anwenden(t_gw, gw["de"])
    gleich("Gewitterwolken: Material nennt Stoff, Kunststoff, Metall", "<strong>Material:</strong> Stoff, Kunststoff, Metall</li>" in n_gw, True)
    gleich("Gewitterwolken: Gewicht bleibt", "Gewicht:</strong> ca. 608 g" in n_gw, True)
    gleich("Gewitterwolken: zweiter Lauf = unverändert", anwenden(n_gw, gw["de"]), n_gw)
    alle = "".join(r[1] for p in PLAN for r in p["de"] + (p["fr"] or []))
    gleich("kein Eszett", "ß" in alle, False)
    gleich("keine Preis-/Lieferangabe in den Ersätzen", any(w in alle for w in ("CHF", "Werktage", "Lieferzeit")), False)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    rc = 0
    for p in PLAN:
        pr = gql(Q_P, {"i": p["id"]})["product"]
        if not pr or pr["handle"] != p["handle"]:
            print(f"{p['handle']}: nicht gefunden/Handle abweichend — übersprungen")
            rc = rc or 3
            continue
        if rueck:
            alt = ledger.get(p["handle"])
            if not alt:
                print(f"{p['handle'][:40]}: kein Vorher-Zustand im Ledger")
                continue
            neu_t, neu_d, fr_neu = alt["titel"], alt["descriptionHtml"], alt.get("fr_body")
            print(f"{p['handle'][:40]}: zurück auf den Vorher-Zustand" + ("" if scharf else " (TROCKEN)"))
        else:
            try:
                neu_d = anwenden(pr["descriptionHtml"], p["de"])
            except ValueError as e:
                print(f"{p['handle'][:40]}: ABBRUCH DE (fail-closed): {e}")
                rc = rc or 3
                continue
            neu_t = pr["title"]
            if p["titel"]:
                if pr["title"] == p["titel"][0]:
                    neu_t = p["titel"][1]
                elif pr["title"] != p["titel"][1]:
                    print(f"{p['handle'][:40]}: Titel weicht ab ({pr['title']!r}) — übersprungen")
                    rc = rc or 3
                    continue
            fr_neu = None
            fr_t = None
            if p["fr"]:
                tr = gql(Q_TR, {"i": p["id"]})["translatableResource"]
                fr_t = next((t for t in tr["translations"] if t["key"] == "body_html"), None)
                if fr_t and not fr_t["outdated"]:
                    try:
                        fr_neu = anwenden(fr_t["value"], p["fr"])
                    except ValueError as e:
                        print(f"{p['handle'][:40]}: ABBRUCH FR (fail-closed): {e}")
                        rc = rc or 3
                        continue
                else:
                    print(f"{p['handle'][:40]}: FR veraltet/fehlt — nicht angefasst")
            print(f"{p['handle'][:40]}: Titel {'neu' if neu_t != pr['title'] else 'gleich'} · DE {'Änderung' if neu_d != pr['descriptionHtml'] else 'unverändert'} · FR {'Änderung' if fr_neu and fr_t and fr_neu != fr_t['value'] else '—'}" + ("" if scharf else " (TROCKEN)"))
        if not scharf:
            continue
        if not rueck and neu_d == pr["descriptionHtml"] and neu_t == pr["title"] and (fr_neu is None or not fr_t or fr_neu == fr_t["value"]):
            continue    # schon im Zielzustand: weder schreiben noch den Vorher-Zustand im Ledger überschreiben (sonst ginge der Rückweg verloren)
        if not rueck and p["handle"] not in ledger:
            ledger[p["handle"]] = {"id": p["id"], "titel": pr["title"], "descriptionHtml": pr["descriptionHtml"], "fr_body": fr_t["value"] if (p["fr"] and fr_t) else None}
            json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
        eingabe = {"id": p["id"], "descriptionHtml": neu_d}
        if neu_t != pr["title"]:
            eingabe["title"] = neu_t
        r = gql(M_P, {"p": eingabe})["productUpdate"]
        if r["userErrors"]:
            print("  FEHLER productUpdate", r["userErrors"])
            rc = rc or 2
            continue
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            x = gql(Q_P, {"i": p["id"]})["product"]
            ok = x["descriptionHtml"] == neu_d and x["title"] == neu_t
            if ok:
                break
        print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN FEHLT ") + p["handle"][:40])
        rc = rc or (0 if ok else 2)
        if fr_neu is not None and p["fr"]:
            time.sleep(4)
            tr = gql(Q_TR, {"i": p["id"]})["translatableResource"]
            body_c = next(c for c in tr["translatableContent"] if c["key"] == "body_html")
            rr = gql(M_REG, {"i": p["id"], "t": [{"locale": "fr", "key": "body_html", "value": fr_neu, "translatableContentDigest": body_c["digest"]}]})["translationsRegister"]
            if rr["userErrors"]:
                print("  FEHLER translationsRegister", rr["userErrors"])
                rc = rc or 2
            else:
                ok2 = False
                for _ in range(8):
                    time.sleep(2.5)
                    t2 = next((t for t in gql(Q_TR, {"i": p["id"]})["translatableResource"]["translations"] if t["key"] == "body_html"), None)
                    ok2 = bool(t2) and t2["value"] == fr_neu and not t2["outdated"]
                    if ok2:
                        break
                print(("  RÜCKGELESEN ✓ FR " if ok2 else "  ⚠️ RÜCKLESEN FR FEHLT ") + p["handle"][:40])
                rc = rc or (0 if ok2 else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
