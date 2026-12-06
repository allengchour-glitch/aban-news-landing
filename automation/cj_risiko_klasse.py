#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cj_risiko_klasse.py — Risikoklassen für die CH-Linien-Prüfung (cj_versand_ch_guard.py), 06.12.2026.

ANLASS (GEMESSEN 06.12.2026, Lieferanten-Gegenprobe wf_3e24d86d-954, Rang 4): 47'254 von 55'979 aktiven CJ-Produkten (84 %) haben nie ein positives
CH-Urteil. Der Guard sortierte nur nach Preis (teuerste zuerst) — Akku-/Powerbank- und Drohnenware (≈ 400 kaufbare Produkte, Keine-Linie-Rate 64–79 %
bei Stichproben n = 27–49) kam damit erst nach den teuren Gartenmöbeln dran; sie fällt sonst erst NACH der Zahlung auf (Klasse #1016: erkannt 1,1 h nach
der Bestellung, Erstattung nach 6,3 h; 8 von 39 Bestellungen seit 01.09. endeten in Erstattung). Je Punkt hat diese Prüfung die höchste Trefferquote im Plan.

  Klasse 0  Akku/Powerbank/Batterie/Lithium/18650 und Drohne/Quadrocopter (Titel ODER Shop-Tag sort-powerbanks*, sort-akkus-*, sort-akku-*, sort-batterien-akkus,
            sort-drohnen-*) — fahren nur über Sensitive-Linien, am ehesten GAR KEINE Linie CN→CH
  Klasse 1  Magnet, Flüssigkeit, Spray, Parfum, ätherische Öle, Gas, Funk — Rate nur 4–15 %
  Klasse 2  alles andere (nach Preis, teuerste zuerst — wie bisher)

Die Klasse ändert NUR die Reihenfolge (und mit KLASSE_MAX die Auswahl eines gezielten Laufs); das Urteil über ein Produkt trifft weiterhin allein
cj_versand_ch_guard.versandfaehig() (freightCalculate, mit der Gegenprobe «code 200 + leere Liste» gegen 16900500). Eine zu weite Klasse kostet also
höchstens Punkte, nie ein falsches Urteil.

  python3 automation/cj_risiko_klasse.py --selbsttest     Prüfungen
  python3 automation/cj_risiko_klasse.py --mutationen     jede Schutzbedingung einzeln ausgebaut; der Test MUSS jedes Mal rot werden
"""
import os
import re
import sys

# Wortgrenzen (Hausregel 9b: Teilwort-Treffer teuer gelernt): «akku» steht in «Akkuschrauber» (gewollt: enthält einen Akku), aber «Batterie» heisst
# im Deutschen auch die Mischbatterie (Armatur) — das kostet bei Klasse 0 nur Punkte, nie ein Urteil.
KLASSE0_TITEL = re.compile(r"power\s?bank|akku|batterie|lithium|18650|li-?ion|drohne|drone|quad(?:ro)?copter|multicopter|\bfpv\b", re.I)
KLASSE0_TAG = re.compile(r"^sort-(powerbanks|akkus-|akku-|batterien-akkus|drohnen-)")
KLASSE1_TITEL = re.compile(r"magnet|fl[üu]ssig|spray|parfum|[äa]therisch|\b[öo]l\b|\bgas\b|walkie|funkger", re.I)


def risikoklasse(titel, tags=()):
    """0 | 1 | 2 — siehe Modulkopf."""
    t = titel or ""
    if any(KLASSE0_TAG.search(x or "") for x in (tags or ())) or KLASSE0_TITEL.search(t):
        return 0
    if KLASSE1_TITEL.search(t):
        return 1
    return 2


def sortiere(kandidaten, klasse_max=2):
    """kandidaten: [(gid, titel, preis, sku, tags)] → nach (Klasse, -Preis); Klassen über klasse_max fallen weg. Stabil, ohne Seiteneffekt."""
    mit = [(risikoklasse(k[1], k[4] if len(k) > 4 else ()), k) for k in kandidaten]
    mit = [(c, k) for c, k in mit if c <= klasse_max]
    mit.sort(key=lambda ck: (ck[0], -ck[1][2]))
    return [k for _, k in mit]


def klasse_max_aus_env(env=None):
    """KLASSE_MAX=0|1|2 (Standard 2 = alle). Unsinn → Standard, nie ein stiller Totalausfall."""
    v = (os.environ if env is None else env).get("KLASSE_MAX", "")
    return int(v) if v.strip() in ("0", "1", "2") else 2


def pruefen():
    """→ Liste der Fehler (leer = bestanden)."""
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")

    # 1. Klassen: Titel
    gleich("Powerbank → 0", risikoklasse("Kabellose 3-in-1 Powerbank mit Schnellladefunktion"), 0)
    gleich("Power Bank (getrennt) → 0", risikoklasse("Power Bank 20000 mAh"), 0)
    gleich("Drohne → 0", risikoklasse("JY018 Mini-Drohne mit WLAN-Kamera"), 0)
    gleich("Quadcopter → 0", risikoklasse("Intelligenter Quadcopter mit drei Kameras"), 0)
    gleich("Quadrocopter → 0", risikoklasse("Faltbarer HD-Quadrocopter für Luftaufnahmen"), 0)
    gleich("Lithium-Ionen-Batterie → 0", risikoklasse("21700 Lithium-Ionen-Batterie 48V/36V"), 0)
    gleich("18650 → 0", risikoklasse("4er-Set 18650 3000mAh"), 0)
    gleich("Ersatzakku → 0", risikoklasse("Ersatzakku für DJI Phantom 3SE"), 0)
    gleich("FPV (Wort) → 0", risikoklasse("FPV Brille 5.8G"), 0)
    # 2. Klassen: Tags
    gleich("Tag sort-powerbanks-mini → 0 (Titel neutral)", risikoklasse("Kleines Ladegerät", ["sort-powerbanks-mini"]), 0)
    gleich("Tag sort-drohnen-fpv → 0 (Titel neutral)", risikoklasse("Flugmodell", ["sort-drohnen-fpv"]), 0)
    gleich("Tag sort-akkus-18650-lithium → 0", risikoklasse("Zellen", ["sort-akkus-18650-lithium"]), 0)
    gleich("Tag sort-batterien-akkus → 0", risikoklasse("Zellen", ["sort-batterien-akkus"]), 0)
    gleich("Tag sort-ladegeraete-netzteile → 2 (Ladegerät ohne Zelle ist kein Akku)", risikoklasse("Ladegerät Typ-C (EU-Standard)", ["sort-ladegeraete-netzteile"]), 2)
    gleich("Tag sort-drohnen-zubehoer-dji → 0 (Zubehör: bewusst mitgeprüft, kostet nur Punkte)", risikoklasse("Halterung", ["sort-drohnen-zubehoer-dji"]), 0)
    gleich("fremder Tag sort-handyhuellen (kein Treffer)", risikoklasse("Hülle", ["sort-handyhuellen"]), 2)
    gleich("Tag nur am Anfang gültig (Teilstring «x-sort-powerbanks» zählt nicht)", risikoklasse("Hülle", ["x-sort-powerbanks"]), 2)
    gleich("Modellcode «XFPV-100» ist kein FPV-Wort", risikoklasse("Modell XFPV-100 Gerät"), 2)
    # 3. Klasse 1
    gleich("Magnet → 1", risikoklasse("Magnetischer Handyhalter"), 1)
    gleich("Spray → 1", risikoklasse("Haarspray Set"), 1)
    gleich("Parfum → 1", risikoklasse("Damen Parfum 50 ml"), 1)
    gleich("«Öl» als Wort → 1", risikoklasse("Haaröl Pflege"), 2)       # kein Wortanfang: «Haaröl» ist ein Wort — bewusst 2 (Rate 4–15 %, sonst Teilwort-Fehltreffer)
    gleich("«Öl» einzeln → 1", risikoklasse("Argan Öl 100 ml"), 1)
    gleich("«Gas» als Wort → 1", risikoklasse("Camping Gas Kocher"), 1)
    gleich("«Gas» im Wort (Gasse/Gaspedal) → 2", risikoklasse("Gaspedal-Abdeckung"), 2)
    # 4. Klasse 2 und None-Festigkeit
    gleich("Pfanne → 2", risikoklasse("Haushaltspfanne mit Antihaft-Beschichtung"), 2)
    gleich("leerer Titel → 2", risikoklasse(""), 2)
    gleich("None → 2", risikoklasse(None), 2)
    gleich("Tags None → kein Absturz", risikoklasse("Pfanne", None), 2)
    # 5. Reihenfolge: Klasse vor Preis, Preis absteigend innerhalb der Klasse
    k = [("g1", "Gartenmöbel Set", 900.0, "CJ-1", ()), ("g2", "Powerbank 10000 mAh", 20.0, "CJ-2", ()), ("g3", "Mini-Drohne", 35.0, "CJ-3", ()),
         ("g4", "Magnet-Halter", 15.0, "CJ-4", ()), ("g5", "Pfanne", 120.0, "CJ-5", ()), ("g6", "Zellen", 12.0, "CJ-6", ("sort-powerbanks-mini",))]
    gleich("Reihenfolge: Klasse 0 (teuer→billig), dann 1, dann 2", [x[0] for x in sortiere(k)], ["g3", "g2", "g6", "g4", "g1", "g5"])
    gleich("KLASSE_MAX 0 → nur Klasse 0", [x[0] for x in sortiere(k, 0)], ["g3", "g2", "g6"])
    gleich("KLASSE_MAX 1 → Klassen 0 und 1", [x[0] for x in sortiere(k, 1)], ["g3", "g2", "g6", "g4"])
    gleich("Eingabe unverändert (kein Seiteneffekt)", [x[0] for x in k], ["g1", "g2", "g3", "g4", "g5", "g6"])
    gleich("4er-Tupel ohne Tags (alter Aufrufer) → kein Absturz", [x[0] for x in sortiere([("a", "Pfanne", 5.0, "CJ-9"), ("b", "Powerbank", 4.0, "CJ-8")])], ["b", "a"])
    gleich("leere Liste", sortiere([]), [])
    # 6. KLASSE_MAX aus der Umgebung
    gleich("KLASSE_MAX fehlt → 2", klasse_max_aus_env({}), 2)
    gleich("KLASSE_MAX=0", klasse_max_aus_env({"KLASSE_MAX": "0"}), 0)
    gleich("KLASSE_MAX=1", klasse_max_aus_env({"KLASSE_MAX": "1"}), 1)
    gleich("KLASSE_MAX=7 (Unsinn) → 2", klasse_max_aus_env({"KLASSE_MAX": "7"}), 2)
    gleich("KLASSE_MAX=abc → 2", klasse_max_aus_env({"KLASSE_MAX": "abc"}), 2)
    gleich("KLASSE_MAX=-1 → 2", klasse_max_aus_env({"KLASSE_MAX": "-1"}), 2)
    return f, n[0]


# Jede Schutzbedingung einzeln ausgebaut — der Test MUSS dabei rot werden (Skill messgeraet-zuerst); die Liste selbst wird nie mutiert.
PROBEN_MARKE = "# Jede Schutzbedingung einzeln ausgebaut"
MUTATIONEN = [
    ("Titel-Regel Klasse 0 fehlt (nur Tags)", 'if any(KLASSE0_TAG.search(x or "") for x in (tags or ())) or KLASSE0_TITEL.search(t):', 'if any(KLASSE0_TAG.search(x or "") for x in (tags or ())):'),
    ("Tag-Regel Klasse 0 fehlt (nur Titel)", 'if any(KLASSE0_TAG.search(x or "") for x in (tags or ())) or KLASSE0_TITEL.search(t):', "if KLASSE0_TITEL.search(t):"),
    ("Tag-Präfix ohne Anker (Teilstring trifft)", 'KLASSE0_TAG = re.compile(r"^sort-(', 'KLASSE0_TAG = re.compile(r"sort-('),
    ("Drohne fehlt in der Titelregel", "|drohne|drone|quad(?:ro)?copter|multicopter|", "|drone|quad(?:ro)?copter|multicopter|"),
    ("FPV ohne Wortgrenze (Teilwort)", r"|\bfpv\b", "|fpv"),
    ("Klasse 1 fehlt", "if KLASSE1_TITEL.search(t):\n        return 1", "if False:\n        return 1"),
    ("«Öl» ohne Wortgrenze", r"|\b[öo]l\b|\bgas\b", "|[öo]l|\\bgas\\b"),
    ("«Gas» ohne Wortgrenze", r"|\bgas\b|walkie", "|gas|walkie"),
    ("Preis aufsteigend statt absteigend", "key=lambda ck: (ck[0], -ck[1][2])", "key=lambda ck: (ck[0], ck[1][2])"),
    ("Klasse ignoriert (nur Preis)", "key=lambda ck: (ck[0], -ck[1][2])", "key=lambda ck: (-ck[1][2],)"),
    ("KLASSE_MAX ohne Wirkung", "mit = [(c, k) for c, k in mit if c <= klasse_max]", "mit = [(c, k) for c, k in mit]"),
    ("KLASSE_MAX: Unsinn wird übernommen", 'return int(v) if v.strip() in ("0", "1", "2") else 2', "return int(v) if v.strip().lstrip('-').isdigit() else 2"),
    ("Tags nur bei 5-Tupeln: 4er-Tupel stürzt ab", "k[4] if len(k) > 4 else ()", "k[4]"),
    ("Eingabe wird sortiert (Seiteneffekt)", "    mit = [(risikoklasse(k[1], k[4] if len(k) > 4 else ()), k) for k in kandidaten]", "    kandidaten.sort(key=lambda k: -k[2])\n    mit = [(risikoklasse(k[1], k[4] if len(k) > 4 else ()), k) for k in kandidaten]"),
]


def mutationen():
    quelltext = open(os.path.abspath(__file__), encoding="utf-8").read().split(PROBEN_MARKE)[0]
    ungefangen = []
    for name, alt, neu in MUTATIONEN:
        if quelltext.count(alt) != 1:
            ungefangen.append(f"{name}: Ersetzungsstelle kommt {quelltext.count(alt)}× vor (muss genau 1× stehen — die Probe ist selbst kaputt)")
            continue
        ns = {"__name__": "mutant", "__file__": os.path.abspath(__file__)}
        try:
            code = compile(quelltext.replace(alt, neu), "mutant", "exec")
        except SyntaxError as e:     # ein Mutant, der nicht einmal übersetzt, beweist nichts — die Probe ist kaputt
            ungefangen.append(f"{name}: Mutant ist kein gültiger Code ({e.msg}) — die Probe ist selbst kaputt")
            continue
        try:
            exec(code, ns)
            fehler, _ = ns["pruefen"]()
        except Exception as e:   # eine Mutation, die den Test zur Laufzeit sprengt, ist «gefangen»
            fehler = [f"Ausnahme {type(e).__name__}"]
        print(("  gefangen   " if fehler else "  UNGEFANGEN ") + name + (f"  ({fehler[0][:70]})" if fehler else ""))
        if not fehler:
            ungefangen.append(name)
    print(f"MUTATIONEN: {len(MUTATIONEN) - len(ungefangen)}/{len(MUTATIONEN)} gefangen" + ("" if not ungefangen else " — UNGEFANGEN: " + "; ".join(ungefangen)))
    return 1 if ungefangen else 0


if __name__ == "__main__":
    if "--mutationen" in sys.argv:
        sys.exit(mutationen())
    fehler, anzahl = pruefen()
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"BESTANDEN ({anzahl} Prüfungen)"))
    sys.exit(1 if fehler else 0)
