# Veraltete FR-Übersetzungen, 16.12.2026 (Folgeaufgabe 12)

**Ergebnis:** 62 Ressourcen von Hand ins Französische neu geschrieben (Sie-Form, HTML 1:1, Links /fr/, Versand CHF 4.90), registriert und `outdated=false` zurückgelesen (62/62). Veraltete FR (ohne Produkte): **298 → 236**. FR-VERSANDPREIS: **0** Stellen.

## Messung vorher (16.12. ~23:40 UTC, `python3 automation/fr_outdated_1612.py --messen`)
| Typ | veraltet | |
|---|---|---|
| COLLECTION | 293 | 126 nur Titel, 167 mit Text/Meta |
| PAGE | 2 | faq, ueber-uns |
| ARTICLE | 2 | Weihnachtsgeschenke 2026, Rizinusöl-Wickel |
| SHOP_POLICY | 1 | Versandrichtlinie |
| BLOG/MENU/LINK/FILTER | 0 | |
| PRODUCT (separat) | 115 | von 97'955 übersetzbaren Produkt-Ressourcen; Werkzeug dafür `fr_veraltet_0312.py` (Groq) |

Die Liste aus FOLGEAUFGABEN («~93») war veraltet; gezählt sind 298.
Rangfolge: Seiten/Artikel/Richtlinie zuerst, dann Kollektionen nach menschlichen Sitzungen (Landeseite, 90 T, DE+FR).

## Was falsch war (Beispiele)
- **faq** (FR + JSON-LD): «en dessous CHF 7.» → «CHF 4.90».
- **Versandrichtlinie**: Satz zum Versand unter CHF 50 ohne Preis → «coûte CHF 4.90 par commande».
- **weihnachten-2026, wasserfester-schmuck, herren-jeans-bootcut, schmuck-uhren, viral-hits, sub-hausschuhe, powerbanks**: «CHF 7» als Versandpreis.
- **ueber-uns**: alter Absatz «taie d'oreiller en soie CHF 80 à 150» (DE längst gestrichen), Versprechen «De vrais avis» statt «Bewertungen mit ehrlicher Herkunft», «Italiano» als Service-Sprache (DE nur DE/EN/FR).
- **Rizinusöl-Artikel**: Produktkarte und «Le plus commandé» fehlten, FAQ 4 statt 6 Fragen (HTML + JSON-LD ergänzt).
- **Kollektionen** wie geschenke-unter-50-franken, beamer-heimkino, haushaltsgeraete, trends-gadgets: FR hatte 2–3 Absätze, DE inzwischen FAQ-Block mit Preisen/Lieferzeit/Rückgabe (bis 23 Blöcke) → komplett neu übertragen.
- **kostueme-ch-lager**: FR versprach «livraison en 1–2 jours ouvrables» und «Plus de 2'000 costumes» → jetzt wie DE (Lieferdatum beim Artikel).

## Mechanische Prüfung je Ressource (`automation/fr_outdated_1612.py`, Selbsttest 15 Fälle)
DE-Wortrest-Liste · Tag-Zahl FR = DE · keine Du-Form · kein «CHF 7» (auch im JSON-LD) · kein Platzhalter. 62/62 bestanden vor dem Schreiben.
Besuchersicht: WebFetch /fr/collections/halloween zeigt den neuen Text («Délicieusement effrayant …, beaucoup depuis l’entrepôt suisse»).

## Wächter FR-VERSANDPREIS geschärft
`tools/fr_versandpreis_wache.py` übersah «CHF 7.» und «CHF 7,» am Satzende (Lookahead schloss «.»/«,» aus) — 9 echte Stellen blieben unsichtbar. Neue Regel schliesst nur «7.90»/«7,50»/«70»/«7–15» aus; Selbsttest 14/14, Live 0 Stellen.

## Dateien / Rückweg
- Texte: `dropship/fr-outdated-1612/batch1..9.json` (resourceId → key → FR)
- Sicherung alte FR: `dropship/_fr_outdated_vor_1612.jsonl` (62 Zeilen) · Ledger `dropship/_fr_outdated_1612.jsonl`
- Rückweg: `python3 automation/fr_outdated_1612.py --zurueck`

## Offen (Rest 236 Kollektionen + 115 Produkte)
118 nur Titel (FR meist inhaltlich korrekt, nur DE-Titel umformuliert — schnell), 118 mit Text/Meta. Nächste nach Besuchen:
sub-yoga-fitness · damen-blusen · geschenke-fuer-ihn · haarstyling-geraete · leder-kunstleder-rucksaecke · sub-ohrringe · handarbeitssets-sticken-haekeln · waerme-komfort · herren-jacken-winter · boho-ethno-schmuck · schmuck-sets · schuhe · damen-schuhe · herren-schuhe · herrenuhren-schmuck · babykleidung · herren-jacken · jumpsuits-overalls · jeans-denim · herren-pullover · sub-ringe · baby-kinder-sets · spielzeug-ch-lager · damen-umhaengetaschen · kuechenhelfer …
Weiter so: Messung `--messen`, Texte als `batchN.json`, Trockenlauf, `--live`. Shopify markiert jede künftige DE-Änderung wieder als veraltet → Messzeile könnte täglich in `tools/taegliche_pruefungen.py` (noch nicht verdrahtet).

## Prüfung (unabhängig, 16.12.2026 ~22:15 UTC) — BESTANDEN
- 10 zufällige Ressourcen (Seed 1612; 16 Felder: 9 Kollektionen + Artikel Rizinusöl-Wickel) live per `translatableResource` gelesen: 16/16 Wert = Batch-Datei (mit /fr/-Linkpräfix), 16/16 `outdated=false`, HTML-Tagzahl DE = FR in allen Feldern.
- Sprache: sauberes Französisch, durchgehend «vous», kein tu/toi; Inhalt deckt die deutsche Fassung ab (Absätze, FAQ, Meta). Preise: CHF 50 Gratisgrenze «après réduction», CHF 4.90, 10–20 jours ouvrables (CH) / 15–45 (LI) wie DE; kein «CHF 7» (2 Treffer einer groben Suche waren CHF 75 / 75.90).
- WebFetch /fr/collections/viral-hits: neuer FR-Einleitungstext, kein «CHF 7».
- Nebenbefund (ausserhalb dieser Aufgabe, nicht geändert): Im FR-Menü stehen deutsche Uhren-Unterpunkte («Quarzuhren», «Mechanische Uhren», «Sportuhren», «Digitaluhren», «Taschenuhren») — fehlende, nicht veraltete Menü-Übersetzungen.

## Lauf 2 (16.12.2026, ~22:20 UTC) — 178 weitere Kollektionen
**Ergebnis:** veraltete FR (ohne Produkte) **236 → 58** (`--messen`: COLLECTION 58, alles andere 0). 178 Ressourcen geschrieben, `outdated=false` zurückgelesen 178/178, 0 abgelehnt. FR-VERSANDPREIS weiter 0. Selbsttest 15/15.
- **Alle 118 Nur-Titel-Fälle** (`batch10_titel.json`): FR-Titel gegen DE geprüft; 112 inhaltlich richtig und nur neu registriert, 6 korrigiert: herren-jeans «Jeans» → «Jeans pour homme», tier-pullover-hoodies «… pour animaux», tier-maentel-winter «Manteaux d’hiver & vestes chaudes pour chiens», herren-businessschuhe «derbies» → «chaussures basses», aroma-diffuser-flamme-licht «Avec effet flamme ou lumière LED».
- **60 Text/Meta-Fälle** (`batch11`–`batch16`, Quellen in `fr-outdated-1612/quelle/b11..b16.py`): Rang 1–56 nach Sitzungen (Mensch, Landeseite Kollektion, 90 T, DE+FR zusammengezählt; nur 33 hatten überhaupt Sitzungen, max. 2) + die 4 reinen Meta-Fälle (sub-wander-arbeitsschuhe, licht-led-strip, tierspielzeug, glamour-glitzer).
- Zusätzlich zu den Prüfungen des Werkzeugs: Link-Liste FR = DE (gleiche Ziele, gleiche Reihenfolge, nur /fr/-Präfix) 60/60.

### Was falsch war (Beispiele)
- **sub-ringe**: FR erfand Marken (« Panarea et Breil », « Folli Follie », Set « Eternità » in Silber 925) — DE nennt keine; jetzt wie DE.
- **waerme-komfort**: FR handelte von Luftreinigern und Hanteln, DE von Heizkissen/Handwärmern → neu.
- **spielzeug-ch-lager, suesses-esswaren, beauty-haar**: FR versprach «livraison en 1–2 jours ouvrables» (DE: Lieferdatum beim Artikel) → entfernt.
- **eu-lager-schnell**: Titel «Stock UE — délai plus court» und «arrivent plus vite que l’expédition directe depuis l’Asie» (DE längst neutral) → «Entrepôt UE», ohne Tempoversprechen.
- **kratzbaeume**: FR «la charge maximale figure sur chaque page produit» — DE sagt das Gegenteil (fast kein Hersteller nennt sie) → korrigiert, 6-Fragen-FAQ ergänzt.
- **FAQ-/Ratgeber-Blöcke fehlten in FR** bei damen-blusen, schmuck-sets, haarstyling-geraete, herrenuhren-schmuck, shorts-bermudas, hundebetten, trinkbrunnen-katzen, streetwear-grafik, damen-schuhe/herren-schuhe/beauty-haar («Trouver vite»-Listen) — übertragen, inkl. CHF 4.90 unter CHF 50.
- **top-5-start, bestseller-shop, hochzeitsgeschenke, unter-chf-25, geschenke-unter-100-franken, geschenke-fuer-ihn/-sie**: FR beschrieb ein altes Sortiment (Jade-Roller, Saphirglas-Uhr, Paar-Uhren …) → wie DE.
- **sub-ohrringe, sub-ringe, premium-schmuck, herren-pullover, waeschekoerbe**: Übersichts-Link zeigte auf die falsche Elternseite → wie DE.
- Mehrere FR-Texte mit «Marques premium», «Qualité vérifiée · Livraison rapide» (DE gestrichen) → entfernt.
- Nebenbefund (nicht geändert): DE-Titel `damen-handschuhe-strick-fleece` heisst «Strickschuhe & Fleecehandschuhe» (gemeint Strickhandschuhe); FR «Gants en maille & en polaire» ist richtig.

### Besuchersicht
WebFetch /fr/collections/haarstyling-geraete zeigt den neuen Text («Appareils de coiffage pour la maison : sèche-cheveux, brosses soufflantes et brosses lissantes.»; vorher «Lisseurs et fers à lisser …»). /fr/collections/kratzbaeume: neue Einleitung sichtbar; der FAQ-Teil liegt jenseits des von WebFetch gelesenen Ausschnitts (Admin-Rücklesen = Wahrheit).

### Sicherung / Rückweg
178 neue Zeilen (Feld `"lauf": 2`) an `dropship/_fr_outdated_vor_1612.jsonl` angehängt (jetzt 240), Ledger `dropship/_fr_outdated_1612.jsonl`. `--zurueck` spielt alle Zeilen der Sicherung zurück (Lauf 1 + 2).

### Offen (58 Kollektionen, alle ohne Sitzungen in 90 T) + 115 Produkte
Rang 57–117 der Messliste ohne die 4 Meta-Fälle, u. a. gaming, hautpflege-skincare, sub-beleuchtung, sub-deko, sub-taschen, erste-august, handy-zubehoer, herren-hosen, damen-hosen, uhren, herren-uhren, rucksaecke, kuechenhelfer, sneaker-sportschuhe, elektronik-laden, haustier-hunde, adventskalender, lederarmbaender … Gleiche Methode: `quelle/bNN.py` → `bauen.py` → Trockenlauf → `--live`.

## Prüfung Lauf 2 (unabhängig, 17.12.2026) — BESTANDEN
- `--messen`: 58 veraltete FR-Ressourcen (alle COLLECTION), wie gemeldet.
- 10 zufällige Titel aus batch10_titel.json (yoga-pilates-zubehoer, freizeit-sportrucksaecke, velo-lauf-trinkrucksaecke, herren-jacken-leder, damen-hosen-jogging, damen-kleider-traeger, velo-velo, uhrenarmbaender-smartwatch, schreibtischlampen, herren-jacken-outdoor): Französisch korrekt, Inhalt = DE, outdated=false.
- 12 zufällige Texte aus batch11–16 (spielzeug-ch-lager, kuche-kochen, beauty-haar, neu, vegan, schmuck-sets, home-family, sub-ohrringe, jumpsuits-overalls, jeans-denim, herren-schuhe, bestseller-unter-50; je meta + body): vous-Form, Inhalt = DE, CHF 4.90 unter CHF 50 (schmuck-sets), kein CHF 7, keine erfundenen Angaben, alle Schlüssel outdated=false.
- Nebenbefund behoben: DE-Titel `damen-handschuhe-strick-fleece` «Strickschuhe & Fleecehandschuhe» → «Strickhandschuhe & Fleecehandschuhe» (SEO-Titel sagte schon «Strick- & Fleecehandschuhe»); FR-Titel «Gants en maille & en polaire» mit neuem Digest neu registriert, outdated=false. Ledger-Zeile `key: title_de` (alt/neu) in `_fr_outdated_1612.jsonl`.
