# Lebenspfad: Gesten und Effekte der Figuren, Details an den Feldern (16.12.2026)

Auftrag des Besitzers (16.12., wörtlich): «mehr effekte und animationen bei figuren,
mehr detail vei feldern».

Auslegung (meine, nicht bestätigt): die Figuren sollen öfter und deutlicher reagieren
(eigene Gesten, Mimik, sichtbare Effekte um die Figur), und jedes Feld soll auch aus
der Nähe etwas zu zeigen haben (Rand, Umgebung, ein Zeichen für den Feldtyp).

Alles hier ist rein optisch: Spielzustand `G`, Zufall (`srand`) und Zugdauer bleiben
unberührt, der Koop-Gleichlauf rechnet nicht damit. Zufall für die Optik kommt aus
`Math.random` oder aus einem festen Hash.

## 1. Figuren

### Elf neue Gesten (`updEmotes`)

| Geste | Auslöser | Was man sieht |
|---|---|---|
| `denken` | Karte offen, die Figur am Zug überlegt alle 4 bis 7 s | Hand ans Kinn, Kopf schief, Zeichen 💭 |
| `staunen` | Landung auf Quiz-, Tausch-, Rennen- oder Glücksradfeld | kleiner Sprung, Arme auseinander, grosse Augen, offener Mund, ❗ |
| `stolz` | Landung auf einem Meilenstein | Hände in die Hüften, Brust raus, Nicken, ✨ |
| `pirouette` | grosser Gewinn (Summe der Werte ab 6) | Sprung mit ganzer Drehung, Arme hoch, Funken, Staubring bei der Landung |
| `klatschen` | die anderen, wenn jemand viel gewinnt (ab 5) oder Geburtstag hat | der Gefeierten zugewandt, Hände treffen sich vor der Brust, 👏 |
| `faust` | kleiner Gewinn (1 bis 2) | Faust hoch, kleiner Hüpfer |
| `seufzen` | kleiner Verlust (1 bis 2) | Schultern sinken, Kopfschütteln, 💨 |
| `strecken`, `uhr`, `umschauen` | Leerlauf der Wartenden, alle 8 bis 18 s | recken und gähnen, Blick aufs Handgelenk, Hand an die Schläfe und Ausschau |
| `huepfer` | Leerlauf im Kindesalter | ungeduldiges Hüpfen mit ausgebreiteten Armen |

Jede Geste hat eine weiche Ein- und Ausblendung (`lpSm`) und endet über
`lpEmoteReset`: Arme, Ellbogen, Mimik, Kopf und Neigung stehen danach wieder auf null.
Wird eine laufende Geste ersetzt, räumt `emote()` zuerst auf.

### Mimik und Körper

- Augen: `eyeMood` weitet oder schliesst die Augen (Staunen 1,38, Gähnen 0,2).
- Mund: `mouthX`, `mouthY` formen Lächeln, «O» und Gähnen.
- Kopf: `headNod`, `headTilt`, `headYaw`; wer wartet, schaut der ziehenden Figur nach
  (bis 20 Einheiten Abstand, Drehung begrenzt).
- Oberkörper: `upLean`, `upTwist`.
- Beim Gehen wirbelt jeder Schritt ein Staubwölkchen auf (im Winter weiss).

### Effekte um die Figur

- Werte-Wirbel (`lpStatFxAt`): bei einem Gewinn kreisen Symbole (💰 💗 💡 🎉) mit
  Funken um die Figur nach oben, bei einem Verlust fallen 💸 💔 🌀 👋 von ihr ab.
- Funkenspirale am Geburtstag (`lpAura`), dazu klatschen die anderen (`lpApplaud`).
- Zeichen über dem Kopf (`lpHeadIcon`).
- Mit «Bewegung aus» (`OPT.motion`) entstehen weder Leerlauf-Gesten noch diese Teilchen.

### Fehler, den erst das Bild zeigte

Die Armrichtung war in der ersten Fassung spiegelverkehrt: `la` sitzt bei x = -0,27,
positives `rotation.z` führt den linken Arm nach innen, nicht nach aussen. Die
Messung (Geste startet, Werte ändern sich, alles stellt sich zurück) war dabei grün;
erst die Nahaufnahme zeigte Hände am Hals statt ausgebreiteter Arme.

## 2. Felder

Neues Modul `js/lebenspfad/field-detail.js` (`LPFieldDetail`), in 48er-Kacheln
zusammengefasst, zwei Materialien:

- Pflasterring um jeden Sockel (Steine mit Farbstreuung, jeder sechste in der
  Feldfarbe, dunkle Fuge), Kiesel und Grasbüschel am Fuss, im Winterkapitel Schneehaufen.
- Ein «Wahrzeichen» je Feldtyp neben dem Feld, auf der dem Betrachter abgewandten
  Seite: Münzstapel mit Sack (Gewinn), Warnschild (Verlust), Herz am Stab mit
  Blumentopf (Glück), Bücherstapel mit Stift und Apfel (Wissen), Geschenk mit Ballonen
  (Freunde), Fragezeichen-Block (Quiz), Wegweiser mit Pfeilen (Tausch), Zielflagge
  mit Kegel (Wettrennen), Glücksrad, Pokal auf Sockel (Meilenstein); für 62 % der Ereignisfelder Laterne, Kartenständer oder
  Blumenkasten.
- Deckel: abgestufte Flanke mit heller Fase (`lpDiscGeo`), dazu 60 Randstriche und
  ein innerer Punktkreis im Muster.
- Das Wahrzeichen am Feld der aktiven Figur glitzert, solange gewürfelt werden kann.

Platzregeln: fester Hash je Feld, 24 Winkel, Abstand zum Laufweg mindestens 2,25
(Wagen brauchen die halbe Diagonale), nicht in Bauten, Becken, Kulissen, Start, Ziel,
Fahnen, Wegweisern der Gabelungen und Kapitel-Bauten; die Bodendetails
(`ground-detail.js`) halten ihrerseits 0,7 Abstand zu den Wahrzeichen. Steht eine
Figur auf einem Feld, ist dessen Wahrzeichen ein fester Körper im Abstands-Löser
(`lpSeparate`), niemand steht darin.

## 3. Gemessen (Container, Software-WebGL)

| Prüfung | Ergebnis |
|---|---|
| `abstand-qa.cjs` (erweitert: Wahrzeichen, Gesten, Effekte) | 30 Prüfungen ok, 0 Fehler; in 2 183 Bildern echter Züge mit vier Spielenden kleinster Abstand 0,02 (keine Berührung) |
| Wahrzeichen | 154 in 13 Arten an 175 Feldern, 1 Feld ohne freien Platz ausgelassen, 5 462 Pflastersteine |
| Abstand Wahrzeichen zum Laufweg (Rand zu Wegmitte) | mindestens 1,54 |
| Abstand Wahrzeichen zum nächsten Deckelrand, untereinander | 0,54 und 0,46 |
| Elf Gesten | starten, bewegen die Figur, stellen sie zurück |
| Werte-Wirbel, Funkenspirale | 13 und 26 Teilchen, nach 3,5 s wieder 0 |
| Regression | `solo-qa`, `lockstep-qa` 26 Kontrollpunkte, `layout-qa` 5 Ansichten und 7 Fälle, `studio-qa` 18, `lobby-qa` 42, `pause-qa`, `familie-qa`, `figur-neu-qa` 71 von 71: alle grün |
| Dreiecke im Bild (Startansicht, 1280 × 800) | 39 296 bis 39 567 vorher, 43 023 bis 43 305 nachher |
| Zeichenaufrufe | 113 bis 120 vorher, 119 bis 126 nachher |
| Bildrate | 14,7 bis 18,2 vorher, 15,0 bis 17,2 nachher (im Rauschen gleich) |
| Handy-Stufe (390 px, emuliert) | 105 Zeichenaufrufe, 30 817 Dreiecke im Bild, kein seitliches Scrollen, 0 Seitenfehler; Pflaster 3 532 Steine, keine Grasbüschel |

Fund des Tests (erster Lauf rot, 29 von 30): an einem Glücksrad-Feld lagen Kiesel der
Bodendetails im Standraum des Wahrzeichens (Abstand 0,35 war zu knapp für grosse
Kiesel). Jetzt 0,7, zweiter Lauf grün. Eine eigene Gegenprobe von Hand gab es darüber
hinaus nicht.

Bilder angesehen: Nahaufnahmen aller elf Gesten (eigene Kamera), Felder an drei
Stellen der Karte, Werte-Wirbel, Funkenspirale und Applaus im Spielbild, Handy-Ansicht
an zwei Stellen. Die Symbole wirken im Bild blass und klein; ob sie am echten Handy
auffallen, ist offen.

## 4. Ungemessen

- Echtes Handy: Bildrate, Aussehen, Lesbarkeit der kleinen Symbole.
- Online mit zwei echten Geräten (Gesten und Effekte entstehen je Gerät, die
  Leerlauf-Gesten sind auf jedem Gerät andere).
- Figuren ohne Gelenke (ältere Modelle): der Code prüft überall auf `limbs`, ein
  eigener Lauf damit fehlt.
- Die Gesten als Bewegung: geprüft sind angehaltene Einzelbilder und Winkel.
- Aussehen der Symbole auf Geräten ohne Farb-Emoji.

## 5. Werkzeuge

- `abstand-qa.cjs`: Teil 2c (Wahrzeichen) und Teil 5 (Gesten, Effekte) sind neu.
- Test-Haken (nur lesen oder rein optisch): `__lp.emote(i,k,hold)`, `__lp.emoteEnd(i)`,
  `__lp.face(i)`, `__lp.particles(detail)`, `__lp.statFx(i,text)`, `__lp.applaud(i)`,
  `__lp.aura(i)`; `__lp.bodies()` nennt feste Körper mit `fest: true`.
- Server für alle Läufe: `PORT=8150 node spiele-dev/neon-flug/server.cjs`.
