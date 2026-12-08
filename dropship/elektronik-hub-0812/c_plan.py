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


def d(x):
    """Zahl mit Dezimalkomma (Hausschreibweise)."""
    return str(x).replace(".", ",")


FS = R["familien_suche"]
OS = R["optional_sort_only_tags"]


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
    k3 = "bedingt" if o.get("id", "") in ("D_typ_uhren", "D2_smart_plus_typ_uhren", "E_typ_gadget", "F_typ_elektronik_nur") else True   # TYPE-Bedingung am Hub → Sperre in produkttyp_vereinheitlichen
    k6 = o["anzahl_regeln"] <= 15
    if k:
        ben = {n: k[n][1] / k[n][0] for n in BEISPIELE}
        summe = o["kern_summe_alt_neu"][1] / o["kern_summe_alt_neu"][0]
        k4 = min(ben.values()) >= 0.5 and summe >= 0.75
    else:
        k4 = None
    return {"1_reserve_und_tage": k1, "2_keine_waisen": k2, "3_ueberlebt": k3, "4_kern": k4, "6_klein": k6}


def zeile_option(key, kurz):
    o = dict(O[key], id=key)
    k = kriterien(o)
    kern = o["kern_summe_alt_neu"]
    t = o["tage_bis_5000"]
    return {"id": key, "name": kurz, "regeln": o["anzahl_regeln"], "bleibt": o["bleibt"], "faellt_raus": o["faellt_raus"], "waisen_teilbaum": o["waisen_teilbaum"], "waisen_hauptmenue": o["waisen_hauptmenue"],
            "kern_12_kategorien": f"{z(kern[1])} von {z(kern[0])}", "kern_beispiele_prozent": {n: round(100 * o["kern_sort_kategorien"][n][1] / o["kern_sort_kategorien"][n][0]) for n in BEISPIELE},
            "tage_11_je_h_alle_bleiben": t["stoss_gemessen_11_je_h_alle_bleiben"], "tage_11_je_h_realistisch": t["stoss_gemessen_11_je_h_realistisch"], "tage_15_je_h_alle_bleiben": t["spitze_15_je_h_alle_bleiben"],
            "tage_24h": t["rate_24h"], "tage_7d": t["rate_7d_schnitt"], "kriterien": k, "alle_muss_erfuellt": all(v is True for kk, v in k.items() if kk != "6_klein") and k["6_klein"]}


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
            "waisen_hauptmenue": G["waisen_hauptmenue"], "kern_12_kategorien": "1'060 von 1'060", "tage_11_je_h_alle_bleiben": None,
            "kriterien": {"1_reserve_und_tage": "Zahl ja (1'060), aber kein Zufluss mehr im Hub und 55 von 94 Neuen ohne Kind", "2_keine_waisen": False, "3_ueberlebt": True, "4_kern": True, "6_klein": True}, "alle_muss_erfuellt": False})
OPT.append({"id": "H_nur_sort_regeln_entfernen", "name": "J alle 12 sort-Regeln entfernen (Hub = nur Tag elektronik)", "regeln": 1, "bleibt": H["bleibt"], "faellt_raus": H["faellt_raus"], "waisen_teilbaum": H["waisen_teilbaum"],
            "waisen_hauptmenue": H["waisen_hauptmenue"], "tage_11_je_h_alle_bleiben": round((5000 - H["bleibt"]) / 264.0, 1),
            "kriterien": {"1_reserve_und_tage": False, "2_keine_waisen": H["waisen_teilbaum"] == 0, "3_ueberlebt": True, "4_kern": None, "6_klein": True}, "alle_muss_erfuellt": False})
OPT.append({"id": "L_familien_ohne_smartwatch", "name": "L Familien-Kombination OHNE Smartwatch-Familie (erschöpfende Suche über alle 65'536 Teilmengen der 16 Menü-Familien)", "regeln": 1 + FS["mindestzahl_nicht_bedingungen_ohne_smartwatch"],
            "bleibt": "≈ 3'670", "faellt_raus": None, "waisen_teilbaum": 0, "waisen_hauptmenue": 0, "kern_12_kategorien": "≈ 76 %", "tage_11_je_h_alle_bleiben": 5.0,
            "kriterien": {"1_reserve_und_tage": True, "2_keine_waisen": True, "3_ueberlebt": True, "4_kern": True, "6_klein": False}, "alle_muss_erfuellt": False})
OPT.append({"id": "M_neues_kollektionsmodell", "name": "M Neues Kollektions-Modell (Shopify ab API 2026-07: mehrere Quellen = UND-Regel ∪ 12 sort-Tags, oder Sammlungs-Quelle mit Ausschluss der Smartwatch-Kinder)", "regeln": "–", "bleibt": z(OS["alle_200"]["hub_nachher"]),
            "faellt_raus": None, "waisen_teilbaum": 0, "waisen_hauptmenue": 0, "kern_12_kategorien": "1'060 von 1'060", "tage_11_je_h_alle_bleiben": OS["alle_200"]["tage_11_je_h"],
            "kriterien": {"1_reserve_und_tage": True, "2_keine_waisen": True, "3_ueberlebt": False, "4_kern": True, "6_klein": False}, "alle_muss_erfuellt": False})
OPT.append({"id": "I_positiver_zusatztag", "name": "K ODER-Regel einengen: UND[elektronik, ein positives Zusatz-Tag] (z. B. trend, neuheit, bild-ok)", "bleibt": "1'532–3'789 je Tag", "waisen_teilbaum": "245 (bild-ok) bis 799 (kategorie-uhr)",
            "kriterien": {"2_keine_waisen": False, "3_ueberlebt": True, "6_klein": True}, "alle_muss_erfuellt": False})

# Befund-Texte je Option (Kurzurteil)
URTEIL = {
    "A_smartwatch_familie": "erfüllt alle sechs Muss-Kriterien → EMPFOHLEN.",
    "B2_smartwatch_plus_smarthome": "erfüllt (1)–(5), aber 22 statt 12 Regeln und 358 Haushaltsgadgets mehr heraus (Kern −9), ohne dass es nötig wäre → Stufe 2 der Leiter, nicht jetzt.",
    "C_nach_anschluss": "verletzt (4): Kopfhörer 15 von 111 (14 %), Lautsprecher 10 von 93 (11 %), Kern nur 525 von 1'060 — «Nach Anschluss» ist eine Querschnitts-Sicht (Bluetooth/USB-C/HDMI), keine Produktgruppe.",
    "C2_handy_laden": "verletzt (1) (4,7 Tage) und (4): Powerbanks 0 von 151, Ladegeräte 0 von 107, kabellos Laden 0 von 176.",
    "C3_kleinteile": "verletzt (1) (4,5 Tage) und (4): «Kleinteile» enthält 128 der 151 Powerbanks und 91 der 107 Ladegeräte.",
    "D_typ_uhren": "verletzt (2): 185 Waisen im Teilbaum (nur im Hauptmenü «Uhren» erreichbar); eine TYPE-Bedingung am Hub würde zudem `produkttyp_vereinheitlichen.sperrgrund` aktivieren («schliesst Uhren aus») und Typwechsel blockieren.",
    "D2_smart_plus_typ_uhren": "verletzt (2): dieselben 185 Waisen; bringt gegenüber A nur −188 zusätzlich.",
    "E_typ_gadget": "verletzt (2): 447 Waisen im Teilbaum (u. a. trends-gadgets), 1 im Hauptmenü; Kern −150 (Tastaturen 23 %).",
    "F_typ_elektronik_nur": "verletzt (2): 649 Waisen; schneidet fast die Hälfte der Ware heraus.",
    "G_regel_elektronik_entfernen": f"verletzt (2): {G['waisen_teilbaum']} Waisen im Teilbaum, {G['waisen_hauptmenue']} im Hauptmenü (04:40: 973/83); im ODER-Modus ist das der EINZIGE Weg unter 4'000 (die Regel allein hat 4'443 Mitglieder).",
    "H_nur_sort_regeln_entfernen": "verletzt (1): bleibt 4'443, nur 201 Luft.",
    "L_familien_ohne_smartwatch": f"erfüllt (1), (2), (4) nur mit mindestens {FS['mindestzahl_familien_ohne_smartwatch']} Familien ({FS['mindestzahl_nicht_bedingungen_ohne_smartwatch']}+ NICHT-Bedingungen, u. a. Kamera/Foto/Drohnen, Sicherheit, Strom/Batterien, Smart Home): verletzt (6) und nimmt Kerngeräte heraus — {FS['ohne_smartwatch_familie']} solcher Teilmengen von {FS['reserve_und_kern']} gültigen.",
    "M_neues_kollektionsmodell": "vermiede die UND-Nebenwirkung (200 Produkte) — verworfen wegen (3): Kollektionen mit neuen Funktionen (mehrere Quellen, Sammlungs-Quellen) liefern Apps auf API 2026-04 und älter «404 Not Found» (Shopify-Doku «Use the new collections model»); ALLE unsere Werkzeuge laufen auf 2026-01 (automation/shop_gql.py, kaufwille_zeile.py, Wächter) und sähen den Hub nicht mehr (collectionByIdentifier = null → Wächter überspringen ihn still). Nicht jetzt; erst nach einer geprüften Heraufsetzung der API-Version aller Helfer.",
    "I_positiver_zusatztag": "verletzt (2): kein einziges Zusatz-Tag ist waisenfrei (bester Wert 245 Waisen mit dem technischen Tag bild-ok).",
}
for o in OPT:
    o["urteil"] = URTEIL.get(o["id"], "")

OPT.sort(key=lambda o: (o["name"][0], 1 if o["name"][1:2] == "+" else 0))

LEITER = [{"stufe": l["stufe"], "familie": l["familie"], "bemerkung": l["bemerkung"], "neue_nicht_bedingungen": l["neue_nicht_bedingungen"], "regeln_gesamt": l["regeln_gesamt"], "bleibt": l["bleibt"],
           "zusaetzlich_raus": l["zusaetzlich_raus"], "waisen_teilbaum": l["waisen_teilbaum"], "kern_12_kategorien_neu": l["kern_summe_neu"], "tage_11_je_h_alle_bleiben": l["tage_11_je_h_alle_bleiben"], "tage_24h": l["tage_24h"]} for l in L]

tA = A["tage_bis_5000"]
SCHRITTE = [
    {"nr": 0, "was": "Code-Änderungen umsetzen und testen (Abschnitt 6) — offline, im Shop wird nichts geschrieben", "wie": "filtergrenze_reparieren.py, filtergrenze_wache.py, tools/elektronik_filter_wache.py; danach die drei --selbsttest (alle grün, Mutanten erkannt) und `python3 tools/taegliche_pruefungen.py` unverändert grün.",
     "abbruch_wenn": "ein Selbsttest rot ist: nicht weitermachen."},
    {"nr": 1, "was": "Vorprüfung (nur lesen)", "wie": "python3 dropship/elektronik-hub-0812/c_pruefen.py --vorher --neu --simuliere-vorarbeit   (frischer Export ~2–3 Minuten, liest die Regeln der 94 Kollektionen, eicht an der Storefront, rechnet den Schnitt und die Waisen; «simuliere» tut so, als trüge das eine Produkt das Vorarbeit-Tag schon)",
     "abbruch_wenn": "Ausgabe «NO-GO»: Hub-Regel nicht mehr die 13 ODER-Tags (jemand hat sie geändert → neu planen); Hub schon ≤ 4'000; Kalibrierung weicht > 3 ab; sichtbar nachher ausserhalb 3'000–4'000; eine 2. Bulk-Abfrage läuft."},
    {"nr": 2, "was": "Sicherung der alten Regel", "wie": "c_sicherung_hub_regel_vorher.json liegt schon (13 ODER-Regeln, gelesen 08.12. 04:59 UTC, nie überschreiben; `python3 c_sicherung.py` legt bei geänderter Live-Regel eine zweite Datei mit Zeitstempel an). Zusätzlich schreibt filtergrenze_reparieren.sichern() beim Schreiben den Schlüssel «elektronik-technik@<UTC>» in dropship/_filtergrenze_regeln_alt.json.",
     "abbruch_wenn": "Sicherungsdatei unlesbar (sichern() verweigert das Überschreiben) → Datei erst heilen."},
    {"nr": 3, "was": "Vorarbeit: EIN Einzel-Produkt-Tag", "wie": f"tagsAdd(id: \"{FIX['id']}\", tags: [\"elektronik\"]) — «{FIX['titel']}» (Typ {FIX['typ']}) steht heute nur über sort-smart-home-geraete im Hub und in KEINEM Kind (live mit inCollection an allen 93 Kindern geprüft); mit dem Tag bleibt es im Hub. Rücklesen: Tags enthalten elektronik, inCollection(Hub) = true. Danach `c_pruefen.py --vorher` OHNE --simuliere-vorarbeit: muss «GO» melden (Waisen 0).",
     "abbruch_wenn": "userErrors nicht leer, Rücklesen ohne das Tag oder «NO-GO»."},
    {"nr": 4, "was": "Trockenlauf des Werkzeugs", "wie": "NUR=elektronik-technik EXPORT=<Scratchpad>/c0812/katalog.json python3 automation/filtergrenze_reparieren.py   (druckt Regeln 13 → 12 (UND), Schätzung, Waisen 0, Bedingungsliste)",
     "abbruch_wenn": f"Schätzung ausserhalb {z(3300)}–{z(3700)} oder Waisen > 0."},
    {"nr": 5, "was": "Schreiben (EINE Operation)", "wie": "SCHARF=1 NUR=elektronik-technik EXPORT=… python3 automation/filtergrenze_reparieren.py → sichern → collectionUpdate(ruleSet = ziel_regel) → Rücklesen mit gleich() → Warten auf die Neuberechnung bis der Admin-Zähler (aktiv) in der Spanne liegt und zweimal gleich ist (bis 12 Minuten). NIE ein zweites Mal schreiben, wenn der Lauf durch einen Container-Neustart abbricht: erst die Live-Regel lesen (c_pruefen.py --nachher).",
     "abbruch_wenn": "Rücklesen weicht ab → sofort Rückweg (Abschnitt 9)."},
    {"nr": 6, "was": "Nachprüfung (nur lesen)", "wie": "python3 dropship/elektronik-hub-0812/c_pruefen.py --nachher   (frischer Export, Live-Regel = ziel_regel, Admin- und Storefront-Zähler gegen die Export-Rechnung, Waisen 0, Kern) und python3 tools/elektronik_filter_wache.py --messen (Hub ≤ 4'000, Filter vorhanden), --pruefen (Zeile «ELEKTRONIK-FILTER: ok»).",
     "abbruch_wenn": "Ausgabe «ROLLBACK» (Abschnitt 9)."},
    {"nr": 7, "was": "Sichtprüfung über WebFetch (nicht über Screenshot von unserer IP)", "wie": "WebFetch https://luxestyle.ch/collections/elektronik-technik: Seite 1 zeigt 24 Karten, keine Smartwatch/Fitnessband; Filter vorhanden; «Smartwatches & Wearables» im Menü weiter erreichbar (Stichprobe /collections/smartwatches-wearables). Die Edge-Kopie kann einige Minuten alt sein: bei Zweifel Admin/Storefront-API (Schritt 6) gilt vor der Seite.",
     "abbruch_wenn": "Seite leer oder fehlerhaft (nach Ablauf der Edge-Verzögerung)."},
    {"nr": 8, "was": "Doku + Journal + CLAUDE.md-Einzeile (Abschnitt 8) und Nachmessungen vormerken", "wie": "Journal oben (08.12. «Hub-Schnitt»), eine Einzeile im Index «Jüngste Lehren», UNTERKATEGORIEN-Entscheid; Nachmessung per send_later: +1 Stunde, 09.12. 09:00 UTC (nach dem ersten Stoss nach 00:00 UTC), 11.12. 09:00 UTC (3-Tage-Tempo), 15.12.: Hub-Zahl (Storefront und Admin), Waisen (c_pruefen --nachher), Tempo.",
     "abbruch_wenn": ""}]

CODE = [
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "Z. 44–49 (PLAN) und danach neuer Block", "was": "PLAN[\"elektronik-technik\"] = (\"und\", HUB_REGELN) mit den 12 Tripeln aus c_plan.json «ziel_regel»; dazu die Konstanten HUB, HUB_SPIEGEL (NICHT-Bedingung → Kind + positive Kind-Regel, 11 Zeilen aus «spiegel»), VORARBEIT_TAGS = {HUB: [(\"gid://shopify/Product/15523186475393\", \"elektronik\")]}, ERWARTET_SPANNE = {HUB: (3300, 3700)}. Kommentar: «Hub-Regel schreibt NUR dieses Werkzeug; NICHT in kategorie_rein_2.CFG aufnehmen».",
     "test": "selbsttest: PLAN-Tripel gegen ziel_regel (gleich()), HUB_SPIEGEL deckt jede NICHT-Bedingung ab."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "Z. 86–114 zaehle_export()", "was": "TITLE-Spalte auswerten (Teilstring ohne Gross/Klein; CONTAINS/EQUALS positiv, NOT_CONTAINS/NOT_EQUALS negiert) — heute liefert trifft() für TITLE None, die Schätzung wird «?» und das Tor «schaetz is not None and …» (Z. 383) läuft dann OHNE Prüfung durch. Pfad aus Umgebung EXPORT (Vorgabe /tmp/export.jsonl ist vom 07.12. 20:03); zusätzlich das Format von a_export.py (.json mit {produkte:[…]}) lesen. Ist die Schätzung bei einem PLAN-Eintrag vom Typ «und» None → NICHT schreiben (fail-closed).",
     "test": "selbsttest L: TITLE enthält/nicht enthält, Gross/klein, UND-Satz mit TITLE+TAG; Mutant «TITLE ignoriert» wird erkannt."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "nach verwaist() (Z. 189): neue Funktion hub_waisen(gql, handle, satz, items=None)", "was": "Waisen-Tor für TAG-Regeln, das ohne `tag:`-Suche auskommt (die Admin-Suche kombiniert tag: nicht mit collection_id:, Befund A/B): Kinder-IDs wie verwaist() aus dem Menü-Teilbaum (ohne Hub), dann products(query: \"collection_id:<Hub> status:active -collection_id:<K1> … -collection_id:<K93>\") seitenweise (id, title, productType, tags) → clientseitig den neuen Regelsatz (TAG/TITLE/TYPE, UND/ODER) auswerten; Treffer = «fällt nicht durch die Regel» = würde ohne Kind aus dem Hub fallen → (Anzahl, Beispiele) oder None (Menü/Teilbaum unlesbar). Heute (vor dem Schnitt) liefert es 979 «ohne Kind», davon 1 durchfallend (ohne Vorarbeit-Tag), 0 mit.",
     "test": "selbsttest M: reine Auswertefunktion ausserhalb_regel(produkte, satz) mit Attrappen (ein Produkt ohne elektronik-Tag → 1; mit → 0; Titel «Smartwatch» ohne Kind → 1); Mutant «Waisen ignoriert» wird erkannt."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "hauptlauf() Z. 287–414", "was": "(a) Zeile 332: Umgebungsvariable NUR (Handles, Komma) → andere PLAN-Einträge und die Schritte 1–2 (KIND_ERWEITERN, typ_korrigieren) überspringen. (b) Die Waisen-Prüfung gilt heute nur für art == \"entfernen\" (Z. 346–359 und Tor Z. 379–382); für art == \"und\" mit Eintrag in VORARBEIT_TAGS/HUB_SPIEGEL ergänzen, und zwar nach Z. 386 (nach Schätzung und Spanne) und vor sichern() (Z. 389): im Trockenlauf melden («Waisen n, Vorarbeit-Tag fehlt»); in SCHARF zuerst die Vorarbeit-Tags setzen (idempotent: nur ergänzen, wenn das Tag fehlt; Rücklesen; Fehler zählen), dann hub_waisen() — None oder > 0 → «⛔ … nicht geschrieben», fehler += 1, continue (fail-closed wie bei «entfernen»). (c) Z. 373: die Prüfung «n <= GRENZE − RESERVE_MIN → nichts zu tun» bleibt. (d) Z. 400–409: die Warteschleife bricht heute bei `st2[3] <= GRENZE − 100` ab — für den Hub (4'644 < 4'900) wäre das SOFORT erfüllt, bevor Shopify neu gerechnet hat (Ausgabe «4644 → 4644») → für Handles in ERWARTET_SPANNE: warten, bis lo ≤ n ≤ hi UND zwei Messungen hintereinander gleich sind (15-s-Takt, höchstens 48 Mal), sonst «⚠️ Neuberechnung nicht eingetroffen → Rückweg» und Exit 1.",
     "test": "selbsttest N: reine Funktion in_spanne(verlauf, lo, hi) (4644,4644 → nein; 3470,3425,3425 → ja); Mutant «alte Abbruchbedingung» wird erkannt."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "zurueck() Z. 417–443", "was": "Handles aus der Befehlszeile (`--zurueck elektronik-technik`) — sonst stellt der Aufruf die jüngste Sicherung ALLER PLAN-Handles wieder her (fur-ihn, schmuck-uhren, wohnen-dekoration würden mit zurückgedreht). Reine Funktion waehle_sicherungen(alt, handles).",
     "test": "selbsttest O: Auswahl nach Handle, jüngster Zeitstempel; Mutant «alle Handles» wird erkannt."},
    {"datei": "automation/filtergrenze_reparieren.py", "stelle": "selbsttest() Z. 446–557 und Kopf-Docstring", "was": "Fallgruppen L–O und je ein Mutant (TITLE ignoriert, Waisen-Auswertung ignoriert, alte Warte-Bedingung, Rückweg ohne Handle-Filter); Docstring: Absatz «Hub 08.12.2026» mit Verweis auf dropship/elektronik-hub-0812/c_plan.md; die Zahl «11 Fallgruppen» in der Erfolgsmeldung anpassen.", "test": "python3 automation/filtergrenze_reparieren.py --selbsttest → «SELBSTTEST OK»"},
    {"datei": "automation/filtergrenze_wache.py", "stelle": "Z. 19 (WARN), bewerte() Z. 28–55, schreibe_stand() Z. 63–73, main() Z. 74–118, selbsttest() Z. 119–194", "was": "(a) Schwellen je Handle: SCHWELLE = {\"elektronik-technik\": (4000, 4300)} (ℹ️ ab 4'000 = Reserve von 1'000 aufgebraucht → Stufe 2 der Leiter vorbereiten; ⚠️ ab 4'300 = Stufe 2 JETZT); alle anderen Handles bleiben bei WARN=4'800. (b) Spiegel-Prüfung: für PLAN-Einträge mit HUB_SPIEGEL jede NICHT-Bedingung gegen das live gelesene Kind prüfen (Kind vorhanden, Smart-Kollektion, ODER-Satz oder Einzelregel, positive Gegenbedingung enthalten, Kind im Menü-Teilbaum des Hubs) und die Live-Regel des Hubs gegen den PLAN (gleich()) → stand[\"regel_drift\"] = {handle: [Befunde]}; bewerte() meldet «⚠️ FILTERGRENZE-REGEL: elektronik-technik …» (Drift zählt vor ℹ️, nach der Grenzüberschreitung). Damit bleibt «keine Waisen» auch dann gesichert, wenn suchbegriff_kollektionen.py oder ein Handwerkzeug die Regel eines Familien-Kindes verändert.",
     "test": "selbsttest: Fälle für 3'999 (schweigt), 4'000 (ℹ️), 4'299 (ℹ️), 4'300 (⚠️-Text nennt Stufe 2), Drift (⚠️), Drift None (nicht prüfbar → ℹ️, nie still ok); Mutanten: Schwelle ignoriert, Drift ignoriert."},
    {"datei": "tools/elektronik_filter_wache.py", "stelle": "Z. 42 (WARN_HUB), bewerte() Z. 158–189 (Hub-Zweig Z. 170–173), zeile() Z. 190–195, selbsttest() Z. 255–337", "was": "WARN_HUB 4800 → 4300 (gleiche Grenze wie filtergrenze_wache.SCHWELLE), neu INFO_HUB = 4000; ab INFO_HUB hängt zeile() « · ℹ️ Reserve unter 1'000» an, ab WARN_HUB bleibt die ⚠️-Meldung, Text verweist auf c_plan.md «Leiter». Selbsttest: die festen Zahlen 4641/4799/4800/4900 durch 3425/3999/4000/4299/4300/4900 ersetzen; die Prüfungen «ok-Fall» und «ok-Zeile» (heute 4'641) auf 3'425; Zahl der Prüfungen in der Erfolgsmeldung (heute 26) anpassen.",
     "test": "python3 tools/elektronik_filter_wache.py --selbsttest → 0 Fehler"},
    {"datei": "automation/kategorie_rein_2.py", "stelle": "Kommentar direkt über `CFG = {` (Z. 105)", "was": "nur ein Kommentar: «elektronik-technik NIEMALS in CFG aufnehmen — die Hub-Regel verwaltet filtergrenze_reparieren.PLAN (UND-Umbau 08.12.2026); ein CFG-Eintrag machte den Tageslauf zum Schreiber der Regel und würde den Schnitt binnen 24 h überschreiben» (Lehre 01.12. sub-baby-kids).", "test": "keiner (Kommentar)"},
    {"datei": "automation/cj_category_fill.mjs, cj_trending_import.mjs, suchbegriff_kollektionen.py, gruppenstempel_typ.py, produkttyp_vereinheitlichen.py, fixer_keepalive.sh", "stelle": "keine", "was": "KEINE Änderung nötig (begründet in Abschnitt 10): Zufluss-Tag `elektronik` bleibt (die NICHT-Bedingungen greifen bei der Mitgliedschaftsrechnung, nicht beim Import); der Feeder hängt Tags nur an (nie entfernt er Bedingungen) und der Wächter prüft die Spiegelung täglich; die neue Regel hat KEINE TYPE-Bedingung, produkttyp_vereinheitlichen.typ_regeln() nimmt den Hub deshalb nicht auf; die Wächter-Kette im Aufseher ist schon verdrahtet (Z. 1830–1839 und tools/taegliche_pruefungen.py Z. 57/59), kein Neustart des Aufsehers nötig (nur Python-Dateien ändern sich).", "test": "—"}]

DOKU = [
    {"datei": "GEDAECHTNIS-JOURNAL.md (oben)", "was": "Abschnitt 08.12. «Hub Elektronik & Technik unter 4'000»: Zahlen (4'644 → 3'425, Waisen 0, Kern 81 %), die vier Lehren: (1) ODER-Modus kann nur über das Entfernen von `elektronik` unter 4'000 → rund 970 Waisen, also UND-Umbau; (2) Admin-Suche tag: nicht mit collection_id: kombinierbar → Waisen per Export oder hub_waisen(); (3) Waisen-frei nur über Gruppen, deren NICHT-Bedingungen die Regeln eines Kindes spiegeln; (4) Warteschleife des Werkzeugs war für Zähler unter 4'900 wirkungslos."},
    {"datei": "CLAUDE.md (Index «Jüngste Lehren»)", "was": "eine Einzeile 08.12. «Hub Elektronik & Technik 4'644 → 3'425 …» mit Verweis aufs Journal; CLAUDE.md bleibt unter ~70 KB (sonst älteste Einzeilen ins Journal verschieben)."},
    {"datei": "dropship/UNTERKATEGORIEN-2026-10-22.md (Abschnitt OFFEN)", "was": "Entscheid «klassische Uhren (~400) aus Elektronik & Technik» nachtragen: ENTSCHIEDEN 08.12. (Betreiber hat delegiert): bleiben im Hub (188 Uhren ausserhalb des Smartwatch-Teilbaums, 167 davon klassisch; Entfernen schafft 185 Waisen im Teilbaum und bringt nur 4 % Luft); Smartwatches (780 Typ Uhren) verlassen den Hub über die Familie. Wiedervorlage, falls Leiter-Stufe 3 erreicht wird."},
    {"datei": "dropship/_filtergrenze_regeln_alt.json", "was": "entsteht durch sichern(): Schlüssel «elektronik-technik@<UTC>» = die 13 ODER-Regeln (nicht von Hand ändern)."},
    {"datei": "dropship/elektronik-hub-0812/ (dieser Ordner)", "was": "bleibt als Beleg: c_plan.md/.json, c_rechnung.json, c_sicherung_hub_regel_vorher.json, Skripte c_*.py; nach dem Schnitt c_nachher.md (Ergebnis von c_pruefen.py --nachher und Nachmessungen) ergänzen."},
    {"datei": "brain/vault/Fallen/Schnitt-an-einer-Eltern-Regel-….md", "was": "Nachtrag: Waisen-Prüfung für TAG-Regeln = Export oder hub_waisen(), nie `tag:` + `collection_id:`; ODER-Satz über 4'000 geht nur mit UND-Umbau; Hub-Regel hat KEINEN Tages-Schreiber (nachgeprüft 08.12.)."}]

WAECHTER = {"hub_zaehler": "tools/elektronik_filter_wache.py --pruefen (Storefront, täglich im Aufseher via taegliche_pruefungen): ℹ️ ab 4'000, ⚠️ ab 4'300 (vorher ⚠️ erst ab 4'800 = 0,7 Tage Luft bei 11 je Stunde, bei Tageslauf zu spät).",
            "hub_admin": "automation/filtergrenze_wache.py (Admin, täglich im Aufseher Z. 1830–1839): gleiche Schwellen je Handle + Spiegel-Prüfung + Regel-Drift; schreibt dropship/_filtergrenze_stand.json (Ampelzeile «FILTERGRENZE: …»).",
            "reaktion": "ℹ️ → Leiter-Stufe 2 vorbereiten (NICHT-Bedingungen stehen in c_plan.json «leiter»; Trockenlauf mit dem Werkzeug); ⚠️ → Stufe 2 am selben Tag schreiben (gleiches Verfahren wie Schritte 1–7, Sicherung vorher); ⚠️ FILTERGRENZE-REGEL → Drift klären (wer hat das Kind oder den Hub verändert?), Hub-Regel notfalls mit dem Werkzeug wieder auf den PLAN setzen.",
            "takt_hinweis": "Die Verbesserungsrunde (alle 4 h) liest die Ampelzeilen mit; bei Burst-Tempo (11 je Stunde) sind zwischen ℹ️ (4'000) und 5'000 noch 3,8 Tage, zwischen ⚠️ (4'300) und 5'000 noch 2,7 Tage."}

RUECKWEG = {"quelle_regel": "dropship/elektronik-hub-0812/c_sicherung_hub_regel_vorher.json (Feld «regelsatz» = die 13 ODER-Tag-Regeln) und dropship/_filtergrenze_regeln_alt.json Schlüssel «elektronik-technik@…»",
            "befehl_werkzeug": "SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck elektronik-technik   (nach Code-Änderung zurueck() mit Handle-Filter)",
            "befehl_ohne_werkzeug": "python3 - <<'EOF'\nimport json, sys\nsys.path.insert(0, 'automation')\nfrom shop_gql import gql\nalt = json.load(open('dropship/elektronik-hub-0812/c_sicherung_hub_regel_vorher.json'))\nr = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{ruleSet{appliedDisjunctively rules{column relation condition}}} userErrors{message}}}', {'i': {'id': alt['id'], 'ruleSet': alt['regelsatz']}})\nprint(json.dumps(r['data']['collectionUpdate'], ensure_ascii=False)[:600])   # userErrors leer, 13 Regeln, appliedDisjunctively true\nEOF",
            "danach": "Neuberechnung abwarten (bis 12 Minuten), python3 dropship/elektronik-hub-0812/c_pruefen.py --rueckweg (Hub wieder 13 ODER-Regeln, Zähler ≈ alter Stand); das Vorarbeit-Tag am Rolladenmotor darf stehen bleiben (im ODER-Hub wirkungslos, harmlos).",
            "ausloeser": ["Rücklesen der Regel weicht ab (gleich() false)", "Admin-Zähler (aktiv) liegt nach 12 Minuten nicht in der Spanne 3'300–3'700 oder ändert sich noch (hängende Neuberechnung → danach nur Neuanlage über kollektion_neu_anlegen.py möglich, Menüpunkte des Hubs sind URL-basiert und bleiben gültig)",
                          "c_pruefen.py --nachher meldet Waisen > 0, Kern < 75 % oder eine Kalibrierabweichung > 5", "Storefront-Seite 1 leer oder Filter fehlen"],
            "dauer": "Regelschreiben ≈ 1 Sekunde, Neuberechnung ≈ 1–12 Minuten; Kunden sehen in der Zwischenzeit eine teilweise berechnete Hub-Seite (keine Fehlerseite)."}

RISIKEN = [
    {"risiko": "Neuberechnung hängt (Vorfall 10.10. «Geschenke bis CHF 30»: Mitgliedschaft nach Regelwechsel nie neu gerechnet)", "einschaetzung": "niedrig (die drei Schnitte vom 22.10. und 01.12. rechneten in 1–12 Minuten neu)",
     "gegenmassnahme": "Schritt 5 wartet auf Spanne UND Stabilität (zwei gleiche Messwerte), sonst Rückweg; Heilung nur per Neuanlage (kollektion_neu_anlegen.py; die Menüpunkte des Hubs sind URL-basiert und bleiben gültig)"},
    {"risiko": "Hub steigt über 5'000, bevor geschrieben wird", "einschaetzung": "niedrig heute (Stillstand seit 03:27 UTC, 356 Luft = 1,3 Tage bei Spitze), nach dem Punkte-Reset 00:00 UTC wieder möglich", "gegenmassnahme": "Ausführung heute; Schritt 1 rechnet unmittelbar vor dem Schreiben neu; bei > 4'900 sofort schreiben (Reihenfolge der Schritte beibehalten)"},
    {"risiko": "Titel-Bedingung trifft Fremdware (z. B. Halter «für Smartwatch» in anderer Kategorie)", "einschaetzung": "gewollt/unkritisch", "gegenmassnahme": "das Produkt erfüllt dieselbe Regel im Kind → steht dort (Spiegelung), geht nicht verloren"},
    {"risiko": "Neues Kollektions-Modell (Shopify ab API 2026-07: mehrere Quellen, Sammlungs-Quellen)", "einschaetzung": "hoch, FALLS jemand den Hub im Admin mit neuen Funktionen bearbeitet: Apps auf 2026-04 und älter erhalten dann 404 für die Kollektion",
     "gegenmassnahme": "Hub nur über das Legacy-`ruleSet` schreiben (wie alle bisherigen Schnitte, API 2026-01); API-Version der Helfer nicht ohne Prüfung heben; Wächter meldet «Hub nicht lesbar» (Regel-Drift None) statt zu schweigen"},
    {"risiko": "Shopify-Grenze 60 Bedingungen je Quelle (Doku «Use the new collections model»)", "einschaetzung": "Hub 12, Leiter Stufe 5: 47", "gegenmassnahme": "selbsttest prüft ≤ 60; darüber nur noch Umbau auf weniger, grössere Gruppen"},
    {"risiko": "API-Version 2026-01 der Helfer läuft ca. Januar 2027 aus", "einschaetzung": "mittelfristig", "gegenmassnahme": "`Collection.ruleSet`/`CollectionInput` bleiben (deprecated) verfügbar; beim Heben der Version alle Helfer gemeinsam prüfen, der Hub bleibt im Legacy-Modell"},
    {"risiko": "zwei Schreiber gleichzeitig (Sitzung + Routine) oder Hub-Regel zwischen Planung und Ausführung geändert", "einschaetzung": "niedrig (kein Tages-Schreiber)", "gegenmassnahme": "Schritt 1 vergleicht die Live-Regel mit der Sicherung (gleich()) und bricht bei Abweichung ab; Schritt 5 schreibt nur eine Mutation"}]

EXEC = {"hub_handle": "elektronik-technik", "hub_id": HUB_ID, "alt_regel": ALT, "ziel_regel": ZIEL,
        "vorarbeit_tags": [{"produkt_id": FIX["id"], "handle": FIX["handle"], "titel": FIX["titel"], "tag": "elektronik"}],
        "spiegel": SPIEGEL,
        "grenzen": {"max_sichtbar_nachher": 4000, "min_sichtbar_nachher": 3000, "spanne_admin_aktiv": [3300, 3700], "max_abweichung_export_live": 5, "kern_min_summe_prozent": 75, "kern_beispiele_min_prozent": 50,
                    "kern_beispiele": BEISPIELE, "warte_max_minuten": 12, "kalibrierung_max_abweichung": 3},
        "erwartung_export": {"stand": R["stand_export"], "sichtbar_nachher": N["sichtbar"], "faellt_raus": A["faellt_raus"], "waisen_teilbaum": 0, "waisen_hauptmenue": 0, "admin_alle_status_vorher": N["alle_status_vorher"],
                                  "admin_alle_status_nachher": N["alle_status_nachher"], "waechter_summe_schaetzung": N["waerter_summe_schaetzung"], "kern": N["kern_summe_alt_neu"]}}

EMPF = ("Option A: Hub-Regel von ODER (13 Tag-Regeln) auf UND umbauen — Tag elektronik UND NICHT (die 11 Bedingungen der Familie «Smartwatches & Wearables»); dazu 1 Einzel-Tag am Rolladenmotor. "
        f"{z(R['kalibrierung']['hub_berechnet'])} → {z(A['bleibt'])} sichtbar, Waisen 0, Kern 860/1'060, {d(tA['stoss_gemessen_11_je_h_alle_bleiben'])} Tage bis 5'000 beim Stosstempo.")

PLAN_JSON = {"stand": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "auftrag": "C PLAN — Hub «Elektronik & Technik» dauerhaft unter die Filtergrenze (08.12.2026), NUR lesen und rechnen",
             "ausfuehren": True, "grund_wenn_nicht": "", "empfehlung": EMPF, "empfohlene_option": "A_smartwatch_familie",
             "daten_stand": {"export": R["stand_export"], "unterbaum": R["stand_unterbaum"], "storefront": R["stand_storefront"]},
             "messvorschrift": {"sichtbar": "aktiv UND im Onlineshop veröffentlicht (alle bis auf 1 aktives Produkt sind es); Kundensicht = Storefront (Eichung: berechnet 4'644 = Storefront 4'644, 0 Abweichung)",
                                "tage_bis_5000": "(5'000 − sichtbar_nachher) / Zuwachs je Tag. Streng: 11 je Stunde (gemessen) = 264/Tag und ALLE Neuzugänge bleiben im Hub; ausserdem realistisch (Anteil der Neuzugänge der letzten 7 Tage, der nach den NICHT-Bedingungen bleibt: 74 von 94), 24-h-Tempo (42 im Rest), 7-Tage-Schnitt (74/7)",
                                "waisen": "sichtbar im alten Hub, nicht im neuen Hub, in keiner der 93 anderen Kollektionen des Menü-Teilbaums «Elektronik»; eigene Neuberechnung aus dem Export + Gegenprobe mit Shopifys Live-Mitgliedschaft",
                                "kern": "die 12 Kategorien, aus denen die alte Hub-Regel gebaut wurde (sort-powerbanks … sort-konsolen-zubehoer-ladestationen, 1'060 Produkte); Beispiele Kopfhörer, Ladegeräte, Tastaturen, Lautsprecher, Beamer je ≥ 50 %, alle 12 zusammen ≥ 75 %"},
             "ausgangslage": {"kalibrierung": R["kalibrierung"], "tempo_hub_alt": R["tempo_hub_alt"], "stoss_je_stunde": R["tempo_stoss_je_stunde"], "zufluss_mix_7_tage": MIX},
             "optionen": OPT, "kriterien_empfohlene_option": {
                 "1": f"sichtbar {z(A['bleibt'])} ≤ 4'000; Tage bis 5'000: {d(tA['stoss_gemessen_11_je_h_alle_bleiben'])} (11/h, alle bleiben) · {d(tA['stoss_gemessen_11_je_h_realistisch'])} (11/h realistisch) · {d(tA['spitze_15_je_h_alle_bleiben'])} (15/h, alle bleiben) · {d(tA['rate_24h'])} (24 h) · {d(tA['rate_7d_schnitt'])} (7 T)",
                 "2": "Waisen 0 im Teilbaum Elektronik und 0 im Hauptmenü (eigene Rechnung; live gegengeprüft: 1'019 ausgeklammerte Produkte mit Tag elektronik stehen alle in den 6 Familien-Kindern, 199 von 200 Produkten ohne Tag in den sort-Kindern, das 200. (WLAN-Schalter) live in wlan-geraete; die eine echte Waise (Rolladenmotor) bekommt das Vorarbeit-Tag)",
                 "3": "kein Tages-Schreiber der Hub-Regel (eigene Suche Arbeitsbaum + origin/main); PLAN-Eintrag + Rückweg im Werkzeug, Wächter für Drift und Spiegelung der Familien-Kinder, kategorie_rein_2-Hinweis; keine TYPE-Bedingung → produkttyp_vereinheitlichen unberührt",
                 "4": f"12 Kern-Kategorien: {N['kern_summe_alt_neu'][1]} von {N['kern_summe_alt_neu'][0]} bleiben; Familien-Bedingungen nehmen KEIN Kern-Produkt heraus (alle 12: 0 Verlust), der Rest (200) ist die UND-Nebenwirkung (Mitglieder nur über sort-Tag, alle in ihrem Kind erreichbar)",
                 "5": "Sicherung c_sicherung_hub_regel_vorher.json + _filtergrenze_regeln_alt.json, Rückweg per --zurueck <Handle> oder 12-Zeilen-Skript, Auslöser definiert",
                 "6": "1 Regeländerung an 1 Kollektion + 1 Einzel-Tag; keine Massen-Tag-Änderung, kein Menü-, Text- oder Importer-Eingriff"},
             "ausfuehrung": EXEC, "schritte": SCHRITTE, "code_aenderungen": CODE, "doku_aenderungen": DOKU, "waechter": WAECHTER, "rueckweg": RUECKWEG, "leiter": LEITER, "risiken": RISIKEN,
             "kern_nach_schnitt": N["kern_12_kategorien_alt_neu"], "zusammensetzung_nach_schnitt": {"typ": N["typ_rest"], "google_kategorie_ebene3": N["google_kategorie_ebene3_rest"]},
             "familien_suche": FS, "optional_sort_only_tags": OS, "unabhaengigkeit": "Alle Zahlen sind aus dem frischen Export (08.12. 04:40 UTC) selbst gerechnet; Eichung an der Storefront und an 3 Live-Kollektionen mit NOT_CONTAINS (15/127/929 = Admin); a_mitglieder.json wurde nicht übernommen, nur gegengelesen (alle Zahlen identisch).",
             "gegenprobe_live": GE}
json.dump(PLAN_JSON, open(os.path.join(HIER, "c_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("c_plan.json geschrieben,", os.path.getsize(os.path.join(HIER, "c_plan.json")), "Bytes")


# ═════════════════════════ c_plan.md ═════════════════════════
def jn(b):
    if isinstance(b, str):
        return b
    return "ja" if b else ("nein" if b is False else "–")


def baue_md():
    P = PLAN_JSON
    AL = R["ausgangslage_eigene_zahlen"]
    UZ = R["uhren_zahlen"]
    ka = R["kalibrierung"]
    T = R["tempo_hub_alt"]
    kern = N["kern_12_kategorien_alt_neu"]
    L2, L3, L4, L5 = L[0], L[1], L[2], L[3]
    md = []
    w = md.append
    w("# C — Plan: Hub «Elektronik & Technik» dauerhaft unter die 5'000er-Filtergrenze (08.12.2026)\n")
    w(f"Stand der Rechnung: Export {R['stand_export']} (zweiter, unabhängiger Export 04:40 UTC mit denselben Kernzahlen), Regeln der 94 Kollektionen {R['stand_unterbaum']}, Storefront {R['stand_storefront']}. "
      "NUR gelesen und gerechnet: im Shop wurde nichts geschrieben (gelesen wurden zwei Bulk-Exporte, die Regeln der 94 Kollektionen, die Storefront-Menge des Hubs und die Live-Mitgliedschaft der Familien-Kinder). "
      "Alle Zahlen sind aus dem frischen Export SELBST gerechnet; `a_mitglieder.json` und `b_schreiber.json` wurden nur gegengelesen (alle Kernzahlen identisch). "
      "Maschinenlesbar: `c_plan.json` (Ausführungsdaten), `c_rechnung.json` (alle Zahlen). Skripte: Abschnitt 12.\n")
    w("## 0 Ergebnis in Kürze\n")
    w("**ausfuehren = ja.** Empfohlen ist **Option A «Smartwatch-Familie ausklammern»**:\n")
    w(f"- **Was:** die Hub-Regel von «ODER aus 13 Tag-Regeln» auf «UND» umbauen: `Tag = elektronik` UND NICHT (die 11 Bedingungen der Familie «Smartwatches & Wearables»: 5 Titel-Teilstrings, 6 Tags). Eine Schreib-Operation (`collectionUpdate`) und ein Einzel-Tag an einem Produkt.")
    w(f"- **Wirkung:** sichtbar **{z(ka['hub_berechnet'])} → {z(A['bleibt'])}** (−{z(A['faellt_raus'])}); Waisen **0** im Teilbaum Elektronik und **0** im Hauptmenü; Kern-Kategorien **{N['kern_summe_alt_neu'][1]} von {z(N['kern_summe_alt_neu'][0])}** ({pz(N['kern_summe_alt_neu'][1], N['kern_summe_alt_neu'][0])}; die Familien-Bedingungen nehmen KEIN Kern-Produkt heraus); "
      f"Tage bis 5'000: **{d(tA['stoss_gemessen_11_je_h_alle_bleiben'])}** (11 je Stunde, alle Neuen bleiben im Hub = strengste Lesart) · {d(tA['stoss_gemessen_11_je_h_realistisch'])} (11 je Stunde, nur die 79 % Neuen, die bleiben) · {d(tA['spitze_15_je_h_alle_bleiben'])} (15 je Stunde, alle bleiben) · {d(tA['rate_24h'])} (Tempo der letzten 24 h) · {z(int(tA['rate_7d_schnitt']))} (7-Tage-Schnitt).")
    w(f"- **Warum A:** Im ODER-Modus geht es rechnerisch nur durch Streichen der Regel `elektronik` (sie allein hat 4'443 Mitglieder) → {G['waisen_teilbaum']} Waisen. Waisenfrei sind nur Ausschlüsse, die genau die Regel eines Kindes verneinen (Menü-Familien). Erschöpfende Suche über alle {z(FS['teilmengen'])} Teilmengen der 16 Familien: {FS['reserve_und_kern']} erfüllen Reserve (≥ 5 Tage streng) und Kern; die EINZIGE einzelne Familie darunter ist «Smartwatches & Wearables» (11 Bedingungen); ohne sie braucht es mindestens {FS['mindestzahl_familien_ohne_smartwatch']} Familien ({FS['mindestzahl_nicht_bedingungen_ohne_smartwatch']}+ Bedingungen, Kamera/Drohnen, Sicherheit, Strom, Smart Home …). Typ-/Tag-Schnitte erzeugen Waisen (Tabelle Abschnitt 3).")
    w("- **Dauerhaft:** kein Tages-Schreiber überschreibt die Hub-Regel (selbst nachgesucht: Arbeitsbaum + origin/main); Rückweg gesichert; Wächter bekommen Schwellen ℹ️ 4'000 / ⚠️ 4'300 (statt erst 4'800) und eine Spiegel-Prüfung der 11 Bedingungen gegen die Familien-Kinder; Leiter mit Stufen 2–5 (je waisenfrei, rechnerisch vorbereitet); Folgeaufgabe: tägliche Kategorisierung neuer Elektronik (F1).")
    w("- **Entscheid «klassische Uhren» (22.10., delegiert):** bleiben im Hub (Begründung 3.1). **Regel `elektronik` entfernen oder einengen:** verworfen (Zahlen 3.2).")
    w("- **Betreiber:** nichts zu tun (alle offenen Entscheide sind am 07.12. an die Sitzung delegiert; kein Login, kein Klick, keine Zahlung, kein Kundenkontakt).\n")
    w("## 1 Ausgangslage (eigene Messung und Neuberechnung)\n")
    w("| Grösse | Wert | Bemerkung |\n|---|---|---|")
    w(f"| Produkte im Export | {z(ka['produkte_export'])} (aktiv {z(AL['aktiv_gesamt_export'])}, Entwurf {z(ka['status'].get('DRAFT', 0))}, archiviert {z(ka['status'].get('ARCHIVED', 0))}) | sichtbar = aktiv und im Onlineshop veröffentlicht: {z(AL['sichtbar_gesamt'])} |")
    w(f"| Hub sichtbar | **{z(ka['hub_berechnet'])}** | berechnet = Storefront-Paging {z(ka['hub_storefront'])} (Mengendifferenz {ka['nur_export']}/{ka['nur_storefront']}) = Admin-Zähler {z(ka['hub_berechnet'])} |")
    w(f"| Hub alle Status | {z(N['alle_status_vorher'])} ({z(N['status_vorher']['ACTIVE'])} aktiv + {z(N['status_vorher']['DRAFT'])} Entwurf) | die Seite zeigt ihre Filter bei {z(N['alle_status_vorher'])} → für die 5'000er-Grenze zählen nur sichtbare Produkte |")
    w(f"| Wächter-Zahl `--messen` | 4'688 | «Auf Lager» + «Nicht vorrätig»: 44 Produkte mit teils ausverkauften Varianten stehen in beiden (Messung A 04:11 UTC); Kundensicht = verschiedene Produkte = 4'644 |")
    w(f"| Regel | ODER, 13× «Tag gleich»: `elektronik` + 12 `sort-…` | `elektronik`: {z(AL['mit_tag_elektronik'])} Mitglieder (95,7 %), davon {z(AL['nur_ueber_elektronik'])} NUR darüber; die 12 sort-Regeln liefern {AL['ohne_tag_elektronik_nur_sort']} Mitglieder ohne `elektronik` |")
    w(f"| ohne Kind | {AL['hub_ohne_kind']} von {z(ka['hub_berechnet'])} | in keiner der 93 Kind-Kollektionen des Teilbaums (04:40: 979 — die Tag-Vergabe der Anschluss-Seiten läuft gerade) |")
    w(f"| Typen im Hub | Elektronik 2'229 · Gadget 1'270 · Uhren 968 · Gaming-Zubehör 118 · übrige 59 | |")
    w(f"| Zufluss | neu je Tag (createdAt, im Hub sichtbar): " + ", ".join(f"{d} {n}" for d, n in AL["neu_je_tag_14_tage"][-6:]) + f" | 7 Tage {T['n7']}, 24 h {T['n24']}, heute {T['heute']}: Spitze 00:10–03:27 UTC = 51 in 3,5 h = 14,8 je Stunde, Mittel seit 00:00 UTC {d(R['tempo_stoss_je_stunde'])} je Stunde (Auftrag: «etwa 11»); seit 03:27 UTC Stillstand (Hub 04:10, 04:28, 04:36, 05:06, 05:08 und 05:18 UTC: 4'644) |")
    w(f"| Zufluss-Mix (94 Neue, 7 Tage) | Typ Elektronik 63, Uhren 31 | 20 davon sind Smartwatches/Bänder (Titel oder Tag) und würden ausgeklammert; die übrigen {MIX['bleiben_im_hub']} bleiben: {MIX['bleibende_ohne_kind']} ohne Kind (u. a. Gaming-Tastaturen, Mäuse, Lautsprecher, Ladegeräte, Projektoren, Türklingel), 11 klassische Uhren |")
    w("| Eichung der Rechnung | Storefront 4'644 = berechnet; NOT_CONTAINS an 3 Live-Kollektionen (haengematten 15, uhren-damen 127, uhren-herren 929) = Admin-Zähler | Substring ohne Gross/Klein, ODER/UND wie gespeichert (A hatte alle 94 Zähler geeicht, 0 Abweichung) |\n")
    w("Wer schreibt die Hub-Regel? **Niemand** (eigene Nachsuche, nicht nur aus B übernommen): Arbeitsbaum — Dateien, die `elektronik-technik` nennen: `tote_landeseiten.py`, `links_leere_kollektionen.py`, `kollektion_gewicht.py`, `unterkat_abdeckung.py`, `homepage_katalog_rotation.py` (aus), `bigbuy_import.mjs` (nur `ensureColl`: legt an, ändert nie eine Regel; Import AUS), `koll_leer_heilen.py`, `bewertungen_prio.py`, `querbeet_kuratieren.py`, `blog_tote_links.py`, `elektronik_seo_0512.py`, `tools/elektronik_filter_wache.py` — alle lesen oder schreiben Texte/Redirects, keiner schreibt `ruleSet`. origin/main (`git grep`): `bigbuy_import.mjs`, `menu_verschieben_test.mjs`, `startseite-2710/neu_bauen.py`, `menue_elektronik_0111.mjs` (Menü), Theme-Liquid — ebenfalls kein Regelschreiber. Allgemeine Schleifen über Regeln (`kategorie_rein.py`, `kategorie_rein_2.py` CFG, `suchbegriff_kollektionen.py` KOLL, `anschluss_seiten.py`, `gruppenstempel_typ.py`, `produkttyp_vereinheitlichen.py`) bedienen feste Handle-Listen ohne den Hub. Ein Handschnitt hält also (anders als bei `sub-baby-kids` am 01.12.).\n")
    w("## 2 Die sechs Muss-Kriterien und ihre Messvorschrift\n")
    w("| Nr | Kriterium | Messvorschrift (so gerechnet und im Prüfer `c_pruefen.py` umgesetzt) |\n|---|---|---|")
    w("| 1 | sichtbar nachher ≤ 4'000 und ≥ 5 Tage Luft | sichtbar = aktiv + veröffentlicht, die neue Regel erfüllt; Tage = (5'000 − sichtbar) / Zuwachs. Streng: 11 je Stunde (gemessen) = 264/Tag, ALLE Neuzugänge bleiben im Hub; ergänzend realistisch (Anteil der Neuen, der nach den Bedingungen bleibt), 24-h-Tempo, 7-Tage-Schnitt, Spitze 15 je Stunde. Muss: ≥ 5,0 in der strengen Lesart |")
    w("| 2 | keine Waisen | sichtbar im alten Hub, nicht im neuen, in KEINER der 93 anderen Kollektionen des Menü-Teilbaums «Elektronik» (Hub nicht mitgezählt). Eigene Rechnung aus dem Export; Gegenprobe mit Shopifys Live-Mitgliedschaft (`collection.products`, `inCollection`) |")
    w("| 3 | überlebt | kein Tages-Schreiber der Hub-Regel; Werkzeug kennt den Hub (PLAN, Rückweg), Wächter prüfen Regel-Drift und Spiegelung, keine TYPE-Bedingung (sonst Sperre in `produkttyp_vereinheitlichen`) |")
    w("| 4 | sinnvolle Elektronik-Startseite | die 12 Kategorien, aus denen die alte Regel gebaut wurde (1'060 Produkte) bleiben zu ≥ 75 % im Hub, die fünf Beispiele (Kopfhörer, Ladegeräte, Tastaturen, Lautsprecher, Beamer) je ≥ 50 % |")
    w("| 5 | umkehrbar | Sicherung der 13 ODER-Regeln, getesteter Rückweg, Auslöser |")
    w("| 6 | kleine Änderung | Regeln einer Kollektion statt Massen-Tags; Zahl der Schreib-Operationen |\n")
    w("## 3 Optionen und Urteil\n")
    w("Ein Teil der Spalten stammt aus `c_rechnung.json`. «Kern» = die 12 Kategorien; «Beisp.» = Kopfhörer / Ladegeräte / Tastaturen / Lautsprecher / Beamer in % der alten Hub-Mitglieder der Kategorie, die bleiben. Tage = bis 5'000 bei 11 je Stunde, alle Neuen bleiben / bei 24-h-Tempo.\n")
    w("| Option | Regeln | bleibt | raus | Waisen T / H | Kern | Beisp. % | Tage | (1) | (2) | (3) | (4) | (6) | Urteil |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for o in P["optionen"]:
        if "kern_beispiele_prozent" in o:
            b = o["kern_beispiele_prozent"]
            bsp = "/".join(str(b[n]) for n in BEISPIELE)
        else:
            bsp = "–"
        tage = o.get("tage_11_je_h_alle_bleiben")
        t24 = o.get("tage_24h")
        tg = "–" if tage is None else (f"{d(tage)} / {d(t24)}" if t24 else f"{d(tage)}")
        kr = o["kriterien"]
        kernz = o.get("kern_12_kategorien") if isinstance(o.get("kern_12_kategorien"), str) else "–"
        w(f"| {o['name']} | {o.get('regeln', '–')} | {o['bleibt'] if isinstance(o['bleibt'], str) else z(o['bleibt'])} | {z(o['faellt_raus']) if isinstance(o.get('faellt_raus'), int) else '–'} | {o['waisen_teilbaum']} / {o.get('waisen_hauptmenue', '–')} | {kernz} | {bsp} | {tg} | {jn(kr.get('1_reserve_und_tage')) if not isinstance(kr.get('1_reserve_und_tage'), str) else 'bedingt'} | {jn(kr.get('2_keine_waisen'))} | {jn(kr.get('3_ueberlebt'))} | {jn(kr.get('4_kern'))} | {jn(kr.get('6_klein'))} | {o['urteil']} |")
    w("")
    w("Waisen T / H = Teilbaum Elektronik / Hauptmenü (753 von 757 Hauptmenü-Kollektionen berechenbar; die Hauptmenü-Zahl ist eine Obergrenze). Die Zeilen A, A+, B–H sind UND-Umbauten (Tag elektronik UND NICHT …) mit dem Einzel-Tag am Rolladenmotor (die eine Waise der UND-Basis); die Waisen der Zeilen E–K bleiben Waisen. Kriterium (5) (umkehrbar) erfüllen alle UND-/ODER-Umbauten gleich (Regelsatz-Sicherung); (6) = höchstens 15 Regeln am Hub und kein Massen-Tag. Die Schwellen von Kriterium (4) (Kern ≥ 75 %, Beispiele je ≥ 50 %) sind meine Operationalisierung von «Kerngeräte bleiben drin»; bei (1) heisst «bedingt»: Zahl erfüllt, aber ohne Zufluss; bei (3) «bedingt»: die TYPE-Bedingung am Hub sperrt Typwechsel in `produkttyp_vereinheitlichen`.\n")
    w("### 3.1 «Klassische Uhren aus dem Hub nehmen» (Entscheid 22.10., offen seit 47 Tagen)\n")
    w(f"Zahlen: Typ «Uhren» im Hub {z(UZ['typ_uhren_im_hub'])}; **{UZ['faellt_mit_A_raus']} fallen schon mit Option A heraus** (sie stehen in den Smartwatch-Kindern; das sind die Smartwatches/Bänder, nicht die klassischen). Es bleiben **{UZ['bleibt_mit_A']}** Uhren: {UZ['davon_in_keinem_elektronik_kind']} in KEINEM Elektronik-Kind, {UZ['davon_in_einem_anderen_elektronik_kind']} in einem anderen Kind (Wecker/Wanduhren), alle {UZ['in_hauptmenue_kollektion_uhren']} in der Hauptmenü-Kollektion `uhren`. "
      f"Typ «Uhren» ganz aus dem Hub (Option E/F): **185 Waisen im Teilbaum** (Kriterium 2 verletzt — sie wären nur über das Hauptmenü «Uhren» erreichbar) und die TYPE-Bedingung am Hub würde `produkttyp_vereinheitlichen.typ_regeln()` den Hub aufnehmen lassen: `sperrgrund()` meldete dann «elektronik-technik: schliesst «Uhren» aus» und blockierte `gruppenstempel_typ.py` (Elektronik → Uhren) für jedes Produkt im Hub. "
      f"Zusätzliche Luft gegenüber A: nur −188 (4 % des Hubs) — zu wenig, um den Entscheid allein zu tragen. Ohne Typ-Regel liesse sich nur ein Marker-Tag auf 167–188 Produkte setzen (Massen-Tag, Importer-Anpassung: 11 der 94 Neuen sind klassische Uhren). **Entscheid (Betreiber hat am 07.12. delegiert): die klassischen Uhren bleiben vorerst im Hub.** Wiedervorlage bei Leiter-Stufe 3.\n")
    w("### 3.2 «Regel `elektronik` entfernen oder einengen»\n")
    w(f"- **Entfernen** (Option I): Hub = die 12 sort-Regeln = {z(G['bleibt'])} Produkte, **{G['waisen_teilbaum']} Waisen im Teilbaum, {G['waisen_hauptmenue']} im Hauptmenü** (Typen: Gadget 447, Elektronik 329, Uhren 185 …); dazu kein Zufluss mehr: neue Importe tragen nur `elektronik` und stünden bis zur Kategorisierung in keiner Kollektion des Elektronik-Teilbaums (heute {MIX['bleibende_ohne_kind']} von 74 bleibenden Neuen ohne Kind).")
    w("- **Arithmetik:** im ODER-Modus enthält jede Regelmenge mit `elektronik` mindestens 4'443 Mitglieder → die Obergrenze 4'000 ist NUR ohne diese Regel erreichbar; die Teilmengen der 12 sort-Regeln allein reichen nie (zusammen nur 201 Mitglieder ohne `elektronik`).")
    w("- **Einengen** auf `elektronik` UND ein positives Zusatz-Tag (Option K): kein einziges Tag ist waisenfrei (bester Wert 245 Waisen mit dem technischen Tag `bild-ok`; `trend` 382, `neuheit` 576, `kategorie-uhr` 799). Einengen auf Typ Elektronik (H): 649 Waisen.")
    w("- **UND mit NICHT-Bedingungen** (Option A) ist der einzige Weg, der die Ausklammerung an die Kind-Kollektionen bindet: jedes ausgeklammerte Produkt erfüllt per Konstruktion die positive Regel eines Kindes.\n")
    w("## 4 Empfehlung A im Detail\n")
    w("### 4.1 Regelsatz (alt → neu)\n")
    w("Alt: `appliedDisjunctively = true`, 13 Regeln `TAG EQUALS`: `elektronik`, `sort-powerbanks`, `sort-ladegeraete-netzteile`, `sort-kabellos-laden`, `sort-ladekabel-datenkabel`, `sort-tastaturen`, `sort-computer-maeuse`, `sort-kopfhoerer-ohrhoerer`, `sort-bluetooth-lautsprecher-boxen`, `sort-beamer-heimprojektoren`, `sort-fernbedienungen-universal`, `sort-smart-home-geraete`, `sort-konsolen-zubehoer-ladestationen`.\n")
    w("Neu: `appliedDisjunctively = false` (UND), 12 Regeln:\n")
    w("| # | column | relation | condition | gespiegelt aus Kind | Mitglieder allein / nur durch diese Bedingung |\n|---|---|---|---|---|---|")
    uniq = {("TITLE", "NOT_CONTAINS", "smartwatch"): "577 / 16", ("TITLE", "NOT_CONTAINS", "fitness-tracker"): "5 / 0", ("TITLE", "NOT_CONTAINS", "fitnessarmband"): "0 / 0", ("TITLE", "NOT_CONTAINS", "fitnessuhr"): "0 / 0",
            ("TITLE", "NOT_CONTAINS", "smart-band"): "0 / 0", ("TAG", "NOT_EQUALS", "such-smartband"): "743 / 6", ("TAG", "NOT_EQUALS", "sort-smartwatches"): "533 / 25", ("TAG", "NOT_EQUALS", "sort-fitness-tracker-smartbands"): "207 / 38",
            ("TAG", "NOT_EQUALS", "sort-uhrenarmbaender-smartwatch"): "200 / 156", ("TAG", "NOT_EQUALS", "sort-smartwatch-zubehoer"): "27 / 14", ("TAG", "NOT_EQUALS", "sort-smartebrillen"): "8 / 8"}
    w("| 1 | TAG | EQUALS | elektronik | (Basis: Zufluss-Tag des Importers) | 4'443 |")
    kinder_von = {tuple(s["nicht_bedingung"]): s["kind"] for s in SPIEGEL}
    for i, (c, r, k) in enumerate(A["regeln"][1:], start=2):
        w(f"| {i} | {c} | {r} | {k} | {kinder_von.get((c, r, k), '?')} | {uniq.get((c, r, k), '')} |")
    w("\nDie drei Titel-Bedingungen `fitness-tracker`, `fitnessarmband`, `fitnessuhr`, `smart-band` tragen heute keine Mitglieder allein, spiegeln aber die Titelregeln des Kindes `smartwatches-wearables` vollständig — Sinn: die Invariante «Hub-NICHT-Bedingungen = Bedingungen der Familie» lässt sich mechanisch prüfen (Wächter, Abschnitt 7) und neue Titel mit diesen Wörtern verlassen den Hub sofort.\n")
    w("### 4.2 Erwartete Zahlen (eigene Rechnung, Export " + R["stand_export"] + ")\n")
    w("| Zähler | vorher | nachher |\n|---|---|---|")
    w(f"| sichtbar (Storefront = Admin aktiv) | {z(ka['hub_berechnet'])} | **{z(N['sichtbar'])}** |")
    w(f"| Wächter-Summe `--messen` (Auf Lager + Nicht vorrätig) | 4'688 | {z(N['waerter_summe_schaetzung'][0])}–{z(N['waerter_summe_schaetzung'][1])} (Schätzung: dieselben ~1 % Doppelzählung) |")
    w(f"| Admin `collection.productsCount` (alle Status) | {z(N['alle_status_vorher'])} | {z(N['alle_status_nachher'])} (davon Entwurf {z(N['status_nachher']['DRAFT'])}) — liegt weiter über 5'000, zählt aber nicht (siehe 1) |")
    w(f"| ausgeklammert | – | {z(A['faellt_raus'])}: {z(N['fall_mit_tag_elektronik'])} mit Tag `elektronik` (Smartwatch-Familie) + {N['fall_ohne_tag_elektronik']} ohne Tag (UND-Nebenwirkung, siehe 4.5) |")
    w("| Waisen Teilbaum / Hauptmenü | 972 ohne Kind (Information) | **0 / 0** (nach dem Einzel-Tag) |")
    w(f"| Kern 12 Kategorien | 1'060 | {N['kern_summe_alt_neu'][1]} |")
    w(f"| Typen im Rest | – | " + ", ".join(f"{t} {z(n)}" for t, n in N["typ_rest"][:5]) + " |\n")
    w("Live-Gegenprobe der Waisenfreiheit (Shopifys eigene Mitgliedschaft, nicht meine Regelrechnung): die 1'019 ausgeklammerten Produkte mit Tag `elektronik` stehen ALLE in den sechs Familien-Kindern (smartwatches-wearables 820, smartwatches 588, fitness-tracker-smartbands 237, uhrenarmbaender-smartwatch 246, smartwatch-zubehoer 29, smarte-brillen-ki 11 aktive Mitglieder live); von den 200 Produkten ohne Tag stehen 199 in dem Kind mit ihrem sort-Tag, das 200. («WLAN-Schalter, Tipp- & Rastfunktion») live in `wlan-geraete` und `elektronik-nach-anschluss`; die eine echte Waise («Smarter Rolladenmotor mit Zigbee», Typ Wohnen & Deko, nur Tag `sort-smart-home-geraete`, live an allen 93 Kindern per `inCollection` = in keinem) bekommt das Vorarbeit-Tag `elektronik` und bleibt im Hub.\n")
    w("### 4.3 Kern-Kategorien\n")
    w("| Kategorie (sort-Tag = Kind) | alt im Hub | bleibt | % |\n|---|---|---|---|")
    for n, (a, b) in kern.items():
        w(f"| {n} | {a} | {b} | {pz(b, a)} |")
    w(f"| **alle 12** | {N['kern_summe_alt_neu'][0]} | **{N['kern_summe_alt_neu'][1]}** | {pz(N['kern_summe_alt_neu'][1], N['kern_summe_alt_neu'][0])} |\n")
    w(f"Der Verlust (200) entsteht ausschliesslich durch die UND-Nebenwirkung: Produkte, die nur über einen sort-Tag im Hub standen (ohne `elektronik`), fallen mit heraus — in jedem UND-Umbau (Basis allein: 201). Die Familien-Bedingungen nehmen KEIN Produkt der 12 Kategorien heraus (Verlust je Kategorie 0). Alle 200 bleiben in ihrem Kind erreichbar (Tastaturen 61 im Kind, 32 im Hub). Optional (NICHT Teil des Plans, Kriterium 6: Massen-Tags): das Einzel-Tag `elektronik` an allen {OS['sort_only_produkte']} Produkten brächte den Kern auf 1'060 von 1'060 (Hub {z(OS['alle_200']['hub_nachher'])}, {d(OS['alle_200']['tage_11_je_h'])} Tage streng); nur an den {OS['davon_andere_typen']} Nicht-Gaming-Produkten (Typ ≠ Gaming-Zubehör): Kern {OS['nur_nicht_gaming']['kern']} ({pz(OS['nur_nicht_gaming']['kern'], 1060)}), Tastaturen {OS['nur_nicht_gaming']['tastaturen'][1]} von {OS['nur_nicht_gaming']['tastaturen'][0]}, Hub {z(OS['nur_nicht_gaming']['hub_nachher'])}, {d(OS['nur_nicht_gaming']['tage_11_je_h'])} Tage. Die {OS['davon_typ_gaming_zubehoer']} Gaming-Zubehör-Produkte gehören ohnehin ins Kind «Gaming & VR». Nur nötig, wenn jemand die Kern-Beispiele im Hub vollständig sehen will (Folgeaufgabe F5).\n")
    w("### 4.4 Zufluss und Tage bis 5'000\n")
    w("| Tempo | Annahme | Luft 1'575 → Tage |\n|---|---|---|")
    w(f"| gemessene Spitze, streng | 11 je Stunde = 264/Tag, alle Neuen bleiben | **{d(tA['stoss_gemessen_11_je_h_alle_bleiben'])}** |")
    w(f"| gemessene Spitze, realistisch | 264/Tag × 79 % (nach den 20 ausgeklammerten von 94) | {d(tA['stoss_gemessen_11_je_h_realistisch'])} |")
    w(f"| Spitze 15 je Stunde (B), streng / realistisch | 360/Tag | {d(tA['spitze_15_je_h_alle_bleiben'])} / {d(tA['spitze_15_je_h_realistisch'])} |")
    w(f"| Tempo der letzten 24 h im Rest | {A['neu_in_rest']['n24']} Neue | {d(tA['rate_24h'])} |")
    w(f"| 7-Tage-Schnitt im Rest | {A['neu_in_rest']['n7']} Neue / 7 | {z(int(tA['rate_7d_schnitt']))} |\n")
    w("Der Zufluss kommt in Stössen (06.12. 13, 07.12. 27, 08.12. 51 in 3,5 Stunden; zwei Wochen davor 2–19 je Tag); die Stösse folgen dem CJ-Punkte-Reset 00:00 UTC (Runner 1 meldete 03:35 «Tagesbudget erschöpft»), seit 03:27 UTC Stillstand. Beim nächsten Stoss (nach 00:00 UTC) ist der Abstand zur Grenze das, was zählt: 1'575 Produkte Luft.\n")
    w("### 4.5 Nebenwirkungen (alle geprüft)\n")
    w(f"- **UND-Nebenwirkung:** {N['fall_ohne_tag_elektronik']} Produkte ohne Tag `elektronik` verlassen den Hub (Gaming-Zubehör 101, Tastaturen/Mäuse/Kopfhörer/… 99); alle bleiben in ihrem Kind. 1 echte Waise → Einzel-Tag.")
    w("- **Hub-Text und Meta:** Beschreibung (2'580 Zeichen) nennt keine Produktzahl; «Elektronik im Überblick» verlinkt «Smartwatches & Wearables» weiterhin; das Meta «… Powerbanks, Kopfhörer, Smartwatches, Drohnen, Beamer …» beschreibt die Rubrik Elektronik, nicht den Inhalt des Produktrasters → **keine Textänderung nötig** (Entscheid; `elektronik_seo_0512.py` Hub-Eintrag Z. 452 bleibt).")
    w(f"- **Menü:** unverändert (kein `menuUpdate`); «Smartwatches & Wearables» bleibt im Menü Elektronik und im Hauptmenü «Uhren». Die 114 Weiterleitungen auf `/collections/elektronik-technik` bleiben gültig (Handle ändert sich nicht).")
    w(f"- **`unterkat_abdeckung.py` (wöchentlich):** die Quote «Hub-Mitglieder ohne Kind» steigt formal von {pz(AL['hub_ohne_kind'], ka['hub_berechnet'])} auf {pz(AL['hub_ohne_kind'], N['sichtbar'])} (Zähler bleibt, Nenner sinkt: die ausgeklammerte Familie war zu 100 % in Kindern); sie war schon über der Schwelle 20 % (⚠️) und bleibt es — kein neuer Alarm, aber Anlass für die Folgeaufgabe F1.")
    w("- **Google/Merchant/Kanäle:** Kollektionsmitgliedschaft ändert keinen Produktstatus; Hub bleibt in 9 Kanälen. **Kollektionen-Kurator-Skripte** (`querbeet_kuratieren`, `bewertungen_prio`) lesen den Hub als «Welt»: Smartwatches kommen dort nicht mehr vor — gewollt (eigene Welt `smartwatches-wearables`).")
    w("- **Sortierung MANUAL:** Seite 1 zeigt die ältesten verbleibenden Mitglieder; nach dem Schnitt Seite 1 per WebFetch ansehen (Schritt 7). Neue Ware hängt hinten an.\n")
    w("## 5 Ausführbare Spezifikation\n")
    w("Reihenfolge fest; jeder Schritt hat ein Abbruchkriterium. Container-Neustarts (etwa alle 25 Minuten): Schritt 5 ist nach dem Rücklesen idempotent — nach einem Abbruch NIE blind erneut schreiben, sondern zuerst `c_pruefen.py --nachher` (liest die Live-Regel).\n")
    for s in SCHRITTE:
        w(f"**Schritt {s['nr']} — {s['was']}.** {s['wie']}" + (f" _Abbruch/Rückweg, wenn:_ {s['abbruch_wenn']}" if s["abbruch_wenn"] else ""))
        w("")
    w("Zielregel (Eingabe `ruleSet` von `collectionUpdate`, id `" + HUB_ID + "`):\n")
    w("```json\n" + json.dumps(ZIEL, ensure_ascii=False, indent=1) + "\n```\n")
    w("Vorarbeit-Tag (Schritt 2):\n")
    w("```graphql\nmutation { tagsAdd(id: \"" + FIX["id"] + "\", tags: [\"elektronik\"]) { node { ... on Product { tags } } userErrors { message } } }\n```\n")
    w("Gates (aus `c_plan.json` «ausfuehrung.grenzen»): sichtbar nachher 3'000–4'000; Admin-Zähler (aktiv) 3'300–3'700 und zweimal gleich; Abweichung Export-Rechnung ↔ Live ≤ 5; Waisen 0; Kern ≥ 75 % (Beispiele je ≥ 50 %); Eichung ≤ 3.\n")
    w("## 6 Code-Änderungen (Datei, Stelle, was, Test)\n")
    w("Zeilennummern: Stand 08.12.2026 05:30 UTC (Arbeitsbaum, die drei Dateien waren unverändert gegenüber dem letzten Commit); verschieben sie sich, gilt der genannte Anker (Funktionsname/Konstante). Nur Python-Dateien ändern sich → der Aufseher (`fixer_keepalive.sh`) muss NICHT neu gestartet werden (er ruft die Wächter bei jedem Lauf frisch auf, Z. 1830–1839 und `tools/taegliche_pruefungen.py` Z. 57/59). Änderungen an `automation/kategorien_anlegen.mjs`, `lib/kategorien.mjs`, `lib/menue_plan.mjs` sind NICHT nötig (der Hub steht nicht in KATEGORIEN) — sie lägen ohnehin nur auf origin/main (PR).\n")
    w("| # | Datei | Stelle | Was | Test |\n|---|---|---|---|---|")
    for i, c in enumerate(CODE, 1):
        w(f"| {i} | `{c['datei']}` | {c['stelle']} | {c['was']} | {c['test']} |")
    w("")
    w("Reihenfolge der Umsetzung (= Schritt 0): 1) `filtergrenze_reparieren.py` (Tor `hub_waisen`, TITLE, Warteschleife, `--zurueck <Handle>`, `NUR`), 2) Wächter, 3) Selbsttests grün; erst danach Schritt 1 ff. `c_pruefen.py` (fertig, getestet: Selbsttest + `--vorher` mit zwei Exporten) braucht keine Änderung.\n")
    w("## 7 Wächter und Schwellen\n")
    for k, v in WAECHTER.items():
        w(f"- **{k}:** {v}")
    w("")
    w("Spiegel-Prüfung (täglich, `filtergrenze_wache.py`): für jede der 11 NICHT-Bedingungen muss das Kind existieren, eine Smart-Kollektion sein, ODER-Satz oder Einzelregel tragen, die positive Gegenbedingung enthalten und im Menü-Teilbaum des Hubs stehen; ausserdem Live-Regel des Hubs = PLAN (`gleich()`). Zuordnung (aus `c_plan.json` «ausfuehrung.spiegel»):\n")
    w("| NICHT-Bedingung | Kind | positive Kind-Regel |\n|---|---|---|")
    for s_ in SPIEGEL:
        w(f"| {' '.join(s_['nicht_bedingung'])} | {s_['kind']} | {' '.join(s_['kind_regel_positiv'])} |")
    w("")
    w("## 8 Dokumentation\n")
    w("| Datei | Was |\n|---|---|")
    for d_ in DOKU:
        w(f"| `{d_['datei']}` | {d_['was']} |")
    w("")
    w("## 9 Rückweg\n")
    w(f"- **Quelle:** {RUECKWEG['quelle_regel']}.")
    w(f"- **Mit Werkzeug:** `{RUECKWEG['befehl_werkzeug']}`.")
    w("- **Ohne Werkzeug:**\n\n```bash\n" + RUECKWEG["befehl_ohne_werkzeug"] + "\n```\n")
    w(f"- **Danach:** {RUECKWEG['danach']}")
    w("- **Auslöser:** " + "; ".join(RUECKWEG["ausloeser"]) + ".")
    w(f"- **Dauer:** {RUECKWEG['dauer']}\n")
    w("## 10 Dauerhaftigkeit: wer könnte die Änderung entwerten?\n")
    w("| Möglicher Verursacher | Wirkung | Schutz |\n|---|---|---|")
    w("| `cj_category_fill.mjs`, `cj_trending_import.mjs` (Zufluss, Tag `elektronik`) | der Hub wächst weiter mit allen Neuen, die keine NICHT-Bedingung treffen (20 von 94 treffen sie: alle Smartwatches) | keine Änderung nötig; Schwellen ℹ️ 4'000 / ⚠️ 4'300; Leiter |")
    w("| `suchbegriff_kollektionen.py` (täglich ab 06:00 UTC, Feeder `such-smartband`) | hängt Tags nur an (`feeder_regel` entfernt nie eine Bedingung; Sicherung `dropship/_feeder_regeln_alt.json`); Produkte mit `such-smartband` verlassen den Hub UND stehen im Kind — konsistent | Spiegel-Prüfung meldet, falls ein Handwerkzeug eine Kind-Regel verkürzt |")
    w("| `anschluss_seiten.py` (Tags `anschluss-*`, läuft gerade über Neuimporte) | berührt die 11 Bedingungen nicht | – |")
    w("| `gruppenstempel_typ.py` (Typ Elektronik → Uhren, alle 20 h), `produkttyp_vereinheitlichen.py` | die neue Regel hat KEINE TYPE-Bedingung → `typ_regeln()` nimmt den Hub nicht auf, keine neue Sperre | Test in der Nachprüfung: Typwechsel eines Hub-Produkts nicht blockiert (Stichprobe `sperrgrund`) |")
    w("| `kategorie_rein_2.py` (täglich, CFG) | Hub nicht in CFG → schreibt die Regel nicht; ein CFG-Eintrag wäre der einzige Weg, wie ein Tageslauf den Schnitt binnen 24 h überschriebe | Kommentar in CFG (Abschnitt 6) |")
    w("| `kategorien_anlegen.mjs` PHASE=sammlungen (origin/main, Handwerkzeug) | Hub nicht in KATEGORIEN; könnte aber Familien-Kinder auf EINE Tag-Regel umstellen → Titelbedingungen im Kind weg, Hub-NICHT-Bedingungen blieben → Waisen | Spiegel-Prüfung (täglich) |")
    w("| `filtergrenze_reparieren.py` (Handwerkzeug) | `--zurueck` ohne Handle würde auch die anderen drei PLAN-Schnitte zurückdrehen | Handle-Filter (Abschnitt 6) |")
    w("| Container-Neustart / Snapshot-Rückfall (Journal 25.08.) | ein alter Snapshot ändert Shop-Daten nicht (Regel liegt bei Shopify) | Schritt 5 nach Neustart nicht wiederholen, erst lesen |\n")
    w("### Weitere Risiken\n")
    w("| Risiko | Einschätzung | Gegenmassnahme |\n|---|---|---|")
    for r_ in RISIKEN:
        w(f"| {r_['risiko']} | {r_['einschaetzung']} | {r_['gegenmassnahme']} |")
    w("")
    w("## 11 Leiter und Folgeaufgaben\n")
    w("Wenn der Hub trotz allem wieder auf ≥ 4'000 steigt: die nächste Stufe wird nach dem Muster von Schritt 4–7 geschrieben (NICHT-Bedingungen anhängen, `ERWARTET_SPANNE` anpassen). Alle Stufen sind gegen den Export waisenfrei gerechnet (Waisen 0) und kosten wenig Kern:\n")
    w("| Stufe | zusätzlich ausklammern | NICHT-Bedingungen neu | bleibt | zusätzlich raus | Kern | Tage (11/h streng) | Tage (24 h) | Bemerkung |\n|---|---|---|---|---|---|---|---|---|")
    w(f"| 1 | Smartwatch-Familie (JETZT) | 11 | {z(A['bleibt'])} | {z(A['faellt_raus'])} | {N['kern_summe_alt_neu'][1]} | {d(tA['stoss_gemessen_11_je_h_alle_bleiben'])} | {d(tA['rate_24h'])} | siehe oben |")
    for l in LEITER:
        w(f"| {l['stufe']} | {l['familie']} | {len(l['neue_nicht_bedingungen'])} | {z(l['bleibt'])} | {z(l['zusaetzlich_raus'])} | {l['kern_12_kategorien_neu']} | {d(l['tage_11_je_h_alle_bleiben'])} | {d(l['tage_24h'])} | {l['bemerkung']} |")
    w("\nDie Leiter verlängert die Luft nur um je 0,2–1,3 Tage beim Stosstempo (Haushaltsgadgets, Sicherheit, Büro lenken keine Neuware ab): sie ist ein Notanker, KEINE Dauerlösung. Die Dauerlösung ist die Kategorisierung der Neuware:\n")
    w(f"- **F1 (empfohlen, Folgeauftrag):** tägliche Kategorisierung neuer Elektronik nach dem Muster von `suchbegriff_kollektionen.py` (`TAGE=2`, Titelmuster → `sort-…`-Tag des passenden Kindes). Beleg: {MIX['bleibende_ohne_kind']} der 74 bleibenden Neuen der letzten 7 Tage stehen in KEINEM Kind, darunter viele Kerngeräte (Gaming-Tastaturen, Mäuse, Bluetooth-Lautsprecher, Ladegeräte, Projektoren, Türklingel) — sie sind in den Kinder-Seiten unsichtbar und blähen den Hub. Mit Tags landen sie im Kind und können (Stufe n der Leiter) ausgeklammert werden; die Quote «ohne Kind» (`unterkat_abdeckung`, heute 21 %) sinkt.")
    w("- **F2 (optional):** `filtergrenze_reparieren.py --leiter` — schreibt bei ≥ 4'300 selbst die nächste Stufe (nur mit `LEITER=1`, nach Waisen-Tor und Sicherung). Nicht Teil dieses Plans (automatische Regelschreibung am Live-Hub braucht eigene Abnahme).")
    w("- **F3:** klassische Uhren (Abschnitt 3.1) erneut bewerten, wenn Stufe 3 erreicht wird.")
    w(f"- **F5 (optional):** Einzel-Tag `elektronik` an den {OS['davon_andere_typen']} Nicht-Gaming-Produkten, die nur über einen sort-Tag im Hub standen (Zahlen in 4.3) — nur auf Wunsch.")
    w("- **F4:** `tools/elektronik_filter_wache.py --messen` zählt «Auf Lager» + «Nicht vorrätig» doppelt (44) — Wächter-Zahl 1 % zu hoch; die Schwelle ist dadurch konservativ, eine Korrektur ist nicht nötig.\n")
    w("## 12 Rechenweg, Belege, Unbelegtes\n")
    w("| Schritt | Skript (alle in diesem Ordner, nur lesend) | Ergebnis |\n|---|---|---|")
    w("| frische Regeln der 94 Kollektionen | `c_lesen.py` (nutzt `a_unterbaum.py`) | Scratchpad `c0812/unterbaum_frisch.json` |")
    w("| frischer Voll-Export (Bulk-Lese-Abfrage) | `a_export.py` | Scratchpad `c0812/katalog.json` (57 MB, nicht im Repo) |")
    w("| Storefront-Menge des Hubs | `a_storefront.py` | Scratchpad `c0812/sf_hub_c.json` |")
    w("| Rechenbausteine | `c_kern.py` | Regelauswertung (Shopify-Semantik, geeicht) |")
    w("| alle Optionen | `c_rechnen.py`, `c_rechnen2.py` | `c_rechnung.json` |")
    w("| erschöpfende Familien-Suche (65'536 Teilmengen) + optionaler Tag-Schritt | `c_suche.py` | `c_rechnung.json` «familien_suche», «optional_sort_only_tags» |")
    w("| Gegenprobe mit Shopifys Live-Mitgliedschaft | `c_gegenprobe.py` | Scratchpad `c0812/gegenprobe_live.json` |")
    w("| Sicherung der alten Regel | `c_sicherung.py` | `c_sicherung_hub_regel_vorher.json` |")
    w("| Plan | `c_plan.py` | `c_plan.json`, `c_plan.md` |")
    w("| Vorher-/Nachher-Prüfer für die Ausführung | `c_pruefen.py` (`--vorher`, `--nachher`, `--rueckweg`, `--selbsttest`) | GO/NO-GO, OK/ROLLBACK |\n")
    w("Wiederholen: `python3 c_lesen.py` → `python3 a_export.py <Scratchpad>/c0812/katalog.json` (vorher `.zustand.json` löschen) → `python3 a_storefront.py elektronik-technik <Scratchpad>/c0812/sf_hub_c.json` → `python3 c_rechnen.py` → `python3 c_rechnen2.py` → `python3 c_suche.py` → `python3 c_gegenprobe.py` → `python3 c_plan.py`.\n")
    w("**Unbelegt / offen:** (1) Ob Shopify die 5'000 an den verschiedenen Produkten (4'644) oder an der Wächter-Summe (4'688) misst — Plan rechnet streng mit 4'000 Obergrenze, der Unterschied (1 %) ist eingerechnet. (2) Die tatsächliche Dauer der Shopify-Neuberechnung bei 6'418 Mitgliedern (bei den drei früheren Schnitten 1–12 Minuten). (3) Wer den Hub um 04:05:19Z geändert hat (`updatedAt`; Regel unverändert) — kein Einfluss auf den Plan. (4) Das Verhalten der Anschluss-Tag-Vergabe, die zwischen 04:40 und 05:06 UTC 20 weitere Produkte erfasste (Option B wurde dadurch 20 kleiner) — berührt Option A nicht. (5) Live-Regel und Zähler können sich bis zur Ausführung ändern; `c_pruefen.py --vorher` rechnet unmittelbar vor dem Schreiben neu.\n")
    return "\n".join(md)


open(os.path.join(HIER, "c_plan.md"), "w", encoding="utf-8").write(baue_md())
print("c_plan.md geschrieben,", os.path.getsize(os.path.join(HIER, "c_plan.md")), "Bytes")
