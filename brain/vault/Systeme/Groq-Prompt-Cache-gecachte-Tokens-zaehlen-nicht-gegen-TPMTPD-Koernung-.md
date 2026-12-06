---
tags: [system]
quelle: Messung 06.12.2026 qwen3.8-27b
gelernt: 2026-12-06
---
# Groq-Prompt-Cache: gecachte Tokens zählen nicht gegen TPM/TPD, Körnung 1024 — feste Regeln vorn, Produktdaten hinten

usage.prompt_tokens_details.cached_tokens; laut Groq-Doku zählen gecachte Tokens nicht gegen die Limits; gemessen: der Minutenzähler sank nur um die ungecachten Tokens (880 statt 1932). Cache nur für exakte Präfixe, Körnung 1024 Tokens (Präfix 1700 → 1024 gecacht, erst ab 2048 → 2048), Treffer sporadisch, Verfall nach 2 h; qwen3.8-27b cacht trotz Doku (nur gpt-oss genannt). copyPrompt stellt darum die festen Regeln VORN und die Produktdaten GANZ HINTEN. Kimi k2.6: nur mit thinking disabled und Temperatur 0.6 brauchbar (JSON 10/10, 4-9 s, 0.00135 USD je Produkt gecacht), erfindet aber übliche Angaben (CR2032) — lib/zahlen_wache.mjs fängt das mit einer Wiederholung.

Verwandt: [[Hypothese-mit-Datum]]
