# Gegenlesung «google ads pimp / mehr besucher» (05.12.2026, Paket `dropship/GOOGLE-ADS-PAKET-0512.md`)

**⚠️ NICHT UNABHÄNGIG.** Der Sparmodus (CLAUDE.md, 22.10.2026: keine Workflows, Spähtrupps, Unteragenten) gilt weiter; der Workflow-Aufruf dieser Sitzung wurde vom Berechtigungsfilter abgelehnt und nicht umgangen. Diese Gegenlesung ist darum eine **Selbstprüfung derselben Sitzung**. Sie trägt jede zählbare Regel als Code (`tools/ads_paket_pruefen.py`, im Selbsttest je Regel ein Fall, in dem nur sie entscheidet) und führt den Rest als Checkliste. Ein zweiter Kopf (Sparmodus aufheben oder PC-Sitzung) bleibt ein offener Wunsch; Funde unten sind darum eher zu knapp als zu gross.

## A. Mechanisch (Läufe vom 05.12.2026)

- `python3 tools/ads_paket_pruefen.py --selbsttest`: ALLES OK (24 Fälle: Länge, Doppelung, «!», Swiss/Schweizer, Superlativ, «kostenlos», «garantiert», Gesundheitswort, Sie-Form, SCHREIEN, falsche Lieferfrist, Gratisversand ohne «nach Rabatt»/ohne Schwelle, Selbst-Sperre ganzes Wort und Mehrwort, Teilwort ohne Treffer, Zahl der Texte, Paket enthält/enthält nicht, echte Datei).
- `python3 tools/ads_paket_pruefen.py --paket dropship/GOOGLE-ADS-PAKET-0512.md`: TOR-OK — alle 15 Überschriften und 4 Beschreibungen stehen wörtlich im Paket; kein Ausschlusswort steckt als ganze Wortfolge in einem der 28 aktiven Keywords.
- `python3 tools/ads_kandidaten.py --selbsttest` und `python3 tools/ads_artikel_ids.py --selbsttest`: ALLES OK (je Schutzbedingung ein Fall + Unsinn-Filter live); `--pruefen`: TOR-OK, 87 IDs aus 24 Produkten frisch gegen den Shop gelesen, dazu je Produkt ein CJ-«ok» von höchstens 3 Tagen (`cj_urteil.tsv`).
- `python3 tools/ads_bild_ocr.py --selbsttest`: ALLES OK (liest ein künstliches «ROLEX SWISS»); 200 Hauptbilder gelesen, 1 Treffer (NIBOSI «SWISS BRAND»), ersetzt.

## B. Richtlinien und Recht — Befund und Stand

| # | Prüfpunkt | Befund | Stand |
|---|---|---|---|
| 1 | Google «Irreführende Darstellung»: Lieferzeit der Anzeige = Landeseite | Anzeigen nennen «meist 10–20 Werktage», «vor Weihnachten nicht garantiert», «Lieferzeit bei jedem Artikel»; der Weihnachts-Hinweis im Shop gilt seit 26.11., Kipptag 09.12. | EINGEARBEITET (Texte, Stopp am Kipptag) |
| 2 | Google «Gefälschte Waren»: Markenschrift auf Bildern | In der ersten Liste trugen Zubehör-Uhren «CHANEL» auf Apple-Watch-Zifferblättern; Regeln `UHR_WORT` + `FREMDMARKE`, dann Bildlesung aller 200 | EINGEARBEITET |
| 2b | dasselbe, Rest | Die Texterkennung liest kleine Zifferblattschrift nicht verlässlich; «kein Treffer» heisst «nichts Grosses gelesen» | **OFFEN (Betreiber):** Sichtprobe der 24 Produkte vor dem Einschalten (Paket Abschnitt 3, Schritt 4) |
| 3 | Google «Personalisierte Werbung / Gesundheit», «Unzuverlässige Behauptungen» | Titel mit Puls, Blutdruck, Schlaf usw. ausgeschlossen (238 Produkte), Smartwatches vorerst ausgeschlossen (809) | EINGEARBEITET |
| 4 | Superlative, «garantiert», «100 %», «gratis» | Wortsperre im Prüfer; «nicht garantiert» ist die einzige erlaubte Form | EINGEARBEITET |
| 5 | Textform: Länge, keine «!» in Überschriften, keine Doppelungen, keine GROSSSCHREIBUNG | Prüfer, Mutationsprobe je Fall | EINGEARBEITET |
| 6 | UWG Art. 3 (Preis, Lieferfrist, Vergleiche) | Gratisversand nur als «ab CHF 50 nach Rabatt»; keine Preis-/Bestpreis-Aussage; Fristen nur «10–20 Werktage» und «30 Tage Rückgabe» | EINGEARBEITET |
| 7 | Swissness (Markenschutzgesetz Art. 47 ff., Uhrenverordnung) | Kein «Swiss»/«Schweizer» in Texten; die alte Überschrift «LuxeStyle – Schweizer Shop» ist entfernt; das Bild mit «SWISS BRAND» ist ausgeschlossen | EINGEARBEITET |
| 8 | Du-Form (Hausregel) | Prüfer meldet «Sie/Ihr/Ihnen» | EINGEARBEITET |
| 9 | Selbst-Sperre durch Ausschlusswörter | Gegen die 28 aktiven Keywords geprüft; «family», «matching», «h&m» stehen nur in den 5 pausierten | EINGEARBEITET |
| 10 | Kauf-Erfassung | Wert war fest «1 USD», jetzt vom Tag; Kauf-Tag selbst nicht verifizierbar, Enhanced Conversions unbekannt, zwei YouTube-Aktionen primär | Wert EINGEARBEITET; Rest **OFFEN (Betreiber)**, Paket Abschnitt 2 |
| 11 | Kontingent-Falle «Etikett schreiben ändert das Produkt» (Aurora, 13.10.) | Keine Schreibvorgänge am Produkt, Artikel-IDs statt Etiketten | EINGEARBEITET |
| 12 | Autopilot-Region «Alle Regionen» gegen «Schweiz» (02.12.) | Abweichung im Screenshot; Wirkung unbelegt | **OFFEN (Betreiber)**, Paket Abschnitt 8 |
| 13 | Gratis-Aufrufe des Connectors | 14 von 15 verbraucht (die Antworten zeigten 13, der Zähler hinkt um eins nach; erst `get_connections_status` zeigte es); 1 Aufruf für das Pausieren am 09.12. reserviert, Zurücklesen per Änderungsverlauf (Betreiber) | EINGEARBEITET (Zahl korrigiert 05.12. ~19:00 UTC) |
| 14 | Datenschutz (nDSG) bei Enhanced Conversions | Sie senden gehashte Kundendaten; Cookie-Banner existiert, Einwilligungsweg nicht geprüft | **OFFEN: nicht geprüft** — bleibt aus, bis geprüft |
| 15 | Ware, die der Lieferant nicht mehr führt | 2 der 24 Uhren der ersten Liste waren bei CJ ausgelistet (1602002), im Shop aktiv; die Wächter-Ledger kannten sie als «ok» (einmalige Prüfung) | EINGEARBEITET (CJ-Tor in `ads_artikel_ids.py`, beide Uhren im Shop auf Entwurf) |
| 16 | UWG Art. 3 / Google «Irreführende Darstellung»: Wasseraussage im Titel ohne Beleg | 4 Uhren versprachen «wasserdicht» (Titel oder Text); das CJ-Datenblatt nennt keine Wasserangabe, «Waterproof» steht nur im CJ-Produktnamen | EINGEARBEITET (Wasser-Tor: unbelegt oder gegen CJ → nicht in die Liste); die vier Seiten selbst unverändert: **OFFEN (Betreiber)**, siehe `CJ-DETAILS-VERGLEICH-0512.md` §6 |

## C. Rechnung aus den Rohdaten gegengerechnet

- Pyjama: 0.49 ÷ 7.46 = 6.57 % nötige Kaufquote; Shop 12 ÷ 1'328 = 0.90 %; ein Kauf kostet 0.49 ÷ 0.009 = CHF 54 und verliert CHF 47.
- Uhren-Test: 0.30 ÷ 16.62 = 1.80 %; bei 0.90 % kostet ein Kauf CHF 33.30 (Verlust CHF 16.70), bei 2.5 % CHF 12 (Gewinn CHF 4.60).
- Anzeigen-Anteil: 32 ÷ 1'328 = 2.4 % der Sitzungen; Bestellungen seit 01.10.: 9 + 7 + 14 = 30, Anzeigen 0.
- **Abweichung benannt:** der Suchbegriff-Bericht des Connectors zeigt 17 Klicks und CHF 8.38, der Leistungsbericht 24 Klicks und CHF 11.87 (anderer Zwischenspeicher-Zeitraum); verwendet ist der Leistungsbericht.
- Klickpreis 0.30 und Tagesbudget CHF 5 sind **Setzungen**, keine Messung.

## D. Offene Funde (benannt, nicht still gestrichen)

1. Texterkennung ist kein Ersatz für eine Sichtprobe (Zeile 2b).
2. Keine unabhängige Zweitlesung (Sparmodus); die Selbstprüfung kann blinde Flecken der eigenen Sitzung nicht sehen.
3. Das Werkzeug zeigt das Tagesbudget der Pyjama-Kampagne als 0.00, die Ausgabe liegt stabil bei CHF 2.46–2.49: Anzeigefehler vermutet, nicht belegt.
4. Die fünf Änderungen am Konto sind nicht zurückgelesen (nur noch 1 Gratis-Aufruf); jede Schreibantwort bestätigte ihre Änderung, das Zurücklesen macht der Betreiber im Änderungsverlauf.
