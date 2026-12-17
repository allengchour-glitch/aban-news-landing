# Seiten + Kollektionen: Preise und Versprechen (17.12.2026)

Auftrag: Die beiden Ratgeber-Wachen prüfen jetzt auch **veröffentlichte Seiten** (ohne `internal-*`) und **Kollektionstexte**
(`published_status:published`, `descriptionHtml`), jeweils **DE + FR**. Bis dahin prüften sie nur Blog-Artikel; die Versprechen-Wache
meldete Seiten nur (Mengenrabatt).

Werkzeuge: `automation/ratgeber_preise_wache.py`, `automation/ratgeber_versprechen_wache.py` (Tagesprüfungen
`RATGEBER-PREISE` / `RATGEBER-VERSPRECHEN` + `…-TEST`, Namen unverändert).

## Umfang (gemessen 17.12.2026)

| Quelle | Anzahl | mit FR |
|---|---|---|
| Artikel (ratgeber + magazin) | 360 | 38 |
| Seiten (veröffentlicht, ohne internal-*) | 112 | 22 |
| Kollektionen (veröffentlicht, mit Text) | 1'579 | 1'552 |

## Vorher / nachher

| | vorher (Trockenlauf mit neuen Regeln) | nachher (`--wache`) |
|---|---|---|
| RATGEBER-PREISE | ⚠️ 9 Abweichungen in 7 von 2'051 Dokumenten (6 Seiten, 1 Kollektion; 9 eindeutig, 0 Grenzfälle) | ok — 694 Produkte + 11 Kollektionen mit Preis im Text |
| RATGEBER-VERSPRECHEN | ⚠️ 9 Befunde in 7 Dokumenten (alle Seiten; 7 eindeutig, 2 Grenzfälle) + 7 Handfälle | ok — 101 Codes, 34 Produkte mit Versprechen, 9 Mengenrabatt-Aussagen gegen 3 aktive Rabatte |
| Artikel | 0 neue Befunde (waren schon sauber) | 0 |

## Geschrieben (SCHARF, Sicherung `dropship/seiten-versprechen-1712/vorher.json`, 14 Einträge, Originalstand je Wache)

Preise (eindeutig, Shop-Preis des verlinkten Produkts):

- Seite `jade-roller-vs-gua-sha`: Preiszeile «💰 Nur CHF 24.90» → 22.90
- Seite `polarisierte-sonnenbrillen-vorteile`: «💰 Nur CHF 39.90» → 16.90 (Sprung freigegeben: «Retro Sonnenbrille … 6 Farben» = Produkt, wie die 5 Artikel vom 17.12.)
- Seite `aroma-diffuser-duefte-guide`: Bambus-Diffuser 44.90 → 51.90
- Seite `mini-tasche-crossbody-damen`: Alltags-Umhängetasche «ab CHF 27.50» → ab 52.90 (POD-Preis, Sprung freigegeben)
- Seite `leinenmode-sommer-schweiz`: Leinen-Set «Provence» 34.90 → 39.90 (Zwischenüberschrift)
- Seite `warm-durch-den-winter`: Kuscheldecke klein 23.90 → 27.90, Wolldecke Hahnentritt ab 20.90 → ab 22.90
- Kollektion `kleine-geschenke-mitbringsel` DE + FR: Schmetterlings-Tasse 19.90 → 24.90 (FR mit frischem Digest registriert)

Versprechen (Handfälle, gesichtet, alle Seiten ohne FR):

- `reise-packliste-1-woche`: «Spar 20 CHF mit unserem Travel-Set Premium» (Link = Kollektion sub-reise, ein Set gibt es nicht) → «Weitere Reise-Helfer findest du in unserer Kollektion Reise & Outdoor.» (Überschrift «Bundle-Tipp» → «Reise-Tipp»)
- `reise-essentials-sommerferien-2026`: «Travel-Set Premium … und sparst CHF 20!» → Hinweis auf die Kollektion, ohne Set und Ersparnis
- `maennerpflege-guide-2026`: «🎁 Vatertag-Box (Spare CHF 70)» → «⌚ Herren-Uhren» (Link = Kollektion herren-uhren)
- `schweizer-lifestyle-sommer-2026`: «Sport-Set (Spare CHF 28)» (Produkt ohne Vergleichspreis) → «Sport-Set mit Shorts und BH»; «Selfcare-Box (Spare CHF 30)» → «Geschenkideen»
- `schweizer-geschenke-herbst-winter-2026`: drei erfundene Sets (Weihnachts-Set Deluxe, Selfcare-Box, Adventskalender Beauty), alle auf dieselbe Kollektion → eine Zeile «Geschenkideen für Herbst und Winter»
- `studentengeschenke-premium`: «Studenten-Starter-Box – CHF 89.90 (spare 35!)» → «Geschenke unter CHF 50»
- `polarisierte-sonnenbrillen-vorteile`: «erfüllt alle Kriterien – mit UV400» (Kriterienliste nennt UV400 und Etui) → «ist polarisiert, hat UV-Schutz und kommt in 6 Farben»

## Neue Regeln

**Preis-Wache**
- Kollektionskarte: Preis ohne Produktlink, der genau EINER Kollektion zugeordnet ist (kurze Karte/Zeile oder Preiszeile/Überschrift eines
  Blocks mit genau einer Kollektion und keinem Produkt) = «ab»-Preis. Wahr, wenn die Kollektion aktive Produkte hat und der Preis ≥ ihr
  kleinster aktiver Preis ist; sonst «ab <min>» bzw. Grenzfall (keine aktiven Produkte, grosser Sprung). Der Mindestpreis kommt aus
  `products(sortKey: PRICE)`, geblättert bis zum ersten ACTIVE (in `baby-kleinkind` sind die 100 günstigsten Entwürfe).
- Kollektionslink zwischen Produktlink und Preis: Der Preis gehört dann nicht zum Produkt (Seite mini-tasche: «Urban-Tasche (ab 31.50)»
  wurde vorher der Alltags-Tasche danach zugeschlagen).
- «Spar 20 CHF» ist ein Vergleichswert und kein Kartenpreis. «Ab CHF 50 liefern wir gratis» neben einer Kollektion ist eine Schwelle und keine Karte.

**Versprechen-Wache**
- D Spar-Versprechen («spar(e|st) N CHF», «N % günstiger», «Set-Preis», FR «économisez»): nur wahr mit verlinktem PRODUKT, dessen Vergleichspreis die Ersparnis
  trägt; Codes (A), Mengenrabatte (C), Empfehlungs-/Newsletter-Gutscheine und Energie-/Platzersparnis sind ausgenommen. Unbelegt → Klammer «(Spare CHF 70)»
  weg, Satz als ganzer Block ohne Link weg, sonst Hand.
- E «N % Rabatt» ohne Code und ohne Menge braucht einen aktiven Rabatt mit genau N %; Spannen («10-30% Rabatt», Marktaussage) zählen nicht.
- LI: «Liechtenstein» + Gratisversand im selben Teilsatz = Hand; Versandpreis nach «Liechtenstein» ≠ 14.90 → 14.90; «15–45 Tage» nach Liechtenstein ist wahr.
- Alle Regeln A–E gelten für Seiten und Kollektionen und werden dort auch geschrieben. Ausnahme `NUR_MELDEN_SEITEN` (Impressum, Policies,
  Cookie, Garantie, tiktok-callback): Befund = Grenzfall. JSON-LD wird weiter nie automatisch geändert.

## Ausgemerzte Fehlalarme (Trockenlauf gelesen)

- «Spar 20 CHF» als Kartenpreis der Kollektion sub-reise → `\bspar\b` zählt als Vergleich.
- «Ab CHF 50 liefern wir gratis» als Kartenpreis von hype-jetzt → Schwelle danach (`VERSAND_W` auf den 30 Zeichen nach dem Preis) + Kartenlänge ≤ 140.
- Liechtenstein «15–45 Tage» (faq-versand-lieferung DE + FR) als falsche Lieferzusage → LI-Ausnahme (250 Zeichen davor).
- Kollektion weihnachten-2026 DE + FR «…CHF 4.90. Nach Liechtenstein…» als LI-Gratisversand → Satzende nach einer Zahl trennt jetzt.
- Empfehlungs-Gutschein «spart <strong>CHF 5</strong> (ab CHF 55 Warenwert)» → ausgenommen (Gutschein-Bedingung); Spar-Regel erkennt Leerraum über Tags.

## Offen / Hinweis (keine Befunde nach der Regel)

- 28 Kollektionskarten mit Preis in 20 Artikeln; alle ≥ Mindestpreis der Kollektion, also wahr nach der Regel. Bei 20 davon kostet **kein** aktives
  Produkt genau diesen Preis (Diffuser-Ratgeber: Flame 49.90, Wood-Grain 39.90, Smart-App 29.90, Planet 34.90, Smart Premium 119.90 — Kollektion
  ab 12.90). Die Namen auf diesen Karten sind Modelltypen ohne Produktlink. Das sehe ich als redaktionelle Frage, nicht als Preisfehler; der
  Trockenlauf listet sie als `KARTE … · kein Produkt zu genau diesem Preis`.
- Kollektion `kleine-geschenke-mitbringsel`: Die Tasse kostet jetzt richtig 24.90. Der Absatz «Budget» stellt aber Artikel um CHF 20 vor. Ob die Tasse
  dort bleiben soll, muss jemand redaktionell entscheiden.
- Seite `schweizer-geschenke-herbst-winter-2026` «Kuratierte Sets mit 10-30% Rabatt sind 2026 das beliebteste Schenk-Format» ist eine Marktaussage
  und bleibt stehen.

## Laufzeit (Tagesprüfung, Grenze 60 s)

- Texte: oberste `articles`-Abfrage statt einer Abfrage je Blog (36 s → < 1 s), FR nur `translations` ohne Digest (Digest erst beim Schreiben),
  Artikel, Seiten und Kollektionen werden gleichzeitig geladen (höchstens 6 gleichzeitig). Bei normaler Last dauern alle 2'051 Texte rund 5 s.
- Preise zweistufig: zuerst nur Spannen, Variantenliste nur, wenn sie das Urteil entscheidet (695 Produkte mit allen Varianten: 28 s; ganzer Trockenlauf danach 36 s → 23 s).
- Bündelung: `--wache` legt die Texte 20 min in `/tmp/ratgeber_dokumente_cache.json` ab. Die zweite Wache im Tageslauf lädt sie nicht neu. Jedes Schreiben
  verwirft den Cache.
- Gemessen nachher: RATGEBER-PREISE --wache **24 s**, RATGEBER-VERSPRECHEN --wache **14 s** (mit Cache). Vorher, alter Stand, nur Artikel: 36 s / 46 s.
- ⚠️ Der Eimer der App wird von anderen Motoren geteilt (gemessen: 59–365 von 2000 Punkten frei). Unter Volllast dauerte ein Lauf ohne Cache 75–149 s.
  Die Zeitgrenze der Tagesprüfung bleibt bei 300 s.

## Prüfung

- `--selbsttest`: Preise 81 Kanarien + Mutationsprobe 50/50; Versprechen 110 Kanarien + Mutationsprobe 65/65. Darunter die echten Fälle (Diffuser-Karte,
  Spar 20 CHF, Vatertag-Box, Studenten-Box, Tasche, weihnachten-2026, Empfehlungs-Gutschein), der Test «Seiten nur melden» (Impressum → Grenzfall, keine
  Änderung; normale Seite wird geschrieben), «Kollektion schreibt nur id + descriptionHtml» und «FR mit frischem Digest / vorher outdated → nicht registriert».
- `tools/taegliche_pruefungen.py --selbsttest`: OK (248 Prüfungen).
