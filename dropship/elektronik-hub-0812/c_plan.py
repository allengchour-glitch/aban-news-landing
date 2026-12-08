#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""c_plan.py — baut c_plan.json + c_plan.md (Auftrag C «PLAN», 08.12.2026) aus c_rechnung.json, unterbaum_frisch.json und c_sicherung_hub_regel_vorher.json.
NUR LESEN, kein Netz. Aufruf: python3 c_plan.py   (nach c_rechnen.py und c_rechnen2.py)"""
import json, os, sys, datetime as dt
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import c_kern as K

R = K.lade(os.path.join(HIER, "c_rechnung.json"))
UB = K.lade(os.path.join(K.SCR, "unterbaum_frisch.json"))
SI = K.lade(os.path.join(HIER, "c_sicherung_hub_regel_vorher.json"))
GE = K.lade(os.path.join(K.SCR, "gegenprobe_live.json"))
O = R["optionen"]
A = O["A_smartwatch_familie"]
N = R["nach_schnitt_A"]
L = R["leiter"]
MIX = R["zufluss_mix_7_tage"]
kmap = {k["handle"]: k for k in UB["kollektionen"]}


def z(n):
    return f"{n:,}".replace(",", "'")


def pz(a, b):
    return f"{round(100.0 * a / b)} %" if b else "–"


HUB_ID = UB["hub"]["id"]
ZIEL = {"appliedDisjunctively": False, "rules": [{"column": c, "relation": r, "condition": k} for c, r, k in A["regeln"]]}
ALT = SI["regelsatz"]
FIX = A["waisen_vorarbeit_einzel_tag"][0]
FAM = ["smartwatches-wearables", "smartwatches", "fitness-tracker-smartbands", "uhrenarmbaender-smartwatch", "smartwatch-zubehoer", "smarte-brillen-ki"]
SPIEGEL = []
for h in FAM:
    for r in kmap[h]["regeln"]:
        pos = (r["column"], r["relation"], r["condition"])
        SPIEGEL.append({"nicht_bedingung": list(K.nicht_von(r)), "kind": h, "kind_regel_positiv": list(pos), "kind_ist_oder_oder_einzelregel": bool(kmap[h]["angewandt_oder"] or len(kmap[h]["regeln"]) == 1)})
assert [s["nicht_bedingung"] for s in SPIEGEL] == [list(x) for x in A["regeln"][1:]] or sorted(map(tuple, (s["nicht_bedingung"] for s in SPIEGEL))) == sorted(map(tuple, A["regeln"][1:]))

BEISPIELE = ["kopfhoerer-ohrhoerer", "ladegeraete-netzteile", "tastaturen", "bluetooth-lautsprecher-boxen", "beamer-heimprojektoren"]


def kriterien(o):
    """Muss-Kriterien je Option (rein aus den Zahlen)."""
    k = o.get("kern_sort_kategorien")
    t = o["tage_bis_5000"]["stoss_gemessen_11_je_h_alle_bleiben"] if "tage_bis_5000" in o else None
    k1 = o["bleibt"] <= 4000 and t is not None and t >= 5.0
    k2 = o["waisen_teilbaum"] == 0
    if k:
        ben = {n: k[n][1] / k[n][0] for n in BEISPIELE}
        summe = o["kern_summe_alt_neu"][1] / o["kern_summe_alt_neu"][0]
        k4 = min(ben.values()) >= 0.5 and summe >= 0.75
    else:
        k4 = None
    return {"1_reserve_und_tage": k1, "2_keine_waisen": k2, "4_kern": k4}


def zeile_option(key, kurz):
    o = O[key]
    k = kriterien(o)
    kern = o["kern_summe_alt_neu"]
    t = o["tage_bis_5000"]
    return {"id": key, "name": kurz, "regeln": o["anzahl_regeln"], "bleibt": o["bleibt"], "faellt_raus": o["faellt_raus"], "waisen_teilbaum": o["waisen_teilbaum"], "waisen_hauptmenue": o["waisen_hauptmenue"],
            "kern_12_kategorien": f"{kern[1]} von {kern[0]}", "kern_beispiele_prozent": {n: round(100 * o["kern_sort_kategorien"][n][1] / o["kern_sort_kategorien"][n][0]) for n in BEISPIELE},
            "tage_11_je_h_alle_bleiben": t["stoss_gemessen_11_je_h_alle_bleiben"], "tage_11_je_h_realistisch": t["stoss_gemessen_11_je_h_realistisch"], "tage_15_je_h_alle_bleiben": t["spitze_15_je_h_alle_bleiben"],
            "tage_24h": t["rate_24h"], "tage_7d": t["rate_7d_schnitt"], "kriterien": k, "alle_muss_erfuellt": all(v for v in k.values() if v is not None)}


OPT = [zeile_option("A_smartwatch_familie", "A Smartwatch-Familie ausklammern (UND-Umbau, 11 NICHT-Bedingungen)"),
       zeile_option("B2_smartwatch_plus_smarthome", "A+ = A plus Smart Home & smarte Gadgets (Leiter-Stufe 2)"),
       zeile_option("C_nach_anschluss", "B Familie «Nach Anschluss» ausklammern (6 NICHT-Tags anschluss-*)"),
       zeile_option("C2_handy_laden", "C Familie «Handy & Laden» ausklammern"),
       zeile_option("C3_kleinteile", "D Kollektion «Elektronik-Kleinteile» ausklammern"),
       zeile_option("D_typ_uhren", "E Typ Uhren ausklammern (Entscheid 22.10.: klassische Uhren raus)"),
       zeile_option("D2_smart_plus_typ_uhren", "F A plus Typ Uhren (Smartwatches über die Familie, klassische über den Typ)"),
       zeile_option("E_typ_gadget", "G Typ Gadget ausklammern"),
       zeile_option("F_typ_elektronik_nur", "H Hub auf Typ Elektronik einengen")]
G = O["G_regel_elektronik_entfernen"]
H = O["H_nur_sort_regeln_entfernen"]
OPT.append({"id": "G_regel_elektronik_entfernen", "name": "I Regel «Tag elektronik» entfernen (ODER bleibt, Hub = nur die 12 sort-Regeln)", "regeln": 12, "bleibt": G["bleibt"], "faellt_raus": G["faellt_raus"], "waisen_teilbaum": G["waisen_teilbaum"],
            "waisen_hauptmenue": G["waisen_hauptmenue"], "kern_12_kategorien": "1060 von 1060", "tage_11_je_h_alle_bleiben": None,
            "kriterien": {"1_reserve_und_tage": "Zahl ja (1'060), aber kein Zufluss mehr im Hub und 55 von 94 Neuen ohne Kind", "2_keine_waisen": False, "4_kern": True}, "alle_muss_erfuellt": False})
OPT.append({"id": "H_nur_sort_regeln_entfernen", "name": "J alle 12 sort-Regeln entfernen (Hub = nur Tag elektronik)", "regeln": 1, "bleibt": H["bleibt"], "faellt_raus": H["faellt_raus"], "waisen_teilbaum": H["waisen_teilbaum"],
            "waisen_hauptmenue": H["waisen_hauptmenue"], "tage_11_je_h_alle_bleiben": round((5000 - H["bleibt"]) / 264.0, 1),
            "kriterien": {"1_reserve_und_tage": False, "2_keine_waisen": H["waisen_teilbaum"] == 0, "4_kern": None}, "alle_muss_erfuellt": False})
OPT.append({"id": "I_positiver_zusatztag", "name": "K ODER-Regel einengen: UND[elektronik, ein positives Zusatz-Tag] (z. B. trend, neuheit, bild-ok)", "bleibt": "1'532–3'789 je Tag", "waisen_teilbaum": "245 (bild-ok) bis 799 (kategorie-uhr)",
            "kriterien": {"2_keine_waisen": False}, "alle_muss_erfuellt": False})

# Befund-Texte je Option (Kurzurteil)
URTEIL = {
    "A_smartwatch_familie": "erfüllt alle sechs Muss-Kriterien → EMPFOHLEN.",
    "B2_smartwatch_plus_smarthome": "erfüllt alle sechs, schneidet aber 358 Haushaltsgadgets mehr heraus (Kern −9), ohne dass es nötig wäre → Stufe 2 der Leiter, nicht jetzt.",
    "C_nach_anschluss": "verletzt (4): Kopfhörer 15 von 111 (14 %), Lautsprecher 10 von 93 (11 %), Kern nur 525 von 1'060 — «Nach Anschluss» ist eine Querschnitts-Sicht (Bluetooth/USB-C/HDMI), keine Produktgruppe.",
    "C2_handy_laden": "verletzt (1) (4,7 Tage) und (4): Powerbanks 0 von 151, Ladegeräte 0 von 107, kabellos Laden 0 von 176.",
    "C3_kleinteile": "verletzt (1) (4,5 Tage) und (4): «Kleinteile» enthält 128 der 151 Powerbanks und 91 der 107 Ladegeräte.",
    "D_typ_uhren": "verletzt (2): 185 Waisen im Teilbaum (nur im Hauptmenü «Uhren» erreichbar); eine TYPE-Bedingung am Hub würde zudem `produkttyp_vereinheitlichen.sperrgrund` aktivieren («schliesst Uhren aus») und Typwechsel blockieren.",
    "D2_smart_plus_typ_uhren": "verletzt (2): dieselben 185 Waisen; bringt gegenüber A nur −188 zusätzlich.",
    "E_typ_gadget": "verletzt (2): 447 Waisen im Teilbaum (u. a. trends-gadgets), 1 im Hauptmenü; Kern −150 (Tastaturen 23 %).",
    "F_typ_elektronik_nur": "verletzt (2): 649 Waisen; schneidet fast die Hälfte der Ware heraus.",
    "G_regel_elektronik_entfernen": "verletzt (2): 973 Waisen im Teilbaum, 83 im Hauptmenü; im ODER-Modus ist das der EINZIGE Weg unter 4'000 (die Regel allein hat 4'443 Mitglieder).",
    "H_nur_sort_regeln_entfernen": "verletzt (1): bleibt 4'443, nur 201 Luft.",
    "I_positiver_zusatztag": "verletzt (2): kein einziges Zusatz-Tag ist waisenfrei (bester Wert 245 Waisen mit dem technischen Tag bild-ok).",
}
for o in OPT:
    o["urteil"] = URTEIL.get(o["id"], "")

LEITER = [{"stufe": l["stufe"], "familie": l["familie"], "bemerkung": l["bemerkung"], "neue_nicht_bedingungen": l["neue_nicht_bedingungen"], "regeln_gesamt": l["regeln_gesamt"], "bleibt": l["bleibt"],
           "zusaetzlich_raus": l["zusaetzlich_raus"], "waisen_teilbaum": l["waisen_teilbaum"], "kern_12_kategorien_neu": l["kern_summe_neu"], "tage_11_je_h_alle_bleiben": l["tage_11_je_h_alle_bleiben"], "tage_24h": l["tage_24h"]} for l in L]

tA = A["tage_bis_5000"]
SCHRITTE = [
    {"nr": 0, "was": "Vorprüfung (nur lesen)", "wie": "python3 dropship/elektronik-hub-0812/c_pruefen.py --vorher --neu   (frischer Export ~2–3 Minuten, liest die Regeln der 94 Kollektionen, eicht an der Storefront, rechnet den Schnitt und die Waisen)",
     "abbruch_wenn": "Ausgabe «NO-GO»: Hub-Regel nicht mehr die 13 ODER-Tags (jemand hat sie geändert → neu planen); Hub schon ≤ 4'000; Waisen ≠ 0 nach Vorarbeit-Tag; Kalibrierung weicht > 3 ab; 2. Bulk-Abfrage läuft."},
    {"nr": 1, "was": "Sicherung der alten Regel", "wie": "c_sicherung_hub_regel_vorher.json liegt schon (13 ODER-Regeln, gelesen 08.12. 04:59 UTC, nie überschreiben). Zusätzlich schreibt filtergrenze_reparieren.sichern() beim Schreiben den Schlüssel «elektronik-technik@<UTC>» in dropship/_filtergrenze_regeln_alt.json.",
     "abbruch_wenn": "Sicherungsdatei unlesbar (sichern() verweigert das Überschreiben) → Datei erst heilen."},
    {"nr": 2, "was": "Vorarbeit: EIN Einzel-Produkt-Tag", "wie": f"tagsAdd(id: \"{FIX['id']}\", tags: [\"elektronik\"]) — «{FIX['titel']}» (Typ {FIX['typ']}) steht heute nur über sort-smart-home-geraete im Hub und in KEINEM Kind (live mit inCollection an allen 93 Kindern geprüft); mit dem Tag bleibt es im Hub. Rücklesen: Tags enthalten elektronik, inCollection(Hub) = true.",
     "abbruch_wenn": "userErrors nicht leer oder Rücklesen ohne das Tag."},
    {"nr": 3, "was": "Code-Änderungen umsetzen und testen (Abschnitt 6)", "wie": "filtergrenze_reparieren.py, filtergrenze_wache.py, tools/elektronik_filter_wache.py; danach die drei --selbsttest (alle grün, Mutanten erkannt) und `python3 tools/taegliche_pruefungen.py` unverändert grün.",
     "abbruch_wenn": "ein Selbsttest rot ist: nicht schreiben."},
    {"nr": 4, "was": "Trockenlauf des Werkzeugs", "wie": "NUR=elektronik-technik EXPORT=<Scratchpad>/c0812/katalog.json python3 automation/filtergrenze_reparieren.py   (druckt Regeln 13 → 12 (UND), Schätzung, Waisen 0, Bedingungsliste)",
     "abbruch_wenn": f"Schätzung ausserhalb {z(3300)}–{z(3700)} oder Waisen > 0."},
    {"nr": 5, "was": "Schreiben (EINE Operation)", "wie": "SCHARF=1 NUR=elektronik-technik EXPORT=… python3 automation/filtergrenze_reparieren.py → sichern → collectionUpdate(ruleSet = ziel_regel) → Rücklesen mit gleich() → Warten auf die Neuberechnung bis der Admin-Zähler (aktiv) in der Spanne liegt und zweimal gleich ist (bis 12 Minuten). NIE ein zweites Mal schreiben, wenn der Lauf durch einen Container-Neustart abbricht: erst die Live-Regel lesen (c_pruefen.py --nachher).",
     "abbruch_wenn": "Rücklesen weicht ab → sofort Rückweg (Abschnitt 9)."},
    {"nr": 6, "was": "Nachprüfung (nur lesen)", "wie": "python3 dropship/elektronik-hub-0812/c_pruefen.py --nachher   (frischer Export, Live-Regel = ziel_regel, Admin- und Storefront-Zähler gegen die Export-Rechnung, Waisen 0, Kern, Kinder-Zähler) und python3 tools/elektronik_filter_wache.py --messen (Hub ≤ 4'000, Filter vorhanden), --pruefen (Zeile «ELEKTRONIK-FILTER: ok»).",
     "abbruch_wenn": "Ausgabe «ROLLBACK» (Abschnitt 9)."},
    {"nr": 7, "was": "Sichtprüfung über WebFetch (nicht über Screenshot von unserer IP)", "wie": "WebFetch https://luxestyle.ch/collections/elektronik-technik: Seite 1 zeigt 24 Karten, keine Smartwatch/Fitnessband; Filter vorhanden; «Smartwatches & Wearables» im Menü weiter erreichbar (Stichprobe /collections/smartwatches-wearables).",
     "abbruch_wenn": "Seite leer oder fehlerhaft."},
    {"nr": 8, "was": "Doku + Journal + CLAUDE.md-Einzeile (Abschnitt 8) und Nachmessungen vormerken", "wie": "Journal oben (08.12. «Hub-Schnitt»), eine Einzeile im Index «Jüngste Lehren», UNTERKATEGORIEN-Entscheid; Nachmessung per send_later: +1 Stunde, 09.12. 09:00 UTC, 11.12. 09:00 UTC (7-Tage-Tempo), 15.12.: Hub-Zahl (Storefront und Admin), Waisen, Tempo.",
     "abbruch_wenn": ""}]

CODE = [
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "Z. 44–49 (PLAN) und danach neuer Block", "was": "PLAN[\"elektronik-technik\"] = (\"und\", HUB_REGELN) mit den 12 Tripeln aus c_plan.json «ziel_regel»; dazu die Konstanten HUB, HUB_SPIEGEL (NICHT-Bedingung → Kind + positive Kind-Regel, 11 Zeilen aus «spiegel»), VORARBEIT_TAGS = {HUB: [(\"gid://shopify/Product/15523186475393\", \"elektronik\")]}, ERWARTET_SPANNE = {HUB: (3300, 3700)}. Kommentar: «Hub-Regel schreibt NUR dieses Werkzeug; NICHT in kategorie_rein_2.CFG aufnehmen».",
     "test": "selbsttest: PLAN-Tripel gegen ziel_regel (gleich()), HUB_SPIEGEL deckt jede NICHT-Bedingung ab."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "Z. 86–114 zaehle_export()", "was": "TITLE-Spalte auswerten (Teilstring ohne Gross/Klein; CONTAINS/EQUALS positiv, NOT_CONTAINS/NOT_EQUALS negiert) — heute liefert trifft() für TITLE None, die Schätzung wird «?» und das Tor «schaetz is not None and …» (Z. 383) läuft dann OHNE Prüfung durch. Pfad aus Umgebung EXPORT (Vorgabe /tmp/export.jsonl ist vom 07.12. 20:03); zusätzlich das Format von a_export.py (.json mit {produkte:[…]}) lesen. Ist die Schätzung bei einem PLAN-Eintrag vom Typ «und» None → NICHT schreiben (fail-closed).",
     "test": "selbsttest L: TITLE enthält/nicht enthält, Gross/klein, UND-Satz mit TITLE+TAG; Mutant «TITLE ignoriert» wird erkannt."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "nach verwaist() (Z. 189): neue Funktion hub_waisen(gql, handle, satz, items=None)", "was": "Waisen-Tor für TAG-Regeln, das ohne `tag:`-Suche auskommt (die Admin-Suche kombiniert tag: nicht mit collection_id:, Befund A/B): Kinder-IDs wie verwaist() aus dem Menü-Teilbaum (ohne Hub), dann products(query: \"collection_id:<Hub> status:active -collection_id:<K1> … -collection_id:<K93>\") seitenweise (id, title, productType, tags) → clientseitig den neuen Regelsatz (TAG/TITLE/TYPE, UND/ODER) auswerten; Treffer = «fällt nicht durch die Regel» = würde ohne Kind aus dem Hub fallen → (Anzahl, Beispiele) oder None (Menü/Teilbaum unlesbar). Heute (vor dem Schnitt) liefert es 979 «ohne Kind», davon 1 durchfallend (ohne Vorarbeit-Tag), 0 mit.",
     "test": "selbsttest M: reine Auswertefunktion ausserhalb_regel(produkte, satz) mit Attrappen (ein Produkt ohne elektronik-Tag → 1; mit → 0; Titel «Smartwatch» ohne Kind → 1); Mutant «Waisen ignoriert» wird erkannt."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "hauptlauf() Z. 287–414", "was": "(a) Zeile 332: Umgebungsvariable NUR (Handles, Komma) → andere PLAN-Einträge und die Schritte 1–2 (KIND_ERWEITERN, typ_korrigieren) überspringen. (b) Im Zweig art == \"und\" nach Z. 344: Vorarbeit-Tags aus VORARBEIT_TAGS (nur SCHARF, idempotent: nur ergänzen, wenn fehlt; Rücklesen; Fehler zählen), dann hub_waisen() — None oder > 0 → «⛔ … nicht geschrieben», fehler += 1, continue. (c) Z. 373: die Prüfung «n <= GRENZE − RESERVE_MIN → nichts zu tun» bleibt. (d) Z. 400–409: die Warteschleife bricht heute bei `st2[3] <= GRENZE − 100` ab — für den Hub (4'644 < 4'900) wäre das SOFORT erfüllt, bevor Shopify neu gerechnet hat (Ausgabe «4644 → 4644») → für Handles in ERWARTET_SPANNE: warten, bis lo ≤ n ≤ hi UND zwei Messungen hintereinander gleich sind (15-s-Takt, höchstens 48 Mal), sonst «⚠️ Neuberechnung nicht eingetroffen → Rückweg» und Exit 1.",
     "test": "selbsttest N: reine Funktion in_spanne(verlauf, lo, hi) (4644,4644 → nein; 3470,3425,3425 → ja); Mutant «alte Abbruchbedingung» wird erkannt."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "zurueck() Z. 417–443", "was": "Handles aus der Befehlszeile (`--zurueck elektronik-technik`) — sonst stellt der Aufruf die jüngste Sicherung ALLER PLAN-Handles wieder her (fur-ihn, schmuck-uhren, wohnen-dekoration würden mit zurückgedreht). Reine Funktion waehle_sicherungen(alt, handles).",
     "test": "selbsttest O: Auswahl nach Handle, jüngster Zeitstempel; Mutant «alle Handles» wird erkannt."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "selbsttest() Z. 446–557 und Kopf-Docstring", "was": "Fallgruppen L–O und je ein Mutant (TITLE ignoriert, Waisen-Auswertung ignoriert, alte Warte-Bedingung, Rückweg ohne Handle-Filter); Docstring: Absatz «Hub 08.12.2026» mit Verweis auf dropship/elektronik-hub-0812/c_plan.md; die Zahl «11 Fallgruppen» in der Erfolgsmeldung anpassen.", "test": "python3 automation/filtergrenze_reparieren.py --selbsttest → «SELBSTTEST OK»"},
    {"datei": "automation/filtergrenze_wache.py", "stelle": "Z. 25 (WARN), bewerte() Z. 31–60, main() Z. 79–118, schreibe_stand() Z. 70–78, selbsttest() Z. 119–188", "was": "(a) Schwellen je Handle: SCHWELLE = {\"elektronik-technik\": (4000, 4300)} (ℹ️ ab 4'000 = Reserve von 1'000 aufgebraucht → Stufe 2 der Leiter vorbereiten; ⚠️ ab 4'300 = Stufe 2 JETZT); alle anderen Handles bleiben bei WARN=4'800. (b) Spiegel-Prüfung: für PLAN-Einträge mit HUB_SPIEGEL jede NICHT-Bedingung gegen das live gelesene Kind prüfen (Kind vorhanden, Smart-Kollektion, ODER-Satz oder Einzelregel, positive Gegenbedingung enthalten, Kind im Menü-Teilbaum des Hubs) und die Live-Regel des Hubs gegen den PLAN (gleich()) → stand[\"regel_drift\"] = {handle: [Befunde]}; bewerte() meldet «⚠️ FILTERGRENZE-REGEL: elektronik-technik …» (Drift zählt vor ℹ️, nach der Grenzüberschreitung). Damit bleibt «keine Waisen» auch dann gesichert, wenn suchbegriff_kollektionen.py oder ein Handwerkzeug die Regel eines Familien-Kindes verändert.",
     "test": "selbsttest: Fälle für 3'999 (schweigt), 4'000 (ℹ️), 4'299 (ℹ️), 4'300 (⚠️-Text nennt Stufe 2), Drift (⚠️), Drift None (nicht prüfbar → ℹ️, nie still ok); Mutanten: Schwelle ignoriert, Drift ignoriert."},
    {"datei": "tools/elektronik_filter_wache.py", "stelle": "Z. 42 (WARN_HUB), bewerte() Z. 170–173, zeile() Z. 190–194, selbsttest() Z. 255–337", "was": "WARN_HUB 4800 → 4300 (gleiche Grenze wie filtergrenze_wache.SCHWELLE), neu INFO_HUB = 4000; ab INFO_HUB hängt zeile() « · ℹ️ Reserve unter 1'000» an, ab WARN_HUB bleibt die ⚠️-Meldung, Text verweist auf c_plan.md «Leiter». Selbsttest: die festen Zahlen 4641/4799/4800/4900 durch 3425/3999/4000/4299/4300/4900 ersetzen; die Prüfungen «ok-Fall» und «ok-Zeile» (heute 4'641) auf 3'425; Zahl der Prüfungen in der Erfolgsmeldung (heute 26) anpassen.",
     "test": "python3 tools/elektronik_filter_wache.py --selbsttest → 0 Fehler"},
    {"datei": "automation/kategorie_rein_2.py", "stelle": "Kommentar über CFG (Z. ~106)", "was": "nur ein Kommentar: «elektronik-technik NIEMALS in CFG aufnehmen — die Hub-Regel verwaltet filtergrenze_reparieren.PLAN (UND-Umbau 08.12.2026); ein CFG-Eintrag machte den Tageslauf zum Schreiber der Regel und würde den Schnitt binnen 24 h überschreiben» (Lehre 01.12. sub-baby-kids).", "test": "keiner (Kommentar)"},
    {"datei": "automation/cj_category_fill.mjs, cj_trending_import.mjs, suchbegriff_kollektionen.py, gruppenstempel_typ.py, produkttyp_vereinheitlichen.py, fixer_keepalive.sh", "stelle": "keine", "was": "KEINE Änderung nötig (begründet in Abschnitt 10): Zufluss-Tag `elektronik` bleibt (die NICHT-Bedingungen greifen bei der Mitgliedschaftsrechnung, nicht beim Import); der Feeder hängt Tags nur an (nie entfernt er Bedingungen) und der Wächter prüft die Spiegelung täglich; die neue Regel hat KEINE TYPE-Bedingung, produkttyp_vereinheitlichen.typ_regeln() nimmt den Hub deshalb nicht auf; die Wächter-Kette im Aufseher ist schon verdrahtet (Z. 1830–1839 und tools/taegliche_pruefungen.py Z. 57/59), kein Neustart des Aufsehers nötig (nur Python-Dateien ändern sich).", "test": "—"}]

DOKU = [
    {"datei": "GEDAECHTNIS-JOURNAL.md (oben)", "was": "Abschnitt 08.12. «Hub Elektronik & Technik unter 4'000»: Zahlen (4'644 → 3'425, Waisen 0, Kern 81 %), die vier Lehren: (1) ODER-Modus kann nur über das Entfernen von `elektronik` unter 4'000 → 973 Waisen, also UND-Umbau; (2) Admin-Suche tag: nicht mit collection_id: kombinierbar → Waisen per Export oder hub_waisen(); (3) Waisen-frei nur über Gruppen, deren NICHT-Bedingungen die Regeln eines Kindes spiegeln; (4) Warteschleife des Werkzeugs war für Zähler unter 4'900 wirkungslos."},
    {"datei": "CLAUDE.md (Index «Jüngste Lehren»)", "was": "eine Einzeile 08.12. «Hub Elektronik & Technik 4'644 → 3'425 …» mit Verweis aufs Journal; CLAUDE.md bleibt unter ~70 KB (sonst älteste Einzeilen ins Journal verschieben)."},
    {"datei": "dropship/UNTERKATEGORIEN-2026-10-22.md (Abschnitt OFFEN)", "was": "Entscheid «klassische Uhren (~400) aus Elektronik & Technik» nachtragen: ENTSCHIEDEN 08.12. (Betreiber hat delegiert): bleiben im Hub (188 Uhren ausserhalb des Smartwatch-Teilbaums, 167 davon klassisch; Entfernen schafft 185 Waisen im Teilbaum und bringt nur 4 % Luft); Smartwatches (780 Typ Uhren) verlassen den Hub über die Familie. Wiedervorlage, falls Leiter-Stufe 3 erreicht wird."},
    {"datei": "dropship/_filtergrenze_regeln_alt.json", "was": "entsteht durch sichern(): Schlüssel «elektronik-technik@<UTC>» = die 13 ODER-Regeln (nicht von Hand ändern)."},
    {"datei": "dropship/elektronik-hub-0812/ (dieser Ordner)", "was": "bleibt als Beleg: c_plan.md/.json, c_rechnung.json, c_sicherung_hub_regel_vorher.json, Skripte c_*.py; nach dem Schnitt c_nachher.md (Ergebnis von c_pruefen.py --nachher und Nachmessungen) ergänzen."},
    {"datei": "brain/vault/Fallen/Schnitt-an-einer-Eltern-Regel-….md", "was": "Nachtrag: Waisen-Prüfung für TAG-Regeln = Export oder hub_waisen(), nie `tag:` + `collection_id:`; ODER-Satz über 4'000 geht nur mit UND-Umbau; Hub-Regel hat KEINEN Tages-Schreiber (nachgeprüft 08.12.)."}]

WAECHTER = {"hub_zaehler": "tools/elektronik_filter_wache.py --pruefen (Storefront, täglich im Aufseher via taegliche_pruefungen): ℹ️ ab 4'000, ⚠️ ab 4'300 (vorher ⚠️ erst ab 4'800 = 0,7 Tage Luft bei 11 je Stunde, bei Tageslauf zu spät).",
            "hub_admin": "automation/filtergrenze_wache.py (Admin, täglich im Aufseher Z. 1830–1839): gleiche Schwellen je Handle + Spiegel-Prüfung + Regel-Drift; schreibt dropship/_filtergrenze_stand.json (Ampelzeile «FILTERGRENZE: …»).",
            "reaktion": "ℹ️ → Leiter-Stufe 2 vorbereiten (NICHT-Bedingungen stehen in c_plan.json «leiter»; Trockenlauf mit dem Werkzeug); ⚠️ → Stufe 2 am selben Tag schreiben (gleiches Verfahren wie Schritte 2–7, Sicherung vorher); ⚠️ FILTERGRENZE-REGEL → Drift klären (wer hat das Kind oder den Hub verändert?), Hub-Regel notfalls mit dem Werkzeug wieder auf den PLAN setzen.",
            "takt_hinweis": "Die Verbesserungsrunde (alle 4 h) liest die Ampelzeilen mit; bei Burst-Tempo (11 je Stunde) sind zwischen ℹ️ (4'000) und 5'000 noch 3,8 Tage, zwischen ⚠️ (4'300) und 5'000 noch 2,7 Tage."}

RUECKWEG = {"quelle_regel": "dropship/elektronik-hub-0812/c_sicherung_hub_regel_vorher.json (Feld «regelsatz» = die 13 ODER-Tag-Regeln) und dropship/_filtergrenze_regeln_alt.json Schlüssel «elektronik-technik@…»",
            "befehl_werkzeug": "SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck elektronik-technik   (nach Code-Änderung zurueck() mit Handle-Filter)",
            "befehl_ohne_werkzeug": "python3 - <<'EOF'\nimport json, sys\nsys.path.insert(0, 'automation')\nfrom shop_gql import gql\nalt = json.load(open('dropship/elektronik-hub-0812/c_sicherung_hub_regel_vorher.json'))\nr = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{ruleSet{appliedDisjunctively rules{column relation condition}}} userErrors{message}}}', {'i': {'id': alt['id'], 'ruleSet': alt['regelsatz']}})\nprint(json.dumps(r['data']['collectionUpdate'], ensure_ascii=False)[:600])   # userErrors leer, 13 Regeln, appliedDisjunctively true\nEOF",
            "danach": "Neuberechnung abwarten (bis 12 Minuten), python3 dropship/elektronik-hub-0812/c_pruefen.py --rueckweg (Hub wieder 13 ODER-Regeln, Zähler ≈ alter Stand); das Vorarbeit-Tag am Rolladenmotor darf stehen bleiben (im ODER-Hub wirkungslos, harmlos).",
            "ausloeser": ["Rücklesen der Regel weicht ab (gleich() false)", "Admin-Zähler (aktiv) liegt nach 12 Minuten nicht in der Spanne 3'300–3'700 oder ändert sich noch (hängende Neuberechnung → danach nur Neuanlage über kollektion_neu_anlegen.py möglich, Menüpunkte des Hubs sind URL-basiert und bleiben gültig)",
                          "c_pruefen.py --nachher meldet Waisen > 0, Kern < 75 % oder eine Kalibrierabweichung > 5", "Storefront-Seite 1 leer oder Filter fehlen"],
            "dauer": "Regelschreiben ≈ 1 Sekunde, Neuberechnung ≈ 1–12 Minuten; Kunden sehen in der Zwischenzeit eine teilweise berechnete Hub-Seite (keine Fehlerseite)."}

EXEC = {"hub_handle": "elektronik-technik", "hub_id": HUB_ID, "alt_regel": ALT, "ziel_regel": ZIEL,
        "vorarbeit_tags": [{"produkt_id": FIX["id"], "handle": FIX["handle"], "titel": FIX["titel"], "tag": "elektronik"}],
        "spiegel": SPIEGEL,
        "grenzen": {"max_sichtbar_nachher": 4000, "min_sichtbar_nachher": 3000, "spanne_admin_aktiv": [3300, 3700], "max_abweichung_export_live": 5, "kern_min_summe_prozent": 75, "kern_beispiele_min_prozent": 50,
                    "kern_beispiele": BEISPIELE, "warte_max_minuten": 12, "kalibrierung_max_abweichung": 3},
        "erwartung_export_0440": {"sichtbar_nachher": N["sichtbar"], "faellt_raus": A["faellt_raus"], "waisen_teilbaum": 0, "waisen_hauptmenue": 0, "admin_alle_status_vorher": N["alle_status_vorher"],
                                  "admin_alle_status_nachher": N["alle_status_nachher"], "waechter_summe_schaetzung": N["waerter_summe_schaetzung"], "kern": N["kern_summe_alt_neu"]}}

EMPF = ("Option A: Hub-Regel von ODER (13 Tag-Regeln) auf UND umbauen — Tag elektronik UND NICHT (die 11 Bedingungen der Familie «Smartwatches & Wearables»); dazu 1 Einzel-Tag am Rolladenmotor. "
        f"{z(O['A_smartwatch_familie']['bleibt'] + 1219)} → {z(A['bleibt'])} sichtbar, Waisen 0, Kern 860/1'060, {tA['stoss_gemessen_11_je_h_alle_bleiben']} Tage bis 5'000 beim Stosstempo.")

PLAN_JSON = {"stand": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "auftrag": "C PLAN — Hub «Elektronik & Technik» dauerhaft unter die Filtergrenze (08.12.2026), NUR lesen und rechnen",
             "ausfuehren": True, "grund_wenn_nicht": "", "empfehlung": EMPF, "empfohlene_option": "A_smartwatch_familie",
             "daten_stand": {"export": R["stand_export"], "unterbaum": R["stand_unterbaum"], "storefront": R["stand_storefront"]},
             "messvorschrift": {"sichtbar": "aktiv UND im Onlineshop veröffentlicht (alle bis auf 1 aktives Produkt sind es); Kundensicht = Storefront (Eichung: berechnet 4'644 = Storefront 4'644, 0 Abweichung)",
                                "tage_bis_5000": "(5'000 − sichtbar_nachher) / Zuwachs je Tag. Streng: 11 je Stunde (gemessen) = 264/Tag und ALLE Neuzugänge bleiben im Hub; ausserdem realistisch (Anteil der Neuzugänge der letzten 7 Tage, der nach den NICHT-Bedingungen bleibt: 74 von 94), 24-h-Tempo (42 im Rest), 7-Tage-Schnitt (74/7)",
                                "waisen": "sichtbar im alten Hub, nicht im neuen Hub, in keiner der 93 anderen Kollektionen des Menü-Teilbaums «Elektronik»; eigene Neuberechnung aus dem Export + Gegenprobe mit Shopifys Live-Mitgliedschaft",
                                "kern": "die 12 Kategorien, aus denen die alte Hub-Regel gebaut wurde (sort-powerbanks … sort-konsolen-zubehoer-ladestationen, 1'060 Produkte); Beispiele Kopfhörer, Ladegeräte, Tastaturen, Lautsprecher, Beamer je ≥ 50 %, alle 12 zusammen ≥ 75 %"},
             "ausgangslage": {"kalibrierung": R["kalibrierung"], "tempo_hub_alt": R["tempo_hub_alt"], "stoss_je_stunde": R["tempo_stoss_je_stunde"], "zufluss_mix_7_tage": MIX},
             "optionen": OPT, "kriterien_empfohlene_option": {
                 "1": f"sichtbar {z(A['bleibt'])} ≤ 4'000; Tage bis 5'000: {tA['stoss_gemessen_11_je_h_alle_bleiben']} (11/h, alle bleiben) · {tA['stoss_gemessen_11_je_h_realistisch']} (11/h realistisch) · {tA['spitze_15_je_h_alle_bleiben']} (15/h, alle bleiben) · {tA['rate_24h']} (24 h) · {tA['rate_7d_schnitt']} (7 T)",
                 "2": "Waisen 0 im Teilbaum Elektronik und 0 im Hauptmenü (eigene Rechnung; live gegengeprüft: 1'019 ausgeklammerte Produkte mit Tag elektronik stehen alle in den 6 Familien-Kindern, 199 von 200 Produkten ohne Tag in den sort-Kindern, das 200. (WLAN-Schalter) live in wlan-geraete; die eine echte Waise (Rolladenmotor) bekommt das Vorarbeit-Tag)",
                 "3": "kein Tages-Schreiber der Hub-Regel (eigene Suche Arbeitsbaum + origin/main); PLAN-Eintrag + Rückweg im Werkzeug, Wächter für Drift und Spiegelung der Familien-Kinder, kategorie_rein_2-Hinweis; keine TYPE-Bedingung → produkttyp_vereinheitlichen unberührt",
                 "4": f"12 Kern-Kategorien: {N['kern_summe_alt_neu'][1]} von {N['kern_summe_alt_neu'][0]} bleiben; Familien-Bedingungen nehmen KEIN Kern-Produkt heraus (alle 12: 0 Verlust), der Rest (200) ist die UND-Nebenwirkung (Mitglieder nur über sort-Tag, alle in ihrem Kind erreichbar)",
                 "5": "Sicherung c_sicherung_hub_regel_vorher.json + _filtergrenze_regeln_alt.json, Rückweg per --zurueck <Handle> oder 12-Zeilen-Skript, Auslöser definiert",
                 "6": "1 Regeländerung an 1 Kollektion + 1 Einzel-Tag; keine Massen-Tag-Änderung, kein Menü-, Text- oder Importer-Eingriff"},
             "ausfuehrung": EXEC, "schritte": SCHRITTE, "code_aenderungen": CODE, "doku_aenderungen": DOKU, "waechter": WAECHTER, "rueckweg": RUECKWEG, "leiter": LEITER,
             "kern_nach_schnitt": N["kern_12_kategorien_alt_neu"], "zusammensetzung_nach_schnitt": {"typ": N["typ_rest"], "google_kategorie_ebene3": N["google_kategorie_ebene3_rest"]},
             "unabhaengigkeit": "Alle Zahlen sind aus dem frischen Export (08.12. 04:40 UTC) selbst gerechnet; Eichung an der Storefront und an 3 Live-Kollektionen mit NOT_CONTAINS (15/127/929 = Admin); a_mitglieder.json wurde nicht übernommen, nur gegengelesen (alle Zahlen identisch).",
             "gegenprobe_live": GE}
json.dump(PLAN_JSON, open(os.path.join(HIER, "c_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("c_plan.json geschrieben,", os.path.getsize(os.path.join(HIER, "c_plan.json")), "Bytes")
