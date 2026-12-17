#!/usr/bin/env python3
"""markt_de_sortiment.py — Regel «darf in den Deutschland-Test» je Produkt (17.12.2026, Betreiber «test de»).

GRUNDLAGE: dropship/AUSLAND-DE-AT-1712.md §6 (Empfehlung) + dropship/de-test-1712/erkundung_cj.md und erkundung_recht.md.
Der DE-Markt ist ein ENTWURF. Dieses Modul schreibt nichts in Shopify, ausser mit --tags-setzen UND SCHARF=1.

REGEL (alle Bedingungen müssen gelten; jeder Ausschluss hat einen eigenen Grund-Schlüssel):
  nicht-cj          nur Ware mit CJ-SKU (andere Lieferanten liefern nicht nach DE oder sind ungeklärt)
  nicht-aktiv       nur Status ACTIVE (fehlt das Feld im Export, gilt der Export-Filter «status:active»)
  ch-lager          Profil CH-Lager (Tag profil-ch-lager/ch-lager): Versandprofil hat keine DE-Zone
  lieferant         Tag ausverkauft-lieferant / nicht-lieferbar-ch / keine-lieferanten-ref
  klinge            klingenregel.ist_klinge / ist_handklinge
  gefahrgut         gefahrgut_regel.gefahrgut() mit Klasse (Feuerzeug, Brennstoff, Verbrenner, Laser)
  drohne-akku       versand_risiko.ist_drohne_akku (Drohne, Powerbank, Akkupack)
  elektro           Strom/Batterie/Akku im Titel oder Elektro-Tags (ElektroG + BattDG: ohne Sitz in DE braucht es je einen
                    Bevollmächtigten bei der stiftung ear — nicht vorhanden; erkundung_recht.md). Bis das geklärt ist: NEIN.
  uhr-batterie      Uhren: NEIN, ausser mechanisch belegt (Automatik/Handaufzug/mechanisch im Titel) und ohne Elektro-Wort.
                    ENTSCHEID 17.12.: Quarz- und Smartwatches enthalten eine Batterie → ElektroG/BattDG wie oben → vorerst NEIN.
                    Die Erkundung zeigt das NICHT als zulässig (im Gegenteil: Bussgeld bis EUR 100'000). Uhrenarmbänder ohne
                    Uhrwerk sind keine Uhr mit Batterie und dürfen (ab CHF 30 wie Uhren).
  heikel-tabak      google_sperrliste.ist_heikel / ist_feuerzeug / ist_heilschmuck (Tabak, Erotikwörter, Waffen, Heilversprechen)
  erotik            Google-Sperr-Tag (google-gesperrt-…) oder Erotik-Tag
  kostuem           google_sperrliste.ist_kostuem oder Tag kostuem/kostum (das Titelwort «Kostüm» trifft schon ist_heikel → heikel-tabak)
  spielzeug         Spielzeug/Bausteine/Modelle/Plüsch/Kinder (EU-Spielzeugrichtlinie: CE + Konformitätserklärung des Herstellers,
                    die CJ selten liefert; ergänzt 17.12. nach Sichtprüfung des ersten Plans: Gadgets waren fast nur Bausätze/RC)
  lebensmittel      Lebensmittelkontakt (Becher, Flasche, Geschirr, Besteck, Backform …) — LFGB/Migrationsnachweis fehlt
  kosmetik          topische Kosmetik / Flüssigkeit (ml-Angabe, Parfüm, Creme, Serum, Nagellack …) — EU-Kosmetik-VO (CPNP)
  kein-gewicht      Gewicht der LEICHTESTEN Variante unbekannt (fehlt oder 0) → nein (fail-closed)
  ueber-500g        leichteste Variante über 500 g (Auftrag 17.12.: «leichteste Variante ≤ 500 g»; die schwerste steht als Spalte
                    im Plan, damit der Betreiber sieht, wo eine schwere Variante im selben Produkt steckt)
  gruppe            nur Mode, Schmuck, Uhren (inkl. Armband), Gadgets; alles andere nein
  unter-chf20       Mode/Schmuck unter CHF 20 (günstigste Variante)
  unter-chf30       Uhren/Gadgets unter CHF 30

PREIS (AUSLAND §6): EUR = CH-Preis ÷ 0.9326 × 1.19, AUFGERUNDET auf die nächste ,90 (Marge geht vor; 25.52 → 25.90, 25.95 → 26.90).

AUFRUF
  python3 automation/markt_de_sortiment.py --selbsttest       Kanarien je Grund + Mutationsprobe + Preis-Tests (Exit 1 bei Fehler)
  python3 automation/markt_de_sortiment.py --plan [--export PFAD]
        Liest einen Bulk-Export (JSONL: Produkte + Varianten mit __parentId; ohne --export wird einer gezogen, nur lesen),
        schreibt dropship/de-test-1712/sortiment_plan.tsv (nur «ja», Zählung je Grund im Kopf) und
        dropship/de-test-1712/sortiment_plan_stichprobe.tsv (bis 8 Beispiele je Grund, für die Sichtprüfung).
  python3 automation/markt_de_sortiment.py --wache
        Liest live alle Produkte mit Tag markt-de-test und prüft sie gegen die Regel. SCHREIBT NIE.
        Exit 0 = still, 2 = ⚠️ (getaggte Ware verletzt die Regel), 3 = Messung unmöglich.
  python3 automation/markt_de_sortiment.py --tags-setzen       Trockenlauf: welche Plan-Produkte den Tag noch nicht haben
  SCHARF=1 python3 automation/markt_de_sortiment.py --tags-setzen
        Sichert den Vorher-Zustand (Tags) nach dropship/de-test-1712/sicherung/, fügt NUR den Tag hinzu (tagsAdd), liest zurück.
"""
import collections
import datetime as dt
import json
import os
import re
import sys
import time
from decimal import Decimal, ROUND_CEILING

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("REPO") or os.path.dirname(HIER)
sys.path.insert(0, HIER)
import klingenregel        # noqa: E402
import gefahrgut_regel     # noqa: E402
import versand_risiko      # noqa: E402
import google_sperrliste   # noqa: E402

ORDNER = os.path.join(REPO, "dropship", "de-test-1712")
PLAN = os.path.join(ORDNER, "sortiment_plan.tsv")
STICHPROBE = os.path.join(ORDNER, "sortiment_plan_stichprobe.tsv")
SICHERUNG = os.path.join(ORDNER, "sicherung")
TAG = "markt-de-test"

KURS_CHF_JE_EUR = Decimal("0.9326")
MWST_DE = Decimal("1.19")
GEWICHT_MAX_G = 500
SCHWELLE = {"mode": 20, "schmuck": 20, "uhr": 30, "gadget": 30}

R = lambda s: re.compile(s, re.I)  # noqa: E731
# Strom/Batterie. Wortgrenzen bewusst: «Digitaldruck» (Mode), «Smart-Casual», «Rosenquarz», «Creme» als Farbe sind KEIN Strom.
ELEKTRO = re.compile(r"akku|batterie|knopfzelle|\d\s*mah\b|li-?ion|wiederaufladbar|aufladbar|ladeger[äa]t|ladekabel|ladestation|ladeschale|"
            r"powerbank|\busb\b|usb-|bluetooth|kabellos|wireless|\bwlan\b|wi-?fi|elektr|\bled\b|led-|-led\b|lichterkette|lampe|"
            r"nachtlicht|leuchte\b|leuchten\b|smartwatch|smartuhr|smart-?watch|smart-?band|smart-?ring|fitness-?tracker|\btracker\b|"
            r"\bsmart\b(?!-?\s?casual)|digitaluhr|digitale\s+(?:uhr|anzeige)|\blcd\b|display|"
            r"kopfh[öo]rer|headset|earbuds|ohrh[öo]rer|lautsprecher|massageger|massagepistole|vibration|kamera|ventilator|"
            r"beheiz|heiz(?:weste|jacke|decke|kissen|ung|ger|handschuh|sohle|pad|funktion)|\bsolar|sensor|"
            r"quarzuhr|quarzwerk|quarz-?uhrwerk|quartz|\bsmarte[nrs]?\b|controller|gamepad|joystick|tastatur|\bmaus\b|konverter|"
            r"adapter\b|drahtlos|ferngesteuert|fernbedienung|\brc\b|roboter|\bmotor|elektromotor|sprach(?:roboter|steuerung|ausgabe)|"
            r"\bsound|musikbox|blinkend|\bps[345]\b|xbox|konsole|\bhdmi|player\b|bildschirm|handheld|\bmp[345]\b|scanline|"
            r"generator|gaming", re.I)
ELEKTRO_TAGS = {"elektronik", "tech", "anschluss-bluetooth", "sort-smartwatches", "kategorie-elektronik", "akku", "batterie"}
MECHANISCH = R(r"mechanisch|automatik|automatic|handaufzug|self-?winding|selbstaufzug")
UHR_ZUBEHOER = R(r"armband\s+f[üu]r|uhrenarmband|uhrarmband|ersatzarmband|ersatzband|band\s+f[üu]r|uhrenbox|uhrenbeweger|"
                 r"aufbewahrung|schutzh[üu]lle|geh[äa]useschutz|displayschutz")
LEBENSMITTEL = R(r"becher|tasse\b|tassen\b|thermos\b|thermo(?:flasche|becher|kanne)|trinkflasche|wasserflasche|flasche\b|flaschen\b|"
                 r"trinkhalm|strohhalm|bento|lunchbox|brotdose|vorratsdose|frischhalte|(?:ess|tafel|koch|kinder|camping|porzellan|keramik)geschirr|geschirr-?set|"
                 r"teller\b|besteck|essst[äa]bchen|sch[üu]ssel|backform|backblech|kuchenform|silikonform|eisw[üu]rfel|"
                 r"pfanne|kochtopf|\btopf\b|wasserkocher|kaffee(?:maschine|becher|tasse|filter|kanne|bereiter|m[üu]hle|dose)|teekanne|teesieb|schneidebrett|k[üu]chenhelfer|weinglas|\bglas\b(?!-)|gl[äa]ser\b|"
                 r"karaffe|shaker|mixer|nuckel|schnuller|beissring|lätzchen")
KOSMETIK = R(r"\b\d+(?:[.,]\d+)?\s*ml\b|parf[üu]m|eau\s+de|nagellack|nagelgel|lippenstift(?!-?(?:tasche|etui|halter|box))|lipgloss|mascara|make-?up\b(?!-)|foundation|"
             r"concealer|\bserum\b|lotion|\w+creme\b|\bcreme\s+(?:f[üu]r|gegen)|shampoo|duschgel|haarkur|haar[öo]l|\b[öo]l\b(?!-)|"
             r"\bgel\b|balsam|peeling|tuchmaske|sheet-?mask|sonnencreme|sonnenschutz(?:creme|spray|lotion|mittel|milch)|spf\s*\d|deodorant|\bdeo\b|kosmetik\b|wimpernkleber|"
             r"tattoo-?farbe|henna")
EROTIK_TAG = R(r"erotik|adult|dessous|intim|sexy")
# Spielzeug (EU-Spielzeugrichtlinie 2009/48/EG: CE-Kennzeichnung + EU-Konformitätserklärung des Herstellers, dazu GPSR) — CJ liefert
# diese Unterlagen selten; die Gadget-Gruppe bestand in der Probe 17.12. fast nur aus Bausteinen/Modellen/RC-Spielzeug.
SPIELZEUG = R(r"spielzeug|bausteine?\b|klemmbaust|bausatz|puzzle|pl[üu]schtier|kuscheltier|kinder-?spiel|modellauto|"
              r"actionfigur|spielfigur|sammelfigur|soldatenfigur|puppe\b|kreisel|fidget|w[üu]rfelturm")
SPIELZEUG_MODELL = R(r"\bmodell\b")          # nur in der Gadget-Gruppe («Oversize-Modell» in der Mode ist kein Spielzeug)
SPIELZEUG_TAGS = {"spielzeug", "kategorie-spielzeug", "sort-spielzeug", "toys"}
GRUND_REIHENFOLGE = ["nicht-cj", "nicht-aktiv", "ch-lager", "lieferant", "klinge", "gefahrgut", "drohne-akku", "elektro",
                     "uhr-batterie", "heikel-tabak", "erotik", "kostuem", "spielzeug", "lebensmittel", "kosmetik", "kein-gewicht",
                     "ueber-500g", "gruppe", "unter-chf20", "unter-chf30"]


# ---------------------------------------------------------------- Preis
def eur_preis(chf):
    """EU-Preis aus dem CH-Preis: ÷ 0.9326 × 1.19, aufgerundet auf die nächste ,90 (exakte Dezimalrechnung)."""
    v = Decimal(str(chf)) / KURS_CHF_JE_EUR * MWST_DE
    ganz = (v - Decimal("0.90")).to_integral_value(rounding=ROUND_CEILING)
    return float(ganz + Decimal("0.90"))


# ---------------------------------------------------------------- Regel
def gruppe(tags, titel):
    t = {str(x).lower() for x in tags or []}
    s = (titel or "").lower()
    if t & {"kategorie-uhr", "uhr", "uhren", "sort-smartwatches"} or re.search(r"uhr\b|watch\b|uhrenarmband|uhrarmband", s):
        return "uhr"
    if t & {"schmuck", "kategorie-armband", "kategorie-halskette", "ohrringe", "sort-schmuck", "kat-armbaender", "sort-armbaender"}:
        return "schmuck"
    if (t & {"mode", "kleid", "kleider", "kategorie-kleid", "damen", "herren", "shirt", "hemd", "jacke", "pullover", "hoodie"}
            and not t & {"schuhe", "schuh", "tasche", "taschen"}):
        return "mode"
    if t & {"gadget", "gadgets"}:
        return "gadget"
    return "andere"


def gramm(v):
    w = ((v.get("inventoryItem") or {}).get("measurement") or {}).get("weight") or {}
    if not w or w.get("value") in (None, ""):
        return None
    g = float(w["value"]) * {"KILOGRAMS": 1000, "GRAMS": 1, "POUNDS": 453.592, "OUNCES": 28.3495}.get(w.get("unit"), 1)
    return g if g > 0 else None


def urteil(p, varianten, aus=frozenset()):
    """→ (darf: bool, gründe: list, gruppe: str, leichteste_g, schwerste_g). `aus` schaltet Bedingungen ab (nur Mutationsprobe)."""
    titel = p.get("title") or ""
    typ = p.get("productType") or ""
    tags = [str(x) for x in p.get("tags") or []]
    tl = {x.lower() for x in tags}
    gr = []

    def pruef(k, bed):
        if k not in aus and bed:
            gr.append(k)

    pruef("nicht-cj", not any((v.get("sku") or "").strip().upper().startswith("CJ") for v in varianten))
    pruef("nicht-aktiv", (p.get("status") or "ACTIVE").upper() != "ACTIVE")
    pruef("ch-lager", bool(tl & {"profil-ch-lager", "ch-lager"}))
    pruef("lieferant", bool(tl & {"ausverkauft-lieferant", "nicht-lieferbar-ch", "keine-lieferanten-ref"}))
    pruef("klinge", klingenregel.ist_klinge(titel) or klingenregel.ist_handklinge(titel))
    pruef("gefahrgut", bool(gefahrgut_regel.gefahrgut(titel)["klasse"]))
    pruef("drohne-akku", versand_risiko.ist_drohne_akku([titel]))
    g = gruppe(tags, titel)
    elektro = bool(ELEKTRO.search(titel)) or bool(tl & ELEKTRO_TAGS)
    if g == "uhr":
        zubehoer = bool(UHR_ZUBEHOER.search(titel))
        pruef("elektro", elektro and zubehoer)
        pruef("uhr-batterie", not zubehoer and (elektro or not MECHANISCH.search(titel)))
    else:
        pruef("elektro", elektro)
    pruef("heikel-tabak", google_sperrliste.ist_heikel(titel, typ) or google_sperrliste.ist_feuerzeug(titel)
          or google_sperrliste.ist_heilschmuck(titel))
    pruef("erotik", google_sperrliste.tag_gesperrt(tags) or any(EROTIK_TAG.search(x) for x in tags))
    pruef("kostuem", bool(tl & {"kostuem", "kostum", "kostüm"}) or google_sperrliste.ist_kostuem(titel, typ))
    pruef("spielzeug", bool(SPIELZEUG.search(titel)) or bool(tl & SPIELZEUG_TAGS)
          or (g == "gadget" and bool(SPIELZEUG_MODELL.search(titel))))
    pruef("lebensmittel", bool(LEBENSMITTEL.search(titel)))
    pruef("kosmetik", bool(KOSMETIK.search(titel)))
    gw = [x for x in (gramm(v) for v in varianten) if x]
    leicht = min(gw) if gw else None
    schwer = max(gw) if gw else None
    pruef("kein-gewicht", leicht is None)
    pruef("ueber-500g", leicht is not None and leicht > GEWICHT_MAX_G)
    preis = float(((p.get("priceRangeV2") or {}).get("minVariantPrice") or {}).get("amount") or 0)
    pruef("gruppe", g == "andere")
    pruef("unter-chf20", g in ("mode", "schmuck") and preis < SCHWELLE[g])
    pruef("unter-chf30", g in ("uhr", "gadget") and preis < SCHWELLE[g])
    return (not gr), gr, g, leicht, schwer


def darf_in_de(p, varianten):
    return urteil(p, varianten)[0]


# ---------------------------------------------------------------- Selbsttest
def _p(titel, tags=("mode", "damen"), preis="39.90", sku="CJYD000111-BLACK-M", g=(300,), status="ACTIVE", typ=""):
    p = {"id": "gid://shopify/Product/1", "title": titel, "tags": list(tags), "productType": typ, "status": status,
         "priceRangeV2": {"minVariantPrice": {"amount": preis}}}
    vs = [{"sku": sku, "inventoryItem": {"measurement": {"weight": ({"value": x / 1000, "unit": "KILOGRAMS"} if x is not None else None)}}}
          for x in g]
    return p, vs


BASIS = "Damen Strickpullover mit Zopfmuster"
# (Name, Produkt, Varianten, soll Grund) — jeder Fall darf NUR an diesem Grund scheitern
KANARIEN_NEIN = [
    ("nicht-cj", *_p(BASIS, sku="fortura-12345"), "nicht-cj"),
    ("nicht-aktiv", *_p(BASIS, status="DRAFT"), "nicht-aktiv"),
    ("ch-lager", *_p(BASIS, tags=("mode", "damen", "profil-ch-lager")), "ch-lager"),
    ("lieferant", *_p(BASIS, tags=("mode", "damen", "ausverkauft-lieferant")), "lieferant"),
    ("klinge", *_p("Damen Pullover mit Taschenmesser"), "klinge"),
    ("gefahrgut", *_p("Damen Pullover Set mit Butangas-Nachfüllkartusche"), "gefahrgut"),
    ("drohne-akku", *_p("Faltbarer Quadcopter für Einsteiger", tags=("gadget",), preis="59.90"), "drohne-akku"),
    ("elektro (Titel)", *_p("Damen Pullover mit LED-Muster"), "elektro"),
    ("elektro (Tag)", *_p(BASIS, tags=("mode", "damen", "anschluss-bluetooth")), "elektro"),
    ("uhr-batterie (Quarz ohne Beleg)", *_p("Elegante Damen Armbanduhr Roségold", tags=("uhren",), preis="49.90"), "uhr-batterie"),
    ("heikel-tabak", *_p("Damen Pullover mit Shisha-Print"), "heikel-tabak"),
    ("heilschmuck", *_p("Magnet-Armband gegen Schmerzen", tags=("schmuck",)), "heikel-tabak"),
    ("erotik (Tag)", *_p(BASIS, tags=("mode", "damen", "google-gesperrt-adult")), "erotik"),
    ("kostuem (Tag; das Titelwort «Kostüm» fängt schon heikel-tabak)", *_p(BASIS, tags=("mode", "damen", "kostuem")), "kostuem"),
    ("spielzeug", *_p("Rennwagen Bausteine 455 Teile", tags=("gadget",), preis="34.90"), "spielzeug"),
    ("spielzeug (Modell, Gadget)", *_p("Jeep Grand Cherokee Sportwagen Modell", tags=("gadget",), preis="31.90"), "spielzeug"),
    ("elektro (Controller)", *_p("PS4 kabelgebundener Controller", tags=("gadget",), preis="34.90"), "elektro"),
    ("elektro (Retro-Konsole)", *_p("Retro Handheld Konsole mit 500 Spielen", tags=("gadget",), preis="39.90"), "elektro"),
    ("elektro (smarter Ring)", *_p("Smarter Ring für Präsentationen", tags=("schmuck",), preis="34.90"), "elektro"),
    ("lebensmittel", *_p("Damen Pullover mit Becher Motiv"), "lebensmittel"),
    ("kosmetik", *_p("Schmuck Pflege Set Lotion", tags=("schmuck",)), "kosmetik"),
    ("kein-gewicht (fehlt)", *_p(BASIS, g=(None,)), "kein-gewicht"),
    ("kein-gewicht (0 g)", *_p(BASIS, g=(0,)), "kein-gewicht"),
    ("ueber-500g (leichteste 650 g)", *_p(BASIS, g=(650, 900)), "ueber-500g"),
    ("gruppe", *_p("Hundegeschirr aus Nylon", tags=("haustier",)), "gruppe"),
    ("unter-chf20", *_p(BASIS, preis="19.90"), "unter-chf20"),
    ("unter-chf30 (Gadget)", *_p("Faltbarer Handyständer aus Aluminium", tags=("gadget",), preis="29.90"), "unter-chf30"),
    ("unter-chf30 (mech. Uhr)", *_p("Herren Automatik Armbanduhr Skelett", tags=("uhren",), preis="29.90"), "unter-chf30"),
]
KANARIEN_JA = [
    ("Mode ab 20", *_p(BASIS, preis="20.00")),
    ("Schmuck mit Rosenquarz (kein Quarzwerk)", *_p("Rosenquarz Armband mit Silberperlen", tags=("schmuck",), preis="24.90")),
    ("Pullover in Creme (Farbe, keine Kosmetik)", *_p("Damen Pullover in Creme")),
    ("Digitaldruck (kein Strom)", *_p("Damen Sommerkleid mit Digitaldruck", tags=("kleid", "damen"))),
    ("3D Digital-Print (kein Strom)", *_p("Damen Hoodie mit 3D Digital-Print")),
    ("UV-Kleidung «Sonnenschutz» (keine Kosmetik)", *_p("Dünnes Langarmshirt mit Sonnenschutz")),
    ("Farbe «Kaffee» (kein Lebensmittelkontakt)", *_p("Kaffeebraunes Wickelkleid mit V-Ausschnitt", tags=("kleid", "damen"))),
    ("Thermosweater (keine Thermosflasche)", *_p("Thermosweater Herren mit Stehkragen", tags=("herren", "pullover"))),
    ("Hundejacke mit Geschirr (Mode-Tag, kein Essgeschirr)", *_p("Reissverschlussjacke mit integriertem Geschirr")),
    ("Make-up-Spiegel-Tasche (keine Kosmetik)", *_p("Damen Gürteltasche mit Lippenstift-Tasche")),
    ("Smart-Casual (kein Strom)", *_p("Herren Smart-Casual Blazer", tags=("herren", "jacke"))),
    ("Automatik-Uhr ab 30", *_p("Herren Automatik Armbanduhr Skelett", tags=("uhren",), preis="89.90")),
    ("Uhrenarmband (kein Uhrwerk)", *_p("Uhrenarmband aus Edelstahl 22 mm", tags=("uhren",), preis="34.90")),
    ("leichteste 300 g, schwerste 700 g (Auftrag: leichteste zählt)", *_p(BASIS, g=(300, 700))),
    ("Gadget ohne Strom ab 30", *_p("Faltbarer Handyständer aus Aluminium", tags=("gadget",), preis="32.90")),
    ("Mode «Oversize-Modell» (kein Spielzeug)", *_p("Damen Mantel im Oversize-Modell")),
    ("Kinderkleid (Mode, kein Spielzeug)", *_p("Strickkleid für Mädchen aus Baumwolle", tags=("kleid", "kinder"))),
]
PREIS_FAELLE = [(20, 25.90), ("39.90", 51.90), (10, 12.90), ("21.37", 27.90), (100, 127.90), ("0.10", 0.90)]


def selbsttest():
    fehler = 0
    for name, p, vs, soll in KANARIEN_NEIN:
        ok_, gr, g, *_ = urteil(p, vs)
        ok = (not ok_) and gr == [soll]
        mut_ok, mut_gr, *_ = urteil(p, vs, aus=frozenset([soll]))
        mut = mut_ok and not mut_gr                     # Mutationsprobe: ohne diese Bedingung geht der Fall durch
        fehler += not (ok and mut)
        print(f"  {'OK  ' if ok and mut else 'FEHL'} NEIN {name}: Gründe={gr} Gruppe={g} | ohne «{soll}» → {'frei' if mut else mut_gr}")
    for name, p, vs in KANARIEN_JA:
        ok_, gr, g, *_ = urteil(p, vs)
        fehler += not ok_
        print(f"  {'OK  ' if ok_ else 'FEHL'} JA   {name}: Gruppe={g} Gründe={gr or '—'}")
    # jede Bedingung hat mindestens einen Kanarienvogel
    bewacht = {k[3] for k in KANARIEN_NEIN}
    unbewacht = [g for g in GRUND_REIHENFOLGE if g not in bewacht]
    fehler += bool(unbewacht)
    print(f"  {'OK  ' if not unbewacht else 'FEHL'} jede Bedingung hat einen Kanarienvogel" + (f" — fehlt: {unbewacht}" if unbewacht else ""))
    for chf, soll in PREIS_FAELLE:
        ist = eur_preis(chf)
        ok = abs(ist - soll) < 1e-9 and f"{ist:.2f}".endswith(".90")
        fehler += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} eur_preis({chf}) = {ist:.2f} (soll {soll:.2f})")
    # Aufrunden, nie abrunden: EUR-Preis ≥ exakter Wert für ein Preisraster
    schlecht = [c / 100 for c in range(500, 50001, 37) if eur_preis(c / 100) + 1e-9 < c / 100 / 0.9326 * 1.19
                or eur_preis(c / 100) - c / 100 / 0.9326 * 1.19 > 1.0 + 1e-9]
    fehler += bool(schlecht)
    print(f"  {'OK  ' if not schlecht else 'FEHL'} eur_preis(): nie unter dem exakten Wert, nie mehr als EUR 1 darüber ({len(schlecht)} Abweichungen)")
    print("SELBSTTEST", "OK" if not fehler else f"FEHLER ({fehler})")
    return 0 if not fehler else 1


# ---------------------------------------------------------------- Shopify (nur lesen, ausser tags-setzen)
def gql(q, v=None):
    from kaufwille_zeile import gql as g
    r = g(q, v)
    return (r.get("data") or r) if isinstance(r, dict) else r


def bulk_export(ziel):
    from bulk_laden import bulk_laden
    q = ('{products(query:"status:active"){edges{node{id handle title productType status tags '
         'priceRangeV2{minVariantPrice{amount}} variants{edges{node{id sku price inventoryItem{measurement{weight{value unit}}}}}}}}}}')
    d = gql('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}', {"q": q})
    if d["bulkOperationRunQuery"]["userErrors"]:
        raise RuntimeError(str(d["bulkOperationRunQuery"]["userErrors"])[:200])
    bid = d["bulkOperationRunQuery"]["bulkOperation"]["id"]
    for _ in range(360):
        time.sleep(5)
        n = gql('query($id:ID!){node(id:$id){... on BulkOperation{status url errorCode}}}', {"id": bid})["node"]
        if n["status"] not in ("CREATED", "RUNNING"):
            break
    if n["status"] != "COMPLETED" or not n.get("url"):
        raise RuntimeError(f"Bulk {n['status']} {n.get('errorCode')}")
    if not bulk_laden(n["url"], ziel):
        raise RuntimeError("Bulk-Datei nicht geladen")
    return ziel


def export_lesen(pfad):
    P, V = {}, collections.defaultdict(list)
    with open(pfad, encoding="utf-8") as f:
        for z in f:
            o = json.loads(z)
            if "__parentId" in o:
                V[o["__parentId"]].append(o)
            else:
                P[o["id"]] = o
    return P, V


def plan(export=None):
    if not export:
        export = bulk_export(os.path.join(ORDNER, "_export_tmp.jsonl"))
    P, V = export_lesen(export)
    alle, erst, ok = collections.Counter(), collections.Counter(), collections.Counter()
    bsp = collections.defaultdict(list)
    ja = []
    n_cj = 0
    schwer_im_plan = 0
    for pid, p in P.items():
        d, gr, g, leicht, schwer = urteil(p, V[pid])
        if gr == ["nicht-cj"] or "nicht-cj" in gr:
            alle["nicht-cj"] += 1
            continue
        n_cj += 1
        for x in gr:
            alle[x] += 1
        if gr:
            erst[gr[0]] += 1
            if len(bsp[gr[0]]) < 8:
                bsp[gr[0]].append((pid, p.get("title", ""), g, gr))
            continue
        ok[g] += 1
        chf = float(p["priceRangeV2"]["minVariantPrice"]["amount"])
        if schwer and schwer > GEWICHT_MAX_G:
            schwer_im_plan += 1
        ja.append((pid, p.get("handle", ""), (p.get("title") or "").replace("\t", " "), g, f"{chf:.2f}", f"{eur_preis(chf):.2f}",
                   f"{leicht:.0f}", f"{schwer:.0f}"))
    os.makedirs(ORDNER, exist_ok=True)
    stempel = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with open(PLAN, "w", encoding="utf-8") as f:
        f.write(f"# DE-Test Sortiment-Plan (Trockenlauf, nichts geschrieben) · {stempel} · Quelle {os.path.basename(export)}\n")
        f.write(f"# aktive CJ-Produkte: {n_cj} · ja: {len(ja)} {dict(ok)} · davon mit einer Variante > {GEWICHT_MAX_G} g: {schwer_im_plan}\n")
        f.write(f"# nicht-CJ (übersprungen): {alle['nicht-cj']}\n")
        f.write("# Gründe (ein Produkt kann mehrere haben): " + ", ".join(f"{k} {alle[k]}" for k in GRUND_REIHENFOLGE if k != "nicht-cj") + "\n")
        f.write("# erster Grund: " + ", ".join(f"{k} {erst[k]}" for k in GRUND_REIHENFOLGE if erst[k]) + "\n")
        f.write("id\thandle\ttitel\tgruppe\tpreis_chf\tpreis_eur\tleichteste_g\tschwerste_g\n")
        for r in sorted(ja, key=lambda r: (r[3], r[2])):
            f.write("\t".join(r) + "\n")
    with open(STICHPROBE, "w", encoding="utf-8") as f:
        f.write("grund\tid\ttitel\tgruppe\talle_gruende\n")
        for k in GRUND_REIHENFOLGE:
            for pid, t, g, gr in bsp.get(k, []):
                f.write(f"{k}\t{pid}\t{t.replace(chr(9), ' ')}\t{g}\t{','.join(gr)}\n")
    print(f"aktive CJ-Produkte {n_cj} · ja {len(ja)} {dict(ok)} · mit schwerer Variante {schwer_im_plan}")
    print("Gründe:", ", ".join(f"{k} {alle[k]}" for k in GRUND_REIHENFOLGE if alle[k]))
    print("erster Grund:", ", ".join(f"{k} {erst[k]}" for k in GRUND_REIHENFOLGE if erst[k]))
    print("→", PLAN)
    return 0


def getaggte():
    out, nach = [], None
    while True:
        d = gql('query($n:String){products(first:100, after:$n, query:"tag:markt-de-test"){pageInfo{hasNextPage endCursor} '
                'nodes{id handle title productType status tags priceRangeV2{minVariantPrice{amount}} '
                'variants(first:100){nodes{sku inventoryItem{measurement{weight{value unit}}}}}}}}', {"n": nach})
        pr = d["products"]
        out += pr["nodes"]
        if not pr["pageInfo"]["hasNextPage"]:
            return out
        nach = pr["pageInfo"]["endCursor"]


def wache():
    try:
        ps = getaggte()
    except Exception as ex:  # noqa: BLE001
        print(f"MARKT-DE-SORTIMENT: ❓ Messung unmöglich ({type(ex).__name__}: {str(ex)[:120]})")
        return 3
    schlecht = []
    for p in ps:
        d, gr, *_ = urteil(p, p["variants"]["nodes"])
        if not d:
            schlecht.append((p["handle"], gr))
    if schlecht:
        print(f"MARKT-DE-SORTIMENT: ⚠️ {len(schlecht)} von {len(ps)} getaggten verletzen die Regel: "
              + "; ".join(f"{h} {','.join(g)}" for h, g in schlecht[:8]))
        return 2
    print(f"MARKT-DE-SORTIMENT: ok {len(ps)} getaggt, alle regelkonform")
    return 0


def tags_setzen():
    scharf = os.environ.get("SCHARF") == "1"
    if not os.path.exists(PLAN):
        print("kein Plan — zuerst --plan")
        return 3
    ids = [z.split("\t")[0] for z in open(PLAN, encoding="utf-8") if z.startswith("gid://")]
    schon = {p["id"] for p in getaggte()}
    neu = [i for i in ids if i not in schon]
    print(f"Plan {len(ids)} · schon getaggt {len(schon & set(ids))} · neu {len(neu)} · {'SCHARF' if scharf else 'Trockenlauf'}")
    if not scharf or not neu:
        for i in neu[:10]:
            print("  würde taggen:", i)
        return 0
    os.makedirs(SICHERUNG, exist_ok=True)
    pfad = os.path.join(SICHERUNG, f"tags_vorher_{dt.datetime.now(dt.timezone.utc):%Y%m%dT%H%M}.jsonl")
    fehler = 0
    with open(pfad, "w", encoding="utf-8") as sich:
        for i in neu:
            d = gql('query($id:ID!){product(id:$id){id tags}}', {"id": i})
            sich.write(json.dumps(d["product"], ensure_ascii=False) + "\n")
            r = gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){node{... on Product{id tags}} userErrors{message}}}',
                    {"id": i, "t": [TAG]})
            if r["tagsAdd"]["userErrors"] or TAG not in (gql('query($id:ID!){product(id:$id){tags}}', {"id": i})["product"]["tags"]):
                fehler += 1
                print("  FEHL", i, r["tagsAdd"]["userErrors"])
    print(f"getaggt {len(neu) - fehler}/{len(neu)} · Sicherung {pfad}")
    return 0 if not fehler else 2


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--plan" in a:
        sys.exit(plan(a[a.index("--export") + 1] if "--export" in a else None))
    if "--wache" in a:
        sys.exit(wache())
    if "--tags-setzen" in a:
        sys.exit(tags_setzen())
    print(__doc__)
