# Späher «aufseher-rauschen» (08.12.2026, gemessen 06:50–07:12 UTC)

Auftrag: Was meldet der Aufseher dauerhaft, was davon ist Defekt, Rauschen, nur Betreiber, abgelaufen? Nur gemessen, nichts geändert, keine CJ-Aufrufe.
Messbasis: 7 volle Keepalive-Ausgaben von heute (01:08, 03:07, 04:10, 04:17, 05:51, 06:07; 02:08 vom Container-Neustart um ≈ 02:09 abgeschnitten, uptime 4:51) + `keepalive_run.out` vom 06.12.; Quellcode `engine_keepalive.sh`, `betreiber_ampel.py`; Logs `/tmp/*.log` (6 h); Routinen per get_trigger.

## 1. Rauschen in Zahlen (Lauf 06:07)
| Messwert | Wert |
|---|---|
| Ausgabe je Lauf | 39 Zeilen, 8'534 Byte |
| «BRAUCHT DICH»-Sammelzeile | 3'468 Byte = 40 % der Ausgabe, 32 Teilposten (≈ 16 Themen) |
| Gleich zur Vorstunde (05:51 → 06:07) | 26 von 39 Zeilen wortgleich; BRAUCHT-Posten 30 von 32 wortgleich, 32 von 32 bis auf Ziffern |
| Unverändert (bis auf Ziffern) in allen 5 Läufen 03:07–06:07 | 32 von 38 Zeilen ausserhalb von BRAUCHT, 31 von 32 BRAUCHT-Posten |
| Server-Kette (4 Posten, 1 Ursache) | 1'194 Byte = 34 % der BRAUCHT-Zeile |
| Zeilen mit ⚠️ am Zeilenanfang | 2 (HAUPTBILD-NEU, CJ-QUEUE) — beide selbst Rauschen/selbstheilend |
Einordnung (nicht Messung): ≈ 31 von 39 Zeilen (≈ 79 %) und ≈ 28 von 32 Posten tragen keine Information, die sich in 3 h änderte oder zum Handeln führt. Dagegen erscheint ein echter Alarm (REEL-KADENZ, s. F6) ohne ⚠️.

## 2. Befunde (Wirkung hoch → niedrig)
**F1 Sammelzeile entrauschen (hoch).** `betreiber_ampel.py main()` (≈ Z. 2005–2031) druckt alle 62 Prüfungen in EINER Zeile, jede Stunde komplett. Fix: Zustandsspeicher (z. B. `/tmp/_ampel_gesehen.json`); unveränderte Dauerposten nur 1×/24 h voll, dazwischen Zählzeile «+N bekannte Dauerposten (`--alle`)»; NEUE oder gekippte (ℹ️→⚠️) Posten sofort voll. Schutz bleibt: Prüfungen laufen unverändert, `--alle` zeigt alles. Gegenprobe: Byte/Lauf < 3'500; Attrappe mit neuem ⚠️-Posten erscheint im nächsten Lauf.

**F2 Vier Tagesbudgets sind vor 06:00 UTC leer, die Wächter melden danach ~18 h Mangel in Einzelzeilen.** CJ-Punkte leer ab ≈ 04:05 (CJ-RESET «Topf zuletzt leer ab 04:05»; Runner-Log 06:58 «Insufficient API points. Used today: 121010, Remaining: 0»), Kimi $1.00/$1.00 zwischen 03:13 und 04:10, Gemini-Guthaben leer ab 05:49 (KI-Guthaben-Posten), Groq 429 (F12). Fix: EINE Zeile «BUDGETS: CJ leer seit 04:05 · Kimi Deckel · Gemini leer seit 05:49 · Groq am Limit — Reset 00:00 UTC» und abgeleitete Zeilen (CJ-QUEUE, cj_queue_runner-«neu gestartet», KIMI-TEXT, KI-Guthaben) in der Leerphase auf ℹ️ senken. Gegenprobe: zwischen 04:05 und 00:00 UTC kein ⚠️ aus Budgetmangel; nach Reset normal.

**F3 «kosten_neu_runner neu gestartet» in 8 von 8 Läufen — Dauer-Fehlalarm.** `/tmp/kosten_neu_runner.log`: 462 Starts «Start durch engine_keepalive» (79 am 07.12., 32 am 08.12. bis 07:00), jeder endet sofort mit «FERTIG: alle 53604 Produkte versucht, 53324 neu gerechnet», Log 540 KB. `engine_keepalive.sh` Z. 556–561 (Startliste) hat keine FERTIG-Prüfung; der Kommentar dort sagt selbst «ein Neustart nach FERTIG endet sofort wieder». ACHTUNG: `/tmp/kosten_neu_fertig.txt` ist die Arbeitsliste (kosten_neu_runner.sh Z. 29), KEINE Fertigmarke. Fix: Tagesstempel wie Schritt 3e (`/tmp/_kosten_neu_$(date -u +%F).stamp`) oder Log-Endzeile «FERTIG: alle» prüfen. Gegenprobe: Zeile fehlt, Starts/Tag ≤ 1.

**F4 CJ-QUEUE leer (⚠️) und «cj_queue_runner neu gestartet» (4 von 4 Läufen seit 04:10).** Gemessen: `automation/cj_search_queue.txt` 1140 Zeilen = 844 `#done` + 223 `#ohne-treffer` + 0 `search:`; 55 offen um 01:08, 0 spätestens 03:07 (≥ 27 Aufträge/h); Datei zuletzt 02:41. Runner-Log: «QUEUE LEER → Kategorie-Fill-ROTATION», danach «Insufficient API points … RC=3 — Punkte weg? Stop.» — jeder Start endet in < 1 min. Die Zeile hat ab Topf-leer (04:05) bis 00:00 keine Wirkung (eine volle Queue importiert ohne Punkte nichts). Auffüllen (nur beschreiben, nicht ausgeführt, kein CJ-Aufruf nötig): Begriffe sammeln (Workflow `cj-queue`: Trends/Lücken/Saison) → JSON `[{"term","kategorie","frist","prio","grund"}]` → `python3 automation/queue_auffuellen.py liste.json` (Trockenlauf, Bericht) → `… --schreiben` (hängt `search:`-Zeilen ans Ende; Filter: Dubletten gegen #done/#ohne-treffer (120 T), Sperrklassen Klingen/Kostüm/Lizenz/Nahrung/Kosmetik/Wirkversprechen/Erotik/Akku/Desinfektion/Vape, 2–6 englische Wörter, ≤ 12 je Kategorie, ≤ 200 gesamt) → `--selbsttest` → commit/push. Bedarf ≈ 650 Begriffe/Tag, der 200er-Deckel trägt ≈ 7 h → 1×/Tag nach 00:00 UTC auffüllen (Folgeaufgabe). Fix am Alarm: `queue_auffuellen.py zeile()` (Z. 193–203) ⚠️ nur wenn offen = 0 UND Topf nicht leer; `engine_keepalive.sh`-Startschleife: cj_queue_runner nicht starten, solange «Topf leer». Gegenprobe: Zeile «CJ-QUEUE: 200 offene», «QUEUE LEER» verschwindet aus dem Runner-Log.

**F5 ASSISTENT-Zeile = veraltete Prüf-Erwartung (kleiner echter Defekt).** `lux_assistent.py` Z. 37 erwartet wörtlich «7–14 Werktage» in SHIPPING_POLICY; die Zeile steht in allen 6 vollen Läufen heute, am 06.12. nicht. Ursache (aus CLAUDE.md/Journal 07.12., nicht selbst gegen Live-Text gemessen): Druck-Lieferzeit wurde zu «7–14 oder 10–20 Werktage» umformuliert. Fix: FAKTEN Z. 37, `pol_ok` Z. 253 und Mutationsprobe Z. 263 auf die neue Wendung; zugleich prüfen, ob die Assistenten-Antwort (Theme-Datei; Live-Datei + Backup vor Änderung) dieselbe Doppelangabe nennt. Gegenprobe: `python3 automation/lux_assistent.py --selbsttest` grün, Zeile weg.

**F6 Alarm ohne ⚠️: REEL-KADENZ.** YouTube-Shorts 23.6 h (01:08) → 25.4 h (03:07) → 26.4 h (04:10) → 26.3 h (04:17) bei Takt 8 h (Schwelle 1,5× = 12 h), vier Läufe lang als schlichte Zeile gedruckt; weg ab 05:51; REEL-VORRAT meldet um 06:07 «✓» bei «24 h gepostet 6 von 9 (youtube 1)». Quelle: `reel_kadenz_wache.py` Z. 366 `print("REEL-KADENZ: …")` ohne Präfix; die Routine nennt «Kanal ohne Post seit > doppeltem Takt» einen Befund. Fix: Präfix «⚠️ » bei Befund (und ⚠️ erst ab 2× Takt, dazwischen ℹ️). Ursache der 26-h-Lücke (Plan «in 0.9 h» war da) gehört zum Social-Späher.

**F7 HAUPTBILD-NEU ⚠️ = selbstheilende Kapazitätsspitze.** ⚠️ nur um 05:51/06:07 («ungeprüft 159», 802–868 neue); Nachmessung 07:04 mit `hauptbild_neu_wache.py` (nur lesen): «950 neue, ungeprüft 28 ✓». Läufer lebt (Ledger 62'946 Zeilen, zuletzt 07:00:52); `engine_keepalive.sh` Z. 748 `CAP=80` je Lauf — der Log-Wert «noch ungeprüft: 80» ist der gedeckelte Wert, nicht der Rückstand; Schwelle max(5, 10 %) ≈ 87–95. Wirkung echt: 3–7 von 80 Hauptbildern je Lauf ersetzt. Fix: CAP 80 → 160 und ⚠️ erst, wenn zwei Läufe in Folge nicht fallen; Kosmetik «Ledger zuletzt vor -0.0 h» (negatives Alter). Gegenprobe: nach dem Reset-Schub (00:00–05:00) ungeprüft ≤ 87.

**F8 CJ-BESTANDSALTER ⚠️ «8 besuchte nie gültig geprüft».** Um 01:08 noch 0 (besucht 1005), ab 01:33 acht (besucht 1020) — 15 neu besuchte Produkte, 8 ohne Prüfweg; identisch in 6 von 6 Läufen (am 06.12.: 49). Ursache am Code: pid-Ware (`CJ-<19 Ziffern>`) und `CJNS…`-Ware laufen nur über Zusatzkonten (am 06.10. von CJ gesperrt; Ledger «konto2/3 code 1600000 System busy») oder das Hauptkonto mit Deckel `PID_HAUPT_LAUF` (`cj_lager_abgleich.py` Z. 63, 84–86, ≈ 25 Abfragen/Tag) — Hauptkonto ab ≈ 04:05 leer. Echtes Restrisiko (besuchte Ware ohne je gültigen Bestand = Ghost-Sale-Klasse), schliesst sich nach 00:00. Fix: Deckel für BESUCHTE Ware anheben (8 × 10 Punkte), in der Vorrang-Phase zuerst; ⚠️ erst ab > 5 über > 24 h (`cj_lager_alter_wache.py` SOLL). Gegenprobe: nach Reset `--zeile` «nie 0 ✓».

**F9 Server-Kette: 4 Posten, 1 Ursache, 35–53 Tage alt (nur Betreiber + abgelaufen).** «BOT STILL seit 846 h» + «Ursachen (gemessen)» (Messung 21.10.) + «SERVER-PLATTE VOLL … (Messung vor 846 h)» + «Hetzner-Wächter STILL seit 53 Tagen» (1'194 Byte); dazu «CJ-TAKT ubuntu-4gb-nbg1-1 10-16T05:00 · 123 Aufrufe/h» (Stand 16.10., stündlich als Gegenwart gedruckt, in 8 von 8 Läufen). Fix: Sammelzeile «SERVER: Agent/Wächter still seit 35/53 T — Betreiber-Schritt in der Klickliste»; Messwerte > 48 h nicht als Gegenwart drucken; verschwindet von selbst, sobald der Puls grün wird. Gegenprobe: Attrappe Puls < 2 h → keine Zeile; > 26 h → Zeile. Der Server-Schritt selbst bleibt beim Betreiber.

**F10 Ok-/Info-Zeilen ohne Handlungsfolge (≈ 19 Zeilen).** SHOPIFY-HOST, AUFSEHER, FREUNDE, CJ-ZAHLUNG, METRICOOL-PLANER, CHATGPT-BRIEFKASTEN, CODEX-GITHUB («25 nur oberflächlich» unverändert seit 06.12.), CODEX-HANDOFF, KLAVIYO-DNS, THEME-KANARIEN, VARIANT-LINKS, PUBLISH-GUARD, VORLAUF, GROQ-SCHLÜSSEL (Text 8 von 8 gleich), PUSH-KANAL, VAULT, SCHAUFENSTER, HYPE, CJ-RESET («kein klarer Reset … Fenster bleibt 00:00», 8 von 8 gleich). Fix: «OK: 19 Wächter grün» als Zählzeile mit Soll-Zahl; fällt die Zahl, ⚠️ mit Namen des fehlenden Wächters (Lebenszeichen bleibt); Volltext 1×/24 h oder im Log. Risiko mittel (stummer Wächter ≠ toter Wächter) — nur mit Soll-Zahl.

**F11 GOOGLE-BEHALTEN ⚠️ «3 warten auf den Handstart».** Nur Betreiber (Actions → «Google-Schaufenster», `PHASE=aufnehmen`), dieselbe Zeile seit ≥ 06.12. (damals 192 Kandidaten/PR #3331, jetzt 201 getaggt, 3 offen). Fix: ⚠️ erst ab ≥ 20 Produkten oder > 72 h, sonst ℹ️ + Klickliste-Karte, oder Handstart in den Tageslauf (Betreiber-Entscheid, «dauerfreigabe ja» 28.10. laut CLAUDE.md).

**F12 Stille Ausfälle (Logs, seit 01:00 UTC): nur Groq-429-Folgen + 1 Shopify-Drossel, keine Aufseher-Zeile dazu.** `seo_autopilot.log` (Traceback «Groq ohne Antwort — HTTP 429 (openai/gpt-oss-20b)», «Zweitprüfer nicht verfügbar»), `titel_kauderwelsch_wache.log` («PAUSE: kein Prüfer-Kontingent» 2×), `kategorie_ki.log` («ABBRUCH: Prüfer ohne Antwort», 03:36), `auswahl_nachruesten.log` («Shopify antwortet nicht (THROTTLED) — Abbruch»). «GROQ-KONTINGENT» stand nur um 01:08 und am 06.12., nicht in den Läufen 03:07–06:07. Fix: Zeile «WÄCHTER-PAUSEN: n (Groq 429, Drossel)» aus den Logs der letzten 6 h, in F2 bündeln.

**F13 Veralteter Routinen-Text.** Keepalive-Routine (trig_01Uy3z…) nennt «Vorrang-Fenster 16:00–17:30 UTC» und «STAND 01.10.2026»; gültig ist 00:00–01:30 UTC (Ausgabe 01:08: «VORRANG-FENSTER (00:00-01:30 UTC)», «STAND: 0 CJ-Runner» gewollt). CLAUDE.md sagt, beide Routinen seien AUS (Stand 01.12.) — gemessen heute: beide enabled. Fix: Prompt per update_trigger korrigieren (+ `dropship/ERINNERUNGEN-SICHERUNG.tsv` und #memory-Notiz nachziehen), CLAUDE.md-Zeile aktualisieren.

## 3. Tabelle Zeile → Klasse → Ursache → Fix → Gegenprobe
| Zeile | Klasse | Ursache (gemessen) | kleinster Fix | Gegenprobe |
|---|---|---|---|---|
| HAUPTBILD-NEU ⚠️ 868/159 | RAUSCHEN (selbstheilend) | CAP 80/Lauf, Reset-Schub; 07:04 «ungeprüft 28 ✓» | `engine_keepalive.sh:748` CAP 160, ⚠️ nach 2 Läufen | ≤ 87 nach Schub |
| CJ-BESTANDSALTER ⚠️ 8 | RAUSCHEN + kleines Restrisiko | pid-Ware, Zusatzkonten gesperrt, Hauptkonto ab 04:05 leer | `PID_HAUPT_LAUF` anheben, SOLL > 5/24 h | nach Reset «nie 0» |
| CJ-QUEUE ⚠️ 0 offene | ECHT, aber nur 00:00–04:05 wirksam | 0 `search:` seit ≤ 03:07 | täglich auffüllen, ⚠️ nur bei Topf voll | «200 offene» |
| KIMI-TEXT «Tagesdeckel» | RAUSCHEN (Absicht) | $1.00-Deckel 03:13–04:10 | in BUDGETS-Zeile | s. F2 |
| GROQ-SCHLÜSSEL «1'000/Tag» | RAUSCHEN | Text 8/8 gleich; Betreiber-Karte (Tarif Developer) existiert | 1×/24 h | s. F10 |
| GOOGLE-BEHALTEN ⚠️ 3 | NUR BETREIBER | Handstart in Actions | Schwelle ≥ 20 / 72 h | s. F11 |
| BOT STILL 35 T, SERVER-PLATTE, Hetzner-Wächter | NUR BETREIBER + ABGELAUFEN | Messwerte 35–53 T alt | Sammelzeile | s. F9 |
| PAKET #1033 «bis 08.12.» | ABGELAUFEN ab 09.12. | Frist heute | nachfassen heute (Betreiber, Aufgabe #34) | Zeile wechselt |
| CODEX-GITHUB «25 oberflächlich» | RAUSCHEN | konstant seit 06.12. | in OK-Zählzeile | s. F10 |
| ASSISTENT ⚠️ | ECHT (klein) | `lux_assistent.py:37` | Erwartung anpassen | `--selbsttest` grün |
| REEL-KADENZ (ohne ⚠️) | ECHT, unsichtbar | `reel_kadenz_wache.py:366` | Präfix ⚠️ | Attrappe |
| kosten_neu_runner / cj_queue_runner «neu gestartet» | RAUSCHEN | Start ohne FERTIG-/Topf-Prüfung | Tagesstempel | Starts ≤ 1/Tag |
| UNTERKATEGORIEN (5 Hauptkategorien), NACHPRÜFUNG ℹ️ 11 %, CLAUDE.md-Grösse ℹ️ | RAUSCHEN (Aufgaben statt Alarm) | Backlog bzw. Punktefrage (Wächterkopf: «kein Wächterfehler») | in Folgeaufgaben, nicht stündlich | — |

## 4. Gesund (nicht erneut prüfen)
- Routinen: Verbesserungsrunde enabled, zuletzt 04:25:28Z, nächste 08:25Z; Keepalive enabled, zuletzt 06:07:28Z, nächste 07:07Z; Zahlungswache 06:42Z, Krypto/Mengenrabatt/Auswahl-Lauf ok. Hinweis: Lauf 05:07 fehlt (Ausgabe erst 05:51), Lauf 02:08 vom Neustart abgeschnitten.
- `python3 tools/zweites_gehirn.py --wacht`: 14 Regeln/32 Prüfungen grün, 164 Befunde, 0 NEU, 4 behoben.
- Locks: 232 Lock-/Pid-Dateien; 9 von lebenden Prozessen gehalten; 29 über 24 h alte sind 0-Byte-flock-Dateien ohne Halter (kein Staulock); 1 tote Pid-Datei (`_old_qr.pid`, harmlos).
- Läufer-Alter: social_autopilot 0.1 h, reel_engine 1.3 h, website_hygiene 0.9 h, cj_runner 0.0–0.5 h, `_cj_lager.tsv` 0.6 h, `cj_niche_done.txt` 0.2 h; Fortura-Bildledger 356 h = Arbeit fertig (Absicht).
- Alte Tracebacks (pytesseract 24.11., PIL/av, `kategorien_verzeichnis` curl «Argument list too long», fortura JSONDecodeError, kassen_sentinel «gedrosselt», kollektion_leer) sind historisch: spätere Läufe heute enden mit FERTIG.
- Ampel-Code: 62 Prüfungen, keine Doppelaufrufe.
