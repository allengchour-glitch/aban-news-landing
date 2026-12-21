# Werbestil – wöchentliche Messung (alt vs. neu)

Stil-Stand «Maximum» live seit 20.12.2026 ~21:50 UTC (Git-Log automation/reel/). Urteil erst ab n >= 30 je Gruppe.

## Messung 2112 (Mo 21.12.2026, 06:18 UTC)

Fenster: 14.12.2026 06:18 UTC bis 21.12.2026 06:18 UTC. Gruppe «alt» = veröffentlicht vor 20.12. 21:50 UTC, «neu» = danach.
Quelle: Metricool-Konnektor, Marke Luxestyle (blogId 6227837, getBrandSettings), getAnalyticsDataByMetrics 21.12. ~06:20 UTC
(IG IGRE02/23/24/21/11, TikTok TKPO02/07/15/10/20, YouTube YTVP02/06/08/12). Zeitstempel Metricool = Europe/Zurich.

| Gruppe | Instagram Reels | TikTok | YouTube Shorts | Summe n |
|---|---|---|---|---|
| alt | 11 | 24 | 5 | 40 |
| neu | 0 | 0 | 0 | 0 |

**Urteil: zu wenig Daten** (neu n = 0 < 30). Laut `automation/reels_seed.csv` (posted_at) wurden nach 21:50 UTC erst 4 Reels an Metricool übergeben
(1× TikTok, 3× YouTube, 22:25–22:46 UTC); in den Metricool-Analysen ist bis 06:20 UTC keiner davon als veröffentlicht sichtbar, und Posts unter 24 h
zählen nach `social/_lernen.json` («methode») ohnehin nicht. Ob diese 4 schon im neuen Stil gerendert sind, ist nicht belegt.

### Vergleichsbasis alter Stil (für Messung 2812)
| Kanal | n | Aufrufe Median | Aufrufe Summe | Sehdauer Median (s) | Sehdauer Mittel (s) | Shares Summe |
|---|---|---|---|---|---|---|
| Instagram Reels | 11 | 52 | 688 | 2.11 | 2.34 | 0 |
| TikTok | 24 | 249 (ohne Ausreisser 247) | 104'209 | 1 | 1.5 | 4 |
| YouTube Shorts | 5 | 324 | 1'909 | 2 | 2.0 | 0 |

- TikTok: ein Ausreisser 16.12. 19:08 (98'866 Aufrufe, 4 Shares); übrige 23 Videos flach bei 57–271 Aufrufen (bekannt: TikTok-Aufrufe flach, darum lernt `_lernen.json` aus der Sehdauer).
- Instagram-Reichweite Median 48 Personen (IGRE11).
- Profilklicks: in den Metricool-Beitragsmetriken für IG-Reels/TikTok/YouTube nicht vorhanden (TKPO20 = Anteil Aufrufe aus dem Profil, 0 % ausser Ausreisser 3,7 %) → nicht gemessen.
- Langfristige Referenz (90 Tage, `social/_lernen.json` formate, Stand 21.12. 04:06 UTC): Median-Score IG-Reel 42.6 (n 120), TikTok 264 (n 208), YouTube 126 (n 119).
