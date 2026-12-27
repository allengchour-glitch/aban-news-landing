# Coast Rush: in Prisma Rallye aufgegangen

**Besitzer am 24.12.2026** (Bild mit Prisma Rallye links und Coast Rush rechts): «die 2 autobrenn spiel sind
zu viel links finde ich besser, kannst dubrechts löschen und links verbessern oder kombinieren».

- Gelöscht: `coast-rush.html`, `js/coast-rush.js`, `css/coast-rush.css` und zwölf Dateien `assets/coast-*`.
- `/coast-rush` und `/coast-rush.html` leiten mit 301 zu `/prisma-rallye.html` (`_redirects`).
- Übernommen: Gabelungen, Ringe, zweites Ding, Kombo, Geschoss auf den Ersten, ein flaches Sportkart, eine lange
  Küstenstrecke. Nicht übernommen: Rennen zu acht (Rallye fährt zu viert) und der Crashtest.
- Spielstände von Coast Rush bleiben im Browser der Spielenden liegen und werden nicht umgerechnet.

Zurückholen: `git log --diff-filter=D --oneline -- coast-rush.html` nennt den Commit, danach
`git checkout <commit>^ -- <Datei>` für jede gelöschte Datei, die Umleitung in `_redirects` entfernen und den
Eintrag in `SPIELE` (`js/arcade-presence.js`) wieder setzen.
