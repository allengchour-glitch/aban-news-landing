# Warenkorb: richtiger Betrag bis zum Gratisversand und Liechtenstein (27.12.2026)

**Stand: LIVE seit 27.12.2026, 22:02 UTC im Design `217034654087`** (Ja des Besitzers im Claude-Chat: «volle geldautomation» auf die gezielte Frage). Eingespielt über den Shopify-Anschluss, nicht mit `apply.mjs`: Es gibt darum keine Sicherung in `sicherung/`.

## Fehler (gemessen 27.12., 12:44 UTC)
Korb Wickel-Set 22.90 + Lampe 21.90 = CHF 44.80. Leiste, Zeile und Reihe zeigten «noch CHF 14.03», bis CHF 50 fehlen 5.20. Ursache: Die drei Stellen rechneten einen Rabatt von 10 bzw. 15 % auf den ganzen Korb voraus. So einen Rabatt gibt es seit Ende Oktober nicht mehr, der Mengenrabatt gilt nur für einzelne Artikel. Für Liechtenstein rechneten Leiste und Zeile mit dem Schweizer Tarif.

## Änderung
| Datei | vorher | nachher |
| --- | --- | --- |
| `layout/theme.liquid` (Leiste) | 58.83 bzw. 55.56 minus Warenwert | 50 minus Betrag nach Rabatt; Balken höchstens 99 %, solange etwas fehlt |
| `snippets/cart-summary.liquid` (Zeile) | gleiche alte Rechnung | gleiche neue Rechnung |
| `snippets/lx-warenkorb-ergaenzung.liquid` (Reihe) | «Für CHF 14.03 mehr gratis liefern» | «Mit einem dieser Artikel liefern wir gratis» oder «Kleine Artikel zum Dazulegen» |
| Leiste und Zeile, Liechtenstein (Marke `LX-LI-2712`) | CHF 4.90, gratis ab CHF 50 | CHF 14.90 je Bestellung, keine Gratisgrenze, dazu «Geschätzter Gesamtbetrag inkl. Versand»; nur ein Korb ganz ab Schweizer Lager ist auch dort gratis |
| `templates/cart.json`, Abschnitt `lux_cart_trust` (live seit 22:10 UTC) | Schweizer Lieferdatum auch für Liechtenstein | «Lieferung nach Liechtenstein in der Regel 15–45 Tage» |
| `layout/theme.liquid` (Suche), **nicht eingespielt** | alle französischen Artikel, Kategorien und Ratgeber für Google gesperrt | frei, wenn das Metafeld `luxestyle.fr_fertig` = `ja` steht (Marke `LX-FR-FERTIG-2712`, in `patch.mjs` mit `OHNE_FR` weglassbar) |

Schwelle, Versandpreise, Rabatte, Kasse und Sprachen bleiben gleich: Es ändert sich nur die Anzeige. Tarife für Liechtenstein GEMESSEN 27.12. in den Versandprofilen: allgemeines Profil CHF 14.90 ohne Gratisgrenze, «CH-Lager» und «Druck auf Bestellung» CHF 0.

## Geprüft
- `patch_test.mjs` (in der CI mit LiquidJS): Betrag, Balken, Reihe, Liechtenstein, Französisch, Einspielen, Rücknahme.
- Entwurf im echten Shopify-Design: 20 Fälle (Schweiz und Liechtenstein, Deutsch und Französisch, je fünf Körbe), alle richtig. Leiste: 44.80 → «noch CHF 5.20», Total 49.70; Liechtenstein 44.80 → Total 59.70.
- **Live mit echtem Artikel im Korb (27.12., 22:07 UTC):** Wickel-Set 22.90 → «noch CHF 27.10», Total 27.80. Liechtenstein (22:12 UTC): Total 37.80, «in der Regel 15–45 Tage», nur eine Lieferzeile. Prüfsummen der Dateien live gleich dem geprüften Entwurf.
- **Ungemessen:** Wirkung auf Käufe, echtes Handy.
- Bekannte Ungenauigkeit (schon vorher): Ein Korb nur aus Druckartikeln kostet an der Kasse keinen Versand, die Leiste zeigt trotzdem einen (kein Zeichen am Artikel).

## Nachtrag 28.12.2026 (Gegenprüfung von Muse)
Unter der Leiste mit dem richtigen Total samt Versand stand weiter «Geschätzter Gesamtbetrag» ohne Versand, also zwei Endbeträge. Neu heisst die Zeile «Total der Artikel» (Französisch «Total des articles»), nur der Text in `locales/de.json` und `locales/fr.json` ist geändert. Im leeren Korb entfällt das Lieferdatum (`templates/cart.json`). **LIVE seit 27.12.2026, 23:29 UTC** (Freigabe des Besitzers im Dialog). GEMESSEN von aussen direkt danach: Korb mit einem Artikel zu CHF 22.90 zeigt oben «Aktuell CHF 22.90 + CHF 4.90 Versand = CHF 27.80» und unten «Total der Artikel CHF 22.90», Französisch ebenso; im leeren Korb steht kein Lieferdatum. «Gesamtbetrag im Warenkorb» im Seitentext ist nur eine unsichtbare Beschriftung für Vorleseprogramme (`visually-hidden`).

## Zurück
Shopify: Onlineshop → Themes → «LuxeStyle – Hell mit Lampe 26.12.2026» → Code bearbeiten → ältere Fassung der Datei. Oder den Inhalt der Datei mit `rueckpatch(name, text, OHNE_FR)` aus `patch.mjs` umkehren.

## Lehren
1. **Vor einer neuen Anzeige alle Stellen durchsuchen, auch `templates/*.json`:** Ich baute eine Lieferzeit-Zeile ein, obwohl im Abschnitt `lux_cart_trust` schon ein genaueres Lieferdatum stand (mit Feiertagen und Annahmeschluss wie die Kasse). Zwei verschiedene Daten waren von 22:07:05 bis 22:08:53 UTC live, dann entfernt. Die Notiz dazu stand sogar in `dropship/nachtlauf-2712/README.md`, Lehre 33.
2. Die Vorschau zeigt den Entwurf nur beim ersten Seitenaufruf; Abfragen aus der Seite heraus liefern den alten Live-Stand. Für eine Probe Beispiel-Körbe aus einem Testfeld (`shop.metafields…`, JSON) in den kopierten Codeblock geben und danach alles löschen. `?country=LI` stellt das Lieferland um.

## Für die andere Shop-Sitzung
Der Wächter `warenkorb_einig.py` im Zweig der anderen Shop-Sitzung vergleicht den Balken mit dem alten Text und wird «Balken-Code ≠ Soll» melden: dort die Soll-Fassung nachziehen, nicht zurücksetzen. `apply.mjs` nicht mehr laufen lassen: Es würde zusätzlich die Google-Freigabe für Französisch einspielen, die der Besitzer nicht freigegeben hat.

## Französische Seiten freigeben (offen, braucht das Ja des Besitzers)
Erst wenn Titel, Text und Suchtext auf Französisch stehen und aktuell sind: Metafeld `luxestyle.fr_fertig` (einzeiliger Text) = `ja` am Artikel, an der Kategorie oder am Ratgeber setzen. Gemessen 27.12.: 273 Artikel, 179 Kategorien und 17 Ratgeber haben Titel und Text aktuell auf Französisch. Vor dem Freigeben je Seite ansehen: In den Kategorien stehen die Artikelnamen meist noch deutsch.
