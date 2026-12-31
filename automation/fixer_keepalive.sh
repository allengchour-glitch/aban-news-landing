#!/bin/bash
# Hält alle Katalog-Reiniger am Leben (Turn-Reaping killt sie sonst). Alle Scripts sind resumable
# (eigene Cursor-Dateien) → Neustart setzt fort, keine Doppelarbeit.
#
# ⚠️ EINZEL-SPERRE (2026-08-09 teuer gelernt): Ohne sie liefen nach mehreren Neustarts DREI
# Supervisoren gleichzeitig. Jeder prüfte "läuft der Runner schon?" und startete bei Nein einen —
# im selben Zeitfenster taten das alle drei. Ergebnis nach 28 Minuten: 13 Kopien JE Runner,
# also 52 Prozesse, die gemeinsam auf CJ und Shopify eindroschen. Der pgrep-Test allein genügt
# nicht, weil zwischen Prüfung und Start ein Rennen entsteht (dieselbe TOCTOU-Falle wie beim
# Social-Doppelpost). flock stellt sicher, dass es diesen Prozess nur EINMAL gibt.
# ⚠️ WO LIEGT DAS REPO? NICHT unter $HOME. Diese Zeile ist die Lehre eines still
# verlorenen halben Tages: $HOME ist hier /root, das Repo liegt unter
# /home/user/aban-news-landing. Jeder Block, der unter dem Heimatverzeichnis nachsah,
# fand die Datei nicht und übersprang sie — und zwar LAUTLOS, weil ein `[ -f … ] || continue`
# wie ein berechtigtes «ist nicht installiert» aussieht. Betroffen waren die vier langen
# Katalog-Läufe, der Social-Autopilot, der Reel-Motor UND die tägliche Hype-Reihe, also
# ausgerechnet der Dauerauftrag «wenn Hype vorbei, Produkt ändern». Der Supervisor meldete
# dabei durchgehend gesunde Neustarts der übrigen Dienste.
# Der Pfad kommt deshalb aus dem Skript SELBST und nicht aus einer Umgebungsannahme.
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Ein fehlender Dienst darf nicht LAUTLOS übersprungen werden — genau das hat den Fehler oben
# einen Tag lang verdeckt. Wer nichts sagt, sieht aus wie «alles in Ordnung». Gemeldet wird
# einmal je Datei, damit das Log nicht alle zwei Minuten dasselbe wiederholt.
# ⚠️ NEUSTART-STURM (20.08.2026): Der Aufseher übersprang nur Läufe mit «FERTIG» im Log.
# Ein Lauf, der sich planmässig mit «PAUSE …» beendet (nichts zu tun, CJ-Punkte leer, Shopify
# antwortet nicht), galt dagegen als tot und wurde im ZWEI-MINUTEN-Takt neu gestartet — mit je
# einem Shopify-Token-Holen und einer CJ-Anmeldung. bigbuy_abschied lief so ~700-mal am Tag ins
# «PAUSE (Paket läuft bis 15.09.)», cj_variantenbild hämmerte Shopify so lange, bis es gar nicht
# mehr antwortete (die Meldung «Shopify antwortet nicht» war die FOLGE, nicht die Ursache).
# Wer sich mit PAUSE verabschiedet, hat nichts zu tun — eine Stunde Ruhe kostet nichts.
pause_kuehlt() {
  local log="/tmp/$1.log"
  [ -f "$log" ] || return 1
  # 23.09. 23:10 (Pruefer): v2-Skripte schreiben JEDE Zeile mit UTC-Zeitpraefix («23:05:22 PAUSE: …») — ohne die
  # optionale Zeitgruppe sah der Aufseher keine PAUSE/FERTIG mehr und startete den Bild-Nachfueller bei jedem Tick neu.
  tail -1 "$log" 2>/dev/null | grep -qE "^([0-9:]{8} |[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]{8,12}Z )?PAUSE" || return 1
  local alter=$(( $(date +%s) - $(stat -c %Y "$log" 2>/dev/null || echo 0) ))
  [ "$alter" -lt 3600 ]
}

# 🔁 KURZSCHLUSS-WÄCHTER (21.08.2026, teuer gelernt). Der Aufseher startet einen Lauf neu,
# solange dessen Log keine FERTIG-Zeile trägt. Ein Wächter, der seine Befunde nur MELDET,
# erreicht sein FERTIG aber nie — `fremdzeichen_guard` lief so 131-mal im Zwei-Minuten-Takt
# über einen 74-MB-Export, für EINEN Befund, der auf eine Menschenentscheidung wartet.
# Unterschieden wird nach LAUFZEIT, nicht nach Logtext: Ein Lauf, der binnen 60 s endet, ist
# fertig geworden (oder sofort abgestürzt) — er wurde nicht mitten in der Arbeit vom
# Turn-Reaping erwischt. Wer fünfmal hintereinander so schnell endet, dreht sich im Kreis und
# wird für eine Stunde ausgesetzt; ein Lauf, der echte Arbeit leistet, setzt den Zähler
# zurück. Das schützt die langen Katalog-Läufe, die den schnellen Neustart wirklich brauchen.
# 24.09.2026: ABSTURZ NACHHOLEN. 49 Tagesläufe hängen am Tor «Log älter als 24 h». Ein Lauf, der mit Traceback
# endet, hat sein Log trotzdem frisch geschrieben — er war damit einen ganzen Tag gesperrt. Gemessen heute: ein
# Shopify-Aussetzer um 02:17 legte sechs Läufe bis morgen still (Neuheiten-Rotation der Startseite, Google-Kanal-
# Säuberung, Querbeet, leere Kollektionen, Versandprofil, Versandschwelle). Wahr, wenn das Log mit einem Fehler
# endet, der letzte Versuch ≥ 60 min her ist und heute höchstens 3 Nachholversuche liefen.
# absturz_vor_fertig LOG — 30.12.2026: endet der letzte Lauf mit einem Python-Absturz DIREKT vor der FERTIG-Zeile?
# GEMESSEN 30.12. 10:39: der Kassen-Sentinel starb an «dauerhaft gedrosselt» (Python-Absturz = Exit 1), das Protokoll schrieb trotzdem
# «FERTIG kassen-sentinel (Exit 1)», weil Exit 1 dort «Befund» heisst. Folge: 12 h ohne Kassenprüfung, kein Nachholen. Dasselbe gilt für
# jeden Block der Form «python3 x.py; echo FERTIG» (13 Tageswächter). Ein abgefangener Traceback mitten im Lauf zählt nicht.
# Test: automation/aufseher_nachholen_test.sh
absturz_vor_fertig() {
  letzter_lauf "$1" | awk 'NF{v3=v2; v2=v1; v1=$0; if($0 ~ /^Traceback \(most recent call last\)/) t=1}
    /FERTIG/{ if(t && (v2 ~ E || v3 ~ E)) x=1; else x=0; t=0 } BEGIN{E="^[A-Za-z_][A-Za-z0-9_.]*(Error|Exception|Timeout|Expired|Interrupt)(:|$)"} END{exit x?0:1}'
}

absturz_nachholen() {
  local log="$1" a z n
  [ -f "$log" ] || return 1
  a=$(( $(date +%s) - $(stat -c %Y "$log") ))
  [ "$a" -ge 3600 ] || return 1
  # 14.10.2026: LEERES Log aus der Zeit vor dem letzten Container-Start = der Lauf starb still beim Neustart (der Block setzt
  # «touch» VOR dem Start, Python puffert die Ausgabe → keine einzige Zeile). Gemessen: psa_schuhe_wache.log und
  # ch_lager_profil.log 0 Byte seit 13.10. 16:32 — 15 h ohne Tageslauf, weil nur «Traceback|Error» nachgeholt wurde.
  if [ ! -s "$log" ]; then
    [ "$(stat -c %Y "$log")" -lt "$(( $(date +%s) - $(cut -d. -f1 /proc/uptime) ))" ] || return 1
  else
    # 19.10.2026 (Spähtrupp aufseher AUF-5): auch eine PAUSE als LETZTE Zeile ist ein Abbruch (ek_luecke_cj «PAUSE: kost28.jsonl fehlt», kollektionstexte_wahrheit
    # «PAUSE (Kollektionen nicht ladbar)»: 13 h «erledigter Tag», obwohl die Eingabe längst da war). Nur die letzte Zeile — ein FERTIG danach hebt sie auf.
    # Prüfung 19.10. (aufseher F1): ein FERTIG NACH dem Fehler heisst «nachgeholt und sauber beendet» — sonst blieb der alte Traceback in den letzten 3 Zeilen stehen und löste bis zu 2 überflüssige Läufe/Tag aus
    tail -n 3 "$log" | awk '/FERTIG/{f=0; next} /Traceback|Error|Exception/{f=1} END{exit f?0:1}' \
      || tail -n 1 "$log" | grep -qE "^([0-9:]{8} |[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]{8,12}Z )?PAUSE" \
      || absturz_vor_fertig "$log" || return 1
  fi
  z="/tmp/_nachgeholt_$(basename "$log" .log)_$(date -u +%Y%m%d)"
  n=$(cat "$z" 2>/dev/null); case "$n" in (''|*[!0-9]*) n=0 ;; esac
  [ "$n" -lt 3 ] || return 1
  echo $(( n + 1 )) > "$z"
  echo "$(date -u +%H:%M) Absturz nachholen: $(basename "$log") (Versuch $(( n + 1 ))/3)"
  return 0
}

# still_gestorben LOG — 25.09.2026: Der Container startet ~stündlich neu. Ein Tageslauf, der dabei stirbt,
# hinterlässt KEINE Fehlerzeile (absturz_nachholen sieht nur Traceback/Error) — und weil der Anspruch
# (touch) VOR dem Start gesetzt wird, gilt der Tag als erledigt. Gemessen: Fortura-Bestandsabgleich
# 25.09. 02:10 geladen, beim Neustart gestorben, nächster Versuch erst nach 20 h → Bestand 30 h alt.
# NUR für Jobs, deren LETZTE Zeile IMMER FERTIG oder PAUSE ist (sonst beweist das Fehlen nichts):
# letzte Schreibung vor dem Container-Start + keine Schlusszeile = gestorben. Höchstens 3×/Tag.
# letzter_lauf LOG — gibt nur die Zeilen ab der letzten «START »-Marke aus (ohne Marke: das ganze Log).
# REGEL (29.09., ChatGPT-Kritik #2): Ein Skript darf «START » NUR als erste Zeile seines Laufs schreiben (Bedeutung wie
# die Aufseher-Marke). Eine «START …»-Zeile mitten im Lauf würde den Laufabschnitt abschneiden.
letzter_lauf() {
  [ -f "$1" ] || return 0
  if grep -q "^START " "$1"; then
    awk '/^START /{buf=""} {buf=buf $0 "\n"} END{printf "%s", buf}' "$1"
  else
    cat "$1"
  fi
}

# 19.10.2026 (Prüfung wf_8ad620bc, Befund A6): Blöcke mit `touch STEMPEL` VOR dem Lauf verloren den Tag, wenn die Schranke voll war
# (`timeout T` mit T < 2700 s tötete den Wartenden lautlos, der Stempel stand schon). lauf_mit_stempel STEMPEL T CMD… läuft wie
# `timeout T CMD` mit kurzer Schranken-Wartezeit (SCHRANKE_WARTE 90 s, der Aufseher steht nicht 15–25 min); kam der Lauf wegen
# voller Schranke nicht zustande (Exit 75), nimmt es den Stempel zurück — der nächste Tick versucht es erneut, höchstens 6× je Stempel.
# Exit 124 (Lauf selbst zu lang) wird NICHT wiederholt.
lauf_mit_stempel() {
  local stamp="$1" t="$2" rc n; shift 2
  SCHRANKE_WARTE="${SCHRANKE_WARTE:-90}" timeout "$t" "$@"; rc=$?
  if [ "$rc" = 75 ]; then
    n=$(cat "$stamp.versuche" 2>/dev/null); case "$n" in ''|*[!0-9]*) n=0 ;; esac
    if [ "$n" -lt 6 ]; then
      echo $(( n + 1 )) > "$stamp.versuche"; rm -f "$stamp"
      echo "$(date -u +%H:%M) $(basename "$stamp"): Schranke voll, kein Lauf — Stempel zurück, Versuch $(( n + 1 ))/6"
    else
      echo "$(date -u +%H:%M) $(basename "$stamp"): Schranke 6× voll — Tag verloren, morgen wieder"
    fi
  fi
  return $rc
}
export -f lauf_mit_stempel

# 19.10.2026 (Prüfung wf_659d6d94, AF-2): dasselbe für Blöcke, deren Tor das ALTER DES LOGS ist (`touch LOG` vor dem Lauf, Lauf >> LOG).
# lauf_mit_logstempel LOG T CMD… läuft wie `timeout T CMD`; Exit 75 (Schranke voll) → Zeile ins Log und danach mtime des Logs auf 0 — das Alters-Tor
# ist wieder offen, der nächste Tick versucht es erneut (höchstens 6× je UTC-Tag, Zähler LOG.versuche «JJJJMMTT n»). Exit 124 (Lauf selbst zu lang) bleibt zu.
lauf_mit_logstempel() {
  local log="$1" t="$2" rc n tag; shift 2
  SCHRANKE_WARTE="${SCHRANKE_WARTE:-90}" timeout "$t" "$@"; rc=$?
  if [ "$rc" = 75 ]; then
    tag=$(date -u +%Y%m%d); n=$(awk -v d="$tag" '$1==d{print $2}' "$log.versuche" 2>/dev/null | tail -n 1); case "$n" in ''|*[!0-9]*) n=0 ;; esac
    if [ "$n" -lt 6 ]; then
      echo "$tag $(( n + 1 ))" > "$log.versuche"
      echo "$(date -u +%H:%M) $(basename "$log"): Schranke voll, kein Lauf — Tor wieder offen, Versuch $(( n + 1 ))/6"
      touch -d @0 "$log"
    else
      echo "$(date -u +%H:%M) $(basename "$log"): Schranke 6× voll — Tag verloren, morgen wieder"
    fi
  fi
  return $rc
}
export -f lauf_mit_logstempel

still_gestorben() {
  local log="$1" boot z n
  [ -f "$log" ] || return 1
  boot=$(( $(date +%s) - $(cut -d. -f1 /proc/uptime) ))
  [ "$(stat -c %Y "$log")" -lt "$boot" ] || return 1
  # 29.09.: nur Zeilen NACH der letzten «START »-Marke zählen. Mit tail -n 3 galt ein Lauf, der nach 1 Zeile starb,
  # als fertig, weil darüber noch das FERTIG vom Vortag stand (Fortura-Bestand 04:13 gestorben, 11 h kein Nachholen).
  # Logs ohne Marke behalten das alte Verhalten.
  if grep -q "^START " "$log"; then
    # 29.09. (ChatGPT-Kritik #5, nachgemessen): verankert wie das Haupttor — «nicht FERTIG» mitten im Text zählt nicht.
    letzter_lauf "$log" | grep -qE "^([0-9:]{8} |[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]{8,12}Z )?(FERTIG|PAUSE)" && return 1
  else
    tail -n 3 "$log" | grep -qE "FERTIG|PAUSE" && return 1
  fi
  z="/tmp/_still_$(basename "$log" .log)_$(date -u +%Y%m%d)"
  n=$(cat "$z" 2>/dev/null); case "$n" in (''|*[!0-9]*) n=0 ;; esac
  [ "$n" -lt 3 ] || return 1
  echo $(( n + 1 )) > "$z"
  echo "$(date -u +%H:%M) Still gestorben (Container-Neustart) → nachholen: $(basename "$log") (Versuch $(( n + 1 ))/3)"
  return 0
}

# uw_fortsetzen LOG — 01.12.2026: Der Wochen-Voll-Lauf des Waffen-Wächters (ganzer Katalog, ≈600 Seiten) schreibt nach jeder Seite einen
# Zwischenstand (/tmp/waffen_voll_ckpt.json; wird erst nach dem Verarbeiten der Treffer gelöscht). Existiert er (< 48 h) und der Lauf starb im
# Container-Neustart (Log VOR dem Container-Start beschrieben, nach der letzten START-Marke weder FERTIG noch PAUSE), darf JEDER Neustart
# fortsetzen — bis 12×/Tag statt der 3× von still_gestorben (4 Starts am 01.12. ohne Fortschritt, dann waren die Versuche verbraucht, der
# Stempel stand seit 23.11.). Ohne Zwischenstand tut die Funktion nichts: das Tor bleibt für alle anderen Fälle wie es war.
# 09.12.2026: «Lauf beendet» heisst NUR die Schlusszeile «FERTIG waffen-guard <modus>» des Aufruf-Blocks. Der Wächter druckt vorab selbst
# «FERTIG: n aus dem Google-Kanal …» (Zubehör-Teil); das Muster (FERTIG|PAUSE) hielt damit jeden im Neustart gestorbenen Voll-Lauf für beendet
# (08.12. 21:10 UTC, Stempel stand seit 01.12.). Gegenprobe: automation/uw_fortsetzen_test.sh (Fall A).
uw_fortsetzen() {
  local log="$1" ck="${UW_CKPT:-/tmp/waffen_voll_ckpt.json}" boot z n
  { [ -f "$log" ] && [ -s "$ck" ]; } || return 1
  [ -n "$(find "$ck" -mmin -2880 2>/dev/null)" ] || return 1
  boot=$(( $(date +%s) - $(cut -d. -f1 /proc/uptime) ))
  [ "$(stat -c %Y "$log")" -lt "$boot" ] || return 1
  letzter_lauf "$log" | grep -qE "^([0-9:]{8} |[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]{8,12}Z )?(FERTIG waffen-guard|PAUSE)" && return 1
  z="/tmp/_fortgesetzt_$(basename "$log" .log)_$(date -u +%Y%m%d)"
  n=$(cat "$z" 2>/dev/null); case "$n" in (''|*[!0-9]*) n=0 ;; esac
  [ "$n" -lt 12 ] || return 1
  echo $(( n + 1 )) > "$z"
  echo "$(date -u +%H:%M) Zwischenstand vorhanden → $(basename "$log") setzt fort (Versuch $(( n + 1 ))/12)"
  return 0
}

dreht_sich_im_kreis() {
  local n="$1" start="/tmp/_start_$1" zaehler="/tmp/_schnellende_$1" gemeckert="/tmp/_kreis_gemeldet_$1"
  if [ -f "$start" ]; then
    local dauer=$(( $(date +%s) - $(cat "$start" 2>/dev/null || echo 0) ))
    rm -f "$start"
    if [ "$dauer" -lt 60 ]; then
      local vor; vor=$(cat "$zaehler" 2>/dev/null)
      case "$vor" in (''|*[!0-9]*) vor=0 ;; esac
      echo $(( vor + 1 )) > "$zaehler"
    else
      : > "$zaehler"   # hat echte Arbeit geleistet
    fi
  fi
  # ⚠️ `: > datei` hinterlaesst eine LEERE Datei, keine 0 — `cat` gelingt dann und liefert
  # "", das `|| echo 0` feuert nie, und `[ "" -ge 5 ]` bricht mit «integer expression
  # expected» ab. Stand seit dem Einbau am 21.08. in jedem Logdurchlauf. Deshalb wird der
  # Wert erst gelesen, dann auf eine Zahl geprueft.
  local stand; stand=$(cat "$zaehler" 2>/dev/null)
  case "$stand" in (''|*[!0-9]*) stand=0 ;; esac
  [ "$stand" -ge 5 ] || return 1
  # Ausgesetzt — aber nur eine Stunde, danach neuer Versuch (der Befund kann behoben sein).
  if [ -f "$gemeckert" ] && [ $(( $(date +%s) - $(stat -c %Y "$gemeckert") )) -gt 3600 ]; then
    rm -f "$gemeckert" "$zaehler"; return 1
  fi
  [ -f "$gemeckert" ] || { : > "$gemeckert"
    echo "$(date -u +%H:%M) ⚠️ $n endet immer wieder binnen Sekunden ohne FERTIG — 1 h ausgesetzt (Endlos-Neustart)"; }
  return 0
}

fehlt() {
  [ -f "$1" ] && return 1
  local marke="/tmp/_fehlt_$(basename "$1").marke"
  [ -f "$marke" ] || { echo "$(date -u +%H:%M) ⚠️ FEHLT: $1 — Dienst läuft nicht"; : > "$marke"; }
  return 0
}

# ⛔ NIEMALS `rm -f /tmp/fixer_keepalive.lock` VOR DEM START. Die Sperre wird vom Kernel
# freigegeben, sobald der Halter stirbt — sie zu löschen ist nie nötig und hebt genau den
# Schutz auf, für den sie da ist: der neue Prozess legt eine NEUE Datei an und sperrt einen
# anderen Inode, der alte Halter merkt davon nichts. So liefen am 13.08. zwei Supervisoren
# nebeneinander, und am 09.08. waren es drei mit 52 Runner-Kopien. Läuft schon einer, endet
# der Zweitstart hier von selbst — das ist die richtige Antwort, kein Hindernis.
# ⚠️ 9>&- AN JEDEM KINDSTART — die Wurzel zweier Rätsel dieses Tages.
# Ein `exec 9>datei; flock -n 9` vererbt den Deskriptor an JEDES Kind. Die Sperre gehört
# damit nicht mehr dem Supervisor allein, sondern der ganzen Nachkommenschaft. Folgen,
# beide am 13.08. beobachtet: (1) Der Supervisor stirbt, ein Reiniger lebt weiter — und
# hält die Sperre; jeder neue Start endet mit «läuft bereits», obwohl kein Supervisor
# läuft. Gefunden über /proc/<pid>/fd/9: es war textbild_fix.py. (2) Umgekehrt konnten
# zwei Supervisoren nebeneinander laufen, weil die Sperre zwischen Eltern und Kindern
# hin und her ging. Der Schiedsrichter über die kleinere PID bleibt als zweite Wache
# bestehen; die Ursache ist aber diese Zeile.
# 🔖 EIGENE FASSUNG QUITTIEREN (28.08.2026). Ein laufender Aufseher liest sein Skript
# NICHT neu — der Schleifenrumpf ist beim ersten Durchlauf geparst. Wer einen neuen Waechter
# einträgt, hat ihn deshalb erst nach dem naechsten Neustart wirklich registriert; heute
# standen `bilddubletten` und `wahlversprechen` stundenlang im Skript und liefen nie.
# Der Zeitstempel taugt nicht als Erkennung: `git reset --hard` beim Snapshot-Vorspulen
# setzt die mtime neu, ohne dass sich der Inhalt geaendert haben muss. Also die PRÜFSUMME.
md5sum "$0" 2>/dev/null | cut -d' ' -f1 > /tmp/_fixer_version
# 19.10.2026: gemeinsamer Baustein «Ergebnis statt Log» (Tageswächter sind fällig, wenn ihr ERGEBNIS alt ist, nicht ihr Log)
source "$REPO/automation/lib/tageslauf.sh"
exec 9>/tmp/fixer_keepalive.lock
flock -n 9 || { echo "$(date -u +%H:%M) Supervisor läuft bereits — dieser Start endet."; exit 0; }
while true; do
  # 19.10.2026 (Spähtrupp aufseher AUF-2): die Frühstarter-Blöcke (Farbcode, Familienset, Marke-als-Ware, Kassen-Datum, Kollektion-Mitgliedschaft …) laufen
  # VOR der Token-Erneuerung weiter unten und starben nach einem langen Ausfall mit «HTTP 401» (farbcode_modell, kassen_lieferdatum, kollektion_mitgliedschaft
  # 16 h alt, 18.10. 20:03) — und wegen des reinen Alters-Tors (20 h) ohne Nachholen. Erneuern ist billig und prüft selbst gegen Shopify (`{shop{id}}`):
  # darum ZUERST, jede Runde; die Gates der neun Blöcke fragen zusätzlich absturz_nachholen (Traceback/Error in den letzten Zeilen, ≥ 1 h, ≤ 3×/Tag).
  if [ -f "$REPO/automation/shop_token_refresh.sh" ]; then bash "$REPO/automation/shop_token_refresh.sh" > /dev/null 2>&1
  elif [ -f /tmp/shop_token_refresh.sh ]; then bash /tmp/shop_token_refresh.sh > /dev/null 2>&1; fi
  # 🗓️ TERMINE (27.12.2026): Der Weihnachts-Rueckbau war am 25.12. faellig und geschah am 27.12. abends — die Termine hingen an der Sitzung, und die
  # stand. Faellige Befehle aus automation/termine.json fuehrt jetzt der Aufseher aus (hoechstens einmal erfolgreich, 3 Versuche, eigene Sperre;
  # Regeln im Kopf von termine_lauf.py). VORN, weil spaete Bloecke vor dem naechsten Neustart oft nicht erreicht werden; alle 15 min, im Hintergrund.
  TML=/tmp/termine_lauf.log
  if [ -f "$REPO/automation/termine_lauf.py" ] && [ $(( $(date +%s) - $(stat -c %Y "$TML" 2>/dev/null || echo 0) )) -gt 900 ]; then
    touch "$TML"
    ( cd "$REPO" && setsid bash -c "exec 8>&- 9>&-; exec timeout 2700 python3 automation/termine_lauf.py --lauf" >> "$TML" 2>&1 & )
  fi
  # 06.10.2026: FORTURA-BESTAND ZUERST. Gemessen: Claim 16:37, PAUSE 16:42 (Shopify antwortete nicht), danach 3,5 h kein
  # zweiter Versuch — der Aufseher loggte je Container-Stunde nur ~5 min (18:09–18:13, 19:08–19:12) und erreichte den Block
  # bei Zeile ~2260 nie vor dem nächsten Neustart. Bestand ist Kundenschutz; der Block selbst ist billig (Start im Hintergrund).
  # 📦 FORTURA-BESTAND (04.10.2026 neu): Anspruch (claim, 2 h) getrennt vom Erfolg (stamp, 20 h — setzt fortura_bestand_taeglich.sh
  # bei FERTIG). Gemessen 04.10.: zwei Läufe starben still (06:18, 08:30), still_gestorben sah den zweiten nicht (Log-Zeit ≥ Boot),
  # Bestand 36 h eingefroren. Mit dem Claim holt sich ein toter Lauf nach 2 h von selbst nach — ohne Neustart-Erkennung, ohne 3/Tag.
  # Ersetzt den bisherigen Block «FB=/tmp/fortura_bestand.stamp … fi».
  FB=/tmp/fortura_bestand.stamp; FBC=/tmp/fortura_bestand.claim; FBL=/tmp/fortura_bestand.log
  if [ -f /tmp/fortura_env.sh ] \
     && [ $(( $(date +%s) - $(stat -c %Y "$FB" 2>/dev/null || echo 0) )) -gt 72000 ] \
     && [ $(( $(date +%s) - $(stat -c %Y "$FBC" 2>/dev/null || echo 0) )) -gt 7200 ] \
     && ! ps -eo args --no-headers | awk '$1=="bash" && $2 ~ /fortura_bestand_taeglich\.sh$/ {f=1} END{exit(f?0:1)}'; then
    touch "$FBC"
    ( cd "$REPO" && setsid bash -c "exec 8>&- 9>&-; exec bash automation/fortura_bestand_taeglich.sh" >> "$FBL" 2>&1 & )
    echo "$(date -u +%H:%M) Fortura-Bestand: Tageslauf gestartet (letzter Erfolg vor $(( ( $(date +%s) - $(stat -c %Y "$FB" 2>/dev/null || echo 0) ) / 3600 )) h)"
  fi
  # 🔌 ANSCHLUSS-SEITEN (04.12.2026, Betreiber «auch eigene seite … anschluss cinch und bluetooth mehr eigenschaften»): täglich neue Produkte einstufen und die Tags
  # `anschluss-*` nachführen (die sieben Seiten hängen nur am Tag). Anspruch 2 h, Erfolg 20 h (Muster Fortura). automation/anschluss_seiten.py, Journal 04.12. 🔌
  AN=/tmp/anschluss_seiten.stamp; ANC=/tmp/anschluss_seiten.claim; ANL=/tmp/anschluss_seiten.log
  if [ -f "$REPO/automation/anschluss_taeglich.sh" ] \
     && [ $(( $(date +%s) - $(stat -c %Y "$AN" 2>/dev/null || echo 0) )) -gt 72000 ] \
     && [ $(( $(date +%s) - $(stat -c %Y "$ANC" 2>/dev/null || echo 0) )) -gt 7200 ] \
     && ! ps -eo args --no-headers | awk '$1=="bash" && $2 ~ /anschluss_taeglich\.sh$/ {f=1} END{exit(f?0:1)}'; then
    touch "$ANC"
    ( cd "$REPO" && setsid bash -c "exec 8>&- 9>&-; exec bash automation/anschluss_taeglich.sh" >> "$ANL" 2>&1 & )
    echo "$(date -u +%H:%M) Anschluss-Seiten: Tageslauf gestartet"
  fi
  # 🧾 LEDGER-SCHRUMPF-RÜCKSCHAU (15.10.2026): stündlich die Commits der letzten 26 h — ist ein Ledger in dropship/ bei HEAD noch
  # um ≥ 200 Zeilen und > 50 % geschrumpft gegenüber der Fassung vor dem Schrumpf-Commit, wird es vereinigt und gestaged (der
  # nächste Committer nimmt es mit). Gemessen 15.10.: _cj_nachpruefung.tsv 8'842 → 190 lag unbemerkt auf origin. Erste Verteidigung
  # sind die Git-Hooks (automation/githooks, core.hooksPath); dies ist die zweite. VORN und vor der API-Sperre (Prüfung
  # wf_52c54405: hinten erreichte der Aufseher den Block vor dem Neustart oft nicht), unter der Repo-Sperre (sonst heilte sie
  # mitten in einen offenen Merge), im Hintergrund.
  LSV=/tmp/ledger_schrumpf_verlauf.log
  if [ -f "$REPO/automation/ledger_schrumpf_tor.py" ] && \
     [ $(( $(date +%s) - $(stat -c %Y "$LSV" 2>/dev/null || echo 0) )) -gt 3300 ]; then
    touch "$LSV"
    ( cd "$REPO" && setsid bash -c "exec 8>&- 9>&-; exec flock -w 60 /tmp/git_repo.lock timeout 120 \
        python3 automation/ledger_schrumpf_tor.py --verlauf 26" >> "$LSV" 2>&1 & )
    if tail -n 8 "$LSV" | grep -q " geheilt auf "; then
      echo "$(date -u +%H:%M) ⚠️ $(grep ' geheilt auf ' "$LSV" | tail -n 1)"
    fi
  fi
  # 06.10.2026: billige Hintergrund-Starter ebenfalls VORN (der Aufseher erreicht späte Blöcke vor dem Neustart oft nicht).
  # KATEGORIE-FEIN (06.10.2026, Betreiber «feinkategorie und filter verbessern»): grobe Shopify-Kategorie (Typ-Signal) über die
  # feine Google-Kategorie verfeinern — nur Nachfahren, Titelprobe für Kleid/Rock/Hose/Schmuck/Fitness, Shopifys offizielle
  # Zuordnung. Stündlich versucht (flock gegen Doppel, Export 6 h im Cache, Ledger idempotent — ~100/min, der Erstlauf über
  # ~22k braucht mehrere Container-Stunden), Selbsttest vorher.
  KF=/tmp/kategorie_fein.log
  if [ -f "$REPO/automation/kategorie_fein.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KF" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 3300 ] && ( cd "$REPO" && timeout 30 python3 automation/kategorie_fein.py --selbsttest > /dev/null 2>&1 ); then
      touch "$KF"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_kategorie_fein.lock; flock -n 9 || exit 0; \
          SCHARF=1 CAP=30000 timeout 5400 python3 automation/kategorie_fein.py" >> "$KF" 2>&1 9>&- & )
    fi
  fi
  # GOOGLE-TITEL (21.12.2026, Betreiber «mach mehr verkäufe»; dropship/GOOGLE-TITEL-2112.md): Shop-Zusatz «| LuxeStyle (CH)» aus den
  # SEO-Titeln der Google-Produkte (= Google-Titel). Neuer Versuch 10 min nach der letzten Zeile (29.12.: vorher 55, ein Neustart kostete eine Stunde), nur mit Freigabe dropship/google-titel-2112/frei.txt (Datei
  # weg = Stopp). Auf den Shop-Autopiloten wartet das Werkzeug nur noch, wenn die Marke LX-SEO-OHNE-MARKE-2112 auf main fehlt; höchstens den
  # Tagesdeckel; Exit 10 = wartet → nächste Stunde, Exit 11 = Freigabe abgelaufen, Exit 12 = anderer Schreiblauf hält die Sperre IM
  # Werkzeug (21.12.: Handlauf + Aufseher-Lauf schrieben parallel, 1'497 statt 1'000), Exit 0 = für heute fertig (Tagesmarke).
  GT=/tmp/google_titel_2112.log
  if [ -f "$REPO/automation/google_titel_2112.py" ] && [ -f "$REPO/dropship/google-titel-2112/frei.txt" ] \
     && [ ! -f "/tmp/google_titel_2112_fertig_$(date -u +%F)" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 600 ] && ( cd "$REPO" && timeout 60 python3 automation/google_titel_2112.py --selbsttest > /dev/null 2>&1 ); then
      touch "$GT"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_google_titel_2112.lock; flock -n 9 || exit 0; \
          SCHARF=1 timeout 3000 python3 automation/google_titel_2112.py; rc=\$?; echo \"\$(date -u +%FT%TZ) Exit \$rc\"; \
          [ \$rc -eq 0 ] && touch /tmp/google_titel_2112_fertig_\$(date -u +%F); true" >> "$GT" 2>&1 9>&- & )
    fi
  fi
  # CJ-LAGER (06.10.2026, Betreiber «cj lagerstatus check und dann unser webseite auch bei alle produkten» + «ja ich will» schneller
  # → Grind 4 → 3 Runner): Bestand je Variante (product/query + features=enable_inventory, 1 Anfrage je Produkt) → Bestand 0 =
  # «ausverkauft» (DENY), zurück = CONTINUE. STÜNDLICH als vierter CJ-Verbraucher am gemeinsamen Takt (statt nur im Fenster):
  # er bekommt ~¼ der Anfragen, bis der Tagestopf leer ist, und endet dann sauber. flock gegen Doppel, Ledger idempotent.
  CL=/tmp/cj_lager.log
  # 07.10.2026 (Prüf-Routine 01:45): der Anspruch (touch) galt 55 min — starb der Lauf am Container-Neustart, blieb die
  # Stunde gesperrt. Gemessen: Fenster 00:00–01:30 brachte nur 840 statt 4'000 Prüfungen (Lauf 00:12 tot um ~00:20, Log
  # still bis 01:45). Jetzt: 55 min nur nach SAUBEREM Ende (letzte Zeile «CJ-LAGER: {…}»); gestorben oder im Vorrang-Fenster
  # → 10 min. flock verhindert weiter Doppel, Ledger macht den Neustart idempotent.
  CL_SPERRE=3300
  tail -n 3 "$CL" 2>/dev/null | grep -q '^CJ-LAGER: {' || CL_SPERRE=600
  source "$REPO/automation/cj_vorrang_fenster.sh" 2>/dev/null && cj_vorrang_zeit && CL_SPERRE=600
  if [ -f "$REPO/automation/cj_lager_abgleich.py" ] && [ $(( $(date +%s) - $(stat -c %Y "$CL" 2>/dev/null || echo 0) )) -gt "$CL_SPERRE" ] \
     && ( cd "$REPO" && timeout 30 python3 automation/cj_lager_abgleich.py --selbsttest > /dev/null 2>&1 ); then
    touch "$CL"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_cj_lager.lock; flock -n 9 || exit 0; \
        CAP=4000 timeout 3500 python3 automation/cj_lager_abgleich.py" >> "$CL" 2>&1 9>&- & )
  fi
  # CJ-NUMMERN (27.12.2026): 71 % der Produkte tragen als Artikelnummer nicht die CJ-Nummer — Video-Vorrat, Bewertungen und Reels
  # übersprangen sie wortlos. cj_pid_aufloesen.py leitet sie OHNE CJ-Punkte aus dem Lager-Export ab (fail-closed: > 0,5 % falsch →
  # schreibt nichts). Einmal je neuem Export (Marke älter als die Datei), ~16 s, flock gegen Doppel.
  CP=/tmp/cj_pid_aufloesen.log
  if [ -f "$REPO/automation/cj_pid_aufloesen.py" ] && [ -s /tmp/cj_lager_export.jsonl ] \
     && { [ ! -e /tmp/cj_pid_aufloesen.marke ] || [ /tmp/cj_lager_export.jsonl -nt /tmp/cj_pid_aufloesen.marke ]; }; then
    touch /tmp/cj_pid_aufloesen.marke
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_cj_pid.lock; flock -n 9 || exit 0; \
        timeout 600 nice -n 10 python3 automation/cj_pid_aufloesen.py" >> "$CP" 2>&1 9>&- & )
  fi
  # ALTER-IM-FARBWERT (06.10.2026, Verbesserungsrunde): «White-6 TO 9M» als einzige Option → Farbe + neue Option «Grösse»
  # («6–9 Monate»); liest den täglichen Optionen-Export von farbmuster_filter.py, nur eindeutige Fälle, Ledger.
  AF=/tmp/alter_im_farbwert.log
  if [ -f "$REPO/automation/alter_im_farbwert.py" ] && [ -s /tmp/farbmuster_export.jsonl ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$AF" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$AF"; } \
     && ( cd "$REPO" && timeout 30 python3 automation/alter_im_farbwert.py --selbsttest > /dev/null 2>&1 ); then
    touch "$AF"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_alter_im_farbwert.lock; flock -n 9 || exit 0; \
        SCHARF=1 timeout 3000 python3 automation/alter_im_farbwert.py" >> "$AF" 2>&1 9>&- & )
  fi
  # FARBCODE-MODELL (09.10.2026, «weiter»): Lieferanten-Artikelcodes im Farb-/Ausführungsfeld («QW121», «040401», gemischt mit
  # «Blau») → «Modell N» bzw. nächste Nummer der vorhandenen Serie; 155/0 am 09.10. Liest denselben Optionen-Export, Selbsttest
  # = Kanarien + py=js über alle Optionswerte (Importer filtern selbst: farbcode_modell.mjs). Regel data/farbcode_modell_regel.json.
  FC=/tmp/farbcode_modell.log
  if [ -f "$REPO/automation/farbcode_modell.py" ] && [ -s /tmp/farbmuster_export.jsonl ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$FC" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$FC"; } \
     && ( cd "$REPO" && timeout 300 python3 automation/farbcode_modell.py --selbsttest > /dev/null 2>&1 ); then
    touch "$FC"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_farbcode_modell.lock; flock -n 9 || exit 0; \
        SCHARF=1 lauf_mit_logstempel $FC 3000 bash automation/shopify_schranke.sh python3 automation/farbcode_modell.py" >> "$FC" 2>&1 9>&- & )
  fi
  # FARBCODE-PRAEFIX (10.10.2026, Verbesserungsrunde): Code VOR der Farbe («646 Schwarz», «2350 Black», «2GS8111G Brown») →
  # nur die Farbe; farbcode_modell prüft nur Werte ohne Leerzeichen, der Importer-Helfer ohneCode() nur Codes mit Grossbuchstaben
  # vorn. 396 aktive gemessen. Selbsttest = Kanarien + py=js; Importer filtern selbst (farbcode_praefix.mjs).
  FP=/tmp/farbcode_praefix.log
  if [ -f "$REPO/automation/farbcode_praefix.py" ] && [ -s /tmp/farbmuster_export.jsonl ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$FP" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$FP"; } \
     && ( cd "$REPO" && timeout 300 python3 automation/farbcode_praefix.py --selbsttest > /dev/null 2>&1 ); then
    touch "$FP"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_farbcode_praefix.lock; flock -n 9 || exit 0; \
        SCHARF=1 lauf_mit_logstempel $FP 3000 bash automation/shopify_schranke.sh python3 automation/farbcode_praefix.py" >> "$FP" 2>&1 9>&- & )
  fi
  # FAMILIENSET-AUSWAHL (10.10.2026, «weiter»): Familien-/Partnerlook-Sets («Gray-Father S», «Mother's Size L») → «Grau · Papa S»,
  # Option «Ausführung & Grösse»; streng über familienset_werte.mjs (= Importer). Search Console: «familien-weihnachtspyjama»
  # Pos. 26, Saison bis Dezember. Selbsttest = Übersetzer (tools/varianten_deutsch.mjs) + Kanarien.
  FS=/tmp/familienset_auswahl.log
  if [ -f "$REPO/automation/familienset_auswahl.py" ] && [ -s /tmp/farbmuster_export.jsonl ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$FS" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$FS"; } \
     && ( cd "$REPO" && timeout 120 python3 automation/familienset_auswahl.py --selbsttest > /dev/null 2>&1 ); then
    touch "$FS"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_familienset_auswahl.lock; flock -n 9 || exit 0; \
        SCHARF=1 lauf_mit_logstempel $FS 1800 bash automation/shopify_schranke.sh python3 automation/familienset_auswahl.py" >> "$FS" 2>&1 9>&- & )
  fi
  # MARKE-ALS-WARE (10.10.2026, «weiter»): Fremdmarke als Ware im Titel («Harrods Keramik-Tasse» mit Logo, seit 24.09. bekannt,
  # nur aus der Herbst-Reihe genommen; «Xbox 360 Wireless Controller» in Fake-Verpackung; «iPhone 12» = Smartwatch). Neue Treffer
  # (ohne Kompatibilität, ohne Lizenz-SKU) → Tag marken-pruefen (google_sperrtags_durchsetzen nimmt sie aus Google) + Liste
  # dropship/MARKE-ALS-WARE.md zum Sichten. Importer sperren selbst (marke_als_ware.mjs). Selbsttest = Kanarien py + js.
  MW=/tmp/marke_als_ware.log
  if [ -f "$REPO/automation/marke_als_ware.py" ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$MW" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$MW"; } \
     && ( cd "$REPO" && timeout 60 python3 automation/marke_als_ware.py --kanarien > /dev/null 2>&1 \
          && timeout 60 /opt/node22/bin/node automation/marke_als_ware.mjs --test > /dev/null 2>&1 ); then
    touch "$MW"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_marke_als_ware.lock; flock -n 9 || exit 0; \
        SCHARF=1 lauf_mit_logstempel $MW 1800 bash automation/shopify_schranke.sh python3 automation/marke_als_ware.py" >> "$MW" 2>&1 9>&- & )
  fi
  # LIZENZ-BILD-WACHE (05.12.2026, Sweep über 2'936 Uhren-Hauptbilder: 2 Nachbauten «CHANFL»/«DIESEL DZ 7313» und 5 Uhren mit «SWISS MADE/BRAND/DESIGN»
  # auf dem Zifferblatt chinesischer Ware; Journal 05.12. 🔎). Liest das Hauptbild NEUER Uhren (Zifferblatt-Schrift; Taschen/Armbänder/Kinder
  # brachten 22 von 22 Fehlalarme und sind nicht dabei; Fortschritt in dropship/_bild_lizenz_sweep_done.txt, höchstens 1500 je Lauf, ein Arbeiter, nice). Treffer OHNE Urteil → Tag
  # `marken-pruefen` (raus aus Google; KEIN Draft — rund jeder zweite Treffer ist ein Fehltreffer, Urteil nur am Bild: dropship/_bild_lizenz_sweep_urteil.tsv).
  # Sperre /tmp/lock_bild_lizenz.lock gilt auch für den Durchlauf von Hand. Die Zeile erscheint nur bei ⚠️/unklar (ungesichtete Treffer melden sich weiter).
  LZB=/tmp/bild_lizenz_wache.log
  if [ -f "$REPO/automation/bild_lizenz_sweep.py" ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$LZB" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$LZB"; } \
     && command -v tesseract > /dev/null 2>&1 \
     && ( cd "$REPO" && OCR_ARBEITER=1 timeout 250 python3 automation/bild_lizenz_sweep.py --selbsttest > /dev/null 2>&1 ); then
    touch "$LZB"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_bild_lizenz.lock; flock -n 9 || exit 0; \
        SCHARF=1 lauf_mit_logstempel $LZB 3300 bash automation/shopify_schranke.sh nice -n 10 python3 automation/bild_lizenz_sweep.py --wache" >> "$LZB" 2>&1 9>&- & )
  fi
  if [ -s "$LZB" ] && tail -n 1 "$LZB" | grep -qE "⚠️ LIZENZ-BILD|unklar"; then
    echo "$(date -u +%H:%M) $(tail -n 1 "$LZB")"
  fi
  # KASSEN-LIEFERDATUM (10.10.2026, Kaufweg-Test): Kasse «Zustellung 20. Okt» vs Produktseite «26. Okt – 9. Nov» — Bearbeitungszeit
  # P1D, CJ versendet nach Median 2 / bis 5 Werktagen. Nur lesen; Stand → dropship/_kassen_lieferdatum.json → Ampel «KASSEN-DATUM».
  KL=/tmp/kassen_lieferdatum.log
  if [ -f "$REPO/automation/kassen_lieferdatum_wache.py" ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$KL" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$KL"; }; then
    touch "$KL"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_kassen_lieferdatum.lock; flock -n 9 || exit 0; \
        timeout 300 python3 automation/kassen_lieferdatum_wache.py" >> "$KL" 2>&1 9>&- & )
  fi
  # KOLLEKTION-MITGLIEDSCHAFT (10.10.2026): «Geschenke bis CHF 30» zeigte 9'259 statt 400 Artikel — Shopify hatte die Mitgliedschaft
  # nach dem Regelwechsel vom 05.10. nie neu berechnet. Nur lesen: Tag-Kollektionen, Stichprobe nach Titel + teuerste gegen die
  # eigene Regel → dropship/KOLLEKTION-MITGLIEDSCHAFT.md; Reparatur von Hand mit kollektion_neu_anlegen.py (neue Kollektions-ID).
  KM=/tmp/kollektion_mitgliedschaft.log
  if [ -f "$REPO/automation/kollektion_mitgliedschaft_wache.py" ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$KM" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$KM"; }; then
    touch "$KM"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_kollektion_mitgliedschaft.lock; flock -n 9 || exit 0; \
        timeout 1500 python3 automation/kollektion_mitgliedschaft_wache.py" >> "$KM" 2>&1 9>&- & )
  fi
  # PLATZHALTER-OPTION (09.10.2026, «verbessere mehr»): Ein-Varianten-Ware mit «Variante / Standard» zeigte ein Wahlfeld mit
  # einem Knopf (1'063 Produkte) und sperrte den Auswahl-Nachrüster aus → Option weg (Default Title), Rücklesen ID/SKU/Preis.
  # Importer legen seit 09.10. selbst «Title / Default Title» an; dieser Lauf fängt Nachzügler. Liest denselben Optionen-Export.
  PH=/tmp/platzhalter_option.log
  if [ -f "$REPO/automation/platzhalter_option.py" ] && [ -s /tmp/farbmuster_export.jsonl ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$PH" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$PH"; }; then
    touch "$PH"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_platzhalter_option.lock; flock -n 9 || exit 0; \
        SCHARF=1 lauf_mit_logstempel $PH 3000 bash automation/shopify_schranke.sh python3 automation/platzhalter_option.py" >> "$PH" 2>&1 9>&- & )
  elif [ -s "$PH" ]; then
    Z=$(grep '^PLATZHALTER' "$PH" | tail -n 1); [ -n "$Z" ] && echo "$(date -u +%H:%M) $Z"
  fi
  # GRUPPENSTEMPEL-TYP (09.10.2026, Verbesserungsrunde): CJ-Gruppe «elektronik» stempelte Uhren/Uhrenarmbänder mit Typ «Elektronik»
  # → 1'089 fehlten in der Menü-Kollektion «Schmuck & Uhren» (Typ-Regel). Typ aus Shopify-Kategorie aa-6 + Titelwort, Sperre wie
  # produkttyp_vereinheitlichen; Selbsttest = Kanarien + py=js. Importer korrigiert selbst (gruppenstempel_typ.mjs).
  GS=/tmp/gruppenstempel_typ.log
  if [ -f "$REPO/automation/gruppenstempel_typ.py" ] && { [ $(( $(date +%s) - $(stat -c %Y "$GS" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$GS"; } \
     && ( cd "$REPO" && timeout 600 python3 automation/gruppenstempel_typ.py --selbsttest > /dev/null 2>&1 ); then
    touch "$GS"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_gruppenstempel_typ.lock; flock -n 9 || exit 0; \
        SCHARF=1 lauf_mit_logstempel $GS 3000 bash automation/shopify_schranke.sh python3 automation/gruppenstempel_typ.py" >> "$GS" 2>&1 9>&- & )
  fi
  # VARIANTENWERT-KI (09.10.2026, «weiter»): englische Auswahlwerte, die keine Tabelle kennt («Black Without Chest Pad») →
  # auswahl_werte.uebersetze_ki (harte Prüfung + Zweitprüfer, Ledger). Besuchte Seiten zuerst, MAX 60/Tag (Groq-Kontingent
  # teilt sich der Bestell-Bildvergleich). Optionen-Export wie alter_im_farbwert; Selbsttest beider Bausteine als Tor.
  VK=/tmp/variantenwert_ki.log
  if [ -f "$REPO/automation/variantenwert_ki.py" ] && [ -s /tmp/farbmuster_export.jsonl ] \
     && { [ $(( $(date +%s) - $(stat -c %Y "$VK" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$VK"; } \
     && ( cd "$REPO" && timeout 300 python3 automation/variantenwert_ki.py --selbsttest > /dev/null 2>&1 ); then
    touch "$VK"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_variantenwert_ki.lock; flock -n 9 || exit 0; \
        SCHARF=1 MAX=60 lauf_mit_logstempel $VK 3300 bash automation/shopify_schranke.sh python3 automation/variantenwert_ki.py" >> "$VK" 2>&1 9>&- & )
  fi
  # KLEIDER-MERKMALE (06.10.2026, Betreiber «Länge + Ärmel aus Titel»): shopify.skirt-dress-length-type / sleeve-length-type
  # aus eindeutigen Titelwörtern, nur erlaubte Kategorien, nie überschreiben. Täglich (neue Feinkategorien → neue Kandidaten).
  KM=/tmp/kleider_merkmale.log
  if [ -f "$REPO/automation/kleider_merkmale.py" ] && { [ $(( $(date +%s) - $(stat -c %Y "$KM" 2>/dev/null || echo 0) )) -gt 72000 ] || absturz_nachholen "$KM"; } \
     && ( cd "$REPO" && timeout 30 python3 automation/kleider_merkmale.py --selbsttest > /dev/null 2>&1 ); then
    touch "$KM"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_kleider_merkmale.lock; flock -n 9 || exit 0; \
        SCHARF=1 timeout 1800 python3 automation/kleider_merkmale.py" >> "$KM" 2>&1 9>&- & )
  fi
  # 🤖 HANDY-BOT (07.10.2026, Betreiber «entwickle eine bot für automation»): holt Befehle vom ntfy-Thema «<thema>-befehl»,
  # antwortet (nur lesen), und schickt einmal am Morgen den Tagesbericht. Am RUNDENBEGINN, weil Befehle sonst erst nach einer
  # ganzen Runde beantwortet würden (Lehre 06.10.: hintere Blöcke erreicht der Aufseher je Container-Stunde kaum).
  if [ -f "$REPO/automation/handy_bot.py" ]; then
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_handy_bot.lock; flock -n 9 || exit 0; \
        timeout 240 python3 automation/handy_bot.py --abholen; timeout 300 python3 automation/handy_bot.py --tagesbericht" \
        >> /tmp/handy_bot.log 2>&1 9>&- & )
  fi
  # 🧠 KNOWLEDGE-BASE-WACHE (07.10.2026): die App «Knowledge Base» legt Fakten mit KI-Vorschlägen an (06.10. falsch: «ohne
  # Zwischenhändler», «50–70 % unter Boutiquen», Geschenkverpackung ja). Täglich: neue/abweichende Fakten melden, nichts schreiben.
  if [ -f "$REPO/automation/knowledge_base_fakten.py" ] && [ ! -f /tmp/kb_wache_$(date -u +%F) ]; then
    touch "/tmp/kb_wache_$(date -u +%F)"
    ( cd "$REPO" && timeout 120 python3 automation/knowledge_base_fakten.py --wache >> /tmp/knowledge_base_wache.log 2>&1 & )
  fi
  # 🎯 CJ-SUCHE (13.10.2026, K8): Tageszahlen des Relevanz-Tors der CJ-Suchaufträge (Suchen · irrelevant verworfen · #ohne-treffer ·
  # angelegt; rote Kanarien → «⛔ RELEVANZ-TOR ROT»). Liest nur Dateien (kein CJ-/Shopify-Aufruf). Einmal am Tag ab 22 UTC, damit
  # die Zahl den Tag abdeckt; den roten Fall meldet die Ampel (cj_suche_tor) schon stündlich.
  if [ "$(date -u +%H)" -ge 22 ] && [ -f "$REPO/automation/cj_sku_import.mjs" ] && [ ! -f /tmp/cj_suche_stand_$(date -u +%F) ]; then
    touch "/tmp/cj_suche_stand_$(date -u +%F)"
    echo "$(date -u +%H:%M) $( ( cd "$REPO" && timeout 60 /opt/node22/bin/node automation/cj_sku_import.mjs --stand ) 2>/dev/null || echo "CJ-SUCHE: --stand unklar")"
  fi
  # ⚠️ HERZSCHLAG GLEICH ZU RUNDENBEGINN (29.08.2026). Bis heute stand er nur GANZ AM ENDE
  # der Runde (vor dem sleep 120). Eine Runde dauert aber laenger als die 10-Minuten-Schwelle,
  # gegen die engine_keepalive prueft — allein die 13 Reiniger werden mit je 10 s Abstand
  # gestartet, dazu kommen Katalog-Laeufe. Folge: Der Aufseher galt bei JEDEM Lauf als
  # «haengt (Herzschlag kalt)» und wurde getoetet und neu gestartet — mitten in der Arbeit,
  # immer wieder. Live beobachtet: Herzschlag 398'301 s alt, waehrend der Aufseher gerade
  # Waechter startete und ins Log schrieb.
  # Der Herzschlag bedeutet «ich mache Fortschritt», nicht «ich bin fertig». Er gehoert
  # deshalb an den ANFANG der Runde und wird am Ende erneut geschrieben.
  date +%s > /tmp/_fixer_herzschlag
  bash "$REPO/automation/ocr_waisen.sh" 2>/dev/null   # 30.09.2026: verwaiste tesseract (Last-Stau) — jede Runde
  # ZWEITE WACHE, unabhängig von flock. Am 13.08. liefen zweimal zwei Supervisoren, obwohl
  # beide dieselbe Sperrdatei offen hatten UND die Sperre nachweislich gehalten wurde — die
  # flock-Semantik über exec/setsid/geerbte Deskriptoren hinweg ist hier offenbar nicht
  # verlässlich. Deshalb entscheidet ein zweites Kriterium: Der ÄLTESTE Supervisor gewinnt,
  # wer einen älteren sieht, tritt ab.
  #
  # ⚠️ 20.08.2026 — DIESE WACHE WAR SELBST DIE URSACHE DER AUSFÄLLE. Sie verglich
  # PID-NUMMERN («wer eine kleinere PID sieht, tritt ab») und setzte damit voraus, dass
  # eine kleinere PID einen älteren Prozess bedeutet. **Der PID-Zähler läuft um.** In diesem
  # Container standen gleichzeitig PID 3601 (50 Minuten alt) und PID 29404 (70 Minuten alt) —
  # die KLEINERE Nummer gehörte dem JÜNGEREN Prozess. Der wirklich älteste Supervisor sah
  # daraufhin eine «kleinere PID», hielt sich für den Zweitstart und trat ab; übrig blieb der
  # jüngere. Beobachtet als «21:20 älterer Supervisor läuft weiterhin (PID 11195 tritt ab)»,
  # wobei 11195 der älteste war. Weil jeder Neustart die Konstellation neu würfelt, stand der
  # Aufseher immer wieder still — und mit ihm ALLE täglichen Qualitäts-Wächter.
  # Entschieden wird jetzt nach LAUFZEIT (etimes, Sekunden seit Start). Die ist monoton und
  # kennt keinen Überlauf. Die PID bleibt nur noch Schiedsrichter bei exakt gleicher Laufzeit —
  # dort genügt sie, weil beide Seiten dieselbe Antwort erhalten.
  # ⚠️ 29.08.2026 — ZWEI FALLEN IN DIESEN VIER ZEILEN, beide gemessen statt vermutet.
  #
  # 1. EIN LEERES `mysec` KIPPT DEN VERGLEICH VON ZAHLEN AUF ZEICHENKETTEN. `mysec` kommt aus
  #    `ps -o etimes= -p $$`; scheitert dieser Aufruf einmal (Last, Fork-Grenze), ist die
  #    Variable leer, und awk vergleicht `$2 > ""` als STRING — das ist für jede Laufzeit wahr.
  #    Dann gilt JEDER andere Supervisor als älter. Sichtbar wurde es an der Logzeile «älterer
  #    Supervisor ist inzwischen weg — PID 30992 übernimmt»: **55-mal an einem Tag, immer mit
  #    DERSELBEN PID**, während durchgehend genau ein Aufseher lief (Laufzeit 8,7 h,
  #    Herzschlag 78 s). Es wurde also nie etwas übernommen.
  #    Harmlos war nur der Zweig, der zufällig zog. Der andere hätte `exit 0` ausgeführt und
  #    einen gesunden Aufseher beendet, weil ein `ps` nichts zurückgab — dieselbe Klasse wie
  #    «eine PID ist ein Name, kein Zeitstempel» (20.08.), nur eine Ebene tiefer: **eine
  #    fehlgeschlagene Messung darf nicht als Messwert weiterlaufen.**
  #    Jetzt: Ist `mysec` keine Zahl, wird die Prüfung diese Runde ÜBERSPRUNGEN. Die
  #    flock-Sperre trägt ohnehin; dieses Netz darf nie selbst zur Ursache werden.
  #
  # 2. FORKS TRAGEN DIE KOMMANDOZEILE DES ELTERNPROZESSES. Am 27.08. wurde dafür in
  #    `engine_keepalive.sh` die Sitzungs-Regel eingeführt (nur `pid == sid` ist ein echter
  #    Aufseher) — **hier fehlte sie**, dieselbe Lehre am Geschwister-Ort unangewandt.
  #    Der per `setsid` gestartete Aufseher ist Sitzungsführer, seine Forks sind es nie.
  mysec="$(ps -o etimes= -p $$ | tr -d ' ')"
  case "$mysec" in
    ''|*[!0-9]*) aeltere=0 ;;          # Messung fehlgeschlagen -> KEIN Befund
    *) aeltere=$(ps -eo pid,sid,etimes,args --no-headers \
         | awk -v me=$$ -v mysec="$mysec" \
           '$1==$2 && $4=="bash" && $5 ~ /fixer_keepalive\.sh$/ && $1 != me \
            && ($3+0 > mysec+0 || ($3+0 == mysec+0 && $1 < me)) {n++} END{print n+0}') ;;
  esac
  # ⚠️ NICHT SOFORT ABTRETEN. Die erste Fassung dieser Regel beendete den jüngeren
  # Supervisor auf der Stelle — und wenn der ältere Sekunden später starb, lief GAR KEINER
  # mehr. Genau das geschah am 14.08. um 01:22. Deshalb wird nach einer Pause noch einmal
  # nachgesehen: nur wer dann immer noch einen älteren findet, tritt ab. Seit der geerbte
  # Deskriptor geschlossen wird (9>&-), trägt ohnehin wieder die flock-Sperre; diese Regel
  # ist nur noch das Netz darunter und darf deshalb nie zur Ursache eines Ausfalls werden.
  if [ "$aeltere" -gt 0 ]; then
    sleep 5
    mysec="$(ps -o etimes= -p $$ | tr -d ' ')"
    case "$mysec" in
      ''|*[!0-9]*) aeltere=0 ;;
      *) aeltere=$(ps -eo pid,sid,etimes,args --no-headers \
           | awk -v me=$$ -v mysec="$mysec" \
             '$1==$2 && $4=="bash" && $5 ~ /fixer_keepalive\.sh$/ && $1 != me \
              && ($3+0 > mysec+0 || ($3+0 == mysec+0 && $1 < me)) {n++} END{print n+0}') ;;
    esac
    if [ "$aeltere" -gt 0 ]; then
      echo "$(date -u +%H:%M) älterer Supervisor läuft weiterhin (PID $$ tritt ab)"
      exit 0
    fi
    echo "$(date -u +%H:%M) älterer Supervisor ist inzwischen weg — PID $$ übernimmt"
  fi
  # ZUERST das Shopify-Token frisch halten. Es ist nur ~24 h gültig; läuft es ab, scheitern ALLE
  # Reiniger lautlos («keine Daten») und der Supervisor startet sie endlos ins Leere.
  # Repo-Fassung hat Vorrang: der Snapshot-Rewind stellt unter /tmp alte Staende her.
  if [ -f "$REPO/automation/shop_token_refresh.sh" ]; then bash "$REPO/automation/shop_token_refresh.sh"
  elif [ -f /tmp/shop_token_refresh.sh ]; then bash /tmp/shop_token_refresh.sh; fi

  # ── TOR: KEIN SCHREIBEN OHNE ANTWORTENDE API (05.09.2026) ───────────────────────────
  # Am 05.09. war die Custom-App weg ("app_not_installed"); das Token liess sich nicht mehr
  # erneuern. Gemessen ignorieren 68 der schreibenden Werkzeuge die OBERE Fehlerebene der
  # GraphQL-Antwort: faellt die Auth aus, kommt `data:null` ohne `userErrors` zurueck — der
  # Lauf haelt das fuer Erfolg und quittiert. Belegt an zwei POD-Produkten, die zweimal als
  # «ersetzt» im Ledger stehen und den alten Lieferblock live weitertragen. Eine falsche
  # Quittung ueberspringt den Fall FUER IMMER, also ist ein toter Zugang gefaehrlicher als
  # ein stiller Stillstand. Der Aufseher prueft deshalb EINMAL je Runde, ob die API
  # ueberhaupt antwortet, und laesst die Waechter sonst gar nicht erst los.
  if [ -s /tmp/cj_shop_token.txt ]; then
    _api=$(curl -s -o /dev/null -w '%{http_code}' --max-time 25 \
      -X POST "https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json" \
      -H "X-Shopify-Access-Token: $(cat /tmp/cj_shop_token.txt)" \
      -H 'Content-Type: application/json' --data-binary '{"query":"{shop{id}}"}' 2>/dev/null)
  else
    _api=000
  fi
  if [ "$_api" != "200" ]; then
    # ⚠️ Nicht bei JEDER Runde melden: alle 2 Minuten dieselbe Zeile sind ueber Nacht ~700
    # Wiederholungen, und eine Meldung, die sich staendig wiederholt, liest niemand mehr
    # (Lehre 29.08.). Voll melden beim ERSTEN Mal und danach hoechstens alle 30 Minuten.
    _jetzt=$(date -u +%s); _letzt=$(cat /tmp/_api_tot_gemeldet 2>/dev/null || echo 0)
    case "$_letzt" in ''|*[!0-9]*) _letzt=0;; esac
    if [ $((_jetzt - _letzt)) -ge 1800 ]; then
      echo "$(date -u +%H:%M) ⛔ SHOPIFY ANTWORTET NICHT (HTTP $_api) — Waechter werden NICHT gestartet."
      echo "$(date -u +%H:%M)    Grund pruefen: Custom-App installiert? Token erneuerbar? Danach laeuft alles von selbst weiter."
      echo "$_jetzt" > /tmp/_api_tot_gemeldet
    fi
    # 15.10.2026: ohne --einmal startete das die ENDLOS-Schleife von autocommit.sh — der Aufseher hing dort, solange Shopify schwieg.
    [ -x "$REPO/automation/autocommit.sh" ] && flock -w 120 /tmp/git_repo.lock bash "$REPO/automation/autocommit.sh" --einmal >/dev/null 2>&1
    sleep 120
    continue
  fi
  # Erholung ausdruecklich melden — sonst merkt niemand, dass es wieder laeuft.
  if [ -f /tmp/_api_tot_gemeldet ]; then
    echo "$(date -u +%H:%M) ✅ Shopify antwortet wieder — Waechter laufen weiter."
    rm -f /tmp/_api_tot_gemeldet
  fi

  # ── MOTOREN SELBST AM LEBEN HALTEN (29.08.2026) ─────────────────────────────────────
  # Bis heute hing die ganze Motorenschicht an der stuendlichen Routine: Nur SIE rief
  # engine_keepalive.sh auf. Antwortet die Session eine Weile nicht — Turn-Reaping,
  # Kontextende, ein haengender Aufruf — stehen CJ-Runner, Reel-Motor, Hygiene und
  # Auto-Committer, und niemand im Container merkt es. Der Aufseher lebt zwar weiter, aber
  # er startet nur seine eigenen Waechter, nicht die Motoren.
  # Jetzt ruft er sie alle 20 Minuten selbst nach. Damit ist die Schichtung vollstaendig:
  #   Stundenroutine  →  haelt den AUFSEHER      (ausserhalb des Containers, rewind-fest)
  #   Aufseher        →  haelt die MOTOREN       (hier)
  #   Motoren         →  halten ihre eigene Arbeit
  # ⚠️ OHNE_AUFSEHER=1 ist PFLICHT: Ohne den Schalter wuerde engine_keepalive den Aufseher
  # pruefen — und einen mit kaltem Herzschlag toeten. Der Aufseher schreibt aber genau
  # waehrend dieses Aufrufs keinen Herzschlag. Er wuerde sich selbst erschlagen.
  MOT=/tmp/_motoren_nachgezogen
  ALTER_MOT=$(( $(date +%s) - $(stat -c %Y "$MOT" 2>/dev/null || echo 0) ))
  if [ "$ALTER_MOT" -gt 1200 ] && [ -f "$REPO/automation/engine_keepalive.sh" ]; then
    date +%s > "$MOT"
    # 27.11.2026: kein zweiter engine_keepalive neben einem laufenden (Hook/Routine) — gleiche argv-Prüfung wie autostart.sh;
    # gemessen: identische «BOT STILL seit 592 h»-Zeilen in _vom_hook.log UND _vom_aufseher.log (Doppellauf = doppelte CJ-Aufrufe).
    if ps -eo args --no-headers | awk '$1=="bash" && $2 ~ /engine_keepalive\.sh$/ {f=1} END{exit(f?0:1)}'; then
      echo "$(date -u +%H:%M) engine_keepalive läuft bereits — übersprungen"
    else
      ( cd "$REPO" && OHNE_AUFSEHER=1 timeout 300 bash automation/engine_keepalive.sh \
          >> /tmp/engine_keepalive_vom_aufseher.log 2>&1 ) &
      echo "$(date -u +%H:%M) Motoren nachgezogen (durch den Aufseher)"
    fi
  fi

  # Bestell-/Fulfill-Runner (Shell) mitlaufen lassen
  # 01.09.: REPO-Fassung starten, nicht /tmp — ein /tmp-Wipe hat den Bestell-Runner sonst
  # dauerhaft still gelegt («No such file or directory» im Log), und niemand merkte es.
  pgrep -f "cj_fulfill_runner.sh" >/dev/null || { setsid bash "$REPO/automation/cj_fulfill_runner.sh" >> /tmp/cj_fulfill_runner.log 2>&1 9>&- & echo "$(date -u +%H:%M) restart cj_fulfill_runner (Repo-Fassung)"; }
  # 27.12.2026: VOR die Reiniger-Schleife gezogen. Gemessen nach dem Neustart 20:02 UTC: 13 Reiniger im 10-s-Abstand, der Bestell-Runner
  # erst um 20:04 — Bestellungen warten nie auf Hygiene.
  for p in default_variant_fix textbild_fix bild_klein_fix cj_verfuegbarkeit cj_varianten_wache coll_live_check sku_dup_scan promo_aus_beschreibung gfeed_restore farbe_metafeld cj_versand_ch_guard seo_versandschwelle_fix versandschwelle_blog_kollektion google_sperrtags_durchsetzen helvetismen_tags unpublizierte_finden lagerstand_hygiene; do
    [ -f /tmp/$p.py ] || continue
    pgrep -f "$p.py" >/dev/null && continue
    # ABKÜHLZEIT: Reiniger, die durchlaufen und fertig werden, dürfen nicht alle 2 Minuten
    # neu starten — sie würden den ganzen Katalog im Dauerlauf erneut abfragen und Shopify
    # grundlos drosseln. Erst wenn das Log COOLDOWN Sekunden alt ist, gibt es einen neuen Lauf.
    if [ -f /tmp/$p.log ]; then
      ALTER=$(( $(date +%s) - $(stat -c %Y /tmp/$p.log 2>/dev/null || echo 0) ))
      # ⚠️ 21.09.2026: 1800 s → 14400 s. Der Container startet ETWA STUENDLICH neu (gemessen
      # 07:10, 08:09, 09:08, 09:14 je «up 0 min»); mit 30 min Abkuehlzeit begann jeder dieser
      # Katalog-Scanner (sku_dup_scan sammelt alle 51'000, textbild_fix, farbe_metafeld …)
      # nach JEDEM Neustart von vorn und kam nie durch — bei 60-100 Punkten je Seite gegen
      # einen Eimer von 2'000. Es sind Tagesreiniger, keine Bestellwaechter: vier Stunden
      # Abstand kosten nichts und lassen den Eimer den uebrigen Waechtern.
      [ "$ALTER" -lt "${COOLDOWN:-14400}" ] && continue
    fi
    # GESTAFFELT STARTEN (11.08.2026): Werden alle dreizehn Reiniger in derselben Schleifen-
    # runde geweckt, scannen sie gemeinsam 29'000 Produkte und leeren Shopifys Abfragebudget
    # in Sekunden. Danach antwortet die API mit «Throttled» — und die Helfer deuten das, je
    # nach Bauart, als «keine Daten». Genau so wurde eben eine Auswertung mit «0 Produkte ab
    # CHF 300» beendet, obwohl es Hunderte sind. Zehn Sekunden Abstand kosten nichts und
    # halten das Budget flach. (Dieselbe Lehre wie beim gestaffelten CJ-Runner-Start.)
    # ⚠️ 21.09.2026 — SCHRANKE: hoechstens ZWEI Shopify-Waechter zugleich. Gemessen um 09:44:
    # drei laufende Reiniger hielten den Eimer bei 15/2000, und ein vierter starb trotz
    # gerechneter Wartezeit mit «12x gedrosselt (Eimer dauerhaft leer)». Geduld je Waechter
    # reicht nicht, wenn sich alle gleichzeitig den Nachlauf von 100 Punkten/s teilen — nur
    # eine Schranke von aussen (zwei flock-Plaetze, die anderen warten bis 15 min) laesst
    # jeden Lauf durchkommen. Der Platz wird per exec-Deskriptor an python vererbt und beim
    # Prozessende vom Kernel freigegeben. ⚠️ NICHT inline in den bash -c-String schreiben —
    # 10:11–16:20 stand sie dort und startete SECHS STUNDEN keinen Waechter (Quoting-Ebenen,
    # siehe Kopf von shopify_schranke.sh).
    # 27.11.2026: gfeed_restore NUR als Trockenlauf — der Google-Kanal gehoert dem GMC-Schaufenster
    # (origin/main gmc-schaufenster.yml, Budget 78'000 Varianten); Rueckholen nur dort (PHASE=aufnehmen).
    GDRY=""; [ "$p" = gfeed_restore ] && GDRY=1
    DRY=$GDRY SCHRANKE_NAME=reiniger_slot SCHRANKE_PLAETZE=1 setsid bash "$REPO/automation/shopify_schranke.sh" python3 /tmp/$p.py >> /tmp/$p.log 2>&1 9>&- & echo "$(date -u +%H:%M) restart $p"
    sleep 10
  done
  # Website-Hygiene (Lieferanten-Leaks aus Kundentexten) mitlaufen lassen
  [ -f /tmp/website_hygiene_runner.sh ] && { pgrep -f "/tmp/website_hygiene_runner.sh" >/dev/null || { setsid bash /tmp/website_hygiene_runner.sh >> /tmp/website_hygiene_runner.log 2>&1 9>&- & echo "$(date -u +%H:%M) restart website_hygiene"; }; }
  # Social-Autopilot + Reel-Motor: liegen jetzt IM REPO (nicht mehr nur /tmp), überleben also
  # den nächsten Wipe. Beide haben eine eigene flock-Sperre, ein Doppelstart ist folgenlos.
  # ⛔ STOPP-RIEGEL. Der Betreiber hat am 13.08.2026 angeordnet, dass auf Instagram nichts
  # mehr doppelt erscheint. Solange dropship/_SOCIAL_STOPP existiert, werden die Poster gar
  # nicht erst gestartet. Das ist die einzige Wache, die nicht davon abhängt, dass eine
  # andere Wache richtig arbeitet — die fünf bestehenden (Lock, Claim, Inhalts-Sperre,
  # Live-IG-Abgleich, gemeinsamer Lock) haben offensichtlich nicht gereicht.
  for S in social_autopilot reel_engine_runner; do
    [ -f "$REPO/dropship/_SOCIAL_STOPP" ] && continue
    fehlt "$REPO/automation/$S.sh" && continue
    pgrep -f "automation/$S.sh" >/dev/null || { setsid bash "$REPO/automation/$S.sh" >> /tmp/$S.log 2>&1 9>&- & echo "$(date -u +%H:%M) restart $S"; }
  done
  # LANGE KATALOG-LÄUFE aus dem Repo am Leben halten. Sie brauchen Stunden für 30'000
  # Produkte und werden vom Turn-Reaping zuverlässig gekillt — heute zweimal mitten im Lauf.
  # Alle drei sind resumable (eigenes Ledger je Skript), ein Neustart setzt also fort statt
  # von vorn zu beginnen. Die Sperre verhindert, dass zwei Kopien dasselbe Ledger schreiben.
  # ⚠️ Ohne `setsid` sterben sie mit dem Turn — genau daran sind sie heute gescheitert.
  # ⚠️ 22.08.2026 — ohne_lieferantenref_guard AUFGENOMMEN. Er stand in KEINER Startliste
  # (dieselbe Lücke wie beim Aufseher selbst, Lehre 19.08.: «wer startet DICH neu?»).
  # Folge: acht Altprodukte aus den ersten Sessions standen weiter ACTIVE und verkäuflich —
  # WALLET-BLK, WATCH-001, JADE-SET-001, LED-001, BAND-001, SUNGLASS-BLK, BABY-BIB-001,
  # PROJ-PANDA-001 — alle mit frei getippter SKU, hinter der KEIN Lieferant steht, alle auf
  # `CONTINUE` mit erfundenem Bestand (35 bis 100 Stück). Genau das Muster von Bestellung
  # #1008: bezahlt, nie lieferbar. Der Wächter erkennt sie längst (er prüft seit dem 20.08.
  # die FORM der SKU, nicht das Präfix) — er lief nur nie.
  # OPTIONS-EXPORT: Eingabe fuer drei Variantenwert-Waechter (farbwert_dubletten,
  # mass_im_farbwert, groesse_im_farbwert). Er wurde am 23.08. von Hand gebaut, der
  # /tmp-Wipe hat ihn geloescht — und alle drei meldeten fuenf Tage PAUSE, ohne dass es
  # auffiel. Ein Werkzeug, dessen Eingabe niemand herstellt, ist ein Einmal-Lauf, kein
  # Waechter. Der Export ist fortsetzbar (Container-Neustart) und laeuft unter Sperre.
  # ⚠️ 21.09.2026: Hier stand nur `[ ! -f /tmp/opts_frisch.jsonl ]` — der Export wurde
  # gebaut, wenn die Datei FEHLTE, und danach nie wieder: gemessen war sie vom 04.09.,
  # 17 Tage alt, und drei Waechter (umlaut_suchtags, farbwert_dubletten, mass_im_farbwert)
  # lasen sie als «frisch». Jetzt zusaetzlich: aelter als 7 Tage → neu bauen (der Exporter
  # schreibt nach .teil und ersetzt atomar, die alte Datei bleibt bis dahin gueltig).
  OPTS_ALTER=$(( $(date +%s) - $(stat -c %Y /tmp/opts_frisch.jsonl 2>/dev/null || echo 0) ))
  if [ -f "$REPO/automation/optionen_export.py" ] && { [ ! -f /tmp/opts_frisch.jsonl ] || [ "$OPTS_ALTER" -gt 604800 ]; }; then
    if ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2 ~ /optionen_export\.py$/ {n++} END {exit(n?0:1)}'; then
      ( cd "$REPO" && setsid flock -n /tmp/lock_optionen_export.lock \
          python3 automation/optionen_export.py >> /tmp/optionen_export.log 2>&1 9>&- & )
      echo "$(date -u +%H:%M) optionen_export gestartet/fortgesetzt"
    fi
  fi
  # 28.09.2026: preisboden + farbwerte_zusammengesetzt lesen /tmp/export.jsonl (status, priceRangeV2) — nach einem Ad-hoc-
  # Export im falschen Format (Tag-Export vom 27.09. 20:08) starben beide je Lauf an KeyError 'status', bis zu 24 h lang,
  # weil hype_export_bauen nur einmal täglich im Hype-Lauf prüft. Deshalb hier: Format falsch → sofort neu bauen (unter Sperre).
  if [ -f "$REPO/automation/hype_export_bauen.py" ] && ! ( cd "$REPO" && python3 -c "import sys;sys.path.insert(0,'automation');import hype_export_bauen as h;sys.exit(0 if h.format_ok('/tmp/export.jsonl') else 1)" 2>/dev/null ); then
    ( cd "$REPO" && flock -n /tmp/lock_hype_export.lock python3 automation/hype_export_bauen.py >> /tmp/hype_export_bauen.log 2>&1 )
    echo "$(date -u +%H:%M) export.jsonl im falschen Format → neu gebaut"
  fi
  for L in pod_fertigware verkauf_gewinn_wache queue_schreiber_wache preisboden farbwerte_zusammengesetzt suchwort_tags suchwort_mehrzahl google_identifier hauptbild_ohne_text umlaut_suchtags ss_statt_scharf_s bigbuy_abschied google_ads_kuration versand_jenachland lieferblock_doppelt fremdzeichen_guard handle_messversprechen tote_kollektionslinks variant_value_clean menue_links ohne_lieferantenref_guard pod_druckdatei groesse_im_farbwert farbwert_dubletten mass_im_farbwert quittungs_wache heilversprechen_wache produkttexte_du_form verlustbringer social_queue_saeubern jury_nachbessern bild_queue_captions_ehrlich google_feedback_wache google_bild_abruf startseite_gewicht bild_mini_entfernen kategorie_wache bild_heilversprechen styling_floskel_wache heilversprechen_seo_wache koll_seo_laengen beleuchtung_tags_fix kollektion_accessoires_fix ig_gepostet_tags herbst_kuratieren google_titel_reparatur bild_werbetext_rueckholer kollektion_doppel preis_verlustschutz sperre_loesen kostuem_motive fortura_groesse_zeigen fortura_groesse_ergaenzen faktenblock_wache fortura_ek_nachtragen kinder_sicherheit baby_claims_wache umschrift_heilen umlaut_fehlt_heilen tier_typ_heilen kollektion_teilwort_wache baby_sicherheit fuellstoff_wache mobilfunk_wache verkaufsverbot_wache netzspannung_wache jin_gewicht einheiten_wache groessen_ordnung groessen_text_wache watte_wort_wache leder_beleg kissen_fuellung_wache auswahl_trennen groesse_platzhalter codex_neuware strom_hinweis speicher_wache fuellmenge_nachtragen nachfrage_liebling google_behalten social_saison_vorrang gfeed_anstupsen google_kategorie_fein schmuck_tag_heilen saison_tags_nachtragen anlass_social_sperre cj_real_luecke merkliste_wache medizinprodukte_guard platzhalter_farbwert chatgpt_landeseiten_wache ask_wache; do
    fehlt "$REPO/automation/$L.py" && continue
    # ⚠️ FERTIG IST KEIN AUSSCHALTER (04.09.2026). Bis heute hiess «FERTIG im Log» =
    # nie wieder starten — nur ein /tmp-Wipe hat die Waechter je wieder geweckt. Gemessen:
    # NEUN von ihnen ruhten seit dem 30./31.08., darunter `google_kanal_luecke` (der einzige
    # Kanal mit Verkaeufen), `ohne_lieferantenref_guard` (die #1008-Klasse) und
    # `handle_messversprechen` — waehrend der Grind taeglich hunderte Produkte anlegte.
    # FERTIG heisst «zu DIESEM Zeitpunkt nichts zu tun», nicht «fuer immer erledigt».
    # Es gilt deshalb nur noch 20 Stunden; danach ist der Waechter wieder faellig.
    # ⚠️ 23.09.2026 (Verbesserungs-Audit): Hier stand `grep -q "^FERTIG"` über das GANZE kumulative Log. Ein Lauf,
    # der abbrach (ohne Schlusszeile), blieb dann bis zu 20 h gesperrt, weil irgendein FERTIG von vorgestern im Log
    # stand — gemessen: versand_jenachland 894 von 994 offen, ohne_lieferantenref_guard ab Produkt 20'000 ungeprüft.
    # Massgeblich ist nur, womit der LETZTE Lauf endete.
    # ZOMBIE-NACHLAUF: Der Lieferblock «je nach Land … USA» kommt täglich um ~04:07 UTC zurück (Schreiber unbenannt,
    # Journal Nachtrag 38). versand_jenachland läuft deshalb zusätzlich einmal täglich nach 04:25 UTC, egal ob FERTIG.
    ZN=0
    if [ "$L" = versand_jenachland ]; then
      HM=$(date -u +%H%M); ZS=$(cat /tmp/_start_versand_jenachland 2>/dev/null || echo 0)
      [ "$HM" -ge 425 ] 2>/dev/null && [ "$HM" -lt 700 ] 2>/dev/null && [ "$ZS" -lt "$(date -u -d 'today 04:25' +%s)" ] && ZN=1
    fi
    # 13.10.2026 abends: anlass_social_sperre (Halloween-CJ 15.10.–01.11. aus TikTok/FB-IG/Pinterest) muss den ERSTEN
    # scharfen Lauf kurz nach 15.10. 00:00 UTC machen — der 20-h-FERTIG-Takt würde ihn sonst bis zu 20 h in den Tag schieben
    # (FERTIG vom 14.10. abends). `--faellig` vergleicht die Phase im Repo-Stand dropship/_anlass_social_sperre.json (vom
    # letzten SCHARFEN Lauf) mit der Phase jetzt: Fenstergrenze überschritten → Lauf trotz FERTIG. Repo-Datei statt
    # /tmp/_start_*, weil dreht_sich_im_kreis() die Startmarke vor jedem Neustart löscht. Gleiches gilt am 01.11. (Rückweg).
    if [ "$L" = anlass_social_sperre ] && ( cd "$REPO" && python3 automation/anlass_social_sperre.py --faellig >/dev/null 2>&1 ); then
      ZN=1
    fi
    # ⚠️ 29.09.2026: `tail -n 3` sah das FERTIG des VORTAGS über der einen Zeile eines Laufs, der beim Container-Neustart
    # starb (preis_verlustschutz 29.09. 04:09: «Kandidaten: 2788 …», keine Schlusszeile → 16 h «erledigt», 63 Verlustartikel
    # blieben kaufbar). Jeder Start schreibt jetzt «START … (Aufseher)» ins Log; gewertet wird nur, was DANACH kam.
    # Logs ohne Marke (vor dem ersten neuen Start) behalten das alte Verhalten.
    # 19.10.2026: FERTIG zählt nur, solange auch das ERGEBNIS jung ist (Registry automation/data/tageslauf_ergebnis.tsv; ohne Eintrag
    # wie bisher). Anlass: Schranke-Timeout schrieb ein falsches FERTIG (startseite_gewicht: Ergebnis 114 h alt, Tor «erledigt»).
    ERG_ZN=0; ERG_H=$(tageslauf_ergebnis_h "$L")
    if [ "$ZN" = 0 ] && [ -n "$ERG_H" ] && tageslauf_pruefen "$L" "$ERG_H" "$(tageslauf_max_h "$L")" 40 6; then ZN=1; ERG_ZN=1; fi
    # 19.10.2026 (Prüfung wf_8ad620bc, A4): für einen REGISTRIERTEN Wächter entscheidet allein das Ergebnis. Nicht fällig (Ergebnis frisch, Claim,
    # Sperre) oder 6 Versuche heute verbraucht → heute nicht starten. Ohne diese Zeile fiel er nach dem 6. Versuch ins alte Log-Tor
    # («kein FERTIG → starten») und lief bei jedem Tick neu.
    if [ "$ZN" = 0 ] && [ -n "$ERG_H" ]; then continue; fi
    # 19.10.2026 (Spähtrupp G3): «Schranke 45 min voll» + FERTIG ist KEIN Vollzug — der alte Wrapper schrieb FERTIG nach dem Exit 0
    # der vollen Schranke (8 Wächter am 18.10. 20:56–20:59 bis ~17:00 UTC des Folgetags gesperrt; der Schranke-Exit 75 verhindert nur
    # NEUE falsche FERTIG). Steht die Schranke-Zeile in den letzten 3 Zeilen des Laufs, zählt das FERTIG nicht.
    if [ "$ZN" = 0 ] && letzter_lauf "/tmp/$L.log" | tail -n 3 | grep -qE "^([0-9:]{8} |[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]{8,12}Z )?FERTIG" \
       && ! letzter_lauf "/tmp/$L.log" | tail -n 3 | grep -qE "Schranke .*voll"; then
      F_ALTER=$(( $(date +%s) - $(stat -c %Y "/tmp/$L.log" 2>/dev/null || echo 0) ))
      [ "$F_ALTER" -lt 72000 ] && continue
    fi
    pause_kuehlt "$L" && continue                                # hat sich mit PAUSE verabschiedet
    dreht_sich_im_kreis "$L" && continue                         # endet immer sofort ohne FERTIG
    # ⚠️ NICHT `pgrep -f`. Steht das Suchmuster in der eigenen Kommandozeile, findet pgrep
    # sich selbst und meldet «läuft» für einen toten Lauf — heute stand `suchwort_tags` so
    # eine Viertelstunde still, während jede Prüfung Vollzug meldete. Verglichen werden
    # deshalb die ARGUMENTE: erstes Feld python3, zweites der Skriptpfad.
    ps -eo args --no-headers | awk -v s="automation/$L.py" \
      '$1 ~ /python3$/ && $2 == s {n++} END {exit(n?0:1)}' && continue
    # ⚠️ DIE BILDPRÜFUNG BRAUCHT FRISCHE DATEN. Ihr Vorgabe-Export ist der Schnappschuss
    # vom 12.08.; die 5'481 seither importierten Produkte kämen darin gar nicht vor und
    # blieben für immer ungeprüft — genau die, die Google jetzt als «Promotional overlay on
    # image» meldet. /tmp/ocr_export_keep.jsonl wird aus einem Bulk-Export gebaut.
    EXP=""; [ "$L" = hauptbild_ohne_text ] && [ -f /tmp/ocr_export_keep.jsonl ] \
      && EXP="EXPORT=/tmp/ocr_export_keep.jsonl"
    [ "$L" = umlaut_suchtags ] && [ -f /tmp/opts_keep.jsonl ] && EXP="QUELLE=/tmp/opts_keep.jsonl"
    # versand_jenachland sucht seine Kandidaten seit dem 05.09.2026 SELBST. Die Phrase war
    # bis zum 08.09. «USA: 12-22 Tage» — mit BINDESTRICH, waehrend der Text einen
    # Halbgeviertstrich und ein <strong> zwischen «USA:» und der Zahl traegt; sie fand 463
    # von 996 Produkten und der Lauf meldete FERTIG. Jetzt «je nach Land» (996, mit einem
    # Unsinnswort gegengeprueft: 0).
    # ⚠️ 08.09.2026: Hier stand «gibt es /tmp/versand_quelle.jsonl noch, wird sie bevorzugt».
    # Genau das ist die Falle, gegen die der Absatz darueber geschrieben wurde: eine Export-Datei
    # in /tmp altert und meldet Vollzug ueber eine Vergangenheit. Es gilt ausnahmslos live.
    # Dazu CAP hoch: die Klasse ist am 08.09. mit 996 gemessen worden, der Standard-CAP haette
    # sie in Tagesscheiben zerlegt.
    if [ "$L" = versand_jenachland ]; then EXP="QUELLE=live CAP=1200"; fi
    # fuellmenge_nachtragen (25.09.2026): schreibt NUR ml+oz-bestätigte Werte und dropship/_fuellmenge_gesichtet.json;
    # nimmt die Text-Sperre selbst (LOCK_NB) — deshalb nicht in der TXTLOCK-Liste.
    [ "$L" = fuellmenge_nachtragen ] && EXP="WRITE=1"
    # ⛔ 09.10.2026: liechtenstein_raus ist AUS der Liste oben genommen — Betreiber «ändere per api»: Markt CH + LI,
    # Versandzone «Liechtenstein» CHF 14.90 (Testkorb LI 1 Option, CH unverändert 2). Der Lauf würde LI sonst täglich
    # wieder aus Seiten und Rechtstexten streichen. Nicht wieder einhängen, solange LI im Markt ist.
    # liechtenstein_raus (22.09.2026, Weg B): Seiten + Rechtstexte jeden Lauf (Wache gegen Rueckkehr der
    # Phrase), Produkte in Tagesscheiben; steht VOR produkttexte_du_form, damit es nach einem Neustart den
    # Text-Lock zuerst bekommt — der Du-Form-Lauf haelt ihn sonst die ganze Stunde.
    if [ "$L" = liechtenstein_raus ]; then EXP="CAP=1500"; fi
    # 23.09. abends: google_titel_reparatur ist ohne SCHARF=1 ein Trockenlauf (schreibt nichts, meldet nur) — als
    # Tageswächter braucht er den Schalter; die Text-Sperre holt er sich selbst je Produkt (kurze Wartezeit statt Nie).
    if [ "$L" = google_titel_reparatur ]; then EXP="SCHARF=1 TEXT_WARTE=30 TEXT_WARTE_NACH=10"; fi
    # 23.09. 23:50: kollektion_doppel — zwei Kollektionen mit EINER Regel (13 Paare gemessen, z. B. halloween/halloween-2026,
    # puma/marke-puma): Bleiberin nach Menue > Startseite > Rotation > Kanaele > Text, die andere abgemeldet + 301,
    # Ledger dropship/_kollektion_doppel.txt. Standard ist Trockenlauf — als Tageswaechter scharf.
    if [ "$L" = kollektion_doppel ]; then EXP="SCHARF=1"; fi
    # verlustbringer (23.09.2026, Gegenpruefung 22.09.): draftet Ware, bei der JEDE Variante auch mit CHF 7
    # Versanderloes verliert (Kinder-Autositz 14.90/EK 25.07 und Maskenset 16.90/EK 49.32 standen in 6 Kanaelen).
    # Standard des Skripts ist Trockenlauf — scharf NUR ueber SCHARF=1. Liest /tmp/kost28.jsonl der Kosten-Kette
    # (weiter unten, taeglich); ohne die Datei gar nicht starten, aelter als 3 Tage meldet das Skript selbst PAUSE.
    # «heben» (Preis) wird nur gemeldet (Preisschreiber-Absprache offen). Live lesen vor, ruecklesen nach jeder
    # Mutation; Tags verlust-auto-draft + marge-verlust-draft (letzteren kennen die Rueckholer). Kein FERTIG,
    # solange «raus» offen ist → die Schleife setzt beim naechsten Tick fort (CAP 300 je Lauf, ~1'315 offen).
    if [ "$L" = bild_queue_captions_ehrlich ] || [ "$L" = kategorie_wache ] || [ "$L" = bild_heilversprechen ]; then EXP="SCHARF=1"; fi
    # 02.10.2026: Saison-Tags (halloween) für Neuware ohne Tag — nur hinzufügen, Standard trocken → hier scharf.
    [ "$L" = saison_tags_nachtragen ] && EXP="SCHARF=1"
    # 22.10.2026: Platzhalter «Color» in der Farbauswahl → «Wie abgebildet» (Inventur K7; Standard trocken → hier scharf; Werbetest-Sperre nimmt es selbst)
    [ "$L" = platzhalter_farbwert ] && EXP="SCHARF=1"
    # 13.10. Betreiber «cj kostüme ja»: Halloween-CJ-Ware 15.10.–01.11. aus TikTok/FB-IG/Pinterest, ab 01.11. Rückweg aus
    # dem Ledger. Vor dem Fenster schreibt der scharfe Lauf nur die Pause-Datei (Poster lesen das Fenster selbst).
    [ "$L" = anlass_social_sperre ] && EXP="SCHARF=1"
    # 14.10.2026: Social-Queues sind Anhänge-Listen — verschwundene, nicht gepostete Zeilen der letzten 26 h aus dem git-Verlauf
    # zurück (Lost Update, 13 Reels verloren). Läuft nur, wenn die Helfer-Selbsttests grün sind (lib/queue_csv + queue_csv.py).
    [ "$L" = queue_schreiber_wache ] && EXP="SCHARF=1"
    # 14.10.2026: «Unable to show image» → Bilddatei neue Adresse (fileUpdate filename), nur abrufbare Bilder, Meldung ≥ 3 T.
    [ "$L" = google_bild_abruf ] && EXP="SCHARF=1"
    # 19.10.2026 (Spähtrupp katalog K3): Säuglings-Ware mit Heil-/Sicherheitsversprechen + Spielzeug mit «0–3 Jahre» — ohne FIX=1 ein Trockenlauf
    [ "$L" = baby_claims_wache ] && EXP="FIX=1"
    # 19.10.2026 (katalog K7): ae/oe/ue-Umschrift im Bestand zurück zu Umlauten (Whitelist, nur Textknoten) — ohne SCHARF=1 ein Trockenlauf
    [ "$L" = umschrift_heilen ] && EXP="SCHARF=1"
    # 28.12.2026: Wörter ohne Umlaut («fur», «verfugbar», «verschiedenen Grossen») — 264 Produkte berichtigt; dieselbe Regel sitzt im Importer (lib/umlaut_fehlt.mjs)
    [ "$L" = umlaut_fehlt_heilen ] && EXP="SCHARF=1"
    # 28.12.2026: Warengruppe aus dem Titel — Tierartikel → Haustierbedarf, Plüsch-Mäntel/-Schuhe/-Taschen aus «Spielzeug» heraus (197 Produkte berichtigt;
    # dieselbe Regel sitzt in den drei CJ-Importern, lib/tier_typ.mjs). kollektion_teilwort_wache liest nur und meldet neue Kategorie-Regeln mit fremder Ware.
    [ "$L" = tier_typ_heilen ] && EXP="SCHARF=1"
    # 28.12.2026: Baby- und Kleinkindware ohne Prüfbericht (Badesitz, Schwimmsitz, Babytrage, Beissring, Schnuller, Babyflasche …) → Entwurf + baby-sicherheit-nicht-live; dieselbe Regel sperrt den Import
    [ "$L" = baby_sicherheit ] && EXP="SCHARF=1 CAP=10"
    # 28.12.2026: Geschirr/Küchenware aus Kunststoff mit Bambus-, Weizen-, Reis-, Maisfasern (BLV 2021/5: nicht verkehrsfähig) → Entwurf + fuellstoff-nicht-live; dieselbe Regel sperrt den Import
    [ "$L" = fuellstoff_wache ] && EXP="SCHARF=1 CAP=30"
    # 28.12.2026: Uhren, Tracker, Telefone, Alarmanlagen, die nur 2G/3G können (2G ist in der Schweiz aus, BAKOM) → Entwurf + mobilfunk-nicht-live; SIM-Karte ohne Netzangabe wird gemeldet; dieselbe Regel sperrt den Import
    [ "$L" = mobilfunk_wache ] && EXP="SCHARF=1 CAP=20"
    # 28.12.2026: Würge- und Stachelhalsbänder (TSchV Art. 76), Katzen-Laser (V-NISSG), UV-Nagelgele mit TPO (BLV) am TITEL → Entwurf + Klassen-Tag; dieselben Regeln sperren den Import (datenblatt_regel.json)
    [ "$L" = verkaufsverbot_wache ] && EXP="SCHARF=1 CAP=20"
    # 28.12.2026: Netzgeräte, deren Angaben nur 110–120 V nennen (Schweiz: 230 V) → Entwurf + netzspannung-110v-nicht-live; dieselbe Regel sperrt den Import
    [ "$L" = netzspannung_wache ] && EXP="SCHARF=1 CAP=20"
    # 28.12.2026: chinesische Pfund (Jin) als «kg» im Kleidertext («M 80–100 kg» meint 40–50 kg) → umrechnen; «unklar» wird nur gemeldet (data/jin_gewicht.json)
    [ "$L" = jin_gewicht ] && EXP="SCHARF=1"
    # 28.12.2026: «32 g» Speicher, «3050cm», «384041 mm» in Auswahlwerten → richtige Einheit (Sicherung dropship/_einheiten_vorher.jsonl)
    [ "$L" = einheiten_wache ] && EXP="SCHARF=1"
    # 28.12.2026: Grössen neuer Artikel aufsteigend statt in Lieferanten-Reihenfolge («45, 44, 37, 40 …», 3'054 Artikel); Sicherung dropship/groessen-ordnung/sicherung.jsonl, Rückweg --zurueck ID
    [ "$L" = groessen_ordnung ] && EXP="SCHARF=1"
    # 29.12.2026: Text nennt andere Grössen als die Auswahl («in der Grösse M erhältlich» bei fünf Grössen, «S bis XL» bei Auswahl bis 6XL; 690 Artikel) → Angabe folgt der Auswahl, Neuware der letzten 3 Tage
    [ "$L" = groessen_text_wache ] && EXP="SCHARF=1"
    [ "$L" = watte_wort_wache ] && EXP="SCHARF=1"   # 29.12.2026: «PP-Baumwolle» ist Kunstfaserwatte
    [ "$L" = leder_beleg ] && EXP="SCHARF=1"   # 30.12.2026: «Material: Leder» nur mit Beleg beim Lieferanten (717 Artikel, höchstens 300 Abfragen je Tag)
    # 28.12.2026: gibt Ausführungen frei, die der Verlustschutz sperrte, obwohl ihr Preis inzwischen die Kosten deckt (3'584 in 412 Artikeln)
    [ "$L" = sperre_loesen ] && EXP="SCHARF=1"
    # 28.12.2026: neue Kostüme bekommen ihr Motiv (14 Motiv-Seiten), Artikel mit nur einer lieferbaren Grösse zeigen sie an
    [ "$L" = kostuem_motive ] && EXP="SCHARF=1"
    [ "$L" = fortura_groesse_zeigen ] && EXP="SCHARF=1"
    # 28.12.2026: Grösse beim Schweizer Lieferanten an Lager, im aktiven Artikel aber nicht wählbar (S.W.A.T. nur XXL) → Ausführung ergänzen, danach Versandprofil (Rückweg --zurueck)
    [ "$L" = fortura_groesse_ergaenzen ] && EXP="SCHARF=1 CAP=40"
    # 28.12.2026: «Produktdetails» neuer Artikel: englische Reste, Zahlen ohne Einheit, Listen, die schon in der Auswahl stehen, Material gegen den Titel → sauber oder weg (Rückweg --zurueck ID)
    [ "$L" = faktenblock_wache ] && EXP="SCHARF=1"
    # 28.12.2026: «Kissen mit Füllung», das nur 70–300 g wiegt, ist ein Bezug ohne Innenkissen → Titel und Text sagen das (Sicherung dropship/_kissen_fuellung_vorher.jsonl)
    [ "$L" = kissen_fuellung_wache ] && EXP="SCHARF=1"
    # 28.12.2026: Farbe und Grösse in EINEM Auswahlfeld («Braun-37-gefüttert») → getrennte Felder; schreibt nur eindeutige Fälle (Rückweg --zurueck ID), der Rest steht in dropship/auswahl-trennen/manuell.md
    [ "$L" = auswahl_trennen ] && EXP="SCHARF=1"
    # 28.12.2026: «Blau-14.5 cm / 15 cm» — die wahre Grösse steckt im Farbnamen, im Grössenfeld steht ein Platzhalter → umhängen (Rückweg --zurueck ID)
    [ "$L" = groesse_platzhalter ] && EXP="SCHARF=1"
    # 29.12.2026: neue CJ-Artikel (schwache Texte der Gratis-KI) → tägliches Schreibpaket für ChatGPT, sobald 25 warten (Abnahme codex_lieferung.py)
    [ "$L" = codex_neuware ] && EXP="SCHARF=1"
    # 30.12.2026: eigene Druckware (Printful) – saubere Druckdatei, echte Produktbilder, Preis ohne Verlust; auch neue Motive
    [ "$L" = pod_fertigware ] && EXP="SCHARF=1"
    # 28.12.2026: EMS-, Mikrostrom- und Radiofrequenz-Geräte ohne Warnhinweis (Herzschrittmacher, Epilepsie, Schwangerschaft) → ein Listenpunkt; Sicherung dropship/_strom_hinweis_vorher.jsonl
    [ "$L" = strom_hinweis ] && EXP="SCHARF=1"
    # 28.12.2026: USB-Sticks und SSD mit erfundener Kapazität («128 TB» für CHF 18.90) → Entwurf + speicher-falsch-nicht-live
    [ "$L" = speicher_wache ] && EXP="SCHARF=1 CAP=10"
    # 14.10.2026: Startseite schlank (A2–A5) nach Theme-Update/Editor wieder setzen; Anker fehlt → nichts schreiben, Exit 1, Zeile im Log.
    # 26.11.2026: startseite_schlank_patch aus der Liste genommen — Prüfanker hero_jVaWmY gibt es auf der neuen Startseite
    # (21.11.) nicht mehr, und main() schreibt Teilstände auch bei «Anker fehlt» (Skeptiker wf_4b04b1cd-ab8). Erst neu bauen.
    [ "$L" = startseite_schlank_patch ] && EXP="SCHARF=1"
    # 14.10.2026: aktive CJ-Ware ohne «cj-real» war für alle Lieferbarkeits-Wächter unsichtbar (1'331) → tagsAdd, 500 je Lauf, Exit 1 = offen.
    [ "$L" = cj_real_luecke ] && EXP="SCHARF=1"
    # 23.09.: herbst_kuratieren nur RAEUMEN (Sperr-Tags/DRAFT raus, nach 30.11. Tag weg) — Neuaufnahme nur betreut mit GESICHTET.
    # 14.10.: seit dem «--help»-Vorfall schreibt das Skript nur noch mit SCHARF=1 (ohne: Exit 3 + PAUSE-Zeile, kein FERTIG).
    [ "$L" = herbst_kuratieren ] && EXP="NUR_RAEUMEN=1 SCHARF=1"
    if [ "$L" = verlustbringer ]; then [ -f /tmp/kost28.jsonl ] || continue; EXP="SCHARF=1 CAP=300 EXPORT=/tmp/kost28.jsonl"; fi
    # 24.09.2026 Betreiber «ändere preise so das ich nie verlust mache» → Entscheid «Codes bleiben, Preise decken 25 %»:
    # jeder Preis muss den grössten Code (25 %) plus Gratisversand tragen. Nur heben; Faktor > 2 → Variante DENY statt
    # absurdem Preis. Fortsetzbar über das Ledger, FERTIG erst wenn alle Kandidaten durch sind (dann Tageslauf).
    if [ "$L" = preis_verlustschutz ]; then [ -f /tmp/kost28.jsonl ] || continue; EXP="SCHARF=1 EXPORT=/tmp/kost28.jsonl"; fi
    # 24.09.2026: Fortura-EK aus dem Feed (VP1 × VE + DPD, × 1.081) — ohne EK schützt preis_verlustschutz nichts.
    # Feed: fortura_bestand_taeglich.sh legt /tmp/fortura_feed_neu.csv täglich ab. Nur Varianten OHNE EK.
    if [ "$L" = fortura_ek_nachtragen ]; then { [ -f /tmp/fortura_feed_neu.csv ] && [ -f /tmp/kost28.jsonl ]; } || continue; EXP="SCHARF=1"; fi
    # ⚠️ 08.09.2026: Hier stand «ohne /tmp/versand_quelle.jsonl gar nicht erst starten».
    # Diese Datei stellt kein Werkzeug mehr her — der Waechter wurde deshalb bei JEDEM Lauf
    # uebersprungen, im ganzen Container gab es nicht einmal ein Log. Er liest jetzt die
    # Arbeitsliste des taeglichen Klassen-Vollscans (ein Scan, viele Arbeitslisten).
    if [ "$L" = fremdzeichen_guard ]; then
      KL="$REPO/dropship/_klassen/fern-stliche-zeichen-im-produkttext.txt"
      [ -s "$KL" ] || continue          # keine Klasse gemessen = nichts zu tun
      EXP="LISTE=$KL"
    fi
    # groesse_im_farbwert liest seine Kandidaten aus einem Bulk-Export. Ohne die Datei
    # meldet es PAUSE statt ins Leere zu laufen — hier gar nicht erst starten.
    # 19.10.2026 (Spähtrupp aufseher AUF-1): das Gate verlangte NUR die von Hand gebaute Kandidatendatei — seit 04.09. liest das Skript ersatzweise den Optionen-Export
    # (/tmp/opts_frisch.jsonl, vom Aufseher gebaut); der Wächter startete deshalb nie (0× «restart groesse_im_farbwert»), 20 Produkte / 556 Varianten blieben liegen.
    [ "$L" = groesse_im_farbwert ] && [ ! -f /tmp/groesse_im_farbwert.json ] && [ ! -s /tmp/opts_frisch.jsonl ] && continue
    # farbwert_dubletten braucht einen Options-Export; ohne ihn meldet es PAUSE.
    if [ "$L" = farbwert_dubletten ] || [ "$L" = mass_im_farbwert ]; then
      [ -f /tmp/opts_frisch.jsonl ] || continue
      EXP="QUELLE=/tmp/opts_frisch.jsonl"
    fi
    # ⚠️ 08.09.2026: Hier nahm JEDER Waechter nur sein EIGENES Schloss (`lock_$L.lock`).
    # Das verhindert den Doppelstart DESSELBEN Werkzeugs — nicht aber, dass zwei
    # VERSCHIEDENE Massen-Schreiber gleichzeitig auf `descriptionHtml` gehen. Genau das
    # ist heute passiert: der Aufseher-Lauf von `versand_jenachland` und ein Handstart
    # unter dem geteilten Schloss liefen 10 Minuten nebeneinander (236 Doppelquittungen
    # im Ledger). Folgenlos, weil beide dasselbe schreiben — aber es ist die Zombie-Klasse
    # vom 15.08., und beim naechsten Paar waere es ein Ueberschreiben.
    # Vier Werkzeuge dieser Liste schreiben Produkttext (gemessen, nicht vermutet):
    # produktdetails_vereinen · versand_jenachland · ss_statt_scharf_s · fremdzeichen_guard.
    # Sie nehmen zusaetzlich das GETEILTE Schloss — mit `-w`, damit ein kurz belegtes
    # Schloss keinen Lauf verschluckt, aber nicht laenger als der Container lebt.
    # Regel seit 03.09.: EIN Lock, EIN Ledger — nie ein eigener Lockfile je Werkzeug.
    # ⚠️ produktdetails_vereinen steht hier NICHT mehr: es hat weiter unten einen eigenen
    # Startblock mit LISTE= (Arbeitsliste des Klassen-Scans). In dieser Schleife lief es
    # OHNE LISTE, las den Export vom 30.08. und meldete «0 doppelte Bloecke» — und sein
    # laufender Prozess liess den richtigen Lauf per ps-Pruefung aussetzen (08.09.2026).
    # ⚠️ produkttexte_du_form steht NICHT in dieser Liste: das Skript nimmt den Text-Lock SELBST (flock LOCK_EX).
    # Mit TXTLOCK erbte es fd 8 samt gehaltenem Lock und wartete dann auf sich selbst (22.09.2026: 52 Min
    # locks_lock_inode_wait, 0 Zeilen im Ledger — jeder automatische Start seit dem 21.09. stand so).
    # ⚠️ 23.09.2026 DEADLOCK: hier stand «$TXTLOCK … exec shopify_schranke» — erst Text-Sperre, dann Platz. Mit
    # produkttexte_du_form (haelt einen Platz, nimmt die Text-Sperre je Produkt) war das ein Kreis: liechtenstein_raus
    # hielt fd 8 und wartete auf einen Platz, du_form hielt den Platz und wartete auf fd 8; sechs Tages-Waechter
    # standen bis zu 3 h dahinter. Jetzt IMMER erst Platz (Schranke), dann Text-Sperre (mit_textsperre.sh, 240 s Frist).
    case " versand_jenachland lieferblock_doppelt ss_statt_scharf_s fremdzeichen_guard heilversprechen_wache liechtenstein_raus " in
      *" $L "*) TXTLOCK="bash automation/mit_textsperre.sh" ;;
      *)        TXTLOCK="" ;;
    esac
    # Massen-Schreiber (Stunden je Lauf) in eine EIGENE Spur mit 1 Platz — auf der Tages-Spur belegten
    # produkttexte_du_form und variant_value_clean am 23.09. beide Plaetze ueber Stunden.
    SPUR=""
    case " produkttexte_du_form variant_value_clean kategorie_wache preis_verlustschutz " in
      *" $L "*) SPUR="SCHRANKE_NAME=massen_slot SCHRANKE_PLAETZE=1" ;;
    esac
    # 27.12.2026: KI-gebundene Laeufe (Bild-Jury ueber Gemini, OCR) in eine EIGENE Spur. Gemessen 20:26–20:39 UTC: social_queue_saeubern hielt
    # Tages-Platz 1 seit ueber 30 min, wartete auf Gemini (bis 400 s je Aufruf) und nutzte Shopify kaum; dahinter standen 31–34 Waechter.
    case " social_queue_saeubern jury_nachbessern " in
      *" $L "*) SPUR="SCHRANKE_NAME=ki_slot SCHRANKE_PLAETZE=1" ;;
    esac
    # 24.09.2026: Sechs Tageswächter sind nach EINEM sauberen Durchgang fertig, schreiben aber keine FERTIG-Zeile — das Tor
    # oben hielt sie deshalb für unfertig und startete sie bei JEDEM Tick neu (Log-Enden identisch dreifach, OCR stündlich).
    # Für diese Liste setzt der Aufseher die Zeile nach Exit 0 selbst. NICHT für Wächter, die FERTIG bewusst weglassen,
    # solange Arbeit offen ist (verlustbringer, versand_jenachland …) — die bleiben ausserhalb der Liste.
    NACH=""
    # anlass_social_sperre: Exit 0 = FERTIG; Exit 1 bei offenen Kanal-Einträgen/Tags → `--faellig` meldet nach ≥ 10 min «fällig» (ZN=1 oben), der nächste Tick versucht erneut.
    case " social_queue_saeubern bild_queue_captions_ehrlich ig_gepostet_tags suchwort_mehrzahl herbst_kuratieren koll_seo_laengen anlass_social_sperre queue_schreiber_wache google_bild_abruf startseite_gewicht cj_real_luecke " in
      *" $L "*) NACH=1 ;;
    esac
    [ "$ERG_ZN" = 1 ] && tageslauf_claim "$L"      # Versuch zählen + Claim (40 min) — erst jetzt, nachdem alle continue-Tore passiert sind
    date +%s > "/tmp/_start_$L"
    if [ -n "$NACH" ]; then
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_$L.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; $EXP $SPUR bash automation/shopify_schranke.sh $TXTLOCK python3 automation/$L.py && echo \"FERTIG \$(date -u +%FT%TZ) (Tageslauf sauber beendet, Aufseher)\"" \
          >> "/tmp/$L.log" 2>&1 9>&- 8>&- & )
    else
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_$L.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; $EXP $SPUR exec bash automation/shopify_schranke.sh $TXTLOCK python3 automation/$L.py" \
        >> "/tmp/$L.log" 2>&1 9>&- 8>&- & )
    fi
    echo "$(date -u +%H:%M) restart $L"
    sleep 5
  done
  # Dasselbe für die langen NODE-Läufe. Eigener Block, weil der Prozesstest auf das erste
  # argv-Feld schaut und dort `node` statt `python3` steht — ein gemeinsamer Test hätte den
  # Lauf für tot gehalten und ihn im Zwei-Minuten-Takt ein zweites Mal gestartet.
  # ⚠️ 23.08.2026 — DAS VORRANG-FENSTER GALT NUR FUER DEN GRIND. `engine_keepalive.sh`
  # stoppt zwischen 16:00 und 17:30 UTC die vier Grind-Runner, damit der Kosten-Backfill
  # CJs Punkte bekommt — aber die uebrigen CJ-Verbraucher liefen weiter. Gemessen im
  # Fenster: der Punkte-Eimer fiel in 25 Sekunden von 447 auf 287, obwohl kein Runner
  # lief. `cj_variantenbild` und `cj_bild_backfill` sind nicht dringend und warten.
  # NICHT pausiert wird `cj_fulfill_runner` — der bearbeitet echte Kundenbestellungen.
  VSTD=$(date -u +%H); VMIN=$(date -u +%M | sed 's/^0//')
  VORRANGZEIT=0
  # 06.10.2026: Fenster aus cj_vorrang_fenster.sh (Reset gemessen 00:00 UTC; um 16:00 war der Topf jeden Tag leer).
  source "$REPO/automation/cj_vorrang_fenster.sh"
  if cj_vorrang_zeit; then VORRANGZEIT=1; fi
  # 31.12.2026: cj_variantenbild nicht mehr dabei. Es las täglich 500 Seiten und fand nichts: Den Bildserver des Lieferanten erreicht der Container nicht, und beschriftete
  # Bilder verwarf es für immer. Seine Aufgabe macht variantenbild_galerie.py (Block «BILD JE AUSFÜHRUNG»).
  for N in cj_bild_backfill cj_kosten_backfill schulstart_import alt_text_backfill frosch_maske_import; do
    if [ "$VORRANGZEIT" = "1" ] && [ "$N" != "cj_kosten_backfill" ]; then
      # 01.10.2026 (Grow, «fülle bilder»): cj_bild_backfill darf ins Fenster — ausserhalb verbraucht der Grind das CJ-Tageslimit
      # bis zum Abend (gemessen: Eimer leer ab ~18:40, Lauf kam seit Stunden nicht über 14 Produkte). Nur cj_variantenbild wartet.
      case "$N" in cj_variantenbild) continue ;; esac
    fi
    fehlt "$REPO/automation/$N.mjs" && continue
    # ⚠️ 22.09.2026: «FERTIG» hielt cj_bild_backfill seit 30.08. fest (es hatte «0 Kandidaten»
    # gemeldet, weil der Export keine SKUs mehr traegt) — waehrend 831 CJ-Produkte mit EINEM
    # Bild dastanden. Fuer Backfills gilt dieselbe 20-h-Regel wie in der Python-Schleife;
    # nur die Einmal-Importe (schulstart, frosch_maske) bleiben nach FERTIG aus.
    case "$N" in
      schulstart_import|frosch_maske_import) grep -q "^FERTIG" "/tmp/$N.log" 2>/dev/null && continue ;;
      *) if letzter_lauf "/tmp/$N.log" | tail -n 3 | grep -qE "^([0-9:]{8} |[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]{8,12}Z )?FERTIG" && [ $(( $(date +%s) - $(stat -c %Y "/tmp/$N.log" 2>/dev/null || echo 0) )) -lt 72000 ]; then continue; fi ;;
    esac
    pause_kuehlt "$N" && continue
    dreht_sich_im_kreis "$N" && continue
    ps -eo args --no-headers | awk -v s="automation/$N.mjs" \
      '$1 ~ /node$/ && $2 == s {n++} END {exit(n?0:1)}' && continue
    date +%s > "/tmp/_start_$N"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_$N.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; CAP=900 exec /opt/node22/bin/node automation/$N.mjs" \
        >> "/tmp/$N.log" 2>&1 9>&- & )
    echo "$(date -u +%H:%M) restart $N"
    sleep 5
  done
  # 🎒 SCHULSTART-IMPORT (Betreiber 15.08.2026). Läuft, bis die zwei recherchierten
  # Rucksäcke importiert sind — der Wrapper drosselt sich selbst auf einen Versuch je 30 Min
  # und meldet SCHULSTART FERTIG, sobald das Ledger beide trägt.
  if ! grep -q "^SCHULSTART FERTIG" /tmp/schulstart_lauf.log 2>/dev/null; then
    ps -eo args --no-headers | grep -v grep | grep -q "automation/schulstart_lauf.sh" ||       ( cd "$REPO" && setsid bash -c           "exec 9>/tmp/lock_schulstart.lock; flock -n 9 || exit 0; exec bash automation/schulstart_lauf.sh"           >> /tmp/schulstart_lauf.log 2>&1 9>&- & )
  fi
  # 🧵 POD-EDITOR-QA (22.09.2026): `pod_editor_qa.mjs` stand in KEINER Startliste und hatte kein
  # Log — Regel 4 verlangt 0 Befunde nach jeder POD-Aenderung. Einmal am Tag, 30 Editor-Produkte,
  # ~20 s. Bei Befunden steht die Zeile im Log UND hier im Aufseher-Log (engine_keepalive greift ⚠️).
  if [ ! -f /tmp/pod_qa_$(date -u +%F) ] && [ -f "$REPO/automation/pod_editor_qa.mjs" ]; then
    touch "/tmp/pod_qa_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_pod_editor_qa.lock; flock -n 9 || exit 0; /opt/node22/bin/node automation/pod_editor_qa.mjs; rc=\$?; [ \$rc -ne 0 ] && echo \"\$(date -u +%H:%M) ⚠️ POD-EDITOR-QA: Befunde (exit \$rc) — siehe /tmp/pod_editor_qa.log\"; exit 0" \
        >> /tmp/pod_editor_qa.log 2>&1 9>&- & )
    echo "$(date -u +%H:%M) start pod_editor_qa (täglich)"
  fi
  # 🔎 SOCIAL-QUALITAET (23.09.2026): Der Waechter las am 23.09. 143 FB-Beitraege und fand 120 Loeschfaelle — aber
  # er stand in keiner Startliste. Einmal am Tag, NUR LESEN (Bericht dropship/SOCIAL-QUALITAET.md); Loeschen bleibt
  # ein Betreiber-Ja je Runde (automation/fb_qualitaet_loeschen.mjs). Medien-Cache in /tmp, ~10 min.
  if [ ! -f /tmp/social_qualitaet_$(date -u +%F) ] && [ -f "$REPO/automation/social_qualitaet_wache.mjs" ]; then
    touch "/tmp/social_qualitaet_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_social_qualitaet.lock; flock -n 9 || exit 0; timeout 2400 /opt/node22/bin/node automation/social_qualitaet_wache.mjs | tail -3" \
        >> /tmp/social_qualitaet.log 2>&1 9>&- & )
    echo "$(date -u +%H:%M) start social_qualitaet_wache (täglich, nur lesen)"
  fi
  # 📱 STARTSEITEN-OPTIK (30.09.2026, Betreiber-Screenshot «bild fehlt» + «solche und ähnliche fehler nicht mehr
  # passieren»): rendert luxestyle.ch in 390 px im echten Chromium und meldet Leerräume > 90 px in einer Sektion,
  # kaputte/leere/winzige Bilder und waagrechtes Scrollen. Nur lesen → dropship/STARTSEITE-OPTIK.md + Ampel «OPTIK».
  if [ ! -f /tmp/startseite_optik_$(date -u +%F) ] && [ -f "$REPO/automation/startseite_optik_wache.mjs" ]; then
    touch "/tmp/startseite_optik_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_startseite_optik.lock; flock -n 9 || exit 0; timeout 900 /opt/node22/bin/node automation/startseite_optik_wache.mjs" \
        >> /tmp/startseite_optik.log 2>&1 9>&- & )
    echo "$(date -u +%H:%M) start startseite_optik_wache (täglich, nur lesen)"
  fi
  # 💾 SPEICHER-AUFRÄUMUNG (30.09.2026, Betreiber «Duplikat-Bilder löschen»): läuft ~75 min, der Container startet stündlich neu →
  # fortsetzen, bis im Log FERTIG steht (Nachweis-Liste dropship/_speicher_geloescht.tsv überspringt Erledigtes). Exporte in /tmp.
  if [ -s /tmp/speicher_drafts.jsonl ] && [ -s /tmp/speicher_aktiv.jsonl ] && ! tail -n 1 /tmp/speicher_duplikat.log 2>/dev/null | grep -q '^FERTIG'; then
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_speicher_duplikat.lock; flock -n 9 || exit 0; EXPORT_DRAFT=/tmp/speicher_drafts.jsonl EXPORT_AKTIV=/tmp/speicher_aktiv.jsonl SCHARF=1 N=6000 python3 automation/speicher_duplikat_bilder.py" \
        >> /tmp/speicher_duplikat.log 2>&1 9>&- & )
  fi
  # 14.10.2026: beide Reparaturen laufen nur nach grünem --selbsttest (Titelzeilen aus lib/reel_titel.mjs; vom 13.10. abends bis
  # 14.10. brach jede Reparatur mit «ReferenceError: PRAEP is not defined» ab, weil die Funktion per Regex kopiert wurde).
  # 🎬 TOR-REPARATUR (30.09.2026): vom Meisterwerk-Tor gesperrte Reels (HOOK < 3,0, fester Einstieg 2 s) mit der
  # bewegtesten Sekunde neu schneiden (reel_neu_rendern.py MODUS=hook, Tor Pflicht → wieder ready); fehlende Quellen fragt
  # tor_quellen_anfragen.mjs beim Server an (Merkliste 24 h). Ergebnis-Dateien + Queue sichert git_sichern.sh.
  if [ ! -f /tmp/reel_tor_reparatur_$(date -u +%F) ] && [ -f "$REPO/automation/reel/reel_neu_rendern.py" ]; then
    touch "/tmp/reel_tor_reparatur_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_reel_tor_reparatur.lock; flock -n 9 || exit 0; echo START \$(date -u +%FT%H:%MZ); \
         if timeout 120 python3 automation/reel/reel_neu_rendern.py --selbsttest > /tmp/reel_neu_rendern_selbsttest.log 2>&1; then \
         MODUS=hook SCHARF=1 timeout 3000 python3 automation/reel/reel_neu_rendern.py | grep -E 'ERSETZT|DURCHGEFALLEN|FERTIG'; \
         MODUS=preis SCHARF=1 timeout 3000 python3 automation/reel/reel_neu_rendern.py | grep -E 'ERSETZT|DURCHGEFALLEN|FERTIG'; \
         else echo '⚠️ REEL-NEURENDERN Selbsttest rot (/tmp/reel_neu_rendern_selbsttest.log) — keine Reparatur'; fi; \
         SCHARF=1 timeout 900 /opt/node22/bin/node automation/reel/tor_quellen_anfragen.mjs | grep -E '📮|FERTIG'; \
         bash automation/git_sichern.sh 'Reel-Tor-Reparatur: neu geschnitten + Quellen angefragt [skip ci]' social/reels automation/reels_seed.csv auftraege/offen" \
        >> /tmp/reel_tor_reparatur.log 2>&1 9>&- & )
    echo "$(date -u +%H:%M) start reel_tor_reparatur (täglich)"
  fi
  # 🏷️ REEL-PREIS-REPARATUR alle 3 h (02.10.2026): nach der Preissenkung (350'008 Varianten, −11 %) sperrte der Säuberer
  # 12 von 18 wartenden Reels als preis-veraltet — die Tages-Reparatur oben war schon gelaufen, die Queue wäre bis morgen
  # leergelaufen. Läuft nur, wenn preis-veraltet-skip-Zeilen warten; Quelle: Server-Download oder Shopify-Produktvideo.
  RPR=/tmp/reel_preis_reparatur.log
  if [ -f "$REPO/automation/reel/reel_neu_rendern.py" ] && grep -q ',preis-veraltet-skip,' "$REPO/automation/reels_seed.csv" 2>/dev/null; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$RPR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 10800 ]; then
      touch "$RPR"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_reel_tor_reparatur.lock; flock -n 9 || exit 0; echo START \$(date -u +%FT%H:%MZ); \
           if timeout 120 python3 automation/reel/reel_neu_rendern.py --selbsttest > /tmp/reel_neu_rendern_selbsttest.log 2>&1; then \
           MODUS=preis SCHARF=1 timeout 3000 python3 automation/reel/reel_neu_rendern.py | grep -E 'ERSETZT|DURCHGEFALLEN|FERTIG'; \
           else echo '⚠️ REEL-NEURENDERN Selbsttest rot (/tmp/reel_neu_rendern_selbsttest.log) — keine Reparatur'; fi; \
           bash automation/git_sichern.sh 'Reel-Preis-Reparatur [skip ci]' social/reels automation/reels_seed.csv" \
          >> "$RPR" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) start reel_preis_reparatur (3 h, wartende preis-veraltete Reels)"
    fi
  fi
  # ✎ FB-CAPTION-KORREKTUR (23.09.2026, Betreiber «bearbeite selber wens nicht stimmt wie zb versandkosten»): feste
  # Ersetzungstabelle (Blitzversand/«in 1–2 Tagen»/CHF 65/Lockpreis), 45 s Takt, Abbruch beim ersten Meta-Sperrhinweis.
  # Erstlauf 23.09.: 7 von 25, dann Spam-Sperre nach 120 Löschungen — der tägliche Lauf macht dort weiter.
  if [ ! -f /tmp/fb_caption_$(date -u +%F) ] && [ -f "$REPO/automation/fb_caption_korrektur.mjs" ] && [ -s /tmp/meta_page_token ]; then
    touch "/tmp/fb_caption_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_fb_caption.lock; flock -n 9 || exit 0; SCHARF=1 timeout 3000 /opt/node22/bin/node automation/fb_caption_korrektur.mjs | grep -E '✅|✗|⛔|FERTIG'" \
        >> /tmp/fb_caption_korrektur.log 2>&1 9>&- & )
    echo "$(date -u +%H:%M) start fb_caption_korrektur (täglich)"
  fi
  # 🗑️ IG AUFRÄUMEN (Betreiber 25.09.2026: «lösche die post die nicht passen automatisch»). Gründe TEXT (Lieferantentext
  # im Lieferantenbild, ≥ 5 Wörter), PRODUKT (nicht mehr kaufbar, nur sicher zugeordnet), DOPPEL (behält den besten);
  # der FB-Zwilling (gleicher Textanfang, ≤ 3 h, genau einer) geht mit.
  # Schutz: > 500 Aufrufe nie, < 6 h nie, 5 je Tag, 45 s Takt, Abbruch beim ersten Meta-Sperrhinweis. Ledger _ig_geloescht.txt.
  if [ ! -f /tmp/ig_aufraeumen_$(date -u +%F) ] && [ -f "$REPO/automation/ig_aufraeumen.mjs" ] && [ -s /tmp/meta_page_token ]; then
    touch "/tmp/ig_aufraeumen_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_ig_aufraeumen.lock; flock -n 9 || exit 0; SCHARF=1 timeout 3000 /opt/node22/bin/node automation/ig_aufraeumen.mjs" \
        >> /tmp/ig_aufraeumen.log 2>&1 9>&- & )
    echo "$(date -u +%H:%M) start ig_aufraeumen (täglich, max 5)"
  fi
  # 🎬 LOKALE CJ-VIDEOS ANHÄNGEN (02.10.2026, Betreiber «grow videos push»): rohe CJ-Videos, die der Server für den Reel-Motor
  # schon geholt hat, gehören an ihre Produktseite — ohne CJ-Aufruf, also jederzeit (nicht nur im Vorrang-Fenster). Stündlich,
  # solange offen; Ledger = das des Nachtrags; neue Server-Downloads kommen über video_prio_index.py dazu. Grow-Deckel 1'000.
  VLA=/tmp/video_lokal_anhaengen.log
  if [ -f "$REPO/automation/video_lokal_anhaengen.mjs" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VLA" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 3000 ] || absturz_nachholen "$VLA"; then
      touch "$VLA"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_video_lokal.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\";
          python3 automation/video_prio_index.py; SCHARF=1 PAARE=dropship/_video_lokal_paare.json exec timeout 3300 /opt/node22/bin/node automation/video_lokal_anhaengen.mjs" \
          >> "$VLA" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) start video_lokal_anhaengen (lokale CJ-Videos an Produktseiten)"
    fi
  fi
  # 🎬 LIEFERANTENVIDEOS NACHHOLEN — bewusst in kleinen Schlucken. Von 34'824 aktiven
  # Produkten zeigen nur 144 ein Video, und CJ hat für die allermeisten auch keines: von 15
  # geprüften Kandidaten kam bei allen 15 `productVideo: null` zurück. Ein Lauf über den
  # ganzen Katalog kostete darum ~31'000 CJ-Punkte für vielleicht hundert Videos und nähme
  # dem Grind das Tagesbudget weg (das am 14.08. um 19:19 Uhr bereits erschöpft war). 60
  # Anfragen pro Tag sind neben 100'000 nichts und sammeln über die Wochen ein, was da ist.
  # 01.10.2026 GROW: Deckel 1'000 statt 250 Videos (Shopify-Hilfe; Upload-Probe wieder offen). Gemessen: die Tagesläufe
  # starteten zu irgendeiner Stunde, wenn der Grind die CJ-Punkte längst verbraucht hatte (Logs enden nach «Kandidaten»,
  # 0 Videos) → Start nur noch IM VORRANG-FENSTER (16:00–17:30, Grind ruht) und 250 statt 60.
  # 06.10.2026: Fenster liegt jetzt DIREKT nach dem Punkte-Reset (gemessen 00:00 UTC, cj_vorrang_fenster.sh + cj_reset_wache.py) —
  # um 16:00 war der Topf jeden Tag leer (05.10. 16:14: sofort 16900500, 0 Videos).
  # 02.10.2026 «grow videos push»: 375 von 403 Prüfungen (93 %) fanden KEIN Video → Vorrangliste jetzt aus dem Video-Index
  # (`video_prio_index.py`: nur Produkte, deren CJ-pid laut product/list ein Video hat; sichtbare zuerst; 502 offen).
  # 07.10.2026 (Plan Tag 8): heute 00:15–00:22 17 Videos, dann Container-Neustart — der Tages-Stempel liess keinen zweiten
  # Start zu (Rest des Fensters verschenkt). START-Marke + still_gestorben → im selben Fenster bis 3× nachholen.
  if [ "$VORRANGZEIT" = "1" ] && { [ ! -f /tmp/videos_$(date -u +%F) ] || still_gestorben /tmp/cj_video_backfill.log; }; then
    touch "/tmp/videos_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_cj_video_backfill.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\";
         python3 automation/video_prio_index.py; PRIO=dropship/_video_prio_index.txt CAP=250 exec /opt/node22/bin/node automation/cj_video_backfill.mjs" \
        >> /tmp/cj_video_backfill.log 2>&1 9>&- & )
    # ⚠️ CAP 300 war sinnlos: der Plan deckelt bei 250 Videos FUER DEN GANZEN SHOP. Der
    # Lauf prueft den Deckel jetzt vorab und arbeitet PRIO zuerst ab — die Plaetze gehoeren
    # der Ware, die auf der Startseite steht, nicht der naechstbesten in Anlegereihenfolge.
    echo "$(date -u +%H:%M) start cj_video_backfill (PRIO sichtbare Ware, 250/Tag im Vorrang-Fenster — User 19.08.: «überall mit videos, mache auch bei uns»)"
  fi
  # 📏 09.10.2026: Masstabellen-Stichprobe (nur lesen) — liefert CJ für unsere Mode eine cm-Tabelle als Beschreibungsbild, die wir
  # nicht zeigen? 40 CJ-Abrufe im Vorrang-Fenster (Tagesbudget ist sonst ab ~04 UTC leer). Bericht dropship/MASSTABELLE-PROBE.md.
  if [ "$VORRANGZEIT" = "1" ] && [ -f "$REPO/automation/masstabelle_probe.py" ] && [ ! -f /tmp/masstabelle_$(date -u +%F) ]; then
    touch "/tmp/masstabelle_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_masstabelle_probe.lock; flock -n 9 || exit 0; N=40 timeout 2400 python3 automation/masstabelle_probe.py" \
        >> /tmp/masstabelle_probe.log 2>&1 9>&- & )
    echo "$(date -u +%H:%M) start masstabelle_probe (40 CJ-Mode, OCR der Beschreibungsbilder)"
  fi
  # HYPE-REIHE DER STARTSEITE, einmal täglich (Auftrag des Betreibers 12.08.2026: «wenn hype
  # vorbei produkt ändern»). Der Lauf nimmt abgelaufene Artikel aus der Reihe und füllt aus den
  # hinterlegten Themen nach — das ist der Teil, der ohne Zutun laufen muss, damit die Reihe
  # nicht ein halbes Jahr lang dieselben sechs Artikel zeigt.
  # ⚠️ Was er NICHT kann: neue Themen finden. Dafür braucht es eine Web-Recherche, und die
  # gehört an den Anfang jeder Session (siehe CLAUDE.md). Der Automat hält die Reihe frisch,
  # aktuell hält sie nur, wer nachschaut, was gerade läuft.
  # ⚠️ 04.09.2026 — EINE SPERRE JE WAECHTER. Die taeglichen Waechter wurden bisher allein
  # ueber das ALTER ihres Logs gestartet. Das ist kein Prozess-Test: Ein Lauf, der lange
  # arbeitet und nichts schreibt, laesst die Log-Uhr stehen — und der Aufseher startet in
  # jeder Runde einen weiteren. Gemessen liefen SIEBEN google_size_metafeld gleichzeitig und
  # haben den geteilten Shopify-Eimer auf 57 von 2000 gedrueckt; jede andere Arbeit lief
  # daraufhin in «Throttled» und meldete leere Ergebnisse. Jeder Waechter nimmt jetzt eine
  # eigene flock-Sperre; ein Zweitstart endet von selbst.
  HY=/tmp/hype_kuratieren.log
  if [ -f "$REPO/automation/hype_kuratieren.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$HY" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$HY"; then
      touch "$HY"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # NUR_RAEUMEN: unbeaufsichtigt nur Abgelaufenes abräumen — Neuaufnahme braucht den
      # Kontaktbogen-Blick einer betreuten Runde (15.08.: 5 untaugliche Bilder auf Position 1).
      # 14.09.: Vorher den Export frisch halten (MAXALTER 86400 = No-op, wenn er juenger ist) — die
      # Neuaufnahme las sonst /tmp/export.jsonl vom 30.08. und sah kein neues Thema (Task #75).
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_hype_kuratieren.lock; flock -n 9 || exit 0; python3 automation/hype_export_bauen.py; NUR_RAEUMEN=1 exec python3 automation/hype_kuratieren.py" >> "$HY" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) hype_kuratieren gestartet (nur abräumen)"
    fi
  fi
  # QUERBEET, einmal täglich: aus jeder der 20 Welten ein Stück in EINE Reihe
  # (Betreiber 03.09.: «von bissel allen kategorien etwas»). Anders als die Hype-Reihe
  # darf das unbeaufsichtigt laufen — die Auswahl hängt nicht am Bild-Augenschein,
  # sondern an harten Bedingungen (≥3 Bilder, ab CHF 19, Google-Kanal, kein Risiko-Tag),
  # und ein Fehlgriff steht höchstens 10 Tage, dann räumt der nächste Lauf ihn weg.
  QB=/tmp/querbeet.log
  if [ -f "$REPO/automation/querbeet_kuratieren.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$QB" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$QB"; then
      touch "$QB"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_querbeet_kuratieren.lock; flock -n 9 || exit 0; exec python3 automation/querbeet_kuratieren.py" >> "$QB" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) querbeet_kuratieren gestartet"
    fi
  fi
  # BILD-REEL-NETZE, alle 12 h (13.12.2026): --stand schreibt dropship/_bild_reel_netze_aus.json; die Poster nehmen
  # Bild-Reels nur bei Stand < 48 h (fail-closed). Bisher schrieb ihn nur der Bau-Lauf im reel_engine_runner, der hinter dem
  # CJ-Motor nie drankam → 56 fertige Bild-Reels gesperrt, 0 Posts in 24 h. Jetzt unabhängig vom Bau.
  BN=/tmp/bild_reel_stand.log
  if [ -f "$REPO/automation/bild_reel_auswahl.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 43200 ]; then
      touch "$BN"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_bild_reel_stand.lock; flock -n 9 || exit 0; exec timeout 600 python3 automation/bild_reel_auswahl.py --stand" >> "$BN" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bild_reel_auswahl --stand gestartet"
    fi
  fi
  # VARIANTENNAMEN, einmal täglich (13.12.2026): die 600 zuletzt geänderten aktiven Produkte gegen die 425 geprüften
  # Regeln (variantennamen_regeln.json) — fängt neue Importe mit fehlübersetzten Auswahlnamen; Sicherung + --zurueck.
  VN=/tmp/variantennamen.log
  if [ -f "$REPO/automation/variantennamen_korrigieren.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$VN"; then
      touch "$VN"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_variantennamen.lock; flock -n 9 || exit 0; exec python3 automation/variantennamen_korrigieren.py --neueste 600 --schreiben" >> "$VN" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) variantennamen_korrigieren gestartet"
    fi
  fi
  # UNTERKATEGORIEN, einmal täglich (13.12.2026, Betreiber «neue produkten sauber sortieren»):
  # neue Ware ohne sort-/kat-Tag bekommt die sicheren Tags nach (nur tagsAdd, Sicherung + --zurueck).
  ST=/tmp/sort_tags.log
  if [ -f "$REPO/automation/sort_tags_nachtragen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$ST" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$ST"; then
      touch "$ST"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_sort_tags.lock; flock -n 9 || exit 0; exec python3 automation/sort_tags_nachtragen.py --abrufen --schreiben" >> "$ST" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) sort_tags_nachtragen gestartet"
    fi
  fi
  # >>> SUCHQUEUE-NACHFÜLLEN, höchstens einmal täglich (13.12.2026, Plan «Silvester + CJ-Suchqueue»): automation/cj_search_queue.txt hatte
  # 0 offene Aufträge (847 erledigt) → die Runner fielen auf den blinden Kategorie-Fill zurück. Hat die Queue < 10 offene Zeilen, hängt
  # queue_auffuellen.py die Saisonliste dropship/queue_saison_1312.json an (Dubletten/Sperrklassen/Form prüft queue_auffuellen.py selbst;
  # Begriffe mit abgelaufener «frist» fallen vorher weg — Silvester-Ware nach dem 18.12. kommt nicht mehr rechtzeitig an).
  # Idempotent: ein zweiter Lauf findet nur Dubletten. Der Selbsttest zieht die beiden Funktionen zwischen den Markern heraus und
  # läuft gegen eine KOPIE der Queue (CJ_QUEUE_DATEI); Log /tmp/suchqueue_nachfuellen.log, Sperre /tmp/lock_suchqueue_nachfuellen.lock.
  suchqueue_offen() { grep -v '^[[:space:]]*#' "$1" 2>/dev/null | grep -c '[^[:space:]]'; }
  suchqueue_nachfuellen() {  # $1 = Repo, $2 = Saisonliste (JSON); Queue = $CJ_QUEUE_DATEI oder <Repo>/automation/cj_search_queue.txt; Schwelle $SUCHQUEUE_MIN (10)
    local repo="$1" liste="$2" q="${CJ_QUEUE_DATEI:-$1/automation/cj_search_queue.txt}" min="${SUCHQUEUE_MIN:-10}" vor nach tmp rc
    echo "START suchqueue_nachfuellen $(date -u +%FT%H:%MZ) · Liste $(basename "$liste")"
    [ -f "$q" ] || { echo "PAUSE: Queue-Datei fehlt ($q)"; return 1; }
    [ -f "$liste" ] || { echo "PAUSE: Saisonliste fehlt ($liste)"; return 1; }
    vor=$(suchqueue_offen "$q")
    if [ "$vor" -ge "$min" ]; then echo "FERTIG suchqueue: $vor offene ≥ $min — nichts zu tun"; return 0; fi
    tmp=$(mktemp /tmp/suchqueue_XXXXXX.json) || { echo "PAUSE: mktemp"; return 1; }
    python3 - "$liste" "$tmp" "${SUCHQUEUE_HEUTE:-$(date -u +%F)}" "$q" "$repo/automation" <<'PY' || { rm -f "$tmp"; echo "PAUSE: Saisonliste nicht lesbar"; return 1; }
import json, re, sys
sys.path.insert(0, sys.argv[5])
from queue_auffuellen import norm
d = json.load(open(sys.argv[1], encoding="utf-8"))
liste = d.get("liste") if isinstance(d, dict) else d
heute = sys.argv[3]
gueltig = [k for k in liste or [] if not (k.get("frist") or "").strip() or k["frist"].strip() >= heute]
# Prüfung 13.12.2026: queue_auffuellen.verlauf() kennt «#ohne-ergebnis DATUM search:…» (cj_queue_runner.sh nach 3 Fehlläufen) nicht →
# solche Begriffe kämen bei jedem Nachfüllen wieder (je 3 CJ-Fehlläufe). Jeder Begriff, der in IRGENDEINER Queue-Zeile steht, bleibt draussen.
schon = {norm(m.group(1)) for z in open(sys.argv[4], encoding="utf-8") for m in [re.search(r"search:(.+?)\s*$", z)] if m}
neu = [k for k in gueltig if norm(re.sub(r"^\s*search:\s*", "", str(k.get("term", "")), flags=re.I)) not in schon]
print(f"Saisonliste: {len(liste or [])} Begriffe, {len(liste or []) - len(gueltig)} mit abgelaufener Frist (vor {heute}), {len(gueltig) - len(neu)} schon in der Queue (jede Form) weggelassen")
json.dump(neu, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
PY
    CJ_QUEUE_DATEI="$q" QUEUE_QUELLE="SUCHQUEUE-NACHFÜLLEN $(basename "$liste")" timeout 120 python3 "$repo/automation/queue_auffuellen.py" "$tmp" --schreiben
    rc=$?
    rm -f "$tmp"
    nach=$(suchqueue_offen "$q")
    echo "FERTIG suchqueue: offen vorher $vor, nachher $nach (rc $rc)"
    [ "$rc" -eq 0 ]
  }
  export -f suchqueue_offen suchqueue_nachfuellen
  SQN=/tmp/suchqueue_nachfuellen.log
  SQN_LISTE="$REPO/dropship/queue_saison_1312.json"
  if [ -f "$REPO/automation/queue_auffuellen.py" ] && [ -f "$SQN_LISTE" ] && [ "$(suchqueue_offen "$REPO/automation/cj_search_queue.txt")" -lt 10 ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SQN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$SQN"; then
      touch "$SQN"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_suchqueue_nachfuellen.lock; flock -n 9 || exit 0; suchqueue_nachfuellen \"$REPO\" \"$SQN_LISTE\"" >> "$SQN" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) suchqueue_nachfuellen gestartet"
    fi
  fi
  # <<< SUCHQUEUE-NACHFÜLLEN
  # BESTSELLER-ROTATION, einmal täglich (Betreiber 31.08.: «bestseller immernoch die gleichen
  # produkten»): mischt die MANUAL-Kollektion `bestseller` mit Datums-Seed — die Startseiten-
  # Reihe zeigt so jeden Tag eine andere Auswahl der 18 Bewertungssieger. Idempotent je Tag.
  BR=/tmp/bestseller_rotation.log
  if [ -f "$REPO/automation/bestseller_rotation.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BR"; then
      touch "$BR"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_bestseller_rotation.lock; flock -n 9 || exit 0; exec python3 automation/bestseller_rotation.py" >> "$BR" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bestseller_rotation gestartet"
    fi
  fi
  # BESTSELLER-AUFFUELLEN, einmal täglich (10.09.2026): Die Reihe «⭐ Unsere Bestseller» stand
  # bei 20 aktiven von 32 — die Sieger, aus denen sie am 29.08. kuratiert wurde, waren inzwischen
  # gedraftet (ausverkauft-lieferant / keine-lieferanten-ref / ghost-sale). Eine Reihe, die
  # «Bestseller» heisst und keine bewerteten Produkte mehr zeigt, ist eine leere Behauptung.
  # Ergaenzt aus Judge.me nur, was die BADGE-Bedingung erfuellt (≥4,0 ★ UND ≥3 Stimmen), hoechstens
  # 2 je Warengruppe (sonst siebenmal Kueche), und ENTFERNT nie etwas. Laeuft VOR der Rotation.
  BA=/tmp/bestseller_auffuellen.log
  if [ -f "$REPO/automation/bestseller_auffuellen.py" ] && [ -f /tmp/judgeme.env ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BA" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BA"; then
      touch "$BA"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_bestseller_auffuellen.lock; flock -n 9 || exit 0; WRITE=1 exec python3 automation/bestseller_auffuellen.py" >> "$BA" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bestseller_auffuellen gestartet"
    fi
  fi
  # NEUHEITEN-ROTATION, einmal täglich (05.09.2026, Audit mobil-startseite: «Neuheiten 2026» und
  # «Elektronik» zeigten 10/12 dieselben Beamer — CREATED_DESC folgt dem Grind). Holt je Welt das
  # juengste brauchbare Produkt an den Anfang der MANUAL-Kollektion `neu-eingetroffen`. Idempotent je Tag.
  NR=/tmp/neuheiten_rotation.log
  if [ -f "$REPO/automation/neuheiten_rotation.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$NR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$NR"; then
      touch "$NR"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_neuheiten_rotation.lock; flock -n 9 || exit 0; exec python3 automation/neuheiten_rotation.py" >> "$NR" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) neuheiten_rotation gestartet"
    fi
  fi
  # IG-DUPLIKAT-WACHE, einmal täglich (User 18.08.: «poste nie mehr das gleiche»): ein
  # externer Planer re-postet die alte Queue ~alle 12 Tage; bis die Quelle gefunden ist,
  # löscht die Wache jeden neuen Doppelpost (ältester bleibt, nie >10 Likes).
  IW=/tmp/ig_dup_wache.log
  if [ -f "$REPO/automation/ig_dup_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$IW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$IW"; then
      touch "$IW"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_ig_dup_wache.lock; flock -n 9 || exit 0; exec python3 automation/ig_dup_wache.py" >> "$IW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) ig_dup_wache gestartet"
    fi
  fi
  # HYPE-REVIEWS, einmal täglich: echte CJ-Reviews (≥4★) für die Trend-Reihe zu Judge.me —
  # Social Proof genau dort, wo die Startseite hinzeigt. Bricht bei leeren CJ-Punkten sauber ab.
  HR=/tmp/reviews_hype.log
  if [ -f "$REPO/automation/reviews_hype_lauf.sh" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$HR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$HR"; then
      touch "$HR"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash automation/reviews_hype_lauf.sh >> "$HR" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) hype-reviews Lauf gestartet"
    fi
  fi
  # TRESOR: Zugangsdaten nach einem Snapshot-Rewind zurückholen. /tmp wird mitgedreht — eine
  # Datei von NACH dem Snapshot (24.08. 15:36) ist danach weg, eine ältere überlebt. Die
  # Judge.me-Token vom 28.08. waren so schon nach Stunden verschwunden, und der tägliche
  # Bewertungs-Import endete als No-op. Sie liegen jetzt in einem Shop-Metafeld
  # (`ls_tresor`, Definition ausdrücklich mit storefront:NONE) und werden hier zurückgelegt.
  # Ins Repo dürfen sie nicht — es ist öffentlich.
  if [ -f "$REPO/automation/tresor.py" ]; then
    for PAAR in "judgeme:/tmp/judgeme.env" "cj:/tmp/cj_creds.env" "tiktok:/tmp/tt_creds.env" "dienste:/tmp/dienste.env" "meta:/tmp/meta.env"; do
      NAME="${PAAR%%:*}"; ZIEL="${PAAR#*:}"
      [ -s "$ZIEL" ] && continue
      if ( cd "$REPO" && python3 automation/tresor.py env "$NAME" "$ZIEL" >/dev/null 2>&1 ); then
        echo "$(date -u +%H:%M) $ZIEL aus dem Tresor wiederhergestellt"
      fi
    done
    # ⚠️ Die Einzelwert-Dateien, die die Social-Poster erwarten, aus meta.env ableiten.
    if [ -s /tmp/meta.env ]; then
      . /tmp/meta.env 2>/dev/null
      [ -n "$META_PAGE_TOKEN" ] && [ ! -s /tmp/meta_page_token ] && printf %s "$META_PAGE_TOKEN" > /tmp/meta_page_token && chmod 600 /tmp/meta_page_token
      [ -n "$META_APP_SECRET" ] && [ ! -s /tmp/meta_app_secret ] && printf %s "$META_APP_SECRET" > /tmp/meta_app_secret && chmod 600 /tmp/meta_app_secret
      [ -n "$META_IG_ID" ] && [ ! -s /tmp/meta_ig_id ] && printf %s "$META_IG_ID" > /tmp/meta_ig_id
    fi
  fi
  # ⚠️ SHOPIFY_CLIENT_ID/SECRET liegen bewusst NICHT im Tresor: Der Tresor IST ein Shop-Metafeld,
  # man braucht sie also, um ihn überhaupt zu öffnen. Sie im Tresor abzulegen wäre ein Schlüssel,
  # der im abgeschlossenen Schrank liegt. Sie gehören in die Umgebungs-Einstellungen des Kontos —
  # das ist der einzige Ort, den weder Rewind noch Container-Wechsel erreicht.
  # ECHTE CJ-BEWERTUNGEN, einmal täglich: Von 31 Produkten mit Besuchern hatte am 28.08.2026
  # genau EINES eine Bewertung — nicht wegen kaputter Technik (Judge.me hält 1'193 Bewertungen
  # auf 216 Produkten, die Shopify-Metafelder sind synchron), sondern wegen Abdeckung: 216 von
  # 49'000 sind 0,4 %. Der Lauf holt AUSSCHLIESSLICH echte Kundenkommentare vom Lieferanten
  # (≥4★, Mindestlänge) — erfundene Bewertungen sind ausgeschlossen.
  # ⚠️ Er braucht JUDGEME_PRIVATE_TOKEN aus /tmp/judgeme.env. Die Datei liegt in /tmp und
  # überlebt den Snapshot-Rewind NICHT; fehlt sie, endet der Lauf sauber als No-op.
  RV2=/tmp/cj_reviews_import.log
  if [ -f "$REPO/automation/cj_reviews_import.mjs" ] && [ -f /tmp/judgeme.env ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$RV2" 2>/dev/null || echo 0) ))
    # 08.10.2026 (Plan Tag 9): GEMESSEN — die letzten zwei Tagesläufe starben am stündlichen Container-Neustart nach 31 bzw.
    # 38 von 150 Produkten und kamen erst 24 h später wieder; von 2'695 Neuimporten waren 107 geprüft. Jetzt: START-Marke,
    # Schlusszeile FERTIG, still_gestorben holt nach; und solange eine volle Charge echten Fortschritt meldet («WEITER»,
    # rohe pids kosten keine CJ-Punkte), folgt nach einer Stunde die nächste Charge.
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$RV2" || still_gestorben "$RV2" \
       || { [ "$ALTER" -gt 3600 ] && letzter_lauf "$RV2" | grep -q "^FERTIG: .*WEITER"; }; then
      touch "$RV2"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      echo "START $(date -u +%FT%TZ) cj_reviews_import" >> "$RV2"
      # 05.09.2026: ERST die sichtbare Ware. Der alte Lauf nahm eine Zufallsscheibe aus 53'000
      # Produkten (Trefferchance auf ein sichtbares ~0,3 %); von 187 Produkten in den Startseiten-
      # Reihen hatten nur 23 eine Bewertung. bewertungen_prio.py baut die Arbeitsliste, der Ledger
      # des Importers macht sie über Container-Neustarts hinweg fortsetzbar.
      ( cd "$REPO" && setsid bash -c 'python3 automation/bewertungen_prio.py >> "'"$RV2"'" 2>&1; . /tmp/judgeme.env; . /tmp/cj_creds.env 2>/dev/null; . /tmp/dienste.env 2>/dev/null; . /tmp/secrets_env.sh 2>/dev/null; export CJ_EMAIL="${CJ_EMAIL:-$(cat /tmp/cj_email 2>/dev/null)}" CJ_API_KEY="${CJ_API_KEY:-$(cat /tmp/cj_apikey 2>/dev/null)}"; P=dropship/_bewertungen_prio.txt; if [ -s "$P" ]; then ONLY="$(head -400 "$P" | paste -sd, -)" LIMIT=400 MIN_SCORE=1 PER=8 /opt/node22/bin/node automation/cj_reviews_import.mjs; else LIMIT=120 MIN_SCORE=1 PER=6 /opt/node22/bin/node automation/cj_reviews_import.mjs; fi' >> "$RV2" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) cj-bewertungen gestartet"
    fi
  fi
  # TOTE LANDESEITEN, einmal täglich: Seiten, auf denen tatsächlich Besucher ankamen, die aber
  # nicht mehr kaufbar sind. Am 28.08.2026 waren das 76 von 234 — 12'320 Suchen im Monat allein
  # bei den rankenden. Die täglichen Wächter draften laufend Ware; keiner von ihnen weiss, ob
  # die Seite Verkehr hatte. Der Lauf legt NUR bei eindeutig gleichartigem aktivem Produkt
  # (Ähnlichkeit >= 0.70) selbst eine Weiterleitung an, alles andere kommt in den Bericht.
  # ⚠️ Er veröffentlicht NIE ein Draft — jedes hat einen Grund im Tag.
  # TIKTOK-KARUSSELL + VIDEO, einmal täglich: baut aus der Trend-Kollektion einen
  # mehrseitigen Foto-Post (Slides 1080x1920) und schneidet daraus ein 9:16-Video —
  # einmal ohne Ton (für den TikTok-Trend-Sound) und einmal mit eigener Musik.
  # ⚠️ Es POSTET NICHTS. TikToks Content-Posting-API steht für diesen Shop weiter in Review
  # (`unauthorized_client`); der einzige Weg, der heute funktioniert, ist der Upload von Hand
  # über tiktokstudio/upload. Das Werkzeug legt also nur das fertige Material bereit.
  # ⚠️ Es fasst kein Produkt zweimal an (eigenes Ledger + reels_seed.csv) — Doppelpost-Verbot.
  # RATGEBER OHNE WARE, einmal täglich: meldet veröffentlichte Ratgeber, die Ware mit NAMEN
  # und PREIS bewerben, zu der es nichts Aktives gibt — und solche ohne einen einzigen
  # kaufbaren Produktlink. Die Klasse waechst nach: jedes Mal, wenn ein Waechter ein Produkt
  # draftet (keine-lieferanten-ref, Dubletten, Medizinprodukte), wird ein Ratgeber, der es
  # bewirbt, zur Falschaussage. Gemessen am 28.08.: der Ratgeber mit dem zweitmeisten
  # Suchverkehr des Shops (77 Sitzungen) fuehrte auf KEIN kaufbares Produkt.
  # ⚠️ MELDET NUR. Ein automatisch untergeschobener Ersatzartikel ist ein Koederwechsel.
  ROW=/tmp/ratgeber_ohne_ware.log
  if [ -f "$REPO/automation/ratgeber_ohne_ware.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$ROW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$ROW"; then
      touch "$ROW"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_ratgeber_ohne_ware.lock; flock -n 9 || exit 0; exec python3 automation/ratgeber_ohne_ware.py" >> "$ROW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) ratgeber-ohne-ware geprüft"
    fi
  fi
  # HAENGENDE SERVER-QUITTUNGEN (01.10.2026): «laufend» > 3 h wird geschlossen, wenn das Nachholen nachweislich
  # geregelt ist (Download → Merkliste 24 h; Pin → späterer Lauf las die Pinnwand; lesende Aufträge). Alles andere
  # bleibt in der Ampel. Ohne das meldete die Ampel 8 h lang dieselben zwei Downloads — Rauschen verdeckt Pannen.
  if [ -f "$REPO/automation/auftrag_haenger_schliessen.py" ]; then
    # 22.10.2026: Selbsttest (Fälle + Mutanten) VOR dem Schliessen — ein Schliesser, der sich irrt, wischt echte Pannen weg
    if ! ( cd "$REPO" && timeout 60 python3 automation/auftrag_haenger_schliessen.py --selbsttest >/dev/null 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ auftrag_haenger_schliessen --selbsttest FEHLGESCHLAGEN — Schliesser ausgesetzt"
    else
    AH=$( cd "$REPO" && SCHARF=1 timeout 120 python3 automation/auftrag_haenger_schliessen.py 2>&1 | tail -1 )
    case "$AH" in "FERTIG: 0 "*) ;; *) echo "$(date -u +%H:%M) haenger: $AH"
      ( cd "$REPO" && bash automation/git_sichern.sh "Server-Quittungen: hängende geschlossen [skip ci]" auftraege/erledigt >/dev/null 2>&1 ) ;; esac
    fi
  fi
  # SPEICHER KÜRZEN (01.10.2026, Betreiber «a dann b aber nicht das fehler gibt»): Läufe dauern Stunden, der Container startet
  # stündlich neu → hier fortsetzen, bis die Fertig-Marke liegt. Ledger dropship/_speicher_kuerzen.tsv macht es idempotent.
  for SKK in aktiv-max10 cj-entwurf; do
    [ -f "$REPO/automation/speicher_bilder_kuerzen.py" ] || break
    [ -f "$REPO/dropship/_speicher_kuerzen_fertig_$SKK.txt" ] && continue
    # flock je Klasse: läuft schon ein Lauf, beendet sich der neue sofort (kein Doppelstart)
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_speicher_kuerzen_$SKK.lock; flock -n 9 || exit 0; \
        KLASSE=$SKK SCHARF=1 N=8000 exec python3 automation/speicher_bilder_kuerzen.py" >> "/tmp/speicher_kuerzen_$SKK.log" 2>&1 & )
  done
  # GOOGLE-NEUIMPORT (01.10.2026, Betreiber «google rangliste cj sachen pushen»): neue Ware sofort mit Google-Kategorie +
  # Geschlecht statt erst durch die Tagesläufer (13/25 Neuimporte standen ohne Kategorie im einzigen Kanal mit Verkäufen).
  GN=/tmp/google_neuimport.log
  if [ -f "$REPO/automation/google_neuimport.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 3300 ]; then
      touch "$GN"
      ( cd "$REPO" && SCHARF=1 STUNDEN=3 timeout 600 python3 automation/google_neuimport.py >> "$GN" 2>&1 )
    fi
  fi
  # 05.10.2026 (Bereich «kategorie», unverändert aus dem Ursprungsergebnis; Nachbesserung erhöht nur die Kanarienzahl 17 → 26):
  # Kanarienvögel der Titelregeln VOR dem scharfen kategorie_wache-Lauf — eine Regeländerung, die einen der Fälle (316 am 14.10.; Steckdose,
  # Adventskalender Blind Box, Stunt-Hund mit Fernbedienung, Saugroboter/Staubsauger-Roboter/Roboter-Staubsauger, Tierkamera,
  # Katzen-Laserpointer, Futterautomat, Trainingsjacke …) kippt, darf nicht schreiben. Ohne Shop-Zugriff, < 1 s.
  if [ -f "$REPO/automation/kategorie_wache.py" ]; then
    if ! ( cd "$REPO" && timeout 60 python3 automation/kategorie_wache.py --test > /tmp/kategorie_kanarien.log 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ KATEGORIE-KANARIEN: $(grep -c '❌' /tmp/kategorie_kanarien.log) von $(grep -c '^  ' /tmp/kategorie_kanarien.log) Regeln falsch — kategorie_wache NICHT scharf starten (SCHARF-Block Z. ~945 überspringen), Regeln prüfen"
      touch /tmp/kategorie_wache.kanarien_fehler
    else
      rm -f /tmp/kategorie_wache.kanarien_fehler
    fi
  fi
  # 22.10.2026 (Runde 04:25): Kanarienvögel der Google-Produktkategorie — BEIDE Umsetzungen (google_kategorie.py + .mjs) und ihre Übereinstimmung.
  # Anlass: Spielzeug mit Tag `kinder` landete als «Baby & Toddler» im Feed (18 Produkte). Ohne Shop-Zugriff, < 2 s; nur Meldung, kein Schreibstopp.
  if [ -f "$REPO/automation/google_kategorie_kanarien.py" ]; then
    if ! ( cd "$REPO" && timeout 60 python3 automation/google_kategorie_kanarien.py > /tmp/google_kategorie_kanarien.log 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ GOOGLE-KATEGORIE-KANARIEN: $(grep -c '❌' /tmp/google_kategorie_kanarien.log) Fälle falsch — automation/google_kategorie.py/.mjs prüfen (Log /tmp/google_kategorie_kanarien.log)"
    fi
  fi
  # 22.10.2026: Kanarienvogel des VideoObject-Blocks (Quelle dropship/theme_patches/video_auszeichnung_*.liquid) — ohne Shop-Zugriff, < 2 s; nur Meldung.
  if [ -f "$REPO/automation/video_auszeichnung_kanarien.py" ]; then
    if ! ( cd "$REPO" && timeout 60 python3 automation/video_auszeichnung_kanarien.py > /tmp/video_auszeichnung_kanarien.log 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ VIDEO-AUSZEICHNUNG-KANARIEN: $(grep -c '❌' /tmp/video_auszeichnung_kanarien.log) Verstösse — dropship/theme_patches/video_auszeichnung_*.liquid prüfen (Log /tmp/video_auszeichnung_kanarien.log)"
    fi
  fi
  # 22.10.2026: HEADLESS-KANAL (App «Luxe Style Headless») spiegelt den Onlineshop — Betreiber-Screenshot «Schneidebretter · Kategorie nicht gefunden».
  # Täglich: Lücke messen UND schliessen (Betreiber-Freigabe 22.10. «Headless: Ja, veröffentlichen»; neue Importe tauchen sonst täglich als Lücke auf).
  # Notbremse: Datei dropship/_headless_spiegel_aus.txt anlegen → dann nur noch MESSEN. Deckel MAX=3000 Produkte je Lauf, Werbetest-Sperre eingebaut,
  # Rückgängig-Ledger dropship/_headless_spiegel.tsv. Im Hintergrund (ein Lauf kann Minuten dauern); Bericht dropship/HEADLESS-KANAL-2026-10-22.md.
  HLM=/tmp/headless_spiegel_messung.log
  if [ -f "$REPO/automation/headless_spiegel.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$HLM" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 82800 ]; then
      if [ -f "$REPO/dropship/_headless_spiegel_aus.txt" ]; then
        ( cd "$REPO" && timeout 280 python3 automation/headless_spiegel.py >> "$HLM" 2>&1 )
        echo "$(date -u +%H:%M) headless_spiegel (nur Messung, Notbremse gesetzt): $(tail -1 "$HLM" | cut -c1-160)"
      else
        ( cd "$REPO" && MAX=3000 nohup timeout 1500 python3 automation/headless_spiegel.py --scharf >> "$HLM" 2>&1 & )
        echo "$(date -u +%H:%M) headless_spiegel: Lauf im Hintergrund gestartet (Log $HLM)"
      fi
    fi
  fi
  # 22.10.2026: UNTERKATEGORIEN (Betreiber-Screenshot «Elektronik & Technik»: so viele Produkte, kein Filter/keine Unterkategorie). Die Chips der App sind die
  # Menü-Unterpunkte; GEMESSEN 22.10.: Technik 31 %, Herren 26 %, Beauty 29 %, Schmuck & Uhren 21 % der Produkte in KEINER Unterkollektion. Täglich die billigen
  # Selbsttests (Wächter + Menü-Werkzeug + Regeln der Keyword-Kollektionen), wöchentlich die Messung (~12 min, im Hintergrund, Anspruch VOR dem Start).
  # Ergebnis: Ampel «🗂️ UNTERKATEGORIEN», Bericht dropship/UNTERKATEGORIEN-ABDECKUNG.md. Das Menü ändert nur automation/menue_unterkat_ordnen.py (von Hand, SCHARF=1).
  UKM=/tmp/unterkat_abdeckung.log
  if [ -f "$REPO/automation/unterkat_abdeckung.py" ]; then
    if ! ( cd "$REPO" && timeout 90 python3 automation/unterkat_abdeckung.py --selbsttest >/dev/null 2>&1 && timeout 90 python3 automation/menue_unterkat_ordnen.py --selbsttest >/dev/null 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ UNTERKATEGORIEN-SELBSTTEST fehlgeschlagen (automation/unterkat_abdeckung.py / menue_unterkat_ordnen.py --selbsttest)"
    fi
    ALTER=$(( $(date +%s) - $(stat -c %Y "$UKM" 2>/dev/null || echo 0) ))
    # 01.12.2026: + Nachholen (absturz_nachholen/still_gestorben) und START/FERTIG-Marken über unterkat_lauf.sh — die Wochenmessung starb seit dem 22.10. an
    # «dauerhaft gedrosselt»/Container-Neustart und wurde erst nach weiteren 6 Tagen wieder versucht (Ampel «seit 40 Tagen nicht erneuert»).
    if [ "$ALTER" -gt 518400 ] || absturz_nachholen "$UKM" || still_gestorben "$UKM"; then
      touch "$UKM"
      ( cd "$REPO" && nohup bash -c "exec 9>/tmp/lock_unterkat.lock; flock -n 9 || exit 0; exec >> \"$UKM\" 2>&1; bash automation/unterkat_lauf.sh" 9>&- & )
      echo "$(date -u +%H:%M) unterkat_abdeckung: Wochenmessung im Hintergrund gestartet (Log $UKM)"
    fi
  fi
  # 22.10.2026: SERVER-PLATTE (Sauber-Inventur «betrieb»): die tägliche Quittung server-zustand trägt `df -h /` des Hetzner-Servers; 21.10. 100 % / 115 MB frei
  # erklärte den stillen Agenten, den toten Wächter und die mitten im Lauf gestorbenen Aufträge. Nur der Selbsttest läuft hier (billig); die Ampelzeile
  # «SERVER-PLATTE» liest die Quittung selbst. Abhilfe steht in der Zeile (server/platte-schlank.sh, root auf dem Server).
  if [ -f "$REPO/automation/server_platte_wache.py" ]; then
    if ! ( cd "$REPO" && timeout 60 python3 automation/server_platte_wache.py --selbsttest >/dev/null 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ SERVER-PLATTE-SELBSTTEST fehlgeschlagen (automation/server_platte_wache.py --selbsttest)"
    fi
  fi
  # 22.10.2026: CLAUDE-SCRATCH-Selbsttest (rm -rf unter /tmp/claude-0 — eine kaputte Regel löscht frische Arbeitsordner der laufenden Sitzung).
  if [ -f "$REPO/automation/claude_scratch_raeumen.sh" ]; then
    if ! ( cd "$REPO" && timeout 100 bash automation/claude_scratch_raeumen.sh --selbsttest >/dev/null 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ CLAUDE-SCRATCH-SELBSTTEST fehlgeschlagen (automation/claude_scratch_raeumen.sh --selbsttest) — Aufräumen im Keepalive prüfen"
    fi
  fi
  # 22.10.2026: Selbsttests der in der Prüfung gehärteten Werkzeuge (Pinterest-Vorab-Quittung fail-closed, Medizinprodukte-Muster) — billig, ohne Netz.
  if [ -f "$REPO/automation/browser/pinterest_vorab.mjs" ]; then
    if ! ( cd "$REPO" && timeout 60 "$(command -v node || echo /opt/node22/bin/node)" automation/browser/pinterest_vorab.mjs --selbsttest >/dev/null 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ PINTEREST-VORAB-SELBSTTEST fehlgeschlagen (automation/browser/pinterest_vorab.mjs --selbsttest) — Pins ohne Vorab-Quittung riskieren Doppel-Pins"
    fi
  fi
  if [ -f "$REPO/automation/medizinprodukte_guard.py" ]; then
    if ! ( cd "$REPO" && timeout 60 python3 automation/medizinprodukte_guard.py --selbsttest >/dev/null 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ MEDIZINPRODUKTE-SELBSTTEST fehlgeschlagen (automation/medizinprodukte_guard.py --selbsttest)"
    fi
  fi
  # 22.10.2026: LIZENZ-PARITÄT — die Liste der Lizenzfiguren steht in vier Kopien (Bild-/Reel-Auswahl, TikTok-Karussell, Reel-Motor, Pinterest); ein Unterschied lässt Ware
  # über genau einen Poster doch laufen. Selbsttest + Prüfung (kein Netz); `--angleichen` heilt. Auch social_saison_vorrang.py filtert damit.
  if [ -f "$REPO/automation/lizenz_figur_paritaet.py" ]; then
    if ! ( cd "$REPO" && timeout 60 python3 automation/lizenz_figur_paritaet.py --selbsttest >/dev/null 2>&1 && timeout 60 python3 automation/social_saison_vorrang.py --selbsttest >/dev/null 2>&1 ); then
      echo "$(date -u +%H:%M) ⚠️ LIZENZ-PARITÄT-SELBSTTEST fehlgeschlagen (lizenz_figur_paritaet.py / social_saison_vorrang.py --selbsttest)"
    fi
    LP=$(cd "$REPO" && timeout 30 python3 automation/lizenz_figur_paritaet.py --zeile 2>/dev/null)
    [ -n "$LP" ] && echo "$(date -u +%H:%M) $LP"
  fi
  # Hinweis für den SCHARF-Block (Z. ~945): davor `[ -f /tmp/kategorie_wache.kanarien_fehler ] && skip` einbauen.
  # KATEGORIE-NEUWARE (02.10.2026, Verbesserungsrunde): der Grind legt ~250 Produkte/Tag an, die Tageswache ordnete sie
  # erst bis zu 24 h später ein (Ampel 285 ohne Kategorie) — stündlich, nur Produkte ohne Kategorie, Sperre im Skript.
  KW=/tmp/kategorie_neuware.log
  if [ -f "$REPO/automation/kategorie_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 3300 ] && [ ! -f /tmp/kategorie_wache.kanarien_fehler ]; then
      touch "$KW"
      ( cd "$REPO" && SCHARF=1 CAP=1500 timeout 900 python3 automation/kategorie_wache.py >> "$KW" 2>&1 )
      # danach Kinderkleidung bei Google auf den Babyzweig + age_group (liest die eben gesetzte Shopify-Kategorie)
      [ -f "$REPO/automation/kinder_google_pfad.py" ] && ( cd "$REPO" && SCHARF=1 timeout 600 python3 automation/kinder_google_pfad.py >> "$KW" 2>&1 )
    fi
  fi
  # GOOGLE-KATEGORIE-UMZUG (05.10.2026, Verbesserungsrunde): grobe Sammelzweige (Fitness/Decor/Pet/Kitchen/Tools) mit eindeutigem
  # Warenwort in den richtigen Zweig (Velohelm → Bicycle Helmets, Nackenkissen → Bedding > Pillows …); Fein-Stufe darf nur
  # innerhalb verfeinern, KI-Stufe ruht ohne Guthaben. Täglich, eigener frischer Bulk-Export, Kanarienvögel im Skript (Abbruch).
  GKU=/tmp/google_kategorie_umzug.log
  if [ -f "$REPO/automation/google_kategorie_umzug.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GKU" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GKU"; then
      touch "$GKU"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_google_kategorie_umzug.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
          SCHARF=1 timeout 2400 python3 automation/google_kategorie_umzug.py 2>&1 | grep -v '^     '; \
          SCHARF=1 ZEIGEN=0 timeout 900 python3 automation/werkzeug_korb_shop.py 2>&1 | grep -v '^   '; \
          SCHARF=1 ZEIGEN=0 timeout 600 python3 automation/aroma_kategorie.py 2>&1 | grep -E '^(PLAN|FERTIG|ABBRUCH)'; \
          SCHARF=1 timeout 1800 python3 automation/haar_fein.py 2>&1 | grep -E '^(HAAR-FEIN|Kanarien|Google-Pfad)'; \
          SCHARF=1 timeout 900 python3 automation/nagel_titel.py 2>&1 | grep -E '^(NAGEL-TITEL|FERTIG|Kanarien)'; \
          SCHARF=1 timeout 2400 python3 automation/kosmetik_fein.py 2>&1 | grep -E '^(KOSMETIK-FEIN|Kanarien|Google-Pfad)'; \
          SCHARF=1 timeout 900 python3 automation/nagel_fein.py 2>&1 | grep -E '^(NAGEL|FERTIG)'; \
          SCHARF=1 timeout 900 python3 automation/rc_fein.py 2>&1 | grep -E '^(RC-FEIN|Kanarien|Google-Pfad)'; \
          SCHARF=1 timeout 1500 python3 automation/uhren_fein.py 2>&1 | grep -E '^(UHREN-FEIN|Kanarien|Google-Pfad)'; \
          SCHARF=1 timeout 1500 python3 automation/titelprobe_fein.py 2>&1 | grep -E '^(TITELPROBE|Google-Pfad|Kanarien)'; \
          SCHARF=1 timeout 2400 python3 automation/kleid_rock_tags.py 2>&1 | grep -E '^(KLEID-ROCK|Kanarien)'; \
          SCHARF=1 timeout 2400 python3 automation/schuhe_fein.py 2>&1 | grep -E '^(SCHUH|FERTIG)'; \
          SCHARF=1 timeout 1800 python3 automation/spielzeug_trennung.py 2>&1 | grep -E '^(SPIELZEUG|FERTIG)'; \
          SCHARF=1 timeout 2400 python3 automation/shopify_fein.py 2>&1 | grep -E '^(SHOPIFY-FEIN|FERTIG|⚠️)'; \
          SCHARF=1 timeout 600 python3 automation/google_id_zu_name.py 2>&1 | grep -E '^(GOOGLE-ID|Google-Pfad)'" >> "$GKU" 2>&1 9>&- & )
    # 09.10.2026 (Betreiber «weiter»): nagel_titel.py VOR kosmetik_fein/nagel_fein — 穿戴甲 kam als «Wear Armor», «Rüstung»,
    # «Nagelverstärkungstabletten» (Google: Vitamine) in den Shop; 83 Titel nach Bildsichtung + 3 per Regel + 20 Fremdartikel im
    # Nagel-Korb (Mauspad, MP3, Angelhaken …). Regel data/nagel_titel_regel.json = Importer (fallenSicher). Neue Titel «Press-on-Nägel»
    # ordnet kosmetik_fein danach selbst auf False Nails.
    # 08.10.2026 (Betreiber «ordne alles sauber ein»): nagel_fein.py NACH kosmetik_fein — CJ nennt Press-on-Sets (Grössen XS–L,
    # Jelly-Kleber) «Nagelsticker»; nur Grössenoption/Beschreibung trennen sie von echten Stickern (96 + 34 gesetzt). kosmetik_fein
    # überspringt die hier gesetzten Press-on-Produkte und vergröbert seit heute nie (shopify-feiner/google-feiner).
    # 08.10.2026 (Betreiber «weiter feinkategorie verbessern»): shopify_fein.py — 27'897 aktive standen in Shopify auf einer Klasse
    # MIT Unterklassen, Google hat darunter kein Blatt (Clothing Tops 4'671, Handbags 880, Pants 772, Ladegeräte 742, Halsbänder 733,
    # Leinen 727, Jacken 715, Näpfe 544, Kissen 250) → Titelregeln je Elternklasse aus data/shopify_fein.json (Kanarien 164/164),
    # nur exakt die Elternklasse wird angefasst, Google bleibt; neue Klasse = JSON-Block, kein neues Skript.
    # 08.10.2026 (Betreiber «saubere trennung»): spielzeug_trennung.py — Bausteine/Holzpuzzles trugen Typ «Spass-Elektronik» + Tag rc
    # (841/1'040 rc nicht ferngesteuert, alle in der RC-Kollektion) → rc nur bei RC-/Elektronik-Wort, Typ «Spielzeug & Spiele»;
    # dieselbe Regel im Importer (cj_category_fill.mjs spielzeugTrennung, data/spielzeug_trennung.json, Gleichlauf 1'040/0).
    # 08.10.2026 (Betreiber «verbessere feinkataloge»): schuhe_fein.py — 5'646 Schuhe standen in Shopify nur auf «Shoes» (aa-8;
    # Google hat darunter keine Klasse, kategorie_fein kam nie weiter) → Sneakers/Stiefel/Sandalen/… + Kinderzweig aus dem Titel,
    # nur grobe aa-8/aa-8-11 werden angefasst (Kanarien 52/52), Google bleibt «Shoes».
    # 08.10.2026 (Betreiber «weiter fein katalog verbessern»): titelprobe_fein.py — Kleidung/Schmuck, deren Titel der
    # Google-Klasse widerspricht (142 «Dresses» waren Röcke/Blusen/Nachthemden), setzt Google + Shopify aus dem Titelwort;
    # kleid_rock_tags.py bindet die Kollektionen «Kleider»/«Röcke» (Tags kategorie-kleid/-rock) an Kategorie + Titel.
    # 07.10.2026 (Betreiber «alles andere auch»): uhren_fein.py trennt Uhr/Smartwatch/Armband (Shopify aa-6-11/-12/-10-1),
    # google_id_zu_name.py übersetzt nackte Google-Nummern («567», «1») in Pfade (Titelwort zuerst).
    # 07.10.2026 (Betreiber «das muss perfekt sein» / «super mache mehr»): haar_fein.py löst Googles Sammelkorb «Hair Care» auf
    # (Glätteisen/Föhn/Bürsten fein, Gesichtsdampfer/Rasierer/Munddusche/Luftreiniger in ihren Zweig), kosmetik_fein.py ordnet
    # «Cosmetics» per Titelwort fein (Pinsel → Makeup Brushes, Press-on → False Nails …) — beide setzen Google UND Shopify.
    # 07.10.2026: aroma_kategorie.py — Diffuser/Luftbefeuchter/Duftöl in Shopify- UND Google-Kategorie (154 standen als Cosmetic Tools / Hair Care).
    # 07.10.2026: werkzeug_korb_shop.py zieht danach die SHOP-Seite nach (Typ, Shopify-Kategorie, Tags werkzeug/heimwerken)
    # für alles, was der Umzug aus «Hardware > Tools» geholt hat — Kalimba nicht mehr im Werkzeug-Regal.
    elif [ -s "$GKU" ]; then
      grep '^FERTIG' "$GKU" | tail -1 | sed "s/^/$(date -u +%H:%M) Google-Umzug: /"
    fi
  fi
  # KATEGORIE-FEIN + KLEIDER-MERKMALE → seit 06.10.2026 am Rundenbeginn (siehe dort).
  # GOOGLE-FEIN-KI (02.10.2026, Betreiber «google push und coole fein kategorien»): ~7'100 Google-Kanal-Produkte in groben
  # Zweigen → Gemini + ChatGPT wählen den Unterpfad, geschrieben nur bei Einigkeit. 2 Arbeiter (4 = ChatGPT-429), flock je Anteil,
  # bis die Fertig-Marke dropship/_google_fein_ki_fertig_KvonN.txt steht (übersteht Container-Neustarts über das Ledger).
  if [ -f "$REPO/automation/google_fein_ki.py" ] && [ -f /tmp/google_fein_ki_export.jsonl ]; then
    for GK in 1 2; do
      [ -f "$REPO/dropship/_google_fein_ki_fertig_${GK}von2.txt" ] && continue
      # 02.10.: nacheinander statt parallel — zwei Arbeiter leerten das Groq-Minutenkontingent, der SEO-Autopilot hing in 429
      [ "$GK" = 2 ] && [ ! -f "$REPO/dropship/_google_fein_ki_fertig_1von2.txt" ] && continue
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_google_fein_ki_$GK.lock; flock -n 9 || exit 0; \
          EXPORT=/tmp/google_fein_ki_export.jsonl SCHARF=1 TEIL=$GK/2 GROQ_MODELL=openai/gpt-oss-20b GROQ_AUSWEICH= exec python3 automation/google_fein_ki.py" >> "/tmp/google_fein_ki_$GK.log" 2>&1 & )
    done
  fi
  # OBERKLASSE-NEUIMPORT (08.10.2026, Verbesserungsrunde): ~70 Neuimporte/Tag landen bei Google auf einer Oberklasse (CJ-Gruppe
  # stempelt nur den Korb; gemessen 483 seit 01.10.). Die KI-Stufe oben lief nur EINMAL über einen festen Export (02.10.).
  # Täglich: (1) oberklasse_lernen.py — Regeln gelernt aus 16'351 geprüften Urteilen vom 07.10. (Gegenprobe 80/20 ≥ 95 % Pflicht,
  # sonst schreibt es nichts); (2) der Rest ohne Regel → google_fein_ki.py (Zwei-Modell-Einigkeit, nur innerhalb der Oberklasse).
  # KI-Stufe mit dem MASSEN-Modell gpt-oss-20b ohne Ausweichen (zweitmodell.py: 120b/qwen bleiben für Bestellungen + SEO);
  # Kontingent leer → Lauf endet, Ledger hält den Stand, nächster Tag macht weiter.
  # (0) seit 09.10.: oberklasse_nachlernen.py — die einigen KI-Urteile (ok/keiner) fliessen zurück in die Lerndaten, sonst
  # beurteilt die KI jeden Tag dieselben Produkttypen neu und ohne Kontingent bleibt die Neuware grob.
  OKL=/tmp/oberklasse_lernen.log
  if [ -f "$REPO/automation/oberklasse_lernen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$OKL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$OKL"; then
      touch "$OKL"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_oberklasse_lernen.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
          timeout 300 python3 automation/oberklasse_nachlernen.py 2>&1 | grep -E '^OBERKLASSE-NACHLERNEN'; \
          SCHARF=1 TAGE=14 KI_EXPORT=/tmp/oberklasse_ki.jsonl timeout 1800 python3 automation/oberklasse_lernen.py 2>&1 | grep -E '^(OBERKLASSE|GEGENPROBE|  KI-Export|Präzision)'; \
          EXPORT=/tmp/oberklasse_ki.jsonl SCHARF=1 GROQ_MODELL=openai/gpt-oss-20b GROQ_AUSWEICH= timeout 3600 python3 automation/google_fein_ki.py 2>&1 | grep -E '^(geprüft|FERTIG|PAUSE)'" >> "$OKL" 2>&1 9>&- & )
    fi
  fi
  # SEO-AUTOPILOT (02.10.2026, Betreiber «mach besser als soro»): täglich EIN Ratgeber aus echter CH-Suchnachfrage
  # (Google-Vorschläge gl=ch), nur Themen mit ≥ 6 kaufbaren Produkten, Faktenprüfung durch Zweitmodell, FAQ-JSON-LD;
  # danach Wirkungsmessung (dropship/SEO-AUTOPILOT.md) und 15 bestehende Artikel aufwerten (passende Produkte + FAQ/JSON-LD,
  # Text unverändert; Produktblock alle 30 T neu). Marke je Tag, flock gegen Doppelstart.
  # ⚠️ 04.12.2026 GEMESSEN (/tmp/seo_autopilot.log): die Tagesmarke entsteht NUR, wenn der Neu-Artikel-Schritt gelingt. Scheiterte er (Regeln «ß statt ss»,
  #    «zu kurz», Groq 429), startete der Block bei JEDEM Aufseher-Zyklus neu — 855 Läufe seit 23.11., 344 allein am 03.12. (je ~60 Groq-Anfragen,
  #    überwiegend 429, dazu Schreibversuche am selben Artikel). Jetzt höchstens ein Versuch alle 2 h (Marke /tmp/seo_autopilot_versuch.stamp, überlebt
  #    Neustarts); gelingt der Neu-Artikel, bleibt es bei der Tagesmarke. Gegenstück in seo_autopilot.py: ist_faellig() («teil»/«fehler» nur 1×/Tag).
  SA_MARKE="/tmp/seo_autopilot_$(date -u +%F).done"
  SA_VERSUCH=/tmp/seo_autopilot_versuch.stamp
  if [ -f "$REPO/automation/seo_autopilot.py" ] && [ ! -f "$SA_MARKE" ] && [ "$(date -u +%H)" -ge 7 ] \
     && [ $(( $(date +%s) - $(stat -c %Y "$SA_VERSUCH" 2>/dev/null || echo 0) )) -gt 7200 ] && touch "$SA_VERSUCH"; then
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_seo_autopilot.lock; flock -n 9 || exit 0; \
        SCHARF=1 MAX=1 timeout 1800 python3 automation/seo_autopilot.py && touch '$SA_MARKE'; \
        timeout 300 python3 automation/seo_autopilot.py --messen; \
        SCHARF=1 N=15 timeout 2400 python3 automation/seo_autopilot.py --auffrischen" >> /tmp/seo_autopilot.log 2>&1 & )
  fi
  # INDEXNOW (02.10.2026, Betreiber «programmiere tools selber» statt Apps wie «IndexNow Kit»): ChatGPT, Copilot und
  # DuckDuckGo lesen den Bing-Index; 2 der letzten 4 Bestellungen kamen über ChatGPT. Täglich ≤ 10'000 Seiten an IndexNow,
  # Kollektionen/Artikel/Seiten alle 30 T, Produkte alle 90 T (nur Neues/Rückstand, Neuware zuerst — indexnow_netz.py, 21.10.2026), Takt 6 h
  # statt 24 h (neue Importe erreichen Bing am selben Tag), tote Adressen einmal als «entfernt». Schlüssel-Datei: luxestyle.ch/<key>.txt → CDN (Redirect).
  IXN=/tmp/indexnow_melden.log
  if [ -f "$REPO/automation/indexnow_melden.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$IXN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 21600 ] || absturz_nachholen "$IXN" || still_gestorben "$IXN"; then
      touch "$IXN"
      ( cd "$REPO" && timeout 1800 python3 automation/indexnow_melden.py >> "$IXN" 2>&1 )
      echo "$(date -u +%H:%M) indexnow_melden: $(tail -1 "$IXN")"
    fi
  fi
  # THEME-MARKEN (21.10.2026, Spähtrupp wf_32ed9d12 L3): steht jede kleine Theme-Änderung (Blog-Seitenleiste …) noch im LIVE-Theme? Ein
  # Horizon-Update oder Editor-Speichern überschreibt still. Täglich (24 h), Marken-Liste in theme_marken_wache.py; Ampel «THEME-MARKEN».
  TMW=/tmp/theme_marken_wache.log
  if [ -f "$REPO/automation/theme_marken_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TMW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$TMW" || still_gestorben "$TMW"; then
      touch "$TMW"
      ( cd "$REPO" && timeout 300 python3 automation/theme_marken_wache.py >> "$TMW" 2>&1 )
      echo "$(date -u +%H:%M) theme_marken_wache: $(tail -1 "$TMW")"
    fi
  fi
  # ECHTE BEWERTUNGEN (21.10.2026, Betreiber «produktbewertungen» → «Echte Bewertungen sammeln»): Judge.me hat 16'891 Bewertungen, 0 von eigenen
  # Käufern; die Wache zählt täglich Bestellungen, fällige (≥ 21 T geliefert) und Bewertungen dieser Käufer (nur Zähler, nie Namen/Adressen),
  # Ampel «ECHTE BEWERTUNGEN». Nur lesen (Judge.me-Token aus /tmp/judgeme.env), 24 h Takt.
  EBW=/tmp/echte_bewertungen_wache.log
  if [ -f "$REPO/automation/echte_bewertungen_wache.py" ] && [ -f /tmp/judgeme.env ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$EBW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$EBW" || still_gestorben "$EBW"; then
      touch "$EBW"
      ( cd "$REPO" && . /tmp/judgeme.env && timeout 300 python3 automation/echte_bewertungen_wache.py >> "$EBW" 2>&1 )
      echo "$(date -u +%H:%M) echte_bewertungen_wache: $(tail -1 "$EBW")"
    fi
  fi
  # GESCHENK-WELTEN (02.10.2026, 12-Tage-Plan Tag 3): «für Sie/Ihn/Kinder» nach Warenart statt Tag-UND (vorher 22/24 Schmuck,
  # 22/24 Uhren, 16/24 Babykleider). Täglich neu wählen (Neuimporte, Drafts fallen raus), Tags nachziehen, erste 48 reihum.
  GW=/tmp/geschenk_unterwelten.log
  if [ -f "$REPO/automation/geschenk_unterwelten.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GW" || still_gestorben "$GW"; then
      touch "$GW"
      ( cd "$REPO" && SCHARF=1 timeout 2400 python3 automation/geschenk_unterwelten.py >> "$GW" 2>&1 )
      echo "$(date -u +%H:%M) geschenk_unterwelten: $(grep -c 'Reihenfolge' "$GW") Welten · $(tail -1 "$GW")"
    fi
  fi
  # PRODUKTTYP-VEREINHEITLICHEN (02.10.2026, Betreiber «feinkategorie filter verbessern?»): die Facette «Produkttyp»
  # zeigte Gadget+Gadgets, Beauty Tools+Beauty-Tool+Beauty-Tools … Importer erzeugen die Dubletten neu → täglich auf den
  # Haupttyp legen (Sperre: kein Produkt fällt aus einer TYPE-Regel-Kollektion; Editor/POD nie).
  PT=/tmp/produkttyp_vereinheitlichen.log
  if [ -f "$REPO/automation/produkttyp_vereinheitlichen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$PT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$PT" || still_gestorben "$PT"; then
      touch "$PT"
      ( cd "$REPO" && SCHARF=1 timeout 1800 python3 automation/produkttyp_vereinheitlichen.py >> "$PT" 2>&1 )
      echo "$(date -u +%H:%M) produkttyp_vereinheitlichen: $(tail -1 "$PT")"
    fi
  fi
  # FARBMUSTER-FILTER (02.10.2026): genormtes Farbfeld shopify.color-pattern aus der Option «Farbe» (19 Grundfarben,
  # lux-farbe-*), damit der Storefront-Filter «Farbe» lesbar ist (Rohwerte: 35'545). Täglich für Neuimporte.
  FM=/tmp/farbmuster_filter.log
  if [ -f "$REPO/automation/farbmuster_filter.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$FM" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$FM" || still_gestorben "$FM"; then
      touch "$FM"
      ( cd "$REPO" && SCHARF=1 timeout 3000 python3 automation/farbmuster_filter.py >> "$FM" 2>&1 )
      echo "$(date -u +%H:%M) farbmuster_filter: $(tail -1 "$FM")"
    fi
  fi
  # GRÖSSENWERT-KAUDERWELSCH (02.10.2026): seit dem Filter «Grösse» stehen alle Grössenwerte offen in der Facette
  # («L Code-Need To Order Without Toolkit»). Liest den Export von farbmuster_filter (darum DANACH), bereinigt eindeutige
  # Muster, meldet den Rest.
  GK=/tmp/groessenwert_kauderwelsch.log
  if [ -f "$REPO/automation/groessenwert_kauderwelsch.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GK"; then
      touch "$GK"
      ( cd "$REPO" && SCHARF=1 timeout 900 python3 automation/groessenwert_kauderwelsch.py >> "$GK" 2>&1 )
      echo "$(date -u +%H:%M) $(tail -1 "$GK")"
      # 04.10.2026: eine Schreibweise je Grösse im Filter («140cm»→«140 cm», «US 10»→«US10», «S to M»→«S/M», «F»→Einheitsgrösse)
      ( cd "$REPO" && SCHARF=1 timeout 1800 python3 automation/groessenwert_normieren.py >> "$GK" 2>&1 )
      echo "$(date -u +%H:%M) groessenwert_normieren: $(tail -1 "$GK")"
      # 17.12.2026: Grösse mit Punkt im Farbwert («Yellow-36. / 36», dropship/NEUIMPORT-QUALITAET-1712.md) — Importer-Regel lib/punktgroesse.mjs,
      # hier der Bestand: Farbe + Grösse richtig stellen (nur mit Grösse-Option, Kollision → melden), nur wenn der Selbsttest grün ist.
      if timeout 120 python3 "$REPO/automation/punktgroesse.py" --selbsttest > /tmp/punktgroesse_selbsttest.log 2>&1; then
        ( cd "$REPO" && SCHARF=1 timeout 1200 python3 automation/punktgroesse.py --plan >> "$GK" 2>&1 )
        echo "$(date -u +%H:%M) punktgroesse: $(tail -1 "$GK")"
      else
        echo "  ⛔ punktgroesse Selbsttest rot (/tmp/punktgroesse_selbsttest.log) — kein SCHARF-Lauf"
      fi
    fi
  fi
  # DROHNEN-FLUGWETTER (14.12.2026, Betreiber «ja» nach Kundenfrage Regen/Wind): neue Kamera-/Mini-Drohnen bekommen den Hinweis täglich
  # nachgezogen (idempotent über Marke <!--lx-drohne-wetter-->, Sicherung + Rücklesen im Skript).
  DW=/tmp/drohne_wetter.log
  if [ -f "$REPO/automation/drohne_wetterhinweis_0.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$DW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$DW"
      ( cd "$REPO" && SCHARF=1 timeout 900 python3 automation/drohne_wetterhinweis_0.py >> "$DW" 2>&1 )
      echo "$(date -u +%H:%M) drohne_wetter: $(tail -1 "$DW")"
    fi
  fi
  # GOOGLE-NACHFRAGE-LÜCKE (02.10.2026, Betreiber «weiter push überall»): 57 % der Google-Sitzungen (150 T) landeten auf
  # Seiten, die heute Entwürfe sind (Dry Bag 82, Rizinus-Set 55) — Google listet nur Kaufbares. Täglich: tote Google-
  # Landeseiten mit Nachfrage → generischer CJ-Suchauftrag VORNE in cj_search_queue.txt (Hausregeln, Marken, Saison).
  GN=/tmp/google_nachfrage_luecke.log
  if [ -f "$REPO/automation/google_nachfrage_luecke.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GN" || still_gestorben "$GN"; then
      touch "$GN"
      ( cd "$REPO" && timeout 900 python3 automation/google_nachfrage_luecke.py >> "$GN" 2>&1 )
      echo "$(date -u +%H:%M) google_nachfrage_luecke: $(tail -1 "$GN")"
    fi
  fi
  # TITEL-KAUDERWELSCH (01.10.2026, 12-Tage-Plan Tag 1, Grind wieder an): Neuimporte mit erfundenen Wörtern
  # («Inflierbares» statt «Aufblasbares») — Gemini + ChatGPT müssen dasselbe Wort finden, sonst nur Meldung. Alle 6 h.
  TK=/tmp/titel_kauderwelsch_wache.log
  if [ -f "$REPO/automation/titel_kauderwelsch_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 21600 ] || absturz_nachholen "$TK"; then
      touch "$TK"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_titel_kauderwelsch.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
          SCHARF=1 timeout 1800 python3 automation/titel_kauderwelsch_wache.py; \
          SCHARF=1 MAX=120 timeout 1500 python3 automation/titel_kauderwelsch_wache.py --uneinig" >> "$TK" 2>&1 9>&- & )
    # 09.10.2026: «uneinig» (ein Modell markiert, nur eines korrigiert) wird jetzt vom anderen Modell bestätigt — Rückstand
    # (354 seit 01.10.) läuft mit MAX 120 je 6-h-Lauf hinterher; Ledger-Status danach korrigiert / uneinig-2.
    fi
    tail -n 1 "$TK" 2>/dev/null | grep -q "korrigiert" && tail -n 1 "$TK" | grep -qv " 0 korrigiert, 0 gemeldet" \
      && echo "$(date -u +%H:%M) titel_kauderwelsch: $(tail -n 1 "$TK")"
  fi
  # GOOGLE-BILDTAUSCH AUSGEROLLT (01.10.2026, Betreiber «push shop mehr»): A/B ausgewertet — getauscht 10/13 von Google frei-
  # gegeben, Kontrolle 0/25 → alle «Inappropriate image» laufen (Gemini + ChatGPT einig, nur vorhandene Bilder, Ledger je Produkt).
  # Alle 2 h, solange offen; der Lauf endet mit FERTIG, wenn nichts mehr offen ist. Neustart-fest über das Ledger.
  GBT=/tmp/google_bild_tausch.log
  if [ -f "$REPO/automation/google_bild_tausch.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GBT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 7200 ] || absturz_nachholen "$GBT" || still_gestorben "$GBT"; then
      touch "$GBT"
      # 03.10.2026 12:30 WECHSELBETRIEB: Mit fester Reihenfolge und N=60 kam der Lauf nie über die erste Klasse hinaus
      # (~11 Produkte/h, Container-Neustart stündlich) — 265 «Restricted adult content» warteten unbegrenzt. Jetzt
      # beginnt jeder Lauf bei der nächsten Klasse (Zähler /tmp/gbt_klasse_idx) und nimmt je Klasse höchstens 8.
      GBT_IDX=$(( ($(cat /tmp/gbt_klasse_idx 2>/dev/null || echo 0) + 1) % 3 )); echo "$GBT_IDX" > /tmp/gbt_klasse_idx
      # 14.10.2026: «Inappropriate image» mit Ziel «[]» ist laut Google-Hilfe (Demand-Gen-Bildanforderungen, merchants/answer/
      # 13389785) eine Prüfung für Demand-Gen-/Discover-Werbung, die wir nicht schalten — kein Gratis-Eintrag-Blocker
      # (alle 270 tragen «[]», echte Blocker nennen [Free_listings,…]). Kein Hauptbild-Tausch mehr dafür, bis der Status je
      # Ziel im Merchant Center das widerlegt (Betreiber-Blick). Rücklese/Bilanz laufen weiter, Rückweg bleibt.
      case "$GBT_IDX" in
        0|2) GBT_REIHE="'Promotional overlay on image' 'Restricted adult content'" ;;
        *) GBT_REIHE="'Restricted adult content' 'Promotional overlay on image'" ;;
      esac
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_google_bild_tausch.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
          for K in $GBT_REIHE; do \
            KLASSE=\"\$K\" EIN_MODELL=1 SCHARF=1 N=8 timeout 1200 python3 automation/google_bild_tausch.py; done" >> "$GBT" 2>&1 9>&- & )
    fi
  fi
  # GOOGLE REIZWORT-TITEL (04.10.2026, 12-h-Fixlauf): «Sexy …», «Spicy Girl», «verführerisch» im Google-Kanal → sachlich
  # (51 Titel + 19 SEO-Titel; Kanarienvögel 10/10, Hot Wheels/«Sexysmart» bleiben). Täglich, damit Neuimporte nachziehen.
  # Ein zusätzlicher Bildtausch-Tageslauf (N=40) wurde bewusst NICHT eingebaut: der Engpass ist das Groq-Vision-Kontingent
  # (~200k Tokens/Tag je Organisation), nicht N — und dasselbe Modell vergleicht die Variantenbilder echter Bestellungen.
  GRT=/tmp/google_reiztitel.log
  if [ -f "$REPO/automation/google_reiztitel.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GRT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$GRT"
      ( cd "$REPO" && SCHARF=1 timeout 900 python3 automation/google_reiztitel.py >> "$GRT" 2>&1 )
      echo "$(date -u +%H:%M) google_reiztitel: $(tail -1 "$GRT" | cut -c1-90)"
    fi
  fi
  # 03.10.2026: drei Bildklassen statt einer (Adult/Überlagerung mit eigenem Prompt); EIN_MODELL=1 greift nur, wenn der
  # Zweitprüfer leer ist (Groq-Tageskontingent JE Modell) — gemessen 35/46 getauschte frei (76 %) gegen 4/19 unberührte.
  # GOOGLE «Image too small» (03.10.2026): zu kleine VARIANTEN-Bilder (< 250 px) per fileUpdate an Ort und Stelle auf 600 px.
  GVG=/tmp/google_variantenbild_gross.log
  if [ -f "$REPO/automation/google_variantenbild_gross.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GVG" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GVG"; then
      touch "$GVG"
      ( cd "$REPO" && SCHARF=1 timeout 1500 python3 automation/google_variantenbild_gross.py >> "$GVG" 2>&1 )
      echo "$(date -u +%H:%M) $(tail -1 "$GVG")"
    fi
  fi
  # GOOGLE «Bild zu klein für die bevorstehende Maßnahme» (25.11.2026, Merchant: 5'773 Angebote, ab 31.01.2027 unsichtbar):
  # ALLE Variantenbilder < 500 px per fileUpdate an Ort und Stelle auf 600 px (Media-ID und Farbzuordnung bleiben).
  # Gemessen 25.11.: 7'016 Bilder an 15'511 Varianten. Solange offen: alle 10 Min. weiter (8 parallel, gemessen 4 parallel ≈ 7 Bilder/Min.) (flock, Ledger); danach täglich
  # (Neuimporte). Liste = eigener Bulk, 20 h gültig.
  VB5=/tmp/variantenbild_500.log
  if [ -f "$REPO/automation/variantenbild_500.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VB5" 2>/dev/null || echo 0) ))
    GATE=600   # Log wird nur bei Start/Ende geschrieben; flock verhindert Doppelläufe
    tail -1 "$VB5" 2>/dev/null | grep -qE "noch offen ~0$|^offen: 0 " && GATE=86400
    if [ "$ALTER" -gt "$GATE" ]; then
      touch "$VB5"
      ( cd "$REPO" && SCHARF=1 CAP=3000 WORKERS=8 setsid bash -c "exec 9>/tmp/lock_variantenbild_500.lock; flock -n 9 || exit 0; exec python3 automation/variantenbild_500.py" >> "$VB5" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) variantenbild-500 gestartet"
    fi
  fi
  # 17.12.2026 (Merchant «image_too_small»: 65 lebende Angebote an 4 Importen vom selben Morgen, gesperrt bevor der Tageslauf oben kam):
  # stündlich nur die in den letzten 30 h angelegten aktiven Produkte (GraphQL, kein Bulk), dasselbe Schloss wie der Tageslauf.
  # Der Importer cj_category_fill.mjs stösst zusätzlich je Produkt einen Nachlauf an (lib/variantenbild_nachlauf.mjs).
  VBF=/tmp/variantenbild_500_frisch.log
  if [ -f "$REPO/automation/variantenbild_500.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VBF" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 3300 ]; then
      touch "$VBF"
      ( cd "$REPO" && SCHARF=1 CAP=400 WORKERS=4 setsid bash -c "exec 9>/tmp/lock_variantenbild_500.lock; flock -n 9 || exit 0; exec timeout 1800 python3 automation/variantenbild_500.py --frisch 30" >> "$VBF" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) variantenbild-500 frisch gestartet"
    fi
  fi
  # 17.12.2026: Merchant-Sperren je Klasse, lebende Varianten getrennt von toten (Ampel «MERCHANT-SPERREN»; Stand schreibt die Sitzung aus HYPD).
  MSK=/tmp/merchant_sperren_klassen.log
  if [ -f "$REPO/automation/merchant_sperren_klassen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$MSK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$MSK"
      ( cd "$REPO" && timeout 300 python3 automation/merchant_sperren_klassen.py >> "$MSK" 2>&1 )
      echo "$(date -u +%H:%M) $(tail -1 "$MSK" | cut -c1-140)"
    fi
  fi
  # 21.12.2026: «Promotional overlay on image» darf nicht als «variantenbild»-Vermerk liegen bleiben (8 Fälle 10.–21.12. ohne Abnehmer).
  # Liest nur lokale Ledger; ⚠️ «OVERLAY-STAU» → Sitzung: google_overlay_sichtung.py boegen. Ein Lauf alle 6 h.
  OSW=/tmp/overlay_stau_wache.log
  if [ -f "$REPO/automation/overlay_stau_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$OSW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 21600 ]; then
      touch "$OSW"
      ( cd "$REPO" && timeout 60 python3 automation/overlay_stau_wache.py >> "$OSW" 2>&1 )
      echo "$(date -u +%H:%M) $(tail -1 "$OSW" | cut -c1-160)"
    fi
  fi
  # MINDEST-STÜCKGEWINN (26.11.2026, Betreiber «2 ja»): Preis ≥ unitCost + CHF 8, nur erhöhen, ohne Streichpreise, POD aus.
  # Das Skript bricht vor dem Ende der Black Week (30.11. 22:59 UTC) selbst ab (Exit 3). Danach: alle 10 Min. weiter bis
  # FERTIG, dann täglich (Neuimporte; Kandidaten aus /tmp/kost28.jsonl der Kosten-Kette). Rückweg: --zurueck.
  MSG=/tmp/mindest_stueckgewinn.log
  if [ -f "$REPO/automation/mindest_stueckgewinn.py" ] && [ "$(date -u +%Y%m%d%H)" -ge 2026113023 ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$MSG" 2>/dev/null || echo 0) ))
    GATE=600
    tail -1 "$MSG" 2>/dev/null | grep -q "^FERTIG" && GATE=86400
    if [ "$ALTER" -gt "$GATE" ]; then
      touch "$MSG"
      ( cd "$REPO" && SCHARF=1 setsid bash -c "exec 9>/tmp/lock_mindest_stueckgewinn.lock; flock -n 9 || exit 0; exec python3 automation/mindest_stueckgewinn.py" >> "$MSG" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) mindest-stueckgewinn gestartet"
    fi
  fi
  # FAQ-PREISE (26.11.2026, Hausregel 05.10. «jede behobene Klasse = Regel + Wächter»): die «Häufige Fragen»-Blöcke der
  # ChatGPT-Antwortseiten nennen Preise (ab/bis/Median), Versandschwelle und keine Fristen. Wöchentlich gegen den Bestand;
  # liest nur. ⚠️ bei > 10 % Abweichung, < 10 aktiven Produkten, Frist im Block oder Gratisversand ≠ 50 nach Rabatt.
  FPW=/tmp/faq_preis_wache.log
  if [ -f "$REPO/automation/faq_preis_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$FPW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 604800 ]; then
      touch "$FPW"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_faq_preis_wache.lock; flock -n 9 || exit 0; exec timeout 600 python3 automation/faq_preis_wache.py" >> "$FPW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) faq-preis-wache gestartet"
    fi
    tail -1 "$FPW" 2>/dev/null | grep -q -E "⚠️|unklar" && echo "$(tail -1 "$FPW" | cut -c1-220)"
  fi
  # 🔎 ELEKTRONIK-SEO-WÄCHTER (05.12.2026, Hausregel 05.10. «jede behobene Klasse = Regel + Wächter»): die 47 Kollektionstexte «worauf es ankommt»
  # (automation/elektronik_seo_0512.py, Betreiber «seo inhalte schwach bei elektro geräte») täglich lesen: Abschnitt genau 1× da, Schutzblöcke
  # (FAQ/gd2/ls-verwandt) nicht verloren; dazu die noch dünnen Elektronik-/Geräte-Kollektionen als Kandidaten (dropship/ELEKTRONIK-SEO-0512.md).
  # Liest nur. ⚠️ nur bei fehlendem/doppeltem Abschnitt, verlorenem Schutzblock oder unklarem Lauf; sonst still.
  ESW=/tmp/elektronik_seo_wache.log
  if [ -f "$REPO/automation/elektronik_seo_0512.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$ESW" 2>/dev/null || echo 0) ))
    # 05.12. 08:30: der erste Lauf (06:51) hinterliess ein LEERES Log (Ausgabe gepuffert, Lauf vor dem Neustart gestorben oder von timeout beendet) — der Tag galt als
    # erledigt. Jetzt wie die anderen Tageswächter: START-Marke zuerst, FERTIG/PAUSE zuletzt, absturz_nachholen/still_gestorben im Tor, Warnung nur aus dem LETZTEN Lauf.
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$ESW" || still_gestorben "$ESW"; then
      touch "$ESW"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_elektronik_seo_wache.lock; flock -n 9 || exit 0; exec timeout 900 python3 -u automation/elektronik_seo_0512.py --wache" >> "$ESW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) elektronik-seo-wache gestartet"
    fi
    letzter_lauf "$ESW" | grep -E "⚠️|unklar" | tail -1 | cut -c1-220
  fi
  # FAQ-PREISE NACHZIEHEN (01.12.2026, «weiter verb. alles mögliche»): der Preislauf (mindest_stueckgewinn.py) hebt täglich Preise — die Preis-Sätze der
  # Blöcke «Häufige Fragen» (ChatGPT zitiert sie wörtlich; 25 Landeseiten) wurden falsch (edelstahl-titanarmbaender: «alle unter CHF 25» → nicht mehr wahr), der
  # Wächter meldet nur wöchentlich. Täglich den Standard-Satz an den Bestand angleichen: nur dieser eine Satz, Sperre, Rücklesen, Ledger
  # dropship/_faq_preise_nachgezogen.tsv. START-Marke zuerst, FERTIG/Error zuletzt (Aufseher-Konvention: absturz_nachholen/still_gestorben).
  FPN=/tmp/faq_preise_nachziehen.log
  if [ -f "$REPO/automation/faq_preise_nachziehen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$FPN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$FPN" || still_gestorben "$FPN"; then
      touch "$FPN"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_faq_preise_nachziehen.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) faq-preise-nachziehen\"; timeout 600 python3 automation/faq_preise_nachziehen.py --live; rc=\$?; if [ \$rc = 0 ]; then echo \"FERTIG faq-preise-nachziehen\"; else echo \"Error: faq_preise_nachziehen Exit \$rc\"; fi" >> "$FPN" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) faq-preise-nachziehen gestartet"
    fi
  fi
  # TOP-30-PRODUKTSEITEN (04.10.2026, 12-Tage-Plan Tag 5): meistbesuchte Landeseiten (30 T, Menschen) täglich auf
  # kaufbar/301, ≥ 5 Bilder (POD ≥ 2), Grössen-Option bei Kleidung (sonst keine Grössentabelle), 4 Empfehlungen.
  # Schreibt nichts im Shop; Mängel stehen im Log und in der Aufseher-Zeile.
  T30=/tmp/top_produktseiten.log
  if [ -f "$REPO/automation/top_produktseiten_check.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$T30" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$T30"; then
      touch "$T30"
      ( cd "$REPO" && timeout 900 python3 automation/top_produktseiten_check.py > "$T30" 2>&1 )
      echo "$(date -u +%H:%M) $(tail -1 "$T30") · Mängel: $(grep -vE ' ok( |$)|^TOP' "$T30" | awk '{print $NF}' | head -5 | tr '\n' ' ')"
    fi
  fi
  # SEO-VOLL-AUDIT (04.10.2026, Betreiber «semrush push · überprüf alle produkten und fix»): Semrush-Site-Audit-Klassen
  # lokal über alle aktiven Produkte (doppelte Titel/Metas, H1 im Text, zu lang, Alt-Text) und Reparatur NUR an
  # seo.title/seo.description/Alt-Text, Altwerte im Ledger. Semrush selbst crawlt nur 100 Seiten (10'000 Einheiten/Übersicht).
  SVA=/tmp/seo_voll_audit.log
  if [ -f "$REPO/automation/seo_voll_audit.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SVA" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$SVA"; then
      touch "$SVA"
      ( cd "$REPO" && timeout 1500 python3 automation/seo_voll_audit.py >> "$SVA" 2>&1 \
        && SCHARF=1 timeout 2400 python3 automation/seo_voll_fix.py >> "$SVA" 2>&1 )
      echo "$(date -u +%H:%M) SEO-Voll-Audit: $(grep '^SCHARF' "$SVA" | tail -1)"
      # 08.10.2026 KLIMAAUSSAGEN (Art. 3 Abs. 1 lit. x UWG): liest denselben frischen Export (kein zweiter Bulk), nimmt
      # «klimaneutral»/«spart CO2» aus Produkttexten (Regel automation/data/klima_regel.json, auch im Importer) und
      # meldet veröffentlichte Seiten/Blog/Kollektionen in dropship/KLIMAAUSSAGEN.md. GEMESSEN 08.10.: 11 Produkte + 2 Seiten.
      if [ -f "$REPO/automation/klimaaussagen_wache.py" ]; then
        ( cd "$REPO" && SCHARF=1 timeout 1200 python3 automation/klimaaussagen_wache.py >> "$SVA" 2>&1 )
        echo "$(date -u +%H:%M) $(grep -E '^(FERTIG|PAUSE): KLIMA|^PAUSE' "$SVA" | tail -1)"
      fi
    fi
  fi
  # 🚚 VERSPRECHEN OHNE BELEG (08.10.2026, Betreiber «verbessere alles und sauber»): «schnelle Lieferung» in 107 Google-
  # Beschreibungen bei 7–20 Werktagen, «Sofort Lieferbar» im Titel eines CJ-Neuimports, «Qualität geprüft», «meistverkauft».
  # Täglich (eigener Bulk-Export mit Texten und SEO-Feldern); Regel automation/data/versprechen_regel.json, auch im Importer.
  VSW=/tmp/versprechen_wache.log
  if [ -f "$REPO/automation/versprechen_wache.py" ]; then
    # 19.10.2026: Tor am ERGEBNIS (Marken der Kette, versprechen_wache schreibt zusätzlich /tmp/koll_versprechen_stand.json), nicht am Log-mtime.
    # Bisher: ALTER>86400 → touch VOR dem Lauf, 6 Vordergrund-Aufrufe (bis 40 min je). 18.10. starb der Lauf am Container-Neustart (Log-Ende
    # 21:35:26 nach «EDITOR-RÜCKGABE», kein KOLL-Stand) — das Log war «frisch», KOLL-VERSPRECHEN 103 h alt. Jetzt Hintergrund, Sperre, Wiederholung.
    if tageslauf_faellig versprechen_wache "$(tageslauf_ergebnis_h versprechen_kette)" 20 60 4; then
      tageslauf_start versprechen_wache "$VSW" 9600 -- bash automation/versprechen_kette.sh
      echo "$(date -u +%H:%M) VERSPRECHEN: Kette gestartet (Ergebnis $(tageslauf_ergebnis_h versprechen_kette) h alt) — Zeile folgt im Log $VSW"
    fi
  fi
  # FILTERGRENZE (04.10.2026): Shopify zeigt KEINE Filter, wenn eine Kollektion > 5'000 aktive Produkte hat (gemessen:
  # Schuhe 5'498 ohne, 4'293 mit; Schmuck & Uhren 4'932 mit). Meldet Menü-Kollektionen ab 4'800, damit Importe sie nicht still kippen.
  FGW=/tmp/filtergrenze_wache.log
  if [ -f "$REPO/automation/filtergrenze_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$FGW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$FGW"
      # 22.10.2026: Selbsttest davor; die Wache schreibt jetzt dropship/_filtergrenze_stand.json (Ampel «FILTERGRENZE», vorher nur dieses /tmp-Log,
      # das niemand las — drei Menü-Kollektionen standen 18 Tage unbemerkt wieder über der Grenze). Abhilfe: automation/filtergrenze_reparieren.py.
      ( cd "$REPO" && timeout 60 python3 automation/filtergrenze_wache.py --selbsttest >/dev/null 2>&1 && timeout 60 python3 automation/filtergrenze_reparieren.py --selbsttest >/dev/null 2>&1 ) \
        || echo "$(date -u +%H:%M) ⚠️ FILTERGRENZE-SELBSTTEST fehlgeschlagen (filtergrenze_wache.py / filtergrenze_reparieren.py --selbsttest)"
      ( cd "$REPO" && timeout 600 python3 automation/filtergrenze_wache.py >> "$FGW" 2>&1 )
      echo "$(date -u +%H:%M) $(tail -1 "$FGW")"
    fi
  fi
  # KATEGORIE-KI (04.10.2026, Verbesserungsrunde kategorie-typ): aktive Produkte ohne Kategorie, die KEINE Titelregel
  # trifft, bekommen sie per Zwei-Modell-Einigkeit (Titel + Beschreibung, nur die 93 bekannten Pfade; Eltern/Kind →
  # gröberer Pfad; Kontingent leer → sauberer Abbruch). Läuft NACH kategorie_wache (Regeln zuerst), einmal täglich.
  if [ -f "$REPO/automation/kategorie_ki.py" ]; then
    KK=/tmp/kategorie_ki.log
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KK" 2>/dev/null || echo 0) ))
    # 14.10.2026: Ein Kontingent-ABBRUCH hielt den Lauf 24 h an (13.10. 16:31 → frühestens 14.10. 16:31, 20 Neuimporte ohne
    # Kategorie). Nach ABBRUCH neuer Versuch nach 6 h (die Leer-Marken der Modelle gelten 6 h).
    if [ "$ALTER" -gt 86400 ] || { [ "$ALTER" -gt 21600 ] && tail -n 3 "$KK" 2>/dev/null | grep -q ABBRUCH; }; then
      ( cd "$REPO" && SCHARF=1 MAX=60 timeout 900 python3 automation/kategorie_ki.py >> "$KK" 2>&1 )
      echo "KATEGORIE-KI: $(grep -E '^FERTIG|ABBRUCH' "$KK" | tail -1)"
    fi
  fi
  # ---- Titel-Sonderzeichen + doppelte Stückzahl (04.10.2026, Neuimport-Qualität): täglich, Neuware 72 h + Voll-Export falls frisch
  TS=/tmp/titel_sonderzeichen.log
  if [ -f "$REPO/automation/titel_sonderzeichen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TS" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      EXP=""; [ -f /tmp/kost28.jsonl ] && [ $(( $(date +%s) - $(stat -c %Y /tmp/kost28.jsonl) )) -lt 259200 ] && EXP=/tmp/kost28.jsonl
      ( cd "$REPO" && SCHARF=1 EXPORT="$EXP" timeout 1800 python3 automation/titel_sonderzeichen.py >> "$TS" 2>&1 )
    fi
    [ -f "$TS" ] && echo "$(date -u +%H:%M) titel_sonderzeichen: $(tail -n 1 "$TS")"
  fi
  # KATEGORIEN REIN 2 (04.10.2026): Kinder & Baby, Haustier/Hunde/Katzen, Handy, Ladegeräte, Aroma, Büro → Tag kat-… (Bulk-Mutation)
  KR2L=/tmp/kategorie_rein_2.log
  if [ -f "$REPO/automation/kategorie_rein_2.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KR2L" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$KR2L"
      ( cd "$REPO" && SCHARF=1 timeout 3300 python3 automation/kategorie_rein_2.py >> "$KR2L" 2>&1 )
      echo "$(date -u +%H:%M) kategorie_rein_2: $(grep -c '^==' "$KR2L") Kategorien geprüft · $(grep -c 'Bulk tags' "$KR2L") Bulk-Läufe · $(grep -c '⛔' "$KR2L") gestoppt"
      # 08.10.2026: Typ «Büro & Home Office» nur für Büroware (CJ-Sammelkorb; Typ geht in den Google-Feed und den Typ-Filter)
      [ -f "$REPO/automation/buero_korb_typ.py" ] && ( cd "$REPO" && SCHARF=1 timeout 600 python3 automation/buero_korb_typ.py 2>&1 | tail -1 >> "$KR2L" )
    fi
  fi
# --- Dünne Produkttexte (< 40 Wörter) sachlich neu schreiben — täglich, NACH seo_voll_audit (05.10.2026) ---
DT=/tmp/produkttext_duenn.log
# ⏸ 05.10.2026 03:30: ANGEHALTEN — Prüfer fand in den ersten 44 Texten «Diamanten» bei Strass (UWG), Farben/Grössen ohne Optionen,
# «Leder» neben «Material: Kunststoff», «Grösse 12» aus einem Müll-Namen. Erst Tore reparieren + NACHPRUEFEN, dann Marke löschen.
if [ -f "$REPO/automation/produkttext_duenn.py" ] && [ -s /tmp/seo_voll_audit.json ] && [ ! -f "$REPO/dropship/_duenne_texte_angehalten" ]; then
  ALTER=$(( $(date +%s) - $(stat -c %Y "$DT" 2>/dev/null || echo 0) ))
  if [ "$ALTER" -gt 86400 ]; then
    ( cd "$REPO" && SCHARF=1 LIMIT=40 TEXT_MODELLE="openai/gpt-oss-120b,openai/gpt-oss-20b" timeout 3000 python3 automation/produkttext_duenn.py >> "$DT" 2>&1 )
    echo "DUENNE-TEXTE: $(grep -c '^✍️' "$DT" 2>/dev/null) geschrieben gesamt · $(grep '^BILANZ\|^⏸' "$DT" | tail -1 | cut -c1-140)"
  fi
fi
# RICARDO-FEED (05.10.2026, Betreiber «kannst du ricardo machen»): Fortura-Ware mit ≥ CHF 5 nach 12 % Provision, Bestand LIVE,
# täglich neu nach dropship/ricardo/ricardo_feed.csv (Autocommitter pusht; Ricardo holt die Datei per URL). Meldet nur Fehler.
if [ -f "$REPO/automation/ricardo_feed.py" ] && [ $(( $(date +%s) - $(stat -c %Y /tmp/ricardo_feed.stamp 2>/dev/null || echo 0) )) -gt 86400 ]; then
  touch /tmp/ricardo_feed.stamp
  ( cd "$REPO" && timeout 1800 python3 automation/ricardo_feed.py > /tmp/ricardo_feed.log 2>&1 ) || echo "$(date -u +%H:%M) $(tail -n 1 /tmp/ricardo_feed.log)"
fi
# POPUP-TOR (05.10.2026, Clarity-Befund Betreiber): Newsletter-Popup nie vor 20/30 s und nie neben dem Cookie-Banner.
# Liest die LIVE-Datei sections/footer-group.json alle 6 h; meldet nur, wenn das Tor fehlt (Theme-Editor/App kann überschreiben).
if [ -f "$REPO/automation/popup_tor_wache.py" ] && [ $(( $(date +%s) - $(stat -c %Y /tmp/popup_tor.stamp 2>/dev/null || echo 0) )) -gt 21600 ]; then
  touch /tmp/popup_tor.stamp
  ( cd "$REPO" && timeout 120 python3 automation/popup_tor_wache.py > /tmp/popup_tor.log 2>&1 ) || echo "$(date -u +%H:%M) $(tail -n 1 /tmp/popup_tor.log)"
fi
# ===== Folgerunde 05.10.2026 (wf_f1d1b5b0-276): Wächter aus 11 Bereichen =====
# --- Dünne Texte: Nachprüfung der Tore (05.10.2026, Nachbesserung: Stückzahl-/Set-Tor, Varianten-Tor auch < 40 Wörter) — liest alle Ledger-Handles live, schreibt nichts, CJ nur aus Cache
DTN=/tmp/produkttext_duenn_nachpruefen.log
# 19.10.2026 (Spähtrupp aufseher AUF-6): die Nachprüfung war durch dieselbe Marke gesperrt, die sie setzt — zwei Tor-Treffer standen 7 Tage live, die Schreib-Pipeline
# (40 Texte/Tag) stand still, und niemand konnte die Marke je auflösen. Jetzt läuft sie auch bei gesetzter Marke (täglich) und löscht die Marke, sobald es keinen
# SACHLICHEN Treffer mehr gibt. Eine reine Längenmeldung («nur 74 Wörter — schreibe mindestens 90») ist ein Stilmass des Schreibers, kein erfundener Fakt: zählt nicht.
if [ -f "$REPO/automation/produkttext_duenn.py" ] && { [ ! -f "$DTN" ] || [ $(( $(date +%s) - $(stat -c %Y "$DTN") )) -gt 82800 ]; }; then
    ( cd "$REPO" && NACHPRUEFEN=1 BILD_AUS=1 timeout 1500 python3 automation/produkttext_duenn.py > "$DTN" 2>&1 )
    Z=$(grep "^NACHPRUEFEN:" "$DTN" | tail -1)
    T=$(echo "$Z" | grep -o "[0-9]* mit Tor-Treffern" | grep -o "^[0-9]*")
    if [ -n "$T" ]; then
      L=$(grep -cE '^✗ [^ ]+ \[[A-Z]+\]: nur [0-9]+ Wörter[^|]*$' "$DTN"); T=$(( T - L ))
      [ "$T" -lt 0 ] && T=0
    fi
    if [ -n "$T" ] && [ "$T" -eq 0 ] && [ -f "$REPO/dropship/_duenne_texte_angehalten" ]; then
        rm -f "$REPO/dropship/_duenne_texte_angehalten"
        echo "TEXTE-TORE: ✅ keine sachlichen Tor-Treffer mehr — Schreib-Pipeline wieder frei ($Z)"
    elif [ -n "$T" ] && [ "$T" -gt 0 ]; then
        echo "TEXTE-TORE: ⚠️ $Z — Treffer in $DTN (✗-Zeilen); Wache bleibt an, Treffer von Hand neu schreiben"
        # 19.10.2026 (Prüfung koll F5): das SETZ-DATUM bleibt (erste 17 Zeichen der alten Marke) — sonst setzt jede tägliche Nachprüfung die Marke neu und die Ampel
        # («⚠️ ab 2 Tagen») feuert nie; die Ampel liest das Datum aus dem Inhalt, nicht aus der Dateizeit (git checkout setzt sie neu).
        SEIT=$(head -c 17 "$REPO/dropship/_duenne_texte_angehalten" 2>/dev/null | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z$' || date -u +%Y-%m-%dT%H:%MZ)
        echo "$SEIT — NACHPRUEFEN $T Tor-Treffer, siehe /tmp/produkttext_duenn_nachpruefen.log" > "$REPO/dropship/_duenne_texte_angehalten"
    else
        echo "TEXTE-TORE: ${Z:-unklar (kein NACHPRUEFEN-Ergebnis)}"
    fi
fi
  # ---- FR-Stand (05.10.2026, Plan Punkt 10; Nachbesserung: Emoji-Handles dekodiert, None = Lücke): Ampel-Zeile, nur lesen, 1×/Tag ----
  FRS=/tmp/fr_stand.log
  if [ -f "$REPO/automation/fr_stand.py" ]; then
    # 01.12.2026: ein Lauf, den ein Container-Neustart oder ein leerer Eimer abwuergt, liess eine LEERE Datei zurueck — dann kam «FR: unklar»
    # einen ganzen Tag lang. Leer/ohne «FR:»-Zeile + aelter als 30 Min → neu messen (Datei erst NACH dem Lauf schreiben, nie vorher leeren).
    FRALTER=$(( $(date +%s) - $(stat -c %Y "$FRS" 2>/dev/null || echo 0) ))
    if [ ! -f "$FRS" ] || [ "$FRALTER" -gt 86400 ] || { ! grep -q 'FR:' "$FRS" 2>/dev/null && [ "$FRALTER" -gt 1800 ]; }; then
      touch "$FRS"
      ( cd "$REPO" && timeout 900 python3 automation/fr_stand.py > "$FRS.neu" 2>&1 && grep -q 'FR:' "$FRS.neu" && mv "$FRS.neu" "$FRS" )
    fi
    tail -1 "$FRS" 2>/dev/null | grep -q 'FR:' && echo "$(tail -1 "$FRS")" || echo "FR: unklar (kein Ergebnis in $FRS)"
  fi
  # GOOGLE-BILDTAUSCH: SPERRE-PROBE + RÜCKLESE + QUOTE (05.10.2026, Prüfer «Ledger ≠ Live» / «Sperre aus /tmp = 0»):
  # textbild_fix lief als /tmp-Spiegelkopie, bildtausch_sperre.py löste REPO als «/» auf → Sperre leer, 83 Tausche zurückgedreht.
  # Täglich: (1) Sperre GENAU so messen, wie der Aufseher sie nutzt (Import aus /tmp) — 0 heisst Pfad-/Spiegel-Fehler, laut melden;
  # (2) Ledger-neu == live media[0]? sonst nachsetzen (nur ACTIVE + im Google-Kanal); (3) Trefferquote je Art aus dem jüngsten
  # google_feedback_wache-Stand. Alle drei Zeilen gehören in den Tick-Bericht.
  GBR=/tmp/google_bild_ruecklese.log
  if [ -f "$REPO/automation/google_bild_tausch.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GBR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$GBR"
      SP=$(cd /tmp && python3 -c 'import bildtausch_sperre as b; print(len(b.gesperrte_handles()))' 2>/dev/null || echo 0)
      case "$SP" in ''|*[!0-9]*) SP=0 ;; esac
      if [ "$SP" -gt 0 ]; then echo "$(date -u +%H:%M) BILDTAUSCH-SPERRE aus /tmp = $SP"; \
      else echo "$(date -u +%H:%M) ⚠️ BILDTAUSCH-SPERRE aus /tmp = 0 — textbild_fix/bild_klein_fix würden Tausche zurückdrehen (bildtausch_sperre.py nach /tmp spiegeln, REPO prüfen)"; fi
      ( cd "$REPO" && SCHARF=1 timeout 1200 python3 automation/google_bild_tausch.py --ruecklesen >> "$GBR" 2>&1 )
      echo "$(date -u +%H:%M) $(grep RUECKLESE "$GBR" | tail -1 | cut -c1-160)"
      ( cd "$REPO" && timeout 120 python3 automation/google_bildtausch_bilanz.py 2>&1 | tail -1 | cut -c1-400 )
    fi
  fi
  # GOOGLE-URTEILE (08.12.2026): Googles eigene Urteile «kein Ziel mehr» (Klassen Restricted adult content / Adult-oriented content / Illegal drugs mit leerer Zielliste «[]»
  # im jüngsten google_feedback_wache-Stand) werden als Sperr-Tag gesetzt (google-gesperrt-adult / -cbd). AUS DEM KANAL nimmt sie google_sperrtags_durchsetzen.py (EIN Ort
  # für das Entpublizieren, Reiniger-Takt 4 h) — dieses Werkzeug taggt nur. Takt: alle 6 h ODER sofort, wenn die Wache einen NEUEREN Stand geschrieben hat als das Log des letzten
  # Laufs — ein Urteil lebt nur im jüngsten Stand (verlässt ein Produkt den Kanal, ist es beim nächsten Scan weg), also soll jeder Stand gesehen sein, bevor ihn der nächste ersetzt
  # (Prüferbefund 08.12.: zwei Träger standen nur noch im Stand vom Vortag). Dazu merkt sich das Werkzeug jedes gesehene Urteil (dropship/_google_urteile_gesehen.tsv) bis es erledigt ist,
  # und prüft vor dem Taggen LIVE, ob Google das Urteil noch nennt (aufgehobene Urteile werden nicht getaggt). fail-closed (Exit 3, nichts im Shop geschrieben: Stand fehlt/unvollständig/
  # älter 36 h/widersprüchlich, Liste abgeschnitten, Handle ungültig, Ledger oder Gedächtnis kaputt, kein Token, Wache nicht ladbar). Ledger dropship/_google_urteil_tags.tsv, Rückweg
  # SCHARF=1 python3 automation/google_urteil_tags.py --zurueck, Doku dropship/GOOGLE-URTEILE-0812.md. Die Schlusszeile «GOOGLE-URTEILE: …» gehört in den Tick-Bericht; Exit ≠ 0, fehlende
  # Schlusszeile und unzugeordnete Klassen kommen als ⚠️-Zeile dazu (nie still). Ein fehlendes Skript meldet fehlt() einmal, ein fehlendes Token verweigert das Skript selbst — der Aufseher
  # läuft in beiden Fällen weiter.
  GUL=/tmp/google_urteil_tags.log
  GUSTAND="$REPO/dropship/_google_feedback_stand.json"
  if ! fehlt "$REPO/automation/google_urteil_tags.py"; then
    GUALTER=$(( $(date +%s) - $(stat -c %Y "$GUL" 2>/dev/null || echo 0) ))
    if [ "$GUALTER" -gt 21600 ] || [ "$GUSTAND" -nt "$GUL" ]; then
      touch "$GUL"   # VOR dem Lauf: kein Doppelstart, auch wenn der Lauf lange dauert oder der Container neu startet
      GUN=$(wc -l < "$GUL" 2>/dev/null || echo 0)
      ( cd "$REPO" && SCHARF=1 timeout 300 python3 automation/google_urteil_tags.py >> "$GUL" 2>&1 )
      GURC=$?
      GUA=$(tail -n +$((GUN + 1)) "$GUL" 2>/dev/null)
      GUZ=$(printf '%s\n' "$GUA" | grep -a '^GOOGLE-URTEILE: ' | tail -n 1)
      [ -n "$GUZ" ] && echo "$GUZ"
      if [ "$GURC" -ne 0 ] || [ -z "$GUZ" ]; then
        # Grund = die LETZTE Zeile mit ⛔/RÜCKLESEN/⚠️ (bei Exit 2 steht so das Handle da, nicht die «noch im Kanal»-Zeile davor), sonst die letzte nichtleere Zeile (Ende eines Tracebacks)
        GUG=$(printf '%s\n' "$GUA" | grep -a -v '^GOOGLE-URTEILE: ' | grep -a -E '⛔|RÜCKLESEN|⚠️' | tail -n 1 | sed -e 's/^[[:space:]]*//' -e 's/^⚠️ *//' | cut -c1-240)
        [ -n "$GUG" ] || GUG=$(printf '%s\n' "$GUA" | grep -a -v '^GOOGLE-URTEILE: ' | grep -a -v '^[[:space:]]*$' | tail -n 1 | cut -c1-240)
        [ "$GURC" -eq 124 ] && GUG="Zeitüberschreitung nach 300 s"
        GUW="Lauf endete mit Exit $GURC"; [ -z "$GUZ" ] && GUW="$GUW ohne Schlusszeile"
        echo "⚠️ GOOGLE-URTEILE: $GUW${GUG:+ — $GUG} (Log $GUL)"
      elif ! printf '%s' "$GUZ" | grep -q ' · 0 unzugeordnet · '; then
        echo "⚠️ GOOGLE-URTEILE: Klassen im Stand, die weder die Tabelle noch «bekannt harmlos» kennen — nichts getaggt, Entscheid nötig (Namen im Log $GUL)"
      fi
    fi
  fi
  # ── Personalisierungsware ohne Eingabefeld (E2, Betreiber 07.12.2026 «entscheide alles selber», Option A) + die drei gesperrten «Selbst gestalten»-Produkte (E4) — Wächter für NEUWARE.
  #    BEFUND 08.12.: der DIY-Filter der Importer fängt «Personalisierte …» / «… mit Gravur» mit CJ-Typ ORDINARY nicht; nach dem Voll-Lauf (206 + 3 Produkte, 07.12. 23:27) kamen binnen Stunden
  #    wieder drei neue (Quarz-Uhr mit Gravur, Silberring mit Herz-Gravur …). Der Nachlauf liest alle aktiven Produkte (≈ 200 s) und nimmt NEUE Treffer als DRAFT mit Tag
  #    personalisierung-ohne-upload-0312 (nie löschen, Deckel 40 je Lauf, Editor/POD-Schutz, Sicherung dropship/e2-personalisierung-0712/sicherung/, Rücklesen per nodes(ids:)); Rückweg
  #    SCHARF=1 python3 automation/personalisierung_alle_0712.py --zurueck. Takt 20 h (Log-Alter), touch VOR dem Lauf. Dazu ein reiner Lese-Lauf von gesperrt_entwurf_0712.py --pruefen
  #    (Exit 1: eines der drei gesperrten Selbst-gestalten-Produkte ist wieder aktiv oder ohne Weiterleitung). Fehler und fehlende Schlusszeile kommen als ⚠️-Zeile, nie still.
  PEL=/tmp/personalisierung_nachlauf.log
  if ! fehlt "$REPO/automation/personalisierung_alle_0712.py"; then
    PEALTER=$(( $(date +%s) - $(stat -c %Y "$PEL" 2>/dev/null || echo 0) ))
    if [ "$PEALTER" -gt 72000 ]; then
      touch "$PEL"   # VOR dem Lauf: kein Doppelstart, auch wenn der Lauf lange dauert oder der Container neu startet
      PEN=$(wc -l < "$PEL" 2>/dev/null || echo 0)
      ( cd "$REPO" && SCHARF=1 timeout 900 python3 automation/personalisierung_alle_0712.py --nachlauf >> "$PEL" 2>&1 )
      PERC=$?
      PEA=$(tail -n +$((PEN + 1)) "$PEL" 2>/dev/null)
      if [ "$PERC" -eq 0 ]; then
        PEK=$(printf '%s\n' "$PEA" | grep -a -E '^(PERSONALISIERUNG-ALLE: Nachlauf|Nachlauf: )' | tail -n 1 | cut -c1-200)
        echo "PERSONALISIERUNG-NACHLAUF ✓: ${PEK:-Lauf ohne Schlusszeile, Exit 0}"
      else
        PEG=$(printf '%s\n' "$PEA" | grep -a -E '⛔|⚠️|RÜCKLESEN' | tail -n 1 | cut -c1-240)
        [ -n "$PEG" ] || PEG=$(printf '%s\n' "$PEA" | grep -a -v '^[[:space:]]*$' | tail -n 1 | cut -c1-240)
        [ "$PERC" -eq 124 ] && PEG="Zeitüberschreitung nach 900 s"
        echo "⚠️ PERSONALISIERUNG-NACHLAUF: Exit $PERC — $PEG (Log $PEL)"
      fi
      if ! fehlt "$REPO/automation/gesperrt_entwurf_0712.py"; then
        GEO=$( cd "$REPO" && timeout 120 python3 automation/gesperrt_entwurf_0712.py --pruefen 2>&1 )
        GERC=$?
        GEZ=$(printf '%s\n' "$GEO" | grep -a '^GESPERRT-ENTWURF: ' | tail -n 1)
        if [ "$GERC" -ne 0 ] || [ -z "$GEZ" ]; then
          echo "⚠️ GESPERRT-ENTWURF: Exit $GERC${GEZ:+ — $GEZ}"
        else
          echo "$GEZ"
        fi
      fi
    fi
  fi
  # ── Jury-Kontingent (05.10.2026, neu, z. B. direkt nach der REEL-KADENZ-Zeile): sagt in jedem Tick, ob alle Bild-Jurys leer sind
  #    (Gemini 402, OpenAI leer, Groq-Bildmodell qwen/qwen3.8-27b auf jedem Schlüssel gemerkt) und ob der Rückfall auf frühere ok-Urteile trägt.
  #    Kein Aufruf eines Modells, nur Marken + Jury-Cache; Prüferbefund Plan 23: «kein Urteil» blockierte IG/FB-Reels 16 Ticks lang unsichtbar.
  if [ -f "$REPO/automation/gemini_jury.py" ] && [ $(( $(date +%s) - $(stat -c %Y /tmp/jury_kontingent.stamp 2>/dev/null || echo 0) )) -gt 3600 ] && touch /tmp/jury_kontingent.stamp && ( cd "$REPO" && timeout 60 python3 automation/gemini_jury.py x --kontingent >/dev/null 2>&1 ); then
    JR=0; for u in $(cd "$REPO" && python3 -c "import csv;[print(r['video_url']) for r in csv.DictReader(open('automation/reels_seed.csv',encoding='utf-8')) if r['status']=='ready' and 'instagram' in r['platforms']]" 2>/dev/null); do
      ( cd "$REPO" && timeout 30 python3 automation/gemini_jury.py "$u" --rueckfall-pruefen >/dev/null 2>&1 ) && JR=$((JR+1)); done
    echo "⚠️ JURY-KONTINGENT: alle Bildmodelle leer (Marken /tmp/groq_leer_1..3 $(stat -c %y /tmp/groq_leer_1 2>/dev/null | cut -c12-16) UTC) · Rückfall trägt $JR ready-Reel(s) · Story/Bild warten · $(wc -l < "$REPO/dropship/_jury_rueckfall.tsv" 2>/dev/null || echo 0) Rückfall-Posts gesamt"
  fi
  # ── GROQ-VORRANG-RESERVE (05.10.2026, Verbesserungsrunde): Bildmodell auf Schlüssel 3 nur für Posts (gemini_jury.py) und
  #    Bestellungen (cj_variante_bild.py) — Massenläufe hatten es um 04:20/10:33 aufgebraucht, die Jury lehnte jeden Post ab.
  #    Stündlich: Selbsttest der Regel (6 Kanarienvögel, ohne Modellaufruf); meldet nur bei Fehler.
  if [ -f "$REPO/automation/zweitmodell.py" ]; then
    ( cd "$REPO" && timeout 30 python3 automation/zweitmodell.py --reserve-test >/tmp/groq_reserve_test.log 2>&1 ) \
      || echo "⚠️ GROQ-RESERVE: $(tail -n 1 /tmp/groq_reserve_test.log) — Massenläufe könnten das Post-Kontingent wieder aufbrauchen"
  fi
  # ── GROQ-VORSORGE (03.12.2026, Verbesserungsrunde): Groq stellt den Gratis-Tarif ab 14.12. auf 100 Anfragen/Tag und Modell um. Stündlich: Selbsttest der
  #    Tageslimit-/Reserve-Regeln in groq_text.mjs (RPD/TPD, Organisationen, Bulk-Reserve, Wächter in den Importern) und der Ampelzeile GROQ-KONTINGENT
  #    (Attrappen, kein Modellaufruf, ~30 s: Limit-/Zusatz-/Gemini-gratis-/Reserve-Test + Ampel; seit 06.12.2026 auch Kimi-Deckel, Schlüssel/Konten-Karte, Zahlenwache, Statuswerkzeug, Kimi-/Queue-Ampel, FR-Übersetzer, Karten-Sperre, KI-Zählung, Tresor-Quoting); meldet nur bei Fehler. Die Zeile «GROQ-KONTINGENT» selbst kommt aus betreiber_ampel.py.
  #    Doku: dropship/GROQ-VORSORGE-2026-12-03.md. Alle Tests lenken die Merker-/Eimer-Dateien um — die echten /tmp-Dateien bleiben unberührt.
  if [ -f "$REPO/automation/groq_text_limit_test.mjs" ] && [ $(( $(date +%s) - $(stat -c %Y /tmp/groq_limit_test.stamp 2>/dev/null || echo 0) )) -gt 3300 ] && touch /tmp/groq_limit_test.stamp; then
    # 06.12.2026 (Gegenlesung FR-SELBSTTEST-RESERVE-UMGEBUNG): ALLE Glieder laufen (ein rotes Glied versteckte die dahinter bisher), die roten werden beim Namen genannt; der FR-Selbsttest läuft zusätzlich mit gesetztem Reserve-Platz
    # (ein vom Betreiber gesetztes GROQ_RESERVE_SCHLUESSEL darf ihn nicht kippen — Regressionswächter), das Statuswerkzeug einmal über die EINZELNEN Belegungen seines Selbsttests (inkl. Symlink-Aufruf).
    rm -f /tmp/groq_limit_test.rot; : > /tmp/groq_limit_test.log
    ( cd "$REPO" && rot=""
      while IFS= read -r glied; do
        [ -n "$glied" ] || continue
        echo "### $glied" >> /tmp/groq_limit_test.log
        if ! bash -c "$glied" >> /tmp/groq_limit_test.log 2>&1; then rot="${rot:+$rot, }$(echo "$glied" | grep -o 'automation/[A-Za-z0-9_./-]*' | head -1)"; fi
      done <<'GLIEDER'
timeout 180 /opt/node22/bin/node automation/groq_text_limit_test.mjs
timeout 120 /opt/node22/bin/node automation/groq_text_zusatz_test.mjs
timeout 120 /opt/node22/bin/node automation/groq_text_gemini_test.mjs
timeout 120 /opt/node22/bin/node automation/groq_text_reserve_test.mjs
timeout 60 python3 automation/test_groq_kontingent_ampel.py
timeout 120 /opt/node22/bin/node automation/groq_text_kimi_test.mjs
timeout 120 /opt/node22/bin/node automation/groq_text_schluessel_test.mjs
timeout 60 /opt/node22/bin/node automation/zahlen_wache_test.mjs
timeout 90 /opt/node22/bin/node automation/groq_schluessel_status.mjs --selbsttest
timeout 60 python3 automation/kimi_text_ampel.py --selbsttest
timeout 60 python3 automation/text_ki_ausweich.py --test
timeout 120 python3 automation/test_text_ki_ausweich_aufrufer.py
timeout 60 python3 automation/queue_auffuellen.py --selbsttest
timeout 60 python3 automation/fr_uebersetzen.py --selbsttest
GROQ_RESERVE_SCHLUESSEL=7 GROQ_MODELL_BILD=x timeout 60 python3 automation/fr_uebersetzen.py --selbsttest
timeout 90 /opt/node22/bin/node automation/groq_org_karte_test.mjs
timeout 60 bash automation/lib/ki_da_test.sh
timeout 30 python3 automation/tresor.py selbsttest
GLIEDER
      [ -z "$rot" ] || { echo "$rot" > /tmp/groq_limit_test.rot; exit 1; } ) \
      || echo "⚠️ GROQ-VORSORGE: Selbsttest rot ($(cut -c1-150 /tmp/groq_limit_test.rot 2>/dev/null || tail -n 1 /tmp/groq_limit_test.log | cut -c1-120)) — Tageslimit-Erkennung/Ausfall-Merker/Reserve/Kimi-Deckel/Zahlenwache/Konten-Karte (Sperre, Gültigkeit)/KI-Zählung/Tresor-Quoting der Textkette prüfen (/tmp/groq_limit_test.log)"
  fi
# SUCHE-WACHE (05.10.2026, Bereich Suche, FIX-12H Punkt 11): misst täglich, ob die Shop-Vorschlagsliste die 26 volumenstärksten
# Semrush-Begriffe trifft und ob oben Fremdware steht («schuhe» → Schulrucksäcke). Nur lesend (Storefront, kein Token), Ledger
# dropship/_suche_wache.tsv, Bericht dropship/SUCHE-2026-10-05.md. suchwort_tags.py läuft weiter in der Werkzeug-Schleife oben.
SW=/tmp/suche_wache.log
if [ -f "$REPO/automation/suche_wache.py" ]; then
  ALTER=$(( $(date +%s) - $(stat -c %Y "$SW" 2>/dev/null || echo 0) ))
  if [ "$ALTER" -gt 86400 ]; then
    ( cd "$REPO" && echo "$(date -u +%FT%TZ) START suche_wache (Aufseher)" >> "$SW" && timeout 600 python3 automation/suche_wache.py >> "$SW" 2>&1 )
    echo "$(date -u +%H:%M) suche_wache gelaufen: $(grep -E '^SUCHE' "$SW" | tail -1)"
  fi
  grep -E '^SUCHE' "$SW" 2>/dev/null | tail -1
fi
  # 05.10.2026 (titel-neuimport, Nachbesserung Prüfer): SEO-Titel-Grenze — Shopify kappt seo.title still bei 70 Zeichen; die Importer
  # bauen ihn jetzt über seo_titel.mjs, der Bestand wird täglich repariert (nur Klassen gekappt/Doppelmenge, Rücklesen = Gleichheit,
  # Ledger dropship/_seo_titel_grenze.tsv) und danach ziehen Bild-Alts korrigierter Titel nach (alt_nach_titel.py, Ledger _alt_nach_titel.tsv).
  # Ampel «SEO-TITEL: …» bei jedem Lauf (leer = Titel ist KEIN Fehler, Theme zeigt «Titel – LuxeStyle»).
  if [ ! -f /tmp/seo_titel_grenze_$(date -u +%F) ] && [ -f "$REPO/automation/seo_titel_grenze.py" ]; then
    touch "/tmp/seo_titel_grenze_$(date -u +%F)"
    ( cd "$REPO" && setsid bash -c \
        "exec 9>/tmp/lock_seo_titel_grenze.lock; flock -n 9 || exit 0; SCHARF=1 TAGE=14 timeout 600 python3 automation/seo_titel_grenze.py | tail -2; SCHARF=1 timeout 900 python3 automation/alt_nach_titel.py | tail -1" \
        >> /tmp/seo_titel_grenze.log 2>&1 9>&- & )
    echo "$(date -u +%H:%M) start seo_titel_grenze + alt_nach_titel (täglich)"
  fi
  if [ -f "$REPO/automation/seo_titel_grenze.py" ]; then
    ( cd "$REPO" && NUR=messen TAGE=14 timeout 120 python3 automation/seo_titel_grenze.py 2>/dev/null || echo "SEO-TITEL: unklar (Messung ohne Antwort)" )
  fi
  # 📰 BLOG-LINKZIELE + BLOG-PREISE (05.10.2026, Fix-12h Punkt 18; Nachbesserung 07:30: beide Wachen lesen jetzt auch ABSOLUTE
  # luxestyle.ch-Links — 49 Stueck in den Artikeln, einer war echt tot und wurde uebersehen). blog_linkziele_wache.py misst AM URSPRUNG
  # (Admin-API, nicht der Bot-Cache unserer IP; Filterrouten /collections/<k>/<tag> gelten als lebendig, Redirects als «umgeleitet») und schreibt
  # NICHTS — Ampel «RATGEBER-LINKS: N tot · M umgeleitet (A Artikel, L Links)» (bis 19.10. «BLOG-LINKS: N tote Ziele»), Details /tmp/blog_linkziele.json;
  # Reparatur seit 19.10. = automation/ratgeber_links_reparieren.py (Liste alt→neu, trocken/--scharf/--zurueck); davor Hand-Zuordnung
  # (dropship/BLOG-BEWERTUNGEN-2026-10-05.md; seit 09.10. Werkzeug automation/blog_link_ersetzen.py — den Ersatz vorher auf
  # Fakten UND fehlende CJ-Auswahl prüfen, siehe Kopf des Skripts), nie Entwürfe republizieren.
  # blog_preise_aktualisieren.py SCHREIBT (articleUpdate ersetzt den ganzen Body → nie parallel zu anderen Blog-Schreibern,
  # darum shopify_schranke + eigener flock): Live-Preis in Anker/Karte, «(Stand …)» auf heute, Ledger
  # dropship/_blog_preise_ledger.tsv + Vorher-Bodies dropship/_blog_preise_vorher/. Beide ~20–60 s, einmal am Tag.
  BLW=/tmp/blog_linkziele_wache.log; BPA=/tmp/blog_preise_aktualisieren.log
  if [ -f "$REPO/automation/blog_linkziele_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BLW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BLW"; then
      touch "$BLW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_blog_linkziele.lock; flock -n 9 || exit 0; exec >> \"$BLW\" 2>&1; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
           lauf_mit_logstempel \"$BLW\" 2400 bash automation/shopify_schranke.sh python3 automation/blog_linkziele_wache.py" 9>&- & )
    fi
    if [ -s "$BLW" ] && tail -n 3 "$BLW" | grep -q "Traceback\\|RATGEBER-LINKS: unklar\\|BLOG-LINKS: unklar"; then
      echo "$(date -u +%H:%M) ⚠️ Ratgeber-Links: letzter Lauf unklar ($BLW)"
    elif [ -s "$BLW" ]; then
      # 19.10.2026: Ampel «RATGEBER-LINKS: N tot · M umgeleitet (A Artikel, L Links)» — tot UND umgeleitet (301) zaehlen; vorher galt ein Redirect
      # als lebendig und blieb unsichtbar (22 Altlinks, gemessen 19.10.). Ein «0 tot · 0 umgeleitet» gilt nur MIT Kanarienvogel (RATGEBER-DETAIL).
      Z=$(grep '^RATGEBER-LINKS:' "$BLW" | tail -n 1); D=$(grep '^RATGEBER-DETAIL:' "$BLW" | tail -n 1)
      if [ -z "$Z" ]; then
        echo "$(date -u +%H:%M) RATGEBER-LINKS: noch nicht im neuen Format gemessen (Lauf faellig)"
      else
        echo "$(date -u +%H:%M) $Z"
        echo "$Z" | grep -q '^RATGEBER-LINKS: 0 tot · 0 umgeleitet' \
          || echo "$(date -u +%H:%M) ⚠️ Ratgeber verlinkt tote/umgeleitete Ziele — Liste: python3 automation/ratgeber_links_reparieren.py --vorschlag, dann trocken/--scharf (dropship/RATGEBER-LINKS-2026-10-19.md)"
        echo "$D" | grep -q 'Kanarienvogel ok' || echo "$(date -u +%H:%M) ⚠️ Ratgeber-Links: Kanarienvogel nicht ok — die Zahl oben ist ungeprueft ($D)"
      fi
    fi
  fi
  if [ -f "$REPO/automation/blog_preise_aktualisieren.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BPA" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BPA"; then
      touch "$BPA"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_blog_preise.lock; flock -n 9 || exit 0; exec >> \"$BPA\" 2>&1; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
           SCHARF=1 LIMIT=40 lauf_mit_logstempel \"$BPA\" 2400 bash automation/shopify_schranke.sh python3 automation/blog_preise_aktualisieren.py" 9>&- & )
    fi
    if [ -s "$BPA" ] && tail -n 3 "$BPA" | grep -q "Traceback\\|BLOG-PREISE: unklar"; then
      echo "$(date -u +%H:%M) ⚠️ Blog-Preise: letzter Lauf unklar ($BPA)"
    elif [ -s "$BPA" ]; then
      echo "$(date -u +%H:%M) $(grep '^BLOG-PREISE:' "$BPA" | tail -n 1)"
    fi
  fi
  # 08.12.2026 TOTE EINTRÄGE IM BLOCK «Passend dazu im Shop» (automation/ratgeber_toter_eintrag_0812.py): der SEO-Autopilot frischt `<!-- lx-produkte -->` nur alle 30 Tage auf; ein gedrafteter Artikel
  # liess den Link bis dahin ins Leere laufen (GEMESSEN 08.12.: 6 tote Produkte in 5 Artikeln, die Ampel «RATGEBER-LINKS» sah 2 davon erst am nächsten Abend). Täglich: jedes Produkt in den Blöcken am
  # Ursprung prüfen, tote Einträge streichen (kein lebender Eintrag übrig → ganzer Block weg, wie der Autopilot selbst). Beweis (alter Text minus genau die Einträge), Sicherung, Rücklesen, Blog-Lock
  # /tmp/lock_blog_preise.lock (das Werkzeug nimmt ihn selbst; Exit 75 = Lock 5 min belegt → Tor wieder offen). Fliesstext-Links fasst es NIE an. Rückweg: --zurueck.
  RTE=/tmp/ratgeber_toter_eintrag.log
  if [ -f "$REPO/automation/ratgeber_toter_eintrag_0812.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$RTE" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$RTE"; then
      touch "$RTE"
      ( cd "$REPO" && setsid bash -c \
          "exec >> \"$RTE\" 2>&1; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
           SCHARF=1 lauf_mit_logstempel \"$RTE\" 1800 bash automation/shopify_schranke.sh python3 automation/ratgeber_toter_eintrag_0812.py" 9>&- & )
    fi
    if [ -s "$RTE" ] && tail -n 3 "$RTE" | grep -q "Traceback\\|RATGEBER-TOTER-EINTRAG: unklar"; then
      echo "$(date -u +%H:%M) ⚠️ Ratgeber tote Block-Einträge: letzter Lauf unklar ($RTE)"
    elif [ -s "$RTE" ]; then
      Z=$(grep '^RATGEBER-TOTER-EINTRAG:' "$RTE" | tail -n 1)
      if [ -n "$Z" ] && ! echo "$Z" | grep -q '^RATGEBER-TOTER-EINTRAG: nichts zu tun$'; then echo "$(date -u +%H:%M) $Z"; fi
      echo "$Z" | grep -q 'Handarbeit' && echo "$(date -u +%H:%M) ⚠️ Ratgeber-Block: Artikel brauchen Handarbeit (python3 automation/ratgeber_toter_eintrag_0812.py zeigt sie)"
    fi
  fi
# INTERNE-LINKS (05.10.2026, Semrush-Umsetzung 2): ls-verwandt-Blöcke in 149 Kollektionstexten — Ziele müssen kaufbar bleiben.
# Wöchentlich (Montag, einmal über Stempel): prüfen, dann idempotent ergänzen (nur fehlende Blöcke neuer Kollektionen). Rückweg: --zurueck.
ILW=/tmp/interne_links_$(date -u +%G-%V).stamp
if [ -f "$REPO/automation/interne_links.py" ] && [ "$(date -u +%u)" = "1" ] && [ ! -f "$ILW" ]; then
  touch "$ILW"
  ( cd "$REPO" && timeout 900 python3 automation/interne_links.py --pruefen 2>&1 | tail -1 | tee -a /tmp/interne_links.log )
  ( cd "$REPO" && SCHARF=1 timeout 1800 python3 automation/interne_links.py --scharf >> /tmp/interne_links.log 2>&1; grep "^geschrieben" /tmp/interne_links.log | tail -1 )
fi
# KATEGORIEN-VERZEICHNIS + WAISEN-KOLLEKTIONEN (13.10.2026, SEO-Sofort ON-M5). GEMESSEN 13.10.: kategorien_verzeichnis.py rief
# kein Runner — /pages/alle-kategorien hatte 388 Links, gps-tracker/futterautomaten/trinkbrunnen-katzen fehlten, futterautomaten
# und gps-tracker hatten 0 eingehende Links. Täglich ab 05 UTC (Tagesstempel, flock, timeout 600/900): erst das Verzeichnis
# (Rückgang-Sperre > 5 Links → schreibt nicht, «VERZEICHNIS: ⚠️ Rückgang n»), dann interne_links.py --waisen
# (veröffentlicht + ≥ 3 aktive, ohne Link aus Menü/Footer/Startseite/Kollektionstext/Ratgeber/Seite). Gemeldet wird das
# Ergebnis des LETZTEN Laufs, nur bei Befund (⚠️) oder Lesefehler. Im selben Lauf: KOLLEKTIONSTEXT-PRODUKTLINKS (tote
# Produktlinks im ganzen Text veröffentlichter Kollektionen — seit 13.10. verlinkt weihnachten-2026 die Weihnachtskugeln). Stand: dropship/_kategorien_verzeichnis_stand.json,
# dropship/_waisen_kollektionen.json. Rückweg Seite: python3 automation/kategorien_verzeichnis.py --zurueck
# 02.12.2026: timeout 600/900 → 1800/1800 und Exit-Code gemeldet. GEMESSEN: unter Eimer-Konkurrenz (Preislauf/Importer) brauchte das
# Verzeichnis >600 s und wurde von `timeout` still beendet (Log: «Kategorien · Doppelgänger» und danach NICHTS, am Ende trotzdem FERTIG);
# die Seite stand seit 21.11. auf 412 statt 1'5xx Links, die Waisen-Ampel zählte 551. Das Waisen-Skript lief 823 von 900 s.
# 02.12.2026 (Task «Vormittags-Drosselung»): GEMESSEN 08:00 UTC — Eimer 150–210 von 2'000 bei 17 gleichzeitigen Shopify-Prozessen (Preislauf Boden 250, 12 Tages-Wächter ohne Etikette);
# der Verzeichnis-Lauf (nur ~1'600 Punkte insgesamt, 20 je Anfrage) wartete mit Boden 600 nach JEDER Antwort bis zu 20 s (78 Anfragen ≈ 26 min). Als leichter, begrenzter Leser darf er mit
# EIMER_BODEN=100 / EIMER_ZIEL=300 laufen (wartet nur noch, wenn der Eimer fast leer ist). Der Waisen-Schritt nutzt die Etikette nicht (14 min = eigene Arbeit).
KVL=/tmp/kategorien_verzeichnis.log
if [ -f "$REPO/automation/kategorien_verzeichnis.py" ] && [ "$(date -u +%H)" -ge 5 ]; then
  if [ ! -f /tmp/kategorien_verzeichnis_$(date -u +%F).stamp ] || absturz_nachholen "$KVL" || still_gestorben "$KVL"; then
    if ! ( cd "$REPO" && timeout 120 python3 automation/kategorien_verzeichnis.py --selbsttest >/dev/null 2>&1 ); then
      # 02.12.2026: die Auslass-/Eindeutigkeitsregeln (ist_intern, eindeutig) entscheiden, was auf einer öffentlichen Seite steht UND was
      # die Waisen-Ampel zählt — rote Regeln veröffentlichen nichts (Stempel bleibt aus, nächster Versuch in 1 h).
      echo "$(date -u +%H:%M) ⚠️ VERZEICHNIS-SELBSTTEST fehlgeschlagen (automation/kategorien_verzeichnis.py --selbsttest) — Tageslauf ausgesetzt"
    else
    touch /tmp/kategorien_verzeichnis_$(date -u +%F).stamp
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_kategorien_verzeichnis.lock; flock -n 9 || exit 0; exec >> \"$KVL\" 2>&1; \
        echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
        AUFSEHER=1 EIMER_BODEN=100 EIMER_ZIEL=300 timeout 1800 python3 automation/kategorien_verzeichnis.py; KVRC=\$?; \
        [ \$KVRC -eq 0 ] || echo \"VERZEICHNIS: ⚠️ Abbruch rc=\$KVRC (124 = Zeitlimit 1800 s) — Seite NICHT aktualisiert\"; \
        timeout 1800 python3 automation/interne_links.py --waisen; IWRC=\$?; \
        case \$IWRC in 0|2) : ;; *) echo \"WAISEN-KOLLEKTIONEN: unklar (Abbruch rc=\$IWRC, 124 = Zeitlimit 1800 s)\" ;; esac; \
        echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi
  if [ -s "$KVL" ]; then
    KVZ=$(letzter_lauf "$KVL" | grep -E "^VERZEICHNIS: .*(Rückgang|ABWEICHUNG|Abbruch|Schreibfehler)|^WAISEN-KOLLEKTIONEN: ([1-9]|unklar)|^KOLLEKTIONSTEXT-PRODUKTLINKS: ([1-9]|unklar)|Traceback|Quelle nicht baubar" | tail -n 3 | tr '\n' ' ')
    [ -n "$KVZ" ] && echo "$(date -u +%H:%M) ⚠️ ${KVZ}(Log $KVL)"
  fi
fi
# REGEL-KANARIEN (05.10.2026, Semrush Runde 3): Welten/Anker in interne_links.py + Semrush-Kategorien (169 Fälle) — stündlich,
# < 1 s, ohne Shop. Fehler = eine Regeländerung kippt einen bekannten Fall → melden (die Tagesläufe würden Fremdware taggen/verlinken).
RK1=$(cd "$REPO" && timeout 60 python3 automation/interne_links.py --kanarien 2>&1 | tail -1)
RK2=$(cd "$REPO" && timeout 60 python3 automation/kategorie_rein_semrush.py 2>&1 | tail -1)
case "$RK1 $RK2" in *"Fehler 0"*"Fehler 0"*) : ;; *) echo "$(date -u +%H:%M) ⚠️ REGEL-KANARIEN: interne_links «$RK1» · semrush-kategorien «$RK2»" ;; esac
# --- Checkout-Abbruch-Ampel (05.10.2026, dropship/CHECKOUT-ABBRUCH-2026-10-05.md) — täglich, nur messen (Probelauf 08:05 UTC ok).
if [ -f "$REPO/automation/checkout_abbruch_messen.py" ] && [ ! -f /tmp/checkout_abbruch_$(date -u +%F).stamp ]; then
  touch /tmp/checkout_abbruch_$(date -u +%F).stamp
  ( cd "$REPO" && timeout 170 python3 automation/checkout_abbruch_messen.py 2>&1 | tail -1 | tee -a /tmp/checkout_abbruch.log )
fi
# --- Warenkorb-Mail in Klaviyo (10.10.2026, dropship/WARENKORB-MAIL-2026-10-10.md) — stündlich, < 1 s, ohne Netz:
#     Mail 1 ging im Median 25 s nach Kassenstart raus (Mail war erste Aktion, Wartezeit danach). Prüft den Stand aus
#     dropship/_klaviyo_flow_stand.json: genau 1 live-Flow je «Checkout Started», erste Aktion Wartezeit ≥ 30 min,
#     keine falsche Verknappung. Die Shell hat keinen Klaviyo-Schlüssel → Stand > 7 T = «Messung fällig» (Session misst).
KV=$(cd "$REPO" && timeout 30 python3 automation/klaviyo_flow_pruefen.py 2>&1 | tail -1)
case "$KV" in *"⚠️"*|*"fällig"*) echo "$(date -u +%H:%M) $KV" ;; esac
# --- Lieferzeit je Versandtarif + Liefergebiet in Texten (10.10.2026, dropship/VERSAND-LIEFERZEIT-2026-10-10.md) — täglich:
#     Transitzeit CH 10–20 / LI 15–45 Tage (API «unstable»; vorher zeigte die Kasse 3–5, Google 2–6 Tage); neue Tarife ohne
#     Zeit werden SCHARF nachgezogen (Preis bleibt). Texte: kein «nur Schweiz» ohne Liechtenstein, Richtlinien nennen LI + FAGG.
if [ ! -f /tmp/versand_lieferzeit_$(date -u +%F).stamp ]; then
  touch /tmp/versand_lieferzeit_$(date -u +%F).stamp
  ( cd "$REPO" && timeout 120 python3 automation/versand_transit_wache.py --scharf 2>&1 | tail -1 | tee -a /tmp/versand_lieferzeit.log )
  ( cd "$REPO" && timeout 170 python3 automation/liefergebiet_text_wache.py 2>&1 | tail -1 | tee -a /tmp/liefergebiet_texte.log )
fi
# --- Sonderanfertigungs-Grössen (10.10.2026, Betreiber «2 aus dem angebot», dropship/SONDERANFERTIGUNG-2026-10-10.md) — alle 6 h
#     über die Neuimporte der letzten 2 Tage: Lieferantensatz «Grössen 41–48 sind Sonderanfertigungen … vom Umtausch
#     ausgeschlossen» (bzw. Importer-Marke «Sonderanfertigung: Grössen X–Y.») → diese Grössen löschen, alle/unklar → Entwurf.
#     Selbsttest (16 Kanarien) läuft im Skript vor jedem Lauf; rot = kein Lauf.
SA_STAMP=/tmp/sonderanf_$(date -u +%F)_$(( 10#$(date -u +%H) / 6 )).stamp
if [ -f "$REPO/automation/sonderanfertigung_wache.py" ] && [ ! -f "$SA_STAMP" ]; then
  touch "$SA_STAMP"
  ( cd "$REPO" && TAGE=2 lauf_mit_stempel "$SA_STAMP" 900 bash automation/shopify_schranke.sh python3 automation/sonderanfertigung_wache.py --scharf 2>&1 | tail -1 | tee -a /tmp/sonderanfertigung.log )
fi
# --- Lieferzeit-Kasten nennt Liechtenstein (10.10.2026, dropship/OPENSEO-START-2026-10-10.md) — täglich über die in
#     2 Tagen geänderten Produkte: «Versand nur in die Schweiz» ohne «und nach Liechtenstein» im <p class="ls-liefer">
#     → ergänzen (LI ist seit 09.10. Lieferland). Am 10.10. schrieben versand_jenachland + versandaussagen_wahrheit noch
#     die Form ohne LI (beide korrigiert); Kanarien (5) im Skript vor jedem Lauf.
if [ -f "$REPO/automation/lieferblock_li.py" ] && [ ! -f /tmp/lieferblock_li_$(date -u +%F).stamp ] && [ "$(date -u +%H)" -ge 5 ]; then
  touch /tmp/lieferblock_li_$(date -u +%F).stamp
  ( cd "$REPO" && TAGE=2 lauf_mit_stempel /tmp/lieferblock_li_$(date -u +%F).stamp 1500 bash automation/shopify_schranke.sh python3 automation/lieferblock_li.py --scharf 2>&1 | tail -1 | tee -a /tmp/lieferblock_li.log )
fi
# --- Kollektionen für grosse Suchbegriffe (10.10.2026, OpenSEO: «handstaubsauger» 5'400/Mt auf Pos 72 ohne Kollektion,
#     dropship/SUCHBEGRIFF-KOLLEKTIONEN-2026-10-10.md) — täglich: Neuimporte der letzten 2 Tage bekommen/verlieren den Tag
#     `such-…` nach automation/data/suchbegriff_kollektionen.json (Ja/Nein auf den Titel), dann Kollektionen angleichen
#     (Titel, SEO, Regel, 8 Kanäle). Kanarien (59) im Skript vor jedem Lauf.
if [ -f "$REPO/automation/suchbegriff_kollektionen.py" ] && [ ! -f /tmp/suchbegriff_koll_$(date -u +%F).stamp ] && [ "$(date -u +%H)" -ge 6 ]; then
  touch /tmp/suchbegriff_koll_$(date -u +%F).stamp
  ( cd "$REPO" && TAGE=2 lauf_mit_stempel /tmp/suchbegriff_koll_$(date -u +%F).stamp 900 bash automation/shopify_schranke.sh python3 automation/suchbegriff_kollektionen.py --scharf 2>&1 | tail -1 | tee -a /tmp/suchbegriff_kollektionen.log
    timeout 300 python3 automation/suchbegriff_kollektionen.py --kollektionen --scharf 2>&1 | grep -E "NEU|ANGLEICHEN|⚠️" | tee -a /tmp/suchbegriff_kollektionen.log )
fi
# --- 📵 Mobilfunkgeräte nur 2G/3G (10.10.2026, dropship/MOBILFUNK-2G-2026-10-10.md) — in der Schweiz ist 2G seit 01/2023 aus,
#     3G folgt 2025/26: 2G-Tracker orten nichts, 2G-Kinderuhren setzen keinen Notruf ab. Je Gerät EINE CJ-Abfrage (10 Punkte)
#     → deshalb (a) einmal je Nacht nach dem Punkte-Reset (00:10 UTC) die Kandidatenliste dropship/_klassen/mobilfunk-kandidaten.txt
#     (Geprüftes steht im Ledger und wird übersprungen), (b) täglich die Neuimporte der letzten 3 Tage. Importer sperren seit
#     10.10. selbst (mobilfunk.mjs). Kanarien (14) im Skript vor jedem Lauf; «nur-2g-3g» → Entwurf, Rest wird gemeldet.
if [ -f "$REPO/automation/mobilfunk_netz_pruefen.py" ] && [ "$(date -u +%H)" = "00" ] && [ "$(date -u +%M)" -ge 10 ] && [ ! -f /tmp/mobilfunk_nacht_$(date -u +%F).stamp ]; then
  touch /tmp/mobilfunk_nacht_$(date -u +%F).stamp
  # 14.10.2026: Liste fehlt (klassen_kontrolle löschte sie bis 14.10. mit) oder ist älter als 7 Tage → zuerst live bauen
  # (Bulk-Export, ~3 Min.); ohne Liste kein Nachtlauf, sonst FileNotFoundError statt Prüfung.
  # Prüfer 14.10.: eigener Prozess (setsid, fd 9 zu) — sonst hält die Subshell die Aufseher-Sperre und fällt beim
  # Aufseher-Wechsel mit; Alter aus der Kopfzeile «live gebaut <ISO>» (git reset --hard setzt die mtime neu).
  ( cd "$REPO" && setsid bash -c 'ML=dropship/_klassen/mobilfunk-kandidaten.txt; \
    GEBAUT=$(grep -o "gebaut [0-9T:-]*Z" "$ML" 2>/dev/null | head -1 | cut -d" " -f2); \
    ALTER_S=$(( $(date +%s) - $(date -d "${GEBAUT:-1970-01-01T00:00Z}" +%s 2>/dev/null || echo 0) )); \
    if [ ! -s "$ML" ] || [ "$ALTER_S" -gt 604800 ]; then \
      timeout 900 python3 automation/mobilfunk_netz_pruefen.py --liste-bauen 2>&1 | tail -1 | tee -a /tmp/mobilfunk_netz.log; fi; \
    [ -s "$ML" ] && lauf_mit_stempel /tmp/mobilfunk_nacht_$(date -u +%F).stamp 3000 bash automation/shopify_schranke.sh python3 automation/mobilfunk_netz_pruefen.py --liste "$ML" --scharf 2>&1 | tail -1 | tee -a /tmp/mobilfunk_netz.log' 9>&- & )
fi
if [ -f "$REPO/automation/mobilfunk_netz_pruefen.py" ] && [ "$(date -u +%H)" -ge 2 ] && [ ! -f /tmp/mobilfunk_neu_$(date -u +%F).stamp ]; then
  touch /tmp/mobilfunk_neu_$(date -u +%F).stamp
  ( cd "$REPO" && TAGE=3 lauf_mit_stempel /tmp/mobilfunk_neu_$(date -u +%F).stamp 1200 bash automation/shopify_schranke.sh python3 automation/mobilfunk_netz_pruefen.py --scharf 2>&1 | tail -1 | tee -a /tmp/mobilfunk_netz.log )
fi
# --- Mengenangaben in Kollektionstexten (08.10.2026, Plan Tag 10, dropship/SEO-TAG10-2026-10-08.md) — täglich:
#     «über 7'000 Artikel» stand bei 4'913 aktiven, «rund 160» bei 250 — Draften/Neuimporte verschieben die Zahl jeden Tag.
#     kollektion_mengen_wache.py führt «über/rund N Artikel» auf zwei Stellen nach (Kanarien 12/12, Altwert im Ledger).
if [ -f "$REPO/automation/kollektion_mengen_wache.py" ] && [ ! -f /tmp/kollektion_mengen_$(date -u +%F).stamp ]; then
  touch /tmp/kollektion_mengen_$(date -u +%F).stamp
  ( cd "$REPO" && SCHARF=1 setsid bash -c 'lauf_mit_stempel "$0" 1500 bash automation/shopify_schranke.sh python3 automation/kollektion_mengen_wache.py' /tmp/kollektion_mengen_$(date -u +%F).stamp >> /tmp/kollektion_mengen.log 2>&1 9>&- & )   # Hintergrund: Aufseher wartet nicht
fi
# --- «Winter & Kälte» per Tag (08.10.2026, dropship/SEO-TAG10-2026-10-08.md) — täglich, auch Neuimporte:
#     Titel-ODER-Regel zog Boxhandschuhe, Lockenstab «mit Keramikheizung», beheizbare Wimpernzangen … (27/497) → Tag aus
#     data/winter_kaelte.json (ja minus nein, Kanarien 26/26), Kollektion = Tag-Regel. Hintergrund, Aufseher wartet nicht.
if [ -f "$REPO/automation/winter_kaelte_tags.py" ] && [ ! -f /tmp/winter_kaelte_$(date -u +%F).stamp ]; then
  touch /tmp/winter_kaelte_$(date -u +%F).stamp
  ( cd "$REPO" && SCHARF=1 setsid bash -c 'lauf_mit_stempel "$0" 2400 bash automation/shopify_schranke.sh python3 automation/winter_kaelte_tags.py' /tmp/winter_kaelte_$(date -u +%F).stamp >> /tmp/winter_kaelte.log 2>&1 9>&- & )
fi
# --- Versand-Hinweis im Warenkorb-Drawer (06.10.2026, dropship/WARENKORB-GRATISVERSAND-2026-10-06.md) — täglich prüfen:
#     Hinweis noch im Live-Snippet (Theme-Updates überschreiben Snippets), Tarif CH 7.00 / gratis ab ≤ 45 passt zum Text.
#     Fehlt nur der Hinweis → einmal neu einfügen (idempotent, Anker-geprüft, Sicherung in /tmp); Tarif-Abweichung nur melden.
if [ -f "$REPO/automation/warenkorb_gratisversand.py" ] && [ ! -f /tmp/warenkorb_versand_$(date -u +%F).stamp ]; then
  touch /tmp/warenkorb_versand_$(date -u +%F).stamp
  WV=$(cd "$REPO" && timeout 360 python3 automation/warenkorb_gratisversand.py --pruefen 2>&1 | tail -1)  # 26.11.: 120 s reichten unter Last nicht (154 s gemessen, Shopify-Drossel)
  case "$WV" in
    *"Hinweis fehlt"*) ( cd "$REPO" && SCHARF=1 timeout 120 python3 automation/warenkorb_gratisversand.py 2>&1 | tail -1 ) | sed "s/^/$(date -u +%H:%M) warenkorb-versand neu: /" ;;
    *"⚠️"*) echo "$(date -u +%H:%M) $WV" ;;
  esac
  echo "$WV" >> /tmp/warenkorb_versand.log
fi
# WARENKORB-EINIG (09.10.2026, Betreiber «verbessere mehr»): Versandbalken (theme.liquid), Hinweis (cart-summary) und
#     Lieferzeile (cart.json) sagten im selben Korb «noch 5.10» / «noch 10.10» / «CH-Lager 1–2 Werktage» (Asien-Ware).
#     EIN Rechenweg: gratis ab 45 nach Rabatt, «noch» = 50 − Warenwert vor Rabatt; Lieferdatum der langsamsten Ware.
#     Täglich: Marken live? Tarif unverändert? Kanarien? + echter Testkorb im Handy-Browser (alle «noch»-Zahlen gleich).
#     Marke fehlt (Theme-Update) → einmal neu schreiben; sonst nur melden. 429 vom Shop = Live-Test übersprungen, kein Befund.
if [ -f "$REPO/automation/warenkorb_einig.py" ] && [ ! -f /tmp/warenkorb_einig_$(date -u +%F).stamp ]; then
  touch /tmp/warenkorb_einig_$(date -u +%F).stamp
  WE=$(cd "$REPO" && timeout 240 python3 automation/warenkorb_einig.py --pruefen --live 2>&1 | tail -1)
  case "$WE" in
    *"Marke fehlt"*) ( cd "$REPO" && SCHARF=1 lauf_mit_stempel /tmp/warenkorb_einig_$(date -u +%F).stamp 200 bash automation/shopify_schranke.sh python3 automation/warenkorb_einig.py 2>&1 | tail -1 ) | sed "s/^/$(date -u +%H:%M) warenkorb-einig neu: /" ;;
    *"⚠️"*) echo "$(date -u +%H:%M) $WE" ;;
  esac
  echo "$(date -u +%FT%H:%M) $WE" >> /tmp/warenkorb_einig.log
fi
# PROJEKTOR-TITEL (02.12.2026, Skeptiker-Plan wf_088eb269-f3b V4, Betreiber «hyptnotisiere bis zum kauf» = ehrlich): ein Projektor-/Beamer-Titel nennt nur eine Auflösung
#     (Full HD, 1080p, 4K, HD, 720p …), die der Text als NATIVE Auflösung belegt («YG220 Projektor 1080P» hatte 480 × 272). Täglich: unbelegte Wörter (auch neue Importe)
#     im Titel und SEO-Titel streichen, höchstens 25 je Lauf, alter Stand in dropship/projektor-titel-0312/vorher.json (Rückweg `--zurueck`).
if [ -f "$REPO/automation/projektor_titel_0312.py" ] && [ ! -f /tmp/projektor_titel_$(date -u +%F).stamp ]; then
  touch /tmp/projektor_titel_$(date -u +%F).stamp
  PT=$(cd "$REPO" && timeout 240 python3 automation/projektor_titel_0312.py --pruefen 2>&1 | tail -1)
  case "$PT" in
    *"⚠️"*) ( cd "$REPO" && SCHARF=1 lauf_mit_stempel /tmp/projektor_titel_$(date -u +%F).stamp 280 bash automation/shopify_schranke.sh python3 automation/projektor_titel_0312.py 2>&1 | tail -1 ) | sed "s/^/$(date -u +%H:%M) projektor-titel neu: /" ;;
  esac
  echo "$(date -u +%FT%H:%M) $PT" >> /tmp/projektor_titel.log
fi
# META-ESCAPE (09.10.2026, Betreiber «nur 18 google suche ist wenig warum»): <meta name="description"> — der Text unter
#     dem Google-Link — war doppelt escaped («Hemd &amp;amp; Wide-Leg-Hose»), weil page_description schon escaped kommt.
#     Täglich: Formel live? Fehlt sie (Theme-Update) → einmal neu schreiben.
#     10.10.2026 (OpenSEO-Audit): dazu LUX-META-DOPPEL (Inhalts-Auszug kam zweifach escaped) und Seiten/Blogs ohne SEO-Text.
if [ -f "$REPO/automation/meta_beschreibung_escape.py" ] && [ ! -f /tmp/meta_escape_$(date -u +%F).stamp ]; then
  touch /tmp/meta_escape_$(date -u +%F).stamp
  ME=$(cd "$REPO" && timeout 120 python3 automation/meta_beschreibung_escape.py --pruefen 2>&1 | tail -1)
  case "$ME" in
    *"fehlt"*) ( cd "$REPO" && SCHARF=1 timeout 120 python3 automation/meta_beschreibung_escape.py 2>&1 | tail -1 ) | sed "s/^/$(date -u +%H:%M) meta-escape neu: /" ;;
    *"⚠️"*) echo "$(date -u +%H:%M) $ME" ;;
  esac
fi
# --- Google: Rückgabe-/Versandregel als Organization-Markup (06.10.2026, dropship/GOOGLE-ORG-RICHTLINIEN-2026-10-06.md) — täglich:
#     Markup noch im Live-Header? Tarif (CHF 7 / gratis ab 45) = Markup? Fehlt nur das Markup → einmal neu einfügen.
if [ -f "$REPO/automation/google_org_richtlinien.py" ] && [ ! -f /tmp/google_org_richtlinien_$(date -u +%F).stamp ]; then
  touch /tmp/google_org_richtlinien_$(date -u +%F).stamp
  GO=$(cd "$REPO" && timeout 120 python3 automation/google_org_richtlinien.py --pruefen 2>&1 | tail -1)
  case "$GO" in
    *"Markup fehlt"*) ( cd "$REPO" && SCHARF=1 timeout 120 python3 automation/google_org_richtlinien.py 2>&1 | tail -1 ) | sed "s/^/$(date -u +%H:%M) google-org-richtlinien neu: /" ;;
    *"⚠️"*) echo "$(date -u +%H:%M) $GO" ;;
  esac
  echo "$GO" >> /tmp/google_org_richtlinien.log
fi
# --- Hype-Recherche OHNE Session (06.10.2026, Betreiber «tool installieren selber programmieren»): eigenes «Perplexity»
#     (tools/recherche.py, Groq gpt-oss + browser_search) → Produktarten → Gegenprobe productsCount → dropship/HYPE-RECHERCHE.md.
#     Täglich einmal; THEMEN in hype_kuratieren.py ändert weiter nur die Verbesserungsrunde (Ablehnungsklassen).
if [ -f "$REPO/automation/hype_recherche.py" ] && [ ! -f /tmp/hype_recherche_$(date -u +%F).stamp ] && [ "$(date -u +%H)" -ge 6 ]; then
  touch /tmp/hype_recherche_$(date -u +%F).stamp
  HR=$(cd "$REPO" && timeout 400 python3 automation/hype_recherche.py 2>&1 | tail -1)
  echo "$(date -u +%F\ %H:%M) $HR" >> /tmp/hype_recherche.log
  case "$HR" in *FEHLER*|*kaputt*) echo "$(date -u +%H:%M) ⚠️ $HR" ;; esac
fi
  # 05.10.2026 (Fixlauf preis-marge): EK-Lücke CJ + Neuware-Verlustschutz, täglich. 87 aktive CJ-Produkte ohne EK waren für
  # preis_verlustschutz unsichtbar (10 echte Verlustbringer, 47 bei CJ ausgelistet); Neuimporte kennt der Tagesläufer erst mit dem
  # nächsten Voll-Export (371 Varianten unter Boden am 05.10.). ek_luecke_cj.py: Backfill/Nachtrag NUR_IDS → Verlustschutz live →
  # alle Produkte der letzten 36 h live → Rest ohne EK bei CJ 1602002 DRAFT. Braucht /tmp/kost28.jsonl (Kosten-Kette) und CJ-Token.
  EKL=/tmp/ek_luecke_cj.log
  if [ -f "$REPO/automation/ek_luecke_cj.py" ] && [ -f /tmp/kost28.jsonl ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$EKL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      echo "=== $(date -u '+%F %T') Start durch fixer_keepalive ===" >> "$EKL"
      ( cd "$REPO" && SCHARF=1 CAP=60 timeout 3000 python3 automation/ek_luecke_cj.py >> "$EKL" 2>&1 )
      echo "ek_luecke_cj: $(tail -1 "$EKL" | cut -c1-140)"
    fi
  fi
# ZUSAGEN-ABGLEICH (05.10.2026, Bereich Vertrauen & Recht): misst täglich die Widerspruchs-Phrasen (Keine Fragen,
# Geld-zurück, Versand aus Belp, 7 Tage die Woche, verbotene Seiten-Phrasen) und bringt den Produktblock idempotent
# zurück auf die Richtlinie. Seiten/Policies werden nur gemessen (einmalige Ersetzungen, schon erledigt).
ZA=/tmp/zusagen_abgleich.log
if [ -f "$REPO/automation/zusagen_abgleich.py" ]; then
  ALTER=$(( $(date +%s) - $(stat -c %Y "$ZA" 2>/dev/null || echo 0) ))
  if [ "$ALTER" -gt 86400 ]; then
    ( cd "$REPO" && exec 9>/tmp/lock_produkttext.lock && flock -w 240 9 && SCHARF=1 CAP=300 NUR=produkte timeout 900 python3 automation/zusagen_abgleich.py >> "$ZA" 2>&1 )
    ( cd "$REPO" && timeout 300 python3 automation/zusagen_abgleich.py >> "$ZA" 2>&1 )
    echo "$(date -u +%H:%M) zusagen_abgleich gelaufen: $(grep -E '^(ZUSAGEN|RABATT-TERMINE)' "$ZA" | tail -1)"
  fi
  grep -E '^(ZUSAGEN|RABATT-TERMINE)' "$ZA" 2>/dev/null | tail -1
fi
  # 🎞️ REEL-CDN-ABGLEICH (05.10.2026, Social-Gesundheit): ready-Reels, deren lokale Datei ≠ CDN-Kopie (neu gerendert, CDN alt)
  # → CDN per fileUpdate ersetzen + Adresse in reels_seed.csv nachtragen. Ohne das sehen Poster/Metricool den alten Bildpreis.
  RCDN=/tmp/reel_cdn_abgleich.log
  if [ -f "$REPO/automation/reel/reel_neu_rendern.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$RCDN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$RCDN"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_reel_tor_reparatur.lock; flock -n 9 || exit 0; echo START \$(date -u +%FT%H:%MZ); \
           MODUS=cdn SCHARF=1 timeout 1500 python3 automation/reel/reel_neu_rendern.py | grep -E 'ERSETZT|GESCHEITERT|FERTIG'; \
           bash automation/git_sichern.sh 'Reel-CDN-Abgleich [skip ci]' automation/reels_seed.csv" \
          >> "$RCDN" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) start reel_cdn_abgleich (täglich, ready-Reels lokal≠CDN)"
    fi
  fi
# ── Mobil & Tempo (05.10.2026): 4 Theme-Patches idempotent halten (Preload LCP-Hero, Lazy-Autoplay Videos, Mobil-sizes, srcset-Stufen).
#    Theme-Editor/Horizon-Update kann sie überschreiben; findet ein Patch seinen Anker nicht (Tati-Block gelöscht), lässt er die Datei in Ruhe.
# 26.11.2026 STILLGELEGT: Teil 1+2 zielen auf Startseiten-Abschnitte, die es seit 21.11. nicht mehr gibt (neue Startseite lädt
# Hero eager/Videos preload=none selbst), Teil 3–5 sind im Live-Theme vorhanden; mit der alten ID lief es ins falsche Theme.
# Datei bleibt (mobil_tempo_patch_2.py importiert THEME/lese daraus). Prüfung wf_4b04b1cd-ab8: «veraltet».
LOG=/tmp/mobil_tempo_patch.log
if false && [ -f "$REPO/automation/mobil_tempo_patch.py" ]; then ALTER=$(( $(date +%s) - $(stat -c %Y "$LOG" 2>/dev/null || echo 0) )); else ALTER=0; fi
if [ "$ALTER" -gt 86400 ]; then
  ( cd "$REPO" && SCHARF=1 timeout 300 python3 automation/mobil_tempo_patch.py >> "$LOG" 2>&1 )
  echo "MOBIL-TEMPO: $(grep -c 'schon gepatcht' "$LOG" | tail -1) Patches geprüft · $(tail -1 "$LOG" | cut -c1-120)"
fi
# ── Bildlast beim Öffnen (08.10.2026, Plan-Tag 11): Startseite 390 px OHNE Scrollen. Vorher 150 Bilddateien / 9'390 KB
#    (Horizon product-card.js nahm jedem Karussell-Zweitbild das lazy weg; Cover immer eager) → mobil_tempo_patch_2.py: 38 / 1'008 KB.
#    Täglich: Patch idempotent halten (Theme-Update überschreibt assets/product-card.js) + messen (Grenze 60 Bilder / 3'000 KB → ⚠️).
BLL=/tmp/startseite_bildlast.log
if [ -f "$REPO/automation/startseite_bildlast.mjs" ]; then ALTER=$(( $(date +%s) - $(stat -c %Y "$BLL" 2>/dev/null || echo 0) )); else ALTER=0; fi
if [ "$ALTER" -gt 86400 ]; then
  echo "START $(date -u +%FT%H:%MZ)" >> "$BLL"
  ( cd "$REPO" && SCHARF=1 timeout 300 python3 automation/mobil_tempo_patch_2.py 2>&1 | grep -E '^  |geschrieben|Rücklesen|FEHLER' >> "$BLL" )
  ( cd "$REPO" && setsid bash -c "timeout 240 /opt/node22/bin/node automation/startseite_bildlast.mjs" >> "$BLL" 2>&1 & )
  echo "$(date -u +%H:%M) start startseite_bildlast (täglich) · letzte: $(grep '^BILDLAST' "$BLL" | tail -1 | cut -c1-150)"
fi
  # KATEGORIEN REIN (04.10.2026): Titel ∧ Produkttyp ∧ Ausschluss je Menü-Kategorie → Tag kat-… (Ringe, Taschen, Deko, …)
  KRL=/tmp/kategorie_rein.log
  if [ -f "$REPO/automation/kategorie_rein.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KRL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$KRL"; then
      touch "$KRL"
      ( cd "$REPO" && SCHARF=1 timeout 3000 python3 automation/kategorie_rein.py >> "$KRL" 2>&1 )
      echo "$(date -u +%H:%M) kategorie_rein: $(grep -c '^==' "$KRL") Kategorien geprüft"
    fi
  fi
  # AKTIV OHNE BILD (01.10.2026, Speicher-Weg B): Rückholer schalten Entwürfe ACTIVE, ohne Bilder zu prüfen. Wer den Tag
  # `bilder-geloescht-speicher` trägt und aktiv ohne Bild ist, geht zurück auf DRAFT (`wartet-auf-bilder`). Eine Suchabfrage.
  if [ -f "$REPO/automation/aktiv_ohne_bild_wache.py" ]; then
    AOB=$( cd "$REPO" && timeout 120 python3 automation/aktiv_ohne_bild_wache.py 2>&1 | tail -1 )
    case "$AOB" in "FERTIG: 0 aktive ohne Bild → DRAFT, 0 "*) ;; *) echo "$(date -u +%H:%M) aktiv_ohne_bild: $AOB" ;; esac
  fi
  # PINTEREST-PINS, einmal taeglich (22.09.2026, Betreiber «push mehr» Besucher): legt N Auftraege fuer den
  # Hetzner-Agenten an (je Auftrag EIN Pin, Quittung ueber auftraege/erledigt + Pinnwand). Pinterest steht nicht
  # unter dropship/_SOCIAL_STOPP. Idempotent: gibt es heute schon Auftraege, passiert nichts.
  PP=/tmp/pinterest_pins_planen.log
  if [ -f "$REPO/automation/pinterest_pins_planen.sh" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$PP" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$PP"; then
      touch "$PP"
      ( cd "$REPO" && bash automation/pinterest_pins_planen.sh >> "$PP" 2>&1 )
      echo "$(date -u +%H:%M) pinterest_pins_planen: $(tail -1 "$PP")"
    fi
  fi
  # RANKENDE SEITEN, einmal taeglich. Zwei Dinge, die nur dort zaehlen, wo Google uns
  # schon zeigt — dem einzigen Kanal mit belegten Verkaeufen:
  # (1) tote_rankings.py: rankt eine Adresse, die es nicht mehr zu kaufen gibt und die
  #     auch keine 301 auffaengt? Jeder Draft-Lauf kann so eine Seite still toeten.
  #     ⚠️ MELDET NUR. Welcher Ersatz richtig ist, haengt am Produkt; ein Draft wird nie
  #     veroeffentlicht, um einen Link zu retten (nicht bestellbar = teurer als ein 404).
  # (2) snippet_rankende_seiten.py: setzt den Suchergebnis-Text aus dem ersten Satz der
  #     Beschreibung. Schreibt nur bei Bausteintext, laesst eigene Texte in Ruhe.
  TRK=/tmp/tote_rankings.log
  if [ -f "$REPO/automation/tote_rankings.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TRK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$TRK"; then
      touch "$TRK"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_tote_rankings.lock; flock -n 9 || exit 0; exec python3 automation/tote_rankings.py" >> "$TRK" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) tote-rankings geprüft"
    fi
  fi
  # (3) startseiten_video_wahrheit.py (05.09.2026): Das Spotlight-Video der Startseite
  #     traegt Preise und Titel EINGEBRANNT — was fest im Video steht, altert wie fest
  #     getippte Preise im HTML (lux_spotlight_favs, 30.08.). Haelt das Manifest
  #     dropship/_startseiten_video.json taeglich gegen den Shop. ⚠️ MELDET NUR.
  SVW=/tmp/startseiten_video.log
  if [ -f "$REPO/automation/startseiten_video_wahrheit.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SVW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$SVW"; then
      touch "$SVW"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_startseiten_video.lock; flock -n 9 || exit 0; exec python3 automation/startseiten_video_wahrheit.py" >> "$SVW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) startseiten-video geprüft"
    fi
  fi
  # 05.09.2026: Wache über die FREMDE Social-Warteschlange (Metafeld luxestyle.social_queue), aus der
  # ein PC-Skript täglich 17:00 MESZ auf Instagram postet — ohne unsere Doppelpost-/Wahrheits-Wachen.
  # Alle 6 h, damit die 06:00-Füllung der anderen Session vor 15:00 UTC geprüft ist. FIX=1 pausiert
  # (umkehrbar), MELDET in dropship/SOCIAL-QUEUE-WACHE.md.
  SQW=/tmp/social_queue_wache.log
  if [ -f "$REPO/automation/social_queue_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SQW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 21600 ]; then
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_social_queue_wache.lock; flock -n 9 || exit 0; FIX=1 exec python3 automation/social_queue_wache.py" >> "$SQW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) social-queue-wache gestartet"
    fi
  fi
  SNP=/tmp/snippet_rankende.log
  if [ -f "$REPO/automation/snippet_rankende_seiten.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SNP" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$SNP"; then
      touch "$SNP"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # Erst die rankenden Seiten (schnell, meist ein No-op), dann eine Tagesrate aus dem
      # Katalog. Der Shop steht auf KEINER Seite 1 — die Suchverkaeufe kommen aus dem langen
      # Schwanz, also ist jede Produktseite ein Los und ein Baustein-Snippet verschenkt es.
      # CAP haelt den Lauf klein, damit er sich nicht mit dem CJ-Grind um Shopifys Eimer prügelt.
      ( cd "$REPO" && setsid sh -c 'python3 automation/snippet_rankende_seiten.py;
          MODUS=katalog CAP=250 python3 automation/snippet_rankende_seiten.py' >> "$SNP" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) snippet-rankende + katalog gestartet"
    fi
  fi
  # KOSTENWAHRHEIT, einmal täglich: `cj_kosten_backfill.mjs` trug bis zum 28.08. eine eigene
  # Frachtrechnung mit `max(15, …)` — ein Boden, der seit dem 23.08. widerlegt ist (CJ live:
  # 20 g → CHF 4.34). Unterhalb von 712 g bläht er jede Kostenzahl um bis zu CHF 10 auf.
  # Folge: 4'042 aktive Produkte galten als «unter Einstand», obwohl sie Gewinn bringen —
  # und diese Zahl ist die Grundlage JEDER Margenentscheidung.
  # Der Lauf rechnet die alte Fracht heraus und die richtige ein; er braucht dafür KEINE
  # CJ-Punkte, die Zahlen stehen alle in Shopify. Preise werden NICHT angefasst.
  # ⚠️ Zuerst der Export, sonst läuft die Korrektur ins Leere. Beide sind selbst-drosselnd:
  # der Export baut nur, wenn seiner älter als ein Tag ist.
  KOS=/tmp/kosten_boden15.log
  # 19.10.2026: ERZEUGER getrennt vom Verbraucher. /tmp/kost28.jsonl (liest verlustbringer, preis_verlustschutz, fortura_ek_nachtragen, ek_luecke_cj …)
  # hing am 24-h-Tor des Verbrauchers kosten_boden15 (touch VOR dem Lauf): 18.10. 22:37 gestartet, 22:52 vom Neustart getötet, kein Output →
  # Log frisch, Export 96 h alt, Ampel «VERLUST: wartet auf Export». Jetzt nach dem Alter des Exports selbst; Bulk-Abfrage = nur lesen.
  if [ -f "$REPO/automation/kosten_export_bauen.py" ] && tageslauf_faellig kosten_export "$(tageslauf_ergebnis_h kosten_export)" 20 40 6 lock_kosten_export.lock; then
    tageslauf_start kosten_export /tmp/kosten_export_bauen.log 2700 lock_kosten_export.lock -- env MAXALTER=72000 python3 automation/kosten_export_bauen.py
    echo "$(date -u +%H:%M) kosten-export: Neubau gestartet (Alter $(tageslauf_ergebnis_h kosten_export) h)"
  fi
  if [ -f "$REPO/automation/kosten_boden15_korrigieren.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KOS" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$KOS"; then
      touch "$KOS"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c '
          python3 automation/kosten_export_bauen.py &&
          SIGNATUR=1 LIMIT=5000 python3 automation/kosten_boden15_korrigieren.py   # 05.10. Betreiber «nicht drosseln»: 400 → 5000' >> "$KOS" 2>&1 9>&- & )
      # 21.09.: && — der Export-Bauer gibt bei unvollstaendigem Download Exit 3; vorher lief der
      # Verbraucher trotzdem und starb jede Nacht an einem JSONDecodeError (Log 02:13).
      echo "$(date -u +%H:%M) kostenwahrheit nachgezogen"
    fi
  fi
  TTK=/tmp/tiktok_karussell.log
  if [ -f "$REPO/automation/tiktok_karussell.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TTK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$TTK"; then
      touch "$TTK"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c '
          # 24.09.2026 «pushe mehr herbstsachen»: bis 30.11. an geraden Tagen das TikTok-Produkt-Set aus den Herbst-Favoriten
          if [ "$(date -u +%Y%m%d)" -le 20261130 ] && [ $(( $(date -u +%j | sed "s/^0*//") % 2 )) = 0 ]; then
            MODUS=produkt ANZAHL=1 QUELLE=herbst-favoriten KICKER="Herbst-Favorit" python3 automation/tiktok_karussell.py
          else
            MODUS=produkt ANZAHL=1 python3 automation/tiktok_karussell.py
          fi
          MODUS=top ANZAHL=1 SLIDES=7 SLUGZEIT=$(date -u +%m%d) python3 automation/tiktok_karussell.py
          # 23.09.2026 Instagram-Karussells (4:5): taeglich 2 Produkt-Sets, montags dazu ein Top-Set; danach
          # Push, weil der Autocommitter nur dropship/ mitnimmt und Instagram die Bilder von raw.githubusercontent holt.
          # 24.09.2026: bis 30.11. eines der zwei IG-Sets aus den Herbst-Favoriten (Saisonware: KICKER statt «Neu im Shop»)
          if [ "$(date -u +%Y%m%d)" -le 20261130 ]; then
            FORMAT=ig MODUS=produkt ANZAHL=1 python3 automation/tiktok_karussell.py
            FORMAT=ig MODUS=produkt ANZAHL=1 QUELLE=herbst-favoriten KICKER="Herbst-Favorit" python3 automation/tiktok_karussell.py
          else
            FORMAT=ig MODUS=produkt ANZAHL=2 python3 automation/tiktok_karussell.py
          fi
          [ "$(date -u +%u)" = 1 ] && FORMAT=ig MODUS=top ANZAHL=1 SLIDES=7 SLUGZEIT=$(date -u +%m%d) python3 automation/tiktok_karussell.py
          bash automation/git_sichern.sh "IG-Karussell-Slides [skip ci]" social/instagram social/ig_karussell.csv >/dev/null || echo "IG-Slides: Push fehlgeschlagen"
          python3 automation/tiktok_video.py
          python3 automation/tiktok_cowork_auftrag.py' >> "$TTK" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) tiktok-karussell gebaut + Cowork-Auftrag fortgeschrieben"
    fi
  fi
  # --- IG-Karussell-VORRAT (19.10.2026, Spähtrupp S1 — GEMESSEN: social/ig_karussell.csv 0 ready, 4 von 6 offenen Slots des 7-Tage-Vorlaufs leer
  #     («Nichts faellig: kein ready-Karussell», 10 Versuche je Slot). Der 24-h-Block oben baut 2 IG-Sets/Tag bei ~56 % Ausbeute (Preis-/Jury-/
  #     Fremdtext-Skip) = ~1,1 postbare Sets/Tag gegen 1 Slot/Tag plus Rückstand. Eigenes Tor, damit der 24-h-Takt (TikTok-Sets, Cowork-Auftrag)
  #     unberührt bleibt: nur IG, nur wenn < 4 ready UND der letzte Vorrats-Lauf > 6 h her ist UND der 24-h-Block nicht gerade läuft (30 min).
  #     Menge = ceil((4 - ready) / 0,55), höchstens 4 Sets je Lauf (Preis ist ins Bild gebrannt: nicht auf Vorrat über Tage bauen); Quelle wechselt
  #     hype-jetzt / herbst-favoriten wie oben; flock gegen einen gleichzeitigen Lauf des Bauers.
  IGV=/tmp/ig_karussell_vorrat.log
  # 16.12.2026 (Social-Gesundheit): das Tor «bis 30.11.» liess den ganzen Vorrats-Block mit der Herbst-Aktion auslaufen — seit 01.12. kein
  # Nachschub bei < 4 ready (6 Karussell-Slots bis 22.12. leer). Der Block gilt jetzt immer; nur der Herbst-Wechsel unten bleibt datiert.
  if [ -f "$REPO/automation/tiktok_karussell.py" ]; then
    IGV_ALTER=$(( $(date +%s) - $(stat -c %Y "$IGV" 2>/dev/null || echo 0) ))
    TTK_ALTER=$(( $(date +%s) - $(stat -c %Y "$TTK" 2>/dev/null || echo 0) ))
    if [ "$IGV_ALTER" -gt 21600 ] && [ "$TTK_ALTER" -gt 1800 ]; then
      IGREADY=$(cd "$REPO" && python3 -c "import csv;print(sum(1 for r in csv.DictReader(open('social/ig_karussell.csv',encoding='utf-8')) if (r.get('status') or '').strip()=='ready'))" 2>/dev/null)
      case "$IGREADY" in ''|*[!0-9]*) IGREADY=9 ;; esac     # unlesbar = nicht bauen
      if [ "$IGREADY" -lt 4 ]; then
        touch "$IGV"
        ( cd "$REPO" && setsid flock -n /tmp/lock_tiktok_karussell.lock bash -c '
            n=$(( (4 - $0) * 100 / 55 + 1 )); [ "$n" -gt 4 ] && n=4
            echo "START $(date -u +%FT%TZ) IG-Vorrat: $0 ready → $n Sets"
            i=0
            while [ "$i" -lt "$n" ]; do
              if [ $(( i % 2 )) = 1 ] && [ "$(date -u +%Y%m%d)" -le 20261130 ]; then FORMAT=ig MODUS=produkt ANZAHL=1 QUELLE=herbst-favoriten KICKER="Herbst-Favorit" python3 automation/tiktok_karussell.py
              else FORMAT=ig MODUS=produkt ANZAHL=1 python3 automation/tiktok_karussell.py; fi
              i=$(( i + 1 ))
            done
            bash automation/git_sichern.sh "IG-Karussell-Vorrat [skip ci]" social/instagram social/ig_karussell.csv >/dev/null || echo "IG-Slides: Push fehlgeschlagen"
            echo "ENDE $(date -u +%FT%TZ)"' "$IGREADY" >> "$IGV" 2>&1 9>&- & )
        echo "$(date -u +%H:%M) IG-Karussell-Vorrat: $IGREADY ready (< 4) → Nachschub gestartet"
      fi
    fi
  fi
  # Post-Kontrolle (31.08.): merkt, wenn der PC-Autoposter (schtasks 17:31) steht —
  # 3 Tage unveraenderter videoCount bei freier Queue = Bericht. MELDET NUR.
  TPK=/tmp/tiktok_post_kontrolle.log
  if [ -f "$REPO/automation/tiktok_post_kontrolle.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TPK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$TPK"; then
      touch "$TPK"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c '
          python3 automation/tiktok_post_kontrolle.py' >> "$TPK" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) tiktok-post-kontrolle gestartet"
    fi
  fi
  # Woechentliches Kompilations-Reel («Meisterwerk», Betreiber-Auftrag 30.08.): reiht die
  # gepruueften Hook-Slides der Woche zu EINEM Reel. Sonntags, einmal pro Woche.
  MWL=/tmp/tiktok_meisterwerk.log
  if [ -f "$REPO/automation/tiktok_meisterwerk.py" ] && [ "$(date -u +%u)" = "7" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$MWL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 518400 ]; then
      ( cd "$REPO" && setsid bash -c '
          python3 automation/tiktok_meisterwerk.py
          python3 automation/tiktok_cowork_auftrag.py' >> "$MWL" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) tiktok-meisterwerk gebaut"
    fi
  fi
  # 13.10.2026: GSC=1 — Search Console als zweite Quelle (Shopify zählt 404-Landungen nicht als Sitzung). Liest den
  # Schnappschuss dropship/_gsc_seiten.json (tools/gsc_schnappschuss.py, Verbesserungsrunde 1×/Tag); älter als 3 T → übersprungen + Ampel.
  TLS=/tmp/tote_landeseiten.log
  if [ -f "$REPO/automation/tote_landeseiten.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TLS" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$TLS"; then
      touch "$TLS"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_tote_landeseiten.lock; flock -n 9 || exit 0; GSC=1 FIX=1 exec python3 automation/tote_landeseiten.py" >> "$TLS" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) tote-landeseiten geprüft"
    fi
  fi
  # 13.10.2026 (Kassen-Prüfung wf_2a13fa79, Richter Platz 3): genannte Gratis-Schwelle muss «50» sein (Regel 2) + Versandsatz
  # passt zur Kasse (Regel 1). Produkte (Voll-Export), Blog-Artikel, Seiten; nur feste Satzmuster schreiben, Rest melden.
  VBW=/tmp/versand_band_wache.log
  if [ -f "$REPO/automation/versand_band_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VBW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$VBW"; then
      touch "$VBW"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_versand_band.lock; flock -n 9 || exit 0; SCHARF=1 exec timeout 1800 python3 automation/versand_band_wache.py" >> "$VBW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) versand-band/gratis-schwelle geprüft"
    fi
  fi
  # 13.10.2026 (Entscheid 1, Betreiber «entscheide du»): Ware ab Schweizer Lager im Versandprofil «CH-Lager» (0.00-Tarife unter
  # den Namen des General profile, Transit 1–2 T) → Kasse zeigt ihr Datum statt des Asien-Fensters. Täglich: NEUE ch-lager-Ware
  # zuordnen, Fremdes lösen, gemäss Stufe (dropship/_ch_lager_profil_stufe.json). Prüft vorher die Tarife (alle 0.00, Namen +
  # Bedingungen wie General) — ein Befund = kein Zuordnen. Bericht dropship/CH-LAGER-PROFIL-2026-10-13.md.
  CLP=/tmp/ch_lager_profil.log
  if [ -f "$REPO/automation/ch_lager_profil.py" ]; then
    # 19.10.2026: Auslöser = Alter des STANDS (JSON «stand»), nicht des Logs. Bisher: touch VOR dem Lauf + «Log jünger als 24 h → nichts» —
    # wurde der Lauf (Python puffert die Ausgabe bis zum Ende) von einem Container-Neustart oder dem timeout getötet, blieb das Log leer UND
    # frisch: 5 Tage kein Tageslauf (Ampel «Stand von 14.10.»), ein Lauf braucht ruhig nur ~95 s (gemessen 19.10.). Jetzt: Stand älter als
    # 20 h → starten (höchstens alle 40 min, flock verhindert Doppelläufe); `python3 -u` damit auch ein abgebrochener Lauf Spuren im Log lässt.
    CLP_STAND_H=$(cd "$REPO" && python3 -c 'import json,datetime;s=json.load(open("dropship/_ch_lager_profil.json"))["stand"];print(int((datetime.datetime.utcnow()-datetime.datetime.strptime(s,"%Y-%m-%dT%H:%MZ")).total_seconds()//3600))' 2>/dev/null || echo 999)
    CLP_START_S=$(( $(date +%s) - $(stat -c %Y "$CLP.start" 2>/dev/null || echo 0) ))
    if { [ "${CLP_STAND_H:-999}" -ge 20 ] && [ "$CLP_START_S" -gt 2400 ]; } || absturz_nachholen "$CLP"; then
      touch "$CLP.start"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_ch_lager_profil.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ)\"; exec timeout 1800 python3 -u automation/ch_lager_profil.py --scharf" >> "$CLP" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) ch-lager-profil abgeglichen (Stand ${CLP_STAND_H} h alt)"
    fi
  fi
  # 13.10.2026 (Entscheid 2, Betreiber «versandprofil ja mache es sauber»): Druck auf Bestellung (DTG-Shirts/Hoodies von Printful,
  # Marge ≥ 0 im schlechtesten Fall) im Profil «Druck auf Bestellung» (0.00-Tarife unter den General-Namen, Transit 6–13) → Kasse
  # = Seite. Täglich: Tarife/Transit, Regel (auch neue Druck-Produkte), Zeichen luxe.druck_profil_ids, Korb-Matrix (teurer → Rückweg),
  # Stufe 2 ab 17.10. selbst. Bericht dropship/DRUCK-PROFIL-2026-10-13.md. PRINTFUL_API_KEY/PRINTFUL_STORE_ID aus der Umgebung
  # (wöchentliche Kosten-Erneuerung; ohne sie meldet der Lauf den alten Kosten-Cache).
  DRP=/tmp/druck_profil.log
  if [ -f "$REPO/automation/druck_profil.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$DRP" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$DRP"; then
      touch "$DRP"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_druck_profil.lock; flock -n 9 || exit 0; exec timeout 1800 python3 automation/druck_profil.py --scharf" >> "$DRP" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) druck-profil abgeglichen"
    fi
  fi
  # 13.10.2026 (Kauf-Strecke T-A, Klassen 5/7 — «jede behobene Klasse = Regel + Wächter, auch NEUE Importe»): täglich
  # (a) Unisex-Titel → Merkmal gender «unisex» (Brotkrumen/Filter; Altwert-Ledger dropship/_gender_aus_titel_alt.tsv), nur wenn
  # --pruefen etwas findet; (b) Editor-Produkte ohne Ausschluss-Satz «Ersatz bei Druckfehlern» → Satz anhängen (Editor-Block
  # bleibt byte-gleich), danach POD-QA (0 Befunde Pflicht, Gehirn 4). Beide achten die Werbetest-Sperre und Aurora.
  EGW=/tmp/editor_gender_taeglich.log
  if [ -f "$REPO/automation/gender_aus_titel.py" ] && [ -f "$REPO/automation/editor_rueckgabe_satz.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$EGW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$EGW"; then
      touch "$EGW"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_editor_gender.lock; flock -n 9 || exit 0; \
          echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
          timeout 900 python3 automation/gender_aus_titel.py --pruefen || timeout 1800 python3 automation/gender_aus_titel.py --unisex 2>&1 | tail -3; \
          timeout 900 python3 automation/editor_rueckgabe_satz.py --scharf 2>&1 | tail -4 \
            && timeout 900 /opt/node22/bin/node automation/pod_editor_qa.mjs 2>&1 | tail -3; \
          echo \"FERTIG \$(date -u +%FT%TZ)\"" >> "$EGW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) editor-rückgabe + gender-titel (täglich)"
    fi
  fi
  # ⌚ 16.12.2026 (#114) UHREN-WASSER: Wasseraussagen bei Uhren nur mit Wert aus dem CJ-Datenblatt (Faktenblock oder product/query,
  # Cache dropship/_uhren_wasser_cj.json). Täglich: eigener Bulk der aktiven Uhren, bis 150 CJ-Abfragen (cj_takt), schreibt nur sauber
  # planbare Produkte (Sicherung dropship/_uhren_wasser_vor_1612/, Rücklesen), Rest im Bericht dropship/UHREN-WASSER-1612.md.
  # Der Importer (cj_copy_prompt.mjs wasserSicher, gleiche Regeldatei) lässt neue Uhren gar nicht erst mit Wasseraussage herein.
  # 17.12.: CJ_KONTO=2 (Zusatzkonto, eigener Takt) — das Hauptkonto war um 18 UTC leer (16900500), der alte Lauf brach dann ganz ab;
  # jetzt stoppt ein leeres Konto nur die Abfragen (Plan/Schreiben laufen weiter), jede Antwort steht sofort in dropship/_uhren_wasser_cj.tsv.
  UWB=/tmp/uhren_wasser_beleg.log
  if [ -f "$REPO/automation/uhren_wasser_beleg.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$UWB" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$UWB"; then
      touch "$UWB"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_uhren_wasser.lock; flock -n 9 || exit 0; \
          echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
          timeout 600 python3 automation/uhren_wasser_beleg.py --selbsttest \
            && CJ=1 CJ_KONTO=2 SCHARF=1 timeout 3600 python3 automation/uhren_wasser_beleg.py --lauf --max-cj 150 --deckel 300 2>&1 | tail -8; \
          echo \"FERTIG \$(date -u +%FT%TZ)\"" >> "$UWB" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) uhren-wasser (täglich)"
    fi
  fi
  # 13.10.2026 (Betreiber «4 entscheide du sauber»): keine «Sicherheitsschuhe/Schutzschuhe» ohne Prüfnorm EN ISO 20345 (PSA) —
  # 91 umbenannt + PSA-Hinweis. Täglich: neue Importe gleich behandeln (Voll-Export, Kanarien vorher). Bericht dropship/PSA-SCHUHE-2026-10-13.md.
  PSW=/tmp/psa_schuhe_wache.log
  if [ -f "$REPO/automation/psa_schuhe_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$PSW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$PSW"; then
      touch "$PSW"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_psa_schuhe.lock; flock -n 9 || exit 0; SCHARF=1 exec timeout 1800 python3 automation/psa_schuhe_wache.py" >> "$PSW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) psa-schuhe geprüft"
    fi
  fi
  # 27.12.2026: «⭐ Bestbewertet» verspricht «mindestens 4 Sterne aus mindestens 3 Bewertungen» — 9 von 30 sichtbaren Artikeln erfüllten es nicht.
  # Täglich entfernen, was das Versprechen des eigenen Texts nicht hält (Produkt bleibt im Shop, --zurueck).
  BBW=/tmp/bestbewertet_wache.log
  if [ -f "$REPO/automation/bestbewertet_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BBW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BBW"; then
      touch "$BBW"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_bestbewertet.lock; flock -n 9 || exit 0; SCHARF=1 exec timeout 300 python3 automation/bestbewertet_wache.py" >> "$BBW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bestbewertet geprüft"
    fi
  fi
  # 13.10.2026 (Messrunde Platz 9): Weiterleitungen, deren ZIEL inzwischen tot ist (gedraftetes Produkt, abgemeldete
  # Kollektion) — 169 von 1'657 führten ins Leere. Ketten glätten, totes Ziel bekommt Ersatz; Ledger + --zurueck.
  WZW=/tmp/weiterleitung_ziel_wache.log
  if [ -f "$REPO/automation/weiterleitung_ziel_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$WZW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$WZW"; then
      touch "$WZW"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_weiterleitung_ziel.lock; flock -n 9 || exit 0; FIX=1 exec python3 automation/weiterleitung_ziel_wache.py" >> "$WZW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) weiterleitung-ziele geprüft"
    fi
  fi
  # GOOGLE-ATTRIBUT `size`, einmal täglich: Google verlangt es bei Bekleidung und Schuhen;
  # fehlt es, wird das Angebot in Shopping-Ergebnissen beschnitten — im einzigen Kanal mit
  # belegten Verkäufen. Am 28.08.2026 trug KEIN geprüftes Kleid ein `size`, obwohl alle eine
  # saubere Grössen-Option haben. `cj_category_fill.mjs` schreibt es seither selbst mit;
  # `cj_sku_import` und `cj_trending_import` schreiben gar keine Varianten-Attribute — für
  # deren Ware ist DIESER Lauf der Schreiber beim nächsten Produkt.
  GS=/tmp/google_size_metafeld.log
  if [ -f "$REPO/automation/google_size_metafeld.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GS" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GS"; then
      touch "$GS"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_google_size_metafeld.lock; flock -n 9 || exit 0; FIX=1 CAP=1200 exec python3 automation/google_size_metafeld.py" >> "$GS" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) google-size Nachtrag gestartet"
    fi
  fi
  # RATGEBER-RÜCKVERWEIS, einmal täglich: Die veröffentlichten Ratgeber holen Google-Besucher
  # und verlinken von dort auf Produkte — der Weg zurück fehlte am 28.08.2026 bei 67 von 67
  # Produkten. Wer über Google direkt auf der PRODUKTSEITE landet (beim Rizinusöl-Set 43 von
  # 391 Sitzungen in 30 Tagen, die zweitgrösste Landeseite des Shops), findet dort keine
  # Antwort auf «wie wende ich das an» — obwohl der Shop genau diesen Text besitzt. Der Lauf
  # hängt NUR an; jeder neue Ratgeber erzeugt neue Lücken, deshalb täglich.
  RV=/tmp/ratgeber_rueckverweis.log
  if [ -f "$REPO/automation/ratgeber_rueckverweis.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$RV" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$RV"; then
      touch "$RV"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_ratgeber_rueckverweis.lock; flock -n 9 || exit 0; FIX=1 WACHE=1 exec python3 automation/ratgeber_rueckverweis.py" >> "$RV" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) ratgeber-rueckverweis gestartet"
    fi
  fi
  # LANDING-KOLLEKTIONEN, einmal täglich (16.12.2026): ChatGPT-/Google-Landeseiten (Familien-Looks, Weihnachts-Looks, Geschenke bis CHF 30,
  # Kochutensilien-Sets, personalisierte Armbänder) — Einleitung «ab CHF/Versand/Lieferzeit» nachziehen (Preis wandert, Weihnachtssatz nur bis 24.12.),
  # Familien-Look ohne Erwachsene+Kinder-Grössen und Top 12 melden. Nur der markierte Block wird geschrieben (FIX=1).
  LK=/tmp/kollektion_landing.log
  if [ -f "$REPO/automation/kollektion_landing_1612.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$LK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$LK"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_kollektion_landing.lock; flock -n 9 || exit 0; FIX=1 exec timeout 900 python3 automation/kollektion_landing_1612.py --wache" >> "$LK" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) kollektion-landing gestartet"
    fi
  fi
  # KOLL-SEO-1712, einmal täglich (17.12.2026, dropship/KOLL-SEO-1712.md): 4 Kollektionen auf Google-Seite 2/3 tragen «ab CHF x»
  # in Einleitung + SEO-Meta. Der Preis wandert → FIX=1 zieht nur den markierten Block <!--lx-koll-seo-1712--> und Titel/Meta nach.
  KS=/tmp/koll_seo_1712.log
  if [ -f "$REPO/automation/koll_seo_1712.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KS" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$KS"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_koll_seo_1712.lock; flock -n 9 || exit 0; FIX=1 exec timeout 600 python3 automation/koll_seo_1712.py --wache" >> "$KS" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) koll-seo-1712 gestartet"
    fi
  fi
  # UHR-STROMZEILE, einmal täglich (16.12.2026, Landeseiten 17–32): «Stromversorgung: Batterie/Akku» bei analogen
  # Quarzuhren → «Batterie», bei Automatik/mechanisch → Zeile weg (489 + 4 aktive am 16.12.; Quelle cj_specs.mjs behoben).
  # Deckel 150 je Tag (je Produkt ~3 Shopify-Aufrufe mit Eimer-Etikette), Sicherung dropship/_uhr_strom_vor_1612.jsonl.
  US=/tmp/uhr_stromzeile.log
  if [ -f "$REPO/automation/uhr_stromzeile.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$US" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$US"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_uhr_stromzeile.lock; flock -n 9 || exit 0; SCHARF=1 exec timeout 14400 python3 automation/uhr_stromzeile.py --schreiben --deckel 150" >> "$US" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) uhr-stromzeile gestartet"
    fi
  fi
  # ELEKTRONIK-FAKTENBLOCK, Tagesjob (16.12.2026, Betreiber «spezifikationen zu wenig bei elektronik»): automation/elektronik_specs_tag.py
  # trägt bei aktiver Elektronik ohne Block den CJ-Faktenblock nach — Deckel 250/Tag, CJ-Konto 2, Fenster 02:00–04:00 UTC (nach dem Punkte-Reset
  # 00:00 und dem Vorrang-Fenster 00:00–01:30). Tests rot = kein Lauf; Schloss, Tagesmarke und Ledger stecken im Skript (ein Start ausserhalb des
  # Fensters oder nach «fertig» endet in Sekunden). Hier nur: im Fenster höchstens alle 10 Min. anstossen. Bericht dropship/ELEKTRONIK-SPECS-1612.md.
  # ⚠️ Bash liest diese Schleife aus dem Speicher — der Block wirkt erst nach einem Neustart des Aufsehers. Rückweg: Block löschen.
  ESX=/tmp/elektronik_specs_tag.log
  if [ -f "$REPO/automation/elektronik_specs_tag.py" ]; then
    ESX_STD=$(date -u +%H)
    if [ "$ESX_STD" = "02" ] || [ "$ESX_STD" = "03" ]; then
      if [ $(( $(date +%s) - $(stat -c %Y "$ESX" 2>/dev/null || echo 0) )) -gt 600 ]; then
        touch "$ESX"
        # Prüfer 16.12.: 9>&- — sonst erbt der bis zu 1 h laufende Job die Aufseher-Sperre (fd 9) und blockiert einen Aufseher-Neustart.
        ( cd "$REPO" && setsid bash -c "SCHARF=1 exec timeout 3500 python3 automation/elektronik_specs_tag.py" >> "$ESX" 2>&1 < /dev/null 9>&- & )
        echo "$(date -u +%H:%M) elektronik-specs-tag gestartet"
      fi
    fi
  fi
  # TOTE RABATTCODES, einmal täglich: abgelaufene Aktionscodes überleben in zeitlosen
  # Ratgeber-Texten weiter. Am 20.08.2026 bewarben SECHS veröffentlichte Seiten Codes, die
  # seit Juni tot waren (PAPA25, LAUNCH30, GENTLEMAN30, PARENTBUNDLE) — darunter drei
  # SEO-Ratgeber, die über Google dauerhaft Besucher bringen. Wer so einen Code an der Kasse
  # eintippt, bekommt eine Fehlermeldung und bricht ab. Der Wächter meldet nur; welcher Code
  # ersetzt wird, ist eine Entscheidung.
  TR=/tmp/tote_rabattcodes.log
  if [ -f "$REPO/automation/tote_rabattcodes.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$TR"; then
      touch "$TR"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_tote_rabattcodes.lock; flock -n 9 || exit 0; exec python3 automation/tote_rabattcodes.py" >> "$TR" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) tote-rabattcodes geprüft"
    fi
  fi
  # VERALTETE VERWEISE, einmal täglich: Behördenlinks und Alt-Domains überleben in
  # Rechtstexten, die nie wieder jemand liest. Am 24.08.2026 verwiesen das Impressum und
  # zwei AGB-Fassungen auf die EU-ODR-Plattform — abgeschaltet seit 20.07.2025. tote_links
  # prüft nur /products/-Links, tote_rabattcodes nur Codes; für VERWEISE gab es keinen
  # Wächter. Meldet nur (dropship/VERALTETE-VERWEISE.md); Rechtstexte schreibt niemand blind um.
  VV=/tmp/veraltete_verweise.log
  if [ -f "$REPO/automation/veraltete_verweise.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VV" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$VV"; then
      touch "$VV"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_veraltete_verweise.lock; flock -n 9 || exit 0; exec python3 automation/veraltete_verweise.py" >> "$VV" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) veraltete-verweise geprüft"
    fi
  fi
  # TOTE LINKS, einmal täglich: Ratgeber-Seiten verlinken Produkte, die inzwischen gelöscht
  # oder gedraftet sind. Am 20.08.2026 waren es 61 Links auf 25 veröffentlichten Seiten — jeder
  # Google-Besucher, der auf eine Empfehlung klickte, landete auf 404. Neue tote Links entstehen
  # bei JEDEM Draft-Lauf (keine-lieferanten-ref, Dubletten, Sperr-Tags), ohne dass die Texte
  # davon erfahren. Meldet nur; das Umhängen braucht eine Entscheidung.
  # BILD QUADRATISCH AUFFÜLLEN, einmal täglich: 618 aktive Produkte tragen `bild-zu-klein`,
  # weil kein Bild 500×500 auf BEIDEN Kanten erreicht. Bei 293 davon ist die LÄNGERE Kante
  # längst ≥ 500 (633×497 — drei Pixel zu wenig). Der Lauf ergänzt an den kurzen Seiten Rand
  # in der gemessenen Randfarbe des Bildes; das Foto selbst wird nicht gestreckt und nicht
  # hochskaliert. Ist auch die längere Kante < 500, bleibt der Tag stehen — dort hilft nur
  # besseres Quellmaterial, und CJ hat keines (618 Quittungen in _bild_gross_cj.txt).
  BQ=/tmp/bild_quadrat.log
  if [ -f "$REPO/automation/bild_quadrat_auffuellen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BQ" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BQ"; then
      touch "$BQ"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && CAP=60 setsid bash -c "exec 9>/tmp/lock_bild_quadrat_auffuellen.lock; flock -n 9 || exit 0; exec python3 automation/bild_quadrat_auffuellen.py" >> "$BQ" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bild-quadrat gestartet"
    fi
  fi
  # 🖼️ BILD-DUBLETTEN, einmal täglich. Anlass: Betreiber-Screenshot vom 27.08.2026 —
  # zwei Armbaender nebeneinander auf der Startseite, gleicher Preis, GLEICHES FOTO, zwei
  # Produkte. Titel-, SKU- und Bild-URL-Vergleich sehen das alle nicht; der BILDINHALT schon.
  # HASHCAP begrenzt die Downloads je Lauf — der Ledger waechst ueber die Tage in den
  # Katalog hinein, statt 46'000 Bilder auf einmal zu ziehen.
  # 🏷️ WAHLVERSPRECHEN, einmal täglich (nur melden). 135 von 800 geprüften Neuimporten
  # versprechen im Text eine Auswahl, die das Produkt nicht hat — die Kundin sucht die
  # Grössen-/Farbwahl, findet keine und geht. Betrifft auch die Seite mit dem meisten
  # Suchtraffic (Rizinusöl-Wickel-Set, 36 von 147 Suchsitzungen im Monat).
  WV=/tmp/wahlversprechen.log
  if [ -f "$REPO/automation/wahlversprechen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$WV" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$WV" || still_gestorben "$WV"; then
      touch "$WV"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # ⚠️ MIT FIX=1, aber bewusst eng: Der Lauf fasst NUR reine Absaetze und eindeutige
      # Listenpunkte an, nie einen Absatz mit Auszeichnung, und schreibt jede Streichung ins
      # Ledger. Erste Charge am 27.08.: 500 geprueft, 89 gemeldet, 28 bereinigt — die uebrigen
      # 61 tragen eine zweite Aussage und bleiben fuer eine Hand liegen.
      # ⚠️ 04.09.2026: ARBEITSLISTE statt Katalog-Durchlauf. Der Cursor-Weg blaettert 6'000
      # Produkte durch, um die Treffer zu finden, die der Klassen-Vollscan laengst kennt —
      # live gemessen sind es 1'337. Die Liste ist die Quelle; ohne sie bleibt der Cursor-Weg
      # als Netz (das Werkzeug faellt bei LISTE='' von selbst darauf zurueck).
      WVL="$REPO/dropship/_klassen/auswahl-versprechen-bei-einer-variante.txt"
      [ -s "$WVL" ] || WVL=""
      # ⚠️ 05.09.2026: DIE UMLEITUNG GEHOERT HINTER DAS SCHLOSS. Die Shell richtet Umleitungen
      # VOR dem Kommando ein. Gemessen, nicht angenommen — und der Unterschied ist genau EIN
      # Zeichen: Mit `>>` bleibt das Log unberuehrt (ein Oeffnen im Anhaengemodus aendert die
      # mtime nicht, nur ein Schreiben tut das). Mit `>` wird es beim Scheitern des Schlosses
      # GELEERT und traegt die aktuelle Zeit. Wo ein 24-Stunden-Tor auf dieser mtime sitzt,
      # markiert sich ein blockierter Waechter damit selbst als «heute gelaufen» — und der
      # Bericht des letzten echten Laufs ist weg. Betroffen waren `artikelnummer_entfernen`
      # und `produkttexte_du_form`; beide standen hinter einem Dauerlaeufer, der das geteilte
      # Schloss stundenlang haelt. Hier ist die Umleitung nur zur Einheitlichkeit nachgezogen.
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_produkttext.lock; flock -n 9 || exit 0; exec >> \"$WV\" 2>&1; \
           CAP=6000 FIX=1 LISTE=\"$WVL\" exec python3 automation/wahlversprechen.py" 9>&- & )
      # ⚠️ 15.09.2026: Hier stand nur «geprüft» — unabhaengig davon, was der Lauf tat.
      # Der Waechter brach seit dem 09.09. bei JEDEM Lauf sofort mit AttributeError ab
      # (m.start() vor dem `if m`, dazu BESCHREIBEND erst 90 Zeilen spaeter definiert), und
      # sechs Tage lang meldete diese Zeile trotzdem Vollzug. Der Lauf ist abgekoppelt, sein
      # Ergebnis ist hier also noch nicht bekannt — gepruef wird deshalb das Log des VORIGEN
      # Laufs. Ein Absturz wird damit spaetestens im naechsten Zyklus sichtbar statt nie.
      if [ -s "$WV" ] && tail -n 25 "$WV" | grep -q "Traceback\|Error:"; then
        echo "$(date -u +%H:%M) ⚠️ wahlversprechen: letzter Lauf endete mit Fehler ($WV)"
      else
        echo "$(date -u +%H:%M) wahlversprechen gestartet"
      fi
    fi
  fi
  # 🛍️ DSERS (29.12.2026): Artikel, die über die App DSers (AliExpress) in den Shop kommen, kennt kein anderer Automat. Stündlich: neue erkennen (Verzeichnis
  # dropship/_dsers_artikel.tsv, schützt vor ohne_lieferantenref_guard), nur Lagerware verkaufen, Einkaufspreis als Streichpreis weg, Verlustpreise heben,
  # ausverkauft → Entwurf und zurück. Was von Hand fehlt, steht in /tmp/dsers_stand.txt und erscheint im Keepalive. Ablauf: dropship/dsers/LIESMICH.md
  DS=/tmp/dsers_pflege.log
  if [ -f "$REPO/automation/dsers_pflege.py" ] && [ $(( $(date +%s) - $(stat -c %Y "$DS" 2>/dev/null || echo 0) )) -gt 3300 ]; then
    touch "$DS"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_dsers.lock; flock -n 9 || exit 0; exec >> \"$DS\" 2>&1; echo \"START \$(date -u +%FT%TZ)\"; SCHARF=1 timeout 300 python3 automation/dsers_pflege.py" 9>&- & )
    if tail -n 6 "$DS" 2>/dev/null | grep -q "Traceback\|FEHLER\|abweichend"; then echo "$(date -u +%H:%M) ⚠️ dsers: letzter Lauf mit Fehler ($DS)"; else echo "$(date -u +%H:%M) dsers gestartet"; fi
  fi
  # 📦 WAS KOMMT AN? (29.12.2026): Artikel ohne Auswahl, deren Bilder mehrere Farben zeigen — geliefert.py fragt CJ, welche EINE Ausführung geschickt
  # wird (dropship/_geliefert.tsv, 10 Punkte je Artikel, idempotent), und schreibt sie als Feld «geliefert» in die offenen ChatGPT-Pakete, damit das
  # Hauptbild die gelieferte Farbe zeigt. Stündlich höchstens 60 gemeldete + 240 aus den Paketen; ist alles gemessen, kostet der Lauf keine Punkte.
  GL=/tmp/geliefert.log
  if [ -f "$REPO/automation/geliefert.py" ] && [ $(( $(date +%s) - $(stat -c %Y "$GL" 2>/dev/null || echo 0) )) -gt 3300 ]; then
    touch "$GL"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_geliefert.lock; flock -n 9 || exit 0; exec >> \"$GL\" 2>&1; echo \"START \$(date -u +%FT%TZ)\"; \
        timeout 900 python3 automation/geliefert.py --messen dropship/_klassen/auswahl-gemeldet.txt 60 | tail -1; \
        timeout 2400 python3 automation/geliefert.py --messen pakete 240 | tail -1; \
        timeout 600 python3 automation/geliefert.py --pakete | tail -1" 9>&- & )
    if tail -n 8 "$GL" 2>/dev/null | grep -q "Traceback\|Error"; then echo "$(date -u +%H:%M) ⚠️ geliefert: letzter Lauf mit Fehler ($GL)"; else echo "$(date -u +%H:%M) geliefert gestartet"; fi
  fi
  # 🎯 BILD JE AUSFÜHRUNG (31.12.2026): Gemessen zeigten rund 4'300 aktive Artikel bei der Farb- oder Modellwahl kein eigenes Bild, 914 trugen vorn ein Bild
  # von Ware, die niemand schickt. EIN Export (kostet keine Abfragepunkte) für zwei Läufe: variantenbild_galerie.py verknüpft Ausführungen mit Bildern,
  # die schon in der Galerie liegen (Beleg: Dateiname beim Lieferanten je SKU); titelbild_ausfuehrung.py stellt das Bild der gelieferten Ware nach vorn.
  # Davor: variantenbild_nachladen.py holt Bilder, die in der Galerie fehlen («Rosa» zeigte den gelben Schirm: 302 Artikel mit verschiedenen Farben auf einem Bild),
  # farbname_bild_wache.py misst bei Neuware, ob die Farbe im Bild zum Namen passt (vertauschte Lieferantenbilder), und schreibt Verdachtsfälle auf eine Liste.
  # gleichfoto_wache.py nimmt bei Neuware Bilder weg, auf denen nur der Farbname aufgedruckt ist («Weiss» zeigte das schwarze Shirt, 31.12.2026).
  # Alle führen ein Ledger. Nach «FERTIG BILD-JE» 20 Stunden Ruhe, nach einem Abbruch (Container-Neustart) schon nach einer Stunde weiter.
  BJ=/tmp/bild_je_ausfuehrung.log; BJA=$(( $(date +%s) - $(stat -c %Y "$BJ" 2>/dev/null || echo 0) ))
  if [ -f "$REPO/automation/variantenbild_galerie.py" ] && { [ "$BJA" -gt 72000 ] || { [ "$BJA" -gt 3300 ] && ! tail -n 2 "$BJ" 2>/dev/null | grep -q "^FERTIG BILD-JE"; }; } \
     && ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2 ~ /variantenbild_(galerie|nachladen)\.py$/ {n++} END {exit(n?0:1)}'; then
    touch "$BJ"
    ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_bild_je.lock; flock -n 9 || exit 0; exec >> \"$BJ\" 2>&1; echo \"START \$(date -u +%FT%TZ)\"; E=/tmp/bild_je_ausfuehrung.jsonl; \
        if [ ! -s \$E ] || [ \$(( \$(date +%s) - \$(stat -c %Y \$E) )) -gt 43200 ]; then timeout 1800 python3 automation/variantenbild_galerie.py --nur-export \$E.teil && mv \$E.teil \$E || exit 0; fi; \
        SCHARF=1 WORKER=4 timeout 5400 python3 automation/variantenbild_nachladen.py --export \$E --cap 800; timeout 1500 python3 automation/farbname_bild_wache.py --neu 3; \
        [ -s /tmp/farbname_bild_neu.jsonl ] && timeout 900 python3 automation/gleichfoto_wache.py --export /tmp/farbname_bild_neu.jsonl && SCHARF=1 timeout 900 python3 automation/gleichfoto_wache.py --aufraeumen; \
        SCHARF=1 WORKER=4 timeout 9000 python3 automation/variantenbild_galerie.py --export \$E --cap 1500 && SCHARF=1 timeout 5400 python3 automation/titelbild_ausfuehrung.py --export \$E && echo \"FERTIG BILD-JE \$(date -u +%FT%TZ)\"" 9>&- & )
    if tail -n 8 "$BJ" 2>/dev/null | grep -q "Traceback\|Error"; then echo "$(date -u +%H:%M) ⚠️ bild_je_ausfuehrung: letzter Lauf mit Fehler ($BJ)"; else echo "$(date -u +%H:%M) bild_je_ausfuehrung gestartet"; fi
  fi
  # 🎨 AUSWAHL NACHRÜSTEN (08.10.2026, Betreiber am «Adventskalender Geschenkbox»: «rot oder pink auswahl, checke das auch bei
  # anderen produkten»). Die Klassenliste oben (5'511 aktive mit EINER Variante, deren Text eine Wahl verspricht — seit heute
  # auch nackte Farbnamen «in Rot oder Pink erhältlich») wird bei CJ nachgemessen (auswahl_fehlt_messen, idempotent, ~1'200/h
  # über cj_takt) und, wo CJ die Varianten führt, zur echten Auswahl umgebaut (auswahl_nachruesten: exakte CJ-SKU je Variante,
  # eigenes Bild — fehlende werden seit dem Grow-Plan nachgeladen —, Preis nie tiefer, Rücklesen + Rückbau, Abbruch beim ersten
  # Schreibfehler). Stündlich versucht (flock), damit der lange Messlauf über die Container-Neustarts kommt.
  # 08.10.2026 20:00 (ganzer Katalog): bis zu drei Optionen (Farbe × Grösse …), Stecker → EU, Reste per KI + Zweitprüfer;
  # CAP 150/h, MANUELL- und Fehlerfälle werden gemerkt (dropship/_auswahl_manuell.tsv, _auswahl_fehler.tsv) und übersprungen.
  # Notbremse: Datei dropship/_auswahl_scharf_aus anlegen → nur noch messen.
  # 09.10.2026 (Verbesserungsrunde): Die Klassenliste fängt NEUIMPORTE nie — der Importer baut Varianten nur für Mode-Gruppen
  # (`buildFashion` nur bei grp.fashion) und macht den Text jeder Ein-Varianten-Ware wahlSicher, also verspricht er keine
  # Wahl mehr. 320/452 aktive Neuimporte (24 h) hatten eine Variante. Darum misst der zweite Lauf jede aktive Ein-Varianten-
  # CJ-Ware der letzten 3 Tage (idempotent über _auswahl_fehlt.jsonl); der Nachrüster baut, wo CJ mehrere Varianten führt.
  # 09.10.2026 21:15 («verbessere mehr»): ZUERST die besuchten Seiten (90 T, auswahl_besucht_liste.py, täglich neu) — 812 aktive
  # Ein-Varianten-CJ-Seiten mit 1'036 Sitzungen, 16 gemessen; der Nachrüster nimmt sie per VORRANG vor allen anderen.
  # 29.12.2026: Beim Bildvergleich gemeldete Artikel (Bilder zeigen mehrere Ausführungen, Auswahl fehlt) stehen in
  # dropship/_klassen/auswahl-gemeldet.txt (schreibt codex_lieferung.py --holen) und werden vor der Klassenliste gemessen.
  AN=/tmp/auswahl_nachruesten.log
  if [ -f "$REPO/automation/auswahl_nachruesten.py" ] && [ -s "$REPO/dropship/_klassen/auswahl-versprechen-bei-einer-variante.txt" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$AN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 3300 ]; then
      touch "$AN"
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_auswahl.lock; flock -n 9 || exit 0; exec >> \"$AN\" 2>&1; \
          echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
          BL=dropship/_klassen/auswahl-besuchte-seiten.txt; \
          if [ ! -s \$BL ] || [ \$(( \$(date +%s) - \$(stat -c %Y \$BL) )) -gt 72000 ]; then \
            timeout 300 python3 automation/auswahl_besucht_liste.py 2>&1 | tail -1; fi; \
          LISTE=\$BL MIN_BILDER=1 LIMIT=1500 BERICHT=dropship/AUSWAHL-FEHLT-BESUCHT.md \
            timeout 900 python3 automation/auswahl_fehlt_messen.py 2>&1 | tail -2; \
          if [ -s dropship/_klassen/auswahl-gemeldet.txt ]; then LISTE=dropship/_klassen/auswahl-gemeldet.txt MIN_BILDER=1 LIMIT=2000 BERICHT=dropship/AUSWAHL-FEHLT-GEMELDET.md \
            timeout 900 python3 automation/auswahl_fehlt_messen.py 2>&1 | tail -2; fi; \
          LISTE=dropship/_klassen/auswahl-versprechen-bei-einer-variante.txt MIN_BILDER=1 LIMIT=6000 \
            timeout 1800 python3 automation/auswahl_fehlt_messen.py 2>&1 | tail -2; \
          QUERY=\"status:active AND created_at:>=\$(date -u -d '3 days ago' +%F)\" MIN_BILDER=1 LIMIT=1500 \
            BERICHT=dropship/AUSWAHL-FEHLT-NEUIMPORTE.md timeout 1200 python3 automation/auswahl_fehlt_messen.py 2>&1 | tail -2; \
          if [ -e dropship/_auswahl_scharf_aus ]; then echo 'SCHARF aus (dropship/_auswahl_scharf_aus)'; exit 0; fi; \
          if ! timeout 120 python3 automation/auswahl_werte.py --selbsttest > /tmp/auswahl_werte_selbsttest.log 2>&1; then \
            echo '  ⛔ auswahl_werte Selbsttest rot (KI-Prüfung/Kanarien, /tmp/auswahl_werte_selbsttest.log) — kein SCHARF-Lauf'; exit 0; fi; \
          VORRANG=dropship/_klassen/auswahl-besuchte-seiten.txt SCHARF=1 CAP=150 MAX_FEHLER=3 ZEIT_S=1200 timeout 2400 python3 automation/auswahl_nachruesten.py 2>&1 | grep -E '^(FERTIG|PAUSE|Abbruch|  ⛔|  ✅)' | tail -200; \
          SCHARF=1 timeout 600 python3 automation/auswahl_fehlt_messen.py --markieren 2>&1 | tail -1" 9>&- & )
      if [ -s "$AN" ] && tail -n 30 "$AN" | grep -q "Traceback\|⛔"; then
        echo "$(date -u +%H:%M) ⚠️ auswahl_nachruesten: letzter Lauf mit Fehler ($AN)"
      else
        echo "$(date -u +%H:%M) auswahl messen+nachrüsten gestartet"
      fi
    fi
  fi
  # 🔪 KEINE KLINGE IM VERKAUF, DIE KEIN LIEFERANT LIEFERN KANN (16.09.2026, #1017).
  # CJ schickte ein bezahltes Damast-Taschenmesser aus Shanghai zurueck: verbotener
  # Artikel, keine Linie in die Schweiz. Derselbe Kunde hatte dieselbe Ware schon am
  # 03.09. bestellt (#1016) — zweimal dieselbe Ursache, zweimal Geld zurueck.
  # Der Befund, der diesen Waechter noetig macht: `cj_versand_ch_sichtbar.py` hatte
  # bereits am 03./04.09. fuer 535 Handles «KEINE CH-Option → DRAFT» protokolliert, und
  # am 16.09. standen 95 davon immer noch im Verkauf. Ein Urteil, das niemand
  # vollstreckt, ist keine Sicherung — diese Zeile vollstreckt es taeglich.
  # FIX=1 ist hier richtig: die Ware kann nicht ausgeliefert werden, jeder Tag im
  # Verkauf ist eine Geisterbestellung in Wartestellung. Gedraftet wird, nie geloescht.
  # 27.09.2026 (#1019): Beworbene CJ-Ware täglich auf «bei CJ ausgelistet» nachprüfen. cj_verfuegbarkeit.py prüft jedes
  # Produkt nur EINMAL — der Halloween-Schaukelgeist war beim Import lieferbar, wurde später ausgelistet und am 27.09.
  # verkauft. Ausgelistet → DRAFT + cj-entfernt (tagsAdd). Braucht /tmp/_cjtok (Keepalive schreibt es); ohne Token
  # Exit 2 «KEIN Urteil» statt «0 ausgelistet».
  CAW=/tmp/cj_ausgelistet_sichtbar.log
  if [ -f "$REPO/automation/cj_ausgelistet_sichtbar.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$CAW" 2>/dev/null || echo 0) ))
    # 28.09.2026 (Betreiber «1019 sachen nicht mehr solche passieren»): Stufe A = alles Sichtbare (777: Kollektionen ganz,
    # besuchte Seiten 90 T, Social-Warteschlangen, Kunden-Lieblinge) täglich; Stufe B = übriger CJ-Bestand (46'224) rollierend,
    # 1500/Lauf, jedes Produkt spätestens alle 30 T. Ledger dropship/_cj_nachpruefung.tsv macht jeden Lauf neustartfest —
    # darum auch still_gestorben (Container ~stündlich neu, ein Lauf dauert ~45 min; FERTIG-Zeile ist unbedingt).
    # 21.10.2026 (Spähtrupp W1, gemessen): der Lauf dauert länger als ein Container lebt (Median 14,5 min) und wurde nur 3×/Tag nachgeholt —
    # Stufe A lief an 5 von 24 Tagen komplett, der Rest-Bestand war zu 6,8 % in 30 T geprüft. Jetzt zusätzlich: Start bei JEDEM Tick, solange das
    # Tagesziel (Stufe A + 1500 Rest, aus dem Ledger) nicht erreicht ist und der CJ-Eimer nicht eben leer war (cj_nachpruefung_netz.py --noetig;
    # nur wenn kein Lauf gerade das Schloss hält, sonst zählt der Starts-Zähler Leerstarts mit).
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$CAW" || still_gestorben "$CAW" \
       || { flock -n /tmp/lock_cj_ausgelistet.lock true && python3 "$REPO/automation/cj_nachpruefung_netz.py" --noetig >/dev/null 2>&1; }; then
      touch "$CAW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_cj_ausgelistet.lock; flock -n 9 || exit 0; exec >> \"$CAW\" 2>&1; \
           ROLLEN=300 exec python3 automation/cj_ausgelistet_sichtbar.py" 9>&- & )   # 27.11.: Stufe B 1500 → 300 (7'015 Prüfungen seit 24.11., 8 «weg» = 0,11 %; 1'003 von 7'843 CJ-Aufrufen)
    fi
  fi
  KLW=/tmp/klinge_ch_wache.log
  if [ -f "$REPO/automation/klinge_ch_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KLW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$KLW" || still_gestorben "$KLW"; then   # 14.10.: START/FERTIG im Skript
      KLW_VORIG=$(letzter_lauf "$KLW")   # 02.12.: Block des VORIGEN Laufs lesen, BEVOR der neue seine START-Marke schreibt
      touch "$KLW"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # Umleitung hinter dem Schloss und mit `>>` — siehe wahlversprechen oben.
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_klinge_ch.lock; flock -n 9 || exit 0; exec >> \"$KLW\" 2>&1; \
           FIX=1 exec python3 automation/klinge_ch_wache.py" 9>&- & )
      # Ergebnis des VORIGEN Laufs melden, nicht den Start (Lehre 15.09.). Die Wache
      # meldet «unklar» statt Ruhe, wenn sie ihre Quelle nicht lesen kann — das ist
      # der Zustand, der hier sichtbar werden MUSS.
      if [ -s "$KLW" ] && printf '%s\n' "$KLW_VORIG" | grep -q "Traceback\|Error:\|unklar"; then   # 02.12.: nur der VORIGE Lauf (vor dem Start gelesen) — «tail -n 25» zog eine 5 Tage alte unklar-Zeile (Fehlalarm 08:00)
        echo "$(date -u +%H:%M) ⚠️ Klingen-Wache: letzter Lauf unklar ($KLW)"
      elif [ -s "$KLW" ]; then
        echo "$(date -u +%H:%M) $(grep 'KLINGEN-WACHE' "$KLW" | tail -n 1)"
      else
        echo "$(date -u +%H:%M) Klingen-Wache gestartet (erster Lauf)"
      fi
    fi
  fi
  # 07.12.2026: Einzel-Akku-Wache (UN3480, Regel lib/akku_einzeln.mjs). Gemessen: 26 aktive Einzel-Akkus trotz der Regel vom 24.11. (die Regel griff nur bei Namen, die mit dem Lithium-Wort beginnen,
  # und cj_sku_import kannte sie nicht). Täglich: bestätigte Handles + «aktiv trotz Sperr-Tag» (Ping-Pong) draften (FIX=1), neue Titel-Verdächtige nur MELDEN (dropship/AKKU-EINZELN.md).
  # Kein Kindprozess im Skript; nach dem Klingen-Lauf (gleicher Voll-Export, 2 h Zwischenspeicher) und nie neben ihm (flock-Probe), sonst kollidieren zwei Bulk-Exporte.
  AKW=/tmp/akku_einzeln_wache.log
  if [ -f "$REPO/automation/akku_einzeln_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$AKW" 2>/dev/null || echo 0) ))
    # flock-Probe ZUERST: absturz_nachholen() zählt einen Versuch hoch — bei besetztem Schloss ginge er verloren (Prüfung 07.12.2026)
    if flock -n /tmp/lock_klinge_ch.lock true && { [ "$ALTER" -gt 86400 ] || absturz_nachholen "$AKW" || still_gestorben "$AKW"; }; then
      AKW_VORIG=$(letzter_lauf "$AKW")
      touch "$AKW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_akku_einzeln.lock; flock -n 9 || exit 0; exec >> \"$AKW\" 2>&1; \
           FIX=1 exec python3 automation/akku_einzeln_wache.py" 9>&- & )
      if [ -s "$AKW" ] && printf '%s\n' "$AKW_VORIG" | grep -q "Traceback\|Error:\|unklar"; then
        echo "$(date -u +%H:%M) ⚠️ Einzel-Akku-Wache: letzter Lauf unklar ($AKW)"
      elif printf '%s\n' "$AKW_VORIG" | grep -q "AKKU-EINZELN:"; then
        AKW_Z=$(printf '%s\n' "$AKW_VORIG" | grep "AKKU-EINZELN:" | tail -n 1)
        # still, solange nichts offen und nichts unklar ist (maschinenlesbar: OFFEN=n UNKLAR=n am Zeilenanfang); die alte Zeichenkette passte nie (die Kategorie-Zahl stand dazwischen)
        if ! printf '%s\n' "$AKW_Z" | grep -q "OFFEN=0 UNKLAR=0 "; then echo "$(date -u +%H:%M) $AKW_Z"; fi
      fi
    fi
  fi
  # 30.11.2026: Saisonware mit hartem Datum (Adventskalender, CJ-Direktversand 10–20 WT) täglich aus dem Verkauf, solange die Lieferfrist den Anlass verfehlt.
  # Betreiber bestätigte die Klasse («Ja, alle 21 auf DRAFT»); Obergrenze 40/Lauf, Manifest dropship/saison-ware/manifest.jsonl, Rückweg --zurueck advent.
  SWW=/tmp/saison_ware_wache.log
  if [ -f "$REPO/automation/saison_ware_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SWW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$SWW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_saison_ware.lock; flock -n 9 || exit 0; exec >> \"$SWW\" 2>&1; \
           exec python3 automation/saison_ware_wache.py --live" 9>&- & )
    fi
    # 02.12.: Lauf-Block (START/FERTIG) statt tail-Fenster; Ergebniszeile nur EINMAL je Lauf — bisher wiederholte jeder Tick die letzte Zeile (22× gemessen)
    SWB=$(letzter_lauf "$SWW")
    if printf '%s\n' "$SWB" | grep -q "unklar"; then
      echo "$(date -u +%H:%M) ⚠️ Saison-Ware-Wache: letzter Lauf unklar ($SWW)"
    else
      SWM=$(printf '%s\n' "$SWB" | grep -a "SAISON-WARE:" | tail -n 1)
      SWK="$(grep -ac '^START ' "$SWW" 2>/dev/null) $(grep -ac 'SAISON-WARE:' "$SWW" 2>/dev/null)"
      if [ -n "$SWM" ] && [ "$SWK" != "$(cat /tmp/_saison_ware_gemeldet 2>/dev/null)" ]; then
        echo "$SWK" > /tmp/_saison_ware_gemeldet
        echo "$(date -u +%H:%M) $SWM"
      fi
    fi
  fi
  # 02.12.2026: «GPS» im Titel nur mit Beleg + Elektroreizgeräte für Hunde (TSchV Art. 76 Abs. 2) — täglich. Anlass: 7 Bluetooth-/Find-My-Halsbänder als «GPS-Halsband»,
  # «Elektronische Hundezaun-Anlage» und ein Funkzaun-Empfänger als «GPS-Halsband mit Sender» (alle am 02.12. korrigiert: automation/gps_ehrlich_0212.py).
  # FIX=1 draftet NUR die harten Elektroreiz-Treffer (höchstens 5 je Lauf, Tag compliance-elektroreiz-ch, reversibel); FALSCH-Treffer werden gemeldet, nicht geschrieben.
  # Gemeldet wird das Ergebnis des VORIGEN Laufs (vor dem Start gelesen), nur bei ⚠️ / «unklar».
  GTW=/tmp/gps_titel_wache.log
  if [ -f "$REPO/automation/gps_titel_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GTW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GTW" || still_gestorben "$GTW"; then
      GTW_VORIG=$(letzter_lauf "$GTW" | grep -a "GPS-TITEL:" | tail -n 1)
      touch "$GTW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_gps_titel.lock; flock -n 9 || exit 0; exec >> \"$GTW\" 2>&1; \
           FIX=1 exec python3 automation/gps_titel_wache.py" 9>&- & )
      if printf '%s\n' "$GTW_VORIG" | grep -q "unklar\|⚠️"; then
        echo "$(date -u +%H:%M) $GTW_VORIG"
      fi
    fi
  fi
  # 02.12.2026: SHOP-SIGNALE (Erfüllung ≤ 96 h, Tracking, Zustellung, nicht erstattet, nicht storniert) + Fristzähler der offenen Bestellungen. Shopify zeigt die Zahlen
  # nur bei «Critical»; der Shop-Autopilot (CHF 162/Monat) bringt mehr Bestellungen. Stündlich gerechnet (der Rest-Zähler läuft), gemeldet einmal je UTC-Tag oder sofort
  # bei ⚠️ (offene Bestellung mit Rest < 24 h, «nicht storniert» < 90 %). Nur lesen, kein Push. Eichung: shop_signale.py --eichung (26.11. 23:30 = 15/26 24/26 1/26 27/33 32/33).
  SSG=/tmp/shop_signale.log
  if [ -f "$REPO/automation/shop_signale.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SSG" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 3600 ]; then
      touch "$SSG"
      SSZ=$(cd "$REPO" && timeout 120 python3 automation/shop_signale.py 2>&1 | grep -a "SHOP-SIGNALE:" | tail -n 1)
      printf '%s\n' "$(date -u +%FT%TZ) ${SSZ:-SHOP-SIGNALE: unklar — keine Ausgabe}" >> "$SSG"
      if printf '%s' "${SSZ:-unklar}" | grep -q "⚠️\|unklar" || [ "$(date -u +%F)" != "$(cat /tmp/_shop_signale_tag 2>/dev/null)" ]; then
        date -u +%F > /tmp/_shop_signale_tag
        echo "$(date -u +%H:%M) ${SSZ:-SHOP-SIGNALE: unklar — keine Ausgabe}"
      fi
    fi
  fi
  # 02.12.2026: KASSE-KONFIG — jede unbekannte Änderung an Apps (neue App, geänderte Rechte), am veröffentlichten Checkout-Profil, an Zahlarten-/Versand-Anpassungen,
  # Funktionen, Script-Tags, Pflicht-Login, Wallets. Anlass: 34 Apps (u. a. «SMART Checkout Rules» mit Zahlarten-/Versand-Rechten, im Gedächtnis unbekannt) und eine
  # Konfigurationsänderung am 02.11. 23:19 UTC ohne Eintrag. Täglich, nur lesen; gemeldet nur bei ⚠️ / «unklar» / Erststand. Basis dropship/_kasse_konfig_stand.json,
  # Quittung: python3 automation/kasse_konfig_wache.py --quittieren.
  KKW=/tmp/kasse_konfig_wache.log
  if [ -f "$REPO/automation/kasse_konfig_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KKW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ]; then
      touch "$KKW"
      KKZ=$(cd "$REPO" && timeout 120 python3 automation/kasse_konfig_wache.py 2>&1 | grep -a "KASSE-KONFIG:" | tail -n 1)
      printf '%s\n' "$(date -u +%FT%TZ) ${KKZ:-KASSE-KONFIG: unklar — keine Ausgabe}" >> "$KKW"
      if printf '%s' "${KKZ:-unklar}" | grep -q "⚠️\|unklar\|Erststand"; then
        echo "$(date -u +%H:%M) ${KKZ:-KASSE-KONFIG: unklar — keine Ausgabe}"
      fi
    fi
  fi
  # 02.12.2026: Geschenkkarte in der Ankündigungsleiste — das einzige Produkt, das vor Weihnachten noch rechtzeitig ankommt (CJ-Direktversand 10–20 WT);
  # gemessen: auf der Startseite stand «Geschenkkarte» 0×. Täglich idempotent: fehlt der Block (ein anderes Skript überschrieb header-group.json),
  # setzt der Lauf ihn wieder. Aus-Marke dropship/_geschenkkarte_leiste_aus.txt (legt --zurueck an) schaltet das ab. Gemeldet wird das Ergebnis des
  # VORIGEN Laufs (vor dem Start gelesen), nur bei ⚠️ / «gesetzt» / «unklar».
  GKL=/tmp/geschenkkarte_leiste.log
  if [ -f "$REPO/automation/geschenkkarte_leiste_0212.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GKL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GKL" || still_gestorben "$GKL"; then
      GKL_VORIG=$(letzter_lauf "$GKL" | grep -a "GESCHENKKARTE-LEISTE:" | tail -n 1)
      touch "$GKL"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_geschenkkarte_leiste.lock; flock -n 9 || exit 0; exec >> \"$GKL\" 2>&1; \
           SCHARF=1 exec timeout 300 python3 automation/geschenkkarte_leiste_0212.py" 9>&- & )
      case "$GKL_VORIG" in
        *"⚠️"*|*gesetzt*|*unklar*) echo "$(date -u +%H:%M) $GKL_VORIG" ;;
      esac
    fi
  fi
  # 02.12.2026: BESTELL-MARGE — was bleibt WIRKLICH von jeder Bestellung (Betreiber «checke wieder kosten preis und lieferung nicht das ich minus mache»):
  # echte Shopify-Einnahme und -Gebühren gegen die CJ-Rechnung (Ware + Fracht) der letzten 40 Bestellungen; ⚠️ bei Minus einer regulären Bestellung der
  # letzten 14 Tage ODER wenn der Shop-Einkaufspreis (unitCost, Grundlage aller Preis-Wächter) unter 95 % der CJ-Rechnung liegt. Täglich; gemeldet wird die
  # Zeile des VORIGEN Laufs (vor dem Start gelesen). Name «bestell…» = frei am CJ-Takt (cj_takt.IMMER_FREI), höchstens 4 CJ-Aufrufe je Lauf.
  BMW=/tmp/bestell_marge.log
  if [ -f "$REPO/automation/bestell_marge_wahrheit.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BMW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BMW" || still_gestorben "$BMW"; then
      BMW_VORIG=$(letzter_lauf "$BMW" | grep -a "BESTELL-MARGE:" | tail -n 1)
      touch "$BMW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_bestell_marge.lock; flock -n 9 || exit 0; exec >> \"$BMW\" 2>&1; \
           exec timeout 300 python3 automation/bestell_marge_wahrheit.py --zeile" 9>&- & )
      [ -n "$BMW_VORIG" ] && echo "$(date -u +%H:%M) $BMW_VORIG"
    fi
  fi
  # 02.12.2026: QUELLEN — woher kommen die Menschen (Schweiz), wer kauft, bricht eine Quelle ein? (Betreiber «push kundensuche und verkauf»).
  # Gemessen: ChatGPT = 55 % der echten Schweizer Sitzungen und 10 von 31 Bestellungen; bisher wurde nur auf tote Landeseiten geprüft, nie auf MENGE.
  # Täglich, nur lesen (3 ShopifyQL + 1 Bestellabfrage); ⚠️ wenn ChatGPT/Google/alle in 7 T unter die Hälfte ihres Wochenschnitts fallen.
  # Gemeldet wird die Zeile des VORIGEN Laufs (vor dem Start gelesen); Verlauf in dropship/_quellen_verlauf.jsonl.
  QZL=/tmp/quellen_zeile.log
  if [ -f "$REPO/automation/quellen_zeile.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$QZL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$QZL" || still_gestorben "$QZL"; then
      QZL_VORIG=$(letzter_lauf "$QZL" | grep -a "QUELLEN" | tail -n 1)
      touch "$QZL"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_quellen_zeile.lock; flock -n 9 || exit 0; exec >> \"$QZL\" 2>&1; \
           exec timeout 300 python3 automation/quellen_zeile.py --zeile" 9>&- & )
      [ -n "$QZL_VORIG" ] && echo "$(date -u +%H:%M) $QZL_VORIG"
    fi
  fi
  # 02.12.2026: KOLLEKTION-GEWICHT — Luft der grossen Kollektionsseiten bis zur Googlebot-Grenze (2 MiB). Das Menü (≈ 557 KB, 1'477 Links) steht auf JEDER Seite
  # und wächst mit jedem Kategorie-Bau; gemessen: elektronik-technik Fussleiste ab Byte 1.82 M (Luft 281 KB ≈ 178 weitere Menüeinträge). ⚠️ ab Fussleiste > 1.95 M.
  # Täglich, nur lesen (4 curl mit 6 s Pause). Gemeldet wird die Zeile des VORIGEN Laufs; Verlauf in dropship/_kollektion_gewicht.tsv.
  KGW=/tmp/kollektion_gewicht.log
  if [ -f "$REPO/automation/kollektion_gewicht.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KGW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$KGW" || still_gestorben "$KGW"; then
      KGW_VORIG=$(letzter_lauf "$KGW" | grep -a "KOLLEKTION-GEWICHT" | tail -n 1)
      touch "$KGW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_kollektion_gewicht.lock; flock -n 9 || exit 0; exec >> \"$KGW\" 2>&1; \
           exec timeout 300 python3 automation/kollektion_gewicht.py" 9>&- & )
      [ -n "$KGW_VORIG" ] && echo "$(date -u +%H:%M) $KGW_VORIG"
    fi
  fi
  # 02.12.2026: DATEI-GEWICHT — keine Datei in git darf die GitHub-Grenze (100 MiB) erreichen. Anlass: das Preis-Ledger (mindest_stueckgewinn.tsv) war 53,8 MB und wuchs
  # 2,4 MB/h; aufgefallen nur an der Push-Warnung. Beobachtet: Dateien ≥ 20 MiB; ⚠️ ab 80 MiB oder bei Kurs auf 100 MiB in < 3 Tagen (Verlauf dropship/_datei_gewicht.tsv).
  # Alle 6 h, nur lesen (git ls-files + stat). Gemeldet wird die Zeile des VORIGEN Laufs.
  DGW=/tmp/datei_gewicht_wache.log
  if [ -f "$REPO/automation/datei_gewicht_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$DGW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 21600 ] || absturz_nachholen "$DGW" || still_gestorben "$DGW"; then
      DGW_VORIG=$(letzter_lauf "$DGW" | grep -a "DATEI-GEWICHT" | tail -n 1)
      touch "$DGW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_datei_gewicht.lock; flock -n 9 || exit 0; exec >> \"$DGW\" 2>&1; \
           exec timeout 120 python3 automation/datei_gewicht_wache.py" 9>&- & )
      [ -n "$DGW_VORIG" ] && echo "$(date -u +%H:%M) $DGW_VORIG"
    fi
  fi
  # ⭐ JUDGE.ME-DOPPEL-WACHE (14.10.2026): doppelt importierte Lieferanten-Bewertungen ausblenden (curated=spam).
  # Gemessen: 296 Doppel auf 67 Produkten, auf 59 aktiven 277 von 591 Bewertungen Kopien — die Zahl ging als ratingCount an
  # Google. Regel + Eichung im Skriptkopf; Bremsen 8 % / CAP 400 / Kanarienvogel. START/FERTIG → still_gestorben greift.
  JDW=/tmp/judgeme_doppel_wache.log
  if [ -f "$REPO/automation/judgeme_doppel_wache.py" ] && [ -s /tmp/judgeme.env ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$JDW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$JDW" || still_gestorben "$JDW"; then
      touch "$JDW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_judgeme_doppel.lock; flock -n 9 || exit 0; exec >> \"$JDW\" 2>&1; \
           FIX=1 exec timeout 1800 python3 automation/judgeme_doppel_wache.py" 9>&- & )
      if [ -s "$JDW" ] && tail -n 6 "$JDW" | grep -q "unklar\|STOPP"; then
        echo "$(date -u +%H:%M) ⚠️ $(grep 'JUDGEME-DOPPEL' "$JDW" | tail -n 1)"
      elif [ -s "$JDW" ]; then
        echo "$(date -u +%H:%M) $(grep 'JUDGEME-DOPPEL' "$JDW" | tail -n 1)"
      fi
    fi
  fi
  # 🔪 KLINGEN-TOR-KANARIENVOGEL (22.09.2026): taeglich rein lesend, ~2 s — faellt er, laeuft das Ping-Pong wieder.
KLT=/tmp/test_klingen_tor.log
  if [ -f "$REPO/automation/test_klingen_tor.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KLT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$KLT"; then
      ( cd "$REPO" && python3 automation/test_klingen_tor.py --live >> "$KLT" 2>&1 || echo "$(date -u +%F' '%H:%M) KLINGEN-TOR FEHLER (Exit $?)" >> "$KLT" )
    fi
    if [ -s "$KLT" ] && tail -n 30 "$KLT" | grep -q "FEHLER\|Ping-Pong laeuft wieder"; then
      echo "⚠️ KLINGEN-TOR: Kanarienvogel gefallen — tail -30 $KLT"
    fi
  fi

  # 01.12.2026 SOCIAL-FORMAT-WACHE (Betreiber «keine Bild-Beiträge und keine Bild-Storys mehr, nur Videos … sonst legt sie morgen wieder Bild-Beiträge an»;
  # auch gute Karussells / Karussell mit verschiedenen Produkten sind erlaubt). Regel: dropship/_social_formate_aus.txt, Wächter in den Postern, im Autopiloten
  # und im Vorlauf-Planer. DIESE Wache liest den Metricool-Planer (nur lesen, ~2 s, alle 2 h) und meldet jeden Einzelbild-Beitrag / jede Bild-Story, die NACH dem
  # Regel-Zeitpunkt gesendet wird — gleich von wem (Autopilot, Planer, fremde Sitzung, Codex, von Hand). Zeile nur bei ⚠️/unklar; sonst bleibt der Tick still.
  SFW=/tmp/social_format_wache.log
  if [ -f "$REPO/automation/social_format_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SFW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 7200 ] || absturz_nachholen "$SFW"; then
      ( cd "$REPO" && timeout 120 python3 automation/social_format_wache.py >> "$SFW" 2>&1 || echo "SOCIAL-FORMAT: unklar (Exit $?)" >> "$SFW" )
    fi
    if [ -s "$SFW" ] && tail -n 1 "$SFW" | grep -qE "⚠️|unklar"; then
      echo "$(date -u +%H:%M) $(tail -n 1 "$SFW")"
    fi
  fi

  # 20.10.2026: METRICOOL-AMPEL-KANARIENVOGEL — «still: TikTok/YouTube» las die PLANUNGSZEIT (Ledger posted_at) statt der
  # Sendezeit der Vorlauf-Slots (Fehlalarm bei laufendem Posten). Taeglich rein lesend (~10 s); faellt er, kippt die Ampel
  # wieder in Dauer- oder Nie-Alarm. Der Test ueberspringt sich selbst, wenn der Plan keine Slots mehr traegt.
  MKT=/tmp/test_metricool_kanaele.log
  if [ -f "$REPO/automation/test_metricool_kanaele.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$MKT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$MKT"; then
      ( cd "$REPO" && python3 automation/test_metricool_kanaele.py >> "$MKT" 2>&1 || echo "$(date -u +%F' '%H:%M) METRICOOL-AMPEL FEHLER (Exit $?)" >> "$MKT" )
    fi
    if [ -s "$MKT" ] && tail -n 30 "$MKT" | grep -q "FEHLER\|FEHLSCHLAG"; then
      echo "⚠️ METRICOOL-AMPEL: Kanarienvogel gefallen — tail -30 $MKT"
    fi
  fi

  # 20.10.2026: VERKAUF-GEWINN-AMPEL-KANARIENVOGEL — «offen» war die Planlaenge statt des Rests (Fehlalarm «1 angehoben, 1 offen»).
  VGT=/tmp/test_verkauf_gewinn_ampel.log
  if [ -f "$REPO/automation/test_verkauf_gewinn_ampel.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VGT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$VGT"; then
      ( cd "$REPO" && python3 automation/test_verkauf_gewinn_ampel.py >> "$VGT" 2>&1 || echo "$(date -u +%F' '%H:%M) VERKAUF-GEWINN-AMPEL FEHLER (Exit $?)" >> "$VGT" )
    fi
    if [ -s "$VGT" ] && tail -n 30 "$VGT" | grep -q "FEHLER\|FEHLSCHLAG"; then
      echo "⚠️ VERKAUF-GEWINN-AMPEL: Kanarienvogel gefallen — tail -30 $VGT"
    fi
  fi

  # 20.10.2026: FORTURA-ENGINE-KANARIENVOGEL — der Selbsttest (88 Faelle, ohne Netz, ~40 s) sichert Upload-Tor, at-most-once, Storno nach dem Upload,
  # Feed-Plausibilitaet und Werktage-Warnung; faellt er, kann die Engine eine erstattete Bestellung an Fortura schicken oder doppelt bestellen.
  FBT=/tmp/test_fortura_engine.log
  if [ -f "$REPO/automation/fortura_bestell_engine.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$FBT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$FBT"; then
      ( cd "$REPO" && timeout 280 python3 automation/fortura_bestell_engine.py --selbsttest >> "$FBT" 2>&1 || echo "$(date -u +%F' '%H:%M) FORTURA-ENGINE FEHLER (Exit $?)" >> "$FBT" )
    fi
    if [ -s "$FBT" ] && tail -n 40 "$FBT" | grep -q "FEHLER\|FEHL "; then
      echo "⚠️ FORTURA-ENGINE: Kanarienvogel gefallen — tail -40 $FBT"
    fi
  fi

  # 20.10.2026 (Runde 16:25): REEL-KADENZ-KANARIENVOGEL — die Wache las die PLANUNGSZEIT der Ledger-Zeilen (IG/FB 42 h, YouTube 42 h bei
  # laufendem Posten) und loeste «metricool:ID fb:ID» nie auf; jetzt liefert der Vorlauf-Plan die Sendezeit. Taeglich rein lesend (~1 s).
  RKT=/tmp/test_reel_kadenz.log
  if [ -f "$REPO/automation/reel_kadenz_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$RKT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$RKT"; then
      ( cd "$REPO" && python3 automation/reel_kadenz_wache.py --test >> "$RKT" 2>&1 || echo "$(date -u +%F' '%H:%M) REEL-KADENZ FEHLER (Exit $?)" >> "$RKT" )
    fi
    if [ -s "$RKT" ] && tail -n 30 "$RKT" | grep -q "FEHLER\|GESCHEITERT"; then
      echo "⚠️ REEL-KADENZ: Kanarienvogel gefallen — tail -30 $RKT"
    fi
  fi

  # 06.12.2026: KARUSSELL-TAKT-KANARIENVOGEL — die Wache (karussell_takt_wache.py: letzter Karussell-Post älter als 1,5 × KARUSSELL_ABSTAND) und der
  # Poster-Ausgang (ig_karussell_exit_test.mjs: «Kein postbares Karussell» mit wartendem Set = Exit 3, nicht 0 — sonst setzt der Autopilot die 24-h-Marke
  # und es gibt 1 Karussell in 3,5 Tagen). Täglich, rein lesend, ~5 s (der Poster läuft dabei im Wegwerf-Ordner, DRY, ohne Netz und ohne echte Dateien).
  KTT=/tmp/test_karussell_takt.log
  if [ -f "$REPO/automation/karussell_takt_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KTT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$KTT"; then
      ( cd "$REPO" && { python3 automation/karussell_takt_wache.py --test && /opt/node22/bin/node automation/ig_karussell_exit_test.mjs; } >> "$KTT" 2>&1 || echo "$(date -u +%F' '%H:%M) KARUSSELL-TAKT FEHLER (Exit $?)" >> "$KTT" )
    fi
    if [ -s "$KTT" ] && tail -n 30 "$KTT" | grep -q "FEHLER\|GESCHEITERT"; then
      echo "⚠️ KARUSSELL-TAKT: Kanarienvogel gefallen — tail -30 $KTT"
    fi
  fi

  # 06.12.2026 (Lieferanten-Plan Rang 5): BESTELLKETTE-KANARIENVOGEL — Bestellmotor (Ware ohne Bestellweg, Leerzeichen-SKU), Ampel (Frist je Warenfamilie, CJ-Endstatus) und
  # Nachlauf (TRASH/CANCELLED/CLOSED bei offener Shopify-Bestellung) haben je einen Selbsttest ohne Netz und ohne echte Dateien; verrutscht cj_sku.familie() bei einer neuen SKU-Familie,
  # hiesse das für die Kundin «bezahlt, nichts passiert». Täglich, ~40 s.
  BKK=/tmp/test_bestellkette.log
  if [ -f "$REPO/automation/cj_fulfill_engine.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BKK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BKK"; then
      ( cd "$REPO" && for t in cj_sku cj_order_engine bestell_ampel cj_fulfill_engine; do
          timeout 240 python3 "automation/$t.py" --selbsttest > "/tmp/_bk_$t.out" 2>&1; rc=$?
          echo "$(date -u +%F' '%H:%M) $t rc=$rc $(grep -E 'SELBSTTEST' "/tmp/_bk_$t.out" | tail -1)" >> "$BKK"
          if [ "$rc" -ne 0 ]; then
            echo "$(date -u +%F' '%H:%M) BESTELLKETTE FEHLER $t (Exit $rc)" >> "$BKK"
            grep -E "FEHL|Traceback|Error" "/tmp/_bk_$t.out" | head -5 >> "$BKK"
          fi
        done )
    fi
    if [ -s "$BKK" ] && tail -n 12 "$BKK" | grep -q "FEHLER\|GESCHEITERT"; then
      echo "⚠️ BESTELLKETTE: Kanarienvogel gefallen — tail -12 $BKK"
    fi
  fi

  # 20.10.2026: GOOGLE-ENTFERNT-LEDGER-KANARIENVOGEL — bewusst aus dem Google-Kanal entfernte Handles (Ledger _*unpub*.tsv, ohne Sperr-Tag)
  # holte der taegliche Kanal-Schliesser zurueck (112 in 109 s am 13.10.). Der Helfer lebt in google_sperrliste.entfernte_handles().
  GEL=/tmp/test_google_entfernt_ledger.log
  if [ -f "$REPO/automation/test_google_entfernt_ledger.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GEL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GEL"; then
      ( cd "$REPO" && python3 automation/test_google_entfernt_ledger.py >> "$GEL" 2>&1 || echo "$(date -u +%F' '%H:%M) GOOGLE-ENTFERNT-LEDGER FEHLER (Exit $?)" >> "$GEL" )
    fi
    if [ -s "$GEL" ] && tail -n 30 "$GEL" | grep -q "FEHLER\|FEHLSCHLAG"; then
      echo "⚠️ GOOGLE-ENTFERNT-LEDGER: Kanarienvogel gefallen — tail -30 $GEL"
    fi
  fi

  # 12.10.2026: Liechtenstein-Satz «Gratis-Versand ab CHF N» → «in der Schweiz». Idempotent (Lookbehind), liest jedes
  # Produkt live und schreibt nur den Satz. Taeglich, damit neue aktive Importe den Satz nicht dauerhaft behalten.
  LIW=/tmp/li_gratis_text.log
  if [ -f "$REPO/automation/li_gratis_text.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$LIW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$LIW" || still_gestorben "$LIW"; then
      touch "$LIW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_li_gratis.lock; flock -n 9 || exit 0; exec >> \"$LIW\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; SCHARF=1 python3 -u automation/li_gratis_text.py; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # 12.10.2026: Instagram-Feed-Format der wartenden Bild-Posts (0,8 … 1,91, ≥ 320 px breit). Anlass: «Media container not
  # created» bei 209×666; 3 weitere wartende Posts lagen ausserhalb. Der Poster prüft selbst (zwölfte Schicht); der Wächter
  # räumt die Queue vorab, damit «ready» ehrlich zählt (neue Zeilen kommen alle 12 h aus queue_new_products.mjs).
  IGF=/tmp/ig_bildformat.log
  if [ -f "$REPO/automation/ig_bildformat.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$IGF" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 21600 ] || absturz_nachholen "$IGF" || still_gestorben "$IGF"; then
      touch "$IGF"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_ig_bildformat.lock; flock -n 9 || exit 0; exec >> \"$IGF\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; SCHARF=1 python3 -u automation/ig_bildformat.py --queue; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # 12.10.2026: ANLASS-LIEFERZEIT — Anlass-Kollektionen (Halloween, Advent, Weihnachten; Tabelle data/anlass_kollektionen.json)
  # zeigen oben nur Ware, die rechtzeitig ankommt. Anlass: «Halloween» 19 Tage vorher oben 12/12 CJ-Direktversand
  # (10–20 WT) statt der 132 Kostüme ab Schweizer Lager (1–2 WT). Täglich, weil Neuimporte bei MANUAL hinten landen.
  ALW=/tmp/anlass_lieferzeit_wache.log
  if [ -f "$REPO/automation/anlass_lieferzeit_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$ALW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$ALW" || still_gestorben "$ALW"; then
      touch "$ALW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_anlass_lieferzeit.lock; flock -n 9 || exit 0; exec >> \"$ALW\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; python3 -u automation/anlass_lieferzeit_wache.py --selbsttest > /dev/null \
           && SCHARF=1 timeout 1200 python3 -u automation/anlass_lieferzeit_wache.py; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # 12.10.2026: WEIHNACHTEN-TAG — «weihnachten» muss verdient sein (Weihnachtswort im TITEL, data/weihnachten_tag_regel.json).
  # Anlass: Gruppe «cjpartydeko» stempelte es auf Kunstblumen/Tortenformen/Halloween-Deko → 5 von 8 Startseiten-Karten
  # «Weihnachten 🎄» ohne Bezug, 56 entfernt. Importer gesperrt; die Wache fängt andere Wege (nur Partydeko wird geschrieben).
  WTW=/tmp/weihnachten_tag_wache.log
  if [ -f "$REPO/automation/weihnachten_tag_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$WTW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$WTW" || still_gestorben "$WTW"; then
      touch "$WTW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_weihnachten_tag.lock; flock -n 9 || exit 0; exec >> \"$WTW\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; python3 -u automation/weihnachten_tag_wache.py --kanarien > /dev/null \
           && SCHARF=1 timeout 900 python3 -u automation/weihnachten_tag_wache.py; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # 19.12.2026: SPORT-TAGS — sport/outdoor/fitness müssen am TITEL verdient sein (data/sport_tag_regel.json, EINE Quelle mit dem Importer).
  # Anlass: Gruppe «sport» stempelte die Tags auf Babyphone/Webcam/Kostüm/Abendkleid (dropship/SPORT-TAGS-1912.md). Hier nur TROCKEN
  # (Kanarien + Messung → dropship/_sport_tag_lauf.md); Schreiben nur von Hand: SCHARF=1 python3 automation/sport_tag_wache.py (Deckel 200).
  STW=/tmp/sport_tag_wache.log
  if [ -f "$REPO/automation/sport_tag_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$STW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$STW" || still_gestorben "$STW"; then
      touch "$STW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_sport_tag.lock; flock -n 9 || exit 0; exec >> \"$STW\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; python3 -u automation/sport_tag_wache.py --kanarien > /dev/null \
           && timeout 900 python3 -u automation/sport_tag_wache.py; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # 12.10.2026: MASSTABELLEN — die Masse DES MODELLS (CJ-Tabellenbild, doppelt gelesen) stehen auf der Produktseite.
  # Anlass: 64 % der Sitzungen der Top-60-Seiten auf CJ-Mode mit Grösse, keine zeigte Masse des Modells. Täglich, idempotent:
  # hält die Blöcke stehen, falls ein Textschreiber sie entfernt (Daten dropship/_masstabellen.json, Selbsttest zuerst).
  MTW=/tmp/masstabelle_schreiben.log
  if [ -f "$REPO/automation/masstabelle_schreiben.py" ] && [ -f "$REPO/dropship/_masstabellen.json" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$MTW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$MTW" || still_gestorben "$MTW"; then
      touch "$MTW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_masstabelle.lock; flock -n 9 || exit 0; exec >> \"$MTW\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; python3 -u automation/masstabelle_schreiben.py --selbsttest > /dev/null \
           && SCHARF=1 timeout 900 python3 -u automation/masstabelle_schreiben.py; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # 12.10.2026: KOLLEKTIONSTITEL — kein Ergänzungsstrich («Lauf- & Sportschuhe»): die Vorschlagsliste sucht Kollektionen nur im
  # Titel, «laufschuhe» fand nichts. 19 umbenannt (Handle/SEO/Menü unverändert); täglich für neue Kollektionen, Kanarien zuerst.
  KTW=/tmp/kollektion_titel_ausschreiben.log
  if [ -f "$REPO/automation/kollektion_titel_ausschreiben.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KTW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$KTW" || still_gestorben "$KTW"; then
      touch "$KTW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_kollektion_titel.lock; flock -n 9 || exit 0; exec >> \"$KTW\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; python3 -u automation/kollektion_titel_ausschreiben.py --kanarien > /dev/null \
           && SCHARF=1 timeout 600 python3 -u automation/kollektion_titel_ausschreiben.py; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # 12.10.2026: SUCH-BOOSTS — Search & Discovery-Metafeld shopify--discovery--product_search_boost.queries je Begriffsfamilie
  # (data/such_boosts.json): «halloween» zeigte 0/8 ab Schweizer Lager, «geschenk für frau» ein Intim-Serum. Täglich neu
  # (ausverkauft/gedraftet fällt raus, Anlass vorbei → Boosts weg), schreibt nur eigene Begriffe; danach (60 min später — der Such-Index zieht Boosts erst nach > 30 min nach, gemessen 12.10.) Enter-Suche messen.
  SBW=/tmp/such_boost.log
  if [ -f "$REPO/automation/such_boost.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SBW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$SBW" || still_gestorben "$SBW"; then
      touch "$SBW"
      # 01.12.2026: Lauf in such_boost_lauf.sh — FERTIG nur bei Erfolg, sonst «ABBRUCH … Error» (absturz_nachholen holt nach). Vorher stand «echo FERTIG»
      # hinter dem Semikolon: der Throttled-Abbruch vom 27.11./29.11./01.12. sah wie ein sauberes Ende aus, und die Messung hing an «sleep 3600»,
      # das der stündliche Container-Neustart nie bis zum Ende liess (SUCH-BOOSTS.md Stand 22.10. = «seit 40 T nicht gemessen»).
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_such_boost.lock; flock -n 9 || exit 0; exec >> \"$SBW\" 2>&1; bash automation/such_boost_lauf.sh" 9>&- & )
    fi
    # Messschritt EIGENSTÄNDIG: ≥ 70 min nach einem SAUBEREN Tageslauf (FERTIG, kein Traceback/ABBRUCH im letzten Abschnitt; der Such-Index zieht
    # Boosts erst nach > 30 min nach) und nur, wenn die letzte Messung älter ist als dieser Lauf. Nachholen wie bei den anderen Tagesläufen (≤ 3×/Tag).
    SBM=/tmp/such_boost_messen.log
    if [ -f "$REPO/automation/such_boost_messen_lauf.sh" ] && [ -s "$SBW" ] \
       && letzter_lauf "$SBW" | awk '/Traceback|Error|ABBRUCH/{f=1} /^FERTIG/{g=1} END{exit (g && !f)?0:1}'; then
      ALTER_SB=$(( $(date +%s) - $(stat -c %Y "$SBW") ))
      if [ "$ALTER_SB" -gt 4200 ] && { [ ! -e "$SBM" ] || [ "$SBM" -ot "$SBW" ] || absturz_nachholen "$SBM" || still_gestorben "$SBM"; }; then
        touch "$SBM"
        ( cd "$REPO" && setsid bash -c \
            "exec 9>/tmp/lock_such_boost_messen.lock; flock -n 9 || exit 0; exec >> \"$SBM\" 2>&1; bash automation/such_boost_messen_lauf.sh" 9>&- & )
      fi
    fi
  fi
  # 19.10.2026 (Spähtrupp suche SUCHE-1/2): 5 von 14 am 19.10. 00:22 neu gesetzten Boosts kamen nie im Such-Index an (Ampel «SUCHSEITE: 3 Begriffe unter 6/8»),
  # nichts heilte das — die Tagesmessung (--messen) las nur. `--heilen` findet Soll-Ware ausserhalb der ersten 16 Treffer und stösst sie EINMAL an (Tag
  # entfernen + setzen NACH dem Metafeld; ≤ 1× je 20 h, ≤ 3 Versuche je Produkt, Werbetest-Sperre, Ledger dropship/_such_boosts_heilung.tsv). Alle 6 h, nie im
  # Fenster des Tageslaufs (dessen Log < 70 min alt), eigener flock.
  SBH=/tmp/such_boost_heilen.log
  if [ -f "$REPO/automation/such_boost.py" ] && grep -q "def heilen" "$REPO/automation/such_boost.py"; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$SBH" 2>/dev/null || echo 0) ))
    ALTER_TAG=$(( $(date +%s) - $(stat -c %Y "$SBW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 21600 ] && [ "$ALTER_TAG" -gt 4200 ]; then
      touch "$SBH"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_such_boost_heilen.lock; flock -n 9 || exit 0; exec >> \"$SBH\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; python3 -u automation/such_boost.py --selbsttest > /dev/null \
           && SCHARF=1 timeout 1200 python3 -u automation/such_boost.py --heilen; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # 12.10.2026: GOOGLE-NACHFRAGE — verschwinden Produkte, die über Google Besuch/Warenkörbe brachten? (bester Kanal:
  # 90 T 44 → 6 Körbe → 1 Kauf; von 48 Juli-Sitzungen landeten 34 auf heute gedrafteten Produkten). Nur lesend:
  # dropship/GOOGLE-NACHFRAGE.md (Arbeitsliste + Prioritätsquelle für cj_versand_ch_revive.py). Täglich.
  GNW=/tmp/google_nachfrage_wache.log
  if [ -f "$REPO/automation/google_nachfrage_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GNW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GNW" || still_gestorben "$GNW"; then
      touch "$GNW"
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_google_nachfrage.lock; flock -n 9 || exit 0; exec >> \"$GNW\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; python3 -u automation/google_nachfrage_wache.py --selbsttest > /dev/null \
           && timeout 1800 python3 -u automation/google_nachfrage_wache.py; \
           echo \"FERTIG \$(date -u +%FT%TZ)\"" 9>&- & )
    fi
  fi

  # ⭐ UNECHTE BEWERTUNGEN BEI JUDGE.ME — taeglicher LESE-Waechter (22.09.2026). Anlass: Bewertung
  # 1335720164 («Test»/«Probelauf», 5★, Shop-Ebene) stand seit 14.09. veroeffentlicht und zaehlte in
  # der Startseiten-Zahl mit; angelegt von einer fremden Session mit dem OEFFENTLICHEN Token.
  # Hausregel: NIE Fake-Reviews (UWG). Die Wache schreibt NICHTS — Befund → dropship/JUDGEME-WACHE.md,
  # Ampel-Zeile «JUDGEME: N verdaechtig …»; ausblenden (PUT curated=spam) entscheidet ein Mensch.
  # Judge.me-API, nicht Shopify → keine shopify_schranke; Zugang liest das Skript aus /tmp/judgeme.env.
  # Gemessen: ~108 Seiten je rating, ~2 Min; page klemmt bei 100 → das Skript paginiert je rating.
  JMW=/tmp/judgeme_fake_wache.log
  if [ -f "$REPO/automation/judgeme_fake_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$JMW" 2>/dev/null || echo 0) ))
    # 12.10.2026: still_gestorben() ergänzt (wie in den neun anderen Tageswächtern). Ohne sie blieb ein Lauf, der um
    # 01:15 starb, bis zum Ablauf der 24-h-Uhr liegen. START-Marke vor dem Python-Aufruf, sonst prüft still_gestorben
    # nur die letzten drei Zeilen und findet das alte FERTIG.
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$JMW" || still_gestorben "$JMW"; then
      touch "$JMW"   # Anspruch VOR dem Start — Tor-Frage ist das Log-Alter, der Lauf schreibt erst nach ~2 Min (Lehre 21.09.)
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_judgeme_wache.lock; flock -n 9 || exit 0; exec >> \"$JMW\" 2>&1; \
           echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; \
           exec python3 automation/judgeme_fake_wache.py" 9>&- & )
      # Ergebnis des VORIGEN Laufs melden, nicht den Start (Lehre 15.09.). «unklar» MUSS sichtbar werden.
      if [ -s "$JMW" ] && tail -n 5 "$JMW" | grep -q "Traceback\|JUDGEME: unklar"; then
        echo "$(date -u +%H:%M) ⚠️ Judge.me-Wache: letzter Lauf unklar ($JMW)"
      elif [ -s "$JMW" ]; then
        echo "$(date -u +%H:%M) $(grep '^JUDGEME:' "$JMW" | tail -n 1)"
      else
        echo "$(date -u +%H:%M) Judge.me-Wache gestartet (erster Lauf)"
      fi
    fi
  fi

  # 🛒 VERKAUFEN WIR AUF UNSEREN MEISTBESUCHTEN SEITEN WARE, DIE NIE ANKOMMT? (18.09.2026)
  # Anlass: Die meistbesuchte SUCHSEITE des ganzen Shops (Rizinusoel-Wickel-Set, 18 Sitzungen
  # in 30 Tagen, 2 Warenkoerbe) stand ACTIVE und kaufbar — tracked:false, inventoryPolicy
  # CONTINUE — mit Bestand NUR im US-Lager und 0 Versandoptionen CN->CH. Wer dort gekauft
  # haette, waere die sechste Erstattung geworden: 5 von 9 externen Bestellungen wurden bereits
  # erstattet, weil der Lieferant nicht liefern konnte.
  # WARUM NEBEN cj_verfuegbarkeit.py: der laeuft ueber alle 51'338 Produkte, braucht dafuer Tage
  # und stand am 16.09. auf einem Cursor fest. Dieser hier fragt NUR die ~45 Seiten, auf denen in
  # 60 Tagen wirklich ein Mensch gelandet ist — die Liste holt er sich selbst per ShopifyQL.
  # Das sind die einzigen Seiten, bei denen ein Fehlurteil heute Geld kostet.
  # ⚠️ ER DRAFTET NICHT von sich aus. Bei der Klingen-Wache ist FIX=1 richtig, weil die Kategorie
  # kategorisch verboten ist. Hier haengt das Urteil an einer Einzelmessung je Produkt — und eine
  # CJ-Drosselung duerfte niemals die bestbesuchten Seiten des Shops draften. Vollstreckt wird
  # ueber die Sichtbarkeit: die Befundzahl steht in dieser stuendlichen Ausgabe, die Liste in
  # dropship/_besuchte_seiten_nicht_lieferbar.txt. (Der Kanarienvogel im Skript bricht ohnehin
  # ab, falls CJ fuer ALLES 0 Optionen meldet.)
  # Besuchte-Seiten-Wache (05.10., Prüfer-Befund 9 / Plan 12) — ERSETZT den Block ab «BSL=/tmp/besuchte_seiten_lieferbar.log».
  # Tageslauf (Pflichtliste verkauft 90 T ∪ Landeseiten 30/60/150 T, MAX_PRODUKTE 100) über eigenen Stempel, nicht über das Log-Alter
  # (der NUR_NEIN-Lauf schreibt ins selbe Log). PAUSE (CJ-Punkte < Reserve) → nach ≥ 2 h erneut, höchstens 6×/Tag.
  # Bestätigungslauf NUR_NEIN=1 (zweites NEIN ≥ 12 h nach dem ersten) frühestens 12 h nach dem Tageslauf, 1×/Tag, nur wenn ein NEIN im Ledger steht.
  # 05.10. 07:2x (Prüfer-Nachbesserung): versandfaehig() kennt jetzt die SKU-Form «Stamm-Farbwort» (Hängematte, Gemüseschneider) und cj() kodiert
  # Query-Werte — unverändert an diesem Block; der Guard wird von engine_keepalive nach /tmp gespiegelt (Repo-Fassung gewinnt).
  BSL=/tmp/besuchte_seiten_lieferbar.log
  BSL_TAG=/tmp/besuchte_seiten_tageslauf.stamp
  if [ -f "$REPO/automation/besuchte_seiten_lieferbar.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BSL" 2>/dev/null || echo 0) ))
    ALTER_TAG=$(( $(date +%s) - $(stat -c %Y "$BSL_TAG" 2>/dev/null || echo 0) ))
    PAUSIERT=0; [ -s "$BSL" ] && letzter_lauf "$BSL" | grep -q "^PAUSE" && PAUSIERT=1
    PZ="/tmp/_pause_besuchte_$(date -u +%Y%m%d)"; PN=$(cat "$PZ" 2>/dev/null); case "$PN" in (''|*[!0-9]*) PN=0 ;; esac
    NNZ="/tmp/_nurnein_besuchte_$(date -u +%Y%m%d)"
    START_BSL=""; NN=0
    if [ "$ALTER_TAG" -gt 86400 ] || absturz_nachholen "$BSL" || still_gestorben "$BSL"; then
      START_BSL="tageslauf"; touch "$BSL_TAG"
    elif [ "$PAUSIERT" = 1 ] && [ "$ALTER" -ge 7200 ] && [ "$PN" -lt 6 ]; then
      echo $(( PN + 1 )) > "$PZ"; START_BSL="nach PAUSE, Versuch $(( PN + 1 ))/6"
    elif [ "$ALTER_TAG" -ge 43200 ] && [ ! -f "$NNZ" ] && awk -F'\t' '$3=="NEIN"' "$REPO/dropship/_besuchte_seiten_geprueft.tsv" 2>/dev/null | grep -q .; then
      touch "$NNZ"; START_BSL="NUR_NEIN-Bestätigung"; NN=1
    fi
    if [ -n "$START_BSL" ]; then
      touch "$BSL"   # Anspruch VOR dem Start (21.09.)
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_besuchte_lieferbar.lock; flock -n 9 || exit 0; exec >> \"$BSL\" 2>&1; \
           NUR_NEIN=$NN exec python3 automation/besuchte_seiten_lieferbar.py < /dev/null" 9>&- & )
      echo "$(date -u +%H:%M) Besuchte-Seiten-Wache gestartet ($START_BSL)"
    fi
    # Ergebnis des VORIGEN Laufs melden, nie den Start (Lehre 15.09.).
    if [ -s "$BSL" ] && tail -n 40 "$BSL" | grep -q "^ABBRUCH\|Traceback"; then
      echo "$(date -u +%H:%M) ⚠️ Besuchte-Seiten-Wache: letzter Lauf abgebrochen ($BSL)"
    elif [ "$PAUSIERT" = 1 ]; then
      echo "$(date -u +%H:%M) $(letzter_lauf "$BSL" | grep '^PAUSE' | tail -n 1)"
    elif [ -s "$BSL" ]; then
      echo "$(date -u +%H:%M) $(grep '^LIEFERBAR:' "$BSL" | tail -n 1) · $(grep '^FERTIG:' "$BSL" | tail -n 1)"
    else
      echo "$(date -u +%H:%M) Besuchte-Seiten-Wache gestartet (erster Lauf)"
    fi
  else
    echo "$(date -u +%H:%M) ⚠️ automation/besuchte_seiten_lieferbar.py FEHLT"
  fi
  # ⛔ 27.11.2026: NUR NOCH TROCKENLAUF (kein WRITE=1). Der Google-Kanal gehoert dem GMC-Schaufenster
  # (origin/main .github/workflows/gmc-schaufenster.yml + automation/gmc_schaufenster.mjs, Merchant-Quote
  # 150'000, Budget 78'000 Varianten, Betreiber-Freigaben 28.10.). Der Lauf vom 23.11. 22:38 publizierte
  # ~1'700 Abgewaehlte zurueck → Schaufenster meldete 127'860 Varianten, 24.11. wieder 2'086 ab (Ping-Pong).
  # Zurueckgeholt wird nur noch ueber PHASE=aufnehmen des Schaufensters.
  # ÜBERHOLT (27.11.): «Google = einziger Kanal mit Verkaeufen» — sag_organic 0 Kaeufe seit 09/2026,
  # ChatGPT ist der staerkste Kanal (CLAUDE.md 25.11.). Alte Begruendung:
  # Google-Kanal-Luecke. Google ist der EINZIGE Kanal mit belegten Verkaeufen
  # (4 von 10 Bestellungen); Pinterest/TikTok/Meta tragen den Katalog zwar auch,
  # haben aber nie verkauft. Gemessen 16.09.: 2'497 aktive Produkte lagen ausserhalb
  # des Kanals — 1'667 davon zu Recht (Kostueme = Merchant-Kontosperre-Risiko,
  # Klingen, Tabak, Heilversprechen), aber 830 grundlos. Das ist Gratis-Reichweite,
  # die brachliegt. Der Schliesser hat ZWEI unabhaengige Pruefungen (Tags UND Titel)
  # und laesst im Zweifel draussen: ein bisschen weniger Reichweite kostet fast
  # nichts, eine Merchant-Sperre kostet den einzigen Kanal, der verkauft.
  GKL=/tmp/google_kanal_luecke.log
  if [ -f "$REPO/automation/google_kanal_luecke.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GKL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GKL"; then
      touch "$GKL"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_google_kanal.lock; flock -n 9 || exit 0; exec >> \"$GKL\" 2>&1; \
           exec python3 automation/google_kanal_luecke.py" 9>&- & )
      # Ergebnis des VORIGEN Laufs melden, nicht den Start (Lehre 15.09.).
      if [ -s "$GKL" ] && tail -n 25 "$GKL" | grep -q "Traceback\|Error:"; then
        echo "$(date -u +%H:%M) ⚠️ Google-Kanal-Schliesser: letzter Lauf mit Fehler ($GKL)"
      elif [ -s "$GKL" ]; then
        echo "$(date -u +%H:%M) Google-Kanal: $(grep 'FERTIG:' "$GKL" | tail -n 1)"
      else
        echo "$(date -u +%H:%M) Google-Kanal-Schliesser gestartet (erster Lauf)"
      fi
    fi
  fi
  # Pinterest-Warteschlange NUR MELDEN, nie automatisch schreiben: die Zeilen zu
  # loeschen ist unumkehrbar, und ein Produkt kann zurueckkommen. Gemessen 16.09.:
  # 202 von 202 Pins versprachen «weltweiter Versand» (wir liefern nur CH) und 85
  # verlinkten auf Ware, die es nicht mehr gibt. Eine fertige Warteschlange ist
  # keine gepruefte Warteschlange — zwischen Befuellen und Senden raeumen wir selbst
  # den Katalog um.
  PPP=/tmp/pinterest_pins_pruefen.log
  if [ -f "$REPO/automation/pinterest_pins_pruefen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$PPP" 2>/dev/null || echo 0) ))
    # 14.10.2026: Lauf vom 12.10. starb an URLError (Connection refused) — mit nur «älter als 7 T» wäre der nächste Versuch
    # erst am 19.10. gekommen. Ein Absturz wird wie bei den Tageswächtern nachgeholt (ab 1 h, höchstens 3×/Tag).
    if [ "$ALTER" -gt 604800 ] || absturz_nachholen "$PPP"; then
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_pin_pruef.lock; flock -n 9 || exit 0; exec >> \"$PPP\" 2>&1; \
           exec python3 automation/pinterest_pins_pruefen.py" 9>&- & )
      if [ -s "$PPP" ] && tail -n 30 "$PPP" | grep -q "entfernt (Ware weg"; then
        echo "$(date -u +%H:%M) Pinterest-Queue: $(grep 'entfernt (Ware weg' "$PPP" | tail -n 1 | sed 's/^ *//')"
      fi
    fi
  fi
  # Messversprechen an Wearables (Blutdruck/EKG/Blutzucker). Der Waechter existierte seit dem
  # 21.08., stand aber in KEINER Startliste und ist nie gelaufen — waehrenddessen hat der Grind
  # 104 neue Produkte mit genau diesen Aussagen angelegt, drei davon mit BLUTZUCKER. Das ist die
  # Klasse, bei der ein Irrtum gesundheitlich zaehlt (Lehre 11.08.). «Wer startet DICH neu?»
  WM=/tmp/wearable_mess.log
  if [ -f "$REPO/automation/wearable_messversprechen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$WM" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 21600 ] || absturz_nachholen "$WM"; then
      touch "$WM"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # Umleitung hinter dem Schloss — siehe wahlversprechen oben.
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_produkttext.lock; flock -n 9 || exit 0; exec >> \"$WM\" 2>&1; \
           QUELLE=live CAP=200 exec python3 automation/wearable_messversprechen.py" 9>&- & )
      echo "$(date -u +%H:%M) wearable_messversprechen geprüft"
      # 13.10.2026 (ON-M1A): Stand des LETZTEN Laufs nur melden, wenn etwas offen oder unklar ist (der neue Lauf schreibt später).
      WMS=$(grep -a "WEARABLE-SEO:" "$WM" 2>/dev/null | tail -n 1); case "$WMS" in *"⚠️"*|*unklar*) echo "$(date -u +%H:%M) $WMS";; esac
    fi
  fi
  # 21.10.2026 (Betreiber «smartbot zu teuer, gratis und besser»): Wache des kostenlosen Shop-Assistenten — Abschnitt live, Gruppe verweist,
  # jede feste Antwort noch durch die Richtlinien gedeckt (Gratisschwelle, Fristen, Lieferzeiten, Zahlarten), verlinkte Seiten existieren.
  # Läuft nur, solange dropship/_lux_assistent_aktiv.txt steht (Einbau schreibt sie, Rückbau löscht sie). START/FERTIG/Error für still_gestorben.
  LAW=/tmp/lux_assistent_wache.log
  if [ -f "$REPO/automation/lux_assistent.py" ] && [ -f "$REPO/dropship/_lux_assistent_aktiv.txt" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$LAW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 43200 ] || absturz_nachholen "$LAW" || still_gestorben "$LAW"; then
      touch "$LAW"
      ( cd "$REPO" && setsid bash -c \
          "exec >> \"$LAW\" 2>&1; echo \"START \$(date -u +%Y-%m-%dT%H:%M:%SZ)\"; python3 automation/lux_assistent.py --wache; rc=\$?; [ \$rc -le 1 ] || echo \"Error: lux_assistent rc=\$rc\"; echo \"FERTIG \$(date -u +%H:%M:%SZ) rc=\$rc\"" 9>&- & )
      echo "$(date -u +%H:%M) Assistent-Wache geprüft"
    fi
  fi
  # SELBSTKONTROLLE: zaehlt die bekannten Falschaussage-Klassen AM OBJEKT (voller
  # Katalog live, tag-tolerante Muster) statt ueber die Shopify-Suche. Grund: an EINEM
  # Tag stand hier dreimal «Klasse auf 0», dreimal falsch, jedes Mal weil mit demselben
  # Werkzeug gemessen wurde, mit dem repariert wurde. MELDET NUR — Bericht
  # dropship/KLASSEN-KONTROLLE.md, ohne Befund wird er geloescht.
  # ⚠️ Laeuft ZULETZT und pausiert 0,5 s je Seite: der Scan zieht den Shopify-Eimer sonst
  # leer und die uebrigen Waechter melden Drosselung als «nicht ladbar» — eine Kontrolle,
  # die die Kontrollierten aushungert, misst am Ende sich selbst.
  # Drafts wiederbeleben, die CJ jetzt DOCH in die Schweiz liefert. Anlass: der CJ-Agent hat
  # am 04.09. den Kanal «CJPacket EQ Sensitive» freigeschaltet — das Messer aus Bestellung
  # #1016 hat damit eine CH-Linie. 1'001 Produkte stehen mit `cj-nicht-versendbar-ch` auf
  # DRAFT; eine Quittung gilt nur fuer die Welt, in der sie ausgestellt wurde, also wird jede
  # Absage neu gemessen. Es prueft Risiko-Tags, die LIVE-Fracht und die Marge und publiziert
  # nur in Online Store + Shop — ueber Google entscheidet der eigene Waechter.
  CVR=/tmp/cj_versand_ch_revive.log
  if [ -f "$REPO/automation/cj_versand_ch_revive.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$CVR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 43200 ]; then
      ( cd "$REPO" && setsid flock -n /tmp/lock_cj_versand_revive.lock \
          env CAP=120 python3 automation/cj_versand_ch_revive.py >> "$CVR" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) cj_versand_ch_revive gestartet"
    fi
  fi
  # ── Netzstecker-Wache (14.09.2026): Netzgeraete mit EINER Shop-Variante gegen CJs
  # Stecker-Versionen halten. Die Dampfglaettbuerste stand in der Hype-Reihe, CJ fuehrt sie nur
  # als CN/US/UK — kein EU-Stecker (die #1018-Klasse). Kein EU -> DRAFT stecker-unpassend-ch;
  # EU vorhanden, aber unsere SKU ist nicht die EU-SKU -> NUR melden (STECKER-UNKLAR.md).
  # 10 CJ-Punkte je Produkt, deshalb CAP 150 je Tag; laeuft mit 1 req/s.
  # 13.10.2026 (Gegenpruefung): Der Block stand seit 28.09. still — `grep -q "^FERTIG"` fand die ALTE Schlusszeile im
  # angehaengten Log, also prueft er nie wieder etwas, auch keine Neuimporte; MAINS kannte «Ladestation/Charger/Adapter»
  # nicht (217 ungepruefte Ein-Varianten-Produkte). Jetzt: TAEGLICH ein Lauf mit NEU_TAGE=3 (Neuimporte der letzten 3 Tage
  # zuerst, direkt aus Shopify — der Export kann alt sein); solange die LETZTE Schlusszeile FORTSETZUNG ist, alle 12 h.
  CST=/tmp/cj_stecker_pruefen.log
  if [ -f "$REPO/automation/cj_stecker_pruefen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$CST" 2>/dev/null || echo 0) ))
    CST_LETZT=$(grep -E "^(FERTIG|FORTSETZUNG)" "$CST" 2>/dev/null | tail -n 1)
    if [ "$ALTER" -gt 86400 ] || { [ "$ALTER" -gt 43200 ] && [ "${CST_LETZT#FORTSETZUNG}" != "$CST_LETZT" ]; }; then
      touch "$CST"   # Anspruch VOR dem Start (Lehre 21.09.)
      ( cd "$REPO" && setsid flock -n /tmp/lock_cj_stecker.lock \
          env CAP=150 NEU_TAGE=3 python3 automation/cj_stecker_pruefen.py >> "$CST" 2>&1 9>&- & )
      # Ergebnis des VORIGEN Laufs melden, nicht den Start (Lehre 15.09.)
      echo "$(date -u +%H:%M) cj_stecker_pruefen gestartet (Einzel-Varianten + Neuimporte 3 T) · zuletzt: ${CST_LETZT:-—}"
    fi
  fi
  # 14.09. Task #76: die «unklar-eu-vorhanden»-Faelle des Pruefers deterministisch aufloesen —
  # genau EINE EU-Variante bei CJ (oder gleiche Farbe wie unsere Varianten-SKU) -> EU-SKU setzen +
  # Faktenzeile; Farbwahl unbekannt -> Tag stecker-unklar, aus der Hype-Reihe. 10 CJ-Punkte je Produkt.
  # 14.09.2026 «mach 8 produkte aber fuelle die ganze webseite mit anderen katalogen»: Startseite
  # 8 Produkte je Reihe, 8 Wechsel-Reihen drehen taeglich durch 25 Kataloge (Saison zuerst). Idempotent.
  # 26.11.2026 STILLGELEGT: seit dem Theme-Wechsel 21.11. hat die Live-Startseite keine product-list-Reihen mehr
  # (sections/luxe-edit-home.liquid, Pools «startseite-pool-*» wechseln alle 4 h über lx_edit_groups); die Rotation schrieb
  # nur noch ins unveröffentlichte Theme 187533001089. Datei bleibt (kollektion_doppel.py importiert sie). Prüfung: Workflow
  # wf_4b04b1cd-ab8, Analyse + Skeptiker einig «veraltet».
  HKR=/tmp/homepage_katalog_rotation.log
  if false && [ -f "$REPO/automation/homepage_katalog_rotation.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$HKR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$HKR"; then
      touch "$HKR"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && flock -n /tmp/lock_homepage_katalog_rotation.lock \
          python3 automation/homepage_katalog_rotation.py >> "$HKR" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) homepage_katalog_rotation gestartet"
    fi
  fi
  CSE=/tmp/cj_stecker_eu_setzen.log
  if [ -f "$REPO/automation/cj_stecker_eu_setzen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$CSE" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 43200 ] && ! grep -q "^FERTIG" "$CSE" 2>/dev/null; then
      ( cd "$REPO" && setsid flock -n /tmp/lock_cj_stecker_eu.lock \
          env CAP=60 python3 automation/cj_stecker_eu_setzen.py >> "$CSE" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) cj_stecker_eu_setzen gestartet"
    fi
  fi
  # ── Netzstecker je VARIANTE (13.10.2026, Gegenpruefung B10): der Block oben prueft nur Ein-Varianten-Produkte und
  # steht seit 28.09. auf FERTIG. Die «3-in-1 Wireless Ladestation» (61 Varianten) war ACTIVE mit 44 kaufbaren
  # US/UK/AU-Varianten (Klasse #1018). Taeglich: Voll-Export, fremde Stecker-Varianten sperren (tracked + 0 + DENY),
  # EU bleibt kaufbar; nur fremde Stecker -> DRAFT stecker-unpassend-ch. Erfasst NEUE Importe und Varianten, die ein
  # anderer Automat wieder oeffnet. CJ nur fuer Varianten ohne Kennung, einmal je Produkt. Rueckweg: --rueckweg <pid>.
  STV=/tmp/cj_stecker_varianten.log
  if [ -f "$REPO/automation/cj_stecker_pruefen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$STV" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$STV"; then
      touch "$STV"   # Anspruch VOR dem Start (Lehre 21.09.)
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_cj_stecker_varianten.lock; flock -n 9 || exit 0; exec >> \"$STV\" 2>&1; \
           exec python3 automation/cj_stecker_pruefen.py --varianten" 9>&- & )
      # Ergebnis des VORIGEN Laufs melden, nicht den Start (Lehre 15.09.)
      if [ -s "$STV" ] && tail -n 25 "$STV" | grep -q "Traceback\|Error:\|unvollstaendig\|Fehler [1-9]"; then
        echo "$(date -u +%H:%M) ⚠️ Stecker-Varianten: letzter Lauf unklar ($STV)"
      elif [ -s "$STV" ]; then
        echo "$(date -u +%H:%M) Stecker-Varianten: $(grep 'kaufbare fremde Varianten' "$STV" | tail -n 1)"
      else
        echo "$(date -u +%H:%M) Stecker-Varianten-Wache gestartet (erster Lauf)"
      fi
    fi
  fi
  # ── Zombie-Wache: WER schreibt einen reparierten Text zurueck? (04.09.2026) ────────────
  # 987 USA-Lieferzusagen lebten wieder, 978 davon standen als repariert im Ledger. Kein
  # Werkzeug BAUT den Block neu — jemand schreibt einen ALTEN descriptionHtml zurueck. Die
  # Logs des Tatzeitpunkts waren laengst ueberschrieben; wenn kein Log mehr da ist, fragt man
  # nicht die Vergangenheit, sondern stellt eine Falle. Dauerlaeufer, deshalb hier.
  if [ -f "$REPO/automation/zombie_wache.sh" ]; then
    if ! ps -eo args --no-headers | grep -q "[z]ombie_wache.sh"; then
      ( setsid bash "$REPO/automation/zombie_wache.sh" > /dev/null 2>&1 9>&- & )
      echo "$(date -u +%H:%M) zombie_wache gestartet"
    fi
  fi

  # ── Lieferanten-Artikelnummern aus dem Kundentext (04.09.2026) ─────────────────────────
  # Die Klasse waechst mit dem Grind nach: CJ-Texte nennen «mit der Artikelnummer Ltao7547…».
  # Unter dem GETEILTEN Produkttext-Schloss — zwei Massen-Schreiber auf descriptionHtml sind
  # die Zombie-Klasse vom 15.08.
  AN=/tmp/artikelnummer.log
  if [ -f "$REPO/automation/artikelnummer_entfernen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$AN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$AN"; then
      touch "$AN"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # ⚠️ Umleitung hinter dem Schloss — und sie war hier `>`, hat das Log eines blockierten
      # Laufs also nicht nur angefasst, sondern GELEERT (der Bericht des letzten echten Laufs war weg).
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_produkttext.lock; flock -w 1800 9 || exit 0; exec > \"$AN\" 2>&1; \
           exec python3 automation/artikelnummer_entfernen.py" 9>&- & )
      echo "$(date -u +%H:%M) artikelnummer_entfernen gestartet"
    fi
  fi

  # ── Sie→du in Produkttexten (04.09.2026) ──────────────────────────────────────────────
  # Der Shop duzt ueberall, die CJ-Texte des alten Prompts siezen. Erst Analyse, dann
  # Schreiben — beides unter dem GETEILTEN Produkttext-Schloss.
  # ⚠️ Dass dieser Massen-Textschreiber automatisch laufen darf, haengt an drei Dingen:
  #   1. die Pruefungen sind in BEIDE Richtungen getestet (Sache-«Sie» erlaubt, Anrede-«Sie»
  #      blockiert; echte Frage erlaubt, Aussage-aus-Imperativ blockiert),
  #   2. jeder geschriebene Text wird VORHER nach dropship/_produkttexte_du_form_alt.jsonl
  #      gesichert — im REPO, nicht in /tmp (dort ueberlebt eine Sicherung weder den Wipe
  #      noch den naechsten Sammellauf, der die Arbeitsdatei ueberschreibt),
  #   3. das Tageskontingent ist klein. Ohne den Rueckweg waere ein systematischer Fehler
  #      unumkehrbar — dann gehoerte das Schreiben in eine gelesene Entscheidung.
  # 22.09.2026: der alte Startblock hier ist WEG — er hielt den Text-Lock auf fd 9 und vererbte ihn an das Skript,
  # das denselben Lock selbst nimmt (Selbst-Deadlock, s. o.); ausserdem kannte das Skript kein WRITE= mehr.
  # produkttexte_du_form laeuft jetzt NUR ueber die Tages-Schleife oben (eigener Lock, ohne TXTLOCK).
  # ── Reparatur der schon geduzten Produkttexte (22.09.2026) ────────────────────────────────
  # Regeln in um() sind gewachsen; Alt-Texte tragen «entscheidst du sich»/«Tragst du es». Idempotent ueber
  # dropship/_du_form_reparatur_done.txt; laeuft, bis alle Ledger-Eintraege geprueft sind, dann nie mehr.
  if [ -f "$REPO/automation/produkttexte_du_form_reparatur.py" ]; then
    R_OFFEN=$(comm -23 <(awk -F'\t' '$3=="du"||$3=="teilweise"||$3=="um-ohne-wirkung"||$3~/^verdacht:/{print $1}' "$REPO/dropship/_du_form_done.txt" 2>/dev/null | sort -u) \
                       <(cut -f1 "$REPO/dropship/_du_form_reparatur_done.txt" 2>/dev/null | sort -u) | wc -l)
    if [ "$R_OFFEN" -gt 0 ] && ! flock -n /tmp/lock_du_form_reparatur.lock true 2>/dev/null; then
      echo "$(date -u +%H:%M) du_form_reparatur laeuft ($R_OFFEN offen)"
    elif [ "$R_OFFEN" -gt 0 ] && ! flock -n /tmp/lock_produkttext.lock true 2>/dev/null; then
      echo "$(date -u +%H:%M) du_form_reparatur wartet: Text-Lock belegt ($R_OFFEN offen)"   # 22.09.: nie hinter dem Stundenlauf anstellen
    elif [ "$R_OFFEN" -gt 0 ]; then
      ( cd "$REPO" && setsid bash -c \
          "exec 8>&- 9>&-; exec 7>/tmp/lock_du_form_reparatur.lock; flock -n 7 || exit 0; exec python3 automation/produkttexte_du_form_reparatur.py" \
          >> /tmp/produkttexte_du_form_reparatur.log 2>&1 8>&- 9>&- & )
      echo "$(date -u +%H:%M) du_form_reparatur gestartet ($R_OFFEN offen)"
    fi
  fi

  # KLASSEN-KONTROLLE: der Vollscan ueber 52'000 Produkte dauert laenger als ein
  # Container-Leben (Neustart etwa stuendlich, Lehre 03.09.). Er ist deshalb seit dem
  # 04.09. fortsetzbar — und darf NICHT hinter einem 24-Stunden-Tor stehen: ein Teilscan,
  # der einmal taeglich eine Stunde laeuft, braucht Wochen und meldet solange TEILSCAN.
  # Regel: laeuft er, bleibt er in Ruhe. Ist er MITTENDRIN und tot, wird sofort fortgesetzt
  # (Cursor, Log anhaengen). Ist er FERTIG, faengt er hoechstens einmal taeglich neu an.
  KK=/tmp/klassen_kontrolle.log
  if [ -f "$REPO/automation/klassen_kontrolle.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KK" 2>/dev/null || echo 0) ))
    KK_N=$(ps -eo args --no-headers | awk '$1 ~ /python3?$/ && $2 ~ /klassen_kontrolle\.py$/' | wc -l)
    if [ "${KK_N:-0}" -eq 0 ]; then
      if [ -s "$KK" ] && ! grep -q "^FERTIG" "$KK" 2>/dev/null; then
        ( cd "$REPO" && setsid flock -n /tmp/lock_klassen_kontrolle.lock \
            python3 automation/klassen_kontrolle.py >> "$KK" 2>&1 9>&- & )
        echo "$(date -u +%H:%M) klassen_kontrolle fortgesetzt"
      elif [ "$ALTER" -gt 86400 ] && ! ( cd "$REPO" && timeout 60 python3 automation/klassen_kontrolle.py --selbsttest > /tmp/klassen_kontrolle_selbsttest.log 2>&1 ); then
        # 14.10.2026: eine neue Runde leert dropship/_klassen/ — nur mit grünem Selbsttest (fremde Listen bleiben stehen)
        echo "$(date -u +%H:%M) ⚠️ klassen_kontrolle Selbsttest rot (/tmp/klassen_kontrolle_selbsttest.log) — keine neue Runde"
      elif [ "$ALTER" -gt 86400 ]; then
        touch "$KK"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
        ( cd "$REPO" && setsid flock -n /tmp/lock_klassen_kontrolle.lock \
            env NEU=1 python3 automation/klassen_kontrolle.py > "$KK" 2>&1 9>&- & )
        echo "$(date -u +%H:%M) klassen_kontrolle neu gestartet"
      fi
    fi
  fi
  BD=/tmp/bilddubletten.log
  if [ -f "$REPO/automation/bilddubletten.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BD" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BD"; then
      touch "$BD"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && HASHCAP=4000 setsid bash -c "exec 9>/tmp/lock_bilddubletten.lock; flock -n 9 || exit 0; exec python3 automation/bilddubletten.py" >> "$BD" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bild-dubletten geprüft"
    fi
  fi
  TL=/tmp/tote_links.log
  if [ -f "$REPO/automation/tote_links.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TL" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$TL"; then
      touch "$TL"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # ZUERST die umbenannten Handles nachziehen, DANN pruefen. Sonst meldet der Waechter
      # jeden Handle-Wechsel (Messversprechen-Fix, Handle-Kuerzung) taeglich als «GELÖSCHT»,
      # obwohl eine 301 greift und das Produkt lebt — ein Bericht mit Dauerbefund wird nicht
      # mehr gelesen. Das Nachziehen ist rein mechanisch (301-Ziel muss ACTIVE sein);
      # ein ECHTER toter Link bleibt liegen und gehoert dem Bericht.
      ( cd "$REPO" && setsid sh -c 'python3 automation/interne_links_nachziehen.py; python3 automation/tote_links.py' >> "$TL" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) interne-links nachgezogen + tote-links geprüft"
    fi
  fi
  # 🛡️ GOOGLE-/WERBEKANAL-SÄUBERER, einmal täglich, LIVE über die letzten 7 Tage (02.09.2026).
  # Stand bis heute in KEINER Startliste und las /tmp/export.jsonl vom 30.08. — 18 Feuerzeuge
  # und 10 Rauchartikel aus späteren Importen standen unbemerkt bei Google, 37 in TikTok/
  # Facebook/Pinterest. Die Importer publizieren in alle sechs Kanäle; dieser Lauf holt
  # Rauch/Waffe/Erotik aus allen VIER Werbekanälen, Refurb/Marke nur aus Google.
  GS=/tmp/google_kanal_saeubern.log
  if [ -f "$REPO/automation/google_kanal_saeubern.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$GS" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$GS"; then
      touch "$GS"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # 01.12.2026: Kanarienvögel der Rauchzubehör-Regel VOR dem scharfen Lauf (Kfz-«Zigarettenanzünder» ist Zubehör, die Ware «Zigarettenanzünder» nicht; 3 Mutationen rot).
      ( cd "$REPO" && timeout 60 python3 automation/google_kanal_saeubern_test.py >/dev/null 2>&1 ) \
        || echo "$(date -u +%H:%M) ⚠️ SÄUBERER-KANARIEN rot (automation/google_kanal_saeubern_test.py) — Rauchzubehör-Regel prüfen"
      ( cd "$REPO" && SEIT=7 setsid bash -c "exec 9>/tmp/lock_google_kanal_saeubern.lock; flock -n 9 || exit 0; exec python3 automation/google_kanal_saeubern.py" >> "$GS" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) google-kanal-saeuberer (live, 7 Tage) gestartet"
    fi
  fi
  # BILD-ZU-KLEIN-NACHLAUF, einmal täglich: 642 aktive Produkte hatten am 25.08.2026 KEIN
  # Bild >=500x500 (Merchant-Vorwarnung «Image too small»). Der Lauf holt CJs Originale nach
  # (Masse aus dem Dateikopf, nur READY wird uebernommen, FAILED wird geloescht) und quittiert
  # «kein-grosses-bild-bei-cj» als ehrliche Endstation. Stoppt selbst bei CJ-Code 16900500.
  BG=/tmp/bild_gross.log
  if [ -f "$REPO/automation/bild_gross_nachladen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BG" 2>/dev/null || echo 0) ))
    # ⚠️ 25.08.2026: Lief der Lauf ins leere CJ-Tagesbudget («0 bearbeitet»), verschenkt das
    # 24-h-Gate einen ganzen Tag — dann reicht 2 h Abstand fuer den naechsten Versuch
    # (Punkte fliessen nach; der Lauf selbst stoppt bei 16900500 sauber).
    GATE=86400
    tail -3 "$BG" 2>/dev/null | grep -q "Tagesbudget erschoepft" && GATE=7200
    if [ "$ALTER" -gt "$GATE" ]; then
      ( cd "$REPO" && CAP=150 setsid bash -c "exec 9>/tmp/lock_bild_gross_nachladen.lock; flock -n 9 || exit 0; exec python3 automation/bild_gross_nachladen.py" >> "$BG" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bild-gross-nachladen gestartet"
    fi
  fi
  # LEERE KOLLEKTIONEN, einmal täglich: Am 21.08.2026 waren 14 im Onlineshop veröffentlichte
  # Kollektionen für Besucherinnen komplett leer (0 kaufbare Produkte) und 3 weitere hatten
  # genau eines — darunter die Kampagnenseite `tiktok-viral` und `picknick-strand` mitten in
  # der Saison. Alle lieferten 200 mit Werbetext und darunter «Keine Produkte gefunden.».
  # ⚠️ `productsCount` ZÄHLT DRAFTS MIT — nach dieser Zahl wären nur 3 von 17 aufgefallen;
  # der Wächter zählt deshalb einzeln mit `status`. Neue Löcher entstehen bei JEDEM Draft-Lauf
  # (keine-lieferanten-ref, Dubletten, Sperr-Tags). Meldet nur — Füllen oder Unveröffentlichen
  # (dann IMMER erst 301-Weiterleitung!) braucht eine Entscheidung.
  # BESTANDSGRÖSSE, einmal täglich: Am 05.09.2026 hat ein fremder Lauf 20'953 Produkte auf
  # Entwurf gesetzt (Kriterium «kein bild-ok»), der aktive Katalog fiel von ~53'300 auf 35'144
  # und 32 Landeseiten mit Verkehr wurden zu 404 — darunter die grösste Produkt-Landeseite des
  # Shops. KEINE der 194 Wachen hat es gemeldet: sie prüfen Klassen INNERHALB der aktiven Ware,
  # keine prüft die ZAHL der aktiven Ware. Gefunden wurde es einen Tag später über den Trichter.
  # Meldet nur; ein Massenschritt in der Gegenrichtung gehört dem Betreiber.
  BG=/tmp/bestandsgroesse.log
  if [ -f "$REPO/automation/bestandsgroesse_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BG" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BG"; then
      touch "$BG"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_bestandsgroesse.lock; flock -n 9 || exit 0; exec python3 automation/bestandsgroesse_wache.py" >> "$BG" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bestandsgroesse geprüft"
    fi
  fi
  KL=/tmp/kollektion_leer.log
  if [ -f "$REPO/automation/kollektion_leer.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KL" 2>/dev/null || echo 0) ))
    # 19.10.2026 (Spähtrupp koll K1/K3): der Lauf HEILT jetzt (SCHARF=1 → koll_leer_heilen: 301 auf gefüllte Nachbarn, dann aus allen Kanälen nehmen,
    # Stand dropship/_koll_leer_stand.json für die Ampel «LEERE-KOLLEKTIONEN») und läuft zweimal täglich (12 h): ein unbekannter Massen-Veröffentlicher stellte am
    # 18.10. 18:57 UTC 52 leere Seiten in den Onlineshop; das Log meldete es, aber niemand las es — 17 h Kundenseiten «Keine Produkte gefunden». Exit 1 bei Rest > 0.
    if [ "$ALTER" -gt 43200 ] || absturz_nachholen "$KL"; then
      touch "$KL"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_kollektion_leer.lock; flock -n 9 || exit 0; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; SCHARF=1 lauf_mit_logstempel $KL 2700 bash automation/shopify_schranke.sh python3 automation/kollektion_leer.py" >> "$KL" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) leere-kollektionen geprüft"
    fi
  fi
  # PHANTOM-WARE IN KOLLEKTIONSTEXTEN, einmal taeglich: Am 08.09.2026 bewarben drei
  # Kollektionstexte mit gemessenem Suchverkehr Ware, die es nicht kaufbar gibt —
  # `camping-kueche` Geschirrspueler von Bosch/Samsung/Whirlpool, `sommer` das
  # «Markgraefin Kleid» (3 Treffer, alle DRAFT), und `frontpage` (die STARTSEITE)
  # «Casio Damenuhren» und «Dolce & Gabbana «The One»». Der Ratgeber-Waechter kennt
  # diese Klasse seit dem 28.08. — aber nur fuer Blogartikel; Kollektionstexte stehen
  # auf JEDER Kategorieseite ueber der Ware und hat nie jemand geprueft. MELDET NUR.
  KTW=/tmp/kollektionstexte_wahrheit.log
  if [ -f "$REPO/automation/kollektionstexte_wahrheit.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KTW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$KTW"; then
      touch "$KTW"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_kollektionstexte_wahrheit.lock; flock -n 9 || exit 0; exec python3 automation/kollektionstexte_wahrheit.py" >> "$KTW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) kollektionstexte-wahrheit geprüft"
    fi
  fi
  # FARBCODES IN DER VARIANTEN-AUSWAHL, einmal täglich gegen LIVE: Am 20.08.2026 stand bei
  # 151 aktiven Produkten der CJ-Artikelcode im Dropdown «Farbe» — «A039 Black», «E7916 White».
  # Titel und Beschreibung waren sauber; die beiden alten Reiniger (farbcode_bereinigen.py,
  # titelcode_entfernen.py) fassen die OPTIONSWERTE nämlich nie an, dabei ist der Code dort für
  # die Kundin unausweichlich — sie MUSS ihn anklicken. Der Importer schreibt sie nicht mehr
  # (cj_category_fill.mjs), aber ältere Läufe und andere Wege legen weiter welche an.
  FO=/tmp/farbcode_optionswerte.log
  if [ -f "$REPO/automation/farbcode_optionswerte.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$FO" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$FO"; then
      touch "$FO"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid env QUELLE=live SEIT=$(date -u -d '3 days ago' +%F) \
          python3 automation/farbcode_optionswerte.py >> "$FO" 2>&1 9>&- & )
      ( cd "$REPO" && setsid env QUELLE=live SEIT=$(date -u -d '3 days ago' +%F) \
          python3 automation/farbcode_rein_melden.py >> "$FO" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) farbcode-optionswerte Live-Nachzug gestartet"
    fi
  fi
  # ADS-KURATION NACHZUG, einmal täglich gegen LIVE: der Export-Lauf deckt nur den
  # Schnappschuss ab, der CJ-Grind legt täglich neue 1-Bild-/Billig-Produkte an — ohne
  # Nachzug wüchse «Over capacity» einfach nach (Backfill-Regel vom 12.08.).
  AK=/tmp/ads_kuration_live.log
  if [ -f "$REPO/automation/google_ads_kuration.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$AK" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$AK"; then
      touch "$AK"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid env QUELLE=live SEIT=$(date -u -d '2 days ago' +%F) \
          python3 automation/google_ads_kuration.py >> "$AK" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) ads_kuration Live-Nachzug gestartet"
    fi
  fi
  # STOREFRONT VON AUSSEN, einmal taeglich (17.09.2026). Das ist der Auftrag, der «so oft
  # wie es geht» wirklich verdient: seit dem 19.08. steht gemessen fest, dass unsere
  # eigene IP eine stundenalte Bot-Cache-Kopie bekommt — 125 Abrufe ueber 50 Minuten
  # lieferten ausnahmslos die alte Startseite. Von hier aus ist die oeffentliche Seite
  # also GRUNDSAETZLICH nicht pruefbar, egal wie oft man es versucht.
  # Der Hetzner-Agent sitzt woanders im Netz. Diese Zeile legt ihm den Auftrag hin; er
  # holt ihn im 5-Minuten-Takt ab, voellig unabhaengig davon, ob ich wach bin.
  # ⚠️ Idempotent ueber einen Zeitstempel — nicht stuendlich 24 Auftraege erzeugen.
  # 📦 FORTURA-BESTAND (24.09.2026): Der Abgleich Feed → Shop hing am Import-Runner und stand seit 21.08. still
  # (34 Tage eingefroren, 248 Varianten verkauften Ware, die Fortura nicht mehr hatte). Eigener Tagesstart, unabhaengig
  # von Import-Pause und Grind-Schalter.
  # ⭐ BEWERTUNGEN NACHHOLEN (24.09.2026, Betreiber «bewertungen push»): 1–3★-Kommentare fuer 2'072 Produkte, die nur
  # 4–5★ zeigen. Ein Lauf dauert Stunden, der Container startet stuendlich neu → fortsetzen, bis das Log FERTIG sagt.
  BN=/tmp/bewertungen_nachholen.log
  if [ -f /tmp/judgeme.env ] && ! letzter_lauf "$BN" | tail -n 3 | grep -q "^FERTIG" \
     && ! ps -eo args --no-headers | awk '$1=="bash" && $2 ~ /bewertungen_nachholen\.sh$/ {f=1} END{exit(f?0:1)}' \
     && ! { tail -n 1 "$BN" 2>/dev/null | grep -q "^PAUSE" && [ $(( $(date +%s) - $(stat -c %Y "$BN") )) -lt 3600 ]; }; then
    ( cd "$REPO" && setsid bash -c "exec 8>&- 9>&-; echo \"START \$(date -u +%FT%TZ) (Aufseher)\"; exec bash automation/bewertungen_nachholen.sh" >> "$BN" 2>&1 & )
    echo "$(date -u +%H:%M) Bewertungen nachholen: fortgesetzt"
  fi
  # 📦 FORTURA-BESTAND → seit 06.10.2026 am RUNDENBEGINN (siehe dort).
  SF=/tmp/storefront_auftrag.stamp
  if [ $(( $(date +%s) - $(stat -c %Y "$SF" 2>/dev/null || echo 0) )) -gt 72000 ]; then
    mkdir -p "$REPO/auftraege/offen"
    TAG=$(date -u +%Y-%m-%d)
    cat > "$REPO/auftraege/offen/storefront-$TAG.json" <<JSON
{
  "id": "storefront-$TAG",
  "typ": "skript",
  "skript": "storefront_wahrheit.mjs",
  "warum": "Taegliche Pruefung der oeffentlichen Seite von einer ECHTEN Besucher-IP. Von unserer eigenen IP ist sie nicht pruefbar (Bot-Cache, 19.08. gemessen). Handy-Breite, weil 77 % des Verkehrs Handy ist."
}
JSON
    ( cd "$REPO" && git add auftraege >/dev/null 2>&1 \
      && git -c user.name=luxe-keepalive -c user.email=keepalive@luxestyle.ch \
           commit -q -m "Storefront-Pruefung $TAG fuer den Hetzner-Agenten [skip ci]" >/dev/null 2>&1 \
      && ( git push -q origin HEAD:claude/luxestyle-status-tztnn1 >/dev/null 2>&1 \
           || echo "$(date -u +%H:%M) Storefront-Auftrag liegt lokal, Autocommitter nimmt ihn mit" ) )
    touch "$SF"
    echo "$(date -u +%H:%M) Storefront-Auftrag $TAG an den Agenten uebergeben"
  fi

  # KANAL-ZUSAGEN, einmal taeglich (17.09.2026). Am 10.08. wurde «Gratis-Versand ab
  # CHF 65» aus dem Theme entfernt — auf dem oeffentlichen Pinterest-Profil stand es am
  # 17.09. immer noch, fuenf Wochen spaeter. Der Grund ist strukturell: die Korrektur
  # durchsuchte den SHOP, und Kanaele sind kein Shop. Captions und Pin-Texte liegen in
  # CSV-Warteschlangen, in die nie ein Waechter gesehen hat.
  # Rein LESEND — er meldet, er aendert nichts. Deshalb braucht er kein Schloss.
  # Stand 17.09.: 24 Fundstellen, davon 0 noch ausstehend (alle posted/skip). Meldet
  # sich erst wieder, wenn eine Zeile mit falscher Zusage RAUSGEHEN koennte.
  KZ=/tmp/kanal_zusagen.log
  if [ -f "$REPO/tools/kanal_zusagen_pruefen.py" ]; then
    if [ $(( $(date +%s) - $(stat -c %Y "$KZ" 2>/dev/null || echo 0) )) -gt 86400 ]; then
      touch "$KZ"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      python3 "$REPO/tools/kanal_zusagen_pruefen.py" > "$KZ" 2>&1
      OFFEN=$(grep -o "GEHT NOCH RAUS: [0-9]*" "$KZ" | head -1 | grep -o "[0-9]*")
      # Nur melden, wenn wirklich etwas rausgehen koennte — sonst ist es Rauschen,
      # und Rauschen macht eine Meldung unglaubwuerdig (Lehre Betreiber-Ampel).
      [ "${OFFEN:-0}" -gt 0 ] && echo "$(date -u +%H:%M) ⚠️ KANAL-ZUSAGEN: $OFFEN wartende Zeile(n) mit veralteter Zusage — $KZ"
    fi
  fi
  # ZWEITES GEHIRN, taeglich: prueft den eigenen Bestand gegen die teuer gelernten Lehren
  # (tools/zweites_gehirn.py). Gemeldet wird NUR, was seit der Grundlinie NEU dazugekommen
  # ist — der Altbestand von 143 Befunden wuerde sonst jeden Tag dieselbe Zeile erzeugen,
  # und «eine Zeile, die sich in jedem Durchgang wiederholt, ist keine Meldung» (29.08.).
  # Der Selbsttest laeuft im Werkzeug VOR jeder Meldung: faengt eine Regel ihren eigenen
  # Koeder nicht, wird gar nichts gemeldet.
  # CJ-BESTELLWACHE alle 2 h. Auftrag Betreiber 17.08.: «sage mir bescheid wen was änderet».
  # ⚠️ GEFUNDEN 17.09. vom zweiten Gehirn: dieses Skript stand in KEINER Startliste, und
  # dropship/_cj_order_watch_state.json wurde zuletzt am 24.08. geschrieben — dreieinhalb
  # Wochen alt. Die Bestell-Ampel liest genau diese Datei fuer die Spalte «LX-Stand».
  # Schaden bisher keiner (0 offene Bestellungen), aber bei der naechsten Bestellung haette
  # die Ampel einen drei Wochen alten Stand als aktuellen gemeldet. Wieder die Frage aus
  # Lehre 19.08.: «wer startet DICH?» — hier lautete die Antwort: niemand.
  CJW=/tmp/cj_order_watch.log
  if [ -f "$REPO/automation/cj_order_watch.py" ] && [ -f /tmp/cj_token.json ]; then
    # 12.10.2026 (#1025): zusätzlich SOFORT, wenn der Bestell-Automat einen neuen Auftrag ins Ledger geschrieben hat
    # (Ledger jünger als das Abgleich-Log) — sonst zeigte die Ampel bis zu 2 h «KEIN CJ-Auftrag» für eine Bestellung,
    # die bei CJ längst auf Zahlung wartete.
    if [ $(( $(date +%s) - $(stat -c %Y "$CJW" 2>/dev/null || echo 0) )) -gt 7200 ] \
       || [ "$REPO/dropship/_cj_orders_done.txt" -nt "$CJW" ]; then
      ( cd "$REPO" && python3 automation/cj_order_watch.py > "$CJW" 2>&1 )
      grep -q "AENDERUNG\|ÄNDERUNG" "$CJW" && { echo "$(date -u +%H:%M) 📦 CJ-BESTELLUNG geaendert:"; grep "AENDERUNG\|ÄNDERUNG" "$CJW" | head -5; }
    fi
  fi

  ZG=/tmp/zweites_gehirn.log
  if [ -f "$REPO/tools/zweites_gehirn.py" ]; then
    if [ $(( $(date +%s) - $(stat -c %Y "$ZG" 2>/dev/null || echo 0) )) -gt 86400 ]; then
      touch "$ZG"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      python3 "$REPO/tools/zweites_gehirn.py" --wacht > "$ZG" 2>&1
      NEUE=$(grep -o "· [0-9]* NEU" "$ZG" | head -1 | grep -o "[0-9]*")
      [ "${NEUE:-0}" -gt 0 ] && { echo "$(date -u +%H:%M) ⚠️ ZWEITES GEHIRN: $NEUE neue Regelverstoesse seit der Grundlinie"; grep "NEU \[" "$ZG" | head -5; }
    fi
  fi
  # TÄGLICHE PRÜFUNGEN (07.12.2026, Aufgaben-Wellen): die fünf Nur-lesen-Prüfmodi (Article-JSON-LD, Datenschutz-Kontaktsatz, Puppen/Kinderkanäle,
  # Importer-Preisspanne, Uhren-Datenblatt) in EINEM Werkzeug. Jede behobene Klasse braucht einen Wächter, der auch NEUE Daten erfasst — ohne diesen Block
  # startete sie niemand («wer startet DICH?»). Schreibt nichts im Shop (Repo: nur die Tageszeile des Uhren-Verlaufs); meldet Zeilen, die mit ⚠️ beginnen, und EINE 📊-Zeile (Uhren-Datenblatt).
  # 21.12.2026 IN SCHEIBEN (Prüfer Werbung/Meta One/Inventar): bis dahin lief das Register EINMAL am Tag synchron mit «timeout 900» — am 20.12. riss der Deckel
  # den Lauf nach 30 von 140 Einträgen ab (ohne Schlusszeile), alles ab Platz 31 lief nie (ADS-TAGESSTAND, META-ONE, KONNEKTOREN-WO, INDEX, GOOGLE-PREIS/-TITEL),
  # und der Aufseher stand 15 min still. Jetzt startet dieser Block stündlich EINE Scheibe im Hintergrund (setsid; Sperre, Reihenfolge und Zustand im Werkzeug:
  # jeder Eintrag ≥ 1× in 20 h, seit > 48 h nicht gelaufen = ⚠️ ÜBERFÄLLIG) und meldet die letzte FERTIGE Scheibe genau einmal (das Werkzeug ersetzt das Log erst
  # am Ende, auch nach TERM). Kommt 26 h lang keine fertige Scheibe, obwohl der Block seit ≥ 2 h läuft (Werkzeug stürzt beim Laden ab), meldet der Block selbst ⚠️
  # (höchstens alle 6 h). Stand ansehen: python3 tools/taegliche_pruefungen.py --stand. ⚠️ Bash liest diese Schleife aus dem Speicher — wirkt erst nach einem
  # NEUSTART des Aufsehers. Rückweg: den Block aus einem Commit vor dem 21.12.2026 zurückholen (das Werkzeug läuft ohne --log weiter als EINE Scheibe ≤ 870 s).
  # Der Selbsttest des Werkzeugs liest den Block zwischen den Marken und führt ihn mit einer Attrappe aus (kehrt zurück, bevor die Scheibe fertig ist; meldet einmal).
  # >>> TAEGLICHE-PRUEFUNGEN-BLOCK
  TP=/tmp/taegliche_pruefungen.log; TPC=/tmp/taegliche_pruefungen.claim; TPG=/tmp/taegliche_pruefungen.gemeldet
  TPA=/tmp/taegliche_pruefungen.aktiv; TPW=/tmp/taegliche_pruefungen.still
  if [ -f "$REPO/tools/taegliche_pruefungen.py" ]; then
    [ -f "$TPA" ] || touch "$TPA"
    if [ -s "$TP" ] && [ "$TP" -nt "$TPG" ] && [ $(( $(date +%s) - $(stat -c %Y "$TP") )) -lt 93600 ]; then
      touch -r "$TP" "$TPG"
      grep -q "^⚠️" "$TP" && { echo "$(date -u +%H:%M) ⚠️ TÄGLICHE PRÜFUNGEN:"; grep "^⚠️" "$TP" | head -5; }
      # 07.12.2026 (uhren-tempo, Folgeaufgabe 3): EINE Zeile je Tag mit der Uhren-Datenblatt-Zahl und dem Tempo — nur die ✅-Zeile (eine ⚠️-Zeile steht schon oben).
      # Rückweg: diese zwei Zeilen (UD=… und case …) löschen; soll auch nichts mehr geschrieben werden: VERLAUF_SCHREIBEN aus UMGEBUNG in tools/taegliche_pruefungen.py nehmen.
      UD=$(grep -m1 "UHREN-DATENBLATT" "$TP" 2>/dev/null)
      case "$UD" in "✅ "*) echo "$(date -u +%H:%M) 📊 ${UD#✅ }" ;; esac
    fi
    if [ $(( $(date +%s) - $(stat -c %Y "$TPC" 2>/dev/null || echo 0) )) -gt 3300 ]; then
      touch "$TPC"
      ( cd "$REPO" && exec setsid bash -c 'exec 8>&- 9>&-; TAEGLICH_BUDGET=1200 exec timeout -k 60 1500 python3 tools/taegliche_pruefungen.py --log "$0"' "$TP" \
          >> /tmp/taegliche_pruefungen_start.log 2>&1 & )
    fi
    if [ $(( $(date +%s) - $(stat -c %Y "$TP" 2>/dev/null || echo 0) )) -gt 93600 ] \
       && [ $(( $(date +%s) - $(stat -c %Y "$TPA") )) -gt 7200 ] \
       && [ $(( $(date +%s) - $(stat -c %Y "$TPW" 2>/dev/null || echo 0) )) -gt 21600 ]; then
      touch "$TPW"
      echo "$(date -u +%H:%M) ⚠️ TÄGLICHE PRÜFUNGEN: seit > 26 h keine fertige Scheibe — tail /tmp/taegliche_pruefungen_start.log; Zustand: tools/taegliche_pruefungen.py --stand"
    fi
  fi
  # <<< TAEGLICHE-PRUEFUNGEN-BLOCK

  # VERSANDAUSSAGEN-LIVE-KONTROLLE alle 3 Tage: Am 17.08. standen 4'356 Produkte WIEDER mit
  # dem alten EU/USA-Block da, obwohl sie im Ledger als erledigt geführt waren (Zombie-
  # Muster vom 15.08., Verursacher unbekannt). Der Live-Modus prüft nach INHALT, nicht nach
  # Ledger — er findet also jede Wiederauferstehung und tilgt sie.
  VL=/tmp/versand_live.log
  if [ -f "$REPO/automation/versandaussagen_wahrheit.py" ]; then
    if ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2=="automation/versandaussagen_wahrheit.py"{n++} END{exit(n?0:1)}'; then
      # ⚠️ 17.08.: Ein reiner Alterscheck liess einen GEKILLTEN Lauf 3 Tage liegen (Log war
      # frisch, Prozess tot, 2'356 Produkte blieben falsch). Abgeschlossen ist ein Lauf nur,
      # wenn die Schlusszeile «Produkte geschrieben:» im Log steht — sonst sofort fortsetzen.
      ALTER=$(( $(date +%s) - $(stat -c %Y "$VL" 2>/dev/null || echo 0) ))
      START=0
      if ! grep -q "Produkte geschrieben:" "$VL" 2>/dev/null; then START=1
      elif [ "$ALTER" -gt 259200 ]; then mv "$VL" "$VL.alt" 2>/dev/null; START=1; fi
      # ⚠️ EIN Schloss fuer ALLE Schreiber auf descriptionHtml (03.09.2026).
      # Jeder Schreiber hatte seinen EIGENEN Lockfile — das verhindert nur seinen
      # eigenen Doppelstart, nicht zwei VERSCHIEDENE Werkzeuge auf demselben Feld.
      # Gemessen: versandaussagen und trust_baustein liefen gleichzeitig; trust haelt
      # seinen Seitentext bis zu 15 s, in dieser Luecke schreibt es die eben gemachte
      # Reparatur zurueck (Zombie-Klasse 15.08.). Dieselbe Lehre wie post_guard:
      # EIN Lock, EIN Ledger — nie ein eigener Lockfile je Werkzeug.
      # ⚠️⚠️ 08.09.2026: Dieser Kommentarblock stand ZWISCHEN «bash -c \» und seinem
      # Argument. Ein Backslash-Zeilenumbruch klebt die naechste Zeile an — und das war
      # ein Kommentar. Folge: `bash: -c: option requires an argument`, der Lauf startete
      # 166-mal NICHT, und die Zeile darunter meldete trotzdem «gestartet». Ein Kommentar
      # gehoert VOR das Kommando, nie in eine fortgesetzte Zeile.
      # 27.12.2026: Das Schloss nimmt das Skript jetzt SELBST, erst beim Schreiben. Aussen gehalten blockierte es > 35 min lang alle
      # anderen Text-Schreiber, waehrend nur gelesen wurde, und der Lauf starb vor dem Ende am Container-Neustart (seit 23.12. nie fertig).
      if [ "$START" = 1 ]; then
        ( cd "$REPO" && setsid bash -c \
            "QUELLE=live IGNORIERE_LEDGER=1 exec python3 -u automation/versandaussagen_wahrheit.py" \
            >> "$VL" 2>&1 9>&- & )
        echo "$(date -u +%H:%M) versandaussagen Live-Kontrolle gestartet"
      fi
    fi
  fi
  # PRODUKTDETAILS-FLOSKEL (04.09.2026): «Material: hochwertiges Material» ist eine Werbefloskel
  # in einem FAKTENFELD. Gemessen sind alle 124 Faelle eine TEILMENGE der 150 doppelten Bloecke:
  # der erste Block ist sauber, die Floskel steht im zweiten. Deshalb laeuft dieser Lauf VOR
  # produktdetails_vereinen — sonst uebernimmt die Vereinigung die Floskel in den Sammelblock.
  # ⚠️ LISTE ignoriert bewusst das Ledger: alle 124 standen als «erledigt» quittiert und trugen
  # die Floskel trotzdem live. Eine Quittung sagt, was einmal geschrieben wurde, nicht was gilt.
  PDF="$REPO/dropship/_klassen/floskel-hochwertiges-material.txt"
  PDW=/tmp/pd_wahrheit.log
  # ⚠️ 23.09.2026 (Audit): Hier stand «flock -n 9 || exit 0» — bei belegter Text-Sperre endete der
  # Start still, und das Log zählte trotzdem 1'091× «gestartet» (letzter echter Lauf 22.09. 02:09).
  # Jetzt: Sperre VORHER prüfen und ehrlich «wartet» loggen; Kandidaten LIVE (QUELLE=live) statt der
  # veralteten Arbeitsliste (93 Zeilen, live 228); höchstens alle 4 h ein Lauf.
  PDST=/tmp/_pd_wahrheit_start
  if [ -f "$REPO/automation/produktdetails_wahrheit.py" ] \
     && [ $(( $(date +%s) - $(stat -c %Y "$PDST" 2>/dev/null || echo 0) )) -gt 14400 ]; then
    if ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2=="automation/produktdetails_wahrheit.py"{n++} END{exit(n?0:1)}'; then
      if flock -n /tmp/lock_produkttext.lock true; then
        touch "$PDST"
        ( cd "$REPO" && setsid bash -c \
            "exec 8>&-; exec 9>/tmp/lock_produkttext.lock; flock -w 60 9 || exit 0; MODUS=floskel CAP=300 QUELLE=live exec python3 automation/produktdetails_wahrheit.py" \
            >> "$PDW" 2>&1 9>&- & )
        echo "$(date -u +%H:%M) produktdetails_wahrheit (Floskel, live) gestartet"
      else
        echo "$(date -u +%H:%M) produktdetails_wahrheit wartet: Text-Lock belegt"
      fi
    fi
  fi
  # PRODUKTDETAILS NACHMESSEN (08.09.2026): MELDET NUR — und laeuft bewusst VOR der
  # Vereinigung. Grund: Der Zombie ist belegt (506 «vereint»-Quittungen auf 150 Produkte, kein
  # einziges «live-schon-sauber»), der Verursacher aber nicht benannt. Wer den Block
  # zurueckschreibt, hinterlaesst dabei eine MINUTE in updatedAt — und die Vereinigung wuerde
  # genau diese Spur ueberschreiben. Erst messen, dann reparieren.
  PDNM=/tmp/pd_nachmessen.log
  # ⚠️ 14.09.: Dieser Melder hatte KEIN Tages-Tor und lief jede Runde neu — 137 Vollmessungen
  # ueber 593 Produkte in sechs Tagen (Shopify-Eimer), und seit dem Text-Hash-Ledger je Lauf 593
  # Zeilen. Eine Falle misst einmal am Tag; ein Fenster von 24 h reicht, um den Schreiber zu nennen.
  PDNM_ALTER=$(( $(date +%s) - $(stat -c %Y "$PDNM" 2>/dev/null || echo 0) ))
  if [ -f "$REPO/automation/produktdetails_nachmessen.py" ] && [ -s "$REPO/dropship/_klassen/produktdetails-doppelt.txt" ] && [ "$PDNM_ALTER" -gt 72000 ]; then
    if ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2=="automation/produktdetails_nachmessen.py"{n++} END{exit(n?0:1)}'; then
      ( cd "$REPO" && setsid bash -c "exec python3 automation/produktdetails_nachmessen.py" >> "$PDNM" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) produktdetails_nachmessen (Falle) gestartet"
    fi
  fi
  # PRODUKTDETAILS DOPPELT (04.09.2026): Der Block «Produktdetails» stand bei 1'542 aktiven
  # Produkten ZWEIMAL untereinander, teils mit widersprüchlichem Material. Das Werkzeug gibt es
  # seit dem 11.08. — es las aber /tmp/export.jsonl (Stand 30.08.) und meldete deshalb täglich
  # «0 doppelte Blöcke», während die Klasse live 1'542 gross war. ⚠️ Ein Werkzeug, dessen Quelle
  # veraltet, meldet Vollzug über eine Vergangenheit. Es liest jetzt die Arbeitsliste des
  # täglichen Klassen-Vollscans (LISTE) und holt jeden Text unmittelbar vor dem Schreiben LIVE.
  # Läuft unter dem GETEILTEN Produkttext-Schloss — zwei Massen-Schreiber auf descriptionHtml
  # sind die Zombie-Klasse vom 15.08.
  PDL="$REPO/dropship/_klassen/produktdetails-doppelt.txt"
  PDV=/tmp/pd_vereinen.log
  # 22.09.2026: nur starten, wenn der geteilte Text-Lock FREI ist — sonst meldete der Block alle 2 Min
  # «gestartet», waehrend `flock -n` im Kind sofort mit exit 0 endete (Reparaturlauf hielt den Lock stundenlang).
  if [ -f "$REPO/automation/produktdetails_vereinen.py" ] && [ -s "$PDL" ] && flock -n /tmp/lock_produkttext.lock true 2>/dev/null; then
    if ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2=="automation/produktdetails_vereinen.py"{n++} END{exit(n?0:1)}'; then
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_produkttext.lock; flock -n 9 || exit 0; LISTE=dropship/_klassen/produktdetails-doppelt.txt LEDGER=dropship/_produktdetails_vereint4.txt exec python3 automation/produktdetails_vereinen.py" \
          >> "$PDV" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) produktdetails_vereinen gestartet"
    fi
  fi
  # TRUST-BAUSTEIN-WAHRHEIT (02.09.2026): «✅ Geprüfte Qualität» → «✅ Geprüfte Angaben» in den
  # Produkttexten (über 10'000; JSON-LD und Google-Feed lesen product.description roh, die
  # Laufzeit-Ausblendung im Theme hilft dort nicht). Läuft in Chargen von 2500 bis die
  # Schlusszeile «FERTIG:» im Log steht (Index erschöpft); danach Ruhe.
  # ⚠️ REIHENFOLGE (04.09.2026): Dieser Block steht bewusst ZULETZT unter dem geteilten
  # Produkttext-Schloss. Alle Schreiber nehmen es mit «flock -n» — wer zuerst startet,
  # gewinnt, die anderen treten sofort ab. Mit 21'949 kosmetischen Faellen und CAP=2500
  # hielt dieser Lauf das Schloss ~40 Minuten und die KLEINEN, endlichen Klassen kamen
  # nie an die Reihe. Endliche Klassen zuerst, der Dauerlaeufer zuletzt — und mit
  # kleinerer Charge, damit er das Schloss oefter freigibt.
  TB=/tmp/trust_baustein.log
  if [ -f "$REPO/automation/trust_baustein_wahrheit.py" ]; then
    if ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2=="automation/trust_baustein_wahrheit.py"{n++} END{exit(n?0:1)}'; then
      if ! grep -q "^FERTIG:" "$TB" 2>/dev/null; then
        ( cd "$REPO" && setsid bash -c \
            "exec 9>/tmp/lock_produkttext.lock; flock -n 9 || exit 0; CAP=1200 exec python3 automation/trust_baustein_wahrheit.py" \
            >> "$TB" 2>&1 9>&- & )
        echo "$(date -u +%H:%M) trust_baustein_wahrheit gestartet"
      fi
    fi
  fi
  # DATEISPEICHER (04.09.2026, Betreiber «datei speicher regeln»): Der Shopify-Dateispeicher
  # ist voll — seit dem 01.09. scheitert JEDER Upload in die Dateien-Bibliothek mit
  # FILE_STORAGE_LIMIT_EXCEEDED (TikTok-Queue, Befehlskanal, Kundinnenfotos). Gemessen sind
  # die 4'000 neuesten Dateien ausnahmslos Produktbilder aus dem September (912 MB); der
  # Grind legt ~1 GB pro Tag an. Der grösste sicher löschbare Block sind die Medien der
  # BigBuy-ENTWÜRFE — der Lieferant ist seit dem 10.07. abgeschaltet (Betreiber-Entscheid),
  # die Ware ist nicht kaufbar, und das PRODUKT bleibt vollständig bestehen; gelöscht wird
  # nur das Bildmaterial. ⚠️ Der Lauf fasst NIE ein aktives Produkt an (Prüfung am Objekt).
  DSL=/tmp/dateispeicher.log
  if [ -f "$REPO/automation/dateispeicher_aufraeumen.py" ]; then
    if ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2=="automation/dateispeicher_aufraeumen.py"{n++} END{exit(n?0:1)}'; then
      # Tor auf dem ZUSTAND, nicht auf dem Log (05.09.): «Klasse vollstaendig durchlaufen» stand
      # im Log vom Lauf UNTER dem Stichtag — das Log ist ein Zeugnis ueber die Vergangenheit.
      # Das Skript selbst haelt in /tmp/dateispeicher_klassen_fertig.txt fest, welche Klasse
      # OHNE Abkuerzung durch ist; erst wenn alle drei (KLASSEN-Standard im Skript) dort
      # stehen, gibt es nichts mehr zu tun.
      if [ "$(sort -u /tmp/dateispeicher_klassen_fertig.txt 2>/dev/null | grep -c .)" -lt 3 ]; then
        ( cd "$REPO" && setsid bash -c \
            "exec 9>/tmp/lock_dateispeicher.lock; flock -n 9 || exit 0; DRY=0 CAP=2500 PARALLEL=4 exec python3 automation/dateispeicher_aufraeumen.py" \
            >> "$DSL" 2>&1 9>&- & )
        echo "$(date -u +%H:%M) dateispeicher_aufraeumen gestartet"
      fi
    fi
  fi
  # CH-VERSENDBARKEIT SICHTBARER CJ-WARE (03.09.2026, Klasse Bestellung #1016): Klingen/Schärfer, Such-
  # Landeseiten, Hype, Bestseller per freightCalculate CN→CH; ohne Option → DRAFT + cj-nicht-versendbar-ch.
  # Läuft gegen den geteilten CJ-Eimer langsam (~1–2/min) und stirbt mit jedem Container-Neustart —
  # der Aufseher startet ihn neu, bis ein Lauf «FERTIG: geprüft 0» meldet (keine Kandidaten mehr).
  VS=/tmp/cj_versand_ch_sichtbar.log
  if [ -f "$REPO/automation/cj_versand_ch_sichtbar.py" ] && [ -f /tmp/cj_token_shared.txt ]; then
    if ! ps -eo args --no-headers | awk '$1 ~ /python3$/ && $2=="automation/cj_versand_ch_sichtbar.py"{n++} END{exit(n?0:1)}'; then
      if ! grep -q "^FERTIG: geprüft 0 " "$VS" 2>/dev/null; then
        ( cd "$REPO" && setsid bash -c \
            "exec 9>/tmp/lock_cj_versand_sichtbar.lock; flock -n 9 || exit 0; FIX=1 exec python3 automation/cj_versand_ch_sichtbar.py" \
            >> "$VS" 2>&1 9>&- & )
        echo "$(date -u +%H:%M) cj_versand_ch_sichtbar gestartet"
      fi
    fi
  fi
  # FAKTENBLOCK-NACHTRAG FUER LANDESEITEN (02.09.2026): cj_specs_backfill.mjs traegt den
  # Produktdetails-Block aus CJ-Daten dort nach, wo Menschen ankommen (dropship/_cj_specs_prio.txt,
  # ShopifyQL-Landeseiten). Kostet CJ-Punkte (~20 je Produkt) → einmal taeglich, LIMIT 30, bis
  # die Schlusszeile «FERTIG:» im Log steht. Log-Alter statt Prozess (Lauf dauert Minuten).
  # 16.12.2026 (Verkaufsklasse 16.12.b): Landeseiten der letzten 30 T ohne Faktenblock VOR die Uhren-Vorrang-Liste (dropship/_cj_specs_besucht.txt),
  # einmal täglich (Datei-Alter 20 h). Rang 1 der Woche (Herren-Uhr mit Automatikwerk, 15 Sitzungen) stand dort auf Zeile 1'708.
  BSV=/tmp/besucht_specs_vorn.log
  if [ -f "$REPO/automation/besucht_specs_vorn.py" ]; then
    BSV_ALTER=$(( $(date +%s) - $(stat -c %Y "$REPO/dropship/_cj_specs_besucht.txt" 2>/dev/null || echo 0) ))
    if [ "$BSV_ALTER" -gt 72000 ]; then
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_besucht_specs_vorn.lock; flock -n 9 || exit 0; exec > \"$BSV\" 2>&1; \
           timeout 1500 python3 automation/besucht_specs_vorn.py --schreiben --tage 30 < /dev/null" 9>&- & )
      echo "$(date -u +%H:%M) besucht_specs_vorn gestartet"
    fi
  fi
  # HAUPTBILD-SICHT (16.12.2026, Klasse «Hauptbild passt nicht»): zählt täglich, wie viele der 300 meistbesuchten Produktseiten (30 T)
  # ein Hauptbild zeigen, das noch keine Sitzung gesichtet hat (dropship/_hauptbild_passt_gesichtet.tsv). Nur lesen; das Urteil braucht
  # eine Sitzung (Kontaktbögen + Read), Anleitung im Kopf von automation/hauptbild_passt_1612.py. Zeile steht in /tmp/hauptbild_sicht.log.
  HBS=/tmp/hauptbild_sicht.log
  if [ -f "$REPO/automation/hauptbild_passt_1612.py" ]; then
    HBS_ALTER=$(( $(date +%s) - $(stat -c %Y "$HBS" 2>/dev/null || echo 0) ))
    if [ "$HBS_ALTER" -gt 72000 ]; then
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_hauptbild_sicht.lock; flock -n 9 || exit 0; exec > \"$HBS\" 2>&1; \
           HB_DIR=/tmp/hauptbild_sicht timeout 900 python3 automation/hauptbild_passt_1612.py --wache < /dev/null" 9>&- & )
      echo "$(date -u +%H:%M) hauptbild_sicht gestartet"
    fi
  fi
  SB=/tmp/cj_specs_backfill.log
  if [ -f "$REPO/automation/cj_specs_backfill.mjs" ] && [ -f "$REPO/dropship/_cj_specs_prio.txt" ]; then
    SB_ALTER=$(( $(date +%s) - $(stat -c %Y "$SB" 2>/dev/null || echo 0) ))
    # ⚠️ 22.09.2026: Hier stand `! grep -q "^FERTIG:" "$SB"` — und NIEMAND setzt das Log je zurueck.
    # Sobald der Lauf einmal «FERTIG» schrieb, war das Tor fuer immer zu: 249 neue Prio-Eintraege
    # der Politur (besuchte Seiten) haetten nie einen Faktenblock bekommen. Die Frage ist nicht
    # «stand da mal FERTIG», sondern «gibt es Prio-Handles ohne Quittung» (prio minus done).
    SB_OFFEN=$(comm -23 <(cat "$REPO/dropship/_cj_specs_prio.txt" "$REPO/dropship/_cj_specs_besucht.txt" 2>/dev/null | grep -v '^#' | cut -f1 | sort -u) <(cut -f1 "$REPO/dropship/_cj_specs_done.txt" 2>/dev/null | sort -u) | wc -l)
    # 05.12.2026: 12-Stunden-Tor → 25 Min. Der Lauf kommt jetzt über den SPECS-ANTEIL (cj_takt.mjs) auch hinter dem Kosten-Vorrang voran, stirbt aber am stündlichen
    # Container-Neustart; mit 12 h Tor startete er pro Tag höchstens zweimal und kam nie weit (Ledger seit 30.11. unverändert). `flock -n` verhindert Doppelläufe.
    if [ "$SB_OFFEN" -gt 0 ] && [ "$SB_ALTER" -gt 1500 ]; then
      # ⚠️ Umleitung HINTER dem Schloss: `>` leert das Log schon beim Einrichten. Ein Lauf, der
      # am `flock -n` scheitert, haette hier gleich zwei Tore zurueckgesetzt — die «FERTIG:»-Zeile
      # waere weg (der Lauf finge von vorn an) und die mtime waere frisch (12-Stunden-Tor).
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_cj_specs_backfill.lock; flock -n 9 || exit 0; exec > \"$SB\" 2>&1; \
           LIMIT=400 exec /opt/node22/bin/node automation/cj_specs_backfill.mjs" 9>&- & )   # 27.09.: 30 → 400 (Prio-Liste um 45k erweitert, Betreiber «push die infos von cj auch in shop»)
      echo "$(date -u +%H:%M) cj_specs_backfill gestartet ($SB_OFFEN offen)"
    fi
  fi
  # GOOGLE-SPERREN DURCHSETZEN, einmal täglich. Am 14.08.2026 standen ALLE 16 Produkte, die
  # wegen von Google selbst gemeldeter Richtlinienverstösse aus dem Kanal genommen worden
  # waren, wieder drin — zurückgeholt von `gfeed_restore.py` (14) und
  # `google_kanal_nachziehen.py` (2). Beide lesen jetzt `google_sperrliste.py`, aber ein
  # dritter Publizierer kann morgen dasselbe tun. Dieser Lauf prüft 17 Produkt-IDs und
  # kostet Sekunden; er ist die Versicherung gegen den Publizierer, den wir noch nicht kennen.
  MS=/tmp/merchant_sperre_durchsetzen.log
  if [ -f "$REPO/automation/merchant_sperre_durchsetzen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$MS" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$MS"; then
      touch "$MS"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_merchant_sperre_durchsetzen.lock; flock -n 9 || exit 0; exec python3 automation/merchant_sperre_durchsetzen.py" >> "$MS" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) merchant_sperre_durchsetzen gestartet"
    fi
  fi
  # BIGBUY-VERSANDFALLE DURCHSETZEN, einmal täglich gegen LIVE (20.08.2026). BigBuy liefert
  # in die CH nur über SEUR ab ~EUR 27.94 Fracht — ein Artikel für CHF 12.90 kostet bei jedem
  # Verkauf rund CHF 20 mehr, als er einbringt. Der Bereinigungslauf vom 10.07. hat ~2'100
  # solcher Artikel gedraftet, ZWEI standen am 20.08. wieder ACTIVE im Google-Kanal — beide
  # im Ledger `_bb_cleanup_done.txt` als erledigt vermerkt und danach von `gfeed_restore.py`
  # bzw. `google_kanal_nachziehen.py` zurückgeholt. Genau die Falle aus §46+23-Audit: ein
  # Einmal-Lauf gegen einen Export plus Erledigt-Ledger schützt NICHT gegen den Publizierer,
  # der danach kommt. Dieser Lauf fragt den LIVE-Stand und kennt kein Ledger.
  BB=/tmp/bb_unrentabel_guard.log
  if [ -f "$REPO/automation/bb_unrentabel_guard.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$BB" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$BB"; then
      touch "$BB"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_bb_unrentabel_guard.lock; flock -n 9 || exit 0; exec python3 automation/bb_unrentabel_guard.py" >> "$BB" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) bb_unrentabel_guard gestartet"
    fi
  fi
  # MEDIZINISCHE ZWECKBESTIMMUNG, einmal täglich über die Neuimporte der letzten 3 Tage.
  # Seit dem 14.08. prüfen `cj_category_fill.mjs` und `cj_sku_import.mjs` schon beim Anlegen
  # (automation/medizin_zweck.mjs) — dieser Lauf ist die zweite Reihe für den Importer, den
  # wir noch nicht kennen, und für Ware, deren Text nachträglich geändert wurde. Er liest
  # bewusst LIVE (SEIT=…) statt aus dem Voll-Export: der Export vom 12.08. kannte das
  # «Kabellose WiFi Otoskop» vom 13.08. nicht, das live im Google-Kanal stand.
  MZ=/tmp/medizin_zweck_guard.log
  if [ -f "$REPO/automation/medizin_zweck_guard.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$MZ" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$MZ"; then
      touch "$MZ"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # 25.09.2026: Nur-Neuimporte (3 Tage) prüfte seit der Grind-Pause 0 Produkte je Lauf — zurückgeholte und nachträglich
      # geänderte Altware lief nie durch (Hallux-Schiene, Hämorrhoidenkissen). Einmal je 7 Tage deshalb der GANZE Bestand.
      MZ_SEIT=$(date -u -d '3 days ago' +%F); MZ_VOLL="$REPO/dropship/_medizin_voll_stand.txt"; MZ_STEMPEL=/dev/null
      MZ_LETZT=$(cat "$MZ_VOLL" 2>/dev/null || echo 2000-01-01)
      if [ "$(date -u -d "$MZ_LETZT" +%s 2>/dev/null || echo 0)" -lt "$(date -u -d '7 days ago' +%s)" ]; then
        MZ_SEIT=2020-01-01; MZ_STEMPEL="$MZ_VOLL"
      fi
      # Stempel erst nach Exit 0 (25.09.2026, Nachtrag 84 — ein Neustart mitten in der Vollrunde verschob sie sonst um 7 Tage).
      ( cd "$REPO" && setsid bash -c "SEIT=$MZ_SEIT python3 automation/medizin_zweck_guard.py && date -u +%F > '${MZ_STEMPEL:-/dev/null}'" \
          >> "$MZ" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) medizin_zweck_guard gestartet"
    fi
  fi
  # TIERSCHUTZ TSchV Art. 76, einmal täglich über die Neuimporte der letzten 3 Tage.
  # Am 16.08. wurden zwei Schock-Halsbänder als Sofortmassnahme gedraftet; am 20.08. standen
  # VIERZEHN solche Geräte aktiv in allen sechs Kanälen — zwölf davon in den sieben Tagen davor
  # neu angelegt, drei am Tag, nachdem eine engere Wache in den Importer geschrieben worden war.
  # Ein Einmal-Ledger meldet bei dieser Klasse «fertig», während der Shop wieder voll davon ist.
  # Meldet nur; Reparatur bewusst mit FIX=1 von Hand, damit niemand blind draftet.
  TS=/tmp/tierschutz_guard.log
  if [ -f "$REPO/automation/tierschutz_guard.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$TS" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$TS"; then
      touch "$TS"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # 25.09.2026: wie Medizin/Waffen — Nur-Neuimporte sehen seit der Grind-Pause fast nichts; je 7 Tage der GANZE Bestand,
      # Stempel erst nach Exit 0 (Nachtrag 84/85).
      TS_SEIT=$(date -u -d '3 days ago' +%F); TS_VOLL="$REPO/dropship/_tierschutz_voll_stand.txt"; TS_STEMPEL=/dev/null
      TS_LETZT=$(cat "$TS_VOLL" 2>/dev/null || echo 2000-01-01)
      if [ "$(date -u -d "$TS_LETZT" +%s 2>/dev/null || echo 0)" -lt "$(date -u -d '7 days ago' +%s)" ]; then
        TS_SEIT=2020-01-01; TS_STEMPEL="$TS_VOLL"
      fi
      ( cd "$REPO" && setsid bash -c "SEIT=$TS_SEIT python3 automation/tierschutz_guard.py && date -u +%F > '$TS_STEMPEL'" \
          >> "$TS" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) tierschutz_guard gestartet"
    fi
  fi
  # 🔎 VERDECKTE ÜBERWACHUNG + WAFFEN, einmal täglich über die Neuimporte der letzten 3 Tage.
  # ⚠️ 28.08.2026 — DER WÄCHTER STAND IN KEINER STARTLISTE. `grep -c ueberwachung_waffen_guard`
  # ergab in fixer_keepalive.sh UND engine_keepalive.sh je 0; sein Ledger stammte vom 14.08.,
  # seither sind 5'421 neue aktive Produkte entstanden. Dieselbe Lücke wie beim Aufseher selbst
  # (Lehre 19.08.: «Wer startet DICH neu?»). Gefunden wurden dabei zwei ACTIVE Geräte im
  # Google-Kanal, die genau deshalb monatelang niemand gesehen hätte: ein Diktiergerät im
  # Armbanduhr-Gehäuse und eine WLAN-Minikamera mit «diskreter Audioaufnahme».
  # Er liest LIVE (SEIT=…), nicht aus /tmp/export.jsonl — der Export ist ein Schnappschuss vom
  # 12.08. und kennt keinen einzigen dieser Fälle. Unbeaufsichtigt nimmt er nur aus dem
  # Google-Kanal und setzt ein Tag; auf DRAFT setzt er ausschliesslich die handverlesenen,
  # bildgeprüften Fälle aus dem festen BILDGEPRUEFT-Verzeichnis im Skript — er kann also nicht
  # von sich aus neue Ware draften.
  UW=/tmp/ueberwachung_waffen_guard.log
  if [ -f "$REPO/automation/ueberwachung_waffen_guard.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$UW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || uw_fortsetzen "$UW" || absturz_nachholen "$UW" || still_gestorben "$UW"; then
      touch "$UW"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # 25.09.2026: Nur-Neuimporte (3 Tage) prüften seit der Grind-Pause 1 Seite je Lauf — Altware mit neuer Regel
      # (Feuerzeug in Pistolenform, Titel ohne Waffenwort) lief nie durch; der geteilte /tmp/export.jsonl trägt KEINEN
      # Beschreibungstext (0 von 49'892), Textanker-Regeln wären dort blind. Einmal je 7 Tage deshalb der GANZE Bestand
      # live. Stempel erst NACH erfolgreichem Lauf (Exit 0): ein Container-Neustart mitten in der Runde (Nachtrag 84)
      # verschiebt sie sonst um eine Woche.
      UW_SEIT=$(date -u -d '3 days ago' +%F); UW_VOLL="$REPO/dropship/_waffen_voll_stand.txt"; UW_STEMPEL=/dev/null
      UW_LETZT=$(cat "$UW_VOLL" 2>/dev/null || echo 2000-01-01)
      if [ "$(date -u -d "$UW_LETZT" +%s 2>/dev/null || echo 0)" -lt "$(date -u -d '7 days ago' +%s)" ]; then
        UW_SEIT=2020-01-01; UW_STEMPEL="$UW_VOLL"
      fi
      # 14.10.2026: SCHARF=1 gilt nur für den Schusswaffen-Zubehör-Teil (Zielfernrohr-Montage, Holster, Zweibein): tagsAdd
      # «waffe-pruefen» → google_sperrtags_durchsetzen nimmt die Ware aus allen Kanälen; Laden bleibt. Ohne SCHARF nur Meldung.
      # 20.10.2026 (Runde 20:25, Ampel «WAFFEN-VOLLLAUF überfällig: 10.10.»): der Wächter schrieb weder eine START- noch eine
      # Schlusszeile — still_gestorben (Log vor dem Container-Start, letzte Zeile nicht FERTIG) und absturz_nachholen sahen
      # ihn deshalb nie; ein im Neustart gestorbener Voll-Lauf blieb bis zum nächsten Tag zu. Jetzt: START-Marke als ERSTE Zeile,
      # FERTIG als LETZTE (nur bei Exit 0, dort auch der Stempel), bei Fehler «Error: … Exit n» (absturz_nachholen) — und das Tor
      # fragt beide Nachholer (je ≤ 3×/Tag).
      UW_MODUS=tag3; [ "$UW_STEMPEL" != /dev/null ] && UW_MODUS=voll
      ( cd "$REPO" && setsid bash -c "echo \"START \$(date -u +%FT%TZ) waffen-guard $UW_MODUS\"; SEIT=$UW_SEIT EXPORT=/nonexistent SCHARF=1 python3 automation/ueberwachung_waffen_guard.py; rc=\$?; if [ \$rc = 0 ]; then date -u +%F > '$UW_STEMPEL'; echo \"FERTIG waffen-guard $UW_MODUS\"; else echo \"Error: ueberwachung_waffen_guard Exit \$rc ($UW_MODUS)\"; fi" \
          >> "$UW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) ueberwachung_waffen_guard gestartet ($UW_MODUS)"
    fi
  fi
  # 🧾 KASSEN-SENTINEL, alle 12 h (21.10.2026): hat jede Sorte Ware (Standort × Versandprofil × Neueste) an der Kasse einen Versandtarif nach CH und LI?
  # Anlass: Hoodie + Jutebeutel «selbst gestalten» lagen 25 h im Druck-Profil OHNE Tarif (Bestand am Printful-Standort), nur ein Absturz fiel auf.
  # Eine Zufallsstichprobe findet das nicht (148 von 150 = General/Shop location) — der Wächter schichtet. Exit 1 = Befund (FERTIG-Zeile, kein
  # Nachholen), Exit >= 2 = Fehler. Stand dropship/_kassen_sentinel.json, Ampel «KASSEN-SENTINEL: …».
  KSN=/tmp/kassen_sentinel.log
  if [ -f "$REPO/automation/kassen_sentinel.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$KSN" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 43200 ] || absturz_nachholen "$KSN" || still_gestorben "$KSN"; then
      touch "$KSN"
      ( cd "$REPO" && setsid bash -c "echo \"START \$(date -u +%FT%TZ) kassen-sentinel\"; timeout 900 python3 -u automation/kassen_sentinel.py; rc=\$?; if [ \$rc -le 1 ]; then echo \"FERTIG kassen-sentinel (Exit \$rc)\"; else echo \"Error: kassen_sentinel Exit \$rc\"; fi" \
          >> "$KSN" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) kassen_sentinel gestartet"
    fi
  fi
  # 🔤 CJ-SKU-FORMEN, einmal täglich (20.10.2026): Vollmessung fand 3'466 nackte CJ-SKUs («CJYDQXHB00011-BROWN-39»), die der Bestellmotor und
  # mehrere Wächter nicht erkannten. Die Erkennung steht jetzt in automation/cj_sku.py; diese Wache prüft die Neuimporte der letzten 3 Tage auf
  # unbekannte Formen und den Code-Kanarienvogel (Selbsttest + Einbindung in alle Verbraucher) und schreibt dropship/_cj_sku_stand.json,
  # die Betreiber-Ampel meldet «CJ-SKU: …». Exit 1 = Befund (kein Absturz: FERTIG-Zeile, kein Nachholen), Exit ≥ 2 = Fehler.
  CSW=/tmp/cj_sku_wache.log
  if [ -f "$REPO/automation/cj_sku_wache.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$CSW" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$CSW" || still_gestorben "$CSW"; then
      touch "$CSW"
      ( cd "$REPO" && setsid bash -c "echo \"START \$(date -u +%FT%TZ) cj-sku-wache\"; python3 -u automation/cj_sku_wache.py; rc=\$?; if [ \$rc -le 1 ]; then echo \"FERTIG cj-sku-wache (Exit \$rc)\"; else echo \"Error: cj_sku_wache Exit \$rc\"; fi" \
          >> "$CSW" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) cj_sku_wache gestartet"
    fi
  fi
  # 🏷️ BILD-ALT-TEXTE der Neuimporte, einmal täglich über die letzten Tage (20.08.2026).
  # Warum zusätzlich zu `alt_text_backfill.mjs` weiter unten: der sortiert CREATED_AT
  # ABSTEIGEND und merkt sich einen Cursor. Neue Produkte entstehen aber genau VORNE in
  # dieser Sortierung — also hinter dem Cursor, der dort längst vorbeigelaufen ist. Ein
  # Neuestes-zuerst-Sweep mit Cursor kann deshalb NIE etwas sehen, was nach seinem Start
  # angelegt wurde. Am 18.08. um 23:41 schrieb er zudem «FERTIG» ins Log, und der
  # ^FERTIG-Test im Node-Block startet einen so quittierten Lauf nie wieder. Ab da lief kein
  # Alt-Text-Nachfüller mehr, während der CJ-Grind täglich rund 2'000 Produkte nachlegte:
  # 5'739 aktive Produkte ab dem 17.08. trugen je genau EINEN Alt-Text statt sechs bis acht,
  # und bei rund 9 % von ihnen war ausgerechnet das HAUPTBILD das leere — das Bild der
  # Kollektionskachel, des Warenkorbs, der Google-Bildersuche und des Merchant-Feeds.
  # Dieser Lauf arbeitet deshalb über ein ZEITFENSTER gegen LIVE statt über einen Cursor
  # (dieselbe Bauart wie medizin_zweck_guard) und kennt kein dauerhaftes Erledigt-Zeichen.
  AT=/tmp/alt_texte_nachziehen.log
  if [ -f "$REPO/automation/alt_texte_nachziehen.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$AT" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$AT"; then
      touch "$AT"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c \
          "exec 9>/tmp/lock_alt_fenster.lock; flock -n 9 || exit 0; exec python3 automation/alt_texte_nachziehen.py" \
          >> "$AT" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) alt_texte_nachziehen gestartet"
    fi
  fi
  # DESIGNZWANG der «Selbst gestalten»-Produkte, einmal täglich nachziehen (14.08.2026).
  # Der Schutz liegt in vier Theme-Dateien (blocks/buy-buttons, sections/product-information,
  # snippets/quick-add, snippets/cart-summary). Ein Horizon-Update überschreibt genau solche
  # Dateien und würde den Schutz still entfernen — die Startseite sähe unverändert aus, aber
  # jedes POD-Produkt wäre wieder ohne Druckdatei kaufbar. Das Skript ist idempotent: es liest
  # die vier Dateien, findet die Marke LSPOD-DESIGNZWANG und tut nichts. Nur wenn die Marke
  # fehlt, schreibt es sie zurück. Kostet eine Abfrage pro Tag.
  PD=/tmp/pod_designzwang.log
  if [ -f "$REPO/automation/pod_designzwang.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$PD" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$PD"; then
      touch "$PD"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_pod_designzwang.lock; flock -n 9 || exit 0; exec python3 automation/pod_designzwang.py" >> "$PD" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) pod_designzwang gestartet"
    fi
  fi
  # VERSANDPROFILE einmal täglich prüfen (14.08.2026). Gelato und Printful legen jedes neu
  # synchronisierte POD-Produkt automatisch in ihr Format-Profil. Steht dort ein CH-Tarif
  # über 0.00, addiert Shopify ihn zum Tarif des Standardprofils — ein einziger solcher
  # Artikel im Korb kippt dann den «Gratis-Versand ab CHF 50», den Ankündigungsleiste,
  # Produktseite und Warenkorb-Balken versprechen. Genau so waren 166 Varianten betroffen.
  # Das Skript holt jede ACTIVE-Variante aus solchen Profilen ins Standardprofil zurück und
  # ist idempotent: ist nichts Neues dazugekommen, findet es 0 und schreibt nichts.
  VP=/tmp/versandprofil_poster.log
  if [ -f "$REPO/automation/versandprofil_poster.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VP" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$VP"; then
      touch "$VP"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # 24.09.2026: «--scharf» stand AUSSERHALB der bash-c-Zeichenkette — bash nahm es als $0, Python bekam es nie.
      # Der Wächter lief so seit seinem Einbau nur als Probelauf («Probelauf. Mit --scharf schreiben.»).
      ( cd "$REPO" && setsid bash -c "exec 9>/tmp/lock_versandprofil_poster.lock; flock -n 9 || exit 0; exec python3 automation/versandprofil_poster.py --scharf" >> "$VP" 2>&1 9>&- & )
      echo "$(date -u +%H:%M) versandprofil_poster gestartet"
    fi
  fi
  # VERSANDSCHWELLE gegen RABATTE prüfen, einmal täglich (14.08.2026). Shopify misst die
  # Bedingung «Gratis-Versand ab …» am Betrag NACH Abzug der Rabatte. Der Automatik-Rabatt
  # «2+ Artikel -10%» drückte deshalb Körbe mit CHF 50.00–55.55 Warenwert unter die Schwelle:
  # die Leiste versprach Gratis-Versand, die Kasse verlangte CHF 7.00. Behoben, indem die
  # Bedingung auf 45.00 = 50.00 × 0.9 steht. Sie bricht wieder, sobald jemand einen
  # AUTOMATIK-Rabatt über 10 % anlegt. Deshalb NUR PRÜFEN, nicht selbst nachziehen — ein
  # Skript, das die Schwelle einem 30-%-Rabatt hinterherzieht, verschenkt still den Versand.
  VR=/tmp/versandschwelle_rabatt.log
  if [ -f "$REPO/automation/versandschwelle_rabatt.py" ]; then
    ALTER=$(( $(date +%s) - $(stat -c %Y "$VR" 2>/dev/null || echo 0) ))
    if [ "$ALTER" -gt 86400 ] || absturz_nachholen "$VR"; then
      touch "$VR"   # 21.09.2026: Anspruch VOR dem Start — die Tor-Frage ist das Log-Alter, und ein Lauf, der erst nach Minuten schreibt (oder am Shopify-Platz wartet), wurde nach 120 s ein zweites Mal gestartet (Bewertungs-Import 2x gemessen)
      # ⚠️ 21.09.2026: Hier stand `|| echo "⚠️ Versandschwelle passt nicht …"` — bei JEDEM Exit≠0.
      # Ein Absturz (Drossel, Token, Netz) und der echte Fachbefund lieferten beide Code 1, und
      # das Log meldete seit dem 10.09. TAEGLICH eine Abweichung, die es nie gab (jeder
      # gelungene Lauf sagt «OK — nichts zu tun»). Ein Wrapper, der aus jedem Fehler den
      # Fachbefund macht, erfindet Befunde. Jetzt: Exit 3 = Abweichung, sonst «nicht messbar».
      ( cd "$REPO" && python3 automation/versandschwelle_rabatt.py --pruefen >> "$VR" 2>&1; rc=$?
        case $rc in
          0) ;;
          3) echo "$(date -u +%F\ %H:%M) ⚠️ Versandschwelle passt nicht mehr zum höchsten Automatik-Rabatt — repariere (--scharf)" >> "$VR"
             # 22.09.2026: Der Befund stand nur hier im Log, und niemand las ihn. Gemessen 22.09.: Tarif ≥45 AUS,
             # ≥50 AN (nach dem 21.09. 22:13 umgestellt, kein Eintrag) → Totzone Warenwert 50.00–55.55 zahlte
             # CHF 7 trotz Zusage «Gratis ab 50». Die Rechnung ist deterministisch (beworben × (1 − Rabatt)) und
             # vom Betreiber am 14.08./15.09. so entschieden → der Wächter darf sie selbst wiederherstellen.
             python3 automation/versandschwelle_rabatt.py --scharf >> "$VR" 2>&1 \
               && echo "$(date -u +%F\ %H:%M) ✅ Versandschwelle wiederhergestellt" >> "$VR" \
               || echo "$(date -u +%F\ %H:%M) ⚠️ Versandschwelle NICHT repariert (Exit $?)" >> "$VR" ;;
          *) echo "$(date -u +%F\ %H:%M) ⚠️ versandschwelle_rabatt NICHT MESSBAR (Exit $rc, meist Drossel) — kein Fachbefund" >> "$VR" ;;
        esac )
      echo "$(date -u +%H:%M) versandschwelle_rabatt geprüft"
    fi
  fi
  # 🎯 PRIORITÄTSFENSTER 16:00–17:00 UTC (15.08.2026, teuer gelernt): Das CJ-Punktebudget
  # resetted um 16:00 UTC, und die vier Grind-Runner frassen es binnen Minuten weg — die
  # Prio-Jobs (Schulstart-Import, Variantenbilder) standen dadurch TAGELANG auf PAUSE, obwohl
  # sie jeden Durchlauf brav neu starteten. Im Fenster: Runner-Wrapper beenden (laufende
  # Node-Kinder klingen aus, das kostet nur einen Batch) und NICHT neu starten; der N-Block
  # oben startet die Prio-Jobs im 2-Min-Takt, die dann konkurrenzlos ziehen. Ab 17:00 läuft
  # der Grind normal weiter. Fenster entfällt, sobald beide Prio-Logs FERTIG melden.
  PRIO_OFFEN=0
  grep -q "^FERTIG" /tmp/schulstart_import.log 2>/dev/null || PRIO_OFFEN=1
  grep -q "^FERTIG" /tmp/cj_variantenbild.log 2>/dev/null || PRIO_OFFEN=1
  # 03.09.2026: Pause auch auf Zuruf (dropship/_GRIND_PAUSE_BIS = UTC-Epoche), dieselbe Regel wie in
  # engine_keepalive.sh — sonst startet DIESER Block die Runner 20 Minuten nach dem Stopp wieder.
  PAUSE_ZURUF=0; PBF="$REPO/dropship/_GRIND_PAUSE_BIS"
  if [ -f "$PBF" ] && [ "$(tr -dc 0-9 < "$PBF")" -gt "$(date -u +%s)" ] 2>/dev/null; then PAUSE_ZURUF=1; fi
  source "$REPO/automation/cj_vorrang_fenster.sh"
  if { cj_vorrang_zeit && [ "$PRIO_OFFEN" = "1" ]; } || [ "$PAUSE_ZURUF" = "1" ]; then
    touch /tmp/cj_prio_fenster
    pkill -f "cj_runner_template.sh" 2>/dev/null
    echo "$(date -u +%H:%M) Prio-Fenster: Grind-Runner pausiert (Punkte den Prio-Jobs)"
  else
  rm -f /tmp/cj_prio_fenster
  # CJ-Grind-Runner mitlaufen lassen (Turn-Reaping killt sie sonst jede Runde)
  # ⚠️ MIT SPERRE STARTEN (12.08.2026). Der pgrep-Test allein genügt nicht: `engines_up.sh`
  # prüft und startet dieselben Runner, und wer zwischen fremder Prüfung und fremdem Start
  # startet, erzeugt eine zweite Kopie. Genau so lief heute jeder Runner doppelt. Die
  # Sperre gehört dem laufenden Runner für seine ganze Lebensdauer — ein Zweitstart endet
  # dann von selbst, egal von welcher Seite er kommt. Gleicher Sperrname wie in engines_up.sh.
  # ⚠️ 04.09.2026 — GRIND-DROSSEL AUCH HIER. dropship/_GRIND_RUNNER_ZAHL begrenzt die Zahl
  # der Runner (Dateispeicher voll: der Grind legt ~1 GB Bilder pro Tag an). Dieser Block ist
  # der ZWEITE Runner-Starter neben engine_keepalive.sh — wer nur einen drosselt, sieht 20
  # Minuten spaeter wieder vier laufen. Dieselbe Geschwister-Falle wie bei der Zuruf-Pause.
  GRZ=$(tr -dc '0-9' < "$REPO/dropship/_GRIND_RUNNER_ZAHL" 2>/dev/null)
  case "$GRZ" in ''|*[!0-9]*) GRZ=4;; esac
  [ "$GRZ" -gt 4 ] && GRZ=4
  ERLAUBT=""; i=2; while [ "$i" -lt $((2+GRZ)) ]; do ERLAUBT="$ERLAUBT cj_runner$i"; i=$((i+1)); done
  for R in cj_runner2 cj_runner3 cj_runner4 cj_runner5; do
    case " $ERLAUBT " in *" $R "*) ;; *)
      pgrep -f "cj_runner_template.sh $R" >/dev/null && {
        echo "$(date -u +%H:%M) $R gestoppt (Grind-Drossel: $GRZ)"
        pkill -f "cj_runner_template.sh $R" 2>/dev/null; }
      continue ;;
    esac
    [ -f /tmp/$R.sh ] || continue
    pgrep -f "cj_runner_template.sh $R" >/dev/null && continue
    setsid bash -c "exec 9>/tmp/lock_cj_runner_template-$R.lock; flock -n 9 || exit 0;
                    exec bash /tmp/$R.sh" >> /tmp/$R.log 2>&1 9>&- &
    echo "$(date -u +%H:%M) restart $R"; sleep 3
  done
  fi
  # ── EIMER-SONDE (04.12.2026, Aufgabe #42 «Vormittags-Drosselung»): alle ~20 min EINE Zeile nach dropship/_eimer_verlauf.tsv (nur lesen, 3 Punkte, ~10 s)
  #    mit Betriebszeit der Maschine (NEUSTART-STOSS < 15 min · anlaufend < 30 · DAUERZUSTAND). Meldet NUR, wenn der Eimer im DAUERZUSTAND dreimal
  #    hintereinander unter 250 lag (--wache): dann trinken Schreiber OHNE Etikette mit, nicht nur der Neustart-Stoss. Schweigen = in Ordnung.
  #    Test: automation/test_eimer_probe.py · Doku: GEDAECHTNIS-JOURNAL.md 04.12. «🪣».
  if [ -f "$REPO/automation/eimer_probe.py" ] && [ $(( $(date +%s) - $(stat -c %Y /tmp/eimer_probe.stamp 2>/dev/null || echo 0) )) -gt 1140 ] && touch /tmp/eimer_probe.stamp; then
    ( cd "$REPO" && EIMER_PROBE_N=3 EIMER_PROBE_ABSTAND=4 timeout 60 python3 automation/eimer_probe.py aufseher >>/tmp/eimer_probe.log 2>&1 )
    ( cd "$REPO" && timeout 20 python3 automation/eimer_probe.py --wache 2>/dev/null | head -n 2 )
  fi
  # ⚠️ 23.08.2026 — HERZSCHLAG. Von aussen war bisher nur «0 Instanzen» und «>1
  # Instanzen» erkennbar. Ein Aufseher, der LEBT aber haengt (z. B. in do_wait auf
  # ein Kind, siehe Lehre 0f), besteht jede Prozesspruefung und startet trotzdem
  # keinen Waechter mehr. Heute stand er so von 07:36 bis 08:48 still, waehrend
  # beide Stunden-Routinen «AUFSEHER laeuft» meldeten. Diese Datei wird in JEDER
  # Runde angefasst; engine_keepalive.sh raeumt einen kalten Aufseher ab.
  date +%s > /tmp/_fixer_herzschlag
  sleep 120
done
