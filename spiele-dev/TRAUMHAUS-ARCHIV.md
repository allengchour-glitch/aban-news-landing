# 🏙️ Traumhaus — Archiv

**Besitzer am 22.12.2026: «traumhaus in archiv, simulation wird besser aber noch ned fertig».**
Das Spiel wird nicht weiterentwickelt, bis der Besitzer es wieder aufnimmt. Es bleibt live und
spielbar; nichts wurde entfernt. Diese Datei ist der Einstieg, wenn es weitergeht.

Bis dahin gilt: **keine neue Runde beginnen.** Wer hier etwas ändern will, fragt zuerst.

## Was es ist

`traumhaus.html` (1,7 MB, eine einzige IIFE) plus `js/traumhaus-stadt.js`, `-sicht.js`,
`-stadtbild.js`, `-missionen.js`, `-profil.js` und die zugehörigen CSS-Dateien. Eine Stadt- und
Lebenssimulation: Grundstück bebauen, Stadt erkunden, Auto fahren, Aufträge erledigen, ÖV benutzen,
Rennen fahren, Koop bis vier Spieler.

Grösstes Spiel des Hauses und das einzige mit eigenem Werkzeugkasten: **108 Messprogramme** unter
`spiele-dev/tools/` (`th-*.mjs`) und **51 Sonden** unter `spiele-dev/tools/sonden/` (gezählt 22.12.).

## Letzter Stand

Zuletzt gemergt: **PR #3445** (Squash `1dda05cbfe`) — das Spiel beginnt auf dem eigenen Grundstück
statt an einer Ampel, dazu das Werkzeug `spiele-dev/tools/th-start.mjs`. CI war grün bis auf die drei
dauerhaft fehlschlagenden Workers-Builds, die laut `AGENTS.md` bekannt sind und kein Grund für eine
Spieländerung sind.

Davor, alle gemessen und live (Einzelheiten in `CLAUDE.md`, Dezember-Blöcke):

- **Spielerprofile mit eigenem Spielstand** je Gerät, bis sechs Profile (`js/traumhaus-profil.js`)
- **Quartiere**: Allee, Gärten und Parkhöfe im Baukasten, neues Wohnquartier Sonnmatt (zwölf Quartiere)
- **Überschneidungen**: sechs echte Fehler am Bild gefunden und behoben, Messgerät `th-ueber`
- **Natur**: sechs Waldarten in Beständen statt einer, Unterholz aus dem Baumindex
- **Auto**: Tank, Schaden, echte Dellen im Netz, Werkstatt, Tankstelle, Kofferraum, Fahrphysik
- **Schieben und Zerbrechen** von Stadtmöbeln, mit Wiederaufbau und Koop-Abgleich
- **Koop bis vier Spieler** mit vier Einsätzen, Laden mit Einkauf und Überfall, Kollision für Möbel
- **Figuren-Animation**: Stehen, Gehen, Rennen mit Überblenden
- **Duell-Rennen** auf vier Strecken mit drei Auto-Klassen

## Was offen ist — der Grund für «noch ned fertig»

1. **Handy-Bildrate.** Nie auf einem echten Telefon gemessen. Alle Zahlen stammen aus Software-WebGL
   im Container; übertragbar sind daraus nur Zeichenaufrufe und Dreiecke, nicht Bilder je Sekunde.
   Vom Gerät des Besitzers ist nur «Handy» bekannt. Das ist seit Monaten der erste Punkt jeder
   Prioritätenliste und immer noch unbeantwortet.
2. **Drei benannte Reststellen auf Viertelwegen**: Parklaternen im Freizeitpark, Gewächshäuser aus
   `hofausbau`, `th19_eishalle` auf dem Nachbar-Anschluss. Danach war `th25` Flughafen vorgesehen.
3. **Sechs Quartiere ohne Parzellen**: Zoo, Flughafen, Technikpark, Bauernhof, Camping und
   Freizeitpark. Dort stehen teils von Hand gesetzte Dinge, darum je Quartier prüfen.
4. **Überschneidungen in der Höhe** (Dächer, Vordächer) misst `th-ueber` nicht.
5. **Riesenbäume** haben keinen Kollisionskasten, ihre Krone ist grossteils braun eingefärbt.
6. **Sonnmatt** hat keine Quartiermitte und keine Bewohner mit Alltag; die Strasse endet im Osten
   rund 10 m vor einer Nord-Süd-Strasse, nicht verbunden.
7. **Prüfbericht `spiele-dev/parallel-audit/traumhaus.md`:** Welt- und Langzeitprüfung bleibt offen.
8. **Prüftor `th-alle --schnell`** meldet dauerhaft zehn von elf: rot ist nur «Linien», und das ist
   auf `main` genauso. Kein Befund, aber auch kein blinder Fleck weniger — das Werkzeug findet
   schlicht keine Markierung.

## Offene Entwürfe

Drei Pull Requests anderer Claude-Sitzungen liegen seit Mitte Dezember als Entwurf. Beim Wiederaufnehmen
zuerst entscheiden, ob sie hineinkommen:

- **#3404** Missionen sichtbar im Einstieg, Rennknopf je nach Entfernung
- **#3419** Wiese und Umland grün statt blassgrau
- **#3420** Auto hält an Baum und Mast über die ganze Wagenbreite

## Fallen, die Geld gekostet haben

Die vollständige Liste steht in `spiele-dev/RUNBOOK-TRAUMHAUS.md` (8378 Zeilen, zwölf Regeln ganz
oben). **Achtung: dieses Runbook endet bei Runde 107 vom 1.10.2026.** Die gesamte Dezember-Arbeit
steht nur in `CLAUDE.md`, nicht dort. Wer das Runbook als aktuellen Stand liest, irrt sich um elf
Wochen. Dasselbe gilt für `CLAUDE-UEBERGABE-TRAUMHAUS.md` und `TRAUMHAUS-CLAUDE-NAECHSTE-SCHRITTE.md`,
beide vom 16.11.2026.

Die drei teuersten Regeln in Kurzform:

- **Eine Null in der Ausgabe ist ein Verdacht, kein Ergebnis.** «0 Kollider», «0 Objekte» heisst fast
  immer: das Werkzeug hat nichts gemessen.
- **Erst messen, dann ansehen.** Der Spielclub bestand sechs grüne Prüfungen und hatte trotzdem einen
  Spalt unterm Dach, Rasen als Fussboden und eine Discokugel im Dach. Gefunden hat das ein Bild.
- **Sonden sind Template-Literale.** Ein Backtick in einem Kommentar darin bricht den Lauf mit einer
  Fehlermeldung weit weg von der Ursache.

Und die Regel über den Regeln: von sechzehn Messwerkzeugen einer einzigen Sitzung haben acht im
ersten Lauf zuerst sich selbst widerlegt. Die Welt war seltener kaputt als der Blick darauf.

## Wenn es weitergeht

1. Diese Datei lesen, dann die Dezember-Blöcke in `CLAUDE.md`, dann erst das Runbook.
2. `git status` und `origin/main` frisch prüfen — andere Sitzungen arbeiten parallel im Repository.
   Zuletzt hat eine fremde Sitzung am 21.12. mit PR #3520 vierzehn Zeilen in `traumhaus.html`
   geändert (Einbett- und Koop-Haken für den Zweier-Raum); der Spielkern blieb unberührt.
3. `node spiele-dev/tools/th-alle.mjs --schnell` vor und nach jeder Änderung.
4. Branch, Entwurfs-PR, grüne Prüfungen abwarten, dann mergen.
