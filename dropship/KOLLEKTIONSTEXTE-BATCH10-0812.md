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

## Ablauf (Stand)
1. Werkzeug + Pakete + Auftrag gebaut (08.12. ~01:40 UTC, Selbsttest grün; zwei Container-Neustarts unterbrachen die Bauer, der Stand liegt im Repo).
2. Texte schreiben die Sitzungs-Agenten (je Kollektion ein Schreiber, danach ein unabhängiger Prüfer, der die Datei verbessern darf); dann Abnahme (alle Tore, `--duplikate`, Trockenlauf live, Schutzblöcke Byte für Byte).
3. Danach `SCHARF=1`, `--wache`, IndexNow (`automation/indexnow_melden.py --urls …` mit `indexnow_liste.txt`), Messung wie 1207: Sitzungen/Warenkörbe je Kollektion vorher gegen nachher.
4. **Offen:** `--wache` in den Aufseher (Muster: `tools/taegliche_pruefungen.py`), erst nach dem ersten SCHARF-Lauf.
