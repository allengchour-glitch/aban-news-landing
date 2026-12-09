# Fortura-Mail (ich_jetzt «fortura» + «fortura_bazar_frage») — 06.12.2026

**Ergebnis: GESENDET, genau einmal, ALS info@luxestyle.ch, über den Zoho-Konnektor (`ZohoMail_reply_to_mail`).**

## Sendung
- Zeitpunkt: 2026-12-06 22:54:16 UTC (Header `Date: Sun, 06 Dec 2026 23:54:16 +0100`; Zoho-Eingang im Gesendet-Ordner 22:54:17 UTC)
- Zoho-messageId: `1796597657236001200` (Thread `1791232377942014400`, geantwortet auf Papinis Mail `1793355462496004201`)
- Message-ID-Header: `<1a24d90ad58.10ca15ff761714.7198500914199807589@luxestyle.ch>`
- Betreff: «Re: AW: AW: Bestellungen per Datei – LuxeStyle (Kundennr. 544341)» (Gedankenstrich U+2013 wie im Thread)
- Von: info@luxestyle.ch (Header ohne Anzeigenamen) · An: rpapini@fortura.ch · Cc: info@fortura.ch
- plaintext, UTF-8, ohne zitierten Originaltext, ohne Signatur; In-Reply-To/References zeigen auf die Papini-Kette (Threading intakt)
- Text wortgleich zum Auftrag (Punkt 1 Server webtransfer + Punkt 2 Bestand Fortura/Bazar), nach dem Senden aus dem Gesendet-Ordner zurückgelesen: identisch
- Kein zweites Senden, kein Retry. Gesendet-Ordner zeigt genau EINE neue Mail (die Mails vom 30.10. standen doppelt, weil sie über Gmail-API + Zoho-SMTP liefen; diese hier nicht)

## Vorprüfungen (vor dem Senden)
**1a Erreichbarkeit (22:50 und 22:52 UTC):** `https://webtransfer.fortura.ch/` → Code 000, curl-Exit 35. Proxy-Tunnel (CONNECT) steht, dann bricht der TLS-Handshake mit «Connection reset by peer» ab. Port 80 liefert vom Proxy 503 («upstream connect error … remote connection failure»), also auch dort keine Antwort des Servers. `www.fortura.ch` → 301 (normal). DNS: webtransfer → 31.11.2.166, www → 194.209.95.226. → Server weiter unerreichbar, **Punkt 1 blieb im Text**.

**1b Frischer Thread:** Suche nach fortura.ch in Absender/An/Cc über alle Ordner inkl. Spam/Papierkorb (hasMoreResults = false) plus Gegenprobe über die jüngsten 40 Posteingangs- und 25 Gesendet-Mails. Entwürfe und Postausgang leer. Seit dem 30.10. gibt es **eine** neue Fortura-Mail:
- «Rechnung zum Auftrag 1051158», 02.11.2026 ca. 11:31 UTC, von info@fortura.ch an info@luxestyle.ch, Standardtext («In der Anlage finden Sie die Rechnung …»), Anhang `Rechnung-1051158_30102026.PDF` (215'764 Byte, nicht geöffnet). Keine Frage, nichts zu Server, Bestand oder Tracking → ändert den Mailtext nicht. Betrag/Fälligkeit stehen schon in `dropship/BETREIBER-ANLEITUNG-0612.md` (CHF 24.30, fällig 09.11., Zahlstand nicht belegt).
- Sonst nur die bekannten: Papini 30.10. 10:17 UTC, unsere Antwort 30.10. 10:42 UTC, Storno LX1027 (Gertsch, 20.10.), ältere Mails Juli/Oktober.
- Keine Fortura-Mail zu DPD-Sendungsnummer LX1031 seit unserer Bitte vom 30.10.

**1c Papinis Mail 30.10.:** Absender rpapini@fortura.ch, Anrede «Herr Papini» (Roberto Papini, Vorsitz Geschäftsleitung), Betreff «AW: AW: Bestellungen per Datei – LuxeStyle (Kundennr. 544341)», er bat selbst: «melden Sie uns die nächste Bestellung an info@fortura.ch» → Cc korrekt.

## Auffälligkeiten
- Header-Absender ist nur `info@luxestyle.ch`, ohne Anzeigenamen (in Zoho ist als Name «alleng chour» hinterlegt; die Gmail-Antworten vom 30.10. liefen als «LuxeStyle»). Herr Papini sieht also nur die Adresse.
- Offen aus dem Oktober, nicht Teil dieser Mail: DPD-Nummer zu LX1031 nie gemeldet; Rechnung 1051158 (CHF 24.30) Zahlstand offen (Betreiber-Anleitung).
- Auf eine Antwort von Fortura wird nicht automatisch gewartet; sie landet im Zoho-Posteingang (Mail-Check zuerst Zoho).

## Antwort (Nachtrag 09.12.2026)
- Papini antwortete am 07.12. 08:16 UTC (Zoho 1796631385625014000) und 09:02 UTC (1796634135819004200). **Frage 2 (Bazar): «Sie erhalten Artikel ausschliesslich aus dem Bestand Fortura»** → Bazar wird NICHT geliefert; `dropship/_fortura_hygiene_pause.txt` am 09.12. gelöscht (war seit 27.10. abgelaufen). Frage 1 (Server): Gerät nach Angriff ersetzt, neue Zugangsdaten per Mail (nicht ins Repo); https läuft wieder (09.12. HTTP 200). Bestellschluss: bis 23.12. 12:00 verpackt am selben Tag, Empfehlung 22.12. bestellt = 24.12. geliefert.
