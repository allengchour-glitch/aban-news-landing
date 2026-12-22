# Keramik mit «Material: Stein» (22.12.2026)

**Ursache:** CJ führt Keramik, Porzellan und Steingut unter Material «Stone»; der Übersetzer schrieb «Stein».

**Gemessen** (Bulk-Export, 67'844 aktive): 321 mit «Stein» in der Material-Zeile, davon 102 mit Keramik/keramisch/Porzellan/Steingut/Bone China im Titel.
**Geändert:** 102, live zurückgelesen 102/102 (Handle, Titel, Status gleich). Unklar: 0 (`unklar.tsv` leer).
Belege je Produkt in `geplant.tsv`: CJ-Produktdaten (102/102 abgerufen, alle «Stone»), Hauptbilder per Kontaktbogen gesehen, Produkttext.

- 96 «Keramik», 2 «Holz, Keramik», 2 «Metall, Keramik», 1 «Keramik, Metall», 1 «Keramik (Napf), PP (Tisch), Silikon (Matte)» (CJ-Datenblatt).
- Aschenbecher 15449098879361: zusätzlich der Satz «besteht aus Stein» → «besteht aus Keramik».
- Übersetzungen FR/IT/EN: bei den 102 keine Beschreibungs-Übersetzung vorhanden, nichts zu tun.

**Quelle:** `cj_specs.mjs` (`steinIstKeramik` in `specZeilen`; wirkt ohne Importer-Änderung, alle Aufrufer übergeben CJ-Daten und Titel),
`produkttext_duenn.py` (gleiche Regel; «Stoneware/Steinzeug» zählt nicht mehr als Stein-Familie).
**Wächter:** `automation/keramik_stein_wache.py` (--wache, --selbsttest 43 Fälle, --mutation 19/19), drei Einträge in `tools/taegliche_pruefungen.py`.

**Offen**
- 219 aktive mit «Stein» ohne Keramik-Wort im Titel sind nicht geprüft. Darunter echter Stein, aber den Titeln nach auch Keramik/Ton (z. B. Yixing-Blumentöpfe, Tassen, Matcha-Schale).
- Gesperrte Importer: Sie reichen CJs «Stone» weiter roh in die Text-KI bzw. Tore (`materialNameEn`); der KI-Fliesstext kann darum noch «Stein» schreiben. Die Faktenblock-Zeile ist berichtigt.

**Rückweg:** `python3 dropship/keramik-stein-2212/anwenden.py --zurueck` (Trockenlauf), mit `SCHARF=1` schreiben; nur wo der Text seither unverändert ist (`sicherung.jsonl`).
