#!/usr/bin/env python3
"""Bereitet den Verbesserungsbericht lokal auf. Kein automatischer Telegram-Versand."""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "reports" / "IMPROVEMENT-REPORT.md"
GROWTH = ROOT / "reports" / "GROWTH-AUDIT.md"
QUEUES = {"Telegram": ROOT / "social" / "telegram_queue.json",
          "LinkedIn": ROOT / "social" / "linkedin_queue.json"}


def queue_depths() -> str:
    """„ready"-Stände der Autopost-Queues (damit man sieht, ob Nachschub fehlt)."""
    parts = []
    for name, path in QUEUES.items():
        try:
            items = json.loads(path.read_text(encoding="utf-8"))
            ready = sum(1 for it in items if it.get("status") not in ("posted", "skipped"))
            parts.append(f"{name} {ready}")
        except Exception:  # noqa: BLE001
            continue
    return " · ".join(parts)


def growth_line() -> str:
    """Erste Befund-Zeile aus dem Wachstums-Audit, falls vorhanden."""
    if not GROWTH.exists():
        return ""
    m = re.search(r"\*\*Befunde:\*\*\s*(.+)", GROWTH.read_text(encoding="utf-8"))
    return m.group(1).strip() if m else ""


def hub_of_day() -> str:
    """Ein konkreter Hub pro Tag zum Teilen (deterministisch rotierend) — macht den
    Mensch-Hebel „organisch teilen" zur Ein-Klick-Entscheidung. Vorlagen: SHARE-KIT.md."""
    hubs = sorted(ROOT.glob("ki-fuer-*.html"))
    if not hubs:
        return ""
    h = hubs[dt.date.today().timetuple().tm_yday % len(hubs)]
    label = h.stem.replace("ki-fuer-", "").replace("-", " ").title()
    m = re.search(r"<title>(.*?)</title>", h.read_text(encoding="utf-8", errors="ignore"), re.S | re.I)
    if m:
        t = re.split(r"\s[—–-]\s", m.group(1).split("|")[0], 1)[0]
        t = re.sub(r"\(20\d\d\)", "", t).strip()
        if t:
            label = t
    url = f"https://abannews.com/{h.name}"
    return f'<a href="{url}">{html.escape(label)}</a> — Vorlagen in docs/SHARE-KIT.md'


def build_message() -> str:
    if not REPORT.exists():
        return "🔍 Verbesserungs-Scan: kein Report gefunden."
    text = REPORT.read_text(encoding="utf-8")
    # Zähl-Zeile (🔴 .. 🟡 .. 🟢 ..) und Kategorie-Überschriften (## … — N) ziehen.
    counts = ""
    m = re.search(r"\*\*Befunde:\*\*\s*(.+)", text)
    if m:
        counts = m.group(1).strip()
    cats = re.findall(r"^##\s+(.+?)\s+—\s+(\d+)\s*$", text, re.M)
    cats.sort(key=lambda c: -int(c[1]))
    lines = ["🔍 <b>Täglicher Verbesserungs-Scan</b> — abannews.com", ""]
    if counts:
        lines.append(html.escape(counts))
        lines.append("")
    if cats:
        lines.append("<b>Top-Befunde:</b>")
        for name, n in cats[:8]:
            lines.append(f"• {html.escape(name)} — <b>{n}</b>")
    else:
        lines.append("✅ Keine Befunde. Sauber.")
    grow = growth_line()
    if grow:
        lines += ["", "<b>📈 Wachstum:</b>", html.escape(grow)]
    depths = queue_depths()
    if depths:
        lines += ["", f"<b>📮 Post-Queues (ready):</b> {html.escape(depths)}"]
    hub = hub_of_day()
    if hub:
        lines += ["", f"<b>📣 Hub des Tages (teilen):</b> {hub}"]
    lines.append("")
    lines.append("Tipp: Befunde sind Heuristik — kurz prüfen, dann fixen.")
    msg = "\n".join(lines)
    return msg[:3900]


def send() -> int:
    """Ältere Zeitpläne dürfen den Bericht weiterhin lokal erstellen."""
    print("Telegram-Versand deaktiviert. Der Verbesserungsbericht bleibt lokal.")
    return 0


if __name__ == "__main__":
    sys.exit(send())
