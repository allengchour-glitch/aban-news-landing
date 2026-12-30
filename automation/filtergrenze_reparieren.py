#!/usr/bin/env python3
"""filtergrenze_reparieren.py — drei Hauptmenü-Kollektionen unter Shopifys Filtergrenze von 5'000 aktiven Produkten bringen (22.10.2026).

ANLASS (Sauber-Inventur, Spähtrupp «theme» T2; Betreiber-Screenshot «so viele Produkte — Filter?»): Shopify blendet ALLE Filter einer Kollektion aus, sobald sie
mehr als 5'000 Produkte hat (QUELLE help.shopify.com Search & Discovery; Kopf von filtergrenze_wache.py). GEMESSEN 22.10. (Admin-API productsCount, aktiv):
fur-ihn «Herren-Mode» 5'323 · schmuck-uhren 5'656 · wohnen-dekoration 5'307; die Seiten lieferten 0× `name=filter.*` im HTML. Am 04.10. war es schon einmal behoben
(4'293–4'772) — der Grind schob sie wieder darüber, und die Wache schrieb nur in ein /tmp-Log, das niemand las.

WEG (wie 04.10.): je Kollektion die Regel einer Unterkategorie streichen, die einen EIGENEN Menüpunkt hat — die Ware bleibt über das Kind erreichbar:
  fur-ihn            − TYPE Herrenschuhe            (Kind «Schuhe» = herren-schuhe, 1'918)           → ~3'400
  schmuck-uhren      − TYPE Uhren                   (Kind «Uhren» = uhren, 2'107 + 5 Unterpunkte)    → ~2'600
  wohnen-dekoration  ODER(wohnen, dekoration) → UND(wohnen, NICHT Aufbewahrung)  (Kind «Aufbewahrung» = aufbewahrung-sub, 2'472) → ~2'800
Reserve: nach dem Schnitt höchstens GRENZE − RESERVE_MIN = 4'000 Produkte (Wache meldet ab WARN 4'800 — die 800 dazwischen sind der Puffer für Neuimporte),
untere Schranke MIN_NACH = 500 (ein Schnitt darf eine Kollektion nie leerräumen).
Sicherung der alten Regeln: dropship/_filtergrenze_regeln_alt.json (Schlüssel «<handle>@<datum>»); Rückweg: --zurueck.

NACHSORGE (Prüfung 22.10.2026 — die erste Fassung schnitt, ohne zu fragen, ob die Ware danach noch irgendwo im Menü erreichbar ist): GEMESSEN fielen
221 Produkte vom Typ «Uhren» (192 mit Tag kategorie-uhr, 13 in KEINER Menü-Kollektion) aus dem Teilbaum «Schmuck & Uhren» (das Kind «Uhren» zählt nur Tag `uhren`)
und 9 Produkte vom Typ «Herrenschuhe» ohne die Tags schuhe+herren aus dem Teilbaum «Herren». Jetzt gilt: (1) `verwaist()` zählt live, wie viele aktive
Produkte der entfernten Regel in KEINER Kollektion des Menü-Teilbaums (ohne die Eltern-Kollektion selbst) mehr stehen; > 0 → der Schnitt wird NICHT geschrieben
(fail-closed, auch wenn das Menü nicht lesbar ist); (2) `KIND_ERWEITERN` ergänzt dem Kind die Typ-Regel als ODER (idempotent, vor dem Schnitt); (3) `TAGS_AUS_TYP`
trägt fehlende Schlagwörter nach (nicht für Werbetest-gesperrte Produkte); die Wache meldet verbleibende Waisen täglich.

HUB «Elektronik & Technik» (08.12.2026, Plan dropship/elektronik-hub-0812/c_plan.md, Ausführung d_ausfuehrung.md): `elektronik-technik` stand mit 4'644 sichtbaren Produkten
(+~11 je Stunde) vor der Grenze. Im ODER-Modus (13× «Tag gleich», `elektronik` allein 4'443 Mitglieder) gibt es nur den Weg über das Streichen von `elektronik` (966 Waisen) →
UND-Umbau: Tag `elektronik` UND NICHT die Familie «Smartwatches & Wearables» (5 Titel-, 6 Tag-Bedingungen, je gespiegelt aus der Regel eines Kind-Menüpunkts → jedes
ausgeklammerte Produkt steht im Kind), dazu das Vorarbeit-Tag `elektronik` an EINEM Produkt (einzige Waise der UND-Basis). → 3'425 sichtbar, 0 Waisen. Der Hub steht NICHT in
kategorie_rein_2.CFG (kein Tages-Schreiber); die Regel schreibt NUR dieses Werkzeug (`NUR=elektronik-technik`). Zusatz-Tore für den Hub (fail-closed): Schätzung aus dem Export
MIT Titel-Auswertung in ERWARTET_SPANNE, Vorarbeit-Tag gesetzt und zurückgelesen, `hub_waisen()` = 0, Warten auf die Neuberechnung bis der Zähler in der Spanne liegt UND stabil ist.
Rückweg: `SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck elektronik-technik` (Sicherung «elektronik-technik@<UTC>» = die 13 ODER-Regeln) — nie ohne Handle.

  python3 automation/filtergrenze_reparieren.py                 # trocken: Plan + Schätzung aus dem Export (Pfad: EXPORT=…, Vorgabe /tmp/export.jsonl)
  SCHARF=1 python3 automation/filtergrenze_reparieren.py        # schreibt, liest zurück, wartet auf die Neuberechnung
  NUR=elektronik-technik …                                     # nur diese Handles schneiden (Komma getrennt); überspringt Kind-Erweiterung und Typ-Korrektur
  python3 automation/filtergrenze_reparieren.py --zurueck <handle> [<handle> …]   # trocken: zeigt die jüngste Sicherung je genanntem Handle
  SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck <handle> …     # stellt sie wieder her (ohne Handle: Abbruch; --alle = jede Kollektion im PLAN)
  python3 automation/filtergrenze_reparieren.py --selbsttest
"""
import copy
import datetime as dt
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "_filtergrenze_regeln_alt.json")
SCHARF = os.environ.get("SCHARF") == "1"
# NUR=<handle>[,<handle>] — nur diese PLAN-Einträge schneiden; dann entfallen auch Kind-Erweiterung (KIND_ERWEITERN) und Typ-Korrektur (Hub-Schnitt 08.12.2026: nichts anderes anfassen)
NUR = {h.strip() for h in os.environ.get("NUR", "").split(",") if h.strip()}
# Warteschleife nach dem Schreiben (Neuberechnung bei Shopify): Runden × Sekunden (Vorgabe 48 × 15 s = 12 min); STABIL = so viele gleiche Messungen hintereinander
WARTE_RUNDEN = int(os.environ.get("WARTE_RUNDEN", "48"))
WARTE_SEKUNDEN = int(os.environ.get("WARTE_SEKUNDEN", "15"))
STABIL = 3
GRENZE = 5000
RESERVE_MIN = 1000   # nach dem Schnitt mindestens so weit unter der Grenze

# 08.12.2026 Hub «Elektronik & Technik»: Regel schreibt NUR dieses Werkzeug; NICHT in kategorie_rein_2.CFG aufnehmen (ein CFG-Eintrag machte den Tageslauf zum Schreiber
# und überschriebe den Schnitt binnen 24 h — Lehre sub-baby-kids 01.12.). Plan: dropship/elektronik-hub-0812/c_plan.md (§4.1), Zahlen: 4'644 → 3'425 sichtbar, Waisen 0.
HUB = "elektronik-technik"
HUB_REGELN = [
    ("TAG", "EQUALS", "elektronik"),
    ("TITLE", "NOT_CONTAINS", "smartwatch"),
    ("TITLE", "NOT_CONTAINS", "fitness-tracker"),
    ("TITLE", "NOT_CONTAINS", "fitnessarmband"),
    ("TITLE", "NOT_CONTAINS", "fitnessuhr"),
    ("TITLE", "NOT_CONTAINS", "smart-band"),
    ("TAG", "NOT_EQUALS", "such-smartband"),
    ("TAG", "NOT_EQUALS", "sort-smartwatches"),
    ("TAG", "NOT_EQUALS", "sort-fitness-tracker-smartbands"),
    ("TAG", "NOT_EQUALS", "sort-uhrenarmbaender-smartwatch"),
    ("TAG", "NOT_EQUALS", "sort-smartwatch-zubehoer"),
    ("TAG", "NOT_EQUALS", "sort-smartebrillen"),
]
# NICHT-Bedingung des Hubs → (Kind-Kollektion, positive Regel des Kindes): jedes ausgeklammerte Produkt erfüllt per Konstruktion die Regel eines Kindes → keine Waisen.
# Die Wache (filtergrenze_wache.py) prüft täglich, dass das Kind noch existiert, eine Smart-Kollektion ist und diese positive Regel trägt.
HUB_SPIEGEL = {
    ("TITLE", "NOT_CONTAINS", "smartwatch"): ("smartwatches-wearables", ("TITLE", "CONTAINS", "smartwatch")),
    ("TITLE", "NOT_CONTAINS", "fitness-tracker"): ("smartwatches-wearables", ("TITLE", "CONTAINS", "fitness-tracker")),
    ("TITLE", "NOT_CONTAINS", "fitnessarmband"): ("smartwatches-wearables", ("TITLE", "CONTAINS", "fitnessarmband")),
    ("TITLE", "NOT_CONTAINS", "fitnessuhr"): ("smartwatches-wearables", ("TITLE", "CONTAINS", "fitnessuhr")),
    ("TITLE", "NOT_CONTAINS", "smart-band"): ("smartwatches-wearables", ("TITLE", "CONTAINS", "smart-band")),
    ("TAG", "NOT_EQUALS", "such-smartband"): ("smartwatches-wearables", ("TAG", "EQUALS", "such-smartband")),
    ("TAG", "NOT_EQUALS", "sort-smartwatches"): ("smartwatches", ("TAG", "EQUALS", "sort-smartwatches")),
    ("TAG", "NOT_EQUALS", "sort-fitness-tracker-smartbands"): ("fitness-tracker-smartbands", ("TAG", "EQUALS", "sort-fitness-tracker-smartbands")),
    ("TAG", "NOT_EQUALS", "sort-uhrenarmbaender-smartwatch"): ("uhrenarmbaender-smartwatch", ("TAG", "EQUALS", "sort-uhrenarmbaender-smartwatch")),
    ("TAG", "NOT_EQUALS", "sort-smartwatch-zubehoer"): ("smartwatch-zubehoer", ("TAG", "EQUALS", "sort-smartwatch-zubehoer")),
    ("TAG", "NOT_EQUALS", "sort-smartebrillen"): ("smarte-brillen-ki", ("TAG", "EQUALS", "sort-smartebrillen")),
}
# Vorarbeit: Produkt-ID → Tags, die VOR dem Schnitt gesetzt werden (idempotent, mit Rücklesen). «Smarter Rolladenmotor mit Zigbee» steht nur über sort-smart-home-geraete im
# ODER-Hub und in KEINEM Kind; mit dem Tag `elektronik` bleibt es im UND-Hub (c_plan.md §4.2: einzige Waise der UND-Basis).
VORARBEIT_TAGS = {HUB: [("gid://shopify/Product/15523186475393", "elektronik")]}
# Erwartete Spanne des Admin-Zählers (aktiv) NACH dem Schnitt (Plan: 3'425); ausserhalb → nicht schreiben (Schätzung) bzw. Rückweg (Messung nach der Neuberechnung)
ERWARTET_SPANNE = {HUB: (3300, 3700)}
SHOPIFY_MAX_BEDINGUNGEN = 60   # je Regelsatz (Shopify-Doku «Use the new collections model»); Hub 12, Leiter Stufe 5: 47

# Plan: Handle → ("entfernen", (column, condition)) | ("und", [Regeln]) ; erwartet = Schätzung (nur Anzeige)
PLAN = {
    "fur-ihn": ("entfernen", ("TYPE", "Herrenschuhe")),
    "schmuck-uhren": ("entfernen", ("TYPE", "Uhren")),
    "wohnen-dekoration": ("und", [("TAG", "EQUALS", "wohnen"), ("TAG", "NOT_EQUALS", "Aufbewahrung")]),
    HUB: ("und", HUB_REGELN),
    # 30.12.2026: 5'053 aktive (+27/Tag seit dem Schnitt vom 01.12.) → alle Filter weg. Im Winter fehlen auf der Sammelseite die Sandalen (Titel «…sandal…», 1'758); sie stehen weiter in
    # damen-schuhe / herren-schuhe und in den Sandalen-Kindern des Menüs. Wechsel Anfang März (termine.json «schuhe-saison»): Sandalen zurück, dafür Stiefel, Winter-, Arbeits- und Wanderschuhe heraus.
    "schuhe": ("und", [("TAG", "EQUALS", "schuhe"), ("TYPE", "NOT_EQUALS", "Kinderschuhe"), ("TYPE", "NOT_EQUALS", "Sportschuhe"), ("TITLE", "NOT_CONTAINS", "sandal")]),
}
# 01.12.2026 (Gesamtputz, von Hand mit denselben Hilfsfunktionen — `sichern`/`schreiben`/`gleich`): «schuhe» stand mit 4'901 aktiven Produkten über der Warnschwelle
# (4'795 am 23.10., +10/Tag). Regelsatz UND[Tag schuhe, Typ ≠ Kinderschuhe] bekam die dritte Regel «Typ ≠ Sportschuhe» → 4'266 aktiv. Die 635 Sportschuhe-Produkte
# bleiben im Kind «sneaker-sportschuhe» (Regel Tag sneaker ODER sportschuhe, 635 aktiv, 0 Waisen gegengeprüft) und in den Damen-/Herren-Sport-Kindern. Rückweg:
# Regelsatz «schuhe@2026-12-01…» aus dropship/_filtergrenze_regeln_alt.json zurückschreiben (`--zurueck` kennt «schuhe» nicht, es ist nicht im PLAN).
# 01.12.2026 (zweite Lehre desselben Abends): «sub-baby-kids» (Kinder & Baby, 4'448, +~30/Tag) steht BEWUSST nicht im PLAN. Seine Regel schreibt der Tageslauf
# `kategorie_rein_2.py` (CFG, im Aufseher scharf, alle 24 h) bei jedem Lauf auf `koll_regeln(c)` zurück — ein Schnitt von Hand würde binnen eines Tages überschrieben
# (und `kategorie_rein_2` hört selbst ab 4'800 Mitgliedern auf zu taggen). Der Schnitt steht dort: CFG["sub-baby-kids"]["ohne_tags"] = ("kinderschuhe",) → UND-Regel
# «Tag kat-kinder-baby, Tag nicht kinderschuhe» (~3'000). VOR jedem Schnitt an einer Kollektion zuerst `grep -n "<handle>" automation/kategorie_rein*.py`: wer schreibt die Regel?
MIN_NACH = 500
# Kind-Kollektion → Regel, die als ODER ergänzt wird, damit der geschnittene Typ im Teilbaum erreichbar bleibt (Eltern-Handle nur zur Doku)
KIND_ERWEITERN = {"uhren": ("TYPE", "EQUALS", "Uhren")}
# Produkttyp → Schlagwörter, die ein Produkt dieses Typs tragen muss, um in der Kind-Kollektion zu stehen (herren-schuhe = Tag schuhe UND herren)
TAGS_AUS_TYP = {"Herrenschuhe": ["herren", "herrenschuhe", "schuhe"]}
# Fremdartiges im Typ «Uhren» (gemessen 22.10.): richtigen Typ setzen, nur wenn der Typ jetzt noch «Uhren» ist
TYP_KORREKTUR = {"bluetooth-mp3-player-mit-touchscreen-623500": "Elektronik", "smart-led-schranklicht-mit-uhr-und-sensor-254144": "Beleuchtung"}


def entferne_regel(regelsatz, column, condition):
    """Rein: neue Kopie des Regelsatzes ohne die Regel (column, condition). Nur bei ODER-Satz (appliedDisjunctively) sinnvoll; sonst unverändert + Fehler.
    → (neuer_satz, anzahl_entfernt). Entfernt nie die letzte Regel."""
    neu = copy.deepcopy(regelsatz)
    if not neu.get("appliedDisjunctively"):
        return neu, 0
    vorher = len(neu["rules"])
    rest = [r for r in neu["rules"] if not (r["column"] == column and r["condition"].lower() == condition.lower())]
    if not rest:
        return neu, 0
    neu["rules"] = rest
    return neu, vorher - len(rest)


def und_satz(regeln):
    """Rein: UND-Regelsatz aus (column, relation, condition)-Tripeln."""
    return {"appliedDisjunctively": False, "rules": [{"column": c, "relation": r, "condition": k} for c, r, k in regeln]}


EXPORT_PFAD = os.environ.get("EXPORT") or "/tmp/export.jsonl"


def trifft_regel(r, tags, typ, titel):
    """Rein: erfüllt ein Produkt die Regel r? tags = Menge kleingeschriebener Tags, typ = Produkttyp klein, titel = Titel klein oder None (unbekannt).
    Shopify-Semantik (an allen 94 Zählern des Teilbaums geeicht, c_plan.md): Tag/Typ/Titel ohne Gross/Klein, Titel «enthält» = Teilstring, «gleich» = ganzer Titel.
    None = die Regel ist nicht auswertbar (Spalte unbekannt oder Titel fehlt)."""
    c = r["condition"].lower()
    if r["column"] == "TAG":
        ist = c in tags
    elif r["column"] == "TYPE":
        ist = typ == c
    elif r["column"] == "TITLE":
        if titel is None:
            return None
        ist = (titel == c) if r["relation"] in ("EQUALS", "NOT_EQUALS") else (c in titel)
    else:
        return None
    if r["relation"] in ("EQUALS", "CONTAINS"):
        return ist
    if r["relation"] in ("NOT_EQUALS", "NOT_CONTAINS"):
        return not ist
    return None


def regel_erfuellt(satz, tags, typ, titel):
    """Rein: True/False, oder None, wenn irgendeine Regel des Satzes nicht auswertbar ist (nie raten)."""
    t = [trifft_regel(r, tags, typ, titel) for r in satz["rules"]]
    if None in t:
        return None
    return any(t) if satz.get("appliedDisjunctively") else all(t)


def lade_export(pfad):
    """Produktliste aus dem Export oder None. Zwei Formate: ein JSON-Objekt {produkte:[…]} (dropship/elektronik-hub-0812/a_export.py, automation/katalog_bulk.mjs) oder
    JSON-Zeilen (ein Produkt je Zeile, alte Fassung). Unlesbar oder leer → None (die Schätzung wird dann «?» und der Hub wird NICHT geschrieben)."""
    try:
        with open(pfad, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return None
    try:
        d = json.loads(text)
        if isinstance(d, dict) and isinstance(d.get("produkte"), list):
            return d["produkte"] or None
        if isinstance(d, list):
            return d or None
    except ValueError:
        pass
    out = []
    for z in text.splitlines():
        try:
            p = json.loads(z)
        except ValueError:
            continue
        if isinstance(p, dict):
            out.append(p)
    return out or None


def zaehle_produkte(produkte, satz):
    """Rein: Anzahl der AKTIVEN Produkte, die der Regelsatz trifft (wie der Admin-Zähler «status:active»). Nicht auswertbar (z. B. Titel fehlt im Export) → None."""
    n = 0
    for p in produkte:
        if p.get("status") != "ACTIVE":
            continue
        titel = p["title"].lower() if isinstance(p.get("title"), str) else None
        ok = regel_erfuellt(satz, {t.lower() for t in p.get("tags") or []}, (p.get("productType") or "").lower(), titel)
        if ok is None:
            return None
        n += 1 if ok else 0
    return n


def zaehle_export(satz, pfad=None):
    """Schätzung: aktive Produkte aus dem Export (Tags/Typ/Titel), die der Regelsatz träfe. Pfad: Umgebungsvariable EXPORT (Vorgabe /tmp/export.jsonl). Unlesbar → None."""
    produkte = lade_export(pfad or EXPORT_PFAD)
    return None if produkte is None else zaehle_produkte(produkte, satz)


import re as _re


def sammle_handles(items):
    """Rein: Kollektions-Handles aller Menüpunkte (verschachtelt) — in Reihenfolge, ohne Doppelte."""
    out = []
    for i in items or []:
        m = _re.search(r"/collections/([^/?#]+)", i.get("url") or "")
        if m:
            out.append(m.group(1))
        out += sammle_handles(i.get("items"))
    return list(dict.fromkeys(out))


def teilbaum(items, handle):
    """Rein: Handles im Menü-Teilbaum aller Punkte, deren URL auf /collections/<handle> zeigt (Punkt selbst eingeschlossen). Nicht im Menü → []."""
    out = []
    for i in items or []:
        m = _re.search(r"/collections/([^/?#]+)", i.get("url") or "")
        if m and m.group(1) == handle:
            out += sammle_handles([i])
        else:
            out += teilbaum(i.get("items"), handle)
    return list(dict.fromkeys(out))


def waisen_abfrage(regel, ids):
    """Rein: Shopify-Suchtext «aktive Produkte der Regel, die in KEINER der Kollektionen ids stehen». regel = (column, condition)."""
    col, cond = regel
    if '"' in cond:
        raise ValueError("Anführungszeichen in der Bedingung")
    feld = {"TYPE": "product_type", "TAG": "tag"}[col]
    return '%s:"%s" status:active %s' % (feld, cond, " ".join("-collection_id:" + i for i in ids))


def fuege_regel_hinzu(satz, column, relation, condition):
    """Rein: (neuer Satz, geändert). Ergänzt die Regel als ODER. Erlaubt nur bei ODER-Satz oder Satz mit genau EINER Regel (dann ist UND = ODER);
    ein UND-Satz mit mehreren Regeln wird nie angefasst (Ergänzen würde ihn verschieben)."""
    neu = copy.deepcopy(satz)
    if not neu.get("appliedDisjunctively") and len(neu["rules"]) != 1:
        return neu, False
    if any(r["column"] == column and r["relation"] == relation and r["condition"].lower() == condition.lower() for r in neu["rules"]):
        return neu, False
    neu["appliedDisjunctively"] = True
    neu["rules"].append({"column": column, "relation": relation, "condition": condition})
    return neu, True


def menue_items(gql):
    for m in gql("{menus(first:30){nodes{handle items{url items{url items{url items{url}}}}}}}")["menus"]["nodes"]:
        if m["handle"] == "main-menu":
            return m["items"]
    return None


def verwaist(gql, handle, regel, items=None):
    """Live: (Anzahl, Abfrage) — aktive Produkte der Regel in KEINER Kollektion des Menü-Teilbaums von `handle` (ohne `handle` selbst, das nach dem Schnitt die Regel nicht mehr trägt).
    None, wenn Menü oder Teilbaum nicht lesbar (fail-closed: der Aufrufer schneidet dann nicht)."""
    items = items if items is not None else menue_items(gql)
    if not items:
        return None
    kinder = [h for h in teilbaum(items, handle) if h != handle]
    if not kinder:
        return None
    ids = []
    for h in kinder:
        c = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id}}', {"h": h})["collectionByIdentifier"]
        if c:
            ids.append(c["id"].split("/")[-1])
    if not ids:
        return None
    q = waisen_abfrage(regel, ids)
    return gql('query($q:String!){productsCount(query:$q,limit:null){count}}', {"q": q})["productsCount"]["count"], q


def ausserhalb_regel(produkte, satz, vorarbeit=None):
    """Rein: die Produkte, die der Regelsatz NICHT trifft (= fielen aus der Kollektion). produkte = [{id, title, productType, tags}].
    vorarbeit = {Produkt-ID: [Tag, …]} → so tun, als trügen sie diese Tags schon (Trockenlauf vor der Vorarbeit). Nicht auswertbar zählt als «fällt» (nie still durchlassen)."""
    out = []
    for p in produkte:
        tags = {t.lower() for t in p.get("tags") or []}
        tags |= {t.lower() for t in (vorarbeit or {}).get(p.get("id"), [])}
        titel = p["title"].lower() if isinstance(p.get("title"), str) else None
        if not regel_erfuellt(satz, tags, (p.get("productType") or "").lower(), titel):
            out.append(p)
    return out


_KOLL_IDS = {}   # Handle → numerische ID (nur Treffer); der gemeinsame gql-Helfer braucht gedrosselt ~8 s je Aufruf, die IDs ändern sich im Lauf nicht


def kollektions_ids(gql, handles, chunk=25):
    """Live: {handle: numerische Kollektions-ID} der vorhandenen Kollektionen (fehlende stehen nicht im Ergebnis). Je Abfrage `chunk` Handles (aliasiert, Handles als Variablen —
    der Hub-Teilbaum hat 93 Kinder; 93 Einzelabfragen brauchten über eine Minute je Waisen-Prüfung)."""
    hs = list(dict.fromkeys(handles))
    out = {h: _KOLL_IDS[h] for h in hs if h in _KOLL_IDS}
    hs = [h for h in hs if h not in out]
    for i in range(0, len(hs), chunk):
        teil = hs[i:i + chunk]
        q = "query(" + ",".join("$h%d:String!" % j for j in range(len(teil))) + "){" + " ".join(
            "a%d: collectionByIdentifier(identifier:{handle:$h%d}){id}" % (j, j) for j in range(len(teil))) + "}"
        d = gql(q, {"h%d" % j: h for j, h in enumerate(teil)})
        for j, h in enumerate(teil):
            if d.get("a%d" % j):
                out[h] = _KOLL_IDS[h] = d["a%d" % j]["id"].split("/")[-1]
    return out


def ohne_kind(gql, handle, items=None, limit=4000):
    """Live: die aktiven Produkte von `handle`, die in KEINER Kollektion des Menü-Teilbaums (ohne `handle`) stehen, als [{id, title, productType, tags}].
    None = nicht prüfbar (Menü/Teilbaum/Kollektion unlesbar, mehr als `limit` Produkte) → der Aufrufer schreibt nichts (fail-closed)."""
    items = items if items is not None else menue_items(gql)
    if not items:
        return None
    kinder = [h for h in teilbaum(items, handle) if h != handle]
    if not kinder:
        return None
    gefunden = kollektions_ids(gql, [handle] + kinder)
    if handle not in gefunden:
        return None
    ids = [gefunden[h] for h in kinder if h in gefunden]
    if not ids:
        return None
    q = "collection_id:%s status:active %s" % (gefunden[handle], " ".join("-collection_id:" + i for i in ids))
    produkte, cur = [], None
    while True:
        d = gql('query($q:String!,$c:String){products(first:250,query:$q,after:$c){pageInfo{hasNextPage endCursor} nodes{id title productType tags}}}',
                {"q": q, "c": cur})["products"]
        produkte += d["nodes"]
        if len(produkte) > limit:
            return None
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return produkte


def hub_waisen(gql, handle, satz, items=None, vorarbeit=None, limit=4000, produkte=None):
    """Live: (Anzahl, Beispiele, ohne_kind) für einen UND-Umbau — aktive Produkte von `handle`, die in KEINER Kollektion des Menü-Teilbaums stehen (ohne `handle`) UND die
    der neue Regelsatz nicht trifft = würden mit dem Schnitt unauffindbar. Ersatz für verwaist(), das nur eine Regel (column, condition) per Suche prüft: die Admin-Suche
    kombiniert `tag:` nicht mit `collection_id:` (Befund 08.12., A/B) — hier wird die Regel clientseitig auf die Produkte ohne Kind angewandt (id, title, productType, tags).
    `produkte` = schon geholte ohne_kind()-Liste (spart die Abfragen). None = nicht prüfbar (fail-closed)."""
    if produkte is None:
        produkte = ohne_kind(gql, handle, items, limit)
    if produkte is None:
        return None
    w = ausserhalb_regel(produkte, satz, vorarbeit)
    return len(w), ["%s (%s)" % (p["title"][:50], p["id"].split("/")[-1]) for p in w[:5]], len(produkte)


def vorarbeit_fehlt(gql, handle):
    """Live: die Vorarbeit-Tags (Produkt-ID, Tag) aus VORARBEIT_TAGS[handle], die am Produkt noch FEHLEN. Produkt nicht lesbar → None (fail-closed)."""
    fehlt = []
    for pid, tag in VORARBEIT_TAGS.get(handle, []):
        p = gql('query($i:ID!){node(id:$i){... on Product{id tags}}}', {"i": pid})["node"]
        if not p:
            return None
        if tag.lower() not in [t.lower() for t in p["tags"]]:
            fehlt.append((pid, tag))
    return fehlt


def vorarbeit_setzen(gql, fehlt):
    """Live: setzt die fehlenden Tags (nur ergänzen, tagsAdd) und liest jedes Produkt danach SEPARAT zurück. → Anzahl Fehler."""
    fehler = 0
    for pid, tag in fehlt:
        r = gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){node{id} userErrors{message}}}', {"id": pid, "t": [tag]})["tagsAdd"]
        p = gql('query($i:ID!){node(id:$i){... on Product{tags}}}', {"i": pid})["node"]
        if r["userErrors"] or not p or tag.lower() not in [t.lower() for t in p["tags"]]:
            fehler += 1
    return fehler


def in_spanne(verlauf, lo, hi, stabil=2):
    """Rein: True, wenn die letzten `stabil` Messungen gleich sind und in [lo; hi] liegen. ANLASS: die alte Bedingung der Warteschleife («Zähler ≤ GRENZE − 100») war für den
    Hub wirkungslos — er stand vor dem Schnitt mit 4'644 schon darunter, die Schleife brach sofort ab, bevor Shopify neu gerechnet hatte («4644 → 4644»)."""
    if stabil < 1 or len(verlauf) < stabil:
        return False
    letzte = verlauf[-stabil:]
    return len(set(letzte)) == 1 and lo <= letzte[-1] <= hi


def waehle_sicherungen(alt, handles=None, erlaubt=None):
    """Rein: {handle: (zeit, satz)} — die jüngste Sicherung je Handle aus dropship/_filtergrenze_regeln_alt.json (Schlüssel «<handle>@<UTC>»).
    handles = nur diese (None = alle), erlaubt = nur Handles dieser Menge (None = alle)."""
    juengste = {}
    for k, v in alt.items():
        if "@" not in k:
            continue
        h, t = k.split("@", 1)
        if handles is not None and h not in handles:
            continue
        if erlaubt is not None and h not in erlaubt:
            continue
        if h not in juengste or t > juengste[h][0]:
            juengste[h] = (t, v)
    return juengste


def lesen(gql, handle):
    c = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id title ruleSet{appliedDisjunctively rules{column relation condition}}}}',
            {"h": handle})["collectionByIdentifier"]
    if not c or not c.get("ruleSet"):
        return None
    n = gql('query($q:String!){productsCount(query:$q,limit:null){count}}',
            {"q": "collection_id:%s status:active" % c["id"].split("/")[-1]})["productsCount"]["count"]
    return c["id"], c["title"], c["ruleSet"], n


def schreiben(gql, cid, satz):
    r = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{ruleSet{appliedDisjunctively rules{column relation condition}}} userErrors{message}}}',
            {"i": {"id": cid, "ruleSet": satz}})["collectionUpdate"]
    return r["userErrors"], (r["collection"] or {}).get("ruleSet")


def gleich(a, b):
    f = lambda s: (bool(s["appliedDisjunctively"]), sorted((r["column"], r["relation"], r["condition"].lower()) for r in s["rules"]))
    return f(a) == f(b)


def sichern(handle, satz):
    """Alte Regeln sichern. Eine UNLESBARE Sicherungsdatei wird nie durch eine leere ersetzt (sonst wäre die ganze Rückweg-Historie weg) → RuntimeError."""
    try:
        alt = json.load(open(SICHERUNG, encoding="utf-8"))
    except FileNotFoundError:
        alt = {}
    except (OSError, ValueError) as e:
        raise RuntimeError("Sicherungsdatei unlesbar, nicht überschrieben: %s" % e) from e
    alt[f"{handle}@{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M}"] = satz
    tmp = SICHERUNG + ".tmp"
    json.dump(alt, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, SICHERUNG)


def sperre_ids():
    try:
        import werbetest_sperre
        return {str(i) for i in werbetest_sperre.gesperrte_ids()}
    except Exception:
        return None   # unbekannt → Aufrufer schreibt nichts an Produkten


def waisen_produkte(gql, abfrage, limit=250):
    out, cur = [], None
    while len(out) < limit:
        d = gql('query($q:String!,$c:String){products(first:100,query:$q,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle productType tags}}}',
                {"q": abfrage, "c": cur})["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out[:limit]


def etiketten_nachtragen(gql, produkte, typ, sperre):
    """Trägt fehlende Schlagwörter (TAGS_AUS_TYP[typ]) nach. Gibt (geschrieben, übersprungen_gesperrt, fehler) zurück. Sperre unbekannt → nichts schreiben."""
    soll = TAGS_AUS_TYP.get(typ)
    if not soll or sperre is None:
        return 0, 0, (0 if not soll else len(produkte))
    ok = gesperrt = fehler = 0
    for p in produkte:
        if p["productType"] != typ:
            continue
        if p["id"].split("/")[-1] in sperre:
            gesperrt += 1
            continue
        fehlt = [t for t in soll if t not in p["tags"]]
        if not fehlt:
            continue
        r = gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){node{... on Product{tags}} userErrors{message}}}', {"id": p["id"], "t": fehlt})["tagsAdd"]
        if r["userErrors"] or not all(t in (r["node"] or {}).get("tags", []) for t in fehlt):
            fehler += 1
        else:
            ok += 1
    return ok, gesperrt, fehler


def typ_korrigieren(gql, sperre):
    """TYP_KORREKTUR: nur wenn der Typ jetzt noch «Uhren» ist und das Produkt nicht Werbetest-gesperrt ist. → (geändert, fehler)"""
    ok = fehler = 0
    for h, neu in TYP_KORREKTUR.items():
        p = gql('query($h:String!){productByHandle(handle:$h){id productType}}', {"h": h})["productByHandle"]
        if not p or p["productType"] != "Uhren":
            continue
        if sperre is None or p["id"].split("/")[-1] in sperre:
            continue
        r = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{productType} userErrors{message}}}', {"p": {"id": p["id"], "productType": neu}})["productUpdate"]
        if r["userErrors"] or (r["product"] or {}).get("productType") != neu:
            fehler += 1
        else:
            ok += 1
    return ok, fehler


def hauptlauf():
    from kaufwille_zeile import gql
    if NUR - set(PLAN):
        print(f"NUR nennt Handles, die nicht im PLAN stehen: {sorted(NUR - set(PLAN))} (PLAN: {', '.join(PLAN)}) → nichts getan")
        return 2
    fehler = 0
    items = menue_items(gql)
    sperre = sperre_ids()
    geschrieben = False
    # 1) Kinder erweitern (idempotent) — VOR jedem Schnitt, damit die geschnittene Ware erreichbar bleibt
    for h, (col, rel, cond) in ({} if NUR else KIND_ERWEITERN).items():   # mit NUR=<handle> entfällt die Kind-Erweiterung
        st = lesen(gql, h)
        if not st:
            print(f"{h}: Kollektion/Regelsatz nicht lesbar → Erweiterung übersprungen")
            fehler += 1
            continue
        cid, titel, satz, n = st
        neu, geaendert = fuege_regel_hinzu(satz, col, rel, cond)
        if not geaendert:
            print(f"= {h} «{titel}» {n}: Regel {col} {cond} schon enthalten (oder Satz nicht erweiterbar)")
            continue
        schaetz = zaehle_export(neu)
        print(f"{'→' if SCHARF else '[TROCKEN]'} {h} «{titel}»: jetzt {n} aktiv, Schätzung mit Regel {col} {cond}: {schaetz if schaetz is not None else '?'} (ODER-Erweiterung)")
        if schaetz is not None and schaetz > GRENZE - RESERVE_MIN:
            print(f"   ⛔ Schätzung {schaetz} lässt weniger als {RESERVE_MIN} Reserve → nicht geschrieben")
            fehler += 1
            continue
        if not SCHARF:
            continue
        try:
            sichern(h, satz)
        except RuntimeError as e:
            print(f"   ⛔ {e}")
            fehler += 1
            continue
        err, zurueck_ = schreiben(gql, cid, neu)
        if err or not zurueck_ or not gleich(zurueck_, neu):
            print(f"   ⚠️ Schreiben/Rücklesen abweichend: {err or zurueck_}")
            fehler += 1
        else:
            geschrieben = True
    # 2) Fremde Typen und fehlende Schlagwörter (mit NUR=<handle> entfällt auch das)
    if SCHARF and not NUR:
        k, f = typ_korrigieren(gql, sperre)
        if k or f:
            print(f"   Produkttyp korrigiert: {k}, Fehler {f}")
            fehler += f
    # 3) Schnitte, nur wenn nichts verwaist
    for handle, (art, arg) in PLAN.items():
        if NUR and handle not in NUR:
            continue
        st = lesen(gql, handle)
        if not st:
            print(f"{handle}: Kollektion/Regelsatz nicht lesbar → übersprungen")
            fehler += 1
            continue
        cid, titel, satz, n = st
        if art == "entfernen":
            neu, k = entferne_regel(satz, *arg)
            noetig = k > 0
        else:
            neu = und_satz(arg)
            noetig = not gleich(neu, satz)
        wais = None
        if art == "entfernen":
            wais = verwaist(gql, handle, arg, items)
            if wais and wais[0] > 0 and arg[0] == "TYPE" and arg[1] in TAGS_AUS_TYP and SCHARF:
                prod = waisen_produkte(gql, wais[1])
                ok, gesp, err_ = etiketten_nachtragen(gql, prod, arg[1], sperre)
                print(f"   {handle}: {len(prod)} Waisen vom Typ {arg[1]} — Schlagwörter nachgetragen {ok}, Werbetest-gesperrt {gesp}, Fehler {err_}")
                fehler += err_
                geschrieben = geschrieben or ok > 0
            if (geschrieben or (wais and wais[0] > 0 and SCHARF)) and wais is not None:
                for _ in range(48 if geschrieben else 0):   # Neuberechnung der Kind-Kollektionen abwarten (bis 12 min)
                    if wais[0] == 0:
                        break
                    time.sleep(15)
                    wais = verwaist(gql, handle, arg, items)
        if not noetig:
            msg = "Regel nicht (mehr) vorhanden" if art == "entfernen" else "Regeln schon wie geplant"
            if art == "entfernen":
                if wais is None:
                    msg += "; Erreichbarkeit NICHT prüfbar (Menü/Teilbaum unlesbar)"
                    fehler += 1
                elif wais[0] > 0:
                    msg += f"; ⚠️ {wais[0]} aktive Produkte der Regel {arg} stehen in KEINER Kollektion des Teilbaums mehr (Abfrage: {wais[1]})"
                    fehler += 1
                else:
                    msg += "; Erreichbarkeit ok (0 Waisen)"
            print(f"= {handle} «{titel}» {n}: {msg}")
            continue
        if n <= GRENZE - RESERVE_MIN:
            print(f"= {handle} «{titel}» {n}: schon {GRENZE - n} unter der Grenze → nichts zu tun")
            continue
        schaetz = zaehle_export(neu)
        print(f"{'→' if SCHARF else '[TROCKEN]'} {handle} «{titel}»: jetzt {n} aktiv, Schätzung nach Schnitt {schaetz if schaetz is not None else '?'}; "
              f"Regeln {len(satz['rules'])} → {len(neu['rules'])}{' (UND)' if not neu['appliedDisjunctively'] else ''}")
        if art == "entfernen" and (wais is None or wais[0] > 0):
            print("   ⛔ " + ("Erreichbarkeit nicht prüfbar" if wais is None else f"{wais[0]} Produkte würden aus dem Menü-Teilbaum fallen") + " → nicht geschrieben")
            fehler += 1
            continue
        if schaetz is not None and (schaetz > GRENZE - RESERVE_MIN or schaetz < MIN_NACH):
            print(f"   ⛔ Schätzung {schaetz} ausserhalb [{MIN_NACH}; {GRENZE - RESERVE_MIN}] → nicht geschrieben")
            fehler += 1
            continue
        spanne = ERWARTET_SPANNE.get(handle)
        if spanne:
            # Hub (fail-closed): Schätzung PFLICHT (Titel-Regeln müssen auswertbar sein), erwartete Spanne, Regelzahl, Vorarbeit-Tag, Waisen = 0
            if schaetz is None:
                print(f"   ⛔ keine Schätzung (Export {EXPORT_PFAD} unlesbar oder Titel fehlen) → nicht geschrieben")
                fehler += 1
                continue
            if not spanne[0] <= schaetz <= spanne[1]:
                print(f"   ⛔ Schätzung {schaetz} ausserhalb der erwarteten Spanne {spanne} → nicht geschrieben (Plan neu rechnen)")
                fehler += 1
                continue
            if len(neu["rules"]) > SHOPIFY_MAX_BEDINGUNGEN:
                print(f"   ⛔ {len(neu['rules'])} Bedingungen > {SHOPIFY_MAX_BEDINGUNGEN} (Shopify-Grenze) → nicht geschrieben")
                fehler += 1
                continue
            fehlt = vorarbeit_fehlt(gql, handle)
            if fehlt is None:
                print("   ⛔ Vorarbeit-Produkt nicht lesbar → nicht geschrieben")
                fehler += 1
                continue
            prod = ohne_kind(gql, handle, items)   # einmal holen (der gemeinsame gql-Helfer ist gedrosselt langsam), zweimal auswerten
            w0 = None if prod is None else hub_waisen(gql, handle, neu, produkte=prod)
            w_sim = (w0 if not fehlt else None if prod is None else hub_waisen(gql, handle, neu, vorarbeit={pid: [tag] for pid, tag in fehlt}, produkte=prod))
            print(f"   Vorarbeit-Tags fehlen noch: {len(fehlt)} · Waisen ohne Vorarbeit {w0[0] if w0 else 'nicht prüfbar'}"
                  f"{' (' + '; '.join(w0[1]) + ')' if w0 and w0[0] else ''} · mit Vorarbeit {w_sim[0] if w_sim else 'nicht prüfbar'} (Produkte ohne Kind: {w0[2] if w0 else '?'})")
            if not w_sim or w_sim[0] != 0:   # auch MIT Vorarbeit bleiben Waisen (oder nicht prüfbar) → gar nichts anfassen
                print("   ⛔ " + ("Erreichbarkeit nicht prüfbar" if not w_sim else f"{w_sim[0]} Produkte würden aus dem Menü-Teilbaum fallen ({'; '.join(w_sim[1])})") + " → nichts geschrieben")
                fehler += 1
                continue
            if SCHARF and fehlt:
                if vorarbeit_setzen(gql, fehlt):
                    print("   ⛔ Vorarbeit-Tag nicht gesetzt oder nicht zurückgelesen → nicht geschrieben")
                    fehler += 1
                    continue
                if vorarbeit_fehlt(gql, handle) != []:
                    print("   ⛔ Vorarbeit-Tag nach dem Setzen nicht rücklesbar → nicht geschrieben")
                    fehler += 1
                    continue
                print(f"   Vorarbeit-Tags gesetzt und zurückgelesen: {', '.join(tag + ' @ ' + pid.split('/')[-1] for pid, tag in fehlt)}")
                w_nach = hub_waisen(gql, handle, neu, items)   # ohne Simulation und frisch geholt: die Wahrheit nach dem Setzen
                if not w_nach or w_nach[0] != 0:
                    print("   ⛔ nach der Vorarbeit " + ("nicht prüfbar" if not w_nach else f"noch {w_nach[0]} Waisen ({'; '.join(w_nach[1])})") + " → nicht geschrieben")
                    fehler += 1
                    continue
        if not SCHARF:
            continue
        try:
            sichern(handle, satz)
        except RuntimeError as e:
            print(f"   ⛔ {e}")
            fehler += 1
            continue
        err, zurueck_ = schreiben(gql, cid, neu)
        if err or not zurueck_ or not gleich(zurueck_, neu):
            print(f"   ⚠️ Schreiben/Rücklesen abweichend: {err or zurueck_} → Sicherung steht in {os.path.relpath(SICHERUNG, REPO)}")
            fehler += 1
            continue
        print("   Regeln geschrieben und zurückgelesen; warte auf die Neuberechnung …", flush=True)
        n2 = n
        verlauf = []
        for _ in range(WARTE_RUNDEN):   # Vorgabe bis 12 min (48 × 15 s)
            time.sleep(WARTE_SEKUNDEN)
            st2 = lesen(gql, handle)
            if st2:
                verlauf.append(st2[3])
                n2 = st2[3]
            if spanne:
                # Hub: die alte Bedingung («≤ GRENZE − 100») bricht bei 4'644 sofort ab, bevor Shopify neu gerechnet hat → Spanne UND stabil
                if in_spanne(verlauf, spanne[0], spanne[1], STABIL):
                    break
            elif st2 and st2[3] <= GRENZE - 100:
                break
        print(f"   {handle}: {n} → {n2} aktive Produkte ({'unter' if n2 < GRENZE else '⚠️ NOCH ÜBER'} {GRENZE}); Verlauf {verlauf[-6:]}")
        if spanne and not in_spanne(verlauf, spanne[0], spanne[1], STABIL):
            print(f"   ⚠️ Neuberechnung nach {WARTE_RUNDEN * WARTE_SEKUNDEN // 60} min nicht abgeschlossen (Spanne {spanne}, {STABIL}× gleicher Zähler verlangt) — "
                  f"NICHT erneut schreiben; erst messen (c_pruefen.py --nachher). Rückweg: SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck {handle}")
            fehler += 1
        if n2 < MIN_NACH:
            print(f"   ⛔ nur noch {n2} (< {MIN_NACH}) — Schnitt zu gross, Rückweg: SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck {handle}")
            fehler += 1
        fehler += 0 if n2 < GRENZE else 1
    return 1 if fehler else 0


def zurueck(handles=None, alle=False):
    """Rückweg: die jüngste Sicherung der GENANNTEN Handles zurückschreiben (08.12.2026: sonst würden mit dem Hub auch fur-ihn/schmuck-uhren/wohnen-dekoration zurückgedreht).
    Ohne Handle und ohne --alle: Abbruch. Ohne SCHARF=1: nur anzeigen, was zurückgeschrieben würde."""
    from kaufwille_zeile import gql
    if not handles and not alle:
        print("Handle fehlt: --zurueck <handle> [<handle> …]  (z. B. elektronik-technik); --alle = jede Kollektion im PLAN. Nichts wiederhergestellt.")
        return 2
    try:
        alt = json.load(open(SICHERUNG, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"Sicherung unlesbar ({e}) → nichts wiederhergestellt")
        return 1
    juengste = waehle_sicherungen(alt, None if alle else set(handles), set(PLAN) | set(KIND_ERWEITERN))
    fehler = 0
    for h in (handles or []):
        if h not in juengste:
            print(f"{h}: keine Sicherung in {os.path.relpath(SICHERUNG, REPO)} (oder Handle nicht im PLAN) → nichts wiederhergestellt")
            fehler += 1
    for h, (t, satz) in juengste.items():
        st = lesen(gql, h)
        if not st:
            print(f"{h}: Kollektion nicht lesbar → übersprungen")
            fehler += 1
            continue
        if not SCHARF:
            print(f"[TROCKEN] {h}: würde Stand {t} wiederherstellen ({len(satz['rules'])} Regeln, {'ODER' if satz['appliedDisjunctively'] else 'UND'}); mit SCHARF=1 schreiben")
            continue
        err, zr = schreiben(gql, st[0], satz)
        ok = not err and zr and gleich(zr, satz)
        print(f"{h}: Stand {t} wiederhergestellt" if ok else f"{h}: FEHLER {err or zr}")
        fehler += 0 if ok else 1
    return 1 if fehler else 0


def selbsttest():
    import tempfile
    import types
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    OD0 = {"appliedDisjunctively": True, "rules": [{"column": "TYPE", "relation": "EQUALS", "condition": "Herrenmode"},
                                                  {"column": "TYPE", "relation": "EQUALS", "condition": "Herrenschuhe"},
                                                  {"column": "TAG", "relation": "EQUALS", "condition": "herrenuhr"}]}
    MENUE = [{"url": "https://x/collections/schmuck-uhren", "items": [
                 {"url": "/collections/uhren", "items": [{"url": "/collections/uhren-herren", "items": []}]},
                 {"url": "/collections/sub-ringe", "items": []}]},
             {"url": "https://x/collections/fur-ihn", "items": [{"url": "/collections/herren-schuhe?x=1", "items": []}]},
             {"url": "/pages/kontakt", "items": []}]

    def faelle(m):
        f = []
        OD = copy.deepcopy(OD0)   # frisch je Aufruf: der Mutant «Eingabe wird verändert» zerstörte sonst die gemeinsame Vorlage und liess alle späteren Mutanten vacuous «erkannt» wirken (08.12.2026)
        neu, k = m.entferne_regel(OD, "TYPE", "herrenschuhe")
        if k != 1 or [r["condition"] for r in neu["rules"]] != ["Herrenmode", "herrenuhr"]:
            f.append(f"A Regel (gross/klein egal) entfernen: {k} {neu['rules']}")
        if len(OD["rules"]) != 3:
            f.append("B Eingabe darf nicht verändert werden")
        und = {"appliedDisjunctively": False, "rules": OD["rules"]}
        if m.entferne_regel(und, "TYPE", "Herrenschuhe")[1] != 0:
            f.append("C UND-Satz darf nicht gekürzt werden (Entfernen würde ihn ERWEITERN)")
        eins = {"appliedDisjunctively": True, "rules": [OD["rules"][1]]}
        if m.entferne_regel(eins, "TYPE", "Herrenschuhe")[1] != 0:
            f.append("D die letzte Regel nie entfernen")
        u = m.und_satz([("TAG", "EQUALS", "wohnen"), ("TAG", "NOT_EQUALS", "Aufbewahrung")])
        if u["appliedDisjunctively"] or len(u["rules"]) != 2 or u["rules"][1]["relation"] != "NOT_EQUALS":
            f.append("E UND-Satz falsch gebaut")
        if not m.gleich(OD, copy.deepcopy(OD)) or m.gleich(OD, neu):
            f.append("F gleich() erkennt Gleiches/Verschiedenes nicht")
        # G gleich(): ODER ≠ UND, EQUALS ≠ NOT_EQUALS, Reihenfolge und Gross/klein egal
        a = {"appliedDisjunctively": True, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": "A"}, {"column": "TAG", "relation": "EQUALS", "condition": "b"}]}
        b_und = {"appliedDisjunctively": False, "rules": a["rules"]}
        b_not = {"appliedDisjunctively": True, "rules": [{"column": "TAG", "relation": "NOT_EQUALS", "condition": "A"}, a["rules"][1]]}
        b_rev = {"appliedDisjunctively": True, "rules": [a["rules"][1], {"column": "TAG", "relation": "EQUALS", "condition": "a"}]}
        if m.gleich(a, b_und) or m.gleich(a, b_not) or not m.gleich(a, b_rev):
            f.append("G gleich(): ODER/UND, EQUALS/NOT_EQUALS müssen verschieden, Reihenfolge/Schreibweise egal sein")
        # H Menü-Teilbaum: Kinder + Punkt selbst, Geschwister und andere Äste NICHT
        tb = m.teilbaum(MENUE, "schmuck-uhren")
        if tb != ["schmuck-uhren", "uhren", "uhren-herren", "sub-ringe"] or m.teilbaum(MENUE, "fur-ihn") != ["fur-ihn", "herren-schuhe"] or m.teilbaum(MENUE, "gibt-es-nicht") != []:
            f.append(f"H Teilbaum falsch: {tb}")
        # I Waisen-Abfrage
        q = m.waisen_abfrage(("TYPE", "Uhren"), ["11", "22"])
        if q != 'product_type:"Uhren" status:active -collection_id:11 -collection_id:22':
            f.append(f"I Abfrage falsch: {q}")
        try:
            m.waisen_abfrage(("TAG", 'a"b'), ["1"])
            f.append("I2 Anführungszeichen in der Bedingung müssen abgelehnt werden")
        except ValueError:
            pass
        # J Regel ergänzen: Einzelregel (UND=ODER) darf → ODER; UND mit mehreren Regeln nie; schon vorhanden → keine Änderung; Eingabe unverändert
        einzel = {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": "uhren"}]}
        n1, ch1 = m.fuege_regel_hinzu(einzel, "TYPE", "EQUALS", "Uhren")
        if not ch1 or not n1["appliedDisjunctively"] or len(n1["rules"]) != 2 or len(einzel["rules"]) != 1 or einzel["appliedDisjunctively"]:
            f.append("J Einzelregel-Satz muss zu ODER mit 2 Regeln werden, Eingabe unverändert")
        if m.fuege_regel_hinzu(n1, "TYPE", "EQUALS", "uhren")[1]:
            f.append("J2 Ergänzen muss idempotent sein (Gross/klein egal)")
        mehr_und = {"appliedDisjunctively": False, "rules": a["rules"]}
        if m.fuege_regel_hinzu(mehr_und, "TYPE", "EQUALS", "Uhren")[1]:
            f.append("J3 UND-Satz mit mehreren Regeln darf nicht erweitert werden")
        # K sichern(): unlesbare Sicherung wird nicht überschrieben, fehlende wird angelegt
        d = tempfile.mkdtemp()
        m.SICHERUNG = os.path.join(d, "alt.json")
        try:
            m.sichern("x", {"rules": []})
            if "x@" not in open(m.SICHERUNG, encoding="utf-8").read():
                f.append("K fehlende Sicherung muss angelegt werden")
        except Exception as e:
            f.append(f"K fehlende Sicherung: {e}")
        open(m.SICHERUNG, "w", encoding="utf-8").write("{kaputt")
        try:
            m.sichern("y", {"rules": []})
            f.append("K2 unlesbare Sicherung wurde überschrieben statt abgelehnt")
        except RuntimeError:
            if open(m.SICHERUNG, encoding="utf-8").read() != "{kaputt":
                f.append("K3 unlesbare Sicherung wurde trotz Ablehnung verändert")
        # ── 08.12.2026 Hub-Schnitt: Gruppen L–R ──
        hub = m.und_satz(m.HUB_REGELN)
        ps = [{"id": "1", "status": "ACTIVE", "title": "Smartwatch Pro", "productType": "Uhren", "tags": ["elektronik"]},
              {"id": "2", "status": "ACTIVE", "title": "Powerbank 10000", "productType": "Elektronik", "tags": ["Elektronik"]},
              {"id": "3", "status": "ACTIVE", "title": "Fitness-Tracker Band", "productType": "Uhren", "tags": ["elektronik", "such-smartband"]},
              {"id": "4", "status": "DRAFT", "title": "Powerbank Entwurf", "productType": "Elektronik", "tags": ["elektronik"]},
              {"id": "5", "status": "ACTIVE", "title": "Rolladenmotor", "productType": "Wohnen & Deko", "tags": ["sort-smart-home-geraete"]},
              {"id": "6", "status": "ACTIVE", "title": "Kopfhörer", "productType": "Elektronik", "tags": ["elektronik", "sort-smartwatches"]}]
        # L Schätzung: TITLE (Teilstring, gross/klein egal), nur ACTIVE, UND-Satz; nicht auswertbar → None; TAG-Satz braucht keinen Titel
        if m.zaehle_produkte(ps, hub) != 1:
            f.append(f"L1 Hub-Satz auf 6 Produkte: erwartet 1 (nur «Powerbank 10000»), ist {m.zaehle_produkte(ps, hub)}")
        t_enth = {"appliedDisjunctively": False, "rules": [{"column": "TITLE", "relation": "CONTAINS", "condition": "POWERBANK"}]}
        t_gleich = {"appliedDisjunctively": False, "rules": [{"column": "TITLE", "relation": "EQUALS", "condition": "powerbank 10000"}]}
        t_nicht_gleich = {"appliedDisjunctively": False, "rules": [{"column": "TITLE", "relation": "NOT_EQUALS", "condition": "powerbank 10000"}]}
        if (m.zaehle_produkte(ps, t_enth), m.zaehle_produkte(ps, t_gleich), m.zaehle_produkte(ps, t_nicht_gleich)) != (1, 1, 4):
            f.append(f"L2 TITLE enthält/gleich/nicht gleich: erwartet (1, 1, 4), ist {(m.zaehle_produkte(ps, t_enth), m.zaehle_produkte(ps, t_gleich), m.zaehle_produkte(ps, t_nicht_gleich))}")
        if m.zaehle_produkte([{"status": "ACTIVE", "tags": ["a"]}], t_enth) is not None:
            f.append("L3 TITLE-Regel ohne Titel im Export muss None liefern (nicht raten)")
        if m.zaehle_produkte([{"status": "ACTIVE", "tags": ["a"]}], {"appliedDisjunctively": True, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": "A"}]}) != 1:
            f.append("L4 TAG-Satz braucht keinen Titel (gross/klein egal)")
        if m.zaehle_produkte(ps, {"appliedDisjunctively": True, "rules": [{"column": "VENDOR", "relation": "EQUALS", "condition": "x"}]}) is not None:
            f.append("L5 unbekannte Spalte muss None liefern")
        d2 = tempfile.mkdtemp()
        pj, pz = os.path.join(d2, "katalog.json"), os.path.join(d2, "export.jsonl")
        json.dump({"stand": "x", "produkte": ps}, open(pj, "w", encoding="utf-8"))
        open(pz, "w", encoding="utf-8").write("\n".join(json.dumps(x) for x in ps) + "\n")
        if (m.zaehle_export(hub, pj), m.zaehle_export(hub, pz), m.zaehle_export(hub, os.path.join(d2, "fehlt.json"))) != (1, 1, None):
            f.append("L6 Export lesen: Objekt-Format, Zeilen-Format, fehlende Datei → (1, 1, None)")
        open(pz, "w", encoding="utf-8").write("kein json\n")
        if m.zaehle_export(hub, pz) is not None:
            f.append("L7 unlesbarer Export muss None liefern")
        # M Waisen: Produkte, die der neue Satz nicht trifft; Vorarbeit-Simulation; nicht auswertbar zählt als «fällt»
        wp = [{"id": "a", "title": "Powerbank", "productType": "Elektronik", "tags": ["elektronik"]},
              {"id": "b", "title": "Rolladenmotor", "productType": "Wohnen & Deko", "tags": ["sort-smart-home-geraete"]},
              {"id": "c", "title": "Smartwatch X", "productType": "Uhren", "tags": ["elektronik"]},
              {"id": "d", "productType": "", "tags": ["elektronik"]}]
        if [x["id"] for x in m.ausserhalb_regel(wp, hub)] != ["b", "c", "d"]:
            f.append(f"M1 fallende Produkte: erwartet b, c, d (d = Titel fehlt = nicht auswertbar), ist {[x['id'] for x in m.ausserhalb_regel(wp, hub)]}")
        if [x["id"] for x in m.ausserhalb_regel(wp, hub, {"b": ["elektronik"]})] != ["c", "d"]:
            f.append("M2 Vorarbeit-Simulation: b trägt das Tag schon → nur c und d fallen")
        # N Warte-Bedingung: Spanne UND stabil (die alte «≤ GRENZE − 100» brach bei 4'644 sofort ab)
        fn = [(m.in_spanne([4644, 4644], 3300, 3700), False), (m.in_spanne([3470, 3425, 3425], 3300, 3700), True), (m.in_spanne([3425], 3300, 3700), False),
              (m.in_spanne([3425, 3425, 3426], 3300, 3700), False), (m.in_spanne([3425, 3425, 3425], 3300, 3700, 3), True), (m.in_spanne([3470, 3425, 3425], 3300, 3700, 3), False),
              (m.in_spanne([3200, 3200], 3300, 3700), False), (m.in_spanne([3300, 3300], 3300, 3700), True), (m.in_spanne([3700, 3700], 3300, 3700), True),
              (m.in_spanne([3701, 3701], 3300, 3700), False), (m.in_spanne([], 3300, 3700), False)]
        for i, (ist, soll) in enumerate(fn):
            if ist is not soll:
                f.append(f"N{i + 1} in_spanne Fall {i + 1}: erwartet {soll}, ist {ist}")
        # O Rückweg: jüngste Sicherung, NUR der genannten Handles (und nur PLAN-Handles)
        alt = {"fur-ihn@2026-10-22T20:00": 1, "fur-ihn@2026-10-22T21:00": 2, "elektronik-technik@2026-12-08T05:30": 3,
               "elektronik-technik@2026-12-08T05:10": 4, "kaputt": 5, "schuhe@2026-12-01T10:00": 6}
        if m.waehle_sicherungen(alt, {"elektronik-technik"}) != {"elektronik-technik": ("2026-12-08T05:30", 3)}:
            f.append(f"O1 nur der Hub, jüngste Sicherung: {m.waehle_sicherungen(alt, {'elektronik-technik'})}")
        if m.waehle_sicherungen(alt).get("fur-ihn") != ("2026-10-22T21:00", 2) or "kaputt" in m.waehle_sicherungen(alt):
            f.append("O2 ohne Handle-Filter: jüngste je Handle, Schlüssel ohne «@» ignorieren")
        if sorted(m.waehle_sicherungen(alt, None, {"fur-ihn", "elektronik-technik"})) != ["elektronik-technik", "fur-ihn"]:
            f.append("O3 nur Handles aus dem PLAN (schuhe steht nicht drin)")
        # P Hub-Plan: Basis + genau die gespiegelten NICHT-Bedingungen, jede = Negation der positiven Kind-Regel, ≤ 60 Bedingungen, kein TYPE
        nots = m.HUB_REGELN[1:]
        if m.HUB_REGELN[0] != ("TAG", "EQUALS", "elektronik") or set(nots) != set(m.HUB_SPIEGEL) or len(set(nots)) != len(nots):
            f.append("P1 HUB_REGELN = Basis + genau die Schlüssel von HUB_SPIEGEL (jede NICHT-Bedingung gespiegelt, keine doppelt)")
        for (c1, r1, k1), (kind, (c2, r2, k2)) in m.HUB_SPIEGEL.items():
            if c1 != c2 or k1.lower() != k2.lower() or {r1, r2} not in ({"NOT_EQUALS", "EQUALS"}, {"NOT_CONTAINS", "CONTAINS"}) or not kind:
                f.append(f"P2 Spiegel {(c1, r1, k1)} ist nicht die Negation von {(c2, r2, k2)} im Kind {kind}")
        if len(m.HUB_REGELN) > m.SHOPIFY_MAX_BEDINGUNGEN or any(c == "TYPE" for c, _, _ in m.HUB_REGELN):
            f.append("P3 höchstens 60 Bedingungen, keine TYPE-Bedingung am Hub (sonst sperrt produkttyp_vereinheitlichen)")
        lo, hi = m.ERWARTET_SPANNE.get(m.HUB, (0, 0))
        if m.PLAN.get(m.HUB, ("", None))[0] != "und" or not 0 < lo < hi <= m.GRENZE - m.RESERVE_MIN or m.und_satz(m.PLAN[m.HUB][1])["appliedDisjunctively"]:
            f.append("P4 PLAN[Hub] = UND-Satz, ERWARTET_SPANNE unterhalb von GRENZE − RESERVE_MIN")
        if [t for _, t in m.VORARBEIT_TAGS.get(m.HUB, [])] != ["elektronik"] or not m.VORARBEIT_TAGS[m.HUB][0][0].startswith("gid://shopify/Product/"):
            f.append("P5 Vorarbeit-Tag = die Basis-Bedingung «elektronik» an einem Produkt-GID")
        # Q hub_waisen mit Attrappe: Abfrage = Hub + aktiv + minus jedes Kind, Seiten, Auswertung, fail-closed
        MENUE_Q = [{"url": "/collections/hub", "items": [{"url": "/collections/kind-a", "items": []}, {"url": "/collections/kind-b", "items": []}, {"url": "/collections/weg", "items": []}]}]
        ids_q = {"hub": 1, "kind-a": 2, "kind-b": 3}
        seiten, abfragen = {None: ([{"id": "gid://shopify/Product/10", "title": "Powerbank", "productType": "Elektronik", "tags": ["elektronik"]},
                                    {"id": "gid://shopify/Product/11", "title": "Rolladenmotor", "productType": "Wohnen & Deko", "tags": ["x"]}], "c1"),
                            "c1": ([{"id": "gid://shopify/Product/12", "title": "Smartwatch Z", "productType": "Uhren", "tags": ["elektronik"]}], None)}, []

        def gql_q(q, v=None):
            if "collectionByIdentifier" in q:
                return {"a%s" % k[1:]: ({"id": "gid://shopify/Collection/%d" % ids_q[h]} if h in ids_q else None) for k, h in v.items()}
            abfragen.append(v["q"])
            nodes, nxt = seiten[v.get("c")]
            return {"products": {"pageInfo": {"hasNextPage": bool(nxt), "endCursor": nxt}, "nodes": nodes}}
        w = m.hub_waisen(gql_q, "hub", hub, items=MENUE_Q)
        if not w or w[0] != 2 or w[2] != 3 or abfragen[:1] != ["collection_id:1 status:active -collection_id:2 -collection_id:3"]:
            f.append(f"Q1 hub_waisen: erwartet (2 Waisen, 3 ohne Kind) und Abfrage mit Hub + aktiv + -Kind-a -Kind-b, ist {w} / {abfragen[:1]}")
        w = m.hub_waisen(gql_q, "hub", hub, items=MENUE_Q, vorarbeit={"gid://shopify/Product/11": ["elektronik"]})
        if not w or w[0] != 1:
            f.append(f"Q2 hub_waisen mit simuliertem Vorarbeit-Tag: erwartet 1 (nur die Smartwatch), ist {w}")
        if m.hub_waisen(gql_q, "hub", hub, items=[]) is not None or m.hub_waisen(gql_q, "gibt-es-nicht", hub, items=MENUE_Q) is not None:
            f.append("Q3 Menü leer / Handle nicht im Menü → None (nicht prüfbar, nie «0 Waisen»)")
        if m.hub_waisen(gql_q, "hub", hub, items=MENUE_Q, limit=2) is not None:
            f.append("Q4 mehr Produkte ohne Kind als das Limit → None (fail-closed)")
        w5, w6 = m.hub_waisen(None, "hub", hub, produkte=wp[:3]), m.hub_waisen(None, "hub", hub, vorarbeit={"b": ["elektronik"]}, produkte=wp[:3])
        if not w5 or not w6 or (w5[0], w5[2], w6[0]) != (2, 3, 1):
            f.append(f"Q5 bereits geholte Produkte ohne gql auswerten (mit/ohne Vorarbeit): erwartet (2, 3, 1), ist {w5} / {w6}")
        # R Vorarbeit-Tags: fehlend erkennen, setzen, separat zurücklesen; Fehler zählen
        gid = m.VORARBEIT_TAGS[m.HUB][0][0]
        zustand = {"tags": ["sort-x"], "fehler": False}

        def gql_r(q, v=None):
            if "tagsAdd" in q:
                if zustand["fehler"]:
                    return {"tagsAdd": {"node": {"id": gid}, "userErrors": [{"message": "nein"}]}}
                zustand["tags"] = zustand["tags"] + v["t"]
                return {"tagsAdd": {"node": {"id": gid}, "userErrors": []}}
            return {"node": {"id": gid, "tags": zustand["tags"]} if v["i"] == gid else None}
        if m.vorarbeit_fehlt(gql_r, m.HUB) != [(gid, "elektronik")]:
            f.append("R1 fehlendes Vorarbeit-Tag muss erkannt werden")
        if m.vorarbeit_setzen(gql_r, [(gid, "elektronik")]) != 0 or m.vorarbeit_fehlt(gql_r, m.HUB) != []:
            f.append("R2 Setzen + Rücklesen: 0 Fehler, danach nichts mehr fehlend")
        zustand.update(tags=["sort-x"], fehler=True)
        if m.vorarbeit_setzen(gql_r, [(gid, "elektronik")]) != 1:
            f.append("R3 userErrors müssen als Fehler zählen")
        if m.vorarbeit_fehlt(lambda q, v=None: {"node": None}, m.HUB) is not None:
            f.append("R4 Produkt nicht lesbar → None (fail-closed)")
        # T Rückweg (08.12.2026, Prüfer B1: der Mutant «Rückweg ohne SCHARF schreibt» blieb unerkannt): ohne SCHARF NIE ein Schreibaufruf; mit SCHARF genau einer, nur für den genannten Handle
        import contextlib
        import io
        alt_gql = sys.modules.get("kaufwille_zeile")
        fake_mod = types.ModuleType("kaufwille_zeile")
        fake_mod.gql = lambda *a, **k: {}
        sys.modules["kaufwille_zeile"] = fake_mod
        sv = (m.SICHERUNG, m.SCHARF, m.lesen, m.schreiben)
        schreibaufrufe = []
        try:
            with tempfile.TemporaryDirectory() as td:
                m.SICHERUNG = os.path.join(td, "alt.json")
                json.dump({m.HUB + "@2026-12-08T05:48": OD0, "fur-ihn@2026-12-01T10:00": OD0}, open(m.SICHERUNG, "w", encoding="utf-8"))
                m.lesen = lambda g, h: ("gid://shopify/Collection/1", h, {"appliedDisjunctively": False, "rules": []}, 3000)
                m.schreiben = lambda g, cid, satz: (schreibaufrufe.append((cid, satz)) or ([], satz))
                with contextlib.redirect_stdout(io.StringIO()):
                    m.SCHARF = False
                    rc_t = m.zurueck([m.HUB])
                    rc_ohne = m.zurueck([])
                    rc_alle_t = m.zurueck(None, True)
                    n_trocken = len(schreibaufrufe)
                    m.SCHARF = True
                    rc_s = m.zurueck([m.HUB])
        finally:
            m.SICHERUNG, m.SCHARF, m.lesen, m.schreiben = sv
            if alt_gql is not None:
                sys.modules["kaufwille_zeile"] = alt_gql
            else:
                sys.modules.pop("kaufwille_zeile", None)
        if n_trocken != 0 or rc_t != 0 or rc_alle_t != 0:
            f.append(f"T1 Rückweg ohne SCHARF darf NICHTS schreiben (Aufrufe {n_trocken}, Exit {rc_t}/{rc_alle_t})")
        if rc_ohne != 2:
            f.append(f"T2 Rückweg ohne Handle und ohne --alle bricht mit Exit 2 ab (ist {rc_ohne})")
        if len(schreibaufrufe) != 1 or schreibaufrufe[0][0] != "gid://shopify/Collection/1" or not m.gleich(schreibaufrufe[0][1], OD0) or rc_s != 0:
            f.append(f"T3 Rückweg mit SCHARF: genau ein Schreibaufruf für den genannten Handle mit dem gesicherten Satz (Aufrufe {len(schreibaufrufe)}, Exit {rc_s})")
        # T4 Konstanten: Shopifys Filtergrenze ist eine Tatsache, die Stabilitätsforderung der Warteschleife und die Reserve Schutzwerte
        if m.GRENZE != 5000 or m.STABIL < 2 or m.RESERVE_MIN < 500:
            f.append(f"T4 Konstanten: GRENZE {m.GRENZE} (Shopifys Filtergrenze 5000), STABIL {m.STABIL} (≥ 2 gleiche Messungen), RESERVE_MIN {m.RESERVE_MIN} (≥ 500)")
        return f
    fehler = faelle(sys.modules[__name__])
    mut = [("UND-Satz wird gekürzt", 'if not neu.get("appliedDisjunctively"):', "if False:"),
           ("letzte Regel darf weg", "    if not rest:\n        return neu, 0\n", "    if False:\n        return neu, 0\n"),
           ("Gross/klein zählt", 'r["condition"].lower() == condition.lower()', 'r["condition"] == condition'),
           ("Eingabe wird verändert", "    neu = copy.deepcopy(regelsatz)\n    if not neu.get", "    neu = regelsatz\n    if not neu.get"),
           ("gleich() ignoriert UND/ODER", "(bool(s[\"appliedDisjunctively\"]), sorted(", "(True, sorted("),
           ("gleich() ignoriert die Beziehung", '(r["column"], r["relation"], r["condition"].lower())', '(r["column"], "", r["condition"].lower())'),
           ("Teilbaum nimmt alle Punkte", 'if m and m.group(1) == handle:', "if m:"),
           ("Abfrage ohne aktiv-Filter", " status:active %s' % (feld", " %s' % (feld"),   # 08.12.2026: die alte Fundstelle stand nur in dieser Liste, der Mutant änderte nie den Code
           ("UND-Satz mit mehreren Regeln wird erweitert", 'if not neu.get("appliedDisjunctively") and len(neu["rules"]) != 1:', "if False:"),
           ("Ergänzen nicht idempotent", "    if any(r[\"column\"] == column and r[\"relation\"] == relation", "    if False and any(r[\"column\"] == column and r[\"relation\"] == relation"),
           ("unlesbare Sicherung wird ersetzt", '    except (OSError, ValueError) as e:\n        raise RuntimeError("Sicherungsdatei unlesbar, nicht überschrieben: %s" % e) from e',
            "    except (OSError, ValueError):\n        alt = {}"),
           # 08.12.2026 Hub-Schnitt
           ("TITLE wird ignoriert", '        if titel is None:\n            return None\n        ist = (titel == c) if', '        ist = True if titel is None else (titel == c) if'),
           ("TITLE enthält = gleich", '(titel == c) if r["relation"] in ("EQUALS", "NOT_EQUALS") else (c in titel)', '(titel == c)'),
           ("Bedingung gross/klein", '    c = r["condition"].lower()\n    if r["column"] == "TAG":', '    c = r["condition"]\n    if r["column"] == "TAG":'),
           ("Entwürfe zählen mit", '        if p.get("status") != "ACTIVE":\n            continue\n        titel = p["title"]', '        titel = p["title"]'),
           ("Nicht auswertbar zählt als treffend", '        if ok is None:\n            return None\n        n += 1 if ok else 0', '        n += 1 if ok else 0'),
           ("Waisen werden ignoriert", '        if not regel_erfuellt(satz, tags, (p.get("productType") or "").lower(), titel):\n            out.append(p)', '        if False:\n            out.append(p)'),
           ("Vorarbeit wird nicht simuliert", '    tags |= {t.lower() for t in (vorarbeit or {}).get(p.get("id"), [])}', '    tags |= set()'),
           ("Nicht auswertbar fällt nicht", '        if not regel_erfuellt(satz, tags, (p.get("productType") or "").lower(), titel):', '        if regel_erfuellt(satz, tags, (p.get("productType") or "").lower(), titel) is False:'),
           ("Kinder werden nicht negiert", '" ".join("-collection_id:" + i for i in ids))\n    produkte, cur', '" ".join("" + i for i in ids))\n    produkte, cur'),
           ("Nicht prüfbar = 0 Waisen", '    items = items if items is not None else menue_items(gql)\n    if not items:\n        return None\n    kinder = [h for h in teilbaum(items, handle) if h != handle]\n    if not kinder:\n        return None\n    gefunden = ', '    items = items if items is not None else menue_items(gql)\n    if not items:\n        return []\n    kinder = [h for h in teilbaum(items, handle) if h != handle]\n    if not kinder:\n        return []\n    gefunden = '),
           ("Limit wird ignoriert", '        if len(produkte) > limit:\n            return None\n', ''),
           ("alte Warte-Bedingung", '    return len(set(letzte)) == 1 and lo <= letzte[-1] <= hi', '    return letzte[-1] <= 4900'),
           ("Stabilität wird ignoriert", '    return len(set(letzte)) == 1 and lo <= letzte[-1] <= hi', '    return lo <= letzte[-1] <= hi'),
           ("Rückweg ohne Handle-Filter", '        if handles is not None and h not in handles:\n            continue\n', ''),
           ("Rückweg ohne PLAN-Filter", '        if erlaubt is not None and h not in erlaubt:\n            continue\n', ''),
           ("Rückweg nimmt die älteste", '        if h not in juengste or t > juengste[h][0]:', '        if h not in juengste or t < juengste[h][0]:'),
           ("Spiegel unvollständig", '    ("TAG", "NOT_EQUALS", "sort-smartebrillen"): ("smarte-brillen-ki", ("TAG", "EQUALS", "sort-smartebrillen")),\n', ''),
           ("Vorarbeit-Fehler zählen nicht", '        if r["userErrors"] or not p or tag.lower() not in [t.lower() for t in p["tags"]]:\n            fehler += 1', '        if False:\n            fehler += 1'),
           ("Vorarbeit nicht lesbar = nichts fehlt", '        if not p:\n            return None\n        if tag.lower()', '        if not p:\n            continue\n        if tag.lower()'),
           # 08.12.2026 Prüfer B1 (vier Mutanten blieben unerkannt)
           ("Rückweg ohne SCHARF schreibt", '        if not SCHARF:\n            print(f"[TROCKEN] {h}: würde Stand', '        if False:\n            print(f"[TROCKEN] {h}: würde Stand'),
           ("Rückweg schreibt für jeden Handle", '    juengste = waehle_sicherungen(alt, None if alle else set(handles), set(PLAN) | set(KIND_ERWEITERN))', '    juengste = waehle_sicherungen(alt, None, set(PLAN) | set(KIND_ERWEITERN))'),
           ("Grenze 6000", "GRENZE = 5000\nRESERVE_MIN", "GRENZE = 6000\nRESERVE_MIN"),
           ("Stabilität 1", "STABIL = 3\nGRENZE", "STABIL = 1\nGRENZE")]
    erkannt = 0
    for name, alt, ers in mut:
        if quelle.count(alt) < 1:   # ersetzt wird die ERSTE Fundstelle = der echte Code (die Mutantenliste steht weiter unten)
            fehler.append(f"Mutant «{name}»: Stelle fehlt")
            continue
        m = types.ModuleType("mutant")
        m.__file__ = os.path.abspath(__file__)
        exec(compile(quelle.replace(alt, ers, 1), "mutant", "exec"), m.__dict__)
        try:
            ok = bool(faelle(m))
        except Exception:
            ok = True
        if ok:
            erkannt += 1
        else:
            fehler.append(f"Mutant «{name}» NICHT erkannt")
    if fehler:
        print("SELBSTTEST FEHLGESCHLAGEN:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK: 19 Fallgruppen, {erkannt}/{len(mut)} Mutanten erkannt")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zurueck" in sys.argv:
        sys.exit(zurueck([a for a in sys.argv[sys.argv.index("--zurueck") + 1:] if not a.startswith("--")], "--alle" in sys.argv))
    sys.exit(hauptlauf())
