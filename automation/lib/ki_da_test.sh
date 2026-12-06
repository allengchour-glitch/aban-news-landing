#!/usr/bin/env bash
# ki_da_test.sh — Selbsttest zu ki_da.sh (06.12.2026). Jeder Fall in sauberer Umgebung (env -i), die Gemini-Datei im Wegwerf-Ordner.
#   bash automation/lib/ki_da_test.sh                Test (Exit 0 = alles grün)
#   bash automation/lib/ki_da_test.sh --mutationen   jede Schutzbedingung einzeln ausgebaut (Kopie in /tmp): der Test MUSS jedes Mal rot werden
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB="${KI_DA_LIB:-$HIER/ki_da.sh}"
TMP="$(mktemp -d /tmp/ki_da_test_XXXXXX)"; trap 'rm -rf "$TMP"' EXIT
n=0; fehler=0
MJS="${KI_DA_MJS_ECHT:-$HIER/../ki_da.mjs}"
fall() {   # fall <Name> <erwartet ja|nein> [VAR=wert …] — läuft im Modus $MODUS: «node» = die Textkette zählt (ki_da.mjs), «bash» = Node nicht verfügbar → weite Zählung
  local name="$1" soll="$2"; shift 2; n=$((n+1))
  local node=/opt/node22/bin/node; [ "$MODUS" = bash ] && node=/nicht/vorhanden
  local ist; ist="$(env -i PATH="$PATH" KI_DA_GEMINI_DATEI="$TMP/gemini_key" KI_DA_MJS="$MJS" KI_DA_NODE="$node" GROQ_ORG_DATEI="$TMP/karte.json" GROQ_TMP_DIR="$TMP" GROQ_TPD_DATEI="$TMP/tpd.json" GROQ_KONTINGENT_DATEI="$TMP/kont.json" GEMINI_FREI_DATEI="$TMP/frei.json" KIMI_TMP_DIR="$TMP" "$@" bash -c ". '$LIB'; ki_da && echo ja || echo nein")"
  [ "$ist" = "$soll" ] || { fehler=$((fehler+1)); echo "FEHLER [$MODUS] $name: $ist ≠ $soll"; }
}
gemeinsam() {
  rm -f "$TMP/gemini_key"
  fall "nichts gesetzt" nein
  fall "GROQ_API_KEY (Platz 1)" ja GROQ_API_KEY=gsk_a
  fall "Platz 1 mit beliebigem Text zählt (Plätze 1–5 sind in der Kette ungefiltert)" ja GROQ_API_KEY=k1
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
  rm -f "$TMP/gemini_key"
}
if [ "$1" != "--mutationen" ]; then
  MODUS=node; gemeinsam
  MODUS=bash; gemeinsam
  # nur die Textkette zählt sie genau: Müll in den Zusatzplätzen/EXTRA und fremde GROQ_API_KEY_…-Variablen sind KEINE Schlüssel (die Kette sendet sie nie) — der Fall der Gegenlesung KI-ZAEHLUNGEN-UNEINIG
  MODUS=node
  fall "nur Müll in GROQ_API_KEYS_EXTRA zählt nicht" nein GROQ_API_KEYS_EXTRA=nicht-ein-key
  fall "nur Müll auf Platz 6 zählt nicht" nein GROQ_API_KEY6=muell
  fall "fremde Variable mit Präfix GROQ_API_KEY zählt nicht" nein GROQ_API_KEY_BACKUP=gsk_x
  fall "Müll auf Platz 6, aber Kimi da → ja" ja GROQ_API_KEY6=muell KIMI_API_KEY=sk-x
  # fällt Node aus, zählt die weite Zählung (lieber Grind weiterlaufen lassen als wegen einer Zählpanne abschalten)
  MODUS=bash
  fall "Node nicht verfügbar: Müll zählt (weite Zählung)" ja GROQ_API_KEYS_EXTRA=nicht-ein-key
  # Node stürzt ab (Exit 3) oder hängt (Zeitgrenze): Rückfall auf die weite Zählung, nicht «keine KI»
  printf 'process.exit(3);\n' > "$TMP/absturz.mjs"; printf 'setTimeout(() => {}, 8000);\n' > "$TMP/haengt.mjs"
  MODUS=node
  fall "Node stürzt ab, Schlüssel da → ja (weite Zählung)" ja KI_DA_MJS="$TMP/absturz.mjs" GROQ_API_KEY=gsk_a
  fall "Node stürzt ab, nichts da → nein" nein KI_DA_MJS="$TMP/absturz.mjs"
  fall "Node hängt (Zeitgrenze 1 s), Schlüssel da → ja" ja KI_DA_MJS="$TMP/haengt.mjs" KI_DA_TIMEOUT=1 GROQ_API_KEY=gsk_a
  fall "Node hängt (Zeitgrenze 1 s), nichts da → nein" nein KI_DA_MJS="$TMP/haengt.mjs" KI_DA_TIMEOUT=1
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
mut "Node-Ergebnis wird ignoriert" '[ "$r" -le 1 ] && return "$r"' ':'
mut "Node-Absturz (Exit ≥ 2) gilt als Antwort" '[ "$r" -le 1 ] && return "$r"' 'return "$r"'
mut "Node-Aufruf ohne Zeitgrenze" 'timeout "${KI_DA_TIMEOUT:-20}" "$node" "$mjs"' '"$node" "$mjs"'
mut "Node-Aufruf nie (nur weite Zählung)" 'if [ -f "$mjs" ] && [ -x "$node" ]; then' 'if false; then'
echo "Mutationsprobe: $erkannt/$gesamt erkannt"
[ "$erkannt" -eq "$gesamt" ]
