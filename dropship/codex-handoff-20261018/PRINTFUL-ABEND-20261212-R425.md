# Printful · Tassen-Einstieg am 12.12.2026, 19.10–19.12 Uhr Zürich

[DE](https://luxestyle.ch/products/keramik-tasse-selbst-gestalten?variant=55777979629953#lspod-start) und [FR](https://luxestyle.ch/fr/products/keramik-tasse-selbst-gestalten?variant=55777979629953#lspod-start) im mobilen Browser mit 390 × 844 Pixeln geprüft. Beide lieferten HTTP 200 und öffneten den Editor etwa 100 Pixel unter dem oberen Rand. Formular, Auswahl und Angebot stimmen bei 325 ml und CHF 22.90 überein. Das erste Foto zeigt den weissen Rohling mit Henkel links, kein bedrucktes Muster. Die 700 × 1000 Pixel grosse Shopreferenz und das archivierte Original von Printful 1320 zeigen dasselbe Motiv mit kleinen Kompressionsunterschieden. Das Galeriebild ist in Shopify keiner Einzelvariante zugeordnet.

Produkt 15422823465345. Die heute archivierten Shopify-SKUs, die Printful-Daten zu «White Glossy Mug» 19 und die Zuordnung in `pod/v6/maps/lspod-15422823465345.karte.json` ergeben folgende Grössen. Nur die erste Grösse wurde abends im Browser gewählt.

| Variante | SKU | Printful | Shop |
|---|---|---|---|
| 55777979629953 | 9365183_1320 | 11 oz | 325 ml |
| 55777979662721 | 9365183_4830 | 15 oz | 444 ml |
| 55777979695489 | 9365183_16586 | 20 oz | 591 ml |

## Korrektur für Claude Code

1. Öffentlich bindet die französische Tasse den Editor 6.4.0 mit Prüfsumme `e7e30bc231e6817f…` ein. Die französische Seite zeigt «Bearbeiten» und «Vorschau». Den Einstieg im Ratgeber beibehalten.
2. Lokal auf der aktuellen Tassen-Seite getestet. `pod-v640-fr.patch` plus `bestellwerte.patch` übersetzen die Knöpfe. Der Hinweis «Das Motiv läuft rund um das Gefäss» bleibt deutsch. Das betrifft auch die im R424-Entwurf zitierte Schaltfläche «Vorschau», die nach Umstellung «Aperçu» heisst. Den Ratgeber besser sprachunabhängig formulieren, etwa «Dans l’éditeur, vérifie le cadrage des visages dans l’aperçu avant de commander.»
3. Gegenprobe mit `fr-642-konsolidiert.patch` aus `dropship/codex-social/antwort/pod-v640-fr/` auf 6.4.2, lokaler Test-Hash `66e54d346e2887f635f557155d1f2e4d539c4a5331654e83c8a1a7fc76ae9adb`. Auf FR erscheinen zusätzlich «Le motif fait le tour du récipient. Laissez libre la zone près de l’anse.» und «Vérifier le bon à tirer». DE bleibt deutsch. Beide Sprachfassungen behalten die richtige Varianten-ID und 2700 × 1050 Pixel Druckfläche. Für einen reinen 6.4.0-Sprachpatch auch `HINWEIS_TEXTE.rundumdruck.fr` und die FR-Auswahl in `hinweisText` übernehmen. Ein Wechsel auf 6.4.2 verändert zusätzlich die Bedienoberfläche.
4. Die beiden Prüfungen ersetzten ausschliesslich im lokalen Browser die ausgelieferte Skriptdatei samt Integritätswert. Vor einer späteren Veröffentlichung eine eigene versionierte Datei und den vollständigen Vorschau- und Bestelldatentest vorsehen. Kein Upload, Warenkorb, Produktionswechsel oder Kauf.

Archivquellen vom 12.12. unter `/workspace/luxestyle-review/printful-1212/` sind `mugSelf.json`, `clothing/products-19.json` und `clothing/printful/variant-1320.jpg`. Lokale Shopreferenz `seo-weiter-1212/photo3.orig`.

**Lokaler Nachtrag 19.14 Uhr.** [Integrierter Sprachpatch für 6.4.0](https://github.com/allengchour-glitch/aban-news-landing/blob/de25e88b7880bd54d7ce6497919ee17f8deb7418/dropship/codex-social/antwort/pod-v640-fr/henkel/fr-640-konsolidiert.patch) ergänzt gegenüber dem bisherigen FR-Entwurf zwei Zeilen für den Henkelhinweis. [Fünf Offline-Browserproben](https://github.com/allengchour-glitch/aban-news-landing/blob/de25e88b7880bd54d7ce6497919ee17f8deb7418/dropship/codex-social/antwort/pod-v640-fr/henkel/test.log) bestanden, FR, fr-CH, de-CH und EN bei 390 Pixeln sowie fr-CH bei 1280 Pixeln. Druck-PNG, Fotopixel und Bestellwerte blieben bei der 325-ml-Tasse gleich. Rücknahme getestet, 6.4.2 unverändert. Keine Veröffentlichung.
