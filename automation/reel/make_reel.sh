#!/bin/bash
# make_reel.sh <src.mp4> <out.mp4> "<Titel Zeile 1>" "<Titel Zeile 2>" "<Preis>" "<Hook>" <musik>   (v2, 22.09.2026)
# Rueckwaerts-kompatibel: 5 Argumente = alte Form <src> <out> "<Titel>" "<Preis>" <musik>.
#
# ⚠️ Die statische ffmpeg-Fassung im Container hat KEIN drawtext (gemessen 22.09.). Text kommt deshalb
# 05.10.: GROSS (Betreiber «mann sieht die bilder und videos sehr klein»; gemessen 3 Reels: Video = 23-32 % der Flaeche).
# Hochformat (> 1,3) jetzt VOLLBILD 1080×1920 (Ebenen liegen darueber wie bei nativen Reels); quadratisch/leicht hoch
# 970 hoch im Band 200-1170 (Unterkante = Infofeld); quer 860 hoch, mittig auf 1080 beschnitten (16:9 behaelt 71 % der Breite).
# 28.09.: BAND 390-1170 (780 hoch) statt 600-1180 (Betreiber-Screenshot TikTok «das video ist sehr klein?»: ein 9:16-Lederrucksack
# stand 326×580 px = 9 % der Flaeche). Quer/quadratisch: volle Breite 1080; Hochformat bis 1,3: 780 hoch; steiler (9:16): 600 breit,
# mittig auf 780 beschnitten (73 % der Hoehe bleiben) → 600×780 = 2,5× Flaeche. Der Hook (400-600, nur 0-3,2 s) liegt halbdurchsichtig
# ueber dem oberen Videorand — wie bei nativen Reels. Frueher (23.09.): Das scharfe Video sass im Band 600-1180 (unter Kopf+Hook, ueber dem Fussfeld 1170-1440): Querformat
# 1000 breit, quadratische/hochformatige Quellen auf 580 px Hoehe eingepasst (Probe: ein quadratisches CJ-Video
# blieb zentriert und ragte ins Fussfeld). TikToks Caption deckt die unteren ~480 px, die Suchleiste die oberen ~200.
# als PNG-Ebenen aus overlay.py (PIL) und wird per `overlay` eingeblendet: Info-Ebene (Marke,
# Titel, Preis, Fusszeile; ab INFO_AB), HOOK-Ebene (0-3,2 s) und Schlusskarte (letzte SCHLUSS_S s, Werbestil 20.12.).
set -e
if [ "$#" -ge 7 ]; then SRC="$1"; OUT="$2"; T1="$3"; T2="$4"; PRICE="$5"; HOOK="$6"; MUSIC="$7"
else SRC="$1"; OUT="$2"; T1="$3"; T2=""; PRICE="$4"; HOOK=""; MUSIC="$5"; fi
DUR="${DUR:-11}"
HERE="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d /tmp/reelov.XXXXXX)"; trap 'rm -rf "$TMP"' EXIT
# Werbestil 20.12.2026: Info-Ebene (Marke, Titel, Preis, Fusszeile) in eigener Datei, erst ab INFO_AB s sichtbar; Hook ab 0 s, liegt obenauf.
INFO_AB="${INFO_AB:-1.5}"
# Werbestil §4 Punkt 13 (20.12.2026): Schlusskarte (Marke, Preis, «Gratis ab CHF 50 · Klarna & TWINT», «Link in Bio») in den
# letzten SCHLUSS_S Sekunden statt der Info-Ebene. SCHLUSSKARTE=0 schaltet sie ab (Info bleibt dann bis zum Ende, wie vorher).
# Lieferzeit-Satz nur mit LIEFERZEIT="Lieferung 10–20 Werktage" (overlay.py liest die Variable) — Standard AUS.
SCHLUSS_S="${SCHLUSS_S:-1.5}"
if [ "${SCHLUSSKARTE:-1}" = "0" ]; then SCHLUSS_AB=99999; else SCHLUSS_AB=$(python3 -c "print(max(float('${INFO_AB}'), ${DUR} - float('${SCHLUSS_S}')))"); fi
python3 "$HERE/overlay.py" "$TMP/static.png" "$TMP/hook.png" "$T1" "$T2" "$PRICE" "$HOOK" "$TMP/info.png" "$TMP/schluss.png"
# Werbestil §4 Punkt 7 (20.12.2026): BG_MODUS=blur (Standard, wie bisher: unscharfer Spiegel der Quelle hinter dem Band) |
# ruhig (ruhige Tinte-Flaeche #141414 statt Spiegel — fuer Quellen mit Fremdtext/Logo, die der Spiegel sonst verdoppelt).
# Das Fremdtext-Tor, das ruhig waehlt, sitzt im Motor; hier nur der Schalter. Hochformat-Quellen (Vollbild) betrifft es nicht.
case "${BG_MODUS:-blur}" in
  blur)  BG_KETTE="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.06" ;;
  ruhig) BG_KETTE="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=rgb24,lutrgb=r=20:g=20:b=20" ;;
  *) echo "make_reel: BG_MODUS=${BG_MODUS} unbekannt (blur|ruhig)" >&2; exit 2 ;;
esac
# Bildrate (Werbestil 20.12.2026, Betreiber «60 fps nur wo die Quelle echte >= 50 fps hat, nie hochrechnen»): FPS=<24|25|30|50|60>
# setzt die Ausgabe-Bildrate (fps-Filter am Ende der Bildkette). Ohne FPS bleibt alles wie bisher (Rate der Quelle). Welche Rate,
# entscheidet der Aufrufer per Messung (schnitt.ziel_fps: echte Bildrate, Doppelbilder abgezogen) — hier nur der Schalter.
FPS_KETTE=""
if [ -n "${FPS:-}" ]; then
  case "$FPS" in
    24|25|30|50|60) FPS_KETTE=",fps=${FPS}" ;;
    *) echo "make_reel: FPS=${FPS} unbekannt (24|25|30|50|60)" >&2; exit 2 ;;
  esac
fi
# Musik v2 (23.09.2026): MUSIK_START = gemessener Energie-Einstieg (automation/music/_einstiege.json) statt immer
# Sekunde 0 — bei 11 s kam der Drop sonst oft gar nicht vor. Lautheit per loudnorm auf -14 LUFS (Plattform-Norm)
# statt «volume=0.8» (Stücke lagen zwischen -9 und -15 LUFS).
MUSIK_START="${MUSIK_START:-0}"
# 21.12.2026 (kurze Stuecke, z. B. Suno «Licht auf Gold», 16,4 s): reichte die Musik ab MUSIK_START nicht bis zum Reel-Ende, fuellte apad
# den Rest mit Stille (Zweig STIMME/LAUTHEIT_2PASS) bzw. schnitt -shortest das Bild samt Schlusskarte ab (Zweig ohne). musik_reicht.py misst
# das HOERBARE Ende des Stuecks: passt der Start nicht, nimmt es einen gemessenen Einstieg, bei dem es reicht, sonst Start 0 (Regel wie
# reel/musik_tauschen.py); ist das Stueck insgesamt kuerzer als das Reel -> Exit 6, es entsteht KEIN Reel mit stillem Schluss.
# Test: automation/musik_reicht_test.py (Reel 20 s + Stueck 16,4 s).
MUSIK_START="$(python3 "$HERE/musik_reicht.py" "$MUSIC" "$MUSIK_START" "$DUR")" || { echo "make_reel: Musik $(basename "$MUSIC") reicht nicht fuer ${DUR} s Reel - Abbruch statt stillem Schluss" >&2; exit 6; }
# Stimme (23.09.2026, A/B): STIMME=<wav aus voiceover.py> legt die Sprache ab STIMME_START (0.4 s) ueber die Musik.
# Die Musik laeuft als Bett (-20 LUFS) und wird per sidechaincompress unter der Stimme geduckt; die fertige Mischung
# geht ZWEISTUFIG (messen, dann linear) auf -14 LUFS, 48 kHz Stereo. Gemessen 23.09.: die einstufige Fassung unten
# traf in der Probe -14.5 LUFS, schreibt aber 96-kHz-Mono-AAC (loudnorm gibt 192 kHz aus); der Bestand social/reels/
# (56, aeltere Renders, 44.1 kHz) liegt zu 42/56 bei -15.5/-15.6 LUFS. LAUTHEIT_2PASS=1 schickt auch Reels OHNE Stimme durch diese Mischstufe;
# ohne STIMME und ohne LAUTHEIT_2PASS bleibt alles wie bisher. STIMME_STEMS=<dir> schreibt zusaetzlich die Spuren
# musik_roh / musik_geduckt / stimme (vor der Endnormierung) zum Nachmessen des Duckings.
VIDEO_GRAPH="
[0:v]${BG_KETTE}[bg];
[0:v]scale=w='if(gt(ih/iw\,1.3)\,trunc(max(1080\,1920*iw/ih)/2)*2\,-2)':h='if(gt(ih/iw\,1.3)\,-2\,if(gt(ih/iw\,0.7222)\,970\,860))',crop=w='min(iw\,1080)':h='min(ih\,if(gte(ih\,1900)\,1920\,970))'[fg];
[bg][fg]overlay=x=(W-w)/2:y='if(gte(h\,1900)\,0\,1170-h)'[base];
[base][2:v]overlay=0:0:enable='between(t,${INFO_AB},${SCHLUSS_AB})'[v1];
[v1][4:v]overlay=0:0:enable='gte(t,${SCHLUSS_AB})'[v2];
[v2][3:v]overlay=0:0:enable='lt(t,3.2)'${FPS_KETTE}[v]"
if [ -n "${STIMME:-}" ] || [ "${LAUTHEIT_2PASS:-0}" = "1" ]; then
  if [ -n "${STIMME:-}" ] && [ ! -s "$STIMME" ]; then echo "make_reel: STIMME=$STIMME fehlt/leer" >&2; exit 4; fi
  MUSIK_KETTE="aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.3,afade=t=out:st=$((DUR-1)):d=1"
  if [ -n "${STIMME:-}" ]; then
    VMS=$(python3 -c "print(int(float('${STIMME_START:-0.4}')*1000))")
    DUCK="${STIMME_DUCK:-threshold=0.03:ratio=8:attack=15:release=350:knee=3}"
    BASIS="[0:a]$MUSIK_KETTE,loudnorm=I=-20:TP=-3:LRA=11,aresample=48000,apad[m0];
[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=${VMS}|${VMS},apad[v];
[v]asplit=2[vm][vsc]"
    ffmpeg -y -hide_banner -loglevel error -ss "$MUSIK_START" -i "$MUSIC" -i "$STIMME" \
      -filter_complex "$BASIS;[m0][vsc]sidechaincompress=$DUCK[md];[md][vm]amix=inputs=2:duration=longest:normalize=0[mix]" \
      -map "[mix]" -t "$DUR" -ar 48000 -ac 2 "$TMP/mix.wav"
    if [ -n "${STIMME_STEMS:-}" ]; then
      mkdir -p "$STIMME_STEMS"
      ffmpeg -y -hide_banner -loglevel error -ss "$MUSIK_START" -i "$MUSIC" -i "$STIMME" \
        -filter_complex "$BASIS;[m0]asplit=2[m][mroh];[m][vsc]sidechaincompress=$DUCK[md]" \
        -map "[mroh]" -t "$DUR" "$STIMME_STEMS/musik_roh.wav" -map "[md]" -t "$DUR" "$STIMME_STEMS/musik_geduckt.wav" -map "[vm]" -t "$DUR" "$STIMME_STEMS/stimme.wav"
    fi
  else
    ffmpeg -y -hide_banner -loglevel error -ss "$MUSIK_START" -i "$MUSIC" -af "$MUSIK_KETTE,apad" -t "$DUR" -ar 48000 -ac 2 "$TMP/mix.wav"
  fi
  # Endnormierung zweistufig: messen, dann linear auf -14 LUFS (TP -1.5)
  LN=$(ffmpeg -hide_banner -nostats -i "$TMP/mix.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys, json; e = sys.stdin.read(); m = json.loads(e[e.rindex('{'):e.rindex('}') + 1])
print(f\"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true\")")
  ffmpeg -y -hide_banner -loglevel error -i "$TMP/mix.wav" -af "$LN,aresample=48000" -ar 48000 -ac 2 "$TMP/mixn.wav"
  # START (23.09.2026, Videoschnitt-Workflow, GEMESSEN): der Motor uebergab START=min(2, Dauer/4) seit Wochen, diese Datei
  # las die Variable nie — jedes Reel begann bei Quellsekunde 0 (Logo-Intro, Standbild-Dia). Jetzt Eingangs-Seek; die
  # eigentliche Loesung (Hook = staerkste Stelle, nie Sekunde 0) ist automation/reel/schnitt.py.
  ffmpeg -y -hide_banner -loglevel error -stream_loop 6 -ss "${START:-0}" -i "$SRC" -i "$TMP/mixn.wav" -i "$TMP/info.png" -i "$TMP/hook.png" -i "$TMP/schluss.png" -t "$DUR" -filter_complex "$VIDEO_GRAPH" \
    -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 24 -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -shortest "$OUT"
  exit 0
fi
# 30.09.2026: dieser Zweig (ohne STIMME/LAUTHEIT_2PASS) las START nie — reel_neu_rendern.py lief hier durch und jedes
# «neu geschnittene» Reel begann trotzdem bei Quellsekunde 0 (13/13 wieder am Hook-Tor gescheitert). Gleicher Eingangs-Seek wie oben.
ffmpeg -y -hide_banner -loglevel error -stream_loop 6 -ss "${START:-0}" -i "$SRC" -ss "$MUSIK_START" -i "$MUSIC" -i "$TMP/info.png" -i "$TMP/hook.png" -i "$TMP/schluss.png" -t "$DUR" -filter_complex "$VIDEO_GRAPH" \
  -map "[v]" -map 1:a -af "afade=t=in:d=0.3,afade=t=out:st=$((DUR-1)):d=1,loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:v libx264 -preset medium -crf 24 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest "$OUT"
