# Maschine 2: Seitenfabrik abannews (Protokoll, neuster Lauf oben)

## Lauf 1, Mittwoch 30.12.2026, ab 06:24 UTC
**Google-Klicks je Seite: nicht gemessen. Darum kein Thema eingereiht.** Kein Anschluss darf die Property lesen (geprüft 06:24 bis 06:32 UTC):

| Weg | Stand |
|---|---|
| OpenSEO | Property `sc-domain:abannews.com` ist sichtbar, es fehlt ein eigenes Projekt. Kostenlos, anlegen erst mit dem Ja des Besitzers |
| HYPD | Seiten sind verbunden, aber keine ist ausgewählt (Klick des Besitzers in HYPD) |
| Adspirer (drei Anschlüsse) | Search Console nicht verbunden |
| Opus Growth, AnythingMCP | Probezeit zu Ende, gesperrt |
| Coupler.io | keine Zugänge hinterlegt |
| GitHub | Secret `GOOGLE_SEARCH_CONSOLE_CREDENTIALS` ist leer (Protokoll der Büro-Tagespflege vom 29.12.) |

**Nach dem Ja:** `create_project` (abannews, Domain abannews.com, Land 2756, Sprache de), dann `set_search_console_site` nur im neuen Projekt, nie im
LuxeStyle-Projekt. Danach `get_search_console_performance` mit `dimensions: ["page"]`, 28 Tage. Erste faire Messung am 06.01.: Die ersten zwei Seiten
sind erst am 31.12. 28 Tage alt, dazu kommen rund 3 Tage Verzug bei Google.

### Fund, behoben: Alte Weiterleitungen verdeckten zwei Seiten
Cloudflare wendet eine Regel in `_redirects` auch dann an, wenn es die Seite gibt. Von aussen gemessen, 06:29 und 06:35 UTC:
- **Übersicht der Mustertexte** (`/vorlagen.html`, seit 03.12.) landete auf der Verkaufsseite `/vorlagen-set`. Damit verlinkte keine erreichbare Seite auf
  die sieben Vorlagen, Google kannte sie nur aus der Sitemap.
- **Zinseszins-Rechner** (`/zinseszins-rechner.html`, seit 20.06.) landete auf «Sparplan statt Trading». «Zinseszinsrechner» wird in der Schweiz rund
  14 800-mal im Monat gesucht. Neun Seiten samt Startseite verlinken darauf.

Beide Regeln sind weg. Die Übersicht nennt nur Arten, von denen es schon eine Seite gibt, und führt zum bezahlten Set weiter. `netzwerk.html` zeigt direkt
auf das Set. Der Test `automation/vorlagen_artikel_test.py` meldet verdeckte Vorlagen-Seiten und Dubletten in der Themenliste, neu bei jedem PR.

**Nicht geändert:** `/about` (führt auf `ueber-aban`), `/themen` (auf `dossiers`), `/scheinselbststaendigkeit` (auf `scheinselbststaendigkeit-vermeiden`)
haben denselben Fehler, die Weiterleitung führt dort aber auf eine passende Seite. Die drei verdeckten Dateien sieht niemand.

### Stand der Fabrik
- 7 Seiten seit 03.12., alle Art «Offerte». 53 Themen offen, höchstens 2 je Woche: Das letzte käme Anfang Juli 2027.
  Nachtrag: Der Vorlagen-Lauf schrieb am 30.12. um 11:50 UTC die achte Seite (Sanitär). Beim Zusammenführen am 31.12. neu erzeugt: 8 Seiten, 52 offen.
- `naechstes_thema` nimmt das erste Thema ohne Seite. **Neue Themen gehören darum vor das erste offene**, am Ende der Liste wirken sie ein halbes Jahr lang nicht.
- Eine neue Art auch in `ARTEN` (`automation/vorlagen_artikel.py`) eintragen, sonst wird der Test rot.

### Suchanfragen je Monat (HYPD, Google Keyword Planner, Schweiz, Deutsch, Schnitt aus 12 Monaten, gemessen 30.12.)
- **Heutige Themen:** «offerte vorlage maler», «… reinigung», «… gartenbau» je 10. Sanitär, Coiffeur, Elektriker, Schreiner, Treuhand: nicht messbar.
  Nachfassen, Preis-Einwand und Bewertungen: höchstens 10.
- **Allgemein:** offerte vorlage 480 (im Januar und März 720), offerte beispiel 70, offerte schreiben 50, offerte absagen 50, termin absagen 90, termin verschieben 90.
- **Gesucht, auf abannews ohne Seite:** quittung vorlage 720, protokoll vorlage 480 (sitzungsprotokoll 170), arbeitszeugnis vorlage 390 (rechtlich heikel),
  absage bewerber 320, arbeitsbestätigung vorlage 170, zahlungserinnerung vorlage 110, stundenrapport und arbeitsrapport vorlage je 110.
- **Schon da:** rechnung vorlage 590, abwesenheitsnotiz 210, lieferschein vorlage 170, auftragsbestätigung vorlage 70, mahnung vorlage 70.

**Folgerung:** Eine Branchen-Seite mit 10 Suchanfragen im Monat erreicht die Schwelle von 20 Klicks kaum (Rechnung, nicht gemessen). Gesuchte Vorlagen
ohne Branche haben eine Chance, ihre stärksten Monate sind Januar bis März.

**Vorschlag an den Besitzer (offen):** Diese fünf vor die Branchen-Fassungen setzen: Offerte allgemein, Quittung, Sitzungsprotokoll, Absage an Bewerber,
Arbeitsbestätigung.

**Lehre:** Vor dem Vermehren zwei Fragen beantworten: Ist die Seite von aussen erreichbar und verlinkt? Und sucht das jemand?
