# 07 · Social und Reichweite (Winkel 7) — Messung 07.12.2026

Stand 07.12.2026 07:40–08:20 UTC. **Nur gelesen:** ShopifyQL (`human_or_bot_session = 'human'`) und Admin-API (Bestellungen, Kollektionen, Theme-Dateien, Weiterleitungen, Kanal-Zählung), Metricool (Konnektor + REST-GET `analytics/…`), vidIQ (2 öffentliche Profile, 10 Credits), Gmail-Suche (nur Betreffzeilen), Autopilot-Log, Firecrawl-Suchen (3 × 2 Credits). Im Shop, in Metricool, auf den Social-Konten und in Werbekonten wurde nichts geändert; einzige Schreibaktion ist dieser Bericht. Keine Kundendaten: Bestellungen nur als Zahl nach Erstkontakt.
Eimer-Etikette: alle Shopify-Abfragen über den gemeinsamen `gql`-Helfer (`automation/kaufwille_zeile.py`), 8 Produkt-Abfragen mit je 20 Alias-Treffern.

## 0. Kurzfassung

1. **Social ist heute keine Kundenquelle, und das lässt sich in 1–3 Wochen nicht ändern.** Verweise aus sozialen Netzen, 180 Tage: 4'286 Sitzungen, 11 Warenkörbe, **0 Käufe** (nur Schweiz: 1'900 / 9 / 0). Letzte 30 Tage: 23 Sitzungen, davon nur **8 aus der Schweiz**, 0 Käufe. Von **26 Web-Bestellungen seit 01.10.** hatte **keine** einen Social-Erstkontakt (ChatGPT 9, Google 9, direkt 8).
2. **Reichweite ist nicht der Engpass, sondern die Kette danach:** 30 Tage ≈ 38'300 Aufrufe/Eindrücke über alle fünf Netze → 32 Sitzungen (0,08 %). TikTok: 97 % «Für dich», Ø Sehdauer **1,6 s** bei 8 s Länge, 55 Likes auf 16'092 Aufrufe, **kein klickbarer Link**, 62 Profilaufrufe. Die eigenen Konten sind winzig (IG 165, TikTok 567, Facebook 8, YouTube 13, Pinterest 4 Follower).
3. **«Direkt» (967 von 1'319 Sitzungen) ist zu 66 % ChatGPT** (643 mit `utm_source=chatgpt.com`). Der echte unbekannte Rest sind 299 Sitzungen (23 %). Er hängt **nicht** mit TikTok zusammen (Korrelation −0,14 bis −0,22 bei n = 60 Tagen). Zuordnung per UTM oder Bio-Link ist nicht möglich: `/tt` bekam in 180 Tagen 0 Sitzungen, `/ig` 2.
4. **Pinterest:** 59 % aller Pins (276 von 468, 90 Tage) sind **automatische Spiegel von Instagram-Beiträgen** (Pinterest-«Auto-Publish»): kein Titel, eine einzige Pinnwand, Link auf Instagram statt Shop (273 von 283 IG-Beiträgen gespiegelt, im Mittel 11,4 h später). Alle 468 Pins zusammen brachten **2 ausgehende Klicks in 90 Tagen**; 97 % der Pinterest-Eindrücke und 98 % der Klicks stammen nicht von ihnen. Die Eindrücke je neuem Pin fielen 19 → 9,7 → 2,9 (30-Tage-Fenster), die letzten 75 Pins (14 Tage) haben zusammen 36 Eindrücke.
5. **Die drei «Ausreisser» der Lernschleife sind bezahlt:** Die TikTok-Videos «Sirène», «Aurora», «Provence» vom 30.09. (94'762 von 137'088 Aufrufen in 90 Tagen = 69 %) waren der Spark-Ads-Test `lernen-okt26`. Ohne sie liegt jedes organische Video bei 230–280 Aufrufen (Median 264, Maximum der letzten 30 Tage 279) — die Test-Verteilung von TikTok, kein Ausbruch.
6. **Ehrliche Erwartung:** Alle Massnahmen unten zusammen bringen **≈ 0,1 Kunden/Monat (Obergrenze 0,4)**. Wer in den nächsten 1–3 Wochen Kunden will, bekommt sie nicht aus Social (siehe Winkel ChatGPT/Google). Social bleibt «sauber warten».

## 1. Messungen

### 1.1 Was Social dem Shop liefert (ShopifyQL, 07.12. ~07:50 UTC)

| Menge | Sitzungen | Warenkörbe | Kasse | Käufe |
|---|---:|---:|---:|---:|
| alle echten Besucher, 30 T | 1'319 | 74 | 39 | 10 |
| Verweis «social», 30 T (Facebook 11, Pinterest 10, Instagram 2) | 23 | 1 | 0 | 0 |
| Verweis «social», nur Schweiz, 30 T | 8 | 0 | 0 | 0 |
| Verweis «social», 180 T, alle Länder | 4'286 | 11 | 6 | **0** |
| dasselbe, nur Schweiz (TikTok 983, Facebook 878, Pinterest 22, Instagram 17) | 1'900 | 9 | 6 | **0** |
| TikTok-Anzeigen (`tiktok/video_ad` 480 + `tiktok/paid` 146), 180 T | 626 | 4 | 3 | 0 |
| `Pinterest/organic` (nicht von uns gesetzt), 180 T | 104 | 1 | 0 | 0 |
| `pinterest/social` (UTM unserer eigenen Pins), 180 T | **0** | 0 | 0 | 0 |
| Kurzlinks `utm_medium=bio` (`/ig`, `/tt`, `/fb`, `/yt`, `/pin`, `/th`), 180 T | 2 (nur `instagram/bio`) | 0 | 0 | 0 |

Verlauf Schweiz, Verweis «social» (Monate): Jun 147 · **Jul 1'434** · Aug 78 · Sep 48 · Okt 180 · Nov 13 · Dez (7 T) 0. Malaysia: 1'795 Sitzungen, fast alle im Juli, 0 Warenkörbe (Klickfarm-Muster). Referrer Pinterest wöchentlich: Aug 10–23, Sep 2–21, Okt 2–13, Nov 0–6.

**Erstkontakt der Web-Bestellungen seit 01.10.** (Admin-API `orders.customerJourneySummary`, 26 Web-Bestellungen inkl. möglicher Eigen-/Testbestellungen und 3 voll oder teilweise erstatteten): ChatGPT 9 · Google 9 · direkt 8 · **Social 0**. Dazu 7 Bestellungen über die Shop-App (ohne Reisedaten). Seit 01.11.: 15 Web-Bestellungen = ChatGPT 6, Google 6, direkt 3, Social 0.

### 1.2 «Direkt» zerlegt (30 T, Referrer × `utm_source`)

direkt 967 = **chatgpt.com 643** (46 Warenkörbe, 5 Käufe) + **ohne UTM 299** (9, 2) + tiktok 9 + google 6 + shop_app 4 + je 1–2 Rest. Landeseiten aller direkten Sitzungen ohne UTM (Schweiz, 90 T, 822 Sitzungen): Produkt 441 (6 Warenkörbe, 2 Käufe), Startseite 170 (8 Warenkörbe, **5 Käufe = 2,9 %**; letzte 30 T: 36 Sitzungen, 1 Kauf), Kollektion 156 (5, 2). Wer die Startseite direkt öffnet, kennt den Namen — das ist die Gruppe, die ein «luxestyle.ch»-Hinweis in Videos erreichen würde, aber ihr Umfang (≈ 57/Monat) zeigt in den Daten keinen Zusammenhang mit den Beiträgen (siehe unten). Tagesreihe 08.10.–06.12.: direkte Sitzungen ohne UTM (Schweiz) ≈ 8,8/Tag; Korrelation mit den TikTok-Aufrufen des Tages −0,22 (gleicher Tag), −0,14 (+1 Tag), −0,16 (+2 Tage); an Tagen mit TikTok-Beiträgen 8,1/Tag, ohne 12,4/Tag. **Kein Hinweis, dass TikTok versteckte «direkt»-Besuche erzeugt.**

### 1.3 Reichweite je Netz und Format (Metricool, 07.11.–06.12. gegen 08.10.–06.11.)

| Netz / Format | Beiträge (je Tag) | Aufrufe, Summe | Median je Beitrag (Maximum) | Vorfenster | Änderung |
|---|---|---:|---|---:|---:|
| TikTok-Video | 73 (2,4) | 16'092 | 237 (279) | 17'309 (Median 273) | −7 % |
| Instagram-Reel | 28 (0,9) | 2'453 (Reichweite 2'125) | 63 (455) | 3'175 (86) | −23 % |
| Instagram-Feed (Karussell/Bild) | 51 (1,7) | Reichweite 485 | 9 (23) | 909 (11) | −47 % |
| Facebook-Reel | 29 (1,0) | 1'323 Plays | 14 (236) | 4'324 (90) | −69 % |
| YouTube-Short | 37 (1,2) | 4'892 | 72 (574) | 8'306 (126) | −41 % |
| Pinterest (Konto, Eindrücke) | 111 neue Pins (3,7) | 10'886 | – | 48'477 / 38'330 | −78 % |

Konto-Ebene: Instagram 4'284 Aufrufe/2'431 Reichweite, Follower 165–170 (flach); Facebook-Seite 8 Follower, 29 Seitenaufrufe, 1'583 Medienaufrufe; YouTube 13 Abonnenten (+1); TikTok 567 Follower (netto −2, Vorfenster +17), 62 Profilaufrufe (78). Likes in 30 Tagen: TikTok 55, IG-Reels 8, IG-Feed 6, YouTube 15 · Kommentare TikTok 0 · Merken 0.

**Beiträge, die herausragen (letzte 30 T):** nur sehr flach. YouTube «Knoblauch und Zwiebeln per Druck hacken» 574 (18.11. 18:04), «Kompakter Dosenöffner» 560 (02.12. 10:10), «Magnetische Auto-Halterung» 414 (10:08); IG-Reel «Dreifach-Ladegerät» 455 (25.11. 10:11), FB-Reel «Lenkrad-Tisch» 236 (24.11. 18:39); TikTok-Maximum 279 («LED-Wasser-Speaker», 18:31). Muster: Küchen- und Technik-Gadgets, 8–12 s, **zwei Zeitfenster 10 Uhr und 18 Uhr** — deckt sich mit Metricool «Bestzeit TikTok» (Mo–Fr Spitzen 10 Uhr 1'089–1'471, 18 Uhr 1'096–1'386, 12 Uhr 1'050–1'359, Wochenende ≈ 40 % tiefer); der Autopilot plant schon nach Bestzeit.

Uhrzeiten wie von Metricool geliefert (Zürcher Zeit; TikTok-Zeitzone nicht geprüft). Takt: TikTok 2,4/Tag (Autopilot 6 h), IG-Reels 0,9 (12 h), IG-Feed seit dem Bild-Verbot nur Karussells (02., 04., 06.12. je 1), FB-Reels 1,0, YouTube 1,2 (8 h), Pinterest 3,7 (davon 2,5 Spiegel). Wochenzahlen zeigen die Lücken: Woche 26.10. TikTok/IG-Reel/FB/YouTube **0**, Woche 02.11. 3–10; heute 07.12. bis 07:40 UTC 0 Reels (siehe 1.6).

### 1.4 TikTok vertieft (Metricool `posts/tiktok`, 170 Videos in 90 T)

* Quellen der Aufrufe (Mittel je Video): Für dich **96,8 %**, Profil 0,6 %, Folgen 0,3 %, **Suche 0,02 %**, Hashtag/Sound 0.
* Letzte 30 T (n = 73): Median Ø Sehdauer **1,6 s** bei Median 8 s Länge (20 %), «ganz gesehen» Median 2,1 %. Videos ≤ 8 s: 1,5 s; > 8 s: 1,8 s (Median-Aufrufe 240 gegen 231). Gleiches Muster in den anderen Netzen (Medianwerte letzte 30 T): Instagram-Reel 3,0 s von 11 s (27 %), YouTube 2,4 s von 9 s (27 %), Facebook-Reel 1,8 s von 10,4 s (17 %) — **alle Videos verlieren 73–83 % der Zuschauer vor dem Ende**; der Haken der ersten Sekunden trägt nicht.
* Trichter: 16'257 Aufrufe → 62 Profilaufrufe (0,38 %) → Bio-Text «luxestyle.ch · -10 % mit WELCOME10 https://luxestyle.ch/tt» (**kein klickbares Link-Feld**, 567 Follower, vidIQ öffentlich) → 0 Sitzungen `tiktok/bio` in 180 T. 72 von 73 Beschriftungen nennen «luxestyle.ch/products/…» als reinen Text.
* Bezahlt verzerrt die Statistik: 3 Videos vom 30.09. (Sirène 39'306, Aurora 28'862, Provence 26'594 Aufrufe; Likes 18/11/8) = Spark-Ads-Test `lernen-okt26` (Landeseiten exakt dieselben drei Produkte, 58+46+40 Sitzungen). 69 % aller TikTok-Aufrufe der 90 Tage; in `social/_lernen.json` und `dropship/SOCIAL-LERNEN.md` stehen sie als «Stärkste 5» (×8,00). `automation/social_lernen.mjs` kennt keinen Ausschluss bezahlter Beiträge (grep: keine Treffer für `lernen-okt26`, spark, paid, boost) — die drei gehen unbereinigt in die Gewichte ein (Thema «mode» 1,22 bei n = 120).

### 1.5 Pinterest vertieft (Metricool `analytics/posts/pinterest`, 468 Pins 08.09.–07.12. + 145 Pins Mai–Sep)

| Gruppe | Pins | Eindrücke | Pin-Klicks | ausgehend | Merken |
|---|---:|---:|---:|---:|---:|
| Spiegel von Instagram (Bild) | 120 | 1'811 | 36 | 2 | 6 |
| Spiegel (Video/Reel) | 99 | 353 | 6 | 0 | 0 |
| Spiegel (Karussell) | 57 | 306 | 2 | 0 | 0 |
| Shop-Pins (Produktlink + UTM + Titel) | 192 | 2'694 | 5 | **0** | 0 |

* Spiegel: alle 276 **ohne Titel**, **alle auf derselben Pinnwand** (die 192 Shop-Pins verteilen sich auf 11 Pinnwände), Link `instagram.com/reel|p/…`, Beschreibung = Instagram-Text mit «(Link in Bio)». 273 der 283 Instagram-Beiträge des Fensters haben so einen Pin, Abstand Median 685 min (p10 147, p90 1'163). Die Pinterest-Hilfe beschreibt genau das: «Your Instagram posts will always auto-publish to the same Pinterest board»; abstellen unter Einstellungen → «Inhalte importieren» (Import content) → neben Instagram «Verwalten». Im Repo gibt es **keinen** Code, der IG-verlinkte Pins anlegt (`grep`: nur `metricool_pinterest_pin.mjs` = Shop-Link + UTM `pinterest/social/metricool_pin`, Titel = Produktname, Pinnwand nach Warengruppe).
* Letzte 30 T: 111 Pins, 75 mit Instagram-Link (68 %), 36 Shop-Pins. Letzte 14 T: 75 Pins (54 Spiegel) → **36 Eindrücke zusammen**.
* Eindrücke je neuem Pin (Konto, «veröffentlichte Eindrücke» / Pins): Sep-Okt-Fenster 19,0 → Okt-Nov 9,7 → Nov-Dez **2,9**. Nach Erstellwoche: KW40 25/Pin, KW41 15, KW42 12, KW43 6,6, KW44 4, KW45 4,5, KW46 14, KW47 0,6, KW48 0,6, KW49 0,2.
* Konto-Eindrücke 30-T-Fenster: 38'330 (08.09.) → 48'477 → **10'886**; ausgehende Klicks 46 → 38 → **10**; Pin-Klicks 719 → 731 → 164; Merken 63 → 56 → 12. Ausgehende Klicks je 1'000 Eindrücke: 1,2 → 0,78 → 0,92 (stabil), der Verkehr folgt den Eindrücken. **Shopify bestätigt:** 10 Sitzungen mit Referrer Pinterest in 30 T = 10 ausgehende Klicks laut Pinterest.
* Woher die Eindrücke kommen: «veröffentlichte Eindrücke» (Pins der jeweiligen 30 Tage) 322 von 10'886 = **3 %**; die 468 Pins brachten 2 der 94 ausgehenden Klicks (08.09.–06.12.) = 2 %. Der Rest sind ältere Pins und der Katalog (58'685 aktive Produkte im Pinterest-Kanal; Sitzungen tragen `Pinterest/organic`, nicht unsere UTM). Der Absturz der Konto-Eindrücke begann am 16.09. (5–8k/Tag am 12.–15.09., danach < 1'400), **vor** dem ersten eigenen Pin (22.09.) — wahrscheinlich ein Start-Schub des Katalogs, kein Pin-Effekt.
* Hetzner-Pinner (Browser-Agent, 10 Pins/Tag geplant): `auftraege/_puls.json` letzter Lauf **03.11.2026 00:11 UTC** (34 Tage still); der Planer legt deshalb nichts mehr an (richtig). Alle aktuellen Pins kommen aus Metricool.
* Gut vorbereitet: Domain bestätigt (`p:domain_verify` 2× in `layout/theme.liquid`), Rich-Pin-Daten (`og:type`, `og:price:amount/currency`) in `snippets/meta-tags.liquid`. Pinterest-Profil öffentlich nicht lesbar (Bot-Sperre), Konto-Status daher **nicht** messbar: die tägliche Pinterest-Mail «Neuigkeiten von Pinterest» (Absender `pinbot@legal`, Text «Inhalte … die möglicherweise gegen die Community-Richtlinien verstossen») wurde am 01.12. abbestellt; der Thread ist für den Gmail-Konnektor gesperrt («sensitive»), Inhalt unbekannt.

### 1.6 Links und Betrieb

| Netz | Beschriftungen (30 T) mit Shop-Text | mit https-Link | mit UTM | «Link in Bio» | klickbar? |
|---|---:|---:|---:|---:|---|
| TikTok | 72/73 | 1 | 1 | 0 | nein (Bio-Feld fehlt) |
| IG-Reel | 27/28 | 0 | 0 | 22 | nein (Bio `luxestyle.ch/ig` → Kollektion «Aus TikTok und Instagram», 45 Produkte, gepflegt) |
| IG-Feed | 51/51 | 0 | 0 | 43 | nein |
| FB-Reel | 29/29 | **1** | 1 | 7 | Link steht als Text; erster Kommentar leer (`firstCommentText` überall leer) |
| YouTube-Short | 32/37 | 31 | 18 | 0 | Shorts-Beschreibungen seit 2023 nicht klickbar (Creator-Berichte, nicht selbst geprüft) |
| Pinterest | 102/111 | 36 | 35 | 61 | ja (nur die Shop-Pins) |

* Kurzlinks existieren: `/tt /ig /fb /yt /pin /th` → `/collections/aus-tiktok-und-instagram?utm_source=<netz>&utm_medium=bio&utm_campaign=profil` (Weiterleitungen, gelesen). Die Kollektion wird gepflegt (zuletzt 06.12. 22:21 UTC). Nutzung 2 Sitzungen in 180 T: **nicht die Seite ist der Engpass, sondern der fehlende Klick.**
* Autopilot-Log heute: «Reel fällig (Metricool, Instagram + Facebook)» alle 15 min, **5 von 5 Versuchen (06:39–07:39 UTC) ohne Post**: «Gemini-Jury: Groq-Tageskontingent leer», «VORLAUF: 0 Slots geplant». Metricool-Planer 07.–14.12.: 3 Einträge, alle heute (TikTok 07:05 veröffentlicht, YouTube 08:05 veröffentlicht, TikTok 10:05 offen); für 08.–14.12. **nichts vorgeplant**. Bekannter Punkt (KUNDEN-HOLEN §6, Aufgabe #72), keine neue Ursache.
* Instagram-Feed hält das Bild-Verbot ein: letztes Einzelbild 01.12. 17:33 (Metricool-Zeit), danach nur Karussells.

## 2. Antworten auf die Fragen des Winkels

**(a) Reichweite/Klicks je Netz, Ausreisser:** Tabelle 1.3. Klicks gibt es nur bei Pinterest (10 ausgehend/30 T); TikTok, Instagram und YouTube liefern keine Link-Klick-Zahl (Metricool: «deprecated»). Ausreisser gibt es organisch nicht: bester TikTok-Beitrag 279 Aufrufe; die drei grossen Zahlen sind bezahlt. Relativ am besten: Küchen-/Technik-Gadgets um 10 und 18 Uhr (YouTube 560–574, IG 455).

**(b) Wohin führen die Links, warum «direkt»?** Siehe 1.6 und 1.2. Der Verkehr ist nicht «versteckt social»: 66 % von «direkt» ist ChatGPT mit UTM; der Rest (23 % aller Sitzungen) korreliert nicht mit den Beiträgen. UTM kann nur dort zuordnen, wo ein Link angeklickt wird; die Plattformen erlauben das bei TikTok (unter 1'000 Follower, ausser eventuell Business-Konto), Instagram-Beschriftung und YouTube-Shorts nicht. Eine Link-in-Bio-Seite gibt es schon (45 Produkte). Sichere Zuordnung bliebe nur über Kanal-Rabattcodes oder eine Frage nach dem Kauf — bei < 1 Social-Bestellung pro Monat ohne Nutzen (siehe 4).

**(c) Pinterest:** Was ihn verdoppeln würde, ist **nicht** das Posten: 3 % der Eindrücke kommen von neuen Pins, 98 % der Klicks nicht von unseren Pins. Die zwei Hebel, die man selbst anfassen kann, sind (1) die Spiegel-Pins mit Instagram-Link abstellen und (2) prüfen, ob das Konto eingeschränkt ist (Eindrücke je neuem Pin 0,2–0,6 sind ungewöhnlich tief; nicht beweisbar). Selbst der Oktober-Stand (48'477 Eindrücke, 38 Klicks) wäre bei der Kaufquote 0,76 % nur 0,3 Kunden/Monat wert.

**(d) Bewährt / gescheitert:** Bewährt hat sich *nichts, was Kunden brachte*. Reichweite: TikTok (Median ~250) vor YouTube (72–126) vor Instagram-Reel (63–86). Gescheitert: eigene Pinterest-Pins (468 → 2 Klicks), Facebook (8 Follower, Reel-Median 90 → 14), Bild-Beiträge (A/B-Median-Score laut `SOCIAL-LERNEN.md`: TikTok 240 gegen 278, Instagram 19 gegen 43, YouTube 41 gegen 156; nur Facebook 90 gegen 11 umgekehrt; vom Betreiber am 01.12. abgestellt), Spark-Ads-Test Oktober (626 TikTok-Anzeigen-Sitzungen, 4 Warenkörbe, 0 Käufe), Reels/Videos ohne Link (TikTok 0 Sitzungen). Betreiber-Regeln beachtet (nur Video/Karussell/Pins, keine Creator/Gesichter, Kadenz nicht angezogen).

## 3. Massnahmen (nach Nutzen geordnet; alle klein)

Rechenregel: Kunden = zusätzliche Sitzungen × Kaufquote. Gemessene Quote aller Besucher 0,76 % (10 von 1'319, 30 T); für Social selbst ist sie **0 von 4'286** (obere 95-%-Grenze nach Dreierregel 0,07 %, Schweiz 0,16 %). Die 0,76 % sind für Social also ein **optimistischer** Ansatz.

### social-1 · Pinterest: Instagram-Auto-Publish abstellen, Konto-Status prüfen, danach Shop-Pins mit Frist testen
* **Betreiber (3 Min., am PC):** pinterest.com → Profilbild → *Einstellungen* → *Inhalte importieren* → neben Instagram *Verwalten* → Auto-Publish ausschalten. Danach (selber Bereich) *Kontoschutz/Meldungen und Verstösse* ansehen: Gibt es entfernte oder eingeschränkte Pins? Antwort in einer Zeile an die Sitzung (z. B. «keine Einträge» oder Text).
* **Sitzung (ca. 1 h, nach dem Ja):** Metricool-Pins weiter über `metricool_pinterest_pin.mjs` (Shop-Link, Titel, UTM, Pinnwand nach Warengruppe); Gesamt-Takt gleich lassen (≈ 3–4 Pins/Tag heute, davon 2,5 Spiegel; ersatzweise Shop-Pins im Vorlauf statt Spiegel); Zählzeile «PINTEREST: Shop-Pins x/y, Eindrücke je Pin (7 T)» in die Ampel.
* **Rechenweg:** heute 111 neue Pins/30 T → 322 Eindrücke (2,9/Pin). Ziel = Stand KW40 (25/Pin): 111 × 25 = 2'775 Eindrücke × 0,92 Klicks/1'000 = 2,6 Klicks/30 T × 0,76 % = **0,02 Kunden/Monat**; Obergrenze (Konto wieder bei 48'477 Eindrücken → 38 Klicks) **0,3 Kunden/Monat**.
* **Messung danach (21.12.):** Eindrücke je neuem Shop-Pin in den ersten 7 Tagen ≥ 25 (Metricool `posts/pinterest`); Shopify-Sitzungen `utm_source=pinterest` ≥ 10/30 T; Spiegel-Pins 0. **Abbruch:** < 5 Eindrücke je Pin nach 14 Tagen → Pinning pausieren und Konto-Prüfung beim Betreiber.
* Risiko niedrig, umkehrbar (Auto-Publish jederzeit wieder an). Grenze der Aussage: Ursache «Pinterest-Auto-Publish» folgt aus 273/283 Treffern + Pinterest-Hilfe, in der Pinterest-Oberfläche selbst nicht gesehen.

### social-2 · TikTok: Website-Feld über ein Business-Konto testen (nur Betreiber, 3 Min.)
* **Schritte:** TikTok-App → Profil → ☰ → *Einstellungen und Datenschutz* → *Konto* → *Zu Business-Konto wechseln* (Kategorie «Einzelhandel») → *Profil bearbeiten* → falls das Feld **Website** erscheint: `https://luxestyle.ch/tt` eintragen (Kurzlink mit UTM existiert). Erscheint es nicht (Grenze 1'000 Follower), wieder *Zu persönlichem Konto wechseln* — nichts verloren. (Drittquellen: «bei vielen Business-Konten ohne Mindestzahl, nicht garantiert».) Danach in Metricool prüfen, dass TikTok «verbunden» bleibt.
* **Rechenweg:** 62 Profilaufrufe/30 T × 10 % Klickquote (**Annahme, kein Messwert**) = 6 Sitzungen × 0,76 % = **0,05 Kunden/Monat**.
* **Messung danach (21.12.):** `FROM sessions … WHERE utm_source='tiktok' AND utm_medium='bio'` ≥ 5 in 14 Tagen. Risiko niedrig–mittel (Business-Konto: nur «Commercial Music Library», bei uns ohnehin Standard; Metricool-Verbindung prüfen), umkehrbar.

### social-3 · Lernschleife von bezahlten Aufrufen bereinigen und eine Zeile «SOCIAL→SHOP» ergänzen (Sitzung, ≈ 1,5 h, 0 direkte Kunden)
* `automation/social_lernen.mjs`: Beiträge der Spark-Ads-Videos (Kampagne `lernen-okt26`, Beiträge vom 30.09.) aus Score und Gewichten ausnehmen; Ø Sehdauer (TikTok `averageTimeWatched`, IG `averageWatchTime`) als zweite Kennzahl neben den Aufrufen speichern.
* Aufseher-Zeile (wöchentlich): Sitzungen Verweis «social» nur Schweiz, `pinterest/social`, `tiktok/bio`, `instagram/bio`; Regel im Text: «kein Ausbau, solange 0 Käufe in 180 Tagen».
* **Nutzen:** Entscheidungen (Themen «mode»/Hooks) beruhen nicht mehr auf bezahlter Reichweite; kein Kundeneffekt. **Messung danach:** `_lernen.json` «Stärkste 5» ohne die drei Videos; Zeile erscheint in der Keepalive-Ausgabe.

### social-4 · Facebook-Reels: Shop-Link mit UTM als erster Kommentar (Sitzung, ≈ 0,5 h; Wirkung ≈ 0)
* 28 von 29 Facebook-Reels haben keinen klickbaren Link (nur Text), `firstCommentText` ist bei allen Metricool-Einträgen leer; Journal 22.09.: Links in Facebook-Kommentaren sind klickbar. `lib/fb_text.mjs` kennt das Muster (UTM `facebook/organic_social`).
* **Rechenweg:** Facebook-Verweis 11 Sitzungen/30 T (8 Schweiz), 0 Warenkörbe in 878 Schweizer Sitzungen/180 T → selbst bei Verdoppelung < 0,02 Kunden/Monat. Nur wegen «push überall sauber»; zuletzt einplanen.

**Summe:** ≈ 0,02 + 0,05 + 0 + 0 → **≈ 0,1 Kunden/Monat**, Obergrenze 0,4 (Pinterest-Rückkehr auf Oktober-Stand + TikTok-Link). Zum Vergleich (30 T): ChatGPT 649 Sitzungen → 5 Käufe (0,77 %), Google `product_sync` 41 → 1, direkte Startseite (90 T) 170 → 5.

## 4. Verworfen / nicht empfohlen

* **Mehr Beiträge oder höhere Kadenz** — Betreiber-Regel (Kadenz nicht anziehen) und Datenlage: 468 Pins → 2 Klicks; TikTok bleibt bei ~250 Aufrufen je Video, egal wie viele.
* **Creator-Anfragen, Gesichts-/Handyvideos** — Betreiber 06.10. («1 nein 2 nein»).
* **Spark Ads auf die besten organischen Videos wiederholen** — Okt-Test 626 Sitzungen, 4 Warenkörbe, 0 Käufe; gehört in den Winkel «bezahlt» und ist ein Budget-Entscheid.
* **Kanal-Rabattcodes (TT10/IG10) zur Zuordnung** — bei < 1 Social-Bestellung/Monat dauert die Auswertung Monate und verwässert die Marge.
* **Video auf Produktseiten als Hebel** — nicht prüfbar: von den 160 meistbesuchten Produkt-Landeseiten (Schweiz, 90 T) tragen nur 6 ein Video (Warenkorb-Quote 2,2 % gegen 4,6 %, n zu klein, verwechselt mit Quelle).
* **Neue Link-in-Bio-Seite** — existiert (`/tt /ig …` + Kollektion mit 45 Produkten); Nutzung 2 Sitzungen/180 T.
* **Pinterest-Katalog weiter polieren** — Journal 17.09.: kein Engpass (58'685 Produkte ausgeliefert).
* **TikTok-Such-SEO (Suchanteil 0,02 %)** — als Test denkbar, aber ohne Beleg für Käufe; keine Kundenerwartung.
* **Hashtag-/Hook-Feinschliff nach `SOCIAL-LERNEN.md`** — bei Median ~250 Aufrufen und n < 10 je Hook ist der Unterschied Rauschen.

## 5. Reproduktion (alle lesend)

* ShopifyQL über `kaufwille_zeile.gql`: `FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout WHERE human_or_bot_session = 'human' [AND referrer_source = 'social'] [AND session_country = 'Switzerland'] GROUP BY referrer_source|referrer_name|utm_source,utm_medium|landing_page_type SINCE -30d|-180d UNTIL today`; Wochen-/Monatsreihen mit `TIMESERIES week|month|day`. Ländername ist `Switzerland`, nicht `CH`.
* Bestellungen: Admin-API `orders(first:40, query:"created_at:>=2026-10-01"){ customerJourneySummary{ firstVisit{source utmParameters{source}} lastVisit{…} } }`.
* Metricool: Konnektor `getAnalyticsDataByMetrics` (Pinterest `PIEV01/02/04/05/06/07/09/11/14/15`, TikTok `TKEV01/07/08/09/12`, Instagram `IGEV01/05/06/43`, Facebook `FBEV03/16/17/49`, YouTube `YTEV01/02/05`), `getScheduledPosts`, `getBestTimeToPostByNetwork`; REST-GET `https://app.metricool.com/api/v2/analytics/{posts/pinterest|posts/tiktok|reels/instagram|posts/instagram|reels/facebook|posts/youtube}` mit Kopf `X-Mc-Auth` (Schlüssel aus der Umgebung, nie ausgeben).
* Weiterleitungen `urlRedirects(query:"path:/tt")`; Kollektion `collectionByHandle("aus-tiktok-und-instagram")`; Kanäle `productsCount(query:"status:active AND publication_ids:302994456961")` (Pinterest 58'685, TikTok 58'685, Meta 58'685, Google 24'230, Shop 58'876, Onlineshop 58'918).
* Log: `/tmp/social_autopilot.log` (letzte 40 Zeilen), `auftraege/_puls.json`.

## 6. Grenzen der Aussage

* 30 Tage = 10 Käufe im ganzen Shop; «0 von 4'286» ist belastbar, jede Aussage über einzelne Wochen nicht.
* Shop-App-Bestellungen (7 seit 01.10.) haben keine Reisedaten; Eigen-/Testbestellungen stecken in den 26 Web-Bestellungen.
* Instagram/TikTok/YouTube liefern keine Link-Klick-Zahlen; «Profilaufrufe» (TikTok) sind das einzige Vorstufenmass.
* Pinterest-Konto-Status und die Herkunft des Spiegels sind nicht in der Oberfläche gesehen (kein Login möglich).
* «Klickquote 10 %» in social-2 ist eine Annahme zur Grössenordnung, kein Messwert.
