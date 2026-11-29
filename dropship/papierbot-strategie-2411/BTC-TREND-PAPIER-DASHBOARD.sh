#!/usr/bin/env bash
# Schiebt den Stand der Papier-Bots alle 30 Minuten auf den GitHub-Zweig papierbot-daten (fuer das Handy-Dashboard). Nur Spielgeld, nur Lesen der Ledger.
# Schluessel: fein abgestuftes GitHub-Token (Nur dieses Repo, Contents: Lesen und Schreiben, Ablauf 90 Tage). Wird am Server getippt, nie im Chat.
# Rueckgaengig: bash BTC-TREND-PAPIER-DASHBOARD.sh weg   (Timer aus, Token-Datei geloescht)
set -euo pipefail
SHA="ea9e182a74d24f79afbef3787153050264093bd707a8dd0adcdf44a04a118d55"
DIR=/opt/aban-btc-trend; ENVF=/etc/aban-dashboard.env
[ "$(id -u)" = 0 ] || { echo "Als root ausfuehren"; exit 1; }
if [ "${1:-}" = "weg" ]; then systemctl disable --now aban-dashboard.timer 2>/dev/null || true; rm -f /etc/systemd/system/aban-dashboard.service /etc/systemd/system/aban-dashboard.timer "$ENVF"; systemctl daemon-reload; echo "DASHBOARD_WEG_OK"; exit 0; fi
NODE="$(command -v node || true)"; [ -n "$NODE" ] || { echo "node fehlt"; exit 1; }
[ -d "$DIR" ] || { echo "Zuerst BTC-TREND-PAPIER-V3.sh ausfuehren"; exit 1; }
T="$(mktemp)"; curl -fsSL "https://raw.githubusercontent.com/allengchour-glitch/aban-news-landing/main/dropship/papierbot-strategie-2411/dashboard_push.mjs" -o "$T"
echo "$SHA  $T" | sha256sum -c - >/dev/null || { echo "PRUEFSUMME FALSCH, abgebrochen"; rm -f "$T"; exit 1; }
install -m 0644 "$T" "$DIR/dashboard_push.mjs"; rm -f "$T"
if [ ! -f "$ENVF" ]; then
  read -rsp "GitHub-Token (Eingabe bleibt unsichtbar): " TOK; echo
  [[ "$TOK" =~ ^(github_pat_|ghp_)[A-Za-z0-9_]{20,}$ ]] || { echo "Token sieht falsch aus"; exit 1; }
  umask 077; printf 'GH_TOKEN=%s\n' "$TOK" > "$ENVF"
fi
chmod 600 "$ENVF"
cat > /etc/systemd/system/aban-dashboard.service <<UNIT
[Unit]
Description=ABAN Papierbot-Stand fuer das Dashboard (nur Lesen und Hochladen)
[Service]
Type=oneshot
EnvironmentFile=$ENVF
WorkingDirectory=$DIR
ExecStart=$NODE $DIR/dashboard_push.mjs $DIR
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
UNIT
cat > /etc/systemd/system/aban-dashboard.timer <<UNIT
[Unit]
Description=Papierbot-Stand alle 30 Minuten
[Timer]
OnBootSec=2min
OnUnitActiveSec=30min
[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable --now aban-dashboard.timer
systemctl start aban-dashboard.service || { journalctl -u aban-dashboard.service -n 5 --no-pager; exit 1; }
journalctl -u aban-dashboard.service -n 3 --no-pager
echo "DASHBOARD_FEED_OK"
