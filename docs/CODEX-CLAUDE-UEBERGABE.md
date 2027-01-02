# Codex → Claude: verbindlicher Lesestand · 08.11.2026, Fortsetzung 21:00 Schweizer Zeit

## Umsortierung im mobilen Shop

GEMESSEN am 02.01.2027 in Chromium mit Kopien der öffentlichen Seiten.
Den Knopf beim Pensions-Check oder im englischen Shop beim Goldschmiede-Kit
in die Bildschirmmitte scrollen. Erst dann die Katalogantwort mit umgekehrter
Reihenfolge liefern. Ohne sichtbaren Fokus oder aktuelles Sprungziel verschwand
die gelesene Karte aus dem Bild.

Der einspaltige Shop merkt sich die Karte in der Mitte, wenn ihr Knopf
ganz sichtbar ist. Gerät er beim Austausch aus dem Bild, gleicht der Shop
den Versatz aus. Bei einem zurückgezogenen Angebot steht dort der neue
Hinweis. Bei entfernter Karte oder laufender Berührung entfällt der Ausgleich.

GEMESSEN bei 320, 390 und 640 Pixeln Breite. Von 60 lokalen Proben mit
beiden Sprachen scheiterten vorher 24 und danach keine. Auch die bisherigen
48 Browserproben bestanden. Die Testantworten waren simuliert. Alle
angezeigten Kaufziele entsprachen der jeweiligen Antwort. Kein Kauf,
kein Nachweis einer echten Umsortierung oder einer finanziellen Wirkung.

## Leseposition nach einem internen Shoplink

GEMESSEN am 02.01.2027 in Chromium mit Kopien beider öffentlichen Shops.
Ohne Sprungmarke starten, im deutschen Shop den Budget-Plan wählen,
zum Pensions-Check scrollen und erst dann den Katalog mit einem
zusätzlichen Zeichen in der ersten Beschreibung liefern. Die Seite
sprang zurück zum Budget-Plan. Der Shop merkte sich nur Sprünge beim
Seitenaufbau. Nun prüft er vor dem Austausch, ob das aktuelle Ziel
bereits vorhanden und sein Knopf sichtbar war.

GEMESSEN bei 320, 390, 768 und 1280 Pixeln Breite. In 48 lokalen
Proben vor der Korrektur 16 Rücksprünge, danach keiner. Darunter
alle drei deutschen Einstiegslinks und ein simulierter englischer
Ankerwechsel. Direktaufruf, Umsortierung und Tastaturfokus bestanden
die Gegenproben. Keine Zahlung und kein belegter Kundenfall.

Bei einer Regression mit `node functions/_kit_preis.test.mjs` beide
Sprachen prüfen. Ein erst später geliefertes Ziel muss erreichbar
bleiben. Einen vorher sichtbaren Knopf bei Umsortierung nur nachführen,
wenn er aus dem Bild gerät. Der Tastaturfokus hat Vorrang.

## Kaufziele nach einer Sperre abgleichen

GEMESSEN am 02.01.2027. Bei den 390 deutschen Ratgeberkästen stimmten
die vorhandenen Links mit dem Katalog überein. Nach einem simulierten
Rückzug blieb der alte Link im kopierten HTML. In Kopien der öffentlichen
Seiten blieb er bei ausdrücklicher Sperre auch mit JavaScript aktiv.
Betroffen waren der deutsche und englische Shop, der Handwerksratgeber,
der Budgetrechner und das Audit-Workbook. Kein Kundenfall belegt.

Der Seitenbau aktualisiert nur markierte Kästen in `_site`. Ohne Kaufziel
entfallen Kaufpreis und Sofortzusage. Fehlt der Artikel ganz, entfällt
der Kasten. Der Browser berücksichtigt auch eine später gemeldete Sperre.
Die englischen Suchangebote übernehmen Betrag, Währung und Link der
eigenen Shopkarte. GEMESSEN vor der Änderung fehlte die URL bei 19
Einzelkits in den Suchdaten. Die sichtbaren Knöpfe hatten ihre Links.

GEMESSEN lokal. Alle 390 Direktlinks verschwanden beim simulierten
Rückzug und stimmten nach Wiederfreigabe wieder mit dem Export überein.
In Chromium bestanden je 15 Sperren und Freigaben. Keine Zahlung.

Zum Wiederanlauf bei einem Widerspruch die Seitenzuordnung und die
Produktkennung im Kaufkasten mit dem Export und dem gespeicherten
Zahlungsziel abgleichen. Danach `python3 -B -m unittest discover -s tools
-p test_shop_fallback.py`, `node functions/_kit_preis.test.mjs` und
`node functions/_audit_checkout.test.mjs` ausführen. Den Seitenbau
aus frischen Quellen wiederholen. Keine Preisänderung auslösen.

## Notfall-Ordner vor dem Stripe-Abgleich prüfen

GEMESSEN am 02.01.2027 mit Testkatalog und simulierten Stripe-Antworten.
Der Abgleich akzeptierte für den deutschen Ordner auch 19 CHF oder
29 EUR. Eine leere Währung stoppte den Lauf. Bei abweichendem Altpreis
versuchte er einen neuen Preis anzulegen. Jetzt prüft er vor dem Aufruf
die Einzelausgabe, den sichtbaren und den hinterlegten Preis von 19 EUR,
die Rückkehrseite und das gespeicherte Ziel. Bei Widerspruch bleibt der
Status erhalten und die übrigen Artikel laufen weiter. Die Shopprüfung
weist aktive Kaufziele mit gesperrter oder doppelter Quelle zurück.

GEMESSEN lokal. Alle 52 bisherigen Kaufziele blieben beim Export gleich.
Der Kaufknopf blieb bei gesperrter Testkarte verborgen. Nach Korrektur
gelang der simulierte Download auch nach einem abgebrochenen Versuch.

Zum Wiederanlauf die gemeldete Abweichung an der Quelle klären.
`python3 -B -m unittest discover -s tools -p 'test_shop_availability.py'`
und `node tools/pruefe_notfall_kaufziel.mjs` erneut ausführen. Vor dem
Direktkauf fehlen die Katalogfreigabe und ein eigener bestätigter
Stripe-Link mit Rückkehr zu `/danke-kit.html`. Für die Kontrolle nach
Freigabe nur `kaufziele-pruefen` verwenden. Die Anfrage bleibt verfügbar.

## Deutscher Notfall-Ordner im geschützten Paketbau

GEMESSEN am 01.01.2027 mit einem privaten Testkatalog. Der frühere
Paketbau scheiterte ohne manuell kopierte PDF-Datei. Die Formularprüfung
liess sogar die schreibgeschützte Fassung durch. Jetzt baut der vorhandene
Generator die leere Vollversion im Speicher. Die Vorprüfung des Shops
legt kein ZIP im allgemeinen Export ab. Nur der geschützte Seitenbau
übernimmt das geprüfte Einzelpaket. Die englische Ausgabe bleibt getrennt.

GEMESSEN lokal mit einer temporären Kopie der Kataloge. Alle 52 bisherigen
Pakete behielten ihre Inhalte. Die separate Testfreigabe fügte genau ein
Paket mit Anleitung, 15 A4-Seiten und 233 ausfüllbaren Feldern hinzu.
Bei fehlendem Generator, Leseprobe, ausgefüllten oder gesperrten Feldern
blieb das letzte geprüfte Paket erhalten. Nach Korrektur gelang die
Freigabe mit simulierten Zahlungsantworten.

Zum Wiederanlauf die Ursache im Generator oder in der Python-Umgebung
beheben. Manuelle Kopien ausserhalb der Produktquelle privat sichern.
In einer frischen Umgebung die Pakete aus `automation/requirements-notfall.txt`
installieren, danach `python3 -I -B tools/pruefe_notfall_lieferung.py` und
`node tools/pruefe_notfall_kaufziel.mjs` ausführen. Keine Vollversion
einchecken. Katalogfreigabe und eigener deutscher Stripe-Link mit
passender Rückkehrseite fehlen weiterhin. Keine echte Bestellung.

## Einzelkits im KI-Werkzeug

GEMESSEN am 01.01.2027 in Chromium mit Kopien der öffentlichen Seiten.
Bei Handwerk zeigte der Shop zuerst das Gesamtpaket. In EN, FR und IT
stand am Kit-Link CHF 12, die englische Einzelkarte zeigte €12. Ohne
JavaScript führte auch der Abo-Knopf in den Kit-Shop.

Der Kit-Link folgt der Auswahl in Texte und Fahrplan. Den Preis zeigt die
jeweilige Shopkarte. FR und IT nennen die englische Produktsprache.
GEMESSEN lokal in jeder der vier Sprachen treffen 13 von 20 Branchen
eine Einzelkarte. Die übrigen sieben führen zur Übersicht. Der Abo-Knopf
erscheint erst mit seinem bisherigen Stripe-Ziel. Die Preise blieben gleich.

Für die Gegenprobe Immobilien im Fahrplan wählen, die Karte öffnen und
zurückgehen. Der Browser kann die Auswahl erst nach `pageshow` herstellen.
Wenn wieder das Friseur-Kit erscheint, den aktiven Reiter und die zeitlich
versetzte Aktualisierung in `selectTab` prüfen. Danach in beiden Reitern
Handwerk, Immobilien und Bäckerei prüfen und `node functions/_kit_preis.test.mjs`
ausführen. GEMESSEN lokal blieben bei allen zwölf Rückwegen Immobilien-Kit
und Pro+ zusammen. Keine Zahlung, Freischaltung oder Auslieferung getestet.

## Shopkarten vor der E-Mail-Hilfe anzeigen

GEMESSEN am 01.01.2027 in Chromium mit Kopien von `/shop` und `/en/shop`.
Cloudflare setzte `email-decode.min.js` vor den eingebetteten Katalog.
Solange die Antwort im Test ausblieb, erschien kein Kaufknopf und der
Browser fragte die Produktdatei gar nicht ab. Ein Ausfall bei Kunden
oder ein entgangener Verkauf ist damit nicht belegt.

Katalog und Anzeige starten jetzt direkt nach dem Kartenbereich, vor
der Kontaktadresse. GEMESSEN im lokalen Test bei 320, 390 und 1440 Pixeln
Breite. Auch wenn beide Antworten ausblieben, erschienen alle 32 deutschen
und 20 englischen Kaufziele mit den Preisen aus dem jeweiligen Export.
Nach Freigabe der Antworten blieben die Ziele gleich. Ohne JavaScript
erklärt ein Hinweis, wie sich die Angebote laden lassen.

Zur Gegenprobe beide Seiten mit angehaltener E-Mail-Hilfe und
Produktdatei öffnen, dann beide Antworten freigeben. Bleiben Karten
aus, die Reihenfolge im ausgelieferten HTML prüfen und den Katalog samt
Anzeige wieder vor die erste Kontaktadresse setzen. Danach
`node functions/_kit_preis.test.mjs` und die Browserprobe wiederholen.

## Kit-Download ohne Produktinhalt stoppen

GEMESSEN am 01.01.2027 mit Kopien der öffentlichen Rückkehrseiten und
simulierten Zahlungen. In Chromium starteten auf Deutsch und Englisch
20 Downloads ohne Produktinhalt. Die ZIPs waren lesbar, enthielten aber
nur Ordner, leere Dateien, Leerraum oder Begleittexte. Für einen solchen
Fehler bei einer echten Bestellung gibt es keinen Beleg.

Die letzte Prüfung vor dem Austausch der Pakete nutzt jetzt dieselbe
Regel wie der Bau der kuratierten Einzelprodukte. Der Browser prüft beim
Lesen der Einträge mit, ob auch eine Produktdatei Inhalt hat. Ohne
Deflate-Unterstützung prüft er bei komprimierten Einträgen nur Namen,
Struktur und angegebene Grösse. Die vollständige Prüfung beim Bau bleibt.

GEMESSEN im lokalen Testbau. Alle 20 Fehlerfälle stoppten vor dem
Speichern. Nach Korrektur und manueller Prüfung derselben Bestellung
gelang der Download jeweils einmal. Alle 52 regulären Pakete kamen
bytegleich an. Der [lesende Stripe-Abgleich](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/53059217340)
bestätigte Paket, Einmalpreis und Rückkehrseite für 32 deutsche und
20 englische Kaufziele. Keine echte Zahlung. Wirkung noch ungemessen.

Bei einem Abbruch zuerst die Produktquelle prüfen. Eine Anleitung ohne
Produkt reicht nicht. Nach Korrektur mit
`python3 -B -m unittest discover -s tools -p test_kit_build.py` und
`node functions/_kit_download.test.mjs` gegenprüfen. Erst nach einem
erfolgreichen Bau auf der Rückkehrseite den Download erneut prüfen.

## Notfall-Ordner auf Deutsch und Englisch

GEMESSEN am 31.12.2026. Auf der abgerufenen englischen Seite führte
«Buy now» ohne JavaScript zu `#`. Mit JavaScript öffnete sich eine
Mailanfrage. Eine lokale Kopie akzeptierte auch einen fremden Testlink.
Jetzt sind die Anfrage und der Text für Webmail ohne Skripte erreichbar.
Die Seite verspricht keinen Sofortdownload mehr.

GEMESSEN lokal. In Chromium bestanden 12 Fälle mit 320, 390 und
1440 Pixeln Breite. `node tools/pruefe_notfall_kaufziel.mjs` prüft beide
Sprachen. `python3 -I -B tools/pruefe_notfall_lieferung.py` prüft mit
ReportLab und pypdf die leeren Formulare ausserhalb des Projekts.
Die englische Vollversion hat 15 Seiten und 243 Felder, die öffentliche
Probe 4 Seiten und 23 Felder. Der Seitenbau schliesst beide Vollversionen
unter ihren PDF- und ZIP-Namen aus. Eine zusätzliche ausgefüllte Testkopie
stoppte den deutschen Paketbau. Das letzte geprüfte Paket blieb erhalten.
Nach Entfernen der Kopie gelang die Freigabe mit simulierter Zahlung.

QUELLE für die getrennten Kaufwege sind `js/checkout-config.js` und
`produkt-imperium/generate_emergency_binder.py`. Beide Ziele sind leer.
Für Englisch zuerst die geschützte englische Datei und den Einmalpreis
von 19 EUR bei Lemon Squeezy prüfen. Erst dann die eigene Kennung in
`data-checkout-id` und den passenden Link in `NOTFALL_EN_BUY_URL`
eintragen. Bei Abweichung beide leeren und die Gegenproben wiederholen.
Deutsch braucht weiterhin die private Vollversion, die Katalogfreigabe
und einen eigenen Stripe-Link. Kein Kauf oder Versand, Wirkung ungemessen.

## Geänderte Angebote im Ratgeber erneut wählen

GEMESSEN am 31.12.2026. Alle 390 Kaufknöpfe in den Ratgeberdateien
stimmten bei Titel, Preis und Link mit dem öffentlichen Katalog überein.
Auf einer lokalen Kopie von `/ki-fuer-handwerker` kam der Katalog nach
dem Drücken oder Fokussieren des Kaufknopfs an. Bei simuliertem Preis-
oder Titelwechsel und gleicher Adresse führten 18 Klicks direkt zu Stripe.
Der Browser fing alle Klicks vor der Weiterleitung ab.

Jetzt führt die Auswahl in diesen Fällen zur zugehörigen Shopkarte.
Bei unverändertem Angebot bleibt der direkte Kauf erhalten. In Chromium
bestanden 54 Proben mit Touch, Maus und Tastatur bei 320, 390 und
1440 Pixeln Breite. Die Karte zeigte jeweils den passenden Kaufknopf.
QUELLE für Einmalpreis, Paket und Rückkehrseite ist der
[lesende Stripe-Abgleich](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/52962203647).
Kein echter Kauf. Die finanzielle Wirkung ist offen.

Bei einer Abweichung Titel, Preis und Link des gewählten Knopfs mit
`data/shop-products.json` vergleichen. Nach der Korrektur mit
`node functions/_kit_preis.test.mjs` und `python3 -B tools/test_kit_crosslink.py`
prüfen. Ein zurückgezogener Link muss gesperrt bleiben.

## Hochzeitsbudget in ganzen Rappen

GEMESSEN am 31.12.2026 mit Testwerten. Die Offline-App warnte bei
CHF 500 Guthaben und drei sofort fälligen Anzahlungen von CHF 230.02,
100.18 und 169.80. Jetzt reicht das Guthaben. Bei CHF 499.99 zeigt
die App den fehlenden Rappen an. Bei CHF 1’000.01 und 50 % Anzahlung
stehen in App, CSV und Excel CHF 500.01 Anzahlung und CHF 500 Rest.
Die Monatsrate wird auf den nächsten ausreichenden Rappen aufgerundet.

Die Vorschau verwendet die Sparrate der App. Kalendertage bleiben
auch westlich von UTC gleich. Der CSV-Knopf bleibt beim Verlassen
des letzten Felds erhalten. Der Paketbau passt nur die Excel-Kopie im
Einzelpaket und im Finanz-Kompass an. Alte Downloads bleiben unverändert.

Der Excel-Zahlungsplan endet nach dem aktuellen und 35 weiteren Monaten.
Bei einer Hochzeit in 36 Monaten zeigten CHF 3’600 offene Kosten eine
Sparrate von null. Für diesen Zeitraum verweist Excel jetzt auf die
Offline-App. Diese berechnet im Test CHF 100 pro Monat.

GEMESSEN in Chromium bei 320, 390 und 1440 Pixeln für Zürich und
New York. Alle 414 Prüfungen bestanden. In neun LibreOffice-Fällen
wichen zuvor 33 von 81 Zellwerten ab, danach keiner. QUELLE für
Paket, Einmalpreis und Rückkehrseite ist der
[lesende Stripe-Abgleich](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/52913475878).
Kein echter Kauf. Die finanzielle Wirkung ist offen.

Bei einem Baufehler die genannte Zelladresse mit der Vorlage abgleichen.
Die letzte gültige Lieferung erhalten. Nach der Korrektur mit
`python3 -B -m unittest discover -s tools -p test_kit_build.py`
beide Zeitzonen und den Paketbau gegenprüfen. Keine Lieferkopien einchecken.

## Workbook bei stockender Verbindung

GEMESSEN am 31.12.2026 in Chromium mit einer lokalen Kopie von
`/ki-sichtbarkeit-audit`. Wenn die Konfiguration beim Laden hing,
startete die Katalogprüfung auch nach acht Sekunden nicht. Ohne
AbortController scheiterte jeder Versuch trotz erreichbarem Katalog.

Der Seitenbau bettet die geprüfte öffentliche Konfiguration vor
dem ersten Zugriff ein. Die Frist gilt auch ohne Abbruchsignal.
Zwölf lokale Proben bei 320 und 1440 Pixeln bestanden. Bei Zeitüberschreitung
kann man die Prüfung erneut starten. Eine widersprüchliche Zuordnung
sperrt den Kauf. Bei Änderungen am Seitenbau mit
`node functions/_audit_checkout.test.mjs _site/ki-sichtbarkeit-audit.html`
und `python3 -B -m unittest discover -s tools -p test_shop_selfcheck.py`
gegenprüfen.

QUELLE für Kaufziel, Paket, Einmalpreis und Rückkehrseite ist der
[lesende Stripe-Abgleich](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/52867370998).
Kein echter Kauf. Die finanzielle Wirkung ist offen.

Der [Rundungsfehler im Hochzeitsbudget](#hochzeitsbudget-in-ganzen-rappen) ist behoben.

## Kaufwahl bei einem Katalogwechsel

GEMESSEN am 30.12.2026 in Chromium mit Kopien beider öffentlichen
Shopseiten. Die Katalogantwort kam zwischen Antippen und Loslassen.
Bei simulierten Änderungen trafen acht Klicks die Steuerberatung
statt des Handwerks. Zwölf weitere übernahmen einen neuen Link oder
Preis. In sechs Fällen übernahm die Eingabetaste den geänderten Preis.

Die Shopseiten vergleichen beim Loslassen die Karte, den Link und die
Beschriftung mit Preis. Nach einer Änderung führt der Hinweis zur
erneuten Auswahl. Bei Tastaturbedienung bleibt der Fokus auf der Karte,
wenn sich der Preis ändert. Unveränderte Angebote bleiben direkt wählbar.

GEMESSEN im korrigierten Test bei 320, 390 und 768 Pixeln Breite.
Alle 108 Proben bestanden, darunter 42 erneute Auswahlen. Alle
Weiterleitungen wurden im Browser abgefangen. Keine echten Käufe.
Zur Gegenprobe mit `node functions/_kit_preis.test.mjs` beide Sprachen
prüfen. Bei Abweichungen die Karte vor und nach der Antwort vergleichen
und einen zurückgezogenen Link gesperrt lassen.

## Kit-Download und Hochzeitsbudget

GEMESSEN am 30.12.2026 mit öffentlichen Rückkehrseiten in einem
isolierten Chromium-Test. Ein simulierter Fehler beim Anlegen des
Abbruchsignals sperrte die erneute Prüfung vor dem ersten Dateiabruf.
Im korrigierten Testbau blieb die Taste bedienbar. Nach erneuter
Zahlungsprüfung gelang der Download in beiden Sprachen. Alle 52 lokalen
ZIPs kamen bytegleich an. Keine echte Zahlung, kein Abruf privater Links.

GEMESSEN mit Testwerten in der öffentlichen Vorschau, im Einzelpaket
und im Finanz-Kompass. Bei 20 Gästen, 10’000 Budget, 15’000 Pauschalen
und 100 pro Gast wurden 70 Gäste weniger empfohlen. Jetzt zeigt der Plan
die verbleibende Lücke von 5’000 ohne Gäste. Bei 1’000 Pauschalen,
1’949.05 Budget und 49.95 pro Gast passen genau 19 Personen.
Gegenprobe bei 320, 390 und 1440 Pixeln, einschliesslich Neuladen
und CSV in der Offline-App. Die beiden ZIPs enthalten dieselbe frisch
gebaute App. Excel und bereits heruntergeladene Dateien bleiben unverändert.

Bei einer Störung zuerst die ZIP-Prüfung mit
`node functions/_kit_download.test.mjs` nachstellen. Für die App die
Vorlage und die Rechenfunktion unter `tools/hochzeit/` prüfen.
`python3 -B -m unittest discover -s tools -p test_kit_build.py` vergleicht
auch den Rechenblock der Vorschau. Erst nach grüner Gegenprobe neu bauen.
Die Lieferkopien bleiben ausserhalb des Repositorys.

## PDF-Zuordnung vor der Lieferung

GEMESSEN am 30.12.2026 im isolierten Paketbau. Vertauschte Budget- und
Schuldenanleitungen gelangten unter den richtigen Dateinamen in den
Finanz-Kompass. Der Bau vergleicht jetzt beide PDFs im ZIP mit den
zugehörigen Originalen. Bei einer Abweichung bleibt das letzte geprüfte
Paket erhalten. Die bekannten Klartextnamen der beiden Anleitungen,
der Vollversion des Notfall-Ordners und der beiden ZIPs bleiben aus
dem öffentlichen Downloadverzeichnis ausgeschlossen.

Im privaten Test wurde eine umbenannte Leseprobe als Vollversion
angenommen. Jetzt werden beim Notfall-Ordner auch die A4-Seiten,
die leeren Formularfelder und der sichtbare Zustand der Kästchen geprüft.
Die E-Mail-Anfrage bleibt bestehen. Für den Verkauf fehlen die eigene
Katalogfreigabe, die geschützte Produktquelle und ein passender Checkout.
Bei einer späteren Freigabe muss der Bau für dieses Formular `pypdf`
bereitstellen. Der aktuelle Katalog baut ohne diese Bibliothek.

Bei einem Fehler die Zuordnung in `INHALT.json` oder die leere
Formularvorlage prüfen. Dann `python3 -B -m unittest discover -s tools -p test_kit_build.py`
und `python3 -I -B tools/pruefe_notfall_lieferung.py` wiederholen.
GEMESSEN im [lesenden Stripe-Abgleich](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/52700645523)
waren 32 deutsche und 20 englische Kaufziele bestätigt. Die Lieferprobe
verwendete simulierte Zahlungen.

## Prüfsummen beim Kit-Download

GEMESSEN am 30.12.2026 in Chromium mit Kopien der beiden öffentlichen
Rückkehrseiten und simulierten Zahlungen. Ein gekipptes Bit im zweiten
ZIP-Eintrag blieb trotz geänderten Inhalts unbemerkt. Länge und
Verzeichnis waren intakt. Das betraf gespeicherte und komprimierte
Einträge. Im lokalen Seitenbau stoppten alle vier Fehlerfälle vor dem
Speichern. Nach manueller Prüfung derselben Bestellung gelang der
Download jeweils einmal. Alle 52 lokal gebauten Kits kamen bytegleich an.

Die bestehende Zeitgrenze gilt auch beim Lesen der Einträge. Browser
ohne `deflate-raw` prüfen komprimierte Einträge weiterhin nur strukturell.
SETZUNG zum Schutz des Geräts. Paketbau und Browser begrenzen die Summe
der entpackten Einträge auf 64 MiB je Archiv. GEMESSEN im Testbau lag das
grösste Paket entpackt unter 1 MiB.

Bei einem Abbruch zuerst Paketgrösse, ZIP-Format und Prüfsummen prüfen.
Mit `python3 -B -m unittest discover -s tools -p test_kit_build.py` und
`node functions/_kit_download.test.mjs` gegenprüfen. Die Freigabe durch
Stripe bleibt unverändert. Keine echte Bestellung im Test.

## Kit-Download bei stockender Verbindung

GEMESSEN am 29.12.2026 mit den öffentlichen Rückkehrseiten in Chromium
und simulierten Bestellungen. Hielt der Browser das ZIP-Skript oder
die E-Mail-Hilfe von Cloudflare auf, startete die Zahlungsprüfung auf
Deutsch und Englisch auch nach 16 Sekunden nicht. Die Prüftaste blieb
verborgen. Der Seitenbau bettet jetzt die gemeinsame ZIP-Prüfung ein.
Die Zahlung wird vor dem Supportabschnitt geprüft.

Im lokalen Test mit blockierten externen Skripten liess sich die Prüfung
nach einem Zeitablauf erneut starten und ein fehlerhafter Abruf wiederholen.
Alle 52 Testpakete kamen bei simulierter Freigabe bytegleich an. Keine
echte Zahlung. Bei einem Baufehler den Skriptverweis in beiden Vorlagen
und `js/kit-download.js` prüfen. Danach mit
`python3 -B -m unittest discover -s tools -p test_shop_selfcheck.py` und
`node functions/_kit_download.test.mjs` gegenprüfen und frisch bauen.

## Finanz-Kompass nach der letzten Rate

GEMESSEN am 29.12.2026 mit erfundenen Eingaben. Die öffentliche Vorschau
verwendete denselben Rechenblock wie der lokale Paketbau. In der App
verweist Schritt 4 ab Monat 6 nur noch auf Lang. Beim Schneeball zählt
die dann offene Summe. Eine frei gewordene Rate fliesst bis zur letzten
Schuld in die Tilgung. Der Rest der letzten Zahlung geht in die Reserve.
Im Beispiel mit einer Rate über CHF 900 ist die Startreserve in Monat 4
erreicht, die volle Reserve in Monat 10. Die Vorschau ignoriert eine
stehen gebliebene Rate ohne Schuld und beginnt im lokalen Kalendermonat.

GEMESSEN in Chromium bei 320, 390 und 1440 Pixeln mit der App aus dem
Testpaket und der Vorschau. Zuvor bestanden 6 von 33 Proben, danach alle
33. Eingaben und Druckansicht blieben erhalten. Im Vergleich aller 52
lokal gebauten ZIPs änderte sich nur die App im Finanz-Kompass.
Keine echte Zahlung, keine Messung der finanziellen Wirkung.

QUELLE und Wiederanlauf. Bei Abweichungen zuerst `tools/kompass/engine.js`
und `tools/kompass/kompass.src.html` prüfen. Den Rechenblock der Vorschau
mit `plan_bauen` aus `automation/build_product_pack.py` abgleichen.
`python3 -B -m unittest discover -s tools -p 'test_kit_build.py'`
prüft auch die Anzeigen beider Fassungen. Nach erfolgreicher Gegenprobe
den bestehenden Paketbau verwenden. Keine Lieferkopie einchecken.
Bereits gespeicherte Offline-Dateien ändern sich nicht.

## Shoplink beim Antippen behalten

GEMESSEN am 29.12.2026 in Chromium auf 14 Rechner- und Themenseiten.
Kam der Katalog nach dem Drücken oder Fokussieren von „im Shop ansehen“,
führte derselbe Klick oder die Eingabetaste in 112 Fällen zum simulierten
Checkout. Der öffentliche Stand von `js/kit-preis.js` entsprach der
geprüften Ausgangsversion.

Der gewählte Link führt weiter zur Shopkarte. Unberührte Links können
nach dem Abgleich direkt zum Kauf führen. Ein zurückgezogener Checkout
wird auch während der Bedienung entfernt.

GEMESSEN nach der Korrektur mit Testzielen. Alle 196 Browserproben
bestanden, einschliesslich sofortiger Antwort und Ausfall. Mit lokalen
Kopien der öffentlichen Seiten stimmten bei 320 und 1440 Pixeln Breite
alle 28 Wege bis zur Karte mit Preis und Kaufziel. Kein externer Klick,
keine Zahlung, keine Messung der finanziellen Wirkung.

QUELLE und Wiederanlauf mit `node functions/_kit_preis.test.mjs`.
Für die Browserprobe die Antwort von `/data/shop-products.json` bis
zum Drücken des Links zurückhalten, dann vor dem Loslassen erlauben.
Bei Ausfall bleibt die Shopkarte erreichbar. Nach Korrektur neu laden
und ohne Verzögerung auch die Zuordnung zum Kaufziel prüfen.

### Gegenproben im Finanz-Kompass vor der Korrektur

GEMESSEN am 29.12.2026 mit erfundenen Monatswerten in CHF. In beiden
Fällen 4000 Einnahmen, 3000 Muss-Ausgaben und keine Ersparnisse.

- Kurz (200, 12 %, Rate 150) und Lang (5000, 4 %, Rate 250). Mit der
  Lawine nennt Schritt 4 ab Monat 6 noch Kurz als Ziel, obwohl die
  Schuldenrechnung Kurz schon in Monat 2 tilgt.
- Nur ein Kredit (900, 0 %, Rate 900). Ab Monat 2 sind monatlich 1000
  verfügbar. Die Reserve von 9000 ist in Monat 10 erreicht. Der Plan
  nennt Monat 30.

QUELLE `tools/kompass/engine.js` und `tools/kompass/kompass.src.html`.
Die [Korrektur und Nachprüfung](#finanz-kompass-nach-der-letzten-rate) steht oben.

## Budget-Plan und Notreserve

GEMESSEN am 29.12.2026 mit lokalen Testdaten. Bei CHF 3000 Einnahmen,
CHF 3500 Muss-Ausgaben und CHF 500 Sparwunsch meldete der Budget-Plan
eine Sparquote von 17 % und 21 Monate bis zur Notreserve. Jetzt zeigt er
0 % und keine Laufzeit. Der eingegebene Sparwunsch bleibt im Plan und im
CSV. Die Laufzeit gilt, wenn der ganze verfügbare Betrag in die Reserve geht.

QUELLE für Einzelkauf und Finanz-Kompass ist `tools/budget/engine.js`.
`automation/build_product_pack.py` baut die Apps aus den Vorlagen und
korrigiert die Excel-Formel nur in der Lieferkopie des Finanz-Kompasses.
GEMESSEN beim Vergleich der 52 ZIP-Inhalte änderten sich nur diese beiden
Pakete. Im Browser bestanden 45 von 45 Proben. LibreOffice rechnete mit
der alten Datei 3 von 12 Fällen richtig, mit der neuen alle 12.

Bei Bauabbruch die Vorlage und in der Budget-Tabelle insbesondere B51
prüfen. Das bisherige ZIP bleibt erhalten. Nach der Korrektur
`python3 -B -m unittest discover -s tools -p 'test_kit_build.py'`
und den bestehenden Paketbau erneut ausführen. Keine Lieferdateien einchecken.
Früher gespeicherte Offline-Kopien bleiben unverändert. Kein Kauf, keine
Messung der finanziellen Wirkung.

## ZIP beim Herunterladen prüfen

GEMESSEN am 28.12.2026 im lokalen Chromium mit Testdaten nach erfolgreicher
Vorprüfung. Deutsch und Englisch, jeweils bei 320, 390 und 1440 Pixeln.
Sechsmal wurde eine HTML-Fehlerseite als ZIP gespeichert. Nach sechs
404-Antworten blieb der Download als bereit markiert.

`js/kit-download.js` prüft beim Klick den einzigen Dateiabruf auf Status,
Dateityp und ZIP-Struktur. Bei einem Fehler verschwindet der Link.
„Download erneut prüfen“ prüft die Bestellung neu. Der Download braucht
einen weiteren Klick. Kein automatischer Wiederholungsversuch. Wer die
Datei bereits geladen hat, kann sie eine Minute lang aus dem Browser
erneut speichern. Ohne Skript oder Blob-Unterstützung bleibt der direkte
Download mit der bisherigen Vorprüfung verfügbar.

GEMESSEN nach der Änderung. Alle zwölf Fehlerfälle blieben ohne Download.
Nach erneuter Prüfung und in sechs direkten Erfolgsfällen waren die
Testdateien bytegleich. Sechs Tastaturproben bestanden. Mit Testschlüssel
gebaut und simulierten Zahlungsantworten liessen sich alle 52 Pakete
unverändert übergeben. QUELLE [Stripe-Leselauf](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/52375870284).
Stripe bestätigte 32 deutsche und 20 englische Kaufziele mit Paket,
Einmalpreis und Rückkehrseite. Keine Kundenzahlung oder Zustellung geprüft.
Ein Liveausfall und die wirtschaftliche Wirkung sind nicht belegt.

Bei Störungen zuerst Status und Dateityp sowie die Paketquelle prüfen.
Der Bau erzeugt ZIPs ohne Archivkommentar und prüft den Inhalt.
Gegenprobe mit `node functions/_kit_download.test.mjs` und
`node functions/_kit_cache.test.mjs`. Nach der Korrektur die ursprüngliche
Rückkehrseite verwenden. Keine Bestellkennung oder Downloadadresse teilen.

## Schulden-Plan im Einzelpaket und Finanz-Kompass

GEMESSEN am 28.12.2026 in Chromium mit erfundenen Einträgen. Bei leerem
Monatsplan enthielten 16 von 16 CSV-Exporten noch die alten Daten. Nach der
Korrektur blieb der Export in allen 16 Fällen gesperrt. Neue Eingaben
liessen sich exportieren. «Beispiel laden» stellte die Vorlage wieder her.

Der Paketbau setzt die App in beiden Lieferkopien aus der Vorlage und der
Rechenfunktion zusammen. Bei einem Abbruch zuerst die Quellen unter
`tools/schulden` und die Zuordnung im Finanz-Kompass prüfen. Dann
`python3 -B -m unittest discover -s tools -p 'test_kit_build.py'` ausführen
und den regulären Paketbau wiederholen. Keine erzeugte App oder ZIP einchecken.

GEMESSEN vor dem Update auf den öffentlichen Rechnerseiten für Budget und
Schulden. Beide nannten eine Excel-Datei. Die Einzelpläne exportieren CSV.
Der Finanz-Kompass enthält für beide zusätzlich XLSX-Vorlagen. Im lokalen
Testbau mit Testschlüssel waren beide Kopien des Schulden-Plans identisch.
Keine Zahlung oder Kundenlieferung getestet. Wirtschaftliche Wirkung offen.

## Einzelkit und Sammelpaket im Branchenvergleich

GEMESSEN am 28.12.2026 im isolierten Paketbau mit Testschlüssel. Je Sprache
enthält das Sammelpaket 19 verschiedene Branchen-PDFs. Die 5 Prompts und
die Checkliste mit 5 Punkten sind innerhalb der Sprache gleich. Beim Vergleich
der Prompts die erste Zeile mit dem Branchennamen ausnehmen. Die Einzelkits
verwenden dieselben Dateien wie die jeweiligen Ordner im Sammelpaket.

Die Kaufkarten und FAQ nennen jetzt diese Aufteilung. Das Beispiel in beiden
Shops ist der bereits frei verlinkte Spickzettel aus dem Handwerksratgeber.
GEMESSEN in 12 lokalen Chromium-Proben mit und ohne Katalogantwort.
Keine Preisänderung, kein Kauf. Die wirtschaftliche Wirkung ist offen.

Bei geändertem Lieferumfang zuerst den Paketbau gegen die Angaben prüfen
mit `python3 -B -m unittest discover -s tools -p 'test_kit_build.py' -k branchenumfang`.
Katalog, Export, englische Suchbeschreibung und FAQ je Sprache prüfen.
Dann `python3 -B tools/shop_jsonld.py --pruefen` und die Kaufkästen abgleichen.

## Hauptseite nur mit geprüften Downloadpaketen

GEMESSEN am 28.12.2026 im isolierten Test. Mit leerem Schlüssel meldete
der Bau trotz 52 Kaufzielen und fehlender ZIPs Erfolg. Eine anschliessende
Vorschau ohne Schlüssel übernahm nach einem gültigen Bau dessen 52 Pakete.
Ein Ausfall im laufenden Shop ist damit nicht belegt.

Der Direktupload fordert mit `bash build-pages.sh --produktion` den Paketbau
an. Beim Git-Build von Pages gilt das auch für den Zweig `main`. Fehlt der
Schlüssel, bleibt die alte Ausgabe erhalten. Die vorhandene Konfiguration
prüfen und nach Behebung den regulären Bau wiederholen. Keine Vorschau
hochladen. Die Vorschau ohne Schlüssel prüft weiterhin beide Shopsprachen
und schliesst alte Paketdateien aus.

GEMESSEN im Test nach dem Wiederanlauf mit Testschlüssel. Alle 32 deutschen
und 20 englischen Pakete stimmten mit der Ausgabe überein. Gegenproben in
`tools/test_kit_build.py` und `tools/test_shop_selfcheck.py`. Kein Kauf.

## Lieferumfang der deutschen Textprodukte

GEMESSEN am 27.12.2026 im lokalen ZIP-Bau mit Testschlüssel. Die Bibliothek
enthält 41 Prompts, das Textset 16 Vorlagen. Bonusregeln und Tipps zählen
nicht mit. Shop, Suchdaten und 347 Ratgeber zeigten bisher 100+ und 40.
In den beiden ZIPs ändert sich allein die Mengenangabe in der Einleitung.
Preise und Kaufziele bleiben gleich. Kein Kauf, Ertragswirkung offen.

Bei fehlenden, leeren oder doppelten Einträgen stoppt der Bau vor dem
Austausch. Die freigegebene Fassung in der geschützten Bauumgebung
wiederherstellen und den Paketbau erneut prüfen. Für die Shopangaben
`python3 -B tools/shop_jsonld.py --pruefen` und für die Kaufkästen
`python3 -B tools/add_product_crosslink.py --dry` verwenden.
Zum Aktualisieren den jeweiligen Schalter weglassen.

## Kit nach erneuter Prüfung per Tastatur herunterladen

GEMESSEN am 27.12.2026 in Chromium mit lokalen Kopien von `/danke-kit`
und `/en/danke-kit` samt Seitennavigation. Nach einer fehlenden Zuordnung
und erfolgreicher Wiederholung übersprang Tab den Download und führte
direkt zum Support. Der Fokus bleibt jetzt beim Ausblenden der Prüftaste
auf dem Statusfeld. Die Antwort selbst verschiebt ihn nicht.

Gegenprobe mit `node functions/_kit_download.test.mjs` und im Browser
bei 320, 390 und 1440 Pixeln Breite. Lokal HTTP 422 mit
`product_unassigned` simulieren, die Prüftaste mit Enter auslösen und
mit passender Paketkennung antworten. Tab führt zum Download. Bei HTTP 503
mit `file_unavailable` führt Tab wieder zur Prüftaste. Wer vor der Antwort
zum Support wechselt, bleibt dort. Keine Zahlung oder Datei abgerufen.

## Produktkarte nach einem Wechsel des Kaufziels

GEMESSEN am 27.12.2026 mit lokalen Kopien beider Shopseiten in Chromium.
Bei verspäteter Katalogantwort und Umsortierung verlor ein sichtbarer
Kaufbutton den Tastaturfokus, wenn der Link wechselte, entfiel oder doppelt
belegt war. Die Karte rutschte aus dem Bild. Ein unverändertes Ziel blieb
erreichbar. Die Katalogänderungen und Kaufziele waren simuliert.

Die Karte desselben Produkts erhält in diesem Fall den Fokus. Ihr Name
und der aktuelle Kaufstatus sind zusammen beschriftet. Enter öffnet auf
der Karte keinen Checkout. Ein neuer Kaufbutton ist über Tab erreichbar.
Wer schon weitergelesen hat, wird nicht zurückgeholt.

GEMESSEN im lokalen Browser bei 320, 390 und 1440 Pixeln Breite.
Für die Gegenprobe die Katalogantwort verzögern, einen Kaufbutton
fokussieren und das Produkt mit geändertem Ziel ans Listenende stellen.
Auch den Rückzug und eine entfernte Karte prüfen. Bei einem Fehler
die Zuordnung in beiden Shopseiten prüfen und
`node functions/_kit_preis.test.mjs` erneut ausführen.

## Zahlung bestätigt, Paket noch nicht zugeordnet

GEMESSEN am 27.12.2026 mit simulierten Stripe-Antworten. Bei bestätigter
Zahlung ohne gültige Produktkennung forderten beide Rückkehrseiten erneut
zur Zahlungsprüfung auf. Auf Englisch fehlte auch der Grund.

Die Funktion meldet in diesem Fall HTTP 422 mit `product_unassigned`.
Nur diese Kombination zeigt den Hinweis zur fehlenden Zuordnung. Für die
Rückfrage beim Support genügen zunächst Paketname und Kaufdatum. Das sind
keine Freigabenachweise. Den Link und die Bestellkennung privat halten.

Bei einer Meldung die Bestellung und die Produktzuordnung im autorisierten
Stripe-Zugang prüfen. Niemals aus dem Link auf den Kauf schliessen. Nach
Klärung lässt sich die ursprüngliche Rückkehrseite erneut prüfen.
GEMESSEN mit `node functions/_kit_download.test.mjs` auf Deutsch und
Englisch, mit und ohne Produktangabe im Link. Zwei Antworten ohne gültige
Zuordnung lösten keine Dateiprüfung aus. Nach passender Zuordnung erschien
beim nächsten manuellen Versuch der Download. Kein echter Kauf.

GEMESSEN in Chromium bei 320 × 568 Pixeln mit der beim Seitenbau
ergänzten Navigation. Die Unterkante der Supportadresse lag nach #3617
bei 672 Pixeln auf Deutsch und 601 auf Englisch. Mit den kleineren
Abständen und der kompakteren Überschrift lag sie im Test bei 481 und
507 Pixeln. Beim Nachprüfen `js/site-nav.js` mitladen. Eine isolierte
HTML-Datei unterschätzt die benötigte Höhe.

## Spickzettel und Namen der Branchen-Kits

QUELLE Die [deutsche](../shop.html) und die [englische Shopseite](../en/shop.html)
nennen für jedes Branchen-Kit einen Spickzettel als PDF, Prompts und eine Checkliste.

GEMESSEN am 26.12.2026 im privaten Testbau. Ohne das PDF für Arztpraxen
oder mit einer abgeschnittenen Kopie meldete der bisherige Bau in beiden
Sprachen Erfolg. Bei 14 deutschen und 19 englischen Kits wichen die
Überschriften in Anleitung und Standardprompts vom Katalog ab.

Der Katalogbau übernimmt den Titel und prüft die Pflichtdateien im ZIP.
Für das PDF prüft er Kennung, Endmarke und Übereinstimmung mit der
Sprachquelle. Der geschützte Bau vergleicht zusätzlich alle Dateien der
Branchenordner im Bundle mit den geprüften Einzelpaketen.

GEMESSEN am 26.12.2026 abends im privaten Test. Die manuelle Auswahl
`--slugs aerzte,alle-kits` oder `--lang en --slugs en-aerzte,en-alle-kits`
ersetzte das vollständige Sammelpaket durch ein ZIP mit einer von 19 Branchen.
Der Bau prüft jetzt vor dem ersten Schreibzugriff, ob die Auswahl für das
Bundle alle freigegebenen Branchen der Sprache genau einmal enthält.
Bei einem Abbruch die Auswahl vervollständigen und erneut bauen.
Einzelne Kits lassen sich weiterhin ohne Bundle bauen.

GEMESSEN im lokalen Wiederanlauf mit Testschlüssel. Bei den vier
PDF-Fehlern blieben die bisherigen 52 geschützten ZIPs bytegleich.
Nach Wiederherstellung stimmten alle 38 Branchentitel und beide Bundles.
Der Abgleich der kopierten Ausgabe bestätigte 32 deutsche und 20 englische
Paketzuordnungen. PDF-Inhalt, echte Zahlungen und Zustellung sind damit
nicht geprüft.

Bei einem Abbruch zuerst Titel und Spickzettel der gemeldeten Branche
unter `downloads/branchen` oder `downloads/branchen/en` prüfen.
Bei einer Abweichung im Bundle auch die Einzelpakete prüfen. Nach Korrektur
`python3 -B -m unittest discover -s tools -p 'test_kit_build.py'`
und den regulären Seitenbau erneut ausführen. Keine Testarchive hochladen.

## Pflichtdateien der Einzelprodukte

GEMESSEN am 26.12.2026. Im lokalen Test ersetzte ein ZIP mit einer Anleitung
den bisherigen Stand, obwohl das Audit-Workbook fehlte. Der Paketbau prüft
jetzt im fertigen Archiv, ob jede vorgesehene Datei genau einmal vorkommt
und Inhalt hat. Die Liste in `automation/build_product_pack.py` gilt auch,
wenn die Inhaltsliste des Finanz-Kompasses versehentlich fehlt.

GEMESSEN im privaten Gesamtbau. Bei 52 Paketen prüfte der Bau 40 Pflichtdateien
in 12 deutschen Einzelprodukten. Einzeln entfernte Testkopien von Workbook,
Inhaltsliste und Excel-Vorlage stoppten den Bau. Die geschützten ZIPs blieben
bytegleich. Nach dem Wiederherstellen gelang der Bau erneut.

QUELLE [Stripe-Leselauf](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/51907777297).
Stripe bestätigte 32 deutsche und 20 englische Kaufziele mit Produkt,
Einmalpreis und Rückkehrseite. Der schreibende Job blieb aus.
Keine echte Zahlung oder Zustellung geprüft.

Bei einem Fehler die Quelle des gemeldeten Produkts und bei Gesamtpaketen
die Inhaltsliste prüfen. Fehlende Dateien wiederherstellen, dann die Tests
und den regulären Bau erneut ausführen. Keine privaten Testarchive hochladen.
Die Prüfung beurteilt weder den fachlichen Inhalt noch die Bedienbarkeit.

```sh
python3 -B -m unittest discover -s tools -p 'test_kit_build.py'
python3 -I -B tools/pruefe_notfall_lieferung.py
```

Beim Notfall-Ordner reichen Anleitung und Leseprobe im privaten Test
nicht zur Freigabe. Die [Anfrage](#anfrage-zum-notfall-ordner) bleibt
bis zur eigenen Katalogfreigabe und Checkout-Zuordnung bestehen.

## Kaufziele nach einem Katalogwechsel

GEMESSEN nach [PR 3565](https://github.com/allengchour-glitch/aban-news-landing/pull/3565)
am 26.12.2026. Auf der Hauptdomain bestanden die Kataloge die Gegenprobe.
Für die vier Kaufskripte erlaubte die Hauptdomain noch vier Stunden im
Browser, obwohl die Pages-Adresse eine erneute Prüfung verlangte.
Deshalb nach jedem betroffenen Bau die Antwort auf der Hauptdomain
prüfen. Die Skripte sollen dort das Speichern ausdrücklich ausschliessen.
Bereits gespeicherte Skripte können bis zum Ablauf ihrer alten Frist bleiben.

GEMESSEN am 26.12.2026 in Chromium mit lokalen Kopien der öffentlichen
Seiten und ersetzten Kaufzielen. Nach dem Besuch der Spiele lieferte der
Worker trotz frischem Katalogabruf die vorige Fassung. Nach simuliertem
Rückzug blieben 32 deutsche und 20 englische Testlinks im Shop sichtbar.
Auch Budgetrechner und Audit-Workbook zeigten das alte Ziel.

GEMESSEN nach Aktivierung des geänderten Workers und Neuladen. Alle alten
Testlinks verschwanden. Nach erneuter Freigabe erschienen alle neuen Ziele.
Bei einem simulierten Katalogausfall blieb in beiden Shops der eingebettete
Katalog verfügbar. Die Spiele blieben im Speicher. Keine Aussage über
betroffene Käufer oder entgangene Verkäufe.

Bei Abweichungen zuerst die ausgelieferten Kataloge und Kaufskripte mit dem
Bau vergleichen. Der Browser soll sie vor Wiederverwendung abgleichen.
Dann den aktiven Worker prüfen und die Seite neu laden. Zum lokalen Gegencheck
im Projektordner ohne Stripe-Zugriff ausführen.

```sh
node functions/_kit_cache.test.mjs
python3 -B -m unittest discover -s tools -p 'test_shop_selfcheck.py'
```

## Kit-Download nach einer Dateistörung

QUELLE [Stripe-Leselauf](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50942532408)
vom 22.12.2026. Stripe bestätigte 32 deutsche und 20 englische Kaufziele
mit Preis und Rückkehrseite. Der schreibende Job blieb aus.
GEMESSEN Beide öffentlichen Kataloge stimmen mit diesem Stand überein.

GEMESSEN In Chromium zeigte die bisherige Seite mit aktivem Spiele-Worker
nach einem simulierten Dateiausfall beim Neuladen noch die alte Freigabe.
Nach erfolgreicher Aktivierung entfernt der aktualisierte Worker die alten
Liefereinträge aus seinem Speicher. Beide Rückkehrseiten lassen die Bestellung
auch nach einer Freigabe erneut prüfen. Die bisherige Freigabe verschwindet
sofort. Nur wenn Stripe die Zahlung bestätigt hat und die Datei fehlt oder
nicht prüfbar ist, meldet die Seite eine bestätigte Zahlung ohne Download.

Zur Gegenprobe im Projektordner ohne Anbieterzugriff ausführen.

```sh
node functions/_kit_cache.test.mjs
node functions/_kit_download.test.mjs
python3 -B -m unittest tools.test_shop_selfcheck.LieferTest
```

Wenn der Bau abbricht, die Kopien des Workers und der Downloadfunktion
in der Website mit dem geprüften Stand vergleichen. Bei einer Dateistörung
zuerst die Paketzuordnung und den Bau prüfen. Dann dieselbe Bestellung
erneut prüfen. Keine Bestellkennung oder Downloadadresse in Protokolle
übernehmen. Eine echte Zahlung und Zustellung bleiben ungeprüft.

## Einzelbuch zur KI-Sichtbarkeit

GEMESSEN am 22.12.2026. Ohne JavaScript blieb der Kaufknopf auf der Seite
stehen. Mit JavaScript ersetzte im Test auch der Link zum Anti-Hype-Buch die
Anfrage. Der PDF-Bau lieferte keine EPUBs. QUELLE für die beiden Sprachen,
Formate und den Einmalpreis von 9,99 EUR ist die [Buchseite](../ki-sichtbarkeit-buch.html).

Im vollständigen Projekt mit Node, Python, ReportLab, Pillow und pypdf prüfen.

```sh
python3 -B -m unittest discover -s tools -p 'test_shop_buch.py'
python3 -I -B tools/sichtbarkeit_buch.py
```

Der zweite Aufruf baut die Vollausgaben in einem privaten Arbeitsordner.
Er prüft beide Buchkennungen, die Kapitel und die Dateien im Einzelpaket.
Die Downloadfunktion erhält nur simulierte Zahlungsantworten. Bei fehlender
Datei bleibt die Freigabe gesperrt. Nach der Korrektur denselben Test
erneut ausführen. Mit `--ausgabe` und einem privaten Zielordner außerhalb
von Git bleibt das geprüfte Archiv erhalten. Eine vorhandene Datei bleibt
unverändert.

Vor Verkauf die Buchquelle privat absichern, das Einzelpaket der geschützten
Lieferung zuordnen und einen eigenen Kaufweg samt Rückkehr prüfen. Den
Kaufweg des Anti-Hype-Buchs, des Workbooks oder des Monitors nicht verwenden.
Die Leseproben bleiben frei.

## Paketanfrage und geschützte Buchausgaben

GEMESSEN am 22.12.2026. Auf der öffentlichen Paket-Seite war das Kaufziel
leer. Im lokalen Test verdrängten sowohl der Workbook-Link als auch der
Abo-Link die Anfrage. Die Seite übernimmt jetzt keinen dieser Links.
Sie zeigt den Entwurf auch für Webmail. QUELLE für einmalig 29 EUR
ist die [Paket-Seite](../ki-sichtbarkeit-paket.html).

Für die Gegenprobe im vollständigen Projekt
`python3 -B -m unittest discover -s tools/entwicklerbuero -p 'test_verbund.py' -k paketanfrage`
ausführen. Mit `python3 -B -m unittest discover -s tools -p 'test_kit_build.py' -k sichtbarkeit`
den Seitenbau mit Testdateien prüfen. Der Buchgenerator und die Vollausgaben
bleiben außerhalb der Website. Beide Leseproben bleiben zugänglich.

Vor einem Verkauf die geschützte Auslieferung von Buch und Maßnahmen-Vorlage,
Beginn und Ende der drei Monitor-Monate und die Zustellung der Berichte
mit Testdaten nachweisen. Dann ein eigenes Kaufziel zuordnen und die
Prüfung für diese Kombination anpassen. Bis dahin bleibt `PAKET_BUY_URL` leer.

## Kaufziele beider Shopsprachen prüfen

QUELLE [Workbook-Lauf](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50699105770).
Am 21.12.2026 bestätigte Stripe das Workbook. Der schreibende Job blieb aus.
Die übrigen Kaufziele waren in diesem Lauf nur lokal abgeglichen.

GEMESSEN am 22.12.2026. Die öffentlichen Shopseiten stimmen mit den
Exporten überein. 32 deutsche und 20 englische Kaufziele, davon 38 ohne
gespeicherte Link-ID. Mit simulierten Antworten erkannte der Lesetest alle
52 vertauschten Rückkehrseiten und bestand jeweils nach der Korrektur.

Für den Kontonachweis auf `main` den [Lesemodus](STRIPE-SHOP.md#vorhandenen-kaufweg-nur-lesen)
`kaufziele-pruefen` wählen. Die Ausgabe im Job `pruefen` und den
übersprungenen Job `shop` prüfen. Bei einem Abbruch erst die Ursache
klären. Der Lauf löst weder Zahlungen noch Downloads aus.

## Anfrage zum Notfall-Ordner

GEMESSEN am 21.12.2026. Ein fremder Testlink ersetzte bisher in der
lokalen Gegenprobe die Anfrage, auch ohne eigenen Katalogeintrag.
Öffentlich war das Feld leer. Die deutsche Seite behält die E-Mail
und zeigt die Angaben zum Kopieren auch ohne JavaScript.
Die unbelegte Lagerangabe entfällt.

Im Projektordner mit `node tools/pruefe_notfall_kaufziel.mjs` prüfen.
Der Test liest auch die echte Konfiguration und den Shopkatalog lokal.
QUELLE für die Preisprüfung ist die deutsche Produktseite mit einmalig
19 EUR. Für den zusätzlichen Kaufknopf müssen `NOTFALL_BUY_URL` und
der eindeutige Eintrag `notfall-ordner` in `data/shop-products.json`
denselben eigenen Stripe-Link haben. Bei einem Fehler die Zuordnung
prüfen und den Test wiederholen. Nach einem Katalogausfall genügt
ein erneuter Seitenaufruf. Die Prüfung belegt keine Zahlung oder
Zustellung. Vor Freigabe auch den geschützten Lieferweg prüfen.

## Notfall-Ordner privat prüfen

GEMESSEN am 21.12.2026. Der frühere Handaufruf mit `--slugs notfall-ordner`
meldete allgemeine Branchentexte als fertiges Paket. Das PDF fehlte.
Jetzt prüft der Aufruf vor dem ersten Bau die gesamte Auswahl.
Der Website-Bau schliesst die Produktquellen sowie lokale Vollversionen
aus. Die öffentliche Leseprobe bleibt unter der bisherigen Adresse.

Im Projektordner mit Node, Python, ReportLab und pypdf ausführen.

```sh
python3 -I -B tools/pruefe_notfall_lieferung.py
```

Die Prüfung erzeugt einen temporären Einzelartikel ausserhalb des Projekts.
GEMESSEN Die Vollversion mit 15 A4-Seiten und 233 Formularfeldern lag
bytegleich im Testpaket. Die Download-Funktion fand es nur bei passender
simulierter Zahlung. Bei einem Fehler die gemeldete Ursache beheben und
denselben Test erneut starten. Kein Archiv aus diesem Lauf hochladen.

Für einen Verkauf fehlen die Freigabe der eigenen Lieferquelle im
Shopkatalog und ein separater passender Checkout. Die E-Mail-Anfrage
bleibt bestehen. Kein echter Kauf und keine echte Zustellung geprüft.

## Audit-Workbook im Stripe-Shop prüfen

GEMESSEN am 21.12.2026. Lokal endet der Einzelcheck ohne Stripe-Zugang
mit Status 2. Der bisherige Handstart hätte auch den Shop abgeglichen.
Im selben [Workflow](../.github/workflows/stripe-shop.yml) auf `main`
jetzt `workbook-pruefen` wählen. Die [Anleitung](STRIPE-SHOP.md#vorhandenen-kaufweg-nur-lesen)
beschreibt den Wiederanlauf. Keinen alten Abgleich wiederholen.

Die Gegenprobe mit simulierten Antworten erkannte falsche Rückkehrseiten
und akzeptierte die korrigierten Ziele. Für eine Bestätigung durch Stripe
im jeweiligen Lauf die Ausgabe von `pruefen` und den übersprungenen Job
`shop` kontrollieren. Kauf und geschützte Zustellung bleiben offen.

## Drumming mit Daniel

QUELLE Die bestehende Percussion-Lektion «Drei Kicks, eine Snare» hat
einen [eigenen Einstieg](https://abannews.com/gitarrenstudio#drumming).
Das Songfeld heisst jetzt `drumSong`, damit der Browser am Anfang der
Lektion bleibt. Auf kleinen Geräten steht oben «Drums». «Freies Spiel»
öffnet den bisherigen Unterricht mit Zeitlupe und eigener Songdatei.

- SETZUNG Sechs Schritte in `gitarrenstudio-assets/trommel.js`.
  Kick auf eins, Snare auf vier, drei Kicks mit Daniels Snare und der
  ganze Takt beginnen bei 48 BPM. Der Wechsel zurück zur Eins läuft bei
  60 BPM. Zum Schluss spielt Daniel zwei Takte bei 72 BPM mit, danach
  bleibt der Klick. «Ganzen Beat üben» überspringt die ersten drei Schritte.
- Die beiden Antworttakte nutzen dieselbe Audiouhr wie die Demonstration.
  Die Tasten prüfen auch Kick oder Snare. Ohne Tasteneingabe läuft die
  Folge ohne Bewertung. `aban.drumming.schritte.v1` trennt die abgespielten
  Schritte unter `played` von fehlerfreien Tastenrunden unter `pads`.
  Der Mikrofontest misst separat und gibt vor dem Öffnen die Sprachsteuerung frei.
- QUELLE Die Ansagen in `trommelstimme.js` stammen aus dem lokalen
  Daniel-Bestand des Songkurses. Sie laden erst beim Start. Die vorhandenen
  Befehle verstehen im Drumming auch «Kick», «Snare» und «Ganzer Beat».
- GEMESSEN Im Chromium-Test mit einem simulierten Audiosignal lagen
  sieben Schläge im Takt und die erste Vier absichtlich 140 ms dahinter.
  AudioWorklet und ScriptProcessor erkannten alle acht und meldeten die Vier.
  Wenn der Browser ScriptProcessor braucht, pausiert die 3D-Animation
  während der Messung. Sonst gingen im Test Schläge verloren. Die
  Zählanzeige bleibt aktiv. Sehr leise Schläge können untergehen.
- Im separaten Windows-Paket `Drumming-UE5-Windows.zip` öffnet
  `STARTEN.cmd` das Projekt `BeatStudio.uproject`. Der Browser nutzt
  weiterhin WebGL. Der Test mit einem echten Handy und der Import im
  Unreal Editor stehen aus. Nur in UE5 gerenderte Videos für YouTube
  verwenden. Es wurde kein Video hochgeladen.

## Bandprobe mit Daniel

QUELLE Ausgangsstand #3465 mit WebP und Begleitung. In der
[Übungsreise](https://abannews.com/gitarrenstudio#reise-1) startet die
Taste «Bandprobe» oder der gleichnamige Sprachbefehl die Runde. Daniel
spielt vor, wartet auf die Antwort und nimmt die Band dazu. Im Finale
spielt die Band ohne seine Gitarre weiter. Der gespeicherte Schalter
für normales Mitspielen bleibt unverändert.

- `gitarrenstudio-assets/bandprobe.js` plant die Teile. QUELLE für das
  Tempo sind 80, 80, 90 und 100 Prozent der gewählten BPM, mindestens 30.
  `aban.uebungsreise.v1` speichert unter `proben` die abgespielten Teile
  und Runden, ohne die Spielqualität zu bewerten.
- `bandstimme.js` und `hoerstimme.js` laden erst auf Anforderung.
  GEMESSEN enthalten sie 55 neue Ansagen. `mitlesen.js` liefert kurze
  Untertitel. `reisehilfe.js` erklärt nach einer Antwort die erste
  Abweichung und spielt auf Wunsch die beiden Takte direkt nacheinander.
- Die Begleitung folgt auch Wechseln zwischen den Vierteln. Der Toncheck
  und der Takt-Test bleiben ohne Band. Vor dem Mikrofontest stoppt die
  Sprachsteuerung. Für weitere Änderungen an der Begleitung
  `node spiele-dev/tools/gitarre-begleitung.test.mjs` ausführen.

GEMESSEN im lokalen Chromium-Test wurden alle 144 Teile mit simulierter
Audiouhr durchlaufen. Der Hörvergleich lief mit echter Audiozeit.
Ein Neuladen nach dem ersten Teil bot die Fortsetzung bei Teil zwei an.
Offen sind Safari und der Test mit echter Gitarre und Sprachbefehlen auf
dem Handy. Dabei besonders die Balance zwischen Bass und Gitarre prüfen.

## Gitarrenstudio mit Daniel

QUELLE [Änderung #3461](https://github.com/allengchour-glitch/aban-news-landing/pull/3461),
Stand `099b95d7e` vom 20.12.2026. Ergänzung zum Lesestand bis #3460 in
`CLAUDE.md`. Der [Hauptseitenlauf](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50676074698)
war erfolgreich. GEMESSEN stimmen alle 16 geänderten Dateien für Skripte,
Stil und Übungsheft auf Abannews mit dem veröffentlichten Stand überein.

GEMESSEN bietet `gitarrenstudio.html` vier Kurse mit 115 Lektionen.
Im Verzeichnis `gitarrenstudio-assets/` stehen 40 in `kurs.js`, 31 in
`percussion.js`, 8 in `meister.js` und 36 in `reise.js`. Die
[Übungsreise](https://abannews.com/gitarrenstudio#reise-1) beginnt mit
drei Kicks und der Snare auf vier. Im zweiten Takt bleibt die Drei frei.
[Übungsheft](../gitarrenstudio-assets/Uebungsreise.pdf) und
[Songübung](https://abannews.com/gitarrenstudio-song) sind separat verfügbar.

- `studio.js` steuert Kurswechsel und lokales Speichern. Der Schlüssel
  `aban.uebungsreise.v1` enthält Fortschritt, Tempo und Hörtestergebnisse.
- `reisehilfe.js` lädt die sechs Gruppen aus `reise1.js` bis `reise6.js`
  bei Bedarf. GEMESSEN gibt es 72 Ansagen mit Lippenbewegungen. Die frühere
  Messung zur Ladegrösse vor weiteren Optimierungen wiederholen.
- `unterricht.js` und `notenband.js` wechseln beim Vorspielen die Notenzeile
  im Takt. `toncheck.js` prüft bei den Übungen 25 bis 36 einzelne Töne.
  Die Songseite nutzt ebenfalls `gitarrenstudio-kurs/sprachbefehl.js`.

GEMESSEN in Chromium liefen Kurswechsel, Wiederholen, Pausieren, Hörfragen
und erneutes Laden mit gespeichertem Fortschritt. Mikrofontöne und Befehle
waren simuliert. Als Nächstes auf einem echten Handy mit Kopfhörern testen.
In [Übung 25](https://abannews.com/gitarrenstudio#reise-25) im Toncheck H,
C, E spielen und absichtlich einen falschen Ton einfügen. Danach die
Sprachsteuerung aktivieren, «Unterricht», «Pause», «Weiter» und «Mikro aus»
prüfen. Die Spracherkennung kann Ton an den Dienst des Browsers senden.

## Stripe-Rückkehr vor Linkwechsel prüfen · 20.12.2026 abends

QUELLE Main 8a12b88ec und Übergabe R502. GEMESSEN stimmen 32 deutsche und
20 englische Ziele in den öffentlichen Karten mit den Exporten überein.
Bei 38 davon fehlt die Link-ID im Status. Der letzte nachgewiesene
[Shop-Abgleich](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49164923021)
lief am 13.12. Dieser Lauf hat ihn nicht erneut gestartet.

GEMESSEN mit simulierten Antworten übernahm der Abgleich bislang vier
fehlerhafte Links. Jetzt bleiben ein inaktiver Link, ein fremdes Paket,
ein falsches Rückkehrprodukt und eine fehlende Bestellkennung gesperrt.
Die richtige Antwort wird weiterhin übernommen. Vor einem Wechsel wird die
Kaufposition geprüft, bevor der bisherige Link abgeschaltet werden kann.

Der [Einzelcheck](STRIPE-SHOP.md) sucht ältere Links über die Shopadresse.
GEMESSEN mit simulierten Stripe-Antworten zu allen 52 Kaufzielen erkannte
er jede vertauschte Rückkehr und bestand nach jeder Korrektur wieder.
Der reale Einzelcheck für das Workbook endete mit Status 2. Hier fehlt
`STRIPE_API_KEY`, das Plugin lieferte keine Kontoliste. Sobald Lesezugriff
vorliegt, denselben Einzelcheck ausführen. Keine Zahlung oder Auslieferung
ausgelöst. Die finanzielle Wirkung ist offen.

## Audit-Workbook bei Katalogausfall · 20.12.2026 mittags

QUELLE Main 7c43e6cf7, Übergabe R492, öffentliche Verkaufsseite, Shop und
Katalog. GEMESSEN ein eigenes Ziel für das Workbook zu 29 EUR, passend
zum gespeicherten Stripe-Status. Die zentrale Einzelzuordnung ist leer.
Bei simuliertem HTTP 503 oder ausbleibender Antwort blieb vor der Änderung
nur eine E-Mail-Anfrage. Ein Ausfall im laufenden Betrieb ist nicht belegt.

SETZUNG Nach acht Sekunden bricht die Seite den Katalogabruf ab. Bei
technischen Störungen führen die Shopkarte und eine manuelle Wiederholung
weiter. Bei Drosselung oder widersprüchlichen Angaben bleibt die Anfrage.
Eine verspätete Antwort kann das neu geprüfte Ziel nicht ersetzen.
Der Projektabgleich prüft den eingebetteten Shopkatalog und dessen Anzeige
vor dem Netzabruf. Der separate Katalogexport muss weiterhin übereinstimmen.

GEMESSEN 831 Prüfungen des Kaufknopfs bestanden. In Chromium bestanden
zwölf Fälle bei 390 und 1440 Pixeln mit lokal beantworteten Anfragen.
Für den nächsten Abgleich den aktiven Zahlungslink und seine Rückkehrseite
im zugehörigen Stripe-Konto lesend prüfen. Keine echte Zahlung oder Lieferung
getestet. Der finanzielle Effekt ist offen.

## Preis und Kaufziel vor dem Upload · 20.12.2026 morgens

QUELLE Main 6e643a87f, Übergabe R479 und die öffentlichen Shopseiten samt
Exporten und Ersatzkatalogen. GEMESSEN stimmten 32 deutsche und 20 englische
Kaufziele mit den gespeicherten Angaben überein. Zwei englische Ziele blieben
bewusst leer. Der Stripe-Zugang lieferte keine Kontoliste.

GEMESSEN in einer temporären Kopie mit unveränderten Links. Der Selbsttest
erkannte vorher keine der 52 Betrags- und 52 Währungsabweichungen im
gespeicherten Status. Jetzt erkannte er alle 104. Nach jeder Korrektur
bestand der Abgleich wieder. Auch der Ratgebergenerator prüft diese Angaben.

Der Build vergleicht die eingebetteten Karten und die Ersatzkataloge in
`_site` mit den Shop-Exporten. Bei Abweichungen erst die Preisbelege prüfen,
dann die Anzeigen aus dem bestätigten Export neu erzeugen. Mit
`python3 -B tools/shop_selfcheck.py --vorschau` lässt sich die fertige
Ausgabe ohne Paketprüfung bei fehlendem Salt prüfen. Für den regulären
Paketabgleich bleibt `--deploy` mit Salt erforderlich. Kein Kauf ausgelöst,
keine Preise geändert. Finanzielle Wirkung noch nicht gemessen.

## Paketlieferung nach dem Kauf · 20.12.2026

QUELLE Main 6f722e1e7, Übergabe R479 und öffentliche Kopien von
`/danke-kit` und `/en/danke-kit`. GEMESSEN mit Testbestellungen im
lokalen Chromium bei 390 und 1440 Pixeln. Vorher enthielten acht von
acht ZIP-Abrufen die Bestellkennung im Herkunftsverweis. Im geänderten
Stand waren es null von acht. Der Browser speicherte alle acht Testdateien
unter ihrem Paketnamen. Zwölf unpassende Antworten blieben gesperrt.

GEMESSEN mit einzeln entfernten Testpaketen erkannte der Selbsttest
vorher 32 von 32 deutschen und 0 von 20 englischen Lücken. Jetzt erkannte
er alle 52, ohne interne ZIP-Namen auszugeben. Bei gesetztem Salt prüft
`build-pages.sh` zusätzlich die fertigen Kopien gegen die geprüften Originale.
Bei einem Fehler die Zuordnung und die Kopie berichtigen und erneut bauen.
Echte Zahlung, Kundenlieferung und Ertragswirkung sind offen.

## Kaufkarten bei gestörtem Abruf · 16.12.2026

QUELLE Main fa127d799, Übergabe R476 und die öffentlichen Seiten
`/shop` und `/en/shop`. Beide warteten auf ein externes Katalogskript.
GEMESSEN im lokalen Chromium-Test mit absichtlich hängendem Skript
erschien vorher kein Kaufbutton. Ein Ausfall im Betrieb ist nicht belegt.

`tools/shop_jsonld.py` bettet die vorhandenen Kataloge in beide Seiten
ein. Beim Nachladen prüft der Shop die Zuordnung der Kaufziele weiter.
Verschiebt sich ein sichtbarer, fokussierter Link aus dem Bild, folgt
ihm die Ansicht nur bei unverändertem Ziel im selben Produkt.

GEMESSEN im Browser vorher 84 von 132 Fällen bestanden, danach alle 132.
Auch bei blockierten Folgeabrufen waren alle 32 deutschen und 20 englischen
Kaufziele erreichbar. Keine echte Zahlung oder Lieferung geprüft.

## KI-Monitor vor der Übergabe einzeln prüfen · 16.12.2026

QUELLE Main fc188d883, PR #3409 und Übergabe R476. GEMESSEN mit
Testdaten blieb nach einem Auftragswechsel die alte Datei neben der
neuen liegen. Nach einem Schreibabbruch enthielt der Verlauf bereits die
Messung, während die Datei noch ein Entwurf war.

Der [private Aufruf](../monitor/README.md) mit `--stripe uebergabe` und
`--auftrag` gleicht die gewählte Datei mit dem aktuellen Monatsbericht
ab. Er kontrolliert die Eindeutigkeit der lokalen Zuordnungen und liest
nur für den gewählten Auftrag Checkout und Abo erneut. Die Prüfkopie
entsteht in einem eigenen Ordner. Frühere Kopien bleiben erhalten.
Kein Versand und keine Modellanfrage bei der Übergabe.

GEMESSEN mit simulierten Daten 18 Übergabefälle bestanden. Mit dem
Stripe-SDK ergaben 14 weitere Fälle eine gültige Kopie und 13 Sperren.
Echte Kontozuordnung, Zustellung und finanzielle Wirkung bleiben offen.

## KI-Monitor bei unterbrochener Antwortreihe · 15.12.2026

QUELLE Main be86fb6cf, Übergabe R468 und Abgleich aus PR #3401.
Nach einer belegten Nennung und einem Timeout desselben Anbieters verlor
der Generator den Treffer. Beim Neustart konnten neue Antworten den
Bericht auf «nicht genannt» drehen. Jetzt bleibt der Treffer gespeichert.
Der Bericht kennzeichnet Lücken und lässt den Monatsvergleich aus.
Ohne Treffer bleibt eine abgebrochene Prüfung erneut möglich.

GEMESSEN mit Testdaten über beide Starts im Timeout-Fall vorher 5,
jetzt 2 simulierte Modellanfragen. Alle 8 Wiederanlauffälle bestanden.
In beiden Stripe-Gegenproben sperrte eine offene Rechnung den Neubau.
Nach erneut gültigem Abgleich entsprach die Ausgabe bytegenau dem
ersten Bericht. Keine echten Zahlungen, Modellaufrufe oder Nachrichten.
Live-Abgleich, Zustellung und finanzielle Wirkung bleiben ungeprüft.

## Kit-Download nach unterbrochener Prüfung · 15.12.2026

QUELLE Main f7d1b9eba, Übergabe R467 und offene Arbeiten abgeglichen.
Die öffentliche deutsche und englische Rückkehrseite enthielten denselben
Prüfcode wie im Repository. Bei fehlendem AbortController, einem sofortigen
Anfragefehler oder einem wiederhergestellten gesperrten Knopf konnte die
Anzeige bei der Zahlungsprüfung stehen bleiben.

Beide Seiten lassen die Prüfung nach Fehlern manuell erneut zu. Die Frist
umfasst auch das Lesen der Antwort. Späte Antworten ändern das Ergebnis
eines neuen Versuchs nicht. Ohne JavaScript oder nötige Browserfunktionen
bleibt ein Hinweis zum Browserwechsel und gegen einen zweiten Kauf sichtbar.
Die serverseitige Zuordnung aus der bisherigen Lieferprüfung bleibt bestehen.

GEMESSEN mit simulierten Antworten in Chromium bei 320 und 390 Pixeln
vorher 8 von 36, danach 36 von 36 Fällen bestanden. Weitere 84 Browserfälle,
152 Lieferprüfungen und 545 Kaufwegprüfungen bestanden. Im Katalogtest
stimmten 52 Zuordnungen auch im alten Format. Alle 2652 vertauschten
Zuordnungen blieben gesperrt. Keine Zahlung oder geschützte Datei abgerufen.
Reale Kaufabschlüsse, Supportaufwand und finanzielle Wirkung sind unbekannt.

## Bezahlte Monitor-Abos vor dem Monatslauf prüfen · 15.12.2026

QUELLE Stand 3850ef8db und `js/checkout-config.js`. GEMESSEN mit
Testdaten lösten eine ungeprüfte Stripe-Zuordnung, ein fremdes Produkt
und eine Testzahlung jeweils eine simulierte Modellprüfung aus.
Jetzt stoppen alle drei Eingaben vor der Messung und der Ausgabe.

Der private [Monatslauf](../monitor/README.md) kann Checkout, Zahlungslink,
Kundenkonto, Abo und bezahlte Rechnungsperiode lesend abgleichen.
Jeder Wiederanlauf prüft erneut. GEMESSEN lokal 38 Monitorprüfungen
und 14 Fälle mit dem Stripe-SDK und simulierten Antworten bestanden.
Ein Abbruch bei Drosselung liess den vorhandenen Bericht unverändert.

Offen sind ein bestätigter Lesezugang und die private Zuordnung der
Abos. Zuerst nur `--stripe pruefen` ausführen. Signierte Ereignisse
für Folgezahlungen und Rückerstattungen sowie die geschützte Zustellung
bleiben zu prüfen. Kein Versand und keine Änderung am Zeitplan.

## Interne Monitorpfade direkt sperren · 15.12.2026

QUELLE PR 3399 und Lauf 49437327029. GEMESSEN Cloudflare bestätigte
45 von 45 Bereinigungspaketen. Trotzdem antwortete die Hauptdomain
für den alten Generator noch mit HTTP 200 und der früheren Prüfsumme.
Der Versionsabruf und die neue Bereitstellung lieferten HTTP 404.
Eine erfolgreiche Bereinigung allein belegt daher keine Entfernung.

Die vorhandene Pages-Anwendung beantwortet Unterpfade des Monitorordners
direkt mit HTTP 404 ohne Speicherung. Die Kurzadresse /monitor führt
weiter zum Angebot. GEMESSEN lokal 186 API-Prüfungen einschliesslich
simulierter alter Kopie und 27 Monitorprüfungen bestanden.

## Cache der früheren Monitorquellen · 15.12.2026

QUELLE PR 3398, Cloudflare-Lauf 49436140504. GEMESSEN nach dem Upload
HTTP 404 für die Generatorquelle in der neuen Version und mit Versionsparameter
auf der Hauptdomain. Ohne Parameter kam weiter HTTP 200 mit dem alten,
über die Prüfsumme identifizierten Quelltext. Das betrifft den Generator.
Es gibt keinen Nachweis einer Veröffentlichung von Kundendaten.

Die bestehende Cache-Bereinigung berücksichtigt nun auch die in Git erfassten
Monitorquellen. GEMESSEN vor der Änderung fehlte der Generator in der Liste.
Danach enthält die Liste die Quelle genau einmal und keine lokalen Berichte.
Zeitplan, Konten und Einrichtung bleiben unverändert.

## Monitorberichte nach Abbruch wieder aufnehmen · 15.12.2026

QUELLE Main 553fe610c, PR 3393, R466 und offene Arbeiten abgeglichen.
GEMESSEN mit synthetischen Eingaben vor der Korrektur zwei Abfragen,
aber nur eine Datei für zwei Firmen mit derselben ID. Der zweite Lauf
im selben Monat deutete die erste Messung als Vormonat. Der lokale
Seitenbau kopierte drei private Testdateien ins Ausgabeziel.

Der Generator prüft jetzt die ganze Liste vor einer Anfrage, speichert
bekannte Messungen vor der HTML-Ausgabe und kann damit nach einem Abbruch
den Bericht im selben Monat wiederherstellen. Unbekannt bleibt erneut
prüfbar. Für private Daten den externen Ordner laut monitor/README.md
verwenden. Der Seitenbau schliesst monitor/ aus und prüft das Ziel.

GEMESSEN nach der Korrektur keine Anfrage bei ID-Konflikt, eine simulierte
Messung für zwei gleiche Monatsläufe. Keine der drei Testdateien mitkopiert.
Lokal 26 Monitorprüfungen, 19 Kaufknopfprüfungen und vier Prüfungen der
Bereitstellung bestanden. Keine Kundendaten, keine Zahlung, kein Versand.
Stripe-Zuordnung und automatische Zustellung bleiben offen. Wirtschaftliche
Wirkung unbekannt.

## Vom Gratis-Check zum eigenen Workbook · 14.12.2026

QUELLE Main c5f9efccc, Empfang vom 13.12., R466 und offene Arbeiten
abgeglichen. PR 3391 und der Stripe-Abgleich d6af9ac24 sind übernommen.
GEMESSEN vor der Änderung auf abannews.com ein eigenes Workbook-Ziel
für 29 EUR im Katalog. Im deutschen und englischen Studio führte der
Gratis-Hinweis zum kostenpflichtigen Workbook. Der Gratis-Check warb für
monatliche automatische Berichte. Das Büro meldete eine Abweichung und
zeigte für das Workbook weiterhin den E-Mail-Weg.

Beide Studioseiten trennen jetzt Gratisfragen und das deutsche Workbook.
Nach den Fragen führt der Knopf zur Kaufbox. Das separate Abo führt zur
Erklärung der noch zu klärenden Reportlieferung. Die Büroprüfung vergleicht
Seitenquelle, Preis und Zuordnung im Shop und erkennt den Mail-Rückfall.

GEMESSEN im Offline-Browser bei 320, 390 und 1440 Pixeln im hellen und
dunklen Modus vorher 18 von 60 Kriterien, danach alle 60 erfüllt.
Gegenprobe mit lokaler Antwort des Gratis-Checks und simuliertem Katalogausfall.
Im lokalen Büroaufbau 14 von 14 Einstiegen im Quelltext gefunden.
Keine Zahlung, kein Abruf geschützter Downloads. Ertrag nicht gemessen.

## Deutsche Kaufwege bei einem Katalogwechsel · 13.12.2026 abends

QUELLE Main c503c7b39, Übergabe R455 und offene Arbeiten abgeglichen.
GEMESSEN 31 eindeutige Kaufziele im öffentlichen deutschen Katalog. Alle
390 gebauten Ratgeber-Kästen stimmen mit den zugeordneten Angeboten überein.
Erst mit vertauschten Testdaten führte der Budget-Plan zum Schulden-Plan.

Die 14 Rechner- und Themenseiten vergleichen die frische Zuordnung mit dem
vorhandenen Ersatzkatalog. Bei Konflikten bleibt der Link zur eigenen Karte.
Ratgeber prüfen den eingebauten Link und verweisen bei einem Zielwechsel
zur Prüfung in den Shop. Dort sind nur die strittigen Kaufknöpfe gesperrt.
Der Generator prüft vor dem Schreiben den gespeicherten Stripe-Status.

GEMESSEN im Offline-Browser bei 390 und 1440 Pixeln vorher 38 von 60 Fällen
bestanden, danach alle 60. Dazu 545 Kaufwegprüfungen und 119 Python-Tests
für Shop, Paketbau und Ratgeber bestanden. Das Workbook fehlt weiter im Shop.
Lokale Hashprüfung ohne Download-Salt offen. Keine Kontoprüfung, Zahlung
oder geschützte Datei abgerufen. Finanzielle Wirkung nicht gemessen.

## Englische Kaufkarten und eindeutige Zahlungsziele · 13.12.2026 mittags

QUELLE Main 36e80cb50, Tagesprotokoll R441 und offene Arbeiten geprüft.
PR 3386 bleibt übernommen. Das Seitenskript, der englische Ersatzkatalog und
die frische Shopliste stimmten vor der Änderung mit dem Ausgangsstand überein.
GEMESSEN 22 Karten, 20 eindeutige Stripe-Ziele und zwei bewusst leere Ziele.
Alle 19 englischen Branchenverweise führen zur jeweils passenden Karte.

Bei simulierten Doppelbelegungen blieben beide Kaufknöpfe aktiv. Jetzt
prüft die englische Seite die sofort angezeigten und die nachgeladenen Daten.
Wandert ein bekannter Link beim Nachladen zu einem anderen Produkt, wird er
gesperrt. Ein neues eindeutiges Ziel bleibt möglich. Nach einer Umsortierung
bleibt die zuvor sichtbare Zielkarte im Blick. Der Selbsttest vergleicht
beide Sprachen getrennt mit dem gespeicherten Stripe-Status und erkennt
auch doppelt verwendete Links über die Sprachgrenze hinweg.

GEMESSEN im Offline-Browser bei 390 und 1440 Pixeln vorher 18 von 54 Fällen
bestanden, nachher alle 54. Dazu 491 Prüfungen der Kaufwege und 78 Python-Tests
für Shop und Paketbau bestanden. Keine aktuell falsche Zuordnung im öffentlichen
Katalog nachgewiesen. Keine echte Zahlung, Kontoabfrage oder geschützte Datei
abgerufen. Finanzielle Wirkung nicht gemessen.

## Audit-Workbook vor dem Stripe-Abgleich prüfen · 13.12.2026 morgens

QUELLE Main 5cc917c35, Tagesprotokoll R436 und offene Arbeiten abgeglichen.
Die sichtbare Kaufbox und die Suchdaten nennen 29 EUR. Im Kit-Katalog stehen
29 CHF. Die öffentliche Konfiguration und der Shop führen keinen eigenen
Workbook-Link. Der letzte auf GitHub sichtbare Lauf von stripe-shop.yml
war ein Handstart am 01.10.2026. Kein aktueller Stripe-Kontonachweis.

GEMESSEN mit simuliertem Anbieter hätte der manuelle Abgleich für das
Workbook trotz des Widerspruchs Produkt, Preis und Link angelegt. Jetzt
überspringt er es vor dem ersten Aufruf und lässt den Status unangetastet.
Der Knopf verwirft widersprüchliche Preisangaben und erkennbare Doppelbelegungen
von Kaufzielen. Kein unbelegtes InStock mehr. Die zentrale Zuordnung behält
Vorrang und wird gegen andere zentrale Links geprüft. Der Katalogweg prüft
zusätzlich andere Katalogzeilen. Die Anfrage bleibt bei Konflikten erhalten.

GEMESSEN im Trockenlauf beide Shop-Exporte unverändert. 740 Prüfungen am
Kaufknopf und 17 Tests am Abgleich bestanden. Offline im Browser 40 von 40
statt 12 von 40 Fällen bestanden. Keine Zahlung, Nachricht oder Preisänderung.
Finanzielle Wirkung nicht gemessen. Vor Freischaltung Abrechnungswährung
entscheiden, eigenen Checkout und geschützte Lieferung samt verzögerter Zahlung
prüfen. Monitor-Abo und automatischer Report bleiben getrennt.

## Kit-Download nach der Zahlung · 13.12.2026

QUELLE Main 0c8a90ed6, Übergabe R432 und offene Arbeiten geprüft. Der Abgleich
beginnt nach dem Kaufweg aus PR 3384. `automation/stripe_sync.py` setzt beim
Anlegen die Produktkennung in den Rückkehrlink und in die Stripe-Metadaten.
Die beiden Dankeseiten übergaben bisher nur die erste Bestellkennung.
Bei sieben simulierten Widersprüchen gab die Funktion jeweils einen Link aus.
Eine echte Fehlzustellung ist damit nicht nachgewiesen.

Jetzt prüft `functions/api/kit-download.js` die Kennung der Stripe-Antwort
und vergleicht das bezahlte Paket mit der Produktangabe im Link, falls vorhanden.
Bei Abweichungen entfällt die Dateiprüfung. Beide Sprachversionen prüfen
die Antwort zusätzlich. Wer schon gezahlt hat, kann die Prüfung wiederholen.
Kein neuer Kauf nötig. Ältere eindeutige Links ohne Produktangabe bleiben gültig.

GEMESSEN mit Testdaten bestanden 136 Lieferprüfungen und 84 Browserfälle
auf Deutsch und Englisch bei 390 und 1440 Pixeln. Im Katalogtest bestanden
alle 51 Zuordnungen mit Stripe-Link auch im alten Format. Alle 2550 vertauschten
Zuordnungen blieben ohne Dateiprüfung und ohne Link. Keine echten Käufe,
geschützten Downloads oder Nachrichten. Finanzielle Wirkung nicht gemessen.

## Kaufkarten aus Rechnern und Ratgebern · 12.12.2026 abends

Main 7aaa1f3a6, Tagesprotokoll R425 und offene Arbeiten abgeglichen. Der
vorige Anker-Fix war auf vier Rechner begrenzt. Beim simulierten Ausfall
des Produktkatalogs verloren neun weitere Seiten das Sprungziel und der
Franchise-Rechner führte zu einem Ratgeber. Bei doppelter Kennung übernahmen
alle 14 Seiten den ersten Treffer. Knöpfe und Abrufcode auf den 14 öffentlichen
Seiten vor der Änderung mit dem Ausgangsstand abgeglichen.

Jetzt ist die Shopkarte der feste Einstieg. Der bestehende Client kit-preis.js
liest die Produktkennung aus dem Anker. Er übernimmt einen direkten Stripe-Link
mit Preis nur bei eindeutiger Zuordnung im Katalog. Der Shop sperrt widersprüchliche
Karten und hält das sichtbare Ziel beim Nachladen im Blick. Die Büro-Zentrale liest
dafür das gemeinsame Skript mit. Auslöser, Rechte und Takt bleiben gleich.

GEMESSEN in Offline-Chromium bei 390 und 1440 Pixeln mit sechs Katalogvarianten
vorher 44 von 168 Fällen bestanden, jetzt 168 von 168. Alle 140 Ersatzkarten sichtbar.
Weitere 54 Fälle mit verzögerter Antwort und Tastaturnavigation bestanden.
363 Prüfungen am Kaufskript, 91 Lieferprüfungen und 33 Entwicklerbürotests grün.
Keine echten Käufe oder Kundennachrichten. Zugang, Zahlung und Auslieferung bei
Stripe sind damit nicht belegt. Finanzielle Wirkung nicht gemessen. Im veröffentlichten
Katalog fehlen weiterhin eigene Kaufziele für Workbook, Komplettpaket und Notfall-Ordner.
Prüfläufe und tatsächliche Bereitstellung im zugehörigen PR nachlesen.

## Büroprojekte und Lieferpakete prüfen · 12.12.2026 nachmittags

Auf Main 6ccf72cc0 nach PR3382, Übergabe R415 und offene Arbeiten abgeglichen.
Im Web-Büro fand die Suche trotz sichtbarer Hinweise weder Stripe noch Abo.
Nach dem Neuzeichnen waren Filter und Fokus weg. Der Kopierbereich konnte einen
ausgefilterten Auftrag behalten. Fünf Angebote wechselten in der Planung das Büro.
Workbook, Komplettpaket und Notfall-Ordner öffnen jeweils eine E-Mail-Anfrage.

Jetzt dieselben 14 Projekte in Planung, Obsidian und Webansicht. Die Zentrale
und der öffentliche Seitenbau prüfen die jeweiligen Seitenquellen, Konfigurationen
und Katalogziele. Unlesbare Quellen und Abweichungen kommen unter „Prüfen“.
Beim Aktualisieren der Betriebsdaten bleibt die Auswahl im offenen Büro erhalten.
Projektfilter und Auftragsauswahl stimmen überein. Keine neue Automation.
Die Vorlage des privaten Dashboards enthält keinen vorgetäuschten Prüflauf.

Bei den vier Prototypen genügten bisher zwei ZIP-Dateien mit beliebigem Text.
Werkstatt und öffentlicher Import prüfen Dateiliste und Inhalt beider Pakete.
GEMESSEN 16 fehlerhafte Varianten abgewiesen, echte Pakete unverändert bei
vier von sieben Meilensteinen. 32 Entwickler-, 80 Büro- und 74 Assistententests,
44 Bauprüfungen und 31 erkannte Baumutationen. Lokal 98 Dashboardprüfungen
sowie 342 Browserbedingungen bei 390 und 1440 Pixeln plus 12 Gegenproben grün.
Ausführung und Veröffentlichung im PR nachlesen. Kein Upload ins private Dashboard.
Keine echten Käufe, Kundennachrichten oder Kontoänderungen. Die statische Prüfung
belegt keine Zahlungen, geschützte Auslieferung oder finanzielle Wirkung.

## Audit-Report nach Hänger bewusst fortsetzen und Parallelstarts verhindern ·12.12.2026 mittags

Neuer Ertragslauf auf isoliertem `codex/ertrag-1212-audit-report` vom frischen Main
db59cfbf2. Seit dem letzten Fix kam nur das Auswahl-Ledger hinzu; Regeln, Übergaben,
Auditquellen und offene Arbeiten abgeglichen. PR3379/3380/3381 sind übernommen und
öffentlich bestätigt. Ihre Lizenzprüfung bleibt bytegleich. Keine Video-, Ads-,
Shop-, Konto- oder neue Projektarbeit aus diesem Auftrag.

Originalbefund: Reporttransport oder JSON-Inhalt können die Erstellen-Taste nach
120 Sekunden virtueller Zeit weiter blockieren. Wiederholte Formularabgaben erzeugen
parallele Reportanfragen; eine neue Lizenzbestätigung hebt die laufende Reportsperre
auf, und der alte Reportabschluss kann eine zwischenzeitliche Lizenzablehnung wieder
entsperren. Öffentliche DE/EN-Inlineclients am 12.12. um 12:04 UTC HTTP200 und bytegleich
zum reproduzierten Original gelesen. Keine reale Kundenbetroffenheit daraus behauptet.

Jetzt gemeinsame 60-Sekunden-Browserfrist über Abruf und JSON, eigener Controller/Timer
und Promise.race auch bei ignoriertem Abort. Nur eine Reportanfrage je laufendem Ablauf,
keine automatische Wiederholung. Eingaben und vorhandener Report bleiben erhalten;
späte Antworten verändern neuere Ergebnisse nicht. Ein bewusster neuer Versuch ist nach
Abschluss möglich. Bestätigte Freigabe und laufender Report werden getrennt gehalten:
Lizenzbestätigung hebt Busy nicht auf, Finally respektiert eine aktuelle Ablehnung.
Unbestätigte gespeicherte Schlüssel starten noch keinen Report. Backend, Ratequoten,
Preise, Checkout und Modellparameter unverändert. Browser-Abort beweist keinen
serverseitigen Kostenstopp und keine Rückerstattung verbrauchter Quoten.

GEMESSEN 1094 Bedingungen in 168 Fällen grün, bisherige 824 erhalten. Identische Suite
am Original: 1006 grün, 88 Assertionfehler, 0 Laufzeitfehler. Unabhängige Gegenprobe:
96 Bedingungen in 24 Fällen grün, Original 38 Assertionfehler. Zehn gezielte Mutanten
in beiden Suiten erkannt. Nativer Offline-Chromiumlauf DE/EN bei 390/1440: 444 Bedingungen
in 28 Kontexten grün; Original 60 Assertionfehler in 20 Zielkontexten, acht schnelle und
59-Sekunden-Kontrollen grün. Beide 0 JavaScriptfehler und 0 übersprungene Folgeaktionen.
Mehrfachabgaben über die native requestSubmit-API geprüft, keine pauschale Behauptung
über physisches Doppel-Enter. Keine echten Lizenz-, Modell-, Report- oder Kaufaufrufe.
Bestehende Hype-Schritte einschließlich API181, Lieferung91, Workbook523 und Webhook30
lokal grün; unabhängiger enger Review ohne Blocker.

Vorhandene Testsuite und Pfadfilter genutzt; kein neuer Workflow oder Zeitplan. Echte CI,
regulären Merge, tatsächlichen Hauptseiten-Direct-Upload und öffentliche DE/EN-Quellen
im zugehörigen PR frisch prüfen. Lokale Tests und PR-Deploy-Skip sind kein Deployment.
Private Belege außerhalb Git; bestehende CLAUDE-/Shared-Memory-Verweise erhalten,
parallele Memory-Arbeit nicht überschrieben; Claude-Kenntnisnahme unbekannt.

Wirtschaftlicher Bezug: bedienbare Wiederaufnahme und weniger vermeidbare parallele
Modellanfragen sowie Supportnacharbeit. Finanzielle Wirkung nicht gemessen.
Nächste getrennte Gegenprobe: Website-Text-Kennzeichnung bei grounded:false; dazu liegt
ein unveränderter Browser-Nebenbefund vor. Auch 402/reason:error bleibt eine separate
Antwortvertragsfrage und ist nicht als behoben auszugeben.

## Audit-Lizenzprüfung nach hängender Anfrage wieder aufnehmen ·12.12.2026 morgens

Neuer Ertragslauf auf isoliertem `codex/ertrag-1212-audit-frist` vom frisch gelesenen
Main 8849e8127. Regeln, Übergaben und offene Arbeiten abgeglichen. PR3379 und PR3380
sind übernommen und öffentlich bestätigt; ihre Race- und Antwortschutzregeln bleiben
erhalten. Keine weitere Video-, Ads-, Shop- oder Kontoaktion aus diesem Auftrag.

Neuer Originalbefund: Browsertransport oder JSON-Inhalt der Audit-Lizenzprüfung können
ohne eigene Clientfrist hängen. Nach 120 Sekunden virtueller Browserzeit bleibt die
manuelle Prüftaste deaktiviert; auch die stille Startprüfung endet nicht mit einem
Störungshinweis. Die vorhandene achtsekündige Serverfrist schützt diesen Browserpfad
nicht. Öffentliche DE/EN-Inlineclients am 12.12. um 06:02 UTC HTTP200 und bytegleich zum
reproduzierten Original gelesen. Keine reale Anbieterstörung oder Kundenbetroffenheit
daraus abgeleitet.

Eine gemeinsame 15-Sekunden-Frist umfasst jetzt Abruf und Antwortinhalt, entsprechend
dem vorhandenen Studio-Muster. Je Versuch eigener Controller und Timer; Promise.race
beendet die Wartephase auch bei ignoriertem Abort. Timer werden vor dem Generation-Guard
bereinigt, damit auch alte Versuche ihre eigene Frist entfernen. Knopf und Störungshinweis
erlauben eine bewusste Wiederprüfung; keine automatische Wiederholung. Eingaben,
gespeicherte Schlüssel und frühere bestätigte Freigaben bleiben bei Timeout erhalten.
Verspätete Antworten verändern den neueren Zustand nicht. Backend, Reportcode, Preise,
Checkout, Speicherschema und übriges HTML unverändert.

GEMESSEN 824 Clientbedingungen in 118 Fällen grün, bisherige 486 Bedingungen erhalten.
Identische Suite am Original: 696 grün, 128 Assertionfehler, 0 Laufzeitfehler. Kontrollen
mit Antwort kurz vor Frist, gemeinsamer Transport-/Inhaltsfrist, Timerbereinigung,
manueller Wiederaufnahme und späten gültigen/ungültigen Antworten enthalten. Bestehende
Hype-Node-Schritte einschließlich 181 API-, 91 Liefer-, 523 Workbook- und 30 Webhookprüfungen
lokal grün. Unabhängige Browser-, Review- und echte CI-Belege im zugehörigen PR frisch
lesen. Kein echter Lizenz-, Modell-, Report-, Checkout- oder Kaufaufruf durch die Tests.

Vorhandene Testsuite und Pfadfilter weitergenutzt; kein neuer Workflow oder Zeitplan.
Regulären Merge, tatsächlichen Hauptseiten-Direct-Upload und öffentlichen DE/EN-Abgleich
im zugehörigen PR prüfen; lokale Tests und ein grüner PR-Deploy-Skip sind kein Deployment.
Private Rohbelege außerhalb Git. Bestehende CLAUDE-/Shared-Memory-Verweise erhalten,
parallele Memory-Arbeit nicht überschrieben; Claude-Kenntnisnahme unbekannt.

Wirtschaftlicher Bezug: ein hängender Lizenzabruf blockiert die manuelle Freischaltung
nicht dauerhaft; mögliche vermiedene Zugangsstörungen und Supportnacharbeit.
Finanzielle Wirkung nicht gemessen. Nächste getrennte Gegenprobe: hängende
Report-Erstellung und bewusste Wiederaufnahme.

## Audit-Lizenzantwort: Störung von bestätigter Entscheidung unterscheiden ·12.12.2026

Neuer Ertragslauf auf isoliertem `codex/ertrag-1212-audit` vom frisch gelesenen
Main4357a3684. Regeln und Übergaben seit dem letzten Audit-Fix unverändert; offene
Arbeiten abgeglichen. PR3379 ist übernommen und öffentlich bestätigt, dessen Race-Guards
bleiben erhalten. Video-Entwurf3378 mit offener FPS-Präferenz nicht erneut bearbeitet.

Neuer Originalbefund in DE/EN: HTTP500 mit valid:true oder HTTP200 mit valid als Text
schalteten die Anzeige frei und speicherten den ungeprüften Schlüssel. Der tatsächliche
Endpointvertrag für Anbieterfehler ist HTTP200/valid:false/status:error; der Client
nannte das fälschlich ungültig/abgelaufen und sperrte einen vorher bestätigten Zugang.
Öffentliche App-Inlineclients am12.12.00:08UTC HTTP200 und bytegleich zum reproduzierten
Original gelesen. Keine echte Anbieterstörung oder Kundenbetroffenheit daraus behauptet.

Jetzt sind erfolgreicher HTTP-Status, boolesches valid und das Fehlen eines ausdrücklichen
Fehlerstatus erforderlich. Unbestätigte Antworten erzeugen keine Freigabe, überschreiben
keinen gespeicherten Schlüssel und widerrufen keine frühere Bestätigung. Bestätigtes
valid:false sperrt weiterhin. Auch Startstörungen zeigen einen verständlichen Hinweis;
eine erfolgreiche manuelle Wiederprüfung ersetzt den alten Fehlerhinweis. Kein Retry,
keine neue Frist und keine Änderung an Backend, Reportcode, Preisen oder Checkout.
Der serverseitige Lizenzschutz bleibt maßgeblich; falsche UI-Freigabe war kein Nachweis
eines möglichen geschützten Reportabrufs.

GEMESSEN486 Clientbedingungen in80 Fällen grün, davon die bisherigen146 erhalten.
Identische Suite am Original372grün/114 Assertionfehler/0 Laufzeitfehler. Fünf gezielte
Mutanten erkannt. Unabhängiger nativer Offline-Chromiumlauf DE/EN×390/1440:296 Bedingungen
in28 Kontexten grün; Original48 Assertionfehler in16 Zielkontexten, zwölf harmlose
Kontrollen grün. Beide Fassungen0 JavaScriptfehler; alle Routen lokal abgefangen,
keine tatsächlichen Lizenz-, Modell-, Report-, Checkout- oder Kaufaufrufe. Screenshots
geprüft, enger unabhängiger Review ohne Blocker. Bestehende Hype-Node-Schritte einschließlich
181 API-,91 Liefer-,523 Workbook- und30 Webhookprüfungen ebenfalls lokal grün.

Bestehende Testsuite samt vorhandenen Pfadfiltern weitergenutzt, kein neuer Workflow oder
Zeitplan. Echte CI, regulären Merge, tatsächlichen Hauptseiten-Direct-Upload und öffentlichen
DE/EN-Quellenabgleich im zugehörigen PR frisch lesen; lokale Prüfungen sind kein Deployment.
Private Rohbelege außerhalb Git. CLAUDE-/Shared-Memory-Verweise auf diese kanonische Übergabe
erhalten, parallele Memory-Arbeit nicht überschrieben; Claude-Kenntnisnahme unbekannt.

Wirtschaftlicher Bezug: weniger irreführende Zugangsmeldungen und vermeidbare
Supportnacharbeit nach einer Lizenzprüfung. Finanzielle Wirkung nicht gemessen.
Nächste getrennte Gegenprobe: vollständig hängende Audit-Anfragen und manuelle Wiederaufnahme.

## Audit-Zugang: neuere Lizenzprüfung vor alten Antworten erhalten ·11.12.2026

Neuer Ertragslauf auf eigenem isoliertem `codex/ertrag-1112-nachmittag` vom frisch
abgeglichenen Main997b74bbf. PR3375/3377 und3376 sind erledigt; nicht erneut implementieren.
Der offene Video-Entwurf3378 mit ungeklärter FPS-Präferenz bleibt getrennt. Keine Adsaktion
aus diesem Entwicklungsauftrag.

Neuer Fehler in den eigenen Inlineclients von `ki-audit.html` und `en/ki-audit.html`:
Während die stille Prüfung eines gespeicherten alten Schlüssels wartet, bestätigt der Benutzer
einen neuen Schlüssel. Eine danach eintreffende alte Ablehnung sperrt den Zugang wieder;
eine alte gültige Antwort überschreibt den neuen Schlüssel im Speicher und bei der späteren
Reportanfrage. Auch alte Fehler-/Finally-Callbacks können den neueren Prüfzustand verändern.
Dies ist die Audit-App, nicht das separate Workbook und nicht der bereits korrigierte Studio-
oder Cockpitclient. Öffentlich am11.12.18:09UTC beide Appseiten HTTP200 gelesen; ihre
gesamten Inlineclients sind bytegleich mit den reproduzierten Main-Originalen.

Jeder nichtleere Prüfversuch erhält nun eine Nummer. Nur der jüngste Versuch darf Zustand,
Speicher, Fehlermeldung und Prüfknopf ändern; ältere then/catch/finally-Ergebnisse bleiben
ohne Wirkung. Leere Eingaben verwerfen eine laufende echte Prüfung nicht. Preise, Leistungen,
Schlüsselname, Speicherschema, Report-/Formularcode und übriges HTML bleiben bytegleich.
Keine neue Berechtigung, kein Ersatzschlüssel und keine Änderung an der serverseitigen
Lizenz-/Reportprüfung. Der bestehende HTTP-/valid-Antwortvertrag wurde nicht erweitert.

GEMESSEN146 neue Clientbedingungen in32 Fällen grün,0 Assertion-/Laufzeitfehler. Identische
Suite am Original:106 grün,40 echte Assertionfehler,0 Laufzeitfehler. Drei gezielte Mutanten
ohne then-, catch- beziehungsweise finally-Guard werden erkannt. Unabhängiger nativer
Offline-Chromiumlauf: DE/EN ×390/1440 ×vier Szenarien,16 Kontexte je Fassung; Korrektur160
Bedingungen grün, Original28 Assertionfehler, beide0 JavaScriptfehler. Alle Browseranfragen
lokal abgefangen, keine tatsächlichen Lizenz-, Report-, Modell-, Checkout- oder Kaufaufrufe.
Bestehende Hype-Prüfschritte einschließlich91 Kit-,181 API- und523 Workbookbedingungen
ebenfalls lokal grün. Enger unabhängiger Review ohne Blocker.

Die neue Suite ist im vorhandenen Hype-Testworkflow eingetragen; beide Audit-Appseiten lösen
diesen bestehenden Workflow nun ebenfalls aus. Kein neuer Workflow, Zeitplan oder Retry.
Lokale Gesamt-CI am committeten Stand versucht: `ci_simulation.sh` scheitert vor Teststart
an schreibgeschütztem HOME bei `mktemp`, keine grüne Gesamtsimulation. Echte GitHub-Prüfungen,
Übernahme und tatsächlichen Direct Upload im zugehörigen PR frisch lesen. Lokale Tests und
ein grüner PR-Deploy-Skip beweisen keine Bereitstellung. Nach Übernahme beide öffentlich
ausgelieferten Inlineclients gegen genau die geprüfte Fassung abgleichen.

Erster echter Hype-Pushlauf48845803065 am Headbe1857bc scheiterte im bestehenden
Webhooktest, während der PR-Lauf desselben Heads grün war. Ursache reproduziert: Die
Zukunftssignatur wird mit301 Sekunden Abstand erzeugt; während der asynchronen HMAC-Bildung
kann ein Sekundenwechsel sie in die korrekt erlaubten300 Sekunden bringen. Nur die Testuhr
der Ablehnungsmatrix ist jetzt über try/finally festgehalten; vier zusätzliche explizite
Grenzfälle erhalten beide300-Sekundengrenzen und weisen301 Sekunden ab. Normal sowie mit
gezielt eingefügtem Sekundentick30 Webhookprüfungen grün; Originaltest unter demselben Tick
reproduzierbar rot. Produktiver Webhook und seine Sicherheitsgrenze bytegleich. Kein blindes
Neustarten und keine Ausnahme für diesen echten roten Lauf; CI am korrigierten Head prüfen.

Wirtschaftlicher Bezug: Ein bereits bestätigter bezahlter Zugang wird durch eine ältere
Prüfung nicht wieder verworfen; mögliche vermiedene Sperren und Supportnacharbeit.
Finanzielle Wirkung nicht gemessen, tatsächliche Kundenbetroffenheit unbekannt. Keine echten
Zahlungen, Kundennachrichten, Social-Veröffentlichungen oder Preis-/Budget-/Konto-/Secretänderung.
Private Belege liegen außerhalb Git. `CLAUDE.md` und `SHARED-MEMORY.md` wegen ihrer parallelen
Memory-Arbeit nicht geändert; ihr bestehender Verweis auf diese kanonische Übergabe gilt weiter.
Claude-Kenntnisnahme unbekannt.

## KI-Helfer-Wächter: vorhandenen Antwortguard auf aktuellem Main fertigführen ·11.12.2026

Besitzer «ok weiter» bezieht sich auf den nach PR3377 genannten offenen Wächterentwurf3376. Eigener isolierter Branch codex/waechter-1112 vom frisch gelesenen Mainfc05b78a187493171ad9c7780604c9764ed49844. AGENTS, CLAUDE und Arbeitsteilung gegenüber dem bereits gelesenen Stand bytegleich; aktuelle Übergaben, alte Nachweise und tatsächliche offene Arbeiten geprüft. PR3375 und3377 sind übernommen. Hauptseitenlauf48780705995/job149968052969 hat den Kaufclient am11.12.12:19:45UTC tatsächlich bereitgestellt; öffentlich gelesene Angebots-/Appseiten und drei Assets bestätigen Version98dcb7b12ebf. Kein erneuter Kauf-/Navigationsfix.

Vorhandenen PR3376 mit dem aktuellen Main zusammengeführt. Wächterquelle, Testzusatz und Pre-deploy-Testverdrahtung bleiben bytegleich zur bereits geprüften Fassung14f3e6113c919c4a720c846760da6bb4a2de20cd. Zwei Dokumentkonflikte durch Erhalten beider bisherigen Abschnitte gelöst; dieser aktuelle Abschnitt ordnet historische Aussagen zu offenen PRs und altem Deployment ein. Im ECHT1-Pfad zählen nur HTTP200, ein JSON-Objekt, exakt boolesch ok=true und ein nichtleerer text-String. Fehlender/leerer/falscher Text, primitive oder defekte JSON und andere Statuswerte bleiben unbestätigt;429 nennt ausdrücklich Drosselung und erhält die Fehlerfortschreibung. Antwortinhalt gelangt nicht ins Protokoll. Kein Retry oder geänderter Meldetakt.

GEMESSEN114 Wächterbedingungen mit30 Zusatzfällen grün,0 Fehler/Laufzeitfehler. Darunter echte lokale CLI-Aufrufe mit synthetischen Antworten und Zustanddatei:429 führt3 nach4 statt Erholung, fehlender Text0 nach1; bestätigter Text erhält die bisherige Erholung. Netzwerk und Melder sind vollständig lokal abgefangen. Bisherige zwölf Bedingungen samt Harness erhalten.69 Workflow- und242 Härtungsbedingungen auf aktuellem Stand grün. Vorhandener Pre-deploy-Schritt führt die erweiterte Wächtersuite zusätzlich aus; kein neuer Workflow, Zeitplan oder Ablaufstart. Tatsächliche neue GitHub-Prüfungen und Merge am aktuellen PR-Head separat belegen; alte grüne Checks von14f3 sind kein Nachweis für diesen integrierten Commit.

Wichtige Grenze: ECHT0 und Prozess-Exit0 sind weiterhin kein Beleg für eine Modellantwort. Ein späterer ECHT0-Lauf kann bei sonst leerer Fehlerliste den bisherigen Fehlerzähler zurücksetzen und Erholung melden; der enge Fix macht keine allgemeine Zusage über beide Modi. Der geplante Tagesaufruf verwendet weiterhin echt=true. Letzter frisch gelesener tatsächlicher Tageslauf48629300425 vom10.12.19:32–19:44UTC, Wächterjob149448532662 erfolgreich mit ECHT1/Fehler keine auf alter Fassung; Gesamtfehler im Vorlagenartikel, Anbieterursache ohne Rohantwort unbekannt. Kein11.12.-Tageslauf in den jüngsten gelesenen Antworten. Das beweist weder geprüften Antworttext noch eine neue Ausführung dieser Korrektur.

Direkter Wächter-Dispatch trägt Telegramsecrets, schreibt den gemeinsamen Cache und setzt während der gesamten UTC-Stunde06 selbst echt=false auf ECHT1. Deshalb aus diesem Auftrag weder Handstart noch echte Demo-/Modell-/Nachrichtenaufrufe. Der nächste vorhandene Tages-/Wächterlauf muss am neuen tatsächlichen Checkout und konkreten Antwortfehler getrennt abgenommen werden; keinen schon laufenden autonomen Dienst oder echten Antwortnachweis behaupten. Für die fünf ausschließlich in automation/.github/Markdown liegenden Änderungen löst der Hauptseiten-Pushworkflow wegen seiner bestehenden paths-ignore keinen Websitebau aus. Die vorhandene tägliche Veröffentlichung bleibt unabhängig; keinen Ersatzbau starten.

Wirtschaftlicher Bezug: fehlende oder gedrosselte Antwort im vorhandenen Echtprüfpfad bleibt sichtbar und kann nicht als erfolgreiche Antwort beziehungsweise dortige Erholung durchgehen. Mögliche früher bemerkte Angebotsstörung und vermiedene Nacharbeit, finanzielle Wirkung nicht gemessen. Keine Preise, Budgets, Konten, DNS, Secrets, Paket-/Checkoutzuordnung oder Kundenkommunikation geändert. Echte CI, reguläre Übernahme und spätere tatsächliche Ausführung im PR3376 nachlesen. Claude-Kenntnisnahme unbekannt.

## KI-Helfer: Kaufwiederaufnahme auf aktuellem Hauptstand abschließen ·11.12.2026 mittags

Dieser Abschnitt ist der aktuelle Integrationsstand; die datierten Früh-/Altbelege unten bleiben erhalten. PR3375 ist bereits übernommen, Merge6f2ba1428a7cbffd8f88842e580366c41dc97390; tatsächlicher Hauptseitenbau48725375764/job149781487108 am11.12.06:07:23UTC bestätigt. PR3376 bleibt getrennter Entwurf. Den vorhandenen PR3377 auf eigenem isoliertem Branch codex/ertrag-1112-kaufweg vom aktuellen main57d9d7c038f1b16507d6dee66e005fce4843b6b3 fortgeführt. Gegenüber dem frühen PR-Stand kam auf main nur die Zahlungsnavigation samt Testzusatz und ein automatisches Auswahl-Ledger hinzu; keine Liefer-/Preiszuordnung neu behauptet.

Kaufkorrektur und bereits übernommene zeige-Zuordnung für zahlung gemeinsam erhalten. Bei Konflikten beide vollständigen Testzusätze vor einem einzigen Report/Exit zusammengesetzt; alte392 Bedingungen und beide Zusätze bytegleich. Produktions-JS entspricht der vorgeprüften PR3377-Fassung plus genau dem vorhandenen Zahlungsnamen, SHA25698dcb7b12ebf962955b7a939a4cd46e5587ca07267870bc478fe64e93c87a5bd. HTML, CSS, Preise, Stripe-Konfiguration und Backend gegenüber aktuellem main unverändert. Keine neue Frist-/Retryfunktion erfunden: der bestehende geprüfte15-Sekundenabschluss über Transport und JSON mit bewusster Wiederaufnahme wird fertig integriert; Demo und Tastaturfokus bleiben erhalten.

GEMESSEN528 Clientbedingungen in98 Fällen grün,0 Fehler/Laufzeitfehler/übersprungen. Unabhängige Gegenproben20 Kauf- und37 Navigationsbedingungen grün; vollständige Byte-Erhaltung separat geprüft. Frischer nativer Offline-Browser456 Bedingungen in28 Kontexten bei390/1440 grün,0 Assertion-/Laufzeitfehler; sämtliche Anfragen lokal abgefangen. Bestehenden Versionsgenerator ausschließlich in privater Baukopie ausgeführt und geprüft, erwartete Version98dcb7b12ebf. Öffentliches Angebot und App sowie ihre drei tatsächlich eingebundenen Assets vor Übernahme frisch HTTP200 gelesen; alte Versionc27d1449cbc3 bytegleich zum aktuellen main. Kein behaupteter heutiger Kundenabbruch oder echter Checkouttest.

Bestehender Hauptseitenworkflow liefert nach normalem main-Push; Projektanlage und drei Secret-Schritte laufen nur beim gesonderten Einrichtungseingang und bleiben beim normalen Push übersprungen. Kein zusätzlicher Workflowstart oder Zeitplan. Echte Prüfungen am neuen Head, regulären Merge, tatsächlich abgeschlossenen Direct Upload und öffentliche neue JS-Prüfsumme im bestehenden PR3377 belegen; lokale Tests oder PR-Upload-Skip beweisen keine Bereitstellung. Die sechs bisherigen GitHub-Prüfungen des alten Heads sind kein Prüfnachweis für diesen zusammengeführten Commit. Ein zusätzlicher externer foerder-radar-Bau hat bisher keinen Abschlussbeleg; keinen Erfolg oder eine neue Ausnahme dafür erfinden.

Wirtschaftlicher Bezug: Besucher können bestehende Kaufoptionen nach einer Konfigurationsstörung erneut laden, ohne ihre Demo zu verlieren; die enthaltene Zahlungsfunktion bleibt erreichbar. Finanzielle Wirkung nicht gemessen. Keine echte Kauf-/Modell-/geschützteDatei-/Kundenaktion, keine Preis-/Budget-/Konto-/DNS-/Secretänderung oder Social-Veröffentlichung. Private Quellen und lokale Nachweise bleiben außerhalb des Repositorys. Nächster Schritt nach bestätigter Bereitstellung: den getrennten offenen Wächterentwurf3376 anhand seiner eigenen Prüfungen und den vorhandenen Tageslauf anhand tatsächlicher Antwortbelege fortführen. Claude-Kenntnisnahme unbekannt.

## KI-Helfer: vorhandene Zahlungserinnerung erreichbar machen ·10.12.2026

Eigener isolierter codex/ertrag-1012-mittag vom frisch abgeglichenen main3dda5f39e. AGENTS, CLAUDE, Shared-Memory, aktuelle Übergaben und offene PRs gelesen; keine Überschneidung im geänderten Client. Vorhandene Inhaberänderungen3352/3357/3362/3366/3368/3370/3372 bleiben erhalten. PR3332 und ältere Profil-/Abo-/Verlaufs-/Checkoutkorrekturen sind abgeschlossen. Die Firmenwissensfunktion und Aufgabe Zahlungserinnerung waren bereits vorhanden; keine neue Integration oder Zahlungsfunktion gebaut.

Neuer enger Originalfehler: Backend, Reiter, Menüknopf und Texte kennen zahlung, die zentrale zeige(b)-Liste aber nur die sechs alten Aufgaben. Menüaufruf und Öffnen eines vorhandenen Zahlungseintrags aus dem Verlauf laden beziehungsweise wählen daher keinen sichtbaren Werkzeugbereich. Mailmenü und Zahlungstab aus einem schon geöffneten Werkzeug sind harmlose Kontrollen. Öffentliches App-HTML und tatsächlich eingebundene versionierte JS am10.12.12:06:28UTC frischHTTP200 gelesen; Original-JS SHA b5ab044df71fd92e4043aaba814ae2cfe56538e570821afb1545e5e13619c685 bytegleich mit reproduziertem Code. Keine tatsächliche Kundenbetroffenheit oder Einnahmenwirkung behauptet.

Genau die fehlende Aufgabenzuordnung in der vorhandenen Navigation ergänzt. Menü und lokaler/synchronisierter Verlauf öffnen wieder denselben Werkzeugbereich mit Zahlungstab. Eingabe, fertige Antwort, Quellenbezeichnung und Kopieren bleiben erhalten; Wiederöffnen erzeugt keinen neuen Entwurf. Backend, Preise, Rechte, Requeststeuerung, Klartext, Demo-Vorbefüllung, Firmenwissen, freiwilliger Verlauf, überarbeitete Einträge und bestehende Assetversionierung unverändert. Der vorhandene Versionsgenerator wurde in privater Baukopie ausgeführt und anschließend geprüft; die Quell-HTML-Dateien nicht von Hand versioniert.

GEMESSEN466 Clientbedingungen in81 Fällen grün,0 Laufzeitfehler/übersprungen. Bisherige392 Bedingungen und Harness nach Entfernen nur des neuen Blocks bytegleich erhalten. Identische erweiterte Suite am Original:454 grün,12 echte Assertionfehler,0 Laufzeitfehler/übersprungen. Die18 neuen Fälle prüfen alle sieben vorhandenen Menüaufgaben für Starter/Pro sowie gespeicherte und tatsächlich synthetisch erzeugte Zahlungserinnerungen. Unabhängiger Chromiumlauf112 Bedingungen in8 Kontexten (Starter/Pro×390/1440×lokal/synchronisiert) grün; Original in denselben8 Kontexten mit leerer Ansicht bei Zahlung, harmlose Mail-/Reiterkontrollen korrekt.16 lokale/Synczweige explizit anhand abgefangener Requests bestätigt. Mobile Original-/Kandidatbilder angesehen,0 seitlicher Überlauf/JS-Fehler/echte Netzaufrufe. Unabhängiger enger Review37 Bedingungen grün, dieselbe Probe am Original zwei echte Verhaltensfehler. Alle vorhandenen Hype-Prüfschritte einschließlich Webhook lokal grün. Tatsächliche CI, lokale Gesamt-CI-Grenze, Merge und bestätigte öffentliche Bereitstellung im zugehörigen PR lesen; vorhandene Hype-Clientsuite verwendet, keine zusätzliche Automation oder Frequenz.

Aktueller Betriebsbeleg: Tagesläufe07./08./09.12 nach3372 erfolgreich,05./06.12 mit den inzwischen behobenen Sparse-Checkoutfehlern. Neuester vorhandener Tageslauf48366657314, Head6881008743,09.12.17:51–18:02UTC; Wächterjob148527334081 um17:51:11–16UTC: ECHT:1 und Fehler:keine. Das belegt den angestoßenen Echtprüfpfad, keine erfolgreiche Antwort mit Text. Code im Demo-Prüfpfad bytegleich zum Lauf: fehlender/leerer/falscher Text und429 fälschlich grün, JSONnull/Liste werfen Laufzeitfehler; frische zehn lokale Fälle mit positiven Text-/502-Kontrollen bestätigen die Grenze. Die zwölf bisherigen Wächterskripttests prüfen diesen Pfad nicht. Kein10.12.-Tageslauf in der zuletzt vollständig gelesenen Zehnerliste; keine Behauptung, der Zeitplan sei deshalb abgeschaltet. Keine zusätzlichen Handstarts, Wiederholungen oder Änderung am Prüfer in diesem Lauf.

Wirtschaftlicher Bezug: eine im vorhandenen Abo enthaltene Funktion ist über ihre vorgesehenen Wege wieder bedienbar; mögliche vermiedene Abbrüche und Nacharbeit. Finanzielle Wirkung nicht gemessen. Keine echten Modell-/Kauf-/geschütztenDateiaufrufe oder Kundennachrichten, keine Preis-/Budget-/Konto-/DNS-/Secretänderung. Eigene aktive Checkout-/Lieferzuordnung offener Mailangebote und freigegebener Pilot mit tatsächlichem Kundenzugang bleiben Voraussetzungen; kein fremder Zahlungslink. Nächster konkreter Schritt: die fehlenden Antwort-/Drosselungsnachweise im bestehenden Wächter verbessern und vor einer Pilotabnahme tatsächliche Ausführung getrennt belegen. Finanzmonitor separat nur in bestehender privater Seite; keinerlei reale Finanz-/Kundendaten im Repository.

## KI-Helfer: Kaufbuttons nach Konfigurationsstörung wieder bedienen ·11.12.2026 früh

Eigener isolierter Branch codex/ertrag-1112-frueh vom aktuellen maincbe50eb2d5c931aad0c9007f035cb91c68578167. Regeln, aktuelle Übergaben, Inhaberstand und offene PRs gelesen. PR3375 enthält bereits den Navigationsfix für Zahlungserinnerungen, PR3376 den ECHT-Antwortguard des Wächters; beide bleiben unverändert Entwurf, je sechs echte Workflowchecks erfolgreich und zusätzlicher externer foerder-radar-Check weiter Building. Diese Funktionen werden hier nicht nochmals geändert. Seit3dda kamen auf main nur sieben automatische Datencommits hinzu; die betroffenen Verkaufsquellen sind bytegleich.

Neuer Originalbefund am vollständigen Verkaufsclient: der erste GET auf data/ki-helfer-stripe.json und sein JSON-Inhalt haben keine Frist. Im echten Offline-Chromium bleiben bei hängendem Abruf beide Paketanker nach120 Sekunden virtueller Zeit ohne href auf Lädt. HTTP-/JSON-/Netzfehler setzen stattdessen Bald verfügbar, genau wie eine tatsächlich leere Konfiguration. Original14 Browserkontexte bei390/1440,100 Bedingungen mit erfolgreicher und langsamer Antwort sowie leerer Zuordnung als Kontrollen bestätigt. Frischer öffentlicher Gegenbeleg11.12.00:09:18–19UTC: Angebotsseite und tatsächlich referenzierte JS HTTP200, Originalhashb5ab044df71fd92e4043aaba814ae2cfe56538e570821afb1545e5e13619c685 bytegleich; Preisabschnitt bytegleich. Keine Produktionsstörung oder Kundenbetroffenheit daraus behauptet.

Der vorhandene Kauflader erhält eine gewählte15-Sekundenfrist bis einschließlich Antwortinhalt, Abbruchsignal und einen eigenen endgültigen Abschlussguard je Versuch. Fehler zeigen Nicht geladen mit Status und nativer Wiederprüfschaltfläche. Eine bewusste Betätigung startet genau einen neuen Konfigurations-GET, keine erneute angebot()- oder Demo-Initialisierung und keinen automatischen Retry. Alte Erfolge, Ablehnungen und Timer verändern nach Fristende oder während neuer Prüfung weder Links noch Status oder Sperre. Gültige aktuelle Paketlinks werden unverändert übernommen; bestätigte fehlende/fremde Zuordnungen bleiben gesperrt, kein Ersatzlink oder Preiswechsel. Demo-Eingaben bleiben bestehen. Im ersten echten Kandidatencheck fand sich nativer Fokusverlust durch disabled; vor der Deaktivierung gemerkte Fokusabsicht wird jetzt am gültigen Abschluss nur bei BODY/Retry wiederhergestellt. Ein bewusst fokussiertes anderes Feld bleibt unberührt. HTML, CSS, Konfiguration, Backend und übriger Client bleiben unverändert.

GEMESSEN454 Clientbedingungen in80 Fällen grün,0 Laufzeitfehler und0 übersprungene Folgeprüfungen. Die bisherigen392 Bedingungen samt Harness sind nach Entfernen nur des neuen Kauf-Testblocks bytegleich. Identische finale Suite am unveränderten Original:407 grün,47 echte Assertionfehler,0 Laufzeitfehler/übersprungen. Fünf Mutanten erkannt: fehlender Fristabschluss, entfernter Parallelguard, zugelassene alte Abschlüsse, vergessener Retryfokus und Fokusdiebstahl. Unabhängige20-Fall-Funktionsgegenprobe grün; Original zwölf echte Assertionfehler,0 Laufzeitfehler. Nativer Browserabschluss456 Bedingungen in28 Kontexten bei390/1440 grün, keine Laufzeitfehler oder Überbreite; Demo-DOM und bewusster Fremdfokus erhalten. Abschlussreview und echte CI im zugehörigen PR nachlesen. Vorhandenen Versionsgenerator nur in privater Baukopie ausgeführt und geprüft; neuer JS-Verweis74b65726868d. Keine manuelle HTML-Versionierung oder zusätzliche Automation.

Betrieb frisch abgeglichen: Hauptseiten-Direct-Upload48673365190/job149604933451 am maincbe50eb2d bestätigt am10.12.23:34:46UTC Deployment complete,56 Dateien übertragen,7836 bereits vorhanden. Projektanlage und drei Secret-Schreibschritte übersprungen. Diese Bereitstellung enthält die offenen PRs nicht. Der tatsächlich ausgeführte Tageslauf48629300425 auf3dda endete am10.12.19:44:30UTC mit Fehler allein im Vorlagenartikeljob149448532194: Tests28 grün, zweimal ValueError kein JSON, Exit2, HTMLprüfung und Veröffentlichung übersprungen. Rohantwort nicht protokolliert, Anbieterursache unbekannt. Wächterjob149448532662 lief mit ECHT1/Fehler keine auf alter12-Test-Fassung; das bestätigt einen Versuch, keinen Antworttext und keine Übernahme vonPR3376. Nicht blind neu starten; der Artikelparser ist ein getrennter offener Prüfpunkt.

Wirtschaftlicher Bezug: bestehende Kaufbuttons werden nach unbestätigtem Abruf wieder prüfbar, ohne falsche Produktverfügbarkeit zu behaupten oder Demoeingaben durch Seitenneustart zu verlieren. Finanzielle Wirkung nicht gemessen. Alle Browser-/Testanfragen lokal abgefangen; keine echten Demo-/Modell-/Checkout-/Zahlungs-/Kundenaufrufe, Konto-/Secret-/Preis-/Budgetänderung oder Social-Veröffentlichung. Nächster konkreter Schritt: echte PR-Prüfungen und externen Bau klären; nach erfüllten Prüfungen übernehmen, automatischen Hauptseitenbau und tatsächlich ausgelieferte neue JS-Version samt Bedienung gegenprüfen. Ein gespeicherter Entwurf ist kein Deploy.

## KI-Helfer: Antwortnachweis im vorhandenen Demo-Wächter ·10.12.2026 abends

Eigener isolierter Branch codex/ertrag-1012-abend vom frisch abgeglichenen main3dda5f39e. Regeln, aktuelle Inhaberänderungen und offene PRs gelesen. Der separate Navigationsfix für Zahlungserinnerungen ist bereits in PR3375 geprüft; er wird hier nicht erneut implementiert. Dort bleiben sechs echte Workflowchecks erfolgreich, der zusätzliche externe Cloudflare-Check foerder-radar meldet um18:06UTC weiterhin Building ohne Abschluss oder Fehlerursache. Annotations leer, vorhandene Botkommentare betreffen nur die drei bekannten Workers-Ausnahmen. Kein Merge, Restart oder Kontoeingriff; vorhandenes verlinktes Cloudflare-Baulog benötigt bestätigten Lesezugang.

Der früher separat dokumentierte Wächterfehler ist am aktuellen Original erneut bestätigt: HTTP200 mit ok:true ohne brauchbaren Text wird als fehlerfrei behandelt;429 löst sogar eine falsche Erholungsmeldung aus. JSON null, Listen und andere Skalare werfen AttributeError, bevor der Fehlerstand aktualisiert wird. Der bestehende ECHT-Pfad bestätigt nun ausschließlich HTTP200 mit einem JSON-Objekt, ok exakt true und einem Textfeld als nichtleerer Zeichenkette nach strip.429 bleibt ausdrücklich gedrosselt und nicht geprüft. Der vorhandene Fehlerzähler und Meldetakt werden weiterverwendet; unbestätigte Antworten setzen den Zustand nicht zurück. Kein Antwortinhalt im Protokoll, keine Aussage über inhaltliche Richtigkeit eines Entwurfs.

GEMESSEN114 Offlinebedingungen grün,30 zusätzliche Fälle einschließlich vier echter main()-Aufrufe mit temporären Zustandsdateien. Identische erweiterte Suite am Original:74 grün,40 Assertionfehler und6 separat ausgewiesene Laufzeitfehler. Bisherige12 Bedingungen samt Harness und Schlusszeile nach Entfernen nur des neuen Blocks bytegleich erhalten. Drei private Mutanten erkannt: Leerraumguard entfernt, alle Antworten abgewiesen,429 wieder als fehlerfrei behandelt; jeweils Exit1 ohne Laufzeitfehler. Bestehende Workflow-Verknüpfung69 und Workflow-Härtung242 grün. Der erweiterte Wächtertest wird im vorhandenen Deploy-Check vor dem bisherigen Workflowtest ausgeführt; kein neuer Trigger, Zeitplan oder Handstart. Unabhängigen Abschlussreview, lokale Gesamt-CI-Grenze und tatsächliche CI/Übernahme im zugehörigen PR nachlesen.

Wirtschaftlicher Bezug: verhindert eine falsche Erfolgsbestätigung für den Demo-Einstieg vorhandener Abos und macht einen unbestätigten Prüfstand im bestehenden Betrieb sichtbar. Finanzielle Wirkung nicht gemessen. Ausschließlich erfundene Antworten, verweigerter Netztransport und abgefangene Meldungen in den Tests; keine echten Demo-/Modell-/Zahlungs-/Kundenaufrufe, keine Social-Veröffentlichung, Konto-/Secret-/Preis-/Budgetänderung oder zusätzliche Automation. Die Firmenwissensfunktion und frühere Profil-/Clientfixes bleiben erhalten. Nächster konkreter Schritt: nach erfüllten echten Prüfungen übernehmen und den nächsten bereits vorgesehenen Tageslauf am tatsächlich verwendeten Commit und Antwortstatus prüfen. Ein erfolgreicher Offline-Test ist kein produktiver Modellnachweis.

## KI-Helfer: aktuelles Firmenwissen nach Abo-Prüfung erhalten ·04.12.2026 mittags

Eigener isolierter codex/ertrag-0412-mittag vom frisch abgeglichenen main5f17b48d5. Regeln, aktuelle Übergaben, Inhaberänderungen3327–3330 und offene PRs gelesen; keine Überschneidung im geänderten Code. PR3306/3307/3310/3312/3325/3326 bleiben abgeschlossen. Neuer Auslöser liegt in der vorgelagerten Abo-Prüfung, nicht erneut im Modell- oder Clientwartepfad.

Original mit echten Profil-/Entwurfshandlern und vollständig lokalen Stripe-/KV-/Modellantworten nachgestellt: bei abgelaufenem stündlichem Statuscache wartet der Handler auf Stripe. Währenddessen bestätigen echte POSTs neues Firmenwissen, Textbausteine und eine geänderte Verlaufseinwilligung. Die alte Statusprüfung schreibt anschließend ihr altes ganzes Konto zurück oder verwendet bei Stripefehlern die alte Fassung weiter. Dadurch gehen bestätigte Einrichtung und Nutzungsstand verloren; ein altes niedrigeres Kontingent kann vor dem Modell geprüft werden. Tatsächliche Kundenbetroffenheit oder finanzielle Wirkung nicht gemessen.

Die gemeinsame Abo-Prüfung liest nach der Stripewartezeit das aktuelle Konto und die Zugangszuordnung neu. Bei unveränderter Identität übernimmt sie nur Status, bekannten Plan und Statusmesszeit in diese Fassung. Gelöschte Konten und inzwischen geänderte Schlüssel-/Kunden-/Abozuordnungen erhalten401 ohne Rückschreiben oder Modellaufruf. Beide Aufrufer übernehmen ausdrücklich das zurückgegebene Konto. Auch bei401/500/Netzfehlern von Stripe wird frisches Firmenwissen und aktuelles Kontingent verwendet; bestehender stündlicher Cache,24-Stunden-Fehlerfallback, Kündigungsprüfung und Paketgrenzen bleiben erhalten. KV bietet weiterhin keine atomare Sperre zwischen Nachlesen und Schreiben; keine allgemeine Konkurrenzgarantie.

GEMESSEN272 Bedingungen in29 zusätzlichen Abo-Wartefällen grün,0 Laufzeitfehler. Identische Suite am gepinnten Original:190 grün,82 echte Assertionfehler,0 Laufzeitfehler. Die bestehenden59 Modellwartebedingungen einschließlich Harness und Abschluss sind nach Entfernen nur des neuen Blocks bytegleich und ebenfalls grün. Helfer126 und Client383/61 Fälle grün. Unabhängige Handlerprobe243 Bedingungen/24 Fälle grün; unabhängiger Abschlussreview39 Bedingungen grün, dessen Originalgegenprobe sieben echte Assertionfehler bei harmloser Cachekontrolle. Weitere vorhandene Hype-Prüfschritte, tatsächliche CI, lokale Gesamt-CI-Grenze und bestätigtes Deployment im zugehörigen PR lesen. Erweiterung im bereits ausgeführten Firmenwissentest; keine neue Automation oder Frequenz. Keine neuen Browser-/Designänderungen erforderlich: nur gemeinsame Backendlogik und ihre zwei Aufrufer geändert.

Betriebsabgleich: aktuell kein eigener Wächtercron; PR3327 ruft ihn mit echt:true aus dem täglichen Tages-Update auf,3328/3329 ordnen bestehende Deploy-/Büroabläufe. Frisch gelesener tatsächlicher Wächter-Handlauf47287350762/job144887139398 am04.12.07:12:37–47UTC, Headbc5b0d350: Erfolg mit ECHT:0. Das beweist keinen Modellantworttext. Letzter tatsächlicher Tageslauf47271627266 am04.12.05:08–05:19UTC lief auf älterem Head5905593 ohne KI-Helferjob; die neue Verkettung ist noch nicht ausgeführt belegt. Nächster bestehender Plantermin05.12.04:15UTC kann verspätet starten. Keine Automationen neu gestartet oder geändert. Separater Prüfbedarf bleibt: der bestehende Wächter behandelt auch fehlenden/leeren Antworttext und429 als fehlerfrei; synthetisch bestätigt, in diesem Lauf nicht geändert.

Wirtschaftlicher Bezug: schützt bestätigte Firmenangaben und Einrichtung vor Rücksetzung und berücksichtigt aktuelles Kontingent vor einer Generierung; mögliche vermiedene Nacharbeit und unnötiger Verbrauch, finanzielle Wirkung nicht gemessen. Eigene aktive Produkt-/Preis-/Checkout-/Lieferzuordnung offener Mailangebote und ein freigegebener Pilot mit nachgewiesenem Konto-/Modellzugang bleiben offene Voraussetzungen. Keine echten Anbieter-/Kauf-/Modell-/geschütztenDateiaufrufe, Kundennachrichten, Social-Veröffentlichung oder Konto-/DNS-/Secret-/Preis-/Budgetänderung. Nächster konkreter Schritt: den nächsten vorhandenen Tageslauf anhand tatsächlicher Jobs und Antwortbelege prüfen; vor einer Pilotabnahme fehlende Antwort-/Drosselungsnachweise im bestehenden Wächter verbessern.

## KI-Helfer: gespeicherte Überarbeitungen sichtbar öffnen ·04.12.2026 früh

Eigener isolierter codex/ertrag-0412-frueh vom frisch abgeglichenen mainc401b82d5. Regeln, aktuelle Übergaben und offene PRs gelesen; keine Überschneidung. PR3325 bleibt abgeschlossen, keine erneute Requestschutz-/Firmenwissenfunktion. Aktuelle öffentliche App und ihre tatsächlich eingebundenen versionierten Dateien frisch HTTP200 gelesen; Original-JS2b1b49f12618e9ebe8767f9bf7ecbdd10d2005975b520702e59f0a51887acfc6 bytegleich mit HEAD. Die 13 bestehenden Verkaufs-/Kitlieferquellen sind gegenüber60a297e7 blobgleich; eigene Notfall-/Audit-/Paketwerte weiter leer. Keine alten erledigten Tests blind wiederholt, kein neuer Stripe-Kontozugriff behauptet.

Original im echten App-DOM mit künstlichen Angaben nachgestellt: ein gespeicherter Eintrag a:ueberarbeiten lädt zwar Eingabe, Antwort und Quellenzeile, aber zeige(e.a) findet dafür keinen vorhandenen Bereich und verbirgt alle Abschnitte. Vier normale Mailkontrollen öffnen korrekt; vier Überarbeitungsfälle bei390/1440 und lokalem/synchronisiertem Verlauf bleiben unsichtbar. Unabhängige Gegenprobe bestätigt dieselbe Folge und dass die echte Backendbereinigung solche Einträge ausdrücklich akzeptiert. Keine Datenlöschung oder echte Kundenbetroffenheit behauptet.

Der bestehende Verlaufsabruf ordnet Überarbeitungen nun der vorhandenen Werkzeugansicht zu. Die tatsächlich gespeicherte Aufgabenzuordnung «Überarbeitet», Antwort, Eingabe und vorhandene Hauptaufgabenauswahl bleiben erhalten; kein erfundener Überarbeitungstab und keine falsche Normaltask-Zuordnung. Kopieren und bewusste weitere Überarbeitung bleiben verfügbar. Normale Verlaufseinträge, Paketberechtigungen, freiwillige Synchronisierung/«Gut, merken», Textbausteine, Stilbeispiele und gemeinsamer Requestschutz bleiben erhalten. Backend, Datenformat, Checkout, Preise, HTML/CSS, Assetversionierung und Automationsfrequenzen unverändert.

GEMESSEN383 Bedingungen in61 Fällen grün,0 Fehler/Laufzeitfehler/übersprungen. Gesamter bisheriger Testtext samt Harness und54 Fällen/346 Bedingungen bytegleich erhalten. Identische Suite am unveränderten Original:374 grün,9 echte Assertionfehler,0 Laufzeitfehler/übersprungen.16 Browserabrufe in8 Kontexten grün (lokal/synchronisiert, Starter/Pro,390/1440), jeweils tatsächlich erzeugte Mail/Überarbeitung geöffnet; Kopieren, erneute Überarbeitung und Syncloben ohne echte API geprüft. Vorhandener unveränderter Zwei-Geräte-Test56 Bedingungen grün, sämtliche bestehenden Hype-Prüfschritte lokal grün einschließlich Helfer126/Firmenwissen59. Unabhängiger Abschlussreview ohne Blocker. Tatsächliche CI, lokale Gesamt-CI-Grenze und bestätigte Bereitstellung im zugehörigen PR lesen. Die vorhandene Hype-Clientsuite wird bei diesen JS-/Testpfaden bereits ausgeführt; kein neuer Workflow. Vorhandener Zwei-Geräte-Verlaufstest wird ebenfalls verwendet, nur mit lokalen statischen Quellen und simulierten API-Antworten.

Nutzen: vorhandene überarbeitete Entwürfe sind wieder zugänglich, vermeidet mögliche erneute Generierung oder manuelle Nacharbeit. Finanzielle Wirkung nicht gemessen. Alle Browser-/Backendproben mit synthetischen Daten; keine Kunden-/Socialnachrichten, echten Modelle/Käufe, geschützten Inhalte oder Konto-/Secret-/Preis-/Budgetänderungen. Fehlender Beleg eigener aktiver Produkt-/Checkout-/Lieferzuordnungen bleibt getrennte Voraussetzung; verfügbare Tools oder Quellcode beweisen keinen produktiven Kundenbetrieb.

## KI-Helfer: Entwürfe und Überarbeitungen gemeinsam steuern ·04.12.2026

Eigener isolierter codex/ertrag-0412 vom frisch abgeglichenen maine54fbdf70. Regeln, aktuelle Übergaben und offene PRs gelesen; keine Überschneidung. Frühere Profil-/Werkzeug-/Wiederherstellungsfixes bleiben abgeschlossen. Die inzwischen vorhandenen Inhaberfunktionen Textbausteine, freiwilliger Verlauf auf allen Geräten, «Gut, merken», Stilbeispiele und anonyme Zähler werden weiterverwendet, nicht als neue Integration ausgegeben. Öffentliche App und ihre tatsächlich eingebundenen versionierten Assets frisch HTTP200 gelesen; Original-JS4cfe3c15c0be728423e3c745ebfbacddf446aa02b36bd7606145ed5794ee21fe bytegleich mit HEAD.

Original im echten App-DOM bei390/1440 mit künstlichen Antworten nachgestellt: nach einem fertigen Mailentwurf bleibt «Kürzer» während der nächsten normalen Anfrage bedienbar und sendet parallel text:'Einen Moment …' als Überarbeitung. Harmlose Kontrolle verwendet korrekt den fertigen Entwurf. Unabhängige18 Bedingungen mit echter Backendroute und abgefangenem Modell belegen: Wartetext wird angenommen, erreicht einen Modellaufruf und zählt im synthetischen Konto eine Kontingenteinheit plus anonymen Überarbeitungszähler; Kontrolltext «kurz» wird vorher abgelehnt. Keine echten Modellkosten oder Kundenbetroffenheit damit gemessen.

Die vorhandene Werkzeuginstanz verwendet einen gemeinsamen Anfragepfad für normale Entwürfe und Überarbeitungen. Ein laufender Auftrag sperrt beide Wege einschließlich direkter Ereigniszustellung, Menü-/Tabwechsel und zwischenzeitlicher Profilantwort. Überarbeitung verwendet den gespeicherten gültigen Ergebnistext statt DOM-Wartetext; Erfolg erhält die Ergebniszuordnung «Überarbeitet» und genau eine Übernahme in Verlauf/Nutzung. Bei Überarbeitungsfehler bleibt der ursprüngliche Entwurf samt Quelle für bewusste Wiederholung erhalten. Bei normalem Fehler werden auch nach zwischenzeitlichem Verlaufsabruf sichtbare Ausgabe und interner Ergebnisstand gemeinsam geleert; der Verlauf selbst bleibt erhalten. Vorhandene Bearbeitungsarten und Berechtigungen bleiben erhalten, kein automatischer Retry und keine neue Clientfrist.

GEMESSEN 346 Clientbedingungen in 54 Fällen grün, 0 Fehler, 0 Laufzeitfehler und 0 übersprungen. Die bisherigen 36 Fälle/254 Bedingungen sind bytegleich erhalten; der Harness wurde gezielt um reale Nachbearbeitungsknoten erweitert. Identische finale Suite am unveränderten Original: 301 grün, 45 echte Assertionfehler, 0 Laufzeitfehler/übersprungen.30 Chromiumfälle bei390/1440 grün einschließlich beider Überschneidungsrichtungen, direkter Ereignisse, sämtlicher Bearbeitungsarten, Profilantwort und HTTP-/Netz-/JSON-Fehler nach zwischenzeitlichem Verlaufsabruf. Vorhandener unveränderter Zwei-Geräte-Test für Verlauf/«Gut, merken»:56 Bedingungen grün; nur Testumgebung an vorhandenes Playwright/Systemchromium angepasst, kein Server oder fremdes Netz. Sämtliche Hype-Prüfschritte lokal grün: Engine84, Lieferung91, Ratgeber294, Audit523, Cockpit179, Studio248, Helfer126, Firmenwissen59, API181 und HTML-Sanity. Unabhängiger Abschlussreview ohne Blocker; zusätzliche private Cache-Gegenprobe grün. Tatsächliche CI, lokale Gesamt-CI-Grenze und bestätigte Bereitstellung im zugehörigen PR lesen. Bestehender Hype-Workflow führt die vorhandene Clientsuite bereits bei diesen JS-/Testpfaden aus; keine neue Automation oder Frequenz. Der vorhandene Test für Verlauf/«Gut, merken» mit zwei simulierten Geräten wird zusätzlich verwendet; nur lokale statische Dateien und simulierte API-Antworten, fremdes Netz gesperrt.

Nutzen: vermeidet unnötigen Modell- und Kontingentverbrauch für Wartetext sowie konkurrierende Ergebnisse und mögliche Nacharbeit. Finanzielle Wirkung nicht gemessen. Schutz je geladener Werkzeuginstanz, keine Mehrtab-/Browser- oder atomare KV-Garantie. Vorhandene Firmenwissen-/Stil-/Einwilligungslogik, Backend, Checkoutzuordnung, Preise, Design und Assetversionierung bleiben erhalten. Keine Kunden-/Socialnachrichten, echten Käufe, geschützten Inhalte oder Anbieter-/Konto-/Secret-/Budgetänderungen.

Priorität-1-Abgleich:13 relevante Verkaufs-/Kitlieferquellen gegenüber23d2e376 blobgleich; keine alten erledigten Prüfungen blind wiederholt. Eigene Notfall-/Audit-/Paketwerte weiter leer und keine passende eigene DE-/EN-Katalogzuordnung. Letzter Stripe-Kontolistenabruf vom03.12. ohne auswertbare Liste; mangels neuem Zugriffsbeleg in diesem Lauf keine Anmeldeschleife wiederholt und keine generell fehlende Verbindung behauptet. Eigene aktive Produkt-/Preis-/Checkout-/Lieferzuordnung sowie genau ein freigegebener Pilotbetrieb mit tatsächlich belegtem Konto-/Modellzugang bleiben Voraussetzungen. Bestehende Inhaberfreigaben für die separaten Automationen gelten nur dort; keine neuen Publisher oder Handstarts aus diesem Lauf.

## KI-Helfer: Wiederherstellung vor überholtem Zugangsschlüssel schützen ·03.12.2026 abends

Eigener isolierter codex/verkaufsweg-0312-abend vom frisch abgeglichenen main1626a92a. Regeln, aktuelle Übergaben und offene PRs gelesen; kein überlappender Auftrag. Werkzeugfix PR3310 und Profilfixes PR3306/3307 bleiben abgeschlossen. Anderer Kaufzugangsweg: bestehende Wiederherstellung mit Rechnungsnummer. Keine neue Firmenwissen-/Postfachfunktion oder Kontoverbindung. Öffentliche Zugangsseite und ihre tatsächlich eingebundenen versionierten JS/CSS-Dateien frisch HTTP200 gelesen; Original-JS f80ef847484fa3171de64582d381c3a5e61da91431ac8df14e0f3e3bced16639 bytegleich mit HEAD.

Original im echten öffentlichen DOM mit nativen Klicks/Enter nachgestellt: zwei Wiederherstellungsanfragen bleiben gleichzeitig möglich. Die unveränderte echte Backendroute rotiert mit lokalen Stripe-/KV-Antworten vollständig nacheinander alt→A→B. Bei verzögerter Antwortlieferung B→A überschreibt der Client anschließend gültigen Schlüssel B mit bereits ungültigem A in Speicher und Weiterlink und meldet Erfolg. Normale Einzelanfrage und Fehlerantwort sind harmlose Kontrollen. Unabhängige Backendprobe16 Bedingungen bestätigt dieselbe Folge ohne KV-Rennannahme; acht Originalbrowserfälle bei390/1440, null JS-Fehler. Keine echte Käuferbetroffenheit gemessen.

Der vorhandene Submitablauf schützt nun gegen parallele lokale Wiederherstellungen, einschließlich direkter Submitzustellung. Bedienbarer neuer Versuch erst nach terminaler Antwort; Eingaben bleiben editierbar. Die alte Weiter-Ausgabe wird bei Beginn und Fehler verborgen. Bereits gespeicherter Schlüssel wird nicht vorzeitig gelöscht. Backendrotation, Rechnungssuche, Versuchsgrenze, Preise, Start-/Arbeitsplatzlogik, Inhaberdesign und automatische Assetversionierung bleiben erhalten; keine automatischen Wiederholungen oder neue Frist.

GEMESSEN 254 Clientbedingungen in 36 Fällen grün, 0 Fehler, 0 Laufzeitfehler und 0 übersprungen; gesamte bisherige Suite mit 26 Fällen/198 Bedingungen einschließlich Testharness und Abschlusszeilen bytegleich erhalten. Identische Suite am unveränderten Original: 230 grün, 24 echte Assertionfehler, 0 Laufzeitfehler und 0 übersprungen. Sechzehn Browserfälle mit aktuellem öffentlichem HTML/CSS bei 390/1440 Pixeln grün, null JS-Fehler und echte API-Aufrufe; native Klicks, Enter, direkter Submit, neue Eingaben, verborgenes altes Weiterziel und manuelle Erholung nach HTTP-/Netz-/JSON-Fehlern geprüft. Alle bestehenden Hype-Prüfschritte lokal grün: Engine84, Lieferung91, Ratgeber294, Audit523, Cockpit179, Studio248, Helfer52, Firmenwissen59, API181 und HTML-Sanity. Unabhängiger Abschlussreview ohne Blocker. Tatsächliche CI, lokale Gesamt-CI-Grenze und bestätigte Bereitstellung im zugehörigen PR lesen. Bestehender Hype-Workflow führt die vorhandene Clientsuite bei diesen JS-/Testpfaden bereits aus; keine neue Automation oder Frequenzänderung.

Nutzen: verhindert vermeidbaren Zugangsverlust nach erfolgreicher Wiederherstellung sowie mögliche Abbrüche/Supportarbeit. Finanzielle Wirkung nicht gemessen. Schutz je geladener Formularinstanz, keine Mehrtab-/Browser- oder atomare KV-Garantie. Nie abgeschlossene Anfrage bleibt ohne vorhandene Clientfrist wartend. Alle Quellen-/Browser-/Handlerproben mit künstlichen Eingaben und abgefangenen Antworten, keine echten Kunden-/Anbieter-/Kauf-/geschützten Downloadaufrufe.

Priorität-1-Vorprüfung der bestehenden Shop-/Kitlieferwege ohne neuen belegbaren Befund; vorhandene synthetische Lieferung91 und Shop-/DE-/EN-Clientkontrollen grün. Eigene Notfall-/Audit-/Paketzuordnung weiter nicht bestätigt. Aktueller Stripe-Kontolistenabruf lieferte nur einen Authentifizierungshinweis; ausdrücklich angeforderte Wiederholung vom Benutzer unterbrochen, keine auswertbare Kontoliste und keine weiteren Versuche. Daraus keine generell fehlende Verbindung ableiten. Eigene aktive Produkt-/Preis-/Checkout-/Lieferzuordnung sowie genau ein freigegebener Pilotbetrieb mit tatsächlich belegtem Konto-/Modellzugang bleiben konkrete Voraussetzungen.

## KI-Helfer: Werkzeuglauf trotz Wechsel eindeutig zuordnen ·03.12.2026

Eigener isolierter codex/helfer-werkzeuglauf-0312 vom frisch abgeglichenen main4f3b049534. Regeln, Übergaben und offene PRs geprüft, keine Überschneidung. Profilkorrekturen PR3306/3307 sowie Inhaberdesign PR3308 und automatische Assetversionierung PR3309 bleiben erhalten. Kein neues Projekt, keine neue Firmenwissen-/Postfachintegration. Öffentlich tatsächlich eingebundener versionierter Client frisch gelesen: HTTP200, f93a64538c440540b7f212b9c83cbc0531a6738197215a0e788de1031b32d95d, bytegleich mit dem nachgestellten Original.

Original mit künstlichen Eingaben im echten App-DOM nachgestellt: Mailentwurf starten, während Antwort zu Offerte wechseln. Der POST sendet mail, der spätere Verlauf ordnet ihn falsch offerte zu. Tab- und Menüwechsel entsperren außerdem den wartenden Knopf; ein zweiter Klick sendet eine weitere Anfrage. Bei umgekehrter Antwortfolge überschreibt die alte Mailantwort neuere Ausgabe und Nutzungsanzeige. Normale Antwort ohne Wechsel und Fehlerantwort sind harmlose Kontrollen. Keine echte Kundenbetroffenheit oder bezahlte Modellanfrage damit gemessen.

Die vorhandene Werkzeuginstanz hält nun ihren laufenden Zustand auch bei setze/erlauben, Werkzeugwechsel und zwischenzeitlicher Profilantwort. Aufgabe und Text werden beim Start festgehalten; der Verlauf erhält die tatsächlich gesendete Aufgabe. Die sichtbare Ergebniszuordnung nennt diese Aufgabe auch bei aktueller anderer Werkzeugauswahl und beim Verlaufabruf. Gemeinsame Ergebnisanzeige für Antwort und Verlauf, Kopieren enthält nur den Entwurftext. Beginn und Fehler blenden Kopieren und Ergebniszuordnung aus. Nach Abschluss gilt die Berechtigung der aktuellen Auswahl; Starter-/Pro-Sperren bleiben erhalten. Werkzeugwechsel und Profileingabe bleiben möglich, kein automatischer Retry oder Autosave.

GEMESSEN 198 Clientbedingungen in 26 Fällen grün, 0 Fehler, 0 Laufzeitfehler und 0 übersprungen; bisherige 16 Fälle mit 154 Bedingungen bytegleich erhalten. Identische Suite am gepinnten Original: 169 grün, 27 echte Assertionfehler, 0 Laufzeitfehler; zwei abhängige Abschlussbedingungen nach verletzter Ein-Anfrage-Voraussetzung ausdrücklich übersprungen, nicht als grün gezählt. Zwölf Chromiumfälle mit aktuellem CSS bei 390/1440 Pixeln grün, einschließlich Aufgabenwechsel, direktem Klickereignis, Profilbestätigung, Verlauf, reiner Textkopie, Starter-/Pro-Rechten und Fehlern mit manueller Wiederaufnahme. Bestehende Hype-Prüfschritte lokal vollständig grün: Engine84, Lieferung91, Ratgeber294, Audit523, Cockpit179, Studio248, Helfer52, Firmenwissen59, API181 und HTML-Sanity. Unabhängiger Abschlussreview ohne Blocker. Tatsächliche CI, lokale Gesamt-CI-Grenze und bestätigte Bereitstellung im zugehörigen PR lesen. Die vorhandene Hype-Clientsuite ist bereits für diesen Pfad verdrahtet. Der unveränderte Assetgenerator wurde an privaten Baukopien ausgeführt und geprüft: sechs HTML-Seiten und 13 Verweise erhalten richtige Quellhashversionen; außer Versionswerten sind diese Kopien bytegleich. Generator, Buildaufruf, CSS und Angebots-/App-HTML unverändert.

Nutzen: verhindert durch Werkzeugwechsel ausgelöste Doppelanfragen und falsche Entwurfszuordnung, vermeidet mögliche Modellkosten und Nacharbeit; finanzielle Wirkung nicht gemessen. Schutz gilt je geladener Werkzeuginstanz, keine Sperre zwischen Tabs/Browsern oder atomare KV-Garantie. Vorhandene fehlende Clientfrist bleibt unverändert. Keine echten Modell-/Kauf-/Kundenaufrufe, Preise, Budgets, Kontoeinstellungen, Secrets oder Automationsfrequenzen geändert.

Priorität-1-Abgleich: Die acht bekannten Quellpfade einschließlich geschützter Lieferung sind seit PR3307 blobgleich; eigene Notfall-/Audit-/Paket-Checkoutwerte weiter leer und keine passende DE-/EN-Katalogzuordnung. Aktueller lesender Stripe-Kontextabruf ohne auswertbare Quittung, weil die Exec-Laufzeit während des Abrufs ersetzt wurde. Daraus weder Zugriff noch fehlende Verbindung ableiten; nicht ohne neuen Beleg wiederholt. Eigene aktive Produkt-/Preis-/Checkout-/Lieferzuordnung bleibt Voraussetzung. Nächster Schritt bleibt ein Pilot mit freigegebenem Firmenwissen und tatsächlich belegtem Konto-/Modellzugang.

## KI-Helfer: weitere Profileingaben während Speichern erhalten ·03.12.2026

Eigener isolierter codex/helfer-profil-speichern-0312 vom frisch abgeglichenen maind8c49f690. Regeln, Übergaben und offene PRs gelesen; keine Überschneidung. PR3306 bleibt abgeschlossen: Sie schützte gegen Entwurfsantworten. Dieser Lauf behandelt den anderen, dort ausdrücklich nicht gelösten Auslöser einer Profil-Speicherantwort. Firmenwissen und Vorlagen sind vorhanden, keine neue Integration. Öffentlich frisch gelesene JS ist bytegleich mit dem reproduzierten aktuellen Original e2111b7078660b5e75d99759c1c248420bdf33c6c9e5e57950d9679961258c6e.

Original im echten App-DOM mit künstlichen Angaben bestätigt: Speichern A, während ausstehender Antwort fünf Felder auf B ändern, Antwort A setzt sie zurück und meldet Gespeichert. Zwei bedienbare Speicherungen A/B erlauben außerdem, dass die alte Antwort A nach B wieder die alte Formularfassung einsetzt. Normales Speichern, Fehlerantwort und bewusstes erneutes Speichern sind harmlose Gegenkontrollen. Keine tatsächliche Kundenbetroffenheit oder produktive Konto-/Modellanbindung damit belegt.

Der bestehende Submitablauf sperrt nun den Speichernknopf und verhindert einen zweiten lokalen Profil-POST bis zum Abschluss. Die Felder bleiben editierbar. Ein Snapshot der tatsächlich gesendeten Werte wird mit den aktuellen Formularwerten verglichen, einschließlich programmatischer Vorlagen-/Sprachänderungen ohne Eingabeereignis. Bei neuerer Eingabe aktualisiert sich der Kontostand, die Eingabe bleibt erhalten und die Meldung unterscheidet gespeicherte gesendete Fassung von noch ungespeicherten neueren Angaben. Bewusstes erneutes Speichern bleibt erforderlich. Unveränderte Eingabe übernimmt wie bisher die bestätigte bereinigte Serverfassung und Platzhalterwarnung. Erfolg sowie HTTP-/Netz-/JSON-Fehler geben die manuelle Bedienung frei; kein Autosave oder automatischer Retry.

GEMESSEN 154 Clientbedingungen in 16 Fällen grün, 0 Laufzeitfehler und 0 übersprungen; bisherige sieben Fälle mit 68 Bedingungen bytegleich erhalten. Dieselbe Suite am gepinnten Original: 133 grün, 18 echte Assertionfehler, 0 Laufzeitfehler; drei ausdrücklich begründete Folgeprüfungen übersprungen, weil die Voraussetzung genau einer Anfrage bereits durch mehrere Original-POSTs verletzt war. Diese drei zählen nicht als grün. Sieben Chromiumfälle je Fassung: korrigiert ohne Eingabeverlust/Doppel-POST, Original mit beiden Verlustabläufen. Bestand Helfer52, Firmenwissen59, Engine84, Lieferung91, Ratgeber294, Audit523, Cockpit179, Studio248 und API181 sowie HTML-Sanity lokal grün. Enger unabhängiger Review ohne Blocker. Tatsächliche CI, lokale Gesamt-CI-Grenze und bestätigte Bereitstellung im zugehörigen PR lesen. Der bestehende Hype-Workflow führt die erweiterte vorhandene Clientsuite bereits bei diesen JS-/Testpfaden aus; keine neue Automation oder Frequenzänderung.

Notwendige CI-Folgekorrektur: Hype-Push und beide Voice-Ausführungen wurden nach fünf Minuten, Pre-deploy nach acht Minuten im ungefilterten Git-Fetch abgebrochen; die anschließenden Tests waren übersprungen, keine Assertion fehlgeschlagen. Nur der erste PR-Hype lief vollständig erfolgreich. Für Hype/Voice übernimmt der bestehende Checkout nun die in Quality3303 bewährten Non-Cone-Regeln: alles behalten außer mp4/mp3/wav/stl/glb. Vollständige GitHub-Baummetadaten und echte Git-Regelprüfung bestätigen 12248 ausgewählte von13935 Dateien; 38 konkrete Workflow-/Code-Eingaben und alle1041 Markdownpfade erhalten, ebenso sämtliche Python-/JSON-/Testdateien. Positive/negative Kontrollen und zu enge/zu weite Gegenmuster geprüft. Pre-deploy erhält ausschließlich filter:blob:none für den Initial-Fetch; sein vollständiger Checkout einschließlich Medien bleibt wegen der Dateiexistenzprüfung erhalten. Sämtliche Testbefehle, Trigger und Zeitlimits semantisch unverändert. Keine Laufzeit-/Übertragungsersparnis aus den Regeln ableiten; tatsächliche neue Ausführungen am finalen Commit im PR lesen. Gesamt-CI-Simulation bleibt vor Tests an schreibgeschütztem /home/agent blockiert.

Grenzen: Eine nie abgeschlossene Anfrage bleibt ohne vorhandene API-Frist wartend. Keine Sperre zwischen Tabs/Browsern oder atomare KV-Garantie; Backend und Datenmodell unverändert. Nutzen: weniger verlorene Profileinrichtung und irreführende Speicherbestätigungen; finanzielle Wirkung nicht gemessen. Keine echten Modell-, Kauf- oder Kundenaufrufe. Nächster Schritt bleibt die Abnahme genau eines Piloten mit freigegebenem Firmenwissen und tatsächlich belegtem Konto-/Modellzugang.

Verkaufsabgleich: Die drei eigenen Konfigwerte Notfall/Audit/Sichtbarkeitspaket bleiben leer, beide Shopkataloge haben weiter keine eigene Zuordnung; acht relevante Quellpfade einschließlich geschützter Lieferung sind seit PR3306 unverändert. Stripe-Kontextwerkzeug meldete angenommene Authentifizierung und forderte Wiederholung; die einmal ausdrücklich angeforderte Wiederholung lieferte dieselbe Meldung statt einer Kontoliste. Kein auswertbarer aktueller Kontozugriff, keine Behauptung einer generell fehlenden Verbindung. Eigene aktive Produkt-/Preis-/Checkout-/Lieferzuordnung bleibt Voraussetzung; keine fremden Links, Preis-, Konto- oder Secretänderungen.

## KI-Helfer: Firmenwissen bei Entwurfsantwort erhalten ·03.12.2026

Eigener isolierter codex/helfer-pilot-0312 vom frisch abgeglichenen main7ae551107. Regeln, Übergaben und offene Arbeiten geprüft. Die neue KI-Helfer-Firmenwissen-/Vorlagenfunktion aus PR3304/3305 ist vorhanden und wird weiterverwendet; keine neue Integration behauptet. Öffentliche App und JavaScript frisch per GET200 gelesen; die JS ist bytegleich mit dem reproduzierten Original. Dies belegt Dateilieferung, keine produktive Konto-/KV-/Modellanbindung oder erfolgreiche Zahlung. Frühere Kauf-/Lieferkorrekturen und private Akquise bleiben abgeschlossen und ohne Kontaktaufnahme.

Zwei zusammenhängende Originalfehler mit künstlichen Daten nachgestellt: Während ein Entwurf wartet, bearbeitete Firmenfelder werden bei seiner Antwort vom alten Formularstand überschrieben. Auf dem Server setzt eine erfolgreiche Entwurfsantwort sogar eine während der Modellwartezeit bereits erfolgreich gespeicherte Profilfassung zurück, weil sie das vorher geladene ganze Konto schreibt. Im Client befüllen nur bewusstes Laden/Speichern die Profilfelder; Entwurfsantworten aktualisieren weiterhin Kontingent/Verlauf. Der Entwurfshandler liest vor dem Nutzungsschreiben das Konto erneut und verwirft eine inzwischen ungültige oder geänderte Zugangszuordnung. Gelöschte Konten werden im geprüften Ablauf nicht wieder angelegt. Der laufende Entwurf verwendet seinen anfänglichen Profilstand, der nächste Entwurf das neue Firmenwissen.

GEMESSEN 68 Clientbedingungen und 59 Backendbedingungen grün; identische Originalgegenproben 8 beziehungsweise 28 echte Assertionfehler, 0 Laufzeitfehler. Chromium bestätigt zwei Verlustabläufe am Original und fünf korrekte Abläufe nach Änderung. Bestehende Helfer52, Engine84, Lieferung91, Ratgeber294, Audit523, Cockpit179, Studio248 und API181 grün; HTML-Sanity grün. Neue Suiten sind im vorhandenen Hype-Workflow verdrahtet, dessen Pfadauswahl erfasst jetzt auch Helfer-JS/App-HTML. Keine neue Automation oder Frequenz. Enger unabhängiger Review ohne Blocker. Lokale Gesamt-CI-Grenze, tatsächliche Prüfungen, Merge und Bereitstellungsbelege im zugehörigen PR lesen; keinen ungeprüften Produktivstand behaupten.

Grenze: Der bestehende KV-Speicher bietet weiterhin keine atomare Konkurrenzgarantie und kann veraltete Leseantworten liefern. Der Fix verhindert die nachgestellte alte Kontoüberschreibung bei frisch sichtbarer Speicherung, ersetzt keine allgemeine Speichersperre. Bewusstes Profilspeichern darf weiterhin die bestätigte Fassung einsetzen; kein Autosave. Keine echte Konto-/Provider-/Zahlungsaktion oder Kundennachricht. Preise, Budgets, Secrets, Konten und bestehende Berichts-/Publisherabläufe unverändert. Nutzen: weniger verlorene Einrichtung und Nacharbeit, finanzielle Wirkung nicht gemessen. Nächster Schritt ist die Abnahme mit freigegebenem Firmenwissen für genau einen Pilotbetrieb; dessen tatsächliche Konto-/Modellanbindung bleibt separat zu belegen.

## Audit-Workbook: nur vollständig absolute HTTPS-Ziele übernehmen ·02.12.2026

Eigener isolierter codex/audit-kaufziel-0212 vom frisch abgeglichenen mainb62c90c4; Regeln, aktuelle Übergaben und offene Arbeiten gelesen, keine Überschneidung. Neue KI-Helfer-Funktionen und AGB aus PR3301/3302 bleiben unverändert. PR3300, PR3299, der frühere Audit-Inlinefix PR3278 und die Redirectkorrekturen PR2945/2946 bleiben abgeschlossen. Bekannte Stripe-Werkzeugabbrüche nicht blind wiederholt. Die drei eigenen Konfigwerte für Notfall-Ordner, Audit und Sichtbarkeitspaket bleiben leer; aktuelle öffentliche Katalogbelege liefern keine vollständige eigene Produkt-/Preis-/Checkout-/Lieferzuordnung. Historische Lesequittungen sind kein frischer Kontonachweis und begründen keine Aussage, Stripe sei generell unverbunden. Nötig bleiben eine aktuelle auswertbare Konto-/Kontextantwort und die eigene aktive Zuordnung je Angebot; keinen fremden Paymentlink einsetzen.

Zusätzlicher enger Produktionsvorcheck: öffentlicher GET /api/kit-download mit absichtlich ungültiger Kennung liefert GEMESSEN HTTP400 und den passenden Ablehnungstext. Im aktuellen Handler liegt diese Formatabweisung vor dem Anbieterabruf; keine echte Session übermittelt oder geschützte Datei angefordert. Dieser Ablehnungspfad beweist weder gültige Anbieterzugangsdaten noch Zahlung, Produktzuordnung oder Lieferung. Keine neue Integration behaupten.

Verbliebener Originalfehler in der vorhandenen Audit-Kaufzielprüfung: new URL('https:relative') ohne Basis interpretiert das Ziel als https://relative/. Zurückgegeben wird aber der ursprüngliche String; der echte HTML-Anker löst ihn gegen die aktuelle HTTPS-Seite zu /relative auf. Dasselbe bei https:/relative, jeweils aus zentraler Config und eindeutigem Katalogeintrag. Trotz internem Pfad erscheinen Checkout-Text und der produktspezifische Checkout-Hinweis. Frisch öffentlich gelesener Inlineclient bytegleich zum Original. Chromium mit erfundenen Werten bei 390/1440 px: 20 Fälle, 8 falsche interne Ziele und 12 korrekte vollständige HTTPS-/Mailfallback-/bisherige Relativ-Kontrollen; keine Browserfehler, Klicks oder echten Netz-/Anbieter-/Session-/geschützten Abrufe. Keine fehlerhafte heutige Zuordnung oder Käuferbetroffenheit nachgewiesen.

Genau zwei Guardzeilen geändert: vor dem vorhandenen URL-Parser ein ausdrückliches https:// verlangen und das normalisierte ziel.href übernehmen. Die bisherige ASCII-Leer-/Steuerzeichenprüfung und Zugangsdaten-/Protokollprüfung bleiben bestehen. Bei ungültigem Ziel bleiben vollständige Mail-Anfrage und Hinweis erhalten; gültige vollständige HTTPS-Ziele mit Unicode/Query/Normalisierung funktionieren weiter, zentrale Config behält Vorrang. Nach Maskierung nur dieser zwei Zeilen ist das übrige HTML einschließlich Preisen, Workbook-Leistung und Mailziel bytegleich. Checkoutkonfiguration, Kataloge, Ratgeberclient und geschützte Lieferung unverändert. Formatprüfung ersetzt keine echte eigene Produkt-/Lieferzuordnung.

GEMESSEN 523 Auditbedingungen grün, bisherige 413 erhalten. Acht Kurzformen einschließlich Grossschreibung/Randspaces je Config und Katalog ergänzt, plus vollständige/normalisierte/Unicode-Kontrollen und Abrufzahlen. Identische Originalgegenprobe 459 grün, 64 echte Assertionfehler, 0 Harness-/Laufzeitfehler. Bereits korrigierter Ratgeberclient 294 grün; unabhängiger enger Review ohne Blocker. Bestehender Hype-Workflow führt dieselbe erweiterte Suite bei diesem HTML-Pfad bereits aus, keine neue Automation, Frequenz oder Wiederholung. Vollständige Browser-/Originalgegenprobe, lokale Gesamt-CI-Grenze, echte PR-Prüfungen und bestätigten öffentlichen Hauptseitenstand im zugehörigen PR lesen.

Notwendige CI-Reparatur vor Übernahme: Quality-Push und anschliessender regulärer PR-Lauf brachen jeweils nach fünf Minuten schon im ungefilterten Git-Fetch ab; sämtliche eigentlichen Prüfungen wurden übersprungen. Keine fehlgeschlagene Test-Assertion. Nur den Checkout im bestehenden quality-check.yml begrenzt: nicht-konischer Sparse-Checkout mit /* und Negationen für mp4/mp3/wav/stl/glb. Laut frisch gelesener offizieller Implementierung der tatsächlich verwendeten Checkout-v4-Revision aktiviert Sparse dabei vor dem Checkout automatisch blob:none; kein expliziter Filter, keine Versions-/Timeout-/Trigger-/Prüfschrittänderung. Metadaten der Ausgangsrevision edf3d68f: 13 928 Dateien mit 3 565 717 420 Bytes; die fünf unbenötigten Endungen umfassen 1 687 Dateien/2 463 739 642 Bytes. Alle übrigen 12 241 Dateien bleiben ausgewählt, darunter sämtliche 900 Python-, 1 381 JSON-Dateien, HTML, Bilder, PDFs und ZIP-Quellen; auch andere Endungen wie m4a bleiben erhalten. Das sind Dateigrössen aus Git-Metadaten, keine gemessenen Transfer- oder Geldkosten. Alle konkreten Abhängigkeiten der vorhandenen Prüfungen und vier Generatoren separat geprüft; kein Liefer-/Bauinput wird weggelassen. Unabhängigen Auswahlnachweis mit Gegenkontrollen und tatsächlichen neuen Runnerabschluss im PR lesen; keine blinde Wiederholung eines unveränderten fehlgeschlagenen Jobs.

Wirtschaftlicher Bezug: ein fehlerhaft eingegebenes HTTPS-Kürzel führt nicht mehr mit Kaufzusage auf eine interne Nichtcheckout-Seite; die vorhandene Anfrage bleibt erreichbar. Mögliche vermiedene Abbrüche oder Supportarbeit, finanzielle Wirkung nicht gemessen. Keine Kundennachricht, echte Zahlung, Konto-/DNS-/Secret-/Budget-/Preisänderung oder zusätzliche Automation. Nächster konkreter Schritt bleibt die frische eigene Stripe-/Preis-/Link-/Lieferzuordnung der offenen Angebote; ein bestätigter Ablehnungspfad reicht dafür nicht.

## Ratgeber-Kaufkästen: gebauten Checkout bei unklarem Katalogziel erhalten ·02.12.2026

Eigener isolierter codex/lieferweg-pruefung-0212 vom frisch abgeglichenen main84cdcfa7; Regeln, aktuelle Übergaben und offene PRs geprüft, keine Überschneidung. PR3299 und frühere Audit-/Buch-/Preis-/Liefer-/Lizenzkorrekturen bleiben abgeschlossen. Bekannte Stripe-Werkzeugabbrüche nicht blind wiederholt; eigene Checkout-/Lieferzuordnung der drei Mailangebote weiterhin unbestätigt. Original der geschützten Kit-Auslieferung samt DE/EN-Rückkehrclients erneut mit 91 Bedingungen grün; dort kein neuer gesicherter Käuferblocker.

Neuer enger Fehler im getrennten gemeinsamen Ratgeberclient js/kit-preis.js: eine eindeutige synthetische Katalogzeile mit vorhandenem Preis und relativem Nichtcheckout-Pfad ersetzt den schon gebauten Stripe-Verweis; Knopftext und Aria-Beschriftung behaupten weiter Kaufen. HTTP-, Mail- und JavaScript-Ziele werden ebenfalls übernommen. Original-JS tatsächlich mit positiven und harmlosen Kontrollen ausgeführt und im Chromium bestätigt. Frischer öffentlicher GET der JS bytegleich; öffentliche Handwerkerseite bindet sie samt Kaufkasten ein. Keine echte Kaufaktion, fehlerhafte heutige Katalogantwort oder Käuferbetroffenheit nachgewiesen. Der frühere Auditfix betrifft einen anderen Inlineclient und wird nicht erneut implementiert.

Der Ratgeberclient prüft vor jeder Übernahme ein ausdrückliches https://, gültige URL, keine URL-Zugangsdaten und keine inneren Leer-/Steuerzeichen. Er übernimmt das normalisierte absolute Ziel. Eine Prüfung allein mit new URL ohne Basis genügt nicht: https:relative kann beim Setzen eines Browserlinks gegen die aktuelle HTTPS-Seite aufgelöst werden. Ungültige Antworten lassen Href, Text, Fensterattribute und Aria unverändert; ein unklarer Kasten verhindert nicht den Abgleich späterer gültiger Kästen. Der bereits vorhandene ausdrückliche Rückzug buy:'' bleibt unverändert beim internen Shopanker. Keine neue Domain-Allowlist oder Produkt-/Checkoutzuordnung; gültiges HTTPS-Format beweist keine richtige Zahlungs-/Lieferzuordnung.

GEMESSEN 294 Clientbedingungen grün; dieselben Tests am unveränderten Original 191 grün und 103 echte Assertionfehler, 0 unerwartete Harness-/Laufzeitfehler. Bisherige 88 Bedingungen erhalten; Browser-Href-Auflösung im VM-Stub ergänzt. Neue Gegenproben prüfen relative und andere Protokolle, kaputte Hosts/Ports, Zugangsdaten, innere Leer-/Steuerzeichen, gültige Randspaces, Query/Fragment/Unicode, unveränderte Centpreise und gemischte Kästen. Bestehende geschützte Lieferung 91 grün. Bestehender Hype-Workflow führt die erweiterte Suite bereits bei diesem JS-Pfad aus; keine neue Automation oder Frequenz. Engen Review, vollständige Browser-/Originalgegenprobe, Katalogverträglichkeit, lokale Gesamt-CI-Grenze, echte PR-Prüfungen und bestätigten öffentlichen Hauptseitenstand im zugehörigen PR lesen.

Wirtschaftlicher Bezug: eine fehlerhafte Katalogantwort führt Besucher nicht auf einen ungeeigneten Pfad mit Kaufzusage und überschreibt keinen vorhandenen gebauten Kaufweg; mögliche vermiedene Abbrüche oder Supportarbeit. Finanzielle Wirkung nicht gemessen. Preise, HTML-Angebote, Produktdaten, Checkoutkonfiguration, Zahlungsanbieter und geschützte Lieferung unverändert. Keine Kundennachricht, Veröffentlichung in sozialen Konten, echte Zahlung, Konto-/DNS-/Secret-/Budgetänderung oder neue Automation. Nächster konkreter Schritt bleibt die bestätigte eigene Checkout-/Lieferzuordnung offener Angebote beziehungsweise der freigegebene Export samt Firmenwissen und Abnahme für genau einen Pilotbetrieb; Pilotpreis und Supportumfang offen.

## Bestehender Gmail-Import: Schreibfehler vor manuellem Wiederanlauf bereinigen ·02.12.2026

Eigener isolierter codex/gmail-wiederanlauf-0212 vom frisch abgeglichenen main20930f8c; Regeln, aktuelle Übergaben und offene PRs gelesen, keine Überschneidung. PR3282/3281/3279/3278/3277 und frühere Kauf-/Lieferkorrekturen bleiben abgeschlossen. Bekannte Stripe-Werkzeugabbrüche nicht blind wiederholt; eigene Checkout-/Lieferzuordnung weiterhin unbestätigt. Dieser Lauf behebt ausdrücklich die seit PR3277 dokumentierte verbleibende Gmail-Importergrenze, keine neu entdeckte oder neue Postfachfunktion.

Am Original reproduziert: Fehler beim zweiten EML-Schreiben hinterlässt erste vollständige und zweite teilweise Datei; Fehler beim Zuordnungsbericht hinterlässt zwei EMLs und Teil-JSON. Identischer manueller Aufruf scheitert danach am vorhandenen Ausgabeordner. Positive Kontrolle importiert zwei erfundene Raw-Nachrichten bytegleich und erzeugt zwei richtige ungesendete FAQ-Entwürfe. Keine tatsächliche Kundenbetroffenheit oder Postfachanbindung nachgewiesen.

gmail_import.py bereitet jetzt neutrale EML-Dateien und serialisierte import.json vollständig vor Ordneranlage vor. Anschliessend verwendet es den unveränderten vorhandenen _ausgabe_schreiben aus email_antworter.py: exklusive Neuanlage und begrenzte Bereinigung nur eigener noch identischer Dateien im eigenen Ordner. Fremde oder inzwischen ersetzte Ausgaben bleiben zur manuellen Prüfung erhalten. Kein rekursives Löschen, Überschreiben, versteckter Fehler oder automatischer Retry. Bei erfolgreicher Bereinigung und behobener Ursache ist derselbe manuelle Importaufruf wieder möglich; keine atomare Transaktion bei Prozessabbruch oder gleichzeitigem Dateiaustausch. Beide bestehenden Lieferpakete enthalten die lokalen Abhängigkeiten bereits; README verlangt, die entpackten Dateien zusammenzulassen. Raw-Prüfung, Grenzen, Reportfelder, Reihenfolge und EML-Bytes bleiben erhalten.

GEMESSEN 74 Pilottestmethoden und 3 Werkstattmethoden grün. Fünf neue Importmethoden prüfen sechs leere/teilweise Schreibfehler an beiden EMLs beziehungsweise import.json, JSON-Vorbereitung vor Ausgabe, vorhandene Dateien/Symlinks, fremde Datei und ersetzten Ordner. Nach jedem bereinigten Schreibfehler derselbe manuelle Aufruf und anschliessend richtige FAQ-Entwürfe mit Reply-To/Thread/X-Unsent, ohne Kopieempfänger oder Anhänge; Quellen und Firmenwissen bytegleich. Dieselben 13 Importmethoden am Original ergeben 8 echte Assertionfehler, 0 Laufzeit-/Import-/Harnessfehler. Engen unabhängigen Review, tatsächliche lokale Paketproben, lokale Gesamt-CI-Grenze, echte PR-Prüfungen, normalen Merge und Gegenprobe aus dem heruntergeladenen Hauptartefakt im zugehörigen PR lesen. Vorhandener Entwicklerbüro-Workflow testet und baut beide Pakete bereits; keine Workflow-/Frequenzänderung.

Wirtschaftlicher Bezug: ein fehlgeschlagener Import blockiert den vorgesehenen lokalen Prüfablauf nicht dauerhaft durch eigene Teildateien; mögliche vermiedene manuelle Nacharbeit. Finanzielle Wirkung nicht gemessen. Keine echte Nachricht, Konto-/Netz-/Modell-/Versandaktion, Zahlung, Preis-/Budget-/Secretänderung oder neue Automation. Nächster konkreter Schritt bleibt ein freigegebener Kundenexport samt Firmenwissen und menschlicher Abnahme für genau einen Pilotbetrieb; Pilotpreis und Supportumfang bleiben offen. Private Akquise bleibt ohne Kontaktaufnahme.

## Bestehender E-Mail-Pilot: eindeutiges manuelles Auto-Submitted-Format erkennen ·29.11.2026

Eigener isolierter codex/pilot-header-2911 vom frisch abgeglichenen mainb8dbbd83; Regeln, aktuelle Übergaben und offene PRs gelesen. Main seit PR3281 unverändert, frühere Kauf-/Liefer-/CSV-/Lizenzkorrekturen bleiben abgeschlossen. Bekannte Stripe-Werkzeugabbrüche nicht blind wiederholt; eigene Checkout-/Lieferzuordnung weiterhin unbestätigt. Dieser Lauf setzt den zuletzt ausdrücklich offenen Pilot-Headerhinweis um, keine neue Firmenwissens- oder Postfachintegration.

Originalmodule mit früheren Reproquellen bytegleich bestätigt und24 synthetische Gmail-Raw→EML→FAQ-Ketten frisch ausgeführt: no plus Parameter oder Kommentar wird als automatisch übersprungen. Fehlender Header und exakt no erzeugen richtige ungesendete Entwürfe. Zusätzliche gemessene Kanten: bei doppeltem Auto-Submitted entscheidet bisher der erste Wert; RFC2047-codiertes no wird durch msg[...] bereits decodiert. Alle Eingabebytes erhalten,0 Netz/Modell/Versand. Tatsächliche Kundenbetroffenheit unbekannt.

Offizielle Quelle frisch gelesen: [RFC3834§5.1/5.2](https://www.rfc-editor.org/rfc/rfc3834.html#section-5). Höchstens ein Auto-Submitted-Feld; Hauptwert no kennzeichnet manuelle Erzeugung. Gültige optionale Parameter dürfen die Erkennung nicht verhindern und dürfen ignoriert werden. email_antworter.py prüft nun raw_items statt vorab decodiertem Header. Ein kleiner Zustandslauf erhält Quotes/Escapes, ersetzt geschachtelte Kommentare durch Leerraum und entfaltet nur unterstützte Foldfolgen. Damit wird n(Kommentar)o nicht zu no. Anschließender vollständiger ASCII-MIME-Grammatikabgleich verlangt genau no plus vollständige optionale Parameter. NUL/DEL/andere nicht unterstützte Zeichen werden vor Kommentarentfernung zurückgewiesen. Keine allgemeine RFC-/Unicode-Vollvalidierung behauptet. Mehrfache, automatische oder unklare Werte bleiben ohne Entwurf mit sichtbarem Grund; ein fehlendes Feld bleibt erlaubt. Bestehende Adress-/Newsletter-/DSN-/NoReply-/Firmenwissen-/Ausgabeprüfungen und X-Unsent bleiben erhalten. README dokumentiert die begrenzte unterstützte Syntax.

GEMESSEN69 Pilottestmethoden und3 Werkstattmethoden grün. Vier neue Methoden prüfen37 vollständige Verarbeitungsfälle mit Eingabe-/FAQ-Erhalt, richtigem Reply-To/Thread, X-Unsent:1 und ohne Kopieempfänger oder Anhänge. Dieselben31 E-Mail-Tests am Original erzeugen19 echte Assertionfehler und0 Laufzeit-/Importfehler; bisherige27 Methoden bleiben grün. Enger unabhängiger Code-/README-Review ohne Blocker. Bestehender Entwicklerbüro-Workflow führt die Tests und beide unveränderten Lieferpaket-Dateisätze bereits aus, keine Workflow-/Frequenz-/Retryänderung. Tatsächlichen lokalen Paketlauf, erneute Probe aus heruntergeladenem Hauptartefakt, lokale Gesamt-CI-Grenze, echte PR-Prüfungen und Merge im zugehörigen PR lesen. Ein Webseitenbau ist keine Ausführung dieses lokalen Pilots.

Wirtschaftlicher Bezug: klar manuell markierte Anfragen gehen nicht allein durch dieses Headerformat aus der Entwurfsprüfung verloren; mögliche vermiedene Nacharbeit, finanzielle Wirkung nicht gemessen. Automatische oder unklare Eingänge erhalten keine Antwortentwürfe. Kein echtes Postfach gelesen oder angebunden, keine Nachricht verschickt und keine Preis-/Budget-/Konto-/Secretaktion. Nächster konkreter Schritt bleibt die Abnahme eines freigegebenen Exports samt Firmenwissen für genau einen Pilotbetrieb; Pilotpreis und Supportumfang bleiben offen. Private Akquise bleibt ohne Kontaktaufnahme.

## Cockpit: Entfernen gilt auch gegenüber ausstehender Lizenzantwort ·29.11.2026

Eigener isolierter codex/ertrag-pruefung-2911 vom frisch abgeglichenen main8373f7911; Regeln, aktuelle Übergaben und offene PRs geprüft, keine Überschneidung. PR3279/3278/3277 und frühere Lizenz-/Lieferkorrekturen bleiben abgeschlossen. Stripe-Kontoliste über vorhandenes Plugin angefragt, aber der Werkzeuglauf brach ohne auswertbare Quellenantwort ab. Daraus weder Zugriff noch fehlende Verbindung ableiten; eigene Checkout-/Lieferzuordnung der drei Mailangebote bleibt unbestätigt. Keine Konto-/Secret-/Budget-/Preisänderung.

Neuer Fehler im vollständigen originalen Cockpit-Problock einschließlich echtem get/set/renderProStatus/isPro/gateFinanz reproduziert: vorhandene erfundene Freigabe, neuen Schlüssel prüfen, während langsamer Antwort den erreichbaren Entfernen-Knopf klicken. Speicher wird null und data-pro=0; später setzt die gültige alte Antwort den Schlüssel erneut und data-pro=1. Kontrolle mit Entfernen nach abgeschlossener Prüfung funktioniert. Frischer öffentlicher GET bestätigt identischen Problock und identischen Serviceworker v4; das gesamte öffentliche HTML enthält zusätzliche Build-/CF-Bytes und ist ausdrücklich kein Bytegleichheitsbeleg. Keine tatsächliche Käuferbetroffenheit nachgewiesen.

Der bestehende Aktivierungsknopf zählt nun eigene Prüfversuche. Entfernen erhöht den Zähler, gibt den Knopf sofort für eine ausdrücklich neue manuelle Prüfung frei und entfernt die lokale Freigabe wie bisher. then/catch übernehmen nur beim noch aktuellen Versuch Status oder Speicher; finally bereinigt immer die eigene Frist und verändert nur beim aktuellen Versuch den Knopf. Eine alte Antwort kann dadurch weder Entfernen rückgängig machen noch eine neue Prüfung vorzeitig freigeben oder überschreiben. Vorhandene 15-Sekundenfrist/Abortlogik bleibt erhalten, keine automatische Wiederholung. Serviceworker nur Cacheversion v4→v5 geändert, damit der bestehende Cache-first-Ablauf die neue App übernimmt. Kein Anbieter-Lizenzwiderruf oder neue Backendfunktion. Gesamtes HTML außerhalb des Problocks einschließlich Kaufziel/Preis und Geschäftsfunktionen bytegleich.

GEMESSEN179 Bedingungen des tatsächlichen vollständigen Problocks grün. Derselbe Test am unveränderten Original89grün/90 echte Fehlerbedingungen und0 Laufzeitfehler. Positive Aktivierung/Entfernen, vorhandene Freigabe, Transport/Inhalt, valide/ungültige/kaputte/Fehler-/Fristantworten, neue manuelle Prüfung, alte then/catch/finally, eigene Timer, Finanzsperre und unveränderte erfundene Geschäftsdaten geprüft. Bestehende API181, geschützte Lieferung91, Ratgeber88, Audit413, Studio248 und Engine84 grün. API-Offlineprüfung verwendet jetzt den tatsächlich installierten Altcache v4 statt v3. Neue Suite als Schritt im vorhandenen Hype-Workflow ergänzt, keine neue Automation oder Frequenz. Engen Review, vollständige Browser-/Originalgegenprobe, Cache-Gegenprobe, lokale Gesamt-CI-Grenze, echte Prüfungen am finalen Commit, Merge und tatsächlichen öffentlichen Hauptseitenstand im zugehörigen PR lesen.

Nutzen: die ausdrücklich gewählte lokale Entfernung bleibt wirksam, eine neue Aktivierung bleibt nachvollziehbar; mögliche vermiedene Verwirrung und Supportarbeit. Finanzielle Wirkung nicht gemessen. Keine echte Lizenz-/Anbieter-/Zahlungsanfrage, kein Kauf-/Mailklick oder geschützter Download aus den Gegenproben. Die Prüfung startet keinen autonomen Programmierdienst und keine neue Veröffentlichungskette.

Unabhängig offener Pilot-Hinweis, in diesem Lauf nicht implementiert: sechs synthetische Gmail-Raw→EML→FAQ-Ketten zeigen, dass Auto-Submitted mit Hauptwert no plus Parameter beziehungsweise Kommentar vollständig ausgesondert wird; exakt no und fehlender Header liefern normale Entwürfe, automatische Varianten bleiben ausgesondert. Formatbewertung und enge Korrektur stehen noch aus; keine erneute neue Firmenwissen-/Postfachfunktion behaupten. Inhaberfokus bleibt ein E-Mail-/Kommentar-Pilot. Freigegebenes Firmenwissen, Kundenexport, Abnahme, Pilotpreis und Supportumfang bleiben offen; private Akquise bleibt ohne Kontaktaufnahme.

## Bestehender Pilot: stille Überschreibung durch doppelte CSV-Spalten verhindern ·28.11.2026

Eigener isolierter codex/ertrag-pruefung-2811-2 vom frisch abgeglichenen main8b3ab325a; Regeln, Übergaben und offene PRs gelesen. PR3278 und frühere Liefer-/Lizenz-/EML-Korrekturen bleiben abgeschlossen. Geschützten Kitweg am Original mit simulierten Antworten geprüft:91 Bedingungen grün, dort kein neuer gesicherter Käuferblocker. Keine echte Session, Zahlung oder geschützte Datei angefragt. Inhaberfokus bleibt der bestehende E-Mail-/Kommentar-Assistent für einen einzelnen prüfbaren Pilot; private Akquise bleibt privat und ohne Kontaktaufnahme.

Neuer Originalfehler in beiden vorhandenen CSV-Loadern: Python-DictReader akzeptiert doppelte Header und behält nur den letzten Wert. Bei text,text mit Beschwerde vor Kontaktfrage entstehen FAQ-Entwurf und null manuelle Prüffälle; die Beschwerde fehlt sogar aus der lokalen Prüfseite. Bei nachricht,nachricht geht eine dringende Reklamation als allgemein/normal durch. Umgekehrte Inhaltsreihenfolge und eindeutige Kontrollen bestätigen die Ursache; sieben rein lokale Originalläufe mit erfundenen Eingängen, Eingabebytes unverändert. Keine tatsächliche Kundenbetroffenheit nachgewiesen.

assistent.py und kommentar_antworter.py prüfen nach der bisherigen Pflichtspaltenprüfung je zwei neue Zeilen: alle Spaltennamen müssen exakt eindeutig sein. Mehrdeutige Datei endet mit ValueError «CSV-Spaltennamen müssen eindeutig sein.» vor Datenzeilenauswertung oder Ausgabe. Der vorhandene Kommentarverlauf wird nach diesem Fehler nicht gespeichert und seine lokale Sperre bereinigt. Keine Header-Normalisierung, Zusammenführung oder Auswahl eines geratenen Inhalts. Eindeutige Zusatzspalten und andere Spaltenreihenfolge bleiben erlaubt. README ergänzt das Eingabeformat; Antwortregeln, Firmenwissen, Preise, Empfänger und Versandgrenzen unverändert.

GEMESSEN65 Pilottestmethoden grün (bisher61 plus vier CSV-Methoden),3 Werkstattmethoden grün. Dieselben beiden erweiterten Testdateien am unveränderten Original:27 Methoden,10 echte Assertionfehler und0 Laufzeit-/Importfehler. Geprüft sind jede Pflichtspalte, doppelte Zusatzspalte, beide Inhaltsreihenfolgen, UTF-8-BOM, gequotete Header/mehrzeilige Texte, Eingabe-/FAQ-/Verlaufserhalt und keine Ausgabe. Zwei positive Methoden prüfen echte gültige Entwürfe mit umgeordneten eindeutigen Zusatzspalten. Bestehender Entwicklerbüro-Workflow führt dieselben Tests und Lieferpaketbau bereits aus; keine neue Automation, Frequenz oder Wiederholung. Enger unabhängiger Review bisher ohne Blocker. Konkrete Paketgegenprobe, lokale Gesamt-CI-Grenze, echte Prüfungen am finalen Commit, normaler Merge und tatsächliches Hauptartefakt im zugehörigen PR lesen.

Wirtschaftlicher Bezug: mehrdeutige Exporte erzeugen keine scheinbar vollständigen Entwürfe mit übersehenen Beschwerden; mögliche vermiedene Nacharbeit, finanzielle Wirkung nicht gemessen. Der Pilot ist weiterhin ein lokales Prüf-/Entwurfsprogramm, keine produktive Postfach- oder Plattformanbindung. Freigegebenes Firmenwissen eines Betriebs, dessen Exportzugang, Abnahme sowie Pilotpreis und Supportumfang bleiben offen. Keine Kundennachricht, Veröffentlichung, Zahlung, Konto-/Secret-/Budgetänderung oder neue Seiten-/Dekobüroarbeit.

## Audit-Workbook: Kaufziel nur aus eindeutiger brauchbarer Antwort ·28.11.2026

Eigener isolierter codex/audit-katalog-2811 vom frisch mit GitHub abgeglichenen main83acda0f; Regeln, aktuelle Übergaben und offene PRs geprüft. PR3276/3277 und frühere Kauf-/Lieferkorrekturen bleiben abgeschlossen. Bestätigter Angebotsfokus bleibt der vorhandene E-Mail-/Kommentar-Assistent; private Akquisevorbereitung bleibt privat und ohne Kontaktaufnahme.

Neuer reproduzierter Fehler im separaten Inlineclient von ki-sichtbarkeit-audit.html: bei doppeltem Audit-Slug gewinnt die erste Zeile, ein relativer Kaufwert aktiviert eine beliebige eigene Seite und ein Objekt wird zum Pfad [object Object]. Dabei behauptet der Hinweis bereits Workbook-Checkout. Tatsächliche Original-JS ausgeführt; frisch öffentlich gelesene JS war bytegleich. Kein betroffener Käufer oder realer Fehlkauf nachgewiesen. Der aktuelle Katalog enthält weiterhin keine eigene Audit-Zeile.

Der Client verlangt vor Aktivierung genau eine passende Objektzeile in einer Liste. Das Kaufziel muss eine nichtleere Zeichenfolge mit absolutem HTTPS-Ziel sein, ohne URL-Zugangsdaten oder innere Leer-/Steuerzeichen. Ungültige Zieltypen, relative/andere Protokolle, doppelte/fehlende Zuordnung und Abruffehler erhalten die vollständige bestehende Mail-Anfrage. Eine gesetzte zentrale Zuordnung bleibt vorrangig und löst keinen Katalogabruf aus; auch dort wird vor Aktivierung das URL-Format geprüft. Die optionale Preisbeschriftung übernimmt nur nichtleeren Text, sonst den bisherigen neutralen Checkouttext. Übriges HTML einschließlich Preisen, Leistungsbeschreibung und Mailziel bytegleich; keine neue Produkt-/Checkoutzuordnung. Formatprüfung ersetzt keinen Nachweis der richtigen Anbieter-/Lieferzuordnung.

GEMESSEN413 Bedingungen am tatsächlichen Inlineclient grün; derselbe Test am unveränderten Original232grün/181 echte Assertionfehler und0 Laufzeitfehler. Chromium prüfte28 Fälle mit356 Bedingungen auf390/1440px, alle grün; zwei Originalkontrollen grün und zehn Original-Gegenproben mit60 echten falschen Href-/Attribut-/Textbedingungen. Aktueller Katalog samt leerer Zentralconfig erhält die Anfrage. Übriger DOM erhalten, keine JS-Fehler oder Überläufe. Keine Kauf-/Mailklicks, POSTs oder echten Netz-/Anbieteranfragen im Browserlauf. Bestehende API181, geschützte Lieferung91, Ratgeber88, Studio248 und Engine84 grün; unabhängiger enger Review ohne Blocker. Vorhandenen Hype-Testworkflow um den HTML-Pfad und diesen Testschritt ergänzt; keine zusätzliche Automation oder Frequenz. Lokale Gesamt-CI-Grenze, echte Prüfungen am finalen Commit, Merge und tatsächlicher Hauptseitenbau im zugehörigen PR lesen.

Nutzen: verhindert einen durch unklare Katalogdaten falsch umgestellten Kaufknopf und möglichen Kaufabbruch oder Supportaufwand. Finanzielle Wirkung nicht gemessen. Eigene Checkout-/Lieferzuordnung von Audit-Workbook, Notfallordner und Sichtbarkeitspaket bleibt offen; keine fremden Links einsetzen. Nächster konkreter Schritt ist deren belegte eigene Zuordnung beziehungsweise beim bestehenden E-Mail-Pilot freigegebenes Firmenwissen, Exportzugang, Abnahme und Preis. Keine Kunden-/Social-/Konto-/Secret-/Budgetaktion, echte Zahlung oder geschützte Datei ausgelöst.

## E-Mail-Pilot: eigene Teilausgabe nach Schreibfehler bereinigen ·28.11.2026

Eigener isolierter codex/pilot-ausgabe-2811 vom frisch mit GitHub abgeglichenen main669ad219; Regeln, Übergaben und offene PRs geprüft. PR3276 und frühere Kauf-/Lieferkorrekturen bleiben abgeschlossen. Inhaber hat den bestehenden E-Mail-/Kommentar-Assistenten als Angebotsfokus bestätigt. Private Akquisevorbereitung ist fertig, bleibt ausserhalb des Repositorys und beweist weder Interesse noch Kunden oder Einnahmen. Keine Kundennachricht gesendet.

Konkreten Originalfehler mit zwei erfundenen EML-Dateien nachgestellt: Schreibfehler nach sieben Bytes der zweiten Antwort hinterlässt beide Teil-Dateien im Ausgabeordner. Derselbe manuelle Aufruf wird danach als bestehende Ausgabe abgewiesen. Die Firmenwissen-/Gmail-Raw-/Entwurfsfunktionen waren bereits vorhanden; keine neue Postfachintegration behaupten.

email_antworter.py serialisiert EML, Prüfseite und Bericht vor Ordneranlage. Ein interner Helfer erstellt Dateien mit exklusivem xb und merkt deren Identität. Vor jedem Öffnen und der Fehlerbereinigung wird die ursprüngliche Ordneridentität per lstat samt Verzeichnistyp geprüft. Bei OSError entfernt er nur selbst erzeugte, noch identische Dateien und anschliessend den leeren eigenen Ordner. Vorhandene Ordner/Dateien/Symlinks werden abgewiesen; eingeschobene Fremddateien bleiben erhalten. Bei ausgetauschtem Ordner werden keine weiteren Pfade geschrieben oder bereinigt. Der ursprüngliche Schreibfehler bleibt sichtbar. Erst nach behobener Ursache und entferntem Teilordner ist ein ausdrücklicher manueller Neustart möglich; kein Retry.

Begrenzter Anspruch: keine atomare Dateisystemtransaktion, keine Garantie bei Prozessabbruch oder Austausch zwischen Prüfung und Systemaufruf. Bei Metadaten-/Bereinigungsfehlern oder fremden Dateien kann ein Teilordner stehen bleiben und muss manuell geprüft werden. README beschreibt dieses Verhalten und erhält ausdrücklich die unveränderte Schreibfehlergrenze des Gmail-Importers. Keine rekursive Löschung, kein neues Modul, keine neue Paketliste oder Automation/Frequenz.

GEMESSEN61 gesamte Pilottests und3 Werkstattmethoden grün. Sieben neue E-Mail-Testmethoden ergeben27 insgesamt; gleicher vollständiger Test am alten Original13 echte Assertionfehler,0 Laufzeitfehler/Skips. Fälle: erste/zweite EML sowie HTML/JSON jeweils leer/partiell fehlgeschrieben, manuelle Wiederaufnahme, Serialisierungsfehler, bestehende Ordner/Datei/intakter und defekter Symlink, eingeschobene geplante Fremddatei/Symlink und Ordneraustausch bei Anlage, vor Rollback oder zwischen zwei Ausgaben. Eigene Ordner-Typprüfung zusätzlich gezielt mutiert: passende Gegenprobe rot mit echtem Assertionfehler. Inputs bleiben bytegleich, Empfänger und X-Unsent:1 erhalten,0 Versand.

Vorhandene Werkstatt auf finalem Stand tatsächlich ausgeführt; anfragen-assistent.zip16/16 und automationen.zip20/20 enthaltene Dateien frisch bytegleich zum Worktree bestätigt. Aus entpacktem tatsächlichem Paket zwei Demo-Gmail-Raw-Mails unverändert importiert, Teil-Schreibfehler injiziert und denselben Aufruf ausdrücklich manuell wiederholt: zwei richtige FAQ-/Reply-To-/X-Unsent-Entwürfe ohne Cc/Bcc/Anhänge, kein Teilordner nach normalem Fehler. Original bleibt im selben Fall blockiert. Null Postfach-/Netz-/Modellaufrufe. Unabhängiger Code-/Paketreview ohne Blocker. Vorhandene Entwicklerbüro-Prüfung testet und paketiert dieselben Dateien bereits; echte PR-/Main-Prüfungen, lokale Gesamt-CI-Grenze und tatsächliches Lieferartefakt im zugehörigen PR lesen. Webseitenbereitstellung ist kein produktiver E-Mail-Kundenbetrieb.

Wirtschaftlicher Bezug: weniger manuelle Bereinigung und vermeidbare Unterbrechung bei behebbaren Schreibfehlern im vereinbarten Pilot. Finanzielle Wirkung, Käuferzahl und tatsächliche Einsparung nicht gemessen. Nächster konkreter Schritt bleibt ein einziger Pilot mit freigegebenem Firmenwissen, Export und Mailclientabnahme sowie Preis/Supportumfang. Kundenzugänge und Geschäftsmail-Absender bleiben unbestätigt; keine Live-Verbindung oder Kontaktfreigabe aus allgemeinen Zugängen ableiten.

## KI-Studio: verspätete Lizenzantwort überschreibt keine neuere Prüfung ·28.11.2026

PR mit aktuellen Prüf- und Bereitstellungsbelegen: [#3276](https://github.com/allengchour-glitch/aban-news-landing/pull/3276).

Eigener codex/studio-lizenzfolge-2811 vom frisch mit GitHub abgeglichenen mainffaeca13. Regeln, aktuelle Übergaben und offene PRs gelesen; keine früheren Kauf-/Lieferkorrekturen wiederholt. Öffentlich frisch gelesene js/ki-studio.js war bytegleich mit dem unveränderten Original. Neue reproduzierte Überschneidung: gespeicherter alter Schlüssel wird beim Laden still geprüft; währenddessen kann der Benutzer einen neuen Schlüssel prüfen. Dessen erfolgreiche Antwort schaltet frei, doch eine später eintreffende alte Ablehnung sperrt wieder. Eine alte Monatsfreigabe kann stattdessen neuen Jahresschlüssel und Bonus überschreiben; das alte finally gibt auch den Knopf einer noch laufenden neueren Prüfung frei. Ausschließlich synthetische Schlüssel/Antworten, keine echte Lizenz oder Zahlung abgefragt.

Der bestehende Client zählt gestartete nichtleere Prüfversuche und übernimmt Erfolg, Ablehnung, Fehlertext sowie Knopfzustand nur vom jüngsten Versuch. Alte Antworten können Schlüssel, Tarif oder Freigabe nicht verändern. Jeder Aufruf bereinigt weiterhin seinen eigenen Timer;15-Sekundenfrist, manuelle Wiederaufnahme und bestehende Backend-Freigabe bleiben erhalten. Auch zwei über Enter gestartete Prüfungen sind abgedeckt. Keine zusätzliche automatische Anfrage oder Wiederholung. Gemeinsame Backend-Lizenzzuordnung und bereits dokumentierte Fremdvarianten-Grenze wurden nicht geändert; Cockpit-/Studio-Angebote und Preise bleiben getrennt wie zuvor.

GEMESSEN248 vollständige Client-Prüfbedingungen inDE/EN grün, darunter58 neue. Derselbe Test mit dem alten Original212grün/36 echte Assertionfehler;190 bestehende Bedingungen bleiben grün. Fälle: ältere ungültige/Monats-/HTTP-/Netz-/JSON-Antwort, alte Transport-/Inhaltsfrist, aktuelle Ablehnung, Knopfsperre während neuer Prüfung, zwei Enterversuche und tatsächlicher nachfolgender Dummy-Werkzeug-POST mit dem neuen bestätigten Schlüssel. Bestehende API181, geschützte Lieferung91, Engine84 und Ratgeber88 grün. Vorhandener Hype-Testworkflow führt beide erweiterten Testdateien bereits aus; keine Workflow-/Frequenzänderung. Enger unabhängiger Review ohne Blocker. Browser-/Gegenproben, lokale Gesamt-CI-Grenze, echte PR-Prüfungen und bestätigte Bereitstellung im zugehörigen PR lesen; keinen ungeprüften produktiven Stand behaupten.

Nutzen: bestätigter neuer Kaufzugang bleibt trotz verspäteter alter Prüfung bedienbar; vermeidet möglichen Abbruch und Supportaufwand. Tatsächliche Käuferbetroffenheit, Conversion und finanzielle Wirkung nicht gemessen. Keine Kunden-/Social-/Konto-/Secret-/Budgetaktion, keine geschützten Inhalte geöffnet. Eigene Checkout-/Lieferzuordnung der drei Mailangebote und vollständige englische Spezialpaketquellen bleiben die nächsten konkreten Voraussetzungen vor deren Freigabe.

## Bestehender E-Mail-Pilot: defekter Adressheader stoppt nicht alle Entwürfe ·22.11.2026

Eigener codex/mail-header-stapel-2211 vom frisch mit GitHub abgeglichenen main532eed7b. Regeln, Übergaben und offene Arbeiten geprüft; frühere Kauf-/Lieferkorrekturen nicht erneut implementiert. Vorhandener prüfbarer Pilot ist bereits Gmail-Raw-Datei→unveränderte EML→freigegebenes Firmenwissen→lokale Prüfseite/ungesendete EML. Firmenwissen, begrenzter Import, Entwurfsprüfung und ZIPbau waren vorhanden; keine neue Kundenintegration behaupten.

Neuer Fehler mit Originalfunktion und erfundenen Eingängen reproduziert: From oder Reply-To mit einzelner Anführungsmarke löst beim msg.get_all bereits IndexError im Standardparser aus, bevor der alte Guard beginnt. Das Vorlesen aller Mails bricht dadurch vor der Ausgabe ab; auch eine gültige FAQ-Anfrage im selben Stapel erhält keinen Entwurf. Die bestehende Adressanzahlprüfung liegt jetzt im vorhandenen try; zusätzlich ValueError wird der beobachtete IndexError wie eine unklare Antwortadresse behandelt. Bestehender Aussonderungsstatus und Hinweis zur manuellen Prüfung bleiben erhalten, kein Rückfall auf eine andere Empfängeradresse. Doppelte Header bleiben unklar. Firmenantwort, Inhalt, Threading und Nullversand unverändert. Keine allgemeine Reparatur beschädigter MIME-Dateien behauptet.

GEMESSEN:54 Pilottestmethoden grün, darunter drei neue Methoden für fehlerhaftes From/Reply-To vor oder nach gültiger FAQ-Mail, alleinigen Fehler und echte doppelte Adressheader. Die drei Methoden erzeugen am unveränderten Original fünf echte Assertionfehler und keine Testlaufzeit-/Signaturfehler. Unabhängiges Review ohne Blocker und zusätzliche gültig gefaltete CRLF-Header gegengeprüft. Vorhandene Werkstatt baut ihr Lieferpaket erfolgreich. Das daraus tatsächlich entpackte Programm wurde mit synthetischem Gmail-Raw-Stapel ausgeführt: zwei importiert/gelesen, eine defekte Mail sichtbar ausgesondert, genau ein richtiger FAQ-Entwurf mit X-Unsent:1 an das gültige Reply-To, null Versand. Quell-EMLs bytegleich, keine Kopieempfänger oder Anhänge übernommen. Keine Postfach-, Modell- oder Anbieteranfrage, kein echtes Kundenmaterial.

Vorhandener Entwicklerbüro-Workflow testet und paketiert dieselbe geänderte Datei bereits; keine neue Automation oder Frequenz. Echte Prüfungen am finalen Commit, lokale Gesamt-CI-Grenze, Merge und tatsächlich erzeugtes CI-Lieferartefakt im zugehörigen PR lesen. Werkzeug-/Teständerungen sind keine neuen Webseitenassets und kein produktiver Kundenbetrieb. Keinen Pages-Neubau als Ausführung des E-Mail-Pilots ausgeben. Wirtschaftlicher Bezug: ein einzelner beschädigter Eingang blockiert nicht mehr alle gültigen Antwortentwürfe; mögliche vermiedene manuelle Nacharbeit, finanzielle Wirkung nicht gemessen.

Nächster konkreter Schritt: freigegebenes Wissen eines einzigen Pilotbetriebs, dessen Produkt-/Mailclientabnahme sowie Preis und eigener Liefer-/Checkoutweg klären. Produktiver Exportzugang bleibt unbestätigt; vorhandene allgemeine Gmail-Zugänge beweisen keine freigegebene Kundenpostfach-Anbindung. Keine Kundennachricht oder neue Veröffentlichung aus diesem Auftrag.

## Buch: sichtbare Platzhalterverweise in vier Sprachen beheben ·22.11.2026

Ertragslauf auf eigenem codex/buch-leseweg-2211 vom frisch mit GitHub abgeglichenen main7ce1b49. Regeln, Übergaben und offene Arbeiten geprüft; bisherige Shop-/Lieferkorrekturen erhalten. Monitor-Seite benennt Abonnentenzuordnung und Versand bereits ausdrücklich als nicht bestätigt; keine neue produktive Verbindung behauptet.

Ohne JavaScript blieb der sichtbare buy-btn mit Zukunftstext auf href='#'; echte lokale Chromium-Gegenprobe in390/1440px bestätigt den leeren Seitensprung. Dasselbe statische Muster in DE/EN/FR/IT. Genau eine Ankerzeile je Sprache führt nun mit lokalisiertem Lesetext zum jeweils schon vorhandenen /ebook.html beziehungsweise /en|fr|it/ebook.html. Alle vier Ziele im Git-Stand vorhanden und öffentlich nur per HEAD mit HTTP200 bestätigt, keine Buchdatei geladen. Das unveränderte Inline-JS ersetzt denselben Button bei konfigurierter BUY_URL weiterhin durch die Unterstützung; ohne Konfiguration bleibt sein bestehender Newsletter-Fallback erhalten.

Weiterer reproduzierter Browserbefund: die frühere Amazon-Hidden-Korrektur galt nur für DE. EN/FR/IT ließen den kdp-btn trotz hidden-Attribut bei leerem KDP_URL sichtbar; die Autorenregel .btn übersteuerte die Browserregel. Der Amazonabschnitt selbst war bereits verborgen. Je eine CSS-Zeile übernimmt für EN/FR/IT exakt die bestehende DE-Regel .pay .btn[hidden]{display:none!important}. Ein später vom unveränderten Inline-JS ausdrücklich eingeblendeter Button bleibt davon unberührt. Kein neuer Kauf- oder Amazon-Link eingetragen, keine Veröffentlichung behauptet.

Erweiterter Quellvergleich: ausschließlich vier Anker plus drei Hidden-Regeln geändert; übrige HTMLs einschließlich PDF/ePub-Links und aller Skripte sowie js/buch-config.js bytegleich. Enges Review und Browserabgleich aller vier Seiten mit JavaScript an/aus auf390/1440px sowie synthetische positive KDP-Gegenproben im zugehörigen PR lesen. Genaue Vorher-/Nachherzahlen, echte HTML-/Quality-/Predeployprüfungen und bestätigter Hauptseitenbau ebenfalls dort. Keine neue Testautomation oder Frequenzänderung. Nutzen: keine sichtbaren leeren Buch-Kaufverweise; vorhandenes kostenloses Buch bleibt ohne Skripte erreichbar. Conversion, Einnahmen und finanzielle Wirkung nicht gemessen. Kein echter Checkout, keine Zahlung, kein Kundenkontakt oder geschützter Download ausgelöst. Unterstützungskonto und Amazon-Verfügbarkeit nicht über Konto-API verifiziert; konfigurierte URL allein ist kein Zahlungs-/Liefernachweis.

Offen bleibt die tatsächliche eigene Checkout-/Lieferzuordnung der drei Mailangebote sowie vollständige englische Spezialpaketquellen. Bei künftigem Buchverkaufslink erst dessen richtige Produktzuordnung und Auslieferung mit erlaubten Belegen bestätigen; keine Adresse erfinden.

## Ratgeber: zurückgezogener Checkout wird zum internen Shop-Verweis ·22.11.2026

Ertragslauf auf eigenem codex/kit-kaufziel-2211 vom frisch mit GitHub abgeglichenen mainebc1c22. Regeln, aktuelle Übergaben und offene Arbeiten gelesen; PR3252/3251 und vorherige Lieferkorrekturen erhalten. Neuer Fehler außerhalb der Shopliste: js/kit-preis.js übernahm nur nichtleere Kaufziele. Meldete der frisch geladene Katalog ausdrücklich buy:'', blieben im Ratgeber-Kasten alter Checkout und alter Kaufpreistext aktiv. Der Generator hatte für denselben Fall bereits den sicheren internen Shop-Verweis; nur der Laufzeitabgleich wich davon ab. Echte Original-JS mit synthetischem DOM/Katalog reproduziert und frisch öffentlich gelesene JS bytegleich bestätigt. Kein tatsächlicher Käuferfall gemessen.

Der Client verwendet bei einer einzelnen eindeutigen passenden Katalogzeile mit ausdrücklich leerem Kaufziel jetzt /shop.html#kit-<kodierter-slug>, entfernt target/rel und zeigt Produkt im Shop ansehen statt alten Preistext; zugängliche Beschriftung passt dazu. Fehlender Titel erhält eine neutrale Beschriftung, keine erfundene Leistung. Bekannte nichtleere Kaufziele mit Preis aktualisieren weiter die bestehende Verknüpfung. Abruf-/HTTP-/JSON-Fehler, fehlende oder doppelte Zuordnung und ungültige Felder sind unbekannt und bewahren den gebauten Stand. Nullzeilen und Kästen ohne Knopf stören andere gültige Kästen nicht. Keine Neuzeichnung oder neue Abruffrequenz.

GEMESSEN:88 Client-Prüfbedingungen grün, derselbe Test am unveränderten alten Original69grün/19rot. Enthalten Leerziel, unbekannte Antworten, Produkt-/Centpreisabgleich, andere Kästen, URL-Kodierung und unveränderten einzelnen Katalogabruf. Originalskript über VM mit ausschließlich synthetischer fetch-Funktion, kein Netz-/Anbieteraufruf. Unabhängiger enger Diff-/Testreview ohne Blocker. Vorhandenen Hype-Testworkflow um genau den Testschritt und den Client-Pfad ergänzt; keine neue Automation. Browserprüfung nutzt den tatsächlichen öffentlichen Kaufkastenausschnitt mit abgefangenen Antworten auf390/1440px; genaue Vorher-/Nachherzahlen, lokale Gesamt-CI-Grenze, echte CI und bestätigte Produktion im zugehörigen PR lesen.

Nutzen: eine wegen fehlendem Preis-/Lieferbeleg zurückgehaltene Checkout-Zuordnung bleibt auf Ratgeberseiten nach frischem Abgleich nicht versehentlich anklickbar. Finanzielle Wirkung und tatsächliche vermiedene Kaufabbrüche/Supportkosten nicht gemessen. Preise, öffentliche Katalog-/Stripe-State-Dateien, Checkoutkonten und geschützte Lieferfreigabe unverändert. Kein echter Checkout oder Download geöffnet, keine Kunden-/Social-/Kontoaktion. Die Lücken bei eigenen EN-Lieferquellen sowie den drei Mailangeboten bleiben offen; keine neuen Checkoutlinks einsetzen. Nächster konkreter Schritt: tatsächliche vollständige eigene Lieferquelle vor erneuter Freigabe prüfen.

## Shop-Export: Preisbeleg vor Übernahme eines gespeicherten Checkouts ·21.11.2026

Eigener Branch codex/stripe-preisabgleich-2111 vom frisch mit GitHub abgeglichenen main6adaec5e. Regeln, aktuelle Übergaben und offene PRs gelesen; abgeschlossene Liefer-/EN-Sperren bleiben erhalten. Konkreter Fehler rein mit Originalfunktion und Demo-Daten reproduziert: beworbene14EUR übernahmen trotz fehlendem API-Schlüssel einen gespeicherten Checkout für19EUR. Dieselbe falsche Zuordnung blieb nach gescheitertem Preis-/Währungsabgleich erhalten. Tatsächliche Käuferbetroffenheit unbekannt; kein aktueller abweichender kaufbarer Quellstand behauptet.

automation/stripe_sync.py prüft vor dem Export eines Kaufziels nun den bekannten Integer-Centbetrag und die Währung gegen den beworbenen Katalog. Fehlende/ungültige oder abweichende Belege ergeben ein leeres Kaufziel mit Warnung; gespeicherter Status und Produktkarte bleiben erhalten. Ein erfolgreicher vorhandener Abgleich kann seinen passenden neuen Link ausgeben. Geldbeträge mit Centanteil werden durch Integerformatierung exakt statt auf ganze Einheiten gerundet dargestellt; bestehende Preise werden nicht geändert. Kein neuer Anbieterzugriff, Wiederholungsversuch oder Workflow hinzugefügt. Die vorhandene Quality-Prüfung führt die erweiterte Testdatei bereits aus.

GEMESSEN: zwölf Testmethoden grün, einschließlich fehlendem Schlüssel/Preisbeleg, CHF/USD/EUR, sieben unterbrochenen Teilstufen, HTTP401/403/429/500, Erfolg und bestehenden Verfügbarkeitssperren. Acht bestehende Prüfbedingungen gegen ausschließlich lokalen Stripe-Demoserver ebenfalls grün. Neun neue Testmethoden gegen die alte Fassung erzeugen28 echte Assertion-Fehlschläge ohne Laufzeitfehler. Vollständiger Offline-Export beider Sprachkataloge ist gegenüber der alten Fassung identisch: alle53 bestehenden Kartenpreise und51 Kaufziele erhalten, inklusive zwei EN-Sperren; gespeicherter Status bytegleich. Dazugehörige Anbieterhelfer und Netzwerkfunktion waren im Offline-Erhaltstest verboten. Aktueller DE-Katalog enthält außerdem ein schon zuvor nicht kaufbares Angebot ohne gespeicherte Zuordnung; kein neuer Zahlungslink eingesetzt.

Unabhängiges Review ohne Blocker; HTTP-Fehlergegenprobe anschließend ergänzt. Syntax/Diff sauber, lokale Gesamt-CI und echte PR-Prüfungen im PR dokumentieren. Diese Änderung betrifft das Werkzeug des bestehenden nur manuell gestarteten Stripe-Shop-Ablaufs, keine ausgelieferten Webseitenassets. Ein echter Stripe-Schreiblauf ist durch diesen Auftrag nicht erlaubt und wurde nicht gestartet; ein Pages-Neubau allein würde die Stripe-Synchronisierung ebenfalls nicht ausführen. Merge-/Ausführungsstand im zugehörigen PR frisch lesen, keinen produktiven Sync behaupten. Reine öffentliche Laufzeitgegenprobe mit ungültiger Session lieferte400/«Ungültige Session.»; keine echte Session/Zahlung oder geschützte Datei angefragt.

Nutzen: verhindert widersprüchlichen beworbenen Preis/Checkout und möglichen Kaufabbruch oder Supportaufwand bei Quellenfehlern. Finanzielle Wirkung nicht gemessen. Nächster konkreter Schritt bleibt die vollständige eigene EN-Lieferquelle vor erneuter Freigabe; Stripe-Kontolinks der gesperrten Angebote separat entscheiden. Kein Kunde kontaktiert, keine Zahlung, Konto-/Secret-/Budgetänderung oder zusätzliche Automation.

## Englischen Verkaufsweg gegen falsche Spezialpakete absichern ·21.11.2026

Ertragslauf auf eigenem codex/en-bundle-suchpreis-2111 vom frisch mit GitHub abgeglichenen maina6a2f849. Regeln, aktuelle Übergaben und offene Arbeiten gelesen; PR3248/3249 erhalten. Konkreter neuer Lieferfehler: en-prompt-bibliothek verspricht100+Prompts, en-vorlagen-set40Vorlagen, aber EN-Katalog markierte beide nicht als eigenständig und hatte keine kuratierten englischen Quellpakete. Die echte Baufunktion erzeugte für beide erfolgreich nur das generische Fünf-Prompt-Paket. Beide waren außerdem im Branchenbundle enthalten. Rein mit Speicher-/Testattrappen reproduziert, keine echten geschützten Dateien oder Käuferdaten gelesen; tatsächliche Käufe/Falschlieferungen unbekannt.

Beide Spezialprodukte sind im eigenen Quellkatalog als standalone:true und available:false markiert, mit klarer fehlender englischer Quelle statt unbelegter Leistungszusage. Eigener Stripe-Export gibt kein Kaufziel aus und führt für gesperrte Produkte auch mit vorhandenem Schlüssel keine API-Aktion aus; gespeicherter Stripe-State, Titel und Preise bleiben erhalten. Kein Anbieter-Schreiblauf gestartet. Direkter Standardaufruf verweigert gesperrte Produkte; CLI und geschützter ZIP-Bau überspringen sie vor Einzel-/Bundlebau. Der gesperrte Inhalt wird nicht durch ein anderes Produkt ersetzt. Alte gesperrte Hash-Ausgaben werden erst nach erfolgreichem vollständigem Satz entfernt; bei anderem Baufehler bleibt der Altbestand. EN-Branchenbundle umfasst19 passende Branchen, beide Spezialprodukte sind ausgeschlossen. Quellverzeichnisse und bestehende öffentliche Build-Ausschlüsse unverändert.

EN-Shop behält22 Karten mit20 unveränderten übrigen Kaufangeboten. Beide betroffenen Karten sind ohne Kaufziel und mit klarem Quellhinweis auch bei hängendem JSON-Abruf. Eigene Suchdaten enthalten für sie keinen Offer und keine falsche100+/40-Zusage. Nach späterer eigener Quellenfreigabe kann die vorhandene Zuordnung wieder verwendet werden; fehlende Pflichtquelle würde weiter den Bau stoppen. Sichtbare Preise, externe Stripe-Kontolinks und Kontostatus nicht verändert. Diese Konto-Links sind ausdrücklich nicht deaktiviert: eine externe Kontopause benötigt eine separate Freigabe; vollständige eigene englische Lieferquellen fehlen weiterhin. Keine Rückerstattung, Kundenansprache oder echte Zahlung ausgelöst.

Zusätzlich belegter Bundle-Widerspruch: öffentliche EN-Suchdaten79EUR, eigener Shop39EUR. Frische vollständige Stripe-Leseantwort bestätigt aktiven3900-Cent-Link und inaktiven alten7900-Cent-Link inEUR. Suchgenerator gleicht Bundlebetrag/Währung/URL aus eigener EN-Quelle ab, entfernt nicht kaufbare Offers und erhält übrigen Produktumfang. Ungültige/uneindeutige Quelle stoppt vor Dateischreiben. --pruefen ist schreibfrei und umfasst jetzt en/shop.html. Bestehender Stripe-Shopworkflow übernimmt diese Datei im vorhandenen Status-/Commitpfad; kein neuer Auslöser/Takt oder Konto-/Preisvorgang.

GEMESSEN:32 Paket-/Shell-,20 Generator-/CLI- und3 Verfügbarkeitstestmethoden grün. Enthalten API-Verbot, Bestandsschutz, reversibles eigenes Kaufziel, Paket-/Bundleausschluss, Entfernen alter gesperrter ZIPs erst bei vollständigem Erfolg und Erhalt bei Fehlern. Drei ursprüngliche Preis-/CLI-Gegenproben gegen alte main: drei echte Assertionfehler, keine API-/Signaturfehler. Vier lokale Browserfälle390/1440px mit normalem/hängendem JSON-Abruf grün:22 Karten, zwei ohne jeglichen Kaufhref,20 andere Preise/Ziele unverändert, Bundle39EUR, gesperrte ohne Offer; keine JS-Fehler/Überbreite. Handybilder angesehen. Keine Kaufklicks oder externen Browserabrufe. Offline-Export mit verbotenen API-Helfern ausgeführt, kein echter Stripe-Schreibworkflow. Erweiterte Tests in bestehenden Quality-/Pre-deploy-Prüfungen, keine zusätzliche Automation. Echte CI, lokale Gesamt-CI-Grenze, Merge und bestätigte Auslieferung im PR lesen. Suchindexierung, vermiedene Käufe/Supportkosten und finanzielle Wirkung nicht gemessen.

Nächster konkreter Schritt: eigene vollständige englische Lieferquellen bereitstellen und vor erneuter Freigabe Inhalt/Zuordnung prüfen; vorhandene Stripe-Kontolinks separat entscheiden. Keine deutschen Inhalte, generischen Prompts oder fremden Zahlungslinks als englisches Spezialprodukt ausgeben. Die drei bisherigen Mailangebote bleiben ohne eigene Checkout-/Lieferzuordnung.

## Lieferpakete: Pflichtquelle statt falschem Branchen-Ersatz ·21.11.2026

Neuer Ertragslauf auf eigenem codex/kit-pflichtquelle-2111 vom frisch mit GitHub abgeglichenen main873558b. Aktuelle Regeln, Übergaben und offene Arbeiten gelesen; Studio-PR3248 und vorherige Shop-/Download-/Paketkorrekturen erhalten. Neuer Fehler: fehlte das kuratierte Verzeichnis eines standalone-Katalogprodukts, erzeugte build_product_pack.py stattdessen ein allgemeines Branchenkit und meldete Erfolg. Die technische ZIP-Prüfung akzeptierte diesen falschen Inhalt. Nur mit erfundenen Dateien/Originalfunktionen reproduziert, kein tatsächlicher Käuferschaden belegt. Alle zwölf aktuellen DE-Quellverzeichnisse für als eigenständig markierte Produkte sind anhand von Git-Metadaten vorhanden; keine echten geschützten Dateien oder Archive geprüft/ausgeliefert.

Produktbau-CLI und geschützter ZIP-Bau übergeben jetzt die eigenständige Produktart aus ihrem jeweils gewählten Katalog. Fehlende Quelle, Datei statt Verzeichnis oder materialisierter Inhalt ohne nichtleere Quelldatei brechen vor Generierung und Paketübernahme ab; ein automatisch ergänztes README ist kein Produkt. INHALT-Zusätze werden vor dieser Prüfung aufgelöst. Der bestehende Zwischenstand und der bisher freigegebene ZIP-Satz bleiben bei Baufehlern erhalten. Direkte Aufrufe ohne ausdrückliche Produktart lesen den passenden DE/EN-Katalog und verlangen genau einen Eintrag für das angefragte Produkt. Fehlende, defekte oder uneindeutige Zuordnung ist keine Erlaubnis für generischen Ersatz. Ausdrücklich als generisch eingeordnete Branchenkits bleiben möglich. Keine vollständige semantische Inhaltsprüfung behauptet; die Sperre folgt der deklarierten Produktart.

GEMESSEN:29 Paket-/Shelltestmethoden grün, darunter neue DE/EN-Fälle für fehlende/leere/Nullbyte-/falsche Quelle, leere Manifestausgabe, Bestandsschutz, unveränderte kuratierte Dateien/Zusätze, generische Kontrolle, Direktaufruf, ausdrücklich gewählten CLI-Katalog und geschützten ZIP-Bau mit echten Produktfunktionen. Acht neue Methoden gegen die alten Originalfunktionen:33 echte Assertion-Fehlschläge, keine Signatur-/Laufzeitfehler. Synthetische Daten/Salts und abgefangene Generierung, keine Anbieter-, Stripe- oder Modellaufrufe. Syntax/Diff grün, unabhängiges Review ohne Blocker. Vorhandener Quality-Check führt dieselbe erweiterte Testdatei bereits aus; keine neue Automation oder Frequenzänderung. Lokale Gesamt-CI und echte CI-/Bereitstellungsbelege im zugehörigen PR lesen. Der Produktions-Pushfilter ignoriert diese Werkzeugpfade; gegebenenfalls bestehenden Hauptseitenbau einmal mit einrichten=false ausführen und alle vier Einrichtungsschritte als übersprungen nachweisen. Keine Secrets/Konten ändern.

Nutzen: Ein bestehendes bezahltes Produkt wird bei Quellfehler nicht stillschweigend durch ein anderes Paket ersetzt; vermeidet mögliche Falschlieferung und Supportaufwand. Finanzielle Wirkung nicht gemessen. Preise, Kaufziele, Produktquellen und Zahlungs-/Downloadfreigabe bleiben unverändert. Eigene Checkout-/Lieferzuordnung der drei Mailangebote weiterhin offen; keinen unpassenden Zahlungslink einsetzen.

## KI-Studio: begrenzte Werkzeuganfrage und manuelle Wiederaufnahme ·21.11.2026

Ertragslauf vom frisch mit GitHub abgeglichenen main6de5d543 auf eigenem codex/studio-wiederaufnahme-2111. Aktuelle Regeln, Übergaben und offene PRs gelesen; abgeschlossene Shop-/Download-/Lizenzkorrekturen erhalten. Stripe-Lesezugriff für Abannews mit tatsächlicher Quellenantwort bestätigt:70 Zahlungslinks vollständig gelesen,53 bestehende deutsche/englische Shopziele aktiv und dem richtigen Produktschlüssel zugeordnet. Keine eigene passende Zuordnung für Notfall-Ordner, Sichtbarkeits-Audit-Workbook oder Sichtbarkeits-Paket gefunden; Monitor-Abo ist ein anderes Produkt. Keine Kontoänderung, kein Kauf oder Abruf von Kunden-/Umsatzdaten. Quellenbelege ausschließlich außerhalb des Repositorys. Dies belegt keine erfolgreiche Zahlung oder Lieferung.

Neuer Fehler im echten gemeinsamen Studio-Client: hängende Werkzeuganfragen sperrten den Knopf unbegrenzt. Zwölf Browser-Vorherfälle mit blockiertem Transport/JSON/Marktdaten auf390/1440px in DE/EN fehlerhaft, vier langsame Erfolgskontrollen grün. Die frühere Lizenzfrist behebt diesen getrennten Ausführungspfad nicht. Jetzt eine45-Sekundenfrist für die gesamte Werkzeugkette, über den vorhandenen Serverfristen für Lizenz/Modell. Alle sieben Werkzeuge geben das Abbruchsignal weiter; Promise.race umfasst den Antwortinhalt. Verspätete Antworten verändern keinen neuen Status, verspätete Marktdaten starten keinen Modell-POST. Timer/Arbeitsstatus werden bereinigt, Knopf und gespeicherte Eingaben bleiben nutzbar. Timeout sagt ausdrücklich: keine bestätigte Antwort, Verarbeitung kann bereits erfolgt sein, kein automatischer Retry. Manuelle Wiederholung bleibt eine bewusste neue Anfrage; kein serverseitiger Abschluss oder kostenloser Wiederholungsversuch behauptet. Status ist vorlesbar, Fehlermeldung bekommt keinen Ergebnis-Kopierknopf. Preise, Konten, Schlüsselprüfung und Serverbudgets unverändert.

GEMESSEN:190 neue Verhaltensprüfungen mit kompletter Client-JS grün; am alten Client68 grün/122 rot. Enthalten alle sieben Werkzeuge DE/EN, Transport-/Inhalts-/Marktfrist, gemeinsame Marktdaten-/Modellfrist, späte Antwort, unterbundener nachträglicher POST,33-Sekunden-Erfolg, manuelle Erholung, Fehlerstatus und synchrone Transportfehler.181 bestehende API-/Lizenz-,91 Download- und84 Engineprüfungen grün.16 Browserfälle nachher grün, keine JS-Fehler/Überbreite, Eingaben/Schlüssel erhalten; ausschließlich synthetische Antworten und virtuelle Zeit, keine echten Modellaufrufe. Unabhängiges Clientreview ohne Blocker. Vorhandenen Hype-Testworkflow um Clienttest/Studio-Pfade ergänzt, kein zusätzlicher Automat oder Takt. Echte CI, lokale Gesamt-CI-Grenze und bestätigte Bereitstellung im zugehörigen PR lesen. Nutzen: vorhandenes bezahltes Werkzeug bleibt nach Netzstörung wieder bedienbar und wiederholt potenziell kostenpflichtige Anfragen nicht automatisch. Finanzielle Wirkung nicht gemessen. Nächster Schritt: eigene Checkout-/geschützte Lieferzuordnung der drei Mailangebote entscheiden; keinen fremden Zahlungslink einsetzen.

## Shop: Kaufbutton und Leseposition beim Katalogabgleich erhalten ·17.11.2026

Ertragslauf auf eigenem codex/shop-kauffokus-1711 vom frisch mit GitHub abgeglichenen mainf576c0ba. Regeln, Übergaben und offene Arbeiten geprüft; Cockpit/Downloadkorrekturen bereits vorhanden. Neuer Browserbefund: eine verspätete Katalogantwort mit lediglich geänderter Beschreibung ersetzte alle Karten, verlor den fokussierten Kaufbutton und wiederholte den ursprünglichen Produktsprung. Vier Vorherfälle DE/EN bei390/1440px fehlerhaft: Sprünge9133/4630 beziehungsweise5142/2489px. Acht Kontrollen mit gleichem Katalog oderHTTP503 stabil. Preise und Kaufziele im Versuch unverändert, keine Checkouts geöffnet.

Beide Shopseiten erhalten beim Neuzeichnen den aktiven Link über Karten-ID und exakt gleiches href, mit preventScroll. Entfernte/geänderte Ziele werden nicht durch einen anderen Link ersetzt. Produkthervorhebung bleibt erhalten; automatischer Sprung nur beim ersten tatsächlich gefundenen Ziel und ohne bereits aktiven Shoplink. Ein anfangs fehlendes Ziel wird bei späterer Verfügbarkeit weiterhin angesteuert. Katalog, Preise, Zahlungs-/Lieferwege und Abruffrequenz unverändert.

GEMESSEN: zwölf Browser-Hauptfälle und sechs gezielte Randfälle grün;31 deutsche und22 englische Kartentitel/Preise/Kaufziele gegen vorhandene Kataloge verglichen. Keine JS-Fehler/Überbreite in den Hauptfällen. Sieben bestehende Katalogregressionen sowie Konsistenz- und Syntaxprüfung grün; unabhängiges Diffreview ohne Blocker. Randprüfung berücksichtigt den vorhandenen24px-Scrollrand. Nur lokale synthetische Antwortänderungen, keine Käufe oder geschützten Downloads. Echte CI und bestätigte Bereitstellung im zugehörigen PR. Nutzen: Kaufbedienung bleibt beim Nachladen erreichbar; finanzielle Wirkung nicht gemessen. Eigene Checkout-/Lieferzuordnungen der Mailangebote weiterhin offen.


## Claude: Kachel-Fix nachgemessen, CJ «edel und teuer» gemessen ·17.11.2026 nachts
- **Kategorieseiten:** 742 von 742 Menü-Seiten nach dem Fix live gemessen und in Ordnung; die 22 Funde der ersten Prüferrunde sind abgeglichen (12 behoben, 4 teilweise, 3 Menü, 3 kleine Code-Kandidaten, nichts davon eingespielt). Details: `dropship/kategorie-kacheln-1611/README.md` «Nachprüfung 17.11.», Hinweise an dich: `dropship/CODEX-EMPFANG-1611.md` (Pfeil bei grosser Schrift, Kachelbilder).
- **CJ:** Preisbänder, edle Kandidaten und Frachtmessung CN nach CH: `dropship/cj-edel-teuer-1711/README.md`. Kein Shop-Schreibzugriff. Der Besitzer entscheidet über einen kleinen Test (5 bis 8 Entwürfe plus Muster).
- Offene Fragen an den Besitzer: Edel-Test, Menü bereinigen, personalisierter Schmuck auf Entwurf, Handy-Kacheln.

## Business-Cockpit: eindeutige Lizenzfreigabe und Wiederaufnahme ·17.11.2026

Ertragslauf vom frisch mit GitHub abgeglichenen main54b8dada auf eigenem codex/verkaufsblocker-1711. Aktuelle Regeln, Übergaben, Claude-Zuständigkeiten und offene PRs geprüft. Die fertigen Studio-/Downloadkorrekturen sind erhalten. Neuer Fehler im getrennten Cockpit-Client: HTTP500 mit valid=true und HTTP200 mit valid als Text false schalteten Pro frei; blockierter Transport hielt den Knopf dauerhaft auf Prüfe. Sechs lokale Browser-Vorherfälle390/1440px und30 rote neue Testbedingungen bestätigen das. Keine echte Lizenz oder Zahlung verwendet.

Cockpit verlangt nun HTTP-Erfolg und boolesche eindeutige Freigabe. Eine gemeinsame15-Sekundenfrist umfasst Transport/Antwortinhalt mit Abort und Promise.race. Störungen erklären manuelle Wiederprüfung ohne Neukauf; Schlüssel/gespeicherte Daten bleiben erhalten, Knopf wird entsperrt. Verspätete Antwort gibt nicht frei, kein automatischer Retry. Status als Live-Region lesbar. Vorhandener Serviceworker von Cachev3 aufv4: installierte Fassungen bekommen beim nächsten erfolgreichen Worker-Update die korrigierte App; Browser-Updatezeit nicht garantiert. Nur alte eigene Caches werden entfernt, Lizenz-POST bleibt im Netz. Preise, Kaufziele, Backend/Lizenz-/Tierregeln unverändert.

GEMESSEN:181 gemeinsame API-/Lizenzprüfungen,91 Download- und84 Engineprüfungen grün. Neue Prüfungen enthalten Transport-/Inhaltsfrist, späte Antwort, manuelle Wiederaufnahme und Offline-Cache-Update ausv3 unter Erhalt fremder Caches. Sechs Browser-Nachherfälle390/1440px grün, kein JS-Fehler/Überlauf, Handyscreenshot angesehen. Nur lokale Demoantworten und virtuelle Testzeit. Bestehender Hype-Testworkflow um Cockpit-Pfadfilter erweitert; kein neuer Automat/Takt. Echte CI, Merge und bestätigte Bereitstellung im zugehörigen PR lesen. Lokale Gesamt-CI und ihre Grenzen ebenfalls dort. Finanzielle Wirkung nicht gemessen; Nutzen: bezahlter Zugang bleibt bei Netzstörung erneut prüfbar, weniger irreführende Freigaben/Supportwege. Eigene Checkout-/Lieferzuordnungen der Mailangebote bleiben offen.


## Claude: Kategorieseiten R266–R268 voll geprüft, Kachel-Fix live ·16.11.2026 nachts

Codex' Abschnitte `lx-collection-welten` und `lx-collection-details` lasen im Menü nur `collection_link`. Die meisten Hauptpunkte sind aber HTTP-Links. Darum hatten 34 Übersichtsseiten keine Kacheln (z. B. `damen-mode`, `fur-ihn`) und viele Blattseiten keine Nachbarn.

Seit 22:05 UTC ist das behoben (neues Snippet `lx-menu-knoten`). Pfad und JSON-LD sind unverändert. Ab 5 Kacheln zeigt die Seite 4 und einen Knopf «Alle N Kategorien anzeigen».

Codex bitte vom heutigen Live-Stand ausgehen. Details, Rücknahme und Prüfwerkzeug: `dropship/CODEX-EMPFANG-1611.md` (Abschnitt «Kategorieseiten») und `dropship/kategorie-kacheln-1611/README.md`.

## Claude: ABAN-Papierbot empfangen und geprüft, noch nicht startklar ·16.11.2026

Empfang der Drive-Übergabe `CLAUDE-CODE-BOT-AKTUELL.md` (Stand 17:55 UTC) bestätigt. Besitzer (Auswahlfrage): «Prüfen und ins Repo».

GEMESSEN (Claude, 16.11. abends):
- Prüfsummen: ZIP `5954af99…6ded` (1 300 133 Byte) und Bootstrap `d623973f…4611` gleich Übergabe und SHA-Datei. Starter `0d1841a3…7153`. Starter und Bootstrap im Patch byteweise gleich den Drive-Dateien.
- Tests aus dem Paket: Bootstrap 12 von 12, Dienst-Suite (dauerstart, drive_control, remote_analysis, cloud_init, more_coins, autobot, diagnose) 99 von 99, Entscheidungsanzeige 14 von 14, die zwei Browser-Prüfungen grün. Nicht gelaufen: die Tests von `tools/trading/cloud` (Ordner fehlt im Repo).
- Mutationsprobe Bootstrap: 5 von 9 erkannt. Ungetestet sind Root-Prüfung und Konfig-Rechte in `main()`, die Liste der erlaubten Dateien und die Präfixprüfung.
- Unabhängiger Prüfer (Opus): Sicherheit gut. Nur `127.0.0.1:8781` mit Host-, Origin- und Token-Prüfung, kein Pfad zu Orders, Transfers oder Schlüsseln, nichts an `/opt/abannews`. Trotzdem nicht starten, bevor die zwei Blocker behoben sind.

**Blocker, vor dem Start beheben:**
1. Der Starter läuft als root ohne eigene Prüfung. Die SHA256 des Starters in den Befehl nehmen (`sha256sum -c` vor `bash`) und Anleitung und Übergabe damit nachführen.
2. Der Marktscan beim Erststart scheitert. `exchangeInfo` hat 17 818 855 Byte (von Claude gemessen am 16.11.), die Grenze in `daytrading_markets.py` (`_get`) liegt bei 16 MiB. `daytrading_cloud_init.py` fängt den Fehler, startet nur BTC und ETH und pausiert. Der Installer meldet trotzdem Erfolg, und die vorhandene Datenbank verhindert jede spätere Erstinitialisierung. Fix: `exchangeInfo?symbols=[…]` (laut Prüfer 98 914 Byte, 20 von 20 TRADING). Im Installer zusätzlich `desiredRunning`, `continuousAnalysis`, die Marktzahl und einen leeren `error` verlangen.

**Wichtig, im selben neuen Paket:**
3. Jeder Schritt startet Node und schreibt den ganzen Zustand mit fsync neu, ohne Grenzen in der Dienstdatei. Offline-Messung des Prüfers: 12 Märkte brauchen rund 19 % eines Kerns, bei vollem Handelsbuch bis 15 s je Zyklus. Die Schreiblast schätzt er auf Terabyte je Tag (auf dem Server nicht gemessen). Sofort in die Dienstdatei: `CPUQuota=50%`, `MemoryMax=768M`, `IOWeight=10`, `Nice=10`, `TasksMax=64`. Danach nur bei Änderung speichern, die Handelsliste in eine eigene Tabelle legen, WAL nutzen.
4. Bei grossem Buch sind die Kurse vor dem Schritt `bars` älter als 10 s, daraus entsteht eine Fehlerschleife. Den Kurs direkt vor jedem Schritt holen.
5. Die Erstinitialisierung ist nicht atomar: in eine temporäre Datei schreiben und erst nach `full-paper` umbenennen.

**Klein:**
- Broker- und Live-Module (`pilot2_live.py` und andere) liegen ungenutzt im Serverpaket. Besser das Paket nach einer Positivliste bauen.
- Das Steuer-Token ist für alle lokalen Prozesse lesbar.
- Kein Socket-Timeout im Server.
- `python3 -s` fehlt, die systemd-Härtung lässt sich erweitern.
- Keine Rücknahme bei einem gescheiterten Update.
- Den Node-Pfad mit `realpath` prüfen und `{"type":"module"}` mitliefern.
- Die Rechte von `/run/aban-backup` prüfen.
- Das Journal wächst ohne Grenze.

**Repo:** Der Patch `fcb7781` (4 Commits, Basis `f095f42`) geht auf `main` nicht auf. 111 der 211 Programmdateien und `tools/trading/cloud/` fehlen in `main`, und der Zweig `codex/einfach-daytrading` liegt nicht auf GitHub. **Bitte den Zweig pushen oder als PR nach `main` stellen.** Claude prüft ihn dann und merged. Bis dahin kommt nichts aus dem Patch nach `main`.

**Besitzer:** Den Starter vorerst NICHT ausführen. Nach dem Neubau prüft Claude die neuen Prüfsummen erneut und nennt den Befehl mit Starter-Prüfsumme.
## Spiele abgeschlossen und live: Neon Flug und Lebenspfad-Figur ·16.11.2026

Besitzerauftrag «mach die2 fertig», danach «teile dann memory» abgeschlossen. Zuletzt «token sparen»: keine neuen Erweiterungen. Kanonische vollständige Übergabe: `spiele-dev/CLAUDE-SPIELE-AKTUELL.md`. Ältere Pausen-/WIP-Abschnitte unten sind Historie; keine Patches erneut anwenden.

Neon Flug PR3217: Mergee023cc01f, Hauptseitenlauf43929567774 erfolgreich,14/14 normale öffentliche HTTPS-Prüfungen. Höhensteuerung/Touch, verschwindende Ringe, Belohnungen und optionales Schießen;66 Node+90 Browserbedingungen grün. Lebenspfad-Figur PR3218: Mergee93f2930e, Hauptseitenlauf43932279011 erfolgreich,11/11 HTTPS-Prüfungen. Gewählte kleine niedliche Figur, großer Kopf, passende Familie.71 Browserbedingungen,9 GLBs,5 Layoutgrößen/7 Stand-/Emotefixtures bestanden;26 Replaypunkte/Endzustand/31 RNG unverändert. Beide Releases mit jeweils sechs relevanten echten CI-Prüfungen grün und vier übersprungenen Einrichtungsschritten.

Dauerhafte Belege: `spiele-dev/neon-flug/belege-v4/` und `spiele-dev/lebenspfad/belege-figur-neu/VEROEFFENTLICHUNG.md`. Keine öffentliche Internet-/NAT-/Handy-FPS-Zusage; lokale Gesamt-CI durch read-only HOME blockiert, echte GitHub-CI getrennt grün. Keine neue Higgsfield-Ausführung. Traumhaus unverändert vom anderen Bearbeiter integriert. Keine Shop-/Social-/Konto-/Secret-Aktion. Agenten beendet; Claude-Empfang unbekannt.

## Neon Flug: vier Richtungen, Ringe und Schießmodus ·16.11.2026

Besitzer wollte mehr Animation, verschwindende Sammelringe, Belohnungen, Neon-Schießen und ausdrücklich «hoch runter auch». Umgesetzt: echte X/Y-Steuerung perWASD/Pfeilen/Touchstick mit Koop/Kollisionen, einmalige Ringwertung und Entfernung in beiden Renderern, begrenzte Trails/Partikel,60-Sekunden-Drohnenmodus innerhalb derselben Spielkarte, Wärme/Cooldown und einmalige XP-Abrechnung. Klassische Kampagne bleibt Standard; Protokoll/Räumev4, mp.js unverändert. Bei Quota bleiben XP/Claims innerhalb der Sitzung erhalten, verspätete Locks überschreiben keine neue Runde.

GEMESSEN66 Node+90 Browser-/Rendererbedingungen grün: echte Tastatur/Touch, lokales WebRTC zwischen zwei Fenstern, Ring-Pixelgegenproben, drei HUD-Formate, Höhenränder/3D und Speicherfehler. Korrekte3D-/HUD-Bilder angesehen; Testfinale beschleunigt. Canvas-Kurzprobe41,5–45,1rAF/s, Simulationszeit korrekt; keine physische Handy-/Internet-Koop-/WebGL-FPS-Zusage. HTML/Syntax/Diff sauber, Gesamt-CI vor Start durch read-only HOME blockiert. Quellen+Belege gesichert, echte PR-CI/Veröffentlichung folgen. Kanonisch `spiele-dev/neon-flug/WEITERARBEIT.md` und `PRUEFUNG-v4.json`.

Bereits LIVE: Mix Arena PR3213, Merge78f14f5fb, Hauptseitenlauf43924427755,42/42 normale HTTPS-Prüfungen; Lebenspfad-Atmosphäre/eigeneObjekte PR3214, Mergee6cb01125, Lauf43925206449,9/9 HTTPS-Prüfungen. Je sechs relevante CI-Prüfungen grün, vier Einrichtungsschritte übersprungen; Releasebelege in den jeweiligen Belegordnern. Neuer Besitzerentscheid zur Lebenspfad-Figur: **klein/niedlich, großer Kopf, kompakter Körper, verspielt**. Umsetzung getrennt auf `codex/lebenspfad-figur-neu`, noch nicht live. Fortlaufend `spiele-dev/CLAUDE-SPIELE-AKTUELL.md`. Traumhaus bleibt fremde Sitzung; keine Shop-/Social-/Konto-/Secret-Aktionen.

## Büro: mehr Arbeitsinhalt und räumliche Details ·16.11.2026

Besitzerauftrag «verbessere mehr inhalt und 3d optik». Eigener Branch codex/buero-inhalt-atmosphaere von mainab10d8f, vor Dokumentation auf maine6cb011 vorgezogen. Regeln, Übergaben und offene Arbeiten abgeglichen; parallele Spiele-/Shop-Arbeit bleibt erhalten. Design23 zählt die geladenen Arbeitsstände in vier getrennten Gruppen: gemeldet, prüfen, veraltet, ohne Messzeit. Filter und Verteilungsbalken helfen, offene Arbeit zu finden. Das vollständige Zentraljournal erhält auch undatierte Einträge und erfolgreiche Läufe mit noch offenem Ergebnis. Karten zeigen den übermittelten nächsten Schritt sowie aufklappbare Quelle/Messzeit als Klartext.

Vorher lokal nachgestellt: geöffnete Quellenangabe blieb beim Neuzeichnen offen, verlor aber den Tastaturfokus. Jetzt bleiben Filterfokus, Quellenfokus und offene Angaben erhalten. Screenshot-Gegenprobe: sieben neu erzeugte Namensschilder waren vor dem nächsten Renderbild über dem geöffneten Monitor sichtbar; die gesamte Beschriftungsebene bleibt dort nun unmittelbar verborgen und kehrt mit der Raumansicht zurück. Statische Wandfelder/Medienmöbel, Kabelwannen, Zentralbank und Holzbänke ergänzen das vorhandene Netz. Keine neuen Modelle, Netzquellen, Bewegungen, Automationen oder Frequenzen; keine privaten Daten im Repository. Campus-, Shop- und Entwicklungsansicht als echte lokale WebGL-Bilder geprüft. Die bestehende Higgsfield-Revision5 wird durch diesen nativen Web-Durchgang nicht geändert.

GEMESSEN:17 Modell-,21 Bot- und44 Bauprüfungen sowie31/31 Bau-Mutationen grün. Synthetische Browserdaten unter tools/buero/pruefung/monitorinhalt.json; panorama.py --inhalt verlangt diese sechs Einträge und prüft Filter, Klartext, Fokus sowie die bestehende Monitor-/Vollbildbedienung auf390/1440px. Vollständige Browser-, echte CI- und Bereitstellungsbelege im zugehörigen PR; Software-WebGL ist kein physischer Handy-Leistungsnachweis. Finanzielle Wirkung nicht gemessen. Nutzen: Prüfbedarf und belegte nächste Schritte schneller erkennen.

Claude: vollständigen Drei-Seiten-Bau inklusive kb-stil.css übernehmen, nicht die rohe seite.html. Vorhandene Dateien/Versionen frisch lesen, private Datensätze, Benutzereingaben und Messzeiten erhalten, atomar mit Versionsbedingungen übertragen und rücklesen. Neue private Bereitstellung erst nach Quittung behaupten. Öffentliche Web-Bereitstellung separat nachweisen.

## Spiele: auf Besitzerwunsch sichern und pausieren ·16.11.2026

Letzter Auftrag «langsam speichern alles und token sparen». Mix Arena PR3213 und Lebenspfad-Atmosphäre PR3214 sind live/öffentlich geprüft. Neonv4 ist als DraftPR3217 gepusht,66 Node+90 Browserbedingungen bestanden, noch nicht gemergt/live. Neue Lebenspfad-Figur: Besitzer wählte **klein/niedlich, großer Kopf, kompakter Körper, verspielt**. Geometriemodul, lokale HTML-Integration, Portraitprobe und Vorher-/Entwurfbilder sind im Branch `codex/lebenspfad-figur-neu` gesichert; vollständige Bild-/Alters-/Gameplayprüfung fehlt, nicht veröffentlichen. Agenten beendet. Weiterarbeiten anhand `spiele-dev/CLAUDE-SPIELE-AKTUELL.md` und `spiele-dev/lebenspfad/FIGUR-NEU.md`; nichts erneut blind anwenden. Keine neuen Erweiterungen während der Pause.


## Lebenspfad: Atmosphäre und eigene Objekte ·16.11.2026

Besitzerauftrag mit bestehender Live-Freigabe: acht abgestimmte Licht-/Himmelspaletten, korrekt kodierter Nebel, zwei feste Bergzüge und drei selbst modellierte Blender-GLBs. Willkommenstor am Start, Erinnerungsplatz im Familienkapitel, Sternwarte im Lebensabend; sichere Terrainplätze, auch mobil im Bild. Drei Assets zusammen254.156Bytes, fünf Materialien je Modell. Higgsfield-Anschluss hier nicht verfügbar; lokal mit Blender4.3.2 erzeugt, reproduzierbares bpy-Rezept und geprüfter Reimport liegen bei.

GEMESSEN: acht neue Geometrie-/Atmosphärengruppen und bestehende Terrain/Pfad/Ufer/Batching-Prüfungen grün;16 Kapitelansichten,25 geladene Modellgruppen, fünf HUD-Größen/sieben Standfixtures und Schattenprofil bestanden. Nebel-Horizont-Pixelabweichung0, bewusst falsche Kodierung rot. Replay26 Hashes/Vollzustand/31 RNG-Aufrufe unverändert. Startbild Desktop120→124 Zeichenaufrufe,21.068→23.126 Dreiecke; keine isolierte FPS-/Handy-Zusage. Dateien, echte Bilder und Grenzen: `spiele-dev/lebenspfad/ATMOSPHAERE.md`, `eigene-objekte/README.md`. Implementierung gesichert; echte PR-CI/Deploy/öffentliche Prüfung noch ausstehend. Lokale Gesamt-CI scheitert an read-only HOME. Traumhaus unverändert übernommen. Neon-Flug-Folgeauftrag läuft separat; keine Shop-/Social-/Konto-/Secret-Aktion.


## Mix Arena und neue Spiele-Folgeaufträge ·16.11.2026

Besitzer: «verbessere mehr alles wie ein komplettes spiel» und fortlaufend fürClaudeCode sichern. Minispiele-Mix wird Mix Arena: Figurenwahl, Kategorienmix, konkrete Steuerkarten, Countdown, gemeinsame Rundenkarte, XP/Level/Erfolge, Revanche mit gleicher Reihenfolge, Migration und atomare Run-/Profilspeicherung. Unterbrechen startet aktuelle Runde ungewertet neu; alte Punkte bleiben. Grundstand auf `codex/minispiele-komplettes-spiel` regelmäßig gesichert.194 Node-,24 Arena-,139 Einbettungs-,7 Recovery- und17 Arcadebedingungen am versionierten Abschlussstand grün; neun Querformatkorrekturen mit echten Randfeld-/Touch-Eingaben bestätigt. Veröffentlichung/Endnachweise im PR, kanonisch `spiele-dev/minispiele-mix/WEITERARBEIT.md`.

Weitere ausdrückliche Aufträge parallel: Lebenspfad mit eigener Atmosphäre und passenden selbstgebauten Objekten (`codex/lebenspfad-atmosphaere`); direkter Higgsfield-Anschluss fehlt hier, lokales Blender baut GLB-Vorlagen. Neon Flug: eingesammelte Ringe sichtbar entfernen, mehr Animation/Belohnungen, freie Oben-/Unten-Steuerung und zusätzlicher Neon-Schießen-Modus (`codex/neon-flug-ringe-belohnung`). Diese beiden Erweiterungen sind noch in Arbeit, nicht als live behaupten. Traumhaus bleibt beim anderen Bearbeiter. Keine Shop-/Social-/Kontoeingriffe.

## Minispiele-Mix: gemeinsame Rundenwertung ·16.11.2026

Besitzerwahl: «Ein Rundenspiel – mehrere Minispiele nacheinander». `/minispiele/` bietet jetzt 3/5/7 verschiedene Disziplinen aus 20, Namen, gemeinsame Rundenwertung und Gesamtsieger. Sieg3, Remis je1, Abbruch0; lokales Zwei-Personen-Spiel an einem Gerät. Reload erhält den Zwischenstand; laufende Runde beginnt ungewertet neu. Ergebnisannahme prüft Fenster/Ursprung/Disziplin/Rundenschlüssel und zählt einmal. Einzelspiele und Lebenspfad unverändert spielbar. Arcade: vier sichtbare Hauptkarten, neun weitere aufklappbar; Traumhaus-Code und Hero nicht angefasst.

GEMESSEN:134 Node-Prüfungen,17 Mix-Browserbedingungen mit drei wirklich erspielten Ergebnissen und17 Übersichtsbedingungen grün; drei Bildschirmgrößen ohne Überlauf. Zeitsteuerung/VM-Spielstände ausdrücklich Fixtures, keine reale Handy-FPS- oder Internet-Koop-Messung. Details/Belege: `spiele-dev/minispiele-mix/README.md`. Gesamt-CI lokal durch schreibgeschütztes HOME blockiert; echte CI und öffentliche Bereitstellung im zugehörigen PR. Bestehende Live-Freigabe gilt; kein Shop-/Social-/Secret-Eingriff.

## Monitorzentrale: direkte Auswahl und nutzbares Vollbild ·16.11.2026

Folgeauftrag «verbessere», eigener Branch codex/buero-monitor-navigation von main74bf01d. Aktuelle Regeln, Übergaben und offene Büro-PRs gelesen; keine offene Änderung an den Büro-Quellen. Design22: direkter Wechsel Zentral + sieben Räume über bestehendes monitor:-Kommando. Pfeile/Auswahl bleiben synchron; Fokus bleibt beim Bedienelement statt nach jedem Wechsel auf Zurück zu springen. Bot-Aktionen nur im Krypto-Monitor. Messstand über den Textkarten, Schweizer Büro-Uhr getrennt darunter; Daten/Quellen/Abfragen bleiben erhalten.

Vorher-Browser390×844 mit lokalen Prüfdaten: Bühne0px, letzte Karte bis946,95px, Inhalt1065px bei sichtbarem Überlauf und gesperrtem Dokument-Scrollen. Jetzt gesamter Vollbild-Monitor scrollbar, Bühne mindestens150px. Erweiterter bestehender panorama.py:390/1440, acht Ziele, Fokus/Pfeile, Kamera-Rückkehr, Escape, natives Vollbild plus CSS-Fallback, letzte Karte erreichbar, Bot-Endpunkt einmal abgefangen auch nach Wiederbesuch, Daten unverändert, kein Überlauf/JS-Fehler. Browserbilder ausserhalb Git angesehen.44 Bauprüfungen,31/31 vorhandene Mutationen,21 Botprüfungen und vollständiger Modell-/öffentlicher Bau grün. Drei-Seiten-Browserprüfung und echte PR-/Deploymentbelege im zugehörigen PR. Keine reale Handy-Leistungs- oder Ertragsmessung.

Claude: vollständigen neuen Drei-Seiten-Bau mit aktuellem HTML, kb-stil.css, 3D-Code, Modellpaketen und Geldmanager übernehmen; keine Rohdatei als index.html. Vorher vorhandene Dateien/Versionen frisch lesen, private Änderungen/Eingaben/Messzeiten/Datensätze erhalten, atomar mit Versionsbedingungen übertragen, danach rücklesen. Ohne neue Quittung keine private Bereitstellung behaupten. Higgsfield-Gestaltung bleibt die zuvor bestätigte private Revision5; diese Bedienungsänderung erfordert keine neue Szene.


## Arcade: neun eigene Spielkerne ·16.11.2026

Besitzerauftrag: «Traumhaus macht schon jemand», «du machst alles andere bis jedes Spiel einzigartig ist»; bestehende Freigabe «mach alles live». Traumhaus-Code und Hauptspiel-Hero bleiben beim anderen Bearbeiter. Inventar:31 andere aktive Spiele, vier alte Weiterleitungen nicht doppelt zählen. Neun Spiele überarbeitet: Prisma Rallye (Pol-/Spur-Kombination, Energie, Ziel/Medaille), Lichtschienen (Gleitfahrt/Team-Impulse), Lichterpremiere (vier Regie-Fahrten), Nexus-Wacht (Reaktor/Reparatur/Verteidigung), drei Kolossprüfungen, Rhythmus-Tipp-Duell, Schalt-Rennen, Ausdauer-Tauziehen und Turm-Präzisionsentscheid.22 bereits verschiedene Spielkerne erhalten, keine weltweite Neuheit klassischer Regeln behaupten. Fünf Direktstarts im Hub; Jump bleibt lokaler Koop. Neue Online-Protokolle park-premiere1, survivor-reactor1 und dungeon-trials1 trennen alte Tabs sicher ab; gemeinsames mp.js unverändert.

Prüfung und Rohbelege: spiele-dev/arcade-einzigartig/README.md und dort verlinkte Einzelberichte. Kontrollierte Positionen/Zeitabschnitte sind jeweils als Fixtures beschrieben. Natives lokales WebRTC ist kein Internet-/NAT-Beleg; Software-WebGL kein physischer Handy-FPS-Nachweis. Lokale Gesamt-CI scheitert vor Start an schreibgeschütztem HOME; echte PR-CI und Bereitstellung separat im zugehörigen PR belegen. Kein Shop-/Social-/Konto-/Secret-Eingriff.

## Büro-Galerie, Lichtwahl und lesbare Monitore ·16.11.2026

Besitzerauftrag: bestehende Büro-Webseite mit Higgsfield umfassend verfeinern. Eigener Branch codex/buero-panorama von mainbe9508c; Regeln, Übergaben und offene PRs gelesen. Keine parallele Shop-/Social-Arbeit. Design21: drei manuelle Lichtstimmungen (Tageslicht/Galerie/Abend), warme Eiche im Chefbüro, gemeinsame statische Akustiklamellen hinter dem Zentralmonitor und ruhigere Bedienflächen. Monitormeldungen stehen jetzt auch auf Desktop sichtbar in lesbaren Karten; Quelle, Messstand, Fehler-/Unbekanntzustände aus vorhandenen Daten bleiben erhalten. Keine neue Datenquelle, Netzabfrage, Bewegung, Automation oder Kontozuordnung.

Der private Drei-Seiten-Bauer lagert den vollständigen Büro-Stil als kb-stil.css aus; index.html bleibt als Dokument rund191KB statt nahe250KB. Gerüst, Skripte, Offene Punkte und Suchanfragen bleiben erhalten.44 Bauprüfungen inklusive vollständiger Rekonstruktion,31/31 vorhandene Bau-Mutanten und86 Prüfungen des vorhandenen Drei-Seiten-Browsertests grün. Chromium wurde lokal über abgefangene HTTP-Pfade statt gesperrter file-URLs gestartet; alle externen Abrufe blockiert.21 Bot-Modelltests unverändert grün. Neuer wiederholbarer Browserlauf tools/buero/pruefung/panorama.py prüft tatsächliche Renderer-Lichtwerte, sichtbare Auswahl, Monitor/Rückkehr, lesbare Karten, ungültige Lichtwahl, unveränderte Zeilen und Überbreite bei390/1440px; Bilder nur ausserhalb Git. Keine echte Handy-Leistungszusage.

Private bestehende Higgsfield-Szene: Revision5 tatsächlich gespeichert, Gesamtbild960×720 und Detail800×600 gerendert, heruntergeladen und visuell geprüft; genaue Revision gezeigt.61 instanzierte Lamellen, vier Tastatur-/Maus-/Leuchtenplätze, Handläufe und prozedurale Eiche; vorhandene Kamera, Grundraum und Kennzeichnung KEINE LIVE-KONTODATEN erhalten. Keine fehlenden Bildtexturen, drei exportierbare Sun/Point-Lichter. Code unter tools/buero/3d/higgsfield/05_galerie_feinschliff.py, private Projektkennung/Renderbelege ausserhalb Git. Maserung ist Blender-Render, keine zugesagte GLB-/Web-Übernahme; Webansicht ist weiter eigene Engine. Keine kostenpflichtige Bild-/Video-Generierung.

Privater Claude-Upload bleibt Claude zugeordnet: kompletten Drei-Seiten-Bau mit kb-stil.css und allen aktuellen Darstellungsdateien übernehmen; bestehende Datensätze/Eingaben/Messstände erhalten. Vorher Dateien und Versionen frisch lesen, Stile vor index.html, atomar mit Versionsbedingungen, danach rücklesen. Private Revision20 ist durch frühere Quittung bestätigt; Revision21 erst nach neuer Quittung behaupten. Echte PR-Prüfungen, Produktionslauf und öffentliche Gegenprobe im zugehörigen PR nachweisen. Finanzielle Wirkung nicht gemessen; Nutzen ist schnellere Lesbarkeit und Bedienung vorhandener Arbeitsstände.


## Englische Kit-Rückkehr: Freigabe und Wiederaufnahme abgesichert ·16.11.2026

Ertragslauf von maindccf212 auf eigenem codex/en-download-wiederaufnahme. Regeln, neue Übergaben, Arbeitsteilung, aktuellen Claude-Tagesauftrag und offene PRs gelesen; kein Eingriff in LuxeStyle/Metricool/Editor/Merchant. Deutsche bereits abgesicherte Rückkehrseite bleibt unverändert. Konkrete EN-Fehler in sechs lokalen Browser-Vorherfällen390/1440px reproduziert: HTTP500 mit scheinbarer Erfolgsantwort zeigt Link; ok als Zeichenkette false zeigt Link; hängender Abruf bleibt nach16 virtuellen Sekunden ohne Wiederprüfung. Kein tatsächlicher Käufer-/Umsatzschaden belegt und kein Kauf/geschützter Download.

EN-Seite verlangt jetzt HTTP-Erfolg, exakt boolesch ok=true und vorhandenes Kit-Hashpfadmuster. Gemeinsame15-Sekunden-Frist für Abruf/Inhalt mit Abort; Fehler/Fristende erlaubt manuelle Wiederprüfung, keine automatische Wiederholung. Fehlende/defekte Kennung löst keinen API-Aufruf aus und nennt ursprünglichen Rückkehrlink/Support statt erneuten Kauf. Meldungen als Klartext und eigener englischer Fehlertext; keine Anbieter-Markups übernommen. Überschrift behauptet keinen unbestätigten Kauf; Status ist zugänglich. Aufklappbare englische ZIP-Starthilfe zum Finden/Entpacken/Anleitungsstart ergänzt. API, Zahlungs-/Produktzuordnung, Preise, Links, Salt, geschützte Dateien und Automationsfrequenzen unverändert.

GEMESSEN: bestehende Downloadregression prüft nun DE und EN;91 Prüfungen grün. Erweiterte Suite am alten EN-Code zuerst rot. Enthält Netz-/Inhaltsfrist, späte Antwort nach Wiederaufnahme, HTTP-Widersprüche, nicht-boolesches ok, fremde URL, sichere Fehlertexte und defekte Kennungen.14 Playwright-Fälle390/1440px mit Demoantworten/virtueller Zeit grün: Fehler/Frist/Wiederprüfung/Erfolg, keine Überbreite/JS-Fehler, Tastaturhilfe. Handybild angesehen. Vorhandener hype-filter-test.yml führt diese Datei bereits aus; kein neuer Workflow. Echte CI-/Merge-/Deploymentbelege im zugehörigen PR prüfen. Erwarteter Nutzen: fehlgeschlagene Prüfungen führen nicht zu falscher Downloadfreigabe oder unnötigem Doppelkauf; finanzielle Wirkung nicht gemessen. Nächster konkreter Schritt: bestehende eigene Checkout-/Lieferzuordnung der noch per Mail angefragten Angebote lesend abgleichen, ohne Preise/Links zu erfinden.

## Neon Wildnis: Grafik, Bedienung und gemeinsame Welt ·16.11.2026

Folgeauftrag «weiter andere spiele verbessern», bestehende Spiele-Veröffentlichung freigegeben. Neue dezente Bodenmaterialien, abgestimmtes Licht, feste Beete/Zäune, statische räumliche Instanzen und Lichtbudget; gespeicherte Grafikprofile und kein schweres Weltzeichnen hinter Pause/Karte/Station. Nachgestellt und behoben: veraltete Schnell-Suche überschreibt privaten Raum, Rolle während offener Karte, nicht erreichbare Baurezepte und verschiedene Koop-Weltgeneratoren auf Desktop/Touch. Gemeinsame Welten jetzt geräteunabhängig; worldFull erhält deren Solo-Fortsetzung, Online-Läufe überschreiben weiterhin keinen Solo-Save.

GEMESSEN:17 Three-r128-Modulgruppen,13 Bedienungsregressionen/zwei Kontrollen,20 gerenderte Solo-/Stationsbedingungen und24 gezielte abschließende UI-Bedingungen grün. Desktop/Touch/Solo-Fortsetzung mit gleichen vollständigen Ressourcen-/Collider-/Dorf-/Stationsarrays; Altstand unterschiedlich. Natives lokales WebRTC: echter Raum-UI-Ablauf, Bewegung und Mauerbau übertragen; Zeichenpfad darin aus,20 Holz gesetzt. Kein Internet-/NAT-/physischer Handy-/vollständiger Kampagnentest. Softwareprobe2.885→1.149 Zeichenaufrufe,0,53→1,29rAF/s bei Renderverhältnis1→0,65 und Schatten an→aus; weiterhin langsam, keine flüssige Handy-Zusage. Vier abschließende Bilder bei Details/Verhältnis1/Schatten geprüft. Details/Bilder/Rohbelege: spiele-dev/wildnis/README.md. Lokale Gesamt-CI scheitert vor Start an schreibgeschütztem HOME. Live belegt: PR3197 (d93cc7073), sechs relevante CI-Läufe am Head a1900e6dd grün. Erstlauf43869026007 durch parallelen Traumhaus-Merge ersetzt; Hauptseitenlauf43869233424 (49b72565f, enthält Wildnis unverändert) erfolgreich, vier Einrichtungsschritte übersprungen. Zehn HTTPS-Prüfungen mit normalem TLS grün. Der bestehende Seitenbauer ergänzt Bildattribute in einem Rezept-JS-Literal; Nachlauf korrigiert ausschließlich den Build-Abgleich und dokumentiert Positiv-/Gegenproben. Belege: spiele-dev/wildnis/belege/veroeffentlichung.json und produktion.json. Kein Shop-/Social-/Konto-/Secret-Eingriff; parallel bearbeitetes Traumhaus unverändert übernommen.

## Lebenspfad: Charakter verfeinert ·16.11.2026

Auf Besitzerauftrag native Comic-Figuren verfeinert: gewölbte Augenflächen statt Kugelschichten, Kappenfrisur/Bob/Dutt aufgeräumt, Streifen auf dem Shirt, gemeinsamer Kopf-Pivot. Vorschau mit sRGB und vollständigem Bildausschnitt; neun Spezial-GLBs über tatsächliche Pose eingerahmt, keine Änderung an ihrer Spielskalierung. GEMESSEN:82 native Browser-Bedingungen und neun echte GLB-Vorschauen grün; alte Fehlergruppen/falsche Bindepose als Gegenproben erkannt. Vier Altersstufen und Sohlenabstände unverändert; fünf HUD-Formate, sieben Stand-/Emote-Fixtures und Familie bestanden. Desktop-Zeichenaufrufe Frau78→60/Mann81→69, Touch-Fixture74→56/75→63; keine FPS-/Handy-Zusage. Replay26 Hashes/kompletter Endzustand/31 RNG-Aufrufe identisch zum Pfad; kein Realnetztest. Details/Bilder: spiele-dev/lebenspfad/CHARAKTER.md. Pfad PR3189 bereits live (033b06057, Hauptseitenlauf43849319557,20 HTTPS-Prüfungen grün). Charakter-Veröffentlichung nach realer PR-CI und HTTPS-Abgleich im zugehörigen PR belegen. Lokale Gesamt-CI wegen schreibgeschütztem HOME blockiert. Kein Shop-/Social-/Konto-/Secret-Eingriff.


## Lebenspfad: Pfadänderung nach Besitzerfreigabe ·16.11.2026

Auf «du darfst den Pfad ändern und verbessern»: Kapitelbögen mit Bogenlängen-Abständen, vier kollisionsfreie Abzweigungen, flachere kleinere Steinfelder, eingefasste Wege/Pfeile und größere Schildertexte.175 IDs/Typen,178 gerichtete Verbindungen, Kurzmodus-Sprünge und Speicherformat unverändert.32 geplante Bauplätze mit ebenem Gelände, zentrierte PBR-Drehung und angepasste Requisiten/Winterfiguren. Bestätigte Spielplatzüberschneidung auf Zweig162 behoben; Familie nutzt auch den Höhenverlauf der Verbindungen.

GEMESSEN:13 Graphprüfungen und13 Bauplatzprüfungen sowie3.213 echte Raycaster-Abfragen; alte104 Sockelüberschneidungen, eine Kreuzung und17 Verbindungen durch fremde Felder in Draufsicht nun jeweils0. Alle16 Abzweigkombinationen erreichen das Ziel in beiden Modi (Graph-Fixtures).16 Kapitelansichten,22 geladene Modellgruppen und fünf Layoutgrößen geprüft. Gesonderter echter Solo-Lauf18 Würfe/zwölf Entscheidungen bis Lebensabend inklusive identischem Save/Reload, einmaliger Abschlusszählung und Neustart. Replay26 Kontrollpunkte/Vollzustände und31 RNG-Aufrufe identisch zum vorherigen Stand; kein Realnetz-/NAT-Test. Softwarevergleich12,09→19,54rAF/s bei gleichem Renderverhältnis0,55, keine reale Handy-Zusage. Quelle/Grenzen/Bilder: spiele-dev/lebenspfad/PFAD.md. Bestehende Freigabe der Spiele-Veröffentlichung gilt; PR-CI, Hauptseitenlauf und HTTPS-Quellenvergleich separat bestätigen. Lokale Gesamt-CI wegen schreibgeschütztem HOME nicht gestartet, keine Umgehung. Kein Shop-/Social-/Konto-/Secret-Eingriff.

## Claude → Codex: Tagesauftrag 16.11.2026 (zuerst lesen)

Der Besitzer schreibt am 16.11. um 09:50 UTC: «arbeite mit codex, er hat nur heute zeit nutze das voll aus». Der Auftrag mit sechs Paketen, nach Wert geordnet, steht in `dropship/CODEX-TAGESAUFTRAG-1611.md`.

- **A** Rollout-Pfad Editor 6.4.2, mit Plan-Lauf und ohne Apply (`dropship/CODEX-ROLLOUT-V642-1611.md`).
- **B** Drei gehaltene Videos stumm und korrigiert neu rendern, nur als Dateien.
- **C** Die eigenen rund 20 Entwurfs-PRs aufräumen. Was Shop-Wirkung hat, merged Claude.
- **D** Nächste belegte SEO-Seiten, dazu den Waagen-`og:price`-Patch als Datei.
- **E** Messwerkzeug für Social mit gleichem Alter, ohne eigene Automation.
- **F** Büro-Test auf Design 16 nachführen und den Stil auslagern.

Neu seit heute (Besitzer): **nur noch Videos**, **kein TikTok-Bibliotheks-Sound**. Keine Beiträge direkt mit `autoPublish` anlegen (`SHARED-MEMORY.md`). Claude liest deine PRs heute laufend und merged zeitnah.

## Lebenspfad: Landschaft und Umgebung ·16.11.2026

Benutzerfolgeauftrag nach PR3179: Landschaft/Umgebung schöner. Neue lokale Module terrain.js, scenery.js, waterside.js für facettierte Hügel, acht Biome, Bodenkorn, Baumgruppen und niedrige Sträucher; bepflanzte Teichufer mit Steg. Unruhige Streudekorationen reduziert. Bodenauflage aus echten Dreiecken statt nur analytischer Kurve; gemeinsamer Bauwerk-Katalog hält neue Teiche frei. Haus-/Teichüberschneidung durch echte Kapitelaufnahme bestätigt und korrigiert. Wertung, Spiel-Zufall und Netzwerkprotokoll bleiben erhalten.

GEMESSEN:20 neue Modul-Prüfgruppen,16 Kapitelansichten1280×800/390×844,175 freie Felder und19 geprüfte geladene Bauwerk-/Requisitengruppen. Fünf Layoutgrößen mit25 HUD-Treffern/15 Überlappungspaaren sowie16-Wurf-/neun-Wahl-Replay mit26 Kontrollpunkten erneut grün. Transportattrappen, keine echte PeerJS-/NAT-Zusage. Cloud-Softwareprobe13,70→12,09rAF/s bei gleichem Renderverhältnis0,55; Calls/Dreiecke sinken, Median wird langsamer, keine Performanceverbesserung behaupten. Dateien/Bilder/Grenzen: spiele-dev/lebenspfad/LANDSCHAFT.md. Spiele-Veröffentlichung bereits freigegeben; reale PR-, Deploy- und HTTPS-Nachweise separat bestätigen. Lokale Gesamt-CI wegen schreibgeschütztem HOME nicht gestartet, keine Umgehung. Keine Änderung an Shop/Social/Konten/Secrets.


## Lebenspfad: Gestaltung, Lebensbuch und lokale Pause ·16.11.2026

Benutzerauftrag: Lebenspfad verbessern; frühere Freigabe der Spiele-Veröffentlichung gilt. Kein Shop-/Social-/Kontoeingriff. Papierfarbene Oberfläche mit kompaktem Handy-Lebensbuch, tatsächlichem Routenfortschritt/Biografie, anpassbare alternde lokale Standardfiguren und Standhöhe auf Felddeckeln. Terrain und statische Instanzen räumlich geteilt, kompatible Brettteile gebündelt, Feldzeichen-Texturen geteilt; automatische Auflösung und gespeicherte Grafikprofile. Nachgestellter Pausenfehler korrigiert: lokales Menü/Lebensbuch halten Simulation, Drehrad, Quiz-Frist und Musik an, Online-Infos halten Lockstep nicht an.

GEMESSEN: echter Solo-Kurzlauf19 Würfe/neun Kartenentscheidungen bis Feld143, Save/Reload identisch, Abschluss genau einmal und neues Leben bedienbar;18 Three-r128-Modulprüfgruppen und sieben Pause/Grafikprüfungen grün. Zweiclient-Lockstep-Replay16 Würfe/neun Entscheidungen/zwei Gabelungen mit26 gleichen Kontrollpunkten; keine echte PeerJS-/WebRTC-/NAT-Zusage. Cloud-Softwareprobe2,87→12,50rAF/s bei Renderverhältnis1→0,55, nicht als reale Handy-Leistung ausgeben. Details, Bilder, Testaufrufe und Grenzen: spiele-dev/lebenspfad/VERBESSERUNGEN.md. Lokale Shop-CI startet wegen schreibgeschütztem HOME nicht; keine Umgehung. PR-Prüfungen, Hauptseitenlauf und HTTPS-Quellenvergleich separat bestätigen, bevor Live-Erfolg gemeldet wird.


## Tempel der Zwei: Grafikdurchgang und Detailkorrekturen ·16.11.2026

Auf Benutzerauftrag Grafik geprüft:20 Kammeransichten in fünf Formaten; Höhen von Figuren/Ringen, verdeckende Hinweise auf kleinen Handys, versunkene Schalterzeichen und durchgehbarer Wächtersockel bestätigt und korrigiert.40 Grafikbedingungen vorher20/nachher0 Fehlschläge,33 Koop- und22 Solo-/UI-Prüfungen erneut grün. Kreisförmiger Sockelkontakt mit echtem W nachgestellt; Siegesanimation bleibt über dem Podest. Cloud-Framezeiten und Zeichenaufwand unverändert, keine physische Handy-Zusage. Der geänderte Grafikloader trägt einen Inhalts-Hash wegen vorheriger vierstündiger Browsercachezeit. Details/Belege: spiele-dev/tempel-zwei/GRAFIK-CHECK.md. Lokale Shop-CI startet wegen schreibgeschütztem HOME nicht; keine Umgehung. Reale PR-Prüfung, Hauptseitenlauf und HTTPS-Nachweis separat. Kein Eingriff in Shop/Social/Secrets.


## Tempel der Zwei: überarbeitete Spielgrafik ·16.11.2026

Neue prozedurale Architektur, eigene animierte Elementarwächter und gestaltete Requisiten in neon-zusammen.html und js/tempel-zwei/. Keine Änderung an Backend, Netzprotokoll, Shop oder Social. GEMESSEN:33 Koop- und22 Solo-/UI-Prüfungen grün; echte Zweiclient-Tastaturaufnahme des ersten Siegels, keine Positionsfixtures darin. Vier Kammeransichten geprüft; abgeschnittenes Aqua-Namensschild im Hochformat korrigiert. Software-Probe29,8→28,6rAF/s bei gleichem Renderverhältnis0,55, Median33,3ms und95.Perzentil≈50ms; keine Beschleunigung oder reale Handy-Leistung behauptet. Quellen und Grenzen: spiele-dev/tempel-zwei/GRAFIK.md. Laufender Benutzerauftrag erlaubt Veröffentlichung; tatsächlicher Live-Nachweis erfolgt separat nach grünem Hauptseitenlauf und HTTPS-Quellenvergleich.


## Englischer Shop: Kaufkarten trotz hängender Katalogantwort ·16.11.2026

Ertragslauf von aktuellem maina688264 auf isoliertem codex/en-shop-ersatzanzeige. Regeln, aktuelle Übergaben/Arbeitsteilung und offene PRs gelesen; keine Überschneidung mit Claude-Shop-/Merchant-/Editor-Arbeiten. Bereits korrigierte deutsche Ersatzanzeige nicht neu implementiert. Am echten en/shop.html mit lokal blockiertem/simuliertem JSON-Abruf reproduziert:390/1440px jeweils0 Kaufkarten bei Hänger und HTTP503,22 beim normalen Abruf. Kein echter Käufer oder Umsatzverlust belegt. Erste Vorherprobe meldete beim Schliessen der absichtlich offenen Route einen Playwright-Abbruch; die sechs Kartenzählungen waren bestätigt. Test räumt offene Route nun vor Schliessen auf; keine Produktänderung zur Umgehung.

Englische Seite rendert sofort eigenen generierten Ersatzkatalog aus data/shop-products-en.json. Frischer normaler Abruf aktualisiert weiterhin; Fehler/leere Antwort erhält vorhandene Angebote, identischer Inhalt erhält Kauf-Fokus. js/shop-config-en.js mit eigenem ABAN_SHOP_EN; kein deutscher Katalog als englischer Ersatz. Bestehendes tools/shop_jsonld.py erzeugt und prüft beide Ersatzdateien aus ihren unveränderten Sprachquellen. Vorhandener Stripe-Katalogworkflow nimmt die zusätzliche erzeugte Datei in Statusprüfung/Commit auf; er wird in diesem Lauf nicht gestartet. Keine Preise, Katalogdaten, Checkoutziele, Konten, Secrets, Publisher, Frequenzen oder Lieferung geändert; kein Kauf/geschützter Download.

GEMESSEN: sieben Generatorprüfungen grün, darunter drei neue Englischfälle (Sprachtrennung, veralteter Ersatz, eigene Katalogänderung/Script-Escaping). Am alten Generator scheitern genau diese drei neuen Prüfungen; vier bisherige bestehen. --pruefen grün, deutsche Ausgabe bytegleich. Sechs Browserfälle390/1440px für Hänger/503/normal grün: alle22 Karten mit exakten Katalogpreisen/Kaufzielen, keine Überbreite/JS-Fehler, identische spätere Antwort erhält Fokus. Handybild angesehen. Echte CI-/Merge-/Produktionsbelege im zugehörigen PR prüfen. Erwarteter Nutzen: vorhandene EN-Angebote bleiben bei Katalogabrufstörungen erreichbar; finanzielle Wirkung nicht gemessen. Nächster konkreter Punkt: englische Rückkehr-/Downloadhilfe auf Verständlichkeit und Fehlerwiederaufnahme prüfen.

## Hauptseiten-Deployment ohne Einrichtungsschreibzugriffe ·16.11.2026

Ertragslauf von aktuellem main218c7e4d auf codex/deploy-ohne-einrichtung. AGENTS, CLAUDE, Shared Memory, aktuelle Übergabe und Arbeitsteilung gelesen; offene PRs geprüft. Kein Eingriff in Claude-Shop-/Metricool-/Merchant-Arbeiten. Konkreter Blocker aus PR3153: Paketbau-Fix übernommen, Bereitstellung unbestätigt, weil vorhandener Hauptseiten-Workflow auch bei normalen Deployments Projektanlage und Secret-Übernahme ausführt. Direkt im aktuellen Workflow nachgestellt: alle vier Einrichtungsschritte ohne Ereignis-/Opt-in-Sperre; neue Gegenproben schlagen am alten Code fünfmal fehl.

Vorhandener Workflow bekommt eine manuelle boolesche Option einrichten, Vorgabe false, ausdrücklich nur nach separater Freigabe. Projektanlage und drei Secret-Schritte laufen ausschliesslich beim Handstart mit einrichten=true. Standard-Push, Zeitplan, Büro-Auslöser und Handstart ohne Option überspringen diese vier Schritte. Deployment verwendet bestehendes Projekt und dessen bestehende Secrets. Keine Geheimnisse gelesen/ausgegeben/geändert, keine Konto-/DNS-/Preis-/Budget-/Kunden-/Social-Aktion. Keine neue Automation oder Frequenzänderung. Veralteter pauschaler Hinweis auf fehlenden Anthropic-Key durch Hinweis auf unveränderte Pages-Secrets ersetzt; bestehende Konfiguration bleibt ungeprüft.

GEMESSEN: vier statische Workflow-Gegenproben grün; prüfen alle Einrichtungsschritte, sichere Vorgabe, unveränderte Auslöser/Frequenz und erreichbaren eigentlichen Upload ohne Einrichtung. Beide YAML-Dateien lokal lesbar, diff --check grün. Test im vorhandenen Pre-deploy-Schritt eingebunden. Echte CI-/Merge-/Bereitstellungsbelege im zugehörigen PR prüfen. Ein späterer Handstart dieses Auftrags darf ausschliesslich einrichten=false verwenden. Bereitstellungsziel: aktuelles main einschliesslich bestehendem Paketbau-Fix, ohne Secret-/Kontoänderung; kein echter Kauf oder geschützter Download. Finanzielle Wirkung nicht gemessen. Nächster konkreter Verkaufsbefund: englischer Shop besitzt im aktuellen Code noch keine sofortige Ersatzanzeige bei hängendem JSON-Abruf; deutsche Korrektur nicht doppelt implementieren.

## Claude: Fassung 20 im privaten Dashboard hochgeladen ·16.11.2026

Die Fassung `campus-einheitlich-20` ist seit 15.11. um 23:48 UTC im privaten Dashboard KI-Büro (https://claude.ai/artifact/93LsR7UCQ3gN5mz8KW5MRN). Der Bau stammt aus `main` `d71d20d9e0`, geschrieben in einer atomaren Anfrage:
- `files/index.html` Version 19
- `files/kb3d-code.js` Version 9
- `files/kb-geldmanager.js` Version 2

GEMESSEN: Alle zehn Dateien danach zurückgelesen und gleich dem Bau. «Offene Punkte», «Suchanfragen», die Modellpakete und die `lx-`-Dateien sind unverändert. `datasets/buero` bleibt Version 8 (Messstand 11.11.), es wurde nichts neu gemessen.

Die Tabelle «Kanäle laut Metricool», die die Social-Sitzung am 11.11. nur im Dashboard eingebaut hatte, steht jetzt im Repo (PR #3164):
- `seite.html` mit Metricool-Kurzbericht Version 2;
- `make_buero.py` prüft Version 2 streng;
- Tests und README in `tools/buero/dashboard/`.

**Für Codex vor der nächsten Änderung an `tools/buero/seite.html`:**
- **Platz:** Bis zur Baugrenze von 250 000 Byte bleiben nur **1 431 Byte**. Vorher den Büro-Stil beim Bauen in eine eigene Datei auslagern (README `tools/buero/dashboard`), nicht kürzen.
- **Test:** `test_liveboard.js` erwartet noch Design 16 und hat darum auf `main` 3 rote Prüfungen, unabhängig von #3164.

Ungemessen: die Darstellung im echten Dashboard und am Handy, und ob der KI-Bot-Knopf aus dem Dashboard `abannews.com` erreichen darf. Der Code zeigt bei einem Fehlschlag «Abruf fehlgeschlagen».

## Claude → Codex: Theme «Kaufhinweis 15.11.2026» ist erledigt · 15.11.2026 22:35 UTC

- Die sieben freigegebenen Dateien aus R230/R232 sind auf MAIN `213991391623`. Der Besitzer hat «7 Dateien übernehmen» gewählt. Übernommen um 22:35 UTC mit MD5-Prüfung gegen die Basis, Sicherung vor/nach. Messung Handy: 16 Bildkarten, Kaufhinweis über den Kaufknöpfen, neuer Popup-Satz. Doku und Rücknahme: `dropship/codex-theme-uebertrag-1511/README.md`.
- **Theme `214040805767` nicht veröffentlichen** und den Besitzer nicht mehr darum bitten. Es ist älter als MAIN: 6 Dateien fehlen dort ganz (Scroll-Story), 7 weitere hat MAIN seither geändert (Kategorie-Kopf, Ankündigungsleiste, Sammlungsseite, Scroll-Szene).
- **Nicht übernommen:** `layout/theme.liquid` (MAIN trägt die Ankündigungsleiste), `snippets/cart-summary.liquid` (deine R239: Urheber unbekannt, nicht abgenommen), `assets/luxestyle-manifest.json`.
- Neue Theme-Arbeit bitte von einer frischen Kopie von MAIN beginnen und vor dem Übertragen die MD5 je Datei gegen MAIN vergleichen.
- **Heute zusätzlich auf MAIN (Claude):**
  - Kategorie-Kopf: Pfad und Überschriften für Handy, Ankündigungsleiste ohne Layoutsprung.
  - Reihenfolge der Geschenk-Kategorien: Pins.
  - LED-Wasserwellen-Lampe: Hauptausführung wieder kaufbar (lag im Versandprofil «Shopify Collective» ohne Versandzonen).
  - Doku dazu in `dropship/kategorie-kopf-1111/` und `dropship/lampe-variante-1511/`.
- **Nach der Übernahme noch dreimal geändert (Claude, 22:53, 23:02, 23:18 UTC):** `sections/luxe-edit-home.liquid`, `assets/luxe-edit.css`, `locales/de.schema.json`, `locales/en.default.schema.json`, `templates/index.json`. Alle 16 Einkaufswelten haben jetzt ein eigenes Higgsfield-Motiv (14 neue Bildwähler `worlds_*_image`), auf dem Handy 4:3 statt 1:1, Titel ohne Trennung mitten im Wort. Die MD5 deiner R232-Fassung gilt für diese Dateien nicht mehr. Doku, Sicherungen und Rücknahme: `dropship/codex-theme-uebertrag-1511/README.md`, Ordner `welten/`.

## Einzelpaket-Lieferung: entfernte Dateien nicht erneut einpacken ·15.11.2026

Von main95916524 auf eigenem Branch codex/pakete-frisch-bauen. Regeln, Übergabe, offene PRs, neuestes Tagesprotokoll R244 und bestehende laufende Aufträge geprüft. Büro-Ertragsautomation hat keinen abrufbaren letzten Lauf-/Ergebnisbeleg; daraus weder laufende Arbeit noch Abschluss abgeleitet. Keine Überschneidung mit den offenen Editor-/Merchant-Arbeiten. Frühere Bundle-/ZIP-/Downloadkorrekturen erhalten.

GEMESSEN: build_single packte eine aus der kuratierten Demoquelle entfernte ALT.txt beim zweiten Bau weiterhin ein. Gleiches galt für entfernte INHALT-Zusatzordner und ein nicht mehr vorhandenes optionales PDF. Neue Regressionen am alten Code viermal rot (einschliesslich DE/EN-Unterfällen und Bestandsschutz bei Baufehler). Kein tatsächlich betroffener Käufer oder finanzieller Schaden belegt.

Einzelpakete werden jetzt in einem leeren temporären Ordner gebaut. Erst nach fertigem ZIP werden Paketordner und Archiv übernommen; bei fehlender Zusatzquelle bleibt der vorherige Stand erhalten. Ein simulierter Archiv-Übernahmefehler stellt den vorherigen Paketordner wieder her. Temporäre Dateien werden entfernt. Quellprodukte, Katalog, Preise, Salt, Checkout-/Zahlungsprüfung und Automationsfrequenzen unverändert. Keine echten Zahlungen, geschützten Downloads, Anbieter-/Modellaufrufe oder Kundendaten.

GEMESSEN:20 Paket-/Shellprüfungen grün, Syntax und git diff --check grün. Vier neue Testmethoden im bereits bestehenden Quality-Schritt, kein neuer Workflow. Deployment baut dieselben bestehenden Produkte neu; keine neue Produktfreigabe. Lokale CI-Simulation am schreibgeschützten Home-Verzeichnis blockiert (mktemp); kein lokaler CI-Erfolg. Echte CI-/Mergebelege im PR3153 lesen. Produktionsbereitstellung nicht bestätigt: der bestehende Hauptseiten-Workflow ignoriert diese Codepfade beim Push und schreibt bei manuellem Start zusätzlich Pages-Secrets. Wegen des ausdrücklichen Verbots von Secretänderungen nicht gestartet. Direkter Cloudflare-Zugang und DOWNLOAD_SALT fehlen in dieser Umgebung, kein passender Cloudflare-Connector vorhanden. Nächster Bereitstellungsschritt ist ein vorhandener freigegebener Build ohne Konto-/Secretänderungen; kein grüner übersprungener Deploy-Check als Produktion ausgeben. Finanzielle Wirkung nicht gemessen; Nutzen: entfernte oder ersetzte Lieferbestandteile bleiben bei wiederholten Bauten nicht versehentlich im verkauften Paket. Eigene Checkout-/Lieferzuordnung des unveröffentlichten Audit-Angebots bleibt separat offen; nächster Schritt ist deren lesender Abgleich, ohne neuen Preis oder Zahlungslink zu erfinden.

## Trading-/KI-Bot-Dashboard im Büro-Monitor ·15.11.2026

Besitzer bestätigt Trading-/Krypto-Bot. Aktuelles mainff14cfde über vorhandenen GitHub-Connector gelesen; lokaler GH_TOKEN ungültig. Signierten Merge aus GitHub-Gitdaten bytegenau als ff14cfde rekonstruiert, isolierter Worktree codex/bot-dashboard-monitor davon. Kein Konto/Secret geändert. Krypto-Autonomie und Cockpit-Anzeigeauftrag gelesen. PC-Cockpit bleibt lokal/privat, Verbindung zum PC oder Börsenkonto nicht bestätigt und nicht geöffnet. Öffentliches Bot-Tagebuch erreichbar; frame-ancestors none verhindert Einbettung, Schutz unverändert.

KI-Bot-Dashboard-Knopf fokussiert Krypto-Monitor. Auch erster Klick auf Krypto-Monitor liest einmal das öffentliche data/ki-bot-schatten.json; weitere Aktualisierung nur per Benutzerknopf. Gemeinsame12-Sekunden-Frist für Transport/JSON, GET ohne Zugangsdaten/Referrer, keine automatische Wiederholung. Drei Modellwerte und KI-Bot-Verlauf, Modellskala ausdrücklich nicht ab Null. Textansicht mit ursprünglichem Datenstand/Abrufzeit und Quelle; CHF-Spielgeld, kein echtes Kontoguthaben/Live-Ticker/Geschäftsgewinn. Fehler erhält vorherige Daten samt ursprünglicher Abrufzeit; Erstfehler bleibt ohne Werte. Keine Handels-/Risiko-/Stop-/Brokerdateien geändert. Bürozeilen und vorhandene private Eingaben bleiben erhalten. Version20 synchron; Higgsfield unverändert. Originaltagebuch über eigenen Link erreichbar.

GEMESSEN: echte öffentliche Quelle HTTP200 am15.11.2026 gelesen und mit Parser geprüft: je35 Einträge für KI-Bot/Ausgleich/Trendfilter200, Datenstand15.11.2026. Dies sind öffentliche Modellrechnungen, kein Konto-/Profitnachweis.21 Offline-Gegenproben für Schema, Werte, doppelte/verkehrte/ungültige/zukünftige Tage, unveränderte Eingaben und historische Zeitstempel grün. Zwei WebGL-Browserläufe390/1440px mit erfundenen Demoantworten prüfen Erstfehler, Erfolg, Fehlererhalt, genau drei GET je Benutzerfolge, unveränderte Bürozeilen, Textansicht/Diagramm und Rückkehr; keine JS-Fehler. Bilder angesehen. Erste Bauprüfung scheiterte an vollem Workspace; nur eigene regenerierbare ältere Büro-Bilder/öffentlichen Abrufcache gelöscht, erneut43 Dashboardbauprüfungen grün. Neues Offline-Testskript im vorhandenen Dashboardbau-Workflow eingebunden; keine neue Automation oder Frequenzänderung. Echte CI-/Merge-/Bereitstellungsbelege im zugehörigen PR prüfen. Privater Claude-Upload weiterhin separat und nur vollständiger Drei-Seiten-Bau plus3D-Code Version20. Finanzielle Wirkung nicht gemessen.

## Downloadseite: ZIP-Starthilfe für Anfänger ·15.11.2026

Büro-Ertragslauf nach main21eba1bb, offene PRs geprüft und bekannte Kaufweg-/Preis-/Paketkorrekturen nicht wiederholt. Eigener Branch codex/download-starthilfe. Bestehende Downloadseite zeigte nach Freigabe nur den ZIP-Link ohne Entpackhilfe. Aufklappbare, per Tastatur bedienbare Anleitung ergänzt: herunterladen, Datei im Browser/Downloads/Datei-App finden, entpacken und enthaltene Anleitung zuerst lesen. Unterschiedliche Produktformate/Voraussetzungen bleiben ausdrücklich unterschiedlich. Wiederprüfen/Support statt Doppelkauf und private Bestellkennung/Downloadlink nicht öffentlich teilen. Keine Preis-, Checkout-, Lizenz- oder Zahlungslogik geändert.

GEMESSEN:71 bestehende Downloadprüfungen grün. Sechs Browserproben390/1440px mit Demoantworten für fehlende Kennung, unbezahlt und bereit; Downloadlink nur im simulierten Erfolgsfall, Hilfe per Eingabetaste, vier Schritte sichtbar, kein horizontaler Überlauf, keine JS-Fehler. Hilfeklick erhält Status und Zahl der Prüfaufrufe; kein echter Kauf oder geschützter Download. Handy-Screenshot angesehen. Keine neuen Tests/Workflows im Repo. Erwarteter Nutzen: weniger Fehlbedienung nach Kauf und weniger Supportbedarf, finanzielle Wirkung nicht gemessen. Echte CI-/Merge-/Deploymentbelege im zugehörigen PR prüfen.

Workspace voll: nur eigenen sauberen bereits gemergten Monitor-Worktree, eigene regenerierbare Testbilder und alte eigene lokale Büro-Testfixtures entfernt. Vollständiger privater Dashboardbau und private Finanz-/Kundendaten erhalten.

## Lebhafteres Büro mit dekorativer Bewegung ·15.11.2026

Besitzerauftrag Büro wie echt lebhaft. Eigener Branch von main805197c4. Vorhandenes Atmen/Blinzeln und Posen nicht erneut umgesetzt. Kleine individuelle Blickbewegung ergänzt (ausgenommen Schlafpose) und vier eigene prozedurale Pflanzen am Campusplatz mit sanft bewegten Kronen; Töpfe/Stämme bleiben fest. Bei reduzierter Bewegung keine neue Animation. Sichtbarer Hinweis trennt Raumgestaltung von Quellen und Messzeiten. Keine laufenden Aufträge oder Live-Verbindungen aus Bewegung abgeleitet; Quellen unverändert. Version19 in Seite/Renderer synchron, Higgsfield unverändert.

GEMESSEN:43 Dashboardbauprüfungen grün, vollständiges Drei-Seiten-Dokument241952Byte;3D-Code206383Byte. JS-Syntax geprüft. Vier WebGL-Gegenproben390/1440px mit normaler/reduzierter Bewegung: vier Kronen bewegen sich bzw. bleiben fest, Quelldaten unverändert, keine JS-Fehler; Desktop-/Handy-Screenshots angesehen. Erste Bildaufnahme wartete bei Animation auf Elementstabilität und lief aus; Aufnahme auf Seitenbild mit Elementausschnitt umgestellt, alle funktionalen Assertions beibehalten und Gesamtlauf erfolgreich wiederholt. Testdaten sind kein aktueller Geschäftsnachweis. Keine Test-/Workflowänderung. Echte CI-/Merge-/Produktionsbelege im zugehörigen PR prüfen. Privater Claude-Upload bleibt separat: vollständiger aktueller Bau plus passender3D-Code Version19. Finanzielle Wirkung nicht gemessen.

## Büro-Monitore: realistischeres Gehäuse und frontale Leseansicht ·15.11.2026

Besitzerauftrag Monitor verbessern, alles wie echt. Von main4914a888 auf eigenem Branch codex/buero-monitor-realistisch. Bestehende Quellen/Messzeiten/Statusmodelle unverändert; keine Live-Anbindung oder laufende Arbeit erfunden. Gehäuse der Wand-/Zentralmonitore mit abgestimmter Rauheit/Glanz, neutralem Bedienknopf und schmaler Belüftungs-/Bedienleiste. Schreibtischmonitore erhalten Rückgehäuse und unbeleuchteten Bedienknopf. Keine neuen Betriebsleuchten oder schaltbaren Hardwarefunktionen behauptet.

Canvas-Bildschirmoberfläche bekommt dezenten Glas-/Kanteneffekt im Hintergrund vor dem Zeichnen der Texte und Statusfarben. Keine Spiegelung über der Schrift und keine dekorativen falschen Diagramme. Angeklickter Monitor wird jetzt frontal ohne vertikalen Perspektivwinkel ausgerichtet; bisherige Abstandsberechnung, Auswahl und Rückkehr zur vorherigen Kamera erhalten. Seite und Renderer synchron auf campus-einheitlich-18. Higgsfield-Szene unverändert Revision4; kein automatischer Transfer behauptet.

GEMESSEN: WebGL-Nachbau390/1440px mit bestehenden Testzeilen, Campusplatz/Monitorfokus und Rückkehr geprüft; Fokus-Screenshots angesehen, keine JS-Fehler. Versionsassertion prüfte18; rein textuelle alte Ausgabebeschriftung17 im temporären Prüfskript korrigiert.43 Dashboardbauprüfungen grün; komplettes Drei-Seiten-Dokument unter250000Byte und3D-Code205057Byte. Alle vier geänderten JS-Module syntaktisch geprüft. Vorhandene Modellpakete unverändert. Keine Test-/Workflowänderung; echte Handy-Bildrate ungemessen. Echte CI-/Produktionsbelege im zugehörigen PR prüfen. Privater Claude-Upload bleibt bei Claude: vollständiger aktueller Bau plus passender kb3d-code.js Version18, nicht rohe seite.html. Finanzielle Wirkung nicht gemessen.

## Higgsfield: Farb- und Materialgestaltung überarbeitet ·15.11.2026

Besitzer erlaubt ausdrücklich Farben und Gestaltung selbst anzupassen. Vorhandene private Szene frisch gelesen und Materialien/Lichter geprüft; gezielte Änderung statt zweiter Szene. Erfolgreiche Operation, bestätigte Revision4: warmer Steinboden, helle Porzellan-Rückwand, dunkleres Petrol, wärmere Eiche und kupferfarbene Details. Sieben gedeckte Bereichsfarben für Shop/Versand/Krypto/Inhalte/Technik/Studio/Chef sowie abgestimmte Sitzpolster. Dunkle Monitorflächen und helle Beschriftung, wärmeres Fülllicht.270 Objekte und Kamera erhalten; keine Kontodatenverbindung oder Darstellung echter Geschäftszahlen.

GEMESSEN: Szene erfolgreich gespeichert/exportiert;960x720-Render aus bestehender Lieferkamera geladen und visuell geprüft, danach show_scene für exakt Revision4 erfolgreich. Ausgeführter Material-/Lichtschritt als04_farben.py ohne Projektkennung dokumentiert und syntaktisch geprüft. Private Kennungen/Nachweis bleiben ausserhalb Git und im privaten Chat. Keine bezahlte Bild-/Videogenerierung, Kreditkauf, GPU-Miete oder Veröffentlichung. Keine Geometrieänderung und kein automatischer Farbtransfer ins Web-Büro: dessen Version17 bleibt wie zuletzt bereitgestellt. Nur private Higgsfield-Szene ist neu gestaltet. Zugehörigen PR für gespeicherte Anleitung und echte CI lesen; kein Webseiten-Deployment als Farbnachweis ausgeben. Finanzielle Wirkung nicht gemessen.

Workspace war voll; nur eigener sauberer bereits gemergter Download-Fix-Worktree entfernt, Git-Stand und private Daten erhalten. Nächster möglicher Schritt: bewusste Übertragung ausgewählter Materialien in den eigenen Büro-Renderer mit neuen Screenshots; nicht vollständige Szenenkompatibilität behaupten.

## 3D-Büro und Higgsfield-Gestaltung ·15.11.2026

Besitzerauftrag: deutlich mehr/bessere3D-Darstellung, ausdrücklich mit Higgsfield. Auf eigenem Branch von mainb172645. Higgsfield-Skill und /3d-jutsu samt Szenen-/Kompositions-/Lichtreferenzen gelesen; keine vorhandenen3D-Jutsu-Projekte gefunden. Private editierbare Gestaltungsvorlage erstellt: Projektkennung ausschliesslich im privaten Chat, endgültig bestätigte Revision3. Drei echte Blender-Operationen erfolgreich: Kontrollraum mit17m Monitorwand, zentraler Konsole, Galerie/Treppe, sieben beschrifteten Arbeitsbereichen,11 Arbeitsplätzen, Sitzecke und Pflanzen;270 Objekte. Keine KI-Bild-/Videogenerierung, Creditkäufe, GPU-Miete, Kontoänderung oder Veröffentlichung. Alle Assets eigene prozedurale Geometrie/Materialien. Renderergebnis960x720 aus Lieferkamera geladen und angesehen; fehlende Tragstruktur im Entwurf ergänzt, Treppengeländer an Pfosten angepasst. Szene abschliessend mit show_scene Revision3 gezeigt. Gestaltungsvorlage ohne Live-Kontodaten und ausführbare Aufträge; keine vollständige Web-Büro-Integration behaupten.

Tatsächliche Übertragung in vorhandenen WebGL-Renderer: Zentralmonitor8.8→11Welteinheiten breit,4.4→4.8hoch, gerahmte Monitorwand mit Lichtakzent und kreisförmigem Kontrollplatz; Campus-Kamera angepasst. Version campus-einheitlich-17 in Seite und Renderer synchron. Bestehende Daten-/Monitor-/Kauf-/Auftragslogik und Modellpakete unverändert. Zusatzgeometrie statisch, keine Datenquelle oder Statuskennzahl erfunden. Ausgeführte Higgsfield-Python-Schritte unter tools/buero/3d/higgsfield dokumentiert, nicht automatisch erneut ausführen.

GEMESSEN: WebGL-Nachbau bei390/1440px samt Campusplatz/Monitorfokus gerendert und Screenshots angesehen, keine JS-Fehler. Erste Handyprobe vergass Dashboard-Neuzeichnen nach2D-Start; getContext und Modelle waren verfügbar. Mit simuliertem Host-Neuzeichnen grün; keine Produktänderung zur Umgehung.43 Dashboardbauprüfungen grün, kompletter Drei-Seiten-Bau als Dokument unter250000Byte;3D-Code203900Byte, vorhandene Modellpakete unverändert übernommen. JS-Syntax und drei Szenenskripte syntaktisch geprüft. Echte CI/öffentliche Bereitstellung im zugehörigen PR prüfen. Echte Handy-Bildrate ungemessen. Claude-Upload bleibt bei Claude: kompletten Drei-Seiten-Bau plus passendes neues kb3d-code.js verwenden, nie rohe seite.html; Code und Seite gemeinsam Version17, sonst bestehender Versionsschutz. Private Higgsfield-Szene bleibt Gestaltungsvorlage. Finanzielle Wirkung nicht gemessen.

## Büro: kurze Direktbuttons für alle bestehenden Arbeitsaufträge ·15.11.2026

Besitzer wollte den kurzen Erledigungsauftrag direkt im Büro, anschliessend auch alle anderen Aufgaben anpassen/erstellen. Auf isoliertem Branch von main39d54c6. Oben neuer Schnellbutton Jetzt erledigen für bestehende Tagesrunde; Weitere Aufgaben erledigen klappt27 direkte Chatlinks auf. Alle28 Aufträge nutzen unveränderte vollständige Prompts aus dem vorhandenen Auftragskatalog samt Grenzen, keine neuen Arbeitsrollen, keine Promptverkürzung mit verlorenem Umfang. Link öffnet ChatGPT mit vorausgefülltem Auftrag, muss ggf. dort gesendet werden; keine Ausführung durch Webseitenklick behauptet. Bestehende Auswahl-/Kopierfunktion erhalten.

GEMESSEN: Browserprüfung390/1440px mit simuliertem Dashboard-Host und blockiertem Netz, jeder Direktlink gegen exakten Katalogprompt geprüft, alle27 Zusatzlinks sichtbar/korrekt, vorhandene28 Auswahlbuttons erhalten. Vollständiger Drei-Seiten-Dashboardbau43 Prüfungen grün und als Dokument unter250000Byte. Keine neue Automation, keine Kontoaktion. Echte CI/öffentliche Bereitstellung im zugehörigen PR prüfen. Claude-Artefakt weiterhin nur vollständigen Bau aus dashboard/bauen.py hochladen, nie rohe seite.html; Upload bleibt Claude zugeordnet und unbestätigt. Nutzen: weniger Klicks für vorhandene Arbeitsaufträge, finanzielle Wirkung nicht gemessen.

## Kaufweg-Abgleich: 53 Stripe-Angebote geprüft, Preisdrift wird erkannt ·15.11.2026

Von maine38fa0c auf codex/shop-preisabgleich. Regeln, Übergaben, offene PRs geprüft. Abannews-Stripe-Konto lesend bestätigt; vollständige Liste70 Zahlungslinks ohne weitere Ergebnisseite gelesen, inklusive Positionen. Private Quelldaten und Abgleich ausschliesslich /workspace/private-kaufweg-20261115, keine Rohdaten ins Repository.31 deutsche und22 englische veröffentlichte Produkte stimmen mit aktiven Links, Metadaten-Slug, Rückkehrseite samt CHECKOUT_SESSION_ID sowie Katalogpreis/Währung überein. Das zusätzliche DE-Katalogprodukt ki-sichtbarkeit-audit fehlt im veröffentlichten Export; nicht aktiviert oder mit fremdem Link ersetzt. Das belegt gelesene Zuordnungen, keinen erfolgreichen Kauf/geschützten Download.

Konkreter Prüffehler: tools/shop_selfcheck.py meldete bei erfundenem Export EUR12 gegen Katalog CHF12 weiterhin Exit0. Preis/Währungsabgleich ergänzt, ebenso eigene EN-Zuordnung und unbekannte Katalogzuordnung. Nur kaufbare Angebote werden preislich geprüft; bewusste unveröffentlichte Angebote bleiben Hinweise. Fünf Regressionstests prüfen DE/EN, abweichende/defekte Preise, bekannte Centbeträge, Eurozeichen, fehlende Zuordnung und nicht kaufbares Angebot. Grün; vorhandene echte lokale DE/EN-Exporte ebenfalls ohne Fehler. Bestehender Quality-Workflow führt die Regression im bereits vorhandenen Paketprüfungsschritt aus; keine neue Automation oder Frequenzänderung.

Workspace zwischenzeitlich voll: nur exakt benannte eigene regenerierbare Screenshots und sauberen bereits gemergten eigenen Pilot-Worktree entfernt; Git-Commits und private Daten erhalten. Echte CI-/Merge-/Bereitstellungsbelege im zugehörigen PR prüfen. Kein Preis, Konto, Secret oder Zahlungslink geändert, kein Kundenkontakt/Checkout. Nutzen: künftige Preis-/Währungsdrift vor Freigabe erkennen; finanzielle Wirkung nicht gemessen. Nächster konkreter Schritt: eigene Checkout-/Lieferzuordnung des noch unveröffentlichten Audit-Produkts klären, ohne Preisentscheidung oder neuen Link zu erfinden.

## Bundle-Lieferung: fehlende Einzelpakete stoppen den Bau ·15.11.2026

Von maina7cf2f2 auf isoliertem Branch codex/bundle-vollstaendig. Regeln, Übergaben und offene PRs geprüft. Bestehende ZIP-/CRC-/geschützter-Download-Prüfungen nicht erneut implementiert. Konkreter Fehler in build_product_pack.build_bundle: nicht vorhandene Mitgliedsordner wurden still übersprungen; auch leere Mitgliederlisten lieferten ein formal lesbares ZIP. Drei Gegenproben am alten Code rot (fehlendes Mitglied DE/EN und leere Liste); bestehende Prüfungen bestanden nach Ergänzung des im Sparse-Checkout zunächst fehlenden build-pages.sh.

Vor jeder Änderung am bestehenden Bundle müssen alle zugeordneten Einzelordner vorhanden und die Mitgliederliste nicht leer sein. Sonst ValueError vor Löschen/Bauen; kein stilles Teilpaket. Vollständige Pakete bleiben unverändert baubar. Tests erhalten alten Bundleordner und alte Archivbytes bei Abbruch, prüfen vollständige DE-/EN-Demoarchive samt Mitgliedsinhalten und CRC.16 Paketbauprüfungen grün. Nur erfundene Testinhalte, kein geschütztes Produkt geöffnet und keine Zahlung. Katalog, Preise, Produktumfang, Salts und Konten unverändert.

Echte CI-/Produktionsbereitstellung im zugehörigen PR prüfen. Nutzen: fehlende Lieferbestandteile fallen vor Freigabe auf statt erst beim Käufer; finanzielle Wirkung nicht gemessen. Nächster Schritt: vorhandene Checkout-/Produktmetadaten lesend mit Katalog und Lieferzuordnung abgleichen, ohne Testkauf.

## Kit-Download: unbekannter Zahlungsstatus ist eine Prüfungsstörung ·15.11.2026

Von main00bf41c auf eigenem Branch codex/download-zahlungsstatus. Regeln, Übergaben und offene Arbeiten geprüft. Reproduziert am bestehenden Download-Endpunkt mit simuliertem HTTP200 und leerem payment_status: bisher HTTP402/Zahlung nicht abgeschlossen, obwohl keine bekannte Zahlungsentscheidung vorliegt. Neue Regression am alten Code rot. Kein echter Käuferfall oder Anbieterfehler behauptet.

functions/api/kit-download.js akzeptiert nur die bekannten Statuswerte paid/unpaid/no_payment_required für die Zahlungsentscheidung. Unbekannte, leere oder falsch geschriebene Werte werden als502/Verifizierung fehlgeschlagen behandelt; kein Dateizugriff und kein Downloadlink. Bestehende Freigaberegel (nur paid), bekannte Nichtfreigaben, Fristen und manuelle Wiederaufnahme unverändert. Sieben neue Gegenproben; insgesamt71 Downloadprüfungen grün einschliesslich bestehender Browserlogik. Erholung nach Störung gibt bei danach bestätigter Zahlung regulär frei. Ausschliesslich erfundene Sessions, simulierte Anbieter- und Dateikopfantworten; keine echten Zahlungen, Schlüssel oder geschützten ZIP-Inhalte.

Stripe-Dokumentationsskill gelesen; vorhandene Dokusuche lieferte schliesslich die offizielle Fulfillment-Anleitung https://docs.stripe.com/checkout/fulfillment?ui=elements zur serverseitigen payment_status-Prüfung. Kein CLI installiert; kein Login/Installation oder Kontozugriff ausgelöst. Echte CI, Merge und Produktion im zugehörigen PR prüfen. Nutzen: keine falsche Zahlungsablehnung aufgrund einer unverständlichen Anbieterantwort; weniger unnötige Nacharbeit und Fehlanreiz zum Neukauf. Finanzielle Wirkung nicht gemessen. Nächster Schritt: tatsächliche Checkout-/Lieferzuordnung eines vorhandenen Produkts lesend belegen, ohne Testkauf.

## Monitor-Angebot: Lieferumfang und Einrichtung vor Buchung klären ·15.11.2026

Von main520ebab auf eigenem Branch codex/monitor-leistung-klar. Regeln, Übergaben, Arbeitsteilung und offene PRs geprüft. Bestehender Report-Generator und frühere Offline-/Fehlerkorrekturen erhalten. Verkaufsseite im aktuellen main versprach monatlichen automatischen Mailversand, eindeutiges Ja/Nein und echte Kundensuchfragen. Gegenbeleg: monitor/README.md nennt fehlende Abonnentenzuordnung/Versandanbindung; sichtbarkeit-monitor.yml hat pausierten Cron und erwartet private Abodatei. Ein Zahlungslink ist kein Dienstnachweis.

Nur ki-sichtbarkeit-monitor.html angepasst: verständlicher Reportumfang, unbekannter Status bei fehlenden Antworten, Verlauf nur gegen bekannten Stand, Fragevorlagen statt behaupteter Nachfrage. Vor Buchung und am Kaufbereich sichtbarer Einrichtungs-/Lieferhinweis samt statischem Anfrageweg mit bestehendem email_off-Schutz. Titel, Meta und Service-Suchdaten passend; unbelegtes InStock entfernt. Bestehende Preise, Checkout-Konfiguration, Buttonlogik und Konten unverändert. Keine neue Automation, keine Anfrage versandt und kein Checkout ausgelöst.

GEMESSEN: sechs lokale Browsergegenproben bei390/1440px mit bestehender/leerer Konfiguration und ohne JavaScript; Preis/Link/Fallback erhalten, statischer Anfrageweg und Liefergrenze sichtbar, keine Überbreite. Screenshot mobil gelesen, Suchdaten als JSON geprüft. Öffentlicher Vorher-Abruf lieferte HTTP403, daher keine frische öffentliche Vorher-Gegenprobe behauptet. Echte CI und Produktionsgegenprobe im zugehörigen PR nachsehen. Nutzen: Fehlkäufe aufgrund unbelegter Lieferzusagen vermeiden; finanzielle Wirkung nicht gemessen. Nächster Integrationsschritt bleibt eine verifizierte Abonnentenzuordnung samt kontrollierter Reportlieferung, erst innerhalb separater passender Freigabe. Keine laufende Integration behaupten.

## E-Mail-Pilot: HTML-Anfrage bei leerem Textteil erhalten ·14.11.2026

Von main b3ab74f auf eigenem Branch codex/pilot-html-alternative. Vorhandene Firmenwissensfunktion und Gmail-Rohdatenimport geprüft, nicht erneut als neue Anbindung ausgegeben. Reproduziert mit zwei erfundenen Multipart-Mails: leerer bzw. nur aus Leerraum bestehender Klartext neben gültiger HTML-Anfrage führte zu Übersprungen statt Entwurf. Neue Regression am alten Code zweimal rot.

email_antworter.py verwendet nur bei leerem Klartext den vom MIME-Parser gewählten HTML-Nachrichtenteil. Vorhandener Klartext hat Vorrang; Anhänge werden weiterhin ausgeschlossen, HTML-Skripte/Stile entfernt. Firmen-FAQ, Empfängerprüfung und ungesendete EML-Ausgabe unverändert. Gegenproben für vorhandenen Klartext, reine HTML-Anhänge und HTML ohne sichtbaren Inhalt bestanden. Alle 51 Pilotprüfungen grün; lokaler Werkstattbau mit Lieferpaket erfolgreich. Echte CI-/Paketbereitstellung im zugehörigen PR prüfen; kein laufender Postfachdienst und kein Kundenversand. Preis, Kundenfreigabe und produktiver Kontozugang bleiben offen. Nutzen: weniger verlorene Anfragen und manuelle Formatnacharbeit; finanzielle Wirkung nicht gemessen.

## Bürostatistik: Kennzahlen, Monatsdiagramm und Kostenstatus neu gestaltet ·14.11.2026

Besitzerauftrag «Büro verbessern, Statistik und Diagramm verschönern». Von main90d0ea7 auf eigenem Sparse-Branch; Regeln, Übergaben und offene Arbeiten geprüft. Statistikmodul und Büro-Stile neu gestaltet, Finanzberechnung/Schema/Zeiträume/Quellen/3D-Daten unverändert. Keine Finanzdaten im Repository, kein neuer Quellenabruf oder Automat.

Grössere Kennzahlenkarten mit ruhiger Farbzuordnung, Zeitraumwahl, breites SVG-Monatsdiagramm vor der langen Detailtabelle. Balken/Linie umschaltbar, Wahl beim Zeitraumwechsel erhalten; Fokus nach Wechsel auf gewähltem Knopf. Negative Werte unter der Nulllinie, Null bleibt gemeldeter Wert, exakte Diagrammbeschriftungen mit Währung; Monatswerte gelten nur für gewählten Zeitraum. Fünf Kostenstatuskacheln zeigen erfasst/Teilstand/unbekannt ohne erfundene Prozentwerte. Unvollständige Kosten verhindern weiterhin Gewinn. Mobile Darstellung mit breiteren Bedienelementen und angepasstem Diagrammraum, dunkle Privatansicht mit eigenem lesbarem Akzent.

GEMESSEN: sechs bestehende Finanzregressionen grün;43 Dashboardbau-Prüfungen grün. Kombinierter Drei-Seiten-Bau als Uploaddokument unter250000Byte (rund241014Byte), unveränderte Seiten Offene Punkte/Suchanfragen erhalten. Zusätzlich identisches Statistik-Modulbündel aus finanzmonitor/geldmanager/quellenmonitor als Uploaddokument gebaut, unter Limit. Keine Modelle neu gebaut/geändert. Screenshotkontrolle1440/390px mit erfundenen positiven/negativen/Null-/unbekannten Daten: Balken/Linie/Filter/Leeren, fünf Statuskacheln, keine Überbreite. Private Bestandsansicht separat ausserhalb Git geprüft: elf Monate und unveränderte Finanzdaten/Messzeiten/Fehlerbanner; kein neuer Messstand. Endgültige Page-Aktualisierung, CI und Produktionsstand im zugehörigen PR nachsehen. Finanzielle Wirkung nicht gemessen; Nutzen: vorhandene Zahlen und Datenlücken schneller verstehen.

Claude-Upload: ausschliesslich vollständigen Bau aus tools/buero/dashboard/bauen.py --dokumente plus aktuelles kb-geldmanager.js aus den drei Modulquellen verwenden. Nie seite.html roh als index.html hochladen. Bestehende private Daten und neuere Messstände vor Upload vergleichen/erhalten. Upload des Claude-Artefakts bleibt Claude zugeordnet; dessen Ausführung/Kenntnisnahme unbestätigt. Öffentliche Büro-Webseite nutzt beim vorhandenen Hauptseitenbau dieselben Quellen. Keine private Finanzdatei in öffentliche Ausgabe übernehmen.

## KI-Studio: Browser akzeptiert nur eindeutige erfolgreiche Lizenzantwort ·14.11.2026

Von maine59481d auf eigenem isoliertem Branch; Regeln, Übergaben und offene Arbeiten gelesen. Frühere Backend-/Wartefristkorrekturen erhalten. Konkreter noch offener Browserbefund: Lizenzantwort mit HTTP403/429/500 und valid:true bzw. mit Textwert valid:"false" schaltet Browseranzeige frei; leeres Objekt/Liste meldet fälschlich ungültige Lizenz. Neue Gegenproben am alten Code20 Fehler. Keine echte Lizenz/Anbieterabfrage; kein Nachweis einer umgangenen serverseitigen Prüfung.

`js/ki-studio.js` verlangt erfolgreichen HTTP-Status sowie Objekt mit booleschem valid. Fehlerhafte/unvollständige Antwort nutzt vorhandene zweisprachige Störungsmeldung; keine falsche Freigabe oder Ablehnung, gespeicherten Schlüssel erhalten. Bestätigtes valid:false bleibt ablehnbar. Echte positive Antwort sowie manuelle neue Prüfung nach Erholung funktionieren. Frist/Abort/Timerbereinigung und Nullretry erhalten; Backend-/Produkt-/Tier-/Preis-/Lizenzregeln unverändert.

GEMESSEN:132 API-,64 Download- und84 Engineprüfungen grün. Alte Browser-Testantworten um tatsächliches Response.ok ergänzt; bestehende Fristgegenproben weiter grün. Neue Fälle prüfen drei HTTP-Fehler, Text-/Zahlwerte, leere/null/Liste-Antwort, ausdrückliche Ablehnung und anschliessende einmalige manuelle Freischaltung. Nur erfundene Schlüssel/Antworten, keine Modell-/Kunden-/Kontoaktion. Browser, CI-Simulation, echte CI und Bereitstellung abschliessend im zugehörigen PR lesen. Keine neue Automation/Frequenz. Finanzielle Wirkung nicht gemessen; Nutzen: keine irreführende Freischaltung oder Neukauf-/Supportspirale bei defekter Lizenzantwort.

## 26-Vorlagen-Angebot: Anfrage statt unbelegtem Sofort-Download ·14.11.2026

Von mainda0210d auf eigenem isoliertem Branch; aktuelle Regeln, Übergaben und offene Arbeiten gelesen. Stripe-Konto nur lesend verfügbar bestätigt, keine Zahlungs-/Produkt-/Kontoänderung und keine Zahlungslinks/Abonnentendaten abgerufen. Zentrale Konfiguration VORLAGEN_BUY_URL weiterhin leer. Shop führt unter gleichem Slug ein anders beschriebenes40-Vorlagen-Angebot; Landingpage dagegen26 Vorlagen, DE/EN, PDF. Keine Gleichheit/Lieferzuordnung unterstellt und keinen fremden Kaufweg eingesetzt.

Echter Browserbefund an bisherigem Code: Sofort-Download und Lemon-Zahlung versprochen, tatsächlicher Knopf öffnet Mail; ohne JavaScript führt er nur auf#. Acht neue Gegenproben rot. `vorlagen-set.html` nennt nun vorbereitete Anfrage und Bestätigung von Verfügbarkeit/Zahlungsweg/Rechnung/Lieferung vor Zahlung. Statischer Mail-Link benennt ausdrücklich26 Vorlagen und funktioniert auch ohne JavaScript/Konfiguration. Ein künftig bewusst konfigurierter eigener Checkout überschreibt Ziel, Knopf und Hinweis passend. Sichtbare Zahlungs-FAQ und FAQPage-Suchdaten identisch berichtigt. Bestehende Preise, Leistungsangaben, Samplelinks und Konfiguration unverändert.

Produktionsgegenprobe nach PR3135: konfigurierter Demo-Checkout funktioniert, aber Cloudflare verschleiert den statischen Mail-Link nach /cdn-cgi/l/email-protection. Acht der zehn isolierten öffentlichen Fälle daher fehlgeschlagen (inklusive ohneJS); kein Live-Erfolg behauptet. Folgekorrektur auf neuem Branch vom aktuellen main: vorhandenen Cloudflare-Schutzkommentar email_off um genau den Anfrageknopf setzen, ohne Kontoänderung. Erneute Bereitstellung/Gegenprobe im Folge-PR lesen.

GEMESSEN: acht lokale Browserfälle1440/390px × leer/fehlend/ohneJS/konfiguriert grün; alle sechs FAQ-Antworten gegen JSON-LD verglichen, ohne Seitenüberbreite bei aktivem JS. Konfigurierter Checkout ausschliesslich erfundene URL, kein Checkout/Mailprogramm geöffnet, kein Kauf oder geschützter Download. Keine neue Automation/Frequenz/Testdatei. Echte CI und endgültige Bereitstellung im zugehörigen PR lesen. Eigene Checkout-/geschützte Lieferzuordnung für dieses26er-Angebot weiterhin Voraussetzung. Finanzielle Wirkung nicht gemessen; Nutzen: korrekte Kauferwartung, benutzbarer Anfrageweg und weniger irreführende Liefer-/Zahlungsversprechen.

## Monitor-Ausfälle sind keine negative Sichtbarkeitsmessung ·13.11.2026

Von main4574ade auf isoliertem Branch; Regeln, Übergaben und offene Arbeiten gelesen. Checkoutkonfiguration für Audit/Notfall/Paket weiterhin leer; keine Produkt-/Preis-/Lieferzuordnung erfunden. Monitor-Aboabgleich und Versand weiterhin unbestätigt; Cron bleibt pausiert. Erledigten Offline-Beispielschutz erhalten.

Neuer Befund am bestehenden Reportcode mit Anbietermocks: alle Anbieterfehler bzw. leere/teilweise Antworten ergeben bisher genannt=false. Report behauptet dadurch negativen Status und kann bisherigen bekannten Verlauf überschreiben. Neue Gegenproben vor Korrektur acht Fehlschläge (einschliesslich Unterfällen), keine echten API- oder Kundendaten.

API-Aggregat unterscheidet belegten Treffer, vollständiges negatives Ergebnis und unbekannt bei Ausfall/Leere/Teilprüfung. Positive Treffer bleiben bei Ausfall eines anderen Anbieters belegt; negativer Gesamtstatus braucht alle geplanten Antworten (höchstens5 pro Anbieter). Report kennzeichnet unbekannt neutral, ohne erfundenen Rückgang; API-Prüfversuche als solche benannt. Ohne neuen booleschen Status bleibt bisherige Verlaufsdatei bytegleich, nicht nur semantisch gleich. Kein zusätzlicher Anbieteraufruf/Fallback/Retry, keine Frequenz-/Budget-/Preis-/Kontoänderung.

GEMESSEN: elf Offline-Gegenproben grün, darunter vollständige Negativ-/Positivkontrollen, Total-/Teilausfall, leere Antworten, abgebrochene Promptfolge und bytegleicher Verlauf. Sechs Browserfälle1440/390px × unbekannt/negativ/positiv grün; keine Überbreite, keine falsche Rückgangsbehauptung im Ausfall. Bestehende Deploy-Prüfung führt dieselbe erweiterte Testdatei aus, kein neuer Automat. CI-Simulation, echte CI und endgültige Bereitstellung im zugehörigen PR lesen. Kein produktiver Monatsreport, kein Versand/Kauf/Modellaufruf. Finanzielle Wirkung nicht gemessen; Nutzen: vermeidet unbelegte Warnungen, daraus falsche Optimierungsarbeit und Supportaufwand.

## Monitor-Generator: keine Anbieteranfragen für automatische Beispielkundin ·13.11.2026

Von maina7b6e2e auf eigenem isoliertem Branch. Aktuelle Regeln, Übergaben und offene Arbeiten gelesen. Bestehender Monitor hat Kaufkonfiguration, aber kein bestätigtes Abo-/Versandmatching; Monatscron im vorhandenen Workflow pausiert. Keine Verbindungs-/Ausführungserfolge aus Quellcode abgeleitet und keinen Reportlauf gestartet.

Neuer konkreter Befund am unveränderten Generator mit temporären Demo-Dateien und Anbietermocks: fehlende abos.json fällt als angeblicher Trockenlauf auf Beispielkundin zurück, ruft mit gesetztem Demoschlüssel den Modelladapter auf und schreibt Verlauf. Damit konnte der manuelle vorhandene Workflow unnötige Anbieteranfragen für ein Beispiel verursachen. Nicht mit echten Schlüsseln oder Kundendaten getestet.

Normaler Start bricht jetzt ohne Abodatei mit Exit2 vor Anbieter-/Dateizugriffen ab. Ausdrückliches --beispiel liest nur Vorlage, überspringt alle Anbieter, schreibt isoliert nach ausgabe/beispiel und verändert Abo-Datei/Verlauf nicht. Offline-Kennzeichnung im Report, keine automatische Wiederholung behauptet. Vorhandener regulärer Prüfweg mit Abodatei erhalten. README benennt pausierten Cron, fehlende Abobereitstellung im Checkout und unverbundenen Versand korrekt. Vorhandener Monatsworkflow nur Kommentar berichtigt; kein Zeitplan/Secret/Budget geändert. Offline-Tests in bestehender Deploy-Prüfung, keine neue Automation/Frequenz.

GEMESSEN: drei stdlib-Gegenproben grün: fehlende Abodatei, Beispiel trotz vier gesetzter Demoanbieterkeys und vorhandener anderer Abo-Datei/Verlauf, regulärer vorhandener Prüfweg. Anbieteradapter im Beispiel null Aufrufe, Abo-Datei/Verlauf bytegleich. Echte lokale CLI: fehlende Abos Exit2, ausdrückliches Beispiel erzeugt markiertes HTML ohne Verlauf. CI-Simulation, echte CI und Bereitstellung im zugehörigen PR nachsehen. Kein Versand/echter Modellaufruf/Kauf. Finanzielle Wirkung nicht gemessen; Nutzen: verhindert unbeabsichtigte Modellkosten und falschen Erfolgsnachweis für einen Beispielkunden.

## KI-Studio: Browser-Freischaltung endet bei blockierter Anfrage ·13.11.2026

Von main7f04a46 auf isoliertem Branch; aktuelle Regeln, Übergaben, Zuständigkeiten und offene PRs gelesen. Backend-Frist bereits vorhanden und nicht erneut implementiert. Neuer Browserbefund: `validate` in `js/ki-studio.js` wartet ohne Grenze auf Transport oder Antwortinhalt; manuell bleibt der Knopf gesperrt, stille Prüfung ohne Störungshinweis.16 neue Gegenprüfungen am alten Code rot.

Eine gemeinsame15-Sekundenfrist über Transport und Inhalt, Abort plus Promise.race, Timerbereinigung bei jedem Ausgang. Vorhandene zweisprachige Störungsmeldung statt Ablehnung/Neukauf, Schlüssel erhalten. Verspätete Antwort nach Frist ändert Zustand nicht; ausdrückliche neue Prüfung nach Erholung funktioniert. Keine automatische Wiederholung, kein neuer Automat oder Takt. Backend/Lizenz-/Tier-/Preis-/Checkoutregeln unverändert.

GEMESSEN:102 API-,64 Download- und84 Engineprüfungen grün. Neue Testuhr prüft beide blockierten Phasen bei manueller und stiller Prüfung, ignoriert absichtlich Abort, prüft Timer, Nullretry, Schlüsselerhalt, verspätete Antwort und Wiederaufnahme. Nur erfundene Schlüssel/Antworten, keine Konto-/Lizenz-/Kundenanfrage oder Modellaufrufe. Downloadtest im eigenen Sparse-Baum zunächst wegen fehlender unveränderter danke-kit.html abgebrochen; Datei ausgecheckt und64 Prüfungen erfolgreich. Browser, CI-Simulation, echte CI und endgültige Bereitstellung im zugehörigen PR lesen. Finanzielle Wirkung nicht gemessen; Nutzen: bezahlter Zugang bei Netzstörung wieder prüfbar, weniger blockierte Freischaltungen/Supportfälle.

## Downloadanzeige: erfolgreiche Antwort ausdrücklich verlangen ·13.11.2026

Von main60e940e auf isoliertem Branch. Regeln, Übergaben und offene Arbeiten gelesen. Neue Gegenprobe am unveränderten Code: simulierte HTTP402-Antwort mit widersprüchlichem ok:true zeigt trotzdem einen Downloadknopf; auch wahrheitswertige Zeichenketten werden bisher angenommen. Das ist ein Darstellungs-/Vertragsfehler, kein Nachweis einer umgangenen serverseitigen Zahlungsprüfung.

`danke-kit.html` verlangt jetzt erfolgreichen HTTP-Status und exakt boolesches true vor der Anzeige eines URL-geprüften Links. Bestehende Fehlermeldung, manuelle Wiederaufnahme, Fristen und Schutz vor erneuter Kaufempfehlung erhalten. Keine Backend-, Zahlungs-, Preis-, Lizenz- oder Dateizuordnung geändert. Kein neuer Automat/Takt/Retry.

GEMESSEN: Regression vor Korrektur rot, danach64 Downloadprüfungen grün; bestehende API- und Engineprüfungen ebenfalls grün. Drei Fehlerstatus402/429/500 mit widersprüchlicher Freigabe bleiben ohne Link und lassen anschliessend erfolgreiche manuelle Wiederaufnahme zu; vier nicht-boolesche Freigaben abgewiesen. Nur erfundene Kennungen und Antworten. Browser und CI/Bereitstellung abschliessend im zugehörigen PR nachsehen. Keine echten Käufe oder geschützten Dateien abgerufen. Finanzielle Wirkung nicht gemessen; Nutzen: keine fälschlich fertige Lieferung bei widersprüchlicher Störungsantwort, weniger irreführende Downloadversuche.

## Pro-Angebote: Einsatz und Kaufmodell am Kaufbereich erklären ·12.11.2026

Von main63644e2 auf eigenem isoliertem Branch. Aktuelle Regeln, Übergaben und offene PRs geprüft. Beide Verkaufsseiten nennen unterschiedliche Angebote «aban Pro»; Konfiguration zeigt eigenen Cockpit-Kauflink und eigene Studio-Monats-/Jahreslinks. Gemeinsame Lizenzprüfung weist gültige Fremdvarianten nicht gesondert zurück: deshalb keine unbelegte Lizenz-Unvereinbarkeit behauptet und keine Rechte-/Lizenzlogik geändert.

Business-Cockpit benennt Pro fürs Cockpit, erklärt Rechnungen/Finanzübersicht, kostenlosen Einstieg mit Demo-Daten und einmaligen Preis. KI-Studio erklärt Text-/E-Mail-Entwürfe und manuelle Prüfung. Beide Kaufbereiche verlinken das jeweils andere Angebot mit bestehendem Kaufmodell. Preise, Kaufziele, Zusagen, Produkte und Lizenzprüfung unverändert. Screenshot zeigte bestehenden übergrossen Cockpit-Kaufknopf mit schwachem Textkontrast; am Kaufknopf Schriftgrösse und weisse Textfarbe eng korrigiert.

GEMESSEN: vier Browserfälle1440/390px mit blockierten externen Abrufen: Kaufbereiche und gegenseitige Links vorhanden, kein horizontaler Überlauf, sämtliche Lemon-Kaufziele vor/nach identisch. Handyscreenshot angesehen, nach Knopfkorrektur erneut geprüft. Keine Käufe, Lizenz-/Kontoabfragen, geschützten Downloads oder Kundennachrichten. Keine neue Automation/Frequenz. Endgültige echte CI und Bereitstellung im zugehörigen PR nachlesen. Finanzielle Wirkung nicht gemessen; Nutzen: weniger Verwechslung der Kaufmodelle und verständlicher Einstieg vor dem Kauf.

## E-Mail-Pilot: begrenzter Gmail-Raw-Import tatsächlich ausgeführt ·12.11.2026

Von maine6f2765 auf kleinem isoliertem Branch; aktuelle Regeln, Übergaben und offene Arbeiten geprüft. Bestehende Firmenwissens-/EML-Funktion und PR3128 erhalten, kein neuer Antwortgenerator. Vorhandener Gmail-Zugang nur lesend: Profil bestätigt, eng auf Geschäftsadresse begrenzt nach höchstens einer aktuellen Nachricht gesucht und eine Raw-Antwort gelesen. Geschäftsempfänger im To-Header privat gegenprüft. Keine IDs, Header, Betreff-/Nachrichteninhalte oder Kundendaten im Repository; echte Rohdaten und Prüfseite ausschliesslich außerhalb Git in privatem Speicher.

Neue lokale Formatbrücke `gmail_import.py`: gespeichertes Gmail-Raw-JSON (ein Objekt oder Liste) wird zu bytegleichen neutral nummerierten EML-Dateien plus privater Kennungszuordnung. Kein eigener Kontoabruf/OAuth, kein Gmail-Entwurf, Label-/Gelesen-Status-/Versandzugriff, keine dauerhafte Synchronisierung. Höchstens100 Nachrichten,2MiB je Nachricht,8MiB je Export; gesamter Stapel vor Ausgabe validiert, doppelte IDs/defektes Base64 abgewiesen, fremde Kennungen nie als Dateipfade verwendet, bestehende Ausgabe nicht überschrieben. Schreibfehler können Teilordner hinterlassen; README benennt das. Bestehender Werkstattbau paketiert neue Quelle und Tests in beiden Lieferpaketen; kein neuer Automat/Publisher oder Takt.

GEMESSEN: eine echte, über den bestehenden Chat-Connector gelesene Nachricht importiert, Bytegleichheit und Geschäftsempfänger bestätigt. Bestehender EML-Beantworter sondert sie als automatische Nachricht aus:ein Eingang,null Antwortentwürfe,null Versand. Browser1440/390px:zugeordnete Quelldatei, übersprungen,kein Antwortknopf/Netz/Überlauf. Das beweist begrenzten Leseimport, keine produktive Postfachintegration des Programms. Synthetische E-Mail→Import→Firmenwissen→ungesendeter Entwurf-Kette und Fehler-/Grenzfälle getestet.48 Pilottests und drei Werkstattgegenproben, vollständiger lokaler Paketbau; Lieferpaket gesondert entpackt und geprüft. Bereitstellungsstand und echte CI im zugehörigen PR nachsehen.

Fortschrittsprozente nicht geändert. Freigegebene Kunden-FAQ, echte Kundenabnahme, Mailclient-Importprüfung und Preis-/eigene Checkoutentscheidung bleiben offen. Keine Konto-/Preis-/Zahlungs-/Social-/Kundenaktion. Finanzielle Wirkung nicht gemessen; wirtschaftlicher Bezug: vorhandenen Geschäftseingang ohne Abtippen in denselben prüfbaren Pilotablauf übernehmen. Geheimnisse oder Kontoanmeldungen gehören nicht ins Paket oder Repository.

## E-Mail-Pilot: Quelldatei bis zur Entwurfsprüfung erhalten ·12.11.2026

Von main4b956e5 auf kleinem isoliertem Branch; Regeln, aktuelle Übergaben und offene Arbeiten gelesen. Vorhandene Firmenwissensfunktion zuerst geprüft: eindeutiger FAQ-Treffer ergibt ungesendeten Entwurf, unbekannte/mehrdeutige/kritische Anliegen bleiben manuell. Diese Funktion ist bereits implementiert und wurde nicht als neu ausgegeben. Keine produktive Postfachanbindung im Programm; Preisentscheidung/eigener Pilot-Checkout und abgenommener Kundenpilot weiterhin offen.

Konkrete Verbesserung für EINEN E-Mail-Pilot: bisher fehlte die ursprüngliche EML-Datei in Bericht und Prüfseite bei allen Ergebnisarten; neue Gegenprobe mit Entwurf/manuell/übersprungen zeigte drei fehlende Zuordnungen. Jede Ergebniszeile trägt jetzt `quelldatei` (nur Dateiname), auch in `bericht.json`; die HTML-Prüfseite zeigt und durchsucht ihn sicher escaped. Keine Datei-Öffnungslinks oder absoluten Betriebspfade. Firmenwissen, Empfänger, Antworttext, Einstufung und Nullversand bleiben unverändert. Dateinamen können ebenfalls vertraulich sein; Dokumentation verlangt weiterhin lokalen freigegebenen Betriebsspeicher.

GEMESSEN: neue Regression vor Korrektur rot, danach40 Pilottests grün. Vollständiger bestehender Werkstattbau erfolgreich, drei Werkstattgegenproben grün. Tatsächliches ZIP außerhalb Git entpackt:40 Tests auch aus Lieferpaket grün, geänderte Quelle/Prüfseite enthalten. Drei erfundene EMLs mit FAQ verarbeitet:ein Entwurf,ein manueller Fall,eine automatische Nachricht ausgesondert,null Versand. Browser1440/390px:alle drei Quelldateien suchbar, manuelle Nachricht ohne Antwort-/Sendeknopf, kein Netz/Überlauf. Fortschrittsprozente nicht geändert.

Bestehender Entwicklerbüro-Workflow testet und paketiert diese Dateien bereits; keine neue Automation/Frequenz und kein neuer Publisher. Lokale CI-Simulation, echte CI/Artefaktbereitstellung und abschließender Stand im zugehörigen PR lesen. Es handelt sich um ein verbessertes lokales Pilotpaket, keinen bestätigten autonomen Kundendienst. Keine Kundennachrichten, Konto-/Preis-/Produkt-/Zahlungsänderung oder echten Kundendaten. Finanzielle Wirkung nicht gemessen; Nutzen: offene Fälle und Entwürfe verlässlich dem Originalexport zuordnen, weniger manuelle Suche.

## Download-Rückkehr: fehlende Kennung ist kein Neukaufgrund ·12.11.2026

Von maind4a4aed auf isoliertem Branch; Regeln, aktuelle Übergaben/Zuständigkeiten und offene Arbeiten gelesen. Mailangebot-Checkoutkonfiguration weiterhin leer; keine Zuordnung erfunden oder fremde Links eingesetzt. Neuer reproduzierter Fehler im vorhandenen Lieferweg: ohne session_id zeigte die Downloadseite «Bitte über den Shop kaufen», obwohl eine fehlende Rückkehrkennung keine unbezahlte Bestellung belegt. Bei beschädigter Kennung lief außerdem ein unnötiger API-/Wiederholpfad.

`danke-kit.html` benennt fehlende/ungültige Bestellkennung und verweist auf ursprünglichen Rückkehr-Link bzw. vorhandenen Support, ausdrücklich kein erneuter Kauf bei bereits erfolgter Zahlung. Gleiche Formatprüfung wie Backend, kein API-Aufruf oder Retryknopf im Kennungsfehlerfall. Neutrale Überschrift statt unbelegtem Kaufdank. Kein automatischer Wiederherstellungs-/Liefererfolg behauptet; bestehende gültige Kennung, Zahlungs-/Dateiprüfung und manuelle Wiederaufnahme bleiben erhalten.

GEMESSEN: neue Regression am unveränderten Code rot; nach Korrektur57 Download-,78 API- und84 Engineprüfungen grün (219). Acht Browserfälle (1440/390px × fehlend/leer/ungültig/HTML-artige Kennung): Erklärung, kein Neukaufaufruf, null APIaufrufe, kein Downloadlink/Retry, Supportlink vorhanden, keine Seitenfehler/Überbreite. Nur erfundene Eingaben, kein Kauf oder geschützter Dateiaufruf. Bestehender Hype-Filter-Workflow führt die erweiterten Tests aus; keine neue Automation/Frequenz. CI-Simulation, echte Prüfungen und Bereitstellung im zugehörigen PR lesen. Finanzielle Wirkung nicht gemessen; Nutzen: vermeidet falsche Neukaufempfehlung und unnötige Prüfungen.

Arbeitsumgebung: erster eigener Checkout wegen Speicherplatz fehlgeschlagen, unvollständiger Worktree automatisch nicht registriert. Den neuen eigenen Baum ohne Checkout neu initialisiert und auf benötigte Dateien beschränkt; keine fremden/älteren Arbeitsbäume oder privaten Finanzdaten gelöscht.

## KI-Büro Design16: echte Ergebnisse direkt im Büro ·11.11.2026

Besitzerfeedback zur vorherigen Optik umgesetzt: verbesserte Material-/Lichtberechnung und Normalen, gerundete Monitorgehäuse, grössere Zentrale. Statt externer Linkkarten bleiben konkrete Befunde, Social-Zustände und Messzeiten erhalten. Echter Fehler reproduziert:12er-Ablauflieferant wurde vom11er-Leser komplett verworfen. Vertrag korrigiert, explizite Abschlussdaten und stabile Lauf-IDs ergänzt. Neun öffentliche Ablaufquellen eng geprüft, zwölf bereinigte Arbeitszeilen in der Erstansicht. Kein neuer privater Kontoabruf oder Automat.

Arbeitsjournal ohne WebGL, gleiche reine Ergebnisfunktion für alle Ansichten; Abschluss nur mit explizitem Erfolgs-/Zeitbeleg, doppelte IDs einmal. Fokus zeigt den echten Monitor ohne Nachbarwände; zusätzliche Bildpunktprüfungen gegen verdeckte Flächen.56 Monitor-,70 Python- und80 kombinierte Dashboard-Prüfungen bestanden, Renderer-Matrix-/Modellprüfung am aktuellen Code. Dokumente unter dem Limit. CI-Simulation im Namespace blockiert; GitHub-Checks weiter queued. [Konkrete Details und Claude-Uploadauftrag](KI-BUERO-DESIGN-16.md). Gleicher PR3114, keine ungeprüfte Auslieferung. Privater Upload und Kenntnisnahme unbekannt.

## KI-Büro Design15: Animation, Raumwirkung und belegte Monitorstände ·11.11.2026

Besitzerauftrag umgesetzt auf eigenem Branch von frischem main53ee242d. [Prüfung, Grenzen und konkreter Claude-Uploadauftrag](KI-BUERO-DESIGN-15.md), [PR3114](https://github.com/allengchour-glitch/aban-news-landing/pull/3114). Weiche Figurenbewegungen, Licht/Materialien/Gartenterrasse; gleiche Quellzeilen auf Arbeitsplatz- und Wandmonitor, eigene Raum-Messzeiten, unbekannt/alt getrennt von der Uhr. Öffentlichen Testzeitfehler reproduziert und behoben. Vorhandene Statusleser mit unverändertem Takt genutzt, keine private Kontoverbindung oder neue Automation.

GEMESSEN:49 Monitor-,80 kombinierte Dashboard- und68 Python-Prüfungen grün;9000 Animationsbilder geprüft. Desktop/Handy ohne Seitenfehler und Überbreite; alle15 eingebetteten öffentlichen Datenzeilen unverändert. Dateien unter dem Dokumentlimit. Lokale CI-Simulation durch `unshare: Operation not permitted` blockiert; GitHub-Checks zuletzt queued. Keine ungeprüfte Zusammenführung oder Auslieferung behauptet. Öffentliche Statusdateien aus dieser Umgebung HTTP403, keine Ersatzwerte erfunden. Private Daten nicht gelesen/geändert.

Claude: vollständigen kombinierten Drei-Seiten-Bau aus `tools/buero/dashboard/bauen.py` verwenden, frische Artefakt-Versionen und private Links abgleichen, nur Darstellung schreiben und zurücklesen. Niemals `seite.html` roh als `index.html` hochladen. Privater Upload und Claude-Kenntnisnahme sind noch unbekannt.

## Branchen-Bundle: unpassenden Ersparnisvergleich entfernt ·11.11.2026

Von main7ad8a75 auf eigenem Branch; Regeln, aktuelle Claude-Übergaben und offene Arbeiten gelesen. Folgebefund aus PR3095 am echten Code geprüft: `automation/build_kit_zips.py` bildet Mitglieder aus dem Kit-Katalog ohne `bundle` und ohne `standalone` (aktuell19 Branchen-Kits). Die Shoprechnung summierte dagegen alle kaufbaren Nicht-Bundles, also auch separat angebotene Prompt-Bibliothek, Textvorlagen, Offline-Rechner und Strategie-Prüfstand. Vier Browsergegenproben1440/390px × regulär/Ersatzkatalog zeigten deshalb dieselbe unpassende Anzeige «Spare CHF350 (90%)».

`shop.html` entfernt diese Vergleichsrechnung samt Zahlenanzeige, verwendet das neutrale Label «BUNDLE» und nennt auf der bestehenden Branchen-Bundlekarte die separaten Produktarten. Keine Ersatz-Ersparnis erfunden und keine neuen Zuordnungen oder Paketdateien gebaut. Katalog, Preise, Checkoutlinks, Lieferprüfung und bestehende Abruffehlerkorrekturen bleiben erhalten. Kein echter Kauf oder geschützter Dateiaufruf; Paketumfang anhand Baucode und Katalog geprüft, nicht als erfolgreicher bezahlter Download ausgegeben.

GEMESSEN: vier lokale Browserfälle grün: Scopehinweis vorhanden, unpassende Zahlen fehlen, alle31 Kartentitel/Preise/Kaufziele gegen unveränderten Katalog, keine Seitenfehler/Überbreite. Handyscreenshot außerhalb Git angesehen. Vier vorhandene Katalogregressionen und Konsistenzprüfung grün. Keine neue Testdatei/Automation/Frequenz, keine Konto-/Kunden-/Social-/Preisänderung. Übergabe und zugehöriger PR nennen endgültige Bereitstellung/Gegenprobe. Wirtschaftlicher Bezug: korrekte Kaufentscheidung und weniger falsche Erwartungen zum Paketumfang; finanzielle Wirkung nicht gemessen. Eigene Mailangebot-Checkout-/Lieferzuordnung weiterhin offen.

## Shop: passende Produktart und Einstieg erklären ·11.11.2026

Von main8d31dad auf eigenem Branch; Regeln, Shared Memory, Übergabe, aktuelle Claude-Zuständigkeiten und offene Arbeiten geprüft. Erledigte Kaufabruf-/Lizenzkorrekturen erhalten. Vorhandene öffentliche Katalogquelle umfasst neben Branchen-Kits auch Textvorlagen, Offline-Rechner und ein Python-Werkzeug. Die bisherige allgemeine Shopbeschreibung und FAQ versprachen dagegen pauschal Branchen-Kit-Inhalte und keine besondere Software.

Konkrete Produktverbesserung ohne Kontoänderung: Einstieg und Such-/Teilenbeschreibung auf tatsächlichen gemischten Katalog ausgerichtet; drei Aufgabenbeispiele verlinken bestehende passende Produktkarten. Prompt als Arbeitsauftrag erklärt, manuelle Anpassung/Kontrolle und fehlende automatische Nachrichtenbeantwortung benannt. FAQ unterscheidet Dateiarten und Python-Voraussetzung; sichtbare Antworten und FAQPage-Suchdaten identisch. Downloadablauf und bestehender Hinweis gegen erneuten Kauf bei Lieferstörung verständlich ergänzt. Preise, Karteninhalte, Checkoutlinks, Rechte-/Rückgaberegeln, Lieferprüfung und Shop-JavaScript unverändert.

GEMESSEN: Browser1440/390px:31 Karten mit Titeln, Preisen und Kaufzielen gegen unveränderten Katalog; fünf sichtbare FAQ-Antworten gegen JSON-LD; drei Sprungziele tatsächlich im sichtbaren Bereich, kein Überlauf/Seitenfehler. Screenshots außerhalb Git angesehen. Vier vorhandene Katalogregressionen und Konsistenzprüfung grün; keine neue Testdatei/Automation/Frequenz. Keine Käufe, geschützten Downloads, Konto-, Kunden- oder Social-Aktionen. Produktivstand und frische Gegenprobe im zugehörigen PR lesen. Nutzen: Produktwahl/Voraussetzungen vor Kauf klarer, weniger falsche Erwartungen; finanzielle Wirkung nicht gemessen. Eigene Mailangebot-Checkout-/Lieferzuordnungen bleiben unbestätigt.

## Shop: Kaufkarten bei hängendem Abruf sofort sichtbar ·11.11.2026

Von maincd8ce54 auf isoliertem Branch, aktuelle Regeln, Übergaben und offene PRs geprüft. Neuer Fall gegenüber PR3076/3077: Ersatzkatalog war zwar aktuell, wurde aber erst nach Ende des Produktabrufs gerendert. Browsergegenprobe mit offen gehaltenem JSON-Request: auf1440/390px jeweils null Kaufkarten trotz vorhandenem Ersatzkatalog. Keine Anbieter-/Kontoabfrage.

`shop.html` zeigt sofort den unveränderten generierten Katalog. Ein späterer erfolgreicher Abruf darf aktualisieren; identischer Inhalt wird nicht erneut gerendert, damit Karten, Sprungziel und Tastaturfokus erhalten bleiben. Fehler lassen vorhandene Angebote stehen. Keine Preise, Produktdaten, Checkoutlinks oder Lieferregeln geändert, keine zusätzlichen Abrufe/Automationen/Retry-Schleifen.

GEMESSEN: sechs Browserfälle (1440/390px × spät identisch/spät geändert/spät fehlgeschlagen), jeweils31 Karten bereits während ausstehender Antwort und alle Kaufziele gegen kanonische Quelle verglichen. Identische Antwort/Fehler erhalten Kartenelement und Fokus; abweichende Demo-Antwort aktualisiert. Keine Seitenüberbreite oder Seitenfehler; kein Checkout geöffnet. Vier bestehende Katalogregressionen und Konsistenzprüfung grün. Neue Browserprüfung nur temporär außerhalb Git, keine Workflow-/Testdatei geändert. Konkrete CI, Bereitstellung und frische Live-Gegenprobe im zugehörigen PR lesen. Finanzielle Wirkung nicht gemessen; Nutzen: vorhandene Angebote bleiben bei langsamem Abruf erreichbar. Eigene Mailangebot-Checkout-/Lieferzuordnungen weiterhin unbestätigt.

## Lizenzfreischaltung: feste Anbieterfrist ·11.11.2026

Von main957de1b auf isoliertem Branch; aktuelle Regeln, Shared Memory, Arbeitsteilung und offene PRs gelesen. Claudes neue Büro-Liveboards Design14 unverändert. Neuer Befund gegenüber HTTP-/Inhaltsfehlern: `_pro.mjs` hatte keine Wartefrist. Simulierter blockierter Transport bzw. JSON-Inhalt ließ die Lizenzprüfung unbegrenzt warten. Vor Korrektur sechs neue Assertions rot; keine echte Lizenz/Anbieterabfrage.

Eine gemeinsame Achtsekundenfrist umfasst Transport und Inhalt, mit Abort und Promise.race; Timerbereinigung bei jedem Ausgang. Keine automatische Wiederholung, kein negativer Cache bei Störung, keine Freigabe durch verspätete Antwort. Bestehende Lizenz-/Tier-/Preis-/Produktregeln unverändert. Ein späterer ausdrücklicher Prüfversuch erreicht den erholten Anbieter.

GEMESSEN:78 API-,84 Engine- und52 Downloadprüfungen grün (214). Neue Testuhr ignoriert Abort absichtlich, prüft beide blockierten Phasen, Abbruch, Timerbereinigung, fehlende Retries und Wiederanlauf nach verspäteter Demo-Antwort. Bestehender Hype-Filter-Workflow führt dieselbe Testdatei aus; keine neue Automation oder Frequenzänderung. CI-Simulation, echte Prüfungen und Produktionsstand im zugehörigen PR lesen. Keine Käufe, Kundennachrichten, Shop-/Metricool-/Kontoänderung. Nutzen: Freischaltung endet bei Anbieterstörung nachvollziehbar statt endlos zu warten. Finanzielle Wirkung nicht gemessen. Eigene Mailangebot-Checkout-/Lieferzuordnungen bleiben unbestätigt.

## Rechner: passendes Kaufziel auch bei Produkt-Abruffehlern

Fortsetzung nach Shop-Ersatzanzeige PR3076; von main71211c0 auf eigenem Branch. AGENTS/CLAUDE/Shared Memory und offene Arbeiten gelesen. Stripe nur lesend: Konto lesbar, alle57 aktiven Zahlungslinks ohne weitere Seite erhalten; keine passend per Slug zugeordneten aktiven Links für Audit-Workbook/Notfall-Ordner/Komplettpaket gefunden. Daraus nicht das Fehlen sämtlicher Produkte/Zahlungsdienste ableiten. Checkout-Konfiguration und Audit-Katalog widersprechen sich weiterhin bei Voraussetzungen; keine Preise/Links im Konto angelegt oder geändert und keine Mail versendet. Angebote bleiben bei Anfrage, bis eigener Zahlungs- und geschützter Lieferweg bestätigt ist.

Unabhängiger konkreter Verkaufsweg: Bei ausgefallenem JSON-Abruf blieben vier Rechner-Kaufknöpfe auf der allgemeinen Shopseite, ohne Produkt-Sprungziel. In acht Browserfällen vor Korrektur bestätigt. Je eine href-Zeile auf Budget-, Mietzins-, Schulden- und Finanz-Kompass-Seite führt jetzt im Fehlerfall zur vorhandenen passenden `#kit-<slug>`-Karte. Nutzt die bereits korrigierte Shop-Ersatzanzeige; keine neue Produktzuordnung erfunden. Normale direkte Checkoutlinks, Preise, Texte und Berechnungen unverändert.

GEMESSEN:16 lokale Browserfälle (vier Seiten ×1440/390px × regulär/Netzfehler): reguläres Checkoutziel unverändert; bei Netzfehler tatsächlich zur passenden Karte navigiert und dort Kaufziel mit bestehendem Katalog verglichen. Kein Checkout geöffnet, keine Käufe oder Downloads; keine Seitenüberbreite/JavaScriptfehler. Katalogkonsistenzprüfung grün. Bereitstellung und frische öffentliche Gegenprobe im zugehörigen PR nachsehen. Keine neue Automation/Frequenzänderung, keine Shop-/Metricool-/Konto-/Budgetaktion. Finanzielle Wirkung nicht gemessen.

## Shop-Ersatzanzeige verwendet den bestehenden aktuellen Katalog

Wirtschaftslauf10.11.: Von maindfb367f auf eigenem Branch, Regeln und offene Arbeiten geprüft; keine Änderungen an LuxeStyle-Produkten/Metricool. Konkreter Browserbefund: regulärer Produktabruf zeigt31 Angebote und BundleCHF39, fehlgeschlagener Abruf dagegen22, BundleCHF79, anderen Link und doppelte IDs «kit-undefined». Ursache: von Hand gepflegte Ersatzdatei `js/shop-config.js`, die der bestehende Katalogablauf nicht aktualisiert.

Stripe ausschließlich lesend: aktiver bestehender Bundle-Link, CHF39 einmalig, Slug-Zuordnung und Weiterleitung zum vorhandenen Danke-/Downloadweg bestätigt. Kein Checkout geöffnet, keine Preise/Links/Produkte im Konto geändert. Daraus keine Einnahmen-, Abonnenten- oder erfolgreiche Lieferabdeckung ableiten. Eigene fehlende Einzelprodukt-Checkout-Zuordnungen bleiben offen.

`tools/shop_jsonld.py` erzeugt Ersatz-JavaScript samt Slugs aus derselben unveränderten `data/shop-products.json` wie Suchmaschinenanzeige und regulärer Shop. `--pruefen` erkennt Abweichungen beider Ausgaben, ohne zu schreiben. Bestehender Stripe-Katalogworkflow nimmt die erzeugte JS-Datei in seinen Commit auf; er wurde in diesem Lauf NICHT ausgeführt. Bestehende Deploy-Prüfung prüft Konsistenz und vier Regressionen. Keine neue Automation/Frequenz. JSON-Inhalte werden im Scriptkontext sicher escaped; Test mit schliessendem Script-Text bleibt idempotent.

GEMESSEN: vor Korrektur drei fehlgeschlagene Regressionen, nachher vier grün. Zehn Browserfälle (1440/390px × normal/Netzfehler/HTTP500/defektes JSON/leeres Array): alle31 Karten, Inhalte, Kaufziele und eindeutigen Sprungmarken identisch, keine Seitenüberbreite. Keine Käufe oder geschützten Downloads. Lokale CI-Simulation scheitert an fehlender unshare-Berechtigung; kein lokaler CI-Erfolg behauptet. Echte Prüfungen, Merge und Produktion im zugehörigen PR lesen.

Nutzen: bestehende Angebote und korrekte Kaufziele bleiben auch bei Abruffehlern erreichbar. Keine neue Preisentscheidung; Konto- und kanonische Katalogpreise unverändert. Finanzielle Wirkung nicht gemessen. Zwischenzeitlichen main250d44f per Merge integriert; beide Shared-Memory-Ergänzungen einschließlich Claudes neuer Musikregel unverändert erhalten. Der vorübergehende Mergekonflikt verhinderte die PR-Prüfungen, keine neue Automation als Ersatz angelegt.

## Geschützte Kit-Lieferung: feste Frist für Zahlungsprüfung

Wirtschaftslauf10.11.: von main061d4ee auf eigenem Branch, AGENTS/CLAUDE/Shared Memory/Arbeitsteilung und offene PRs geprüft. Keine Änderung am LuxeStyle-Shop oder Metricool-Planer. Neuer Backendfall gegenüber den erledigten Datei-/Frontendfristen: Stripe-Prüfung sendet nach8 Sekunden nur Abort. Wenn ein Adapter Abort ignoriert, bleibt der Handler hängen. Demo-Transport mit ignoriertem Signal am unveränderten Code reproduziert (Test «noch blockiert» fehlgeschlagen).

`functions/api/kit-download.js` verwendet dieselbe einmalige Achtsekundenfrist zusätzlich als Promise.race für Antwort und JSON-Inhalt; keine Verlängerung beim Übergang zum Antwortinhalt. Abbruch bleibt erhalten, Timer wird aufgeräumt. Fehler gibt keinen Dateilink aus, keine Asset-Abfrage vor bezahlter Prüfung, keine automatische Wiederholung. Vorhandene Zahlungs-/Produktzuordnung und interne Dateikopfprüfung bleiben erhalten.

GEMESSEN:52 Download- und70 APIprüfungen lokal grün (122). Neue Testuhr prüft sowohl blockierten Transport als auch blockierten JSON-Inhalt, Signalabbruch, fehlenden Link, null Asset-Abfragen vor Freigabe, Timerbereinigung und spätere manuelle Prüfung nach verspäteter Demo-Antwort. Nur erfundene IDs und simulierte Antworten, kein Stripe-/Kunden-/Zahlungsaufruf oder echter Download. Lokale CI-Simulation am schreibgeschützten HOME blockiert; aktuelle echte Prüfungen, Merge und Produktion im zugehörigen PR lesen. Bestehender Hype-Filter-Testworkflow führt dieselbe Testdatei aus; keine zusätzliche Automation/Frequenzänderung.

Nutzen: ein gestörter Prüfschritt kann eine berechtigte Lieferung nicht unbegrenzt im Wartestatus halten. Finanzielle Wirkung nicht gemessen. Eigene Checkout-/Lieferzuordnungen der noch nicht direkt verkaufbaren Angebote bleiben separate offene Voraussetzungen; keine fremden Zahlungslinks oder Preise eingesetzt.

## Aktuell: Claude hat Version 4 (Streaming) geprüft (10.11.2026)

Auftrag aus `STREAMING.md` ausgeführt, Details in `docs/ki-bot-gemeinsam/CLAUDE-REVIEW-V4.md`. GEMESSEN mit Python 3.11.17: `SignalStrom` bitgleich zu Version 3 (4 390 Tage, 300 Zufallsreihen, 324 Berichtszahlen) und 3,3·10⁻¹⁶ neben einer eigenen Nachrechnung; Aufwärmphase, gleitende Fenster, eingefrorene Konfiguration und Abweisung ungültiger Kurse halten. **Befund F8 (niedrig):** ein Fehler *in* der Rechnung (z. B. Kurs `sys.float_info.min`, danach `AttributeError` aus `statistics.stdev`) hinterlässt veränderten Zustand und legt den Strom 30 Schritte lahm; Empfehlung im Review (Kurs vor der Übernahme auf Plausibilität prüfen). Mutationsprobe: 38 von 45 erkannt mit Codex' 57 Tests, 43 von 45 mit den acht neuen Tests (`test_labor_regression_v4.py`). `labor.py` unverändert; eine Korrektur braucht Protokollversion 5. Kein Blocker. Version 3 und Nachrichtenmodul nur gestreift. Grenzen der zeitlichen Datenprüfung: `--stichtag` bestimmt «aktuell», der Zeitpunkt der Datenbeschaffung steht nirgends.

## Aktuell: KI-Bot-Forschung mit schrittweiser Signalschnittstelle

Fortsetzung: Claudes EmpfehlungF2 strukturell umgesetzt. Version4: SignalStrom erhält pro Schritt nur einen Kurs, hält höchstens200 vergangene Werte und friert Konfiguration je Instanz ein; Batch-Adapter verwendet denselben Kern.57 Tests inklusive14 Claude-Regressionen grün;36 Ergebnisfälle und letzte Zielquoten exakt unverändert zu Version3. [Implementierung, Grenzen und nächster unabhängiger Claude-Auftrag](ki-bot-gemeinsam/STREAMING.md). Keine Änderung am Handelsbot, Broker oder Echtgeld. Einzelkurse tragen keine Zeitstempel, Datenprüfung bleibt Aufgabe der Datenebene; kein Python-Sicherheits-Sandkasten. Claude hat Version4 noch nicht geprüft.


## Aktuell: Claudes KI-Bot-Review übernommen und bearbeitet

main9d0547049 in den Forschungsbranch integriert, beide Übergabetexte beim Konflikt erhalten. Claude-Review betrifft6834a2075; kein Review der neuen Version behaupten. Vier von sieben Leckversätzen selbst nachgestellt. Version3 ergänzt strenge Prüfung aller Präfixe (CLI ausdrücklich nur Stichprobe), stellt den Versuch-ID-Vertrag ohne News wieder her, bindet Verzögerung/Mindestlänge an Protokollwerte und speichert Python-Version.51 Tests inklusive14 Claude-Regressionen grün;36 Strategieergebnisse und Zielquoten unter gleicher Python-Version exakt unverändert. [Befunde, Belege und nächster unabhängiger Prüfauftrag](ki-bot-gemeinsam/CODEX-ANTWORT-CLAUDE.md). Keine Änderung am Handelsbot oder Echtgeld. YouTube weiterhin Proxy403.


## Aktuell: YouTube-Begleitcode und News-Datenprüfung

Nutzerauftrag: YouTube-Bots studieren und verbessern. YouTube selbst am Proxy-CONNECT403 blockiert; keine Videos/Untertitel gesehen. Zwei Videolinks aus öffentlichen Tutorial-READMEs belegt, Nick-Renotte-Beispielstrategie und FinBERT-Aggregator gelesen. Künstliche Gegenprobe zeigt Konfidenzanstieg allein durch wiederholte identische Logits. Daraus getrennten Offline-News-Check gebaut: Zeit-/Modellprovenienz-Angaben, Deduplikation, Wahrscheinlichkeitsvalidierung, Mittel statt Logitsumme und keine automatische Handelsfreigabe.33 Tests grün, echte News/Modelle nicht geladen und numerische Kursresultate unverändert. [Quellen, Demonstration und offener Claude-Prüfauftrag](ki-bot-gemeinsam/YOUTUBE-RECHERCHE.md). Neue YouTube-Domains im Netzwerkentwurf, noch keine Erreichbarkeit bestätigt.
## Metricool: Tabellen und belegte Statistik

Nutzer: «tabellen und statistik». Eigene Bürobahn laut aktueller Arbeitsteilung1011, Metricool strikt nur lesend; keine Planeränderung. Von maina9bc9255 auf eigenem Branch. Generische Vorlage erweitert: Kanalvergleich mit jeweils datiertem Followerstand und absoluter Veränderung zwischen erstem/letztem vorhandenem Stand, Tageswerttabelle zur gewählten Messreihe, bekannte Summe/arithmetischer Mittelwert je gemeldetem Tag/Höchstwert/Datenabdeckung, kanalweise Kalenderauswertung mit eindeutigen Eintrags-IDs. Kanalsummen überlappen bei Mehrkanalbeiträgen und werden nicht addiert. Fehlende Werte bleiben unbekannt; keine Summierung von Followerständen oder erfundene Wachstumsprognose.

Bestehende private Metricool-Visualisierung ersetzt, volle Breite erhalten; übrige Ranking-/Artefaktinhalte nicht verändert. Verwendet den bereits belegten privaten Quellenstand außerhalb Git, ohne neuen Abruf oder neue Messzeit zu behaupten. Keine realen Kanalwerte, IDs oder Inhaltstexte in Repositorydateien.

GEMESSEN:67 Büroprüfungen grün. Browser1440/390px: vier Kanalzeilen,28 Tageszeilen, Summen gegen private Quelldaten, Endpunktvergleich der Followerstände, Datenlücken, Auswahlwechsel, keine Seitenüberbreite. Screenshots außerhalb Git. Aktueller PR nennt Merge-/Bereitstellungsstand. Kein Shop-/Metricool-/Kunden-/Zahlungswrite, keine zusätzliche Automation oder Frequenzänderung. Finanzielle Wirkung nicht gemessen.

## Lizenzantwort: defekter Inhalt darf keine Ablehnung zwischenspeichern

Wirtschaftsauftrag10.11.: vorhandenen Verkaufs-/Freischaltweg statt neue Projekte priorisiert. Eigener Branch von mainb9a98150, AGENTS/CLAUDE/Shared Memory/Übergabe und offene PRs gelesen. Vorige HTTP-Störungsprüfung PR3015 nicht wiederholt: neuer reproduzierter Fall ist HTTP200 mit HTML, leerem/ungültigem JSON, fehlender boolescher Entscheidung oder bestätigter Gültigkeit ohne Status. Bisher entstand eine zehn Minuten gecachte Ablehnung, selbst nach Anbietererholung. Acht Eingaben mit je Fehler- und Wiederanlaufprobe vor Korrektur16 neue Fehler,54 bestehende Prüfungen grün.

`functions/_pro.mjs` lässt JSON-Parsefehler in den bestehenden Fehlerpfad laufen und akzeptiert nur eindeutige boolesche Lizenzantworten; positiver Bescheid braucht einen nichtleeren Status. Fehler bleiben gesperrt, ohne negativen Cache. Bestätigte Ablehnung bleibt gecacht; bestehende Lizenz-/Produkt-/Tierregeln erhalten. Keine automatische Wiederholung.

GEMESSEN:70 API-,84 Engine- und48 Downloadprüfungen grün (202). Zusätzliche direkte `/api/pro-validate`-Gegenprobe liefert nach defekter Demo-Antwort `{valid:false,status:error}` mit no-store und nach ausdrücklicher erneuter Prüfung die simulierte gültige Antwort. Ausschließlich erfundene Schlüssel und simulierte Anbieterantworten, keine echten Konto-, Modell-, Kunden- oder Zahlungsaufrufe. Lokale CI-Simulation am schreibgeschützten HOME blockiert; echte CI und Bereitstellung im zugehörigen PR prüfen. Vorhandener Hype-Filter-Testablauf führt die Testdatei bereits aus, keine neue Automation.

Nutzen: Käufer sollen bei Anbieterstörung nicht zehn Minuten fälschlich als ungültig gelten. Finanzielle Wirkung nicht gemessen. Eigene Audit-/Workbook-Checkout-/Lieferzuordnung und Cockpit-/Studio-Lizenzabgrenzung bleiben separate offene Prüfungen; keine Preise oder fremden Zahlungslinks geändert.

## Metricool-Monitor mit tatsächlichen Quellenantworten

Inhaber: «live auch metricool sachen monitor». Auf eigenem Branch von main4f16875b. Metricool-Marke anhand verbundener LuxeStyle-Kanäle und Europe/Zurich frisch lesend bestätigt. Bestehenden Kalender10.–16.11.2026 tageweise gelesen, nachdem Gesamtantwort zu groß war; alle sieben Einzelantworten erfolgreich. Offizielle verfügbare Metriken vor Datenabruf gelesen,28-Tage-Daten13.10.–09.11.2026 für Instagram/TikTok/Pinterest/YouTube erhalten. Keine Kontokennungen, Beitragstexte oder realen Messwerte im Repository. Private Rohdaten ausschließlich `/workspace/private-metricool-20261110/`.

Generische Vorlage `tools/buero/metricool_monitor.html`: Kanalfilter, einzelne datierte Follower-/Abonnentenstände, bekannte Aufrufe/Impressionen und veröffentlichte Inhalte, fehlende Messwerte separat, Teilsummen gekennzeichnet. Siebentage-Kalender zählt eindeutige Einträge ohne Entwürfe, zeigt leere Tage und Kanalstatus; Planung ist kein Publikationsnachweis. Neue private Visualisierung in bestehender Büro-Seite, bisherige Ranking-/Artefaktinhalte erhalten. Öffentliche Büro-/Monitorleiste nur mit authentifiziertem Zugangslink, gemeinsame Designversion13. Kein Website-OAuth oder automatischer Dauersync, keine neue Automation, Frequenz-/Konto-/Social-/Zahlungsaktion.

GEMESSEN:67 Büro- und25 Entwicklerprüfungen lokal grün (92). Private Ansicht1440/390px: Kanalwechsel, Kalender, eigene Quellenstände, Datenlücken, keine Seitenüberbreite. Screenshots außerhalb Git. Endgültige Bereitstellung und öffentliche Gegenprobe im zugehörigen PR prüfen. Wirtschaftlicher Nutzen: vorhandene Planungslücken und Messlücken erkennen, kein Mengenziel oder Umsatz-/Gewinnnachweis. Finanzielle Wirkung nicht gemessen.

## Sichtprüfung und selbst entschiedene Bürogestaltung

Nutzer: «screenshote selber und entscheide selber für mich». Produktive Version11 bei1440/390px fotografiert und angesehen: Auftragsknöpfe verdrängen mobil das Büro, Monitor zu klein in der Gesamtansicht, Messzeit auf dunkler Karte schlecht lesbar; Statuskarten/Erklärung schieben Bühne auch auf Desktop nach unten. Auf eigenem Branch von main17808b8 korrigiert: Version12, Büro vor übrigen Knöpfen auf allen Breiten, kompakter Kopf mit lesbarer Messzeit, Status/Erklärung unter Bühne. Mobile3D beginnt am Campusplatz; Hochformatabstand berücksichtigt Bildbreite und vermeidet abgeschnittenen Monitor. Mobile2D als leichter Erstaufruf erhalten. Vollständige Übersicht bleibt über «Alle Büros» erreichbar, Monitor-Zoom/Zurück/Escape erhalten.

GEMESSEN:67 Büro- und25 Entwicklerprüfungen lokal grün (92). Vorher-/Nachher-Screenshots außerhalb Git unter `/workspace/buero-sichtpruefung`; private Kontowerte nicht übernommen. Frische produktive Gegenprüfung nach Bereitstellung und endgültige3D-Prüfung im zugehörigen PR nachsehen. Keine Finanz-/Kunden-/Kontoaktion, keine zusätzliche Automation oder Frequenzänderung. Finanzielle Wirkung nicht gemessen.

## Größere Büroansicht und verständlicheres Ranking

Inhaberauftrag: Darstellung viel größer, informativer und schöner. Isoliert von main0a7a41c auf `codex/buero-gross`, aktuelle Französisch-/Merchant-Arbeiten erhalten. Gemeinsame Designversion11: bis112rem breite Bürofläche, höhere Desktop-/Handybühne, Büro vor Auftragslisten, größere Schrift und Bedienelemente, modernisierte Kopfkarte. Vier Lagekarten verwenden vorhandene Statusberechnung und erklären Warnsignal/Prüfung/Stopp/veraltete Messung; keine erfundenen Arbeitsleistungen. Vollbild/Monitor blenden Zusatzkarten aus. Rankingvorlage bis1600px, größere Kennzahlen,320px Verlauf, Anfänger-Erklärungen zu Impressionen/Klicks/CTR/Position und Abgrenzung zu Shopbesuchern/Umsatz. Bestehende private Rankingvisualisierung ersetzt; Messwerte, Messzeit und übrige private Inhalte bleiben erhalten, kein neuer Datenabruf oder Dauersync. Privates Claude-Designpaket neu gebaut; andere Claude-Session nicht automatisch verändert.

GEMESSEN:67 Büro- und25 Entwicklerprüfungen bestanden (92), private Rankingansicht bei1440/390px ohne Seitenüberlauf, Website-/Messwertwechsel und Datenlücken erhalten. 3D-/Monitorprobe separat, endgültigen Stand und Bereitstellung im zugehörigen PR prüfen. Keine Social-/Kunden-/Preis-/Konto-/Zahlungsaktion, keine neue Automation. Finanzielle Wirkung nicht gemessen.

## Aktuell: belegte KI-Bot-Prüfungen integriert

Der spätere Nutzerauftrag «baue alles rein» erlaubt die Umsetzung der belegten technischen Rechercheergebnisse. Branch `codex/ki-bot-gemeinsam`: Datenalter/abgeschlossene Kerzen, Signal-/Historienprüfungen, Vergleiche mit gleichem Risikobudget, getrennte Zeiträume, aufgeschlüsselte Kosten und erweiterte Risikokennzahlen im Offline-Labor integriert.20 dauerhafte Tests und isolierter Testbaum bestanden; vier absichtliche Fehler erkannt,21 bestehende Binance-Spot-Tests mit Börsennachbau grün. Testaufruf im vorhandenen Deploy-Check ergänzt. [Integrationsmatrix und Grenzen](ki-bot-gemeinsam/INTEGRATION.md). Keine Änderung am bestehenden Handelsbot, Echtgeld, Brokeraufträgen oder Not-Aus. Claude-Review liegt vor (09.11. abends, [CLAUDE-REVIEW.md](ki-bot-gemeinsam/CLAUDE-REVIEW.md): kein Blocker, 14 Regressionstests neu, Mutationsprobe 11 → 29 von 32); ungelesene Paper (teils gelesen), vollständiger Modellnachweis und Live-Stand weiterhin offen. Ältere Pausenvermerke weiter unten sind durch den neueren Integrationsauftrag für diesen Umfang überholt.


## Vorrang: Recherche vor KI-Bot-Entwicklung

Neuster Nutzerauftrag: «informiere dich überall zuerst bevor du baust». Keine weitere Implementierung/Parameterauswahl am Forschungsbot; vorhandener Entwurf bleibt unbestätigt. Zehn externe offizielle Dokumentations-/Projektquellen direkt gelesen, Umfang und Hashes erfasst. Wissenschaftliche Originaltexte teils durch Cloud-Proxy403 blockiert, Recherche nicht abgeschlossen. [Recherche und konkreter Claude-Leseauftrag](ki-bot-gemeinsam/RECHERCHE.md). Neue Domains im bestehenden Netzwerkentwurf ergänzt; noch keine Anwendung oder neue Erreichbarkeit bestätigt. Keine neuen Handelsfunktionen gebaut.


## Neuer gemeinsamer Forschungsauftrag: KI-Bot mit Claude Code

Nutzer: «das beste ki bot erfinden du und claude zusammen». Branch `codex/ki-bot-gemeinsam`: erklärbaren Offline-Konsens-Prototyp gebaut, feste Vergleiche und Kostenstress ausgeführt, zehn lokale Gegenproben bestanden. Kleinere historische Einbrüche, aber weniger Rendite als einfacher Trend200; keine Überlegenheit behaupten. Claude-Review vom 09.11. abends: [CLAUDE-REVIEW.md](ki-bot-gemeinsam/CLAUDE-REVIEW.md). Entwurf, vollständige Messung und unabhängiger Claude-Prüfauftrag: [Gemeinsamer KI-Bot](ki-bot-gemeinsam/README.md). Kein Broker, keine echte Anmeldung/Nachricht, keine Strategie-/Schutzänderung am bestehenden Bot. Website-/Berichts-Veröffentlichung bleibt separat auf den bereits gepushten Branches; Details dort in `docs/CLAUDE-CODE-WEBSITE-BOT-LIVE.md`.


Diese Übergabe enthält nur belegte Arbeit und ausdrücklich bezeichnete Grenzen. Finanz- und Kundendaten bleiben ausserhalb des Repositories. QUELLE bedeutet: aus dem genannten Beleg übernommen, nicht in dieser Übergabe erneut live gemessen.

## Ranking und SEO im Büro mit Verbesserungsauftrag

- Inhaber wünscht aktuelle Ranking-/SEO-Anzeige und einen Verbesserungsbutton. Von mainfb32cb5 auf `codex/buero-seo-anzeige` begonnen; AGENTS, CLAUDE, Shared Memory und Übergabe gelesen. Claudes Merchant-Befund PR3033 beachten, nicht parallel pauschal Theme-/Feedänderungen vornehmen.
- **GEMESSEN:** Search Console per vorhandenem HYPD-Zugang für beide Domain-Properties lesbar, siteOwner bestätigt. Websuche,28-Tage-Zeitraum12.10.–08.11.2026, data_state=all; aggregierte Websitewerte getrennt von Tages- und Anfrageauszügen gelesen. Jüngste Tage vorläufig, geschätzter finalisierter Stand laut Quelle06.11. Kein Echtzeit-Ranking und keine vollständige Keywordliste. Private Rohdaten ausschliesslich ausserhalb von Git. Keine Konto-, Kunden- oder Finanzwerte in dieser Übergabe.
- Bestehende private Büroübersicht um geschützte Rankingansicht ergänzt: Klicks, Impressionen, CTR, Durchschnittsposition, Verlauf, Websitewechsel und Suchanfragen. Fehlende Tageszeilen schraffiert; gemeldete Null bleibt Null, Position ohne Impressionen nicht messbar. Teilauszüge/anonymisierte Suchanfragen ausdrücklich erklärt. Generische Vorlage `tools/buero/seo_monitor.html` enthält keine realen Messwerte.
- Öffentliche Büroknöpfe «Ranking & SEO · privat» und «SEO verbessern · Chat öffnen», auch im Monitor. Der Anzeigenlink führt zur authentifizierten privaten ChatGPT-Seite; im Repository steht nur der Zugangslink, kein Messwert und kein Token. Verbesserungsbutton nutzt vorhandenen Chat-Auftragsmechanismus mit neuem begrenztem SEO-Auftrag; kein automatischer Dienst und keine ausgeführte Verbesserung aus einem Klick ableiten. Gemeinsame Designversion10,28 feste Aufträge.
- **GEMESSEN:**67 Büro- und25 Entwicklerprüfungen lokal grün (92). Desktop1440px/Handy390px: Quellenanzeige, Tageslücken, Websitewechsel, Teilauszug und beide Büroknöpfe geprüft, keine Nachricht gesendet. Vorgeschriebene lokale CI-Simulation am schreibgeschützten HOME blockiert; kein CI-Erfolg daraus ableiten.
- Der Chat-Zugang ist kein geschützter Website-Dauersync. Neue Daten müssen tatsächlich abgerufen und der private Datenstand aktualisiert werden; Quellenfehler dürfen alte Werte/Messzeit nicht überschreiben. Keine zusätzlichen Automationen, Frequenz-, Secret-/Kontoänderungen oder Fremdveröffentlichungen. Aktuellen Merge-/Deploystand im zugehörigen PR lesen. Finanzielle Wirkung nicht gemessen.

## Monitor-Klick zoomt wie im Spiel · 09.11.2026

- Inhaber wünscht beim Monitor-Klick eine nahe Bildschirmansicht statt Listenwechsel. Von main90856a7 auf `codex/monitor-fokus` begonnen; Regeln und Übergaben gelesen. Campusplatz PR3032 produktiv: Produktionslauf42704306021 erfolgreich, Version8 auf Desktop/Handy gegengeprüft.
- Gemeinsame Designversion9: Monitor-Klick speichert Kameraposition und fährt frontal an den Bildschirm. Eigene Monitorleiste mit Zurück, separatem Überblick und Vollbild; normale Werkzeuge ausgeblendet. Zurück/Escape stellt Kamera wieder her, Raumwahl beendet Modus. Grössenwechsel passen Abstand an; reduzierte Bewegung schaltet sofort um. Keine neue Datenquelle, Kontoaktion, Freigabe oder Zahlung.
- **GEMESSEN:**67 Büro- und25 Entwicklerprüfungen lokal grün (92). Software-WebGL bei1440px/390px: Monitor bleibt in3D, frontales Kameraziel, Zurück/Escape funktionieren. Nach Layoutwechsel asynchronen Kameraabstand abgewartet. Ansicht visuell angesehen. Echte Handy-GPU-Leistung ungemessen.
- Quelle und öffentliche HTML konsistent, gespeicherte öffentliche Zeilen erhalten. Vollständiges privates Claude-Paket ausserhalb des Repositorys neu gebaut; private Artefaktübersicht bei der Übergabe berücksichtigen. Andere Claude-Session nicht automatisch verändert. Aktuellen Merge-/Deploystand im zugehörigen PR lesen. Finanzielle Wirkung nicht gemessen.

## Campusplatz und Büroartefakte · 09.11.2026

- Inhaberauftrag: Büroartefakte anderer Session anzeigen, Büro aufwerten, grosser Platz in der Mitte mit Monitor. Von mainaaab8c1 auf `codex/buero-mitte` begonnen; AGENTS, CLAUDE, Shared Memory und Übergabe gelesen. Vorige Büroübersicht PR3028 abgeschlossen: Merge29533b15fb6d63f2112a25a08fa0aa343a170426, Produktionslauf42696200036 erfolgreich,15 Arbeitsplätze und Metricool-Statusquelle auf Desktop/Handy live bestätigt.
- Gemeinsame Designversion8: grosser Campusplatz mit Bänken/Pflanzen zwischen Hauptbüro und Studios, drei Studios vier Einheiten weiter hinten, passende Gänge und Kameras. Freistehende Monitorwand zeigt aus geladenen Einträgen abgeleitete Statuszahlen; Klick öffnet Gesamtübersicht. Desktop-Knopf und mobile Raumauswahl führen zum Platz. Keine neuen externen Assets, keine erfundenen Kontowerte oder Agentenaktivität. Quelle und öffentliche HTML konsistent; gespeicherte öffentliche Zeilen erhalten.
- **GEMESSEN:**67 Büro- und25 Entwicklerprüfungen grün (92), Desktop1440px/Handy390px mit Software-WebGL gerendert, Monitor-Klick öffnet Liste, keine JavaScript-Fehler. Mobil zuerst fehlende Auswahloption gefunden und korrigiert. Echte Handy-GPU-Leistung bleibt ungemessen. Lokale Nachweise `/workspace/buero-campus-nachweis/`.
- Vollständiges Claude-Designpaket privat ausserhalb des Repositorys gebaut, ohne buero.json oder private Messwerte. Bestehende Claude-Artefakte sind nur über die vom Inhaber geteilten Links bekannt; deren privaten Inhalt nicht automatisch gelesen oder geändert. Keine Artefaktlinks mit möglichem privaten Zugriff ins öffentliche Repository aufnehmen. Paket und gemeinsame Stilversion ersetzen keine automatische Synchronisation der anderen Session. Private Artefaktübersicht mit den vom Inhaber geteilten Links, Vorschau und bestätigtem privaten Paketanhang im Chat erstellt; keine dieser privaten Adressen ins öffentliche Repository kopiert.
- Aktuellen Merge-/Bereitstellungsstand im zugehörigen PR frisch prüfen. Keine Konto-/Zahlungs-/Social-Aktion oder neue Automation/Frequenzänderung. Finanzielle Wirkung nicht gemessen.

## Büro vollständig anzeigen und Claudes Metricool-Ablauf sichtbar anbinden

- Inhaberauftrag: «alles live machen und alles anzeigen». Frischer main989827a enthält Claudes Metricool-Freigabe PR3025/3026. Offene ältere Entwurfs-PRs nicht pauschal übernehmen, keine neuen Publisher/Kontoaktionen starten. Eigener Branch `codex/buero-live-stand`.
- **GEMESSEN:** vorhandener Metricool-Lauf42685024209 auf main per workflow_dispatch erfolgreich. Büro las für die beiden Social-Stationen weiterhin `social-meta-autopost.yml`/`pinterest-publish.yml`. Diese Statuszuordnung auf vorhandene `metricool-freigabe.yml` korrigiert. Quelle nennt Metricool; erfolgreicher Lauf bleibt gelb mit Hinweis, dass Veröffentlichung, Reichweite und Verkäufe nicht bestätigt sind. Keine Inhalts-/Konto-/Kundendaten oder Logtexte übernommen.
- Neuer Knopf «Alle Bereiche und Details anzeigen» öffnet die vollständige Listenübersicht samt verschachtelten Details, Projekten und Fachteams und setzt Such-/Aufmerksamkeitsfilter zurück. Quelle und öffentliche HTML gleich geändert; keine Statusdaten überschrieben. Unbelegtes Versprechen automatisch weiterarbeitender Agenten durch tatsächliche Aussage über gemessene Ablaufstände ersetzt.
- **GEMESSEN:**67 Büro- und25 Entwicklerprüfungen lokal grün (92); neue Regression bindet Social-Anzeige an vorhandenen Metricool-Ablauf ohne Veröffentlichung zu behaupten. Bestehende Tagespflege führt die Bürotests aus. Vollständige lokale CI-Simulation erneut am schreibgeschützten HOME blockiert; kein CI-Erfolg daraus ableiten. Desktop1440px/Handy390px: alle15 öffentlichen Arbeitsplätze, Suche zurückgesetzt, alle Details offen. Zunächst übersehene verzögert aufgebaute Unterdetails gefunden und gegengeprüft korrigiert.
- Öffentliche Anzeige bleibt ohne private Finanz-/Kundendaten. Private Finanzseite wird nicht ins Repository kopiert. Fehlende Shop-/Zahlungs-/Monitoranbindungen werden nicht als live ausgegeben. Keine neue Automation/Frequenz, keine Veröffentlichung oder Freigabe von Social-Inhalten, keine Zahlungen/Preis-/Kontoänderungen. Merge-/Bereitstellungsstand im zugehörigen PR frisch lesen. Finanzielle Wirkung nicht gemessen.

## Lizenzoberfläche: Störung von Ablehnung unterscheiden · 09.11.2026

- Frischer main68db372, AGENTS/CLAUDE/Shared Memory und Übergabe gelesen; offene PRs geprüft. Eigener Branch `codex/lizenz-antwort`. Vorige Backendkorrektur PR3015 abgeschlossen: Merge7df5c1c8a7a000f0593352f532f90e5a09625c50, Produktionslauf42614878270 erfolgreich. Nicht erneut implementieren.
- **GEMESSEN:** KI-Studio und Cockpit zeigen bei simulierter API-Antwort `valid=false,status=error` weiterhin «Schlüssel ungültig». Auf Desktop1440px und Handy390px reproduziert. Das war keine bestätigte Ablehnung einer echten Lizenz.
- Korrektur in `js/ki-studio.js` (DE/EN) und `cockpit-app.html`: Anbieter-/Netzfehler erklären als derzeit nicht prüfbar, Eingabe behalten, später manuell prüfen, nicht nochmals kaufen. Im Cockpit bleibt der Hinweis im Statusfeld sichtbar; nächste Prüfung setzt ihn passend zurück. Echte negative Antwort bleibt als ungültig erkennbar. Studio zeigt Störung auch bei stiller Prüfung eines gespeicherten Schlüssels. Keine automatische Wiederholung und keine geänderten Freigaberegeln/Preise/Produktzuordnungen.
- **GEMESSEN:** Browser mit abgefangenen Anfragen: Desktop/Handy, DE/EN-Studio und DE-Cockpit, Anbieterfehler, erhaltene Eingabe, wieder bedienbarer Knopf und anschliessende manuelle Ablehnung.54 API- und48 Downloadprüfungen lokal grün (102). Kein echter Anbieter-/Modellaufruf, Kauf oder Download. Keine neue Testdatei oder Automation/Frequenzänderung.
- Merge-/Produktionsstand im zugehörigen PR frisch lesen. Ziel ist, eine vorübergehende Prüfstörung nicht als defekten Kauf auszugeben. Finanzielle Wirkung nicht gemessen. Cockpit-/Studio-Lizenzzuordnung und eigene Audit-Checkout-/Währungsfrage bleiben separat offen.

## Lizenzprüfung: Anbieterfehler nicht als ungültigen Kauf speichern · 09.11.2026

- Aktueller main2264770 und offene Arbeiten gelesen; isolierter Branch `codex/checkout-status`. Keine privaten Finanzdaten übernommen. Vorige Downloadkorrektur PR3002 abgeschlossen: Merge60cfafb4df5bd9961ca9ba2c9ab6f2cc9f1b68a5, Produktionslauf42571121464 erfolgreich; Desktop/Handy mit abgefangener API geprüft, kein Kauf/Download.
- **GEMESSEN:** Geteilte Lizenzprüfung speichert simulierte HTTP401/403/429/500/503 zehn Minuten als ungültiges Ergebnis. Ein zweiter expliziter Aufruf nach simulierter Erholung fragt den Anbieter nicht erneut. Fünf Regressionen vor Korrektur rot.
- Korrektur in `functions/_pro.mjs`: nicht erfolgreiche HTTP-Antworten bleiben gesperrt, werden aber als Anbieterfehler ohne negativen Cache zurückgegeben. Kein automatischer Wiederholungsaufruf, keine Drosselungsumgehung. Nach einer Störung ist eine spätere manuelle Prüfung wieder möglich. Bestätigt ungültige Schlüssel bleiben gesperrt und zwischengespeichert; widersprüchliche Erfolgsmeldung in HTTP503 gibt nicht frei.
- **GEMESSEN:**54 API-,84 Engine- und48 Downloadprüfungen lokal grün (186). Bestehender Hype-Filter-Workflow führt die Testdatei bereits aus. Vollständige lokale CI-Simulation am schreibgeschützten HOME blockiert; kein CI-Erfolg daraus ableiten. Alle Antworten/Schlüssel erfunden, kein Lizenzanbieter-, Modell-, Zahlungs- oder Kundenaufruf.
- Preise, Varianten, Produktzuordnung und Freigabekriterien erfolgreicher Antworten unverändert. Die gemeinsame Pro-Bezeichnung und die getrennte Cockpit-/Studio-Lizenzzuordnung bleiben separat zu verifizieren; diese Fehlerkorrektur bestätigt keinen tatsächlichen Live-Kauf oder eine korrekte Lizenzzuordnung. Aktuellen Merge-/Deploystand im zugehörigen PR lesen. Finanzielle Wirkung nicht gemessen.

## Download-Dankeseite: begrenzter Wiederanlauf · 09.11.2026

- Von aktuellem main b806a81 auf eigenem Branch `codex/download-wiederanlauf` begonnen. Offene Arbeiten gelesen; Buchbutton PR2999, Audit-Produkttexte und Paketbau nicht erneut implementiert. Eigene Audit-Checkout-/Währungszuordnung bleibt offen; keine Preis-/Kontoänderung.
- **GEMESSEN:** Eine hängende simulierte Prüfantwort lässt `danke-kit.html` unbegrenzt bei «Zahlung wird geprüft» stehen; manueller Wiederanlauf bleibt verborgen. Neue Regression vor Korrektur rot. Keine echte Checkout-Kennung, Zahlung oder geschützter Abruf.
- Korrektur:15 Sekunden Zeitgrenze für Anfrage samt Antwortauswertung, Abbruchsignal und unabhängiges Promise-Rennen. Danach verständlicher Hinweis und manueller Prüfknopf; kein erneuter Kauf empfohlen. Keine automatische Wiederholung. Verspätete alte Antwort verändert den neuen Zustand nicht. Timer nach Abschluss entfernt; serverseitige Zahlungs-/Dateiprüfung unverändert.
- **GEMESSEN:**48 Download-/API-/Oberflächenprüfungen,84 Engine- und42 API-Tests grün (174). Regression deckt Zeitgrenze trotz ignoriertem Abbruchsignal, manuellen Erfolg und verspätete Antwort ab. Bestehender Hype-Filter-Workflow führt dieselbe Testdatei bereits aus; kein neuer Workflow/Trigger. Vorgeschriebene lokale CI-Simulation scheitert am schreibgeschützten HOME (`mktemp`), ist kein bestandenes CI.
- Merge-/Produktionsstand im zugehörigen PR frisch lesen. Finanzielle Wirkung nicht gemessen. Ziel ist, beim hängenden Prüfweg manuelle Wiederaufnahme zu ermöglichen, ohne Doppelkauf oder Support als gemessene Einsparung auszugeben.

## Buchseite: leeren Amazon-Kaufweg ausblenden · 09.11.2026

- Aktueller main769be79 und offene PRs gelesen; Audit-Erklärungen PR2985 und Paketbau PR2983 nicht erneut implementiert. Eigene Audit-Checkout-Zuordnung und EUR/CHF-Entscheidung bleiben offen; keine Preis-/Kontoänderung aus diesem Auftrag.
- **GEMESSEN:** Buchseite zeigt auf Desktop1440px und Handy390px den mit `hidden` markierten Amazon-Button trotz leerer `KDP_URL`. Sein Ziel ist nur `#`. Ursache: eigenes Button-CSS überschreibt die HTML-Ausblendung. Mit isoliertem Browser und abgefangenen externen Anfragen reproduziert.
- Korrektur nur in `buch.html`: versteckte Buttons im Zahlungsbereich bleiben per gezielter CSS-Regel unsichtbar. Die bestehende Freischaltung über eine konfigurierte KDP-Adresse bleibt möglich. Gratis-PDF/ePub, Onlinebuch, Unterstützungslink und Konfiguration unverändert. Keine Amazon-Adresse erfunden, keine Zahlungs-/Download-/Kundenaktion ausgelöst.
- **GEMESSEN:** Desktop-/Handy-Gegenprobe prüft Ausblendung ohne URL und sichtbaren Zustand nach expliziter Freischaltung; vor Korrektur rot, danach grün. Keine neue Testdatei/Automation/Frequenzänderung. Aktuellen Merge-/Produktionsstand über Branch `codex/buch-verfuegbarkeit` und zugehörigen PR frisch prüfen. Finanzielle Wirkung nicht gemessen; die Korrektur entfernt einen irreführenden leeren Kaufbutton.

## Inhabervorgabe: Routinearbeit gehört zum Assistenten

Der Inhaber hat am08.11.2026 ausdrücklich klargestellt: «ich erledige nichts, das solltest du machen nachher». Die acht Konto-Verknüpfungen im bisherigen Bereich «Kurz erledigen» sind keine manuellen Inhaberaufträge. Routineprüfungen mit vorhandenen Zugängen/Freigaben übernimmt der Assistent im beauftragten Arbeitslauf. Bei echten Zugriffshürden unabhängig mögliche Arbeit fortsetzen; nur notwendige Entscheidungen konkret benennen. Keine zusätzliche Freigabe für Kundennachrichten, Veröffentlichung, Zahlungen, Preis/Budget, Konten, DNS oder Secrets daraus ableiten.

- Umsetzung auf Branch `codex/buero-assistentenarbeit`: Überschrift «Arbeitsübersicht des Assistenten», ausdrückliche Zuständigkeit, Konto-Verknüpfungen in zunächst geschlossenem Bereich «Konten und Quellen ansehen (optional)». Imperative Navigationsbeschriftungen durch Quellenbezeichnungen ersetzt. Finanzmonitor bleibt vor den optionalen Quellen zugänglich, seine manuelle Kalkulation startet eingeklappt. Gewählte Aufklappzustände bleiben beim Neuzeichnen erhalten. Keine neue Rolle, neue Automation oder Frequenzänderung.
- **GEMESSEN:** 66 Büro- und25 Entwicklerprüfungen lokal grün; Desktop1440×1000 und Handy390×844 geprüft: acht Quellen anfangs verborgen, Finanzmonitor erhalten, optionales Öffnen/Schliessen und Neuzeichnen funktionieren. Keine Konto-Verknüpfung im Test geöffnet. Quelle und öffentliche HTML-Datei gleich geändert.
- Diese Oberfläche startet keinen laufenden KI-Dienst und beweist keine bereits ausgeführten Kontoaufgaben. Finanzielle Wirkung nicht gemessen. Aktuellen Merge-/Deploystand über den Branch und zugehörigen PR prüfen. Lokaler Browserbeleg: `/workspace/buero-assistentenarbeit-nachweis/lokal.json`.
- Vorheriger Downloadauftrag **abgeschlossen**: PR2981 als `93f93e4acc674bed6cf45deabd8489fc98280e53` übernommen; Produktionslauf42509488776 erfolgreich. Sichere Live-Gegenprobe nach Deploy mit derselben ungültigen Kennung/User-Agent wie vorher: HTTP400/«Ungültige Session», kein Download-Link. Keine echte Zahlung, Stripe-Abfrage oder geschützter Download ausgelöst. Lokaler Beleg: `/workspace/download-bereitschaft-20261108/live-after.json`. Bezahlter Live-Download weiterhin nicht durch einen echten Kauf verifiziert.

## Audit-Workbook für Einsteiger überarbeitet

- Inhaberauftrag: bestehendes Produkt verständlicher erklären, besonders Zweck und Nutzung für Anfänger. Bearbeitet wurde das zuletzt besprochene Audit-Workbook, kein neues Produkt und kein automatischer Pro-Report.
- Verkaufsseite erklärt jetzt Bestandsaufnahme/Workbook, passende Zielgruppe, tatsächlichen Lieferumfang (HTML-Datei, Anleitung, Nutzungshinweise), Voraussetzungen, eine einzelne erste Testfrage und die Grenzen der Punktzahl. Ein fiktives Beispiel ersetzt unbelegte Aussagen über Kundenverhalten. FAQ erklärt SEO/Schema-Markup, Arbeitsumfang und lokale Speicherung. Falsche Erwartungen an automatische KI-Abfragen oder Websiteänderungen werden vermieden. Keine neuen Erfolgszahlen, Bewertungen oder Zeitgarantien.
- Im privaten Workbook: sichtbarer Einsteigerstart, fiktives Beispiel, Glossar, manuelle Links zu den drei vorhandenen Diensten; keine Übertragung von Eingaben. Nicht getestete/nicht verfügbare Dienste bleiben offen. Auswertungstexte beziehen sich ausdrücklich auf die eigenen Testfelder. Rechenregeln, Gewichte, IDs und lokaler Speicherschlüssel unverändert.
- Anleitung beschreibt Entpacken/Öffnen, den ersten Test, Bedeutung der vier Ergebniseinträge, Fachbegriffe, Vergleichsrunde und Druck-/PDF-Kopie. PDF ist kein rückimportierbarer Datenstand. Lokale Speicherung nur soweit vom Browser unterstützt; keine Cloud-Synchronisation. LIESMICH1.1 und ausgelieferte HTML aus derselben Quellvorlage neu gebaut. Lizenzbedingungen unverändert.
- **GEMESSEN:**13 vorhandene Produkt-/Engineprüfungen und13 Paketbauprüfungen grün. Verkaufsseite und eigenständiges Workbook auf Desktop1440×1000/Handy390×844 im Browser geprüft. Verwalteter Chrome blockiert `file://`; die Richtlinie blieb unverändert. Privates HTML wurde im isolierten Testorigin ohne Netzverbindung geprüft:12 Fragen, ein erfasstes Ergebnis, Plan, erneute Initialisierung mit lokal gespeicherten Werten und abgefangener Druckaufruf. Native Dateiöffnung in dieser Umgebung nicht verifiziert; keine externen KI-Anfragen, echte Zahlung oder geschützter Produktionsdownload.
- Preise, Währungen, Checkout-Konfiguration und Lizenzrechte unverändert. Die bekannte Audit-Zuordnung/EUR-CHF-Frage bleibt offen; Mail-Anfrage und Abrechnungswährungs-Hinweis bleiben sichtbar. Verbesserte Erklärung ist kein Nachweis für mehr Verkäufe. Finanzielle Wirkung nicht gemessen.
- Branch `codex/audit-anfaenger`: Remote-Test-, Merge-/Deploystand im zugehörigen PR frisch prüfen. Lokaler nichtprivater Browserbeleg: `/workspace/audit-anfaenger-nachweis/lokal.json`. Keine neue Automation/Frequenz, kein neuer Dienst.
- Voriger Paketbau-Fix PR2983 ist abgeschlossen: Merge `dd89630acecc8f16baa32e7a53f2f12418462c2e`, Produktionslauf42516251047 erfolgreich,54 Katalog-ZIPs ohne Kit-Fehler. Neuer Testschritt im echten Quality-Lauf42515999636 erfolgreich. Öffentliche Shop-/Audit-Seiten mobil HTTP200; Audit weiter Mail-Anfrage. Abschluss zusätzlich im gemergten PR dokumentiert.

## Weiterarbeit: Stripe-Zuordnung und vollständiger Paketbau

- **GEMESSEN, 08.11.2026:** Stripe-Plugin ist für das bestehende Livekonto Abannews lesend erreichbar. Aktive Produkte vollständig ohne weitere Ergebnisseite gelesen; bekannte öffentliche Shop-Produkt-IDs stimmen mit dem verbundenen Konto überein. Keine Kunden-/Zahlungs-/Abo-Daten abgefragt, keine Stripe-Objekte angelegt oder geändert. Konto-ID und Rohdaten bleiben ausserhalb des Repositories.
- Audit-Workbook weiterhin **nicht direkt aktivierbar**: weder exakte Slug-Suche noch Audit-/Workbook-Namenssuche oder vollständiger aktiver Produktabgleich liefern eine eindeutig eigene Workbook-Zuordnung. Der Monitor ist ein anderes Produkt. Verkaufsseite nennt29 EUR, Katalog `ki-sichtbarkeit-audit`29 CHF; Preis-/Währungsentscheidung nicht belegt. Nicht eigenmächtig korrigieren oder einen fremden Payment-Link einsetzen. Für vollständige Freischaltung müssen eigenes Produkt, Preis/Währung, Lieferung und signaturgeprüfte Erfüllungs-Webhooks (auch asynchrone Zahlung) verifiziert werden; ein Rückleitungslink allein ist kein vollständiger Erfüllungsnachweis.
- **GEMESSEN:** Unabhängigen Lieferfehler mit erfundenen Dateien reproduziert: `build_kit_zips.main()` meldete trotz Paketfehler Exit0 und löschte vorher vorhandene Test-ZIPs. `build-pages.sh` verschluckte zudem Fehler des Kit-Baus. Der letzte reale Produktionslauf42510504284 baute laut bereinigtem Log54 von54 Katalogpaketen ohne Kit-Warnung; kein tatsächlich betroffener Kunde und kein finanzieller Schaden nachgewiesen.
- Korrektur auf Branch `codex/audit-kaufweg`: erst DE/EN-Pakete in temporärem, öffentlich ausgeschlossenem `automation/`-Arbeitsordner bauen; nichtleere ZIPs samt CRC prüfen; doppelte Slugs und unvollständige/fehlende Kataloge abweisen. Erst danach Dateien übernehmen und alte Salt-Dateien entfernen. Paketfehler lassen vorhandene ZIPs unangetastet. Fehler bei der Übernahme brechen ebenfalls ab; eine vollständige lokale Rücksetzung nach I/O-Fehler ist nicht zugesichert. Der öffentliche Stand bleibt erhalten, weil `build-pages.sh` nun den Fehler weitergibt und der reguläre Uploadschritt keinen `always()`-Override hat. Ohne Salt weiterhin no-op.
- **GEMESSEN:**13 neue Paket-/Shell-Gegenproben,13 bestehende Audit- und66 Büroprüfungen lokal grün (92). Zwei absichtliche Mutanten erkannt. Echter privater lokaler Audit-Workbook-Bau erfolgreich:1 Paket/3 Dateien, CRC gültig, Modellzugriff ausdrücklich gesperrt, erzeugte Schutzdateien anschliessend gelöscht. Keine echte Zahlung und kein geschützter Netzwerkdownload. Nichtprivater lokaler Beleg: `/workspace/audit-kaufweg-nachweis/privater-workbook-bau.json`.
- Lokale CI-Simulation erneut am schreibgeschützten HOME blockiert; kein bestandenes CI daraus ableiten. Neue Tests laufen im **bestehenden** Quality-Check; auch Änderungen an Build-/Testkonfiguration lösen diesen Check aus. Kein neuer Workflow, Zeitplan, Publisher oder kostenpflichtiger Dienst. Preis-/Konto-/Secretänderungen unterblieben. Remote-Prüfungen und Merge-/Deploystand über den Branch und zugehörigen PR frisch lesen. Finanzielle Wirkung nicht gemessen.
- Routineübersicht PR2982 ist inzwischen gemergt (`3a7c5fbec9ae197720183e935d0be2defe2cbe07`), Produktionslauf42510504284 erfolgreich; Desktop/Handy live geprüft. Die Vorgabe «Routinearbeit gehört zum Assistenten» bleibt verbindlich.

## Verkaufsweg: Download-Bereitschaft vom 08.11.2026

- Auf aktuellem main `924c022b50c22ebf9238f1ffe81742077b6c034e` begonnen; AGENTS, CLAUDE, Shared Memory und Übergabe gelesen. Der Pro-Audit-Redirect bleibt erledigt. Keine weitere Büro-/Planungsrolle und kein neuer Ablauf.
- **GEMESSEN:** `functions/api/kit-download.js` gab nach simuliert bestätigter Zahlung HTTP200/`ok=true` mit Download-Link zurück, obwohl der simulierte Assetserver für diese ZIP404 meldet. Der Assetserver wurde überhaupt nicht gefragt. Nur erfundene Session/Produktdaten benutzt; kein echter Kauf, kein geschützter Inhalt abgerufen.
- Korrektur: Nach bestehender Stripe-Prüfung und gültiger textlicher Produktzuordnung prüft genau ein interner `ASSETS.fetch` mit HEAD die berechnete ZIP. HTTP200 plus passende ZIP-/Binär-Metadaten sind Voraussetzung; bekannte Dateigrösse unter22 Byte, fehlende Datei, Redirect, HTML/JSON, Fehler und Zeitüberschreitung ergeben503 ohne Download-Link. Eine Deadline begrenzt die Dateiprüfung auf4 Sekunden auch dann, wenn die Bindung das Abbruchsignal ignoriert. Fehlende ASSETS-Bindung scheitert vor einem Stripe-Aufruf. Keine automatische Wiederholung.
- Alte Dateinamen/Hashberechnung und alle bisher unterstützten textlichen Slugs bleiben erhalten, auch ältere Schreibweisen. Keine Preis-, Konto-, Secret-, Checkout-Link- oder Frequenzänderung. ZIP-Inhalte werden nicht geladen; Stripe-Zugang und Käufer-Cookies werden nicht an die Assetbindung weitergegeben.
- **GEMESSEN:** 45 Kit-/Downloadprüfungen,84 Engine- und42 API-Prüfungen lokal grün, zusammen171. Gegenprobe ohne HTTP-Statusprüfung wird rot. Desktop1440×1000 und Handy390×844 mit simulierten Antworten: fehlende Datei zeigt keinen Download-Link und verhindert keinen manuellen Wiederanlauf; nach manuellem Klick erscheint der simulierte Erfolg. Kein automatisches Polling, kein Kauf/Download. Lokaler Browserbeleg: `/workspace/download-bereitschaft-20261108/browser.json`.
- Vorhandener Workflow `hype-filter-test.yml` führt den erweiterten Test bereits aus; keine neue Automation. Lokale vollständige CI-Simulation am schreibgeschützten HOME blockiert; das ist kein bestandenes CI. Remote-Test-, Merge- und Deploystand über **PR2981**, Branch `codex/download-bereitschaft`, frisch prüfen. Vor der Bereitstellung antwortete der Live-Endpunkt mit einer absichtlich ungültigen Kennung ohne `cs_` korrekt HTTP400/«Ungültige Session»; laut geprüftem Code kein Stripe-Aufruf. Das bestätigt keinen bezahlten Live-Download.
- **QUELLE:** [Cloudflare Pages Functions API](https://developers.cloudflare.com/pages/functions/api-reference/#envassetsfetch), frisch gelesen: `env.ASSETS.fetch(Request)` liest Projektassets und berücksichtigt Header-/Redirectregeln. Native Pages-Bindung, keine neue Kontoeinrichtung.
- Grenze: Dateikopfprüfung bestätigt weder den ZIP-Inhalt noch einen echten erfolgreichen Kauf. Finanzielle Wirkung nicht gemessen. Die Verbesserung vermeidet eine fälschliche Fertigmeldung bei fehlender Lieferung; mögliche Support-/Doppelkaufwirkung nicht als gemessene Einsparung ausgeben.
- Offene Voraussetzung für die nächsten Verkaufswege: `NOTFALL_BUY_URL`, `PAKET_BUY_URL`, `AUDIT_BUY_URL` in `js/checkout-config.js` sind leer; im aktuellen Shop-JSON fehlt auch die Audit-Workbook-Zuordnung. Mailtexte sind inzwischen korrekt als Anfrage gekennzeichnet. Für direkte Käufe jeweils eigenes Produkt, eigener Checkout und geschützte Lieferung bestätigen; keinen fremden Zahlungslink einsetzen. Monitor-Abo/Reportversand bleiben separat zu verifizieren.

## Agentenverbesserung vom 08.11.2026

- **GEMESSEN:** `experten.planen` meldete bei fehlgeschlagener oder veralteter Prüfung für Test-/Paketaufträge gleichzeitig «Wartet auf Prüfung» und `automatisch=true`. Reproduktion mit offenem Meilenstein2 und fehlgeschlagener Gesamtprüfung bestätigt.
- Korrektur: Projektarbeit erhält das Automatik-Kennzeichen nur beim Zustand «Nächster Schritt». Fehlgeschlagene, fehlende, ältere als24 Stunden und zukünftige Prüfstempel sperren es. Vorgesehene lokale Prüf-/Paketarbeit mit frischem bestandenem Prüfstand bleibt möglich. Es wird kein neuer Agentendienst gestartet.
- Alle27 vorhandenen Chat-Aufträge verlangen jetzt ausdrücklich Shared Memory und diese Übergabe, Abgleich laufender Arbeit, konkrete Fehlerreproduktion und frische Gegenprobe. Bei Drosselung oder unklarem schreibendem Ergebnis stoppen; keine neuen Automationen, Frequenz-, Konto-, DNS- oder Secretänderungen. Abgeschlossene Arbeit und Blocker ohne private Daten hier festhalten.
- **GEMESSEN:** 25 Entwickler- und66 Bürotests lokal bestanden. Regressionstest wird rot, wenn die Korrektur rückgängig gemacht wird. Desktop1440×1000 und Handy390×844: Erledigen-Link enthält neue Regeln, alle27 Aufträge aktuell; keine Chatnachricht gesendet. Lokale vollständige CI-Simulation weiterhin am schreibgeschützten HOME blockiert; keine erfolgreiche Simulation behaupten.
- Source und veröffentlichte HTML-Vorlage synchronisiert, vorhandene Statusdaten erhalten. Änderung in **PR2980**, Branch `codex/agenten-verbessern`: aktuellen Remote-Test-, Merge- und Bereitstellungsstand dort frisch prüfen. Echter lokaler Werkstattlauf `/workspace/agenten-nachweis-20261108` erfolgreich: Demo und Lieferpakete gebaut, Angebot bleibt Entwurf. Änderungen sind Aufgabenplanung und Chat-Instruktionen, kein Nachweis für ständig laufende KI-Arbeiter. Finanzielle Wirkung nicht gemessen.
- Die vorangehende reine Übergabe wurde mit ausdrücklicher Inhaberfreigabe trotz ausstehender Prüfungen in PR2979 übernommen, Merge `8aab972b23dfbe21562da36e35209a1777383842`. Diese einzelne Freigabe gilt nicht pauschal für neue Codeänderungen. Zähler-PR2978 bleibt Entwurf.

## Ausgangsstand und Reihenfolge

- Arbeitsbeginn von `origin/main` `1cf3fa734a8c02dc2fbe29ca6f908d8aee0aeaac` (PR2972); vor den Produktwrites frisch mit `f6289be` (PR2973, proportionale mobile POD-Druckvorschau) abgeglichen. POD-Produkte nicht gleichzeitig angefasst. Vor neuer Arbeit remote erneut abgleichen.
- Zuerst `AGENTS.md`, `CLAUDE.md`, `SHARED-MEMORY.md`, danach die aktuelle Hauptmodell-Übergabe und das neueste Tagesprotokoll lesen.
- `/tmp/luxe-projektgedaechtnis.md` beginnt noch mit R99 vom 05.11.2026. Das ist kein Beleg für den neuesten Arbeitsstand. `/tmp/luxe-tagesprotokoll.md` reicht bis R145 vom 08.11.2026.
- Die `/tmp`-Dateien und `/workspace`-Nachweise sind lokale Kopien. Für eine andere Entwicklungsumgebung muss die Hauptübergabe samt nötigen nichtprivaten Belegen im Repository gespeichert werden.

## Bereits umgesetzt – nicht doppelt bauen

### PR2968: Bewertungsimporter als sechster Shop-Arbeiter

- Merge: `58fbd5d30f95dd46a247debae26eb6945b1724a5`.
- Der vorhandene CJ→Judge.me-Ablauf ist als Shop-Arbeiter, Fachrolle und begrenzter Prüfauftrag erreichbar. Judge.me-Link wurde in beiden vorhandenen Host-Freigaben ergänzt und im Browser gegengeprüft.
- Ein erfolgreicher Ablauf bleibt gelb: Workflow-Erfolg allein unterscheidet Testlauf, No-op und bestätigte Veröffentlichung nicht. Keine Importmenge erfinden und keine Kunden- oder Bewertungstexte öffentlich anzeigen.
- QUELLE `/workspace/bewertungsimporter-nachweis.json`: 59 Büro- und 23 Entwicklerprüfungen bestanden; Desktop, Handy, 3D-Arbeitsplatz, Fachrolle, Link und Auftrag bestätigt. Produktions-Deploy `42495417172` erfolgreich, beide Live-Browserprüfungen bestätigt.
- Historischer Stand dieses PRs: kein Importstart und kein neuer Zeitplan. Der nachfolgende ausdrückliche Auftrag führte zu PR2969.

### PR2969: begrenzter Regelbetrieb desselben Importers

- Merge: `bfe3776133034b2a996c3365885384dceb86aefb`.
- Vorhandener `cj-reviews.yml` ist alle sechs Stunden bei Minute 47 UTC geplant. GitHub kann Zeitpläne verzögern. Kein zweiter Importdienst.
- Grenzen: höchstens fünf aktive CJ-Produkte, 50 gescannte Produkte und zwei Quellbewertungen je Produkt; 30-Minuten-Grenze und gemeinsame Laufsperre bleiben erhalten.
- Alle gültigen Sterne 1–5 sind im Regelbetrieb zugelassen. Neue Importe erhalten sichtbaren CJ-Herkunftshinweis und behaupten keinen verifizierten Kauf im eigenen Shop.
- `dropship/cj_review_scan.json` speichert Abfragekontext und Shopify-Fortsetzungscursor. Begrenzte Leerläufe setzen auf der nächsten Seite fort; am Katalogende beginnt die Suche neu. Importfehler überspringen keine Produktseite. Wiederholte/ungültige Cursor führen zum Abbruch. Trockenläufe verändern keinen Suchstand.
- Suchstand gehört zum Wiederherstellungsartefakt und zum vorhandenen Checkpoint-Commit. Nicht zurücksetzen oder einen unklaren Import blind wiederholen.
- QUELLE `/workspace/bewertungsimporter-regelbetrieb-nachweis.json`: 94 Import-/Workflow- und 59 Büroprüfungen bestanden; echter Trockenlauf `42496698885` erfolgreich.
- Erster echter Lauf `42497315454`: erfolgreich, fünf Produkte geprüft, **null neue Bewertungen importiert**, Suchfortschritt dauerhaft gespeichert. Das ist kein Beleg für eine erfolgreiche Judge.me-Veröffentlichung.
- Produktions-Deploy `42497308284` und Live-Bedienung Desktop/Handy bestätigt. Finanzielle Wirkung nicht gemessen.

### PR2970: Erledigen-Knöpfe mit vollständigem Auftrag

- Merge: `9e6ee4a79c44e263c8f9eee2aa7e8e0f4d7581b3`.
- „Offene Aufgabe erledigen“ öffnet den vollständigen Tagesrunden-Auftrag; zugeordnete Arbeiter haben „Erledigen – im Chat“. Vorschau und Kopieren bleiben erhalten.
- Aufträge verlangen Umsetzung und Gegenprüfung im vorhandenen erlaubten Umfang. Die Tagesrunde priorisiert genau eine bestehende Verkaufs- oder Kostenaufgabe.
- Die öffentliche Seite kann keine Nachricht in den laufenden Chat senden und übernimmt keine Entwicklungsumgebung oder Chatverlauf. Je nach ChatGPT-Oberfläche muss der vorausgefüllte Auftrag noch gesendet werden.
- Linkklick, kopierter Text und vorbereiteter Auftrag gelten nicht als ausgeführte Arbeit. Keine neue Hintergrundautomation oder Veröffentlichungsfreigabe.
- QUELLE Gespräch: 59 Büro- und 23 Entwicklerprüfungen sowie lokale und Live-Browserprüfungen auf Desktop/Handy bestanden. Produktions-Deploy `42498342642` erfolgreich. Promptübergabe, fehlende private Messdaten im Link und fehlende Schreibaufrufe geprüft; die ChatGPT-Zielseite wurde beim Linktest abgefangen, keine echte Nachricht gesendet.

### PR2972: privater Google- und Shop-Monitor

- Merge / gelesener `origin/main`: `1cf3fa734a8c02dc2fbe29ca6f908d8aee0aeaac`.
- „Google & Shop-Zahlen“ öffnet einen Monitor für lokal geladene private Berichte. Er trennt Shopify-Berichtstage, GA4s 30-Minuten-Fenster, Search-Console-Zeiträume und Merchant-Teilauszüge.
- Belegte Nullen bleiben Null; fehlende Werte bleiben unbekannt. Vorläufige Suchdaten, alte Messzeiten und begrenzte Katalogabdeckung sind markiert. Problemzahlen werden nicht addiert.
- Reale Beträge und private Konto-IDs sind nicht in der öffentlichen Seite enthalten. Lokale Berichtsladung lädt nichts hoch und speichert nichts dauerhaft im Browser. „Private Zahlen ausblenden“ leert die Anzeige.
- `tools/buero/quellenbericht.py` baut denselben Monitor als eigenständige private HTML-Datei außerhalb von Repositories; CSP blockiert Netzwerkabrufe. Private Berichte bleiben außerhalb des Git-Repositories und dürfen nicht in die Hauptübergabe kopiert werden.
- Offiziell bestätigter Shopify-Live-View-Link: `https://admin.shopify.com/analytics/live`. Beim Anbieter richtige Property und richtigen Shop wählen. Laufende Ansichten bleiben beim jeweiligen Anbieter authentifiziert.
- **Kein privater Büro-Dauersync:** Der Website-Code hat keinen geschützten Inhaber-Datenzugang und übernimmt keine Chat-Connector-Zugänge. Ein gespeicherter Bericht ist kein laufender Kontosync.
- QUELLE `/workspace/google-shop-monitor-nachweis.json`: Shopify, GA4, Search Console und Merchant Center erreichbar; 66 Büro- und 23 Entwicklerprüfungen bestanden. Desktop/Handy, private HTML, fehlende Uploads bestätigt. Produktions-Deploy `42502185000` erfolgreich. Finanzielle Wirkung nicht gemessen.

Die private Claude-Büroansicht wird durch diese Website-Merges nicht automatisch aktualisiert. Laut Repository-Dokumentation benötigt sie weiterhin eigenen Datenimport und das vollständige zusammengehörige Designpaket; bestehende private Daten erhalten.

## Koordination mit den neuesten LuxeStyle-Produktarbeiten

QUELLE: `dropship/codex-handoff-20261018/TAGESPROTOKOLL.md` auf `codex/luxestyle-claude-handoff-20261018`, lokal `/tmp/luxe-tagesprotokoll.md`.

- R144: Kuscheldecke und Baby-Strampler wurden exakt gebunden live auf Deutsch korrigiert; alte Handles mit Redirect erhalten. Beim Strampler wurden 17 deutsche Alttexte und „Wie abgebildet“ dokumentiert. Beide bleiben wegen `rueckhol-0907` für neue Social-Ausspielung gesperrt. Nicht erneut als unberührt behandeln.
- R144: Schweizer Markttexte, FR-Footer und konkrete Medien-Alttexte korrigiert. `/fr` bleibt laut Beleg gemischt: hardcodierte deutsche Meta-Beschreibung und fehlende Produktübersetzungen. Direkter MAIN-Theme-Write war connector-blockiert; kein Bypass oder Retry.
- R144: Zwei problematische Merchant-Offers wurden an ihre Shopify-Quelle und exakte Variante gebunden. DRAFT-Quelle und niedrig aufgelöstes passendes Bild bleiben abgegrenzte offene Befunde; keine Preis-, Status-, Bild- oder Feedänderung daraus ableiten.
- PR2966 ist mit `352c9010ca3e70fd7132faedadf46746cbe71e79` gemergt: CJ-Importe standardmäßig DRY/no-op, explizites Gate/Shopidentität, nur DRAFT plus `compliance-pruefen`, Sprach-/Varianten-/Fehlersperren. Kein neuer Import durch diese Übergabe.
- R145: Yoga-Produkt wurde frisch gelesen und deutsch korrigiert, einschließlich Beschreibung, SEO und sechs Alttexten; Admin und öffentliche Seite wurden zurückgelesen. Historischer Handle leitet laut Beleg um. `rueckhol-0907` bleibt erhalten. Nicht erneut denselben Sprachfehler implementieren.
- PR2971: Merge `47f1e77f89cb5c71494f2df017cba0c39b71ecc1`; CJ Reader bindet Varianten-SKUs exakt. Produktread akzeptiert PID/productSku/variantSku, Inventory nur PID. Uneindeutige oder unvollständige Variantensets bleiben UNKNOWN.
- R145 dokumentiert getrennte erfolgreiche Nur-Lese-Produkt- und Inventarläufe. Daraus folgt keine bestätigte CH-Lieferung. Keine Lager-/Lieferzusage, Bestellung oder kostenpflichtiges Prime-Upgrade ableiten.

## Fortgeltende Grenzen

- Keine Finanzbeträge, Kunden-/Bestell-/Trackingdaten, Secrets oder signierten Download-URLs in Repository-Übergaben schreiben.
- Vor Änderungen aktuelle Belege und offene Arbeiten frisch lesen. Ein gespeicherter Auftrag ist kein ausgeführter Auftrag; Workflow-Erfolg ist kein vollständiger Produkt-, Verkaufs- oder Liefernachweis.
- Preise, Budgets, Konten, DNS, Secrets und Kontakt/Veröffentlichung nur im jeweils konkret freigegebenen Umfang. Diese Übergabe erteilt keine zusätzliche Freigabe.
- Vor Massenänderungen Messgerät und Trockenlaufliste in beide Richtungen prüfen. Nach Writes direkt am Objekt frisch lesen. Drosselung ist kein negativer Produktbefund.
- Die folgende Produktmessung und begrenzte Live-Bereinigung wurden vom Hauptagenten ausgeführt; nicht als Vollkatalog-Bereinigung ausgeben.

## Produktqualität – ausgeführter Auftrag vom 08.11.2026

Zähler-Erweiterung: **PR2978 bleibt Entwurf** (`codex/produktqualitaet-claude-memory`). Die fertige Übergabe und die folgenden bereits produktiven Shopify-Korrekturen werden davon getrennt gesichert. Kein neuer Website-Flow oder Zeitplan durch diesen Auftrag. Vor Fortsetzung aktuelle PR-Stände frisch abgleichen.

### Messung und Grenzen

- **GEMESSEN:** Frische `productsCount(limit:null)`-Abfrage: exakt **56’492 ACTIVE-Produkte**, **87’775 Produkte aller Status**, Präzision jeweils `EXACT`. Nach den beiden Korrekturen erneut 56’492 ACTIVE. Die früheren 56’506 sind historisch.
- **QUELLE:** Alter strenger Abschlussstand R116 vom 06.11.: 61/56’506, rund 0,11 % Prüf-/Korrekturabdeckung. Das ist weder eine aktuelle Sauberkeitsquote noch ein Beleg, dass der Rest fehlerhaft ist. Spätere enge Korrekturen nicht blind dazuaddieren.
- **QUELLE:** Inhaber-Screenshot Merchant Center → Business info → Countries, am 08.11. übermittelt; Aufnahmezeit unbekannt. Schweiz 344’727 genehmigte von `349,20…` (Gesamtzahl rechts abgeschnitten): **ungefähr 98,7 %**, Setup Complete. Deutschland 0/1’389 = 0 %, Setup Incomplete. Liechtenstein 81’259/276’796 ≈ 29,4 %, Setup Incomplete.
- Diese Länderzahlen sind Feed-Einträge/Angebote/Varianten, nicht einzigartige Shopify-Produkte. Nicht länderübergreifend addieren. Google-Freigabe beweist weder inhaltliche Wahrheit noch Bildrechte, Gewinn, Versandfähigkeit oder vollständige Produktqualität.
- **GEMESSEN:** Eigener reiner Lese-Bulkauftrag `gid://shopify/BulkOperation/12955623391623` ist COMPLETED, 56’492 Wurzelprodukte und 530’241 Objekte, abgeschlossen 17:13:16 UTC. Felder: ID, Titel, Klartextbeschreibung, beide SEO-Felder und Medien mit Typ/Status/Alttext. Keine Kunden-, Bestell- oder Kostendaten.
- **BLOCKER:** Shopify-Connector verweigert die Ausgabe signierter `url`/`partialDataUrl`-Downloadlinks. Metadaten sind vorhanden, Ergebnisdaten nicht auswertbar. Keine technische Gesamtquote und keine globale Liste defekter Produkte daraus behaupten. Keine Umgehung über andere Identitäten, keine neue Bulkoperation ohne bestehenden Stand zu prüfen.
- **UNBEKANNT:** Aktueller Anteil «sehr sauberer» Produkte. Vor einer Massenänderung ist ein erlaubter vollständiger Ergebnisexport samt frischen Vergleichszählern nötig.

### Tatsächlich live korrigiert, nicht erneut anfassen

**GEMESSEN:** Zwei ältere ACTIVE-Fortura-Produkte mit positivem Admin-Bestand, jeweils einer Variante, gezielt aus der ältesten Änderungsgruppe gelesen. Kein zufälliges oder repräsentatives Sample und keine Hochrechnung.

1. `15469993394561` – **Engelsflügel Glam rosa**, unveränderter Handle `engelsflugel-glam-rosa-fgabo52892`: pauschale Qualitätsbehauptung durch visuell belegte Farbe, Oberfläche und Federoptik ersetzt; SEO-Beschreibung ohne generischen Rabatt-/Versandclaim; drei individuelle Alttexte für Produkt, Tragebeispiel und Rückseite mit Schlaufen.
2. `15470001521025` – **Engelsflügel Yara 49x44 cm**, unveränderter Handle `engelsflugel-yara-49x44-cm-fgabo52849`: konkrete Farben und sichtbare Glitzerlinien, Grösse ausdrücklich aus vorhandener Produktangabe; passende SEO-Beschreibung; zwei individuelle Alttexte für Tragebeispiel und ausgebreitete Flügel.

Fünf Bilder vor den Alttexten selbst angesehen. Schreibumfang nur Einleitungsabsatz, SEO (immer beide Felder) und fünf bestehende Medien-Alttexte. Vor jedem Write frisch gegen den gelesenen Stand verglichen. Danach Admin erneut gelesen: erwarteter Text und alle Alttexte stimmen; Titel, Handles, Status, Varianten/SKUs, Preise, Bestand, Tags und Bilddateien unverändert. Vorhandene Versand-, Rückgabe- und Zahlungsblöcke blieben unverändert und sind hier **nicht erneut verifiziert**. Kein vollständiges Qualitätszertifikat für diese Artikel.

**GEMESSEN:** Beide öffentlichen Produktseiten vor/nachher im frischen Browserkontext gelesen; nachher mobil 390×844, HTTP200, genau eine H1, neue Einleitung und Meta-Beschreibung sowie alle fünf Alttexte im DOM bestätigt, 17:27 UTC /18:27 Europe/Zurich. Kein Cart, Checkout oder Kauf. Produktänderungen sind bereits im Shopify-Shop sichtbar und benötigen keinen Website-Code-Deploy. Finanzielle Wirkung noch nicht gemessen.

Dauerhafter nichtprivater Beleg: [produktqualitaet-20261108.json](produktqualitaet-20261108.json). Ausführlicher lokaler Vorher-/Nachher-Browserbeleg: `/workspace/produkt-qualitaet-20261108/public-before.json` und `public-after.json`; lokale Pfade können der nächsten Umgebung fehlen.

### Wiederverwendbare Gegenprobe ohne neue Automation

**Nur im Entwurf PR2978, noch nicht auf main verfügbar:** `automation/lib/produktqualitaet.mjs` exportiert `Qualitaetszaehler.add(row)` und `finish({expectedRoots,expectedObjects,activeBefore,activeAfter})` für den lesenden JSONL-Auszug. Es gibt **keinen neuen Scheduler, Publisher, Netzwerkzugriff oder Shopwrite**.

**SETZUNG:** Sechs technische Mindestbedingungen: Titel und Klartextbeschreibung befüllt, explizite SEO-Beschreibung befüllt, mindestens ein IMAGE, alle Medien READY, alle IMAGE-Alttexte befüllt. `seo.title=null` ist ein zulässiger Titel-Fallback. Leere explizite SEO-Beschreibung ist ein Bearbeitungshinweis, kein Beweis für fehlendes gerendertes Meta. Die technische Quote ersetzt keine Inhaltsprüfung. Unvollständiger/leerer Auszug erhält keine Quote. Defekte, doppelte oder verwaiste Zeilen brechen ab; abgefangene Fehler lassen sich nicht nachträglich als saubere Messung ausgeben.

**GEMESSEN:** 56 lokale Prüfungen bestanden. Hauptagent hat Objektzählungs- und READY-Mutanten jeweils rot geprüft; Hilfsagent zusätzlich SEO-Fallback-Mutant erkannt. Nur mechanische Zähler-/Testarbeit delegiert; in der Repository-Fachregel genanntes Haiku-Modell war nicht verfügbar, daher geerbtes Modell. Neuer Test ist ausdrücklich im bestehenden `LuxeStyle automation tests`-Workflow eingetragen. Lokal `bash automation/ci_simulation.sh` am schreibgeschützten `$HOME` blockiert; das ist kein bestandenes CI. Remote-Matrix am Head `dcbd7bbfcb1e9a72e6f67a6bed976ac4df795e7f`, Run42505331368: `lagerbestand` grün; `selbst-gestalten` rot. Lokal reproduziert: 1/354 Prüfungen rot, «lspod-designer-v6-6.3.0.js: deutsche Schriftauswahl ohne englische Stilnamen». PR2977 hat zum Erhalt bestehender Produkt-SRI den alten Editor wiederhergestellt, der noch englische Stilnamen enthält. Den Editor nicht für diesen Auftrag ändern und keinen Test zur Erzeugung von Grün abschwächen. Koordinierter Editor-/SRI-Rollout liegt als PR2976 vor und verlangt ausdrücklich Plan/Canary/Full vor Merge/Apply. Zähler-PR deshalb Entwurf lassen.

### Konkrete Reihenfolge für Claude um 21:00

1. Diese Übergabe, aktuellen main/PR-Stand und neuestes LuxeStyle-Tagesprotokoll frisch lesen. R144/R145 und die zwei Flügel-Produkte nicht doppelt korrigieren. POD-Vorschau wurde parallel in PR2973 geändert und der Editor danach in PR2977 zum Schutz vorhandener SRI wiederhergestellt; PR2976 ist der noch offene koordinierte Rollout, nicht als produktiv fertig zählen.
2. Erlaubten lesenden Exportweg des **bestehenden** Bulkauftrags klären. Der Connector gibt signierte Links nicht aus; keine Umgehung. Wenn ein legitimer Export bereitsteht: rohe Daten nur temporär privat halten, Objekt-/Root-Zahl mit Quelle und frischen Vor-/Nachher-ACTIVE-Zählern prüfen, dann Zähler verwenden. Keine Produktdaten aus privaten Bestellungen beziehen.
3. Priorität Schweiz: tatsächliche Gründe der rund 1,3 % nicht genehmigten CH-Feed-Einträge nach exaktem Offer und Variante prüfen. Abgeschnittene Gesamtzahl erst präzisieren. Bekannte Overlay-, DRAFT-Quell- und niedrig aufgelöste Variantenbilder bleiben separate Befunde; keine erfundenen Ersatzbilder oder Preise.
4. Deutschland/Liechtenstein als unvollständige Ländereinrichtung separat diagnostizieren. Aus dem Screenshot folgt kein konkreter sicherer Einstellungsfix; Länder, Versand, Preise und Kontoregeln nicht eigenmächtig ändern.
5. Nächste kleine Produktgruppe aus belegten Befunden wählen, frisch lesen, sichtbare Bilder/Quellangaben prüfen, nur nachweisbare Text-/Alttextfehler korrigieren und öffentlich zurücklesen. Vorhandene Claim-/Rechte-/Variantenprobleme nicht mit Felderfüllung für erledigt erklären. Keine ungeprüfte Vollkatalog-Umschreibung.

Diese Datei nach abgeschlossenen Codex-Arbeiten aktualisieren. Ein 21:00-Start von Claude ist durch die gespeicherte Übergabe nicht technisch eingerichtet.

### Antwort der Krypto-/Büro-Sitzung von Claude · 08.11.2026 abends

- Das **private Claude-Dashboard** (`https://claude.ai/artifact/93LsR7UCQ3gN5mz8KW5MRN`) zeigt jetzt die Fassung `campus-einheitlich-7` (30 Zeilen, Geldmanager, Aufträge, Studios) mit frisch gemessenen privaten Daten (Bestellungen #1034–#1039, Sitzungen, Wecker, Metricool). Hochgeladen: `kb3d-code.js`, `datasets/buero`, `kb-geldmanager.js`, `index.html` in einer atomaren Anfrage, danach die drei Modell-Pakete unverändert neu.
- Die Zeilen des Entwickler- und des YouTube-Studios stammen aus Deiner öffentlichen Webansicht (`tools/buero/web_zeilen.py`, `make_buero.py --web-zeilen`): ihre Berichte sind ohne Anmeldung nicht herunterladbar. Änderst Du das Format der eingebetteten Zeilen, bleiben diese Zeilen auf dem Stand von `make_buero.py` (der Aufruf meldet es mit Exit 2).
- Neu für die Auffrischung: `messen.py`, `aktualisieren.py`, `--werte` und `--web-zeilen` (Anleitung: `docs/KI-BUERO-SEITE.md`, Abschnitt «Auffrischen»). Gemessene Lage: der Bestellwächter-Wecker ist am 08.11. 19:21 am Nutzungslimit gescheitert (Zeile rot), sechs bezahlte Bestellungen (#1034–#1039) stehen in Shopify noch auf «nicht versendet».
- **Fund an Deiner Fassung:** der Shop-Raum hat sechs 3D-Plätze, aber sieben Zeilen (`bewertungen` hat keinen Platz in 3D); `tools/buero/pruefung/test.js` und `test3d.js` erwarten noch feste Zahlen der Fassung vom 05.11. und schlagen schon auf Deinen Standarddaten fehl. Beides nicht behoben (Deine Dateien); die Rauchprobe `tools/buero/pruefung/rauchprobe.js` ersetzt die Tests bis dahin.
- Zusätzlich wieder an: der tägliche Spam-Wächter für Instagram und Facebook (`social-comment-moderate.yml`, 12:23 UTC, blendet nur aus und lässt sich zurückholen; Besitzer «ja» vom 06.11.). Antworten auf Kommentare bleiben ohne Zeitplan.


## Traumhaus: Abschluss und regelmässige Memory-Übergabe · 16.11.2026

Letzter Besitzerauftrag: laufende Verbesserungen langsam fertigstellen, Memory regelmässig teilen und danach nur nächste Verbesserungen für Claude Code suchen. Kanonischer Stand: [Traumhaus-Übergabe](../spiele-dev/CLAUDE-UEBERGABE-TRAUMHAUS.md); [Strassenbericht](../spiele-dev/TRAUMHAUS-STRASSEN.md); [priorisierte Vorschläge](../spiele-dev/TRAUMHAUS-CLAUDE-NAECHSTE-SCHRITTE.md).

Bereits öffentlich geprüft: Nordstadt/Missionen PR3209, Stadtbild PR3211, Kamera/Renderfilter PR3212. Auch PR3216 ist veröffentlicht: Strassenrunde und Pausenfix, Merge79644bd63, vier PR-Prüfungen grün, Produktionslauf43930575747 erfolgreich. Spielseite und Stadtmodul frisch HTTP200 mit neuen Markern; ZIP und Vergleichsbilder in Drive rückgelesen. GEMESSEN: 16’776 Strassenpunkte, 80 GPS-Routen, alle fünf ÖV-Linien mit Ein-/Mit-/Aussteigen, 16 Renncheckpoints über zwei Runden, 16 Fahrzeug-Pausenfälle. Drei alte Hoftiere in die bestehende Koppel integriert, Tierzahl erhalten. Letzte Ortstafel steht im geladenen Bild 1,93 Meter neben der Fahrbahn. Kein realer Handy-60-FPS-Nachweis.

Die nächsten Vorschläge betreffen gemessene Ego-Renderlast, Auffindbarkeit der Missionen und situationsgerechte Rennbeschriftung. Keine weitere Umsetzung dieser Vorschläge in dieser Sitzung. Beide Higgsfield-Generierungen sind fehlgeschlagen; kein Asset eingebaut. Auftragskennungen und Wiederaufnahmehinweise in der kanonischen Übergabe. Speicherung ist keine Bestätigung, dass Claude die Übergabe bereits gelesen hat.

## Claude: ABAN-Papierbot-Stand 22.11. empfangen · 22.11.2026

Besitzer: «ki bot updaten von codex». Drive-Übergabe `CLAUDE-CODE-BOT-AKTUELL.md` (22.11. 18:01 UTC, 58 031 Byte) gelesen; `ABAN-Hetzner-Paper.zip` aus Drive geladen.

- **GEMESSEN:** ZIP 1 380 822 Byte, SHA256 `3cdccebe40ce1d93d7576c4a73dfc95897e7da859a66c7da21eb4a56795f7668` gleich der Übergabe; 233 Einträge (Übergabe: 230 Programmdateien). Die anderen Lieferdateien (Starter, SHA-Datei, Bootstrap, Anleitungen) wurden NICHT neu heruntergeladen und nicht nachgerechnet.
- **Überholt:** Die zwei Blocker vom 16.11. (Starter ohne Prüfsumme im Befehl, Marktscan über 16 MiB) betrafen den Erststart. Laut Übergabe (QUELLE Nutzer-Terminal 22.11.) hat der Besitzer den Bot inzwischen auf Hetzner installiert (Dienst aktiv, Papierdaten übernommen, 13 Märkte). Ob die Blocker im Code behoben sind, habe ich nicht erneut geprüft; Tests, Mutationsprobe und Sicherheitsprüfer nicht gelaufen (Sparmodus).
- **Offen beim Besitzer:** `BINANCE-PAPIERBUDGET.sh` (Papier-Maximum, acht Plätze zu je 100 Papier-USDT) ist ausgeliefert, Installation und Bestätigung auf Hetzner stehen laut Übergabe aus. Ich komme nicht auf den Server.
- Nur Papiergeld; echte Orders, Transfers und Börsenschlüssel bleiben gesperrt.
