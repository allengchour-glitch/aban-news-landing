#!/bin/bash
# CJ-Queue-Runner: arbeitet automation/cj_search_queue.txt in 4er-Batches ab,
# danach Kategorie-Fill (Default-Gruppen). Idempotent: erledigte Zeilen -> "#done " (nur mit relevantem Treffer,
# sonst "#ohne-treffer JJJJ-MM-TT " — Relevanz-Tor 13.10.2026, siehe unten).
cd /home/user/aban-news-landing || exit 1
# ⚠️ 23.08.2026: Die Zugangsdaten stehen in /tmp/secrets_env.sh — genau wie bei den vier
# Grind-Runnern (cj_runner_template.sh Zeile 20). Dieses Skript hat sie NICHT geladen und
# starb deshalb in Zeile 5 mit «SHOPIFY_CLIENT_ID: fehlt», sobald der Aufseher es startete
# (alle 25 Minuten, drei Stunden lang, immer sofort). Vorher fiel es nicht auf, weil es
# gar nicht erst gestartet wurde: engine_keepalive suchte nur unter /tmp, und dort gibt es
# diese Datei nicht. Ein Dauerlaeufer, der sofort stirbt, sieht im Log aus wie einer, der
# laeuft — man sieht nur Startzeilen.
source /tmp/secrets_env.sh 2>/dev/null
: "${SHOPIFY_CLIENT_ID:?fehlt}"
: "${SHOPIFY_CLIENT_SECRET:?fehlt}"
export SHOPIFY_CLIENT_ID SHOPIFY_CLIENT_SECRET
export CJ_TOKEN=$(python3 -c "import json;print(json.load(open('/tmp/cj_token.json'))['accessToken'])")
# ⚠️ 02.09.2026: /tmp/groq_key existiert seit dem /tmp-Wipe (30.08.) nicht mehr — die Grind-Runner lesen
# /tmp/dienste.env (Tresor). Dieser Runner las die alte Datei, hatte KEINEN Schluessel, meldete fuer
# jede Suche «keine Texte» und quittierte sie trotzdem als erledigt (Wecker-Suche des Betreibers).
set -a; source /tmp/dienste.env 2>/dev/null; set +a
[ -z "$GROQ_API_KEY" ] && export GROQ_API_KEY=$(cat /tmp/groq_key 2>/dev/null)
[ -z "$GROQ_API_KEY2" ] && export GROQ_API_KEY2=$(cat /tmp/groq_key2 2>/dev/null)
[ -z "$GEMINI_API_KEY" ] && export GEMINI_API_KEY=$(cat /tmp/gemini_key 2>/dev/null)
# 03.12.2026: nicht nur Platz 1 prüfen — groq_text.mjs zählt die Plätze 1–5 selbst; ein leerer Platz 1 bei gesetzten Plätzen 2–5 liess den Aufseher diesen Runner dauernd neu starten.
# 06.12.2026: jeder Groq-Platz zählt (6–20, GROQ_API_KEYS_EXTRA), nicht nur 1–5
# 06.12.2026 (Gegenlesung KI-ZAEHLUNGEN-UNEINIG): EINE Zählung mit Aufseher und Importer (lib/ki_da.sh → ki_da.mjs fragt die Textkette selbst). Vorher verlangte dieser Runner zwingend eine Groq-Variable und starb bei reinem
# Kimi-/DeepSeek-/Gemini-Betrieb sofort (Exit 3) — der Aufseher startete ihn alle 20 min neu («Dauerläufer, der sofort stirbt, sieht aus wie einer, der läuft»).
. automation/lib/ki_da.sh
if ! ki_da; then echo "keine Text-KI (Groq/Kimi/DeepSeek/Gemini; /tmp/dienste.env?) — Queue bleibt offen"; exit 3; fi
# 05.09.2026: Grind-Pause gilt auch fuer den Queue-Runner. engine_keepalive stoppte bei
# dropship/_GRIND_PAUSE_BIS nur cj_runner2-5 — dieser Runner importierte weiter (20 Produkte
# um 08:28 bei VOLLEM Datei-Speicher, je ~5 Bilder). Vor jedem Importer-Aufruf pruefen; ein
# laufender Runner wartet also selbst, statt dass ihn jemand von aussen killen muss.
pause_pruefen(){
  local PBF=dropship/_GRIND_PAUSE_BIS
  while [ -f "$PBF" ] && [ "$(tr -dc 0-9 < "$PBF")" -gt "$(date -u +%s)" ] 2>/dev/null; do
    echo "### GRIND-PAUSE bis $(date -u -d @"$(tr -dc 0-9 < "$PBF")" +%d.%m.%H:%M) UTC — Queue-Runner wartet 10 min $(date -u +%H:%M)"
    sleep 600
  done
}
Q=automation/cj_search_queue.txt
# 🎯 13.10.2026 (Punkt K8): RELEVANZ-TOR. Bis heute setzte Zeile 48 «#done» bei JEDEM RC=0 — auch wenn die Suche nur
# Fremdware brachte (GEMESSEN 10./11.10.: «thermal underwear set women» → Strickset mit Cape + Plüsch-Hoodie, «hot water
# bottle …» → Golfbag-Abdeckung, Strickblazer, Photosensitivdrum für Toner, «ski base layer thermal» → Rundhals-T-Shirt).
# Jetzt: der Importer verwirft Treffer ohne Kernwort im CJ-Namen («irrelevant: …») und meldet je Suchauftrag
# «RELEVANT<TAB>n<TAB>search:…». #done nur bei n ≥ 1, bei n = 0 «#ohne-treffer JJJJ-MM-TT», ohne Zeile (Exit 3 =
# Punkte weg, Abbruch, keine Texte) bleibt der Auftrag offen. Kanarien laufen bei JEDEM Start; rot = Queue bleibt zu
# (Kategorie-Fill läuft weiter, er nutzt dieses Tor nicht). Tageszahlen: node automation/cj_sku_import.mjs --stand
QUEUE_ZU=0
if ! /opt/node22/bin/node automation/cj_sku_import.mjs --selbsttest; then
  echo "### ⛔ RELEVANZ-SELBSTTEST ROT — Suchaufträge bleiben zu (Fremdware-Gefahr), weiter mit Kategorie-Fill $(date -u +%H:%M)"
  QUEUE_ZU=1
fi
SKU_OUT=/tmp/cj_queue_sku.out
declare -A OHNE_ERGEBNIS=()
# Ein Suchbegriff darf bis zu 3 Produkte anlegen (Lücken füllen statt 1 Stück je Begriff); der Importer probiert
# dafür höchstens 9 relevante Kandidaten. Überschreibbar mit PRO_SUCHE=… beim Start.
export PRO_SUCHE="${PRO_SUCHE:-3}"
while [ "$QUEUE_ZU" = 0 ]; do
  mapfile -t BATCH < <(grep -v '^#' "$Q" | grep -v '^[[:space:]]*$' | head -4)
  [ ${#BATCH[@]} -eq 0 ] && break
  ITEMS=$(IFS=,; echo "${BATCH[*]}")
  echo "### BATCH: $ITEMS  $(date -u +%H:%M)"
  pause_pruefen
  ITEMS="$ITEMS" /opt/node22/bin/node automation/cj_sku_import.mjs 2>&1 | tee "$SKU_OUT"
  RC=${PIPESTATUS[0]}
  for line in "${BATCH[@]}"; do
    esc=$(printf '%s' "$line" | sed 's/[\/&]/\\&/g')
    case "$line" in
      search:*)
        N=$(awk -F'\t' -v it="$line" '$1=="RELEVANT" && $3==it {n=$2} END{print n}' "$SKU_OUT")
        if [[ "$N" =~ ^[0-9]+$ ]] && [ "$N" -ge 1 ]; then
          sed -i "s/^$esc\$/#done $esc/" "$Q"
        elif [ "$N" = 0 ]; then
          sed -i "s/^$esc\$/#ohne-treffer $(date -u +%F) $esc/" "$Q"
          echo "### ohne relevanten Treffer: $line → #ohne-treffer"
        elif [ $RC -eq 0 ]; then
          # Lauf sauber beendet, aber keine Zahl (z. B. «keine Texte» bei einem einzelnen Begriff): höchstens 3 Läufe
          # dieses Runners, dann parken — sonst dreht die Schleife alle 60 s auf derselben Zeile.
          OHNE_ERGEBNIS[$line]=$(( ${OHNE_ERGEBNIS[$line]:-0} + 1 ))
          if [ "${OHNE_ERGEBNIS[$line]}" -ge 3 ]; then
            sed -i "s/^$esc\$/#ohne-ergebnis $(date -u +%F) $esc/" "$Q"
            echo "### 3× ohne Ergebnis: $line → #ohne-ergebnis (von Hand prüfen)"
          fi
        fi ;;
      *) [ $RC -eq 0 ] && sed -i "s/^$esc\$/#done $esc/" "$Q" ;;
    esac
  done
  if [ $RC -ne 0 ]; then echo "Importer RC=$RC — Punkte weg? Pause 30min"; sleep 1800; continue; fi
  sleep 60
done
echo "### QUEUE LEER → Kategorie-Fill-ROTATION (voll gas, divers statt Nagel-Default)"
GRPDONE=/tmp/cj_grp_done.txt; touch $GRPDONE
GRPS="cjaccessoires cjdamenwinter cjbeleuchtung cjbaby cjherrenwinter cjpartydeko cjschmuckmehr cjhaustiermehr cjsportmehr cjbuero cjtaschenmehr cjautoinnen cjhaushaltmehr cjwerkzeug kueche storage pet sport musik cjelektronik cjgadgets cjauto cjhome cjhaustier cjtaschen cjschmuck cjdamen cjherren makeup skincare gaming cjbasteln cjspielelektronik cjbeautytools cjuhren cjsneaker cjschuhekids"
# ⚠️ 23.08.2026 (zweiter Akt derselben Lehre): Sind ALLE Gruppen im Ledger, uebersprang die
# Schleife jede einzelne und meldete sofort «CJ-Runner fertig» — der Aufseher startete das
# Skript alle 25 Minuten, es lief, und tat NICHTS. Im Log stand eine Startzeile und eine
# Fertigzeile; genau so sieht auch ein erfolgreicher Lauf aus. «Laeuft» ist nicht «arbeitet»,
# und «fertig» ist nicht «hat gearbeitet» — die ZAHL der bearbeiteten Gruppen muss gezaehlt werden.
# Deshalb: Ledger leeren und eine neue RUNDE starten, mit tieferer Paginierung (DEPTH-Lehre
# 29.07.: flache Top-Seiten sind laengst erschoepft, eine neue Runde auf Seite 5 findet 0 Neue).
OFFEN=0; for G in $GRPS; do grep -qx "$G" $GRPDONE || OFFEN=$((OFFEN+1)); done
if [ "$OFFEN" -eq 0 ]; then
  R=$(cat /tmp/cj_queue_round 2>/dev/null); [ -z "$R" ] && R=0
  R=$((R+1)); [ "$R" -gt 12 ] && R=1
  echo "$R" > /tmp/cj_queue_round
  : > $GRPDONE
  echo "### ALLE GRUPPEN ERLEDIGT → Runde $R, Ledger geleert"
fi
R=$(cat /tmp/cj_queue_round 2>/dev/null); [ -z "$R" ] && R=1
TIEFE=$((5 + R*3)); [ "$TIEFE" -gt 40 ] && TIEFE=40
echo "### RUNDE $R · MAXPAGE=$TIEFE"
for G in $GRPS; do
  grep -qx "$G" $GRPDONE && continue
  echo "### GRP $G $(date -u +%H:%M)"
  pause_pruefen
  GRP=$G CAP=25 MAXPAGE=$TIEFE GROUPS_FILE=automation/cj_groups_extra.json /opt/node22/bin/node automation/cj_category_fill.mjs 2>&1 | tee /tmp/cj_queue_grp.out
  RC=${PIPESTATUS[0]}
  [ $RC -ne 0 ] && { echo "GRP $G RC=$RC — Punkte weg? Stop."; break; }
  # ⚠️ Ein erschoepftes Tagesbudget (Code 16900500) beendet den Lauf mit «FERTIG: 0» und
  # Exit 0 — die Gruppe waere also als erledigt quittiert worden, obwohl NICHTS geholt wurde,
  # und die naechste Runde haette sie uebersprungen. Ein leeres Budget ist keine erledigte
  # Arbeit: Gruppe NICHT quittieren, Runde nicht weiterdrehen, abbrechen.
  if grep -q '16900500\|Insufficient API points' /tmp/cj_queue_grp.out; then
    echo "### CJ-Tagesbudget erschoepft bei GRP $G — Gruppe bleibt offen, Stop."
    break
  fi
  echo "$G" >> $GRPDONE
  sleep 45
done
echo "### CJ-Runner fertig $(date -u +%H:%M)"
