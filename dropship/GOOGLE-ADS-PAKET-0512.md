# Google-Ads-Paket 05.12.2026 — «google ads pimp / mehr besucher» (Betreiber, Sitzung «Luxestyle status»)

Konto 719-826-3241 (ID 7198263241, CHF). Zahlen tragen **GEMESSEN** (mit Quelle) oder **SETZUNG** (meine Annahme, nicht gemessen). Rohdaten und Werkzeuge: `dropship/google-ads-0512/`, `tools/besucher_quellen.py`, `tools/ads_kandidaten.py`, `tools/ads_artikel_ids.py`, `tools/ads_paket_pruefen.py`. Tore: `dropship/tore/google-ads-besucher-0512.md`.

## 0. Kurzfassung (5 Zeilen)

1. **Anzeigen bringen kaum Besucher:** `google / cpc` = 32 von 1'328 menschlichen Sitzungen (2.4 %), 2 Warenkörbe, 0 Käufe; von 30 bezahlten Bestellungen seit 01.10. kam keine über eine Anzeige (GEMESSEN, Shopify 05.12.). Die Besucher wachsen durch ChatGPT (663, ×2.1) und Googles Gratis-Einträge (40, ×8).
2. **Die laufende Pyjama-Anzeige zahlt sich rechnerisch nicht:** Netto-Marge Median CHF 7.46, Klick CHF 0.49 → Kaufquote 6.6 % nötig, der Shop hat 0.9 % (Abschnitt 4). Sie läuft bis zum Kipptag Mi 09.12.
3. **Heute am Konto erledigt (5 Änderungen, alle umkehrbar, kein Rappen mehr Budget):** 57 Ausschlusswörter, 5 Englisch-/Marken-Keywords pausiert, Anzeige von 6/2 auf 15/4 Texte (ohne «Schweizer»), Suchpartner aus, Kauf-Wert nicht mehr fix 1 USD (Abschnitt 10).
4. **Neu vorbereitet, nicht eingeschaltet:** ein Uhren-Test mit 87 Artikel-IDs aus 24 geprüften Produkten (keine Schreibvorgänge am Produkt). Budget-Entscheid bleibt bei dir (Abschnitt 3).
5. **Dein Anteil (3 Klicks, ~10 Minuten):** YouTube-Aktionen auf «sekundär» (Abschnitt 2), Autopilot-Region prüfen (Abschnitt 8), Uhren-Test ja/nein (Abschnitt 3).

## A. Besucher in Zahlen (Shopify, nur Menschen, 30 Tage gegen die 30 davor; `tools/besucher_quellen.py`)

| Quelle | jetzt | davor | Körbe | Kauf-Sitzungen |
|---|---:|---:|---:|---:|
| alle | 1'328 | 966 (+37 %) | | 12 |
| chatgpt.com | 663 | 313 | 51 | 5 |
| Google Gratis-Einträge (`google / product_sync`) | 40 | 5 | 2 | 1 |
| Google-Anzeigen (`google / cpc`) | 32 | 25 | 2 | 0 |
| Pinterest (organisch) | 9 | 21 | 0 | 0 |

GEMESSEN 05.12.2026 17:56 UTC (`dropship/google-ads-0512/besucher-vorher.json`; GA4 ist nicht verbunden, Shopify ist die einzige Besucherquelle). Bestellungen seit 01.10. ohne Storno nach letztem Besuch (30): ChatGPT 9 (CHF 482.97), Google gratis 7 (CHF 242.83), direkt 14 (CHF 645.15), Anzeigen 0 (GEMESSEN, `/tmp/orders_ab_okt.json` aus der Admin-API). **Folgerung:** Mehr Besucher kommen aus den Quellen, die schon wachsen und nichts kosten (ChatGPT-Antwortseiten, Gratis-Einträge). Anzeigen lohnen sich nur, wo die Rechnung aufgeht — das sind Uhren und die Shop-Autopilot-Kampagne, nicht Pyjamas.

## 1. Adspirer (Konto-Zugang)

- **Verbunden:** Lesekonnektor «Marketing Analytics & Attribution» und Schreibkonnektor «Ads Performance Marketing Agent» zeigen beide Konto 7198263241 als `connected`, `active` (GEMESSEN `get_connections_status` 05.12.). Ein zweites Konto 9076249080 steht auf `not_activated` — ignoriert.
- **Gratis-Stufe:** 15 Aufrufe im Monat für beide zusammen; **14 verbraucht, 1 übrig bis 04.01.2027** (GEMESSEN `get_connections_status` 05.12. abends; die Antworten der Schreibaufrufe zeigten 12 und 13, der angezeigte Zähler hinkt um eins nach). Kostenlos bleiben `get_tool_schema`, `get_connections_status`, `get_usage_status`; `search_tools` ist gratis, liefert aber jedes Mal die ganze Liste von 176 Werkzeugen (nur einmal rufen).
- **Folge:** Der letzte Aufruf ist für das Pausieren der Pyjama-Kampagne am 09.12. reserviert. Das Zurücklesen der fünf Änderungen machst du in Google Ads unter Werkzeuge → Änderungsverlauf; dort muss die Anzeige zudem «Zugelassen» zeigen (nicht «Eingeschränkt» oder «Abgelehnt»). Alles Weitere am Konto läuft über die Google-Ads-Oberfläche oder ein Upgrade (Preis nicht geprüft, Betreiber-Entscheid).
- **Sonst bleibt «Opus Growth»** nur mit der Search Console verbunden (GEMESSEN 05.12.) — kein Ads-Zugang darüber.

## 2. Conversion-Messung (Kauf-Erfassung)

- **Befund (GEMESSEN `list_conversion_actions` + `audit_conversion_tracking` 05.12.):** drei Aktionen, alle «primär» und in «Conversions» gezählt: **Kauf** (PURCHASE, Webseite, Klick 30 T / Sicht 1 T, bisher fest «1 USD immer»), **YouTube channel subscriptions** (1 CHF) und **YouTube follow-on views** (1 CHF). Audit-Note **C (73.3/100)**; kritisch: «keine der drei hat in 7 Tagen Conversions aufgezeichnet» — bei 0 Anzeigenkäufen kein Beleg für ein kaputtes Tag, aber auch keiner für ein funktionierendes; «Enhanced Conversions» ist per Schnittstelle nicht prüfbar.
- **Heute geändert:** Kauf zählt den Warenkorbwert des Tags statt fest 1 USD (`always_use_default_value=false`; Rückweg: auf `true` und `value` 1). Sonst wäre jeder Anzeigenkauf als 1 USD gebucht worden und jede ROAS-Zahl falsch.
- **Dein Klick (3 Minuten), weil die letzten Gratis-Aufrufe fehlen:** Google Ads → Ziele → Conversions → Zusammenfassung → «YouTube channel subscriptions» und «YouTube follow-on views» öffnen → **«Als primäre Aktion verwenden» ausschalten** (= sekundär). Danach zählt «Conversions» nur noch Käufe. Dann bei «Kauf» den Status lesen: «Aufzeichnung läuft» oder «Keine aktuelle Conversion» ist ohne Verkauf normal.
- **Prüfung ohne Verkauf:** Shopify → Apps → Google & YouTube → Einstellungen → Conversion-Tracking «aktiv»; im Warenkorb mit Google Tag Assistant sehen, dass das Google-Tag lädt. Die Wahrheit bleibt Shopify: `tools/besucher_quellen.py` zählt Anzeigen-Sitzungen, Körbe und Käufe über `utm_medium=cpc`, unabhängig vom Google-Tag.

## 3. Uhren-Kampagne (Test, noch nicht eingeschaltet)

**Warum Uhren (GEMESSEN):** Von 12 verkauften Uhren seit 01.10. kosten 10 CHF 23.90–35.90; die Shop-Autopilot-Kampagne verkaufte 3 von 4 Bestellungen als Uhren (`SHOP-APP-KAMPAGNE-2611.md`); der einzige Google-Gratis-Kauf (#1053) war eine Quarzuhr. Nach den Schutzbedingungen von `tools/ads_kandidaten.py` bleiben 200 Kandidaten (197 Uhren, 3 Gewinner; Netto-Marge CHF 13.08–30.84, Median 15.70; `kandidaten.csv`); Alle 200 Hauptbilder sind per Texterkennung gelesen (197 mit Text, 3 ohne): **1 Treffer** (NIBOSI-Uhr mit «SWISS BRAND» auf dem Zifferblatt → `bild_sperre.txt`, ersetzt). **Kein Treffer heisst nicht «sauber»**, nur «grosse Schrift ist unauffällig» — darum die Sichtprobe vor dem Einschalten.

**Die Liste (GEMESSEN, frisch gegen den Shop gelesen):** 24 Produkte = 21 Uhren (CHF 33.90–44.90, Netto-Marge CHF 13.08–30.84, Median 16.16 über alle 24) und 3 Gewinner mit je einem Kauf seit 01.10. (Ladegerät CHF 27.90, Kubanische Gliederkette CHF 22.90–32.90, Hundepullover CHF 21.90–28.90); 14 der 24 Produkte liegen im Preisband bis CHF 36.90, wo die Käufe lagen. Alle 87 Varianten sind aktiv, lieferbar, im Google-Kanal, ohne Sperr-Tag und ohne Ausschluss von Shopping-Anzeigen (`python3 tools/ads_artikel_ids.py --pruefen` → TOR-OK).

**CJ-Tor (05.12.2026, GEMESSEN):** Die erste Fassung der Liste enthielt zwei Uhren, die CJ ausgelistet hatte («Product has been removed from shelves», API 1602002; im Shop aktiv, im Ledger `_cj_verfuegbarkeit.txt` «ok», weil es jedes Produkt nur einmal prüft; beide stehen jetzt im Shop auf Entwurf mit den Tags `cj-entfernt`), und vier Uhren, deren Titel oder Text «wasserdicht» versprach, ohne dass das CJ-Datenblatt eine Wasserangabe (Tiefe, ATM, IP) trägt — «Waterproof» steht nur im Produktnamen des Lieferanten (ein Shopping-Inserat zeigt den Titel). `tools/ads_artikel_ids.py` fragt deshalb vor der Aufnahme CJ je Produkt (`tools/cj_urteil.py`, nur «ok» kommt in die Liste) und lässt unbelegte Wasserversprechen weg; das Urteil steht in `cj_urteil.tsv`. **Vor dem Einfügen der IDs einmal `python3 tools/ads_artikel_ids.py --pruefen --cj-frisch` laufen lassen** (fragt CJ jetzt; ein «ok» gilt höchstens 3 Tage).

**Warum Artikel-IDs und keine Etiketten (Lehre vom 13.10.):** Ein Etikett zu schreiben ändert das Produkt, und Aurora stand 32 Minuten danach auf «Over capacity». Die ID-Liste braucht keinen einzigen Schreibvorgang.

**Aufbau (SETZUNG, deine Entscheidung):** die pausierte Kampagne «Sales-Shopping-1» (ID 24340093418, Standard-Shopping, bisher CHF 10/Tag) wiederverwenden:
1. Budget **CHF 5/Tag** (SETZUNG), höchstens **CHF 70** in 14 Tagen; Max-CPC **CHF 0.30** (SETZUNG; die Oktober-Probe lief mit höchstens 0.50).
2. Produktgruppen → «Alle Produkte» nach **Artikel-ID** unterteilen → die Zeilen aus `dropship/google-ads-0512/artikel_ids.txt` einfügen (87 IDs, Format `shopify_zz_<Produkt>_<Variante>`) → «Alles andere» **ausschliessen**. Beim Einfügen muss jede ID als «gefunden» erscheinen; fehlt eine, über die Ziffern der Produkt-ID suchen (Klickweg wie `WERBETEST-GESCHENKE-VORBEREITUNG-2026-10-13.md` §«Für den Betreiber», Schritt 3).
3. Standort Schweiz (Präsenz), Sprache Deutsch, Final-URL-Suffix `utm_source=google&utm_medium=cpc&utm_campaign=uhren-test`.
4. **Screenshot der Produktgruppen VOR dem Einschalten an die Sitzung** (Lehre 10.10.: ein falscher Baum bewirbt alles).

**Rechnung (Marge GEMESSEN, Klickpreis und Kaufquote SETZUNG/GEMESSEN wie angegeben):** Netto-Marge Median der 24 Produkte CHF 16.62 ÷ Klick CHF 0.30 → Break-even bei **1.8 %** Kaufquote. Der Shop hat 0.9 % (12 Kauf-Sitzungen von 1'328, GEMESSEN); die Gratis-Einträge zeigen 2.5 % bei **n = 40 und 1 Kauf** — das ist keine Messung, sondern ein Hinweis. Bei 0.9 % kostet ein Kauf CHF 33.30 und verliert CHF 16.70; bei 2.5 % kostet er CHF 12 und gewinnt CHF 4.60. **Erwartung ehrlich: Verlust von CHF 20–40 bei Durchschnittsquote, Gewinn nur bei ≥ 2 %.** Die Probe beantwortet genau diese eine Frage zum Preis von höchstens CHF 70.

**Mein Rat:** nur starten, wenn (a) Abschnitt 2 erledigt ist und (b) du CHF 70 als Lernkosten akzeptierst. Die Autopilot-Kampagne (Abschnitt 8) kostet nur bei einem Neukunden und hat ROAS 4.4–5.2; sie hat Vorrang vor Klick-Anzeigen.

## 4. Pyjama-Kampagne («Weihnachtspyjamas | CH | 58 CHF», ID 24403263741)

**Befund (GEMESSEN, Adspirer 05.12., 30 T, 6 Tage Daten):** Kosten CHF 11.87, 24 Klicks, 563 Impressionen, CTR 4.26 %, Klickpreis CHF 0.49, 0 Conversions; Impression-Share 10.2 %, durch Budget verloren 24.2 %; Qualitätsfaktor Ø 5.7; **87.5 % der Kosten** (CHF 10.39) auf BROAD-Keywords. Ausgabe CHF 2.46–2.49 pro Tag → Tagesbudget ≈ CHF 2.50 (das Werkzeug zeigt 0.00, Anzeigefehler, VERMUTUNG). Aufbau: 1 Anzeigengruppe, 33 Keywords (29 BROAD, 4 PHRASE; dazu 4 EXACT), 1 Anzeige mit 6 Überschriften/2 Beschreibungen, Anzeigenstärke **POOR**, keine Erweiterungen, 7 Ausschlusswörter, Suchpartner AN.
**Suchbegriffe (GEMESSEN `analyze_search_terms`, 233 Begriffe, 15 mit Klick):** Treffer auf «c&a weihnachtspyjama», «christmas pyjama» (2 Klicks), «onesie weihnachten familie», «couple pyjama», «pyjama noel famille»; Anzeigen ohne Klick auf Calida, Griswold, Grinch, Globi, Harry Potter, Lidl, Dagsmejan.
**Rechnung:** 30 aktive Produkte, 291 Varianten, CHF 17.90–29.90, Netto-Marge CHF 6.09–8.03, **Median 7.46** (GEMESSEN, Shopify 05.12.). Klick 0.49 ÷ 7.46 = **6.6 %** nötige Kaufquote; der Shop hat 0.9 % → ein Kauf kostet rund CHF 54 und verliert rund CHF 47. Dazu Direktversand aus Asien, 10–20 Werktage: **Kipptag Mi 09.12.** (`ANLASS-HINWEIS-2026-10-13.md`, Weihnachten Do 24.12.); danach kommt jeder Weihnachtsartikel erst nach dem Fest.

**Heute geändert (Abschnitt 10 hat die IDs):** 57 Ausschlusswörter (Abschnitt 5); 5 BROAD-Keywords pausiert («family weihnachts pyjama», «weihnachtspyjama family», «family weihnachtspyjama», «matching weihnachtspyjamas», «weihnachtspyjama familie h&m»); Anzeige neu (Abschnitt 6); Suchpartner aus. **Nicht angefasst:** Budget, Gebot CHF 0.50, Standort Schweiz, Status «läuft».
**Entscheid (SETZUNG):** Am Mi 09.12. pausiere ich die Kampagne mit dem letzten Gratis-Aufruf, wenn du bis dahin nichts anderes sagst; sie spart ab dann CHF 2.50 pro Tag. Willst du sie schon heute aus, sag «pyjama aus». Die vier PHRASE-/EXACT-Keywords («weihnachtspyjama familie», «familien weihnachtspyjama», «weihnachtspyjama pärchen», «weihnachtspyjama partnerlook») bleiben die Kernbegriffe, falls du sie nach dem Fest für ein anderes Set nutzen willst.

## 5. Negativliste (campaign-weit, PHRASE; 57 neue zu den 7 alten)

Sprache/Fremdwörter: christmas, xmas, pajamas, family, couple, couples, matching, famille, noel, noël · Produktart: onesie, jumpsuit, einteiler, pullover, pulli, sweater, jumper, jumpers, socken, outfit, outfits, kleid, festlich, shorts · Marken/Läden: calida, c&a, h&m, zara, primark, lidl, aldi, manor, ochsner, dagsmejan, globi, griswold, harry potter, grinch, disney, hello kitty, snoopy, amazon, ebay, ricardo, temu, shein, aliexpress, zalando · Absicht: diy, anleitung, selber machen, vorlage, pdf, basteln, sprüche, secondhand, second hand. Vorher schon gesperrt: kostenlos, gratis, gebraucht, occasion, selber nähen, schnittmuster, nähanleitung.
**Gegenprobe (Prüfer):** kein Ausschlusswort steckt als ganze Wortfolge in einem der 28 aktiven Keywords — «pyjama» wäre in «weihnachtspyjama» kein Treffer, «familie» in «weihnachtspyjama familie» aber einer (der Selbsttest belegt beides). Pflege: alle 2 Wochen die Suchbegriffe lesen (Ziele → Suchbegriffe) und Fremdes nachtragen.

## 6. Anzeigentexte (RSA der Pyjama-Kampagne, du-Form, ohne «Swiss/Schweizer», Fristen wie im Shop)

**Überschriften (15, je ≤ 30 Zeichen):**
- Weihnachtspyjama für Familien
- Partnerlook-Pyjama für Paare
- Passende Pyjamas für alle
- Familien-Sets ansehen
- Grösse für jede Person wählen
- 30 Tage Rückgaberecht
- Bezahlen mit TWINT & Klarna
- Ehrliche Lieferzeit je Artikel
- Versand in die Schweiz
- Direktversand aus Asien
- Partner-Pyjama Weihnachten
- Familien-Pyjama Weihnachten
- Schlafanzug-Sets für Paare
- Motive für die Festtage
- LuxeStyle – dein Online-Shop

**Beschreibungen (4, je ≤ 90 Zeichen):**
- Wähle für jede Person Ausführung und Grösse einzeln. Sets für Paare und Familien.
- Direktversand aus Asien: meist 10–20 Werktage. Vor Weihnachten nicht garantiert.
- 30 Tage Rückgaberecht. Bezahlen mit TWINT, Karte, PayPal oder Klarna.
- Gratisversand ab CHF 50 nach Rabatt. Die Lieferzeit steht bei jedem Artikel.

Belege: «30 Tage Rückgabe» und «Ehrliche Lieferzeit je Artikel» stehen in der Wissensbasis (`_knowledge_base_fakten.tsv`), Zahlarten in CLAUDE.md (Klarna, TWINT, PayPal, Karten), «10–20 Werktage» ist die Lieferzeit des Tarifs Schweiz, «nach Rabatt» die Fassung der Versandseiten. Die alte Überschrift «LuxeStyle – Schweizer Shop» ist weg. **Nicht angewendet (Gratis-Aufrufe fehlen), freiwillig in der Oberfläche:** Hervorhebungen «30 Tage Rückgaberecht», «TWINT & Klarna», «Versand in die Schweiz», «Grösse je Person wählen» (je ≤ 25 Zeichen). Für Sitelinks fehlen geprüfte Zieladressen.

## 7. Stopp-Regeln

- **Pyjama:** pausieren am Mi 09.12. (Kipptag) oder sofort bei CHF 58 Gesamtausgaben; nach dem Fest nicht ohne neuen Entscheid.
- **Uhren-Test (wenn du ihn startest):** pausieren bei **CHF 30 Ausgaben ohne Warenkorb**, bei **CHF 70 gesamt** oder nach 14 Tagen; kein Nachladen ohne neuen Entscheid (wie der Oktober-Test, `_werbetest_aktiv.json`).
- **Nie am Produkt «reparieren»:** fällt ein Artikel aus dem Kontingent («Over capacity [CH]»), schrumpft die Liste — kein Schreibvorgang, kein Etikett.
- **Notbremse:** Google Ads → Kampagne → «Pausieren», oder sag «ads aus» (die Sitzung pausiert mit einem Aufruf).
- **Messung:** `python3 tools/besucher_quellen.py --json dropship/google-ads-0512/besucher-nachher.json` am 12.12. und 19.12.; Zeile `google / cpc`: Sitzungen, Körbe, Käufe. Ein Kauf über eine Anzeige ist **der** Beleg, nicht der Klickpreis.

## 8. Shop-Autopilot (dein Screenshot vom 05.12.: «Campaign Autopilot»)

Der Autopilot ist **nicht** Google Ads: er schaltet Shop Campaigns (Shop-App), Messaging und, wenn verbunden, Microsoft Advertising — bezahlt wird nur bei einem Neukunden. **GEMESSEN** (`SHOP-APP-KAMPAGNE-2611.md`): 6 Neukunden, CHF 183.50 Umsatz, ROAS 4.4×, ~CHF 5.65 je Neukunde; 3 von 4 früheren Bestellungen waren Uhren.
- Der Stand im Screenshot (CHF 162/Monat, Ziel-ROAS 3×, CAC CHF 12.00, «Volle Autonomie», Sprache Deutsch) ist derselbe wie am 02.12. **Eine Abweichung:** die Zeile **«Alle Regionen»** — am 02.12. war «Schweiz» notiert. Der Shop liefert nur in die Schweiz und nach Liechtenstein; **bitte auf «Schweiz» (und Liechtenstein, wenn wählbar) stellen**. Ob «Alle Regionen» heisst «alle Märkte des Shops» (= CH + LI, harmlos), ist nicht belegt (VERMUTUNG).
- **«0 ausgegeben, 162 verbleibend»** ist normal: Änderungen an den Leitplanken gelten nur für künftige Taktiken (Shopify-Hilfe, 02.12.); neue Reichweite kommt mit neuen Autopilot-Vorschlägen. Mehr Budget hilft nicht: die Reichweite hängt am Kundenerlebnis, es wurden ~13 % von CHF 100 genutzt (GEMESSEN 26.11.).
- **Marge gegen CAC:** Netto-Marge Median CHF 15.70 (Uhren) und CHF 7.46 (Pyjamas). CAC CHF 12 und Ziel-ROAS 3× lassen bei Pyjama-Ware CHF 4.50 Verlust je Neukunde zu; die Break-even-ROAS liegt bei Pyjamas und Kleinkram (Marge 25–30 % vom Preis, GEMESSEN 7.46 von 25.90) bei etwa 3.5–4×, bei Uhren (Marge 40–45 %, SETZUNG nach Median-Preis) bei etwa 2.3×. Du hast 3× am 02.12. bewusst gewählt; die Regel aus dem Gedächtnis bleibt: nach dem 09.12. messen (Task 53), Budget nur anheben bei ROAS ≥ 3.5 und ≥ 50 % verbraucht, zurück auf 4× bei ROAS < 2.6 nach ≥ CHF 60.
- **Microsoft Advertising (grau):** nicht einschalten. Bing brachte 34 Sitzungen in 90 Tagen, 0 Warenkörbe, kein UET-Tag (GEMESSEN Oktober, `MEHR-KAEUFER-2026-10-13.md`).

## 9. Wo «mehr Besucher» sonst herkommt (läuft schon, nichts zu tun ausser den Klicks)

ChatGPT-Antwortseiten (FAQ-Blöcke Runde 5 und 6, Nachmessung 17.12.), Googles Gratis-Einträge über das Schaufenster (PR #3331 wartet auf deinen Merge, danach Nachmessung), Index-Runde 7 (Messung 08.12.) und 84 Kollektionstexte (Messung 19.12.). Das sind die Quellen mit steigender Kurve.

## 10. Rückgängig (alle fünf Änderungen vom 05.12. ~18:30 UTC)

| Änderung | Rückweg |
|---|---|
| 57 Ausschlusswörter (Liste in `google-ads-0512/anzeigentexte.json`) | `remove_negative_keywords` oder in der Oberfläche: Kampagne → Keywords → Negative |
| Keywords pausiert: 562726565268, 574462769515, 820705441853, 946880441896, 2170161611937 (Anzeigengruppe 199943553005) | `bulk_update_keyword_status` auf ENABLED |
| Anzeige 829846730083: 15 Überschriften, 4 Beschreibungen (vorher 6/2, siehe unten) | `update_ad_content` mit den alten Texten unten |
| Kampagne 24403263741: Suchpartner AUS | `update_campaign` `target_search_network=true` |
| Conversion «Kauf» 7840141331: Wert vom Tag, nicht fix 1 USD | `update_conversion_action` `always_use_default_value=true` |

**Alte Anzeige (GEMESSEN `get_campaign_structure` 05.12., vor der Änderung):** Überschriften: «Weihnachtspyjamas für Familien», «Partnerlook für Paare & Kinder», «LuxeStyle – Schweizer Shop», «Passende Grössen auswählen», «TWINT, Karte oder Klarna», «Lieferzeit beim Artikel prüfen». Beschreibungen: «Wählt euren Partnerlook: Ausführung und Grösse für jede Person einzeln bestellen.» und «Lieferung Schweiz meist 10–20 Werktage. Gratisversand ab CHF 50 nach Rabatt.» Ziel-URL unverändert: `https://luxestyle.ch/collections/weihnachtspyjama-familie?utm_source=google&utm_medium=cpc&utm_campaign=weihnachtspyjama_ch_58&utm_content=search_familie_partnerlook`.

Prüfer: `python3 tools/ads_paket_pruefen.py --paket dropship/GOOGLE-ADS-PAKET-0512.md` (Texte gegen dieses Paket und gegen die Wortsperren).
