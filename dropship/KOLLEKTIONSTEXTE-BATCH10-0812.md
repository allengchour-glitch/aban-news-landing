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

## Messung 21.12.2026 (~09:40 UTC)
**Fenster:** vorher 17.11.–07.12. (21 T) gegen nachher 08.12.–20.12. (**nur 13 T**, nicht die geplanten 21 — das volle Fenster endet erst am 28.12.); Werte je Tag normiert. Kein Zufallsversuch: nur Vorher/Nachher, ein Anstieg wäre kein Beweis.

1. **Wache:** `--wache` → «KOLL-TEXTE-BATCH10: 9/9 Abschnitte heil».
2. **Shopify (ShopifyQL `FROM sessions … GROUP BY landing_page_path`, nur `human_or_bot_session = 'human'`, ohne Länderfilter, `/collections/<handle>` inkl. Sprachpräfix):**
   | | vorher 21 T | nachher 13 T |
   |---|---|---|
   | Landesitzungen der 9 Seiten, alle Quellen | 0 | 0 |
   | davon ChatGPT (`utm_source = 'chatgpt.com'`) | 0 | 0 |
   | Warenkörbe aus diesen Sitzungen | 0 | 0 |
   | Vergleich: alle Kollektions-Landesitzungen (Mensch) | 359 (17.1/T), 24 Warenkörbe | 407 (31.3/T), 9 Warenkörbe |
   | Vergleich: davon ChatGPT | 237 (11.3/T), 19 Warenkörbe | 194 (14.9/T), 8 Warenkörbe |
   Gegenprobe ohne `landing_page_type`-Filter und über alle Seitentypen: auch dort 0 menschliche Landungen auf den 9 Kollektionsseiten (nur je 1 Bot-Sitzung auf zwei Produktseiten unter `/collections/usb-lade-rucksaecke/…` und `/collections/tisch-nachttischlampen/…`, vorher). Die nachher-Abfrage lag mit 4'546 Zeilen unter der Grenze 10'000, also vollständig.
3. **Google Search Console (OpenSEO, Dimension page, Filter `/collections/`; GSC-Daten hinken ~3 T nach, das nachher-Fenster ist faktisch noch kürzer):**
   | Seite | vorher Impr. / Pos. | nachher Impr. / Pos. |
   |---|---|---|
   | neu-eingetroffen | 5 / 2 | 0 |
   | konsolen-zubehoer-ladestationen | 4 / 60.8 | 0 |
   | nagellampen-fraeser | 8 / 60.5 | 1 / 16 |
   | usb-lade-rucksaecke | 1 / 14 | 0 |
   | drohnen-mit-kamera-4k | 0 | 3 / 55.7 |
   | elektronik-handy | 0 | 1 / 93 |
   | konsolen-zubehoer, smartwatches-anruf, tisch-nachttischlampen | 0 | 0 |
   | **Summe** | **18 Impr. (0.86/T), 0 Klicks** | **5 Impr. (0.38/T), 0 Klicks** |
   FR-Adressen (`/fr/collections/…`) der 9 Handles: in beiden Fenstern keine Zeile.
4. **Lesart:** Die 9 Seiten sind keine Landeseiten — weder vorher noch nachher kam ein Mensch direkt dort an (auch nicht über ChatGPT), und Google zeigt sie kaum (einstellige Impressionen, Position meist 55–93). Ein ausbleibender Anstieg ist hier wenig aussagekräftig, weil die Basis 0 ist und das Fenster erst 13 T lang. Kein Schaden messbar, kein Nutzen messbar. Der Shop-weite Anstieg der Kollektions-Landungen (17 → 31/T) betrifft andere Seiten und ist kein Batch-10-Effekt.
5. **Nächster Schritt:** zusammen mit dem 1207-Entscheid am 28.12. das volle 21-T-Fenster (08.–28.12.) nachlesen; bleibt es bei 0 Landungen, gilt für Batch 10: Texte bleiben (Wache heil), aber grosse, unbesuchte Sammelkollektionen sind kein Hebel für weitere Texte.

### Gegenrechnung (21.12.2026, unabhängig, 3 von 9 Seiten)
Seitenliste geprüft: die 9 Handles in `indexnow_liste.txt` stimmen mit der Liste oben überein. Fenster geprüft: vorher 17.11.–07.12. = 21 T, nachher 08.–20.12. = 13 T (Shop-Zeitzone Europe/Zurich, `SINCE/UNTIL` schliessen beide Tage ein; geschrieben wurde am 08.12. 05:05 UTC = 06:05 Zürich, der Schreibtag zählt also zu nachher). GSC-Daten laufen in Pacific Time, die Ränder sind dort um 9 h versetzt (für einstellige Zahlen unerheblich).
1. **ShopifyQL, andere Methode als oben:** direkter Filter `landing_page_path CONTAINS '/collections/<handle>'` (und lockerer nur `CONTAINS '<handle>'`), OHNE Mensch- und ohne Seitentyp-Filter, zerlegt nach `human_or_bot_session`. Ergebnis für `neu-eingetroffen`, `nagellampen-fraeser`, `drohnen-mit-kamera-4k`: in beiden Fenstern **keine Zeile** — 0 Landungen, weder Mensch noch Bot, damit auch 0 Warenkörbe. Positivkontrolle desselben Filters auf `/collections/premium-schmuck` (nachher): 133 Mensch + 307 Bot — der Filter misst also.
2. **GSC (OpenSEO, Dimension page, Filter `contains /collections/<handle>`, damit auch `/fr/…`):** neu-eingetroffen 5 Impr. / Pos. 2 → 0; nagellampen-fraeser 8 / 60.5 → 1 / 16; drohnen-mit-kamera-4k 0 → 3 / 55.7; 0 Klicks überall; keine FR-Zeile. **Deckt sich Zahl für Zahl mit Punkt 3.**
3. **Urteil: bestätigt.** Batch 10 zeigt nach 13 T weder Schaden noch Nutzen; die Basis ist 0 Landungen, ein Effekt wäre nicht messbar. Kein Zufallsversuch — Veränderungen (auch Impressionen 18 → 5) sind kein Beweis. Nachlesen des vollen Fensters am 28.12. bleibt nötig.
