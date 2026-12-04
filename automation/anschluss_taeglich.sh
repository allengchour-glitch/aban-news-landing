#!/bin/bash
# anschluss_taeglich.sh — «Elektronik nach Anschluss»: neue und geänderte Produkte einstufen, Tags `anschluss-*` nachführen (04.12.2026).
# Die Seiten (bluetooth-geraete, wlan-geraete, usb-c-anschluss, hdmi-anschluss, aux-klinke-anschluss, cinch-anschluss-rca, elektronik-nach-anschluss) hängen NUR am Tag;
# ohne diesen Lauf blieben neue Importe (Bluetooth-Lautsprecher, HDMI-Kabel …) ausserhalb. Aufruf: täglich aus fixer_keepalive.sh (Erfolgsstempel 20 h, Anspruch 2 h).
# Der Lauf dauert ~3 Minuten (Bulk ~45 s, Einstufung ~60 s, Tags nur die Unterschiede) und ist idempotent: stirbt er mit dem Container, holt ihn der 2-h-Anspruch nach.
# Seiten ANLEGEN gehört nicht hierher (`--seiten` einmal von Hand): eine bewusst gelöschte Sammlung käme sonst jeden Tag wieder.
cd "$(dirname "$0")/.." || exit 1
STAMP=/tmp/anschluss_seiten.stamp
echo "START $(date -u +%FT%TZ): Anschluss-Seiten"
[ -s /tmp/cj_shop_token.txt ] || { echo "PAUSE: kein Shopify-Token (/tmp/cj_shop_token.txt) — nächster Versuch über den 2-h-Anspruch"; exit 2; }
timeout 900 python3 automation/anschluss_seiten.py --lesen || { echo "PAUSE: Bulk-Export gescheitert — nächster Versuch über den 2-h-Anspruch"; exit 2; }
LIVE=1 timeout 1200 python3 automation/anschluss_seiten.py --live || { echo "PAUSE: Tags nicht (vollständig) geschrieben — nächster Versuch über den 2-h-Anspruch"; exit 2; }
touch "$STAMP"
echo "FERTIG $(date -u +%FT%TZ)"
