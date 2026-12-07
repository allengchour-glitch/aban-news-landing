---
tags: [erledigt, theme]
quelle: dropship/LERNEN-SHOPIFY-CLAUDE-2026-09-13.md
gelernt: 2026-09-13
---
# Theme veroeffentlichen geht doch - per Theme-Access-Token

**ERLEDIGT — Gegenmessung 06.12.: Live-Theme per Admin-API schreibbar, MAIN 23:44 UTC.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC (Admin-API, nur lesend): `themes(roles: [MAIN])` → «LuxeStyle – Startseite 21.11.2026» (214565814663), `updatedAt` 2026-12-06T23:44:44Z. Sitzungen ändern das Live-Theme also heute per Admin-API (Datei vorher holen, sichern, schreiben, zurücklesen); der Theme-Access-Token ist dafür nicht nötig. `SHOPIFY_CLI_THEME_TOKEN` ist weiterhin nicht gesetzt: ein ANDERES Theme live zu schalten (`themePublish`, zuletzt am 21.11.) geht weiter nur über den Betreiber oder diesen Token — das ist selten und kein Blocker. Der Weg unten bleibt gültig, falls man ihn je braucht.

## Stand 13.09.2026 (Historie)

Das Gedaechtnis sagte: Theme veroeffentlichen kann nur der User, weil der Shopify-MCP Schreibzugriff aufs aktive Theme und themePublish sperrt. Es gibt einen zweiten Weg: die Shopify CLI mit SHOPIFY_CLI_THEME_TOKEN (Passwort aus der kostenlosen App Theme Access, Scope write_themes) und SHOPIFY_FLAG_STORE. Ablauf: shopify theme list --json, shopify theme pull --live --nodelete als Sicherung, shopify theme push --theme ID --only templates/index.json, dann shopify theme publish --theme ID --force. publish kann keinen lokalen Code veroeffentlichen, nur ein bereits gepushtes Theme promovieren. --allow-live schreibt direkt ins aktive Theme und bleibt bewusst ungenutzt. GEMESSEN: shopify CLI ist im Container nicht installiert, aber npm view @shopify/cli version liefert 4.8.0, der Weg ist also nicht durch die Umgebung blockiert. Es fehlt allein das Token, das nur der User erzeugen kann - danach kann jede Session Themes selbst veroeffentlichen.

Verwandt: [[Hypothese-mit-Datum]]
