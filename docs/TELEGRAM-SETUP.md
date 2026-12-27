# Telegram nur auf Abruf

**Start** im eigenen privaten Chat öffnet das Menü. Telegram liefert die Schaltfläche Start und den getippten Befehl `/start` identisch aus. Es erscheint dabei nur die Auswahl. Ein Hintergrundlauf, `/post` und ein manueller Start in GitHub Actions können nichts veröffentlichen.

## Berichte und Kanal

- **Shop & Fehlerberichte** liest den Status der letzten geplanten GitHub-Läufe für Tages-Update, Kaufweg, Silber und CJ-Tracking. Die Zeit stammt aus GitHub und wird für Zürich angezeigt. Ein grüner Lauf besagt nur, dass der jeweilige Workflow erfolgreich endete. Die Details stehen im verlinkten Protokoll.
- **Vorschau laden** zeigt einen fälligen Text aus `social/telegram_queue.json`. Ein Klick auf **Diesen Beitrag veröffentlichen** gibt genau diesen Text für den konfigurierten Kanal frei. Die Freigabe verfällt nach 30 Minuten. Bei einer unklaren Zustellung bleibt der Eintrag gesperrt. Vor einem weiteren Versuch den Kanal selbst prüfen.
- Das Menü ist für einen privaten Linux-Rechner mit Python ab 3.11 gedacht. Die vorhandenen Variablen `TELEGRAM_BOT_TOKEN` und `TELEGRAM_OWNER_ID` lokal beim Dienst hinterlegen. Die ID muss deine positive private Telegram-ID sein. `TELEGRAM_CHANNEL` ist für die Kanalveröffentlichung erforderlich. Keine Zugangsdaten in Git oder in den Chat kopieren.
- Im Projektverzeichnis startet `python3 -B automation/telegram_control.py --poll` den Empfänger. Der private Empfangs- und Versandstand liegt unter `~/.local/state/aban-telegram-control`. Dieses Verzeichnis zwischen Starts behalten. Nur ein Empfänger je Bot-Token. Insbesondere Windows-Cockpit und V3 dürfen diesen Token nicht parallel abfragen.
- Der Empfänger liest die lokale Queue. Neue Entwürfe müssen dort vorliegen. Die Zustellhistorie liegt ausschliesslich beim privaten Empfänger. Beim Wechsel des Rechners den bisherigen Dienst anhalten und das private Zustandsverzeichnis übernehmen. Automatische Bilderzeugung und Versandwiederholungen sind aus.

## Separate private Steuerungen

Das Windows-Cockpit zeigt Berichte nach Klick im Startmenü. Direkte Befehle für Not-Aus, Weiter und Geräteschutz bleiben bedienbar. Der Einrichtungsassistent zeigt die Bestätigungszahl nach dem Klick auf den persönlichen Startlink. Bei V3 öffnet **Start** die fünf Papiermodelle. Vor der Übernahme muss das jeweilige Programm aktualisiert und neu gestartet sein.

Shop- und Fehlerprüfungen laufen weiter. Für Kundenwünsche verweist der KI-Helfer auf die vorhandene Kontaktseite. Separate Cloudflare-Worker, GitLab-Kopien und lokale Installationen brauchen jeweils den geänderten Stand.

## Offline-Prüfung

```sh
python3 -B -m unittest discover -s automation -p test_telegram_control.py
node --test dropship/papierbot-strategie-2411/telegram.test.mjs
```
