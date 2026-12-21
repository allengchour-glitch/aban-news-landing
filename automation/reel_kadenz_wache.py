#!/usr/bin/env python3
"""reel_kadenz_wache.py — hält jeder Reel-Kanal seine Kadenz? (28.09.2026)

Anlass: meta_reel_post.mjs zählte für seine 6-h-Sperre JEDES «posted…» in reels_seed.csv, auch posted-tiktok und posted-youtube
(Metricool schreibt in dieselbe CSV). IG/FB bekam dadurch 1 Reel in 24 h statt 3; der Autopilot meldete stündlich «Reel fällig»,
aber keine Stelle sagte, dass seit 8 h nichts ging. Der Wächter meldet einen Kanal, dessen letzter Post älter ist als 1,5× seine
Kadenz, im Keepalive. Still, wenn alle Kanäle im Takt sind.

  python3 automation/reel_kadenz_wache.py          → «⚠️ REEL-KADENZ: YouTube 26.0 h (Takt 8 h) …» (Alarm) / «ℹ️ REEL-KADENZ: IG/FB 13.2 h …» (Hinweis) oder nichts
  python3 automation/reel_kadenz_wache.py --alle   → jede Zeile, auch die im Takt
  python3 automation/reel_kadenz_wache.py --test   → Kanarienvögel

20.10.2026 (Runde 16:25): DIE WACHE MASS PLAN STATT WIRKLICHKEIT — zweiter Leser derselben Daten wie die Betreiber-Ampel (Fix 12:25).
Seit dem 7-Tage-Vorlauf (18.10.) schreibt der Planer-Lauf jede Metricool-Zeile mit posted_at = PLANUNGSZEIT (18.10. ~22:00) in
reels_seed.csv; veröffentlicht wird zum Slot-Termin (dropship/_vorlauf_plan.json). Folge: «IG/FB 42 h, YouTube 42 h (Takt 8/12 h)» im
Keepalive, obwohl IG/FB um 10:15 UTC und YouTube um 05:20 UTC gepostet hatten. Zwei Ursachen, beide behoben:
  (a) die Planer-Auflösung verlangte `^metricool:(\d+)$` — die IG/FB-Zeilen tragen «metricool:ID fb:ID» (nie aufgelöst, Planungszeit
      galt als Sendezeit, ohne Zusatz); ausserdem deckt das Planer-Fenster nur -4/+2 Tage, die Zeilen planen bis +7 Tage voraus;
  (b) Zeilen, deren Metricool-ID im Vorlauf-Plan steht, zählen NICHT mehr als Post: die Sendezeit liefert der Slot (status=geplant UND
      mc_ids; vergangen = zuletzt veröffentlicht, künftig = «nächster geplant»). Ein zurückgezogener/fehlerhafter Slot liefert nichts —
      die Stille bleibt sichtbar. Läuft der Planer-Plan aus (nach dem letzten Slot), zählt wieder nur, was der Autopilot selbst schreibt.
Gegenprobe in beide Richtungen: `--test` (Fall 6–9, Mutationsbeweis: die Fassung vom 28.09. fällt bei 6).

08.12.2026 (Befund AR-06, «Aufseher sagt die Wahrheit»): DIE ZEILE TRUG NIE EIN WARNZEICHEN. «REEL-KADENZ: YouTube 23.6 h … 26.4 h (Takt 8 h)» stand vier Läufe lang als schlichte Zeile im
Rauschen des Aufsehers, obwohl die Routine einen Kanal ohne Post seit mehr als doppeltem Takt einen Befund nennt (Lücken laut Queue: YouTube 21,8 h, IG/FB 33,2 h — beide über dem doppelten Takt von 16 bzw. 24 h). Jetzt trägt die
Zeile ein Präfix nach dem SCHLIMMSTEN Kanal: «⚠️ » = ein Kanal noch nie gepostet oder älter als WARN_FAKTOR (2) × Takt; «ℹ️ » = nur über der Schwelle (1,5 × Takt bzw. Vorlauf-Schwelle), höchstens
2 × Takt. Die Schwelle selbst (FAKTOR 1,5, Vorlauf-Toleranz) bleibt unverändert, geplante Nachtlücken des Vorlauf-Plans bleiben still, `befunde()` liefert weiter dieselben Texte.
Gegenprobe: `--test` Fall 27–36 (Köder: im Takt / 1,5–2 × Takt / genau 2 × / geplante Lücke; echter Fall: 26 h bei Takt 8 h) und die Mutationsprobe automation/aufseher_wahrheit_0812.py.

08.12.2026 (Prüfer-Mängel 3–5 zu C3a, Phase-2-Folgepunkt «Test-Lücken»): (3) Fall 16/17 geben librosa_da=True mit — der Eigentest hing am Container (ohne librosa lieferte nachschub_diagnose nicht mehr
genau «ready 2», `--test` scheiterte); Beleg: aufseher_wahrheit_0812.py führt ihn zusätzlich mit einer find_spec-Attrappe («librosa nicht installiert») aus. (4) Fall 37: Zeitstempel NICHT leer, aber
unlesbar («kaputt») = «nie» mit Alarm, kein Absturz und kein Schweigen (Mutanten K11/K12). (5) Fall 38: trägt der Nachschub-Teil selbst ein Warnzeichen (Netz-Stand fehlt/zu alt/ohne Lernstand), steht
vorn «⚠️ » statt «ℹ️ » (kadenz_zeile; eine stille Zeile bleibt still). Fall 39–41 laufen über den ECHTEN Aufrufweg (das Skript als Prozess in einem Wegwerf-Baum, wie engine_keepalive.sh es startet; Fall 41 hält den Nachschub-Teil der echten Zeile fest: Vorrat · Netz-Stand · Logs-Hinweis).
Schwellen, Takt und alle übrigen Ausgabetexte bleiben unverändert.
"""
import csv, datetime, json, os, re, sys, urllib.parse, urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 05.10.2026 (Prüferbefund): Bei Metricool-Posts ist posted_at die PLANUNGSZEIT (Bestzeit-Posts stehen oft 8 h später im Planer).
# «TikTok 0.3 h» hiess also «vor 0.3 h geplant», die echte Lücke zwischen Veröffentlichungen war ~19 h. Für Zeilen mit
# post_url `metricool:<id>` ohne öffentliche Adresse fragt die Wache den Planer nach publicationDate (Token aus Env oder
# /tmp/metricool.env); ohne Token bleibt die Planungszeit, aber mit dem Zusatz «(Planungszeit)».
MC_BASE = "https://app.metricool.com/api"
MC_USER = os.environ.get("METRICOOL_USER_ID") or "4801419"   # 21.12.2026: leere Umgebungsvariable = Vorgabe (sie steht leer in der Umgebung)
MC_BLOG = os.environ.get("METRICOOL_BLOG_ID") or "6227837"
MC_TZ = os.environ.get("MC_TZ", "Europe/Zurich")


def metricool_token():
    t = os.environ.get("METRICOOL_USER_TOKEN", "").strip()
    if t:
        return t
    try:
        m = re.search(r"METRICOOL_USER_TOKEN=([^\s'\"]+)", open("/tmp/metricool.env").read())
        return m.group(1) if m else ""
    except OSError:
        return ""


def metricool_termine(ids):
    """{metricool-id: publicationDate als UTC-datetime} für die angegebenen Planer-IDs; {} wenn kein Token/Fehler."""
    tok = metricool_token()
    if not tok or not ids:
        return {}
    try:
        from zoneinfo import ZoneInfo
        heute = datetime.datetime.now(datetime.timezone.utc)
        von = (heute - datetime.timedelta(days=4)).strftime("%Y-%m-%d"); bis = (heute + datetime.timedelta(days=2)).strftime("%Y-%m-%d")
        url = (f"{MC_BASE}/v2/scheduler/posts?userId={MC_USER}&blogId={MC_BLOG}&start={von}T00:00:00&end={bis}T23:59:59"
               f"&timezone={urllib.parse.quote(MC_TZ)}")
        j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"X-Mc-Auth": tok, "User-Agent": "luxestyle-kadenz"}), timeout=30))
        posts = j if isinstance(j, list) else (j.get("data") or j.get("posts") or [])
        out = {}
        for p in posts:
            if str(p.get("id")) not in ids:
                continue
            pd = p.get("publicationDate"); pd = pd.get("dateTime") if isinstance(pd, dict) else pd
            if not pd:
                continue
            t = datetime.datetime.fromisoformat(str(pd).replace(" ", "T")[:19])
            out[str(p["id"])] = t.replace(tzinfo=ZoneInfo(MC_TZ)).astimezone(datetime.timezone.utc)
        return out
    except Exception:
        return {}
# Kanal → (Status-Muster, Takt in h). ⚠️ Die Takt-Zahlen hier sind nur der Stand der Tests (27.09.: 8/8/12): LIVE (Aufruf ohne --test) ersetzt sie `autopilot_takt.py`
# aus den Vorgaben von social_autopilot.sh — seit 06.10. TikTok 6 h, seit 13.10. IG/FB 12 h und YouTube 8 h (GEMESSEN 03.12.2026: die Wache schwelte für IG/FB zu früh, für TikTok zu spät).
KANAELE = {
    "IG/FB": (re.compile(r"^posted(-ig(-fb)?|-instagram|-facebook)?$"), 8),
    "TikTok": (re.compile(r"^posted-tiktok$"), 8),
    "YouTube": (re.compile(r"^posted-youtube$"), 12),
}
FAKTOR = 1.5
# 08.12.2026 (Befund AR-06): ab diesem Vielfachen des Takts ist der Befund ein ALARM («⚠️ »), darunter nur ein Hinweis («ℹ️ »).
WARN_FAKTOR = 2.0
# 20.10.2026 (Runde 22:00, Befund «Kadenz-Wache nachts»): der Vorlauf-Plan lässt NACHTS bewusst Lücken (IG/FB 18:15 → 10:15 = 16 h,
# TikTok bis 13 h, im Plan bis 25.10. gemessen: IG/FB 17,0 h, TikTok 13,0 h) — die Wache meldete jede Nacht ab 12 h «IG/FB 12.8 h
# (Takt 8 h)», obwohl der nächste Slot planmässig bevorstand. Ist der letzte Post ein Vorlauf-Slot UND der nächste Slot geplant, gilt die
# GEPLANTE Lücke + 1,5 h als Schwelle, höchstens VORLAUF_LUECKE_MAX (SETZUNG: länger darf auch ein Plan nicht schweigen).
VORLAUF_LUECKE_MAX = 20.0
VORLAUF_TOLERANZ = 1.5
# Vorlauf-Format → Kanal dieser Wache (social_vorlauf.py, automation/data/vorlauf_regeln.json)
PLAN_FORMAT = {"reel_igfb": "IG/FB", "tiktok": "TikTok", "youtube": "YouTube"}
PLAN_DATEI = os.path.join(REPO, "dropship", "_vorlauf_plan.json")
ID_RE = re.compile(r"(?:^|\s)(?:metricool|fb):(\d+)")
# Zeile OHNE öffentliche Adresse (noch nicht veröffentlicht): «metricool:ID» oder «metricool:ID fb:ID» (IG/FB-Reel); mit «tiktok:https://…» ist es veröffentlicht
OHNE_URL_RE = re.compile(r"^metricool:(\d+)(?:\s+fb:\d+)?$")


def plan_lesen(pfad=None):
    """(slots, ids): slots = {kanal: [(termin_iso, status, hat_mc_ids), …]}, ids = alle Metricool-IDs des Plans (Strings). ({}, set()) bei Fehler."""
    try:
        plan = json.load(open(pfad or PLAN_DATEI, encoding="utf-8"))
        slots, ids = {}, set()
        for s in (plan.get("slots") or {}).values():
            for i in s.get("mc_ids") or []:
                ids.add(str(i))
            k = PLAN_FORMAT.get(s.get("format"))
            if k and s.get("termin_utc"):
                slots.setdefault(k, []).append((s["termin_utc"], s.get("status"), bool(s.get("mc_ids"))))
        return slots, ids
    except (OSError, ValueError, AttributeError):
        return {}, set()


def zeilen_ids(row):
    return set(ID_RE.findall((row.get("post_url") or "")))


def letzte(rows, termine=None, jetzt=None, plan=None):
    """Kanal → (ISO-Zeit des letzten VERÖFFENTLICHTEN Posts, Zusatz, ISO-Zeit des nächsten GEPLANTEN Posts oder "").
    Metricool-Zeilen ohne öffentliche Adresse: Planer-Termin statt Planungszeit; Termin in der Zukunft = geplant, nicht veröffentlicht."""
    out = {}
    jetzt_iso = (jetzt or datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    plan_slots, plan_ids = plan if plan else ({}, set())
    for k, (rx, _) in KANAELE.items():
        # Zeilen des Vorlauf-Plans zählen nicht (posted_at = Planungszeit): ihre Sendezeit steht im Slot
        kand = [r for r in rows if rx.match((r.get("status") or "").strip()) and r.get("posted_at")
                and not (zeilen_ids(r) & plan_ids)]
        beste, zusatz, geplant = "", "", ""
        for termin, status, mit_ids in plan_slots.get(k, []):
            if status != "geplant" or not mit_ids:
                continue            # zurückgezogen/fehlerhaft/ohne Planer-Eintrag = kein Post
            if termin <= jetzt_iso:
                if termin > beste:
                    beste, zusatz = termin, "Vorlauf-Slot"
            elif not geplant or termin < geplant:
                geplant = termin
        for r in kand:
            iso, z = r["posted_at"], ""
            m = OHNE_URL_RE.match((r.get("post_url") or "").strip())   # geplant, noch ohne öffentliche Adresse
            if m:
                t = (termine or {}).get(m.group(1))
                if t is not None:
                    iso = t.strftime("%Y-%m-%dT%H:%M:%SZ"); z = "Planer-Termin"
                    if iso > jetzt_iso:
                        geplant = min(geplant, iso) if geplant else iso; continue
                else:
                    z = "Planungszeit"
            if iso > beste:
                beste, zusatz = iso, z
        out[k] = (beste, zusatz, geplant)
    return out


def alter_h(iso, jetzt):
    try:
        t = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    return (jetzt - t).total_seconds() / 3600


def befunde_stufen(rows, jetzt, alle=False, termine=None, plan=None):
    """[(Text, Stufe)] je Kanal. Stufe «warn» = noch nie gepostet ODER älter als WARN_FAKTOR × Takt (und über der Schwelle); «info» = über der Schwelle
    (FAKTOR × Takt, beim Vorlauf-Slot die geplante Lücke + Toleranz), aber höchstens WARN_FAKTOR × Takt; «ok» = im Takt oder planmässig überbrückt (nur mit alle=True)."""
    zeilen = []
    for k, (iso, zusatz, geplant) in letzte(rows, termine, jetzt, plan).items():
        takt = KANAELE[k][1]
        h = alter_h(iso, jetzt) if iso else None
        g = alter_h(geplant, jetzt) if geplant else None
        naechster = f" · nächster geplant in {-g:.1f} h" if g is not None and g < 0 else ""
        if h is None:
            zeilen.append((f"{k} nie{naechster}", "warn")); continue
        schwelle = FAKTOR * takt
        if zusatz == "Vorlauf-Slot" and g is not None and g < 0:
            schwelle = max(schwelle, min(h + (-g) + VORLAUF_TOLERANZ, VORLAUF_LUECKE_MAX))
        if alle or h > schwelle:
            stufe = ("warn" if h > WARN_FAKTOR * takt else "info") if h > schwelle else "ok"
            zeilen.append((f"{k} {h:.1f} h (Takt {takt} h)" + (f" · {zusatz}" if zusatz else "") + naechster, stufe))
    return zeilen


def befunde(rows, jetzt, alle=False, termine=None, plan=None):
    """Nur die Texte (wie bis 07.12.2026); die Stufe liefert befunde_stufen()."""
    return [text for text, _ in befunde_stufen(rows, jetzt, alle, termine, plan)]


def praefix(stufen):
    """Warnzeichen vor der Zeile nach dem SCHLIMMSTEN Kanal: «⚠️ » (Alarm), «ℹ️ » (Hinweis) oder nichts (alles im Takt)."""
    s = set(stufen)
    if "warn" in s:
        return "⚠️ "
    if "info" in s:
        return "ℹ️ "
    return ""


LOGS_HINWEIS = " → Logs /tmp/reel_engine_runner.log (Motor), /tmp/social_autopilot.log (Poster)"


def kadenz_zeile(rows, jetzt, alle=False, termine=None, plan=None, nachschub=None):
    """Die ganze Ausgabezeile des Aufsehers oder "" (still, wenn alle Kanäle im Takt sind). `nachschub` = Text hinter « → Nachschub: » (None = live messen:
    Reel-Motor-Log, Bild-Reel-Netz-Stand); mit alle=True entfällt der Nachschub. 08.12.2026 (Prüfer-Mangel 5): trägt der Nachschub-Teil selbst ein Warnzeichen
    (z. B. «⚠️ Bild-Reel-Netz-Stand fehlt»), steht vorn mindestens «⚠️ » — nie «ℹ️» vorn und «⚠️» mitten in derselben Zeile; eine stille Zeile bleibt still."""
    st = befunde_stufen(rows, jetzt, alle, termine, plan)
    if not st:
        return ""
    stufen, kopf = [s for _, s in st], "REEL-KADENZ: " + " · ".join(text for text, _ in st)
    if alle:
        return praefix(stufen) + kopf
    if nachschub is None:
        nachschub = nachschub_diagnose(rows) + " · " + bild_netze_zeile() + LOGS_HINWEIS
    if "\u26a0" in nachschub:       # U+26A0 ohne Variantenselektor (als Escape geschrieben): trifft «⚠️» wie «⚠»
        stufen.append("warn")
    return praefix(stufen) + kopf + " → Nachschub: " + nachschub


BILD_NETZE = os.path.join(REPO, "dropship", "_bild_reel_netze_aus.json")


def bild_netze_zeile(pfad=None, jetzt=None):
    """03.12.2026: Stand des Plattform-Filters für Bild-Reels (dropship/_bild_reel_netze_aus.json, geschrieben von bild_reel_auswahl.py stand();
    gelesen von automation/lib/bild_reel_netze.mjs). Fehlt der Stand, ist er älter als 48 h oder fehlt der Lernstand, nehmen die Poster Bild-Reels auf KEINEM
    Netz (fail-closed) — das muss im Keepalive sichtbar sein, sonst versiegt die Bild-Reel-Quelle still. → Text für die REEL-KADENZ-Zeile."""
    pfad = pfad or BILD_NETZE
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    try:
        d = json.load(open(pfad, encoding="utf-8"))
        t = datetime.datetime.strptime(d["zeit"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except (OSError, ValueError, KeyError, TypeError):
        return "⚠️ Bild-Reel-Netz-Stand fehlt oder unlesbar — Poster nehmen Bild-Reels auf keinem Netz (python3 automation/bild_reel_auswahl.py --stand)"
    alter = (jetzt - t).total_seconds() / 3600
    if alter > 48:
        return f"⚠️ Bild-Reel-Netz-Stand {alter:.0f} h alt — Poster nehmen Bild-Reels auf keinem Netz (Reel-Motor läuft nicht? python3 automation/bild_reel_auswahl.py --stand)"
    if not d.get("lernen_gelesen"):
        return "⚠️ Bild-Reel-Netz-Stand ohne Lernstand (social/_lernen.json) — Poster nehmen Bild-Reels auf keinem Netz"
    aus = d.get("aus") or []
    return "Bild-Reels nicht auf: " + ", ".join(aus) if aus else "Bild-Reels auf allen Netzen erlaubt"


def nachschub_diagnose(rows, log="/tmp/reel_engine_runner.log", librosa_da=None):
    """01.12.2026: die ANGEBOTSSEITE der Lücke. Fünf Tage lang meldete die Wache «IG/FB 119 h, TikTok 110 h, YouTube 122 h» und riet «Poster-Log prüfen» —
    die Ursache stand im Reel-Motor-Log: jeder Schnitt scheiterte mit «ModuleNotFoundError: No module named 'librosa'» (Paket nach dem Container-Wechsel weg),
    also entstand kein einziges Reel und der Vorrat war leer. Zeigt jetzt: wie viele Reels bereitliegen und woran der Reel-Motor zuletzt scheiterte."""
    ready = sum(1 for r in rows if (r.get("status") or "").strip() == "ready")
    teile = [f"ready {ready}"]
    try:
        zeilen = open(log, encoding="utf-8", errors="replace").read().splitlines()[-400:]
    except OSError:
        zeilen = []
    # 01.12.2026 (abends): nur der LAUFENDE Abschnitt zählt. Der Motor schreibt bei jedem (Neu-)Start «=== … Start durch …»; Fehler VOR dem letzten Start gehören
    # zu einem früheren Container (die 38× «librosa» standen noch 6 Stunden nach der Reparatur in der Zeile und logen einen heutigen Defekt vor).
    # Dazu die Gegenwart direkt gemessen: fehlt librosa JETZT, steht es in der Zeile — unabhängig davon, was das Log erzählt.
    start = max((i for i, z in enumerate(zeilen) if z.startswith("=== ") and "Start durch" in z), default=-1)
    if start >= 0:
        zeilen = zeilen[start + 1:]
    if librosa_da is None:
        import importlib.util
        librosa_da = importlib.util.find_spec("librosa") is not None
    if not librosa_da:
        teile.append("librosa FEHLT in diesem Container (Beat-Raster des Reel-Schnitts; engine_keepalive installiert es)")
    fehler = [z for z in zeilen if "schnitt Exit 1" in z]             # Exit 1 = technischer Fehler (Paket fehlt, Absturz)
    abgelehnt = [z for z in zeilen if "schnitt Exit 3" in z]          # Exit 3 = fachliche Ablehnung (UNGEEIGNET: zu wenig sauberes Material) — normal
    if fehler:
        m = re.search(r"FEHLER:\s*(.+?)(?:\s*→|$)", fehler[-1])
        ursache = (m.group(1) if m else fehler[-1]).strip()[:90]
        teile.append(f"Reel-Motor: {len(fehler)}× Schnitt-FEHLER, zuletzt «{ursache}»")
    if abgelehnt:
        teile.append(f"{len(abgelehnt)}× Material ungeeignet (normal)")
    return " · ".join(teile)


def test():
    j = datetime.datetime(2026, 9, 28, 12, 34, tzinfo=datetime.timezone.utc)
    rows = [{"status": "posted-ig-fb", "posted_at": "2026-09-28T04:09:45Z"}, {"status": "posted-tiktok", "posted_at": "2026-09-28T05:10:20Z"},
            {"status": "posted-youtube", "posted_at": "2026-09-28T08:11:49Z"}, {"status": "posted-dup-skip", "posted_at": "2026-09-28T12:00:00Z"}]
    ok = befunde(rows, j) == []                       # 8.4 h < 12 h → still
    j2 = j + datetime.timedelta(hours=5)              # IG 13.4 h > 12 h → Meldung; TikTok 12.4 > 12 → Meldung
    b2 = befunde(rows, j2)
    ok &= any(x.startswith("IG/FB 13.4") for x in b2) and any(x.startswith("TikTok") for x in b2) and not any(x.startswith("YouTube") for x in b2)
    ok &= befunde([], j) == ["IG/FB nie", "TikTok nie", "YouTube nie"]
    # Metricool: Planungszeit 02:12, Planer-Termin 08:05 UTC → um 05:00 «geplant in 3.1 h»; ohne Termin «Planungszeit»
    # Metricool: letzter veröffentlichter TikTok 04.10. 13:11 (öffentliche Adresse), neuer um 02:12 nur GEPLANT für 08:05 UTC
    # → um 05:00: «TikTok 15.8 h (Takt 8 h) · nächster geplant in 3.1 h» (die Lücke zählt ab der Veröffentlichung, nicht ab der Planung).
    # Ohne Planer-Antwort zählt die Planungszeit, aber ausgewiesen («Planungszeit»). Termin in der Vergangenheit = veröffentlicht.
    rows3 = [{"status": "posted-tiktok", "posted_at": "2026-10-04T13:11:12Z", "post_url": "metricool:387791623 tiktok:https://www.tiktok.com/x"},
             {"status": "posted-tiktok", "posted_at": "2026-10-05T02:12:57Z", "post_url": "metricool:388146074"}]
    j3 = datetime.datetime(2026, 10, 5, 5, 0, tzinfo=datetime.timezone.utc)
    termin = {"388146074": datetime.datetime(2026, 10, 5, 8, 5, tzinfo=datetime.timezone.utc)}
    b3 = befunde(rows3, j3, False, termin)
    ok &= "TikTok 15.8 h (Takt 8 h) · nächster geplant in 3.1 h" in b3 and not any(x.startswith("TikTok") and x != "TikTok 15.8 h (Takt 8 h) · nächster geplant in 3.1 h" for x in b3)
    b4 = befunde(rows3, j3, True, {})
    ok &= any(x.startswith("TikTok 2.8 h") and x.endswith("Planungszeit") for x in b4)
    b5 = befunde(rows3, j3 + datetime.timedelta(hours=4), True, termin)      # 09:00: Termin 08:05 vorbei → veröffentlicht vor 0.9 h
    ok &= any(x.startswith("TikTok 0.9 h") and "Planer-Termin" in x for x in b5)
    # --- 20.10.2026: Vorlauf-Plan als Quelle der Sendezeit (Fall 6–9) ---------------------------------------------------------
    UTC = datetime.timezone.utc

    def slot(t, status="geplant", ids=True):
        return (t, status, ids)
    zeilen6 = [{"status": "posted-instagram", "posted_at": "2026-10-18T22:00:00Z", "post_url": "metricool:111 fb:112"},      # IG/FB: zwei IDs
               {"status": "posted-tiktok", "posted_at": "2026-10-20T11:00:00Z", "post_url": "metricool:221"},                    # Planungszeit NEUER als der letzte Slot
               {"status": "posted-youtube", "posted_at": "2026-10-18T22:10:00Z", "post_url": "metricool:331"}]
    ids6 = {"111", "112", "221", "331"}
    plan6 = ({"IG/FB": [slot("2026-10-20T10:15:00Z"), slot("2026-10-20T18:15:00Z")],
              "TikTok": [slot("2026-10-20T05:00:00Z"), slot("2026-10-21T06:05:00Z")],
              "YouTube": [slot("2026-10-20T05:20:00Z"), slot("2026-10-21T05:20:00Z")]}, ids6)
    j6 = datetime.datetime(2026, 10, 20, 12, 0, tzinfo=UTC)
    # Fall 6: Plan trägt die Sendezeit → mitten im Plan KEIN Befund (die Fassung vom 28.09. meldete IG/FB 37 h und YouTube 37 h)
    b6 = befunde(zeilen6, j6, False, {}, plan6)
    ok &= b6 == []
    # Fall 6b: TikTok-Planungszeit 11:00 (Zeile für einen späteren Slot) darf die echte Lücke (letzter Slot 05:00) NICHT verdecken
    j6b = datetime.datetime(2026, 10, 20, 20, 0, tzinfo=UTC)
    b6b = befunde(zeilen6, j6b, True, {}, plan6)
    ok &= any(x.startswith("TikTok 15.0 h") for x in b6b) and not any(x.startswith("TikTok 9.0") for x in b6b)
    # Fall 7: Slot zurückgezogen (status offen, keine mc_ids) → zählt nicht → «still»-Befund bleibt sichtbar
    plan7 = ({"IG/FB": [slot("2026-10-20T10:15:00Z", "offen", False)]}, set())
    b7 = befunde([zeilen6[0]], j6, False, {}, plan7)
    ok &= any(x.startswith("IG/FB") for x in b7)
    # Fall 8: Plan ist ausgelaufen (14 h nach dem letzten Slot), der Autopilot schreibt nichts → Befund
    j8 = datetime.datetime(2026, 10, 21, 8, 30, tzinfo=UTC)
    b8 = befunde(zeilen6, j8, False, {}, ({"IG/FB": [slot("2026-10-20T18:15:00Z")]}, ids6))
    ok &= any(x.startswith("IG/FB 14.2 h") for x in b8)
    # Fall 8b: ... und schreibt der Autopilot danach selbst eine veröffentlichte Zeile (öffentliche Adresse), ist wieder Ruhe
    zeile8b = {"status": "posted-instagram", "posted_at": "2026-10-21T07:00:00Z", "post_url": "metricool:999 instagram:https://www.instagram.com/reel/x"}
    ok &= not any(x.startswith("IG/FB") for x in befunde(zeilen6 + [zeile8b], j8, False, {}, ({"IG/FB": [slot("2026-10-20T18:15:00Z")]}, ids6)))
    # Fall 9: Slot im Planer fehlgeschlagen (status fehler) → kein Post (Zeile gehört zum Plan und zählt auch nicht)
    plan9 = ({"IG/FB": [slot("2026-10-20T10:15:00Z", "fehler", True)]}, {"111", "112"})
    b9 = befunde([zeilen6[0]], j6, False, {}, plan9)
    ok &= any(x.startswith("IG/FB") for x in b9)
    # Fall 10: «metricool:ID fb:ID» (zwei IDs, ohne Adresse) löst über den Planer auf; mit «tiktok:https://…» bleibt die Zeile veröffentlicht
    ok &= bool(OHNE_URL_RE.match("metricool:111 fb:112") and OHNE_URL_RE.match("metricool:5") and not OHNE_URL_RE.match("metricool:5 tiktok:https://t.co/x"))
    # Fall 11: Planer-Datei fehlt/kaputt → plan_lesen() liefert leer, Wache fällt auf das Ledger zurück (kein Absturz)
    ok &= plan_lesen("/nicht/da.json") == ({}, set())
    # --- 20.10.2026 (Runde 22:00): geplante Lücke des Vorlauf-Plans ist KEIN Befund (Fall 12–14) -------------------------------
    nacht = {"IG/FB": [slot("2026-10-20T10:15:00Z"), slot("2026-10-20T18:15:00Z"), slot("2026-10-21T10:15:00Z")],
             "TikTok": [slot("2026-10-20T20:00:00Z"), slot("2026-10-21T07:00:00Z")], "YouTube": [slot("2026-10-20T20:00:00Z"), slot("2026-10-21T05:20:00Z")]}
    j12 = datetime.datetime(2026, 10, 21, 7, 0, tzinfo=UTC)       # IG/FB: 12.75 h nach 18:15, nächster Slot 10:15 geplant (Lücke 16 h)
    b12 = befunde([], j12, False, {}, (nacht, set()))
    ok &= not any(x.startswith("IG/FB") for x in b12)             # vor der Änderung: «IG/FB 12.8 h (Takt 8 h)» jede Nacht
    # Fall 13: auch ein PLAN darf nicht länger als VORLAUF_LUECKE_MAX schweigen (Lücke 25 h → ab 20 h Meldung, davor Ruhe)
    lang = {"IG/FB": [slot("2026-10-20T10:15:00Z")], "TikTok": [slot("2026-10-20T05:00:00Z"), slot("2026-10-21T06:05:00Z")], "YouTube": [slot("2026-10-20T05:20:00Z")]}
    ok &= not any(x.startswith("TikTok") for x in befunde([], datetime.datetime(2026, 10, 20, 23, 0, tzinfo=UTC), False, {}, (lang, set())))   # 18 h < 20
    b13 = befunde([], datetime.datetime(2026, 10, 21, 1, 30, tzinfo=UTC), False, {}, (lang, set()))                                              # 20.5 h > 20
    ok &= any(x.startswith("TikTok 20.5 h") and "nächster geplant" in x for x in b13)
    # Fall 14: nur ein Vorlauf-Slot als LETZTER Post bekommt die Toleranz — fehlt der nächste Slot (Plan aus), gilt die alte Schwelle 12 h
    plan14 = ({"IG/FB": [slot("2026-10-20T18:15:00Z")], "TikTok": [], "YouTube": []}, set())
    ok &= any(x.startswith("IG/FB 12.8 h") for x in befunde([], j12, False, {}, plan14))
    # --- 01.12.2026: Angebotsseite (Fall 15–17): leerer Vorrat + gescheiterte Schnitte müssen in der Zeile STEHEN ---------------------------------------
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8") as tf:
        tf.write("→ x [allgemein] A\n   ⛔ schnitt Exit 1: FEHLER: ModuleNotFoundError: No module named 'librosa' → nicht in die Queue\n" * 3)
        logp = tf.name
    d15 = nachschub_diagnose([{"status": "posted"}], logp, librosa_da=True)
    ok &= d15.startswith("ready 0") and "3× Schnitt-FEHLER" in d15 and "No module named 'librosa'" in d15           # Fall 15: genau der Befund vom 01.12.
    # Fall 19/20 (abends): alte Fehler VOR dem letzten Start zählen nicht mehr; fehlt das Paket JETZT, steht es in der Zeile
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8") as tf3:
        tf3.write("   ⛔ schnitt Exit 1: FEHLER: ModuleNotFoundError: No module named 'librosa' → nicht in die Queue\n" * 4
                  + "=== 2026-12-01 21:22:02 Start durch engine_keepalive ===\nKandidaten: 0\n")
        logr = tf3.name
    d19 = nachschub_diagnose([{"status": "ready"}], logr, librosa_da=True)
    ok &= d19 == "ready 1"                                                                                              # Fall 19: Fehler vor dem Start sind Geschichte
    d20 = nachschub_diagnose([{"status": "ready"}], logr, librosa_da=False)
    ok &= d20.startswith("ready 1") and "librosa FEHLT" in d20 and "Schnitt-FEHLER" not in d20                           # Fall 20: Gegenwart gemessen, nicht Log-Archäologie
    os.unlink(logr)
    # Fall 16/17: librosa_da=True — «nur der Vorrat» gilt in einem Container MIT librosa; ohne das Paket stünde «librosa FEHLT …» in der Zeile (Prüfer-Mangel 3, 08.12.2026)
    ok &= nachschub_diagnose([{"status": "ready"}, {"status": "ready"}], "/nicht/da.log", librosa_da=True) == "ready 2"                # Fall 16: kein Log → nur der Vorrat
    ok &= nachschub_diagnose([], logp.replace(".log", ".gibtsnicht"), librosa_da=True) == "ready 0"                                      # Fall 17: leerer Vorrat, nichts gescheitert
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8") as tf2:
        tf2.write("   ⛔ schnitt Exit 3: UNGEEIGNET: nur 4.2 s sauberes Material (< 6 s)\n" * 2)
        logq = tf2.name
    d18 = nachschub_diagnose([], logq)
    ok &= "FEHLER" not in d18 and "2× Material ungeeignet (normal)" in d18                                             # Fall 18: Ablehnung ist kein Fehler
    os.unlink(logq)
    os.unlink(logp)
    # Fall 21–26 (03.12.2026): Zeile zum Plattform-Filter der Bild-Reels
    _jetzt = datetime.datetime(2026, 12, 3, 12, 0, tzinfo=datetime.timezone.utc)
    _d = tempfile.mkdtemp()

    def _stand(name, d):
        pp = os.path.join(_d, name)
        open(pp, "w", encoding="utf-8").write(json.dumps(d))
        return pp
    z_ok = bild_netze_zeile(_stand("ok.json", {"zeit": "2026-12-03T10:00:00Z", "lernen_gelesen": True, "aus": ["instagram"]}), _jetzt)
    ok &= z_ok == "Bild-Reels nicht auf: instagram"                                                                    # Fall 21: frisch, Instagram gesperrt
    ok &= bild_netze_zeile(_stand("leer.json", {"zeit": "2026-12-03T10:00:00Z", "lernen_gelesen": True, "aus": []}), _jetzt) == "Bild-Reels auf allen Netzen erlaubt"   # Fall 22
    ok &= bild_netze_zeile(os.path.join(_d, "gibtsnicht.json"), _jetzt).startswith("⚠️ Bild-Reel-Netz-Stand fehlt")      # Fall 23: fail-closed sichtbar
    ok &= "h alt" in bild_netze_zeile(_stand("alt.json", {"zeit": "2026-12-01T09:00:00Z", "lernen_gelesen": True, "aus": []}), _jetzt) and bild_netze_zeile(_stand("alt2.json", {"zeit": "2026-12-01T09:00:00Z", "lernen_gelesen": True, "aus": []}), _jetzt).startswith("⚠️")   # Fall 24: 51 h alt
    ok &= "ohne Lernstand" in bild_netze_zeile(_stand("ohne.json", {"zeit": "2026-12-03T10:00:00Z", "lernen_gelesen": False, "aus": []}), _jetzt)   # Fall 25
    ok &= bild_netze_zeile(_stand("kaputt.json", "kein-objekt"), _jetzt).startswith("⚠️")                              # Fall 26: kaputter Inhalt kein Absturz
    # --- 08.12.2026 (Befund AR-06): Warnzeichen nach Schweregrad (Fall 27–36). Takt wie LIVE (IG/FB 12 h, TikTok 6 h, YouTube 8 h; die Tabelle oben trägt den Teststand 8/8/12) — danach zurückgestellt.
    _kan = dict(KANAELE)
    neu = []                    # (Name, Ergebnis) der Fälle 37–41 (Prüfer-Mängel 4 + 5, 08.12.2026): ein gescheiterter Fall wird beim Namen genannt

    def pruefe(name, bedingung):
        neu.append((name, bool(bedingung)))

    def sicher(f):
        """Ein Absturz zählt als gescheiterter Fall (rot = eine Prüfung schlägt an), er bricht nicht den ganzen Test ab."""
        try:
            return f()
        except Exception as e:
            return f"ABSTURZ {type(e).__name__}: {e}"
    try:
        for _k, _t in (("IG/FB", 12), ("TikTok", 6), ("YouTube", 8)):
            KANAELE[_k] = (KANAELE[_k][0], _t)
        J = datetime.datetime(2026, 12, 8, 12, 0, tzinfo=UTC)
        WARN_Z, INFO_Z = "⚠️ REEL-KADENZ: ", "ℹ️ REEL-KADENZ: "

        def post(st, vor_h):
            return {"status": st, "posted_at": (J - datetime.timedelta(hours=vor_h)).strftime("%Y-%m-%dT%H:%M:%SZ"), "post_url": "x:https://example.invalid/p"}

        def lage(yt, ig=5.0, tt=2.0):
            return [post("posted-instagram", ig), post("posted-tiktok", tt)] + ([post("posted-youtube", yt)] if yt is not None else [])

        def zl(rows, alle=False, plan=None):
            return kadenz_zeile(rows, J, alle, {}, plan, nachschub="N")
        # Fall 27 (echter Fall vom 06./08.12.): YouTube 26 h bei Takt 8 h → ⚠️ (die Fassung bis 07.12. druckte dieselbe Zeile OHNE Zeichen)
        ok &= zl(lage(26.0)) == WARN_Z + "YouTube 26.0 h (Takt 8 h) → Nachschub: N"
        # Fall 28 (Köder): im Takt (9 h) und genau auf der Schwelle (12,0 h = 1,5 × 8) → still
        ok &= zl(lage(9.0)) == "" and zl(lage(12.0)) == ""
        # Fall 29: zwischen 1,5 × und 2 × Takt (13 h) → nur «ℹ️», nie «⚠️»
        ok &= zl(lage(13.0)) == INFO_Z + "YouTube 13.0 h (Takt 8 h) → Nachschub: N"
        # Fall 30: genau doppelter Takt (16,0 h) noch «ℹ️», knapp darüber (16,1 h) «⚠️»
        ok &= zl(lage(16.0)).startswith(INFO_Z) and zl(lage(16.1)).startswith(WARN_Z)
        # Fall 31: Kanal noch nie gepostet → «⚠️»
        ok &= zl(lage(None)) == WARN_Z + "YouTube nie → Nachschub: N"
        # Fall 32: der schlimmste Kanal bestimmt das Zeichen (IG/FB 20 h = ℹ️ allein; mit YouTube 26 h = ⚠️; IG/FB 30 h = ⚠️)
        ok &= zl(lage(5.0, ig=20.0)).startswith(INFO_Z + "IG/FB 20.0 h (Takt 12 h)")
        ok &= zl(lage(26.0, ig=20.0)) == WARN_Z + "IG/FB 20.0 h (Takt 12 h) · YouTube 26.0 h (Takt 8 h) → Nachschub: N"
        ok &= zl(lage(5.0, ig=30.0)).startswith(WARN_Z + "IG/FB 30.0 h")
        # Fall 33: --alle zeigt jede Zeile; im Takt ohne Zeichen und ohne Nachschub, mit einem Alarm-Kanal «⚠️»
        ok &= zl(lage(9.0), alle=True) == "REEL-KADENZ: IG/FB 5.0 h (Takt 12 h) · TikTok 2.0 h (Takt 6 h) · YouTube 9.0 h (Takt 8 h)"
        ok &= zl(lage(26.0), alle=True).startswith(WARN_Z) and "Nachschub" not in zl(lage(26.0), alle=True)
        # Fall 34 (echter Fall vom 08.12. 08:14 UTC): TikTok 9,7 h bei Takt 6 h, nächster Slot in 0,8 h → «ℹ️» (1,5 × 6 = 9 < 9,7 < 12)
        plan_tt = ({"TikTok": [slot("2026-12-08T12:48:00Z")]}, {"1"})
        ok &= zl(lage(5.0, tt=9.7), plan=plan_tt) == INFO_Z + "TikTok 9.7 h (Takt 6 h) · nächster geplant in 0.8 h → Nachschub: N"
        # Fall 35 (Köder): planmässig überbrückte Lücke — YouTube-Slot vor 17 h (> 2 × 8), nächster Slot in 4 h, Vorlauf-Toleranz bis 20 h → still; mit --alle ohne Zeichen
        plan_t = ({"IG/FB": [slot("2026-12-08T07:00:00Z"), slot("2026-12-08T19:00:00Z")], "TikTok": [slot("2026-12-08T11:00:00Z"), slot("2026-12-08T17:00:00Z")],
                   "YouTube": [slot("2026-12-07T19:00:00Z"), slot("2026-12-08T16:00:00Z")]}, set())
        ok &= zl([], plan=plan_t) == "" and not zl([], alle=True, plan=plan_t).startswith((WARN_Z, INFO_Z)) and "YouTube 17.0 h" in zl([], alle=True, plan=plan_t)
        # Fall 36: befunde() liefert weiter nur die Texte (Rückwärtsverträglichkeit für Aufrufer und die Fälle 1–26)
        ok &= befunde(lage(26.0), J, False, {}, None) == ["YouTube 26.0 h (Takt 8 h)"]
        # Fall 37 (Prüfer-Mangel 4): Zeitstempel NICHT leer, aber unlesbar («kaputt») → wie «nie gepostet»: Alarm, kein Absturz, kein Schweigen; die anderen Kanäle (IG/FB 5 h, TikTok 2 h) bleiben still
        kaputt = {"status": "posted-youtube", "posted_at": "kaputt", "post_url": "x:https://example.invalid/p"}
        pruefe("37a unlesbarer Zeitstempel = «nie» mit ⚠️", sicher(lambda: zl(lage(None) + [kaputt])) == WARN_Z + "YouTube nie → Nachschub: N")
        # Fall 37b (Köder): ein LESBARER Zeitstempel mit Millisekunden (so schreiben die Poster: new Date().toISOString()) ist kein «nie»; --alle zeigt das gelesene Alter
        ms = dict(post("posted-youtube", 1.0), posted_at=(J - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S.123Z"))
        pruefe("37b Köder: Zeitstempel mit Millisekunden ist lesbar", sicher(lambda: zl(lage(None) + [ms], alle=True))
               == "REEL-KADENZ: IG/FB 5.0 h (Takt 12 h) · TikTok 2.0 h (Takt 6 h) · YouTube 1.0 h (Takt 8 h)")
        # Fall 38 (Prüfer-Mangel 5): trägt der Nachschub-Teil selbst ein Warnzeichen (Netz-Stand fehlt), steht vorn «⚠️» — nie «ℹ️» vorn und «⚠️» mitten in derselben Zeile
        netz_fehlt = "ready 3 · ⚠️ Bild-Reel-Netz-Stand fehlt oder unlesbar — Poster nehmen Bild-Reels auf keinem Netz"

        def zln(rows, nachschub):
            return kadenz_zeile(rows, J, False, {}, None, nachschub=nachschub)
        pruefe("38a Hinweisstufe + Warnzeichen im Nachschub = ⚠️", zln(lage(13.0), netz_fehlt) == WARN_Z + "YouTube 13.0 h (Takt 8 h) → Nachschub: " + netz_fehlt)
        pruefe("38b Alarm bleibt Alarm", zln(lage(26.0), netz_fehlt) == WARN_Z + "YouTube 26.0 h (Takt 8 h) → Nachschub: " + netz_fehlt)
        sauber = "ready 3 · Bild-Reels auf allen Netzen erlaubt"
        pruefe("38c Köder: Nachschub ohne Warnzeichen lässt den Hinweis stehen", zln(lage(13.0), sauber) == INFO_Z + "YouTube 13.0 h (Takt 8 h) → Nachschub: " + sauber)
        pruefe("38d Köder: im Takt bleibt die Zeile still, auch bei fehlendem Netz-Stand", zln(lage(9.0), netz_fehlt) == "")
    finally:
        KANAELE.clear(); KANAELE.update(_kan)
    # --- Fall 39–41: der ECHTE Aufrufweg. Das Skript läuft als Prozess, so wie engine_keepalive.sh es startet (`python3 automation/reel_kadenz_wache.py`), in einem Wegwerf-Baum: REPO leitet sich
    # aus dem Skriptpfad ab, die Queue ist <Baum>/automation/reels_seed.csv; kein Token, kein Netz, kein Vorlauf-Plan, KEINE Netz-Stand-Datei (der Nachschub trägt also «⚠️ Bild-Reel-Netz-Stand fehlt»);
    # der Takt ist die Tabelle oben (der Baum kennt kein autopilot_takt). Ein Absturz des Prozesses = Exit ≠ 0 = gescheiterter Fall.
    def lauf(zeilen):
        """(Exit, Ausgabe); zeilen = [(Status, posted_at)]."""
        import shutil
        import subprocess
        wurzel = tempfile.mkdtemp(prefix="kadenz_lauf_")
        try:
            auto = os.path.join(wurzel, "automation")
            os.makedirs(auto)
            skript = os.path.join(auto, "reel_kadenz_wache.py")
            shutil.copy2(os.path.abspath(__file__), skript)
            with open(os.path.join(auto, "reels_seed.csv"), "w", encoding="utf-8") as f:
                f.write("id,status,posted_at,post_url\n" + "".join(f"{i},{s},{t},x:https://example.invalid/p\n" for i, (s, t) in enumerate(zeilen)))
            r = subprocess.run([sys.executable, "-I", skript], capture_output=True, text=True, encoding="utf-8", timeout=60, stdin=subprocess.DEVNULL,
                               env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": wurzel, "LANG": "C.UTF-8"})
            return r.returncode, r.stdout
        except Exception as e:
            return None, f"ABSTURZ {type(e).__name__}: {e}"
        finally:
            shutil.rmtree(wurzel, ignore_errors=True)
    jetzt = datetime.datetime.now(datetime.timezone.utc)

    def vor(h):
        return (jetzt - datetime.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rc39, out39 = lauf([("posted-ig-fb", vor(1)), ("posted-tiktok", vor(1)), ("posted-youtube", "kaputt")])
    pruefe("39 echter Lauf: unlesbarer Zeitstempel → ⚠️ «nie»", rc39 == 0 and out39.startswith("⚠️ REEL-KADENZ: YouTube nie → Nachschub: "))
    t_yt = KANAELE["YouTube"][1]
    h_yt = 1.75 * t_yt                                            # zwischen 1,5 × und 2 × Takt = Hinweisstufe
    rc40, out40 = lauf([("posted-ig-fb", vor(1)), ("posted-tiktok", vor(1)), ("posted-youtube", vor(h_yt))])
    pruefe("40 echter Lauf: Hinweisstufe + fehlender Netz-Stand = ⚠️", rc40 == 0 and out40.startswith(f"⚠️ REEL-KADENZ: YouTube {h_yt:.1f} h (Takt {t_yt} h) → Nachschub: "))
    pruefe("41 echter Lauf: Nachschub-Teil = Vorrat · Netz-Stand · Logs-Hinweis, in dieser Reihenfolge",
           rc40 == 0 and re.search(" → Nachschub: ready 0 · .*Bild-Reel-Netz-Stand.*" + re.escape(LOGS_HINWEIS) + r"\s*$", out40, re.S) is not None)
    ok &= all(b for _, b in neu)
    print("TEST", "BESTANDEN" if ok else "GESCHEITERT", b2, b3, b4, b5, "| plan:", b6, b6b, b7, b8, b9)
    if not all(b for _, b in neu):
        print("  gescheiterte Fälle (37–41):", "; ".join(n for n, b in neu if not b))
    return 0 if ok else 1


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(test())
    try:   # 03.12.2026: Takt aus EINER Quelle (social_autopilot.sh) statt der Tabelle oben; nicht lesbar → die Tabelle gilt weiter
        import autopilot_takt
        _t = autopilot_takt.takt_stunden()
        for _k, _n in (("IG/FB", "instagram"), ("TikTok", "tiktok"), ("YouTube", "youtube")):
            KANAELE[_k] = (KANAELE[_k][0], _t[_n])
    except Exception:
        pass
    rows = list(csv.DictReader(open(os.path.join(REPO, "automation/reels_seed.csv"))))
    ids = {m.group(1) for r in rows for m in [OHNE_URL_RE.match((r.get("post_url") or "").strip())] if m}
    z = kadenz_zeile(rows, datetime.datetime.now(datetime.timezone.utc), "--alle" in sys.argv, metricool_termine(ids), plan_lesen())
    if z:
        print(z)
