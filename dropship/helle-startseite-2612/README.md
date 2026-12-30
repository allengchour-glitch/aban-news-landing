# Helle Startseite mit Lampe (26.12.2026)

**MAIN ist seit 26.12.2026 (ca. 07:40 UTC) `217034654087` «LuxeStyle – Hell mit Lampe 26.12.2026»** (Besitzer «ja bau die helle variante als kopie», «live»).
Vorher `214565814663` «LuxeStyle – Startseite 21.11.2026», jetzt unveröffentlicht: **nicht löschen, das ist der Rückweg** (Onlineshop → Themes → Veröffentlichen).

- Kopie des alten MAIN, nur vier neue Dateien und `templates/index.json` (Abschnitt `lx-home-hell` statt `luxe-edit-home`). Quellen: `theme/`.
- Titelbild Wasserwellen-Lampe (`luxe-hero-wasserwellen-lampe-2612.jpg`, Bild von Muse, mit den Shopfotos verglichen), drei Produkte daneben.
- «Gern gekauft»: nur Produkte mit echten Bestellungen seit 01.11.2026 (Einstellung `hell_gekauft`). M22-Drohne bewusst nicht (BAZL-Anfrage offen).
- 11 statt 17 Kategoriekacheln, vier Produktreihen (Silvester, Technik, Winter, Kleider), Ratgeber nur Deutsch und ohne Bilder (Artikelbilder passen teils nicht zum Thema).
- GEMESSEN: Höhe bei 390 px 20 131 → 8 542 px; Handy, PC, Französisch ohne JS- oder Liquid-Fehler; Startseite → Produkt → Warenkorb → Kasse erreicht (nichts bezahlt). Ungemessen: Wirkung auf Käufe, Safari, echtes Handy.
- Seit 27.12. gilt die ruhigere Produktanzeige: `dropship/startseite-anzeige-2712/README.md`. Die Reihe Silvester endet nach dem 29.12. von selbst.
- `rueckhol-0907` ist eine harmlose Chargen-Markierung; in den zwei handverlesenen Listen gilt sie darum nicht als Sperre.
- Der Besitzer hat am 26.12. neun alte Themes selbst gelöscht. Vor Theme-Arbeit immer `themes(roles:[MAIN])` lesen.

## Kaufweg (26.12.2026, ca. 07:48 UTC, Besitzer «mache weiter alles bis verkauf»)
- **Lange Auswahl am Handy:** neues Snippet `lx-auswahl-kompakt` plus eine render-Zeile vor `</body>` in `layout/theme.liquid`. Optionen mit mindestens zehn langen Textfeldern zeigen zuerst sechs ohne Ausverkauftes, Knopf «Alle … anzeigen». Kaufknopf der Wasserwellen-Lampe bei 390 px 1 840 → 1 271 px (GEMESSEN). Rückweg: render-Zeile entfernen.
- SEO-Titel von Sonnenaufgangs-Wecker und Katzenhängematte waren mitten im Satz abgeschnitten, korrigiert.
- **Werbung bringt keine Besuche (GEMESSEN 26.12.):** Meta buchte am 25.12. rund CHF 24 ab; seit 24.12. zwei Sitzungen auf der Lampenseite, keine auf Wecker und Smartwatch, keine mit `utm_campaign=top`. Ursache unbekannt, Muse liest den Werbeanzeigenmanager ab.
- Shopify stuft seit 25.12. 44 402 von 46 350 Sitzungen als Bots ein (`human_or_bot_session`): Auswertungen immer damit filtern.
- Metricool 26. bis 30.12.: Muse-Videos (Lampe, Wecker, Smartwatch, Fotodrucker) ersetzen je einen Beitrag auf TikTok, Instagram und Facebook.
