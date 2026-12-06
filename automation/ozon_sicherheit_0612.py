#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ozon_sicherheit_0612.py — Sicherheitshinweis für Ozon- und UV-C-Geräte + letzte Wirkaussagen (06.12.2026, Betreiber «mache alles weiter», Aufgabe #85).

GEMESSEN 06.12. 10:10–10:40 UTC: 14 aktive Produkte nennen «Ozon» im Titel oder Text (Shopify-Suche `status:active AND ozon` fand alle 14 + 1), dazu UV-C-Lampen und -Boxen.
Keines der 44 beschriebenen Geräte trug einen Warnhinweis (die Treffer auf «Sicherheit» waren Funktionswörter: «Fallsicherheit», «Sicherheitsschalter», «zusätzliche Sicherheit durch
Schutzdeckel»; gemessen am Original in `vorher.json`) — alle standen ohne jeden Hinweis zum Verkauf, darunter «Ozon-Maschine zur Luftreinigung» (5–58 g Ozon/Stunde, ausgelegt für 600–1300 m³) und «Ozon Luftreiniger gegen Formaldehyd» (5–7 g/h, bis 500 m²).
Ozon reizt Atemwege und Augen, UV-C-Licht schädigt Augen und Haut; beides gehört bei Verbraucher-Ware auf die Produktseite, unabhängig von der Betreiber-Linie «kaufbar lassen».
Die Wirkaussagen-Bereinigung vom 05.12. (`desinfektion_texte_0512.py`, 12 Produkte) liess vier Stellen stehen: «desinfizierende Wirkung» (Ozon-Generator), «entfernt Formaldehyd»
und «Formaldehydentfernung» (Ozon-Luftreiniger; Ozon baut Formaldehyd nicht verlässlich ab), «Formaldehyd-Entfernung» (Ozon-Maschine), «Desinfektion von Räumen» (UV-Lampe E27).

WAS ES TUT (Standard = Trockenlauf; SCHARF=1 schreibt):
  1. Ziel = aktive Produkte mit dem Tag `google-kanal-desinfektion` (die Regel `data/desinfektion_regel.json` pflegt es auch für NEUE Importe) PLUS die Ausnahmeliste EXTRA.
  2. Gefahr je Produkt aus Titel + sichtbarem Text: Ozon (`\\bOzon`), UV-C (`UV-C`, `UV` allein, `Ultraviolett`). Ohne Gefahr: nichts. Mit vorhandenem Sicherheitstext: nichts.
  3. Sonst: Absatz «Sicherheitshinweis» (Marke `<!-- ls-gefahr-v1 -->`) vor den Ratgeber-/Vertrauens-/Cross-Sell-Block, Rest des Textes byte-gleich; zweiter Lauf ändert nichts.
  4. ENTRIES: genau die vier Wirkaussagen oben (exakte Textstellen), jede Stelle gemeldet, wenn sie fehlt.
  5. Zweiter Zugang (STRENG): UV-C-/Ozon-Geräte OHNE Klassen-Tag — die Klassen-Regel entscheidet am Titel und lässt Babyflaschen-Sterilisatoren draussen; neun Geräte mit «UV-Sterilisation» nur im
     Text (Milbenentferner, Saugroboter, Luftbefeuchter, Mattenreiniger, Pinselbox, Zahnspangen-Gerät, Becher, Auto-Luftreiniger, Babyflaschen-UV-Tasche) bekamen den Hinweis am 06.12. nachträglich.
     Nur eindeutige Wörter (UV-C, ultraviolett, Ozon, UV-Sterilisation/-Desinfektion/-Reinigung); NICHT: «Ozonmenge» (Auto-Ladegerät ≤ 0.05 ppm), «Ozonschicht», Nagel-/Sonnen-/Mücken-Titel,
     «beständig gegen UV-Desinfektion» (Silikon-Abtropfmatte). Tags und Kanäle bleiben dabei unberührt (Betreiber-Linie: Klasse = Titel-Treffer).
Sicherung `dropship/ozon-sicherheit-0612/vorher.json` (Altwert wird nie überschrieben), Rücklesen je Produkt, Rückweg `--zurueck` (nur wenn der Text seit dem Schreiben unverändert ist).

  python3 automation/ozon_sicherheit_0612.py --selbsttest     # Köder JA/NEIN + Mutationsprobe, kein Netz
  python3 automation/ozon_sicherheit_0612.py                  # Trockenlauf: zeigt je Produkt Gefahr und Stellen
  SCHARF=1 python3 automation/ozon_sicherheit_0612.py         # sichern, schreiben, zurücklesen
  python3 automation/ozon_sicherheit_0612.py --wache          # nur lesen: wie viele Geräte ohne Hinweis? (Exit 1 bei > 0)
  SCHARF=1 python3 automation/ozon_sicherheit_0612.py --zurueck
Schreiben nur unter dem gemeinsamen Text-Schloss: flock /tmp/lock_produkttext.lock python3 automation/ozon_sicherheit_0612.py
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

VERZ = os.path.join(REPO, "dropship", "ozon-sicherheit-0612")
VORHER = os.path.join(VERZ, "vorher.json")
TAG = "google-kanal-desinfektion"
EXTRA = {"uv-lampe-e17-3w-2781c3"}          # UV-C-Lampe ohne Desinfektions-Tag (Titel «UV-Lampe E17 3W», 254 nm, «wahlweise mit oder ohne Ozon»)
MARKE = "<!-- ls-gefahr-v1 -->"

OZON = re.compile(r"\bOzon", re.I)
UV = re.compile(r"\bUV(?:-?C)?\b|Ultraviolett", re.I)
SCHON = re.compile(r"Sicherheitshinweis|Reizgas|keine Menschen|nie direkt in", re.I)
ANKER = ('<div style="border-left:3px solid #d9e7d9', '<div style="background:#f7faf7', "<!-- ls-xsell-v1 -->")
REST = re.compile(r"steril|desinfek|bakter|\bviren\b|keim|mikroorganism|schimmel|pestizid|formaldehyd", re.I)

# Zweiter Zugang (06.12., Grundgesamtheit vor Urteil): UV-C-/Ozon-Geräte OHNE Klassen-Tag. Die Klassen-Regel (`data/desinfektion_regel.json`) entscheidet am TITEL und lässt Babyflaschen-
# Sterilisatoren ausdrücklich draussen («baby» in «nicht»); Geräte, die «UV-Sterilisation» nur im Text führen (Milbenentferner, Saugroboter, Luftbefeuchter, Pinselbox …), tragen das Tag nicht.
# Der Hinweis gilt der GEFAHR, nicht dem Kanal: Zugang nur mit eindeutigem UV-C-/Ozon-Wort (kein blankes «UV»: UV-Schutz, Nagellampen, UV-Foundation bleiben draussen); Tags/Kanäle bleiben unberührt.
STRENG = re.compile(r"\bUV-?C\b|Ultraviolett|\bOzon(?!menge|schicht|loch)|\bUV-?(?:Sterilis|Desinfek|Reinig)", re.I)
NICHT = re.compile(r"Nagel|Nägel|Sonnen|Foundation|Concealer|Mücke|Taschenlampe|UV-?Schutz|UV400|Banknote|Geldschein|Schwarzlicht", re.I)
SUCHE = ("UV-C", "UVC", "ultraviolett", "ozon", "UV Sterilisation", "UV Desinfektion", "UV Reinigung")
# «beständig gegen UV-Desinfektion» (Silikon-Abtropfmatte, Echtfall 06.12.) nennt das Wort, ist aber kein UV-Gerät: solche Wendungen vor dem Zugangstest herausnehmen.
KONTEXT_NEIN = re.compile(r"(?:beständig|resistent|geschützt|schützt|schützen|Schutz)\s+(?:gegen|vor)\s+(?:UV[-\w]*|Ultraviolett\w*|Ozon\w*)|\b(?:UV|Ozon)-?(?:beständig|resistent)", re.I)

H_OZON = ("Dieses Gerät erzeugt Ozon. Ozon reizt Atemwege und Augen. Betreibe es nur, wenn sich keine Menschen und keine Tiere in der Nähe aufhalten, "
          "lüfte danach gründlich, bevor du Räume wieder betrittst oder das Gerät öffnest, und halte es von Kindern fern.")
H_UV = ("UV-C-Licht schädigt Augen und Haut. Schaue nie direkt in das UV-Licht, richte es nie auf Menschen oder Tiere und halte das Gerät von Kindern fern. "
        "Nutze es nur wie vom Lieferanten beschrieben.")
H_LAMPE = "Schalte eine UV-Lampe nur ein, wenn sich keine Menschen und keine Tiere im Raum befinden."
LAMPE = re.compile(r"Lampe", re.I)

# Exakte Textstellen (Alt → Neu). Fehlt eine Stelle, wird sie gemeldet und nichts erfunden.
ENTRIES = {
    "ozon-generator-zur-sterilisation-geruchsentfer-618700": [
        ("Er wurde entwickelt, um Gerüche zu neutralisieren und eine desinfizierende Wirkung zu erzielen.", "Er wurde entwickelt, um Gerüche zu neutralisieren."),
    ],
    "ozon-luftreiniger-gegen-formaldehyd-52f957": [
        ("Dieser Ozongenerator ist ein leistungsstarkes Gerät zur effektiven Luftreinigung auf bis zu 500 Quadratmetern. Er entfernt Formaldehyd und andere Gerüche. ",
         "Dieser Ozongenerator ist für Flächen bis zu 500 Quadratmetern ausgelegt (Angabe des Lieferanten). "),
        ("sorgt das Gerät für eine schnelle und gründliche Reinigung der Raumluft.", "arbeitet das Gerät in grossen Räumen."),
        ("<li>Effiziente Formaldehydentfernung</li>\n", ""),
    ],
    "ozon-maschine-zur-luftreinigung-625100": [
        ("Zeitsteuerung, Geruchsbeseitigung und Formaldehyd-Entfernung</li>", "Zeitsteuerung und Geruchsbeseitigung</li>"),
    ],
    "uv-desinfektionslampe-e27-a1877f": [
        ("Für die Desinfektion von Räumen bis zu 20 Quadratmetern verwendest du diese UV-Lampe mit E27-Fassung.",
         "Diese UV-Lampe mit E27-Fassung ist für Räume bis zu 20 Quadratmetern ausgelegt (Angabe des Lieferanten)."),
    ],
}


def sichtbar(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def gefahren(titel, html):
    """Rein: {'ozon','uv'} aus Titel + sichtbarem Text."""
    t = (titel or "") + " " + sichtbar(html)
    return ({"ozon"} if OZON.search(t) else set()) | ({"uv"} if UV.search(t) else set())


def hinweis_html(g, titel=""):
    teile = ([H_OZON] if "ozon" in g else []) + ([H_UV] + ([H_LAMPE] if LAMPE.search(titel or "") else []) if "uv" in g else [])
    return f"{MARKE}<h3>Sicherheitshinweis</h3><p>{' '.join(teile)}</p>\n"


def einfuegen(html, g, titel=""):
    """Rein: Hinweis VOR den ersten Anker (Ratgeber-/Vertrauens-/Cross-Sell-Block), sonst ans Ende. Marke da, schon ein Sicherheitstext oder keine Gefahr → unverändert."""
    if not g or MARKE in html or SCHON.search(sichtbar(html)):
        return html
    pos = [html.find(a) for a in ANKER if html.find(a) >= 0]
    i = min(pos) if pos else len(html)
    return html[:i] + hinweis_html(g, titel) + html[i:]


def anwenden(html, paare):
    neu, fehlt = html, []
    for alt, ersatz in paare:
        if alt in neu:
            neu = neu.replace(alt, ersatz)
        elif not ersatz or ersatz in neu:
            continue                                  # schon ersetzt bzw. schon entfernt (zweiter Lauf)
        else:
            fehlt.append(alt[:70])
    return neu, fehlt


def zugelassen(handle, titel, html, tags):
    """Rein: Klasse (Tag), Ausnahmeliste EXTRA oder eindeutiges UV-C-/Ozon-Wort in Titel/sichtbarem Text (nie bei Nagel-/Sonnen-/Mücken-Titeln)."""
    if TAG in (tags or []) or handle in EXTRA:
        return True
    text = KONTEXT_NEIN.sub(" ", (titel or "") + " " + sichtbar(html))
    return bool(STRENG.search(text)) and not NICHT.search(titel or "")


def plan_fuer(handle, titel, html, tags):
    """Rein: (neu, gefahr, fehlt) — nur zugelassene Ziele mit Gefahr bekommen den Hinweis; ENTRIES gelten für ihre Handles immer."""
    neu, fehlt = anwenden(html, ENTRIES.get(handle, []))
    g = gefahren(titel, html) if zugelassen(handle, titel, html, tags) else set()
    return einfuegen(neu, g, titel), g, fehlt


def selbsttest():
    f, n = [], [0]

    def ok(name, bed):
        n[0] += 1
        if not bed:
            f.append(name)
    roh = ('<p>Dieser Ozon-Generator reinigt.</p><ul>\n<li>A</li>\n</ul>\n<div style="background:#f7faf7;border:1px solid #d9e7d9;">Sorglos</div><!-- ls-xsell-v1 --><p>X</p>')
    g = gefahren("Ozon-Generator", roh)
    ok("Gefahr Ozon aus Titel/Text", g == {"ozon"})
    ok("Gefahr UV-C aus Text", gefahren("Lampe", "<p>Diese UV-C Lampe</p>") == {"uv"})
    ok("Gefahr beides", gefahren("UV-Ozon-Box", "<p>x</p>") == {"ozon", "uv"})
    ok("Köder NEIN: UV-Schutz-Sonnenbrille ist kein UV-C-Gerät mit Tag", plan_fuer("sonnenbrille", "Sonnenbrille mit UV-Schutz", "<p>UV400</p>", [])[1] == set())
    ok("Köder NEIN: Ionisator ohne Ozon/UV", gefahren("Halskette mit Mini-Luftreiniger", "<p>Negativ-Ionen</p>") == set())
    neu = einfuegen(roh, g)
    ok("Hinweis steht VOR dem Vertrauensblock", neu.index(MARKE) < neu.index('<div style="background:#f7faf7') and neu.count(MARKE) == 1)
    ok("Rest byte-gleich (Anfang und Ende)", neu.startswith(roh[:roh.index('<div style="background')]) and neu.endswith(roh[roh.index('<div style="background'):]))
    ok("zweiter Lauf ändert nichts", einfuegen(neu, g) == neu)
    ok("ohne Anker ans Ende", einfuegen("<p>Ozon.</p>", {"ozon"}).endswith("</p>\n") and MARKE in einfuegen("<p>Ozon.</p>", {"ozon"}))
    ok("vorhandener Sicherheitstext → unverändert", einfuegen("<p>Sicherheitshinweis: bla Ozon.</p>", {"ozon"}) == "<p>Sicherheitshinweis: bla Ozon.</p>")
    ok("keine Gefahr → unverändert", einfuegen(roh, set()) == roh)
    ok("Lampen-Satz nur bei «Lampe» im Titel", "Schalte eine UV-Lampe" in hinweis_html({"uv"}, "UV-Desinfektionslampe E27") and "Schalte eine UV-Lampe" not in hinweis_html({"uv"}, "UV-Desinfektionsbox"))
    ok("Hinweis trägt kein Keimwort", not REST.search(H_OZON + H_UV + H_LAMPE))
    ok("Hinweis du-Form, kein ß, kein «!»", "ß" not in H_OZON + H_UV + H_LAMPE and "!" not in H_OZON + H_UV + H_LAMPE and not re.search(r"\bSie\b|\bIhr", H_OZON + H_UV + H_LAMPE))
    ok("Tag ohne Gefahr (Halskette) → unverändert", plan_fuer("x", "Halskette Ionisator", "<p>Ionen</p>", [TAG])[0] == "<p>Ionen</p>")
    ok("ohne Tag und ohne EXTRA kein Hinweis bei «minimale Ozonmenge» (Auto-Ladegerät)", plan_fuer("y", "Auto-Ladegerät", "<p>minimale Ozonmenge</p>", [])[0] == "<p>minimale Ozonmenge</p>")
    ok("EXTRA bekommt Hinweis auch ohne Tag", MARKE in plan_fuer("uv-lampe-e17-3w-2781c3", "UV-Lampe E17 3W", "<p>UV 254nm</p>", [])[0])
    for hd, paare in ENTRIES.items():
        for alt, ersatz in paare:
            ok(f"{hd}: Ersatz trägt kein Wirk-/Keimwort", not REST.search(ersatz))
            ok(f"{hd}: Suchstelle nicht leer", bool(alt.strip()))
    neu2, fehlt = anwenden("<p>a Er entfernt Formaldehyd. b</p>", [("Er entfernt Formaldehyd. ", ""), ("nix da", "x")])
    ok("anwenden: ersetzt und meldet fehlende Stelle", neu2 == "<p>a b</p>" and fehlt == ["nix da"])
    ok("anwenden: zweiter Lauf meldet nichts (Ersatz schon da)", anwenden("<p>a b</p>", [("Er entfernt Formaldehyd. ", "a b")])[1] == [])
    # Echtfall 06.12.: die Entfernung der Formaldehyd-Zeile meldete im Zweitlauf «STELLE FEHLT» (Ersatz leer → «schon erledigt» wurde nicht erkannt)
    li = ("<li>Effiziente Formaldehydentfernung</li>\n", "")
    n1, f1 = anwenden("<ul>\n<li>Effiziente Formaldehydentfernung</li>\n<li>A</li>\n</ul>", [li])
    ok("Entfernung: erster Lauf entfernt die Zeile, ohne Meldung", n1 == "<ul>\n<li>A</li>\n</ul>" and f1 == [])
    ok("Entfernung: zweiter Lauf still und unverändert (Echtfall)", anwenden(n1, [li]) == (n1, []))
    ok("Ersatz nicht leer und Stelle fehlt → weiter gemeldet (Tippfehler-Schutz)", anwenden("<p>a</p>", [("Er entfernt X. ", "Er prüft X. ")])[1] == ["Er entfernt X. "])
    # Mutationsprobe: jede ausgebaute Schutzbedingung MUSS einen Köder kippen
    global SCHON
    alt_schon = SCHON
    SCHON = re.compile(r"(?!x)x")
    ok("Mutation SCHON aus kippt «vorhandener Sicherheitstext»", einfuegen("<p>Sicherheitshinweis: bla Ozon.</p>", {"ozon"}) != "<p>Sicherheitshinweis: bla Ozon.</p>")
    SCHON = re.compile(r"(?!x)x")                      # zweite Schicht aus: die Marke allein muss den Doppelschreib verhindern
    ok("Marke allein verhindert den zweiten Hinweis (SCHON aus)", einfuegen(neu, g) == neu)
    ok("ohne Marke und ohne SCHON wäre es doppelt (Gegenprobe der Gegenprobe)", einfuegen(neu.replace(MARKE, ""), g).count("<h3>Sicherheitshinweis</h3>") == 2)
    SCHON = alt_schon
    # Zweiter Zugang (UV-C-/Ozon-Geräte ohne Klassen-Tag): Köder JA/NEIN aus den Echtfällen vom 06.12., danach eine Mutationsprobe je Schutzbedingung
    ja = [("uv-reinigungsbox-fur-make-up-pinsel-864320", "UV-Reinigungsbox für Make-up-Pinsel", "<p>Sie desinfiziert die Pinsel mit UV-Licht und Ozon.</p>", ["beauty"], {"ozon", "uv"}),
          ("mattenreiniger-842048", "Mattenreiniger", "<p>wireless+ultraviolette Sterilisation</p>", [], {"uv"}),
          ("uv-desinfektionstasche-fur-babyflaschen-73f7ed", "UV-Desinfektionstasche für Babyflaschen", "<p>die ultraviolette Wellenlänge von 254 nm</p>", [], {"uv"}),
          ("usb-mini-luftreiniger-fur-auto-desktop-945664", "USB Mini Luftreiniger für Auto & Desktop", "<p>Reinigung dank HEPA-Filter und UV-C-Licht</p>", [], {"uv"}),
          ("kabelloser-uv-milbenentferner-446", "Kabelloser UV-Milbenentferner", "<p>kombiniert Saugkraft mit UV-Sterilisation</p>", [], {"uv"})]
    for h, t, x, tg, soll in ja:
        pl = plan_fuer(h, t, x, tg)
        ok(f"Zugang JA: {h[:40]}", pl[1] == soll and MARKE in pl[0])
    nein = [("auto-ladegeraet", "2-in-1 Auto-Ladegerät mit Luftreiniger", "<p>ergänzt durch eine minimale Ozonmenge (≤0.05ppm)</p>"),
            ("haarspray", "Haarspray", "<p>schont die Ozonschicht</p>"),
            ("nagellampe", "54W UV/LED Nagellampe", "<p>härtet Gel unter UV-C-Licht</p>"),
            ("foundation", "Anti-Falten Concealer & UV Foundation", "<p>UV-Schutz LSF 30</p>"),
            ("schmortopf", "Keramik-Schmortopf", "<p>im Backofen und im Sterilisator verwendbar</p>"),
            ("sonnenbrille", "Sonnenbrille mit UV-Schutz", "<p>UV400</p>"),
            ("abtropfmatte", "Silikon-Abtropfmatte XL grau", "<p>spülmaschinenfest und beständig gegen UV-Desinfektion</p>")]
    for h, t, x in nein:
        pl = plan_fuer(h, t, x, [])
        ok(f"Zugang NEIN: {h}", pl[1] == set() and pl[0] == x)
    global STRENG, NICHT
    s0, n0 = STRENG, NICHT
    STRENG = re.compile(r"(?!x)x")
    ok("Mutation STRENG aus kippt «Zugang JA» (Pinselbox)", plan_fuer(*ja[0][:4])[1] == set())
    STRENG = re.compile(s0.pattern.replace("(?!menge|schicht|loch)", ""), re.I)
    ok("Mutation Ozon-Lookahead aus kippt «Ozonschicht NEIN»", plan_fuer("haarspray", "Haarspray", "<p>schont die Ozonschicht</p>", [])[1] != set())
    STRENG = s0
    NICHT = re.compile(r"(?!x)x")
    ok("Mutation NICHT aus kippt «Nagellampe NEIN»", plan_fuer("nagellampe", "54W UV/LED Nagellampe", "<p>härtet Gel unter UV-C-Licht</p>", [])[1] != set())
    NICHT = n0
    global KONTEXT_NEIN
    k0 = KONTEXT_NEIN
    KONTEXT_NEIN = re.compile(r"(?!x)x")
    ok("Mutation KONTEXT_NEIN aus kippt «Abtropfmatte NEIN» (Echtfall)", plan_fuer("abtropfmatte", "Silikon-Abtropfmatte XL grau", "<p>spülmaschinenfest und beständig gegen UV-Desinfektion</p>", [])[1] != set())
    KONTEXT_NEIN = k0
    print(f"SELBSTTEST {'BESTANDEN' if not f else 'FEHLER'} ({n[0] - len(f)}/{n[0]})")
    for x in f:
        print("  ✗", x)
    return 0 if not f else 1


def gql(q, v=None):
    from kollektionstexte_nachbessern import gql as g
    return g(q, v)


Q_ZIEL = ('query($q:String!,$a:String){ products(first: 100, after:$a, query:$q) { pageInfo{hasNextPage endCursor} '
          'nodes { id handle title status tags descriptionHtml } } }')
Q_EIN = "query($h:String!){ productByIdentifier(identifier:{handle:$h}){ id handle title status tags descriptionHtml } }"
M_SCHREIBEN = "mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ descriptionHtml } userErrors{ message } } }"


def ziele():
    """Aktive Produkte mit Tag + EXTRA, frisch gelesen."""
    out, cur = {}, None
    while True:
        d = gql(Q_ZIEL, {"q": f"status:active AND tag:{TAG}", "a": cur})["products"]
        for p in d["nodes"]:
            out[p["handle"]] = p
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    for h in sorted(EXTRA | set(ENTRIES)):
        if h not in out:
            p = (gql(Q_EIN, {"h": h}) or {}).get("productByIdentifier")
            if p and p["status"] == "ACTIVE":
                out[h] = p
    for q in SUCHE:                                    # zweiter Zugang: eindeutige UV-C-/Ozon-Wörter ohne Klassen-Tag
        cur = None
        while True:
            d = gql(Q_ZIEL, {"q": f"status:active AND {q}", "a": cur})["products"]
            for p in d["nodes"]:
                if p["handle"] not in out and zugelassen(p["handle"], p["title"], p["descriptionHtml"], p["tags"]):
                    out[p["handle"]] = p
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
    return out


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if selbsttest() != 0:
        print("ABBRUCH: Selbsttest rot — nichts getan")
        sys.exit(2)
    scharf = os.environ.get("SCHARF") == "1"
    os.makedirs(VERZ, exist_ok=True)
    vorher = json.load(open(VORHER, encoding="utf-8")) if os.path.exists(VORHER) else {}
    alle = ziele()
    if "--wache" in sys.argv:
        ohne = [h for h, p in alle.items() if gefahren(p["title"], p["descriptionHtml"]) and zugelassen(h, p["title"], p["descriptionHtml"], p["tags"])
                and MARKE not in (p["descriptionHtml"] or "") and not SCHON.search(sichtbar(p["descriptionHtml"]))]
        mit = [h for h, p in alle.items() if MARKE in (p["descriptionHtml"] or "") or (gefahren(p["title"], p["descriptionHtml"]) and SCHON.search(sichtbar(p["descriptionHtml"])))]
        print(f"OZON-HINWEIS: {len(ohne)} Ozon-/UV-C-Geräte ohne Sicherheitshinweis · {len(mit)} mit" + (f" · {', '.join(ohne[:4])}" if ohne else ""))
        sys.exit(1 if ohne else 0)
    fehler = geschrieben = 0
    for handle, p in sorted(alle.items()):
        html = p["descriptionHtml"] or ""
        if "--zurueck" in sys.argv:
            v = vorher.get(handle)
            if not v or html != v["nachher"]:
                print(("– keine Sicherung: " if not v else "⚠️ Text seit dem Schreiben geändert — nicht zurückgespielt: ") + handle)
                continue
            print(("↩︎ " if scharf else "(trocken) ↩︎ ") + handle)
            if scharf:
                r = gql(M_SCHREIBEN, {"p": {"id": p["id"], "descriptionHtml": v["html"]}})["productUpdate"]
                if r["userErrors"]:
                    print("   ⛔", r["userErrors"]); fehler += 1
            continue
        neu, g, fehlt = plan_fuer(handle, p["title"], html, p["tags"])
        if neu == html and not fehlt:
            continue
        print(f"{'✔' if neu != html else '·'} {handle[:56]:56} Gefahr {sorted(g) or '—'}" + (f" | STELLE FEHLT: {fehlt}" if fehlt else ""), flush=True)
        if neu == html or not scharf:
            continue
        if handle not in vorher:
            vorher[handle] = {"id": p["id"], "html": html, "nachher": neu, "zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        else:
            vorher[handle]["nachher"] = neu
        json.dump(vorher, open(VORHER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = gql(M_SCHREIBEN, {"p": {"id": p["id"], "descriptionHtml": neu}})["productUpdate"]
        back = (gql(Q_EIN, {"h": handle}) or {}).get("productByIdentifier") or {}
        if r["userErrors"] or (back.get("descriptionHtml") or "") != neu:
            print("   ⛔ nicht geschrieben / Rücklesen weicht ab", r["userErrors"]); fehler += 1
        else:
            geschrieben += 1
    print(f"OZON-SICHERHEIT: {'scharf' if scharf else 'Trockenlauf'} · {len(alle)} Ziele gelesen · {geschrieben} geschrieben (zurückgelesen) · {fehler} Fehler")
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
