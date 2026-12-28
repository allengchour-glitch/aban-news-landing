#!/usr/bin/env python3
"""auswahl_nachruesten.py — echte Auswahl für Produkte, die EINE Shop-Variante, aber mehrere CJ-Varianten haben (24.09.2026).

ANLASS: `auswahl_fehlt_messen.py` (dropship/AUSWAHL-FEHLT.md). «Wasserfeste Maniküre» zeigt 14 Designs, verkauft wird
«Default Title» mit der Produkt-SKU `CJ-<pid>`. Die Kundin kann nicht wählen, und der Bestell-Automat rät nicht
(`cj_order_engine.py`: mehrere CJ-Varianten ohne Variantenangabe → «manuell prüfen») — die Bestellung bliebe stehen.
Vorbild ist die Netzstecker-Klasse vom 21.09. (`cj_stecker_eu_varianten.py`): Auswahl statt Rate.

AUTOMATISCH NUR, WAS BELEGT IST (alles andere steht im Bericht als «MANUELL» mit Grund):
  * Das Produkt hat genau die Platzhalter-Option «Title / Default Title» und die SKU `CJ-<pid>` (sonst ist es schon
    umgebaut oder trägt eine echte Option — productOptionsCreate würde ein Kreuzprodukt anlegen).
  * JEDES CJ-Variantenbild hängt am Produkt — seit 08.10.2026 (Grow-Plan, Speicher frei) lädt der scharfe Lauf fehlende
    Bilder aus CJ nach (HTTP-200-Prüfung, FAILED → Medien wieder weg, Produkt bleibt unverändert); bei Farbe/Design
    müssen die Bilder zudem VERSCHIEDEN sein — eine Design-Auswahl mit fünfmal demselben Bild ist keine.
  * Preisspreizung ≤ 2×; der Titel verspricht keine Menge, die CJ als Einzelvarianten führt («36 Farben … Set»,
    «3-teiliges Set», «10 pcs»).
  * Werte aus `auswahl_werte.py` (08.10.2026, Betreiber «ja fix das alles sehr sauber ganze katalog»): bis zu DREI
    Optionen (Farbe × Grösse × …), Stecker-Teil → nur EU-Varianten, Masse/Mengen mit Einheit, Lieferantencodes und
    Zählwerte → «Modell N» wie im Importer. Reste übersetzt ein Sprachmodell — nur mit harter Prüfung (Zahlen bleiben,
    Grundfarben bleiben, kein englisches Restwort), Ledger `dropship/_auswahl_uebersetzt.jsonl`; sonst MANUELL.
  * Raster nicht voll (CJ führt «Blau · M» nicht): productOptionsCreate legt jede Kombination an, die fehlenden werden
    sofort wieder gelöscht (productVariantsBulkDelete); die Ursprungsvariante ist immer die erste Kombination (Werte in
    CJ-Reihenfolge) — am Wegwerf-Entwurf 08.10. getestet: 2×2-Raster, 1 gelöscht, Rücklesen + Rückbau ok.
  * Optionen, die man SEHEN muss (Farbe, Modell, Motiv, Typ …), brauchen je Wert ein anderes Bild.
  * Jede neue SKU passt zum Schema des Bestell-Automaten (Form b, exakte variantSku).
  * Netzstecker (EU/US/UK/AU): keine Auswahl, sondern die EINE EU-SKU — nur wenn die EU-Variante nicht teurer ist.
Preis/EK/Streichpreis wie heute; teurere CJ-Varianten (> 1.15 × günstigste) proportional, auf .90 — nie billiger als heute.
AUSNAHME (06.12.2026, Auftrag neu_preisfehler_varianten): Der Preis des Einzelprodukts stammt vom OBEREN Ende der CJ-Spanne UND vom schwersten
Gewicht (`cj_preis.obereGrenze`), die Basis «heute» gilt hier aber für die GÜNSTIGSTE Variante — alle Varianten erbten so den Höchstpreis (Zement-
Hantel 689.90 bei EK 170.43 = 4.05×, Armkraft-Trainer 3.5×). Liegt `heute` über dem 3-fachen der wahren Kosten der günstigsten Variante
(`preis_plan`), rechnet der Plan JEDE Variante aus ihren eigenen CJ-Daten (Preis, Gewicht → `cj_preis.chf`/`kosten`, Rechnung in
`preisfehler_varianten.py`, per Node gegen cj_preis.mjs geprüft); danach gilt für jede Zeile die Obergrenze Preis ≤ 3 × EK (Ausnahme: der
Preisboden 16.90 und der Sollpreis selbst) — sonst MANUELL statt eines Preisfehlers. Test: `automation/auswahl_nachruesten_preis_test.py`.

SCHREIBEN (Prüfer-Befunde 24.09., 22 bestätigt): Scheitert irgendetwas NACH productOptionsCreate, wird zurückgebaut
(productOptionsDelete strategy POSITION — am Wegwerf-Entwurf getestet: die ursprüngliche Varianten-ID bleibt, zurück auf
«Default Title») und SKU/Preis/Streichpreis/EK der Ursprungsvariante wiederhergestellt. Gelingt auch das nicht, werden
alle Varianten auf DENY gesetzt (nicht kaufbar) und mit `auswahl-halb-pruefen` markiert. Ein scharfer Lauf bricht beim
ERSTEN Fehler ab (MAX_FEHLER, Std. 1) — ein systematischer Fehler darf nicht 330 Produkte anfassen. Rücklesen je
Variante (SKU, Preis, Bild, EK, Streichpreis, Gewicht), erst dann Ledger + Tag `auswahl-nachgeruestet`.
DRY ist Standard: SCHARF=1 schreibt. NUR_HANDLE=… für einen Fall, CAP=… Versuche je Lauf.
"""
import json, math, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.environ.get("REPO", "/home/user/aban-news-landing"))
from cj_stecker_pruefen import cj, cj_url, sku_rest          # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import stecker_ch                                             # noqa: E402
from cj_stecker_eu_varianten import farbe_deutsch            # noqa: E402
from kollektionstexte_nachbessern import gql                 # noqa: E402
from auswahl_fehlt_messen import stamm                       # noqa: E402
from auswahl_werte import (farbe, ausfuehrung, hand_auswahl, hand_einzel, hand_filter, plane_optionen,  # noqa: E402,F401  (farbe/ausfuehrung: alte Aufrufer)
                           uebersetze_ki, uebersetze_tabelle)
from werbetest_sperre import gesperrt as werbetest_gesperrt, HINWEIS as WERBETEST_HINWEIS  # noqa: E402
from preisfehler_varianten import (kosten_cj, sollpreis_cj, sollpreis_aus_ek, gewicht_gramm,  # noqa: E402
                                   SCHIEF_KLAR, SCHIEF_OBEN, PREIS_EK_MAX)

MESSUNG = os.environ.get("MESSUNG", "dropship/_auswahl_fehlt.jsonl")
VORRANG = os.environ.get("VORRANG", "")
LEDGER = "dropship/_auswahl_nachgeruestet.txt"
# 08.10.2026 (ganzer Katalog, ~5'000 Kandidaten, stündlich): bekannte MANUELL-Fälle und Schreibfehler werden gemerkt und
# MANUELL_TAGE lang übersprungen — sonst plant jeder Lauf dieselben 1'000 Fälle neu und kommt nie zu neuen; ein Produkt,
# dessen Schreiben scheiterte (zurückgebaut), würde jede Stunde als erstes wieder versucht und den Lauf abbrechen.
MANUELL_LEDGER = "dropship/_auswahl_manuell.tsv"
FEHLER_LEDGER = "dropship/_auswahl_fehler.tsv"
MANUELL_TAGE = int(os.environ.get("MANUELL_TAGE", "7"))
VORUEBERGEHEND = re.compile(r"Cache|nicht erreichbar|ungültig|Lesefehler|Tagesbudget", re.I)
BERICHT = os.environ.get("BERICHT", "dropship/AUSWAHL-NACHRUESTEN.md")
SCHARF = os.environ.get("SCHARF") == "1"
NUR = os.environ.get("NUR_HANDLE")
CAP = int(os.environ.get("CAP", "40"))
MAX_FEHLER = int(os.environ.get("MAX_FEHLER", "1"))
# 08.10.2026: Zeitbudget statt hartem `timeout` — ein SIGTERM mitten in schreibe() hinterliesse ein halb umgebautes Produkt
# (Optionen da, Varianten ohne SKU/Preis), ohne Rückbau. Nach ZEIT_S wird kein NEUES Produkt mehr begonnen.
ZEIT_S = float(os.environ.get("ZEIT_S", "0")) or None
_START = time.time()
BILDER_NACHLADEN = os.environ.get("BILDER_NACHLADEN", "1") == "1"   # 08.10.: Speicher frei seit Grow-Plan
HEUTE = time.strftime("%Y-%m-%d")
CACHE_DATEI = "/tmp/auswahl_cj_cache.json"
try:
    CACHE = json.load(open(CACHE_DATEI))
except Exception:
    CACHE = {}

GR = r"(?:X{0,3}S|M|X{0,3}L)"
MENGE = re.compile(r"\b(\d{1,3})\s*(?:-\s*)?(?:Farben|Designs?|Motive|Stück|Stk\.?|teilig\w*|tlg\.?|pcs?|er[- ]?(?:Set|Pack)|x(?!\s*\d))(?!\w)"
                   r"|\bSet\s+(?:mit|aus|à)\s+(\d{1,3})\b", re.I)
# 08.10.2026: auch die Produkt-SKU-Form «CJ-CJYD2852650» (ohne Varianten-Endung) — sie ist so unbestimmt wie die pid
SKU_ALT = re.compile(r"^CJ-(?:\d{10,}|[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}|CJ[A-Z]{2}\d{7,10})$")
SKU_BESTELLBAR = re.compile(r"[A-Za-z0-9._ -]{6,80}")        # = cj_order_engine.SKU_FORM_B (20.10.: 40 → 80)
STECKER = {"EU", "US", "UK", "AU", "JP", "KR", "CN", "BR", "IN"}
# 08.10.2026: Optionen mit Bildpflicht — wer «Modell 3» oder «Hase · Blau» wählt, muss es SEHEN.
BILD_PFLICHT = {"Farbe", "Modell", "Motiv", "Typ", "Muster", "Ausführung", "Variante", "Stil", "Set"}
KI = os.environ.get("KI", "1") in ("1", "tabelle")          # Reste über auswahl_werte.uebersetze_ki (Ledger, Prüfung)
NUR_TABELLE = os.environ.get("KI") == "tabelle"               # 28.12.2026: nur gespeicherte Übersetzungen, keine KI-Anfrage (Guthaben leer)
# Google je Variante (wie cj_category_fill.mjs seit 14./28.08.): Farbe/Grösse als Varianten-Metafeld, sonst erbt jede
# Variante die EINE Produktfarbe (farbe_je_variante.py: 80 % falsch). Nur saubere Werte — ein falscher ist schlechter als keiner.
GROESSE_OK = re.compile(r"^(?:[0-9]?X{0,5}(?:S|M|L)|XXS|XS|[0-9]{1,3}(?:[.,][05])?|[0-9]{2,3}\s?cm|EU\s?[0-9]{2}|"
                        r"Einheitsgr(?:ö|oe)sse)$", re.I)


def farbe_sauber(w):
    return bool(w) and len(w) <= 40 and not re.search(r"\d|·|Modell|Typ|Set\b", w)


def preis(v):
    try:
        return float(str(v.get("variantSellPrice") or "0").split("-")[0])
    except ValueError:
        return 0.0


def rund90(x):
    return round(int(x) + 0.90, 2) if x - int(x) <= 0.90 else round(int(x) + 1.90, 2)


def boden_verlustschutz(ek):
    """Spiegel von preis_verlustschutz.boden(): kleinster Preis ohne Verlust bei 15 % Rabatt + Gratisversand, auf .90 aufgerundet
    (Gebühren 2.9 % + 0.30, Währung 1.5 % — tools/marge_wahrheit.mindestpreis)."""
    import math
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
    from marge_wahrheit import mindestpreis
    roh = mindestpreis(float(ek), 0.0) / (1 - 0.15)
    b = math.floor(roh) + 0.90
    return round(b if b >= roh - 1e-9 else b + 1.0, 2)


def preis_plan(heute, ek, streich, rows, cmin, gew_shop=None, max_faktor=None, gate=True, flaeche=False, geerbt_an=True):
    """Preis/EK/Streichpreis je Plan-Zeile (Reihenfolge wie `rows`). REINE Funktion → (zeilen, hinweis, fehler).
    Normalfall: wie bisher («wie heute», teurere proportional, nie billiger). Ausnahme siehe Kopf der Datei (06.12.2026): liegt `heute` über dem
    3-fachen der Kosten der GÜNSTIGSTEN Variante (aus deren CJ-Preis und -Gewicht), kommt jede Zeile aus ihren eigenen CJ-Daten. `max_faktor`/`gate`/
    `geerbt_an` sind nur für die Mutationsprobe offen."""
    mf = PREIS_EK_MAX if max_faktor is None else max_faktor
    gew = [float(v.get("variantWeight") or 0) or (gew_shop or 0) or None for v, _ in rows]
    i_min = min(range(len(rows)), key=lambda i: preis(rows[i][0]))
    kmin = kosten_cj(preis(rows[i_min][0]), gew[i_min]) if gew[i_min] else None
    # Preisfehler = Basis über dem 3-fachen der Kosten der günstigsten Variante UND über deren eigenem Sollpreis (der Preisboden 16.90 liegt bei
    # Kosten ≤ 5.63 legitim über 3× und ist kein Fehler).
    ueber = bool(kmin) and heute > mf * kmin and heute > sollpreis_cj(preis(rows[i_min][0]), gew[i_min]) + 0.005
    # 28.12.2026 geerbter Höchstpreis: Der Import preist nach dem oberen Ende der CJ-Spanne. Steht `heute` auf dem Hauspreis der TEUERSTEN Ausführung und deutlich
    # über dem der günstigsten, kostet jede Ausführung ihren eigenen Hauspreis (Bezug 17.90 statt 27.90 wie das gefüllte Kissen; dieselbe Regel wie
    # preisfehler_varianten.schief, das den Altbestand täglich berichtigt).
    soll = [sollpreis_cj(preis(v), g) for (v, _), g in zip(rows, gew)] if all(gew) else []
    i_max = max(range(len(rows)), key=lambda i: kosten_cj(preis(rows[i][0]), gew[i])) if soll else None
    geerbt = geerbt_an and bool(soll) and not ueber and heute > SCHIEF_KLAR * min(soll) + 1e-9 and heute <= SCHIEF_OBEN * soll[i_max] + 1e-9
    zeilen, hinweis = [], ""
    if geerbt:
        for (v, _), g, vk in zip(rows, gew, soll):
            zeilen.append({"preis": f"{vk:.2f}", "ek": f"{kosten_cj(preis(v), g):.2f}",
                           "streich": f"{rund90(vk * streich / heute):.2f}" if streich and streich > heute else None})
        hinweis = f"Preis je Variante neu aus CJ-Daten: heute {heute:.2f} = Hauspreis der teuersten Ausführung"
    elif ueber:
        if any(not g for g in gew):
            return None, "", (f"Preis {heute:.2f} über dem {mf:g}-fachen der Kosten der günstigsten Variante ({kmin:.2f}), aber bei Varianten fehlt das "
                              f"CJ-Gewicht — Preis nicht neu rechenbar → Mensch")
        for (v, _), g in zip(rows, gew):
            vk = sollpreis_cj(preis(v), g)
            zeilen.append({"preis": f"{vk:.2f}", "ek": f"{kosten_cj(preis(v), g):.2f}",
                           "streich": f"{rund90(vk * streich / heute):.2f}" if streich and streich > heute else None})
        hinweis = f"Preis je Variante neu aus CJ-Daten: heute {heute:.2f} = {heute / kmin:.1f}× Kosten der günstigsten"
    elif flaeche and all(gew):
        # 28.12.2026 Flächenstaffel: der kleinste Preis ist oft der Preisboden (16.90); ihn mit dem Kostenverhältnis malzunehmen machte «110×240 cm» zum
        # 4-fachen Bodenpreis. Darum jede Grösse nach der Hausformel aus ihrem eigenen CJ-Preis und Gewicht. Auch nach unten: der Import nahm den Preis der
        # grössten Grösse (Kunstleder-Überwurf 46.90 = 180×420 cm), «180×130 cm» kostet nach Formel 27.90.
        for (v, _), g in zip(rows, gew):
            vk = sollpreis_cj(preis(v), g)
            zeilen.append({"preis": f"{vk:.2f}", "ek": f"{kosten_cj(preis(v), g):.2f}",
                           "streich": f"{rund90(vk * streich / heute):.2f}" if streich and streich > heute else None})
        hinweis = "Preis je Grösse aus CJ-Preis und Gewicht (Flächenstaffel)"
    else:
        for v, _ in rows:
            faktor = 1.0 if preis(v) <= cmin * 1.15 else preis(v) / cmin
            vk = heute if faktor == 1.0 else max(heute, rund90(heute * faktor))
            # 17.12.2026 (NEUIMPORT-QUALITAET-1712.md «Reste»): bis 1.15× behielt die Variante den Preis «wie heute», der EK
            # stieg aber proportional mit → Marge 11 % (LED-Wandleuchte 29.90 bei EK 26.60, Traumfänger 20.90 bei 18.35, Yogamatte,
            # Korb, Hundegeschirr …). Jetzt nie unter den Verlustschutz-Boden des eigenen EK (= preis_verlustschutz.boden).
            if ek:
                vk = max(vk, boden_verlustschutz(ek * preis(v) / cmin))
            zeilen.append({"preis": f"{vk:.2f}",
                           "ek": f"{ek * preis(v) / cmin:.2f}" if ek else None,
                           "streich": f"{(rund90(streich * faktor) if faktor != 1.0 else streich):.2f}" if streich and streich > heute else None})
    if gate:
        # Obergrenze Preis ≤ 3 × EK je Zeile. Ausnahme: der Preis ist nicht höher als der Sollpreis der Formel (Preisboden 16.90 bei EK ≤ 5.6 ist
        # legitim > 3×). Nie stillschweigend kappen: ein zu niedriger EK würde den Preis unter die wahren Kosten ziehen → MANUELL.
        for (v, _), z, g in zip(rows, zeilen, gew):
            if z["ek"] and float(z["preis"]) > mf * float(z["ek"]) + 1e-9 and float(z["preis"]) > sollpreis_aus_ek(float(z["ek"]), g) + 0.005:
                return None, "", (f"Plan-Preis {z['preis']} bei EK {z['ek']} = {float(z['preis']) / float(z['ek']):.1f}× (> {mf:g}×) und über dem Sollpreis "
                                  f"{sollpreis_aus_ek(float(z['ek']), g):.2f} → EK/Preis prüfen (Mensch)")
    return zeilen, hinweis, None


def cj_varianten(sku):
    """CJ-Varianten mit 3-Tage-Cache. Gecacht wird NUR eine gültige Antwort (code 200, data-Objekt) — eine Token-/
    Serverstörung sonst drei Tage lang als «CJ führt 0 Varianten» (Prüfer-Befund)."""
    if sku not in CACHE:                          # die Messung läuft parallel und füllt die Datei laufend
        try:
            for k, v in json.load(open(CACHE_DATEI)).items():
                CACHE.setdefault(k, v)
        except Exception:
            pass
    if sku in CACHE and time.time() - CACHE[sku]["t"] < 3 * 86400:
        return CACHE[sku]["d"], None
    if os.environ.get("NUR_CACHE") == "1":
        return None, "nicht im Cache (NUR_CACHE=1)"
    url = cj_url(sku)
    if not url:
        return None, "SKU-Form ohne CJ-Abfrage"
    d = cj(url)                                   # SystemExit bei Tagesbudget (16900500) → PAUSE im Aufrufer
    if d is None:
        return None, "CJ nicht erreichbar"
    if d.get("code") != 200 or not isinstance(d.get("data"), dict):
        return None, f"CJ-Antwort ungültig (code {d.get('code')}: {str(d.get('message'))[:60]})"
    CACHE[sku] = {"t": time.time(), "d": d}
    try:                                          # einmischen + atomar ersetzen (zwei Schreiber, 08.10.2026)
        for k, v in json.load(open(CACHE_DATEI)).items():
            CACHE.setdefault(k, v)
    except Exception:
        pass
    teil = f"{CACHE_DATEI}.{os.getpid()}.teil"
    json.dump(CACHE, open(teil, "w")); os.replace(teil, CACHE_DATEI)
    return d, None


def titel_legt_fest(titel, optionen):
    """Nennt der Titel genau EINEN der Werte, widerspricht ihm die Auswahl → Grund, sonst None. Farben zählen nicht.
    28.12.2026 kein Widerspruch: der Klammerzusatz zählt nicht («AirPods Pro (1. Generation)» steht als «AirPods Pro» im Titel), eine Spanne deckt alle Werte
    («30 bis 120 GB»), und der Titelwert ist der gemeinsame Kern («GT40 Mk1» / «GT40 Mk1 Dunkelgrau»)."""
    eng = lambda t: re.sub(r"[\s\u00a0\u202f]", "", re.sub(r"\s*\([^)]*\)", "", t).lower()) or t.lower()
    tl = re.sub(r"[\s\u00a0\u202f]", "", titel.lower())
    for name, ws in optionen:
        if name == "Farbe":
            continue
        kern = [eng(w) for w in ws]
        # 28.12.2026: «XS» steckt in «Refle-XS-treifen» — Kleidergrössen nur als eigenes Wort
        im_titel = lambda k: bool(re.search(rf"(?<![a-zäöü0-9]){re.escape(k)}(?![a-zäöü0-9])", titel.lower())) if re.fullmatch(r"\d?x{0,4}[sml]", k) else k in tl
        treffer = [i for i, k in enumerate(kern) if len(k) >= 2 and im_titel(k)]
        if len(treffer) != 1 or all(k.startswith(kern[treffer[0]]) for k in kern):
            continue
        z = [re.fullmatch(r"(\d+(?:\.\d+)?)([a-zäöü]+)", k) for k in kern]
        spanne = re.search(r"(\d+(?:\.\d+)?)(?:bis|–|-)(\d+(?:\.\d+)?)([a-zäöü]+)", tl)
        if spanne and all(m and spanne[3].startswith(m[2]) and float(spanne[1]) <= float(m[1]) <= float(spanne[2]) for m in z):
            continue
        return f"Titel nennt nur «{ws[treffer[0]]}» ({name}: {ws[:4]}) → Titel prüfen (Mensch)"
    return None


def titel_geprueft(pid):
    from auswahl_werte import HAND_DATEI
    return str(pid).split("/")[-1] in (json.load(open(HAND_DATEI, encoding="utf-8")).get("_titel_ok") or {})


def ohne_bild_ok(pid):
    """28.12.2026: von Hand gelesen, dass jeder Wert ohne eigenes Bild verständlich ist («WLAN · Weiss», «Mit Füllung», «0.07 mm»).
    «Modell 3», «Motiv B» oder «Silber 1 / Silber 2» gehören NIE hierher: dort weiss die Kundin ohne Bild nicht, was sie wählt."""
    from auswahl_werte import HAND_DATEI
    return str(pid).split("/")[-1] in (json.load(open(HAND_DATEI, encoding="utf-8")).get("_ohne_bild_ok") or {})


def spreizung_ok(pid):
    """28.12.2026: von Hand gelesen, dass die grosse Preisspanne echt ist (Bezug und gefülltes Kissen, Einzelstück und Set). Dann kostet jede Ausführung ihren
    eigenen Hauspreis; das Verhältnis auf den Preisboden zu rechnen machte aus 5 m Klettband CHF 91.90."""
    from auswahl_werte import HAND_DATEI
    return str(pid).split("/")[-1] in (json.load(open(HAND_DATEI, encoding="utf-8")).get("_spreizung_ok") or {})


def preis_einzel(heute, streich, v, gew_shop=None):
    """28.12.2026 Eine feste CJ-Ausführung statt «irgendeine»: → {preis, ek, streich} oder None (Gewicht fehlt). Der heutige Preis bleibt, solange er zwischen Verlustschutz
    und dem 1.2-Fachen des Hauspreises liegt; sonst gilt der Hauspreis (Projektor zum Preis des Dreierpacks: 87.90 → 28.90)."""
    g = float(v.get("variantWeight") or 0) or gew_shop
    if not g or preis(v) <= 0:
        return None
    ek, soll = kosten_cj(preis(v), g), sollpreis_cj(preis(v), g)
    neu = heute if boden_verlustschutz(ek) <= heute + 1e-9 and heute <= SCHIEF_OBEN * soll + 1e-9 else soll
    return {"preis": f"{neu:.2f}", "ek": f"{ek:.2f}", "streich": f"{rund90(neu * streich / heute):.2f}" if streich and streich > heute else None}


MASS_WERT = re.compile(r"(\d+(?:\.\d+)?)\s*(m|cm|ml|l|Stück|g|kg)")


STUECK = re.compile(r"^(?:(.*?)\s*[,·]?\s+)?(\d+)\s*(Stück|Paar)$")


def mengen_deckel(rows, zeilen):
    """28.12.2026: Ein Mehrfachpack kostet nie mehr als dieselbe Zahl Einzelner («2 Stück» 77.90 neben «1 Stück» 36.90; «Marineblau, 2 Stück» 46.90 neben «Marineblau» 22.90).
    Senkt `zeilen[i]["preis"]` auf den nächsten .90-Preis bis n × Einzelpreis. → None oder Fehlergrund, wenn der Verlustschutz-Boden darüber liegt."""
    wo = {w: i for i, (_, w) in enumerate(rows)}
    for i, (_, w) in enumerate(rows):
        for d, x in enumerate(w):
            m = STUECK.match(x or "")
            if not m or int(m[2]) < 2:
                continue
            rest, n = (m[1] or "").strip(" ,·"), int(m[2])
            einzeln = ([rest, f"{rest}, 1 {m[3]}", f"{rest} · 1 {m[3]}"] if rest else [f"1 {m[3]}"])
            j = next((wo[k] for e in einzeln for k in [w[:d] + (e,) + w[d + 1:]] if k in wo), None)
            if j is None:
                continue
            deckel = n * float(zeilen[j]["preis"])
            if float(zeilen[i]["preis"]) > deckel + 1e-9:
                neu = math.floor(deckel + 0.1 + 1e-9) - 0.10
                if zeilen[i]["ek"] and neu < boden_verlustschutz(float(zeilen[i]["ek"])) - 1e-9:
                    return f"{x!r} kostet mehr als {n} Einzelne, der Deckel {neu:.2f} liegt unter dem Verlustschutz → Mensch"
                zeilen[i]["preis"] = f"{neu:.2f}"
    return None


def mass_unbelegt(optionen, rows, titel=""):
    """28.12.2026: Kunstleder «1 m … 4 m» zum selben CJ-Preis und fast gleichen Gewicht (520–560 g), «1x-1M … 12x-1M» wurde «1 Stück … 12 Stück» für je CHF 21.90.
    Doppelte Länge/Menge ohne jeden Unterschied bei Preis UND Gewicht ist nicht glaubhaft → Mensch. → Grund oder None"""
    if re.search(r"waage|sensor|dynamometer|messger", titel or "", re.I):
        return None
    for i, (name, ws) in enumerate(optionen):
        z = {w: MASS_WERT.fullmatch(w) for w in ws}
        if name not in ("Länge", "Volumen", "Menge", "Gewicht", "Inhalt") or not all(z.values()) or len({m[2] for m in z.values()}) != 1:
            continue
        gruppen = {}
        for v, w in rows:
            gruppen.setdefault(w[:i] + w[i + 1:], []).append((float(z[w[i]][1]), preis(v), float(v.get("variantWeight") or 0)))
        paare = [(min(g), max(g)) for g in gruppen.values() if len(g) > 1]
        if paare and all(b[0] >= 2 * a[0] and b[1] <= 1.05 * a[1] and b[2] <= 1.15 * a[2] for a, b in paare):
            return f"{name} {ws[0]} … {ws[-1]} ohne Unterschied bei Preis und Gewicht → Angabe nicht glaubhaft (Mensch)"
    return None


def _flaeche(w):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:cm)?\s*[×x]\s*(\d+(?:[.,]\d+)?)\s*(cm|m)\b", w or "")
    return float(m[1].replace(",", ".")) * float(m[2].replace(",", ".")) * (1 if m[3] == "cm" else 1e4) if m else None


STOFFWARE = re.compile(r"sofa|bez[uü]g|decke|teppich|matte|vorhang|vorhänge|kissen|tuch\b|laken|überwurf|läufer|schoner|fussabtreter", re.I)


def mit_cm(optionen, rows, titel):
    """«180×130» ohne Einheit ist bei Bezügen, Decken und Teppichen ein Zentimetermass → «180×130 cm». Nur wenn jeder Wert der Liste so aussieht."""
    if not STOFFWARE.search(titel or ""):
        return optionen, rows
    um = [bool(ws) and all(re.fullmatch(r"\d{2,3}×\d{2,3}", x) and min(map(int, x.split("×"))) >= 25 for x in ws) for _, ws in optionen]
    if not any(um):
        return optionen, rows
    return ([(n, [x + " cm" for x in ws] if u else ws) for (n, ws), u in zip(optionen, um)],
            [(v, tuple(x + " cm" if u else x for x, u in zip(w, um))) for v, w in rows])


def staffel_nach_flaeche(optionen, rows, max_weg=0.12):
    """28.12.2026: Sofaüberzüge, Tischdecken und Teppiche kosten von 70×70 bis 110×240 cm das 2- bis 8-Fache, weil die Fläche wächst — eine Staffel, kein
    Datenfehler. → (True/False, wegzulassende Grössen). Staffel heisst: Der Preis wächst nie schneller als die Fläche (25 % Luft), das Grössere ist nie viel
    billiger (−30 %), die übrigen Wahlfelder (Farbe, Muster) verdoppeln ihn höchstens. Einzelne Grössen mit verrutschtem CJ-Preis («70×70 cm» teurer als
    «90×240 cm») fallen weg, höchstens jede achte; mehr davon = verrutschte Tabelle → keine Staffel."""
    i = next((k for k, (n, _) in enumerate(optionen) if n in ("Grösse", "Abmessung", "Masse")), None)
    if i is None or any(not _flaeche(w[i]) or preis(v) <= 0 for v, w in rows):
        return False, set()
    je = {}
    for v, w in rows:
        je.setdefault(w[i], []).append(preis(v))
    if any(max(p) > 2 * min(p) for p in je.values()):
        return False, set()

    def brueche(weg):
        g = {}
        for v, w in rows:
            if w[i] not in weg:
                g.setdefault(w[:i] + w[i + 1:], []).append((_flaeche(w[i]), preis(v), w[i]))
        z = {}
        for r in g.values():
            r.sort()
            for (f1, p1, a), (f2, p2, b) in zip(r, r[1:]):
                if p2 > p1 * f2 / f1 * 1.25 or p2 < p1 * 0.7:
                    z[a] = z.get(a, 0) + 1; z[b] = z.get(b, 0) + 1
        return z

    weg = set()
    while brueche(weg):
        z = brueche(weg)
        if len(weg) + 1 > max(1, int(len(je) * max_weg)) or len(je) < 4:
            return False, set()
        weg.add(min(z, key=lambda x: (sum(brueche(weg | {x}).values()), x)))      # die Grösse, ohne die am wenigsten Brüche bleiben
    return len(je) - len(weg) >= 3, weg


def plane(zeile):
    p = gql('query($h:String!){productByIdentifier(identifier:{handle:$h}){id handle title status tags variantsCount{count} '
            'options{id name values} '
            'variants(first:2){nodes{id sku price compareAtPrice inventoryPolicy inventoryItem{tracked unitCost{amount} '
            'measurement{weight{value unit}}}}} media(first:100){nodes{id ... on MediaImage{image{url}}}} '
            'farbfeld: metafield(namespace:"mm-google-shopping", key:"color"){id value}}}',
            {"h": zeile["handle"]})["productByIdentifier"]
    if not p or p["status"] != "ACTIVE":
        return None, "nicht mehr aktiv"
    if p["variantsCount"]["count"] != 1:
        return None, "hat inzwischen mehrere Varianten"
    # 09.10.2026: cj_category_fill legt Nicht-Mode-Ware mit der Platzhalter-Option «Variante / Standard» an (nicht Shopifys
    # «Title / Default Title») — alle Neuimporte galten hier als «echte Option» und wurden nie umgebaut (Probelauf: 19 von 40
    # besuchten Seiten). «Variante / Standard» ist kein Wahlfeld; schreibe() entfernt es zuerst (→ Default Title).
    opts = [(o["name"], o["values"]) for o in p["options"]]
    platzhalter = None
    if opts == [("Variante", ["Standard"])]:
        platzhalter = p["options"][0]["id"]
    elif opts != [("Title", ["Default Title"])]:
        return None, f"Produkt trägt schon eine echte Option: {[o['name'] for o in p['options']]}"
    if any(t.lower() in ("selbst-gestalten", "pod", "printful") for t in p["tags"]):
        return None, "Editor/POD — nie anfassen"
    var = p["variants"]["nodes"][0]
    if not SKU_ALT.match(var["sku"] or ""):
        return None, f"SKU ist nicht mehr CJ-<pid> ({var['sku']!r}) — schon umgestellt?"
    d, grund = cj_varianten(var["sku"])
    if grund:
        return None, grund
    vs = d["data"].get("variants") or []
    if len(vs) < 2:
        return None, f"CJ führt {len(vs)} Variante(n)"
    einzel = hand_einzel(p["id"], vs)                 # 28.12.2026: keine Auswahl möglich → genau die Ausführung vom Hauptbild, mit ihrem Preis
    if einzel:
        if not SKU_BESTELLBAR.fullmatch(einzel.get("variantSku") or ""):
            return None, f"CJ-variantSku passt nicht zum Bestell-Automaten: {einzel.get('variantSku')!r}"
        pz = preis_einzel(float(var["price"]), float(var["compareAtPrice"]) if var.get("compareAtPrice") else None, einzel,
                          gewicht_gramm((((var.get("inventoryItem") or {}).get("measurement") or {}).get("weight"))))
        if not pz:
            return None, "Einzelausführung ohne CJ-Gewicht oder Preis"
        return {"p": p, "var": var, "optionen": [], "plan": [{"werte": (), "sku": einzel["variantSku"], **pz}],
                "preis_hinweis": f"feste Ausführung «{einzel.get('variantKey')}»: {float(var['price']):.2f} → {pz['preis']}"}, None
    von_hand = hand_auswahl(p["id"], vs)              # 28.12.2026: Handentscheide (data/auswahl_hand.json); fertige Bezeichnungen gehen vor jede Regel
    if von_hand:
        vs = [v for v, _ in von_hand["zeilen"]]
    vs, grund = hand_filter(p["id"], vs) if not von_hand else (vs, None)
    if grund or len(vs) < 2:
        return None, grund or "nach dem Handentscheid keine Auswahl mehr"
    for v in vs:
        s_ = v.get("variantSku") or ""
        if s_ != s_.strip() or not SKU_BESTELLBAR.fullmatch(s_) or re.match(r"^CJ-\d{10,}$", s_, re.I):
            return None, f"CJ-variantSku passt nicht zum Bestell-Automaten: {s_!r}"
    cmin_alle = min(preis(v) for v in vs)
    if cmin_alle <= 0:
        return None, "CJ-Preis fehlt"
    # Netzstecker allein (EU/US/UK/AU): keine Auswahl, sondern die EINE EU-SKU (vor der Bildprüfung).
    keys = [(v.get("variantKey") or "").strip().upper() for v in vs]
    if all(k in STECKER for k in keys):
        eu = [v for v, k in zip(vs, keys) if k == "EU"]
        if len(eu) != 1:
            return None, f"Stecker-Varianten ohne eindeutige EU-Fassung: {keys}"
        if preis(eu[0]) > cmin_alle * 1.15:
            return None, f"EU-Stecker teurer ({preis(eu[0])} vs. {cmin_alle}) — Preis/EK müssten mit → Mensch"
        return {"p": p, "var": var, "optionen": [], "plan": [{"werte": (), "sku": eu[0]["variantSku"]}]}, None
    # 08.10.2026: Mehrdimensional (Farbe × Grösse …), Stecker-Teil gefiltert, Reste per KI mit harter Prüfung.
    # 22.12.2026 Stecker-Tor (automation/lib/stecker_ch.py, wie die Importer): US/UK/AU/CN…-Varianten auch in Formen, die STECKER_TEIL
    # nicht kennt («British rules», «220VUS», «China / …»), gar nicht erst anbieten.
    from chinesische_fassung import weg as _cn_weg   # 23.12.2026: chinesische Sprachfassung neben englischer nicht (wieder) anbieten
    _raus = set(_cn_weg([v.get("variantKey") or "" for v in vs], p["title"]))
    if _raus:
        vs = [v for i, v in enumerate(vs) if i not in _raus]
        if len(vs) < 2:
            return None, "nach Abzug der chinesischen Fassung keine Auswahl mehr"
    import figuren                                    # 28.12.2026: Ausführungen mit geschützten Figuren («Travel Snoopy», «Blue Stitch») nie zur Wahl stellen
    _figur = set(figuren.weg([v.get("variantKey") or "" for v in vs]))
    if _figur:
        vs = [v for i, v in enumerate(vs) if i not in _figur]
        if len(vs) < 2:
            return None, "nach Abzug der Ausführungen mit geschützter Figur keine Auswahl mehr"
    codes = stecker_ch.codes_je_variante(p["title"], [[v.get("variantKey") or "", sku_rest(v.get("variantSku"))] for v in vs])
    if any(stecker_ch.fremd(c) for c in codes):
        rest = [(v, c) for v, c in zip(vs, codes) if not stecker_ch.fremd(c)]
        if not rest:
            return None, "nur Stecker, die in CH/LI nicht passen"
        vs = [v for v, _ in sorted(rest, key=lambda x: x[1] != "EU")]
        if len(vs) == 1:
            if rest[0][1] != "EU" or preis(vs[0]) > cmin_alle * 1.15:
                return None, "nach Stecker-Filter eine Variante ohne sicheren EU-Stecker / teurer → Mensch"
            return {"p": p, "var": var, "optionen": [], "plan": [{"werte": (), "sku": vs[0]["variantSku"]}]}, None
    op, grund = (von_hand, None) if von_hand else plane_optionen(vs, p["title"], ki=(uebersetze_tabelle if NUR_TABELLE else uebersetze_ki) if KI else None)
    if not op:
        return None, grund
    rows = op["zeilen"]
    if not op["optionen"]:                                   # nach dem Stecker-Filter bleibt EINE EU-Variante
        v = rows[0][0]
        if preis(v) > cmin_alle * 1.15:
            return None, f"EU-Variante teurer ({preis(v)} vs. {cmin_alle}) — Preis/EK müssten mit → Mensch"
        return {"p": p, "var": var, "optionen": [], "plan": [{"werte": (), "sku": v["variantSku"]}]}, None
    o_neu, rows = mit_cm(op["optionen"], rows, p["title"])
    op = {**op, "optionen": o_neu}
    # 08.10.2026: Grenzen je AUSWAHLLISTE statt je Produkt — 12 Farben × 6 Grössen (72) sind zwei kurze Listen, 60 Farben
    # in EINER Liste sind keine Wahl mehr.
    if len(rows) > 250:
        return None, f"{len(rows)} CJ-Varianten — mehr als 250"
    for name, ws in op["optionen"]:
        if len(ws) > (60 if len(op["optionen"]) == 1 else 40):
            return None, f"Option {name} mit {len(ws)} Werten — keine überschaubare Auswahl"
    raster = 1
    for _, ws in op["optionen"]:
        raster *= len(ws)
    if raster > 250:
        return None, f"Raster {raster} Kombinationen — productOptionsCreate legt jede an"
    # 08.10.2026: Der Titel legt sich auf EINEN Wert fest («Mechanische Tastatur mit 104 Tasten») — eine Auswahl 87/61
    # widerspräche ihm. Dann erst den Titel ändern (Mensch), nicht die Auswahl anbieten.
    geprueft = titel_geprueft(p["id"])          # 28.12.2026: von Hand bestätigt, dass Titel und Auswahl zusammenpassen («26 Stück» gilt je Farbe)
    fest = None if geprueft else titel_legt_fest(p["title"], op["optionen"])
    if fest:
        return None, fest
    m = None if geprueft else MENGE.search(p["title"])
    if m:
        n = int(m.group(1) or m.group(2))
        if n >= 2 and (n >= 0.8 * len(rows) or re.search(r"\b(Set|Kit)\b", p["title"], re.I)):
            return None, f"Titel verspricht «{m.group(0)}», CJ führt {len(rows)} Einzelvarianten → Titel prüfen (Mensch)"
    cmin = min(preis(v) for v, _ in rows)
    if cmin <= 0:
        return None, "CJ-Preis fehlt"
    unbelegt = mass_unbelegt(op["optionen"], rows, p["title"])
    if unbelegt:
        return None, unbelegt
    # Preisspreizung: echte Staffeln (Kissen 40×40 bis 60×60) steigen in Stufen; ein Datenfehler springt (Sandale 147 → 1'332,
    # cj_category_fill 21.08.). Bis 4× zulässig, solange kein Preis mehr als 2,5× über dem nächstkleineren liegt.
    stufen = sorted({preis(v) for v, _ in rows})
    flaeche, ohne_g = staffel_nach_flaeche(op["optionen"], rows)
    if flaeche and ohne_g:                                   # Grösse mit verrutschtem CJ-Preis nicht anbieten
        i_g = next(k for k, (n, _) in enumerate(op["optionen"]) if n in ("Grösse", "Abmessung", "Masse"))
        rows = [(v, w) for v, w in rows if w[i_g] not in ohne_g]
        op = {**op, "optionen": [(n, [x for x in ws if any(w[k] == x for _, w in rows)]) for k, (n, ws) in enumerate(op["optionen"])]}
        cmin, stufen = min(preis(v) for v, _ in rows), sorted({preis(v) for v, _ in rows})
    # Von Hand ausgewählt und teurere Ausführungen (Dreierpack, grosses Set) weggelassen: `heute` war deren Preis → jede Ausführung kostet ihren eigenen Hauspreis
    # (Yogamatte 83.90 = Preis des Sets → 31.90).
    weit = spreizung_ok(p["id"]) or bool(von_hand) and len(von_hand["zeilen"]) < len(d["data"].get("variants") or [])
    if stufen[-1] > (12 if flaeche else 4) * cmin and not weit:
        return None, f"Preisspreizung > 4× ({cmin}–{stufen[-1]})"
    sprung = max((b / a for a, b in zip(stufen, stufen[1:]) if a > 0), default=1)
    if sprung > 2.5 and not flaeche and not weit:
        return None, f"Preissprung {sprung:.1f}× zwischen zwei Varianten — Datenfehler oder Zubehör? → Mensch"
    medien = {stamm(n["image"]["url"]): n["id"] for n in p["media"]["nodes"] if n.get("image")}
    # Bildpflicht: jede Option, die man SEHEN muss (Farbe, Modell, Motiv …), braucht je Wert ein eigenes Bild.
    for i, (name, ws) in enumerate(op["optionen"]):
        if name not in BILD_PFLICHT:
            continue
        ohne = [w for v, w in rows if not v.get("variantImage")]
        if ohne:
            return None, f"{name}-Auswahl, aber {len(ohne)} CJ-Varianten ohne eigenes Bild: {[w for w in ohne[:3]]}"
        bild_je_wert = {}
        for v, w in rows:
            bild_je_wert.setdefault(w[i], set()).add(stamm(v["variantImage"]))
        # Jeder Wert muss ein ANDERES Bild zeigen (Bildmenge je Wert verschieden) — fünfmal dasselbe Bild ist keine Wahl.
        if len({frozenset(bs) for bs in bild_je_wert.values()}) < len(ws) and not ohne_bild_ok(p["id"]):
            return None, f"{name}-Auswahl, aber Variantenbilder nicht unterscheidbar"
    fehlt = {}
    for v, _ in rows:
        if v.get("variantImage"):
            k = stamm(v["variantImage"])
            if k not in medien:
                fehlt[k] = v["variantImage"]
    if fehlt and not BILDER_NACHLADEN:
        return None, f"{len(fehlt)} Variantenbilder nicht am Produkt (BILDER_NACHLADEN=0)"
    heute = float(var["price"])
    ek = float(((var.get("inventoryItem") or {}).get("unitCost") or {}).get("amount") or 0) or None
    streich = float(var["compareAtPrice"]) if var.get("compareAtPrice") else None
    gew_shop = gewicht_gramm((((var.get("inventoryItem") or {}).get("measurement") or {}).get("weight")))
    preise, preis_hinweis, preis_fehler = preis_plan(heute, ek, streich, rows, cmin, gew_shop, flaeche=weit or flaeche and (stufen[-1] > 4 * cmin or sprung > 2.5))
    if preis_fehler:
        return None, preis_fehler
    deckel_fehler = mengen_deckel(rows, preise)
    if deckel_fehler:
        return None, deckel_fehler
    plan = []
    for (v, w), pz in zip(rows, preise):
        bild = stamm(v["variantImage"]) if v.get("variantImage") else None
        plan.append({"werte": w, "sku": v["variantSku"], "media": medien.get(bild) if bild else None, "bild": bild, **pz})
    if len({x["sku"] for x in plan}) != len(plan):
        return None, "CJ-SKUs nicht eindeutig"
    return {"p": p, "var": var, "optionen": op["optionen"], "plan": plan, "nachladen": fehlt, "ki": op["ki"],
            "stecker_gefiltert": op["stecker_gefiltert"], "platzhalter": platzhalter, "preis_hinweis": preis_hinweis}, None


def tag(pid, t):
    e = gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": pid, "t": [t]})["tagsAdd"]["userErrors"]
    if e:
        raise RuntimeError(f"Tag {t} nicht gesetzt: {e}")


def rueckbau(pl, grund):
    """Nach einem Fehler hinter productOptionsCreate: Option weg (POSITION → «Default Title», ursprüngliche Varianten-ID
    bleibt), Ursprungswerte zurück, rücklesen. Scheitert das, alle Varianten DENY + Tag — nicht kaufbar statt halb kaufbar."""
    p, var = pl["p"], pl["var"]
    ii = var.get("inventoryItem") or {}
    try:
        cur = gql('query($id:ID!){product(id:$id){options{id name}}}', {"id": p["id"]})["product"]["options"]
        neu = [o["id"] for o in cur if o["name"] in {n for n, _ in pl["optionen"]}]
        if neu:
            r = gql('mutation($p:ID!,$o:[ID!]!){productOptionsDelete(productId:$p,options:$o,strategy:POSITION){userErrors{message}}}',
                    {"p": p["id"], "o": neu})["productOptionsDelete"]
            if r["userErrors"]:
                raise RuntimeError(f"productOptionsDelete: {r['userErrors']}")
        live = gql('query($id:ID!){product(id:$id){options{name values} variants(first:5){nodes{id}}}}', {"id": p["id"]})["product"]
        if [v["id"] for v in live["variants"]["nodes"]] != [var["id"]]:
            raise RuntimeError(f"nach dem Rückbau nicht die Ursprungsvariante: {live['variants']['nodes']}")
        item = {"sku": var["sku"], "tracked": bool(ii.get("tracked"))}
        if (ii.get("unitCost") or {}).get("amount"):
            item["cost"] = ii["unitCost"]["amount"]
        u = {"id": var["id"], "price": var["price"], "compareAtPrice": var.get("compareAtPrice"),
             "inventoryPolicy": var.get("inventoryPolicy") or "CONTINUE", "inventoryItem": item}
        r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){'
                'productVariants{sku price} userErrors{message}}}', {"p": p["id"], "v": [u]})["productVariantsBulkUpdate"]
        pv = (r.get("productVariants") or [{}])[0]
        if r["userErrors"] or pv.get("sku") != var["sku"] or f"{float(pv.get('price') or 0):.2f}" != f"{float(var['price']):.2f}":
            raise RuntimeError(f"Ursprungswerte nicht bestätigt: {r['userErrors']} {pv}")
        return f"{grund} — ZURÜCKGEBAUT auf den Ursprungszustand (rückgelesen)"
    except Exception as e:
        return sperren(pl, f"{grund} — Rückbau gescheitert ({str(e)[:160]})")


def sperren(pl, grund):
    """Letzte Linie: alle Varianten nicht kaufbar (DENY) + Tag. Lieber kurz ausverkauft als falsche Ware."""
    p = pl["p"]
    try:
        vs = gql('query($id:ID!){product(id:$id){variants(first:250){nodes{id}}}}', {"id": p["id"]})["product"]["variants"]["nodes"]
        gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}',
            {"p": p["id"], "v": [{"id": v["id"], "inventoryPolicy": "DENY", "inventoryItem": {"tracked": True}} for v in vs]})
        tag(p["id"], "auswahl-halb-pruefen")
        return f"{grund} — Varianten auf DENY gesetzt, Tag auswahl-halb-pruefen"
    except Exception as e:
        return f"{grund} — ⚠️ AUCH DAS SPERREN SCHEITERTE ({str(e)[:120]}) — SOFORT VON HAND PRÜFEN"



def bilder_nachladen(pl):
    """Fehlende CJ-Variantenbilder ans Produkt hängen (vor productOptionsCreate). Jede URL vorher auf HTTP 200 prüfen
    (cj_variantenbild-Lehre: ein FAILED-Medium hängt sonst dauerhaft am Produkt). productCreateMedia gibt die IDs in der
    Reihenfolge der Eingabe zurück; die Zuordnung zur Variante läuft über den Dateistamm. Gibt (ok, grund) zurück."""
    import subprocess
    fehlt = pl.get("nachladen") or {}
    if not fehlt:
        return True, ""
    quellen = []
    for k, url in fehlt.items():
        code = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-L", "--max-time", "30", url],
                              capture_output=True, text=True).stdout.strip()
        if code != "200":
            return False, f"CJ-Variantenbild HTTP {code}: {url[:80]}"
        quellen.append((k, url))
    titel = pl["p"]["title"]
    r = gql('mutation($p:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$p,media:$m){media{id status} mediaUserErrors{message}}}',
            {"p": pl["p"]["id"], "m": [{"originalSource": u, "mediaContentType": "IMAGE", "alt": titel} for _, u in quellen]})
    pcm = r["productCreateMedia"]
    if pcm["mediaUserErrors"] or len(pcm["media"] or []) != len(quellen):
        return False, f"Bild-Upload: {pcm['mediaUserErrors'] or 'Anzahl stimmt nicht'}"
    ids = [m["id"] for m in pcm["media"]]
    for _ in range(20):                          # bis keines mehr PROCESSING/UPLOADED ist oder 40 s
        st = gql('query($i:[ID!]!){nodes(ids:$i){... on MediaImage{id status}}}', {"i": ids})["nodes"]
        if any((n or {}).get("status") == "FAILED" for n in st):
            gql('mutation($p:ID!,$m:[ID!]!){productDeleteMedia(productId:$p,mediaIds:$m){deletedMediaIds}}', {"p": pl["p"]["id"], "m": ids})
            return False, "Bild-Upload FAILED (Medien wieder entfernt)"
        if all((n or {}).get("status") == "READY" for n in st):
            break
        time.sleep(2)
    neu = {k: i for (k, _), i in zip(quellen, ids)}
    for x in pl["plan"]:
        if not x.get("media"):
            x["media"] = neu.get(x.get("bild"))
    if any(not x.get("media") for x in pl["plan"] if x.get("bild")):
        return False, "Bild-Zuordnung nach Upload unvollständig"
    return True, f"{len(ids)} Bilder nachgeladen"

def schreibe(pl):
    import itertools
    p, plan, optionen, var = pl["p"], pl["plan"], pl["optionen"], pl["var"]
    if not optionen:                          # Stecker: nur die EU-SKU setzen
        x = plan[0]
        if x.get("preis"):                    # 28.12.2026 feste Ausführung: Artikelnummer, Preis und Einkaufspreis zusammen, danach zurücklesen
            u = {"id": var["id"], "price": x["preis"], "compareAtPrice": x["streich"], "inventoryItem": {"sku": x["sku"], "cost": x["ek"]}}
            r = gql('mutation($pid:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$pid,variants:$v){'
                    'productVariants{sku price compareAtPrice inventoryItem{unitCost{amount}}} userErrors{message}}}', {"pid": p["id"], "v": [u]})["productVariantsBulkUpdate"]
            pv = (r.get("productVariants") or [{}])[0]
            ist = (pv.get("sku"), f"{float(pv.get('price') or 0):.2f}", f"{float(((pv.get('inventoryItem') or {}).get('unitCost') or {}).get('amount') or 0):.2f}")
            if r["userErrors"] or ist != (x["sku"], x["preis"], x["ek"]):
                return f"feste Ausführung nicht bestätigt: {r['userErrors']} {ist}"
            tag(p["id"], "feste-ausfuehrung")
            with open(LEDGER, "a") as fh:
                fh.write(f"{p['id'].split('/')[-1]}\tfeste-ausfuehrung:{var['sku']}:{var['price']}→{x['preis']}\t{HEUTE}\t{p['handle']}\n")
            return None
        r = gql('mutation($pid:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$pid,variants:$v){'
                'productVariants{sku} userErrors{message}}}',
                {"pid": p["id"], "v": [{"id": var["id"], "inventoryItem": {"sku": x["sku"]}}]})["productVariantsBulkUpdate"]
        if r["userErrors"] or not r["productVariants"] or r["productVariants"][0]["sku"] != x["sku"]:
            return f"EU-SKU nicht gesetzt: {r['userErrors']}"
        tag(p["id"], "stecker-eu-sku")
        with open(LEDGER, "a") as fh:
            fh.write(f"{p['id'].split('/')[-1]}\tstecker-eu\t{HEUTE}\t{p['handle']}\n")
        return None
    ok_b, grund_b = bilder_nachladen(pl)                 # 08.10.: fehlende Variantenbilder (vor jeder Optionsänderung)
    if not ok_b:
        return f"Bilder: {grund_b}"
    if pl.get("platzhalter"):                            # 09.10.: «Variante / Standard» des Importers zuerst weg
        r0 = gql('mutation($p:ID!,$o:[ID!]!){productOptionsDelete(productId:$p,options:$o,strategy:POSITION){userErrors{message}}}',
                 {"p": p["id"], "o": [pl["platzhalter"]]})["productOptionsDelete"]
        live0 = gql('query($id:ID!){product(id:$id){options{name values} variants(first:3){nodes{id}}}}', {"id": p["id"]})["product"]
        if [(o["name"], o["values"]) for o in live0["options"]] != [("Title", ["Default Title"])] \
                or [v["id"] for v in live0["variants"]["nodes"]] != [var["id"]]:
            return f"Platzhalter «Variante / Standard» nicht entfernt: {r0['userErrors']} {live0['options']}"
    namen = [n for n, _ in optionen]
    try:
        r = gql('mutation($id:ID!,$o:[OptionCreateInput!]!){productOptionsCreate(productId:$id,options:$o,variantStrategy:CREATE){'
                'userErrors{message code}}}',
                {"id": p["id"], "o": [{"name": n, "values": [{"name": w} for w in ws]} for n, ws in optionen]})["productOptionsCreate"]
    except Exception as e:
        r = {"userErrors": [{"message": f"Ausnahme: {str(e)[:120]}", "code": "AUSNAHME"}]}
    # Nicht idempotent + gql wiederholt bei Zeitüberschreitung: WAS am Produkt steht, entscheidet — nicht die Antwort.
    live = gql('query($id:ID!){product(id:$id){options{name values} variants(first:250){nodes{id selectedOptions{name value}}}}}',
               {"id": p["id"]})["product"]
    opt_live = {o["name"]: o["values"] for o in live["options"]}
    if not any(n in opt_live for n in namen):
        return f"Option nicht angelegt: {r['userErrors']}"      # nichts verändert
    if r["userErrors"] and [opt_live.get(n) for n in namen] != [ws for _, ws in optionen]:
        return rueckbau(pl, f"Option mit Fehler angelegt: {r['userErrors']}")
    try:
        byval = {}
        for nv in live["variants"]["nodes"]:
            sel = {so["name"]: so["value"] for so in nv["selectedOptions"]}
            byval[tuple(sel.get(n) for n in namen)] = nv["id"]
        raster = set(itertools.product(*[ws for _, ws in optionen]))
        soll_t = {x["werte"] for x in plan}
        if set(byval) != raster:
            return rueckbau(pl, f"Varianten passen nicht zum Raster: {sorted(set(byval) ^ raster)[:4]}")
        # 08.10.2026: Kombinationen, die CJ nicht führt (Raster nicht voll), wieder weg — sonst kauft man «Rot · XL», das
        # es nicht gibt. Die Ursprungsvariante ist die erste Kombination und gehört immer zum Plan (Werte in CJ-Reihenfolge).
        weg = [byval[t] for t in raster - soll_t]
        if var["id"] in weg:
            return rueckbau(pl, "Ursprungsvariante läge ausserhalb des Plans")
        if weg:
            rd = gql('mutation($p:ID!,$v:[ID!]!){productVariantsBulkDelete(productId:$p,variantsIds:$v){userErrors{message}}}',
                     {"p": p["id"], "v": weg})["productVariantsBulkDelete"]
            if rd["userErrors"]:
                return rueckbau(pl, f"Überzählige Kombinationen nicht gelöscht: {rd['userErrors']}")
            rest = gql('query($id:ID!){product(id:$id){variantsCount{count}}}', {"id": p["id"]})["product"]["variantsCount"]["count"]
            if rest != len(plan):
                return rueckbau(pl, f"nach dem Löschen {rest} statt {len(plan)} Varianten")
        ii = var.get("inventoryItem") or {}
        w = ((ii.get("measurement") or {}).get("weight") or {})
        upd = []
        for x in plan:
            item = {"sku": x["sku"], "tracked": bool(ii.get("tracked"))}
            if x["ek"]:
                item["cost"] = x["ek"]
            if w.get("value"):
                item["measurement"] = {"weight": {"value": w["value"], "unit": w["unit"]}}
            u = {"id": byval[x["werte"]], "price": x["preis"],
                 "inventoryPolicy": var.get("inventoryPolicy") or "CONTINUE", "inventoryItem": item}
            mf = []
            if "Farbe" in namen and len(dict(optionen)["Farbe"]) > 1 and farbe_sauber(x["werte"][namen.index("Farbe")]):
                mf.append({"namespace": "mm-google-shopping", "key": "color", "type": "single_line_text_field",
                           "value": x["werte"][namen.index("Farbe")]})
            if "Grösse" in namen and GROESSE_OK.match(x["werte"][namen.index("Grösse")]):
                mf.append({"namespace": "mm-google-shopping", "key": "size", "type": "single_line_text_field",
                           "value": x["werte"][namen.index("Grösse")]})
            if mf:
                u["metafields"] = mf
            if x.get("media"):
                u["mediaId"] = x["media"]
            if x["streich"]:
                u["compareAtPrice"] = x["streich"]
            upd.append(u)
        r2 = gql('mutation($pid:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$pid,variants:$v){userErrors{message}}}',
                 {"pid": p["id"], "v": upd})["productVariantsBulkUpdate"]
        if r2["userErrors"]:
            return rueckbau(pl, f"Varianten-Update: {r2['userErrors']}")
        lv = gql('query($id:ID!){product(id:$id){variants(first:250){nodes{sku price compareAtPrice media(first:1){nodes{id}} '
                 'inventoryItem{unitCost{amount} measurement{weight{value}}}}}}}', {"id": p["id"]})["product"]["variants"]["nodes"]

        def geld(a):
            return f"{float(a):.2f}" if a not in (None, "") else None
        soll = {x["sku"]: (x["preis"], x.get("media"), x["ek"], x["streich"]) for x in plan}
        ist = {v["sku"]: (geld(v["price"]), (v["media"]["nodes"] or [{}])[0].get("id") if soll.get(v["sku"], (0, None))[1] else None,
                          geld(((v["inventoryItem"] or {}).get("unitCost") or {}).get("amount")) if soll.get(v["sku"], (0, 0, None, None))[2] else None,
                          geld(v["compareAtPrice"]) if soll.get(v["sku"], (0, 0, None, None))[3] else None) for v in lv}
        if ist != soll:
            abw = [k for k in soll if ist.get(k) != soll[k]][:3]
            return rueckbau(pl, f"Rücklesen weicht ab bei {abw} (soll {[soll[k] for k in abw]}, ist {[ist.get(k) for k in abw]})")
        if w.get("value") and any(not (((v["inventoryItem"] or {}).get("measurement") or {}).get("weight") or {}).get("value") for v in lv):
            return rueckbau(pl, "Varianten ohne Gewicht (Original hat eins) — Versandtarif wäre falsch")
        tag(p["id"], "auswahl-nachgeruestet")
        # Produktfarbe (z. B. aus dem Titel gesetzt) gilt bei mehreren Farben für keine Variante mehr → weg (erst setzen,
        # dann löschen: farbe_je_variante-Regel).
        ff = p.get("farbfeld")
        if ff and "Farbe" in namen and len(dict(optionen)["Farbe"]) > 1:
            gql('mutation($m:[MetafieldIdentifierInput!]!){metafieldsDelete(metafields:$m){userErrors{message}}}',
                {"m": [{"ownerId": p["id"], "namespace": "mm-google-shopping", "key": "color"}]})
    except Exception as e:
        return rueckbau(pl, f"Ausnahme beim Schreiben: {str(e)[:160]}")
    with open(LEDGER, "a") as fh:
        fh.write(f"{p['id'].split('/')[-1]}\t{'+'.join(f'{n}:{len(ws)}' for n, ws in optionen)}:{len(plan)}"
                 f"{'+ki' if pl.get('ki') else ''}\t{HEUTE}\t{p['handle']}\n")
    return None


def _gemerkt(datei, tage):
    """Handles aus einem «handle\tdatum\tgrund»-Ledger, die jünger als `tage` sind."""
    out = set()
    if not os.path.exists(datei):
        return out
    grenze = time.strftime("%Y-%m-%d", time.gmtime(time.time() - tage * 86400))
    for z in open(datei, encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) >= 2 and t[1] >= grenze:
            out.add(t[0])
    return out


def _merken(datei, handle, grund):
    if not SCHARF:                                # Trockenläufe merken nichts (sonst sperrt ein Test den echten Lauf)
        return
    with open(datei, "a", encoding="utf-8") as fh:
        sauber = re.sub(r"[\t\n]+", " ", str(grund))[:300]
        fh.write(f"{handle}\t{HEUTE}\t{sauber}\n")


def main():
    erledigt = {z.split("\t")[3].strip() for z in open(LEDGER) if z.count("\t") >= 3} if os.path.exists(LEDGER) else set()
    if not NUR:
        erledigt |= _gemerkt(MANUELL_LEDGER, MANUELL_TAGE) | _gemerkt(FEHLER_LEDGER, 30)
    rows = [json.loads(z) for z in open(MESSUNG)] if os.path.exists(MESSUNG) else []
    kand = [r for r in rows if (r.get("cj") or 0) > 1 and r["handle"] not in erledigt and (not NUR or r["handle"] == NUR)]
    # 08.10.2026: jüngste Messungen zuerst — deren CJ-Antwort liegt schon im Cache (auswahl_fehlt_messen schreibt ihn), die alten
    # Nagel-Zeilen vom 24.09. kosten je eine neue CJ-Anfrage. Doppelte Zeilen (Nachmessung) → nur die jüngste.
    kand = list({r["handle"]: r for r in kand}.values())[::-1]
    # 13.10.2026 Werbetest A: beworbene Produkte (dropship/_werbetest_sperre.txt) bis Testende nicht umbauen — ein Werbeklick macht
    # sie zur «besuchten Seite» und zöge sie sonst nach vorn (18K, Retro, Silberarmband). Kein MANUELL-Eintrag: nach dem Ende
    # kommen sie von selbst wieder dran.
    for r in [r for r in kand if werbetest_gesperrt(r.get("id")) or werbetest_gesperrt(r["handle"])]:
        print(f"  {WERBETEST_HINWEIS} {r['handle']}", flush=True)
    kand = [r for r in kand if not (werbetest_gesperrt(r.get("id")) or werbetest_gesperrt(r["handle"]))]
    # 09.10.2026: VORRANG=<Liste> (z. B. dropship/_klassen/auswahl-besuchte-seiten.txt, Sitzungen absteigend) → diese Produkte
    # zuerst, in Listenfolge; der Rest bleibt «jüngste Messung zuerst» (stabile Sortierung).
    if VORRANG and os.path.exists(VORRANG):
        rang = {z.split("\t")[0].strip(): i for i, z in enumerate(open(VORRANG, encoding="utf-8")) if z.strip()}
        kand.sort(key=lambda r: rang.get(r["id"], len(rang)))
    print(f"{len(kand)} Kandidaten aus {MESSUNG}{' [SCHARF]' if SCHARF else ' [DRY]'}", flush=True)
    ok, manuell, fehler, pause, versuche = [], [], [], "", 0
    for r in kand:
        if versuche >= CAP:
            break
        if ZEIT_S and time.time() - _START > ZEIT_S:
            print(f"Zeitbudget {ZEIT_S:.0f} s erreicht — Rest im nächsten Lauf", flush=True)
            break
        try:
            pl, grund = plane(r)
        except SystemExit as e:                  # CJ-Tagesbudget leer: Bericht trotzdem schreiben, dann aufhören
            pause = str(e); print(pause, flush=True); break
        except Exception as e:                   # Lesefehler bei EINEM Produkt: melden, weiter
            manuell.append((r, f"Lesefehler: {str(e)[:120]}")); continue
        if not pl:
            manuell.append((r, grund)); print(f"  ❔ {r['titel'][:55]} — {grund}", flush=True)
            if not VORUEBERGEHEND.search(grund or ""):
                _merken(MANUELL_LEDGER, r["handle"], grund)
            continue
        versuche += 1
        kopf = " × ".join(f"{n}({len(ws)})" for n, ws in pl["optionen"]) or "EU-SKU"
        zeile = f"{r['titel'][:50]} — {kopf}{' [KI]' if pl.get('ki') else ''}{' [' + pl['preis_hinweis'] + ']' if pl.get('preis_hinweis') else ''}: " + \
            " | ".join(f"{' / '.join(x['werte'])} {x.get('preis', '')}" for x in pl["plan"][:6]) + \
            (f" … (+{len(pl['plan']) - 6})" if len(pl["plan"]) > 6 else "")
        if not SCHARF:
            ok.append(r); print(f"  ▶ {zeile}", flush=True); continue
        try:
            f = schreibe(pl)
        except Exception as e:                   # vor productOptionsCreate (z. B. Stecker-Pfad): nichts halb
            f = f"Ausnahme: {str(e)[:160]}"
        if f:
            fehler.append((r, f)); print(f"  ⛔ {r['titel'][:50]} — {f}", flush=True)
            _merken(FEHLER_LEDGER, r["handle"], f)
            if len(fehler) >= MAX_FEHLER:
                pause = f"Abbruch nach {len(fehler)} Schreibfehler(n) — ein systematischer Fehler darf nicht alle Produkte anfassen"
                print(pause, flush=True); break
        else:
            ok.append(r); print(f"  ✅ {zeile}", flush=True)
    L = [f"# Auswahl nachrüsten — {'scharf' if SCHARF else 'Trockenlauf'} {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC", "",
         f"{'umgebaut' if SCHARF else 'automatisch möglich'}: {len(ok)} · MANUELL: {len(manuell)} · Fehler: {len(fehler)}"
         + (f" · ⚠️ abgebrochen: {pause}" if pause else ""), ""]
    if fehler:
        L += ["## Fehler (zuerst lesen)", ""] + [f"- {r['titel']} (`{r['handle']}`): {g}" for r, g in fehler] + [""]
    L += ["## MANUELL (Grund)", ""] + [f"- {r['titel']} (`{r['handle']}`): {g}" for r, g in manuell]
    open(BERICHT, "w").write("\n".join(L) + "\n")
    wort = "umgebaut" if SCHARF else "möglich"
    if pause:
        print(f"PAUSE {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: {pause} — bisher {len(ok)} {wort}, "
              f"{len(manuell)} manuell, {len(fehler)} Fehler → {BERICHT}")
        sys.exit(2)
    print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: {len(ok)} {wort}, "
          f"{len(manuell)} manuell, {len(fehler)} Fehler → {BERICHT}")


if __name__ == "__main__":
    main()
