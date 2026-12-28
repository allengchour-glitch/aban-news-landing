#!/usr/bin/env python3
"""preisfehler_varianten.py — senkt Varianten, deren Preis über dem 3-fachen Einkaufspreis liegt (06.12.2026, Auftrag neu_preisfehler_varianten).

BEFUND (gemessen 06.12. 22:45 UTC, Admin-API live + Voll-Export 08:50): Zehn aktive Produkte tragen Varianten mit einem Preis, der ein Vielfaches
des eigenen Einkaufspreises (inventoryItem.unitCost) ist: Holz-Fotorahmen 135×, Kettensäge 38×, Dumbbell 20×, Kettlebell 6,6×, Bonsai-Topf 6,3×,
Zement-Hantel 4,0×, Moissanit-Ring 3,9×, Armkraft-Trainer 3,5×, Wandbilder Morandi 3,5×, Mobile SSD 3,3× (übrige Ware: 1,2–1,4×).
URSACHE (im Code gelesen, nicht vermutet): `obereGrenze()` in `cj_preis.mjs` preist ein Produkt mit der OBEREN Zahl der CJ-Preisspanne; jede
Variante erbt diesen Höchstpreis, während `cj_kosten_backfill.mjs NEU=1` (24.11., kosten_neu_runner) den EK je Variante mit ihrem eigenen
Preis und Gewicht neu rechnete → billige Varianten tragen den Preis der teuersten. `auswahl_nachruesten.py` skaliert «teurere Varianten
proportional zur günstigsten, nie billiger als heute» — mit einer Basis `heute`, die selbst vom Maximum kommt.

WAS DAS WERKZEUG TUT (je Produkt LIVE gelesen, der Export entscheidet nichts allein):
  * Je Variante Sollpreis = max( Formel aus `cj_preis.mjs`, kleinster .90-Preis ≥ EK + CHF 8 (Betreiber-Entscheid «Mindest-Stückgewinn», sonst hebt
    `mindest_stueckgewinn.py` den Preis wieder an) ). Formel: landed = u·0.9 + max(0, Fracht − 7); Preis = max(landed·1.4, landed·1.167 + 8.2,
    16.90, Verlustschutz-Boden), aufgerundet auf .90. Hier aus dem EK zurückgerechnet (landed = EK − min(Fracht, 7)); die Rechnung ist gegen
    `cj_preis.mjs` selbst geprüft (`--selbsttest`, Node-Gegenprobe).
  * NUR SENKEN, und nur Varianten mit Preis > SCHWELLE (3,0) × EK. Nie anheben.
  * AUSGENOMMEN (mit Grund im Bericht, nichts geschrieben):
      - Sperrgut-Klasse (Weisung der Hauptsitzung 06.12.): Titel mit Hantel/Dumbbell/Kettlebell/Fotorahmen, oder Versandgewicht > 10 kg —
        dort ist die Frachtformel (nur bis 1,25 kg gemessen) nicht belastbar und der EK-Deckel ist entschieden (07.12.2026: KEIN Deckel, «egal habe KK die ich immer zahlen kann»), die Sperrgut-Klasse bleibt aber ausgenommen;
      - Teile-/Zubehör-Verdacht: Variante < 10 % des Gewichts UND < 20 % des EK der schwersten/teuersten Variante desselben Produkts
        (Kettensäge: «Kette» 70 g, «Zubehör» 86 g neben der Säge mit 1'495 g) — ein Teil zum Säge-Titel für CHF 16.90 wäre ein Lockvogel;
      - Streichpreis gesetzt, EK fehlt, Produkt nicht ACTIVE, Editor/POD.
  * Schreiben: nur `price` (productVariantsBulkUpdate), Eimer-Etikette über `kollektionstexte_nachbessern.gql` (eimer_etikette.nachlauf nach
    jeder Antwort), danach ZURÜCKLESEN (neuer Preis = Soll, alle anderen Varianten unverändert: Preis, EK, SKU). Weicht etwas ab → Preise
    zurück auf den gesicherten Stand und Abbruch. Ledger `dropship/_preisfehler_varianten.tsv` (alt → neu je Variante).
  * Sicherung vor dem ersten Schreiben: ALLE Varianten der Produkte nach `dropship/alle-aufgaben-0612/neu_preisfehler_varianten/vorher.json`
    (ohne Secrets, ohne Kundendaten; wird nie überschrieben).

  python3 automation/preisfehler_varianten.py                        # Trockenlauf (Standard): Tabelle, nichts geschrieben
  SCHARF=1 python3 automation/preisfehler_varianten.py               # sichert, schreibt, liest zurück
  SCHARF=1 python3 automation/preisfehler_varianten.py --zurueck     # Preise laut Ledger zurück (nur wenn der Preis noch dem geschriebenen entspricht)
  python3 automation/preisfehler_varianten.py --selbsttest           # Köder, Node-Gegenprobe, Mutationsprobe (kein Netz zu Shopify)
  NUR_HANDLE=a,b …   andere Produkte · AUCH_AUSGENOMMENE=1  Sperrgut/Teile mit einbeziehen (nur auf Anweisung) · SCHWELLE=2.5

GESAMTBESTAND (13.12.2026, Plan-Punkt «Preisfehler-Varianten»): Der Lauf vom 06.12. sah nur die 10 Handles oben; im Export 13.12. standen 239 aktive
Produkte / 1'773 Varianten über 3× EK UND über 2× Sollpreis (z. B. Bluetooth-Grillthermometer 193.90 bei EK 6.80). Neuer Modus:
  ALLE=1 python3 automation/preisfehler_varianten.py                 # Trockenlauf über ALLE aktiven Produkte (Bericht dropship/PREISFEHLER-1312.md)
  ALLE=1 SCHARF=1 python3 automation/preisfehler_varianten.py        # schreibt höchstens CAP (40) Produkte je Lauf, Sicherung je Lauf (nie überschrieben)
Kandidaten kommen aus EINEM Bulk-Export (`preis_ausreisser_wache.export`, Cache /tmp/preis_export.jsonl ≤ 12 h); entschieden wird je Kandidat
auf dem LIVE gelesenen Stand. Im ALLE-Modus gilt zusätzlich KLAR_FAKTOR (2): nur Varianten mit Preis > 2 × Sollpreis werden gesenkt — die Grauzone
3× EK bis 2× Sollpreis (Preisleitern, Grössen) bleibt dem Betreiber/der Sitzung. Bremsen: mehr als MAX_KANDIDATEN (600) Kandidaten = Export
verdächtig → PAUSE ohne Schreiben; CAP Produkte je Lauf; Klassen-Ausnahmen `AUSNAHME_TITEL` (aus der Sichtung der Trefferliste 13.12.).

16.12.2026 (Folgeaufgabe 20, «zuerst die klaren Fälle ≥ 5×, Zubehör-Regel verfeinern»):
  * TAGESDECKEL (40) zählt die Produkte des UTC-Tages im Ledger über ALLE Läufe (Tageskette + Handlauf teilen sich die 40); schwerste Fälle zuerst
    (höchstes × EK statt alphabetisch). MIN_FAKTOR=5 senkt nur Varianten ab 5× EK.
  * Mengen-/Grössenvarianten (Optionswert mit Zahl + ml/g/cm/Stück/Pack/Set/er oder Grösse XS–XXL, ohne Zubehörwort) fallen NICHT mehr unter die
    Teile-Regel (Kühlschrank-Box: 7 Dosen 35–1000 ml für 47.90 bei EK ~5–6 waren als «Teile» ausgenommen). Dafür Leiter je Einheit (`leiter_pruefen`):
    grössere Menge mit EK < 80 % der kleineren, oder neuer Preis unter einer kleineren fairen/gesenkten Variante → zurück, melden.
  * 28.12.2026: «schief» = geerbter Höchstpreis (Regel und Messung bei SCHIEF_KLAR), im ALLE-Modus immer dabei; NUR_SCHIEF=1 nur diese, TEIL=k/n parallele Läufe.
  * EK unplausibel (CJ < 5.00 = unter dem Fracht-Boden, sonst < 3.00) → melden statt senken. Preisleitern der 6 am 06.12. gesenkten Produkte gesperrt.
  * HAND_AUSNAHME: Handsichtung der ≥ 5×-Fälle (Lockvogel-Waren unter fremdem Titel, Sperrgut-nah).

16.12.2026 abends (Prüfer-Befunde zum Lauf 14:01, Bericht-Abschnitt «Leiter-Reparatur»):
  * WERTLEITER (`wertleiter`): nach den Senkungen darf keine nicht gesenkte Variante (fair oder Grauzone) teurer sein als eine gesenkte mit mindestens
    gleichem EK → mitsenken auf eine .90-Stufe darunter (fast gleicher EK: höchstens gleich teuer), nie unter max(EK + 8, Sollpreis); sonst Senkung zurückhalten.
  * ETIKETTEN_HAND: Etikettendrucker — Etiketten einheitlich = tiefster Drucker + 1.00 (EINZIGE Stelle mit «anheben»). TEILE_IST_WARE: Gewindebohrersatz.
  * LEITER_REPARATUR=1 [SCHARF=1] [REPARATUR_TAG=…]: repariert umgekehrte Leitern der an einem Tag gesenkten Produkte (Anker = Live-Preis = Ledger-Neupreis),
    schreibt nur Wertleiter-/Hand-Fälle, Deckel REPARATUR_CAP (15), zählt nicht gegen den TAGESDECKEL (dieselben Produkte).
"""
import json
import math
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

SCHWELLE = float(os.environ.get("SCHWELLE", "3.0"))        # Preis > SCHWELLE × EK = Befund (Auftrag: 3-facher Einkaufspreis)
PREIS_EK_MAX = 3.0                                          # Obergrenze, die auch auswahl_nachruesten.py übernimmt
MIN_GEWINN = float(os.environ.get("MIN_GEWINN", "8"))      # = mindest_stueckgewinn.MIN (Betreiber «2 ja» 26.11.)
SPERRGUT_G = float(os.environ.get("SPERRGUT_G", "10000"))  # Versandgewicht über 10 kg = Sperrgut
SPERRGUT_TITEL = re.compile(r"hantel|dumbbell|kettlebell|fotorahmen", re.I)   # von der Hauptsitzung genannte Klassen
TEILE_GEWICHT = 0.10
TEILE_EK = 0.20
POD_TAGS = ("printful", "pod", "selbst-gestalten", "editor", "wunschdesign", "printful_personalized_product")
# 13.12.2026: die Druck-Shirts/-Hoodies tragen KEINEN der alten Tags (gemessen: «printful_personalized_product», «wunschdesign», «sg-bekleidung») und
# standen in der Trefferliste → Editor ist heilig (Regel 4): zusätzlich jeder Tag «printful…»/«sg-…» und der Titel «Selbst gestalten».
POD_TITEL = re.compile(r"selbst\s*-?\s*gestalten", re.I)
AUCH_AUSGENOMMENE = os.environ.get("AUCH_AUSGENOMMENE") == "1"
SCHARF = os.environ.get("SCHARF") == "1"
ALLE = os.environ.get("ALLE") == "1" or "--alle" in sys.argv
KLAR_FAKTOR = float(os.environ.get("KLAR_FAKTOR", "2.0"))   # ALLE-Modus: nur Preis > KLAR_FAKTOR × Sollpreis gilt als klarer Preisfehler
CAP = int(os.environ.get("CAP", "40"))                      # ALLE-Modus: höchstens so viele Produkte je scharfem Lauf
MAX_KANDIDATEN = int(os.environ.get("MAX_KANDIDATEN", "600"))   # mehr = Export/EK-Daten verdächtig → PAUSE
BERICHT_MD = os.environ.get("BERICHT_MD", os.path.join(REPO, "dropship", "PREISFEHLER-1312.md"))
SICHERUNG_DIR = os.environ.get("SICHERUNG_DIR", os.path.join(REPO, "dropship", "preisfehler-sicherung"))
# Klassen-Ausnahmen nach Sichtung der Trefferliste (13.12.2026): Titel, bei denen die Varianten verschiedene WAREN sind (Teile, Zubehör, Sets,
# Mengen-/Rollenlängen) oder Sperrgut, das die Frachtformel nicht trägt. Wortgrenzen bewusst (Regel 9b: «Kette» ≠ «Kettensäge», «Rolle» ≠ «Rollo»).
#   «Kissenbezug aus Baumwolle für Auto – 3-teiliger Set»: 9 Varianten sind EINZELTEILE (Schaltknaufabdeckung, Lenkradbezug) unter einem Set-Titel
#   → «ab 19.90» für ein «3-teiliges Set» wäre irreführend; «Call-System Tischlampe»: Varianten sind Systemteile (Anruftaste, Empfänger);
#   «Kettensäge»: NICHT per Titel — die Säge selbst wird gesenkt (06.12.), Kette/Zubehör fängt die Teile-Regel (Gewicht + EK); der Selbsttest hält das fest.
AUSNAHME_TITEL = re.compile(r"\b\d+-teilig\w*\s+set\b|\bcall-system\b", re.I)
# Zubehör/Ersatzteil im OPTIONSWERT einer Variante, deren EK unter ZUBEHOER_EK (50 %) des teuersten EK im Produkt liegt (Sichtung 13.12.: Uhrenarmband,
# USB-Kabel neben der Smartwatch; Ersatzfilter, Schlauch neben der Dusche; Schwimmmatte neben der Babybadewanne; Schuhfolie neben dem Spender).
# Die EK-Schwelle schützt Produkte, deren Hauptware das Wort trägt («Stahl / Armband / 1 Herz» EK 9.59 neben 17.30 bleibt senkbar).
ZUBEHOER_WERTE = re.compile(r"\b(ersatz\w*|\w*filter\w*|schlauch|\w*kabel|uhrenarmband|watch ?band|armband|\w*folie|nachfüll\w*|refill|patrone\w*|kartusche\w*|"
                            r"schwimmmatte|brotdose|anruftaste|\w*empfang\w*|zubehör|halterung|ladegerät|adapter)\b", re.I)
ZUBEHOER_EK = 0.50
# 16.12.2026 (Folgeaufgabe 20): MENGEN-/GRÖSSENVARIANTEN sind keine Teile. Die Teile-Regel (Gewicht < 10 % UND EK < 20 % der Hauptvariante) nahm bei der
# Kühlschrank-Box 7 von 10 Varianten aus — es waren einzelne Dosen 35–1000 ml für 47.90 bei EK 5.11–6.29 neben «8 Stk.»/«24 Stk.». Ein Optionswert, der
# eine Menge/Grösse nennt (Zahl + ml/l/g/kg/cm/mm/m/Stück/Stk/pcs/Pack/Set/er/teilig, oder Grösse XS–XXL) und KEIN Zubehörwort trägt, ist eine
# Mengen-/Grössenvariante: die Teile-Regel gilt für ihn nicht, dafür die LEITER-Prüfung je Einheit (unten). Zubehörwörter gewinnen immer (Regel 9b).
MENGE_WERT = re.compile(r"(?<![\d.,])\d+(?:[.,]\d+)?\s*(?:ml|cl|dl|l|liter|g|gr|kg|cm|mm|m|stk\.?|stück|stueck|pcs|pc|pieces?|pack|packs|er|teilig\w*|tlg\.?|paar|rollen?|"
                        r"x\s*\d+)(?![\w.])|\b(?:set|pack|packung|grösse|groesse|größe|menge)\b|^(?:xxs|xs|s|m|l|xl|xxl|xxxl|[2-5]xl)\b", re.I)
EINHEIT = re.compile(r"(\d+(?:[.,]\d+)?)\s*(ml|cl|dl|l|liter|g|gr|kg|cm|mm|stk\.?|stück|stueck|pcs|pc|pieces?|pack|er|paar|rollen?)(?![\w.])", re.I)
_EINHEIT_KLASSE = {"ml": ("vol", 1), "cl": ("vol", 10), "dl": ("vol", 100), "l": ("vol", 1000), "liter": ("vol", 1000), "g": ("masse", 1), "gr": ("masse", 1),
                   "kg": ("masse", 1000), "cm": ("laenge", 10), "mm": ("laenge", 1)}
# Unplausibler Einkaufspreis (Auftrag 16.12.: «fehlerhafter unitCost 0.xx führt zu falschen Überpreisen → NICHT senken, melden»). Der CJ-EK ist
# u·0.9 + Fracht mit Fracht ≥ 5 (cj_preis.mjs) → ein CJ-EK unter 5.00 kann nicht stimmen; für alle anderen gilt der Boden 3.00.
EK_MIN = float(os.environ.get("EK_MIN", "3.0"))
EK_MIN_CJ = 5.0
# Die 6 Produkte, deren Preise am 06.12. gesenkt wurden: ihre Preisleitern (22 Varianten 1.5–2.3× über Formel) nur nach Betreiber-Freigabe (Folgeaufgabe 20).
PREISLEITER_GESPERRT = {"3-karat-moissanit-ring-mit-diamantfassung-606500", "abstrakte-wandbilder-morandi-3er-set-602800",
                        "armkraft-trainingsgerat-mit-verstellbarem-grif-388160", "blumentopf-mond-bonsai-aus-purpursand-619700",
                        "kettensage-mit-lithiumbatterie-57947d", "magnetische-mobile-ssd-618700"}
# Handsichtung der ≥ 5×-Fälle (16.12.2026): Varianten, die eine ANDERE Ware unter dem Produkttitel sind — gesenkt würde der Titel «ab CHF 16.90»
# zeigen (Lockvogel, Regel der Teile-Klasse), oder die Fracht ist nicht belastbar. Nur im ALLE-Modus; Entscheid Betreiber/Sitzung von Hand.
HAND_AUSNAHME = {
    # etikettendrucker-mini-3c80f3: seit 16.12. abends NICHT mehr hier, sondern in ETIKETTEN_HAND (Einheitspreis der Etiketten knapp über dem Drucker)
    "sofa-bezug-mit-textur-muster-600500": "Kissenbezug/Hockerbezug unter dem Sofa-Bezug-Titel (Lockvogel)",
    "laufwasser-rucksack-mit-reflektoren-dd36a3": "Trinkflaschen/Beutel unter dem Rucksack-Titel (Lockvogel)",
    "transferpapier-a4-dunkel-und-hell-d1ed4d": "1 Blatt als «ab»-Preis eines Papier-Sets — Stückelung von Hand entscheiden",
    "pectoral-trainingsgerat-36-kg-bis-90-kg-802176": "Kraftgerät 36–90 kg: Fracht/Gewicht (970 g) nicht belastbar, Sperrgut-nah",
    "minimalistisches-schwarzes-moissanit-tennis-ar-639400": "28.12.: 4 mm / 20 cm mit EK 9.30 neben 50–115 — Silber mit Moissanit gibt es dafür nicht, andere Ware oder falscher EK",
    "mikrojet-reispapier-fur-kunstreproduktionen-168000": "28.12.: 50-m-Rolle mit 85 g Versandgewicht — Gewicht falsch, damit auch die Fracht im EK",
    "stickschal-195-cm-627600": "28.12.: nur «Rosa» mit halbem EK bei gleichem Gewicht — EK prüfen",
    "elegante-stiletto-high-heels-mit-spitzer-zehe-637000": "28.12.: 35 / 5 cm mit 391 g neben 1'030 g derselben Reihe — Gewicht falsch",
    "tragbare-sponge-matratze-fur-kinder-und-studen-623616": "28.12.: Matratze 60 × 200 cm mit 270 g — Gewicht falsch, damit auch die Fracht im EK",
    "samtkissenbezug-mit-spitze-632500": "28.12.: «Mit Füllung» 150 g, «Nur Bezug» 470 g — Bezeichnungen vertauscht, erst die Namen berichtigen",
}
# HAND_AUSNAHME (16.12.2026 abends, Prüfer-Befund 2): Der Lauf 14:01 (alter Code) senkte beim Etikettendrucker die Drucker UND «40x60mm 5Stück»
# (30.90) — damit war eine Etikettenpackung der tiefste Preis des Produkts («Drucker ab 30.90»), während «1Rolle 50x30mm», «40x60mm 1Stück» und
# «50x30 Meter Grün» bei EK 7.72–8.32 auf 124.90 (16×) stehen blieben. Die Etiketten werden OHNE Drucker verkauft (Verbrauchsmaterial; Gewicht 60–350 g
# neben 425–1'850 g der Drucker). Entscheid: ALLE Etiketten-Varianten auf EINEN Preis = tiefster Druckerpreis + eine .90-Stufe (nie unter EK + 8 /
# Sollpreis der Variante). Das ist die EINZIGE Stelle, an der das Werkzeug einen Preis ANHEBEN darf (Auftrag 16.12.: «ausnahmsweise anheben»);
# Entfernen/Ausblenden ist nicht erlaubt. Die Etiketten bleiben aus der Wertleiter heraus (sonst würden sie unter die Drucker gezogen).
ETIKETTEN_HAND = {"etikettendrucker-mini-3c80f3": "Etiketten (ohne Drucker) einheitlich knapp über dem tiefsten Druckerpreis"}
ETIKETT_WERT = re.compile(r"\d+\s*x\s*\d+|roll", re.I)    # «1Rolle 50x30mm», «40x60mm 5Stück», «50x30 Meter Grün»
ETIKETT_MAX_G = 400                                         # «Weiss 3Rollen 50x30mm» (775 g, EK 54) ist Drucker + Rollen, keine Etikettenpackung
# Gezielte Ausnahme von der Teile-Regel (16.12.2026, Befund 3): Im «Gewindebohrersatz» sind die Einzelbohrer M3–M10 (70–120 g, EK 6.86–8.41) eigene
# WARE, kein Zubehör — als «Teile» blieben sie auf 60.90 und damit teurer als das 6er-Set (26.90). Als allgemeine Regel («Einzelstück im Set-Titel ist
# Ware») wäre sie nicht kollateralfrei: genau diese Form hat das Auto-Kissenbezug-Set (Schaltknaufabdeckung als «Set ab 19.90») — darum je Handle.
TEILE_IST_WARE = {"gewindebohrersatz-e9182d": "Einzelbohrer M3–M10 sind eigenständige Ware, kein Zubehör"}
# WERTLEITER (16.12.2026 abends, Befund 1): Nach den Senkungen darf keine NICHT gesenkte Variante (fair ≤ 3× EK oder Grauzone) teurer sein als eine
# gesenkte Variante mit MINDESTENS gleichem EK. Der EK ist die Achse für «grösser/höherwertig» (Grösse, Menge, Speicher, Stückzahl, Modell): Sofa-Bezug
# 70×70 (EK 13.34) 42.90 neben 70×120 (EK 19.57) 27.90, USB 64 GB 43.90 neben 128 GB 28.90, Laptopständer 1 Stück 48.90 neben 2 Stück 35.90.
# Ziel = eine .90-Stufe unter der billigsten höherwertigen Variante (EK ≥ WERT_MARGE darüber), bei fast gleichem EK höchstens gleich teuer; nie unter
# max(EK + 8, eigener Sollpreis). Geht das nicht, wird die Senkung der höherwertigen Variante zurückgehalten (nur so tief, dass die Leiter hält).
WERT_MARGE = float(os.environ.get("WERT_MARGE", "0.05"))
SCHREIBEN = ("senken", "anheben")          # «anheben» entsteht nur in ETIKETTEN_HAND
MIN_FAKTOR = float(os.environ.get("MIN_FAKTOR", "0"))   # ALLE-Modus: nur Varianten ab MIN_FAKTOR × EK senken (16.12.: «zuerst ≥ 5×»); 0 = aus
TAGESDECKEL = int(os.environ.get("TAGESDECKEL", "40"))  # höchstens so viele Produkte je UTC-Tag über ALLE Läufe (Ledger gezählt)


def menge(werte):
    """(klasse, menge) aus einem Optionswert, sonst None. Stück-Angaben → ('stueck', n); ml/l → ('vol', ml); g/kg → ('masse', g); cm/mm → ('laenge', mm).
    Nur wenn der Wert GENAU EINE Mengenangabe trägt (zwei Zahlen = Masse wie «30×40 cm» → keine Leiter)."""
    t = (werte or "").replace("×", "x")
    ms = EINHEIT.findall(t)
    if len(ms) != 1 or re.search(r"\d\s*x\s*\d", t, re.I):
        return None
    zahl, einheit = float(ms[0][0].replace(",", ".")), ms[0][1].lower().rstrip(".")
    if einheit in _EINHEIT_KLASSE:
        k, f = _EINHEIT_KLASSE[einheit]
        return (k, zahl * f)
    return ("stueck", zahl)


def ist_mengenvariante(werte, zubehoer_werte=None):
    zubehoer_werte = ZUBEHOER_WERTE if zubehoer_werte is None else zubehoer_werte
    w = werte or ""
    return bool(MENGE_WERT.search(w) or any(MENGE_WERT.search(x.strip()) for x in w.split("/"))) and not zubehoer_werte.search(w)


def ek_unplausibel(ek, sku):
    return ek < (EK_MIN_CJ if str(sku or "").upper().startswith("CJ") else EK_MIN)


def leiter_pruefen(prod, out, wert=False):
    """Preisvergleich JE EINHEIT nach dem Plan, innerhalb einer Mengenklasse (Stück/ml/g/mm). Eine gesenkte Variante mit MEHR Menge wird zurückgenommen
    (ausgenommen, melden), wenn (a) ihr EK unter 80 % des EK einer Variante mit WENIGER Menge liegt (grössere Packung billiger im Einkauf = EK
    verdächtig), oder (b) ihr neuer Preis unter dem Preis einer kleineren Variante landet, die gesenkt wird oder FAIR bepreist bleibt (≤ 3× EK, «ok»)
    — die Leiter kippt («4 Stück» billiger als «2 Stück»). Eine kleinere Variante, die selbst über 3× EK steht und nur ausgenommen ist (Grauzone),
    zählt für (b) nicht: dort ist die kleine Variante zu teuer, nicht der EK der grossen falsch (Sichtung 16.12.: Knieschoner 2er-Set, Epoxykleber).
    Wiederholt bis stabil."""
    werte = {v["id"]: v.get("werte") for v in prod["varianten"]}
    while True:
        geaendert = False
        mengen = {}
        for e in out:
            m = menge(werte.get(e["id"]))
            if m:
                mengen.setdefault(m[0], []).append((m[1], e))
        for _, liste in mengen.items():
            for q, e in liste:
                if e["aktion"] != "senken":
                    continue
                for q2, e2 in liste:
                    if not q2 < q - 1e-9:
                        continue
                    if e2.get("ek") and e.get("ek") and e["ek"] < 0.8 * e2["ek"]:
                        e.update(aktion="ausgenommen", neu=None,
                                 grund=f"Mengenleiter: EK {e['ek']:.2f} von {werte.get(e['id'])} unter 80 % von {werte.get(e2['id'])} ({e2['ek']:.2f}) — EK prüfen, melden")
                        geaendert = True
                        break
                    if e2["aktion"] not in ("senken", "ok"):
                        continue
                    # 16.12. abends: kleinere FAIRE Variante mit kleinerem EK → nicht die grosse zurückhalten, sondern die kleine per Wertleiter
                    # mitsenken (USB 64 GB 43.90 / 128 GB → 28.90; Laptopständer 1 Stück 48.90 / 2 Stück → 35.90). Bleibt: grössere Menge mit KLEINEREM EK.
                    if wert and e2["aktion"] == "ok" and e2.get("ek") and e["ek"] >= e2["ek"] - 1e-9:
                        continue
                    p2 = e2["neu"] if e2["aktion"] == "senken" else e2["alt"]
                    if e["neu"] < p2 - 0.005:
                        e.update(aktion="ausgenommen", neu=None,
                                 grund=f"Mengenleiter würde kippen (je Einheit): {werte.get(e['id'])} → {e['neu']:.2f} unter {werte.get(e2['id'])} {p2:.2f} — EK prüfen, melden")
                        geaendert = True
                        break
        if not geaendert:
            return out

def unter_neunzig(p):
    """Höchster .90-Preis STRIKT unter p (eine .90-Stufe tiefer: 23.90 → 22.90, 24.50 → 23.90)."""
    return _runde2(math.floor(p - 0.90 - 1e-9) + 0.90)


def boden_variante(e):
    """Tiefster erlaubter Preis einer Variante: max(EK + 8 auf .90, eigener Sollpreis)."""
    return max(ziel_plus(e["ek"]), sollpreis_aus_ek(e["ek"], e.get("gramm")))


# 28.12.2026 — GEERBTER HÖCHSTPREIS («schief»): Der Importer preist nach dem oberen Ende der CJ-Spanne, jede Ausführung erbt diesen Preis. Steht die TEUERSTE
# Ausführung auf der Hausformel (≤ SCHIEF_OBEN × Sollpreis), gilt die Formel für diesen Artikel — dann ist eine kleinere Ausführung über SCHIEF_KLAR × Sollpreis kein
# «Grauzonen-Fall» mehr, sondern derselbe Fehler (Sofaauflage 70 × 70 cm für 46.90 statt 17.90, weil 110 × 380 cm so viel kostet). Gemessen 28.12.: 528 Artikel,
# 1'847 Ausführungen. Alle Ausnahmen (Teile, Zubehör, Sperrgut, Editor, Handsichtung, Mengen- und Wertleiter) gelten unverändert.
SCHIEF_KLAR = float(os.environ.get("SCHIEF_KLAR", "1.35"))
SCHIEF_OBEN = float(os.environ.get("SCHIEF_OBEN", "1.2"))


def schief(paare):
    """paare = [(preis, ek, gramm|None)] ALLER Ausführungen → True, wenn die teuerste auf der Hausformel steht und eine andere mindestens SCHIEF_KLAR × darüber."""
    if len(paare) < 2 or any(not ek or ek <= 0 for _, ek, _ in paare):
        return False
    r = [(ek, preis / sollpreis_aus_ek(ek, g)) for preis, ek, g in paare]
    oben = max(ek for ek, _ in r)
    return max(x for ek, x in r if ek >= oben * 0.98) <= SCHIEF_OBEN + 1e-9 and any(x > SCHIEF_KLAR + 1e-9 for _, x in r)


def regel_fuer(p, klar):
    """Schwellen je Artikel: «schief» → SCHIEF_KLAR ohne die 3×-EK-Hürde, sonst die alte Regel. klar = 0 (Handauswahl NUR_HANDLE) bleibt unberührt."""
    if klar and schief([(v["preis"], v.get("ek"), v.get("gramm")) for v in p["varianten"]]):
        return {"klar": min(klar, SCHIEF_KLAR), "schwelle": 1.0}
    return {"klar": klar}


def _preis_jetzt(e):
    return e["neu"] if e["aktion"] in SCHREIBEN else e["alt"]


def _wert_kandidat(e):
    """Nicht gesenkte Variante, die die Wertleiter mitsenken darf: fair (ok) oder nur wegen der Preisschwelle ausgenommen (Grauzone, MIN_FAKTOR).
    Strukturelle Ausnahmen (Teile, Zubehör, Sperrgut, POD, Handsichtung, gesperrt, EK unplausibel, Streichpreis, Mengenleiter) bleiben unberührt."""
    if e.get("hand") or not e.get("ek") or e["ek"] <= 0:
        return False
    if e["aktion"] == "ok" or e.get("wl"):
        return True
    return e["aktion"] == "ausgenommen" and str(e.get("grund") or "").startswith(("Grauzone", "unter "))


def wertleiter(prod, out, referenzen=(), marge=None, melden=None):
    """Wertleiter über den EK (Regel oben bei WERT_MARGE). Anker = gesenkte Varianten (aktion «senken», nicht Hand-Regel) und `referenzen`
    (Reparaturmodus: heute schon live gesenkte Varianten zu ihrem jetzigen Preis). Ein Kandidat a, der teurer ist als ein Anker b mit EK_b ≥ EK_a,
    wird mitgesenkt (aktion «senken», wl=True) — Kaskade bis stabil, höchster EK zuerst. Kein Platz über dem Boden: die Senkung von b wird
    zurückgehalten (b.neu = Boden_a + 1.00, sonst ausgenommen); ist b schon live (Referenz), kommt der Fall in `melden`."""
    marge = WERT_MARGE if marge is None else marge
    werte = {v["id"]: v.get("werte") for v in prod["varianten"]}
    refs = set(referenzen)
    melden = [] if melden is None else melden

    def anker(b):
        return b.get("ek") and ((b["aktion"] == "senken" and not b.get("hand")) or b["id"] in refs)

    for _ in range(200):
        geaendert = False
        for a in sorted(out, key=lambda e: -(e.get("ek") or 0)):
            if not _wert_kandidat(a) or a["id"] in refs:
                continue
            pa = _preis_jetzt(a)
            hoeher = [b for b in out if b is not a and anker(b) and b["ek"] >= a["ek"] - 1e-9 and _preis_jetzt(b) < pa - 0.005]
            if not hoeher:
                continue
            klar_hoeher = [b for b in hoeher if b["ek"] >= a["ek"] * (1 + marge) - 1e-9]
            boden = boden_variante(a)
            if klar_hoeher:
                b0 = min(klar_hoeher, key=_preis_jetzt)
                if boden > _preis_jetzt(b0) + 0.005:          # kein Platz: Senkung von b0 zurückhalten (b0 knapp über dem Boden von a)
                    if b0["id"] in refs:
                        melden.append(f"{werte.get(a['id'])} ({pa:.2f}, Boden {boden:.2f}) über live gesenkter {werte.get(b0['id'])} {_preis_jetzt(b0):.2f} — nicht lösbar ohne Anheben")
                        refs.discard(b0["id"])               # nicht erneut prüfen
                    else:
                        hoch = _runde2(boden + 1.0)
                        if hoch < b0["alt"] - 0.005:
                            b0.update(neu=hoch, grund=b0["grund"] + f" · Wertleiter: Senkung zurückgehalten auf {hoch:.2f} (über {werte.get(a['id'])}, Boden {boden:.2f})")
                        else:
                            b0.update(aktion="ausgenommen", neu=None, grund=f"Wertleiter: Senkung zurückgehalten (läge unter {werte.get(a['id'])}, Boden {boden:.2f})")
                    geaendert = True
                    continue
            # Ziel: unter ALLEN freien Varianten mit mindestens gleichem EK (auch unberührte faire, die billiger sind als der Anker) —
            # eine .90-Stufe darunter bei klar höherem EK, höchstens gleich teuer bei fast gleichem EK; nie unter den eigenen Boden
            caps = [(unter_neunzig(_preis_jetzt(b)) if b["ek"] >= a["ek"] * (1 + marge) - 1e-9 else _preis_jetzt(b), b) for b in out
                    if b is not a and b.get("ek") and b["ek"] >= a["ek"] - 1e-9 and (anker(b) or _wert_kandidat(b))]
            ziel, b0 = min(caps, key=lambda x: x[0])
            neu = max(ziel, boden)
            if neu < pa - 0.005:
                a.update(aktion="senken", neu=neu, wl=True,
                         grund=f"Wertleiter: über {werte.get(b0['id'])} ({_preis_jetzt(b0):.2f}, EK {b0['ek']:.2f}) → {neu:.2f} (Boden {boden:.2f})")
                geaendert = True
        if not geaendert:
            return out
    return out


def etiketten_regel(prod, out):
    """ETIKETTEN_HAND: alle Etiketten-Varianten auf EINEN Preis = tiefster Druckerpreis + 1.00 (je Variante nie unter ihren Boden). Darf anheben."""
    etik = [e for e in out if e.get("hand")]
    drucker = [_preis_jetzt(e) for e in out if not e.get("hand") and e.get("ek")]
    if not etik or not drucker:
        for e in etik:
            e.update(aktion="ausgenommen", neu=None, grund="HAND Etiketten: kein Drucker zum Vergleich — von Hand")
        return out
    ziel = _runde2(min(drucker) + 1.0)
    for e in etik:
        z = max(ziel, boden_variante(e))
        if abs(z - e["alt"]) < 0.005:
            e.update(aktion="ok", neu=None, grund=f"HAND Etiketten: Einheitspreis {z:.2f} (tiefster Drucker {min(drucker):.2f})")
        else:
            e.update(aktion="senken" if z < e["alt"] else "anheben", neu=z,
                     grund=f"HAND Etiketten: Einheitspreis {z:.2f} = tiefster Drucker {min(drucker):.2f} + 1.00 (Ausnahme: Anheben erlaubt)")
    return out


LEDGER = os.path.join(REPO, "dropship", "_preisfehler_varianten.tsv")
VORHER = os.environ.get("VORHER", os.path.join(REPO, "dropship", "alle-aufgaben-0612", "neu_preisfehler_varianten", "vorher.json"))
BERICHT = os.environ.get("BERICHT", os.path.join(REPO, "dropship", "alle-aufgaben-0612", "neu_preisfehler_varianten", "plan.json"))

HANDLES_0612 = [
    "holz-fotorahmen-aus-schwarzer-walnuss-rechteck-605400",
    "kettensage-mit-lithiumbatterie-57947d",
    "hexagonaler-gummieinsatz-dumbbell-12-5-kg-39a41a",
    "gusseiserne-kettlebell-4-24-kg-866816",
    "blumentopf-mond-bonsai-aus-purpursand-619700",
    "verstellbare-zement-hantel-mit-gummibeschichtu-285440",
    "3-karat-moissanit-ring-mit-diamantfassung-606500",
    "armkraft-trainingsgerat-mit-verstellbarem-grif-388160",
    "abstrakte-wandbilder-morandi-3er-set-602800",
    "magnetische-mobile-ssd-618700",
]

# ---------------------------------------------------------------- Preisformel (Port von automation/cj_preis.mjs, per Node geprüft)
GEB_P, GEB_F, FX, RABATT_RESERVE = 0.029, 0.30, 0.015, 0.15     # = cj_preis.mjs / marge_wahrheit.py / preis_verlustschutz.py


def _runde2(x):
    """JS `toFixed(2)`: kaufmännisch (Hälfte nach oben) auf dem exakten Binärwert — Pythons round() rundet Hälften zur geraden Zahl."""
    return float(Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def fracht(gramm):
    """cj_preis.mjs `fracht`: max(5, 3.4 + 16.3·kg)."""
    return max(5.0, 3.4 + 16.3 * (float(gramm or 0) / 1000.0))


def boden_verlustschutz(kosten_voll):
    """cj_preis.mjs `bodenVerlustschutz`."""
    return (kosten_voll + GEB_F) / (1 - GEB_P - FX) / (1 - RABATT_RESERVE)


def auf_neunzig(p):
    """cj_preis.mjs `aufNeunzig`: aufgerundet auf .90, nie darunter."""
    b = math.floor(p) + 0.90
    return _runde2(b if b >= p - 1e-9 else b + 1.0)


def kosten_cj(usd, gramm):
    """cj_preis.mjs `kosten`: u·0.9 + Fracht, auf 2 Stellen (= unitCost)."""
    return _runde2(float(usd) * 0.9 + fracht(gramm))


def chf_cj(usd, gramm):
    """cj_preis.mjs `chf`: Verkaufspreis aus CJ-Preis (USD) und Versandgewicht (g)."""
    u = float(usd)
    gap = max(0.0, fracht(gramm) - 7)
    landed = u * 0.9 + gap
    p = max(landed * 1.4, landed * 1.167 + 8.2, 16.90, boden_verlustschutz(kosten_cj(u, gramm)))
    return auf_neunzig(p)


def formel_preis(ek, gramm):
    """Dieselbe Formel, aus dem EK zurückgerechnet: landed = EK − min(Fracht, 7). Ohne Gewicht (0/None) wird die kleinste Fracht (5) angenommen —
    das ergibt das höhere landed und damit nie einen zu niedrigen Preis."""
    fr = fracht(gramm) if gramm else 5.0
    landed = float(ek) - min(fr, 7.0)
    p = max(landed * 1.4, landed * 1.167 + 8.2, 16.90, boden_verlustschutz(float(ek)))
    return auf_neunzig(p)


def ziel_plus(ek, minimum=None):
    """mindest_stueckgewinn.zielpreis: kleinster .90-Preis ≥ EK + MIN_GEWINN."""
    roh = float(ek) + (MIN_GEWINN if minimum is None else minimum)
    b = math.floor(roh) + 0.90
    return _runde2(b if b >= roh - 1e-9 else b + 1.0)


def sollpreis_aus_ek(ek, gramm):
    return max(formel_preis(ek, gramm), ziel_plus(ek))


def sollpreis_cj(usd, gramm):
    """Preis einer CJ-Variante aus ihren EIGENEN CJ-Daten (cj_preis.chf), nie unter EK + MIN_GEWINN — die Rechnung, die `auswahl_nachruesten.py`
    je Variante braucht, wenn der Preis des Einzelprodukts vom oberen Ende der CJ-Spanne stammt."""
    return max(chf_cj(usd, gramm), ziel_plus(kosten_cj(usd, gramm)))


# ---------------------------------------------------------------- Bewertung (reine Funktion, kein Netz)
def gewicht_gramm(w):
    """Shopify measurement.weight {value, unit} → Gramm (None, wenn unbekannt)."""
    if not w or not w.get("value"):
        return None
    f = {"GRAMS": 1.0, "KILOGRAMS": 1000.0, "POUNDS": 453.592, "OUNCES": 28.3495}.get(str(w.get("unit") or "GRAMS").upper())
    return float(w["value"]) * f if f else None


def bewerte(prod, schwelle=None, sperrgut_g=None, sperrgut_titel=None, teile=True, nur_senken=True, auch_ausgenommene=None, klar=0.0, ausnahme_titel=None,
            zubehoer_werte=None, pod_titel=None, mengen_regel=True, leiter=True, min_faktor=None, wert=True, referenzen=(), nur_leiter=False,
            teile_ist_ware=None, etiketten=True, melden=None):
    """prod = {handle, titel, status, tags[], varianten[{id, sku, preis, streich, ek, gramm}]} → Liste je Variante
    {id, sku, aktion: senken|anheben|ok|ausgenommen, grund, alt, neu, ek, verhaeltnis}. Parameter sind nur für die Mutationsprobe offen —
    ausser `referenzen` (Reparaturmodus: schon live gesenkte Varianten = Anker der Wertleiter) und `nur_leiter` (Reparatur: reguläre Senkungen
    werden NICHT geschrieben, nur Wertleiter/Hand-Regeln; der Tageslauf macht den Rest)."""
    teile_ist_ware = TEILE_IST_WARE if teile_ist_ware is None else teile_ist_ware
    schwelle = SCHWELLE if schwelle is None else schwelle
    sperrgut_g = SPERRGUT_G if sperrgut_g is None else sperrgut_g
    sperrgut_titel = SPERRGUT_TITEL if sperrgut_titel is None else sperrgut_titel
    auch = AUCH_AUSGENOMMENE if auch_ausgenommene is None else auch_ausgenommene
    ausnahme_titel = AUSNAHME_TITEL if ausnahme_titel is None else ausnahme_titel
    zubehoer_werte = ZUBEHOER_WERTE if zubehoer_werte is None else zubehoer_werte
    pod_titel = POD_TITEL if pod_titel is None else pod_titel
    out = []
    vs = prod["varianten"]
    max_g = max([v["gramm"] for v in vs if v.get("gramm")] or [0])
    max_ek = max([v["ek"] for v in vs if v.get("ek")] or [0])
    tags = [t.lower() for t in (prod.get("tags") or [])]
    for v in vs:
        ek, preis = v.get("ek"), v["preis"]
        e = {"id": v["id"], "sku": v.get("sku"), "werte": v.get("werte"), "gramm": v.get("gramm"), "alt": preis, "neu": None, "ek": ek, "verhaeltnis": None, "aktion": "ok", "grund": ""}
        out.append(e)
        if prod.get("status") != "ACTIVE":
            e.update(aktion="ausgenommen", grund="Produkt nicht ACTIVE"); continue
        if any(t in tags for t in POD_TAGS) or any(t.startswith(("printful", "sg-")) for t in tags) or pod_titel.search(prod.get("titel") or ""):
            e.update(aktion="ausgenommen", grund="Editor/POD"); continue
        if not ek or ek <= 0:
            e.update(aktion="ausgenommen", grund="kein Einkaufspreis"); continue
        e["verhaeltnis"] = round(preis / ek, 2)
        if preis <= schwelle * ek + 1e-9:
            e.update(grund=f"≤ {schwelle:g}× EK"); continue
        if v.get("streich"):
            e.update(aktion="ausgenommen", grund="Streichpreis gesetzt"); continue
        if not auch:
            if sperrgut_titel.search(prod.get("titel") or "") or (v.get("gramm") or 0) > sperrgut_g:
                e.update(aktion="ausgenommen", grund="Sperrgut (Hantel/Kettlebell/Fotorahmen oder > 10 kg)"); continue
            if klar and prod.get("handle") in HAND_AUSNAHME:
                e.update(aktion="ausgenommen", grund=f"Handsichtung: {HAND_AUSNAHME[prod['handle']]}"); continue
            if klar and prod.get("handle") in PREISLEITER_GESPERRT:
                e.update(aktion="ausgenommen", grund="Preisleiter 06.12. gesenkt — weitere Senkung nur nach Betreiber-Freigabe"); continue
            if ek_unplausibel(ek, v.get("sku")):
                e.update(aktion="ausgenommen", grund=f"EK unplausibel ({ek:.2f} unter {EK_MIN_CJ if str(v.get('sku') or '').upper().startswith('CJ') else EK_MIN:.2f}) — melden, nicht senken"); continue
            if (teile and max_g and v.get("gramm") and v["gramm"] < TEILE_GEWICHT * max_g and ek < TEILE_EK * max_ek
                    and not (mengen_regel and ist_mengenvariante(v.get("werte"), zubehoer_werte)) and prod.get("handle") not in teile_ist_ware):
                e.update(aktion="ausgenommen", grund="Teile-/Zubehör-Verdacht (Gewicht und EK weit unter der Hauptvariante)"); continue
            if ausnahme_titel.search(prod.get("titel") or ""):
                e.update(aktion="ausgenommen", grund="Klassen-Ausnahme (Titel, Sichtung 13.12.)"); continue
            if max_ek and ek < ZUBEHOER_EK * max_ek and zubehoer_werte.search(v.get("werte") or ""):
                e.update(aktion="ausgenommen", grund="Zubehör/Ersatzteil im Optionswert (EK unter 50 % der Hauptvariante)"); continue
        soll = sollpreis_aus_ek(ek, v.get("gramm"))
        if klar and preis <= klar * soll + 1e-9:
            e.update(aktion="ausgenommen", grund=f"Grauzone: über {schwelle:g}× EK, aber ≤ {klar:g}× Sollpreis {soll:.2f} — nicht automatisch"); continue
        if nur_senken and soll >= preis - 0.005:
            e.update(grund=f"Sollpreis {soll:.2f} nicht niedriger — nie anheben"); continue
        mf = MIN_FAKTOR if min_faktor is None else min_faktor
        if klar and mf and preis < mf * ek - 1e-9:
            e.update(aktion="ausgenommen", grund=f"unter {mf:g}× EK — erst nach den klaren Fällen (MIN_FAKTOR)"); continue
        e.update(aktion="senken", neu=soll, grund=f"{e['verhaeltnis']}× EK → Sollpreis {soll:.2f}")
    if leiter:
        out = leiter_pruefen(prod, out, wert=wert and not auch)
    hand_etik = bool(etiketten and klar and prod.get("handle") in ETIKETTEN_HAND and not auch)
    if hand_etik:   # Etiketten vor der Wertleiter markieren (bleiben draussen), Preis danach aus dem tiefsten Drucker
        for e in out:
            if ETIKETT_WERT.search(e.get("werte") or "") and (e.get("gramm") or 0) <= ETIKETT_MAX_G and e.get("ek") and prod.get("status") == "ACTIVE":
                e.update(hand=True, aktion="ausgenommen", neu=None, grund="HAND Etiketten")
    if nur_leiter:   # Reparatur: reguläre Senkungen ausser der gezielten Teile-Ausnahme nicht schreiben (Tageslauf) — als «ok» bleiben sie Kandidaten
        for e in out:
            if e["aktion"] == "senken" and not e.get("hand") and prod.get("handle") not in teile_ist_ware:
                e.update(aktion="ok", neu=None, grund="regulär senkbar — Tageslauf, nicht Reparatur")
    if wert and not auch:
        out = wertleiter(prod, out, referenzen=referenzen, melden=melden)
    if hand_etik:
        out = etiketten_regel(prod, out)
    return out


# ---------------------------------------------------------------- Shopify
LESEN = '''query($h:String!){productByIdentifier(identifier:{handle:$h}){id handle title status tags productType updatedAt
 variants(first:250){nodes{id sku title price compareAtPrice selectedOptions{name value}
   inventoryItem{unitCost{amount} measurement{weight{value unit}}}}}}}'''


def _gql():
    from kollektionstexte_nachbessern import gql   # Retry, Drossel und eimer_etikette.nachlauf nach JEDER Antwort
    return gql


def lies(handle, gql=None):
    gql = gql or _gql()
    p = gql(LESEN, {"h": handle})["productByIdentifier"]
    if not p:
        return None
    vs = []
    for v in p["variants"]["nodes"]:
        ii = v.get("inventoryItem") or {}
        uc = (ii.get("unitCost") or {}).get("amount")
        vs.append({"id": v["id"], "sku": v.get("sku"), "preis": float(v["price"]),
                   "streich": float(v["compareAtPrice"]) if v.get("compareAtPrice") else None,
                   "ek": float(uc) if uc not in (None, "") else None,
                   "gramm": gewicht_gramm((ii.get("measurement") or {}).get("weight")),
                   "werte": " / ".join(o["value"] for o in v.get("selectedOptions") or [])})
    return {"id": p["id"], "handle": p["handle"], "titel": p["title"], "status": p["status"], "tags": p["tags"], "varianten": vs}


def sichere(produkte, pfad=VORHER):
    """Vorher-Stand ALLER Varianten (nie überschreiben: die erste Sicherung ist der echte Vorher-Stand)."""
    if os.path.exists(pfad):
        return False
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    doc = {"gesichert": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "quelle": "Shopify Admin API, live gelesen",
           "hinweis": "Preise je Variante vor dem Senken (neu_preisfehler_varianten); Rückweg: SCHARF=1 python3 automation/preisfehler_varianten.py --zurueck",
           "produkte": produkte}
    teil = pfad + ".teil"
    with open(teil, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.flush(); os.fsync(f.fileno())
    os.replace(teil, pfad)
    return True


def setze_preise(produkt_id, paare, gql=None):
    """paare = [(variant_gid, preis_str)] → productVariantsBulkUpdate (NUR price). Wirft bei userErrors."""
    gql = gql or _gql()
    r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){'
            'productVariants{id price} userErrors{field message}}}',
            {"p": produkt_id, "v": [{"id": vid, "price": f"{float(pr):.2f}"} for vid, pr in paare]})["productVariantsBulkUpdate"]
    if r["userErrors"]:
        raise RuntimeError(f"productVariantsBulkUpdate: {r['userErrors']}")
    return r


def ledger(*felder):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in felder) + "\n")
        f.flush(); os.fsync(f.fileno())


def heute_geschrieben(pfad=None, tag=None):
    """Zahl der Produkte, die am UTC-Tag `tag` laut Ledger gesenkt wurden (Tagesdeckel über alle Läufe)."""
    pfad = pfad or LEDGER
    tag = tag or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if not os.path.exists(pfad):
        return 0
    return len({z.split("\t")[1] for z in open(pfad, encoding="utf-8") if z.startswith(tag) and z.count("\t") >= 2})


def pruefe_zurueckgelesen(vorher, nachher, entsch):
    """Liste von Abweichungen (leer = in Ordnung): geänderte Varianten = Soll, ALLE anderen unverändert (Preis, EK, SKU), gleiche Anzahl."""
    fehler = []
    if nachher is None:
        return ["Produkt nicht mehr lesbar"]
    if nachher["status"] != vorher["status"]:
        fehler.append(f"Status {vorher['status']} → {nachher['status']}")
    vor = {v["id"]: v for v in vorher["varianten"]}
    nach = {v["id"]: v for v in nachher["varianten"]}
    if set(vor) != set(nach):
        fehler.append("Variantenmenge geändert")
    soll = {e["id"]: e["neu"] for e in entsch if e["aktion"] in SCHREIBEN}
    for vid, v in vor.items():
        n = nach.get(vid)
        if not n:
            continue
        erwartet = soll.get(vid, v["preis"])
        if abs(n["preis"] - erwartet) > 0.005:
            fehler.append(f"{v['sku']}: Preis {n['preis']:.2f} statt {erwartet:.2f}")
        if n["ek"] != v["ek"] or n["sku"] != v["sku"]:
            fehler.append(f"{v['sku']}: EK/SKU verändert ({v['ek']}→{n['ek']}, {v['sku']}→{n['sku']})")
    return fehler


def kandidaten_aus_export(prod, schwelle=None, klar=None, toleranz=0.0):
    """Reine Funktion auf `preis_ausreisser_wache.lies_export` → Handles mit mindestens einer Variante über schwelle × EK UND über klar × Sollpreis
    (Sollpreis ohne Gewicht = kleinste Fracht, also der HÖCHSTE mögliche Sollpreis → nie zu viele Kandidaten). Nur Vorauswahl: entschieden wird live."""
    schwelle = SCHWELLE if schwelle is None else schwelle
    klar = KLAR_FAKTOR if klar is None else klar
    out = []
    for p in prod.values():
        for preis, ek in p.get("paare") or []:
            if ek and ek > 0 and preis > schwelle * ek + 1e-9 and preis > klar * sollpreis_aus_ek(ek, None) + toleranz:
                out.append(p["handle"])
                break
    return sorted(out)


def schiefe_aus_export(prod):
    """Handles mit geerbtem Höchstpreis (Regel `schief`, ohne Gewicht = höchster möglicher Sollpreis → nie zu viele). Vorauswahl, entschieden wird live."""
    return sorted(p["handle"] for p in prod.values() if schief([(preis, ek, None) for preis, ek in p.get("paare") or []]))


HAND_MARKE = "<!-- HANDABSCHNITTE: alles ab hier überlebt den Trockenlauf -->"


def schreibe_bericht_md(plan, pfad=None, kandidaten=None, scharf=False):
    """Trefferliste als Markdown (Handle, alt, neu, EK je Variante) + Ausnahmen nach Grund. Keine Kundendaten, keine Secrets."""
    pfad = pfad or BERICHT_MD
    jetzt = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    senk = [(p, e) for p, ents in plan for e in ents if e["aktion"] in SCHREIBEN]
    aus = {}
    for p, ents in plan:
        for e in ents:
            if e["aktion"] == "ausgenommen":
                aus.setdefault(e["grund"].split(" — ")[0].split(":")[0], set()).add(p["handle"])
    z = [f"# Preisfehler-Varianten — Gesamtbestand ({jetzt})", "",
         f"Werkzeug `automation/preisfehler_varianten.py` (ALLE=1, {'SCHARF' if scharf else 'Trockenlauf'}). Regel: Preis > {SCHWELLE:g}× EK UND > "
         f"{KLAR_FAKTOR:g}× Sollpreis (Formel cj_preis.mjs, nie unter EK + {MIN_GEWINN:g}); nur senken. Kandidaten aus dem Bulk-Export, entschieden live.", "",
         f"**{len(kandidaten or [])} Kandidaten · {len(plan)} live gelesen · {len({p['handle'] for p, _ in senk})} Produkte / {len(senk)} Varianten zu senken"
         f" — davon ≥ 5× EK: {len({p['handle'] for p, e in senk if (e['verhaeltnis'] or 0) >= 5})} Produkte / {sum(1 for _, e in senk if (e['verhaeltnis'] or 0) >= 5)} Varianten"
         f" · heute schon gesenkt: {heute_geschrieben()} Produkte (Tagesdeckel {TAGESDECKEL}).**", "",
         "## Fehlklassen aus der Sichtung (13.12.2026, im Code als Ausnahmen festgehalten)", "",
         "- **Sperrgut** (Hantel/Dumbbell/Kettlebell/Fotorahmen im Titel oder > 10 kg): Frachtformel nicht belastbar — unverändert seit 06.12.",
         "- **Teile/Zubehör nach Gewicht** (< 10 % Gewicht UND < 20 % EK der Hauptvariante): Kettensäge-Kette (seit 16.12. nicht mehr für Mengen-/Grössenwerte: Kühlschrank-Box 35–1000 ml wird gesenkt).",
         "- **Zubehör im Optionswert** (EK < 50 % der teuersten Variante UND Wort wie Ersatzfilter/Schlauch/Kabel/Uhrenarmband/Folie/Schwimmmatte): "
         "Chivo-Smartwatch (USB-Kabel, Armband), Reinigungsdusche (Filter, Schlauch), Babybadewanne (Schwimmmatte), Schuhüberzugsspender (Folie), Wasserautomat/Trinkwasserfilter (Ersatzfilter).",
         "- **Einzelteile unter Set-/System-Titel** («3-teiliger Set», «Call-System»): Auto-Kissenbezug (Schaltknaufabdeckung als «Set ab 19.90»), Call-System-Lampe (Anruftaste).",
         "- **Editor/POD** (Tag printful…/sg-…/wunschdesign oder Titel «Selbst gestalten»): T-Shirt und Hoodie standen OHNE die alten POD-Tags in der Liste.",
         "- **Grauzone** (über 3× EK, aber ≤ 2× Sollpreis): Preisleitern/Mengen — nicht automatisch.",
         "- **16.12.: Mengen-/Grössenvarianten** (ml/g/cm/Stück/Pack/Grösse im Optionswert) sind keine Teile mehr; dafür **Mengenleiter je Einheit** "
         "(grössere Menge mit EK < 80 % der kleineren oder neuer Preis unter einer kleineren fairen Variante → melden). **EK unplausibel** (CJ < 5.00, sonst < 3.00) → melden. "
         "**Preisleitern der 6 Produkte vom 06.12.** gesperrt. **Handsichtung**: Etikettenrollen, Kissenbezug unter Sofa-Bezug, Trinkflaschen unter Rucksack, 1 Blatt Transferpapier, Kraftgerät 36–90 kg.",
         "- Bewusst NICHT ausgenommen: Grössenleitern (Kissenbezüge, Sofadecken, Wandbilder) und Mengenstufen (Abstandsklebeband 5–20 Stück) — jede Variante trägt ihren eigenen EK, der Sollpreis folgt ihm.", "",
         "## Ausgenommen (nach Grund, Anzahl Produkte)", ""]
    for g, hs in sorted(aus.items(), key=lambda x: -len(x[1])):
        z.append(f"- {g}: {len(hs)} — " + ", ".join(sorted(hs)[:12]) + (" …" if len(hs) > 12 else ""))
    z += ["", "## Zu senken", "", "| Handle | Titel | Variante | alt | neu | EK | × EK |", "|---|---|---|---|---|---|---|"]
    for p, e in sorted(senk, key=lambda x: -(x[1]["verhaeltnis"] or 0)):
        z.append(f"| {p['handle']} | {p['titel'][:50].replace('|', '/')} | {str(e['sku'])[-24:]} | {e['alt']:.2f} | {e['neu']:.2f} | {e['ek']:.2f} | {e['verhaeltnis']} |")
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    # Handabschnitte (Vorher/Nachher, Reparaturen) ab der Marke überleben jeden Trockenlauf (16.12.: die Tageskette überschrieb sonst den Bericht)
    rest = ""
    if os.path.exists(pfad):
        alt = open(pfad, encoding="utf-8").read()
        if HAND_MARKE in alt:
            rest = alt[alt.index(HAND_MARKE):]
    with open(pfad, "w", encoding="utf-8") as f:
        f.write("\n".join(z) + "\n" + ("\n" + rest if rest else ""))
    return len(senk)


def lauf(handles, klar=0.0, cap=None, kandidaten=None):
    gql = _gql()
    from eimer_etikette import bilanz
    produkte, plan = [], []
    for h in handles:
        p = lies(h, gql)
        if not p:
            print(f"  ✗ {h}: nicht gefunden", flush=True)
            continue
        produkte.append(p)
        plan.append((p, bewerte(p, **regel_fuer(p, klar))))
    summe = {"senken": 0, "anheben": 0, "ausgenommen": 0, "ok": 0}
    for p, ents in plan:
        z = {"senken": 0, "anheben": 0, "ausgenommen": 0, "ok": 0}
        for e in ents:
            z[e["aktion"]] += 1
            summe[e["aktion"]] += 1
        print(f"== {p['titel'][:58]} | {p['status']} | {len(ents)} Varianten: senken {z['senken']} · ausgenommen {z['ausgenommen']} · ok {z['ok']}", flush=True)
        for e in ents:
            if e["aktion"] in SCHREIBEN:
                print(f"     {'↓' if e['aktion'] == 'senken' else '↑'} {str(e['sku'])[-22:]:>22}  {e['alt']:8.2f} → {e['neu']:8.2f}  (EK {e['ek']:.2f}, {e['verhaeltnis']}×)"
                      + ("  [Wertleiter]" if e.get("wl") else "") + ("  [HAND]" if e.get("hand") else ""), flush=True)
        gruende = {}
        for e in ents:
            if e["aktion"] == "ausgenommen":
                gruende[e["grund"]] = gruende.get(e["grund"], 0) + 1
        for g, n in gruende.items():
            print(f"     · {n}× ausgenommen: {g}", flush=True)
    bericht = BERICHT if kandidaten is None else os.environ.get("BERICHT_ALLE", "/tmp/preisfehler_plan.json")   # ALLE: 06.12.-Plan nicht überschreiben
    os.makedirs(os.path.dirname(bericht), exist_ok=True)
    with open(bericht, "w", encoding="utf-8") as f:
        json.dump({"stand": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "scharf": SCHARF, "schwelle": SCHWELLE,
                   "produkte": [{"handle": p["handle"], "titel": p["titel"], "entscheidungen": ents} for p, ents in plan]},
                  f, ensure_ascii=False, indent=1)
    if kandidaten is not None:
        schreibe_bericht_md(plan, kandidaten=kandidaten, scharf=SCHARF)
        print(f"  Bericht: {os.path.relpath(BERICHT_MD, REPO)}", flush=True)
    if not SCHARF:
        n_prod = sum(1 for _, ents in plan if any(e["aktion"] in SCHREIBEN for e in ents))
        print(f"PREISFEHLER (TROCKEN): {len(plan)} Produkte · {n_prod} Produkte / {summe['senken']} Varianten zu senken · {summe['ausgenommen']} ausgenommen · {summe['ok']} in Ordnung", flush=True)
        return 0
    if cap is not None:   # ALLE-Modus: höchstens CAP Produkte je Lauf, eigene Sicherung je Lauf (nie überschrieben)
        # 16.12.2026: TAGESDECKEL über ALLE Läufe des UTC-Tages (Ledger gezählt) — die Tageskette und ein Handlauf teilen sich die 40;
        # schwerste Fälle zuerst (höchstes × EK), nicht alphabetisch («zuerst die klaren Fälle ≥ 5×»).
        heute = heute_geschrieben()
        cap = min(cap, max(0, TAGESDECKEL - heute))
        if cap <= 0:
            print(f"PREISFEHLER (SCHARF): TAGESDECKEL erreicht ({heute} Produkte heute, Deckel {TAGESDECKEL}) — nichts geschrieben", flush=True)
            return 0
        mit = [(p, ents) for p, ents in plan if any(e["aktion"] in SCHREIBEN for e in ents)]
        mit.sort(key=lambda x: -max(e["verhaeltnis"] or 0 for e in x[1] if e["aktion"] in SCHREIBEN))
        mit = mit[:cap]
        plan = mit
        pfad = os.path.join(SICHERUNG_DIR, "vorher-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ".json")
        if not sichere([p for p, _ in plan], pfad):
            print(f"PREISFEHLER: ABBRUCH — Sicherung {pfad} existiert schon (nie überschreiben)", flush=True)
            return 2
        print(f"  Sicherung geschrieben: {os.path.relpath(pfad, REPO)} ({len(plan)} Produkte, CAP {cap})", flush=True)
    elif sichere(produkte):
        print(f"  Sicherung geschrieben: {os.path.relpath(VORHER, REPO)}", flush=True)
    gesenkt = 0
    for p, ents in plan:
        todo = [e for e in ents if e["aktion"] in SCHREIBEN]
        if not todo:
            continue
        try:
            setze_preise(p["id"], [(e["id"], e["neu"]) for e in todo], gql)
            nach = lies(p["handle"], gql)
            fehler = pruefe_zurueckgelesen(p, nach, ents)
            if fehler:
                print(f"  ✗ {p['handle']}: Rücklesen weicht ab → Preise zurück: {fehler[:3]}", flush=True)
                setze_preise(p["id"], [(e["id"], e["alt"]) for e in todo], gql)
                print("PREISFEHLER: ABBRUCH nach erstem Fehler (Preise des Produkts zurückgesetzt)", flush=True)
                return 2
            zeit = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            for e in todo:
                ledger(zeit, p["id"], p["handle"], e["id"], e["sku"], f"{e['alt']:.2f}", f"{e['neu']:.2f}", f"{e['ek']:.2f}", e["grund"])
            gesenkt += len(todo)
            print(f"  ✓ {p['handle']}: {len(todo)} Preise gesenkt und zurückgelesen", flush=True)
        except Exception as ex:
            print(f"  ✗ {p['handle']}: {str(ex)[:200]} — Abbruch (nichts weiter geschrieben)", flush=True)
            return 2
    print(f"PREISFEHLER (SCHARF): {gesenkt} Varianten gesenkt, zurückgelesen · {summe['ausgenommen']} ausgenommen · {summe['ok']} in Ordnung · {bilanz()}", flush=True)
    return 0


def zurueck():
    """Preise laut Ledger zurück — nur Varianten, deren Preis noch genau dem geschriebenen entspricht (spätere Änderungen anderer Läufe bleiben)."""
    if not os.path.exists(LEDGER):
        print("ZURÜCK: kein Ledger — nichts zu tun")
        return 0
    gql = _gql()
    nur = {h.strip() for h in os.environ.get("NUR_HANDLE", "").split(",") if h.strip()}   # Rückweg auch für einzelne Produkte
    je_produkt = {}
    for z in open(LEDGER, encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) >= 8 and (not nur or t[2] in nur):
            je_produkt.setdefault((t[1], t[2]), []).append(t)
    n = 0
    for (pid, handle), zeilen in je_produkt.items():
        cur = lies(handle, gql)
        if not cur:
            print(f"  ✗ {handle}: nicht lesbar"); continue
        ist = {v["id"]: v["preis"] for v in cur["varianten"]}
        je_variante = {}   # eine Variante kann mehrfach im Ledger stehen (erneuter Lauf): der ÄLTESTE alte Preis gilt, die Variante nur einmal setzen
        for t in zeilen:
            if t[3] in ist and abs(ist[t[3]] - float(t[6])) < 0.005 and t[3] not in je_variante:
                je_variante[t[3]] = t[5]
        zu = list(je_variante.items())
        print(f"  {handle}: {len(zu)} Varianten von {len(zeilen)} Ledger-Zeilen noch auf dem geschriebenen Preis", flush=True)
        if zu and SCHARF:
            setze_preise(pid, zu, gql)
            nach = {v["id"]: v["preis"] for v in lies(handle, gql)["varianten"]}
            falsch = [vid for vid, alt in zu if abs(nach.get(vid, -1) - float(alt)) > 0.005]
            if falsch:
                print(f"  ✗ {handle}: Rücklesen weicht ab bei {falsch[:3]}"); return 2
            n += len(zu)
    print(f"ZURÜCK: {n} Preise zurückgesetzt ({'SCHARF' if SCHARF else 'TROCKEN — SCHARF=1 schreibt'})")
    return 0


REPARATUR_CAP = int(os.environ.get("REPARATUR_CAP", "15"))   # eigener Deckel der Leiter-Reparatur (zählt NICHT gegen TAGESDECKEL: dieselben Produkte)


def heute_gesenkt(tag=None, pfad=None):
    """{handle: {variant_id: (alt, neu)}} der Ledger-Zeilen des UTC-Tages (späteste Zeile je Variante gilt)."""
    pfad = pfad or LEDGER
    tag = tag or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = {}
    if not os.path.exists(pfad):
        return out
    for z in open(pfad, encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) >= 8 and t[0].startswith(tag):
            out.setdefault(t[2], {})[t[3]] = (float(t[5]), float(t[6]))
    return out


def plan_reparatur(p, gesenkt):
    """Reine Funktion: Live-Produkt + heute gesenkte Varianten → Entscheidungen. Anker = Varianten, deren Live-Preis noch dem Ledger-Neupreis
    entspricht; geschrieben werden NUR Wertleiter-Mitsenkungen, die Etiketten-Hand-Regel und die gezielte Teile-Ausnahme (TEILE_IST_WARE)."""
    preis = {v["id"]: v["preis"] for v in p["varianten"]}
    refs = {vid for vid, (_, neu) in gesenkt.items() if vid in preis and abs(preis[vid] - neu) < 0.005}
    melden = []
    ents = bewerte(p, klar=KLAR_FAKTOR, referenzen=refs, nur_leiter=True, melden=melden)
    return ents, melden


def reparatur():
    """LEITER_REPARATUR=1: findet unter den heute (REPARATUR_TAG) gesenkten Produkten die umgekehrten Leitern und schreibt die Mitsenkungen
    (höchstens REPARATUR_CAP Produkte, schwerste zuerst). Trocken ohne SCHARF=1. Sicherung je Lauf, Rücklesen, Ledger (Grund «Wertleiter»/«HAND»)."""
    tag = os.environ.get("REPARATUR_TAG") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    je = heute_gesenkt(tag)
    gql = _gql()
    plan = []
    for h in sorted(je):
        if h in PREISLEITER_GESPERRT:
            print(f"  · {h}: gesperrt (06.12.) — übersprungen", flush=True)
            continue
        p = lies(h, gql)
        if not p:
            print(f"  ✗ {h}: nicht lesbar", flush=True)
            continue
        ents, melden = plan_reparatur(p, je[h])
        todo = [e for e in ents if e["aktion"] in SCHREIBEN]
        for m in melden:
            print(f"  ⚠ {h}: {m}", flush=True)
        if todo:
            plan.append((p, ents, todo))
    plan.sort(key=lambda x: -max(abs(e["alt"] - e["neu"]) for e in x[2]))   # schwerste zuerst: grösster Fehlbetrag in CHF je Variante
    print(f"LEITER-REPARATUR {tag}: {len(je)} Produkte im Ledger · {len(plan)} mit Mitsenkungen ({sum(len(t) for _, _, t in plan)} Varianten) · Deckel {REPARATUR_CAP}", flush=True)
    werte = {}
    for p, ents, todo in plan:
        werte.update({v["id"]: v.get("werte") for v in p["varianten"]})
        print(f"== {p['handle']} | {p['titel'][:50]}", flush=True)
        for e in todo:
            print(f"     {'↓' if e['aktion'] == 'senken' else '↑'} {str(werte.get(e['id']))[:38]:38} {e['alt']:8.2f} → {e['neu']:8.2f}  EK {e['ek']:.2f} · {e['grund'][:110]}", flush=True)
    plan = plan[:REPARATUR_CAP]
    if not SCHARF:
        print(f"LEITER-REPARATUR (TROCKEN): {len(plan)} Produkte würden geschrieben — SCHARF=1 schreibt", flush=True)
        return 0
    if not plan:
        print("LEITER-REPARATUR (SCHARF): nichts zu tun", flush=True)
        return 0
    pfad = os.path.join(SICHERUNG_DIR, "vorher-leiter-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ".json")
    if not sichere([p for p, _, _ in plan], pfad):
        print(f"LEITER-REPARATUR: ABBRUCH — Sicherung {pfad} existiert schon", flush=True)
        return 2
    print(f"  Sicherung geschrieben: {os.path.relpath(pfad, REPO)} ({len(plan)} Produkte)", flush=True)
    n = 0
    for p, ents, todo in plan:
        try:
            setze_preise(p["id"], [(e["id"], e["neu"]) for e in todo], gql)
            nach = lies(p["handle"], gql)
            fehler = pruefe_zurueckgelesen(p, nach, ents)
            if fehler:
                print(f"  ✗ {p['handle']}: Rücklesen weicht ab → Preise zurück: {fehler[:3]}", flush=True)
                setze_preise(p["id"], [(e["id"], e["alt"]) for e in todo], gql)
                return 2
            zeit = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            for e in todo:
                ledger(zeit, p["id"], p["handle"], e["id"], e["sku"], f"{e['alt']:.2f}", f"{e['neu']:.2f}", f"{e['ek']:.2f}", "Reparatur · " + e["grund"])
            n += len(todo)
            print(f"  ✓ {p['handle']}: {len(todo)} Preise geschrieben und zurückgelesen", flush=True)
        except Exception as ex:
            print(f"  ✗ {p['handle']}: {str(ex)[:200]} — Abbruch", flush=True)
            return 2
    print(f"LEITER-REPARATUR (SCHARF): {n} Varianten in {len(plan)} Produkten geschrieben, zurückgelesen", flush=True)
    return 0


# ---------------------------------------------------------------- Selbsttest
def _node_gegenprobe(paare):
    """Ruft cj_preis.mjs selbst auf: {kosten, chf} je (usd, gramm). None, wenn Node fehlt."""
    node = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
    code = ("import {kosten,chf} from '%s/automation/cj_preis.mjs';"
            "const a=JSON.parse(process.argv[1]);console.log(JSON.stringify(a.map(([u,g])=>({k:kosten(u,g),c:chf(u,g)}))));" % REPO)
    try:
        r = subprocess.run([node, "--input-type=module", "-e", code, json.dumps(paare)], capture_output=True, text=True, timeout=60)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except Exception:
        return None


def selbsttest():
    fehler, n = [], [0]

    def pruefe(ok, text):
        n[0] += 1
        if not ok:
            fehler.append(text)

    # 1) Formel gegen cj_preis.mjs (Gegenprobe: derselbe Code, den die Importer benutzen)
    grid = [(u, g) for u in (0.5, 1.69, 5, 11.2, 27.2, 37.8, 59.4, 120, 390) for g in (15, 70, 250, 500, 950, 1495, 2040, 4170, 10020)]
    # dichtes Raster im Bereich, in dem der Verlustschutz-Boden den Preis bestimmt (EK ≈ 15–75): damit eine verstellte Konstante auch an einer
    # .90-Grenze kippt (Mutationsprobe 06.12.: GEB_F 0.30 → 0.31 blieb im groben Raster unentdeckt)
    grid += [(round(8 + 0.37 * i, 2), g) for i in range(140) for g in (120, 500, 1495)]
    node = _node_gegenprobe(grid)
    pruefe(node is not None and len(node) == len(grid), "Node-Gegenprobe gegen cj_preis.mjs lief nicht")
    if node:
        gleich = sum(1 for (u, g), r in zip(grid, node) if abs(kosten_cj(u, g) - float(r["k"])) < 1e-9 and abs(chf_cj(u, g) - float(r["c"])) < 1e-9)
        pruefe(gleich == len(grid), f"Port weicht von cj_preis.mjs ab: {gleich}/{len(grid)} gleich (kosten UND chf)")
        # Rückrechnung aus dem EK darf höchstens an einer .90-Grenze um CHF 1 abweichen und nie billiger sein als 1 unter dem Original
        exakt = 0
        for (u, g), r in zip(grid, node):
            f = formel_preis(float(r["k"]), g)
            exakt += abs(f - float(r["c"])) < 1e-9
            pruefe(abs(f - float(r["c"])) <= 1.0 + 1e-9, f"Rückrechnung aus EK weicht um mehr als 1.00 ab: u={u} g={g} {f} vs {r['c']}")
        pruefe(exakt >= 0.9 * len(grid), f"Rückrechnung aus EK nur {exakt}/{len(grid)} exakt")
    # 2) Köder-Produkt: jede Variante prüft GENAU eine Bedingung
    def prod(titel="Testlampe", status="ACTIVE", tags=(), varianten=()):
        return {"handle": "t", "titel": titel, "status": status, "tags": list(tags),
                "varianten": [{"id": f"v{i}", "sku": f"S{i}", "preis": pr, "streich": st, "ek": ek, "gramm": g}
                              for i, (pr, ek, g, st) in enumerate(varianten)]}
    ek = 30.0
    base = [(3.01 * ek, ek, 500, None),      # v0: knapp über 3× → MUSS gesenkt werden
            (2.99 * ek, ek, 500, None),      # v1: knapp unter 3× → bleibt
            (3.00 * ek, ek, 500, None),      # v2: genau 3× → bleibt (strikt grösser)
            (200.0, ek, 500, 250.0),         # v3: Streichpreis → ausgenommen
            (200.0, None, 500, None),        # v4: kein EK → ausgenommen
            (300.0, ek, 12000, None)]        # v5: 12 kg → Sperrgut
    r = {e["id"]: e for e in bewerte(prod(varianten=base), wert=False)}   # Schwellen-Köder isoliert (gleicher EK → die Wertleiter würde v1/v2 mitsenken)
    pruefe(r["v0"]["aktion"] == "senken", f"3.01× muss gesenkt werden, ist {r['v0']['aktion']}")
    pruefe(r["v1"]["aktion"] == "ok" and r["v2"]["aktion"] == "ok", "2.99× und genau 3.00× dürfen nicht angefasst werden")
    pruefe(r["v3"]["aktion"] == "ausgenommen" and "Streich" in r["v3"]["grund"], "Streichpreis-Variante muss ausgenommen sein")
    pruefe(r["v4"]["aktion"] == "ausgenommen" and "Einkaufspreis" in r["v4"]["grund"], "Variante ohne EK muss ausgenommen sein")
    pruefe(r["v5"]["aktion"] == "ausgenommen" and "Sperrgut" in r["v5"]["grund"], "12-kg-Variante muss als Sperrgut ausgenommen sein")
    pruefe(r["v0"]["neu"] is not None and r["v0"]["neu"] < r["v0"]["alt"], "gesenkter Preis muss unter dem alten liegen")
    for t in ("Gummierte Kurzhantel", "Hexagonaler Dumbbell 12,5 kg", "Gusseiserne Kettlebell", "Holz-Fotorahmen aus Walnuss"):
        e = bewerte(prod(titel=t, varianten=[(300.0, 30.0, 500, None)]))[0]
        pruefe(e["aktion"] == "ausgenommen", f"Sperrgut-Titel «{t}» muss ausgenommen sein, ist {e['aktion']}")
    # Teile-Verdacht (Kettensäge): Teil < 10 % Gewicht UND < 20 % EK der Hauptvariante; ein Ring (15 g neben 30 g) ist keins
    ks = [(208.9, 6.52, 70, None), (237.9, 52.22, 1495, None)]
    e = bewerte(prod(titel="Kettensäge", varianten=ks))
    pruefe(e[0]["aktion"] == "ausgenommen" and "Teile" in e[0]["grund"], f"Säge-Zubehör muss als Teil ausgenommen sein: {e[0]}")
    pruefe(e[1]["aktion"] == "senken", f"die Säge selbst (4.56×) muss gesenkt werden: {e[1]}")
    ring = [(150.9, 39.03, 15, None), (217.9, 112.13, 30, None)]
    pruefe(bewerte(prod(titel="Ring", varianten=ring))[0]["aktion"] == "senken", "Ring-Variante (15 g neben 30 g, EK 35 %) ist kein Teil")
    # nie anheben: Preis über 3× EK, aber Sollpreis höher → ok
    pruefe(bewerte(prod(titel="Teuer", varianten=[(1000.0, 30.0, 500, None)]))[0]["aktion"] == "senken", "1000 bei EK 30 muss gesenkt werden")
    pruefe(bewerte(prod(titel="Billig", varianten=[(16.90, 5.0, 100, None)]))[0]["aktion"] == "ok", "16.90 bei EK 5 (3.4×, Sollpreis 16.90) darf nicht angehoben/gesenkt werden")
    pruefe(bewerte(prod(status="DRAFT", varianten=[(1000.0, 30.0, 500, None)]))[0]["aktion"] == "ausgenommen", "DRAFT-Produkt darf nicht angefasst werden")
    pruefe(bewerte(prod(tags=["printful"], varianten=[(1000.0, 30.0, 500, None)]))[0]["aktion"] == "ausgenommen", "POD-Produkt darf nicht angefasst werden")
    # Eigenschaft: JEDER Sollpreis liegt über Verlustschutz-Boden UND EK + 8, endet auf .90
    for ekk in (5.52, 13.17, 41.66, 52.22, 72.51, 81.52, 198.16, 521.76):
        for g in (None, 70, 250, 1495, 4170):
            s = sollpreis_aus_ek(ekk, g)
            pruefe(s >= ekk + MIN_GEWINN - 1e-9 and s >= boden_verlustschutz(ekk) - 1e-9 and round(s * 100) % 100 == 90,
                   f"Sollpreis {s} bei EK {ekk}/{g} g unter Boden/EK+8 oder nicht .90")
    # 3) Mutationsprobe: jede ausgebaute Schutzbedingung MUSS einen Köder kippen
    p = prod(titel="Kettensäge", varianten=base + ks)
    ist = [(e["id"], e["aktion"]) for e in bewerte(p, wert=False)]
    for name, kw in [("schwelle=0", dict(schwelle=0.0)), ("schwelle=10", dict(schwelle=10.0)), ("sperrgut aus", dict(sperrgut_g=1e9, sperrgut_titel=re.compile("(?!)"))),
                     ("teile aus", dict(teile=False)), ("auch_ausgenommene", dict(auch_ausgenommene=True))]:
        pruefe([(e["id"], e["aktion"]) for e in bewerte(p, wert=False, **kw)] != ist, f"Mutation «{name}» ändert nichts — die Bedingung wird nicht geprüft")
    ug = bewerte(prod(titel="Billig", varianten=[(10.0, 5.0, 100, None)]), nur_senken=False, schwelle=1.0)[0]
    og = bewerte(prod(titel="Billig", varianten=[(10.0, 5.0, 100, None)]), nur_senken=True, schwelle=1.0)[0]
    pruefe(ug["aktion"] == "senken" and og["aktion"] == "ok", "nur_senken: ohne den Schutz würde ein Preis UNTER dem Sollpreis angehoben, mit ihm nicht")
    # 4) Rücklese-Prüfung schlägt bei jeder Abweichung an
    vor = {"status": "ACTIVE", "varianten": [{"id": "a", "sku": "A", "preis": 100.0, "ek": 20.0}, {"id": "b", "sku": "B", "preis": 100.0, "ek": 20.0}]}
    ents = [{"id": "a", "aktion": "senken", "neu": 30.9}]
    gut = {"status": "ACTIVE", "varianten": [{"id": "a", "sku": "A", "preis": 30.9, "ek": 20.0}, {"id": "b", "sku": "B", "preis": 100.0, "ek": 20.0}]}
    pruefe(pruefe_zurueckgelesen(vor, gut, ents) == [], "Rücklesen: Gutfall muss leer sein")
    for text, mut in [("falscher Preis", lambda g: g["varianten"][0].update(preis=31.9)),
                      ("Nachbar mitverändert", lambda g: g["varianten"][1].update(preis=90.0)),
                      ("EK verändert", lambda g: g["varianten"][1].update(ek=21.0)),
                      ("Variante fehlt", lambda g: g["varianten"].pop()),
                      ("Status geändert", lambda g: g.update(status="DRAFT"))]:
        import copy
        g2 = copy.deepcopy(gut)
        mut(g2)
        pruefe(pruefe_zurueckgelesen(vor, g2, ents) != [], f"Rücklesen erkennt «{text}» nicht")
    # 5) Gesamtbestand-Modus (13.12.2026): Köder aus der ECHTEN Trefferliste
    def pw(titel, varianten, tags=()):
        return {"handle": "t", "titel": titel, "status": "ACTIVE", "tags": list(tags),
                "varianten": [{"id": f"v{i}", "sku": f"S{i}", "preis": pr, "streich": None, "ek": ek, "gramm": g, "werte": w}
                              for i, (w, pr, ek, g) in enumerate(varianten)]}
    grill = pw("Bluetooth Grillthermometer-Fühler", [("TP300", 193.9, 6.8, 120), ("4 Stück", 330.9, 149.91, 480), ("TY520", 193.9, 33.94, 200)])
    r = {e["werte"]: e for e in bewerte(grill, klar=2.0)}
    pruefe(r["TP300"]["aktion"] == "senken" and r["TP300"]["neu"] == 16.90, f"Grillthermometer TP300 193.90/EK 6.80 → 16.90 erwartet: {r['TP300']}")
    pruefe(r["4 Stück"]["aktion"] == "ok", "4 Stück 330.90 bei EK 149.91 (2.2×) bleibt")
    grau = pw("Testlampe", [("A", 25.0, 6.0, 500)])          # 4.2× EK, aber Sollpreis 16.90 → 25 ≤ 2 × 16.90 (Grauzone gibt es nur, wo Böden den Preis tragen)
    pruefe(bewerte(grau, klar=2.0)[0]["aktion"] == "ausgenommen" and "Grauzone" in bewerte(grau, klar=2.0)[0]["grund"], "Grauzone (≤ 2× Sollpreis) darf im ALLE-Modus nicht gesenkt werden")
    pruefe(bewerte(grau)[0]["aktion"] == "senken", "ohne klar (Handle-Modus) bleibt das Verhalten vom 06.12. (3.5× → senken)")
    chivo = pw("Chivo kw10pro Smartwatch für Damen", [("Gold Set", 66.9, 36.69, 300), ("USB Kabel", 35.9, 6.55, 30), ("Silber Uhrenarmband", 35.9, 7.98, 40)])
    r = {e["werte"]: e for e in bewerte(chivo, klar=2.0)}
    pruefe(r["USB Kabel"]["aktion"] == "ausgenommen" and "Zubehör" in r["USB Kabel"]["grund"], f"USB-Kabel neben der Smartwatch muss Zubehör sein: {r['USB Kabel']}")
    pruefe(r["Silber Uhrenarmband"]["aktion"] == "ausgenommen", "Uhrenarmband neben der Smartwatch muss Zubehör sein")
    amore = pw("Edelstahl-Armband «Amore» · Herz & Geburtsstein, Gold", [("Stahl / Armband / 1 Herz", 79.9, 9.59, 30), ("Gold / Armband / 4 Herzen", 79.9, 17.3, 40)])
    pruefe(bewerte(amore, klar=2.0)[0]["aktion"] == "senken", "«Armband» als Hauptware (EK 9.59 neben 17.30, über 50 %) darf NICHT als Zubehör gelten")
    auto = pw("Kissenbezug aus Baumwolle für Auto – 3-teiliger Set", [("1 Schaltknaufabdeckung", 64.9, 10.98, 100), ("Paket A", 109.9, 73.56, 900)])
    pruefe(bewerte(auto, klar=2.0)[0]["aktion"] == "ausgenommen", "Einzelteil unter «3-teiliger Set»-Titel muss Klassen-Ausnahme sein")
    hoodie = pw("Unisex Sweatshirt & Bio-Hoodie – Selbst gestalten", [("S", 200.0, 20.0, 400)], tags=["wunschdesign", "sg-bekleidung"])
    pruefe(bewerte(hoodie, klar=2.0)[0]["aktion"] == "ausgenommen" and "POD" in bewerte(hoodie, klar=2.0)[0]["grund"], "Druck-Hoodie (Tag wunschdesign) ist Editor/POD")
    for tg in (["wunschdesign"], ["printful_personalized_product"], ["sg-bekleidung"]):   # Tag allein (ohne «Selbst gestalten» im Titel) reicht
        pruefe(bewerte(pw("Unisex Hoodie mit Wunschdruck", [("S", 200.0, 20.0, 400)], tags=tg), klar=2.0)[0]["aktion"] == "ausgenommen", f"POD-Tag {tg} muss ausnehmen")
    shirt = pw("Klassisches Unisex-T-Shirt – Selbst gestalten", [("S", 200.0, 20.0, 400)], tags=["koll-shirts"])
    pruefe(bewerte(shirt, klar=2.0)[0]["aktion"] == "ausgenommen", "Titel «Selbst gestalten» ohne POD-Tag ist trotzdem Editor/POD")
    # Kandidaten aus dem Export: 3× EK UND klar × Sollpreis, sonst nicht
    ex = {"a": {"handle": "grill", "paare": [(193.9, 6.8), (330.9, 149.91)]}, "b": {"handle": "grau", "paare": [(25.0, 6.0)]},
          "c": {"handle": "ohne-ek", "paare": [(999.0, None)]}, "d": {"handle": "billig", "paare": [(16.9, 5.0)]}}
    pruefe(kandidaten_aus_export(ex, schwelle=3.0, klar=2.0) == ["grill"], f"Kandidaten: nur «grill» erwartet, ist {kandidaten_aus_export(ex, schwelle=3.0, klar=2.0)}")
    pruefe(set(kandidaten_aus_export(ex, schwelle=3.0, klar=0.0)) == {"grill", "grau", "billig"}, "ohne klar müssen Grauzone und Preisboden Kandidaten sein (Gegenprobe)")
    # Mutationsprobe der neuen Bedingungen: jede ausgebaute Ausnahme MUSS einen Köder kippen
    for name, prod_m, kw in [("klar aus", grau, dict(klar=0.0)), ("zubehör aus", chivo, dict(klar=2.0, zubehoer_werte=re.compile("(?!)"))),
                             ("titel-ausnahme aus", auto, dict(klar=2.0, ausnahme_titel=re.compile("(?!)"))),
                             ("pod-titel aus", shirt, dict(klar=2.0, pod_titel=re.compile("(?!)")))]:
        basis = [e["aktion"] for e in bewerte(prod_m, klar=2.0)]
        pruefe([e["aktion"] for e in bewerte(prod_m, **kw)] != basis, f"Mutation «{name}» ändert nichts — die Bedingung wird nicht geprüft")
    # 6) Folgeaufgabe 20 (16.12.2026): Mengen-/Grössenvarianten, Leiter je Einheit, unplausibler EK, gesperrte Preisleitern, MIN_FAKTOR, Tagesdeckel
    kbox = pw("Kühlschrank-Box", [("24 Stk. A", 48.9, 39.08, 1850), ("1000 ml", 47.9, 6.29, 144), ("350 ml", 47.9, 5.44, 82), ("35 ml", 47.9, 5.11, 28),
                                  ("8 Stk.", 47.9, 16.9, 644)])
    r = {e["werte"]: e for e in bewerte(kbox, klar=2.0)}
    for w in ("1000 ml", "350 ml", "35 ml"):
        pruefe(r[w]["aktion"] == "senken", f"Kühlschrank-Box «{w}» ist Grössenvariante, kein Teil → senken: {r[w]}")
    pruefe(r["8 Stk."]["aktion"] == "ok" and r["24 Stk. A"]["aktion"] == "ok", "Kühlschrank-Box 8/24 Stk. (≤ 3× EK) bleiben")
    pruefe([e["aktion"] for e in bewerte(kbox, klar=2.0, mengen_regel=False)][1] == "ausgenommen", "Mutation «mengen_regel aus» muss 1000 ml wieder als Teil ausnehmen")
    e = bewerte(prod(titel="Kettensäge", varianten=ks))       # «Kette»/«Zubehör» ohne Mengenwert bleibt Teil (Werte fehlen = None)
    pruefe(e[0]["aktion"] == "ausgenommen", "Kettensäge-Kette bleibt Teil, auch mit Mengen-Regel")
    sk = pw("Kettensäge", [("Kette 2 Stück", 208.9, 6.52, 70), ("Säge", 237.9, 52.22, 1495)])
    pruefe(bewerte(sk, klar=0.0)[0]["aktion"] == "senken", "«Kette 2 Stück» ohne Zubehörwort ist Mengenwert (Wortliste entscheidet, Gegenprobe)")
    ers = pw("Dusche", [("Ersatzfilter 3 Stück", 40.9, 5.5, 60), ("Dusche", 89.9, 30.0, 900)])
    pruefe(bewerte(ers, klar=2.0)[0]["aktion"] == "ausgenommen", "«Ersatzfilter 3 Stück»: Zubehörwort gewinnt über die Menge")
    for w, soll in (("35 ml", ("vol", 35.0)), ("1,5 L", ("vol", 1500.0)), ("6 Stück · Blau", ("stueck", 6.0)), ("Q10pcs", ("stueck", 10.0)), ("30×40 cm", None),
                    ("Rot / 10 Stück", ("stueck", 10.0)), ("Modell 1", None), ("125 mm", ("laenge", 125.0))):
        pruefe(menge(w) == soll, f"menge({w!r}) = {menge(w)} statt {soll}")
    for w, soll in (("XL", True), ("Weiss / XXS", True), ("200 ml", True), ("Set A", True), ("Huhn", False), ("Modell 1", False), ("USB Kabel 2 Stück", False)):
        pruefe(ist_mengenvariante(w) == soll, f"ist_mengenvariante({w!r}) = {ist_mengenvariante(w)} statt {soll}")
    # Leiter je Einheit: «4 Stück» darf nicht unter «2 Stück» fallen (EK der grösseren Packung verdächtig) → Senkung zurück, melden
    lei = pw("Testlampe", [("2 Stück", 39.9, 14.0, 200), ("4 Stück", 99.9, 6.0, 400)])
    r = {e["werte"]: e for e in bewerte(lei, klar=2.0)}
    pruefe(r["4 Stück"]["aktion"] == "ausgenommen" and "Mengenleiter" in r["4 Stück"]["grund"], f"Leiter kippt: 4 Stück → 16.90 unter 2 Stück 39.90 muss ausgenommen sein: {r['4 Stück']}")
    pruefe([e["aktion"] for e in bewerte(lei, klar=2.0, leiter=False)][1] == "senken", "Mutation «leiter aus» muss 4 Stück wieder senken")
    lb = pw("Testlampe", [("2 Stück", 29.9, 10.0, 200), ("4 Stück", 99.9, 9.0, 400)])          # (b): kleinere Variante fair (ok) → Leiter kippt
    r = [e for e in bewerte(lb, klar=2.0)]
    pruefe(r[1]["aktion"] == "ausgenommen" and "kippen" in r[1]["grund"], f"Leiter (b) gegen faire 2 Stück 29.90 muss greifen: {r[1]}")
    lg = pw("Testlampe", [("2 Stück", 39.9, 12.0, 200), ("4 Stück", 99.9, 14.0, 400)])         # kleinere Variante Grauzone → zählt nicht
    r = [e for e in bewerte(lg, klar=2.0)]
    pruefe(r[1]["aktion"] == "senken" and r[0]["aktion"] == "senken" and r[0].get("wl") and r[0]["neu"] < r[1]["neu"],
           f"Grauzone-Nachbar blockiert die Senkung nicht, wird aber per Wertleiter mitgesenkt (2 Stück < 4 Stück): {[(x['aktion'], x['neu']) for x in r]}")
    r = [e for e in bewerte(lg, klar=2.0, wert=False)]
    pruefe(r[0]["aktion"] == "ausgenommen" and r[1]["aktion"] == "senken", f"ohne Wertleiter: Grauzone bleibt, 4 Stück gesenkt: {[x['aktion'] for x in r]}")
    tp = pw("Transferpapier A4", [("Rot / Q1 Stück", 98.9, 5.52, 100), ("Rot / Q10 Stück", 102.9, 20.02, 820), ("Rot / Q40 Stück", 113.9, 68.77, 3220)])
    r = [e for e in bewerte(tp, klar=2.0)]
    pruefe(r[0]["aktion"] == "senken" and r[1]["aktion"] == "senken" and r[1]["neu"] >= r[0]["neu"], f"Transferpapier Q1/Q10 sind Mengen (kein Teil), Leiter hält: {[(x['aktion'], x['neu']) for x in r]}")
    ok_lei = pw("Testlampe", [("2 Stück", 99.9, 6.0, 200), ("4 Stück", 129.9, 11.0, 400)])
    pruefe(all(e["aktion"] == "senken" for e in bewerte(ok_lei, klar=2.0)), "gesunde Leiter (beide gesenkt, 4 Stück ≥ 2 Stück) wird gesenkt")
    # unplausibler EK: CJ unter 5.00, sonst unter 3.00 → melden, nicht senken
    pruefe(bewerte(pw("Testlampe", [("A", 49.9, 0.85, 100)]), klar=2.0)[0]["aktion"] == "ausgenommen", "EK 0.85 muss als unplausibel ausgenommen sein")
    cjv = {"handle": "t", "titel": "Testlampe", "status": "ACTIVE", "tags": [], "varianten": [{"id": "v0", "sku": "CJAB123", "preis": 49.9, "streich": None, "ek": 4.2, "gramm": 100, "werte": "A"}]}
    pruefe(bewerte(cjv, klar=2.0)[0]["aktion"] == "ausgenommen" and "unplausibel" in bewerte(cjv, klar=2.0)[0]["grund"], "CJ-EK 4.20 (< Fracht-Boden 5) unplausibel")
    cjv["varianten"][0]["ek"] = 6.2
    pruefe(bewerte(cjv, klar=2.0)[0]["aktion"] == "senken", "CJ-EK 6.20 ist plausibel → senken (Gegenprobe)")
    # gesperrte Preisleitern (06.12.) nur im ALLE-Modus
    ring6 = pw("3-Karat Moissanit-Ring", [("6", 400.0, 40.0, 20)]); ring6["handle"] = "3-karat-moissanit-ring-mit-diamantfassung-606500"
    pruefe(bewerte(ring6, klar=2.0)[0]["aktion"] == "ausgenommen", "Preisleiter 06.12. (Moissanit) im ALLE-Modus gesperrt")
    pruefe(bewerte(ring6)[0]["aktion"] == "senken", "Handle-Modus (06.12.) unverändert")
    eti = pw("Etikettendrucker Mini", [("1Rolle 50x30mm", 124.9, 7.72, 60)]); eti["handle"] = "etikettendrucker-mini-3c80f3"
    pruefe(bewerte(eti, klar=2.0)[0]["aktion"] == "ausgenommen" and "kein Drucker" in bewerte(eti, klar=2.0)[0]["grund"], "Etikettenrolle ohne Drucker im Produkt: von Hand")
    # MIN_FAKTOR: 4× EK unter min_faktor 5 → ausgenommen, 6× → senken
    mf = pw("Testlampe", [("A", 40.0, 10.0, 200), ("B", 60.0, 10.0, 200)])
    pruefe([e["aktion"] for e in bewerte(mf, klar=2.0, min_faktor=5.0, wert=False)] == ["ausgenommen", "senken"], "MIN_FAKTOR 5: 4× bleibt, 6× wird gesenkt")
    pruefe([e["aktion"] for e in bewerte(mf, klar=2.0, min_faktor=0.0, wert=False)] == ["senken", "senken"], "MIN_FAKTOR 0: beide senken (Gegenprobe)")
    r = bewerte(mf, klar=2.0, min_faktor=5.0)
    pruefe(r[0]["aktion"] == "senken" and r[0].get("wl") and abs(r[0]["neu"] - r[1]["neu"]) < 0.005, f"MIN_FAKTOR-Variante mit gleichem EK zieht die Wertleiter auf denselben Preis: {[(x['aktion'], x['neu']) for x in r]}")
    # 7) Wertleiter + Hand-Regeln (16.12.2026 abends, Prüfer-Befunde 1–3): Köder aus den ECHTEN Fällen des Laufs 14:01
    def preise(prod_x, ents):
        w = {v["id"]: v["werte"] for v in prod_x["varianten"]}
        return {w[e["id"]]: _preis_jetzt(e) for e in ents}
    sofa = pw("Cordyloy Sofa-Kissenbezug 70x70 cm", [("70×70 cm", 42.9, 13.34, 387), ("70×90 cm", 44.9, 15.24, 492), ("70×120 cm", 65.9, 19.57, 650), ("80×80 cm", 67.9, 17.30, 500)])
    r = preise(sofa, bewerte(sofa, klar=2.0))
    pruefe(r["70×70 cm"] < r["70×90 cm"] < r["80×80 cm"] < r["70×120 cm"] and r["70×120 cm"] == 27.90 and r["70×70 cm"] >= 21.90,
           f"Sofa-Bezug: Leiter nach EK monoton (70×70 < 70×90 < 80×80 < 70×120 = 27.90), Boden gehalten: {r}")
    pruefe(preise(sofa, bewerte(sofa, klar=2.0, wert=False))["70×70 cm"] == 42.9, "Mutation «Wertleiter aus»: Sofa 70×70 bleibt 42.90 über 70×120 27.90 (Kanarie)")
    usb = pw("Dreifach-USB-Adapter", [("Weiss / 16 g", 28.9, 10.61, 35), ("Weiss / 32 g", 31.9, 11.53, 48), ("Weiss / 64 g", 43.9, 14.13, 61), ("Weiss / 128 g", 73.9, 20.38, 74)])
    r = preise(usb, bewerte(usb, klar=2.0))
    pruefe([r[k] for k in ("Weiss / 16 g", "Weiss / 32 g", "Weiss / 64 g", "Weiss / 128 g")] == [25.90, 26.90, 27.90, 28.90], f"USB 16/32/64/128: 25.90/26.90/27.90/28.90 erwartet: {r}")
    lap = pw("Faltbarer Laptopständer", [("Schwarz / 1 Stück", 48.9, 16.5, 270), ("Schwarz / 2 Stück", 83.9, 26.94, 530)])
    r = preise(lap, bewerte(lap, klar=2.0))
    pruefe(r["Schwarz / 1 Stück"] < r["Schwarz / 2 Stück"] == 35.90, f"Laptopständer: 1 Stück unter 2 Stück (35.90): {r}")
    kis = pw("Gestreifter Flanell-Kissenbezug", [("45×45 cm Kissenbezug / 1 Stück", 29.9, 8.5, 170), ("50×50 cm Kissen / 1 Stück", 46.9, 14.28, 420)])
    r = preise(kis, bewerte(kis, klar=2.0))
    pruefe(r["45×45 cm Kissenbezug / 1 Stück"] == 21.90 and r["50×50 cm Kissen / 1 Stück"] == 22.90, f"Kissenbezug 45×45 unter Kissen 50×50: {r}")
    napf = pw("Edelstahl-Napf", [("Gelb / S", 34.9, 13.31, 422), ("Gelb / M", 48.9, 15.33, 472)])
    r = preise(napf, bewerte(napf, klar=2.0))
    pruefe(r["Gelb / S"] == 22.90 and r["Gelb / M"] == 23.90, f"Napf S unter M: {r}")
    helm = pw("Fahrradhelm für Herren", [("Schwarz", 29.9, 11.76, 290), ("Paket · Schwarz", 42.9, 14.38, 370), ("Blau-Gelb", 61.9, 15.32, 290)])
    r = preise(helm, bewerte(helm, klar=2.0))
    pruefe(r["Schwarz"] < r["Paket · Schwarz"] < r["Blau-Gelb"] == 23.90 and r["Schwarz"] >= 19.90, f"Fahrradhelm: Einzelhelm < Paket < Blau-Gelb (Kaskade nach EK): {r}")
    pul = pw("Herbst- und Winterpullover für Hunde", [("XXL", 30.9, 10.70, 230), ("Anpassbar", 61.9, 14.77, 240)])
    r = preise(pul, bewerte(pul, klar=2.0))
    pruefe(r["XXL"] == 21.90 and r["Anpassbar"] == 22.90, f"Hundepullover XXL unter «Anpassbar»: {r}")
    cb = pw("Crossbody-Tasche aus Vollschicht-Leder", [("9000 Schwarz", 63.9, 23.43, 450), ("7585 Schwarz", 92.9, 29.24, 450)])
    r = preise(cb, bewerte(cb, klar=2.0))
    pruefe(r["9000 Schwarz"] == 36.90 and r["7585 Schwarz"] == 37.90, f"Crossbody 9000 unter 7585: {r}")
    # Fiberkabel: 1 m (EK 6.44) darf nicht über 2 m/5 m stehen
    fib = pw("Einfaches Singlemode-Fiberoptik-Kabel", [("Schwarz / 1 m", 57.9, 6.44, 150), ("Schwarz / 2 m", 52.9, 8.02, 250), ("Schwarz / 5 m", 58.9, 12.98, 550), ("Schwarz / 20 m", 91.9, 38.58, 2100)])
    r = preise(fib, bewerte(fib, klar=2.0))
    pruefe(r["Schwarz / 1 m"] <= r["Schwarz / 2 m"] <= r["Schwarz / 5 m"] and r["Schwarz / 1 m"] == 16.90, f"Fiberkabel-Leiter 1 m ≤ 2 m ≤ 5 m: {r}")
    # Reparaturmodus: Anker = heute live gesenkte Varianten (Preis = Ledger-Neupreis), reguläre Senkungen werden NICHT geschrieben
    sofa_live = pw("Cordyloy Sofa-Kissenbezug 70x70 cm", [("70×70 cm", 42.9, 13.34, 387), ("70×120 cm", 27.9, 19.57, 650), ("80×80 cm", 25.9, 17.30, 500), ("90×90 cm", 99.9, 20.0, 600)])
    ents, mld = plan_reparatur(sofa_live, {"v1": (65.9, 27.9), "v2": (67.9, 25.9)})
    r = {e["werte"]: e for e in ents}
    pruefe(r["70×70 cm"]["aktion"] == "senken" and r["70×70 cm"]["neu"] == 24.90 and r["90×90 cm"]["aktion"] == "ok",
           f"Reparatur: 70×70 unter 80×80 (24.90), reguläre Senkung 90×90 nur im Tageslauf: {[(k, e['aktion'], e['neu']) for k, e in r.items()]}")
    ents, _ = plan_reparatur(sofa_live, {"v1": (65.9, 31.9), "v2": (67.9, 29.9)})   # Live-Preis ≠ Ledger → kein Anker → nichts schreiben
    pruefe(not any(e["aktion"] in SCHREIBEN for e in ents), "Reparatur: Variante, deren Live-Preis nicht dem Ledger entspricht, ist kein Anker")
    # D) Gewindebohrer: Einzelbohrer im Set-Produkt sind Ware (gezielte Ausnahme), Einzelbohrer < 6er-Set
    gew = pw("Gewindebohrersatz", [("M3", 60.9, 6.86, 70), ("M10", 60.9, 8.41, 120), ("6er Set", 60.9, 18.19, 470), ("Silber 6 Stk. 3 Sets", 71.9, 49.07, 1392)])
    gew["handle"] = "gewindebohrersatz-e9182d"
    r = preise(gew, bewerte(gew, klar=2.0))
    pruefe(r["M3"] == 16.90 and r["M10"] == 16.90 and r["6er Set"] == 26.90, f"Gewindebohrer: M3/M10 16.90 < 6er-Set 26.90: {r}")
    pruefe(bewerte(gew, klar=2.0, teile_ist_ware={})[0]["aktion"] == "ausgenommen", "Mutation «TEILE_IST_WARE leer»: M3 wieder Teil (Kanarie)")
    gew["handle"] = "anderes-set"
    pruefe(bewerte(gew, klar=2.0)[0]["aktion"] == "ausgenommen", "Teile-Ausnahme gilt NUR für den Gewindebohrersatz (kein Kollateral)")
    # C) Etikettendrucker: tiefster Preis ist ein Drucker; Etiketten einheitlich = tiefster Drucker + 1.00 (anheben nur hier)
    eti2 = pw("Etikettendrucker Mini", [("1Stil", 124.9, 30.73, 770), ("11Stil", 160.9, 65.24, 1056), ("1Rolle 50x30mm", 124.9, 7.72, 60),
                                         ("40x60mm 5Stück", 30.9, 22.54, 350), ("50x30 Meter Grün", 124.9, 8.32, 60), ("Weiss 3Rollen 50x30mm", 153.9, 54.39, 775)])
    eti2["handle"] = "etikettendrucker-mini-3c80f3"
    ents = bewerte(eti2, klar=2.0)
    r = preise(eti2, ents)
    pruefe(min(r.values()) == r["1Stil"] == 38.90 and r["1Rolle 50x30mm"] == r["40x60mm 5Stück"] == r["50x30 Meter Grün"] == 39.90,
           f"Etikettendrucker: Drucker 38.90 tiefster Preis, Etiketten einheitlich 39.90: {r}")
    pruefe(ents[3]["aktion"] == "anheben" and r["Weiss 3Rollen 50x30mm"] == 153.9, f"5Stück wird angehoben (Ausnahme), «Weiss 3Rollen» (775 g) ist Drucker+Rollen: {ents[3]['aktion']}")
    r = preise(eti2, bewerte(eti2, klar=2.0, etiketten=False))
    pruefe(min(r, key=r.get) != "1Stil", f"Mutation «Etiketten-Regel aus»: eine Etikette wird wieder der tiefste Preis (Kanarie): {r}")
    eti2["handle"] = "anderer-drucker"
    pruefe(not any(e["aktion"] == "anheben" for e in bewerte(eti2, klar=2.0)), "Anheben gibt es NUR im Etikettendrucker (ETIKETTEN_HAND)")
    # Eigenschaft (Zufallsprodukte, fester Seed): nach bewerte() hält die Wertleiter (EK_b ≥ 1.05·EK_a ⇒ Preis_b ≥ Preis_a) unter allen
    # nicht strukturell ausgenommenen Varianten, kein geschriebener Preis unter dem Boden, nie angehoben, nie höher als vorher
    import random
    rnd = random.Random(1612)
    verstoss = []
    for i in range(400):
        vs = []
        for j in range(rnd.randint(2, 7)):
            ekx = round(rnd.uniform(5.5, 80), 2)
            vs.append((f"V{j}", round(ekx * rnd.choice([1.3, 2.0, 2.9, 3.5, 5.0, 9.0]), 1) + 0.0, ekx, rnd.choice([None, 60, 250, 900, 2500])))
        px = pw("Zufallslampe", vs)
        ents = bewerte(px, klar=2.0)
        frei = [e for e in ents if e["aktion"] in ("senken", "ok") or str(e.get("grund") or "").startswith(("Grauzone", "unter "))]
        for e in ents:
            if e["aktion"] in SCHREIBEN and (e["aktion"] == "anheben" or e["neu"] < boden_variante(e) - 0.005 or e["neu"] > e["alt"] + 0.005):
                verstoss.append(f"#{i} {e['werte']}: {e['alt']}→{e['neu']} Boden {boden_variante(e)}")
        for a in frei:
            for b in frei:
                if (b["ek"] >= a["ek"] * (1 + WERT_MARGE) and _preis_jetzt(b) < _preis_jetzt(a) - 0.005 and (a["aktion"] == "senken" or b["aktion"] == "senken")
                        and abs(_preis_jetzt(a) - boden_variante(a)) > 0.005):   # a schon auf dem eigenen Boden: tiefer geht nicht (b war vorher zu billig)
                    verstoss.append(f"#{i} {a['werte']} {_preis_jetzt(a)} (EK {a['ek']}) über {b['werte']} {_preis_jetzt(b)} (EK {b['ek']})")
    pruefe(not verstoss, f"Eigenschaft Wertleiter/Boden verletzt ({len(verstoss)}): {verstoss[:3]}")
    # 28.12.2026: geerbter Höchstpreis — teuerste Ausführung auf der Formel, kleine tragen denselben Preis
    s30, s10, s18 = sollpreis_aus_ek(30, 500), sollpreis_aus_ek(10, 150), sollpreis_aus_ek(18, 300)
    pruefe(schief([(s30, 30, 500), (s30, 10, 150)]), "schief: 10er-EK zum Preis des 30er-EK muss auffallen")
    pruefe(not schief([(s30 * 1.4, 30, 500), (s30 * 1.4, 10, 150)]), "schief: teuerste Ausführung weit über der Formel → Formel gilt hier nicht")
    pruefe(schief([(s30 * 1.19, 30, 500), (s30, 10, 150)]) and not schief([(s30 * 1.25, 30, 500), (s30, 10, 150)]), "schief: Grenze 1.2 an der teuersten Ausführung")
    pruefe(not schief([(s30, 30, 500), (s10 * 1.3, 10, 150)]) and schief([(s30, 30, 500), (s10 * 1.4, 10, 150)]), "schief: Grenze 1.35 an der kleinen Ausführung")
    pruefe(not schief([(s30, 30, 500)]) and not schief([(s30, 30, 500), (s30, None, 150)]) and not schief([(s30, 30, 500), (s30, 0, 150)]), "schief: eine Ausführung oder fehlender EK zählt nicht")
    pruefe(not schief([(s30, 30, 500), (s30 * 2, 29.8, 500), (s30, 10, 150)]), "schief: fast gleich teure Ausführung weit über der Formel → Formel gilt hier nicht")
    ps = {"handle": "h", "titel": "Sofaauflage", "status": "ACTIVE", "tags": [], "varianten": [
        {"id": "a", "sku": "CJA", "preis": s30, "streich": None, "ek": 30.0, "gramm": 500, "werte": "110 × 240 cm"},
        {"id": "b", "sku": "CJB", "preis": s30, "streich": None, "ek": 18.0, "gramm": 300, "werte": "90 × 160 cm"},
        {"id": "c", "sku": "CJC", "preis": s30, "streich": None, "ek": 10.0, "gramm": 150, "werte": "70 × 70 cm"}]}
    pruefe(regel_fuer(ps, 2.0) == {"klar": 1.35, "schwelle": 1.0} and regel_fuer(ps, 0.0) == {"klar": 0.0}, "schief: Schwellen je Artikel, Handauswahl unberührt")
    r = {e["id"]: (e["aktion"], e["neu"]) for e in bewerte(ps, **regel_fuer(ps, 2.0))}
    pruefe(r["a"][1] is None and r["b"] == ("senken", s18) and r["c"] == ("senken", s10), f"schief: kleine Grössen auf ihren eigenen Sollpreis: {r}")
    gerade = {**ps, "varianten": [{**v, "preis": sollpreis_aus_ek(v["ek"], v["gramm"])} for v in ps["varianten"]]}
    pruefe(regel_fuer(gerade, 2.0) == {"klar": 2.0} and all(e["aktion"] == "ok" for e in bewerte(gerade, **regel_fuer(gerade, 2.0))), "schief: gerade Leiter bleibt")
    pruefe(schiefe_aus_export({"1": {"handle": "krumm", "paare": [(38.9, 30), (38.9, 10)]}, "2": {"handle": "gut", "paare": [(38.9, 30), (18.9, 10)]}, "3": {"handle": "leer"}}) == ["krumm"],
           "schief: Vorauswahl aus dem Export")
    # Tagesdeckel zählt Produkte je UTC-Tag aus dem Ledger
    import tempfile
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".tsv") as tf:
        tf.write("2026-12-16T14:01:55Z\tP1\th\tv1\n2026-12-16T14:01:56Z\tP1\th\tv2\n2026-12-16T15:00:00Z\tP2\th2\tv3\n2026-12-15T10:00:00Z\tP3\th3\tv4\n")
    pruefe(heute_geschrieben(tf.name, "2026-12-16") == 2 and heute_geschrieben(tf.name, "2026-12-15") == 1, "Tagesdeckel zählt Produkte je Tag falsch")
    os.unlink(tf.name)
    if fehler:
        print(f"SELBSTTEST FEHLER ({len(fehler)} von {n[0]}):")
        for x in fehler:
            print("  ✗", x)
        return False
    print(f"SELBSTTEST BESTANDEN ({n[0]}/{n[0]})")
    return True


def pruefe_geraet():
    """Selbsttest mit den Regelwerten (SCHWELLE 3, KLAR 2, MIN 0): Ein Lauf mit schärferer Schwelle (28.12.2026: SCHWELLE=1.8 KLAR_FAKTOR=1.35 für die Grauzone)
    prüft das Gerät, nicht seine Einstellung — sonst brach jeder solche Lauf mit «Selbsttest rot» ab."""
    global SCHWELLE, KLAR_FAKTOR, MIN_FAKTOR
    alt = SCHWELLE, KLAR_FAKTOR, MIN_FAKTOR
    SCHWELLE, KLAR_FAKTOR, MIN_FAKTOR = 3.0, 2.0, 0.0
    try:
        return selbsttest()
    finally:
        SCHWELLE, KLAR_FAKTOR, MIN_FAKTOR = alt


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(0 if pruefe_geraet() else 1)
    if "--zurueck" in sys.argv:
        sys.exit(zurueck())
    if os.environ.get("LEITER_REPARATUR") == "1":
        if not pruefe_geraet():
            print("ABBRUCH: Selbsttest rot")
            sys.exit(2)
        sys.exit(reparatur())
    if not pruefe_geraet():
        print("ABBRUCH: Selbsttest rot — kein Lauf mit totem Messgerät")
        sys.exit(2)
    nur = [h.strip() for h in os.environ.get("NUR_HANDLE", "").split(",") if h.strip()]
    if ALLE and not nur:
        from preis_ausreisser_wache import export, lies_export, CACHE
        if not export(neu="--neu" in sys.argv):
            print("PREISFEHLER: PAUSE — kein brauchbarer Export (nichts geschrieben)")
            sys.exit(3)
        prod = lies_export(CACHE)
        kand = [] if os.environ.get("NUR_SCHIEF") == "1" else kandidaten_aus_export(prod)
        krumm = schiefe_aus_export(prod)
        print(f"  davon geerbter Höchstpreis (teuerste Ausführung auf der Formel, kleinere ab {SCHIEF_KLAR:g}× Soll): {len(krumm)}", flush=True)
        kand = sorted(set(kand) | set(krumm))
        if os.environ.get("TEIL"):                       # mehrere Läufe nebeneinander: TEIL=0/3, 1/3, 2/3
            k, n = map(int, os.environ["TEIL"].split("/")); kand = kand[k::n]
        print(f"  Export: {len(prod)} aktive Produkte · {len(kand)} Kandidaten (> {SCHWELLE:g}× EK und > {KLAR_FAKTOR:g}× Sollpreis)", flush=True)
        if len(prod) < 1000 or len(kand) > MAX_KANDIDATEN:
            print(f"PREISFEHLER: PAUSE — Export verdächtig ({len(prod)} aktive, {len(kand)} Kandidaten > {MAX_KANDIDATEN}); nichts geschrieben")
            sys.exit(3)
        sys.exit(lauf(kand, klar=KLAR_FAKTOR, cap=CAP, kandidaten=kand))
    sys.exit(lauf(nur or HANDLES_0612))


if __name__ == "__main__":
    main()
