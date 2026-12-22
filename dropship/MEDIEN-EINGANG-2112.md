# Medien-Eingang: Schlüssel und Suno-Lieder (21.12.2026)

Betreiber 21.12.2026: «suno.ai elvenlabs und heygen, du darfst alles brauchen für mehr verkäufe», dann «alles einrichten mit
anleitung und link». Die Betreiber-Seite hat vier Anleitungs-Karten (ElevenLabs- und HeyGen-Schlüssel als «Network secret»,
Suno-Lieder in den Drive-Ordner «LuxeStyle Musik (für Reels)», optional neuer Azure-Schlüssel).

## Wozu

`tools/medien_eingang.py` merkt, wann etwas davon angekommen ist, und nur dann:

- **Schlüssel:** Ein «Network secret» lesen wir nie. Der Proxy setzt es in jede Anfrage an den Host ein und ersetzt dabei den
  Platzhalter in der Kopfzeile. Ob es da ist, zeigt nur die Antwort eines **kostenlosen Lese-Endpunkts**: 2xx = da, 401 = fehlt.
- **Suno-Lieder:** Repo-Skripte lesen kein Drive. Die Sitzung speichert die Drive-Suche als JSON-Datei; das Werkzeug entscheidet,
  was neu ist, prüft das Werberecht, schreibt die Lizenzzeile und führt das Ledger. Herunterladen und Aufnehmen macht die Sitzung
  (Routine unten).
- **Geld:** Der EINE bezahlte HeyGen-Probe-Clip wird vor dem Auftrag vermerkt (`--probe-clip`); ein zweiter ist nicht möglich.
  Seit Runde 2 gibt es ihn nur mit bekanntem Preis (`--preis`), der unter dem Guthaben und unter 5 USD liegt, und erst ab
  5 USD API-Guthaben. Der bezahlte Aufruf selbst steht fest im Routine-Text.

## Aufrufe

| Aufruf | Ergebnis |
|---|---|
| `--schluessel [--json]` | je Dienst eine Zeile (ELEVENLABS, HEYGEN, AZURE), davor «NEU BEREIT: elevenlabs\|heygen» genau einmal bei jedem Schritt nach oben (Stufen unten). Zustand `dropship/_medien_eingang.json` (nie ein Schlüssel). Exit 0, auch bei «fehlt». |
| `--probe-clip "<Produkt, Länge>" --preis <USD> --look <avatar_id> --engine <engine>` | vermerkt den EINEN HeyGen-Probe-Clip VOR dem Auftrag in `dropship/_medien_eingang_probeclip.json` (Datei wird exklusiv angelegt; mit Preis und Guthaben). Exit 0 = vermerkt, jetzt genau einen Clip · 3 = schon einer vermerkt · 4 = kein Clip: die letzte `--schluessel`-Prüfung (höchstens 3 h alt) sagt nicht «ein Probe-Clip möglich», **Preis unbekannt** (`--preis` fehlt, ist `nan`, 0 oder negativ), Preis über dem Guthaben (HeyGen würde mit 402 ablehnen) oder Preis über der Obergrenze `PROBE_MAX_PREIS` = 5. **Engine-Tor:** ohne `--look`/`--engine`, wenn `GET /v3/avatars/looks/<avatar_id>` nicht brauchbar antwortet, der Look die Engine nicht in `supported_api_engines` führt (HeyGen: 400) oder eine günstigere kann, ebenfalls Exit 4 (ungültige avatar_id: Exit 2). Bei Exit 4 entsteht kein Vermerk. Bei Exit 0 druckt «AUFTRAG:» den fertigen Körper. |
| `--drive-neu <suche.json> [--json]` | Zeilen `NEU` (drive_id, Titel, Bytes, createdTime, Namensvorschlag, Endung), `BEKANNT`, `IGNORIERT` (nur «weder im Musikordner …» und «gehört einem anderen Konto …»), Summe `DRIVE: …` mit Zahl der Unterordner, bei fehlenden Seiten `UNVOLLSTÄNDIG`, bei fehlendem Musikordner-Eintrag `ABFRAGE PRÜFEN`. Legt das Ledger `dropship/_medien_eingang.tsv` beim ersten Mal mit Kopfzeile und Seed an, schreibt sonst keine Zeile. Der NEU-Eintrag (mit Fundort) bleibt im Zustand für `--pruefen --drive-id`. |
| `--pruefen <datei> [--drive-id <id>] [--json]` | Exit 3 «schon da: …» (gleiche Bytes oder gleiche Suno-ID in `automation/music/`) · Exit 4 «vor Pro-Abo erstellt (kein Werberecht)» · Exit 5 «von Hand prüfen: …» · Exit 0 «neu · erstellt …». Mit `--drive-id` (NEU-Eintrag des letzten `--drive-neu`; Grösse muss passen, sonst Exit 2) zählt auch die Drive-Anlage, und bei Exit 0 kommen die Zeilen `LIZENZ: …` und `BESCHREIBUNG: …` für `musik_aufnehmen.py`. Liest nur. |
| `--erledigt <drive_id> --status aufgenommen\|verweigert\|schon-da\|von-hand\|fehler [--titel] [--bytes] [--notiz]` | hängt eine Ledger-Zeile an (Titel und Bytes aus dem letzten `--drive-neu`, wenn nicht angegeben). Gleiche ID + gleicher Status ein zweites Mal: ändert nichts — ausser bei `fehler`: dort zählt jeder Aufruf als ein Versuch («Versuch 1 von 2 — die Datei bleibt NEU», «Versuch 2 von 2 — GESPERRT»). Exit 2 bei ungültiger ID und bei `AUFRUFFEHLER` (siehe unten). |
| `--selbsttest` / `--mutation` | Kopie an anderem Pfad, umgelenkte Pfade (`MEDIEN_EINGANG_ZUSTAND`, `MEDIEN_EINGANG_LEDGER`, `MEDIEN_EINGANG_PROBECLIP`, `LUXE_MUSIK_DIR`, `LUXE_REPO`), Netz-Attrappe (`MEDIEN_EINGANG_NETZ_ATTRAPPE`). Der Selbsttest prüft auch den Routine-Text unten (Block R) und liest `tools/musik_aufnehmen.py` (Block E11). `MEDIEN_EINGANG_MUTANT=<Text>` = Teil-Lauf der Mutation beim Entwickeln (kein Gesamturteil). |

## Statuswerte

- **ElevenLabs:** `da` (Plan, Werberecht ja/nein, freie Zeichen) · `da, Recht fehlt` (401 `missing_permissions` oder
  403 `insufficient_permissions`: Schlüssel kommt an, ihm fehlt z. B. `user_read`; zweite Probe `/v1/models` bestätigt; Plan
  unbekannt → nur Hörproben) · `fehlt` (401 mit `detail.status` `invalid_api_key` oder `needs_authorization`, sonst nichts) ·
  `unklar` (Netz, Zeitüberschreitung, 429, 5xx, 403 ohne Rechte-Hinweis, 401 ohne JSON des Dienstes = vermutlich Proxy, 200 ohne
  `tier`, Widerspruch der zweiten Probe, **401 aus einem anderen Grund** wie `detected_unusual_activity` oder `quota_exceeded`:
  der Schlüssel kann gültig sein; die Zeile nennt den Grund, die Stufe bleibt, ein späteres «da» meldet nicht noch einmal). Werberecht nur, wenn `tier` nicht
  `free`/`trial` und Abo-Status nicht `free`/`free_disabled`/`incomplete`.
- **HeyGen:** `da` mit der Abrechnung aus `GET /v3/users/me`. **«ein Probe-Clip möglich» nur aus vorhandenem API-Guthaben:**
  `billing_type` = `wallet`, `remaining_balance` eine Zahl **ab 5** (`PROBE_MIN_GUTHABEN`; USD bzw. API-Credits, laut HeyGen ist
  1 Credit = 1 USD), automatisches Nachladen aus (`auto_reload` fehlt, ist `null` oder
  `{"enabled": false}`; jede andere Angabe gilt als «an oder unklar», denn ein Nachladen wäre eine Zahlung) und noch kein
  Probe-Clip vermerkt. Alles andere heisst «nur auflisten»: Wallet 0 oder ohne Betrag, Wallet unter 5 (Zeile «API-Guthaben
  0.06 USD (unter 5 für einen Probe-Clip) → nur auflisten», Stufe 2 — so löst echtes Aufladen später «NEU BEREIT: heygen» aus), Abo-Credits (`subscription`: Plan-Credits
  gelten laut HeyGen nur für OAuth-Apps und MCP, nicht für API-Schlüssel), `usage_based` (wird nachträglich belastet, ein Deckel
  ist kein Guthaben). · `da, Recht fehlt` (403 mit HeyGen-Fehlerobjekt: `/v3/users/me` braucht den Scope `account:read`;
  Gegenprobe `GET /v3/api_keys/self`, die keinen Scope braucht: 200 = bestätigt, 401 = widersprüchlich → `unklar`, keine Antwort
  = «Bestätigung offen» bei `insufficient_api_key_scope`/`forbidden`; ein anderer 403-Code zählt nur mit bestätigender Gegenprobe)
  · `fehlt` (401 mit `error.code` = `unauthorized`, sonst nichts) · `unklar` (Netz, 404, 5xx, Antwort ohne `data`, 401/403 ohne
  Dienst-Antwort, **401 mit anderem Code** wie `api_key_owner_workspace_access_revoked`; die Zeile nennt ihn, die Stufe bleibt).
- **Azure:** `da` (Stimmen gezählt) · `abgelehnt` (401) · `fehlt` (`AZURE_SPEECH_KEY` nicht gesetzt) · `unklar`.
- **«NEU BEREIT»:** nur ElevenLabs und HeyGen, genau einmal bei jedem Schritt nach oben. Stufen: 0 nicht da · 1 `da, Recht
  fehlt` · 2 `da` · 3 `da` und mehr erlaubt (ElevenLabs: bezahlter Plan = «Werbung erlaubt»; HeyGen: «ein Probe-Clip möglich»).
  Verglichen wird mit der Stufe des letzten **bekannten** Stands (ein «unklar» dazwischen ändert sie nicht); ein Schritt nach
  unten meldet nichts, ein späterer Schritt nach oben meldet wieder. So erfährt die Routine auch ein später ergänztes Recht, einen
  später bezahlten Plan und später geladenes Guthaben. Erst wird der Zustand gespeichert, dann gemeldet — scheitert das Speichern
  (Exit 1), kommt die Meldung beim nächsten Lauf, nie zweimal. Ein Zustand ohne Feld `stufe` (Fassung vor Runde 1) wird aus dem
  letzten bekannten Status gelesen.
- **Preis des Probe-Clips:** `POST /v3/pricing/estimate` kennt `POST /v3/videos` nicht (400 `invalid_parameter`, «can't be
  estimated yet»; 422 `not_estimable` für dieses Konto, gemessen 21.12.). Die **Listenpreise** stehen öffentlich auf
  https://help.heygen.com/en/articles/10060327 (Seitenstand 15.12.2026, gelesen 22.12.2026; die frühere Angabe «nur nach Anmeldung»
  ist überholt), USD je Minute, nach Sekunden abgerechnet: Avatar III Digital Twin **0.60**, Avatar III Studio/Foto 0.99, Avatar IV
  Foto 2.31, Avatar IV Studio/Digital Twin 4.83, Avatar 6 Turbo 1080p 3.00, Avatar 6 1080p 6.00, Avatar V Digital Twin 7.20
  (Konstante `HG_PREIS_MIN`). Sie ordnen nur, welche Engine die günstigste ist. Für das Geld-Tor gilt weiter: **der Preis kommt
  vom Betreiber, nie geschätzt.** Stand: noch kein Preis genannt. (Nennt er einen, hier mit Datum, Wortlaut und Engine eintragen;
  die Routine liest diese Zeile.) Die Grenzen 5 USD Mindestguthaben und 5 USD Obergrenze sind eine vorsichtige Annahme.
- **Engine des Probe-Clips:** HeyGen lehnt eine Engine ab, die der Look nicht in `supported_api_engines` führt. Gemessen 22.12.
  (nur GET): die Liste ohne Filter brachte 50 öffentliche Foto-Avatare, die alle nur `heygen-avatar-6` und `-turbo` können — der
  alte feste Auftrag mit `avatar_iv` wäre dort an 400 gescheitert. Öffentliche Studio-Avatare: nur `avatar_iii`; öffentliche
  Digital Twins: `avatar_iii` und vier weitere. Darum filtert die Routine auf `ownership=public&avatar_type=digital_twin` (26 von
  50 im Hochformat, alle mit `avatar_iii` = günstigste, 720p). `ownership=public` hält auch die eigenen Avatare des Kontos heraus
  (Betreiber 06.10.: keine eigenen Gesichtsvideos). Avatar 6 bekäme 1080p (`HG_AUFLOESUNG`).
- **Probe-Clip-Vermerk:** `dropship/_medien_eingang_probeclip.json` (Zeit, Notiz, Preis, Guthaben). Solange er besteht, sagt die
  HEYGEN-Zeile «Probe-Clip schon vermerkt (…) → nur auflisten», auch wenn der Schlüssel weg war und wiederkommt. Ein unlesbarer
  Vermerk gilt als vorhanden. Die Routine pusht den Vermerk, bevor sie den Clip beauftragt (ein Neustart des Rechners stellt
  sonst einen alten Stand ohne Vermerk her). Der Clip hängt an der HEYGEN-Zeile, nicht am einmaligen «NEU BEREIT»: geht ein Lauf
  verloren, holt ihn der nächste nach; der Vermerk sorgt für «höchstens einmal». Löschen nur auf Wort des Betreibers.
- **Drive neu** = Audio (`audio/*`), höchstens 50 MB, nicht im Papierkorb, im Musikordner `1ygbZYokclJeYuT52ynfUIG_KNQtFM20d`
  **oder einem seiner Unterordner** (beliebig tief; die Abfrage bringt die Ordner-Einträge mit, das Werkzeug baut daraus den
  Baum) **oder** Titel «LuxeStyle · …», keine alte Werbe-Tonspur `LuxeStyle_…_atmo.aac` (Mai 2026, auch wenn sie im Ordner
  läge), gültige drive_id (`[A-Za-z0-9_-]{10,128}`), nicht im Ledger. Ordner-Einträge zählen weder als neu noch als ignoriert.
  Doppelt gelieferte Einträge zählen einmal. Titel werden von Tab und Zeilenumbruch befreit, eine Endung aus Drive zählt nur mit
  sauberen Zeichen. Namensvorschlag `suno-<kebab>` wie `suno-licht-auf-gold.wav`; Umlaute vor jeder Normalisierung ersetzt (auch
  die zerlegte Mac-Form u + U+0308); besetzte Namen bekommen `-2`, `-3`.
- **Eigentümer:** Die Abfrage nimmt nur Dateien des Betreiber-Kontos (`owner = 'me'`). Zusätzlich vergleicht das Werkzeug den
  Eigentümer jeder Datei mit dem des Musikordner-Eintrags; ein anderes Konto → `IGNORIERT … gehört einem anderen Konto als der
  Musikordner`. Eine Mail-Adresse steht dafür nirgends im Repo und nicht im Zustand.
- **`ABFRAGE PRÜFEN`:** Die Abfrage der Routine liefert den Musikordner selbst immer mit (sein Titel beginnt mit «LuxeStyle»).
  Fehlt sein Eintrag, stammt die Suche nicht von dieser Abfrage (oder der Ordner wurde umbenannt, verschoben, gelöscht): dann
  sind Unterordner und Eigentümer nicht prüfbar, und das Werkzeug sagt es, statt still weniger zu finden.
- **Seiten:** Der Konnektor meldet «keine (weiteren) Treffer» als leere Antwort `{}`. Sie zählt als Seite ohne `nextPageToken`
  (als ganze Antwort, als Listenelement oder als Text der MCP-Hülle). `UNVOLLSTÄNDIG` heisst: jede gespeicherte Seite trägt ein
  Token.
- **Werberecht (`--pruefen`):** Pro-Zeit = [`PRO_AB` 20.12.2026 13:55 UTC, `PRO_BIS` 20.01.2027 00:00 UTC). Belegt ist «Abo bis
  20.01.2027» nur als Datum, darum zählt der 20.01. selbst vorsichtshalber nicht mehr. Suno gibt die Rechte für Lieder, die
  **während** des Abos entstanden und heruntergeladen wurden. Reihenfolge: Drive-Anlage vor `PRO_AB` → Exit 4 (das Lied ist
  sicher älter) · keine Erstellzeit in der Datei → Exit 5 · Erstellzeit sicher vor `PRO_AB` → Exit 4 · ab `PRO_BIS` → Exit 5
  (Abo verlängert? Quittung prüfen, dann `PRO_BIS` und `ABO_BELEG` im Werkzeug nachtragen) · Erstellzeit ungenau und je nach
  Zeitzone ausserhalb → Exit 5 · **Widerspruch** (die gewählte Zeit liegt in der Pro-Zeit, eine andere Zeit der Datei sicher
  davor oder sicher nach `PRO_BIS`, z. B. `ICRD` 10.12. neben Suno-Kommentar 25.12.) → Exit 5 · mit `--drive-id`: Drive-Anlagezeit
  fehlt oder ist nur ein Datum → Exit 5 · Drive-Anlage ab `PRO_BIS` → Exit 5 (Herunterladen in der Abo-Zeit nicht belegt) · sonst
  Exit 0. Liegt die früheste genaue Zeit sicher vor `PRO_AB`, bleibt es bei Exit 4 (das ist kein Widerspruch, sondern das Urteil).
  **Ungenau** heisst: eine Zeit ohne Zeitzone kann Ortszeit sein (Spanne −14 h bis +12 h), ein reines Datum gilt für den ganzen
  Tag in jeder Zeitzone (Vortag 10:00 UTC bis Folgetag 12:00 UTC). Suno selbst schreibt Zeiten mit «Z». Bei mehreren genauen
  Zeiten zählt die mit der frühesten möglichen UTC-Zeit; ein reines Datum zählt nur ohne genaue Zeit.
- **LIZENZ-Zeile** (eine Zeile, ohne «BPM», mit Link, nur Belegtes): Abo-Zeit mit Beleg (`ABO_BELEG`), Erstellzeit samt Quelle
  und Suno-ID, Drive-Datei mit Fundort (Musikordner / Unterordner / «gefunden über den Titel …, ausserhalb des Musikordners») und
  Anlagezeit, Suno-Terms mit Links, Prüfdatum. Keine Aussage, wer hochgeladen hat. **BESCHREIBUNG** = «Suno «<Titel ohne Präfix
  und Endung>»» ohne `"`, `$`, Backtick, Backslash und mit «bpm» statt «BPM».
- **Ledger-Status:** `uebernommen-suno-lauf-2112` (Seed: «Licht auf Gold», der andere Lauf hat es aufgenommen) ·
  `aufgenommen` · `verweigert` · `schon-da` · `von-hand` · `fehler`. Jede Zeile macht die Datei «bekannt»; eine Zeile löschen =
  neu versuchen. **Ausnahme `fehler`** (Werkzeugfehler von `musik_aufnehmen.py`, Exit 1): Hat eine Datei nur `fehler`-Zeilen und
  weniger als `FEHLER_VERSUCHE` = 2 davon, bleibt sie NEU («(Versuch 2 nach Werkzeugfehler)»); erst der zweite Werkzeugfehler
  sperrt sie, und die Routine meldet das. Ein vorübergehender Fehler (Platte, ffmpeg) sperrt so kein gutes Lied still. `von-hand` = braucht einen Menschen oder die Musik-Runde (keine Erstellzeit, Abo-Grenze, «Tempo unsicher»).
- **`AUFRUFFEHLER`:** Meldet die Notiz zu `verweigert`/`fehler` einen Aufruffehler von `musik_aufnehmen.py` (kein kebab-Name,
  Quelle unbekannt, Lizenzangabe, `--stimmung` fehlt, unbekannte Stimmung, Beschreibung/Stimme mehrzeilig, Datei fehlt, Name mit
  anderem Inhalt belegt, `_stimmung.json` fehlt, «in keinem Pool wählbar»), trägt `--erledigt` nichts ein (Exit 2): ein falsch
  gebauter Aufruf sperrt kein gutes Lied. Lied-Gründe (`LIED_GRUND`: Format, Dauer, still, Clipping, Tempo unsicher, gesperrt)
  werden eingetragen. **Drift-Alarm:** Der Selbsttest liest `tools/musik_aufnehmen.py` und verlangt, dass jede seiner
  Verweigert-Meldungen (heute 24) in genau eine der beiden Klassen fällt. Kommt dort eine neue Meldung dazu, wird der Selbsttest
  rot, bis sie eingeordnet ist.

## Quellen der Endpunkte (geprüft 21.12.2026, Context7 und Microsoft Learn)

- ElevenLabs `GET https://api.elevenlabs.io/v1/user/subscription`, Kopfzeile `xi-api-key`; Felder `tier`, `character_count`,
  `character_limit`, `status` (free, free_disabled, incomplete, …):
  https://elevenlabs.io/docs/api-reference/user/subscription/get
- ElevenLabs Fehlerform `{"detail":{"status":"invalid_api_key",…}}`: https://elevenlabs.io/docs/help-center/technical/api-error-code-400-or-401 ·
  Fehlerarten (401 authentication_error, 403 authorization_error/insufficient_permissions): https://elevenlabs.io/docs/eleven-api/resources/errors ·
  401 `missing_permissions` bei fehlendem Schlüssel-Recht: https://elevenlabs.io/docs/changelog · zweite Probe: https://elevenlabs.io/docs/api-reference/models/list
- ElevenLabs Lizenz (Gratis-Plan ohne kommerzielle Lizenz, alle bezahlten Pläne mit):
  https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform
- HeyGen `GET https://api.heygen.com/v3/users/me`, Kopfzeile `X-Api-Key`, `billing_type` + `wallet` (mit `auto_reload`)/`subscription`/`usage_based`:
  https://developers.heygen.com/docs/reference/get-current-user, https://developers.heygen.com/docs/user-profile ·
  braucht den Scope `account:read` (https://developers.heygen.com/docs/api-key-permissions); ohne ihn 403 `insufficient_api_key_scope`
  («The API key is valid but its permission scopes don't cover this endpoint»), `forbidden` = «authenticated but cannot use the
  current workspace or action», 401 `unauthorized` = ungültig oder fehlt: https://developers.heygen.com/docs/error-codes ·
  Gegenprobe `GET https://api.heygen.com/v3/api_keys/self` («does not require the key to grant itself a permission scope»,
  liefert `scope_mode`, `scopes`): https://developers.heygen.com/docs/reference/get-current-api-key · Schlüsselprobe laut HeyGen:
  https://developers.heygen.com/docs/api-key
- HeyGen Abrechnung: `cost_unit` `api_credit` = «API keys on a self-serve API wallet», `plan_credit` = «OAuth apps and MCP clients
  on a web plan» (https://developers.heygen.com/docs/pricing-estimate) — darum zählen Abo-Credits nicht für den Probe-Clip.
  Betreiber-Anleitung dazu: dropship/BETREIBER-ANLEITUNG-0612.md (API-Guthaben separat vom App-Abo).
- **Warum v3 statt `v2/user/remaining_quota`:** HeyGen schreibt «Replace GET /v1/user/me and GET /v2/user/remaining_quota with
  GET /v3/users/me»; v1/v2 sind seit 31.10.2026 abgekündigt und werden abgebaut («calls may fail intermittently»):
  https://developers.heygen.com/docs/endpoint-version-comparison. Gemessen 21.12. 18:00 UTC: `v2/user/remaining_quota`
  antwortete noch mit `warning` «This v2 endpoint is Legacy … migrate to GET /v3/users/me». **Gemessen 21.12. ~23:10 UTC (Prüfer)
  und ca. 23:25 UTC: `GET /v2/avatars` → 410 «has been retired. Use GET /v3/avatars», `GET /v2/voices` → 404.** Damit ist
  `automation/heygen_clone.mjs` tot; die Routine ruft es nicht mehr auf.
- HeyGen v3 für die Routine (gemessen 21.12. ca. 23:25 UTC mit dem echten Schlüssel, nur Lesen): `GET /v3/avatars/looks?limit=…` → 200
  (Felder `id` = `avatar_id`, `avatar_type`, `preferred_orientation`, `default_voice_id`), `GET /v3/models/audio/voices?type=public&language=de`
  → 200 (`voice_id`, `locale` de-DE; `language` geht nur mit `type=public`, «German» statt «de» → 400). Auftrag `POST /v3/videos`
  mit `type: "avatar"`, `avatar_id`, `script`, `voice_id`, `engine`, `resolution` (Standard 720p), `aspect_ratio`:
  https://developers.heygen.com/docs/generate-avatar-video, https://developers.heygen.com/docs/reference/create-video («when
  omitted, the server uses Avatar IV until January 1, 2027 and Avatar 6 from then» — darum steht die Engine fest im Auftrag).
  Preis vorab: https://developers.heygen.com/docs/pricing-estimate («Other calls, including POST /v3/videos … can't be estimated
  yet»; `cost_unit` `api_credit`: «One credit is $1»; Abschnitt «Check a balance before you generate»). 402 `insufficient_credit`
  = «refused before any work starts»: https://developers.heygen.com/docs/error-codes.
- Azure `GET https://switzerlandnorth.tts.speech.microsoft.com/cognitiveservices/voices/list`, Kopfzeile
  `Ocp-Apim-Subscription-Key` (200 / 401 / 429 / 502): https://learn.microsoft.com/azure/ai-services/speech-service/rest-text-to-speech#get-a-list-of-voices
  (Region aus `AZURE_SPEECH_REGION`, nur `[a-z0-9]`, sonst switzerlandnorth).
- Drive-Konnektor `search_files`: `parentId` = nur direkte Kinder, `'<id>' in ancestors` = auch Unterordner, `owner = 'me'`,
  «empty response means no more results» (Werkzeugbeschreibung, gelesen 21.12.). Gemessen: `title contains 'LuxeStyle ·'`
  trifft wortweise auch «luxestyle-dashboard» oder «LuxeStyle_…_atmo.aac» (der Punkt zählt nicht) — darum prüft das Werkzeug
  das Präfix selbst. Die verschachtelte Form `('…' in ancestors and (A or B)) or (C and D)` lehnt der Konnektor ab
  («Request contains an invalid argument»); die Abfrage in der Routine ist die geprüfte Form.
- Suno-Rechte: https://suno.com/terms (Fassung 03.09.2026, «Pro and Premier Accounts», «Permitted Commercial Use … permitted
  download»), https://help.suno.com/en/articles/9601665 («Songs downloaded while subscribed …»),
  https://help.suno.com/en/articles/2416769 («If you were subscribed … when the song was created …»). Abo-Ende 20.01.2027 laut
  dropship/SUNO-MUSIK-2112.md.
- Gemessene 401-Antworten mit Platzhalter (21.12. 18:00 und 22:27 UTC): ElevenLabs
  `{"detail":{"type":"authentication_error","code":"unauthorized","message":"Invalid API key","status":"invalid_api_key",…}}`
  (auch `/v1/models`), HeyGen v3 `{"error":{"code":"unauthorized","message":"Unauthorized",…}}` (auch `/v3/api_keys/self`: es gibt
  den Endpunkt der Gegenprobe). Beide Hosts sind über den Proxy erreichbar.

## Was in der echten Suno-Datei steht («Licht auf Gold», sha256 a7af3a1b…)

Kein `ICRD`. Die WAV trägt (1) `LIST/INFO ICMT` = «made with suno; created=2026-12-20T14:14:03Z; id=0b911596-234a-49ed-9b5b-121fee983e86»
und `ISFT` = Lavf60.16.100, (2) am Ende einen `C2PA`-Block (13'641 Bytes) mit der Zusicherung `com.suno.provenance`
(`contentId` 0b911596-…, `createdAt` **2026-12-20T14:04:25Z**, Suno v6.1), signiert von «Suno Content Credentials»,
Zeitstempel DigiCert 2026-12-20 14:14:03Z. `--pruefen` nimmt die früheste genaue Zeit (C2PA 14:04:25, also nach dem Pro-Abo
13:55); ein reines Datum (`ICRD`) zählt nur ohne genaue Zeit. Die Suno-ID findet dasselbe Lied auch als MP3 wieder.
Drive-Anlage 2026-12-20T14:16:11Z (nach Erstellen und Herunterladen). Die Datei liegt **nicht** im Musikordner, sondern in einem
anderen Ordner; gefunden wird sie über den Titel «LuxeStyle · …». Die LIZENZ-Zeile sagt das so.

## Nachbesserung Runde 1 (21.12.2026, Befunde des unabhängigen Prüfers)

| Befund | Behebung | Selbsttest (rot ohne Behebung) |
|---|---|---|
| 1 Routine: beim Avatar-Clip fehlt die Ja-Grenze | Satz «Den Clip nur dem Betreiber zeigen. Nichts veröffentlichen und nirgends einplanen (keine Queue, kein Metricool), bis er ausdrücklich Ja sagt.» im HeyGen- und im ElevenLabs-Teil | R1 (2 Fälle) |
| 2 HeyGen 403 Scope → «fehlt» | 403 = Gegenprobe `/v3/api_keys/self` → «da, Recht fehlt» mit fehlendem Recht; 401 dort = «unklar · widersprüchlich» | A10 (8 Fälle), B12, R8 |
| 3 Probe-Clip auch ohne Guthaben (usage_based, Abo-Credits) | nur Wallet > 0 mit Nachladen aus | A6 (11 Fälle, darunter beide Prüfer-Fälle) |
| 4 Unterordner: Routine sucht sie, Werkzeug verwarf sie | Abfrage bringt Ordner-Einträge mit, Werkzeug baut den Baum (beliebig tief), Fundort «unterordner»; fehlt der Musikordner-Eintrag: `ABFRAGE PRÜFEN` | D18 (2), D22 (2), R4, R13 |
| 5 `--pruefen` ohne Zeitstempel = «neu», kein Abo-Ende, Lizenztext mit unbelegten Aussagen, Eigentümer ungeprüft | Exit 5 «von Hand prüfen», Drive-Anlage vor Pro = Exit 4, `PRO_BIS` mit Prüfung, Lizenzzeile vom Werkzeug (nur Belegtes, Fundort ehrlich), Grösse gegen Drive, `owner = 'me'` in der Abfrage und Eigentümer-Vergleich im Werkzeug | F2, F11–F19, F24, D21, R4 |
| 6 `{}` nach einer Token-Seite = «UNVOLLSTÄNDIG», Schleife ohne Grenze | `{}` zählt als letzte Seite; Routine: höchstens einmal wiederholen | D19 (3), R5 |
| 7 Aufruffehler von `musik_aufnehmen.py` als «verweigert» = Lied für immer gesperrt; Lizenz-Vorlage über vier Zeilen | `--erledigt` trägt Aufruffehler nicht ein (`AUFRUFFEHLER`, Exit 2); Lizenz und Beschreibung kommen fertig aus `--pruefen`; «Tempo unsicher» → `von-hand`; Drift-Alarm über alle 24 Meldungen | E7–E11, R3, R6, R9, R10 |
| 8 Probe-Clip nicht dauerhaft gesichert; «Recht fehlt → da» ohne Meldung | `--probe-clip` (exklusiver Vermerk, frische Prüfung ≤ 3 h, Push vor dem Auftrag, Clip hängt an der Zeile); «NEU BEREIT» bei jedem Schritt nach oben | P0–P9, B11–B15, R7 (4 Fälle) |
| 9 Journal-Zeile ohne `git add` | `git add GEDAECHTNIS-JOURNAL.md dropship/_medien_eingang*` | R2 |

Über die Befunde hinaus, selbe Klassen: Zeit ohne Zeitzone und reines Datum als Spanne (F16, F20–F23) · ungültige Drive-ID, Tab im
Titel, unsaubere Endung (D20) · Guthaben als Text, Nachladen-Angabe unklar (A6) · später bezahlter ElevenLabs-Plan und später
geladenes HeyGen-Guthaben lösen «NEU BEREIT» aus (B13, B14) · gescheiterter Clip-Auftrag lässt den Vermerk stehen (R7).

Belegt: Vor dem Umschreiben der Doku lief der neue Selbsttest gegen den alten Routine-Text und war rot, genau in den
Routine-Prüfungen (erst 11 von 151, nach den weiteren Härtungen noch einmal 4 von 172). Die Mutation (eine Kopie je
Schutzbedingung ohne sie) zeigt für jede Code-Behebung, dass der Selbsttest ohne sie rot wird. Der erste volle Lauf fand selbst
einen Mangel: Der Mutant «Drive-Abfrage ohne owner = 'me'» überlebte, weil die Routine-Prüfung R4 nur verlangte, dass die Abfrage
des Werkzeugs in der Doku-Zeile ENTHALTEN ist. R4 vergleicht jetzt auf Gleichheit; der volle Lauf wurde danach wiederholt.

## Live-Probe 21.12.2026 (nach der Nachbesserung, 22:27–23:02 UTC)

- `--schluessel`: `ELEVENLABS: fehlt` · `HEYGEN: fehlt` · `AZURE: Schlüssel abgelehnt (401)`, Exit 0, kein «NEU BEREIT» — wie
  erwartet, denn es ist noch kein Schlüssel hinterlegt (erste echte Gegenprobe). Rohantworten mit Platzhalter: alle vier Endpunkte
  antworten selbst mit 401 (`/v1/user/subscription`, `/v1/models`, `/v3/users/me`, `/v3/api_keys/self`). Der Zustand der Fassung vor
  Runde 1 (ohne `stufe`) wird gelesen und fortgeschrieben; kein Platzhalter und kein Azure-Wert im Zustand (geprüft).
- `--drive-neu` mit der Antwort auf die Abfrage der Routine (pageSize 100, 41 Einträge: 1 WAV, 22 alte Werbe-Tonspuren, 18 Ordner,
  kein `nextPageToken`): `0 neu · 1 bekannt · 22 ignoriert (alte Werbe-Tonspur …) · Unterordner 0`, kein `ABFRAGE PRÜFEN`
  (der Musikordner-Eintrag ist dabei). «Licht auf Gold» = Seed. Der Musikordner ist leer. Gespeichert wurden die 23 Audio-Einträge
  wörtlich aus der Antwort von 18:14 UTC (IDs gegen die frische Antwort abgeglichen) und die 18 Ordner-Einträge der frischen
  Antwort, gekürzt auf die Felder, die das Werkzeug liest.
- Gegenproben: dieselbe Suche mit der alten Abfrage (nur Audio) → gleiche Zahlen, dazu `ABFRAGE PRÜFEN` · leere Antwort `{}` →
  `0 neu · 0 bekannt · 0 ignoriert`, `ABFRAGE PRÜFEN` · Belegdateien des Prüfers `[Seite mit Token, {}]` und
  `[Seite mit Token, {"files": []}]` → beide ohne `UNVOLLSTÄNDIG`.
- `--pruefen` auf die echte Datei gegen den echten Musikordner: `schon da: suno-licht-auf-gold.wav (gleiche Bytes, sha256)`, Exit 3.
- Vorführung (dieselbe echte Datei, ihre echten Drive-Angaben, aber eine Vorführ-ID und ein leerer Musikordner):
  `neu · erstellt 2026-12-20T14:04:25Z laut C2PA com.suno.provenance createdAt · in der Pro-Zeit … · Suno-ID 0b911596-…`, Exit 0,
  dazu `LIZENZ: … Google-Drive-Datei … gefunden über den Titel «LuxeStyle · …», ausserhalb des Musikordners, dort angelegt
  2026-12-20T14:16:11Z; …` und `BESCHREIBUNG: Suno «Licht auf Gold»`. Mit genau diesen zwei Zeilen nimmt
  `tools/musik_aufnehmen.py … --trocken` die Datei an (Exit 0, «TROCKEN — nichts geschrieben», Ordner-Kopie unverändert).
- Zum Schluss (23:01 UTC) gegen den echten Zustand, nachdem ein Lauf gegen eine Kopie kein «NEU BEREIT» gezeigt hatte (ein
  Signal soll nicht von einer Probe verbraucht werden): dieselben drei Zeilen, Exit 0; `--drive-neu` wie oben; `--pruefen`
  Exit 3. Der echte Zustand trägt jetzt `stufe` 0 für alle Dienste und `musikordner_gesehen`; das Ledger ist unverändert
  (Kopfzeile + Seed); es gibt keinen Probe-Clip-Vermerk.

Selbsttest 179/179 grün · Mutation 99 von 99 Mutanten rot (voller Lauf auf dem Endstand, 22:54–23:00 UTC).

## Nachbesserung Runde 2 (21.12.2026 spät, zweiter Durchgang des unabhängigen Prüfers)

| Befund | Behebung | Selbsttest (rot ohne Behebung) |
|---|---|---|
| 1 (blockierend) Geldschranke zu weich: 0.06 USD = «ein Probe-Clip möglich», Vermerk verbraucht, Clip scheitert mit 402, nach Aufladen kein «NEU BEREIT» | Mindestguthaben 5 (`PROBE_MIN_GUTHABEN`): darunter «nur auflisten», Stufe 2, Aufladen meldet neu. Preis-Tor: `--probe-clip` nur mit `--preis`; Exit 4 bei Preis unbekannt (fehlt, `nan`, 0, negativ), Preis über dem Guthaben, Preis über 5 (`PROBE_MAX_PREIS`). Vermerk trägt den Preis. Der Preis kommt nur vom Betreiber (HeyGen nennt ihn nicht vorab, siehe «Preis des Probe-Clips») | A6 (3 Fälle, darunter «Guthaben 0.06»), B16 (2), P1, P10–P15, R14 |
| 2 Hauptweg tot (`heygen_clone.mjs`: 410/404), bezahlter v3-Aufruf frei gebaut | Routine ruft `heygen_clone.mjs` nicht mehr auf. Auflisten und Auftrag stehen als feste v3-Aufrufe da; der Körper des Auftrags ist eine Zeile, gleich der Konstante `PROBE_AUFTRAG` (Engine `avatar_iv`, 720p, 9:16 fest). 402 hat einen eigenen Schritt. Doku-Satz «v2 antwortet noch» berichtigt | R14 (2), R15 (2) |
| 3 Werkzeugfehler von `musik_aufnehmen.py` sperrt ein gutes Lied still | `fehler` zählt Versuche: nach dem ersten bleibt die Datei NEU, erst der zweite sperrt («GESPERRT»), und Schritt 3 meldet es | E12 (3), E13 (2), E14, R16 |
| 4 Echter curl-Weg ungetestet (Kopfwert in der Befehlszeile bliebe grün) | Block N: ein falsches `curl` im PATH protokolliert Argumente und stdin; geprüft werden «kein Kopfwert in den Argumenten», Kopfzeile über stdin, `--max-time`, User-Agent | N1–N4 |
| 5 Fehlertexte der Dienste wörtlich im Zustand (gespiegelter echter Schlüssel wäre nicht erkennbar) | `_meldung()`: jede Zeichenfolge ab 12 Zeichen mit Buchstaben und Ziffern oder ab 32 Zeichen wird zu «[gekürzt]»; gilt für Meldung, Fehlercode und Grund aller drei Dienste | C1, C3 (3) |
| 6 Jede ElevenLabs-401 = «fehlt» | «fehlt» nur bei `invalid_api_key` und `needs_authorization`; jede andere 401 = «unklar» mit Grund, Stufe bleibt. Die Routine vermerkt den Grund und meldet ihn beim zweiten Mal | A3 (3), B17 |
| 7 `--pruefen`: widersprüchliche Zeiten = «neu»; fehlende Drive-Zeit still übergangen | Widerspruch (gewählte Zeit in der Pro-Zeit, eine andere sicher ausserhalb) = Exit 5; mit `--drive-id` ist eine genaue Drive-Anlagezeit Pflicht, sonst Exit 5 | F25, F26, F27 (2) |

Belegt: Der neue Selbsttest lief zuerst gegen den Routine-Text von Runde 1 und war dort rot, genau in den sechs neuen
Routine-Prüfungen (R14 ×3, R15 ×2, R16; 6 von 218). Für jede Code-Behebung gibt es Mutanten «Runde 2: …» (17 Stück); jeder wird
vom Selbsttest rot. Drei alte Mutanten wurden an den geänderten Code angepasst (Nachladen, zweiter `--erledigt`-Aufruf).

Grenzen, bewusst: (a) Der Preis des Clips ist nicht messbar; die Schranken 5/5 USD sind eine vorsichtige Annahme. Stimmt der
vom Betreiber genannte Preis nicht, kann HeyGen trotz Tor mit 402 ablehnen (nichts belastet, Vermerk bleibt). (b) `_meldung()`
erkennt keinen Schlüssel-Rest unter 12 Zeichen (z. B. «…endet auf a1b2»). (c) Bei `fehler` zählt jeder `--erledigt`-Aufruf als
ein Versuch; die Routine ruft ihn je Lauf genau einmal.

## Live-Probe Runde 2 (21.12.2026, 23:37 UTC, gegen eine KOPIE des Zustands)

Der HeyGen-Schlüssel ist seit ca. 23:10 UTC hinterlegt. Der echte Zustand steht noch auf «fehlt» (Stufe 0) und wurde nicht
angefasst (Prüfsummen vorher/nachher gleich): das Signal «NEU BEREIT: heygen» soll der erste echte Lauf der Sitzung bekommen.

- Lauf 1: `NEU BEREIT: heygen` · `ELEVENLABS: fehlt` · `HEYGEN: da · API-Guthaben 0.06 USD (unter 5 für einen Probe-Clip) → nur
  auflisten` · `AZURE: Schlüssel abgelehnt (401)`, Exit 0. Zustand: heygen Stufe 2, `probe_clip` falsch. Lauf 2 gleich danach:
  dieselben drei Zeilen ohne «NEU BEREIT».
- `--probe-clip "Probe, 20 s"` (ohne und mit `--preis 2`): `KEIN PROBE-CLIP: die letzte Prüfung sagt «… → nur auflisten»`, Exit 4,
  kein Vermerk angelegt. In der Fassung vor Runde 2 hiess dieselbe Antwort «ein Probe-Clip möglich», Stufe 3.
- ElevenLabs: noch kein Schlüssel (401 `invalid_api_key`, Meldung «Invalid API key») = die Gegenprobe «fehlt».
- Rohmessungen mit dem echten HeyGen-Schlüssel (nur Lesen bzw. kostenlose Preisabfrage): `/v3/users/me` 200 (`wallet`, usd,
  0.06, `auto_reload.enabled` false) · `/v3/avatars/looks` 200 · `/v3/models/audio/voices?type=public&language=de` 200 ·
  `POST /v3/pricing/estimate` für `POST /v3/videos` 400 `invalid_parameter`, für `POST /v3/models/avatars` 422 `not_estimable`
  (unsupported_wallet). Kein bezahlter Aufruf.
- Kein Platzhalter und kein Azure-Wert im Zustand der Kopie (0 Treffer).

Selbsttest 218/218 grün · Mutation 116 von 116 Mutanten rot (voller Lauf 23:44–23:50 UTC und nach der letzten Test-Änderung noch einmal 23:51–00:02 UTC). Der erste volle
Lauf (23:31 UTC) liess einen alten Mutanten überleben: «Guthaben 0 erlaubt einen Clip» war durch das neue Mindestguthaben
wirkungsgleich geworden. A6 prüft jetzt auch den Grund («kein API-Guthaben»); danach der volle Lauf noch einmal.

## Nachbesserung Runde 3 (22.12.2026)

| Befund | Behebung | Selbsttest (rot ohne Behebung) |
|---|---|---|
| 1 (blockierend) Fester Auftrag mit `avatar_iv`, die gelistete Look-Sorte kann nur Avatar 6 → 400, Vermerk verbraucht | Engine kommt aus `supported_api_engines` des Looks; `--probe-clip` verlangt `--look` und `--engine`, liest den Look (GET) und vermerkt nur, wenn die Engine geht und die günstigste ist; «AUFTRAG:»-Zeile fertig; Routine filtert die Liste und fragt den Preis passend zur Engine | P16–P25, R14 (4) |
| 2 Jede HeyGen-401 = «fehlt» | «fehlt» nur bei `error.code` = `unauthorized`, sonst «unklar»; gleich in der Gegenprobe | A11 (4) |

Grenze: Ob HeyGen den Auftrag mit dieser Engine wirklich annimmt, zeigt erst der bezahlte Aufruf (nicht ausgeführt). Belegt sind
`supported_api_engines` der echten Looks und die Doku (nicht gelistete Engine = 400).

Selbsttest 236/236 grün · Mutation 138 von 138 Mutanten rot (voller Lauf 22.12. nach der Gegenprüfung; sie ergänzte P24, P25, A11). Lese-Probe mit den echten Looks (GET, gegen eine
Kopie des Zustands): Digital Twin + avatar_iii geht, avatar_iv dort «nicht die günstigste»; Foto-Avatar + avatar_iv «unterstützt
… nicht». Guthaben 0.06 USD: `--probe-clip` Exit 4, kein Vermerk.

## Offen

- `automation/heygen_clone.mjs` ruft `/v2/avatars` (410), `/v2/voices` (404), `/v2/video/generate` und `/v1/video_status.get` —
  abgeschaltet. Die Routine braucht die Datei seit Runde 2 nicht mehr (v3 direkt, fester Auftrag). Die Datei selbst umstellen
  oder stilllegen: gehört einem anderen Lauf, heute nicht geändert.
- Preis des Probe-Clips: der Betreiber muss ihn nennen (Listenpreise oben, «Preis des Probe-Clips»). Das
  echte Konto hat 0.06 USD, Nachladen aus: heute «nur auflisten». Ab 5 USD kommt «NEU BEREIT: heygen».
- Ein 402 nach dem Vermerk bleibt möglich, wenn der genannte Preis nicht stimmt. HeyGen belastet dann nichts; der Vermerk bleibt
  trotzdem (Löschen nur auf Wort des Betreibers).
- Azure-Schlüssel in der Umgebung antwortet 401 (Karte 4 auf der Betreiber-Seite).
- Routine noch nicht angelegt (macht die Sitzung); Vorschlag zweimal täglich, z. B. 07:17 und 19:17 Uhr Zürich.
- Suno-Abo: verlängert es sich am 20.01.2027, `PRO_BIS` und `ABO_BELEG` in `tools/medien_eingang.py` nach Sicht der Quittung
  nachtragen; bis dahin landen später erstellte Lieder bei «von Hand prüfen».
- HeyGen-Wallet: Die echte Antwort (21.12.) trägt `auto_reload: {"enabled": false}` = aus. Die Form «fehlt/null = nicht
  eingerichtet» ist weiter nur aus der Doku bekannt.
- Unterordner sind mit erfundenen Einträgen geprüft; der echte Musikordner hat noch keinen Unterordner.
- Karte auf der Betreiber-Seite: Unterordner im Musikordner sind jetzt erlaubt; Lieder nur aus dem eigenen Google-Konto
  hochladen (die Suche nimmt nur `owner = 'me'`).
- `tools/medien_eingang.py --selbsttest` in `tools/taegliche_pruefungen.py` aufnehmen (macht die Sitzung): er schlägt an, wenn
  `tools/musik_aufnehmen.py` eine neue Verweigert-Meldung bekommt oder der Routine-Text eine Grenze verliert.

## Routine-Text

Routine «Medien-Eingang», zweimal täglich. Arbeitsordner /home/user/aban-news-landing, Branch laut Sitzungsauftrag, nie direkt
auf main. Hintergrund: Der Betreiber hinterlegt Schlüssel für ElevenLabs (Stimme) und HeyGen (Avatar-Videos) als «Network secret»
im Proxy und legt Suno-Lieder in den Google-Drive-Ordner «LuxeStyle Musik (für Reels)». Diese Routine merkt das und arbeitet es ab.
Keine Zahlungen, keine Abos, kein Guthaben nachladen. Doku: dropship/MEDIEN-EINGANG-2112.md.

Schritt 1, Schlüssel. Führe aus: python3 tools/medien_eingang.py --schluessel. Die Ausgabe hat je Dienst eine Zeile (ELEVENLABS,
HEYGEN, AZURE). Davor steht «NEU BEREIT: elevenlabs» oder «NEU BEREIT: heygen», wenn ein Schlüssel neu ankommt oder mehr hergibt als
beim letzten Lauf (fehlendes Recht ergänzt, bezahlter ElevenLabs-Plan, HeyGen-Guthaben für einen Probe-Clip). «fehlt» und «unklar»
(Netz- oder Dienststörung) heissen: nichts tun, der nächste Lauf prüft wieder. Nennt eine «unklar»-Zeile einen 401-Grund in «…»,
lehnt der Dienst einen Schlüssel aus einem anderen Grund ab (gesperrt, Kontingent): im Journal vermerken; steht derselbe Grund
dort schon vom vorigen Lauf, dem Betreiber in einem Satz melden.
Bei «NEU BEREIT: elevenlabs» die ELEVENLABS-Zeile lesen. Sagt sie «da, Recht fehlt», kommt der Schlüssel an, ihm fehlt aber ein
Leserecht: dem Betreiber in einem Satz sagen, er soll dem Schlüssel im ElevenLabs-Konto bei den API-Schlüsseln das genannte Recht
geben. Sagt sie «nur Hörproben», hat das Konto kein Werberecht (Gratis-Plan, auch nicht mit Namensnennung): höchstens eine kurze
Hörprobe für den Betreiber, nichts davon in Reels oder Anzeigen. Sagt sie «Werbung erlaubt», einen Stimmen-Test planen und im
Journal festhalten (welche Stimme, für welche Reels, wie viele Zeichen; die Zeile nennt die freien Zeichen). Die Hausregel «Reels
ohne Voiceover» gilt weiter, bis der Betreiber anders entscheidet. Hörproben nur dem Betreiber vorspielen. Nichts veröffentlichen
und nirgends einplanen (keine Queue, kein Metricool), bis er ausdrücklich Ja sagt.
Bei «NEU BEREIT: heygen» die HEYGEN-Zeile lesen. Sagt die HEYGEN-Zeile «da, Recht fehlt», kommt der Schlüssel an, ihm fehlt aber
ein Recht (die Zeile nennt es, meist account:read): dem Betreiber in einem Satz sagen, er soll dem Schlüssel unter
https://platform.heygen.com/api-keys dieses Recht geben; sonst nichts tun. In jedem anderen Fall Avatare und deutsche Stimmen
auflisten, je ein Aufruf (beide lesen nur und kosten nichts; der Platzhalter wird vom Proxy durch den echten Schlüssel ersetzt):
curl -sS --max-time 30 -H "X-Api-Key: platzhalter-proxy" "https://api.heygen.com/v3/avatars/looks?ownership=public&avatar_type=digital_twin&limit=50"
curl -sS --max-time 30 -H "X-Api-Key: platzhalter-proxy" "https://api.heygen.com/v3/models/audio/voices?type=public&language=de&limit=50"
Die Liste ist absichtlich gefiltert: nur öffentliche HeyGen-Figuren vom Typ Digital Twin, denn sie können die günstigste Engine
Avatar III; den Filter nicht weglassen. Im Journal festhalten: Zahl der Avatare, zwei bis drei passende im Hochformat (Feld id,
preferred_orientation portrait, in supported_api_engines avatar_iii) und zwei
deutsche Stimmen (Feld voice_id). Sagt die Zeile «unter 5 für einen Probe-Clip», reicht das Guthaben nicht sicher für einen Clip:
keinen Clip; dem Betreiber in einem Satz sagen, dass ein Probe-Clip ab 5 USD API-Guthaben geht (nur die Auskunft, nichts
aufladen). Sagt die Zeile «automatisches Nachladen an oder unklar», ist Guthaben da, aber ein Clip könnte eine Abbuchung
auslösen: keinen Clip, dem Betreiber in einem Satz sagen, dass ein Probe-Clip erst geht, wenn er das automatische Nachladen im
HeyGen-Konto abschaltet.
Probe-Clip, in jedem Lauf zu prüfen, auch ohne «NEU BEREIT»: Sagt die HEYGEN-Zeile «ein Probe-Clip möglich», EINEN Probe-Clip
vorbereiten (Hochformat, Deutsch, höchstens 20 Sekunden gesprochen, das sind höchstens 300 Zeichen Text, ein echtes Produkt aus
dem Shop, ein Avatar und eine deutsche Stimme aus den Listen oben). Zuerst der Preis. HeyGen nennt ihn für diesen Aufruf nicht
vorab (die Preisabfrage pricing/estimate kennt ihn nicht). Er gilt nur, wenn er in dropship/MEDIEN-EINGANG-2112.md unter «Preis
des Probe-Clips» mit Datum und Wortlaut des Betreibers steht. Steht dort keiner, ist der Preis unbekannt: keinen Clip; nur beim
«NEU BEREIT: heygen» dieses Laufs dem Betreiber in einem Satz sagen, dass das Guthaben reicht und er den Preis eines
20-Sekunden-Clips (Avatar III, Digital Twin, 720p) bestätigen soll: laut HeyGen-Preisseite
https://help.heygen.com/en/articles/10060327 sind es 0.60 USD je Minute, also etwa 0.20 USD (Stand 15.12.2026). Den Preis nie
selbst schätzen oder aus dieser Zeile übernehmen. Mit Preis des Betreibers:
python3 tools/medien_eingang.py --probe-clip "<Produkt, Länge>" --preis <Preis in USD> --look <avatar_id> --engine avatar_iii
Der Aufruf liest zuerst den Look bei HeyGen (kostet nichts) und prüft, dass er die Engine kann und keine günstigere hat.
Nur bei Exit 0 weiter; der Aufruf vermerkt den Clip, bevor er bezahlt wird. Den Vermerk sofort sichern (git add
dropship/_medien_eingang*, git commit, git push) und erst danach den Clip beauftragen; ohne den Push kann ein Neustart des
Rechners den Vermerk verlieren. Der Auftrag ist genau EIN Aufruf: POST https://api.heygen.com/v3/videos. Der Körper kommt in eine
Datei im Scratchpad. Er hat diese Form:
{"type": "avatar", "avatar_id": "<avatar_id>", "script": "<Text>", "voice_id": "<voice_id>", "engine": {"type": "<engine>"}, "resolution": "<resolution>", "aspect_ratio": "9:16"}
Nimm ihn wörtlich aus der Ausgabezeile AUFTRAG: von --probe-clip (avatar_id, Engine und Auflösung sind dort schon eingesetzt) und
ersetze nur <Text> und <voice_id> (keine weiteren Felder, keine andere Engine, keine andere Auflösung, kein service_tier).
Senden mit
curl -sS --max-time 60 -X POST -H "X-Api-Key: platzhalter-proxy" -H "Content-Type: application/json" --data-binary @<Datei> https://api.heygen.com/v3/videos
Die Antwort trägt data.video_id; den Stand mit GET https://api.heygen.com/v3/videos/<video_id> abfragen (gleiche Kopfzeile,
höchstens 20 Mal im Abstand von 30 Sekunden). Antwortet der Auftrag mit 402 (insufficient_credit), reicht das Guthaben nicht für
den wahren Preis; HeyGen hat dann nichts begonnen und nichts belastet: nicht wiederholen, den Vermerk nicht löschen, dem
Betreiber in einem Satz melden. Exit 3 (schon einer vermerkt) oder Exit 4 (Preis unbekannt, Preis über dem Guthaben oder über
5 USD, kein Guthaben laut letzter Prüfung, Prüfung älter als 3 Stunden, Look nicht prüfbar oder Engine passt nicht): keinen Clip. Sagt die Zeile «nur auflisten»: keinen
Clip. Scheitert der Auftrag auf andere Weise, den Auftrag nicht wiederholen, den Vermerk nicht löschen und es dem Betreiber
melden (ob HeyGen etwas belastet hat, ist dann offen). Den Clip nur dem Betreiber zeigen. Nichts veröffentlichen
und nirgends einplanen (keine Queue, kein Metricool), bis er ausdrücklich Ja sagt.

Schritt 2, Suno-Lieder. a) Drive durchsuchen mit dem Konnektor-Werkzeug mcp__Google_Drive__search_files, excludeContentSnippets
true und pageSize 100, Abfrage genau so (eine Zeile; sie bringt die Unterordner des Musikordners mit und nur Dateien des
Betreiber-Kontos):
('1ygbZYokclJeYuT52ynfUIG_KNQtFM20d' in ancestors or title contains 'LuxeStyle ·') and (mimeType contains 'audio/' or mimeType = 'application/vnd.google-apps.folder') and owner = 'me'
Kommt ein nextPageToken zurück, mit pageToken weitere Seiten holen, bis keines mehr kommt; eine leere Antwort {} heisst: keine
weiteren Treffer. b) Die Antworten unverändert als Datei speichern (mehrere Seiten als JSON-Liste der Antworten), in einem neuen
leeren Ordner im Scratchpad, zum Beispiel drive-JJJJMMTT/suche.json. c) Ausführen: python3 tools/medien_eingang.py --drive-neu
<Pfad zu suche.json>. Jede Zeile, die mit NEU beginnt, ist ein neues Lied; die Spalten sind drive_id, Titel, Bytes, createdTime,
Namensvorschlag, Endung. Steht dort UNVOLLSTÄNDIG, die fehlenden Seiten holen, mit in die Datei nehmen und c) höchstens einmal
wiederholen; steht es dann noch da, im Journal vermerken und mit den NEU-Zeilen weitermachen (der nächste Lauf holt den Rest).
Steht dort ABFRAGE PRÜFEN, fehlt in der Suche der Musikordner selbst: die Abfrage aus a) wörtlich verwenden und a) bis c) höchstens
einmal wiederholen; steht es dann noch da, wurde der Ordner umbenannt, verschoben oder gelöscht: dem Betreiber in einem Satz
melden und nur die NEU-Zeilen bearbeiten. Zeilen mit IGNORIERT sind Audiodateien ausserhalb des Musikordners und seiner Unterordner
ohne den Titel «LuxeStyle · …» oder Dateien eines anderen Google-Kontos: nichts tun. d) Für jede NEU-Zeile der Reihe nach:
1. Die Datei mit mcp__Google_Drive__download_file_content (fileId = drive_id) holen und als Namensvorschlag plus Endung in einem
neuen leeren Ordner im Scratchpad speichern. Schlägt das fehl, nichts eintragen; der nächste Lauf versucht es wieder.
2. python3 tools/medien_eingang.py --pruefen <Datei> --drive-id <drive_id>. Exit 3 (schon da): python3 tools/medien_eingang.py
--erledigt <drive_id> --status schon-da --notiz "<die Ausgabezeile>". Exit 4 (vor dem Pro-Abo erstellt): --erledigt <drive_id>
--status verweigert --notiz "vor Pro-Abo erstellt, kein Werberecht". Exit 5 (von Hand prüfen, zum Beispiel keine Erstellzeit in
der Datei oder nach dem bekannten Abo-Ende): --erledigt <drive_id> --status von-hand --notiz "<die Ausgabezeile>", nicht aufnehmen
und in Schritt 3 dem Betreiber Titel und Grund nennen. Exit 2 (Datei passt nicht zur drive_id, oder drive_id fehlt im letzten
--drive-neu): nichts eintragen, die Datei neu holen. Exit 0: weiter; die Ausgabe hat die Zeilen LIZENZ: und BESCHREIBUNG:.
3. python3 tools/musik_aufnehmen.py --messen <Datei> und python3 tools/musik_aufnehmen.py --stimme-pruefen <Datei> ausführen.
4. Aufnehmen, alles in EINER Befehlszeile, die Texte aus Punkt 2 und 3 unverändert eingesetzt:
python3 tools/musik_aufnehmen.py <Datei> --name <Namensvorschlag> --quelle suno --stimmung ruht --beschreibung "<Text nach BESCHREIBUNG:>" --stimme "<Befund aus --stimme-pruefen, eine Zeile>" --lizenz "<Text nach LIZENZ:>"
«ruht» heisst: das Lied liegt bereit und rotiert noch nicht; in einen Pool (Warengruppe) kommt es erst nach einer Hörprobe der
Musik-Runde, mit demselben Aufruf und --stimmung <pool>.
5. Ergebnis eintragen. Exit 0: --erledigt <drive_id> --status aufgenommen --notiz "automation/music/<Namensvorschlag><Endung>".
Exit 2 (verweigert): --erledigt <drive_id> --status verweigert --notiz "<Grund aus der Meldung VERWEIGERT>". Beginnt der Grund
mit «Tempo unsicher», stattdessen --erledigt <drive_id> --status von-hand --notiz "<Grund aus der Meldung VERWEIGERT>"; das Lied
ist dann gut, nur das Tempo muss ein Mensch oder die Musik-Runde festlegen (derselbe Aufruf aus Punkt 4 mit --bpm). Antwortet
--erledigt mit AUFRUFFEHLER, lag der Fehler im Aufruf von Punkt 4, nicht im Lied: den Aufruf nach der Vorlage berichtigen und
einmal wiederholen; klappt es dann nicht, nichts eintragen (der nächste Lauf versucht es wieder) und im Journal vermerken. Exit 1
(Werkzeugfehler, zum Beispiel ffmpeg oder Platte): genau einmal --erledigt <drive_id> --status fehler --notiz "<Fehlertext>".
Antwortet der Aufruf mit «Versuch 1 von 2», bleibt die Datei neu und der nächste Lauf versucht es noch einmal: nichts melden, im
Journal vermerken. Antwortet er mit GESPERRT, ist das Lied nach zwei Werkzeugfehlern gesperrt, bis jemand seine Zeilen in
dropship/_medien_eingang.tsv löscht: in Schritt 3 melden.
e) Zum Schluss --drive-neu noch einmal laufen lassen: keine der bearbeiteten drive_id darf mehr als NEU erscheinen, ausser einer
mit AUFRUFFEHLER oder mit dem ersten Werkzeugfehler (die bleiben bewusst neu).

Schritt 3, Melden. Nur wenn etwas neu ist (eine Zeile NEU BEREIT, ein aufgenommenes, verweigertes oder von Hand zu prüfendes Lied,
ein nach zwei Werkzeugfehlern als GESPERRT gemeldetes Lied, ein vermerkter Probe-Clip, eine der Meldungen aus Schritt 1), dem
Betreiber EINEN Satz schreiben, zum Beispiel: «2 Suno-Lieder aufgenommen, sie ruhen bis zur
Hörprobe; HeyGen-Schlüssel ist da, Guthaben 0, Avatare aufgelistet.» Sonst nichts melden; «fehlt» und «unklar» sind kein Grund
für eine Meldung.

Schritt 4, Sichern. Bei Neuem eine kurze Zeile oben in GEDAECHTNIS-JOURNAL.md. Dann git add GEDAECHTNIS-JOURNAL.md
dropship/_medien_eingang* und, falls aufgenommen wurde, die neue Datei in automation/music sowie automation/music/CREDITS.txt,
automation/music/_einstiege.json, automation/music/_fenster.json und automation/music/_stimmung.json (nichts anderes aus diesem
Ordner, dort arbeiten auch andere Läufe). Danach git commit mit einer kurzen Nachricht «Medien-Eingang: …» und git push auf den
Branch der Sitzung. Heruntergeladene Dateien im Scratchpad nicht committen.
