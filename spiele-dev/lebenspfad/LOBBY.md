# Lebenspfad: Online-Lobby nach dem Vorbild von Rift Rush (15.12.2026)

Auftrag des Besitzers (15.12., wörtlich): «lerne aus liftrush und anderen spiele für multplayer und alles».

## Was aus Rift Rush übernommen wurde

| Idee aus Rift Rush | Umsetzung in Lebenspfad |
|---|---|
| Platzliste mit vier festen Plätzen | `netPlayersUpd`: vier Zeilen, freie Plätze als «Platz N frei», eigener Platz mit «· Du», Status «Gastgeber», «Bereit», «Wählt» |
| Gastgeber entfernt einen Platz | Knopf «Entfernen» je Gast (`netKick`), nur in der Lobby; der Gast bekommt `kick` und landet mit Hinweis im Raum-Menü |
| Name ändern in der Lobby | Knopf «Name ändern» (`netRename`); der Gast schickt `rename`, der Gastgeber bereinigt und vergibt den eindeutigen Namen (`netHostRename`) |
| QR-Einladung | Knopf «QR-Code» (`netQrToggle`, `netQrDraw`); die Bibliothek `/js/vendor/qrcode-generator.js` lädt erst beim ersten Öffnen; der Code enthält denselben Link wie «Link teilen» |
| Einladungslink aufräumen | `?raum=CODE` wird nach dem Beitritt aus der Adresse entfernt: Neuladen tritt nicht ungewollt erneut bei |

## Bewusst nicht übernommen

- Rift Rushs Bild-für-Bild-Lockstep, Sitzvergabe und Vermittlerliste: Lebenspfad hat einen eigenen Aktions-Lockstep (`srand`, `NET.q`) und kann laufende Spiele wieder aufnehmen. Das bleibt.
- «Bei Verbindungsverlust schliessen»: wäre ein Rückschritt, Lebenspfad verbindet neu.
- Sechsstellige Codes: die vierstelligen Codes hängen an Raum-Suche und alten Links.
- Entfernen im laufenden Spiel: dort läuft ein Abgang weiter über die geordnete `drop`-Nachricht.

Alle neuen Nachrichten (`rename`, `kick`) wirken nur in der Lobby und fassen weder den Spielstand noch den Zufall an.

## GEMESSEN (15.12., Chromium im Container)

- `lobby-qa.cjs` (neu): 42 Prüfungen ok (21 Desktop, 21 Handy 390 px): Platzliste, «Du», Status, kein seitliches Scrollen, QR gezeichnet und Link stimmt, Name ändern (doppelt, bereinigt, Enter), Host übernimmt Gast-Namen, Ablehnungen (leer, Robo, fremder Platz, laufendes Spiel), Entfernen sendet `kick` und schliesst, Gast-Ansicht, entfernter Gast.
- Regression: siehe PR-Beschreibung (Studio, Layout, Lockstep, Rauchtest).

Die Prüfung nutzt Attrappen statt echter Verbindungen.

## Nicht gemessen

- Zwei echte Geräte über das Netz: Beitritt per QR mit einer Handy-Kamera, Umbenennen und Entfernen über eine echte Verbindung.
- Ob PeerJS beim Schliessen durch den Gastgeber auf jedem Gerät sofort das `close`-Ereignis liefert (davon hängt das Nachrücken der Plätze ab).

## Offen

- Raumwertung über mehrere Runden (Siege je Spieler) wie in Rift Rush: braucht einen Eingriff in die Schlussauswertung (`showEnd`), nicht gebaut.
- Gastgeber wirft stumme Gäste in der Lobby nach einer Frist hinaus (Rift Rush: 12,5 s): nicht gebaut.
