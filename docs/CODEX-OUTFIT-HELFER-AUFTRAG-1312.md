# Auftrag an Codex: «Outfit-Helfer» für luxestyle.ch planen (13.12.2026)

**Betreiber, wörtlich:** «codex plant eine gute app oder seite … für webseite die virtuell outfit helfer oder so». Anlass: Google zeigt bei «outfit helfer» Anzeigen von Modesona («Kleidung virtuell anprobieren») und Outfittery (Stylingdienst).

## Ziel
Ein Plan (noch KEIN Bau), wie Besucherinnen auf luxestyle.ch ein Outfit zusammenstellen und kaufen: Helfer-Seite oder Shopify-App, die aus unserem Sortiment (Damen-/Herrenmode, Schuhe, Taschen, Schmuck) passende Kombinationen vorschlägt und alles mit einem Klick in den Warenkorb legt.

## Was der Plan beantworten soll
1. **Varianten im Vergleich** (je Aufwand, laufende Kosten, Risiko, erwartete Wirkung auf Warenkorb):
   a) eigene Seite `/pages/outfit-helfer` im Live-Theme (Liquid + JS): Fragen (Anlass, Stil, Budget, Grösse) → Vorschläge aus Kollektionen/Tags (`sort-*`, `kat-*`, seit 13.12. sauber gepflegt, siehe `automation/sort_tags_nachtragen.py` + `sort_tags_regeln.json`);
   b) fertige Shopify-App (virtuelles Anprobieren / «Complete the look») — Namen, Preis/Monat, CH-tauglich, Datenschutz (Fotos!);
   c) KI-Variante (Bild-basiert) — nur wenn ohne Kundenfotos-Speicherung möglich.
2. **Daten:** welche Produktfelder/Tags/Metafelder es braucht; wie neue CJ-Importe automatisch mitkommen.
3. **Messung:** Vorher/Nachher-Kennzahl (Sitzungen mit Warenkorb von der Seite, ShopifyQL), Abbruchregel.
4. **Grenzen:** keine Heilversprechen, keine Grössenzusagen, die CJ nicht belegt; Lieferzeit ehrlich (Direktversand 10–20 Werktage, ab Schweizer Lager 2–3); Theme-Änderungen nur in einer Kopie, Live erst nach Prüfung.
5. **Empfehlung:** EINE Variante mit Schritten, die Claude danach bauen kann.

## Abgabe
`dropship/codex-social/antwort/CODEX-OUTFIT-HELFER-PLAN-<datum>.md`, kurz (≤ 2 Seiten). Kein Kauf, kein App-Abo, keine Live-Theme-Änderung ohne Betreiber-Wort.

## Gleichzeitig wissen (Stand 13.12.2026)
- **Versand Schweiz unter CHF 50 jetzt CHF 4.90** (vorher 7.00), gratis ab CHF 50 nach Rabatt, Liechtenstein CHF 14.90. Betreiber-Entscheid 13.12., Test bis 31.12. Alle Texte (Seiten, Theme, JSON-LD) sind umgestellt; Wächter `faq_preis_wache.py` (VERSAND_PREIS=490), `google_org_richtlinien.py` (VERSAND_CHF=4.90), `faq_seiten_wahrheit.py` angepasst. Nirgends mehr «CHF 7» als Versandpreis schreiben.
- Neue Kollektion `spielzeug-vor-weihnachten` (CH-Lager-Spielzeug, 2–3 Werktage), Hinweis oben in Weihnachts-Kollektionen bis 25.12.

## Zusatz 13.12. (Social, zum Prüfen — nicht bauen ohne Claude-Absprache)
Bild-Reels schneiden auf Facebook viel besser ab als Video-Reels (Median-Score bild 90 / video 14, n 11/82, `bild_reel_auswahl.py --stand`), aber der Instagram-Poster (`metricool_tiktok_post.mjs NETZ=instagram`) plant IG+FB gemeinsam, und Instagram ist für Bild-Reels gesperrt (19.2 < 0.7 × 45.6). Idee: eigener Pfad NETZ=facebook nur für Bild-Reels. Vorher klären: Doppelpost-Regel (Inhalts-Sperre über Video-Basenames, CLAUDE.md Regel 10) und Format-Gate (`lib/social_formate.mjs`).
