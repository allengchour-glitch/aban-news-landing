---
tags: [falle, teuer-gelernt]
quelle: Journal 2026-12-01 🪫
gelernt: 2026-12-01
---
# Groq Vorrang-Reserve gilt für JEDEN Aufrufer (Node und Python)

Social stand 5 h still (Gemini-Jury: Groq-Tageskontingent leer), weil groq_text.mjs (Importer, 3. Stufe qwen) und fr_uebersetzen.py qwen auf ALLEN Schlüsseln nutzten und so die Reserve der Jury (Schlüssel 3, eigene Organisation) mitleerten. Regel: jede Stelle, die das Bildmodell qwen/qwen3.8-27b anfragt, fragt zweitmodell.reserviert() bzw. groq_text.reserviert() — Test: node automation/groq_text_reserve_test.mjs und fr_uebersetzen.py --selbsttest. Ein neuer Groq-Aufrufer ohne diese Frage ist ein Fehler. Wirkt erst nach Neustart der laufenden Node-Prozesse.

Verwandt: [[Hypothese-mit-Datum]]
