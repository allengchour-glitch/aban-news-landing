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
