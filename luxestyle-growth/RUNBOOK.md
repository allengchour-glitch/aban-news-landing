# Betrieb der LuxeStyle Growth Engine

## Einstieg

Im Teilprojekt `luxestyle-growth/` mit Python 3.12 starten. Für den laufenden Betrieb einen gesicherten privaten Arbeitsordner ausserhalb des Checkouts wählen. Diese Vorführung verwendet synthetische Daten.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
umask 077
arbeitsordner=$(mktemp -d)
luxestyle-growth ping
luxestyle-growth --arbeitsordner "$arbeitsordner" feeds bauen --ziel google
luxestyle-growth bericht woechentlich --vorschau kurz
```

## Lokaler Datenstand

`--daten /privat/luxestyle/quelle.sqlite3` öffnet die Quelle schreibgeschützt. Der eigene Importprozess normalisiert Bulk-Zeilen anhand der Shopify-IDs und Elternbezüge. Er ergänzt belegte Lieferländer, Storefront-Verfügbarkeit, Bildprüfung und freigegebene Feed-Ziele. Bestellungen benötigen Positionspreise, Zahlungsstatus, Rabatt und Erstattung. Fehlende Kosten bleiben unbekannt. Double-Opt-in mit Quelle und Bestätigungszeitpunkt, Widerruf und Tracking-Einwilligung getrennt erfassen. Kundenschlüssel lokal pseudonymisieren. Private Zuordnungen verbleiben in SQLite.

Das Modell `luxestyle_growth.daten.Snapshot` und die [synthetische Fixture](src/luxestyle_growth/fixtures/katalog.json) zeigen den Datenvertrag. Den fertigen Datenstand im Importprozess mit `Snapshot.model_validate(...)` prüfen. In der lokalen Datenbank exakt eine Zeile in `growth_snapshot(payload TEXT)` halten. Erst nach vollständigem Import `snapshot.model_dump_json()` als gebundenen SQL-Parameter in einer Transaktion übernehmen. Bei Abbruch die Transaktion zurückrollen.

`as_of` bezeichnet den Stichtag in Europe/Zurich, `metrics_start` den Beginn der Kosten- und Inhaltsmessung. Für eine Woche beginnt sie sechs Kalendertage früher. Die Trichterbasis braucht Quelle, Zeitraum, Einwilligung und eine einheitlich gezählte Besucherkohorte. `history_complete` und `content_consent_only` nur mit Beleg setzen. Die Zielwerte in `.env.example` werden als Prozessvariablen gelesen.

## Änderungen prüfen und zurückstellen

Vor dem Schreiben Diff, Quelle und Elementzahl prüfen. Die Grenze beträgt 250 Elemente. Eine grössere, ausdrücklich geprüfte Menge lässt sich mit `--max N` freigeben.

```sh
luxestyle-growth --arbeitsordner "$arbeitsordner" feeds bauen --ziel google --apply
luxestyle-growth --arbeitsordner "$arbeitsordner" feeds validieren --ziel google --ordner "$arbeitsordner"
luxestyle-growth --arbeitsordner "$arbeitsordner" undo list
```

Im selben Arbeitsordner mit `undo show LAUF-ID` die gespeicherten Änderungen ansehen, dann mit `undo revert LAUF-ID` den Rückweg prüfen und mit `undo revert LAUF-ID --apply` ausführen. Neuanlagen gelangen nach `.luxestyle-growth/archiv/`. Den ganzen Arbeitsordner inklusive `.luxestyle-growth/journal.sqlite3` während einer Schreibpause sichern. Bei offenem Lauf setzt der nächste Schreibzugriff das Journal fort. Bei Fremdänderungen den aktuellen Stand zuerst sichern und mit dem Diff abgleichen. Bei beschädigtem Journal die konsistente Sicherung separat öffnen. Bereits manuell versandte Einladungen zusätzlich im Postausgang prüfen.

## Shopify und Störungen

CLI und CI benötigen für lokale Quellen keine Tokens. Ein separat autorisierter Bulk-Importer bezieht seinen Token aus dem lokalen Secret Store. Für Produkte genügt `read_products` mit passenden Inventar-/Kostenleserechten bei Bedarf. Bestellungen erfordern `read_orders`, ältere Daten über das 60-Tage-Fenster hinaus zusätzlich genehmigtes `read_all_orders`. Geschützte Datenrechte auf die tatsächlich verwendeten Felder beschränken.

Der Adapter prüft Domain und CHF, startet Bulk mit `apply=True` und verfolgt die eigene Job-ID. Bei vorübergehendem Lesefehler gelten fünf Versuche mit Backoff ab 30 Sekunden. HTTP 429 berücksichtigt die angegebene Wartezeit. Unklaren Jobstart in Shopify abgleichen. Bei unvollständigem Download den alten Snapshot behalten. Bei HTTP 403 Rechte und Secret Store prüfen.

## Automationen

Der GitHub-Berichtsworkflow läuft auf dem Default-Branch täglich um 05.23 Uhr UTC mit festem Fixture-Stichtag. Artefakte liegen sieben Tage bereit. Beim manuellen Start ergibt das leere Feld `bestaetigung` die Vorschau. Für einen lokalen Schreibtest im Runner exakt **BEISPIELBERICHT** **SPEICHERN** eingeben.

Optionaler lokaler Cron für Linux mit systemd und Zürcher Ortszeit, nach erfolgreichem Import bis Sonntag. Die Pfade anpassen. Der Wochenbericht im lokalen Journal nennt den tatsächlich gemessenen Zeitraum.

```cron
MAILTO=""
15 8 * * 1 /usr/bin/systemd-cat -t luxe-woche /opt/luxe/.venv/bin/luxestyle-growth --daten /privat/quelle.sqlite3 --arbeitsordner /privat/arbeit bericht woechentlich --vorschau kurz
```

Mit `journalctl -t luxe-woche` lesen. Nach Prüfung erzeugt `bericht woechentlich --apply` die HTML- und Kurzfassung.
