# Medien-Eingang: Schlüssel und Suno-Lieder (21.12.2026)

Betreiber 21.12.2026: «suno.ai elvenlabs und heygen, du darfst alles brauchen für mehr verkäufe», dann «alles einrichten mit
anleitung und link». Die Betreiber-Seite hat vier Anleitungs-Karten (ElevenLabs- und HeyGen-Schlüssel als «Network secret»,
Suno-Lieder in den Drive-Ordner «LuxeStyle Musik (für Reels)», optional neuer Azure-Schlüssel).

## Wozu

`tools/medien_eingang.py` merkt, wann etwas davon angekommen ist, und nur dann:

- **Schlüssel:** Ein «Network secret» lesen wir nie. Der Proxy setzt es in jede Anfrage an den Host ein und ersetzt dabei den
  Platzhalter in der Kopfzeile. Ob es da ist, zeigt nur die Antwort eines **kostenlosen Lese-Endpunkts**: 2xx = da, 401 = fehlt.
- **Suno-Lieder:** Repo-Skripte lesen kein Drive. Die Sitzung speichert die Drive-Suche als JSON-Datei; das Werkzeug entscheidet,
  was neu ist, und führt das Ledger. Herunterladen und Aufnehmen macht die Sitzung (Routine unten).

## Aufrufe

| Aufruf | Ergebnis |
|---|---|
| `--schluessel [--json]` | je Dienst eine Zeile (ELEVENLABS, HEYGEN, AZURE), davor genau einmal «NEU BEREIT: elevenlabs\|heygen» beim Wechsel von nicht-da auf da. Zustand `dropship/_medien_eingang.json` (nie ein Schlüssel). Exit 0, auch bei «fehlt». |
| `--drive-neu <suche.json> [--json]` | Zeilen `NEU` (drive_id, Titel, Bytes, createdTime, Namensvorschlag, Endung), `BEKANNT`, `IGNORIERT` (nur «weder im Musikordner …»), Summe `DRIVE: …`, bei fehlenden Seiten `UNVOLLSTÄNDIG`. Legt das Ledger `dropship/_medien_eingang.tsv` beim ersten Mal mit Kopfzeile und Seed an, schreibt sonst keine Zeile. |
| `--pruefen <datei> [--json]` | Exit 3 «schon da: <datei>» (gleiche Bytes oder gleiche Suno-ID in `automation/music/`) · Exit 4 «vor Pro-Abo erstellt (kein Werberecht)» · Exit 0 «neu · erstellt …». Liest nur. |
| `--erledigt <drive_id> --status aufgenommen\|verweigert\|schon-da\|fehler [--titel] [--bytes] [--notiz]` | hängt eine Ledger-Zeile an (Titel und Bytes aus dem letzten `--drive-neu`, wenn nicht angegeben). Gleiche ID + gleicher Status ein zweites Mal: ändert nichts. Exit 2 bei ungültiger ID. |
| `--selbsttest` / `--mutation` | Kopie an anderem Pfad, umgelenkte Pfade (`MEDIEN_EINGANG_ZUSTAND`, `MEDIEN_EINGANG_LEDGER`, `LUXE_MUSIK_DIR`, `LUXE_REPO`), Netz-Attrappe (`MEDIEN_EINGANG_NETZ_ATTRAPPE`). |

## Statuswerte

- **ElevenLabs:** `da` (Plan, Werberecht ja/nein, freie Zeichen) · `da, Recht fehlt` (401 `missing_permissions` oder
  403 `insufficient_permissions`: Schlüssel kommt an, ihm fehlt z. B. `user_read`; zweite Probe `/v1/models` bestätigt; Plan
  unbekannt → nur Hörproben) · `fehlt` (401) · `unklar` (Netz, Zeitüberschreitung, 429, 5xx, 403 ohne Rechte-Hinweis, 401 ohne
  JSON des Dienstes = vermutlich Proxy, 200 ohne `tier`, Widerspruch der zweiten Probe). Werberecht nur, wenn `tier` nicht
  `free`/`trial` und Abo-Status nicht `free`/`free_disabled`/`incomplete`.
- **HeyGen:** `da` mit Guthaben (Wallet `remaining_balance`, Abo `premium_credits` + `add_on_credits`, nutzungsbasiert
  Deckel minus Verbrauch; ohne Deckel = unbekannt) → «ein Probe-Clip möglich» nur bei Guthaben > 0, sonst «nur auflisten» ·
  `fehlt` (401/403 mit HeyGen-Fehlerobjekt) · `unklar` (Netz, 404, 5xx, Antwort ohne `data`, 401 ohne Dienst-Antwort).
- **Azure:** `da` (Stimmen gezählt) · `abgelehnt` (401) · `fehlt` (`AZURE_SPEECH_KEY` nicht gesetzt) · `unklar`.
- **«NEU BEREIT»:** nur ElevenLabs und HeyGen; Vergleich mit dem letzten **bekannten** Stand (ein «unklar» dazwischen löst
  nichts aus). Erst wird der Zustand gespeichert, dann gemeldet — scheitert das Speichern (Exit 1), kommt die Meldung beim
  nächsten Lauf, nie zweimal.
- **Drive neu** = Audio (`audio/*`), höchstens 50 MB, nicht im Papierkorb, Eltern-Ordner = Musikordner
  `1ygbZYokclJeYuT52ynfUIG_KNQtFM20d` **oder** Titel «LuxeStyle · …», keine alte Werbe-Tonspur `LuxeStyle_…_atmo.aac`
  (Mai 2026, auch wenn sie im Ordner läge), drive_id nicht im Ledger. Doppelt gelieferte Einträge zählen einmal.
  Namensvorschlag `suno-<kebab>` wie `suno-licht-auf-gold.wav`; Umlaute vor jeder Normalisierung ersetzt (auch die
  zerlegte Mac-Form u + U+0308); besetzte Namen bekommen `-2`, `-3`.
- **Ledger-Status:** `uebernommen-suno-lauf-2112` (Seed: «Licht auf Gold», der andere Lauf hat es aufgenommen) ·
  `aufgenommen` · `verweigert` · `schon-da` · `fehler`. Jede Zeile macht die Datei «bekannt»; eine Zeile löschen = neu versuchen.

## Quellen der Endpunkte (geprüft 21.12.2026, Context7 und Microsoft Learn)

- ElevenLabs `GET https://api.elevenlabs.io/v1/user/subscription`, Kopfzeile `xi-api-key`; Felder `tier`, `character_count`,
  `character_limit`, `status` (free, free_disabled, incomplete, …):
  https://elevenlabs.io/docs/api-reference/user/subscription/get
- ElevenLabs Fehlerform `{"detail":{"status":"invalid_api_key",…}}`: https://elevenlabs.io/docs/help-center/technical/api-error-code-400-or-401 ·
  Fehlerarten (401 authentication_error, 403 authorization_error/insufficient_permissions): https://elevenlabs.io/docs/eleven-api/resources/errors ·
  401 `missing_permissions` bei fehlendem Schlüssel-Recht: https://elevenlabs.io/docs/changelog · zweite Probe: https://elevenlabs.io/docs/api-reference/models/list
- ElevenLabs Lizenz (Gratis-Plan ohne kommerzielle Lizenz, alle bezahlten Pläne mit):
  https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform
- HeyGen `GET https://api.heygen.com/v3/users/me`, Kopfzeile `X-Api-Key`, `billing_type` + `wallet`/`subscription`/`usage_based`:
  https://developers.heygen.com/docs/reference/get-current-user, https://developers.heygen.com/docs/user-profile ·
  401 `unauthorized`: https://developers.heygen.com/docs/error-codes · Schlüsselprobe laut HeyGen: https://developers.heygen.com/docs/api-key
- **Warum v3 statt `v2/user/remaining_quota`:** HeyGen schreibt «Replace GET /v1/user/me and GET /v2/user/remaining_quota with
  GET /v3/users/me»; v1/v2 sind seit 31.10.2026 abgekündigt und werden abgebaut («calls may fail intermittently»):
  https://developers.heygen.com/docs/endpoint-version-comparison. Gemessen 21.12.: v2 antwortet noch, aber mit
  `warning` «This v2 endpoint is Legacy … migrate to GET /v3/users/me». v3 liefert zudem die Abrechnungsart und das Guthaben.
- Azure `GET https://switzerlandnorth.tts.speech.microsoft.com/cognitiveservices/voices/list`, Kopfzeile
  `Ocp-Apim-Subscription-Key` (200 / 401 / 429 / 502): https://learn.microsoft.com/azure/ai-services/speech-service/rest-text-to-speech#get-a-list-of-voices
  (Region aus `AZURE_SPEECH_REGION`, nur `[a-z0-9]`, sonst switzerlandnorth).
- Gemessene 401-Antworten mit Platzhalter (21.12. ~18:00 UTC): ElevenLabs
  `{"detail":{"type":"authentication_error","code":"unauthorized","message":"Invalid API key","status":"invalid_api_key",…}}`,
  HeyGen v3 `{"error":{"code":"unauthorized","message":"Unauthorized",…}}`. Beide Hosts sind über den Proxy erreichbar.

## Was in der echten Suno-Datei steht («Licht auf Gold», sha256 a7af3a1b…)

Kein `ICRD`. Die WAV trägt (1) `LIST/INFO ICMT` = «made with suno; created=2026-12-20T14:14:03Z; id=0b911596-234a-49ed-9b5b-121fee983e86»
und `ISFT` = Lavf60.16.100, (2) am Ende einen `C2PA`-Block (13'641 Bytes) mit der Zusicherung `com.suno.provenance`
(`contentId` 0b911596-…, `createdAt` **2026-12-20T14:04:25Z**, Suno v6.1), signiert von «Suno Content Credentials»,
Zeitstempel DigiCert 2026-12-20 14:14:03Z. `--pruefen` nimmt die früheste genaue Zeit (C2PA 14:04:25, also nach dem Pro-Abo
13:55); ein reines Datum (`ICRD`) zählt nur ohne genaue Zeit. Die Suno-ID findet dasselbe Lied auch als MP3 wieder.

## Live-Probe 21.12.2026

- `--schluessel` (18:13 UTC): `ELEVENLABS: fehlt` · `HEYGEN: fehlt` · `AZURE: Schlüssel abgelehnt (401)` — wie erwartet,
  Exit 0, kein «NEU BEREIT». Zustand geschrieben, ohne Platzhalter und ohne Azure-Wert (geprüft).
- `--drive-neu` mit der echten Drive-Antwort (Abfrage wie in der Routine, pageSize 100, 23 Einträge): `0 neu · 1 bekannt ·
  22 ignoriert (alte Werbe-Tonspur)`; «Licht auf Gold» = Seed. Der Musikordner selbst enthält heute noch keine Audiodatei.
  Echtes Ledger = Kopfzeile + Seed. Ohne pageSize (10 je Seite) kam ein `nextPageToken`, und Einträge kamen über die Seiten doppelt.
- `--pruefen` auf die heruntergeladene Datei: `schon da: suno-licht-auf-gold.wav (gleiche Bytes, sha256)`, Exit 3.

Selbsttest 86/86 grün · Mutation 57 von 57 Mutanten rot.

## Offen

- `automation/heygen_clone.mjs` ruft `/v2/avatars`, `/v2/voices`, `/v2/video/generate` und `/v1/video_status.get` — alle
  abgekündigt. Ersatz laut HeyGen: `GET /v3/avatars`, `GET /v3/models/audio/voices`, `POST /v3/videos`, `GET /v3/videos/{id}`.
  Vor dem ersten bezahlten Clip nachziehen (heute nicht geändert, die Datei gehört einem anderen Lauf).
- Azure-Schlüssel in der Umgebung antwortet 401 (Karte 4 auf der Betreiber-Seite).
- Routine noch nicht angelegt (macht die Sitzung); Vorschlag zweimal täglich, z. B. 07:17 und 19:17 Uhr Zürich.

## Routine-Text

Routine «Medien-Eingang», zweimal täglich. Arbeitsordner /home/user/aban-news-landing, Branch laut Sitzungsauftrag, nie direkt
auf main. Hintergrund: Der Betreiber hinterlegt Schlüssel für ElevenLabs (Stimme) und HeyGen (Avatar-Videos) als «Network secret»
im Proxy und legt Suno-Lieder in den Google-Drive-Ordner «LuxeStyle Musik (für Reels)». Diese Routine merkt das und arbeitet es ab.
Keine Zahlungen, keine Abos, kein Guthaben nachladen. Doku: dropship/MEDIEN-EINGANG-2112.md.

Schritt 1, Schlüssel. Führe aus: python3 tools/medien_eingang.py --schluessel. Die Ausgabe hat je Dienst eine Zeile (ELEVENLABS,
HEYGEN, AZURE). Nur bei einem frischen Wechsel steht davor «NEU BEREIT: elevenlabs» oder «NEU BEREIT: heygen». «fehlt» und
«unklar» (Netz- oder Dienststörung) heissen: nichts tun, der nächste Lauf prüft wieder.
Bei «NEU BEREIT: elevenlabs»: einen Stimmen-Test planen und im Journal festhalten (welche Stimme, für welche Reels, wie viele
Zeichen). Sagt die ELEVENLABS-Zeile «nur Hörproben», darf nichts davon öffentlich verwendet werden, weder in Reels noch in Anzeigen
(der Gratis-Plan hat kein Werberecht, auch nicht mit Namensnennung); höchstens eine kurze Hörprobe für den Betreiber. Sagt sie
«Werbung erlaubt», nennt sie auch die freien Zeichen. Die Hausregel «Reels ohne Voiceover» gilt weiter, bis der Betreiber anders
entscheidet. Sagt sie «da, Recht fehlt», kommt der Schlüssel an, ihm fehlt aber ein Leserecht: dem Betreiber in einem Satz sagen,
er soll dem Schlüssel im ElevenLabs-Konto bei den API-Schlüsseln das genannte Recht geben.
Bei «NEU BEREIT: heygen»: Avatare und deutsche Stimmen auflisten mit
NODE_USE_ENV_PROXY=1 HEYGEN_API_KEY=platzhalter-proxy /opt/node22/bin/node automation/heygen_clone.mjs avatars
und mit demselben Anfang und am Ende voices german statt avatars. Der Platzhalter wird vom Proxy durch den echten Schlüssel
ersetzt; ohne NODE_USE_ENV_PROXY=1 geht Node nicht über den Proxy. Antwortet HeyGen mit 404 oder 410, sind die alten
v2-Adressen abgeschaltet: dann GET https://api.heygen.com/v3/avatars und GET https://api.heygen.com/v3/models/audio/voices
direkt abfragen (Kopfzeile X-Api-Key mit dem Wert platzhalter-proxy). Den Preis je Clip mit POST
https://api.heygen.com/v3/pricing/estimate rechnen (kostet nichts) und im Journal notieren. EINEN Probe-Clip (Hochformat,
Deutsch, höchstens 20 Sekunden, ein echtes Produkt aus dem Shop) nur, wenn die HEYGEN-Zeile «ein Probe-Clip möglich» sagt; bei
«nur auflisten» keinen. Jeden Clip vor einer Veröffentlichung dem Betreiber zeigen.

Schritt 2, Suno-Lieder. a) Drive durchsuchen mit dem Konnektor-Werkzeug mcp__Google_Drive__search_files, Abfrage
('1ygbZYokclJeYuT52ynfUIG_KNQtFM20d' in ancestors or title contains 'LuxeStyle ·') and mimeType contains 'audio/'
mit excludeContentSnippets true und pageSize 100. Kommt ein nextPageToken zurück, mit pageToken weitere Seiten holen, bis keines
mehr kommt. b) Die Antwort unverändert als Datei speichern (mehrere Seiten als JSON-Liste der Antworten), in einem neuen leeren
Ordner im Scratchpad, zum Beispiel drive-JJJJMMTT/suche.json. c) Ausführen: python3 tools/medien_eingang.py --drive-neu
<Pfad zu suche.json>. Jede Zeile, die mit NEU beginnt, ist ein neues Lied; die Spalten sind drive_id, Titel, Bytes, createdTime,
Namensvorschlag, Endung. Steht dort UNVOLLSTÄNDIG, fehlen Seiten: zurück zu a). Zeilen mit IGNORIERT sind Audiodateien ausserhalb
des Ordners: nichts tun. d) Für jede NEU-Zeile der Reihe nach:
1. Die Datei mit mcp__Google_Drive__download_file_content (fileId = drive_id) holen und als Namensvorschlag plus Endung in einem
neuen leeren Ordner im Scratchpad speichern. Schlägt das fehl, nichts eintragen; der nächste Lauf versucht es wieder.
2. python3 tools/medien_eingang.py --pruefen <Datei>. Exit 3 (schon da): python3 tools/medien_eingang.py --erledigt <drive_id>
--status schon-da --notiz "<die Ausgabezeile>". Exit 4 (vor dem Pro-Abo erstellt): --erledigt <drive_id> --status verweigert
--notiz "vor Pro-Abo erstellt, kein Werberecht". Exit 0: weiter; die Zeile nennt die Erstellzeit, wenn die Datei eine trägt.
3. python3 tools/musik_aufnehmen.py --messen <Datei> und python3 tools/musik_aufnehmen.py --stimme-pruefen <Datei> ausführen.
4. Aufnehmen: python3 tools/musik_aufnehmen.py <Datei> --name <Namensvorschlag> --quelle suno --stimmung ruht
--beschreibung "Suno «<Titel ohne LuxeStyle · und ohne Endung>»" --stimme "<Befund aus --stimme-pruefen, eine Zeile>"
--lizenz "Suno Pro des Betreibers seit 20.12.2026 13:55 UTC (Abo 20.12.2026–20.01.2027); Lied danach erstellt (<Erstellzeit aus
--pruefen, sonst: Erstellzeit nicht eingebettet>); vom Betreiber am <createdTime als TT.MM.JJJJ> in den Drive-Ordner «LuxeStyle
Musik (für Reels)» geladen; Suno-Terms «Permitted Commercial Use» (https://suno.com/terms, https://help.suno.com/en/articles/9601665),
geprüft <heutiges Datum>". «ruht» heisst: das Lied liegt bereit und rotiert noch nicht; in einen Pool (Warengruppe) kommt es erst
nach einer Hörprobe der Musik-Runde, mit demselben Aufruf und --stimmung <pool>.
5. Ergebnis eintragen. Exit 0: --erledigt <drive_id> --status aufgenommen --notiz "automation/music/<Namensvorschlag><Endung>".
Exit 2 (verweigert): --erledigt <drive_id> --status verweigert --notiz "<Grund aus der Meldung>"; ein Lied mit unsicherem Tempo
nimmt später die Musik-Runde von Hand auf (mit --bpm). Exit 1 (Werkzeugfehler): --erledigt <drive_id> --status fehler --notiz
"<Fehlertext>"; die Datei bleibt dann liegen, bis jemand ihre Zeile in dropship/_medien_eingang.tsv löscht.
e) Zum Schluss --drive-neu noch einmal laufen lassen: keine der bearbeiteten drive_id darf mehr als NEU erscheinen.

Schritt 3, Melden. Nur wenn etwas neu ist (eine Zeile NEU BEREIT, ein aufgenommenes oder verweigertes Lied), dem Betreiber EINEN
Satz schreiben, zum Beispiel: «2 Suno-Lieder aufgenommen, sie ruhen bis zur Hörprobe; HeyGen-Schlüssel ist da, Guthaben 0, Avatare
aufgelistet.» Sonst nichts melden; «fehlt» und «unklar» sind kein Grund für eine Meldung.

Schritt 4, Sichern. Bei Neuem eine kurze Zeile oben in GEDAECHTNIS-JOURNAL.md. Dann git add dropship/_medien_eingang.json
dropship/_medien_eingang.tsv und, falls aufgenommen wurde, die neue Datei in automation/music sowie automation/music/CREDITS.txt,
automation/music/_einstiege.json, automation/music/_fenster.json und automation/music/_stimmung.json (nichts anderes aus diesem
Ordner, dort arbeiten auch andere Läufe). Danach git commit mit einer kurzen Nachricht «Medien-Eingang: …» und git push auf den
Branch der Sitzung. Heruntergeladene Dateien im Scratchpad nicht committen.
