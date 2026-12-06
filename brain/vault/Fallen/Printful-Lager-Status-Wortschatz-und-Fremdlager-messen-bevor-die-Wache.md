---
tags: [falle, teuer-gelernt]
quelle: 06.12.2026 POD-Lager-Wache, Journal 🧵
gelernt: 2026-12-06
---
# Printful-Lager: Status-Wortschatz und Fremdlager messen, bevor die Wache sperrt

06.12.2026: Variante 5599797_9526 (T-Shirt XS) war bei Printful in 7 von 7 Regionen ausverkauft, in Shopify CONTINUE = kaufbar. Beim Bau der POD-Lager-Wache zeigte die Messung ueber alle 340 Katalog-IDs: (1) der Status-Wortschatz ist nicht nur in_stock, sondern auch stocked_on_demand (Druck auf Bestellung, immer lieferbar) — das globale Feld in_stock ist dort False und bei nur-US-Ware True, also nie lesen; unbekannte Status gelten als unklar, nie als ausverkauft. (2) Der Bestand der Printful-Varianten liegt an einem Fremdlager (isFulfillmentService), das nur der Dienst selbst beschreibt (Sync 9999/0): inventorySetQuantities scheitert dort mit location could not be found, also nur die Policy auf DENY setzen. (3) 47 aktive Varianten (Mauspad 18x16, Magnete, 5XL) listen nur das US-Lager: melden, nie auf eigene Faust sperren. (4) Zwei Waechter am selben Zustand (Wache und lagerstand_hygiene) brauchen EIN Urteil, sonst machen sie sich gegenseitig auf und zu. Schreibpfade zuerst an Entwurfsprodukten und gegen einen Shopify-Nachbau pruefen.


**Traegt der Skill `messgeraet-zuerst`** — dort gehoert die Regel hinein, damit sie
sich beim naechsten passenden Auftrag von selbst laedt.

Verwandt: [[Hypothese-mit-Datum]]
