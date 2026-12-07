# GROQ-VORSORGE (03.12.2026) — Stand, Regeln, Betreiber-Schritte

**Anlass.** Groq stellt den Gratis-Tarif ab **14.12.2026** auf **100 Anfragen/Tag und 10/Minute je Modell UND Organisation** um (heute 1'000/Tag, 8'000 Tokens/Minute,
200'000 Tokens/Tag). Die Produkttexte der drei CJ-Importer (`cj_category_fill.mjs`, `cj_sku_import.mjs`, `cj_trending_import.mjs`) kommen aus dieser Gratis-Stufe; ohne Text
ist ein Produkt verloren, **nachdem** die CJ-Detailabfrage (10 Punkte) schon bezahlt ist. Schlüssel 1, 2, 4, 5 gehören zu Organisation A, Schlüssel 3 zu B
(gemessen 26.11./03.12.); qwen auf Schlüssel 3 gehört der Social-Jury (`reserviert()`).

## Wie die Kette jetzt arbeitet (`automation/groq_text.mjs`)

| Stufe | Regel |
|---|---|
| Reihenfolge | Groq (gpt-oss-20b → gpt-oss-120b → qwen) → **Gemini gratis** (nur mit Schlüssel) → DeepSeek → Gemini bezahlt (beide heute ohne Guthaben, 402) |
| Tageslimit | TPD **und** RPD werden erkannt (früher nur TPD). Die Sperre gilt je (Modell, **Organisation**), nicht je Schlüssel: nach dem ersten 429 fragt die Kette die übrigen Schlüssel derselben Organisation nicht mehr (60–600 s). Minutengrenzen (RPM/TPM) sperren bis `retry-after` (höchstens 20 s) und werden wiederholt. |
| Merker `/tmp/groq_tpd_leer.json` | Alles am Tageslimit → Merker (30 min–2 h), auch ohne einen echten Versuch. Trägt `art` (`tag`/`ausfall`) und `erstmals` (Dauer der Not ohne 2-h-Lücke, nie aus der Zukunft). Ein Merker gilt nur, wenn er plausibel ist (höchstens 2 h + 2 min voraus, nicht aus der Zukunft gesetzt). |
| **Ausfall-Merker** (Gegenlesung 2) | Scheitern **alle** Versuche an 401/403 (Schlüssel widerrufen), 404/«model_decommissioned» (Modell weg), 5xx oder Netz → Merker `art: ausfall`: 10 min, nach jedem Ablauf mit erneutem Fehlschlag doppelt so lang, höchstens 2 h; gleichzeitig scheiternde Prozesse steigern die Stufe nicht. Vorher bezahlten die Importer in der Simulation mit einem widerrufenen Schlüssel 332'260 CJ-Punkte am Tag für nichts. Ein 400 ohne Modellbezug und eine 200-Antwort ohne Text sind **kein** Ausfall (einzelnes Produkt). |
| Beobachter `/tmp/groq_kontingent.json` | Kopfzeilen `x-ratelimit-*-requests` je Modell **und Organisation** (Schlüssel einer Organisation teilen EINEN Eimer, Kennung `modell\|org:g0`). Der Eimer füllt sich stetig (`reset` = Zeit bis voll, sonst 86'400 s). Einträge aus der Zukunft, kaputte und über 48 h alte werden ignoriert. |
| Bulk-Reserve | Die Node-Importer lassen 20 % des Tageseimers stehen (`GROQ_BULK_RESERVE_PROZENT`, `GROQ_VORRANG=1` hebt sie auf) — gemessen hält sie ~15 % (weich, mehrere Prozesse lesen dieselbe Schätzung). **Gilt nur für die Node-Importer**; Python-Massenläufe (`produkttext_duenn`, `google_fein_ki`, `titel_kauderwelsch_wache`) lesen weder Merker noch Beobachter. |
| Nachbesserung | Die zweite Anfrage je Produkt («Dieser/Diese …») nur bei Eimer ≥ 50 %; Folge: bei knappem Eimer beginnen die meisten neuen Texte mit «Dieser/Diese/Dieses». Beim Gratis-Gemini gibt es sie nie. |
| Vorausschau | `kontingentFrei()` prüft VOR der ersten CJ-Abfrage: Merker aktiv, oder jedes Paar am Tageslimit/an der Reserve → nicht frei (außer ein zweiter Gratis-Anbieter ist eingerichtet und offen). `cj_sku_import`: Wächter am Kopf der Schleife + vor der Detailabfrage, **Exit 3** (Queue-Runner 30 min Pause, Aufträge bleiben offen); `cj_category_fill`: **Exit 4** (Runner 15 min); `cj_trending_import`: Halt vor der Welle und je Produkt, Exit 0 (nur mit `PERPETUAL_SWEEPS=1`). `schulstart_import` schreibt bei Exit ≠ 0 kein «FERTIG» mehr. |

## Gemini gratis (zweiter Anbieter, vorbereitet, **ohne Schlüssel unwirksam**)

- Schlüssel `GEMINI_API_KEY_TEXT` (Google AI Studio, **neues Projekt ohne Abrechnung** — der bisherige `GEMINI_API_KEY` gehört zu einem Prepaid-Projekt, 402). Modell
  `GEMINI_TEXT_MODEL` (Vorgabe `gemini-2.5-flash`; die Gratis-Stufe kann auf Flash-Lite beschränkt sein — gültige IDs: `GET https://generativelanguage.googleapis.com/v1beta/models?key=…`).
- Gesperrt wird **datei-gemeinsam** (`/tmp/gemini_frei_leer.json`, jeder Runner ist ein eigener Prozess): Tageslimit (429 «PerDay») 30 min, falscher Schlüssel/Modell
  (400/401/403/404) 2 h; Minutenlimit: Wartezeit aus «retryDelay» (5–45 s), zwei Versuche; 5xx und Netzfehler: 5 s warten, einmal wiederholen, danach Sperre 10 min (alle Prozesse sehen sie).
- `kontingentFrei()` sagt «frei», solange der Anbieter eingerichtet und nicht gesperrt ist — sonst legte ein leeres Groq die Importer still, obwohl Texte möglich wären.
- Die Importer drucken `✍️ Text via gemini-gratis`. Daten: nur CJ-Produkttitel/-beschreibungen gehen an Google (Gratis-Stufe: Google darf Eingaben zur Produktverbesserung nutzen — keine Kundendaten).

## Betreiber-Schritte (nur du)

1. **Gemini-Gratis-Schlüssel anlegen (empfohlen vor dem 14.12.):** aistudio.google.com → neues Projekt (KEINE Abrechnung hinterlegen) → «API-Schlüssel erstellen» → in den
   Claude-Umgebungseinstellungen als `GEMINI_API_KEY_TEXT` eintragen (wirkt ab dem nächsten Container-Neustart). Danach genügt ein Blick auf die Ampel: «GROQ-KONTINGENT» schweigt, solange Gemini offen ist.
2. **Weiteres Groq-Konto (optional, mehr Durchsatz):** Schlüssel eines NEUEN Groq-Kontos als `GROQ_API_KEY5` (ersetzt Platz 5) **und zugleich** `GROQ_ORG_GRUPPEN='1,2,4|3|5'`
   (jede Organisation eine Gruppe). Ohne die zweite Variable hält das Modul den neuen Schlüssel für Organisation A und benutzt ihn nie (Simulation: −38 % Texte, keine Warnung).
   Ein Tausch ohne `GROQ_ORG_GRUPPEN` wird nur an einem 429-Text bemerkt (eine Warnzeile «Schlüssel-Gruppen … widersprechen den 429-Texten» in dem Prozess).

## Prüfung am 14.12. (Erinnerung `trig_018i8qXNBm9dHJQG6pAmcGUV`, 09:30 UTC)

`/tmp/groq_kontingent.json`: `lim` muss **100** sein (nicht 10 = Minutengrenze), `reset` ≈ (`lim` − `rest`) · 864 s; Texte/Tag ≈ 400–500 (Simulation: ≈ 900 am ersten Tag, danach ≈ 21/h);
Importer-Logs auf `PAUSE: Text-KI`, `skip(gemini)`, Warnzeile der Schlüssel-Gruppen; Ampel «GROQ-KONTINGENT» (Tagespause ab 8 h, Ausfall ab 2 h); die vier Selbsttests unten.

## Bekannte Grenzen (nicht geändert, Gegenlesung 03.12.)

- Nach Ablauf eines Merkers wachen alle Runner im selben 15-min-Takt auf und zahlen je 1–2 Produkte, bevor die erste Kette scheitert (~70 verworfene Produkte/Tag, V1-Niveau).
- Hält die Vorausschau an der Reserve (kein 429), entsteht kein Merker — die Ampel sieht diese Dauerpause nicht (normal im Regime ab 14.12.); ein Totalausfall des Kontingents
  (Free-Tier gestrichen) wird erst über den Ausfall-/Tageslimit-Merker sichtbar, sobald die Reserve-Schätzung wieder zum Versuch führt.
- `zweitmodell.py` und `fr_uebersetzen.py` (Python) zählen Schlüssel-Plätze anders (gefilterter Index, kein Alias `GROQ_API_KEY_3`) und lesen die Merker nicht; bei vollen fünf Plätzen deckungsgleich.
- Zahlende Fallbacks (DeepSeek/Gemini bezahlt) springen auch an, wenn Groq nur wegen der Reserve übersprungen wurde — heute folgenlos (Guthaben 0).
- `cj_trending_import`: Seiten-Zeiger rückt vor, bevor der Wächter die Welle abbricht (Pfad stillgelegt).

## Selbsttests (stündlich im Aufseher, nur bei Fehler eine Zeile «⚠️ GROQ-VORSORGE»)

`node automation/groq_text_limit_test.mjs` · `node automation/groq_text_reserve_test.mjs` · `node automation/groq_text_gemini_test.mjs` · `python3 automation/test_groq_kontingent_ampel.py`
(alle hermetisch: Attrappe für `fetch`, Merker-/Eimer-Dateien im Wegwerf-Ordner; `GROQ_TEXT_MOD=<Pfad>` prüft eine andere Fassung — Mutationsprobe).
**Falle:** ein Probelauf mit Attrappe, der `groq_text.mjs` ohne `GROQ_TPD_DATEI`/`GROQ_KONTINGENT_DATEI`/`GEMINI_FREI_DATEI` lädt, schreibt in die ECHTEN /tmp-Dateien (03.12. 20:08: Merker mit «erstmals»
161 min in der Zukunft, Eimer-Einträge «org_AAA»/«lim 100») — Prüfskripte immer mit umgelenkten Dateien starten.

## Nachtrag 07.12.2026 ~20:35 UTC: Groq sperrt das «Developer»-Upgrade (Betreiber-Screenshot)

- **Befund:** `console.groq.com/settings/billing/plans` zeigt «Free» als aktuellen Tarif und bei «Developer» den Hinweis «Developer tier upgrades are temporarily unavailable due to high demand. We apologize for the inconvenience.» Der Weg «Developer» (Kreditkarte, Spend-Limit) ist damit vorerst zu; ob und wann Groq ihn öffnet, ist offen. Probieren kann nur der Betreiber (Anmeldung nötig).
- **Folge:** Plan B gilt, er ist gebaut: Groq-Gratis-Limits (ab 14.12. 100 Anfragen/Tag je Modell und Organisation; Simulation ≈ 900 Texte am ersten Tag, danach ≈ 21 je Stunde, also ≈ 400–500 am Tag, genug für den Takt der CJ-Tagespunkte). Mehr Reserve nur über den Gemini-Gratis-Schlüssel (Schritt 1 oben).
- **Gemessen 07.12. 20:36 UTC (nur Namen, nie Werte):** in der Umgebung fehlt `GEMINI_API_KEY_TEXT`, also ist die Gemini-Gratis-Stufe unwirksam; vorhanden sind `GEMINI_API_KEY` (Prepaid-Projekt, 402), `KIMI_API_KEY`, `DEEPSEEK_API_KEY` (ohne Guthaben) und die fünf Groq-Schlüssel (zwei Konten, beide Gratis, `groq_schluessel_status.mjs`).
- **Klickliste:** die Karte «Groq auf Developer stellen» ist entfernt, in der Später-Liste steht eine Zeile «Text-KI ab 14.12.» (nichts zu tun; Gemini-Gratis optional). Die Prüfung am 14.12. (Erinnerung `trig_018i8qXNBm9dHJQG6pAmcGUV`) bleibt unverändert.

## Nachtrag 07.12. 22:15 UTC: Der Gratis-Schlüssel ist jetzt auch der Erste der Social-Jury
`automation/gemini_jury.py` fragt zuerst `GEMINI_API_KEY_TEXT` (Gratis-Projekt), dann den bezahlten `GEMINI_API_KEY`, dann den Zweitprüfer (ChatGPT, Groq).
Gleicher Schlüssel wie Schritt 1 oben (Text-Kette `automation/groq_text.mjs`): ein Eintrag der Umgebungsvariablen löst beides. Test:
`python3 automation/gemini_jury_frei_test.py` (Exit 0); Betreiber-Karte «Gratis-Schlüssel von Google» auf der Klickliste.
