# Text-KI-Ausweichweg bei leerem Groq (16.12.2026, Datei «1712»)

## Anlass (gemessen 16.12.2026)
- Groq-Gratis-Kontingent (200'000 Tokens je Modell und Organisation) ist seit ~14.12. oft schon morgens leer: `/tmp/groq_leer_1..3` tragen am 16.12. Marken von 04:33, 10:35, 16:44, 20:07, 20:29, 20:53 und 21:32 UTC (gpt-oss-120b und qwen3.8-27b, beide Organisationen).
- Ausfälle in 48 h (Logs `/tmp/*.log`):
  - `kategorie_ki.py` (täglich im Aufseher): 3× «ABBRUCH: Prüfer ohne Antwort … Rest (19) morgen» (08:19, 14:20, 20:23 UTC).
  - `titel_kauderwelsch_wache.py` (täglich): 5× PAUSE — **3 davon gar nicht Groq**, sondern «Gemini ohne Antwort — JSONDecodeError: Extra data» (Gemini hängte ein zweites JSON an, der gierige Regex las beide).
  - `variantenwert_ki.py` (täglich, MAX 60): «KI dreimal in Folge nicht erreichbar» am 15. und 16.12.
  - CJ-Runner (`groq_text.mjs`): «PAUSE: Text-KI-Tageslimit (Groq TPD) — 0 angelegt».
  - `produkttext_duenn.py` steht wegen `_duenne_texte_angehalten` ohnehin still; `seo_autopilot.py` lief (1 Artikel veröffentlicht).
- **Der Gratis-Gemini-Schlüssel `GEMINI_API_KEY_TEXT` war die ganze Zeit tot:** für `gemini-2.5-flash` und `-2.5-flash-lite` antwortet Google mit HTTP 404 «no longer available to new users». Die Importer-Kette (`groq_text.mjs`, Vorgabemodell 2.5-flash) sperrte die Stufe deshalb alle 2 h neu; die Social-Jury ebenso (Marke `/tmp/gemini_text_leer`). Gemessen 16.12. 21:50 UTC mit demselben Schlüssel: `gemini-flash-latest` (= gemini-3.8-flash) und `gemini-flash-lite-latest` (= gemini-3.5-flash-lite) antworten. flash-lite lehnt `thinkingBudget: 0` mit HTTP 400 ab.
- Kimi: Guthaben USD 8.00 = Boden USD 8 → die bezahlte Reserve ist zu (KIMI-TEXT-Ampel).

## Was gebaut wurde
1. **`automation/text_ki_ausweich.py`** — gemeinsamer Ausweichweg NACH dem eigenen Groq-/ChatGPT-Versuch des Aufrufers:
   Gemini gratis (`GEMINI_API_KEY_TEXT`, Modell `gemini-flash-lite-latest`, **Tagesdeckel 400 Aufrufe/UTC-Tag**, Zähler `/tmp/text_ki_ausweich_zaehler.json` mit flock; 429 «PerDay» → 6 h zu, 400/401/403/404 → 2 h zu, Störung → 10 min) → Kimi nur für kurze JSON-Ausgaben MIT Guard des Aufrufers (Prompt ≤ 6'000 Zeichen, ≤ 400 Tokens, Denkmodus aus, leeres `content` = verworfen; Tagesdeckel/Boden/Sperre gemeinsam mit `groq_text.mjs`) → sonst `KiAussetzen` («heute aussetzen», kein Absturz, nichts quittiert).
   Unabhängigkeit: `ohne_gemini=True` schliesst Gemini aus, wo ein Prüfer Gemini ist. Echte Programmfehler (z. B. KeyError) werden nicht verschluckt.
   Ampelzeile `TEXT-KI-AUSWEICH: …` (stündlich in `engine_keepalive.sh` nach KIMI-TEXT): Gemini gratis n/400, getragene Aufrufe je Skript, ausgesetzte Läufe; ⚠️ wenn heute nur ausgesetzt wurde.
2. **`kategorie_ki.py`** (zuerst, wichtigste): Zweitprüfer = `titel_kauderwelsch_wache.gpt` mit `wahl_guard()` (jedes Produkt genau eine Zahl 0..n). Gemini gratis nur, wenn der Erstprüfer des Blocks KEIN Gemini war UND das bezahlte Gemini leer gemerkt ist; sonst Kimi mit Guard; sonst «AUSSETZEN» (kein Ledger). Zwei Gemini-Urteile zählen nie als Einigkeit.
3. **`titel_kauderwelsch_wache.py`**: Gemini-Antwort wird mit `raw_decode` gelesen (erstes JSON-Objekt) → die drei «Extra data»-Pausen vom 16.12. sind behoben. `gpt()` hat denselben Ausweichweg (Kimi-Guards: `titel`-Liste bzw. `ok`-Bool).
4. **`auswahl_werte.py` / `variantenwert_ki.py`** (Variantennamen-Übersetzung): Übersetzer ChatGPT → Groq → **Gemini gratis**; Prüfer Groq qwen (übersprungen, wenn auf Schlüssel 1 leer gemerkt) → Ausweichweg, aber **ohne Gemini, wenn der Übersetzer Gemini war**; Kimi nur mit Guard (ein Urteil je Paar). Ledger trägt jetzt den tatsächlichen Prüfer.
5. **`groq_text.mjs`** (CJ-Importer: Produkttexte und Titel): Vorgabemodell der Gemini-Gratis-Stufe `gemini-2.5-flash` → **`gemini-flash-latest`** (antwortet mit thinkingBudget 0). Bewusst ein anderes Modell als der Python-Weg — Google zählt das Gratis-Kontingent je Modell, die Importer leeren es den Wächtern nicht. Kein Gemini-Prüfer im Importpfad (Prüfung dort = Regeln: Floskeln, Zahlenwache).

## Tests
- `python3 automation/text_ki_ausweich.py --test` → **23/23** (ohne Netz: simuliertes Groq-429 → Gemini trägt; «Extra data»; ohne_gemini ohne Guard → aussetzen ohne Gemini-Aufruf; Kimi mit Guard trägt und bucht Kosten; Guard verwirft; Denktext verworfen; Boden 8.00 schliesst Kimi ohne Aufruf; langer Prompt; Gemini 429 PerDay → 6 h Sperre, danach kein Aufruf; 404 → 2 h; Deckel 400 → kein Aufruf; Ampel; Gegenprobe Programmfehler).
- `python3 automation/test_text_ki_ausweich_aufrufer.py` → **16/16** (kategorie_ki, titel_kauderwelsch, auswahl_werte mit simuliertem 429; Gegenprobe: antwortet der Hauptweg, bleibt der Ausweichweg unbenutzt). **Mutationsprobe:** Unabhängigkeitsregel in `tk.gpt` entfernt → 12/16 (4 rot), zurückgesetzt → 16/16.
- Bestehende Selbsttests grün: `auswahl_werte --selbsttest` 66/66, `variantenwert_ki --selbsttest` Tor grün, `groq_text_gemini_test` 57, `_kimi_test` 34/34, `_limit_test` 176, `_reserve_test` 18, `_schluessel_test` 55/55, `_zusatz_test` 79.
- Beide neuen Tests laufen stündlich im GROQ-VORSORGE-Block von `fixer_keepalive.sh`.

## Trockenläufe / echte Proben (16.12. ~22:30 UTC)
- `text_ki_ausweich.py --probe`: `{'ok': True}` von `gemini-frei:gemini-flash-lite-latest` (1/400).
- `groq_text.mjs` ohne Groq-Schlüssel: `_modell = gemini-gratis`, Produkttext in 2,3 s (vorher: 404 → Stufe 2 h gesperrt).
- `kategorie_ki.py` (TROCKEN): 0 offene Produkte — nichts zu prüfen.
- `titel_kauderwelsch_wache.py` (TROCKEN, 28 neue Titel): Erstprüfer Gemini antwortete (Parse-Fix greift), Zweitprüfer: Groq leer → Gemini ausgeschlossen (Prüfer ist Gemini) → Kimi am Boden → sauber «PAUSE … heute aussetzen», Ampel zählt 1×.

## Was das heisst (ehrlich)
- **CJ-Importer** laufen bei leerem Groq jetzt über Gemini gratis weiter — das ist der grösste Gewinn.
- **Variantennamen**: Übersetzung trägt Gemini gratis; der Prüfer braucht Groq qwen oder Kimi. Sind beide leer, wird ausgesetzt.
- **Kategorie- und Titelwache** (Vier-Augen mit Gemini als Erstprüfer): bei leerem Groq gibt es ausser Gemini nur Kimi — und Kimi steht am Guthaben-Boden. Dann wird sauber ausgesetzt statt abgebrochen; zwei Gemini-Urteile gelten absichtlich nicht als zwei Prüfer.
- Nicht angefasst: `fr_uebersetzen.py` (paralleler FR-Workflow), `produkttext_duenn.py` (angehalten), `gemini_jury.py` (Prüfer; sein Gratis-Schlüssel scheitert am selben 404 für `gemini-2.5-flash` — Modellwechsel dort wäre ein eigener Schritt), `seo_autopilot.py` (läuft).

## Rückweg
- `groq_text.mjs`: `GEMINI_TEXT_MODEL=gemini-2.5-flash` setzen (oder Zeile zurück).
- Ausweichweg abschalten: `TEXT_KI_GEMINI_TAG_MAX=0` (Gemini aus) — Kimi bleibt ohnehin nur mit Guard; Aufrufer fallen dann sofort auf «aussetzen».
- Git: Commit «Text-KI-Ausweichweg» zurücknehmen.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~22:35 UTC) — BESTANDEN
- Eigene Simulation (Mock, ohne Netz, eigene Zähler-/Sperrdateien): Groq-429 im Übersetzer → Gemini gratis (2×), dritter Aufruf bei Deckel 2 → KiAussetzen ohne weiteren Gemini-Aufruf; Prüfer-Konflikt (Übersetzer Gemini, qwen leer, Kimi am Boden) → Aussetzen ohne Gemini/Kimi; gleicher Fall mit Kimi offen → Kimi mit Guard; `titel_kauderwelsch_wache.gpt` mit Erstprüfer Gemini → Aussetzen; KeyError wird durchgereicht. 7/7.
- Echtlauf trocken `variantenwert_ki.py` (MAX=4, TEXT_KI_GEMINI_TAG_MAX=2, eigener Zähler; OpenAI und Groq real leer): 2× «gemini-frei» getragen, 4. Produkt «KI-PAUSE» am Deckel, echter Zähler /tmp unberührt. Zweitprüfer wurde nicht erreicht, weil beide Gemini-Übersetzungen an der harten Prüfung scheiterten (Ledger-Grund «Wert ungültig», wird später neu gefragt).
- Kosmetik: In `_auswahl_uebersetzt.jsonl` steht bei solchen Einträgen `pruefer: qwen/qwen3.8-27b`, obwohl kein Prüfer gefragt wurde (Vorgabewert), harmlos.
- Selbsttests: `--test` 23/23, Aufrufer 16/16, groq_text_gemini 57 grün.
