# Lernen: TikTok «claude ads just put ecom founders in panic mode» (Betreiber, 06.12.2026)

Quelle: https://vm.tiktok.com/ZN8xoBsLj/ → `@omardoesecom` (345 Follower), Video vom 01.12.2026, 47 s, 19'500 Aufrufe, 292 Teilungen, 279 Kommentare (**GEMESSEN** aus den Seitendaten, `subtitleInfos`
ASR-Spur, Weg laut Skill `recherchieren`: `curl` mit Browser-Kennung über den Cloud-Proxy, kein Browser nötig). Caption endet auf **`#AmborasPartner`** → **bezahlte Partnerplatzierung** eines Store-Builders.

## Was gesagt wird (QUELLE / BEHAUPTUNG — nichts davon hier nachgeprüft)

| Aussage im Video | Marke |
|---|---|
| Ein «E-Com-Agent» (angetrieben von «Fable 5.2») lässt sich mit der Meta-Werbung verbinden und findet, welcher Hook, welche Bilder oder welche Zielgruppe am profitabelsten ist | BEHAUPTUNG |
| Er legt je Zielgruppe Varianten des Shops an und testet sie («look at all these variants is tested») | BEHAUPTUNG |
| Produktfoto einfügen → «hochkonvertierender» Shop in Minuten, mit Bundles, Upsells, erzeugten Produktbildern | BEHAUPTUNG |
| Keine Apps nötig: Bewertungsseite wird auf Zuruf gebaut, eigenes Backend mit Bestellungen/Produkten, Agent für Integrationen | QUELLE (Produktversprechen) |
| «So hohe Zahlen» (Umsatz-Einblendung) | BEHAUPTUNG — Umsatzzahlen im Video sind nie belegt |
| «Kommentiere `store`, ich schicke den Leitfaden» | Lead-Trichter für das Partnerprodukt |

## Gegenprobe am eigenen Bestand (Skill: «Jede fremde Zahl wird am eigenen Bestand gegengeprüft»)

- **Wir haben Shop, Katalog und Importer schon** (Shopify, 58'086 aktive Produkte aus CJ, Auswahl-/Preis-/Text-Pipelines). Ein Store-Builder würde nichts ersetzen, was uns fehlt.
- **Varianten je Zielgruppe testen ist bei unserem Verkehr nicht auswertbar** (**GEMESSEN 06.12.**: 368 Sitzungen / 7 Tage, 3 Käufe → Basis-Conversion 0.82 %; Rechnung zweiseitig α 0.05, Power 80 %):
  Erkennen eines **+25 %**-Effekts braucht ~34'300 Sitzungen je Variante (= 186 Wochen bei zwei Varianten), **+50 %** ~9'500 (52 Wochen), **+100 %** ~2'850 (15 Wochen). «Der Agent testet Varianten» liefert bei uns
  Rauschen, keine Erkenntnis. **Der Engpass ist Verkehr, nicht Werkzeug** (dasselbe wie am 14.09. und 06.12. gemessen).
- **«Hook/Bild/Zielgruppe finden, die am profitabelsten ist» setzt Kauf-Messung voraus** — die fehlt: Google-Ads-Aktion «Kauf» hat nie gefeuert, GA4 `purchase` = 0 in 28 Tagen (Aufgabe #102, Klick des Betreibers: Kunden-Ereignis-Pixel
  oder App «Google & YouTube» neu verbinden). Ohne sie kann **kein** Agent und auch keine Sitzung «profitabelste Anzeige» bestimmen; Wahrheit bleibt Shopify (`tools/besucher_quellen.py`, UTMs).
- **Meta-Anbindung für Claude haben wir schon** (Opus-Growth/Higgsfield/Adspirer-Konnektoren). Der Meta-Test (CHF 100) steht pausiert fertig angelegt und wartet auf die **Identitätsprüfung bei Meta** (Betreiber), nicht auf ein Werkzeug.
- «Bewertungsseite auf Zuruf» wäre bei uns nur mit **echten** Bewertungen erlaubt (Hausregel NIE Fake-Reviews, UWG; Judge.me-Anfrage nach Lieferung ist der saubere Weg).

## Was wir mitnehmen (nur Ideen, keine Übernahme)

1. **Lernen aus Anzeigendaten statt aus Gefühl:** sobald der Meta-/Google-/Microsoft-Test Daten hat (Messung Sa 12.12.), Hook, Bild und Produkt je Anzeige gegen Shopify-Warenkörbe lesen und die Gewinner in `social_lernen`/Reel-Motor zurückspielen.
2. **Landeseite zur Anzeige passend:** Anzeigen zeigen auf die Produkt-/Kollektionsseite der Anzeige (Uhren-Test: je Artikel), nicht auf die Startseite — ist so gebaut; Varianten-Tests erst bei ≥ 10× Verkehr.
3. **Vorrang bleibt Verkehr + Kaufmessung:** erst Kauf-Pixel, dann Optimierung.

Nicht übernommen: Partnerprodukt «Amboras» (Plattformwechsel, Kosten, kein Beleg), Lead-Trichter, Umsatzzahlen. Kein Text, keine Bilder, keine Testimonials aus dem Video.
