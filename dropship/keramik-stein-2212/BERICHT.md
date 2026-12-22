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

**Nachtrag Prüfung (22.12., ~13 UTC)**
- Der Wächter sah nur Titel mit Keramik-Wort. Weitere 45 Produkte (Tassen, Näpfe, Yixing-/Purpursand-Töpfe) hiessen trotz Keramik/Ton weiter «Stein»: berichtigt
  (17 «Ton», 21 «Keramik», 7 gemischt samt Uhr 15504074015105, die in einer Tabelle statt im Block stand). Zeilen 103–147 in `geplant.tsv`, gleiche `sicherung.jsonl`.
  Beleg: 42 × CJ-Text/-Name nennt Keramik/Porzellan/Ton; 3 Tassen/Schalen nur nach Hauptbild (15496528331137, 15524886479233, 16617685057927).
- Quelle: `steinErsatz` / `stein_ersatz` liest zusätzlich CJs eigene Angabe «Material: Ceramic / Purple Sand …» in der Beschreibung.
- Wächter: prüft neu auch den eigenen Produkttext und Detail-Tabellen; Selbsttest 71 Fälle, Mutation 27/27.

**Offen**
- Nicht belegt, darum belassen: Haustiernapf 15523924312449, Räucherofen 16774525256071 (Text sagt «Sandelholz»), Skulptur 16776571879815.
- Andere falsche «Stein»-Angaben ausserhalb dieses Auftrags: Quarzschale 16654366212487 (Quarzglas), Grillplatte 16778376774023 (Aluminium), Haarglätter/Föhnbürsten, Lidschatten, Stiftehalter aus Holzfaser 16820505870727.
- Gesperrte Importer: Sie reichen CJs «Stone» weiter roh in die Text-KI bzw. Tore (`materialNameEn`); der KI-Fliesstext kann darum noch «Stein» schreiben. Die Faktenblock-Zeile ist berichtigt.

**Rückweg:** `python3 dropship/keramik-stein-2212/anwenden.py --zurueck` (Trockenlauf), mit `SCHARF=1` schreiben; nur wo der Text seither unverändert ist (`sicherung.jsonl`).
