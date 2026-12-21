# Gitarrenstudio mit Daniel · Übergabe an Claude Code

## Song

Die beiden geteilten Links [KZaLrNVwPCqXc9cK](https://suno.com/s/KZaLrNVwPCqXc9cK)
und [IlOAsHbf6MHs6Q4N](https://suno.com/s/IlOAsHbf6MHs6Q4N)
führten am 21.12.2026 zu [Do You Get It ? ? ? von VEGAN GELA](https://suno.com/song/b6657f1b-473f-483e-b66d-79bd6a6c0d75).
Die Songseite kann ohne Suno-Konto weiterentwickelt werden. Für dieses
Projekt liegt kein nutzbarer Export der Originalaufnahme vor. Für das
Pro-Konto lag hier keine bestätigte Sitzung vor.

- [Suno-Modus](https://abannews.com/gitarrenstudio-song#suno) öffnet die Übung. Erst der Klick
  auf «Original von Suno laden» lädt den eingebetteten Player. Die Person
  am Instrument tippt den Puls mit. Bei einer Pause wieder bei der Eins
  ansetzen. Die App liest das Tonsignal aus dem Player nicht aus.
- [Mit Datei](https://abannews.com/gitarrenstudio-song#datei) öffnet die Auswahl für MP3 oder WAV
  bis 80 MB. Bei einem eigenen Export erst den Puls und die erste Eins
  prüfen. Das Tempo ist eine Schätzung. Die zwei Takte lassen sich am
  Wellenbild verschieben. Bei «Auf diesem Gerät merken» speichert
  gitarrenstudio-kurs/ablage.js genau eine Kopie in IndexedDB. Tempo, Halbzeit und Einsatz werden
  separat in localStorage gemerkt. Ein Wechsel
  in den Dateimodus kann sie erneut einlesen. «Schliessen» beendet die
  Übung. «Kopie löschen» entfernt die Kopie aus dem Browser.
- Die Datei bleibt auf dem Gerät. Keine Exporte, Anmeldedaten oder privaten
  Links einchecken. Keine Titel aus dem Offline-Paket als Original ausgeben.
- Übung im Viervierteltakt nach Nutzerwunsch. Kick mit dem Handballen auf
  eins, zwei und drei. Snare mit den Fingerkuppen auf vier. In der
  Songstunde sind 64 BPM das gewählte Übetempo. Die Begleitung ist eine
  eigene Übung. Die Akkorde des Originals sind noch offen.

## Downloads und Pflege

Der [Downloadbereich](https://abannews.com/gitarrenstudio?downloads=1#drumming) zeigt die Grösse
vor dem Laden. Die App lädt das Paket erst nach Zustimmung. Ein Haken nach
dem Speichern erlaubt Updates beim Öffnen. Gemeldeter Datensparmodus und
erkannte Mobilfunkverbindungen setzen die Automatik aus. Browser können
lokale Daten bei Platzmangel löschen. Der Kurs und die eigene Aufnahme
haben getrennte Speicher. Erst im gewünschten Browser oder der installierten
App speichern. Die Installation allein speichert den Kurs noch nicht.

- Oberfläche in gitarrenstudio-assets/app.js und app.css. Die Kurslogik
  und die Unterrichtsstimmen bleiben in den vorhandenen Modulen. Beim
  Ändern von Skripten und CSS die Versionsangaben in der Seite mitführen.
- gitarrenstudio-offline.js hat den Geltungsbereich /gitarrenstudio.
  Es speichert nur die öffentlichen Kursdateien der Liste. Die Liste nach
  Änderungen mit `python3 -B tools/gitarre_offline.py` erzeugen.
  build-pages.sh baut sie nach allen Seitenänderungen aus dem fertigen
  Ausgabeordner neu. Bei neuen Dateitypen beide Zulassungslisten prüfen.
- Lokal über HTTP auf localhost oder per HTTPS prüfen. Einmal online
  speichern, Verbindung trennen, neu laden und beide Kursseiten aufrufen.
  Kick, Snare und Ton testen. Ein abgebrochenes Update muss die letzte
  vollständige Version behalten. «Offline-Kopie entfernen» muss den
  persönlichen Song und den Lernstand unverändert lassen.
- Der UE5-Clip im Downloadbereich ist eine stumme Vorschau. Beim interaktiven
  3D-Lehrer pausiert der Hintergrundfilm. Der Browser zeichnet die Figur
  selbst. Für YouTube verlangt der Besitzer einen echten UE5-Render.
  Es wurde kein Video veröffentlicht.

## Weiterarbeiten

Zuerst den aktuellen Stand von main lesen. Den Song-Import mit einer kurzen
eigenen Aufnahme prüfen. Dann mit dem freigegebenen Export den Taktanfang,
das Tempo und die Akkorde nach Gehör kontrollieren. An echten Handys stehen
die Prüfung der Installation, des Mikrofons und der Latenz noch aus.
