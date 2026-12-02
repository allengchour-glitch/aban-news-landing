#!/bin/bash
# autostart.sh — bootet die komplette LuxeStyle-Automatik (idempotent, ohne Secrets im Repo!).
# Secrets kommen aus der Umgebung (Claude-Code-Environment-Variablen) oder /tmp-Caches:
#   SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET  (Pflicht für alles)
#   BIGBUY_API_KEY                              (BigBuy-Import)
#   GROQ_API_KEY / GROQ_API_KEY2 / GROQ_API_KEY3                (DE-Titel/Texte)
#   CJ_EMAIL / CJ_API_KEY  ODER  /tmp/cj_token.json  (CJ-Import)
# Aufruf: bash automation/autostart.sh   (mehrfach aufrufbar — startet nur, was fehlt)
cd "$(dirname "$0")/.." || exit 1
NODE=${NODE:-/opt/node22/bin/node}
log(){ echo "[autostart] $*"; }

[ -z "$SHOPIFY_CLIENT_ID" ] && { log "SHOPIFY_CLIENT_ID fehlt → No-op. Secrets als Environment-Variablen setzen (Claude-Code-Umgebung) oder inline übergeben."; exit 0; }

# 15.10.2026: Dieser Hook startete cj_perpetual/cj_queue_runner/autocommit mit dem abgelehnten SHOPIFY_CLIENT_SECRET der
# Umgebung (60 statt 38 Zeichen) — nur engine_keepalive.sh prüfte ihn. Folge: cj_category_fill 6'832× «shTok: kein Token».
# Jetzt prüft jeder Startweg mit DERSELBEN Funktion (Urteil zwischengespeichert, Werte nie ausgegeben) und exportiert den
# gültigen Dateiwert, bevor hier irgendetwas startet.
. automation/lib/shopify_secret.sh && shopify_secret_heilen
[ "${SEC_GEHEILT:-0}" = 1 ] && log "Shopify-Secret der Umgebung abgelehnt → gültiger Dateiwert für alle Starts (Betreiber: Umgebungsvariable korrigieren)"

# ── CJ-Token besorgen (Cache → sonst frisch via CJ_EMAIL/CJ_API_KEY) ──
# 28.09.: Schreibweise «CJ_API_Key» (Betreiber) mit abdecken — Umgebungsvariablen sind gross-/kleinschreibungs-sensitiv.
CJ_API_KEY="${CJ_API_KEY:-${CJ_API_Key:-}}"; [ -n "$CJ_API_KEY" ] && export CJ_API_KEY
if [ ! -s /tmp/cj_token.json ] && [ -n "$CJ_EMAIL" ] && [ -n "$CJ_API_KEY" ]; then
  curl -s -X POST https://developers.cjdropshipping.com/api2.0/v1/authentication/getAccessToken \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"$CJ_EMAIL\",\"password\":\"$CJ_API_KEY\"}" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);json.dump({'accessToken':d['data']['accessToken']},open('/tmp/cj_token.json','w')) if d.get('data') else print('CJ-Auth fehlgeschlagen:',d.get('message'))" || true
fi

running(){ pgrep -f "$1" >/dev/null 2>&1; }

# 27.09.2026: Grind-Pause auch hier. autostart.sh brach bisher ohne SHOPIFY_CLIENT_ID sofort ab — seit die Variablen
# in der Umgebung stehen, lief es durch und startete beim Sitzungsstart cj_perpetual + cj_queue_runner, obwohl der
# Betreiber den Grind am 14.09. pausiert hat. Dieselben Schalter wie engine_keepalive.sh:
# dropship/_GRIND_PAUSE_BIS (UTC-Epoche in der Zukunft) ODER dropship/_GRIND_RUNNER_ZAHL = 0 → kein CJ-Import.
GRIND_AUS=0
PB_A=dropship/_GRIND_PAUSE_BIS; GRZ_A=$(cat dropship/_GRIND_RUNNER_ZAHL 2>/dev/null | tr -dc '0-9')
if [ -f "$PB_A" ] && [ "$(tr -dc 0-9 < "$PB_A")" -gt "$(date -u +%s)" ] 2>/dev/null; then GRIND_AUS=1; fi
[ "$GRZ_A" = "0" ] && GRIND_AUS=1
[ "$GRIND_AUS" = "1" ] && log "Grind pausiert (dropship/_GRIND_PAUSE_BIS / _GRIND_RUNNER_ZAHL) → kein CJ-Perpetual, kein Queue-Runner."

# ── 1. CJ-Perpetual (Dauer-Import, PRIORITY aus Env oder Default) ──
# 02.12.2026: Not-Aus nur für den Perpetual-Treiber (Spähtrupp cj-punkte: 0 Produkte in 10 Tagen, 39,5 % der Tagespunkte) — Datei anlegen = aus, löschen = wieder an.
if [ "$GRIND_AUS" = "0" ] && [ ! -f dropship/_CJ_PERPETUAL_AUS ] && [ -s /tmp/cj_token.json ] && ! running 'cj_perpetual.mjs'; then
  CJT=$(python3 -c "import json;print(json.load(open('/tmp/cj_token.json'))['accessToken'])")
  CJ_TOKEN="$CJT" WAREHOUSE="${WAREHOUSE:-DE}" \
    PRIORITY="${PRIORITY:-cjelektronik,cjgadgets,gaming,cjdamen,cjherren,kueche,cjhome}" \
    nohup "$NODE" automation/cj_perpetual.mjs >> /tmp/cj_perp.log 2>&1 &
  log "CJ-Perpetual gestartet (PID $!)"
fi

# ── 1b. Premium-Welle: solange /tmp/premium_wave_active existiert, wiederbeleben
#        (Scan ist seitenweise resumable via dropship/_premium_cands.json).
if [ -f /tmp/premium_wave_active ] && [ -n "$BIGBUY_API_KEY" ] && ! running 'premium_import.mjs'; then
  PAGES=1700 CAP=40 GAP=2500 nohup "$NODE" automation/premium_import.mjs >> /tmp/premium_live.log 2>&1 &
  log "Premium-Welle wiederbelebt (PID $!)"
fi

# ── VORFAHRT: Läuft der Premium-Import, bekommen andere BigBuy-Konsumenten PAUSE
#    (BigBuy-Rate-Limit ist SHARED, GEHIRN 14 — sonst 429-Sturm und alle verhungern).
PREMIUM_LAEUFT=0; running 'premium_import.mjs' && PREMIUM_LAEUFT=1

# ── 2. BigBuy-Import ── ⛔ DEAKTIVIERT (User 2026-07-10: «behalten, aber vorsichtig» — negative
# Trustpilot-Bewertungen + instabiler Bestand. Die 143 lagernden bleiben aktiv, aber KEIN neuer
# BigBuy-Import. Flag-Datei dropship/_bigbuy_import_disabled entfernen, um wieder zu aktivieren.
if [ ! -f dropship/_bigbuy_import_disabled ] && [ "$PREMIUM_LAEUFT" = "0" ] && [ -n "$BIGBUY_API_KEY" ] && [ -s /tmp/bb_cats.txt ] && ! running 'bigbuy_import.mjs'; then
  CATS="$(cat /tmp/bb_cats.txt)" PER="${PER:-8}" LIVE=1 \
    nohup "$NODE" automation/bigbuy_import.mjs >> /tmp/bb_live.log 2>&1 &
  log "BigBuy-Import gestartet (PID $!)"
fi

# ── 2b. CJ voll gas (Dauerauftrag User 2026-07-10: «bei reset cj und bigbuy wieder voll gas») ──
#        Queue-Runner arbeitet automation/cj_search_queue.txt ab (4er-Batches, #done-Marker),
#        danach Kategorie-Fill CAP=60. Braucht /tmp/cj_token.json (sonst No-op).
if [ "$GRIND_AUS" = "0" ] && [ -s /tmp/cj_token.json ] && ! running 'cj_queue_runner.sh' && ! running 'cj_sku_import.mjs' && ! running 'cj_category_fill.mjs'; then
  # 13.10.2026: Repo-Fassung gewinnt IMMER (cmp), nicht nur wenn /tmp fehlt. Bis heute lief nach jedem
  # Sitzungsstart die /tmp-Kopie vom 27.09. weiter — ohne Relevanz-Tor (Fremdware: Golfbag-Abdeckung,
  # Toner-Trommel) und mit «#done» bei 0 Treffern (SEO-Sofort K8, Prüfbericht 13.10.).
  if [ -f automation/cj_queue_runner.sh ] && ! cmp -s automation/cj_queue_runner.sh /tmp/cj_queue_runner.sh; then
    cp automation/cj_queue_runner.sh /tmp/cj_queue_runner.sh && chmod +x /tmp/cj_queue_runner.sh
  fi
  if [ -x /tmp/cj_queue_runner.sh ]; then
    nohup bash /tmp/cj_queue_runner.sh >> /tmp/cj_runner.log 2>&1 &
    log "CJ-Queue-Runner gestartet (PID $!)"
  fi
fi

# ── 3. GMC-Beschreibungs-Anreicherung (resümiert am Cursor, beendet sich am Listen-Ende) ──
if [ -f dropship/gmc_desc_ids.txt ] && ! running 'gmc_desc_enrich.mjs'; then
  POS=$(cat dropship/_gmc_enrich_pos.txt 2>/dev/null || echo 0)
  TOTAL=$(wc -l < dropship/gmc_desc_ids.txt)
  if [ "$POS" -lt "$TOTAL" ] 2>/dev/null; then
    LIMIT=3000 nohup "$NODE" automation/gmc_desc_enrich.mjs >> /tmp/gmc_enrich.log 2>&1 &
    log "GMC-Anreicherung gestartet (PID $!, ab $POS/$TOTAL)"
  fi
fi

# ── 3b. Lieferbarkeits-Wächter (GEHIRN 14, «nie wieder #1004/#1006/#1007»):
#        prüft aktive BigBuy-Produkte (teuerste zuerst), draftet unlieferbare;
#        OK-Ledger macht ihn inkrementell. Danach REVIVE-Pass (wieder-lieferbare zurückholen).
if [ "$PREMIUM_LAEUFT" = "0" ] && [ -n "$BIGBUY_API_KEY" ] && ! running 'bigbuy_viability_guard.mjs'; then
  nohup bash -c "LIMIT=800 GAP=1800 '$NODE' automation/bigbuy_viability_guard.mjs >> /tmp/viability_live.log 2>&1; REVIVE=1 LIMIT=300 GAP=1800 '$NODE' automation/bigbuy_viability_guard.mjs >> /tmp/viability_live.log 2>&1" > /dev/null 2>&1 &
  log "Viability-Guard gestartet (PID $!, 800er-Tranche + REVIVE)"
fi

# ── 3c. Auto-Order-Radar: prüft bezahlte unerfüllte BigBuy-Orders (DRY → Bericht /tmp/bb_orders.log;
#        echte Bestellung löst die Session mit CONFIRM=1 aus, nach Margen-Blick).
if [ "$PREMIUM_LAEUFT" = "0" ] && [ -n "$BIGBUY_API_KEY" ] && ! running 'bb_auto_order.mjs'; then
  nohup "$NODE" automation/bb_auto_order.mjs >> /tmp/bb_orders.log 2>&1 &
  log "Auto-Order-Radar (DRY) gestartet (PID $!)"
fi

# ── 4. Auto-Committer (Ledger-Drift alle 5 Min) ──
# 12.10.2026: Die Repo-Fassung (automation/autocommit.sh) holt VOR dem Push und merged origin; die alte Inline-Schleife
# hier hat nie gefetcht. Gemessen: ein lokaler Commit blieb liegen, der Push wurde «fetch first» abgewiesen, der
# Stop-Hook meldete dauerhaft «1 unpushed commit». Die Schleife ist jetzt die Repo-Datei, nicht mehr dieser Text.
if ! running 'automation/autocommit.sh'; then
  nohup bash automation/autocommit.sh > /tmp/autocommit.log 2>&1 &
  log "Auto-Committer (Repo-Fassung, merge vor Push) gestartet (PID $!)"
fi

# ── 5. Aufseher (19.10.2026): GEMESSEN fixer_keepalive.log — kein Aufseher von 15.10. 04:37 bis 18.10. 20:03 (87 h), obwohl dieser Hook in der Zeit
# Container-Autocommits startete (137 Commits). Der Aufseher hing allein an der Stunden-Routine. engine_keepalive.sh ist idempotent (Sperre, Herzschlag).
if ! ps -eo args --no-headers | awk '$1=="bash" && $2 ~ /engine_keepalive\.sh$/ {f=1} END{exit(f?0:1)}'; then
  nohup setsid bash automation/engine_keepalive.sh >> /tmp/engine_keepalive_vom_hook.log 2>&1 &
  log "Keepalive/Aufseher über den Hook angestossen (PID $!)"
fi

# ── 6. Variantenbilder ≥ 500 px (25.11.2026, Google-Frist 31.01.2027): GEMESSEN 25.11. — nach den Neustarts 18:42 und 20:00
# lief der Lauf NICHT, bis der Aufseher-Kreis den Block erreichte (nur 1 Start im Aufseher-Log 17:47; ~18 Bilder/Min., wenn er läuft).
# Darum startet ihn auch der Neustart-Hook; flock verhindert Doppelläufe, fertig = Logzeile «noch offen ~0».
if [ -f automation/variantenbild_500.py ] && ! tail -1 /tmp/variantenbild_500.log 2>/dev/null | grep -qE "noch offen ~0$|^offen: 0 "; then
  if ! ps -eo args --no-headers | grep -q "^python3 automation/variantenbild_500.py"; then
    touch /tmp/variantenbild_500.log
    SCHARF=1 CAP=3000 WORKERS=8 nohup setsid bash -c "exec 9>/tmp/lock_variantenbild_500.lock; flock -n 9 || exit 0; exec python3 automation/variantenbild_500.py" >> /tmp/variantenbild_500.log 2>&1 9>&- &
    log "Variantenbilder-500 gestartet (PID $!)"
  fi
fi

log "fertig. Laufend: $(pgrep -fc 'cj_perpetual|bigbuy_import|gmc_desc' 2>/dev/null || echo 0) Engine(s)."
