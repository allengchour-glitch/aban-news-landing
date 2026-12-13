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
  if [ -n "${AZURE_SPEECH_KEY:-}" ]; then export STIMME_MOTOR=azure STIMME_ANTEIL="${STIMME_ANTEIL:-0.5}"; else export STIMME_ANTEIL=0; fi
  # 23.09.: LAUTHEIT_2PASS=1 — der einstufige Weg schrieb AAC 96 kHz Mono (loudnorm gibt 192 kHz aus); zweistufig = -14 LUFS, 48 kHz Stereo.
  # 13.12.2026: Bild-Reels ZUERST (0 CJ-Aufrufe). Vorher kamen sie nach dem CJ-Motor, der bei ~stündlichen Container-Neustarts
  # nie fertig wurde → 0 Bild-Reels, 0 Posts in 24 h (reel_vorrat_wache: ready 0, TikTok erlaubt, Deckel 0/4).
  timeout 2400 python3 automation/bild_reel_auswahl.py --scharf --max "${BILD_MAX:-2}" 9>&- || true
  LAUTHEIT_2PASS=${LAUTHEIT_2PASS:-1} BATCH=${BATCH:-3} /opt/node22/bin/node automation/cj_video_reel_engine.mjs
  # 13.10.2026 (R2, A/B-Test Bild- gegen Video-Reels): danach Bild-Reels. Tagesdeckel, Gemini-Jury vor «ready» und die Abbruchregeln stehen im Skriptkopf;
  # es baut nur im Container (nicht auf dem Server). 03.12.2026: BILD_MAX = Bild-Reels je Durchlauf, Vorgabe 2 (vorher fest 1 → bei 4 Durchläufen am Tag höchstens
  # 4 Reels, der Deckel nach Bedarf [bis 6 ready/8 Renders] war damit gar nicht erreichbar; GEMESSEN: 4 Posts in 24 h statt 9 nach Takt, CJ-Video-Quelle 0 Kandidaten).
  INDEX_CALLS=${INDEX_CALLS:-150} flock -n /tmp/cj_video_index.lock /opt/node22/bin/node automation/cj_video_index.mjs 9>&- || true
  sleep "${TAKT:-21600}" 9>&-
done
