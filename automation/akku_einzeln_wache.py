#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""akku_einzeln_wache.py — kein Einzel-Akku (UN3480) im Verkauf, den CJ nicht nach CH liefert.

ANLASS (07.12.2026, Verbesserungsrunde 12:25). Am 24.11. wurde die Regel «Einzel-Akkus/Powerstations = kein CH-Versand» eingefuehrt
(`lib/akku_einzeln.mjs`, 47 Produkte gedraftet, Tag `akku-einzeln-kein-ch-versand`). Gemessen am 07.12. an den echten CJ-Namen:
**15 Einzel-Akkus standen weiter aktiv im Shop** — die Regel griff nur bei Namen, die MIT dem Lithium-Wort beginnen («Drone Battery»,
«GNB … FPV Lithium Battery», «4Pcs Battery … 18650 Batteries», «Battery for GoPro … Charger Kit» blieben frei), und `cj_sku_import.mjs`
kannte sie gar nicht (der GoPro-Akku ging am selben Tag aktiv ins Sortiment). Das Urteil stand also nur im Code der zwei anderen Importer;
den BESTAND hat nie jemand gegen die Regel geprueft (dieselbe Klasse wie die Klingen vom 16.09.: ein Urteil, das niemand vollstreckt).

WAS DIE WACHE TUT (messen, nie raten):
  1. `dropship/akku_einzeln_bestaetigt.txt` — Handles, deren englischer CJ-Name + CJ-Kategorie von Hand am 07.12. gemessen und als Einzel-Akku
     (oder Zellen-Set) befunden wurden. Aktiv → DRAFT + Sperr-Tag (FIX=1).
  2. Ping-Pong: aktiv MIT Sperr-Tag `akku-einzeln-kein-ch-versand` → wieder DRAFT, Verursacher (`product.events`) im Bericht. Die Rueckholer
     (`cj_versand_ch_revive.py`, `cj_verfuegbarkeit.py`, `herbst_kuratieren.py`) kennen den Tag seit heute ebenfalls.
  3. NEU VERDAECHTIG (nur melden, nie draften): aktive CJ-Ware, deren deutscher TITEL wie ein Einzel-Akku klingt, ohne Eintrag in
     bestaetigt/ausnahmen. Nachsehen = englischen CJ-Namen + Kategorie lesen (`product/query?pid=`), dann in die eine oder andere Liste.
     Die Importer sperren neue Faelle ab heute an der Quelle (Kategorie «Batteries»), das hier faengt, was trotzdem durchkommt.
Powerbanks (Kategorie «Power Adapters & Chargers», ~40 aktiv) sind NICHT Gegenstand: Neuimporte sperrt die Regel seit 24.11., der Bestand
haengt am CH-Linien-Check (Rang 4, `cj_versand_ch_pruef`) — die Wache fasst sie nicht an.

Lauf:  python3 automation/akku_einzeln_wache.py            # messen und melden
       FIX=1 python3 automation/akku_einzeln_wache.py      # bestaetigte/zurueckgekehrte Ware draften
       python3 automation/akku_einzeln_wache.py --selbsttest | --mutation    (kein Netz, kein Kindprozess)
"""
import ast
import contextlib
import io
import json
import os
import re
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPERR_TAG = "akku-einzeln-kein-ch-versand"
BESTAETIGT = os.path.join(REPO, "dropship", "akku_einzeln_bestaetigt.txt")
AUSNAHMEN = os.path.join(REPO, "dropship", "akku_einzeln_ausnahmen.txt")
BERICHT = os.path.join(REPO, "dropship", "AKKU-EINZELN.md")
LEDGER = os.path.join(REPO, "dropship", "_akku_einzeln_ledger.tsv")
SICHERUNG = os.path.join(REPO, "dropship", "akku-einzeln-0712", "vorher.jsonl")
FIX = os.environ.get("FIX") == "1"
DECKEL = 40   # mehr Kategorie-Treffer auf einmal sind kein Einzel-Akku-Befund, sondern ein Tag-/Kategorie-Fehler: melden, nie in Serie draften

# ---- deutscher Titel: klingt das wie ein Einzel-Akku? (nur zum MELDEN; Praezision vor Vollstaendigkeit) ----
_B = r"(?:akkus?|akkupacks?|akku-?pakete?|batterie|batterien)"
_LI = r"(?:li-?ion(?:en)?|li-?po(?:lymer)?|lipo|lithium(?:-?ionen|-?polymer)?|18650|21700|16340|cr123a?)"
_KOPF = r"(?=\s*(?:$|[,.;(·–—&+]|für\b|mit\b|und\b|\d|-?\s*(?:set|pack|paket)))"      # Akku ist das Grundwort, nicht Vorsilbe («Akku-Handsauger»)
POS = [
    re.compile(rf"\b{_LI}[ -]{{0,2}}{_B}\b{_KOPF}", re.I),                             # Li-ion Akku, LiPo Akku, Lithium-Batterie
    re.compile(rf"\b(?:drohnen|fpv|modell\w*|kamera|werkzeug\w*|controller|gamepad|laptop|saugroboter|(?:hand)?staubsauger|scooter|roller|e-?bike)[- ]{_B}\b", re.I),   # Drohnen-Akku
    re.compile(rf"(?<![A-Za-zäöüÄÖÜ]){_B}\s+für\s", re.I),                            # Akku für Saugroboter, Batterie für GoPro
    re.compile(rf"\b(?:externer?|ersatz|zusatz|wechsel)[- ]{_B}\b", re.I),             # Externer Controller-Akku
]
KIT_DE = [   # Zellen im Set mit Ladegeraet — die Ausnahme «Ladegeraet» gilt hier nicht
    re.compile(rf"\b{_LI}[ -]{{0,2}}{_B}\b[^.]{{0,40}}\bmit\b[^.]{{0,20}}ladeger", re.I),
    re.compile(rf"ladeger\w*\s+mit\s+(?:\d+\s+)?{_LI}", re.I),
]
NEG = [
    re.compile(r"ladeger|ladestation|ladekabel|netzteil|adapter|tester|prüfer|halter|etui|hülle|schalter|powerbank|tasche|beutel|abdeckung|\bcover\b|carbon|zink|alkali|nimh|ni-mh", re.I),
    re.compile(rf"\bmit\s+(?:[\wäöü]+[- ]){{0,3}}[\wäöü]{{0,20}}?{_B}\b", re.I),             # Geraet MIT Akku (auch «mit Lithium-Akku», «mit Lithiumbatterie»)
    re.compile(rf"\b{_B}[- ]?(?:laufzeit|betrieb|betrieben|anzeige|stand|handsauger|staubsauger|rasen\w*|astschere|schere|trimmer|lampe|leuchte|licht|ventilator)", re.I),
]


# ---- Kategorie-Signal (Weg 2, 07.12. nachgezogen): die sort-Tags stammen aus der Google-/CJ-Kategorie «Batteries» (lib/kategorien.mjs). ----
# Gemessen am selben Tag: der Titel-Scan allein fand 12 von ~23 echten Einzel-Akkus («Lithium-Zelle», «Lithium-Akkumulator 3500mAh», «Ersatzakku für Sony Kameras»,
# «12V100Ah Lithium-Eisenphosphat-Akku» fehlen im Muster) — die Kategorie fand alle. Gleiche Frage wie der Importer-Weg «kategorie» in lib/akku_einzeln.mjs.
BATT_TAGS = {"sort-batterien-akkus", "sort-akkus-18650-lithium"}
ZUBEHOER_DE = re.compile(r"ladeger|lader\b|-lader|ladestation|ladeadapter|ladekabel|adapter|tester|prüfer|aufbewahr|\bbox\b|etui|hülle|halter|platine|charger|netzteil|balance|powerbank", re.I)
NICHT_LI_DE = re.compile(r"alkali|carbon|zink|nimh|ni-mh|knopfzelle|\b(?:cr|br|dl|lr|sr)\s?\d{3,4}\b", re.I)
GERAET_MIT_AKKU_DE = re.compile("|".join(r.pattern for r in (NEG[1], NEG[2])), re.I)   # «Handstaubsauger mit Lithium-Akku»: Geraet, auch wenn CJ es in «Batteries» ablegt (gleiche Muster wie NEG)
ZELLE_DE = re.compile(r"akku|akkumulator|zelle|lipo|lithium|li-?ion|lifepo4|eisenphosphat|18650|21700|16340", re.I)


def kategorie_akku(p):
    """CJ-Kategorie «Batteries» (Tag) + Zellen-Merkmal im Titel, kein Zubehoer, keine andere Chemie → Einzel-Akku."""
    if not (set(p.get("tags") or []) & BATT_TAGS):
        return False
    t = p.get("title") or ""
    return bool(ZELLE_DE.search(t)) and not ZUBEHOER_DE.search(t) and not NICHT_LI_DE.search(t) and not GERAET_MIT_AKKU_DE.search(t)


def kategorie_unklar(p):
    """Kategorie «Batteries», aber kein Zellen-Merkmal im Titel («Power-Plus-Batterie») — nur melden."""
    if not (set(p.get("tags") or []) & BATT_TAGS):
        return False
    t = p.get("title") or ""
    return not ZUBEHOER_DE.search(t) and not NICHT_LI_DE.search(t) and not ZELLE_DE.search(t)


def verdaechtig_de(titel):
    t = titel or ""
    if any(r.search(t) for r in KIT_DE):
        return True
    return any(r.search(t) for r in POS) and not any(r.search(t) for r in NEG)


def lies_liste(pfad):
    """Handles aus einer Textliste (Zeile = Handle, '#' = Kommentar, auch hinter dem Handle)."""
    if not os.path.exists(pfad):
        return set()
    out = set()
    for z in open(pfad, encoding="utf-8-sig"):   # utf-8-sig: ein Byte-Order-Mark vor dem ersten Handle machte ihn unlesbar
        h = z.split("#", 1)[0].strip().split()
        if h:
            out.add(h[0])
    return out


def aus_cj(p):
    sku = ((p.get("variants") or {}).get("nodes") or [{}])[0].get("sku") or ""
    return sku.upper().startswith("CJ")


def bewerte(produkte, bestaetigt, ausnahmen):
    """(aktiv_bestaetigt, aktiv_mit_tag, aktiv_kategorie, neu_verdaechtig) — Zustand, nicht Absicht."""
    aktiv_best, aktiv_tag, aktiv_kat, neu = [], [], [], []
    for p in produkte:
        if p.get("status") != "ACTIVE":
            continue
        h = p.get("handle") or ""
        if h in bestaetigt:
            aktiv_best.append(p)
        elif SPERR_TAG in (p.get("tags") or []):
            aktiv_tag.append(p)
        elif h in ausnahmen or not aus_cj(p):
            continue
        elif kategorie_akku(p):
            aktiv_kat.append(p)
        elif verdaechtig_de(p.get("title")) or kategorie_unklar(p):
            neu.append(p)
    return aktiv_best, aktiv_tag, aktiv_kat, neu


def bericht_text(datum, aktiv_best, aktiv_tag, aktiv_kat, neu, gedraftet=None):
    z = [f"# Einzel-Akku-Wache (UN3480) — Stand {datum}", "",
         f"- bestätigte Einzel-Akkus aktiv: **{len(aktiv_best)}**" + (f" → gedraftet: {gedraftet[0]}" if gedraftet else ""),
         f"- aktiv MIT Sperr-Tag `{SPERR_TAG}` (Ping-Pong): **{len(aktiv_tag)}**" + (f" → gedraftet: {gedraftet[1]}" if gedraftet else ""),
         f"- Kategorie «Batteries» + Zellen-Titel (nicht in der Liste): **{len(aktiv_kat)}**" + (f" → gedraftet: {gedraftet[2]}" if gedraftet else ""),
         f"- neu verdächtig (Titel-Scan oder Kategorie ohne Zellen-Merkmal, nicht gemessen): **{len(neu)}**", ""]
    if neu:
        z += ["## Neu verdächtig — englischen CJ-Namen + Kategorie lesen, dann eintragen", "",
              "Einzel-Akku/Zellen-Set → `dropship/akku_einzeln_bestaetigt.txt`; Gerät/Ladegerät/anderes → `dropship/akku_einzeln_ausnahmen.txt` (je ein Handle pro Zeile, `# Grund`).", ""]
        z += [f"- `{p.get('handle')}` — {(p.get('title') or '')[:70]}" for p in neu[:40]]
        if len(neu) > 40:
            z.append(f"- … und {len(neu) - 40} weitere")
        z.append("")
    return "\n".join(z) + "\n"


def sicherung_schreiben(p):
    os.makedirs(os.path.dirname(SICHERUNG), exist_ok=True)
    bekannt = set()
    if os.path.exists(SICHERUNG):
        for z in open(SICHERUNG, encoding="utf-8"):
            try:
                bekannt.add(json.loads(z)["handle"])
            except Exception:  # noqa: BLE001 — kaputte Zeile ueberspringen
                pass
    if p["handle"] in bekannt:
        return
    with open(SICHERUNG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"id": p["id"], "handle": p["handle"], "title": p.get("title"), "status": p.get("status"),
                            "tags": p.get("tags") or []}, ensure_ascii=False) + "\n")


def im_ledger(handle):
    if not os.path.exists(LEDGER):
        return False
    return any(z.split("\t")[1:2] == [handle] for z in open(LEDGER, encoding="utf-8"))


def ledger_zeile(handle, grund, wer):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{handle}\tDRAFT\t{grund}\t{wer}\n")


def draften(produkte, grund, gql, ruecklesen, verursacher):
    """Tag ZUERST, dann ACTIVE → DRAFT (nur der Status!), Zustand ruecklesen (nie productUpdate(tags): ersetzt alle Tags).
    Reihenfolge: bricht der Lauf nach dem Tag ab, steht ein AKTIVES Produkt MIT Tag da — der naechste Lauf draftet es (Ping-Pong-Weg). Umgekehrt
    laege ein DRAFT OHNE Tag da, und die Rueckholer (die nur den Tag lesen) duerften es wieder aktivieren."""
    ok = 0
    m = "mutation($id:ID!){productUpdate(input:{id:$id,status:DRAFT}){product{handle status} userErrors{message}}}"
    for p in produkte:
        st0, tags0 = ruecklesen(p["id"])           # der Export ist bis 2 h alt: LIVE nachsehen, nichts doppelt schreiben (ein abgebrochener Lauf setzt hier fort)
        if st0 == "DRAFT" and SPERR_TAG in tags0:
            ok += 1
            if not im_ledger(p["handle"]):          # ein Lauf davor kam bis zum Status, aber nicht bis zum Ledger
                ledger_zeile(p["handle"], grund, "bereits DRAFT (Lauf davor abgebrochen)")
            print(f"  = schon gedraftet: {p['handle'][:55]}")
            continue
        sicherung_schreiben(p)                     # VOR der Aenderung: Rueckweg = productUpdate(ACTIVE) + tagsRemove + Handle in akku_einzeln_ausnahmen.txt
        wer = verursacher(p["id"]) if SPERR_TAG in (p.get("tags") or []) else "Import/Bestand"
        gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [SPERR_TAG]})
        r = (gql(m, {"id": p["id"]}).get("data") or {}).get("productUpdate") or {}
        st, tags = ruecklesen(p["id"])
        if st == "DRAFT" and SPERR_TAG in tags:
            ok += 1
            ledger_zeile(p["handle"], grund, wer)
            print(f"  ⛔ gedraftet: {p['handle'][:55]} — {wer}")
        else:
            print(f"  ⚠️ nicht gedraftet: {p['handle']} status={st} {r.get('userErrors')}")
    return ok


def deckeln(aktiv_kat, neu):
    """Mehr als DECKEL Kategorie-Treffer auf einmal: nicht draften, unter «neu verdaechtig» melden. Rueckgabe (aktiv_kat, neu, ueber)."""
    if len(aktiv_kat) > DECKEL:
        return [], list(neu) + list(aktiv_kat), len(aktiv_kat)
    return aktiv_kat, neu, 0


def ohne_tag(produkte, bestaetigt, ausnahmen):
    """DRAFT-Ware aus der Bestaetigt-Liste OHNE Sperr-Tag: die Rueckholer lesen NUR den Tag und duerften sie wieder aktivieren."""
    return [p for p in produkte if p.get("status") == "DRAFT" and p.get("handle") in bestaetigt and p.get("handle") not in ausnahmen
            and SPERR_TAG not in (p.get("tags") or [])]


def heilen(produkte, gql):
    n = 0
    for p in produkte:
        gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [SPERR_TAG]})
        print(f"  🩹 Sperr-Tag nachgetragen: {p['handle'][:55]}")
        n += 1
    return n


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import klinge_ch_wache as k   # gleiche Voll-Export-Quelle (ACTIVE+DRAFT, Zwischenspeicher 2 h) und gleicher gql-Helfer mit Eimer-Etikette
        alle = k.voll_export()
        print(f"  (Voll-Export: {len(alle)} Produkte ACTIVE+DRAFT gelesen)")
        best, ausn = lies_liste(BESTAETIGT), lies_liste(AUSNAHMEN)
        if not best:
            raise RuntimeError(f"Liste leer oder fehlt: {BESTAETIGT}")
        aktiv_best, aktiv_tag, aktiv_kat, neu = bewerte(alle, best, ausn)
        kein_tag = ohne_tag(alle, best, ausn)
    except Exception as e:  # eine Wache, die ihren Fehler verschweigt, meldet Ruhe
        print(f"AKKU-EINZELN: unklar — {type(e).__name__}: {e}")
        return 2
    aktiv_kat, neu, ueber = deckeln(aktiv_kat, neu)      # Serien-Treffer sind ein Tag-/Kategorie-Fehler, kein Einzel-Akku-Befund → nur melden
    gedraftet = None
    geheilt = 0
    if FIX and kein_tag:
        try:
            geheilt = heilen(kein_tag, k.gql)
        except Exception as e:  # noqa: BLE001 — Heilen darf das Draften nicht verhindern
            print(f"  Heilen unklar: {type(e).__name__}: {e}")
    if FIX and (aktiv_best or aktiv_tag or aktiv_kat):
        n1 = draften(aktiv_best, "Einzel-Akku bestaetigt (CJ-Name+Kategorie 07.12.2026)", k.gql, k._ruecklesen, k.verursacher)
        n2 = draften(aktiv_tag, "Ping-Pong: aktiv trotz Sperr-Tag", k.gql, k._ruecklesen, k.verursacher)
        n3 = draften(aktiv_kat, "CJ-Kategorie Batteries (Tag) + Zellen-Titel", k.gql, k._ruecklesen, k.verursacher)
        gedraftet = (n1, n2, n3)
        try:   # nach dem Vollstrecken den Zustand messen, nicht die Absicht
            c = k.gql('{productsCount(query:"status:active tag:%s"){count precision}}' % SPERR_TAG)["data"]["productsCount"]
            print(f"  MESSUNG status:active tag:{SPERR_TAG} = {c['count']} ({c['precision']})")
        except Exception as e:  # noqa: BLE001
            print(f"  MESSUNG unklar: {e}")
    try:
        open(BERICHT, "w", encoding="utf-8").write(bericht_text(time.strftime("%d.%m.%Y %H:%M UTC", time.gmtime()), aktiv_best, aktiv_tag, aktiv_kat, neu, gedraftet))
    except OSError as e:
        print(f"  Bericht nicht geschrieben: {e}")
    offen = len(aktiv_best) + len(aktiv_tag) + len(aktiv_kat)
    print(f"AKKU-EINZELN: OFFEN={offen} UNKLAR={len(neu)} OHNE_TAG={len(kein_tag) - geheilt} · {len(aktiv_best)} bestätigte aktiv · {len(aktiv_tag)} aktiv mit Sperr-Tag · {len(aktiv_kat)} Kategorie «Batteries» · {len(neu)} neu verdächtig"
          + ("" if FIX else " (nur gemessen — FIX=1 draftet)") + (f" · gedraftet {gedraftet[0]}+{gedraftet[1]}+{gedraftet[2]}" if gedraftet else "")
          + (f" · ⚠️ {ueber} Kategorie-Treffer über dem Deckel {DECKEL} — NICHT gedraftet, Tags/Kategorie prüfen" if ueber else "")
          + (f" · 🩹 {geheilt} Sperr-Tag(s) nachgetragen" if geheilt else "") + ("  → dropship/AKKU-EINZELN.md" if neu else ""))
    return 1 if offen and not (FIX and gedraftet and sum(gedraftet) == offen) else 0


# --------------------------------------------------------------------------------------------- Selbsttest
ECHTE_TITEL_JA = [   # aktive/gedraftete Einzel-Akkus aus dem Shop (07.12.2026)
    "2er-Pack 18650 Li-ion Akkus 3000mAh", "4er-Set 18650 Li-ion Akkus, 3000mAh", "9V Multimeter Li-ion Akku, wiederaufladbar",
    "GNB 650mAh 3S 11.1V 80C LiPo Akku", "Nanohawk 435HV 1S 300mAh Lipo Akku", "Drohnen-Akku", "FPV-Softbag-Lithium-Akku für Crossing Machine",
    "Hochleistungs-Akku für Modellflugzeuge (850mAh, 4S)", "Hochleistungs-Lithium-Ionen-Akku für Staubsauger", "Externer Controller-Akku mit Schnellladefunktion",
    "Batterie für GoPro 12/11/10/9 – kompakt & kaltbeständig", "Wiederaufladbare CR123A Li-ion Akkus mit USB-Ladegerät", "4er-Pack 16340 Li-Ion Akkus mit USB-Ladegerät",
    "Akku-Ladegerät mit 2 Li-Ion Akkus 3.7V 3000mAh", "Lithium-Akkus", "AA Lithium-Akku, 1.5V, USB-C, 3800mWh", "Akku für Saugroboter",
    "Graphen-Drohnen-Lithium-Akku 14.8V 1000mAh", "Kamera-Akku für FM50, FM30, FM55H", "WDXOR Laptop-Akku für diverse Fuel & Inspiron Modelle",
    "Wiederaufladbare 1.5V Lithium-Batterie, Typ AA", "Galaxy Chick X100Xbox Controller Akku-Pack", "Twisted 36V 4.4Ah Lithium-Akku für Fahrzeuge",
    "Magnet-Akku für Oculus Quest 3 & 3S", "GNB 720mAh 1S 3.8V HV TinyHawk S II Lipo Akku", "Recycling Kamera-Akku 4800 mAh",
]
ECHTE_TITEL_NEIN = [   # Geraete mit Akku, Ladegeraete, Zubehoer, andere Chemie
    "LED Schreibtischlampe Akku – 3 Helligkeitsstufen, Augenschutz & Sunset-Modus", "Akku-Handsauger für Auto & Heim – Mühelose Sauberkeit.",
    "Velo-Rücklicht mit langer Akkulaufzeit", "Doppel-Schnellladegerät für Makita 18V Akkus", "Multi-Ladegerät für Milwaukee M18 Li-ion Akkus",
    "USB-Ladegerät für 18650 Li-ion Akkus", "USB Li-ion Ladegerät für 3.7V Akkus", "Lithium-Akku-Ladegerät", "Drohnen-Akku-Ladegerät mit USB-Adapter",
    "Dimmbarer Kosmetikspiegel mit Akku", "Nagelfeile mit Akku – Lautlos", "Winter Heizweste mit Batterie für Herren", "Akku-Adapter für Dyson Staubsauger",
    "Batterietester mit Lagerbox & Kapazitätsprüfer", "Batterie-Schalter", "Dayi Lithium-Batterie Dieselpumpe", "9V Alkaline Batterien, 12er-Pack",
    "Kabellose Lithium-Ionen Auto-Waschpistole", "Akku-Rasentrimmer, faltbar, 2 Akkus", "Solar Notfallradio mit Kurbel und Akku", "Magnetische Powerbank Weiss",
    "Mini LED-Fotolicht mit Lithium-Akku", "Kabelloser Handstaubsauger mit Lithium-Akku", "3-in-1 Faltbare Mückenklatsche mit Lithium-Akku",
    "Kettensäge mit Lithiumbatterie", "Dreieckige Velotasche für E-Bike Akku", "Carbon-Batterien für Spielzeug · 60 Stück",
    "Elektrischer Krallenschleifer für Hund & Katze – leise, USB-Akku, mit LED", "Kabelloser Anionen-Glättkamm mit Akku", "Handstaubsauger mit Akku · kabellos, mit Blasfunktion",
]


KAT_JA = [   # aktive Einzel-Akkus mit Kategorie-Tag (07.12.2026), vom Titel-Scan NICHT gefunden
    "GNB High Energy 550MAH 1S 3.8V LiPo Akku A30 Stecker", "High-Capacity Super-Fast Lade-Akku", "USB-Schnelllade-Lithium-Akku AA",
    "Ersatzakku für Sony Kameras (NP-FM50)", "12V100Ah Lithium-Eisenphosphat-Akku", "Kompakter 12V LiFePO4 Akku mit hoher Kapazität",
    "Lithium-Akkumulator 3500mAh", "Lithium-Akkumulator für Geräte", "Lithium-Zelle", "Wiederaufladbarer Lithium-Ersatzakku", "Hochleistungs-Lithium-Akku, wiederaufladbar",
]
KAT_NEIN = [   # mit Kategorie-Tag, aber Zubehoer/Lader/andere Chemie — je ein Titel, in dem NUR ein Wort entscheidet (Mutationsprobe)
    "Kabelloser Handstaubsauger mit Lithium-Akku", "Taschenlampe mit Lithium-Akkubetrieb", "Powerbank 10000mAh Lithium",
    "Lithium-Akkubatterie-Lader", "60W Lithium-Batterie-Ladestation mit 6A Ausgang", "Akku-Schutzplatine für Makita 18V", "Touchscreen Smart Electric Toy Balance Charger",
    "Ladeadapter für Inst360 X4", "Batterie-Aufbewahrungsbox", "Batterietester mit Lagerbox & Kapazitätsprüfer", "10er-Pack LR1130 AG10 Alkaline Knopfzellen",
    "Carbon-Batterien für Spielzeug · 60 Stück", "Power-Plus-Batterie", "CR2032 Lithium Knopfzelle 3V",
    "Lithium-Akku Tester", "Lithium-Akku Aufbewahrung", "Lithium-Akku Schutzplatine", "Lithium-Akku Adapter", "Lithium-Akku Charger", "Lithium-Akku-Lader",
    "Akku Alkaline 12er", "Akku Carbon 60 Stück", "Lithium Knopfzelle 3V", "Lithium-Zelle CR2032",
]


def _fake_shopify():
    """Attrappe fuer gql/ruecklesen: zustand[id] = [status, tags], log = Reihenfolge der Schreibaufrufe (kein Netz)."""
    zustand, log = {}, []

    def gql(q, v=None):
        v = v or {}
        if "tagsAdd" in q:
            log.append("tag")
            zustand[v["id"]][1] = list(zustand[v["id"]][1]) + list(v["t"])
        elif "productUpdate" in q:
            log.append("status")
            zustand[v["id"]][0] = "DRAFT"
        return {"data": {"productUpdate": {"userErrors": []}}}

    def ruecklesen(i):
        return tuple(zustand[i])
    return zustand, log, gql, ruecklesen


def _p(h, status="ACTIVE", tags=(), titel="x", sku="CJ-1"):
    return {"id": f"gid://shopify/Product/{abs(hash(h)) % 10**8}", "handle": h, "status": status, "tags": list(tags), "title": titel,
            "variants": {"nodes": [{"sku": sku}]}}


def selbsttest_von(quelltext=None):
    """Alle Pruefungen gegen den Quelltext dieser Datei (oder einen Mutanten davon). Rueckgabe: Liste der Fehler (leer = gruen).
    Kein Netz, kein Kindprozess: der Mutant laeuft per exec im Prozess; `__name__` ist dort nie «__main__»."""
    if quelltext is None:
        ns = globals()
    else:
        ns = {"__name__": "akku_mutant", "__file__": os.path.abspath(__file__)}
        exec(compile(quelltext, "akku_mutant", "exec"), ns)
    f = []

    def gleich(name, ist, soll):
        if ist != soll:
            f.append(f"{name}: ist {ist!r}, soll {soll!r}")
    vd, bw, lies = ns["verdaechtig_de"], ns["bewerte"], ns["lies_liste"]
    for t in ECHTE_TITEL_JA:
        gleich(f"verdaechtig «{t[:40]}»", vd(t), True)
    for t in ECHTE_TITEL_NEIN:
        gleich(f"unverdaechtig «{t[:40]}»", vd(t), False)
    best = {"b-aktiv", "b-draft"}
    ausn = {"ausn-aktiv"}
    prod = [_p("b-aktiv"), _p("b-draft", "DRAFT"), _p("tag-aktiv", tags=[ns["SPERR_TAG"]]), _p("tag-draft", "DRAFT", tags=[ns["SPERR_TAG"]]),
            _p("ausn-aktiv", titel="Drohnen-Akku"), _p("neu-aktiv", titel="Drohnen-Akku"), _p("neu-fortura", titel="Drohnen-Akku", sku="fortura-123"),
            _p("neu-draft", "DRAFT", titel="Drohnen-Akku"), _p("harmlos", titel="Handstaubsauger mit Akku")]
    ka = ns["kategorie_akku"]
    for t_ in KAT_JA:
        gleich(f"Kategorie-Akku «{t_[:40]}»", ka(_p("k", tags=["sort-batterien-akkus"], titel=t_)), True)
    for t_ in KAT_NEIN:
        gleich(f"kein Kategorie-Akku «{t_[:40]}»", ka(_p("k", tags=["sort-akkus-18650-lithium"], titel=t_)), False)
    gleich("Kategorie-Akku ohne Tag", ka(_p("k", titel="Lithium-Zelle")), False)
    gleich("Kategorie unklar (Power-Plus-Batterie)", ns["kategorie_unklar"](_p("k", tags=["sort-batterien-akkus"], titel="Power-Plus-Batterie")), True)
    gleich("Kategorie unklar nicht bei Zellen-Titel", ns["kategorie_unklar"](_p("k", tags=["sort-batterien-akkus"], titel="Lithium-Zelle")), False)
    prod += [_p("kat-aktiv", tags=["sort-batterien-akkus"], titel="Lithium-Zelle"), _p("kat-fortura", tags=["sort-batterien-akkus"], titel="Lithium-Zelle", sku="fortura-9"),
             _p("kat-draft", "DRAFT", tags=["sort-batterien-akkus"], titel="Lithium-Zelle"), _p("kat-unklar", tags=["sort-batterien-akkus"], titel="Power-Plus-Batterie"),
             _p("kat-ausnahme", tags=["sort-batterien-akkus"], titel="Lithium-Zelle")]
    ausn = ausn | {"kat-ausnahme"}
    a, t, kk, n = bw(prod, best, ausn)
    gleich("aktiv_kategorie (nicht Fortura, nicht DRAFT, nicht Ausnahme)", sorted(p["handle"] for p in kk), ["kat-aktiv"])
    gleich("aktiv_bestaetigt", sorted(p["handle"] for p in a), ["b-aktiv"])
    gleich("aktiv_mit_tag (Ping-Pong)", sorted(p["handle"] for p in t), ["tag-aktiv"])
    gleich("neu_verdaechtig (Titel-Scan + Kategorie ohne Zellen-Merkmal; nicht Ausnahme/Fortura/DRAFT)", sorted(p["handle"] for p in n), ["kat-unklar", "neu-aktiv"])
    with tempfile.TemporaryDirectory() as td:
        pf = os.path.join(td, "liste.txt")
        open(pf, "w", encoding="utf-8").write("# Kopf\nh1 # Grund\n\n  h2\n#h3\n")
        gleich("lies_liste (Kommentare)", sorted(lies(pf)), ["h1", "h2"])
        gleich("lies_liste (fehlende Datei)", lies(os.path.join(td, "gibt-es-nicht")), set())
    with tempfile.TemporaryDirectory() as td:
        pf = os.path.join(td, "bom.txt")
        open(pf, "wb").write("\ufeffh1\nh2\n".encode("utf-8"))
        gleich("lies_liste (Byte-Order-Mark)", sorted(lies(pf)), ["h1", "h2"])
        alt_l, alt_s = ns["LEDGER"], ns["SICHERUNG"]
        ns["LEDGER"], ns["SICHERUNG"] = os.path.join(td, "ledger.tsv"), os.path.join(td, "s", "vorher.jsonl")
        try:
            zu, log, gq, rl = _fake_shopify()
            pp = _p("d-1")
            zu[pp["id"]] = ["ACTIVE", []]
            with contextlib.redirect_stdout(io.StringIO()):
                n1 = ns["draften"]([pp], "Grund", gq, rl, lambda i: "Test")
            gleich("draften: Tag VOR dem Status", log, ["tag", "status"])
            gleich("draften: Ergebnis", (n1, zu[pp["id"]][0], ns["SPERR_TAG"] in zu[pp["id"]][1]), (1, "DRAFT", True))
            gleich("draften: eine Ledger-Zeile", len(open(ns["LEDGER"], encoding="utf-8").read().splitlines()), 1)
            os.remove(ns["LEDGER"])                 # Lauf davor kam bis zum Status, aber nicht bis zum Ledger → Zeile beim Fortsetzen, genau einmal
            log.clear()
            with contextlib.redirect_stdout(io.StringIO()):
                ns["draften"]([pp], "Grund", gq, rl, lambda i: "Test")
                ns["draften"]([pp], "Grund", gq, rl, lambda i: "Test")
            gleich("draften: fortsetzen schreibt nichts neu", log, [])
            gleich("draften: Ledger beim Fortsetzen genau einmal", len(open(ns["LEDGER"], encoding="utf-8").read().splitlines()), 1)
        finally:
            ns["LEDGER"], ns["SICHERUNG"] = alt_l, alt_s
    ohne = ns["ohne_tag"]([_p("o-1", "DRAFT"), _p("o-2", "DRAFT", tags=[ns["SPERR_TAG"]]), _p("o-3", "ACTIVE"), _p("o-4", "DRAFT"), _p("x-5", "DRAFT")], {"o-1", "o-2", "o-3", "o-4"}, {"o-4"})
    gleich("ohne_tag: DRAFT, in der Liste, kein Tag, keine Ausnahme", [p["handle"] for p in ohne], ["o-1"])
    gleich("deckeln: 40 Treffer sind erlaubt", ns["deckeln"]([_p(f"k{i}") for i in range(40)], [_p("n")])[2], 0)
    kk2, nn2, ue = ns["deckeln"]([_p(f"k{i}") for i in range(41)], [_p("n")])
    gleich("deckeln: 41 Treffer nur melden", (len(kk2), len(nn2), ue), (0, 42, 41))
    txt = ns["bericht_text"]("01.01.2027", a, t, kk, n)
    gleich("Bericht nennt den Verdaechtigen", "neu-aktiv" in txt and "bestätigte Einzel-Akkus aktiv: **1**" in txt, True)
    # strukturell: kein Kindprozess moeglich (Selbst-Rekursion 07.12.2026) — weder Import noch Aufruf
    baum = ast.parse(ns.get("__quelle__") or (quelltext if quelltext is not None else open(os.path.abspath(__file__), encoding="utf-8").read()))
    verboten = [n.id for n in ast.walk(baum) if isinstance(n, ast.Name) and n.id in ("subprocess", "Popen")]
    verboten += [a.name for n in ast.walk(baum) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names if a.name.split(".")[0] in ("subprocess", "multiprocessing")]
    verboten += [n.attr for n in ast.walk(baum) if isinstance(n, ast.Attribute) and n.attr in ("system", "popen", "Popen")]
    gleich("kein Kindprozess im Code", verboten, [])
    return f


MUTANTEN = [   # (Name, alt, neu) — alt kommt genau einmal im Programmcode vor
    ("Kopf-Bedingung: Akku als Vorsilbe", '(?=\\s*(?:$|[,.;(·–—&+]|für\\b|mit\\b|und\\b|\\d|-?\\s*(?:set|pack|paket)))"', '(?=\\s*)"'),
    ("NEG: Geraet MIT Akku", 'rf"\\bmit\\s+(?:[\\wäöü]+[- ]){{0,3}}[\\wäöü]{{0,20}}?{_B}\\b", re.I),', 'rf"\\bmitX\\s+(?:[\\wäöü]+[- ]){{0,3}}[\\wäöü]{{0,20}}?{_B}\\b", re.I),'),
    ("NEG: Zubehoer Tasche", 'prüfer|halter|etui|hülle|schalter|powerbank|tasche|beutel', 'prüfer|halter|etui|hülle|schalter|powerbank|taschZ|beutelZ'),
    ("NEG: andere Chemie", '|carbon|zink|alkali|nimh|ni-mh", re.I),', '|carbonZ|zinkZ|alkaliZ|nimhZ|ni-mhZ", re.I),'),
    ("NEG: Ladegeraet", 'r"ladeger|ladestation|ladekabel|netzteil|adapter|tester|prüfer|halter|etui|hülle|schalter|powerbank|tasche', 'r"ladegerZ|ladestation|ladekabel|netzteil|adapterZ|testerZ|prüfer|halter|etui|hülle|schalter|powerbankZ|tasche'),
    ("KIT_DE: Ladegeraet mit Zellen", 'rf"ladeger\\w*\\s+mit\\s+(?:\\d+\\s+)?{_LI}", re.I),', 'rf"ladegerX\\w*\\s+mit\\s+(?:\\d+\\s+)?{_LI}", re.I),'),
    ("bewerte: bestaetigte Handles", 'if h in bestaetigt:', 'if h in ():'),
    ("bewerte: Sperr-Tag aktiv (Ping-Pong)", 'elif SPERR_TAG in (p.get("tags") or []):', 'elif False:'),
    ("bewerte: Ausnahmen", 'elif h in ausnahmen or not aus_cj(p):', 'elif not aus_cj(p):'),
    ("bewerte: nur CJ-Ware", 'elif h in ausnahmen or not aus_cj(p):', 'elif h in ausnahmen:'),
    ("bewerte: nur ACTIVE", 'if p.get("status") != "ACTIVE":', 'if False:'),
    ("lies_liste: Kommentare", 'h = z.split("#", 1)[0].strip().split()', 'h = z.strip().split()'),
    ("verdaechtig: Negativliste", "and not any(r.search(t) for r in NEG)", ""),
    ("POS: «Akku für»", 'rf"(?<![A-Za-zäöüÄÖÜ]){_B}\\s+für\\s", re.I),', 'rf"(?<![A-Za-zäöüÄÖÜ]){_B}\\s+fürX\\s", re.I),'),
    ("Kategorie-Tags", '{"sort-batterien-akkus", "sort-akkus-18650-lithium"}', '{"sort-xbatterien-akkus", "sort-xakkus-18650-lithium"}'),
    ("Zubehoer: Lader", 'r"ladeger|lader\\b|-lader|ladestation|ladeadapter', 'r"ladeger|laderX|-laderX|ladestation|ladeadapter'),
    ("Zubehoer: Adapter", '|ladekabel|adapter|tester|prüfer|aufbewahr|\\bbox\\b|etui|hülle|halter|platine|charger|netzteil|balance|powerbank"', '|ladekabel|adapterX|testerX|prüfer|aufbewahrX|\\bboxX\\b|etui|hülle|halter|platineX|chargerX|netzteil|balance|powerbank"'),
    ("andere Chemie: Alkaline/Carbon", 'r"alkali|carbon|zink|nimh|ni-mh|knopfzelle|', 'r"alkaliX|carbonX|zink|nimh|ni-mh|knopfzelle|'),
    ("andere Chemie: Knopfzelle/CR-Code", '|knopfzelle|\\b(?:cr|br|dl|lr|sr)\\s?\\d{3,4}\\b", re.I)', '|knopfzelleX|\\b(?:crX|brX|dlX|lrX|srX)\\s?\\d{3,4}\\b", re.I)'),
    ("Kategorie-Akku: Zellen-Merkmal", 'return bool(ZELLE_DE.search(t)) and not ZUBEHOER_DE.search(t) and not NICHT_LI_DE.search(t)', 'return not ZUBEHOER_DE.search(t) and not NICHT_LI_DE.search(t)'),
    ("bewerte: Kategorie-Weg", 'elif kategorie_akku(p):', 'elif False:'),
    ("POS: Drohnen-Akku", '(?:drohnen|fpv|modell\\w*|', '(?:drohnenX|fpvX|modellX\\w*|'),
    ("lies_liste: Byte-Order-Mark", 'open(pfad, encoding="utf-8-sig")', 'open(pfad, encoding="utf-8")'),
    ("draften: Tag VOR dem Status", '        gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [SPERR_TAG]})\n        r = (gql(m, {"id": p["id"]}).get("data") or {}).get("productUpdate") or {}\n',
     '        r = (gql(m, {"id": p["id"]}).get("data") or {}).get("productUpdate") or {}\n        gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [SPERR_TAG]})\n'),
    ("draften: Ledger beim Fortsetzen", 'if not im_ledger(p["handle"]):', 'if False:'),
    ("draften: Ledger-Zeile nach dem Draften", '            ledger_zeile(p["handle"], grund, wer)\n            print(f"  ⛔ gedraftet', '            print(f"  ⛔ gedraftet'),
    ("ohne_tag: nur DRAFT", 'p.get("status") == "DRAFT" and p.get("handle") in bestaetigt', 'p.get("handle") in bestaetigt'),
    ("ohne_tag: nur Liste", 'p.get("status") == "DRAFT" and p.get("handle") in bestaetigt', 'p.get("status") == "DRAFT"'),
    ("ohne_tag: Ausnahmen", ' and p.get("handle") not in ausnahmen\n', '\n'),
    ("ohne_tag: Tag fehlt", 'and SPERR_TAG not in (p.get("tags") or [])]', ']'),
    ("Kategorie-Akku: Geraet mit Akku", ' and not GERAET_MIT_AKKU_DE.search(t)', ''),
    ("Zubehoer: Powerbank", '|balance|powerbank", re.I)', '|balance|powerbankX", re.I)'),
    ("Deckel: Schwelle", 'if len(aktiv_kat) > DECKEL:', 'if False:'),
    ("Deckel: Wert", 'DECKEL = 40 ', 'DECKEL = 4000 '),
]


def mutation():
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    # die Mutantenliste selbst und der Selbsttest zaehlen nicht als Programmcode: Vorkommen NUR ausserhalb von MUTANTEN/selbsttest_von
    kopf = quelle.split("def selbsttest_von(")[0]
    rumpf_nach = quelle.split("MUTANTEN = [")[1].split("\n]\n", 1)[1] if "MUTANTEN = [" in quelle else ""
    code = kopf + rumpf_nach
    fehler = 0
    erkannt = 0
    if selbsttest_von(quelle):
        print("✗ unveraenderter Quelltext besteht den Selbsttest nicht:", selbsttest_von(quelle)[:2])
        return 1
    for name, alt, neu in MUTANTEN:
        n = code.count(alt)
        if n != 1:
            fehler += 1
            print(f"✗ Mutant «{name}»: Muster steht {n}× im Programmcode (muss genau 1× stehen)")
            continue
        # der Selbsttest laeuft gegen den Quelltext MIT der Mutation an der Stelle im Programmcode
        mut = quelle.replace(alt, neu, 1) if quelle.count(alt) == 1 else None
        if mut is None:                      # Muster steht auch in MUTANTEN selbst: nur die erste Fundstelle im Programmcode tauschen
            i = quelle.index(alt)
            mut = quelle[:i] + neu + quelle[i + len(alt):]
        try:
            kippt = bool(selbsttest_von(mut))
        except Exception:  # noqa: BLE001 — ein Mutant, der nicht mehr laeuft, ist auch entdeckt
            kippt = True
        if kippt:
            erkannt += 1
        else:
            fehler += 1
            print(f"✗ Mutant «{name}» blieb unentdeckt")
    print(f"{erkannt}/{len(MUTANTEN)} Mutanten erkannt")
    return 1 if fehler else 0


def selbsttest():
    f = selbsttest_von()
    for z in f:
        print("✗", z)
    n = len(ECHTE_TITEL_JA) + len(ECHTE_TITEL_NEIN) + len(KAT_JA) + len(KAT_NEIN) + 22
    print(f"{n - len(f)}/{n} Pruefungen ✓" if not f else f"{len(f)} FEHLER")
    return 1 if f else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        if a == ["--selbsttest"]:
            sys.exit(selbsttest())
        if a == ["--mutation"]:
            sys.exit(mutation())
        print(f"unbekanntes Argument {a} — erlaubt: --selbsttest | --mutation (Schalter wie FIX=1 sind Umgebungsvariablen)")
        sys.exit(2)
    sys.stdout.reconfigure(line_buffering=True)
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} akku_einzeln_wache FIX={os.environ.get('FIX', '0')}")
    rc = main()
    print(f"FERTIG rc={rc} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    sys.exit(rc)
