# Models auf Produktfotos austauschen — Pilot 21.12.2026

**Stand 21.12.2026, ~18:25 UTC.** Pilot fertig: 3 Vorher/Nachher-Beispiele, die Ware ist auf allen drei pixelgleich
mit dem Original. **Im Shop ist nichts geändert**, nichts hochgeladen, nichts gepostet. Nächster Schritt: das Ja oder Nein
des Betreibers zu den Beispielen (Kontaktbogen im Arbeitsordner, siehe unten).

## 1. Anlass

Betreiber 21.12.2026, wörtlich: «für asiatische personen austauschen mit eurpäische personen». Auf Rückfrage: gemeint sind
die **Produktfotos** im Shop. Viele Lieferantenfotos (CJ) zeigen ostasiatisch wirkende Models, die Kundschaft ist in der
Schweiz. Verabredet: zuerst 3 Vorher/Nachher-Beispiele, erst nach seinem Ja wird im Shop etwas geändert. Kosten: rund
4 Rappen pro Bild über sein Gemini-Guthaben.

Leitplanken für den Pilot: keine Kinder oder Jugendlichen bearbeiten; Menschen neutral beschreiben, keine Stereotype;
«europäisch» heisst Models, wie sie in Schweizer Modekatalogen üblich sind, mit gleichem Alter, gleicher Pose und gleichem
Ausdruck; die **Ware bleibt in Farbe, Muster, Schnitt, Länge, Details, Beschriftung und Proportionen unverändert**.

## 2. Umfang (Zählung des Messers, 21.12., nur gelesen)

- **Nachfrage-Liste:** 300 aktive Produkte (Startseiten-Helden, Käufe/Warenkorb/Kasse 60 T, Werbe-Kandidaten, Landeseiten
  ab 7 Sitzungen in 30 T). Material: 1'489 Bilder (Hauptbild plus bis 4 Galeriebilder), 25 Kontaktbögen von Auge
  durchgesehen, Gegenprobe mit dem OpenCV-Gesichtsfinder.
- Person sichtbar: 154 von 300 Produkten. Meist nur Körperteile, weil der Kopf abgeschnitten ist (Hemden, Hosen, Schuhe,
  Uhren am Handgelenk).
- Gesicht erkennbar: 19 Produkte. Davon wirken **4 ostasiatisch (10 Bilder, 3 davon Hauptbilder)**, 10 nicht, 1 unklar,
  **4 Produkte zeigen Kinder (9 Bilder) — die werden nie bearbeitet.**
- Hochrechnung auf 65'828 aktive Produkte (ohne CH-Lager): etwa 1'100 Hauptbilder (Spanne 400 bis 2'700), rund 1–2 % des
  Katalogs; mit Galeriebildern geschätzt 1'500 bis 3'000 Produkte. Die übrigen rund 40'000 Produkte (Haustier,
  Elektronik, Wohnen, Küche) zeigen praktisch keine Gesichter.
- «Wirkt ostasiatisch» ist ein Eindruck vom Foto, kein Wissen über die Person.
- **Folgerung:** Unter den Produkten, die Kundinnen tatsächlich sehen, betrifft es 4 von 300. Ein Massenlauf lohnt sich
  nicht; sinnvoll ist, gezielt die wenigen Nachfrage-Bilder zu bearbeiten.
- Lücke: Der Messer hat je Produkt nur die ersten 5 Bilder angesehen. Die drei Pilot-Produkte haben 11, 12 und 8 Bilder.

## 3. Pilot

### Verfahren

1. Original in voller Grösse vom CDN geladen (Prüfsumme festgehalten).
2. Ausschnitt um den Kopf an `gemini-2.5-flash-image` geschickt (Jacke 480×480, Steppjacke 320×320, Uhr ganzes Bild 800×800),
   englische Anweisung: nur das Gesicht wird zu einem anderen erwachsenen Model europäischen Aussehens wie in Schweizer
   Modekatalogen, gleiches Geschlecht und Alter, gleiche Kopfhaltung, Blickrichtung, Mimik und Frisurform, Hautton passend zu
   Hals bzw. Hand; Ware, Hintergrund, Licht, Ausschnitt und Bildgrösse unverändert; kein Text, kein Wasserzeichen.
3. KI-Ausgabe (1024×1024) auf Ausschnittgrösse gebracht und **ausgerichtet** (SIFT-Merkmale ausserhalb des Kopfes; gewählt wird
   der kleinste Rest aus Identität, SIFT und SIFT+ECC). Farbe am glatten Ring um den Kopf angeglichen, mit «kein Schaden»-Prüfung.
4. **Nur der Kopf wird ins Original eingesetzt:** eine von Hand gezeichnete Kopfmaske (Polygon um Haare, Gesicht, Ohren; Hand,
   Uhr, Kette, Kragen und Fell bleiben draussen) mit weichem Rand **nach innen**. Ausserhalb der Maske bleibt jedes Pixel
   das Original. Gespeichert als JPEG q95 (4:4:4) mit dem ICC-Profil des Originals, Pixelgrösse wie das Original.
5. Prüfung: Pixelvergleich ausserhalb der Maske, Messung im Waren-Rechteck (mittlerer Farbabstand ΔE, Kantenvergleich),
   Ansicht von Original, KI-Rohbild und Ergebnis nebeneinander sowie vergrössert (Hals, Haaransatz, Handkante).

### Ergebnis je Bild

| Produkt (Handle) | Bild | Versuche | Ware gleich | Geänderte Fläche | Ware im Endbild (JPEG) | Ware im KI-Rohbild |
|---|---|---|---|---|---|---|
| `kurze-kapuzenjacke-mit-fellkragen-626300` | Hauptbild, Startseiten-Held, 1500×2000 | 1 | **ja** | 1.7 % (nur Kopf) | 0 Pixel ausserhalb der Maske geändert; nach JPEG im Rechteck Jacke mittel 0.50/255, ΔE 0.38 | Fell/Kapuze verändert: ΔE 4.5, Kantenkorrelation 0.84 |
| `kurze-herren-steppjacke-mit-stehkragen-oder-ka-605000` | Hauptbild, 835×835 | 1 | **ja** | 3.8 % | 0 Pixel ausserhalb der Maske; JPEG mittel 0.59/255, ΔE 0.55 | Steppung neu gezeichnet: ΔE 7.0, Kantenkorrelation **0.30** |
| `multifunktionale-quarz-herrenuhr-eckig-615800` | Galeriebild 5, 800×800 | 1 | **ja** | 23.9 % | 0 Pixel ausserhalb der Maske; JPEG mittel 0.65/255, ΔE 0.35 | Zifferblatt/Band verändert: ΔE 5.9, Kantenkorrelation 0.85 |

Lesart: ΔE unter 1 ist von Auge nicht unterscheidbar; die JPEG-Werte stammen nur vom erneuten Speichern. Die rechte Spalte
zeigt, was die Bild-KI **allein** mit der Ware gemacht hätte — darum wird nur der Kopf übernommen. Ein ganzes KI-Bild wäre
nicht Google-tauglich, weil es nicht mehr die gelieferte Ware zeigt.

Beobachtungen von Auge:
- **Jacke:** junge Frau, hellbraunes, streng zurückgekämmtes Haar, natürliches Make-up, Blick in die Kamera. Hals, Kette,
  Kapuze und Fell sind Original. Eine abstehende Haarsträhne des Originals schien zuerst schwach durch → Maske erweitert, weg.
- **Steppjacke:** Mann um 35, dunkelbraunes Haar, Bartschatten. Der Kopf ist etwas weniger ins Profil gedreht als im
  Original, wirkt aber natürlich. Rollkragen und Jacke sind Original.
- **Uhr:** junger Mann, kurzes dunkles Haar, ernster Blick; die Hand an der Stirn und die Uhr sind Original. Die Kante
  Gesicht/Hand ist ohne Naht.
- Zwei Fehler im eigenen Werkzeug gefunden und behoben, bevor etwas gezeigt wurde: (1) Die ECC-Feinausrichtung driftete beim
  Steppjacken-Bild um 17 px, weil die KI die Steppung neu gezeichnet hatte → jetzt wird zwischen Identität, SIFT und SIFT+ECC
  nach dem kleinsten Rest gewählt. (2) Die Farbangleichung lernte aus der neu gezeichneten Steppung einen Rotstich → jetzt nur
  glatte Ring-Pixel, enge Grenzen und Verwerfen, wenn es schlechter wird.

### Metadaten

In alle drei Ergebnisse geschrieben und mit exiftool 12.76 zurückgelesen:
`XMP-iptcExt:DigitalSourceType = http://cv.iptc.org/newscodes/digitalsourcetype/compositeWithTrainedAlgorithmicMedia`.
IPTC nennt diesen Wert «Edited using Generative AI — Augmentation, correction or enhancement using a Generative AI model, such
as with inpainting or outpainting operations» (Stand 17.09.2024) — genau dieser Fall. Das C2PA-Manifest der Gemini-Ausgabe
geht beim Einsetzen ins Original verloren; das XMP-Feld ersetzt es.

### Dateien (Arbeitsordner, nicht im Repo)

`/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/personen_2112/`
- `vorher_nachher.jpg` — Kontaktbogen für den Betreiber (1400 px breit, je Produkt vorher/nachher, Vergrösserung, Beschriftung)
- `vorher/`, `nachher/` — Originale und Ergebnisse in Originalgrösse
- `pilot/` — KI-Rohbilder, ausgerichtete Fassungen, verlustfreie Beweis-PNGs, Messungen je Bild, Aufruf-Protokoll `aufrufe.jsonl`
- `skripte/` — Aufruf mit hartem Zähler, Einsetzen/Messen, Masken, Kontaktbogen, Tor-Prüfungen; `tore_pilot.md`

## 4. Google-Bedingungen (Recherche des Messers, 21.12., ergänzt)

Ein KI-bearbeitetes Bild ist Google-tauglich, wenn:
1. **Die Ware genau so aussieht, wie sie geliefert wird.** «Your primary image must clearly display the exact item being
   sold.» Keine nachträglichen Texte, Grafiken, Wasserzeichen oder Logos im Bild; Produkt füllt 75–90 %. Zu Models sagt Google
   nichts — das Gesicht darf wechseln, die Ware nicht. Im Pilot erfüllt: ausserhalb der Kopfmaske Pixelgleichheit.
2. **KI-Kennzeichnung in den Metadaten.** «All images created using generative AI must contain meta data indicating that the
   image was AI-generated» und «Don't remove embedded metadata tags such as the IPTC DigitalSourceType property». Gilt für
   image_link, additional_image_link, lifestyle_image_link. Google nennt die Werte TrainedAlgorithmicMedia (ausdrücklich),
   CompositeSynthetic und AlgorithmicMedia; **compositeWithTrainedAlgorithmicMedia nennt die Google-Seite nicht.** Was bei
   fehlenden Metadaten passiert, schreibt Google nicht.
3. **Shopify muss die Metadaten behalten.** Keine offizielle Doku. Im Entwicklerforum (03.05.–04.09.2026) verschwand
   DigitalSourceType beim Upload (Admin und API); ein Shopify-Mitarbeiter schrieb «should be fixed now», unbestätigt. Darum
   ein Tor nach dem ersten echten Upload (siehe Vorschlag). Die App «Google & YouTube» schickt alle Produktbilder als
   additional_image_link an Google.
4. **Bildgrösse:** ab 31.01.2027 mindestens 500×500 px, empfohlen 1500×1500. Erfüllt (Ergebnis = Originalgrösse).
5. **Gesetzliche Kennzeichnung (unabhängig von Google, keine Rechtsberatung):** EU-KI-Verordnung Art. 50 gilt seit
   02.08.2026; Art. 50 Abs. 4 verlangt die Offenlegung von KI-veränderten Bildern, die echten Personen ähneln und fälschlich
   echt wirken. Laut IT-Recht-Kanzlei (31.07.2026) ist ein KI-Model im Kleidungsbeispiel «regelmässig» kennzeichnungspflichtig,
   der Hinweis gehört ans Bild, und «eine Kennzeichnung macht eine unzutreffende Darstellung jedoch nicht zulässig». Gilt für
   Inhalte, die in der EU genutzt werden (Shop aus der EU erreichbar, DE-Markt geplant). Schweiz: keine ausdrückliche Pflicht,
   aber UWG Art. 3 Abs. 1 lit. b (Irreführung); Vernehmlassung zu KI-Regeln ab Frühling 2027.
6. **Rechte an den Fotos:** Die Fotos gehören den Lieferanten; die Bearbeitung ist ein abgeleitetes Werk, der Körper des
   ursprünglichen Models bleibt im Bild. Google: «Make sure you have the necessary rights to any images you upload.»

## 5. Kosten

| Posten | Aufrufe | Token | USD |
|---|---|---|---|
| Zugangstest des Messers (64×64-Testbild) | 1 | 275 ein / 1'290 aus | 0.0388 |
| Pilot Jacke | 1 | 472 ein / 1'290 Bild aus | 0.0388 |
| Pilot Steppjacke | 1 | 473 / 1'290 | 0.0388 |
| Pilot Uhr | 1 | 475 / 1'290 | 0.0388 |
| **Summe** | **4 von 9 erlaubten** | | **0.155 (Deckel 0.60)** |

- Pilot allein: 3 Aufrufe, **USD 0.117 ≈ CHF 0.10**, also rund **3 Rappen pro Bild** (Kurs 0.82435 = Repo-Konstante
  `USD_CHF` vom 23.10.2026). Mit Zugangstest USD 0.155 ≈ CHF 0.13. Kein Wiederholversuch nötig.
- Preisgrundlage (Google-Preisseite, gelesen 21.12.2026): Eingabe USD 0.30 pro 1 Mio. Token (Text/Bild), Bildausgabe USD 30
  pro 1 Mio. Token; ein Bild bis 1024×1024 = 1'290 Token = USD 0.039. Gratis-Stufe für dieses Modell: «Not available».
- Kein anderer bezahlter Dienst benutzt. Schlüssel nur aus der Umgebung gelesen, nirgends ausgegeben oder gespeichert.
- **Achtung Modell:** Dieselbe Preisseite meldet `gemini-2.5-flash-image` als veraltet, Abschaltung am **15.03.2027**
  (empfohlener Nachfolger «Gemini 3.1 Flash Lite Image»). Ein späterer Lauf braucht vorher einen kleinen Pilot mit dem
  Nachfolger; das Einsetz-Verfahren bleibt gleich.

## 6. Vorschlag für die Umsetzung — erst NACH dem Ja des Betreibers

1. **Reihenfolge (Nachfrage-Produkte zuerst, nur Erwachsene):**
   - (a) Jacke 626300 (Startseiten-Held): alle Bilder mit Gesicht. Von den ersten 5 sind es 4 (Bild 1, 3, 4, 5); die Bilder
     6–11 vorher ansehen. **Alle Gesichtsbilder eines Produkts in einem Zug, mit demselben neuen Gesicht** — das Pilot-Ergebnis
     wird als Referenzbild mitgeschickt. Sonst zeigt die Galerie zwei verschiedene Personen im selben Outfit.
   - (b) Steppjacke 605000 (17 Sitzungen in 30 T): Hauptbild liegt als Pilot vor; Bilder 6–12 prüfen.
   - (c) Uhr 615800 (Werbe-Kandidat): Galeriebild 5 liegt als Pilot vor; Bilder 6–8 prüfen.
   - Nicht: `flower-knows-unicorn-relief-puder-blush-203584` (nur Augenausschnitt, Fremdmarke im Titel — zuerst Ware klären).
   - Danach monatlich die Nachfrage-Liste (Top 300) nach dem Verfahren des Messers neu ansehen; nur neue Fälle bearbeiten.
2. **Tagesdeckel:** höchstens 10 Bilder und USD 0.60 pro Tag, höchstens 3 Versuche pro Bild; harter Zähler im Aufrufskript.
   Bricht ein Ware-Tor, stoppt der Lauf für den Tag.
3. **Original ersetzen, nicht als zweites Bild behalten.** Begründung: Original und Bearbeitung nebeneinander zeigen dieselbe
   Ware an zwei verschiedenen Menschen — das verwirrt und verfehlt den Zweck. Google bekommt ohnehin alle Bilder; die
   Transparenz kommt vom sichtbaren Hinweis und den Metadaten, nicht vom Original daneben. Weg: `fileUpdate` mit
   `originalSource` (laut Admin-API-Schema «The source from which to update a media image») — gleiche Medien-ID, gleiche
   Position, Variantenbilder und Alt-Text bleiben verknüpft.
4. **Kinder nie:** Bilder mit Kindern oder Jugendlichen werden nicht bearbeitet, auch nicht in Familien-Sets mit
   Erwachsenen; bei unklarem Alter wird übersprungen.
5. **Rückweg:** Vor jedem Ersetzen in ein Protokoll (JSONL) schreiben: Produkt-ID, Medien-ID, Position, Alt-Text,
   Original-URL, Prüfsumme; Originaldatei sichern (Arbeitsordner und als eigene, nicht verknüpfte Datei in Shopify-Dateien).
   Zurück = `fileUpdate` mit der gesicherten Originaldatei. Den Rückweg beim ersten Bild einmal echt ausprobieren.
6. **Sichtbarer Hinweis:** nicht ins Bild schreiben (Google verbietet Text im Bild), sondern im Theme als kleine Zeile
   unter der Galerie, z. B. «Model-Foto mit KI bearbeitet, Ware unverändert», gesteuert über einen Produkt-Tag
   (Vorschlag `ki-model-bild`). Das ist eine Theme-Änderung und braucht ebenfalls das Ja.
7. **Wächter:**
   - Gleich nach dem ersten Upload: CDN-Original **und** eine verkleinerte Variante (`&width=600`) mit exiftool lesen. Fehlt
     DigitalSourceType → Bild zurücknehmen, Lauf stoppen.
   - Vor jedem Upload: Kontaktbogen vorher/nachher von Auge, Pixelgleichheit ausserhalb der Maske = Pflicht.
   - 2–3 Tage nach dem Upload: Merchant-Meldungen der bearbeiteten Produkte (Feedback der App «Google & YouTube», bestehende
     `automation/google_feedback_wache.py`). Jede neue Bildmeldung («Unable to show image», Overlay, Irreführung) → Rückweg.
8. **Geschätzte Gesamtkosten:** Welle 1 (3 Produkte, je nach Galerie etwa 6–10 Gesichtsbilder inkl. Wiederholungen)
   **USD 0.25–0.60 ≈ CHF 0.20–0.50**. Ein Katalog-Lauf (nicht empfohlen): ~1'100 Hauptbilder ≈ USD 45–140, mit Galerien
   USD 230–460. Der eigentliche Engpass ist nicht das Geld, sondern Maske und Sichtprüfung je Bild (im Pilot von Hand).

## 7. Offen

- **Ja/Nein des Betreibers** zu den 3 Beispielen (Kontaktbogen `vorher_nachher.jpg`).
- Ob Shopify das XMP-Feld behält, ist ungetestet (es wurde nichts hochgeladen).
- Wert des Feldes: `compositeWithTrainedAlgorithmicMedia` ist laut IPTC genau «mit generativer KI bearbeitet», steht aber
  nicht auf der Google-Seite; `compositeSynthetic` steht dort und trifft laut IPTC ebenfalls zu («Composite including
  generative AI elements»). Das Feld nimmt nur einen Wert — vor dem Rollout festlegen.
- Rechte an den Lieferantenfotos (Bearbeitung erlaubt?) und die Form des sichtbaren Hinweises sind nicht abschliessend geklärt.
- Galeriebilder 6+ der drei Pilot-Produkte sind noch nicht angesehen.

## Prüfer (21.12., unabhängig)

Geprüft am 21.12.2026, ~18:30–18:55 UTC. Es gab keinen neuen Bild-KI-Aufruf und keinen Schreibzugriff auf den Shop. Messungen und
Bögen liegen im Arbeitsordner unter `pruefer/`: `diff_pruef.py`, Zoom-Bögen `z*_*.jpg`, Galerie-Bögen `bogen_galerie_*.jpg`.

**Urteil: Alle 3 Bilder sind tauglich, keine Grenze wurde verletzt.**

| Bild | Ware unverändert? (eigene Messung) | Model (eigene Ansicht, bis 3-fach vergrössert) | Urteil |
|---|---|---|---|
| Jacke 626300, Hauptbild | **Ja.** Die verlustfreie Fassung weicht vom CDN-Original nur in einer zusammenhängenden Kopfzone ab: 44'260 Pixel = 1.48 %, x 687–913 / y 73–355. Kapuze, Fell, Kette und Reissverschluss sind unberührt. Ausnahme: 11 Randpixel am Kapuzensaum unter dem Kiefer, um höchstens 12/255 verändert (unsichtbar). Im JPEG ausserhalb der Zone: Mittel 0.20, Maximum 9 von 255. | Erwachsene Frau, Anfang bis Mitte 20, wirkt natürlich. Haaransatz und Übergang Kiefer/Hals ohne Naht, Ohrringe am richtigen Ort, die abstehende Strähne des Originals ist sauber entfernt. Das Haar ist etwas weicher gezeichnet und das Gesicht minimal heller als der Hals; von Auge unauffällig. | tauglich |
| Steppjacke 605000, Hauptbild | **Ja.** Eine Kopfzone, 25'870 Pixel = 3.71 %, x 354–539 / y 11–200. Der Rollkragen beginnt 3–7 px unter dem Maskenrand und ist dort höchstens um 3/255 verändert. Jacke und Kapuze sind unberührt. Im JPEG ausserhalb: Mittel 0.34, Maximum 10. | Erwachsener Mann, etwa 30–35, wirkt natürlich. Übergang Kinn/Rollkragen sauber, der Hintergrund um den Kopf zeigt keine Stufe (Helligkeit innen/aussen 207/208). Der Kopf ist etwas frontaler als im Original, passt aber zur Haltung. | tauglich |
| Uhr 615800, Galeriebild 5 | **Ja.** Eine Zone, 151'781 Pixel = 23.72 %, x 111–477 / y 0–553. In den Zeilen der Uhr (y 325–540) endet die Maske bei x 449, die Uhr beginnt bei x 478, also mindestens 29 px Abstand. Hand, Finger, Band und Kette sind unberührt. Im JPEG ausserhalb: Mittel 0.39, Maximum 9. | Junger erwachsener Mann, wirkt natürlich. Kante Gesicht/Hand ohne Naht, Kinn/Hals sauber. Die Haut ist etwas glatter als im Original. | tauglich |

- **Metadaten:** mit exiftool 12.76 selbst zurückgelesen. Alle drei tragen
  `XMP-iptcExt:DigitalSourceType = …/compositeWithTrainedAlgorithmicMedia`.
  - Das ICC-Profil c2ci ist bytegleich mit dem Original (Jacke, Uhr). Die Steppjacke hat wie ihr Original kein ICC-Profil.
  - Die Dateien sind JPEG 4:4:4, etwa Qualität 95.
  - Ein C2PA-Manifest steckt nur noch in den Rohbildern, nicht in den Ergebnissen.
  - Das Original-EXIF (Orientation «normal», HostComputer) fehlt; das schadet nicht.
- **Kosten:** nachgerechnet.
  - Laut `aufrufe.jsonl` gab es 3 Aufrufe mit je 1'290 Bild-Token und 472/473/475 Eingabe-Token. Das ergibt USD 0.11653 ≈ CHF 0.096, also 3.2 Rappen pro Bild.
  - Mit dem Zugangstest des Messers sind es 4 Aufrufe für USD 0.15531 ≈ CHF 0.128. Das sind 26 % des Deckels.
  - Gegenprobe: Im Arbeitsordner liegen genau 4 Dateien mit Googles C2PA-Signatur (3 Rohbilder und der Zugangstest). Die Dateien in `pilot/attrappe/` sind lokale Attrappen ohne C2PA.
  - Die Preise stehen so auf der Google-Preisseite: USD 0.30 pro 1 Mio. Eingabe-Token, USD 30 pro 1 Mio. Bild-Token, 1'290 Token = USD 0.039. Eine Gratis-Stufe gibt es nicht («Not available»). Abschaltung am 15.03.2027.
- **Grenzen:**
  - Der Shop ist unverändert. Die 3 CDN-Originale sind heute bytegleich (sha256 wie in `vorher_sha256.txt`).
  - Im Admin gelesen: Die 3 Produkte haben 11, 17 und 8 Medien, alle vor heute angelegt. Unter «Dateien» gibt es keine Datei mit Pilot-Namen.
  - Die Skripte enthalten keinen Schreibaufruf, nur Gemini-Aufrufe und CDN-Abrufe.
  - Im Arbeitsordner und im Bericht stehen keine Schlüssel. Der Bericht enthält keine E-Mail-Adressen, Telefonnummern oder Namen.
  - Die Tore T1–T8 des Piloten zeigen bei Wiederholung alle TOR-OK.
  - Der Bericht wurde vom Auto-Committer mitgenommen und gepusht (Commit d560f20958, 18:24 UTC), nicht vom Piloten. Dieser Abschnitt geht denselben Weg.
- **Quellen nachgelesen am 21.12.:** Die Aussagen des Messers stimmen. Geprüft habe ich:
  - Google 6324350: Hauptbild «exact item», KI-Metadaten mit 3 Werten, mindestens 500×500 ab 31.01.2027, Produkt 75–90 %, keine Overlays. Zu Models steht dort nichts.
  - Google 14743464 (gilt für image_link, additional_image_link und lifestyle_image_link; ohne Datum) und 14572008 (Februar 2024).
  - Shopify-Forum: Antworten von Shopify am 14.05., am 27.07. («should be fixed now») und am 04.09.; bestätigt hat den Fix niemand.
  - Goodwin (03.08.2026), IT-Recht-Kanzlei (31.07.2026), WEKA (05.03.2026), Bundesrat (28.10.2026).
  - Gemini-Bilddoku: SynthID in allen Bildern; «Make sure you have the necessary rights to any images you upload»; das Modell gilt als «legacy».
  - IPTC-Vokabular, live abgerufen; es ist identisch mit der Kopie des Piloten.
  - Präzisierungen stehen unten in Punkt 4 und 5.

**Korrekturen und Ergänzungen für die Umsetzung**
1. **Die Steppjacke hat 17 Medien, nicht 12** (Admin, 21.12.). In 6.1 (b) muss es «Bilder 6–17» heissen.
2. **Die Galerien enthalten Byte-Duplikate.**
   - Jacke: 11 Medien, aber nur 6 verschiedene Bilder. Pos. 10 = Hauptbild 1, Pos. 8 = 2, Pos. 11 = 3, Pos. 7 und 9 = 4.
   - Uhr: Pos. 3 = 4 = 8. Steppjacke: Pos. 3 = 12.
   - Wer bei der Jacke nur Pos. 1 ersetzt, lässt auf Pos. 10 dasselbe Foto mit dem alten Gesicht stehen. Genau diese Verwirrung will 6.3 vermeiden. Duplikate deshalb gleich behandeln oder vorher entfernen; das Entfernen braucht eine eigene Freigabe.
3. **Weitere Gesichter:** Ich habe alle Galeriebilder angesehen.
   - Jacke: Pos. 3, 4 und 5 zeigen dasselbe Model (Pos. 3 und 4 in der roten Variante). Pos. 2 zeigt die untere Gesichtshälfte, Pos. 6 ist eine Collage mit 2 kleinen Ganzkörperbildern.
   - Steppjacke: Pos. 9, 13 und 14 zeigen weitere Models mit Gesicht (andere Farben). Pos. 7 und 16 zeigen den Rücken mit schwarzem Haar.
   - Uhr: Pos. 7 zeigt dasselbe Model, das Gesicht liegt direkt **hinter** Hand und Uhr (Silber-Variante). Hier liegt die Ware über dem Gesicht; das ist der riskanteste Fall. Die Uhr deshalb ganz bearbeiten (Pos. 5 und 7) oder gar nicht; Pos. 7 vorher einzeln testen.
   - Welle 1 umfasst damit eher 10–14 Gesichtsbilder, die 3 Pilotbilder eingerechnet. Unter dem Tagesdeckel braucht das 1–3 Tage.
   - Dass `gemini-2.5-flash-image` über mehrere Bilder dasselbe Gesicht liefert, ist nicht gesichert. Jede Galerie braucht eine Sichtprüfung.
4. **Wert des Metadaten-Felds:** Google nennt nur TrainedAlgorithmicMedia, CompositeSynthetic und AlgorithmicMedia. Die Seite 14572008 verlangt sogar wörtlich «trainedAlgorithmicMedia».
   - Empfehlung: **`compositeSynthetic`**. Google nennt diesen Wert, und laut IPTC trifft er zu («Mix or composite of several elements, at least one of which is Generative AI»).
   - Dass der Wert auf dem CDN erhalten bleibt, bleibt ein Tor; der Fix aus dem Forum ist unbestätigt.
5. **Sichtbarer Hinweis:** Der Satz «dürfte regelmässig nicht genügen» steht in einer Antwort der Kanzlei im Kommentarbereich (02.08.2026), nicht im Artikel selbst. In einer Antwort vom 29.07. hält die Kanzlei einen gut sichtbaren Hinweis direkt am Produktbild regelmässig für ausreichend.
   - Deshalb gehört der Hinweis **an jedes bearbeitete Bild**, als Badge im Theme. Er wird nicht in die Datei geschrieben, so bleibt Googles Overlay-Verbot unberührt. Eine Zeile unter der Galerie genügt nicht. Auf Google-Flächen bleibt nur die Kennung in den Metadaten.
   - Goodwin zitiert die Deepfake-Definition nicht; sie steht in Art. 3 Nr. 60 KI-VO. Goodwin schreibt: «deployers must also disclose deepfakes depicting real persons, places, or events».
6. **Nutzen und Risiko:** Betroffen sind 4 von 300 Nachfrage-Produkten. Der sichtbare Hinweis macht öffentlich, dass Models nach ihrem Aussehen ersetzt wurden; dieses Reputationsrisiko gehört in die Abwägung des Betreibers. Offen bleiben die Rechte an den Lieferantenfotos und am Bild des ursprünglichen Models.

**Empfehlung:** Nur gezielt umsetzen und erst nach dem Ja des Betreibers. Jacke und Steppjacke jeweils mit allen Gesichtsbildern, die Uhr erst nach einem Einzeltest von Pos. 7. Kein Katalog-Lauf, nie Kinder. Dazu den Wert `compositeSynthetic` mit Nachweis auf dem CDN und einen Hinweis direkt am Bild.

## Umsetzung 21.12. (Live-Gang «Nur 2 Jacken», 23:45–23:56 UTC)

Betreiber-Entscheid 21.12. ~19:00 UTC: «Nur 2 Jacken umsetzen». Umgesetzt wurden genau zwei Produkte; die Uhr 615800 und
alle anderen Produkte sind unberührt. Keine Bilder mit Kindern. Bild-KI: 11 Aufrufe, USD 0.43 (alle im Schritt «Bilder
bauen»; im Live-Gang 0 Aufrufe). Deckel war 30 Aufrufe / USD 1.50.

### Was ersetzt wurde

Weg: `fileUpdate` mit `originalSource` (hochgeladene Datei). Medien-ID, Position, Alt-Text und Variantenzuordnung bleiben;
der Dateiname in der Adresse bleibt, nur `?v=` ändert sich. Nach jedem Bild zurückgelesen: Status READY, Pixelmasse wie
vorher, Alt-Text gleich, die bei Shopify gespeicherte Originaldatei ist bytegleich mit der Ergebnisdatei (15 von 15).

**A) Steppjacke `kurze-herren-steppjacke-mit-stehkragen-oder-ka-605000`** (4 von 17 Medien; 13 bleiben Original, kein Gesicht)

| Pos. | Medien-ID | ersetzt (UTC) | neue CDN-Fassung | Sicherung (Datei-ID) | CDN gegen Ergebnisdatei (Mittel / Max von 255) |
|---|---|---|---|---|---|
| 1 | 78624255213959 | 23:47:39 | v=1797896855 | 78729530769799 | 0.828 / 29 |
| 9 | 78624255377799 | 23:47:45 | v=1797896863 | 78729530999175 | 0.0 / 0 |
| 13 | 78624255508871 | 23:47:52 | v=1797896868 | 78729531031943 | 0.0 / 0 |
| 14 | 78624255541639 | 23:47:58 | v=1797896876 | 78729531261319 | 0.0 / 0 |

**B) Kapuzenjacke `kurze-kapuzenjacke-mit-fellkragen-626300`** (11 von 11 Medien; gleiche Fotos haben dasselbe Ergebnis: 1=10, 2=8, 3=11, 4=7=9)

| Pos. | Medien-ID | ersetzt (UTC) | neue CDN-Fassung | Sicherung (Datei-ID) | CDN gegen Ergebnisdatei (Mittel / Max von 255) |
|---|---|---|---|---|---|
| 1 | 77777942184327 | 23:48:22 | v=1797896900 | 78729531490695 | 0.798 / 55 |
| 2 | 77777942086023 | 23:48:57 | v=1797896932 | 78729532047751 | 1.875 / 42 |
| 3 | 77777942118791 | 23:49:14 | v=1797896953 | 78729532506503 | 1.097 / 56 |
| 4 | 77777942151559 | 23:49:36 | v=1797896972 | 78729532965255 | 1.364 / 55 |
| 5 | 77777942217095 | 23:50:07 | v=1797897003 | 78729533849991 | 1.804 / 54 |
| 6 | 77777942249863 | 23:50:14 | v=1797897012 | 78729534112135 | 0.114 / 33 |
| 7 | 77777942282631 | 23:49:47 | v=1797896982 | 78729533391239 | 1.364 / 55 |
| 8 | 77777942348167 | 23:49:08 | v=1797896944 | 78729532211591 | 1.875 / 42 |
| 9 | 77777942380935 | 23:49:57 | v=1797896992 | 78729533620615 | 1.364 / 55 |
| 10 | 77777942413703 | 23:48:47 | v=1797896925 | 78729531851143 | 0.798 / 55 |
| 11 | 77777942446471 | 23:49:25 | v=1797896960 | 78729532735879 | 1.097 / 56 |

Schlussvergleich gegen die Sicherung vom Start (beide Produkte): Reihenfolge und Alt-Texte gleich, Variantenbilder gleich
(96 bzw. 12 Varianten), Hauptbild gleich, alle Medien READY, geänderte Adressen 4 bzw. 11, ungeplante Änderungen 0.

### CDN-Umkodierung (dokumentiert)

Shopify behält die hochgeladene Datei unverändert als Original, liefert über das CDN aber teils eine neu komprimierte
Fassung aus. Steppjacke Pos. 9, 13, 14: CDN-Pixel = Ergebnisdatei (Abweichung 0). Steppjacke Pos. 1 (Datei mit Qualität 95)
und alle Jackenbilder: neu komprimiert, mittlere Abweichung 0.1–1.9 von 255. Das ist dieselbe Grössenordnung wie bei den
Originalfotos vor dem Tausch (Pilot: 0.81) und betrifft das ganze Bild gleichmässig, nicht die Ware im Besonderen.

### Metadaten nach dem Hochladen

`XMP-iptcExt:DigitalSourceType = http://cv.iptc.org/newscodes/digitalsourcetype/compositeSynthetic` ist bei allen 15
Bildern vorhanden: in der gespeicherten Originaldatei, in der CDN-Fassung (JPEG) und in der verkleinerten Fassung
`width=600` (AVIF). Gelesen mit exiftool an den vom CDN geladenen Dateien. Shopify behält das Feld also. Nach dem
Rückweg-Test (Original zurück) war das Feld erwartungsgemäss leer.

### Rückweg

- **Getestet** an Steppjacke Pos. 1 (23:47 UTC): Original zurück → gespeicherte Datei bytegleich mit dem Original, CDN-Fassung
  bytegleich mit der alten CDN-Fassung; danach wieder das Ergebnis eingesetzt.
- **Sicherungen:** 15 Originale als unverknüpfte Dateien in Shopify (Inhalte > Dateien, Namen
  `sicherung-personen-2112-<produkt>-posNN.jpg`, je bytegleich mit dem Original geprüft), Liste mit Prüfsummen in
  `dropship/personen-bilder-2112/sicherung.json`; dazu alle 28 Originale im Arbeitsordner `rollout/original/`.
- **Befehl:** `python3 dropship/personen-bilder-2112/rueckweg.py` (Trockenlauf, prüft alle 15 Sicherungen),
  `… --los` setzt alle zurück und leert das Metafeld, `… --los --nur <Medien-ID>` nur ein Bild. Trockenlauf 23:56 UTC: 15 von 15 Sicherungen geprüft.
- Protokoll jeder Schreibaktion: `dropship/personen-bilder-2112/protokoll.jsonl`.

### Sichtbarer Hinweis «KI-bearbeitet» (Theme, nicht im Bild)

- Produkt-Metafeld `luxe.ki_medien` (Liste der Medien-IDs, Typ `list.single_line_text_field`) an beiden Produkten gesetzt
  und zurückgelesen (4 bzw. 11 IDs). Namespace und Schlüssel sind hier festgelegt worden; ein früherer Theme-Plan lag nicht vor.
- Neues Snippet `snippets/lx-ki-hinweis.liquid`: kleines Etikett unten links, nur wenn die Medien-ID im Metafeld steht.
  Text DE «KI-bearbeitet», FR «Retouché par IA», IT «Ritoccato con IA».
- Eingebunden im Live-Theme «Startseite 21.11.2026» (214565814663) in `snippets/product-media.liquid` (ein Aufruf nach dem
  Bild; gilt für Galerie, Zoom und Produktkarte), `snippets/card-gallery.liquid` (1 Parameter),
  `snippets/product-media-gallery-content.liquid` (6 Aufrufe, je 1 Parameter) und `sections/luxe-edit-home.liquid`
  (4 Kartenbilder der Startseite). Live-Dateien direkt vorher frisch gelesen, geschrieben 23:52 UTC, zurückgelesen: Inhalt gleich (5 von 5), keine Fehlermeldung der API.
- Sicherungen: `theme_backup/<datei>.vor-ki-hinweis-2112` (4 Dateien). Rücknahme des Hinweises: Metafeld leeren (dann gibt
  das Snippet nichts aus) oder die 4 Dateien aus der Sicherung zurückschreiben und das Snippet löschen.

### Prüfung der öffentlichen Seiten (23:53–23:55 UTC)

- WebFetch (anderer Ausgang): beide Produktseiten und die Startseite laden ohne «Liquid error»; die Kapuzenjacke zeigt auf
  Produktseite und Startseite («Trends entdecken») die neuen Bildfassungen (`v=17978969…`). Den Hinweistext gibt WebFetch
  nicht wieder (es liefert umgewandelten Text, kein HTML).
- Rohes HTML (frische Fassung, erkennbar an den neuen `v=`-Nummern): Kapuzenjacke 24 Hinweise, an allen 8 gezeigten Medien
  (jedes Medium steht 3-mal im HTML), FR-Seite 24× «Retouché par IA»; Startseite 1 Hinweis (Karte der Kapuzenjacke); Steppjacke mit
  gewählter Variante (Marineblau, Weinrot, Armeegrün, Saphirblau, je «mit Kapuze») je 3 Hinweise am richtigen Medium, ohne
  gewählte Variante 0 (die vier Bilder sind Variantenbilder und erscheinen erst mit der Farbe). Gegenprobe Kollektion
  `hype-jetzt` (83 Karten): 0 Hinweise, kein Fehler.
- Browser in Handybreite (390 px): Etikett sitzt unten links im Bild, überdeckt die Ware nicht.

### Offen nach der Umsetzung

- Merchant-Meldungen beider Produkte in 2–3 Tagen ansehen (`automation/google_feedback_wache.py`); bei neuer Bildmeldung Rückweg.
- Kapuzenjacke Pos. 2 und 8 (nur untere Gesichtshälfte) bleiben ein Grenzfall: Gesicht wirkt etwas weicher als der Hals.
- Steppjacke Pos. 7 und 16 (Rückenansichten, schwarzes Haar) sind bewusst Original geblieben.
- Nicht geprüft: Stellen, die das Produktbild ohne das Galerie-Snippet ausgeben (z. B. Suchvorschläge, Warenkorb); dort ist kein Etikett zu erwarten.

## Quellen

- Google Merchant Center, Bildlink [image_link]: https://support.google.com/merchants/answer/6324350 (de/en, gelesen vom Messer 21.12.2026)
- Google Merchant Center, KI-generierte Inhalte: https://support.google.com/merchants/answer/14743464 und Metadaten erhalten: https://support.google.com/merchants/answer/14572008
- Shopify-Entwicklerforum, IPTC-Metadaten beim Upload: https://community.shopify.dev/t/shopify-cdn-stripping-iptc-metadata-of-images/33886 (03.05.–04.09.2026)
- Goodwin, 03.08.2026: https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force
- IT-Recht-Kanzlei, Stand 31.07.2026: https://www.it-recht-kanzlei.de/ki-bilder-online-shop-kennzeichnungspflicht.html
- WEKA/Härting, 05.03.2026: https://www.weka.ch/themen/datenschutz-und-it-recht/kuenstliche-intelligenz-und-recht/article/kennzeichnung-ki-generierte-inhalte/
- Bundesrat, 28.10.2026: https://www.admin.ch/de/newnsb/s2TQiUUjrA5D
- Gemini-Preisseite (gelesen 21.12.2026): https://aistudio.google.com/docs/pricing — Preise, Gratis-Stufe, Abschaltung 15.03.2027
- Gemini-Bilddoku: https://aistudio.google.com/docs/image-generation (SynthID, Rechte an hochgeladenen Bildern)
- IPTC Digital Source Type, Vokabular als JSON (gelesen 21.12.2026): https://cv.iptc.org/newscodes/digitalsourcetype/
- Shopify Admin GraphQL, `FileUpdateInput.originalSource` (Schema gelesen 21.12.2026)
