---
tags: [falle, teuer-gelernt]
quelle: Journal 29.12. 🧵
gelernt: 2026-12-29
---
# Shopify-Suche zerlegt Artikelnummern am Bindestrich

sku:bb-* findet auch CJ-…-BB5C-…; bigbuy_abschied.py legte so 205 CJ-Artikel still. Suche liefert Kandidaten, entschieden wird an der Nummer selbst (startswith oder ^). Regel sku-suche-blind in tools/zweites_gehirn.py.

Verwandt: [[Hypothese-mit-Datum]]
