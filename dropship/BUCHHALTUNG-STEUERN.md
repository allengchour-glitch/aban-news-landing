# Buchhaltung und Steuern — Dauerauftrag (Betreiber 07.12.2026)

**Auftrag, wörtlich:** «trage auch das ein regelmässig für steuern und so» (nach «ausgleichkasse noch daten anhängen»).
**Heisst:** Einnahmen und Ausgaben des Shops laufen jeden Monat in eine Aufstellung, Belege liegen geordnet in Google Drive, und Fristen
(Ausgleichskasse, Steuererklärung, MWST-Schwelle) melden sich von selbst. Der Betreiber reicht ein; die Sitzung bereitet vor.

⛔ **Keine Personendaten ins Repo, Journal oder die Klickliste** (Name, Adresse, AHV-Nummer, UID, Kontoauszüge, Kundennamen). Die Ergebnisse (Excel, Ausgaben-Hauptbuch) liegen nur in
Google Drive «LuxeStyle Buchhaltung». Keine Steuerberatung: im Zweifel gilt, was Ausgleichskasse und Steuerverwaltung schreiben.

## Was gilt (Quellen, gelesen 07.12.2026)

| Punkt | Regel | Quelle |
|---|---|---|
| Buchführung | Vereinfachte Buchhaltung (Umsatz < CHF 500'000): jährlich eine **Aufstellung über Aktiven und Passiven, Einnahmen und Ausgaben, Privatentnahmen und -einlagen**. Einnahmen/Ausgaben fortlaufend, lückenlos, wahrheitsgetreu, mit Namen der Leistenden/Empfänger; **jeder Eintrag stützt sich auf einen Beleg**; bei Ausgaben der Zahlungsgrund. Inventar der Warenvorräte (wir halten keine eigene Ware: «keine Vorräte» festhalten). | Wegleitung Natürliche Personen Kanton Bern, «Art der Buchhaltung» (wegleitung.sv.fin.be.ch) |
| Aufbewahrung | Aufstellung und alle Belege **10 Jahre** | dieselbe Seite |
| Steuererklärung | Frist steht im **Brief zur Steuererklärung**. Regel: 15. März; **selbständig Erwerbstätige: 15. Mai**. Steuerjahr 2026 → 15.05.2027 ist ein **Samstag** (Frist läuft bis zum nächsten Werktag, Mo 17.05.2027; im Brief nachlesen). Fristverlängerung online (BE-Login mit AGOV) **bis 15. Juli gebührenfrei**, später gegen Gebühr. | Wegleitung «Einreichefrist»; Steuerverwaltung Medienmitteilung zur Steuererklärung 2025 |
| MWST | Steuerpflicht ab **CHF 100'000** Jahresumsatz (weltweit, steuerbare Umsätze); Anmeldung bei der ESTV. Darunter weder MWST ausweisen noch eine MWST-Nummer angeben. | ESTV «MWST-Steuerpflicht» |
| Bezugsteuer | Nicht registrierte Empfänger werden bezugsteuerpflichtig, wenn sie in einem Kalenderjahr **für mehr als CHF 10'000** Dienstleistungen ausländischer Unternehmen beziehen (z. B. Werbung bei Google/Meta/Microsoft, Software-Abos). Warnschwelle bei CHF 5'000. | ESTV «Steuerpflicht Bezugsteuer» (Art. 45 MWSTG) |
| UID | Wird **gratis und automatisch** vergeben, sobald die AHV-Ausgleichskasse (oder Handelsregister, MWST) das Unternehmen dem BFS meldet; Mitteilung per Brief. Nachsehen: uid.admin.ch → «Suche nach Einzelunternehmen». Pinterest verlangt für Schweizer Firmen eine UID (ohne sie kein Anzeigenkonto). | BFS «Unternehmens-Identifikationsnummer»; Pinterest-Hilfe «MwSt.-ID» |
| Ausgleichskasse | Aufstellung der Einnahmen/Ausgaben bis **Fr 29.01.2027** (31.01. ist Sonntag). Der Betreiber sendet; die Sitzung schreibt nie an die Kasse. | Brief der Kasse (09.07.2026), Klickliste-Karte |

## Kalender (die Routinen unten feuern von selbst; der Monatslauf liest diese Tabelle und meldet alles in den nächsten 60 Tagen)

| Termin | Was | Wer |
|---|---|---|
| **am 4. jedes Monats, 08:47 Zürich** | Monatslauf (unten) | Sitzung (Routine «Buchhaltung: Monatslauf») |
| 02.01.2027 | Belege-Mappe für die Kasse bauen (Erinnerung `AK Bern: Belege-Mappe bauen`) | Sitzung |
| 05.01.2027 | AHV-Unterlagen vorbereiten (Erinnerung `AHV-Unterlagen bis 31.01.2027 vorbereiten`) | Sitzung |
| 25.01. / 28.01.2027 | Versand-Check und Aufstellung ab 01.01.2027 (zwei Erinnerungen) | Sitzung |
| **Fr 29.01.2027** | letzter Werktag: Aufstellung bei der Kasse einreichen | Betreiber |
| Jan–Feb 2027 | «Brief zur Steuererklärung» der Steuerverwaltung kommt: **Frist notieren**, ZPV-/Fall-Nummer und ID-Code sicher ablegen | Betreiber meldet «Brief da» |
| **Sa 15.05.2027 → Mo 17.05.2027** | Steuererklärung 2026 einreichen (selbständig), sonst vorher online Fristverlängerung (gratis bis 15.07.2027) | Betreiber |
| 20.05. / 20.08. / 20.11. | Ratenrechnungen Kanton und Gemeinde fällig, **sobald eine Rechnung vorliegt** | Betreiber (Zahlung) |
| 31.12. jedes Jahres | Stichtag: Kontostände (Bank, Kreditkarte, Zahlungsanbieter-Guthaben, Werbeguthaben) für die Aktivenliste | Betreiber liefert Auszüge in den Drive-Ordner «Eingang» |

## Monatslauf (Routine, am 4. des Monats; auch von Hand startbar)

Reihenfolge, alles lesend ausser der Ablage; Werkzeug ist **`tools/ak_bern_aufstellung.py`** (zuerst `--selbsttest`, Pflicht vor jedem Einsatz).

1. **Ort der Daten:** Drive-Ordner `LuxeStyle Buchhaltung` (Suche nach Titel) mit Unterordnern `Eingang` (Belege/Auszüge des Betreibers) und `<Jahr>` (Ergebnisse). Darin `extern_<Jahr>.json` = Ausgaben-Hauptbuch (Format im Kopf des Werkzeugs, `{"ausgaben":[…]}`). Fehlt die Datei: mit leerer Liste beginnen.
2. **Ausgaben nachführen, nur Neues** (Doppelte vermeiden: Schlüssel Datum + Anbieter + Betrag):
   - Werbekonten **lesend** (seit 21.12.2026 wie im Routine-Prompt: über HYPD Google Ads 7198263241 per `google_ads_run_gaql`, Microsoft 189309385 per `microsoft_ads_get_campaign_performance`, Meta act_1009159934884793 per `meta_insights`; TikTok Ads 7691398659300179974 direkt per `report_integrated_get`; die Metricool-Markenübersicht «Kampagnen» als zweiter Weg; **Opus Growth ist gesperrt, nicht aufrufen**; Pinterest nur nach Betreiber-Auskunft): Kosten und Einzahlungen des Vormonats; Beleg = Rechnung/Zahlungsbestätigung der Plattform im Postfach, sonst Zeile mit «Beleg fehlt».
   - Postfach: **Zoho `info@` zuerst, dann Gmail, Gmail IMMER mit Papierkorb (`includeTrash` / `in:anywhere`; Gmail leert ihn nach 30 Tagen, am 07.12.2026 lagen dort 19 CJ-Zahlungsmails; Geschäftsmails mit `untrash_thread` zurückholen)** — Rechnungen, Quittungen, Zahlungsbestätigungen seit dem letzten Lauf (Stichworte Rechnung, invoice, receipt, Quittung; Absender Shopify, Google, Microsoft, Meta, TikTok, Pinterest, Klaviyo, Metricool, Zoho, Hetzner, OpenSEO, Groq, Anthropic, Higgsfield …). Je Rechnung eine Zeile: Datum, Anbieter, Zweck, Betrag, Währung, Beleg (Betreff + Datum der Mail).
   - Drive `Eingang`: neue Dateien lesen (Kreditkarten-/Bankauszug, PDF-Rechnungen); Posten daraus abgleichen, Fehlendes nachtragen, Verarbeitetes nicht erneut zählen.
   - CJ-Wareneinkäufe: Das Werkzeug liest von sich aus nur Aufträge «LX…» aus der CJ-Standardliste und übersieht Nummern mit «#» und CJ-Erstattungen (Dezember 2026: 8 von 41 Aufträgen, USD 188.78, dazu 3 Erstattungen USD 70.16). Darum mit `--ohne-cj` bauen und die CJ-Zeilen aus dem Hauptbuch `extern_<Jahr>.json` fortschreiben (neue bezahlte Aufträge über `shopping/order/getOrderDetail` je Auftrag, Zahlungsdatum UTC → Schweizer Zeit, Erstattungen aus den CJ-Mails «Refund …» als Minuszeile). Weitere Lieferanten: **Fortura AG** (Rechnungen per Mail an info@, PDF-Anhang), **Printful** (`PRINTFUL_API_KEY`/`PRINTFUL_STORE_ID`, GET /orders, nur `costs` und Artikel, nie die Empfängerdaten). Währungen: das Werkzeug rechnet nur CHF und USD; EUR-Rechnungen vorher mit 0.94 in CHF umrechnen und in der Bemerkung vermerken.
3. **Aufstellung bauen:** `python3 tools/ak_bern_aufstellung.py --von <1. Januar des Jahres> --bis <letzter Tag des Vormonats> --ausgabe <Scratchpad>/Aufstellung_<JJJJ-MM>.xlsx --extern <Scratchpad>/extern_<Jahr>.json [--ohne-cj] [--kopf <JSON ausserhalb des Repos>]` (2026: ab Beginn der Selbständigkeit laut Brief der Kasse). Blätter: «Zusammenfassung» (Hochformat, 1 Seite), «Einnahmen», «Ausgaben», «Hinweise». `--kopf` (Schlüssel `name`, `adresse`, `ahv`, `ort`; Werte aus dem Brief der Kasse, Datei NIE im Repo) setzt den Briefkopf nur auf die «Zusammenfassung» und gehört nur in die Fassung an die Kasse; die interne Monatsablage braucht ihn nicht. `--vorlagen` (gelbe «von dir zu ergänzen»-Zeilen) gibt es nur für eine Arbeitsfassung, für die Kasse nie. Optionale Schlüssel je Ausgabe in der extern-Datei: `anbieter` (sonst Text der Beschreibung bis zum ersten « – » oder Komma) und `betrag_chf` (bei USD der laut Quittung belastete Frankenbetrag; steht dann fest in «Betrag CHF», sonst gilt der Kurs der Annahmen). Beschreibung, Beleg und Bemerkung in ganzen, ruhigen Sätzen schreiben, ohne «gemessen», «→», UTC, Mail, Balance Due; das Werkzeug warnt auf stderr (ohne Zelleninhalt) und warnt auch, wenn keine Ausgabe der Kategorie «Ware» da ist. Das Werkzeug rechnet Einnahmen (Eigenbestellungen und unbezahlte Aufträge ausgeschlossen, Erstattungen getrennt), prüft die Formeln mit LibreOffice und nennt die Summen.
4. **Ablegen** (NIE ins Repo): `<Jahr>/Aufstellung_<JJJJ-MM>.xlsx` und `<Jahr>/extern_<Jahr>.json` in Drive (`create_file`, bei der Excel-Datei `disableConversionToGoogleType: true` und Datei-Verweis `sha256:<Prüfsumme>:<Pfad>`); das Hauptbuch mit `update_file` ersetzen, sonst unter neuem Namen mit Datum.
5. **Schwellen und Fristen prüfen**, nur melden, was zutrifft:
   - Jahresumsatz bisher gegen CHF 100'000 (Meldung ab CHF 50'000, dringend ab CHF 80'000; **Eigenbestellungen zählen nicht, Umsatz = bezahlt minus erstattet, brutto**).
   - Bezugsteuer: Summe der Auslandsdienste im Kalenderjahr (Werbung, Software) gegen CHF 5'000 / CHF 10'000.
   - Termine aus der Kalender-Tabelle in den nächsten 60 Tagen; fehlende Belege (Zahl der Zeilen «Beleg fehlt»).
6. **Meldung höchstens 2 Zeilen** an den Betreiber: Ergebnis (Einnahmen/Ausgaben/Ergebnis seit Jahresbeginn) nur wenn er fragt; sonst nur, **was er tun muss** (Auszug in `Eingang` legen, Beleg nachreichen, Frist). Betreiber-Karte in der Klickliste nur, wenn eine Handlung offen bleibt. Eine Zeile ins Journal.

## Ausgleichskasse: fertiger Entwurf und Nachlieferung (Betreiber 07.12.2026: «exel tabelle schon einreichen», «ich will nur bestätigen oder senden»)

Regel (Skill `fertiger-entwurf`): Die Sitzung bereitet ALLES vor; der Betreiber schreibt nur «senden» (dann `send_message` mit der `draftId`) oder tippt in Gmail auf «Senden». Gesendet wird nie ohne sein Wort.

- **Erstentwurf (08.12.2026, gebaut):** Gmail-Entwurf an `tr3@akbern.ch` (Team Region 3, Frau Schluchter), Betreff «Ihr Schreiben vom 09.07.2026 (Selbständigerwerbende): Unterlagen und UID-Meldung», fertig mit Name, Adresse und AHV-Nummer (**nur im Entwurf**, nie im Repo), Menschen-Ton, ohne abannews, mit Hinweis auf Nebenerwerb, Bitte um UID-Meldung und Anmeldebestätigung (BFS-Ticket 982485). Anhänge (zusammen 4,9 MB): Excel «Aufstellung_Einnahmen_Ausgaben_LuxeStyle_CH_2026-06-10_bis_2026-12-08.xlsx» (`tools/ak_bern_aufstellung.py --kopf <Datei ausserhalb des Repos> --ohne-cj --extern extern_2026.json`, danach mit LibreOffice neu gespeichert, damit Vorschauen die Werte zeigen) + `01_Kundenquittungen.pdf` (`tools/ak_bern_quittung.py`), `02_Lieferantenbelege.pdf` (Fortura-Rechnungen, CJ- und Printful-Auszüge, CJ-Zahlungsmails, CJ-Prime-Plan), `03_Auslagenbelege.pdf`, `04_Werbematerial.pdf`; jede PDF mit Verzeichnisseite, die Spalte «Beleg» im Excel nennt Datei und Seite. Ablage der Kopie und des Hauptbuchs: Drive `LuxeStyle Buchhaltung/2026/Ausgleichskasse_2026-12-08 …` und `extern_2026.json`.
- **Regeln aus dem Bau:** Zeitraum genau wie von der Kasse verlangt (10.06.–Stand); Ausgaben VOR dem Beginn (3 Stück, CHF 217.15) stehen in `extern_2026_vorlauf_vor_10-06.json`, nicht in der Aufstellung (der Betreiber entscheidet, ob Vorlaufkosten in die Steuererklärung gehören). Dritte (Endkundin/-kunde auf Lieferantenrechnungen) werden als Raster-PDF geschwärzt, sonst gibt es nur K-Nummern. Belege mit unklarer Zugehörigkeit (anderer Shop, anderes Etsy-Konto) bleiben draussen. Stripe-Originale (private Mailadresse, Karten-Endziffern) gehen unverändert an die Kasse. Keine Domain-Namen im Mailtext (der Gmail-Entwurf macht daraus einen Google-Link). Anhänge eines Entwurfs prüft `download_gmail_attachment` mit der `messageId` des Entwurfs (ohne `attachmentId`: listet Name und Grösse), nie `get_draft` mit RAW.
- **Offen für die Januar-Nachlieferung:** BigBuy-Wallet (EUR 1'000 Einzahlung und Auszahlung, Verbrauch klären); ChatGPT-Pro-Belege (Google Play, Abo bis 17.11.); 34 von 41 CJ-Aufträgen ohne Einzelauszug (auf Verlangen); Printful-Rechnungen aus dem Konto; Werbebelege des alten TikTok-Kontos und Meta; Bestellbelege für Oktober (das Quittungs-Werkzeug lehnt Bestellungen mit Bestell-Rabatt ohne Positionsrabatt ab — erst erweitern).
- **Nachlieferung Januar** (Erinnerungen 02.01. «Belege-Mappe bauen», 05.01., 25.01., 28.01.): vollständige Aufstellung 10.06.–31.12.2026 und die Aufstellung ab 01.01.2027 (Stand Ende Januar) mit `tools/ak_bern_aufstellung.py`, fehlende Belege aus Postfach und Drive «Eingang»; dazu ein **zweiter FERTIGER Entwurf** als Antwort in derselben Konversation, Push, Meldung höchstens 3 Zeilen («Entwurf fertig, schreib «senden»»). Letzter Versandtag **Fr 29.01.2027**.
- **Antwort der Kasse** (Zoho zuerst, dann Gmail): lesen, Antwortentwurf fertig machen (gleiche Regeln); sobald die Kasse die Anmeldebestätigung schickt, geht sie als fertiger Entwurf an `uid@bfs.admin.ch` («Ticket 982485 – Anmeldebestätigung Ausgleichskasse»). Die UID kommt dann per Brief vom BFS; erst dann Pinterest-Anzeigenkonto (verlangt eine UID).
- **Nicht erwähnen:** abannews; keine Berufsbezeichnung; keine Beträge oder Gewinn-/Verlust-Behauptungen ausserhalb der Aufstellung.

## Was nur der Betreiber liefert

- **Einmal im Monat (5 Minuten):** Kreditkarten- und Bankauszug des Vormonats sowie PDF-Rechnungen, die nicht per Mail kamen, in den Drive-Ordner `Eingang` legen (Handy: Drive-App → Ordner → «+» → «Hochladen»). Ohne Auszug bleibt «nur aus dem Auszug bekannt» (z. B. Karten-Abos) als leere Zeile stehen.
- **Einmal im Jahr:** Privatentnahmen und -einlagen (was aus dem Geschäft privat bezogen oder privat ins Geschäft bezahlt wurde) und die Kontostände per 31.12.
- **Einreichen:** Aufstellung bei der Ausgleichskasse (Januar), Steuererklärung im Frühling. Beides macht nur er.

## Grenzen

Nichts bezahlen, nichts bei Behörden einreichen oder dort schreiben, keine Kundenmails, keine Zahlen erfinden («nicht gemessen» ist erlaubt). Jede Zeile hat einen Beleg oder trägt «Beleg fehlt».
Änderungen an dieser Regel gehören hierher; die Routine liest dieses Dokument frisch bei jedem Lauf.

## Belege Eldris, Dezember 2026 (vom Betreiber 22.12. geschickt; Original auch im Postfach, payments@eldris.ai 17. und 20.12.)
Monatslauf 04.01.2027: beide als Ausgabe 17.12.2026 in `extern_2026.json` prüfen (keine Umsatzsteuer ausgewiesen, Aussteller EldrisAi OÜ, Estland → zählt zur Bezugsteuer-Schwelle).
| Rechnung | Betrag | Wofür |
|---|---|---|
| EPR-INV-EYBG7U9Y-20261217 | EUR 235.00 | Verpackung DE, jährlich; Portal: Abdeckung bis 31.12.2027 (Rechnung nennt 17.12.2027) |
| YPNJRVER-0200 | GBP 234.95 | GPSR DE: einmalig 195.00 + erster Monat 39.95; danach 39.95/Monat ab 17.01.2027, jederzeit auf Periodenende kündbar |
