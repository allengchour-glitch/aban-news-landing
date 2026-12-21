# Theme-Vorschlag: Ankündigungsleiste bis 24.12. auf 2 Botschaften (NICHT geschrieben, braucht Betreiber-Ja)

Live-Datei geholt 21.12.2026 ~14:45 UTC: Theme «LuxeStyle – Startseite 21.11.2026» (gid://shopify/OnlineStoreTheme/214565814663, MAIN),
`sections/header-group.json`, md5 `1b0a18b10fa9f7ddb298b0151cc0504c`, 13'663 Zeichen.
Sicherung (unverändert): `dropship/mehr-verkaeufe-2112/sections__header-group.json.live-2112`.

## Ist (Section `header_announcements_9jGBFp`, Typ header-announcements, 7 Blöcke, alle aktiv)
| Block | Text | Link |
|---|---|---|
| ls_announce_3 | 🇨🇭 Schweizer Shop · TWINT · Klarna (Rechnung) · 30 Tage Rückgabe (ausser selbst gestaltete Artikel) | – |
| ls_announce_xmas | 🎄 Frohe Festtage! Plüsch & Spielzeug ab Schweizer Lager – das Lieferdatum zeigt die Kasse | /collections/spielzeug-ch-lager |
| ls_announce_gk | 🎁 Geschenkkarte ab CHF 25 – kommt sofort per E-Mail, ideal für kurzfristige Geschenke | /products/luxestyle-gutschein |
| ls_announce_1 | Lieferung nur in die Schweiz & nach Liechtenstein · in der Schweiz gratis ab CHF 50 nach Rabatt | – |
| ls_announce_2 | –10% auf deine erste Bestellung mit Code WELCOME10 | – |
| ls_announce_4 | Kostüme ab Schweizer Lager – für Partys und die Fasnacht ab 11.11. (Lieferdatum auf der Produktseite) | /collections/kostueme-ch-lager |
| ls_announce_5 | Mengenrabatt bei ausgewählten Artikeln: ab 2 Stück –5%, ab 3 Stück bis –10% — automatisch im Warenkorb | – |

Zwei davon bewerben CH-Lager-Plüsch/Spielzeug/Kostüme (Betreiber: «ch lager sind doofe produkten») und laufen auch auf Schmuck-/Uhrenseiten.

## Diff (nur `disabled` und Reihenfolge; Texte bleiben, nichts gelöscht)
```diff
   "header_announcements_9jGBFp": {
     "blocks": {
       "ls_announce_3":    { ... },
-      "ls_announce_xmas": { "type": "_announcement", "settings": { ... } },
+      "ls_announce_xmas": { "type": "_announcement", "disabled": true, "settings": { ... } },
       "ls_announce_gk":   { "type": "_announcement", "settings": {
-          "text": "🎁 Geschenkkarte ab CHF 25 – kommt sofort per E-Mail, ideal für kurzfristige Geschenke",
+          "text": "🎁 Zu spät für die Post? Digitale Geschenkkarte ab CHF 25 – sofort per E-Mail",
           "link": "/products/luxestyle-gutschein" } },
-      "ls_announce_1":    { "type": "_announcement", "settings": { ... } },
+      "ls_announce_1":    { "type": "_announcement", "disabled": true, "settings": { ... } },
-      "ls_announce_2":    { "type": "_announcement", "settings": { ... } },
+      "ls_announce_2":    { "type": "_announcement", "disabled": true, "settings": { ... } },
-      "ls_announce_4":    { "type": "_announcement", "settings": { ... } },
+      "ls_announce_4":    { "type": "_announcement", "disabled": true, "settings": { ... } },
-      "ls_announce_5":    { "type": "_announcement", "settings": { ... } }
+      "ls_announce_5":    { "type": "_announcement", "disabled": true, "settings": { ... } }
     },
-    "block_order": ["ls_announce_3","ls_announce_xmas","ls_announce_gk","ls_announce_1","ls_announce_2","ls_announce_4","ls_announce_5"]
+    "block_order": ["ls_announce_gk","ls_announce_3","ls_announce_xmas","ls_announce_1","ls_announce_2","ls_announce_4","ls_announce_5"]
   }
```
Ergebnis bis 24.12.: 1) «🎁 Zu spät für die Post? Digitale Geschenkkarte ab CHF 25 – sofort per E-Mail» → Gutschein, 2) «🇨🇭 Schweizer Shop · TWINT · Klarna (Rechnung) · 30 Tage Rückgabe …».
Variante, falls WELCOME10 sichtbar bleiben soll: `ls_announce_2` aktiv lassen (dann 3 Botschaften).

## Achtung
- `ls_announce_xmas` gehört der Anlass-Wache (`automation/anlass_lieferzeit_wache.py`, «Band»): sie schreibt dessen Text. `disabled` fasst sie nach Code-Lesung nicht an — nach dem Schreiben einen Lauf `python3 automation/anlass_lieferzeit_wache.py` (trocken) prüfen.
- FR: Texte der Blöcke stehen in den Theme-Übersetzungen (locale fr); der GK-Text braucht dort «🎁 Trop tard pour la poste ? Carte cadeau numérique dès CHF 25 – immédiatement par e-mail».
- Der Auto-Modus blockt Live-Theme-Schreiben ohne ausdrückliches Betreiber-Ja (Lehre 21.12., Journal). Theme-Kopie geht nicht (20 Themes = Maximum).

## Rückweg
Sicherung `sections__header-group.json.live-2112` per `themeFilesUpsert` zurückspielen (vorher md5 der Live-Datei mit dem Stand nach dem Schreiben vergleichen).
Am 25.12. spätestens: `ls_announce_gk` auf den alten Text, Reihenfolge und `disabled` wie in der Sicherung.

## Messgrösse
Sitzungen mit Einstieg oder Seitenaufruf /products/luxestyle-gutschein (Basis 30 T: 0 Einstiege, CH+LI, Menschen); Bestellungen mit der Geschenkkarte 21.–24.12. (Basis 0).
