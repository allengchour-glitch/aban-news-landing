#!/usr/bin/env bash
# Baut UE5-Clips aus gitarrenstudio-ue5-eingang/ in die Seite ein.
# Prüft Namen und Länge, rechnet auf 1280x720, H.264, ohne Ton, höchstens 3 MB,
# schreibt gitarrenstudio-assets/ue5/ue5.json und leert den Eingang.
# Exit 1, wenn eine Datei nicht passt (nichts wird dann übernommen).
set -euo pipefail
EIN=${EIN:-gitarrenstudio-ue5-eingang}
AUS=${AUS:-gitarrenstudio-assets/ue5}
ERLAUBT="ruhe spricht spielt lob"
mkdir -p "$AUS"
shopt -s nullglob nocaseglob
dateien=("$EIN"/*.mp4 "$EIN"/*.mov)
[ ${#dateien[@]} -gt 0 ] || { echo "Kein Clip im Eingang."; exit 0; }
tmp=$(mktemp -d); fehler=0
for f in "${dateien[@]}"; do
  name=$(basename "$f"); stamm=${name%.*}; stamm=${stamm,,}; stamm=${stamm#ue5-}
  if ! [[ " $ERLAUBT " == *" $stamm "* ]]; then echo "FEHLER $name: erlaubt sind ue5-ruhe, ue5-spricht, ue5-spielt, ue5-lob"; fehler=1; continue; fi
  dauer=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" || echo 0)
  if ! awk -v d="$dauer" 'BEGIN{exit !(d>=2 && d<=30)}'; then echo "FEHLER $name: Länge ${dauer}s (2 bis 30 s)"; fehler=1; continue; fi
  for crf in 26 30 34; do
    ffmpeg -nostdin -loglevel error -y -i "$f" -an -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30" \
      -c:v libx264 -preset slow -crf $crf -pix_fmt yuv420p -movflags +faststart "$tmp/ue5-$stamm.mp4"
    [ "$(stat -c %s "$tmp/ue5-$stamm.mp4")" -le 3145728 ] && break
  done
  groesse=$(stat -c %s "$tmp/ue5-$stamm.mp4")
  [ "$groesse" -le 3145728 ] || { echo "FEHLER $name: auch mit starker Kompression über 3 MB"; fehler=1; continue; }
  echo "ok $name → ue5-$stamm.mp4 ($(awk -v d="$dauer" 'BEGIN{printf "%.1f", d}') s, $((groesse/1024)) KB)"
done
[ $fehler = 0 ] || { rm -rf "$tmp"; exit 1; }
mv "$tmp"/*.mp4 "$AUS"/; rm -rf "$tmp"
python3 - "$AUS" <<'PY'
import json,os,sys
aus=sys.argv[1]
clips={n[4:-4]:n for n in sorted(os.listdir(aus)) if n.startswith('ue5-') and n.endswith('.mp4')}
json.dump({"version":1,"clips":clips},open(os.path.join(aus,'ue5.json'),'w'),indent=1)
print('Manifest:',', '.join(clips))
PY
rm -f "${dateien[@]}"
