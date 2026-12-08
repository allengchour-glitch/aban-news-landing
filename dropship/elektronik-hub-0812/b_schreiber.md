# B — Regelschreiber, Menü und Vorgeschichte des Hubs «Elektronik & Technik» (elektronik-technik)

Stand 08.12.2026 ~04:20 UTC, nur gelesen (nichts im Shop geschrieben, kein git-Schreibzugriff). TEILSTAND — wird weiter ergänzt (Container startet etwa alle 25 Minuten neu).

## Messung (Storefront, tools/elektronik_filter_wache.py --messen, 04:1x UTC)
- Hub sichtbar: 4'688 (Warnschwelle der Wächter 4'800, Shopify-Grenze 5'000).
- Filter auf dem Hub heute: Verfügbarkeit 2 · Preis 1 · Produkttyp 17 · Farbe 19 · Grösse 97 · kategorie 100 (am Deckel).

## Schritt 1 (Teilstand): wer schreibt die Regel?
- automation/filtergrenze_reparieren.py: hat den Hub NICHT im PLAN (nur fur-ihn, schmuck-uhren, wohnen-dekoration; 01.12. von Hand «schuhe»).
- automation/kategorie_rein_2.py (Aufseher täglich, SCHARF=1): CFG enthält den Hub NICHT («elektronik-laden» = Tag kat-laden ist ein anderer Handle).
- automation/kategorien_anlegen.mjs + automation/lib/kategorien.mjs: nur auf origin/main, nicht im Sitzungszweig; handbedient (LIVE=1), kein Zeitplan.
- tools/elektronik_filter_wache.py und automation/filtergrenze_wache.py: nur lesen.
