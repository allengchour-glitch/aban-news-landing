#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ads_tagesstand.py — Tagesstand der bezahlten Werbung: Ledger + EINE Ampelzeile «ADS: …» für den stündlichen Keepalive (21.12.2026).

ANLASS: Betreiber 21.12.2026 «alle conector nutzen automatisierung, metricool und ads». Google Ads, Microsoft Ads, Meta und TikTok sind nur über
Konnektoren lesbar, und Konnektoren gibt es nur in der Sitzung — der Aufseher sah die Werbung bisher gar nicht. Die Sitzungs-Routine
«Werbe-Wache täglich» (Text: dropship/ads_tageswache_prompt.txt, Ablauf: dropship/ADS-AUTOMATION-2112.md §10) liest alle Plattformen, schreibt
die Zahlen als JSON und gibt sie diesem Werkzeug. Es ruft selbst NIE eine Plattform auf und schreibt nur das Ledger.
Wer startet DICH? --zeile: automation/engine_keepalive.sh (ein Aufruf bei den Ampelzeilen). --eintragen: die Routine. --selbsttest/--mutation:
tools/taegliche_pruefungen.py (ADS-TAGESSTAND-TEST, ADS-TAGESSTAND-MUTATION).

  python3 tools/ads_tagesstand.py --eintragen DATEI.json [--trocken]   prüfen, dann idempotent nach dropship/_ads_tagesstand.tsv (Exit 0 geschrieben, 2 abgelehnt = nichts geschrieben)
  python3 tools/ads_tagesstand.py --zeile                              die Ampelzeile (Exit 0, sobald sie gedruckt ist — auch bei ⚠️ und «unklar»)
  python3 tools/ads_tagesstand.py --bericht                            Einzelheiten für die Sitzung (Exit 0 ok, 1 ⚠️, 2 unklar)
  python3 tools/ads_tagesstand.py --pfad                               wohin geschrieben würde (der Selbsttest fragt das die Kopie, BEVOR er sie schreiben lässt)
  python3 tools/ads_tagesstand.py --selbsttest                         Köder + Gegenproben, auch auf einer Kopie an einem anderen Pfad (kein Netz, schreibt nur in Wegwerf-Ordner)
  python3 tools/ads_tagesstand.py --mutation                           jede Schutzbedingung einzeln ausgebaut: der Selbsttest der Kopie MUSS fallen
Umgebung: ADS_TAGESSTAND_DATEI (anderer Ledger-Pfad), ADS_TAGESSTAND_JETZT (ISO-Zeit mit Zone statt der Uhr).

EINGABE (JSON): eine Liste von Zeilen ODER {"gelesen_utc": "2026-12-22T09:50:00Z", "zeilen": [ … ]}. Je Plattform/Kampagne/Tag EINE Zeile:
  Pflicht   datum (JJJJ-MM-TT, Tag der Kosten), plattform (google|microsoft|meta|tiktok|instagram_app|shop_campaigns), kampagne_id, kampagne (Name),
            status (Rohwert der Plattform), tagesbudget_chf (Zahl oder null), kosten_chf, klicks, impressionen, conversions (Käufe laut Plattform),
            waehrung (Kontowährung, z. B. CHF), quelle_konnektor (welches Werkzeug die Zahl geliefert hat)
  frei      warenkoerbe, kaeufe (Shopify je UTM-Kampagne; null = nicht messbar), ende (Enddatum der Kampagne)
status, tagesbudget_chf, ende gelten für den Zeitpunkt des Lesens (gelesen_utc), nicht für den Tag «datum». Ein Stoss ist je Plattform eine
VOLLSTÄNDIGE Liste ihrer Kampagnen; fehlt eine Kampagne des letzten Stands, wird der ganze Stoss abgelehnt (gelöschte als REMOVED/DELETED/
DELETE eintragen; Plattform ganz ohne Kampagne: kampagne_id «-», status KEINE_KAMPAGNE). Schlüssel = (datum, plattform, kampagne_id): dieselbe
Zeile noch einmal ersetzt die alte, nichts wird doppelt.

AMPEL (immer UTC):
  ADS: eingeschaltet CHF x/Tag (Deckel 30) · gestern (TT.MM.) CHF y, k Klicks, c Käufe · Stand JJJJ-MM-TT
  ⚠️ ADS: <Gründe> · …     Summe eingeschalteter Tagesbudgets > 10 · eingeschaltete Kampagne ohne Tagesbudget (null oder 0) · Fremdwährung ·
                            eingeschaltete Kampagne mit ≥ CHF 15 Kosten seit dem letzten Warenkorb/Kauf (gezählt ab dem letzten Einschalten) ·
                            Stand einer Plattform älter als 36 h · Plattform fehlt · gestern nicht für jede Kampagne gemessen · gestern nur als Teiltag
                            gelesen · Tageslücke oder Teiltag im Lauf
  ⚠️ ADS: unklar (…)       Ledger fehlt, ist leer oder nicht lesbar, unbekannter Status, Stempel in der Zukunft — nie eine stille Entwarnung
«eingeschaltet» = Status der Plattform steht auf an UND das Enddatum ist nicht vorbei (Enddatum ohne Zeitzone: 12 h Kulanz). «gestern» = der
Tag vor dem Datum des Stands. Käufe = Shopify-Feld «kaeufe», wo es geliefert wurde, sonst «conversions» der Plattform.
TEILTAG (21.12.2026, Prüfer-Befund): eine Tageszeile gilt erst als ganzer Tag, wenn sie nach dem Tagesende des Kontos gelesen wurde (Google, TikTok,
Meta = Europe/Zurich bzw. Europe/Berlin: ab Mitternacht UTC des Folgetags; Microsoft = Pacific: ab 08:00 UTC des Folgetags). Die HEUTE-Zeile eines
Laufs ist sonst morgen still «gestern gemessen» — mit den Kosten bis zum Lesen statt des ganzen Tags (CHF-15-Regel zählt zu wenig).
HAND-PLATTFORMEN (nur Betreiber-Meldung, die jüngste gilt): instagram_app (Boost, braucht ein Enddatum) und shop_campaigns (Shopify «Shop Campaigns»,
Abrechnung je Neukunde; zählt ohne Enddatum, bis PAUSIERT/BEENDET gemeldet ist).
LEDGER nach einem Container-Rewind: die Schwanz-Union (automation/repo_vorspulen.sh) kann eine ältere Lesung desselben Schlüssels anhängen → die
jüngere Lesung gilt (wie bei --eintragen); derselbe Schlüssel aus DERSELBEN Lesung mit anderem Wert = unklar. --eintragen schreibt das Ledger sauber zurück.
Exit-Codes: --bericht 2 und --eintragen 2 auch bei unbrauchbarer ADS_TAGESSTAND_JETZT (kein Traceback mit Exit 1, der wie ⚠️ aussähe).
"""
import datetime as dt
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

BAUM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # hier liegt der Code (tools/); das Ledger liegt daneben unter dropship/
LEDGER_REL = os.path.join("dropship", "_ads_tagesstand.tsv")
NAME = "ADS"
WARN = "\u26a0\ufe0f"            # «⚠️» mit Variationsselektor, so beginnen die Warnzeilen des Aufsehers

# Einzelfreigaben ÜBER den Deckel hinaus: Kampagne → höchstens CHF/Tag. 23.12.2026, Betreiber auf die Frage «pausieren oder weiterlaufen?»: «qeiterlaufen»
# (Meta «Autopilot Advantage+ Sales», von Shopify angelegt). Gilt nur für diese Kampagne und dieses Budget; jeder Franken mehr zählt zum Deckel.
EINZELFREIGABE = {("meta", "120255182798900202"): 28.12}
DECKEL_CHF = 30.0                # Betreiber 22.12.2026 «ads egal was live gehen bis kein guthaben» (vorher 10, 21.12.): Summe der eingeschalteten Tagesbudgets über alle Plattformen (ADS-AUTOMATION-2112.md §2.1) — ändern nur auf sein Wort
SCHWELLE_CHF = 15.0              # eingeschaltete Kampagne: so viel Kosten seit dem letzten Warenkorb/Kauf → ⚠️
ALT_STUNDEN = 36                 # Stand einer Plattform älter → ⚠️ (die Routine liest täglich)
ENDE_KULANZ_H = 12               # Enddatum ohne Zeitzone (Kontozeit unbekannt): erst so viele Stunden später gilt die Kampagne als beendet
ZUKUNFT_MIN = 5                  # ein Lesestempel darf höchstens so weit vor der Uhr liegen (Uhrenabweichung)
OBERGRENZE_CHF = 10000.0         # Kosten/Budget darüber sind keine Franken, sondern Mikros oder Rappen → abgelehnt
LEERLAUF_TAGE = 3                # Hinweis im Bericht: so viele Tage eingeschaltet ohne eine Einblendung
NEUSTART_CHF = 5.0               # Hinweis im Bericht: pausierte Kampagne mit mehr Tagesbudget (Neustarts beginnen mit CHF 5, §2.1)
# Tagesende je Plattform in Stunden nach Mitternacht UTC des Folgetags: erst eine danach gelesene Tageszeile ist ein GANZER Tag (sonst Teiltag, die Kosten
# wachsen noch). Google/TikTok Europe/Zurich und Meta Europe/Berlin (gemessen 21.12.2026, HYPD meta_list_ad_accounts) enden um 23:00 UTC (Sommer 22:00),
# Microsoft (Zeitzone Pacific) um 08:00 UTC (Sommer 07:00). Unbekannte Plattform: das späteste Tagesende.
TAGESENDE_UTC_H = {"google": 0, "meta": 0, "tiktok": 0, "microsoft": 8}

# Rohwerte der Plattformen, GROSS geschrieben. ein = kann Geld ausgeben, aus = pausiert, weg = gelöscht (muss im nächsten Stoss nicht mehr stehen).
STATUS = {
    "google": {"ein": {"ENABLED"}, "aus": {"PAUSED"}, "weg": {"REMOVED"}},
    "microsoft": {"ein": {"ACTIVE", "BUDGETPAUSED", "SUSPENDED"}, "aus": {"PAUSED", "BUDGETANDMANUALPAUSED"}, "weg": {"DELETED"}},
    "meta": {"ein": {"ACTIVE", "IN_PROCESS", "WITH_ISSUES"}, "aus": {"PAUSED"}, "weg": {"DELETED", "ARCHIVED"}},
    "tiktok": {"ein": {"ENABLE"}, "aus": {"DISABLE", "FROZEN"}, "weg": {"DELETE"}},
    "instagram_app": {"ein": {"AKTIV"}, "aus": {"BEENDET", "PAUSIERT"}, "weg": set()},
    "shop_campaigns": {"ein": {"AKTIV"}, "aus": {"PAUSIERT", "BEENDET"}, "weg": set()},
}
PFLICHT_PLATTFORMEN = ("google", "microsoft", "meta", "tiktok")     # müssen täglich vollständig gelesen sein
HAND_PLATTFORMEN = ("instagram_app", "shop_campaigns")             # nur vom Betreiber gemeldet: die jüngste Meldung gilt und zählt zum Deckel (Boost bis zum Enddatum)
OHNE_ENDE = ("shop_campaigns",)                                     # Shopify «Shop Campaigns» (Prüfer 21.12.): läuft ohne Enddatum, bis PAUSIERT/BEENDET gemeldet ist
LEER_STATUS = "KEINE_KAMPAGNE"                                      # Quittung «Plattform gelesen, keine Kampagne» (kampagne_id «-»)
LEER_ID = "-"

SPALTEN = ("datum", "plattform", "kampagne_id", "kampagne", "status", "tagesbudget_chf", "kosten_chf", "klicks", "impressionen",
           "conversions", "warenkoerbe", "kaeufe", "waehrung", "ende", "quelle_konnektor", "gelesen_utc")
PFLICHT_FELDER = ("datum", "plattform", "kampagne_id", "kampagne", "status", "tagesbudget_chf", "kosten_chf", "klicks", "impressionen",
                  "conversions", "waehrung", "quelle_konnektor")
FREI_FELDER = ("warenkoerbe", "kaeufe", "ende")
KOPF = ("# Tagesstand der bezahlten Werbung je Plattform/Kampagne/Tag. NUR über «python3 tools/ads_tagesstand.py --eintragen DATEI.json» ändern "
        "(Ablauf: dropship/ADS-AUTOMATION-2112.md §10).\n"
        "# status/tagesbudget_chf/ende = Stand beim Lesen (gelesen_utc), nicht am Tag «datum». Leeres Feld = unbekannt oder nicht messbar, nie 0.\n")

_ZEIT_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?(Z|[+-]\d{2}:?\d{2})?$")
_TAG_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_ZAHL_RE = re.compile(r"^\d+(?:\.\d+)?$")


class Fehler(Exception):
    """Eine Eingabezeile ist nicht brauchbar (Meldung für die Sitzung)."""


class Unklar(Exception):
    """Mit dieser Meldung lautet die Zeile «⚠️ ADS: unklar (…)»."""



def ledger_pfad():
    return os.environ.get("ADS_TAGESSTAND_DATEI") or os.path.join(BAUM, LEDGER_REL)


def _zeit(text):
    """ISO-Zeit → (Zeit in UTC, hatte_zone). «2026-12-16T23:59:00+0100», «…Z», «2026-12-31 23:59:59» (ohne Zone). ValueError bei Unsinn."""
    m = _ZEIT_RE.match(str(text).strip())
    if not m:
        raise ValueError(f"«{text}» ist keine Zeit (erwartet JJJJ-MM-TTTHH:MM:SSZ)")
    j, mo, t, h, mi, s, zone = m.groups()
    z = dt.datetime(int(j), int(mo), int(t), int(h), int(mi), int(s or 0), tzinfo=dt.timezone.utc)
    if zone is None:
        return z, False
    if zone != "Z":
        vorzeichen = 1 if zone[0] == "+" else -1
        z -= vorzeichen * dt.timedelta(hours=int(zone[1:3]), minutes=int(zone[-2:]))
    return z, True


def _stempel(z):
    return z.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _tag(text):
    if not isinstance(text, str) or not _TAG_RE.match(text):
        raise ValueError(f"«{text}» ist kein Datum (erwartet JJJJ-MM-TT, ohne Uhrzeit)")
    return dt.datetime.strptime(text, "%Y-%m-%d").date()


def jetzt_utc():
    text = os.environ.get("ADS_TAGESSTAND_JETZT")
    if text:
        z, zone = _zeit(text)
        if not zone:
            raise ValueError("ADS_TAGESSTAND_JETZT braucht eine Zeitzone (…Z)")
        return z
    return dt.datetime.now(dt.timezone.utc)


def ende_normal(wert):
    """Enddatum der Kampagne → einheitlicher Text. Mit Zone: «…Z» (genau). Ohne Zone oder nur Datum: bleibt ohne Zone (Kontozeit unbekannt)."""
    if wert is None or (isinstance(wert, str) and not wert.strip()):
        return ""
    text = str(wert).strip()
    if _TAG_RE.match(text):
        _tag(text)
        return text
    z, zone = _zeit(text)
    return _stempel(z) if zone else z.strftime("%Y-%m-%dT%H:%M:%S")


def ende_grenze(ende):
    """Ab wann gilt die Kampagne als beendet? None = kein Enddatum. Ohne Zeitzone kommt die Kulanz dazu (nie zu früh «beendet»)."""
    if not ende:
        return None
    if _TAG_RE.match(ende):
        z = dt.datetime.combine(_tag(ende), dt.time(23, 59, 59), tzinfo=dt.timezone.utc)
        return z + dt.timedelta(hours=ENDE_KULANZ_H)
    z, zone = _zeit(ende)
    return z if zone else z + dt.timedelta(hours=ENDE_KULANZ_H)


def _zahl(wert, feld, ganz=False, leer=False, hoechstens=None):
    """Zahl aus JSON oder Ledger. Zeichenketten wie «10.52» gelten (Microsoft, TikTok liefern so); «1.68%», «10,52», «1'234» nicht. Nie still 0."""
    if wert is None or (isinstance(wert, str) and not wert.strip()):
        if leer:
            return None
        raise Fehler(f"{feld}: Wert fehlt (0 nur schreiben, wenn 0 gemessen wurde)")
    if isinstance(wert, bool):
        raise Fehler(f"{feld}: «{wert}» ist keine Zahl")
    if isinstance(wert, (int, float)):
        x = float(wert)
    elif isinstance(wert, str) and _ZAHL_RE.match(wert.strip()):
        x = float(wert.strip())
    else:
        raise Fehler(f"{feld}: «{wert}» ist keine Zahl (Punkt als Dezimalzeichen, keine Prozent- oder Tausenderzeichen)")
    if math.isnan(x) or math.isinf(x) or x < 0:
        raise Fehler(f"{feld}: «{wert}» ist negativ oder keine endliche Zahl")
    if hoechstens is not None and x > hoechstens:
        raise Fehler(f"{feld}: {x:g} liegt über {hoechstens:g} — Einheit prüfen (Mikros oder Rappen statt Franken?)")
    if ganz:
        if x != int(x):
            raise Fehler(f"{feld}: «{wert}» ist keine ganze Zahl")
        return int(x)
    return round(x, 2)


def _text(wert, feld):
    if isinstance(wert, bool) or not isinstance(wert, (str, int)):
        raise Fehler(f"{feld}: Text fehlt")
    text = re.sub(r"[\t\r\n]+", " ", str(wert)).strip()
    if not text:
        raise Fehler(f"{feld}: Text fehlt")
    return text


def status_art(plattform, status):
    """«ein», «aus», «weg», «leer» oder None (unbekannt — wird NIE als «aus» gelesen)."""
    if status == LEER_STATUS:
        return "leer"
    for art, werte in STATUS.get(plattform, {}).items():
        if status in werte:
            return art
    return None


def zeile_pruefen(roh, gelesen):
    """Rein: eine Eingabezeile → geprüfte Ledger-Zeile. Fehler bei allem, was nicht eindeutig ist."""
    if not isinstance(roh, dict):
        raise Fehler("Zeile ist kein Objekt")
    fremd = sorted(set(roh) - set(PFLICHT_FELDER) - set(FREI_FELDER))
    if fremd:
        raise Fehler("unbekannte Felder: " + ", ".join(fremd) + " (Rohformat eines Konnektors? erst in die Felder dieses Werkzeugs umsetzen)")
    fehlt = [f for f in PFLICHT_FELDER if f not in roh]
    if fehlt:
        raise Fehler("Pflichtfeld fehlt: " + ", ".join(fehlt))
    z = {}
    try:
        tag = _tag(roh["datum"])
    except ValueError as e:
        raise Fehler(f"datum: {e}")
    if tag > gelesen.date() + dt.timedelta(days=1):
        raise Fehler(f"datum {roh['datum']} liegt nach dem Lesezeitpunkt {_stempel(gelesen)}")
    z["datum"] = roh["datum"]
    z["plattform"] = roh["plattform"] if isinstance(roh["plattform"], str) else ""
    if z["plattform"] not in STATUS:
        raise Fehler(f"plattform «{roh['plattform']}» unbekannt (erlaubt: {', '.join(STATUS)})")
    z["kampagne_id"] = _text(roh["kampagne_id"], "kampagne_id")
    z["kampagne"] = _text(roh["kampagne"], "kampagne")
    z["status"] = _text(roh["status"], "status").upper()
    art = status_art(z["plattform"], z["status"])
    if art is None:
        bekannt = sorted(set().union(*STATUS[z["plattform"]].values()) | {LEER_STATUS})
        raise Fehler(f"status «{roh['status']}» ist für {z['plattform']} unbekannt (bekannt: {', '.join(bekannt)}) — unbekannt wird nie als «aus» gelesen")
    if (art == "leer") != (z["kampagne_id"] == LEER_ID):
        raise Fehler(f"die Quittung «Plattform ohne Kampagne» braucht kampagne_id «{LEER_ID}» UND status {LEER_STATUS}")
    z["tagesbudget_chf"] = _zahl(roh["tagesbudget_chf"], "tagesbudget_chf", leer=True, hoechstens=OBERGRENZE_CHF)
    z["kosten_chf"] = _zahl(roh["kosten_chf"], "kosten_chf", hoechstens=OBERGRENZE_CHF)
    z["klicks"] = _zahl(roh["klicks"], "klicks", ganz=True)
    z["impressionen"] = _zahl(roh["impressionen"], "impressionen", ganz=True)
    z["conversions"] = _zahl(roh["conversions"], "conversions")
    z["warenkoerbe"] = _zahl(roh.get("warenkoerbe"), "warenkoerbe", ganz=True, leer=True)
    z["kaeufe"] = _zahl(roh.get("kaeufe"), "kaeufe", ganz=True, leer=True)
    z["waehrung"] = _text(roh["waehrung"], "waehrung").upper()
    if not re.match(r"^[A-Z]{3}$", z["waehrung"]):
        raise Fehler(f"waehrung «{roh['waehrung']}» ist kein Währungskürzel (CHF, EUR …)")
    try:
        z["ende"] = ende_normal(roh.get("ende"))
    except ValueError as e:
        raise Fehler(f"ende: {e}")
    if z["plattform"] in HAND_PLATTFORMEN and z["plattform"] not in OHNE_ENDE and art == "ein" and not z["ende"]:
        raise Fehler(f"{z['plattform']}: eine vom Betreiber gemeldete laufende Bewerbung braucht ein Enddatum (sonst zählt sie für immer)")
    z["quelle_konnektor"] = _text(roh["quelle_konnektor"], "quelle_konnektor")
    z["gelesen_utc"] = _stempel(gelesen)
    return z


def schluessel(z):
    return (z["datum"], z["plattform"], z["kampagne_id"])


def _stand_felder(z):
    return (z["kampagne"], z["status"], z["tagesbudget_chf"], z["waehrung"], z["ende"])


def pruefe_eingabe(roh, jetzt):
    """Rein: (zeilen, fehler[]). fehler nicht leer = nichts schreiben. Alle Fehler werden gesammelt, nicht nur der erste."""
    fehler = []
    gelesen_roh = None
    if isinstance(roh, dict):
        fremd = sorted(set(roh) - {"gelesen_utc", "zeilen"})
        if fremd:
            fehler.append("unbekannte Felder oben: " + ", ".join(fremd))
        liste = roh.get("zeilen")
        gelesen_roh = roh.get("gelesen_utc")
    else:
        liste = roh
    if not isinstance(liste, list) or not liste:
        return [], fehler + ["keine Zeilen (erwartet: eine Liste von Zeilen oder {gelesen_utc, zeilen})"]
    gelesen = jetzt.replace(microsecond=0)
    if gelesen_roh is not None:
        try:
            gelesen, zone = _zeit(gelesen_roh)
            if not zone:
                raise ValueError("gelesen_utc braucht eine Zeitzone (…Z)")
        except ValueError as e:
            return [], fehler + [f"gelesen_utc: {e}"]
    if gelesen > jetzt + dt.timedelta(minutes=ZUKUNFT_MIN):
        return [], fehler + [f"gelesen_utc {_stempel(gelesen)} liegt in der Zukunft (jetzt {_stempel(jetzt)}) — ein Stempel von morgen hielte den Stand für immer frisch"]
    zeilen, gesehen, stand = [], {}, {}
    for nr, r in enumerate(liste, 1):
        try:
            z = zeile_pruefen(r, gelesen)
        except Fehler as e:
            wer = f"{r.get('plattform')}:{r.get('kampagne_id')} {r.get('datum')}" if isinstance(r, dict) else "?"
            fehler.append(f"Zeile {nr} ({wer}): {e}")
            continue
        k = schluessel(z)
        if k in gesehen:
            fehler.append(f"Zeile {nr}: doppelt im Stoss ({z['plattform']}:{z['kampagne_id']} {z['datum']}, schon Zeile {gesehen[k]})")
            continue
        gesehen[k] = nr
        wer = (z["plattform"], z["kampagne_id"])
        if wer in stand and stand[wer] != _stand_felder(z):
            fehler.append(f"Zeile {nr}: {z['plattform']}:{z['kampagne_id']} trägt im selben Stoss zwei verschiedene Stände (Name/Status/Tagesbudget/Währung/Ende gelten für den Lesezeitpunkt und müssen in allen Tageszeilen gleich sein)")
            continue
        stand[wer] = _stand_felder(z)
        zeilen.append(z)
    return zeilen, fehler


def letzter_stoss(zeilen, plattform):
    """Rein: (Lesestempel, Zeilen) des jüngsten Stosses einer Plattform; (None, []) wenn es keinen gibt."""
    eigene = [z for z in zeilen if z["plattform"] == plattform]
    if not eigene:
        return None, []
    juengster = max(z["gelesen_utc"] for z in eigene)
    return juengster, [z for z in eigene if z["gelesen_utc"] == juengster]


def pruefe_gegen_ledger(neu, alt):
    """Rein: Fehler, die erst der Vergleich mit dem Ledger zeigt — ein älterer Stoss und eine Kampagne, die still verschwindet."""
    fehler = []
    for plattform in PFLICHT_PLATTFORMEN:
        stoss = [z for z in neu if z["plattform"] == plattform]
        if not stoss:
            continue
        gelesen = stoss[0]["gelesen_utc"]
        stempel, vorher = letzter_stoss(alt, plattform)
        if stempel is None:
            continue
        if gelesen < stempel:
            fehler.append(f"{plattform}: der Stoss ({gelesen}) ist älter als der letzte Stand im Ledger ({stempel})")
            continue
        muss = {z["kampagne_id"] for z in vorher if status_art(plattform, z["status"]) in ("ein", "aus", None)}
        fehlt = sorted(muss - {z["kampagne_id"] for z in stoss})
        if fehlt:
            fehler.append(f"{plattform}: Kampagne {', '.join(fehlt)} stand im letzten Stand und fehlt jetzt — vollständig lesen oder als gelöscht eintragen "
                          f"({'/'.join(sorted(STATUS[plattform]['weg']))}); eine eingeschaltete Kampagne darf nicht still aus dem Stand fallen")
    return fehler


def zusammenfuehren(alt, neu):
    """Rein: (alle, neu_n, ersetzt_n, gleich_n). Schlüssel (datum, plattform, kampagne_id): die neue Zeile ersetzt die alte, nichts wird doppelt."""
    tabelle = {schluessel(z): z for z in alt}
    neu_n = ersetzt_n = gleich_n = 0
    for z in neu:
        k = schluessel(z)
        if k not in tabelle:
            neu_n += 1
        elif tabelle[k] == z:
            gleich_n += 1
        else:
            ersetzt_n += 1
        tabelle[k] = z
    return [tabelle[k] for k in sorted(tabelle)], neu_n, ersetzt_n, gleich_n


def _geld(x):
    return "" if x is None else f"{x:.2f}"


def _ganz(x):
    return "" if x is None else str(int(x))


def _knapp(x):
    text = f"{x:.2f}"
    return text.rstrip("0").rstrip(".")


def ledger_text(zeilen):
    aus = [KOPF + "\t".join(SPALTEN) + "\n"]
    for z in sorted(zeilen, key=schluessel):
        aus.append("\t".join([z["datum"], z["plattform"], z["kampagne_id"], z["kampagne"], z["status"], _geld(z["tagesbudget_chf"]), _geld(z["kosten_chf"]),
                              _ganz(z["klicks"]), _ganz(z["impressionen"]), _knapp(z["conversions"]), _ganz(z["warenkoerbe"]), _ganz(z["kaeufe"]),
                              z["waehrung"], z["ende"], z["quelle_konnektor"], z["gelesen_utc"]]) + "\n")
    return "".join(aus)


def schreibe_ledger(pfad, zeilen):
    """Ganze Datei neu, in einem Zug ersetzt (der Keepalive liest nie eine halbe Datei)."""
    os.makedirs(os.path.dirname(pfad) or ".", exist_ok=True)
    halb = pfad + ".halb"
    with open(halb, "w", encoding="utf-8", newline="") as f:
        f.write(ledger_text(zeilen))
    os.replace(halb, pfad)


def lese_ledger(pfad):
    """Ledger → Zeilen (nur Kopfzeile = leere Liste; die Auswertung macht daraus «unklar»). Unklar, wenn die Datei fehlt oder eine Zeile nicht lesbar ist — dann wird nichts geraten."""
    if not os.path.exists(pfad):
        raise Unklar(f"kein Ledger {LEDGER_REL} — die Routine «Werbe-Wache täglich» hat noch nichts eingetragen")
    try:
        with open(pfad, encoding="utf-8", newline="") as f:
            roh = f.read().split("\n")
    except (OSError, UnicodeDecodeError) as e:
        raise Unklar(f"Ledger nicht lesbar ({type(e).__name__})")
    inhalt = [(nr, z) for nr, z in enumerate(roh, 1) if z.strip() and not z.startswith("#")]
    if not inhalt or inhalt[0][1].split("\t") != list(SPALTEN):
        raise Unklar("Ledger ohne die erwartete Kopfzeile")
    gesehen = {}
    for nr, text in inhalt[1:]:
        feld = text.split("\t")
        if len(feld) != len(SPALTEN):
            raise Unklar(f"Ledger Zeile {nr}: {len(feld)} statt {len(SPALTEN)} Felder")
        r = dict(zip(SPALTEN, feld))
        try:
            _tag(r["datum"])
            gelesen, zone = _zeit(r["gelesen_utc"])
            if not zone:
                raise ValueError("Lesestempel ohne Zeitzone")
            z = {"datum": r["datum"], "plattform": r["plattform"], "kampagne_id": r["kampagne_id"], "kampagne": r["kampagne"], "status": r["status"],
                 "tagesbudget_chf": _zahl(r["tagesbudget_chf"], "tagesbudget_chf", leer=True), "kosten_chf": _zahl(r["kosten_chf"], "kosten_chf"),
                 "klicks": _zahl(r["klicks"], "klicks", ganz=True), "impressionen": _zahl(r["impressionen"], "impressionen", ganz=True),
                 "conversions": _zahl(r["conversions"], "conversions"), "warenkoerbe": _zahl(r["warenkoerbe"], "warenkoerbe", ganz=True, leer=True),
                 "kaeufe": _zahl(r["kaeufe"], "kaeufe", ganz=True, leer=True), "waehrung": r["waehrung"], "ende": ende_normal(r["ende"]),
                 "quelle_konnektor": r["quelle_konnektor"], "gelesen_utc": _stempel(gelesen)}
        except (Fehler, ValueError) as e:
            raise Unklar(f"Ledger Zeile {nr}: {e}")
        if z["plattform"] not in STATUS or not z["kampagne_id"] or not z["waehrung"]:
            raise Unklar(f"Ledger Zeile {nr}: Plattform, Kampagne oder Währung fehlt")
        k = schluessel(z)
        if k in gesehen:
            alt = gesehen[k]
            if alt["gelesen_utc"] == z["gelesen_utc"] and alt != z:
                raise Unklar(f"Ledger Zeile {nr}: doppelter Schlüssel {z['plattform']}:{z['kampagne_id']} {z['datum']} mit verschiedenen Werten aus derselben Lesung")
            if z["gelesen_utc"] <= alt["gelesen_utc"]:
                continue        # dieselbe Zeile doppelt oder eine ältere Lesung (Schwanz-Union nach einem Container-Rewind): die jüngere Lesung gilt
        gesehen[k] = z
    return list(gesehen.values())


# ---------- Auswertung ----------
def ist_ein(z, jetzt):
    """Kann diese Kampagne JETZT Geld ausgeben? Status «ein» UND das Enddatum ist nicht vorbei."""
    if status_art(z["plattform"], z["status"]) != "ein":
        return False
    grenze = ende_grenze(z["ende"])
    return grenze is None or jetzt <= grenze


def signal(z):
    """Warenkorb oder Kauf an diesem Tag — aus Shopify (warenkoerbe, kaeufe) oder von der Plattform (conversions)."""
    return (z["warenkoerbe"] or 0) > 0 or (z["kaeufe"] or 0) > 0 or z["conversions"] > 0


def lauf_zeilen(verlauf):
    """Rein: die Tageszeilen seit dem letzten Einschalten — vom jüngsten Tag rückwärts, solange der Status beim Lesen «ein» war."""
    lauf = []
    for z in reversed(verlauf):
        if status_art(z["plattform"], z["status"]) != "ein":
            break
        lauf.append(z)
    return lauf[::-1]


def kosten_ohne_signal(lauf):
    """Rein: Kosten seit dem letzten Tag mit Warenkorb/Kauf (dieser Tag selbst zählt nicht mit)."""
    summe = 0.0
    for z in lauf:
        if signal(z):
            summe = 0.0
        else:
            summe += z["kosten_chf"]
    return round(summe, 2)


def ganzer_tag(z):
    """Wurde die Tageszeile nach dem Tagesende ihres Kontos gelesen (TAGESENDE_UTC_H)? Sonst ist sie ein Teiltag: ihre Kosten wachsen noch."""
    ende = dt.datetime.combine(_tag(z["datum"]) + dt.timedelta(days=1), dt.time(0), tzinfo=dt.timezone.utc)
    ende += dt.timedelta(hours=TAGESENDE_UTC_H.get(z["plattform"], max(TAGESENDE_UTC_H.values())))
    return _zeit(z["gelesen_utc"])[0] >= ende


def _tage(von, bis):
    tag = von
    while tag <= bis:
        yield tag
        tag += dt.timedelta(days=1)


def _wer(z):
    return f"{z['plattform']} «{z['kampagne'][:40]}»"


def _liste(namen, n=2):
    namen = list(namen)
    return ", ".join(namen[:n]) + (f" (+{len(namen) - n})" if len(namen) > n else "")


def auswerten(zeilen, jetzt):
    """Rein: Ledger-Zeilen + Uhr → {art: ok|warn|unklar, zeile, gruende, hinweise, kampagnen, stand}. Kein Dateizugriff, kein Netz."""
    def unklar(grund):
        return {"art": "unklar", "zeile": f"{WARN} {NAME}: unklar ({grund})", "gruende": [grund], "hinweise": [], "kampagnen": [], "stand": None}

    if not zeilen:
        return unklar("Ledger leer — die Routine «Werbe-Wache täglich» hat noch nichts eingetragen")
    for z in zeilen:
        if status_art(z["plattform"], z["status"]) is None:
            return unklar(f"Status «{z['status']}» bei {z['plattform']}:{z['kampagne_id']} unbekannt — nie als «aus» gelesen")
    staende = {}
    for plattform in PFLICHT_PLATTFORMEN:
        stempel, stoss = letzter_stoss(zeilen, plattform)
        if stempel is not None:
            staende[plattform] = (_zeit(stempel)[0], stoss)
    if not staende:
        return unklar("keine der vier Plattformen im Ledger")
    if any(zeit > jetzt + dt.timedelta(minutes=ZUKUNFT_MIN) for zeit, _ in staende.values()):
        return unklar("ein Lesestempel im Ledger liegt in der Zukunft")
    stand = min(zeit for zeit, _ in staende.values())
    gestern = stand.date() - dt.timedelta(days=1)

    # der aktuelle Stand je Kampagne: die jüngste Tageszeile des jüngsten Stosses ihrer Plattform (gelöschte und Quittungen zählen nicht)
    aktuell = []
    for plattform, (_, stoss) in staende.items():
        je = {}
        for z in stoss:
            je.setdefault(z["kampagne_id"], []).append(z)
        for kid, eigene in je.items():
            if len({_stand_felder(z) for z in eigene}) != 1:
                return unklar(f"{plattform}:{kid} trägt im selben Stoss zwei verschiedene Stände")
            z = max(eigene, key=lambda x: x["datum"])
            if status_art(plattform, z["status"]) in ("ein", "aus"):
                aktuell.append(z)
    hand = {}
    for z in zeilen:
        if z["plattform"] in HAND_PLATTFORMEN:
            k = (z["plattform"], z["kampagne_id"])
            if k not in hand or (z["gelesen_utc"], z["datum"]) > (hand[k]["gelesen_utc"], hand[k]["datum"]):
                hand[k] = z
    aktuell += [z for z in hand.values() if status_art(z["plattform"], z["status"]) in ("ein", "aus")]

    verlauf = {}
    for z in sorted(zeilen, key=schluessel):
        verlauf.setdefault((z["plattform"], z["kampagne_id"]), []).append(z)

    gruende, hinweise, kampagnen = [], [], []
    summe, ohne_budget, fremd, teuer, ungemessen, teiltag, luecken = 0.0, [], [], [], [], [], []
    deckel = DECKEL_CHF
    for z in sorted(aktuell, key=lambda x: (x["plattform"], x["kampagne_id"])):
        ein = ist_ein(z, jetzt)
        lauf = lauf_zeilen(verlauf[(z["plattform"], z["kampagne_id"])]) if ein else []
        offen = kosten_ohne_signal(lauf)
        kampagnen.append({"zeile": z, "ein": ein, "ohne_signal_chf": offen, "lauf_seit": lauf[0]["datum"] if lauf else None})
        if z["waehrung"] != "CHF":
            fremd.append(f"{z['waehrung']} {_wer(z)}")
            continue
        taeglich = z["plattform"] in PFLICHT_PLATTFORMEN
        gestern_z = [v for v in verlauf[(z["plattform"], z["kampagne_id"])] if v["datum"] == gestern.isoformat()]
        if taeglich and not gestern_z:
            ungemessen.append(_wer(z))
        elif taeglich and not any(ganzer_tag(v) for v in gestern_z):
            teiltag.append(_wer(z))
        if not ein:
            if status_art(z["plattform"], z["status"]) == "ein":
                hinweise.append(f"ABGELAUFEN {_wer(z)} ({z['kampagne_id']}): Status «{z['status']}», Enddatum {z['ende']} ist vorbei — pausieren; wird das Enddatum verlängert, läuft sie sofort wieder")
            elif z["tagesbudget_chf"] is not None and z["tagesbudget_chf"] > NEUSTART_CHF:
                hinweise.append(f"LATENT {_wer(z)} ({z['kampagne_id']}): pausiert mit CHF {z['tagesbudget_chf']:.2f}/Tag — vor dem Einschalten auf höchstens CHF {NEUSTART_CHF:.0f} senken")
            continue
        if z["tagesbudget_chf"] is None or z["tagesbudget_chf"] <= 0:
            ohne_budget.append(_wer(z))
        else:
            summe += z["tagesbudget_chf"]
            deckel += min(z["tagesbudget_chf"] or 0, EINZELFREIGABE.get((z["plattform"], z["kampagne_id"]), 0.0))
        if not taeglich:
            continue
        if offen >= SCHWELLE_CHF:
            teuer.append(f"CHF {offen:.2f} {_wer(z)}")
        da = {v["datum"] for v in lauf if ganzer_tag(v)}
        teil = {v["datum"] for v in lauf} - da
        fehlt = [t.strftime("%d.%m.") + (" (Teiltag)" if t.isoformat() in teil else "")
                 for t in _tage(_tag(lauf[0]["datum"]), gestern - dt.timedelta(days=1)) if t.isoformat() not in da]
        if fehlt:
            luecken.append(f"{_wer(z)} {_liste(fehlt, 3)}")
        if len(lauf) >= LEERLAUF_TAGE and sum(v["impressionen"] for v in lauf) == 0:
            hinweise.append(f"LEERLAUF {_wer(z)} ({z['kampagne_id']}): eingeschaltet seit {lauf[0]['datum']}, in {len(lauf)} Tageszeilen keine Einblendung — belegt CHF {z['tagesbudget_chf'] or 0:.2f} vom Deckel")
    summe = round(summe, 2)

    deckel = round(deckel, 2)
    deckel_text = f"{deckel:.0f}" if deckel == DECKEL_CHF else f"{deckel:.2f}, davon {deckel - DECKEL_CHF:.2f} einzeln freigegeben"
    if summe > deckel:
        gruende.append(f"Deckel überschritten (CHF {summe:.2f} > {deckel_text})")
    if ohne_budget:
        gruende.append("eingeschaltet ohne Tagesbudget: " + _liste(ohne_budget))
    if fremd:
        gruende.append("Fremdwährung (nicht in CHF gezählt): " + _liste(fremd))
    if teuer:
        gruende.append("ohne Warenkorb/Kauf: " + _liste(teuer))
    alt = sorted(p for p, (zeit, _) in staende.items() if jetzt - zeit > dt.timedelta(hours=ALT_STUNDEN))
    if alt:
        stunden = int((jetzt - min(staende[p][0] for p in alt)).total_seconds() // 3600)
        gruende.append(f"Stand {stunden} h alt ({', '.join(alt)})")
    fehlend = [p for p in PFLICHT_PLATTFORMEN if p not in staende]
    if fehlend:
        gruende.append("Plattform fehlt im Stand: " + ", ".join(fehlend))
    if ungemessen:
        gruende.append(f"gestern ({gestern.strftime('%d.%m.')}) nicht gemessen: " + _liste(ungemessen))
    if teiltag:
        gruende.append(f"gestern ({gestern.strftime('%d.%m.')}) nur als Teiltag gelesen (vor Tagesende des Kontos): " + _liste(teiltag))
    if luecken:
        gruende.append("Tageszeilen fehlen: " + _liste(luecken, 1))

    tag = [z for z in zeilen if z["datum"] == gestern.isoformat() and z["waehrung"] == "CHF"]
    kosten = round(sum(z["kosten_chf"] for z in tag), 2)
    klicks = sum(z["klicks"] for z in tag)
    kaeufe = sum(z["kaeufe"] if z["kaeufe"] is not None else z["conversions"] for z in tag)
    budget = f"eingeschaltet {'mindestens ' if ohne_budget else ''}CHF {summe:.2f}/Tag (Deckel {deckel_text})"
    rest = f"{budget} · gestern ({gestern.strftime('%d.%m.')}) CHF {kosten:.2f}, {klicks} Klicks, {_knapp(kaeufe)} Käufe · Stand {stand.strftime('%Y-%m-%d')}"
    if gruende:
        return {"art": "warn", "zeile": f"{WARN} {NAME}: " + "; ".join(gruende) + " · " + rest, "gruende": gruende, "hinweise": hinweise, "kampagnen": kampagnen, "stand": stand}
    return {"art": "ok", "zeile": f"{NAME}: {rest}", "gruende": [], "hinweise": hinweise, "kampagnen": kampagnen, "stand": stand}


def urteil(pfad, jetzt):
    """Ledger lesen + auswerten; jeder Lesefehler wird «unklar», nie eine Entwarnung."""
    try:
        zeilen = lese_ledger(pfad)
    except Unklar as e:
        return {"art": "unklar", "zeile": f"{WARN} {NAME}: unklar ({e})", "gruende": [str(e)], "hinweise": [], "kampagnen": [], "stand": None}, []
    return auswerten(zeilen, jetzt), zeilen


# ---------- Befehle ----------
def _json_laden(pfad):
    def paare(liste):
        namen = [k for k, _ in liste]
        doppelt = sorted({k for k in namen if namen.count(k) > 1})
        if doppelt:
            raise Fehler("Feld doppelt im selben Objekt: " + ", ".join(doppelt))
        return dict(liste)

    def konstante(name):
        raise Fehler(f"«{name}» ist keine Zahl")

    quelle = sys.stdin if pfad == "-" else open(pfad, encoding="utf-8")
    try:
        return json.load(quelle, object_pairs_hook=paare, parse_constant=konstante)
    finally:
        if quelle is not sys.stdin:
            quelle.close()


def eintragen(datei, trocken=False, pfad=None, jetzt=None):
    """Stoss prüfen und eintragen. Exit 0 = geschrieben (oder unverändert), 2 = abgelehnt, nichts geschrieben."""
    pfad = pfad or ledger_pfad()
    try:
        jetzt = jetzt or jetzt_utc()
    except ValueError as e:
        print(f"ABGELEHNT (nichts geschrieben): ADS_TAGESSTAND_JETZT unbrauchbar — {e}")
        return 2
    try:
        roh = _json_laden(datei)
    except (OSError, ValueError, Fehler) as e:
        print(f"ABGELEHNT (nichts geschrieben): Eingabe nicht lesbar — {e}")
        return 2
    neu, fehler = pruefe_eingabe(roh, jetzt)
    alt = []
    if os.path.exists(pfad):
        try:
            alt = lese_ledger(pfad)
        except Unklar as e:
            fehler.append(f"das bestehende Ledger ist nicht lesbar ({e}) — erst von Hand klären, nichts wird überschrieben")
    if not fehler:
        fehler = pruefe_gegen_ledger(neu, alt)
    if fehler:
        print(f"ABGELEHNT (nichts geschrieben): {len(fehler)} Fehler")
        for f in fehler[:25]:
            print("  - " + f)
        if len(fehler) > 25:
            print(f"  … und {len(fehler) - 25} weitere")
        return 2
    alle, neu_n, ersetzt_n, gleich_n = zusammenfuehren(alt, neu)
    wort = "WÜRDE EINTRAGEN (--trocken, nichts geschrieben)" if trocken else "EINGETRAGEN"
    if not trocken:
        schreibe_ledger(pfad, alle)
    print(f"{wort}: {len(neu)} Zeilen ({neu_n} neu, {ersetzt_n} ersetzt, {gleich_n} unverändert), Ledger {len(alle)} Zeilen, gelesen {neu[0]['gelesen_utc']}")
    print(auswerten(alle, jetzt)["zeile"])
    return 0


def bericht(pfad=None, jetzt=None):
    pfad = pfad or ledger_pfad()
    try:
        jetzt = jetzt or jetzt_utc()
    except ValueError as e:
        print(f"{WARN} {NAME}: unklar (ADS_TAGESSTAND_JETZT unbrauchbar: {e})")
        return 2
    u, zeilen = urteil(pfad, jetzt)
    if u["art"] == "unklar":
        print(u["zeile"])
        return 2
    alter = (jetzt - u["stand"]).total_seconds() / 3600
    print(f"ADS-TAGESSTAND · Stand {_stempel(u['stand'])} (vor {alter:.1f} h) · Deckel CHF {DECKEL_CHF:.0f}/Tag · Schwelle CHF {SCHWELLE_CHF:.0f} ohne Warenkorb/Kauf")
    for k in u["kampagnen"]:
        z = k["zeile"]
        an = "EIN" if k["ein"] else "aus"
        budget = "?" if z["tagesbudget_chf"] is None else f"{z['tagesbudget_chf']:.2f}"
        zusatz = f" · seit {k['lauf_seit']} CHF {k['ohne_signal_chf']:.2f} ohne Warenkorb/Kauf" if k["ein"] and k["lauf_seit"] else ""
        ende = f" · Ende {z['ende']}" if z["ende"] else ""
        print(f"  {an}  {z['plattform']:<13} {z['kampagne_id']:<20} {z['status']:<10} {z['waehrung']} {budget:>7}/Tag  {z['kampagne'][:44]}{ende}{zusatz}")
    for plattform in list(PFLICHT_PLATTFORMEN) + list(HAND_PLATTFORMEN):
        eigene = [z for z in zeilen if z["plattform"] == plattform and z["waehrung"] == "CHF"]
        if eigene:
            print(f"  Summe im Ledger {plattform}: CHF {sum(z['kosten_chf'] for z in eigene):.2f} · {sum(z['klicks'] for z in eigene)} Klicks · "
                  f"{sum(z['impressionen'] for z in eigene)} Einblendungen ({min(z['datum'] for z in eigene)} bis {max(z['datum'] for z in eigene)})")
    for h in u["hinweise"]:
        print("  HINWEIS " + h)
    print(u["zeile"])
    return 1 if u["art"] == "warn" else 0


def zeile(pfad=None, jetzt=None):
    try:
        u, _ = urteil(pfad or ledger_pfad(), jetzt or jetzt_utc())
        print(u["zeile"])
    except Exception as e:                                   # ein Absturz darf nie wie «nichts zu melden» aussehen
        print(f"{WARN} {NAME}: unklar (Werkzeug-Fehler {type(e).__name__}: {str(e)[:120]})")
    return 0


# ---------- Selbsttest ----------
def _z(datum, plattform, kid, status, budget, kosten=0, klicks=0, impr=0, conv=0, **mehr):
    """Eingabezeile für die Tests (so, wie die Sitzung sie schreibt)."""
    z = {"datum": datum, "plattform": plattform, "kampagne_id": kid, "kampagne": mehr.pop("name", f"Kampagne {kid}"), "status": status,
         "tagesbudget_chf": budget, "kosten_chf": kosten, "klicks": klicks, "impressionen": impr, "conversions": conv,
         "waehrung": mehr.pop("waehrung", "CHF"), "quelle_konnektor": mehr.pop("quelle", "Test")}
    z.update(mehr)
    return z


def selbsttest():
    global DECKEL_CHF
    fehler, zaehler = [], [0]

    def gleich(name, ist, soll):
        zaehler[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {ist!r} ≠ {soll!r}")

    def enthaelt(name, text, teil, soll=True):
        zaehler[0] += 1
        if (teil in text) != soll:
            fehler.append(f"{name}: «{teil}» {'fehlt in' if soll else 'steht in'} «{text}»")

    T = lambda s: _zeit(s)[0]
    JETZT = T("2026-12-22T10:00:00Z")
    GELESEN = "2026-12-22T09:50:00Z"

    def stoss(zeilen, gelesen=GELESEN, jetzt=JETZT):
        fertig, f = pruefe_eingabe({"gelesen_utc": gelesen, "zeilen": zeilen}, jetzt)
        return fertig, f

    def ledger(*stoesse):
        """Mehrere Stösse nacheinander wie im Betrieb (Prüfung gegen das Ledger inklusive). Liefert die Ledger-Zeilen."""
        alle = []
        for gelesen, zeilen in stoesse:
            fertig, f = stoss(zeilen, gelesen, T(gelesen) + dt.timedelta(minutes=1))
            f = f or pruefe_gegen_ledger(fertig, alle)
            if f:
                raise AssertionError("Test-Stoss abgelehnt: " + "; ".join(f))
            alle = zusammenfuehren(alle, fertig)[0]
        return alle

    def ruhig(tag="2026-12-21"):
        """Vier Plattformen, je eine pausierte Kampagne, gestern gemessen."""
        return [_z(tag, "google", "g1", "PAUSED", 5), _z(tag, "microsoft", "m1", "Paused", 5),
                _z(tag, "meta", "f1", "PAUSED", 5), _z(tag, "tiktok", "t1", "DISABLE", 5)]

    def fall(zeilen, jetzt=JETZT, gelesen=GELESEN):
        return auswerten(ledger((gelesen, zeilen)), jetzt)

    OK_RUHIG = "ADS: eingeschaltet CHF 0.00/Tag (Deckel 10) · gestern (21.12.) CHF 0.00, 0 Klicks, 0 Käufe · Stand 2026-12-22"
    gleich("Festwert Deckel CHF 30 (Betreiber 22.12.2026; ändern nur auf sein Wort, dann auch ADS-AUTOMATION-2112.md §2)", DECKEL_CHF, 30.0)
    DECKEL_CHF = 10.0            # ab hier rechnen die Fälle mit 10 (nur im Selbsttest); der echte Wert ist oben als Festwert geprüft
    gleich("Festwert Schwelle CHF 15 ohne Warenkorb/Kauf", SCHWELLE_CHF, 15.0)
    gleich("Festwert Stand höchstens 36 h alt", ALT_STUNDEN, 36)
    gleich("WARN trägt den Variationsselektor U+FE0F", WARN.encode("utf-8"), b"\xe2\x9a\xa0\xef\xb8\x8f")
    gleich("ruhiger Stand: genau die Zeile", fall(ruhig())["zeile"], OK_RUHIG)

    # --- Deckel: nur eingeschaltete zählen, Grenze genau 10 ---
    b = ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 5), _z("2026-12-21", "microsoft", "m2", "Active", 5)]
    u = fall(b)
    gleich("Deckel: 5 + 5 = genau 10 ist in Ordnung", (u["art"], u["zeile"].startswith("ADS: eingeschaltet CHF 10.00/Tag (Deckel 10)")), ("ok", True))
    b = ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 5), _z("2026-12-21", "microsoft", "m2", "Active", 5.01)]
    u = fall(b)
    gleich("Deckel: 10.01 → ⚠️", u["art"], "warn")
    frei = [_z("2026-12-21", "google", "g2", "ENABLED", 10), _z("2026-12-21", "meta", "120255182798900202", "ACTIVE", 28.12)]
    gleich("Einzelfreigabe: Meta-Autopilot 28.12 + 10 andere ist in Ordnung", fall(ruhig() + frei)["art"], "ok")
    mehr = [frei[0], _z("2026-12-21", "meta", "120255182798900202", "ACTIVE", 40)]
    gleich("Einzelfreigabe: dieselbe Kampagne mit CHF 40 → ⚠️", fall(ruhig() + mehr)["art"], "warn")
    andere = [frei[0], _z("2026-12-21", "meta", "999", "ACTIVE", 28.12)]
    gleich("Einzelfreigabe: eine andere Meta-Kampagne ist nicht freigegeben → ⚠️", fall(ruhig() + andere)["art"], "warn")
    enthaelt("Deckel: die Zeile nennt Summe und Deckel", u["zeile"], "Deckel überschritten (CHF 10.01 > 10)")
    gleich("Deckel: die ⚠️-Zeile beginnt mit «⚠️ ADS:»", u["zeile"].startswith(WARN + " ADS: "), True)
    b = ruhig() + [_z("2026-12-21", "google", "g2", "PAUSED", 20), _z("2026-12-21", "microsoft", "m2", "Active", 5)]
    gleich("Deckel: eine pausierte Kampagne mit CHF 20 zählt nicht", fall(b)["zeile"].startswith("ADS: eingeschaltet CHF 5.00/Tag"), True)
    b = ruhig() + [_z("2026-12-21", "tiktok", "t2", "ENABLE", 6), _z("2026-12-21", "meta", "f2", "ACTIVE", 5)]
    gleich("Deckel: über Plattformen summiert (TikTok 6 + Meta 5 = 11) → ⚠️", fall(b)["art"], "warn")
    b = ruhig() + [_z("2026-12-21", "microsoft", "m2", "BudgetPaused", 11)]
    gleich("Deckel: Microsoft «BudgetPaused» ist eingeschaltet (Budget des Tages verbraucht, morgen läuft sie wieder)", fall(b)["art"], "warn")

    # --- Enddatum ---
    b = ruhig() + [_z("2026-12-21", "meta", "f2", "ACTIVE", None, ende="2026-12-16T23:59:00+0100")]
    gleich("Ende: Meta ACTIVE, aber seit 16.12. abgelaufen und ohne Budget → zählt nicht, kein ⚠️", fall(b)["zeile"], OK_RUHIG)
    gleich("Ende: der Bericht nennt die abgelaufene Kampagne mit Status «an» als Hinweis", [h.split(" ")[0] for h in fall(b)["hinweise"]], ["ABGELAUFEN"])
    b = ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 11, ende="2026-12-31 23:59:59")]
    gleich("Ende: liegt in der Zukunft → Kampagne zählt (11 > 10) → ⚠️", fall(b)["art"], "warn")
    b = ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 11, ende="2026-12-22T04:00:00")]
    gleich("Ende ohne Zeitzone vor 6 h: Kulanz 12 h, zählt noch → ⚠️", fall(b)["art"], "warn")
    b = ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 11, ende="2026-12-21T21:00:00")]
    gleich("Ende ohne Zeitzone vor 13 h: vorbei → kein ⚠️", fall(b)["art"], "ok")
    b = ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 11, ende="2026-12-22T09:59:00Z")]
    gleich("Ende MIT Zeitzone vor 1 min: genau, keine Kulanz → kein ⚠️", fall(b)["art"], "ok")
    b = ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 11, ende="2026-12-21")]
    gleich("Ende nur als Datum (gestern): bis 12:00 UTC des Folgetags Kulanz → ⚠️ um 10:00", fall(b)["art"], "warn")
    gleich("Ende nur als Datum (gestern): um 12:01 UTC vorbei", fall(b, jetzt=T("2026-12-22T12:01:00Z"))["art"], "ok")
    gleich("ende_normal: Zone wird nach UTC gerechnet", ende_normal("2026-12-16T23:59:00+0100"), "2026-12-16T22:59:00Z")
    gleich("ende_normal: ohne Zone bleibt ohne Zone", ende_normal("2026-12-31 23:59:59"), "2026-12-31T23:59:59")
    gleich("ende_normal: leer bleibt leer", (ende_normal(None), ende_normal("")), ("", ""))

    # --- «Active» ohne Budget ---
    b = ruhig() + [_z("2026-12-21", "meta", "f2", "ACTIVE", None)]
    u = fall(b)
    gleich("eingeschaltet ohne Tagesbudget (null) → ⚠️, nie CHF 0", u["art"], "warn")
    enthaelt("ohne Budget: Grund und «mindestens»", u["zeile"], "eingeschaltet ohne Tagesbudget: meta «Kampagne f2»")
    enthaelt("ohne Budget: die Summe heisst «mindestens»", u["zeile"], "eingeschaltet mindestens CHF 0.00/Tag")
    b = ruhig() + [_z("2026-12-21", "tiktok", "t2", "ENABLE", 0)]
    gleich("eingeschaltet mit Tagesbudget 0 (TikTok: Budget liegt auf der Anzeigengruppe) → ⚠️", fall(b)["art"], "warn")
    b = ruhig() + [_z("2026-12-21", "meta", "f2", "PAUSED", None)]
    gleich("pausiert ohne Budget ist kein ⚠️", fall(b)["art"], "ok")

    # --- Währung ---
    b = ruhig() + [_z("2026-12-21", "meta", "f2", "ACTIVE", 4, waehrung="EUR"), _z("2026-12-21", "google", "g2", "ENABLED", 5)]
    u = fall(b)
    gleich("Fremdwährung: EUR 4 + CHF 5 wäre 9 ≤ 10 — trotzdem ⚠️", u["art"], "warn")
    enthaelt("Fremdwährung: Grund", u["zeile"], "Fremdwährung (nicht in CHF gezählt): EUR meta «Kampagne f2»")
    enthaelt("Fremdwährung: der Betrag steht NICHT in der CHF-Summe", u["zeile"], "eingeschaltet CHF 5.00/Tag")
    b = ruhig() + [_z("2026-12-21", "meta", "f2", "PAUSED", 4, kosten=7, klicks=3, waehrung="EUR")]
    u = fall(b)
    gleich("Fremdwährung auch pausiert → ⚠️ (die Summen stimmen sonst nicht)", u["art"], "warn")
    enthaelt("Fremdwährung: Kosten in EUR stehen nicht in «gestern CHF»", u["zeile"], "gestern (21.12.) CHF 0.00, 0 Klicks")

    # --- Alter des Stands ---
    gleich("Stand genau 36 h alt ist noch in Ordnung", fall(ruhig(), jetzt=T("2026-12-23T21:50:00Z"))["art"], "ok")
    u = fall(ruhig(), jetzt=T("2026-12-23T21:51:00Z"))
    gleich("Stand 36 h + 1 min → ⚠️", u["art"], "warn")
    enthaelt("alter Stand: Grund nennt Stunden und Plattformen", u["zeile"], "Stand 36 h alt (google, meta, microsoft, tiktok)")
    frisch = [z for z in ruhig("2026-12-23") if z["plattform"] != "meta"]
    alle = ledger((GELESEN, ruhig()), ("2026-12-24T09:50:00Z", frisch))
    u = auswerten(alle, T("2026-12-24T10:00:00Z"))
    gleich("alter Stand zählt je Plattform: drei frisch, Meta 48 h alt → ⚠️", u["art"], "warn")
    enthaelt("alter Stand je Plattform: nur Meta genannt", u["zeile"], "Stand 48 h alt (meta)")
    enthaelt("Stand in der Zeile = die älteste Plattform", u["zeile"], "Stand 2026-12-22")
    enthaelt("«gestern» = der Tag vor dem Stand der ÄLTESTEN Plattform (nicht der frischesten)", u["zeile"], "gestern (21.12.)")

    # --- leer, fehlend, unklar ---
    gleich("leeres Ledger → unklar", auswerten([], JETZT)["art"], "unklar")
    enthaelt("leeres Ledger: die Zeile sagt «unklar»", auswerten([], JETZT)["zeile"], f"{WARN} ADS: unklar (Ledger leer")
    u = fall([z for z in ruhig() if z["plattform"] != "tiktok"])
    gleich("eine der vier Plattformen fehlt → ⚠️", u["art"], "warn")
    enthaelt("Plattform fehlt: Grund", u["zeile"], "Plattform fehlt im Stand: tiktok")
    gleich("nur eine gemeldete App-Bewerbung, keine der vier Plattformen → unklar",
           fall([_z("2026-12-21", "instagram_app", "boost", "AKTIV", 5, ende="2026-12-24")])["art"], "unklar")
    kaputt = ledger((GELESEN, ruhig()))
    kaputt[0] = dict(kaputt[0], status="SERVING")
    gleich("unbekannter Status im Ledger → unklar, nie «aus»", auswerten(kaputt, JETZT)["art"], "unklar")
    zwei = ledger((GELESEN, ruhig() + [_z(t, "google", "g2", "PAUSED", 5) for t in ("2026-12-20", "2026-12-21")]))
    zwei = [dict(z, tagesbudget_chf=20.0) if (z["kampagne_id"], z["datum"]) == ("g2", "2026-12-20") else z for z in zwei]
    gleich("zwei Stände derselben Kampagne im selben Stoss (Ledger von Hand geändert) → unklar, nie die jüngere Zeile geraten", auswerten(zwei, JETZT)["art"], "unklar")
    zukunft = ledger((GELESEN, ruhig()))
    gleich("Lesestempel im Ledger liegt in der Zukunft → unklar", auswerten(zukunft, T("2026-12-22T09:40:00Z"))["art"], "unklar")
    gleich("Lesestempel 5 min vor der Uhr ist Uhrenabweichung, kein Fehler", auswerten(zukunft, T("2026-12-22T09:45:00Z"))["art"], "ok")

    # --- CHF 15 ohne Warenkorb/Kauf ---
    def teuer(*tage, status="ENABLED", **mehr):
        return ruhig() + [_z(tag, "google", "g2", status, 5, kosten=k, klicks=9, impr=90, **dict(mehr, **extra)) for tag, k, extra in tage]

    u = fall(teuer(("2026-12-20", 7.5, {}), ("2026-12-21", 7.49, {})))
    gleich("14.99 ohne Warenkorb → noch kein ⚠️", u["art"], "ok")
    u = fall(teuer(("2026-12-20", 7.5, {}), ("2026-12-21", 7.5, {})))
    gleich("15.00 ohne Warenkorb → ⚠️", u["art"], "warn")
    enthaelt("CHF 15: Grund nennt Betrag und Kampagne", u["zeile"], "ohne Warenkorb/Kauf: CHF 15.00 google «Kampagne g2»")
    gleich("CHF 15: ein Shopify-Warenkorb setzt zurück (CHF 16 davor zählen nicht mehr)", fall(teuer(("2026-12-20", 16, {}), ("2026-12-21", 1, {"warenkoerbe": 1})))["art"], "ok")
    gleich("CHF 15: ein Shopify-Kauf setzt zurück", fall(teuer(("2026-12-20", 16, {}), ("2026-12-21", 1, {"kaeufe": 1})))["art"], "ok")
    gleich("CHF 15: eine Conversion der Plattform setzt zurück", fall(teuer(("2026-12-20", 16, {}), ("2026-12-21", 1, {"conv": 1})))["art"], "ok")
    gleich("CHF 15: die Kosten am Tag des Warenkorbs selbst zählen nicht (CHF 16 an diesem Tag → kein ⚠️)", fall(teuer(("2026-12-20", 3, {}), ("2026-12-21", 16, {"warenkoerbe": 1})))["art"], "ok")
    gleich("CHF 15: der Tag des Warenkorbs zählt nicht, die Tage danach schon (16 nach dem Warenkorb → ⚠️)",
           fall(teuer(("2026-12-19", 3, {"warenkoerbe": 1}), ("2026-12-20", 8, {}), ("2026-12-21", 8, {})))["art"], "warn")
    gleich("CHF 15: Warenkorb «null» (nicht messbar) ist kein Warenkorb", fall(teuer(("2026-12-20", 9, {"warenkoerbe": None}), ("2026-12-21", 9, {"warenkoerbe": None})))["art"], "warn")
    gleich("CHF 15: eine pausierte Kampagne mit CHF 59 lärmt nicht", fall(teuer(("2026-12-20", 30, {}), ("2026-12-21", 29, {}), status="PAUSED"))["art"], "ok")
    alle = ledger(("2026-12-20T09:50:00Z", ruhig("2026-12-19") + [_z("2026-12-18", "google", "g2", "PAUSED", 5, kosten=22.85, klicks=59, impr=5000),
                                                                  _z("2026-12-19", "google", "g2", "PAUSED", 5)]),
                  ("2026-12-21T09:50:00Z", ruhig("2026-12-20") + [_z("2026-12-20", "google", "g2", "PAUSED", 5)]),
                  (GELESEN, ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 5, kosten=4, klicks=9, impr=90)]))
    u = auswerten(alle, JETZT)
    gleich("CHF 15: gezählt wird ab dem letzten Einschalten — alte CHF 22.85 aus der Zeit vor der Pause zählen nicht", u["art"], "ok")
    gleich("CHF 15: der Bericht kennt Laufbeginn und Betrag", [(k["lauf_seit"], k["ohne_signal_chf"]) for k in u["kampagnen"] if k["zeile"]["kampagne_id"] == "g2"], [("2026-12-21", 4.0)])
    gleich("lauf_zeilen: bricht an der ersten Zeile mit «aus» ab", [z["datum"] for z in lauf_zeilen([dict(z, status=s) for z, s in zip(
        [{"plattform": "google", "datum": "a"}, {"plattform": "google", "datum": "b"}, {"plattform": "google", "datum": "c"}], ("ENABLED", "PAUSED", "ENABLED"))])], ["c"])

    # --- gestern gemessen? Tageslücken? ---
    u = fall(ruhig() + [_z("2026-12-20", "google", "g2", "PAUSED", 5, kosten=3)])
    gleich("gestern fehlt für eine Kampagne des Stands → ⚠️ (die Kosten von gestern wären sonst still 0)", u["art"], "warn")
    enthaelt("gestern fehlt: Grund", u["zeile"], "gestern (21.12.) nicht gemessen: google «Kampagne g2»")
    u = fall(ruhig() + [_z("2026-12-20", "google", "g2", "ENABLED", 5, kosten=3)])
    gleich("gestern fehlt bei einer eingeschalteten Kampagne: EIN Grund, nicht zusätzlich «Tageszeilen fehlen»", u["gruende"], ["gestern (21.12.) nicht gemessen: google «Kampagne g2»"])
    alle = ledger(("2026-12-19T09:50:00Z", ruhig("2026-12-18") + [_z("2026-12-18", "google", "g2", "ENABLED", 5, kosten=5, impr=9)]),
                  (GELESEN, ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 5, kosten=5, impr=9)]))
    u = auswerten(alle, JETZT)
    gleich("Tageslücke im Lauf einer eingeschalteten Kampagne (19./20.12. fehlen) → ⚠️", u["art"], "warn")
    enthaelt("Tageslücke: Grund nennt die Tage", u["zeile"], "Tageszeilen fehlen: google «Kampagne g2» 19.12., 20.12.")
    alle = ledger(("2026-12-19T09:50:00Z", ruhig("2026-12-18") + [_z("2026-12-18", "google", "g2", "PAUSED", 5)]),
                  (GELESEN, ruhig() + [_z("2026-12-21", "google", "g2", "PAUSED", 5)]))
    gleich("Tageslücke bei einer pausierten Kampagne ist kein ⚠️", auswerten(alle, JETZT)["art"], "ok")
    b = ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 5, kosten=1.5, klicks=4, impr=40, kaeufe=1), _z("2026-12-21", "tiktok", "t1", "DISABLE", 5, kosten=2.25, klicks=6, conv=2)]
    b = [z for z in b if not (z["kampagne_id"] == "t1" and z["kosten_chf"] == 0)]
    enthaelt("gestern: Kosten und Klicks über alle Plattformen, Käufe = Shopify-Feld, sonst Conversions", fall(b)["zeile"], "gestern (21.12.) CHF 3.75, 10 Klicks, 3 Käufe")
    b = ruhig() + [_z("2026-12-22", "google", "g1", "PAUSED", 5, kosten=9, klicks=9)]
    enthaelt("gestern: die Teilzeile von heute zählt nicht mit", fall(b)["zeile"], "gestern (21.12.) CHF 0.00, 0 Klicks")

    # --- gemeldete App-Bewerbung ---
    b = ruhig() + [_z("2026-12-18", "instagram_app", "boost", "AKTIV", 6, ende="2026-12-24", quelle="Betreiber-Screenshot"), _z("2026-12-21", "google", "g2", "ENABLED", 5)]
    gleich("App-Bewerbung zählt bis zum Enddatum zum Deckel (6 + 5 = 11) → ⚠️", fall(b)["art"], "warn")
    alle = ledger((GELESEN, b), ("2026-12-25T09:50:00Z", ruhig("2026-12-24") + [_z("2026-12-24", "google", "g2", "ENABLED", 5)] +
                                 [_z(t, "google", "g2", "ENABLED", 5) for t in ("2026-12-22", "2026-12-23")]))
    u = auswerten(alle, T("2026-12-25T12:01:00Z"))
    gleich("App-Bewerbung: nach dem Enddatum nur noch Google CHF 5, kein ⚠️ — und ihr alter Lesestempel macht den Stand nicht alt", (u["art"], u["zeile"].startswith("ADS: eingeschaltet CHF 5.00/Tag")), ("ok", True))
    gleich("App-Bewerbung laufend ohne Enddatum wird abgelehnt", len(stoss([_z("2026-12-18", "instagram_app", "boost", "AKTIV", 6)])[1]), 1)
    alle = ledger((GELESEN, ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 5), _z("2026-12-21", "instagram_app", "boost", "AKTIV", 6, ende="2026-12-28")]),
                  ("2026-12-22T11:00:00Z", [_z("2026-12-22", "instagram_app", "boost", "BEENDET", 6)]))
    u = auswerten(alle, T("2026-12-22T11:05:00Z"))
    gleich("App-Bewerbung: die JÜNGSTE Meldung gilt (BEENDET nach AKTIV → nur Google CHF 5, kein ⚠️)", (u["art"], u["zeile"].startswith("ADS: eingeschaltet CHF 5.00/Tag")), ("ok", True))
    gleich("App-Bewerbung: keine Tagesprüfung (Meldung vom 18.12. ohne Folgetage ist keine Tageslücke)",
           fall(ruhig() + [_z("2026-12-18", "instagram_app", "boost", "AKTIV", 4, ende="2026-12-28")])["art"], "ok")

    # --- Shopify «Shop Campaigns» (Prüfer 21.12.: bezahlter Kanal, Abrechnung je Neukunde, fehlte in der Plattformliste) ---
    b = ruhig() + [_z("2026-12-21", "shop_campaigns", "shop-campaigns", "AKTIV", 24, quelle="Betreiber: Shopify Admin, Marketing, Shop Campaigns")]
    u = fall(b)
    gleich("Shop Campaigns AKTIV mit CHF 24/Tag zählen zum Deckel → ⚠️", (u["art"], "Deckel überschritten (CHF 24.00 > 10)" in u["zeile"]), ("warn", True))
    gleich("Shop Campaigns ohne Enddatum werden angenommen (zählen bis zur Meldung PAUSIERT/BEENDET)", len(stoss([b[-1]])[1]), 0)
    alle = ledger((GELESEN, b), ("2026-12-22T11:00:00Z", [_z("2026-12-22", "shop_campaigns", "shop-campaigns", "PAUSIERT", 24)]))
    gleich("Shop Campaigns: Meldung PAUSIERT → zählen nicht mehr (nur Hinweis LATENT)", auswerten(alle, T("2026-12-22T11:05:00Z"))["art"], "ok")

    # --- Hinweise im Bericht ---
    b = ruhig() + [_z(t, "microsoft", "m2", "Active", 5) for t in ("2026-12-19", "2026-12-20", "2026-12-21")] + [_z("2026-12-21", "google", "g2", "PAUSED", 5.01), _z("2026-12-21", "google", "g3", "PAUSED", 5)]
    u = fall(b)
    gleich("Hinweise ändern die Ampel nicht", u["art"], "ok")
    gleich("LEERLAUF ab 3 Tageszeilen ohne Einblendung, LATENT ab Budget über CHF 5 (genau 5 nicht)", sorted(h.split(" ")[0] + " " + h.split("(")[1].split(")")[0] for h in u["hinweise"]), ["LATENT g2", "LEERLAUF m2"])
    b = ruhig() + [_z(t, "microsoft", "m2", "Active", 5) for t in ("2026-12-20", "2026-12-21")]
    gleich("LEERLAUF: 2 Tageszeilen sind noch keiner", fall(b)["hinweise"], [])
    b = ruhig() + [_z(t, "microsoft", "m2", "Active", 5, impr=(1 if t.endswith("20") else 0)) for t in ("2026-12-19", "2026-12-20", "2026-12-21")]
    gleich("LEERLAUF: eine einzige Einblendung im Lauf → kein Hinweis", fall(b)["hinweise"], [])

    # --- Rohstatus der Plattformen (Prüfer 21.12.: ohne Test) ---
    gleich("Microsoft «Suspended» zählt als eingeschaltet (CHF 11 → Deckel ⚠️)", fall(ruhig() + [_z("2026-12-21", "microsoft", "m2", "Suspended", 11)])["art"], "warn")
    gleich("Meta «WITH_ISSUES» zählt als eingeschaltet (CHF 11 → Deckel ⚠️)", fall(ruhig() + [_z("2026-12-21", "meta", "f2", "WITH_ISSUES", 11)])["art"], "warn")
    gleich("TikTok «FROZEN» zählt nicht zum Deckel (CHF 20 eingefroren, nur Hinweis)", fall(ruhig() + [_z("2026-12-21", "tiktok", "t2", "FROZEN", 20)])["art"], "ok")

    # --- Teiltag (Prüfer 21.12.: die HEUTE-Zeile des Vortags galt am nächsten Tag still als «gestern gemessen») ---
    def zt(plattform, gelesen):
        return {"datum": "2026-12-21", "plattform": plattform, "gelesen_utc": gelesen}

    gleich("ganzer Tag Google (Zürich): 21.12. gelesen 21.12. 23:59 UTC → Teiltag", ganzer_tag(zt("google", "2026-12-21T23:59:00Z")), False)
    gleich("ganzer Tag Google (Zürich): gelesen 22.12. 00:00 UTC → ganzer Tag (Grenze zählt)", ganzer_tag(zt("google", "2026-12-22T00:00:00Z")), True)
    gleich("ganzer Tag Microsoft (Pacific): gelesen 22.12. 07:59 UTC → Teiltag", ganzer_tag(zt("microsoft", "2026-12-22T07:59:00Z")), False)
    gleich("ganzer Tag Microsoft (Pacific): gelesen 22.12. 08:00 UTC → ganzer Tag", ganzer_tag(zt("microsoft", "2026-12-22T08:00:00Z")), True)
    gleich("ganzer Tag: Plattform ohne Eintrag → spätestes Tagesende (07:59 UTC = Teiltag)", ganzer_tag(zt("instagram_app", "2026-12-22T07:59:00Z")), False)
    alle = ledger(("2026-12-21T17:37:00Z", ruhig("2026-12-20") + ruhig("2026-12-21")), ("2026-12-22T09:50:00Z", ruhig("2026-12-22")))
    u = auswerten(alle, JETZT)
    gleich("Teiltag: gestern nur am Vortag um 17:37 UTC gelesen, der Lauf liest nur HEUTE → ⚠️ (vorher still «gemessen»)", u["art"], "warn")
    enthaelt("Teiltag: Grund nennt Tag und Kampagnen", u["zeile"], "gestern (21.12.) nur als Teiltag gelesen (vor Tagesende des Kontos): google «Kampagne g1»")
    alle = ledger(("2026-12-21T17:37:00Z", ruhig("2026-12-20") + ruhig("2026-12-21")), ("2026-12-22T09:50:00Z", ruhig("2026-12-21") + ruhig("2026-12-22")))
    gleich("Teiltag: liest der nächste Lauf GESTERN nach, ersetzt der ganze Tag den Teiltag → ok", auswerten(alle, JETZT)["art"], "ok")
    alle = ledger(("2026-12-20T17:00:00Z", ruhig("2026-12-19") + ruhig("2026-12-20") + [_z(t, "google", "g2", "ENABLED", 5, kosten=1, impr=9) for t in ("2026-12-19", "2026-12-20")]),
                  (GELESEN, ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 5, kosten=1, impr=9)]))
    enthaelt("Teiltag im Lauf (20.12. nur am 20.12. um 17:00 gelesen) → Tageslücke mit Vermerk", auswerten(alle, JETZT)["zeile"], "Tageszeilen fehlen: google «Kampagne g2» 20.12. (Teiltag)")

    # --- Eingabe: was abgelehnt wird ---
    def abgelehnt(zeile_roh):
        return len(stoss([zeile_roh])[1])

    gut = _z("2026-12-21", "google", "g1", "PAUSED", 5, kosten="10.52", klicks="35", impr=2084.0, conv="0")
    fertig, f = stoss([gut])
    gleich("Zahlen als Zeichenkette (Microsoft, TikTok) gelten", (f, fertig[0]["kosten_chf"], fertig[0]["klicks"], fertig[0]["impressionen"]), ([], 10.52, 35, 2084))
    gleich("Status wird gross gespeichert (Microsoft «Paused»)", stoss([_z("2026-12-21", "microsoft", "m1", "Paused", 5)])[0][0]["status"], "PAUSED")
    hypd = {"campaign__id": 24637553211, "campaign__name": "Bessere Produkte 1712", "campaign__status": "ENABLED", "metrics__cost": 31.0, "metrics__clicks": 80}
    f = stoss([hypd])[1]
    gleich("HYPD-Rohzeile (campaign__id, metrics__cost) wird abgelehnt statt als CHF 0 gelesen", len(f), 1)
    enthaelt("HYPD-Rohzeile: die Meldung nennt die fremden Felder", f[0], "unbekannte Felder: campaign__id")
    ohne = dict(gut)
    del ohne["kosten_chf"]
    gleich("Pflichtfeld fehlt (kosten_chf) → abgelehnt", abgelehnt(ohne), 1)
    gleich("vertipptes Zusatzfeld («warenkorb» statt «warenkoerbe») → abgelehnt, nicht still übergangen", abgelehnt(dict(gut, warenkorb=1)), 1)
    for feld, wert, was in (("kosten_chf", None, "Kosten null"), ("kosten_chf", "", "Kosten leer"), ("kosten_chf", "1.68%", "Prozentzeichen"), ("kosten_chf", "10,52", "Komma"),
                            ("kosten_chf", -1, "negativ"), ("kosten_chf", True, "Wahrheitswert"), ("kosten_chf", 22850000, "Mikros statt Franken"),
                            ("tagesbudget_chf", 5000000, "Budget in Mikros"), ("klicks", 2.5, "halbe Klicks"), ("klicks", None, "Klicks null"), ("impressionen", "viele", "Text statt Zahl"),
                            ("conversions", None, "Conversions null"), ("warenkoerbe", 1.5, "halber Warenkorb"), ("datum", "2026-12-21 00:00:00", "Datum mit Uhrzeit"),
                            ("datum", "21.12.2026", "deutsches Datum"), ("datum", "2026-12-24", "Datum nach dem Lesen"), ("plattform", "google_ads", "fremde Plattform"),
                            ("status", "SERVING", "unbekannter Status"), ("status", "", "leerer Status"), ("waehrung", "Franken", "kein Kürzel"), ("waehrung", "", "Währung leer"),
                            ("kampagne_id", "", "ID leer"), ("kampagne", " ", "Name leer"), ("quelle_konnektor", "", "Quelle leer"), ("ende", "bald", "Ende Unsinn")):
        gleich(f"abgelehnt: {was}", abgelehnt(dict(gut, **{feld: wert})), 1)
    gleich("angenommen: Datum einen Tag nach dem Lesetag (Zeitzone des Kontos)", abgelehnt(dict(gut, datum="2026-12-23")), 0)
    gleich("angenommen: warenkoerbe/kaeufe null = nicht messbar", stoss([dict(gut, warenkoerbe=None, kaeufe=None)])[0][0]["warenkoerbe"], None)
    gleich("angenommen: tagesbudget_chf null", stoss([dict(gut, tagesbudget_chf=None)])[0][0]["tagesbudget_chf"], None)
    gleich("Tabulator und Zeilenumbruch im Namen werden zu Leerzeichen", stoss([dict(gut, kampagne="A\tB\nC")])[0][0]["kampagne"], "A B C")
    gleich("abgelehnt: doppelte Zeile im Stoss", len(stoss([gut, dict(gut)])[1]), 1)
    gleich("abgelehnt: zwei Stände derselben Kampagne im Stoss", len(stoss([gut, dict(gut, datum="2026-12-20", status="ENABLED")])[1]), 1)
    gleich("abgelehnt: leere Liste", len(stoss([])[1]), 1)
    gleich("abgelehnt: fremdes Feld oben", len(pruefe_eingabe({"zeilen": [gut], "stand": "x"}, JETZT)[1]), 1)
    gleich("abgelehnt: gelesen_utc in der Zukunft", len(stoss([gut], gelesen="2027-12-22T09:50:00Z")[1]), 1)
    gleich("abgelehnt: gelesen_utc ohne Zeitzone", len(stoss([gut], gelesen="2026-12-22T09:50:00")[1]), 1)
    gleich("ohne gelesen_utc gilt die Uhr", pruefe_eingabe([gut], JETZT)[0][0]["gelesen_utc"], "2026-12-22T10:00:00Z")
    gleich("Quittung «Plattform ohne Kampagne» gilt", abgelehnt(_z("2026-12-21", "tiktok", "-", "KEINE_KAMPAGNE", None)), 0)
    gleich("Quittung mit echter ID wird abgelehnt", abgelehnt(_z("2026-12-21", "tiktok", "t1", "KEINE_KAMPAGNE", None)), 1)
    gleich("ID «-» mit echtem Status wird abgelehnt", abgelehnt(_z("2026-12-21", "tiktok", "-", "ENABLE", 5)), 1)

    # --- gegen das Ledger: nichts fällt still heraus ---
    alt = ledger((GELESEN, ruhig() + [_z("2026-12-21", "google", "g2", "ENABLED", 5)]))
    neu = stoss(ruhig("2026-12-22"), "2026-12-23T09:50:00Z", T("2026-12-23T10:00:00Z"))[0]
    f = pruefe_gegen_ledger(neu, alt)
    gleich("Kampagne des letzten Stands fehlt im neuen Stoss → abgelehnt", len(f), 1)
    enthaelt("fehlende Kampagne: die Meldung nennt sie", f[0], "google: Kampagne g2 stand im letzten Stand und fehlt jetzt")
    neu = stoss(ruhig("2026-12-22") + [_z("2026-12-22", "google", "g2", "REMOVED", 5)], "2026-12-23T09:50:00Z", T("2026-12-23T10:00:00Z"))[0]
    gleich("als REMOVED eingetragen → angenommen", pruefe_gegen_ledger(neu, alt), [])
    danach = zusammenfuehren(alt, neu)[0]
    neu = stoss(ruhig("2026-12-23"), "2026-12-24T09:50:00Z", T("2026-12-24T10:00:00Z"))[0]
    gleich("eine gelöschte Kampagne muss im nächsten Stoss nicht mehr stehen", pruefe_gegen_ledger(neu, danach), [])
    u = auswerten(danach, T("2026-12-23T10:00:00Z"))
    gleich("eine gelöschte Kampagne zählt nicht zum Stand", [k["zeile"]["kampagne_id"] for k in u["kampagnen"] if k["zeile"]["plattform"] == "google"], ["g1"])
    neu = stoss(ruhig("2026-12-20"), "2026-12-21T09:50:00Z", T("2026-12-22T10:00:00Z"))[0]
    gleich("ein Stoss, der älter ist als der Stand im Ledger → abgelehnt", len(pruefe_gegen_ledger(neu, alt)), 4)
    nur_meta = stoss([_z("2026-12-22", "meta", "f1", "PAUSED", 5)], "2026-12-23T09:50:00Z", T("2026-12-23T10:00:00Z"))[0]
    gleich("ein Stoss nur für eine Plattform ist erlaubt (die anderen altern)", pruefe_gegen_ledger(nur_meta, alt), [])
    alle = ledger((GELESEN, ruhig()), ("2026-12-23T09:50:00Z", [z for z in ruhig("2026-12-22") if z["plattform"] != "tiktok"] + [_z("2026-12-22", "tiktok", "t1", "DELETE", 5)]),
                  ("2026-12-24T09:50:00Z", [z for z in ruhig("2026-12-23") if z["plattform"] != "tiktok"] + [_z("2026-12-23", "tiktok", "-", "KEINE_KAMPAGNE", None)]))
    gleich("Plattform ohne Kampagne: die Quittung hält den Stand frisch, kein ⚠️", auswerten(alle, T("2026-12-24T10:00:00Z"))["art"], "ok")

    # --- zusammenführen: idempotent, ersetzt statt zu verdoppeln ---
    a = stoss(ruhig())[0]
    alle, n, e, g = zusammenfuehren([], a)
    gleich("erster Stoss: 4 neu", (len(alle), n, e, g), (4, 4, 0, 0))
    alle2, n, e, g = zusammenfuehren(alle, stoss(ruhig())[0])
    gleich("derselbe Stoss noch einmal: nichts neu, nichts ersetzt, Ledger gleich", (alle2 == alle, n, e, g), (True, 0, 0, 4))
    gleich("derselbe Stoss noch einmal: derselbe Dateitext", ledger_text(alle2), ledger_text(alle))
    c = stoss([dict(z, kosten_chf=3) if z["plattform"] == "google" else z for z in ruhig()], "2026-12-22T09:55:00Z")[0]
    alle3, n, e, g = zusammenfuehren(alle, c)
    gleich("geänderter Wert: ersetzt, nicht verdoppelt", (len(alle3), n, e, [z["kosten_chf"] for z in alle3 if z["plattform"] == "google"]), (4, 0, 4, [3.0]))

    if fehler and os.environ.get("ADS_TAGESSTAND_MUTATION"):   # in der Mutationsprobe genügt ein Fehler; der teure Teil (Befehle an einer Kopie) entfällt
        print(f"SELBSTTEST FEHLER (früher Abbruch in der Mutationsprobe, {len(fehler)} Fehler):\n  " + "\n  ".join(fehler[:3]))
        return 1

    # --- Datei: schreiben, lesen, Kopie an anderem Pfad ---
    echt = os.path.join(BAUM, LEDGER_REL)

    def abdruck(pfad):
        return hashlib.sha256(open(pfad, "rb").read()).hexdigest() if os.path.exists(pfad) else None

    vorher = abdruck(echt)
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x", "ledger.tsv")
        gleich("fehlende Datei → unklar", urteil(p, JETZT)[0]["art"], "unklar")
        enthaelt("fehlende Datei: Zeile", urteil(p, JETZT)[0]["zeile"], f"{WARN} ADS: unklar (kein Ledger")
        schreibe_ledger(p, [])
        gleich("nur Kopfzeile → unklar (leer)", urteil(p, JETZT)[0]["art"], "unklar")
        schreibe_ledger(p, alle3)
        gleich("geschrieben und wieder gelesen: dieselben Zeilen", lese_ledger(p), alle3)
        gleich("kein halbes Schreiben bleibt liegen", os.listdir(os.path.dirname(p)), ["ledger.tsv"])
        text = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(text.replace("\tPAUSED\t", "\tSERVING\t", 1))
        gleich("Ledger mit unbekanntem Status (von Hand geändert) → unklar", urteil(p, JETZT)[0]["art"], "unklar")
        open(p, "w", encoding="utf-8").write(text + "kaputt\tzeile\n")
        gleich("Ledger mit kaputter Zeile → unklar", urteil(p, JETZT)[0]["art"], "unklar")
        letzte = text.strip().split("\n")[-1]
        open(p, "w", encoding="utf-8").write(text + letzte + "\n")
        gleich("Ledger mit derselben Zeile doppelt (Schwanz-Union nach Rewind) → einmal gezählt, nicht unklar", lese_ledger(p), alle3)
        anders = letzte.split("\t")
        anders[SPALTEN.index("kosten_chf")] = "7.77"
        open(p, "w", encoding="utf-8").write(text + "\t".join(anders) + "\n")
        gleich("Ledger: doppelter Schlüssel aus DERSELBEN Lesung mit anderem Wert → unklar (nie geraten)", urteil(p, JETZT)[0]["art"], "unklar")
        aelter = list(anders)
        aelter[SPALTEN.index("gelesen_utc")] = "2026-12-21T17:37:00Z"
        open(p, "w", encoding="utf-8").write(text + "\t".join(aelter) + "\n")
        gleich("Ledger: ältere Lesung hinten angehängt (Union) → die jüngere gilt",
               [z["kosten_chf"] for z in lese_ledger(p) if schluessel(z) == schluessel(alle3[-1])], [alle3[-1]["kosten_chf"]])
        open(p, "w", encoding="utf-8").write(text.replace(letzte + "\n", "\t".join(aelter) + "\n") + letzte + "\n")
        gleich("Ledger: jüngere Lesung hinten angehängt → die jüngere gilt",
               [z["kosten_chf"] for z in lese_ledger(p) if schluessel(z) == schluessel(alle3[-1])], [alle3[-1]["kosten_chf"]])
        open(p, "w", encoding="utf-8").write(text.replace("T09:55:00Z\n", "T09:55:00\n", 1))
        gleich("Ledger mit Lesestempel ohne Zeitzone → unklar", urteil(p, JETZT)[0]["art"], "unklar")
        open(p, "w", encoding="utf-8").write(text.replace("\tgoogle\tg1\t", "\tgoogle\t\t", 1))
        gleich("Ledger mit leerer Kampagnen-ID → unklar", urteil(p, JETZT)[0]["art"], "unklar")
        open(p, "w", encoding="utf-8").write(text.replace("\tPAUSED\t", "\t\t", 1))
        gleich("Ledger mit leerem Status → unklar (nie als «ohne Kampagne» gelesen)", urteil(p, JETZT)[0]["art"], "unklar")
        open(p, "w", encoding="utf-8").write(text.replace("datum\tplattform", "tag\tplattform", 1))
        gleich("Ledger mit fremder Kopfzeile → unklar", urteil(p, JETZT)[0]["art"], "unklar")

        # die Befehle an einer KOPIE an einem anderen Pfad: kein fest verdrahteter Repo-Pfad, das echte Ledger bleibt unberührt
        kopie = os.path.join(td, "kopie", "tools", "ads_tagesstand.py")
        os.makedirs(os.path.dirname(kopie))
        shutil.copy(os.path.abspath(__file__), kopie)
        eingabe = os.path.join(td, "stoss.json")
        json.dump({"gelesen_utc": GELESEN, "zeilen": ruhig() + [_z("2026-12-21", "microsoft", "m2", "Active", 5)]}, open(eingabe, "w", encoding="utf-8"), ensure_ascii=False)
        schlecht = os.path.join(td, "schlecht.json")
        json.dump({"gelesen_utc": GELESEN, "zeilen": ruhig() + [dict(_z("2026-12-21", "microsoft", "m2", "Active", 5), kosten_chf="1.68%")]}, open(schlecht, "w", encoding="utf-8"))
        doppelfeld = os.path.join(td, "doppelfeld.json")
        open(doppelfeld, "w", encoding="utf-8").write('[{"datum": "2026-12-21", "datum": "2026-12-20"}]')

        def lauf(*args, **umgebung):
            env = {k: v for k, v in os.environ.items() if not k.startswith("ADS_TAGESSTAND_")}
            env["ADS_TAGESSTAND_JETZT"] = "2026-12-22T10:00:00Z"
            env.update(umgebung)
            r = subprocess.run([sys.executable, "-I", kopie] + list(args), capture_output=True, text=True, timeout=60, env=env)
            return r.returncode, (r.stdout + r.stderr).strip()

        ziel = os.path.join(td, "kopie", LEDGER_REL)
        rc, aus = lauf("--pfad")
        neben_sich = (rc, aus) == (0, ziel)
        gleich("Kopie: sie würde NEBEN sich schreiben (dropship/ unter ihrem eigenen Baum), nicht ins echte Repo", (rc, aus), (0, ziel))
        woanders = os.path.join(td, "woanders", "l.tsv")
        gleich("Kopie: ADS_TAGESSTAND_DATEI lenkt den Pfad um", lauf("--pfad", ADS_TAGESSTAND_DATEI=woanders), (0, woanders))
        if neben_sich:                                       # nur dann darf die Kopie schreiben — eine Kopie mit fest verdrahtetem Pfad träfe sonst das echte Ledger
            rc, aus = lauf("--zeile")
            gleich("Kopie ohne Ledger: --zeile Exit 0 und «unklar»", (rc, aus.startswith(f"{WARN} ADS: unklar (kein Ledger")), (0, True))
            gleich("Kopie: --zeile legt keine Datei an", os.path.exists(ziel), False)
            rc, aus = lauf("--eintragen", eingabe, ADS_TAGESSTAND_JETZT="kaputt")
            gleich("Kopie: --eintragen mit unbrauchbarer Uhr → Exit 2, nichts geschrieben",
                   (rc, os.path.exists(ziel), aus.startswith("ABGELEHNT (nichts geschrieben): ADS_TAGESSTAND_JETZT")), (2, False, True))
            rc, aus = lauf("--zeile", ADS_TAGESSTAND_JETZT="kaputt")
            gleich("Kopie: --zeile mit unbrauchbarer Uhr → Exit 0 und «unklar» (nie ein Absturz ohne Zeile)", (rc, aus.startswith(f"{WARN} ADS: unklar (Werkzeug-Fehler ValueError")), (0, True))
            nan_datei = os.path.join(td, "nan.json")
            json.dump({"gelesen_utc": GELESEN, "zeilen": [dict(_z("2026-12-21", "google", "g1", "PAUSED", 5), kosten_chf=float("nan"))]}, open(nan_datei, "w", encoding="utf-8"))
            rc, aus = lauf("--eintragen", nan_datei)
            gleich("Kopie: NaN im JSON → Exit 2, nichts geschrieben", (rc, os.path.exists(ziel)), (2, False))
            enthaelt("Kopie: NaN wird schon beim Lesen beim Namen genannt", aus, "«NaN» ist keine Zahl")
            rc, aus = lauf("--eintragen", schlecht)
            gleich("Kopie: fehlerhafter Stoss → Exit 2, nichts geschrieben", (rc, os.path.exists(ziel)), (2, False))
            enthaelt("Kopie: die Ablehnung nennt Zeile und Grund", aus, "Zeile 5 (microsoft:m2 2026-12-21): kosten_chf: «1.68%» ist keine Zahl")
            rc, aus = lauf("--eintragen", doppelfeld)
            gleich("Kopie: doppeltes Feld im JSON → Exit 2", (rc, os.path.exists(ziel)), (2, False))
            enthaelt("Kopie: doppeltes Feld wird beim Namen genannt (das JSON nähme sonst still den letzten Wert)", aus, "Feld doppelt im selben Objekt: datum")
            rc, aus = lauf("--eintragen", eingabe, "--trocken")
            gleich("Kopie: --trocken schreibt nichts", (rc, os.path.exists(ziel)), (0, False))
            rc, aus = lauf("--eintragen", eingabe)
            gleich("Kopie: --eintragen schreibt neben die Kopie, Exit 0", (rc, os.path.exists(ziel)), (0, True))
            enthaelt("Kopie: --eintragen meldet die Zahlen", aus, "EINGETRAGEN: 5 Zeilen (5 neu, 0 ersetzt, 0 unverändert), Ledger 5 Zeilen")
            erster = abdruck(ziel)
            rc, aus = lauf("--eintragen", eingabe)
            gleich("Kopie: derselbe Stoss noch einmal → dieselbe Datei, Byte für Byte", (rc, abdruck(ziel)), (0, erster))
            enthaelt("Kopie: zweiter Lauf meldet «unverändert»", aus, "(0 neu, 0 ersetzt, 5 unverändert)")
            rc, aus = lauf("--zeile")
            gleich("Kopie: --zeile liest das Ledger neben der Kopie", (rc, aus), (0, "ADS: eingeschaltet CHF 5.00/Tag (Deckel 30) · gestern (21.12.) CHF 0.00, 0 Klicks, 0 Käufe · Stand 2026-12-22"))
            rc, aus = lauf("--bericht")
            gleich("Kopie: --bericht Exit 0 bei ok", rc, 0)
            enthaelt("Kopie: --bericht zeigt die eingeschaltete Kampagne", aus, "EIN  microsoft     m2")
            rc, aus = lauf("--zeile", ADS_TAGESSTAND_JETZT="2026-12-24T10:00:00Z")
            gleich("Kopie: zwei Tage später meldet --zeile den alten Stand, Exit bleibt 0", (rc, aus.startswith(f"{WARN} ADS: Stand 48 h alt")), (0, True))
            rc, aus = lauf("--bericht", ADS_TAGESSTAND_JETZT="2026-12-24T10:00:00Z")
            gleich("Kopie: --bericht Exit 1 bei ⚠️", rc, 1)
            rc, aus = lauf("--bericht", ADS_TAGESSTAND_JETZT="kaputt")
            gleich("Kopie: --bericht mit unbrauchbarer Uhr → Exit 2 und «unklar» (vorher Traceback mit Exit 1 = wie ⚠️)",
                   (rc, aus.startswith(f"{WARN} ADS: unklar (ADS_TAGESSTAND_JETZT")), (2, True))
            alt_zeile = open(ziel, encoding="utf-8").read().rstrip("\n").split("\n")[-1].split("\t")
            alt_zeile[SPALTEN.index("kosten_chf")] = "9.99"
            alt_zeile[SPALTEN.index("gelesen_utc")] = "2026-12-21T17:37:00Z"
            open(ziel, "a", encoding="utf-8").write("\t".join(alt_zeile) + "\n")          # so hängt die Schwanz-Union eine ältere Lesung an
            rc, aus = lauf("--zeile")
            gleich("Kopie: Union-Doppelzeile (ältere Lesung) → --zeile wertet die jüngere, kein «unklar»", (rc, aus.startswith("ADS: eingeschaltet CHF 5.00/Tag")), (0, True))
            rc, aus = lauf("--eintragen", eingabe)
            gleich("Kopie: --eintragen räumt die Union-Doppelzeile weg (Datei Byte für Byte wie vorher)", (rc, abdruck(ziel)), (0, erster))
            rc, aus = lauf("--eintragen", eingabe, ADS_TAGESSTAND_DATEI=woanders)
            gleich("Kopie: mit Umlenkung geschrieben wird nur dort", (rc, os.path.exists(woanders), abdruck(ziel)), (0, True, erster))
            rc, aus = lauf("--bericht", ADS_TAGESSTAND_DATEI=os.path.join(td, "gibtesnicht.tsv"))
            gleich("Kopie: --bericht Exit 2 bei unklar", rc, 2)
            open(woanders, "a", encoding="utf-8").write("kaputt\tzeile\n")
            kaputt_abdruck = abdruck(woanders)
            rc, aus = lauf("--eintragen", eingabe, ADS_TAGESSTAND_DATEI=woanders)
            gleich("Kopie: ein nicht lesbares Ledger wird nicht überschrieben (Exit 2, Datei unverändert)", (rc, abdruck(woanders)), (2, kaputt_abdruck))
            rc, aus = lauf("--gibtesnicht")
            gleich("Kopie: unbekanntes Argument → Exit 2, nichts gestartet", rc, 2)
    gleich("das echte Ledger ist nach dem Selbsttest Byte für Byte unverändert", abdruck(echt), vorher)

    # --- Verdrahtung im Keepalive (Prüfer 21.12.): genau EIN Aufruf von --zeile; fehlt das Werkzeug, stürzt es ab oder druckt es nichts → «unklar», nie Stille ---
    ka = os.path.join(BAUM, "automation", "engine_keepalive.sh")
    if os.path.exists(ka):                                   # die Kopien der Mutationsprobe haben keinen Keepalive
        aufrufe = [z for z in open(ka, encoding="utf-8").read().split("\n") if "tools/ads_tagesstand.py" in z and "--zeile" in z and not z.lstrip().startswith("#")]
        gleich("Verdrahtung: automation/engine_keepalive.sh ruft «tools/ads_tagesstand.py --zeile» genau einmal", len(aufrufe), 1)
        if len(aufrufe) == 1:
            with tempfile.TemporaryDirectory() as tk:
                os.makedirs(os.path.join(tk, "tools"))
                stub = os.path.join(tk, "tools", "ads_tagesstand.py")
                for fall, inhalt in (("Werkzeug fehlt", None), ("Werkzeug ohne Ausgabe (Exit 0)", "pass\n"), ("Werkzeug stürzt ab", "print('ADS: halb')\nraise SystemExit(3)\n")):
                    if inhalt is None:
                        if os.path.exists(stub):
                            os.remove(stub)
                    else:
                        open(stub, "w", encoding="utf-8").write(inhalt)
                    r = subprocess.run(["bash", "-c", aufrufe[0]], capture_output=True, text=True, timeout=60, env=dict(os.environ, REPO=tk))
                    gleich(f"Verdrahtung: {fall} → genau die Zeile «⚠️ ADS: unklar …»", (r.stdout.count("\n"), r.stdout.startswith(f"{WARN} ADS: unklar")), (1, True))

    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK ({zaehler[0]} Prüfungen, davon die Befehle an einer Kopie an einem anderen Pfad)")
    return 0


# ---------- Mutationsprobe ----------
ECHT_MARKE = "<<ECHTER_BAUM>>"   # wird zur Laufzeit durch den echten Repo-Pfad ersetzt (Mutant «fest verdrahteter Pfad»)

MUTATIONEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× im PROGRAMMCODE stehen (nicht in _z(), selbsttest(), mutation(), MUTATIONEN)
    # --- Deckel ---
    ("Deckel wird nicht geprüft", "    if summe > deckel:", "    if False:"),
    ("Deckel schlägt schon bei genau 10 an", "    if summe > deckel:", "    if summe >= deckel:"),
    ("Einzelfreigabe ohne Obergrenze", 'deckel += min(z["tagesbudget_chf"] or 0, EINZELFREIGABE', 'deckel += max(z["tagesbudget_chf"] or 0, EINZELFREIGABE'),
    ("Deckel steht auf 100", "DECKEL_CHF = 30.0 ", "DECKEL_CHF = 100.0 "),
    ("pausierte Kampagnen zählen zum Deckel", '    if status_art(z["plattform"], z["status"]) != "ein":\n        return False\n    grenze', '    if status_art(z["plattform"], z["status"]) not in ("ein", "aus"):\n        return False\n    grenze'),
    ("Microsoft «BudgetPaused» gilt als aus", '{"ein": {"ACTIVE", "BUDGETPAUSED", "SUSPENDED"}, "aus": {"PAUSED", "BUDGETANDMANUALPAUSED"}', '{"ein": {"ACTIVE", "SUSPENDED"}, "aus": {"PAUSED", "BUDGETPAUSED", "BUDGETANDMANUALPAUSED"}'),
    # --- Enddatum ---
    ("Enddatum wird ignoriert (abgelaufene Kampagne zählt weiter)", "    return grenze is None or jetzt <= grenze", "    return True"),
    ("jede Kampagne mit Enddatum gilt als beendet", "    return grenze is None or jetzt <= grenze", "    return grenze is None"),
    ("Enddatum ohne Zeitzone bekommt keine Kulanz", "    return z if zone else z + dt.timedelta(hours=ENDE_KULANZ_H)", "    return z"),
    ("Enddatum MIT Zeitzone bekommt Kulanz", "    return z if zone else z + dt.timedelta(hours=ENDE_KULANZ_H)", "    return z + dt.timedelta(hours=ENDE_KULANZ_H)"),
    ("Enddatum nur als Datum bekommt keine Kulanz", "        return z + dt.timedelta(hours=ENDE_KULANZ_H)\n    z, zone = _zeit(ende)", "        return z\n    z, zone = _zeit(ende)"),
    ("Zeitzone wird in die falsche Richtung gerechnet", "        z -= vorzeichen * dt.timedelta(", "        z += vorzeichen * dt.timedelta("),
    # --- eingeschaltet ohne Budget ---
    ("eingeschaltet ohne Tagesbudget (null) zählt still als CHF 0", '        if z["tagesbudget_chf"] is None or z["tagesbudget_chf"] <= 0:\n            ohne_budget.append(_wer(z))\n        else:\n            summe += z["tagesbudget_chf"]\n            deckel +=', '        summe += z["tagesbudget_chf"] or 0\n        deckel += 0 *'),
    ("eingeschaltet mit Tagesbudget 0 gilt als Budget", '        if z["tagesbudget_chf"] is None or z["tagesbudget_chf"] <= 0:', '        if z["tagesbudget_chf"] is None:'),
    ("«mindestens» fehlt in der Summe", "eingeschaltet {'mindestens ' if ohne_budget else ''}CHF", "eingeschaltet CHF"),
    # --- Währung ---
    ("Fremdwährung wird als Franken gezählt", '''        if z["waehrung"] != "CHF":\n            fremd.append(f"{z['waehrung']} {_wer(z)}")\n            continue''', "        if False:\n            continue"),
    ("Fremdwährung gemeldet, aber in die Summe gezählt", '''            fremd.append(f"{z['waehrung']} {_wer(z)}")\n            continue''', '''            fremd.append(f"{z['waehrung']} {_wer(z)}")'''),
    ("Fremdwährungs-Kosten stehen in «gestern CHF»", '    tag = [z for z in zeilen if z["datum"] == gestern.isoformat() and z["waehrung"] == "CHF"]', '    tag = [z for z in zeilen if z["datum"] == gestern.isoformat()]'),
    # --- Alter, Vollständigkeit, unklar ---
    ("alter Stand wird nicht gemeldet", "    alt = sorted(p for p, (zeit, _) in staende.items() if jetzt - zeit > dt.timedelta(hours=ALT_STUNDEN))", "    alt = []"),
    ("alter Stand schlägt schon bei genau 36 h an", "if jetzt - zeit > dt.timedelta(hours=ALT_STUNDEN))", "if jetzt - zeit >= dt.timedelta(hours=ALT_STUNDEN))"),
    ("Alter misst nur die frischeste Plattform", "    alt = sorted(p for p, (zeit, _) in staende.items() if jetzt - zeit > dt.timedelta(hours=ALT_STUNDEN))", "    alt = sorted(p for p, (zeit, _) in staende.items() if jetzt - max(t for t, _ in staende.values()) > dt.timedelta(hours=ALT_STUNDEN))"),
    ("Altersgrenze steht auf 360 h", "ALT_STUNDEN = 36 ", "ALT_STUNDEN = 360 "),
    ("Stand der Zeile = frischeste statt älteste Plattform", "    stand = min(zeit for zeit, _ in staende.values())", "    stand = max(zeit for zeit, _ in staende.values())"),
    ("fehlende Plattform wird nicht gemeldet", "    fehlend = [p for p in PFLICHT_PLATTFORMEN if p not in staende]", "    fehlend = []"),
    ("leeres Ledger ist keine eigene Meldung", '    if not zeilen:\n        return unklar("Ledger leer', '    if False:\n        return unklar("Ledger leer'),
    ("ohne eine der vier Plattformen wird trotzdem gerechnet", '    if not staende:\n        return unklar("keine der vier Plattformen im Ledger")', "    if False:\n        return None"),
    ("unbekannter Status im Ledger gilt still als aus", '        if status_art(z["plattform"], z["status"]) is None:\n            return unklar(', "        if False:\n            return unklar("),
    ("Lesestempel in der Zukunft hält den Stand frisch (Auswertung)", "    if any(zeit > jetzt + dt.timedelta(minutes=ZUKUNFT_MIN) for zeit, _ in staende.values()):", "    if False:"),
    ("Lesestempel in der Zukunft wird eingetragen", "    if gelesen > jetzt + dt.timedelta(minutes=ZUKUNFT_MIN):", "    if False:"),
    ("Uhrenabweichung 5 min wird nicht geduldet", "ZUKUNFT_MIN = 5 ", "ZUKUNFT_MIN = 0 "),
    ("gelöschte Kampagne zählt zum Stand", '            if status_art(plattform, z["status"]) in ("ein", "aus"):\n                aktuell.append(z)', "            if True:\n                aktuell.append(z)"),
    ("zwei Stände derselben Kampagne im Ledger werden hingenommen", "            if len({_stand_felder(z) for z in eigene}) != 1:", "            if False:"),
    # --- CHF 15 ohne Warenkorb/Kauf ---
    ("CHF-15-Regel aus", "        if offen >= SCHWELLE_CHF:", "        if False:"),
    ("CHF-15-Regel erst über 15", "        if offen >= SCHWELLE_CHF:", "        if offen > SCHWELLE_CHF:"),
    ("Schwelle steht auf 150", "SCHWELLE_CHF = 15.0 ", "SCHWELLE_CHF = 150.0 "),
    ("Shopify-Warenkorb zählt nicht als Signal", '    return (z["warenkoerbe"] or 0) > 0 or (z["kaeufe"] or 0) > 0 or z["conversions"] > 0', '    return (z["kaeufe"] or 0) > 0 or z["conversions"] > 0'),
    ("Shopify-Kauf zählt nicht als Signal", '    return (z["warenkoerbe"] or 0) > 0 or (z["kaeufe"] or 0) > 0 or z["conversions"] > 0', '    return (z["warenkoerbe"] or 0) > 0 or z["conversions"] > 0'),
    ("Conversion der Plattform zählt nicht als Signal", '    return (z["warenkoerbe"] or 0) > 0 or (z["kaeufe"] or 0) > 0 or z["conversions"] > 0', '    return (z["warenkoerbe"] or 0) > 0 or (z["kaeufe"] or 0) > 0'),
    ("jeder Tag gilt als Signal (die Regel schlägt nie an)", '    return (z["warenkoerbe"] or 0) > 0 or (z["kaeufe"] or 0) > 0 or z["conversions"] > 0', "    return True"),
    ("ein Signal setzt den Zähler nicht zurück", "        if signal(z):\n            summe = 0.0\n        else:", "        if signal(z):\n            pass\n        else:"),
    ("die Kosten am Signal-Tag zählen mit", "        if signal(z):\n            summe = 0.0\n        else:", '        if signal(z):\n            summe = z["kosten_chf"]\n        else:'),
    ("der Lauf endet nicht beim Ausschalten (alte Kosten zählen mit)", '        if status_art(z["plattform"], z["status"]) != "ein":\n            break\n        lauf.append(z)', "        lauf.append(z)"),
    ("pausierte Kampagnen lösen die CHF-15-Regel aus", '        lauf = lauf_zeilen(verlauf[(z["plattform"], z["kampagne_id"])]) if ein else []', '        lauf = verlauf[(z["plattform"], z["kampagne_id"])]'),
    # --- gestern gemessen, Tageslücken ---
    ("«gestern nicht gemessen» aus", "        if taeglich and not gestern_z:", "        if False:"),
    ("Teiltag gilt als ganzer Tag (gestern)", "        elif taeglich and not any(ganzer_tag(v) for v in gestern_z):", "        elif False:"),
    ("Teiltag-Grund wird nicht gemeldet", "    if teiltag:\n        gruende.append(", "    if False:\n        gruende.append("),
    ("Teiltag im Lauf zählt als gemessener Tag", '        da = {v["datum"] for v in lauf if ganzer_tag(v)}', '        da = {v["datum"] for v in lauf}'),
    ("Microsoft-Tag endet wie Zürich (Mitternacht UTC statt 08:00)", '"tiktok": 0, "microsoft": 8}', '"tiktok": 0, "microsoft": 0}'),
    ("Tagesende-Grenze zählt nicht (> statt >=)", '    return _zeit(z["gelesen_utc"])[0] >= ende', '    return _zeit(z["gelesen_utc"])[0] > ende'),
    ("Plattform ohne Eintrag: frühestes statt spätestes Tagesende", 'TAGESENDE_UTC_H.get(z["plattform"], max(TAGESENDE_UTC_H.values()))', 'TAGESENDE_UTC_H.get(z["plattform"], min(TAGESENDE_UTC_H.values()))'),
    ("«gestern» = Tag vor der FRISCHESTEN Plattform", "    gestern = stand.date() - dt.timedelta(days=1)", "    gestern = max(zeit for zeit, _ in staende.values()).date() - dt.timedelta(days=1)"),
    ("Tageslücken im Lauf werden nicht gemeldet", "        if fehlt:\n            luecken.append(", "        if False:\n            luecken.append("),
    ("Tageslücke meldet gestern doppelt", '_tage(_tag(lauf[0]["datum"]), gestern - dt.timedelta(days=1))', '_tage(_tag(lauf[0]["datum"]), gestern)'),
    ("«gestern» ist der Tag des Stands", "    gestern = stand.date() - dt.timedelta(days=1)", "    gestern = stand.date()"),
    ("Käufe: das Shopify-Feld wird ignoriert", '    kaeufe = sum(z["kaeufe"] if z["kaeufe"] is not None else z["conversions"] for z in tag)', '    kaeufe = sum(z["conversions"] for z in tag)'),
    # --- gemeldete App-Bewerbung ---
    ("App-Bewerbung zählt nicht zum Deckel", '    aktuell += [z for z in hand.values() if status_art(z["plattform"], z["status"]) in ("ein", "aus")]', "    aktuell += []"),
    ("App-Bewerbung ohne Enddatum wird eingetragen", '    if z["plattform"] in HAND_PLATTFORMEN and z["plattform"] not in OHNE_ENDE and art == "ein" and not z["ende"]:', "    if False:"),
    ("App-Bewerbung: die ÄLTESTE Meldung gilt", '(z["gelesen_utc"], z["datum"]) > (hand[k]["gelesen_utc"], hand[k]["datum"])', '(z["gelesen_utc"], z["datum"]) < (hand[k]["gelesen_utc"], hand[k]["datum"])'),
    ("App-Bewerbung unterliegt der Tagesprüfung (Lücken, CHF 15)", "        if not taeglich:\n            continue\n", ""),
    ("Shop Campaigns fehlen in der Plattformliste", '    "shop_campaigns": {"ein": {"AKTIV"}, "aus": {"PAUSIERT", "BEENDET"}, "weg": set()},\n', ""),
    ("Shop Campaigns brauchen ein Enddatum (zählen sonst nie)", 'OHNE_ENDE = ("shop_campaigns",)', "OHNE_ENDE = ()"),
    # --- Rohstatus (Prüfer 21.12.: ohne Test) ---
    ("Microsoft «Suspended» gilt als aus", '"microsoft": {"ein": {"ACTIVE", "BUDGETPAUSED", "SUSPENDED"}, "aus": {"PAUSED", "BUDGETANDMANUALPAUSED"}', '"microsoft": {"ein": {"ACTIVE", "BUDGETPAUSED"}, "aus": {"PAUSED", "BUDGETANDMANUALPAUSED", "SUSPENDED"}'),
    ("Meta «WITH_ISSUES» gilt als aus", '"meta": {"ein": {"ACTIVE", "IN_PROCESS", "WITH_ISSUES"}, "aus": {"PAUSED"}', '"meta": {"ein": {"ACTIVE", "IN_PROCESS"}, "aus": {"PAUSED", "WITH_ISSUES"}'),
    ("TikTok «FROZEN» gilt als eingeschaltet", '"tiktok": {"ein": {"ENABLE"}, "aus": {"DISABLE", "FROZEN"}', '"tiktok": {"ein": {"ENABLE", "FROZEN"}, "aus": {"DISABLE"}'),
    ("leerer Status gilt als «ohne Kampagne»", '    if status == LEER_STATUS:\n        return "leer"', '    if status in (LEER_STATUS, ""):\n        return "leer"'),
    ("der Lesestempel der App-Bewerbung macht den Stand alt", "    for plattform in PFLICHT_PLATTFORMEN:\n        stempel, stoss = letzter_stoss(zeilen, plattform)\n        if stempel is not None:", "    for plattform in STATUS:\n        stempel, stoss = letzter_stoss(zeilen, plattform)\n        if stempel is not None:"),
    # --- Hinweise ---
    ("LEERLAUF erst ab 4 Tageszeilen", "        if len(lauf) >= LEERLAUF_TAGE and sum(", "        if len(lauf) > LEERLAUF_TAGE and sum("),
    ("LEERLAUF trotz Einblendungen", '        if len(lauf) >= LEERLAUF_TAGE and sum(v["impressionen"] for v in lauf) == 0:', "        if len(lauf) >= LEERLAUF_TAGE:"),
    ("LATENT schon bei genau CHF 5", 'z["tagesbudget_chf"] > NEUSTART_CHF:', 'z["tagesbudget_chf"] >= NEUSTART_CHF:'),
    ("ABGELAUFEN-Hinweis fehlt", '            if status_art(z["plattform"], z["status"]) == "ein":\n                hinweise.append(f"ABGELAUFEN', '            if False:\n                hinweise.append(f"ABGELAUFEN'),
    # --- Eingabe ---
    ("fremde Felder werden still übergangen", '    if fremd:\n        raise Fehler("unbekannte Felder: "', '    if False:\n        raise Fehler("unbekannte Felder: "'),
    ("fehlende Pflichtzahl wird still 0", '        raise Fehler(f"{feld}: Wert fehlt (0 nur schreiben, wenn 0 gemessen wurde)")', "        return 0"),
    ("negative Zahl wird angenommen", "    if math.isnan(x) or math.isinf(x) or x < 0:", "    if False:"),
    ("Mikros/Rappen werden als Franken angenommen", "    if hoechstens is not None and x > hoechstens:", "    if False:"),
    ("halbe Klicks werden abgeschnitten", "        if x != int(x):", "        if False:"),
    ("Wahrheitswert gilt als Zahl", '    if isinstance(wert, bool):\n        raise Fehler(f"{feld}: «{wert}» ist keine Zahl")', "    if False:\n        pass"),
    ("Prozentzeichen und Komma werden weggeworfen statt abgelehnt", '    elif isinstance(wert, str) and _ZAHL_RE.match(wert.strip()):\n        x = float(wert.strip())', '    elif isinstance(wert, str) and re.sub(r"[^0-9.]", "", wert):\n        x = float(re.sub(r"[^0-9.]", "", wert))'),
    ("Datum nach dem Lesezeitpunkt wird angenommen", "    if tag > gelesen.date() + dt.timedelta(days=1):", "    if False:"),
    ("Datum darf nicht einen Tag nach dem Lesetag liegen", "    if tag > gelesen.date() + dt.timedelta(days=1):", "    if tag > gelesen.date():"),
    ("unbekannter Status wird eingetragen", "    if art is None:\n        bekannt = ", "    if False:\n        bekannt = "),
    ("Status wird nicht gross geschrieben", '    z["status"] = _text(roh["status"], "status").upper()', '    z["status"] = _text(roh["status"], "status")'),
    ("Quittung «ohne Kampagne» wird nicht geprüft", '    if (art == "leer") != (z["kampagne_id"] == LEER_ID):', "    if False:"),
    ("Währung muss kein Kürzel sein", '''    if not re.match(r"^[A-Z]{3}$", z["waehrung"]):''', "    if False:"),
    ("Tabulator im Namen bleibt stehen", r'''    text = re.sub(r"[\t\r\n]+", " ", str(wert)).strip()''', "    text = str(wert).strip()"),
    ("doppelte Zeile im Stoss wird hingenommen", '        if k in gesehen:\n            fehler.append(f"Zeile {nr}: doppelt im Stoss', '        if False:\n            fehler.append(f"Zeile {nr}: doppelt im Stoss'),
    ("zwei Stände im selben Stoss werden hingenommen", "        if wer in stand and stand[wer] != _stand_felder(z):", "        if False:"),
    ("fremdes Feld oben wird übergangen", '        if fremd:\n            fehler.append("unbekannte Felder oben: "', '        if False:\n            fehler.append("unbekannte Felder oben: "'),
    ("gelesen_utc ohne Zeitzone wird angenommen", '            if not zone:\n                raise ValueError("gelesen_utc braucht eine Zeitzone (…Z)")', "            if False:\n                pass"),
    ("NaN/Infinity im JSON werden erst später erkannt", "        return json.load(quelle, object_pairs_hook=paare, parse_constant=konstante)", "        return json.load(quelle, object_pairs_hook=paare)"),
    ("doppeltes Feld im JSON: der letzte Wert gewinnt still", '        if doppelt:\n            raise Fehler("Feld doppelt im selben Objekt: "', '        if False:\n            raise Fehler("Feld doppelt im selben Objekt: "'),
    # --- gegen das Ledger ---
    ("eine Kampagne darf still aus dem Stand fallen", "        if fehlt:\n            fehler.append(f\"{plattform}: Kampagne ", "        if False:\n            fehler.append(f\"{plattform}: Kampagne "),
    ("gelöschte Kampagnen müssen ewig weiter gemeldet werden", 'if status_art(plattform, z["status"]) in ("ein", "aus", None)}', 'if status_art(plattform, z["status"]) in ("ein", "aus", "weg", None)}'),
    ("ein älterer Stoss überschreibt den Stand", "        if gelesen < stempel:", "        if False:"),
    ("derselbe Schlüssel wird verdoppelt statt ersetzt", '    return (z["datum"], z["plattform"], z["kampagne_id"])', '    return (z["datum"], z["plattform"], z["kampagne_id"], z["gelesen_utc"])'),
    # --- Datei und Befehle ---
    ("fremde Kopfzeile wird hingenommen", '    if not inhalt or inhalt[0][1].split("\\t") != list(SPALTEN):', "    if not inhalt:"),
    ("doppelter Schlüssel aus derselben Lesung mit anderem Wert wird hingenommen", '            if alt["gelesen_utc"] == z["gelesen_utc"] and alt != z:\n                raise Unklar(', "            if False:\n                raise Unklar("),
    ("bei doppeltem Schlüssel gilt die ältere Lesung (Union nach Rewind)", '            if z["gelesen_utc"] <= alt["gelesen_utc"]:\n                continue', '            if z["gelesen_utc"] >= alt["gelesen_utc"]:\n                continue'),
    ("Ledger: Lesestempel ohne Zeitzone wird hingenommen", '            if not zone:\n                raise ValueError("Lesestempel ohne Zeitzone")', "            if False:\n                pass"),
    ("Ledger: leere Kampagnen-ID/Währung oder fremde Plattform wird hingenommen", '        if z["plattform"] not in STATUS or not z["kampagne_id"] or not z["waehrung"]:', "        if False:"),
    ("fehlendes Ledger wird als leer gelesen", "    if not os.path.exists(pfad):\n        raise Unklar(f\"kein Ledger", "    if False:\n        raise Unklar(f\"kein Ledger"),
    ("ein nicht lesbares Ledger wird überschrieben", '            fehler.append(f"das bestehende Ledger ist nicht lesbar ({e}) — erst von Hand klären, nichts wird überschrieben")', "            pass"),
    ("abgelehnt und trotzdem geschrieben", '            print(f"  … und {len(fehler) - 25} weitere")\n        return 2', '            print(f"  … und {len(fehler) - 25} weitere")'),
    ("--trocken schreibt doch", "    if not trocken:\n        schreibe_ledger(pfad, alle)", "    if True:\n        schreibe_ledger(pfad, alle)"),
    ("halbe Datei bleibt liegen (nicht in einem Zug ersetzt)", "    os.replace(halb, pfad)", "    shutil.copy(halb, pfad)"),
    ("--zeile endet bei ⚠️ nicht mit 0 (der Keepalive hängte seine Ersatzzeile an)", '''        print(f"{WARN} {NAME}: unklar (Werkzeug-Fehler {type(e).__name__}: {str(e)[:120]})")\n    return 0''', '''        print(f"{WARN} {NAME}: unklar (Werkzeug-Fehler {type(e).__name__}: {str(e)[:120]})")\n    return 1'''),
    ("--zeile ohne Absturzschutz", '    try:\n        u, _ = urteil(pfad or ledger_pfad(), jetzt or jetzt_utc())\n        print(u["zeile"])\n    except Exception as e:',
     '    if True:\n        u, _ = urteil(pfad or ledger_pfad(), jetzt or jetzt_utc())\n        print(u["zeile"])\n    if False:\n        e = None'),
    ("--bericht bricht bei unbrauchbarer Uhr mit Traceback ab", '    try:\n        jetzt = jetzt or jetzt_utc()\n    except ValueError as e:\n        print(f"{WARN} {NAME}: unklar (ADS_TAGESSTAND_JETZT unbrauchbar: {e})")\n        return 2',
     "    jetzt = jetzt or jetzt_utc()"),
    ("--eintragen bricht bei unbrauchbarer Uhr mit Traceback ab", '    try:\n        jetzt = jetzt or jetzt_utc()\n    except ValueError as e:\n        print(f"ABGELEHNT (nichts geschrieben): ADS_TAGESSTAND_JETZT unbrauchbar — {e}")\n        return 2',
     "    jetzt = jetzt or jetzt_utc()"),
    ("--bericht meldet ⚠️ mit Exit 0", '    return 1 if u["art"] == "warn" else 0', "    return 0"),
    ("--bericht meldet unklar mit Exit 0", '    if u["art"] == "unklar":\n        print(u["zeile"])\n        return 2', '    if u["art"] == "unklar":\n        print(u["zeile"])\n        return 0'),
    ("die Umlenkung ADS_TAGESSTAND_DATEI wird ignoriert", '    return os.environ.get("ADS_TAGESSTAND_DATEI") or os.path.join(BAUM, LEDGER_REL)', "    return os.path.join(BAUM, LEDGER_REL)"),
    ("die Uhr ADS_TAGESSTAND_JETZT wird ignoriert", '    text = os.environ.get("ADS_TAGESSTAND_JETZT")', "    text = None"),
    ("Repo-Pfad fest verdrahtet (die Kopie schriebe ins echte Ledger)", "BAUM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "BAUM = " + ECHT_MARKE),
    ("WARN verliert den Variationsselektor", 'WARN = "\\u26a0\\ufe0f"', 'WARN = "\\u26a0"'),
]


def _bereiche(quelle):
    """Für die Mutationsprobe: Zeichenbereiche [von, bis), in denen KEIN Mutant sitzen darf — Testhelfer, Selbsttest, die Probe selbst und die Musterliste."""
    import ast
    anfang, summe = [], 0
    for z in quelle.split("\n"):
        anfang.append(summe)
        summe += len(z) + 1
    anfang.append(summe)
    gesperrt = []
    for k in ast.parse(quelle).body:
        von, bis = anfang[k.lineno - 1], anfang[k.end_lineno]
        if isinstance(k, ast.FunctionDef) and k.name in ("_z", "selbsttest", "mutation", "_bereiche"):
            gesperrt.append((von, bis))
        elif isinstance(k, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "MUTATIONEN" for t in k.targets):
            gesperrt.append((von, bis))
    return gesperrt


def mutation():
    """Jede Schutzbedingung wird in einer KOPIE an einem anderen Pfad einzeln ausgebaut; der Selbsttest der Kopie muss fallen. Die unveränderte
    Kopie muss ihn bestehen, sonst zählt kein «erkannt». Kein Netz; das echte Ledger wird vor und nach jedem Mutanten verglichen."""
    if os.environ.get("ADS_TAGESSTAND_MUTATION"):                 # eine Mutationsprobe startet nie eine Mutationsprobe
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf — nichts gestartet")
        return 2
    import signal as sig
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    gesperrt = _bereiche(quelle)
    echt = os.path.join(BAUM, LEDGER_REL)
    env = {k: v for k, v in os.environ.items() if not k.startswith("ADS_TAGESSTAND_")}
    env["ADS_TAGESSTAND_MUTATION"] = "1"
    erkannt, ueber = 0, []

    def selbsttest_von(pfad):
        p = subprocess.Popen([sys.executable, "-I", pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, start_new_session=True)
        try:
            return p.wait(timeout=120)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, sig.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            p.wait()
            return 124

    def echtes_ledger():
        return open(echt, "rb").read() if os.path.exists(echt) else None

    # Kein Zurückspielen: schreibt die Routine «Werbe-Wache täglich» GLEICHZEITIG einen Stoss (--eintragen), würde ein Zurückspielen ihren Stand still
    # löschen. Darum je Mutant frisch vergleichen und eine Änderung nur MELDEN (Exit 1, von Hand prüfen) — ein Fehlalarm ist billiger als verlorene Zahlen.
    geaendert = []

    with tempfile.TemporaryDirectory() as td:
        def kopie(name, text):
            ziel = os.path.join(td, name, "tools", "ads_tagesstand.py")
            os.makedirs(os.path.dirname(ziel))
            open(ziel, "w", encoding="utf-8").write(text)
            return ziel

        if selbsttest_von(kopie("kontrolle", quelle)) != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos, kein Mutant wird gezählt")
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
            vorher = echtes_ledger()
            rc = selbsttest_von(kopie(f"m{nr}", mutiert))
            if echtes_ledger() != vorher:
                geaendert.append(name)
                ueber.append(f"{name}: das ECHTE Ledger hat sich während dieses Mutanten geändert (Mutant schrieb ins Repo ODER gleichzeitiges --eintragen) — "
                             "NICHT zurückgespielt, von Hand prüfen (git diff dropship/_ads_tagesstand.tsv)")
            elif rc != 0:
                erkannt += 1
                print(f"  ✓ erkannt: {name}")
            else:
                ueber.append(f"{name} (Selbsttest blieb grün)")
                print(f"  ✗ ÜBERLEBT: {name}")
    hinweis_ledger = "echtes Ledger unberührt" if not geaendert else f"⚠️ echtes Ledger änderte sich bei {len(geaendert)} Mutant(en), nicht zurückgespielt"
    print(f"\nMUTATIONSPROBE: {erkannt} von {len(MUTATIONEN)} erkannt · unveränderte Kopie an anderem Pfad grün · {hinweis_ledger}")
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a == ["--mutation"]:
        sys.exit(mutation())
    if a == ["--zeile"]:
        sys.exit(zeile())
    if a == ["--bericht"]:
        sys.exit(bericht())
    if a == ["--pfad"]:
        print(ledger_pfad())
        sys.exit(0)
    if a in (["-h"], ["--help"]):
        print(__doc__)
        sys.exit(0)
    if len(a) in (2, 3) and a[0] == "--eintragen" and a[2:] in ([], ["--trocken"]):
        sys.exit(eintragen(a[1], trocken=len(a) == 3))
    print("Unbekanntes Argument — nichts gestartet. Hilfe: --help", file=sys.stderr)
    sys.exit(2)
