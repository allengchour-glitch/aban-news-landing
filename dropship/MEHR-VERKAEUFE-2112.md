# Mehr Verkäufe 21.12.2026 (Betreiber «mach mehr verkäufe»)

Werkzeug: `automation/gutschein_xmas_2112.py` (Trockenlauf / `SCHARF=1` / `--nach-weihnachten` / `--zurueck` / `--pruefen` / `--selbsttest`, 23 Prüfungen).
Sicherungen: `dropship/mehr-verkaeufe-2112/sicherung_gutschein_xmas.json` (DE-/FR-Text, volle Reihenfolge, Sortierung der 6 Kollektionen vor dem Schreiben),
`sicherung_kollektionen_vorher.json` (Lesestand 14:35 UTC inkl. erste 50 Produkte + FR-Übersetzungen), Schreibstand `stand_gutschein_xmas.json`.

## 1. Messung (vorher, 21.12.)
- 14 T, nur Menschen CH+LI (aus dem Auftrag): 7'378 Sitzungen, Kaufquellen chatgpt.com 344/14 Körbe/4 Käufe, search 268/9/2, direct 6'034/21/7.
- Abschlüsse je Tag (CH+LI, Menschen): 11.12. 1 · 14.12. 1 · 16.12. 2 · **17.–21.12. 0**. Letzte Bestellung #1068 (17.12.).
- Geschenkkarte (`luxestyle-gutschein`, CHF 25/50/100, ACTIVE, kaufbar, Online Store publiziert): 0 Einstiege in 30 T, keine Bestellung seit 21.11.
  Stand in `weihnachten-2026` auf Platz 5, in premium-schmuck / uhren-auswahl / weihnachtspyjama-familie gar nicht.
- Einstiege 14 T (CH+LI, Menschen) → Körbe: premium-schmuck 77 → 0 · uhren-auswahl 32 → 0 · weihnachtspyjama-familie 13 → 1 · kinder-familien-looks 10 → 2 · kinder-familie-weihnachten 8 → 2 · weihnachten-2026 0.
- `weihnachten-2026` (MANUAL, 638): Plätze 2–48 fast nur CH-Lager-Plüsch, Kostüme, Bruder-Spielzeug (Ordnung vom 16.12.); Text begann mit «Spielzeug ab Schweizer Lager kommt in 2–3 Werktagen» (CH-Lager soll nicht beworben werden, Journal: «ch lager sind doofe produkten»; ab heute Nachmittag ohnehin zu spät).
- `premium-schmuck`: Text versprach «Moissanite-Schmuck mit Zertifikat und ausgewählte Stücke mit Edelsteinen» — **0 aktive** Moissanit-/Edelstein-Produkte (21 DRAFT). Sortierung CREATED_DESC (neueste ungetestete Importe zuerst).
- Hebel 3 (ChatGPT): Produkte der Bestellungen #1051/#1059/#1063/#1065 alle ACTIVE, kaufbar, Preis gesetzt, Lieferzeit im Text («10–20 Werktage» bzw. Schweizer Lager 2–3 WT) → **keine Änderung, keine Weiterleitung nötig**.
  Top-ChatGPT-Landeseiten 30 T: `/` 19, pc-gaming 17, kinder-familien-looks 9 (2 Körbe), kochutensilien-sets 8, personalisierte-ketten 8 (3 Körbe), kinder-familie-weihnachten 8 (2 Körbe) — alle nennen die Lieferzeit; die zwei Familien-Seiten sagen «vor Weihnachten nicht garantiert» ohne Ausweg → in Hebel 1 aufgenommen.
  ChatGPT-Sitzungen/Tag: 40/41 (13./14.12.) → 16–17 (18.–20.12.) → 6 (21.12. bis Mittag).

## 2. Umgesetzt (21.12. ~14:40–14:50 UTC, live, zurückgelesen)
1. **Geschenkkarten-Absatz** vorn in 6 Kollektionen, DE + FR (12 Texte): weihnachten-2026, premium-schmuck, uhren-auswahl, weihnachtspyjama-familie, kinder-familien-looks, kinder-familie-weihnachten.
   «🎁 Zu spät für die Post? Schenke die digitale LuxeStyle-Geschenkkarte (CHF 25, 50 oder 100) – sie kommt sofort per E-Mail. Was du jetzt im Direktversand bestellst, kommt nicht mehr vor dem 24. Dezember an; die Karte lässt sich ausdrucken und unter den Baum legen.» (+ Tipp bei Pyjama/Uhren).
   Bei den zwei Familien-Seiten steht er direkt hinter der Einleitung von `kollektion_landing_1612.py` (deren Wache: 3/3 aktuell, 0 Befunde).
   Block «Spielzeug ab Schweizer Lager» (`<!--lx-vor-weihnachten-->`) aus weihnachten-2026 DE+FR und weihnachtspyjama-familie FR entfernt.
   uhren-auswahl hatte keine FR-Übersetzung → ganze FR-Fassung neu (Gutschein-Absatz + übersetzter Text).
2. **weihnachten-2026**: Geschenkkarte Platz 1, Plätze 2–48 nur aktive Ware ohne CH-Lager/Kostüm/Plüsch (124 Moves). Vorher 44 von 48 vorderen Plätzen CH-Lager/Kostüm/Plüsch (Geschenkkarte Platz 5), nachher `G` + 47 × Direktversand-Ware.
3. **uhren-auswahl**: Geschenkkarte hinzugefügt (20 → 21 Produkte) und auf Platz 1.
4. **premium-schmuck**: Satz korrigiert → «Schmuck mit feiner Verarbeitung — Ketten, Ohrringe und Armbänder in Gold- und Silberoptik, mit Perlen oder Zirkonia» (DE+FR); Sortierung CREATED_DESC → BEST_SELLING.
- Rücklesen Admin: 6/6 DE-Block, 6/6 FR-Block, 0 Altblock, 0 «Moissanit»; Wache `GUTSCHEIN-XMAS: ok (xmas, 6 Kollektionen …)`.
- Öffentlich (WebFetch, Cache-Parameter): premium-schmuck Kopftext = «Zu spät für die Post? Schenke die digitale LuxeStyle-Geschenkkarte …»; /fr/…/weihnachtspyjama-familie «Trop tard pour la poste ? …»; uhren-auswahl erste Karte = Geschenkkarte.
- **Falle (gelernt):** `sections/lx-collection-welten.liquid` nimmt als Kopftext den ersten Teil, der wörtlich `<p>` enthält. Ein `<p class="…">` erschien deshalb nur unten unter «Details zu …» → Marke an das `<strong>` gelegt (`<p><strong class="lx-gutschein-xmas-2112">`); die Geschenkkarte steht im ersten Satz, weil der Kopf auf ganze Sätze (~24 Wörter) gekürzt wird.
- Zusammenspiel geprüft: Anlass-Wache sortiert weihnachten-2026 nach dem Lager-Bestellschluss mit `sofort_zuerst` (Geschenkkarte oben, Rest stabil) → kein Gegenlauf; ihr Satz wird hinter das erste `</p>` gesetzt → unser Absatz ist ein einzelner `<p>` ohne Kommentar-Paar (Selbsttest-Fall).
- Bewusst offen: FR-Text von weihnachten-2026 war schon vorher «outdated» (300 statt 420 Artikel); das Neu-Registrieren setzt den Status zurück, ohne den Inhalt zu aktualisieren.

## 3. Wächter
`tools/taegliche_pruefungen.py`: `GUTSCHEIN-XMAS` (`--pruefen`) + `GUTSCHEIN-XMAS-TEST` (`--selbsttest`). Bis 24.12. ⚠️ wenn ein Absatz fehlt (DE oder FR) oder die Karte in weihnachten-2026/uhren-auswahl nicht Platz 1 ist oder nicht kaufbar; ab 25.12. ⚠️ solange ein Absatz oder die Karte in uhren-auswahl noch steht.
Dazu die Klasse «Kollektionstext verspricht Moissanit/Edelstein/Zertifikat ohne aktives Produkt» für die 4 Top-Landeseiten. Gegenprobe: vor dem Schreiben meldete die Wache 9 Befunde (u. a. premium-schmuck Moissanit), mit Datum 25.12. auf dem neuen Stand 7.

## 4. Hebel 2 (ab 25.12., vorbereitet)
Erinnerung `trig_01DvhX4GymDWpMW2sVnNhy4f` (25.12. 07:37 Zürich) → `SCHARF=1 python3 automation/gutschein_xmas_2112.py --nach-weihnachten`:
Geschenkkarten-Absatz weg (6 × DE/FR), Karte aus uhren-auswahl, Satz «Nach Weihnachten: Für dich selbst oder als Nachgeschenk: Lieferung … 10–20 Werktagen …» auf premium-schmuck, uhren-auswahl (dazu «vor Weihnachten nicht garantiert» gestrichen), weihnachtspyjama-familie («Für Weihnachten 2027 vormerken …»), weihnachten-2026 («Restposten und Vorrat für Weihnachten 2027»).
Die Reihenfolge von weihnachten-2026 setzt am 25.12. die Anlass-Wache selbst zurück (Ledger «vorher»).

## 5. Rückweg
- Alles zurück auf den Stand vor 21.12.: `SCHARF=1 python3 automation/gutschein_xmas_2112.py --zurueck` (Text aus der Sicherung, wenn seit unserem Schreiben unverändert, sonst nur unser Absatz weg und der Schmuck-Satz zurück; FR von uhren-auswahl wird entfernt; Karte aus uhren-auswahl; Reihenfolge weihnachten-2026 aus der Sicherung; premium-schmuck wieder CREATED_DESC).
- Theme: nichts geschrieben. Vorschlag Ankündigungsleiste: `dropship/mehr-verkaeufe-2112/theme_vorschlag.md` (Live-Datei gesichert, braucht Betreiber-Ja).

## 6. Nachmessung
- **25.12. ~08:00 Zürich** (mit der Erinnerung) und **04.01.2027**:
  `python3 tools/besucher_quellen.py --tage 4` (21.–24.12.) und Einzelabfragen:
  `FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout WHERE human_or_bot_session = 'human' AND session_country IN ('Switzerland','Liechtenstein') AND landing_page_path = '/collections/premium-schmuck' SINCE 2026-12-21 UNTIL 2026-12-24`
  (gleich für uhren-auswahl, weihnachtspyjama-familie, kinder-familien-looks, kinder-familie-weihnachten).
- Bestellungen mit Zeile «Digitale LuxeStyle Geschenkkarte» 21.–24.12. (Basis 0 seit 21.11.): `orders(query:"created_at:>=2026-12-21")` → lineItems.title.
- Abschlüsse/Tag ohne Bot-Welle 26.12.–04.01. gegen 21.11.–17.12. (Basis ~0,9/Tag); Körbe aus premium-schmuck (Basis 77 Einstiege → 0 Körbe in 14 T).
- Erwartung (Schätzung, nicht belegt): 1–4 Geschenkkarten bis 24.12.
