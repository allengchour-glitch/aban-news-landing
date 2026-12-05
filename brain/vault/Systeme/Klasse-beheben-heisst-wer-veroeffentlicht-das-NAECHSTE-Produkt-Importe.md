---
tags: [system]
quelle: Session
gelernt: 2026-12-05
---
# Klasse beheben heisst: wer veroeffentlicht das NAECHSTE Produkt (Importer-Gate statt Wachter-Kopfkommentar)

Routine 05.12.2026 16:25 UTC: Die Desinfektions-Klasse (UV-C/Ozon) wurde nur vom Durchsetzer google_sperrtags_durchsetzen getaggt (Aufseher-Reinigerliste, 4 h Abkuehlzeit, Schranke oft 45 min voll). cj_publish.publishVerified() veroeffentlicht jede Neuware sofort in alle 6 Kanaele, Klassenziele waehlt nur cj_sku_import (klinge/waffe). Meine Annahme, publish_guard.mjs sei das Tor, war falsch: der Aufseher ruft ihn nur mit --zeile (schreibt nie). Fix nach Vorbild heilschmuck: Regel + Kanarien einmal in data/desinfektion_regel.json (Python und JS lesen sie, py=js ueber alle 57817 Titel geprueft), cat_tags.mjs taggt beim Import, cj_sku_import veroeffentlicht nur Onlineshop+Shop. Rest: cj_category_fill und cj_trending_import kennen keine Titelklasse. Regel: bei jeder neuen Klasse zuerst fragen, wer das naechste Produkt veroeffentlicht, und lesen ob der Waechter wirklich schreibt (--zeile/DRY).

Verwandt: [[Hypothese-mit-Datum]]
