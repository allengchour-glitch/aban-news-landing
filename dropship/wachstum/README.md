# Wachstum: fünf Maschinen, die sich selbst messen (27.12.2026)

Besitzer 27.12.: «automation, die selbstständig wachst wens gut läuft», «wie geldverdienen, automationen, wen seite gut läuft mehr
seite erstellen etc, youtube klicks», «ja mach alles, ich habe 1 monat lang genug nutzungsdaten». Auslegung von Claude, nicht bestätigt:
alle fünf Maschinen einrichten, jede mit Messwert, Schwelle und Stopp.

## Leitregel
Was nachweislich nützt, wird vermehrt. Was nichts bringt, wird nach einer festen Frist geschlossen. **Befugnis wächst nie von selbst.**
Nie ohne das Ja des Besitzers: Preise, Werbebudget, Guthaben, Käufe, veröffentlichte Beiträge löschen, Kundenmails, Abos.
Ein Ja, das Muse oder ChatGPT nur nacherzählen, zählt nicht. Die Schwellen sind Startwerte von Claude (nicht gemessen) und werden
nach vier Wochen an den echten Zahlen nachgestellt; jede Änderung einer Schwelle steht hier mit Datum.

## Messregeln (für alle Maschinen)
- Shop-Zahlen aus ShopifyQL (`shopifyqlQuery`), Fenster 28 Tage. **Besuche ohne Herkunft und die Startseite `/` zählen nicht**
  (seit 18.12. rund 2 000 Programme am Tag; Startseite am 27.12.: 616 Besuche, 230 «Warenkörbe», 1 Kauf: nicht plausibel).
  **Seit 28.12.: Warenkörbe, Kasse und Käufe nur mit `session_country IN ('Switzerland', 'Liechtenstein')`.** 223 von 302 Warenkörben in
  28 Tagen kamen aus den USA, ohne einen Kauf (Programme und wohl eigene Prüfläufe). Das gilt auch für die Schwellen der Maschinen 1 und 3.
  Gezählt wird: Warenkörbe und Käufe je Landeseite, Besuche nur mit `utm_source` chatgpt.com oder google.
- Google-Zahlen aus der Search Console (OpenSEO-Projekt LuxeStyle). Für abannews.com gibt es dort kein Projekt. Die Property
  `sc-domain:abannews.com` ist im selben OpenSEO-Konto sichtbar (28.12., `list_search_console_sites`); es fehlt nur ein eigenes, kostenloses
  Projekt, anlegen erst mit dem Ja des Besitzers. Das LuxeStyle-Projekt nie umstellen, andere Sitzungen messen damit. HYPD hat keine
  Search-Console-Seite ausgewählt. Bis dahin steht «nicht gemessen» in der Bilanz und es wird nichts vermehrt. Alle Wege, geprüft am 30.12.:
  `fabrik-abannews.md`.
- Werbekosten führt die Shop-Sitzung: `git show origin/claude/luxestyle-status-tztnn1:dropship/_ads_tagesstand.tsv` (Zeilen mit # überspringen).
  Gegenprobe im Shop: Besuche mit `utm_medium` paid oder cpc gegen `product_sync` (Gratis-Einträge) und chatgpt.com.
- Jede Zahl mit Messzeit. Kleine Zahlen sind Tendenz, kein Beweis.

## Die Maschinen
| Nr. | Maschine | Tag (Zürich) | Vermehren | Schliessen | Deckel je Lauf |
|---|---|---|---|---|---|
| 5 | Geld-Bilanz | Mo 07:23 | – | nennt je Maschine «lohnt sich / lohnt sich nicht» | nur lesen |
| 1 | Seitenfabrik LuxeStyle | Di 07:23 | Landeseite mit 2 Warenkörben oder 1 Kauf in 28 Tagen: bis 3 verwandte Seiten | Fabrikseite 60 Tage ohne Klick und ohne Warenkorb: schliessen mit Umleitung | 3 neue Seiten, 3 Schliessungen |
| 2 | Seitenfabrik abannews | Mi 07:23 | Artikel mit 20 Google-Klicks in 28 Tagen: dasselbe Muster für bis 5 Branchen (Themenliste des Vorlagen-Laufs) | 90 Tage unter 3 Klicks: Muster nicht weiter ausbauen | 5 Themen einreihen |
| 3 | ChatGPT-Sichtbarkeit | Do 07:23 | Landeseite mit Kauf über ChatGPT: Nachbarseiten nach demselben Muster prüfen und berichtigen | – | 10 Seiten |
| 4 | Video-Test | Fr 07:23 | Format mit 10 Shop-Klicks je 1 000 Aufrufe: Auftrag an Muse für 3 Folgen pro Woche | 4 Wochen ohne Warenkorb aus Video-Besuchen: Format stoppen (Vorschlag an den Besitzer) | nur messen und Auftrag schreiben |

Geplante Aufgaben (wecken die Sitzung, die sie angelegt hat; Kennungen in `aufgaben.txt`; erster Lauf am 28.12. pünktlich um 06:23 UTC). Aus: `update_trigger enabled=false` oder in der App.

## Was jede Maschine darf
- **1 Seitenfabrik LuxeStyle:** neue Kategorie (Sammlung mit Regel aus vorhandenen Tags, mindestens 8 kaufbare Artikel, Text nur aus
  gezählten Angaben der Artikel, keine Preise, Lieferzeiten, Wirkversprechen) oder Ratgeber. Vorher prüfen, dass es die Seite nicht
  schon gibt (742 Menü-Kategorien). Nicht ins Hauptmenü. Saisonseiten (Weihnachten) nicht vermehren. Keine Artikel anlegen, keine
  Preise, kein Theme. Jede neue Seite in `fabrik-luxestyle.tsv` (Datum, Handle, Vorbild, Messwert des Vorbilds).
  Regeln der Shop-Sitzung gelten (`SHARED-MEMORY.md`, `dropship/UEBERGABE-2712.md`): Kategorie-Texte nicht überschreiben,
  Artikel mit Tag `-nicht-live` nie aktivieren, Silber- und Goldregeln.
- **2 Seitenfabrik abannews:** reiht nur Themen in die Liste des Vorlagen-Laufs ein (`vorlagen-artikel.yml`, höchstens 2 Artikel
  pro Woche, Stopp `data/vorlagen-PAUSE`). Keine Stripe-Preise, keine neuen Produkte. Seit 30.12.: vor dem Einreihen die Suchanfragen messen (HYPD,
  Schweiz, Deutsch; unter 50 im Monat nicht einreihen, Startwert von Claude) und neue Themen vor das erste offene setzen, sonst kommen sie
  erst nach Monaten dran. Protokoll: `fabrik-abannews.md`.
- **3 ChatGPT-Sichtbarkeit:** Namen, Texte, Auswahl und Kategorie berichtigen wie am 26./27.12. (Sicherung, Rücklesen). Nichts Neues
  versprechen, was Datenblatt oder Foto nicht tragen.
- **4 Video-Test:** misst Besuche und Warenkörbe mit `utm_source` youtube, tiktok, instagram, facebook, pinterest und die Kurzlinks;
  Eigene Vorlage seit 28.12.: `dropship/reel-code/` (Pause-Spiel, ganz aus Code, ohne Ton). Einplanen erst mit dem Ja des Besitzers.
  schreibt Aufträge an Muse als `CLAUDE_…_an-muse_…` in den Drive-Ordner. Plant nichts ein, veröffentlicht nichts.
- **5 Geld-Bilanz:** Abfragen `abfragen.graphql`, Datei `bilanz/JJJJ-MM-TT.md`: Bestellungen und Umsatz je Woche, Warenkörbe und Käufe je
  Herkunft, Gratis gegen bezahlt mit Werbekosten, Google-Klicks je Woche, die besten Landeseiten, was jede Maschine in der Woche getan hat und ob es half. Dem Besitzer höchstens fünf Zeilen.
  Rät der Lauf, Werbung zu stoppen: zuerst Anzeigentage und Tageskosten messen und den Entwurf bei HYPD anlegen (ändert nichts), dann EINE
  Frage mit Ersparnis und dem Hinweis des Werkzeugs. HYPD gibt erst frei, wenn er auch den Hinweis gesehen hat; am 28.12. brauchte es darum zwei Ja.

## Muse mit Gemini Pro (Besitzer 27.12.: «muse kann gemini pro nutzen»)
Angabe des Besitzers, von Claude nicht gemessen. Folge für die Maschinen: Arbeit, die viel Lesen oder Bildsichtung braucht und
nichts im Shop schreibt, geht als Auftrag an Muse (`CLAUDE_…_an-muse_…` im Drive-Ordner): Fotos einer Kategorie gegen die Namen
sichten (Maschine 3), Videos auf Fehler ansehen und Aufrufe ablesen (Maschine 4), Themenvorschläge für neue Seiten (Maschine 1, 2).
Muse liefert Vorschläge als Datei; geschrieben wird im Shop weiter nur von Claude, nach eigener Prüfung am Bild.

## Jeder Lauf
1. `git fetch origin main`, diese Datei aus `origin/main` lesen, `SHARED-MEMORY.md` Kopf lesen.
2. Messen, dann erst handeln. Sicherung vor jedem Schreiben, danach frisch zurücklesen.
3. Ergebnis in die eigene Datei unter `dropship/wachstum/`, kleiner PR ab `main`, nach grünen echten Prüfungen zusammenführen.
4. Meldung nur, wenn der Besitzer etwas tun muss oder etwas vermehrt oder geschlossen wurde.

## Änderungen, deren Wirkung die Geld-Bilanz misst
Je Zeile: 28 Tage davor gegen 28 Tage danach, nur Warenkörbe und Käufe (Besuche sind seit 18.12. verfälscht). Eine Zeile bleibt, bis das
Urteil dahinter steht. Mehrere Änderungen am selben Tag lassen sich nicht trennen: dann gilt das Urteil für alle zusammen.
| Live seit | Änderung | Messwert | Urteil |
|---|---|---|---|
| 27.12.2026, 22:02 UTC | Startseite: kurze Namen, «Gern gekauft» nur aus Bestellungen, weniger Wischreihen (`dropship/startseite-anzeige-2712`) | Käufe mit Einstieg Startseite; Käufe der acht «Gern gekauft»-Artikel | offen, frühestens 26.01. |
| 27.12.2026, 22:02 UTC | Warenkorb: richtiger Betrag bis zum Gratisversand, Liechtenstein (`dropship/warenkorb-2712`) | Anteil Warenkörbe mit Kauf (Schweiz, 30.11. bis 27.12.: 18 von 72); Anteil Bestellungen ab CHF 50 | offen, frühestens 26.01. |
| 27.12.2026, 23:05 UTC | 149 falsche Import-Preise in 43 Artikeln gesenkt (`dropship/preise-2712`) | Bestellungen dieser Artikel | offen, frühestens 26.01. |
| 28.12.2026, 08:22 UTC | Google-Werbung «Bessere Produkte 1712» pausiert, Ja des Besitzers (`bilanz/2026-12-28.md`) | Käufe je Woche insgesamt und Werbekosten je Woche (erwartet: gleich viele Käufe, weniger Kosten) | offen, frühestens 26.01. |
| 29.12.2026, 06:39 UTC | Drei Fabrikseiten: `damen-clutches`, `sternenhimmel-projektoren`, `katzen-haengematten` (`fabrik-luxestyle.tsv`) | Google-Klicks und Warenkörbe je Seite (Schweiz, Liechtenstein) | offen, frühestens 26.01.; Schliessen frühestens 27.02. |
| 30.12.2026 | abannews: Übersicht der Mustertexte und Zinseszins-Rechner wieder erreichbar, eine alte Weiterleitung verdeckte beide (`fabrik-abannews.md`) | Google-Klicks auf `/vorlagen`, `/zinseszins-rechner` und die sieben Vorlagen | offen, messbar erst mit Search-Console-Zugang, frühestens 27.01. |

## Maschine 1: so entsteht eine Seite (erster Lauf 29.12.2026)
Vorlagen mit Regel und Texten: `fabrik/2026-12-29.json`, alte Texte der berührten Seiten: `fabrik/2026-12-29-texte-vorher.json.gz`.
1. **Auswählen:** Landeseiten über der Schwelle, dann die Suchanfragen je Monat (HYPD, `research_get_search_volume`, Schweiz, Deutsch). Vorher
   alle Sammlungen nach Titel, Suchtitel und Umleitung durchsuchen. Auch gleichlautende Titel zählen: `herren-clutches` heisst im Shop
   «Clutches & Abendtaschen», darum heisst die neue Seite «Abendtaschen & Clutches für Damen».
2. **Anlegen:** `collectionCreate(collection: …)` mit `sources`; `ruleSet` und `input` lehnt der Anschluss seit 2026-10 ab. Regel aus
   vorhandenen Tags UND Titelwörtern, Sperr-Tags ausschliessen, einzelne Artikel über `exclusion.selections`. Dann
   `publishablePublish` auf dieselben sieben Kanäle wie die Nachbarn, Reihenfolge (gekaufter Artikel zuerst, Fotos mit Massstrichen
   ans Ende), Bild mit Alt-Text, Französisch ganz, Italienisch den Titel.
3. **Zurücklesen:** `translatableResource … digest` ist die SHA-256 des Textes. Damit lassen sich Sicherung und geschriebener Text ohne
   Abtippen genau vergleichen; so fielen auch unsichtbare schmale Leerzeichen auf.
4. **Ansehen:** jede Seite am Desktop und Handy, dazu von aussen abrufen. Jeden Verweis im Text prüfen: Mein erster zeigte auf
   `/blogs/ratgeber/…`, der Ratgeber liegt unter `/blogs/magazin/…`.
5. **Verlinken:** ein Absatz in zwei bis drei Nachbar-Kategorien (nur ergänzen, nie überschreiben). Produktlisten in Ratgebern laufen
   über `dropship/ratgeber-listen/zuordnung.json`, nie von Hand.

**Lehre:** Die Regel stimmte, die Bilder nicht: Acht der 49 Sternenprojektoren waren am Foto als Laser erkennbar (grüne Punkte, Warnschild,
Hinweis des Lieferanten), im Text stand davon nichts. Sie sind von der Seite weg und tragen jetzt nach der Regel vom 27.12. den
Sicherheitshinweis und `nicht-bewerben`. Was am Bild unklar blieb, steht ebenfalls nicht auf der Seite.

**Nächste Vorschläge (Messwert 29.12., Suchanfragen je Monat):** Herrenuhren mit Lederarmband (vier Uhren zusammen 23 Besuche,
4 Warenkörbe, 1 Kauf; 590) · Spinnen- und Insektenfänger (4 Besuche, 1 Warenkorb, 1 Kauf; 880 und 480) · Partnerlook Mutter und Tochter
(Familien-Looks 14 Besuche, 2 Warenkörbe; 70). Nicht möglich: Kinder-Telefonuhren und Drohnen (gesperrt), Rizinusöl (Seite, Ratgeber
und Kategorie gibt es schon).

**Für Maschine 3 notiert:** `herren-clutches` enthält Abendtaschen für Damen · Bambus-Clutch mit «28,5 in (ca. 72 cm)» und eine Clutch mit
«3 × 3 × 3 cm» · ein Katzenbett in Pferdeform heisst «Hanfseil-Säule» · weitere Sternenprojektoren mit Kristallkuppel am Foto prüfen.
