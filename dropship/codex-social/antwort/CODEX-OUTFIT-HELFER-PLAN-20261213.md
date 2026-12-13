# Ein Outfit in drei Entscheidungen

> Empfehlung für LuxeStyle. Eine eigene Seite /pages/outfit-helfer in Deutsch und Französisch. Kein zusätzliches Abo, keine Kundenfotos. Zuerst auf einer Theme-Kopie prüfen.

## So kauft die Kundin ein

«Fürs Büro, lieber schlicht, bis CHF 100.» Zuerst wählt sie Anlass und Stil, dann das Budget. Die Grösse wählt sie separat für jedes Kleidungsstück. Ein vorhandener Artikel kann den Start vorgeben, etwa «Was passt zu dieser Jeans?».

Die Seite zeigt zwei Kombinationen nebeneinander, auf dem Handy untereinander. Jedes Teil hat ein echtes Variantenfoto, den CHF-Preis, «Tauschen» und «Weglassen». Ein kurzer Satz erklärt die Kombination. Beispiel «Die schmale Tasche lässt den weiten Schnitt der Jeans sichtbar.» Bei fehlender Grösse oder Farbe eine Alternative anbieten.

Der Knopf zeigt Anzahl und Summe der gewählten Teile, zum Beispiel «3 Teile in den Warenkorb · CHF 89.70». Versand separat aus den gültigen Shopregeln anzeigen. Ist eine passende Variante nicht mehr erhältlich, bleibt die übrige Auswahl erhalten. Das Budget wird nie stillschweigend überschritten.

## Welche Lösung lohnt sich?

**Eigene Seite mit Liquid und JavaScript.** Geschätzt 3–5 Arbeitstage und danach etwa eine Stunde Pflege pro Woche. CHF 0 zusätzliche monatliche App-Gebühr. Sie kann den Schritt vom Einzelartikel zum passenden zweiten Teil verkürzen. Falsche Zuordnungen und fehlende Grössen sind die grössten Risiken.

**[Lookfy](https://apps.shopify.com/lookfy-lookbook-gallery-1) als fertige Galerie.** Geschätzt ein halber bis ein Arbeitstag. Eine Galerie mit 50 Fotos gratis, zehn Galerien für USD 5.99 pro Monat. Deutsch und Französisch gelistet. Einfaches Stöbern in fertigen Looks, Budgetlogik und gemeinsames Hinzufügen vorher prüfen. Keine Kundenfotos nötig. Zugriffe auf Besucherdaten, Bestellungen und Theme vorab prüfen.

**[Antla](https://apps.shopify.com/antla) für virtuelle Anprobe.** Geschätzt 1–2 Tage Integration plus Datenschutzprüfung. USD 19.99 je 30 Tage für 100 Anproben, danach USD 0.16 je weitere. Englisch gelistet. Ein Bild könnte die Wirkung veranschaulichen, belegt keine Passform. [Löschung binnen 72 Stunden](https://antla.io/privacy-policy) und [Speicherung in den USA](https://antla.io/subprocessorslist) widersprechen der Vorgabe ohne Fotospeicherung. Ausgeschlossen.

**KI ohne Fotospeicherung.** Frühestens nach einem separaten Machbarkeitstest von geschätzt 5–10 Tagen. Nur im Browser, ohne Upload, Protokollierung oder dauerhafte Ablage. Keine Inferenzgebühr eines Cloud-Dienstes, laufende Modellpflege und Lizenzkosten offen. Verzerrte Schnitte oder Farben können die Auswahl verschlechtern.

Preise laut Anbieter am 13.12.2026. Für beide Apps wären CHF, DE/FR, Datenbearbeitung und der Schweizer Kaufweg vor einem Einsatz zu prüfen. Zeiten und Wirkungen sind Schätzungen.

---

# Auftrag für Claude Code

> Pilot mit sechs von Hand geprüften Kombinationen für Alltag, Büro und Abend. Pro Anlass je ein Ausgangslook für Damen und Herren. Keine Installation, keine automatische Veröffentlichung.

## 1. Die richtigen Teile kombinieren

Als Basis Oberteil und Hose oder ein Kleid wählen. Schuhe, Tasche und Schmuck bleiben optional. Gleicher Anlass und kompatible Farbfamilien zuerst, bei gleicher Eignung belegtes Schweizer Lager vorziehen. Pro Rolle ein Teil. Bei fehlender Auswahl den nächsten passenden Artikel zeigen oder die Rolle offenlassen.

Die bestehenden Tags `sort-*` und `kat-*` liefern Kandidaten. Die geprüfte schwarze Jeans trägt sort-damen-jeans-ripped und kat-jeans. Die Canvas-Tasche hat Damen- und Herrentags. Tags allein reichen deshalb nicht. Neue Metafelder im Namensraum lux vorschlagen. outfit_rolle, outfit_anlass, outfit_stil und outfit_farbgruppe bleiben zunächst leer. Erst nach Sichtprüfung outfit_freigabe setzen.

Nur aktive, im Onlineshop angebotene Varianten mit bestätigter Kaufbarkeit, CHF-Preis, passendem Bild und gültiger ID anbieten. Verfügbarkeit, Bestandstracking und Verkaufsregel zusammen prüfen. Keine Grössen-, Gesundheits- oder Liefergarantien. Versandfenster nur je belegter Route, etwa 10–20 Werktage bei Direktversand oder 2–3 bei bestätigtem CH-Lager. Bei gemischten Warenkörben getrennt zeigen.

## 2. Neue Artikel und Warenkorb

Die bestehende tägliche Routine in fixer_keepalive.sh sieht sort_tags_nachtragen.py mit sort_tags_regeln.json vor. Sie prüft höchstens 400 neue aktive Artikel und überspringt bereits teilweise getaggte Produkte. Ein erfolgreicher Lauf ist damit nicht belegt. Neue CJ-Artikel über passende automatische Kollektionen als Kandidaten nachziehen. Bei auswahl-offen, fehlender Zuordnung oder ungeklärten Grössen sperren. Kein neuer Zeitplan.

In einer unveröffentlichten Kopie nur die kleine Auswahl laden. Vor dem Hinzufügen selectedOptions, Preise und IDs erneut prüfen. Über die [Shopify Cart API](https://shopify.dev/docs/api/ajax/reference/cart) alle gewählten Varianten einmal mit items an window.Shopify.routes.root + 'cart/add.js' senden. Doppelklick sperren. Bei Fehlern oder unklarer Antwort cart.js lesen, Mengen mit dem vorherigen Stand abgleichen und nur fehlende Teile erneut anbieten. DE/FR, Tastatur, Mobilansicht, Grenzbudget und Ausverkauf testen.

## 3. Prüfen und entscheiden

Erst nach Freigabe 14 volle Tage mit statischen Looks, dann 14 mit dem Helfer auf derselben URL bei gleicher Platzierung messen. Den Starttag auslassen. ShopifyQL mit den jeweiligen Datumsgrenzen ausführen.

    FROM sessions SHOW sessions, sessions_with_cart_additions
    WHERE human_or_bot_session = 'human' AND landing_page_path IN
    ('/pages/outfit-helfer', '/fr/pages/outfit-helfer')
    GROUP BY landing_page_path SINCE YYYY-MM-DD UNTIL YYYY-MM-DD

Quote je Sprache = Einstiegssitzungen mit mindestens einer Warenkorbzugabe geteilt durch alle menschlichen Einstiegssitzungen. Interne Wechsel fehlen. Bei weniger als 200 Sitzungen pro Zeitraum und Sprache bleibt die Wirkung offen. Ab 20 % relativem Rückgang statische Fassung bevorzugen. Bei falschem Preis, doppeltem Hinzufügen oder falscher Variante sofort abbrechen. Saison und Besucherquellen berücksichtigen. Keine Verkaufszuordnung.
