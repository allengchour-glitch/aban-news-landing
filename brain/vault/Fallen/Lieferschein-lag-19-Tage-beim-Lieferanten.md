---
tags: [falle, teuer-gelernt]
quelle: GEDAECHTNIS-JOURNAL.md 29.12.2026 🧾
gelernt: 2026-12-29
---
# Lieferschein lag 19 Tage beim Lieferanten

Vor jeder Nachfrage beim Lieferanten zuerst die eigene Quelle lesen (Fortura: python3 automation/fortura_xml.py --liste). #1059 war seit 10.12. verschickt, die Automatik las den Lieferschein nicht, weil der Zustand «bestellt» (per Mail) nicht als offen galt. Ein Test hielt den Mangel als Soll fest und war grün: solche Tests sind vergrabene Aufträge, sie gehören in automation/termine.json. Kein Zustand gilt unbefristet als in Ordnung.

Verwandt: [[Hypothese-mit-Datum]]
