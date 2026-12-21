#!/bin/bash
# Baut in ruhigem Takt neue Reels aus CJ-Produktvideos und legt sie in die Warteschlange.
#
# Auch diese Datei lag bisher nur unter /tmp und war nach dem Container-Wipe weg (siehe
# Kommentarkopf von social_autopilot.sh). Der eigentliche Motor — `cj_video_reel_engine.mjs` —
# war committet, nur der Dauerlauf drumherum nicht. Das genügt nicht: ohne ihn läuft der Motor
# genau einmal und danach nie wieder.
#
# Der Motor ist fortsetzbar (Ledger `dropship/_cj_reel_done.txt`, Cursor /tmp/cj_reel_cursor.txt)
# und legt am Katalogende von selbst wieder vorn an. Ein Neustart verursacht also keine Doppelung.
set -u

# ── Bausteine (13.12.2026, Auftrag «reelindex») — reine Funktionen, per `source` testbar (reel_engine_runner_test.sh) ──
# Befund 13.12.: dropship/_cj_video_index.json stand seit 08.12. 21:11 still. Der Index-Schritt lief als LETZTER Schritt
# der Schleife; der Container startet ~stündlich neu und der CJ-Motor davor wird selten fertig → Index nie erreicht →
# CJ-Video-Quelle 0 Kandidaten. Jetzt: Index VOR dem CJ-Motor, aber nur wenn er älter als 48 h ist und nicht im
# CJ-Vorrang-Fenster (00:00–01:30 UTC, cj_vorrang_fenster.sh), mit flock und INDEX_CALLS=60 (statt 150).
INDEX_MAX_H=${INDEX_MAX_H:-48}
# index_alter_h <datei> [jetzt_epoch] → Alter in ganzen Stunden aus dem Feld «stand» (sonst mtime); fehlt/unlesbar → 99999
index_alter_h() {
  local f="$1" jetzt="${2:-$(date -u +%s)}" t=""
  [ -s "$f" ] || { echo 99999; return; }
  t=$(python3 -c 'import json,sys,datetime
try:
  s=json.load(open(sys.argv[1])).get("stand","")
  print(int(datetime.datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()))
except Exception: pass' "$f" 2>/dev/null)
  [ -n "$t" ] || t=$(stat -c %Y "$f" 2>/dev/null)
  [ -n "$t" ] || { echo 99999; return; }
  echo $(( (jetzt - t) / 3600 ))
}
# index_faellig <alter_h> <im_fenster 0|1> → Exit 0 = jetzt Index bauen
index_faellig() {
  [ "$2" = 1 ] && return 1          # Vorrang-Fenster: CJ-Punkte gehören dort Bestellungen/Kosten
  [ "$1" -gt "$INDEX_MAX_H" ]
}
# azure_stimme_anteil <http_code> <gewollter_anteil> → Anteil; NUR ein bestätigtes 200 behält die Stimme.
# 401/403 (Schlüssel tot, gemessen 13.12. im Log «azure: HTTP Error 401») und jeder andere Code → 0 (Hausregel: Videos ohne Stimme).
azure_stimme_anteil() {
  if [ "$1" = 200 ]; then echo "$2"; else echo 0; fi
}
# azure_probe → HTTP-Code des Token-Endpunkts (nur Lesen, kein TTS, keine Kosten); ohne Schlüssel/Region «000»
azure_probe() {
  [ -n "${AZURE_SPEECH_KEY:-}" ] && [ -n "${AZURE_SPEECH_REGION:-}" ] || { echo 000; return; }
  local c   # curl schreibt bei Verbindungsfehler selbst «000» (-w) — kein zweites «|| echo 000» (sonst «000000» im Log)
  c=$(curl -s -o /dev/null -m 15 -w '%{http_code}' -X POST -H "Ocp-Apim-Subscription-Key: ${AZURE_SPEECH_KEY}" -H 'Content-Length: 0' \
    "${AZURE_PROBE_URL:-https://${AZURE_SPEECH_REGION}.api.cognitive.microsoft.com/sts/v1.0/issueToken}" 2>/dev/null)
  echo "${c:-000}"
}
# Beim `source` hier aufhören — keine Sperre, keine Schleife.
if [ "${BASH_SOURCE[0]}" != "$0" ]; then return 0; fi

# `bash automation/reel_engine_runner.sh --selbsttest` → prüft die Bausteine mit Ködern aus dem echten Fall, ohne Sperre/Netz/Schleife.
if [ "${1:-}" = --selbsttest ]; then
  _f=0; _n=0; _d=$(mktemp -d)
  pruefe() { _n=$((_n+1)); if [ "$2" != "$3" ]; then echo "FEHLER $1: '$2' ≠ '$3'"; _f=$((_f+1)); fi; }
  jetzt=$(date -u -d 2026-12-13T12:00:00Z +%s)
  printf '{"stand":"2026-12-08T21:11:51.835Z","cursor":{"k":417}}' > "$_d/alt.json"          # Köder: echter Stand vom 08.12.
  printf '{"stand":"2026-12-13T02:00:00Z"}' > "$_d/frisch.json"
  printf '{"stand":"2026-12-11T11:00:00Z"}' > "$_d/grenze49.json"
  printf '{"stand":"2026-12-11T13:00:00Z"}' > "$_d/grenze47.json"
  printf 'kaputt' > "$_d/kaputt.json"; touch -d 2026-12-13T10:00:00Z "$_d/kaputt.json"
  pruefe "Alter 08.12. 21:11 → 13.12. 12:00" "$(index_alter_h "$_d/alt.json" "$jetzt")" 110
  pruefe "frischer Index 10 h" "$(index_alter_h "$_d/frisch.json" "$jetzt")" 10
  pruefe "fehlende Datei → 99999" "$(index_alter_h "$_d/nichts.json" "$jetzt")" 99999
  pruefe "kaputtes JSON → mtime (2 h)" "$(index_alter_h "$_d/kaputt.json" "$jetzt")" 2
  index_faellig 110 0 && r=ja || r=nein; pruefe "110 h, ausserhalb Fenster → bauen" "$r" ja
  index_faellig 110 1 && r=ja || r=nein; pruefe "110 h, IM Vorrang-Fenster → nicht" "$r" nein
  index_faellig 10 0 && r=ja || r=nein;  pruefe "10 h → nicht" "$r" nein
  index_faellig "$(index_alter_h "$_d/grenze49.json" "$jetzt")" 0 && r=ja || r=nein; pruefe "49 h → bauen" "$r" ja
  index_faellig "$(index_alter_h "$_d/grenze47.json" "$jetzt")" 0 && r=ja || r=nein; pruefe "47 h → nicht" "$r" nein
  index_faellig 99999 0 && r=ja || r=nein; pruefe "kein Index → bauen" "$r" ja
  pruefe "Azure 401 (echter Log-Fall) → 0" "$(azure_stimme_anteil 401 0.5)" 0
  pruefe "Azure 403 → 0" "$(azure_stimme_anteil 403 0.5)" 0
  pruefe "Azure ohne Antwort 000 → 0" "$(azure_stimme_anteil 000 0.5)" 0
  pruefe "Azure 200 → gewollter Anteil" "$(azure_stimme_anteil 200 0.5)" 0.5
  pruefe "Probe ohne Schlüssel → 000 (kein Netz)" "$(AZURE_SPEECH_KEY='' azure_probe)" 000
  pruefe "Probe ohne Verbindung → genau 000 (nicht 000000)" "$(AZURE_SPEECH_KEY=x AZURE_SPEECH_REGION=y AZURE_PROBE_URL=http://127.0.0.1:1/x azure_probe)" 000
  # Die Schleife: Index-Schritt steht VOR dem CJ-Motor, nach dem Bild-Reel-Schritt, mit flock und Vorgabe 60 Aufrufe.
  src="${BASH_SOURCE[0]}"
  zi=$(grep -n '^ *INDEX_CALLS=.*node automation/cj_video_index[.]mjs' "$src" | head -1 | cut -d: -f1)
  zm=$(grep -n '^ *LAUTHEIT_2PASS=.*node automation/cj_video_reel_engine[.]mjs$' "$src" | head -1 | cut -d: -f1)
  zb=$(grep -n '^ *timeout [0-9]* python3 automation/bild_reel_auswahl[.]py --scharf' "$src" | head -1 | cut -d: -f1)
  pruefe "Index vor CJ-Motor" "$([ -n "$zi" ] && [ -n "$zm" ] && [ "$zi" -lt "$zm" ] && echo ja)" ja
  pruefe "Bild-Reels bleiben vor dem CJ-Motor" "$([ -n "$zb" ] && [ "$zb" -lt "$zm" ] && echo ja)" ja
  pruefe "genau ein Index-Aufruf" "$(grep -c '^ *[A-Z_]*=.*node automation/cj_video_index[.]mjs' "$src")" 1
  pruefe "Index mit flock + INDEX_CALLS 60" "$(sed -n "${zi}p" "$src" | grep -c 'INDEX_CALLS=${INDEX_CALLS:-60}.*flock -n /tmp/cj_video_index.lock')" 1
  rm -rf "$_d"
  if [ "$_f" = 0 ]; then echo "SELBSTTEST BESTANDEN ($_n Prüfungen)"; exit 0; else echo "SELBSTTEST: $_f von $_n FEHLER"; exit 1; fi
fi

cd "$(dirname "$0")/.." || exit 1

exec 9>/tmp/reel_engine_runner.lock
# ⚠️ `9>&-` ist KEIN Beiwerk (29.08.2026). `exec 9>lock` wird an JEDES Kind vererbt —
# auch an `sleep`. Stirbt die Schleife, haelt der verwaiste sleep die flock-Sperre bis
# zu zwei Stunden weiter, und jeder Neustart beendet sich mit «laeuft bereits», waehrend
# der Motor in Wahrheit still steht. Live nachgewiesen: /tmp/social_autopilot.lock wurde
# von `sleep 900` (PID 2193) gehalten, /tmp/website_hygiene.lock von `sleep 7200`.
flock -n 9 || { echo "$(date -u +%H:%M) Reel-Motor läuft bereits — dieser Start endet."; exit 0; }

source /tmp/secrets_env.sh 2>/dev/null
# 22.09.2026 (v2-Motor): Token-Datei /tmp/cj_shop_token.txt genuegt; CJ-Token aus /tmp/cj_token.json.
[ -s /tmp/cj_token.json ] || { echo "$(date -u +%H:%M) ⚠️ /tmp/cj_token.json fehlt — Reel-Motor startet nicht."; exit 0; }
if [ ! -s /tmp/cj_shop_token.txt ] && { [ -z "${SHOPIFY_CLIENT_ID:-}" ] || [ -z "${SHOPIFY_CLIENT_SECRET:-}" ]; }; then
  # Ohne Zugangsdaten würde der Motor bei jedem Durchlauf still scheitern. Lieber einmal
  # deutlich sagen, was fehlt, als alle 30 Minuten ein leeres Log zu erzeugen.
  echo "$(date -u +%H:%M) ⚠️ SHOPIFY_CLIENT_ID/_SECRET fehlen — Reel-Motor startet nicht."
  exit 0
fi

while true; do
  # Kadenz 22.09.: 2 Reels alle 6 h (= 8/Tag; Verbrauch IG 3/Tag + TikTok 2/Tag). Ablage bis zum Grow-Plan im Repo (~1,5 MB je Reel).
  # Video-Index zuerst (22.09.): 150 CJ-Listen-Aufrufe je Lauf fuellen dropship/_cj_video_index.json,
  # der Motor nimmt daraus fast sichere Treffer. BATCH 3 (Betreiber 22.09.: TikTok + Instagram im Fokus,
  # jede Plattform bekommt ein EIGENES Reel → Bedarf ~5–6 je Tag).
  # 28.09.2026: Index kam hier ZUERST — 150 CJ-Aufrufe hinter dem Kosten-Vorrang brauchten länger als der Container lebt
  # (Neustart ~stündlich), der Motor darunter lief seit 27.09. 20:00 nie (Cursor fest, 4 Reels ready). Jetzt: Motor zuerst
  # (braucht wenige Aufrufe, Anteil-Regel in cj_takt.mjs), Index danach für den nächsten Lauf.
  # 23.09.: Sprecherstimme NUR über Azure (Betreiber-Schlüssel, Speech-Ressource switzerlandnorth — kommerzielle Lizenz;
  # edge-tts hat keine, Piper nur mit Betreiber-Ja). Jede dritte Reel (Betreiber «stimme maximal», Hausregel «ohne
  # Voiceover» vom Juni damit abgelöst). Scheitert Azure, entsteht die Reel ohne Stimme — kein Ausweichen.
  # Die Datei /tmp/azure_speech.env stirbt mit einem Wipe; Dauerlösung = AZURE_SPEECH_KEY/_REGION als Umgebungsvariablen.
  if [ -z "${AZURE_SPEECH_KEY:-}" ] && [ -s /tmp/azure_speech.env ]; then set -a; . /tmp/azure_speech.env; set +a; fi
  if [ -n "${AZURE_SPEECH_KEY:-}" ]; then
    # 13.12.2026: Schlüssel vorhanden heisst nicht gültig (Log: «azure: HTTP Error 401» bei jeder Reel). Einmal je Runde prüfen;
    # nur 200 behält die Stimme. Der gewollte Anteil bleibt in STIMME_GEWOLLT, damit ein reparierter Schlüssel ohne Neustart wirkt.
    # 20.12.2026 (Betreiber-Entscheid Werbestil: KEINE Stimme, kein Voiceover): Vorgabe 0 statt 0.5 — eine Stimme nur noch, wenn
    # STIMME_GEWOLLT/STIMME_ANTEIL ausdruecklich gesetzt ist (vorher haette ein reparierter Azure-Schluessel sie still eingeschaltet).
    STIMME_GEWOLLT="${STIMME_GEWOLLT:-${STIMME_ANTEIL:-0}}"
    _az=$(azure_probe)
    export STIMME_MOTOR=azure STIMME_ANTEIL="$(azure_stimme_anteil "$_az" "$STIMME_GEWOLLT")"
    [ "$STIMME_ANTEIL" = 0 ] && echo "$(date -u +%H:%M) Azure-Stimme aus (Probe HTTP $_az) → Reels ohne Stimme."
  else export STIMME_ANTEIL=0; fi
  # 23.09.: LAUTHEIT_2PASS=1 — der einstufige Weg schrieb AAC 96 kHz Mono (loudnorm gibt 192 kHz aus); zweistufig = -14 LUFS, 48 kHz Stereo.
  # 13.12.2026: Bild-Reels ZUERST (0 CJ-Aufrufe). Vorher kamen sie nach dem CJ-Motor, der bei ~stündlichen Container-Neustarts
  # nie fertig wurde → 0 Bild-Reels, 0 Posts in 24 h (reel_vorrat_wache: ready 0, TikTok erlaubt, Deckel 0/4).
  timeout 2400 python3 automation/bild_reel_auswahl.py --scharf --max "${BILD_MAX:-3}" 9>&- || true   # 16.12.2026: 3 je Lauf (Deckel 9/Tag, ~5 Läufe/Tag gemessen)
  # 13.12.2026 (Auftrag «reelindex»): Index VOR den CJ-Motor — nur wenn älter als INDEX_MAX_H (48 h) und nicht im Vorrang-Fenster.
  _alter=$(index_alter_h dropship/_cj_video_index.json)
  _fenster=0; { source automation/cj_vorrang_fenster.sh && cj_vorrang_zeit; } 2>/dev/null && _fenster=1
  if index_faellig "$_alter" "$_fenster"; then
    echo "$(date -u +%H:%M) Video-Index ${_alter} h alt → Nachfüllen (${INDEX_CALLS:-60} Aufrufe)."
    INDEX_CALLS=${INDEX_CALLS:-60} timeout 2400 flock -n /tmp/cj_video_index.lock /opt/node22/bin/node automation/cj_video_index.mjs 9>&- || true
  fi
  LAUTHEIT_2PASS=${LAUTHEIT_2PASS:-1} BATCH=${BATCH:-3} /opt/node22/bin/node automation/cj_video_reel_engine.mjs
  # 13.10.2026 (R2, A/B-Test Bild- gegen Video-Reels): danach Bild-Reels. Tagesdeckel, Gemini-Jury vor «ready» und die Abbruchregeln stehen im Skriptkopf;
  # es baut nur im Container (nicht auf dem Server). 03.12.2026: BILD_MAX = Bild-Reels je Durchlauf, Vorgabe 2 (vorher fest 1 → bei 4 Durchläufen am Tag höchstens
  # 4 Reels, der Deckel nach Bedarf [bis 6 ready/8 Renders] war damit gar nicht erreichbar; GEMESSEN: 4 Posts in 24 h statt 9 nach Takt, CJ-Video-Quelle 0 Kandidaten).
  # 13.12.2026: der Index-Schritt hier am Schleifenende (INDEX_CALLS 150) ist nach oben gewandert (s. vor dem CJ-Motor).
  sleep "${TAKT:-21600}" 9>&-
done
