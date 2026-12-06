#!/usr/bin/env bash
# ki_da.sh — gibt es IRGENDEINE Text-KI? (06.12.2026, Gegenlesung SEC-5 des Groq-Schlüssel-Umbaus)
#
# KLASSE «zwei Zählungen derselben Sache»: engine_keepalive.sh zählte als Text-KI nur GROQ_API_KEY, …2, …3, DEEPSEEK, GEMINI und /tmp/gemini_key — die Importer (cj_queue_runner.sh, cj_category_fill.mjs) zählen
# JEDEN Groq-Platz (4–20, GROQ_API_KEYS_EXTRA) und KIMI. Fehlten die Plätze 1–3 (ein Konto wurde aufgegeben, die Zusatzplätze tragen weiter), schaltete der Aufseher den Grind ab («GRIND AUS … keine
# Text-KI-Schlüssel», cj_runner2–5 beendet), obwohl Text-KI da war. Jetzt EINE Funktion für beide Stellen im Aufseher. Gegenstück in Node: cj_category_fill.mjs (/^GROQ_API_KEY/ + KIMI + DEEPSEEK + Gemini).
#   . automation/lib/ki_da.sh; ki_da && echo ja       Test: bash automation/lib/ki_da_test.sh [--mutationen]
ki_da() {
  local n
  for n in "${!GROQ_API_KEY@}" KIMI_API_KEY DEEPSEEK_API_KEY GEMINI_API_KEY GEMINI_API_KEY_TEXT; do
    [ -n "${!n:-}" ] && return 0
  done
  [ -s "${KI_DA_GEMINI_DATEI:-/tmp/gemini_key}" ] && return 0
  return 1
}
