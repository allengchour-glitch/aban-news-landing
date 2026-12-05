# Klasse «Desinfektions-/Sterilisationsgeräte» (UV-C, Ozon, Keimtötung) — Stand 05.12.2026

**Warum:** «desinfiziert / sterilisiert / tötet Keime» ist eine Biozid-/Gesundheitsaussage (UWG, VBP); UV-C-Lampen und Ozon-Erzeuger sind zudem Sicherheitsware. Betreiber-Linie «kaufbar lassen» (03.12.): die Ware bleibt im Laden, wird aber nicht beworben (Google, TikTok, Facebook/Instagram, Pinterest). Offene Betreiber-Frage: Task #85 — ganz im Laden führen?

**Umfang (GEMESSEN 05.12., Export 57'817 Zeilen):** 64 Titel treffen die Regel, dazu 6 Produkte, die die Aussage nur im Text tragen (`DESINFEKTION_TEXT_HANDLES`) = 70 mit Tag `google-kanal-desinfektion` + `heilversprechen-risiko` (Ledger `dropship/_desinfektion_getaggt.tsv`). 12 Luftreiniger-Texte ohne Keim-Aussagen: `automation/desinfektion_texte_0512.py` (Sicherung `dropship/desinfektion-texte-0512/vorher.json`, Rückweg `--zurueck`).

## Die Schichten (jede fragt dieselbe Regel)

| Schicht | Wo | Wirkt |
|---|---|---|
| **Regel + Kanarien (EINMAL)** | `data/desinfektion_regel.json` (`muster`, `nicht`, `kanarien`) | Python **und** JS lesen dieselbe Datei (py=js, wie `heilschmuck_regel.json`) |
| Python | `automation/google_sperrliste.py` → `ist_desinfektion()`, `desinfektion_kanarien()` | Bestand-Durchsetzer, `--kanarien` (23 Fälle) |
| **Import (neu 05.12.)** | `automation/cat_tags.mjs` → `istDesinfektion()`, `catTags()` setzt beide Tags; **alle drei Importer** (`cj_sku_import.mjs` seit 16:50, `cj_category_fill.mjs` + `cj_trending_import.mjs` seit ~18:00 UTC) tragen die Tags schon im `productSet` und veröffentlichen solche Ware **nur in Onlineshop + Shop** (wie Schusswaffen-Zubehör); Kanalliste einmal in `cj_publish.mjs` (`NUR_LADEN`, `pubsNurLaden()`) | neue Ware wird mit dem Tag geboren und steht nie in den Werbekanälen |
| Bestand | `automation/google_sperrtags_durchsetzen.py` (Aufseher-Reiniger-Liste `fixer_keepalive.sh`, Abkühlzeit 4 h; die **Schranke «höchstens 2 Shopify-Wächter zugleich» war mehrfach 45 min voll** — `/tmp/google_sperrtags_durchsetzen.log` trägt 7× «Schranke 45 min voll — nächster Lauf» —, der Abstand ist also eher länger als 4 h) | nimmt getaggte Ware aus Google + TikTok + FB/IG + Pinterest |
| Google-Schaufenster | Tag `heilversprechen-risiko` steht in `PRUEF_TAGS` auf origin/main | Schaufenster wählt sie ab (kein PR nötig) |

Importer, die `catTags` nutzen und damit das Tag jetzt erben: `cj_sku_import`, `cj_sort`, `bb_csv_import`, `bb_viable_ch_import`, `fortura_import`, `fortura_import_grouped`, `shopcom_import`. `cj_category_fill` und `cj_trending_import` rufen `catTags` nicht auf, fragen aber `istDesinfektion(Titel + englischer CJ-Name)` selbst. Kanal-Einschränkung beim Veröffentlichen: `cj_sku_import`, `cj_category_fill`, `cj_trending_import` (die übrigen Importer — BigBuy/Fortura/Shop.com — veröffentlichen weiter in alle Kanäle und verlassen sich auf den Durchsetzer).

## Gemessen am 05.12. (Messung der Routine 16:25 UTC)

- JS gegen Python über **alle 57'817 Titel**: 64 = 64 Treffer, 0 Abweichungen. `node automation/cat_tags.mjs --test` OK, `python3 automation/google_sperrtags_durchsetzen.py --kanarien`: 23 Desinfektions-Kanarien, 0 Fehler. Python-Regel vor/nach der Umstellung auf die JSON: dieselben 64 IDs.
- Neuimporte der letzten 6 h: 75 Produkte, alle ≥ 2 Bilder, 51 im Google-Kanal, 0 Treffer der Sperrregeln (Heikel, Feuerzeug, Heil-Schmuck, Desinfektion, Kostüm, Sperr-Tag).

## Was **nicht** getan ist (Rest, ehrlich)

1. ~~`cj_category_fill.mjs` und `cj_trending_import.mjs` ohne Gate~~ — **erledigt 05.12. ~18:00 UTC** (Tags im `productSet`, Kanäle über `pubsNurLaden()`; Regel bleibt `data/desinfektion_regel.json`). Noch ohne Kanal-Gate: BigBuy-/Fortura-/Shop.com-Importer (BigBuy-Import ist abgeschaltet, Fortura/Shop.com liefern keine Biozid-Geräte; sie erben nur das Tag). **Nicht am lebenden Importer getestet:** die Runner pausieren seit 04:40 UTC wegen leerem Groq-Tageslimit (DeepSeek 402, Task #72); geprüft sind Syntax, Regel-Selbsttest (`cat_tags.mjs --test`, 23 Kanarien), `publish_guard_test` 39/39, `cj_real_luecke --selbsttest` 23/23 und `pubsNurLaden()` = genau Onlineshop + Shop. Der erste echte Treffer zeigt sich als Logzeile «🧴 Desinfektion/Sterilisation → Tags …» in `/tmp/cj_runner*.log`.
2. `publish_guard.mjs` kennt die Klasse nicht — **das ist harmlos**: der Aufseher ruft ihn nur mit `--zeile` (schreibt nie), schreibende Läufe gibt es nur über `shop-guards.yml` (feuert nicht, Schedule-Runs ruhen). Das Tor für neue Ware ist der Importer, nicht dieser Wächter. (Eine frühere Journal-Zeile vom 05.12. nannte das als Lücke — überholt.)
3. Reine Text-Fälle (Titel unauffällig, Aussage im Beschreibungstext): nur Handliste `DESINFEKTION_TEXT_HANDLES` + Heilversprechen-Wache (`dropship/HEILVERSPRECHEN.md`), nicht am Import.

## Rückweg

- Regel abschalten: `data/desinfektion_regel.json` leeren oder löschen (Python meldet «Regel aus» auf stderr, `--kanarien` schlägt an; `catTags` würde ohne Datei beim Laden stürzen → Datei dann durch `{"muster":"(?!)","nicht":"(?!)","kanarien":[]}` ersetzen statt löschen).
- Tags zurücknehmen: Zeilen aus `dropship/_desinfektion_getaggt.tsv` (Produkt-ID, Tag, Kanäle vorher) → `tagsRemove` + `publishablePublish` in die dort notierten Kanäle. Nur auf Betreiber-Anweisung.
- Importer-Gate (alle drei) zurücknehmen: `git revert` des Commits «Desinfektions-Sperre in cj_category_fill + cj_trending_import»; die Regel selbst abschalten wirkt ebenfalls (`data/desinfektion_regel.json` → `muster` `(?!)`): dann gibt es keine Tags und keine Kanal-Einschränkung mehr, auch nicht in `cj_sku_import`.
