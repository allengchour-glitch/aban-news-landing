# Lauf-Wächter (Cloudflare-Worker, nur lesen)

Warum: GitHubs Zeitplan ist «best effort» — Läufe verspäten sich (am 05.12.2026 kam der Lauf erst 13:14 UTC statt gegen 04:15) oder fallen ganz aus. Ein Wächter innerhalb des Laufs kann sein eigenes Ausbleiben nicht melden; dieser Worker sitzt ausserhalb.

Was er tut: einmal täglich (12:41 UTC) die öffentliche GitHub-API fragen (letzter abgeschlossener Lauf von `tages-update.yml`). Meldung per Telegram, wenn der Lauf älter als 30 Stunden ist, rot endete oder GitHub nicht lesbar antwortet. Bei Erfolg schweigt er (keine Zusatzmeldungen).

## Dein Schritt (nur du kannst ihn; ca. 3 Minuten)
1. `cd workers/lauf-waechter && npx wrangler deploy` (Cloudflare-Anmeldung wie beim Pinterest-Worker).
2. `npx wrangler secret put TELEGRAM_BOT_TOKEN` und `npx wrangler secret put TELEGRAM_CHAT_ID` (dieselben Werte wie die GitHub-Secrets).
3. Prüfen: Cloudflare → Worker → Trigger → «Cron ausführen» (bei grünem Lauf kommt nichts; zum Test `MAX_ALTER_H` kurz auf `1` setzen, es muss eine Telegram-Meldung kommen, danach zurück auf `30`).

Rückweg: Worker in Cloudflare löschen. Test: `node workers/lauf-waechter/worker.test.mjs`.
Nicht gemessen: echte Zustellung der Telegram-Meldung, Verhalten bei GitHub-Rate-Limit (60/h anonym, wir brauchen 1/Tag).
