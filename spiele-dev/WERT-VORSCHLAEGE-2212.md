# Jedes Spiel: was heute stört, was es wertvoller macht

Stand 22.12.2026, **zweite Fassung**. Auftrag des Besitzers: «schlage mir jedes einzele spiel mit
verbesserungen vor, sollte jede 100 fr wert sein».

**Auslegung (meine, nicht bestätigt):** Jedes Spiel soll einem Käufer 100 Franken wert sein.

**Die erste Fassung vom selben Tag war etwa zur Hälfte falsch.** Sie stützte sich auf Textsuchen und
auf Prüfberichte vom November. Für diese Fassung lief jedes Spiel im Browser, im Handyformat mit
Touch (quer 844 × 390, hoch 390 × 844, Stand `684922d4fa`). Was falsch war, steht am Schluss.

«Stört heute» ist GEMESSEN oder im Code gelesen. «Ausbau» ist mein URTEIL. Jede Ausbau-Idee ist im
Code gegengesucht, damit nichts vorgeschlagen wird, das es schon gibt.

## Preisrahmen

- Einzelne HTML5-Spiele stehen auf CodeCanyon meist für 10 bis 49 Dollar. Das ist ein Suchergebnis,
  die Seite selbst liess sich nicht abrufen.
- Für eine nicht-exklusive Portal-Lizenz nennen Vermittler 300 bis 800 Dollar, ebenfalls nur aus
  Suchergebnissen.
- CrazyGames erlaubt höchstens 50 MB bis zum Spielstart und 20 MB für die Handy-Startseite
  ([Vorgabe](https://docs.crazygames.com/requirements/technical/), gelesen am 22.12.).
- Wir haben noch kein Spiel verkauft. Ob jemand 100 Franken zahlt, ist offen.

Am nächsten dran sind nach meinem Urteil Coast Rush, Rift Rush und Lebenspfad.

## Vier Bedienfehler: gefunden am 22.12., behoben mit PR #3547

Jeder war mit einem echten Tipp ausgelöst, lokal und auf abannews.com. Bis der PR auf der Webseite ist, sind
sie dort noch zu sehen. Als fünfter kam der Online-Knopf im Maulwurf dazu.

| Spiel | Was passiert | Ursache |
|---|---|---|
| Rift Rush (quer) | Tipp auf «Legenden» führt weg auf die Spieleseite | `js/arcade.js` legt «‹ Spiele» und «Profil» über die Heldenauswahl |
| Neon Jump (quer) | Tipp auf die Schrift «SPRUNG» setzt zum Checkpoint zurück | `#retryBtn` in `css/parcours.css` liegt auf der Sprungzone |
| Neon Realm (quer) | Die untere Hälfte des Blitz-Angriffs schaltet den Ton oder öffnet das Menü | `#muteBtn` und `#menuBtn` liegen über `#tBolt` |
| Memory, Drei gewinnt (hoch) | Tipp auf den Rand eines Felds öffnet die Online-Seite, die Partie ist weg | `js/minispiele-mix/duo.js` Zeile 9, fester Knopf am rechten Rand |

Drei gewinnt ist nur lokal getippt, Memory auch live. Derselbe Online-Knopf verdeckt im Quiz-Buzzer
einen Teil der Frage und im Maulwurf den Punktestand von Spieler 2.

## Die Spiele

### Wort des Tages
- **Da ist:** ein Rätsel pro Tag, Serie, Statistik, Teilen.
- **Stört heute:** Das Spiel kennt 88 Wörter. Von zwölf Alltagswörtern wies es sieben ab: Traum,
  Kraft, Abend, Zweig, Braut, Leben, Papst. Nach 88 Tagen beginnt die Liste von vorn. Das DWDS führt
  3 762 Stichwörter mit fünf Buchstaben ohne Umlaut.
- **Ausbau:** Rateliste und Lösungsliste trennen. Einige tausend erlaubte Wörter, mindestens 730
  Lösungen (zwei Jahre ohne Wiederholung), verpasste Tage nachholen. Die Wortliste braucht eine
  Lizenz, die das erlaubt.

### Wortbrücke
- **Da ist:** ein Rätsel pro Tag, Hinweise, Serie, Teilen.
- **Stört heute:** 33 Rätsel, dann beginnt es von vorn. Bei 13 davon gibt es eine zweite Lösung mit
  gleich vielen Buchstaben, und beide Wörter stehen im DWDS. Das Spiel sagt dann «Nicht ganz».
  Beispiel vom 22.12.: Abend + Mahl + Zeit statt Abend + Brot + Zeit.
- **Ausbau:** alle gültigen Lösungen annehmen. 365 Rätsel, jedes vorher gegen ein Wörterbuch geprüft.

### Rift Rush
- **Da ist:** 36 Helden, 8 Arenen, Training, Befehlsliste, Rangliste, online.
- **Stört heute:** Die Arena füllt quer 52 % des Bilds, hoch 26 %. Im ersten
  Kampf erscheint kein Hilfetext.
- **Ausbau:** Arena über die ganze Höhe, 693 × 390 statt 552 × 311 Pixel. Die Figuren werden damit
  ein Viertel grösser, die Knöpfe liegen darüber. Dazu drei Übungskämpfe von je einer Minute.

### Coast Rush (seit 24.12. in Prisma Rallye aufgegangen)
- **Da ist:** 6 Strecken, Pokal, Karriere, Geist der eigenen Bestfahrt, Crashtest, online bis 8.
- **Stört heute:** Kein Bedienfehler gefunden. Gegeneinander fahren geht nur, wenn alle gleichzeitig
  da sind. Codex hat dazu eine Verbindungskorrektur offen (PR #3443).
- **Ausbau:** Die eigene Bestfahrt als Link verschicken. Der Freund fährt gegen den Geist, wann er
  will. Dazu ein Rennen des Tages.

### Lebenspfad
- **Da ist:** acht Kapitel, Figuren-Studio, online bis 4, Spielstand, Wechsel auf ein zweites Gerät.
- **Stört heute:** Das Kurzspiel «Schnelles Leben» (rund zehn Minuten) steht am Handy unter dem
  Startknopf und ausserhalb des Bilds. Zu sehen ist nur die lange Partie.
- **Ausbau:** Kurzspiel neben den Startknopf. Dazu eine Geschenk-Ausgabe mit eigenen Ereigniskarten
  für Geburtstag, Klasse oder Verein, verschickt als Link.

### Neon Wildnis
**Am 22.12.2026 archiviert:** [WILDNIS-PARK-ARCHIV.md](WILDNIS-PARK-ARCHIV.md).
- **Da ist:** Sammeln, Bauen, Questbrett, Heldenwahl, täglicher Bonus von drei Kristallen.
- **Stört heute:** Beim ersten Start lädt das Spiel über 60 MB in 306 Anfragen (Grenze bei
  CrazyGames: 50 MB). Quer liegt das Abzeichen «Solo» auf der Holzzahl, und die Anzeigen decken 40 %
  des Bilds.
- **Ausbau:** unter 20 MB bis zum ersten Schritt, der Rest lädt im Spiel nach. Danach ein Auftrag des
  Tages.

### Neon Realm
- **Da ist:** vier Zonen, Quests, Beute mit Seltenheitsstufen, Endboss, Siegbild.
- **Stört heute:** Der Startknopf liegt quer und hoch ausserhalb des Bilds. Die
  Startseite erklärt am Handy Tasten wie WASD und SHIFT.
- **Ausbau:** Handy-Bedienung aufräumen. Nach dem Sieg ein zweiter Durchgang mit stärkeren Gegnern
  und neuer Beute.

### Neon Flug
- **Da ist:** drei Kapitel, Medaillen, Bestwerte, online zu zweit, allein mit Autopilot.
- **Stört heute:** Alle drei Kapitel dauern laut Code zusammen 4:45 Minuten. Flug-XP gibt es nur im Koop. Sechs
  von zwölf Texten im Flug sind kleiner als 11 Pixel.
- **Ausbau:** Strecke des Tages mit Bestwert zum Teilen, XP auch allein, drei weitere Kapitel.

### Neon Survivor
- **Da ist:** Tages-Challenge, Werkstatt mit dauerhaften Verbesserungen, Online-Koop.
- **Stört heute:** Das Anzeigefeld links deckt quer 31 % des Bilds. Im Koop kann nur der Gastgeber
  pausieren.
- **Ausbau:** Anzeige auf eine schmale Zeile kürzen, gemeinsame Pause für beide.

### Neon Dungeon
- **Da ist:** drei Ebenen mit eigenem Boss, Bestzeit, Koop.
- **Stört heute:** Die Plattformen stehen fest, jeder Durchlauf ist gleich. Online läuft die Welt in
  der Pause weiter.
- **Ausbau:** Parcours des Tages aus denselben Bausteinen, für alle gleich, mit Bestzeit.

### Neon Jump
- **Da ist:** drei Level, Münzen, Lichtschienen, Koop zu zweit an einer Tastatur.
- **Stört heute:** Nach drei Leveln ist Schluss.
- **Ausbau:** zwölf Level. Danach ein Baukasten: eigenes Level bauen und als Link verschicken.

### Prisma Rallye
- **Da ist:** 18 Tore, drei Sektoren, Medaillen, Endlosmodus, Teilen.
- **Stört heute:** Ohne eine einzige Eingabe fährt das Auto 2 800 m bis ans Ende, und das Spiel meldet
  «Neuer Rekord» (zwei von zwei Läufen, 0 von 18 Toren).
- **Ausbau:** Rekord nur bei Zieleinlauf. Dann eine Strecke des Tages mit dem Geist der eigenen
  Bestfahrt.

### Tempel der Zwei
- **Da ist:** vier Räume, allein mit Figurenwechsel oder online zu zweit, Bestwert.
- **Stört heute:** Quer sind 17 von 22 Texten kleiner als 11 Pixel. Nach vier Räumen ist Schluss.
- **Ausbau:** Schrift ab 12 Pixel und ein zweites Kapitel mit vier neuen Räumen.

### Neon Park
**Am 22.12.2026 archiviert:** [WILDNIS-PARK-ARCHIV.md](WILDNIS-PARK-ARCHIV.md).
- **Da ist:** vier Bahnen mit Regiepult, Lichtshow, Mitfahrt auf der Achterbahn.
- **Stört heute:** Schon der Startbildschirm lädt über 20 MB. Am Handy nennen die Hinweise Tasten (E, Q,
  R). Punkte und Sterne erscheinen am Schluss, werden aber nicht gespeichert.
- **Ausbau:** Ladegewicht unter 8 MB und Bestwert je Bahn. Nach der Eröffnung den Park weiterführen:
  Besucher, Einnahmen, neue Bahnen.

### Mix Arena mit den zwanzig Minispielen
- **Da ist:** Runden mit 3, 5 oder 7 Disziplinen, Gesamtsieger, online.
- **Stört heute:** Keins der zwanzig Spiele hat einen Computergegner. Wer allein kommt, hat niemanden,
  gegen den er spielen kann.
- **Ausbau:** Computergegner für alle zwanzig. Einzeln wird keins davon 100 Franken wert sein, das
  Paket schon eher.

### Traumhaus
Archiviert, darum kein Vorschlag: [TRAUMHAUS-ARCHIV.md](TRAUMHAUS-ARCHIV.md).

`neon-abyss`, `neon-colossus` und `neon-duo` sind nur Weiterleitungen (seit 22.12. auf `spiele.html`).

## Was mehrere Spiele betrifft

- **Startknopf:** Quer liegt er bei acht von zwölf grossen Spielen unter dem Bildrand: Realm, Jump, Rallye,
  Flug, Dungeon, Survivor, Tempel (allein), Lebenspfad.
- **Adresse:** Jump, Rallye, Survivor, Realm und Dungeon leiteten beim direkten Öffnen in die Wildnis
  weiter. Mit dem Archiv der Wildnis am 22.12. behoben: jedes Spiel hat seine eigene Seite.
- **Täglich neu:** Zehn Spiele haben nichts, was sich täglich ändert: Coast Rush, Rift Rush,
  Lebenspfad, Flug, Park, Realm, Tempel, Jump, Rallye, Dungeon. Vorlage ist die Tages-Challenge von
  Neon Survivor: gleicher Startwert für alle, Ergebnis zum Teilen.

## Reihenfolge

1. ~~Die vier Bedienfehler.~~ Behoben mit PR #3547.
2. Wort des Tages und Wortbrücke. Dort sagt das Spiel zu richtigen Antworten «falsch».
3. Computergegner für die Minispiele. Eine Arbeit, zwanzig Spiele.

`js/arcade.js` und `js/minispiele-mix/duo.js` hat Codex am 21. und 22.12. geändert (#3510, #3520,
#3540). Vor einem Eingriff frisch lesen, wer dort arbeitet.

## In der ersten Fassung falsch

- Tempel der Zwei sei allein nicht spielbar. Es gibt «Solo mit Figurenwechsel».
- Lebenspfad laufe hinter dem Menü weiter. `pause-qa.cjs` am 22.12. gefahren: Menü, Quiz und
  Lebensbuch halten an.
- Der Aktionsknopf im Neon Park tue nichts. Er startet die Probefahrt.
- Neon Realm habe keinen Schluss. Es gibt ein Siegbild.
- Coast Rush brauche einen Sparmodus. Grafikstufen und automatische Anpassung sind da.
- Neon Wildnis habe eine angefangene Tagesaufgabe. Es ist nur der tägliche Bonus.
- Nur vier Spiele hätten einen Tagesbezug. Es sind fünf, mit Traumhaus.
- Die Mix Arena brauche einen Turniersieger. Einen Gesamtsieger gibt es schon.

## Grenzen

- Kein echtes Handy und kein Mensch als Testspieler. Die Bildrate ist nicht gemessen.
- Ladegewicht ist unkomprimiert gezählt. Drei Modelldateien der Wildnis kamen live ohne Kompression.
- Die Wortbrücke-Zahl hängt am DWDS: Manche Zweitlösung ist selten («Sternwind»), andere sind
  alltäglich («Traumwelt», «Wintergarten», «Sonnenstich»).
- Die Rechte an Modellen, Bildern und Musik sind nicht je Spiel geprüft. Vor einem Verkauf braucht
  jedes Spiel diese Liste.
