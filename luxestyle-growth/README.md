# LuxeStyle Growth Engine

Python-3.12-CLI für den Shop luxestyle.ch. Der Einstieg funktioniert offline.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
luxestyle-growth ping
```

Ohne `--apply` erscheint der Plan auf der Konsole. Die Entwicklung und die automatisierten Prüfungen verwenden synthetische Daten.

## Lokale Arbeitsordner

Der Standard ist das aktuelle Verzeichnis. Mit `--arbeitsordner PFAD` lässt sich die Ausgabe in einem privaten Arbeitsordner bündeln. `undo list` zeigt Lauf-IDs. `undo show ID` zeigt den gespeicherten Diff. `undo revert ID` zeigt den Rückweg, `undo revert ID --apply` führt ihn aus.

## Daten für die Analyse

`luxestyle-growth analyse angebot` zeigt den Bericht für den mitgelieferten Modellkatalog. Die Produktlinks in diesem Beispiel sind synthetisch. `--daten /privat/daten.sqlite3` liest einen vorhandenen lokalen Datenstand. Die Tabelle `growth_snapshot` enthält genau eine Zeile in der Textspalte `payload`. Die mitgelieferte JSON-Fixture zeigt das Format mit Varianten, Kosten, Bestellpositionen und Einwilligungsbelegen. Eine eigene JSON-Datei ist ausschliesslich für anonymisierte Testdaten vorgesehen. In einer produktiven SQLite sind Kundenschlüssel lokal erzeugte Pseudonyme. Katalogexporte kommen über den Bulk-Leseadapter. Die Komponenten und der CLI-Einstieg sind im Paket `luxestyle_growth` verfügbar.

`seo keywords` gruppiert Produkte nach Suchabsicht. `seo inhalte --anzahl 10` zeigt zehn Entwürfe. `seo sitemap-check` prüft den lokalen Sitemap-Datenstand. `--apply` materialisiert die geprüften Entwurfsdateien im Arbeitsordner.

`feeds bauen --ziel alle` zeigt die getrennten Feed-Dateien für Schweiz und Liechtenstein. `feeds validieren --help` erklärt die Prüfung eines bestehenden Exports. Preise sind in CHF. Die Ausgabe umfasst die Zuordnung zum Zielland und die Versand-/Rückgabeangaben für die manuelle Einrichtung.

`email plan` zeigt die lokalen Mail-, Segment- und Formularentwürfe samt Voraussetzungen. `email plan --apply` speichert sie im Arbeitsordner.

`social planen --tage 30` plant Instagram und TikTok aus dem lokalen Produktbestand. Nach `--apply` stehen Kalender und Drehbücher im Arbeitsordner. Vor dem manuellen Import in Metricool sind Produktmedien, Rechte, Bio-Ziel und CSV-Datumsformat zu prüfen.

`empfehlung entwurf` erzeugt das Konzept für zwei Einmalcodes. Vollständige Kostenobergrenzen lassen sich beispielsweise mit `--fixkosten 2.00 --kostenquote 0.04` modellieren. Diese Zahlen sind ein Rechenbeispiel. Vor einer Freigabe benötigt der Betreiber die tatsächlichen Kosten für das jeweilige Lieferland und die zugelassenen Varianten.

`bewertungen planen` prüft auf dem lokalen Datenstand Zustellung, Einwilligung, Wartezeit und den bisherigen Einladungsstatus. Der Entwurf enthält die manuelle BCC-Anweisung. Die privaten Bestellbezüge verbleiben im lokalen Journal.

`outreach liste` erzeugt Recherchevorlagen für die Schweiz mit Entwurfstexten zur manuellen Freigabe. `lokal` zeigt das Presseprofil aus Belp und die Voraussetzungen für lokale Einträge.

`anzeigen entwurf --kanal google` zeigt eine pausierte Kampagnenskizze. Weitere Ziele sind microsoft, meta und tiktok. Mit `--apply` entsteht eine Datei unter `campaigns/`. Die Kosteneingaben für einen bezifferten Vorschlag stehen in der Befehlshilfe.

`analyse attribution --kosten google=12.50` zeigt die Wirkung der eingegebenen CHF-Kosten auf CAC und ROAS im Datenfenster. `experiment neu --help` und `experiment auswerten --help` führen durch Vorabregistrierung und Auswertung zweier zufällig zugewiesener Gruppen.

`bericht woechentlich --vorschau html` gibt ein eigenständiges Dashboard auf der Konsole aus. `bericht woechentlich --apply` speichert Dashboard und Kurzbericht in `reports/`. Der angezeigte Zeitraum richtet sich nach dem Stichtag der Eingabedaten.

## Betrieb und Abnahme

Die [Betriebsanleitung](RUNBOOK.md) beschreibt Datenquellen, Berechtigungen, Undo und Zeitpläne. Der [30-Tage-Plan](docs/ERSTE-30-TAGE.md) ordnet die Kanalentwürfe nach Priorität. Die [Übergabe](docs/ABSCHLUSS.md) verzeichnet die 14 Meilensteine und die ersten drei Befehle.

```sh
ruff check .
mypy --strict src
pytest -q --cov=luxestyle_growth --cov-fail-under=85
```
