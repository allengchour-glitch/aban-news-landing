# Nachtlauf 26./27.12.2026: Namen, Texte, Titelbilder, Rechte

Auftrag des Besitzers (26.12.): «shop sachen, webseite optimierung das wichtigste», «alles vorausplanen», «weiter» (zweimal). Auslegung (meine, nicht bestätigt): im bestehenden Dauerauftrag die Fehler beheben, die Kundinnen beim Stöbern sehen. Keine Preise, keine Werbung, kein Theme.

## Was die Suche gefunden hat (GEMESSEN über 67 600 aktive Artikel)

| Fehler | Umfang | behoben |
|---|---|---|
| Block «Details auf einen Blick» wiederholt den ersten Absatz, dazu «gemäss Shop-Angaben» und ein nie geschlossener Kasten | 11 667 | 11 648 |
| wörtlich falsch übersetzte Fachwörter («Autonaht», «Fischmaul», «Zertifikatsposition») | rund 7 700 Texte | alle gefundenen |
| englische oder falsche Namen | rund 1 150, dann nochmals 620 («Suede Pumps», «Blumen-Dress») | 1 765 |
| Name passt gar nicht zum Artikel («Schwebfliegen-Abwehr-System», «Weites Sonnenhut-Armband») | 223, dazu 80 Modeartikel | alle gefundenen |
| Text beginnt mit dem englischen Lieferantennamen («Das Printed V-Neck Dress ist …») | 519 | alle gefundenen |
| Titelbild zeigt Karton, Grössentabelle, Stoffausschnitt oder Rückseite | 1 134 von 3 196 geprüften | alle, je ein besseres Bild aus der eigenen Galerie |
| Artikel ab Schweizer Lager ohne Beschreibung | 346 | 331 mit eigenem Text, 88 BRUDER-Modelle mit Massen und Funktionen laut Hersteller |
| Google-Kurztext leer, abgeschnitten oder mit altem Namen | rund 620 | alle gefundenen |
| nachgemachte Marken, geschützte Figuren, Waffen, Hoheitszeichen, Tierhalsbänder, Geräte ohne Nachweis | rund 410 | auf Entwurf, der Grund steht als Tag am Artikel |

**Vormittag 27.12. (Taschen, Schuhe, Schmuck, Uhren und alles, was dabei auffiel):**

| Fehler | Umfang | behoben |
|---|---|---|
| Name aus dem Wörterbuch statt vom Foto | rund 2 000 weitere | alle gefundenen, jeder am Foto geprüft |
| Beschreibung redet nach der Umbenennung noch vom falschen Ding («Grusskarten» sind Lesezeichen, der «Gürtel» ein Armband) | 798 | 798, Einleitung, Punkte und Suchtext neu |
| Artikel steht in keiner oder der falschen Kategorie, weil Importe keine Kategorie-Tags setzen | 12 781 Artikel, 24 215 Zuordnungen | alle eingetragen (`werkzeug/kategorien/`) |
| Shopify- und Google-Kategorie grob falsch (Herrenhemd unter Nagelpflege) | 616 | 616 |
| Farbe und Grösse in einem Feld («Marineblau-40/41») | 114 Artikel | alle getrennt, Nummern der Ausführungen unverändert |
| Strass als «Diamant», «Rubin», «Smaragd» | 67 Texte, 114 Artikel mit falscher Auswahl | alle |
| «Schweizer Quarzwerk», «Schweizer Souvenir» bei Ware aus China | 212 Texte | alle |
| Uhren mit fremdem Modellnamen, falschem «Swiss made» oder falschem Zertifikat auf dem Zifferblatt | 66 | auf Entwurf |
| Fasnacht auf Französisch (Übersetzung ChatGPT, geprüft) | 120 Artikel | Titel, Text, Suchtext, Auswahl |

Dazu 964 Grössentabellen als echter Text statt als Bild und zehn Artikel mit Grössen unter «Farbe».

**Nachmittag 27.12. (Name gegen Foto, Auswahl, Farben, Bereiche):**

| Fehler | Umfang | behoben |
|---|---|---|
| Name passt nicht zum Foto («Hundepullover» ist eine Grillpfanne, «Tragbarer Härter» eine Dockingstation), Text ebenso | 388 von 2 613 geprüften, dazu 96 Kleidungsstücke (56 «Röcke» waren Kleider) | alle, Name, Text, Kategorie und meist ein besseres Titelbild |
| Name nennt eine Farbe, obwohl mehrere wählbar sind | 648 | 648, Farbe aus dem Namen genommen |
| Auswahl aus Codes («SKU7», «Modell 13», «Star6») | rund 90 Artikel | am Bild der Ausführung benannt («Lavendel, Papier hellgrün») |
| **Bereiche Beauty, Wohnen, Tiere, Spielzeug, Sport, Auto, Handy, Computer nie nachgetragen:** der Lauf vom Vormittag deckte nur Mode, Schmuck und Rucksäcke | 4 776 Artikel, 6 629 Zuordnungen | alle eingetragen, der tägliche Lauf nimmt sie jetzt mit (`BEREICHE: alle`) |
| Artikel ganz ohne Menü-Kategorie | 1 402 von 67 398 | 407 über die nächsten Nachbarn (Titel und Bild) eingeordnet, Rest offen |
| Google- und Shop-Kategorie widersprechen sich grob | 434 von 1 558 Widersprüchen | 434 |
| Bestellnummer ohne Stecker-Angabe bei Geräten mit US- und EU-Variante | 4 | 4 auf die EU-Ausführung gestellt |


## Wie es ging

- **Bildmodell statt Augen:** SigLIP2 (mehrsprachig, läuft ohne Netz) hat 68 571 Titelbilder in Zahlen übersetzt. Damit findet man in Minuten «Bild sieht aus wie ein Karton», «Titel sagt Rock, Bild zeigt Kleid» oder «ähnelt Marke X». Jeder Treffer wurde danach am Bild angesehen. Werkzeuge: `werkzeug/bildmodell/`.
- **Titelbild wählen:** `galerien.mjs` (Galerie lesen), `galladen.py`, `galrechnen.py`, `galwahl.py` (gut minus schlecht plus Ähnlichkeit zum deutschen Titel), `paare.py` (alt neben neu ansehen), `titelbild.mjs` (umstellen, Sicherung). Ab 0,05 Abstand stimmte fast jeder Vorschlag, zwischen 0,03 und 0,05 rund zwei von drei. Fehlgriffe: Rückenansichten, Schuhsohlen, gleiche Ware in anderer Farbe.
- **Der englische Name im Text verrät den Artikel:** Wo der Titel Unsinn war, stand im ersten Satz oft noch der Lieferantenname. `engsubj.py` listet beide nebeneinander.

## Damit es nicht wieder passiert

- `automation/lib/text_sauber.mjs` (mit `text_vokabular.mjs`): `grind_freigabe.mjs` säubert jede Beschreibung vor der Veröffentlichung, `cj_import_guard.mjs` hält englische Reste im Titel auf. Test 38 Prüfungen, zehn von zwölf Handmutanten erkannt, die zwei übrigen führten zu einem Test und einer Vereinfachung.
- `automation/lib/recht_sperre.mjs`: neue Gruppen (Schlagringe, Imitationswaffen, Kupierzangen, Inhalatoren, Gasumfüller, Lachgas-Zubehör, Funkangriff, Bleichcremen, Tierpräparate, US-Stecker, elektrische Wasserhähne, Sonnenschutzmittel, Tritium, Autoladestationen, Babynester, Uhrenkopien) und Halsbänder gegen Bellen. Test 222 Prüfungen, abgeglichen mit allen aktiven Titeln.
- **Täglicher Lauf `neue-artikel.yml`** (aufgerufen aus `tages-update.yml`): liest die Artikel der letzten Tage, egal welcher Importer sie angelegt hat. `neuimport_pruefen.mjs` setzt rechtlich Heikles auf Entwurf (höchstens 25, sonst nichts und roter Lauf) und markiert englische Namen mit `name-pruefen`; `kategorien_nachziehen.mjs` trägt fehlende Kategorie-Tags ein, entfernt aber nie. Stopp: `dropship/NEUIMPORT-PRUEFEN-FREI.txt` bzw. `KATEGORIEN-NACHZIEHEN-FREI.txt` löschen.
- Die Sortierregeln (`lib/kategorien.mjs`, `mode-taxonomie-2610/ALLES.json`) kennen jetzt Zusammensetzungen («Hundeleine», «Katzengeschirr») und die deutschen Wörter für Camisole, Distressed und Flyknit. Artikel für Hund und Katze stehen in beiden Kategorien, vorher in keiner.

## Rücknahme

Jeder Schreiblauf hat vorher den alten Stand gesichert: `sicherung/*.jsonl.gz` (Feld `h` = Handle, dazu die alten Werte). Titelbilder: `titelbild-vorher.jsonl.gz` enthält die alte Reihenfolge. Entwürfe: Tag am Artikel entfernen und aktivieren, die Weiterleitung löschen.

## Ungemessen

Wirkung auf Käufe und auf Google; ob die Google-App die neuen Titelbilder und Texte übernimmt (Anfang Januar mit `merchant-beschreibung.yml` nachsehen); Titelbilder jenseits der 3 196 auffälligsten; Marken, die nur auf einem hinteren Galeriebild zu sehen sind (Beispiel aus dieser Nacht: Badeshorts, deren Titelbild die unbedruckte Rückseite zeigte).

## Lehren

1. **`currentBulkOperation` gehört nicht dir.** Es zeigt den neuesten Export der App, auch den einer anderen Sitzung. Beinahe hätte ein fremdes Ergebnis die Textdatei überschrieben. Immer die eigene Nummer abfragen (`bulkid.mjs`).
2. Ein Lauf mit fünf Arbeitern verbraucht das ganze Abfrage-Budget: Grosse Einzelabfragen daneben warten ewig. Kleine Portionen nehmen.
3. Ein Wortfilter ist erst fertig, wenn er mit frischen Augen über alle Titel gelaufen ist: Nach zwei Durchgängen fehlten noch 620 («Suede», «Dress», «Bracelet»).
4. Rohtext des Lieferanten nicht verachten: Er ist die einzige Quelle, die den Artikel kennt.
5. Händlernamen sind oft nach rund 30 Zeichen abgeschnitten. Über den Strichcode kommt man zur Artikelnummer des Herstellers und damit zu den echten Angaben.
6. Ein Zusammenführen in einem schmalen Checkout (sparse) räumt Ordner weg, die nicht auf seiner Liste stehen. Nichts ist verloren, der Ordner muss auf die Liste: `git sparse-checkout add /pfad/`.
7. **Ein Name aus dem Text allein ist in einem von acht Fällen falsch.** Foto ansehen, und zwar die ganze Galerie: «Inner Ring 15 mm» in der Auswahl macht aus dem Armreif einen Ring.
8. **Umbenennen heisst vier Stellen:** Titel, Beschreibung, Suchtext, Kategorie. Nach 2 900 neuen Namen redeten 798 Beschreibungen noch vom alten Ding, und 616 Kategorien waren falsch.
9. **Vor dem Umbenennen an die Regeln denken:** «Trägertop» flog aus der Top-Kategorie, weil die Regel nur «Cami» kannte. `werkzeug/kategorien/katdiff.mjs` zeigt vorher, was ein Artikel verliert.
10. **Nur eintragen, nie automatisch entfernen:** Von 2 950 Vorschlägen zum Entfernen war ein Teil falsch (Kleider ohne das Wort «Damen»). Entfernt wurde nur bei den 66 Artikeln mit berichtigter Kategorie.
11. **Wer importiert, ordnet ein:** Seit dem letzten Lauf über den ganzen Katalog kamen 13 774 Artikel ohne Kategorie-Tags dazu. Ein Lauf, der nur auf Zuruf fährt, ist kein Schutz.
12. Kopien von Uhren verraten sich im Kleingedruckten auf dem Zifferblatt. Auf dichten Bögen sieht man es nicht; Texterkennung bei 1000 Pixeln findet es.
13. **«Alle Kategorien eingetragen» war falsch:** Die Regeln liegen in zwei Teilen, der zweite (Bereichsdateien) braucht einen eigenen Schalter. Nach dem Eintragen immer zählen, wie viele Artikel noch in keiner Menü-Kategorie stehen (`werkzeug/kategorien/ohneheim.py`), nicht nur, wie viele man eingetragen hat.
14. **Codes in der Auswahl lassen sich lesen:** Jede Ausführung hat ein eigenes Bild. `varblatt.py` stellt sie nebeneinander, danach heisst «SKU7» «Vergissmeinnicht, Papier beige».
15. Die Nummer im Bild kann der Nummer der Ausführung widersprechen (Rouge Nr. 1 und Nr. 3 vertauscht): zuerst Bild und Bestellnummer vergleichen, dann benennen.
16. Ein Helfer schlägt auch dann einen Wert vor, wenn ihm ein Bild fehlt (Gusseisentopf, drei von vierzehn Grössen falsch). Vorschläge für die Auswahl immer gegen die Bestellnummer prüfen.
