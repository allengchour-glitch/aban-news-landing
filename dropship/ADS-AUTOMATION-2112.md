# Werbung selbst steuern: Regeln, Budget-Deckel, Schreibwege, Protokoll (ab 21.12.2026)

## 1. Auftrag
Betreiber 21.12.2026 (nach 15:21 UTC), wörtlich: «ads gebe ich dir frei für ganze automation abstellen neu machen etc».
Zugesagt wurde ihm: Kampagnen abstellen, neu aufbauen und umstellen ohne Rückfrage, **im Tagesbudget vom 21.12.**, ohne Guthaben nachzuladen; mehr Budget nur auf sein Wort. Meldung danach in 1–3 Zeilen.

## 2. Feste Grenzen
1. **Budget-Deckel: seit 22.12.2026 CHF 30** (Betreiber, wörtlich: «ads egsl was live gehen bis kein guthaben»; gilt für vorhandenes Guthaben, nicht fürs Nachladen; Google hat kein Kontolimit, darum bleibt dort CHF 5/Tag und das Enddatum). Vorher: höchstens **CHF 10** (Stand 21.12. vor der Pause: Google «Bessere Produkte 1712» CHF 5 + Microsoft-Kopie CHF 5). Neustarts beginnen mit CHF 5/Tag auf Google.
   **Einzelfreigabe 23.12.2026** (Betreiber auf «pausieren oder weiterlaufen?»: «qeiterlaufen»): Meta «LuxeStyle - Autopilot Advantage+ Sales (Shopify Managed)» 120255182798900202 läuft mit CHF 28.12/Tag ZUSÄTZLICH zum Deckel von 30. Nur diese Kampagne, nur bis 28.12; Tabelle `EINZELFREIGABE` in `tools/ads_tagesstand.py`. Kontolimit bei Meta CHF 100.
2. Kein Guthaben nachladen, keine Zahlungsdaten, kein Abo für ein Werkzeug (Betreiber-Entscheid).
3. **Nie beworben:** CH-Lager-Ware (Tags `profil-ch-lager`, `ch-lager`, `fortura`: Plüsch, Bruder-Spielzeug, Kostüme; Betreiber 21.12. «ch lager sind doofe produkten»), Sperrklassen (Klingen, Rauchzubehör, Erotik, Kostüme, Heil- und Messversprechen, Silber über der Obergrenze, Lizenzware) und alles, was nicht im Google-Kanal steht. Durchgesetzt in der Auswahl: `CH_LAGER_TAGS` in `tools/ads_kandidaten.py` (Grund `ch_lager_nicht_bewerben`), Selbsttest täglich als ADS-KANDIDATEN-TEST, am 21.12. gegen 4 Mutanten rot.
4. Zielgebiet nur CH und LI. Deutschland erst, wenn `dropship/tore/de-start.md` erfüllt ist.
5. Jede Änderung: vorher messen, danach über einen ZWEITEN Weg zurücklesen, eine Zeile in §7.
6. **Fremdkonten zählen mit (22.12.):** Die Tageswache liest Zahlungsbelege im Postfach (Schritt 1g im Prompt); Ausgaben aus Konten ohne Konnektor zählen zum Deckel. Bekannt: privates Meta-Konto 203129197, EUR 22 vom 18. bis 22.12.

## 3. Schreibwege (gemessen 21.12.2026 ~15:35 UTC)
| Weg | Stand | Folge |
|---|---|---|
| HYPD | Lesen frei (GAQL, Merchant, Microsoft, Meta). Schreiben = Entwurf → `approve_change_draft` → anwenden. Die Freigabe verlangt das wörtliche Ja des Betreibers zum GEZEIGTEN Entwurf («Never approve on the User's behalf or infer approval from the original request»); ein Einschalten wird einzeln freigegeben. | Die Pauschalfreigabe genügt hier NICHT. Nur mit seinem «ja» zum genauen Entwurf. |
| Adspirer | Google Ads 7198263241 verbunden; Microsoft, Meta, TikTok nicht. Gratis-Tarif 15 Aufrufe je Monat, am 21.12. 15/15 verbraucht, neu ab **04.01.2027**. `search_tools`, `get_tool_schema`, Verbindungs- und Verbrauchsstatus kosten nichts. Sammelwerkzeuge (`bulk_update_campaign_status`) zählen als EIN Aufruf. | Einziger Schreibweg ohne Rückfrage für Google. Nur fürs Schreiben verwenden, lesen über HYPD. |
| Opus Growth | Gesperrt: Testphase abgelaufen, Abo nötig. | Nicht aufrufen. |
| TikTok Ads (direkt) | Lesen und Schreiben möglich (Konto 7691398659300179974). | Frei innerhalb des Deckels. |
| Meta | Lesen über HYPD. Schreiben über HYPD nur mit Ja. | Im Moment kein eigener Schreibweg. |
| Microsoft | Lesen über HYPD. Schreiben über HYPD nur mit Ja; Adspirer ist nicht verbunden. | Im Moment kein eigener Schreibweg. |

Ohne bezahltes Werkzeug bleibt damit: Google-Änderungen ab 04.01. wieder selbst (15 je Monat), davor und für Microsoft/Meta ein «ja» zum fertigen Entwurf.

## 4. Stand am 21.12.2026 (gemessen)
**Google Ads 7198263241** (vor der Pause):
- «Bessere Produkte 1712» 24637553211, Shopping, CHF 5/Tag, eingeschaltet. 17.–21.12.: **CHF 22.85 · 59 Klicks · 5'291 Einblendungen · 0 Käufe**.
  Je Produkt: Fitness-Tracker 6.87 (16 Klicks) · Senioren-Smartwatch 5.34 (13) · Herren-Cargohose 3.74 (10) · Damen-Smartwatch 2.83 (7) · **Plüsch Berner Sennenhund 2.61 (9), CH-Lager** · Katzengeschirr 1.46 (4). Die Auswahl läuft über Artikel-IDs (Gruppe «Auswahl 9», 9 Produkte, Gebote 0.20–0.37).
- «Schmuck 1712» 24648692050 pausiert (CHF 1.78). «Uhren-Test 1205» 24606001564 pausiert (CHF 59.11, 126 Klicks, 0 Käufe). Weihnachtspyjama-Suche und «Sales-Shopping-1» pausiert.
- Summe Google in 14 Tagen rund CHF 86, 0 Käufe. Sitzungen `google / cpc` in 14 Tagen: 97, davon 3 mit Warenkorb, 0 Käufe.

**Microsoft Ads 189309385:** «Bessere Produkte 1712» 572639574 steht auf aktiv mit CHF 5/Tag, liefert aber nichts aus (15.–21.12. keine Zeile im Leistungsbericht). «Uhren CH - Test 1205» 572585615 pausiert (15.–19.12. CHF 7.00, 24 Klicks, 0 Käufe). Übrige pausiert.

**TikTok 7691398659300179974:** «Test 1812 Schmuck-Uhren CH» abgeschaltet. 19.–20.12.: CHF 30.47 · 315 Klicks · 0 Warenkörbe · 0 Käufe.

**Meta act_1009159934884793:** «Uhren-Test Meta 1205» aktiv, aber ohne Anzeige (Identitätsprüfung), keine Ausgaben.

## 5. Entscheid 21.12.2026: Google pausiert bis nach Weihnachten
«Bessere Produkte 1712» pausiert (Adspirer `pause_campaign`, ENABLED → PAUSED, letzter Gratis-Aufruf des Monats). Zurückgelesen über HYPD-GAQL: alle fünf Kampagnen des Kontos stehen auf PAUSED.
Gründe:
1. 59 Klicks ohne Kauf, und die Produktseite verspricht Lieferung erst 7.–21. Januar. Wer bis 24.12. ein Geschenk sucht, kann bei uns nicht kaufen.
2. In der Auswahl stand ein CH-Lager-Plüschtier, das nach dem Wort des Betreibers nicht beworben wird.
3. Das Guthaben ist endlich. Dieselben rund CHF 22 bringen nach Weihnachten mehr (Eigenbedarf, Vorsätze, Geschenkgeld).
Nicht geändert: Microsoft-Kopie (liefert nichts aus, Pause ginge nur mit «ja»), Meta (ohne Anzeige), TikTok (schon aus).

## 6. Neustart nach Weihnachten
- **Wann:** ab 26.12.2026.
- **Aufbau:** EINE Shopping-Kampagne, CHF 5/Tag, Klicks maximieren mit Gebotsdeckel, nur CH.
- **Auswahl neu, ohne CH-Lager:** Kandidaten aus `tools/ads_kandidaten.py` (Marge der schlechtesten Variante, belegte Nachfrage, keine Sperrklasse), dazu Preis höchstens knapp über dem Google-Vergleichspreis und ein Bezug zum Januar (Fitness, Ordnung, Winter). Die drei Produkte mit den meisten Klicks ohne Warenkorb werden nicht blind übernommen.
- **Weg:** am 26.12. liegt ein fertiger Entwurf vor (HYPD). Mit einem «ja» des Betreibers startet er am selben Tag. Ohne Antwort startet die Sitzung am 04.01.2027 selbst über Adspirer.
- **Messfehler beheben (Pflicht vor dem Einschalten):** «Bessere Produkte 1712» und «Schmuck 1712» haben kein Tracking-Template. Ihre Klicks kamen deshalb mit den Feed-Parametern an (`utm_medium=product_sync`, `utm_campaign=sag_organic`) und sahen aus wie Gratis-Klicks: 18.–20.12. 49 solche Sitzungen, alle auf Anzeigenprodukten, 0 Warenkörbe. Vor dem Neustart das Template setzen wie beim Uhren-Test: `{lpurl}&utm_source=google&utm_medium=cpc&utm_campaign=bessere-produkte` (gehört in denselben Entwurf).
- **Was über Google wirklich gekauft wurde (Gratis-Einträge und Suche, 13 Wochen):** Rizinusöl-Wickel (35 Gratis-Klicks, CTR 5,3 %, Käufe über die Suche), Herren-Quarzuhr (#1053), Kinder-Telefonuhr (#1062), eine Bestellung über CHF 79.02 (#1052, Sitzung von Shopify als «bot» markiert), GPS-Haustier-Tracker (4 Klicks, 1 Warenkorb). Bezahlte Google-Sitzungen 23.11.–20.12.: rund 203, 5 Warenkörbe, 0 Käufe bei rund CHF 103. Folge: Auswahl aus den belegten Käufern und ihren nächsten Verwandten bilden, nicht aus «schönen» Produkten. Der Rizinusöl-Wickel ist im heutigen Baum ausgeschlossen (Risiko Heilversprechen), das bleibt so, solange der Titel Körperstellen nennt.
- **Vergleichspreis:** nur 462 von rund 67'000 Angeboten haben bei Google überhaupt einen Vergleichspreis; CJ-Ware liegt dort im Median bei 0,90, Fortura bei 1,48. Der Preis ist damit selten der Engpass; wo es einen Vergleichspreis gibt, muss die Auswahl darunter oder gleich liegen.
- **Menschen-Filter:** `human_or_bot_session = 'human'` versteckt echte Käufe (#1052). Käufe immer über die Bestellungen zählen, nicht über den Sitzungsfilter.
- **Stopp-Regeln wie bisher:** Kampagne CHF 30 neue Kosten ohne Kauf, Produkt CHF 8 ohne Warenkorb (`tools/ads_wache.md`).

## 7. Protokoll
| Zeit UTC | Plattform | Änderung | Weg | Zurückgelesen |
|---|---|---|---|---|
| 21.12. ~15:35 | Google | «Bessere Produkte 1712» 24637553211 ENABLED → PAUSED | Adspirer `pause_campaign` | HYPD-GAQL: 5 von 5 Kampagnen PAUSED |
| 22.12. ~00:15 | TikTok | «Test 2612 Katzen CH Warenkorb» 1885232872190977 AUSGESCHALTET angelegt (Gruppe 1885232981420242, 3 Anzeigen, UTM tiktok/paid/test-2612), Empfehlung: nicht einschalten (`TIKTOK-ADS-2212.md`) | TikTok direkt | Kampagne, Gruppe, Anzeigen DISABLE |
| 22.12. ~00:46 | Google | Neustart 26.12. als Entwurf (`ADS-NEUSTART-2612.md`), nichts angewendet | HYPD-Entwurf | 5 von 5 Kampagnen PAUSED |
| 22.12. 08:00 | Google | Neustart angewendet: 19 Varianten, Vorlage + Ende 04.01., 52 Ausschlüsse, Sa/So/Mo; danach PAUSED → ENABLED | HYPD, Ja des Betreibers «ads egsl was live gehen bis kein guthaben» | GAQL: ELIGIBLE, 19 Artikel, «Alles andere» ausgeschlossen, übrige 4 Kampagnen pausiert |
| 22.12. 08:02 | TikTok | «Test 2612 Katzen CH Warenkorb» 1885232872190977 samt Gruppe und 3 Anzeigen ENABLE; läuft 27.12., höchstens CHF 19.53 | TikTok direkt | Kampagne ENABLE, Gruppe NOT_START |

## 8. Tägliche Werbe-Wache bis zum Neustart
Einmal täglich lesen (nur HYPD und TikTok direkt, kein Schreibaufruf): Google alle Kampagnen pausiert? Microsoft 572639574 weiter ohne Einblendungen? TikTok und Meta ohne Ausgaben? Bei Abweichung: Entwurf zur Pause und EINE Zeile an den Betreiber.
Ab 22.12.2026 läuft diese Wache nach §10 (Text der Routine: `dropship/ads_tageswache_prompt.txt`): dieselben Grenzen, dazu Ledger `dropship/_ads_tagesstand.tsv` und die Ampelzeile «ADS:» im stündlichen Keepalive.

## 9. Konnektor-Matrix (gemessen 21.12.2026, 16:47–17:50 UTC, nur Lesen)
Die Konnektoren gibt es nur in der Sitzung. Keepalive und Repo-Skripte können sie nicht aufrufen, darum: die Sitzung liest (§10), `tools/ads_tagesstand.py` prüft und speichert, der Keepalive zeigt EINE Zeile.

| Konto | Lesen (frei) | Schreiben | Grenzen, Kosten |
|---|---|---|---|
| **Google Ads 7198263241** (CHF, Europe/Zurich) | HYPD `google_ads_run_gaql` (Geld in CHF, Felder `campaign__id`, `metrics__cost`); `google_ads_list_changes` nur mit `draftStatus` + `limit` | (a) Adspirer `google_ads_write` (Pause = 1 Aufruf, eigene Bestätigung im Werkzeug, ohne Betreiber); (b) HYPD-Entwurf → `approve_change_draft` nur mit seinem wörtlichen «ja» → `apply_change_draft` | Adspirer 15/15 verbraucht, neu ab **04.01.2027** (gemessen 17:36 UTC); HYPD-Entwürfe verfallen nach 24 h; Einschalten braucht einen eigenen Entwurf |
| **Adspirer** (3 Konnektoren: Ads Performance, Search Ads, Marketing Analytics) | `get_usage_status`, `get_connections_status`, `search_tools`, `get_tool_schema` kosten nichts | siehe Google | ein gemeinsames Kontingent (alle drei 15/15, Ende 2027-01-04); nur Google verbunden (9076249080 nicht aktiviert); nie zum Lesen verwenden |
| **Microsoft Ads 189309385** (Nr. G107RP8C, Active, CHF, Zeitzone Pacific) | HYPD `microsoft_ads_list_campaigns`, `microsoft_ads_get_campaign_performance` (Werte als Text; Kampagne ohne Auslieferung hat KEINE Zeile), `microsoft_ads_list_changes` (mit `accountHistoryDays` auch Änderungen ausserhalb HYPD) | nur HYPD-Entwurf mit «ja»; Adspirer nicht verbunden | **Google-Import** im Konto spiegelt Google ungefragt (Werkzeug «Import», täglich 01:29 Pacific = 09:29 UTC, am 17./18.12. auch 15:29 Pacific): legte am 17.12. beide 1712-Kampagnen an, zog das Budget von «Uhren-Test 1205» 5 → 10 → 20, pausierte am 21.12. «Schmuck 1712». Die Kopien haben keine Tracking-Vorlage. |
| **Meta act_1009159934884793** (CHF) | HYPD `meta_get_campaigns`, `meta_get_adsets`, `meta_insights` (leere Liste mit `emptyReason` = nichts ausgeliefert), `meta_list_changes`; Aufrufe nacheinander | HYPD-Entwurf mit «ja» — Meta lehnt aber jede Anzeigen-Anlage ab (Subcode 3858385 «Konto authentifizieren», 6 Versuche 17./18.12.) | Sperre per Lesen unsichtbar (account_status 1). Higgsfield `meta_ads_*` nicht verbunden, Opus Growth gesperrt (Späher). «Uhren-Test Meta 1205» steht auf ACTIVE, Gruppe «Neukunden CH 25-60» Gesamtbudget CHF 100, Ende 16.12. vorbei |
| **TikTok 7691398659300179974** (BC 7691398566996197382, CHF, Europe/Zurich) | `TikTok_Ads` `campaign_get`, `adgroup_get`, `report_integrated_get`, `advertiser_balance_get` | direkt (`campaign_status_update`), ohne Freigabeschritt | Guthaben **CHF 19.53**; Tagesbudget je Anzeigengruppe mindestens ≈ CHF 20 (TikTok-Hilfe: über USD 20) → passt nicht unter den Deckel; Pixel DCIL81RC77U2O33E011G (Shopify, aktiv). `TikTok_for_Business` = derselbe Advertiser, kein Mehrwert; HYPD-TikTok nicht verbunden |
| **Instagram-Boost** (in der App) | in keinem Konnektor sichtbar | — | nur über Betreiber-Meldung (Ledger-Plattform `instagram_app` mit Enddatum) |
| **Shopify «Shop Campaigns»** (Campaign Autopilot, Abrechnung je Neukunde) | in keinem Konnektor sichtbar; Stolperdraht = ShopifyQL-Sitzungen mit `utm_source` shop_campaigns (Prüfer 21.12.: 6 Sitzungen 09.–17.12., 0 Warenkörbe) | nur im Shopify Admin (Betreiber) | nur über Betreiber-Meldung (Ledger-Plattform `shop_campaigns`, AKTIV/PAUSIERT/BEENDET, Tagesobergrenze als `tagesbudget_chf`, ohne Enddatum: zählt zum Deckel, bis PAUSIERT/BEENDET gemeldet ist) |
| **Shopify** (Wahrheit für Besuche, Körbe, Käufe) | ShopifyQL `FROM sessions … GROUP BY day, utm_source, utm_medium, utm_campaign` OHNE Menschen-Filter; Käufe über Bestellungen (`customerJourneySummary`) | — | `human_or_bot_session = 'human'` versteckt echte Käufe; jede gefilterte Zahl mit Unsinn-Filter gegenprüfen |

Selbständigkeit: TikTok allein (sinnvoll nur zum Pausieren); Google bis 04.01. nur mit seinem «ja», danach 15 Aufrufe je Monat allein; Microsoft nur mit «ja» oder über den Import-Spiegel; Meta gar nicht, bis er authentifiziert hat.

Lage 05.–21.12. (gemessen, Plattform + Shopify): Google CHF 94.18 · 211 Klicks · 17'860 Einblendungen · 0 Conversions (alle 5 Kampagnen pausiert); Microsoft CHF 10.52 · 35 Klicks · 2'084 Einblendungen (nur «Uhren CH - Test 1205»; die Kopie 572639574 steht seit 17.12. auf Active mit CHF 5 und hat keine einzige Einblendung); TikTok CHF 30.47 · 315 Klicks · 88'583 Einblendungen (19./20.12.); Meta CHF 0. Zusammen **CHF 135.17 · 561 Klicks · 4 Warenkörbe · 0 Käufe**. Shopify je UTM: google/cpc/uhren-test 101 Sitzungen, 3 Körbe; google/cpc/weihnachtspyjama_ch_58 14, 1; bing/cpc/ms-uhren-1205 44, 0; tiktok/paid/test-1812 391, 0; instagram/paid/boost-schmuck-1712 48, 0 (nur 18.12.); facebook/paid 3, 0; Unsinn-Filter 0. Bestellungen seit 05.12.: 14 (#1055–#1068), keine mit bezahlter UTM.

## 10. Tagesablauf der Sitzung («Werbe-Wache täglich»)
### 10.1 Wann, womit
Täglich nach **09:45 UTC** (Microsoft-Import 09:29 UTC; der Pacific-Tag von Microsoft ist um 08:00 UTC fertig). Der vollständige Text der Routine mit allen Aufrufen und Parametern steht in `dropship/ads_tageswache_prompt.txt` (lesen → eintragen → Regeln → melden → nächster Lauf). Kosten: nur freie Leseaufrufe; Adspirer nur zum Schreiben.

### 10.2 Lesen je Plattform (Kurzfassung, genaue Parameter im Routinetext)
- Google: `google_ads_run_gaql` Struktur (`campaign.status != 'REMOVED'`) + Leistung (`segments.date BETWEEN gestern AND heute`) + `google_ads_list_changes {draftStatus "validated", limit 5}`.
- Microsoft: `microsoft_ads_list_campaigns` + `microsoft_ads_get_campaign_performance {aggregation "Daily"}`.
- Meta: `meta_get_campaigns` + `meta_get_adsets` + `meta_insights {level "campaign", timeIncrement 1}`.
- TikTok: `campaign_get` + `adgroup_get` + `report_integrated_get` (Kampagne × Tag, `campaign_status` STATUS_ALL) + `advertiser_balance_get`.
- Shopify: ShopifyQL Körbe je Tag und UTM (+ Unsinn-Filter), Bestellungen mit Herkunft.
- Fällt eine Plattform aus, fehlt sie im Stoss (keine erfundenen Nullen); nach 36 h meldet die Ampel sie als alt.

### 10.3 Eingabe für `python3 tools/ads_tagesstand.py --eintragen DATEI.json`
Je Plattform/Kampagne/Tag EINE Zeile; für JEDE nicht gelöschte Kampagne eine Zeile für gestern und eine für heute (fehlt sie im Leistungsbericht: 0 — die Plattformen lassen Nulltage weg). Ein Stoss ist je Plattform vollständig: fehlt eine Kampagne des letzten Stands, lehnt das Werkzeug den ganzen Stoss ab (gelöschte einmal mit REMOVED/DELETED/DELETE eintragen). Schlüssel (datum, plattform, kampagne_id): derselbe Stoss zweimal ändert nichts.
Die HEUTE-Zeile ist ein **Teiltag**: als ganzer Tag gilt eine Zeile erst, wenn sie nach dem Tagesende des Kontos gelesen wurde (Google, TikTok, Meta ab Mitternacht UTC des Folgetags, Microsoft ab 08:00 UTC). Darum GESTERN in jedem Lauf mitlesen; fehlt das, meldet die Ampel «gestern (TT.MM.) nur als Teiltag gelesen», ein Teiltag im Lauf einer eingeschalteten Kampagne erscheint als «Tageszeilen fehlen: … (Teiltag)» (Prüfer-Befund 21.12.: sonst galt die 17:37-Zeile am Folgetag still als ganzer Tag).
Hand-Plattformen (nur Betreiber-Meldung, die jüngste Meldung gilt): `instagram_app` (Boost, Enddatum Pflicht) und `shop_campaigns` (Shopify «Shop Campaigns», ohne Enddatum), Status AKTIV/PAUSIERT/BEENDET.

| Feld | Google | Microsoft | Meta | TikTok |
|---|---|---|---|---|
| datum | `segments.date` (Zürich) | `TimePeriod` (Pacific) | Tag der Insights-Zeile | `stat_time_day` (Zürich) |
| status (roh) | `campaign.status` ENABLED/PAUSED/REMOVED | `Status` Active/Paused/BudgetPaused/Deleted | `status` (nicht effective_status) | `operation_status` der Kampagne ENABLE/DISABLE |
| tagesbudget_chf | `campaign_budget__amount` | `DailyBudget` | `daily_budget` der Kampagne; sonst Summe `daily_budget` der ACTIVE-Gruppen; nur Gesamtbudget → `null` | Kampagnenbudget bei BUDGET_MODE_DAY, sonst Summe der ENABLE-Gruppen mit BUDGET_MODE_DAY; Gesamtbudget → `null` |
| ende | `campaign__end_date_time` (ohne Zone) | leer (HYPD liefert keines) | `stop_time` (mit Zone) | spätestes `schedule_end_time` der ENABLE-Gruppen; leer, wenn eine ohne Ende ist |
| kosten_chf / klicks / impressionen | `metrics__cost` / `clicks` / `impressions` | `Spend` / `Clicks` / `Impressions` | `spend` / `clicks` / `impressions` | `spend` / `clicks` / `impressions` |
| conversions | `metrics__conversions` | `Conversions` | Käufe aus `key_results` (sonst 0) | `complete_payment` (NICHT `conversion`) |
| waehrung | `customer.currency_code` (CHF) | CHF (Konto, gemessen 07.12.) | Kontowährung (CHF) | `currency` aus dem Guthaben (CHF) |

Dazu frei: `warenkoerbe` (Shopify `sessions_with_cart_additions` der UTM der Kampagne an diesem Tag), `kaeufe` (Bestellungen, deren erster oder letzter Besuch die UTM trägt); beide `null`, wenn die Kampagne keine eigene UTM hat oder zwei Kampagnen sich eine teilen. `null` heisst «nicht messbar», nie 0. `quelle_konnektor` nennt die Werkzeuge. `gelesen_utc` einmal oben (ISO mit Z).

```json
{"gelesen_utc": "2026-12-22T09:50:00Z", "zeilen": [
 {"datum": "2026-12-21", "plattform": "google", "kampagne_id": "24637553211", "kampagne": "Bessere Produkte 1712", "status": "PAUSED", "tagesbudget_chf": 5,
  "kosten_chf": 2.85, "klicks": 10, "impressionen": 619, "conversions": 0, "waehrung": "CHF", "quelle_konnektor": "HYPD google_ads_run_gaql + ShopifyQL", "warenkoerbe": null, "kaeufe": null},
 {"datum": "2026-12-21", "plattform": "tiktok", "kampagne_id": "1884929311152193", "kampagne": "Test 1812 Schmuck-Uhren CH", "status": "DISABLE", "tagesbudget_chf": 20,
  "kosten_chf": 0, "klicks": 0, "impressionen": 0, "conversions": 0, "waehrung": "CHF", "quelle_konnektor": "TikTok_Ads report_integrated_get + ShopifyQL",
  "warenkoerbe": 0, "kaeufe": 0, "ende": "2026-12-20 16:55:29"}]}
```
Abgelehnt (Exit 2, nichts geschrieben) werden u. a.: Rohformat eines Konnektors (`campaign__id`, `metrics__cost`), fehlende Pflichtzahl, Prozent-/Tausenderzeichen, Mikros statt Franken (> 10'000), unbekannter Status, Datum nach dem Lesen, Lesestempel in der Zukunft, eine still verschwundene Kampagne, ein Stoss älter als der Stand im Ledger.

### 10.4 UTM je Kampagne (für Körbe und Käufe)
| Kampagne | utm_source/medium/campaign |
|---|---|
| Google 24606001564 «Uhren-Test 1205» | google/cpc/uhren-test (Tracking-Vorlage) |
| Google 24403263741 «Weihnachtspyjamas» | google/cpc/weihnachtspyjama_ch_58 (Anzeigen-URL) |
| Google 24340093418 «Sales-Shopping-1» | google/cpc/sirene-test (final_url_suffix) |
| Google 24637553211 «Bessere Produkte 1712», 24648692050 «Schmuck 1712» | keine — Klicks landen als google/product_sync/sag_organic, nicht trennbar → `null` (vor jedem Einschalten Vorlage setzen, §11.1) |
| Microsoft 572585615 «Uhren CH - Test 1205» | bing/cpc/ms-uhren-1205 |
| Microsoft 572418004 «Uhren-Test 1205» | bing/cpc/uhren-test (Tracking-Vorlage) |
| Microsoft 571810575 «Sales-Shopping-1» | bing/cpc/sirene-test |
| Microsoft 572639574, 572639575, 571875521 | keine → `null` |
| Meta 120254915757330202 «Uhren-Test Meta 1205» | facebook/paid/meta-test-1205 |
| Meta 120255113765430202 + 120255113759740202 «Schmuck Meta 1712 (B)» | facebook/paid/meta-schmuck-1712 — geteilt → `null` |
| TikTok 1884929311152193 «Test 1812» | tiktok/paid/test-1812 |
| Instagram-Boost (App) | instagram/paid/boost-schmuck-1712 |
Neue Kampagne: UTM aus Tracking-Vorlage, final_url_suffix oder Anzeigen-URL ablesen und hier nachtragen.

### 10.5 Ledger, Ampel, Prüfungen
- `tools/ads_tagesstand.py` (21.12.2026): `--eintragen` (prüft, schreibt idempotent `dropship/_ads_tagesstand.tsv`, schreibt bei Ablehnung nichts), `--zeile`, `--bericht`, `--selbsttest` (200 Prüfungen, Befehle an einer Kopie an anderem Pfad, kein Netz, dazu die Verdrahtung im Keepalive), `--mutation` (113 von 113 Mutanten erkannt, je Schutzbedingung einer; früher Abbruch je Mutant, ≈ 30 s Rechenzeit statt ≈ 65 s). Das Werkzeug ruft nie eine Plattform auf.
- Nachbesserung 21.12.2026 abends (Prüfer-Befunde): Teiltag-Regel (oben §10.3); Plattform `shop_campaigns`; doppelte Schlüssel aus der Schwanz-Union nach einem Container-Rewind (`automation/repo_vorspulen.sh`) → die jüngere Lesung gilt, gleiche Lesung mit anderem Wert = unklar, `--eintragen` schreibt das Ledger sauber zurück; `--bericht`/`--eintragen` mit unbrauchbarer `ADS_TAGESSTAND_JETZT` → Exit 2 statt Traceback; Tests für Microsoft «Suspended», Meta «WITH_ISSUES», TikTok «FROZEN», jüngste Meldung einer App-Bewerbung, «gestern» an der ältesten Plattform, Ledger ohne Zone/ID/Status, NaN im JSON, Absturzschutz von `--zeile` (die 11 Überlebenden der Prüfer-Probe: jetzt 15 von 15 erkannt). Keepalive: leere Ausgabe = «⚠️ ADS: unklar» (wie GROQ/PUSH-KANAL).
- Ampel im stündlichen Keepalive (`automation/engine_keepalive.sh`): `ADS: eingeschaltet CHF x/Tag (Deckel 10) · gestern (TT.MM.) CHF y, k Klicks, c Käufe · Stand JJJJ-MM-TT`; `⚠️ ADS:` bei Summe eingeschalteter Tagesbudgets > 10, eingeschaltet ohne Tagesbudget (null oder 0), Fremdwährung, ≥ CHF 15 Kosten seit dem letzten Warenkorb/Kauf (ab dem letzten Einschalten gezählt), Stand einer Plattform > 36 h, fehlender Plattform, gestern nicht gemessen oder nur als Teiltag gelesen, Tageslücke (auch Teiltag im Lauf); `⚠️ ADS: unklar (…)` ohne Ledger, bei leerem oder nicht lesbarem Ledger und unbekanntem Status — nie eine stille Entwarnung. Käufe in der Zeile = Shopify-Feld, wo geliefert, sonst Conversions der Plattform.
- `--bericht` nennt zusätzlich LEERLAUF (eingeschaltet, ≥ 3 Tageszeilen ohne Einblendung), LATENT (pausiert mit mehr als CHF 5/Tag), ABGELAUFEN (Status an, Enddatum vorbei).
- Täglich in `tools/taegliche_pruefungen.py`: ADS-TAGESSTAND-TEST und ADS-TAGESSTAND-MUTATION (⚠️ Prüfer 21.12.: der Tageslauf bricht nach ~30 Prüfungen am 900-s-Deckel ab und erreicht die Einträge auf Platz 87/88 nicht — Platz und Deckel regelt die Spur «Tagesprüfungen»).

### 10.6 Erster Stand (21.12.2026, gelesen 17:37 UTC)
69 Zeilen: gelieferte Tageszeilen 05.–21.12., je Kampagne 20. und 21.12., die eingeschaltete Microsoft-Kopie lückenlos ab 17.12. Gegenprobe: Summen = Lage oben (Google 94.18/211/17'860, Microsoft 10.52/35/2'084, TikTok 30.47/315/88'583, Meta 0), 4 Warenkörbe, Unsinn-Filter 0.
Zeile: `ADS: eingeschaltet CHF 5.00/Tag (Deckel 10) · gestern (20.12.) CHF 19.57, 124 Klicks, 0 Käufe · Stand 2026-12-21`. Hinweise: LEERLAUF Microsoft 572639574 (5 Tage ohne Einblendung), ABGELAUFEN Meta 120254915757330202, LATENT Google 24606001564 (20) und 24340093418 (10), Microsoft 572418004 (20), 571810575 (10), 572585615 (7), TikTok 1884929311152193 (20).

## 11. Regeln ab 26.12.2026
### 11.1 Grenzen
1. Deckel CHF 10 = Summe der Tagesbudgets aller eingeschalteten Kampagnen inkl. Microsoft-Spiegel und gemeldeter App-Boosts (das Ledger zählt, die Ampel meldet ab CHF 10.01).
2. Nie einschalten: «Uhren-Test 1205» (Google 24606001564 CHF 20, Microsoft 572418004 CHF 20), «Sales-Shopping-1» (CHF 10 auf beiden), TikTok (Mindestbudget ≈ CHF 20 > Deckel) — ausser er sagt es ausdrücklich.
3. Vor jedem Einschalten: Tracking-Vorlage gesetzt (`{lpurl}&utm_source=google&utm_medium=cpc&utm_campaign=bessere-produkte`), Auswahl ohne CH-Lager und Sperrklassen, Enddatum oder Budget so, dass der Deckel hält.
4. Der Microsoft-Import kopiert jedes Einschalten und jede Budgetänderung von Google binnen 24 h, ohne UTM. Darum vor dem Neustart den Import-Zeitplan löschen lassen (Betreiber, nach dem Lauf vom 22.12. 09:29 UTC) — oder die Kopie zum Deckel zählen (Google 5 + Kopie 5 = 10, voll).

### 11.2 Handlungsmatrix (was die Sitzung selbst tut)
| Plattform | bei ⚠️ (Deckel, CHF 15 ohne Korb/Kauf, ohne Budget, CH-Lager/Sperrklasse) | Einschalten, Budget, Auswahl |
|---|---|---|
| TikTok | sofort selbst pausieren (`campaign_status_update` DISABLE), zurücklesen, §7 | nie, solange der Deckel CHF 10 gilt |
| Google | Pause über Adspirer, solange Rest ≥ 1 (5 der 15 Monatsaufrufe bleiben Notreserve für Pausen, nie zum Lesen); sonst HYPD-Entwurf + EINE Zeile an ihn | nur als HYPD-Entwurf am Morgen + EINE Zeile; erst nach seinem «ja» anwenden |
| Microsoft | nichts selbst; der Import spiegelt Google binnen 24 h; danach noch falsch → HYPD-Entwurf + Zeile | nie selbst |
| Meta | kein Schreibversuch, bis er «meta ok» meldet | nie selbst |
Jede Änderung: vorher messen, über einen zweiten Weg zurücklesen, Zeile in §7, neuer Stoss ins Ledger.
Stopp-Regeln zusammen: Kampagne ≥ CHF 15 seit dem letzten Warenkorb/Kauf → pausieren (Ampel); Kampagne CHF 30 neue Kosten ohne Kauf → pausieren; Produkt CHF 8 ohne Warenkorb → aus der Auswahl (je Produkt-ID über alle Varianten summieren, GAQL `shopping_performance_view` mit `segments.product_item_id`). `automation/ads_wache_auswerten.py` rechnet diese Google-Regeln (behoben 21.12.2026 abends, vorher blind für HYPD: ENABLED mit CHF 31 → «✅ … CHF 0.00»): `--abfragen` druckt die GAQL mit endlichem Zeitraum (HYPD lehnt `segments.date >= …` ab, gemessen), die HYPD-Antworten gehen UNVERÄNDERT hinein, die Produktregel summiert je Produkt-ID über alle Varianten und Titel-Zeilen; abgelehnt/abgeschnitten/Pflichtfeld fehlt = «unklar». Ablauf `tools/ads_wache.md`. Probelauf mit den echten Antworten 17.–21.12.: ✅ (beide pausiert, CHF 24.63, 64 Klicks; teuerstes Produkt Fitness-Tracker CHF 6.87 über 3 Varianten); Kauf-Tag zuletzt 16.12. 19:56 UTC — vor dem Einschalten am 26.12. muss ein frischer Aufruf da sein, sonst meldet die Wache «> 72 h».

### 11.3 Neustart ab 26.12.
- Bestehende Google-Kampagne «Bessere Produkte 1712» 24637553211 wiederverwenden (nicht neu bauen), CHF 5/Tag.
- EIN HYPD-Paket mit Produktbaum aus `tools/ads_kandidaten.py` (belegte Käufer und ihre nächsten Verwandten, kein CH-Lager, keine Sperrklasse) und der Tracking-Vorlage aus §11.1; danach der eigene Einschalt-Entwurf. Zweimal «ja» am selben Tag (Entwürfe verfallen nach 24 h).
- Offener Entwurf ns7dwfschmra7zryzb3gefz3d98mhbsb (21.12. 07:23 UTC, 61 Änderungen: 21 CH-Lager-Artikel, 4 Plüsch, 17 BRUDER) widerspricht §2.3 → nicht freigeben; verfällt am 22.12. 07:23 UTC.
- Eine zweite CHF 5 erst nach dem ersten Kauf aus google/cpc.

### 11.4 Ehrliche Erwartung
CHF 5/Tag bei CHF 0.39–0.45 je Klick (Bessere Produkte 22.85/59, Google gesamt 94.18/211) = rund 11–13 Klicks/Tag. Käufe je Klick: bezahlt bisher 0 aus 561 (95-%-Obergrenze 0.53 %), Google 0 aus 211 (Obergrenze 1.4 %); der ganze Shop 0.12 % (30 T mit Menschen-Filter: 11'233 Sitzungen, 69 mit Warenkorb, 14 mit Kauf); ChatGPT-Besuche 0.95 % (4 aus 422, Späher). Ein Kauf kostet damit bei 0.95 % rund CHF 41–47, bei 0.53 % CHF 73–84, bei 0.12 % CHF 320–370 Werbung — gegen CHF 12–17 Marge. Der Neustart ist ein Messversuch mit harten Stopp-Regeln, kein Gewinnbringer.

### 11.5 Geschenkkarten-Suchkampagne 22.–24.12.: **Nein**
- Nachfrage (Späher 21.12., HYPD `research_get_search_volume` = Google Keyword Planner, Schweiz/Deutsch, Dezember 2025; nicht nachgemessen, kostet Recherche-Credits): «geschenkgutschein» 2'400 · «geschenkkarte» 2'400 · «last minute geschenk» 2'400 · «last minute weihnachtsgeschenke» 720 · «gutschein zum ausdrucken» 720 · «gutschein per e-mail/mail» 0–10; 25 Begriffe zusammen 12'970. Wettbewerb 94–100 von 100; Gebot oben auf der Seite CHF 0.53–1.98 (tief) bis 2.08–6.40 (hoch). Gesucht werden vor allem Gutscheine bekannter Marken.
- Shop (gemessen 17:45 UTC): noch nie eine Geschenkkarte ausgegeben (`giftCardsCount` 0 bei 66 Bestellungen 2026).
- Rechnung: 3 Tage × CHF 5 = CHF 15; bei CHF 1–3 je Klick 5–15 Klicks. Bei 0.12–1.4 % Kaufquote (Shop gesamt bis Obergrenze Google bezahlt) 0.01–0.2 erwartete Käufe; mit 81–99 % Wahrscheinlichkeit kein einziger Verkauf. Dazu zwei «ja» (Aufbau, Einschalten) und die Anzeigenprüfung (meist innerhalb eines Werktags): höchstens 1–2 Tage Laufzeit.
- Stattdessen laufen seit 21.12. die Gratis-Hebel: Geschenkkarten-Absatz vorn in 6 Kollektionen (DE + FR), Karte auf Platz 1 in «weihnachten-2026» und «uhren-auswahl» (`dropship/MEHR-VERKAEUFE-2112.md`).

## 12. Nachbesserung der Google-Wache (21.12.2026 spät, zweiter Prüfer-Befund)
- **Stille Entwarnung behoben:** fehlte «produkte» oder «suchbegriffe» in der Eingabe (oder hiess der Schlüssel «produkt»), meldete `automation/ads_wache_auswerten.py` bei laufender Kampagne «ADS: ✅», die Produktregel lief gar nicht. Jetzt «unklar» (Exit 2), sobald eine Kampagne läuft oder Kosten hat; unbekannte Schlüssel ebenfalls. `--abfragen` druckt je Abfrage den Schlüssel der Eingabedatei mit.
- **Keine festen Kampagnen-IDs mehr:** die drei Abfragen lesen alle Kampagnen des Kontos (gemessen 21.12. ~22:50 UTC über HYPD, nur Lesen: 6 Kampagnen, alle ruhend; «Uhren-Test 1205» mit CHF 13.60 seit 17.12. stand mit dem alten Filter in keiner Antwort). Eine am 26.12. neu angelegte Kampagne ist ohne Nachtragen dabei; nach dem Neustart bleibt nur `start` zu setzen. Zeilen aus einer Kampagne, die in der Kampagnenantwort fehlt → «unklar».
- **Kauf-Aktion nach ID:** es gilt die Zeile mit `kauf_aktion` 7840141331 aus der Konfig, nicht die erste Zeile.
- **Prüfstand:** 88 Prüfungen (vorher 56), 36 Schalter-Mutanten (vorher 27) und 38 Text-Mutanten aus `automation/ads_wache_mutanten.json`, die den Rechenteil im Speicher ändern; die 11 Mutanten des Prüfers, die überlebt hatten, werden jetzt erkannt.

Quellen (abgerufen 21.12.2026): HYPD-Hilfe Credits https://feedback.hypd.ai/en/help/articles/2598049-marketing-intelligence-usage-and-credits · HYPD-Tarife https://feedback.hypd.ai/en/help/articles/3876895-hypd-plans-and-pricing-overview · Adspirer-Preise https://www.adspirer.com/docs/knowledge-base/pricing · TikTok-Budgets https://ads.tiktok.com/help/article/budget?lang=en · Google-Anzeigenprüfung https://support.google.com/google-ads/answer/1722120
