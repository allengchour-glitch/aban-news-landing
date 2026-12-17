# Sichtbarkeit in Deutschland vorbereiten (17.12.2026)

**Fazit**
1. **Heute:** Bei Google hat DE keinen eigenen Zugang. Der Markt `de-test` ist DRAFT und hat keine Web-Präsenz, hreflang gibt nur `de/fr/it` aus, die Sitemap kennt keine DE-URLs, `de-auswahl` ist noindex, und im Merchant Center gibt es nur das CH-Label `CHF_99383214465`. Trotzdem kamen ohne Zutun 1'642 Impressionen und 16 Klicks aus DE (GSC, 15.09.–14.12., Position 26).
2. **Heute geändert (für CH unsichtbar):** Die SEO-Angaben der Kollektion `de-auswahl` richten sich jetzt nach deutschen Suchbegriffen. Die Kollektion bleibt noindex, steht nicht in der Sitemap und ist nirgends verlinkt.
3. **Vorbereitet, nicht ausgeführt:** API-Aufruf für die Präsenz `/de-de`, das Prüfskript `automation/de_sichtbarkeit_pruefen.py`, das neue Tor T7 und der Vorschlag für das GMC-Schaufenster. Weitere DE-Kollektionen gibt es nur als Vorschlag.
4. **Grösstes Risiko beim Start:** Das GMC-Schaufenster kennt den Tag `markt-de-test` nicht. Es kann DE-Produkte vom Google-Kanal nehmen, und dann fehlen sie auch in CH. 17 der 50 Produkte stehen heute gar nicht auf dem Google-Kanal.

## 1. Ist-Zustand (gemessen 17.12.)
| Punkt | Stand | Quelle |
|---|---|---|
| Märkte | `ch` ACTIVE [CH, LI]; `de-test`, `at-entwurf`, `fr-entwurf` DRAFT; alle mit `webPresences = []` | Admin GraphQL |
| Web-Präsenzen | nur Shop-Ebene: luxestyle.ch `70968934785` (de, + fr/it) und 3× myshopify | Admin `webPresences` |
| hreflang live | `x-default`, `de` → `/`, `fr` → `/fr`, `it` → `/it`; kein `de-DE`, kein `de-CH` | curl Startseite |
| `/de-de/` | 301 → `/`; `?country=DE` ergibt den Kontext CH/CHF | curl |
| Sitemap | Hauptindex 211 Einträge, Unter-Sitemaps für `/fr/` und `/it/`, keine für `/de-de/` | curl, Prüfskript |
| `de-auswahl` | 50 Produkte, `seo.hidden = 1`, `noindex,nofollow` | Admin + curl |
| DE-Publikation 412380397959 | **50/50** Produkte mit Tag `markt-de-test` (die Angabe «0» in DE-TEST-1712 ist veraltet) | Prüfskript |
| GMC 5797470070 | nur Feed-Label `CHF_99383214465`, Länder CH/LI, CHF | HYPD |
| Google-Kanal | 33 von 50 DE-Produkten drauf, 17 fehlen (318 Varianten); 7 mit Schutz-Tag | Bestandsaufnahme |
| GSC | nur Eigenschaft `https://luxestyle.ch/` (URL-Präfix); DEU 1'642 Impr., 16 Klicks, Pos. 26 | HYPD |

**Nicht belegt:**
- ob ein Unterordner eines DRAFT-Markts ausgeliefert wird
- ob CH danach `de-CH` bekommt
- ob die Startseite einen canonical-Tag hat (in der curl-Fassung nicht gefunden, unsere IP bekommt eine Bot-Cache-Kopie; im Browser mit «Quelltext anzeigen» prüfen)

## 2. Was heute geändert ist
**Kollektion `de-auswahl`, SEO-Angaben** (`gid://shopify/Collection/762256589191`), zurückgelesen:

| | vorher | nachher |
|---|---|---|
| SEO-Titel | Neu in Deutschland: unsere Auswahl \| LuxeStyle | **Kleider, Edelstahlschmuck & Automatikuhren \| LuxeStyle** (54 Zeichen) |
| SEO-Beschreibung | 50 ausgewählte Stücke aus Mode, Schmuck, Automatikuhren und Accessoires. Preise in Euro inkl. MwSt., Lieferung in 10–20 Werktagen. | **50 Stücke: Damenkleider, Leinen-Mode, Edelstahlschmuck und mechanische Uhren. Euro-Preise inkl. MwSt., Lieferung 10–20 Werktage, 14 Tage Widerruf.** (146 Zeichen) |

- `seo.hidden = 1` ist unverändert.
- Belegt durch die Tags der 50 Produkte: 13 Kleider (`sort-damen-kleider`), 12 Schmuck (Edelstahl laut Titel), 6 mechanische Uhren (5 davon Automatik), Leinen-Sets und eine Leinenhose.
- Sicherung: `dropship/de-test-1712/sicherung/de-auswahl_seo.vor-sichtbarkeit-1712.json`
- `de_start_1712.py --pruefen` = «aktiv ✓».
- Hinweis: `de_start_1712.py` trägt im Anlege-Zweig noch den alten SEO-Titel. Der Zweig greift nur, wenn die Kollektion fehlt.

## 3. Vorbereitet für das Live-Schalten
- **Web-Präsenz `/de-de`:** `dropship/de-test-1712/web_praesenz_de_live.json`
  - Inhalt: `webPresenceCreate {defaultLocale:"de", subfolderSuffix:"de"}`, danach `marketUpdate(webPresencesToAdd)`, dazu der Rückweg.
  - Nicht vorab ausgeführt, weil die Doku (MarketWebPresence, webPresences) nichts zu DRAFT-Märkten sagt. Die Präsenz könnte also öffentlich werden oder hreflang und Sitemap von CH verändern.
- **Prüfskript:** `automation/de_sichtbarkeit_pruefen.py` liest nur. Es prüft 5 Punkte: HREFLANG, SITEMAP, KOLLEKTION, PUBLIKATION, GMC.
  - Exit 0 + `TOR-OK` nur bei 5/5, sonst Exit 2.
  - GMC wird über ein austauschbares Lesemodul gelesen: `--gmc-json` / `DE_GMC_JSON` (Export aus HYPD `merchant_center_list_products`) oder `--gmc-modul paket.modul:funktion`. Ohne Quelle meldet es UNKLAR, das zählt nie als erfüllt.
  - `--selbsttest`: 18/18, auch als Kopie an einem anderen Pfad. Kanarien: positiv, hreflang `de` ≠ `de-DE`, `/products/de-de-kleid` ≠ Ordner, noindex, 49 Produkte, 17 nicht publiziert, nur CHF, DE mit CHF, EUR-Label eines fremden Markts.
  - Live heute: **1/5** (nur PUBLIKATION ok), Exit 2. So ist es gewollt, solange DE DRAFT ist.
- **Tor T7** in `dropship/tore/de-start.md` (Sicherung `de-test-1712/sicherung/de-start.md.vor-t7-1712`). `python3 tools/tore.py dropship/tore/de-start.md` läuft durch: T7 OFFEN «1/5», Gesamtstand 1 erfüllt / 6 offen.

## 4. Schritt für Schritt beim Live-Schalten (nach T1–T6)
1. **Texte vorher CH-neutral machen:** Mindestens eine DE-Uhr (`mechanische-automatikuhr-im-casual-stil-473344`) trägt im Merchant Center «bei LuxeStyle Schweiz. Gratis-Versand ab CHF 50, 30 Tage Rückgabe». Google würde das in den DE-Feed übernehmen. Wie viele der 50 Produkte betroffen sind, ist nicht gezählt. Diese Zeilen raus oder in einen Theme-Block nur für CH verschieben. Ein Testlauf zählt vorher die Fundstellen.
2. **GMC-Schaufenster abstimmen (PR nach `main`, Betreiber merged):** Vorschlag in `automation/lib/gmc_schaufenster.mjs`, den Tag `markt-de-test` in `NACHFRAGE_TAGS` aufnehmen (Stufe 0). Die Sperren (Sperrtag, nicht lieferbar, schwach bewertet, Lizenz) prüfen weiter zuerst. Danach `PHASE=aufnehmen` für die 17 fehlenden Produkte. Offen ist, ob `niedrig-bewertet-nicht-bewerben` (Sommerkleid ärmellos, Schwarz) als Sperre greift. Falls ja, das Produkt im DE-Katalog ersetzen. **Nicht umgesetzt.**
3. **Präsenz anlegen:** die zwei Aufrufe aus `web_praesenz_de_live.json` ausführen und die ID zurücklesen.
4. **Kollektion freigeben:** `seo.hidden` von `de-auswahl` löschen (Metafeld weg oder 0).
5. **Markt aktivieren** (T6, Betreiber oder Sitzung laut Tor).
6. **Google & YouTube-App:** Wartet man, bis sie den Markt synchronisiert hat, entsteht vermutlich ein Feed-Label `EUR_129884422535`. Das ist abgeleitet aus dem CH-Muster, nicht gemessen. Danach in HYPD `merchant_center_list_products` exportieren und `python3 automation/de_sichtbarkeit_pruefen.py --gmc-json <export>` laufen lassen.
7. **Search Console:** die Sitemap `https://luxestyle.ch/sitemap.xml` neu einreichen (die Unter-Sitemap für `/de-de/` hängt am Index) und die URL-Prüfung für `/de-de/` und `/de-de/collections/de-auswahl` anstossen. Optional eine Domain-Eigenschaft `sc-domain:luxestyle.ch` anlegen (Betreiber-Klick, DNS).
8. **CH-Gegenprobe:** Startseite CH mit Preisen in CHF, Versand 4.90 / gratis ab 50, hreflang `de` oder `de-CH` → `/`. Das GMC-CH-Label ist unverändert.
9. **Tor T7:** `python3 tools/tore.py dropship/tore/de-start.md`. Schlagen HREFLANG oder SITEMAP knapp nach der Umstellung fehl, mit WebFetch gegenprüfen (Bot-Cache unserer IP).

## 5. Weitere DE-Kollektionen (nur Vorschlag, NICHT angelegt)
Technisch ginge es unsichtbar (unpubliziert + `seo.hidden = 1`). Ich habe sie trotzdem nicht angelegt, aus zwei Gründen:
- 55 Skripte in `automation/` rufen `collectionUpdate` auf, darunter Läufe über alle Kollektionen (`versandschwelle_ueberall.py`, `kollektionstexte_nachbessern.py`, `interne_links.py` …). Sie könnten CH-Texte («ab CHF 50») in DE-Kollektionen schreiben.
- Mit 6 Uhren bzw. 12 Schmuckstücken wären die Seiten heute dünn.

Anlegen erst beim Start, wenn die Auswahl wächst (T5: 200–500 Produkte), mit Ausschluss in den Sammelläufen.

| Handle (Vorschlag) | Titel | Regel (alle Bedingungen UND) | heute | Suchbegriff (DE, Ø/Monat) |
|---|---|---|---|---|
| `de-kleider` | Damenkleider – Abend-, Etui- & Boho-Kleider | Tag `markt-de-test` + Tag `sort-damen-kleider` | 13 | abendkleid lang 27'100 · etuikleid 14'800 · boho kleid 9'900 |
| `de-edelstahlschmuck` | Edelstahlschmuck: Armbänder, Ketten & Ringe | Tag `markt-de-test` + Tag `sort-schmuck` | 12 | armband edelstahl damen 1'000 · ohrringe edelstahl 880 · edelstahl kette damen 590 |
| `de-automatikuhren` | Automatikuhren & mechanische Uhren | Tag `markt-de-test` + Tag `such-mechanische-uhren` | 6 | automatikuhr herren 3'600 · mechanische uhr herren 320 |
| `de-leinen` (später) | Leinen-Mode für Damen & Herren | Tag `markt-de-test` + Titel enthält «Leinen» | 3–4 | leinenhose damen 22'200 · leinenhemd herren 9'900 (Saison Mai–Aug) |

Jede neue Kollektion wird bis zum Start mit `seo.hidden = 1` geführt und nur auf «Online Store» publiziert, wenn T6 erfüllt ist.

## 6. Suchnachfrage DE (HYPD `research_get_search_volume`, Germany/German, Ø pro Monat 12/2025–11/2026, Konkurrenz durchgehend HIGH)
| Begriff | Suchen/Monat | CPC € | Saison | passt zur Auswahl |
|---|---|---|---|---|
| sommerkleid damen | 60'500 | 0.58 | Juni 246k, Nov/Dez 8k | ja (Sommerkleider), erst ab März |
| abendkleid lang | 27'100 | 0.63 | ganzjährig 22–33k | ja (Sirène, Fleurette) |
| leinenhose damen | 22'200 | 0.91 | Juni 74k, Nov 2.9k | knapp (Leinen-Sets) |
| etuikleid | 14'800 | 0.50 | ganzjährig 10–22k | ja (Lumea) |
| boho kleid | 9'900 | 0.40 | Juni 22k | ja (Indigo) |
| leinenhemd herren | 9'900 | 1.26 | Juni 33k | knapp (Amalfi ist Strick) |
| automatikuhr herren | 3'600 | 0.96 | Dez 5'400 (Spitze) | ja (5 Automatik) |
| schmuck online shop | 1'600 | 1.89 | ganzjährig | allgemein |
| herren langarmshirt | 1'000 | 0.63 | Herbst/Winter | ja (Stehkragen) |
| armband edelstahl damen | 1'000 | 0.70 | Dez 1'600 | ja |
| ohrringe edelstahl | 880 | 0.90 | ganzjährig | ja (Fächer) |
| maxikleid damen | 880 | 0.52 | Juni 1'900 | ja (Fleurette) |
| edelstahl kette damen | 590 | 0.73 | Dez 720 | ja (Muschel-Set) |
| edelstahl schmuck damen | 480 | 0.99 | Nov 720 | ja |
| kette mit anhänger damen | 480 | 1.01 | Dez 1'000 | teils |
| kleider online shop | 480 | 1.08 | Frühling | allgemein |
| mechanische uhr herren | 320 | 0.84 | Okt/Nov 480 | ja |

Für 2 Begriffe lieferte die Quelle keine Werte: «uhren herren automatik günstig», «geschenk für frauen schmuck».

**Lesart:**
- Im Winter tragen Abendkleid (27k), Etuikleid (15k) und Automatikuhren (Dez-Spitze 5.4k) die Nachfrage.
- Sommer-, Leinen- und Boho-Kleider sind ab März/April gross.
- Ein Start im Januar sollte deshalb Abend-/Etuikleider und Uhren vorne zeigen.

## 7. Google Ads DE: nur Vorschlag, Betreiber-Entscheid
Keine Kampagne, kein Budget angelegt.

**Voraussetzungen:**
- T1–T7 erfüllt
- DE-Angebote im GMC freigegeben
- Kauf-Conversion messbar: Die Aktion «Kauf» hat laut Aufgabe #102 nie gefeuert. Das muss vorher geklärt sein.

**Möglicher Test, falls der Betreiber ihn will:**
- Kampagne: Shopping (Standard, nicht PMax), nur DE, Feed-Label des DE-Markts
- Ausgewählt: Abend-/Etuikleider + Automatikuhren
- Budget: EUR 5/Tag für 14 Tage (≈ EUR 70)
- Stopp: EUR 30 ohne Warenkorb

**Rechenhilfe:**
- CPC laut Keyword-Planer EUR 0.50–0.96, also 5–10 Klicks pro Tag.
- Die DE-Marge liegt bei rund CHF 5.55–6.20 je Bestellung (bei 20/Monat, DE-TEST-1712). Bei einer Conversion-Rate von 1 % kosten 100 Klicks EUR 50–96 für eine Bestellung → **Verlust je Bestellung**.

**Empfehlung:** Erst die Gratis-Listings und die organische Suche in DE 30 Tage messen. Ads nur, wenn diese DE-Warenkörbe bringen.

## 8. Dateien
- `automation/de_sichtbarkeit_pruefen.py` (neu, nur lesen)
- `dropship/de-test-1712/web_praesenz_de_live.json` (neu, beim Start ausführen)
- `dropship/tore/de-start.md` (+ T7)
- `dropship/de-test-1712/sicherung/de-auswahl_seo.vor-sichtbarkeit-1712.json`, `…/de-start.md.vor-t7-1712` (Sicherungen)
- Shopify: nur die SEO-Angaben der Kollektion `de-auswahl` (rückholbar aus der Sicherung)
