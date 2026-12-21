#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""google_daten_stand.py — Google-Tagesstand (Merchant Center, Search Console, Analytics): ablegen, EINE Ampelzeile, Arbeitslisten (21.12.2026).

ANLASS: Betreiber 21.12.2026 «alle conector nutzen automatisierung», «merchant search analystig etc auch auto.». Google (Gratis-Einträge und
Suche) ist neben ChatGPT der einzige Kanal mit Käufen — gelesen wurde er nur von Hand: Search-Console-Schnappschuss an 18 von 64 Tagen, der
Merchant-Sperrstand war 2,4 T alt (Ampel 61 lebende Sperren, Merchant 73), die Gratis-Klicks fielen von 20 auf 3 je Woche, ohne dass eine
Zeile es meldete. Konnektoren gibt es nur in der Sitzung: die Routine «Google-Daten täglich» (Ablauf dropship/google_daten_runde_prompt.txt)
liest sie und gibt diesem Werkzeug die ROHEN Antworten (Dateien des Harness) oder kleine Zeilenlisten. Das Werkzeug rechnet die Kennzahlen
SELBST, prüft Vollständigkeit (hasMore/nextPageToken, Lücken, doppelte Zeilen) und Quersummen, legt den Tag ab, wertet die Regeln aus und
schreibt Arbeitslisten. Es ruft NIE einen Konnektor auf und ändert NICHTS am Shop; nur --merchant-sperren und --shopify LESEN den Shop.
Wer startet DICH? --zeile: automation/engine_keepalive.sh (ein Aufruf bei den Ampelzeilen) · --merchant-sperren, --shopify, --eintragen,
--arbeitslisten: die Routine · --selbsttest: tools/taegliche_pruefungen.py (GOOGLE-DATEN-TEST) · --mutation: von Hand nach jedem Umbau.

BEFEHLE
  --merchant-sperren AUS.json SEITE… [--ohne-shop]  Seiten von HYPD merchant_center_list_disapproved_products (Datei des Harness; die letzte,
        kleine Seite darf eine Kurzzeilen-Datei sein, siehe unten) → AUS.json (lebende Sperren je Feed-Sprache und Klasse) und erneuert
        dropship/_merchant_sperren_stand.json im bestehenden Format (+ codes_je_sprache, feed_labels, je Angebot erstellt/wartezustand).
        Abbruch, wenn die letzte Seite ein nextPageToken hat, eine mittlere keines, oder eine Zeile doppelt kommt (Schlüssel: Sprache, Feed-Label,
        Angebot — ein zweites Feed-Label ist KEIN Doppel, es wird gezählt). --ohne-shop: kein Abgleich mit dem Shop («lebend» unbekannt).
        IMPORT-WARTEZUSTAND (Prüfer 21.12.): vorläufige Crawl-Codes (…pending…, …slow_crawl) an Produkten, die jünger als 72 h sind (Shopify
        createdAt), zählen NICHT als lebende Sperre und lösen keinen Klassen-Alarm aus — eigene Zahl import_warten; ab 72 h zählen sie voll.
  --shopify AUS.json [JJJJ-MM-TT]   Bestellungen ab Tag − 12 (Kaufabgleich) + Landeseiten 28 T (ShopifyQL, Menschen, CH/LI) → AUS.json.
        Beide Abfragen mit Unsinn-Gegenprobe (Datum 2031 / Land «Atlantis» müssen 0 liefern). Speichert nur Host der Landeseite, keine Kundendaten.
  --eintragen STAND.json [--trocken]   prüfen, rechnen, idempotent ablegen: dropship/google-daten/JJJJ-MM-TT.json + Zeile in dropship/_google_daten.tsv
        (Exit 0 geschrieben/unverändert · 1 geschrieben, aber EINE Quelle abgelehnt/unklar (Merchant-Quersumme oder GA4-Sitzungssumme) — Grund
        steht da, neu abschreiben und erneut eintragen · 2 abgelehnt = nichts geschrieben)
  --zeile                            die Ampelzeile (Exit 0, sobald sie gedruckt ist — auch bei ⚠️ und «unklar»)
  --bericht                          Kennzahlen, Regeln, Gründe (Exit 0 ok, 1 ⚠️, 2 unklar)
  --arbeitslisten [JJJJ-MM-TT]       Arbeitslisten aus dem jüngsten (oder genannten) Stand → dropship/google-daten/arbeit_JJJJ-MM-TT.md (nur Listen;
        Abschnitt 7 «Preise» aus dem Trockenlauf-Bericht dropship/PREIS-BENCHMARK-1612.md, wenn er höchstens 7 T alt ist — nie --scharf)
  --pfad                             wohin geschrieben würde (der Selbsttest fragt das die Kopie, BEVOR er sie schreiben lässt)
  --selbsttest                       Fälle je Regel + Gegenproben, Befehle an einer Kopie an einem anderen Pfad (kein Netz, nur Wegwerf-Ordner)
  --mutation                         jede Schutzbedingung einzeln ausgebaut: der Selbsttest der Kopie MUSS fallen
Umgebung: GOOGLE_DATEN_ORDNER (statt dropship/), GOOGLE_DATEN_JETZT (ISO-Zeit mit Zone statt der Uhr).

EINGABE STAND.json (Dateipfade absolut; «DATEI@N» = Antwort ab startRow N, «ende=N» = Zeilenzahl, wenn die letzte Datei hasMore=true meldet):
  {"datum": "JJJJ-MM-TT" (= UTC-Tag von gelesen_utc), "gelesen_utc": "…Z",
   "quelle": {"merchant": "…", "gsc": "…", "ga4": "…", "shopify": "…"},           je gelieferter Quelle ein Text
   "merchant": {"konto_probleme": n,                                               merchant_center_list_account_issues: Zahl der issues
                "leistung_tage": [["JJJJ-MM-TT","ORGANIC"|"ADS",klicks,impr], …] oder {"datei": …}   performance [date, marketing_method], heute−14 … gestern
                "leistung_summe": {"7t": [["ORGANIC",klicks,impr], ["ADS",klicks,impr]], "vorwoche": […]}   performance [marketing_method] je 7-T-Fenster
                                  (Pflicht, wenn leistung_tage abgeschrieben ist; Klicks exakt, Impressionen ± max(2; 0,1 %) — gemessen 21.12.:
                                  Tageszeilen ADS 7'584 gegen Summe 7'585)
                "versand_veraltet_prozent": x oder null,                           wöchentliche Feed-Stichprobe (sonst null)
                "sperren": {"datei": "<AUS.json von --merchant-sperren>"},
                "angebote_28t": [["shopify_zz_<pid>_<vid>","Titel","ORGANIC",impr,klicks], …] oder {"datei": …},
                "angebote_summe": [["ORGANIC",klicks,impr], …]}                     performance [marketing_method] 28 T (Pflicht bei abgeschriebener
                                  Liste; Gratis-Klicks exakt, Impressionen der Liste ≤ Summe — Google meldet Angebote unter ~20 Impr. mit 0)
  Weicht eine Merchant-Quersumme ab, wird NUR Merchant abgelehnt (Tagesdatei: {"fehlt": …, "zustand": "abgelehnt"}); weicht die GA4-Sitzungssumme
  mehr als 2 % ab, wird NUR GA4 «unklar» — der Rest des Stands wird eingetragen (Exit 1). Sekunden und Warenkörbe bleiben exakt (sonst Exit 2).
   "gsc": {"tage_land": ["DATEI", "DATEI@250"], "seiten": [...], "anfrage_seite": [...],   OpenSEO: [date,country] / [page] / [query,page], 28 T
           "seiten_7t": [...], "seiten_vorwoche": [...]},                          nur montags (beide oder keines)
   "ga4": {"tage": [["JJJJ-MM-TT",sitzungen,sekunden,warenkoerbe], …], "tage_summe": [sitzungen,sekunden,warenkoerbe],
           "kaeufe": [["transactionId","JJJJ-MM-TT",anzahl,betrag], …], "kaeufe_summe": [anzahl,betrag]},
   "shopify": {"datei": "<AUS.json von --shopify>"}}
  Eine Quelle, die heute nicht lesbar war: {"fehlt": "Grund"} (dann ⚠️ in der Zeile). Fremde Felder, doppelte Felder, Zahlen mit Einheit,
  Quersummen ungleich «totals» → abgelehnt, nichts geschrieben.
KURZZEILEN (letzte, inline gekommene Sperren-Seite):  «# seite=2 zeilen=24 nextPageToken=null», dann je Zeile
  «de 15448803934593 56053019181441 image_unwanted_overlays:FREE_LISTINGS,SHOPPING_ADS item_limit_reached_ads_css:SHOPPING_ADS».
  Erste Spalte = Sprache aus der id; mit Feed-Label «de~EUR_123» (ohne Label gilt CHF_99383214465 — sobald es ein zweites Label gibt, immer mit Label).

KENNZAHLEN (je Quelle 8, gerechnet vom Werkzeug):
  merchant  konto_probleme · abgelehnt_lebend (Angebote mit Gratis-Sperre, Variante lebt, ACTIVE, im Google-Kanal; OHNE Import-Wartezustand) ·
            abgelehnt_lebend_de · gratis_klicks_7t [7 T, Vorwoche] · gratis_impr_7t · bezahlt_klicks_7t · versand_veraltet_prozent · feed_sprachen
            (daneben im Tagesstand, nicht im Ledger: import_warten, import_warten_de, wartezustand je Code, feed_labels)
  gsc       klicks_7t [7 T, Vorwoche] · impr_7t · klicks_28t · impr_28t · ch_anteil_prozent · klicks_gratis_eintrag_28t (utm_campaign=sag_organic) ·
            seiten_mit_klick_28t · staerkste_seite_prozent
  ga4       bestellungen_erwartet · kaeufe_gefunden · kaeufe_doppelt · kaeufe_fremd · nicht_messbar (Shop-App, shop.app-Kasse, Entwurf ohne Sitzung) ·
            warenkoerbe_7t · sekunden_je_sitzung_7t (nur Tage mit Urteil «ruhig», sonst leer — nie 0,1 s aus einer Welle) · bot_tage_7t
            (daneben im Tagesstand: bot.ohne_urteil_7t, bot.referenz_vorlauf)

AMPEL (UTC):  GOOGLE-DATEN: Merchant a abgelehnt (de d, ±n) · Import-Wartezustand w · Gratis-Klicks 7 T k (±%) · Suche k Klicks/7 T (±%) ·
              GA4 c Käufe gegen s Bestellungen · Stand JJJJ-MM-TT
  ⚠️ davor mit Gründen: Stand > 36 h · Quelle fehlt/abgelehnt/unklar · Merchant-Konto mit Problemen · neuer Ablehnungsgrund (≥ 5 lebende de/fr)
  oder Zuwachs ≥ 5 (sind ≥ 80 % der Produkte der Klasse jünger als 48 h: «→ Importer prüfen») · Feed-Sprachen geändert · Gratis-Klicks < 50 %
  der Vorwoche (Vorwoche ≥ 10) · Such-Klicks < 70 % der Vorwoche und ≥ 15 weniger · Suche-Fenster endet > 5 T vor dem Stand · GA4 ohne Kauf /
  doppelt / Kauf ohne Bestellung · Bot-Welle anhaltend (Tage mit Abgraser-Aufmerksamkeit ohne ruhige Referenz).
  Hinweise (kein ⚠️): Bot-Welle n T · neues Feed-Label X. Bot-Referenz = ruhige Tage mit ≥ 3 s je Sitzung, auch aus früheren Tagesständen;
  ein Tag ohne Urteil wird nie Referenz.
  ⚠️ GOOGLE-DATEN: unklar (…) — Ledger fehlt/leer/kaputt, Tagesdatei fehlt oder passt nicht zur Prüfsumme, Stempel in der Zukunft. Nie stille Entwarnung.
ARBEITSLISTEN: Titel-Kandidaten ohne Marken-/Navigationsanfragen (luxestyle, luxe style, luxestyle.ch …); «frei» erst nach den Sperrlisten
  (Einfrier-, 90-T-Liste auch für Produktseiten aus der Suche) und wenn keine Seite aus einem laufenden Versuch (Zufallsversuch 1207, koll_seo_1712,
  Batch 10) für dieselbe Anfrage rankt oder nach ihr benannt ist — sonst «gesperrt bis <Datum>».
"""
import collections
import datetime as dt
import hashlib
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

BAUM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # tools/ liegt hier; die Daten liegen unter dropship/
NAME = "GOOGLE-DATEN"
WARN = "\u26a0\ufe0f"            # «⚠️» mit Variationsselektor, so beginnen die Warnzeilen des Aufsehers
MINUS = "\u2212"
VERSION = 1
QUELLEN = ("merchant", "gsc", "ga4", "shopify")
LABEL = {"merchant": "Merchant", "gsc": "Search Console", "ga4": "GA4", "shopify": "Shopify"}
SPRACHEN = ("de", "fr", "it")
FREE = "FREE_LISTINGS"
GOOGLE_KANAL = "gid://shopify/Publication/302872297857"

# ---- Schwellen (SETZUNG 21.12.2026; Begründung in dropship/GOOGLE-DATEN-AUTOMATIK-2112.md §4) ----
ALT_STUNDEN = 36           # die Routine liest täglich; ein verpasster Lauf plus Puffer
ZUKUNFT_MIN = 5            # Uhrenabweichung
GRATIS_FAKTOR = 0.5        # Gratis-Klicks der letzten 7 T unter der Hälfte der Vorwoche …
GRATIS_MIN_VOR = 10        # … wenn die Vorwoche mindestens 10 hatte (darunter Rauschen)
SUCHE_FAKTOR = 0.7         # Such-Klicks unter 70 % der Vorwoche …
SUCHE_MIN_DIFF = 15        # … UND mindestens 15 weniger (42–62 Klicks je Woche: alles darunter ist Rauschen)
KLASSE_NEU_MIN = 5         # neuer Ablehnungsgrund: mindestens 5 lebende Angebote im de- und fr-Feed zusammen
KLASSE_ZUWACHS_MIN = 5     # bestehender Grund: so viel Zuwachs seit dem letzten Stand
GSC_LAG_TAGE = 5           # Search-Console-Fenster endet mehr als 5 T vor dem Stand → veraltet (normal: 3 T)
BOT_FAKTOR = 3.0           # Bot-Tag: Sitzungen über 3 × Median der wellenfreien Vortage …
BOT_SEKUNDEN = 3.0         # … UND weniger als 3 s Aufmerksamkeit je Sitzung (gemessen: Menschen 12–21 s, Welle 0,1–0,3 s)
BOT_REFERENZ_MIN = 3       # so viele wellenfreie Vortage braucht der Median, sonst kein Urteil
BOT_REFERENZ_TAGE = 7
KAUF_FENSTER_TAGE = 8      # Kaufabgleich: Bestellungen der letzten 8 Tage …
KAUF_REIF_STUNDEN = 48     # … die älter als 48 h sind (GA4 verarbeitet nach)
SHOPIFY_TAGE = 12          # so weit zurück liest --shopify Bestellungen (Rand für «GA4-Kauf ohne Bestellung»)
TITEL_MAX_POS = 20.99
TITEL_MIN_IMPR = 10
TITEL_MIN_ENTGANGEN = 1.0
CTR_ANNAHME = ((3.0, 0.10), (5.0, 0.05), (7.0, 0.03), (9.0, 0.02), (10.99, 0.015), (15.99, 0.01), (20.99, 0.005))   # ANNAHME, keine Messung
M_TITEL_MIN_IMPR = 150     # Merchant: Produkt mit ≥ 150 Gratis-Impressionen in 28 T …
M_TITEL_MAX_CTR = 0.01     # … und Klickrate unter 1 % → Titel-/Bild-Kandidat
M_VERSION_MIN_IMPR = 100   # Titelversionen vergleichen ab 100 Impressionen je Version
VERLIERER_MIN_IMPR = 50
VERLIERER_MIN_KLICKS = 3
VERLIERER_FAKTOR = 0.5
LANDESEITE_MIN_SITZ = 30
LANDESEITE_KLICKQUALITAET = (0.9, 10.0)   # Absprung ≥ 90 % und < 10 s → Klickqualität (Anzeige/Linkziel), nicht die Seite
LISTE_MAX = 12
TITEL_AUFTRAG_BIS = "2027-01-19"   # automation/google_titel_2112.py (Kontrollgruppe bis 19.01.2027): Produkt-SEO-Titel nur als Liste
KOLL_VERSUCH_BIS = "2026-12-28"    # dropship/kollektionstexte-1207/zuteilung.json, Entscheid 28.12.
KOLL_SEO_BIS = "2027-01-06"        # automation/koll_seo_1712.py, Nachmessung 06.01.2027
KOLL_BATCH10_BIS = "2026-12-28"    # dropship/kollektionstexte-batch10-0812/AUFTRAG.json: volles Messfenster 08.–28.12. (KOLLEKTIONSTEXTE-BATCH10-0812.md)
IMPR90_BIS = "2026-12-28"          # dropship/_google_impr_90t_2112.txt: frühestens ab 28.12.
# ---- Nachbesserung 21.12.2026 abends (Prüfer-Befunde 1–11; Begründung in dropship/GOOGLE-DATEN-AUTOMATIK-2112.md, Abschnitt «Nachbesserung») ----
WARTE_STUNDEN = 72         # Import-Wartezustand: vorläufige Crawl-Codes junger Produkte zählen erst ab 72 h als Sperre (gemessen 21.12. 18:26:
                           # 346 von 421 «lebenden» Sperren hatten NUR pending/slow crawl, alle an 18 Produkten, angelegt ab 20.12.)
IMPORTER_STUNDEN = 48      # Späher-Regel: sind ≥ 80 % der Produkte einer (echten) Klasse jünger als 48 h, liegt die Ursache im Importer
IMPORTER_ANTEIL = 0.8
FEED_LABEL_STANDARD = "CHF_99383214465"   # einziges Label bis zum DE-Markt (gemessen 21.12.: 1'042 von 1'042 Zeilen)
BOT_VORLAUF_STAENDE = 21   # so viele frühere Tagesdateien liefern ruhige Referenztage (eine Welle kann länger als das 14-T-Fenster dauern)
M_IMPR_TOLERANZ = (2, 0.001)   # Merchant-Quersumme Impressionen: |Δ| ≤ max(2; 0,1 %) — gemessen 21.12.: ADS-Tageszeilen 7'584, Summe 7'585
PREIS_BERICHT = "PREIS-BENCHMARK-1612.md"   # Trockenlauf-Bericht von automation/preis_benchmark.py (fester Name im Werkzeug)
PREIS_MAX_TAGE = 7         # Preis-Kandidaten nur aus einem Trockenlauf dieser Woche

KENNZAHLEN = {
    "merchant": ("konto_probleme", "abgelehnt_lebend", "abgelehnt_lebend_de", "gratis_klicks_7t", "gratis_impr_7t", "bezahlt_klicks_7t",
                 "versand_veraltet_prozent", "feed_sprachen"),
    "gsc": ("klicks_7t", "impr_7t", "klicks_28t", "impr_28t", "ch_anteil_prozent", "klicks_gratis_eintrag_28t", "seiten_mit_klick_28t",
            "staerkste_seite_prozent"),
    "ga4": ("bestellungen_erwartet", "kaeufe_gefunden", "kaeufe_doppelt", "kaeufe_fremd", "nicht_messbar", "warenkoerbe_7t",
            "sekunden_je_sitzung_7t", "bot_tage_7t"),
}
PAARE = ("gratis_klicks_7t", "gratis_impr_7t", "bezahlt_klicks_7t", "klicks_7t", "impr_7t")


def _spalten():
    s = ["datum", "gelesen_utc", "fehlt"]
    for q in ("merchant", "gsc", "ga4"):
        for k in KENNZAHLEN[q]:
            s += [f"{q}.{k}", f"{q}.{k}_vor"] if k in PAARE else [f"{q}.{k}"]
    return tuple(s + ["tagesdatei_sha"])


SPALTEN = _spalten()

WERKZEUG_KLASSE = {   # Ablehnungsklasse → wer sie abarbeitet (nur bestehende Werkzeuge; Kanal-Auswahl gehört dem GMC-Schaufenster)
    "image_unwanted_overlays": "automation/google_overlay_sichtung.py → automation/merchant_overlay_tausch.py (Stau: automation/overlay_stau_wache.py)",
    "image_too_small": "grösseres Bild nach vorne (automation/google_bild_tausch.py)",
    "landing_page_error": "nur melden: Seite fehlt/Entwurf läuft aus; zurück nur über das GMC-Schaufenster (PHASE=aufnehmen)",
    "tobacco_policy_violation": "Fehlurteil prüfen (automation/google_urteil_tags.py); nie von Hand in den Kanal zurück",
    "live_animals_policy_violation": "Fehlurteil prüfen (automation/google_urteil_tags.py); nie von Hand in den Kanal zurück",
    "image_link_slow_crawl": "Crawl hängt > 72 h: Bild-URL prüfen (HTTP 200, Grösse), Bild neu laden (automation/google_bild_tausch.py)",
    "image_link_pending_crawl": "Crawl hängt > 72 h: Bild-URL prüfen (HTTP 200, Grösse), Bild neu laden (automation/google_bild_tausch.py)",
    "image_link_internal_error": "warten; nach 4 T Bild neu laden (automation/google_bild_tausch.py)",
    "item_missing_required_attribute": "automation/merchant_issue_fix.py",
    "price_mismatch": "automation/merchant_issue_fix.py (Preis-Synchronisation)",
    "local_requirements_policy_violation": "nur melden (Vorgabe für Baby-/Kinderware) — Entscheid Betreiber",
}


class Fehler(Exception):
    """Eingabe abgelehnt: nichts wird geschrieben."""


class QuelleAbgelehnt(Fehler):
    """Nur EINE Quelle ist nicht glaubwürdig (Merchant-Quersumme, GA4-Sitzungssumme): sie wird «abgelehnt»/«unklar» eingetragen, der Rest bleibt."""


class Unklar(Exception):
    """Ablage nicht lesbar: die Ampel meldet «unklar», nie eine Entwarnung."""


# ---------- Grundbausteine ----------
def dropship():
    return os.environ.get("GOOGLE_DATEN_ORDNER") or os.path.join(BAUM, "dropship")


def tag_ordner():
    return os.path.join(dropship(), "google-daten")


def ledger_pfad():
    return os.path.join(dropship(), "_google_daten.tsv")


def tag_pfad(datum):
    return os.path.join(tag_ordner(), f"{datum}.json")


def arbeit_pfad(datum):
    return os.path.join(tag_ordner(), f"arbeit_{datum}.md")


def sperren_stand_pfad():
    return os.path.join(dropship(), "_merchant_sperren_stand.json")


def _tag(text, feld="datum"):
    if isinstance(text, str) and re.match(r"^\d{8}$", text):
        text = f"{text[:4]}-{text[4:6]}-{text[6:]}"
    if not isinstance(text, str) or not re.match(r"^\d{4}-\d{2}-\d{2}$", text):
        raise Fehler(f"{feld}: «{text}» ist kein Datum JJJJ-MM-TT")
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        raise Fehler(f"{feld}: «{text}» ist kein gültiges Datum")


def _zeit(text, feld="gelesen_utc"):
    if not isinstance(text, str):
        raise Fehler(f"{feld}: «{text}» ist keine Zeit")
    try:
        z = dt.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    except ValueError:
        raise Fehler(f"{feld}: «{text}» ist keine ISO-Zeit")
    if z.tzinfo is None:
        raise Fehler(f"{feld}: «{text}» braucht eine Zeitzone (…Z)")
    return z.astimezone(dt.timezone.utc)


def _iso(z):
    return z.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def jetzt_utc():
    text = os.environ.get("GOOGLE_DATEN_JETZT")
    if text:
        return _zeit(text, "GOOGLE_DATEN_JETZT")
    return dt.datetime.now(dt.timezone.utc)


def _ganz(wert, feld, null=False):
    if wert is None and null:
        return None
    if isinstance(wert, str) and re.match(r"^\d+$", wert.strip()):
        wert = int(wert.strip())
    if isinstance(wert, bool) or not isinstance(wert, (int, float)):
        raise Fehler(f"{feld}: «{wert}» ist keine ganze Zahl")
    if math.isnan(wert) or math.isinf(wert) or wert < 0 or wert != int(wert):
        raise Fehler(f"{feld}: «{wert}» ist keine ganze Zahl ≥ 0")
    return int(wert)


def _zahl(wert, feld, null=False, hoechstens=None):
    if wert is None and null:
        return None
    if isinstance(wert, str) and re.match(r"^\d+(\.\d+)?$", wert.strip()):
        wert = float(wert.strip())
    if isinstance(wert, bool) or not isinstance(wert, (int, float)):
        raise Fehler(f"{feld}: «{wert}» ist keine Zahl")
    if math.isnan(wert) or math.isinf(wert) or wert < 0:
        raise Fehler(f"{feld}: «{wert}» ist keine Zahl ≥ 0")
    if hoechstens is not None and wert > hoechstens:
        raise Fehler(f"{feld}: {wert} liegt über {hoechstens}")
    return float(wert)


def _ohne_doppelte(paare):
    d = {}
    for k, v in paare:
        if k in d:
            raise Fehler(f"Feld doppelt im selben Objekt: {k}")
        d[k] = v
    return d


def _nur(obj, erlaubt, was):
    if not isinstance(obj, dict):
        raise Fehler(f"{was}: Objekt erwartet")
    fremd = sorted(set(obj) - set(erlaubt))
    if fremd:
        raise Fehler(f"{was}: unbekannte Felder: {', '.join(fremd)}")


def kanonisch(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1) + "\n"


def sha16(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def schreibe(pfad, text):
    os.makedirs(os.path.dirname(pfad) or ".", exist_ok=True)
    halb = pfad + ".halb"
    with open(halb, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(halb, pfad)


def roh_lesen(pfad):
    """Antwort eines Konnektors, wie der Harness sie ablegt (JSON, auch als [{"type":"text","text":"{…}"}])."""
    try:
        text = open(pfad, encoding="utf-8").read()
    except OSError as e:
        raise Fehler(f"{pfad}: nicht lesbar ({e.strerror})")
    try:
        d = json.loads(text)
    except ValueError as e:
        raise Fehler(f"{pfad}: kein JSON ({str(e)[:60]})")
    if isinstance(d, list) and d and all(isinstance(t, dict) and t.get("type") == "text" and isinstance(t.get("text"), str) for t in d):
        try:
            d = json.loads("".join(t["text"] for t in d))
        except ValueError as e:
            raise Fehler(f"{pfad}: Text-Hülle ohne JSON ({str(e)[:60]})")
    return d


def _url_norm(url):
    return url.split("#")[0].split("?")[0]


def _pfad_von(url):
    p = re.sub(r"^https?://[^/]+", "", _url_norm(url))
    return p or "/"


def _zwilling(url):
    """Seite ohne Parameter und ohne Sprachpräfix (/fr/, /it/): Sprach-Zwillinge und Varianten zählen zusammen."""
    return re.sub(r"^/(fr|it|en)(?=/|$)", "", _pfad_von(url)) or "/"


# ---------- Search Console (OpenSEO) ----------
def gsc_lesen(refs, dims, was):
    """Antwort-Dateien EINER Abfrage zusammenführen → (von, bis, zeilen). «DATEI@N» = ab startRow N (Überlappung wird vorn abgeschnitten),
    «ende=N» = Zeilenzahl, wenn die letzte Datei hasMore=true meldet (der Konnektor meldet true, sobald rowCount == rowLimit)."""
    if isinstance(refs, str):
        refs = [refs]
    if not isinstance(refs, list) or not refs:
        raise Fehler(f"{was}: Liste der Antwort-Dateien fehlt")
    ende, teile = None, []
    for r in refs:
        if not isinstance(r, str) or not r.strip():
            raise Fehler(f"{was}: «{r}» ist kein Dateiname")
        if r.startswith("ende="):
            ende = _ganz(r[5:], f"{was}: ende")
            continue
        m = re.match(r"^(.*)@(\d+)$", r)
        teile.append((m.group(1), int(m.group(2))) if m else (r, None))
    if not teile:
        raise Fehler(f"{was}: keine Antwort-Datei")
    fenster, bisher, zeilen = set(), 0, []
    for i, (pfad, start) in enumerate(teile):
        d = roh_lesen(pfad)
        if not isinstance(d, dict) or d.get("ok") is not True or not isinstance(d.get("rows"), list):
            raise Fehler(f"{was}: {os.path.basename(pfad)} ist keine OpenSEO-Antwort (ok/rows fehlen)")
        if list(d.get("dimensions") or []) != list(dims):
            raise Fehler(f"{was}: {os.path.basename(pfad)} hat dimensions {d.get('dimensions')}, erwartet {list(dims)}")
        fenster.add((d.get("startDate"), d.get("endDate")))
        if not d.get("hasMore") and i < len(teile) - 1:
            raise Fehler(f"{was}: {os.path.basename(pfad)} meldet hasMore=false, danach folgen noch Dateien — Reihenfolge?")
        s = bisher if start is None else start
        if s > bisher:
            raise Fehler(f"{was}: {os.path.basename(pfad)} beginnt bei Zeile {s}, davor fehlen {s - bisher} Zeilen")
        weg = bisher - s
        if d["rows"] and weg >= len(d["rows"]):
            raise Fehler(f"{was}: {os.path.basename(pfad)} (ab Zeile {s}) bringt nichts Neues — doppelt?")
        zeilen += d["rows"][weg:]
        bisher += max(len(d["rows"]) - weg, 0)
    letzte = roh_lesen(teile[-1][0])
    if letzte.get("hasMore") and ende is None:
        raise Fehler(f"{was}: die letzte Datei meldet hasMore=true — ab Zeile {bisher} nachladen (oder «ende=N» angeben)")
    if ende is not None and bisher != ende:
        raise Fehler(f"{was}: {bisher} Zeilen gesammelt, ende={ende}")
    if len(fenster) != 1:
        raise Fehler(f"{was}: verschiedene Zeitfenster {sorted(fenster)}")
    gesehen, sauber = set(), []
    for z in zeilen:
        k = tuple(z.get("keys") or [])
        if len(k) != len(dims) or not all(isinstance(x, str) for x in k):
            raise Fehler(f"{was}: Zeile ohne passende keys {k}")
        if k in gesehen:
            raise Fehler(f"{was}: Zeile doppelt {k} — dieselbe Datei zweimal oder Überlappung ohne @startRow?")
        gesehen.add(k)
        sauber.append({"keys": k, "klicks": _ganz(z.get("clicks"), f"{was}: clicks"), "impr": _ganz(z.get("impressions"), f"{was}: impressions"),
                       "pos": _zahl(z.get("position"), f"{was}: position", null=True)})
    von, bis = fenster.pop()
    return _tag(von, f"{was}: startDate").isoformat(), _tag(bis, f"{was}: endDate").isoformat(), sauber


def gsc_kennzahlen(tage_land, seiten):
    """tage_land = gsc_lesen([date,country]), seiten = gsc_lesen([page]) desselben 28-T-Fensters → (kennzahlen, fenster_28t, fenster_7t)."""
    (von, bis, zl), (pv, pb, sz) = tage_land, seiten
    if (von, bis) != (pv, pb):
        raise Fehler(f"gsc: tage_land {von}–{bis} und seiten {pv}–{pb} haben verschiedene Fenster")
    v, b = _tag(von), _tag(bis)
    if (b - v).days != 27:
        raise Fehler(f"gsc: Fenster {von}–{bis} ist nicht 28 Tage (startDate = endDate − 27 angeben)")
    w7, w0 = b - dt.timedelta(days=6), b - dt.timedelta(days=13)
    k7 = i7 = k0 = i0 = kg = ig = kch = 0
    for z in zl:
        tag, land = _tag(z["keys"][0], "gsc.tage_land: date"), z["keys"][1]
        if not v <= tag <= b:
            raise Fehler(f"gsc.tage_land: Datum {tag} ausserhalb des Fensters {von}–{bis}")
        kg += z["klicks"]
        ig += z["impr"]
        if land == "che":
            kch += z["klicks"]
        if tag >= w7:
            k7, i7 = k7 + z["klicks"], i7 + z["impr"]
        elif tag >= w0:
            k0, i0 = k0 + z["klicks"], i0 + z["impr"]
    je_seite = collections.Counter()
    gratis = 0
    for z in sz:
        je_seite[_url_norm(z["keys"][0])] += z["klicks"]
        if "utm_campaign=sag_organic" in z["keys"][0]:
            gratis += z["klicks"]
    summe = sum(je_seite.values())
    kz = {"klicks_7t": [k7, k0], "impr_7t": [i7, i0], "klicks_28t": kg, "impr_28t": ig,
          "ch_anteil_prozent": round(100.0 * kch / kg, 1) if kg else None,
          "klicks_gratis_eintrag_28t": gratis,
          "seiten_mit_klick_28t": sum(1 for n in je_seite.values() if n >= 1),
          "staerkste_seite_prozent": round(100.0 * max(je_seite.values()) / summe, 1) if summe else None}
    return kz, [von, bis], [w7.isoformat(), bis]


def ctr_annahme(pos):
    for grenze, ctr in CTR_ANNAHME:
        if pos <= grenze:
            return ctr
    return 0.0


def titel_zeilen(anfrage_seite):
    """Anfrage×Seite → [seite, anfrage, impr, klicks, pos] mit Position ≤ 20,99 und ≥ 10 Impressionen (nach Seite ohne Parameter zusammengezählt)."""
    sammel = {}
    for z in anfrage_seite:
        if z["pos"] is None:
            continue
        k = (_url_norm(z["keys"][1]), z["keys"][0])
        a = sammel.setdefault(k, [0, 0, 0.0])
        a[0] += z["impr"]
        a[1] += z["klicks"]
        a[2] += z["pos"] * z["impr"]
    out = []
    for (seite, anfrage), (impr, klicks, gew) in sammel.items():
        pos = round(gew / impr, 1) if impr else None
        if impr >= TITEL_MIN_IMPR and pos is not None and pos <= TITEL_MAX_POS:
            out.append([seite, anfrage, impr, klicks, pos])
    return sorted(out, key=lambda r: (-r[2], r[0], r[1]))


def anfrage_seiten(anfrage_seite, anfragen):
    """Für die Anfragen der Titel-Kandidaten ALLE Seiten aus den Daten (auch unter 10 Impressionen) → {anfrage: [[seite, impr, pos], …]}.
    Damit prüft die Arbeitsliste, ob für dieselbe Anfrage eine Seite aus einem laufenden Versuch rankt (Befund 7)."""
    out = collections.defaultdict(dict)
    for z in anfrage_seite:
        if z["keys"][0] in anfragen:
            a = out[z["keys"][0]].setdefault(_url_norm(z["keys"][1]), [0, 0.0])
            a[0] += z["impr"]
            a[1] += (z["pos"] or 0.0) * z["impr"]
    return {q: sorted([[s, i, round(p / i, 1) if i else None] for s, (i, p) in d.items()], key=lambda r: (-r[1], r[0]))[:20]
            for q, d in sorted(out.items())}


def woche_zeilen(neu, alt):
    """Seiten der letzten 7 T gegen die 7 T davor, Sprach-Zwillinge und Parameter zusammengezählt → [seite, impr, klicks, impr_vor, klicks_vor]."""
    (nv, nb, nz), (av, ab, az) = neu, alt
    for von, bis, was in ((nv, nb, "seiten_7t"), (av, ab, "seiten_vorwoche")):
        if (_tag(bis) - _tag(von)).days != 6:
            raise Fehler(f"gsc.{was}: Fenster {von}–{bis} ist nicht 7 Tage")
    if _tag(ab) + dt.timedelta(days=1) != _tag(nv):
        raise Fehler(f"gsc: Vorwoche {av}–{ab} schliesst nicht an {nv}–{nb} an")
    summen = collections.defaultdict(lambda: [0, 0, 0, 0])
    for z in nz:
        s = summen[_zwilling(z["keys"][0])]
        s[0] += z["impr"]
        s[1] += z["klicks"]
    for z in az:
        s = summen[_zwilling(z["keys"][0])]
        s[2] += z["impr"]
        s[3] += z["klicks"]
    out = [[k] + v for k, v in summen.items() if v[2] >= VERLIERER_MIN_IMPR or v[3] >= VERLIERER_MIN_KLICKS]
    return {"fenster": [nv, nb], "fenster_vor": [av, ab], "zeilen": sorted(out, key=lambda r: (-r[3], r[0]))}


def gsc_block(b, datum):
    if b is None:
        return {"fehlt": "nicht geliefert"}
    if "fehlt" in b:
        _nur(b, ("fehlt",), "gsc")
        return {"fehlt": str(b["fehlt"])[:200]}
    _nur(b, ("tage_land", "seiten", "anfrage_seite", "seiten_7t", "seiten_vorwoche"), "gsc")
    for pflicht in ("tage_land", "seiten"):
        if pflicht not in b:
            raise Fehler(f"gsc.{pflicht} fehlt")
    tl = gsc_lesen(b["tage_land"], ("date", "country"), "gsc.tage_land")
    se = gsc_lesen(b["seiten"], ("page",), "gsc.seiten")
    kz, f28, f7 = gsc_kennzahlen(tl, se)
    if _tag(f28[1]) >= datum:
        raise Fehler(f"gsc: Fenster endet {f28[1]}, nicht vor dem Stand {datum} (endDate = heute − 3)")
    out = {"fenster_28t": f28, "fenster_7t": f7, "kennzahlen": kz, "titel_zeilen": None, "anfrage_seiten": None, "woche": None}
    if "anfrage_seite" in b:
        aq = gsc_lesen(b["anfrage_seite"], ("query", "page"), "gsc.anfrage_seite")
        if [aq[0], aq[1]] != f28:
            raise Fehler(f"gsc.anfrage_seite: Fenster {aq[0]}–{aq[1]} ≠ {f28[0]}–{f28[1]}")
        out["titel_zeilen"] = titel_zeilen(aq[2])
        out["anfrage_seiten"] = anfrage_seiten(aq[2], {r[1] for r in out["titel_zeilen"]})
    if ("seiten_7t" in b) != ("seiten_vorwoche" in b):
        raise Fehler("gsc: seiten_7t und seiten_vorwoche nur zusammen")
    if "seiten_7t" in b:
        out["woche"] = woche_zeilen(gsc_lesen(b["seiten_7t"], ("page",), "gsc.seiten_7t"),
                                    gsc_lesen(b["seiten_vorwoche"], ("page",), "gsc.seiten_vorwoche"))
    return out


# ---------- Merchant Center (HYPD) ----------
_ANGEBOT_RE = re.compile(r"^shopify_zz_(\d+)_(\d+)$", re.I)
_ID_RE = re.compile(r"^([a-z]{2})~([^~]+)~(shopify_zz_\d+_\d+)$", re.I)
_ZIEL_RE = re.compile(r"^[A-Z][A-Z_]+$")
_LABEL_RE = re.compile(r"^[A-Za-z0-9_]+$")
_WARTE_RE = re.compile(r"(?:^|_)pending(?:_|$)|(?:^|_)slow_crawl$")   # vorläufige Zustände: image_link_pending_crawl, image_link_slow_crawl, pending_…


def ist_wartecode(code):
    """Vorläufiger Crawl-/Verarbeitungszustand (Google holt das Bild noch), keine inhaltliche Sperre."""
    return bool(_WARTE_RE.search(str(code)))


def _sperr_zeile(r, quelle):
    rid = r.get("id") or str(r.get("name") or "").split("/")[-1]
    m = _ID_RE.match(str(rid))
    if not m:
        raise Fehler(f"{quelle}: unbekannte Angebots-ID «{rid}»")
    label = m.group(2)
    pid, vid = _ANGEBOT_RE.match(m.group(3)).groups()
    codes = {}
    for iss in r.get("itemIssues") or []:
        code = str(((iss.get("type") or {}).get("code")) or "").strip()
        if not code:
            raise Fehler(f"{quelle}: Meldung ohne code bei {rid}")
        ziele = {c.get("reportingContext") for c in ((iss.get("severity") or {}).get("severityPerReportingContext") or [])
                 if c.get("disapprovedCountries") and c.get("reportingContext")}
        codes[code] = sorted(set(codes.get(code, [])) | ziele)
    return {"sprache": m.group(1).lower(), "label": label, "pid": pid, "vid": vid, "titel": str(r.get("title") or ""), "codes": codes}


def _kurzzeilen(pfad, letzte):
    kopf, zeilen = None, []
    for nr, roh in enumerate(open(pfad, encoding="utf-8"), 1):
        z = roh.strip()
        if not z:
            continue
        if z.startswith("#"):
            n, t = re.search(r"zeilen=(\d+)", z), re.search(r"nextPageToken=(\S+)", z)
            if n and t:
                kopf = (int(n.group(1)), t.group(1))
            continue
        teile = z.split()
        sprache, _, label = (teile[0] if teile else "").partition("~")
        label = label or FEED_LABEL_STANDARD
        if len(teile) < 4 or not re.match(r"^[a-z]{2}$", sprache) or not _LABEL_RE.match(label) or not teile[1].isdigit() or not teile[2].isdigit():
            raise Fehler(f"{os.path.basename(pfad)} Zeile {nr}: «{z[:60]}» ist keine Kurzzeile (sprache[~label] pid vid code:ZIEL,ZIEL …)")
        codes = {}
        for c in teile[3:]:
            code, _, ziele = c.partition(":")
            ziele = [x for x in ziele.split(",") if x]
            if not re.match(r"^[a-z0-9_]+$", code) or not ziele or not all(_ZIEL_RE.match(x) for x in ziele):
                raise Fehler(f"{os.path.basename(pfad)} Zeile {nr}: «{c}» ist kein code:ZIEL,ZIEL")
            codes[code] = sorted(set(ziele))
        zeilen.append({"sprache": sprache, "label": label, "pid": teile[1], "vid": teile[2], "titel": "", "codes": codes})
    if kopf is None:
        raise Fehler(f"{os.path.basename(pfad)}: Kopfzeile «# … zeilen=N nextPageToken=…» fehlt")
    if kopf[0] != len(zeilen):
        raise Fehler(f"{os.path.basename(pfad)}: Kopf sagt {kopf[0]} Zeilen, gelesen {len(zeilen)} — unvollständig abgeschrieben?")
    if letzte and kopf[1] != "null":
        raise Fehler(f"{os.path.basename(pfad)}: letzte Seite mit nextPageToken — weiterblättern")
    if not letzte and kopf[1] == "null":
        raise Fehler(f"{os.path.basename(pfad)}: Seite ohne nextPageToken, danach folgen noch Dateien")
    return zeilen


def sperren_seiten(dateien):
    """Alle Seiten der Sperrliste → Zeilen (je Feed-Sprache und Angebot eine). Vollständigkeit und Doppel werden geprüft."""
    if not dateien:
        raise Fehler("keine Seite der Sperrliste")
    zeilen = []
    for i, p in enumerate(dateien):
        letzte = i == len(dateien) - 1
        try:
            anfang = open(p, encoding="utf-8").read(200).lstrip()
        except OSError as e:
            raise Fehler(f"{p}: nicht lesbar ({e.strerror})")
        if not anfang.startswith(("{", "[")):
            zeilen += _kurzzeilen(p, letzte)
            continue
        d = roh_lesen(p)
        if not isinstance(d, dict) or not isinstance(d.get("rows"), list) or "nextPageToken" not in d:
            raise Fehler(f"{os.path.basename(p)}: keine Seite von merchant_center_list_disapproved_products (rows/nextPageToken fehlen)")
        if letzte and d["nextPageToken"]:
            raise Fehler(f"{os.path.basename(p)}: letzte Seite hat ein nextPageToken — Liste unvollständig, weiterblättern")
        if not letzte and not d["nextPageToken"]:
            raise Fehler(f"{os.path.basename(p)}: Seite ohne nextPageToken, danach folgen noch Dateien — doppelt oder Reihenfolge?")
        zeilen += [_sperr_zeile(r, os.path.basename(p)) for r in d["rows"]]
    # Schlüssel MIT Feed-Label: derselbe Artikel unter einem zweiten Label (DE-Markt) ist kein Doppel (Prüfer 21.12., Befund 11)
    doppelt = [k for k, n in collections.Counter((z["sprache"], z["label"], z["pid"], z["vid"]) for z in zeilen).items() if n > 1]
    if doppelt:
        raise Fehler(f"Zeile doppelt {doppelt[:3]} — dieselbe Seite zweimal?")
    return zeilen


def _art(pid, vid, produkte):
    """Wie automation/merchant_sperren_klassen.art: lebend | ohneG | draft | tot."""
    p = produkte.get(pid)
    if not p or vid not in p["vids"]:
        return "tot"
    if p["status"] != "ACTIVE":
        return "draft"
    return "lebend" if p.get("onG") else "ohneG"


def _alter_stunden(p, jetzt):
    """Alter des Produkts in Stunden (Shopify createdAt) oder None — unbekannt gilt als ALT (lieber ein Alarm zu viel als eine stille Sperre)."""
    e = (p or {}).get("erstellt")
    if not e or jetzt is None:
        return None
    try:
        return (jetzt - _zeit(e, "produkt.erstellt")).total_seconds() / 3600
    except Fehler:
        return None


def sperren_auswerten(zeilen, produkte, jetzt=None):
    """produkte = {pid: {"status", "onG", "vids": set, "erstellt": ISO}} oder None (ohne Shop) → (fragment, angebote im Format von
    _merchant_sperren_stand.json, um Felder ergänzt). IMPORT-WARTEZUSTAND: an einem Produkt, das jünger als WARTE_STUNDEN ist, zählen vorläufige
    Codes (ist_wartecode) nicht als Sperre. Hat ein lebendes Angebot NUR solche Codes, zählt es in import_warten statt in abgelehnt_lebend und in
    keiner Klasse; die Codes stehen dann unter «wartezustand». Je Klasse zählt jung48 die Produkte unter IMPORTER_STUNDEN (Importer-Regel)."""
    angebote = {}
    for z in zeilen:
        a = angebote.setdefault((z["pid"], z["vid"]), {"titel": "", "sprachen": set(), "labels": set(), "codes": {}, "je_sprache": {}})
        if z["titel"] and (not a["titel"] or z["sprache"] == "de"):
            a["titel"] = z["titel"]
        a["sprachen"].add(z["sprache"])
        a["labels"].add(z["label"])
        for c, ziele in z["codes"].items():
            a["codes"].setdefault(c, set()).update(ziele)
            a["je_sprache"].setdefault(z["sprache"], {}).setdefault(c, set()).update(ziele)

    def gratis(codes):
        return {c for c, ziele in codes.items() if FREE in ziele}

    def zaehle(ziel, c, sprache, pid, jung48):
        k = ziel.setdefault(c, {"de": 0, "fr": 0, "it": 0, "pids": set(), "jung48": set()})
        if sprache in SPRACHEN:
            k[sprache] += 1
        k["pids"].add(pid)
        if jung48:
            k["jung48"].add(pid)

    abgelehnt = sum(1 for a in angebote.values() if gratis(a["codes"]))
    arten, klassen, warte, zustand = collections.Counter(), {}, {}, {}
    lebend = de = wart = wart_de = None
    if produkte is not None:
        lebend = de = wart = wart_de = 0
        for (pid, vid), a in sorted(angebote.items()):
            if not gratis(a["codes"]):
                continue
            x = _art(pid, vid, produkte)
            if x != "lebend":
                arten[x] += 1
                continue
            alter = _alter_stunden(produkte.get(pid), jetzt)
            jung = alter is not None and alter < WARTE_STUNDEN
            jung48 = alter is not None and alter < IMPORTER_STUNDEN
            echt = {s: {c for c in gratis(cs) if not (jung and ist_wartecode(c))} for s, cs in a["je_sprache"].items()}
            for s, cs in a["je_sprache"].items():
                for c in gratis(cs) - echt[s]:
                    zaehle(warte, c, s, pid, jung48)
            if not any(echt.values()):
                arten["warten"] += 1
                wart += 1
                wart_de += 1 if gratis(a["je_sprache"].get("de", {})) else 0
                zustand[(pid, vid)] = True
                continue
            arten["lebend"] += 1
            lebend += 1
            zustand[(pid, vid)] = False
            if echt.get("de"):
                de += 1
            for s, cs in echt.items():
                for c in cs:
                    zaehle(klassen, c, s, pid, jung48)

    def fertig(d):
        return {c: {"de": k["de"], "fr": k["fr"], "it": k["it"], "produkte": len(k["pids"]), "pids": sorted(k["pids"])[:10], "jung48": len(k["jung48"])}
                for c, k in sorted(d.items())}
    fragment = {"zeilen": len(zeilen), "angebote": len(angebote), "abgelehnt": abgelehnt, "abgelehnt_lebend": lebend,
                "abgelehnt_lebend_de": de, "feed_sprachen": sorted({z["sprache"] for z in zeilen}), "arten": dict(sorted(arten.items())),
                "klassen": fertig(klassen) if produkte is not None else None, "ohne_shop": produkte is None,
                "import_warten": wart, "import_warten_de": wart_de, "wartezustand": fertig(warte) if produkte is not None else None,
                "warte_stunden": WARTE_STUNDEN, "feed_labels": dict(sorted(collections.Counter(z["label"] for z in zeilen).items()))}
    liste = [{"pid": pid, "vid": vid, "titel": a["titel"], "sprachen": sorted(a["sprachen"]),
              "codes": {c: sorted(z) for c, z in sorted(a["codes"].items())},
              "codes_je_sprache": {s: {c: sorted(z) for c, z in sorted(cs.items())} for s, cs in sorted(a["je_sprache"].items())},
              "feed_labels": sorted(a["labels"]), "erstellt": ((produkte or {}).get(pid) or {}).get("erstellt"),
              "wartezustand": zustand.get((pid, vid))}
             for (pid, vid), a in sorted(angebote.items())]
    return fragment, liste


def produkte_laden(pids):
    """Admin-API (nur lesen): Status, Google-Kanal, Anlagedatum und Varianten je Produkt."""
    sys.path.insert(0, os.path.join(BAUM, "automation"))
    from kaufwille_zeile import gql
    out, pids = {}, sorted(set(pids))
    for i in range(0, len(pids), 50):
        r = gql("query($ids:[ID!]!,$g:ID!){nodes(ids:$ids){... on Product{id status createdAt onG:publishedOnPublication(publicationId:$g)"
                " variants(first:250){nodes{id}}}}}", {"ids": [f"gid://shopify/Product/{p}" for p in pids[i:i + 50]], "g": GOOGLE_KANAL})
        for n in r["nodes"]:
            if n:
                out[n["id"].split("/")[-1]] = {"status": n["status"], "onG": n["onG"], "erstellt": n.get("createdAt"),
                                               "vids": {v["id"].split("/")[-1] for v in n["variants"]["nodes"]}}
    return out


def merchant_sperren(aus, dateien, ohne_shop=False, jetzt=None, laden=None):
    jetzt = jetzt or jetzt_utc()
    try:
        zeilen = sperren_seiten(dateien)
        produkte = None if ohne_shop else (laden or produkte_laden)({z["pid"] for z in zeilen})
        fragment, liste = sperren_auswerten(zeilen, produkte, jetzt)
    except Fehler as e:
        print(f"ABGELEHNT — nichts geschrieben: {e}")
        return 2
    except Exception as e:  # noqa: BLE001 — Shop nicht lesbar
        print(f"ABGELEHNT — Shop-Abgleich gescheitert ({type(e).__name__}: {str(e)[:120]}); notfalls --ohne-shop")
        return 2
    fragment["abruf_utc"] = _iso(jetzt)
    schreibe(aus, kanonisch(fragment))
    stand = {"stand": jetzt.strftime("%Y-%m-%dT%H:%MZ"), "zeilen": len(zeilen), "angebote": liste,
             "quelle": f"HYPD merchant_center_list_disapproved_products (vollständig, {len(dateien)} Seite(n), nextPageToken leer; tools/google_daten_stand.py)",
             "feed_labels": fragment["feed_labels"], "warte_stunden": WARTE_STUNDEN}
    schreibe(sperren_stand_pfad(), json.dumps(stand, ensure_ascii=False, indent=1) + "\n")
    print(f"SPERREN: {len(zeilen)} Zeilen, {fragment['angebote']} Angebote, {fragment['abgelehnt']} mit Gratis-Sperre, lebend "
          f"{fragment['abgelehnt_lebend'] if not ohne_shop else '?'} (de {fragment['abgelehnt_lebend_de'] if not ohne_shop else '?'}), "
          f"Import-Wartezustand {fragment['import_warten'] if not ohne_shop else '?'}, Sprachen {','.join(fragment['feed_sprachen'])}, "
          f"Feed-Labels {','.join(fragment['feed_labels'])} → {aus} · Stand-Datei "
          f"{os.path.relpath(sperren_stand_pfad(), BAUM) if sperren_stand_pfad().startswith(BAUM) else sperren_stand_pfad()}")
    return 0


def _merchant_leistung_zeilen(x, was):
    """Kompakte Zeilen [datum, methode, klicks, impr] oder {"datei": rohe Antwort von merchant_center_get_product_performance}."""
    if isinstance(x, dict):
        _nur(x, ("datei",), was)
        d = roh_lesen(x["datei"])
        if not isinstance(d, dict) or not isinstance(d.get("rows"), list):
            raise Fehler(f"{was}: keine Antwort von merchant_center_get_product_performance")
        if d.get("nextPageToken"):
            raise Fehler(f"{was}: Antwort hat ein nextPageToken — limit erhöhen, nicht abschneiden")
        out = []
        for r in d["rows"]:
            t = r.get("date") or {}
            try:
                tag = dt.date(int(t["year"]), int(t["month"]), int(t["day"])).isoformat()
            except (KeyError, TypeError, ValueError):
                raise Fehler(f"{was}: Zeile ohne Datum (segments [date, marketing_method] verlangt)")
            out.append([tag, r.get("marketingMethod"), r.get("clicks"), r.get("impressions")])
        return out
    if not isinstance(x, list):
        raise Fehler(f"{was}: Liste [datum, methode, klicks, impr] oder {{\"datei\": …}} erwartet")
    return x


def _methoden_summe(x, was):
    """Quersumme aus merchant_center_get_product_performance mit segments ["marketing_method"]: [["ORGANIC", klicks, impr], …] oder
    {"datei": rohe Antwort} → {"ORGANIC": [klicks, impr], "ADS": [klicks, impr]}. Mehrere Zeilen derselben Methode werden addiert (gemessen
    21.12.: 28 T lieferte ORGANIC zweimal, die zweite mit 0/0 und nur einem Conversion-Wert); eine fehlende Methode = 0."""
    if isinstance(x, dict):
        _nur(x, ("datei",), was)
        d = roh_lesen(x["datei"])
        if not isinstance(d, dict) or not isinstance(d.get("rows"), list):
            raise Fehler(f"{was}: keine Antwort von merchant_center_get_product_performance")
        if d.get("nextPageToken"):
            raise Fehler(f"{was}: Antwort hat ein nextPageToken")
        x = [[r.get("marketingMethod"), r.get("clicks"), r.get("impressions")] for r in d["rows"]]
    if not isinstance(x, list):
        raise Fehler(f"{was}: Liste [[\"ORGANIC\"|\"ADS\", klicks, impr], …] erwartet")
    out = {"ORGANIC": [0, 0], "ADS": [0, 0]}
    for nr, z in enumerate(x, 1):
        if not isinstance(z, list) or len(z) != 3 or z[0] not in out:
            raise Fehler(f"{was} Zeile {nr}: [\"ORGANIC\"|\"ADS\", klicks, impr] erwartet")
        out[z[0]][0] += _ganz(z[1], f"{was} Zeile {nr} klicks")
        out[z[0]][1] += _ganz(z[2], f"{was} Zeile {nr} impr")
    return out


def _impr_passt(ist, soll):
    """Impressionen der Zeilen gegen die Summe: Google rundet die Summe minimal anders (gemessen 21.12.: ADS 7'584 gegen 7'585)."""
    return abs(ist - soll) <= max(M_IMPR_TOLERANZ[0], M_IMPR_TOLERANZ[1] * soll)


def merchant_leistung(x, gestern, quersumme=None):
    """→ (kennzahlen, fenster_7t, abweichungen). Abgeschriebene Tageszeilen brauchen die Quersumme je 7-T-Fenster; Klicks müssen exakt stimmen."""
    abgeschrieben = not isinstance(x, dict)
    zeilen = _merchant_leistung_zeilen(x, "merchant.leistung_tage")
    w7, w0 = gestern - dt.timedelta(days=6), gestern - dt.timedelta(days=13)
    summe = collections.defaultdict(lambda: [0, 0, 0, 0])
    gesehen = set()
    for nr, z in enumerate(zeilen, 1):
        if not isinstance(z, list) or len(z) != 4:
            raise Fehler(f"merchant.leistung_tage Zeile {nr}: [datum, methode, klicks, impr] erwartet")
        tag = _tag(z[0], f"merchant.leistung_tage Zeile {nr}")
        methode = z[1]
        if methode not in ("ORGANIC", "ADS"):
            raise Fehler(f"merchant.leistung_tage Zeile {nr}: Methode «{methode}» (ORGANIC oder ADS)")
        k, i = _ganz(z[2], f"Zeile {nr} klicks"), _ganz(z[3], f"Zeile {nr} impr")
        if k > i:
            raise Fehler(f"merchant.leistung_tage Zeile {nr}: {k} Klicks bei {i} Impressionen")
        if (tag, methode) in gesehen:
            raise Fehler(f"merchant.leistung_tage Zeile {nr}: {tag} {methode} doppelt")
        gesehen.add((tag, methode))
        if not w0 <= tag <= gestern:
            raise Fehler(f"merchant.leistung_tage Zeile {nr}: {tag} ausserhalb {w0}…{gestern} (startDate heute−14, endDate gestern)")
        s = summe[methode]
        if tag >= w7:
            s[0], s[1] = s[0] + k, s[1] + i
        else:
            s[2], s[3] = s[2] + k, s[3] + i
    g, a = summe["ORGANIC"], summe["ADS"]
    abweichung = []
    if quersumme is None:
        if abgeschrieben:
            raise Fehler("merchant.leistung_summe fehlt — die Quersumme je 7-T-Fenster (segments [\"marketing_method\"]) mitgeben")
    else:
        if not isinstance(quersumme, dict):
            raise Fehler("merchant.leistung_summe: {\"7t\": [[methode, klicks, impr], …], \"vorwoche\": […]} erwartet")
        _nur(quersumme, ("7t", "vorwoche"), "merchant.leistung_summe")
        for fenster, i in (("7t", 0), ("vorwoche", 2)):
            if fenster not in quersumme:
                raise Fehler(f"merchant.leistung_summe.{fenster} fehlt")
            soll = _methoden_summe(quersumme[fenster], f"merchant.leistung_summe.{fenster}")
            for methode in ("ORGANIC", "ADS"):
                k, im = summe[methode][i], summe[methode][i + 1]
                if k != soll[methode][0] or not _impr_passt(im, soll[methode][1]):
                    abweichung.append(f"Leistung {fenster} {methode}: Tageszeilen {k} Klicks/{im} Impr. ≠ Summe {soll[methode][0]}/{soll[methode][1]}")
    return ({"gratis_klicks_7t": [g[0], g[2]], "gratis_impr_7t": [g[1], g[3]], "bezahlt_klicks_7t": [a[0], a[2]]}, [w7.isoformat(), gestern.isoformat()],
            abweichung)


def merchant_angebote(x, quersumme=None):
    """[[angebot, titel, methode, impr, klicks]] oder {"datei": …} → (Gratis-Zeilen je (pid, titel): [pid, titel, impr, klicks], abweichungen).
    Quersumme (28 T, [marketing_method]): Gratis-Klicks exakt; Impressionen der Liste ≤ Summe (Google meldet kleine Angebote mit 0 Impressionen)."""
    if x is None:
        return None, []
    abgeschrieben = not isinstance(x, dict)
    if isinstance(x, dict):
        _nur(x, ("datei",), "merchant.angebote_28t")
        d = roh_lesen(x["datei"])
        if not isinstance(d, dict) or not isinstance(d.get("rows"), list):
            raise Fehler("merchant.angebote_28t: keine Antwort von merchant_center_get_product_performance")
        if d.get("nextPageToken"):
            raise Fehler("merchant.angebote_28t: Antwort hat ein nextPageToken — limit erhöhen")
        x = [[r.get("offerId"), r.get("title") or "", r.get("marketingMethod"), r.get("impressions"), r.get("clicks")] for r in d["rows"]]
    if not isinstance(x, list):
        raise Fehler("merchant.angebote_28t: Liste erwartet")
    summen = collections.defaultdict(lambda: [0, 0])
    org = [0, 0]
    for nr, z in enumerate(x, 1):
        if not isinstance(z, list) or len(z) != 5:
            raise Fehler(f"merchant.angebote_28t Zeile {nr}: [angebot, titel, methode, impr, klicks] erwartet")
        m = _ANGEBOT_RE.match(str(z[0] or ""))
        if not m:
            raise Fehler(f"merchant.angebote_28t Zeile {nr}: «{z[0]}» ist keine Angebots-ID shopify_zz_<pid>_<vid>")
        if z[2] not in ("ORGANIC", "ADS"):
            raise Fehler(f"merchant.angebote_28t Zeile {nr}: Methode «{z[2]}»")
        impr, klicks = _ganz(z[3], f"Zeile {nr} impr"), _ganz(z[4], f"Zeile {nr} klicks")
        if klicks > impr and impr:
            raise Fehler(f"merchant.angebote_28t Zeile {nr}: {klicks} Klicks bei {impr} Impressionen")
        if z[2] != "ORGANIC":
            continue
        org[0] += klicks
        org[1] += impr
        s = summen[(m.group(1), re.sub(r"\s+", " ", str(z[1])).strip())]
        s[0] += impr
        s[1] += klicks
    abweichung = []
    if quersumme is None:
        if abgeschrieben:
            raise Fehler("merchant.angebote_summe fehlt — die Quersumme 28 T (segments [\"marketing_method\"]) mitgeben")
    else:
        soll = _methoden_summe(quersumme, "merchant.angebote_summe")["ORGANIC"]
        if org[0] != soll[0] or org[1] > soll[1] + max(M_IMPR_TOLERANZ[0], M_IMPR_TOLERANZ[1] * soll[1]):
            abweichung.append(f"Angebote 28 T: Gratis-Klicks {org[0]} ≠ Summe {soll[0]} oder Impressionen {org[1]} > {soll[1]}")
    return sorted([[pid, titel, i, k] for (pid, titel), (i, k) in summen.items()], key=lambda r: (-r[2], r[0], r[1])), abweichung


SPERREN_FELDER = ("abgelehnt", "abgelehnt_lebend", "abgelehnt_lebend_de", "feed_sprachen", "klassen", "abruf_utc", "zeilen", "ohne_shop",
                  "import_warten", "import_warten_de", "wartezustand", "feed_labels")


def merchant_block(b, datum):
    if b is None:
        return {"fehlt": "nicht geliefert"}
    if "fehlt" in b:
        _nur(b, ("fehlt",), "merchant")
        return {"fehlt": str(b["fehlt"])[:200]}
    _nur(b, ("konto_probleme", "leistung_tage", "leistung_summe", "versand_veraltet_prozent", "sperren", "angebote_28t", "angebote_summe"), "merchant")
    for pflicht in ("konto_probleme", "leistung_tage", "sperren"):
        if pflicht not in b:
            raise Fehler(f"merchant.{pflicht} fehlt (nicht gelesen: «sperren»: null)")
    kz = {"konto_probleme": _ganz(b["konto_probleme"], "merchant.konto_probleme")}
    leistung, f7, abweichung = merchant_leistung(b["leistung_tage"], datum - dt.timedelta(days=1), b.get("leistung_summe"))
    kz.update(leistung)
    kz["versand_veraltet_prozent"] = _zahl(b.get("versand_veraltet_prozent"), "merchant.versand_veraltet_prozent", null=True, hoechstens=100)
    sp = None
    if b["sperren"] is not None:
        if not isinstance(b["sperren"], dict):
            raise Fehler("merchant.sperren: {\"datei\": …} oder null erwartet")
        _nur(b["sperren"], ("datei",), "merchant.sperren")
        sp = roh_lesen(b["sperren"]["datei"])
        fehlen = [f for f in SPERREN_FELDER if not isinstance(sp, dict) or f not in sp]
        if fehlen:
            raise Fehler(f"merchant.sperren: Datei stammt nicht von --merchant-sperren dieser Fassung (fehlt {', '.join(fehlen[:4])}) — heute neu erzeugen")
        if _zeit(sp["abruf_utc"], "sperren.abruf_utc").date() != datum:
            raise Fehler(f"merchant.sperren: Abruf vom {sp['abruf_utc'][:10]}, Stand ist {datum} — heute neu lesen")
    kz["abgelehnt_lebend"] = None if sp is None else _ganz(sp["abgelehnt_lebend"], "sperren.abgelehnt_lebend", null=True)
    kz["abgelehnt_lebend_de"] = None if sp is None else _ganz(sp["abgelehnt_lebend_de"], "sperren.abgelehnt_lebend_de", null=True)
    kz["feed_sprachen"] = None if sp is None else len(sp["feed_sprachen"])
    if kz["abgelehnt_lebend"] is not None and kz["abgelehnt_lebend_de"] > kz["abgelehnt_lebend"]:
        raise Fehler("merchant.sperren: mehr lebende Sperren im de-Feed als insgesamt")
    warten = None if sp is None else _ganz(sp["import_warten"], "sperren.import_warten", null=True)
    warten_de = None if sp is None else _ganz(sp["import_warten_de"], "sperren.import_warten_de", null=True)
    if warten is not None and warten_de > warten:
        raise Fehler("merchant.sperren: mehr Import-Wartezustand im de-Feed als insgesamt")
    angebote, abw_angebote = merchant_angebote(b.get("angebote_28t"), b.get("angebote_summe"))
    if abweichung + abw_angebote:
        raise QuelleAbgelehnt("Quersumme " + "; ".join(abweichung + abw_angebote) + " — Zeilen neu abschreiben")
    return {"fenster_7t": f7, "kennzahlen": {k: kz[k] for k in KENNZAHLEN["merchant"]},
            "klassen": None if sp is None else sp["klassen"], "abgelehnt_gesamt": None if sp is None else sp["abgelehnt"],
            "sprachen": None if sp is None else list(sp["feed_sprachen"]), "angebote_28t": angebote,
            "import_warten": warten, "import_warten_de": warten_de, "wartezustand": None if sp is None else sp["wartezustand"],
            "feed_labels": None if sp is None else dict(sp["feed_labels"])}


# ---------- GA4 + Shopify ----------
def bot_tage(tage, vorlauf=()):
    """tage = [[datum, sitzungen, sekunden, koerbe]] aufsteigend; vorlauf = Sitzungen ruhiger Tage VOR dem Fenster (aus früheren Tagesständen,
    aufsteigend) → {datum: True (Bot-Tag) | False (ruhig) | None (kein Urteil)}. Referenz sind NUR Tage mit Urteil False UND menschlicher
    Aufmerksamkeit (≥ BOT_SEKUNDEN je Sitzung). Ein Tag ohne Urteil oder mit Abgraser-Aufmerksamkeit wird nie Referenz — sonst verschiebt eine
    anhaltende Welle den Median, bis die Erkennung still erlischt (Prüfer 21.12., Befund 4: ab 01.01.2027 «0 Bot-Tage bei 0,1 s je Sitzung»)."""
    urteil, ruhig = {}, [s for s in vorlauf if s > 0]
    for d, sitz, sek, _ in tage:
        ref = ruhig[-BOT_REFERENZ_TAGE:]
        wenig = (sek / sitz if sitz else 0.0) < BOT_SEKUNDEN
        if len(ref) < BOT_REFERENZ_MIN:
            urteil[d] = None if wenig else False
        else:
            median = statistics.median(ref)
            urteil[d] = sitz > BOT_FAKTOR * median and wenig
        if urteil[d] is False and not wenig:
            ruhig.append(sitz)
    return urteil


def bot_vorlauf(zeilen, datum):
    """Ruhige Referenztage aus früheren Tagesdateien (Datum < datum) → {tag: sitzungen}: nur Urteil «ruhig» UND ≥ BOT_SEKUNDEN je Sitzung,
    je Tag aus dem jüngsten Stand. Unlesbare Dateien werden übersprungen — dann fehlt Referenz, und das ergibt «kein Urteil», nie «ruhig»."""
    out = {}
    for z in sorted((z for z in zeilen if z["datum"] < str(datum)), key=lambda z: z["datum"], reverse=True)[:BOT_VORLAUF_STAENDE]:
        try:
            st = lade_tag(z)
        except (Unklar, OSError, ValueError):
            continue
        g = st.get("ga4") if isinstance(st.get("ga4"), dict) else {}
        for r in ([] if "fehlt" in g else (g.get("tage") or [])):
            if (isinstance(r, list) and len(r) == 5 and r[4] is False and isinstance(r[1], int) and not isinstance(r[1], bool) and r[1] > 0
                    and isinstance(r[2], (int, float)) and r[2] / r[1] >= BOT_SEKUNDEN):
                out.setdefault(r[0], r[1])
    return out


def ga4_tage(tage, summe, datum, vorlauf=None):
    """→ (kennzahlen, tage mit Urteil, fenster, bot, sitzungs_abweichung). sitzungs_abweichung ≠ None: nur GA4 wird «unklar» (Befund 3)."""
    if not isinstance(tage, list) or not tage:
        raise Fehler("ga4.tage: Liste [datum, sitzungen, sekunden, warenkoerbe] erwartet")
    if not isinstance(summe, list) or len(summe) != 3:
        raise Fehler("ga4.tage_summe: [sitzungen, sekunden, warenkoerbe] aus «totals» der Antwort erwartet")
    zeilen, gesehen = [], set()
    for nr, z in enumerate(tage, 1):
        if not isinstance(z, list) or len(z) != 4:
            raise Fehler(f"ga4.tage Zeile {nr}: [datum, sitzungen, sekunden, warenkoerbe] erwartet")
        d = _tag(z[0], f"ga4.tage Zeile {nr}").isoformat()
        if d in gesehen:
            raise Fehler(f"ga4.tage: {d} doppelt")
        gesehen.add(d)
        zeilen.append([d, _ganz(z[1], f"Zeile {nr} sitzungen"), _zahl(z[2], f"Zeile {nr} sekunden"), _ganz(z[3], f"Zeile {nr} warenkoerbe")])
    zeilen.sort()
    soll = [_ganz(summe[0], "tage_summe sitzungen"), _zahl(summe[1], "tage_summe sekunden"), _ganz(summe[2], "tage_summe warenkoerbe")]
    ist = [sum(z[1] for z in zeilen), sum(z[2] for z in zeilen), sum(z[3] for z in zeilen)]
    # Sekunden und Warenkörbe sind exakt: eine Abweichung ist ein Abschreibfehler → der ganze Stand wird abgelehnt (Exit 2).
    if abs(ist[1] - soll[1]) > 0.5 or ist[2] != soll[2]:
        raise Fehler(f"ga4.tage: Quersumme Sekunden/Warenkörbe {ist[1:]} ≠ totals {soll[1:]} — abgeschrieben?")
    # Sitzungen: GA4 SCHÄTZT die Summe (HyperLogLog) — gemessen 21.12.: 0,31 % / 0,61 % / 0,75 %. Über 2 % wird NUR GA4 «unklar» (Befund 3).
    abweichung = None
    if abs(ist[0] - soll[0]) > max(2, 0.02 * soll[0]):
        abweichung = (f"Sitzungssumme der Tageszeilen {ist[0]} weicht {100.0 * abs(ist[0] - soll[0]) / max(soll[0], 1):.1f} % von totals {soll[0]} ab "
                      "(GA4 schätzt höchstens ~1 %) — Tageszeilen neu abschreiben")
    gestern = datum - dt.timedelta(days=1)
    sieben = [(gestern - dt.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    if zeilen[-1][0] > gestern.isoformat():
        raise Fehler(f"ga4.tage: {zeilen[-1][0]} liegt nach gestern ({gestern}) — endDate yesterday")
    fehlen = [d for d in sieben if d not in gesehen]
    if fehlen:
        raise Fehler(f"ga4.tage: es fehlen {', '.join(fehlen)} (dateRanges 14daysAgo…yesterday, keepEmptyRows true)")
    vor = [s for d, s in sorted((vorlauf or {}).items()) if d < zeilen[0][0]]
    urteil = bot_tage(zeilen, vor)
    letzte = [z for z in zeilen if z[0] in sieben]
    ruhig = [z for z in letzte if urteil[z[0]] is False]
    sitz = sum(z[1] for z in ruhig)
    kz = {"warenkoerbe_7t": sum(z[3] for z in letzte), "bot_tage_7t": sum(1 for z in letzte if urteil[z[0]]),
          "sekunden_je_sitzung_7t": round(sum(z[2] for z in ruhig) / sitz, 1) if sitz else None}
    bot = {"ohne_urteil_7t": sum(1 for z in letzte if urteil[z[0]] is None), "referenz_vorlauf": len(vor[-BOT_REFERENZ_TAGE:])}
    return kz, [[z[0], z[1], z[2], z[3], urteil[z[0]]] for z in zeilen], [zeilen[0][0], zeilen[-1][0]], bot, abweichung


def ga4_kaeufe(kaeufe, summe):
    if not isinstance(kaeufe, list):
        raise Fehler("ga4.kaeufe: Liste [transactionId, datum, anzahl, betrag] erwartet (leer = [])")
    if not isinstance(summe, list) or len(summe) != 2:
        raise Fehler("ga4.kaeufe_summe: [anzahl, betrag] aus «totals» erwartet (ohne Zeilen: [0, 0])")
    out = []
    for nr, z in enumerate(kaeufe, 1):
        if not isinstance(z, list) or len(z) != 4 or not isinstance(z[0], str) or not z[0].strip():
            raise Fehler(f"ga4.kaeufe Zeile {nr}: [transactionId, datum, anzahl, betrag] erwartet")
        out.append([z[0].strip(), _tag(z[1], f"ga4.kaeufe Zeile {nr}").isoformat(), _ganz(z[2], f"Zeile {nr} anzahl"), _zahl(z[3], f"Zeile {nr} betrag")])
    n, betrag = _ganz(summe[0], "kaeufe_summe anzahl"), _zahl(summe[1], "kaeufe_summe betrag")
    if sum(z[2] for z in out) != n or abs(sum(z[3] for z in out) - betrag) > 0.05:
        raise Fehler(f"ga4.kaeufe: Quersumme {sum(z[2] for z in out)} / {sum(z[3] for z in out):.2f} ≠ totals {n} / {betrag:.2f} — abgeschrieben?")
    return out


def ist_messbar(b):
    """GA4 kann den Kauf sehen: Kasse auf luxestyle.ch (Onlineshop oder per Rechnungslink bezahlter Entwurf mit Sitzung auf luxestyle.ch).
    Nie messbar: Shop-App, Kasse auf shop.app, Entwurf ohne Sitzung."""
    return b["quelle"] in ("web", "shopify_draft_order") and (b["landeseite_host"] or "").endswith("luxestyle.ch")


def kaufabgleich(bestellungen, kaeufe, gelesen):
    von, reif = gelesen - dt.timedelta(days=KAUF_FENSTER_TAGE), gelesen - dt.timedelta(hours=KAUF_REIF_STUNDEN)
    nach = {}
    for b in bestellungen:
        nach[b["id"]] = b
        nach[b["name"].lstrip("#")] = b
    treffer, betrag, fremd = collections.Counter(), collections.defaultdict(float), []
    for t, tag, n, wert in kaeufe:
        b = nach.get(t) or nach.get(t.lstrip("#"))
        if b:
            treffer[b["id"]] += n
            betrag[b["id"]] += wert
        elif von.date().isoformat() <= tag:
            fremd.append(t)
    kz = {"bestellungen_erwartet": 0, "kaeufe_gefunden": 0, "kaeufe_doppelt": 0, "kaeufe_fremd": len(fremd), "nicht_messbar": 0}
    liste = []
    for b in sorted(bestellungen, key=lambda b: b["erstellt"]):
        e = _zeit(b["erstellt"], "bestellung.erstellt")
        if e < von or e > gelesen:
            continue
        n = treffer[b["id"]]
        if not ist_messbar(b):
            kz["nicht_messbar"] += 1
            status = "nicht messbar" + (" (trotzdem in GA4)" if n else "")
        elif e > reif:
            status = "offen (< 48 h)"
        else:
            kz["bestellungen_erwartet"] += 1
            kz["kaeufe_gefunden"] += 1 if n >= 1 else 0
            kz["kaeufe_doppelt"] += 1 if n > 1 else 0
            status = "fehlt" if n == 0 else ("doppelt" if n > 1 else "gefunden")
        liste.append([b["name"], b["id"], e.date().isoformat(), status, b["zwischensumme"], round(betrag[b["id"]], 2) if n else None])
    return kz, liste, fremd


def shopify_block(b, datum):
    if b is None:
        return {"fehlt": "nicht geliefert"}
    if "fehlt" in b:
        _nur(b, ("fehlt",), "shopify")
        return {"fehlt": str(b["fehlt"])[:200]}
    _nur(b, ("datei",), "shopify")
    d = roh_lesen(b["datei"])
    if not isinstance(d, dict) or any(f not in d for f in ("abruf_utc", "ab", "bestellungen", "landeseiten")):
        raise Fehler("shopify: Datei stammt nicht von --shopify")
    if _zeit(d["abruf_utc"], "shopify.abruf_utc").date() != datum:
        raise Fehler(f"shopify: Abruf vom {d['abruf_utc'][:10]}, Stand ist {datum} — heute neu lesen")
    if _tag(d["ab"], "shopify.ab") > datum - dt.timedelta(days=KAUF_FENSTER_TAGE + 2):
        raise Fehler(f"shopify: Bestellungen erst ab {d['ab']} — zu kurz für den Kaufabgleich")
    best = []
    for nr, x in enumerate(d["bestellungen"], 1):
        if not isinstance(x, dict) or not re.match(r"^#?\d+$", str(x.get("name"))) or not re.match(r"^\d+$", str(x.get("id"))):
            raise Fehler(f"shopify.bestellungen {nr}: name/id fehlen")
        best.append({"name": str(x["name"]), "id": str(x["id"]), "erstellt": _iso(_zeit(x.get("erstellt"), "bestellung.erstellt")),
                     "quelle": str(x.get("quelle") or ""), "landeseite_host": str(x.get("landeseite_host") or ""),
                     "storniert": bool(x.get("storniert")), "zwischensumme": _zahl(x.get("zwischensumme"), "zwischensumme")})
    seiten = []
    for nr, x in enumerate(d["landeseiten"], 1):
        if not isinstance(x, dict) or not isinstance(x.get("seite"), str):
            raise Fehler(f"shopify.landeseiten {nr}: seite fehlt")
        seiten.append([x["seite"], _ganz(x.get("sitzungen"), "sitzungen"), _ganz(x.get("warenkoerbe"), "warenkoerbe"), _ganz(x.get("kaeufe"), "kaeufe"),
                       round(_zahl(x.get("absprung"), "absprung", hoechstens=1), 3), round(_zahl(x.get("sekunden"), "sekunden"), 1)])
    return {"abruf_utc": d["abruf_utc"], "ab": d["ab"], "bestellungen": best, "landeseiten": seiten}


def ga4_block(b, datum, gelesen, shop, vorlauf=None):
    if b is None:
        return {"fehlt": "nicht geliefert"}
    if "fehlt" in b:
        _nur(b, ("fehlt",), "ga4")
        return {"fehlt": str(b["fehlt"])[:200]}
    _nur(b, ("tage", "tage_summe", "kaeufe", "kaeufe_summe"), "ga4")
    for pflicht in ("tage", "tage_summe", "kaeufe", "kaeufe_summe"):
        if pflicht not in b:
            raise Fehler(f"ga4.{pflicht} fehlt")
    kz_tage, tage, fenster, bot, abweichung = ga4_tage(b["tage"], b["tage_summe"], datum, vorlauf)
    kaeufe = ga4_kaeufe(b["kaeufe"], b["kaeufe_summe"])
    if abweichung:
        raise QuelleAbgelehnt(abweichung)
    if "fehlt" in shop:
        kz = dict.fromkeys(("bestellungen_erwartet", "kaeufe_gefunden", "kaeufe_doppelt", "kaeufe_fremd", "nicht_messbar"))
        abgleich, fremd = None, None
    else:
        kz, abgleich, fremd = kaufabgleich(shop["bestellungen"], kaeufe, gelesen)
    kz.update(kz_tage)
    return {"fenster": fenster, "kennzahlen": {k: kz[k] for k in KENNZAHLEN["ga4"]}, "tage": tage, "kaeufe": kaeufe,
            "kaufabgleich": abgleich, "fremd": fremd, "bot": bot}


def shopify_abruf(aus, datum=None, jetzt=None):
    """Nur lesen (Admin-API): Bestellungen ab Tag − 12 und Landeseiten 28 T. Unsinn-Gegenproben müssen 0 liefern."""
    jetzt = jetzt or jetzt_utc()
    datum = datum or jetzt.date()
    sys.path.insert(0, os.path.join(BAUM, "automation"))
    from kaufwille_zeile import gql
    ab = datum - dt.timedelta(days=SHOPIFY_TAGE)
    q = ("query($q:String!,$n:String){orders(first:100,after:$n,query:$q,sortKey:CREATED_AT){pageInfo{hasNextPage endCursor} nodes{name legacyResourceId "
         "createdAt sourceName cancelledAt subtotalPriceSet{shopMoney{amount}} customerJourneySummary{lastVisit{landingPage}}}}}")
    if gql(q, {"q": "created_at:>=2031-01-01", "n": None})["orders"]["nodes"]:
        raise Fehler("Bestell-Filter wirkt nicht (Datum 2031 lieferte Zeilen)")
    best, n = [], None
    while True:
        r = gql(q, {"q": f"created_at:>={ab.isoformat()}", "n": n})["orders"]
        for o in r["nodes"]:
            lp = ((o.get("customerJourneySummary") or {}).get("lastVisit") or {}).get("landingPage") or ""
            host = re.sub(r"^https?://([^/]+).*$", r"\1", lp) if lp.startswith("http") else ""
            best.append({"name": o["name"], "id": str(o["legacyResourceId"]), "erstellt": o["createdAt"], "quelle": o.get("sourceName") or "",
                         "landeseite_host": host.lower(), "storniert": bool(o.get("cancelledAt")),
                         "zwischensumme": float(o["subtotalPriceSet"]["shopMoney"]["amount"])})
        if not r["pageInfo"]["hasNextPage"]:
            break
        n = r["pageInfo"]["endCursor"]

    def ql(text):
        t = gql("query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}", {"q": text})["shopifyqlQuery"]
        if t.get("parseErrors"):
            raise Fehler(f"ShopifyQL: {str(t['parseErrors'])[:160]}")
        return (t.get("tableData") or {}).get("rows") or []

    basis = ("FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout, bounce_rate, average_session_duration "
             "GROUP BY landing_page_path WHERE human_or_bot_session = 'human' AND session_country IN ({}) SINCE -28d UNTIL yesterday "
             "ORDER BY sessions DESC LIMIT 50")
    if ql(basis.format("'Atlantis'")):
        raise Fehler("ShopifyQL-Länderfilter wirkt nicht (Atlantis lieferte Zeilen)")
    seiten = [{"seite": r["landing_page_path"], "sitzungen": int(float(r["sessions"])), "warenkoerbe": int(float(r["sessions_with_cart_additions"])),
               "kaeufe": int(float(r["sessions_that_completed_checkout"])), "absprung": float(r["bounce_rate"] or 0),
               "sekunden": float(r["average_session_duration"] or 0)} for r in ql(basis.format("'Switzerland','Liechtenstein'"))]
    schreibe(aus, kanonisch({"abruf_utc": _iso(jetzt), "ab": ab.isoformat(), "bestellungen": best, "landeseiten": seiten}))
    print(f"SHOPIFY: {len(best)} Bestellungen ab {ab}, {len(seiten)} Landeseiten (28 T, Menschen, CH/LI) → {aus}")
    return 0


# ---------- Stand bauen und ablegen ----------
def stand_laden(datei):
    try:
        text = open(datei, encoding="utf-8").read()
    except OSError as e:
        raise Fehler(f"{datei}: nicht lesbar ({e.strerror})")
    try:
        return json.loads(text, object_pairs_hook=_ohne_doppelte)
    except ValueError as e:
        raise Fehler(f"{datei}: kein JSON ({str(e)[:80]})")


def stand_bauen(roh, jetzt, vorlauf=None):
    """vorlauf = ruhige GA4-Referenztage aus früheren Tagesständen (bot_vorlauf). Eine QuelleAbgelehnt trifft nur ihre Quelle (Befunde 3, 9)."""
    _nur(roh, ("datum", "gelesen_utc", "quelle", "merchant", "gsc", "ga4", "shopify"), "Stand")
    datum = _tag(roh.get("datum"))
    gelesen = _zeit(roh.get("gelesen_utc"))
    if gelesen.date() != datum:
        raise Fehler(f"datum {datum} ist nicht der UTC-Tag von gelesen_utc ({gelesen.date()})")
    if gelesen > jetzt + dt.timedelta(minutes=ZUKUNFT_MIN):
        raise Fehler(f"gelesen_utc {_iso(gelesen)} liegt in der Zukunft")
    quelle = roh.get("quelle")
    _nur(quelle, QUELLEN, "quelle")
    st = {"version": VERSION, "datum": datum.isoformat(), "gelesen_utc": _iso(gelesen)}
    st["shopify"] = shopify_block(roh.get("shopify"), datum)
    try:
        st["merchant"] = merchant_block(roh.get("merchant"), datum)
    except QuelleAbgelehnt as e:
        st["merchant"] = {"fehlt": str(e)[:300], "zustand": "abgelehnt"}
    st["gsc"] = gsc_block(roh.get("gsc"), datum)
    try:
        st["ga4"] = ga4_block(roh.get("ga4"), datum, gelesen, st["shopify"], vorlauf)
    except QuelleAbgelehnt as e:
        st["ga4"] = {"fehlt": str(e)[:300], "zustand": "unklar"}
    for q in QUELLEN:
        if "fehlt" not in st[q] and not (isinstance(quelle.get(q), str) and quelle[q].strip()):
            raise Fehler(f"quelle.{q} fehlt (welcher Konnektor/Aufruf hat die Zahlen geliefert?)")
    st["quelle"] = {q: str(quelle[q]).strip()[:300] for q in QUELLEN if q in quelle and "fehlt" not in st[q]}
    return st


def _fmt(x):
    if x is None:
        return ""
    if isinstance(x, float) and x == int(x):
        return str(int(x))
    return str(x)


def ledger_zeile(st, sha):
    z = {"datum": st["datum"], "gelesen_utc": st["gelesen_utc"], "fehlt": ",".join(q for q in QUELLEN if "fehlt" in st[q]) or "-"}
    for q in ("merchant", "gsc", "ga4"):
        kz = st[q].get("kennzahlen") or {}
        for k in KENNZAHLEN[q]:
            w = kz.get(k)
            if k in PAARE:
                z[f"{q}.{k}"], z[f"{q}.{k}_vor"] = _fmt(w[0] if w else None), _fmt(w[1] if w else None)
            else:
                z[f"{q}.{k}"] = _fmt(w)
    z["tagesdatei_sha"] = sha
    return z


def ledger_text(zeilen):
    return "\n".join(["\t".join(SPALTEN)] + ["\t".join(z[s] for s in SPALTEN) for z in sorted(zeilen, key=lambda z: z["datum"])]) + "\n"


def lese_ledger(pfad):
    if not os.path.exists(pfad):
        raise Unklar(f"kein Ledger {os.path.basename(pfad)}")
    try:
        inhalt = open(pfad, encoding="utf-8").read().split("\n")
    except OSError as e:
        raise Unklar(f"Ledger nicht lesbar ({e.strerror})")
    inhalt = [z for z in inhalt if z]
    if not inhalt or inhalt[0].split("\t") != list(SPALTEN):
        raise Unklar("Ledger mit fremder oder fehlender Kopfzeile")
    out, gesehen = [], set()
    for nr, z in enumerate(inhalt[1:], 2):
        teile = z.split("\t")
        if len(teile) != len(SPALTEN):
            raise Unklar(f"Ledger Zeile {nr}: {len(teile)} statt {len(SPALTEN)} Spalten")
        d = dict(zip(SPALTEN, teile))
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", d["datum"]) or not re.match(r"^[0-9a-f]{16}$", d["tagesdatei_sha"]):
            raise Unklar(f"Ledger Zeile {nr}: Datum oder Prüfsumme kaputt")
        if d["datum"] in gesehen:
            raise Unklar(f"Ledger: {d['datum']} doppelt")
        gesehen.add(d["datum"])
        out.append(d)
    return sorted(out, key=lambda d: d["datum"])


def lade_tag(zeile):
    p = tag_pfad(zeile["datum"])
    if not os.path.exists(p):
        raise Unklar(f"Tagesdatei {zeile['datum']}.json fehlt")
    text = open(p, encoding="utf-8").read()
    if sha16(text) != zeile["tagesdatei_sha"]:
        raise Unklar(f"Tagesdatei {zeile['datum']}.json passt nicht zur Prüfsumme im Ledger (von Hand geändert oder halb geschrieben)")
    st = json.loads(text)
    if st.get("version") != VERSION or st.get("datum") != zeile["datum"] or any(q not in st for q in QUELLEN):
        raise Unklar(f"Tagesdatei {zeile['datum']}.json hat ein fremdes Format")
    return st


def eintragen(datei, trocken=False, jetzt=None):
    jetzt = jetzt or jetzt_utc()
    pfad = ledger_pfad()
    try:
        alt = lese_ledger(pfad) if os.path.exists(pfad) else []
    except Unklar as e:
        print(f"ABGELEHNT: das bestehende Ledger ist nicht lesbar ({e}) — erst von Hand klären, nichts wird überschrieben")
        return 2
    try:
        roh = stand_laden(datei)
        st = stand_bauen(roh, jetzt, bot_vorlauf(alt, roh.get("datum")) if isinstance(roh, dict) else None)
    except Fehler as e:
        print(f"ABGELEHNT — nichts geschrieben:\n  {e}")
        return 2
    text = kanonisch(st)
    neu = ledger_zeile(st, sha16(text))
    vorher = next((z for z in alt if z["datum"] == st["datum"]), None)
    datei_gleich = os.path.exists(tag_pfad(st["datum"])) and open(tag_pfad(st["datum"]), encoding="utf-8").read() == text
    status = "unverändert" if vorher == neu and datei_gleich else ("ersetzt" if vorher else "neu")
    if not trocken and status != "unverändert":
        schreibe(tag_pfad(st["datum"]), text)
        schreibe(pfad, ledger_text([z for z in alt if z["datum"] != st["datum"]] + [neu]))
    m, g, a = st["merchant"].get("kennzahlen"), st["gsc"].get("kennzahlen"), st["ga4"].get("kennzahlen")
    print(f"EINGETRAGEN{' (trocken, nichts geschrieben)' if trocken else ''}: {st['datum']} {status} · "
          f"Merchant {('lebend ' + _fmt(m['abgelehnt_lebend']) + ', Gratis-Klicks ' + str(m['gratis_klicks_7t'])) if m else 'fehlt'} · "
          f"Suche {('Klicks ' + str(g['klicks_7t'])) if g else 'fehlt'} · "
          f"GA4 {(_fmt(a['kaeufe_gefunden']) + '/' + _fmt(a['bestellungen_erwartet'])) if a else 'fehlt'} · Ledger {len(alt) + (0 if vorher else 1)} Tage")
    teil = [f"{LABEL[q]} {st[q]['zustand']}: {st[q]['fehlt']}" for q in QUELLEN if st[q].get("zustand")]
    if teil:
        print("TEILWEISE — nur diese Quelle ist ausgefallen, der Rest steht im Stand:\n  " + "\n  ".join(teil) +
              "\n  → die Zeilen neu abschreiben und erneut eintragen (ersetzt den Tag)")
        return 1
    return 0


# ---------- Regeln und Ampel ----------
def _prozent(paar):
    j, v = paar
    if v == 0:
        return "±0 %" if j == 0 else "Vorwoche 0"
    p = round(100.0 * (j - v) / v)
    return f"{'+' if p > 0 else (MINUS if p < 0 else '±')}{abs(p)} %"


def _diff(n, n0):
    d = n - n0
    return f"{'+' if d > 0 else (MINUS if d < 0 else '±')}{abs(d)}"


def importer_ursache(w):
    """Späher-Regel als Code: sind ≥ 80 % der Produkte einer (echten) Ablehnungsklasse jünger als 48 h, liegt die Ursache im Importer."""
    p = w.get("produkte") or 0
    return bool(p) and w.get("jung48", 0) >= IMPORTER_ANTEIL * p


def _importer_text(w):
    return f" → Importer prüfen: {w.get('jung48', 0)} von {w.get('produkte')} Produkten < {IMPORTER_STUNDEN} h" if importer_ursache(w) else ""


def regeln(st, vor, jetzt):
    """→ (warnungen, hinweise). vor = der letzte frühere Stand oder None."""
    warn, hinw = [], []
    alter = (jetzt - _zeit(st["gelesen_utc"])).total_seconds() / 3600
    if alter > ALT_STUNDEN:
        warn.append(f"Stand {alter:.0f} h alt")
    for q in QUELLEN:
        if "fehlt" in st[q]:
            warn.append(f"{LABEL[q]} {st[q].get('zustand') or 'fehlt'} ({st[q]['fehlt']})")
    m = st["merchant"]
    if "fehlt" not in m:
        k = m["kennzahlen"]
        if k["konto_probleme"]:
            warn.append(f"Merchant-Konto {k['konto_probleme']} Problem(e)")
        if k["abgelehnt_lebend"] is None:
            warn.append("Merchant-Sperren ohne Shop-Abgleich")
        gk = k["gratis_klicks_7t"]
        if gk[1] >= GRATIS_MIN_VOR and gk[0] < GRATIS_FAKTOR * gk[1]:
            warn.append(f"Gratis-Klick-Einbruch {gk[0]} statt {gk[1]}")
        vm = vor["merchant"] if vor and "fehlt" not in vor["merchant"] else None
        if vm and m["klassen"] is not None and vm["klassen"] is not None:
            for code, w in sorted(m["klassen"].items()):
                n = w["de"] + w["fr"]
                alt = vm["klassen"].get(code)
                n0 = alt["de"] + alt["fr"] if alt else 0
                if alt is None and n >= KLASSE_NEU_MIN:
                    warn.append(f"neuer Ablehnungsgrund {code} ({n} de/fr){_importer_text(w)}")
                elif alt is not None and n - n0 >= KLASSE_ZUWACHS_MIN:
                    warn.append(f"Ablehnungen {code} +{n - n0}{_importer_text(w)}")
        if vm and m["sprachen"] is not None and vm.get("sprachen") is not None and m["sprachen"] != vm["sprachen"]:
            warn.append(f"Feed-Sprachen {','.join(vm['sprachen'])} → {','.join(m['sprachen'])}")
        if vm and m.get("feed_labels") is not None and vm.get("feed_labels") is not None:
            for label in sorted(set(m["feed_labels"]) - set(vm["feed_labels"])):
                hinw.append(f"neues Feed-Label {label}")
    g = st["gsc"]
    if "fehlt" not in g:
        kl = g["kennzahlen"]["klicks_7t"]
        if kl[0] < SUCHE_FAKTOR * kl[1] and kl[1] - kl[0] >= SUCHE_MIN_DIFF:
            warn.append(f"Such-Klick-Einbruch {kl[0]} statt {kl[1]}")
        if _tag(g["fenster_28t"][1]) < _tag(st["datum"]) - dt.timedelta(days=GSC_LAG_TAGE):
            warn.append(f"Suche-Daten nur bis {g['fenster_28t'][1]}")
    a = st["ga4"]
    if "fehlt" not in a:
        k = a["kennzahlen"]
        if k["bestellungen_erwartet"] is None:
            warn.append("Kaufabgleich ohne Shopify")
        else:
            fehlt = [z[0] for z in a["kaufabgleich"] if z[3] == "fehlt"]
            doppelt = [z[0] for z in a["kaufabgleich"] if z[3] == "doppelt"]
            if k["kaeufe_gefunden"] < k["bestellungen_erwartet"]:
                warn.append(f"GA4 ohne Kauf {', '.join(fehlt)}")
            if k["kaeufe_doppelt"]:
                warn.append(f"GA4 doppelt {', '.join(doppelt)}")
            if k["kaeufe_fremd"]:
                warn.append(f"GA4-Kauf ohne Bestellung ({k['kaeufe_fremd']})")
        ohne = (a.get("bot") or {}).get("ohne_urteil_7t")
        if ohne:
            warn.append(f"Bot-Welle anhaltend: {ohne} T mit Abgraser-Aufmerksamkeit ohne ruhige Referenz (Referenz verseucht)")
        if k["bot_tage_7t"]:
            hinw.append(f"Bot-Welle {k['bot_tage_7t']} T")
    return warn, hinw


def zeile_bauen(st, vor, warn, hinw):
    teile = []
    m = st["merchant"]
    if "fehlt" in m:
        teile.append("Merchant ?")
    else:
        k = m["kennzahlen"]
        if k["abgelehnt_lebend"] is None:
            teile.append("Merchant ? abgelehnt")
        else:
            vk = vor["merchant"]["kennzahlen"] if vor and "fehlt" not in vor["merchant"] else None
            if not vk or vk["abgelehnt_lebend"] is None:
                vergleich = "Vortag fehlt"
            else:
                vergleich = _diff(k["abgelehnt_lebend"], vk["abgelehnt_lebend"])
                if _tag(vor["datum"]) != _tag(st["datum"]) - dt.timedelta(days=1):
                    vergleich += f" seit {vor['datum'][8:10]}.{vor['datum'][5:7]}."
            teile.append(f"Merchant {k['abgelehnt_lebend']} abgelehnt (de {k['abgelehnt_lebend_de']}, {vergleich})")
            if m.get("import_warten"):
                teile.append(f"Import-Wartezustand {m['import_warten']}")
        teile.append(f"Gratis-Klicks 7 T {k['gratis_klicks_7t'][0]} ({_prozent(k['gratis_klicks_7t'])})")
    g = st["gsc"]
    if "fehlt" in g:
        teile.append("Suche ?")
    else:
        kl = g["kennzahlen"]["klicks_7t"]
        teile.append(f"Suche {kl[0]} Klicks/7 T ({_prozent(kl)})")
    a = st["ga4"]
    if "fehlt" in a:
        teile.append("GA4 ?")
    else:
        k = a["kennzahlen"]
        teil = f"GA4 {_fmt(k['kaeufe_gefunden']) or '?'} Käufe gegen {_fmt(k['bestellungen_erwartet']) or '?'} Bestellungen"
        teile.append(teil + (f" ({', '.join(hinw)})" if hinw else ""))
    teile.append(f"Stand {st['datum']}")
    kopf = f"{WARN} {NAME}: " + " · ".join(warn) + " · " if warn else f"{NAME}: "
    return kopf + " · ".join(teile)


def urteil(jetzt=None):
    jetzt = jetzt or jetzt_utc()

    def unklar(grund):
        return {"art": "unklar", "zeile": f"{WARN} {NAME}: unklar ({grund})", "warn": [], "hinw": [], "st": None, "vor": None}

    try:
        zeilen = lese_ledger(ledger_pfad())
        if not zeilen:
            return unklar("Ledger leer — Routine «Google-Daten täglich» lief noch nie")
        st = lade_tag(zeilen[-1])
    except Unklar as e:
        return unklar(str(e))
    except (OSError, ValueError) as e:
        return unklar(f"Tagesdatei nicht lesbar ({type(e).__name__})")
    if _zeit(st["gelesen_utc"]) > jetzt + dt.timedelta(minutes=ZUKUNFT_MIN):
        return unklar(f"Stand {st['gelesen_utc']} liegt in der Zukunft")
    vor = None
    if len(zeilen) > 1:
        try:
            vor = lade_tag(zeilen[-2])
        except (Unklar, OSError, ValueError):
            vor = None
    warn, hinw = regeln(st, vor, jetzt)
    if len(zeilen) > 1 and vor is None:
        warn.append(f"Vortag {zeilen[-2]['datum']} unlesbar")
    return {"art": "warn" if warn else "ok", "zeile": zeile_bauen(st, vor, warn, hinw), "warn": warn, "hinw": hinw, "st": st, "vor": vor}


def zeile(jetzt=None):
    try:
        print(urteil(jetzt)["zeile"])
    except Exception as e:  # noqa: BLE001 — die Ampel druckt immer genau eine Zeile
        print(f"{WARN} {NAME}: unklar (Werkzeug-Fehler {type(e).__name__}: {str(e)[:120]})")
    return 0


def bericht(jetzt=None):
    u = urteil(jetzt)
    print(u["zeile"])
    if u["art"] == "unklar":
        return 2
    st = u["st"]
    print(f"\nStand {st['datum']} (gelesen {st['gelesen_utc']}); Vergleich: {u['vor']['datum'] if u['vor'] else 'kein früherer Stand'}")
    for q in ("merchant", "gsc", "ga4"):
        b = st[q]
        if "fehlt" in b:
            print(f"  {LABEL[q]}: {b.get('zustand') or 'fehlt'} ({b['fehlt']})")
            continue
        fenster = b.get("fenster_7t") or b.get("fenster")
        print(f"  {LABEL[q]} (Fenster {fenster[0]}…{fenster[1]}; Quelle {st['quelle'].get(q, '?')}):")
        for k in KENNZAHLEN[q]:
            print(f"    {k:28} {b['kennzahlen'][k]}")
        if q == "merchant" and b.get("import_warten") is not None:
            print(f"    {'import_warten (de)':28} {b['import_warten']} ({b['import_warten_de']}) — vorläufige Crawl-Codes an Produkten < {WARTE_STUNDEN} h: "
                  + (", ".join(f"{c} {w['de']}/{w['fr']}/{w['it']}" for c, w in sorted((b.get("wartezustand") or {}).items())) or "keine"))
            print(f"    {'feed_labels':28} {b.get('feed_labels')}")
        if q == "ga4" and b.get("bot"):
            print(f"    {'bot (ohne Urteil 7 T, Vorlauf)':28} {b['bot']['ohne_urteil_7t']}, {b['bot']['referenz_vorlauf']} ruhige Referenztage aus früheren Ständen")
    if "fehlt" not in st["ga4"] and st["ga4"]["kaufabgleich"]:
        print("  Kaufabgleich: " + " · ".join(f"{z[0]} {z[3]}" for z in st["ga4"]["kaufabgleich"]))
    for w in u["warn"]:
        print(f"  {WARN} {w}")
    for h in u["hinw"]:
        print(f"  Hinweis: {h}")
    return 1 if u["art"] == "warn" else 0


# ---------- Arbeitslisten ----------
def sperrlisten():
    """Laufende Messungen/Schonfristen, die eine Arbeitsliste respektieren muss (fail-closed: fehlende oder leere Quelle wird genannt)."""
    d, s = dropship(), {"eingefroren": {}, "impr90": set(), "koll_versuch": set(), "koll_seo": set(), "koll_batch10": set(), "fehlt": []}
    p = os.path.join(d, "_seo_titel_einfrieren.tsv")
    if os.path.exists(p):
        for z in open(p, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if t and t[0].isdigit() and len(t) >= 2:
                s["eingefroren"][t[0]] = (t[1], t[2] if len(t) > 2 else "")
    else:
        s["fehlt"].append("_seo_titel_einfrieren.tsv")
    p = os.path.join(d, "_google_impr_90t_2112.txt")
    if os.path.exists(p):
        s["impr90"] = {z.split("\t")[0].strip() for z in open(p, encoding="utf-8") if z.split("\t")[0].strip().isdigit()}
    else:
        s["fehlt"].append("_google_impr_90t_2112.txt")
    p = os.path.join(d, "kollektionstexte-1207", "zuteilung.json")
    try:
        z = json.load(open(p, encoding="utf-8"))
        s["koll_versuch"] = set(z.get("behandelt") or []) | set(z.get("kontrolle") or [])
        if not s["koll_versuch"]:
            raise ValueError("leer")
    except (OSError, ValueError, AttributeError, TypeError):
        s["fehlt"].append("kollektionstexte-1207/zuteilung.json")
    p = os.path.join(BAUM, "automation", "koll_seo_1712.py")
    try:
        text = open(p, encoding="utf-8").read()
        block = text.split("\nPLAN = {", 1)[1].split("\n}\n", 1)[0]
        s["koll_seo"] = set(re.findall(r'^    "([a-z0-9-]+)": \{', block, re.M))
    except (OSError, IndexError):
        s["fehlt"].append("automation/koll_seo_1712.py")
    p = os.path.join(d, "kollektionstexte-batch10-0812", "AUFTRAG.json")
    try:
        hs = json.load(open(p, encoding="utf-8"))["handles"]
        if not isinstance(hs, list) or not hs:
            raise ValueError("leer")
        s["koll_batch10"] = {str(h) for h in hs}
    except (OSError, ValueError, KeyError, TypeError):
        s["fehlt"].append("kollektionstexte-batch10-0812/AUFTRAG.json")
    return s


# Versuche, die eine Titel-/Meta-Änderung verfälschen kann — Datei im Ordner dropship/ (bzw. automation/) und letzter Tag der Messung
VERSUCH_DATEIEN = {"kollektionstexte-1207/zuteilung.json": KOLL_VERSUCH_BIS, "automation/koll_seo_1712.py": KOLL_SEO_BIS,
                   "kollektionstexte-batch10-0812/AUFTRAG.json": KOLL_BATCH10_BIS}


def versuche(sp):
    return (("Zufallsversuch Kollektionstexte", sp["koll_versuch"], KOLL_VERSUCH_BIS),
            ("automation/koll_seo_1712.py", sp["koll_seo"], KOLL_SEO_BIS),
            ("Kollektionstexte Batch 10", sp["koll_batch10"], KOLL_BATCH10_BIS))


def _produktlisten_fehlen(sp):
    return "_seo_titel_einfrieren.tsv" in sp["fehlt"] or "_google_impr_90t_2112.txt" in sp["fehlt"]


def status_seite(url, datum, sp, pid=None):
    pfad = _zwilling(url)
    if pfad.startswith("/products/"):
        if datum <= TITEL_AUFTRAG_BIS:
            return "nur Liste", f"Produkt-SEO-Titel gehört bis {TITEL_AUFTRAG_BIS} dem Google-Titel-Auftrag (automation/google_titel_2112.py)"
        if pid:
            return status_produkt(pid, datum, sp)
        # Seite aus der Suche: nur das Handle ist bekannt. Frei erst, wenn die Listen vollständig sind und KEIN Eintrag mehr gilt (Befund 6).
        if _produktlisten_fehlen(sp):
            return "nur Liste", "Sperrliste unvollständig (_seo_titel_einfrieren.tsv / _google_impr_90t_2112.txt)"
        aktiv = [p for p, (bis, _) in sp["eingefroren"].items() if datum <= bis] + (list(sp["impr90"]) if datum < IMPR90_BIS else [])
        if aktiv:
            return "nur Liste", f"Produkt-ID unbekannt, {len(aktiv)} Produkt(e) in _seo_titel_einfrieren.tsv/_google_impr_90t_2112.txt aktiv — erst die ID prüfen"
        return "frei", "automation/seo_suchbegriff_titel.py (vorher Endung-Regel an google_titel_2112 anpassen)"
    if pfad.startswith(("/collections/", "/pages/", "/blogs/")):
        if pfad.startswith("/collections/"):
            h = pfad.split("/")[2] if len(pfad.split("/")) > 2 else ""
            if h in sp["koll_versuch"] and datum <= KOLL_VERSUCH_BIS:
                return "gesperrt", f"Zufallsversuch Kollektionstexte bis {KOLL_VERSUCH_BIS}"
            if h in sp["koll_seo"] and datum <= KOLL_SEO_BIS:
                return "gesperrt", f"automation/koll_seo_1712.py misst bis {KOLL_SEO_BIS}"
            if h in sp["koll_batch10"] and datum <= KOLL_BATCH10_BIS:
                return "gesperrt", f"Kollektionstexte Batch 10 misst bis {KOLL_BATCH10_BIS}"
        fehlt = [f for f in sp["fehlt"] if f in VERSUCH_DATEIEN and datum <= VERSUCH_DATEIEN[f]]
        if fehlt:
            return "nur Liste", f"Sperrliste unvollständig ({', '.join(fehlt)} fehlt)"
        if pfad.startswith("/collections/"):
            return "frei", "automation/seo_kollektion_suchbegriff.py (Trockenlauf, dann SCHARF=1)"
        if pfad.startswith("/pages/"):
            return "frei", "automation/seiten_seo_fuellen.py"
        return "frei", "Ratgeber: Titel/Meta von Hand nach den Hausregeln"
    return "nur Liste", "Startseite" if pfad == "/" else "Seitentyp ohne Werkzeug"


def status_produkt(pid, datum, sp):
    if pid in sp["eingefroren"] and datum <= sp["eingefroren"][pid][0]:
        return "gesperrt", f"eingefroren bis {sp['eingefroren'][pid][0]} ({sp['eingefroren'][pid][1][:60]})"
    if pid in sp["impr90"] and datum < IMPR90_BIS:
        return "gesperrt", f"Weihnachts-Messung: frühestens {IMPR90_BIS}"
    if _produktlisten_fehlen(sp):
        return "nur Liste", "Sperrliste unvollständig"
    if datum <= TITEL_AUFTRAG_BIS:
        return "nur Liste", f"Produkt-SEO-Titel gehört bis {TITEL_AUFTRAG_BIS} dem Google-Titel-Auftrag"
    return "frei", "automation/seo_suchbegriff_titel.py"


MARKE_RE = re.compile(r"lu+x+e?s+t[iy]+l")   # luxestyle, luxe style, luxestyle.ch, luxstyle, luxestil … (auf Buchstaben verdichtet)
_STOPP = {"fuer", "und", "mit", "der", "die", "das", "den", "dem", "von", "kaufen", "online", "guenstig", "schweiz", "pour", "les", "des", "avec",
          "the", "and", "for", "per", "con"}


def _klein(text):
    t = str(text).lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("é", "e"), ("è", "e"), ("ê", "e"), ("à", "a"), ("ç", "c")):
        t = t.replace(a, b)
    return t


def ist_marke(anfrage):
    """Marken- oder Navigationsanfrage: ihre Klicks gehören der Startseite, sie ist kein Titel-Kandidat (Befund 5: «luxestyle» machte
    /pages/alle-kategorien zum Kandidaten). Geprüft auf den Buchstaben allein: «luxe style», «luxestyle.ch», «LuxeStyle CH», «lux-style»."""
    return bool(MARKE_RE.search(re.sub(r"[^a-z]", "", _klein(anfrage))))


def _stamm(w):
    for suf in ("en", "er", "e", "n", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[:-len(suf)]
    return w


def worte(text):
    """Bedeutungstragende Wortstämme (Umlaute aufgelöst, Füllwörter weg) — «wanderschuhe herren» = «herren-wanderschuhe»."""
    return {_stamm(w) for w in re.split(r"[^a-z0-9]+", _klein(text)) if len(w) >= 3 and w not in _STOPP}


def versuch_konkurrenz(seite, anfrage, datum, sp, andere=None):
    """Rankt für dieselbe Anfrage eine ANDERE Seite aus einem laufenden Versuch (andere = [[seite, impr, pos], …] aus den Search-Console-Daten)
    oder ist eine solche Seite nach der Anfrage benannt (alle Wortstämme der Anfrage im Handle) → (bis, grund), sonst None (Befund 7)."""
    eigene = _zwilling(seite)
    q = worte(anfrage)
    treffer = []
    for name, handles, bis in versuche(sp):
        if datum > bis:
            continue
        for s in andere or []:
            m = re.match(r"^/collections/([^/]+)$", _zwilling(s[0]))
            if m and _zwilling(s[0]) != eigene and m.group(1) in handles:
                treffer.append((bis, f"{m.group(1)} ({name}) rankt für «{anfrage}»"))
        for h in sorted(handles):
            if q and f"/collections/{h}" != eigene and q <= worte(h):
                treffer.append((bis, f"{h} ({name}) ist nach «{anfrage}» benannt"))
    if not treffer:
        return None
    return max(t[0] for t in treffer), "; ".join(sorted({t[1] for t in treffer})[:3])


def preis_kandidaten(datum, pfad=None):
    """Abschnitt «Preise» aus dem Trockenlauf-Bericht von automation/preis_benchmark.py (Tabelle «Senken») → {"stand", "zeilen": [[handle, preis,
    benchmark, ziel, senkung]] ohne Fortura, "fortura": n} oder {"fehlt": grund}. Nur lesen: die Routine schreibt NIE Preise (Befund 10);
    preis_benchmark.py senkt auch Fortura und hat keinen CJ-Schalter — die Hauptsitzung prüft die SKU (CJ-…) und entscheidet."""
    p = pfad or os.path.join(dropship(), PREIS_BERICHT)
    try:
        text = open(p, encoding="utf-8").read()
    except OSError:
        return {"fehlt": f"kein Trockenlauf-Bericht {PREIS_BERICHT}"}
    m = re.search(r"Stand (\d{4}-\d{2}-\d{2})T\d", text)
    if not m:
        return {"fehlt": f"{PREIS_BERICHT} ohne «Stand JJJJ-MM-TT…» — Format geändert?"}
    alter = (_tag(datum) - _tag(m.group(1))).days
    if not 0 <= alter <= PREIS_MAX_TAGE:
        return {"fehlt": f"Trockenlauf vom {m.group(1)} ist nicht aus dieser Woche (montags neu)"}
    teil = text.split("## Senken (Trockenlauf-Tabelle, noch offen)", 1)
    zeilen = [z.strip() for z in teil[1].split("\n## ", 1)[0].strip().split("\n")] if len(teil) == 2 else []
    if not zeilen or zeilen[0] != "| Produkt | Fortura | Preis | EK | Boden | Benchmark | Ziel | Senkung |":
        return {"fehlt": f"Tabelle «Senken» in {PREIS_BERICHT} nicht gefunden oder Kopf geändert — Bericht von Hand lesen"}
    out, fortura = [], 0
    for z in zeilen[2:]:
        if not z.startswith("|"):
            break
        c = [x.strip() for x in z.strip().strip("|").split("|")]
        if len(c) != 8:
            return {"fehlt": f"Zeile «{z[:60]}» der Tabelle «Senken» hat {len(c)} statt 8 Spalten — Bericht von Hand lesen"}
        if c[1] == "ja":
            fortura += 1
            continue
        h = re.search(r"/products/([^)\s]+)\)", c[0])
        out.append([h.group(1) if h else c[0][:60], c[2], c[5], c[6], c[7]])
    return {"stand": m.group(1), "zeilen": out, "fortura": fortura}


def listen_rechnen(st, vor, sp, preise=None):
    """→ dict mit allen Arbeitslisten (rein, ohne Datei; preise = preis_kandidaten(), sonst «nicht gelesen»)."""
    datum = st["datum"]
    out = {"klassen": None, "warten": None, "titel_suche": None, "marke": 0, "titel_merchant": None, "versionen": None, "verlierer": None,
           "landeseiten": None, "kauf": None, "preise": preise or {"fehlt": "Trockenlauf nicht gelesen"}}
    m = st["merchant"]
    if "fehlt" not in m and m["klassen"] is not None:
        alt = (vor["merchant"].get("klassen") if vor and "fehlt" not in vor["merchant"] else None)
        out["klassen"] = sorted(([c, w["de"], w["fr"], w["it"], w["produkte"], (alt is not None and c not in alt), w["pids"][:5],
                                  (f"Importer prüfen ({w.get('jung48', 0)} von {w['produkte']} Produkten < {IMPORTER_STUNDEN} h); danach "
                                   if importer_ursache(w) else "") + WERKZEUG_KLASSE.get(c, "unbekannte Klasse — sichten")]
                                 for c, w in m["klassen"].items()),
                                key=lambda r: (-(r[1] + r[2]), -r[3], r[0]))
    if "fehlt" not in m and m.get("wartezustand") is not None:
        out["warten"] = sorted(([c, w["de"], w["fr"], w["it"], w["produkte"], w["pids"][:5]] for c, w in m["wartezustand"].items()),
                               key=lambda r: (-(r[1] + r[2]), r[0]))
    if "fehlt" not in m and m["angebote_28t"] is not None:
        je = collections.defaultdict(lambda: [0, 0, []])
        for pid, titel, impr, klicks in m["angebote_28t"]:
            je[pid][0] += impr
            je[pid][1] += klicks
            je[pid][2].append([titel, impr, klicks])
        out["titel_merchant"] = sorted(([pid, v[0], v[1], max(v[2], key=lambda t: t[1])[0]] + list(status_produkt(pid, datum, sp))
                                        for pid, v in je.items() if v[0] >= M_TITEL_MIN_IMPR and v[1] < M_TITEL_MAX_CTR * v[0]),
                                       key=lambda r: (-r[1], r[0]))
        versionen = []
        for pid, v in je.items():
            gross = [t for t in v[2] if t[1] >= M_VERSION_MIN_IMPR]
            if len(gross) >= 2:
                versionen.append([pid, sorted(gross, key=lambda t: -(t[2] / t[1]))] + list(status_produkt(pid, datum, sp)))
        out["versionen"] = sorted(versionen, key=lambda r: r[0])
    g = st["gsc"]
    if "fehlt" not in g and g["titel_zeilen"] is not None:
        kand, andere = [], g.get("anfrage_seiten") or {}
        for seite, anfrage, impr, klicks, pos in g["titel_zeilen"]:
            if ist_marke(anfrage):
                out["marke"] += 1
                continue
            entgangen = impr * ctr_annahme(pos) - klicks
            if entgangen >= TITEL_MIN_ENTGANGEN:
                status = list(status_seite(seite, datum, sp))
                if status[0] == "frei":
                    v = versuch_konkurrenz(seite, anfrage, datum, sp, andere.get(anfrage))
                    if v:
                        status = [f"gesperrt bis {v[0]}", v[1]]
                kand.append([seite, anfrage, impr, klicks, pos, round(entgangen, 1)] + status)
        out["titel_suche"] = sorted(kand, key=lambda r: (-r[5], r[0], r[1]))
    if "fehlt" not in g and g["woche"] is not None:
        ver = []
        for seite, impr, klicks, impr0, klicks0 in g["woche"]["zeilen"]:
            if (impr0 >= VERLIERER_MIN_IMPR and impr <= VERLIERER_FAKTOR * impr0) or (klicks0 >= VERLIERER_MIN_KLICKS and klicks <= VERLIERER_FAKTOR * klicks0):
                ver.append([seite, impr0, impr, klicks0, klicks])
        out["verlierer"] = sorted(ver, key=lambda r: (-(r[1] - r[2]), r[0]))
    s = st["shopify"]
    if "fehlt" not in s:
        ls = []
        for seite, sitz, koerbe, kaeufe, absprung, sek in s["landeseiten"]:
            if sitz < LANDESEITE_MIN_SITZ or koerbe > 0:
                continue
            if absprung >= 1.0 and sek == 0:
                continue        # Abgraser: 100 % Absprung bei 0 s
            klasse = "Klickqualität (Anzeige, Platzierung, Linkziel prüfen)" if absprung >= LANDESEITE_KLICKQUALITAET[0] and sek < LANDESEITE_KLICKQUALITAET[1] \
                else "Seite prüfen (automation/landeseiten_qa/seite_qa.mjs)"
            ls.append([seite, sitz, absprung, sek, klasse])
        out["landeseiten"] = sorted(ls, key=lambda r: (-r[1], r[0]))
    a = st["ga4"]
    if "fehlt" not in a and a["kaufabgleich"] is not None:
        out["kauf"] = a["kaufabgleich"]
    return out


def _tabelle(kopf, zeilen):
    if not zeilen:
        return "_keine_\n"
    return "\n".join(["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)] + ["| " + " | ".join(str(x).replace("|", "/") for x in z) + " |" for z in zeilen]) + "\n"


def arbeit_markdown(st, vor, sp, preise=None):
    L = listen_rechnen(st, vor, sp, preise)
    d = st["datum"]
    t = [f"# Google-Daten: Arbeitsliste {d}\n",
         f"Stand {d} (gelesen {st['gelesen_utc'][11:16]} UTC), Quelle `dropship/google-daten/{d}.json`. Nur Listen — dieses Werkzeug ändert nichts "
         "am Shop. Wer was abarbeitet und was ohne Rückfrage geht: `dropship/google_daten_runde_prompt.txt`, Abschnitt «Arbeitslisten».\n"]
    if sp["fehlt"]:
        t.append(f"{WARN} Sperrliste unvollständig ({', '.join(sp['fehlt'])}): betroffene Einträge sind nur Liste.\n")
    t.append("\n## 1. Ablehnungsklassen (Merchant, lebende Angebote mit Gratis-Sperre je Feed-Sprache)\n")
    if L["klassen"] is None:
        t.append("_heute nicht gelesen_\n")
    else:
        t.append(_tabelle(["Klasse", "de", "fr", "it", "Produkte", "neu", "Beispiele (pid)", "Werkzeug"],
                          [[c, de, fr, it, p, "ja" if neu else "", ", ".join(pids), w] for c, de, fr, it, p, neu, pids, w in L["klassen"]]))
    if L["warten"] is not None:
        m = st["merchant"]
        t.append(f"\nImport-Wartezustand (vorläufige Crawl-Codes an Produkten < {WARTE_STUNDEN} h — zählt NICHT als Sperre, abwarten; ab {WARTE_STUNDEN} h "
                 f"echte Sperre): {m.get('import_warten')} Angebote, davon de {m.get('import_warten_de')}.\n\n")
        t.append(_tabelle(["Code", "de", "fr", "it", "Produkte", "Beispiele (pid)"], [[c, de, fr, it, p, ", ".join(pids)] for c, de, fr, it, p, pids in L["warten"]]))
    t.append("\n## 2. Titel-Kandidaten aus der Suche (Search Console 28 T, Position ≤ 20, ≥ 10 Impressionen, ≥ 1 entgangener Klick)\n")
    t.append("Entgangen = Impressionen × angenommene Klickrate der Position − Klicks (ANNAHME: Pos. ≤ 3 10 %, ≤ 5 5 %, ≤ 7 3 %, ≤ 9 2 %, ≤ 11 1,5 %, "
             "≤ 16 1 %, ≤ 21 0,5 %). Handeln: höchstens 5 je Woche, nur «frei». Ohne Marken-/Navigationsanfragen (luxestyle …); «gesperrt bis» = eine "
             "Seite aus einem laufenden Versuch rankt für dieselbe Anfrage oder ist nach ihr benannt.\n\n")
    if L["titel_suche"] is None:
        t.append("_heute nicht gelesen_\n")
    else:
        t.append(_tabelle(["Seite", "Anfrage", "Impr.", "Klicks", "Pos.", "entgangen", "Status", "Werkzeug / Grund"],
                          [[_pfad_von(r[0])] + r[1:] for r in L["titel_suche"][:LISTE_MAX]]))
        if len(L["titel_suche"]) > LISTE_MAX:
            t.append(f"\n… und {len(L['titel_suche']) - LISTE_MAX} weitere (alle im Stand).\n")
        if L["marke"]:
            t.append(f"\nMarken-/Navigationsanfragen ausgelassen: {L['marke']}.\n")
    t.append(f"\n## 3. Titel-Kandidaten aus Merchant (Gratis-Einträge 28 T, ≥ {M_TITEL_MIN_IMPR} Impressionen, Klickrate < 1 %)\n")
    if L["titel_merchant"] is None:
        t.append("_heute nicht gelesen_\n")
    else:
        t.append(_tabelle(["Produkt (pid)", "Impr.", "Klicks", "stärkster Titel", "Status", "Werkzeug / Grund"], L["titel_merchant"][:LISTE_MAX]))
        t.append("\nTitelversionen (≥ 2 Versionen mit ≥ 100 Impressionen, beste Klickrate zuerst):\n\n")
        t.append(_tabelle(["Produkt (pid)", "Versionen (Titel: Impr./Klicks)", "Status", "Grund"],
                          [[r[0], " ‖ ".join(f"{v[0][:70]}: {v[1]}/{v[2]} ({100.0 * v[2] / v[1]:.1f} %)" for v in r[1]), r[2], r[3]] for r in L["versionen"]]))
    t.append("\n## 4. Verlierer-Seiten (Woche gegen Vorwoche, Sprach-Zwillinge und Parameter zusammengezählt)\n")
    if L["verlierer"] is None:
        t.append("_heute nicht gelesen (wöchentlich, montags)_\n")
    else:
        w = st["gsc"]["woche"]
        t.append(f"Woche {w['fenster'][0]}…{w['fenster'][1]} gegen {w['fenster_vor'][0]}…{w['fenster_vor'][1]}. Handeln: Status in Shopify prüfen, "
                 "lebt die Seite, mit mcp__OpenSEO__inspect_urls (≤ 4 je Aufruf) nachsehen; «nicht indexiert» → Index-Runde.\n\n")
        t.append(_tabelle(["Seite", "Impr. Vorwoche", "Impr.", "Klicks Vorwoche", "Klicks"], L["verlierer"][:LISTE_MAX]))
    t.append(f"\n## 5. Landeseiten ohne Warenkorb (Shopify 28 T, Menschen, CH/LI, ≥ {LANDESEITE_MIN_SITZ} Sitzungen)\n")
    if L["landeseiten"] is None:
        t.append("_heute nicht gelesen_\n")
    else:
        t.append(_tabelle(["Seite", "Sitzungen", "Absprung", "Sekunden", "Klasse"], [[r[0], r[1], f"{100 * r[2]:.0f} %", r[3], r[4]] for r in L["landeseiten"][:5]]))
    t.append("\n## 6. Kaufmessung (GA4 gegen Shopify-Bestellungen der letzten 8 T)\n")
    if L["kauf"] is None:
        t.append("_heute nicht gelesen_\n")
    else:
        t.append(_tabelle(["Bestellung", "Datum", "Status", "Shop CHF", "GA4 CHF"], [[r[0], r[2], r[3], f"{r[4]:.2f}", "" if r[5] is None else f"{r[5]:.2f}"] for r in L["kauf"]]))
    t.append(f"\n## 7. Preise (Wochenschritt: NUR Trockenlauf von automation/preis_benchmark.py — die Routine schreibt nie Preise)\n")
    p = L["preise"]
    if "fehlt" in p:
        t.append(f"_{p['fehlt']}_\n")
    else:
        t.append(f"Trockenlauf vom {p['stand']} (`dropship/{PREIS_BERICHT}`, Tabelle «Senken»). Liste für die Hauptsitzung: ohne Fortura (meist CJ — "
                 f"SKU «CJ-…» prüfen, dann selbst entscheiden); Fortura/CH-Lager nur gezählt: {p['fortura']}.\n\n")
        t.append(_tabelle(["Produkt (Handle)", "Preis", "Benchmark", "Ziel", "Senkung"], p["zeilen"][:LISTE_MAX]))
    return "".join(t), L


def arbeitslisten(datum=None, jetzt=None):
    try:
        zeilen = lese_ledger(ledger_pfad())
        if datum:
            pos = [i for i, z in enumerate(zeilen) if z["datum"] == datum]
            if not pos:
                print(f"KEIN STAND für {datum}")
                return 2
            i = pos[0]
        else:
            if not zeilen:
                raise Unklar("Ledger leer")
            i = len(zeilen) - 1
        st = lade_tag(zeilen[i])
        vor = None
        if i > 0:
            try:
                vor = lade_tag(zeilen[i - 1])
            except Unklar:
                vor = None
    except Unklar as e:
        print(f"KEINE ARBEITSLISTE: {e}")
        return 2
    sp = sperrlisten()
    text, L = arbeit_markdown(st, vor, sp, preis_kandidaten(st["datum"]))
    pfad = arbeit_pfad(st["datum"])
    alt = open(pfad, encoding="utf-8").read() if os.path.exists(pfad) else None
    if alt != text:
        schreibe(pfad, text)

    def n(liste, frei=None):
        if liste is None:
            return "–"
        if frei is None:
            return str(len(liste))
        return f"{len(liste)} (frei {sum(1 for r in liste if r[frei] == 'frei')})"
    print(f"ARBEITSLISTEN {st['datum']} ({'unverändert' if alt == text else 'geschrieben'}): Klassen {n(L['klassen'])} · "
          f"Import-Wartezustand {n(L['warten'])} · Titel Suche {n(L['titel_suche'], 6)} · "
          f"Titel Merchant {n(L['titel_merchant'], 4)} · Verlierer {n(L['verlierer'])} · Landeseiten {n(L['landeseiten'])} · "
          f"Kaufabgleich {n(L['kauf'])} · Preise {'–' if 'fehlt' in L['preise'] else len(L['preise']['zeilen'])} → {pfad}")
    for r in (L["titel_suche"] or [])[:5]:
        print(f"  Titel Suche: {_pfad_von(r[0])} «{r[1]}» {r[2]} Impr., Pos. {r[4]}, entgangen {r[5]} → {r[6]}")
    return 0


# ---------- Selbsttest ----------
def _gsc_datei(td, name, dims, von, bis, rows, mehr):
    p = os.path.join(td, name)
    json.dump({"ok": True, "siteUrl": "https://luxestyle.ch/", "startDate": von, "endDate": bis, "dimensions": list(dims), "rowCount": len(rows),
               "rows": rows, "hasMore": mehr}, open(p, "w", encoding="utf-8"))
    return p


def _fixture(td):
    """Rohdateien und STAND.json eines Tages (21.12.2026) mit von Hand gerechneten Sollwerten."""
    U = "https://luxestyle.ch"
    von, bis = "2026-11-21", "2026-12-18"
    tl = []
    for i in range(28):
        tag = (dt.date(2026, 11, 21) + dt.timedelta(days=i)).isoformat()
        ch = 6 if i >= 21 else (8 if i >= 14 else 5)           # 7 T: 42 · Vorwoche: 56 (+4 deu) · davor: 70
        tl.append({"keys": [tag, "che"], "clicks": ch, "impressions": 100, "ctr": 0.0, "position": 40.0})
        tl.append({"keys": [tag, "deu"], "clicks": 4 if tag == "2026-12-05" else 0, "impressions": 50, "ctr": 0.0, "position": 50.0})
    f_tl1 = _gsc_datei(td, "tl_0.json", ("date", "country"), von, bis, tl[:40], True)
    f_tl2 = _gsc_datei(td, "tl_30.json", ("date", "country"), von, bis, tl[30:], False)   # überlappt 10 Zeilen → @30
    seiten = [{"keys": [U + "/products/a"], "clicks": 30, "impressions": 300, "position": 9.0},
              {"keys": [U + "/products/a?variant=1&utm_campaign=sag_organic"], "clicks": 5, "impressions": 20, "position": 3.0},
              {"keys": [U + "/collections/b"], "clicks": 10, "impressions": 400, "position": 12.0},
              {"keys": [U + "/fr/products/a"], "clicks": 0, "impressions": 10, "position": 30.0},
              {"keys": [U + "/products/c?utm_campaign=sag_organic"], "clicks": 2, "impressions": 5, "position": 4.0},
              {"keys": [U + "/"], "clicks": 3, "impressions": 9, "position": 2.0}]
    f_se = _gsc_datei(td, "se.json", ("page",), von, bis, seiten, False)
    aq = [{"keys": ["wanderschuhe herren", U + "/collections/wanderschuhe-trekking"], "clicks": 0, "impressions": 1381, "position": 10.5},
          {"keys": ["rizinusöl wickel", U + "/products/rizinus"], "clicks": 5, "impressions": 357, "position": 8.6},
          {"keys": ["luxestyle", U + "/"], "clicks": 13, "impressions": 17, "position": 1.0},
          {"keys": ["versuch", U + "/collections/versuch-koll"], "clicks": 0, "impressions": 200, "position": 12.0},
          {"keys": ["zu wenig", U + "/pages/faq"], "clicks": 0, "impressions": 9, "position": 5.0},
          {"keys": ["zu weit", U + "/collections/frei"], "clicks": 0, "impressions": 50, "position": 21.5}]
    f_aq = _gsc_datei(td, "aq.json", ("query", "page"), von, bis, aq, False)
    neu = [{"keys": [U + "/collections/yoga"], "clicks": 0, "impressions": 1},
           {"keys": [U + "/products/rizinus"], "clicks": 8, "impressions": 139}, {"keys": [U + "/fr/products/rizinus"], "clicks": 0, "impressions": 5},
           {"keys": [U + "/fr/products/tasse"], "clicks": 0, "impressions": 4}, {"keys": [U + "/products/tasse"], "clicks": 0, "impressions": 220}]
    alt = [{"keys": [U + "/collections/yoga"], "clicks": 0, "impressions": 68},
           {"keys": [U + "/products/rizinus"], "clicks": 11, "impressions": 232}, {"keys": [U + "/fr/products/rizinus"], "clicks": 0, "impressions": 10},
           {"keys": [U + "/fr/products/tasse"], "clicks": 0, "impressions": 155}, {"keys": [U + "/products/tasse"], "clicks": 0, "impressions": 26},
           {"keys": [U + "/collections/powerbanks"], "clicks": 3, "impressions": 45}]
    f_neu = _gsc_datei(td, "w_neu.json", ("page",), "2026-12-12", "2026-12-18", neu, False)
    f_alt = _gsc_datei(td, "w_alt.json", ("page",), "2026-12-05", "2026-12-11", alt, False)
    # Merchant-Sperren: Seite 1 roh, Seite 2 als Kurzzeilen
    def roh(sprache, pid, vid, *codes):
        return {"id": f"{sprache}~CHF_99383214465~shopify_ZZ_{pid}_{vid}", "offerId": f"shopify_ZZ_{pid}_{vid}", "title": f"Titel {pid}",
                "itemIssues": [{"type": {"code": c}, "severity": {"severityPerReportingContext": [
                    {"reportingContext": z, "disapprovedCountries": ["CH"], "demotedCountries": []} for z in ziele]}} for c, ziele in codes]}
    ov = ("image_unwanted_overlays", ("FREE_LISTINGS", "SHOPPING_ADS"))
    s1 = os.path.join(td, "sperren_1.json")
    json.dump({"merchantCenterId": "5797470070", "rows": [roh("de", 1, 11, ov), roh("fr", 1, 11, ov), roh("it", 1, 11, ov), roh("it", 2, 21, ov)],
               "nextPageToken": "weiter"}, open(s1, "w", encoding="utf-8"))
    s2 = os.path.join(td, "sperren_2.txt")
    open(s2, "w", encoding="utf-8").write("# seite=2 zeilen=5 nextPageToken=null\n"
                                          "de 3 31 landing_page_error:FREE_LISTINGS,SHOPPING_ADS\n"
                                          "de 4 41 item_limit_reached_ads_css:SHOPPING_ADS,DISPLAY_ADS\n"
                                          "de 5 51 tobacco_policy_violation:FREE_LISTINGS\n"
                                          "fr 5 51 tobacco_policy_violation:FREE_LISTINGS\n"
                                          "fr 6 61 image_too_small:FREE_LISTINGS\n")
    produkte = {"1": {"status": "ACTIVE", "onG": True, "vids": {"11"}}, "2": {"status": "ACTIVE", "onG": True, "vids": {"21"}},
                "3": {"status": "DRAFT", "onG": True, "vids": {"31"}}, "4": {"status": "ACTIVE", "onG": True, "vids": {"41"}},
                "5": {"status": "ACTIVE", "onG": True, "vids": {"52"}}, "6": {"status": "ACTIVE", "onG": False, "vids": {"61"}}}
    # Merchant-Leistung (echte Zahlen vom 21.12.2026, segments [date, marketing_method] 07.–20.12.)
    org = {"07": (3, 99), "08": (3, 99), "09": (4, 91), "10": (1, 105), "11": (4, 132), "12": (3, 66), "13": (2, 123), "14": (1, 74),
           "15": (0, 119), "16": (0, 43), "17": (0, 143), "18": (0, 74), "19": (2, 172), "20": (0, 368)}
    ads = {"07": (7, 379), "08": (6, 838), "09": (8, 1346), "10": (11, 1555), "11": (22, 1570), "12": (19, 1851), "13": (24, 1729),
           "18": (32, 2477), "19": (29, 3079), "20": (22, 2028)}
    leistung = [[f"2026-12-{t}", "ORGANIC", k, i] for t, (k, i) in org.items()] + [[f"2026-12-{t}", "ADS", k, i] for t, (k, i) in ads.items()]
    angebote = [["shopify_zz_16592643817863_66048961905031", "Rizinusöl-Wickel Set Schweiz: Bauch & Nacken", "ORGANIC", 292, 13],
                ["shopify_zz_16592643817863_66048961905031", "Rizinusöl-Wickel Schweiz: Bauch & Nacken", "ORGANIC", 243, 17],
                ["shopify_zz_16789755593095_68513061208455", "Business-Armbanduhr – mechanisch", "ORGANIC", 209, 0],
                ["shopify_zz_16789755593095_68513061208455", "Business-Armbanduhr – mechanisch", "ADS", 900, 9],
                ["shopify_zz_15427283157377_55792263954817", "T-Shirt bedrucken", "ORGANIC", 63, 0]]
    # GA4 (echte Zahlen 13.–20.12.2026, CH/LI)
    tage = [["2026-12-13", 214, 3702, 7], ["2026-12-14", 120, 1965, 4], ["2026-12-15", 83, 1424, 0], ["2026-12-16", 97, 1132, 1],
            ["2026-12-17", 69, 1465, 0], ["2026-12-18", 4838, 1535, 6], ["2026-12-19", 22328, 2606, 0], ["2026-12-20", 21626, 2119, 2]]
    kaeufe = [["19259389084039", "20261211", 1, 24.9], ["19274233938311", "20261214", 1, 26.9], ["19280024732039", "20261216", 1, 19.71],
              ["19282348114311", "20261216", 1, 65.87]]
    best = [{"name": "#1061", "id": "19251776946567", "erstellt": "2026-12-09T19:13:27Z", "quelle": "web", "landeseite_host": "luxestyle.ch", "storniert": False, "zwischensumme": 75.51},
            {"name": "#1062", "id": "19259389084039", "erstellt": "2026-12-11T10:00:52Z", "quelle": "web", "landeseite_host": "luxestyle.ch", "storniert": False, "zwischensumme": 24.9},
            {"name": "#1063", "id": "19274233938311", "erstellt": "2026-12-14T19:35:49Z", "quelle": "web", "landeseite_host": "luxestyle.ch", "storniert": False, "zwischensumme": 26.9},
            {"name": "#1064", "id": "19279776055687", "erstellt": "2026-12-16T08:41:00Z", "quelle": "shopify_draft_order", "landeseite_host": "", "storniert": False, "zwischensumme": 104.9},
            {"name": "#1065", "id": "19280024732039", "erstellt": "2026-12-16T09:52:45Z", "quelle": "web", "landeseite_host": "luxestyle.ch", "storniert": False, "zwischensumme": 19.71},
            {"name": "#1066", "id": "19282348114311", "erstellt": "2026-12-16T19:56:35Z", "quelle": "shopify_draft_order", "landeseite_host": "luxestyle.ch", "storniert": True, "zwischensumme": 65.87},
            {"name": "#1067", "id": "19286590914951", "erstellt": "2026-12-17T18:35:36Z", "quelle": "web", "landeseite_host": "shop.app", "storniert": False, "zwischensumme": 25.9},
            {"name": "#1068", "id": "19287139352967", "erstellt": "2026-12-17T20:59:00Z", "quelle": "3890849", "landeseite_host": "", "storniert": False, "zwischensumme": 15.9}]
    shop = os.path.join(td, "shop.json")
    json.dump({"abruf_utc": "2026-12-21T17:40:00Z", "ab": "2026-12-09", "bestellungen": best,
               "landeseiten": [{"seite": "/collections/premium-schmuck", "sitzungen": 75, "warenkoerbe": 0, "kaeufe": 0, "absprung": 0.96, "sekunden": 3.57},
                               {"seite": "/", "sitzungen": 75, "warenkoerbe": 7, "kaeufe": 1, "absprung": 0.23, "sekunden": 221.3},
                               {"seite": "/collections/uhren-auswahl", "sitzungen": 32, "warenkoerbe": 0, "kaeufe": 0, "absprung": 0.69, "sekunden": 16.3},
                               {"seite": "/products/abgraser", "sitzungen": 40, "warenkoerbe": 0, "kaeufe": 0, "absprung": 1.0, "sekunden": 0},
                               {"seite": "/collections/klein", "sitzungen": 29, "warenkoerbe": 0, "kaeufe": 0, "absprung": 0.5, "sekunden": 20}]},
              open(shop, "w", encoding="utf-8"))
    return {"tl": [f_tl1, f"{f_tl2}@30"], "se": [f_se], "aq": [f_aq], "neu": [f_neu], "alt": [f_alt], "s1": s1, "s2": s2, "produkte": produkte,
            "leistung": leistung, "angebote": angebote, "tage": tage, "kaeufe": kaeufe, "shop": shop}


def _roh_stand(fx, sperren_aus, **ueber):
    roh = {"datum": "2026-12-21", "gelesen_utc": "2026-12-21T17:45:00Z",
           "quelle": {"merchant": "HYPD merchant_center_* 5797470070", "gsc": "OpenSEO get_search_console_performance", "ga4": "HYPD properties/561291627",
                      "shopify": "tools/google_daten_stand.py --shopify"},
           "merchant": {"konto_probleme": 0, "leistung_tage": fx["leistung"], "versand_veraltet_prozent": 46, "sperren": {"datei": sperren_aus},
                        "angebote_28t": fx["angebote"]},
           "gsc": {"tage_land": fx["tl"], "seiten": fx["se"], "anfrage_seite": fx["aq"], "seiten_7t": fx["neu"], "seiten_vorwoche": fx["alt"]},
           "ga4": {"tage": fx["tage"], "tage_summe": [49748, 15948, 20], "kaeufe": fx["kaeufe"], "kaeufe_summe": [4, 137.38]},
           "shopify": {"datei": fx["shop"]}}
    for k, v in ueber.items():
        teile = k.split("__")
        ziel = roh
        for t in teile[:-1]:
            ziel = ziel[t]
        if v is _WEG:
            ziel.pop(teile[-1], None)
        else:
            ziel[teile[-1]] = v
    return roh


_WEG = object()
JETZT = dt.datetime(2026, 12, 21, 18, 0, tzinfo=dt.timezone.utc)


def selbsttest():
    fehler, zaehler = [], [0]

    def gleich(name, ist, soll):
        zaehler[0] += 1
        if ist != soll:
            fehler.append(f"{name}: ist {ist!r}, soll {soll!r}")

    def enthaelt(name, text, teil, soll=True):
        zaehler[0] += 1
        if (teil in str(text)) != soll:
            fehler.append(f"{name}: «{teil}» {'fehlt in' if soll else 'steht in'} «{str(text)[:300]}»")

    def wirft(name, f, teil):
        zaehler[0] += 1
        try:
            f()
        except Fehler as e:
            if teil not in str(e):
                fehler.append(f"{name}: Fehler «{e}» enthält nicht «{teil}»")
            return
        fehler.append(f"{name}: kein Fehler (erwartet «{teil}»)")

    with tempfile.TemporaryDirectory() as td:
        fx = _fixture(td)
        # --- Search Console: Zusammenführen ---
        tl = gsc_lesen(fx["tl"], ("date", "country"), "t")
        gleich("tage_land: Überlappung @30 abgeschnitten (56 Zeilen)", len(tl[2]), 56)
        wirft("dieselbe Datei zweimal ohne @start", lambda: gsc_lesen([fx["tl"][0], fx["tl"][0], "ende=80"], ("date", "country"), "t"), "doppelt")
        wirft("dieselbe Datei zweimal @0", lambda: gsc_lesen([fx["tl"][0], fx["tl"][0] + "@0"], ("date", "country"), "t"), "nichts Neues")
        wirft("Überlappung ohne @start", lambda: gsc_lesen([fx["tl"][0], fx["tl"][1].split("@")[0]], ("date", "country"), "t"), "doppelt")
        wirft("Lücke", lambda: gsc_lesen([fx["tl"][0], fx["tl"][1].split("@")[0] + "@45"], ("date", "country"), "t"), "fehlen 5 Zeilen")
        wirft("letzte Datei hasMore=true", lambda: gsc_lesen([fx["tl"][0]], ("date", "country"), "t"), "hasMore=true")
        gleich("ende=N lässt hasMore=true der letzten Datei zu", len(gsc_lesen([fx["tl"][0], "ende=40"], ("date", "country"), "t")[2]), 40)
        wirft("ende=N falsch", lambda: gsc_lesen([fx["tl"][0], "ende=41"], ("date", "country"), "t"), "ende=41")
        wirft("falsche dimensions", lambda: gsc_lesen(fx["se"], ("query", "page"), "t"), "dimensions")
        p_ende = _gsc_datei(td, "ende_frueh.json", ("page",), "2026-11-21", "2026-12-18", [{"keys": ["z"], "clicks": 0, "impressions": 1}], False)
        wirft("Reihenfolge (hasMore=false vor weiterer Datei)", lambda: gsc_lesen([p_ende, fx["se"][0] + "@1"], ("page",), "t"), "hasMore=false")
        p_anders = _gsc_datei(td, "anders.json", ("page",), "2026-11-20", "2026-12-17", [{"keys": ["x"], "clicks": 0, "impressions": 1}], False)
        p_erst = _gsc_datei(td, "erst.json", ("page",), "2026-11-21", "2026-12-18", [{"keys": ["y"], "clicks": 0, "impressions": 1}], True)
        wirft("verschiedene Fenster", lambda: gsc_lesen([p_erst, p_anders], ("page",), "t"), "Zeitfenster")
        hulle = os.path.join(td, "huelle.json")
        json.dump([{"type": "text", "text": open(fx["se"][0], encoding="utf-8").read()}], open(hulle, "w", encoding="utf-8"))
        gleich("Text-Hülle des Harness wird gelesen", len(gsc_lesen([hulle], ("page",), "t")[2]), 6)
        # --- Search Console: Kennzahlen ---
        kz, f28, f7 = gsc_kennzahlen(tl, gsc_lesen(fx["se"], ("page",), "s"))
        gleich("klicks_7t [7 T, Vorwoche]", kz["klicks_7t"], [42, 60])
        gleich("impr_7t", kz["impr_7t"], [1050, 1050])
        gleich("klicks_28t / impr_28t", (kz["klicks_28t"], kz["impr_28t"]), (172, 4200))
        gleich("ch_anteil_prozent (168/172)", kz["ch_anteil_prozent"], 97.7)
        gleich("klicks_gratis_eintrag_28t (utm_campaign=sag_organic)", kz["klicks_gratis_eintrag_28t"], 7)
        gleich("seiten_mit_klick_28t (Parameter zusammengezählt)", kz["seiten_mit_klick_28t"], 4)
        gleich("staerkste_seite_prozent (35/50)", kz["staerkste_seite_prozent"], 70.0)
        gleich("Fenster", (f28, f7), (["2026-11-21", "2026-12-18"], ["2026-12-12", "2026-12-18"]))
        p27 = _gsc_datei(td, "kurz.json", ("date", "country"), "2026-11-22", "2026-12-18", [], False)
        p27s = _gsc_datei(td, "kurzs.json", ("page",), "2026-11-22", "2026-12-18", [], False)
        wirft("Fenster ≠ 28 T", lambda: gsc_kennzahlen(gsc_lesen([p27], ("date", "country"), "t"), gsc_lesen([p27s], ("page",), "s")), "nicht 28 Tage")
        tz = titel_zeilen(gsc_lesen(fx["aq"], ("query", "page"), "a")[2])
        gleich("Titelzeilen: ≥ 10 Impr. und Pos. ≤ 20,99 (4 von 6)", [r[1] for r in tz], ["wanderschuhe herren", "rizinusöl wickel", "versuch", "luxestyle"])
        w = woche_zeilen(gsc_lesen(fx["neu"], ("page",), "n"), gsc_lesen(fx["alt"], ("page",), "a"))
        gleich("Woche: Zwillinge zusammengezählt", sorted(r[0] for r in w["zeilen"]), ["/collections/powerbanks", "/collections/yoga", "/products/rizinus", "/products/tasse"])
        gleich("Woche: Tasse fr+de zusammen (224 gegen 181)", [r for r in w["zeilen"] if r[0] == "/products/tasse"][0][1:], [224, 0, 181, 0])
        wirft("Vorwoche schliesst nicht an", lambda: woche_zeilen(gsc_lesen(fx["alt"], ("page",), "n"), gsc_lesen(fx["neu"], ("page",), "a")), "schliesst nicht an")
        p_w8 = _gsc_datei(td, "w8.json", ("page",), "2026-12-11", "2026-12-18", [], False)
        wirft("Woche: Fenster ≠ 7 T", lambda: woche_zeilen(gsc_lesen([p_w8], ("page",), "n"), gsc_lesen(fx["alt"], ("page",), "a")), "nicht 7 Tage")
        gleich("CTR-Annahme 10,5 → 1,5 %", ctr_annahme(10.5), 0.015)
        gleich("CTR-Annahme 21 → 0", ctr_annahme(21.0), 0.0)
        # --- Merchant-Sperren ---
        zeilen = sperren_seiten([fx["s1"], fx["s2"]])
        gleich("Sperren: 9 Zeilen aus roh + Kurzzeilen", len(zeilen), 9)
        frag, liste = sperren_auswerten(zeilen, fx["produkte"])
        gleich("Sperren: abgelehnt (Gratis) 5, lebend 2, de 1", (frag["abgelehnt"], frag["abgelehnt_lebend"], frag["abgelehnt_lebend_de"]), (5, 2, 1))
        gleich("Sperren: Klasse Overlay de/fr/it", {k: frag["klassen"]["image_unwanted_overlays"][k] for k in ("de", "fr", "it", "produkte")},
               {"de": 1, "fr": 1, "it": 2, "produkte": 2})
        gleich("Sperren: nur lebende Klassen", sorted(frag["klassen"]), ["image_unwanted_overlays"])
        gleich("Sperren: Arten", frag["arten"], {"draft": 1, "lebend": 2, "ohneG": 1, "tot": 1})
        gleich("Sperren: Feed-Sprachen", frag["feed_sprachen"], ["de", "fr", "it"])
        gleich("Sperren: Stand-Format (codes = Vereinigung)", [a for a in liste if a["pid"] == "1"][0]["codes"], {"image_unwanted_overlays": ["FREE_LISTINGS", "SHOPPING_ADS"]})
        gleich("Sperren: codes_je_sprache", sorted([a for a in liste if a["pid"] == "5"][0]["codes_je_sprache"]), ["de", "fr"])
        gleich("Sperren ohne Shop: lebend unbekannt", (sperren_auswerten(zeilen, None)[0]["abgelehnt_lebend"], sperren_auswerten(zeilen, None)[0]["klassen"]), (None, None))
        wirft("Sperren: letzte Seite mit nextPageToken", lambda: sperren_seiten([fx["s1"]]), "nextPageToken")
        s1_ohne = os.path.join(td, "sperren_1_ohne.json")
        json.dump(dict(json.load(open(fx["s1"], encoding="utf-8")), nextPageToken=None), open(s1_ohne, "w", encoding="utf-8"))
        wirft("Sperren: mittlere Seite ohne Token", lambda: sperren_seiten([s1_ohne, fx["s2"]]), "sperren_1_ohne.json: Seite ohne nextPageToken")
        wirft("Kurzzeilen: mittlere Seite ohne Token", lambda: sperren_seiten([fx["s2"], fx["s1"]]), "sperren_2.txt: Seite ohne nextPageToken")
        k_token = os.path.join(td, "k_token.txt")
        open(k_token, "w", encoding="utf-8").write(open(fx["s2"], encoding="utf-8").read().replace("nextPageToken=null", "nextPageToken=CIkB"))
        wirft("Kurzzeilen: letzte Seite mit Token", lambda: sperren_seiten([fx["s1"], k_token]), "letzte Seite mit nextPageToken")
        wirft("Sperren: dieselbe Seite zweimal", lambda: sperren_seiten([fx["s1"], fx["s1"], fx["s2"]]), "doppelt")
        kurz_falsch = os.path.join(td, "k2.txt")
        open(kurz_falsch, "w", encoding="utf-8").write(open(fx["s2"], encoding="utf-8").read().replace("zeilen=5", "zeilen=6"))
        wirft("Kurzzeilen: Zeilenzahl ≠ Kopf", lambda: sperren_seiten([fx["s1"], kurz_falsch]), "Kopf sagt 6")
        open(kurz_falsch, "w", encoding="utf-8").write("# zeilen=1 nextPageToken=null\nde 1 11 image_unwanted_overlays:free\n")
        wirft("Kurzzeilen: Ziel klein geschrieben", lambda: sperren_seiten([kurz_falsch]), "kein code:ZIEL")
        # --- Merchant-Leistung ---
        lz, f7m = merchant_leistung(fx["leistung"], dt.date(2026, 12, 20))
        gleich("Merchant gratis Klicks [3, 20]", lz["gratis_klicks_7t"], [3, 20])
        gleich("Merchant gratis Impr. [993, 715]", lz["gratis_impr_7t"], [993, 715])
        gleich("Merchant bezahlt Klicks [83, 97]", lz["bezahlt_klicks_7t"], [83, 97])
        gleich("Merchant Fenster", f7m, ["2026-12-14", "2026-12-20"])
        wirft("Merchant: Tag nach gestern", lambda: merchant_leistung(fx["leistung"] + [["2026-12-21", "ORGANIC", 0, 1]], dt.date(2026, 12, 20)), "ausserhalb")
        wirft("Merchant: doppelter Tag", lambda: merchant_leistung(fx["leistung"] + [["2026-12-20", "ORGANIC", 0, 1]], dt.date(2026, 12, 20)), "doppelt")
        wirft("Merchant: Klicks > Impressionen", lambda: merchant_leistung([["2026-12-20", "ORGANIC", 5, 4]], dt.date(2026, 12, 20)), "Klicks bei")
        wirft("Merchant: Methode unbekannt", lambda: merchant_leistung([["2026-12-20", "FREE", 1, 4]], dt.date(2026, 12, 20)), "Methode")
        roh_perf = os.path.join(td, "perf.json")
        json.dump({"rows": [{"marketingMethod": "ORGANIC", "date": {"year": 2026, "month": 12, "day": 19}, "clicks": "2", "impressions": "172"}],
                   "nextPageToken": None}, open(roh_perf, "w", encoding="utf-8"))
        gleich("Merchant: rohe Antwort als Datei", merchant_leistung({"datei": roh_perf}, dt.date(2026, 12, 20))[0]["gratis_klicks_7t"], [2, 0])
        perf_token = os.path.join(td, "perf_token.json")
        json.dump({"rows": [], "nextPageToken": "x"}, open(perf_token, "w", encoding="utf-8"))
        wirft("Merchant: Leistungs-Datei mit nextPageToken", lambda: merchant_leistung({"datei": perf_token}, dt.date(2026, 12, 20)), "nextPageToken")
        wirft("Merchant-Angebote: Datei mit nextPageToken", lambda: merchant_angebote({"datei": perf_token}), "nextPageToken")
        ang = merchant_angebote(fx["angebote"])
        gleich("Merchant-Angebote: nur ORGANIC, je Titel", [r[2] for r in ang], [292, 243, 209, 63])
        wirft("Merchant-Angebote: kaputte ID", lambda: merchant_angebote([["shopify_zz_x", "t", "ORGANIC", 1, 0]]), "Angebots-ID")
        # --- GA4 ---
        kzt, tage, fen = ga4_tage(fx["tage"], [49748, 15948, 20], dt.date(2026, 12, 21))
        gleich("GA4: Bot-Tage 18.–20.12.", [t[0] for t in tage if t[4]], ["2026-12-18", "2026-12-19", "2026-12-20"])
        gleich("GA4: 14./15.12. ohne Urteil (zu wenige Vortage)", [t[4] for t in tage[:3]], [None, None, None])
        gleich("GA4: Kennzahlen 7 T", kzt, {"warenkoerbe_7t": 13, "bot_tage_7t": 3, "sekunden_je_sitzung_7t": 16.2})
        wirft("GA4: Quersumme ≠ totals", lambda: ga4_tage(fx["tage"], [49748, 15948, 21], dt.date(2026, 12, 21)), "Quersumme")
        wirft("GA4: Sitzungen 3 % neben totals", lambda: ga4_tage(fx["tage"], [50900, 15948, 20], dt.date(2026, 12, 21)), "Quersumme")
        wirft("GA4: Tag fehlt", lambda: ga4_tage(fx["tage"][:-1], [49748 - 21626, 15948 - 2119, 18], dt.date(2026, 12, 21)), "fehlen 2026-12-20")
        wirft("GA4: Tag nach gestern", lambda: ga4_tage(fx["tage"] + [["2026-12-21", 10, 100, 0]], [49385, 16048, 20], dt.date(2026, 12, 21)), "nach gestern")
        viele = [[f"2026-12-{10 + i:02d}", 100, 1500, 0] for i in range(7)] + [["2026-12-17", 400, 6000, 0]]
        gleich("Bot-Gegenprobe: viele Sitzungen mit normaler Aufmerksamkeit = kein Bot", bot_tage(viele)["2026-12-17"], False)
        wenig = [[f"2026-12-{10 + i:02d}", 100, 1500, 0] for i in range(7)] + [["2026-12-17", 120, 60, 0]]
        gleich("Bot-Gegenprobe: wenig Aufmerksamkeit bei normaler Menge = kein Bot", bot_tage(wenig)["2026-12-17"], False)
        welle = [[f"2026-12-{10 + i:02d}", 100, 1500, 0] for i in range(7)] + [["2026-12-17", 301, 30, 0]]
        gleich("Bot: 301 > 3 × 100 bei 0,1 s", bot_tage(welle)["2026-12-17"], True)
        gleich("Bot-Grenze: genau 3 × Median ist kein Bot", bot_tage(welle[:-1] + [["2026-12-17", 300, 30, 0]])["2026-12-17"], False)
        lang = [["d1", 100, 1500, 0], ["d2", 100, 1500, 0], ["d3", 100, 1500, 0], ["d4", 10000, 100, 0], ["d5", 10000, 100, 0], ["d6", 10000, 100, 0],
                ["d7", 400, 40, 0]]
        gleich("Bot: Bot-Tage verschieben den Median NICHT (d7 bleibt Bot)", bot_tage(lang)["d7"], True)
        k4 = ga4_kaeufe(fx["kaeufe"], [4, 137.38])
        wirft("GA4: Kauf-Quersumme", lambda: ga4_kaeufe(fx["kaeufe"], [4, 137.0]), "Quersumme")
        shop = shopify_block({"datei": fx["shop"]}, dt.date(2026, 12, 21))
        shop_alt = os.path.join(td, "shop_alt.json")
        json.dump(dict(json.load(open(fx["shop"], encoding="utf-8")), abruf_utc="2026-12-20T17:40:00Z"), open(shop_alt, "w", encoding="utf-8"))
        wirft("Shopify-Datei vom Vortag", lambda: shopify_block({"datei": shop_alt}, dt.date(2026, 12, 21)), "heute neu lesen")
        shop_kurz = os.path.join(td, "shop_kurz.json")
        json.dump(dict(json.load(open(fx["shop"], encoding="utf-8")), ab="2026-12-15"), open(shop_kurz, "w", encoding="utf-8"))
        wirft("Shopify: Bestellfenster zu kurz", lambda: shopify_block({"datei": shop_kurz}, dt.date(2026, 12, 21)), "zu kurz")
        gelesen = dt.datetime(2026, 12, 21, 17, 45, tzinfo=dt.timezone.utc)
        kk, liste_k, fremd = kaufabgleich(shop["bestellungen"], k4, gelesen)
        gleich("Kaufabgleich 21.12.: erwartet 3, gefunden 3, nicht messbar 3", (kk["bestellungen_erwartet"], kk["kaeufe_gefunden"], kk["kaeufe_doppelt"],
                                                                                kk["kaeufe_fremd"], kk["nicht_messbar"]), (3, 3, 0, 0, 3))
        gleich("Kaufabgleich: Status je Bestellung", [r[3] for r in liste_k], ["gefunden", "nicht messbar", "gefunden", "gefunden", "nicht messbar", "nicht messbar"])
        kk2, l2, _ = kaufabgleich(shop["bestellungen"], [k for k in k4 if k[0] != "19280024732039"], gelesen)
        gleich("Kaufabgleich: fehlender GA4-Kauf", (kk2["kaeufe_gefunden"], [r[0] for r in l2 if r[3] == "fehlt"]), (2, ["#1065"]))
        kk3, _, _ = kaufabgleich(shop["bestellungen"], k4 + [["19280024732039", "2026-12-16", 1, 19.71]], gelesen)
        gleich("Kaufabgleich: doppelt", kk3["kaeufe_doppelt"], 1)
        kk4, _, fr4 = kaufabgleich(shop["bestellungen"], k4 + [["99999999999999", "2026-12-18", 1, 10.0]], gelesen)
        gleich("Kaufabgleich: GA4-Kauf ohne Bestellung", (kk4["kaeufe_fremd"], fr4), (1, ["99999999999999"]))
        kk_alt, _, _ = kaufabgleich(shop["bestellungen"], k4 + [["88888888888888", "2026-12-01", 1, 5.0]], gelesen)
        gleich("Kaufabgleich: unbekannter GA4-Kauf vor dem 8-T-Fenster zählt nicht als fremd", kk_alt["kaeufe_fremd"], 0)
        kk5, _, _ = kaufabgleich(shop["bestellungen"], k4 + [["1065", "2026-12-16", 1, 19.71]], gelesen)
        gleich("Kaufabgleich: Zweitprobe Bestellnummer ohne # (zählt als doppelt)", kk5["kaeufe_doppelt"], 1)
        kk6, l6, _ = kaufabgleich(shop["bestellungen"], [], dt.datetime(2026, 12, 18, 9, 0, tzinfo=dt.timezone.utc))
        gleich("Kaufabgleich: Bestellung < 48 h ist offen, nicht fehlend", ([r[3] for r in l6 if r[0] == "#1065"], kk6["kaeufe_gefunden"], kk6["bestellungen_erwartet"]),
               (["offen (< 48 h)"], 0, 2))
        gleich("Shop-App nie messbar", ist_messbar({"quelle": "3890849", "landeseite_host": "luxestyle.ch"}), False)
        gleich("Kasse auf shop.app nie messbar", ist_messbar({"quelle": "web", "landeseite_host": "shop.app"}), False)
        gleich("Entwurf mit Sitzung auf luxestyle.ch messbar", ist_messbar({"quelle": "shopify_draft_order", "landeseite_host": "luxestyle.ch"}), True)
        # --- ganzer Stand ---
        sperren_aus = os.path.join(td, "sperren_aus.json")
        frag["abruf_utc"] = "2026-12-21T17:30:00Z"
        json.dump(frag, open(sperren_aus, "w", encoding="utf-8"))
        st = stand_bauen(_roh_stand(fx, sperren_aus), JETZT)
        gleich("Stand: Merchant-Kennzahlen", st["merchant"]["kennzahlen"], {"konto_probleme": 0, "abgelehnt_lebend": 2, "abgelehnt_lebend_de": 1,
                                                                            "gratis_klicks_7t": [3, 20], "gratis_impr_7t": [993, 715], "bezahlt_klicks_7t": [83, 97],
                                                                            "versand_veraltet_prozent": 46.0, "feed_sprachen": 3})
        gleich("Stand: GA4-Kennzahlen", st["ga4"]["kennzahlen"], {"bestellungen_erwartet": 3, "kaeufe_gefunden": 3, "kaeufe_doppelt": 0, "kaeufe_fremd": 0,
                                                                  "nicht_messbar": 3, "warenkoerbe_7t": 13, "sekunden_je_sitzung_7t": 16.2, "bot_tage_7t": 3})
        gleich("Stand: je Quelle genau 8 Kennzahlen", [len(st[q]["kennzahlen"]) for q in ("merchant", "gsc", "ga4")], [8, 8, 8])
        p_tl_heute = _gsc_datei(td, "tl_heute.json", ("date", "country"), "2026-11-24", "2026-12-21", [], False)
        p_se_heute = _gsc_datei(td, "se_heute.json", ("page",), "2026-11-24", "2026-12-21", [], False)
        p_aq_anders = _gsc_datei(td, "aq_anders.json", ("query", "page"), "2026-11-20", "2026-12-17", [], False)
        for name, ueber, teil in (
                ("fremdes Feld oben", {"extra": 1}, "unbekannte Felder"),
                ("fremdes Feld Merchant", {"merchant__extra": 1}, "unbekannte Felder"),
                ("datum ≠ Tag von gelesen_utc", {"datum": "2026-12-20"}, "UTC-Tag"),
                ("gelesen_utc ohne Zone", {"gelesen_utc": "2026-12-21T17:45:00"}, "Zeitzone"),
                ("gelesen_utc in der Zukunft", {"gelesen_utc": "2026-12-21T18:06:00Z"}, "Zukunft"),
                ("quelle fehlt für gelieferte Quelle", {"quelle__gsc": _WEG}, "quelle.gsc"),
                ("Zahl mit Einheit", {"merchant__konto_probleme": "0 Stück"}, "ganze Zahl"),
                ("Prozent > 100", {"merchant__versand_veraltet_prozent": 146}, "über 100"),
                ("Wahrheitswert statt Zahl", {"merchant__konto_probleme": True}, "ganze Zahl"),
                ("Sperren-Datei von gestern", {"merchant__sperren": {"datei": fx["s1"]}}, "--merchant-sperren"),
                ("GSC-Fenster bis heute", {"gsc__tage_land": [p_tl_heute], "gsc__seiten": [p_se_heute], "gsc__anfrage_seite": _WEG, "gsc__seiten_7t": _WEG,
                                           "gsc__seiten_vorwoche": _WEG}, "nicht vor dem Stand"),
                ("anfrage_seite mit anderem Fenster", {"gsc__anfrage_seite": [p_aq_anders]}, "gsc.anfrage_seite: Fenster"),
                ("seiten_7t ohne Vorwoche", {"gsc__seiten_vorwoche": _WEG}, "nur zusammen"),
                ("Merchant ohne sperren-Feld", {"merchant__sperren": _WEG}, "merchant.sperren fehlt")):
            wirft(f"Stand abgelehnt: {name}", lambda u=ueber: stand_bauen(_roh_stand(fx, sperren_aus, **u), JETZT), teil)
        alt_sperren = os.path.join(td, "sperren_alt.json")
        json.dump(dict(frag, abruf_utc="2026-12-20T17:30:00Z"), open(alt_sperren, "w", encoding="utf-8"))
        wirft("Stand abgelehnt: Sperren-Abruf vom Vortag", lambda: stand_bauen(_roh_stand(fx, alt_sperren), JETZT), "heute neu lesen")
        st_fehlt = stand_bauen(_roh_stand(fx, sperren_aus, gsc={"fehlt": "OpenSEO nicht erreichbar"}, quelle__gsc=_WEG), JETZT)
        gleich("Quelle mit «fehlt» wird angenommen", st_fehlt["gsc"], {"fehlt": "OpenSEO nicht erreichbar"})
        st_ohne_shop = stand_bauen(_roh_stand(fx, sperren_aus, shopify={"fehlt": "kein Token"}, quelle__shopify=_WEG), JETZT)
        gleich("ohne Shopify: Kauf-Kennzahlen unbekannt", st_ohne_shop["ga4"]["kennzahlen"]["bestellungen_erwartet"], None)
        st_null = stand_bauen(_roh_stand(fx, sperren_aus, merchant__sperren=None), JETZT)
        gleich("sperren null: lebend unbekannt", st_null["merchant"]["kennzahlen"]["abgelehnt_lebend"], None)
        doppelfeld = os.path.join(td, "doppelfeld.json")
        open(doppelfeld, "w", encoding="utf-8").write('{"datum": "2026-12-21", "datum": "2026-12-20"}')
        wirft("doppeltes Feld im JSON", lambda: stand_laden(doppelfeld), "Feld doppelt")
        # --- Regeln (Schwellen, Vorzeichen) ---
        def mit(st0, **k):
            s = json.loads(json.dumps(st0))
            for pfad, wert in k.items():
                q, feld = pfad.split("__")
                s[q]["kennzahlen"][feld] = wert
            return s
        w, h = regeln(st, None, JETZT)
        gleich("Regeln 21.12.: nur der Gratis-Klick-Einbruch", w, ["Gratis-Klick-Einbruch 3 statt 20"])
        gleich("Hinweis Bot-Welle", h, ["Bot-Welle 3 T"])
        gleich("Gratis: 4 statt 10 schlägt an", regeln(mit(st, merchant__gratis_klicks_7t=[4, 10]), None, JETZT)[0], ["Gratis-Klick-Einbruch 4 statt 10"])
        gleich("Gratis: genau die Hälfte (5 statt 10) schlägt nicht an", regeln(mit(st, merchant__gratis_klicks_7t=[5, 10]), None, JETZT)[0], [])
        gleich("Gratis: Vorwoche 9 ist Rauschen", regeln(mit(st, merchant__gratis_klicks_7t=[0, 9]), None, JETZT)[0], [])
        gleich("Gratis: Anstieg schlägt nicht an (Vorzeichen)", regeln(mit(st, merchant__gratis_klicks_7t=[20, 3]), None, JETZT)[0], [])
        gleich("Suche: 42 statt 60 = genau 70 % → kein Alarm", regeln(st, None, JETZT)[0], ["Gratis-Klick-Einbruch 3 statt 20"])
        gleich("Suche: 41 statt 60 schlägt an", regeln(mit(st, merchant__gratis_klicks_7t=[20, 20], gsc__klicks_7t=[41, 60]), None, JETZT)[0],
               ["Such-Klick-Einbruch 41 statt 60"])
        gleich("Suche: 10 statt 24 (< 70 %, aber nur 14 weniger) → kein Alarm",
               regeln(mit(st, merchant__gratis_klicks_7t=[20, 20], gsc__klicks_7t=[10, 24]), None, JETZT)[0], [])
        gleich("Suche: Anstieg schlägt nicht an", regeln(mit(st, merchant__gratis_klicks_7t=[20, 20], gsc__klicks_7t=[90, 40]), None, JETZT)[0], [])
        gleich("Konto-Probleme", regeln(mit(st, merchant__gratis_klicks_7t=[20, 20], merchant__konto_probleme=2), None, JETZT)[0], ["Merchant-Konto 2 Problem(e)"])
        ruhig = mit(st, merchant__gratis_klicks_7t=[20, 20])
        gleich("ruhiger Tag: keine Warnung", regeln(ruhig, None, JETZT)[0], [])
        gleich("Alter 36 h: noch keine Warnung", regeln(ruhig, None, dt.datetime(2026, 12, 23, 5, 45, tzinfo=dt.timezone.utc))[0], [])
        gleich("Alter 37 h: Warnung", regeln(ruhig, None, dt.datetime(2026, 12, 23, 6, 45, tzinfo=dt.timezone.utc))[0], ["Stand 37 h alt"])
        gleich("Quelle fehlt", regeln(dict(ruhig, gsc={"fehlt": "x"}), None, JETZT)[0], ["Search Console fehlt (x)"])
        gleich("Sperren ohne Shop", regeln(mit(ruhig, merchant__abgelehnt_lebend=None), None, JETZT)[0], ["Merchant-Sperren ohne Shop-Abgleich"])
        alt_gsc = json.loads(json.dumps(ruhig))
        alt_gsc["gsc"]["fenster_28t"] = ["2026-11-18", "2026-12-15"]
        gleich("Suche-Daten 6 T alt", regeln(alt_gsc, None, JETZT)[0], ["Suche-Daten nur bis 2026-12-15"])
        alt_gsc["gsc"]["fenster_28t"] = ["2026-11-19", "2026-12-16"]
        gleich("Suche-Daten 5 T alt: noch ok", regeln(alt_gsc, None, JETZT)[0], [])
        kauf = json.loads(json.dumps(ruhig))
        kauf["ga4"]["kennzahlen"].update(kaeufe_gefunden=2, kaeufe_doppelt=1, kaeufe_fremd=1)
        kauf["ga4"]["kaufabgleich"][2][3] = "fehlt"
        kauf["ga4"]["kaufabgleich"][3][3] = "doppelt"
        gleich("GA4: fehlt + doppelt + fremd", regeln(kauf, None, JETZT)[0], ["GA4 ohne Kauf #1065", "GA4 doppelt #1066", "GA4-Kauf ohne Bestellung (1)"])
        gleich("Kaufabgleich ohne Shopify", regeln(mit(ruhig, ga4__bestellungen_erwartet=None), None, JETZT)[0], ["Kaufabgleich ohne Shopify"])
        vor = json.loads(json.dumps(ruhig))
        vor["datum"] = "2026-12-20"
        neu_k = json.loads(json.dumps(ruhig))
        neu_k["merchant"]["klassen"]["image_too_small"] = {"de": 3, "fr": 2, "it": 0, "produkte": 4, "pids": ["9"]}
        gleich("neuer Ablehnungsgrund mit 5 de/fr", regeln(neu_k, vor, JETZT)[0], ["neuer Ablehnungsgrund image_too_small (5 de/fr)"])
        neu_k["merchant"]["klassen"]["image_too_small"] = {"de": 4, "fr": 0, "it": 9, "produkte": 4, "pids": ["9"]}
        gleich("neuer Grund mit 4 de/fr (it zählt nicht) → kein Alarm", regeln(neu_k, vor, JETZT)[0], [])
        zu = json.loads(json.dumps(ruhig))
        zu["merchant"]["klassen"]["image_unwanted_overlays"]["de"] += 5
        gleich("Zuwachs +5 in bestehender Klasse", regeln(zu, vor, JETZT)[0], ["Ablehnungen image_unwanted_overlays +5"])
        zu["merchant"]["klassen"]["image_unwanted_overlays"]["de"] -= 1
        gleich("Zuwachs +4 → kein Alarm", regeln(zu, vor, JETZT)[0], [])
        gleich("ohne Vortag kein Klassenvergleich", regeln(neu_k, None, JETZT)[0], [])
        spr = json.loads(json.dumps(ruhig))
        spr["merchant"]["sprachen"] = ["de", "fr"]
        gleich("Feed-Sprachen geändert", regeln(ruhig, spr, JETZT)[0], ["Feed-Sprachen de,fr → de,fr,it"])
        # --- Zeile ---
        z0 = zeile_bauen(st, None, *regeln(st, None, JETZT))
        gleich("Zeile 21.12. (erster Stand)", z0, f"{WARN} GOOGLE-DATEN: Gratis-Klick-Einbruch 3 statt 20 · Merchant 2 abgelehnt (de 1, Vortag fehlt) · "
                                              f"Gratis-Klicks 7 T 3 ({MINUS}85 %) · Suche 42 Klicks/7 T ({MINUS}30 %) · GA4 3 Käufe gegen 3 Bestellungen "
                                              "(Bot-Welle 3 T) · Stand 2026-12-21")
        vor2 = json.loads(json.dumps(st))
        vor2["datum"] = "2026-12-19"
        vor2["merchant"]["kennzahlen"]["abgelehnt_lebend"] = 5
        enthaelt("Zeile: Vergleich mit älterem Stand nennt das Datum", zeile_bauen(st, vor2, [], []), f"(de 1, {MINUS}3 seit 19.12.)")
        vor2["datum"] = "2026-12-20"
        enthaelt("Zeile: Vergleich mit dem Vortag", zeile_bauen(st, vor2, [], []), f"(de 1, {MINUS}3) ·")
        gleich("Prozent bei Vorwoche 0", (_prozent([0, 0]), _prozent([3, 0]), _prozent([30, 20])), ("±0 %", "Vorwoche 0", "+50 %"))
        enthaelt("Zeile: fehlende Quellen", zeile_bauen(dict(st, gsc={"fehlt": "x"}, ga4={"fehlt": "y"}), None, [], []), "Suche ? · GA4 ? · Stand")
        # --- Arbeitslisten ---
        sp_leer = {"eingefroren": {"16592643817863": ("2027-01-18", "T0")}, "impr90": {"15427283157377"}, "koll_versuch": {"versuch-koll"},
                   "koll_seo": {"rucksaecke"}, "fehlt": []}
        L = listen_rechnen(st, None, sp_leer)
        gleich("Titel Suche: Kandidaten (entgangen ≥ 1)", [(r[1], r[5], r[6]) for r in L["titel_suche"]],
               [("wanderschuhe herren", 20.7, "frei"), ("rizinusöl wickel", 2.1, "nur Liste"), ("versuch", 2.0, "gesperrt")])
        gleich("Titel Merchant: ≥ 150 Impr. und < 1 % (nur Gratis)", [(r[0], r[1], r[2]) for r in L["titel_merchant"]], [("16789755593095", 209, 0)])
        gleich("Titelversionen: Rizinus, beste zuerst, eingefroren", (L["versionen"][0][0], L["versionen"][0][1][0][2], L["versionen"][0][2]),
               ("16592643817863", 17, "gesperrt"))
        gleich("Verlierer: Yoga (Impr.) und Powerbanks (Klicks), Tasse nicht", [r[0] for r in L["verlierer"]], ["/collections/yoga", "/collections/powerbanks"])
        gleich("Landeseiten: ohne Abgraser, ohne < 30, mit Klasse", [(r[0], r[4][:5]) for r in L["landeseiten"]],
               [("/collections/premium-schmuck", "Klick"), ("/collections/uhren-auswahl", "Seite")])
        gleich("Status: Kollektion im koll_seo-Plan bis 06.01.", status_seite("https://luxestyle.ch/collections/rucksaecke", "2026-12-21", sp_leer)[0], "gesperrt")
        gleich("Status: Sperre abgelaufen", status_seite("https://luxestyle.ch/collections/rucksaecke", "2027-01-07", sp_leer)[0], "frei")
        gleich("Status: fehlende Sperrquelle → nur Liste", status_seite("https://luxestyle.ch/collections/x", "2026-12-21",
                                                                         dict(sp_leer, fehlt=["kollektionstexte-1207/zuteilung.json"]))[0], "nur Liste")
        gleich("Status: Produkt nach dem Titel-Auftrag frei", status_seite("https://luxestyle.ch/fr/products/x", "2027-01-20", sp_leer)[0], "frei")
        gleich("Status: Impressionen-Schonung bis 28.12.", status_produkt("15427283157377", "2026-12-21", sp_leer)[0], "gesperrt")
        gleich("Status: Produkt bei unvollständiger Sperrliste nie frei", status_produkt("1", "2027-01-20", dict(sp_leer, fehlt=["_seo_titel_einfrieren.tsv"]))[0], "nur Liste")
        md, _ = arbeit_markdown(st, None, sp_leer)
        enthaelt("Arbeitsliste nennt Wanderschuhe", md, "| /collections/wanderschuhe-trekking | wanderschuhe herren | 1381 | 0 | 10.5 | 20.7 | frei |")
        enthaelt("Arbeitsliste ist idempotent", arbeit_markdown(st, None, sp_leer)[0] == md, "True")
        enthaelt("Arbeitsliste ohne Wochendaten sagt es", arbeit_markdown(dict(st, gsc=dict(st["gsc"], woche=None)), None, sp_leer)[0], "wöchentlich, montags")

        # --- Datei: Ledger, Tagesdatei, Kopie an anderem Pfad ---
        echt_ledger = os.path.join(BAUM, "dropship", "_google_daten.tsv")

        def abdruck(p):
            return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None

        vorher = (abdruck(echt_ledger), abdruck(os.path.join(BAUM, "dropship", "_merchant_sperren_stand.json")))
        kopie = os.path.join(td, "kopie", "tools", "google_daten_stand.py")
        os.makedirs(os.path.dirname(kopie))
        shutil.copy(os.path.abspath(__file__), kopie)
        roh_datei = os.path.join(td, "stand.json")
        json.dump(_roh_stand(fx, sperren_aus), open(roh_datei, "w", encoding="utf-8"), ensure_ascii=False)
        schlecht = os.path.join(td, "schlecht.json")
        json.dump(_roh_stand(fx, sperren_aus, ga4__tage_summe=[1, 2, 3]), open(schlecht, "w", encoding="utf-8"), ensure_ascii=False)

        def lauf(*args, **umgebung):
            env = {k: v for k, v in os.environ.items() if not k.startswith("GOOGLE_DATEN_")}
            env["GOOGLE_DATEN_JETZT"] = "2026-12-21T18:00:00Z"
            env.update(umgebung)
            r = subprocess.run([sys.executable, "-I", kopie] + list(args), capture_output=True, text=True, timeout=60, env=env)
            return r.returncode, (r.stdout + r.stderr).strip()

        ziel = os.path.join(td, "kopie", "dropship")
        rc, aus = lauf("--pfad")
        neben_sich = (rc, aus) == (0, ziel)
        gleich("Kopie: würde NEBEN sich schreiben (dropship/ unter ihrem Baum), nicht ins echte Repo", (rc, aus), (0, ziel))
        woanders = os.path.join(td, "woanders")
        gleich("Kopie: GOOGLE_DATEN_ORDNER lenkt um", lauf("--pfad", GOOGLE_DATEN_ORDNER=woanders), (0, woanders))
        if neben_sich:
            l_kopie = os.path.join(ziel, "_google_daten.tsv")
            rc, aus = lauf("--zeile")
            gleich("Kopie ohne Ledger: --zeile Exit 0 und «unklar»", (rc, aus.startswith(f"{WARN} GOOGLE-DATEN: unklar (kein Ledger")), (0, True))
            gleich("Kopie: Warnzeichen mit Variationsselektor (wie alle Ampelzeilen)", aus[:2], "\u26a0\ufe0f")
            gleich("Kopie: --zeile legt nichts an", os.path.exists(ziel), False)
            rc, aus = lauf("--eintragen", schlecht)
            gleich("Kopie: Quersumme falsch → Exit 2, nichts geschrieben", (rc, os.path.exists(l_kopie)), (2, False))
            enthaelt("Kopie: die Ablehnung nennt den Grund", aus, "Quersumme")
            rc, aus = lauf("--eintragen", roh_datei, "--trocken")
            gleich("Kopie: --trocken schreibt nichts", (rc, os.path.exists(l_kopie)), (0, False))
            rc, aus = lauf("--eintragen", roh_datei)
            gleich("Kopie: --eintragen schreibt, Exit 0", (rc, os.path.exists(l_kopie), os.path.exists(os.path.join(ziel, "google-daten", "2026-12-21.json"))), (0, True, True))
            enthaelt("Kopie: --eintragen meldet «neu»", aus, "2026-12-21 neu")
            gleich("Kopie: kein halbes Schreiben bleibt liegen", (sorted(os.listdir(ziel)), sorted(os.listdir(os.path.join(ziel, "google-daten")))),
                   (["_google_daten.tsv", "google-daten"], ["2026-12-21.json"]))
            erster = (abdruck(l_kopie), abdruck(os.path.join(ziel, "google-daten", "2026-12-21.json")))
            rc, aus = lauf("--eintragen", roh_datei)
            gleich("Kopie: derselbe Stand noch einmal → Byte für Byte gleich", (rc, abdruck(l_kopie), abdruck(os.path.join(ziel, "google-daten", "2026-12-21.json"))),
                   (0,) + erster)
            enthaelt("Kopie: zweiter Lauf meldet «unverändert»", aus, "2026-12-21 unverändert")
            rc, aus = lauf("--zeile")
            gleich("Kopie: --zeile liest den Stand", (rc, aus), (0, z0))
            rc, aus = lauf("--bericht")
            gleich("Kopie: --bericht Exit 1 bei ⚠️", rc, 1)
            enthaelt("Kopie: --bericht zeigt den Kaufabgleich", aus, "#1063 gefunden")
            rc, aus = lauf("--zeile", GOOGLE_DATEN_JETZT="2026-12-23T07:00:00Z")
            gleich("Kopie: 37 h später meldet --zeile den alten Stand, Exit 0", (rc, aus.startswith(f"{WARN} GOOGLE-DATEN: Stand 37 h alt")), (0, True))
            rc, aus = lauf("--zeile", GOOGLE_DATEN_JETZT="2026-12-21T17:00:00Z")
            gleich("Kopie: Stempel in der Zukunft → unklar", aus.startswith(f"{WARN} GOOGLE-DATEN: unklar (Stand"), True)
            rc, aus = lauf("--arbeitslisten")
            gleich("Kopie: --arbeitslisten Exit 0, Datei da", (rc, os.path.exists(os.path.join(ziel, "google-daten", "arbeit_2026-12-21.md"))), (0, True))
            enthaelt("Kopie: Arbeitsliste nennt die fehlende Sperrliste (fail-closed)", open(os.path.join(ziel, "google-daten", "arbeit_2026-12-21.md"), encoding="utf-8").read(),
                     "Sperrliste unvollständig")
            erst_md = abdruck(os.path.join(ziel, "google-daten", "arbeit_2026-12-21.md"))
            rc, aus = lauf("--arbeitslisten")
            gleich("Kopie: Arbeitsliste idempotent", (rc, abdruck(os.path.join(ziel, "google-daten", "arbeit_2026-12-21.md")), "unverändert" in aus), (0, erst_md, True))
            tag = os.path.join(ziel, "google-daten", "2026-12-21.json")
            text = open(tag, encoding="utf-8").read()
            open(tag, "w", encoding="utf-8").write(text.replace('"konto_probleme": 0', '"konto_probleme": 1'))
            rc, aus = lauf("--zeile")
            gleich("Kopie: Tagesdatei von Hand geändert → unklar (Prüfsumme)", aus.startswith(f"{WARN} GOOGLE-DATEN: unklar (Tagesdatei 2026-12-21.json passt nicht"), True)
            rc, aus = lauf("--eintragen", roh_datei)
            enthaelt("Kopie: erneutes Eintragen heilt die Tagesdatei", aus, "2026-12-21 ersetzt")
            os.remove(tag)
            rc, aus = lauf("--zeile")
            gleich("Kopie: Tagesdatei fehlt → unklar", aus.startswith(f"{WARN} GOOGLE-DATEN: unklar (Tagesdatei 2026-12-21.json fehlt"), True)
            rc, aus = lauf("--eintragen", roh_datei)
            ledger_ok = open(l_kopie, encoding="utf-8").read()
            open(l_kopie, "w", encoding="utf-8").write(ledger_ok + "kaputt\tzeile\n")
            rc, aus = lauf("--zeile")
            gleich("Kopie: kaputte Ledger-Zeile → unklar", aus.startswith(f"{WARN} GOOGLE-DATEN: unklar (Ledger Zeile"), True)
            kaputt = abdruck(l_kopie)
            rc, aus = lauf("--eintragen", roh_datei)
            gleich("Kopie: kaputtes Ledger wird nicht überschrieben (Exit 2)", (rc, abdruck(l_kopie)), (2, kaputt))
            open(l_kopie, "w", encoding="utf-8").write(ledger_ok.replace("datum\tgelesen_utc", "tag\tgelesen_utc", 1))
            gleich("Kopie: fremde Kopfzeile → unklar", lauf("--zeile")[1].startswith(f"{WARN} GOOGLE-DATEN: unklar (Ledger mit fremder"), True)
            open(l_kopie, "w", encoding="utf-8").write("\t".join(SPALTEN) + "\n")
            gleich("Kopie: nur Kopfzeile → unklar (leer)", lauf("--zeile")[1].startswith(f"{WARN} GOOGLE-DATEN: unklar (Ledger leer"), True)
            open(l_kopie, "w", encoding="utf-8").write(ledger_ok + ledger_ok.strip().split("\n")[-1] + "\n")
            gleich("Kopie: doppeltes Datum im Ledger → unklar", lauf("--zeile")[1].startswith(f"{WARN} GOOGLE-DATEN: unklar (Ledger: 2026-12-21 doppelt"), True)
            os.remove(l_kopie)
            rc, aus = lauf("--merchant-sperren", os.path.join(td, "frag.json"), fx["s1"], fx["s2"], "--ohne-shop")
            gleich("Kopie: --merchant-sperren --ohne-shop schreibt Fragment + Stand-Datei neben sich",
                   (rc, os.path.exists(os.path.join(td, "frag.json")), os.path.exists(os.path.join(ziel, "_merchant_sperren_stand.json"))), (0, True, True))
            stand_k = json.load(open(os.path.join(ziel, "_merchant_sperren_stand.json"), encoding="utf-8"))
            gleich("Kopie: Stand-Datei im bestehenden Format", (sorted(stand_k), sorted(stand_k["angebote"][0])),
                   (["angebote", "quelle", "stand", "zeilen"], ["codes", "codes_je_sprache", "pid", "sprachen", "titel", "vid"]))
            rc, aus = lauf("--merchant-sperren", os.path.join(td, "frag2.json"), fx["s1"], "--ohne-shop")
            gleich("Kopie: unvollständige Sperrliste → Exit 2, kein Fragment", (rc, os.path.exists(os.path.join(td, "frag2.json"))), (2, False))
            rc, aus = lauf("--gibtesnicht")
            gleich("Kopie: unbekanntes Argument → Exit 2", rc, 2)
    nachher = (abdruck(echt_ledger), abdruck(os.path.join(BAUM, "dropship", "_merchant_sperren_stand.json")))
    gleich("echtes Ledger und echte Sperren-Stand-Datei Byte für Byte unverändert", nachher, vorher)
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK ({zaehler[0]} Prüfungen, davon die Befehle an einer Kopie an einem anderen Pfad)")
    return 0


# ---------- Mutationsprobe ----------
ECHT_MARKE = "<<ECHTER_BAUM>>"

MUTATIONEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× im PROGRAMMCODE stehen (nicht in Selbsttest/Fixture/Mutationsprobe)
    # Search Console
    ("Überlappung wird nicht abgeschnitten", "        zeilen += d[\"rows\"][weg:]", "        zeilen += d[\"rows\"]"),
    ("doppelte Zeile wird hingenommen", "        if k in gesehen:\n            raise Fehler(f\"{was}: Zeile doppelt", "        if False:\n            raise Fehler(f\"{was}: Zeile doppelt"),
    ("Lücke wird hingenommen", "        if s > bisher:\n            raise Fehler(f\"{was}: {os.path.basename(pfad)} beginnt", "        if False:\n            raise Fehler(f\"{was}: {os.path.basename(pfad)} beginnt"),
    ("hasMore=true der letzten Datei wird hingenommen", "    if letzte.get(\"hasMore\") and ende is None:", "    if False:"),
    ("verschiedene Fenster werden hingenommen", "    if len(fenster) != 1:", "    if False:"),
    ("dimensions werden nicht geprüft", "        if list(d.get(\"dimensions\") or []) != list(dims):", "        if False:"),
    ("28-T-Fenster wird nicht geprüft", "    if (b - v).days != 27:", "    if False:"),
    ("Vorwoche wird zur 7-T-Woche gezählt", "        if tag >= w7:\n            k7, i7", "        if tag >= w0:\n            k7, i7"),
    ("CH-Anteil zählt alle Länder", "        if land == \"che\":", "        if True:"),
    ("Seiten mit Parametern zählen einzeln", "        je_seite[_url_norm(z[\"keys\"][0])] += z[\"klicks\"]", "        je_seite[z[\"keys\"][0]] += z[\"klicks\"]"),
    ("Gratis-Eintrag-Link wird nicht erkannt", "        if \"utm_campaign=sag_organic\" in z[\"keys\"][0]:", "        if False:"),
    ("Sprach-Zwillinge werden nicht zusammengezählt", "    return re.sub(r\"^/(fr|it|en)(?=/|$)\", \"\", _pfad_von(url)) or \"/\"", "    return _pfad_von(url)"),
    ("Titelzeilen ohne Impressionen-Grenze", "        if impr >= TITEL_MIN_IMPR and pos is not None and pos <= TITEL_MAX_POS:", "        if pos is not None and pos <= TITEL_MAX_POS:"),
    ("Titelzeilen ohne Positionsgrenze", "        if impr >= TITEL_MIN_IMPR and pos is not None and pos <= TITEL_MAX_POS:", "        if impr >= TITEL_MIN_IMPR and pos is not None:"),
    ("Vorwoche muss nicht anschliessen", "    if _tag(ab) + dt.timedelta(days=1) != _tag(nv):", "    if False:"),
    # Merchant
    ("Sperren: letzte Seite mit Token wird hingenommen", "        if letzte and d[\"nextPageToken\"]:", "        if False:"),
    ("Sperren: doppelte Seite wird hingenommen", "    if doppelt:\n        raise Fehler(f\"Zeile doppelt", "    if False:\n        raise Fehler(f\"Zeile doppelt"),
    ("Kurzzeilen: Zeilenzahl wird nicht geprüft", "    if kopf[0] != len(zeilen):", "    if False:"),
    ("Sperren: Draft gilt als lebend", "    if p[\"status\"] != \"ACTIVE\":\n        return \"draft\"", "    if False:\n        return \"draft\""),
    ("Sperren: ohne Google-Kanal gilt als lebend", "    return \"lebend\" if p.get(\"onG\") else \"ohneG\"", "    return \"lebend\""),
    ("Sperren: tote Variante gilt als lebend", "    if not p or vid not in p[\"vids\"]:", "    if not p:"),
    ("Sperren: Nur-Anzeigen-Sperre zählt mit", "        return {c for c, ziele in codes.items() if FREE in ziele}", "        return set(codes)"),
    ("Sperren: de zählt jede Sprache", "            if gratis(a[\"je_sprache\"].get(\"de\", {})):", "            if True:"),
    ("Leistung: Tag nach gestern wird angenommen", "        if not w0 <= tag <= gestern:", "        if False:"),
    ("Leistung: doppelter Tag wird angenommen", "        if (tag, methode) in gesehen:", "        if False:"),
    ("Leistung: ADS zählen als gratis", "    g, a = summe[\"ORGANIC\"], summe[\"ADS\"]", "    g, a = summe[\"ADS\"], summe[\"ADS\"]"),
    ("Angebote: bezahlte Zeilen zählen mit", "        if z[2] != \"ORGANIC\":\n            continue", "        if False:\n            continue"),
    ("Sperren-Abruf von gestern wird angenommen", "        if _zeit(sp[\"abruf_utc\"], \"sperren.abruf_utc\").date() != datum:", "        if False:"),
    # GA4 / Shopify
    ("GA4: Quersumme wird nicht geprüft", "    if abs(ist[0] - soll[0]) > max(2, 0.02 * soll[0]) or abs(ist[1] - soll[1]) > 0.5 or ist[2] != soll[2]:", "    if False:"),
    ("GA4: Sitzungen ohne Toleranzgrenze", "    if abs(ist[0] - soll[0]) > max(2, 0.02 * soll[0]) or", "    if abs(ist[0] - soll[0]) > max(2, 0.2 * soll[0]) or"),
    ("GA4: fehlender Tag wird hingenommen", "    if fehlen:\n        raise Fehler(f\"ga4.tage: es fehlen", "    if False:\n        raise Fehler(f\"ga4.tage: es fehlen"),
    ("Bot: Aufmerksamkeit wird nicht geprüft", "            urteil[d] = sitz > BOT_FAKTOR * median and (sek / sitz if sitz else 0.0) < BOT_SEKUNDEN", "            urteil[d] = sitz > BOT_FAKTOR * median"),
    ("Bot: Menge wird nicht geprüft", "            urteil[d] = sitz > BOT_FAKTOR * median and (sek / sitz if sitz else 0.0) < BOT_SEKUNDEN", "            urteil[d] = (sek / sitz if sitz else 0.0) < BOT_SEKUNDEN"),
    ("Bot: Grenze schon bei genau 3 ×", "            urteil[d] = sitz > BOT_FAKTOR * median and", "            urteil[d] = sitz >= BOT_FAKTOR * median and"),
    ("Bot: Bot-Tage verschieben den Median", "        if not urteil[d]:\n            ruhig.append(sitz)", "        ruhig.append(sitz)"),
    ("Sekunden je Sitzung zählt Bot-Tage mit", "    ruhig = [z for z in letzte if not urteil[z[0]]]", "    ruhig = letzte"),
    ("Kauf-Quersumme wird nicht geprüft", "    if sum(z[2] for z in out) != n or abs(sum(z[3] for z in out) - betrag) > 0.05:", "    if False:"),
    ("Shop-App gilt als messbar", "    return b[\"quelle\"] in (\"web\", \"shopify_draft_order\") and (b[\"landeseite_host\"] or \"\").endswith(\"luxestyle.ch\")",
     "    return b[\"quelle\"] in (\"web\", \"shopify_draft_order\", \"3890849\") and (b[\"landeseite_host\"] or \"\").endswith(\"luxestyle.ch\")"),
    ("shop.app-Kasse gilt als messbar", "    return b[\"quelle\"] in (\"web\", \"shopify_draft_order\") and (b[\"landeseite_host\"] or \"\").endswith(\"luxestyle.ch\")",
     "    return b[\"quelle\"] in (\"web\", \"shopify_draft_order\")"),
    ("junge Bestellung gilt als fehlend", "        elif e > reif:\n            status = \"offen (< 48 h)\"", "        elif False:\n            status = \"offen (< 48 h)\""),
    ("Zweitprobe Bestellnummer fehlt", "        nach[b[\"name\"].lstrip(\"#\")] = b", "        pass"),
    ("doppelter Kauf zählt nicht", "            kz[\"kaeufe_doppelt\"] += 1 if n > 1 else 0", "            kz[\"kaeufe_doppelt\"] += 0"),
    ("Kauf ohne Bestellung zählt nicht", "        elif von.date().isoformat() <= tag:\n            fremd.append(t)", "        elif False:\n            fremd.append(t)"),
    # Stand
    ("fremde Felder werden still übergangen", "    fremd = sorted(set(obj) - set(erlaubt))\n    if fremd:", "    fremd = sorted(set(obj) - set(erlaubt))\n    if False:"),
    ("doppeltes Feld: der letzte Wert gewinnt still", "        if k in d:\n            raise Fehler(f\"Feld doppelt", "        if False:\n            raise Fehler(f\"Feld doppelt"),
    ("Stempel in der Zukunft wird eingetragen", "    if gelesen > jetzt + dt.timedelta(minutes=ZUKUNFT_MIN):", "    if False:"),
    ("datum darf vom Lesetag abweichen", "    if gelesen.date() != datum:", "    if False:"),
    ("Zahl mit Prozent über 100 wird angenommen", "    if hoechstens is not None and wert > hoechstens:", "    if False:"),
    ("Wahrheitswert gilt als Zahl", "    if isinstance(wert, bool) or not isinstance(wert, (int, float)):\n        raise Fehler(f\"{feld}: «{wert}» ist keine ganze Zahl\")",
     "    if not isinstance(wert, (int, float)):\n        raise Fehler(f\"{feld}: «{wert}» ist keine ganze Zahl\")"),
    # Regeln und Zeile
    ("Gratis-Einbruch-Regel aus", "        if gk[1] >= GRATIS_MIN_VOR and gk[0] < GRATIS_FAKTOR * gk[1]:", "        if False:"),
    ("Gratis-Einbruch schon bei genau der Hälfte", "        if gk[1] >= GRATIS_MIN_VOR and gk[0] < GRATIS_FAKTOR * gk[1]:", "        if gk[1] >= GRATIS_MIN_VOR and gk[0] <= GRATIS_FAKTOR * gk[1]:"),
    ("Gratis-Einbruch ohne Mindestmenge", "        if gk[1] >= GRATIS_MIN_VOR and gk[0] < GRATIS_FAKTOR * gk[1]:", "        if gk[0] < GRATIS_FAKTOR * gk[1]:"),
    ("Such-Einbruch-Regel aus", "        if kl[0] < SUCHE_FAKTOR * kl[1] and kl[1] - kl[0] >= SUCHE_MIN_DIFF:", "        if False:"),
    ("Such-Einbruch ohne Mindestdifferenz", "        if kl[0] < SUCHE_FAKTOR * kl[1] and kl[1] - kl[0] >= SUCHE_MIN_DIFF:", "        if kl[0] < SUCHE_FAKTOR * kl[1]:"),
    ("Such-Einbruch schon bei genau 70 %", "        if kl[0] < SUCHE_FAKTOR * kl[1] and kl[1] - kl[0] >= SUCHE_MIN_DIFF:", "        if kl[0] <= SUCHE_FAKTOR * kl[1] and kl[1] - kl[0] >= SUCHE_MIN_DIFF:"),
    ("alter Stand wird nicht gemeldet", "    if alter > ALT_STUNDEN:", "    if False:"),
    ("alter Stand schon bei 36 h", "    if alter > ALT_STUNDEN:", "    if alter >= ALT_STUNDEN - 1:"),
    ("fehlende Quelle wird nicht gemeldet", "        if \"fehlt\" in st[q]:\n            warn.append(", "        if False:\n            warn.append("),
    ("Konto-Probleme werden nicht gemeldet", "        if k[\"konto_probleme\"]:", "        if False:"),
    ("neuer Ablehnungsgrund wird nicht gemeldet", "                if alt is None and n >= KLASSE_NEU_MIN:", "                if False:"),
    ("it-Feed zählt beim neuen Grund", "                n = w[\"de\"] + w[\"fr\"]\n", "                n = w[\"de\"] + w[\"fr\"] + w[\"it\"]\n"),
    ("Zuwachs wird nicht gemeldet", "                elif alt is not None and n - n0 >= KLASSE_ZUWACHS_MIN:", "                elif False:"),
    ("Feed-Sprachen werden nicht verglichen", "        if vm and m[\"sprachen\"] is not None and vm.get(\"sprachen\") is not None and m[\"sprachen\"] != vm[\"sprachen\"]:", "        if False:"),
    ("Suche-Daten-Alter wird nicht geprüft", "        if _tag(g[\"fenster_28t\"][1]) < _tag(st[\"datum\"]) - dt.timedelta(days=GSC_LAG_TAGE):", "        if False:"),
    ("GA4 ohne Kauf wird nicht gemeldet", "            if k[\"kaeufe_gefunden\"] < k[\"bestellungen_erwartet\"]:", "            if False:"),
    ("GA4 doppelt wird nicht gemeldet", "            if k[\"kaeufe_doppelt\"]:", "            if False:"),
    ("GA4-Kauf ohne Bestellung wird nicht gemeldet", "            if k[\"kaeufe_fremd\"]:", "            if False:"),
    ("Kaufabgleich ohne Shopify schweigt", "            warn.append(\"Kaufabgleich ohne Shopify\")", "            pass"),
    ("Sperren ohne Shop schweigen", "            warn.append(\"Merchant-Sperren ohne Shop-Abgleich\")", "            pass"),
    ("Vorzeichen im Prozent vertauscht", "    p = round(100.0 * (j - v) / v)", "    p = round(100.0 * (v - j) / v)"),
    # Ablage und Befehle
    ("Prüfsumme der Tagesdatei wird nicht geprüft", "    if sha16(text) != zeile[\"tagesdatei_sha\"]:", "    if False:"),
    ("fehlende Tagesdatei wird nicht bemerkt", "    if not os.path.exists(p):\n        raise Unklar(f\"Tagesdatei", "    if False:\n        raise Unklar(f\"Tagesdatei"),
    ("fremde Kopfzeile wird hingenommen", "    if not inhalt or inhalt[0].split(\"\\t\") != list(SPALTEN):", "    if not inhalt:"),
    ("doppeltes Datum im Ledger wird hingenommen", "        if d[\"datum\"] in gesehen:\n            raise Unklar(", "        if False:\n            raise Unklar("),
    ("leeres Ledger ist keine eigene Meldung", "        if not zeilen:\n            return unklar(\"Ledger leer", "        if False:\n            return unklar(\"Ledger leer"),
    ("Stempel in der Zukunft hält die Ampel grün", "    if _zeit(st[\"gelesen_utc\"]) > jetzt + dt.timedelta(minutes=ZUKUNFT_MIN):\n        return unklar(", "    if False:\n        return unklar("),
    ("kaputtes Ledger wird überschrieben", "        print(f\"ABGELEHNT: das bestehende Ledger ist nicht lesbar ({e}) — erst von Hand klären, nichts wird überschrieben\")\n        return 2",
     "        alt = []"),
    ("--trocken schreibt doch", "    if not trocken and status != \"unverändert\":", "    if status != \"unverändert\":"),
    ("unverändert schreibt trotzdem neu (Ledger-Zeile wird verdoppelt)", "        schreibe(pfad, ledger_text([z for z in alt if z[\"datum\"] != st[\"datum\"]] + [neu]))",
     "        schreibe(pfad, ledger_text(alt + [neu]))"),
    ("halbe Datei bleibt liegen", "    os.replace(halb, pfad)", "    shutil.copy(halb, pfad)"),
    ("--zeile endet bei Fehler nicht mit 0", "        print(f\"{WARN} {NAME}: unklar (Werkzeug-Fehler {type(e).__name__}: {str(e)[:120]})\")\n    return 0",
     "        print(f\"{WARN} {NAME}: unklar (Werkzeug-Fehler {type(e).__name__}: {str(e)[:120]})\")\n    return 1"),
    ("--bericht meldet ⚠️ mit Exit 0", "    return 1 if u[\"art\"] == \"warn\" else 0", "    return 0"),
    ("Umlenkung GOOGLE_DATEN_ORDNER wird ignoriert", "    return os.environ.get(\"GOOGLE_DATEN_ORDNER\") or os.path.join(BAUM, \"dropship\")", "    return os.path.join(BAUM, \"dropship\")"),
    ("Uhr GOOGLE_DATEN_JETZT wird ignoriert", "    text = os.environ.get(\"GOOGLE_DATEN_JETZT\")", "    text = None"),
    ("Repo-Pfad fest verdrahtet (die Kopie schriebe ins echte Repo)", "BAUM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "BAUM = " + ECHT_MARKE),
    ("WARN verliert den Variationsselektor", "WARN = \"\\u26a0\\ufe0f\"", "WARN = \"\\u26a0\""),
    # Arbeitslisten
    ("Sperrliste Zufallsversuch wird ignoriert", "        if h in sp[\"koll_versuch\"] and datum <= KOLL_VERSUCH_BIS:", "        if False:"),
    ("Produkt-Titel gelten als frei", "        if datum <= TITEL_AUFTRAG_BIS:\n            return \"nur Liste\", f\"Produkt-SEO-Titel gehört", "        if False:\n            return \"nur Liste\", f\"Produkt-SEO-Titel gehört"),
    ("fehlende Sperrquelle gilt als frei", "        if fehlt:\n            return \"nur Liste\", f\"Sperrliste unvollständig", "        if False:\n            return \"nur Liste\", f\"Sperrliste unvollständig"),
    ("Abgraser-Landeseiten bleiben drin", "            if absprung >= 1.0 and sek == 0:\n                continue", "            if False:\n                continue"),
    ("Verlierer nur über Impressionen", "            if (impr0 >= VERLIERER_MIN_IMPR and impr <= VERLIERER_FAKTOR * impr0) or (klicks0 >= VERLIERER_MIN_KLICKS and klicks <= VERLIERER_FAKTOR * klicks0):",
     "            if impr0 >= VERLIERER_MIN_IMPR and impr <= VERLIERER_FAKTOR * impr0:"),
    ("Merchant-Titelkandidat ohne Klickraten-Grenze", "if v[0] >= M_TITEL_MIN_IMPR and v[1] < M_TITEL_MAX_CTR * v[0]),", "if v[0] >= M_TITEL_MIN_IMPR),"),
]


def _bereiche(quelle):
    import ast
    anfang, summe = [], 0
    for z in quelle.split("\n"):
        anfang.append(summe)
        summe += len(z) + 1
    anfang.append(summe)
    gesperrt = []
    for k in ast.parse(quelle).body:
        von, bis = anfang[k.lineno - 1], anfang[k.end_lineno]
        if isinstance(k, ast.FunctionDef) and k.name in ("_gsc_datei", "_fixture", "_roh_stand", "selbsttest", "mutation", "_bereiche"):
            gesperrt.append((von, bis))
        elif isinstance(k, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "MUTATIONEN" for t in k.targets):
            gesperrt.append((von, bis))
    return gesperrt


def mutation():
    """Jede Schutzbedingung in einer KOPIE an einem anderen Pfad ausbauen; deren Selbsttest muss fallen. Die unveränderte Kopie muss grün sein."""
    if os.environ.get("GOOGLE_DATEN_MUTATION"):
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf")
        return 2
    import signal as sig
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    gesperrt = _bereiche(quelle)
    echte = [os.path.join(BAUM, "dropship", n) for n in ("_google_daten.tsv", "_merchant_sperren_stand.json")]
    sicher = {p: (open(p, "rb").read() if os.path.exists(p) else None) for p in echte}
    env = {k: v for k, v in os.environ.items() if not k.startswith("GOOGLE_DATEN_")}
    env["GOOGLE_DATEN_MUTATION"] = "1"
    erkannt, ueber = 0, []

    def selbsttest_von(pfad):
        p = subprocess.Popen([sys.executable, "-I", pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, start_new_session=True)
        try:
            return p.wait(timeout=180)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, sig.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            p.wait()
            return 124

    def echte_heil():
        heil = True
        for p, inhalt in sicher.items():
            jetzt_da = open(p, "rb").read() if os.path.exists(p) else None
            if jetzt_da != inhalt:
                heil = False
                if inhalt is None:
                    os.remove(p)
                else:
                    open(p, "wb").write(inhalt)
        return heil

    with tempfile.TemporaryDirectory() as td:
        def kopie(name, text):
            ziel = os.path.join(td, name, "tools", "google_daten_stand.py")
            os.makedirs(os.path.dirname(ziel))
            open(ziel, "w", encoding="utf-8").write(text)
            return ziel

        if selbsttest_von(kopie("kontrolle", quelle)) != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos")
            return 1
        for nr, (name, alt, neu) in enumerate(MUTATIONEN, 1):
            neu = neu.replace(ECHT_MARKE, repr(BAUM))
            treffer = [m.start() for m in re.finditer(re.escape(alt), quelle) if not any(v < m.end() and m.start() < b for v, b in gesperrt)]
            if len(treffer) != 1:
                ueber.append(f"{name}: Muster steht {len(treffer)}× im Programmcode (muss genau 1× stehen)")
                continue
            mutiert = quelle[:treffer[0]] + neu + quelle[treffer[0] + len(alt):]
            try:
                compile(mutiert, "<mutant>", "exec")
            except SyntaxError as e:
                ueber.append(f"{name}: Mutant ist kein gültiger Python-Code ({e.msg})")
                continue
            rc = selbsttest_von(kopie(f"m{nr}", mutiert))
            if not echte_heil():
                ueber.append(f"{name}: der Mutant hat ECHTE Dateien verändert (zurückgespielt)")
            elif rc != 0:
                erkannt += 1
                print(f"  ✓ erkannt: {name}")
            else:
                ueber.append(f"{name} (Selbsttest blieb grün)")
                print(f"  ✗ ÜBERLEBT: {name}")
    print(f"\nMUTATIONSPROBE: {erkannt} von {len(MUTATIONEN)} erkannt · unveränderte Kopie an anderem Pfad grün · echte Dateien unberührt")
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    einzeln = {"--selbsttest": selbsttest, "--mutation": mutation, "--zeile": zeile, "--bericht": bericht}
    if len(a) == 1 and a[0] in einzeln:
        sys.exit(einzeln[a[0]]())
    if a == ["--pfad"]:
        print(dropship())
        sys.exit(0)
    if a in (["-h"], ["--help"]):
        print(__doc__)
        sys.exit(0)
    if len(a) in (2, 3) and a[0] == "--eintragen" and a[2:] in ([], ["--trocken"]):
        sys.exit(eintragen(a[1], trocken=len(a) == 3))
    if a[:1] == ["--arbeitslisten"] and len(a) <= 2 and (len(a) == 1 or re.match(r"^\d{4}-\d{2}-\d{2}$", a[1])):
        sys.exit(arbeitslisten(a[1] if len(a) == 2 else None))
    if a[:1] == ["--merchant-sperren"] and len([x for x in a[1:] if x != "--ohne-shop"]) >= 2:
        rest = [x for x in a[1:] if x != "--ohne-shop"]
        sys.exit(merchant_sperren(rest[0], rest[1:], ohne_shop="--ohne-shop" in a))
    if a[:1] == ["--shopify"] and len(a) in (2, 3) and (len(a) == 2 or re.match(r"^\d{4}-\d{2}-\d{2}$", a[2])):
        try:
            sys.exit(shopify_abruf(a[1], dt.date.fromisoformat(a[2]) if len(a) == 3 else None))
        except Fehler as e:
            print(f"ABGEBROCHEN — nichts geschrieben: {e}")
            sys.exit(2)
        except Exception as e:  # noqa: BLE001 — Shop nicht erreichbar, Token fehlt
            print(f"ABGEBROCHEN — nichts geschrieben: Shop nicht lesbar ({type(e).__name__}: {str(e)[:120]}); im Stand \"shopify\": {{\"fehlt\": …}}")
            sys.exit(2)
    print("Unbekanntes Argument — nichts gestartet. Hilfe: --help", file=sys.stderr)
    sys.exit(2)
