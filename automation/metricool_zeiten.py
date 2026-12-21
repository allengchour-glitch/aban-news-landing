#!/usr/bin/env python3
"""metricool_zeiten.py — Postzeiten mit Beleg für den 7-Tage-Vorlauf (21.12.2026, Bericht dropship/METRICOOL-AUTOMATIK-2112.md).

WARUM: social_vorlauf.py plant seit dem rollenden Fenster (15.12.) praktisch jeden Social-Post nach dem festen Raster vom 18.10.
(automation/data/vorlauf_regeln.json); die Bestzeit-Abfrage des Posters entfällt dabei. Der Späher mass am 21.12.2026 zwei Rasterzeiten, bei denen
beide Quellen (Metricool-Kurve und eigene 90-Tage-Messung je Post) übereinstimmen:
  · YouTube 07:20 — 3 von 8 Shorts der Stunde 07 scheiterten am Upload-Kontingent des Metricool-Projekts («Quota exceeded … Video Uploads per day»),
    0 von 61 zu anderen Stunden (01.11.–21.12.); das Kontingent füllt sich um Mitternacht Pazifikzeit = 09:00 Zürich wieder. Neu 10:05.
  · Reel Instagram/Facebook 20:15 — Metricool 48/59 % des Tageshochs; eigene Messung 18 h gegen 20 h: Instagram 2,02× gegen 0,90×, Facebook 6,00×
    gegen 0,65×. Neu 18:15.
Der Beleg steht in EINER Datei (dropship/metricool_schnappschuss.json). Der Vorlauf nimmt deren Raster, wenn der Schnappschuss höchstens 10 Tage alt und
gültig ist und jede geänderte Zeit einen Entscheid mit Beleg hat — sonst das Raster aus vorlauf_regeln.json (Rückfall auf die Zeiten vom 18.10.).
Gleiche Zahl Zeiten je Format (kein Takt mehr), die Tageskappe in social_vorlauf.slots_erzeugen verhindert Zusatz-Slots für schon geplante Tage.

Regel für eine geänderte Zeit (Späher 21.12.): Aufnahme nur, wenn BEIDE Quellen übereinstimmen — Metricool je Netz des Formats ≥ +20 Prozentpunkte des
Tageshochs (Mittel der 7 Wochentage) UND eigene Messung neue Stunde ≥ 1,2 × alte Stunde bei je ≥ 10 Posts — oder die alte Zeit liegt in einem Sperrfenster
(vorlauf_regeln.json «sperrfenster», z. B. YouTube 05:00–09:05). Fällt der Metricool-Vorsprung später unter +10 Punkte, meldet die Zeile «ℹ️ Entscheid
prüfen» (kein automatischer Rückbau, die Sitzung entscheidet).
Sperrfenster in JEDEM Raster (Prüfer 21.12.2026: der Rückfall plante YouTube wieder um 07:20): eine Zeit im Fenster eines Netzes ihres Formats ersetzt
raster_fuer_planung durch die Entscheid-Zeit aus dem Schnappschuss (sperrfenster_ersetzen), sonst entfällt sie (Takt −1, Ampel ⚠️); social_vorlauf.py
legt zusätzlich selbst nie einen Slot im Fenster an.

Modi:
  --zeile [--auffrischen]  EINE Zeile «METRICOOL-ZEITEN: …», Exit 0 auch bei ⚠️. ⚠️ bei Schnappschuss > 10 T, fehlend oder ungültig (Rückfall), Rückfall
                           einzelner Formate, und wenn künftige Vorlauf-Slots ausserhalb der Fenster liegen (Sperrfenster eines Netzes oder keine passende
                           Rasterzeit). --auffrischen: ab 7 T Alter die vier Bestzeit-Kurven per REST nachlesen (nur lesend, höchstens 1 Versuch je 20 h).
                           «⚠️ METRICOOL-ZEITEN: unklar (…)» bei unlesbaren Regeln, fehlendem/unlesbarem Plan, Plan ohne «slots» und bei jedem Absturz —
                           nie die Entwarnung «0 Slots ausserhalb der Fenster», ohne dass ein Slot geprüft wurde (Prüfer 21.12.2026).
  --zeiten                 das Raster, das social_vorlauf.py jetzt nimmt (JSON: quelle, gruende, raster)
  --soll-ist               Soll/Ist-Tabelle (Markdown) je Format und Netz
  --einlesen ORDNER        gespeicherte Konnektor-Antworten → Schnappschuss (bestzeit_<netz>.json Pflicht für tiktok/instagram/facebook/youtube,
                           analytics_<netz>.json freiwillig). Ablauf der Sitzung: dropship/metricool_runde_prompt.txt
  --holen                  dasselbe direkt per REST (GET /v2/scheduler/besttimes/{netz}, nur lesend)
  --runde-parameter        die genauen Konnektor-Parameter der Runde (Datum mit Zürcher Versatz, Kennzahlen je Netz) als JSON
  --selbsttest             Köder + echte Fälle; die Kommandozeile läuft dabei als Kopie an einem anderen Pfad
  --mutation               je Schutzbedingung eine Kopie ohne sie (auch Tageskappe und Rasterwahl in social_vorlauf.py) — deren Selbsttest MUSS rot werden
Schreibt NUR dropship/metricool_schnappschuss.json (--einlesen/--holen/--auffrischen) und die Versuchsmarke /tmp/metricool_zeiten_auffrischen.txt —
nie Planer, Posts oder Shop. Umlenkung (Tests): METRICOOL_ZEITEN_SCHNAPPSCHUSS, _REGELN, _PLAN, _MARKE, _JETZT (ISO-UTC).
"""
import copy
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Zurich")
UTC = timezone.utc
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
NAME = "METRICOOL-ZEITEN"
WARN = "\u26a0\ufe0f"
MARKE_ID = "6227837"            # Metricool-Marke «Luxestyle» (getBrandSettings 21.12.2026)
NUTZER_ID = "4801419"           # Metricool-Nutzer (Vorgabe aller Poster und Wachen)
ZONE = "Europe/Zurich"
NETZE_KURVE = ("tiktok", "instagram", "facebook", "youtube")   # Pinterest/Threads: Metricool liefert keine Bestzeit («not available»)
MAX_ALTER_TAGE = 10             # Auftrag 21.12.: älter → Rückfall auf das Raster in vorlauf_regeln.json
AUFFRISCHEN_AB_TAGE = 7         # --auffrischen: ab diesem Alter nachlesen
VERSUCH_ABSTAND_H = 20          # höchstens ein Auffrisch-Versuch je 20 h
SCHWELLE_METRICOOL = 0.20       # Aufnahme: ≥ +20 Prozentpunkte des Tageshochs, je Netz des Formats
SCHWELLE_EIGEN = 1.2            # Aufnahme: eigene Messung neue Stunde ≥ 1,2 × alte Stunde …
MIN_N = 10                      # … bei je ≥ 10 Posts
SCHWELLE_HALTEN = 0.10          # danach: Vorsprung < +10 Punkte → ℹ️ «Entscheid prüfen»
BESTZEIT_AB = 0.80              # «Bestzeit» = Stunde mit ≥ 80 % des Tageshochs (7-Tage-Mittel)
AKTIV = ("geplant", "offen", "reserviert")   # Slot-Status, die noch gesendet werden
EIGEN_KANAL = {"tiktok": ("tiktok",), "youtube": ("youtube_short",), "reel_igfb": ("instagram_reel", "facebook_reel"),
               "karussell": ("instagram_karussell",)}
HHMM = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")
REST_BASIS = "https://app.metricool.com/api"
# Kennzahlen der Wochenlese (getAnalyticsDataByMetrics, Konnektor «evolution»): Code → (Netz, Name, Verdichtung) — Namen/Verdichtung aus
# getAnalyticsAvailableMetrics (21.12.2026). LAST = letzter Tageswert (Bestand), SUM = Summe der Tageswerte.
METRIKEN = {
    "TKEV07": ("tiktok", "Follower", "LAST"), "TKEV01": ("tiktok", "Videos", "SUM"), "TKEV02": ("tiktok", "Aufrufe der Videos des Zeitraums", "SUM"),
    "TKEV12": ("tiktok", "Videoaufrufe im Zeitraum", "SUM"), "TKEV09": ("tiktok", "Profilaufrufe", "SUM"), "TKEV06": ("tiktok", "Interaktionen", "SUM"),
    "TKEV11": ("tiktok", "Reichweite", "SUM"),
    "IGEV01": ("instagram", "Follower", "LAST"), "IGEV04": ("instagram", "Feed-Beiträge", "SUM"), "IGEV22": ("instagram", "Reels", "SUM"),
    "IGEV37": ("instagram", "Inhalte gesamt", "SUM"), "IGEV05": ("instagram", "Aufrufe (alle Formate + Profil)", "SUM"),
    "IGEV06": ("instagram", "Reichweite Konto", "SUM"), "IGEV23": ("instagram", "Reel-Aufrufe", "SUM"), "IGEV12": ("instagram", "Feed-Aufrufe", "SUM"),
    "IGEV38": ("instagram", "Interaktionen Feed + Reels", "SUM"), "IGEV42": ("instagram", "interagierende Konten", "SUM"),
    "FBEV17": ("facebook", "Follower", "LAST"), "FBEV04": ("facebook", "Feed-Beiträge", "SUM"), "FBEV21": ("facebook", "Reels", "SUM"),
    "FBEV35": ("facebook", "Stories", "SUM"), "FBEV33": ("facebook", "Inhalte gesamt", "SUM"), "FBEV03": ("facebook", "Seitenaufrufe", "SUM"),
    "FBEV22": ("facebook", "Reel-Aufrufe", "SUM"), "FBEV16": ("facebook", "Feed-Klicks", "SUM"), "FBEV49": ("facebook", "Medienaufrufe der Seite", "SUM"),
    "FBEV34": ("facebook", "Interaktionen Feed + Reels", "SUM"),
    "YTEV01": ("youtube", "Abonnenten", "LAST"), "YTEV04": ("youtube", "Videos", "SUM"), "YTEV02": ("youtube", "Aufrufe", "SUM"),
    "YTEV13": ("youtube", "Aufrufe der Videos des Zeitraums", "SUM"), "YTEV05": ("youtube", "neue Abonnenten", "SUM"),
    "PIEV09": ("pinterest", "Follower", "LAST"), "PIEV02": ("pinterest", "Pins", "SUM"), "PIEV01": ("pinterest", "Impressionen", "SUM"),
    "PIEV05": ("pinterest", "Pin-Klicks", "SUM"), "PIEV06": ("pinterest", "ausgehende Klicks", "SUM"), "PIEV07": ("pinterest", "Merken", "SUM"),
    "PIEV11": ("pinterest", "Impressionen neuer Pins", "SUM"), "PIEV15": ("pinterest", "ausgehende Klicks neuer Pins", "SUM"),
    "THEV01": ("threads", "Follower", "LAST"), "THEV02": ("threads", "Beiträge", "SUM"), "THEV06": ("threads", "Beitragsaufrufe", "SUM"),
    "THEV11": ("threads", "Profilaufrufe", "SUM"),
}
ANALYTICS_NETZE = ("tiktok", "instagram", "facebook", "youtube", "pinterest", "threads")


# ───────────────────────── Grundlagen ─────────────────────────
def pfade():
    e = os.environ.get
    return {"schnappschuss": e("METRICOOL_ZEITEN_SCHNAPPSCHUSS") or os.path.join(REPO, "dropship", "metricool_schnappschuss.json"),
            "regeln": e("METRICOOL_ZEITEN_REGELN") or os.path.join(HIER, "data", "vorlauf_regeln.json"),
            "plan": e("METRICOOL_ZEITEN_PLAN") or os.path.join(REPO, "dropship", "_vorlauf_plan.json"),
            "marke": e("METRICOOL_ZEITEN_MARKE") or "/tmp/metricool_zeiten_auffrischen.txt"}


def jetzt():
    t = os.environ.get("METRICOOL_ZEITEN_JETZT")
    return von_iso(t) if t else datetime.now(UTC)


def von_iso(s):
    return datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(UTC)


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def minuten(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def hhmm(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def laden(pfad):
    with open(pfad, encoding="utf-8") as f:
        d = json.load(f)
    if not isinstance(d, dict):
        raise ValueError("kein JSON-Objekt")
    return d


def atomar_json(pfad, daten):
    os.makedirs(os.path.dirname(os.path.abspath(pfad)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(pfad)), prefix=".metricool_zeiten.")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json.dumps(daten, ensure_ascii=False, indent=1) + "\n")
    os.chmod(tmp, 0o644)   # mkstemp legt 0600 an
    os.replace(tmp, pfad)


def alter_tage(snap, jetzt_utc):
    return (jetzt_utc - von_iso(snap["stand"])).total_seconds() / 86400


# ───────────────────────── Bestzeit-Kurven ─────────────────────────
def kurve_fehler(netz, k):
    """Bestzeit-Tabelle eines Netzes: Wochentage «1»…«7» (1 = Montag, wie Metricools dayOfWeek) × 24 Zahlen ≥ 0, je Tag Höchstwert > 0."""
    if not isinstance(k, dict):
        return [f"{netz}: keine Tabelle"]
    f = []
    if sorted(k) != [str(d) for d in range(1, 8)]:
        f.append(f"{netz}: Wochentage {sorted(k)} statt 1–7")
    for d in sorted(k):
        w = k[d]
        if not isinstance(w, list) or len(w) != 24:
            f.append(f"{netz} Tag {d}: {len(w) if isinstance(w, list) else '?'} Stunden statt 24")
        elif not all(isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 for x in w):
            f.append(f"{netz} Tag {d}: nicht nur Zahlen ≥ 0")
        elif max(w) <= 0:
            f.append(f"{netz} Tag {d}: nur Nullen")
    return f


def kurve_aus_antwort(roh):
    """Antwort von getBestTimeToPostByNetwork (Konnektor) oder GET /v2/scheduler/besttimes/{netz} (REST) → {"1": [24 Werte], …, "7": […]}.
    Nimmt auch die Ablageform des Harness ([{"type": "text", "text": "…"}]) und JSON als Text."""
    d = roh
    if isinstance(d, list) and d and isinstance(d[0], dict) and "text" in d[0]:
        d = d[0]["text"]
    if isinstance(d, str):
        d = json.loads(d)
    daten = d.get("data") if isinstance(d, dict) else None
    if not isinstance(daten, list) or not daten:
        raise ValueError("Antwort ohne data-Liste")
    k = {}
    for tag in daten:
        wd = str(int(tag["dayOfWeek"]))
        if wd in k:
            raise ValueError(f"Wochentag {wd} doppelt")
        stunden = {}
        for h in tag.get("bestTimesByHour") or []:
            stunden[int(h["hourOfDay"])] = h["value"]
        if sorted(stunden) != list(range(24)):
            raise ValueError(f"Tag {wd}: {len(stunden)} Stunden statt 0–23")
        k[wd] = [stunden[h] for h in range(24)]
    f = kurve_fehler("Antwort", k)
    if f:
        raise ValueError("; ".join(f[:2]))
    return k


def anteil(kurve, stunde, tag=None):
    """Wert der Stunde ÷ Tageshöchstwert; ohne Tag das Mittel der 7 Wochentage (so rechnete der Späher: TikTok 08:05 = 46 %)."""
    if tag is not None:
        w = kurve[str(tag)]
        return w[stunde] / max(w)
    return statistics.mean(kurve[str(d)][stunde] / max(kurve[str(d)]) for d in range(1, 8))


def bestzeiten(kurve):
    return [h for h in range(24) if anteil(kurve, h) >= BESTZEIT_AB]


# ───────────────────────── Schnappschuss ─────────────────────────
def form_fehler(s):
    f = []
    if s.get("version") != 1:
        f.append(f"version {s.get('version')!r} ≠ 1")
    try:
        von_iso(s.get("stand"))
    except (TypeError, ValueError):
        f.append("stand fehlt/unlesbar")
    if str(s.get("marke")) != MARKE_ID:
        f.append(f"marke {s.get('marke')!r} ≠ {MARKE_ID}")
    if s.get("zeitzone") != ZONE:
        f.append(f"zeitzone {s.get('zeitzone')!r} ≠ {ZONE}")
    b = s.get("bestzeit")
    if not isinstance(b, dict):
        f.append("bestzeit fehlt")
    else:
        for n in NETZE_KURVE:
            f += kurve_fehler(n, b[n]) if n in b else [f"bestzeit: Netz {n} fehlt"]
        fremd = sorted(n for n in b if n not in NETZE_KURVE)
        if fremd:
            f.append(f"bestzeit: unbekanntes Netz {fremd}")
    r = s.get("raster", {})
    if not isinstance(r, dict) or not all(isinstance(v, list) for v in r.values()):
        f.append("raster ist kein {Format: [HH:MM, …]}")
    if not isinstance(s.get("entscheide", []), list):
        f.append("entscheide ist keine Liste")
    return f


def sperrfenster(regeln):
    """{netz: [(von_min, bis_min)]} aus vorlauf_regeln.json «sperrfenster» (Zürcher Ortszeit, [von, bis)); Schlüssel mit «_» = Doku."""
    out = {}
    for netz, liste in (regeln.get("sperrfenster") or {}).items():
        if not netz.startswith("_"):
            out[netz] = [(minuten(f[0]), minuten(f[1])) for f in liste]
    return out


def im_sperrfenster(netze, m, sf):
    """→ Name des ersten Netzes, dessen Sperrfenster die Minute m (Zürich) enthält, sonst None. Fenster über Mitternacht (von > bis) gehen auch."""
    for n in netze:
        for a, b in sf.get(n, []):
            if (a <= m < b) if a <= b else (m >= a or m < b):
                return n
    return None


def entscheid_fuer(snap, fmt, neu):
    for e in snap.get("entscheide") or []:
        if isinstance(e, dict) and e.get("format") == fmt and e.get("neu") == neu:
            return e
    return None


def beleg_fehler(e, fmt, regeln):
    """'' = Beleg trägt den Entscheid. Regel (Späher 21.12.): alte Zeit im Sperrfenster eines Netzes des Formats → Verlegen ist Pflicht. Sonst müssen
    BEIDE Quellen übereinstimmen: Metricool je Netz mit Kurve ≥ +20 Punkte UND eigene Messung neue Stunde ≥ 1,2 × alte bei je ≥ 10 Posts."""
    netze = regeln["formate"][fmt]["netze"]
    if HHMM.match(str(e.get("alt"))) and im_sperrfenster(netze, minuten(e["alt"]), sperrfenster(regeln)):
        return ""
    b = e.get("beleg") or {}
    mc = b.get("metricool") or {}
    kurven_netze = [n for n in netze if n in NETZE_KURVE]
    if not kurven_netze or any(n not in mc for n in kurven_netze):
        return "Beleg Metricool fehlt"
    for n in kurven_netze:
        alt, neu = mc[n]
        if neu - alt < SCHWELLE_METRICOOL - 1e-9:
            return f"Metricool {n} nur {100 * (neu - alt):+.0f} Punkte (Regel ≥ +20)"
    eg = b.get("eigen") or {}
    kanaele = EIGEN_KANAL.get(fmt, ())
    if not kanaele or any(k not in eg for k in kanaele):
        return "Beleg eigene Messung fehlt"
    for k in kanaele:
        (m_alt, n_alt), (m_neu, n_neu) = eg[k]
        if min(n_alt, n_neu) < MIN_N:
            return f"eigene Messung {k}: n {min(n_alt, n_neu)} < {MIN_N}"
        if m_neu < SCHWELLE_EIGEN * m_alt:
            return f"eigene Messung {k}: {m_neu:.2f} < 1,2 × {m_alt:.2f}"
    return ""


def w_format(fmt, zeiten, regeln, snap):
    return "" if fmt in regeln["raster"] and fmt in regeln.get("formate", {}) else f"{fmt}: unbekanntes Format"


def w_takt(fmt, zeiten, regeln, snap):
    soll = len(regeln["raster"].get(fmt, []))
    if not isinstance(zeiten, list) or len(zeiten) != soll:
        return f"{fmt}: {len(zeiten) if isinstance(zeiten, list) else '?'} Zeiten statt {soll} (der Takt bliebe nicht gleich)"
    return ""


def w_uhrzeit(fmt, zeiten, regeln, snap):
    return "" if all(isinstance(z, str) and HHMM.match(z) for z in zeiten) else f"{fmt}: Uhrzeit nicht HH:MM ({zeiten})"


def _gueltig(zeiten):
    return [z for z in zeiten if isinstance(z, str) and HHMM.match(z)]


def w_abstand(fmt, zeiten, regeln, snap):
    """Abstand zwischen zwei Zeiten des Formats (auch über Mitternacht) ≥ abstand_min seiner Netze — sonst stünden zwei Posts zu nah (oder doppelt)."""
    m = sorted(minuten(z) for z in _gueltig(zeiten))
    if len(m) < 2:
        return ""
    ab = max(regeln.get("abstand_min", {}).get(n, 60) for n in regeln["formate"][fmt]["netze"])
    luecken = [b - a for a, b in zip(m, m[1:])] + [m[0] + 1440 - m[-1]]
    if min(luecken) < ab:
        return f"{fmt}: Abstand {min(luecken)} min < {ab} min"
    return ""


def w_sperrfenster(fmt, zeiten, regeln, snap):
    sf = sperrfenster(regeln)
    for z in _gueltig(zeiten):
        n = im_sperrfenster(regeln["formate"][fmt]["netze"], minuten(z), sf)
        if n:
            return f"{fmt} {z}: im Sperrfenster ({n})"
    return ""


def w_beleg(fmt, zeiten, regeln, snap):
    """Jede Zeit, die nicht im Raster vom 18.10. steht, braucht einen Entscheid, dessen Beleg die Regel erfüllt (beleg_fehler)."""
    for z in zeiten:
        if z in regeln["raster"][fmt]:
            continue
        e = entscheid_fuer(snap, fmt, z)
        if e is None:
            return f"{fmt} {z}: kein Entscheid mit Beleg"
        g = beleg_fehler(e, fmt, regeln)
        if g:
            return f"{fmt} {z}: {g}"
    return ""


def w_zuordnung(fmt, zeiten, regeln, snap):
    """Die Entscheide der neuen Zeiten ersetzen genau die weggefallenen Zeiten (eine je eine) — sonst ändert sich der Plan anders, als der Beleg sagt."""
    alte = sorted(str((entscheid_fuer(snap, fmt, z) or {}).get("alt")) for z in zeiten if z not in regeln["raster"][fmt])
    weg = sorted(z for z in regeln["raster"][fmt] if z not in zeiten)
    return "" if alte == weg else f"{fmt}: Entscheide ersetzen {alte}, weggefallen sind {weg}"


WACHEN = (w_format, w_takt, w_uhrzeit, w_abstand, w_sperrfenster, w_beleg, w_zuordnung)   # Reihenfolge: jede setzt nur die vorigen voraus


def raster_fehler(fmt, zeiten, regeln, snap):
    """Gründe, warum der Schnappschuss für dieses Format NICHT gilt (leer = gilt) — die erste Wache, die anschlägt. Der Selbsttest ruft jede Wache auch
    einzeln mit einem Köder, in dem nur sie entscheidet (Schichten, die einander verdecken, fielen in der Mutationsprobe sonst nicht auf)."""
    for w in WACHEN:
        g = w(fmt, zeiten, regeln, snap)
        if g:
            return [g]
    return []


def sperrfenster_ersetzen(regeln, raster, snap):
    """Prüfer 21.12.2026: das Sperrfenster galt nur für Zeiten aus dem Schnappschuss — im Rückfall (Schnappschuss fehlt, ungültig oder > 10 T alt, ein Format
    verworfen) plante der Vorlauf YouTube wieder um 07:20, mitten im Fenster (3 von 8 Shorts der Stunde 07 scheiterten am Upload-Kontingent). Jetzt gilt es
    für JEDES Raster: eine Zeit im Sperrfenster eines Netzes ihres Formats wird durch die Entscheid-Zeit ersetzt (Entscheid im Schnappschuss mit diesem
    Format und alt = diese Zeit, auch aus einem alten oder ungültigen Schnappschuss: für eine alte Zeit im Fenster ist das Fenster selbst der Beleg, s.
    beleg_fehler), wenn die neue Zeit HH:MM ist, ausserhalb jedes Fensters der Netze liegt und den Abstand hält (w_abstand) — sonst entfällt die Zeit
    (Takt −1, die Ampel meldet es mit ⚠️). → (raster, [(art, format, text)]), art «ersetzt» oder «entfällt»."""
    sf = sperrfenster(regeln)
    entscheide = [e for e in snap["entscheide"] if isinstance(e, dict)] if isinstance(snap, dict) and isinstance(snap.get("entscheide"), list) else []
    out, notizen = {}, []
    for fmt, zeiten in raster.items():
        netze = (regeln.get("formate", {}).get(fmt) or {}).get("netze") or []
        neu = list(zeiten)
        for i, z in enumerate(zeiten):
            n = im_sperrfenster(netze, minuten(z), sf) if isinstance(z, str) and HHMM.match(z) else None
            if not n:
                continue
            ersatz = None
            for e in entscheide:
                k = e.get("neu")
                if e.get("format") != fmt or e.get("alt") != z or not (isinstance(k, str) and HHMM.match(k)):
                    continue
                if im_sperrfenster(netze, minuten(k), sf) or w_abstand(fmt, [k if j == i else x for j, x in enumerate(neu)], regeln, snap):
                    continue
                ersatz = k
                break
            neu[i] = ersatz
            notizen.append(("ersetzt", fmt, f"{fmt} {z} → {ersatz} (Fenster {n}, Entscheid)") if ersatz else
                           ("entfällt", fmt, f"{fmt} {z} entfällt (Fenster {n}, kein gültiger Entscheid)"))
        out[fmt] = [x for x in neu if x is not None]
    return out, notizen


def _raster_wahl(regeln, jetzt_utc, pfad=None):
    """→ (raster, quelle, gruende) VOR der Sperrfenster-Durchsetzung (raster_fuer_planung). Ausgang ist das Raster aus vorlauf_regeln.json; jedes Format,
    dessen Schnappschuss-Zeiten alle Wachen bestehen, nimmt die Zeiten des Schnappschusses. quelle «schnappschuss» (gültig und ≤ 10 T alt) oder «rückfall».
    gruende = warum etwas NICHT aus dem Schnappschuss kommt."""
    basis = {k: list(v) for k, v in regeln["raster"].items()}
    pfad = pfad or pfade()["schnappschuss"]
    try:
        snap = laden(pfad)
    except FileNotFoundError:
        return basis, "rückfall", ["Schnappschuss fehlt"]
    except (OSError, ValueError) as e:
        return basis, "rückfall", [f"Schnappschuss unlesbar ({type(e).__name__})"]
    f = form_fehler(snap)
    if f:
        return basis, "rückfall", ["Schnappschuss ungültig: " + f[0]]
    alter = alter_tage(snap, jetzt_utc)
    if alter < -1 / 24:
        return basis, "rückfall", [f"Schnappschuss-Stand {snap['stand'][:10]} liegt in der Zukunft"]
    if alter > MAX_ALTER_TAGE:
        return basis, "rückfall", [f"Schnappschuss {alter:.0f} T alt (> {MAX_ALTER_TAGE})"]
    raster, gruende = dict(basis), []
    for fmt, zeiten in sorted((snap.get("raster") or {}).items()):
        g = raster_fehler(fmt, zeiten, regeln, snap)
        if g:
            gruende += g
            continue
        raster[fmt] = list(zeiten)
    return raster, "schnappschuss", gruende


def raster_fuer_planung(regeln, jetzt_utc, pfad=None, notizen=None):
    """→ (raster, quelle, gruende): die Wahl aus _raster_wahl, danach setzt sperrfenster_ersetzen die Sperrfenster durch — in JEDEM Fall, auch im Rückfall.
    notizen (Liste, freiwillig) bekommt je ersetzte oder weggefallene Zeit ein Tripel (art, format, text)."""
    pfad = pfad or pfade()["schnappschuss"]
    raster, quelle, gruende = _raster_wahl(regeln, jetzt_utc, pfad)
    try:
        roh = laden(pfad)   # auch ein alter oder ungültiger Schnappschuss trägt die Entscheid-Zeit
    except (OSError, ValueError):
        roh = None
    raster, n = sperrfenster_ersetzen(regeln, raster, roh)
    if notizen is not None:
        notizen.extend(n)
    return raster, quelle, gruende


def entscheid_hinweise(snap, regeln):
    """ℹ️-Texte: Entscheide, die die AKTUELLE Metricool-Kurve nur noch mit < +10 Punkten trägt (alte Zeit nicht im Sperrfenster). Kein Rückbau."""
    out, sf = [], sperrfenster(regeln)
    for e in snap.get("entscheide") or []:
        try:
            fmt, alt, neu = e["format"], e["alt"], e["neu"]
            netze = regeln["formate"][fmt]["netze"]
            if im_sperrfenster(netze, minuten(alt), sf):
                continue
            for n in netze:
                if n in snap.get("bestzeit", {}):
                    k = snap["bestzeit"][n]
                    v = anteil(k, int(neu[:2])) - anteil(k, int(alt[:2]))
                    if v < SCHWELLE_HALTEN:
                        out.append(f"Entscheid {fmt} {alt}→{neu} prüfen (Metricool {n} nur noch {100 * v:+.0f} Punkte)")
        except (KeyError, TypeError, ValueError):
            out.append("Entscheid unlesbar")
    return out


# ───────────────────────── Plan: Fenster und Soll/Ist ─────────────────────────
def formate_aus():
    """Formate, die der Betreiber abgeschaltet hat (social_formate.py; Bild-Beitrag/Bild-Story seit 01.12.) — fehlt das Modul: keine."""
    try:
        if HIER not in sys.path:
            sys.path.insert(0, HIER)
        import social_formate as SF
        return {f for f in ("bild", "story", "tiktok", "youtube", "reel_igfb", "karussell", "pin") if SF.planer_format_aus(f)}
    except Exception:
        return set()


def slot_verstoesse(plan, regeln, raster_bekannt, jetzt_utc):
    """Künftige Vorlauf-Slots (geplant/offen/reserviert), die AUSSERHALB der Fenster liegen: (a) Zürcher Zeit im Sperrfenster eines ihrer Netze, oder
    (b) keine bekannte Rasterzeit des Formats (Oktober-Raster, Schnappschuss, wirksam) im Abstand ≤ grösster Versatz (Zeitzonen-/Umstellungsfehler).
    → [(slot, format, lokal, grund)]"""
    sf = sperrfenster(regeln)
    tol = max(abs(v) for v in regeln.get("versatz_min") or [0])
    out = []
    for name, s in sorted((plan.get("slots") or {}).items()):
        if s.get("status") not in AKTIV:
            continue
        try:
            t = von_iso(s["termin_utc"])
        except (KeyError, TypeError, ValueError):
            out.append((name, s.get("format"), None, "Termin unlesbar"))
            continue
        if t <= jetzt_utc:
            continue
        fmt = s.get("format")
        if fmt not in regeln.get("formate", {}):
            out.append((name, fmt, t.astimezone(TZ), "unbekanntes Format"))
            continue
        lokal = t.astimezone(TZ)
        m = lokal.hour * 60 + lokal.minute
        n = im_sperrfenster(regeln["formate"][fmt]["netze"], m, sf)
        if n:
            out.append((name, fmt, lokal, f"Sperrfenster {n}"))
            continue
        zeiten = raster_bekannt.get(fmt, set())
        if not any(min(abs(m - minuten(z)), 1440 - abs(m - minuten(z))) <= tol for z in zeiten):
            out.append((name, fmt, lokal, "keine passende Rasterzeit"))
    return out


def raster_bekannt(regeln, raster, snap):
    """Alle legitimen Rasterzeiten je Format: Oktober-Raster ∪ wirksames Raster ∪ Schnappschuss (Slots aus einer früheren Phase bleiben gültig)."""
    out = {}
    for quelle in (regeln.get("raster") or {}, raster or {}, (snap or {}).get("raster") or {}):
        for fmt, zeiten in quelle.items():
            out.setdefault(fmt, set()).update(z for z in zeiten if isinstance(z, str) and HHMM.match(z))
    return out


def soll_ist(snap, regeln, raster, plan, jetzt_utc, aus=frozenset()):
    """Zeilen je Format × Netz mit Kurve: wirksames Raster mit Metricool-Anteil (7-Tage-Mittel) und eigener Messung, Bestzeiten (≥ 80 %), und das Ist der
    künftigen Slots der nächsten 7 Tage (Anteil zum Wochentag + Stunde des Slots)."""
    zeilen = []
    bis = jetzt_utc + timedelta(days=7)
    for fmt in sorted(raster):
        if fmt in aus or fmt not in regeln.get("formate", {}):
            continue
        for n in regeln["formate"][fmt]["netze"]:
            k = (snap or {}).get("bestzeit", {}).get(n)
            ist, ist_n = [], 0
            for s in (plan.get("slots") or {}).values():
                if s.get("format") != fmt or s.get("status") not in AKTIV:
                    continue
                try:
                    t = von_iso(s["termin_utc"])
                except (KeyError, TypeError, ValueError):
                    continue
                if jetzt_utc < t <= bis:
                    ist_n += 1
                    if k:
                        lt = t.astimezone(TZ)
                        ist.append(anteil(k, lt.hour, lt.isoweekday()))
            eigen = []
            for kanal in EIGEN_KANAL.get(fmt, ()):
                if (kanal.startswith(n) or kanal == n) and (snap or {}).get("eigen", {}).get(kanal):
                    st = snap["eigen"][kanal].get("stunden", {})
                    eigen = [st.get(z[:2]) for z in raster[fmt]]
            zeilen.append({"format": fmt, "netz": n, "raster": list(raster[fmt]), "oktober": list(regeln["raster"].get(fmt, [])),
                           "anteil": [anteil(k, int(z[:2])) for z in raster[fmt]] if k else None,
                           "anteil_oktober": [anteil(k, int(z[:2])) for z in regeln["raster"].get(fmt, [])] if k else None,
                           "bestzeiten": bestzeiten(k) if k else None, "eigen": eigen,
                           "ist_n": ist_n, "ist_anteil": statistics.mean(ist) if ist else None})
    return zeilen


def soll_ist_markdown(zeilen):
    pr = lambda v: "–" if v is None else f"{100 * v:.0f} %"
    out = ["| Format | Netz | Raster jetzt | Anteil am Tageshoch | Raster 18.10. | Anteil 18.10. | eigene Messung (rel. Median, n) | Bestzeiten ≥ 80 % | geplant 7 T: Ø Anteil (n) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for z in zeilen:
        eig = " · ".join("–" if e is None else f"{e[0]:.2f} ({e[1]})" for e in z["eigen"]) if z["eigen"] else "–"
        best = ", ".join(f"{h:02d}" for h in z["bestzeiten"]) if z["bestzeiten"] else "– (keine Kurve)"
        out.append(f"| {z['format']} | {z['netz']} | {' · '.join(z['raster'])} | "
                   f"{' · '.join(pr(a) for a in z['anteil']) if z['anteil'] else '–'} | {' · '.join(z['oktober'])} | "
                   f"{' · '.join(pr(a) for a in z['anteil_oktober']) if z['anteil_oktober'] else '–'} | {eig} | {best} | "
                   f"{pr(z['ist_anteil'])} ({z['ist_n']}) |")
    return "\n".join(out)


# ───────────────────────── Einlesen / Auffrischen ─────────────────────────
def analytics_aus_antwort(roh):
    """Antwort von getAnalyticsDataByMetrics → {"von", "bis", "tage", "werte": {Code: Zahl}} (Verdichtung je Code laut METRIKEN; unbekannte Codes fallen weg)."""
    d = roh
    if isinstance(d, list) and d and isinstance(d[0], dict) and "text" in d[0]:
        d = d[0]["text"]
    if isinstance(d, str):
        d = json.loads(d)
    if not isinstance(d, dict) or not isinstance(d.get("headers"), list) or not isinstance(d.get("rows"), list):
        raise ValueError("Antwort ohne headers/rows")
    werte, tage, pos = {}, set(), 0
    for h in d["headers"]:
        spalten, n = h.get("columns") or [], int(h.get("rowCount") or 0)
        zeilen = d["rows"][pos:pos + n]
        pos += n
        if "evdate" not in spalten:
            continue
        i_d = spalten.index("evdate")
        zeilen = sorted((z for z in zeilen if z[i_d]), key=lambda z: z[i_d])
        tage.update(z[i_d] for z in zeilen)
        for i, code in enumerate(spalten):
            if code not in METRIKEN:
                continue
            reihe = [float(z[i]) for z in zeilen if z[i] not in (None, "")]
            if reihe:
                werte[code] = round(reihe[-1] if METRIKEN[code][2] == "LAST" else sum(reihe), 2)
    if not tage:
        raise ValueError("keine Tageszeilen (evdate)")
    t = sorted(tage)
    return {"von": f"{t[0][:4]}-{t[0][4:6]}-{t[0][6:]}", "bis": f"{t[-1][:4]}-{t[-1][4:6]}-{t[-1][6:]}", "tage": len(t), "werte": werte}


def mit_neuen_kurven(snap, kurven, stand, quelle, zeitraum=None, analytics=None):
    """Neuer Schnappschuss: Kurven, Stand, Quelle (und ggf. Analytics) ersetzt — Raster, Entscheide, eigene Messung bleiben. Wirft ValueError bei Formfehlern."""
    neu = copy.deepcopy(snap)
    neu["bestzeit"] = {n: kurven[n] for n in NETZE_KURVE if n in kurven}
    neu["stand"] = iso(stand)
    neu["quelle"] = quelle
    neu["zeitraum"] = zeitraum
    if analytics:
        neu.setdefault("analytics_30t", {}).update(analytics)
    neu.setdefault("verlauf", []).append({"stand": iso(stand), "quelle": quelle})
    neu["verlauf"] = neu["verlauf"][-20:]
    f = form_fehler(neu)
    if f:
        raise ValueError("neuer Schnappschuss ungültig: " + "; ".join(f[:3]))
    return neu


def einlesen(ordner, p, jetzt_utc):
    """Konnektor-Antworten der Sitzung → Schnappschuss. Alle vier Bestzeit-Dateien sind Pflicht; ohne gültigen bisherigen Schnappschuss kein Schreiben
    (Raster und Entscheide gingen sonst verloren)."""
    snap = laden(p["schnappschuss"])
    kurven = {}
    for n in NETZE_KURVE:
        pf = os.path.join(ordner, f"bestzeit_{n}.json")
        with open(pf, encoding="utf-8") as f:
            kurven[n] = kurve_aus_antwort(json.load(f))
    analytics = {}
    for n in ANALYTICS_NETZE:
        pf = os.path.join(ordner, f"analytics_{n}.json")
        if os.path.exists(pf):
            with open(pf, encoding="utf-8") as f:
                a = analytics_aus_antwort(json.load(f))
            a["werte"] = {c: v for c, v in a["werte"].items() if METRIKEN[c][0] == n}
            analytics[n] = a
    neu = mit_neuen_kurven(snap, kurven, jetzt_utc, "Konnektor getBestTimeToPostByNetwork (Sitzung, Metricool-Runde)", None, analytics or None)
    atomar_json(p["schnappschuss"], neu)
    return neu, sorted(analytics)


def marke_nutzer():
    """→ (userId, blogId) für die REST-Abrufe. 21.12.2026 gemessen: METRICOOL_BLOG_ID/_USER_ID stehen in der Umgebung, aber LEER — leer gilt wie fehlend
    (Vorgabe aus dem Repo; os.environ.get(…, Vorgabe) gäbe "" und Metricool nähme die Standard-Marke — das Konto hat zwei). Eine gesetzte FREMDE Marke
    bricht ab (ValueError), statt fremde Daten zu lesen."""
    blog = os.environ.get("METRICOOL_BLOG_ID") or MARKE_ID
    user = os.environ.get("METRICOOL_USER_ID") or NUTZER_ID
    if blog != MARKE_ID:
        raise ValueError(f"METRICOOL_BLOG_ID {blog} ≠ {MARKE_ID} — fremde Marke, nichts gelesen")
    return user, blog


def rest_holen(jetzt_utc):
    """GET /v2/scheduler/besttimes/{netz} für die vier Netze (nur lesend; Token wie automation/metricool_planer_wache.py, Marke/Nutzer aus marke_nutzer)."""
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    import metricool_planer_wache as W
    user, blog = marke_nutzer()
    tok = W.token()
    if not tok:
        raise ValueError("kein METRICOOL_USER_TOKEN")
    von = (jetzt_utc.astimezone(TZ) + timedelta(days=1)).date()
    bis = von + timedelta(days=6)
    out = {}
    for n in NETZE_KURVE:
        url = (f"{REST_BASIS}/v2/scheduler/besttimes/{n}?userId={user}&blogId={blog}&start={von}T00:00:00&end={bis}T23:59:59"
               f"&timezone={urllib.parse.quote(ZONE)}")
        req = urllib.request.Request(url, headers={"X-Mc-Auth": tok, "User-Agent": "luxe-metricool-zeiten"})
        with urllib.request.urlopen(req, timeout=15) as r:
            out[n] = kurve_aus_antwort(json.loads(r.read().decode("utf-8", "replace")))
    return out, {"von": str(von), "bis": str(bis)}


def holen_und_schreiben(p, jetzt_utc, holen_fn=None):
    snap = laden(p["schnappschuss"])
    kurven, zeitraum = (holen_fn or rest_holen)(jetzt_utc)
    neu = mit_neuen_kurven(snap, kurven, jetzt_utc, "REST GET /v2/scheduler/besttimes (nur lesend)", zeitraum)
    atomar_json(p["schnappschuss"], neu)
    return neu


def auffrischen_wenn_faellig(p, jetzt_utc, holen_fn=None):
    """--auffrischen: Schnappschuss gültig und ≥ 7 T alt → die vier Kurven per REST nachlesen, höchstens ein Versuch je 20 h (Marke vor dem Abruf).
    Ein fehlender/ungültiger Schnappschuss wird NICHT neu angelegt (Raster-Entscheide gingen verloren) — die Zeile meldet ihn. → Notiz ('' = nichts getan)."""
    try:
        snap = laden(p["schnappschuss"])
    except (OSError, ValueError):
        return ""
    if form_fehler(snap) or alter_tage(snap, jetzt_utc) < AUFFRISCHEN_AB_TAGE:
        return ""
    try:
        with open(p["marke"], encoding="utf-8") as f:
            letzte = von_iso(f.read().split()[0])
        if (jetzt_utc - letzte).total_seconds() < VERSUCH_ABSTAND_H * 3600:
            return ""
    except (OSError, IndexError, ValueError):
        pass
    try:
        with open(p["marke"], "w", encoding="utf-8") as f:
            f.write(iso(jetzt_utc) + "\n")
    except OSError:
        return "Auffrischen ausgesetzt (Marke nicht schreibbar)"
    try:
        holen_und_schreiben(p, jetzt_utc, holen_fn)
        return "per REST aufgefrischt"
    except Exception as e:
        return f"Auffrischen gescheitert ({type(e).__name__}: {str(e)[:60]})"


def runde_parameter(jetzt_utc):
    """Die genauen Konnektor-Parameter der Metricool-Runde (dropship/metricool_runde_prompt.txt) — Daten mit dem richtigen Zürcher Versatz (+01:00/+02:00)."""
    morgen = (jetzt_utc.astimezone(TZ) + timedelta(days=1)).date()
    heute = jetzt_utc.astimezone(TZ).date()
    z = lambda d, h, m, sek: datetime(d.year, d.month, d.day, h, m, sek, tzinfo=TZ).isoformat()
    bis = morgen + timedelta(days=6)
    a_von, a_bis = heute - timedelta(days=30), heute - timedelta(days=1)
    return {"bestzeit": [{"brandId": MARKE_ID, "fromDate": z(morgen, 0, 0, 0), "toDate": z(bis, 23, 59, 59), "timezone": ZONE, "socialNetwork": n,
                          "speichern_als": f"bestzeit_{n}.json"} for n in NETZE_KURVE],
            "analytics": [{"brandId": MARKE_ID, "from": z(a_von, 0, 0, 0), "to": z(a_bis, 23, 59, 59),
                           "metrics": [c for c, v in METRIKEN.items() if v[0] == n], "speichern_als": f"analytics_{n}.json"} for n in ANALYTICS_NETZE]}


# ───────────────────────── Ampelzeile ─────────────────────────
def zeile(jetzt_utc, p=None, auffrischen=False, holen_fn=None, aus=None):
    p = p or pfade()
    try:
        regeln = laden(p["regeln"])
        regeln["raster"], regeln["formate"]
    except Exception as e:
        return f"{WARN} {NAME}: unklar (vorlauf_regeln.json nicht lesbar: {type(e).__name__})"
    notiz = auffrischen_wenn_faellig(p, jetzt_utc, holen_fn) if auffrischen else ""
    sf_notizen = []
    raster, quelle, gruende = raster_fuer_planung(regeln, jetzt_utc, p["schnappschuss"], sf_notizen)
    try:
        snap = laden(p["schnappschuss"])
        if form_fehler(snap):
            snap = None
    except (OSError, ValueError):
        snap = None
    # Prüfer 21.12.2026: Plan fehlt, unlesbar oder ohne «slots» → «⚠️ … unklar (Plan …)». Vorher stand dann die Entwarnung «0 Slots ausserhalb der
    # Fenster», obwohl kein Slot geprüft war (Ampel-Regel: bei Fehler «unklar», nie 0).
    plan_unklar = ""
    try:
        plan = laden(p["plan"])
        if not isinstance(plan.get("slots"), dict):
            plan_unklar = "Plan ohne slots"
    except FileNotFoundError:
        plan_unklar = "Plan fehlt"
    except (OSError, ValueError) as e:
        plan_unklar = f"Plan unlesbar: {type(e).__name__}"
    if plan_unklar:
        plan = {"slots": {}}
    aus = formate_aus() if aus is None else aus
    warn, info = [], []
    if quelle == "rückfall":
        warn.append(f"Rückfall auf Raster 18.10. ({gruende[0]})")
    elif gruende:
        warn.append(f"{len(gruende)} Format(e) zurück auf 18.10. ({gruende[0]})")
    for art, fmt, text in sf_notizen:   # ersetzte Zeit = ℹ️; weggefallene Zeit = ⚠️ (der Takt des Formats sinkt)
        if fmt not in aus:
            (warn if art == "entfällt" else info).append(f"Sperrfenster: {text}")
    v = [] if plan_unklar else slot_verstoesse(plan, regeln, raster_bekannt(regeln, raster, snap), jetzt_utc)
    if v:
        sperr = [x for x in v if x[3].startswith("Sperrfenster")]
        teil = []
        if sperr:
            tage = sorted(x[2] for x in sperr)
            zeiten = sorted({f"{x[1]} {x[2]:%H:%M}" for x in sperr})
            teil.append(f"{len(sperr)} im Sperrfenster ({', '.join(zeiten[:3])}; {tage[0]:%d.%m.}–{tage[-1]:%d.%m.})")
        rest = [x for x in v if not x[3].startswith("Sperrfenster")]
        if rest:
            teil.append(f"{len(rest)} ohne passende Rasterzeit ({rest[0][1]} {rest[0][2]:%d.%m. %H:%M})" if rest[0][2] else f"{len(rest)} unlesbar")
        warn.append("geplante Slots ausserhalb der Fenster: " + " · ".join(teil))
    if notiz:
        (warn if "gescheitert" in notiz else info).append(notiz)
    if snap:
        info += entscheid_hinweise(snap, regeln)
        a = alter_tage(snap, jetzt_utc)
        stand = f"Schnappschuss {von_iso(snap['stand']).astimezone(TZ):%d.%m.} ({max(a, 0):.0f} T)"
    else:
        stand = "Schnappschuss fehlt/ungültig"
    geaendert = []   # nur Formate mit wirklich neuen Zeiten (eine weggefallene Zeit allein ist keine «neue»)
    for fmt in sorted(raster):
        neu_z = [z for z in raster[fmt] if z not in regeln["raster"].get(fmt, [])]
        if neu_z and fmt not in aus:
            geaendert.append(f"{fmt} {' '.join(neu_z)}")
    teil_raster = ("Raster aus Schnappschuss" + (f" (neu: {', '.join(geaendert)})" if geaendert else " (= 18.10.)")) if quelle == "schnappschuss" else "Raster 18.10."
    zl = soll_ist(snap, regeln, raster, plan, jetzt_utc, aus) if snap else []
    ist = [z["ist_anteil"] for z in zl if z["ist_anteil"] is not None]
    soll = [a for z in zl for a in (z["anteil"] or [])]
    kenn = f"Bestzeit-Anteil geplant 7 T Ø {100 * statistics.mean(ist):.0f} % · Raster Ø {100 * statistics.mean(soll):.0f} %" if ist and soll else ""
    teile = [stand, teil_raster] + ([kenn] if kenn else []) + [f"ℹ️ {i}" for i in info]   # kenn: Ø Anteil am Tageshoch der geplanten Slots (7 T) und des Rasters
    if plan_unklar:
        return f"{WARN} {NAME}: unklar ({plan_unklar}) · " + " · ".join(warn + teile)
    if warn:
        return f"{WARN} {NAME}: " + " · ".join(warn) + " · " + " · ".join(teile)
    return f"{NAME}: " + " · ".join(teile) + " · 0 Slots ausserhalb der Fenster"


# ───────────────────────── Selbsttest ─────────────────────────
REGELN_TEST = {
    "raster": {"tiktok": ["08:05", "13:05", "20:05"], "youtube": ["07:20", "16:05"], "reel_igfb": ["12:15", "20:15"], "bild": ["09:45", "16:10"],
               "karussell": ["21:15"], "story": ["12:45", "19:10"], "pin": ["14:40", "17:10", "19:40", "21:50"]},
    "formate": {"tiktok": {"netze": ["tiktok"]}, "youtube": {"netze": ["youtube"]}, "reel_igfb": {"netze": ["instagram", "facebook"]},
                "bild": {"netze": ["instagram"]}, "karussell": {"netze": ["instagram"]}, "story": {"netze": ["instagram", "facebook"]},
                "pin": {"netze": ["pinterest"]}},
    "abstand_min": {"tiktok": 90, "youtube": 90, "instagram": 60, "facebook": 60, "pinterest": 90, "threads": 120},
    "versatz_min": [0, 20, -20, 40, -40, 60],
    "sperrfenster": {"_doku": "Test", "youtube": [["05:00", "09:05"]]},
}


def _kurve(spitzen):
    tag = [100] * 24
    for h in range(24):
        if any(abs(h - s) == 1 for s in spitzen):
            tag[h] = 500
    for s in spitzen:
        tag[s] = 1000
    return {str(d): list(tag) for d in range(1, 8)}


def beispiel_schnappschuss(stand):
    """Gültiger Schnappschuss für Tests (synthetische Kurven; Entscheide wie am 21.12.2026). Auch social_vorlauf.py --selbsttest nimmt ihn."""
    return {"version": 1, "stand": stand, "marke": MARKE_ID, "zeitzone": ZONE, "quelle": "Test",
            "bestzeit": {"tiktok": _kurve([10, 12, 18]), "instagram": _kurve([10, 12, 18]), "facebook": _kurve([10, 12, 18]), "youtube": _kurve([10, 16])},
            "raster": {"tiktok": ["08:05", "13:05", "20:05"], "youtube": ["10:05", "16:05"], "reel_igfb": ["12:15", "18:15"]},
            "entscheide": [
                {"format": "youtube", "alt": "07:20", "neu": "10:05",
                 "beleg": {"metricool": {"youtube": [0.57, 0.87]}, "eigen": {"youtube_short": [[0.57, 10], [1.04, 21]]}}},
                {"format": "reel_igfb", "alt": "20:15", "neu": "18:15",
                 "beleg": {"metricool": {"instagram": [0.48, 0.79], "facebook": [0.59, 0.79]},
                           "eigen": {"instagram_reel": [[0.90, 16], [2.02, 19]], "facebook_reel": [[0.65, 17], [6.00, 19]]}}}]}


def _antwort(kurve):
    """Konnektor-/REST-Form aus einer Kurve (Reihenfolge wie Metricool: Tag 2 … 7, dann 1)."""
    return {"data": [{"dayOfWeek": int(d), "bestTimesByHour": [{"hourOfDay": h, "value": v} for h, v in enumerate(kurve[d])]}
                     for d in ("2", "3", "4", "5", "6", "7", "1")]}


# ───────────────────────── Verdrahtungs-Prüfungen (Prüfer 21.12.2026, zweite Runde) ─────────────────────────
def aufseher_zeile_fehler(text):
    """Mangel der Aufseher-Zeile in engine_keepalive.sh ('' = in Ordnung): genau EIN Aufruf «metricool_zeiten.py --zeile», er beginnt mit «{ timeout N python3 »
    (keine Bedingung davor — weder «[ -f … ] &&» noch «[ -r … ] &&», «test … &&» oder «if …; then»: fehlt das Werkzeug, verschwände die Zeile still) und
    trägt die Ersatzzeile «|| echo "⚠️ METRICOOL-ZEITEN: unklar …"»."""
    zl = [x for x in text.splitlines() if "metricool_zeiten.py" in x and "--zeile" in x and not x.lstrip().startswith("#")]
    if len(zl) != 1:
        return f"{len(zl)} Aufrufe statt genau einem"
    if not re.match(r"\s*\{\s*timeout\s+\d+\s+python3\s", zl[0]):
        return "Aufruf steht hinter einer Bedingung oder ohne timeout (fehlt das Werkzeug, verschwände die Zeile still)"
    if not re.search(r"\|\|\s*echo\s+\"" + re.escape(f"{WARN} {NAME}: unklar"), zl[0]):
        return "Ersatzzeile mit ⚠️ fehlt"
    return ""


_ENV_NAME = r"""["']METRICOOL_(?:BLOG|USER)_ID["']"""
ENV_MUSTER_PY = (   # Lesarten, bei denen eine LEERE Umgebungsvariable «» statt der Vorgabe ergäbe (sie steht leer in der Umgebung) oder das Lesen abstürzt
    ("Vorgabe als zweites Argument", re.compile(r"(?:environ\.get|getenv)\(\s*" + _ENV_NAME + r"\s*,")),
    ("Lesen ohne «or Vorgabe»", re.compile(r"(?:environ\.get|getenv)\(\s*" + _ENV_NAME + r"\s*\)(?!\s*or\b)")),
    ("direkter Zugriff environ[…]", re.compile(r"environ\[\s*" + _ENV_NAME + r"\s*\](?!\s*=(?!=))")),
    ("Abfrage «in os.environ»", re.compile(_ENV_NAME + r"\s+(?:not\s+)?in\s+(?:os\.)?environ")),
)
ENV_MUSTER_JS = (("?? statt ||", re.compile(r"process\.env\.METRICOOL_(?:BLOG|USER)_ID\s*\?\?")),)


def env_lint(txt, py=True, nur_erstes=False):
    """Namen der Muster, die txt trifft. nur_erstes: nur das alte Muster (für diese Datei selbst — ihr Selbsttest setzt und löscht die Variablen)."""
    muster = ENV_MUSTER_PY[:1] if (py and nur_erstes) else (ENV_MUSTER_PY if py else ENV_MUSTER_JS)
    return [name for name, m in muster if m.search(txt)]


def lint_wurzeln():
    """Ordner, die der Selbsttest nach den Mustern durchsucht: automation/ UND tools/ (Prüfer: tools/ fehlte)."""
    return [HIER, os.path.join(REPO, "tools")]


def env_lint_baum(wurzeln):
    treffer = []
    for w in wurzeln:
        for wurzel, ordner_, dateien in os.walk(w):
            ordner_[:] = [o for o in ordner_ if o not in ("node_modules", "__pycache__")]
            for d in dateien:
                if d.endswith((".py", ".mjs", ".js")):
                    try:
                        txt = open(os.path.join(wurzel, d), encoding="utf-8", errors="replace").read()
                    except OSError:
                        continue
                    g = env_lint(txt, d.endswith(".py"), nur_erstes=(d == "metricool_zeiten.py"))
                    if g:
                        treffer.append(f"{os.path.relpath(os.path.join(wurzel, d), os.path.dirname(w))} ({g[0]})")
    return treffer


def rueckfall_erwartet(regeln, snap):
    """Sollform des Rückfall-Rasters, unabhängig von sperrfenster_ersetzen formuliert: das Raster aus vorlauf_regeln.json; eine Zeit im Sperrfenster eines
    Netzes ihres Formats wird zur «neu»-Zeit des Entscheids mit diesem Format und alt = diese Zeit, ohne Entscheid entfällt sie. (Prüfer, zweite Runde: H6
    verglich mit dem Schnappschuss-Raster und wurde bei einem zweiten gültigen YouTube-Entscheid oder ohne YouTube-Zeile rot, obwohl das Verhalten stimmte.)"""
    sf, out = sperrfenster(regeln), {}
    for fmt, zeiten in regeln["raster"].items():
        netze, neu = regeln["formate"][fmt]["netze"], []
        for z in zeiten:
            if not im_sperrfenster(netze, minuten(z), sf):
                neu.append(z)
                continue
            k = next((e.get("neu") for e in (snap.get("entscheide") or []) if isinstance(e, dict) and e.get("format") == fmt and e.get("alt") == z), None)
            if k:
                neu.append(k)
        out[fmt] = neu
    return out


def selbsttest():
    fehler, zaehler = [], [0]

    def ok(bed, text):
        zaehler[0] += 1
        if not bed:
            fehler.append(text)
    R = copy.deepcopy(REGELN_TEST)
    J = datetime(2026, 12, 21, 18, 0, tzinfo=UTC)
    tmp = tempfile.mkdtemp(prefix="mz_test_")
    try:
        def snap_datei(s, name="s.json"):
            pf = os.path.join(tmp, name)
            with open(pf, "w", encoding="utf-8") as f:
                json.dump(s, f)
            return pf

        def wahl(s, jetzt_utc=J):
            return raster_fuer_planung(R, jetzt_utc, snap_datei(s))
        gut = beispiel_schnappschuss("2026-12-21T17:00:00Z")
        # A. Rasterwahl — echter Fall und Rückfälle
        r, q, g = wahl(gut)
        ok(r["youtube"] == ["10:05", "16:05"] and r["reel_igfb"] == ["12:15", "18:15"] and q == "schnappschuss" and not g, f"A1 gültig: {r['youtube']} {q} {g}")
        ok(r["pin"] == R["raster"]["pin"] and r["bild"] == R["raster"]["bild"], "A1 Formate ohne Eintrag bleiben beim Raster 18.10.")
        n2 = []
        r, q, g = raster_fuer_planung(R, J, os.path.join(tmp, "gibt_es_nicht.json"), n2)
        ok(q == "rückfall" and r["youtube"] == ["16:05"] and r["reel_igfb"] == ["12:15", "20:15"] and "fehlt" in g[0]
           and [(a, f) for a, f, _ in n2] == [("entfällt", "youtube")],
           f"A2 fehlender Schnappschuss: Raster 18.10., YouTube 07:20 entfällt (Sperrfenster, kein Entscheid): {q} {g} {r['youtube']} {n2}")
        with open(os.path.join(tmp, "kaputt.json"), "w") as f:
            f.write("{nicht json")
        ok(raster_fuer_planung(R, J, os.path.join(tmp, "kaputt.json"))[1] == "rückfall", "A3 unlesbarer Schnappschuss")
        ok(wahl(gut, J + timedelta(days=10.5))[1] == "rückfall", "A4 Köder: 10,5 Tage alt muss zurückfallen")
        ok(wahl(gut, J + timedelta(days=9.5))[1] == "schnappschuss", "A4 echter Fall: 9,5 Tage alt gilt noch")
        ok(wahl(gut, J - timedelta(days=2))[1] == "rückfall", "A5 Stand in der Zukunft muss zurückfallen")
        n7 = []
        r, q, g = raster_fuer_planung(R, J + timedelta(days=10.5), snap_datei(gut), n7)
        ok(q == "rückfall" and r["youtube"] == ["10:05", "16:05"] and r["reel_igfb"] == ["12:15", "20:15"]
           and [(a, f) for a, f, _ in n7] == [("ersetzt", "youtube")] and "07:20 → 10:05" in n7[0][2],
           f"A7 Prüfer 21.12.: Rückfall (10,5 T alt) nimmt für YouTube 07:20 die Entscheid-Zeit 10:05, Reel bleibt 18.10.: {r} {n7}")
        r, q, g = wahl(dict(gut, marke="6394001"))
        ok(q == "rückfall" and r["youtube"] == ["10:05", "16:05"], f"A8 ungültiger Schnappschuss: Entscheid-Zeit gilt trotzdem (Fenster = Beleg): {r['youtube']} {g}")
        for was, aend in (("23 Stunden", lambda s: s["bestzeit"]["youtube"]["3"].pop()),
                          ("Wochentag fehlt", lambda s: s["bestzeit"]["tiktok"].pop("7")),
                          ("negativer Wert", lambda s: s["bestzeit"]["instagram"]["1"].__setitem__(5, -1)),
                          ("Tag nur Nullen", lambda s: s["bestzeit"]["facebook"].__setitem__("2", [0] * 24)),
                          ("unbekanntes Netz (Unsinn-Filter)", lambda s: s["bestzeit"].__setitem__("linkedin", _kurve([9]))),
                          ("Netz fehlt", lambda s: s["bestzeit"].pop("facebook")),
                          ("fremde Marke", lambda s: s.__setitem__("marke", "6394001")),
                          ("fremde Zeitzone", lambda s: s.__setitem__("zeitzone", "UTC")),
                          ("version", lambda s: s.__setitem__("version", 2))):
            s = copy.deepcopy(gut)
            aend(s)
            ok(wahl(s)[1] == "rückfall", f"A6 Formfehler «{was}» muss zurückfallen")
        # B0. jede Wache EINZELN — Köder (muss anschlagen) und echter Fall (darf nicht); so verdeckt keine Schicht die andere in der Mutationsprobe
        S0 = gut
        ok(bool(w_format("linkedin", ["10:00"], R, S0)) and not w_format("youtube", ["10:05", "16:05"], R, S0), "B0 w_format")
        ok(bool(w_takt("youtube", ["10:05", "13:05", "16:05"], R, S0)) and bool(w_takt("youtube", ["10:05"], R, S0))
           and not w_takt("youtube", ["10:05", "16:05"], R, S0), "B0 w_takt (3 und 1 statt 2 Zeiten)")
        ok(bool(w_uhrzeit("youtube", ["10:5", "16:05"], R, S0)) and bool(w_uhrzeit("youtube", ["24:00", "16:05"], R, S0))
           and not w_uhrzeit("youtube", ["10:05", "16:05"], R, S0), "B0 w_uhrzeit")
        ok(bool(w_abstand("youtube", ["10:05", "11:00"], R, S0)) and bool(w_abstand("youtube", ["16:05", "16:05"], R, S0))
           and bool(w_abstand("youtube", ["23:50", "00:30"], R, S0)) and not w_abstand("youtube", ["10:05", "11:35"], R, S0),
           "B0 w_abstand (55 min, doppelt, 40 min über Mitternacht; echter Fall 90 min)")
        ok(bool(w_sperrfenster("youtube", ["08:30", "16:05"], R, S0)) and bool(w_sperrfenster("youtube", ["05:00", "16:05"], R, S0))
           and not w_sperrfenster("youtube", ["09:05", "16:05"], R, S0) and not w_sperrfenster("reel_igfb", ["07:00", "18:15"], R, S0),
           "B0 w_sperrfenster ([05:00, 09:05), nur YouTube)")
        ok(bool(w_beleg("youtube", ["10:05", "16:05"], R, dict(S0, entscheide=[]))) and not w_beleg("youtube", ["10:05", "16:05"], R, S0)
           and not w_beleg("youtube", ["07:20", "16:05"], R, dict(S0, entscheide=[])), "B0 w_beleg (neue Zeit ohne Entscheid; Raster 18.10. braucht keinen)")
        ok(bool(w_zuordnung("youtube", ["10:05", "16:05"], R, dict(S0, entscheide=[dict(S0["entscheide"][0], alt="16:05")])))
           and not w_zuordnung("youtube", ["10:05", "16:05"], R, S0), "B0 w_zuordnung (Entscheid ersetzt 16:05, weggefallen ist 07:20)")
        # B. Wachen je Format: der Köder ändert NUR ein Format (die anderen bleiben aus dem Schnappschuss) und NUR eine Bedingung entscheidet
        def nur(fmt_zeiten, entscheide=None):
            s = copy.deepcopy(gut)
            s["raster"].update(fmt_zeiten)
            if entscheide is not None:
                s["entscheide"] = entscheide
            return wahl(s)
        stark = lambda alt, neu: {"format": "youtube", "alt": alt, "neu": neu,
                                  "beleg": {"metricool": {"youtube": [0.30, 0.90]}, "eigen": {"youtube_short": [[0.5, 20], [1.5, 20]]}}}
        reel = gut["entscheide"][1]
        r, q, g = nur({"youtube": ["10:05", "13:05", "16:05"]})
        ok(r["youtube"] == ["10:05", "16:05"] and r["reel_igfb"] == ["12:15", "18:15"] and "Zeiten statt" in (g[0] if g else ""),
           f"B1 Takt (3 statt 2 Zeiten): YouTube verworfen, Rückfall nimmt die Entscheid-Zeit 10:05 statt 07:20: {r['youtube']} {g}")
        r, q, g = nur({"youtube": ["10:5", "16:05"]})
        ok(r["youtube"] == ["10:05", "16:05"] and "HH:MM" in (g[0] if g else ""), f"B2 Uhrzeit nicht HH:MM: {r['youtube']} {g}")
        r, q, g = nur({"youtube": ["10:05", "11:00"]}, [stark("07:20", "10:05"), stark("16:05", "11:00"), reel])
        ok(r["youtube"] == ["10:05", "16:05"] and "Abstand" in (g[0] if g else ""), f"B3 Köder Abstand 55 min: {r['youtube']} {g}")
        r, q, g = nur({"youtube": ["10:05", "11:35"]}, [stark("07:20", "10:05"), stark("16:05", "11:35"), reel])
        ok(r["youtube"] == ["10:05", "11:35"] and not g, f"B3 echter Fall Abstand 90 min: {r['youtube']} {g}")
        r, q, g = nur({"youtube": ["08:30", "16:05"]}, [stark("07:20", "08:30"), reel])
        ok(r["youtube"] == ["16:05"] and "Sperrfenster" in (g[0] if g else ""),
           f"B4 Köder Sperrfenster 08:30 (auch der Entscheid zeigt ins Fenster → 07:20 entfällt statt geplant): {r['youtube']} {g}")
        r, q, g = nur({"youtube": ["09:05", "16:05"]}, [stark("07:20", "09:05"), reel])
        ok(r["youtube"] == ["09:05", "16:05"] and not g, f"B4 echter Fall 09:05 = Ende des Fensters (offen): {r['youtube']} {g}")
        r, q, g = nur({"linkedin": ["10:00"]})
        ok(r["youtube"] == ["10:05", "16:05"] and "linkedin" not in r and g, "B5 unbekanntes Format fällt weg, der Rest gilt")
        r, q, g = nur({}, [reel])
        ok(r["youtube"] == ["16:05"] and "kein Entscheid" in (g[0] if g else ""), f"B6 Köder geänderte Zeit ohne Entscheid (07:20 entfällt): {r['youtube']} {g}")
        r, q, g = nur({}, [dict(gut["entscheide"][0], alt="09:00"), reel])
        ok(r["youtube"] == ["16:05"] and "weggefallen" in (g[0] if g else ""),
           f"B7 Köder Entscheid ersetzt eine Zeit, die nicht im Raster stand (gilt auch nicht als Entscheid-Zeit für 07:20): {r['youtube']} {g}")
        schwach = {"format": "youtube", "alt": "07:20", "neu": "10:05",
                   "beleg": {"metricool": {"youtube": [0.80, 0.85]}, "eigen": {"youtube_short": [[1.0, 3], [1.0, 3]]}}}
        r, q, g = nur({}, [schwach, reel])
        ok(r["youtube"] == ["10:05", "16:05"] and not g, f"B8 echter Fall: 07:20 im Sperrfenster → Verlegen gilt auch mit schwachem Beleg (kein Rückfall): {g}")
        def reel_mit(mc_ig=(0.48, 0.79), mc_fb=(0.59, 0.79), ig=((0.90, 16), (2.02, 19)), fb=((0.65, 17), (6.00, 19)), ohne=()):
            b = {"metricool": {"instagram": list(mc_ig), "facebook": list(mc_fb)},
                 "eigen": {"instagram_reel": [list(ig[0]), list(ig[1])], "facebook_reel": [list(fb[0]), list(fb[1])]}}
            for k in ohne:
                b.pop(k)
            return [gut["entscheide"][0], {"format": "reel_igfb", "alt": "20:15", "neu": "18:15", "beleg": b}]
        r, q, g = nur({}, reel_mit())
        ok(r["reel_igfb"] == ["12:15", "18:15"] and not g, f"B9 echter Fall 21.12. (Instagram +31, Facebook +20, 2,24× / 9,2×): {g}")
        r, q, g = nur({}, reel_mit(mc_fb=(0.59, 0.74)))
        ok(r["reel_igfb"] == ["12:15", "20:15"] and r["youtube"] == ["10:05", "16:05"] and "Metricool" in (g[0] if g else ""), f"B10 Köder Metricool +15: {g}")
        r, q, g = nur({}, reel_mit(ig=((0.90, 16), (0.99, 19))))
        ok(r["reel_igfb"] == ["12:15", "20:15"] and "eigene Messung" in (g[0] if g else ""), f"B11 Köder eigene Messung 1,1×: {g}")
        r, q, g = nur({}, reel_mit(fb=((0.65, 8), (6.00, 19))))
        ok(r["reel_igfb"] == ["12:15", "20:15"] and "n 8" in (g[0] if g else ""), f"B12 Köder n 8 < 10: {g}")
        r, q, g = nur({}, reel_mit(ohne=("eigen",)))
        ok(r["reel_igfb"] == ["12:15", "20:15"] and "fehlt" in (g[0] if g else ""), f"B13 Köder Beleg ohne eigene Messung: {g}")
        r, q, g = nur({}, reel_mit(ohne=("metricool",)))
        ok(r["reel_igfb"] == ["12:15", "20:15"] and "fehlt" in (g[0] if g else ""), f"B14 Köder Beleg ohne Metricool: {g}")
        # B15–B17 Prüfer 21.12.: die Entscheid-Zeit für eine Zeit im Sperrfenster muss selbst taugen (Abstand, HH:MM, richtiges Format)
        r, q, g = nur({"youtube": ["16:30", "16:05"]}, [stark("07:20", "16:30"), reel])
        ok(r["youtube"] == ["16:05"] and "Abstand" in (g[0] if g else ""), f"B15 Köder Entscheid-Zeit 16:30 hält den Abstand zu 16:05 nicht → 07:20 entfällt: {r['youtube']} {g}")
        r, q, g = nur({"youtube": ["10:5", "16:05"]}, [stark("07:20", "10:5"), reel])
        ok(r["youtube"] == ["16:05"], f"B16 Köder Entscheid-Zeit «10:5» (nicht HH:MM) → 07:20 entfällt: {r['youtube']} {g}")
        r, q, g = nur({}, [dict(gut["entscheide"][0], format="reel_igfb"), reel])
        ok(r["youtube"] == ["16:05"], f"B17 Köder Entscheid 07:20→10:05 eines anderen Formats gilt nicht für YouTube: {r['youtube']} {g}")
        # S. sperrfenster_ersetzen direkt
        r_s, n_s = sperrfenster_ersetzen(R, {"tiktok": ["08:05"], "youtube": ["10:05", "16:05"]}, gut)
        ok(r_s == {"tiktok": ["08:05"], "youtube": ["10:05", "16:05"]} and n_s == [], f"S1 ohne Zeit im Fenster: unverändert, keine Notiz: {r_s} {n_s}")
        Rm = copy.deepcopy(R)
        Rm["sperrfenster"]["pinterest"] = [["21:00", "01:00"]]
        r_s, n_s = sperrfenster_ersetzen(Rm, {"pin": ["14:40", "21:50", "00:30"]}, None)
        ok(r_s == {"pin": ["14:40"]} and [a for a, _, _ in n_s] == ["entfällt", "entfällt"], f"S2 Fenster über Mitternacht, ohne Schnappschuss: {r_s} {n_s}")
        # C. Fenster der geplanten Slots
        def slot(fmt, termin, status="geplant"):
            return {"format": fmt, "termin_utc": termin, "status": status}
        rb = raster_bekannt(R, wahl(gut)[0], gut)
        plan = {"slots": {"a": slot("youtube", "2026-12-22T06:20:00Z"), "b": slot("youtube", "2026-12-22T09:25:00Z"),
                          "c": slot("tiktok", "2026-12-22T10:30:00Z"), "d": slot("youtube", "2026-12-21T06:20:00Z"),
                          "e": slot("youtube", "2026-12-23T06:20:00Z", "fehler"), "f": slot("reel_igfb", "2026-12-22T19:15:00Z"),
                          "g": slot("pin", "2026-12-22T13:40:00Z"), "h": slot("youtube", "2027-06-01T05:20:00Z")}}
        v = {x[0]: x[3] for x in slot_verstoesse(plan, R, rb, J)}
        ok(v.get("a", "").startswith("Sperrfenster"), f"C1 YouTube 07:20 (Winterzeit) im Sperrfenster: {v}")
        ok(v.get("h", "").startswith("Sperrfenster"), f"C2 YouTube 07:20 Sommerzeit (05:20 UTC) im Sperrfenster: {v}")
        ok("b" not in v and "f" not in v and "g" not in v, f"C3 echte Fälle 10:25 (Versatz +20), Reel 20:15 (Raster 18.10.), Pin 14:40: {v}")
        ok(v.get("c") == "keine passende Rasterzeit", f"C4 Köder TikTok 11:30 ohne Rasterzeit: {v}")
        ok("d" not in v, "C5 vergangener Slot zählt nicht")
        ok("e" not in v, "C6 Slot mit Status «fehler» zählt nicht")
        # D. Antworten lesen (Konnektor/REST, Harness-Ablage), Analytics
        k = _kurve([10, 16])
        ok(kurve_aus_antwort(_antwort(k)) == k, "D1 Konnektor-Form")
        ok(kurve_aus_antwort([{"type": "text", "text": json.dumps(_antwort(k))}]) == k, "D2 Harness-Ablage")
        a = _antwort(k)
        a["data"][0]["bestTimesByHour"].pop()
        try:
            kurve_aus_antwort(a)
            ok(False, "D3 Köder: 23 Stunden muss abgelehnt werden")
        except ValueError:
            pass
        a = _antwort(k)
        a["data"].append(copy.deepcopy(a["data"][1]))   # 8 Einträge: alle 7 Tage + Tag 3 doppelt — ohne Doppel-Prüfung stünden 7 gültige Tage da
        try:
            kurve_aus_antwort(a)
            ok(False, "D4 Köder: doppelter Wochentag muss abgelehnt werden")
        except ValueError:
            pass
        try:
            kurve_aus_antwort({"error": "x"})
            ok(False, "D5 Köder: Antwort ohne data")
        except ValueError:
            pass
        an = {"headers": [{"columns": ["YTEV01", "YTEV04", "XXEV99", "evdate"], "rowCount": 3}],
              "rows": [["15.0", None, "7", "20261220"], ["13.0", "1.0", "7", "20261121"], ["14.0", "3.0", None, "20261205"]]}
        aa = analytics_aus_antwort(an)
        ok(aa["werte"] == {"YTEV01": 15.0, "YTEV04": 4.0} and aa["von"] == "2026-11-21" and aa["bis"] == "2026-12-20" and aa["tage"] == 3,
           f"D6 Analytics: LAST nach Datum, SUM, unbekannter Code fällt weg: {aa}")
        # E. Einlesen und Auffrischen (Wegwerf-Pfade, eingespritzter Abruf)
        p = {"schnappschuss": os.path.join(tmp, "e.json"), "regeln": os.path.join(tmp, "r.json"), "plan": os.path.join(tmp, "p.json"),
             "marke": os.path.join(tmp, "marke.txt")}
        alt = beispiel_schnappschuss("2026-12-10T08:00:00Z")
        atomar_json(p["schnappschuss"], alt)
        aufrufe = []
        neu_k = {n: _kurve([9, 15]) for n in NETZE_KURVE}

        def holen_ok(j):
            aufrufe.append(j)
            return neu_k, {"von": "2026-12-22", "bis": "2026-12-28"}
        ok(auffrischen_wenn_faellig(p, datetime(2026, 12, 16, 8, 0, tzinfo=UTC), holen_ok) == "" and not aufrufe, "E1 6 T alt: kein Abruf")
        ok(auffrischen_wenn_faellig(p, J, holen_ok) == "per REST aufgefrischt" and len(aufrufe) == 1, f"E2 11 T alt: ein Abruf ({len(aufrufe)})")
        s2 = laden(p["schnappschuss"])
        ok(s2["stand"] == iso(J) and s2["bestzeit"]["youtube"] == neu_k["youtube"] and s2["raster"] == alt["raster"] and s2["entscheide"] == alt["entscheide"],
           "E3 Auffrischen ersetzt Kurven + Stand, Raster/Entscheide bleiben")
        atomar_json(p["schnappschuss"], alt)
        ok(auffrischen_wenn_faellig(p, J + timedelta(hours=5), holen_ok) == "" and len(aufrufe) == 1, "E4 Marke < 20 h: kein zweiter Abruf")
        os.remove(p["marke"])

        def holen_kaputt(j):
            return {n: {"1": [1] * 23} for n in NETZE_KURVE}, None
        n_e5 = auffrischen_wenn_faellig(p, J, holen_kaputt)
        ok("gescheitert" in n_e5 and laden(p["schnappschuss"]) == alt, f"E5 ungültige Kurven: nichts geschrieben ({n_e5})")
        os.remove(p["marke"])
        os.remove(p["schnappschuss"])
        ok(auffrischen_wenn_faellig(p, J, holen_ok) == "" and not os.path.exists(p["schnappschuss"]), "E6 fehlender Schnappschuss wird nicht neu angelegt")
        ordner = os.path.join(tmp, "runde")
        os.makedirs(ordner)
        atomar_json(p["schnappschuss"], alt)
        for n in NETZE_KURVE[:3]:
            with open(os.path.join(ordner, f"bestzeit_{n}.json"), "w") as f:
                json.dump(_antwort(neu_k[n]), f)
        try:
            einlesen(ordner, p, J)
            ok(False, "E7 Köder: fehlende YouTube-Datei muss abbrechen")
        except OSError:
            ok(laden(p["schnappschuss"]) == alt, "E7 nach Abbruch unverändert")
        with open(os.path.join(ordner, "bestzeit_youtube.json"), "w") as f:
            json.dump([{"type": "text", "text": json.dumps(_antwort(neu_k["youtube"]))}], f)
        with open(os.path.join(ordner, "analytics_youtube.json"), "w") as f:
            json.dump(an, f)
        s3, an_netze = einlesen(ordner, p, J)
        ok(s3["bestzeit"]["youtube"] == neu_k["youtube"] and s3["analytics_30t"]["youtube"]["werte"]["YTEV01"] == 15.0 and an_netze == ["youtube"]
           and s3["raster"] == alt["raster"], "E8 Einlesen: Kurven + Analytics, Raster bleibt")
        # F. Ampelzeile (Fälle je Zweig)
        atomar_json(p["regeln"], R)
        atomar_json(p["plan"], {"slots": {"b": slot("youtube", "2026-12-22T09:25:00Z"), "g": slot("pin", "2026-12-22T13:40:00Z")}})
        atomar_json(p["schnappschuss"], gut)
        z = zeile(J, p, aus=set())
        ok(z.startswith(f"{NAME}: Schnappschuss 21.12. (0 T)") and "neu: reel_igfb 18:15, youtube 10:05" in z and "0 Slots ausserhalb" in z, f"F1 gut: {z}")
        z = zeile(J + timedelta(days=11), p, aus=set())
        ok(z.startswith(f"{WARN} {NAME}: Rückfall") and "11 T alt" in z, f"F2 alt: {z}")
        atomar_json(p["plan"], plan)
        z = zeile(J, p, aus=set())
        ok(z.startswith(f"{WARN} {NAME}: geplante Slots ausserhalb der Fenster: 2 im Sperrfenster (youtube 07:20; 22.12.–01.06.) · 1 ohne passende Rasterzeit"), f"F3 Fenster: {z}")
        os.remove(p["schnappschuss"])
        ok(zeile(J, p, aus=set()).startswith(f"{WARN} {NAME}: Rückfall auf Raster 18.10. (Schnappschuss fehlt)"), "F4 fehlender Schnappschuss")
        with open(p["regeln"], "w") as f:
            f.write("{")
        ok(zeile(J, p, aus=set()).startswith(f"{WARN} {NAME}: unklar"), "F5 Regeln unlesbar → ⚠️ unklar")
        s = copy.deepcopy(gut)
        s["bestzeit"]["facebook"] = _kurve([10, 12, 20])
        atomar_json(p["regeln"], R)
        atomar_json(p["plan"], {"slots": {}})
        atomar_json(p["schnappschuss"], s)
        z = zeile(J, p, aus=set())
        ok("ℹ️ Entscheid reel_igfb 20:15→18:15 prüfen (Metricool facebook" in z and not z.startswith(WARN), f"F6 Beleg trägt nicht mehr → nur ℹ️: {z}")
        # F7 Prüfer 21.12.: Plan fehlt / 0 Byte / {} / slots als Liste / Liste statt Objekt → «⚠️ … unklar (Plan …)», nie «0 Slots ausserhalb der Fenster»
        atomar_json(p["schnappschuss"], gut)
        for was, inhalt, erwartet in (("fehlt", None, "Plan fehlt"), ("0 Byte", "", "Plan unlesbar: JSONDecodeError"), ("{}", "{}", "Plan ohne slots"),
                                      ("slots als Liste", '{"slots": []}', "Plan ohne slots"), ("Liste statt Objekt", "[]", "Plan unlesbar: ValueError")):
            if os.path.exists(p["plan"]):
                os.remove(p["plan"])
            if inhalt is not None:
                with open(p["plan"], "w", encoding="utf-8") as f:
                    f.write(inhalt)
            z = zeile(J, p, aus=set())
            ok(z.startswith(f"{WARN} {NAME}: unklar ({erwartet}) · Schnappschuss 21.12.") and "0 Slots" not in z, f"F7 Plan {was}: {z}")
        atomar_json(p["plan"], {"slots": {}})
        z = zeile(J, p, aus=set())
        ok(z.startswith(f"{NAME}: Schnappschuss 21.12.") and z.endswith(" · 0 Slots ausserhalb der Fenster"), f"F7 echter Fall: lesbarer leerer Plan: {z}")
        # F8 ein Format fällt zurück → ⚠️ (nicht nur ℹ️); die Entscheid-Zeit steht als ℹ️ dabei
        s8 = copy.deepcopy(gut)
        s8["raster"]["youtube"] = ["10:05", "13:05", "16:05"]
        atomar_json(p["schnappschuss"], s8)
        z = zeile(J, p, aus=set())
        ok(z.startswith(f"{WARN} {NAME}: 1 Format(e) zurück auf 18.10. (youtube: 3 Zeiten statt 2") and "ℹ️ Sperrfenster: youtube 07:20 → 10:05" in z,
           f"F8 Format-Rückfall → ⚠️: {z}")
        # F9 Auffrischen gescheitert → ⚠️
        atomar_json(p["schnappschuss"], beispiel_schnappschuss(iso(J - timedelta(days=8))))
        if os.path.exists(p["marke"]):
            os.remove(p["marke"])

        def holen_netzfehler(j):
            raise OSError("Netz weg (Test)")
        z = zeile(J, p, auffrischen=True, holen_fn=holen_netzfehler, aus=set())
        ok(z.startswith(f"{WARN} {NAME}: Auffrischen gescheitert (OSError"), f"F9 Auffrischen gescheitert → ⚠️: {z}")
        # F10 Zeit im Sperrfenster ohne Entscheid (hier ein TikTok-Fenster, TikTok nicht im Schnappschuss-Raster) → entfällt mit ⚠️ (Takt −1)
        R10 = copy.deepcopy(R)
        R10["sperrfenster"]["tiktok"] = [["07:00", "09:00"]]
        atomar_json(p["regeln"], R10)
        s10 = copy.deepcopy(gut)
        s10["raster"].pop("tiktok")
        atomar_json(p["schnappschuss"], s10)
        z = zeile(J, p, aus=set())
        ok(z.startswith(f"{WARN} {NAME}: Sperrfenster: tiktok 08:05 entfällt"), f"F10 Zeit im Fenster ohne Entscheid → ⚠️: {z}")
        atomar_json(p["regeln"], R)
        # G. Kommandozeile als KOPIE an einem anderen Pfad (keine fest verdrahteten Pfade), Exit 0 auch bei ⚠️
        kopie = os.path.join(tmp, "anderswo", "automation")
        os.makedirs(os.path.join(kopie, "data"))
        os.makedirs(os.path.join(tmp, "anderswo", "dropship"))
        shutil.copy(os.path.abspath(__file__), os.path.join(kopie, "metricool_zeiten.py"))
        atomar_json(os.path.join(kopie, "data", "vorlauf_regeln.json"), R)
        atomar_json(os.path.join(tmp, "anderswo", "dropship", "metricool_schnappschuss.json"), gut)
        atomar_json(os.path.join(tmp, "anderswo", "dropship", "_vorlauf_plan.json"), plan)
        env = {k: v for k, v in os.environ.items() if not k.startswith("METRICOOL_ZEITEN_")}
        env.update({"METRICOOL_ZEITEN_JETZT": iso(J), "METRICOOL_ZEITEN_MARKE": os.path.join(tmp, "marke_cli.txt")})
        rc = subprocess.run([sys.executable, os.path.join(kopie, "metricool_zeiten.py"), "--zeile"], capture_output=True, text=True, env=env, timeout=60)
        ok(rc.returncode == 0 and rc.stdout.startswith(f"{WARN} {NAME}: geplante Slots ausserhalb") and rc.stdout.count("\n") == 1,
           f"G1 Kopie --zeile: rc {rc.returncode} {rc.stdout[:120]!r} {rc.stderr[-200:]!r}")
        rc = subprocess.run([sys.executable, os.path.join(kopie, "metricool_zeiten.py"), "--zeiten"], capture_output=True, text=True, env=env, timeout=60)
        try:
            zj = json.loads(rc.stdout)
            ok(zj["quelle"] == "schnappschuss" and zj["raster"]["youtube"] == ["10:05", "16:05"], f"G2 Kopie --zeiten: {zj}")
        except ValueError:
            ok(False, f"G2 Kopie --zeiten kein JSON: {rc.stdout[:100]!r} {rc.stderr[-200:]!r}")
        rc = subprocess.run([sys.executable, os.path.join(kopie, "metricool_zeiten.py"), "--zeile", "--bogus"], capture_output=True, text=True, env=env, timeout=60)
        ok(rc.returncode == 2 and not rc.stdout, f"G3 unbekannter Schalter → Exit 2 ohne Zeile: {rc.returncode} {rc.stdout[:60]!r}")
        atomar_json(os.path.join(tmp, "anderswo", "dropship", "_vorlauf_plan.json"), {"slots": {"kaputt": 5}})
        rc = subprocess.run([sys.executable, os.path.join(kopie, "metricool_zeiten.py"), "--zeile"], capture_output=True, text=True, env=env, timeout=60)
        ok(rc.returncode == 0 and rc.stdout.startswith(f"{WARN} {NAME}: unklar (AttributeError"), f"G7 Absturz → «⚠️ … unklar», Exit 0: {rc.returncode} {rc.stdout[:120]!r}")
        # G6 Prüfer 21.12.: leere METRICOOL_BLOG_ID/_USER_ID = Vorgabe; eine fremde Marke bricht ab (kein Netz: die Prüfung kommt vor dem Abruf)
        alt_env = {k: os.environ.get(k) for k in ("METRICOOL_BLOG_ID", "METRICOOL_USER_ID")}
        try:
            os.environ["METRICOOL_BLOG_ID"], os.environ["METRICOOL_USER_ID"] = "", ""
            ok(marke_nutzer() == (NUTZER_ID, MARKE_ID), f"G6 leere Variablen → Vorgabe: {marke_nutzer()}")
            del os.environ["METRICOOL_BLOG_ID"], os.environ["METRICOOL_USER_ID"]
            ok(marke_nutzer() == (NUTZER_ID, MARKE_ID), "G6 fehlende Variablen → Vorgabe")
            os.environ["METRICOOL_BLOG_ID"] = "6394001"
            try:
                marke_nutzer()
                ok(False, "G6 Köder: fremde Marke 6394001 muss abbrechen")
            except ValueError:
                pass
        finally:
            for k, v in alt_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        rp = runde_parameter(datetime(2026, 12, 21, 18, 0, tzinfo=UTC))
        ok(rp["bestzeit"][0]["fromDate"] == "2026-12-22T00:00:00+01:00" and rp["bestzeit"][0]["toDate"] == "2026-12-28T23:59:59+01:00"
           and [b["socialNetwork"] for b in rp["bestzeit"]] == list(NETZE_KURVE), f"G4 Runde-Parameter Winterzeit: {rp['bestzeit'][0]}")
        ok(rp["analytics"][0]["from"] == "2026-11-21T00:00:00+01:00" and rp["analytics"][0]["to"] == "2026-12-20T23:59:59+01:00"
           and "TKEV07" in rp["analytics"][0]["metrics"] and len(rp["analytics"]) == 6, f"G4 Analytics-Fenster 30 T bis gestern: {rp['analytics'][0]}")
        rs = runde_parameter(datetime(2027, 3, 26, 12, 0, tzinfo=UTC))
        ok(rs["bestzeit"][0]["fromDate"] == "2027-03-27T00:00:00+01:00" and rs["bestzeit"][0]["toDate"] == "2027-04-02T23:59:59+02:00",
           f"G5 Zeitumstellung 28.03.2027 im Fenster: {rs['bestzeit'][0]}")
        # H. Der echte Schnappschuss im Repo (falls vorhanden) besteht alle Wachen zu seinem eigenen Stand — mit den echten Regeln
        echt_s, echt_r = os.path.join(REPO, "dropship", "metricool_schnappschuss.json"), os.path.join(HIER, "data", "vorlauf_regeln.json")
        if os.path.exists(echt_s) and os.path.exists(echt_r):
            try:
                es, er = laden(echt_s), laden(echt_r)
                ok(not form_fehler(es), f"H1 echter Schnappschuss: {form_fehler(es)[:2]}")
                r, q, g = raster_fuer_planung(er, von_iso(es["stand"]), echt_s)
                ok(q == "schnappschuss" and not g, f"H2 echter Schnappschuss: Raster gilt zu seinem Stand ({q} {g[:2]})")
                ok(all(len(r[f]) == len(er["raster"][f]) for f in er["raster"]), "H3 echtes Raster: Zahl der Zeiten je Format = vorlauf_regeln.json")
                ok(er.get("sperrfenster", {}).get("youtube") == [["05:00", "09:05"]], f"H4 Regel «YouTube nie 05:00–09:05» steht in vorlauf_regeln.json: {er.get('sperrfenster')}")
                rf = raster_fuer_planung(er, von_iso(es["stand"]), os.path.join(tmp, "fehlt.json"))[0]
                sf_e = sperrfenster(er)
                im = [f"{f} {z}" for f, zs in rf.items() for z in zs if im_sperrfenster(er["formate"][f]["netze"], minuten(z), sf_e)]
                ok(not im, f"H5 echte Regeln, Schnappschuss fehlt: keine Rasterzeit im Sperrfenster ({im})")
                ra, qa, _ = raster_fuer_planung(er, von_iso(es["stand"]) + timedelta(days=11), echt_s)
                im6 = [f"{f} {z}" for f, zs in ra.items() for z in zs if im_sperrfenster(er["formate"][f]["netze"], minuten(z), sf_e)]
                ok(qa == "rückfall" and ra == rueckfall_erwartet(er, es) and not im6,
                   f"H6 echter Schnappschuss 11 T alt: Rückfall = Raster 18.10., Zeiten im Sperrfenster durch die Entscheid-Zeit ersetzt, keine im Fenster "
                   f"(YouTube {ra.get('youtube')}, Soll {rueckfall_erwartet(er, es).get('youtube')}, im Fenster {im6})")
            except Exception as e:
                ok(False, f"H echter Schnappschuss: {type(e).__name__}: {str(e)[:120]}")
        # J. Prüfer 21.12.2026 (zweite Runde): Sollform des Rückfalls (H6), Aufseher-Zeile (I1) und Variablen-Lint (I2) je mit Köder
        _g2 = copy.deepcopy(gut)
        _g2["raster"]["youtube"] = ["10:05", "17:05"]
        _g2["entscheide"].append({"format": "youtube", "alt": "16:05", "neu": "17:05", "beleg": {}})
        _ra, _qa, _ = raster_fuer_planung(R, J + timedelta(days=11), snap_datei(_g2, "j1.json"))
        ok(_qa == "rückfall" and _ra == rueckfall_erwartet(R, _g2) and _ra["youtube"] == ["10:05", "16:05"] and _ra["youtube"] != _g2["raster"]["youtube"],
           f"J1 zweiter YouTube-Entscheid (16:05 → 17:05): Rückfall = Raster 18.10. mit Entscheid-Zeit, nicht das Schnappschuss-Raster: {_ra.get('youtube')}")
        _g3 = copy.deepcopy(gut)
        del _g3["raster"]["youtube"]
        _ra, _qa, _ = raster_fuer_planung(R, J + timedelta(days=11), snap_datei(_g3, "j2.json"))
        ok(_qa == "rückfall" and _ra == rueckfall_erwartet(R, _g3) and _ra["youtube"] == ["10:05", "16:05"], f"J2 Schnappschuss ohne YouTube-Zeile: Rückfall nimmt die Entscheid-Zeit: {_ra.get('youtube')}")
        _g4 = copy.deepcopy(gut)
        _g4["entscheide"] = [e for e in _g4["entscheide"] if e["format"] != "youtube"]
        ok(rueckfall_erwartet(R, _g4)["youtube"] == ["16:05"] and raster_fuer_planung(R, J + timedelta(days=11), snap_datei(_g4, "j3.json"))[0] == rueckfall_erwartet(R, _g4),
           f"J3 ohne YouTube-Entscheid entfällt die Zeit im Fenster: {rueckfall_erwartet(R, _g4)['youtube']}")
        _gute_z = '{ timeout 90 python3 "$REPO_AUTO/metricool_' + 'zeiten.py" --zeile --auffrischen 2>/dev/null || echo "' + f"{WARN} {NAME}: unklar (Werkzeug fehlt, abgestürzt oder > 90 s)" + '"; }   # Kommentar'
        ok(aufseher_zeile_fehler("x\n" + _gute_z + "\ny") == "", f"J4 gute Aufseher-Zeile abgelehnt: {aufseher_zeile_fehler(_gute_z)}")
        ok(aufseher_zeile_fehler("# " + _gute_z + "\n" + _gute_z) == "", "J4 auskommentierte Zeile zählt nicht")
        for _vor in ('[ -f "$REPO_AUTO/metricool_zeiten.py" ] && ', '[ -r "$REPO_AUTO/metricool_zeiten.py" ] && ', 'test -e "$REPO_AUTO/metricool_zeiten.py" && ',
                     'if [ -s "$REPO_AUTO/metricool_zeiten.py" ]; then ', '[[ -x x ]] && '):
            ok(aufseher_zeile_fehler(_vor + _gute_z) != "", f"J5 Köder: Aufseher-Zeile hinter «{_vor.strip()}» muss auffallen")
        ok(aufseher_zeile_fehler(_gute_z.replace(WARN + " ", "")) != "", "J6 Köder: Ersatzzeile ohne ⚠️ muss auffallen")
        ok(aufseher_zeile_fehler(_gute_z + "\n" + _gute_z) != "" and aufseher_zeile_fehler("nichts") != "", "J7 Köder: zwei Aufrufe oder keiner müssen auffallen")
        _nb, _nu = "METRICOOL_" + "BLOG_ID", "METRICOOL_" + "USER_ID"   # zusammengesetzt, damit diese Datei ihre eigenen Köder nicht findet
        for _txt, _soll in ((f'BLOG = os.environ.get("{_nb}") or "6227837"', False), (f'x = os.getenv("{_nu}") or "4801419"', False),
                            (f'env={{**os.environ, "{_nb}": ""}}', False), (f'os.environ["{_nb}"] = "1"', False),
                            (f'BLOG = os.environ.get("{_nb}", "6227837")', True), (f"x = os.getenv('{_nu}', '4801419')", True),
                            (f'BLOG = os.environ.get("{_nb}")', True), (f'BLOG = os.environ["{_nb}"]', True), (f'if os.environ["{_nb}"] == "":', True),
                            (f'b = (os.environ["{_nb}"] if "{_nb}" in os.environ else "6227837")', True), (f'if "{_nu}" not in os.environ:', True)):
            ok(bool(env_lint(_txt)) is _soll, f"J8 Variablen-Lint Python: «{_txt}» → {'Befund' if _soll else 'in Ordnung'} erwartet, habe {env_lint(_txt)}")
        ok(env_lint(f"const B = process.env.{_nb} ?? '6227837';", py=False) and not env_lint(f"const B = process.env.{_nb} || '6227837';", py=False), "J8 Variablen-Lint JS: ?? ist ein Befund, || nicht")
        _lw = os.path.join(tmp, "lint")
        os.makedirs(os.path.join(_lw, "tools"))
        os.makedirs(os.path.join(_lw, "automation"))
        with open(os.path.join(_lw, "tools", "koeder.py"), "w", encoding="utf-8") as _f:
            _f.write(f'b = (os.environ["{_nb}"] if "{_nb}" in os.environ else "6227837")\n')
        with open(os.path.join(_lw, "automation", "gut.py"), "w", encoding="utf-8") as _f:
            _f.write(f'b = os.environ.get("{_nb}") or "6227837"\n')
        _tb = env_lint_baum([os.path.join(_lw, "automation"), os.path.join(_lw, "tools")])
        ok(len(_tb) == 1 and _tb[0].startswith(os.path.join("tools", "koeder.py")), f"J9 Lint über den Baum: genau der Köder in tools/ ({_tb})")
        ok([os.path.basename(w_) for w_ in lint_wurzeln()] == ["automation", "tools"] and lint_wurzeln()[0] == HIER, f"J9 der Lint durchsucht automation/ und tools/: {lint_wurzeln()}")
        # I. Verdrahtung (Prüfer 21.12.2026)
        ek = os.path.join(HIER, "engine_keepalive.sh")
        if os.path.exists(ek):
            ok(aufseher_zeile_fehler(open(ek, encoding="utf-8").read()) == "",
               f"I1 Aufseher-Zeile: genau ein Aufruf, ohne Bedingung davor (verschwände sonst still), Ersatzzeile mit ⚠️: {aufseher_zeile_fehler(open(ek, encoding='utf-8').read())}")
        treffer = env_lint_baum(lint_wurzeln())
        ok(not treffer, f"I2 leere METRICOOL_BLOG_ID/_USER_ID ergäbe «» statt der Vorgabe (richtig: os.environ.get(…) or Vorgabe), automation/ und tools/: {treffer}")
        st = os.path.join(HIER, "lib", "sperrfenster_test.mjs")
        if os.path.exists(st):   # Poster ohne PUBLISH_AT (Autopilot nach Ablauf der Vorlauf-Drossel) wählt nie eine Zeit im Sperrfenster
            node = shutil.which("node") or "/opt/node22/bin/node"
            try:
                r4 = subprocess.run([node, st], capture_output=True, text=True, timeout=120)
                ok(r4.returncode == 0, f"I4 lib/sperrfenster_test.mjs: {(r4.stdout + r4.stderr)[-300:]!r}")
            except OSError as e:
                ok(False, f"I4 node nicht startbar ({type(e).__name__}) — lib/sperrfenster_test.mjs lief nicht")
        pw = os.path.join(HIER, "metricool_planer_wache.py")
        if os.path.exists(pw):
            r3 = subprocess.run([sys.executable, "-c", "import metricool_planer_wache as W; print(W.USER, W.BLOG)"], cwd=HIER, capture_output=True, text=True,
                                env=dict(os.environ, METRICOOL_BLOG_ID="", METRICOOL_USER_ID=""), timeout=60)
            ok(r3.stdout.split() == [NUTZER_ID, MARKE_ID], f"I3 metricool_planer_wache mit leeren Variablen: {r3.stdout[:60]!r} {r3.stderr[-160:]!r}")
    except Exception as e:
        ok(False, f"Selbsttest abgebrochen: {type(e).__name__}: {str(e)[:200]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"TEST BESTANDEN ({zaehler[0]} Prüfungen)" if not fehler else f"TEST FEHLER ({len(fehler)} von {zaehler[0]}):\n  " + "\n  ".join(fehler))
    return 1 if fehler else 0


# ───────────────────────── Mutationsprobe ─────────────────────────
MUTATIONEN = [   # (Name, Stelle, Ersatz) in metricool_zeiten.py — der Selbsttest der Kopie MUSS rot werden
    ("Altersgrenze 10 T weg", "    if alter > MAX_ALTER_TAGE:\n        return basis, \"rückfall\"", "    if False:\n        return basis, \"rückfall\""),
    ("Stand in der Zukunft erlaubt", "    if alter < -1 / 24:\n", "    if False:\n"),
    ("Formprüfung weg", "    f = form_fehler(snap)\n    if f:\n        return basis", "    f = []\n    if f:\n        return basis"),
    ("Stundenzahl 24 nicht geprüft", "        if not isinstance(w, list) or len(w) != 24:\n", "        if not isinstance(w, list):\n"),
    ("Unsinn-Filter (unbekanntes Netz) weg", "        if fremd:\n", "        if False:\n"),
    ("Marke nicht geprüft", "    if str(s.get(\"marke\")) != MARKE_ID:\n", "    if False:\n"),
    ("Format-Wache weg", "    return \"\" if fmt in regeln[\"raster\"] and fmt in regeln.get(\"formate\", {}) else", "    return \"\" if True else"),
    ("Takt-Wache weg", "    if not isinstance(zeiten, list) or len(zeiten) != soll:\n", "    if not isinstance(zeiten, list):\n"),
    ("Uhrzeit-Wache weg", "    return \"\" if all(isinstance(z, str) and HHMM.match(z) for z in zeiten) else", "    return \"\" if True else"),
    ("Abstands-Wache weg", "    if min(luecken) < ab:\n", "    if False:\n"),
    ("Abstand über Mitternacht nicht geprüft", "    luecken = [b - a for a, b in zip(m, m[1:])] + [m[0] + 1440 - m[-1]]\n", "    luecken = [b - a for a, b in zip(m, m[1:])]\n"),
    ("Sperrfenster im Raster nicht geprüft", "        n = im_sperrfenster(regeln[\"formate\"][fmt][\"netze\"], minuten(z), sf)\n        if n:\n            return f\"{fmt} {z}: im Sperrfenster",
     "        n = None\n        if n:\n            return f\"{fmt} {z}: im Sperrfenster"),
    ("Sperrfenster-Ende eingeschlossen", "            if (a <= m < b) if a <= b else (m >= a or m < b):\n", "            if (a <= m <= b) if a <= b else (m >= a or m <= b):\n"),
    ("Entscheid nicht verlangt", "        if e is None:\n            return f\"{fmt} {z}: kein Entscheid mit Beleg\"", "        if e is None:\n            continue"),
    ("Zuordnung alt ↔ weggefallen nicht geprüft", "    return \"\" if alte == weg else", "    return \"\" if True else"),
    ("Sperrfenster-Ausnahme beim Beleg weg", "im_sperrfenster(netze, minuten(e[\"alt\"]), sperrfenster(regeln)):\n        return \"\"",
     "im_sperrfenster(netze, minuten(e[\"alt\"]), sperrfenster(regeln)) and False:\n        return \"\""),
    ("Beleg ohne Metricool akzeptiert", "        return \"Beleg Metricool fehlt\"", "        return \"\""),
    ("Metricool-Schwelle weg", "        if neu - alt < SCHWELLE_METRICOOL - 1e-9:\n", "        if False:\n"),
    ("Beleg ohne eigene Messung akzeptiert", "        return \"Beleg eigene Messung fehlt\"", "        return \"\""),
    ("Schwelle eigene Messung weg", "        if m_neu < SCHWELLE_EIGEN * m_alt:\n", "        if False:\n"),
    ("Mindest-n weg", "        if min(n_alt, n_neu) < MIN_N:\n", "        if False:\n"),
    ("Rückfall für alle statt je Format", "        if g:\n            gruende += g\n            continue\n", "        if g:\n            return basis, \"rückfall\", g\n"),
    ("Sperrfenster der Slots nicht geprüft", "        n = im_sperrfenster(regeln[\"formate\"][fmt][\"netze\"], m, sf)\n", "        n = None\n"),
    ("Rasterzeit der Slots nicht geprüft", "        if not any(min(abs(m - minuten(z)), 1440 - abs(m - minuten(z))) <= tol for z in zeiten):\n", "        if False:\n"),
    ("vergangene Slots mitgezählt", "        if t <= jetzt_utc:\n            continue\n", "        pass\n"),
    ("Status-Filter der Slots weg", "        if s.get(\"status\") not in AKTIV:\n            continue\n        try:\n            t = von_iso", "        try:\n            t = von_iso"),
    ("Stundenzahl der Antwort nicht geprüft", "        if sorted(stunden) != list(range(24)):\n", "        if False:\n"),
    ("doppelter Wochentag nicht geprüft", "        if wd in k:\n", "        if False:\n"),
    ("Auffrischen ohne Altersgrenze", "    if form_fehler(snap) or alter_tage(snap, jetzt_utc) < AUFFRISCHEN_AB_TAGE:\n", "    if form_fehler(snap):\n"),
    ("Auffrischen ohne 20-h-Marke", "        if (jetzt_utc - letzte).total_seconds() < VERSUCH_ABSTAND_H * 3600:\n", "        if False:\n"),
    ("neue Kurven nicht geprüft", "    f = form_fehler(neu)\n    if f:\n        raise", "    f = []\n    if f:\n        raise"),
    ("fehlender Schnappschuss wird beim Auffrischen angelegt", "    except (OSError, ValueError):\n        return \"\"\n    if form_fehler(snap)",
     "    except (OSError, ValueError):\n        snap = beispiel_schnappschuss(\"2000-01-01T00:00:00Z\")\n    if form_fehler(snap)"),
    ("Ampel ohne Fenster-Warnung", "        warn.append(\"geplante Slots ausserhalb der Fenster: \"", "        info.append(\"geplante Slots ausserhalb der Fenster: \""),
    ("Ampel ohne Rückfall-Warnung", "        warn.append(f\"Rückfall auf Raster 18.10. ({gruende[0]})\")", "        info.append(f\"Rückfall auf Raster 18.10. ({gruende[0]})\")"),
    # Prüfer 21.12.2026
    ("Sperrfenster im Rückfall nicht durchgesetzt", "    raster, n = sperrfenster_ersetzen(regeln, raster, roh)\n", "    n = []\n"),
    ("Zeit im Fenster ohne Entscheid bleibt stehen", "            neu[i] = ersatz\n", "            neu[i] = ersatz or z\n"),
    ("Entscheid-Zeit im Sperrfenster akzeptiert", "                if im_sperrfenster(netze, minuten(k), sf) or w_abstand(fmt, [k if j == i else x for j, x in enumerate(neu)], regeln, snap):\n",
     "                if w_abstand(fmt, [k if j == i else x for j, x in enumerate(neu)], regeln, snap):\n"),
    ("Entscheid-Zeit ohne Abstandsprüfung", " or w_abstand(fmt, [k if j == i else x for j, x in enumerate(neu)], regeln, snap):\n", ":\n"),
    ("Entscheid einer anderen Zeit akzeptiert", "e.get(\"alt\") != z or ", ""),
    ("Entscheid eines anderen Formats akzeptiert", "e.get(\"format\") != fmt or ", ""),
    ("Entscheid-Zeit ohne HH:MM-Prüfung", " or not (isinstance(k, str) and HHMM.match(k)):\n", ":\n"),
    ("Sperrfenster-Wegfall nur als Info", "            (warn if art == \"entfällt\" else info).append(f\"Sperrfenster: {text}\")", "            info.append(f\"Sperrfenster: {text}\")"),
    ("Plan unklar verschwiegen", "    if plan_unklar:\n        return f\"{WARN} {NAME}: unklar ({plan_unklar}) · \"", "    if False:\n        return f\"{WARN} {NAME}: unklar ({plan_unklar}) · \""),
    ("Plan ohne slots gilt als gültig", "        if not isinstance(plan.get(\"slots\"), dict):\n", "        if False:\n"),
    ("Format-Rückfall nur als Info", "        warn.append(f\"{len(gruende)} Format(e) zurück auf 18.10. ({gruende[0]})\")", "        info.append(f\"{len(gruende)} Format(e) zurück auf 18.10. ({gruende[0]})\")"),
    ("Auffrisch-Fehler nur als Info", "        (warn if \"gescheitert\" in notiz else info).append(notiz)", "        info.append(notiz)"),
    ("Regeln unklar ohne ⚠️", "        return f\"{WARN} {NAME}: unklar (vorlauf_regeln.json nicht lesbar", "        return f\"{NAME}: unklar (vorlauf_regeln.json nicht lesbar"),
    ("Absturz-Zeile ohne ⚠️", "            print(f\"{WARN} {NAME}: unklar ({type(e).__name__}", "            print(f\"{NAME}: unklar ({type(e).__name__}"),
    ("fremde Marke beim REST-Abruf erlaubt", "    if blog != MARKE_ID:\n        raise ValueError(", "    if False:\n        raise ValueError("),
    ("leere Umgebungsvariable gilt als Marke", "    blog = os.environ.get(\"METRICOOL_BLOG_ID\") or MARKE_ID\n", "    blog = os.environ.get(\"METRICOOL_BLOG_ID\", MARKE_ID)\n"),
    # Prüfer 21.12.2026, zweite Runde
    ("Aufseher-Zeile hinter einer Bedingung erlaubt", "    if not re.match(r\"\\s*\\{\\s*timeout\\s+\\d+\\s+python3\\s\", zl[0]):\n", "    if zl[0].lstrip().startswith(\"[ -f\"):\n"),
    ("Aufseher-Ersatzzeile ohne ⚠️ erlaubt", "        return \"Ersatzzeile mit ⚠️ fehlt\"", "        return \"\""),
    ("Aufseher-Zeile: Zahl der Aufrufe nicht geprüft", "    if len(zl) != 1:\n        return f\"{len(zl)} Aufrufe statt genau einem\"", "    if len(zl) < 1:\n        return f\"{len(zl)} Aufrufe statt genau einem\""),
    ("Lint: «in os.environ» nicht geprüft", "    (\"Abfrage «in os.environ»\", re.compile(_ENV_NAME + r\"\\s+(?:not\\s+)?in\\s+(?:os\\.)?environ\")),\n", ""),
    ("Lint: direkter Zugriff nicht geprüft", "    (\"direkter Zugriff environ[…]\", re.compile(r\"environ\\[\\s*\" + _ENV_NAME + r\"\\s*\\](?!\\s*=(?!=))\")),\n", ""),
    ("Lint: Lesen ohne «or» nicht geprüft", "    (\"Lesen ohne «or Vorgabe»\", re.compile(r\"(?:environ\\.get|getenv)\\(\\s*\" + _ENV_NAME + r\"\\s*\\)(?!\\s*or\\b)\")),\n", ""),
    ("Lint ohne tools/", "    return [HIER, os.path.join(REPO, \"tools\")]", "    return [HIER]"),
    ("Rückfall-Soll ohne Entscheid-Zeit", "            if k:\n                neu.append(k)\n        out[fmt] = neu\n", "        out[fmt] = neu\n"),
]
MUTATIONEN_VORLAUF = [   # (Name, Stelle, Ersatz) in social_vorlauf.py — dessen Selbsttest MUSS rot werden
    ("Tageskappe weg", "if len(vorhanden) >= len(zeiten) or _belegt(vorhanden, hhmm, zeiten):", "if _belegt(vorhanden, hhmm, zeiten):"),
    ("Belegt-Zuordnung weg (nur Kappe)", "if len(vorhanden) >= len(zeiten) or _belegt(vorhanden, hhmm, zeiten):", "if len(vorhanden) >= len(zeiten):"),
    ("Rasterwahl ignoriert den Schnappschuss", "    if MZ is None:\n        return _sperrfrei(regeln, regeln[\"raster\"])", "    if True:\n        return _sperrfrei(regeln, regeln[\"raster\"])"),
    ("Rasterwahl ohne Rückfall bei Fehler", "    except Exception:\n        return _sperrfrei(regeln, regeln[\"raster\"])  # Rückfall",
     "    except ZeroDivisionError:\n        return _sperrfrei(regeln, regeln[\"raster\"])  # Rückfall"),
    # Prüfer 21.12.2026
    ("Sperrfenster beim Anlegen nicht geprüft", "                    if _sperr_netz(regeln, fmt, t.astimezone(TZ).hour * 60 + t.astimezone(TZ).minute):\n", "                    if False:\n"),
    ("Rückfall ohne Sperrfenster-Filter", "    return {fmt: [z for z in zeiten if not _sperr_netz(regeln, fmt, int(z[:2]) * 60 + int(z[3:]))] for fmt, zeiten in raster.items()}",
     "    return {fmt: list(zeiten) for fmt, zeiten in raster.items()}"),
    ("Tageskappe nach Termin statt Rasterplatz", "lb = von_iso(x.get(\"basis_utc\") or x[\"termin_utc\"]).astimezone(TZ)", "lb = von_iso(x[\"termin_utc\"]).astimezone(TZ)"),
    ("Tageskappe zählt neue Slots des Laufs nicht mit", "                je_tag.setdefault((fmt, tag), []).append(h * 60 + m)\n", "                pass\n"),
    ("Selbsttest nicht hermetisch", "    ZEITEN_PFAD = os.path.join(_zeiten_tmp, \"kein_schnappschuss.json\")", "    ZEITEN_PFAD = None"),
    # Prüfer 21.12.2026, zweite Runde: wieder geöffnete Slots im Sperrfenster (Fall 25) und Fensterkanten
    ("offene Slots im Sperrfenster werden nicht umgesetzt", "    umgesetzt, ohne_platz = fenster_umsetzen(regeln, jetzt(), planer, plan, nur)", "    umgesetzt, ohne_platz = [], []"),
    ("offener Slot im Sperrfenster gilt als bedienbar", "            and not _slot_sperre(regeln, s)]", "            ]"),
    ("Poster startet mit Termin im Sperrfenster", "    if _slot_sperre(regeln, slot):\n        return 3,", "    if False:\n        return 3,"),
    ("Umsetzen: Ziel im Sperrfenster erlaubt", "                        continue   # auch das Ziel des Umsetzens liegt nie im Sperrfenster", "                        pass"),
    ("Umsetzen ohne Tageskappe", "        if len(vorhanden) < len(zeiten):   # Tageskappe", "        if True:   # Tageskappe"),
    ("Umsetzen ignoriert Planer-Konflikt", "                    if konflikt(t, fmt, regeln, planer) is None and all(abs((t - x).total_seconds()) >= 60 * ab for x in gesetzt):",
     "                    if all(abs((t - x).total_seconds()) >= 60 * ab for x in gesetzt):"),
    ("Umsetzen ohne Abstand zu eigenen Slots", "                    if konflikt(t, fmt, regeln, planer) is None and all(abs((t - x).total_seconds()) >= 60 * ab for x in gesetzt):",
     "                    if konflikt(t, fmt, regeln, planer) is None:"),
    ("Umsetzen fasst gefüllte Slots an", "        if s.get(\"status\") not in OFFEN_STATUS or (nur and s.get(\"format\") not in nur):\n            continue\n        netz = _slot_sperre(regeln, s)",
     "        if (nur and s.get(\"format\") not in nur):\n            continue\n        netz = _slot_sperre(regeln, s)"),
    ("Umsetzen ohne Adoption des früheren Versuchs", "            if da:\n                s[\"status\"] = \"geplant\"; s[\"mc_ids\"] = [p[\"id\"] for p in da]; s[\"grund\"] = \"adoptiert vor dem Umsetzen",
     "            if False:\n                s[\"status\"] = \"geplant\"; s[\"mc_ids\"] = [p[\"id\"] for p in da]; s[\"grund\"] = \"adoptiert vor dem Umsetzen"),
    ("Vorlauf-Fenster geschlossen [von, bis] (09:05 gesperrt)", "            if (a <= lokal_min < b) if a <= b else (lokal_min >= a or lokal_min < b):\n",
     "            if (a <= lokal_min <= b) if a <= b else (lokal_min >= a or lokal_min < b):\n"),
    ("Vorlauf-Fenster über Mitternacht nie gesperrt", "            if (a <= lokal_min < b) if a <= b else (lokal_min >= a or lokal_min < b):\n",
     "            if (a <= lokal_min < b) if a <= b else False:\n"),
]


def mutation():
    """Je Mutante eine Kopie an einem anderen Pfad; ihr Selbsttest muss rot werden. Gegenprobe: die unveränderte Kopie muss grün sein (sonst fängt
    eine kaputte Kopie jede Mutante «gratis»)."""
    tmp = tempfile.mkdtemp(prefix="mz_mut_")
    ungefangen, kaputt = [], []
    try:
        quelle = open(os.path.abspath(__file__), encoding="utf-8").read()

        def lauf(code, name_datei="metricool_zeiten.py", vorlauf=None):
            d = tempfile.mkdtemp(dir=tmp)
            auto = os.path.join(d, "automation")
            os.makedirs(os.path.join(auto, "data"))
            os.makedirs(os.path.join(d, "dropship"))
            with open(os.path.join(auto, "metricool_zeiten.py"), "w", encoding="utf-8") as f:
                f.write(code)
            if vorlauf is None:
                ziel = [sys.executable, os.path.join(auto, "metricool_zeiten.py"), "--selbsttest"]
            else:
                for m in ("metricool_planer_wache.py", "social_formate.py"):
                    shutil.copy(os.path.join(HIER, m), os.path.join(auto, m))
                shutil.copy(os.path.join(HIER, "data", "vorlauf_regeln.json"), os.path.join(auto, "data", "vorlauf_regeln.json"))
                echt = os.path.join(REPO, "dropship", "metricool_schnappschuss.json")   # Prüfer 21.12.: sonst fiele «Selbsttest nicht hermetisch» in der Kopie nie auf
                if os.path.exists(echt):
                    shutil.copy(echt, os.path.join(d, "dropship", "metricool_schnappschuss.json"))
                with open(os.path.join(auto, "social_vorlauf.py"), "w", encoding="utf-8") as f:
                    f.write(vorlauf)
                ziel = [sys.executable, os.path.join(auto, "social_vorlauf.py"), "--selbsttest"]
            env = {k: v for k, v in os.environ.items() if k not in ("SCHARF",) and not k.startswith("METRICOOL_ZEITEN_")}
            r = subprocess.run(ziel, capture_output=True, text=True, env=env, timeout=300, cwd=d)
            return r.returncode, (r.stdout + r.stderr)[-400:]
        rc, aus = lauf(quelle)
        if rc != 0:
            print(f"GEGENPROBE ROT: unveränderte Kopie besteht ihren Selbsttest nicht — {aus[-300:]}")
            return 1
        vorlauf_q = open(os.path.join(HIER, "social_vorlauf.py"), encoding="utf-8").read()
        rc, aus = lauf(quelle, vorlauf=vorlauf_q)
        if rc != 0:
            print(f"GEGENPROBE ROT: unveränderte Kopie von social_vorlauf.py besteht ihren Selbsttest nicht — {aus[-300:]}")
            return 1
        for name, stelle, ersatz in MUTATIONEN + [("social_vorlauf: " + n, s, e) for n, s, e in MUTATIONEN_VORLAUF]:
            ziel_q = vorlauf_q if name.startswith("social_vorlauf: ") else quelle
            if ziel_q.count(stelle) != 1:
                kaputt.append(f"{name} (Stelle {ziel_q.count(stelle)}× gefunden)")
                continue
            mutiert = ziel_q.replace(stelle, ersatz)
            rc, aus = lauf(quelle, vorlauf=mutiert) if name.startswith("social_vorlauf: ") else lauf(mutiert)
            gefangen = rc != 0
            print(("  gefangen    " if gefangen else "  UNGEFANGEN  ") + name)
            if not gefangen:
                ungefangen.append(name)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    n = len(MUTATIONEN) + len(MUTATIONEN_VORLAUF)
    print(f"MUTATIONEN: {n - len(ungefangen) - len(kaputt)}/{n} gefangen" + (f" — UNGEFANGEN: {'; '.join(ungefangen)}" if ungefangen else "")
          + (f" — STELLE FEHLT: {'; '.join(kaputt)}" if kaputt else ""))
    return 1 if (ungefangen or kaputt) else 0


# ───────────────────────── Einstieg ─────────────────────────
MODI = ("--zeile", "--zeiten", "--soll-ist", "--einlesen", "--holen", "--runde-parameter", "--selbsttest", "--mutation")


def main(argv):
    args = list(argv)
    ordner = None
    if "--einlesen" in args:
        i = args.index("--einlesen")
        if i + 1 >= len(args) or args[i + 1].startswith("-"):
            print("metricool_zeiten: --einlesen braucht einen Ordner — nichts gelaufen", file=sys.stderr)
            return 2
        ordner = args.pop(i + 1)
    modi = [a for a in args if a in MODI]
    rest = [a for a in args if a not in MODI and a not in ("--auffrischen", "-h", "--help")]
    if rest or len(modi) > 1 or ("--auffrischen" in args and modi != ["--zeile"]):
        print(f"metricool_zeiten: unbekannter oder unpassender Schalter {rest or args} — nichts gelaufen (Modi: {' '.join(MODI)})", file=sys.stderr)
        return 2
    if not modi or "-h" in args or "--help" in args:
        print(__doc__)
        return 0
    m = modi[0]
    if m == "--selbsttest":
        return selbsttest()
    if m == "--mutation":
        return mutation()
    p, j = pfade(), jetzt()
    if m == "--runde-parameter":
        print(json.dumps(runde_parameter(j), ensure_ascii=False, indent=1))
        return 0
    if m == "--zeile":
        try:
            print(zeile(j, p, auffrischen="--auffrischen" in args))
        except Exception as e:
            print(f"{WARN} {NAME}: unklar ({type(e).__name__}: {str(e)[:100]})")
        return 0
    regeln = laden(p["regeln"])
    if m == "--zeiten":
        sfn = []
        r, q, g = raster_fuer_planung(regeln, j, p["schnappschuss"], sfn)
        print(json.dumps({"quelle": q, "gruende": g, "raster": r, "sperrfenster": [x[2] for x in sfn]}, ensure_ascii=False))
        return 0
    if m == "--soll-ist":
        r, q, g = raster_fuer_planung(regeln, j, p["schnappschuss"])
        snap = laden(p["schnappschuss"])
        try:
            plan = laden(p["plan"])
        except (OSError, ValueError):
            plan = {"slots": {}}
        print(f"Raster: {q}" + (f" — {'; '.join(g)}" if g else "") + f" · Schnappschuss {snap.get('stand')} · Plan {len(plan.get('slots') or {})} Slots\n")
        print(soll_ist_markdown(soll_ist(snap, regeln, r, plan, j, formate_aus())))
        for h in entscheid_hinweise(snap, regeln):
            print(f"\nℹ️ {h}")
        return 0
    if m == "--einlesen":
        neu, an = einlesen(ordner, p, j)
    else:
        neu, an = holen_und_schreiben(p, j), []
    r, q, g = raster_fuer_planung(regeln, j, p["schnappschuss"])
    print(f"Schnappschuss geschrieben: Stand {neu['stand']} · Quelle {neu['quelle']}" + (f" · Analytics {', '.join(an)}" if an else "")
          + f" · Raster {q}" + (f" — {'; '.join(g)}" if g else ""))
    for h in entscheid_hinweise(neu, regeln):
        print(f"ℹ️ {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
