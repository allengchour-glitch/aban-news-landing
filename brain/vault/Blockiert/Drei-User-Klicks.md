---
tags: [nur-user, conversion, teilweise-erledigt]
quelle: CLAUDE.md, dropship/USER-CHECKLISTE.md
---
# Die drei User-Klicks

**TEILWEISE ERLEDIGT — Gegenmessung 06.12.: 6 von 8 erledigt, offen nur TikTok-Werbung.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC, je Punkt der Liste unten (alles nur lesend):

| Punkt (Stand 06/2026) | Stand 06.12.2026 | Messung |
|---|---|---|
| AGB-Domain-Fix | erledigt | alle 6 Shop-Richtlinien: 0× `aban-192`, 0× `luxestyle.com.co`; die AGB nennt `https://luxestyle.ch` (Richtlinien zusammen 25× luxestyle.ch); `dropship/VERALTETE-VERWEISE.md` existiert nicht (= kein Befund) |
| TikTok-Pixel `D8EKVR3C77U6KT5BTBD0` | offen, kein Blocker | der Konnektor sieht nur das Werbekonto «Luxestyle_adv» 7691398659300179974: 0 Pixel. Das Pixel hängt am alten Konto 7646349875793182738 (`campaign_get` = 40001 «No permission») |
| Conversion-Kampagne mit Budget | offen, Betreiber-Entscheid | 0 Kampagnen im sichtbaren Konto; TikTok-Werbung ist seit 09/2026 AUS (CLAUDE.md); das Business Center «Luxestyle_bc_p5gfcb» steht auf verification_status NOT_SUBMITTED |
| [[GitHub-Spam-Markierung]] | erledigt | Search-API ohne «spammy»-Fehler; 1'102 Schedule-Läufe |
| [[Live-Deploy]] | erledigt | abannews.com HTTP 200, carStandT = 7, Sitemap = main |
| Klaviyo-Sync | erledigt | Klaviyo-Metrik «Placed Order» (Shopify-Integration): 39 Ereignisse seit 01.09. (Sep 6 · Okt 12 · Nov 19 · Dez 2) |
| [[Reviews-Importer]] | erledigt (Token), Import gestoppt | `JUDGEME_PRIVATE_TOKEN` gesetzt; Import per Betreiber-Entscheid A (20.10.) gestoppt, Stopp auch auf main |
| [[Archiv-Bulk-Loeschung]] | erledigt | 161 archivierte Produkte (Juni: 4'381) |

**Was dem Betreiber bleibt:** nur die TikTok-Werbung, und nur wenn sie wieder starten soll. Der Weg steht in `dropship/BETREIBER-ANLEITUNG-0612.md`: Abschnitt «TikTok-Werbekonto: Vertrag/Zahlung abschliessen» und Abschnitt «Altes TikTok-Werbekonto … (`tiktok_altkonto`)» (dieselben Karten wie auf der Seite «Klickliste LuxeStyle»).

## Stand 06/2026 (Historie — überholt)

Nach [[Masse-ist-kein-Hebel]] sind das die einzigen verbleibenden echten Hebel am Shop — und
keiner davon geht autonom:

1. **AGB-Domain-Fix**
2. **TikTok-Pixel** — nur `D8EKVR3C77U6KT5BTBD0` verwenden (das Shopify-verbundene);
   `D8EQE4` und `D85BAG` ignorieren.
3. **Conversion-Kampagne mit Budget** — Ziel „Complete Payment", CH/Frauen/18–34/DE+FR,
   erst 20 CHF/Tag testen.

Weitere Nur-User-Punkte, die sich angesammelt haben:

- [[GitHub-Spam-Markierung]] — Einspruch bei support.github.com
- [[Live-Deploy]] — PAT in `/etc/abannews/deploy.env`
- **Klaviyo-Sync ist kaputt** (zeigt 0 Orders trotz 2 bezahlter) → App neu verbinden
- [[Reviews-Importer]] — `JUDGEME_PRIVATE_TOKEN` setzen
- [[Archiv-Bulk-Loeschung]] — Admin-Bulk-Löschung

Vollständig: `dropship/USER-CHECKLISTE.md`
