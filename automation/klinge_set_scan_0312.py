#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""klinge_set_scan_0312.py — Wächter für die Klasse «Set mit Messer im Karton, Titel ohne Klingenwort» (03.12.2026, Landeseiten-QA, Bündel B07). NUR LESEN UND MELDEN.

LÜCKE: `klingenregel.ist_handklinge` und die Importer lesen nur den TITEL. «Picknick-Kochset (8-teilig)», «Picknicktasche für 4 Personen», «Fahrzeugfolien-Set» tragen kein Klingenwort, enthalten aber ein Küchen-/Steak-/Universalmesser
(→ `klinge_set_0312.py`, dieselbe Ursache wie #1016/#1017). Dieser Wächter liest die BESCHREIBUNG neuer Produkte und meldet Kandidaten. Er draftet NICHTS selbst: der Beschreibungs-Scan war schon am 14.10. fehleranfällig
(«Messerschärfer», «Wetzstahl», «mit Messermotiv», «Schaumstoffmesser»), eine falsche Sperre kostet Umsatz, eine verpasste Klinge eine zurückgeschickte Sendung + Erstattung. Ein Mensch (oder die Sitzung mit Bildprüfung) entscheidet, dann
`klinge_set_0312.py` (PLAN erweitern) oder die Zeile in `dropship/_klinge_set_geprueft.txt` (Handle + «# Begründung») — danach schweigt der Wächter für dieses Produkt.

KLASSEN
  kandidat — Klingenwort (Küchen-, Obst-, Koch-, Brot-, Steak-, Universal-, Cutter-, Taschen-, Schäl-, Fleischmesser, Santoku, Messer) im Zusammenhang mit «enthält/Lieferumfang/Set aus/inklusive/umfasst/besteht aus/dabei/mit», Titel ohne Treffer der Hausregel.
  besteck  — Titel nennt Besteck/Tafelmesser/Buttermesser/Spork/Geschirr (auch Kinder-Geschirr-Sets mit einem Messer): Tafelmesser im Besteck-Set. Ob CJ das in die Schweiz fährt, ist NICHT belegt (0 Bestellungen mit Besteck) → eigene Betreiber-/CJ-Frage, wird gezählt, nicht gemeldet.
Nicht gemeldet: Zubehör (Schärfer, Wetzstahl/-stein, Halter, Block, Ständer, Tasche, Schleifer), Verneinung («ohne Messer»), Messer als Motiv/Deko/Schaumstoff, Geräte mit gekapselter Klinge (Hobel, Mandoline, Gemüseschneider, Allesschneider).

  python3 automation/klinge_set_scan_0312.py --neu 3          # ACTIVE-Produkte der letzten 3 Tage per Admin-API lesen und melden (Standard)
  python3 automation/klinge_set_scan_0312.py --export PFAD    # einmalig über einen lokalen Export (jsonl: title, handle, status, descriptionHtml)
  python3 automation/klinge_set_scan_0312.py --selbsttest
"""
import html
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
GEPRUEFT = os.path.join(REPO, "dropship", "_klinge_set_geprueft.txt")

_ZUBEHOER = r"schärf|scharf|schaerf|halter|block|ständer|staender|leiste|tasche|schleif|wetz|etui|schutz|reiniger|hülle|huelle|motiv|druck|print|aufdruck|design|griff"
_MESSER = (r"(?:küchen|kuechen|obst|koch|brot|schäl|schael|fleisch|tranchier|steak|gemüse|gemuese|schneide|universal|allzweck|cutter|taschen|"
           r"filetier|santoku|chef|kappmesser|stahl|schlitten)?messer")
RX_MESSER = re.compile(r"(?<![\wäöüß-])" + _MESSER + r"(?![\wäöüß])(?![- ]?(?:" + _ZUBEHOER + r"))", re.I)
RX_INHALT = re.compile(r"(enthält|enthaelt|beinhaltet|umfasst|besteht aus|inklusive|inkl\.|lieferumfang|im set|set aus|dabei|mit)", re.I)
RX_OHNE = re.compile(r"(ohne|kein|keine|nicht|ausser|außer|zusätzlich|zusaetzlich)\s+(?:\w+\s+){0,2}$", re.I)
RX_KONTEXT_OK = re.compile(r"(messerschärf|messerhalter|messerblock|messerständer|geeignet für|passend für|für küchenmesser|für messer|zum schärfen|schärfen|schleifen|messergriff|schaumstoff|"
                           r"dekoration|deko\b|kostüm|kostuem|motiv|gestaltungselement|spielzeug|attrappe|aus kunststoff.{0,30}messer|waffelmesser|normalen messer)", re.I)
RX_KUNSTSTOFF = re.compile(r"(?:kunststoff|plastik|wegwerf|einweg)\w*[-\s]?(?:messer|besteck)|messer\s+(?:aus|in)\s+(?:kunststoff|plastik|weizenstroh)", re.I)   # eng am Messer: «Plastikmesser», «Messer aus Kunststoff» — NICHT das Schneidebrett aus Kunststoff 60 Zeichen weiter
RX_GERAET_TITEL = re.compile(r"pflege|rostschutz|schwertöl|öl\b|hobel|mandoline|gemüseschneider|gemuseschneider|allesschneider|spiralschneider|schneidemaschine|zerkleiner|reibe|schäler|schaeler|scharf|schärf|wetz|schleif|halter|block|ständer|staender", re.I)
RX_BESTECK_TITEL = re.compile(r"besteck|tafelmesser|buttermesser|spork|geschirr", re.I)


def klartext(h):
    t = re.sub(r"<[^>]+>", " ", h or "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def bewerten(titel, descr_html, hausregel=None):
    """None (kein Befund) oder {'klasse': 'kandidat'|'besteck', 'stelle': Text}. Rein, ohne Netz."""
    if hausregel is None:
        from klingenregel import ist_handklinge as hausregel
    titel = titel or ""
    if hausregel(titel):
        return None                      # die Titelregel sperrt das schon
    text = klartext(descr_html)
    if not text:
        return None
    for m in RX_MESSER.finditer(text):
        vor = text[max(0, m.start() - 160):m.start()]
        kontext = text[max(0, m.start() - 60):m.end() + 60]
        if RX_OHNE.search(text[max(0, m.start() - 25):m.start()]):
            continue
        if RX_KONTEXT_OK.search(kontext):
            continue
        if RX_KUNSTSTOFF.search(text[max(0, m.start() - 30):m.end() + 30]):
            continue      # Wegwerf-/Kinder-/Kunststoffgeschirr: kein Klingenmesser
        if not RX_INHALT.search(vor):
            continue
        if RX_BESTECK_TITEL.search(titel):
            return {"klasse": "besteck", "stelle": kontext}
        if RX_GERAET_TITEL.search(titel):
            return None                  # Gerät mit gekapselter Klinge oder Zubehör
        return {"klasse": "kandidat", "stelle": kontext}
    return None


def geprueft():
    try:
        return {z.split("#")[0].strip() for z in open(GEPRUEFT, encoding="utf-8") if z.split("#")[0].strip()}
    except OSError:
        return set()


def auswerten(zeilen, skip=None):
    """zeilen: Iterable von dict(title, handle, descriptionHtml). Gibt (kandidaten, besteck_anzahl) zurück."""
    skip = skip if skip is not None else geprueft()
    kand, besteck = [], 0
    for d in zeilen:
        if d.get("handle") in skip:
            continue
        b = bewerten(d.get("title"), d.get("descriptionHtml"))
        if not b:
            continue
        if b["klasse"] == "besteck":
            besteck += 1
        else:
            kand.append((d.get("handle"), d.get("title"), b["stelle"]))
    return kand, besteck


def neu_lesen(tage):
    from kaufwille_zeile import gql
    ab = time.strftime("%Y-%m-%d", time.gmtime(time.time() - tage * 86400))
    q = ('query($c:String){ products(first:100, after:$c, sortKey:CREATED_AT, reverse:true, query:"status:active created_at:>=%s"){ '
         'pageInfo{hasNextPage endCursor} nodes{ handle title descriptionHtml } } }' % ab)
    out, c, seiten = [], None, 0
    while True:
        r = gql(q, {"c": c})["products"]
        out += r["nodes"]
        seiten += 1
        if not r["pageInfo"]["hasNextPage"]:
            return out, False
        if seiten >= 40:
            return out, True            # Obergrenze erreicht → melden, nicht still kürzen
        c = r["pageInfo"]["endCursor"]


def melden(tage=3):
    """Eine Zeile «KLINGEN-WACHE: …» nur bei neuen Kandidaten oder einem Lesefehler; sonst schweigt es."""
    zeilen, gekappt = neu_lesen(tage)
    print(f"  (Set-Scan: {len(zeilen)} aktive Produkte der letzten {tage} Tage gelesen)")
    kand, besteck = auswerten(zeilen)
    if gekappt:
        print(f"KLINGEN-WACHE: Set-Scan unklar — Obergrenze 4000 Produkte erreicht ({tage} T), Rest ungeprüft")
    if kand:
        print(f"KLINGEN-WACHE: {len(kand)} neue Produkte mit Messer im Paket, Titel ohne Klingenwort — Bild prüfen, dann klinge_set_0312.py (PLAN) oder _klinge_set_geprueft.txt: "
              + ", ".join(h[:44] for h, _, _ in kand[:6]) + (f" … +{len(kand)-6}" if len(kand) > 6 else ""))
        for h, t, s in kand[:10]:
            print("   ", h[:60], "|", (t or "")[:50], "|", s[:130])
    return len(kand)


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:100]!r} ≠ {str(soll)[:100]!r}")

    def kl(titel, text):
        b = bewerten(titel, "<p>" + text + "</p>")
        return b["klasse"] if b else None
    gleich("Picknick-Kochset: Küchenmesser im Set", kl("Picknick-Kochset für unterwegs (8-teilig)", "Enthält Suppenlöffel, Clip, Spatel, Reislöffel, Küchenmesser, Waagenschaber, Schere und Schneidebrett"), "kandidat")
    gleich("Picknicktasche: Steakmesser", kl("Picknicktasche für 4 Personen", "Komplettes Set für 4 Personen: Enthält 4 Bestecklöffel, 4 Teller (9 Zoll), 4 Tassen, 2 Servietten, 1 Steakmesser, 1 Flaschenöffner und 1 Schneidebrett aus Kunststoff. Hochwertiges Material"), "kandidat")
    gleich("Fahrzeugfolien: Universalmesser", kl("Sieben-teiliger Fahrzeugfolien-Set", "Das Set enthält sieben spezialisierte Werkzeuge: kleinen und grossen Schleifer, Stahlmesser, Universalmesser, T-förmigen Tendonschleifer, Schlittenmesser und Pressblock."), "kandidat")
    gleich("Stahlküchengeräte-Set (Stahl-Set von heute früh)", kl("Stahlküchengeräte-Set 6-8 Stück", "Das Set enthält einen Flaschenöffner, einen Tablettheber, einen Schäler, ein Obstmesser und ein Küchenmesser."), "kandidat")
    gleich("Besteck-Set mit Tafelmesser = Klasse besteck", kl("Edelstahl Besteckset 24-teilig", "Jedes Set enthält Messer, Gabel, Löffel und Teelöffel, sorgfältig verpackt."), "besteck")
    gleich("Besteck: Buttermesser in der Butterdose", kl("Butterdose aus Edelstahl mit Deckel", "Enthält eine Aufbewahrungsbox, einen Staubschutzdeckel und ein Buttermesser aus Edelstahl."), None)
    gleich("Messerschärfer (Zubehör) schweigt", kl("Profi Messerschärfer – Präzisions-Schleifer", "Das Set enthält einen Schärfer für scharfe Küchenmesser und Haushaltsscheren."), None)
    gleich("Wetzstein «Perfekt für Küchen- und Kochmesser» schweigt", kl("Wetzstein 800/8000er Körnung", "Enthält zwei Körnungen. Perfekt für Küchen- und Kochmesser, Besteck, Scheren."), None)
    gleich("Hundekostüm mit Schaumstoffmesser schweigt", kl("Halloween-Kostüm für Hunde", "Das Set enthält ein Kostüm, eine verstellbare Perücke und ein Schaumstoffmesser. Das Messer besteht aus Schaumstoff und ist reine Dekoration."), None)
    gleich("Armband mit Messer als Gestaltungselement schweigt", kl("Kupferarmband Magnetisch Retro", "Mit Galvanisieren. Als Gestaltungselement ist ein Messer genannt."), None)
    gleich("Gemüseschneider mit 8 Messern (Gerät) schweigt", kl("Gemüseschneider mit 8 Messern", "Im Lieferumfang sind acht verschiedene Messer, ein transparenter Behälter und ein Abtropfkorb."), None)
    gleich("Mandoline: «normalen Messer» und Waffelmesser schweigt", kl("Mandoline mit 4 Schnittstärken", "Der Drehknopf wechselt zwischen dem normalen Messer und dem Waffelmesser. Enthält Handschutz."), None)
    gleich("Verneinung «ohne Messer» schweigt", kl("Camping-Besteck für unterwegs", "Das Set enthält Löffel und Gabel, ohne Messer."), None)
    gleich("kein Inhaltswort vor dem Messer (Beschreibung eines Motivs) schweigt", kl("Wandbild Küche", "Ein Küchenmesser auf dem Holzbrett ist das Motiv dieses Bildes."), None)
    gleich("Titel mit Klingenwort: die Titelregel sperrt schon, der Scan schweigt", kl("Küchenmesser-Set 5-teilig", "Enthält fünf Küchenmesser."), None)
    gleich("leere Beschreibung", bewerten("Irgendein Set", ""), None)
    gleich("Schwertpflegeöl (Zubehör) schweigt", kl("Yoland Schwertpflegeöl – Rostschutz für Klingen", "Das Öl verbindet sich mit dem Metall, wodurch die Lebensdauer deiner Schwerter und Messer verlängert wird."), None)
    gleich("Sushi-Set «ausser einem Messer» schweigt", kl("Sushi-Set für zuhause, 24-teilig", "Enthält alles, was du für Sushi benötigst, ausser einem Messer."), None)
    gleich("Kinder-Geschirr aus Weizenstroh mit Messer = Klasse besteck (Titel «Geschirr»)", kl("Wheat Straw Kinder-Geschirr Set", "Es umfasst Gabel, Löffel, Stäbchen und Messer in Nordic-Farben, aus Weizenstroh gefertigt."), "besteck")
    gleich("Plastik-Partyset mit 25 Messern = Klasse besteck (Titel «Geschirr»)", kl("Quadratisches Geschirr-Set mit Goldrand", "Das Set enthält 25 Teller, jeweils 25 Messer, Gabeln und Löffel. Hergestellt aus robustem Kunststoff."), "besteck")
    gleich("Kinder-Geschirr-Set mit Messer = Klasse besteck", kl("6-teiliges Kinder-Geschirr-Set in Flugzeug-Design", "Enthält eine Schüssel, ein Glas, eine Gabel, einen Löffel, ein Messer und ein Paar Holzstäbchen."), "besteck")
    gleich("Messer aus Kunststoff direkt am Wort schweigt", kl("Camping-Set für zwei", "Das Set enthält zwei Teller, zwei Tassen und ein Messer aus Kunststoff."), None)
    gleich("Plastikmesser schweigt", kl("Party-Set 50 Teile", "Enthält Teller, Becher und Plastikmesser."), None)
    # auswerten(): Ledger unterdrückt, Besteck wird gezählt
    z = [{"handle": "a", "title": "Picknick-Kochset", "descriptionHtml": "<p>Enthält Löffel, Küchenmesser und Brett.</p>"},
         {"handle": "b", "title": "Besteckset 3-teilig", "descriptionHtml": "<p>Das Set enthält ein Messer, eine Gabel und einen Löffel.</p>"},
         {"handle": "c", "title": "Picknick-Kochset 2", "descriptionHtml": "<p>Enthält Löffel, Küchenmesser und Brett.</p>"}]
    kand, bes = auswerten(z, skip={"c"})
    gleich("auswerten: 1 Kandidat, 1 Besteck, «c» geprüft", ([k[0] for k in kand], bes), (["a"], 1))
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--export" in argv:
        pfad = argv[argv.index("--export") + 1]
        zeilen = (json.loads(l) for l in open(pfad, encoding="utf-8") if l.strip())
        kand, besteck = auswerten(d for d in zeilen if d.get("status", "ACTIVE") == "ACTIVE")
        print(f"KLINGEN-SET (Export): {len(kand)} Kandidaten, {besteck} Besteck-Sets (Klasse besteck, nicht gemeldet)")
        for h, t, s in kand:
            print("   ", h[:60], "|", (t or "")[:50], "|", s[:130])
        return 1 if kand else 0
    tage = int(argv[argv.index("--neu") + 1]) if "--neu" in argv else 3
    return 1 if melden(tage) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
