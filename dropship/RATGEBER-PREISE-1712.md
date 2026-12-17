# Ratgeber-Preise 17.12.2026 — Blog-Artikel nennen den Shop-Preis

**Anlass:** Bei der FR-Übersetzung (17.12.) fiel auf, dass Blog-Artikel Preise nennen, die nicht mehr zum Shop passen — Salzlampe «CHF 24.90» (Shop 26.90),
Retro-Sonnenbrille 39.90 (Shop 16.90), Slow-Feeder-Napf 15.90 (Shop 19.90) samt Kombi-Summe «= CHF 32.80».

**Werkzeug:** `automation/ratgeber_preise_wache.py` (Trockenlauf / `SCHARF=1` / `--wache` / `--selbsttest`; Regel im Kopf des Skripts).
Täglich in `tools/taegliche_pruefungen.py`: `RATGEBER-PREISE` (nur `--wache`, liest nur) und `RATGEBER-PREISE-TEST` (37 Kanarien, Mutationsprobe 19/19).
Sicherung vor dem Schreiben: `dropship/ratgeber-preise-1712/vorher.json` (102 Artikel, DE body/summary + FR-Fassung).

## Zahlen

| | vorher | nachher |
|---|---|---|
| Artikel geprüft (Ratgeber 330 + Magazin 30) | 360 | 360 |
| Preis-Abweichungen | **301** in 104 Artikeln | **5** in 5 Artikeln (Grenzfälle, s. unten) |
| davon eindeutig korrigiert | – | 296 Stellen in 102 Artikeln |
| FR-Übersetzungen dieser Artikel | 17 vorhanden, 0 outdated | 17 nachgezogen (translationsRegister, frischer Digest), 0 outdated |

Art der Korrekturen: 283 Preise nach oben, 12 nach unten (die Shop-Preise sind seit dem Schreiben der Artikel überwiegend gestiegen);
103 davon als «ab CHF <min>» (Produkt hat mehrere Variantenpreise, der Textpreis war keiner davon — «für CHF x» wird dabei zu «ab CHF y»);
1 Summe neu gerechnet (Muttertag-Kombi Halsband 16.90 + Napf 19.90 = **CHF 36.80**, DE und FR); «(Stand JJJJ-MM-TT)» hinter einem korrigierten Preis trägt jetzt 2026-12-17.
Nur `body`; in `summary` stand kein abweichender Preis.

## Regel in Kürze

- Preis gehört zum nächsten Produktlink davor im selben Abschnitt (p/li/tr/h*, jede äussere Karte = ein Abschnitt), Preis im Linktext zu diesem Link,
  Preis in einer Zwischenüberschrift zum einzigen Produkt bis zur nächsten Überschrift; Satzende, «und im/sowie …» oder ein schon vergebener Preis dazwischen trennen.
- Nie verglichen: Versand/Gratis-Schwelle/Budget («unter CHF 60»), Vergleichspreis («statt», `<s>`), Näherung («rund»), Stückpreis («pro Brille»), Alt-Texte.
- Soll = Shop-Preis (ein Preis) bzw. «ab» = minVariantPrice; ok, wenn der Textpreis irgendeine Variante ist. Nur ACTIVE-Produkte.
- Sprungschutz: Faktor Soll/Ist ausserhalb 0.55–1.8 → Grenzfall, ausser gesichtet (`FREIGABE_SPRUNG`, 8 Paare: Fitness-Yogamatte 10 mm ×4, Retro-Sonnenbrille ×2, Rettangolo-Uhr, Keramik-Trinkbrunnen).

## Grenzfälle — bewusst NICHT angefasst (Wache bleibt ⚠️, bis sie von Hand gelöst sind)

1. **Herrenuhr «mit Saphirglas / 316L / sieht aus wie 500 Franken» für CHF 129.90** → Link zeigt auf «Herren-Quarzuhr mit Kalender und Edelstahlarmband» (CHF 16.90).
   Drei Artikel: `magazin/vatertag-2026-die-perfekten-geschenke`, `magazin/geschenk-guide-2026-fuer-jeden-typ`, `ratgeber/vatertag-geschenke-schweiz-2026`.
   Den Preis auf 16.90 zu setzen, liesse die Eigenschaften eines anderen Produkts stehen → Text umschreiben oder auf eine passende Uhr verlinken.
2. **`magazin/uv400-polarisiert-sonnenbrillen-guide`**: «Unser 5er-Sonnenbrillen-Set … CHF 39.90 — das macht CHF 7.98 pro Brille»; verlinkt ist die Einzelbrille (CHF 16.90).
3. **`ratgeber/handstaubsauger-kaufen-saugkraft-akku-ratgeber`**: Karte «Kabelloser Mini-Staubsauger 5000Pa CHF 14.90» → Produkt «Kabelloser Mini-Staubsauger mit Gebläse», Sets ab CHF 44.90 (Name ≠ Produkt).

Ausserdem nicht Teil der Wache: Preise ohne Produktlink (z. B. Karten, die auf eine Kollektion zeigen: «Sisal Kratzbaum 40 cm CHF 64.90», «Yoga-Matte mit Grip CHF 80.90»,
«Spinnennetz weiss CHF 24.90») — ohne Produkt kein Soll-Preis.

## Geänderte Artikel (102)

- `magazin/10-wellness-geschenke-unter-chf-50-2026 (7)`
- `magazin/9-geschenkideen-fur-frauen-unter-chf-60-muttertag-geburtstag-amp-mehr (7)` · FR nachgezogen
- `magazin/baby-schlaft-nicht-7-tipps-die-wirklich-helfen (5)`
- `magazin/echtleder-vs-kunstleder-wallet-kauf-guide (4)`
- `magazin/fitness-ohne-gym-5-effektive-ubungen-fur-zuhause-2026 (6)`
- `magazin/geschenke-die-eindruck-machen (3)`
- `magazin/home-office-5-lifehacks-gegen-augenschmerzen-amp-kopfweh (1)`
- `magazin/hund-im-dunkeln-so-bleibt-dein-vierbeiner-sicher-komplettguide (1)`
- `magazin/manner-geschenke-unter-50-chf-7-ideen-die-wirklich-ankommen (3)` · FR nachgezogen
- `magazin/reise-gadgets-2026-7-must-haves-fur-jeden-trip (4)` · FR nachgezogen
- `magazin/saphirglas-vs-mineralglas-uhrenkauf-guide (2)`
- `magazin/silk-pillowcase-bringt-sie-wirklich-was-dermatologen-test-2026 (4)` · FR nachgezogen
- `magazin/ultimative-self-care-routine-wellness-hacks (4)`
- `magazin/vatertag-2026-die-perfekten-geschenke (3)`
- `magazin/welcher-aroma-diffuser-passt-zu-dir-guide-2026 (4)`
- `magazin/wellness-routine-100-chf (4)`
- `ratgeber/1-august-geschenke-gastgeschenke-schweiz-2026 (3)`
- `ratgeber/akkuschrauber-bohrmaschine-kaufen-der-werkzeug-guide (2)`
- `ratgeber/akupressurmatte-anwendung-wirkung (3)`
- `ratgeber/anti-aging-serum-hyaluron-vitamin-c-routine (5)`
- `ratgeber/aroma-diffuser-kaufen-der-grosse-ratgeber-2026 (3)`
- `ratgeber/auto-zubehoer-2026-ratgeber (3)`
- `ratgeber/bar-wein-zuhause-2026-ratgeber (1)`
- `ratgeber/beauty-tools-zuhause-glatteisen-lockenstab-gesichtspflege (4)`
- `ratgeber/beleuchtung-lampen-2026-ratgeber (3)`
- `ratgeber/besser-schlafen-7-wellness-gadgets (2)`
- `ratgeber/bluetooth-kopfhoerer-anc-kaufratgeber (1)`
- `ratgeber/bluetooth-speaker-wasserdicht-outdoor-guide (4)`
- `ratgeber/camping-outdoor-2026-ausruestung (2)`
- `ratgeber/caps-sommerhuete-2026-sonnenschutz-stil (3)`
- `ratgeber/cashmere-decke-pflege-einrichtungstipps (2)` · FR nachgezogen
- `ratgeber/chronograph-oder-automatik-uhrwerke-verstehen-die-richtige-uhr-wahlen (1)` · FR nachgezogen
- `ratgeber/damenmode-grossen-richtig-messen-der-grossen-guide (4)`
- `ratgeber/die-richtige-armbanduhr-quarz-automatik-oder-digital (3)`
- `ratgeber/duftkerzen-sojawachs-vs-paraffin-ratgeber (2)`
- `ratgeber/echtleder-accessoires-pflegen-anleitung (5)`
- `ratgeber/edelstahl-schmuck-langlebig-hautfreundlich-gunstig (1)`
- `ratgeber/edelstahl-schmuck-pflege-hypoallergen (2)` · FR nachgezogen
- `ratgeber/erste-august-schweiz-edition-looks-deko-2026 (3)`
- `ratgeber/faszienrolle-uebungen-anleitung (9)`
- `ratgeber/fitness-zuhause-2026-heimtraining-ausruestung (1)`
- `ratgeber/french-press-perfekter-kaffee-anleitung (4)`
- `ratgeber/fussballtrikot-bedrucken-2026-name-nummer (1)`
- `ratgeber/fussballtrikots-wm-2026-schweiz-kaufen (1)`
- `ratgeber/garten-balkon-2026-ideen (2)`
- `ratgeber/geschenkboxen-sets-verschenken-ideen (3)`
- `ratgeber/geschenke-fuer-frauen-2026-schweiz (3)` · FR nachgezogen
- `ratgeber/geschenke-fuer-maenner-2026-schweiz (3)` · FR nachgezogen
- `ratgeber/geschenkideen-schweiz-2026-fur-sie-fur-ihn-jeden-anlass (3)`
- `ratgeber/grill-ratgeber-gas-holzkohle-oder-elektro (1)`
- `ratgeber/gurtel-guide-breite-material-schnalle-richtig-wahlen (4)` · FR nachgezogen
- `ratgeber/haarstyling-zuhause-2026-ratgeber (4)`
- `ratgeber/halloween-kostuem-damen-12-ideen-ratgeber (1)`
- `ratgeber/handstaubsauger-kaufen-saugkraft-akku-ratgeber (2)`
- `ratgeber/handy-zubehoer-ratgeber-huelle-halterung-laden (3)`
- `ratgeber/haustier-erstausstattung-checkliste-fur-hund-katze (2)`
- `ratgeber/haustierzubehoer-2026-hund-katze-ratgeber (2)`
- `ratgeber/hautpflege-routine-2026-die-richtige-reihenfolge-schritt-fur-schritt (3)` · FR nachgezogen
- `ratgeber/herren-hemden-richtig-kombinieren-business-bis-casual (4)`
- `ratgeber/herren-sommer-look-leinen-2026 (3)`
- `ratgeber/himalaya-salzlampe-wirkung-mythen (3)` · FR nachgezogen
- `ratgeber/hochzeitsgeschenke-schweiz-ideen (3)`
- `ratgeber/hundezubehor-leine-halsband-bett-spielzeug-richtig-wahlen (1)`
- `ratgeber/kaffeevollautomat-siebtrager-oder-kapsel-der-kaffee-guide (1)`
- `ratgeber/knipex-profi-zangen-welche-brauchst-du-wirklich (1)`
- `ratgeber/kuechenhelfer-2026-gadgets-haushalt (2)`
- `ratgeber/make-up-beauty-basics-2026 (1)`
- `ratgeber/minimalistisch-einrichten-wohnaccessoires (3)`
- `ratgeber/modellbau-fur-einsteiger-das-richtige-set-werkzeug (3)` · FR nachgezogen
- `ratgeber/moissanite-vs-diamant-vergleich (1)`
- `ratgeber/nackenverspannung-loesen-zuhause (4)`
- `ratgeber/nagel-manikure-zuhause-uv-lampe-press-on-polygel-der-anfanger-ratgeber (2)`
- `ratgeber/partner-geschenke-couple-sets-ideen-fur-verliebte-2026 (3)`
- `ratgeber/reise-gadgets-packtipps-handgepaeck (3)`
- `ratgeber/rfid-schutz-geldboerse-erklaert (1)`
- `ratgeber/roecke-fuer-maenner-guide (2)` · FR nachgezogen
- `ratgeber/rucksack-fur-alltag-uni-reise-der-grosse-rucksack-guide (1)`
- `ratgeber/rucksack-kaufen-2026-ratgeber (4)`
- `ratgeber/schmuck-verschenken-2026-geschenkideen (1)`
- `ratgeber/schuhe-pflegen-auswaehlen-2026 (3)`
- `ratgeber/schweiz-design-selbst-gestalten-tasse-shirt-tasche (1)`
- `ratgeber/self-care-routine-aufbauen-guide-anfaenger (3)`
- `ratgeber/smartwatch-einsteiger-ratgeber-2026 (2)`
- `ratgeber/socken-struempfe-2026-ratgeber (2)`
- `ratgeber/sommerkleider-2026-welche-schnitte-stehen-dir (2)`
- `ratgeber/sommerkleider-trends-2026-die-schonsten-looks-fur-die-schweiz (4)`
- `ratgeber/sommerschuhe-2026-sandalen-sneaker-espadrilles-im-trend (1)`
- `ratgeber/stimmungslicht-led-deko-gemutliches-zuhause-2026 (3)`
- `ratgeber/suesswasserperlen-schmuck-echt-erkennen-pflege (2)`
- `ratgeber/thermosflasche-edelstahl-vorteile-vergleich (9)`
- `ratgeber/trainingsanzug-jogging-set-2026-ratgeber (1)`
- `ratgeber/trinkbrunnen-katzen-groesse-material-ratgeber (3)`
- `ratgeber/trockene-heizungsluft-winter-luftbefeuchter (6)` · FR nachgezogen
- `ratgeber/vatertag-geschenke-schweiz-2026 (5)`
- `ratgeber/ventilator-sommerhitze-ratgeber (3)`
- `ratgeber/wellness-geschenke-selfcare-ideen (3)`
- `ratgeber/werkzeug-grundausstattung-das-gehort-in-jeden-haushalt (3)`
- `ratgeber/werkzeug-grundausstattung-was-jeder-haushalt-heimwerker-braucht (3)`
- `ratgeber/winter-warme-zuhause-heizdecke-kuscheldecke-co-richtig-wahlen (3)` · FR nachgezogen
- `ratgeber/wireless-charger-3in1-ratgeber (4)`
- `ratgeber/wohnen-gemutlich-einrichten-deko-tipps-fur-jeden-raum (4)` · FR nachgezogen
- `ratgeber/yoga-anfaenger-zuhause-starten (3)`

## Handfälle gelöst (17.12.2026, später) — Wache seither `RATGEBER-PREISE: ok — 360 Artikel` (Exit 0)

Sicherung vorher: `dropship/ratgeber-preise-1712/handfaelle_vorher.json` (11 Artikel, DE body/summary + FR-Fassung). Je Artikel genaue Textersetzung
(jede alte Stelle genau 1× gefunden, sonst Abbruch), Rücklese = geschrieben; FR per translationsRegister mit frischem Digest, danach `outdated: false`.

1. **Herrenuhr (3 Artikel)** — Link von «Herren-Quarzuhr mit Kalender» (CHF 16.90, Gehäuse aus Legierung, kein Saphir/316L) auf
   **«Herrenuhr aus Edelstahl Quarz-Set»** `herrenuhr-aus-edelstahl-wasserdichtes-quarz-se-412224` (CHF 45.90, ACTIVE, lieferbar) umgestellt.
   Beleg Produktseite: 316L-Edelstahl (Gehäuse + Armband), Saphirglas, japanisches Quarzwerk, 40 mm / 8 mm; Wasser: «spritzwassergeschützt, kein Prüfwert» (Foto gesichtet: klassische Stahluhr, «Sapphire»).
   - `magazin/vatertag-2026-die-perfekten-geschenke`: «sieht aus wie eine 500-Franken-Uhr, kostet aber nur CHF 129.90» → «ist schlicht, flach und solide gebaut – für CHF 45.90»;
     Liste: 🇨🇭 316L → «🔩 Gehäuse und Armband aus 316L-Edelstahl», «50m wasserdicht» → «Spritzwassergeschützt im Alltag (nicht zum Schwimmen)», «In edler Geschenkbox» → «40 mm Gehäuse, nur 8 mm flach»;
     Zitat «Marco K. aus Bern … 500-Franken-Uhr» entfernt (keine belegbare Bewertung, gehörte zu keinem echten Kauf dieser Uhr).
   - `magazin/geschenk-guide-2026-fuer-jeden-typ`: «(CHF 129.90)» → «(CHF 45.90)»; «hält Jahrzehnte» → «316L-Edelstahl und japanisches Quarzwerk», «In Geschenkbox» → «Flach am Handgelenk: 8 mm Gehäusehöhe».
   - `ratgeber/vatertag-geschenke-schweiz-2026`: beide Links umgestellt, CHF 45.90, «Wasserdichtigkeit bis 50 Meter» → spritzwassergeschützt, nicht zum Schwimmen.
2. **`magazin/uv400-polarisiert-sonnenbrillen-guide`** — kein 5er-Set aktiv im Shop. Absatz auf eine Einzelbrille umgeschrieben, verlinkt jetzt
   **«Polarisierte Sonnenbrille»** `polarisierte-sonnenbrille-625800` (CHF 16.90; Beleg: polarisiert, UV400/ANSI Z80.3, ca. 39 g, 3 Farben) — die bisher
   verlinkte Retro-Brille nennt nur «UV-Schutz», nicht UV400, und hätte dem eigenen Rat des Artikels («UV400 nicht angegeben → nicht kaufen») widersprochen.
   Federscharniere/Schutzbeutel/«CHF 7.98 pro Brille» gestrichen, der Satz «5 Brillen für unter CHF 50 ist realistisch» ersetzt.
3. **`ratgeber/handstaubsauger-kaufen-saugkraft-akku-ratgeber`** — Karte «Kabelloser Mini-Staubsauger 5000Pa · CHF 14.90» → «Kabelloser Mini-Staubsauger mit Gebläse · ab CHF 44.90» (= Produkt, min. Variantenpreis).
4. **Preisspannen = Shop min–max:** cashmere-decke (Regenbogen-Decke 18.90–19.90 → **22.90–23.90**, DE + FR), french-press (20.90–26.90 → **20.90–27.90**),
   nachhaltiges-badezimmer (Badematte 24.90–39.90 → **27.90–39.90**), action-cam… und drohnen-ratgeber… (8K-Drohne 190.90–279.90 → **178.90–250.90**).
   `ratgeber/roecke-fuer-maenner-guide`: Karte «Gelbe One-Shoulder-Kleider» in DE und FR **entfernt** — der Shop hat keinen Herrenrock/Kilt (Kollektion `sub-roecke`: alle Damen).
   ⚠️ Offen (nicht Teil dieses Auftrags): der Block «Passend dazu im Shop» dieses Artikels zeigt weiter zwei Damenkleider + DIY-Stoff — gehört thematisch neu bestückt.
