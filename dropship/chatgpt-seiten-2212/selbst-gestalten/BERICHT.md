# Selbst gestalten: ChatGPT-Landeseiten am Handy geprüft (22.12.2026)

**Kurz:** Alle 6 aktiven Seiten sind kaufbar. Mit Text und Foto kam ich im Handy-Browser (390 px) überall bis in den Warenkorb; es wurde nichts bestellt, der Warenkorb wurde jedes Mal geleert.
Geändert sind zwei falsche Sätze in Kollektionstexten. Zwei Stolperstellen liegen im Editor-Code und sind nur gemeldet.

| Seite | Befund | Beleg | Änderung | Rückweg |
|---|---|---|---|---|
| products/shirt-zum-selbstgestalten | Bild, Titel, Preis und «Jetzt gestalten» im 1. Bildschirm; «Kommt erst nach Weihnachten an», Lieferung 5.–14. Jan. im 2. | Warenkorb: Weiss / S, CHF 27.90, Druckdatei dran; Farbwechsel auf Schwarz kommt in der Prüfansicht an | keine | – |
| products/unisex-hoodie-selbst-gestalten | wie oben, Lieferung 8.–22. Jan. | Warenkorb: Sweatshirt / S, CHF 39.90, Druckdatei dran | keine | – |
| products/spiral-notizbuch-selbst-gestalten | wie oben | Warenkorb: CHF 28.90, Druckdatei Vorderseite dran (Rückseite nicht gestaltet) | keine | – |
| products/tasse-zum-selbstgestalten | wie oben | Warenkorb: 325 ml, CHF 22.90, Druckdatei dran | keine | – |
| products/samsung-huelle-selbst-gestalten | Galaxy S20 ist vorgewählt; «Zuerst dein Design gestalten» liegt erst bei 2233 px, die klebende Leiste gleicht das aus | Warenkorb: Hartschale matt / S20, CHF 29.90; Wechsel auf S24 kommt in der Prüfansicht an | keine (Reihenfolge der Modelle nur gemeldet) | – |
| products/mauspad-selbst-gestalten | wie oben | Warenkorb: CHF 25.90, Druckdatei dran | keine | – |
| products/magnet-zum-selbstgestalten | Entwurf, Personalisierung gesperrt; Weiterleitung auf collections/selbst-gestalten geht, dort gibt es keinen Magnet und keinen Hinweis | Admin-API, Browser | keine (Status darf nicht geändert werden) | – |
| products/buegeltransfer-selbst-gestalten | wie beim Magnet | Admin-API, Browser | keine | – |
| collections/selbst-gestalten | Passende Ware ab dem 1. Bildschirm. Der Text versprach aber «Magnete ab CHF 16.90», obwohl der Magnet nicht kaufbar ist | Admin-API: Magnet = Entwurf; Aufkleber aktiv ab CHF 17.90 | DE + FR: «Aufkleber gibt es ab CHF 17.90» | `aendern.py --zurueck --scharf` |
| collections/sg-accessoires (Brotkrumen-Link der Samsung-Seite, nicht in der Auftragsliste) | Text bot «Bügeltransfers» an, die es dort nicht gibt | Admin-API: aktiv nur Samsung-Hülle, iPhone-Hülle, Aufkleber | DE: «iPhone®-Hülle, eine Samsung-Hülle oder individuelle Aufkleber» (keine FR-Fassung vorhanden) | wie oben |

`automation/pod_editor_qa.mjs`: 15 Editor-Produkte, 0 Befunde. Keine Browserfehler. Keine der geänderten Kollektionen gehört zum Textversuch (`kollektionstexte-1207/zuteilung.json`).

## Nur gemeldet: Editor-Code (nicht geändert)

1. **Foto verdeckt den Text.** Wer zuerst Text und dann ein Foto einfügt, sieht den Text nicht mehr: Das Foto kommt mittig nach oben und deckt ihn ganz zu. So auf allen 6 Seiten, auch in der
   verbindlichen Druckdatei; der Warenkorb nennt den Text trotzdem. «Text antippen → ↑ Vorne» behebt es (auf Shirt und Samsung geprüft). Vorschlag: ein neues Foto unter vorhandene Texte legen.
2. **Schwarzer Text auf schwarzem Shirt.** Die Schrift ist mit #111111 vorgewählt, auch wenn Schwarz gewählt ist; die Druckdatei zeigt sie auf hellem Karomuster gut lesbar, in der Produktansicht darunter ist das Shirt leer, die Schrift unsichtbar.
   Vorschlag: bei dunklen Farben Weiss vorwählen oder in der Prüfansicht warnen.
3. **Keine Produktansicht** in der Prüfansicht bei Samsung-Hülle, Notizbuch und Mauspad («Produktansicht nicht verfügbar»): Diese drei haben keine Vorschaudaten.

## Offen

- Bei 0 Körben von 10 (Hoodie) und wenigen Besuchen auf den anderen Seiten ist kein technischer Grund belegt; die Zahlen sind klein.
- Öffentlich bestätigt: deutsche Kollektionsseite (WebFetch) und französische Seite zeigen den neuen Satz; unsere eigene IP sah auf Deutsch noch die alte Kopie.
- Die Tests haben 7 Druckdateien und einige Vorschaubilder mit Testmotiv im Cloudinary-Speicher des Editors hinterlassen (harmlos).

## Dateien

`aendern.py` (Trockenlauf / `--scharf` / `--zurueck`), `vorher.json` (Sicherung), `editor_kaufweg.mjs` + `motiv.jpg` (Handy-Test bis zum Warenkorb: `node editor_kaufweg.mjs <handle>`, leert ihn danach; Bilder in /tmp).
