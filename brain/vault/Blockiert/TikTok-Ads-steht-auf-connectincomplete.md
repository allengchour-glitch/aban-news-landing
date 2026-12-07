---
tags: [erledigt, tiktok]
quelle: Session
gelernt: 2026-09-27
---
# TikTok Ads steht auf connect_incomplete

**ERLEDIGT — Gegenmessung 06.12.: Konnektor connected, 1 Werbekonto, 0 Pixel, 0 Kampagnen.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC (nur lesend): `ListConnectors` → «TikTok Ads» installState connected, enabledInChat true (auch «TikTok for Business» connected); `auth_advertiser_get` → ein Werbekonto «Luxestyle_adv» (7691398659300179974); `bc_get` → ein Business Center «Luxestyle_bc_p5gfcb» (7691398566996197382, Rolle ADMIN, verification_status NOT_SUBMITTED); `pixel_list_get` → 0 Pixel; `campaign_get` → 0 Kampagnen. Das alte Konto 7646349875793182738 («LuxeStyle CH Ads», Pixel `D8EKVR3C77U6KT5BTBD0`) bleibt ohne Zugriff (`campaign_get` = 40001 «No permission to operate advertiser»). Das ist KEIN connect_incomplete mehr, sondern die Betreiber-Karte `tiktok_altkonto` in `dropship/BETREIBER-ANLEITUNG-0612.md`; dort steht auch «TikTok-Werbekonto: Vertrag/Zahlung abschliessen» (nur falls TikTok-Werbung wieder starten soll; TikTok-Werbung ist seit 09/2026 AUS).

## Stand 27.09./01.10.2026 (Historie — überholt)

GEMESSEN 2026-09-27 ueber ListConnectors: das Konto hat vier Konnektoren - Google Drive (verbunden), Shopify (verbunden), Google Calendar (nicht verbunden) und TikTok Ads mit installState connect_incomplete, also angefangen und nicht fertig verbunden. Das Gedaechtnis fuehrt 'TikTok-Pixel + Conversion-Kampagne' seit dem 13.06. als einen der drei User-Klicks. Ob das dieselbe Baustelle ist, ist NICHT geprueft - aber nachsehen lohnt, weil dort echtes Werbegeld haengt. Nur der User kann eine Konnektor-Verbindung abschliessen.

Verwandt: [[Hypothese-mit-Datum]]

## Nachtrag 2026-10-01 (GEMESSEN)
Betreiber verband den Konnektor am 30.09. (ListConnectors: connected). In der neuen Session: `auth_advertiser_get` = leere Liste,
`bc_get` = 0 Business Center, `user_info_get` = «Luxestylech329» (core_user_id 7654698230689793044, angelegt ~23.06.2026),
`campaign_get` auf das bekannte Werbekonto 7646349875793182738 = Code 40001 «No permission to operate advertiser».
Verbunden ist also ein TikTok-for-Business-Login OHNE Zugriff auf «LuxeStyle CH Ads» (BC 7640770639476817938).
Weg: Konnektor trennen und mit dem BC-Admin-Login neu verbinden und im Zustimmungsschritt das Werbekonto ankreuzen —
oder im Business Center den Nutzer Luxestylech329 als Mitglied mit Zugriff auf das Werbekonto hinzufügen.
