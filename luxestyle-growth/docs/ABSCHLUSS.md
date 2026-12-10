# Übergabe der LuxeStyle Growth Engine

Das Python-3.12-Paket im Ordner `luxestyle-growth` bereitet die Kundengewinnung für luxestyle.ch auf Deutsch (Schweiz) vor. Alle Abnahmen verwenden synthetische Daten. Eine Aussage über gewonnene Kunden oder erzielten Mehrumsatz erfordert echte, einwilligungsbasiert zuordenbare Daten.

## Die ersten drei Befehle

Nach der Installation gemäss [README](../README.md) im Projektordner ausführen.

```sh
luxestyle-growth ping
luxestyle-growth analyse angebot
luxestyle-growth bericht woechentlich --vorschau kurz
```

Die drei Befehle laufen offline. Ein privater SQLite-Datenstand lässt sich mit `--daten` auswählen. Der Betreiber kann nach Sichtung der Vorschau mit `--arbeitsordner` und `--apply` die Entwurfsdateien lokal speichern. Die Materialisierung des Wochenberichts erzeugt `reports/index.html` und `reports/kurz.md`.

## Stand je Meilenstein

| Meilenstein | Implementiert und auf Fixtures geprüft |
|---|---|
| M1 | Standard-Trockenlauf, Schreibgrenzen, feste GraphQL-Abfragen, Kostendrossel, Wiederholungslogik und gestreamte Bulk-Ergebnisse |
| M2 | SQLite-Journal mit Lauf-ID, Vorzustand, Anzeige, Wiederaufnahme und Rückstellung |
| M3 | Bereinigte Bestellwerte, Wiederkauf, Sortiment, Fokusauswahl und zehn begründete Hebel |
| M4 | Themencluster, vier SEO-Formate, Metadaten, strukturierte Daten, Sitemap und interne Links |
| M5 | Marktgetrennte Dateien für Google, Microsoft und TikTok samt Kennungs-, Versand- und Rückgabeprüfung |
| M6 | Inaktive Mailabläufe, Betreffvarianten, Segmente, Formulare und dokumentierter Double-Opt-in |
| M7 | Rotierender Instagram-/TikTok-Kalender, CSV/JSON für die redaktionelle Prüfung und Kategorie-Drehbücher |
| M8 | Zwei einlösbare Vorteile als Konzept, Gutschein-Anlässe, Kosten- und Missbrauchsprüfung |
| M9 | Zustellung und Opt-out geprüft, privates Einladungsregister, manuelle BCC-Anweisung und Vertrauensprüfung |
| M10 | Fünf redaktionelle Zielgruppen, manuell freizugebende Kontaktentwürfe sowie lokale Profile aus Belp |
| M11 | Vier pausierte Kampagnenblaupausen als Dateien mit CH-/LI-Zielen, Kostenbasis und Break-even |
| M12 | Einwilligungsbasierte Attribution, CAC, ROAS, Wiederkauf und vorregistrierte A/B-Versuche |
| M13 | Eigenständiges Wochen-Dashboard, Kurzbericht und fünf priorisierte Aufgaben mit CLI-Befehlen |
| M14 | GitHub-CI, täglicher Trockenlauf, bestätigter manueller Beispiellauf, Betriebsanleitung und 30-Tage-Plan |

## Abnahme und verbleibende Betriebsschritte

Lokal bestanden 263 Tests mit 97,86 % Zeilenabdeckung. Die Paketprüfung umfasst Ruff, `mypy --strict src`, Fixture- und Transporttests sowie eine Mindestabdeckung von 85 %. Ein strenger CLI-Systemtest kontrolliert den Trockenlauf aller Kanalgruppen im leeren Arbeitsordner. Tests prüfen unter anderem gesperrte Mutationen, fehlerhafte Feeds, Rückstellung nach Schreibabbruch, Widerrufe und unvollständige Kennzahlen. Das Dashboard wurde in Chromium bei 320, 375, 768 und 1440 Pixeln Breite geprüft.

Der GitHub-Beispielbericht verwendet den festen Stichtag der mitgelieferten Fixture. Der Zeitplan greift nach Übernahme des Workflows in den Standardbranch. Für echte Wochenberichte braucht der Betreiber einen geprüften privaten SQLite-Datenstand mit passendem Zeitraum. Rechte an Produktmedien, Empfängerfreigaben und eine etwaige Anzeigenfreigabe prüft der Betreiber vor dem jeweiligen Einsatz. Die ältere, separate Simulation für die Node-Automation des Monorepos benötigt einen Mount-Namespace, den diese Entwicklungsumgebung sperrt.

[Betrieb und Undo](../RUNBOOK.md) · [Die ersten 30 Tage](ERSTE-30-TAGE.md) · [Annahmen](ANNAHMEN.md) · [Entscheidungen](ENTSCHEIDUNGEN.md)
