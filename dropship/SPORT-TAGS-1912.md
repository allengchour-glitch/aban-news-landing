# Sport-Tags nur am Titel verdient (19.12.2026)

**Klasse:** Die CJ-Gruppe «sport» (`automation/cj_category_fill.mjs`) hängt `sport`, `outdoor`, `fitness` an jede ihrer fünf CJ-Kategorien
(Scooter, Helme, Fahrradlichter, Fitness & Bodybuilding, Camping). CJ sortiert dort Fremdware ein → Babyphone, Webcam, Kostüm, Abendkleid, Handbrause in Sport-Karten.

## Gemessen (read-only, Shopify GraphQL, 19.12. ~08:30–08:40 UTC)
| Messung | Wert |
|---|---|
| Neuimporte 24 h, Typ «Sport & Outdoor», mit sport/outdoor/fitness | 322 |
| davon Titel ohne Sportbezug (Regel) | 105 (33 %) |
| Bestand aktiv, Typ «Sport & Outdoor», mit den Tags (Lauf 09:0x) | 1'871 |
| verdient | 1'626 |
| EINDEUTIG fremd (Liste «fremd»), geschrieben | 73 |
| unverdient, nicht eindeutig fremd (Stadttaschen, Haltungsgurte, Jacken, Sneaker) — NUR gemeldet | 172 |

Die 73: Webcam, Babyphone, Kostüm, Abendkleid, Handbrause, Mixer, Gaming-Maus, Tastatur, Keycap, Fotorahmen, Türschloss, Luftkühler, Haustier-Artikel, Schmuckschatulle u. ä. Liste: `dropship/_sport_tag.tsv` (Handle, Datum, entfernte Tags, Titel) = Rückweg (Tags wieder setzen).

## Ursache
`tags:['sport','outdoor','fitness',…]` ist ein Gruppen-Tag und gilt für JEDES Produkt der Gruppe. Dieselbe Tabelle in `cj_trending_import.mjs` (Zeile ~153) ist **tot**: `GROUPS` wird dort nur für `GROUPS_FILE` gefüllt, nirgends gelesen (grep) — kein Tor nötig.

## Behebung
- `data/sport_tag_regel.json` — EINE Quelle: Positivgruppen (`ja`), Veto (`nein`), Fremd-Liste (`fremd`, nur Wache), Kanarien. Nur der TITEL; Normalisierung klein, ß→ss, Akzente weg (JS und Python identisch).
- `automation/sport_tag.mjs` + Tor in `cj_category_fill.mjs`: `tagsFinal=sportTagsPruefen(title,grp.type,tagsFinal)` hinter dem Weihnachten-Tor; nur Typ «Sport & Outdoor». Neue Fremdware bekommt die Tags gar nicht erst; echte Sportware behält sie.
- `automation/sport_tag_wache.py`: TROCKEN Standard; `SCHARF=1` entfernt NUR Treffer der Liste «fremd» (Deckel 200, Eimer-Etikette über `gql()`, `tagsRemove` + Rücklesen, Ledger). Im Aufseher (`fixer_keepalive.sh`, 24 h) nur trocken.
- Wirkt im Aufseher erst nach dem nächsten Aufseher-Neustart (nicht neu gestartet); der Importer liest das Tor beim nächsten Start eines CJ-Runners.

## Proben (`node automation/sport_tag_test.mjs`, Exit 0)
47 Kanarien JS · Mutationsprobe 14/14 (jede Regelgruppe einzeln abgeschaltet → mindestens ein Kanarienvogel kippt; zuerst waren 4 Gruppen unbewacht, Kanarien ergänzt) · PY gleich · Fremd-Kanarien 9/9 · Typ-Tor 4/4 · Gleichlauf JS=PY an 1'946 echten Titeln: 0 Abweichungen · Verdrahtung 3/3.
Rücklesen der 73 Schreibungen: unabhängige Abfrage der Handles → 0 tragen noch eines der drei Tags; Wache meldete Fehler 0.

## Offen / gemeldet
- **Google-Kanal:** «Mittelalterlicher Mönch-Kostüm» (Typ Sport & Outdoor, angelegt 19.12. 08:06 UTC) steht in der Publikation «Google & YouTube» (nur gemeldet, nicht angefasst; Schaufenster-Regel).
- Die 172 «unverdient, nicht eindeutig fremd» bleiben unberührt (Betreiber/nächste Runde: Taschen ohne Sportwort, Haltungsgurte).
- Einzelbild-Fälle von 08:25 (Rohrzange, Handlaser): Importpfad NICHT bestimmt (Typ Werkzeug, Tags cj-real/dropship/neu/neuheit, 1 Medium; `minImg:3` steht auch in `cj_category_fill`) — frühere Aussage «anderer Pfad» war unbelegt.
- Nachmessen: nächste Runde `python3 automation/sport_tag_wache.py` (TROCKEN) → «klar falsch» soll bei neuen Importen 0 bleiben.
