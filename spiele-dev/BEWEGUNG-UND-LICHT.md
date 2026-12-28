# Licht und Bewegung in den Aban-Spielen

Quellen sind die vidIQ-Szenenanalysen der beiden verlinkten Shorts. Die Methoden sind Anregungen. Die Videos belegen weder eine bestimmte Engine noch die erreichbare Bildrate auf einem Telefon.

## Referenzen

- [Rennspiel](https://www.youtube.com/shorts/vNumtlg8q2E), 00:06–00:16. Silhouette, Material, Normalen und wiederverwendete Geometrie machen unterschiedliche Oberflächen lesbar. Bei 00:21–00:42 kommen Schatten, indirektes Licht, Spiegelungen, Gischt und leuchtende Kanten dazu.
- [Schneelandschaft](https://www.youtube.com/shorts/JKOox-kIBGo), 00:07–00:22. Unregelmäßige Textur, Glanz, Kontaktschatten und weiche Beleuchtung geben dem Boden Tiefe. Bei 00:30–00:40 folgen Partikel, Lichtstrahlen, Bewegungsunschärfe und Farbabstimmung.

## Umsetzung für kleine Bildschirme

- Die gemeinsame Datei js/arcade-licht.js zeichnet Streulicht aus einer beim Szenenaufbau verkleinerten Lichttextur. Schnelle Welten richten Funken entlang der Blickachse aus. Blätter und Papier folgen Böen. Feuerwelten zeigen Aufwind. Eine Renderpause darf keinen Sprung im Partikelfeld auslösen.
- In Aether Run reagieren Neigung und Bildwinkel zeitabhängig. Bei einem Sprung zur neuen Szene wird die Kamera direkt gesetzt. In Neon Racer klingt ein Stoß kontinuierlich ab. Rift Rush nähert sich dem Bildausschnitt mit einer exponentiellen Kurve.
- Beim Minigolf zeigt die Größe des Halbschattens den Abstand zum Boden. Die Neigung folgt der Oberfläche. Die Simulation berechnet die Flugbahn weiterhin unabhängig davon.
- In den 20 Minispielen löst der sichtbare Zähler eine kurze Animation aus. Für neue Zähler die Zuordnung in js/minispiele-mix/punktlicht.js prüfen. Nur ein Anstieg zählt. Bei reduzierter Bewegung bleibt die Rückmeldung am Text. In den Wortspielen folgt das Licht dem Buchstaben oder dem Hinweis.
- Zusätzliche Spiegelkameras und bildschirmfüllende Unschärfe vermeiden, solange ihr Nutzen auf dem Zielgerät ungemessen ist. Bei Vergleichen dieselbe Szene, Perspektive und Auflösung verwenden. Bildzeit und Zeichenzahl getrennt messen.
