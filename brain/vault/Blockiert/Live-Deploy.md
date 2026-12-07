---
tags: [erledigt, deploy]
quelle: CLAUDE.md
gelernt: 2026-08-29
---
# Der Live-Deploy von abannews.com steht

**ERLEDIGT — Gegenmessung 06.12.: abannews.com HTTP 200, carStandT = 7, Sitemap = main.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC: `curl -sL https://abannews.com/traumhaus` → HTTP 200, 1'601'274 Byte, `grep -c carStandT` = **7** (> 0 = live; das Fahrmodell kam NACH dem Stand 9394a0e vom 29.08.). Gegenprobe: die ausgelieferte `sitemap.xml` (2'667 URLs) trägt dieselben jüngsten `lastmod`-Werte wie `origin/main:sitemap.xml` (2'672 URLs; 03.12. ×2, 02.12. ×1, 01.12. ×2) und stimmt in 2'665 URLs überein (Vergleich ohne Endung `.html`) — der Deploy folgt also main. Die Ursache «Poller bekommt 404» ist weg ([[GitHub-Spam-Markierung]]). Die Kontrolle unten bleibt als Messbefehl gültig (`/traumhaus.html` leitet per 308 auf `/traumhaus`; beide Adressen: 200, 1'601'274 Byte, carStandT = 7).

## Stand 29.08.2026 (Historie — überholt)

**Seit 29.08.2026 ~03:00 UTC.** abannews.com zeigt den Stand von Commit `9394a0e`. Alles danach
— rund 90 Merges, die Chat-Entfernung, die Suche, das Fahrmodell, das dichtere Produktraster —
ist **nicht live**.

Ursache ist dieselbe [[GitHub-Spam-Markierung]]: der Hetzner-Poller
(`server/auto-deploy.sh`, Timer alle 3 min) fetcht **anonym** per HTTPS und bekommt 404.

## Fix — nur der User

Fine-grained PAT (Contents: read) als `GITHUB_TOKEN` in `/etc/abannews/deploy.env` legen, dann
`bash /opt/abannews/server/auto-deploy.sh`. Anleitung: `server/README.md`.

## Nicht erneut Stunden verbrennen

Cloud-Sessions haben keine Cloudflare- oder Server-Zugänge. Kontrolle, ob es wieder läuft:

```bash
curl -sL https://abannews.com/traumhaus.html | grep -c carStandT   # > 0 = live
```

Verwandt: [[abannews]]
