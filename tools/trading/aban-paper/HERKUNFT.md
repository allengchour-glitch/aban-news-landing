# Herkunft (29.11.2026)
Übernommen von Codex, Lieferung vom 28.11.2026 (Drive, `ABAN-PAPIER-RISIKO-OFFLINE.sh`, 2 114 618 Byte, SHA256 `f8ff305738ba4e3587a0c67c10dd82a9a4b7f0db2cc1d236c1b892f51e59430b`, gleich der mitgelieferten `.sha256`-Datei).
Aus dem eingebetteten `paper.zip` entpackt, 261 Dateien, jede Prüfsumme gleich `manifest.json` (Codex-Commit laut Manifest `9df9272768f0ee87a9e2e6fff10cfaf9419580aa`, nicht im Repo vorhanden). Zusätzlich `bootstrap.py`, `report.py`, `report_setup.py` aus derselben Lieferung.
Nur Papiergeld, keine Börsenschlüssel, keine echten Orders. Ein Geheimnis-Muster-Scan fand nur einen erfundenen Test-Token.
Von den 248 Dateien in `app/` sind 98 byte-gleich mit den Dateien in `tools/trading/*`, 2 weichen ab (`README.md`, `futures.py`), 148 sind neu (Daytrading-Bot). Python-Tests: 45 von 57 laufen im flachen Paket, 12 brauchen Module aus dem übrigen Repo (`lern_bot`, `paket_bauen`, `broker_alpaca`) und laufen nur dort.

## Nicht übernommen
`app/DAYTRADING-EINFACH.md` (25 090 Zeichen) und `app/PAPIERBETRIEB-NEUSTART.md` bleiben draussen: der Voice-Linter des Repos lehnt sie ab (formelle Anrede, zu lang). Beide Dateien liegen unverändert im Drive-ZIP von Codex. Darum fehlen 2 der 261 Manifest-Einträge; alle übrigen 259 stimmen mit dem Manifest überein.
