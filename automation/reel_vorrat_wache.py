#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""reel_vorrat_wache.py — reicht der Reel-VORRAT bis zum nächsten Takt? (Verbesserungsrunde 03.12.2026 12:00 UTC)

ANLASS (GEMESSEN 03.12. 12:00 UTC): ready 3 (1 cjreel · 2 bildreel), in 24 h nur 4 Posts (TikTok 2 · Instagram 1 · YouTube 1) statt 9 nach Takt
(IG/FB 12 h · TikTok 6 h · YouTube 8 h, gelesen aus automation/social_autopilot.sh über autopilot_takt.py), CJ-Video-Quelle 0 Kandidaten,
Bild-Reel-Tagesdeckel (3) schon um 06:30 UTC erreicht, der Runner baut höchstens 1 Bild-Reel je 6-h-Runde. REEL-KADENZ (reel_kadenz_wache.py) schwieg dabei — sie misst nur das ALTER des letzten Posts (≤ 1,5 × Takt), nicht ob der
Vorrat bis zum nächsten reicht; eine leere Halde zeigt sich dort erst, wenn der Kanal schon still ist.

WAS: liest NUR (automation/reels_seed.csv, dropship/_bild_reel_netze_aus.json, dropship/_bild_reel_auswahl.tsv) und druckt eine Zeile:
  REEL-VORRAT: ready 3 (cj 1 · bild 2) · Bedarf 12 h 5 → Lücke 2 · 24 h gepostet 4 von 8 ⚠️ unter 60 % · Bild-Deckel heute 3/5
Warnung, wenn (a) der POSTBARE Vorrat den Bedarf der nächsten 12 h nicht deckt (Zuordnung: Bild-Reels nur auf Kanälen, die sie bekommen dürfen — gesperrte Netze
aus dropship/_bild_reel_netze_aus.json, fail-closed wie die Poster —, CJ-Video-Reels überall) oder (b) in 24 h weniger als 60 % des Solls gepostet wurden.
«Postbar» heisst: Status ready UND das Medium (mediaKey wie post_guard.mjs) steht noch NICHT im Posted-Ledger dropship/_posted_media.txt. Eine ready-Zeile, deren
Medium schon gepostet ist, nimmt kein Poster je (post_guard.seen) — GEMESSEN 03.12.: cjreel-1795753844194942976 stand seit 58 Tagen «ready»; solche «Zombies»
stehen in der Zeile und zählen nicht als Vorrat. Die IG/FB-Lücke ist STRUKTURELL, solange Bild-Reels dort gesperrt sind (Instagram-A/B) und die CJ-Video-Quelle leer
ist: die Zeile sagt es, der Entscheid liegt beim Betreiber («Bild-Reels auch auf Facebook/Instagram?»). Ändert nie etwas. Exit 0 immer.

  python3 automation/reel_vorrat_wache.py          → eine Zeile (Aufseher/Keepalive)
  python3 automation/reel_vorrat_wache.py --test   → Kanarienvögel (Zuordnung, Zählung, fail-closed)
  python3 automation/reel_vorrat_wache.py --video  → eine Zeile «VIDEO-NACHSCHUB: …» (17.12.2026: Video-ready < 3 bei offenen Video-Slots + Motor-Ausbeute 24 h)

08.12.2026 (Befund AR-06, «Haken ≠ erledigt»): der Haken stand hinter «Bedarf 12 h 5 ✓» auch dann, wenn die Posts zurücklagen — gemessen an den letzten 5 Tagen (stündlich, 120 Stichpunkte,
Vorrat = Stand 08.12.): 80 von 120 Zeilen trugen «✓» bei 24-h-Ist unter Soll, 14 davon INNERHALB einer ⚠️-Zeile (unter 60 % gepostet). Jetzt: der Vorrat heisst «gedeckt» (Wort statt Zeichen), das Zeichen «✓»
steht hinter «24 h gepostet n von Soll» und NUR, wenn das Soll erreicht ist UND die Zeile keine Warnung trägt; unter 60 % des Soll steht dort «⚠️ unter 60 %». Eine ⚠️-Zeile trägt nie einen Haken.
Schwelle (MIN_ANTEIL 60 %) und Vorrats-Rechnung bleiben unverändert; die Lücke EINES Kanals im Gesamtbild (z. B. YouTube 1 von 3 bei 6 von 9) meldet REEL-KADENZ (Alter des letzten Posts, ab 2 × Takt «⚠️»).

Grenzen: `posted_at` ist bei Metricool-Zeilen die PLANUNGSZEIT (siehe reel_kadenz_wache.py, 20.10.); die 24-h-Zahl ist darum eine Näherung nach oben/unten
um höchstens einen Takt — für «halbe Menge» reicht sie. Der Takt kommt aus EINER Quelle (autopilot_takt.py liest die Vorgaben in social_autopilot.sh);
ändert der Betreiber die Kadenz, ändert sich nur dort etwas.
"""
import csv
import datetime
import json
import math
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import autopilot_takt
import bild_reel_auswahl as _bra   # media_key (= post_guard.mediaKey), ledger_lesen/tageszahlen — dieselbe Zählregel wie der Bauer
SEED = os.path.join(REPO, "automation", "reels_seed.csv")
NETZE_AUS = os.path.join(REPO, "dropship", "_bild_reel_netze_aus.json")
LEDGER = os.path.join(REPO, "dropship", "_bild_reel_auswahl.tsv")
POSTED = os.path.join(REPO, "dropship", "_posted_media.txt")
VIDEO_INDEX = os.path.join(REPO, "dropship", "_cj_video_index.json")
INDEX_MAX_H = 48         # 13.12.2026: wie reel_engine_runner.sh (INDEX_MAX_H) — älter = CJ-Video-Quelle verhungert

# Takt je Kanal in Stunden: EINE Quelle, social_autopilot.sh (autopilot_takt.py). «instagram» = Instagram UND Facebook (ein Poster).
KANAELE = tuple(autopilot_takt.NAMEN)
VORAUS_H = 12            # Bedarf der nächsten 12 h muss gedeckt sein
MIN_ANTEIL = 0.6         # < 60 % des 24-h-Solls = Warnung
MAX_STAND_ALTER_H = 48   # wie automation/lib/bild_reel_netze.mjs (fail-closed)


def bedarf(stunden, takt=None):
    """{kanal: Posts in den nächsten `stunden`} nach Takt (aufgerundet)."""
    return {k: math.ceil(stunden / h) for k, h in (takt or autopilot_takt.takt_stunden()).items()}


def netze_aus(pfad=NETZE_AUS, jetzt=None):
    """(Menge gesperrter Kanäle, Grund). FAIL-CLOSED wie die Poster: Stand fehlt/alt/ohne Lernstand → Bild-Reels auf KEINEM Kanal (alle gesperrt)."""
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    try:
        d = json.load(open(pfad, encoding="utf-8"))
        t = datetime.datetime.fromisoformat(str(d.get("zeit", "")).replace("Z", "+00:00"))
    except Exception:
        return set(KANAELE), "Netz-Stand fehlt oder unlesbar"
    if (jetzt - t).total_seconds() > MAX_STAND_ALTER_H * 3600:
        return set(KANAELE), f"Netz-Stand älter als {MAX_STAND_ALTER_H} h"
    if not d.get("lernen_gelesen"):
        return set(KANAELE), "Lernstand nicht gelesen"
    aus = {k for k in d.get("aus", []) if k in KANAELE}
    # 16.12.2026: Facebook eigener Schlüssel — der Takt «instagram» (IG+FB-Slot) nimmt Bild-Reels, solange Facebook sie darf (Poster plant dann «nur Facebook»).
    if "instagram" in aus and "facebook" in (d.get("kanaele") or []) and "facebook" not in (d.get("aus") or []):
        aus.discard("instagram")
    return aus, ""


def zaehlen(zeilen, jetzt, gepostet=frozenset()):
    """ready-Vorrat nach Art (POSTBAR) und Posts der letzten 24 h je Kanal aus den Zeilen von reels_seed.csv; `gepostet` = Menge der Medien im Posted-Ledger
    (kleingeschrieben): eine ready-Zeile mit gepostetem Medium ist ein Zombie («tot») und zählt nicht."""
    z = {"cj": 0, "bild": 0, "sonst": 0, "tot": 0, "gepostet": {k: 0 for k in KANAELE}}
    for r in zeilen:
        st = (r.get("status") or "").strip()
        zid = (r.get("id") or "").strip()
        if st == "ready":
            if _bra.media_key(r.get("video_url")) in gepostet:
                z["tot"] += 1
                continue
            z["bild" if zid.startswith("bildreel-") else "cj" if zid.startswith("cjreel-") else "sonst"] += 1
        elif st.startswith("posted"):
            try:
                t = datetime.datetime.fromisoformat((r.get("posted_at") or "").replace("Z", "+00:00"))
                if t.tzinfo is None:
                    t = t.replace(tzinfo=datetime.timezone.utc)
            except ValueError:
                continue
            if 0 <= (jetzt - t).total_seconds() <= 24 * 3600:
                kanal = "tiktok" if "tiktok" in st else "youtube" if "youtube" in st else "instagram" if ("instagram" in st or "facebook" in st or "ig-fb" in st or st == "posted") else None
                if kanal:
                    z["gepostet"][kanal] += 1
    return z


def luecke(cj, bild, aus, stunden=VORAUS_H, takt=None, abzug=None, offen=None):
    """Fehlmenge im Zeitraum. Bild-Reels decken nur Kanäle, die nicht in `aus` stehen; CJ-Video-Reels decken jeden Kanal.
    Optimal und einfach: zuerst Bild auf die erlaubten Kanäle, CJ zuerst auf die gesperrten (die sonst nichts bekommen), Rest-CJ auf den Rest."""
    b = bedarf(stunden, takt)
    if offen is not None:   # 17.12.2026: mit Planer ist der Bedarf = die OFFENEN Slots im Zeitraum (der Vorlauf schluckt jedes fertige Reel sofort, «ready 0» ist dort Sollzustand)
        b = {k: int(offen.get(k, 0)) for k in b}
    elif abzug:
        b = {k: max(0, v - int(abzug.get(k, 0))) for k, v in b.items()}
    b_gesperrt = sum(v for k, v in b.items() if k in aus)
    b_erlaubt = sum(v for k, v in b.items() if k not in aus)
    bild_genutzt = min(bild, b_erlaubt)
    rest_erlaubt = b_erlaubt - bild_genutzt
    cj_gesperrt = min(cj, b_gesperrt)
    cj_erlaubt = min(cj - cj_gesperrt, rest_erlaubt)
    return (b_gesperrt - cj_gesperrt) + (rest_erlaubt - cj_erlaubt), sum(b.values())


# ---------------------------------------------------------------- 17.12.2026: PLANER-LAGE (REEL-VORRAT-PLANER-1712.md)
# Befund 17.12. 21:40 UTC: «ready 0 postbar · Lücke 5 · 24 h gepostet 37 von 9 ⚠️» — aber der 7-Tage-Planer (social_vorlauf.py, Metricool) hatte alle 49 Video-Slots
# (tiktok 21 · youtube 14 · reel_igfb 14) bis 24.12. BELEGT, offene Slots nur bei Pins. «ready 0» ist dort der Sollzustand (der Vorlauf frisst jedes fertige Reel sofort
# in einen Termin), und «gepostet» zählte PLANUNGSZEITEN (posted_at = Moment des Einplanens), nicht Veröffentlichungen: 37 statt 9 war die Auffüllung des Fensters.
# Die Zeile misst deshalb gegen den Planer: Bedarf minus belegte Slots, «gelaufen» = Slots, deren Termin in den letzten 24 h lag, Warnung bei offenem Slot ≤ 24 h.
PLAN_KANAL = {"tiktok": "tiktok", "youtube": "youtube", "reel_igfb": "instagram"}   # Planer-Format → Takt-Kanal (IG/FB = ein Slot)
PLAN_PFAD = os.path.join(REPO, "dropship", "_vorlauf_plan.json")
PLAN_MAX_ALTER_H = 6                                                               # älterer Planer-Stand → nicht verwenden (fail-open auf die alte Rechnung)


def planer_lage(pfad=PLAN_PFAD, jetzt=None, stunden=VORAUS_H, tage=7):
    """Lage der Video-Slots im Planer oder None (fehlt/unlesbar/älter als PLAN_MAX_ALTER_H → die alte Rechnung gilt):
    {voraus: {kanal: belegte Slots in den nächsten `stunden`}, offen: {kanal: offene Slots in `tage`}, offen24: {kanal: offene Slots ≤ 24 h},
     gelaufen24: {kanal: belegte Slots mit Termin in den letzten 24 h}, bis: späteste belegte Slot-Zeit (datetime) oder None, belegt: Anzahl belegter Zukunfts-Slots}."""
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    try:
        d = json.load(open(pfad, encoding="utf-8"))
        slots = d.get("slots")
        st = datetime.datetime.fromisoformat(str(d.get("stand", "")).replace("Z", "+00:00"))
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(slots, dict) or (jetzt - st).total_seconds() > PLAN_MAX_ALTER_H * 3600:
        return None
    L = {"voraus": {k: 0 for k in KANAELE}, "offen_h": {k: 0 for k in KANAELE}, "offen": {k: 0 for k in KANAELE}, "offen24": {k: 0 for k in KANAELE},
         "gelaufen24": {k: 0 for k in KANAELE}, "fehler24": {k: 0 for k in KANAELE}, "bis": None, "belegt": 0, "jetzt": jetzt}
    for v in slots.values():
        kanal = PLAN_KANAL.get(v.get("format")) if isinstance(v, dict) else None
        if not kanal:
            continue
        try:
            t = datetime.datetime.fromisoformat(str(v.get("termin_utc", "")).replace("Z", "+00:00"))
        except ValueError:
            continue
        dt = (t - jetzt).total_seconds()
        if v.get("status") == "geplant":
            if 0 <= dt <= stunden * 3600:
                L["voraus"][kanal] += 1
            if -24 * 3600 <= dt < 0:
                L["gelaufen24"][kanal] += 1
            if dt >= 0:
                L["belegt"] += 1
                if L["bis"] is None or t > L["bis"]:
                    L["bis"] = t
        elif v.get("status") == "fehler" and -24 * 3600 <= dt < 0:      # Planer-Status «Fehler nach dem Termin» (z. B. YouTube-Quota) — kein Post, kein Vorrats-Mangel
            L["fehler24"][kanal] += 1
        elif v.get("status") in ("offen", "fehlt"):
            if 0 <= dt <= stunden * 3600:
                L["offen_h"][kanal] += 1
            if 0 <= dt <= tage * 86400:
                L["offen"][kanal] += 1
            if 0 <= dt <= 24 * 3600:
                L["offen24"][kanal] += 1
    return L


def index_alter_h(pfad=VIDEO_INDEX, jetzt=None):
    """Alter des CJ-Video-Index in Stunden (Feld «stand», sonst Datei-Zeit); None = fehlt/unlesbar.
    13.12.2026 (Auftrag «reelindex»): der Index stand seit 08.12. 21:11 still (Index-Schritt als letzter der Runner-Schleife nie erreicht) → 0 CJ-Kandidaten,
    und keine Zeile sagte es. Jetzt steht es hier."""
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    try:
        t = datetime.datetime.fromisoformat(str(json.load(open(pfad, encoding="utf-8")).get("stand", "")).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=datetime.timezone.utc)
    except (OSError, ValueError, AttributeError):
        try:
            t = datetime.datetime.fromtimestamp(os.path.getmtime(pfad), datetime.timezone.utc)
        except OSError:
            return None
    return (jetzt - t).total_seconds() / 3600


def bild_deckel_heute(pfad=LEDGER, jetzt=None):
    """(ready heute, Renders heute) nach DERSELBEN Regel wie der Bauer (bild_reel_auswahl.tageszahlen, UTC-Tag), None bei Lesefehler."""
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    try:
        return _bra.tageszahlen(_bra.ledger_lesen(pfad), jetzt.strftime("%Y-%m-%d"))
    except OSError:
        return None


def bild_tagesbedarf(pfad=NETZE_AUS, jetzt=None, takt=None):
    """16.12.2026: Bild-Reels, die die Poster je Tag verbrauchen (bild_reel_auswahl.tagesbedarf inkl. Ersatz-Slots, Netz-Stand wie die Poster). None = Stand
    unbrauchbar (fail-closed: dann nehmen die Poster keine Bild-Reels, ein Bild-Bedarf existiert nicht)."""
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    try:
        d = json.load(open(pfad, encoding="utf-8"))
        t = datetime.datetime.fromisoformat(str(d.get("zeit", "")).replace("Z", "+00:00"))
    except Exception:
        return None
    if (jetzt - t).total_seconds() > MAX_STAND_ALTER_H * 3600 or not d.get("lernen_gelesen"):
        return None
    try:
        return _bra.tagesbedarf(tuple(d.get("aus") or ()), takt, tuple(d.get("ersatz") or ()))
    except Exception:
        return None


def zeile(z, aus, grund, deckel=None, stunden=VORAUS_H, takt=None, index_h=None, bild_bedarf=None, planer=None):
    soll24 = sum(bedarf(24, takt).values())
    cj = z["cj"] + z["sonst"]
    if planer:      # 17.12.2026: gegen den 7-Tage-Planer messen (s. PLANER-LAGE), «gepostet» = Planungszeiten ist dort keine Veröffentlichung
        gez = dict(planer["gelaufen24"])
        fehl, bed = luecke(cj, z["bild"], aus, stunden, takt, offen=planer["offen_h"])
        offen24 = sum(planer["offen24"].values())
        soll24 = sum(planer["gelaufen24"].values()) + sum(planer["fehler24"].values()) or soll24   # Soll = Slots, die in den letzten 24 h fällig waren (Raster), nicht die Takt-Rechnung
        offen7 = sum(planer["offen"].values())
    else:
        gez = z["gepostet"]
        fehl, bed = luecke(cj, z["bild"], aus, stunden, takt)
        offen24 = offen7 = None
    ist24 = sum(gez.values())
    zu_wenig = ist24 < MIN_ANTEIL * soll24
    index_alt = index_h is not None and index_h > INDEX_MAX_H
    # 16.12.2026 (Auftrag «Bild-Reel-Vorrat»): Vorrat an Bild-Reels muss ≥ 1 Tagesbedarf sein — die 12-h-Lücke allein meldete erst, wenn es schon brannte.
    # Mit Planer: ein leerer Bild-Vorrat ist nur dann ein Mangel, wenn der Planer offene Video-Slots hat (sonst frisst der Vorlauf jedes Reel sofort, «0» ist Sollzustand).
    bild_knapp = bild_bedarf is not None and z["bild"] < bild_bedarf and (offen7 is None or offen7 > 0)
    kurz = bool(planer) and (planer["bis"] is None or (planer["bis"] - planer["jetzt"]).total_seconds() < 24 * 3600)   # Planer läuft trocken (Horizont < 24 h)
    fehler24 = sum(planer["fehler24"].values()) if planer else 0
    warn = fehl > 0 or zu_wenig or index_alt or bild_knapp or bool(offen24) or kurz or fehler24 > 0
    haken = not warn and ist24 >= soll24        # 08.12.2026: Haken nur bei erreichtem Soll UND ohne Warnung (eine ⚠️-Zeile trägt nie einen Haken)
    je_kanal = " · ".join(f"{k} {v}" for k, v in gez.items())
    teile = [f"ready {cj + z['bild']} postbar (cj {cj} · bild {z['bild']})" + (f" + {z['tot']} Zombie(s), Medium schon gepostet" if z["tot"] else ""),
             f"Bedarf {stunden} h {bed}" + (f" → Lücke {fehl}" if fehl else " gedeckt" + (" (Planer)" if planer else "")),
             f"24 h {'gelaufen (Planer)' if planer else 'gepostet'} {ist24} von {soll24}" + (" ✓" if haken else f" ⚠️ unter {round(MIN_ANTEIL * 100)} %" if zu_wenig else "") + f" ({je_kanal})"]
    if planer:
        bis = planer["bis"].strftime("%d.%m. %H:%M") if planer["bis"] else "—"
        teile.append(f"Planer {planer['belegt']} Slots belegt bis {bis} UTC · offen 7 T {offen7}" + (f" · offen ≤ 24 h {offen24} ⚠️" if offen24 else "") + (" · Horizont < 24 h ⚠️" if kurz else "") +
                     (f" · Planer-Fehler 24 h {fehler24} ⚠️ ({' · '.join(f'{k} {v}' for k, v in planer['fehler24'].items() if v)}; Metricool-Meldung im Planer lesen)" if fehler24 else ""))
    if aus:
        teile.append("Bild-Reels nicht auf " + "/".join(sorted(aus)) + (f" ({grund})" if grund else ""))
    if "instagram" in aus and cj < bedarf(stunden, takt)["instagram"]:
        teile.append("IG/FB hängt allein an CJ-Video-Reels (Quelle leer) → Betreiber: Bild-Reels auch auf Facebook/Instagram?")
    if bild_bedarf is not None:
        teile.append(f"Bild-Vorrat {z['bild']} " + (f"< Tagesbedarf {bild_bedarf} ⚠️" if bild_knapp else f"< Tagesbedarf {bild_bedarf}, aber Planer voll (gewollt)" if z["bild"] < bild_bedarf else f"≥ Tagesbedarf {bild_bedarf}"))
    if deckel:
        teile.append(f"Bild-Deckel heute {deckel[0]} ready/{deckel[1]} Renders")
    if index_alt:
        teile.append(f"Index-Stand älter als {INDEX_MAX_H} h ⚠️ ({round(index_h)} h, dropship/_cj_video_index.json)")
    return ("⚠️ " if warn else "") + "REEL-VORRAT: " + " · ".join(teile)



# ---------------------------------------------------------------- 17.12.2026: VIDEO-NACHSCHUB (REEL-NACHSCHUB-1712.md)
# Befund 17.12. 08:30 UTC: 0 Video-Reels ready, 20 offene YouTube/IG-FB-Slots im 7-Tage-Planer (nur Video-Reels dürfen dorthin), der Motor
# machte 2 Reels aus 76 CJ-Fragen. REEL-VORRAT warnt über die Gesamtlücke, sagt aber nicht, WARUM der Video-Vorrat leer ist. Diese Zeile:
#   VIDEO-NACHSCHUB: ready 0 < 3 ⚠️ · offene Video-Slots 7 T 20 (youtube 12 · reel_igfb 8) · Motor 24 h: 3 Läufe, CJ gefragt 154 → mit Video 11 → ready 5 · Ausschuss: schnitt-3 3, …
# Warnung nur, wenn ready < VIDEO_MIN UND der Planer in 7 Tagen offene Video-Slots hat (füllt social_vorlauf alles, ist «0 ready» gewollt).
VIDEO_MIN = 3
VIDEO_FORMATE = ("youtube", "reel_igfb")          # Planer-Formate, die nur Video-Reels nehmen (Bild-Reels dort gesperrt, s. netze_aus)
PLAN = os.path.join(REPO, "dropship", "_vorlauf_plan.json")
MOTOR_LOG = "/tmp/reel_engine_runner.log"


def video_slots_offen(pfad=PLAN, jetzt=None, tage=7):
    """{format: offene Slots in den nächsten `tage` Tagen} für VIDEO_FORMATE; None = Plan fehlt/unlesbar."""
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    try:
        slots = json.load(open(pfad, encoding="utf-8")).get("slots") or {}
    except (OSError, ValueError, AttributeError):
        return None
    out = {f: 0 for f in VIDEO_FORMATE}
    for v in (slots.values() if isinstance(slots, dict) else slots):
        if not isinstance(v, dict) or v.get("format") not in out or v.get("status") != "offen":
            continue
        try:
            t = datetime.datetime.fromisoformat(str(v.get("termin_utc", "")).replace("Z", "+00:00"))
        except ValueError:
            continue
        if 0 <= (t - jetzt).total_seconds() <= tage * 86400:
            out[v["format"]] += 1
    return out


def motor_bilanz(text, jetzt, stunden=24):
    """Ausbeute des Reel-Motors aus seinem Log (nur Läufe, die in den letzten `stunden` starteten):
    {laeufe, gefragt, video, ready, aus: Counter(grund)}. Läufe erkennt man an «=== JJJJ-MM-TT HH:MM:SS Start»."""
    import collections
    b = {"laeufe": 0, "gefragt": 0, "video": 0, "ready": 0, "aus": collections.Counter()}
    drin = False
    for z in text.splitlines():
        if z.startswith("=== "):
            try:
                t = datetime.datetime.strptime(z[4:23], "%Y-%m-%d %H:%M:%S").replace(tzinfo=datetime.timezone.utc)
                drin = 0 <= (jetzt - t).total_seconds() <= stunden * 3600
            except ValueError:
                drin = False
            continue
        if not drin:
            continue
        s = z.strip()
        if z.startswith("FERTIG. neue Reels:"):
            b["laeufe"] += 1
            try:
                b["gefragt"] += int(z.split("CJ gefragt:")[1].split("|")[0])
            except (IndexError, ValueError):
                pass
        elif z.startswith("→ ") and " [" in z and " · CHF" in z and "· Hook «" not in z:   # Bild-Reel-Zeilen («→ handle · Hook «…» · 4 Bilder») nicht
            b["video"] += 1
        elif s.startswith("✅ Reel"):
            b["ready"] += 1
        elif s.startswith("⛔ schnitt Exit") and "(Video " not in s:
            b["aus"]["schnitt-" + s.split("Exit", 1)[1].split(":", 1)[0].strip()] += 1
        elif s.startswith("⛔ Meisterwerk"):
            b["aus"]["meisterwerk"] += 1
        elif s.startswith("⛔ Fremdmarke"):
            b["aus"]["fremdmarke"] += 1
        elif s.startswith("⛔ Jury"):
            b["aus"]["jury"] += 1
        elif "Poster-Probe ✗" in s:
            b["aus"]["poster-probe"] += 1
        elif "Download gesperrt" in s:
            b["aus"]["download"] += 1
    return b


STILLSTAND_H = 48
QUELLE_LOG = os.path.join(REPO, "dropship", "_reel_quelle.txt")   # Kennung · Datum · Quelle · px · Urteil (schreibt der Motor je Reel)


def letztes_reel_tage(pfad=QUELLE_LOG, jetzt=None):
    """Ganze Tage seit dem letzten Video-Reel mit Urteil «ready»; None = Protokoll fehlt/ohne ready-Zeile."""
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    letzte = None
    try:
        for z in open(pfad, encoding="utf-8", errors="replace"):
            t = z.rstrip("\n").split("\t")
            if len(t) >= 5 and t[4].strip() == "ready" and re.fullmatch(r"\d{4}-\d\d-\d\d", t[1].strip()):
                letzte = max(letzte or "", t[1].strip())
    except OSError:
        return None
    return (jetzt.date() - datetime.date.fromisoformat(letzte)).days if letzte else None


def video_zeile(ready, slots, bil, still=None):
    """still = Tage seit dem letzten fertigen Video-Reel. 27.12.2026: Der Nachschub stand seit 23./24.12. (71 % der Produkte ohne lesbare
    CJ-Nummer übersprungen, Rest an der Punkte-Reserve) und die Zeile blieb ruhig, weil der Planer noch voll war. Ein Stillstand > 48 h
    warnt darum immer — der volle Planer ist nur der Puffer, der gerade leerläuft."""
    teile = [f"ready {ready}" + (f" < {VIDEO_MIN}" if ready < VIDEO_MIN else "")]
    steht = still is not None and still * 24 > STILLSTAND_H
    if steht:
        teile.append(f"seit {still} T kein neues Video-Reel")
    offen = sum(slots.values()) if slots else None
    if slots is None:
        teile.append("Planer unlesbar")
    else:
        teile.append(f"offene Video-Slots 7 T {offen}" + (" (" + " · ".join(f"{k} {v}" for k, v in slots.items()) + ")" if offen else ""))
    if bil is None:
        teile.append("Motor-Log fehlt")
    else:
        teile.append(f"Motor 24 h: {bil['laeufe']} Läufe, CJ gefragt {bil['gefragt']} → mit Video {bil['video']} → ready {bil['ready']}")
        if bil["aus"]:
            teile.append("Ausschuss: " + ", ".join(f"{k} {v}" for k, v in bil["aus"].most_common(5)))
    warn = steht or (ready < VIDEO_MIN and (offen is None or offen > 0))
    return ("⚠️ " if warn else "") + "VIDEO-NACHSCHUB: " + " · ".join(teile)


def video_main(jetzt=None):
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    try:
        zeilen = list(csv.DictReader(open(SEED, encoding="utf-8")))
    except OSError as e:
        return f"VIDEO-NACHSCHUB: unklar — {type(e).__name__}"
    try:
        gepostet = {l.strip().lower() for l in open(POSTED, encoding="utf-8") if l.strip()}
    except OSError:
        gepostet = frozenset()
    ready = zaehlen(zeilen, jetzt, gepostet)["cj"]
    try:
        bil = motor_bilanz(open(MOTOR_LOG, encoding="utf-8", errors="replace").read(), jetzt)
    except OSError:
        bil = None
    return video_zeile(ready, video_slots_offen(jetzt=jetzt), bil, letztes_reel_tage(jetzt=jetzt))

def test():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")

    jetzt = datetime.datetime(2026, 12, 3, 12, 0, tzinfo=datetime.timezone.utc)
    T = {"instagram": 12, "tiktok": 6, "youtube": 8}      # Takt vom 03.12.2026 (social_autopilot.sh) — im Test fest eingespeist
    # Bedarf nach Takt: 12 h = IG/FB 1 · TikTok 2 · YouTube 2; 24 h = 2 · 4 · 3 = 9
    gleich("Bedarf 12 h", bedarf(12, T), {"instagram": 1, "tiktok": 2, "youtube": 2})
    gleich("Bedarf 24 h", bedarf(24, T), {"instagram": 2, "tiktok": 4, "youtube": 3})
    # Lage 03.12. 12:00: cj 1, bild 2, Instagram gesperrt → IG/FB 1 nur aus cj (1), TikTok/YouTube 4 aus bild (2) → Lücke 2 von 5
    gleich("Lage 03.12.", luecke(1, 2, {"instagram"}, takt=T), (2, 5))
    gleich("gut gefüllt", luecke(3, 4, {"instagram"}, takt=T)[0], 0)
    gleich("Instagram frei: Bild deckt alles", luecke(0, 5, set(), takt=T)[0], 0)
    gleich("alles gesperrt (fail-closed): nur CJ zählt", luecke(1, 9, set(KANAELE), takt=T), (4, 5))
    gleich("nichts da", luecke(0, 0, {"instagram"}, takt=T), (5, 5))
    gleich("CJ deckt zuerst das gesperrte Netz", luecke(1, 4, {"instagram"}, takt=T)[0], 0)
    # fail-closed des Netz-Stands
    gleich("Netz-Stand fehlt → alle gesperrt", netze_aus("/nichts/da.json", jetzt)[0], set(KANAELE))
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "n.json")
        json.dump({"zeit": "2026-12-03T11:00:00Z", "lernen_gelesen": True, "aus": ["instagram"]}, open(p, "w"))
        gleich("frischer Stand", netze_aus(p, jetzt)[0], {"instagram"})
        json.dump({"zeit": "2026-12-03T11:00:00Z", "lernen_gelesen": True, "kanaele": ["tiktok", "youtube", "instagram", "facebook"], "aus": ["instagram", "youtube"]}, open(p, "w"))
        gleich("16.12.: Instagram aus, Facebook getrennt erlaubt → IG/FB-Slot nimmt Bild-Reels", netze_aus(p, jetzt)[0], {"youtube"})
        json.dump({"zeit": "2026-12-03T11:00:00Z", "lernen_gelesen": True, "kanaele": ["tiktok", "youtube", "instagram", "facebook"], "aus": ["instagram", "facebook"]}, open(p, "w"))
        gleich("16.12.: Instagram UND Facebook aus → IG/FB-Slot gesperrt", netze_aus(p, jetzt)[0], {"instagram"})
        json.dump({"zeit": "2026-12-01T11:00:00Z", "lernen_gelesen": True, "aus": ["instagram"]}, open(p, "w"))
        gleich("Stand 49 h alt → alle gesperrt", netze_aus(p, jetzt)[0], set(KANAELE))
        json.dump({"zeit": "2026-12-03T11:00:00Z", "lernen_gelesen": False, "aus": []}, open(p, "w"))
        gleich("Lernstand nicht gelesen → alle gesperrt", netze_aus(p, jetzt)[0], set(KANAELE))
    # Zählung: ready nach Art, Posts 24 h je Kanal (Planungszeit-Näherung), alte Posts fallen heraus
    zl = [{"id": "cjreel-1", "status": "ready"}, {"id": "bildreel-a", "status": "ready"}, {"id": "bildreel-b", "status": "ready"},
          {"id": "x", "status": "jury-skip"},
          {"id": "c2", "status": "posted-tiktok", "posted_at": "2026-12-03T08:00:00Z"},
          {"id": "c3", "status": "posted-tiktok", "posted_at": "2026-12-03T01:00:00Z"},
          {"id": "c4", "status": "posted-youtube", "posted_at": "2026-12-02T20:00:00Z"},
          {"id": "c5", "status": "posted-instagram", "posted_at": "2026-12-03T07:00:00Z"},
          {"id": "c6", "status": "posted-ig-fb", "posted_at": "2026-12-01T07:00:00Z"},
          {"id": "c7", "status": "posted-tiktok", "posted_at": ""}]
    z = zaehlen(zl, jetzt)
    gleich("ready cj/bild", (z["cj"], z["bild"]), (1, 2))
    zl_tot = [dict(zl[0], video_url="https://cdn.shopify.com/files/reel_1.mp4?v=3")] + zl[1:3]
    zt = zaehlen(zl_tot, jetzt, {"reel_1.mp4"})
    gleich("Zombie (Medium im Posted-Ledger) zählt nicht als Vorrat", (zt["cj"], zt["bild"], zt["tot"]), (0, 2, 1))
    gleich("Zombie ohne Treffer im Ledger bleibt Vorrat", zaehlen(zl_tot, jetzt, {"anderes.mp4"})["cj"], 1)
    gleich("24 h je Kanal", z["gepostet"], {"instagram": 1, "tiktok": 2, "youtube": 1})
    s = zeile(z, {"instagram"}, "Bild-Median < 0.7 × Video-Median", (3, 3), takt=T)
    gleich("Zeile warnt bei Lücke", s.startswith("⚠️ REEL-VORRAT"), True)
    gleich("Zeile nennt Lücke 2", "Lücke 2" in s, True)
    gleich("Zeile nennt Soll 9", "von 9" in s, True)
    gleich("Zeile nennt den strukturellen IG/FB-Entscheid, wenn CJ den IG/FB-Bedarf nicht deckt", "Betreiber: Bild-Reels auch auf Facebook/Instagram" in zeile(dict(z, cj=0), {"instagram"}, "", takt=T), True)
    gleich("… und schweigt davon, wenn CJ-Video-Reels den IG/FB-Bedarf decken", "Betreiber: Bild-Reels" in s, False)
    gleich("Zeile nennt den Zombie", "1 Zombie(s)" in zeile(dict(z, tot=1), {"instagram"}, "", takt=T), True)
    z2 = {"cj": 3, "bild": 4, "sonst": 0, "tot": 0, "gepostet": {"instagram": 2, "tiktok": 4, "youtube": 3}}
    gleich("Zeile still-ok", zeile(z2, {"instagram"}, "", takt=T).startswith("REEL-VORRAT"), True)
    z3 = {"cj": 3, "bild": 4, "sonst": 0, "tot": 0, "gepostet": {"instagram": 1, "tiktok": 1, "youtube": 1}}
    gleich("viel Vorrat, aber 3 von 9 gepostet → Warnung (Verbrauch zu klein)", zeile(z3, {"instagram"}, "", takt=T).startswith("⚠️"), True)
    z4 = {"cj": 3, "bild": 4, "sonst": 0, "tot": 0, "gepostet": {"instagram": 1, "tiktok": 3, "youtube": 2}}      # 6 von 9 = 67 % ≥ 60 %
    gleich("6 von 9 gepostet, Vorrat gedeckt → still", zeile(z4, {"instagram"}, "", takt=T).startswith("REEL-VORRAT"), True)
    # --- 08.12.2026 (Befund AR-06): der Haken nur dort, wo er stimmt ---------------------------------------------------------------------------
    z9 = {"cj": 3, "bild": 4, "sonst": 0, "tot": 0, "gepostet": {"instagram": 2, "tiktok": 4, "youtube": 3}}       # Soll erreicht (9 von 9), Vorrat gedeckt
    s9 = zeile(z9, {"instagram"}, "", takt=T)
    gleich("Köder: 9 von 9 + Vorrat gedeckt → Haken am 24-h-Soll, kein ⚠️", ("9 von 9 ✓" in s9, s9.startswith("REEL-VORRAT")), (True, True))
    gleich("Vorrat heisst «gedeckt» (kein Haken hinter «Bedarf»)", ("Bedarf 12 h 5 gedeckt" in s9, "5 ✓" in s9), (True, False))
    z69 = {"cj": 3, "bild": 4, "sonst": 0, "tot": 0, "gepostet": {"instagram": 2, "tiktok": 3, "youtube": 1}}      # Lage Scout 08.12.: 6 von 9, youtube 1
    s69 = zeile(z69, {"instagram"}, "", takt=T)
    gleich("6 von 9 (youtube 1): KEIN Haken (Soll nicht erreicht), aber auch kein ⚠️ (≥ 60 %)", ("✓" in s69, s69.startswith("⚠️"), "unter 60" in s69), (False, False, False))
    s3 = zeile(z3, {"instagram"}, "", takt=T)
    gleich("echter Fall: 3 von 9 → ⚠️, «unter 60 %» am 24-h-Wert, KEIN Haken", (s3.startswith("⚠️"), "3 von 9 ⚠️ unter 60 %" in s3, "✓" in s3), (True, True, False))
    z5 = {"cj": 3, "bild": 4, "sonst": 0, "tot": 0, "gepostet": {"instagram": 1, "tiktok": 2, "youtube": 2}}       # 5 von 9 = 55,6 % < 60 %
    gleich("5 von 9 (55,6 %) → ⚠️ unter 60 %; 6 von 9 (66,7 %) → still", (zeile(z5, {"instagram"}, "", takt=T).startswith("⚠️"), s69.startswith("REEL-VORRAT")), (True, True))
    sl = zeile(dict(z9, cj=0, bild=0), {"instagram"}, "", takt=T)
    gleich("Soll erreicht, aber Vorrat leer → ⚠️ + Lücke, KEIN Haken", (sl.startswith("⚠️"), "→ Lücke" in sl, "✓" in sl), (True, True, False))
    raster = []
    for cj_, bild_ in ((0, 0), (2, 0), (5, 3)):
        for i_ in range(0, 3):
            for t_ in range(0, 6):
                for y_ in range(0, 5):
                    sz = zeile({"cj": cj_, "bild": bild_, "sonst": 0, "tot": 0, "gepostet": {"instagram": i_, "tiktok": t_, "youtube": y_}}, {"instagram"}, "", takt=T)
                    if sz.startswith("⚠️") and "✓" in sz:
                        raster.append(("⚠️-Zeile mit Haken", cj_, bild_, i_, t_, y_))
                    if ("✓" in sz) != (not sz.startswith("⚠️") and i_ + t_ + y_ >= 9):
                        raster.append(("Haken ≠ (ohne Warnung und Soll erreicht)", cj_, bild_, i_, t_, y_))
    gleich("Raster (3 Vorräte × 3 × 6 × 5 Posts-Lagen): ⚠️-Zeile trägt nie einen Haken; Haken genau bei «ohne Warnung und Soll erreicht»", raster, [])
    # --- 13.12.2026 (Auftrag «reelindex»): Index-Stand ------------------------------------------------------------------------------------------
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "idx.json")
        json.dump({"stand": "2026-12-08T21:11:51.835Z", "cursor": {"k": 417}}, open(p, "w"))        # Köder: echter Stand vom 08.12.
        j13 = datetime.datetime(2026, 12, 13, 12, 0, tzinfo=datetime.timezone.utc)
        gleich("Index-Alter 08.12. 21:11 → 13.12. 12:00 = 110,8 h", round(index_alter_h(p, j13), 1), 110.8)
        gleich("Index fehlt → None", index_alter_h(os.path.join(d, "nichts.json"), j13), None)
        open(p, "w").write("kaputt")
        gleich("kaputtes JSON → Datei-Zeit (frisch)", index_alter_h(p) < 1, True)
    si = zeile(z9, {"instagram"}, "", takt=T, index_h=110.8)
    gleich("echter Fall: Index 111 h → ⚠️ + «Index-Stand älter als 48 h ⚠️», kein Haken",
           (si.startswith("⚠️"), "Index-Stand älter als 48 h ⚠️ (111 h" in si, "✓" in si), (True, True, False))
    gleich("Index 47 h → still (Zeile wie ohne Index)", zeile(z9, {"instagram"}, "", takt=T, index_h=47), s9)
    gleich("Index unbekannt (None) → keine Index-Zeile", "Index-Stand" in zeile(z9, {"instagram"}, "", takt=T), False)
    # --- 16.12.2026 (Auftrag «Bild-Reel-Vorrat»): Bild-Vorrat gegen Tagesbedarf --------------------------------------------------------------
    sb = zeile(z9, {"instagram"}, "", takt=T, bild_bedarf=7)
    gleich("Bild-Vorrat unter Tagesbedarf → ⚠️ + «< Tagesbedarf 7 ⚠️», kein Haken",
           (sb.startswith("⚠️"), f"Bild-Vorrat {z9['bild']} < Tagesbedarf 7 ⚠️" in sb, "✓" in sb), (True, True, False))
    gleich("Bild-Vorrat ≥ Tagesbedarf → keine Bild-Warnung", "< Tagesbedarf" in zeile(dict(z9, bild=7), {"instagram"}, "", takt=T, bild_bedarf=7), False)
    gleich("Bild-Bedarf unbekannt (None) → Zeile wie bisher", zeile(z9, {"instagram"}, "", takt=T, bild_bedarf=None), s9)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "n.json")
        json.dump({"zeit": "2026-12-03T11:00:00Z", "lernen_gelesen": True, "kanaele": ["tiktok", "youtube", "instagram", "facebook"],
                   "aus": ["instagram", "youtube"], "ersatz": ["youtube", "instagram"]}, open(p, "w"))
        gleich("Lage 16.12.: Bild-Tagesbedarf = TikTok 4 + IG/FB 2 + YouTube-Ersatz 1 = 7", bild_tagesbedarf(p, jetzt, T), 7)
        json.dump({"zeit": "2026-12-03T11:00:00Z", "lernen_gelesen": False, "aus": []}, open(p, "w"))
        gleich("ohne Lernstand → None (fail-closed, kein Bild-Bedarf)", bild_tagesbedarf(p, jetzt, T), None)

    # 17.12.2026 VIDEO-NACHSCHUB
    import collections as _c
    jv = datetime.datetime(2026, 12, 17, 8, 30, tzinfo=datetime.timezone.utc)
    log = ("=== 2026-12-16 06:00:00 Start\nFERTIG. neue Reels: 9 | nachgetragen: 0 | CJ gefragt: 99 | Kandidaten: 99\n"
           "=== 2026-12-17 04:12:33 Start durch engine_keepalive ===\n→ lippenstift-set-8690a0 · Hook «Lippenstift-Set» · 4 Bilder · luxe-epic-hero.wav · ohne Stimme\n→ 1 [home] A · CHF 1\n   ✅ Reel 1/3 → queue (x)\n"
           "→ 2 [fitness] B · CHF 2\n   ⛔ schnitt Exit 3 (Video 1): UNGEEIGNET\n   ⛔ schnitt Exit 3: UNGEEIGNET: kein sauberes Material → nicht in die Queue\n"
           "FERTIG. neue Reels: 1 | nachgetragen: 0 | CJ gefragt: 76 | Kandidaten: 76\n")
    bv = motor_bilanz(log, jv)
    gleich("Motor-Bilanz: nur Läufe der letzten 24 h (der Lauf vom 16.12. 06:00 zählt nicht), Bild-Reel-Zeile zählt nicht als Video", (bv["laeufe"], bv["gefragt"], bv["video"], bv["ready"]), (1, 76, 2, 1))
    gleich("Motor-Bilanz: Zwischenversuch «(Video 1)» zählt nicht als Ausschuss, nur das Endurteil", dict(bv["aus"]), {"schnitt-3": 1})
    sv = {"youtube": 12, "reel_igfb": 8}
    gleich("echter Fall 17.12.: ready 0, 20 offene Video-Slots → ⚠️", video_zeile(0, sv, bv).startswith("⚠️ VIDEO-NACHSCHUB: ready 0 < 3"), True)
    gleich("ready 2 < 3 mit offenen Slots → ⚠️", video_zeile(2, sv, bv).startswith("⚠️"), True)
    gleich("ready 3 → still", video_zeile(3, sv, bv).startswith("VIDEO-NACHSCHUB"), True)
    gleich("ready 0, aber Planer voll (0 offene Video-Slots) → still (Vorlauf hat alles verplant)", video_zeile(0, {"youtube": 0, "reel_igfb": 0}, bv).startswith("VIDEO-NACHSCHUB"), True)
    gleich("Planer unlesbar + ready 0 → ⚠️ (fail-closed)", video_zeile(0, None, None).startswith("⚠️"), True)
    voll = {"youtube": 0, "reel_igfb": 0}
    gleich("echter Fall 27.12.: Planer voll, aber seit 3 T kein neues Reel → ⚠️", video_zeile(0, voll, bv, 3).startswith("⚠️ VIDEO-NACHSCHUB: ready 0 < 3 · seit 3 T kein neues Video-Reel"), True)
    gleich("genau 2 T → noch still (Grenze 48 h)", video_zeile(0, voll, bv, 2).startswith("VIDEO-NACHSCHUB"), True)
    gleich("Protokoll fehlt (None) → kein erfundener Stillstand", video_zeile(3, sv, bv, None).startswith("VIDEO-NACHSCHUB"), True)
    with tempfile.TemporaryDirectory() as d:
        q = os.path.join(d, "q.txt")
        open(q, "w").write("1\t2026-12-14\tvorrat\t720\tready\t\n2\t2026-12-17\tvorrat\t540\tjury\tschwach<720\n")
        gleich("letztes fertiges Reel zählt, nicht der letzte Versuch (jury)", letztes_reel_tage(q, jv), 3)
        open(q, "w").write("2\t2026-12-17\tvorrat\t540\tjury\t\n")
        gleich("nie ein fertiges Reel → None", letztes_reel_tage(q, jv), None)
        gleich("Datei fehlt → None", letztes_reel_tage(os.path.join(d, "weg"), jv), None)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "plan.json")
        json.dump({"slots": {"a": {"format": "youtube", "status": "offen", "termin_utc": "2026-12-18T06:20:00Z"},
                             "b": {"format": "youtube", "status": "geplant", "termin_utc": "2026-12-18T14:20:00Z"},
                             "c": {"format": "reel_igfb", "status": "offen", "termin_utc": "2026-12-16T06:20:00Z"},
                             "d": {"format": "reel_igfb", "status": "offen", "termin_utc": "2026-12-30T06:20:00Z"},
                             "e": {"format": "tiktok", "status": "offen", "termin_utc": "2026-12-18T06:20:00Z"}}}, open(p, "w"))
        gleich("offene Video-Slots: nur offen, nur youtube/reel_igfb, nur Zukunft ≤ 7 T", video_slots_offen(p, jv), {"youtube": 1, "reel_igfb": 0})

    # 17.12.2026 PLANER-LAGE (Befund: ready 0 bei vollem 7-Tage-Planer war Fehlalarm; «gepostet» zählte Planungszeiten)
    jp = datetime.datetime(2026, 12, 17, 21, 40, tzinfo=datetime.timezone.utc)

    def _slot(fmt, status, std):   # std = Stunden relativ zu jp
        return {"format": fmt, "status": status, "termin_utc": (jp + datetime.timedelta(hours=std)).strftime("%Y-%m-%dT%H:%M:%SZ")}
    voll = {"slots": {"a": _slot("tiktok", "geplant", 10), "b": _slot("youtube", "geplant", 2), "c": _slot("reel_igfb", "geplant", 100),
                      "d": _slot("tiktok", "geplant", -3), "e": _slot("youtube", "fehler", -5), "f": _slot("reel_igfb", "geplant", -20),
                      "g": _slot("pin", "offen", 5), "h": _slot("tiktok", "geplant", -30), "i": _slot("tiktok", "geplant", 120)},
            "stand": "2026-12-17T21:30:00Z"}
    with tempfile.TemporaryDirectory() as d:
        pp = os.path.join(d, "plan.json")
        json.dump(voll, open(pp, "w"))
        L = planer_lage(pp, jp)
        gleich("Planer: belegt in 12 h", L["voraus"], {"instagram": 0, "tiktok": 1, "youtube": 1})
        gleich("Planer: gelaufen 24 h (nur geplant, Zeitfenster) / Fehler 24 h", (L["gelaufen24"], L["fehler24"]),
               ({"instagram": 1, "tiktok": 1, "youtube": 0}, {"instagram": 0, "tiktok": 0, "youtube": 1}))
        gleich("Planer: Pins zählen nicht, nichts offen; Horizont = späteste belegte Zeit; 5 belegte Zukunfts-Slots", (sum(L["offen"].values()), L["bis"].day, L["belegt"]), (0, 22, 4))
        json.dump(dict(voll, stand="2026-12-17T10:00:00Z"), open(pp, "w"))
        gleich("Planer-Stand älter als 6 h → None (alte Rechnung, fail-open)", planer_lage(pp, jp), None)
        open(pp, "w").write("kaputt")
        gleich("Planer unlesbar → None", planer_lage(pp, jp), None)
        gleich("Planer fehlt → None", planer_lage(os.path.join(d, "nichts.json"), jp), None)
        json.dump({"slots": {"a": _slot("youtube", "offen", 3), "b": _slot("tiktok", "offen", 30), "c": _slot("tiktok", "fehlt", 6), "x": _slot("tiktok", "geplant", 200)},
                   "stand": "2026-12-17T21:30:00Z"}, open(pp, "w"))
        Lo = planer_lage(pp, jp)
        gleich("offene Slots: 12 h / 24 h / 7 T", (Lo["offen_h"], Lo["offen24"], Lo["offen"]),
               ({"instagram": 0, "tiktok": 1, "youtube": 1}, {"instagram": 0, "tiktok": 1, "youtube": 1}, {"instagram": 0, "tiktok": 2, "youtube": 1}))
    PL = {"voraus": {"instagram": 0, "tiktok": 1, "youtube": 1}, "offen_h": {k: 0 for k in KANAELE}, "offen": {k: 0 for k in KANAELE}, "offen24": {k: 0 for k in KANAELE},
          "gelaufen24": {"instagram": 2, "tiktok": 3, "youtube": 2}, "fehler24": {k: 0 for k in KANAELE}, "bis": jp + datetime.timedelta(days=7), "belegt": 49, "jetzt": jp}
    z0 = {"cj": 0, "bild": 0, "sonst": 0, "tot": 0, "gepostet": {"instagram": 16, "tiktok": 6, "youtube": 15}}      # Lage 17.12. 21:40 (37 «gepostet» = Planungszeiten)
    alt = zeile(z0, {"instagram", "youtube"}, "", takt=T, bild_bedarf=7)
    gleich("Gegenprobe: ohne Planer (alte Rechnung) warnt die Lage 17.12. (Fehlalarm)", alt.startswith("⚠️"), True)
    neu = zeile(z0, {"instagram", "youtube"}, "", takt=T, bild_bedarf=7, planer=PL)
    gleich("mit vollem Planer: ready 0 ist Sollzustand → still, Haken (7 von 7), kein «37»", (neu.startswith("REEL-VORRAT"), "7 von 7 ✓" in neu, "37" in neu), (True, True, False))
    gleich("… Bild-Vorrat 0 wird als gewollt benannt, nicht als ⚠️", ("aber Planer voll (gewollt)" in neu, "Tagesbedarf 7 ⚠️" in neu), (True, False))
    gleich("offener Slot ≤ 24 h → ⚠️", zeile(z0, {"instagram"}, "", takt=T, planer=dict(PL, offen24={"instagram": 0, "tiktok": 1, "youtube": 0})).startswith("⚠️"), True)
    po = dict(PL, offen_h={"instagram": 0, "tiktok": 2, "youtube": 0}, offen={"instagram": 0, "tiktok": 2, "youtube": 0})
    gleich("2 offene Slots in 12 h, Vorrat 0 → Lücke 2 + ⚠️", ("Lücke 2" in zeile(z0, {"instagram"}, "", takt=T, planer=po), zeile(z0, {"instagram"}, "", takt=T, planer=po).startswith("⚠️")), (True, True))
    gleich("2 offene Slots in 12 h, Vorrat 2 CJ → gedeckt", "Lücke" in zeile(dict(z0, cj=2), {"instagram"}, "", takt=T, planer=po), False)
    gleich("offene Slots + Bild-Vorrat < Tagesbedarf → ⚠️ Bild-Mangel zählt wieder", "Tagesbedarf 7 ⚠️" in zeile(dict(z0, cj=9), {"instagram"}, "", takt=T, bild_bedarf=7, planer=po), True)
    sh = zeile(z0, {"instagram"}, "", takt=T, planer=dict(PL, bis=jp + datetime.timedelta(hours=10)))
    gleich("Planer-Horizont < 24 h → Zeile ⚠️ + «Horizont»", (sh.startswith("⚠️"), "Horizont < 24 h ⚠️" in sh), (True, True))
    sf = zeile(z0, {"instagram"}, "", takt=T, planer=dict(PL, fehler24={"instagram": 0, "tiktok": 0, "youtube": 1}))
    gleich("Planer-Fehler 24 h (Köder: YouTube-Quota) → Zeile ⚠️ mit Kanal", (sf.startswith("⚠️"), "Planer-Fehler 24 h 1 ⚠️ (youtube 1" in sf), (True, True))
    gleich("planer=None → Zeile unverändert wie vor 17.12.", zeile(z9, {"instagram"}, "", takt=T, planer=None), s9)
    print("TEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"BESTANDEN ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--test" in argv:
        return test()
    if "--video" in argv:
        try:
            print(video_main())
        except Exception as e:                      # nie still: eine kaputte Wache sagt es
            print(f"VIDEO-NACHSCHUB: unklar — {type(e).__name__}: {str(e)[:80]}")
        return 0
    jetzt = datetime.datetime.now(datetime.timezone.utc)
    try:
        zeilen = list(csv.DictReader(open(SEED, encoding="utf-8")))
    except OSError as e:
        print(f"REEL-VORRAT: unklar — {type(e).__name__}: {str(e)[:80]}")
        return 0
    aus, grund = netze_aus(jetzt=jetzt)
    try:
        gepostet = {l.strip().lower() for l in open(POSTED, encoding="utf-8") if l.strip()}
    except OSError:
        gepostet = frozenset()
    print(zeile(zaehlen(zeilen, jetzt, gepostet), aus, grund, bild_deckel_heute(jetzt=jetzt), index_h=index_alter_h(jetzt=jetzt),
                bild_bedarf=bild_tagesbedarf(jetzt=jetzt), planer=planer_lage(jetzt=jetzt)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
