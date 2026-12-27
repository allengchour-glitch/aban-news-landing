#!/usr/bin/env python3
"""social_vorlauf.py — plant die Metricool-Beiträge 7 Tage voraus (Betreiber 18.10.2026: «pushe metricool 7 tage voraus bis sonntag
22.00 uhr … sichtbarkeit erweitern auf maximum»).

WARUM EIN TREIBER STATT NEUER POSTER: Jeder bestehende Poster (`metricool_tiktok_post.mjs`, `social-autopost-meta.mjs`, `ig_karussell_post.mjs`,
`story-autopost-meta.mjs`, `metricool_pinterest_pin.mjs`) trägt ALLE Wachen selbst (Lock, Ledger, Produkt ACTIVE, Preis, Jury, Meisterwerk-Tor,
Familie, Pause, Model-Markierung). Der Treiber wählt deshalb KEINEN Inhalt: Er legt Slots fest und startet je Slot den passenden Poster als
Unterprozess mit `PUBLISH_AT=<ISO-UTC>` (siehe `automation/lib/publish_at.mjs`). Quittung ist der PLANER, nicht der Exit-Code: Metricool wird
nach dem Lauf gelesen, der neue Eintrag (Netz + Termin) wandert mit id in `dropship/_vorlauf_plan.json`.

Modi (ohne SCHARF=1 nur Trockenlauf — zeigt Slots und Befehle, plant nichts, schreibt nichts):
  --plan [--max-min 35] [--format tiktok,pin] [--max-slots N]   Slots füllen (chronologisch, neustartfest, höchstens max-min Minuten)
  --pruefen                                      geplante Posts gegen Shop/Medium/Pause/Stopp/Doppelbelegung (gleiche Produkt-ID in zwei Slots) prüfen, Befund → DELETE (nur mit SCHARF=1); vermerkt `pruefer_stand` im Plan
  --notbremse                                    ALLE zukünftigen Vorlauf-Posts löschen (nur mit SCHARF=1)
  --liste                                        Plan je Tag und Format
  --zeile                                        eine Zeile «VORLAUF: …» für die Keepalive-Ampel
  --selbsttest                                   Slots, Sommerzeit, Konflikte, Preisregel, Adoption — Exit 1 bei Fehler
Unbekannter Schalter, fehlender/falscher Wert oder Aufruf ohne Modus → Meldung auf stderr und Exit 2, OHNE etwas zu starten (19.10.: ein Tippfehler im
Autopilot-Aufruf, z. B. `--pruefe`, wäre sonst als Erfolg gewertet worden und der Prüfer nie gelaufen). Ohne Argument oder mit -h/--help: diese Doku, Exit 0.

Dateien: automation/data/vorlauf_regeln.json (Raster, Abstände) · dropship/_vorlauf_plan.json (Plan, wird vom Auto-Committer gesichert) ·
dropship/_vorlauf_log.tsv (Protokoll) · dropship/_vorlauf_drossel.tsv («Marke<TAB>bis-ISO»: der Autopilot (`faellig()`) postet ein Format
nicht selbst, solange der Planer es bis dahin abdeckt; fehlende/abgelaufene Datei = altes Verhalten, fail-open).

Sicherheitsregeln: Stopp-Datei dropship/_SOCIAL_STOPP → nichts planen, zukünftige Vorlauf-Posts löschen. Fremd angelegte Planer-Einträge
(ChatGPT, Autopilot) werden NIE angefasst, nur als Abstands-Hindernis gezählt. Nie ein Post ohne Planer-Quittung als «geplant» führen.
Zeitumstellung: Zürich 25.10.2026 03:00 → 02:00 — Slots in der doppelten Stunde fallen weg (`mehrdeutig()`).
"""
from collections import Counter
import copy, csv, fcntl, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import metricool_planer_wache as W  # noqa: E402  (holen, termin, netze, handle, token — nur lesend)
from social_tor import social_tor  # noqa: E402
import social_formate as SF  # noqa: E402  (01.12.2026: Formate, die der Betreiber abgeschaltet hat — dropship/_social_formate_aus.txt)
try:   # 21.12.2026: Uhrzeiten für NEUE Slots aus dem Metricool-Schnappschuss (automation/metricool_zeiten.py, dropship/METRICOOL-AUTOMATIK-2112.md)
    import metricool_zeiten as MZ  # noqa: E402
except Exception:   # Modul fehlt oder ist kaputt → Raster aus vorlauf_regeln.json wie bis zum 21.12.
    MZ = None
ZEITEN_PFAD = None   # None = dropship/metricool_schnappschuss.json; der Selbsttest lenkt ihn auf eine Wegwerf-Datei

TZ = ZoneInfo("Europe/Zurich")
UTC = timezone.utc
REGELN = os.path.join(HIER, "data", "vorlauf_regeln.json")
PLAN = os.path.join(REPO, "dropship", "_vorlauf_plan.json")
LOG = os.path.join(REPO, "dropship", "_vorlauf_log.tsv")
DROSSEL = os.path.join(REPO, "dropship", "_vorlauf_drossel.tsv")
HALT = os.path.join(REPO, "dropship", "_vorlauf_halt.txt")   # Notbremse des Treibers: solange die Datei steht, plant er nichts (löschen = weiter)
PRODUKTE = os.path.join(REPO, "dropship", "_posted_produkte.txt")
SPERRE_PRUEFER = "/tmp/social_vorlauf_pruefer.lock"
PLAN_SPERRE = "/tmp/social_vorlauf_plan.lock"   # kurz, nur um «lesen → zusammenführen → schreiben» der Plan-Datei
TT_MODUS = os.path.join(REPO, "dropship", "_tt_trend_modus.txt")   # TikTok-Trendton: aus | halt (Pilot läuft, TikTok-Slots warten) | an
STOPP = os.path.join(REPO, "dropship", "_SOCIAL_STOPP")
PAUSE = os.path.join(REPO, "dropship", "_social_pause.txt")
SPERRE = "/tmp/social_vorlauf.lock"
NODE = "/opt/node22/bin/node"
SCHARF = os.environ.get("SCHARF") == "1"
BASE = "https://app.metricool.com/api"
USER, BLOG = W.USER, W.BLOG

POSTER = {   # Format → (Befehl, Zusatz-Umgebung, Vorlauf-Schritte vor dem Poster)
    "tiktok":    ([NODE, "automation/metricool_tiktok_post.mjs"], {"NETZ": "tiktok", "DIREKTLINK_TEXT": "1"}),
    "youtube":   ([NODE, "automation/metricool_tiktok_post.mjs"], {"NETZ": "youtube", "DIREKTLINK_TEXT": "1"}),
    "reel_igfb": ([NODE, "automation/metricool_tiktok_post.mjs"], {"NETZ": "instagram"}),
    "bild":      ([NODE, "automation/social-autopost-meta.mjs"], {"WEG": "metricool", "MAX_PER_RUN": "1"}),   # Threads-Zwilling plant der Poster selbst (normalisierte Bildadresse, Kappe 1/Tag); threads_zwillinge.py war ein Einmal-Werkzeug
    "karussell": ([NODE, "automation/ig_karussell_post.mjs"], {"WEG": "metricool"}),
    "story":     ([NODE, "automation/story-autopost-meta.mjs"], {"WEG": "metricool", "MAX_PER_RUN": "1"}),
    "pin":       ([NODE, "automation/metricool_pinterest_pin.mjs"], {}),
}
LEER_MUSTER = re.compile(r"nichts faellig|nichts fällig|kein ready|kein pin-kandidat|kein bild mit status=ready|keine .*ready|nichts zu tun|kein postbares|stopp gesetzt", re.I)
FEED_ARTEN = {"post", "reel"}
UEBERSPRUNGEN = re.compile(r"ware schon beworben|posted-dup|jury-skip|preis-skip|montage-preis-skip|kein post —|kein post -", re.I)   # Poster hat bewusst nichts angelegt (kein unsicherer Ausgang)
SPERR_MUSTER = re.compile(r"lock aktiv|anderer poster", re.I)   # vorübergehend: kein Versuch verbraucht, nicht wiederholen
# 19.10.2026 (Spähtrupp wf_62fc1cba, GEMESSEN): (a) offene Slots wurden nur nach Uhrzeit bedient — bei knappem Reel-Vorrat bekam der früheste Slot das Reel,
# egal ob TikTok (Median 275 Aufrufe) oder Instagram-Reel (33): die zwei leeren Slots bis 25.10. waren beide TikTok. (b) «Nichts fällig» (Vorrat leer) verbrannte
# Versuche: 10 Läufe in 2,5 h → Slot «leer» → 20 h Sperre nach Uhr statt nach Vorrat; das um 04:24 fertige Bild-Reel ging an einen späteren Slot, weil der frühere
# 15 Minuten vorher «leer» geworden war.
FORMAT_RANG = {"tiktok": 0, "youtube": 1, "reel_igfb": 2}   # Wert je Format (social/_lernen.json Median-Aufrufe: 275 / 175 / 33); alles andere zuletzt
# 19.10.2026 (Strang E, GEMESSEN am Planer-Abzug 17:5x UTC): (a) 12 von 110 geplanten Slots konnte der Prüfer nie auf Kaufbarkeit prüfen — alle 7 Karussell-Slots
# (der Poster-Ledger kennt nur «windschutzjacke», der Shop-Handle heisst «windschutzjacke-623700»: produktKey schneidet die Zahl ab) und 5 Stories (kein Link im Text);
# die Zeile meldete nur 6. Der Produkt-Handle steht aber im Medienname (Ordner <handle>/01.jpg bzw. story_<handle>.jpg). (b) Zwei Waren standen in zwei Slots
# (Freizeitjacke: TikTok gesendet 19.10. + Pin 24.10.; Windschutzjacke: Pin 21.10. + Karussell 24.10.), weil Pins vor dem Ledger-Fix vom 19.10. keine Produkt-Zeile
# schrieben und Zeichenketten-Vergleiche «…-623700» ≠ «…» nie treffen. Der Prüfer vergleicht deshalb die echte Shopify-Produkt-ID.
WERT_FORMAT = {"tiktok": 6, "youtube": 5, "reel_igfb": 4, "karussell": 3, "bild": 2, "pin": 1}   # bei Doppelbelegung bleibt der Slot mit dem höchsten Wert (Reel-Rang wie FORMAT_RANG; Pin = billigster Verlust); Stories sind eigene Fläche und zählen nicht
PRUEFER_WARN_H = 5   # ohne vermerkten Prüferlauf (Soll: alle 2 h, in Füllphasen bis ~3 h) meldet die Zeile ⚠️
LINK_PRODUKT = re.compile(r"luxestyle\.ch/products/([a-z0-9][a-z0-9\-]*)", re.I)
HANDLE_FORM = re.compile(r"[a-z0-9][a-z0-9\-]*")
KOPF_EIGEN = ("slots", "_basis", "_basis_kopf", "stand")   # Plan-Schlüssel, die plan_speichern NICHT als «Kopf-Schlüssel» zusammenführt (Slots je Slot, stand setzt es selbst)
_FEHLT = object()   # «Schlüssel nicht vorhanden» (unterscheidet sich von None/leer)
MODI = ("--selbsttest", "--liste", "--zeile", "--pruefen", "--notbremse", "--plan")
OPTIONEN = {"--max-min": "ganze Zahl", "--format": "Formatliste, z. B. tiktok,pin", "--max-slots": "ganze Zahl"}


NAH_H = 48   # 16.12.2026: Slots in den nächsten 48 h vor allen späteren (s. offene_sortieren)


def offene_sortieren(paare, plan, jetzt_utc=None):
    """[(termin, name)] → zuerst die wertvollsten Reel-Formate, innerhalb eines Formats nach Termin. Übrige Formate konkurrieren nicht um Reels.
    16.12.2026 (gemessen): Mit knappem Video-Vorrat ging JEDES neue Reel an TikTok (Rang 0) — auch an einen TikTok-Slot in 6 Tagen —, während
    YouTube/Instagram/Facebook in den nächsten 48 h 0 Planbelege hatten (Planer 17.–23.12.: TikTok 18 geplant, YouTube 0, IG-Reel 0).
    Mit `jetzt_utc`: Slots bis NAH_H Stunden voraus kommen vor allen späteren; innerhalb der beiden Fenster gilt der Kanalwert wie bisher."""
    def fenster(t):
        return 0 if jetzt_utc is not None and t <= jetzt_utc + timedelta(hours=NAH_H) else 1
    return sorted(paare, key=lambda x: (fenster(x[0]), FORMAT_RANG.get(plan["slots"][x[1]]["format"], 3), x[0]))


def leerlauf_zaehlt(tail):
    """Ein «Nichts fällig» ohne Urteil (Vorrat leer) ist KEIN Fehlversuch. Zählt nur, wenn der Poster Kandidaten geprüft und abgelehnt hat
    (jury-skip, preis-skip, …): die kosten Jury-Aufrufe und dürfen den Slot nach versuche_gesamt auf «leer» setzen."""
    return bool(UEBERSPRUNGEN.search(tail))


KARUSSELL_CSV = os.path.join(REPO, "social", "ig_karussell.csv")


def vorrat_da(fmt, csv_pfad=None):
    """19.10.2026 (Prüfung VORLAUF-1): Ein «leerer» Slot wartete stur 20 h nach Uhr, auch wenn der Vorrat seines Formats inzwischen wieder da war
    (Karussell-Vorrat-Block im Aufseher baut ready-Sets nach). Messbar ist nur das Karussell: ≥ 1 Zeile mit status «ready» in social/ig_karussell.csv.
    Andere Formate → False (bleiben bei der 20-h-Regel)."""
    if fmt != "karussell":
        return False
    try:
        with open(csv_pfad or KARUSSELL_CSV, encoding="utf-8", newline="") as f:
            return any((r.get("status") or "").strip() == "ready" for r in csv.DictReader(f))
    except OSError:
        return False


# ───────────────────────── Grundlagen ─────────────────────────
def jetzt():
    return datetime.now(UTC)


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def von_iso(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)


def regeln_laden(pfad=REGELN):
    return json.load(open(pfad, encoding="utf-8"))


def atomar(pfad, text):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(pfad))
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, pfad)


class PlanDefekt(Exception):
    pass


def _git_plan(rev):
    r = subprocess.run(["git", "show", f"{rev}:dropship/_vorlauf_plan.json"], cwd=REPO, capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        return None
    try:
        d = json.loads(r.stdout)
        return d if isinstance(d.get("slots"), dict) else None
    except ValueError:
        return None


def _basis_merken(d):
    """Stand beim Laden festhalten, gegen den plan_speichern entscheidet «hat DIESER Prozess es geändert?»: je Slot (`_basis`) und für die Kopf-Schlüssel
    des Plans (`_basis_kopf`: pruefer_stand, pruefer_ohne_urteil, pruefer_sperre, pruefer_shop_blind, abgleich_sperre …)."""
    d["_basis"] = copy.deepcopy(d.get("slots", {}))
    d["_basis_kopf"] = {k: copy.deepcopy(v) for k, v in d.items() if k not in KOPF_EIGEN}
    return d


def plan_laden(pfad=PLAN):
    """Fehlende Datei = leerer Plan. Defekte Datei (Merge-Marker, halber Schreibvorgang, Snapshot-Rücklauf) NIE still als leer behandeln:
    Prüfung 18.10. — ein leerer Plan erzeugt alle Slots neu und damit Doppelposts neben den vorhandenen. Erst die Datei sichern,
    dann den letzten gültigen Stand aus git holen; gelingt das nicht → Abbruch (PlanDefekt)."""
    if not os.path.exists(pfad):
        return _basis_merken({"version": 1, "slots": {}})
    try:
        return _basis_merken(json.load(open(pfad, encoding="utf-8")))
    except (OSError, ValueError):
        pass
    try:
        shutil.copy(pfad, pfad + ".defekt")
    except OSError:
        pass
    for rev in ("HEAD", "origin/claude/luxestyle-status-tztnn1"):
        d = _git_plan(rev)
        if d is not None:
            print(f"⚠️ Plan-Datei defekt → Stand aus git {rev} wiederhergestellt ({len(d['slots'])} Slots; Kopie: _vorlauf_plan.json.defekt)")
            if SCHARF:
                atomar(pfad, json.dumps(d, ensure_ascii=False, indent=1))
            return _basis_merken(d)
    raise PlanDefekt("dropship/_vorlauf_plan.json ist defekt und nicht aus git herstellbar")


def plan_speichern(plan, pfad=PLAN):
    """Schreibt den Plan — aber ZUSAMMENGEFÜHRT: Prüfer/Notbremse (eigene Sperre) und der Plan-Lauf halten je eine Kopie im Speicher; wer seine
    Kopie über die Datei schrieb, löschte die Änderungen des anderen (Lost-Update, Prüfung 18.10.). Je Slot gilt: hat DIESER Prozess ihn gegenüber
    dem Stand beim Laden (`_basis`) geändert → unser Stand, sonst der aktuelle Stand der Datei. Dasselbe gilt für die Kopf-Schlüssel des Plans
    (`_basis_kopf`; 19.10. Strang E: `pruefer_stand`/`pruefer_ohne_urteil` gingen verloren, wenn ein Plan-Lauf mit älterer Kopie danach speicherte —
    die Zeile meldete dann fälschlich «PRÜFER: noch kein Lauf vermerkt»). Auch ein vom Prüfer GELÖSCHTER Schlüssel (`pruefer_sperre`) bleibt gelöscht."""
    if not SCHARF and pfad == PLAN:
        return   # Trockenlauf schreibt nichts
    with open(PLAN_SPERRE, "w") as sperre:
        fcntl.flock(sperre, fcntl.LOCK_EX)
        try:
            platte_roh = json.load(open(pfad, encoding="utf-8"))
        except (OSError, ValueError):
            platte_roh = {}
        if not isinstance(platte_roh, dict):
            platte_roh = {}
        platte = platte_roh.get("slots", {})
        basis = plan.get("_basis", {})
        zusammen = {}
        for name in set(plan["slots"]) | set(platte):
            unser, ihr, alt = plan["slots"].get(name), platte.get(name), basis.get(name)
            if unser is None:
                zusammen[name] = ihr
            elif ihr is None or unser != alt:
                zusammen[name] = unser
            else:
                zusammen[name] = ihr
        kopf_basis = plan.get("_basis_kopf", {})
        for k in set(plan) | set(platte_roh):
            if k in KOPF_EIGEN:
                continue
            unser, ihr, alt = plan.get(k, _FEHLT), platte_roh.get(k, _FEHLT), kopf_basis.get(k, _FEHLT)
            wert = unser if unser != alt else ihr   # von uns gesetzt/geändert/gelöscht → unser Stand, sonst der aktuelle der Datei (auch ein Schlüssel, den erst ein anderer Prozess anlegte)
            if wert is _FEHLT:
                plan.pop(k, None)
            else:
                plan[k] = wert
        plan["slots"] = zusammen
        plan["stand"] = iso(jetzt())
        roh = {k: v for k, v in plan.items() if k not in ("_basis", "_basis_kopf")}
        atomar(pfad, json.dumps(roh, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
        plan["_basis"] = copy.deepcopy(zusammen)
        plan["_basis_kopf"] = {k: copy.deepcopy(v) for k, v in plan.items() if k not in KOPF_EIGEN}


def log(slot, aktion, detail=""):
    if not SCHARF:
        return
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{iso(jetzt())}\t{slot}\t{aktion}\t{str(detail).replace(chr(10), ' ')[:300]}\n")
    except OSError:
        pass


def mehrdeutig(lokal):
    """Wandzeit, die es wegen Zeitumstellung zweimal oder nie gibt."""
    a, b = lokal.replace(fold=0), lokal.replace(fold=1)
    return a.utcoffset() != b.utcoffset()


# ───────────────────────── Planer ─────────────────────────
def mc(pfad, methode="GET", body=None):
    url = f"{BASE}{pfad}{'&' if '?' in pfad else '?'}userId={USER}&blogId={BLOG}"
    req = urllib.request.Request(url, method=methode, data=(json.dumps(body).encode() if body is not None else None),
                                 headers={"X-Mc-Auth": W.token(), "Content-Type": "application/json", "User-Agent": "luxe-vorlauf"})
    with urllib.request.urlopen(req, timeout=45) as r:
        t = r.read().decode("utf-8", "replace")
    return json.loads(t) if t.strip() else {}


def planer_lesen():
    return W.holen(jetzt())


def art_des_eintrags(p):
    typen = {str((p.get("instagramData") or {}).get("type", "")).upper(), str((p.get("facebookData") or {}).get("type", "")).upper()}
    if "STORY" in typen:
        return "story"
    if p.get("pinterestData"):
        return "pin"
    if "REEL" in typen or any(x.get("network") in ("tiktok", "youtube") for x in p.get("providers", [])):
        return "reel"
    return "post"


def eintrag_utc(p):
    t = W.termin(p)
    return t.astimezone(UTC) if t else None


def konflikt(t_utc, fmt, regeln, planer, eigene=()):
    """Gibt den störenden Planer-Eintrag zurück (gleiche Art, überlappendes Netz, Abstand < abstand_min) oder None.
    Entwürfe zählen nicht (werden nie gesendet)."""
    f = regeln["formate"][fmt]
    netze = set(f["netze"])
    for p in planer:
        if p.get("draft"):
            continue
        if p.get("id") in eigene:
            continue
        te = eintrag_utc(p)
        if te is None:
            continue
        art = art_des_eintrags(p)
        if art != f["art"]:
            # Prüfung 18.10.: Feed-Bild und Reel auf demselben Instagram/Facebook-Profil nie im Abstand < 45 min (ChatGPT-Reel 10:00 stand 15 min nach dem
            # Bild 09:45). Stories und Pins sind eigene Flächen.
            if art in FEED_ARTEN and f["art"] in FEED_ARTEN and (netze & set(W.netze(p)) & {"instagram", "facebook"}) \
                    and abs((te - t_utc).total_seconds()) < regeln.get("feed_uebergreifend_min", 45) * 60:
                return p
            continue
        gemeinsam = netze & set(W.netze(p))
        if not gemeinsam:
            continue
        ab = max(regeln["abstand_min"].get(n, 60) for n in gemeinsam)
        if abs((te - t_utc).total_seconds()) < ab * 60:
            return p
    return None


# ───────────────────────── Slots ─────────────────────────
def slot_id(fmt, t_utc):
    return f"{fmt}-{t_utc:%Y%m%dT%H%M}"


def fenster_ende(regeln, jetzt_utc):
    """15.12.2026 (Betreiber «ja metricool 7 tage voraus planen»; Codex-Lehre 1: das feste Fenster endete 25.10., seither 0 Termine):
    fenster_ende_utc = "rollend" (oder leer) → immer jetzt + max_tage_voraus; ein festes Datum deckelt zusätzlich."""
    roll = jetzt_utc + timedelta(days=regeln["max_tage_voraus"])
    fest = regeln.get("fenster_ende_utc")
    if not fest or str(fest).strip().lower() == "rollend":
        return roll
    return min(von_iso(fest), roll)


def _sperr_netz(regeln, fmt, lokal_min):
    """21.12.2026 (Prüfer): Netz des Formats, dessen Sperrfenster (vorlauf_regeln.json «sperrfenster», Zürcher Ortszeit [von, bis), auch über Mitternacht)
    die Minute lokal_min trifft, sonst None. Eigene Prüfung OHNE metricool_zeiten.py — sie hält auch, wenn das Modul fehlt oder scheitert."""
    sf = regeln.get("sperrfenster") or {}
    for n in regeln["formate"].get(fmt, {}).get("netze", []):
        for von, bis in sf.get(n) or []:
            a, b = int(von[:2]) * 60 + int(von[3:]), int(bis[:2]) * 60 + int(bis[3:])
            if (a <= lokal_min < b) if a <= b else (lokal_min >= a or lokal_min < b):
                return n
    return None


def _sperrfrei(regeln, raster):
    """Raster ohne Zeiten im Sperrfenster eines ihrer Netze. Die Entscheid-Zeit (YouTube 07:20 → 10:05) setzt metricool_zeiten.raster_fuer_planung ein;
    wo das Modul fehlt oder scheitert, fällt die Zeit weg (Takt −1 statt eines Posts im Fenster; die Ampel METRICOOL-ZEITEN meldet dann «unklar»)."""
    return {fmt: [z for z in zeiten if not _sperr_netz(regeln, fmt, int(z[:2]) * 60 + int(z[3:]))] for fmt, zeiten in raster.items()}


def raster_heute(regeln, jetzt_utc):
    """21.12.2026: Raster für NEUE Slots — aus dem Metricool-Schnappschuss, wenn er ≤ 10 T alt und gültig ist und jede geänderte Zeit einen Entscheid mit
    Beleg hat (metricool_zeiten.raster_fuer_planung: YouTube 07:20 → 10:05, Reel IG/FB 20:15 → 18:15); sonst — auch bei jedem Fehler — das Raster aus
    vorlauf_regeln.json. Gleiche Zahl Zeiten je Format, der Takt bleibt. Prüfer 21.12.2026: in JEDEM Fall ohne Zeiten im Sperrfenster (der Rückfall
    plante YouTube sonst wieder um 07:20; metricool_zeiten nimmt dort die Entscheid-Zeit, ohne das Modul fällt die Zeit weg)."""
    if MZ is None:
        return _sperrfrei(regeln, regeln["raster"])
    try:
        return _sperrfrei(regeln, MZ.raster_fuer_planung(regeln, jetzt_utc, ZEITEN_PFAD)[0])
    except Exception:
        return _sperrfrei(regeln, regeln["raster"])  # Rückfall


def _belegt(vorhanden, hhmm, zeiten):
    """Gehört ein vorhandener Slot des Tages (Minuten Zürich seines Rasterplatzes) zur Rasterzeit hhmm — liegt er ihr näher als jeder anderen Zeit des
    Formats? Dann ist sie belegt, auch wenn der Slot aus einem älteren Raster stammt (YouTube 07:20 deckt nach der Umstellung 10:05, nicht 16:05)."""
    ziele = [int(z[:2]) * 60 + int(z[3:]) for z in zeiten]
    soll = int(hhmm[:2]) * 60 + int(hhmm[3:])
    return any(min(ziele, key=lambda z: (abs(v - z), z)) == soll for v in vorhanden)


def slots_erzeugen(regeln, jetzt_utc, planer, plan, nur=None):
    """Neue Slots (noch nicht im Plan) bis max_tage_voraus/fenster_ende; verschiebt bei Konflikt um versatz_min, sonst «belegt».
    21.12.2026 (dropship/METRICOOL-AUTOMATIK-2112.md): Uhrzeiten aus raster_heute() und TAGESKAPPE je Format — ein Zürcher Tag bekommt nie mehr Slots, als
    das Raster Zeiten hat, und eine Rasterzeit gilt als belegt, wenn ein vorhandener Slot des Tages ihr am nächsten liegt (_belegt). Ohne Kappe erzeugte
    eine Raster-Umstellung für schon geplante Tage Zusatz-Slots (Simulation des Spähers 21.12.: 13, YouTube und Reel 3 statt 2 je Tag = Takt-Erhöhung).
    Prüfer 21.12.2026: kein Slot im Sperrfenster eines Netzes des Formats (vorlauf_regeln.json «sperrfenster», YouTube 05:00–09:05) — auch nicht im Rückfall
    oder durch den Versatz; liegt jede Variante im Fenster oder im Konflikt, bleibt der Platz leer («belegt»)."""
    ende = fenster_ende(regeln, jetzt_utc)
    frueh = jetzt_utc + timedelta(minutes=regeln["mindest_vorlauf_min"])
    neu, belegt = [], []
    tag = jetzt_utc.astimezone(TZ).date()
    letzter_tag = ende.astimezone(TZ).date()
    gesetzt = {}
    je_tag = {}   # (Format, Zürcher Tag) → Minuten (Zürich) der Rasterplätze vorhandener Slots, für die Tageskappe
    for x in plan["slots"].values():
        gesetzt.setdefault(x["format"], []).append(von_iso(x["termin_utc"]))
        try:
            lb = von_iso(x.get("basis_utc") or x["termin_utc"]).astimezone(TZ)
            je_tag.setdefault((x["format"], lb.date()), []).append(lb.hour * 60 + lb.minute)
        except (KeyError, TypeError, ValueError):
            pass
    basen = {(x["format"], x.get("basis_utc")) for x in plan["slots"].values()}
    raster = raster_heute(regeln, jetzt_utc)
    while tag <= letzter_tag:
        for fmt, zeiten in raster.items():
            if nur and fmt not in nur:
                continue
            if SF.planer_format_aus(fmt):
                continue   # 01.12.2026 (Betreiber «keine Bild-Beiträge und keine Bild-Storys mehr, nur Videos»): für abgeschaltete Formate entstehen keine neuen Slots
            for hhmm in zeiten:
                h, m = map(int, hhmm.split(":"))
                lokal = datetime(tag.year, tag.month, tag.day, h, m, tzinfo=TZ)
                if mehrdeutig(lokal):
                    continue
                basis = lokal.astimezone(UTC)
                if (fmt, iso(basis)) in basen:
                    continue   # dieser Raster-Platz ist schon im Plan (ggf. verschoben)
                vorhanden = je_tag.get((fmt, tag), [])
                if len(vorhanden) >= len(zeiten) or _belegt(vorhanden, hhmm, zeiten):
                    continue   # 21.12.2026 Tageskappe: der Tag hat so viele Slots wie Rasterzeiten, oder ein vorhandener Slot gehört zu dieser Zeit
                if basis < frueh or basis > ende:
                    continue
                gewaehlt = None
                for v in regeln["versatz_min"]:
                    t = basis + timedelta(minutes=v)
                    if t < frueh or t > ende or mehrdeutig(t.astimezone(TZ).replace(tzinfo=TZ)):
                        continue
                    if _sperr_netz(regeln, fmt, t.astimezone(TZ).hour * 60 + t.astimezone(TZ).minute):
                        continue   # 21.12.2026 (Prüfer): nie ein Slot im Sperrfenster eines Netzes — auch nicht durch den Versatz oder ein Raster am Modul vorbei
                    if konflikt(t, fmt, regeln, planer) is None and all(abs((t - x).total_seconds()) >= 60 * min(regeln["abstand_min"].get(n, 60) for n in regeln["formate"][fmt]["netze"]) for x in gesetzt.get(fmt, [])):
                        gewaehlt = t
                        break
                if gewaehlt is None:
                    belegt.append(slot_id(fmt, basis))
                    continue
                s = {"format": fmt, "termin_utc": iso(gewaehlt), "basis_utc": iso(basis), "status": "offen", "versuche": 0, "mc_ids": []}
                neu.append((slot_id(fmt, gewaehlt), s))
                gesetzt.setdefault(fmt, []).append(gewaehlt)
                je_tag.setdefault((fmt, tag), []).append(h * 60 + m)
        tag += timedelta(days=1)
    return neu, belegt


OFFEN_STATUS = ("offen", "fehler", "leer")   # Slots, die ein Plan-Lauf (wieder) bedient


def _slot_sperre(regeln, s):
    """Netz, in dessen Sperrfenster der TERMIN des Slots liegt (Zürcher Ortszeit), sonst None. Unlesbarer Termin = None (den meldet die Ampel)."""
    try:
        lokal = von_iso(s["termin_utc"]).astimezone(TZ)
    except (KeyError, TypeError, ValueError):
        return None
    return _sperr_netz(regeln, s.get("format"), lokal.hour * 60 + lokal.minute)


def fenster_umsetzen(regeln, jetzt_utc, planer, plan, nur=None):
    """21.12.2026 (Prüfer, zweite Runde): das Sperrfenster galt nur beim ANLEGEN eines Slots. Ein bestehender Slot im Fenster, der wieder aufging (Prüfer zog
    den Post zurück, Post in Metricool gelöscht, Status fehler/leer), wurde zum alten Termin neu bedient — youtube-20261228T0620 am 21.12. 22:21 UTC wieder
    um 07:20. Jetzt: jeder OFFENE künftige Slot mit Termin im Sperrfenster eines seiner Netze wird auf eine freie Rasterzeit DESSELBEN Zürcher Tages
    umgesetzt (raster_heute = Entscheid-Zeit, YouTube 07:20 → 10:05; nächste freie Zeit zuerst), mit denselben Regeln wie ein neuer Slot: Tageskappe und
    Zuordnung (_belegt, ohne diesen Slot), Versatz, Mindestvorlauf, Fensterende, Konflikt mit dem Planer, Abstand zu den übrigen Slots des Formats, nie im
    Sperrfenster. termin_utc und basis_utc wechseln, der Slot-Name bleibt (plan_speichern führt je Name zusammen), «umgesetzt_von» trägt den alten Termin.
    Findet sich kein Platz, bleibt der Slot stehen und wird NICHT bedient (bedienbar() lässt ihn aus). Ein Eintrag eines früheren Versuchs zum alten
    Termin wird vorher adoptiert statt verwaist. Gefüllte Slots (geplant/reserviert) fasst diese Funktion nicht an. → (umgesetzt, ohne_platz) Namen."""
    ende = fenster_ende(regeln, jetzt_utc)
    frueh = jetzt_utc + timedelta(minutes=regeln["mindest_vorlauf_min"])
    raster = None
    umgesetzt, ohne_platz = [], []
    for name, s in sorted(plan["slots"].items()):
        if s.get("status") not in OFFEN_STATUS or (nur and s.get("format") not in nur):
            continue
        netz = _slot_sperre(regeln, s)
        if not netz:
            continue
        alt = von_iso(s["termin_utc"])
        if alt <= jetzt_utc:
            continue
        fmt = s["format"]
        if s.get("letzter_versuch"):
            try:
                da = adoptierbare(plan, s, planer, von_iso(s["letzter_versuch"]) - timedelta(minutes=2))
            except Exception:
                da = []
            if da:
                s["status"] = "geplant"; s["mc_ids"] = [p["id"] for p in da]; s["grund"] = "adoptiert vor dem Umsetzen aus dem Sperrfenster"
                log(name, "adoptiert-vorab", s["mc_ids"])
                continue
        if raster is None:
            raster = raster_heute(regeln, jetzt_utc)
        zeiten = raster.get(fmt, [])
        tag = alt.astimezone(TZ).date()
        vorhanden, gesetzt = [], []
        for n2, x in plan["slots"].items():
            if n2 == name or x.get("format") != fmt:
                continue
            try:
                gesetzt.append(von_iso(x["termin_utc"]))
                platz = von_iso(x.get("basis_utc") or x["termin_utc"]).astimezone(TZ)   # Rasterplatz, nicht der verschobene Termin
            except (KeyError, TypeError, ValueError):
                continue
            if platz.date() == tag:
                vorhanden.append(platz.hour * 60 + platz.minute)
        alt_min = alt.astimezone(TZ).hour * 60 + alt.astimezone(TZ).minute
        ab = min(regeln["abstand_min"].get(n, 60) for n in regeln["formate"][fmt]["netze"])
        wahl = None
        if len(vorhanden) < len(zeiten):   # Tageskappe: der Tag hat ohne diesen Slot noch einen Rasterplatz frei
            for hhmm in sorted(zeiten, key=lambda z: (abs(int(z[:2]) * 60 + int(z[3:]) - alt_min), z)):
                if _belegt(vorhanden, hhmm, zeiten):
                    continue
                lokal = datetime(tag.year, tag.month, tag.day, int(hhmm[:2]), int(hhmm[3:]), tzinfo=TZ)
                if mehrdeutig(lokal):
                    continue
                basis = lokal.astimezone(UTC)
                for v in regeln["versatz_min"]:
                    t = basis + timedelta(minutes=v)
                    if t < frueh or t > ende or mehrdeutig(t.astimezone(TZ).replace(tzinfo=TZ)):
                        continue
                    ziel = t.astimezone(TZ)
                    if _sperr_netz(regeln, fmt, ziel.hour * 60 + ziel.minute):
                        continue   # auch das Ziel des Umsetzens liegt nie im Sperrfenster
                    if konflikt(t, fmt, regeln, planer) is None and all(abs((t - x).total_seconds()) >= 60 * ab for x in gesetzt):
                        wahl = (t, basis)
                        break
                if wahl:
                    break
        if wahl is None:
            s["grund"] = f"Termin im Sperrfenster {netz}, am selben Tag kein freier Platz ausserhalb: wird nicht bedient"
            ohne_platz.append(name)
            continue
        s["umgesetzt_von"] = s["termin_utc"]
        s["termin_utc"], s["basis_utc"] = iso(wahl[0]), iso(wahl[1])
        s["grund"] = f"aus dem Sperrfenster {netz} umgesetzt ({alt.astimezone(TZ):%H:%M} → {wahl[0].astimezone(TZ):%H:%M} Zürich)"
        log(name, "umgesetzt", s["grund"])
        umgesetzt.append(name)
    return umgesetzt, ohne_platz


def bedienbar(plan, regeln, jetzt_utc, nur=None):
    """[(termin, name)] der Slots, die ein Plan-Lauf bedienen darf: offen/fehler/leer, weiter als der Mindestvorlauf entfernt, Format nicht abgeschaltet
    (01.12.2026: schon offene Slots abgeschalteter Formate werden nicht mehr bedient) und — 21.12.2026 (Prüfer) — Termin NICHT im Sperrfenster eines
    Netzes: ein wieder geöffneter Slot im Fenster wird umgesetzt (fenster_umsetzen) oder bleibt liegen, bedient wird er dort nie."""
    return [(von_iso(s["termin_utc"]), n) for n, s in plan["slots"].items()
            if s["status"] in OFFEN_STATUS and von_iso(s["termin_utc"]) > jetzt_utc + timedelta(minutes=regeln["mindest_vorlauf_min"])
            and (not nur or s["format"] in nur)
            and not SF.planer_format_aus(s["format"])
            and not _slot_sperre(regeln, s)]


# ───────────────────────── Poster-Aufruf ─────────────────────────
def story_vorbereiten():
    """Wie der Autopilot: ohne ready-Karte erst story_bauen (Jury Pflicht), dann der Poster."""
    try:
        import csv
        n = sum(1 for r in csv.DictReader(open(os.path.join(REPO, "social", "story_queue.csv"), encoding="utf-8")) if r.get("status") == "ready")
    except OSError:
        n = 0
    if n < 1:
        subprocess.run(["python3", "automation/story_bauen.py"], cwd=REPO, env={**os.environ, "SCHARF": "1", "N": "1"}, capture_output=True, text=True, timeout=900)


def produkt_zeilen():
    """Zeilen des Produkt-Ledgers (die Poster schreiben «slug:<handle>» je gepostetem Produkt) — vorher/nachher ergibt die Produkte des Slots."""
    try:
        return set(open(PRODUKTE, encoding="utf-8").read().split("\n"))
    except OSError:
        return set()


def produkt_neu(vorher):
    # nur plausible Shop-Handles: das Ledger führt auch Reel-IDs («cjreel-…», «bildreel-…») und gekürzte Namens-Schlüssel unter «slug:»
    neu = [z[5:].strip().lower() for z in produkt_zeilen() - vorher
           if z.startswith("slug:") and len(z) > 5 and not re.match(r"slug:(?:cjreel|bildreel|reel|x)-", z)]
    # Bild/Karussell schreiben «pid:<Zahl>» (und «name:…») statt «slug:» — pid wird erst beim Prüfen zum Handle aufgelöst (handles_aufloesen)
    return neu + [z.strip().lower() for z in produkt_zeilen() - vorher if re.fullmatch(r"pid:\d+", z.strip().lower())]


def tt_trend_modus():
    """aus (Standard) | halt | an — die Datei schreibt der Pilot-Ablauf (siehe dropship/MUSIK-V3-2026-10-18.md); unlesbar = aus."""
    try:
        m = open(TT_MODUS, encoding="utf-8").read().strip().split()[0].lower()
    except (OSError, IndexError):
        return "aus"
    return m if m in ("aus", "halt", "an") else "aus"


def poster_aufruf(slot_name, slot, regeln):
    fmt = slot["format"]
    if SF.planer_format_aus(fmt):
        return 0, "format aus (Betreiber 01.12.2026: keine Bild-Beiträge/Bild-Storys) — stopp gesetzt, Poster nicht gestartet"   # Gürtel zum Hosenträger: die Schleife erreicht das nie
    if _slot_sperre(regeln, slot):
        return 3, f"kein Post — Termin im Sperrfenster {_slot_sperre(regeln, slot)}, Poster nicht gestartet"   # Gürtel zum Hosenträger (bedienbar): PUBLISH_AT liegt nie im Fenster
    cmd, extra = POSTER[fmt]
    env = {**os.environ, **extra, "PUBLISH_AT": slot["termin_utc"], "NODE": NODE}
    if fmt == "tiktok" and tt_trend_modus() == "an":
        env["TT_TREND"] = "1"   # Trendton nur NACH belegtem Pilot (Modus «an»); der Poster fällt bei jedem Fehler auf den eigenen Ton zurück
    if fmt == "story":
        story_vorbereiten()
    r = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True, timeout=1500)
    tail = ((r.stdout or "") + "\n" + (r.stderr or "")).strip()
    return r.returncode, tail[-900:]


def neue_eintraege(vorher_ids, nachher, slot, regeln, seit_utc):
    """Planer-Einträge, die es vorher nicht gab, mit passendem Netz und Termin (±3 Min)."""
    t_soll = von_iso(slot["termin_utc"])
    erlaubt = set(regeln["formate"][slot["format"]]["netze"]) | zwilling_netze(slot["format"])
    gefunden = []
    for p in nachher:
        if p.get("id") in vorher_ids or p.get("draft") or p.get("autoPublish") is False:
            continue   # Entwürfe sind nie vom Treiber (Poster senden autoPublish) — fremde Entwürfe nie übernehmen, der Prüfer löscht Mitglieder des Plans
        te = eintrag_utc(p)
        if te is None or abs((te - t_soll).total_seconds()) > 180:
            continue
        if not set(W.netze(p)) <= erlaubt or not set(W.netze(p)):
            continue
        gefunden.append(p)
    return gefunden


def queue_handles(fmt, mc_ids):
    """Bild-Slots: das Produkt steht weder im Instagram-Text noch (ausser beim Threads-Zwilling) als Link im Eintrag. Die Queue-Zeile, die der Poster
    abgehakt hat (post_url «metricool:<IG-Id> …»), trägt es in der Zeilen-ID: «…-<Shopify-ID>» → «pid:<n>», «img-<handle>» → Handle, sonst die ID selbst
    (unbekannte Handles bleiben ohne Urteil). Rohschlüssel — aufgelöst wird beim Prüfen (handles_aufloesen)."""
    if fmt != "bild" or not mc_ids:
        return []
    try:
        ziel = {f"metricool:{i}" for i in mc_ids}
        aus = set()
        with open(os.path.join(REPO, "social", "posts_image.csv"), encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                pu = (r.get("post_url") or "").split()
                if pu and pu[0] in ziel:
                    zid = (r.get("id") or "").strip().lower()
                    m = re.search(r"(\d{12,})$", zid)
                    aus.add("pid:" + m.group(1) if m else re.sub(r"^img-", "", zid))
        return sorted(a for a in aus if a)
    except Exception:
        return []


def handles_nachtragen(plan):
    """Bild-Slots, die ohne Produktschlüssel geplant wurden (vor dieser Funktion), einmalig nachtragen."""
    n = 0
    for s in plan["slots"].values():
        if s["status"] == "geplant" and s["format"] == "bild" and not s.get("handles") and s.get("mc_ids"):
            h = queue_handles("bild", s["mc_ids"])
            if h:
                s["handles"] = h; n += 1
    return n


def kind_planer_stand(p):
    return {"id": p.get("id"), "uuid": p.get("uuid"), "netze": W.netze(p)}


# ───────────────────────── Plan füllen ─────────────────────────
def zwilling_netze(fmt):
    return {"facebook", "threads"} if fmt == "bild" else {"facebook"} if fmt == "karussell" else set()


def adoptierbare(plan, s, planer, seit_utc):
    """Planer-Einträge, die zu diesem Slot gehören müssen, aber nicht im Plan stehen: ±3 min um den Termin, nur Netze des Formats (+ Zwilling),
    kein Entwurf, nicht in einem anderen Slot, erst NACH `seit_utc` angelegt (Fremdeinträge — ChatGPT, Betreiber — liegen davor)."""
    fmt_netze = set(REGELN_CACHE()["formate"][s["format"]]["netze"]) | zwilling_netze(s["format"])
    bekannt = {i for x in plan["slots"].values() for i in x["mc_ids"]}
    gefunden = []
    for p in planer:
        te, n = eintrag_utc(p), set(W.netze(p))
        if p.get("id") in bekannt or te is None or not n or not n <= fmt_netze or p.get("draft") or p.get("autoPublish") is False:
            continue
        if abs((te - von_iso(s["termin_utc"])).total_seconds()) > 180:
            continue
        try:
            erstellt = datetime.fromisoformat((p.get("creationDate") or {}).get("dateTime", "1970-01-01T00:00:00")).replace(tzinfo=TZ).astimezone(UTC)
        except ValueError:
            continue
        if erstellt >= seit_utc:
            gefunden.append(p)
    return gefunden


def ersatz_adoptieren(plan, planer, jetzt_utc):
    """16.12.2026 (gemessen): Ersetzen eines geplanten Eintrags (ERSETZE_ID in metricool_pinterest_pin.mjs / metricool_tiktok_post.mjs, PUT) gibt bei
    Metricool eine NEUE numerische Id (uuid und Termin bleiben). Der Plan kannte nur die alte Id → 13 Slots «fehlen im Planer», Abgleich- UND
    Prüfer-Schutz sperrten alles. Regel: fehlt eine Id eines geplanten Zukunfts-Slots und liegt GENAU so viele unbekannte Einträge (kein Entwurf,
    Auto-Versand an) ±60 s um den Termin auf den Netzen des Formats, gehört der Ersatz zum Slot (gleicher Termin = derselbe Slot). Mehrdeutig → nichts."""
    ids = {p.get("id") for p in planer}
    bekannt = {i for x in plan["slots"].values() for i in x["mc_ids"]}
    regeln = REGELN_CACHE()
    vergeben, n_adopt = set(), 0
    for name, s in plan["slots"].items():
        if s["status"] != "geplant" or von_iso(s["termin_utc"]) <= jetzt_utc:
            continue
        fehlt = [i for i in s["mc_ids"] if i not in ids]
        if not fehlt:
            continue
        fmt_netze = set(regeln["formate"].get(s["format"], {}).get("netze", [])) | zwilling_netze(s["format"])
        kand = []
        for p in planer:
            te, n = eintrag_utc(p), set(W.netze(p))
            if p.get("id") in bekannt or p.get("id") in vergeben or te is None or not n or not n <= fmt_netze:
                continue
            if p.get("draft") or p.get("autoPublish") is False:
                continue
            if abs((te - von_iso(s["termin_utc"])).total_seconds()) <= 60:
                kand.append(p)
        if len(kand) != len(fehlt):
            continue
        neu = [p["id"] for p in kand]
        s["mc_ids"] = [i for i in s["mc_ids"] if i in ids] + neu
        s["grund"] = f"Ersatz adoptiert {fehlt}→{neu}"
        vergeben |= set(neu)
        n_adopt += 1
        print(f"♻️ {name}: Ersatz-Eintrag adoptiert {fehlt} → {neu}")
        log(name, "ersatz-adoptiert", f"{fehlt}->{neu}")
    return n_adopt


def abgleichen(plan, planer, jetzt_utc):
    """Plan gegen den Planer: verschwundene Einträge → Slot wieder offen; halb abgestürzte «reserviert» adoptieren oder freigeben.
    Massen-Schutz (Prüfung 18.10.): ein leerer oder halber Planer-Abruf (HTTP 200) würde sonst alle Slots auf «verschwunden» setzen, die Zwillinge
    löschen und alles ein zweites Mal planen. Fehlen mehr als max(3, 10 %) der zukünftigen Slots auf einmal, passiert NICHTS (Meldung im Plan)."""
    if planer:
        ersatz_adoptieren(plan, planer, jetzt_utc)
    ids = {p.get("id"): p for p in planer}
    zukunft = [n for n, x in plan["slots"].items() if x["status"] == "geplant" and von_iso(x["termin_utc"]) > jetzt_utc]
    fehlend = [n for n in zukunft if any(i not in ids for i in plan["slots"][n]["mc_ids"])]
    sperre = len(fehlend) > max(3, int(0.10 * len(zukunft))) and os.environ.get("VORLAUF_MASSE_OK") != "1"
    if sperre:
        meldung = f"{len(fehlend)} von {len(zukunft)} geplanten Slots fehlen im Planer → Abgleich übersprungen (Planer-Abruf unvollständig? Betreiber räumte auf? dann VORLAUF_MASSE_OK=1)"
        print(f"⚠️ {meldung}")
        plan["abgleich_sperre"] = f"{iso(jetzt())} {meldung}"
    else:
        plan.pop("abgleich_sperre", None)
    for name, s in plan["slots"].items():
        if s["status"] == "geplant":
            if sperre:
                continue
            fehlt = [i for i in s["mc_ids"] if i not in ids]
            if fehlt and von_iso(s["termin_utc"]) > jetzt_utc:
                # Teilverlust (IG+FB-Zwilling): der übrige Eintrag würde sonst ungetrackt mit dem beanstandeten Inhalt live gehen → mit löschen
                rest = [i for i in s["mc_ids"] if i in ids]
                bleibt = []
                for i in rest:
                    if not SCHARF:
                        continue
                    try:
                        mc(f"/v2/scheduler/posts/{i}", "DELETE")
                    except urllib.error.HTTPError as e:
                        if e.code != 404:
                            bleibt.append(i)
                    except Exception:
                        bleibt.append(i)
                if bleibt:
                    # nur die noch vorhandenen Ids behalten: die fehlende gilt als weg, der Rest wird beim nächsten Abgleich (jetzt «vollständig») nicht
                    # erneut als Teilverlust erkannt — deshalb Löschung hier sofort wiederholbar halten
                    s["mc_ids"] = bleibt; s["grund"] = f"Zwilling {fehlt} fehlt, Löschung von {bleibt} offen"
                    s["loeschen_offen"] = bleibt
                    log(name, "zwilling-offen", bleibt)
                    continue
                s["status"] = "offen"; s["mc_ids"] = []; s["grund"] = f"verschwunden {fehlt}" + (f" (Zwilling {rest} mitgelöscht)" if rest else "")
                s.pop("loeschen_offen", None)
                log(name, "verschwunden", fehlt)
            elif not fehlt and s.get("loeschen_offen"):
                # Wiederholung einer früher gescheiterten Zwilling-Löschung (das Kommentar-Versprechen von vorhin, jetzt wirklich da)
                rest = [i for i in s["loeschen_offen"] if i in ids]
                bleibt = []
                for i in rest:
                    if not SCHARF:
                        bleibt.append(i); continue
                    try:
                        mc(f"/v2/scheduler/posts/{i}", "DELETE")
                    except urllib.error.HTTPError as e:
                        if e.code != 404:
                            bleibt.append(i)
                    except Exception:
                        bleibt.append(i)
                if not bleibt:
                    s["status"] = "offen"; s["mc_ids"] = []; s["grund"] = "Zwilling-Rest nachträglich gelöscht"; s.pop("loeschen_offen", None)
                    log(name, "zwilling-nachgeholt", rest)
                else:
                    s["loeschen_offen"] = bleibt; s["mc_ids"] = bleibt
            elif not fehlt and von_iso(s["termin_utc"]) <= jetzt_utc:
                if any(x in (pr.get("status") or "").upper() for i in s["mc_ids"] for pr in ids[i].get("providers", []) for x in ("ERROR", "FAIL")):
                    s["status"] = "fehler"; s["grund"] = "Planer-Status Fehler nach dem Termin"
                    log(name, "planer-fehler", s["mc_ids"])
        elif s["status"] == "reserviert":
            adoptiert = adoptierbare(plan, s, planer, von_iso(s["reserviert_um"]) - timedelta(minutes=2))
            if adoptiert:
                s["status"] = "geplant"; s["mc_ids"] = [p["id"] for p in adoptiert]; s["grund"] = "adoptiert nach Abbruch"
                log(name, "adoptiert", s["mc_ids"])
            else:
                s["status"] = "offen"; s["grund"] = "reserviert ohne Planer-Eintrag freigegeben"
                log(name, "freigegeben", "")


_REGELN = {}
def REGELN_CACHE():
    if not _REGELN:
        _REGELN.update(regeln_laden())
    return _REGELN


def plan_lauf(max_min=35, nur=None, max_slots=10**9):
    regeln = regeln_laden()
    if os.path.exists(STOPP):
        print("STOPP: dropship/_SOCIAL_STOPP existiert → nichts geplant.")
        return 0
    if os.path.exists(HALT):
        print("HALT: dropship/_vorlauf_halt.txt existiert (Notbremse des Treibers) → nichts geplant.")
        return 0
    if not W.token():
        print("Kein METRICOOL_USER_TOKEN → No-op.")
        return 0
    t0 = time.time()
    try:
        planer = planer_lesen()
    except Exception as e:
        print(f"⛔ Planer nicht lesbar ({str(e)[:120]}) → nichts geplant (ohne Planer-Wahrheit kein Slot).")
        return 1
    try:
        plan = plan_laden()
    except PlanDefekt as e:
        print(f"⛔ {e} → nichts geplant (ein leerer Plan würde Doppelposts erzeugen). Manuell: git checkout <rev> -- dropship/_vorlauf_plan.json")
        return 1
    abgleichen(plan, planer, jetzt())
    handles_nachtragen(plan)
    neu, belegt = slots_erzeugen(regeln, jetzt(), planer, plan, nur)
    for name, s in neu:
        plan["slots"][name] = s
    print(f"Slots: {len(plan['slots'])} im Plan · neu {len(neu)} · wegen Konflikt ausgelassen {len(belegt)}"
          f"{' · ' + ', '.join(belegt[:6]) if belegt else ''}")
    umgesetzt, ohne_platz = fenster_umsetzen(regeln, jetzt(), planer, plan, nur)   # 21.12.2026: wieder geöffnete Slots im Sperrfenster → Entscheid-Zeit desselben Tages
    if umgesetzt or ohne_platz:
        print(f"Sperrfenster: {len(umgesetzt)} offene Slots umgesetzt{' (' + ', '.join(umgesetzt[:6]) + ')' if umgesetzt else ''}"
              f" · {len(ohne_platz)} ohne freien Platz, nicht bedient{' (' + ', '.join(ohne_platz[:6]) + ')' if ohne_platz else ''}")
    gefuellt = versucht = verarbeitet = 0
    format_leer = set()
    offene = offene_sortieren(bedienbar(plan, regeln, jetzt(), nur), plan, jetzt())
    tag_zaehler = {}
    for p in planer:
        te = eintrag_utc(p)
        if te and not p.get("draft"):
            tag_zaehler[te.astimezone(TZ).date()] = tag_zaehler.get(te.astimezone(TZ).date(), 0) + len(W.netze(p))
    for _, name in offene:
        s = plan["slots"][name]
        fmt = s["format"]
        if os.path.exists(HALT) or os.path.exists(STOPP):
            print("HALT/STOPP erschienen → Lauf endet.")
            break
        if von_iso(s["termin_utc"]) <= jetzt() + timedelta(minutes=regeln["mindest_vorlauf_min"]):
            continue   # lange Läufe: der Slot ist inzwischen zu nah (publishAt() würde den Poster mitten im Ablauf beenden)
        if fmt in format_leer:
            continue
        if fmt == "tiktok" and tt_trend_modus() == "halt":
            s["grund"] = "wartet auf Trendton-Pilot"
            continue
        if s["status"] == "leer":
            seit_h = (jetzt() - von_iso(s.get("letzter_versuch", "1970-01-01T00:00:00Z"))).total_seconds() / 3600
            # 19.10. (VORLAUF-1): vor Ablauf der 20 h nur, wenn der Vorrat des Formats da ist UND der letzte Versuch ≥ 1 h her ist (kein Dauerfeuer)
            if seit_h < 20 and not (seit_h >= 1 and vorrat_da(fmt)):
                continue
        if s["status"] == "leer":
            s["versuche"] = 0
        if (time.time() - t0) / 60 > max_min - 12:
            print(f"Zeitbudget {max_min} min fast aufgebraucht → Rest beim nächsten Lauf.")
            break
        tag = von_iso(s["termin_utc"]).astimezone(TZ).date()
        if tag_zaehler.get(tag, 0) + len(regeln["formate"][fmt]["netze"]) > regeln["tagesobergrenze_eintraege"]:
            s["grund"] = "Tagesobergrenze"
            continue
        verarbeitet += 1
        if verarbeitet > max_slots:
            break
        if not SCHARF:
            print(f"[DRY] {name}: würde {' '.join(POSTER[fmt][0][1:])} mit PUBLISH_AT={s['termin_utc']} {POSTER[fmt][1]} starten")
            continue
        for versuch in range(regeln["versuche_je_lauf"]):
            if s["versuche"] >= regeln["versuche_gesamt"]:
                s["status"] = "leer"; s["grund"] = f"{s['versuche']} Versuche ohne Kandidat"
                break
            if s.get("letzter_versuch"):
                # ein früherer Versuch kann doch einen Eintrag hinterlassen haben (Planer-Verzögerung) → erst adoptieren, nie blind ein zweites Mal posten
                try:
                    frueh = adoptierbare(plan, s, planer_lesen(), von_iso(s["letzter_versuch"]) - timedelta(minutes=2))
                except Exception:
                    frueh = []
                if frueh:
                    s["status"] = "geplant"; s["mc_ids"] = [p["id"] for p in frueh]; s["grund"] = "adoptiert vor erneutem Versuch"
                    log(name, "adoptiert-vorab", s["mc_ids"])
                    print(f"✅ {name}: vorhandenen Planer-Eintrag adoptiert {s['mc_ids']}")
                    gefuellt += 1
                    break
            s["status"] = "reserviert"; s["reserviert_um"] = iso(jetzt()); s["versuche"] += 1; s["letzter_versuch"] = iso(jetzt())
            plan_speichern(plan)
            vorher = {p.get("id") for p in planer_lesen()}
            produkte_vorher = produkt_zeilen()
            try:
                rc, tail = poster_aufruf(name, s, regeln)
            except subprocess.TimeoutExpired:
                rc, tail = 124, "Zeitüberschreitung (1500 s)"
            versucht += 1
            leer = rc in (0, 3) and bool(LEER_MUSTER.search(tail))
            gesperrt = rc == 0 and bool(SPERR_MUSTER.search(tail))
            # Metricool braucht einen Moment, bis der Eintrag lesbar ist (Prüfung 18.10.: 4 s waren zu knapp → Zweitaufruf = Doppelpost):
            # wer Exit 0 ohne «nichts fällig»/«Lock» meldet, hat gepostet → bis zu ~60 s auf den Planer-Eintrag warten.
            neue = []
            for warte in ((4,) if (rc != 0 or leer or gesperrt) else (4, 12, 20, 25)):
                time.sleep(warte)
                nachher = planer_lesen()
                neue = neue_eintraege(vorher, nachher, s, regeln, jetzt())
                if neue:
                    break
            if rc == 0 and neue:
                s["status"] = "geplant"; s["mc_ids"] = [p["id"] for p in neue]; s["grund"] = ""
                s["handle"] = next((W.handle(p) for p in neue if W.handle(p)), "")
                s["handles"] = sorted(set(produkt_neu(produkte_vorher)) | ({s["handle"]} if s["handle"] else set()) | set(queue_handles(fmt, s["mc_ids"])))   # Bild/Karussell/Story: kein Produktlink im Text
                gefuellt += 1
                tag_zaehler[tag] = tag_zaehler.get(tag, 0) + len(neue)
                planer = nachher
                log(name, "geplant", f"{s['mc_ids']} {s['handles']}")
                print(f"✅ {name}: geplant {s['mc_ids']} {s['handles'] or s['handle']}")
                break
            if neue:   # Eintrag da, aber Exit ≠ 0 → trotzdem übernehmen (Quittung ist der Planer)
                s["status"] = "geplant"; s["mc_ids"] = [p["id"] for p in neue]; s["grund"] = f"rc={rc} aber Planer-Eintrag"
                s["handles"] = sorted(set(produkt_neu(produkte_vorher)))
                gefuellt += 1; planer = nachher
                log(name, "geplant-rc", f"rc={rc} {s['mc_ids']}")
                break
            s["status"] = "offen"; s["grund"] = f"rc={rc}: {tail[-160:]}"
            bewusst_nichts = bool(UEBERSPRUNGEN.search(tail)) and not re.search(r"✅|geplant \(|Metricool-Post|ueber Metricool geplant", tail)   # der Poster sagt ausdrücklich: Kandidat abgelehnt, nichts angelegt
            if not leer and not gesperrt and not bewusst_nichts and (rc in (1, 124) or rc == 0):
                # Ausgang UNSICHER (Prüfung 18.10.): der Poster kann den Eintrag angelegt haben, der Planer zeigt ihn nur noch nicht (Verzögerung,
                # Netzfehler nach dem POST, Timeout). Slot reserviert LASSEN — abgleichen() adoptiert ihn beim nächsten Lauf per Anlegezeit, statt ihn
                # sofort freizugeben und denselben Termin ein zweites Mal zu belegen.
                s["status"] = "reserviert"
            if leer and not leerlauf_zaehlt(tail):
                s["versuche"] -= 1               # Vorrat leer ohne ein einziges Urteil: kein Fehlversuch, der Slot bleibt «offen»
                s["grund"] = f"Vorrat leer ({iso(jetzt())[11:16]} UTC)"
            else:
                log(name, f"rc{rc}", tail[-200:])
            if gesperrt:
                s["versuche"] -= 1   # kurzer Lock-Konflikt mit einem anderen Poster: kein Fehlversuch, später wieder
                print(f"· {name}: Poster-Lock belegt → später")
                break
            if leer:
                format_leer.add(fmt)
                print(f"· {name}: kein Kandidat im Pool ({fmt}) → Format ruht in diesem Lauf")
                break
            if rc not in (0, 3):
                s["versuche"] -= 1   # Netz-/Metricool-Störung (rc 1/124) ist kein «kein Kandidat»: darf den Slot nicht für 20 h sperren
                break   # echter Fehler: nicht hämmern
            if rc == 0:
                break   # Exit 0 ohne Eintrag und ohne bekanntes Leer-Muster: nicht sofort nochmal (sonst Doppelpost-Gefahr)
        drossel_schreiben(plan, regeln)   # nach JEDEM Slot (Container-Neustart/timeout beenden den Lauf ohne Schlusszeile)
        plan_speichern(plan)
        if (time.time() - t0) / 60 > max_min:
            break
    drossel_schreiben(plan, regeln)
    plan_speichern(plan)
    print(f"Lauf: {versucht} Poster-Aufrufe, {gefuellt} Slots gefüllt · {zeile(plan, regeln)}")
    return 0


# ───────────────────────── Drossel für den Autopiloten ─────────────────────────
def drossel_schreiben(plan, regeln, jetzt_utc=None):
    """Je Format: bis wann deckt der Planer ab? = Termin des ersten UNGEFÜLLTEN Slots in der Zukunft, sonst des letzten gefüllten.
    Der Autopilot (`faellig()` in social_autopilot.sh) postet dieses Format bis dahin nicht selbst. Abgelaufen/fehlend = altes Verhalten."""
    jetzt_utc = jetzt_utc or jetzt()
    zeilen = []
    for fmt, f in regeln["formate"].items():
        slots = sorted((von_iso(s["termin_utc"]), s) for s in plan["slots"].values() if s["format"] == fmt and von_iso(s["termin_utc"]) > jetzt_utc)
        if not slots:
            continue
        luecke = next((t for t, s in slots if s["status"] != "geplant"), None)
        gefuellt = [t for t, s in slots if s["status"] == "geplant"]
        bis = luecke or (gefuellt[-1] if gefuellt else None)
        if bis and not luecke:
            # Plan ohne Lücke: der Autopilot darf erst NACH dem letzten Slot + Nachlauf wieder selbst posten (Prüfung 18.10.: sonst postete er
            # 10–25 min nach dem geplanten Post, weil seine Marke längst alt ist)
            bis += timedelta(minutes=regeln.get("drossel_nachlauf_min", 180))
        if bis and bis > jetzt_utc and (gefuellt or luecke):
            # nur drosseln, wenn der erste Slot der Zukunft gefüllt ist (sonst postet der Autopilot jetzt wie bisher)
            if slots[0][1]["status"] == "geplant":
                zeilen.append(f"{f['marke']}\t{iso(bis)}")
    if SCHARF:
        atomar(DROSSEL, "\n".join(zeilen) + ("\n" if zeilen else ""))
    return zeilen


# ───────────────────────── Prüfer ─────────────────────────
def preis_veraltet(text, mn, mx):
    """Python-Gegenstück zu post_guard.preisVeraltet: '' (ok) oder Grund."""
    if mn != mn or mx != mx:
        return ""
    rein = re.sub(r"(?:versand|lieferung|gratis|kostenlos)[^.\n]{0,25}?CHF\s?\d+(?:[.,]\d{2})?", " ", text or "", flags=re.I)
    aus = []
    for m in re.finditer(r"(\b[Aa]b\s+)?CHF\s?(\d+[.,]\d{2})\b", rein):
        x = float(m.group(2).replace(",", "."))
        if m.group(1):
            if abs(x - mn) > 0.005:
                aus.append(f"ab {x:.2f}")
        elif not (mn - 0.005 <= x <= mx + 0.005):
            aus.append(f"{x:.2f}")
    return f"Text {'/'.join(aus)} ≠ live {mn:.2f}–{mx:.2f}" if aus else ""


def storefront(handles):
    """{handle: (verfuegbar, min, max, produkt_id)} über die öffentliche Storefront-API (ohne Token); fehlt ein Handle → (False, nan, nan, '').
    Die Produkt-ID (nur Ziffern) ist die einzige Schreibweise, die zwischen Pin-Link, Karussell-Ordner und Ledger-Schlüssel übereinstimmt (19.10. Strang E)."""
    aus = {}
    handles = sorted(set(handles))
    for i in range(0, len(handles), 20):
        teil = handles[i:i + 20]
        q = "{ " + " ".join(f'a{k}: product(handle:"{h}"){{ id availableForSale priceRange{{ minVariantPrice{{ amount }} maxVariantPrice{{ amount }} }} }}' for k, h in enumerate(teil)) + " }"
        req = urllib.request.Request("https://au3j0y-hq.myshopify.com/api/2025-07/graphql.json", data=json.dumps({"query": q}).encode(),
                                     headers={"Content-Type": "application/json", "User-Agent": "luxe-vorlauf"})
        d = json.load(urllib.request.urlopen(req, timeout=40))
        if not d.get("data"):
            raise RuntimeError("Storefront ohne Daten")
        for k, h in enumerate(teil):
            p = d["data"].get(f"a{k}")
            aus[h] = (bool(p and p["availableForSale"]), float(p["priceRange"]["minVariantPrice"]["amount"]) if p else float("nan"),
                      float(p["priceRange"]["maxVariantPrice"]["amount"]) if p else float("nan"),
                      re.sub(r"\D", "", str(p.get("id") or "").rsplit("/", 1)[-1]) if p else "")
    return aus


_PID_HANDLE = {}
def handles_aufloesen(schluessel):
    """Ledger-Schlüssel der Produktliste («pid:<Zahl>», «name:…», «slug:…») → echte Handles. `pid:` per Storefront (product(id:)), `slug:` ist der Handle;
    `name:` ist ein gekürzter Titelschlüssel und bleibt ohne Urteil (kein Handle). Bild/Karussell tragen keinen Produktlink im Text — ohne diese
    Auflösung blieb der Prüfer für sie blind (Prüfung 18.10.)."""
    aus = []
    for k in schluessel or []:
        k = str(k).strip()
        if k.startswith("pid:"):
            n = k[4:].strip()
            if not n.isdigit():
                continue
            if n not in _PID_HANDLE:
                try:
                    q = f'{{ product(id:"gid://shopify/Product/{n}"){{ handle }} }}'
                    req = urllib.request.Request("https://au3j0y-hq.myshopify.com/api/2025-07/graphql.json", data=json.dumps({"query": q}).encode(),
                                                 headers={"Content-Type": "application/json", "User-Agent": "luxe-vorlauf"})
                    d = json.load(urllib.request.urlopen(req, timeout=30))
                    pr = ((d.get("data") or {}).get("product") or {})
                    _PID_HANDLE[n] = (pr.get("handle") or "") if d.get("data") is not None else None
                except Exception:
                    _PID_HANDLE[n] = None   # nicht lesbar: nicht merken (nächster Versuch), kein Urteil
            h = _PID_HANDLE.get(n)
            if h:
                aus.append(h)
            elif n in _PID_HANDLE and _PID_HANDLE[n] is None:
                _PID_HANDLE.pop(n, None)
        elif k.startswith("slug:"):
            aus.append(k[5:].strip())
        elif k.startswith("name:"):
            continue
        else:
            aus.append(k)
    return sorted(set(a for a in aus if a))


def pause_handles():
    """{handle: [(von, bis), …]} aus dropship/_social_pause.txt: Kopfzeile «# name<TAB>von<TAB>bis<TAB>tag», danach Schlüssel «h:<handle>»
    (wie lib/social_pause.mjs; mehrere Blöcke erlaubt). Andere Schlüsselarten (pid:/tit:/zeile:) kennt der Prüfer nicht — der Poster prüft sie."""
    try:
        zeilen = open(PAUSE, encoding="utf-8").read().split("\n")
    except OSError:
        return {}
    aus, gilt = {}, None
    for z in zeilen:
        z = z.strip()
        if not z:
            continue
        if z.startswith("#"):
            f = z[1:].strip().split("\t")
            try:
                gilt = (von_iso(f[1]), von_iso(f[2])) if len(f) >= 3 else None
            except ValueError:
                gilt = None
            continue
        if gilt and z.startswith("h:"):
            aus.setdefault(z[2:].strip().lower(), []).append(gilt)
    return aus


def medium_ok(url):
    """True = erreichbar ODER unklar. Nur 404/410 (zweimal, mit Weiterleitung, 5 s Abstand) gilt als kaputt — curl «000» (DNS/Proxy/Timeout),
    429 und 5xx sind Störungen, kein Löschgrund (Prüfung 18.10.: ein Netzfehler hätte sonst den ganzen 7-Tage-Plan gelöscht)."""
    for versuch in range(2):
        try:
            r = subprocess.run(["curl", "-sL", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "25", "-r", "0-1000", url],
                               capture_output=True, text=True, timeout=40)
        except Exception:
            return True
        if r.stdout.strip() not in ("404", "410"):
            return True
        if versuch == 0:
            time.sleep(5)
    return False


def eintrag_text(p):
    return " ".join(filter(None, [p.get("text") or "", (p.get("pinterestData") or {}).get("pinLink") or ""]))


def handle_aus_medium(url):
    """Shop-Handle aus dem Medienname (19.10. Strang E): Karussell-Folien liegen in «…/<handle>/01.jpg», Story-Karten heissen «story_<handle>.jpg».
    Reels, Bild-Posts und von Metricool umgehängte Kopien (…/planner/…-file-<Zahl>.jpeg) verraten nichts → ''. Kein Beweis, nur ein Kandidat: ob es den
    Handle im Shop gibt, entscheidet die Storefront-Abfrage; unbekannte Handles bleiben ohne Urteil."""
    teile = (url or "").split("?")[0].split("/")
    name = teile[-1].lower() if teile else ""
    if re.fullmatch(r"\d{1,3}\.(?:jpe?g|png|webp)", name) and len(teile) > 1:
        h = teile[-2].lower()
    else:
        m = re.fullmatch(r"story_([a-z0-9][a-z0-9\-]*)\.(?:jpe?g|png|webp)", name)
        h = m.group(1) if m else ""
    return h if HANDLE_FORM.fullmatch(h) else ""


def medium_handles(s, ids):
    """Handles, die das erste Medium jedes Planer-Eintrags des Slots verrät (siehe handle_aus_medium)."""
    aus = set()
    for i in s.get("mc_ids", []):
        h = handle_aus_medium(((ids.get(i) or {}).get("media") or [""])[0])
        if h:
            aus.add(h)
    return aus


def slot_formen(s, ids):
    """Alle Handle-Schreibweisen eines Slots OHNE Netzzugriff: Plan-Schlüssel (slug:/Klartext), Links in Text und Pin-Link, Medienname.
    Nur Zeichenfolgen, die wie ein Handle aussehen (landen in einer GraphQL-Abfrage). «pid:»/«name:»-Schlüssel gehören nicht hierher."""
    aus = set(medium_handles(s, ids))
    for k in list(s.get("handles") or []) + ([s["handle"]] if s.get("handle") else []):
        k = str(k).strip().lower()
        if k.startswith("slug:"):
            k = k[5:].strip()
        elif k.startswith(("pid:", "name:")):
            continue
        aus.add(k)
    for i in s.get("mc_ids", []):
        aus |= {h.lower() for h in LINK_PRODUKT.findall(eintrag_text(ids.get(i) or {}))}
    return {a for a in aus if HANDLE_FORM.fullmatch(a)}


def doppel_befunde(plan, ids_je_slot, jetzt_utc, ausser=()):
    """Dieselbe Shopify-Produkt-ID in zwei verschiedenen Slots → {slot: [Grund]} für alle bis auf EINEN (Hausregel «Ware nie zweimal, auch nicht
    plattformübergreifend»). Stories zählen nicht (eigene Fläche, wie in metricool_planer_wache), IG+FB-/Threads-Zwillinge gehören zum selben Slot.
    Bleibt ein Slot, der schon läuft oder in < 10 min läuft (nicht mehr zurückziehbar), gehen ALLE künftigen; sonst bleibt der mit dem höchsten
    WERT_FORMAT (gleichwertig: der frühere). Slots, die aus anderem Grund ohnehin zurückgezogen werden (`ausser`), taugen nicht als Anker."""
    je = {}
    for n, pids in ids_je_slot.items():
        s = plan["slots"].get(n)
        if not s or s["status"] != "geplant" or s["format"] not in WERT_FORMAT:
            continue
        for pid in pids:
            je.setdefault(pid, []).append(n)
    grenze = jetzt_utc + timedelta(minutes=10)
    b = {}
    for pid, namen in sorted(je.items()):
        if len(namen) < 2:
            continue
        laeuft = sorted(namen, key=lambda n: (plan["slots"][n]["termin_utc"], n))
        laeuft = [n for n in laeuft if von_iso(plan["slots"][n]["termin_utc"]) <= grenze]
        offen = [n for n in namen if n not in laeuft]
        if not offen:
            continue
        if laeuft:
            behalten, grund = None, f"Ware schon in {laeuft[0]}"
        else:
            kandidaten = [n for n in offen if n not in ausser]
            if not kandidaten:
                continue   # alle werden ohnehin zurückgezogen
            behalten = min(kandidaten, key=lambda n: (-WERT_FORMAT[plan["slots"][n]["format"]], plan["slots"][n]["termin_utc"], n))
            grund = f"Ware schon in {behalten}"
        for n in offen:
            if n != behalten:
                b.setdefault(n, []).append(f"{'Gleicher Film' if str(pid).startswith('film:') else 'Produkt ' + str(pid)} doppelt belegt: {grund}")
    return b


FILM_PAARE = "/tmp/film_paare.json"   # Zwischenspeicher «gleicher Film ja/nein» je Reel-Paar; darf jederzeit fehlen
REEL_SPERRE = os.path.join(REPO, "social", "_reel_sperre.tsv")   # schreibt reel/planer_karte.py: Fremdmarke oder anderes Produkt im Film


def reel_je_slot(slots, zeilen):
    """{slot: Reel-Kennung} über die Metricool-Nummer in reels_seed.csv (reine Funktion, 27.12.2026)."""
    je = {}
    for z in zeilen:
        for n in re.findall(r"\d{8,10}", z.get("post_url") or ""):
            je[n] = z.get("id")
    aus = {}
    for name, s in slots.items():
        for i in s.get("mc_ids") or []:
            if je.get(str(i)):
                aus[name] = je[str(i)]
    return aus


def film_gruppen(abdruecke, anteil, schwelle, nur=None, speicher=None):
    """Reels mit demselben Film zusammenfassen → {Reel-Kennung: Gruppen-Schlüssel}, nur Gruppen ab 2 (reine Funktion, 27.12.2026).
    Verglichen wird jedes geplante Reel (`nur`) gegen ALLE Abdrücke: zwei Schnitte desselben Films ähneln sich oft nur über einen dritten.
    `speicher` merkt sich geprüfte Paare (Abdrücke ändern sich nicht), sonst kostet jede Runde ~12 s."""
    speicher = {} if speicher is None else speicher
    L = list(abdruecke)
    el = {r: r for r, _ in L}
    def wurzel(x):
        while el[x] != x:
            x = el[x]
        return x
    for k, (r1, a1) in enumerate(L):
        for r2, a2 in L[k + 1:]:
            if (nur is not None and r1 not in nur and r2 not in nur) or wurzel(r1) == wurzel(r2):
                continue
            k_ = "|".join(sorted((r1, r2)))
            if k_ not in speicher:
                speicher[k_] = bool(anteil(a1, a2) >= schwelle)
            if speicher[k_]:
                el[wurzel(r2)] = wurzel(r1)
    zahl = Counter(wurzel(r) for r, _ in L)
    return {r: "film:" + wurzel(r) for r, _ in L if zahl[wurzel(r)] > 1 and (nur is None or r in nur)}


def film_ids(geplant):
    """{slot: {Film-Schlüssel}} für die Doppelbelegungs-Prüfung. Fehlt etwas (numpy, Abdrücke, Queue) → leer: die übrigen Prüfungen laufen weiter."""
    try:
        sys.path.insert(0, os.path.join(HIER, "reel"))
        import gleicher_film as GF
        reel = reel_je_slot(geplant, list(csv.DictReader(open(os.path.join(HIER, "reels_seed.csv"), encoding="utf-8"))))
        try:
            paare = json.load(open(FILM_PAARE, encoding="utf-8"))
        except (OSError, ValueError):
            paare = {}
        vorher = len(paare)
        gruppe = film_gruppen([(r, a) for r, _, a in GF.abdruecke()], GF.anteil, GF.ANTEIL, set(reel.values()), paare)
        if len(paare) != vorher:
            atomar(FILM_PAARE, json.dumps(paare))
        return {n: {gruppe[r]} for n, r in reel.items() if r in gruppe}, reel
    except Exception as e:
        print(f"⚠️ Film-Vergleich nicht möglich ({str(e)[:80]}) → gleiche Filme dieser Runde ungeprüft")
        return {}, {}


def reel_sperren():
    try:
        return {s[1]: s[2] for s in (z.rstrip("\n").split("\t") for z in open(REEL_SPERRE, encoding="utf-8")) if len(s) >= 3 and s[1] != "id"}
    except OSError:
        return {}


def befunde_fuer(plan, planer, jetzt_utc):
    """Reine Prüfung → {slot: [Grund, …]}; nur Slots mit Termin in der Zukunft (> 10 Min)."""
    ids = {p.get("id"): p for p in planer}
    pause_h = pause_handles()
    geplant = {n: s for n, s in plan["slots"].items() if s["status"] == "geplant"}
    zukunft = {n: s for n, s in geplant.items() if von_iso(s["termin_utc"]) > jetzt_utc + timedelta(minutes=10)}
    alle_handles = set()
    hs = {n: [h.lower() for h in handles_aufloesen(s.get("handles", []))] for n, s in zukunft.items()}   # nur lokal: der Plan behält die Rohschlüssel
    links = {}
    for n, s in zukunft.items():
        hs[n] = sorted(set(hs[n]) | medium_handles(s, ids))   # 19.10.: Karussell-Ordner/Story-Datei tragen den echten Handle (Ledger-Schlüssel ist gekürzt)
        alle_handles |= set(hs[n])
        links[n] = set()
        for i in s["mc_ids"]:
            p = ids.get(i)
            if p:
                links[n] |= {h.lower() for h in LINK_PRODUKT.findall(eintrag_text(p))}
        alle_handles |= links[n]
    formen = {n: slot_formen(s, ids) for n, s in geplant.items()}   # auch gelaufene Slots: sie sind die Anker der Doppelbelegungs-Prüfung
    for f in formen.values():
        alle_handles |= f
    shop, blind = {}, False
    plan.pop("pruefer_shop_blind", None)
    plan.pop("pruefer_ohne_urteil", None)
    try:
        shop = storefront(alle_handles) if alle_handles else {}
    except Exception as e:
        # Shopify nicht lesbar ≠ ok, aber auch kein Löschgrund → nichts löschen, ABER sichtbar machen (Prüfung 18.10.: sonst prüft der Prüfer still nichts)
        shop, blind = {}, True
        plan["pruefer_shop_blind"] = f"{iso(jetzt())} Storefront nicht lesbar ({str(e)[:60]})"
        print(f"⚠️ Shop nicht lesbar ({str(e)[:80]}) → Verfügbarkeit/Preis dieser Runde ungeprüft")
    b = {}
    filme, reel = film_ids(geplant)
    sperren = reel_sperren()
    for n, s in zukunft.items():
        gruende = []
        for i in s["mc_ids"]:
            p = ids.get(i)
            if p is None:
                gruende.append(f"Planer-Eintrag {i} fehlt")
                continue
            if p.get("draft") or not p.get("autoPublish", True):
                gruende.append("Entwurf/autoPublish aus")
            if any(x in (pr.get("status") or "").upper() for pr in p.get("providers", []) for x in ("ERROR", "FAIL")):
                gruende.append("Planer-Status Fehler")
            text = eintrag_text(p)
            tg = social_tor({"text": text, "produkte": " ".join(hs[n])})   # 22.12.2026 Social-Tor (Zwilling von lib/social_tor.mjs)
            if tg:
                gruende.append(f"Social-Tor: {tg}")
            aus_text = {h.lower() for h in re.findall(r"luxestyle\.ch/products/([a-z0-9][a-z0-9\-]*)", text, re.I)}
            for h in aus_text | set(hs[n]):
                if shop and h in shop:
                    ok, mn, mx = shop[h][:3]
                    if h not in aus_text and mn != mn:
                        continue   # Handle nur aus dem Poster-Ledger und dem Shop unbekannt (gekürzter Namensschlüssel) → kein Urteil
                    if not ok:
                        gruende.append(f"Produkt {h} nicht kaufbar/nicht veröffentlicht")
                    elif h in aus_text and len(aus_text) == 1:   # Preisvergleich nur, wenn der Text genau EIN Produkt nennt (Karussell: mehrere)
                        pv_ = preis_veraltet(p.get("text") or "", mn, mx)
                        if pv_:
                            gruende.append(f"Preis veraltet ({h}): {pv_}")
                if any(v <= von_iso(s["termin_utc"]) < b_ for v, b_ in pause_h.get(h, [])):
                    gruende.append(f"Produkt {h} in der Social-Pause")
            for m_ in (p.get("media") or [])[:1]:
                if m_.startswith("http") and not medium_ok(m_):
                    gruende.append("Medium-Adresse antwortet nicht")
        if reel.get(n) in sperren:
            gruende.append(f"Reel gesperrt: {sperren[reel[n]][:120]}")
        if gruende:
            b[n] = sorted(set(gruende))
    # 27.12.2026: Lieferanten hängen denselben Film an mehrere Produkte. 13 Beiträge im Plan zeigten nur drei Filme (Betreiber 06.07.: nie dasselbe Video zweimal).
    for n, gr in doppel_befunde(plan, filme, jetzt_utc, ausser=set(b)).items():
        b[n] = sorted(set(b.get(n, [])) | set(gr))
    if not blind:
        # Slots, für die der Prüfer KEIN Produkt im Shop kennt, sind blind (19.10. gemessen: 12 von 110, die Zeile zählte nur 6) — sichtbar machen, nicht löschen.
        # Auch wenn gar kein Handle ableitbar war (`shop` leer, kein Storefront-Aufruf): dann sind ALLE Zukunfts-Slots ohne Urteil — nicht stumm lassen (Prüfung 19.10.).
        def urteil(n):
            return any(h in shop and (shop[h][1] == shop[h][1] or h in links.get(n, ())) for h in set(hs.get(n, ())) | formen[n] | links.get(n, set()))
        ohne = sorted(n for n in zukunft if not urteil(n))
        if ohne:
            plan["pruefer_ohne_urteil"] = ohne
        # Doppelbelegung nach echter Produkt-ID (Pin-Link «…-623700» ≠ Ledger «…» ≠ Karussell-Ordner): gelaufene Slots sind Anker, künftige werden beanstandet
        ids_slot = {}
        for n, s in geplant.items():
            pids = {str(k)[4:] for k in (s.get("handles") or []) if str(k).startswith("pid:") and str(k)[4:].isdigit()}
            for h in set(hs.get(n, ())) | formen[n] | links.get(n, set()):
                v = shop.get(h)
                if v and len(v) > 3 and v[3]:
                    pids.add(v[3])
            if pids:
                ids_slot[n] = pids
        for n, gr in doppel_befunde(plan, ids_slot, jetzt_utc, ausser=set(b)).items():
            b[n] = sorted(set(b.get(n, [])) | set(gr))
    return b


def massen_klasse(gruende):
    """Klasse eines beanstandeten Slots nach dem ersten Grund (reine Funktion, 17.12.2026)."""
    g = (gruende or [""])[0]
    for muster, name in (("Reel gesperrt", "Reel gesperrt"), ("Gleicher Film", "Gleicher Film"), ("Social-Tor", "Social-Tor"), ("Preis veraltet", "Preis veraltet"), ("nicht kaufbar", "nicht kaufbar"), ("doppelt belegt", "doppelt belegt"),
                         ("Social-Pause", "Pause"), ("Medium", "Medium"), ("Entwurf", "Entwurf"), ("Fehler", "Planer-Fehler"), ("fehlt", "Planer-Eintrag fehlt")):
        if muster in g:
            return name
    return "sonstige"


def massen_klassen(ziel, geplant_n):
    """Teilt {slot: [Gründe]} in (gesperrt {slot: (klasse, gründe)}, erlaubt {slot: gründe}): gesperrt wird nur eine Klasse, die für sich
    mehr als max(3, 10 %) der geplanten Slots trifft."""
    schwelle = max(3, int(0.10 * geplant_n))
    je = Counter(massen_klasse(g) for g in ziel.values())
    gesperrt = {n: (massen_klasse(g), g) for n, g in ziel.items() if je[massen_klasse(g)] > schwelle}
    return gesperrt, {n: g for n, g in ziel.items() if n not in gesperrt}


def pruefen(notbremse=False):
    regeln = regeln_laden()
    try:
        plan = plan_laden()
    except PlanDefekt as e:
        print(f"⛔ {e} → nichts geprüft.")
        return 1
    if not W.token():
        print("Kein Token → No-op.")
        return 0
    stopp = os.path.exists(STOPP)
    if notbremse and SCHARF:
        # HALT ZUERST (Prüfung 18.10.): fällt der Planer-Abruf aus, muss die Notbremse trotzdem stehen — sonst plant der Treiber weiter
        atomar(HALT, f"Notbremse {iso(jetzt())}: der Treiber plant nichts, bis diese Datei gelöscht wird.\n")
    try:
        planer = planer_lesen()
    except Exception as e:
        print(f"⛔ Planer nicht lesbar ({str(e)[:100]}) → nichts geprüft/gelöscht" + (" (HALT steht)" if notbremse and SCHARF else ""))
        return 1
    abgleichen(plan, planer, jetzt())
    handles_nachtragen(plan)
    if stopp or notbremse:
        ziel = {n: ["Notbremse: _SOCIAL_STOPP" if stopp else "Notbremse (Aufruf)"] for n, s in plan["slots"].items()
                if s["status"] == "geplant" and von_iso(s["termin_utc"]) > jetzt() + timedelta(minutes=5)}
    else:
        ziel = befunde_fuer(plan, planer, jetzt())
    plan["pruefer_stand"] = iso(jetzt())   # 19.10. (Strang E): bisher wusste NIEMAND, wann der Prüfer zuletzt lief (kein Protokoll; `stand` ist die Zeit des LETZTEN Speicherns, gleich von wem — auch der Prüfer setzt ihn); zeile() meldet ab PRUEFER_WARN_H
    if not ziel:
        print(f"PRUEFEN: {sum(1 for s in plan['slots'].values() if s['status'] == 'geplant')} geplante Slots, keine Befunde"
              f"{' · ohne Produkt-Urteil: ' + str(len(plan['pruefer_ohne_urteil'])) if plan.get('pruefer_ohne_urteil') else ''}"
              f"{' (⚠️ Shop nicht lesbar: ' + plan['pruefer_shop_blind'][21:] + ')' if plan.get('pruefer_shop_blind') else ''}.")
        plan.pop("pruefer_sperre", None)
        plan_speichern(plan) if SCHARF else None
        return 0
    geplant_n = sum(1 for s in plan["slots"].values() if s["status"] == "geplant" and von_iso(s["termin_utc"]) > jetzt() + timedelta(minutes=10))   # Nenner = was geprüft wird (nur Zukunft)
    if not (stopp or notbremse) and os.environ.get("VORLAUF_MASSE_OK") != "1":
        # 17.12.2026: Massen-Schutz JE KLASSE statt über alles. Gemessen: 6× «Preis veraltet» + 2× «nicht kaufbar» + 1 Doppelbelegung (je Klasse
        # klein) summierten sich auf 9 > max(3, 10 %) = 7 → der Schutz sperrte ALLES; zwei Planer-Posts mit nicht mehr aktivem Produkt (YouTube,
        # Planer-Wache INAKTIV) blieben über Stunden stehen. Ein Fehlalarm-Typ (Storefront-Aussetzer, neue Pause) trifft immer EINE Klasse und
        # bleibt dort gesperrt; verschiedene kleine Klassen stapeln sich nicht mehr.
        gesperrt, ziel = massen_klassen(ziel, geplant_n)
        if gesperrt:
            meldung = (f"{len(gesperrt)} von {geplant_n} Slots in zu grosser Klasse beanstandet ("
                       + ", ".join(f"{k}: {n_}" for k, n_ in sorted(Counter(k for k, _ in gesperrt.values()).items()))
                       + f"; Schwelle je Klasse > {max(3, int(0.10 * geplant_n))}) → diese NICHT gelöscht; prüfen mit --pruefen (DRY), dann VORLAUF_MASSE_OK=1")
            print(f"⛔ PRUEFEN: {meldung}")
            for n, (k, gr) in list(gesperrt.items())[:8]:
                print(f"   {n}: {'; '.join(gr)[:140]}")
            if SCHARF:
                plan["pruefer_sperre"] = f"{iso(jetzt())} {meldung}"
                plan_speichern(plan)
            if not ziel:
                return 2
        elif SCHARF:
            plan.pop("pruefer_sperre", None)
    for n, gr in ziel.items():
        print(f"{'LÖSCHE' if SCHARF else '[DRY] würde löschen'} {n}: {'; '.join(gr)}")
        if not SCHARF:
            continue
        ok = True
        verbleibend = []
        for i in plan["slots"][n]["mc_ids"]:
            try:
                mc(f"/v2/scheduler/posts/{i}", "DELETE")
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    ok = False; verbleibend.append(i)
                    print(f"   ✗ DELETE {i}: HTTP {e.code}")
            except Exception as e:
                ok = False; verbleibend.append(i)
                print(f"   ✗ DELETE {i}: {str(e)[:100]}")
        if not ok:
            plan["slots"][n]["mc_ids"] = verbleibend   # nur noch die Ids, die es wirklich gibt — der nächste Lauf versucht es wieder
        if ok:
            s = plan["slots"][n]
            s["status"] = "offen"; s["mc_ids"] = []; s["versuche"] = 0; s["grund"] = "zurückgezogen: " + "; ".join(gr)[:200]
            log(n, "zurueckgezogen", "; ".join(gr))
    if SCHARF:
        drossel_schreiben(plan, regeln)
        plan_speichern(plan)
    return 0


# ───────────────────────── Anzeige ─────────────────────────
def zeile(plan=None, regeln=None):
    try:
        plan = plan or plan_laden()
    except PlanDefekt:
        return "⚠️ VORLAUF: Plan-Datei defekt und nicht aus git herstellbar — nichts wird geplant (dropship/_vorlauf_plan.json)"
    regeln = regeln or regeln_laden()
    jetzt_utc = jetzt()
    zukunft = [s for s in plan["slots"].values() if von_iso(s["termin_utc"]) > jetzt_utc]
    geplant = [s for s in zukunft if s["status"] == "geplant"]
    offen = [s for s in zukunft if s["status"] != "geplant"]
    bis = max((von_iso(s["termin_utc"]) for s in geplant), default=None)
    grund = {}
    for s in offen:
        grund[s["status"]] = grund.get(s["status"], 0) + 1
    teil = ", ".join(f"{k} {v}" for k, v in sorted(grund.items()))
    bald_offen = [s for s in offen if von_iso(s["termin_utc"]) < jetzt_utc + timedelta(hours=12)]
    try:
        alt_h = (jetzt_utc - von_iso(plan.get("stand", "1970-01-01T00:00:00Z"))).total_seconds() / 3600
    except ValueError:
        alt_h = 99
    warn = ""
    if plan.get("pruefer_sperre"):
        warn += f"⚠️ PRÜFER-SCHUTZ: {plan['pruefer_sperre'][21:140]} · "
    if plan.get("pruefer_shop_blind"):
        warn += f"⚠️ PRÜFER BLIND: {plan['pruefer_shop_blind'][21:100]} · "
    try:
        _m = open(TT_MODUS, encoding="utf-8").read()
        if _m.split()[:1] == ["aus"] and "automatisch zurückgenommen" in _m:
            warn += f"⚠️ TRENDTON automatisch zurückgenommen ({_m.split('automatisch zurückgenommen')[1][:28].strip()}) · "
    except (OSError, IndexError):
        pass
    if plan.get("abgleich_sperre"):
        warn += f"⚠️ ABGLEICH-SCHUTZ: {plan['abgleich_sperre'][21:110]} · "
    if os.path.exists(HALT):
        warn += "⛔ HALT (Notbremse des Treibers): nichts wird geplant · "
    if os.path.exists(STOPP):
        warn += "⛔ STOPP-Datei: nichts wird geplant · "
    elif bald_offen:
        warn += f"⚠️ {len(bald_offen)} Slot(s) in den nächsten 12 h OHNE Planer-Eintrag · "
    elif zukunft and alt_h > 3:
        warn += f"⚠️ Plan-Stand {alt_h:.0f} h alt (Autopilot-Runde läuft nicht?) · "
    # 19.10. (Strang E): zählt auch Slots, deren Schlüssel im Shop nichts treffen (Karussell-Ledger «windschutzjacke» ≠ Handle «…-623700»); die Liste schreibt der Prüfer
    zuk_namen = {n for n, s in plan["slots"].items() if s["status"] == "geplant" and von_iso(s["termin_utc"]) > jetzt_utc}
    ohne_produkt = {n for n in plan.get("pruefer_ohne_urteil", []) if n in zuk_namen}
    if not plan.get("pruefer_stand") or plan.get("pruefer_shop_blind"):
        # kein Urteil des Prüfers vorhanden (noch nie gelaufen / Shop unlesbar) → grobe Schätzung am Schlüssel; sonst gilt nur, was der Prüfer im Shop nicht fand
        ohne_produkt |= {n for n in zuk_namen if plan["slots"][n]["format"] in ("bild", "karussell", "story") and not plan["slots"][n].get("handles") and not plan["slots"][n].get("handle")}
    if ohne_produkt:
        warn += f"ℹ️ {len(ohne_produkt)} Slot(s) ohne prüfbares Produkt · "
    if geplant:   # ohne Geplantes gibt es nichts zu prüfen
        try:
            pruefer_h = (jetzt_utc - von_iso(plan["pruefer_stand"])).total_seconds() / 3600 if plan.get("pruefer_stand") else None
        except ValueError:
            pruefer_h = 99
        if pruefer_h is None:
            warn += "ℹ️ PRÜFER: noch kein Lauf vermerkt · "
        elif pruefer_h > PRUEFER_WARN_H:
            warn += f"⚠️ PRÜFER seit {pruefer_h:.0f} h ohne Lauf (alle 2 h erwartet) · "
    return (f"{warn}VORLAUF: {len(geplant)} Slots geplant" + (f" bis {bis.astimezone(TZ):%d.%m. %H:%M}" if bis else "") +
            f" · offen {len(offen)}" + (f" ({teil})" if teil else "") +
            f" · Stand {plan.get('stand', '?')[:16]}")


def liste():
    try:
        plan = plan_laden()
    except PlanDefekt as e:
        print(f"⚠️ {e}")
        return 1
    je_tag = {}
    for n, s in sorted(plan["slots"].items(), key=lambda x: x[1]["termin_utc"]):
        t = von_iso(s["termin_utc"]).astimezone(TZ)
        je_tag.setdefault(t.date(), []).append(f"{t:%H:%M} {s['format']}:{s['status'][:3]}")
    for d, z in sorted(je_tag.items()):
        print(f"{d:%a %d.%m.}  " + " · ".join(z))
    print(zeile(plan))


# ───────────────────────── Selbsttest ─────────────────────────
def selbsttest():
    global SCHARF, ZEITEN_PFAD, MZ, raster_heute   # MZ/raster_heute: die Hermetik-Prüfung und die Fälle 23–25 lesen bzw. tauschen sie
    SCHARF = False   # der Test schreibt nie in die echte Drossel/das Log/den Plan (Prüfung 18.10.: mit SCHARF=1 in der Umgebung tat er es)
    _zeiten_tmp = tempfile.mkdtemp()
    ZEITEN_PFAD = os.path.join(_zeiten_tmp, "kein_schnappschuss.json")   # 21.12.2026: die Fälle 1–22 laufen hermetisch mit dem Raster aus vorlauf_regeln.json
    fehler, _n_ok = [], [0]

    def ok(b, m):
        _n_ok[0] += 1
        if not b:
            fehler.append(m)
    regeln = regeln_laden()
    # 21.12.2026 (Prüfer): die Fälle 1–22 laufen NUR dann hermetisch, wenn raster_heute hier den Rückfall liefert — sonst prüften sie still das Raster des
    # echten Schnappschusses (Gegenprobe: mit dem echten Schnappschuss zu dessen eigenem Stand käme ein anderes Raster heraus)
    if MZ is not None:
        try:
            _st0 = von_iso(json.load(open(MZ.pfade()["schnappschuss"], encoding="utf-8"))["stand"])
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            _st0 = None
        if _st0 is not None:
            ok(raster_heute(regeln, _st0) == _sperrfrei(regeln, MZ.raster_fuer_planung(regeln, _st0, os.path.join(_zeiten_tmp, "fehlt.json"))[0]),
               "Selbsttest nicht hermetisch: raster_heute nimmt in den Fällen 1–22 den echten Schnappschuss statt des Rückfalls")
    # 1. Sommerzeit: 25.10.2026 02:30 Zürich ist mehrdeutig, 08:05 nicht; UTC-Versatz vor/nach der Umstellung
    ok(mehrdeutig(datetime(2026, 10, 25, 2, 30, tzinfo=TZ)), "02:30 am 25.10. muss mehrdeutig sein")
    ok(not mehrdeutig(datetime(2026, 10, 25, 8, 5, tzinfo=TZ)), "08:05 am 25.10. darf nicht mehrdeutig sein")
    ok(datetime(2026, 10, 24, 20, 5, tzinfo=TZ).astimezone(UTC).hour == 18, "24.10. 20:05 Zürich = 18:05 UTC (Sommerzeit)")
    ok(datetime(2026, 10, 25, 20, 5, tzinfo=TZ).astimezone(UTC).hour == 19, "25.10. 20:05 Zürich = 19:05 UTC (Winterzeit)")
    # 2. Slots: Fenster 19.10. 00:00 Zürich bis 25.10. 22:00 Zürich, kein Slot nach dem Ende, alle ≥ Mindestvorlauf
    jetzt_t = datetime(2026, 10, 18, 22, 0, tzinfo=UTC)
    regeln_alt = regeln
    regeln = {**regeln, "fenster_ende_utc": "2026-10-25T21:00:00Z"}   # Prüffall mit festem Fenster (Stand Oktober)
    neu, belegt = slots_erzeugen(regeln, jetzt_t, [], {"slots": {}})
    ende = von_iso(regeln["fenster_ende_utc"])
    # 2b. rollendes Fenster (15.12.): Ende = jetzt + max_tage_voraus, auch weit nach dem alten Datum; festes Datum deckelt weiter
    j_dez = datetime(2026, 12, 15, 20, 0, tzinfo=UTC)
    ok(fenster_ende({**regeln, "fenster_ende_utc": "rollend"}, j_dez) == j_dez + timedelta(days=regeln["max_tage_voraus"]), "rollendes Fenster falsch")
    ok(fenster_ende({**regeln, "fenster_ende_utc": None}, j_dez) == j_dez + timedelta(days=regeln["max_tage_voraus"]), "leeres Fenster = rollend")
    ok(fenster_ende(regeln, j_dez) == von_iso("2026-10-25T21:00:00Z"), "festes Datum muss weiter deckeln")
    neu_r, _ = slots_erzeugen({**regeln, "fenster_ende_utc": "rollend"}, j_dez, [], {"slots": {}})
    ok(len({von_iso(s["termin_utc"]).astimezone(TZ).date() for _, s in neu_r}) >= 7, f"rollend: zu wenige Tage ({len(neu_r)} Slots)")
    regeln_r = regeln_alt
    ok(all(von_iso(s["termin_utc"]) <= ende for _, s in neu), "Slot nach Fensterende")
    ok(all(von_iso(s["termin_utc"]) >= jetzt_t + timedelta(minutes=30) for _, s in neu), "Slot vor Mindestvorlauf")
    tage = {von_iso(s["termin_utc"]).astimezone(TZ).date() for _, s in neu}
    ok(len(tage) == 7, f"erwarte 7 Tage, habe {len(tage)}")
    je_fmt = {}
    for _, s in neu:
        je_fmt[s["format"]] = je_fmt.get(s["format"], 0) + 1
    ok(je_fmt.get("tiktok", 0) >= 19 and je_fmt.get("pin", 0) >= 25, f"zu wenige Slots: {je_fmt}")
    # 3. Konflikt: ChatGPT-Slot 19.10. 18:30 Zürich (TikTok) → 20:05-Slot (95 Min) ok, ein Slot um 18:45 würde verschoben
    gpt = {"id": 1, "publicationDate": {"dateTime": "2026-10-19T18:30:00", "timezone": "Europe/Zurich"}, "providers": [{"network": "tiktok"}, {"network": "instagram"}],
           "draft": False, "autoPublish": True, "instagramData": {"type": "REEL"}}
    t_1845 = datetime(2026, 10, 19, 18, 45, tzinfo=TZ).astimezone(UTC)
    ok(konflikt(t_1845, "tiktok", regeln, [gpt]) is not None, "18:45 muss mit ChatGPT 18:30 kollidieren")
    ok(konflikt(datetime(2026, 10, 19, 20, 5, tzinfo=TZ).astimezone(UTC), "tiktok", regeln, [gpt]) is None, "20:05 darf nicht kollidieren")
    ok(konflikt(t_1845, "bild", regeln, [{**gpt, "providers": [{"network": "tiktok"}]}]) is None, "TikTok-Reel darf Bild-Slot (Instagram) nicht sperren")
    gpt_ig = {**gpt, "providers": [{"network": "instagram"}]}
    ok(konflikt(t_1845, "bild", regeln, [gpt_ig]) is not None, "IG-Reel 18:30 sperrt Feed-Bild 18:45 (< 45 min, Feed-übergreifend)")
    ok(konflikt(datetime(2026, 10, 19, 19, 20, tzinfo=TZ).astimezone(UTC), "bild", regeln, [gpt_ig]) is None, "IG-Reel 18:30 sperrt Feed-Bild 19:20 nicht (50 min)")
    gpt["draft"] = True
    ok(konflikt(t_1845, "tiktok", regeln, [gpt]) is None, "Entwurf zählt nicht als Hindernis")
    # 4. Preisregel (Gegenstück zu post_guard.preisVeraltet)
    ok(preis_veraltet("ab CHF 19.90 · Gratis Versand ab CHF 50", 19.9, 24.9) == "", "ab-Preis = Mindestpreis ist ok")
    ok(preis_veraltet("CHF 19.90", 21.9, 21.9) != "", "falscher Preis muss auffallen")
    ok(preis_veraltet("Versand CHF 7.00 · CHF 29.90", 29.9, 29.9) == "", "Versandpreis zählt nicht")
    ok(preis_veraltet("ab CHF 20.90", 19.9, 24.9) != "", "ab-Preis ≠ Mindestpreis muss auffallen")
    # 5. Drossel: erster Slot gefüllt → Drossel bis zur ersten Lücke; erster Slot offen → keine Drossel
    jt = datetime(2026, 10, 19, 6, 0, tzinfo=UTC)
    plan = {"slots": {
        "tiktok-a": {"format": "tiktok", "termin_utc": "2026-10-19T08:00:00Z", "status": "geplant"},
        "tiktok-b": {"format": "tiktok", "termin_utc": "2026-10-19T12:00:00Z", "status": "geplant"},
        "tiktok-c": {"format": "tiktok", "termin_utc": "2026-10-20T08:00:00Z", "status": "offen"},
        "pin-a": {"format": "pin", "termin_utc": "2026-10-19T08:00:00Z", "status": "offen"},
    }}
    z = drossel_schreiben(plan, regeln, jt)
    ok(any("letztes_tiktok" in x and "2026-10-20T08:00:00Z" in x for x in z), f"Drossel TikTok bis zur Lücke fehlt: {z}")
    ok(not any("letzter_pin" in x for x in z), "Pin darf nicht gedrosselt werden (erster Slot offen)")
    # 6. Adoption eines halb abgestürzten Slots
    plan2 = {"slots": {"tiktok-x": {"format": "tiktok", "termin_utc": "2099-01-01T08:00:00Z", "status": "reserviert", "reserviert_um": "2098-12-31T10:00:00Z", "mc_ids": []}}}
    abgleichen(plan2, [], datetime(2098, 12, 31, 12, 0, tzinfo=UTC))
    ok(plan2["slots"]["tiktok-x"]["status"] == "offen", "reserviert ohne Planer-Eintrag muss freigegeben werden")
    # 7. Art-Erkennung
    ok(art_des_eintrags({"instagramData": {"type": "STORY"}, "providers": [{"network": "instagram"}]}) == "story", "Story erkennen")
    ok(art_des_eintrags({"pinterestData": {"boardId": "1"}, "providers": [{"network": "pinterest"}]}) == "pin", "Pin erkennen")
    ok(art_des_eintrags({"providers": [{"network": "tiktok"}]}) == "reel", "TikTok = reel")
    # 19.10.2026: Reihenfolge nach Kanalwert und Leerlauf ohne Fehlversuch
    t0_, t1_ = datetime(2026, 10, 20, 6, 0, tzinfo=UTC), datetime(2026, 10, 20, 12, 0, tzinfo=UTC)
    plan_t = {"slots": {"ig": {"format": "reel_igfb"}, "tt": {"format": "tiktok"}, "yt": {"format": "youtube"}, "bild": {"format": "bild"}, "tt2": {"format": "tiktok"}}}
    reihe = [n for _, n in offene_sortieren([(t0_, "ig"), (t0_, "bild"), (t1_, "tt2"), (t1_, "yt"), (t0_ + timedelta(hours=1), "tt")], plan_t)]
    ok(reihe == ["tt", "tt2", "yt", "ig", "bild"], f"Reihenfolge nach Kanalwert: {reihe}")
    # 16.12.2026: mit jetzt → YouTube/IG in 48 h vor TikTok in 6 Tagen
    plan_n = {"slots": {"tt_spaet": {"format": "tiktok"}, "yt_bald": {"format": "youtube"}, "ig_bald": {"format": "reel_igfb"}}}
    reihe_n = [n for _, n in offene_sortieren([(t0_ + timedelta(days=6), "tt_spaet"), (t1_, "ig_bald"), (t0_, "yt_bald")], plan_n, t0_ - timedelta(hours=2))]
    ok(reihe_n == ["yt_bald", "ig_bald", "tt_spaet"], f"48-h-Fenster vor Kanalwert: {reihe_n}")
    # 19.10. VORLAUF-1: leerer Karussell-Slot wird erneut versucht, sobald ein ready-Set da ist
    _t = tempfile.mkdtemp()
    try:
        _k = os.path.join(_t, "k.csv")
        with open(_k, "w", encoding="utf-8") as _f:
            _f.write("slug,status\nA,posted-ig\nB,jury-skip\n")
        ok(vorrat_da("karussell", _k) is False, "Vorrat: nur posted/skip → kein Vorrat")
        with open(_k, "a", encoding="utf-8") as _f:
            _f.write("C,ready\n")
        ok(vorrat_da("karussell", _k) is True, "Vorrat: ein ready → Vorrat da")
        ok(vorrat_da("tiktok", _k) is False, "Vorrat: andere Formate bleiben bei der 20-h-Regel")
        ok(vorrat_da("karussell", os.path.join(_t, "gibt_es_nicht.csv")) is False, "Vorrat: fehlende Datei → False")
    finally:
        shutil.rmtree(_t, ignore_errors=True)
    ok(not leerlauf_zaehlt("Nichts faellig: kein ready-Karussell"), "reines «Nichts fällig» zählt nicht")
    ok(not leerlauf_zaehlt("kein ready"), "«kein ready» zählt nicht")
    ok(leerlauf_zaehlt("Jury-skip: Note 4.33\nNichts faellig"), "Jury-Ablehnung + «Nichts fällig» zählt")
    ok(leerlauf_zaehlt("posted-dup-produkt … Nichts fällig"), "posted-dup zählt")
    # 8. Prüfung 18.10.: Netzfehler ist kein Löschgrund (curl «000» bei geschlossenem Port/DNS-Fehler)
    ok(medium_ok("http://127.0.0.1:1/x.mp4") is True, "Netzfehler (000) darf nie als «kaputt» gelten")
    # 9. Pause-Datei im echten Format (Kopfzeile mit Tabs) wird gelesen, Termin gegen [von, bis) geprüft
    global PAUSE
    alt_pause, PAUSE = PAUSE, os.path.join(tempfile.mkdtemp(), "pause.txt")
    open(PAUSE, "w").write("# halloween\t2026-10-15T00:00:00Z\t2026-11-01T00:00:00Z\tsocial-pause-halloween\nh:kuerbis-1\npid:123\n")
    ph = pause_handles(); PAUSE = alt_pause
    ok(list(ph) == ["kuerbis-1"] and ph["kuerbis-1"][0][0] <= datetime(2026, 10, 20, tzinfo=UTC) < ph["kuerbis-1"][0][1], f"Pause-Kopfzeile nicht gelesen: {ph}")
    # 10. Defekte Plan-Datei: nie still leerer Plan (Merge-Marker); ohne git-Stand → PlanDefekt
    d = tempfile.mkdtemp(); pf = os.path.join(d, "plan.json")
    open(pf, "w").write("<<<<<<< HEAD\n{}\n=======\n")
    try:
        r_ = subprocess.run(["git", "-C", d, "init", "-q"], capture_output=True)
        alt_repo, globals()["REPO"] = REPO, d
        try:
            plan_laden(pf); ok(False, "defekte Plan-Datei wurde als leerer Plan akzeptiert")
        except PlanDefekt:
            ok(os.path.exists(pf + ".defekt"), "defekte Plan-Datei wurde nicht gesichert")
        finally:
            globals()["REPO"] = alt_repo
    except Exception as e:
        ok(False, f"Test defekter Plan: {e}")
    # 11. Fremder Entwurf wird nie als Eintrag des Slots übernommen; Slot-Handles prüfen auch Posts ohne Link im Text
    slot = {"format": "tiktok", "termin_utc": "2026-10-20T08:05:00Z"}
    fremd = {"id": 100, "draft": True, "autoPublish": False, "providers": [{"network": "tiktok"}], "publicationDate": {"dateTime": "2026-10-20T10:05:00", "timezone": "Europe/Zurich"}}
    ok(neue_eintraege(set(), [fremd], slot, regeln, datetime(2026, 10, 20, tzinfo=UTC)) == [], "fremder Entwurf darf nicht übernommen werden")
    # 12. Massen-Schutz: 5 von 20 Slots beanstandet → nichts löschen (Schwelle max(3, 10 %) = 3 ... hier 20 → 3)
    ok(len({str(i): 1 for i in range(5)}) > max(3, int(0.10 * 20)), "Massenschwelle rechnet falsch")
    # 12b. 17.12.2026: Massen-Schutz je Klasse — 9 kleine Befunde in 3 Klassen (79 Slots, Schwelle 7) werden NICHT gesperrt; 8 gleichartige schon
    z9 = {f"p{i}": [f"Preis veraltet (x{i}): Text 1 ≠ live 2"] for i in range(6)}
    z9.update({"k1": ["Produkt a nicht kaufbar/nicht veröffentlicht"], "k2": ["Produkt b nicht kaufbar/nicht veröffentlicht"], "d1": ["Produkt 5 doppelt belegt: Ware schon in x"]})
    g_, e_ = massen_klassen(z9, 79)
    ok(not g_ and len(e_) == 9, f"gemischte kleine Klassen gesperrt: {g_}")
    z8 = {f"p{i}": [f"Preis veraltet (x{i}): Text 1 ≠ live 2"] for i in range(8)}
    z8["k1"] = ["Produkt a nicht kaufbar/nicht veröffentlicht"]
    g_, e_ = massen_klassen(z8, 79)
    ok(len(g_) == 8 and list(e_) == ["k1"], f"grosse Klasse nicht gesperrt / kleine nicht frei: {len(g_)} {list(e_)}")
    # 27.12.2026: gleicher Film bei mehreren Produkten, gesperrte Reels
    rz_ = [{"id": "cjreel-A", "post_url": "metricool:478410541 fb:478410546"}, {"id": "cjreel-B", "post_url": "metricool:479543336"}, {"id": "cjreel-C", "post_url": ""}]
    sl2_ = {"ig": {"mc_ids": [478410541, 478410546]}, "yt": {"mc_ids": [479543336]}, "leer": {"mc_ids": []}, "fremd": {"mc_ids": [999999999]}}
    ok(reel_je_slot(sl2_, rz_) == {"ig": "cjreel-A", "yt": "cjreel-B"}, "reel_je_slot")
    fg_ = film_gruppen([("a", 1), ("b", 1.1), ("c", 5), ("d", 1.2)], lambda x, y: 1 - abs(x - y), 0.85)
    ok(fg_.get("a") == fg_.get("b") == fg_.get("d") and "c" not in fg_, "film_gruppen: a~b~d über Kette, c allein")
    fg_ = film_gruppen([("a", 1), ("m", 1.1), ("b", 1.2)], lambda x, y: 1 - abs(x - y), 0.85, nur={"a", "b"})
    ok(set(fg_) == {"a", "b"} and fg_["a"] == fg_["b"], "film_gruppen: verwandt über einen nicht geplanten Abdruck")
    ok(massen_klasse(["Reel gesperrt: Fremdmarke"]) == "Reel gesperrt" and massen_klasse(["Gleicher Film doppelt belegt: Ware schon in x"]) == "Gleicher Film", "massen_klasse Film")
    ok(massen_klasse([]) == "sonstige" and massen_klasse(["Planer-Status Fehler"]) == "Planer-Fehler", "massen_klasse")
    # 13. Handle-Ableitung aus dem Produkt-Ledger
    ok(produkt_neu({"a"}) is not None, "produkt_neu läuft")
    # 14. Prüfung 18.10. (Runde 2): Schlüssel der Produktliste → Handles (pid per Cache, kein Netz), name: ohne Urteil
    _PID_HANDLE["999"] = "testprodukt-a"
    ok(handles_aufloesen(["pid:999", "slug:foo-b", "name:kurzer-titel", "pid:abc"]) == ["foo-b", "testprodukt-a"], f"handles_aufloesen: {handles_aufloesen(['pid:999', 'slug:foo-b', 'name:kurzer-titel', 'pid:abc'])}")
    _PID_HANDLE.pop("999", None)
    # 15. produkt_neu nimmt pid:-Zeilen (Bild/Karussell) und slug:-Zeilen, keine Reel-IDs
    global produkt_zeilen
    alt_pz, produkt_zeilen = produkt_zeilen, lambda: {"pid:123", "slug:cjreel-9", "slug:echtes-produkt", "name:xx", "x"}
    pn = produkt_neu(set()); produkt_zeilen = alt_pz
    ok(sorted(pn) == ["pid:123", "echtes-produkt"] or sorted(pn) == sorted(["echtes-produkt", "pid:123"]), f"produkt_neu: {pn}")
    # 16. abgleichen: «reserviert» MIT später sichtbarem Planer-Eintrag (Anlegezeit nach reserviert_um) wird adoptiert, nicht freigegeben
    ein = {"id": 4711, "draft": False, "autoPublish": True, "providers": [{"network": "tiktok"}],
           "publicationDate": {"dateTime": "2099-01-01T09:00:00", "timezone": "Europe/Zurich"}, "creationDate": {"dateTime": "2098-12-31T12:00:00", "timezone": "Europe/Zurich"}}
    plan3 = {"slots": {"tiktok-y": {"format": "tiktok", "termin_utc": "2099-01-01T08:00:00Z", "status": "reserviert", "reserviert_um": "2098-12-31T10:50:00Z", "mc_ids": []}}}
    abgleichen(plan3, [ein], datetime(2098, 12, 31, 12, 30, tzinfo=UTC))
    ok(plan3["slots"]["tiktok-y"]["status"] == "geplant" and plan3["slots"]["tiktok-y"]["mc_ids"] == [4711], f"reservierter Slot nicht adoptiert: {plan3['slots']['tiktok-y']}")
    # 16b. 16.12.2026: Ersatz per PUT (neue Id, gleicher Termin) wird adoptiert; zwei Kandidaten am selben Termin = mehrdeutig → nichts
    _e1 = dict(ein, id=5001, providers=[{"network": "pinterest"}], pinterestData={"boardId": "x"})
    plan4 = {"slots": {"pin-z": {"format": "pin", "termin_utc": "2099-01-01T08:00:00Z", "status": "geplant", "mc_ids": [4000]}}}
    ersatz_adoptieren(plan4, [_e1], datetime(2098, 12, 31, 12, 30, tzinfo=UTC))
    ok(plan4["slots"]["pin-z"]["mc_ids"] == [5001], f"Ersatz nicht adoptiert: {plan4['slots']['pin-z']}")
    plan5 = {"slots": {"pin-z": {"format": "pin", "termin_utc": "2099-01-01T08:00:00Z", "status": "geplant", "mc_ids": [4000]}}}
    ersatz_adoptieren(plan5, [_e1, dict(_e1, id=5002)], datetime(2098, 12, 31, 12, 30, tzinfo=UTC))
    ok(plan5["slots"]["pin-z"]["mc_ids"] == [4000], f"mehrdeutiger Ersatz adoptiert: {plan5['slots']['pin-z']}")
    plan6 = {"slots": {"pin-z": {"format": "pin", "termin_utc": "2099-01-01T08:00:00Z", "status": "geplant", "mc_ids": [4000]}}}
    ersatz_adoptieren(plan6, [dict(_e1, providers=[{"network": "tiktok"}])], datetime(2098, 12, 31, 12, 30, tzinfo=UTC))
    ok(plan6["slots"]["pin-z"]["mc_ids"] == [4000], "Eintrag eines fremden Netzes darf nicht als Ersatz gelten")
    # 17. Shop nicht lesbar → Prüfer meldet «blind» (kein Löschen, aber sichtbar)
    global storefront
    alt_sf = storefront
    def _sf_aus(h): raise RuntimeError("test-ausfall")
    storefront = _sf_aus
    plan4 = {"slots": {"bild-z": {"format": "bild", "termin_utc": "2099-01-01T08:00:00Z", "status": "geplant", "mc_ids": [1], "handles": ["slug-x"]}}}
    b4 = befunde_fuer(plan4, [{"id": 1, "text": "luxestyle.ch/products/slug-x", "providers": [{"network": "instagram"}], "autoPublish": True}], datetime(2098, 12, 31, tzinfo=UTC))
    storefront = alt_sf
    ok("pruefer_shop_blind" in plan4 and not b4, f"Shop-Ausfall nicht sichtbar oder Fehlalarm: {plan4.get('pruefer_shop_blind')} {b4}")
    # 18. Bild-Slot ohne Link im Text: Produktschlüssel aus der abgehakten Queue-Zeile (post_url «metricool:<Id> …»)
    d2 = tempfile.mkdtemp(); os.makedirs(os.path.join(d2, "social"))
    with open(os.path.join(d2, "social", "posts_image.csv"), "w", encoding="utf-8") as f:
        f.write("id,scheduled_date,image_url,caption,platforms,status,posted_at,post_url\n"
                "kimi-ein-titel-15412945289601,2026-08-01,u,c,instagram,posted,t,metricool:111 instagram:https://x\n"
                "img-mein-handle-abc,2026-08-01,u,c,instagram,posted,t,metricool:222\n")
    alt_repo2 = REPO; globals()["REPO"] = d2
    try:
        ok(queue_handles("bild", [111]) == ["pid:15412945289601"], f"queue_handles pid: {queue_handles('bild', [111])}")
        ok(queue_handles("bild", [222]) == ["mein-handle-abc"], f"queue_handles img-: {queue_handles('bild', [222])}")
        ok(queue_handles("bild", [999]) == [] and queue_handles("tiktok", [111]) == [], "queue_handles: unbekannt/anderes Format muss leer sein")
    finally:
        globals()["REPO"] = alt_repo2
    # 19. Strang E (19.10.2026) — Produkt aus dem Medienname, Doppelbelegung nach Produkt-ID, Prüfer-Stand. Alles mit Fake-Daten, ohne Netz.
    ok(handle_aus_medium("https://raw.githubusercontent.com/o/r/b/social/instagram/windschutzjacke-623700/01.jpg?v=1") == "windschutzjacke-623700", "Karussell-Ordner → Handle")
    ok(handle_aus_medium("https://raw.githubusercontent.com/o/r/b/social/stories/story_plusch-eule-fga85736.jpg") == "plusch-eule-fga85736", "Story-Datei → Handle")
    ok(handle_aus_medium("https://cdn.shopify.com/s/files/1/x/files/reel_2408090656421601600.mp4?v=1") == "", "Reel-Name verrät keinen Handle")
    ok(handle_aus_medium("https://static.metricool.com/planner/202610/6227837-file-18018407374559714335.jpeg") == "", "Metricool-Kopie verrät keinen Handle")
    ok(handle_aus_medium("") == "" and handle_aus_medium("https://x/y/01.jpg") == "y", "leer/Randfälle")
    _alt = {k: globals()[k] for k in ("storefront", "medium_ok", "planer_lesen", "plan_laden", "pause_handles")}
    _alt_tok, _alt_pid = W.token, dict(_PID_HANDLE)
    nan = float("nan")
    SHOP = {"windschutzjacke-623700": (True, 29.9, 29.9, "111"), "freizeitjacke-616400": (True, 20.0, 20.0, "222"),
            "anderes-produkt-123456": (True, 9.9, 9.9, "333"), "zweimal-777777": (True, 5.9, 5.9, "444")}
    globals()["storefront"] = lambda hs: {h: SHOP.get(h, (False, nan, nan, "")) for h in hs}
    globals()["medium_ok"] = lambda u: True
    globals()["pause_handles"] = lambda: {}
    _PID_HANDLE["333"] = "anderes-produkt-123456"
    def _e(i, netze_, text="", media=(), pin=""):
        d = {"id": i, "draft": False, "autoPublish": True, "text": text, "media": list(media), "providers": [{"network": n} for n in netze_]}
        if pin:
            d["pinterestData"] = {"pinLink": pin}
        return d
    RAW = "https://raw.githubusercontent.com/o/r/b/social/"
    sl = lambda fmt, t, mc, handles=None: {"format": fmt, "termin_utc": t, "status": "geplant", "mc_ids": mc, "handles": handles or []}
    plan5 = {"slots": {
        "tiktok-a": sl("tiktok", "2098-12-31T08:00:00Z", [10]),                      # läuft schon (Termin vor «jetzt»): Anker
        "pin-b": sl("pin", "2099-01-05T14:40:00Z", [11]),                            # dieselbe Ware wie tiktok-a → zurück
        "pin-c": sl("pin", "2099-01-02T14:40:00Z", [12]),                            # dieselbe Ware wie karussell-d → der billigere Pin geht
        "karussell-d": sl("karussell", "2099-01-04T20:15:00Z", [13], ["windschutzjacke"]),   # Ledger-Schlüssel gekürzt, Handle nur im Ordner
        "bild-e": sl("bild", "2099-01-03T08:00:00Z", [14, 15], ["pid:333"]),         # IG + Threads-Zwilling: ein Slot, kein Doppel
        "story-f": sl("story", "2099-01-03T10:00:00Z", [16]),                        # Story mit Ware von tiktok-a: eigene Fläche, kein Doppel
        "tiktok-g": sl("tiktok", "2099-01-06T08:00:00Z", [17]),
        "tiktok-h": sl("tiktok", "2099-01-07T08:00:00Z", [18]),                      # gleichwertig, später → zurück
        "karussell-i": sl("karussell", "2099-01-08T20:15:00Z", [19], ["unbekanntes-set"]),   # Shop kennt nichts → «ohne Urteil», kein Befund
    }}
    planer5 = [
        _e(10, ["tiktok"], "Jacke 🔗 luxestyle.ch/products/freizeitjacke-616400"),
        _e(11, ["pinterest"], "Jacke", pin="https://luxestyle.ch/products/freizeitjacke-616400?utm_source=pinterest"),
        _e(12, ["pinterest"], "Windjacke", pin="https://luxestyle.ch/products/windschutzjacke-623700?utm_source=pinterest"),
        _e(13, ["instagram"], "Windjacke · CHF 29.90\nJetzt im Shop – Link in Bio", media=[RAW + "instagram/windschutzjacke-623700/01.jpg", RAW + "instagram/windschutzjacke-623700/02.jpg"]),
        _e(14, ["instagram"], "Mini · CHF 9.90 Link in Bio"),
        _e(15, ["threads"], "Mini · CHF 9.90 luxestyle.ch/products/anderes-produkt-123456?utm_source=threads"),
        _e(16, ["instagram", "facebook"], "", media=[RAW + "stories/story_freizeitjacke-616400.jpg"]),
        _e(17, ["tiktok"], "luxestyle.ch/products/zweimal-777777"),
        _e(18, ["tiktok"], "luxestyle.ch/products/zweimal-777777"),
        _e(19, ["instagram"], "Set", media=[RAW + "instagram/unbekanntes-set/01.jpg"]),
    ]
    jt5 = datetime(2098, 12, 31, 12, 0, tzinfo=UTC)
    try:
        b5 = befunde_fuer(plan5, planer5, jt5)
        ok(sorted(b5) == ["pin-b", "pin-c", "tiktok-h"], f"Doppelbelegung: erwarte pin-b, pin-c, tiktok-h — habe {sorted(b5)}: {b5}")
        ok(all("doppelt belegt" in g for n in ("pin-b", "pin-c", "tiktok-h") for g in b5.get(n, [])), f"Grund «doppelt belegt» fehlt: {b5}")
        ok("karussell-d" not in b5 and "story-f" not in b5 and "bild-e" not in b5 and "tiktok-a" not in b5 and "tiktok-g" not in b5, f"Falschalarm: {b5}")
        ok(plan5.get("pruefer_ohne_urteil") == ["karussell-i"], f"Slots ohne Urteil: erwarte ['karussell-i'], habe {plan5.get('pruefer_ohne_urteil')}")
        # Kanarienvogel Blindheit: ist die Ware weg, MUSS auch der Karussell-Slot beanstandet werden (vorher kein Urteil: Ledger «windschutzjacke» ≠ Handle)
        SHOP["windschutzjacke-623700"] = (False, 29.9, 29.9, "111")
        b6 = befunde_fuer(plan5, planer5, jt5)
        ok(any("nicht kaufbar" in g for g in b6.get("karussell-d", [])), f"Karussell-Slot blieb blind: {b6.get('karussell-d')}")
        ok(any("nicht kaufbar" in g for g in b6.get("pin-c", [])), f"Pin über Link nicht beanstandet: {b6.get('pin-c')}")
        SHOP["windschutzjacke-623700"] = (True, 29.9, 29.9, "111")
        # Anker, der ohnehin zurückgezogen wird, taugt nicht als Anker: dann bleibt der andere
        d_ = doppel_befunde(plan5, {"pin-c": {"111"}, "karussell-d": {"111"}}, jt5, ausser={"karussell-d"})
        ok("pin-c" not in d_, f"Anker karussell-d fällt aus, pin-c muss bleiben: {d_}")
        ok(doppel_befunde(plan5, {"pin-c": {"111"}, "karussell-d": {"222"}}, jt5) == {}, "verschiedene Waren dürfen kein Befund sein")
        ok(doppel_befunde(plan5, {"story-f": {"222"}, "tiktok-a": {"222"}}, jt5) == {}, "Story zählt nicht")
        # 19b. Anker-Regel (Prüfung 19.10.): ein schon gelaufener Slot bleibt IMMER, auch wenn er weniger wert ist als der künftige — nur der künftige geht.
        # Ohne diesen Fall (Anker = zugleich höchster Wert) blieb die Grenze «läuft schon / in < 10 min» ungeprüft.
        sl_ = lambda fmt, t_: {"format": fmt, "termin_utc": t_, "status": "geplant", "mc_ids": [1], "handles": []}
        d_ = doppel_befunde({"slots": {"pin-lauf": sl_("pin", "2098-12-31T11:00:00Z"), "tiktok-z": sl_("tiktok", "2099-01-02T08:00:00Z")}}, {"pin-lauf": {"1"}, "tiktok-z": {"1"}}, jt5)
        ok(sorted(d_) == ["tiktok-z"] and "pin-lauf" in d_["tiktok-z"][0], f"gelaufener Pin ist Anker, der künftige TikTok muss gehen: {d_}")
        # Grenze: Termin = jetzt+10 min zählt als laufend (Anker, die Prüfung nimmt ihn mit > 10 min auch nicht mehr als «zukünftig»), jetzt+11 min ist noch zurückziehbar
        d_ = doppel_befunde({"slots": {"pin-x": sl_("pin", "2098-12-31T12:10:00Z"), "tiktok-z": sl_("tiktok", "2099-01-02T08:00:00Z")}}, {"pin-x": {"1"}, "tiktok-z": {"1"}}, jt5)
        ok(sorted(d_) == ["tiktok-z"], f"Termin genau jetzt+10 min muss Anker sein: {d_}")
        d_ = doppel_befunde({"slots": {"pin-x": sl_("pin", "2098-12-31T12:11:00Z"), "tiktok-z": sl_("tiktok", "2099-01-02T08:00:00Z")}}, {"pin-x": {"1"}, "tiktok-z": {"1"}}, jt5)
        ok(sorted(d_) == ["pin-x"], f"Termin jetzt+11 min ist noch zurückziehbar, der Pin (billiger) geht: {d_}")
        # 19c. Anker NUR über den rohen «pid:»-Schlüssel (gelaufener Bild-Slot ohne ableitbaren Handle) + künftiger Pin mit derselben Ware (Shop-ID 333)
        plan_h = {"slots": {"bild-lauf": sl("bild", "2098-12-31T09:00:00Z", [20], ["pid:333"]), "pin-neu": sl("pin", "2099-01-05T14:40:00Z", [21])}}
        planer_h = [_e(21, ["pinterest"], "Mini", pin="https://luxestyle.ch/products/anderes-produkt-123456?utm_source=pinterest")]
        b_h = befunde_fuer(plan_h, planer_h, jt5)
        ok(sorted(b_h) == ["pin-neu"] and "doppelt belegt" in b_h["pin-neu"][0], f"Anker über rohen pid:-Schlüssel nicht erkannt: {b_h}")
        # 19d. Prüfer-Schlüssel gelten je Lauf neu: Urteil da → «ohne Urteil» weg, Shop wieder lesbar → «blind» weg (sonst bliebe die Meldung ewig stehen)
        plan5["pruefer_shop_blind"] = "2026-10-19T00:00:00Z alt"
        SHOP["unbekanntes-set"] = (True, 5.0, 5.0, "555")
        befunde_fuer(plan5, planer5, jt5)
        ok("pruefer_ohne_urteil" not in plan5 and "pruefer_shop_blind" not in plan5, f"alte Prüfer-Schlüssel blieben stehen: {plan5.get('pruefer_ohne_urteil')} / {plan5.get('pruefer_shop_blind')}")
        SHOP.pop("unbekanntes-set", None)
        # 19e. Kein Handle ableitbar (Metricool-Kopie als Medium, kein Link): der Prüfer ist für ALLE Slots blind und SAGT es — kein Storefront-Aufruf, kein stilles «ok»
        def _kein_aufruf(h): raise AssertionError("storefront ohne Handles gerufen")
        globals()["storefront"] = _kein_aufruf
        mk_ = "https://static.metricool.com/planner/202610/1-file-1.jpeg"
        plan_k = {"slots": {"bild-k": sl("bild", "2099-01-02T08:00:00Z", [30]), "story-k": sl("story", "2099-01-03T08:00:00Z", [31])}}
        b_k = befunde_fuer(plan_k, [_e(30, ["instagram"], "Nur Text", media=[mk_]), _e(31, ["instagram"], "", media=[mk_])], jt5)
        ok(b_k == {} and plan_k.get("pruefer_ohne_urteil") == ["bild-k", "story-k"] and "pruefer_shop_blind" not in plan_k, f"Blindheit ohne ableitbare Handles stumm: {b_k} {plan_k.get('pruefer_ohne_urteil')}")
        plan_k["pruefer_stand"] = iso(jetzt()); plan_k["stand"] = iso(jetzt())
        ok("ℹ️ 2 Slot(s) ohne prüfbares Produkt" in zeile(plan_k, regeln), f"Zeile meldet die Blindheit nicht: {zeile(plan_k, regeln)}")
        # pruefen() vermerkt den Lauf (ohne Netz, ohne Schreiben: SCHARF ist im Selbsttest aus)
        import contextlib, io
        P5 = copy.deepcopy(plan5)
        globals()["planer_lesen"] = lambda: planer5
        globals()["plan_laden"] = lambda pfad=PLAN: P5
        W.token = lambda: "test"
        with contextlib.redirect_stdout(io.StringIO()):
            rc5 = pruefen()
        ok(rc5 == 0 and P5.get("pruefer_stand", "")[:4] == "2026", f"pruefen() vermerkt den Lauf nicht: rc={rc5} stand={P5.get('pruefer_stand')}")
    except Exception as e:
        ok(False, f"Test Strang E abgebrochen: {type(e).__name__}: {str(e)[:160]}")
    finally:
        globals().update(_alt)
        W.token = _alt_tok
        _PID_HANDLE.clear(); _PID_HANDLE.update(_alt_pid)
    # zeile(): Prüfer lange still → ⚠️; frisch → still; nie gelaufen → ℹ️; ohne Geplantes → nichts
    def _pz(**kw):
        return {"version": 1, "stand": iso(jetzt()), "slots": {"tiktok-z": {"format": "tiktok", "termin_utc": "2099-01-01T08:00:00Z", "status": "geplant", "mc_ids": [1], "handle": "x"}}, **kw}
    ok("PRÜFER seit 8 h" in zeile(_pz(pruefer_stand=iso(jetzt() - timedelta(hours=8))), regeln), "8 h ohne Prüferlauf muss auffallen")
    ok("PRÜFER" not in zeile(_pz(pruefer_stand=iso(jetzt() - timedelta(hours=1))), regeln), "1 h alter Prüferlauf darf nicht warnen")
    ok("noch kein Lauf vermerkt" in zeile(_pz(), regeln), "fehlender Prüferstand muss als Info erscheinen")
    ok("PRÜFER" not in zeile({"version": 1, "stand": iso(jetzt()), "slots": {}}, regeln), "ohne Geplantes keine Prüfer-Meldung")
    _st = {"format": "story", "termin_utc": "2099-01-01T08:00:00Z", "status": "geplant", "mc_ids": [1]}
    ok("ohne prüfbares Produkt" in zeile({"version": 1, "stand": iso(jetzt()), "slots": {"story-z": _st}}, regeln), "ohne Prüferlauf zählt die grobe Schätzung (Story ohne Schlüssel)")
    ok("ohne prüfbares Produkt" not in zeile({"version": 1, "stand": iso(jetzt()), "pruefer_stand": iso(jetzt()), "slots": {"story-z": _st}}, regeln), "nach dem Prüferlauf zählt nur sein Urteil (Story-Handle steht im Medienname)")
    ok("ℹ️ 1 Slot(s) ohne prüfbares Produkt" in zeile(_pz(pruefer_stand=iso(jetzt()), pruefer_ohne_urteil=["tiktok-z", "weg-0"]), regeln), "pruefer_ohne_urteil muss zählen (nur noch geplante Zukunft)")
    # 20. Die ECHTE storefront() (Prüfung 19.10.: Test 19 ersetzt sie durch ein Lambda, die Produkt-ID-Gewinnung lief nie): gefälschtes urlopen, kein Netz.
    # Der Fake liefert «id» nur, wenn die Abfrage sie verlangt — fällt sie aus der Abfrage, fehlt sie im Ergebnis.
    import io as io_
    aufrufe = []
    def _urlopen_fake(req, timeout=None):
        q = json.loads(req.data)["query"]
        aufrufe.append(q)
        antw = {}
        for k, h, felder in re.findall(r'(a\d+): product\(handle:"([^"]+)"\)\{ (.*?)priceRange', q):
            if h.startswith("weg-"):
                antw[k] = None
                continue
            pr = {"availableForSale": not h.startswith("aus-"), "priceRange": {"minVariantPrice": {"amount": "9.90"}, "maxVariantPrice": {"amount": "19.90"}}}
            if re.search(r"\bid\b", felder):
                pr["id"] = "gid://shopify/Product/" + re.sub(r"\D", "", h)
            antw[k] = pr
        return io_.BytesIO(json.dumps({"data": antw}).encode())
    alt_urlopen = urllib.request.urlopen
    urllib.request.urlopen = _urlopen_fake
    try:
        r_sf = storefront(["da-12345", "weg-1", "aus-777"])
        ok(r_sf.get("da-12345") == (True, 9.9, 19.9, "12345"), f"storefront: Produkt-ID/Preis falsch: {r_sf.get('da-12345')}")
        ok(r_sf.get("aus-777", (None,))[0] is False and r_sf["aus-777"][3] == "777", f"storefront: nicht kaufbar muss die ID trotzdem tragen: {r_sf.get('aus-777')}")
        ok(r_sf.get("weg-1", (None,))[0] is False and r_sf["weg-1"][1] != r_sf["weg-1"][1] and r_sf["weg-1"][3] == "", f"storefront: fehlendes Handle = (False, nan, nan, ''): {r_sf.get('weg-1')}")
        aufrufe.clear()
        viele = {h: v for h, v in storefront([f"da-{i}" for i in range(1, 46)]).items()}
        ok(len(aufrufe) == 3 and all(viele[f"da-{i}"][3] == str(i) for i in range(1, 46)), f"storefront: 45 Handles → 3 Abfragen mit je eigener ID; habe {len(aufrufe)} Abfragen")
    except Exception as e:
        ok(False, f"Test storefront abgebrochen: {type(e).__name__}: {str(e)[:160]}")
    finally:
        urllib.request.urlopen = alt_urlopen
    # 21. plan_speichern führt auch die Kopf-Schlüssel zusammen (Prüfung 19.10.): Prüfer-Stand/-Urteil überleben einen späteren Plan-Lauf mit älterer Kopie,
    # ein vom Prüfer gelöschter Schlüssel kommt nicht zurück, eigene Kopf-Änderungen und Slot-Änderungen des Plan-Laufs gelten weiter.
    alt_sperre, dp = PLAN_SPERRE, tempfile.mkdtemp()
    globals()["PLAN_SPERRE"] = os.path.join(dp, "l.lock")
    try:
        pf2 = os.path.join(dp, "plan.json")
        sl2 = lambda: {"format": "tiktok", "termin_utc": "2099-01-01T08:00:00Z", "status": "geplant", "mc_ids": [1], "handles": []}
        json.dump({"version": 1, "stand": "2026-10-19T10:00:00Z", "pruefer_sperre": "2026-10-19T09:00:00Z alt", "slots": {"a": sl2(), "b": sl2()}}, open(pf2, "w"))
        lauf_k, pruefer_k = plan_laden(pf2), plan_laden(pf2)   # beide laden VOR dem Speichern des anderen
        pruefer_k["pruefer_stand"] = "2026-10-19T12:00:00Z"; pruefer_k["pruefer_ohne_urteil"] = ["a"]; pruefer_k.pop("pruefer_sperre")
        plan_speichern(pruefer_k, pf2)
        lauf_k["slots"]["b"]["grund"] = "x"; lauf_k["abgleich_sperre"] = "2026-10-19T12:30:00Z neu"
        plan_speichern(lauf_k, pf2)
        res = json.load(open(pf2, encoding="utf-8"))
        ok(res.get("pruefer_stand") == "2026-10-19T12:00:00Z" and res.get("pruefer_ohne_urteil") == ["a"], f"Prüfer-Schlüssel gingen beim Speichern des Plan-Laufs verloren: { {k: v for k, v in res.items() if k.startswith('pruefer_')} }")
        ok("pruefer_sperre" not in res, f"vom Prüfer gelöschter Schlüssel kehrte zurück: {res.get('pruefer_sperre')}")
        ok(res.get("abgleich_sperre") == "2026-10-19T12:30:00Z neu", "eigene Kopf-Änderung des Plan-Laufs ging verloren")
        ok(res["slots"]["b"].get("grund") == "x" and set(res["slots"]) == {"a", "b"}, "Slot-Änderung des Plan-Laufs ging verloren")
        ok("_basis" not in res and "_basis_kopf" not in res, "Hilfsschlüssel stehen in der Plan-Datei")
        ok(lauf_k.get("pruefer_stand") == "2026-10-19T12:00:00Z", "die Kopie des Plan-Laufs kennt den zusammengeführten Prüfer-Stand nicht (nächster Speichervorgang würde ihn wieder löschen)")
        lauf_k["slots"]["a"]["grund"] = "y"
        plan_speichern(lauf_k, pf2)   # zweiter Speichervorgang desselben Prozesses
        ok(json.load(open(pf2, encoding="utf-8")).get("pruefer_stand") == "2026-10-19T12:00:00Z", "zweiter Speichervorgang löschte den Prüfer-Stand")
        # Kanarienvogel: wird ein Kopf-Schlüssel von BEIDEN geändert, gewinnt der spätere Schreiber (wie bei Slots)
        pruefer_k["pruefer_stand"] = "2026-10-19T14:00:00Z"
        plan_speichern(pruefer_k, pf2)
        ok(json.load(open(pf2, encoding="utf-8")).get("pruefer_stand") == "2026-10-19T14:00:00Z", "eigene Änderung eines Kopf-Schlüssels muss gelten")
        lauf_k["slots"]["a"]["grund"] = "z"
        plan_speichern(lauf_k, pf2)   # der Plan-Lauf hat 14:00 nicht geändert (seine Kopie steht auf 12:00) → der neuere Stand des Prüfers bleibt
        ok(json.load(open(pf2, encoding="utf-8")).get("pruefer_stand") == "2026-10-19T14:00:00Z", "nach dem eigenen Speichern gilt die Kopie als unverändert: der neuere Prüfer-Stand muss bleiben")
    except Exception as e:
        ok(False, f"Test Kopf-Zusammenführung abgebrochen: {type(e).__name__}: {str(e)[:160]}")
    finally:
        globals()["PLAN_SPERRE"] = alt_sperre
        shutil.rmtree(dp, ignore_errors=True)
    # 23. 21.12.2026 (dropship/METRICOOL-AUTOMATIK-2112.md): Rasterwahl aus dem Metricool-Schnappschuss + Tageskappe — jede Schutzbedingung mit eigenem Fall
    _alt_mz, _alt_rh = MZ, raster_heute
    r_okt = {**regeln_r, "fenster_ende_utc": "rollend", "sperrfenster": {"youtube": [["05:00", "09:05"]]}}
    jk = datetime(2026, 12, 21, 17, 40, tzinfo=UTC)
    try:
        _okt_frei = {**r_okt["raster"], "youtube": [z for z in r_okt["raster"]["youtube"] if z != "07:20"]}   # Prüfer 21.12.: 07:20 liegt im Sperrfenster
        ok(raster_heute(r_okt, jk) == _okt_frei, f"Rasterwahl: Schnappschuss fehlt → Raster aus vorlauf_regeln.json ohne Zeit im Sperrfenster: {raster_heute(r_okt, jk)}")
        if MZ is None:
            ok(False, "metricool_zeiten.py nicht importierbar — der Vorlauf plant nur nach vorlauf_regeln.json")
        else:
            ZEITEN_PFAD = os.path.join(_zeiten_tmp, "schnappschuss.json")
            with open(ZEITEN_PFAD, "w", encoding="utf-8") as _f:
                json.dump(MZ.beispiel_schnappschuss("2026-12-21T17:00:00Z"), _f)
            _rh = raster_heute(r_okt, jk)
            ok(_rh["youtube"] == ["10:05", "16:05"] and _rh["reel_igfb"] == ["12:15", "18:15"] and _rh["tiktok"] == r_okt["raster"]["tiktok"]
               and _rh["pin"] == r_okt["raster"]["pin"], f"Rasterwahl: frischer Schnappschuss → seine Zeiten, Rest wie vorlauf_regeln.json: {_rh}")
            ok(raster_heute(r_okt, jk + timedelta(days=11)) == {**r_okt["raster"], "youtube": ["10:05", "16:05"]},
               f"Rasterwahl: Schnappschuss 11 T alt → Raster aus vorlauf_regeln.json, YouTube 07:20 (Sperrfenster) → Entscheid-Zeit 10:05: {raster_heute(r_okt, jk + timedelta(days=11))}")

            class _Kaputt:
                @staticmethod
                def raster_fuer_planung(*a, **k):
                    raise RuntimeError("test")
            MZ = _Kaputt
            try:
                ok(raster_heute(r_okt, jk) == _okt_frei, "Rasterwahl: Fehler im Modul → Rückfall (ohne Zeit im Sperrfenster)")
            except Exception as e:
                ok(False, f"Rasterwahl: Fehler im Modul schlägt durch ({type(e).__name__}) — der Vorlauf würde abbrechen")
            MZ = None
            ok(raster_heute(r_okt, jk) == _okt_frei, "Rasterwahl: Modul fehlt → Rückfall (ohne Zeit im Sperrfenster)")
            MZ = _alt_mz
        neu_r = {**r_okt["raster"], "youtube": ["10:05", "16:05"], "reel_igfb": ["12:15", "18:15"]}
        raster_heute = lambda r, j: r["raster"]   # Phase 1: Plan nach dem alten Raster
        p_alt = {"slots": dict(slots_erzeugen(r_okt, jk, [], {"slots": {}})[0])}
        raster_heute = lambda r, j: neu_r         # Phase 2: einen Tag später umgestellt
        n2, _ = slots_erzeugen(r_okt, jk + timedelta(days=1), [], copy.deepcopy(p_alt))
        _je = Counter((s_["format"], von_iso(s_["basis_utc"]).astimezone(TZ).date()) for s_ in list(p_alt["slots"].values()) + [s_ for _, s_ in n2])
        _zu_viel = {f"{k[0]} {k[1]}": v for k, v in _je.items() if v > len(neu_r.get(k[0], []))}
        ok(not _zu_viel, f"Tageskappe: nach der Umstellung mehr Slots als Rasterzeiten an {_zu_viel}")
        _neu_zeiten = {(s_["format"], von_iso(s_["basis_utc"]).astimezone(TZ).strftime("%d.%m. %H:%M")) for _, s_ in n2}
        ok(("youtube", "29.12. 10:05") in _neu_zeiten and ("youtube", "29.12. 07:20") not in _neu_zeiten and ("reel_igfb", "28.12. 18:15") in _neu_zeiten,
           f"neue Tage bekommen die neuen Zeiten (YouTube 29.12. 10:05, Reel 28.12. 18:15 neben dem vorhandenen 12:15): {sorted(_neu_zeiten)[:12]}")
        _t07 = datetime(2026, 12, 30, 7, 20, tzinfo=TZ).astimezone(UTC)
        _slot = lambda t: {"format": "youtube", "termin_utc": iso(t), "basis_utc": iso(t), "status": "geplant", "versuche": 0, "mc_ids": [1]}
        n3, _ = slots_erzeugen(r_okt, datetime(2026, 12, 23, 18, 0, tzinfo=UTC), [], {"slots": {"yt-a": _slot(_t07)}})
        _yt30 = sorted(von_iso(s_["basis_utc"]).astimezone(TZ).strftime("%H:%M") for _, s_ in n3
                       if s_["format"] == "youtube" and von_iso(s_["basis_utc"]).astimezone(TZ).date() == _t07.astimezone(TZ).date())
        ok(_yt30 == ["16:05"], f"Zuordnung: ein Tag mit YouTube 07:20 bekommt nach der Umstellung 16:05, nicht 10:05: {_yt30}")
        _t08 = datetime(2026, 12, 30, 8, 0, tzinfo=TZ).astimezone(UTC)
        n4, _ = slots_erzeugen(r_okt, datetime(2026, 12, 23, 18, 0, tzinfo=UTC), [], {"slots": {"yt-a": _slot(_t07), "yt-b": _slot(_t08)}})
        _yt30b = [s_ for _, s_ in n4 if s_["format"] == "youtube" and von_iso(s_["basis_utc"]).astimezone(TZ).date() == _t07.astimezone(TZ).date()]
        ok(not _yt30b, f"Tageskappe: zwei vorhandene Slots (07:20, 08:00) → kein dritter: {[s_['basis_utc'] for s_ in _yt30b]}")
    except Exception as e:
        ok(False, f"Test 23 abgebrochen: {type(e).__name__}: {str(e)[:160]}")
    finally:
        MZ, raster_heute = _alt_mz, _alt_rh
        ZEITEN_PFAD = None
        shutil.rmtree(_zeiten_tmp, ignore_errors=True)
    # 24. 21.12.2026 (Prüfer, dropship/METRICOOL-AUTOMATIK-2112.md): «Rückfall plant nie 05:00–09:05». In JEDEM Rückfall (Schnappschuss fehlt, 11 T alt,
    # ungültig, YouTube-Raster verworfen, Modul scheitert, Modul fehlt) und bei einem Raster am Modul vorbei entsteht kein YouTube-Slot im Sperrfenster;
    # trägt der Schnappschuss einen Entscheid, nimmt der Rückfall dessen Zeit (10:05, 2 je Tag), sonst bleibt nur 16:05. Dazu die Tageskappe: Zuordnung
    # nach Rasterplatz (basis_utc, nicht dem verschobenen Termin) und Zählung der Slots desselben Laufs.
    _t24 = tempfile.mkdtemp()
    _alt_mz24, _alt_rh24 = MZ, raster_heute
    r24 = {**regeln_r, "fenster_ende_utc": "rollend", "sperrfenster": {"youtube": [["05:00", "09:05"]]}}
    j24 = datetime(2026, 12, 21, 18, 30, tzinfo=UTC)

    def _yt24(slots_):
        im_, je_ = [], {}
        for _, s_ in slots_:
            if s_["format"] == "youtube":
                l_ = von_iso(s_["termin_utc"]).astimezone(TZ)
                je_.setdefault(l_.date(), []).append(l_.strftime("%H:%M"))
                if 5 * 60 <= l_.hour * 60 + l_.minute < 9 * 60 + 5:
                    im_.append(l_.strftime("%d.%m. %H:%M"))
        return im_, je_

    class _Kaputt24:
        @staticmethod
        def raster_fuer_planung(*a, **k):
            raise RuntimeError("test")
    try:
        if MZ is None:
            ok(False, "24: metricool_zeiten.py nicht importierbar")
        else:
            _g24 = MZ.beispiel_schnappschuss("2026-12-21T17:00:00Z")
            _yt_weg = copy.deepcopy(_g24)
            _yt_weg["raster"]["youtube"] = ["10:05", "13:05", "16:05"]
            for i_, (name_, snap_, j_, modul_, soll_) in enumerate((
                    ("Schnappschuss fehlt", None, j24, "echt", ["16:05"]),
                    ("Schnappschuss 11 T alt", _g24, j24 + timedelta(days=11), "echt", ["10:05", "16:05"]),
                    ("Schnappschuss ungültig (fremde Marke)", {**_g24, "marke": "6394001"}, j24, "echt", ["10:05", "16:05"]),
                    ("YouTube-Raster verworfen (3 Zeiten)", _yt_weg, j24, "echt", ["10:05", "16:05"]),
                    ("Modul scheitert", _g24, j24, "kaputt", ["16:05"]),
                    ("Modul fehlt", _g24, j24, "fehlt", ["16:05"]),
                    ("Raster am Modul vorbei (07:20)", _g24, j24, "vorbei", ["16:05"]))):
                ZEITEN_PFAD = os.path.join(_t24, f"s{i_}.json")
                if snap_ is not None:
                    with open(ZEITEN_PFAD, "w", encoding="utf-8") as _f:
                        json.dump(snap_, _f)
                MZ = {"echt": _alt_mz24, "vorbei": _alt_mz24, "kaputt": _Kaputt24, "fehlt": None}[modul_]
                raster_heute = (lambda r, j: r["raster"]) if modul_ == "vorbei" else _alt_rh24
                n24, _ = slots_erzeugen(r24, j_, [], {"slots": {}}, nur={"youtube"})
                im24, je24 = _yt24(n24)
                voll24 = sum(1 for v in je24.values() if sorted(v) == soll_)
                ok(not im24 and voll24 >= 6 and all(set(v) <= set(soll_) for v in je24.values()),
                   f"24 Rückfall «{name_}»: YouTube nie 05:00–09:05 (im Fenster: {im24[:3]}), je Tag {soll_} (volle Tage {voll24}): {sorted(je24.items())[:3]}")
                MZ, raster_heute = _alt_mz24, _alt_rh24
            MZ = None
            ok(raster_heute(r24, j24).get("youtube") == ["16:05"], f"24 Modul fehlt: raster_heute ohne Zeit im Sperrfenster: {raster_heute(r24, j24).get('youtube')}")
            MZ = _alt_mz24
            # Versatz ins Fenster: Rasterzeit 09:25 liegt draussen, ein fremder YouTube-Post 10:15 sperrt 0/+20/−20/+40/+60 — nur −40 (08:45) wäre frei, liegt im Fenster
            raster_heute = lambda r, j: {"youtube": ["09:25", "16:05"]}
            _fremd = {"id": 9, "draft": False, "publicationDate": {"dateTime": "2026-12-23T10:15:00", "timezone": "Europe/Zurich"}, "providers": [{"network": "youtube"}]}
            n24v, _ = slots_erzeugen(r24, j24, [_fremd], {"slots": {}}, nur={"youtube"})
            im24v, je24v = _yt24(n24v)
            ok(not im24v and je24v.get(datetime(2026, 12, 23).date()) == ["16:05"] and "09:25" in je24v.get(datetime(2026, 12, 24).date(), []),
               f"24 Versatz ins Sperrfenster: 23.12. bleibt bei 16:05, 24.12. hat 09:25 (im Fenster: {im24v}): {sorted(je24v.items())[:4]}")
            # Tageskappe nach Rasterplatz: Slot mit Rasterplatz 10:05, Termin um +60 auf 11:05 verschoben → 11:35 ist frei, nicht «belegt»
            raster_heute = lambda r, j: {"youtube": ["10:05", "11:35"]}
            _b = datetime(2026, 12, 30, 10, 5, tzinfo=TZ).astimezone(UTC)
            _v = {"format": "youtube", "termin_utc": iso(_b + timedelta(minutes=60)), "basis_utc": iso(_b), "status": "geplant", "versuche": 0, "mc_ids": [1]}
            n24b, _ = slots_erzeugen(r24, datetime(2026, 12, 23, 18, 0, tzinfo=UTC), [], {"slots": {"yt-v": _v}}, nur={"youtube"})
            _d30 = [von_iso(s_["basis_utc"]).astimezone(TZ).strftime("%H:%M") for _, s_ in n24b if von_iso(s_["basis_utc"]).astimezone(TZ).date() == _b.astimezone(TZ).date()]
            ok(_d30 == ["11:35"], f"Tageskappe ordnet vorhandene Slots nach dem Rasterplatz (basis_utc), nicht nach dem verschobenen Termin: {_d30}")
            # Tageskappe zählt die Slots DESSELBEN Laufs: TikTok 3 Rasterzeiten, 2 vorhandene nahe 08:05 → genau 1 neuer (nicht 2)
            raster_heute = lambda r, j: {"tiktok": ["08:05", "13:05", "20:05"]}
            _tt = lambda hh, mm: {"format": "tiktok", "termin_utc": iso(datetime(2026, 12, 29, hh, mm, tzinfo=TZ).astimezone(UTC)),
                                  "basis_utc": iso(datetime(2026, 12, 29, hh, mm, tzinfo=TZ).astimezone(UTC)), "status": "geplant", "versuche": 0, "mc_ids": [1]}
            n24k, _ = slots_erzeugen(r24, datetime(2026, 12, 23, 18, 0, tzinfo=UTC), [], {"slots": {"tt-a": _tt(8, 5), "tt-b": _tt(8, 45)}}, nur={"tiktok"})
            _d30k = [s_ for _, s_ in n24k if von_iso(s_["basis_utc"]).astimezone(TZ).date() == datetime(2026, 12, 29).date()]   # ganzer Tag im Fenster (Ende 30.12. 19:00)
            ok(len(_d30k) == 1, f"Tageskappe zählt die in diesem Lauf angelegten Slots mit (3 Rasterzeiten, 2 vorhanden → 1 neu): {[s_['basis_utc'] for s_ in _d30k]}")
    except Exception as e:
        ok(False, f"Test 24 abgebrochen: {type(e).__name__}: {str(e)[:160]}")
    finally:
        MZ, raster_heute = _alt_mz24, _alt_rh24
        ZEITEN_PFAD = None
        shutil.rmtree(_t24, ignore_errors=True)
    # 25. 21.12.2026 (Prüfer, zweite Runde): «ein wieder geöffneter Slot im Sperrfenster wird nie im Fenster bedient». Ein offener Slot im Fenster wird auf
    # die Entscheid-Zeit desselben Tages umgesetzt (Tageskappe, Konflikt, Abstand, Ziel nie im Fenster) oder bleibt liegen; bedienbar() und poster_aufruf()
    # lassen ihn im Fenster nie zum Poster. Dazu die Fensterkanten von _sperr_netz ([von, bis), über Mitternacht).
    import contextlib, io
    _t25 = tempfile.mkdtemp()
    _alt25 = {k: globals()[k] for k in ("MZ", "raster_heute", "jetzt", "planer_lesen", "plan_laden", "handles_nachtragen", "zeile", "regeln_laden", "STOPP", "HALT")}
    _alt_tok25, _alt_aus25, _alt_poster25 = W.token, SF.planer_format_aus, POSTER["youtube"]
    r25 = {**regeln_r, "fenster_ende_utc": "rollend", "sperrfenster": {"youtube": [["05:00", "09:05"]]}}
    j25 = datetime(2026, 12, 21, 22, 30, tzinfo=UTC)
    _z25 = lambda tag_, hh, mm: iso(datetime(2026, 12, tag_, hh, mm, tzinfo=TZ).astimezone(UTC))
    _s25 = lambda tag_, hh, mm, status="geplant", **k: {"format": "youtube", "termin_utc": _z25(tag_, hh, mm), "basis_utc": _z25(tag_, hh, mm), "status": status,
                                                         "versuche": 0, "mc_ids": [1] if status == "geplant" else [], **k}
    _zh25 = lambda s_: von_iso(s_["termin_utc"]).astimezone(TZ).strftime("%d.%m. %H:%M")
    _auf25 = lambda: {"slots": {"youtube-20261223T0620": _s25(23, 7, 20, "offen", grund="zurueckgezogen (Preis veraltet)"), "youtube-20261223T1505": _s25(23, 16, 5)}}
    _fremd25 = lambda hh, mm: {"id": 9, "draft": False, "publicationDate": {"dateTime": f"2026-12-23T{hh:02d}:{mm:02d}:00", "timezone": "Europe/Zurich"}, "providers": [{"network": "youtube"}]}
    try:
        ok(_sperr_netz(r25, "youtube", 5 * 60) == "youtube" and _sperr_netz(r25, "youtube", 9 * 60 + 4) == "youtube", "25 Fensterkante: 05:00 und 09:04 sind gesperrt")
        ok(_sperr_netz(r25, "youtube", 9 * 60 + 5) is None and _sperr_netz(r25, "youtube", 4 * 60 + 59) is None, "25 Fensterkante: [von, bis) — 09:05 und 04:59 sind frei")
        _rn = {**r25, "sperrfenster": {"youtube": [["22:00", "02:00"]]}}
        ok([_sperr_netz(_rn, "youtube", m_) for m_ in (22 * 60, 23 * 60 + 59, 0, 119, 120, 12 * 60, 21 * 60 + 59)] == ["youtube"] * 4 + [None] * 3,
           f"25 Fenster über Mitternacht 22:00–02:00: {[_sperr_netz(_rn, 'youtube', m_) for m_ in (22 * 60, 23 * 60 + 59, 0, 119, 120, 12 * 60, 21 * 60 + 59)]}")
        ok(_sperr_netz(r25, "tiktok", 7 * 60 + 20) is None, "25 das YouTube-Fenster sperrt TikTok nicht")
        if MZ is None:
            ok(False, "25: metricool_zeiten.py nicht importierbar")
        else:
            ZEITEN_PFAD = os.path.join(_t25, "schnappschuss.json")
            with open(ZEITEN_PFAD, "w", encoding="utf-8") as _f:
                json.dump(MZ.beispiel_schnappschuss("2026-12-21T17:00:00Z"), _f)
            SF.planer_format_aus = lambda f_: False
            # a) wieder geöffnet, 10:05 frei → umgesetzt (Termin UND Rasterplatz), Name bleibt, alter Termin vermerkt
            p_a = _auf25()
            p_a["slots"]["youtube-20261224T0620"] = _s25(24, 7, 20)   # gefüllter Slot im Fenster: bleibt, wie er ist
            um_a, op_a = fenster_umsetzen(r25, j25, [], p_a)
            s_a = p_a["slots"]["youtube-20261223T0620"]
            ok(um_a == ["youtube-20261223T0620"] and not op_a and _zh25(s_a) == "23.12. 10:05" and s_a["basis_utc"] == s_a["termin_utc"]
               and s_a.get("umgesetzt_von") == _z25(23, 7, 20) and s_a["status"] == "offen",
               f"25a offener Slot 07:20 → Entscheid-Zeit 10:05 desselben Tages: {um_a} {op_a} {s_a}")
            ok(_zh25(p_a["slots"]["youtube-20261224T0620"]) == "24.12. 07:20" and "umgesetzt_von" not in p_a["slots"]["youtube-20261224T0620"],
               f"25b ein GEFÜLLTER Slot im Fenster wird nicht umgesetzt: {p_a['slots']['youtube-20261224T0620']}")
            ok([n_ for _, n_ in bedienbar(p_a, r25, j25)] == ["youtube-20261223T0620"] and all(not _slot_sperre(r25, p_a["slots"][n_]) for _, n_ in bedienbar(p_a, r25, j25)),
               f"25a der umgesetzte Slot ist bedienbar, ausserhalb des Fensters: {bedienbar(p_a, r25, j25)}")
            # c) kein freier Platz (Modul fehlt → Raster nur 16:05, schon belegt) → bleibt liegen und ist NICHT bedienbar
            MZ = None
            p_c = _auf25()
            um_c, op_c = fenster_umsetzen(r25, j25, [], p_c)
            ok(not um_c and op_c == ["youtube-20261223T0620"] and _zh25(p_c["slots"]["youtube-20261223T0620"]) == "23.12. 07:20" and bedienbar(p_c, r25, j25) == [],
               f"25c ohne freien Platz bleibt der Slot im Fenster liegen und wird nie bedient: {um_c} {op_c} {bedienbar(p_c, r25, j25)}")
            MZ = _alt25["MZ"]
            # e) Planer-Konflikt: fremder YouTube-Post 10:15 sperrt 10:05 und jeden Versatz → kein Umsetzen
            p_e = _auf25()
            um_e, op_e = fenster_umsetzen(r25, j25, [_fremd25(10, 15)], p_e)
            ok(not um_e and op_e == ["youtube-20261223T0620"], f"25e Konflikt mit fremdem Post 10:15: nicht umgesetzt: {um_e} {_zh25(p_e['slots']['youtube-20261223T0620'])}")
            p_e2 = _auf25()
            um_e2, _ = fenster_umsetzen(r25, j25, [_fremd25(11, 45)], p_e2)
            ok(um_e2 and _zh25(p_e2["slots"]["youtube-20261223T0620"]) == "23.12. 10:05", f"25e Gegenprobe: fremder Post 11:45 (100 min) stört nicht: {um_e2}")
            # f) das ZIEL liegt nie im Fenster: Raster 09:25, fremder Post 10:15 — frei wäre nur der Versatz −40 (08:45, im Fenster)
            raster_heute = lambda r, j: {"youtube": ["09:25", "16:05"]}
            p_f = _auf25()
            um_f, op_f = fenster_umsetzen(r25, j25, [_fremd25(10, 15)], p_f)
            ok(not um_f and op_f == ["youtube-20261223T0620"], f"25f Versatz ins Sperrfenster (08:45) darf kein Ziel sein: {um_f} {_zh25(p_f['slots']['youtube-20261223T0620'])}")
            raster_heute = _alt25["raster_heute"]
            # g) Tageskappe: der Tag hat schon zwei andere YouTube-Slots (15:00 und 16:05) → kein dritter Platz
            p_g = _auf25()
            p_g["slots"]["youtube-20261223T1400"] = _s25(23, 15, 0)
            um_g, op_g = fenster_umsetzen(r25, j25, [], p_g)
            ok(not um_g and op_g == ["youtube-20261223T0620"], f"25g Tageskappe beim Umsetzen: {um_g} {_zh25(p_g['slots']['youtube-20261223T0620'])}")
            # g2) Abstand zu den übrigen Slots des Formats: der 16:05-Platz steht (verschoben) um 10:35 → 10:05 und jeder Versatz liegen < 90 min daneben
            p_g2 = _auf25()
            p_g2["slots"]["youtube-20261223T1505"]["termin_utc"] = _z25(23, 10, 35)
            um_g2, op_g2 = fenster_umsetzen(r25, j25, [], p_g2)
            ok(not um_g2 and op_g2 == ["youtube-20261223T0620"], f"25g2 Abstand zu eigenen Slots beim Umsetzen: {um_g2} {_zh25(p_g2['slots']['youtube-20261223T0620'])}")
            # i) ein Eintrag eines früheren Versuchs zum alten Termin wird adoptiert, nicht verwaist
            p_i = _auf25()
            p_i["slots"]["youtube-20261223T0620"]["letzter_versuch"] = "2026-12-21T22:00:00Z"
            _da = {"id": 77, "draft": False, "autoPublish": True, "publicationDate": {"dateTime": "2026-12-23T07:20:00", "timezone": "Europe/Zurich"},
                   "creationDate": {"dateTime": "2026-12-21T23:05:00"}, "providers": [{"network": "youtube"}]}
            um_i, op_i = fenster_umsetzen(r25, j25, [_da], p_i)
            s_i = p_i["slots"]["youtube-20261223T0620"]
            ok(not um_i and not op_i and s_i["status"] == "geplant" and s_i["mc_ids"] == [77] and _zh25(s_i) == "23.12. 07:20", f"25i Eintrag des früheren Versuchs adoptiert statt umgesetzt: {s_i}")
            # h) Gürtel im Poster-Aufruf: Termin im Fenster → Poster wird nicht gestartet (Gegenprobe: ausserhalb startet er)
            _mk = os.path.join(_t25, "poster_lief")
            POSTER["youtube"] = (["/bin/sh", "-c", f"touch '{_mk}'"], {})
            rc_h, tail_h = poster_aufruf("x", _s25(23, 7, 20, "offen"), r25)
            ok(rc_h == 3 and not os.path.exists(_mk) and "Sperrfenster" in tail_h, f"25h Poster mit Termin im Sperrfenster gestartet: rc={rc_h} {tail_h[:80]!r}")
            rc_h2, _ = poster_aufruf("x", _s25(23, 10, 5, "offen"), r25)
            ok(rc_h2 == 0 and os.path.exists(_mk), f"25h Gegenprobe: ausserhalb des Fensters muss der Poster starten (rc={rc_h2})")
            POSTER["youtube"] = _alt_poster25
            # d) der ganze Plan-Lauf (trocken): der wieder geöffnete Slot wird mit PUBLISH_AT 10:05 bedient, nie mit 07:20
            p_d = {"slots": {"youtube-20261223T0620": _s25(23, 7, 20, "offen")}}
            W.token = lambda: "x"
            globals().update(jetzt=lambda: j25, planer_lesen=lambda: [], plan_laden=lambda *a: p_d, handles_nachtragen=lambda p_: None, zeile=lambda *a: "Z",
                             regeln_laden=lambda *a: r25, STOPP=os.path.join(_t25, "kein_stopp"), HALT=os.path.join(_t25, "kein_halt"))
            _aus = io.StringIO()
            with contextlib.redirect_stdout(_aus):
                rc_d = plan_lauf(35, {"youtube"})
            _dry = [z_ for z_ in _aus.getvalue().splitlines() if z_.startswith("[DRY]")]
            _im = [z_ for z_ in _dry if (lambda l_: 5 * 60 <= l_.hour * 60 + l_.minute < 9 * 60 + 5)(von_iso(re.search(r"PUBLISH_AT=(\S+)", z_).group(1)).astimezone(TZ))]
            ok(rc_d == 0 and any("youtube-20261223T0620" in z_ and "PUBLISH_AT=" + _z25(23, 10, 5) in z_ for z_ in _dry) and not _im,
               f"25d Plan-Lauf: wieder geöffneter Slot im Fenster wird mit 10:05 bedient, nie im Fenster (im Fenster: {_im[:2]}): rc={rc_d} {_dry[:3]}")
    except Exception as e:
        ok(False, f"Test 25 abgebrochen: {type(e).__name__}: {str(e)[:200]}")
    finally:
        globals().update(_alt25)
        W.token, SF.planer_format_aus, POSTER["youtube"] = _alt_tok25, _alt_aus25, _alt_poster25
        ZEITEN_PFAD = None
        shutil.rmtree(_t25, ignore_errors=True)
    # 22. Schalter-Tor (Prüfung 19.10.): unbekannter Schalter / fehlender Wert / kein Modus → Exit 2 OHNE etwas zu starten; die echten Aufrufe bleiben gültig
    gute = ([], ["--help"], ["-h"], ["--zeile"], ["--liste"], ["--selbsttest"], ["--pruefen"], ["--notbremse"], ["--plan"], ["--plan", "--max-min", "38"],   # Autopilot-Form
            ["--plan", "--max-min", "35", "--format", "tiktok,pin", "--max-slots", "3"], ["--plan", "--format", ",".join(POSTER)])
    schlechte = (["--gibtsnicht"], ["--pruefe"], ["--pruefen", "--bogus"], ["--plan", "--max-min"], ["--plan", "--max-min", "abc"], ["--plan", "--max-min", "-5"],
                 ["--plan", "--format", "tipo"], ["--plan", "--format", "tiktok,"], ["--plan", "--format"], ["--max-min", "5"], ["pruefen"], ["--plan", "--max-min", "38", "extra"])
    for a_ in gute:
        ok(argumente_pruefen(a_) == "", f"gültiger Aufruf abgelehnt: {a_}: {argumente_pruefen(a_)}")
    for a_ in schlechte:
        ok(argumente_pruefen(a_) != "", f"ungültiger Aufruf akzeptiert: {a_}")
    try:   # der echte Einstieg: Exit 2, stdout leer, nichts gelaufen (`--zeile --bogus` würde ohne Tor die Zeile drucken)
        r_ = subprocess.run([sys.executable, os.path.abspath(__file__), "--zeile", "--bogus"], capture_output=True, text=True, timeout=90,
                            env={"PATH": "/opt/node22/bin:/usr/bin:/bin", "HOME": tempfile.gettempdir()})
        ok(r_.returncode == 2 and r_.stdout == "" and "unbekannter Schalter" in r_.stderr, f"unbekannter Schalter: erwarte Exit 2 ohne Ausgabe, habe rc={r_.returncode} stdout={r_.stdout[:60]!r} stderr={r_.stderr[:80]!r}")
    except Exception as e:
        ok(False, f"Test Einstieg abgebrochen: {type(e).__name__}: {str(e)[:160]}")
    print(f"OK Selbsttest ({_n_ok[0]} Prüfungen)" if not fehler else f"FEHLER ({len(fehler)} von {_n_ok[0]}):\n  " + "\n  ".join(fehler))
    return 1 if fehler else 0


# ───────────────────────── Einstieg ─────────────────────────
def argumente_pruefen(argv):
    """→ '' wenn alles bekannt ist, sonst die Meldung (Exit 2, es läuft NICHTS). Bekannt: die Modi in MODI, die Optionen in OPTIONEN mit ihrem Wert
    (Zahl bzw. Formate aus POSTER) und -h/--help. Ohne Argument ist es ebenfalls in Ordnung (Doku). Ein Aufruf ohne Modus (nur `--max-min 5`) ist ein
    Tippfehler wie ein unbekannter Schalter: er würde sonst als «gelaufen» gelten."""
    modus = hilfe = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in MODI:
            modus = True
        elif a in ("-h", "--help"):
            hilfe = True
        elif a in OPTIONEN:
            wert = argv[i + 1] if i + 1 < len(argv) else ""
            if not wert or wert.startswith("-"):
                return f"{a} braucht einen Wert ({OPTIONEN[a]})"
            if a == "--format":
                falsch = [f for f in wert.split(",") if f not in POSTER]
                if falsch:
                    return f"--format: unbekanntes Format {', '.join(repr(f) for f in falsch)} (gültig: {','.join(POSTER)})"
            elif not wert.isdigit():
                return f"{a}: «{wert}» ist keine ganze Zahl"
            i += 1
        else:
            return f"unbekannter Schalter «{a}»"
        i += 1
    if argv and not modus and not hilfe:
        return "kein Modus angegeben"
    return ""


def main(argv):
    fehler = argumente_pruefen(argv)
    if fehler:
        print(f"social_vorlauf: {fehler} — nichts gestartet (Exit 2). Gültige Modi: {' '.join(MODI)}; Doku: ohne Argument oder mit --help.", file=sys.stderr)
        return 2
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    if "--selbsttest" in argv:
        return selbsttest()
    if "--liste" in argv:
        return liste() or 0
    if "--zeile" in argv:
        print(zeile())
        return 0
    # Prüfer/Notbremse haben eine EIGENE Sperre: sonst läuft die Notbremse während der langen Füllphase (bis 38 min je Runde) ins Leere
    # (Prüfung 18.10.). Der Plan-Lauf stoppt an HALT/STOPP zwischen zwei Slots.
    lock = open(SPERRE_PRUEFER if ("--pruefen" in argv or "--notbremse" in argv) else SPERRE, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("Vorlauf läuft bereits (Sperre) — dieser Aufruf endet.")
        return 0
    max_min = int(argv[argv.index("--max-min") + 1]) if "--max-min" in argv else 35
    nur = set(argv[argv.index("--format") + 1].split(",")) if "--format" in argv else None
    if "--notbremse" in argv:
        return pruefen(notbremse=True)
    if "--pruefen" in argv:
        return pruefen()
    if "--plan" in argv:
        return plan_lauf(max_min, nur, int(argv[argv.index("--max-slots") + 1]) if "--max-slots" in argv else 10**9)
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
