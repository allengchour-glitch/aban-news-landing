#!/usr/bin/env bash
# pinterest_pins_planen.sh — legt je Tag N Pin-Aufträge für den Hetzner-Agenten an (je Auftrag EIN Pin).
# ANLASS 22.09.2026 (Betreiber «push mehr» Besucher): Pinterest steht nicht unter dropship/_SOCIAL_STOPP.
# Der Agent arbeitet Aufträge aus auftraege/offen/ im 5-Minuten-Takt ab; das Pin-Skript quittiert über
# auftraege/erledigt (und liest die Pinnwand). Dieser Planer schreibt nur Auftragsdateien und pusht sie —
# idempotent: gibt es für heute schon Aufträge (offen ODER erledigt), tut er nichts.
#   PINS_JE_TAG (Standard 6) · Warteschlange leer → nichts anlegen (Bauer: automation/pinterest_pins_queue_bauen.py)
# KEIN STAU BEI TOTEM AGENTEN (06.12.2026, Inventar «bot_quittungen_13_laufend»): Der Hetzner-Server stand seit 03.11. still, der
# Planer legte trotzdem täglich 10 Aufträge an — 110 Pin-Aufträge lagen offen, beim Wiederanlauf wären sie als Stoss gelaufen.
# Jetzt plant er nur, solange auftraege/_puls.json (`letzter_lauf`) NICHT älter ist als STILL_H (2 h, = bot_puls.py STILL_AB_STUNDEN);
# fehlender/unlesbarer Puls gilt als «unklar» = nichts planen (fail-closed: ein verpasster Tag kostet nichts, ein Stau schon).
# Das Ergebnis steht als LETZTE Zeile im Log (der Aufseher gibt sie aus); bewusst KEIN «PAUSE», sonst holt absturz_nachholen es 3×/Tag nach.
# Test: python3 automation/pinterest_pins_planen_test.py
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO" || exit 1
N="${PINS_JE_TAG:-10}"   # 01.10.2026: 6 → 10 (Pinterest = beste Warenkorb-Quote der Gratis-Kanäle, 14 T: 8 Sitz. → 2 Warenkörbe)
TAG=$(date -u +%F)
[ -f dropship/_SOCIAL_STOPP_PINTEREST ] && { echo "Pinterest-Stopp gesetzt — keine Aufträge"; exit 0; }
[ -s auftraege/pinterest_pins_queue.tsv ] || { echo "keine Warteschlange"; exit 0; }
# 07.12.2026: war `ls offen/… erledigt/…` — ls endet mit Exit 2, sobald EIN Muster nichts trifft; «schon geplant» galt also nur, wenn offen/ UND
# erledigt/ Dateien von heute hatten. Waren alle zehn schon bearbeitet (nur erledigt/), hätte ein zweiter Lauf am selben Tag zehn Aufträge mit
# denselben Namen neu angelegt und die Quittungen beim Claim überschrieben. Test: pinterest_pins_planen_test.py (Fälle G, G2, G3).
if compgen -G "auftraege/offen/pinterest-pin-$TAG-*.json" >/dev/null || compgen -G "auftraege/erledigt/pinterest-pin-$TAG-*.json" >/dev/null; then
  echo "heute schon geplant"; exit 0
fi
PULS=$(python3 - <<'PY'
import json
from datetime import datetime, timezone
STILL_H = 2.0   # = automation/bot_puls.py STILL_AB_STUNDEN (pinterest_pins_planen_test.py prüft die Gleichheit)
try:
    d = json.load(open('auftraege/_puls.json'))
    w = datetime.fromisoformat(str(d['letzter_lauf']).replace('Z', '+00:00'))
    if w.tzinfo is None:
        w = w.replace(tzinfo=timezone.utc)
    h = (datetime.now(timezone.utc) - w).total_seconds() / 3600
except Exception as e:
    print(f"UNKLAR Puls fehlt/unlesbar ({type(e).__name__})")
else:
    seit = f"{h / 24:.1f} Tagen" if h > 48 else f"{h:.1f} h"
    print(("STILL" if h > STILL_H else "OK") + f" seit {seit} (letzter Lauf {w:%d.%m. %H:%M} UTC)")
PY
)
case "$PULS" in
  OK*) ;;
  STILL*) echo "Hetzner-Agent still ${PULS#STILL } — keine Pin-Aufträge geplant (kein Stau)"; exit 0 ;;
  *) echo "Hetzner-Puls unklar${PULS:+ (${PULS#UNKLAR })} — keine Pin-Aufträge geplant"; exit 0 ;;
esac
OFFEN=$(python3 - <<'PY'
import glob,json,csv
q=[r['handle'] for r in csv.DictReader(open('auftraege/pinterest_pins_queue.tsv'),delimiter='\t')]
done=set()
for f in glob.glob('auftraege/erledigt/pinterest-pin-*.json'):
    try: d=json.load(open(f)); e=d.get('ergebnis') or d.get('teilergebnis') or {}
    except Exception: continue
    done|=set(e.get('gepinnt') or [])|set(e.get('unklar') or [])
print(len([h for h in q if h not in done]))
PY
)
[ "${OFFEN:-0}" -gt 0 ] || { echo "Warteschlange abgearbeitet (0 offen) — Bauer neu laufen lassen"; exit 0; }
[ "$OFFEN" -lt "$N" ] && N="$OFFEN"
mkdir -p auftraege/offen
for i in $(seq 1 "$N"); do
  cat > "auftraege/offen/pinterest-pin-$TAG-$i.json" <<J
{"typ":"skript","skript":"pinterest_pin_erstellen.mjs","id":"pinterest-pin-$TAG-$i","warum":"Täglicher Pin-Plan (Betreiber 22.09.: mehr Besucher; Pinterest nicht unter dem Social-Stopp). Genau EIN Pin aus auftraege/pinterest_pins_queue.tsv, Quittung vor Nebenwirkung (Pinnwand vorher/nachher). $i von $N heute."}
J
done
# 23.09.2026: git_sichern.sh (Merge, kein Autostash — Autostash verschluckte Quittungen laufender Poster)
bash automation/git_sichern.sh "Pinterest: $N Pin-Aufträge für $TAG [skip ci]" auftraege/offen/ >/dev/null && echo "$N Aufträge für $TAG gepusht ($OFFEN offen in der Warteschlange)"
