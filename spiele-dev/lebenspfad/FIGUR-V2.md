# Lebenspfad: Figuren-Studio, Figur Fassung 2, menschlicher Gang (15.12.2026)

Auftrag des Besitzers (15.12., wörtlich): «charakter einstellung finde ich sehr schrecklich, mache alles besser auch charakter auswahl und so», «figuren alle viel detailierter und besser», «haaren zu billig», «cap ist nicht schön also der hut», «animationen bewegungen wie ein mensch sehr echt».

Diese Datei löst den Freeze aus `FIGUR-NEU.md` bewusst ab: die Figur wurde auf Wunsch neu gebaut. `FREEZE-FIGUR.sha256` trägt die neuen Prüfsummen.

## Was neu ist

**Figuren-Studio (`lebenspfad.html`, `css/lebenspfad.css`).** Die alte Karte mit Pfeilen und «Feinschliff» ist weg. Jede Figur hat eine Karte (Portrait, Name, Kurzbeschreibung, «Anpassen», Zufall). «Anpassen» öffnet ein Fenster mit grosser Vorschau zum Drehen und vier Reitern (Figur, Haare, Kleidung, Extras) mit beschrifteten Auswahlen. Gesperrte Extras nennen die Bedingung. Bedienbar mit Tastatur (Pfeile, Tab bleibt im Fenster, Escape schliesst). Dieselbe Karte steht in der Online-Lobby.

**Figur Fassung 2 (`js/lebenspfad/character-art.js`).**
- Haare: Kopfhaar mit Strähnenrillen und Glanzband, Pony aus einzelnen spitz zulaufenden Strähnen, Seitensträhnen, ausgefranste Nackenlinie. Zöpfe sind geflochten, der Pferdeschwanz ist ein Strähnenbündel, Bob und langes Haar sind geschlossene Haarkörper, der Dutt ist spiralig gerillt. Männer tragen eine Tolle.
- Gesicht: grosse Augen mit Irisverlauf, zwei Glanzpunkten, Lidstrich, bei Frauen Wimpern; geformte Brauen; kleine Stupsnase; Wangenröte passend zum Hautton; Ohren mit Innenohr.
- Körper: Hände mit Fingern und Daumen, Sneaker mit Sohle, Zehenkappe, Zunge, Schnürung und Seitenstreifen, Hose mit Umschlag, Rock mit Falten und Saum.
- Oberteile: Stern auf dem T-Shirt, Weste und Jacke mit Revers, Knöpfen und Brusttasche, Jacke und Hoodie mit langen Ärmeln, Latzhose mit Trägern bis zum Rücken, gestrickter Schal mit Fransen, Hoodie mit Kapuze und Kordeln, Punkte rundum.
- Kopfbedeckungen: Basecap neu (hohe Front, sechs Bahnen, Ösen, gebogener Schirm aus einem Stück, Emblem), Hut mit geschwungener Krempe und Band, Wollmütze mit Rippen und Bommel, Krone mit Zacken und Edelsteinen, Blumenkranz mit Blüten und Blättern, Brille und Sonnenbrille mit Bügeln, Kopfhörer, Schleife.
- Technik: vier Materialien (Haut, Stoff, Glanz, Haar), alle Farben als Vertexfarben. Keine Texturen, keine Zufallswerte (gleiche Eingabe ergibt gleiche Geometrie, wichtig für Koop).

**Gelenke und Bewegung.** Neu sind Knie, Knöchel, Ellbogen und ein Drehpunkt für den Oberkörper (`userData.limbs.lk/rk/lf/rf/le/re`, `userData.upper`). `animHuman` in `lebenspfad.html`:
- Ziehen: die Figur läuft mit Schritten von Feld zu Feld statt zu hüpfen. Die Schrittfolge hängt am zurückgelegten Weg, der Fuss rollt über Ferse und Zehen ab, die Körperhöhe ergibt sich aus der Beinstellung (der tiefste Sohlenpunkt steht auf dem Boden), Schultern drehen gegen die Hüfte, Arme sind angewinkelt, leichte Vorlage. Die Drehung in die Laufrichtung ist weich.
- Stehen: Atmen, leichte Gewichtsverlagerung, locker angewinkelte Arme. Die Figur dreht sich nicht mehr dauernd, sie wendet sich ruhig der Kamera zu.
- Emotes nutzen die Ellbogen (Winken aus dem Unterarm, Umarmen mit gebeugten Armen).
- Partner und Kinder laufen mit und schauen in Laufrichtung.
- Zeitsprung (weiter Flug) und Auto bleiben wie bisher. Die Spezial-Figuren (GLB) bleiben unverändert.
- Die Zugdauer ist unverändert (`hopT`), die Bewegung ist rein optisch und fasst keinen Spielzustand an.

## GEMESSEN (15.12., Chromium mit Software-WebGL im Container)

| Prüfung | Ergebnis |
|---|---|
| `studio-qa.cjs` (neu) | 18 Prüfgruppen ok (9 Desktop, 9 Handy 390 px), 0 Seitenfehler |
| `figur-neu-qa.cjs` | 71 von 71 (25 Varianten Desktop und Mobil, vier Alter, Rig, Blinzeln, Gang, Familie, Speichern, Koop-Looks) |
| `layout-qa.cjs` | 5 Ansichten, 7 Stand- und Emote-Fälle ok |
| `lockstep-qa.cjs` | bestanden, 26 Kontrollpunkte (Wiedergabe, kein echtes Netz) |
| `familie-qa.cjs` | bestanden (vier Standfälle, Bodenkontakt) |
| `pause-qa.cjs` | 7 Prüfungen ok |
| `tools/game_smoke.cjs lebenspfad.html` | ohne JS-Fehler |

Zeichenaufrufe je Figur 19 bis 23 (vorher 29 bis 33). Dreiecke Desktop 16 876 bis 25 036 (vorher 11 256 bis 16 232), in der Handy-Stufe 9 580 bis 13 186. Die Budgetgrenze in `figur-neu-qa.cjs` ist darum von 18 000 auf 26 000 Dreiecke angehoben.

Bilder habe ich selbst angesehen: Variantenbögen (Haare vorn und hinten, Oberteile vorn und hinten, alle zehn Extras, Drehung in sechs Schritten), Köpfe gross, Altersbogen, Gangbogen von der Seite und schräg vorn, ein echter Spielzug.

## Nicht gemessen

- Echtes Handy und echte Grafikkarte: Bildrate und Aussehen. Software-WebGL im Container sagt nichts über Handy-Bildraten.
- Der Gang in Bewegung: geprüft sind Einzelbilder und Winkel, kein Video.
- Online mit zwei echten Geräten.
- `solo-qa.cjs` lief hier nicht: sie verlangt einen Server mit CSP-Kopfzeile, der lokale Testserver sendet keine.
- `charakter-qa.cjs` meldet 8 Fehler «Alter 0–3». Auf unverändertem `origin/main` sind es dieselben 8: vorbestehend.

## Werkzeuge

- `figur-bogen.cjs`: Variantenbögen als PNG samt Dreiecken und Zeichenaufrufen.
- `gang-bogen.cjs`: Lauf- und Standposen im echten Spielcode, mit Winkeln und tiefster Sohle je Bild.
- `studio-qa.cjs`: Bedienprüfung des Figuren-Studios.

Alle drei brauchen einen lokalen Server auf das Repo (`BASE` bzw. `LP_BASE`).

## Grenzen und Entscheide

- Nacktansicht der Figuren (Wunsch vom 15.12.) ist nicht gebaut: die Figuren sind kindlich und durchlaufen im Spiel das Kindesalter. Zum Beurteilen von Körper und Haaren dient die Ansicht «Extras: Nichts» mit T-Shirt.
- Männer haben eine Frisur, Frauen fünf. Mehr Männerfrisuren stehen im Auftrag an Codex.
- Brauen ergrauen im Alter mit den Haaren (gleiches Material).
