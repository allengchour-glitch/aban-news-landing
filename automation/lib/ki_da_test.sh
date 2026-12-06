#!/usr/bin/env bash
# ki_da_test.sh — Selbsttest zu ki_da.sh (06.12.2026). Jeder Fall in sauberer Umgebung (env -i), die Gemini-Datei im Wegwerf-Ordner.
#   bash automation/lib/ki_da_test.sh                Test (Exit 0 = alles grün)
#   bash automation/lib/ki_da_test.sh --mutationen   jede Schutzbedingung einzeln ausgebaut (Kopie in /tmp): der Test MUSS jedes Mal rot werden
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB="${KI_DA_LIB:-$HIER/ki_da.sh}"
TMP="$(mktemp -d /tmp/ki_da_test_XXXXXX)"; trap 'rm -rf "$TMP"' EXIT
n=0; fehler=0
fall() {   # fall <Name> <erwartet ja|nein> [VAR=wert …]
  local name="$1" soll="$2"; shift 2; n=$((n+1))
  local ist; ist="$(env -i PATH="$PATH" KI_DA_GEMINI_DATEI="$TMP/gemini_key" "$@" bash -c ". '$LIB'; ki_da && echo ja || echo nein")"
  [ "$ist" = "$soll" ] || { fehler=$((fehler+1)); echo "FEHLER $name: $ist ≠ $soll"; }
}
if [ "$1" != "--mutationen" ]; then
  rm -f "$TMP/gemini_key"
  fall "nichts gesetzt" nein
  fall "GROQ_API_KEY (Platz 1)" ja GROQ_API_KEY=gsk_a
  fall "nur Platz 2" ja GROQ_API_KEY2=gsk_a
  fall "nur Platz 4 (Plätze 1–3 fehlen — der Fall der Gegenlesung)" ja GROQ_API_KEY4=gsk_a
  fall "nur Platz 6" ja GROQ_API_KEY6=gsk_a
  fall "nur Alias GROQ_API_KEY_3" ja GROQ_API_KEY_3=gsk_a
  fall "nur GROQ_API_KEYS_EXTRA" ja GROQ_API_KEYS_EXTRA=gsk_a,gsk_b
  fall "nur KIMI_API_KEY" ja KIMI_API_KEY=sk-x
  fall "nur DEEPSEEK_API_KEY" ja DEEPSEEK_API_KEY=sk-x
  fall "nur GEMINI_API_KEY" ja GEMINI_API_KEY=x
  fall "nur GEMINI_API_KEY_TEXT (Gratis-Projekt)" ja GEMINI_API_KEY_TEXT=x
  fall "Groq-Variable LEER zählt nicht" nein GROQ_API_KEY= GROQ_API_KEYS_EXTRA= KIMI_API_KEY=
  fall "fremde Variable zählt nicht" nein GROQ_BULK_RESERVE_PROZENT=20 OPENAI_API_KEY=sk-x
  echo x > "$TMP/gemini_key"; fall "nur Datei gemini_key (nicht leer)" ja
  : > "$TMP/gemini_key"; fall "leere Datei gemini_key zählt nicht" nein
  if [ "$fehler" -eq 0 ]; then echo "✅ ki_da: $n/$n Fälle ok"; exit 0; else echo "❌ ki_da: $fehler von $n Fällen fehlgeschlagen"; exit 1; fi
fi
# ── Mutationsprobe ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
erkannt=0; gesamt=0; QUELLE="$(cat "$HIER/ki_da.sh")"
mut() {   # mut <Name> <alt> <neu>
  gesamt=$((gesamt+1))
  local kopie="$TMP/mut_$gesamt.sh" teile=${QUELLE//"$2"/}
  [ "${#teile}" -lt "${#QUELLE}" ] || { echo "MUTATION UNGÜLTIG «$1»: Anker nicht gefunden"; return; }
  printf '%s\n' "${QUELLE/"$2"/"$3"}" > "$kopie"
  bash -n "$kopie" 2>/dev/null || { echo "MUTATION UNGÜLTIG «$1»: kompiliert nicht"; return; }
  if KI_DA_LIB="$kopie" bash "${BASH_SOURCE[0]}" >/dev/null 2>&1; then echo "MUTATION NICHT ERKANNT: $1"; else erkannt=$((erkannt+1)); fi
}
mut "Groq-Plätze nur 1–3 (alte Zählung)" '"${!GROQ_API_KEY@}"' 'GROQ_API_KEY GROQ_API_KEY2 GROQ_API_KEY3'
mut "KIMI zählt nicht" ' KIMI_API_KEY' ''
mut "DEEPSEEK zählt nicht" ' DEEPSEEK_API_KEY' ''
mut "GEMINI zählt nicht" ' GEMINI_API_KEY GEMINI_API_KEY_TEXT' ''
mut "Gratis-Gemini-Projekt zählt nicht" ' GEMINI_API_KEY_TEXT' ''
mut "Gemini-Datei zählt nicht" '[ -s "${KI_DA_GEMINI_DATEI:-/tmp/gemini_key}" ] && return 0' ':'
mut "leere Variable zählt als Schlüssel" '[ -n "${!n:-}" ] && return 0' 'return 0'
mut "leere Datei zählt als Schlüssel" '[ -s "${KI_DA_GEMINI_DATEI:-/tmp/gemini_key}" ]' '[ -e "${KI_DA_GEMINI_DATEI:-/tmp/gemini_key}" ]'
echo "Mutationsprobe: $erkannt/$gesamt erkannt"
[ "$erkannt" -eq "$gesamt" ]
