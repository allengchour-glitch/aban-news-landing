#!/bin/bash
# Instagram-/Facebook-Autopilot: postet in ruhiger Kadenz ein Bild und, wenn fällig, ein Reel.
#
# WARUM DIESE DATEI IM REPO LIEGT (und nicht mehr nur in /tmp):
# Am 06.06.2026 hatte schon einmal eine Session das Meta-Posting zum Laufen gebracht und es nie
# committet — mit dem Container war alles weg. Genau das ist jetzt ein zweites Mal passiert:
# `social_autopilot.sh` und `reel_engine_runner.sh` standen im Projekt-Gedächtnis als laufende
# Dauerläufer, existierten aber nur unter /tmp und sind beim Wipe verschwunden. Was nur in /tmp
# lebt, gilt als verloren, nicht als vorhanden.
#
# ⚠️ ZWEITE LEHRE (11.08.2026): Ein `pgrep -f social_autopilot` innerhalb eines Shell-Aufrufs,
# der das Wort selbst enthält, findet die EIGENE Kommandozeile und meldet fröhlich «läuft» —
# auch wenn die Datei gar nicht existiert. Genau so galt dieser Autopilot einen halben Tag lang
# als gesund. Wer Prozesse prüft, nimmt `ps -eo args | grep …` oder achtet darauf, dass das
# Suchmuster nicht im eigenen Aufruf steht.
#
# ⚠️ DRITTE LEHRE: Ein abgelaufenes Meta-Token sieht aus wie Ruhe. Die Poster brechen still ab,
# das Log bleibt leer, und niemand merkt, dass seit Tagen nichts mehr erscheint. Deshalb wird das
# Token bei JEDER Runde zuerst geprüft und der Zustand nach /tmp/meta_token_status geschrieben.
#
# Alle Doppelpost-Wachen bleiben unangetastet: Sperre, Anspruch und Live-Abgleich stecken in
# post_guard.mjs bzw. meta_reel_post.mjs. Dieses Skript entscheidet nur, WANN etwas ansteht.
set -u
cd "$(dirname "$0")/.." || exit 1
NODE=/opt/node22/bin/node
BILD_ABSTAND=${BILD_ABSTAND:-21600}      # 6 h zwischen zwei Bildposts
REEL_ABSTAND=${REEL_ABSTAND:-43200}      # 12 h (13.10.2026, Betreiber «youtube sind super, pushe mehr»: IG-Reels Median 32 Aufrufe/14 T, FB-Reels 11, YouTube 183 — ein Reel-Platz wandert zu YouTube, der Reel-Vorrat (24 fertig, Nachschub 2–5/Tag) bleibt gleich belastet); davor 8 h (Betreiber 22.09.: «täglich mehrmals überall»; vorher 48 h)
KARUSSELL_ABSTAND=${KARUSSELL_ABSTAND:-86400}   # 23.09.: 1 Instagram-Karussell je Tag (Betreiber «insta karusell brauchen»), FB-Album dazu
TIKTOK_ABSTAND=${TIKTOK_ABSTAND:-21600}   # 6 h (06.10.2026, Betreiber «ja mach alles gratis sachen» auf «Pinterest zurück, frei werdende Posts auf TikTok am Abend»: 90 T TikTok Median 280 Aufrufe/Post, Pinterest 1); davor 8 h (27.09.2026, Betreiber «du bist metricool master … analysiert was am besten ist»: TikTok Median 272 Aufrufe/Post = bester Kanal; vorher 12 h)
# 23.09.2026 «metricool maximal nutzen»: YouTube Shorts und Pinterest ueber denselben Metricool-Zugang.
YOUTUBE_ABSTAND=${YOUTUBE_ABSTAND:-28800} # 8 h (13.10.2026, Betreiber «youtube sind super, pushe mehr»; GEMESSEN Metricool 14 T: 23 Shorts, Median 183 Aufrufe, Summe 6'409 = Platz 2 hinter TikTok 270); davor 12 h. Eigenes Reel je Post, Bestzeit-Planung
PINTEREST_ABSTAND=${PINTEREST_ABSTAND:-172800}  # 48 h (06.10.2026: 176 Pins in 90 T, Median 1 Aufruf/Pin → Kraft zu TikTok); davor 24 h (27.09.2026: 44 Pins in 30 T = 55 Impressionen, 0 Klicks, 0 Merken → 1/Tag als Drossel-Test; vorher 6 h)
MARKE_YOUTUBE=/tmp/_autopilot_letztes_youtube
MARKE_PINTEREST=/tmp/_autopilot_letzter_pin
LERN_ABSTAND=${LERN_ABSTAND:-21600}       # alle 6 h: Instagram-Zahlen lesen, Gewichte fuer Hooks/Themen schreiben
NACHSCHUB_ABSTAND=${NACHSCHUB_ABSTAND:-43200}  # alle 12 h: Bild-Queue mit neuen Produkten auffuellen, wenn < 12 ready
MARKE_LERN=/tmp/_autopilot_letztes_lernen
MARKE_NACHSCHUB=/tmp/_autopilot_letzter_nachschub
MARKE_TIKTOK=/tmp/_autopilot_letztes_tiktok
MARKE_KARUSSELL=/tmp/_autopilot_letztes_karussell
MARKE_BILD=/tmp/_autopilot_letztes_bild
MARKE_REEL=/tmp/_autopilot_letztes_reel
STORY_ABSTAND=${STORY_ABSTAND:-28800}    # 30.09.2026 Betreiber «reels stories etc auch machen»: letzte Story war am 11.06. → 1 Story je 8 h (IG+FB)
MARKE_STORY=/tmp/_autopilot_letzte_story

exec 9>/tmp/social_autopilot.lock
# ⚠️ `9>&-` ist KEIN Beiwerk (29.08.2026). `exec 9>lock` wird an JEDES Kind vererbt —
# auch an `sleep`. Stirbt die Schleife, haelt der verwaiste sleep die flock-Sperre bis
# zu zwei Stunden weiter, und jeder Neustart beendet sich mit «laeuft bereits», waehrend
# der Motor in Wahrheit still steht. Live nachgewiesen: /tmp/social_autopilot.lock wurde
# von `sleep 900` (PID 2193) gehalten, /tmp/website_hygiene.lock von `sleep 7200`.
flock -n 9 || { echo "$(date -u +%H:%M) Autopilot läuft bereits — dieser Start endet."; exit 0; }

# 18.10.2026 (Betreiber «pushe metricool 7 tage voraus»): Deckt der Planer ein Format schon bis später ab (automation/social_vorlauf.py
# schreibt «Marke<TAB>bis-ISO» nach dropship/_vorlauf_drossel.tsv), postet der Autopilot es bis dahin NICHT selbst — sonst käme zu den
# 7 Tagen Vorlauf noch die alte 6-/8-/12-h-Kadenz obendrauf (doppelte Takte, Planlimit 700/Monat). Datei fehlt oder «bis» ist vorbei =
# altes Verhalten (fail-open: fällt der Treiber aus, übernimmt der Autopilot nach dem letzten gedeckten Slot von selbst).
DROSSEL=dropship/_vorlauf_drossel.tsv
faellig() {                              # $1 = Markendatei, $2 = Mindestabstand in Sekunden
  if [ -s "$DROSSEL" ]; then
    local bis b
    bis=$(awk -F'\t' -v m="$1" '$1==m{print $2}' "$DROSSEL" | tail -1)
    if [ -n "$bis" ]; then b=$(date -u -d "$bis" +%s 2>/dev/null || echo 0); [ "$b" -gt "$(date +%s)" ] && return 1; fi
  fi
  [ -f "$1" ] || return 0
  [ $(( $(date +%s) - $(stat -c %Y "$1") )) -ge "$2" ]
}

# 01.12.2026 (Betreiber «keine Bild-Beiträge und keine Bild-Storys mehr, nur Videos … sonst legt sie morgen wieder Bild-Beiträge an»):
# dropship/_social_formate_aus.txt (eine Zeile je Format: «bild», «story_bild»). Gilt AUCH in den Postern selbst (lib/social_formate.mjs) und im
# Vorlauf-Planer — hier wird nur das Anstossen gespart (kein Bau von Story-Karten, keine Jury-Aufrufe, kein Log-Rauschen alle 15 Minuten).
# Karussells (ig_karussell_post.mjs), Reels/Videos und Pinterest-Pins bleiben an.
format_aus() { grep -qixE "[[:space:]]*$1[[:space:]]*" "${SOCIAL_FORMATE_DATEI:-dropship/_social_formate_aus.txt}" 2>/dev/null; }

while true; do
  # 23.09.2026: Ein kaputter Meta-Token stoppt NUR Instagram/Facebook. Vorher beendete er mit `continue` den ganzen
  # Durchlauf — TikTok, YouTube und Pinterest (Metricool, eigener Zugang) waeren mit dem Meta-Datenzugang (05.10.) still mitgestorben.
  META_OK=1
  TOKEN=$(cat /tmp/meta_page_token 2>/dev/null)
  if [ -z "$TOKEN" ]; then
    echo "kein-token" > /tmp/meta_token_status
    echo "$(date -u +%H:%M) ⚠️ /tmp/meta_page_token fehlt — Instagram/Facebook pausieren (Metricool-Kanäle laufen weiter)."
    META_OK=0
  else
    ANTWORT=$(curl -s --max-time 20 \
      "https://graph.facebook.com/v21.0/me?fields=id&access_token=$TOKEN")
    if printf '%s' "$ANTWORT" | grep -q '"error"'; then
      echo "abgelaufen" > /tmp/meta_token_status
      # Laut und mit Grund — ein stiller Abbruch wäre von «nichts zu posten» nicht zu unterscheiden.
      echo "$(date -u +%H:%M) ⚠️ Meta-Token ungültig: $(printf '%s' "$ANTWORT" | head -c 160)"
      echo "$(date -u +%H:%M)    → neues Nutzer-Token nötig; Instagram/Facebook pausieren, Metricool-Kanäle laufen weiter."
      META_OK=0
    else
      # 27.09.2026 (Betreiber «meta brauch nicht habe ja metricool»): der Datenzugang endet 05.10. und wird nicht erneuert.
      # Danach antwortet /me evtl. weiter ohne Fehler, Posten scheitert aber → ab Ablauf gilt Meta als aus, Metricool uebernimmt.
      ENDE=$(curl -s --max-time 20 "https://graph.facebook.com/v21.0/debug_token?input_token=$TOKEN&access_token=$TOKEN" \
        | python3 -c "import sys,json;print(int((json.load(sys.stdin).get('data') or {}).get('data_access_expires_at') or 0))" 2>/dev/null || echo 0)
      if [ "${ENDE:-0}" -gt 0 ] && [ "$ENDE" -le "$(date +%s)" ]; then
        echo "datenzugang-abgelaufen" > /tmp/meta_token_status
        META_OK=0
      else
        echo "gueltig $(date -u +%FT%TZ)" > /tmp/meta_token_status
      fi
    fi
  fi

  # 27.09.2026: Nachschub braucht nur den Shop-Token, nicht Meta — vor die Weiche gezogen, damit die Bild-Queue
  # auch auf dem Metricool-Weg Stoff bekommt.
  # NACHSCHUB (22.09.): Bild-Queue aus neuen Produkten (nie gepostet), damit «mehrmals taeglich» Stoff hat
  if faellig "$MARKE_NACHSCHUB" "$NACHSCHUB_ABSTAND"; then
    READY=$(awk -F',' 'NR>1 && $0 ~ /,ready,/' social/posts_image.csv | wc -l)
    if [ "$READY" -lt 12 ]; then
      SHOPIFY_SHOP=au3j0y-hq.myshopify.com SHOPIFY_ADMIN_TOKEN="$(cat /tmp/cj_shop_token.txt 2>/dev/null)" QUEUE_MAX=6 $NODE automation/queue_new_products.mjs || echo "$(date -u +%H:%M) Nachschub fehlgeschlagen"
    fi
    touch "$MARKE_NACHSCHUB"
  fi
  # 25.09.2026 «herbstsachen auf sozial pushen»: Saison-Nachschub unabhaengig vom Gesamtvorrat — liegen weniger als 4
  # wartende Bild-Posts mit Vorrang-Handle (dropship/_social_vorrang.txt) in der Queue, werden bis 4 Herbstartikel eingereiht.
  # Der Poster zieht sie vor (post_guard.nachVorrang); die Kadenz (BILD_ABSTAND) bleibt dieselbe.
  if [ -s dropship/_social_vorrang.txt ] && faellig "$MARKE_NACHSCHUB.saison" "$NACHSCHUB_ABSTAND"; then
    VR=$(python3 -c "import csv;h={l.split('\t')[0] for l in open('dropship/_social_vorrang.txt') if l.strip()};print(sum(1 for r in csv.DictReader(open('social/posts_image.csv',encoding='utf-8')) if r.get('status')=='ready' and ((r.get('id') or '') in h or any('/products/'+x in (r.get('caption') or '') for x in h))))" 2>/dev/null || echo 99)
    if [ "$VR" -lt 4 ]; then
      SHOPIFY_SHOP=au3j0y-hq.myshopify.com SHOPIFY_ADMIN_TOKEN="$(cat /tmp/cj_shop_token.txt 2>/dev/null)" VORRANG_TAG=herbst-2026 QUEUE_MAX=$((4 - VR)) $NODE automation/queue_new_products.mjs || echo "$(date -u +%H:%M) Saison-Nachschub fehlgeschlagen"
    fi
    touch "$MARKE_NACHSCHUB.saison"
  fi
  # 28.09.2026 (Betreiber «alles andere weiter pushen bis einkauf kommt»; dropship/KASSE-ABBRUCH-2026-09-28.md): 9 Kassen-Sitzungen,
  # 1 Kauf — CJ-Lieferzeit 2–4 Wochen. CH-Lager-Ware (1–2 Werktage) lag in 0 von 32 Reels und kaum in Bild-Posts. Liegen weniger als 4
  # wartende Bild-Posts mit «Schweizer Lager» in der Caption, werden bis 4 CH-Lager-Artikel eingereiht (Kadenz unverändert).
  # 13.10.2026: nur Ware MIT Tag profil-ch-lager (im Versandprofil «CH-Lager» → Kasse P1D + 1–2 WT); ohne das Zeichen rechnet die
  # Kasse noch 10–20 WT (Stufe 1/2, Google-Kanal) — «in 1–2 Werktagen» war für keinen Artikel mehr wahr (Kasse 2–3 WT).
  if faellig "$MARKE_NACHSCHUB.chlager" "$NACHSCHUB_ABSTAND"; then
    CHL=$(python3 -c "import csv;print(sum(1 for r in csv.DictReader(open('social/posts_image.csv',encoding='utf-8')) if r.get('status')=='ready' and 'Schweizer Lager' in (r.get('caption') or '')))" 2>/dev/null || echo 99)
    if [ "$CHL" -lt 4 ]; then
      SHOPIFY_SHOP=au3j0y-hq.myshopify.com SHOPIFY_ADMIN_TOKEN="$(cat /tmp/cj_shop_token.txt 2>/dev/null)" VORRANG_TAG=profil-ch-lager SAISON_ZEILE='🇨🇭 Ab Schweizer Lager – meist in 2–3 Werktagen bei dir' QUEUE_MAX=$((4 - CHL)) $NODE automation/queue_new_products.mjs || echo "$(date -u +%H:%M) CH-Lager-Nachschub fehlgeschlagen"
    fi
    touch "$MARKE_NACHSCHUB.chlager"
  fi
  # LERNEN (22.09.; 09.10.: aus dem Meta-Zweig herausgezogen — seit dem Meta-Ablauf 05.10. lief es 4 Tage gar nicht).
  # Liest Instagram (Graph oder Metricool), TikTok, Pinterest, Facebook-Reels, YouTube → social/_lernen.json + Bericht.
  if faellig "$MARKE_LERN" "$LERN_ABSTAND"; then
    $NODE automation/social_lernen.mjs && touch "$MARKE_LERN" || echo "$(date -u +%H:%M) Lernen fehlgeschlagen"
  fi
  if [ "$META_OK" = 1 ]; then
    export IG_USER_ID="$(cat /tmp/meta_ig_id 2>/dev/null)"
    export FB_PAGE_ID="${FB_PAGE_ID:-1049840534888592}"
    export META_ACCESS_TOKEN="$TOKEN"
    export IG_ACCESS_TOKEN="$TOKEN"
    export FB_PAGE_ACCESS_TOKEN="$TOKEN"
    export SKIP_THREADS=1                  # Threads bleibt aus, bis dort Publikum da ist.

    if ! format_aus bild && faellig "$MARKE_BILD" "$BILD_ABSTAND"; then
      echo "$(date -u +%H:%M) Bildpost fällig"
      MAX_PER_RUN=1 $NODE automation/social-autopost-meta.mjs; rc=$?
      if [ $rc -eq 0 ]; then touch "$MARKE_BILD"
      elif [ $rc -eq 3 ]; then echo "$(date -u +%H:%M) Bildpost übersprungen (Jury/Sperren, Marke bleibt alt, nächster Lauf versucht erneut)"
      else echo "$(date -u +%H:%M) Bildpost fehlgeschlagen (Marke bleibt alt, nächster Lauf versucht erneut)"; fi
    fi

    # STORY (30.09.2026): Karte 1080×1920 aus einem nie geposteten Produkt (story_bauen.py: Jury Pflicht, Produkt-Ledger,
    # git_sichern), dann story-autopost-meta.mjs (IG-Story + FB-Foto-Story, post_guard-Ledger). Stories haben per API
    # weder Link noch Caption — Marke, Preis und luxestyle.ch stehen im Bild.
    if ! format_aus story_bild && faellig "$MARKE_STORY" "$STORY_ABSTAND"; then
      echo "$(date -u +%H:%M) Story fällig"
      SREADY=$(python3 -c "import csv;print(sum(1 for r in csv.DictReader(open('social/story_queue.csv',encoding='utf-8')) if r.get('status')=='ready'))" 2>/dev/null || echo 0)
      [ "$SREADY" -lt 1 ] && { SCHARF=1 N=1 timeout 900 python3 automation/story_bauen.py | grep -E '✅|⛔|FERTIG|Kandidaten' || true; }
      SREADY=$(python3 -c "import csv;print(sum(1 for r in csv.DictReader(open('social/story_queue.csv',encoding='utf-8')) if r.get('status')=='ready'))" 2>/dev/null || echo 0)
      if [ "$SREADY" -lt 1 ]; then
        echo "$(date -u +%H:%M) ⚠️ Story: keine gebaut (Kandidaten/Jury) — Marke bleibt alt, nächster Lauf versucht erneut"
      elif MAX_PER_RUN=1 $NODE automation/story-autopost-meta.mjs; then touch "$MARKE_STORY"
      else echo "$(date -u +%H:%M) Story fehlgeschlagen (Marke bleibt alt, nächster Lauf versucht erneut)"; fi
    fi

    if faellig "$MARKE_REEL" "$REEL_ABSTAND"; then
      echo "$(date -u +%H:%M) Reel fällig"
      # MIN_GAP_H: der Poster hat intern 48 h Abstand (Juli, «weniger aber besser»); seit 22.09. gilt die Kadenz hier (REEL_ABSTAND)
      MIN_GAP_H=6 $NODE automation/meta_reel_post.mjs; RC=$?
      # 23.09.: Exit 3 = Kandidat quittiert/uebersprungen, KEIN Post → Marke bleibt alt, naechster Durchlauf (15 min) versucht den naechsten.
      if [ "$RC" = 0 ]; then touch "$MARKE_REEL"
      elif [ "$RC" = 3 ]; then echo "$(date -u +%H:%M) Reel: Kandidat uebersprungen — naechster Versuch im naechsten Durchlauf"
      else echo "$(date -u +%H:%M) Reel-Post fehlgeschlagen (Exit $RC)"; fi
    fi

    # Instagram-Karussell (23.09.2026): ein Slide-Set (4:5) aus social/ig_karussell.csv als IG-Karussell + FB-Album.
    if faellig "$MARKE_KARUSSELL" "$KARUSSELL_ABSTAND"; then
      echo "$(date -u +%H:%M) Karussell faellig (Instagram)"
      $NODE automation/ig_karussell_post.mjs; RCK=$?
      if [ "$RCK" = 0 ]; then
        touch "$MARKE_KARUSSELL"
      elif [ "$RCK" = 3 ]; then
        # 02.12.2026: kein Karussell gepostet, nur weil die Bild-URL (raw.githubusercontent) noch nicht abrufbar war → NICHT 24 h warten, in 2 h erneut
        touch -d '22 hours ago' "$MARKE_KARUSSELL"
        echo "$(date -u +%H:%M) Karussell: Bilder noch nicht abrufbar — Wiederholung in 2 h"
      else
        echo "$(date -u +%H:%M) Karussell-Post fehlgeschlagen (Marke bleibt alt)"
      fi
    fi

  else
    # 27.09.2026 (Betreiber «metricool push über sozial»): ohne Meta-Token lag Instagram/Facebook 37 h still, obwohl beide
    # in Metricool verbunden sind. Dann plant Metricool das Reel auf IG + FB — gleiche Marke, gleicher Abstand (8 h),
    # gleiche Wachen (Lock, Ledger, kaufbar, Preis).
    if { [ -n "${METRICOOL_USER_TOKEN:-}" ] || [ -s /tmp/metricool.env ]; } && faellig "$MARKE_REEL" "$REEL_ABSTAND"; then
      echo "$(date -u +%H:%M) Reel faellig (Metricool, Instagram + Facebook — Meta-Token fehlt)"
      NETZ=instagram $NODE automation/metricool_tiktok_post.mjs; RC=$?
      if [ "$RC" = 0 ]; then touch "$MARKE_REEL"
      elif [ "$RC" = 3 ]; then echo "$(date -u +%H:%M) Reel (Metricool): Kandidat uebersprungen — naechster Versuch im naechsten Durchlauf"
      else echo "$(date -u +%H:%M) Reel (Metricool) fehlgeschlagen (Exit $RC, Marke bleibt alt)"; fi
    fi
    # 27.09.2026: Bildpost + Karussell ebenfalls ueber Metricool (gleiche Poster, gleiche Wachen, Weg per WEG=metricool).
    if { [ -n "${METRICOOL_USER_TOKEN:-}" ] || [ -s /tmp/metricool.env ]; }; then
      if ! format_aus bild && faellig "$MARKE_BILD" "$BILD_ABSTAND"; then
        echo "$(date -u +%H:%M) Bildpost faellig (Metricool, Instagram + Facebook)"
        if WEG=metricool MAX_PER_RUN=1 $NODE automation/social-autopost-meta.mjs; then touch "$MARKE_BILD"
        else echo "$(date -u +%H:%M) Bildpost (Metricool) fehlgeschlagen (Marke bleibt alt)"; fi
      fi
      # 30.09.2026: Stories auch ohne Meta (Datenzugang endet 05.10.) — story-autopost-meta.mjs WEG=metricool plant
      # instagramData/facebookData type STORY (Entwurf-Test 30.09.: beide als STORY angelegt, gelöscht).
      if ! format_aus story_bild && faellig "$MARKE_STORY" "$STORY_ABSTAND"; then
        echo "$(date -u +%H:%M) Story faellig (Metricool, Instagram + Facebook)"
        SREADY=$(python3 -c "import csv;print(sum(1 for r in csv.DictReader(open('social/story_queue.csv',encoding='utf-8')) if r.get('status')=='ready'))" 2>/dev/null || echo 0)
        [ "$SREADY" -lt 1 ] && { SCHARF=1 N=1 timeout 900 python3 automation/story_bauen.py | grep -E '✅|⛔|FERTIG|Kandidaten' || true; }
        SREADY=$(python3 -c "import csv;print(sum(1 for r in csv.DictReader(open('social/story_queue.csv',encoding='utf-8')) if r.get('status')=='ready'))" 2>/dev/null || echo 0)
        if [ "$SREADY" -lt 1 ]; then echo "$(date -u +%H:%M) ⚠️ Story (Metricool): keine gebaut — Marke bleibt alt"
        elif WEG=metricool MAX_PER_RUN=1 $NODE automation/story-autopost-meta.mjs; then touch "$MARKE_STORY"
        else echo "$(date -u +%H:%M) Story (Metricool) fehlgeschlagen (Marke bleibt alt)"; fi
      fi
      if faellig "$MARKE_KARUSSELL" "$KARUSSELL_ABSTAND"; then
        echo "$(date -u +%H:%M) Karussell faellig (Metricool, Instagram + Facebook)"
        WEG=metricool $NODE automation/ig_karussell_post.mjs; RCK=$?
        if [ "$RCK" = 0 ]; then touch "$MARKE_KARUSSELL"
        elif [ "$RCK" = 3 ]; then touch -d '22 hours ago' "$MARKE_KARUSSELL"; echo "$(date -u +%H:%M) Karussell (Metricool): Bilder noch nicht abrufbar — Wiederholung in 2 h"
        else echo "$(date -u +%H:%M) Karussell (Metricool) fehlgeschlagen (Marke bleibt alt)"; fi
      fi
    fi
  fi   # META_OK

  # 09.10.2026 (Betreiber «fb, zeige weniger asiaten»): neue ready-Reels auf Gesichter messen (gleich wessen — keine Einordnung
  # nach Herkunft); der Reel-Poster stellt Model-Clips für Instagram+Facebook hinten an (data/kanal_formate.json → reel_gesicht).
  if faellig /tmp/_autopilot_reel_gesicht 21600; then
    timeout 1200 python3 automation/reel_gesicht.py --max 40 2>&1 | grep -E '^REEL-GESICHT' || true
    touch /tmp/_autopilot_reel_gesicht
  fi
  # 23.09.: Nachmessen — «posted-tiktok» heisst nur GEPLANT; der Planer sagt, ob es veroeffentlicht wurde.
  if { [ -n "${METRICOOL_USER_TOKEN:-}" ] || [ -s /tmp/metricool.env ]; } && faellig /tmp/_autopilot_letztes_tiktok_pruefen 7200; then
    PRUEFEN=1 $NODE automation/metricool_tiktok_post.mjs || echo "$(date -u +%H:%M) TikTok-Pruefung: Fehler gemeldet (siehe reels_seed.csv tiktok-fehler)"
    touch /tmp/_autopilot_letztes_tiktok_pruefen
  fi

  # 06.10.2026: IG/FB laufen seit dem Meta-Ablauf (05.10.) über Metricool — «posted» heisst nur GEPLANT. Nachmessen wie bei
  # TikTok: PUBLISHED → URL ins Ledger, IG-ERROR → EIN neuer Versuch nur auf IG (Produkt muss ACTIVE sein), danach «ig-fehler».
  if { [ -n "${METRICOOL_USER_TOKEN:-}" ] || [ -s /tmp/metricool.env ]; } && faellig /tmp/_autopilot_letztes_ig_pruefen 7200; then
    for L in social/posts_image.csv social/ig_karussell.csv; do
      CSV=$L $NODE automation/metricool_ledger_pruefen.mjs || echo "$(date -u +%H:%M) IG-Pruefung $L: Fehler gemeldet (status ig-fehler)"
    done
    touch /tmp/_autopilot_letztes_ig_pruefen
  fi

  # TikTok ueber Metricool (22.09.2026): nur wenn ein Token da ist (Env oder /tmp/metricool.env);
  # ein eigenes, nie gepostetes Reel je Tag; Guards im Poster (Lock, Ledger, ACTIVE).
  if { [ -n "${METRICOOL_USER_TOKEN:-}" ] || [ -s /tmp/metricool.env ]; } && faellig "$MARKE_TIKTOK" "$TIKTOK_ABSTAND"; then
    echo "$(date -u +%H:%M) TikTok-Post faellig (Metricool)"
    # 23.09.: DIREKTLINK_TEXT=1 — TikTok-Profil hat keinen Bio-Link (erst ab 1'000 Followern), «(Link in Bio)» war falsch.
    # 15.12.2026 (Musik-Workflow wf_bdcd1a27-68b): Trendton (Commercial Music Library, lib/tt_trend.mjs) griff seit 19.10. nur 1×, weil TT_TREND=1
    # nur der Vorlauf-Planer setzte. Jetzt auch hier, wenn dropship/_tt_trend_modus.txt mit «an» beginnt (Wache --musik-pruefen nimmt zurück).
    TT_ENV=0; case "$(head -c 2 dropship/_tt_trend_modus.txt 2>/dev/null)" in an) TT_ENV=1;; esac
    TT_TREND=$TT_ENV DIREKTLINK_TEXT=1 $NODE automation/metricool_tiktok_post.mjs; RC=$?
    # 26.09.2026: Exit 3 = Kandidat quittiert/uebersprungen (Preis veraltet, Produkt nicht kaufbar), KEIN Post → Marke bleibt
    # alt, der naechste Durchlauf versucht den naechsten Kandidaten. Vorher gab der Poster 0 zurueck und der Termin war 12 h weg.
    if [ "$RC" = 0 ]; then touch "$MARKE_TIKTOK"
    elif [ "$RC" = 3 ]; then echo "$(date -u +%H:%M) TikTok: Kandidat uebersprungen — naechster Versuch im naechsten Durchlauf"
    else echo "$(date -u +%H:%M) TikTok-Post fehlgeschlagen (Marke bleibt alt)"
    fi
  fi
  # 06.10.2026 TikTok-ABENDPOST: social_lernen misst «tiktok 21–24» Gewicht 2.17 (Median ×8, n=5) — bester Zeitraum aller Kanäle.
  # Einmal je Tag zwischen 19 und 21 Uhr Schweizer Zeit ein Post mit Bestzeit-Fenster 2 h (→ landet 21–23 Uhr). Zählt als
  # regulärer TikTok-Post (Marke wird neu gesetzt), damit nicht kurz danach der 6-h-Takt einen zweiten nachschiebt.
  ZH_H=$(TZ=Europe/Zurich date +%H)
  if { [ -n "${METRICOOL_USER_TOKEN:-}" ] || [ -s /tmp/metricool.env ]; } && [ "$ZH_H" -ge 19 ] && [ "$ZH_H" -lt 21 ] \
     && [ ! -f "/tmp/_autopilot_tiktok_abend_$(TZ=Europe/Zurich date +%F)" ] && faellig "$MARKE_TIKTOK" 7200; then
    echo "$(date -u +%H:%M) TikTok-Abendpost faellig (Metricool, Ziel 21–23 Uhr)"
    VORLAUF_MIN=$(( (21 - 10#$ZH_H) * 60 - 10#$(TZ=Europe/Zurich date +%M) + 5 )) FENSTER_H=2 TT_TREND=$( case "$(head -c 2 dropship/_tt_trend_modus.txt 2>/dev/null)" in an) echo 1;; *) echo 0;; esac ) DIREKTLINK_TEXT=1 $NODE automation/metricool_tiktok_post.mjs; RC=$?
    if [ "$RC" = 0 ]; then touch "$MARKE_TIKTOK" "/tmp/_autopilot_tiktok_abend_$(TZ=Europe/Zurich date +%F)"
    elif [ "$RC" = 3 ]; then echo "$(date -u +%H:%M) TikTok-Abend: Kandidat uebersprungen — naechster Versuch im naechsten Durchlauf"
    else echo "$(date -u +%H:%M) TikTok-Abendpost fehlgeschlagen"; fi
  fi
  # YouTube Shorts ueber Metricool (23.09.): gleicher Poster, NETZ=youtube; Nachmessen wie bei TikTok.
  if { [ -n "${METRICOOL_USER_TOKEN:-}" ] || [ -s /tmp/metricool.env ]; }; then
    if faellig /tmp/_autopilot_letztes_youtube_pruefen 7200; then
      NETZ=youtube PRUEFEN=1 $NODE automation/metricool_tiktok_post.mjs || echo "$(date -u +%H:%M) YouTube-Pruefung: Fehler gemeldet (reels_seed.csv youtube-fehler)"
      touch /tmp/_autopilot_letztes_youtube_pruefen
    fi
    if faellig "$MARKE_YOUTUBE" "$YOUTUBE_ABSTAND"; then
      echo "$(date -u +%H:%M) YouTube-Short faellig (Metricool)"
      NETZ=youtube DIREKTLINK_TEXT=1 $NODE automation/metricool_tiktok_post.mjs; RC=$?   # 3 = uebersprungen (s. TikTok)
      if [ "$RC" = 0 ]; then touch "$MARKE_YOUTUBE"
      elif [ "$RC" = 3 ]; then echo "$(date -u +%H:%M) YouTube: Kandidat uebersprungen — naechster Versuch im naechsten Durchlauf"
      else echo "$(date -u +%H:%M) YouTube-Post fehlgeschlagen (Marke bleibt alt)"; fi
    fi
    # 12.10.2026: Exit 3 = «kein Kandidat» (Jury lehnte alle ab) → Marke bleibt alt, neuer Versuch nach 2 h statt 48 h Stille.
    if faellig "$MARKE_PINTEREST" "$PINTEREST_ABSTAND" && faellig /tmp/_autopilot_pin_retry 7200; then
      echo "$(date -u +%H:%M) Pinterest-Pin faellig (Metricool)"
      $NODE automation/metricool_pinterest_pin.mjs; RC=$?
      if [ "$RC" = 0 ]; then touch "$MARKE_PINTEREST"
      elif [ "$RC" = 3 ]; then touch /tmp/_autopilot_pin_retry; echo "$(date -u +%H:%M) Pinterest: kein Kandidat — neuer Versuch in 2 h (Marke bleibt alt)"
      else echo "$(date -u +%H:%M) Pin fehlgeschlagen (Marke bleibt alt)"; fi
    fi
  fi
  # 23.09.2026 (Betreiber «direktlinks kommentieren bei jedem post»): Facebook-Posts/Reels der letzten 2 Tage
  # bekommen einen Seiten-Kommentar mit dem Produkt-Direktlink (nur Facebook ist klickbar; IG/TikTok/Shorts nicht).
  if [ "$META_OK" = 1 ] && faellig /tmp/_autopilot_letzter_fb_link 1800; then
    $NODE automation/fb_link_kommentar.mjs 2>&1 | grep -E "FERTIG|✗|⛔" || true
    touch /tmp/_autopilot_letzter_fb_link
  fi
  # 18.10.2026 (Betreiber «verbessere kommentare antwort»): alle 3 h Kommentare unter IG/FB aufräumen — Bots verbergen (nie
  # beantworten), echte Fragen kurz und belegt beantworten (automation/social-comment-reply.mjs, DRY_RUN=1 zum Testen).
  # (nicht an META_OK gebunden: seit dem Datenzugang-Ablauf 05.10. steht META_OK=0, Lesen/Verbergen/Antworten unter eigenen Posts geht trotzdem — 18.10. gemessen)
  if [ -s /tmp/meta_page_token ] && faellig /tmp/_autopilot_letzte_kommentare 10800; then
    $NODE automation/social-comment-reply.mjs 2>&1 | grep -E "KOMMENTARE|^  !" || true
    touch /tmp/_autopilot_letzte_kommentare
  fi
  # 18.10.2026 (Betreiber «pushe metricool 7 tage voraus bis sonntag 22.00 uhr»): Slots bis zum Fensterende füllen — Treiber startet die
  # bestehenden Poster je Slot mit PUBLISH_AT (alle Wachen bleiben). Neustartfest (Plan dropship/_vorlauf_plan.json), höchstens 38 min
  # je Runde; der Prüfer zieht Posts zurück, deren Produkt weg/Preis geändert/Pause ist (alle 2 h). Stopp-Datei: nichts planen.
  # 18.10. (Prüfung): `9>&-` an beiden Aufrufen — sonst hält ein toter Autopilot die flock-Sperre bis zu 45 min über das Kind. Unter STOPP wird nichts
  # NEU geplant, aber der Prüfer läuft weiter und zieht die schon vorausgeplanten Posts zurück (vorher unerreichbar: Metricool hätte sie gesendet).
  if { [ -n "${METRICOOL_USER_TOKEN:-}" ] || [ -s /tmp/metricool.env ]; }; then
    if [ ! -f dropship/_SOCIAL_STOPP ]; then
      SCHARF=1 timeout 2700 python3 automation/social_vorlauf.py --plan --max-min 38 9>&- 2>&1 | grep -E '✅|⛔|HALT|Lauf:|Slots:|STOPP|Zeitbudget|ruht|Traceback|Error' | tail -10 || true
    fi
    # 18.10.2026 TikTok-Trendton: veröffentlichte Posts mit Musik prüfen (Videoseite: music.original muss false sein); bei Fehlschlag stellt die Wache den Modus auf «aus».
    if faellig /tmp/_autopilot_letzte_tt_musik 21600; then
      SCHARF=1 timeout 300 python3 automation/metricool_planer_wache.py --musik-pruefen 9>&- 2>&1 | grep -E 'TIKTOK-MUSIK|✗' | tail -4 || true
      touch /tmp/_autopilot_letzte_tt_musik
    fi
    if [ -f dropship/_SOCIAL_STOPP ] || faellig /tmp/_autopilot_letzter_vorlauf_pruefer 7200; then
      SCHARF=1 timeout 600 python3 automation/social_vorlauf.py --pruefen 9>&- 2>&1 | tail -8 || true
      touch /tmp/_autopilot_letzter_vorlauf_pruefer
    fi
  fi
  sleep 900 9>&-
done
