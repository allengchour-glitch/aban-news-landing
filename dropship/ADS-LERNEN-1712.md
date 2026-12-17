# Ads: von den Besten lernen (17.12.2026)

Auftrag des Betreibers: «lerne von beste für ads». Ich habe nur gelesen. Am Shop und an den Werbekonten ist nichts geändert, Geld wurde keines ausgegeben.

**Quellen:** vier Recherchen vom 17.12.2026 und Live-Daten aus Shopify.
- Meta-Werbebibliothek CH über HYPD `meta_ad_library_search`, 7 Abfragen.
- vidIQ `vidiq_instagram_tiktok_outlier_search` (4 Abfragen) und `vidiq_tiktok_trending_sound_search`.
- Google über HYPD: `shopping_top_products`, `serp_results`, `ads_transparency_advertiser` und `merchant_center_get_price_competitiveness` (Konto 5797470070).
- Hilfeseiten der Plattformen und Studien (URLs bei den Belegen).
- Shopify Admin GraphQL `products(query: …)`: Preise, Varianten und Medientypen der drei Topprodukte, gelesen am 17.12.

**Kennzeichnung:** **GEMESSEN** = selbst abgefragt. **QUELLE** = eine fremde Angabe, nicht nachgeprüft. **SETZUNG** = meine Empfehlung.

---

## 0. Live-Stand der drei Produkte (GEMESSEN, Shopify 17.12.)

| Produkt | Handle | Preis | Medien | Video | Hinweis |
|---|---|---|---|---|---|
| Rizinusöl-Wickel wiederverwendbar · Bauch & Nacken | `rizinusol-wickel-wiederverwendbar-bauch-nacken` | Einzelwickel CHF 16.90–17.90, **Set Bauch + Nacken CHF 22.90**, Nackenwickel CHF 16.90; **4 Farben** Khaki/Weiss/Rosa/Schwarz (Schwarz nur Klett/Set/Nacken), Verschluss Klett/Knöpfe/Gummiband; 22 Varianten | 31 | **nein**, nur Bilder | **Rizinusöl ist NICHT enthalten** (steht so auf der Seite). Material laut Seite nur «Stoff». Mengenrabatt `mengenrabatt-a` = ab 2 Stück 5 %, ab 3 Stück 10 % (`HYPD-MESSUNG-1612.md`). Ohne Streichpreis |
| Kristallspitzen-Set 8-teilig in Holzbox | `kristallspitzen-set-8-teilig-holzbox` | CHF 29.90, eine Variante | 5 | **nein** | Handkuratiert. Steine laut Seite: Rosenquarz, Tigerauge, Citrin, Aventurin, Lapislazuli, Amethyst, Bergkristall, Obsidian; Set ca. 220 g; «als Dekoration gedacht». SEO-Text am 17.12. geprüft: kein «Heilstein» mehr. ⚠️ SKU heisst noch `LX-23-KRISTALL-SET-3-TEILIG` (vgl. #1020) — vor dem Einsatz Lieferanten-Artikel gegen «8-teilig» prüfen. Tag `swiss-brand`: in Werbung **kein** «Swiss/Schweizer Marke» |
| Herren-Uhr mit Automatikwerk | `herren-uhr-mit-automatikwerk-614000` | CHF 43.90, 4 Farben (Goldweiss, Goldschwarz, Goldblau, Silberweiss) | 8 | **nein** | Seite am 16.12. überarbeitet (`UHREN-SEITEN-1612.md`): 3 ATM = spritzwassergeschützt, 30 Tage Rückgabe |
| Armbanduhr «Rettangolo» – Rechteckig, Unisex | `armbanduhr-rettangolo-rechteckig-unisex` | CHF 17.90, 6 Farbvarianten | 10 | **ja, 1 Video** | Die einzige Uhr mit eigenem Video (siehe auch `ADS-TESTS-0512.md` §4) |

**Folge:** Von den drei Topprodukten hat keines ein eigenes Video. Für Video-Werbemittel heisst das: CJ-Produktvideo holen (`cj_video_reel_engine.mjs` über die pid in der SKU) oder aus den Fotos schneiden (`automation/reel/anzeige_bauen.py`, `fotos_reel.py`). Karussells gehen sofort, die Bilder sind da.

---

## 1. Die 10 stärksten Muster der Besten

**1. Ein Neugier-Hook, 10–21 s, Text auf dem Bild, ohne Gesicht und ohne Stimme.**
- Die am längsten laufenden Schmuck-Videos in CH haben einen Satz als Bildtext und sofort eine Großaufnahme des Produkts.
  - Takumiya: 129 Tage, 18–21 s, «DEIN VORNAME AUF JAPANISCH», ID 4114969895468307.
  - Free Vibes: 123 Tage, 10–17 s, ID 2043613469878157.
  - Candychristy: 90 Tage, 13 s, ID 1030363580033996.
- GEMESSEN über die Meta-Werbebibliothek. Für CH gibt Meta keine Ausgaben an; eine lange Laufzeit ist ein Signal, kein Beweis.
- ⚠️ PRÜFER: Drei handverlesene Beispiele, keine Stichprobe. «Ohne Gesicht und ohne Stimme» deckt sich zufällig mit unseren Hausregeln; dass gerade DAS den Erfolg trägt, ist nicht belegt.

**2. Hand-Reveal in Sekunde 0. Im ersten Bild steht das Produkt, nie ein Logo.**
- ⚠️ PRÜFER: Die drei Reels sind vidIQ-«Outlier» = ORGANISCHE Posts, keine Anzeigen; Outlier-Faktor sagt nichts über Kaufwirkung. Belegt ist nur die Google-ABCD-Empfehlung (QUELLE). Für uns: nur machbar, wenn ein CJ-Lieferantenvideo diese Szene enthält — eigene Hand-/Handyvideos hat der Betreiber am 06.10. abgelehnt, und wir haben die Ware nicht im Haus.
- Das Produkt kommt aus der Tasche, dem Seidenpapier oder der Box.
  - @benlydesignwatch: 514.7K Aufrufe, 127.7× Median, https://www.instagram.com/reel/Dek4PQ5gdFm
  - @lalaofhearts: 906K, 47.5×, https://www.instagram.com/reel/Dgx_n49yyxg
  - @user4509826819394: 483.3K, 1174.5×, 7 s, https://www.tiktok.com/@user4509826819394/video/7713914734646693133
- Google empfiehlt dasselbe: mitten in der Handlung oder mit einer Nahaufnahme einsteigen (ABCD-Regeln, https://support.google.com/google-ads/answer/14783551). QUELLE.

**3. Makro mit Echt-Ton (ASMR) statt Stimme.**
- Das Klicken der Faltschliesse, Papierrascheln, Deckel.
  - @time.erernalivy: 445.9K, 89.2×, https://www.instagram.com/reel/DdgJpVEp6x_
  - @its.so.honey: 1.8M, 147.3×, https://www.instagram.com/reel/DfHAuvjNHzW
- Bei Uhren funktionieren 3–5 Makro-Details, danach die Uhr am Handgelenk (@watch.luca, 35 s, 23.2×).
- ⚠️ PRÜFER: UNBELEGT als Werbemuster — nur organische Outlier, und «funktionieren» ist aus einem einzigen Beispiel geschlossen. Echt-Ton setzt eigenes Filmen voraus (nicht erlaubt/nicht möglich); CJ-Videos haben meist Musik statt Originalton. Nur verwenden, wenn der CJ-Clip den Ton mitbringt.

**4. Der Empfänger des Geschenks als Hook.**
- Beispiele: «Das perfekte Weihnachtsgeschenk für Mama gibt's ni–» (@herheateds, 863K, https://www.instagram.com/reel/Df4vg8Fq9FR) und «für Mama oder deine bessere Hälfte» (Candychristy, Meta 90 Tage).
- In der Suche: Monsterzeug «Top 100: Originelle Weihnachtsgeschenke für Frauen», Pfad /geschenke/frauen (Creative CR12421054456643190785, aktiv seit 05/2024).

**5. Set-Listicle: Teil für Teil.**
- Der Name des Teils steht als Text im Bild, danach 1–2 s Handhabung (@blushbodylounge, 144.9K, 45.6×, https://www.instagram.com/reel/DgI-ySNSbAV).
- Laut vidIQ zeigen 39 % der Videos zum Trend-Sound «original sound» (sundayeveninginc) ein Produkt-Set Teil für Teil.
- Seifenfreund wirbt für Rizinusöl nur mit Inhaltsstoffen und Anwendung, 202 Tage (Meta-ID 1877627146256672).
- ⚠️ PRÜFER: Die 39 % sind eine vidIQ-Zahl über ORGANISCHE Videos zu einem Sound (QUELLE, nicht nachgeprüft). Seifenfreund steht in §4 zugleich als Negativbeispiel («wirkend»-Häkchen, Anzeige 1690368188754549) — nur die Anzeige 1877627146256672 taugt als Vorbild, und auch die nur nach eigener Sichtung.

**6. Katalog-Karussell: eine Karte pro Produkt mit eigener Schlagzeile und Preis.**
- Traum von Rose: 190 Tage, 6 Karten (4694515527498909).
- Etsy: Preis in jeder Linkbeschreibung (1136940728783521).
- Mon Chouchou: Titel und Mass als Schlagzeile (3753937974755455).
- Das passt zu unserer Karussell-Regel und zur breiten Auswahl.

**7. Das Schweizer Vertrauenspaket steht in Schlagzeile und Linkbeschreibung, nicht im Video.**
- «CHF 24.90 · Gratisversand in der Schweiz» (Alltagswelt 1823865785574828).
- «Sichere Zahlung mit TWINT 🇨🇭» als Schlagzeile (Swiss Ready 1804004444047613).
- «Lieferung in die Schweiz und nach Liechtenstein» (Atlantic Watch 1171699159092814).
- In der Google-Suche wirbt Monsterzeug mit Verkäufer-Sternen «4,2★ (2.199)» und «Mehr als 100 Tage Rückgabe» (CR04682439462825754625), uhrentick.ch mit «Schweizer Händler aus Basel. 14 Tage Rückgaberecht» (CR05936507962649477121).

**8. Dieselbe Botschaft in mehreren Varianten.**
- Takumiya: 4 Videos in 4 Sprachen (DE/FR/IT/EN) in einer Anzeige.
- Swiss Ready: dasselbe Angebot mit 3 Hooks.
- Seifenfreund: mehrere Winkel zum selben Produkt.
- Meta selbst rät zu einer «grossen Vielfalt unterschiedlicher Creatives», ohne feste Zahl (https://www.facebook.com/business/help/1362234537597370). QUELLE.

**9. Angebot mit Mengenstaffel und einer echten Frist statt «NUR HEUTE».**
- Mengenstaffel: Seifenfreund «2 kaufen + 1 gratis» (1690368188754549); Swiss Ready 1/2/3 Stück für CHF 44.90 / 77.90 / 110.90.
- Frist mit Datum: Oykami «Bestellschluss für Weihnachten: 22.12., 11 Uhr» (1712741747086249); Mon Chouchou «Bestellen bis 21. Dezember».
- Laut Baymard stocken Testpersonen, wenn sie eine Versandgeschwindigkeit selbst in ein Datum umrechnen müssen; ein Lieferdatum hilft vor allem bei Geschenken (https://baymard.com/research-articles/shipping-speed-vs-delivery-date). Laut Stord wollen 58 % vor dem Kauf ein konkretes Datum (https://www.stord.com/mystery-shopping-2025, Anbieter mit Eigeninteresse). QUELLE.

**10. Shopping-Titel nach der Formel «Suchwort + Set/Stückzahl + Material/Merkmal + Grösse/Menge», und Werbung nur für konkurrenzfähige Angebote.**
- Titel-Beispiele aus «rizinusöl wickel» CH: Vitalogen «Bio Rizinusöl Wickel, Bauchwickel Set …» auf Platz 1–2, Herbano «Rizinusöl Wickel-Set» CHF 59.90 auf Platz 3, techstudio CHF 89.
- Die Uhren-Gewinner nennen Werk, Material, Wasserdichte und Armband; Markenuhren haben fast immer 5 Bilder und Sterne.
- Unsere Preise: Median beim **1,50-fachen** des CH-Benchmarks, nur 8 von 250 Angeboten liegen darunter oder gleichauf. Die einzige gemeldete Uhr («Männliche Multifunktionsuhr Silber/Blau», 27.90 bei 26.63) liegt bei 1,05. GEMESSEN mit `merchant_center_get_price_competitiveness`, erste Seite.
  - ⚠️ PRÜFER: Die vollständige Messung (alle 4 Seiten, 468 Angebote) steht in `PREIS-BENCHMARK-1612.md`: 343 über Faktor 1,25, nur 8 Varianten senkbar. Diese Zahl ist massgeblich, nicht die erste Seite.
- SETZUNG (nicht belegt): Bei einem Median von 1,5 gewinnt Shopping-Werbung kaum Klicks/Käufe. Der Preis wirkt auf Klick- und Kaufquote, nicht direkt aufs Gebot.

**Dazu ein Befund zur Auktion:** Für «geschenk für frauen», «herrenuhr kaufen» und «schmuck online kaufen schweiz» lief zur Abfragezeit keine einzige Textanzeige (`serp_results` mit Anzeigen-Filter: `noAds: true`; nachts UTC, Desktop). Die Auktion ist dünn. Wir verlieren nicht am Gebot, sondern am Angebot und an der Messung.
- ⚠️ PRÜFER: ÜBERDEHNT. Drei Abfragen, einmal, nachts UTC, Desktop, von einem Rechenzentrum aus — das zeigt nicht, wie die Auktion tagsüber auf dem Handy aussieht. «Dünn» und «wir verlieren nicht am Gebot» sind SETZUNG, keine Messung; der Uhrentest 05.12. lieferte bei Gebot 0.30 kaum aus (`ADS-TESTS-0512.md`, Einordnung des Microsoft-Tests: «Hauptursache sehr wahrscheinlich das Gebot 0.30»).

---

## 2. Übertragung auf LuxeStyle: 6 Werbemittel-Skripte

Gemeinsame Regeln für alle sechs:
- **Format:** 1080×1920, kein Voiceover, Text per PIL über `reel/overlay.py`, Hook höchstens 24 Zeichen in der Zone y 300–420 (`anzeige_bauen.py`), Musik aus `automation/music/` ohne die gesperrten Titel.
- **Material (PRÜFER):** Alle Bildspalten unten sind nur aus **CJ-Lieferantenvideos oder Shopfotos** zu bauen. Kein eigenes Filmen (Betreiber 06.10. «keine eigenen Gesichts-/Handyvideos»; Ware liegt nicht bei uns). Wo eine Szene im CJ-Clip fehlt → Foto mit Zoom (Ken Burns), «Hände»/«Klick-Ton» entfallen dann.
- **Schlusskarte immer:** Produkt, **Live-Preis**, «TWINT · Klarna · Karte», «Gratisversand in der Schweiz ab CHF 50», **«Lieferung 10–20 Werktage»**, luxestyle.ch. (PRÜFER: korrigiert — Liechtenstein kostet CHF 14.90 ohne Gratisversand und braucht 15–45 Tage, Versandrichtlinie 17.12.; «CH & LI» darf nicht neben «gratis» stehen. Gratis gilt nach Abzug von Rabatten.)
- **Schlagzeile und Linkbeschreibung** (Muster 7) zum Beispiel: «CHF 22.90 · TWINT & Klarna · Gratisversand CH ab CHF 50».
- **Ehrliche Frist (Muster 9), SETZUNG:**
  - Weihnachten 2026 ist bei 10–20 Werktagen nicht mehr zu schaffen. **Keine Weihnachtsfrist werben.**
  - Valentinstag (So 14.02.2027): 20 Werktage vor Fr 12.02. ergeben **Bestellschluss Mi 13.01.2027** (1 Tag Puffer). (PRÜFER nachgezählt: 14.01.–12.02. = 22 Werktage, passt.)
  - Muttertag (So 09.05.2027): Bestellschluss etwa **Di 06.04.2027** (Ostern 26.–29.03. mitgerechnet; PRÜFER: Auffahrt Do 06.05.2027 ist auch frei, mit ihm bleiben 22 Werktage bis Fr 07.05., passt).
  - PRÜFER: Die 10–20 Werktage sind laut Versandrichtlinie «Richtwerte, keine garantierten Zustelltermine». In Anzeigen darum «Bestellempfehlung bis …», nie «kommt garantiert an». Nur für Lieferungen in die Schweiz (LI 15–45 Tage).
  - Die Daten vor dem Einsatz gegen die Werktagsregel im Shop prüfen.

### 2.1 Rizinusöl-Wickel (CHF 16.90 einzeln, CHF 22.90 Set Bauch + Nacken)

Keine Heilversprechen: Werbung nur mit Inhalt und Anwendung. Kein «entgiftet», «Lymphe», «gegen Blähungen», «Haarausfall», «Detox», «entspannt», «Verdauung», «Leber», «Schlaf», «Wohlbefinden» oder Ähnliches — auch nicht als Frage oder Emoji. **Pflicht in jeder Rizinus-Anzeige: «Rizinusöl nicht enthalten»** (steht so auf der Produktseite; ohne den Satz ist der Preis gegen Sets mit Öl irreführend). Keine Körperpartie am Menschen zeigen (Bauch/Nacken) — das liest Meta schnell als Gesundheits-/Körperbild-Werbung (SETZUNG).

**A · Video 15 s, «Set Teil für Teil» (Muster 2 + 5 + 3)**

| Sekunde | Bild | Text-Overlay |
|---|---|---|
| 0,0–1,5 | Hände ziehen den gefalteten Wickel aus der Verpackung, Makro auf den Stoff | **«Was im Set steckt 👇»** |
| 1,5–4,0 | Bauchwickel ausgebreitet, Hand zeigt die Klett- bzw. Knopfleiste | «1 · Bauchwickel 24 × 48 cm – Klett, Knöpfe oder Gummiband» |
| 4,0–6,5 | Nackenwickel flach ausgelegt (keine Büste/kein Körper) | «2 · Nackenwickel» |
| 6,5–9,0 | Makro Stoff und Naht, Wickel wird gefaltet | «Wiederverwendbar · 4 Farben · ohne Öl» (Materialangabe über «Stoff» hinaus nur mit CJ-Beleg) |
| 9,0–12,0 | Beide Teile nebeneinander, langsamer Zoom | «Set Bauch + Nacken · CHF 22.90» |
| 12,0–15,0 | Schlusskarte | «TWINT · Klarna · Gratisversand ab CHF 50 · Lieferung 10–20 Werktage» |

- **Hook:** «Was im Set steckt 👇». Varianten zum Testen (Muster 8): «Bauch + Nacken in einem Set», FR «Ce que contient le set 👇».
- **Angebot:** Set CHF 22.90; Mengenrabatt `mengenrabatt-a` = ab 2 Stück 5 %, ab 3 Stück 10 % (vor dem Einsatz im Shop gegenlesen). Das Set ist EIN Artikel, zählt also nicht als «2 Stück».
- **CTA:** «Set ansehen» (Meta: «Jetzt einkaufen»).
- **Ton:** ruhige Musik aus `automation/music/` (Stoffgeräusche nur, wenn der CJ-Clip sie mitbringt), Loop: das letzte Bild führt zum ersten zurück.
- **Material:** Bisher kein Video, daher erst CJ-Video über die pid prüfen. Ohne Video: ein Foto-Reel aus den 31 Bildern (Ken Burns).

**B · Karussell, 5 Karten, «Welche Ausführung?» (Muster 6)**
1. Hauptbild des Sets, Schlagzeile «Rizinusöl-Wickel · Bauch & Nacken», Linkbeschreibung «ab CHF 16.90 · ohne Öl · TWINT & Klarna».
2. Bauchwickel mit Klett, «Bauchwickel Klett · CHF 16.90».
3. Bauchwickel mit Knöpfen, «Bauchwickel Knöpfe · CHF 17.90».
4. Set Bauch + Nacken, «Set Bauch + Nacken · CHF 22.90».
5. Vertrauenskarte (Grafik mit Text): «Gratisversand CH ab CHF 50 · Lieferung 10–20 Werktage · TWINT/Klarna».

Text zur Anzeige: «Wiederverwendbarer Wickel aus Stoff für deine Rizinusöl-Routine, in vier Farben. Rizinusöl ist nicht enthalten. Versand aus dem Lieferantenlager, Lieferung in 10–20 Werktagen.»

### 2.2 Uhren: Herren-Uhr mit Automatikwerk (CHF 43.90) und «Rettangolo» (CHF 17.90, mit Video)

Nicht erlaubt: «wasserdicht» (belegt sind nur 3 ATM, also spritzwassergeschützt), «Swiss/Schweizer Uhr», Fremdmarken.

**A · Video 12 s, «Makro + Klick» (Muster 2 + 3)**

| Sekunde | Bild | Text-Overlay |
|---|---|---|
| 0,0–1,0 | Uhr in Nahaufnahme (aus CJ-Clip; sonst Foto-Schnitt mit Zoom — kein eigenes Filmen) | **«Ohne Batterie. ⚙️»** |
| 1,0–3,5 | Makro Zifferblatt mit Datumsfenster | «Automatikwerk · Datumsfenster» |
| 3,5–6,0 | Makro Armband und Schliesse (Klick-Ton nur, wenn im CJ-Clip) | «Gehärtetes Mineralglas · Edelstahlarmband» (beides auf der Seite belegt) |
| 6,0–8,5 | 4 Farben im harten Schnitt (je 0,6 s) | «4 Farben · CHF 43.90» |
| 8,5–12,0 | Schlusskarte | «30 Tage Rückgabe · TWINT · Klarna · Lieferung 10–20 Werktage» (Rückgabe: Rücksendekosten trägt die Kundin — nie «gratis zurück» schreiben) |

- **Hook:** «Ohne Batterie. ⚙️». Variante «Läuft, solange du sie trägst». Die Aussage «liegt sie länger, bleibt sie stehen» gehört ehrlich auf die Produktseite, steht dort schon und kommt nicht in die Anzeige.
- **Angebot:** CHF 43.90, ohne künstlichen Streichpreis.
- **CTA:** «Farbe wählen».
- **Material:** Die Automatik-Uhr hat kein Video, also Foto-Schnitt mit `anzeige_bauen.py` (Intro mit drei harten Fotoschnitten) oder CJ-Video. Die «Rettangolo» hat ein Video, das reicht für eine zweite Fassung mit demselben Aufbau («Rechteckig. Unisex.» · CHF 17.90).

**B · Karussell «Uhren unter CHF 50», 6 Karten (Muster 6 + 4)**
1. Automatik Goldschwarz am Handgelenk, falls ein Bild das hergibt, «Automatik · CHF 43.90».
2. Automatik Silberweiss, «Automatik Silberweiss · CHF 43.90».
3. «Rettangolo», «Rechteckig, unisex · CHF 17.90».
4. Herren Automatikuhr Skelettiert, «Skelett-Automatik · CHF 39.90».
5. Retro Classic Skelett-Automatik, «Retro Skelett · CHF 23.90».
6. Vertrauenskarte: «30 Tage Rückgabe · TWINT & Klarna · CH & LI · 10–20 Werktage».

- Anzeigentext mit Empfänger-Hook (Muster 4), erst ab dem 01.01. für Valentinstag einsetzen: «Geschenk für ihn bis CHF 50 – für den Valentinstag am besten bis 13. Januar bestellen (Lieferung in die Schweiz 10–20 Werktage).» (PRÜFER: «damit es da ist» war ein Zustellversprechen, das die Versandrichtlinie nicht gibt.)
- Vor dem Einsatz alle Preise **live** aus Shopify lesen. Die Uhren mit Faktor über 1,25 gegen den Benchmark weglassen (`PREIS-BENCHMARK-1612.md`).

### 2.3 Kristallspitzen-Set 8-teilig in Holzbox (CHF 29.90)

Nicht erlaubt: «Heilstein», «Energie», «Chakra», «zieht Geld an». Das Gegenbeispiel aus der Werbebibliothek: Kristall-Seelen 1280733593794468.

**A · Video 14 s, «Auspacken aus der Holzbox» (Muster 2 + 5)**

| Sekunde | Bild | Text-Overlay |
|---|---|---|
| 0,0–1,5 | Box offen von oben (aus CJ-Clip oder Foto mit Zoom; «Deckel hebt sich» nur, wenn ein Lieferantenclip das zeigt) | **«8 Steine. 1 Holzbox.»** |
| 1,5–8,0 | Makro, Steine einzeln (je ~0,8 s) | Name je Stein laut Seite: Rosenquarz, Tigerauge, Citrin, Aventurin, Lapislazuli, Amethyst, Bergkristall, Obsidian. Nur Name, keine Eigenschaft («Stein der Liebe» usw. ist Esoterik-Versprechen) |
| 8,0–10,5 | Ganze Box von oben, langsamer Zoom | «Geschenkfertig in der Holzbox · CHF 29.90» |
| 10,5–14,0 | Schlusskarte | «TWINT · Klarna · Gratisversand ab CHF 50 · Lieferung 10–20 Werktage» |

- **Hook:** «8 Steine. 1 Holzbox.». Varianten «Für alle, die schöne Steine sammeln», FR «8 pierres. 1 coffret en bois.».
- **Angebot:** CHF 29.90. Mit `mengenrabatt-a` und einem zweiten Artikel kommt man über CHF 50 Gratisversand.
- **CTA:** «Set ansehen».
- **Ton:** leise Musik aus `automation/music/` (Klicken nur aus einem CJ-Clip; Klangschalen/«Heil»-Glocken vermeiden, sie rücken das Set in die Esoterik-Ecke — SETZUNG), Loop.
- **Material:** 5 Bilder, kein Video. Die Seite zeigt Spitzen; vor dem Dreh gegen die Packliste prüfen (Bestellung #1020: Bild und Inhalt verwechselt).

**B · Karussell «Was in der Box ist», 5 Karten (Muster 5 + 6)**
1. Box geschlossen, Schlagzeile «Kristallspitzen-Set · 8 Stück · Holzbox».
2. Box offen von oben, «8 Spitzen in Holzwolle» (PRÜFER: «je Stein beschriftet» steht nirgends → gestrichen).
3. Makro von 2–3 Steinen, «Rosenquarz · Amethyst · Bergkristall …».
4. Gewichtskarte «ganzes Set ca. 220 g · kleine Spitzen» (PRÜFER: «ca. 4–6 cm» hat keinen Beleg, die Seite nennt nur 220 g und «kleine Spitzen» → ersetzt).
5. Vertrauenskarte wie oben.

---

## 3. Kanal-Empfehlung (SETZUNG, das Budget entscheidet der Betreiber)

**Ausgangslage:**
- Der einzige Kanal, der bisher Gewinn brachte, sind die Google-Gratis-Einträge.
- Die Kaufquote im Shop liegt bei 0,9 % (`ADS-TESTS-0512.md`, gemessen 05.12.).
- Die Google-Ads-Aktion «Kauf» hat nie ein Ereignis gemeldet (Journal, Aufgabe #102).
- Meta: Die Kampagne hat keine Anzeige, weil die Identitätsprüfung noch offen ist.
- TikTok: 0 Käufe aus 2'553 Sitzungen.

**Warum kein Budget für Lernen auf Kauf:** Meta braucht rund **50 Ergebnisse pro Woche**, um die Lernphase zu verlassen (https://www.facebook.com/business/help/112167992830700). Bei einem CPA von CHF 20–30 wären das CHF 1'000–1'500 pro Woche. Drittquellen sprechen von 25 Conversions seit April 2026; eine Meta-Quelle dazu habe ich nicht gefunden. PMax mit Ziel-ROAS braucht laut Agenturen 30–50 Conversions pro Monat. Folgerung: Jeder Test unter CHF 150 ist ein **Kreativ- und Signaltest**, keine Skalierung.

| Rang | Kanal | Was | Mindestbudget | Abbruchkriterium |
|---|---|---|---|---|
| 1 | **Google-Gratis-Einträge** | Titel nach Muster 10, 5 Bilder, Produktbewertungen in den Feed | CHF 0 | — (läuft immer) |
| 2 | **Meta (IG/FB), sobald die Identitätsprüfung durch ist** | 1 Kampagne, **1** Anzeigengruppe (kein Aufteilen, Beleg Meta-Hilfe 153514848493595), Advantage+ Zielgruppe, CH, 3–6 Werbemittel aus §2 (je 1 Video + 1 Karussell pro Produkt), Optimierung auf Käufe, sofern der Pixel Käufe zählt, sonst auf Landingpage-Aufrufe | **CHF 100 lebenslang, 10–14 Tage** (wie Betreiber-Entscheid 05.12.) | Pausieren bei **CHF 30 ohne Warenkorb**, bei Hook-Rate (3-s-Aufrufe/Impressionen) **unter 20 %** nach 1'000 Impressionen pro Werbemittel (Branchenwert, Adside, QUELLE), bei CHF 100 gesamt. 7 Tage nichts ändern (Lernphase) |
| 3 | **Google Standard-Shopping** (kein PMax, solange «Kauf» nicht feuert) | Nur Angebote mit Faktor **≤ 1,05** gegen den Benchmark, dazu Nischen-Sets ohne Benchmark (Rizinus-Wickel: wir 22.90 gegen Herbano 59.90 — PRÜFER: nicht vergleichbar, solange unklar ist, ob Herbano Öl mitliefert; unser Set ist OHNE Öl. Nicht als Preisvorteil werben) | CHF 5/Tag, höchstens CHF 70, 14 Tage | **CHF 30 ohne Warenkorb** oder 14 Tage. Kauf-Conversion vorher reparieren und mit einer Testbestellung prüfen |
| 4 | Microsoft Ads (Guthaben CHF 100 vorhanden) | Uhren-Test wie gehabt | vorhandenes Guthaben | wie Google |
| — | **TikTok-Ads** | vorerst nicht: 0 Käufe aus 2'553 Sitzungen, kein Konto mit Zahlweg | — | erst nach einem Meta-Gewinner-Werbemittel neu prüfen |

Vor jedem Test: Messung prüfen. Ohne gemeldete Käufe lernt kein Algorithmus etwas. Meta-Pixel und Google-«Kauf» mit einer echten Testbestellung belegen.

**PRÜFER — Realismus der Budgets bei ~6 Bestellungen/Woche (SETZUNG mit Rechnung):**
- Meta CHF 100: Bei CPM CH grob CHF 8–15 (Annahme, nicht gemessen) sind das ~7'000–12'000 Impressionen; auf 6 Werbemittel verteilt bekommen einige die 1'000 Impressionen für das Hook-Raten-Kriterium nicht zusammen → **höchstens 2–3 Werbemittel** starten (je 1 Video), Karussells organisch testen. Erwartung bei 0,9 % Kaufquote: 0–3 Käufe (vgl. `ADS-TESTS-0512.md`, Meta-Erwartung: «Verlust rund CHF 70»). Das ist ein Kreativtest, kein Verkaufstest — so ist es auch zu melden.
- «Optimierung auf Käufe» mit CHF 100 erreicht die Lernphase (50/Woche) nie; die Anzeigengruppe bleibt «Lernen eingeschränkt». Ehrlicher: auf Landingpage-Aufrufe optimieren und Käufe nur mitzählen.
- Google Shopping CHF 5/Tag: ~5–15 Klicks/Tag bei CPC 0.30–1.00 (Spanne aus `ADS-TESTS-0512.md`), in 14 Tagen ~70–200 Klicks → bei 0,9 % rund 1–2 Käufe. Aussagekraft gering; Abbruch «CHF 30 ohne Warenkorb» ist sinnvoll.
- Die bestehenden ~6 Bestellungen/Woche kommen aus Gratis-Kanälen; jeder Test muss mit UTM laufen, sonst werden diese Käufe fälschlich der Werbung zugeschrieben (Klick-Attribution der Plattformen zählt sie gern mit).
- Gesamtdeckel bleibt der Betreiber-Entscheid vom 05.12. (zusammen höchstens CHF 270); nichts in diesem Papier erhöht ihn.

---

## 4. Was wir NICHT kopieren

- **Heilversprechen:** Kristall-Seelen («unerwartete Geldeingänge», «Wurzelchakra», 1280733593794468); «Lymph» und Ohrsamen-Videos (@easthealing); «wirkend»-Häkchenlisten (Seifenfreund 1690368188754549); «gegen Haarausfall».
- **Fake-Rabatte und falsche Dringlichkeit:** «NUR HEUTE 50 %», Prüfsiegel-Wände (Wcadabaiiy 1469768605135760, Cacaiiva 935057072935656, Roeaiile 2257557888490874, Vjawmps5 1679169283791662; alle 6–8 Tage alt). Keine Streichpreise ohne echten Vorpreis. Kein «WIR HABEN ZU VIEL HERGESTELLT» (Facelove 1245692151104987).
- **Countdown-Druck und unhaltbare Fristen:** keine Weihnachtsfrist, kein «Versand in 24h» (Monsterzeug), kein Timer. Fristen nur aus der echten Lieferzeit berechnen.
- **Fremdmarken und Lizenzen:** keine Marken- oder Modellnamen anderer (Casio, Omega, Rado und so weiter) in Titeln, Hooks oder Keywords (`UHREN-SUCHBEGRIFFE-1612.md`: 84 % der bezahlten Klicks kamen von Fremdmarken). Keine Filmzitate (@gcs.dbn) und keine lizenzierten Weihnachtslieder. Musik für Anzeigen nur aus der Commercial Music Library oder aus `automation/music/`.
- **Formate, die gegen die Hausregeln verstossen:** Gesicht/UGC (Facelove 119–311 s), Voiceover (@22kilogram, @rennyuryed), Creator, Einzelbild-Beiträge.
- **«Swiss/Schweizer Marke» oder «aus der Schweiz»:** Wir sind ein Schweizer Shop, die Ware kommt aber aus China. Erlaubt ist «Schweizer Shop · TWINT · CH & LI», nicht erlaubt ist «Swiss made» oder «Versand aus der Schweiz».

---

## 5. Was sofort autonom geht und was der Betreiber entscheidet

**Kann die Sitzung ohne Rückfrage tun (Dauerfreigabe 15.12., kein Geld):**
1. **Reels nach §2 bauen:** je Produkt ein Video (2.1A, 2.2A, 2.3A) mit `automation/reel/anzeige_bauen.py` bzw. `schnitt.py`; Hook-Tor, Fremdmarken-Tor (`reel/fremdmarke.py`), Loop-Naht und Jury vor `ready`; als organische Reels in die Rotation (`reels_seed.csv`). Das ist zugleich der kostenlose Hook-Test für die spätere Anzeige.
2. **IG-Karussells nach §2** (2.1B, 2.2B, 2.3B) mit `ig_karussell_post.mjs`, Gate `formatAusOderEnde` aktiv.
3. **CJ-Videos holen** für Rizinus-Wickel, Automatik-Uhr und Kristall-Set (pid aus der SKU), sofern vorhanden, und als Shopify-Video-Medium ablegen.
4. **Shopping-Titel nach Muster 10** für die Topprodukte als Trockenlauf vorbereiten, z. B. «Rizinusöl-Wickel-Set Bauch & Nacken · wiederverwendbar · Klett/Knöpfe». ⚠️ Am Titel hängen das Merchant-Center und das GMC-Schaufenster (CLAUDE.md), deshalb erst ein Diff zeigen, dann einzeln schreiben und zurücklesen.
5. **Bildzahl auf 5 bringen** bei den Uhren-Karussell-Kandidaten prüfen (Kristall-Set hat schon 5). Produktbewertungen (Judge.me) im Google-Feed prüfen — PRÜFER: Googles Produktbewertungs-Programm hat Mindestmengen an Bewertungen; vorher in der Merchant-Hilfe nachlesen, ob wir sie erreichen (nicht nachgeprüft).
6. **Preis-Filter-Liste** «Faktor ≤ 1,05» aus `merchant_center_get_price_competitiveness`, alle Seiten, als Datei für einen späteren Shopping-Test.

**Muss der Betreiber entscheiden oder klicken:**
1. **Budget:** ob und wann die Meta-CHF-100 bzw. der Google-Shopping-Test (CHF 70) laufen.
2. **Meta-Identitätsprüfung** abschliessen; ohne sie läuft keine Anzeige.
3. **Google-«Kauf»-Conversion** reparieren bzw. bestätigen (Testkauf).
4. **vidIQ-Guthaben** (4 Credits übrig): Aufladen nur auf seinen Entscheid, https://app.vidiq.com/upgrade/mcp/claude.
5. **Valentinstag-Aktion** ja oder nein (Bestellschluss 13.01.2027 werben).
6. Ob die FR-Fassungen (Muster 8) auch als bezahlte Anzeige laufen sollen (Romandie).

---

**Offene Punkte zum Prüfen vor dem Einsatz:**
- ~~Die Rückgabefrist … gegen die Rückgaberichtlinie gelesen werden.~~ ✅ PRÜFER 17.12.: Rückgaberichtlinie live = **30 Tage freiwillig** ab Erhalt (CH + LI), Rücksendekosten trägt die Kundin; die «14 Tage» waren uhrentick.ch (fremd) bzw. das gesetzliche LI-Rücktrittsrecht.
- Die Materialangaben beim Rizinus-Wickel nur übernehmen, wenn das CJ-Datenblatt sie belegt.


---

## Prüfer-Anmerkungen (17.12.2026, kritische Gegenprüfung)

Gegengelesen gegen Shopify live (Produkte, Varianten, Versand-, Rückgabe- und AGB-Text am 17.12. abgefragt), `PREIS-BENCHMARK-1612.md`, `ADS-TESTS-0512.md`, `HYPD-MESSUNG-1612.md` und die Hausregeln in CLAUDE.md. Fremde Quellen (Werbebibliothek, vidIQ) habe ich nicht neu abgefragt. Alle Korrekturen stehen oben im Text mit «PRÜFER» markiert.

**(a) Belegt oder Folklore?**
- Belegt (mit Einschränkung): Muster 1 (Laufzeit = Signal), 6, 7, 8 (Beispiele + Meta-Hilfe), 9 (Baymard; Stord = Anbieter mit Eigeninteresse), Meta-Lernphase 50/Woche.
- Schwach belegt: Muster 2, 3, 4 und 5 stützen sich vor allem auf vidIQ-«Outlier» = **organische** Reels, keine Anzeigen. Outlier-Faktoren messen Reichweite, nicht Käufe.
- Unbelegt / Folklore: «Bei Uhren funktionieren 3–5 Makro-Details» (ein Beispiel); «39 % der Videos zum Sound» als Werbemuster; «Auktion dünn, wir verlieren nicht am Gebot» (3 nächtliche Desktop-Abfragen); «Median 1,5 → kaum Auktionen gewonnen» (Kausalität geraten); Hook-Rate-Schwelle 20 % (Branchenwert eines Anbieters); «PMax braucht 30–50 Conversions» (Agenturen); «25 Conversions seit April 2026» (Drittquelle, schon im Text als unbelegt markiert).
- Selbstwiderspruch: Seifenfreund war Vorbild (Muster 5/9) UND Negativbeispiel (§4).

**(b) Hausregeln**
- Voiceover, Gesichter, Einzelbilder: eingehalten.
- **Verstoss/Machbarkeit:** Die Skripte setzten eigenes Filmen voraus (Hände ziehen Ware aus Tasche/Box, Deckel in Zeitlupe, Klick-Ton). Betreiber 06.10.: keine eigenen Handyvideos; die Ware liegt nicht bei uns. → auf CJ-Clips/Fotos umgeschrieben.
- **Rizinusöl:** Liste verbotener Wörter erweitert (Detox, Verdauung, Schlaf, Wohlbefinden …), Pflichtsatz «Rizinusöl nicht enthalten», keine Körperpartie zeigen. Das Wort «Routine» bleibt (keine Wirkaussage).
- Kristall: Stein-Eigenschaften und Klangschalen-Stimmung ausgeschlossen; erfundene Angaben («je Stein beschriftet», «4–6 cm») gestrichen.
- **Lieferzeit:** 10–20 Werktage stimmt für CH. Falsch war «Gratisversand ab CHF 50 · CH & LI» (LI: CHF 14.90, kein Gratisversand, 15–45 Tage) → überall korrigiert. «damit es zum Valentinstag da ist» war ein Zustellversprechen → «Bestellempfehlung». Fristen nachgezählt (Valentinstag 22 WT, Muttertag inkl. Auffahrt 22 WT): stimmen.

**(c) Preise/Produktdaten gegen Shopify live (17.12.)**
- Preise stimmen alle: Wickel 16.90/17.90/22.90, Kristall 29.90, Automatik 43.90 (4 Farben), Rettangolo 17.90, Skelett-Automatik 39.90, Retro Skelett 23.90. Keine Streichpreise.
- Falsch: Wickel-Farben «Rosa/Khaki» → es sind **4** (Khaki, Weiss, Rosa, Schwarz). Ergänzt: Öl nicht enthalten, Bauchwickel 24 × 48 cm, Mengenrabatt 5 %/10 % ab 2/3 Stück.
- Kristall: Stein-Liste und 220 g von der Seite übernommen; SEO-Text frei von «Heilstein» (geprüft). Auffällig: SKU `LX-23-KRISTALL-SET-3-TEILIG` → vor der Werbung prüfen.
- Uhr: «gehärtetes Mineralglas», Edelstahlarmband, 3 ATM, 30 Tage Rückgabe = auf der Seite belegt. Rückgabefrist 30 Tage in der Richtlinie bestätigt (offener Punkt erledigt); Rücksendekosten trägt die Kundin.
- Preis-Benchmark: das Papier zitierte nur die erste Seite (250); massgeblich ist die Vollmessung mit 468 Angeboten.

**(d) Budget-Realismus (~6 Bestellungen/Woche)**
- Der Rang (Gratis-Einträge zuerst, Messung vor Geld, TikTok aus) ist richtig.
- Meta CHF 100 mit 3–6 Werbemitteln und «Optimierung auf Käufe» ist zu dünn: höchstens 2–3 Werbemittel, auf Landingpage-Aufrufe optimieren, als Kreativtest melden. Erwartung 0–3 Käufe.
- Google Shopping CHF 70: ~1–2 Käufe zu erwarten, nur als Signal brauchbar.
- Ohne UTM rechnen die Plattformen die vorhandenen Gratis-Käufe der Werbung zu → Pflicht.
- Der Deckel des Betreibers (CHF 270 gesamt, 05.12.) wird durch nichts hier erhöht.
