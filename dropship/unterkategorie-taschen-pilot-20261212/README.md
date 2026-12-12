# Shopify-Theme-Paket · Taschen & Accessoires ab Schweizer Lager

**Stand 12. Dezember 2026 · Vorschaupaket für Claude Code**

Dieses Paket setzt den redaktionellen Einstieg, die Kombination aus Tasche und Halskette und die deutsch-französische Auswahlhilfe als Liquid um. Es basiert auf dem am 12.12. bestätigten LuxeStyle-Haupttheme. Das alternative Template übernimmt das aktuelle native Produktgrid mitsamt Preislogik, Filtern, Karten und Pagination sowie den vorhandenen Abschnitt für Bewertungsassets. [Umsetzungsauftrag und Quellen](../codex-social/antwort/CLAUDE-AUFTRAG-UNTERKATEGORIE-TASCHEN-20261211.md)

## Dateien

- [Template `collection.lx-taschen-ch.json`](templates/collection.lx-taschen-ch.json) · Redaktionsabschnitte vor und nach dem vorhandenen Grid.
- [Section `lx-taschen-ch.liquid`](sections/lx-taschen-ch.liquid) · Responsives Hero, Originalbilder, zwei getrennte Variantenlinks und FAQ. Styling ist auf die Pilot-Section begrenzt.
- [Lokaler Test](qa-lx-taschen-ch.cjs) · Schema, Grid-Einbindung und Ausgabe für DE, FR, Schweizer CHF-Kontext und fehlende Warenverfügbarkeit.

## Das Set-up vor der Shopify-Vorschau

1. Shop und aktives Theme über `automation/main_theme.py` frisch identifizieren. Das aktuelle `main` und die Bewertungsassets im Vorzustand mit dem erzeugten alternativen Template vergleichen. Übernimm eine neuere native Struktur, falls sie sich zwischenzeitlich geändert hat.
2. Eine eigene unveröffentlichte Vorschaukopie oder ein autorisiertes Entwicklungstheme verwenden. Beim Zugriff am 12.12. belegte LuxeStyle Grow 20 von 20 Theme-Plätzen. Eine zusätzliche normale Theme-Kopie braucht einen vom Inhaber freigegebenen Platz. Ein autorisiertes Shopify-CLI-Entwicklungstheme zählt separat. [Shopify-Theme-Limit](https://help.shopify.com/en/manual/online-store/themes/adding-themes#requirements) · [Shopify-Entwicklungsthemes](https://shopify.dev/docs/storefronts/themes/tools/cli#development-themes)
3. Die beiden Theme-Dateien in ihre gleichnamigen Shopify-Ordner übernehmen. Das Template enthält die Handles und Varianten-IDs der bisherigen Pilot-Kombination. Im Theme-Editor die Produktreferenzen prüfen, falls Shopify einen Handle nicht automatisch auflöst.
4. Im Theme-Editor `collection.lx-taschen-ch` wählen und die veröffentlichte Elternkollektion «Ab Schweizer Lager» als Vorschauquelle öffnen. In diesem Modus rendert der Einstieg über `request.design_mode`. Das native Grid zeigt die vorhandenen Artikel der Elternkollektion. Der [vier Produkte umfassende Layoutentwurf](../codex-social/antwort/UNTERKATEGORIE-TASCHEN-VORSCHAU-20261211.html) dient als separate Referenz für die Kuratierung.
5. Für spätere produktive Zuweisung ist der vorgesehene Handle `taschen-accessoires-schweizer-lager`. Vier aktuelle Artikel, Verkaufskanal und Markt, Originalbilder, Varianten-IDs und aktiven Bestand an der Schweizer Location einzeln prüfen. Der Theme-Code prüft beim Rendern die hinterlegte Variante, ihr Bild, Bestandsverfolgung, Bestand, Verkaufsfähigkeit und die Schweizer Lagertags. Die gegenwärtige Location-Zuordnung bleibt eine Admin-Gegenprobe.
6. Den DE-/FR-Themerender und das native Filter-/Grid-Verhalten in der Shopify-Vorschau bestätigen. Die französische Produktseite der schwarzen Samt-Handtasche vor der FR-Freigabe frisch prüfen. Live-Zuweisung und interne Links gehören zur separaten Freigabe nach der Vorschau.

## Prüfergebnis

Sieben lokale Tests mit LiquidJS 10.31.0 waren grün. Sie prüfen eine H1, den sichtbaren Grid-Sprung, aktuelle Variantenpreise, lokalisierte Links, die Produkthinweise und das Ausblenden der Kombination, sobald eine Variante oder eine Preisvoraussetzung fehlt. Ein erzwungenes anderes Preisbeispiel im Test belegt, dass die Summe aus den Varianten berechnet wird. Beide nativ übernommenen Template-Abschnitte waren beim Abgleich inhaltlich identisch.

```sh
npm install --prefix .qa --no-save --no-package-lock --ignore-scripts --no-audit --no-fund liquidjs@10.31.0
node --test qa-lx-taschen-ch.cjs
```

Die Shopify-Abnahme im echten Theme-Renderer steht aus. Prüfpunkte sind dynamische Shop-Preise, Shopifys Bilderzeugung, native Filter, Fokus und Mobilansicht sowie Canonical, robots und Sprache auf DE und FR. Bereits zugeteilte Seiten des 80/86-SEO-Versuchs dienen nur als unveränderte Kontrollstichprobe. [Versuchszuteilung](../kollektionstexte-1207/zuteilung.json)
