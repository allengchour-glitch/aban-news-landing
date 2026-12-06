#!/usr/bin/env python3
"""Tägliche Bilanz aller Zeitplan-Workflows (nur lesend): meldet per Telegram, was dauerhaft rot ist oder ausbleibt.

Warum: Von 22 Zeitplan-Workflows waren am 06.12.2026 drei seit Tagen oder Wochen rot (fortura-bestand 3 Tage,
image-audit 3 Wochen), ohne dass es jemand sah: jeder Workflow meldet nur sich selbst, und ein roter Lauf bleibt
in der Liste unbemerkt. Eine Meldung am Tag, gesammelt, nur bei Befund. Der Lauf selbst wird nie rot wegen eines
Befunds (sonst Alarm über Alarm); nur wenn GitHub nicht lesbar ist, endet er mit Exit 1.

Regeln (festgelegt vor der Messung):
  rot       = die zwei neuesten abgeschlossenen Zeitplanläufe endeten beide mit failure oder timed_out
  ausbleibt = der neueste Zeitplanlauf ist älter als 36 Stunden (täglich) bzw. 9 Tage (Wochentag im Cron)
  Abgebrochene (cancelled), übersprungene und laufende Läufe zählen weder als rot noch als grün.
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROT = {"failure", "timed_out"}
IGNORIERT = {"cancelled", "skipped", "neutral", None}
TAEGLICH_H, WOECHENTLICH_H = 36, 9 * 24


def cron_zeilen(text):
    return [m.group(1) for m in re.finditer(r"^\s*-\s*cron:\s*['\"]([^'\"]+)['\"]", text, re.M)]


def erlaubtes_alter_h(crons):
    """Strengste Erwartung gewinnt: ein Zeitplan mit Wochentag gilt als wöchentlich, jeder andere als täglich."""
    if not crons:
        return None
    alter = []
    for c in crons:
        f = c.split()
        alter.append(WOECHENTLICH_H if len(f) == 5 and f[4] != "*" and f[2] == "*" else TAEGLICH_H)
    return max(alter)


def bewerten(runs, jetzt, erlaubt_h):
    """runs: workflow_runs von GitHub (neueste zuerst). Gibt (befund, text) zurück; befund None = in Ordnung."""
    if not isinstance(runs, list):
        return "unlesbar", "Antwort von GitHub nicht lesbar"
    if not runs:
        return "ausbleibt", "kein Zeitplanlauf gefunden"
    neu = runs[0]
    try:
        alter_h = (jetzt - datetime.fromisoformat(neu["created_at"].replace("Z", "+00:00"))).total_seconds() / 3600
    except Exception:
        return "unlesbar", "Zeit des neuesten Laufs unlesbar"
    if alter_h > erlaubt_h:
        return "ausbleibt", f"letzter Zeitplanlauf vor {round(alter_h)} Stunden (erwartet höchstens {erlaubt_h})"
    fertig = [r for r in runs if r.get("status") == "completed" and r.get("conclusion") not in IGNORIERT]
    if len(fertig) >= 2 and all(r["conclusion"] in ROT for r in fertig[:2]):
        n = 0
        for r in fertig:
            if r["conclusion"] in ROT:
                n += 1
            else:
                break
        return "rot", f"{n}{'+' if n == len(fertig) else ''} Läufe in Folge rot, neuester {neu['created_at'][:10]}"
    return None, "in Ordnung"


def holen(repo, token, datei):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/actions/workflows/{datei}/runs?per_page=6&event=schedule",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "lauf-bilanz"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r).get("workflow_runs")


def telegram(text):
    t, c = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not t or not c:
        print("Telegram nicht eingerichtet")
        return False
    try:
        data = json.dumps({"chat_id": c, "text": text, "disable_web_page_preview": True}).encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{t}/sendMessage", data, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20):
            return True
    except Exception as e:
        print("Telegram nicht erreichbar:", type(e).__name__)
        return False


def bericht(befunde):
    zeilen = [f"abannews Automations-Bilanz: {len(befunde)} Zeitplan-Workflow(s) mit Befund"]
    for datei, art, text in befunde:
        zeilen.append(f"• {datei.replace('.yml', '')}: {text}")
    return "\n".join(zeilen)


def main(ordner=".github/workflows", repo=None, token=None, hole=holen, jetzt=None, sende=telegram):
    repo = repo or os.environ.get("GITHUB_REPOSITORY") or "allengchour-glitch/aban-news-landing"
    token = token or os.environ.get("GH_TOKEN", "")
    jetzt = jetzt or datetime.now(timezone.utc)
    befunde, unlesbar, geprueft = [], 0, 0
    for f in sorted(Path(ordner).glob("*.yml")):
        erlaubt = erlaubtes_alter_h(cron_zeilen(f.read_text(encoding="utf-8")))
        if erlaubt is None:
            continue
        geprueft += 1
        try:
            art, text = bewerten(hole(repo, token, f.name), jetzt, erlaubt)
        except Exception as e:
            art, text = "unlesbar", f"Abruf gescheitert ({type(e).__name__})"
        if art == "unlesbar":
            unlesbar += 1
        elif art:
            befunde.append((f.name, art, text))
    print(f"Zeitplan-Workflows geprüft: {geprueft}, Befunde: {len(befunde)}, nicht lesbar: {unlesbar}")
    for d, a, t in befunde:
        print(f"  {a:9} {d}: {t}")
    if geprueft and unlesbar * 2 > geprueft:
        print("Mehr als die Hälfte nicht lesbar: kein Urteil möglich")
        return 1
    if befunde:
        sende(bericht(befunde))
    return 0


if __name__ == "__main__":
    sys.exit(main())
