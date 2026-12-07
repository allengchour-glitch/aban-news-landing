---
tags: [sackgasse, shopify, erledigt]
quelle: CLAUDE.md
gelernt: 2026-06-02
status: erledigt
---
# Sackgasse — archivierte Produkte per API löschen

**ERLEDIGT — Gegenmessung 06.12.: 161 archivierte Produkte statt 4'381.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC (Admin-API, nur lesend): `productsCount(query: "status:archived")` = 161 (precision EXACT); Stand 02.06.2026 waren es rund 4'381. Der Backlog ist zu 96,3 % abgebaut — wer ihn wann gelöscht hat, steht im Journal nicht. Die verbliebenen 161 sind nicht kundenseitig sichtbar und ohne Folgen (die zuletzt geänderten stammen vom 02.10.–19.11.): kein Blocker. Weiter gilt die Sackgasse: `bulkOperationRunMutation` blockiert die Sicherheitsschicht, nicht erneut versuchen. Wer die 161 noch entfernen will, nimmt den Admin-Weg unten (optional).

## Stand 02.06.2026 (Historie)

Der Archiv-Backlog (rund 4381 Produkte, **nicht** kundenseitig sichtbar) lässt sich **nicht** per
API löschen: `bulkOperationRunMutation` wird von einem Sicherheitslayer blockiert.

Weg, der funktioniert, dauert zwei Minuten und braucht den User:
Admin → Produkte → Filter „Archiviert" → alle auswählen → löschen.

Verwandt: [[Drei-User-Klicks]]
