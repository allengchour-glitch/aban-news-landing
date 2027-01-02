# Bot für das Aufbauspiel in BlueStacks

Von Grund auf gebaut. Er sieht den Emulator über ADB, erkennt Dinge im Bild
und tippt. Kein Eingriff ins Spiel, keine veränderten Dateien — nur schauen
und tippen, wie ein Mensch mit sehr viel Geduld.

> Automatisierung verstösst bei vielen Handyspielen gegen die Nutzungsbedingungen.
> Das ist deine Entscheidung; hier steht sie nur einmal.

## Was schon ohne eine einzige Vorlage geht

Zwei Dinge erkennt der Bot **an der Farbe und der Form**, nicht an einem
gespeicherten Bildausschnitt. Das überlebt jedes Spiel-Update, das nur
Knöpfe verschiebt, und es ist an deinen echten Bildern gemessen:

| Erkennung | gemessen an | Ergebnis |
|---|---|---|
| Rote Abzeichen | Post-Seite **mit** Punkten | 3 gefunden — Allianz, System, Bericht |
| Rote Abzeichen | dieselbe Seite **ohne** Punkte | 0 — kein Fehlalarm |
| Rote Abzeichen | Tasche | 1 (roter Reiter-Punkt) |
| Grüner Knopf | Tagesquests | 1 — genau „Abholen" |
| Grüner Knopf | Allianz, Post, Tasche | 0 — kein Fehlalarm |
| Kartenmarken | Weltkarte | 16 blaue; auf der zweiten Karte 5 von 5 echten |

Der grüne Fall ist der nützlichste: „Abholen" ist **genau gleich gross und
gleich geformt** wie die blauen „Los"-Knöpfe (125×44 gegen 126×45 Pixel,
beide zu 95 % gefüllt). Nur die Farbe trennt sie. Grün heisst in diesem Spiel
verlässlich: hier liegt etwas umsonst.

## Was gemessen *nicht* funktioniert hat

Zwei Dinge habe ich bewusst **nicht** eingebaut, weil die Messung nicht gestimmt hat:

* **Weisse Kartenmarken.** Die Erkennung findet 7 bis 17 „Marken" auf Bildschirmen
  ohne jede Karte — weisse Schrift und Symbole sind überall. Nur mit einer
  Bedingung (`wenn`) brauchbar, die sicherstellt, dass man auf der Karte ist.
* **Grüne Ausbau-Pfeile über Gebäuden.** Die Zählung findet 18 grüne Flecken,
  im Bild sind rund 10 bis 12 Pfeile. Die Zahlen passen nicht zusammen, also
  ist das kein Messgerät, auf das man eine Regel stellt. Die Regel dafür
  arbeitet mit einer Vorlage und ist bis dahin ausgeschaltet.

Auf der **Hauptansicht** findet die Abzeichen-Erkennung 10 rote Punkte. Deshalb
hat die Post-Regel eine Bereichsgrenze: ohne sie würde sie auf dem Hauptbild
wahllos tippen.

## Die drei Schutzmechanismen

1. **`wenn`** — eine Bedingung, die im Bild erfüllt sein muss, sonst wird die
   Regel übersprungen. Der wichtigste Schutz überhaupt: ohne ihn tippt eine
   Regel auch auf einem Bildschirm, für den sie nie gedacht war.
2. **`bereich`** — in Anteilen 0..1, nie in Pixeln.
3. **Rückweg** — bricht eine Folge mittendrin ab, drückt der Bot mehrfach
   zurück. Ohne das bliebe er in einem Untermenü stehen, und alle folgenden
   Regeln liefen gegen den falschen Bildschirm.

## Mehrschrittige Abläufe

`typ: "folge"` macht mehrere Schritte nacheinander. Eingebaut, aber bis zu den
Vorlagen ausgeschaltet, ist die **Allianz-Hilfe** — sie erledigt die Tagesquest
„Hilf Verbündeten 20-mal" von allein:

```
Allianz antippen → Allianz-Hilfe antippen → grünen Knopf drücken → zurück
```

Der dritte Schritt trägt `darf_fehlen`, weil es nicht immer etwas zu helfen
gibt. Zum Einschalten fehlen nur zwei Vorlagen:

```
python3 aufnehmen.py
python3 ausschneiden.py bilder/bild_000.png --name allianz_knopf
python3 ausschneiden.py bilder/bild_001.png --name allianz_hilfe
```

Dann in `einstellungen.json` bei „Allianz-Hilfe geben" `"aktiv": true` setzen.

## Einrichten

**1. BlueStacks**

* Einstellungen → **Erweitert** → „Agent- & ADB-Zugriff" **einschalten**, speichern, neu starten.
* Einstellungen → **Display** → **Porträt** (dein Spiel ist hochkant), feste Auflösung, 240 DPI, Skalierung 100 %.
* Beide Schalter für **Eingabe-Debugging ausgeschaltet lassen** — die malen Punkte in genau das Bild, das der Bot auswertet.
* Die Auflösung danach **nicht mehr ändern**. Vorlagen gelten für eine Auflösung.
* ADB wieder ausschalten, wenn der Bot nicht läuft.

**2. Pakete**

```
pip install -r anforderungen.txt
```
Dazu die Android-Platform-Tools (`adb`) im Pfad.

**3. Selbsttest** — läuft ohne Emulator:

```
python3 test_sicht.py        # 35 Prüfungen, jede mit Gegenprobe
```

## Regeln prüfen, bevor der Emulator läuft

```
python3 bot.py --bild bilder/bild_000.png
python3 bot.py --bild bilder/*.png        # mehrere auf einmal
```

Das lässt alle Regeln gegen gespeicherte Bilder laufen, ohne ADB und ohne zu
tippen, und sagt für jede Regel: **▶** würde tippen (mit Koordinaten), **–**
nichts gefunden, **?** Regel unbrauchbar. Damit prüfst du eine neue Regel an
einem Bildschirmfoto, bevor sie je etwas anfasst.

**Das hat sich beim ersten Lauf bezahlt gemacht.** Die Post-Regel hätte auf
der Allianz-Seite bei (448|575) und auf der Hauptansicht bei (477|641)
getippt — das sind die roten Punkte an „Allianz-Forschung" und am
Allianz-Knopf, nicht Post-Nachrichten. Ein Bereich allein reicht nicht, wenn
andere Bildschirme an derselben Stelle rote Punkte tragen. Die Regel ist
deshalb jetzt aus und wartet auf eine Bedingung (`post_erkennen.png`).

Nach der Korrektur, gegen alle sieben Bildschirmfotos: **genau eine Regel
tippt, auf genau einem Bildschirm** — der grüne „Abholen"-Knopf auf der
Quest-Seite. Auf den anderen sechs tut der Bot nichts.

## Benutzen

```
python3 bot.py --minuten 10          # PROBELAUF: erkennt und meldet, tippt NICHTS
python3 bot.py --scharf --minuten 30 # tippt wirklich
```

Immer erst den Probelauf. Er zeigt dir, was der Bot sieht, bevor er etwas anfasst.

**Anhalten:** Strg+C — oder eine leere Datei namens `STOPP` neben `bot.py`
legen. Das wirkt auch, wenn das Fenster nicht im Vordergrund ist.

## Eine neue Sache beibringen

Regeln stehen in `einstellungen.json`, nicht im Code.

```
python3 aufnehmen.py                                   # Bild vom Emulator
python3 ausschneiden.py bilder/bild_000.png --name abholen
```

Ohne Maus — z. B. wenn du das Bild nur auf dem Handy anschaust:

```
python3 ausschneiden.py bilder/bild_000.png --name x --raster
```

Das legt ein beschriftetes Gitter über das Bild und speichert es daneben. Du
liest die vier Zahlen ab und rufst dann mit `--kasten LINKS OBEN BREIT HOCH`
auf. An einem echten Spielbild durchgespielt: Gitter → `--kasten 318 376 125 44`
→ Vorlage geschnitten, Struktur 40,0, Gegenprobe findet sie bei (380|398) mit
Güte 1,000, also genau auf dem „Abholen"-Knopf.

`ausschneiden.py` prüft die Vorlage sofort und sagt dir, wenn sie zu
einfarbig ist, um je wiedergefunden zu werden. Dann in `einstellungen.json`:

```json
{ "name": "Abholen", "aktiv": true, "typ": "vorlage",
  "datei": "abholen.png", "schwelle": 0.88,
  "bereich": [0.6, 0.3, 1.0, 0.9], "hoechstens_alle_s": 15 }
```

> ⚠️ **Vorlagen nur aus `aufnehmen.py`-Bildern schneiden**, nie aus einem
> Bildschirmfoto des BlueStacks-Fensters. Im Fensterfoto stecken Seitenleiste,
> Rahmen und ein anderer Massstab mit drin — so eine Vorlage wird im Spiel nie
> gefunden.

`bereich` ist in **Anteilen 0..1** (links, oben, rechts, unten), nie in Pixeln,
damit eine Regel eine Auflösungsänderung überlebt.

## Drei Fallen, die hier schon abgefangen sind

1. **Einfarbige Vorlage.** Ein glatter Ausschnitt erreicht beim Vergleich fast
   überall Werte nahe 1,0 — der Bot würde an beliebiger Stelle tippen. `sicht.py`
   misst darum die Struktur jeder Vorlage und lehnt zu glatte ab.
2. **Feste Pixelgrössen.** Die erste Fassung suchte Abzeichen mit festen
   Flächen in Pixeln. Bei doppelter Auflösung ist dasselbe Abzeichen viermal so
   gross — der Bot hätte auf einem grösseren Emulator *nichts* gefunden und das
   als „nichts zu tun" gemeldet. Jetzt sind es Anteile; eine Prüfung hält das fest.
3. **`adb shell screencap`.** Dieser Kanal macht aus jedem `0x0A` ein `0x0D 0x0A`
   und zerstört das PNG. Es muss `adb exec-out screencap -p` sein.

## Dateien

| Datei | Zweck |
|---|---|
| `adb.py` | Verbindung, Bild holen, tippen, wischen |
| `sicht.py` | Vorlagensuche, rote Abzeichen, farbige Knöpfe, Kartenmarken |
| `bot.py` | Regelschleife, Bedingungen, Folgen, Probe- und Scharfbetrieb |
| `aufnehmen.py` | Bilder vom Emulator |
| `ausschneiden.py` | Vorlage schneiden und sofort prüfen |
| `test_sicht.py` | Selbsttest, 35 Prüfungen |
| `einstellungen.json` | die Regeln |

`bilder/` und `vorlagen/` bleiben auf deinem Rechner (siehe `.gitignore`) —
sie zeigen deinen Spielstand. Dieser Ordner ist ausserdem vom Bau der
Webseite ausgenommen, damit nichts davon auf abannews.com landet.
