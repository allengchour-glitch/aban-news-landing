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
