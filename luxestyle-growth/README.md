# LuxeStyle Growth Engine

Python-3.12-CLI für den Shop luxestyle.ch. Der Einstieg funktioniert offline.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
luxestyle-growth ping
```

Ohne `--apply` erscheint der Plan auf der Konsole. Die Entwicklung und die automatisierten Prüfungen verwenden synthetische Daten.
