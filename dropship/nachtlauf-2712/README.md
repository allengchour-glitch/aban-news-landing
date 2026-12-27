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
| nachgemachte Marken, geschützte Figuren, Waffen, Hoheitszeichen, Tierhalsbänder | rund 220 | auf Entwurf, der Grund steht als Tag am Artikel |

Dazu 964 Grössentabellen als echter Text statt als Bild und zehn Artikel mit Grössen unter «Farbe».

## Wie es ging

- **Bildmodell statt Augen:** SigLIP2 (mehrsprachig, läuft ohne Netz) hat 68 571 Titelbilder in Zahlen übersetzt. Damit findet man in Minuten «Bild sieht aus wie ein Karton», «Titel sagt Rock, Bild zeigt Kleid» oder «ähnelt Marke X». Jeder Treffer wurde danach am Bild angesehen. Werkzeuge: `werkzeug/bildmodell/`.
- **Titelbild wählen:** `galerien.mjs` (Galerie lesen), `galladen.py`, `galrechnen.py`, `galwahl.py` (gut minus schlecht plus Ähnlichkeit zum deutschen Titel), `paare.py` (alt neben neu ansehen), `titelbild.mjs` (umstellen, Sicherung). Ab 0,05 Abstand stimmte fast jeder Vorschlag, zwischen 0,03 und 0,05 rund zwei von drei. Fehlgriffe: Rückenansichten, Schuhsohlen, gleiche Ware in anderer Farbe.
- **Der englische Name im Text verrät den Artikel:** Wo der Titel Unsinn war, stand im ersten Satz oft noch der Lieferantenname. `engsubj.py` listet beide nebeneinander.

## Damit es nicht wieder passiert

- `automation/lib/text_sauber.mjs` (mit `text_vokabular.mjs`): `grind_freigabe.mjs` säubert jede Beschreibung vor der Veröffentlichung, `cj_import_guard.mjs` hält englische Reste im Titel auf. Test 38 Prüfungen, zehn von zwölf Handmutanten erkannt, die zwei übrigen führten zu einem Test und einer Vereinfachung.
- `automation/lib/recht_sperre.mjs`: neue Gruppen (Schlagringe, Imitationswaffen, Kupierzangen, Inhalatoren, Gasumfüller, Lachgas-Zubehör, Funkangriff, Bleichcremen, Tierpräparate, US-Stecker) und Halsbänder gegen Bellen. Test 150 Prüfungen, abgeglichen mit allen aktiven Titeln.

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
