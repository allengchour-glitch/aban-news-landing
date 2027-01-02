# Was ChatGPT und Google auf einer Produktseite sehen (2.1.2027, nur gelesen)

Auftrag: Reichweite über ChatGPT und Google. Vorangegangener eigener Befund: Besucher, die
auf einer **Produktseite** landen, kaufen dreimal so oft wie solche aus einer Kategorie
(25 % gegen 8 % vom Warenkorb aus). Also: versteht ein Automat die einzelne Ware als
kaufbares Produkt? Gelesen wurde das Live-Theme `217034654087`
(«LuxeStyle – Hell mit Lampe 26.12.2026»), **nichts geändert**.

## Was da ist
`sections/product-information.liquid` gibt Shopifys `{{ product | structured_data }}` aus,
ergänzt um zwei eigene Reparaturen: das doppelt kodierte `&` in der Beschreibung (25.11.2026,
für den ChatGPT-Kanal) und — nur bei **einem** Produkt — Versand und Rückgabe.
Dazu ein `VideoObject` für Produkte mit Video.
Die Sterne (`aggregateRating`) sind bewusst aus (`{%- if false and … -%}`, 7.12.2026): alle
Bewertungen sind importierte Lieferantenbewertungen. **Das ist kein Fehler und bleibt so.**

## 🚨 Befund 1: Versand und Rückgabe stehen bei genau einem Produkt
Der Block steht hinter `{%- if closest.product.id == 15450856292737 -%}` — der
**Reise-Hängematte**. Er entstand am 29.11.2026, weil die Search Console für dieses Produkt
je Angebot «`shippingDetails` fehlt» und «`hasMerchantReturnPolicy` fehlt» meldete
(Crawl 04.11.2026, 33 Ausführungen).

Dass die Meldung überhaupt kam, ist der Beleg: **Shopifys eigenes `structured_data` liefert
diese beiden Felder nicht.** Repariert wurde damals nur das eine Produkt, das in der Meldung
stand. Für die übrigen **65 721 aktiven Produkte fehlen sie bis heute.**

Google führt beide als *empfohlen*, nicht als Pflicht. Sie schalten aber die Erweiterungen
«Versand» und «Rückgabe» im Suchergebnis frei — also genau die Angaben, die einen Automaten
oder eine Käuferin überzeugen, dass hier wirklich gekauft werden kann.

## 🚨 Befund 2: bei diesem einen Produkt ist der Versandpreis falsch
Der Block schreibt für jede Ausführung unter CHF 50 fest `"shippingRate": 7.00`.
**GEMESSEN 2.1.2027:** das Produkt hat 33 Ausführungen zu CHF 34.90 und 63.90 — **31 davon
liegen unter CHF 50**, bekommen also die 7.00. Der Schweizer Versand im *General profile*
beträgt aber **CHF 4.90** (gemessen am selben Tag, `dropship/seitenpruefung-0201/`).
Der Wert war am 29.11.2026 richtig und ist seit der Senkung falsch: Google bekommt für 31
Angebote einen zu hohen Versandpreis gemeldet. Die Schwelle «ab CHF 50 gratis» stimmt weiter.

→ **Ein fest eingetragener Preis in strukturierten Daten veraltet still.** Er muss aus der
Quelle kommen oder gar nicht dastehen.

## 🚨 Befund 3: der Herausgeber-Verweis zeigt ins Leere
`layout/theme.liquid` gibt **auf der Startseite** (`{%- if template.name == 'index' -%}`) ein
`@graph` aus, das genau einen Knoten enthält (`WebSite`) und als `publisher` auf
`https://luxestyle.ch/#org` verweist.
**Diesen Knoten gibt es nirgends.** Gesucht in allen 599 Theme-Dateien: `theme.liquid` und
`snippets/meta-tags.liquid` (17 559 Zeichen) enthalten weder `"@type":"Organization"` noch
`#org`, und ein eigenes Schema-Snippet existiert nicht
(`snippets/structured-data.liquid`, `snippets/product-json-ld.liquid`: beide nicht vorhanden).
Ein `@id`-Verweis ohne Ziel lässt sich nicht auflösen — wer die Seite liest, erfährt nicht,
wer der Händler ist.

## Der Weg, den es seit November 2025 gibt
Google hat angekündigt, Versand- und Rückgaberichtlinien **einmal auf Organization-Ebene**
zu akzeptieren statt an jedem einzelnen Produkt
(`developers.google.com/search/blog/2025/11/more-ways-to-share-shipping`, gelesen 2.1.2027).
Genau dafür ist dieser Shop der Fall: **eine** Regel gilt für fast alles (CH 4.90, gratis ab
50, LI 14.90, Rückgabe 30 Tage). Ein Organization-Knoten würde damit alle drei Befunde auf
einmal erledigen — und den `#org`-Verweis endlich einlösen.

Zweiter, einfacherer Weg: dieselben Angaben in der **Search Console** unter «Versand und
Rückgabe» eintragen. Laut derselben Ankündigung hat die Einstellung dort **Vorrang** vor dem
Markup. Das kann nur der Besitzer tun, und es braucht keine Theme-Änderung.

## Nichts getan, und warum
Alle drei Befunde verlangen einen Schreibzugriff ins **Live-Theme**, und der braucht in
Claude-Sitzungen die Freigabe des Besitzers. Vorschlag in der Reihenfolge des Aufwands:
1. Den falschen Versandpreis 7.00 → 4.90 berichtigen (eine Zahl, kleinster Eingriff).
2. Einen Organization-Knoten mit Versand und Rückgabe ergänzen, der zugleich `#org` auflöst.
3. Oder, ohne jede Theme-Änderung: die Angaben in der Search Console eintragen.

## Ungemessen
Was die Seite wirklich ausliefert, konnte von hier nicht geprüft werden: **luxestyle.ch
antwortet unserer IP nur mit Cloudflares «Verifying your connection»** (132 Zeichen). Die
Befunde stammen aus der Theme-Quelle, nicht aus der gerenderten Seite. Ob die Felder die
Sichtbarkeit bei ChatGPT oder Google messbar verbessern, ist offen — Googles eigene
Dokumentation nennt sie «empfohlen», nicht erforderlich.


---

# Nachtrag, 2.1.2027 abends: vorbereitet, aber nicht geschrieben

Der Koordinator hat entschieden, die Änderung zu machen. Sie ist **gebaut und geprüft, aber
nicht live**: **auto mode hat den Schreibzugriff ins Live-Theme zweimal blockiert**
(«Destructive or Unwanted Actions»), und ein Schutz wird nicht umgangen. Der Entscheid liegt
beim Besitzer.

## Eine Korrektur am Befund oben
Der JSON-LD-Block steht **nur auf der Startseite**, nicht auf jeder Seite — im Liquid steht
`{%- if template.name == 'index' -%}` davor. Der Befund bleibt gültig: Google erwartet
Organization-Markup ohnehin auf einer Seite, und die Startseite ist dafür der richtige Ort.
→ **Eine Zeile aus einer langen Datei sagt nichts über ihre Bedingung.** Beim ersten Lesen
hatte ich nur die Script-Zeile gesucht, nicht die zwei Zeilen darüber.

## Was geschrieben würde (`vorbereitet/`)
1. `sections/product-information.liquid`: genau ein Wert, `luxe_hm_ch = '7.00'` → `'4.90'`.
   Dateigrösse unverändert.
2. `layout/theme.liquid`: ein `OnlineStore`-Knoten mit `@id` `https://luxestyle.ch/#org` im
   `@graph` der Startseite, 1 428 Zeichen, plus ein Kommentar mit dem Rückweg. Nichts wird
   gelöscht oder ersetzt.

**Geprüft vor dem Versuch:** das fertige JSON ist geparst (`@graph` = `OnlineStore`, `WebSite`),
und der bisher tote `publisher`-Verweis **löst danach auf** (`@id` stimmt mit `publisher.@id`
überein). Sicherung beider Dateien mit Prüfsumme in `sicherung/`:
`b57b9578…` (theme.liquid) und `8530c9e0…` (product-information.liquid).

## Die Werte, und woher sie stammen
Ausschliesslich aus den **veröffentlichten Richtlinien** des Shops (`shopPolicies`) und den
echten Versandprofilen:

| | |
|---|---|
| Versand CH unter CHF 50 | **4.90** |
| Versand CH ab CHF 50 (nach Rabatt) | **0** |
| Liechtenstein | **14.90**, kein Gratisversand |
| Liefergebiet | nur CH und LI |
| Rückgabe | **30 Tage** ab Erhalt, CH und LI |
| Rückporto | trägt die Kundschaft |
| Erstattung | voller Kaufbetrag, per Post nach Anmeldung |

## 🚨 Weggelassen, weil es sich widerspricht: die Lieferzeit
`transitTime` steht bewusst **nicht** drin. Die Versandbedingungen nennen vier verschiedene
Zeiten: CH-Lager 5–20 Werktage, Druck auf Bestellung 7–14 oder 10–20, Direktversand ab
Lieferantenlager 10–20 Werktage, Liechtenstein 15–45 Tage. Eine einzige Zahl auf
Organization-Ebene wäre für den grössten Teil des Sortiments falsch. Google führt
`transitTime` als empfohlen, nicht als Pflicht.
→ **Lieber ein Feld weglassen als eine Zahl erfinden, die für die Mehrheit nicht stimmt.**

## Rückweg
Die Dateien aus `sicherung/` zurückschreiben, oder im Theme den Knoten bis vor
`{"@type":"WebSite"` löschen und `'4.90'` wieder auf `'7.00'` setzen.
