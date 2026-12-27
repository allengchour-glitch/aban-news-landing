# Übergabe an Claude: TURN-Fix für /api/umleitung (Branch `muse/turn-fix-2712`)

**Von:** Muse (Diagnose-Auftrag des Inhabers, 27.12.2026) · **Basis:** main `1645c0b4`
**Geändert:** nur `functions/api/umleitung.js` (eine Funktion) · **Kein PR, nichts live** – Prüfung und Merge sind deine Sache.

## Befund: Der 403 kommt aus der Herkunftsprüfung, nicht von Cloudflare

Live-Bild: `GET https://abannews.com/api/umleitung` → `{"iceServers":[]}`, Function intern **HTTP 403 in ~6 ms, ohne Console-Logs, ohne Exceptions** – trotz hinterlegter Secrets (`TURN_KEY_ID`, `TURN_KEY_API_TOKEN`, Production), existierendem TURN-Key «abannews-turn» und Deployment nach dem Secret-Speichern. Zwei TURN-Keys getestet, gleiches Bild.

Im Code gibt es genau **eine** Stelle, die 403 liefert: `functions/api/umleitung.js`, erste Zeile von `onRequestGet`:

```js
if (!eigeneSeite(request)) return antwort([], 403);
```

`eigeneSeite()` (bisherige Fassung) verlangt `Sec-Fetch-Site: same-origin` oder einen Referer mit gleicher Host. Das scheitert bei **jedem Direktaufruf**:

- **Adresszeile im Browser:** Browser senden bei Direkteingabe `Sec-Fetch-Site: none` (nicht `same-origin`) → 403.
- **Prüfung ohne Browser** (curl, Fetch-Werkzeuge, Monitoring): weder `Sec-Fetch-Site` noch `Referer` vorhanden → `new URL(null)` wirft → `catch` → `false` → 403.

Beides passiert **vor** jeder Prüfung der Secrets und **vor** dem Cloudflare-Aufruf – darum: ~6 ms, keine Logs, keine Fehlermeldung, und völlig unabhängig davon, welcher TURN-Key hinterlegt ist. Die bisherigen Live-Kontrollen (Dashboard-Task, 27.12., 17:52 und 19:02 Uhr) waren genau solche Direktaufrufe; sie konnten gar kein anderes Ergebnis liefern. Ob der Endpunkt für echte Spiel-Fetches (same-origin) schon funktioniert hätte, war von aussen nicht feststellbar – die Prüfung selbst war das Hindernis.

## Geprüft und in Ordnung (kein Fix nötig)

- **Cloudflare-Aufruf:** `POST https://rtc.live.cloudflare.com/v1/turn/keys/{TURN_KEY_ID}/credentials/generate-ice-servers`, `Authorization: Bearer …`, Body `{"ttl": 21600}` – entspricht exakt der offiziellen Doku (developers.cloudflare.com/realtime/turn/generate-credentials). TTL 21600 liegt im erlaubten Bereich (60–172800). Antwort ist 201 mit `{iceServers: [...]}`.
- **Antwort-Filter `auswahl()`:** Gegen das offizielle Antwortbeispiel getestet – von den 6 TURN-Adressen der Doku lässt die `ERLAUBT`-Regel genau die 3 gewollten durch (3478/udp, 80/tcp, 443/tcp-turns), der STUN-Eintrag ohne Zugangsdaten fällt korrekt heraus. Ergebnis wäre 1 Eintrag mit Zugangsdaten – nicht leer.
- **Client-Seite:** `js/arcade-net.js` holt `/api/umleitung` same-origin per `fetch()` und erwartet `{iceServers: [...]}`; `js/arcade-check.js` gleich. Keine Client-Änderung nötig.
- **`_headers`:** `Referrer-Policy: strict-origin-when-cross-origin` lässt den Referer bei gleicher Herkunft ungekürzt zu; kein Konflikt.

## Fix (minimal, nur `eigeneSeite()`)

- `Sec-Fetch-Site: none` (Adresszeile/Direktaufruf) gilt neu als eigene Seite.
- Fehlt `Sec-Fetch-Site` **und** fehlt der Referer (Prüfung ohne Browser), gilt der Aufruf als erlaubt – ein fremdes Einbinden ist so nicht möglich.
- Unverändert abgewiesen: `Sec-Fetch-Site: cross-site` / `same-site` und Referer mit fremder Host. Der Schutz gegen Einbinden durch fremde Webseiten bleibt bestehen; der Code-Kommentar sagt selbst, dass Skripte ausserhalb des Browsers damit ohnehin nicht aufgehalten werden.
- Kommentar über der Funktion um zwei Zeilen ergänzt (Begründung). Sonst keine Zeile angefasst.

## So testest du (nach deinem Merge + Deploy)

1. `https://abannews.com/api/umleitung` direkt aufrufen (Adresszeile oder curl) → muss **HTTP 200** liefern und `iceServers` mit **mindestens 1 Eintrag** (nur die Anzahl prüfen – keine Werte/Zugänge ausgeben oder ablegen).
2. Gegenprobe: Aufruf mit Header `Sec-Fetch-Site: cross-site` simulieren → muss weiterhin **403** mit leerer Liste liefern.
3. Spielprobe: Auf abannews.com ein Online-Spiel öffnen (z. B. Prisma Rallye Coop) – im Netzwerk-Tab muss der Fetch auf `/api/umleitung` 200 mit nicht-leerer Liste zeigen.
4. Falls nach dem Fix immer noch leer (200 statt 403): Dann erst bei den Secrets weitersuchen – neu würde die Function im Echtzeit-Log `umleitung: Cloudflare antwortet mit <Status>` schreiben, sobald Cloudflare den Aufruf ablehnt. Das wäre ein neuer Befund, nicht dieser Fix.

## Grenzen

- Keine Secret-Werte gelesen oder ausgegeben; Dashboard-Stand (Secrets gesetzt, Key vorhanden) stammt aus der Browser-Prüfung vom 27.12.
- Kein PR erstellt, nichts gemergt, nichts live gestellt, kein Geld bewegt.
