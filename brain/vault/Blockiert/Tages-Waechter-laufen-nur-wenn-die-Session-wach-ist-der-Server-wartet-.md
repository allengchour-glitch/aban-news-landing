---
tags: [blockiert, nur-user]
quelle: Journal 2026-09-21 · 🖥️; 💾 Betreiber-Entscheid Grow-Plan
gelernt: 2026-09-22
---
# Tages-Wächter laufen nur, wenn die Session wach ist — der Server wartet auf Geheimnisse

Der Container wird angehalten, sobald die Session ruht; alle Tages-Wächter und Reiniger laufen damit nur in Session-Arbeitszeit, und der grösste Hebel für «schneller automation» liegt nicht im Code. Paket gebaut: server/luxe-waechter-setup.sh (eigener Klon, feste Pfade nachgebildet — 26× Repo-Pfad, 33× /opt/node22, 260× /tmp-Geheimnisse —, Geheimnis-Lader, systemd alle 10 min). Was fehlt, kann nur der Betreiber: die Geheimnisse auf den Hetzner-Server legen (COWORK Punkt 7); die Ampel-Zeile verschwindet mit dem ersten luxe-waechter-Commit. Details dropship/HETZNER-SERVER.md. Ebenso Betreiber-Sache mit Frist: Dateispeicher voll bis zum Grow-Plan ~21.10. (_dateispeicher_entscheid.txt) — ein Entscheid mit Ablaufdatum ist eine Quittung, die abläuft und dann von selbst wieder ruft; bis dahin scheitern 5 Uploader in den Startlisten gewollt.

Verwandt: [[Hypothese-mit-Datum]]

## Gegenmessung 06.12.2026 — weiter gültig

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC (`git log --author=…`, Verlauf von HEAD: 33'502 Commits, 5'413 davon seit dem 16.10.): letzter Commit des Autors `luxe-waechter` am 16.10.2026 06:07:36 UTC («CJ-Ledger auto», 51,8 Tage still); letzter Commit des Autors `luxe-agent` (Hetzner-Agent, Browser-Aufträge) am 03.11.2026 00:11:08 UTC (34,0 Tage still). In diesem Container gibt es kein `/opt/luxe-waechter`. Steht schon auf der Klickliste: `dropship/BETREIBER-ANLEITUNG-0612.md`, Abschnitt «Hetzner-Agent «BOT STILL» seit 33 Tagen» — Plan dort: Agent ja, der Wächter-Timer danach wieder aus, weil der Server-Wächter die knappen CJ-Tagespunkte doppelt verbrauchen würde.
