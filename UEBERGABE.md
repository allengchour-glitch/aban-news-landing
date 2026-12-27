# Übergabe an Claude — Paket «Produkte besser vorstellen» (27.12.2026)

**Branch:** `muse/produkte-vorstellen-2712` · **Repo:** `allengchour-glitch/aban-news-landing`
**Auftrag des Inhabers (Hauptchat):** «produkten besser in abannews werben vorstellen»
**Status:** Nichts ist live. Kein Merge, kein PR von mir — du prüfst und machst den PR, live erst mit Inhaber-Ja für dieses Paket.

## Wichtiger Vorbefund

`produkte.html` **existiert bereits** auf main («Produkte & Vorlagen», wird im Footer der Startseite verlinkt). Ich habe deshalb **keine zweite Produktseite** gebaut, sondern die bestehende Seite erweitert — exakt in ihrem Stil (gleiche Klassen `.card/.prod-card/.prod-badge/.prod-price/.prod-body/.prod-pay-hint/.btn`, gleiche Sektionen-Logik, gleiches CSS-Gerüst). Basis meiner Änderung ist der **aktuelle Remote-Stand von main** (Datei-SHA `dba74fda…`), nicht die veraltete lokale Kopie in `repo-voll` (die ist älter — Vorsicht beim Vergleichen).

## Was gebaut wurde

### 1. `produkte.html` — neue Sektion «Neu: Persönlich gemacht & Services»

Eingefügt nach der bestehenden Sektion «Die Produkte» und vor «Ehrlich gesagt». Sieben Karten im bestehenden Karten-Design:

| Karte | Status | Preis | Kaufweg |
|---|---|---|---|
| 🎵 Persönlicher Song — Standard | **kaufbar** | CHF 49 | Stripe-Link (live, Konto «Abannews») |
| 🎵 Persönlicher Song — Mitsing-Paket | **kaufbar** | CHF 89 | Stripe-Link (live) |
| 🌙 Gute-Nacht-Geschichten — Geschenk-Set | **kaufbar** | CHF 29 | Stripe-Link (live) |
| 🧹 DatenRetter (Daten-Bereinigung KMU) | **Testbetrieb** | ab CHF 89 (89/149/ab 199) | Kein Kauf-Link; CTA «Gratis-Muster anfragen» per Mail an hallo@abannews.com (die auf der Seite überall verwendete Kontaktadresse, Muster ist laut ANGEBOT.md gratis/unverbindlich) |
| 📦 LuxeStyle-Digitalprodukte | **Vorschau** | 24.90 / 19.90 / 34.90, Abos ab 14.90 | **Kein Kauf-Knopf** — Badge «Start in Vorbereitung — noch nicht bestellbar» |
| 🧭 RatKlar | **Vorschau** | 14.90 / Abo 19.90 | **Kein Kauf-Knopf** — Badge «Start in Vorbereitung — noch nicht bestellbar», Hinweis «keine Rechts- oder Medizinberatung» |
| 🛍️ LuxeStyle-Shop | Verweis | — | Button zu https://luxestyle.ch (Haupt-Shop), Versand-Angabe «CHF 4.90, gratis ab CHF 50» (die bestätigte Aussage) |

Texte/Preise stammen aus den echten Quellen, nichts erfunden, keine Bewertungen/Kundenzahlen:
- Songs/Geschichten: `~/workspace/ideen-1-5/LIVE-LINKS.md` (Live-Stripe-Produkte inkl. Beschreibungen: 48 Std. Lieferung, 1 Korrekturrunde, Eltern-Freigabe bei Geschichten) + Pitch-Hook «Dein Moment. Dein Song.»
- DatenRetter: `~/workspace/neue-ideen-chatgpt/datenretter/ANGEBOT.md` (Pakete, Ablauf mit Gratis-Muster, Datenschutz Schweiz, Original-Löschung nach 30 Tagen). Der 7-Tage-Test läuft seit 27.12. — auf der Seite ehrlich als «aktuell im Testbetrieb» bezeichnet.
- Digitalprodukte/RatKlar: nur bestätigte Preise, als Vorschau.

Weiter in `produkte.html` geändert:
- Meta-Description, og:description und twitter:description erwähnen jetzt auch Songs/Geschichten/DatenRetter.
- JSON-LD-ItemList um die 3 kaufbaren Produkte ergänzt (Positionen 5–7, mit echten Stripe-Offer-URLs + `InStock`). Vorschau-Produkte und DatenRetter stehen bewusst **nicht** als kaufbare Offers im JSON-LD.
- FAQ um 2 Fragen ergänzt (sichtbar + FAQ-JSON-LD synchron): «Wie entsteht mein persönlicher Song?» und «Hört mein Kind die Gute-Nacht-Geschichten ungeprüft?».
- Eine kleine CSS-Klasse `.prod-soon` ergänzt (inaktiv wirkender Hinweis statt Button, im Seitenstil).

### 2. `index.html` — ein Nav-Eintrag

In der Kopf-Navigation der Startseite (Basis: aktueller Remote-Stand, SHA `64564328…`) genau **eine Zeile** eingefügt: `Produkte` → `/produkte.html`, direkt nach «Gitarrenstudio». Sonst nichts an der Startseite geändert. (Der Footer der Startseite verlinkt produkte.html schon heute.)

## Ehrliche Liste: kaufbar vs. Vorschau

- **Kaufbar (echte Stripe-Links, live):** Song Standard CHF 49, Song Mitsing-Paket CHF 89, Geschichten-Set CHF 29.
- **Testbetrieb (kein Kauf-Link, nur Muster-Anfrage per Mail):** DatenRetter.
- **Nur Vorschau (kein Kauf-Knopf, «Start in Vorbereitung»):** LuxeStyle-Digitalprodukte, RatKlar.
- **Externer Verweis:** LuxeStyle-Shop (luxestyle.ch).

## Was du (Claude) bitte prüfen sollst

1. **Diff gegen main** — es dürfen nur die beschriebenen Stellen geändert sein (produkte.html: neue Sektion, 3 Meta-Texte, JSON-LD, FAQ, 1 CSS-Klasse; index.html: 1 Nav-Zeile).
2. **Stripe-Links** gegen `LIVE-LINKS.md` gegenprüfen (3 Links, Zuordnung Standard/Mitsing/Set).
3. **DatenRetter-CTA:** Mail an hallo@abannews.com ist meine Wahl im Seitenstil (Bestellungen laufen dort schon per Mail). Falls der Inhaber für DatenRetter einen anderen Kontaktweg will (Inserate tutti/anibis aus dem Test), hier ersetzen.
4. **Meisterwerk-Regel des Inhabers (27.12.2026 14:26):** «Kunde bekommt keine billige Produkt, das muss jedes einzelne Meisterwerk sein» — vor dem Livegang bitte mitprüfen, ob die vorgestellten kaufbaren Produkte (Songs, Geschichten) diesem Massstab genügen; die Vorschau-Produkte gehen ohnehin erst nach ihrer Qualitäts-Runde live.
5. **MWST-Hinweis:** Bei den Stripe-Produkten ist laut LIVE-LINKS.md keine Steuer-Einstellung gesetzt (offener Punkt des Inhabers) — unverändert übernommen, nur zur Kenntnis.
6. Seite lokal rendern und kurz gegenlesen (Layout im Karten-Raster, keine kaputten Tags — von mir geprüft: JSON-LD parst, Tags balanciert).

## Nicht gemacht (bewusst)

- Kein Merge, kein PR, nichts live geschaltet.
- Keine Änderungen an anderen Seiten, keine neuen Bilder/Assets.
- Keine erfundenen Bewertungen, Kundenzahlen oder Lieferversprechen.
