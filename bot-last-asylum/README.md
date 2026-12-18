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

Der grüne Fall ist der nützlichste: „Abholen" ist **genau gleich gross und
gleich geformt** wie die blauen „Los"-Knöpfe (125×44 gegen 126×45 Pixel,
beide zu 95 % gefüllt). Nur die Farbe trennt sie. Grün heisst in diesem Spiel
verlässlich: hier liegt etwas umsonst.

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
python3 test_sicht.py        # 20 Prüfungen, jede mit Gegenprobe
```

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
| `sicht.py` | Vorlagensuche, rote Abzeichen, farbige Knöpfe |
| `bot.py` | Regelschleife, Probe- und Scharfbetrieb |
| `aufnehmen.py` | Bilder vom Emulator |
| `ausschneiden.py` | Vorlage schneiden und sofort prüfen |
| `test_sicht.py` | Selbsttest, 20 Prüfungen |
| `einstellungen.json` | die Regeln |

`bilder/` und `vorlagen/` bleiben auf deinem Rechner (siehe `.gitignore`) —
sie zeigen deinen Spielstand. Dieser Ordner ist ausserdem vom Bau der
Webseite ausgenommen, damit nichts davon auf abannews.com landet.
