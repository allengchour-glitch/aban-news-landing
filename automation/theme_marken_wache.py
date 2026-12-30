#!/usr/bin/env python3
"""theme_marken_wache.py — prüft täglich, ob unsere Theme-Änderungen noch im LIVE-Theme stehen (21.10.2026).

ANLASS: Ein Horizon-Update, ein Theme-Editor-Speichern oder eine App überschreibt Theme-Dateien still. Für die Patches der Startseite
(startseite_schlank_patch.py) und die Organisation-Auszeichnung (google_org_richtlinien.py) gibt es eigene Wächter; die kleinen Einzel-
Änderungen hatten keinen. Erster Eintrag: Blog-Seitenleiste (Spähtrupp wf_32ed9d12 L3: der Ratgeber zeigte nur 50 von 306 Artikeln, 256 hatten
keinen einzigen internen Link vom Blog-Index; seit 21.10. 24 je Seite mit Seiten-Links).

Jede Marke = (Datei, Text, Bedeutung). Neue Theme-Änderung → Zeile in MARKEN, dann meldet die Ampel, sobald sie verschwindet.
  python3 automation/theme_marken_wache.py            prüft live, schreibt dropship/_theme_marken_stand.json, Ausgabe «FERTIG …»
  python3 automation/theme_marken_wache.py --selbsttest | --zeile
"""
import datetime as dt, json, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
STAND = os.path.join(REPO, "dropship", "_theme_marken_stand.json")
STALE_H = 36

MARKEN = [
    ("sections/main-blog.liquid", "LUX-BLOG-PAGINATE", "Blog-Index mit 24 Artikeln je Seite und Seiten-Links (21.10.2026)"),
    ("sections/main-blog.liquid", "pagination-controls", "Blog-Index rendert die Seitenleiste"),
    ("snippets/pagination-controls.liquid", "pagination__list", "Seitenleisten-Baustein des Themes ist vorhanden"),
    ("snippets/product-grid.liquid", "LUX-SEITENNAV", "Pagination-Pilot: Seitenlinks unter dem Raster der 12 Pilot-Kollektionen (21.10.2026, dropship/PAGINATION-PILOT-2026-10-21.md)"),
    ("sections/product-information.liquid", "LUX-VIDEO-JSONLD", "VideoObject-Block auf Produktseiten mit Video-Medium, 547 Seiten (22.10.2026, dropship/VIDEO-AUSZEICHNUNG-2026-10-22.md; Rückweg video_auszeichnung_einbauen.py --zurueck)"),
    ("sections/product-information.liquid", "date: '%Y-%m-%dT%H:%M:%S%:z' | json", "uploadDate der Produktvideos mit Uhrzeit und Zeitzone (30.12.2026, Mail der Search Console; Sicherung theme_backup/product-information.liquid.vor-uploaddate-3012)"),
    ("sections/product-information.liquid", '"@type": "VideoObject"', "VideoObject-Ausgabe selbst (nicht nur der Kommentar)"),
    ("sections/product-information.liquid", "replace_first: '\"@type\":\"Product\",'", "Bewertungs-Logik (aggregateRating) des Product-JSON-LD vom 22.09.2026 — der Video-Einbau darf sie nicht berühren"),
    ("layout/theme.liquid", "LX-WARENKORB-WARTET-0312", "Rückkehr-Hinweis «Dein Warenkorb wartet» (03.12.2026, automation/warenkorb_wartet_0312.py; Rückweg: Block von der Marke bis endunless löschen oder --zurueck)"),
    ("sections/product-information.liquid", "LX-KAUFLEISTE-0312", "Handy-Kaufleiste «Auswählen»: CSS-Block + Attribut data-lx-leiste (03.12.2026, automation/kaufleiste_0312.py; Rückweg --zurueck)"),
    ("sections/product-information.liquid", "LX-KNOPFTEXT-1612", "Handy-Kaufleiste: Knopf mit Text «In den Warenkorb»/«Ajouter au panier» statt nur Symbol (16.12.2026, automation/knopftext_1612.py; Rückweg --zurueck)"),
    ("assets/sticky-add-to-cart.js", "LX-KAUFLEISTE-0312", "Handy-Kaufleiste: eigene Wahl merken (#lxGewaehlt/#lxLabel, 03.12.2026, automation/kaufleiste_0312.py; Rückweg --zurueck)"),
    ("assets/sticky-add-to-cart.js", "lxZurAuswahl", "Tipp auf «Auswählen» scrollt zur Variantenwahl statt zum Kaufknopf-Block (04.12.2026, dropship/theme-reibung-0312/apply.mjs PUNKT=auswahl; Rückweg ZURUECK=1 LIVE=1)"),
    ("layout/theme.liquid", "LX-COOKIE-OBEN-CART-0312", "Warenkorbseite am Handy: Cookie-Banner oben statt über «Zur Kasse» (04.12.2026, dropship/theme-reibung-0312/apply.mjs PUNKT=banner; Rückweg ZURUECK=1 LIVE=1)"),
    ("layout/theme.liquid", "LX-FR-COOKIE-0312", "Cookie-Banner auf /fr/ französisch (03.12.2026, automation/fr_cookie_0312.py; Rückweg --zurueck)"),
    ("snippets/mega-menu-list.liquid", "LX-FR-MEGAMENUE-0712", "Mega-Menü «Alles ansehen» auf /fr/ französisch, Deutsch byte-gleich (07.12.2026, automation/theme_satz_fr_0712.py; Rückweg --zurueck)"),
    # 03.12.2026 Top-Landeseiten-QA (dropship/LANDESEITEN-QA-0312.md) — jede Änderung mit Skript, Sicherung und --zurueck
    ("layout/theme.liquid", "LX-GRID5-KOPF-0312", "5-Spalten-Regel des Desktop-Rasters im Kopf; ohne sie springt das Raster (CLS 0,3) — automation/grid5_kopf_0312.py"),
    ("layout/theme.liquid", "LX-KLEINKRAM-0312", "Lieferdatum ohne Umbruch + Filtername «Kategorie» gross — automation/kleinkram_css_0312.py"),
    ("layout/theme.liquid", "LX-RECPLATZ-0312", "«Ähnliche Produkte» reservieren ihre Höhe (CLS beim Nachladen) — automation/rec_platz_css_0312.py"),
    ("layout/theme.liquid", "LX-BESCH-H2-0312", "h2 der Produktbeschreibung kleiner als der Produkttitel — automation/besch_h2_0312.py"),
    ("sections/lx-collection-details.liquid", "LX-DETAILS-ICON-0312", "Aufklapp-Symbol der Zeile «Mehr über …» am Kollektionsende — automation/details_icon_0312.py"),
    ("blocks/buy-buttons.liquid", "D’abord, personnalisez votre article", "französischer Kaufknopf-Ersatz für Designzwang-Produkte (/fr) — automation/fr_designzwang_0312.py"),
    ("snippets/lx-kopf-pfad.liquid", "lx_home_text", "Brotkrume der Kollektionen: «Accueil» statt «Home» auf /fr (Linktext + JSON-LD) — automation/fr_kopfpfad_0312.py"),
    ("templates/product.json", "LX-GEWICHT-G-0312", "Gewichtszeile der Spezifikationstabelle: Gramm statt oz/lb (Printful-Ware) — automation/gewicht_oz_0312.py"),
    ("templates/product.lxszene.json", "LX-GEWICHT-G-0312", "Gewichtszeile der Spezifikationstabelle: Gramm statt oz/lb (Printful-Ware) — automation/gewicht_oz_0312.py"),
    ("templates/product.viele-varianten.json", "LX-GEWICHT-G-0312", "Gewichtszeile der Spezifikationstabelle: Gramm statt oz/lb (Printful-Ware) — automation/gewicht_oz_0312.py"),
    ("templates/product.json", "lx_ov", "Optionszeile der Spezifikationstabelle nur bis 220 Zeichen (keine Textwand bei langen Optionswerten) — automation/optionszeile_0312.py"),
    ("templates/product.lxszene.json", "lx_ov", "Optionszeile der Spezifikationstabelle nur bis 220 Zeichen (keine Textwand bei langen Optionswerten) — automation/optionszeile_0312.py"),
    ("templates/product.viele-varianten.json", "lx_ov", "Optionszeile der Spezifikationstabelle nur bis 220 Zeichen (keine Textwand bei langen Optionswerten) — automation/optionszeile_0312.py"),
    ("templates/product.json", "on contains 'taille'", "Grössen-Block (lux_sizeguide) erkennt auch die französische Option «Taille» — automation/fr_groessenblock_0312.py"),
    ("templates/product.lxszene.json", "on contains 'taille'", "Grössen-Block (lux_sizeguide) erkennt auch die französische Option «Taille» — automation/fr_groessenblock_0312.py"),
    ("templates/product.viele-varianten.json", "on contains 'taille'", "Grössen-Block (lux_sizeguide) erkennt auch die französische Option «Taille» — automation/fr_groessenblock_0312.py"),
    ("templates/product.json", "LX-FR-ANLASS-0312", "Gelber Weihnachts-Kasten (lux_anlass_hinweis) auf /fr französisch, deutsche Ausgabe unverändert — automation/fr_anlass_hinweis_0312.py"),
    ("templates/product.lxszene.json", "LX-FR-ANLASS-0312", "Gelber Weihnachts-Kasten (lux_anlass_hinweis) auf /fr französisch, deutsche Ausgabe unverändert — automation/fr_anlass_hinweis_0312.py"),
    ("templates/product.viele-varianten.json", "LX-FR-ANLASS-0312", "Gelber Weihnachts-Kasten (lux_anlass_hinweis) auf /fr französisch, deutsche Ausgabe unverändert — automation/fr_anlass_hinweis_0312.py"),
    # 06.12.2026 Landeseiten-QA E6 (automation/druck_lieferzeit_0612.py, Rückweg --zurueck): Druck-Variante des gelben Weihnachtshinweises + ehrliche Druck-Lieferzeit im Hilfe-Assistenten
    ("templates/product.json", "LX-DRUCK-WEIHNACHT-0612", "Druck-Variante des gelben Weihnachtshinweises (Druck auf Bestellung, ohne «Direktversand aus Asien») — automation/druck_lieferzeit_0612.py"),
    ("templates/product.lxszene.json", "LX-DRUCK-WEIHNACHT-0612", "Druck-Variante des gelben Weihnachtshinweises (Druck auf Bestellung, ohne «Direktversand aus Asien») — automation/druck_lieferzeit_0612.py"),
    ("templates/product.viele-varianten.json", "LX-DRUCK-WEIHNACHT-0612", "Druck-Variante des gelben Weihnachtshinweises (Druck auf Bestellung, ohne «Direktversand aus Asien») — automation/druck_lieferzeit_0612.py"),
    ("sections/lux-assistent.liquid", "7–14 Werktage oder 10–20 Werktage, je nach Druckpartner", "Hilfe-Assistent nennt für Druck-Ware beide Spannen statt pauschal 7–14 Werktage (E6) — automation/druck_lieferzeit_0612.py"),
    ("templates/cart.json", "LX-FR-WARENKORB-0312", "Vertrauenszeilen im Warenkorb (lux_cart_trust) auf /fr französisch, deutsche Ausgabe unverändert — automation/fr_warenkorb_0312.py"),
    ("snippets/cart-summary.liquid", "LX-FR-WARENKORB-0312", "Versandzeile unter der Summe (.lux-gratisversand) auf /fr französisch — automation/fr_warenkorb_0312.py"),
    ("layout/theme.liquid", "LX-FR-WARENKORB-0312", "Gratis-Versand-Balken (.luxe-ship-bar) auf /fr französisch (Beobachter-Skript nur auf /fr) — automation/fr_warenkorb_0312.py"),
    ("layout/theme.liquid", "LX-DIGITAL-0312", "Warenkorb-Balken: nur digitale Ware = keine Versandkosten — automation/digital_korb_0312.py"),
    ("layout/theme.liquid", "LX-DIGITAL2-0312", "Warenkorb-Balken: Geschenkkarte zählt nicht zur Gratis-Schwelle — automation/digital_korb_0312.py"),
    ("snippets/cart-summary.liquid", "LX-DIGITAL-0312", "Warenkorb-Hinweis: nur digitale Ware = keine Versandkosten — automation/digital_korb_0312.py"),
    ("snippets/cart-summary.liquid", "LX-DIGITAL2-0312", "Warenkorb-Hinweis: Geschenkkarte zählt nicht zur Gratis-Schwelle — automation/digital_korb_0312.py"),
    ("templates/product.json", "LX-GESPERRT-LIEFER-0312", "gesperrte Personalisierung ohne «Bestelle jetzt»-Lieferbox — automation/gesperrt_liefer_0312.py"),
    ("templates/product.json", "je nach Druckpartner dauert es 7–14 oder 10–20 Werktage", "Aufklapptext Druck-Lieferzeit ohne Widerspruch zum Datum — automation/druck_text_0312.py"),
    ("sections/footer-group.json", "LX-POP-FR-0312", "Newsletter-Popup öffnet nicht auf /fr/cart und /fr/account (Sprachvorsilbe in der Seitenprüfung) — automation/popup_fr_0312.py"),
    ("sections/lux-assistent.liquid", "LX-LUXAS-NAV-0312", "Hilfe-Knopf über der Handy-Leiste — automation/luxas_nav_0312.py"),
    ("sections/lx-collection-welten.liquid", "LX-INTRO-KUERZEN-0312", "Kollektions-Einleitung an der Satzgrenze — automation/kollektion_intro_0312.py"),
    ("snippets/lx-intro-kuerzen.liquid", "truncatewords", "Baustein der Einleitungs-Kürzung vorhanden — automation/kollektion_intro_0312.py"),
    ("sections/lx-collection-welten.liquid", "LX-KOLLKOPF-HANDY-1712", "Kollektionskopf am Handy schlank: Preis der ersten Karte im ersten Bildschirm (17.12.2026) — automation/kollkopf_handy_1712.py"),
    # 03.12.2026 abends Design-Politur (Auftrag «Theme-Korrektur»): eine Zeile im global gerenderten Snippet, Rückweg ZURUECK=1 LIVE=1
    ("snippets/lx-ankuendigung-stabil.liquid", "lx-schrift-erben", "Knöpfe, Felder und Auswahllisten erben die Seitenschrift statt Arial (Suche, Merkliste-Herz, Judge.me-Fenster) — dropship/design-politur-0312/apply.mjs"),
    # 07.12.2026 Hero-Pin Platz 3 (Betreiber «entscheide alles selber»): ohne den Liquid-Block zeigt die Startseite keine der 9 Hero-Pins; Platz 3 trägt die Herren-Quarzuhr
    ("sections/luxe-edit-home.liquid", "LX-HERO-PINS-2911", "Block der Hero-Pins: stellt home_hero_products vor die wechselnden Trend-Karten (29.11.2026, dropship/hero-produkte-2911/LIESMICH.md)"),
    # 08.12.2026 Trend-Reihe höchstens 20 Abfragen (9 Pins + 12 wechselnde = 21 Handles; Shopifys all_products kennt je Seite nur 20 → die 21. Karte war eine Dublette der 20.)
    ("sections/luxe-edit-home.liquid", "LX-TREND-LIMIT20-0812", "limit: 20 an der Schleife der Trend-Reihe «Trends entdecken» (08.12.2026, automation/hero_trend_deckel_0812.py; ohne sie erscheint die 21. Karte doppelt, sobald Pins + wechselnde Karten über 20 liegen)"),
    ("templates/index.json", "exquisite-herren-quarzuhr-604500", "Hero-Pin Platz 3 der Startseite = Herren-Quarzuhr (07.12.2026, automation/hero_herrenuhr_0712.py; Rückweg --zurueck). Wird der Pin bewusst gewechselt: diese Zeile anpassen"),
    # 07.12.2026 Sterne-Paket V1 (Betreiber «entscheide alles selber»; automation/sterne_theme_0712.py, Rückweg --zurueck): aggregateRating AUS (< 10 echte Käuferbewertungen) + Herkunftshinweis an den Sternen
    ("sections/product-information.liquid", "LX-STERNE-0712", "Marke des Kommentars über der aggregateRating-Zeile des Product-JSON-LD (07.12.2026, automation/sterne_theme_0712.py)"),
    ("sections/product-information.liquid", "if false and luxe_rc > 0 and luxe_r.rating", "aggregateRating im Product-JSON-LD ist AUSGESCHALTET (nicht nur der Kommentar): Google bekommt keine Sterne aus importierten Lieferanten-Bewertungen, bis ≥ 10 echte Käuferbewertungen da sind; Einschalten nur mit «false and » streichen (sterne_theme_0712.py --pruefen meldet ab 10)"),
    ("templates/product.json", "LX-STERNE-0712", "Herkunftshinweis «Bewertungen überwiegend aus dem Katalog unseres Lieferanten …» an den Sternen und über dem Judge.me-Widget, nur bei Bewertungen (07.12.2026, automation/sterne_theme_0712.py; Rückweg --zurueck)"),
    ("templates/product.lxszene.json", "LX-STERNE-0712", "Herkunftshinweis an den Sternen und über dem Judge.me-Widget auf der Selbst-gestalten-Vorlage (07.12.2026, automation/sterne_theme_0712.py; Rückweg --zurueck)"),
    ("templates/product.viele-varianten.json", "LX-STERNE-0712", "Herkunftshinweis an den Sternen und über dem Judge.me-Widget auf der Viele-Varianten-Vorlage (07.12.2026, automation/sterne_theme_0712.py; Rückweg --zurueck)"),
    # 08.12.2026 Startseiten-Bewertungen: derselbe ehrliche Satz wie auf den Produktseiten («überwiegend aus dem Katalog unseres Lieferanten»), vorher «teilweise vom Hersteller» (automation/startseite_bewertungshinweis_0812.py; Rückweg --zurueck)
    ("locales/de.json", "überwiegend aus dem Katalog unseres Lieferanten übernommen und ins Deutsche übersetzt, nicht von Kundinnen und Kunden unseres Shops", "Hinweis unter den Startseiten-Bewertungen (luxe_home.customer_reviews.disclosure, DE) nennt die Herkunft ehrlich (08.12.2026, automation/startseite_bewertungshinweis_0812.py)"),
    ("locales/fr.json", "issus pour l’essentiel du catalogue de notre fournisseur et traduits en allemand", "Hinweis unter den Startseiten-Bewertungen auf /fr nennt die Herkunft ehrlich (08.12.2026, automation/startseite_bewertungshinweis_0812.py)"),
    ("locales/en.default.json", "mostly taken from our supplier's catalogue", "Ausgangssprache des Hinweises unter den Startseiten-Bewertungen (08.12.2026, automation/startseite_bewertungshinweis_0812.py)"),
    ("templates/product.json", "lx-sterne-herkunft", "der Hinweis-Absatz selbst (CSS-Klasse), nicht nur der Kommentar — Wortlaut «überwiegend aus dem Katalog unseres Lieferanten» (07.12.2026)"),
    # 07./08.12.2026 Kaufleisten am Handy (Betreiber «entscheide alles selber»): POD-Leiste der Selbstgestalten-Seiten (Wächter POD-KAUFLEISTE misst sie im Browser) + Rizinus-Wickel «Schwarz» (E8) + zweiter Tipp
    ("blocks/buy-buttons.liquid", "LX-KAUFLEISTE-POD-0712", "Handy-Kaufleiste der Selbstgestalten-Seiten: Preis + «Jetzt gestalten», kein Kaufknopf ohne Design (07.12.2026, dropship/pod-kaufleiste-0712/apply.mjs; Rückweg ZURUECK=1 LIVE=1)"),
    ("blocks/buy-buttons.liquid", "lspod-leiste__button", "der Knopf der POD-Leiste selbst (CSS-Klasse), nicht nur der Kommentar — an ihm misst tools/pod_kaufleiste_wache.mjs"),
    ("blocks/buy-buttons.liquid", "LX-RIZINUS-SCHWARZ-0712", "Rizinus-Wickel (Gewinnerseite): ein Tipp auf «Schwarz» (oder auf Knöpfe/Gummiband bei Schwarz) endet nie mehr in «Nicht verfügbar», das Skript schaltet auf die nächste vorhandene Ausführung (08.12.2026, dropship/rizinus-schwarz-0712/apply.mjs; Rückweg ZURUECK=1 LIVE=1)"),
    ("blocks/buy-buttons.liquid", "data-lx-rz-varianten", "Rizinus-Block: die Variantenliste (JSON) ist da, nicht nur der Kommentar — ohne sie tut das Skript nichts und «Schwarz» führt wieder in «Nicht verfügbar»"),
    ("assets/sticky-add-to-cart.js", "LX-KAUFLEISTE-ZWEITER-TIPP-0712", "Kaufleiste am Handy: Tipp 1 springt zur Auswahl, Tipp 2 legt die angezeigte Ausführung ein, die Ausführung steht im Knopftext (08.12.2026, dropship/zweiter-tipp-0712/apply.mjs; Rückweg ZURUECK=1 LIVE=1)"),
    ("assets/sticky-add-to-cart.js", "#lxBereitZeigen(an) {", "zweiter Tipp: die Methode des Zustands «bereit» selbst, nicht nur der Kommentar — ohne sie zeigt der Knopf die Ausführung nicht"),
    ("assets/sticky-add-to-cart.js", "this.#lxBereitSeit < 700) return;", "zweiter Tipp: die Tipp-Logik (Doppeltipp-Sperre 0,7 s) — ohne diese Zeile springt die Leiste bei jedem Tipp wieder zur Auswahl und legt nie ein"),
    ("assets/sticky-add-to-cart.js", "lx-kaufleiste-zweiter-tipp-0712", "zweiter Tipp: der Stil-Block des Zustands «bereit» (id des style-Elements) — ohne ihn bleibt der Knopf bei «Auswählen»/Symbol"),
    # 16.12.2026 Warenkorb-Ergänzung (4 von 7 Kassenabbrüchen knapp unter CHF 50): Render-Zeile in cart-summary (Schublade + Seite) + Snippet; Quelle automation/warenkorb_ergaenzung_snippet.liquid
    ("snippets/cart-summary.liquid", "LX-WK-ERGAENZUNG-1612", "Reihe «Für CHF X mehr gratis liefern» unter dem Versandhinweis (Schublade + Warenkorbseite) — automation/warenkorb_ergaenzung_1612.py (SCHARF=1 setzt sie wieder, --zurueck nimmt sie raus)"),
    ("snippets/lx-warenkorb-ergaenzung.liquid", "collections['warenkorb-ergaenzung']", "Snippet der Warenkorb-Ergänzung liest die MANUAL-Kollektion warenkorb-ergaenzung — automation/warenkorb_ergaenzung_1612.py"),
    # 17.12.2026 Menü schlank (dropship/MENUE-SCHLANK-1712.md): Handy-Schublade rendert die 3. Ebene erst in der Hydrierung (eager_loading) — automation/menue_schlank_1712.py, Rückweg SCHARF=1 … --zurueck
    ("snippets/header-drawer.liquid", "LX-MENUE-SCHLANK-1712", "Handy-Menü: 3. Ebene erst im Hydrierungs-Render, Erst-Render «Alles in … ansehen» (−170 KB, −456 Links je Seite)"),
    # 17.12.2026 Mega-Menü schlank (dropship/MEGAMENUE-SCHLANK-1712.md): 3. Ebene des Desktop-Mega-Menüs erst in der Hydrierung + Plus-Symbole ohne Inline-SVG — automation/megamenue_schlank_1712.py, Rückweg SCHARF=1 … --zurueck
    ("snippets/mega-menu-list.liquid", "LX-MEGAMENUE-SCHLANK-1712", "Mega-Menü: 3. Ebene erst im Hydrierungs-Render, Erst-Render Spaltenkopf + «Alle ansehen»"),
    ("snippets/mega-menu-list.liquid", "{%- endfor -%}{%- endif -%}", "Mega-Menü: Schalter lx_mm_schlank schliesst sauber"),
    ("blocks/_header-menu.liquid", "LX-MEGAMENUE-SCHLANK-1712", "Mega-Menü: Höhe nach der Hydrierung nachziehen (sonst 3. Ebene abgeschnitten bei frühem Hover)"),
    ("snippets/header-drawer.liquid", "LX-MEGAMENUE-SCHLANK-1712", "Handy-Schublade: Plus/Minus als CSS-Striche (.lx-plus) statt 91 Inline-SVGs"),
    ("snippets/header-drawer.liquid", "{%- endfor -%}{%- endif -%}", "Handy-Menü schlank: Schalter lx_me3_schlank umschliesst die 3.-Ebene-Schleife"),
    # 16.12.2026 Startseite schlank (HYPD-Hebel 5, dropship/STARTSEITE-SCHLANK-1612.md): alt-Texte statt alt="" (138 von 158 Bildern ohne alt) — automation/startseite_alt_1612.py, Rückweg SCHARF=1 … --zurueck
    ("sections/luxe-edit-home.liquid", "LX-STARTSEITE-SCHLANK-1612", "Startseiten-Bilder mit alt-Text (Produkttitel/Kachelname), Marke oben in der Section"),
    ("sections/luxe-edit-home.liquid", "alt: lx_trend.title }}", "Trends-Reihe (Hero-Pins + wechselnde Karten): alt = Produkttitel"),
    ("snippets/lx-edit-karte.liquid", "alt: p.title }}", "Karte der Pool-Reihen (Technik, Saison, Bereiche, Streetwear, Glamour): alt = Produkttitel"),
    ("sections/luxe-home-reviews.liquid", "alt: review_product.title }}", "Produktbild unter den Startseiten-Bewertungen: alt = Produkttitel"),
    ("snippets/lx-warenkorb-ergaenzung.liquid", "new m.CartAddEvent(", "Schnell-Hinzufügen der Warenkorb-Ergänzung meldet sich beim Theme (Schublade/Seite rendern neu) — ohne fällt es aufs Formular zurück"),
    ("snippets/lx-warenkorb-ergaenzung.liquid", 'formaction="{{ routes.cart_add_url }}"', "Warenkorb-Reihe ohne form[action*=/cart/add]: sonst hält der Gestalter sie für sein Produkt («noch nicht eingerichtet», 23.12.2026, dropship/selbst-gestalten-2312/korbreihe_fix.py)"),
]


def befunde(lesen, marken=None):
    """lesen(dateiname) → Text oder None. Gibt eine Liste Befund-Texte zurück (leer = alles steht)."""
    out = []
    for datei, text, sinn in (marken if marken is not None else MARKEN):
        inhalt = lesen(datei)
        if inhalt is None:
            out.append(f"{datei} fehlt ({sinn})")
        elif text not in inhalt:
            out.append(f"«{text}» fehlt in {datei} ({sinn})")
    return out


def live_lesen():
    from lux_assistent import _gql, theme_id, datei_lesen
    g = _gql()
    tid = theme_id(g)
    cache = {}

    def lesen(name):
        if name not in cache:
            cache[name] = datei_lesen(g, tid, name)
        return cache[name]
    return lesen


def schreiben(b):
    d = {"geprueft": f"{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}", "befunde": b, "marken": len(MARKEN)}
    tmp = STAND + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STAND)


def zeile(jetzt=None, stand=None):
    """Leer = in Ordnung (oder noch nie gelaufen). ⚠️ bei fehlender Marke oder Stand älter als 36 h."""
    pfad = stand or STAND
    if not os.path.exists(pfad):
        return ""
    try:
        s = json.load(open(pfad, encoding="utf-8"))
        alter = ((jetzt or dt.datetime.utcnow()) - dt.datetime.strptime(s["geprueft"], "%Y-%m-%dT%H:%MZ")).total_seconds() / 3600
    except Exception:
        return "⚠️ THEME-MARKEN: Stand unlesbar (dropship/_theme_marken_stand.json)"
    if s.get("befunde"):
        return "⚠️ THEME-MARKEN: " + "; ".join(s["befunde"])[:300] + " — Theme-Update/Editor hat eine Änderung überschrieben?"
    if alter > STALE_H:
        return f"⚠️ THEME-MARKEN: seit {alter:.0f} h nicht geprüft (Takt 24 h) — Log /tmp/theme_marken_wache.log"
    return ""


def selbsttest():
    fehler = []
    ok = lambda b, t: b or fehler.append(t)
    dateien = {"sections/main-blog.liquid": "{% comment %} LUX-BLOG-PAGINATE {% endcomment %} {% render 'pagination-controls' %}",
               "snippets/pagination-controls.liquid": '<ul class="pagination__list">'}
    testmarken = [("sections/main-blog.liquid", "LUX-BLOG-PAGINATE", "t"), ("sections/main-blog.liquid", "pagination-controls", "t"),
                  ("snippets/pagination-controls.liquid", "pagination__list", "t")]       # unabhängig von MARKEN (wächst mit jeder Theme-Änderung)
    ok(befunde(dateien.get, testmarken) == [], "alles da → keine Befunde")
    d2 = dict(dateien, **{"sections/main-blog.liquid": "{% for a in blog.articles %}{% endfor %}"})
    b = befunde(d2.get, testmarken)
    ok(len(b) == 2 and "LUX-BLOG-PAGINATE" in b[0], f"Update überschreibt Blog-Abschnitt → 2 Befunde ({b})")
    d3 = {k: v for k, v in dateien.items() if k != "snippets/pagination-controls.liquid"}
    ok(any("fehlt" in x and "pagination-controls.liquid" in x for x in befunde(d3.get, testmarken)), "Datei fehlt → Befund")
    ok(all(any(m[1] == x for m in MARKEN) for x in ("LUX-BLOG-PAGINATE", "LUX-SEITENNAV")), "echte Liste trägt Blog- und Pilot-Marke")
    # 08.12.2026 Kaufleisten am Handy: die drei Marken stehen in der echten Liste, und fehlt eine in der Live-Datei, schlägt die Wache an (Mutationsprobe)
    kauf = [m for m in MARKEN if m[1] in ("LX-KAUFLEISTE-POD-0712", "LX-RIZINUS-SCHWARZ-0712", "LX-KAUFLEISTE-ZWEITER-TIPP-0712")]
    ok(len({m[1] for m in kauf}) == 3, "echte Liste trägt die Marken POD-Leiste, Rizinus-Schwarz und zweiter Tipp")
    voll = {"blocks/buy-buttons.liquid": " ".join(m[1] for m in MARKEN if m[0] == "blocks/buy-buttons.liquid"),
            "assets/sticky-add-to-cart.js": " ".join(m[1] for m in MARKEN if m[0] == "assets/sticky-add-to-cart.js")}
    ok(befunde(voll.get, [m for m in MARKEN if m[0] in voll]) == [], "Kaufleisten-Dateien mit allen ihren Marken → keine Befunde")
    for marke in ("LX-KAUFLEISTE-POD-0712", "LX-RIZINUS-SCHWARZ-0712", "LX-KAUFLEISTE-ZWEITER-TIPP-0712"):
        datei = next((m[0] for m in kauf if m[1] == marke), None)
        if datei is None:
            continue   # fehlt schon in der Liste: der Test oben hat es gemeldet
        mut = dict(voll, **{datei: voll[datei].replace(marke, "")})
        b2 = befunde(mut.get, [m for m in MARKEN if m[0] in voll])
        ok(any(marke in x for x in b2), f"Mutation: Marke {marke} fehlt in {datei} → Befund ({b2[:1]})")
    import tempfile
    tmp = os.path.join(tempfile.mkdtemp(), "s.json")
    jetzt = dt.datetime(2026, 10, 22, 12, 0)
    ok(zeile(jetzt, tmp) == "", "ohne Stand: leer")
    json.dump({"geprueft": "2026-10-22T08:00Z", "befunde": []}, open(tmp, "w"))
    ok(zeile(jetzt, tmp) == "", "frisch + sauber: leer")
    json.dump({"geprueft": "2026-10-22T08:00Z", "befunde": ["«X» fehlt in y"]}, open(tmp, "w"))
    ok("THEME-MARKEN" in zeile(jetzt, tmp) and "fehlt" in zeile(jetzt, tmp), "Befund → ⚠️")
    json.dump({"geprueft": "2026-10-20T08:00Z", "befunde": []}, open(tmp, "w"))
    ok("nicht geprüft" in zeile(jetzt, tmp), "Stand 52 h alt → ⚠️")
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print("SELBSTTEST OK (Marken fehlen/Datei fehlt/Stand alt)")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zeile" in sys.argv:
        print(zeile() or "OK")
        sys.exit(0)
    print(f"START {dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}", flush=True)
    b = befunde(live_lesen())
    schreiben(b)
    print(f"FERTIG: {len(MARKEN)} Marken geprüft, {len(b)} Befunde" + ("" if not b else " — " + "; ".join(b)))
    if b:
        raise SystemExit("Error: Theme-Marken fehlen — " + "; ".join(b)[:200])
