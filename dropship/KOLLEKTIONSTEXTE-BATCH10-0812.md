# Kollektionstexte Batch 10 (08.12.2026, Folgeaufgabe 6)

**Was:** Neun grosse Kollektionen mit 89–182 Produkten und einem Kopf von 6–32 Wörtern bekommen eine Kaufberatung (ein H2, 1–3 H3-Fragen, 120–260 Wörter) und neue SEO-Titel/-Meta:
`neu-eingetroffen`, `konsolen-zubehoer`, `smartwatches-anruf`, `konsolen-zubehoer-ladestationen`, `usb-lade-rucksaecke`, `tisch-nachttischlampen`, `elektronik-handy`, `drohnen-mit-kamera-4k`, `nagellampen-fraeser`.
**Warum:** Betreiber 07.12. «push mehr verkäufe»; ChatGPT-Sitzungen je Kollektion steigen mit der Textlänge (0.16 / 0.58 / 1.81 je Sitzung für < 80 / 80–199 / ≥ 200 Wörter, Auswahlverzerrung beachtet: der Versuch 07.12. misst, ob Text Besuche BRINGT). Dieser Batch ist **kein** Teil des Zufallsversuchs und berührt dessen 166 Kollektionen nicht.

## Werkzeug (dünn, auf `kollektionstexte_1207.py`)
- `automation/kollektionstexte_batch10_0812.py` — Tore, Belegprüfung, Einsetzen, Schutzblöcke, Ledger kommen UNVERÄNDERT aus `kollektionstexte_1207.py`; Verbotslisten je Warengruppe aus `elektronik_seo_0512.py`.
- `automation/kollektionstexte_paket.py` — Mitglieder-Paket je Kollektion (nur lesend, Stichprobe bis 250 aktive Produkte).
- Daten: `dropship/kollektionstexte-batch10-0812/` (`AUFTRAG.json`, `pakete/`, `texte/<handle>.json`, `vorher.json` = Altwerte, `indexnow_liste.txt`), Stand `dropship/_kollektionstexte_batch10_stand.json`.
- **Zusatz-Tore:** (a) `neu-eingetroffen`: keine Zusage zu Häufigkeit/Aktualität (täglich, wöchentlich, laufend, immer frisch, brandneu …, 29 Zeilen mit Wortgrenzen); (b) interne Links nie auf die eigene Kollektion und nie auf die Kontrollgruppe des Zufallsversuchs (auch nicht auf dessen 80 behandelte); (c) Gruppenlisten für Konsolen, Drohnen, Lampen, Wearables, Handy, Rucksack, Nagel; (d) Merkmalswörter der Elektronik (GPS, NFC, 4K, HDMI, OLED, IP67 …) nur mit Beleg in ≥ 2 aktiven Titeln.

## Befehle
```
python3 automation/kollektionstexte_batch10_0812.py --selbsttest   # Kanarienvögel + Mutationsprobe, ohne Netz (109 Prüfungen, 66/66 Mutanten, 08.12.)
python3 automation/kollektionstexte_batch10_0812.py --pruefen      # alle Tore gegen die Pakete, ohne Netz
python3 automation/kollektionstexte_batch10_0812.py --duplikate    # 5-Wort-Folgen untereinander und gegen die 80 Texte aus 1207 und elektronik_seo_0512
python3 automation/kollektionstexte_batch10_0812.py                # Trockenlauf (liest live, schreibt nichts)
SCHARF=1 python3 automation/kollektionstexte_batch10_0812.py       # schreibt alle Handles, liest zurück, Ledger, IndexNow-Liste
SCHARF=1 python3 automation/kollektionstexte_batch10_0812.py --zurueck   # Altwerte zurück
python3 automation/kollektionstexte_batch10_0812.py --wache        # täglich lesend: Abschnitt genau 1×, Schutzblöcke heil
```
Letzte Zeile jedes Laufs: «KOLL-TEXTE-BATCH10: …».

## Ablauf (Stand 08.12.2026 ~05:15 UTC — FERTIG)
1. Werkzeug + Pakete + Auftrag gebaut (08.12. ~01:40 UTC, Selbsttest grün; zwei Container-Neustarts unterbrachen die Bauer, der Stand liegt im Repo).
2. Texte schrieben die Sitzungs-Agenten (je Kollektion ein Schreiber, danach ein unabhängiger Prüfer, der die Datei verbessern durfte); Abnahme durch einen zweiten Prüfer (`freigabe: true`): alle Tore, `--duplikate` 0, Trockenlauf live, Schutzblöcke Byte für Byte.
3. **`SCHARF=1` 08.12. ~05:05 UTC:** «9 geschrieben · 0 Fehler · 9 geprüft»; `--wache` direkt danach «9/9 Abschnitte heil». Altwerte in `vorher.json` (Rückweg `SCHARF=1 … --zurueck`).
4. **IndexNow 08.12. 05:10 UTC:** `automation/indexnow_melden.py --urls …` mit den 9 Adressen aus `indexnow_liste.txt`, HTTP 200 (Protokoll `dropship/_indexnow_laeufe.tsv`). ⚠️ Bis 08.12. ~05:15 UTC startete `indexnow_melden.py --help` einen ECHTEN Lauf (61'403 Seiten gelesen, 502 + 9 entfernte an Bing gemeldet, HTTP 200 — harmlos, aber ungewollt); `--help`/`-h` druckt jetzt die Anleitung und beendet.
5. **Wache verdrahtet:** `tools/taegliche_pruefungen.py` führt `KOLL-TEXTE-BATCH10` (`--wache`, täglich lesend) und `KOLL-TEXTE-BATCH10-TEST` (`--selbsttest`) mit; ein überschriebener Abschnitt meldet sich damit selbst (⚠️-Zeile «KOLL-TEXTE-BATCH10: …»).
6. **Messung (offen):** Batch 10 hat kein eigenes `--messen`; der Vorher-Wert bleibt in ShopifyQL erhalten und wird später gelesen: Sitzungen und Warenkörbe der Landeseiten `/collections/<handle>` (die 9 Adressen aus `indexnow_liste.txt`), 21 Tage vor gegen 21 Tage nach dem 08.12. (alle Quellen und ChatGPT; Quellen-Zerlegung `tools/besucher_quellen.py`), dazu Google-Impressionen/-Klicks derselben 9 Seiten aus der Search Console. Termin 21.12.2026 09:40 UTC (Erinnerung, zusammen mit dem 1207-Zwischenstand). Dieser Batch ist kein Zufallsversuch: nur Vorher/Nachher, Auswahlverzerrung beachten (grosse Kollektionen waren schon die besuchten) — ein Anstieg beweist nichts, ein ausbleibender Anstieg schon etwas.
