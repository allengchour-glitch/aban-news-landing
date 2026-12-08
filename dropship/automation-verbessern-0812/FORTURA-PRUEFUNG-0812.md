# Fortura-Bestellkette: Befunde des Betriebs-Prüfers (08.12.2026, Workflow wf_4cb29a16-89e, Prüfer «betrieb»)

Urteil **bedingt**: Die Änderung an der Anlass-Wache fasst Engine und XML nicht an; mit geschlossenem Tor sieht die Kundschaft kein Datum. Die Kette ist sauber gehärtet
(Selbsttests grün: `fortura_xml` 28/28, Engine 109/109, Anlass-Wache OK), hat aber erst **zwei Echtfälle** (#1027 storniert, #1031) und trägt Weihnachten nur mit R1–R5.
Vollbericht: `…/subagents/workflows/wf_4cb29a16-89e/journal.jsonl` (die dritte `result`-Zeile).

## Messwerte
- **Takt:** Aufseher ruft `engine_keepalive.sh` alle 20–23 min (368 Läufe im Log, längste Lücke 69 min) + Stundenroutine :07 + Start-Hook. Hetzner-Timer: kein Lebenszeichen seit 16.10., Agent seit 03.11.
- **Ungünstigster Fall (22.12. 23:50 Ortszeit):** Abholung ≤ ~70 min, XML in `/home/ORDERS` ~01:00 am 23.12., mit einem getöteten Lauf ~02:10; ein gesunder Lauf ~25 s (Feed 17 s, Login+Listen 4 s) → 10–11 h Puffer zu Forturas 12 Uhr. Engpass ist nicht die Zeit, sondern ob Fortura die Datei am selben Tag liest (#1031: nein) und ob Port 443 und Zugang stehen.
- **#1031 (einziger Beleg):** Upload 27.10. 23:56 Ortszeit, Fortura-`ORDER_DATE` 28.10., Lieferschein-Datei 30.10. 13:52, Lieferdatum 03.11. (Vorlage: Rüstdatum+1). Die Mailzusage der Geschäftsleitung (22.12.) gilt für Mail, nicht für die XML-Datei.
- **Echter Lieferschein:** Wurzel `Opacc.DESADV` (Vorlage `DELVRY`), UTF-8-BOM, `ORDER_DATE`, **leere `TRACKINGLIST`** — der Parser liest ihn, kein Test deckt ihn ab; **ohne Trackingnummer legt die Engine keine Sendung an → keine Versandmail an die Kundin.**
- **Geheimnisse:** Passwortwert in 0 von 15'506 Repo-Dateien, 3'907 /tmp-Dateien, 3 Git-Spitzen. Aber `fortura_xml.anmelden()` und `fortura_fetch_feed.sh:53` geben `passwd=` in der curl-Kommandozeile (ps-sichtbar) mit `-k`.
- Offene Fortura-Bestellungen heute: 0 (6 offene Shopify-Bestellungen, keine mit Fortura-SKU).

## Befunde
| # | Schwere | Befund | Empfehlung |
|---|---|---|---|
| F1 | hoch | **Kein Handy-Push, kein Totmannschalter für Fortura:** `betreiber_push.senden` rufen nur CJ-Motoren und `paket_waechter`, Fortura nie; der 45-min-Alarm «Ware ohne Bestellweg» nimmt Fortura aus (`cj_order_engine.py` ~354). Fehler stehen nur als Chatzeile der Stundenroutine, nachts liest das niemand. | **R1** Push bei «bereit»/«xml-unterwegs» > 45 min, nicht-lagernd, Zugang weg/abgelehnt, kein Lieferschein bis 23.12. 10 Uhr; Herzschlag nach 3 h ohne Lauf |
| F2 | hoch | Einziger Beleg (#1031) widerspricht Tagesversand; das Tor schützt nur Text, `hinweis_fenster(fest)` steuert Sortierung/Band schon bis 22.12. | **R2** Probebestellung 14.–16.12. mit Umlaut-Adresse (Betreiber bestellt normal im Shop, ~CHF 20–30), messen Upload → `ORDER_DATE` → Lieferschein → Tracking → Zustellung; `zusage_bis` nur mit offenem Tor/`frei` (siehe Anlass-Arbeitsliste) |
| F3 | hoch | Zugang: Fortura nennt SFTP:22 (Sandkasten sperrt Port 22), 443 war 03.–08.12. tot, keine schriftliche Zusage im Repo; Passwortdatei nur in /tmp; Env-Passwort ist das ALTE | **R3** Hinweismail an Fortura je Bestellung (nur mit Entscheid des Betreibers: ausgehende Lieferanten-Mail) · **R5** Wiederherstellungs-Schritt in den Stundenlauf + Push bei «🔑»-Zeile |
| F4 | mittel | Zeitbudget kleiner als die Summe der Timeouts: `engine_keepalive.sh:~680` `timeout 120`, Feed bis 80 s, Upload `--max-time 300`; ein Kill nach «xml-unterwegs» wird nie automatisch wiederholt; `success:false` (Synology 119, 5× im Log) gilt als «unklar»; 3 Timeouts in 757 Läufen | **R4** `timeout 240`, Feed 30 s, Upload 60 s, JSON-Fehler/`success:false` zurück auf «bereit» |
| F5 | mittel | Alarm «kein Lieferschein» erst nach 24 Werktags-Stunden (Engine ~392): am 23.12. nach 12 Uhr zu spät, im Normalfall (#1031 ≈ 62 h) Dauerwarnung; ohne Trackingnummer keine Sendung/Mail | R1 (Schwelle 23.12. 10 Uhr) + R4 (Sendung auch ohne Nummer anlegen) |
| F6 | mittel | **Doppelbestellung bei zweitem Rechner:** Sperre gilt je Rechner, kein Hostname-Schutz am Aufruf (`engine_keepalive.sh:~680`); der Server lädt `secrets.env` mit `FORTURA_FTP_*`. Belebt der Betreiber den Hetzner-Agenten (#131), führen zwei Ledger-Kopien denselben Auftrag (doppelte Ware!) | **R4** Engine bei Hostname `ubuntu-4gb-*` beenden, bis ein Shopify-Marker existiert |
| F7 | niedrig | Passwort in der curl-Kommandozeile, TLS-Prüfung aus (`-k`) | `curl -K -` wie `fortura_zugang._curl_stdin` |
| F8 | niedrig | Tests bilden die echte Lieferschein-Form nicht ab; Emoji im Namen geht durch, Steuerzeichen/Land LI blocken | anonymisiertes Fixture, Latin-1-Zeichenprüfung, Warnzeile für LI |
| F9 | (behoben 08.12.) | Fehlender Zugang wurde als «Server nicht erreichbar … dropship/FORTURA-ZUGAN» (auf 90 Zeichen gekürzt) gemeldet | `stufe2` meldet «⚠️ FORTURA-XML: FORTURA-ZUGANG WEG … Wiederherstellung: …» ungekürzt (Commit 08.12.) |

## Nicht automatisch (Betreiber-Entscheid)
- **R2** die Probebestellung zahlt der Betreiber (normaler Kauf im Shop, Ware kommt zu ihm) — Karte auf der Klickliste um den 12./13.12.
- **R3** Mail an den Lieferanten je Bestellung ist ausgehende Kommunikation → nur als fertiger Entwurf/Entscheid, nicht automatisch.
