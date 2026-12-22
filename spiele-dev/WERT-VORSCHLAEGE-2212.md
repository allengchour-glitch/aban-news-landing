# Jedes Spiel, ein Hebel — Stand 22.12.2026

Auftrag des Besitzers: «schlage mir jedes einzele spiel mit verbesserungen vor, sollte jede 100 fr
wert sein». Dazu «traumhaus in archiv, simulation wird besser aber noch ned fertig».

**Auslegung (meine, nicht bestätigt):** ein Browserspiel ist rund 100 Franken wert, wenn jemand
dafür zahlen würde — als Lizenz oder Vorlage. Der Markt, den die eigene Recherche im Runbook nennt,
liegt bei 20 bis 50 Dollar für eine einfache HTML5-Vorlage. 100 Franken heisst also: deutlich über
dem Durchschnitt — fertig, am Handy spielbar, ohne offensichtlichen Fehler, mit einem Grund
wiederzukommen. Je Spiel steht darum **ein** Hebel, nicht eine Wunschliste.

Jeder Punkt ist als GEMESSEN, BELEGT (aus einem früheren Prüfbericht) oder URTEIL gekennzeichnet.
Ein Urteil ist eine Behauptung, kein Befund.

## Der Befund über allen anderen

**GEMESSEN (22.12., Datumsbindung im Speicher je Spiel und seinen Modulen):** von fünfzehn Spielen
haben nur vier überhaupt eine Tagesbindung — Wortbrücke (11 Fundstellen), Wort des Tages (9),
Neon Survivor (5), Neon Wildnis (1). **Elf Spiele haben keine.** Kein tägliches Rätsel, keine Serie,
kein Grund, morgen wiederzukommen.

Das ist der teuerste Posten im ganzen Katalog. Die beiden Wortspiele haben das Muster schon, und
der Spielentwickler-Bot nennt es selbst als Erfolgsrezept («Tägliche Puzzles dominieren — bester
Repeat-Traffic + Share-Loop»). Eine Tagesaufgabe je Spiel ist dieselbe Mechanik, dreizehnmal: gleicher
Startwert für alle an diesem Tag, Serie im Speicher, Ergebnis als Text zum Teilen.

## Die fünfzehn eigenständigen Spiele

Drei Adressen (`neon-abyss`, `neon-colossus`, `neon-duo`) sind **GEMESSEN** nur Weiterleitungen auf
die Wildnis und zählen nicht als eigenes Spiel.

### Rift Rush · Anime-Kampfspiel, 1 bis 4 Spieler
85 Module, 9,6 MB, 36 Helden, 8 Arenen. **GEMESSEN:** Trainingsmodus, Befehlsliste (`moveList`),
Elo und Rangliste sind schon da — das muss niemand mehr bauen.
**Hebel (URTEIL): drei Einstiegshelden statt 36.** Wer ein Kampfspiel kauft, prüft, ob er nach zwei
Minuten etwas kann. 36 Helden ohne empfohlenen Einstieg wirken wie eine Materialsammlung. Drei
markierte Helden mit je einer Lektion von einer Minute im vorhandenen Training, die übrigen 33
bleiben unberührt. Das ist das wertvollste Einzelspiel im Katalog; der Hebel ist Führung, nicht Inhalt.

### Coast Rush · Rennspiel, bis 8 Spieler
32 kB plus eigene Panoramen, Musik und Streckendaten. **GEMESSEN:** Geisterfahrt, Pokal und Serie
sind vorhanden.
**Hebel (URTEIL): eine gemessene Handy-Bildrate und ein Sparmodus.** Traumhaus hat genau diesen Weg
hinter sich — dort fiel die Bildrate am Telefon auf «gefühlte 10 fps», Ursache waren Zeichenaufrufe,
nicht Bildpunkte. Für ein Rennspiel ist Flüssigkeit der Wert. Erst messen, dann die teuerste Quelle
abschalten. **UNGEMESSEN:** ob Coast Rush am Handy überhaupt ruckelt.

### Traumhaus · Stadt- und Lebenssimulation — ARCHIVIERT
1,67 MB, grösstes Spiel des Hauses. Besitzer am 22.12.: «traumhaus in archiv, simulation wird besser
aber noch ned fertig». Die letzte fertige Runde (Spielstart auf dem eigenen Grundstück statt an einer
Ampel) ist als PR #3445 gemergt, damit die gemessene Arbeit nicht verfällt. Stand und offene Punkte:
`spiele-dev/TRAUMHAUS-ARCHIV.md`.
**Kein Hebel vorgeschlagen** — auf Wunsch geparkt.

### Lebenspfad · Lebens-Brettspiel, online bis 4
561 kB, 654 Kartensätze, Figuren-Studio, Online-Lobby. **GEMESSEN:** ein teilbares Ergebnisbild gibt
es bereits (`toDataURL`, `navigator.share`).
**Hebel (BELEGT, Prüfbericht `parallel-audit/welten.md`): das Menü hält das laufende Spiel nicht an.**
Zeitgesteuerte Ereignisse laufen hinter dem offenen Menü weiter; gesperrt wurde bisher nur die
versteckte Würfeleingabe. Ein Brettspiel, das weiterspielt, während man die Regeln liest, wirkt kaputt
— und genau das sieht ein Käufer in der ersten Minute. Der Bericht sagt selbst, dass eine vollständige
Pause einen eigenen Entwurf für Timer und Online-Lockstep braucht.

### Neon Park · Regie im Freizeitpark
50 kB. **Hebel (BELEGT, `parallel-audit/welten.md`): der Hand-Aktionsknopf hat keine verdrahtete
Aktion.** Ein Knopf, der nichts tut, ist der billigste Weg, Vertrauen zu verlieren. Entweder verdrahten
oder entfernen. Das ist kein Ausbau, das ist eine Reparatur — und sie steht seit der Audit-Runde offen.

### Neon Realm · Open-World-Action-RPG
148 kB, 4 Zonen, Quests, Beute mit Seltenheitsstufen, Skills, Endboss. **GEMESSEN:** kein Online-Modul
eingebunden (`mp.js`/PeerJS fehlen), als einziges der grossen Welt-Spiele.
**Hebel (URTEIL): ein Spielstand-Ende.** Ein RPG mit Endboss braucht einen Abspann, der den Durchlauf
zusammenfasst — Zone, Stufe, Beute, Zeit — und teilbar ist. Ohne Schluss fühlt sich auch ein volles
RPG wie eine Demo an.

### Neon Wildnis · Survival, Sammeln und Bauen
482 kB, das inhaltsreichste Spiel nach Traumhaus; **GEMESSEN:** drei alte Adressen leiten hierher
(`neon-abyss`, `neon-colossus`, `neon-duo`) — der Prüfbericht der Audit-Runde nennt vier, im heutigen
Stand sind es drei.
**GEMESSEN:** eine einzige Datumsstelle — die Tagesbindung ist angefangen, aber nicht ausgebaut.
**Hebel: die Tagesaufgabe zu Ende bauen.** Survival lebt von «heute noch kurz rein»: ein Auftrag des
Tages mit gleichem Startwert für alle, Serie und Teilen-Text. Das Gerüst ist da.

### Tempel der Zwei (`neon-zusammen`) · Rätsel nur zu zweit
84 kB. Vier Siegel, Rätsel, die allein nicht lösbar sind.
**Hebel (URTEIL): ein Einzelspieler-Weg mit Partner-Umschaltung.** Ein Spiel, das zwingend zwei
Menschen braucht, hat keine erste Minute — wer allein hereinkommt, geht wieder. Abwechselnd beide
Figuren steuern, mit Zeitversatz, macht es allein spielbar, ohne den Koop zu entwerten. Das ist der
grösste Wertunterschied im Katalog, weil das Spiel inhaltlich fertig und mechanisch eigenständig ist.

### Neon Jump · Koop-Jump-and-Run
74 kB, 3 Level. **Hebel (BELEGT, `parallel-audit/action.md`): der lokale Koop wurde nie bis zum Ziel
durchgespielt.** Bevor irgendetwas ergänzt wird, gehört ein Durchlauf bis zum Zielportal gespielt und
festgehalten. Ein nicht durchgespieltes Spiel ist nicht verkäuflich, egal wie es aussieht.

### Prisma Rallye (`neon-racer`) · Pol-Wechsel-Rennen
66 kB, 18 Resonanztore, drei Sektoren, Medaillen, Endlos-Training.
**Hebel: Tagesstrecke.** Die Mechanik ist eigen (Pol wechseln statt lenken) und die Struktur für
Medaillen steht schon. Eine Strecke des Tages mit gleichem Startwert und Bestzeitenliste macht aus
einem Durchlauf eine Gewohnheit — der kleinste Aufwand für den grössten Wertsprung in diesem Spiel.

### Neon Survivor · Reaktor-Verteidigung
230 kB, 10 Minuten bis zum Endgegner NEXUS. **GEMESSEN:** fünf Datumsstellen, die stärkste
Tagesbindung ausserhalb der Wortspiele.
**Hebel (BELEGT, `parallel-audit/action.md`): im Online-Spiel ist die Pause für den Gast gesperrt.**
Wer im Koop nicht pausieren kann, spielt nicht zu Ende. Eine gemeinsame Pause, die beide Seiten
anhält, schliesst das.

### Neon Dungeon · Katakomben des Koloss
72 kB, Fackel-Parcours mit Doppelsprung, Koloss-Kammer.
**Hebel (BELEGT, `parallel-audit/action.md`): online gibt es bewusst keine gemeinsame Pause** — der
Knopf sagt das ausdrücklich. Als Notlösung ehrlich, als Produkt ein Mangel. Dieselbe Arbeit wie beim
Survivor; beide zusammen lohnen sich einmal.

### Neon Flug · Aether Run, Online-Koop für zwei
18 kB plus Module. **GEMESSEN:** 96 Prüfbedingungen in der Audit-Runde, das am besten geprüfte Spiel
des Katalogs.
**Hebel (URTEIL): Solo-Bestenliste mit Strecke des Tages.** Das Spiel ist technisch sauber und hat
keinen Grund zur Wiederkehr. Gleicher Hebel wie bei der Rallye, gleiche Mechanik, zwei Spiele.

### Wort des Tages · tägliches Worträtsel
16 kB. **GEMESSEN, und das ist der härteste Einzelbefund dieser Runde: die Lösungsliste hat genau 88
Wörter, eine Liste zusätzlich erlaubter Rateworte gibt es nicht, und das Tageswort wird mit
`dayNo % WORDS.length` gezogen.** Daraus folgt zweierlei: das Rätsel **wiederholt sich alle 88 Tage**,
und der Spieler darf nur diese 88 Wörter überhaupt eintippen — jedes andere echte deutsche
Fünfbuchstabenwort wird abgewiesen. Der Prüfbericht nennt das als offenen Punkt («Kein Vollwörterbuch
ergänzt»).
**Hebel: Rateliste und Lösungsliste trennen.** Ein paar tausend erlaubte Rateworte, einige hundert
Lösungen. Das ist die Grundannahme jedes Spielers, der Wordle kennt — und solange sie nicht stimmt,
ist das Spiel für einen Käufer wertlos, so hübsch es sonst ist.

### Wortbrücke · tägliches Kompositum-Rätsel
13 kB, stärkste Tagesbindung (11 Stellen), eigene Idee (GARTEN_?_TÜR → HAUS).
**Hebel (BELEGT, `parallel-audit/wortspiele.md`): Alternativlösungen werden nicht geprüft.** Bei
Komposita gibt es oft mehr als ein passendes Brückenwort; wird die zweite richtige Antwort abgewiesen,
ist der Spieler weg. Das ist dieselbe Fehlerklasse wie beim Wort des Tages — nur ist sie hier
sprachlich kniffliger und braucht eine Liste je Rätsel.

## Die zwanzig Minispiele

**Ehrlich gesagt: ein einzelnes dieser Spiele wird nie 100 Franken wert sein.** Die Dateien sind 11
bis 21 kB gross, die Spielzeit liegt bei ein bis zwei Minuten — Pong, Memory, Vier gewinnt,
Schere Stein Papier, Maulwurf klopfen, Farben merken, Mathe-Duell, Tauziehen, Reaktions-Duell,
Tipp-Duell, Quiz-Buzzer, Höher oder Tiefer, Farb-Klick, Punkte-Jagd, Ballon-Wettpumpen, Stapel-Turm,
Elfmeterschiessen, Schalt-Rennen, Schlangen-Duell, Drei gewinnt. Wer so etwas einzeln verkauft,
bekommt ein paar Franken.

**Als Bündel ist es etwas anderes.** Zwanzig Zweier-Minispiele mit gemeinsamer Rundenwertung, Online
über denselben Raum, auf einem Gerät oder auf zwei Handys — das ist ein Produkt, und dafür sind 100
Franken plausibel. Der Wert liegt in der Mix Arena, nicht in den Teilen.

**Hebel für das Bündel (URTEIL): eine Partie, die man zu Ende spielt.** Die Arena hat Figurenwahl,
Kategorien, Rundenkarte und Revanche. Was fehlt, ist das, was ein Brettspielabend hat: ein
Turnierbaum über die zwanzig Disziplinen mit einem Sieger am Schluss und einer Urkunde zum Teilen.
Eine Arbeit, zwanzig Spiele aufgewertet.

Je Spiel bleibt nur Feinarbeit, und die ist in der Audit-Runde schon gemacht worden (Bildratenfehler
bei Pong, erreichbare Handyknöpfe, sichere Neustarts, Touch-Maus-Wechsel). **BELEGT offen:** die
Animationen von Elfmeter und Vier gewinnt sind weiterhin bildbasiert statt zeitbasiert, also von der
Bildwiederholrate abhängig; bei Schlangen-Duell ist der Grenzfall «beide betreten gleichzeitig eine
fremde Schwanzzelle» nicht geklärt.

## Reihenfolge, wenn nur Zeit für drei Dinge ist

1. **Wort des Tages: Rateliste trennen.** Einziger gemessener Fehler, der ein fertiges Spiel wertlos
   macht. Kleinste Arbeit, grösster Sprung.
2. **Tagesaufgabe als gemeinsames Muster** für Rallye, Flug, Wildnis, Dungeon, Survivor. Einmal
   gebaut, fünfmal eingesetzt — und behebt den Katalog-Befund «elf Spiele ohne Grund wiederzukommen».
3. **Tempel der Zwei allein spielbar machen.** Ein inhaltlich fertiges Spiel, das heute an der
   Eintrittshürde «zwei Menschen» scheitert.

## Was ich bewusst nicht vorschlage

Vier naheliegende Ideen habe ich geprüft und verworfen, weil es sie schon gibt: Geisterfahrt in
Coast Rush, Trainingsmodus und Befehlsliste in Rift Rush, Elo und Rangliste ebendort, teilbares
Ergebnisbild in Lebenspfad. Das ist die Regel 8 des Traumhaus-Runbooks: erst nach der Sache suchen,
dann behaupten, sie fehle.

## Grenzen dieser Liste

Ich habe **kein Spiel gespielt**, um diese Liste zu schreiben. Sie steht auf dem Inventar, den
Beschreibungen der Seiten, gezielten Messungen am Quelltext und den Prüfberichten früherer Runden.
Die Preisangabe «100 Franken» ist meine Auslegung eines Marktes, in dem wir nichts verkauft haben —
**es gibt keinen gemessenen Verkauf eines Spiels.** Ob ein Käufer das genauso sieht, ist unbekannt.
