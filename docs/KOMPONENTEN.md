# Eingesetzte Komponenten und wer sie pflegt (Stand 06.12.2026)

Anlass: Ein TikTok (@floknowsai) zu zwei von KI gefundenen PHP-Sicherheitslücken. Merksatz daraus: wissen, welche Komponenten man einsetzt, wer Meldungen liest und Updates prüft, und die Pflege einplanen, bevor man etwas verkauft.

**Gemessen 06.12.2026:** 0 PHP-Dateien im Repo (die genannten Lücken betreffen uns nicht). Die Aussage über PHP gilt nur für dieses Repo; Dienste von Anbietern (Cloudflare, Stripe, Shopify) betreiben diese selbst.

| Komponente | Wo | Wer prüft Meldungen und Updates | Wie |
|---|---|---|---|
| GitHub-Actions (`actions/checkout@v4`, `setup-node@v4`, `setup-python@v5`, `upload-artifact@v4`, `cloudflare/wrangler-action@v3`, `android-actions/setup-android@v3`) | `.github/workflows/` | Dependabot-PRs montags (`.github/dependabot.yml`), Claude prüft und mergt bei grüner CI | wöchentlich, gruppiert |
| Entwicklungswerkzeuge (`html-validate`, `prettier`, `playwright`, `lighthouse`) | `package.json` (nur Dev, keine Laufzeit) | Dependabot wie oben | wöchentlich, gruppiert |
| `wrangler` 3.114.17 (festgenagelt per `npx wrangler@3.114.17`) | `cf-deploy-mainsite.yml` und weitere | **von Hand**: Dependabot sieht `npx`-Versionen nicht | Claude prüft bei Gelegenheit die Release-Hinweise; Update nur mit Deploy-Probe |
| Cloudflare Pages + Functions (JS), KV | `functions/`, Cloudflare-Konto | Cloudflare betreibt die Laufzeit; Code ist unser eigener, ohne Fremdpakete | Tests `functions/*.test.mjs` bei jedem PR |
| Stripe-API, Anthropic-API, Telegram, Klaviyo | `functions/_helfer.mjs` u. a. | Anbieter betreiben sie; Schlüssel nur als Secrets | Besitzer rotiert Schlüssel bei Verdacht |
| Python-Skripte (nur Standardbibliothek wo möglich) | `automation/`, `tools/` | Claude | Tests im CI |

**Regeln:** Ein Dependabot-PR wird nur bei grüner CI gemergt (die drei «Workers Builds»-Checks sind bekannt rot und zählen nicht). Meldet ein Anbieter oder GitHub eine kritische Lücke in einer dieser Komponenten, hat sie Vorrang vor allem anderen. **Offen:** wer im Urlaub übernimmt (Besitzer entscheidet); ob GitHub «Dependabot security alerts» im Konto eingeschaltet sind, ist von hier nicht lesbar (Besitzer prüft: Repo → Settings → Code security).
