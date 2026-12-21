# Live-Lehrer im Gitarrenstudio: Recherche und Luecken (21.12.2026)

Auftrag des Besitzers: «lerne im internet über live ki lehrer», danach «verbessere, suche mehr».
Gelesen wurden nur Suchtreffer (Kurztexte), keine Seite ganz. Was hier steht, ist QUELLE (Kurztext) oder
Hypothese, nicht gemessen.

## Was die bekannten Apps machen (QUELLE, Kurztexte)

- **Yousician** hoert ueber das Mikrofon zu und meldet sofort, ob Ton oder Akkord stimmt; ein falscher Akkord
  wird rot. Ein Yousician-Mitarbeiter schreibt im Forum: «By far the biggest problem for note detection is the
  sound from phones speaker». Nutzern wird geraten, Kopfhoerer zu tragen, damit die Begleitmusik die
  Akkorderkennung nicht stoert. Laut einer Facebook-Gruppe merkt Yousician, wenn Saiten im Akkord fehlen.
- **Fretello, Fender Play, Simply Guitar:** «strukturierte Lektionen und Rueckmeldung in Echtzeit»; Einzelheiten
  stehen in den Kurztexten nicht.
- **Kamera fuer Haltung:** bei den grossen Apps nichts Belastbares gefunden, nur Bastelprojekte mit
  MediaPipe-Handerkennung im Browser (HandLandmarker laeuft im Browser).

## Wie man Akkorde im Browser erkennt (QUELLE: offene Projekte, MIT)

`jppeszek/chord-finder`, `Raj-Jai/GuitarScope`, Artikel auf dev.to («in-browser chord finder»):
12 Tonklassen je Moment (Chroma), Vergleich mit Akkordmustern (Kosinus), Glaetten ueber rund 0,45 s,
einfache Dreiklaenge leicht bevorzugen (sonst erscheinen Septakkorde), Tonart als Stichentscheid,
bei Unsicherheit «?» statt Raten (GuitarScope). Stimmung von 440 Hz abweichend vorher schaetzen.

## Was die Lernforschung nahelegt (QUELLE: Ueberblicksseiten, nicht die Studien selbst gelesen)

- **Verteiltes Ueben** (kurze Einheiten ueber Tage) wirkt besser als Blockueben; laut einem Ueberblick
  einer der staerksten Befunde der kognitiven Psychologie.
- **Gemischtes Ueben** (ABCABC statt AAABBBCCC) baut Faehigkeiten schneller auf (Molly Gebrian, Maestro-Blog).
- Unter Druck verschlechtert sich die zeitliche Stabilitaet von Bewegungen (Furuya 2021, PMC8677784).

## Abgleich mit dem Stand auf `main` (gelesen 21.12. abends)

| Idee | Stand im Repo |
|---|---|
| Takt live messen, auch bei anderen Klicks | vorhanden (`livebegleiter.js`, #3499) |
| Akkorde live erkennen und korrigieren | vorhanden (`akkordohr.js`, `grifftrainer.js`, #3501) |
| Einzeltoene erkennen | vorhanden (`melodieohr.js`) |
| Stufe aus Fortschritt, Timing und Griffsicherheit | vorhanden (`einschaetzen`, Griffe seit #3501) |
| Kurze Stunde mit Aufwaermen, Wiederholen, Neuem | vorhanden (`stunde()` in `studio.js`, #3480) |
| Hinweis «Kopfhoerer nehmen», wenn Ton aus dem Lautsprecher kommt | **fehlt** in den Live-Teilen (kein Treffer fuer «Kopfh» in `livebegleiter.js`, `grifftrainer.js`, `akkordohr.js`, `melodieohr.js`) |
| Bei Unsicherheit «?» statt eines falschen Akkords | ungeprueft, in `akkordohr.js` nachlesen |
| Wiederholen nach Abstand (verteilt, z. B. 1, 3, 7 Tage) je Griff | **fehlt** (gespeichert werden nur die letzten 12 Treffer je Griff, ohne Datum) |
| Gemischte Abfrage mehrerer sicherer Griffe | ungeprueft |
| Haltung per Kamera | **fehlt**; `_headers` setzt fuer das Studio `camera=()`, waere also erst freizugeben (Entscheid des Besitzers: Kamera, Datenschutz, Bibliothek von einem CDN) |

## Vorschlaege (nicht gebaut, um die laufende Gitarrenstudio-Sitzung nicht zu stoeren)

1. Kopfhoerer-Hinweis in der Live-Leiste, solange Begleitung, Metronom oder Daniel ueber den Lautsprecher laufen.
2. Griff-Lernstand mit Datum je Versuch; unsichere Griffe nach 1, 3 und 7 Tagen wieder vorlegen.
3. Gemischte Runde: drei sichere Griffe in zufaelliger Folge statt einer Wiederholung desselben Griffs.
4. Kamera-Haltung erst nach Ja des Besitzers (Permissions-Policy, Datenschutzseite, nur lokal im Browser).
