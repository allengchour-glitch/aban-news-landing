#!/bin/bash
# engine_keepalive.sh — EINE Wahrheit für «welche Dauerläufer müssen laufen».
#
# ⚠️ WARUM ES DAS GIBT (teuer gelernt 20.08.2026, Lehre 1 vierter Akt):
# Beide Stunden-Routinen trugen ihre eigene Prüfliste im Prompt-Text — und beide prüften
#   ps -eo args | awk -v s="cj_runner2.sh" '$1=="bash" && index($0,s)'
# Die Wrapper /tmp/cj_runner2.sh enden aber auf
#   exec bash /tmp/cj_runner_template.sh cj_runner2
# und `exec` LÖSCHT den Wrapper-Namen aus der Prozessliste. Gesucht wurde «cj_runner2.sh»,
# in der Prozessliste steht «cj_runner2» — die Prüfung fand also NIE einen laufenden Runner
# und startete stündlich vier neue. Gefunden wurden 12 Runner in drei Generationen; sie
# teilen sich CJs Limit von 1 Anfrage/Sekunde, drosseln sich also gegenseitig.
#
# Regel daraus: Eine Prozessprüfung muss gegen die ECHTE Kommandozeile geschrieben werden
# (ps ansehen!), nicht gegen den Dateinamen, den man gestartet hat. Und die Liste gehört
# an EINE Stelle im Repo, nicht in zwei Routine-Prompts, die auseinanderlaufen.
#
# Nutzung: bash automation/engine_keepalive.sh   (idempotent, startet nur was fehlt)

# 22.12.2026: NUR EIN LAUF GLEICHZEITIG. Nach einem Container-Neustart startet der Hook (autostart.sh) diesen Lauf, und Sekunden später
# kommt die Stunden-Routine mit demselben Befehl. Beide zählten «0 Runner» und starteten je vier → acht CJ-Runner (gemessen 04:15 UTC).
# autostart.sh und der Aufseher prüfen vorher per ps, die Routine nicht. `flock -o` schliesst den Deskriptor vor dem Start: kein Kind erbt
# die Sperre (Falle vom 20.08.). Wer wartet vergeblich, startet NICHTS und druckt den Stand; Halter älter als 40 min = hängt → trotzdem laufen.
EK_SPERRDATEI="${EK_SPERRDATEI:-/tmp/engine_keepalive_lauf.lock}"
if [ -z "${EK_SPERRE:-}" ] && command -v flock >/dev/null 2>&1; then
  flock -o -w "${EK_WARTEN:-45}" -E 75 "$EK_SPERRDATEI" env EK_SPERRE=1 bash "$0" "$@"; EK_RC=$?
  [ "$EK_RC" -ne 75 ] && exit "$EK_RC"
  EK_ALTER=$(ps -eo etimes,args --no-headers | awk '$2=="flock" && /engine_keepalive\.sh/ && $1>m {m=$1} END{print m+0}')
  if [ "$EK_ALTER" -lt "${EK_HAENGT:-2400}" ]; then
    echo "KEEPALIVE: läuft schon seit ${EK_ALTER}s (Hook oder Aufseher) — kein zweiter Start"
    EK_NUR_STAND=1
  fi
fi
unset EK_SPERRE

# zaehle <muster> — argv-basiert. Die eigene bash -c-Hülle hat argv1="-c" und matcht nie.
zaehle() { ps -eo args --no-headers | awk -v s="$1" '$1=="bash" && index($0,s)' | wc -l; }

# ⚠️ ZAEHLER UND TOETER MUESSEN DASSELBE MUSTER BENUTZEN (27.08.2026).
# `zaehle` ist absichtlich lose (`index($0,s)`), weil der CJ-Wrapper seinen Namen per `exec`
# verliert und nur noch als argv2 auftaucht. Fuer den Aufseher wurde damit GEZAEHLT, aber mit
# einem strengen Muster (`$4 ~ /fixer_keepalive\.sh$/`) GETOETET — zwei Fragen, zwei Antworten.
# Am 27.08. meldete der Zaehler «13 Instanzen → 12 beendet», waehrend nur EINE echte lief:
# der lose Zaehler trifft jeden Prozess, in dessen Kommandozeile der Name irgendwo vorkommt.
# Das ist die `pgrep -f`-Falle von Lehre 1 in neuer Verkleidung — diesmal nicht im eigenen
# Aufruf, sondern in fremden Kindprozessen. Der Aufseher wird deshalb ueberall mit DEM
# Muster gezaehlt, mit dem er auch beendet wird.
# ⚠️ KORREKTUR ZUR ANNAHME VON HEUTE FRUEH: Nicht das lose Muster war schuld an
# «13 Instanzen». Die Treffer sind ECHT — es sind aber keine zweiten Aufseher, sondern
# FORKS DES EINEN. Bash forkt fuer jedes `( … & )` und jedes `$(…)` einen Subshell, und
# ein Subshell BEHAELT die Kommandozeile des Elternprozesses. Belegt am 27.08.:
#   PID 7846 SID 7846  ← der echte Aufseher
#   PID 8033 SID 7846, PID 8246 SID 7846, … (13 weitere, alle SID 7846)
# Alle haben PPID 1 (der Aufseher laeuft per setsid), sehen also aus wie eigenstaendige
# Prozesse. Das alte Abraeumen hat damit die ARBEITENDEN Subshells des laufenden Aufsehers
# erschlagen. Unterschieden wird jetzt an der SITZUNG: der per setsid gestartete Aufseher
# ist Sitzungsfuehrer (pid == sid), seine Forks sind es nie.
aufseher_pids() {
  ps -eo pid,sid,etimes,args --no-headers \
    | awk '$1==$2 && $4=="bash" && $5 ~ /fixer_keepalive\.sh$/ {print $3, $1}' | sort -n
}
zaehle_aufseher() { aufseher_pids | wc -l; }

# Die Routine kann schon während der Vorbereitung auslaufen. Den Startzustand
# sofort melden, das Ergebnis der Neustarts später getrennt ausgeben.
stand_zeile() (
  set -o pipefail
  local runner aufseher
  if runner=$(zaehle cj_runner) && aufseher=$(zaehle_aufseher); then
    printf '%s: %s CJ-Runner, Aufseher=%s\n' "$1" "$runner" "$aufseher"
  else
    printf '%s: unklar (Prozessliste nicht lesbar)\n' "$1"
  fi
)
stand_zeile STAND
if [ -n "${EK_NUR_STAND:-}" ]; then
  [ -n "${EK_TEST:-}" ] || timeout 60 python3 "$(dirname "$0")/bestell_ampel.py" 2>/dev/null
  exit 0
fi
[ -z "${EK_TEST:-}" ] || { echo "TEST: gestartet"; sleep "$EK_TEST"; exit 0; }

cd /home/user/aban-news-landing || exit 1
REPO_AUTO=/home/user/aban-news-landing/automation
REPO=$(dirname "$REPO_AUTO")   # 23.09.: Zeile 454 nutzte $REPO, ohne dass es je gesetzt war (cd "" = No-op, lief nur zufaellig im Repo)
# 15.10.2026: Git-Hooks des Ledger-Schrumpf-Tors (automation/githooks) bei JEDEM Lauf setzen — idempotent, auch auf dem
# Server-Klon. Ohne sie gingen Hand-Commits und saubere Merges am Tor vorbei (Prüfung wf_52c54405; ad98acf1d war ein Hand-Commit).
python3 "$REPO/automation/ledger_schrumpf_tor.py" --haken 2>/dev/null || true

# 13.10.2026 (Hetzner-Plan Schritt 4): Der Rewind-Alarm unten («hinten > 5») schlug ~4× am Tag FALSCH an — auf dem
# Server (106 Tage Uptime) heisst «hinten» nur, dass die Cloud seit dem letzten 10-Min-Takt mehr als 5 Commits gepusht hat.
# Jeder Fehlalarm tötete alle Motoren, legte einen Stash an und holte per Ledger-Union gelöschte Zeilen zurück (27 Fälle
# in 7 Tagen, git log). Ein echter Snapshot-Restore passiert nur beim BOOTEN — also nur auslösen, wenn der Rechner frisch läuft.
frisch_gebootet() {   # frisch_gebootet [sekunden] — 0 = Uptime unter 1800 s; ohne Argument aus /proc/uptime; unlesbar = nein
  local up="${1-$(cut -d' ' -f1 /proc/uptime 2>/dev/null)}"
  up="${up%%.*}"
  case "$up" in ''|*[!0-9]*) return 1 ;; esac
  [ "$up" -lt 1800 ]
}
# 13.10.2026 (Hetzner-Plan Schritt 4, Prüfer-Nachtrag): Der «falsche» Rewind-Alarm war zugleich die EINZIGE Selbstheilung
# des Server-Klons. autocommit.sh nimmt nur dropship/ auf; ändert ein Server-Wächter eine versionierte Datei ausserhalb
# (ig_bildformat.py → social/posts_image.csv, 6 h, SCHARF=1), bricht jedes `git merge origin` ab, der Push wird abgewiesen
# und die ungepushten Commits altern. Belege: 98 Stashes auf dem Server (letzter 13.10. 00:21), Union-Commit 883bef3aa
# (12.10.) spielte social/posts_image.csv aus dem Server-Stash zurück. Darum: Alarm nur unterdrücken, wenn der Push NICHT
# hängt — der älteste ungepushte Commit (origin..HEAD) ist im Normalbetrieb höchstens ~10–20 min alt.
haengt_aus_zeiten() {   # haengt_aus_zeiten <jetzt> < Commit-Zeiten (%ct, je Zeile) → Alter des ältesten in s; keiner/unlesbar = 0
  local jetzt="$1" t_alt
  t_alt=$(grep -E '^[0-9]+$' | sort -n | head -1)
  case "$jetzt" in ''|*[!0-9]*) echo 0; return ;; esac
  case "$t_alt" in ''|*[!0-9]*) echo 0; return ;; esac
  [ "$jetzt" -gt "$t_alt" ] && echo $(( jetzt - t_alt )) || echo 0
}
haengt_seit() {   # Alter (s) des ältesten ungepushten Commits auf diesem Klon; 0 = keiner (nur lesend: git log)
  git log origin/claude/luxestyle-status-tztnn1..HEAD --format=%ct 2>/dev/null | haengt_aus_zeiten "$(date +%s)"
}
rewind_entscheid() {   # rewind_entscheid <hinten> <uptime_s> <haengt_s> → ruhig | unterdruecken | ausloesen
  local hinten="${1:-0}" up="$2" haengt="${3:-0}"
  case "$hinten" in ''|*[!0-9]*) hinten=0 ;; esac
  case "$haengt" in ''|*[!0-9]*) haengt=0 ;; esac
  [ "$hinten" -gt 5 ] || { echo ruhig; return; }
  if ! frisch_gebootet "$up" && [ "$haengt" -lt 1800 ]; then echo unterdruecken; else echo ausloesen; fi
}
# Probe ohne Motoren: KEEPALIVE_SELBSTTEST=1 bash automation/engine_keepalive.sh  (optional KEEPALIVE_UPTIME=<s> als Zusatzfall)
if [ -n "${KEEPALIVE_SELBSTTEST:-}" ]; then
  st_fehler=0; st_zahl=0
  for st_fall in "0:ja" "120.55:ja" "1799.99:ja" "1800:nein" "1800.01:nein" "9158400.12:nein" ":nein" "abc:nein"; do
    st_wert="${st_fall%:*}"; st_soll="${st_fall##*:}"; st_zahl=$((st_zahl+1))
    if frisch_gebootet "$st_wert"; then st_ist=ja; else st_ist=nein; fi
    [ "$st_ist" = "$st_soll" ] || { st_fehler=$((st_fehler+1)); echo "FEHLER: Uptime '$st_wert' → $st_ist (soll $st_soll)"; }
  done
  # Rewind-Entscheid: hinten:uptime:haengt_s:soll — 2700 s ungepushter Commit auf einem Langläufer MUSS auslösen (Selbstheilung).
  for st_fall in "10:9000000:2700:ausloesen" "10:9000000:0:unterdruecken" "10:9000000:1799:unterdruecken" \
                 "10:9000000:1800:ausloesen" "10:120:0:ausloesen" "10:120:2700:ausloesen" "10::0:unterdruecken" \
                 "10::2700:ausloesen" "3:9000000:2700:ruhig" "5:120:0:ruhig" "6:9000000::unterdruecken"; do
    IFS=: read -r st_h st_u st_g st_soll <<< "$st_fall"; st_zahl=$((st_zahl+1))
    st_ist=$(rewind_entscheid "$st_h" "$st_u" "$st_g")
    [ "$st_ist" = "$st_soll" ] || { st_fehler=$((st_fehler+1)); echo "FEHLER: hinten=$st_h uptime='$st_u' haengt='$st_g' → $st_ist (soll $st_soll)"; }
  done
  # Alter des ältesten ungepushten Commits aus festen Zeiten (kein git): jetzt:zeiten(,):soll
  for st_fall in "3000:300,2500,2900:2700" "3000::0" "3000:abc:0" "3000:3500:0" ":300:0"; do
    IFS=: read -r st_j st_z st_soll <<< "$st_fall"; st_zahl=$((st_zahl+1))
    st_ist=$(printf '%s\n' ${st_z//,/ } | haengt_aus_zeiten "$st_j")
    [ "$st_ist" = "$st_soll" ] || { st_fehler=$((st_fehler+1)); echo "FEHLER: haengt_aus_zeiten jetzt=$st_j zeiten='$st_z' → $st_ist (soll $st_soll)"; }
  done
  if [ -n "${KEEPALIVE_UPTIME+x}" ]; then
    st_ist=$(rewind_entscheid 10 "$KEEPALIVE_UPTIME" "${KEEPALIVE_HAENGT:-0}")
    echo "Probe: hinten 10, Uptime '$KEEPALIVE_UPTIME' s, Push hängt ${KEEPALIVE_HAENGT:-0} s → Rewind-Alarm: $st_ist"
  fi
  if frisch_gebootet; then st_ist=ja; else st_ist=nein; fi
  echo "Dieser Rechner: Uptime $(cut -d' ' -f1 /proc/uptime 2>/dev/null) s → frisch gebootet: $st_ist · ältester ungepushter Commit: $(haengt_seit) s"
  echo "SELBSTTEST Rewind-Entscheid: $((st_zahl-st_fehler))/$st_zahl ok"
  exit $(( st_fehler > 0 ))
fi

# --- ffmpeg/ffprobe bereitstellen (28.08.2026) ------------------------------------------
# ZWOELF Werkzeuge dieses Repos rufen `ffmpeg` NACKT auf (reel/make_reel.sh, product_slideshow,
# enhance_clips, make_montage, freegen_video, render_image_posts, dropship/ads/*). Im Container
# gibt es kein /usr/bin/ffmpeg — der Reel-Motor meldete deshalb «FERTIG. neue Reels: 0 |
# gescannt: 1203» und sah dabei gesund aus. Dieselbe Klasse wie beim Queue-Runner: ein Lauf,
# der sein Ende erreicht, hat deswegen noch nichts getan.
# Das vollstaendige ffmpeg 7.0.2 liegt als Beigabe von imageio_ffmpeg im Python-Baum. EIN
# Symlink repariert alle zwoelf, statt zwoelf Dateien anzufassen. Der Snapshot-Rewind loescht
# /usr/local/bin — deshalb steht das HIER und nicht in einem einmaligen Befehl.
# ⚠️ 30.08.: Ein /tmp-Wipe nahm auch die PIP-PAKETE mit — imageio_ffmpeg UND Pillow waren weg,
# der Symlink zeigte ins Leere und die TikTok-Werkzeuge standen still. Beide werden deshalb
# bei Bedarf NEU INSTALLIERT, nicht nur verlinkt.
# 01.12.2026: «import PIL» reicht nicht — google_bild_ruecklese starb um 05:57 mit «cannot import name '_imaging' from 'PIL'» (das System-Paket unter
# /usr/lib/python3/dist-packages besitzt das Modul PIL, aber ohne die C-Erweiterung); erst `from PIL import Image` beweist, dass Pillow wirklich läuft.
python3 -c "from PIL import Image" 2>/dev/null || python3 -m pip install -q pillow >/dev/null 2>&1
# 27.09.2026: numpy fehlte im frischen Container — schnitt.py (Reel-Schnitt) und meisterwerk_tor.py (Qualitaetstor vor jedem Post) brauchen es.
python3 -c "import numpy" 2>/dev/null || python3 -m pip install -q numpy >/dev/null 2>&1
# ⚠️ 17.09.: Derselbe Fall eine Etage tiefer. `hauptbild_ohne_text.py` liest Text AUS Bildern
# (bildtext_pruefen -> pytesseract -> /usr/bin/tesseract). Beides fehlte, und der Waechter
# ist deshalb **1230 Mal hintereinander** mit ModuleNotFoundError gestorben, ohne dass es
# jemand sah. Das Python-Paket allein genuegt nicht — pytesseract ist nur die Huelle um das
# BINAER, das apt liefert.
python3 -c "import pytesseract" 2>/dev/null || python3 -m pip install -q pytesseract >/dev/null 2>&1
command -v tesseract >/dev/null 2>&1 || {
  apt-get install -y -qq tesseract-ocr >/dev/null 2>&1 \
    && echo "$(date -u +%H:%M) tesseract nachinstalliert"
}
# 27.11.2026: `pip` gehört hier zu Python 3.13, `python3` ist 3.11 → alle Installationen über `python3 -m pip`.
# System-ffmpeg (/usr/bin, mit drawtext) und System-ffprobe zuerst verlinken; der ffprobe-Ersatz (fester Pfad
# /usr/local/bin/ffmpeg) verdeckte sonst das echte /usr/bin/ffprobe. scipy/av für automation/reel/schnitt.py.
[ -x /usr/local/bin/ffmpeg ] || { [ -x /usr/bin/ffmpeg ] && ln -sf /usr/bin/ffmpeg /usr/local/bin/ffmpeg && echo "$(date -u +%H:%M) ffmpeg (System) verlinkt"; }
if [ -x /usr/bin/ffprobe ] && [ "$(readlink /usr/local/bin/ffprobe 2>/dev/null)" != /usr/bin/ffprobe ]; then
  ln -sf /usr/bin/ffprobe /usr/local/bin/ffprobe && echo "$(date -u +%H:%M) ffprobe (System) verlinkt"
fi
python3 -c "import scipy" 2>/dev/null || python3 -m pip install -q scipy >/dev/null 2>&1
python3 -c "import av" 2>/dev/null || python3 -m pip install -q av >/dev/null 2>&1
# 01.12.2026: librosa (Beat-Raster des Reel-Schnitts, automation/reel/schnitt.py) fehlte nach dem Container-Wechsel um den 26./27.11. — seitdem entstand KEIN
# Reel mehr («schnitt Exit 1: ModuleNotFoundError: No module named 'librosa' → nicht in die Queue», 5 Tage Stille auf TikTok/YouTube/IG-Reels, REEL-KADENZ meldete
# es nur als «Poster-Log prüfen»). Nachinstallieren wie scipy, aber im Hintergrund und unter flock (Download ~100 MB; ein zweiter Keepalive startet kein zweites pip).
python3 -c "import librosa" 2>/dev/null || ( flock -n /tmp/pip_librosa.lock python3 -m pip install -q librosa >/tmp/pip_librosa.log 2>&1 & ) 9>&-
FFMPEG_BEIGABE=$(python3 -c "import imageio_ffmpeg,sys;print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null)
if [ -z "$FFMPEG_BEIGABE" ] && ! /usr/local/bin/ffmpeg -version >/dev/null 2>&1; then   # 27.11.: nicht jede Stunde pip, wenn System-ffmpeg läuft
  python3 -m pip install -q imageio-ffmpeg >/dev/null 2>&1
  FFMPEG_BEIGABE=$(python3 -c "import imageio_ffmpeg,sys;print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null)
fi
if [ -n "$FFMPEG_BEIGABE" ] && ! /usr/local/bin/ffmpeg -version >/dev/null 2>&1; then
  ln -sf "$FFMPEG_BEIGABE" /usr/local/bin/ffmpeg
  echo "$(date -u +%H:%M) ffmpeg bereitgestellt"
fi
# ffprobe bringt die Beigabe NICHT mit; zehn Render-Skripte fragen damit ausschliesslich die
# Dauer ab. Der Ersatz liest sie aus `ffmpeg -i`. Grenzen stehen im Kopf der Datei.
if [ ! -x /usr/local/bin/ffprobe ] && [ -f "$REPO_AUTO/ffprobe_ersatz.py" ]; then
  printf '#!/bin/sh\nexec python3 %s/ffprobe_ersatz.py "$@"\n' "$REPO_AUTO" > /usr/local/bin/ffprobe
  chmod +x /usr/local/bin/ffprobe
  echo "$(date -u +%H:%M) ffprobe-Ersatz bereitgestellt"
fi
# Server: Geheimnis-Datei (root, 600) direkt in die Umgebung der Motoren laden — bisher reichte luxe-secrets-nach-tmp.sh nur
# Shopify/CJ/Judge.me als /tmp-Dateien durch; GROQ_API_KEY*/DEEPSEEK/GEMINI und die CJ-Zusatzkonten kamen nie an. Werte nie loggen.
# 13.10.2026 (Hetzner-Plan Schritt 5): Der Block stand hinter fortura_env und env_datei — die lasen die Umgebung, BEVOR die
# Datei geladen war, und schrieben auf dem Server deshalb nie /tmp/fortura_env.sh oder /tmp/dienste.env. Jetzt zuerst.
# In der Cloud fehlt die Datei → keine Wirkung.
if [ -r /etc/luxe/secrets.env ]; then
  set -a; . /etc/luxe/secrets.env; set +a
  if [ -n "${CJ2_API_KEY:-}${CJ3_API_KEY:-}" ] && [ ! -s /tmp/cj_konten.env ]; then
    ( umask 077; printf "CJ2_API_KEY='%s'\nCJ3_API_KEY='%s'\n" "${CJ2_API_KEY:-}" "${CJ3_API_KEY:-}" > /tmp/cj_konten.env )
  fi
  [ -n "${GEMINI_API_KEY:-}" ] && [ ! -s /tmp/gemini_key ] && ( umask 077; printf '%s' "$GEMINI_API_KEY" > /tmp/gemini_key )
fi
# 29.09.2026: OpenAI-Schlüssel aus der Umgebung (Betreiber hat OPENAI_API_KEY gesetzt; Variablen erreichen die Session
# erst nach einem späteren Neustart). Nur nach /tmp (600), nie ins Repo. ⚠️ api.openai.com ist in der Netzwerk-
# Richtlinie dieser Umgebung gesperrt (CONNECT 403, gemessen 29.09.) — bis zur Freigabe reine Vorbereitung.
if [ -n "${OPENAI_API_KEY:-}" ] && [ ! -s /tmp/openai_key ]; then
  ( umask 077; printf '%s' "$OPENAI_API_KEY" > /tmp/openai_key )
fi
# 27.09.2026: Fortura-Zugang aus den Umgebungsvariablen. Der Betreiber hat FORTURA_FTP_USER/_PW in den
# Claude-Einstellungen hinterlegt, aber vier Skripte (Feed, Bestand, Aufseher, Ampel) lesen nur
# /tmp/fortura_env.sh — nach jedem frischen Container meldete die Ampel «FORTURA-ZUGANG WEG», obwohl er da war.
# Werte werden nie ausgegeben; %q quotiert Sonderzeichen im Passwort.
# 08.12.2026 (Betreiber «fortuna passwort behalten»): Fortura hat nach dem Angriff ein NEUES Passwort per Mail geschickt (die Mail bleibt als
# Archiv im Postfach); die Umgebungsvariable trägt noch das ALTE. Dieser Block schrieb es früher blind in die Datei — danach scheiterten Feed,
# Bestand und Bestellungen still. Jetzt meldet sich fortura_zugang.py zuerst bei Fortura an und schreibt NUR ein angenommenes Passwort; sonst steht
# hier eine ⚠️-Zeile mit dem Weg zurück (dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md), und mit demselben Passwort gibt es nie einen zweiten
# Fehlversuch (die Synology sperrt unsere IP sonst, Code 407).
if [ -n "${FORTURA_FTP_USER:-}" ] && [ -n "${FORTURA_FTP_PW:-}" ] && [ ! -s /tmp/fortura_env.sh ]; then
  if [ -f "$REPO_AUTO/fortura_zugang.py" ]; then
    timeout 120 python3 "$REPO_AUTO/fortura_zugang.py" --aus-umgebung || true
  else
    ( umask 077; printf 'export FORTURA_FTP_USER=%q\nexport FORTURA_FTP_PW=%q\n' "$FORTURA_FTP_USER" "$FORTURA_FTP_PW" > /tmp/fortura_env.sh )
    echo "$(date -u +%H:%M) Fortura-Zugang aus Umgebungsvariablen bereitgestellt (ungeprüft)"
  fi
fi
# 28.09.2026: Leert der Hetzner-Server auftraege/offen/, hält git beim Merge das für eine VERZEICHNIS-UMBENENNUNG (offen → erledigt)
# und verschiebt neue Aufträge still nach erledigt/ (gemessen 19:15: 4 Screenshot-Aufträge; der Push brach nur zufällig am Konflikt ab).
git -C "$REPO" config merge.directoryRenames false 2>/dev/null
# 28.09.2026: Betreiber hat alle Zugänge als Umgebungsvariablen gesetzt («nutze die sachen wo ich gesetzt habe»). Viele Skripte
# lesen aber Dateien in /tmp (dienste.env, judgeme.env, cj_creds.env, secrets_env.sh), die ein FRISCHER Container nicht hat
# (26.09.: alle Kanäle still). Fehlt eine Datei, wird sie hier aus der Umgebung geschrieben (600, Werte nie ausgegeben).
# Und fehlt der CJ-Token, holt ihn getAccessToken mit CJ_EMAIL/CJ_API_KEY — sonst stehen Bestellungen und #1019-Wächter still.
env_datei() {   # env_datei <datei> VAR…   — schreibt nur, wenn die Datei fehlt und mindestens eine Variable gesetzt ist
  local f="$1"; shift; [ -s "$f" ] && return 0
  local v inhalt=""; for v in "$@"; do [ -n "${!v:-}" ] && inhalt+="$(printf 'export %s=%q' "$v" "${!v}")"$'\n'; done
  [ -n "$inhalt" ] || return 0
  ( umask 077; printf '%s' "$inhalt" > "$f" ) && echo "$(date -u +%H:%M) Zugang aus Umgebung bereitgestellt: $(basename "$f")"
}
env_datei /tmp/secrets_env.sh SHOPIFY_CLIENT_ID SHOPIFY_CLIENT_SECRET SHOPIFY_SHOP
env_datei /tmp/cj_creds.env CJ_EMAIL CJ_API_KEY
# 06.12.2026: alle Groq-Plätze (1–5, 6–20, Alias GROQ_API_KEY_3, GROQ_API_KEYS_EXTRA) — vorher nur 1–3, Schlüssel 4–5 und Zusatzkonten kamen in einem frischen Container nie in die Datei
env_datei /tmp/dienste.env GEMINI_API_KEY GROQ_API_KEY GROQ_API_KEY2 GROQ_API_KEY3 GROQ_API_KEY_3 GROQ_API_KEY4 GROQ_API_KEY5 GROQ_API_KEY{6..20} GROQ_API_KEYS_EXTRA DEEPSEEK_API_KEY PRINTFUL_STORE_ID PRINTFUL_API_KEY KIMI_API_KEY KIMI_BASE
env_datei /tmp/judgeme.env JUDGEME_PRIVATE_TOKEN JUDGEME_PUBLIC_TOKEN JUDGEME_SHOP_DOMAIN
# 14.10.2026: SHOPIFY_CLIENT_SECRET in der UMGEBUNG hatte 22 Zeichen zu viel (60 statt 38, Einfügefehler) → jeder Client-
# Credentials-Grant HTTP 400 (alt_text_backfill 6'470× «DOCTYPE»; 110 Skripte lesen die Variable). /tmp/secrets_env.sh trägt den
# gültigen Wert. Prüfung + Export stehen seit 15.10. in automation/lib/shopify_secret.sh (EIN Ort für alle Startwege — bis
# dahin heilte nur dieser Block, und autostart.sh startete cj_perpetual/cj_queue_runner/autocommit mit dem abgelehnten Wert:
# 6'832× «shTok: kein Token»). Lehnt Shopify den Umgebungswert ab, wird der Dateiwert für alles exportiert, was dieses Skript
# startet, und der Aufseher einmal ersetzt (er erbt die Umgebung). Schon laufende Prozesse mit dem abgelehnten Wert beendet
# automation/secret_umgebung_wache.py (unten, vor dem Neustart-Block). Dauerlösung: Betreiber korrigiert die Variable.
. "$REPO/automation/lib/shopify_secret.sh" && shopify_secret_heilen melden
[ -f "$REPO_AUTO/shopify_host_wache.py" ] && { timeout 60 python3 "$REPO_AUTO/shopify_host_wache.py" 2>/dev/null || echo "SHOPIFY-HOST: unklar (Wache abgebrochen)"; }   # 19.10.: SHOPIFY_SHOP an allen Startwegen/Prozessen sauber? (nur lesend; Zeile «SHOPIFY-HOST: …» in der Stundenmeldung)
# Was VORHER schon lief (autostart-Hook beim Container-Start, alter Lauf), trägt den abgelehnten Wert weiter — der Export oben
# erreicht nur Neues. Bekannte Motoren mit abgelehntem Wert beenden: cj_queue_runner startet Abschnitt 3 unten neu, cj_perpetual
# autostart.sh am Ende dieses Laufs (Marke /tmp/_secret_neustart_autostart). Gezählt werden nur node/python-Verbraucher.
[ "${SEC_GEHEILT:-0}" = 1 ] && python3 "$REPO/automation/secret_umgebung_wache.py" --heilen 2>&1 | head -8
[ -n "${ZOHO_APP_PASSWORD:-}" ] && [ ! -s /tmp/zoho_app_pw ] && ( umask 077; printf '%s' "$ZOHO_APP_PASSWORD" > /tmp/zoho_app_pw )
if [ ! -s /tmp/cj_token.json ] && [ -n "${CJ_EMAIL:-}" ] && [ -n "${CJ_API_KEY:-}" ]; then
  # 06.12.2026 (Gegenlesung SEC-8): das Passwort stand im curl-Argument (-d) und damit für die Dauer des Aufrufs in der Prozessliste (/proc/<pid>/cmdline). Jetzt geht der Body über stdin, gebaut aus der Umgebung (auch richtig JSON-quotiert).
  ( umask 077; python3 -c 'import json,os;print(json.dumps({"email":os.environ["CJ_EMAIL"],"password":os.environ["CJ_API_KEY"]}))' | curl -s --max-time 40 -X POST https://developers.cjdropshipping.com/api2.0/v1/authentication/getAccessToken \
      -H 'Content-Type: application/json' --data-binary @- \
    | python3 -c "import json,sys;d=json.load(sys.stdin);t=(d.get('data') or {}).get('accessToken');json.dump({'accessToken':t},open('/tmp/cj_token.json','w')) if t else print('CJ-Anmeldung aus Umgebung gescheitert:',d.get('message'))" ) \
    && [ -s /tmp/cj_token.json ] && echo "$(date -u +%H:%M) CJ-Token aus Umgebung geholt"
fi
# 27.09.2026 (#1019): cj_verfuegbarkeit.py + cj_order_engine.py lesen /tmp/_cjtok — im frischen Container fehlte die Datei,
# der Verfügbarkeits-Wächter lief 20:07 als «No-op», und ein bei CJ ausgelistetes Produkt wurde um 21:27 verkauft.
# Ist /tmp/cj_token.json da (Tresor/autostart), wird _cjtok daraus geschrieben.
if [ ! -s /tmp/_cjtok ] && [ -s /tmp/cj_token.json ]; then
  ( umask 077; python3 -c "import json;print(json.load(open('/tmp/cj_token.json'))['accessToken'],end='')" > /tmp/_cjtok 2>/dev/null ) || rm -f /tmp/_cjtok
fi

# ⚠️ EINE Routine fuer den Ersatz, von BEIDEN Zweigen benutzt (28.08.2026). Die sorgfaeltige
# Fassung (warten bis der Alte wirklich weg ist, danach Gegenprobe und Nachfassen) stand nur
# im Herzschlag-Zweig. Als der Versions-Zweig dazukam, hat er sie NICHT geerbt — und prompt
# stand wieder NULL Aufseher da, weil der Ersatz an der flock-Sperre des Sterbenden abprallte.
# Dieselbe Geschwister-Lehre wie bei publishVerified() und der Farbtabelle: Wer eine Logik
# baut, sucht ihre Zwillinge — oder macht daraus EINE Stelle.
sperre_frei() {  # Rueckgabe 0 = Sperre ist frei. Die Subshell gibt sie beim Ende sofort zurueck.
  ( exec 9>/tmp/fixer_keepalive.lock; flock -n 9 ) 2>/dev/null
}

# ⚠️ DIE URSACHE ALLER «AUFSEHER-Ersatz ausgestiegen»-Meldungen (28.08.2026, endlich belegt).
# `fuser -v /tmp/fixer_keepalive.lock` nannte als Halter: **PID 6013, Kommando `sleep`**.
# fixer_keepalive.sh macht `exec 9>lock` — dieser Deskriptor wird an JEDES Kind vererbt, auch
# an ein simples `sleep` in seiner Schleife. Das Abraeumen killt aber nur, was in argv
# `fixer_keepalive.sh` heisst; das `sleep` heisst `sleep`, ueberlebt und haelt die Sperre bis
# zum Ende seiner Wartezeit. Der frische Aufseher scheitert am flock und tritt ab — genau die
# Meldung, die den ganzen Tag auftauchte und die ich zweimal falsch gedeutet habe (erst
# eigenes timeout, dann fehlende Wartelogik).
# Deshalb wird der HALTER getoetet, nicht der Name: fuser -k trifft exakt die Prozesse mit
# offenem Deskriptor auf die Sperrdatei, und nichts sonst. Die taeglichen Waechter sind davon
# nicht betroffen, sie werden mit `9>&-` gestartet (Deskriptor geschlossen).
sperre_freiraeumen() {
  if command -v fuser >/dev/null 2>&1; then
    fuser -k /tmp/fixer_keepalive.lock >/dev/null 2>&1
    sleep 1
  fi
}

aufseher_ersetzen() {
  ps -eo pid,args --no-headers \
    | awk '$2=="bash" && $3 ~ /fixer_keepalive\.sh$/ {print $1}' | xargs -r kill 2>/dev/null
  for _ in $(seq 15); do [ "$(zaehle_aufseher)" -eq 0 ] && break; sleep 1; done
  if [ "$(zaehle_aufseher)" -gt 0 ]; then
    ps -eo pid,args --no-headers \
      | awk '$2=="bash" && $3 ~ /fixer_keepalive\.sh$/ {print $1}' | xargs -r kill -9 2>/dev/null
    sleep 2
  fi
  # ⚠️ Der Leader ist weg, die SPERRE aber noch belegt (28.08.2026). fixer_keepalive.sh
  # macht `exec 9>…; flock -n 9`, und ein solcher Deskriptor wird an JEDES Kind vererbt —
  # solange eine Arbeits-Subshell des sterbenden Aufsehers lebt, haelt sie die Sperre.
  # Die Zaehlung sieht 0 (sie zaehlt Session-Leader, richtig so), der neue Aufseher startet,
  # scheitert am flock und beendet sich mit «Supervisor laeuft bereits» — im Log genau so
  # belegt. Das kostete jedes Mal einen «ausgestiegen»-Versuch. Gewartet wird deshalb auf
  # die SPERRE, nicht auf die Prozessliste: auf das, was der Start tatsaechlich braucht.
  sperre_frei || sperre_freiraeumen
  for _ in $(seq 20); do sperre_frei && break; sleep 1; done
  date +%s > /tmp/_fixer_herzschlag
  starte fixer_keepalive bash automation/fixer_keepalive.sh
  for versuch in 1 2 3; do
    sleep $((versuch * 5))
    [ "$(zaehle_aufseher)" -gt 0 ] && return 0
    echo "⚠️ AUFSEHER-Ersatz ausgestiegen — Versuch $versuch"
    starte fixer_keepalive bash automation/fixer_keepalive.sh
  done
  [ "$(zaehle_aufseher)" -eq 0 ] && echo "⛔ AUFSEHER laesst sich nicht starten (Sperre? /tmp/fixer_keepalive.log lesen)"
}

starte() {  # starte <logname> <befehl…>
  # ⚠️ ANHÄNGEN, nicht überschreiben. Mit `>` löschte jeder Neustart die Begründung des
  # vorigen Todes — der Aufseher stand am 20.08. mehrfach still, und das Log war jedes Mal
  # leer, weil der Start es gerade geleert hatte. Ein Wächter, dessen Log der Neustart
  # zerstört, kann seinen eigenen Ausfall nicht erklären.
  local log="/tmp/$1.log"; shift
  echo "=== $(date -u +%F\ %H:%M:%S) Start durch engine_keepalive ===" >>"$log"
  setsid "$@" >>"$log" 2>&1 </dev/null &
  sleep 3          # gestaffelt: alle gleichzeitig reissen Shopify-OAuth + CJ-Token-Limit
}

# ── 0. /tmp-HYGIENE + Server-Grundausstattung (06.10.2026, Betreiber «hetzner verbessern und für die automation»).
#    GEMESSEN 06.10. 21:50 (Auftrag server-zustand): auf dem Hetzner-Server ist /tmp ein tmpfs von 1,9 GB und war zu 97 % voll
#    (Exporte *.jsonl à 20–100 MB, Logs) → «No space left on device» in fixer_keepalive/farbe_metafeld, fehlende /tmp/export.jsonl
#    für 6 Wächter, und weil tmpfs im RAM liegt: 1,9 GB «shared», nur 1 GB frei, kein Swap. Ab 85 %: grosse Dateien (> 20 MB,
#    älter als 4 h, ausser der Kosten-Kette kost*) löschen, Logs > 20 MB auf die letzten 2 MB kürzen (gleicher Inode — laufende
#    Schreiber hängen weiter an). Gilt auf jeder Maschine; im Cloud-Container ist /tmp keine RAM-Platte, dort greift es selten.
TMPV=$(df --output=pcent /tmp 2>/dev/null | tail -1 | tr -dc 0-9)
if [ "${TMPV:-0}" -ge 85 ]; then
  find /tmp -maxdepth 1 -type f -size +20M -mmin +240 ! -name 'kost*' \
       \( -name '*.jsonl' -o -name '*.mp4' -o -name '*.teil' -o -name '*.wav' -o -name '*.png' -o -name '*.jpg' -o -name '*.csv' -o -name '*.zip' -o -name '*.json' \) \
       -delete 2>/dev/null
  for f in /tmp/*.log; do
    [ -f "$f" ] && [ "$(stat -c %s "$f" 2>/dev/null || echo 0)" -gt 20000000 ] && { tail -c 2000000 "$f" > "$f.kurz" && cat "$f.kurz" > "$f"; rm -f "$f.kurz"; }
  done
  echo "TMP-HYGIENE: /tmp ${TMPV}% → $(df --output=pcent /tmp | tail -1 | tr -d ' ')"
fi
# 22.10.2026: CLAUDE-SCRATCH — die Sitzungs-Arbeitsordner unter /tmp/claude-0 (Spähtrupp-Exporte, Kontaktbögen, Workflow-Auszüge) wuchsen auf 8,3 GB und trieben die
#    Cloud-Platte auf 96 % (Inventur 22.10., BET-5); die TMP-Hygiene oben sieht sie nicht (nur Dateien direkt in /tmp). Regel + Selbsttest (8 Fälle, 3 Mutanten) in
#    automation/claude_scratch_raeumen.sh: erst ab CLAUDE_SCRATCH_AB % (Standard 85); Symlinks und leere Ordner bleiben, ein Ordner bleibt, wenn IRGENDEIN Eintrag
#    (auch ein Unterordner) in 3 Tagen geändert wurde (die erste Fassung mit `-type f` löschte frische leere Ordner und Ordner mit nur Unterordnern).
if [ -f "$REPO/automation/claude_scratch_raeumen.sh" ]; then
  timeout 60 bash "$REPO/automation/claude_scratch_raeumen.sh" 2>/dev/null || echo "CLAUDE-SCRATCH: unklar (claude_scratch_raeumen.sh fehlgeschlagen oder > 60 s)"
fi
# 19.10.2026: PLATTE — Zeile «PLATTE: frei X GB · .git …» in jeder Meldung; packt lose Git-Objekte (> 1 GiB oder > 20'000), sonst wuchs .git
#    auf 13 GB bei 2,0 GB frei (gc.auto=0, nie ein repack). Entscheidet nach dem ZUSTAND, nicht nach touch (automation/platte_wartung.sh).
timeout 120 bash "$REPO/automation/platte_wartung.sh" 2>/dev/null || echo "PLATTE: unklar (platte_wartung.sh fehlgeschlagen oder > 120 s)"
# 08.12.2026: TOKEN-MUSTER — hielten die Committer (autocommit.sh, git_sichern.sh) in den letzten 24 h Dateien zurück, weil sie ein Token-Muster tragen
#    (GitHub Push Protection würde den ganzen Push blocken, Anlass 08.12. 01:25 UTC), steht das hier als ⚠️: Muster entfernen oder in zwei Literale teilen.
#    Tor: automation/lib/git_aufloesen.sh (token_staged_entfernen), Test mit Mutationsprobe: automation/test_token_muster_gate.sh.
TMG=/tmp/token_muster_gesperrt.log
if [ -s "$TMG" ] && [ $(( $(date +%s) - $(stat -c %Y "$TMG" 2>/dev/null || echo 0) )) -lt 86400 ]; then
  echo "⚠️ TOKEN-MUSTER: Committer hielt Dateien zurück (Push Protection): $(tail -1 "$TMG" | cut -c1-220)"
fi
#    (Die Server-Geheimnisdatei /etc/luxe/secrets.env wird seit 13.10.2026 ganz oben geladen, vor den /tmp-Zugangsdateien.)
#    Text-KI vorhanden? (für Grind/Such-Runner, Abschnitte 2/3) — früh berechnet, damit es auch im Vorrang-Fenster gilt.
# 06.12.2026 (Gegenlesung SEC-5): EINE Zählung für beide Stellen (automation/lib/ki_da.sh: jeder Groq-Platz, GROQ_API_KEYS_EXTRA, KIMI, DEEPSEEK, GEMINI, /tmp/gemini_key) — vorher zählte der Aufseher nur Plätze 1–3,
# die Importer jeden Platz; fehlten 1–3, schaltete er den Grind ab, obwohl Text-KI da war. Fehlt die Bibliothek, gilt die alte Zählung (nie versehentlich «keine KI» → Grind aus).
if ! . "$REPO/automation/lib/ki_da.sh" 2>/dev/null; then
  ki_da() { local v; for v in "${GROQ_API_KEY:-}" "${GROQ_API_KEY2:-}" "${GROQ_API_KEY3:-}" "${DEEPSEEK_API_KEY:-}" "${GEMINI_API_KEY:-}"; do [ -n "$v" ] && return 0; done; [ -s /tmp/gemini_key ]; }
fi
KI_DA=0; ki_da && KI_DA=1
#    Server ohne numpy/PIL (gemessen: reel_engine_runner «No module named 'numpy'», textbild_fix «No module named 'PIL'»):
#    einmal täglich apt-Pakete nachziehen, nur auf dem Server (root), im Hintergrund, mit Zeitlimit.
case "$(hostname)" in ubuntu-4gb-*)
  if ! python3 -c 'import numpy, PIL' 2>/dev/null && [ "$(id -u)" = 0 ] && [ ! -f /tmp/py_module_$(date -u +%F).stamp ]; then
    touch /tmp/py_module_$(date -u +%F).stamp
    ( DEBIAN_FRONTEND=noninteractive timeout 900 apt-get install -y -qq python3-numpy python3-pil >> /tmp/py_module.log 2>&1 & )
    echo "SERVER: python3-numpy/python3-pil werden nachinstalliert (Log /tmp/py_module.log)"
  fi ;;
esac

# ── 1. Der Aufseher zuerst. Er startet ALLE täglichen Qualitäts-Wächter; steht er still,
#       stehen sie alle still, und keine andere Routine merkt es (Lehre 0c).
#
# ⚠️ OHNE_AUFSEHER=1 überspringt diesen ganzen Abschnitt (29.08.2026). Der Aufseher ruft
# dieses Skript inzwischen SELBST auf, damit die Motoren nicht mehr von der Stundenroutine
# abhängen. Ohne diesen Schalter könnte er sich dabei selbst töten: Der Block unten beendet
# einen Aufseher mit kaltem Herzschlag — und ein Aufseher, der gerade in diesem Aufruf steckt,
# schreibt in genau diesem Moment keinen Herzschlag. Er würde sich also selbst erschlagen.
# Die SCHICHTUNG ist damit sauber: Die Stundenroutine hält den Aufseher, der Aufseher hält
# die Motoren. Jede Schicht wird von der darüber bewacht, und die oberste liegt ausserhalb
# des Containers — dort, wo kein Rewind sie erreicht.
if [ "${OHNE_AUFSEHER:-}" = "1" ]; then
  A=1
else
A=$(zaehle_aufseher)
if [ "$A" -eq 0 ]; then
  echo "AUFSEHER neu gestartet"
  # ⚠️ AUCH HIER auf die SPERRE warten, nicht nur beim Ersetzen (28.08.2026). «Kein Aufseher
  # in der Prozessliste» heisst nicht «die Sperre ist frei»: `fixer_keepalive.sh` macht
  # `exec 9>…; flock -n 9`, und dieser Deskriptor wird an jedes Kind vererbt. Solange eine
  # Arbeits-Subshell des eben gestorbenen Aufsehers lebt, haelt sie die Sperre weiter — der
  # frische Aufseher scheitert daran und tritt ab. Genau so passiert um 17:08 nach dem
  # Abraeumen: «aelterer Supervisor laeuft weiterhin (PID 2274 tritt ab)», Ergebnis 0
  # Aufseher. Derselbe Fehler stand eine Verzweigung weiter schon in aufseher_ersetzen.
  sperre_frei || sperre_freiraeumen
  for _ in $(seq 20); do sperre_frei && break; sleep 1; done
  # ⚠️ Uhr mitgeben: der frische Aufseher schreibt seinen ersten Herzschlag erst am Ende
  # der ersten Runde. Bliebe die alte, kalte Zeit stehen, wuerde ihn der naechste Lauf
  # als «haengend» toeten, bevor er je einen schreiben konnte.
  date +%s > /tmp/_fixer_herzschlag
  starte fixer_keepalive bash automation/fixer_keepalive.sh
  # Und nachsehen, ob er wirklich steht — ein Start ist keine Quittung.
  for versuch in 1 2 3; do
    sleep $((versuch * 5))
    [ "$(zaehle_aufseher)" -gt 0 ] && break
    echo "⚠️ AUFSEHER-Start ausgestiegen — Versuch $versuch"
    for _ in $(seq 10); do sperre_frei && break; sleep 1; done
    starte fixer_keepalive bash automation/fixer_keepalive.sh
  done
elif [ "$A" -gt 1 ]; then
  # ⚠️ 21.08.2026: Der Aufseher hat eine EIGENE Wache gegen Doppelstarts (flock plus
  # Laufzeit-Vergleich) — sie hat trotzdem zwei Instanzen 12 Minuten nebeneinander laufen
  # lassen, eine davon in do_wait auf ein Kind festgehängt. Ein Prozess, der irgendwo
  # wartet, erreicht seine eigene Wache nicht mehr; sie kann sich also grundsätzlich nicht
  # auf sich selbst verlassen. Zwei Aufseher bedeuten doppelte Wächter-Starts und doppelte
  # Shopify-Last. Hier wird von AUSSEN aufgeräumt — der älteste bleibt.
  echo "AUFSEHER: $A Instanzen → $((A-1)) beendet (aelteste bleibt)"
  aufseher_pids | head -n -1 | awk '{print $2}' | xargs -r kill 2>/dev/null
  # ⚠️ Der Ueberlebende ist der AELTESTE — und genau der kann der haengende sein. Die
  # gerade beendete juengere Instanz hat womoeglich eben erst den Herzschlag geschrieben;
  # ohne diesen Reset saehe ein toter Aufseher zehn Minuten lang gesund aus. Die Uhr
  # startet deshalb hier neu.
  date +%s > /tmp/_fixer_herzschlag
else
  # ⚠️ «Er laeuft» ist nicht «er arbeitet». Der Aufseher schreibt in jeder Runde (alle 120 s)
  # /tmp/_fixer_herzschlag. Ist der aelter als 10 Minuten, haengt er — am 23.08.2026 stand er
  # so 72 Minuten still, waehrend beide Stunden-Routinen brav «AUFSEHER laeuft» meldeten und
  # kein einziger Qualitaets-Waechter mehr lief. Fehlt die Datei ganz, ist es eine alte
  # Fassung ohne Herzschlag — dann NICHT toeten, sonst killt dieses Skript einen gesunden
  # Aufseher bei jedem Lauf.
  HB=/tmp/_fixer_herzschlag
  if [ -f "$HB" ] && [ $(( $(date +%s) - $(cat "$HB" 2>/dev/null || echo 0) )) -gt 600 ]; then
    echo "AUFSEHER haengt (Herzschlag kalt) → neu gestartet"
    aufseher_ersetzen
  elif [ "$SEC_KORRIGIERT" = 1 ]; then
    # 14.10.2026: Shopify-Secret der Umgebung ungültig, Dateiwert exportiert (Block oben) — der laufende Aufseher und alle
    # seine Kinder tragen noch den alten Wert. Einmal ersetzen, damit sie den gültigen erben.
    echo "AUFSEHER erbt ungültiges Shopify-Secret → Neustart mit gültigem Wert"
    aufseher_ersetzen
  elif [ "$(md5sum "$REPO_AUTO/fixer_keepalive.sh" 2>/dev/null | cut -d' ' -f1)" != "$(cat /tmp/_fixer_version 2>/dev/null)" ]; then
    # ⚠️ Ein laufender bash-Prozess parst seinen Schleifenrumpf EINMAL. Wer einen neuen
    # Waechter in fixer_keepalive.sh eintraegt, hat ihn erst nach dessen Neustart wirklich
    # registriert — am 28.08. standen `bilddubletten` und `wahlversprechen` stundenlang im
    # Skript und liefen nie. Der Aufseher legt beim Start die Pruefsumme seines eigenen
    # Skripts nach /tmp/_fixer_version; weicht sie ab, laeuft eine alte Fassung.
    # ⚠️ Eine FEHLENDE Datei zaehlt als Abweichung: Ein Aufseher, der vor dem Einbau
    # gestartet wurde, schreibt sie nie — mit `[ -f … ]` waere die Bedingung genau in dem
    # Fall falsch gewesen, fuer den sie gebaut ist.
    # ⚠️ KEIN Zeitstempel-Vergleich: `git reset --hard` beim Snapshot-Vorspulen erneuert die
    # mtime jeder Datei, ohne dass sich der Inhalt aendert — das gaebe bei jedem Rueckfall
    # einen Fehlalarm. Ein Zeitstempel ist eine Quittung, kein Nachweis.
    echo "AUFSEHER laeuft mit alter Fassung → Neustart"
    aufseher_ersetzen
  else
    echo "AUFSEHER laeuft"
  fi
fi
fi

# ── 2. CJ-Grind — aber NICHT im Vorrang-Fenster.
#
# CJs Punktebudget ist EIN Topf für alle Prozesse und reicht nicht für beide Aufgaben.
# Am 20.08.2026 war es um 20:24 erschöpft: vollständig aufgebraucht dafür, Produkt
# Nr. 41'150 anzulegen — während für 41'133 bestehende Produkte der EINKAUFSPREIS fehlte
# und damit unbekannt war, ob sie überhaupt Gewinn bringen (Stichprobe: CHF 15.90
# Verkaufspreis gegen CHF 17.70 Kosten). Bei rund zehn Bestellungen insgesamt bringt das
# 41'150-ste Produkt nachweislich nichts; die Kostenwahrheit entscheidet über jede Marge.
# Deshalb bekommt der Kosten-Backfill die erste Stunde nach dem Punkte-Reset (~16:00 UTC)
# allein — das kostet den Grind 1,5 von 24 Stunden.
VORRANG=0; VORRANG_ZEIT=0
# 06.10.2026: Fenster DIREKT nach dem Punkte-Reset (gemessen 00:00 UTC, nicht 16:00) — eine Stelle für alle Skripte.
source "${REPO_AUTO:-$(dirname "$0")}/cj_vorrang_fenster.sh"
if cj_vorrang_zeit; then VORRANG=1; VORRANG_ZEIT=1; fi
# 03.09.2026: Vorrang auch auf Zuruf — dropship/_GRIND_PAUSE_BIS trägt eine UTC-Epoche; bis dahin ruht der
# Grind, damit ein Prüflauf (z. B. CH-Versendbarkeit, Klasse #1016) den geteilten CJ-Eimer bekommt.
# Vier Runner halten den Eimer sonst dauerhaft bei ~0 (gemessen: remaining 11 → 1 → 16900500 in 20 s).
PB="${REPO_AUTO%/automation}/dropship/_GRIND_PAUSE_BIS"
if [ -f "$PB" ] && [ "$(cat "$PB" 2>/dev/null | tr -dc 0-9)" -gt "$(date -u +%s)" ] 2>/dev/null; then
  VORRANG=1; echo "GRIND-PAUSE auf Zuruf bis $(date -u -d @"$(cat "$PB" | tr -dc 0-9)" +'%d.%m.%Y %H:%M') UTC ($PB)"
fi

# ⚠️ 23.09.2026 (Audit): Die Grind-Pause (Zuruf bis 13.03.2027) setzte VORRANG=1 — und damit liefen die
# beiden «touch -d …»-Zeilen unten bei JEDEM Tick: das 24-h-Tor des Bewertungs-Imports stand dauernd offen,
# er startete 47× am 22.09. und verbrauchte die CJ-Punkte (Varianten-Wache: 324× «Insufficient API points»).
# Jetzt: Grind-Runner ruhen bei beidem, die Kühlungen laufen nur im ECHTEN Zeitfenster (VORRANG_ZEIT).
if [ "$VORRANG" = "1" ]; then
  [ "$VORRANG_ZEIT" = "1" ] && echo "VORRANG-FENSTER ($CJ_FENSTER_TEXT): CJ-Punkte gehoeren Kosten-Backfill + Videos + Bewertungen"
  # Der Aufseher überspringt einen Lauf, dessen Log seit weniger als einer Stunde auf PAUSE
  # steht. Hat der Backfill kurz vor 16:00 wegen leerer Punkte pausiert, verlöre er dadurch
  # das halbe Vorrang-Fenster — also die Kühlung hier gezielt ablaufen lassen.
  [ "$VORRANG_ZEIT" = "1" ] && [ -f /tmp/cj_kosten_backfill.log ] && touch -d '2 hours ago' /tmp/cj_kosten_backfill.log
  # ⚠️ 28.08.2026: Der Bewertungs-Import teilt sich das Fenster. Begründung nach der Regel
  # «erst fragen, WEM eine neue CJ-Engine das Budget wegnimmt» — es ist der Grind, und der
  # steht messbar auf dem Plateau: Die Runner melden seit Tagen «total 0» und
  # «skip(dup-titel)», die Rotation ist ausgeschöpft. Dagegen hat von 31 Produkten mit
  # echten Besuchern genau EINES eine Bewertung. Punkte für das 46'749-ste Produkt bringen
  # nachweislich nichts; Punkte für Sozialbeweis auf Seiten mit Verkehr können etwas bringen.
  # ⚠️ Der pid-Nachschlag kostet 10 Punkte, der Kommentar-Abruf NICHTS — jede einmal
  # aufgelöste pid steht dauerhaft im Cache. Das Fenster zahlt sich also über die Zeit aus.
  [ "$VORRANG_ZEIT" = "1" ] && [ -f /tmp/cj_reviews_import.log ] && [ ! -f /tmp/_cj_reviews_vorrang_$(date -u +%F) ] \
    && touch /tmp/_cj_reviews_vorrang_$(date -u +%F) && touch -d '25 hours ago' /tmp/cj_reviews_import.log
  ps -eo pid,args --no-headers | grep "[c]j_runner_template" | awk '{print $1}' | xargs -r kill 2>/dev/null
else

# Prüfmuster ist der argv2-Name OHNE .sh (siehe Kopf).
# ⚠️ 30.08.2026 — /tmp WURDE VOLLSTAENDIG GELEERT, und dieser Wächter sah nur zu.
# Er meldete viermal «FEHLT (/tmp gewiped?)» und STAND: 0 CJ-Runner — stundenlang, bei
# jedem Lauf. Die Wrapper liegen aber im REPO (automation/cj_runner2..5.sh und
# cj_runner_template.sh); nur die /tmp-Kopien fehlten. Ein Selbstheiler, der eine
# behebbare Lücke bloss BENENNT, ist ein Melder — dieselbe Familie wie der Reparatur-
# mechanismus, der auf der Platte liegt, die zurückgedreht wird (27.08.).
# Die Geheimnisse kann er nicht ersetzen, die Skripte schon. Also tut er es jetzt.
for Q in cj_runner_template cj_runner2 cj_runner3 cj_runner4 cj_runner5; do
  if [ ! -f "/tmp/$Q.sh" ] && [ -f "$REPO_AUTO/$Q.sh" ]; then
    cp "$REPO_AUTO/$Q.sh" "/tmp/$Q.sh" && echo "$Q.sh aus dem Repo nach /tmp geholt"
  fi
done

# ⚠️ 04.09.2026 — GRIND-DROSSEL. Der Grind legt rund 2'000 Produkte und damit ~1 GB
# Bilder pro Tag an; der Shopify-Dateispeicher ist seit dem 01.09. voll und laesst KEINEN
# Upload in die Dateien-Bibliothek mehr durch (TikTok-Queue, Befehlskanal, Kundinnenfotos).
# Die eigene Aktenlage sagt seit dem 29.08.: mehr Produkte bringen keinen Suchverkehr.
# dropship/_GRIND_RUNNER_ZAHL bestimmt, wie viele Runner laufen (1..4). Zurueckdrehen:
# Zahl auf 4 setzen — sonst aendert sich nichts an der Mechanik.
GRZ=$(cat "${REPO_AUTO%/automation}/dropship/_GRIND_RUNNER_ZAHL" 2>/dev/null | tr -dc '0-9')
case "$GRZ" in ''|*[!0-9]*) GRZ=4;; esac
[ "$GRZ" -gt 4 ] && GRZ=4
# 06.10.2026: ohne Text-KI-Schlüssel kein Grind auf DIESEM Rechner (Server: 3'903× skip(gemini), 0 angelegt, ~39'000 CJ-Punkte/Tag
# verbrannt). Der Grind bleibt dort, wo Groq/Gemini/DeepSeek da sind (Cloud-Container); der Importer prüft es zusätzlich selbst.
KI_DA=0; ki_da && KI_DA=1      # (Funktion oben, automation/lib/ki_da.sh)
if [ "$KI_DA" = 0 ] && [ "$GRZ" -gt 0 ]; then echo "GRIND AUS auf $(hostname): keine Text-KI-Schlüssel (sonst skip(gemini) nach bezahlter CJ-Abfrage)"; GRZ=0; fi
RUNNERS=""; i=2; while [ "$i" -lt $((2+GRZ)) ]; do RUNNERS="$RUNNERS cj_runner$i"; i=$((i+1)); done
# ueberzaehlige Runner beenden, wenn die Zahl gesenkt wurde
for R in cj_runner2 cj_runner3 cj_runner4 cj_runner5; do
  case " $RUNNERS " in *" $R "*) ;; *)
    if [ "$(zaehle "$R")" -gt 0 ]; then
      echo "$R gestoppt (Grind-Drossel: $GRZ Runner)"
      ps -eo pid,args --no-headers | awk -v s="$R" 'index($0,s)' | awk '{print $1}' | xargs -r kill 2>/dev/null
    fi ;;
  esac
done
for R in $RUNNERS; do
  [ -f "/tmp/$R.sh" ] || { echo "$R FEHLT (auch im Repo nicht)"; continue; }
  n=$(zaehle "$R")
  if [ "$n" -eq 0 ]; then
    echo "$R neu gestartet"
    starte "$R" bash "/tmp/$R.sh"
  elif [ "$n" -gt 1 ]; then
    # Doppelte abräumen: die JÜNGSTEN beenden, den ältesten behalten (er hat den
    # gewachsenen Tiefen-Zeiger im Speicher und laeuft gerade in einer Kategorie).
    echo "$R: $n Instanzen → $((n-1)) beendet"
    ps -eo pid,etimes,args --no-headers | awk -v s="$R" 'index($0,s) && $3=="bash"' \
      | sort -k2 -n | head -n -1 | awk '{print $1}' | xargs -r kill 2>/dev/null
  fi
done
fi

# ── 3. Übrige /tmp-Dauerläufer. Hier ist der Dateiname AUCH der Prozessname (kein exec).
# 24.11.2026: kosten_neu_runner = Einkaufspreise aller CJ-Produkte mit Versandgewicht neu + Preise heben (endet mit FERTIG,
#   Notbremse dropship/_kosten_neu_aus.txt; ein Neustart nach FERTIG endet sofort wieder).
for S in cj_queue_runner autocommit reel_engine_runner social_autopilot \
         fortura_img_runner website_hygiene_runner kosten_neu_runner; do
  # 06.10.2026: Such-Runner importiert wie der Grind → ohne Text-KI nicht starten, laufenden beenden (siehe KI_DA oben).
  if [ "$S" = cj_queue_runner ] && [ "${KI_DA:-1}" = 0 ]; then
    ps -eo pid,args --no-headers | awk '/cj_queue_runner\.sh/ && !/awk/ {print $1}' | xargs -r kill 2>/dev/null; continue
  fi
  # ⚠️ Die Repo-Fassung hat Vorrang. autocommit.sh lag bis zum 23.08. NUR unter /tmp —
  # dieselbe Klasse, die dieses Projekt schon zweimal verloren hat. Wer eine Engine ins
  # Repo holt, muss auch die Startliste umhaengen, sonst laeuft weiter die /tmp-Kopie.
  QUELL="/tmp/$S.sh"
  [ -f "$REPO_AUTO/$S.sh" ] && QUELL="$REPO_AUTO/$S.sh"
  # ⚠️ 17.09.2026: Hier stand nur `|| continue` — schweigend. Genau so ist
  # `fortura_img_runner` monatelang durchgerutscht: er stand in der Liste oben und in
  # CLAUDE.md als laufender Motor, die Datei gab es aber weder im Repo noch in /tmp
  # (Bild-Nachschub bei 4'403 von ~7'558 stehengeblieben). Ein Starter, der Fehlendes
  # uebergeht, meldet dauerhaft «alles laeuft». Fehlt etwas, faellt jetzt sein NAME.
  if [ ! -f "$QUELL" ]; then
    echo "⚠️ ENGINE FEHLT: $S — weder $REPO_AUTO/$S.sh noch /tmp/$S.sh. Sie laeuft NICHT."
    continue
  fi
  # Solange der Betreiber-Stopp steht, wird der Social-Autopilot gar nicht erst gestartet:
  # post_guard blockte ohnehin jeden Post, und der stuendliche «neu gestartet»-Eintrag
  # uebertoente als Dauerrauschen echte Befunde (31.08.).
  # 03.09.2026 ergaenzt: auch der REEL-Motor ruht waehrend des Stopps. Er postet zwar
  # nicht selbst, aber er baut Material fuer einen Kanal, der stillsteht — und seine
  # stuendliche «neu gestartet»-Zeile war genau das Dauerrauschen, das echte Befunde
  # uebertoent (Lehre 29.08.: eine Zeile, die sich in jedem Durchgang wiederholt, ist
  # eine Meldung).
  case "$S" in
    social_autopilot|reel_engine_runner)
      [ -f "${REPO_AUTO%/automation}/dropship/_SOCIAL_STOPP" ] && continue ;;
  esac
  n=$(zaehle "$S.sh")
  if [ "$n" -eq 0 ]; then
    # ⚠️ VERWAISTE SPERRE LOESEN (29.08.2026). Diese Runner sichern sich mit `exec 9>lock` +
    # flock. Der Deskriptor wird an JEDES Kind vererbt, auch an `sleep`. Stirbt die Schleife,
    # haelt der verwaiste sleep die Sperre weiter — gemessen: /tmp/social_autopilot.lock von
    # `sleep 900` (PID 2193), /tmp/website_hygiene.lock von `sleep 7200` (PID 3069). Folge:
    # Der Prozess ist TOT, jeder Neustart beendet sich aber mit «laeuft bereits», und der
    # Motor steht bis zu zwei Stunden still, waehrend jede Statuszeile Vollzug meldet.
    # Die Skripte selbst geben den Deskriptor jetzt mit `9>&-` ab — aber ein Skript, das sich
    # selbst blockiert hat, kann sich nicht selbst befreien. Deshalb ZUSAETZLICH von aussen,
    # genau wie beim Aufseher: Selbstpruefung ist die erste Verteidigung, nie die einzige.
    # Geloest wird NUR, wenn kein Prozess des Runners laeuft ($n -eq 0) — sonst wuerde hier
    # ein gesunder Motor abgeschossen.
    for LOCKDATEI in "/tmp/$S.lock" "/tmp/${S%_runner}.lock"; do
      if [ -e "$LOCKDATEI" ] && command -v fuser >/dev/null 2>&1 \
         && fuser "$LOCKDATEI" >/dev/null 2>&1; then
        fuser -k "$LOCKDATEI" >/dev/null 2>&1
        echo "$S: verwaiste Sperre $LOCKDATEI geloest"
        sleep 1
      fi
    done
    echo "$S neu gestartet"
    starte "$S" bash "$QUELL"
  elif [ "$n" -gt 1 ]; then
    echo "$S: $n Instanzen → $((n-1)) beendet"
    ps -eo pid,etimes,args --no-headers | awk -v s="$S.sh" 'index($0,s) && $3=="bash"' \
      | sort -k2 -n | head -n -1 | awk '{print $1}' | xargs -r kill 2>/dev/null
  fi
done

# ── 3b. Python-Reiniger des Aufsehers nach /tmp spiegeln, Repo-Fassung gewinnt.
# Der Snapshot-Rewind stellt ALTE /tmp-Kopien wieder her (26.08.: textbild_fix.py vom
# 10.08. lief wieder ohne Gepr-Quittung und lud dieselben 500 Bildsaetze endlos neu).
# Der Aufseher startet /tmp/$p.py — also muss die Repo-Fassung dorthin, bei jedem Lauf.
for P in "$REPO_AUTO"/*.py; do
  Z="/tmp/$(basename "$P")"
  cmp -s "$P" "$Z" 2>/dev/null || cp "$P" "$Z" 2>/dev/null
done

# ── 3c. Kategorie-Nachlauf (23.09.2026, Task #101): 46'215 aktive Produkte ohne Taxonomie-Kategorie —
# der Shop-Kanal zeigt sie nicht («nicht auffindbar» 33'863). Der taegliche Aufseher-Lauf (CAP 3000) braeuchte
# zwei Wochen; ein Nachlauf mit CAP 45000 stirbt beim stuendlichen Container-Neustart. Also startet ihn JEDER
# Keepalive neu, solange der letzte Stand noch Offene zeigt (>300) — das Skript selbst sperrt Doppellaeufe
# (/tmp/kategorie_wache.lock) und liest die Wahrheit (category leer) vor jedem Schreiben.
K_REPO=$(dirname "$REPO_AUTO")
if [ -f "$K_REPO/dropship/_kategorie_stand.json" ] && [ -f "$REPO_AUTO/kategorie_wache.py" ]; then
  K_OFFEN=$(python3 -c 'import json;d=json.load(open("'"$K_REPO"'/dropship/_kategorie_stand.json"));print(int(d.get("ohne_kategorie_nachher",0)))' 2>/dev/null || echo 0)
  if [ "${K_OFFEN:-0}" -gt 300 ] && ! ps -eo args | grep -q '^python3 automation/kategorie_wache\.py'; then
    echo "KATEGORIE-NACHLAUF: $K_OFFEN offen → Start (3 Arbeiter, CAP 45000)"
    ( cd "$K_REPO" && starte kategorie_wache env SCHARF=1 CAP=45000 WORKER=3 python3 automation/kategorie_wache.py )
  fi
fi

# ⚠️ 29.09.2026: Tor wertet nur den LETZTEN Lauf (ab «START »). Mit `tail -n 3` stand das FERTIG vom 28.09. über dem
# toten Lauf von 04:09 → 16 h kein Nachlauf, 63 Verlustartikel blieben kaufbar.
# ── 3d. Preis-Verlustschutz-Nachlauf (24.09.2026, Betreiber «nie verlust»): 22'609 Produkte unter dem 25-%-Boden.
# Im Aufseher steht der Lauf am ENDE der Tagesliste (≈48 Wächter × 5 s + massen_slot) — nach jedem stündlichen
# Container-Neustart blieben ihm nur 10–15 Minuten (gemessen: 500–900 Produkte je Stunde statt ~6'000). Darum startet
# JEDER Keepalive ihn sofort, bis sein Log FERTIG zeigt. Dieselbe Sperre wie im Aufseher (fd 9 auf
# /tmp/lock_preis_verlustschutz.lock) → nie doppelt; das Skript setzt über sein Ledger fort und liest live vor jedem Schreiben.
if [ -f /tmp/kost28.jsonl ] && [ -f "$REPO_AUTO/preis_verlustschutz.py" ] \
   && ! { if grep -q '^START ' /tmp/preis_verlustschutz.log 2>/dev/null; then awk '/^START /{b=""} {b=b $0 "\n"} END{printf "%s", b}' /tmp/preis_verlustschutz.log; else cat /tmp/preis_verlustschutz.log 2>/dev/null; fi; } | tail -n 3 | grep -q '^FERTIG' \
   && ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2 == "automation/preis_verlustschutz.py" {n++} END {exit(n?0:1)}'; then
  echo "PREIS-NACHLAUF: nicht FERTIG → Start"
  ( cd "$K_REPO" && starte preis_verlustschutz bash -c "exec 9>/tmp/lock_preis_verlustschutz.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Keepalive)\"; SCHARF=1 EXPORT=/tmp/kost28.jsonl exec python3 automation/preis_verlustschutz.py" )
fi

# ── 3e. Firecrawl-Preisvergleich (24.11.2026, Betreiber «fireclaw nutzen oder ich kündige»): einmal je Tag die Startseiten-Pools
# gegen den Schweizer Markt prüfen (nur Produkte, die 14 Tage nicht geprüft wurden → neue Pool-Ware). Schreibt nichts in den Shop,
# nur dropship/_preisvergleich.tsv + dropship/PREISVERGLEICH.md. Credit-Deckel: LIMIT 40 Produkte (~680 Credits) und RESERVE 1500.
if [ -n "$FIRECRAWL_API_KEY" ] && [ -f "$REPO_AUTO/firecrawl_preisvergleich.py" ] && [ ! -f /tmp/_preisvergleich_$(date -u +%F).stamp ] \
   && ! ps -eo args --no-headers | grep -q '[f]irecrawl_preisvergleich.py'; then
  touch /tmp/_preisvergleich_$(date -u +%F).stamp
  ( cd "$K_REPO" && starte preisvergleich env LIMIT=40 RESERVE=1500 PARALLEL=2 python3 automation/firecrawl_preisvergleich.py --pools )
fi

[ -f "$REPO_AUTO/printful_entwurf_wache.py" ] && { ( cd "$REPO_AUTO/.." && SCHARF=1 timeout 90 python3 "$REPO_AUTO/printful_entwurf_wache.py" 2>/dev/null | grep "⚠️" ) || true; }   # 23.12. (#1070): Kundenbild statt Muster
timeout 180 python3 "$REPO_AUTO/bestell_ampel.py" 2>/dev/null || echo "BESTELLUNGEN: unklar (Ampel-Skript fehlt oder > 180 s)"   # 19.10. (AMP-6): timeout
[ -s /tmp/dsers_stand.txt ] && cat /tmp/dsers_stand.txt   # 29.12.2026: nur wenn DSers-Artikel (AliExpress) noch von Hand zu pflegen sind (dropship/dsers/LIESMICH.md)
# 19.10.2026: Pflichten, die nur eine Claude-Sitzung erledigen kann (Search Console über den OpenSEO-Konnektor): als Zeile, die die 4-h-Routine liest
python3 "$REPO/tools/gsc_schnappschuss.py" --faellig 2>/dev/null || true
# 21.12.2026 (Betreiber «index in 24 h automatisieren»): steht die Index-Liste von heute? Die Runde läuft täglich über die Routine «Index-Runde täglich» + Workflow
# .claude/workflows/index-runde.js (Skill betreiber-seite, Abschnitt A0). EINE Zeile «INDEX-AUTOMATIK: …»: «steht» erst mit Quittung der Seite (tools/index_runde.py --quittung
# → dropship/betreiber-seite/_index_gesetzt.tsv), ⚠️ ab 06:30 UTC ohne Liste von heute, ⚠️ bei Halb-Zuständen (Ledger ohne Dokument und umgekehrt, Seite nicht bestätigt),
# «unklar» bei fehlender/unlesbarer Datei. Liest nur drei Repo-Dateien, kein Netz; Exit 0 auch bei ⚠️ (sonst käme die Ersatzzeile dazu).
timeout 20 python3 "$REPO_AUTO/index_automatik_wache.py" 2>/dev/null || echo "INDEX-AUTOMATIK: unklar (Skript fehlt oder abgebrochen)"
# 21.12.2026 (Konnektoren-Spur «Meta One», dropship/META-ONE-2112.md): META-ONE — Probe-Abo Meta One (CHF 74/Mt nach 25.12.) gegen Shop-Wirkung
# (tools/meta_one_messung.py: ShopifyQL + Admin-API, nur lesen, ~3 s, Exit 0; schweigt ohne dropship/_meta_one_aktiv.txt; ab 23.12. ⚠️ bei KÜNDIGEN). Früh im Lauf, weil der Keepalive mit timeout 300 läuft.
timeout 120 python3 "$REPO/tools/meta_one_messung.py" --zeile --ledger 2>/dev/null || echo "META-ONE: unklar (Skript fehlt oder abgebrochen)"
# 21.12.2026 (vorgezogen 18:35 UTC hinter INDEX-AUTOMATIK, weil spätere Zeilen den 300-s-Deckel oft nicht erreichen; Betreiber «alle conector nutzen automatisierung … ads»): ADS — Tagesstand der bezahlten Werbung aus dropship/_ads_tagesstand.tsv (tools/ads_tagesstand.py --zeile:
# liest nur diese Datei, kein Netz, Exit 0 auch bei ⚠️). Die Zahlen schreibt NUR die Sitzung (Routine «Werbe-Wache täglich», Text dropship/ads_tageswache_prompt.txt, Ablauf
# dropship/ADS-AUTOMATION-2112.md §10). ⚠️ bei Summe eingeschalteter Tagesbudgets > CHF 10, eingeschaltet ohne Tagesbudget, Fremdwährung, ≥ CHF 15 ohne Warenkorb/Kauf,
# Stand > 36 h oder fehlender Plattform; «unklar» ohne Ledger — nie eine stille Entwarnung. Selbsttest + Mutationsprobe: tools/taegliche_pruefungen.py (ADS-TAGESSTAND-*).
# 21.12.2026 (Prüfer-Befund): eine LEERE Ausgabe ist ein Fehler, kein «alles gut» (Regel 06.12., wie GROQ/PUSH-KANAL) — erst prüfen, dann zeigen, sonst «unklar».
ADS_ZEILE="$(timeout 20 python3 "$REPO/tools/ads_tagesstand.py" --zeile 2>/dev/null)" && [ -n "$ADS_ZEILE" ] && echo "$ADS_ZEILE" || echo "⚠️ ADS: unklar (Werkzeug fehlt, abgestürzt, ohne Ausgabe oder > 20 s)"
# 21.12.2026 (Betreiber «merchant search analystig etc auch auto.»): Google-Tagesstand Merchant Center + Search Console + GA4. Lesen kann nur die Sitzung (Routine
# «Google-Daten täglich», Ablauf dropship/google_daten_runde_prompt.txt); diese Zeile liest nur dropship/_google_daten.tsv + die Tagesdatei (Prüfsumme), kein Netz.
# EINE Zeile «GOOGLE-DATEN: …»: ⚠️ bei Klick-Einbruch, neuem Ablehnungsgrund, Messfehler GA4/Shopify, fehlender Quelle, Stand > 36 h; «unklar» ohne lesbaren Stand. Exit 0 auch bei ⚠️.
timeout 20 python3 "$REPO/tools/google_daten_stand.py" --zeile 2>/dev/null || echo "⚠️ GOOGLE-DATEN: unklar (Werkzeug fehlt oder abgebrochen)"
# 08.12.2026 (Betriebs-Prüfer F1/R1, Nachbesserung Runde 1): TOTMANN-WÄCHTER — meldet (Zeile + Handy-Push, einmal je Tag), wenn der Bestell-Automat seit 3 h keinen Lauf beendet hat (bei offener Bestellung; ohne sie
# als Zeile ab 3 h, mit Push ab 12 h) oder der Zugang fehlt/abgelehnt ist. Er steht VOR der Engine: er liest nur den Stempel des Vorlaufs, meldet also auch dann, wenn die Engine in diesem Lauf den Aufrufer-Timeout
# reisst oder der ganze Keepalive danach vom Aufseher (timeout 300) abgebrochen wird. timeout 30 = Budget der Handy-Meldungen (fortura_xml.ZEIT_PUSH = 20 s) + Start; ein Test pinnt beide Zahlen.
# Rein lesend, kein Dauerläufer (kein eigener Prozess, nichts in der Startliste); Doku: dropship/automation-verbessern-0812/FORTURA-BAU-0812.md
[ -f "$REPO_AUTO/fortura_totmann_wache.py" ] && { timeout 30 python3 "$REPO_AUTO/fortura_totmann_wache.py" 2>/dev/null || echo "FORTURA-TOTMANN: unklar (Wache abgebrochen)"; }
# 05.10.2026 Betreiber «jeder kauf muss auch automatisch auslösen bei fortuna»: Fortura-Positionen bezahlter Bestellungen
# erkennen + Bestellpaket vorbereiten (Stufe 1; XML nach /home/ORDERS erst mit Fortura-Muster). Zeile nur bei Arbeit.
# 13.10.2026 (Trockenlauf Fortura-Kette): ein Absturz/Timeout der Engine gab KEINE Zeile — dieselbe Stille wie «0 offen».
# 08.12.2026 (Betriebs-Prüfer F4): timeout 240 statt 120 — dieselbe Zahl wie fortura_xml.ZEIT_ENGINE (ein Test pinnt sie: automation/test_fortura_verdrahtung.py). Feed-Abruf ≤ 30 s,
# Upload ≤ 60 s statt 300 s, Login/Listen je ≤ 20 s (alle Grenzen in fortura_xml.py); gesund dauert ein Lauf ~25 s. Hostname ubuntu-4gb-* (Hetzner): die Engine ruht dort selbst (F6).
# Nachbesserung Runde 1: die Handy-Meldungen der Engine laufen ZULETZT (nach Ledger, Ausgabe und Lauf-Stempel), in eigenem Prozess, alle zusammen ≤ ZEIT_PUSH = 20 s und nie über ZEIT_ENGINE − 10 s hinaus.
_fo=$( cd "$REPO" && timeout 240 python3 "$REPO_AUTO/fortura_bestell_engine.py" 2>/dev/null ) || _fo="⚠️ FORTURA: unklar (Engine-Fehler oder Timeout) ${_fo}"
printf '%s\n' "$_fo" | grep -v "^FORTURA: 0 offen" | grep -v "^$" || true
# 29.09.2026 Betreiber «jeden tag ein verkauf machen»: Ziel sichtbar in jeder Meldung (fremde, nicht erstattete Käufe je Tag).
python3 "$REPO_AUTO/verkauf_ziel.py" 2>/dev/null || echo "VERKAUF-ZIEL: unklar (Skript fehlt)"
# 06.10.2026: zeitlich begrenzte Aktion (abendaktion.py) nach Ablauf zurückstellen — Leiste + Warenkorb-Zeitbedingung; Rabatt läuft selbst aus.
( cd "${REPO_AUTO%/automation}" && SCHARF=1 timeout 120 python3 "$REPO_AUTO/abendaktion.py" --aufraeumen 2>&1 | tail -1 ) || true
# 06.10.2026: misst die Punkte-Reset-Stunde an den Runner-Logs; ⚠️ wenn das Vorrang-Fenster nicht mehr dahinter liegt.
python3 "$REPO_AUTO/cj_reset_wache.py" 2>/dev/null || echo "CJ-RESET: unklar (Wache fehlt)"
# 01.10.2026 (Grow-Verhaltensberichte): Produktseiten mit Warenkorb ohne Kauf, 14 T — kürzester Weg zum nächsten Verkauf.
TAGE=14 timeout 60 python3 "$REPO_AUTO/kaufwille_zeile.py" 2>/dev/null || echo "KAUFWILLE: unklar (Skript fehlt)"
# GOOGLE-VERSUCH (A/B «Product page unavailable» vom 29.09.) am 10.10. ausgebaut: ausgewertet am 29.09. (A 27 % frei vs. B 1,6 %),
# danach wurde B nachgezogen — die Zeile verglich seither zwei gleich behandelte Gruppen («A 21/128 · B 23/128») und las sich
# wie «Anstupsen wirkt nicht». Die Klasse misst google_feedback_wache.py; Bilanz dropship/FARBCODE-PRAEFIX-2026-10-10.md.

# 🪣 CJ-TAKT-BERICHT (24.09.2026): Server und Container teilen EIN CJ-Konto, sehen aber nur ihre eigenen Aufrufe.
# Jede Maschine legt stündlich dropship/_cj_takt_<host>.json ab (Aufrufe je Skript, letzte 60 min); hier werden
# alle Berichte gezeigt — so ist sichtbar, wer den Eimer leert, bevor ein Nachtrag Tage hinterherhinkt.
( cd "$K_REPO" && python3 automation/cj_takt_bericht.py 2>/dev/null )
# 02.12.2026 (Spähtrupp cj-punkte): der Takt-Bericht zählt AUFRUFE — cj_perpetual stand bei 5,9 %, verbrannte aber 39 % der Tagespunkte bei 0 Produkten.
# Diese Zeile rechnet PUNKTE je Skript und warnt, wenn ≥ 10 % an Verbraucher ohne Ergebnis gehen (cj_perpetual/cj_trending_import).
( cd "$K_REPO" && python3 automation/cj_punkte_anteil.py 2>/dev/null )
# 21.12.2026 CJ-RESERVE (Betreiber «cj produkten lager sync?», Regel data/cj_punkte_regel.json, Bericht dropship/CJ-LAGER-RESERVE-2112.md): Rest-Punkte
# aus der Gratis-Sonde, Schwellen (Import > 12'000, ab 23 UTC > 2'500; Pflicht > 500; Bestellung immer), was die Reserve heute gebremst hat bzw. im
# Schattenlauf («aktiv»: false) gebremst HÄTTE, #1019-Stufe A, Import-Kern gestern, Langläufer mit altem Takt im Speicher (Schatten: Hinweis). ⚠️ bei
# Sonde > 10 min blind, Stufe A bis 18:00 UTC nicht fertig, Import-Kern 2 Tage < 20 % der Basis, Fehlern im Takt-Haken (cj_takt.py/.mjs), Langläufern
# mit altem Takt bei scharfer Regel, unlesbarer Regel («Regel unlesbar») oder einem Fehler nur in dieser Zeile («Ampel-Fehler»). Nur lesen, kein Netz.
# Vor «aktiv»: true: python3 automation/cj_punkte_reserve.py --scharf-pruefen (Exit 0 = technisch bereit).
timeout 20 python3 "$REPO_AUTO/cj_punkte_reserve.py" --zeile 2>/dev/null || echo "CJ-RESERVE: unklar (Zeile nicht lesbar)"
timeout 20 python3 "$REPO_AUTO/cj_pid_aufloesen.py" --zeile 2>/dev/null || echo "CJ-NUMMERN: unklar (Zeile nicht lesbar)"   # 27.12.2026: Artikelnummer → CJ-Nummer (Video-Vorrat, Bewertungen); ⚠️ wenn Stand > 4 T alt oder Selbstprüfung schlecht
timeout 75 python3 "$REPO_AUTO/import_takt_wache.py" --zeile 2>/dev/null || echo "IMPORT-TAKT: unklar (Zeile nicht lesbar)"   # 28.12.2026: neue Produkte in 24 h gegen den üblichen Tag; vom 24. bis 27.12. kamen 10–25 statt 750 am Tag, niemand meldete es
timeout 75 python3 "$REPO_AUTO/auswahl_lauf_wache.py" --zeile 2>/dev/null || echo "AUSWAHL-LAUF: unklar (Zeile nicht lesbar)"   # 28.12.2026: nächtliche Farb-/Grössenwahl auf main (übersprang 4 Nächte still, weil die KI leer war)
timeout 60 python3 "$REPO_AUTO/auswahl_namen_wache.py" --zeile 2>/dev/null || echo "AUSWAHL-NAMEN: unklar (Zeile nicht lesbar)"   # 28.12.2026: englische Reste und wörtlich übersetzte Uhrenfarben in der Auswahl; ⚠️ = Übersetzungslauf der Sitzung fällig
for f in "$K_REPO"/dropship/_cj_takt_*.json; do
  [ -f "$f" ] && python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print('CJ-TAKT', d['host'], d['stunde'][5:16], '·', d['summe'], 'Aufrufe/h ·', ', '.join(f'{k} {v}' for k,v in list(d['skripte'].items())[:4]))" "$f" 2>/dev/null
done

# 📦 VERSAND-AMPEL (09.09.2026): Meldet Sendungen, die eine NUMMER haben, aber nie losgefahren
# sind. #1017/#1018 bekamen am 07.09. binnen Minuten eine Tracking-Nummer, beide Kunden wurden
# benachrichtigt — und zwei Tage spaeter zeigte CJ je EINE leere Station (eine zugestellte
# Sendung hat 21). Die Bestell-Ampel darueber konnte das nicht sehen: sie meldet UNERFUELLTE
# Bestellungen, diese hier sind in Shopify FULFILLED. Eine Sendungsnummer ist ein Label, keine
# Uebergabe. MELDET NUR, und nur bei Befund.
[ -f "$REPO_AUTO/versand_stillstand.py" ] && timeout 90 python3 "$REPO_AUTO/versand_stillstand.py" 2>/dev/null
# CJ-AUTOZAHLUNG (22.12.2026, Betreiber «auto paid machen»): Haupttakt ist cj_fulfill_runner.sh (alle 5 min); hier das zweite Netz (alle ~20 min), falls der Runner
# steht. Eigene flock-Sperre, Zeitlimit unschaedlich (Ledger «zahle» vor dem Zahlen). VOR cj_zahlung_offen. Not-Aus: dropship/_cj_autozahlung_aus.txt
[ -f "$REPO_AUTO/cj_autozahlung.py" ] && { SCHARF=1 timeout 120 python3 "$REPO_AUTO/cj_autozahlung.py" 2>/dev/null || echo "CJ-AUTOZAHLUNG: unklar (abgebrochen oder CJ antwortet nicht)"; }
# Danach MELDEN, was noch offen ist (automatisch oder auf einen Betreiber-Klick wartend).
python3 "$REPO_AUTO/cj_zahlung_offen.py" 2>/dev/null || echo "CJ-ZAHLUNG: unklar (Waechter fehlt oder CJ antwortet nicht)"
# BETREIBER-AMPEL (04.09.2026, «mach das alles geht ohne mich»): EINE Zeile mit dem, was
# gerade wirklich einen Menschen braucht — messbare Blocker werden LIVE nachgemessen und
# verschwinden von selbst, der unmessbare Rest wird nur gezaehlt. Schweigt, wenn nichts ist.
[ -f "$REPO_AUTO/betreiber_ampel.py" ] && timeout 300 python3 "$REPO_AUTO/betreiber_ampel.py" 2>/dev/null   # 19.10. (AMP-6): timeout
# METRICOOL-PLANER (18.10.2026): liest den Planer (nur lesend) — Entwuerfe/autoPublish=false, deren Termin verstrich, erscheinen
# NIE (zwei ChatGPT-Videos standen so 18.10. 18:30/18:45 im Leeren); dazu Fehler, haengende und doppelte Produkt-Posts.
# Eine Zeile, Ursache + Klassen im Kopf von automation/metricool_planer_wache.py. Bericht in den Tick, wenn ⚠️.
[ -f "$REPO_AUTO/metricool_planer_wache.py" ] && { timeout 90 python3 "$REPO_AUTO/metricool_planer_wache.py" --shop 2>/dev/null || echo "METRICOOL-PLANER: unklar (Wache abgebrochen)"; }
# 19.10.2026: Briefkasten ChatGPT → Claude (dropship/CHATGPT-AUFTRAEGE.md): fehlen Einträge, kommt der Termin, ist etwas ohne Prüfung live? Rein lesend.
# 19.10.2026: Dauerauftrag Hype-Produkte — Reihe/Aufnahme/Recherche-Alter als eine Zeile (⚠️ → Recherche, VORSCHLAG=1, Bogen ansehen, scharf). Rein lesend.
[ -f "$REPO_AUTO/hype_wache.py" ] && { timeout 30 python3 "$REPO_AUTO/hype_wache.py" 2>/dev/null || echo "HYPE: unklar (Wache abgebrochen)"; }
[ -f "$REPO_AUTO/saison_wache.py" ] && { timeout 30 python3 "$REPO_AUTO/saison_wache.py" 2>/dev/null || echo "SAISON: unklar (Wache abgebrochen)"; }   # 29.11.: Saison-Autopilot, schweigt wenn nichts fällig
timeout 20 python3 "$REPO_AUTO/termine_lauf.py" --zeile 2>/dev/null || echo "⚠️ TERMINE: unklar (Skript fehlt oder abgebrochen)"   # 27.12.2026: Termine mit Datum (automation/termine.json); liest nur Dateien. ⚠️ nur, wenn jemand etwas tun muss
# 29.11.: Paket-Wächter NACH dem Versand — Messung (CJ-Takt, langsam) im Hintergrund, höchstens alle 12 h; die Ampel-Zeile kommt aus dem Stand
[ -f "$REPO_AUTO/paket_waechter.py" ] && {
  if ! find "$REPO/dropship/_paket_stand.json" -mmin -720 2>/dev/null | grep -q .; then
    ( cd "$REPO" && setsid bash -c 'exec 9>/tmp/lock_paket_waechter.lock; flock -n 9 || exit 0; echo "START $(date -u +%FT%TZ)"; timeout 1500 python3 -u automation/paket_waechter.py --messen' >> /tmp/paket_waechter.log 2>&1 9>&- & )
  fi
  timeout 30 python3 "$REPO_AUTO/paket_waechter.py" 2>/dev/null || echo "PAKET: unklar (Wache abgebrochen)"
}
# 30.11.: CJ-Disputes nachverfolgen (Betreiber «ja mach du automation») — liest getDisputeList, 1 CJ-Aufruf je Lauf, schweigt ohne Befund; schreibt nur dropship/_cj_dispute_stand.json
[ -f "$REPO_AUTO/cj_dispute_wache.py" ] && { timeout 120 python3 "$REPO_AUTO/cj_dispute_wache.py" 2>/dev/null || echo "CJ-DISPUTE: unklar (Wache abgebrochen)"; }
[ -f "$REPO_AUTO/chatgpt_briefkasten_wache.py" ] && { timeout 90 python3 "$REPO_AUTO/chatgpt_briefkasten_wache.py" 2>/dev/null || echo "CHATGPT-BRIEFKASTEN: unklar (Wache abgebrochen)"; }
# 19.10.2026 (Betreiber «openai github haben jetzt mit chat gpt arbeiten leider ohne api»): ChatGPT/Codex liefert über Entwurfs-PRs (Branches codex/*) unter dem Konto des
# Betreibers. git ls-remote (kein Token, keine API) gegen das Ledger dropship/_codex_gesehen.tsv; ⚠️ = neuer/geänderter Stand, den die Sitzung als DATEN lesen und beurteilen muss.
# 01.12.2026: gemergte PRs (Basis main, Kopf identisch) trägt codex_pr_zuordnen.py selbst als GEMERGT-BEKANNT ein (höchstens alle 6 h, ~8 API-Aufrufe über `gh`; ohne gh/Netz still,
# nichts geschrieben) — von 192 Branches waren 151 gemergt, ohne das blieb die Zeile ewig ⚠️ und damit Rauschen. Übrig bleiben offene PRs und Branches ohne PR: die liest die Sitzung.
[ -f "$REPO_AUTO/codex_pr_zuordnen.py" ] && command -v gh >/dev/null 2>&1 && timeout 200 python3 "$REPO_AUTO/codex_pr_zuordnen.py" --schreiben --max-alter-h 6 >/dev/null 2>&1
[ -f "$REPO_AUTO/codex_github_wache.py" ] && { timeout 100 python3 "$REPO_AUTO/codex_github_wache.py" 2>/dev/null || echo "CODEX-GITHUB: unklar (Wache abgebrochen)"; }
# 19.10.2026: die vier genehmigten Klaviyo-DNS-Einträge (send/mtd1/mtd2 + TXT) — nur der Betreiber kann sie bei Namecheap setzen; die Zeile sagt, wann sie öffentlich sichtbar sind (DoH, kein Schlüssel). ⚠️ ab 24.10.
[ -f "$REPO_AUTO/klaviyo_dns_wache.py" ] && { timeout 60 python3 "$REPO_AUTO/klaviyo_dns_wache.py" 2>/dev/null || echo "KLAVIYO-DNS: unklar (Wache abgebrochen)"; }
# 21.12.2026 (Betreiber «alle conector nutzen automatisierung»): KONNEKTOREN — welcher verbundene Konnektor arbeitet in der Automatik, welcher nur von Hand, welcher gar nicht
# (Inventar data/konnektoren.json, Ablauf dropship/KONNEKTOREN-AUTOMATIK-2112.md). ⚠️, wenn eine Routine auf einen gesperrten/abgeschalteten Konnektor baut, ein Anker bricht
# (Datei fehlt, Routine nicht in der Sicherung, Kette > 3 Tage ohne Termin — seit 21.12. abends in der Zeile selbst, Prüfer: KONNEKTOREN-WO lief im Tageslauf nie)
# oder der Stand > 14 Tage alt ist. Liest nur zwei Repo-Dateien, kein Netz; Exit 0 auch bei ⚠️. Ohne «[ -f … ] &&»: fehlt das Werkzeug, «unklar» statt Stille.
timeout 20 python3 "$REPO/tools/konnektoren_inventar.py" --zeile 2>/dev/null || echo "KONNEKTOREN: unklar (Werkzeug fehlt oder abgebrochen)"
# 19.10.2026: Kanarien in der LIVE-Theme-Datei (Rückgabe-Zusatz, Liechtenstein-Zweig am Lieferdatum, CH-Wortlaut): ein Schreiber mit altem Stand löscht sie sonst still. Eine Shopify-Leseanfrage.
[ -f "$REPO_AUTO/theme_text_kanarien.py" ] && { timeout 60 python3 "$REPO_AUTO/theme_text_kanarien.py" 2>/dev/null || echo "THEME-KANARIEN: unklar (Wache abgebrochen)"; }
# 19.10.2026: VARIANT-LINKS — tragen serverseitige Produkt-Kartenlinks im LIVE-Theme ein ?variant= ohne Zustandsbedingung? (EINE Quelle: snippets/lx-karten-href.liquid; Hygiene, Wirkung auf GSC «Alternative Seite» offen → Nachmessen 4–8 Wochen). Nur lesend; Prüfsummen-Cache /tmp/variant_links_cache.json (5 Listenabfragen, Inhalt nur bei Änderung); Fehler/fehlender Kanarienvogel = «unklar», nie «0».
[ -f "$REPO_AUTO/variant_links_wache.py" ] && { env -u SHOPIFY_CLIENT_ID -u SHOPIFY_CLIENT_SECRET SHOPIFY_SHOP=au3j0y-hq.myshopify.com SHOPIFY_ADMIN_TOKEN="$(cat /tmp/cj_shop_token.txt 2>/dev/null | tr -d '\n')" timeout 120 python3 "$REPO_AUTO/variant_links_wache.py" 2>/dev/null || echo "VARIANT-LINKS: unklar (Wache abgebrochen)"; }
# 03.12.2026 (Landeseiten-QA B24): GALERIE-KOPIEN — legen NEUE CJ-Importe wieder identische Zusatzbilder an (Variantenbild = Kopie `<name>_<uuid>` neben dem Original)? Still, solange nichts auffällt; Quelle behoben in automation/lib/variantenmedien.mjs. Eine Shopify-Leseanfrage.
[ -f "$REPO_AUTO/galerie_kopien_wache.py" ] && { timeout 90 python3 "$REPO_AUTO/galerie_kopien_wache.py" 2>/dev/null || echo "GALERIE-KOPIEN: unklar (Wache abgebrochen)"; }
# 03.12.2026 (Verbesserungsrunde): HAUPTBILD-NEU — die Hauptbild-Textprüfung las nur den bis zu 29 h alten Export: von den 200 Neuimporten der letzten 24 h war KEINES geprüft (Ledger 03.12. 12:30). Darum stündlich der LIVE-Modus
# (NEU_STUNDEN) im Hintergrund — nice, flock (kein zweiter Lauf), eigenes Log — und eine Zeile mit der Abdeckung. Rückweg: Zeilen löschen; die Ledger-Einträge bleiben (Umstellungen tragen Medien-IDs alt → neu).
if [ -f "$REPO_AUTO/hauptbild_ohne_text.py" ] && [ -s /tmp/cj_shop_token.txt ]; then
  _HB_ST=/tmp/_hauptbild_neu_stempel
  if [ ! -f "$_HB_ST" ] || [ $(( $(date +%s) - $(stat -c %Y "$_HB_ST") )) -gt 3000 ]; then
    touch "$_HB_ST"
    ( cd "$REPO" && NEU_STUNDEN=72 CAP=80 nice -n 10 flock -n /tmp/lock_hauptbild_neu.lock timeout 1700 python3 automation/hauptbild_ohne_text.py >> /tmp/hauptbild_neu.log 2>&1 9>&- ) >/dev/null 2>&1 &
  fi
fi
[ -f "$REPO_AUTO/hauptbild_neu_wache.py" ] && { timeout 90 python3 "$REPO_AUTO/hauptbild_neu_wache.py" 2>/dev/null || echo "HAUPTBILD-NEU: unklar (Wache abgebrochen)"; }
# 03.12.2026 (FR-Warenkorb, Landeseiten-QA B11): einmal je ~20 h lesen, ob der französische Umbau von Warenkorb/Schublade (fr_warenkorb_0312.py, Marke LX-FR-WARENKORB-0312) noch in allen
# drei Theme-Dateien steht und die Ketten den deutschen Wortlaut noch decken — nur MELDEN (die Marken-Wache meldet den Verlust der Marke ohnehin täglich); Rückweg: Block löschen.
if [ -f "$REPO_AUTO/fr_warenkorb_0312.py" ]; then
  _FW_ST=/tmp/_fr_warenkorb_stempel
  if [ ! -f "$_FW_ST" ] || [ $(( $(date +%s) - $(stat -c %Y "$_FW_ST") )) -gt 72000 ]; then
    touch "$_FW_ST"
    _FW_OUT=$(cd "$REPO" && timeout 150 python3 automation/fr_warenkorb_0312.py --pruefen 2>&1 | tail -1)
    case "$_FW_OUT" in *"live in allen"*) : ;; *) echo "⚠️ ${_FW_OUT:-FR-WARENKORB: unklar (keine Ausgabe)}" ;; esac
  fi
fi
[ -f "$REPO_AUTO/publish_guard.mjs" ] && { env -u SHOPIFY_CLIENT_ID -u SHOPIFY_CLIENT_SECRET SHOPIFY_SHOP=au3j0y-hq.myshopify.com SHOPIFY_ADMIN_TOKEN="$(cat /tmp/cj_shop_token.txt 2>/dev/null)" timeout 120 /opt/node22/bin/node "$REPO_AUTO/publish_guard.mjs" --zeile 2>/dev/null || echo "PUBLISH-GUARD: unklar (Wächter abgebrochen)"; }   # 19.10.: EINE Zeile, nur lesend (--zeile schreibt nie): fehlen Verkaufskanäle bei aktiven Produkten, die NICHT absichtlich gesperrt sind?
# 18.10.2026: 7-Tage-Vorlauf (automation/social_vorlauf.py) — eine Zeile aus dem Plan; ⚠️ bei Lücken in den nächsten 12 h oder altem Stand.
[ -f "$REPO_AUTO/social_vorlauf.py" ] && { timeout 30 python3 "$REPO_AUTO/social_vorlauf.py" --zeile 2>/dev/null || echo "VORLAUF: unklar (Zeile nicht lesbar)"; }
# 21.12.2026 (dropship/METRICOOL-AUTOMATIK-2112.md): METRICOOL-ZEITEN — Uhrzeiten des Vorlaufs aus dem Metricool-Schnappschuss (dropship/metricool_schnappschuss.json, automation/metricool_zeiten.py).
# EINE Zeile; ⚠️ bei Schnappschuss > 10 T, fehlend oder ungültig (Rückfall auf das Raster vom 18.10.), Rückfall einzelner Formate und geplanten Slots ausserhalb der Fenster
# (Sperrfenster YouTube 05:00–09:05, keine passende Rasterzeit). --auffrischen: ab 7 T Alter liest es die vier Bestzeit-Kurven per REST nach (nur lesend, höchstens 1 Versuch je 20 h). Exit 0 auch bei ⚠️.
{ timeout 90 python3 "$REPO_AUTO/metricool_zeiten.py" --zeile --auffrischen 2>/dev/null || echo "⚠️ METRICOOL-ZEITEN: unklar (Werkzeug fehlt, abgestürzt oder > 90 s)"; }   # Prüfer 21.12.: ohne «[ -f … ] &&» — fehlt das Werkzeug, erscheint die Zeile mit ⚠️ statt still zu verschwinden
# 15.12.2026 (Codex-Lehre 4): «Link in Bio»-Regal folgt den Posts der letzten 7 Tage (automation/bio_regal_sync.py, Selbsttest vor SCHARF).
[ -f "$REPO_AUTO/bio_regal_sync.py" ] && python3 "$REPO_AUTO/bio_regal_sync.py" --selbsttest >/dev/null 2>&1 && { SCHARF=1 timeout 240 python3 "$REPO_AUTO/bio_regal_sync.py" 2>/dev/null | tail -1 || echo "BIO-REGAL: unklar"; }
# 06.12.2026: CJ-BESTANDSALTER — Alter der letzten GÜLTIGEN CJ-Bestandsprüfung je Risikogruppe (besuchte Seiten, bestellte Produkte, ganzer Katalog); ⚠️ bei zu altem Bestellten/Besuchten, ⏳ bei altem Stand (Wache cj_lager_alter_wache.py, Kette versprechen_kette.sh).
[ -f "$REPO_AUTO/cj_lager_alter_wache.py" ] && { timeout 30 python3 "$REPO_AUTO/cj_lager_alter_wache.py" --zeile 2>/dev/null || echo "CJ-BESTANDSALTER: unklar (Zeile nicht lesbar)"; }
# 06.12.2026: KIMI-TEXT — bezahlte letzte Reserve der Textkette (groq_text.mjs: Groq → Gemini gratis → DeepSeek → Kimi k2.6 → Gemini bezahlt): Tagesstand gegen den Deckel (KIMI_TAG_MAX_USD, Vorgabe 1.00), Boden (KIMI_MIN_GUTHABEN_USD, Vorgabe 8), ⚠️ bei gesperrtem Schlüssel/Guthaben.
[ -f "$REPO_AUTO/kimi_text_ampel.py" ] && { timeout 20 python3 "$REPO_AUTO/kimi_text_ampel.py" --zeile 2>/dev/null || echo "KIMI-TEXT: unklar (Zeile nicht lesbar)"; }
# 17.12.2026: TEXT-KI-AUSWEICH — Python-Ausweichweg bei leerem Groq (text_ki_ausweich.py): Gemini gratis n/Deckel, getragene Aufrufe, ausgesetzte Läufe (⚠️ wenn nur ausgesetzt).
[ -f "$REPO_AUTO/text_ki_ausweich.py" ] && { timeout 20 python3 "$REPO_AUTO/text_ki_ausweich.py" --ampel 2>/dev/null || echo "TEXT-KI-AUSWEICH: unklar (Zeile nicht lesbar)"; }
# 06.12.2026: CJ-QUEUE — offene Suchaufträge in automation/cj_search_queue.txt; leer = die Runner fallen auf den blinden Kategorie-Fill zurück (Auffüllen: automation/queue_auffuellen.py, Workflow «cj-queue»).
[ -f "$REPO_AUTO/queue_auffuellen.py" ] && { timeout 20 python3 "$REPO_AUTO/queue_auffuellen.py" --zeile 2>/dev/null || echo "CJ-QUEUE: unklar (Zeile nicht lesbar)"; }
# 06.12.2026: GROQ-SCHLÜSSEL — wie viele Groq-KONTEN stecken hinter den Schlüsseln? Ein Limit gilt je Konto, nicht je Schlüssel (gemessen: fünf Schlüssel = zwei Konten); nur Schlüssel aus ANDEREN Konten bringen Kontingent.
# --probe-fehlende fragt neue Schlüssel ohne Kontingent (zu grosse Anfrage an ein Modell ausserhalb der Kette → 413 mit Konto) höchstens stündlich je Schlüssel und füllt die Konten-Karte (/tmp/groq_org_karte.json), die jeder Runner beim Start liest; ⚠️ bei ungültigem Schlüssel.
# 06.12.2026 (Gegenlesung STATUS-MAIN-SYMLINK): eine LEERE Ausgabe ist ein Fehler, kein «alles gut» — der Aufruf über einen Symlink-Pfad (Hetzner: Repo = Symlink) tat früher nichts und endete mit Exit 0, ohne Zeile, ohne «unklar».
[ -f "$REPO_AUTO/groq_schluessel_status.mjs" ] && { GS_ZEILE="$(timeout 40 /opt/node22/bin/node "$REPO_AUTO/groq_schluessel_status.mjs" --zeile --probe-fehlende 2>/dev/null)"; if [ -n "$GS_ZEILE" ]; then echo "$GS_ZEILE"; else echo "GROQ-SCHLÜSSEL: unklar (Zeile nicht lesbar)"; fi; }
# 07.12.2026 (Betreiber «1055 push»): PUSH-KANAL — kommt der Handy-Push der Bestellungen überhaupt an? Er fiel vom 24.10. bis 07.12. unbemerkt auf «nur Log» zurück (kein ntfy-Thema). push_kanal_wache.py: EINE Zeile, SENDET NIE (nur ein GET auf ntfy.sh), nennt das Thema nie; ⚠️ bei fehlendem Thema oder unerreichbarem ntfy.sh. Scheitern, leere Ausgabe oder fehlende Datei = «unklar», nie Stille (darum ohne «[ -f … ] &&»). Rückweg: diese zwei Zeilen löschen (dropship/PUSH-KANAL-WACHE-0712.md).
PK_ZEILE="$(timeout 60 python3 "$REPO_AUTO/push_kanal_wache.py" 2>/dev/null)" && [ -n "$PK_ZEILE" ] && echo "$PK_ZEILE" || echo "PUSH-KANAL: unklar (Wächter gescheitert)"
# 18.10. (Prüfung): unter _SOCIAL_STOPP zieht der Prüfer die vorausgeplanten Posts zurück — der Autopilot startet unter Stopp nicht, also auch hier (idempotent, billig).
[ -f "${REPO_AUTO%/automation}/dropship/_SOCIAL_STOPP" ] && [ -f "$REPO_AUTO/social_vorlauf.py" ] && { SCHARF=1 timeout 150 python3 "$REPO_AUTO/social_vorlauf.py" --pruefen 2>&1 | tail -3 || true; }
# 18.10.2026: KOMMENTARE-WACHE — der Autopilot räumt alle 3 h auf (social-comment-reply.mjs, Stand /tmp/_kommentare_stand.json). Bericht nur bei
# ⚠️: echte Frage unbeantwortet / Fehler / Stand älter als 12 h bei laufendem Meta-Zugang.
python3 - <<'PYK' 2>/dev/null
import json,os,time
f='/tmp/_kommentare_stand.json'
try:
    d=json.load(open(f)); alt=(time.time()-os.path.getmtime(f))/3600
except Exception:
    d=None
if d is None:
    pass
elif d.get('offen_echt',0)>0 or d.get('fehler',0)>0:
    print('⚠️ KOMMENTARE: '+d.get('zeile','?')[:200])
elif alt>12 and os.path.exists('/tmp/meta_token_status') and open('/tmp/meta_token_status').read().startswith('gueltig'):
    print('⚠️ KOMMENTARE: letzter Lauf vor %.0f h — Autopilot-Schleife prüfen'%alt)
PYK
# MERKLISTE (18.10.2026): Herz-Skript (theme.liquid) und Seite (sections/lux-merkliste.liquid) kennen sich nur über den Schlüssel lux_wish;
# merkliste_wache.py (Aufseher, täglich) meldet Überschreiben/Umbenennen. Hier nur der letzte Befund, und nur wenn er ⚠️ ist.
[ -s /tmp/merkliste_wache.log ] && grep -h 'MERKLISTE' /tmp/merkliste_wache.log 2>/dev/null | tail -n 1 | grep '^⚠️'
# ⛔ MOTOR-AMPEL (09.09.2026): Meldet ABSTUERZE der Dauerlaeufer aus ihren Logs.
# Anlass: Eine Zuweisung an ein `const` liess die zwei Haupt-Importer 6,5 Stunden lang
# bei jedem Ein-Varianten-Produkt abstuerzen. Der Traceback stand die ganze Zeit im Log —
# gelesen hat ihn niemand, weil der Grind «laeuft» und die stehende CJ-Zahl eine bequeme
# Erklaerung hatte. Meldet nur, was seit dem letzten Lauf NEU ist; schweigt sonst.
[ -f "$REPO_AUTO/motor_ampel.py" ] && python3 "$REPO_AUTO/motor_ampel.py" 2>/dev/null
# ⚠️ AUFSEHER-STARTFEHLER (21.09.2026): sechs Stunden lang startete der Aufseher KEINEN
# Tages-Waechter — eine Schranke im bash -c-String war falsch gequotet, und die aeussere
# Shell schrieb 89x «fixer_keepalive.sh: line 412: …: No such file or directory» ins
# Aufseher-Log. Gelesen hat es niemand; jede Runde meldete brav «restart X». Deshalb zaehlt
# der Keepalive jetzt NUR die neuen Zeilen seit dem letzten Tick (Lesezeichen = Zeilenzahl)
# und meldet Shell-Fehler des Aufsehers laut. Ein Log, das niemand liest, ist eine stille Null.
if [ -f /tmp/fixer_keepalive.log ]; then
  _fl_jetzt=$(wc -l < /tmp/fixer_keepalive.log)
  _fl_mark=$(cat /tmp/_aufseher_fehler_mark 2>/dev/null || echo 0)
  [ "$_fl_mark" -gt "$_fl_jetzt" ] && _fl_mark=0     # Log wurde geleert/rotiert
  _fl_neu=$(tail -n +"$((_fl_mark+1))" /tmp/fixer_keepalive.log | grep -c "fixer_keepalive.sh: line [0-9]*:")
  echo "$_fl_jetzt" > /tmp/_aufseher_fehler_mark
  if [ "${_fl_neu:-0}" -gt 0 ]; then
    echo "⚠️ AUFSEHER-STARTFEHLER: $_fl_neu Shell-Fehler im Aufseher-Log seit dem letzten Tick — Waechter starten NICHT. Beispiel: $(tail -n +"$((_fl_mark+1))" /tmp/fixer_keepalive.log | grep -m1 "fixer_keepalive.sh: line" | cut -c1-120)"
  fi
fi
# 🧠 VAULT-RUECKSTAND (22.09.2026): Der Vault (zweites Gehirn, durchsuchbar) endete am 16.09.,
# das Journal lief sechs Tage weiter — 62 Kapitel, 51 Lehren, die keine Session finden konnte.
# Eine Aufnahme, die nur von Hand passiert, passiert nicht. Diese Zeile misst den Abstand
# (juengste Journal-Ueberschrift vs. juengste datierte Vault-Notiz) und ruft ab 2 Tagen.
VR=$(cd "$REPO" && python3 - <<'PY' 2>/dev/null
import re,glob,os,datetime
j=open("GEDAECHTNIS-JOURNAL.md",encoding="utf-8",errors="replace").read()
jd=max(re.findall(r"^## (\d{4}-\d{2}-\d{2}) ",j,re.M) or ["0000-00-00"])
vd="0000-00-00"
for f in glob.glob("brain/vault/*/*.md"):
    t=open(f,encoding="utf-8",errors="replace").read(600)
    m=re.search(r"^gelernt:\s*(\d{4}-\d{2}-\d{2})",t,re.M) or re.search(r"^(?:datum|date):\s*(\d{4}-\d{2}-\d{2})",t,re.M)   # lehre.py schreibt `gelernt:`
    if m and m.group(1)>vd: vd=m.group(1)
try:
    d=(datetime.date.fromisoformat(jd)-datetime.date.fromisoformat(vd)).days
    d=max(0,d)   # 23.09.: Vault-Notiz nach Mitternacht UTC zum Journal-Kapitel vom Vortag → Vault VOR dem Journal ist kein Rueckstand (stand als «unklar»)
except Exception:
    d=-1
print(f"VAULT: Journal {jd} · Vault {vd} · Rueckstand {d} T" + (" ⚠️ Lehren aufnehmen: python3 tools/lehre.py" if d>=2 else "") if d>=0 else "VAULT: unklar (Datum nicht lesbar)")
PY
)
echo "${VR:-VAULT: unklar (Skript-Fehler)}"
# 🔁 NULLRUNDEN (25.09.2026): drei Reiniger schrieben elf Tage «FERTIG: 0 gescannt» (Cursor am
# Katalogende, vollrunde.py). Meldet sich nur, wenn die letzten 3 Laeufe eines Logs 0 prueften.
python3 "$REPO_AUTO/nullrunden_wache.py" 2>/dev/null || true
python3 "$REPO_AUTO/zustand_verklebt.py" 2>/dev/null || true
python3 "$REPO_AUTO/reel_kadenz_wache.py" 2>/dev/null || true   # 28.09.: Reel-Kanal ausser Takt (still wenn ok)   # 28.09.: verklebte Einzelwert-Dateien (still bei 0)
[ -f "$REPO_AUTO/reel_vorrat_wache.py" ] && { timeout 60 python3 "$REPO_AUTO/reel_vorrat_wache.py" 2>/dev/null || echo "REEL-VORRAT: unklar (Wache abgebrochen)"; }   # 03.12.2026: Vorrat gegen Takt (ready, Lücke 12 h, Posts 24 h) — ⚠️ bei Lücke; REEL-KADENZ sieht nur das Alter des letzten Posts
[ -f "$REPO_AUTO/reel_vorrat_wache.py" ] && { timeout 60 python3 "$REPO_AUTO/reel_vorrat_wache.py" --video 2>/dev/null || echo "VIDEO-NACHSCHUB: unklar (Wache abgebrochen)"; }   # 17.12.2026: Video-Reels ready < 3 bei offenen YouTube/IG-FB-Slots (7 T) → ⚠️ + Motor-Ausbeute 24 h (CJ gefragt → mit Video → ready, Ausschussgründe), REEL-NACHSCHUB-1712.md
[ -f "$REPO_AUTO/jury_bruecke_wache.py" ] && { timeout 90 python3 "$REPO_AUTO/jury_bruecke_wache.py" 2>/dev/null || echo "⚠️ JURY-BRÜCKE: unklar (Wache fiel aus) — python3 automation/jury_sitzung.py --liste"; }   # 08.12.2026 (Betreiber «automation verfeinern, auch bei Social»): alle API-Prüfer der Reel-Jury leer UND ready-Reels ohne Urteil oder < 6 gültige Urteile im Puffer → die Sitzung urteilt (jury_sitzung.py --vorbereiten/--urteil). Nur lesen, still wenn ok.
[ -f "$REPO_AUTO/karussell_takt_wache.py" ] && { timeout 30 python3 "$REPO_AUTO/karussell_takt_wache.py" 2>/dev/null || echo "KARUSSELL-TAKT: unklar (Wache abgebrochen)"; }   # 06.12.2026: 1 Karussell/Tag — letzter Post älter als 1,5 × KARUSSELL_ABSTAND → ⚠️ (still, wenn im Takt); Ursache der Klasse: «Kein postbares Karussell» setzte mit Exit 0 die 24-h-Marke
# 06.12.2026: HERO — Titelbild-Wache (tools/hero_wache.mjs): Hauptknopf + H1 am Handy beim ersten Besuch frei (Cookie-Banner, Tab-Leiste), kein Überlauf, kein Video, Bilder klein, ≥ 3 Produktkarten. Misst im Hintergrund höchstens 1× je 24 h (nach einem Fund 1× je Stunde), die Zeile kommt aus dem gespeicherten Zustand: still, wenn heil; «⚠️ HERO: …» bei Fund; «HERO: unklar …» ohne Browser. Beschreibung/Lehre: GEDAECHTNIS-JOURNAL.md 06.12. 🖼️
[ -x /opt/node22/bin/node ] && [ -f "$REPO/tools/hero_wache.mjs" ] && { ( cd "$REPO" && setsid bash -c 'timeout 240 /opt/node22/bin/node tools/hero_wache.mjs >> /tmp/hero_wache.log 2>&1' < /dev/null > /dev/null 2>&1 & ); timeout 15 /opt/node22/bin/node "$REPO/tools/hero_wache.mjs" --zeile 2>/dev/null || echo "HERO: unklar (Wache abgebrochen)"; }
python3 "$REPO_AUTO/queue_schreiber_wache.py" --still 2>/dev/null || true   # 14.10.: Social-Queues — Roh-Schreiber, Reel-Waisen, verschwundene Zeilen (still wenn ok)
python3 "$REPO_AUTO/queue_struktur_wache.py" --still 2>/dev/null || true   # 19.10.: Social-Queues innerlich heil? Kopf/Pflichtspalten, Feldzahl, Spalten-Shift, offene Anführungszeichen, ID, Status-/Plattform-Wortschatz (still wenn ok; Zeile «QUEUE-STRUKTUR: …» bei Befund/unklar)
# 15.10.2026: cj_perpetual startet NUR autostart.sh (SessionStart-Hook). Hat die Secret-Wache oben ihn wegen des abgelehnten
# Schlüssels beendet, startet ihn hier derselbe Starter mit dem gültigen Wert neu — nicht im Vorrang-Fenster/Grind-Pause
# (dann bleibt die Marke für den nächsten Lauf liegen).
if [ -f /tmp/_secret_neustart_autostart ] && [ "${VORRANG:-0}" = 0 ]; then
  rm -f /tmp/_secret_neustart_autostart
  bash "$REPO/automation/autostart.sh" 2>&1 | grep -E "gestartet|abgelehnt" | head -5
fi
timeout 240 python3 "$REPO_AUTO/schaufenster_ampel.py" 2>/dev/null || echo "SCHAUFENSTER: unklar (Skript-Fehler)"   # 27.11.: GMC-Schaufenster (origin/main) — Log nur je neuem Lauf
# 04.12.2026 (Betreiber «viel besser machen alles»): ChatGPT ist die GRÖSSTE Quelle echter Besucher (653 von 1'307 Sitzungen/30 T) — Trichter und die Lücke Kasse→Kauf
# (mobil 18 % gegen 50 % der übrigen), höchstens alle 6 h neu gemessen (3 ShopifyQL-Abfragen), ⚠️ nur wenn der Verkehr einbricht. Bericht dropship/CHATGPT-KANAL.md.
[ -f "$REPO_AUTO/chatgpt_kanal_messen.py" ] && { env -u SHOPIFY_CLIENT_ID -u SHOPIFY_CLIENT_SECRET SHOPIFY_SHOP=au3j0y-hq.myshopify.com SHOPIFY_ADMIN_TOKEN="$(cat /tmp/cj_shop_token.txt 2>/dev/null | tr -d '\n')" timeout 150 python3 "$REPO_AUTO/chatgpt_kanal_messen.py" 2>/dev/null || echo "CHATGPT: unklar (Messung abgebrochen)"; }
stand_zeile STAND-NACHHER

# 💾 Snapshot-Rewind-Erkennung (25.08.2026, 4× an einem Morgen): Der Container stellt beim
# Restart einen ALTEN Disk-Snapshot her — der Baum faellt hinter origin zurueck, die
# CJ-Zahl SINKT, jeder Push waere non-fast-forward. Erkennung braucht ERST einen fetch:
# die origin-Ref des Snapshots ist selbst veraltet und meldet ohne fetch "up to date".
# 14.10.2026: nicht mehr blind ALLE Sperren löschen — der Autocommitter/git_sichern/die Sitzung arbeiten parallel.
if [ -f "$REPO_AUTO/lib/git_sperren.sh" ]; then . "$REPO_AUTO/lib/git_sperren.sh"; verwaiste_git_sperren_weg 120
else find .git -name "*.lock" -mmin +10 -delete 2>/dev/null; fi   # Rewind-Snapshot ohne Helfer: nur sicher Altes
if timeout 60 git fetch -q origin claude/luxestyle-status-tztnn1 2>/dev/null; then
  hinten=$(git rev-list --count HEAD..origin/claude/luxestyle-status-tztnn1 2>/dev/null || echo 0)
  # 13.10.2026 (Hetzner-Plan Schritt 4 + Prüfer-Nachtrag): nur unterdrücken, wenn NICHT frisch gebootet UND der Push nicht
  # hängt (ältester ungepushter Commit < 1800 s). Hängt er, heilt der alte Ablauf (repo_vorspulen) den Server-Klon wie bisher.
  up_jetzt=$(cut -d' ' -f1 /proc/uptime 2>/dev/null)
  haengt_s=$(haengt_seit)
  rw_entscheid=$(rewind_entscheid "${hinten:-0}" "$up_jetzt" "$haengt_s")
  if [ "$rw_entscheid" = unterdruecken ]; then
    echo "REWIND-ALARM aus: $hinten hinter origin, Uptime ${up_jetzt:-?} s nicht unter 1800, Push hängt nicht (${haengt_s} s) — kein Restore, der Autocommit merged"
  elif [ "$rw_entscheid" = ausloesen ]; then
    if frisch_gebootet "$up_jetzt"; then rw_grund="frisch gebootet (Uptime ${up_jetzt:-?} s)"; else rw_grund="Push hängt seit ${haengt_s} s"; fi
    echo "REWIND erkannt ($hinten hinter origin, $rw_grund) — repo_vorspulen"
    git checkout origin/claude/luxestyle-status-tztnn1 -- automation/repo_vorspulen.sh 2>/dev/null
    bash automation/repo_vorspulen.sh 2>&1 | tail -2
    # ⚠️ VORSPULEN ALLEIN REICHT NICHT (28.08.2026). Der Rewind stellt den Stand vom 24.08.
    # her, und die laufenden Motoren haben ihren Code beim START geladen — Node liest die
    # Datei genau einmal. Nach dem Vorspulen ist die DATEI aktuell, der laufende Prozess aber
    # nicht: er arbeitet weiter mit dem Snapshot-Code und sieht dabei kerngesund aus, also
    # startet ihn auch niemand neu. Belegt an `cj_kosten_backfill.mjs`: die Datei trug den
    # Ehrlichkeits-Fix vom 27.08. («Shopify blieb stumm»), im Log stand er bei 170 Zeilen
    # KEIN einziges Mal — der laufende Prozess kannte ihn nicht.
    # Deshalb: nach einem echten Rewind alle Dauerläufer abräumen und das Skript EINMAL neu
    # ausführen, damit es sie aus dem frischen Stand wieder hochfährt.
    if [ -z "$KEEPALIVE_NACH_REWIND" ]; then
      echo "  → Motoren werden aus dem frischen Stand neu gestartet"
      rm -f /tmp/_fixer_version
      ps -eo pid,args --no-headers \
        | awk '$2=="bash" && $3 ~ /fixer_keepalive\.sh$/ {print $1}' | xargs -r kill 2>/dev/null
      ps -eo pid,args --no-headers \
        | awk '$0 ~ /cj_runner|cj_queue_runner|reel_engine_runner|social_autopilot|website_hygiene_runner|fortura_img_runner|autocommit\.sh/ {print $1}' \
        | xargs -r kill 2>/dev/null
      sleep 3
      KEEPALIVE_NACH_REWIND=1 exec bash "$0"
    fi
    echo "  (Motoren wurden in diesem Lauf bereits neu gestartet)"
  fi
fi
