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
