# Ads-Wache (Google Shopping, ab 17.12.2026) — Ablauf fuer die Verbesserungsrunde

Jede Runde, solange eine der Kampagnen «Bessere Produkte 1712» (24637553211) oder «Schmuck 1712» (24648692050) auf ENABLED steht oder Kosten hat. Nur LESEN. Konto 7198263241 (HYPD). Kein approve/apply, kein Budget, nichts einschalten ohne Betreiber-Wort.

1. Abfragen aus `automation/ads_wache_gaql.json` → `abfragen` mit HYPD `google_ads_run_gaql` ausfuehren (kampagne, produkt, suchbegriff, kauf_aktion). HYPD gibt es nur in Sitzungen, nie aus Skripten.
2. Ergebnis in EINE Datei im Schema `eingabe_schema` legen (Scratchpad, nicht ins Repo): `kampagnen`, `produkte`, `suchbegriffe`, `kauf_aktion` {last_received, last_conversion}, `stand` (ISO). GAQL-Zeilen duerfen flach oder verschachtelt sein, `cost_micros` oder `cost_chf`.
3. `python3 automation/ads_wache_auswerten.py DATEI.json` → Zeile «ADS: …». Exit 0 = ok, 1 = ⚠️, 2 = unklar (Eingabe leer; nie als «ok» melden).
4. Bei ⚠️ druckt das Skript fertige «PAUSE-ENTWURF / NEGATIV-ENTWURF»-Zeilen. Daraus mit `google_ads_draft_status_changes`, `google_ads_draft_product_group_changes` oder `google_ads_draft_negative_keyword_list_changes` einen ENTWURF anlegen (nie freigeben). Dem Betreiber in 1 Zeile melden: Kampagne, Kosten, Entwurf wartet. Ohne ⚠️ nichts melden, nur Zeile ins Journal/Messprotokoll `dropship/GOOGLE-ADS-LAUF-1712.md`.
5. Stopp-Regeln (Quelle `GOOGLE-ADS-SCHMUCK-1712.md` §5): Kampagne ≥ CHF 30 ohne Kauf; Produkt ≥ CHF 8 ohne Warenkorb (all_conversions); ≥ 30 % der Suchbegriff-Kosten auf Marken/Muell (Liste in der JSON); Laufzeit 14 Tage; Kauf-Aktion nie/> 72 h ohne Aufruf waehrend eine Kampagne laeuft.

Pruefstand: `python3 automation/ads_wache_auswerten.py --selbsttest` und `--mutation` (laufen auch im Aufseher als Tagespruefungen ADS-WACHE-TEST / ADS-WACHE-MUTATION). Schwellen aendern nur in der JSON — danach beide Proben.
