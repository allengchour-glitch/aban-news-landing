#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""actions_zeitplan_wache.py — Wächter für GitHub-Actions-Zeitpläne auf origin/main (21.12.2026).

WARUM: fortura-bestand.yml scheiterte auf main ab 02.12. JEDEN Tag (Login von Fortura abgelehnt — Repo-Secrets tragen die alten
Zugangsdaten), image-audit.yml war 17.11.–01.12. rot. Niemand merkte es drei Wochen lang: es gab keinen Wächter für Actions.
Dieser Lauf liest nur (GitHub REST über `gh api`, git ohne checkout) und druckt EINE Ampelzeile.

  python3 automation/actions_zeitplan_wache.py --wache       Ampelzeile + Bericht dropship/ACTIONS-ZEITPLAN.md (überschreiben)
  python3 automation/actions_zeitplan_wache.py --selbsttest  hermetisch (kein Netz, schreibt nichts)
  python3 automation/actions_zeitplan_wache.py --mutation    Mutationsprobe: Kopie unter /tmp, je Schutzbedingung ein Mutant, der rot werden muss

Regeln:
  - Zeitplan-Workflow = Datei unter .github/workflows auf origin/main mit einer Zeile «schedule:» (nicht auskommentiert). GitHub liest
    Zeitpläne NUR von main (CLAUDE.md, «4 von 167» im Sitzungszweig) — darum nie der Arbeitszweig. `git fetch -q origin main` nur, wenn
    origin/main fehlt oder FETCH_HEAD älter als 12 h ist.
  - Läufe: actions/workflows/<datei>/runs?event=schedule&branch=main&per_page=20 (eine Seite, kein --paginate). Jeder Lauf wird zusätzlich
    lokal auf event=schedule und head_branch=main gefiltert.
  - Rot in Folge: conclusion failure/timed_out/startup_failure zählt; cancelled/skipped/neutral/stale und laufende Läufe werden übersprungen
    (weder gezählt noch Abbruch); success beendet die Serie. ⚠️ ab 3 in Folge. Reicht die Serie über das Fenster (20 Läufe), steht «≥».
  - Für jeden ⚠️-Workflow: Log des jüngsten Fehljobs (actions/jobs/<id>/logs), nur Zeilen mit ##[error]/FEHLER/abgelehnt (ohne die
    Befehls-Echos «[36;1m»), Abgleich mit dropship/_actions_bekannt.tsv (workflow, muster_im_log, ursache, wer_behebt, seit).
    Kein Muster passt = «UNBEKANNT» (laut).
  - Exit 0 = alle grün, 1 = nur bekannte rote, 2 = mindestens ein unbekannter roter, 3 = unklar (Netz-/API-Fehler; NIE «alle grün»).
"""
import datetime as dt
import json
import os
import re
import signal
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GH_REPO = "allengchour-glitch/aban-news-landing"
BEKANNT_TSV = os.path.join(REPO, "dropship", "_actions_bekannt.tsv")
BERICHT = os.path.join(REPO, "dropship", "ACTIONS-ZEITPLAN.md")
SCHWELLE = 3
FENSTER = 20
ROT = ("failure", "timed_out", "startup_failure")
UEBERSPRINGEN = ("cancelled", "skipped", "neutral", "stale", "action_required", None)
WARN = "\u26a0\ufe0f"
FETCH_ALTER_S = 12 * 3600


class NetzFehler(Exception):
    pass


# ---------------------------------------------------------------- reine Funktionen (Selbsttest)

def ist_zeitplan(yaml_text):
    """Rein: Auslöser «schedule:» mit einer «- cron:»-Zeile als nächster Inhaltszeile (Kommentare/Leerzeilen übersprungen).
    Ein JOB namens «schedule:» (metricool-schedule.yml, gemessen 21.12.) ist kein Zeitplan — darum der cron-Nachweis."""
    zeilen = [z for z in (yaml_text or "").splitlines() if z.strip() and not z.lstrip().startswith("#")]
    for i, z in enumerate(zeilen[:-1]):
        if re.match(r"^\s*schedule\s*:\s*$", z) and re.match(r"^\s*-\s*cron\s*:", zeilen[i + 1]):
            return True
    return False


def runs_pfad(datei):
    """Rein: REST-Pfad der Zeitplan-Läufe auf main, eine Seite."""
    return f"repos/{GH_REPO}/actions/workflows/{datei}/runs?event=schedule&branch=main&per_page={FENSTER}"


def zaehle(runs):
    """Rein: runs = Liste wie die API (jüngste zuerst ODER beliebig — wird nach created_at sortiert).
    → dict(rot, voll, seit, letzter_erfolg, letzter_lauf, letzter_rot_id, gesehen)."""
    eigene = [r for r in runs if r.get("event") == "schedule" and r.get("head_branch") == "main"]
    eigene.sort(key=lambda r: r.get("created_at") or "", reverse=True)
    erg = {"rot": 0, "voll": False, "seit": None, "letzter_erfolg": None, "letzter_lauf": None, "letzter_rot_id": None, "gesehen": len(eigene)}
    if eigene:
        erg["letzter_lauf"] = (eigene[0].get("created_at"), eigene[0].get("conclusion") or eigene[0].get("status"))
    beendet = False
    for r in eigene:
        if r.get("status") != "completed":
            continue
        c = r.get("conclusion")
        if c == "success":
            erg["letzter_erfolg"] = r.get("created_at")
            beendet = True
            break
        if c in ROT:
            erg["rot"] += 1
            erg["seit"] = r.get("created_at")
            if erg["letzter_rot_id"] is None:
                erg["letzter_rot_id"] = r.get("id")
            continue
        # cancelled/skipped/…: überspringen
    erg["voll"] = (not beendet) and erg["rot"] > 0 and len(runs) >= FENSTER
    return erg


def ist_warn(erg):
    return erg["rot"] >= SCHWELLE


def log_zeilen(log_text):
    """Rein: nur die Fehlerzeilen eines Job-Logs (##[error]/FEHLER/abgelehnt), ohne Befehls-Echos und ohne Zeitstempel."""
    aus = []
    for z in (log_text or "").splitlines():
        if "[36;1m" in z:
            continue
        if "##[error]" in z or "FEHLER" in z or "abgelehnt" in z:
            aus.append(re.sub(r"^\d{4}-\d\d-\d\dT[\d:.]+Z\s*", "", z).strip())
    return aus


def lade_bekannt(text):
    """Rein: TSV-Text → Liste von dicts (Kopfzeile workflow, muster_im_log, ursache, wer_behebt, seit)."""
    zeilen = [z for z in (text or "").splitlines() if z.strip() and not z.startswith("#")]
    if not zeilen:
        return []
    kopf = zeilen[0].split("\t")
    return [dict(zip(kopf, z.split("\t"))) for z in zeilen[1:]]


def ordne_zu(datei, zeilen, bekannt):
    """Rein: passende Zeile aus bekannt (gleiche Datei UND Muster in einer Fehlerzeile) oder None (= UNBEKANNT)."""
    for b in bekannt:
        if b.get("workflow") == datei and b.get("muster_im_log") and any(b["muster_im_log"] in z for z in zeilen):
            return b
    return None


def kurz(ursache):
    """Rein: Ursache bis vor «(» bzw. «;» — für die Ampelzeile."""
    return re.split(r"\s*[(;]", ursache or "", maxsplit=1)[0].strip()


def datum(iso):
    if not iso:
        return "?"
    return f"{iso[8:10]}.{iso[5:7]}."


def ampel(gesamt, rote, fehler=None):
    """Rein: (zeile, exit). rote = Liste dicts(name, erg, bekannt|None). fehler = Grund → unklar."""
    if fehler:
        return f"ACTIONS: unklar ({fehler})", 3
    warn = [r for r in rote if ist_warn(r["erg"])]
    if not warn:
        leise = [r for r in rote if r["erg"]["rot"] > 0]
        zusatz = f" ({len(leise)} mit 1–2 roten Läufen: {', '.join(r['name'] for r in leise)})" if leise else ""
        return f"ACTIONS: {gesamt} Zeitplan-Workflows · alle grün{zusatz}", 0
    teile, unbekannt = [], False
    for r in warn:
        e, b = r["erg"], r["bekannt"]
        n = f"{'≥' if e['voll'] else ''}{e['rot']}"
        seit = datum(b["seit"]) if (b and e["voll"] and b.get("seit")) else datum(e["seit"])
        if b:
            wer = re.split(r"\s*\(", b.get("wer_behebt", ""), maxsplit=1)[0]
            teile.append(f"{r['name']} {n}× rot seit {seit} (bekannt: {kurz(b.get('ursache'))}, {wer})")
        else:
            unbekannt = True
            teile.append(f"{r['name']} {n}× rot seit {seit} (UNBEKANNT: {(r.get('log') or ['kein Fehlertext'])[0][:120]})")
    return f"{WARN} ACTIONS: " + " · ".join(teile), (2 if unbekannt else 1)


# ---------------------------------------------------------------- Netz / git

def gh(pfad, roh=False):
    try:
        p = subprocess.run(["gh", "api", pfad], cwd=REPO, capture_output=True, text=True, timeout=90)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise NetzFehler(f"gh api {pfad.split('?')[0]}: {type(e).__name__}")
    if p.returncode != 0:
        raise NetzFehler(f"gh api {pfad.split('?')[0]}: {(p.stderr or '').strip().splitlines()[-1:] or ['Exit ' + str(p.returncode)]}")
    return p.stdout if roh else json.loads(p.stdout)


def git(*args, timeout=60):
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, timeout=timeout)


def zeitplan_dateien():
    fh = os.path.join(REPO, ".git", "FETCH_HEAD")
    hat = git("rev-parse", "--verify", "-q", "origin/main").returncode == 0
    alt = (not os.path.exists(fh)) or (dt.datetime.now().timestamp() - os.path.getmtime(fh) > FETCH_ALTER_S)
    if not hat or alt:
        f = git("fetch", "-q", "origin", "main", timeout=120)
        if f.returncode != 0 and not hat:
            raise NetzFehler("git fetch origin main gescheitert")
    ls = git("ls-tree", "--name-only", "origin/main", ".github/workflows/")
    if ls.returncode != 0:
        raise NetzFehler("git ls-tree origin/main gescheitert")
    aus = []
    for pfad in ls.stdout.split():
        if not pfad.endswith((".yml", ".yaml")):
            continue
        s = git("show", f"origin/main:{pfad}")
        if s.returncode == 0 and ist_zeitplan(s.stdout):
            aus.append(os.path.basename(pfad))
    stand = git("log", "-1", "--format=%cI %h", "origin/main").stdout.strip()
    return aus, stand


def messen():
    dateien, stand = zeitplan_dateien()
    if not dateien:
        raise NetzFehler("keine Zeitplan-Workflows auf origin/main gefunden (Messung unplausibel)")
    try:
        bekannt = lade_bekannt(open(BEKANNT_TSV, encoding="utf-8").read())
    except OSError:
        bekannt = []
    zeilen = []
    for d in dateien:
        wf = gh(f"repos/{GH_REPO}/actions/workflows/{d}")
        runs = gh(runs_pfad(d)).get("workflow_runs", [])
        erg = zaehle(runs)
        r = {"name": d.rsplit(".", 1)[0], "datei": d, "state": wf.get("state"), "erg": erg, "bekannt": None, "log": None}
        if ist_warn(erg) and erg["letzter_rot_id"]:
            jobs = gh(f"repos/{GH_REPO}/actions/runs/{erg['letzter_rot_id']}/jobs").get("jobs", [])
            fj = [j for j in jobs if j.get("conclusion") in ROT] or jobs
            log = gh(f"repos/{GH_REPO}/actions/jobs/{fj[0]['id']}/logs", roh=True) if fj else ""
            r["log"] = log_zeilen(log)
            r["bekannt"] = ordne_zu(d, r["log"], bekannt)
        zeilen.append(r)
    return zeilen, stand


def bericht(zeilen, stand, zeile):
    jetzt = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    t = [f"# GitHub-Actions-Zeitpläne auf main — Stand {jetzt}", "",
         f"Erzeugt von `automation/actions_zeitplan_wache.py --wache` (überschreibt diese Datei). origin/main: {stand}.", "",
         f"**Ampel:** {zeile}", "",
         f"Regel: ⚠️ ab {SCHWELLE} Fehlschlägen in Folge (failure/timed_out/startup_failure; cancelled/skipped übersprungen), Fenster {FENSTER} Zeitplan-Läufe auf main.",
         "Bekannte Ursachen: `dropship/_actions_bekannt.tsv`.", "",
         "| Workflow | Zustand | letzter Lauf | Ergebnis | rot in Folge | letzter Erfolg | Ursache |",
         "|---|---|---|---|---|---|---|"]
    for r in sorted(zeilen, key=lambda r: (-r["erg"]["rot"], r["datei"])):
        e = r["erg"]
        ll = e["letzter_lauf"] or (None, "—")
        rot = f"{'≥' if e['voll'] else ''}{e['rot']}" + (" ⚠️" if ist_warn(e) else "")
        erf = (e["letzter_erfolg"] or "")[:16].replace("T", " ") or ("vor dem Fenster" if e["gesehen"] else "—")
        urs = ""
        if ist_warn(e):
            urs = (f"bekannt: {r['bekannt']['ursache']} — {r['bekannt']['wer_behebt']}" if r["bekannt"]
                   else "UNBEKANNT: " + " / ".join((r["log"] or ["kein Fehlertext"])[:2])[:200])
        t.append(f"| {r['datei']} | {r['state']} | {(ll[0] or '—')[:16].replace('T', ' ')} | {ll[1]} | {rot} | {erf} | {urs.replace('|', '/')} |")
    nicht_aktiv = [r["datei"] for r in zeilen if r["state"] != "active"]
    if nicht_aktiv:
        t += ["", "Hinweis: nicht aktiv (Zeitplan läuft nicht, kein Rot möglich): " + ", ".join(nicht_aktiv)]
    open(BERICHT, "w", encoding="utf-8").write("\n".join(t) + "\n")


def wache():
    try:
        zeilen, stand = messen()
    except NetzFehler as e:
        z, rc = ampel(0, [], fehler=str(e)[:200])
        print(z)
        return rc
    except Exception as e:   # alles Unerwartete ist «unklar», nie «grün»
        z, rc = ampel(0, [], fehler=f"{type(e).__name__}: {e}"[:200])
        print(z)
        return rc
    z, rc = ampel(len(zeilen), zeilen)
    print(z)
    try:
        bericht(zeilen, stand, z)
    except OSError as e:
        print(f"Bericht nicht geschrieben: {e}")
    return rc


# ---------------------------------------------------------------- Selbsttest

def _lauf(i, concl, status="completed", event="schedule", branch="main", tag=None):
    return {"id": i, "status": status, "conclusion": concl, "event": event, "head_branch": branch,
            "created_at": f"2026-12-{tag if tag else 30 - i:02d}T10:00:00Z"}


def selbsttest():
    fehler, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {ist!r} ≠ {soll!r}")
    # Zählfunktion
    gruen = [_lauf(1, "success"), _lauf(2, "failure")]
    gleich("grün: jüngster Lauf Erfolg → 0 rot", zaehle(gruen)["rot"], 0)
    gleich("grün: letzter Erfolg erkannt", zaehle(gruen)["letzter_erfolg"], "2026-12-29T10:00:00Z")
    rot3 = [_lauf(1, "failure"), _lauf(2, "timed_out"), _lauf(3, "startup_failure"), _lauf(4, "success")]
    gleich("3 rot (failure/timed_out/startup_failure) → 3", zaehle(rot3)["rot"], 3)
    gleich("3 rot → ⚠️", ist_warn(zaehle(rot3)), True)
    gleich("3 rot: seit = ältester roter Lauf der Serie", zaehle(rot3)["seit"], "2026-12-27T10:00:00Z")
    gleich("3 rot: jüngster roter Lauf = id 1", zaehle(rot3)["letzter_rot_id"], 1)
    rot2 = [_lauf(1, "failure"), _lauf(2, "failure"), _lauf(3, "success"), _lauf(4, "failure")]
    gleich("2 rot → 2, kein ⚠️", (zaehle(rot2)["rot"], ist_warn(zaehle(rot2))), (2, False))
    rcr = [_lauf(1, "failure"), _lauf(2, "cancelled"), _lauf(3, "failure"), _lauf(4, "success")]
    gleich("rot-cancelled-rot = 2 in Folge", zaehle(rcr)["rot"], 2)
    rcr3 = [_lauf(1, "failure"), _lauf(2, "cancelled"), _lauf(3, "skipped"), _lauf(4, "failure"), _lauf(5, "failure"), _lauf(6, "success")]
    gleich("cancelled/skipped unterbrechen die Serie nicht → 3", zaehle(rcr3)["rot"], 3)
    gleich("leer → 0 rot, kein Erfolg, kein ⚠️", (zaehle([])["rot"], zaehle([])["letzter_erfolg"], ist_warn(zaehle([]))), (0, None, False))
    laeuft = [_lauf(1, None, status="in_progress"), _lauf(2, "failure"), _lauf(3, "failure"), _lauf(4, "failure")]
    gleich("laufender Lauf wird übersprungen", zaehle(laeuft)["rot"], 3)
    fremd = [_lauf(1, "failure", branch="claude/x"), _lauf(2, "failure", event="push"), _lauf(3, "failure"), _lauf(4, "success")]
    gleich("branch/event-Filter: fremder Zweig und push zählen nicht", zaehle(fremd)["rot"], 1)
    fremd3 = [_lauf(1, "success", branch="claude/x"), _lauf(2, "success", event="workflow_dispatch"), _lauf(3, "failure"), _lauf(4, "failure"), _lauf(5, "failure")]
    gleich("branch/event-Filter: Erfolg auf fremdem Zweig/Handstart beendet die Serie nicht", zaehle(fremd3)["rot"], 3)
    unsort = [_lauf(4, "success"), _lauf(1, "failure"), _lauf(3, "failure"), _lauf(2, "failure")]
    gleich("Reihenfolge der API egal (sortiert nach created_at)", zaehle(unsort)["rot"], 3)
    voll = [_lauf(i, "failure", tag=28 - i) for i in range(FENSTER)]
    gleich("Serie über das ganze Fenster → voll (≥)", (zaehle(voll)["rot"], zaehle(voll)["voll"]), (FENSTER, True))
    gleich("Serie mit Erfolg im Fenster → nicht voll", zaehle(rot3)["voll"], False)
    gleich("runs_pfad filtert event=schedule und branch=main, eine Seite 20",
           ("event=schedule" in runs_pfad("a.yml"), "branch=main" in runs_pfad("a.yml"), "per_page=20" in runs_pfad("a.yml"), "page=" in runs_pfad("a.yml").replace("per_page=", "")),
           (True, True, True, False))
    gleich("ist_zeitplan: schedule erkannt", ist_zeitplan("on:\n  schedule:\n    - cron: '0 * * * *'\n"), True)
    gleich("ist_zeitplan: auskommentiert zählt nicht", ist_zeitplan("on:\n  # schedule:\n  #   - cron: '0 * * * *'\n  push:\n"), False)
    gleich("ist_zeitplan: Kommentar zwischen schedule und cron stört nicht", ist_zeitplan("on:\n  schedule:\n    # täglich\n    - cron: '29 5 * * *'\n"), True)
    gleich("ist_zeitplan: ein JOB namens schedule ist kein Zeitplan", ist_zeitplan("on:\n  push:\njobs:\n  schedule:\n    runs-on: ubuntu-latest\n"), False)
    # Log + Muster
    log = ("2026-12-21T11:15:43.5463466Z   Login von Fortura abgelehnt (API-Fehlercode 400). Zugangsdaten falsch\n"
           "2026-12-21T11:15:43.5603375Z [36;1m  echo '```'; zeilen '^(Fortura-Feed|HINWEIS|FEHLER|OFFEN|  )' lauf-feed.txt[0m\n"
           "2026-12-21T11:15:43.5500649Z ##[error]Process completed with exit code 2.\nnormale Zeile\n")
    lz = log_zeilen(log)
    gleich("log_zeilen: Fehlerzeilen ohne Befehls-Echo, ohne Zeitstempel", lz, ["Login von Fortura abgelehnt (API-Fehlercode 400). Zugangsdaten falsch", "##[error]Process completed with exit code 2."])
    tsv = ("workflow\tmuster_im_log\tursache\twer_behebt\tseit\n"
           "fortura-bestand.yml\tLogin von Fortura abgelehnt\tRepo-Secrets X/Y veraltet (neu seit Dez.); lokal ok\tBetreiber (GitHub Settings → Secrets)\t2026-12-02\n")
    bk = lade_bekannt(tsv)
    gleich("lade_bekannt: 1 Zeile, Spalten", (len(bk), sorted(bk[0])), (1, ["muster_im_log", "seit", "ursache", "wer_behebt", "workflow"]))
    gleich("Muster passt → bekannt", (ordne_zu("fortura-bestand.yml", lz, bk) or {}).get("seit"), "2026-12-02")
    gleich("Muster passt nicht → UNBEKANNT (None)", ordne_zu("fortura-bestand.yml", ["##[error]Process completed with exit code 1.", "Timeout"], bk), None)
    gleich("anderer Workflow mit gleichem Muster → UNBEKANNT", ordne_zu("image-audit.yml", lz, bk), None)
    gleich("kurz(): bis vor «(»", kurz("Repo-Secrets X/Y veraltet (neu seit Dez.); lokal ok"), "Repo-Secrets X/Y veraltet")
    # Ampel
    e3 = zaehle(rot3)
    eg = zaehle(gruen)
    gleich("Ampel grün", ampel(5, [{"name": "a", "erg": eg, "bekannt": None}]), ("ACTIONS: 5 Zeitplan-Workflows · alle grün", 0))
    gleich("Ampel grün mit 2 rot nennt sie, bleibt Exit 0", ampel(5, [{"name": "b", "erg": zaehle(rot2), "bekannt": None}]),
           ("ACTIONS: 5 Zeitplan-Workflows · alle grün (1 mit 1–2 roten Läufen: b)", 0))
    zb, rb = ampel(5, [{"name": "fortura-bestand", "erg": e3, "bekannt": bk[0]}])
    gleich("Ampel bekannt → Exit 1, beginnt mit ⚠️ ACTIONS", (rb, zb.startswith(WARN + " ACTIONS: ")), (1, True))
    gleich("Ampel bekannt: Text", zb, f"{WARN} ACTIONS: fortura-bestand 3× rot seit 27.12. (bekannt: Repo-Secrets X/Y veraltet, Betreiber)")
    ev = zaehle(voll)
    gleich("Ampel bekannt + Fenster voll: ≥ und seit aus der Tabelle",
           ampel(5, [{"name": "fortura-bestand", "erg": ev, "bekannt": bk[0]}])[0], f"{WARN} ACTIONS: fortura-bestand ≥20× rot seit 02.12. (bekannt: Repo-Secrets X/Y veraltet, Betreiber)")
    zu, ru = ampel(5, [{"name": "fortura-bestand", "erg": e3, "bekannt": bk[0]}, {"name": "x", "erg": e3, "bekannt": None, "log": ["##[error]kaputt"]}])
    gleich("Ampel unbekannt (neben bekannt) → Exit 2 und «UNBEKANNT»", (ru, "UNBEKANNT: ##[error]kaputt" in zu), (2, True))
    zn, rn = ampel(0, [], fehler="gh api: HTTP 502")
    gleich("Netzfehler → «unklar», Exit 3, nie «grün»", (zn, rn, "grün" in zn), ("ACTIONS: unklar (gh api: HTTP 502)", 3, False))
    zn2, rn2 = ampel(5, [{"name": "a", "erg": eg, "bekannt": None}], fehler="x")
    gleich("Netzfehler schlägt grüne Teilmessung", (rn2, "unklar" in zn2), (3, True))
    # gh(): Exit ≠ 0 von `gh api` muss NetzFehler werfen (sonst leere Läufe = «alle grün»; Prüfer 21.12.)
    alt_run = subprocess.run
    try:
        subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a[0] if a else [], 1, "", "HTTP 502: Bad Gateway\n")
        try:
            gh("repos/x/y/actions/workflows/a.yml/runs?event=schedule")
            gleich("gh(): Exit 1 → NetzFehler", "kein Fehler", "NetzFehler")
        except NetzFehler as e:
            gleich("gh(): Exit 1 → NetzFehler mit stderr", "HTTP 502" in str(e), True)
    finally:
        subprocess.run = alt_run
    # wache(): ein Netzfehler beim Messen wird «unklar» (Startweg, mit ersetztem messen)
    import contextlib
    import io
    g = globals()
    alt = g["messen"]
    for was, ex in (("NetzFehler", NetzFehler("gh api x: HTTP 502")), ("RuntimeError", RuntimeError("kaputt"))):
        def boom(ex=ex):
            raise ex
        buf = io.StringIO()
        try:
            g["messen"] = boom
            with contextlib.redirect_stdout(buf):
                rc = wache()
        finally:
            g["messen"] = alt
        gleich(f"wache(): {was} beim Messen → unklar, Exit 3", (rc, buf.getvalue().startswith("ACTIONS: unklar (")), (3, True))
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK ({n[0]} Prüfungen)")
    return 0


MUTATIONEN = [   # (Name, Muster, Ersatz) — Muster muss genau 1× ausserhalb von selbsttest()/mutation()/MUTATIONEN stehen
    ("Schwelle 2 statt 3 (2 rot würde ⚠️)", "SCHWELLE = 3", "SCHWELLE = 2"),
    ("Schwelle 4 statt 3 (3 rot bliebe grün)", "SCHWELLE = 3", "SCHWELLE = 4"),
    ("cancelled beendet die Serie wie ein Erfolg", '        if c == "success":\n', '        if c in ("success", "cancelled"):\n'),
    ("cancelled zählt als rot", 'ROT = ("failure", "timed_out", "startup_failure")', 'ROT = ("failure", "timed_out", "startup_failure", "cancelled")'),
    ("timed_out zählt nicht als rot", 'ROT = ("failure", "timed_out", "startup_failure")', 'ROT = ("failure", "startup_failure")'),
    ("Zweig-Filter weg (lokal)", ' and r.get("head_branch") == "main"]', "]"),
    ("Ereignis-Filter weg (lokal)", 'r.get("event") == "schedule" and ', ""),
    ("Zweig-Filter weg (API-Pfad)", "event=schedule&branch=main&per_page={FENSTER}", "event=schedule&per_page={FENSTER}"),
    ("Ereignis-Filter weg (API-Pfad)", "runs?event=schedule&branch=main&per_page={FENSTER}", "runs?branch=main&per_page={FENSTER}"),
    ("Netzfehler ergibt «alle grün»", '        return f"ACTIONS: unklar ({fehler})", 3\n', '        return f"ACTIONS: {gesamt} Zeitplan-Workflows · alle grün", 0\n'),
    ("unerwarteter Fehler in wache() wird verschluckt (grün)", '        z, rc = ampel(0, [], fehler=f"{type(e).__name__}: {e}"[:200])\n', '        z, rc = ampel(0, [])\n'),
    ("unbekannte rote geben Exit 1 wie bekannte", "(2 if unbekannt else 1)", "1"),
    ("jedes Muster gilt als bekannt", 'if b.get("workflow") == datei and b.get("muster_im_log") and any(b["muster_im_log"] in z for z in zeilen):',
     'if b.get("workflow") == datei:'),
    ("Workflow-Name wird beim Zuordnen ignoriert", 'if b.get("workflow") == datei and b.get("muster_im_log")', 'if b.get("muster_im_log")'),
    ("Zeitplan-Erkennung ohne cron-Nachweis (Job «schedule:» zählt)", 'if re.match(r"^\\s*schedule\\s*:\\s*$", z) and re.match(r"^\\s*-\\s*cron\\s*:", zeilen[i + 1]):', 'if re.match(r"^\\s*schedule\\s*:\\s*$", z):'),
    ("gh() verschluckt Exit ≠ 0 (leere Antwort = «alle grün»)", "    if p.returncode != 0:\n        raise NetzFehler(", "    if p.returncode != 0:\n        return {} if not roh else \"\"\n        raise NetzFehler("),
    ("Befehls-Echos bleiben im Log", '        if "[36;1m" in z:\n            continue\n', ""),
]


def mutation():
    if os.environ.get("ACTIONS_WACHE_MUTATION"):
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf")
        return 2
    import tempfile
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    import ast
    sperr = []
    zl = [0]
    for z in quelle.split("\n"):
        zl.append(zl[-1] + len(z) + 1)
    for k in ast.parse(quelle).body:
        if (isinstance(k, ast.FunctionDef) and k.name in ("selbsttest", "mutation", "_lauf")) or \
           (isinstance(k, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "MUTATIONEN" for t in k.targets)):
            sperr.append((zl[k.lineno - 1], zl[k.end_lineno]))
    td = tempfile.mkdtemp(prefix="actions_wache_mut_", dir="/tmp")
    env = dict(os.environ, ACTIONS_WACHE_MUTATION="1")

    def test(pfad):
        p = subprocess.Popen([sys.executable, "-I", pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, start_new_session=True)
        try:
            return p.wait(timeout=60)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            return 124
    kontrolle = os.path.join(td, "kontrolle.py")
    open(kontrolle, "w", encoding="utf-8").write(quelle)
    if test(kontrolle) != 0:
        print("KONTROLLE ROT: unveränderte Kopie besteht den Selbsttest nicht — Probe wertlos")
        return 1
    erkannt, ueber = 0, []
    for name, alt, neu in MUTATIONEN:
        treffer = [m.start() for m in re.finditer(re.escape(alt), quelle) if not any(v < m.end() and m.start() < b for v, b in sperr)]
        if len(treffer) != 1:
            ueber.append(f"{name}: Muster {len(treffer)}× im Programmcode")
            continue
        mut = quelle[:treffer[0]] + neu + quelle[treffer[0] + len(alt):]
        kopie = os.path.join(td, "mutant.py")
        open(kopie, "w", encoding="utf-8").write(mut)
        if test(kopie) != 0:
            erkannt += 1
            print(f"  ✓ erkannt: {name}")
        else:
            ueber.append(name)
            print(f"  ✗ ÜBERLEBT: {name}")
    import shutil
    shutil.rmtree(td, ignore_errors=True)
    print(f"MUTATIONSPROBE: {erkannt} von {len(MUTATIONEN)} erkannt · Kopien unter {td} (danach gelöscht) · unveränderte Kopie grün")
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a == ["--mutation"]:
        sys.exit(mutation())
    if a in ([], ["--wache"]):
        sys.exit(wache())
    print("Unbekanntes Argument — nichts gestartet.", file=sys.stderr)
    sys.exit(2)
