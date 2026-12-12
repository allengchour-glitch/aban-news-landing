# CJ aus der EU in die Schweiz · 12.12.2026

Die neue Einzelprüfung liest Daten. Sie kann keine Zahlungen, Bestellungen, Tags oder Veröffentlichungen auslösen. Die ältere Messung vom 30.11. bleibt unverändert. Der aktuelle Auftragscode in `automation/cj_order_engine.py` verwendet CN sowohl für die Fracht als auch für den Versandauftrag. Solange diese Route gilt, gibt es keine Freigabe für eine EU-Herkunftsaussage.

## Kandidaten

Die [Canvas-Tasche in Armeegrün](https://luxestyle.ch/products/herren-canvas-umhangetasche-f9ea92?variant=56156939714945) zu CHF 51.90 ist wegen ihres höheren Preises der erste Prüfkandidat. Die Variante 56156939714945 hat eine genaue CJ-SKU. Beim [Reinigungsset](https://luxestyle.ch/products/6-in-1-reinigungsset-fur-bluetooth-headsets-632832?variant=67737684214151) zu CHF 16.90 mit Variante 67737684214151 ist die SKU eine Produkt-ID. Beide Shopvarianten wurden frisch in Shopify geprüft. Wo nur eine Produkt-ID vorliegt, akzeptiert die Probe ausschliesslich je eine Variante in Shopify und bei CJ. Der aktuelle EU-Bestand beider Artikel bleibt bis zur erfolgreichen CJ-Abfrage unbekannt.

## Prüfung im vorhandenen Arbeitszweig

Im Verzeichnis `dropship/eu-lager-3011` laufen die Offline-Tests mit `python3 -B -m unittest -v test_cj_eu_ch_probe`. Die echte Probe benötigt den bestehenden Shopify-Lesezugang, den bestehenden CJ-Token und einen aktuell belegten CHF-Wert je USD. Beim bestehenden Tageslauf nach Prüfung von Zugang, Version und Kontingent höchstens eine Variante anfragen. Die Auftragsverarbeitung hat Vorrang.

```sh
python3 -B cj_eu_ch_probe.py 56156939714945 --land DE --usd-chf "${USD_CHF:?Aktuellen Kurs belegen}"
```

Der Helfer nutzt die bestehende SKU-Prüfung, den Shopify-Lesehelfer und den CJ-Takt. Je Aufruf fallen maximal eine Produktabfrage und eine Frachtabfrage an. Hinweise auf weitere EU-Länder erfordern eine gesonderte Frachtprüfung. Ein unbestätigtes Ergebnis hat Exitcode 2. Keine blinden Wiederholungen. Fehlende Daten, Zeitüberschreitung, fehlender Zugang und Quotenfehler gelten als unbekannt.

Nur verifiziertes physisches CJ-Inventar zählt. Virtueller Fabrikbestand genügt nicht. Der ausgewiesene Rest nach Einkauf und Fracht für ein Stück ist eine Obergrenze vor weiteren Kosten. Vor einer Empfehlung Gebühren, Abgaben, allfällige Rabatte, Verpackung, effektive Lieferzeit und eine nachweisbar unterstützte Auftragsroute ab demselben Lager prüfen. Die Probe erteilt selbst keine Freigabe. Bestehende CH-Lagerlinks, Aufträge, Konditionen und Sperren unverändert lassen.

[Produktfelder von CJ](https://developers.cjdropshipping.com/en/api/api2/api/product.html) · [Frachtfelder von CJ](https://developers.cjdropshipping.com/en/api/api2/api/logistic.html)
