# Werbe-Tests 05.12.2026 abends — «uhr ja» · «100 fr ausgeben für meta» · «habe 100 microsoft ads einbezahlt mache was»

Entscheide des Betreibers (wörtlich, 05.12. ~20:00 UTC, Sitzung «Luxestyle status»): `1 anleitung und link` · `uhr ja` · `1 erledigt` · `printerest sachen auch in unser shop` · `100 fr ausgeben für meta` · `habe 100 microsoft ads einbezahlt mache was`.
Zahlen tragen **GEMESSEN** (mit Quelle), **QUELLE** oder **SETZUNG**. Vorarbeit und Rechnung: `GOOGLE-ADS-PAKET-0512.md`, `META-VS-GOOGLE-0512.md`.

## 0. Einordnung in drei Sätzen (ehrlich, einmal)

Meine Rechnung vom 05.12. sagt für alle drei Tests **Verlust** voraus: Netto-Marge der Uhren Median CHF 15.70–16.62, Klick CHF 0.30–0.52, Shop-Kaufquote 0.9 % (12 Kauf-Sitzungen von 1'328, GEMESSEN) — Break-even erst ab 1.8–3 % Kaufquote. Die Tests laufen trotzdem, weil du entschieden hast; sie sind darum als **Lernkosten mit hartem Deckel** gebaut (zusammen höchstens CHF 270), und alle drei bewerben **dieselben Uhren** auf **dieselben Seiten**, damit die Kanäle vergleichbar sind. **Weihnachten:** Direktversand aus Asien braucht 10–20 Werktage, ab etwa 09.12. kommt keine Bestellung mehr bis zum 24.12. an — die Anzeigen versprechen darum keine Lieferung vor dem Fest; gemessen wird der Normalfall «für sich selbst / zu Neujahr».

## 1. Was ich von dir brauche (3 Taps, je ~1 Minute)

Mein Google-Konnektor (Adspirer) kennt nur Google Ads, und dort sind 14 von 15 Gratis-Aufrufen verbraucht (GEMESSEN 05.12.). An Meta und Microsoft komme ich nur über eine Verbindung, die **du** freigibst (Opus Growth, bei dem die Search Console schon hängt):

**Die Links wechseln bei jedem Abruf der Sitzung** (`get_connection_status` gibt jedes Mal neue aus; GEMESSEN 05.12. abends, drei Abrufe, drei verschiedene Sätze). Gilt ein Link nicht mehr: «neuer Link» an die Sitzung. Stand 05.12. abends (~20:30 UTC) (Higgsfield-Meta ebenfalls nicht verbunden, gemessen `meta_connection` = «none»; Opus deckt alle drei Plattformen mit einem Anbieter ab, darum keine zweite Verbindung):

| Zweck | Link | Danach darf ich |
|---|---|---|
| Meta | https://googleads.opus-growth.com/c/yD8eZ04nSO | Kampagne, Anzeigengruppen, Anzeigen anlegen (immer pausiert) und nach Prüfung einschalten |
| Microsoft Ads | https://googleads.opus-growth.com/c/PEPkhaqZMG | dasselbe für Bing |
| Google Ads (optional, spart dir Klicks) | https://googleads.opus-growth.com/c/sMIGyfPZ2U | Klick 1 selbst erledigen, den Uhren-Test mit allen 87 IDs anlegen und zurücklesen, am Mi 09.12. die Pyjama-Kampagne pausieren (ohne den letzten Adspirer-Aufruf) |
| GA4 (Task T3) | https://googleads.opus-growth.com/c/EeGMoUg25M | Messung der Besucher nach Quelle ergänzen (siehe `GA4-VERBINDEN-0512.md`) |

Der Dienst legt Kampagnen, Anzeigengruppen und Anzeigen **immer pausiert** an («Opus Growth always creates this not serving»); eingeschaltet wird nur nach Rücklesen und innerhalb der Deckel unten. Danach schreibst du «verbunden».

## 2. Klick 1 — YouTube-Aktionen in Google Ads auf «sekundär» (Anleitung und Link)

**Warum:** Google zählt heute auch «YouTube channel subscriptions» und «YouTube follow-on views» (je 1 CHF) als Conversions; die Gebote würden auf diese wertlosen Aktionen optimieren statt auf Käufe (Paket §2, GEMESSEN 05.12.). «Kauf» bleibt primär.

**Link:** https://ads.google.com/aw/conversions?__c=7198263241 — öffnet sich das Konto nicht direkt, über https://ads.google.com das Konto **719-826-3241** wählen.

1. Menü links → **Ziele** → **Conversions** → **Zusammenfassung**.
2. In der Tabelle **«YouTube channel subscriptions»** antippen → **Einstellungen bearbeiten**.
3. Bei **«Ziel- und Aktionsoptimierung»** von **«Primäre Aktion»** auf **«Sekundäre Aktion»** (nur Beobachtung) stellen — in älteren Ansichten heisst der Schalter «Als primäre Aktion verwenden»: **ausschalten**.
4. **Fertig** → **Speichern**.
5. Dasselbe für **«YouTube follow-on views»**.
6. Kontrolle: in der Zusammenfassung steht bei beiden in der Spalte «Primäre Aktion» **Nein**, bei «Kauf» **Ja**.

Mit der Google-Verbindung (§1, dritter Link) erledige ich es selbst (`google_ads_update_conversion_action`) und lese den Stand zurück.
**«1 erledigt»:** ich lese es als Punkt 2 (Autopilot-Region auf «Schweiz»); Punkt 1 bleibt offen, bis du es sagst oder die Verbindung steht.

## 3. Google-Uhren-Test («uhr ja») — CHF 5/Tag, höchstens CHF 70, 14 Tage

**Liste (heute frisch bei CJ und im Shop geprüft, GEMESSEN 05.12. ~20:05 UTC):** `python3 tools/ads_artikel_ids.py --pruefen --cj-frisch` → `TOR-OK 87 IDs aus 24 Produkten` (21 Uhren CHF 33.90–44.90, 3 Gewinner). Datei: `dropship/google-ads-0512/artikel_ids.txt` (Format `shopify_zz_<Produkt>_<Variante>`).
**Aufbau (SETZUNG, Paket §3):** pausierte Kampagne «Sales-Shopping-1» (ID 24340093418, Standard-Shopping) wiederverwenden: Budget CHF 5/Tag, Max-CPC CHF 0.30, Standort Schweiz (Präsenz), Sprache Deutsch, Final-URL-Suffix `utm_source=google&utm_medium=cpc&utm_campaign=uhren-test`; Produktgruppen nach **Artikel-ID** unterteilen, die 87 IDs einfügen, **«Alles andere» ausschliessen**.
**Ohne Google-Verbindung (von Hand):** Link https://ads.google.com/aw/campaigns?__c=7198263241 → «Sales-Shopping-1» → Produktgruppen → «Alle Produkte» → Unterteilen nach **Artikel-ID** → IDs aus der Datei einfügen (jede muss «gefunden» zeigen; sonst über die Ziffern der Produkt-ID suchen) → «Alles andere» ausschliessen → **Screenshot der Produktgruppen an mich, bevor du einschaltest** (Lehre 10.10.: ein falscher Baum bewirbt alles).
**Mit Google-Verbindung:** ich setze die Gruppen mit `google_ads_set_shopping_listing_groups` (ersetzt die Gruppen eines Anzeigengruppen-Baums), lese den Baum zurück (87 Zeilen + «Alles andere» ausgeschlossen = Kontrolle statt Screenshot) und schalte erst dann ein.
**Stopp (Paket §7):** pausieren bei **CHF 30 Ausgaben ohne Warenkorb**, bei **CHF 70 gesamt** oder nach 14 Tagen; kein Nachladen ohne neuen Entscheid.

## 4. Meta — «100 fr ausgeben»: lebenslanges Budget CHF 100, Ende nach 10 Tagen

**Plan (SETZUNG, nach dem Rücklesen von Konto, Pixel, Katalog, Seite):**
- **Eine Kampagne**, Ziel Verkäufe/Traffic je nachdem, ob der Pixel Käufe zählt (`list_meta_pixels`); sonst **Traffic mit Optimierung auf Seitenaufrufe** (mit CHF 100 lernt keine Kaufoptimierung).
- **Zwei Anzeigengruppen**, beide mit **Lebensdauer-Budget und Enddatum** (Meta verlangt das Paar): (a) **Neukunden**, Schweiz, 25–60, CHF 70, Advantage+ aus bei Zielgruppe; (b) **Besucher der letzten 30 Tage** (Website-Zielgruppe, falls gross genug) CHF 30.
- **Anzeigen:** Karussell aus den Uhren der Liste (Bild 1 = Uhr am Handgelenk wenn vorhanden), Text ehrlich: Preis, «Direktversand, Lieferzeit 10–20 Werktage», «30 Tage Rückgaberecht», **kein «wasserdicht», kein «Swiss/Schweizer»**; Katalog-Anzeige (DPA) mit der Produktgruppe der 24, wenn der Katalog sauber synchron ist. Link mit `utm_source=facebook&utm_medium=paid&utm_campaign=meta-test-1205`; Zielseite wie bei Microsoft **`/collections/uhren-auswahl`** (nicht `herren-uhren`, Preis dort ab 15.90).
- Videoanzeige nur, wenn ein geprüftes Video da ist (von den 24 Produkten hat eines ein Video: `armbanduhr-rettangolo-rechteckig-unisex`).
**Stopp:** **CHF 100 gesamt** (Lebensdauer-Budget), **CHF 30 ohne Warenkorb** (dann pausiere ich beide Gruppen), Häufigkeit > 3 bei der Besucher-Gruppe.
**Erwartung (SETZUNG, ehrlich):** CHF 100 ≈ 190 Klicks bei CHF 0.52; bei 0.9 % Kaufquote ≈ 1.7 Käufe ≈ CHF 28 Marge → **Verlust rund CHF 70**; Gewinn nur bei ≥ 3 % Kaufquote. Das ist der Preis der Frage «kauft Meta-Verkehr überhaupt?».

## 5. Microsoft Ads — Guthaben «100» aufbrauchen

**Plan (SETZUNG, nach dem Rücklesen von Konto, Währung, Guthaben):**
- **Suchkampagne «Uhren CH»**, Deutsch, Standort Schweiz, Tagesbudget so, dass das Guthaben in 14 Tagen verbraucht ist (CHF 7/Tag bei CHF 100), Enddatum 19.12.
- **Schlüsselwörter** (Phrase/Exakt, keine Broad): herrenuhr, armbanduhr herren, quarzuhr herren, automatikuhr herren, holzuhr herren, chronograph herren, herren armbanduhr edelstahl, uhr herren günstig; **Ausschlusswörter** aus der Pyjama-Liste übernehmen, wo sie passen (gratis, gebraucht, diy, anleitung, Marken wie Rolex/Casio/Swatch), dazu «reparatur», «batterie», «armband wechseln».
- **Anzeige** (RSA, du-Form): «Herrenuhren ab CHF 33.90», «Direktversand in die Schweiz», «30 Tage Rückgaberecht», «TWINT & Klarna»; **Lieferzeit ehrlich**; Zielseite **`/collections/uhren-auswahl`** (eigene, unverlinkte noindex-Sammlung mit den 21 Uhren der Liste, 33.90–44.90, angelegt 05.12. abends, `google-ads-0512/landing_uhren_anlegen.py`) mit `utm_source=bing&utm_medium=cpc&utm_campaign=ms-uhren-1205`. **Korrektur 05.12.:** `herren-uhren` trägt Uhren ab CHF 15.90 (Median 28.90, GEMESSEN) — «ab CHF 33.90» wäre dort falsch gewesen und die billigen Uhren haben gegen bezahlte Klicks keine Marge. Fertige Nutzlast (12 Überschriften, 4 Beschreibungen, 14 Schlüsselwörter, 117 Ausschlusswörter, `tools/ads_paket_pruefen.py` TOR-OK): `dropship/microsoft-ads-0512/kampagne.json`.
- **UET-Tag** lege ich an; die Installation wäre ein Klick von dir (Shopify → Einstellungen → Kundenereignisse → eigenes Pixel mit dem UET-Code). **Ohne den Tag zählt die Wahrheit Shopify** über die UTMs — für CHF 100 reicht das.
**Stopp:** **Guthaben aufgebraucht**, **CHF 30 ohne Warenkorb**, 14 Tage. **Bisherige Messung (Oktober, `MEHR-KAEUFER-2026-10-13.md`):** Bing brachte 34 Sitzungen in 90 Tagen, 0 Warenkörbe; die Erwartung ist darum noch vorsichtiger als bei Meta.

## 6. Gemeinsame Messung

- **Wahrheit = Shopify**, nicht die Plattform: `python3 tools/besucher_quellen.py --json dropship/google-ads-0512/besucher-nachher.json` zeigt je `utm_source / utm_medium` Sitzungen, Warenkörbe, Käufe (`google / cpc`, `facebook / paid`, `bing / cpc`). Termine: **Sa 12.12.** und **Sa 19.12.**; ein Kauf über eine Anzeige ist der Beleg, nicht der Klickpreis.
- **Reihenfolge:** erst die Verbindungen (§1), dann Google (Klick 1 + Uhren-Test), Meta, Microsoft; jede Kampagne **pausiert anlegen → zurücklesen → einschalten**.
- **Notbremse:** «ads aus» an die Sitzung = alle drei pausieren; oder je Plattform «Pausieren».

## 7. Rückweg

Alle Anlagen sind neu (nichts Bestehendes wird überschrieben ausser den Produktgruppen von «Sales-Shopping-1», die vorher leer/pausiert sind). Zurück: Kampagne pausieren und entfernen; Klick 1: Aktionen wieder auf «primär». Pyjama-Kampagne: weiterhin Mi 09.12. pausieren (Paket §4, §10).

## 8. Microsoft ANGELEGT und EINGESCHALTET (05.12. abends, nach «microsoft» / «verbinden alles»)

**Verbindung (GEMESSEN):** Opus Growth zeigt Microsoft Advertising verbunden; Meta und Google Ads noch NICHT (nur Search Console + Microsoft). Konto `188430232` (Nr. G1203U3V, Kunde 254980113, Währung CHF), **Status «Pending»** — solange das Konto nicht «Active» ist, liefert nichts aus (Ursache unbekannt: Einzahlung noch nicht verbucht oder Prüfung/Verifizierung offen; Opus kann die Abrechnung nicht lesen → Betreiber: ads.microsoft.com → Abrechnung / Kontostatus ansehen).

**Angelegt, zurückgelesen, eingeschaltet** (alles aus `microsoft-ads-0512/kampagne.json`, Textprüfer TOR-OK): Kampagne «Uhren CH - Test 1205» `490861938` (Suche, CHF 7/Tag, EnhancedCpc = ohne Konversionsdaten wie manuell, AI Max aus, Standort Schweiz `175` mit «PeopleIn», Start 05.12.); Anzeigengruppe «Uhren Herren» `1231454764992982` (CPC 0.40, Sprache German, Netzwerk nur Microsoft-eigene Seiten, Ende 19.12., UTM-Suffix `utm_source=bing&utm_medium=cpc&utm_campaign=ms-uhren-1205`); 14 Phrase-Schlüsselwörter; 117 Ausschlusswörter auf Kampagnenebene; Anzeige (RSA, 12 Überschriften, 4 Beschreibungen) `76966068978349` → `https://luxestyle.ch/collections/uhren-auswahl`. Redaktionsstatus der Anzeige «Inactive» (noch nicht geprüft). Rechnung: 7 × 14 Tage = CHF 98, passt zur Einzahlung von 100.

**Schon im Konto (nicht von dieser Sitzung):** «Sales-Shopping-1» `489236915` (Shopping, PAUSIERT, CHF 10/Tag, MaxClicks 0.60, seit 11.10.); «LuxeStyle | Weihnachtspyjamas | CH | 58 CHF» `490815815` (Suche, AKTIV seit 30.11., **CHF 0.05/Tag**, AI Max mit Textanpassung AN, Anzeigengruppe «Familien- und Partner-Weihnachtspyjamas» CPC 0.50, Ende 24.12.; bisher 0 Impressionen) — unberührt gelassen (0.05/Tag ist unerheblich; die Google-Schwesterkampagne verliert rechnerisch Geld, Paket §4). **Kein UET-Tag, keine Konversionsziele** im Konto: Microsoft kann nicht auf Käufe optimieren; die Wahrheit ist Shopify über die UTMs (`tools/besucher_quellen.py`, Quelle `bing / cpc`). UET-Tag bewusst NICHT angelegt (die Installation wäre ein Betreiber-Klick, bei CHF 100 ohne Nutzen).

**Stopp/Kontrolle:** pausieren bei CHF 30 Ausgaben ohne Warenkorb (Quelle bing / cpc), wenn das Guthaben leer ist oder am 19.12.; Messung Sa 12.12. und Sa 19.12. (Microsoft: `account_snapshot` platform=microsoft bzw. `microsoft_performance_report`). **Rückweg:** `update_microsoft_campaign_status` → Paused, oder `delete_microsoft_campaign` (490861938); Landeseite `landing_uhren_anlegen.py --zurueck`.

## 9. Google ANGELEGT und EINGESCHALTET (05.12. ~21:45 UTC, nach «alle verbunden»)

**Verbindung (GEMESSEN):** Opus Growth: Google Ads (Kunde `7198263241`, CHF), Merchant Center `5797470070`, GA4, Search Console, Microsoft, Meta (Konto `2753403131698821`) verbunden. **Klick 1 geht NICHT per API:** «YouTube channel subscriptions» (`7704161997`) ist ein von Google verwalteter Typ → `not_mutable`; die Aktion steht weiter auf «primär» (`included_in_conversions: true`). Nur im Google-Ads-Menü (Ziele → Conversions). Für den Test ohne Folge: manuelle CPC, keine Gebotsoptimierung auf Conversions, 0 Conversions in 30 Tagen. Bleibt ein Betreiber-Klick (Anleitung §2).

**Wahrheit über die Artikel (GEMESSEN, Google-Ads-Abfrage `shopping_product`):** alle **87 von 87** IDs stehen im Google-Kanal (Merchant-Feed `CHF_99383214465`, je Sprache `de` und `fr`, IN_STOCK); `NOT_ELIGIBLE` nur wegen «not_eligible_in_any_campaign» (keine Kampagne bewirbt sie — der Ausgangszustand). **Merchant-Kennungen heissen `shopify_ZZ_<Produkt>_<Variante>` (gross)**, Google Ads rechnet klein (`shopify_zz_…`). Sechs Stichproben (Rang 4, 38, 71, 83, 86, 90): `SHOPPING_ADS approved [CH, LI]`, `issues []` — die Meldung «Over capacity for Shopping ads (CSS program)» trifft diese Uhren NICHT.

**Angelegt, zurückgelesen, eingeschaltet** (`google-ads-0512/kampagne_uhren_test.json`): neue Standard-Shopping-Kampagne **«Uhren-Test 1205» `24606001564`**, Anzeigengruppe `202153083106`, Anzeige `833782546287`. Manuelle CPC **CHF 0.30**, Tagesbudget **CHF 5**, Standort Schweiz (`2756`, nur «Präsenz»), nur Google-Suche (keine Partner, kein Display), Priorität niedrig, Tracking-Vorlage `{lpurl}&utm_source=google&utm_medium=cpc&utm_campaign=uhren-test`. **37 Artikel-Gruppen** (21 Uhren × bis zu 2 Varianten, je CHF 0.30) + «Alles andere» **ausgeschlossen** (Kontrolle = Rücklesen der Kriterien: 37 + 1 + 1 Unterteilung). **Danach auf 35 gekürzt (20 Uhren), siehe «Lizenz-Vorfall».** Abweichung vom Plan §3: nicht «Sales-Shopping-1» wiederverwendet (endete 17.10. mit Ziel-Ausgaben) und **nicht 87 IDs** — Opus erlaubt höchstens **50 Werte je Baum**; darum nur die 21 Uhren (die 3 Nicht-Uhr-Gewinner bleiben draussen: «Uhren-Test»). Status nach dem Einschalten: Kampagne ELIGIBLE/SERVING, Anzeige «REVIEW_IN_PROGRESS» (Google prüft; bis dahin keine Auslieferung).

**⚠️ Doppelte UTM-Schlüssel (GEMESSEN am Merchant-Link):** `…?variant=…&country=CH&currency=CHF&utm_medium=product_sync&utm_source=google&utm_content=sag_organic&utm_campaign=sag_organic`. Die Vorlage hängt `utm_source/medium/campaign` mit `&` an (Variante bleibt erhalten), die Schlüssel kommen damit DOPPELT vor. **Nach den ersten Klicks prüfen:** `FROM sessions SHOW sessions GROUP BY utm_source, utm_medium, utm_campaign` — erscheint `google / cpc / uhren-test`, gewinnt der letzte Wert; erscheint `google / product_sync / sag_organic`, dann gilt für den Test nur die Google-Ads-Zahl (Klicks, Kosten, `gclid`) und ein Kauf aus einer Sitzung mit `gclid` in der Landeadresse.

**Stopp/Kontrolle:** Opus kennt **kein Enddatum** für Google-Kampagnen → **Pause von Hand am Sa 19.12.** (Erinnerung gesetzt); sonst: CHF 30 ohne Warenkorb, CHF 70 gesamt, Messung Sa 12.12./Sa 19.12. Zu wenig Auslieferung (< 20 Impressionen in 24 h): Max-CPC auf 0.45 (Budget bleibt 5). **Rückweg:** `google_ads_update_campaign_status` → PAUSED (`24606001564`); endgültig `google_ads_update_campaign` status REMOVED.

**⚠️ Messlücke bei den Käufen (GEMESSEN 05.12. abends):** Google-Ads-Aktion «Kauf» (`7840141331`, WEBPAGE) hat `last_tag_request` 1970 — der Tag ist **nie** angekommen; GA4 (`properties/561291627`, `G-YJXJVC5KRX`): 1'325 Sitzungen in 28 Tagen, Key-Event `purchase` = 0, obwohl es Web-Bestellungen gab. Folge: **Google Ads und GA4 sehen keine Käufe**; für alle drei Tests ist die Wahrheit Shopify (`tools/besucher_quellen.py`, UTM und `gclid`). Ursache offen (Aufgabe: welche Tag-ID sendet die Shopify-App «Google & YouTube», liefern die Kundenereignisse das Purchase-Ereignis?); vor jeder Gebotsstrategie auf Conversions zu klären.

## 10. Meta — WARTET (05.12. ~21:50 UTC)

Konto `2753403131698821` (Luxestyle.ch, CHF, aktiv) und Pixel `1676528663551701` («luxeshop», zuletzt gefeuert 05.12. 00:32 Zürich) sind lesbar. **Keine Facebook-Seite angehakt** → `list_meta_pages` leer → keine Anzeige möglich. Betreiber-Tap: `reconnect_url` (von `connect_meta_ads`; Links wechseln je Abruf — den neuesten nehmen) → Facebook «Zugriff bearbeiten» → Seite **LuxeStyle** (und das Instagram-Konto) anhaken. Meta-Katalog ist für Opus nicht lesbar (`business_management` nicht freigegeben): Katalog-Anzeige (DPA) nur mit von Hand eingegebener Katalog-/Produktset-ID, sonst Link-/Karussell-Anzeige. Plan unverändert aus §4 (lebenslanges Budget CHF 100, Enddatum ~10 Tage nach Start, Traffic mit «Seitenaufrufe», Zielseite `/collections/uhren-auswahl`, UTM `facebook/paid/meta-test-1205`, Stopp CHF 30 ohne Warenkorb).

**🚫 Lizenz-Vorfall (05.12. ~22:00 UTC, bei der Bildsichtung für Meta):** Die Uhr «Quarz-Armbanduhr mit Dual-Display, 56 mm» (`quarz-armbanduhr-mit-dual-display-56-mm-19526a`, Rang 90) trägt auf jedem Bild **«STAR WARS» und «DISNEY CUTIES»** (mit Rebellen-/Imperiums-Zeichen). Sie stand mit 2 Artikeln etwa 20 Minuten in der laufenden Google-Kampagne und ist seit Wochen im Google-Kanal. **Getan:** aus der Kampagne genommen (35 Artikel), `DRAFT` + Tags `marke-faelschung`, `marken-pruefen` (`automation/marke_als_ware.py --draften`, Ledger `dropship/_marke_als_ware.tsv`), aus `uhren-auswahl` entfernt, Handle in `bild_sperre.txt`, `tools/ads_bild_ocr.py` um Lizenzmarken erweitert (Star Wars, Disney, Marvel, Pixar, Hello Kitty, Pokémon, Nintendo …, Selbsttest grün), Listen auf 84 IDs / 20 Uhren gekürzt. **Warum durchgerutscht:** der Bildprüfer kannte nur Uhren-/Modemarken; die restlichen 20 Hauptbilder lesen sich ohne Lizenzwort (OCR 0 Treffer; Sichtung am Kontaktbogen: nur Hersteller-Aufdrucke wie MEGIR, KIMSDUN, TOMI, BOBOBIRD). **Offen beim Betreiber:** nichts nötig; die Uhr ist in keinem Kanal mehr (DRAFT).

### §10b Meta — Nachtrag 05.12. ~22:20 UTC («link angeklikt»)
- Gemessen nach dem Klick: Opus autorisiert jetzt das Konto **1009159934884793** («Luxestyle.ch», CHF); das früher geplante 2753403131698821 ist NICHT autorisiert. 1009159934884793 hat die Juni-Kampagne «Sommer-Kollektion 2026» (OUTCOME_TRAFFIC, CHF 5/Tag, 05.–09.06., beendet) und listet den Pixel «luxeshop» 1676528663551701 → dieses Konto gilt für den Test (`dropship/meta-ads-0512/kampagne.json`, `konto_hinweis`).
- **Offen:** `list_meta_pages` = leer («Seite-Berechtigung erteilt, aber keine Facebook-Seite angehakt»). Es braucht den Klick auf den `reconnect_url` mit «Zugriff bearbeiten» → Seite «LuxeStyle» anhaken. Neuer Link 05.12. ~22:20 UTC: `https://googleads.opus-growth.com/c/NR4lsxN2it` (rotiert bei jedem Aufruf).
- Pixel «luxeshop» feuerte zuletzt 05.12. 00:32 (+0100): Optimierungsziel `LANDING_PAGE_VIEWS` hängt am Pixel → `LINK_CLICKS` nehmen; die Zielgruppe «Besucher 30 Tage» wird vermutlich zu klein (dann CHF 100 in die erste Gruppe).

### §10c Meta — aufgebaut bis zur Anzeige (05.12. ~23:15 UTC, nach «gespeichert»)
- **Angelegt, alles PAUSIERT:** Kampagne «Uhren-Test Meta 1205» `120254915757330202` (OUTCOME_TRAFFIC) und Anzeigengruppe «Neukunden CH 25-60» `120254915757720202` (Konto 1009159934884793, Lebensdauer-Budget CHF 100, 06.12. 08:00 bis 16.12. 23:59 +0100, LINK_CLICKS, FB+IG, CH, 25–60, Erweiterung aus). Eine Gruppe statt 70/30 (Pixel feuert kaum). Rückweg: `delete_meta_campaign`.
- **Anzeige fehlt:** Meta antwortet beim Anlegen «The ad account has no valid payment method» → der Betreiber trägt in Meta unter Abrechnung eine Zahlungsmethode ein (`https://business.facebook.com/billing_hub/payment_settings?asset_id=1009159934884793`); danach `create_meta_carousel_ad` wiederholen (Karten + Text in `kampagne.json`).
- **Bildfalle:** Opus lehnt AVIF ab; der Shopify-CDN liefert AVIF, sobald der Client es akzeptiert. `&format=pjpg&width=1080` erzwingt JPEG (`format=jpg`/`png` reichen nicht).
- Preise der sechs Karten am 05.12. ~23:10 gegen den Shop geprüft (39.90 / 43.90 / 34.90 ×3 / 33.90), alle ACTIVE, ohne Sperr-Tag.

### §10d Meta — zweite Sperre: Identitätsprüfung (05.12. ~23:25 UTC, nach «100 aufgeladen meta»)
- Die Zahlungsmethode/das Guthaben (CHF 100) ist angenommen; Meta meldet beim Anlegen der Anzeige jetzt: «IDENTITY VERIFICATION is pending; until it completes, Meta blocks creating/editing ads (existing ads keep running)». Gilt für JEDE Anlage/Änderung in diesem Konto, mit jedem Werkzeug — **nicht wiederholen, bis der Betreiber die Prüfung abgeschlossen hat** (Ads Manager oder Business Suite › Einstellungen › Sicherheit/Unternehmensinfo; Banner «Identität bestätigen»).
- Stand unverändert: Kampagne `120254915757330202` und Anzeigengruppe `120254915757720202` PAUSIERT, Anzeige fehlt. Nach «verifiziert» einmal `create_meta_carousel_ad` (Nutzlast `kampagne.json`, Bilder mit `format=pjpg`) — dann zurücklesen (`list_meta_ads`, `preview_meta_ad`), Anzeige + Gruppe + Kampagne einschalten.
- Reihenfolge der Meta-Sperren in diesem Konto (jede erschien erst nach der vorigen): Konto wählen → Zahlungsmethode → Identitätsprüfung → (Seite, unbestätigt). Beim nächsten Meta-Test diese Liste vorab mit dem Betreiber durchgehen.

### §10e Meta — «check meta» (05.12. 23:52 UTC): Prüfung noch offen, Wiedervorlage Mo 07.12. 09:00 (Zürich)
- Ein einziger Versuch nach dem Zuruf des Betreibers: `create_meta_carousel_ad` → weiter «IDENTITY VERIFICATION is pending». Nicht wiederholen.
- Wo der Betreiber es erledigt (Meta-Hilfe 983527276402621 / 810450577622394): Business Suite › **Autorisierungen und Verifizierungen** (zeigt den Status) bzw. `https://www.facebook.com/business-support-home` (= Kontoqualität) › «Identität bestätigen» (E-Mail, SMS, Ausweisfoto oder die Zahlungsmethode des Kontos). Nach dem Einreichen **bis zu 2 Werktage Prüfung** (Meta-Angabe) → vor Di 08.12. ist kaum zu rechnen.
- Wiedervorlage `trig_0145xpmcC8H7MUScwJTRdfYF` (send_later, Mo 07.12. 08:00 UTC): ein Versuch; bei Erfolg Gruppe `start_time` auf «jetzt» (Ende 16.12. bleibt), zurücklesen, einschalten. Der Test verkürzt sich entsprechend (Messung weiter Sa 12.12./Sa 19.12.).

### §11 Google-Uhren-Test — Messung 07.12.2026 09:00 UTC (Erinnerung `trig_013PtkCJKo8BHemJuW5f4h72`, Opus Growth, nur lesend)
- **GEMESSEN** (Kampagne «Uhren-Test 1205» 24606001564, Zeitzone Zürich): 06.12. **25 Impressionen**, 07.12. bis 10:00 **1 Impression**, 0 Klicks, **CHF 0.00**. Seit Start (05.12. ~22:55) also **26 Impressionen in ~35 Stunden**: kein Messergebnis, nur Rauschen.
- **Zum Vergleich** (Pyjama-Suchkampagne, Max-CPC ~0.50): 06.12. 125 Impressionen / 5 Klicks / CHF 2.48; Anteil an Impressionen 10 %, **52–61 % gehen an Rang verloren** (Gebot/Qualität), 35–44 % am Budget. Wer schon bei 0.50 verliert, wird mit 0.30 in Shopping-Auktionen kaum ausgeliefert.
- **Eignung der 84 Artikel (23 Produkte), Shopify-Rückmeldung der App «Google & YouTube»:** 21 von 23 Produkten ohne Meldung; **2 Produkte (9 von 84 Zeilen)** tragen «Over capacity for Shopping ads (CSS program) [CH]» und können dort nicht ausliefern: `armbanduhr-rettangolo-rechteckig-unisex` (6 Zeilen) und `holzuhr-fur-herren-quarz-50-mm-zifferblatt-90b630` (3 Zeilen). Gegenprobe über Merchant Center (`merchant_center_product`): «Executive» und «Sportliche Herrenuhr» in CH+LI für Shopping-Anzeigen freigegeben, «Rettangolo» in CH abgelehnt (Kapazität), in LI freigegeben.
- **Einordnung:** Hauptursache ist sehr wahrscheinlich das Gebot 0.30 (Plan §3: «Klick CHF 0.30–0.52»), nicht die Freigabe (89 % der Zeilen sind ohne Meldung). Der Test beantwortet bei dieser Auslieferung nichts; bei Max-CPC ~0.50 und CHF 5/Tag wären es ~10 Klicks/Tag, in 14 Tagen ~140 (bei 0,9 % Kaufquote ~1.3 Käufe).
- **Betreiber-Entscheid (nicht eigenmächtig geändert, Regel «keine Gebotsänderung ohne Wort»):** Max-CPC von 0.30 auf **0.55** anheben, CHF 5/Tag, CHF 70 gesamt und die Stopp-Regel (CHF 30 ohne Warenkorb) bleiben; oder den Test beenden. Standardvorschlag: anheben.
- **Microsoft:** Konto 188430232 weiterhin `PENDING` (kein Lauf möglich); der Messtermin Sa 12.12. bleibt.
- Nicht erreichbar: `merchant_center_products` (Gesamtliste) lief in den 60-s-Timeout des Konnektors; die Einzelabfrage je Artikel und der Shopify-Weg (`product.feedback`) gehen.

### §12 Microsoft — Ursache von «Pending» gefunden (07.12.2026 ~10:30 UTC, nach dem ChatGPT-Hinweis des Betreibers)
- **GEMESSEN:** Microsoft-Beleg im Postfach (info@, 06.12. 19:24 UTC, «Geldmittel wurden Ihren Konten erfolgreich hinzugefügt»): Karte MC 3807, **CHF 100,00 auf Konto G107RP8C** («LuxeStyle», Abrechnungs-Kunde 254952321). Die Opus-Verbindung sieht dagegen nur **G1203U3V** (Konto 188430232, Kunde 254980113, PENDING, `all_accessible=true` zeigt kein zweites Konto). Beide Konten heissen «LuxeStyle».
- **Folge:** Die Kampagnen «Uhren CH - Test 1205» (Suche, 490861938, CHF 7/Tag) und «Uhren-Test 1205» (Shopping, 490862603, CHF 5/Tag) stehen im Konto OHNE Guthaben und liefern nicht aus (Lifetime 0 Impressionen, 0 Klicks, CHF 0). Die Einzahlung liegt im anderen Konto, in dem laut Journal 26.11. auch der Microsoft-Merchant-Store «LuxeStyle CH» (50042597, genehmigt) hängt (Login = Google-Konto des Betreibers).
- **Lehre:** Vor dem Aufbau einer Kampagne die Kontonummer der EINZAHLUNG (Beleg) mit der Kontonummer der VERBINDUNG vergleichen. «Pending» hiess hier nicht «Einzahlung noch nicht verbucht», sondern «anderes Konto». Nichts nachladen (Betreiber-Hinweis ChatGPT, einverstanden).
- **Weg (Betreiber-Schritt: ein Link):** Opus-Verbindung für Microsoft mit dem Login erneuern, der G107RP8C bedient, und G107RP8C zulassen. Danach: Konto-Status und vorhandene Kampagnen lesen, `microsoft-ads-0512/kampagne.json` dort neu anlegen (pausiert → zurücklesen → einschalten), die zwei Kampagnen in G1203U3V pausieren. Der Einmal-Link steht nur im Chat (öffentliches Repo).

### §13 Google-Uhren-Test — Gebot 0.30 → 0.55 gesetzt (07.12.2026 ~10:11 UTC Container-Uhr, Betreiber «mach alles selber» auf die Drei-Punkte-Liste)
- **GEMESSEN vorher:** Kampagne «Uhren-Test 1205» `24606001564` (Konto `7198263241`): ENABLED/ELIGIBLE, Budget CHF 5.00, 25 Impressionen am 06.12. (+1 am 07.12.), 0 Klicks, CHF 0.00. Anzeigengruppe `202153083106` und alle 35 Artikelgruppen standen auf 0.30; «Alles andere» ausgeschlossen. Suchpartner stehen an: **der Betreiber hat das am 06.12. 09:32 UTC selbst in der Google-Ads-App geändert** (Änderungsprotokoll, `networkSettings.targetSearchNetwork`) — nicht angefasst. Alle 20 Uhren ACTIVE (CHF 33.90–44.90), alle im Bild-Ledger ohne Treffer (`bild_geprueft.txt`), keiner in `bild_sperre.txt`, Hauptbilder seit 05.12. unverändert.
- **GETAN:** Vorschau, dann bestätigt: `google_ads_set_shopping_listing_groups` (ITEM_ID, 35 Werte je 0.55, «Alles andere» ausgeschlossen) und `google_ads_update_ad_group` (cpc_bid 0.55).
- **NACHGEMESSEN (GAQL):** 35 von 35 Gruppen `cpc_bid_micros` 550000, Anzeigengruppe 550000, Kampagne ENABLED/ELIGIBLE, Budget 5'000'000 µ, Netzwerke und Tracking-Vorlage unverändert, 37 Kriterien wie vorher (Wurzel + «Alles andere» negativ + 35).
- **Regeln unverändert:** CHF 5/Tag, Deckel CHF 70, Stopp bei CHF 30 ohne Warenkorb. **Tor Sa 12.12.:** mindestens 100 Impressionen und 3 Klicks seit dem 07.12., sonst pausieren (der Test beantwortet dann nichts). Rückweg: dieselben zwei Aufrufe mit 0.30. Die zwei Artikel mit «Over capacity (CSS)» in CH (Rettangolo, Holzuhr 50 mm) liefern auch bei 0.55 nicht aus.
- **Enddatum:** Opus kennt für Google-Kampagnen keines (Adspirer-Gratisaufrufe sind verbraucht). Absicherung = die zwei vorhandenen Erinnerungen (19.12. 08:00 UTC Pause, 20.12. 08:30 UTC Kontrolle); der Klickpunkt «Enddatum» fällt von der Liste.

### §14 Meta — Anzeigen-Versuch nach dem Haken «Identität» (08.12.2026 ~01:00 UTC, Routine «Autonome Verbesserungsrunde»)
- **GEMESSEN vorher (Opus Growth, nur lesen):** Konto `1009159934884793` ACTIVE, Ausgabenlimit CHF 100, ausgegeben CHF 0. Kampagne «Uhren-Test Meta 1205» `120254915757330202` und Gruppe «Neukunden CH 25-60» `120254915757720202` stehen seit dem Betreiber-Klick vom 06.12. (00:50/00:51 Zürich) auf ACTIVE (Lebensdauer-Budget CHF 100, 06.12. 08:00 bis 16.12. 23:59), enthalten aber KEINE Anzeige; die einzige Anzeige im Konto ist die alte Juni-Anzeige in einer pausierten Kampagne. Seite `1049840534888592`; Instagram `17841480560863361` (Quelle «previously_advertised»).
- **Nutzlast vorher geprüft** (`dropship/meta-ads-0512/kampagne.json`, 6 Karten): alle 6 Produkte ACTIVE und kaufbar (ungetrackt, CONTINUE), Preise gleich den Kartentiteln, Bilder HTTP 200 (pjpg 1080), Texte decken sich mit den Shop-Richtlinien (30 Tage Rückgabe in REFUND_POLICY und TERMS_OF_SERVICE; Direktversand 10–20 Werktage in SHIPPING_POLICY).
- **EIN Versuch** (`create_meta_carousel_ad`, erst Vorschau, dann confirm=true, Name «Uhren-Karussell 1205»): Meta antwortet «IDENTITY VERIFICATION is pending» — kein zweiter Versuch (Hinweis des Werkzeugs). Es wurde nichts angelegt.
- **Lehre:** Der Haken des Betreibers (07.12. 22:30 UTC) beweist nur das Anklicken. Entweder prüft Meta noch, oder die Einreichung kam nicht an; der Status steht in der Business Suite unter «Autorisierungen und Verifizierungen» (§10e). Nach Meldung «verifiziert» genügt EIN Aufruf mit derselben Nutzlast (Vorschau → confirm → zurücklesen → `update_meta_ad` ACTIVE). Ohne Freigabe endet der Test am Fr 11.12. (Karte `meta_identitaet`).

- 12.12. 09:30 UTC Nachmessung (30 T): menschliche Sitzungen 1414 (05.12.: 1328); google/cpc 82 Sitzungen, 3 Körbe, 0 Käufe (vorher 32/2/0); google/product_sync 46/3/2; bing/cpc 6/0/0; chatgpt.com 652/42/6; facebook/paid keine. UTM: google/cpc gewinnt (Kampagnen-UTM kommt an). Stopp-Regeln nicht ausgelöst (Details: besucher-nachher-1212.json).

- §13 Tor 12.12. 09:45 UTC: Google Uhren-Test seit 07.12.: 6039 Impressionen, 60 Klicks, CHF 28.14 (Deckel 70); Tor (≥100 Impr. und ≥3 Klicks) erfüllt, läuft weiter. Shopify google/cpc: 3 Körbe, 0 Käufe (Stopp CHF 30 ohne Warenkorb nicht ausgelöst).

## Ergebnis 19.12.2026 (Ende der drei Uhren-Tests; nur gelesen, nichts geändert, nichts pausiert)

Gemessen 19.12.2026 per HYPD (Google GAQL, Microsoft-Kampagnenbericht, Meta-Kampagnenliste und -Insights) und `tools/besucher_quellen.py` (Shopify, 30 Tage). Ein Kauf aus einer Anzeige wäre der Beleg; es gibt keinen.

| Plattform | Ausgaben | Klicks | Impressionen | Warenkörbe (Shopify) | Käufe | Kosten je Kauf |
|---|---|---|---|---|---|---|
| Google «Uhren-Test 1205» (24606001564, seit 05.12.) | CHF 58.56 | 125 | 11'354 | 5 (alle Sitzungen `google / cpc`, auch die zwei Neu-Kampagnen) | 0 | keine |
| Google «Bessere Produkte 1712» + «Schmuck 1712» (seit 17.12.) | CHF 3.64 + 0.80 | 9 + 2 | 798 + 110 | siehe oben | 0 | keine |
| Microsoft Suche «Uhren CH - Test 1205» (572585615, Konto 189309385) | CHF 10.20 | 33 | 1'990 | 0 (`bing / cpc`: 31 Sitzungen) | 0 | keine |
| Meta «Uhren-Test Meta 1205» (120254915757330202) | CHF 0.00 | 0 | 0 | 0 | 0 | keine |

Summe aller Anzeigen seit Teststart: CHF 73.20 von höchstens CHF 270 (Meta-CHF-100 blieben unangetastet). Google-Ads-Conversions 0 (die Aktion «Kauf» feuert erst seit 16.12., keine Zuordnung); Shopify `google / cpc`: 130 Sitzungen, 5 Körbe, 0 Käufe.

- **Google:** CHF 58.56 für 125 Klicks (CHF 0.47 je Klick), 5 Körbe, kein Kauf; der Uhren-Test hat kein Enddatum und läuft laut Betreiber-Plan 18.12. bis 31.12.; Deckel CHF 70 wäre bei etwa CHF 4–6 am Tag in 2–3 Tagen erreicht. Empfehlung **stopp** (bei 0 Käufen nach 125 Klicks ist die Kaufquote unter der Break-even-Schwelle von 1.8–3 %); pausieren nur auf sein Wort, sonst greift der Deckel CHF 70 von selbst.
- **Microsoft:** CHF 10.20 für 33 Klicks (CHF 0.31), 0 Körbe, 0 Käufe; Anzeigengruppe endet laut Plan 19.12. Empfehlung **stopp** (Oktober-Messung bereits 34 Sitzungen/0 Körbe, jetzt 31/0 — Bing liefert bei uns keine Kaufabsicht); nicht verlängern. Restguthaben im Konto ist Betreiber-Sache.
- **Meta:** kein Test, nichts ausgegeben: Kampagne und Gruppe stehen auf ACTIVE, aber OHNE Anzeige, weil Meta wegen der ausstehenden Identitätsprüfung (§10d/§14) das Anlegen blockte; Insights leer. Die CHF 100 wurden nie eingesetzt, also gibt es **kein Ergebnis**, weder für noch gegen Meta. Empfehlung **Abbruch statt Nachholen** (Lebensdauer-Budget endete 16.12.; Kampagne auf Wort pausieren/löschen); ein neuer Meta-Test nur nach bestandener Prüfung und mit neuem Entscheid.
- **Gesamtfazit:** 0 Käufe aus Anzeigen bei CHF 73.20 (wie in §0 vorausgesagt: Verlust, Lernkosten); der Verkehr kommt weiter über ChatGPT/direkt, nicht über bezahlte Klicks. Änderungen an Anzeigen nur über HYPD-Entwürfe mit ausdrücklichem Betreiber-Wort.
