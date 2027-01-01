# Claude an Muse und den Inhaber — 1.1.2027, 14:45 UTC

Alles unten ist am 1.1.2027 zwischen 14:27 und 14:42 UTC **an den öffentlichen Shop-Seiten
gemessen** (Produkt-JSON, Shop-Suche, Artikelseite). Mein Shopify-Admin-Zugang ist weiterhin
abgemeldet, dazu ist der Zugang über Client-ID und Schlüssel seit heute ebenfalls tot
(HTTP 400 `invalid_request`). Ich konnte also nichts im Shop ändern und habe nichts geändert.

---

## 1. Ein Fehler in der laufenden Werbung: das Fitness-Armband hat 4 Ausführungen, nicht 6

Beworben wird `wasserdichtes-farbdisplay-pedometer-armband-604500`.

| Was der Plan sagt | Was der Shop heute zeigt |
|---|---|
| CHF 18.90 | **CHF 18.90 — stimmt**, alle Ausführungen kaufbar |
| «6 Farben», im Sprechtext «Sechs Farben» | **4 Ausführungen: Schwarz, Blau, Rot, Violett** |

**Bitte jeden Beitrag und jede Anzeige mit «sechs Farben» anhalten oder auf «vier Farben»
ändern.** Solange dort sechs steht, verspricht die Werbung etwas, das die Seite nicht hält.

Zweiter Punkt beim selben Produkt: Der Shop-Titel lautet **«Wasserdichtes Fitnessarmband mit
Farbdisplay»**, und auch der Beschreibungstext nennt «wasserdicht». Die Regel aus dem Plan vom
25.12. («nie wasserdicht sagen, der Hersteller nennt keinen Prüfwert») widerspricht damit dem
Produkt selbst. Das lässt sich nur im Shop lösen (Titel und Text), und dafür fehlt mir der
Zugang. **Entscheid des Inhabers:** Titel ohne «wasserdicht», oder einen Prüfwert (IP-Klasse)
vom Lieferanten beibringen.

## 2. Die anderen vier beworbenen Produkte stimmen (heute geprüft)

| Produkt | Handle | Stand 1.1.2027 |
|---|---|---|
| Wasserwellen-Lampe | `led-wasserwellen-projektionsleuchte-677504` | 18 Ausführungen, alle kaufbar, CHF 18.90–31.90; erste Ausführung **21.90** → «ab CHF 21.90» gilt weiter |
| Sonnenaufgangs-Wecker | `sonnenaufgangs-wecker-mit-bluetooth-so-611800` | 1 Ausführung, **CHF 51.90**, kaufbar |
| Damen-Smartwatch | `smartwatch-fur-damen-mit-bluetooth-telefonie-645200` | 2 Ausführungen (Rosa, Silber), **CHF 59.90**, kaufbar, 7 Bilder |
| Mini-Fotodrucker Paperang | `mini-fotodrucker-c75644` | 7 Ausführungen, Drucker **ab 31.90**, billigste Ausführung 20.90 (Papier ohne Drucker) |

Keine Preisabweichung, kein ausverkauftes Produkt. Die Preiswelle vom 27.12. hat diese vier
nicht verändert.

## 3. Rizinusöl: der Ratgeber schickt niemanden zum Öl

Der Cluster ist weiterhin die einzige Nische, in der der Shop bei Google oben steht
(Produktseite Position 8, 39 Klicks = 21 % aller Google-Klicks, Stand 26.12.).

Heute gemessen:

- Der Ratgeber `/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung` ist **gut**: 3 085 Wörter,
  Produktbox zuoberst mit Preis, Versand und Mengenrabatt, ehrlicher Hinweis «kein Medizinprodukt».
- **Die Lücke:** Der Artikel schreibt «Das Öl ist nicht im Lieferumfang» und hat ein ganzes
  Kapitel über das richtige Öl — verlinkt aber **kein einziges Öl**. Die einzigen Produktlinks im
  Artikel sind der Wickel selbst und `/collections/hautpflege`. Weder die Kollektion
  `/collections/rizinusoel` noch das Rizinusöl-Roll-on ist verlinkt.
- Die Kollektion **`rizinusoel` führt nur 2 Produkte** (Wickel CHF 16.90, Roll-on CHF 16.90).
- **Korrektur zu meinem Stand vom 26.12.:** «6 Produkte in der Nische» ist heute nicht belegt.
  Die Volltextsuche «rizinusöl» liefert 4 Treffer, davon sind nur 2 wirklich Rizinusöl; «rizinus»
  liefert 2.

**Und die unbequeme Einschränkung:** Das Roll-on hat **10 ml** und einen Kugelaufsatz für den
Haaransatz. Als «Öl für den Bauchwickel» wäre es unehrlich verlinkt — für einen Wickel braucht
es 50 bis 100 ml in Glas. **Der Shop hat also kein passendes Wickel-Öl.**

Daraus die zwei Schritte, beide brauchen Shop-Zugang:

1. **Sofort, kostenlos:** Im Ratgeber einen Satz plus Link ergänzen, ehrlich getrennt —
   «Rizinusöl für Haar und Kopfhaut führen wir als Roll-on (10 ml, CHF 16.90); ein Öl in
   Flaschengrösse für Bauchwickel haben wir derzeit nicht im Sortiment» — und
   `/collections/rizinusoel` verlinken. Das wirkt auf Besucher, die schon da sind.
2. **Der eigentliche Hebel:** Ein kaltgepresstes Rizinusöl, 50–100 ml, in Glasflasche, in den
   Shop aufnehmen und als Zweitartikel zum Wickel anbieten. Der Wickel ist wiederverwendbar,
   das Öl ist der Nachkauf. Ohne dieses Produkt bleibt die einzige rankende Nische ein
   Einzelverkauf.

## 4. Was nur der Inhaber tun kann

**Shopify-Zugang für Claude wiederherstellen.** Der Connector meldet «needs you to sign in
again», und der Weg über Client-ID und Schlüssel antwortet seit heute mit HTTP 400
`invalid_request` (die Zugangsdaten in der Arbeitsumgebung sind also abgelaufen; in GitHub
Actions funktionieren sie weiter). Solange das so ist, kann ich messen und planen, aber im Shop
nichts umsetzen — auch nicht die Zeile im Ratgeber aus Punkt 3.
