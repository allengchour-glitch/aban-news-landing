---
tags: [falle, teuer-gelernt]
quelle: Journal 2026-12-01 🪫
gelernt: 2026-12-01
---
# Search-Console-Seiten: letzte Seite muss gross genug für eine Datei sein

Der Harness legt nur grosse MCP-Antworten als Datei ab; gsc_schnappschuss.py braucht Dateien. Mit rowLimit 1000 und 3130 Zeilen kam die letzte Seite (130 Zeilen) inline. Lösung: rowLimit so wählen, dass alle Seiten gross bleiben (783 x 4 = 3132); überlappende Seiten gehen nicht, das Skript summiert je URL. Reihenfolge der Dateien über nextStartRow.

Verwandt: [[Hypothese-mit-Datum]]
