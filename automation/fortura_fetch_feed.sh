#!/bin/bash
# fortura_fetch_feed.sh — lädt den täglichen Fortura-Feed (Art_DataFeed.CSV) + Artikelstruktur
# über die Synology-FileStation-Web-API auf PORT 443 herunter.
#
# WARUM 443 statt der offiziellen :5001/FTP-21: diese Cloud-Umgebung blockt Port 21 (Timeout)
# und :5001 (Connection reset). Aber https://webtransfer.fortura.ch/ (443, nginx-Proxy vor der
# RackStation) liefert die SYNO.FileStation-API → Login + Download klappt darüber (2026-07-23).
#
# Creds NUR aus /tmp/fortura_env.sh (600, NICHT im Repo — Lieferantendaten). Legt Feed nach
# /tmp/fortura_feed.csv. Danach: /opt/node22/bin/node automation/fortura_import.mjs
#
# 03.12.2026 — JEDER Abbruch schreibt seinen WAHREN Grund (eine Zeile) nach $GRUND; fortura_bestand_taeglich.sh macht daraus die
# PAUSE-Marke, die Ampel «FORTURA-BESTAND» zeigt sie. Vorher stand dort immer «Zugang in /tmp/fortura_env.sh?» — auch als der
# Lieferanten-Server ab 03.12. 04:29 UTC jede TLS-Verbindung zurücksetzte (curl 35, ClientHello → RST): die Zugangsdaten wurden
# gar nicht erst geprüft, die Meldung schickte aber jeden auf die Suche nach dem Schlüssel. Jetzt trennt ein Erreichbarkeits-Test
# VOR dem Login «Server nicht erreichbar» (DNS/Port/Timeout/Reset) von «Login abgelehnt» (Synology-Code) und «Antwort kein JSON».
# Selbsttest: python3 automation/fortura_fetch_feed_test.py (Attrappen-Server auf 127.0.0.1, Schalter FORTURA_ENV/_BASIS/_GRUND/_STRUKTUR).
set -euo pipefail
ENV_DATEI="${FORTURA_ENV:-/tmp/fortura_env.sh}"
GRUND="${FORTURA_GRUND:-/tmp/fortura_fetch.grund}"
rm -f "$GRUND"
abbruch() { printf '%s\n' "$1" > "$GRUND"; echo "OFFEN: $1" >&2; exit 1; }
# /tmp überlebt einen Container-Wipe NICHT (2026-08-14 genau so passiert: Creds weg, Feed seit dem
# 23.07. nicht mehr geladen, Bestand eingefroren). Klartext-Meldung statt kryptischem bash-Fehler.
if [ ! -f "$ENV_DATEI" ]; then
  echo "OFFEN: $ENV_DATEI fehlt (Container-Wipe). Ohne FORTURA_FTP_USER/FORTURA_FTP_PW" >&2
  echo "       (Kundennr 544341) ist der Feed nicht abrufbar — es wird NICHTS geraten." >&2
  echo "       Dauerlösung: beide Werte als Umgebungsvariablen in den Claude-Einstellungen hinterlegen." >&2
  printf '%s\n' "Zugangsdatei $ENV_DATEI fehlt (Container-Wipe) — Zugang neu hinterlegen" > "$GRUND"
  exit 1
fi
source "$ENV_DATEI"
B="${FORTURA_BASIS:-https://webtransfer.fortura.ch}"
SERVER="${B#*//}"
OUT="${1:-/tmp/fortura_feed.csv}"

# 0) Erreichbarkeit VOR dem Login. curl meldet HTTP-Fehlerseiten mit 0; nur Verbindungsfehler zählen hier.
RC=0
curl -sS -k --max-time 30 -o /dev/null "$B/" 2>/dev/null || RC=$?
case "$RC" in
  0) ;;
  6) abbruch "Server $SERVER nicht auffindbar (DNS, curl 6) — nicht die Zugangsdaten" ;;
  7) abbruch "Server $SERVER lehnt die Verbindung ab (Port zu, curl 7) — Lieferant oder Sperre, nicht die Zugangsdaten" ;;
  28) abbruch "Server $SERVER antwortet nicht (Zeitüberschreitung, curl 28) — Lieferant, nicht die Zugangsdaten" ;;
  35|52|55|56) abbruch "Server $SERVER setzt die Verbindung zurück (curl $RC) — Lieferant oder Sperre unserer IP, nicht die Zugangsdaten" ;;
  *) abbruch "Server $SERVER nicht erreichbar (curl $RC) — nicht die Zugangsdaten" ;;
esac

# 1) Login → SID
# 04.10.2026: --max-time, damit ein hängender Login/Download den Tageslauf nicht ewig blockiert (Lauf sonst ohne Ende).
# 08.12.2026 (Prüfer F7): Konto und Passwort gehen über die STANDARDEINGABE von curl (`-K -`), NIE als Argument — ein Argument steht in /proc/<pid>/cmdline und in `ps` für jeden
# Prozess auf dem Rechner. printf ist in bash eingebaut (kein neuer Prozess, kein argv). Die Werte werden für die curl-Konfiguration maskiert (Rückstrich, Anführungszeichen,
# Zeilenumbruch) — dieselbe Regel wie automation/fortura_zugang.py (_cfg_wert/_login_config). Die TLS-Prüfung bleibt aus (-k, Sandkasten-Proxy): bewusst unverändert,
# vermerkt in dropship/automation-verbessern-0812/FORTURA-BAU-0812.md. Beweis: automation/fortura_fetch_feed_test.py (curl-Attrappe im PATH zeichnet die Argumentliste auf).
cfg_wert() {
  local s=$1
  s=${s//\\/\\\\}
  s=${s//\"/\\\"}
  s=${s//$'\n'/\\n}
  s=${s//$'\r'/\\r}
  printf '"%s"' "$s"
}
login_cfg() {
  local kv
  printf 'url = %s\nrequest = "POST"\n' "$(cfg_wert "$B/webapi/entry.cgi")"
  for kv in "api=SYNO.API.Auth" "version=6" "method=login" "account=$FORTURA_FTP_USER" "passwd=$FORTURA_FTP_PW" "session=FileStation" "format=sid"; do
    printf 'data-urlencode = %s\n' "$(cfg_wert "$kv")"
  done
}
ANTWORT=$(login_cfg | curl -sS -k --max-time 120 -K -) \
  || abbruch "Login-Anfrage an $SERVER abgebrochen (curl $?) — Lieferant, nicht die Zugangsdaten"
# Die Antwort wird nur bei einem Fehler (höchstens 60 Zeichen) gezeigt; bei Erfolg steht die Sitzungs-ID darin und bleibt unsichtbar.
URTEIL=$(printf '%s' "$ANTWORT" | python3 -c '
import sys, json
roh = sys.stdin.read()
CODES = {400: "falsches Konto oder Passwort", 401: "Konto gesperrt", 402: "keine Berechtigung",
         403: "2-Faktor-Code verlangt", 404: "2-Faktor-Code falsch",
         407: "unsere IP wegen Fehlversuchen gesperrt (Auto-Block)", 408: "Passwort abgelaufen",
         409: "Passwort abgelaufen", 410: "Passwortwechsel verlangt"}
try:
    d = json.loads(roh)
except Exception:
    print("KEINJSON " + " ".join(roh.split())[:60])
    sys.exit(0)
if isinstance(d, dict) and d.get("success"):
    print("OK " + str((d.get("data") or {}).get("sid", "")))
else:
    code = (d.get("error") or {}).get("code") if isinstance(d, dict) else None
    print("ABGELEHNT %s %s" % (code, CODES.get(code, "unbekannter Grund")))
')
case "$URTEIL" in
  "OK "?*) SID="${URTEIL#OK }" ;;
  "OK "*) abbruch "Login bei $SERVER ohne Sitzungs-ID beantwortet — Lieferant" ;;
  KEINJSON*) abbruch "Login-Antwort von $SERVER ist kein JSON (Fehler-/Wartungsseite?): ${URTEIL#KEINJSON }" ;;
  ABGELEHNT*) abbruch "Login bei $SERVER abgelehnt (Code ${URTEIL#ABGELEHNT }) — Zugangsdaten in $ENV_DATEI prüfen" ;;
  *) abbruch "Login-Antwort von $SERVER nicht lesbar" ;;
esac

dl(){ curl -sS -k --max-time 900 "$B/webapi/entry.cgi" -G \
  --data-urlencode "api=SYNO.FileStation.Download" --data-urlencode "version=2" --data-urlencode "method=download" \
  --data-urlencode "path=$1" --data-urlencode "mode=download" --data-urlencode "_sid=$SID" -o "$2"; }

# 2) Feed + Struktur laden
dl "/home/Art_DataFeed.CSV" "$OUT" || abbruch "Download der Feed-Datei von $SERVER gescheitert (curl $?)"
dl "/home/Artikelstruktur.xlsx" "${FORTURA_STRUKTUR:-/tmp/fortura_struktur.xlsx}" 2>/dev/null || true

# 3) Logout (SID freigeben)
curl -sS -k "$B/webapi/entry.cgi?api=SYNO.API.Auth&version=1&method=logout&session=FileStation&_sid=$SID" >/dev/null 2>&1 || true

[ -f "$OUT" ] || abbruch "Feed-Datei $OUT fehlt nach dem Download"
LINES=$(wc -l < "$OUT")
echo "Fortura-Feed geladen → $OUT ($LINES Zeilen)"
[ "$LINES" -lt 100 ] && abbruch "Feed verdächtig klein ($LINES Zeilen) — abgeschnittener Download oder Fehlerseite"
exit 0
