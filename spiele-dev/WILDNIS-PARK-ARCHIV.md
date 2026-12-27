# Neon Wildnis, Neon-Park und Neon Dungeon: Archiv

**Besitzer am 22.12.2026: «neon wildnis löschen odrr archivueren» und «neon park archivieren».**
Gewählt wurde für beide das Archiv, weil es sich zurücknehmen lässt. Beide Spiele werden nicht
weiterentwickelt, bis der Besitzer sie wieder aufnimmt.

## Was das heisst

- Beide Dateien bleiben im Repo und sind weiter spielbar. Spielstände bleiben im Browser der Spielenden.
- Auf `spiele.html` stehen sie nur noch in einer Textzeile am Ende («Im Archiv, ohne neue Updates»).
  Karten, Titelbild, «Weiterspielen» und die Spielauswahl im Zweier-Raum führen sie nicht mehr.
- Beide Seiten tragen `noindex` und stehen nicht mehr in der `sitemap.xml`.
- `neon-abyss.html`, `neon-colossus.html` und `neon-duo.html` leiten jetzt zu `spiele.html` statt zur Wildnis.

## Was an der Wildnis hing und gelöst ist

Die Wildnis war seit Juli der Eingang für fünf andere Spiele: Neon Jump, Prisma Rallye, Neon Survivor,
Neon Realm und Neon Dungeon leiteten jeden Direktbesuch dorthin. Diese Umleitungen sind weg. Alle fünf
öffnen unter ihrer eigenen Adresse und tragen ihren eigenen Canonical; bis auf Neon Dungeon dürfen sie in den Google-Index.
Alte Links mit `?station=1` funktionieren weiter. Als Station im Rahmen der Wildnis (`iframe`) laufen
die Spiele unverändert; diesen Code nicht entfernen, solange die Wildnis zurückkommen kann.

## Neon Dungeon (seit 23.12.2026)

Der Besitzer schickte ein Bild des Spiels mit «das kann man löschen sieht scheisse aus». Auslegung (nicht bestätigt):
das ganze Spiel, umkehrbar wie die zwei anderen. Karte, Titelbild und Knopf auf `spiele.html`, der Eintrag in `games`
von `js/koop-wechsel.js`, das Muster in `js/arcade-team.js` und die Zeile in `sitemap.xml` sind weg, die Seite trägt
`noindex`. Unter `/neon-dungeon.html` bleibt es spielbar, zu zweit nur noch mit Raumcode.

## Neon Realm (seit 24.12.2026)

Der Besitzer lehnte den Umbau ab: «nein das nicht, das aus webseite weg». Karte auf `spiele.html`, Zeile in
`sitemap.xml` und Eintrag in `data/site-index.json` (Suche) sind weg. `/neon-realm.html` leitet zur Spieleseite
(`_redirects`), ist also nicht mehr spielbar. Datei, Modelle und Titelbild bleiben im Repo. Zurückholen: diesen
Commit rückgängig machen.

## Offene Punkte, falls es weitergeht

| Spiel | Befund vom 22.12.2026 (gemessen) |
| --- | --- |
| Neon Wildnis | Erster Start lädt über 60 MB in 306 Anfragen. Quer liegt das Abzeichen «Solo» auf der Holzzahl, die Anzeigen decken 40 % des Bilds. |
| Neon-Park | Der Startbildschirm lädt über 20 MB. Hinweise nennen am Handy Tasten (E, Q, R). Punkte und Sterne werden am Schluss gezeigt, aber nicht gespeichert. |

Ideen zum Ausbau stehen in [WERT-VORSCHLAEGE-2212.md](WERT-VORSCHLAEGE-2212.md).

## Zurückholen

Den Commit dieses Archivs rückgängig machen (`git log --oneline -- spiele-dev/WILDNIS-PARK-ARCHIV.md`
zeigt ihn). Von Hand sind es diese Stellen: Karte und Titelbild in `spiele.html`, die zwei Einträge in der
Liste `games` von `js/koop-wechsel.js` (danach die Versionsnummer in allen Einbindungen erhöhen),
`noindex` in den zwei Seiten, zwei Zeilen in `sitemap.xml`. Die Umleitungen der fünf Spiele bleiben auch
dann weg.
