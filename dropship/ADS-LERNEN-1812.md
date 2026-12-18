# Ads-Lernen aus dem Netz (18.12.2026)

Auftrag Betreiber: «lerne im netz github reditit und co über ads». Ablauf: 5 Themen-Recherchen + je ein Gegenprüfer (Workflow wf_e0c548ac-514, 10 Agenten). **Reddit ist aus dieser Umgebung nicht abrufbar** (Firecrawl «nicht unterstützt», curl/WebFetch blockiert) — alle Reddit-Aussagen stehen deshalb als UNBELEGT. Übernommen wird nur, was ein Prüfer belegt hat (Google-/Meta-Doku, GitHub-Repos, Baymard).

## google-klein

**Belegt**
- Offizielle Google-Doku: Der Lernstatus dauert höchstens 7 Tage. Die Gebote pendeln sich danach in ca. 1 bis 2 Conversion-Zyklen ein. Knappe Tagesbudgets und enge Ziele verlangsamen das ausdrücklich. Budget-, Ziel- und Targeting-Änderungen lösen keinen Lernstatus aus. Struktur-Änderungen (neue Strategie, Kampagnen oder Gruppen hinzufügen oder entfernen, Conversion-Ziel wechseln) lösen ihn aus. (https://support.google.com/google-ads/answer/13020501?hl=en)
  - Für uns: Kein Aktionismus bei CHF 5/Tag: Bei null Käufen nicht alle paar Tage Struktur oder Conversion-Ziel ändern, jede Strukturänderung setzt den Lernstatus zurück. Das primäre Conversion-Ziel ist bei uns die offene Messlücke (Aktion «Kauf» feuerte nie, GA4 purchase = 0). Erst die Messung reparieren, dann bewerten. Die 3 Kampagnen eher bündeln als weiter aufspalten.

**Nicht übernehmen (unbelegt/Widerspruch)**
- [unbelegt] Eine Shopping-Kampagne gab mit einem Budget von 10 EUR/Tag in 10 Tagen nur 6 EUR aus (24 Klicks), also rund 6 % des Budgets. Die einzige Ant — Reddit ist per Firecrawl nicht abrufbar (Seite nicht unterstützt), Thread nicht geöffnet. Die Aussage 'zu hohes tROAS dr
- [unbelegt] Praxisregel für kleine Budgets: Zuerst das Budget festlegen, dann daraus die Zahl der Kampagnen und Produkte ableiten. Bei 300 USD/Tag sind  — Reddit nicht abrufbar, Zitate nicht verifizierbar. Rechnerisch ist 300/Tag geteilt durch ca. 75 Produkte = 4 USD plausib
- [unbelegt] Erfahrungsbericht Dropshipping: 900 USD Google-Shopping-Ausgaben in 31 Tagen (21.07. bis 21.08.) brachten 3 Verkäufe bei einem Hochpreis-Sho — Reddit nicht abrufbar. Anekdote eines Einzelfalls ohne Konto-/Preis-/Margendaten; als Erwartungswert (ca. 300 USD je Ver
- [unbelegt] Preisspanne und Conversion-Rate für ein Shopping-Kosten-Modell: Ein Shop-Betreiber rechnet mit 0,5 % Conversion-Rate und 0,45 EUR CPC, das s — Reddit nicht abrufbar. Zahlen sind laut eigener Angabe Annahmen des Posters, Kommentare nur teilweise lesbar. Die Break-
- [unbelegt] Das Thema «PMax vs. Standard Shopping bei kleinem Budget» ist laut Suchtreffer in r/googleads ein aktiver Streit (Kernaussage des Snippets:  — Reddit nicht abrufbar; der Fund räumt selbst ein, dass nur ein Suchsnippet vorlag und keine Zahlen. Nicht als Beleg verw
- [unbelegt] Bei Mini-Budgets (6 GBP/Tag) ohne Kontext gibt es keine Einheitsstrategie. Die einzige Antwort verlangt zuerst Branche, Wettbewerb, Markenbe — Reddit nicht abrufbar, Thread nicht geöffnet. Der Fund ist selbst nur eine Meinung ohne Zahlen. Widerspricht der Google-

## meta-schmuck

**Belegt**
- Meta-Lernphase: ein Anzeigensatz braucht rund 50 Ergebnisse in der Woche nach der letzten wesentlichen Änderung. Bei CHF 5–10/Tag ist das mit dem Ereignis «Kauf» praktisch nicht erreichbar; der Satz bleibt «Learning limited». (https://www.facebook.com/business/help/112167992830700)
  - Für uns: Genau EINE Kampagne mit EINEM Anzeigensatz starten, 3–4 Anzeigen darin. Nach dem Start in der ersten Woche nichts ändern (kein Budget, keine Zielgruppe, kein Austausch von Anzeigen), sonst Reset. Spalte «Letzte wesentliche Änderung» im Ads Manager einblenden.
- Meta empfiehlt bei zu wenig Ergebnissen ausdrücklich, ein häufigeres Optimierungsereignis zu wählen (Kauf auf In den Warenkorb) und Anzeigensätze zusammenzulegen. Das ist der offizielle Weg für kleine Budgets. (https://www.facebook.com/business/help/269269737396981)
  - Für uns: Erste Testphase auf «In den Warenkorb» optimieren (bei uns ist der Warenkorb schon der gemessene Hebel), nicht auf Kauf. Erst auf Kauf umstellen, wenn der Pixel/CAPI ca. 50 Käufe in 7 Tagen sehen könnte. Das ist eine Eigenfolgerung aus Metas Text, bei Schmuck/CH nicht belegt.
- Aus Metas eigener Doku folgt ein Aufbau für CHF 5–10/Tag: wenige Anzeigen, ein Satz, keine häufigen Änderungen, realistisches Budget. Ein «kleines oder aufgeblähtes Budget» verfälscht, für wen Meta optimiert. (https://www.facebook.com/business/help/112167992830700)
  - Für uns: Vor dem Start rechnen: Budget pro Woche geteilt durch erwarteten Preis pro Warenkorb. Kommt weniger als 50 heraus, ist «Learning limited» normal und kein Fehler; dann 14 Tage statt 7 laufen lassen und nur grobe Signale (CTR, Preis pro Warenkorb, Kosten pro Landingpage-Aufruf) lesen. Die offene Identitätsprüfung im Meta-Konto (Aufgabe 96) bleibt Voraussetzung; dazu liefert diese Recherche nichts.

**Nicht übernehmen (unbelegt/Widerspruch)**
- [unbelegt] Realistisches Muster bei kleinem Schmuck-Shop: Klicks kommen, Warenkörbe und Käufe fehlen fast ganz. Das ist meist ein Seiten-/Preis-/Vertra — Reddit-URL nicht abrufbar (Firecrawl: Seite nicht unterstützt; curl: «Blocked due to a network policy»). Die Zahlen aus 
- [unbelegt] Faustregel fürs Abschalten bei kleinem Budget: erst entscheiden nach CHF 10–20 Ausgaben bzw. 1–2 × Ziel-CPA; CPM allein ist kein Abschaltgru — Reddit-Seite blockiert, das Zitat ist nicht prüfbar. Keine Google-/Meta-Doku stützt diese Beträge. Das Finder-Konfidenzf
- [unbelegt] Bei Schmuck gilt die Unterscheidung Hochpreis vs. Niedrigpreis: Hochpreisschmuck braucht Marke/Geschichte/Exklusivität, Niedrigpreis-Schmuck — Reddit-Seite blockiert, nicht prüfbar. Laut Finder-Evidenz selbst nur die Meinung des Fragestellers, die Antworten sind 
- [unbelegt] Platzierungen: Wer nur Instagram Feed+Reels auswählt, zahlt oft mehr pro Ergebnis als bei automatischen Platzierungen, weil Meta dort auslie — Reddit-Seite blockiert, nicht prüfbar. Die verwandte Meta-Seite «About the delivery system: placements» wurde nicht geöf
- [unbelegt] Skalieren zerstört bei kleinen Schmuck-Shops oft die Kosten: ein Shop mit CHF/USD 40–50/Tag und 4–6 USD pro Verkauf sah bei 100–300/Tag 20–3 — Beide Reddit-Threads nicht abrufbar. Selbstauskünfte einzelner Konten. Die Meta-Seite stützt nur den Teil «häufige Budge

## github-tools

**Belegt**
- claude-ads / «Paid Ads» (AgriciDaniel): Claude-Code-Plugin für Werbe-Audits (Google, Meta u. a.), MIT, kostenlos, standardmässig nur lesend; arbeitet mit CSV-Exporten statt Konto-Zugang und erzeugt Google-Ads-Editor-CSV als Entwurf (Negativ-Keywords nur mit Schutz gegen Selbst-Blockade). (https://github.com/AgriciDaniel/claude-ads)
  - Für uns: Betreiber exportiert Suchbegriffe-/Kampagnen-CSV aus Google Ads, wir lassen /ads diagnose + Negativ-Keyword-Entwurf laufen (ohne Kontozugang, ohne Schreibrechte). Vorher Quellcode kurz lesen; Ergebnis als Entwurf an den Betreiber, er importiert selbst in den Ads Editor.
- google/shoptimizer: Googles quelloffene REST-API, die Produktdaten für Shopping Ads automatisch bereinigt/verbessert (Titel, Attribute) vor dem Senden an Merchant Center. (https://github.com/google/shoptimizer)
  - Für uns: Nur als Ideenquelle für Regeln (Titel-Länge, Attribute) nutzen und gegen unser Schaufenster/Feed-Wächter abgleichen. Selbst hosten wäre Aufwand und bräuchte das Content-API-Format; nicht empfohlen, solange das GMC-Schaufenster den Feed steuert.
- FeedCraft (sharan7blue/Merchant-Center-Feed): kostenloser, clientseitiger Feed-Doktor, der Produktfeeds auf GMC-Konformität prüft, bereinigt und anreichert. (https://github.com/sharan7blue/Merchant-Center-Feed)
  - Für uns: Einen Shopify-Produktexport (ohne Kundendaten) lokal durch das Tool schicken und Befundliste mit unserem google_feedback_wache-Bericht vergleichen. Nur Audit-Teil nutzen, keine Schlüssel eintragen.
- big-flare/product-title-optimizer: Claude-Skill, der Google-Shopping-Titel mit echten Suchdaten verbessert; laut README geht es auch ohne Konto-Verbindung, indem man Google-Ads-Berichte hochlädt. (https://github.com/big-flare/product-title-optimizer)
  - Für uns: Suchbegriffe-Bericht (CSV) der 3 Kampagnen plus Schmuck-/Uhren-Titel einspeisen und Titelvorschläge für die Top-Produkte erzeugen; Umsetzung nur über unseren Titel-Pfad mit Wache. Lizenz vor Übernahme prüfen.
- web-lifter/google-ads-scripts: Google-Ads-Skripte für Negativ-Keywords (teure Suchbegriffe ohne Conversion) und Suchbegriff-Analyse; ergänzend sammelt eine Drittseite Googles offizielle Skripte («Common Negative List» u. a.). (https://github.com/web-lifter/google-ads-scripts)
  - Für uns: Code lesen und prüfen (kein Kontozugriff nötig); nur die Variante «Bericht per Mail, keine automatische Änderung» als Entwurf an den Betreiber empfehlen. Bei CHF 5/Tag je Kampagne reicht wöchentliches Durchsehen der Suchbegriffe von Hand, Auto-Negativ erst ab genug Klickdaten.
- themattberman/meta-ads-kit: quelloffener Agent-Skill für Meta-Anzeigen (Morgenbericht, Ermüdung erkennen, Gewinner finden, Budget verschieben, neue Anzeigen nur PAUSIERT hochladen). (https://github.com/themattberman/meta-ads-kit)
  - Für uns: Nur die Bericht-Logik (Ermüdung, Gewinner-Regeln) als Vorlage für einen eigenen Meta-Bericht aus einem Betreiber-Export lesen; nicht installieren, keinen Token geben, kein Budget-Verschieben.
- google-marketing-solutions/feedx: quelloffene Google-Lösung für A/B-Tests von Shopping-Feeds (Titel, Beschreibungen zufällig in Kontroll-/Testgruppe). (https://github.com/google-marketing-solutions/feedx)
  - Für uns: Jetzt nichts bauen: bei 3 × CHF 5/Tag fehlt das Klickvolumen für statistisch saubere Titeltests. Als Methode merken (Testgruppen nach Produkt, nicht nach Zeit) für später.

**Nicht übernehmen (unbelegt/Widerspruch)**
- [unbelegt] coreyhaines31/marketingskills: sehr aktiv gepflegte Skill-Sammlung (149 Releases, neuester 17.12.2026) mit Skills «ads» (Google/Meta/LinkedI — Die Skills «ads» (Google, Meta, LinkedIn) und «conversion-tracking» stehen in der Skill-Tabelle, und die Lizenz ist MIT.
- [widerspruch] cognyai/claude-code-marketing-skills: kostenlose Skills u. a. google-ads-scripts, gaql-reference, conversion-debug, shopping-campaign-audit, — README: Gratis sind /google-ads-scripts, /gaql-reference und /conversion-debug. /shopping-campaign-audit und /pmax-audit
- [unbelegt] Reddit liefert zu Kleinstbudget-Ads wenig Belastbares: ein Thread rät, Marken-Budget schrittweise (20 % pro Woche) zu senken und Impression  — Reddit ist über WebFetch gesperrt («unable to fetch from www.reddit.com»). Die Zitate liessen sich nicht gegen den Threa

## feed-kauf

**Belegt**
- Google sagt selbst: Wichtigstes im Produkttitel nach vorne (Titel werden in Anzeigen gekuerzt), GTIN wo immer vorhanden angeben, weil Google so das Produkt versteht und es 'in mehr Orten' (Google, YouTube, Partner) ausspielt. Gilt fuer Shopping-Ads UND Free Listings. (https://support.google.com/merchants/answer/7380908?hl=en)
  - Für uns: Titelmuster fuer Schmuck/Uhren/Accessoires pruefen: Produkttyp + Material/Marke/Kernmerkmal in die ersten ~70 Zeichen, Lieferanten-Floskeln hinten. Stichprobe der Google-Feed-Titel (nicht Shop-Titel) messen; ggf. ueber Titel-Metafeld/Feed-Regel statt Shop-Titel aendern, damit Shop-Texte unberuehrt bleiben.
- 'Fast and free'-Versandhinweis in Shopping Ads und Free Listings gibt es laut Google-Doku nur fuer US, AU, BR, CA, IN, JP, UK, NZ - die Schweiz steht nicht in der Liste. Unser CHF-4.90/ab-50-gratis-Test kann sich also nicht ueber dieses Badge auszahlen; Wirkung nur ueber normale Versandanzeige und Conversion auf der Seite. (https://support.google.com/merchants/answer/14264257?hl=en)
  - Für uns: Keine Erwartung an ein Fast&Free-Badge fuer CH setzen. Aber Konsistenz sichern: Versandkosten und Lieferzeit im Merchant Center = Shopify-Tarif = Produktseite (Wachen sind schon da); Lieferzeit eher grosszuegig angeben (CJ 10-20 T).
- Versand- und Rueckgaberichtlinien sind laut Google ein eigener Hebel: Google gleicht Merchant-Center-Angaben mit Website/Kasse ab, bis zu 20 Versandrichtlinien pro Konto moeglich (z.B. Gratis ab Mindestwert). Fehlende/abweichende Angaben fuehren zu Disapprovals und schwaecherer Anzeige. (https://support.google.com/merchants/answer/15254380?hl=en)
  - Für uns: Im Merchant Center Rueckgabe-Richtlinie (14 T FAGG/Widerruf, Kosten) hinterlegt und gleich zur Seite pruefen; Versand CH vs. LI getrennt (LI CHF 14.90, kein Gratis) - sicherstellen, dass LI-Produkte nicht mit CH-Preis beworben werden.
- Luecke in der Recherche: Die Reddit-Threads liessen sich mit Firecrawl nicht oeffnen (nicht unterstuetzte Seite), GitHub/Foren-Quellen mit konkreten Zahlen zu Free Listings vs Ads fuer CH-Shops wurden nicht gefunden. Es gibt keinen belegten CH-spezifischen Befund, nur allgemeine Google-Doku und Einzelberichte. (https://www.reddit.com/r/PPC/comments/1igz0pw/i_cannot_figure_out_what_im_doing_wrong_in_google/)
  - Für uns: Wenn Tiefe noetig: Reddit-Thread ueber den Firecrawl-Alexandria-Anbieter 'fiber-ai reddit/post-comments' (kostenpflichtig, 2 Fiber-Credits je Aufruf) oder ueber WebFetch-Weg lesen - erst Betreiber-Freigabe fuer Kosten, nicht automatisch.

**Nicht übernehmen (unbelegt/Widerspruch)**
- [unbelegt] Reddit-Erfahrung: Free Listings bringen meist nur einen kleinen Teil des Traffics im Vergleich zu bezahlten Shopping-Ads; mehrere Shops beri — Reddit nicht oeffenbar; nur Suchausschnitte, Einzelmeinungen. Nicht verifiziert.
- [unbelegt] Reddit r/PPC (D2C-Praktiker): 'Shopping Feed optimization ist der am meisten unterschaetzte Hebel' - Feed oft wichtiger als Gebote/Struktur. — Threads nicht geoeffnet, nur Ausschnitt; Praktikermeinung.
- [unbelegt] Bild 'zu klein' ist ein hartes Free-Listings-Blocker-Thema: Mindestgroesse laut Drittquelle 100x100 (250x250 Bekleidung); Ursache oft Thumbn — Nur Drittquellen, keine Google-Primaerdoku geprueft; Schwellen nicht im Code fixieren.
- [unbelegt] Praktiker-Tenor (Drittanbieter-Blogs): Titel sind der wichtigste Feed-Faktor fuer Query-Matching; genaue, wortgleiche Suchbegriffe schlagen  — Agenturmarketing ohne Methodik; Zahlen nicht uebernehmen.
- [unbelegt] Reddit dropshipping-Rat: Shopping Ads laufen deutlich besser, wenn Titel/Beschreibungen mit den richtigen Suchbegriffen optimiert sind; Anfa — Einzelberichte, Seiten nicht geoeffnet.

## vertrauen-conv

**Belegt**
- Hauptgruende fuer Kaufabbruch laut Baymard (Umfrage 2026, n=1'083 US-Online-Käufer): Zusatzkosten zu hoch 40 %, Lieferung zu langsam 20 %, Seite nicht vertrauenswuerdig fuer Kartendaten 19 %, Retourenregeln unbefriedigend 13 %, Gesamtkosten nicht vorab sichtbar 12 %, zu wenig Zahlarten 9 %. 42 % brechen nur ab, weil sie 'nur stoebern'. (https://baymard.com/blog/cart-abandonment-rate)
  - Für uns: Beim Heruntergang von Anzeigenklick zu Kauf zuerst Gesamtpreis inkl. Versand (CHF 4.90 unter CHF 50, gratis ab 50) und Lieferzeit schon auf Produktseite und im Warenkorb zeigen; Lieferzeit CN-Lager ehrlich nennen. Nicht-Kaeufer-Anteil von ~40 % 'nur stoebern' einplanen: Retargeting/Warenkorb-Mail statt nur neue Klicks.
- Bessere Checkout-Gestaltung allein kann laut Baymard bei grossen Shops die Conversion um ca. 35 % heben; Checkout-Formularfelder lassen sich meist um 20-60 % reduzieren. (https://baymard.com/blog/cart-abandonment-rate)
  - Für uns: Eigenen Checkout am Handy einmal komplett durchspielen (Felder zaehlen, Pflichtkonto, Fehlermeldungen); Gast-Checkout und Adress-Autofill sicherstellen. Nur Obergrenze, nicht als Erwartung fuer unseren Shop ansetzen.
- Schweizer Kaeufer: Gratislieferung ist wichtigster Kaufanreiz (60.5 %), vor Aktionen (38.9 %); Ueberseekaeufe wachsen langsamer (+8 % 2025 vs +18 % 2024), Autoren nennen lange Lieferzeiten und komplizierte Retouren als Bremse; Schweizer vertrauen eher lokalen Anbietern. (https://eminence.ch/en/swiss-ecommerce-trends/)
  - Für uns: Die Schwelle 'Gratis ab CHF 50' und 'Schweizer Lager = immer gratis' im Anzeigentext und Hero prominent nennen; Anzeigen auf Produkte mit CH/EU-Lager und kurzer Lieferzeit konzentrieren (profil-ch-lager), CN-Ware nur mit klarer Lieferzeitangabe bewerben.
- Aussage 'Vertrauensbloecke heben die Conversion um 15-42 %' stammt von einer Agentur-Seite ohne belegte Primaerquelle; zusammen mit der Baymard-Zahl (19 % misstrauen dem Shop bei Kartendaten) ist die Richtung plausibel, die Spanne nicht belastbar. (https://hashmeta.com/blog/why-trust-blocks-increase-conversions-significantly-the-psychology-and-data-behind-digital-trust-signals/)
  - Für uns: Nicht als Erwartungswert verwenden. Trust-Aenderungen (Rueckgabe-Baustein, Zahlarten, Judge.me-Sterne nur mit echten Bewertungen) als eigenen A/B-/Vorher-Nachher-Test mit gemessener Warenkorb-Rate fahren, passend zu unserer Messgeraet-zuerst-Regel.
- Nicht gefunden: belastbare, unabhaengige A/B-Tests zu TWINT-/Klarna-Effekt auf Kaufrate in der Schweiz oder zu Lieferzeit-Angaben auf Dropshipping-Produktseiten. (https://eminence.ch/en/swiss-ecommerce-trends/)
  - Für uns: Keine erfundenen Uplift-Zahlen im Plan verwenden. Eigene Hypothesen (Zahlarten am Buy-Button, Lieferzeit-Zeile, Rueckgabe-Zeile) einzeln ausspielen und per Warenkorb-Rate nachmessen; Quellen fuer CH-Zahlungsverhalten spaeter bei Handelsverband.swiss / Post-Onlinehaendlerbefragung (HSLU) direkt lesen.

**Nicht übernehmen (unbelegt/Widerspruch)**
- [unbelegt] TWINT ist in der Schweiz Standard: ueber 6 Mio. Nutzer, von ca. 84-86 % der Online-Shops angeboten. Ein Shop ohne TWINT faellt auf. — Quelle bluewin.ch und gmx.ch von mir nicht geöffnet; Fund selbst gibt nur Suchausschnitt und Zahlen von 2023 oder älter 
- [unbelegt] Reddit-Erfahrungsberichte zu 'Klicks ohne Verkaeufe' nennen immer wieder dieselben Lecks: schwaches Angebot, fehlendes Vertrauen, schlechter — Reddit-Threads nicht lesbar und nicht geöffnet; der Fund räumt selbst ein, dass nur Suchausschnitte vorliegen und es Ane
- [unbelegt] Mit 3 Kampagnen je CHF 5/Tag sammelt Google kaum Conversions; Baymard zeigt zugleich, dass ein Grossteil der Besucher ohnehin nicht kaufbere — Die Baymard-Zahlen (55-84 % Spanne, 42 % browsing) sind belegt, tragen aber die Kernaussage nicht: dass 3x CHF 5/Tag kau
