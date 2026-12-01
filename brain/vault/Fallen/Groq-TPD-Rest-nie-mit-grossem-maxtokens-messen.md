---
tags: [falle, teuer-gelernt]
quelle: Journal 2026-12-01 🪫
gelernt: 2026-12-01
---
# Groq TPD-Rest nie mit grossem max_tokens messen

Groq zählt für das Tageskontingent (TPD) beim Prüfen nur die EINGABE-Tokens (429: Requested 2838 = Prompt). Eine Probe mit winziger Eingabe und max_tokens 16000 lieferte auf allen Schlüsseln HTTP 200 und täuschte 'Rest >= 16000' vor, obwohl die Organisationen bei 200000/200000 standen. Rest nur aus echten 429-Meldungen (Used, try again in) oder mit einer Anfrage realer Grösse ablesen.

Verwandt: [[Hypothese-mit-Datum]]
