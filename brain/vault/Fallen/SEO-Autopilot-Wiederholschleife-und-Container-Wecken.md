---
tags: [falle, teuer-gelernt]
quelle: Verbesserungsrunde 04.12.2026 08:25 UTC, /tmp/seo_autopilot.log
gelernt: 2026-12-04
---
# SEO-Autopilot Wiederholschleife und Container-Wecken

Der Aufseher startete den SEO-Autopilot-Block bei jedem Zyklus (855 Läufe seit 23.11., 344 am 03.12.), weil die Tagesmarke nur bei erfolgreichem Neu-Artikel gesetzt wird; im Auffrischen galt der Ledger-Status teil/fehler bei jedem Lauf als fällig, darum wurde derselbe Artikel 134-mal neu geschrieben (162 von 188 Überschreibungen auf zwei Artikel). Fix: ist_faellig() in seo_autopilot.py (teil/fehler höchstens einmal je Tag) plus Versuchsmarke im Aufseher (höchstens ein Lauf je 2 h). Regel: jeder Aufseher-Block mit Erfolgsmarke braucht zusätzlich eine Versuchsmarke, sonst läuft er bei Misserfolg im Takt des Aufsehers; und ein Ledger-Status der erneut versuchen heisst braucht eine Mindestwartezeit. Nebenbefund: jedes Wecken der Sitzung (Betreiber, Erinnerung, Routine) startet einen frischen Container (uptime 0-1 min), nicht stündlich; Dauerläufer laufen nur bei wacher Sitzung, Messwerte wie der Shopify-Eimer immer mit Betriebszeit lesen (automation/eimer_probe.py).

Verwandt: [[Hypothese-mit-Datum]]
