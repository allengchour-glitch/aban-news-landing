# Startseite: ruhigere Produktanzeige (27.12.2026)

**Stand: LIVE seit 27.12.2026, 22:02 UTC im Design `217034654087`** (Ja des Besitzers im Claude-Chat: «volle geldautomation» auf die gezielte Frage). Prüfsummen live gleich dem geprüften Entwurf; Startseite von aussen gelesen: 20 Karten, alle Namen kurz, 0 Liquid-Fehler; Bilder Handy und PC angesehen.
Auftrag des Besitzers: «webseite kritik holen, produkten anzwige auf startseite», danach «ja mach alle 3 jetzt» und «volle geldautomation». Muse kam unabhängig zu denselben Punkten (Datei `MUSE_2026-12-27_2247_an-claude_kritik-startseite` im gemeinsamen Ordner).

## Was sich ändert (Theme `217034654087`)
| Stelle | vorher | nachher |
| --- | --- | --- |
| Kartennamen | bis sechs Zeilen, mitten im Wort getrennt | höchstens zwei Zeilen; kurzer Name aus dem Artikelfeld `luxestyle.kurzname`, sonst nach Regel gekürzt (nie bei «aus» und «mit», dort steht das Material) |
| Preis, Sterne, Link | brachen um | je eine Zeile |
| «Gern gekauft» | acht Artikel, einer davon ohne belegte Bestellung | acht Artikel, alle aus echten, bezahlten Bestellungen seit 01.11.2026 |
| Wischreihen | Silvester, Technik, Winter, Kleider | Technik; Silvester bis und mit 29.12., danach fällt die Reihe von selbst weg |
| Technik am PC | acht schmale Karten nebeneinander | zweimal vier |
| Silvester-Auswahl | ein Halloween-Set mit Totenköpfen | entfernt, Tags des Artikels berichtigt |

Neue Dateien: `theme/snippets__lx-karten-kurz.liquid`, `theme/snippets__lx-kurzname.liquid`. Geändert: `snippets/lx-edit-karte.liquid` (Name über `lx-kurzname`), `snippets/lx-hell-gekauft.liquid` (eine alte Stilzeile weg), `sections/lx-home-hell.liquid` (Marken `LX-REIHEN-2712`, `lx-karten-kurz`), `templates/index.json` (`hell_gekauft`).

## Kurze Namen pflegen
Artikelfeld `luxestyle.kurzname` (einzeiliger Text, höchstens rund 32 Zeichen, was es ist plus ein Merkmal). Gilt nur für die deutschen Karten der Startseite, der volle Name bleibt überall sonst. Gesetzt am 27.12. an 19 Artikeln.

## Zurück
1. `sections/lx-home-hell.liquid`: Zeile `{% render 'lx-karten-kurz' %}` entfernen und die Reihenliste auf `silvester|silvester-neujahr|silvester,tech|elektronik-technik|technik,winter|winter-kaelte|winter,dresses|damen-kleider|kleider` stellen.
2. `snippets/lx-edit-karte.liquid`: `{% render 'lx-kurzname', p: p %}` durch `{{ p.title | escape }}` ersetzen.
3. `templates/index.json`, `hell_gekauft`: rizinusol-wickel-wiederverwendbar-bauch-nacken, memory-foam-nackenkissen-schmetterlingsform-619900, gefutterte-jacke-mit-farbblocken-639300, rechteckige-acryl-spardose-628400, waben-katzenstreu-matte-ea1e49, antihaft-silikon-kuchenhelfer-set-602100, magnetisches-kabelloses-ladegerat-fur-handy-613400, kubanische-gliederkette-mit-strass-45-cm-629400.

Oder im Shopify-Admin: Onlineshop → Themes → «LuxeStyle – Hell mit Lampe 26.12.2026» → Versionen.

## Irrtum in meiner Kritik
«Noch keine Bewertungen» steht zwar im Seitentext, ist aber auf den Karten schon seit dem 26.12. ausgeblendet (`assets/luxe-edit.css`). Ich hatte nur den Text gelesen, nicht das Bild. **Regel: Kritik an der Anzeige immer am Bild prüfen.**

## Offen
- Direkter Warenkorb-Knopf auf Karten ohne Auswahl (Vorschlag Muse): nicht gebaut, zuerst die Wirkung dieser Änderung messen.
- Wirkung auf Käufe ungemessen. Vergleich in der Geld-Bilanz ab 05.01.2027 (Warenkörbe und Käufe mit Einstieg Startseite, nie Besucherzahlen: seit 18.12. zählen Programme als Menschen).
- Nach dem 29.12. bleibt nur die Technik-Reihe. Fasnacht wäre die nächste passende Reihe (Vorschlag, nicht gebaut).
