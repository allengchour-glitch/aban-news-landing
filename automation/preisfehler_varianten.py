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
            zubehoer_werte=None, pod_titel=None):
    """prod = {handle, titel, status, tags[], varianten[{id, sku, preis, streich, ek, gramm}]} → Liste je Variante
    {id, sku, aktion: senken|ok|ausgenommen, grund, alt, neu, ek, verhaeltnis}. Parameter sind nur für die Mutationsprobe offen."""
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
            if teile and max_g and v.get("gramm") and v["gramm"] < TEILE_GEWICHT * max_g and ek < TEILE_EK * max_ek:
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
        e.update(aktion="senken", neu=soll, grund=f"{e['verhaeltnis']}× EK → Sollpreis {soll:.2f}")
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
    soll = {e["id"]: e["neu"] for e in entsch if e["aktion"] == "senken"}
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


def schreibe_bericht_md(plan, pfad=None, kandidaten=None, scharf=False):
    """Trefferliste als Markdown (Handle, alt, neu, EK je Variante) + Ausnahmen nach Grund. Keine Kundendaten, keine Secrets."""
    pfad = pfad or BERICHT_MD
    jetzt = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    senk = [(p, e) for p, ents in plan for e in ents if e["aktion"] == "senken"]
    aus = {}
    for p, ents in plan:
        for e in ents:
            if e["aktion"] == "ausgenommen":
                aus.setdefault(e["grund"].split(" — ")[0].split(":")[0], set()).add(p["handle"])
    z = [f"# Preisfehler-Varianten — Gesamtbestand ({jetzt})", "",
         f"Werkzeug `automation/preisfehler_varianten.py` (ALLE=1, {'SCHARF' if scharf else 'Trockenlauf'}). Regel: Preis > {SCHWELLE:g}× EK UND > "
         f"{KLAR_FAKTOR:g}× Sollpreis (Formel cj_preis.mjs, nie unter EK + {MIN_GEWINN:g}); nur senken. Kandidaten aus dem Bulk-Export, entschieden live.", "",
         f"**{len(kandidaten or [])} Kandidaten · {len(plan)} live gelesen · {len({p['handle'] for p, _ in senk})} Produkte / {len(senk)} Varianten zu senken.**", "",
         "## Fehlklassen aus der Sichtung (13.12.2026, im Code als Ausnahmen festgehalten)", "",
         "- **Sperrgut** (Hantel/Dumbbell/Kettlebell/Fotorahmen im Titel oder > 10 kg): Frachtformel nicht belastbar — unverändert seit 06.12.",
         "- **Teile/Zubehör nach Gewicht** (< 10 % Gewicht UND < 20 % EK der Hauptvariante): Kettensäge-Kette, Kühlschrank-Box-Einsätze.",
         "- **Zubehör im Optionswert** (EK < 50 % der teuersten Variante UND Wort wie Ersatzfilter/Schlauch/Kabel/Uhrenarmband/Folie/Schwimmmatte): "
         "Chivo-Smartwatch (USB-Kabel, Armband), Reinigungsdusche (Filter, Schlauch), Babybadewanne (Schwimmmatte), Schuhüberzugsspender (Folie), Wasserautomat/Trinkwasserfilter (Ersatzfilter).",
         "- **Einzelteile unter Set-/System-Titel** («3-teiliger Set», «Call-System»): Auto-Kissenbezug (Schaltknaufabdeckung als «Set ab 19.90»), Call-System-Lampe (Anruftaste).",
         "- **Editor/POD** (Tag printful…/sg-…/wunschdesign oder Titel «Selbst gestalten»): T-Shirt und Hoodie standen OHNE die alten POD-Tags in der Liste.",
         "- **Grauzone** (über 3× EK, aber ≤ 2× Sollpreis): Preisleitern/Mengen — nicht automatisch.",
         "- Bewusst NICHT ausgenommen: Grössenleitern (Kissenbezüge, Sofadecken, Wandbilder) und Mengenstufen (Abstandsklebeband 5–20 Stück) — jede Variante trägt ihren eigenen EK, der Sollpreis folgt ihm.", "",
         "## Ausgenommen (nach Grund, Anzahl Produkte)", ""]
    for g, hs in sorted(aus.items(), key=lambda x: -len(x[1])):
        z.append(f"- {g}: {len(hs)} — " + ", ".join(sorted(hs)[:12]) + (" …" if len(hs) > 12 else ""))
    z += ["", "## Zu senken", "", "| Handle | Titel | Variante | alt | neu | EK | × EK |", "|---|---|---|---|---|---|---|"]
    for p, e in sorted(senk, key=lambda x: -(x[1]["verhaeltnis"] or 0)):
        z.append(f"| {p['handle']} | {p['titel'][:50].replace('|', '/')} | {str(e['sku'])[-24:]} | {e['alt']:.2f} | {e['neu']:.2f} | {e['ek']:.2f} | {e['verhaeltnis']} |")
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write("\n".join(z) + "\n")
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
        plan.append((p, bewerte(p, klar=klar)))
    summe = {"senken": 0, "ausgenommen": 0, "ok": 0}
    for p, ents in plan:
        z = {"senken": 0, "ausgenommen": 0, "ok": 0}
        for e in ents:
            z[e["aktion"]] += 1
            summe[e["aktion"]] += 1
        print(f"== {p['titel'][:58]} | {p['status']} | {len(ents)} Varianten: senken {z['senken']} · ausgenommen {z['ausgenommen']} · ok {z['ok']}", flush=True)
        for e in ents:
            if e["aktion"] == "senken":
                print(f"     ↓ {str(e['sku'])[-22:]:>22}  {e['alt']:8.2f} → {e['neu']:8.2f}  (EK {e['ek']:.2f}, {e['verhaeltnis']}×)", flush=True)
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
        n_prod = sum(1 for _, ents in plan if any(e["aktion"] == "senken" for e in ents))
        print(f"PREISFEHLER (TROCKEN): {len(plan)} Produkte · {n_prod} Produkte / {summe['senken']} Varianten zu senken · {summe['ausgenommen']} ausgenommen · {summe['ok']} in Ordnung", flush=True)
        return 0
    if cap is not None:   # ALLE-Modus: höchstens CAP Produkte je Lauf, eigene Sicherung je Lauf (nie überschrieben)
        mit = [(p, ents) for p, ents in plan if any(e["aktion"] == "senken" for e in ents)][:cap]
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
        todo = [e for e in ents if e["aktion"] == "senken"]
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
    r = {e["id"]: e for e in bewerte(prod(varianten=base))}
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
    ist = [(e["id"], e["aktion"]) for e in bewerte(p)]
    for name, kw in [("schwelle=0", dict(schwelle=0.0)), ("schwelle=10", dict(schwelle=10.0)), ("sperrgut aus", dict(sperrgut_g=1e9, sperrgut_titel=re.compile("(?!)"))),
                     ("teile aus", dict(teile=False)), ("auch_ausgenommene", dict(auch_ausgenommene=True))]:
        pruefe([(e["id"], e["aktion"]) for e in bewerte(p, **kw)] != ist, f"Mutation «{name}» ändert nichts — die Bedingung wird nicht geprüft")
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
    if fehler:
        print(f"SELBSTTEST FEHLER ({len(fehler)} von {n[0]}):")
        for x in fehler:
            print("  ✗", x)
        return False
    print(f"SELBSTTEST BESTANDEN ({n[0]}/{n[0]})")
    return True


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    if "--zurueck" in sys.argv:
        sys.exit(zurueck())
    if not selbsttest():
        print("ABBRUCH: Selbsttest rot — kein Lauf mit totem Messgerät")
        sys.exit(2)
    nur = [h.strip() for h in os.environ.get("NUR_HANDLE", "").split(",") if h.strip()]
    if ALLE and not nur:
        from preis_ausreisser_wache import export, lies_export, CACHE
        if not export(neu="--neu" in sys.argv):
            print("PREISFEHLER: PAUSE — kein brauchbarer Export (nichts geschrieben)")
            sys.exit(3)
        prod = lies_export(CACHE)
        kand = kandidaten_aus_export(prod)
        print(f"  Export: {len(prod)} aktive Produkte · {len(kand)} Kandidaten (> {SCHWELLE:g}× EK und > {KLAR_FAKTOR:g}× Sollpreis)", flush=True)
        if len(prod) < 1000 or len(kand) > MAX_KANDIDATEN:
            print(f"PREISFEHLER: PAUSE — Export verdächtig ({len(prod)} aktive, {len(kand)} Kandidaten > {MAX_KANDIDATEN}); nichts geschrieben")
            sys.exit(3)
        sys.exit(lauf(kand, klar=KLAR_FAKTOR, cap=CAP, kandidaten=kand))
    sys.exit(lauf(nur or HANDLES_0612))


if __name__ == "__main__":
    main()
