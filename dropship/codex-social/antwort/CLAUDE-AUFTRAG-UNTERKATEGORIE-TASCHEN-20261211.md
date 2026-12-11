# Claude-Code-Auftrag · Taschen & Accessoires ab Schweizer Lager

**Stand 11. Dezember 2026, Europe/Zurich. Auftrag für einen umsetzungsfertigen Entwurf und eine Vorschau.**

Baue eine fokussierte Unterkategorie für Schweizer-Lager-Taschen und Accessoires. Käufer sollen in wenigen Sekunden verstehen, welche Produkte sie vergleichen können, welches Foto zu welchem Artikel gehört und wie sie zu einer kaufbaren Variante gelangen. Nutze echte Produktfotos, geschriebene Auswahlhilfe und eine konkrete Kombination. Miss danach, ob qualifizierte Produktklicks und bezahlte Bestellungen zunehmen.

Der [visuelle Seitenentwurf](UNTERKATEGORIE-TASCHEN-VORSCHAU-20261211.html) zeigt mit vier echten Bildern, wie die Seite auf Mobilgeräten und grossen Bildschirmen aussehen kann. Preise darin sind die geprüfte Momentaufnahme. Die produktive Seite bezieht Preise und Verfügbarkeit von Shopify.

## 1. Ausgangslage und Pilotgrenze

| Befund | Bedeutung für den Entwurf |
| --- | --- |
| Die Kollektion «Ab Schweizer Lager» ist auf DE und FR erreichbar. Bei der Prüfung waren in beiden Sprachen 13 Produktkarten im HTML sichtbar, bei 25 Mitgliedern in Shopify. | Sie dient als übergeordneter Einstieg. [Schweizer Lager DE](https://luxestyle.ch/collections/blitzversand-highlights) · [Schweizer Lager FR](https://luxestyle.ch/fr/collections/blitzversand-highlights) |
| «Taschen & Rucksäcke» enthält 3’973 native Mitglieder. Die erste geprüfte Seite zeigte 24 Produktkarten. | Die neue Unterkategorie braucht eine engere Auswahl und eine eigene Suchabsicht. [Breite Taschenkollektion](https://luxestyle.ch/collections/sub-taschen) |
| «Damen-Umhängetaschen» gehört zur Kontrollgruppe, «Damen-Umhängetaschen-Schultertaschen» zur behandelten Gruppe. | Die bestehende Zuteilung mit 80 behandelten und 86 Kontrollkollektionen bleibt Massstab für die Abgrenzung des Piloten. [Zuteilung vom 07.12.](../../kollektionstexte-1207/zuteilung.json) |
| Die FR-Fassung der übergeordneten Schweizer-Lager-Kollektion liefert `noindex, follow`. | Eine französische Übersetzung kann den Kaufweg verbessern. Ob die neue FR-Seite für Google indexierbar sein soll, gehört zur separaten Marktprüfung. |
| Die Search-Console-Property ist in HYPD noch nicht ausgewählt. | Aktuelle Google-Suchnachfrage für diesen Kategorienamen ist offen. Die erste Fassung verwendet beschreibende Suchbegriffe als Hypothesen. [HYPD-Auswahl](https://app.hypd.ai/sources?select=search-console) |

**Vorgeschlagener Handle** `taschen-accessoires-schweizer-lager`. Vor dem Anlegen Existenz, Zuteilung und Namenskollisionen frisch prüfen. DE als primärer Pilot. FR als lokalisierte Fassung im bestehenden Sprach- und Marktmodell. Die Live-Freigabe erfolgt durch den Betreiber nach der Vorschau.

Arbeitsgrundlage sind [AGENTS.md](../../../AGENTS.md), die [Claude-Codex-Absprache](../../../docs/CODEX-CLAUDE-ABSPRACHE-1112.md) und der [SEO-Auftrag](../../../docs/CODEX-SEO-AUFTRAG-1112.md). Die bestehende Klickliste führt Claude selbst.

## 2. Mobil zuerst · Reihenfolge und Käuferführung

| Abschnitt | Inhalt und Verhalten |
| --- | --- |
| Brotkrumennavigation | «Startseite → Ab Schweizer Lager → Taschen & Accessoires». Der Parent-Link führt auf die passende Sprachfassung. |
| Einstieg | Eigenes H1, zwei kurze Sätze, Originalbild der getragenen Umhängetasche und der Primärbutton «Taschen ansehen». Mobil Titel und Handlungsbutton vor oder neben dem Bild, damit der Grid-Sprung im ersten Bildschirm erkennbar ist. |
| Orientierung | Drei Sprungziele «Umhängetaschen», «Hüfttaschen», «Accessoires». Ein Sprungziel erscheint, wenn die zugehörige Auswahl Artikel enthält. Bei anfänglich vier Artikeln können klare Gruppenüberschriften reichen. |
| Produktauswahl | Die geprüften vier Artikel aus Abschnitt 3 als kuratierte Pilotliste. Karte mit einem klaren Foto, vollständiger Produktbezeichnung, aktuellem CHF-Preis und Link zur passenden Variante. Die Standard-Produktkarten des Themes übernehmen Preis, Verfügbarkeit, Fokus und Variantenlogik. |
| Kombination | Zwei getrennte Produktfotos mit zwei getrennten Buttons. Die Umhängetasche zuerst zeigen, die goldfarbene Halskette als Ergänzung. Preisaddition nur für genau diese beiden verfügbaren Varianten im CHF-Markt. |
| Auswahlhilfe | Zwei kurze Absätze mit H2. Erklärt den Unterschied zwischen den Taschen und wie man Zubehör kombiniert. Die wichtigen Details liegen als lesbarer Text vor. |
| Häufige Fragen | Vier kaufnahe Antworten aus Abschnitt 5. Für echte, nützliche Fragen ein Tastatur- und Touch-freundliches Disclosure verwenden. |
| Weiterführende Links | Zur Schweizer-Lager-Übersicht, zu geprüften Versandinformationen und zu passender regulärer Kategorienavigation. Jeder Link hat einen konkreten Zweck. |

Zielbild für die Vorschau ist ein ruhiger visueller Einstieg mit einer grossen Originalaufnahme und einem gut lesbaren Produktauswahlbereich. Creme und dunkle Textfarbe dienen als Entwurfsrichtung. Die Umsetzung übernimmt vorhandene Farb-, Schrift- und Spacing-Variablen des Themes, sofern sie genügend Kontrast und Lesbarkeit bieten.

## 3. Vier verifizierte Originalbilder und Artikel

| Originalfoto | Verwendung und Artikel | Datenstand der Vorschau |
| --- | --- | --- |
| <img src="https://cdn.shopify.com/s/files/1/0943/6856/3585/files/CK14511_1.jpg?v=1784843470" width="132" alt="Schillernde Umhängetasche am Oberkörper"> | **Einstieg und Kombination.** Schillernde Umhängetasche am Oberkörper. Beim Zuschnitt Tasche und Gurt erkennbar halten. [Original](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/CK14511_1.jpg?v=1784843470) | 800 × 837, CHF 25.90, Variante 55970880094593. [Produkt DE](https://luxestyle.ch/products/umhangetasche-17-5x5x34-cm-fgack14511?variant=55970880094593) · [Produkt FR](https://luxestyle.ch/fr/products/umhangetasche-17-5x5x34-cm-fgack14511?variant=55970880094593) |
| <img src="https://cdn.shopify.com/s/files/1/0943/6856/3585/files/BO36015_1_fb0bd7d2-f90d-4ffc-b5b0-0789b0aa8ed8.jpg?v=1784843406" width="132" alt="Silberfarbene Holo-Hüfttasche mit schwarzem Gurt"> | **Taschenvergleich.** Silberfarbene Holo-Hüfttasche mit schwarzem Gurt. Das breitere Original vollständig in der Kartenfläche zeigen. [Original](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/BO36015_1_fb0bd7d2-f90d-4ffc-b5b0-0789b0aa8ed8.jpg?v=1784843406) | 997 × 796, CHF 24.90, Variante 55970877178241. [Produkt DE](https://luxestyle.ch/products/hufttasche-holo-silber-fgabo36015?variant=55970877178241) · [Produkt FR](https://luxestyle.ch/fr/products/hufttasche-holo-silber-fgabo36015?variant=55970877178241) |
| <img src="https://cdn.shopify.com/s/files/1/0943/6856/3585/files/CK14062_1_5fbee327-494e-4100-99f7-88f183f12e1c.jpg?v=1784843385" width="132" alt="Schwarze Handtasche in der Hand mit vergrössertem Stoffdetail"> | **Dritte Taschenform.** Schwarze Handtasche in der Hand mit Stoffdetail. Die französische Produktseite vor Aufnahme in die FR-Auswahl auf Französisch prüfen. [Original](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/CK14062_1_5fbee327-494e-4100-99f7-88f183f12e1c.jpg?v=1784843385) | 800 × 837, CHF 38.90, Variante 55970876227969. Der Produkttitel erschien bei der FR-Prüfung auf Deutsch. [Produkt](https://luxestyle.ch/products/samt-handtasche-schwarz-fgack14062?variant=55970876227969) |
| <img src="https://cdn.shopify.com/s/files/1/0943/6856/3585/files/92967_3.jpg?v=1784964619" width="132" alt="Goldfarbene Halskette mit Gliedern"> | **Accessoire und Kombination.** Goldfarbene Gliederkette. Der belegte Farbton reicht für den Text. [Original](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/92967_3.jpg?v=1784964619) | 1441 × 1575, CHF 26.90, Variante 55970817147265. [Produkt DE](https://luxestyle.ch/products/goldene-halskette-fga92967?variant=55970817147265) · [Produkt FR](https://luxestyle.ch/fr/products/goldene-halskette-fga92967?variant=55970817147265) |

**Weitere sechs Shopify-Originale zur Auswahl.** Die Galerieeinträge sind vorhanden. Claude prüft die sichtbar dargestellte Ansicht und das zulässige Format, bevor ein Foto als Detailbild eingesetzt wird.

| Artikel | Weitere verfügbare Originale |
| --- | --- |
| Umhängetasche | [CK14511 · Bild 2](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/CK14511_2.jpg?v=1784966937) |
| Holo-Hüfttasche | [BO36015 · Bild 2](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/BO36015_2.jpg?v=1784966869) · [Bild 3](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/BO36015_3.jpg?v=1784966870) |
| Samt-Handtasche | [CK14062 · Bild 2](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/CK14062_2.jpg?v=1784966823) |
| Goldfarbene Halskette | [92967 · Bild 1](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/92967_1_1b4bab94-405e-4d74-8bc4-e04719c9a7ca.jpg?v=1784841374) · [Bild 2](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/92967_2.jpg?v=1784964619) |

Die vier Varianten waren am 11.12. kaufbar und im erfassten Schweizer Lager verfügbar. Beim späteren Bau alle Daten erneut prüfen. Diese Übersicht ist eine Quellenzuordnung für Claude. Fixe Bestandszahlen oder erfundene Lieferzeiten gehören nicht auf die Seite.

## 4. Bildauftrag für die Ausbaustufe

1. Erstelle eine Zuordnung je Datei mit Shopify-Medien-ID, Produkt und Variante, Ansicht, Originaldimensionen, bereits belegter Nutzung und offener Rechteprüfung. Primärbild, Detailbild und Beispielmotiv sind getrennte Rollen.
2. Für den Piloten sind vier treffende Originale verfügbar. Ergänze danach je Artikel höchstens eine **echte** zusätzliche Perspektive, falls ein passendes Original und das Nutzungsrecht nachgewiesen sind. Für die Tasche eignen sich ein neutrales Detail des Verschlusses oder eine echte Rückansicht. Für die Halskette wäre ein vorhandenes Verschlussdetail relevant. Der Vorschlag ist ein Aufnahmeauftrag, keine Beschreibung schon vorhandener Bilder.
3. Eine Kombination mit Tasche und Halskette braucht zwei getrennte Produktbilder oder eine echte gemeinsame Aufnahme. Für das Hauptbild bevorzugt das vorhandene Tragefoto einsetzen. Für den Grid eine einheitliche Bildfläche vorsehen, in der jedes Motiv ohne falsche Form vollständig oder sinnvoll beschnitten bleibt.
4. DE/FR-Alternativtexte am dargestellten Inhalt ausrichten. Für wiederholte dekorative Instanzen desselben Bilds innerhalb einer Karte einen leeren Alternativtext erwägen. Für Shop, Feed und Social den erlaubten Nutzungsumfang pro Foto belegen.
5. Shopify-Bildauslieferung verwenden. Hero responsive über `image_url` und `image_tag`, mit klaren Abmessungen und `sizes`. Das Bild im ersten Bildschirm erhält bei Bedarf hohe Ladepriorität, weiter unten laden Fotos verzögert. Karten mit `object-fit: contain` starten, wenn ein Motiv abgeschnitten würde. Abweichende Crops pro Asset prüfen.
6. Interne Referenzaufnahmen auf 390 und 1’280 Pixel Breite erstellen. Die Screenshots belegen Layout, Ladezustand, Varianten und sichtbare Texte. Für Veröffentlichungen bleibt das originale Produktbild die Quelle.

## 5. Fertige Seitentexte für den ersten Entwurf

### Deutsch Schweiz

**H1** Taschen & Accessoires ab Schweizer Lager

**Einstieg** Finde Umhängetaschen, Hüfttaschen und passende Accessoires für den Alltag. Vergleiche Farbe, Format und Preis direkt beim Artikel.

**Buttons** Taschen ansehen · Kombination ansehen

**H2** Welche Tasche passt zu deinem Alltag?

Eine Umhängetasche eignet sich, wenn du deine Tasche am Körper tragen möchtest. Beim schillernden Modell findest du das Format von 17,5 × 5 × 34 cm direkt am Artikel. Die silberfarbene Holo-Hüfttasche zeigt eine andere Trageform. Anhand der Produktfotos kannst du Gurt, Farbe und Form vergleichen.

Wenn du einen dunkleren Look suchst, schau dir die schwarze Samt-Handtasche an. Ihr Foto zeigt die Tasche in der Hand und daneben ein vergrössertes Stoffdetail. Bei allen Modellen führt der Produktlink zur gewählten Ausführung und zum aktuellen Preis.

**H2** Eine Tasche, ein passendes Accessoire

Die schillernde Umhängetasche und die goldfarbene Halskette lassen sich einzeln auswählen. In der geprüften Kombination kostet die Tasche CHF 25.90 und die Halskette CHF 26.90. Beide Artikel zusammen ergeben CHF 52.80 zum Stand dieser Vorschau. Die live angezeigte Summe folgt immer den aktuellen Shopify-Preisen.

**Buttons** Umhängetasche ansehen · Halskette ansehen

**H2** Vor dem Kauf kurz prüfen

Schau beim Artikel auf das Format, das zur gewählten Variante gehörende Foto und die aktuelle Verfügbarkeit. Der voraussichtliche Lieferzeitraum steht am Produkt und in der Kasse. Die Verkaufsseite zeigt dir die Versandbedingungen für deinen Lieferort.

**Fragen und Antworten**

- **Wo sehe ich die genaue Grösse?** Die Masse stehen bei der jeweiligen Tasche. Prüfe sie vor der Bestellung anhand des Formats deiner Gegenstände.
- **Kann ich beide Artikel einzeln bestellen?** Ja. Tasche und Halskette haben je eine eigene Produktseite und einen eigenen Preis.
- **Wie sehe ich, ob meine Auswahl verfügbar ist?** Prüfe die ausgewählte Variante am Produkt. Dort stehen aktueller Preis und Kaufmöglichkeit.
- **Wie funktioniert der Versand in der Schweiz?** Gemäss der aktuellen öffentlich geprüften Regel ist der Versand in der Schweiz ab CHF 50 nach Rabatt kostenlos. Den Lieferzeitraum findest du beim Produkt und in der Kasse. Verlinke die frisch verifizierte Versandseite.

### Französisch Schweiz

**H1** Sacs et accessoires depuis le stock suisse

**Introduction** Découvrez des sacs à bandoulière, des sacs banane et des accessoires pour le quotidien. Consultez la couleur, les dimensions et le prix sur chaque fiche produit.

**Boutons** Voir les sacs · Voir l’association

**H2** Quel sac choisir pour le quotidien ?

Le sac à bandoulière irisé mesure 17,5 × 5 × 34 cm. Le sac banane Holo argenté offre une autre façon de porter le sac. Les photos montrent la forme, la couleur et la sangle pour faciliter la comparaison.

Chaque bouton ouvre la fiche de la version sélectionnée. Si une variante vous intéresse, consultez ses dimensions et sa disponibilité sur la fiche avant de commander.

**H2** Associer un sac et un accessoire

Le sac à bandoulière irisé et le collier couleur or sont proposés à l’unité. Dans cet aperçu, le sac est à CHF 25.90 et le collier à CHF 26.90, soit CHF 52.80 pour les deux articles. Les prix en ligne suivent les fiches produit.

**Boutons** Voir le sac à bandoulière · Voir le collier

**H2** Vérifier votre choix avant de commander

Vérifiez les dimensions, la photo et la disponibilité de la version choisie. Le délai indicatif figure sur la fiche produit et à la caisse. Consultez les conditions de livraison pour votre lieu de livraison.

**Questions fréquentes**

- **Où trouver les dimensions ?** Les dimensions figurent sur la fiche de chaque sac.
- **Puis-je commander un seul des deux articles ?** Oui. Le sac et le collier ont chacun leur fiche et leur prix.
- **Où vérifier la disponibilité ?** Sélectionnez la version souhaitée sur la fiche produit.
- **Comment fonctionne la livraison en Suisse ?** Selon les conditions publiques vérifiées, la livraison en Suisse est offerte dès CHF 50 après remise. Le délai indicatif apparaît sur la fiche produit et à la caisse.

### Metadaten und Suchabsicht

| Sprache | Meta-Titel | Meta-Beschreibung |
| --- | --- | --- |
| DE-CH | Taschen & Accessoires ab Schweizer Lager – LuxeStyle | Umhängetaschen, Hüfttaschen und Accessoires ab Schweizer Lager. Vergleiche Fotos, Masse und Preise und öffne direkt die passende Variante. |
| FR-CH | Sacs et accessoires stock suisse – LuxeStyle | Comparez les sacs à bandoulière, les sacs banane et les accessoires du stock suisse. Consultez les photos, les dimensions et les prix. |

Primäre Hypothese ist der Suchwunsch «Taschen ab Schweizer Lager». Nahe Varianten sind «Umhängetasche Schweizer Lager» und «Hüfttasche Schweiz». Suchvolumen oder Ranking erst aus einer passenden Quelle ablesen. Die eigentliche Kaufhilfe bleibt verständlich, falls die später gemessenen Begriffe anders lauten.

## 6. Technischer Bauauftrag für Claude Code

1. **Vorzustand sichern.** Hauptshop, aktive Theme-ID und Templates aktuell identifizieren. Dazu den vorhandenen Fail-Closed-Helfer `automation/main_theme.py` verwenden. Das am 11.12. gelesene MAIN war `214565814663`. Das Standard-`templates/collection.json` verwendet bereits Welten-Navigation, ein natives `main-collection` mit Filtern, Grid und Pagination sowie Kollektionstext darunter. Rendering und Daten vor Eingriff an einer Testkollektion dokumentieren.
2. **Isoliert umsetzen.** In einer unveröffentlichten Theme-Kopie ein alternatives `templates/collection.lx-taschen-ch.json` anlegen. Eine kleine namespacete Section für Einstieg und redaktionelle Kombination vorsehen. Die vorhandene Produktgrid-Section samt Filtern, Sortierung und Pagination übernehmen. Exakte Repo-Pfade vor Bearbeitung mit `rg --files` abgleichen. Die H1-Ausgabe der Welten-Section berücksichtigen, damit die Vorschau genau ein H1 hat.
3. **Datenmodell klein halten.** Vier explizite Produktreferenzen oder die manuell kuratierte Kollektion nutzen. Für Schlüsselbilder vorhandene Media-Referenzen verwenden. Kombi-Artikel separat referenzieren. Shopify-Produktdaten als Quelle für Preise, Variante, Verfügbarkeit und Kauf-URL verwenden.
4. **Kaufbarkeit.** Vor Aufnahme je Variante ACTIVE-Status, Schweizer Lager, aktuelles passendes Bild, Tracking, `inventoryPolicy` und die tatsächliche Storefront-Verfügbarkeit prüfen. Die Kombi nur mit Preisaddition zeigen, wenn beide vorgesehenen Varianten kaufbar sind und die Währung CHF ist. Bei fehlender Verfügbarkeit bleibt der übrige Grid nutzbar. Den Link jeder Karte bis zur richtigen Vorauswahl prüfen.
5. **Texte lokalisieren.** Section-Texte in der zum Theme passenden Übersetzungslösung pflegen. Variantenlinks nur mit verifiziertem Sprachpfad. Die schwarze Samt-Handtasche bleibt im DE-Grid verwendbar. Ob sie auch in FR kuratiert wird, entscheidet frischer Produkttest und ggf. die abgestimmte Übersetzung der Produktseite.
6. **Vorschau.** Unveröffentlichte Theme-URL und benötigten Template-View dokumentieren. Eine Template-Zuweisung ist Produktivdatenänderung und Teil der genehmigten Live-Abnahme. Abweichungen zwischen Mockup, Vorschau und späterer öffentlicher Seite klar festhalten.
7. **In die bestehende Navigation einpassen.** Nach Freigabe je ein sinnvoller Link aus dem Schweizer-Lager-Einstieg und aus einem passenden Ratgeber. Die Pilotseite verlinkt den Parent sowie die passenden Artikel. Filterzustände, Pagination, Marktzuordnung und vorhandene Header-/Footer-Navigation im Preview testen.
8. **SEO-Abnahme.** Genau ein H1, beschreibender Title, eigenständige Meta-Beschreibung, sauberer Canonical, korrekte Sprachlinks und Rücklese von robots und Sitemap je Markt. Aktuelle Theme-Gates für FR erhalten, bis eine eigene Entscheidung zur Indexierung vorliegt. Vorhandene strukturierte Daten prüfen und Breadcrumb nur dann ergänzen, wenn er fehlt und der sichtbaren Hierarchie entspricht.
9. **Betrieb.** Keine aktive Kampagne, kein neues Werbebudget und kein neues Set-Produkt sind für den Pilot erforderlich. Vor einer Live-Schaltung die lokale Vorschau, den exakten Diff, den Vorzustand und die schnelle Rückkehr zur bisherigen Zuweisung vorlegen. Bestehende Preise, Versandregeln und geschützte Markenbereiche bleiben Teil der Gegenprobe.

## 7. Abnahme und Messung

| Prüfung | Erfolgskriterium |
| --- | --- |
| Mobil und Desktop | 390 und 1’280 Pixel breit prüfen. Einstieg fokussiert, Produkte ohne Seitwärts-Scroll, Buttons gut erreichbar, beide Kombi-Links unterscheidbar. |
| Warenkorb und Varianten | Beide Kombi-Links führen zur verglichenen ID und zum einzelnen Produktpreis. Die Vorschau löst beim Anklicken des Links keine Warenkorbaktion aus. Kaufbarkeit anhand des bestehenden Formulars und der nativen Daten belegen. |
| Gestaltung und Medien | Vier korrekte Originale geladen. Breites Hüfttaschenfoto und lange Halskette passen in Karten. H1, Preise und Buttons in ausreichendem Kontrast. Tastaturfokus und Sprachwechsel funktionieren. |
| SEO | Seitentitel, H1, Canonical, robots, hreflang und Sitemapstatus je Markt als konkrete Werte dokumentiert. Vor Freigabe die Experimentzuordnung und einen Themenabgleich mit der bestehenden breiten Taschenkollektion festhalten. |
| Geschwindigkeit | Gleiche mobile Testbedingungen vorher und nachher. Mit responsivem Hero und verzögerten Bildern unterhalb des ersten Bildschirms starten. Werte für LCP und CLS dokumentieren. Bei sichtbarer oder gemessener Verschlechterung zuerst Bildgrössen oder zusätzliche Section-Last korrigieren. |
| Störungsschutz | Eine normale, nicht beteiligte Kollektion und je eine URL aus dem SEO-Versuch vor und nach dem Theme-Diff als Stichprobe öffnen. Sie sollen weiter das gleiche Template, H1 und robots-Signal zeigen. |
| Nachmessung | Vor Freigabe für jede Messgrösse Quelle, Markt, Zeitraum und Baseline festhalten. Nach sieben und vierzehn Tagen Produktklicks und bezahlte Bestellungen der verlinkten Produkte prüfen, soweit die Quellen sie verlässlich liefern. Warenkorb- und Funnel-Daten nur bei validierter Einwilligung. Kleine Stichproben offen ausweisen. |

Eine isolierte Änderung an einer Pilotseite erlaubt noch keine Kausalzuordnung zu Verkäufen. Für eine Ausweitung zählen erreichbare Ziele, nachgewiesene Produktklicks, saubere Varianten und ein nachvollziehbarer Deckungsbeitrag nach Versand und Gebühren.

## 8. Ausbauauftrag nach der Pilotabnahme

1. **Assetaudit organisieren.** Die gleiche Bildtabelle für die nächsten zwei geeigneten Kategorien verwenden. Fehlende Ansichten konkret je Produkt benennen und Preise, Varianten und Rechte vor Aufnahme prüfen.
2. **Textdaten wiederverwenden.** Eine Section mit marktspezifisch gepflegten Feldern für Einstieg, Auswahlhilfe und Kombi nutzen. Pro Kategorie neue kaufnahe Aussagen schreiben, die sich aus deren Produkten ergeben. Keine automatisch vervielfachten Kollektionstexte einsetzen.
3. **Nächste Kandidaten prüfen.** «Fototassen gestalten», «Taschen selbst gestalten» und «Nachtlichter» haben unterschiedliche Auswahlfragen. Vor einer Auswahl aktuelle Nachfrage, kaufbare Artikel, echte Fotos und die Zuordnung zum bestehenden SEO-Versuch prüfen.
4. **Lieferumfang für die Abnahme.** Einen überprüften Branch-Diff, je einen mobilen und Desktop-Screenshot, echte Produkt- und Quellenlinks, Testergebnisse und eine klare Freigabeentscheidung vorlegen. Den Stand im [LuxeStyle-Tagesprotokoll](CODEX-LUXESTYLE-20261211.md) ergänzen.
