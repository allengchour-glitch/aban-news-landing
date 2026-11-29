# Titelvideo PC ruckelt (Besitzer 29.11.2026 «titelbild lagt auf pc»)

**Befund (gemessen):** Das Desktop-Video (`hero_scroll_desktop_url`, Shopify-Video bd45f8…, 1920×1080, 30 fps, 32 s, 11,4 MB) war eine Montage:
0–12 s Karussell flüssig (0 eingefrorene Bilder), ab 12 s Bogen-/Kartenszenen mit 33–56 von 60 eingefrorenen Bildern je 2 s (effektiv 2–7 Bilder/s),
harte Schnitte bei 12/16/18/20/24/28 s und ein harter Sprung an der Schleifennaht (Differenz 74/255). Das ist das «Laggen», nicht der PC.

**Fix (29.11. ~16:55 UTC):** nur die ersten 12 s (Frames 0–359 = eine volle Umdrehung; Naht 3,84 < normaler Schritt 6,74 → nahtlos),
H.264 High L4.0, CRF 24, GOP 60, faststart, ohne Ton → `luxe-hero-pc-karussell-2911.mp4` (3,97 MB, SSIM 0,9946),
CDN https://cdn.shopify.com/s/files/1/0943/6856/3585/files/luxe-hero-pc-karussell-2911.mp4?v=1795970965,
gesetzt in templates/index.json (Live-Theme) `sections.luxe_home.settings.hero_scroll_desktop_url`. Handy-Video unverändert.

**Rückweg:** `index.vor-pc-video-2911.json` (Live-Datei vorher) zurückspielen oder die Einstellung wieder auf
`https://cdn.shopify.com/videos/c/vp/bd45f8cab78849a5970b0fc8f9073cd8/bd45f8cab78849a5970b0fc8f9073cd8.HD-1080p-3.3Mbps-102249754.mp4` setzen.

**Regel:** Ein Titelvideo vor dem Einsetzen auf eingefrorene Bilder messen (Bilddifferenz je Frame < 0,15 = Duplikat) und die Schleifennaht prüfen.

## Gegenprobe (3 unabhängige Prüfer, 29.11. ~17:05 UTC) + Nachbesserung
- Bestätigt: neu 0 von 1009 Bildern eingefroren (alt 436, längster Stillstand 1,15 s), kein harter Sprung, gleicher Wiedergabetakt (Ruckeln lag im Inhalt, nicht im Decoder), weniger Stocken bei langsamer Leitung. Genau 1 Datei in Shopify Files, keine Reste.
- Rest: an der Naht läuft das Karussell ein Bild lang halb so schnell (Umdrehung = 359,48 Bilder) und Chrome hält beim Schleifensprung ~1 Bild (headless 33–167 ms), jetzt alle 12 s statt 32 s. Bewusst so gelassen (kein ganzzahliger Endframe besser; längere Fassung = grössere Datei).
- **Nachbesserung 17:12 UTC:** Desktop-Standbild `hero_campaign_image` = Bild 0 des Videos (`luxe-hero-pc-erstbild-2911.jpg`, MediaImage 78248418247047, 1920×1080, MAD zu Bild 0 = 0,36 statt 45,8) → beim Laden springt keine fremde Szene (Torbogen) mehr ein. Fokus unverändert 50 % 50 %. Rückweg: `index.vor-pc-standbild-2911.json` bzw. Einstellung zurück auf `shopify://shop_images/luxe-wohnen-standbild-20261121.jpg`.
- Nicht angefasst: Handy-Video `luxe-hero-handy-klein-1122.mp4` hat ab 12 s dieselbe Standbild-Montage und eine harte Naht (nur auf Zuruf ändern; die Produkt-Diashow mit Namenskarten ist jetzt nur noch am Handy zu sehen).
- Hinweis: `dropship/codex-rest-2911/workflow-ergebnis.json` nennt das Desktop-Video «Wohnen-Film» — falsch, bd45f8 war die Karussell-Montage.

## Handy-Video nachgezogen (29.11. ~20:30 UTC, Betreiber «push alles meisterwerk haft»)
Gemessen: das Handy-Video (`luxe-hero-handy-klein-1122.mp4`, 360×640, 32 s) hatte dieselbe Standbild-Montage ab 12 s (46–58 von 60 Bildern je 2 s eingefroren, 5 harte Schnitte, Naht 87,8 gegen Schritt 7).
Neu: erste 12 s (Frames 0–359, Naht 5,8 < Schritt 7,2) → `luxe-hero-handy-karussell-2911.mp4` (360×640, CRF 24, GOP 60, faststart, 446 KB, SSIM 0,9947), `hero_scroll_mobile_url` im Live-Theme. Handy-Standbild `hero_campaign_mobile_image` ist weiterhin Bild 0 (gleiche Szene). Geprüft im Handy-Browser (390 px, Touch): Datei lädt als einzige MP4, Dauer 12 s, läuft, `data-has-frame` gesetzt.
Rückweg: `index.vor-handy-video-2911.json` oder Einstellung zurück auf `https://cdn.shopify.com/s/files/1/0943/6856/3585/files/luxe-hero-handy-klein-1122.mp4?v=1795382554`.
