#!/bin/bash
# versprechen_kette.sh — Tages-Versprechen-Kette (bisher 6 Vordergrund-Aufrufe in fixer_keepalive.sh Z. 1502–1519), 19.10.2026.
# Jeder Schritt setzt seine Marke /tmp/_ok_vk_<name> NUR bei Exit 0 und wird übersprungen, solange die Marke < 20 h alt ist:
# nach einem Neustart läuft nur der Rest, nicht die 40-min-Bulk-Abfrage von vorn. SCHARF=1 wie bisher (Schreibschutz: Kanarien,
# Rücklesen, Ledger der Einzelskripte — unverändert).
cd "$(dirname "$0")/.." || exit 1
schritt() {   # schritt NAME TIMEOUT_S [VAR=WERT…] SKRIPT.py
  local n="$1" m="/tmp/_ok_vk_$1" t="$2"; shift 2    # 19.10. (A1): Schrittname vor dem shift merken — $1 war danach «SCHARF=1»
  [ "$(python3 tools/ergebnis_alter.py mtime "$m")" -lt 20 ] && { echo "· $n: Marke jung, übersprungen"; return 0; }
  env "$@" > "/tmp/_vk_$n.out" 2>&1 ; local rc=$?; [ "$rc" = 124 ] || true
  grep -E '^FERTIG|Kanarien rot|KOLL-VERSPRECHEN|KOLL-S3|^GEPRÜFT|^EDITOR|^Selbsttest' "/tmp/_vk_$n.out" | tail -4
  [ "$rc" = 0 ] && : > "$m"
}
# 06.12.2026: ERST heilen, DANN messen — die Ampel «KOLL-VERSPRECHEN» zeigt sonst bis zum nächsten Tag den Zustand vor der Heilung. Regel R6 («Gratis-Versand ab CHF 50»
# ohne Land, Liechtenstein zahlt immer CHF 14.90) war am 06.12. bei 85 Kollektionen rot: die Texte vom 05.12. (Elektronik, Hubs) kamen von Schreibern ohne Land-Wort.
# kollektion_versprechen_s3.py: feste Satzpaare, Selbsttest-Tor, Rücklesen, Ledger dropship/_kollektion_versprechen_s3.tsv, Rückweg --zurueck; CAP 40 Kollektionen je Lauf;
# ohne Befund schreibt es nichts (geprüft 06.12.: zweiter Lauf = 0 geschrieben). Unveröffentlichte Kollektionen und Premium-Texte fasst es nicht an.
schritt koll_s3 2400 SCHARF=1 CAP=40 timeout 2400 python3 automation/kollektion_versprechen_s3.py
timeout 2400 python3 automation/versprechen_wache.py; rc=$?; [ "$rc" = 0 ] && : > /tmp/_ok_vk_wache
schritt material 900   SCHARF=1 timeout 900  python3 automation/material_widerspruch.py
schritt alt_titel 2400 SCHARF=1 timeout 2400 python3 automation/alt_titel_abgleich.py
schritt essbar    900  SCHARF=1 timeout 900  python3 automation/essbar_wache.py
schritt haendler  1500 SCHARF=1 timeout 1500 python3 automation/haendlerwort.py
schritt dein_bezug 1500 SCHARF=1 timeout 1500 python3 automation/dein_bezug.py
# 06.12.2026: Preis-Ausreisser (Ursache, Regel, Zahlen im Kopf von preis_ausreisser_wache.py: 40 von 58'086 aktiven, 3 davon auswahl-offen und nicht verkäuflich).
# Misst mit EINEM Bulk-Export, DRAFT nur für Regel a + auswahl-offen + eine Variante (CAP 10, Ledger dropship/_preis_ausreisser_drafts.tsv, Rückweg --zurueck).
# ⚠️ Ans ENDE gehängt, weil diese Datei beim Einhängen schon lief (bash liest ein laufendes Skript fortlaufend: nichts VOR der aktuellen Zeile ändern).
schritt preis_ausr 1800 SCHARF=1 timeout 1800 python3 automation/preis_ausreisser_wache.py --drafts
grep -E '^PREIS-AUSREISSER|^HEILUNG|^DRAFT-AUSWAHL|SELBSTTEST FEHLER|^ABBRUCH|^PAUSE' /tmp/_vk_preis_ausr.out 2>/dev/null | tail -4
# 06.12.2026: Sicherheitshinweis + letzte Wirkaussagen bei Ozon-/UV-C-Geräten (Klasse «google-kanal-desinfektion», 71 aktive Ziele; am 06.12. 44 geschrieben, 0 Fehler).
# ozon_sicherheit_0612.py: Selbsttest-Tor (37/37), Hinweis mit Marke VOR dem Vertrauensblock (nie doppelt), Sicherung dropship/ozon-sicherheit-0612/vorher.json, Rücklesen,
# Rückweg --zurueck; der zweite Lauf schreibt nichts (geprüft 06.12.). Neue Ware der Klasse bekommt den Hinweis hier; läuft unter dem Text-Schloss der anderen Text-Schreiber.
schritt ozon_sich 1500 SCHARF=1 flock -w 600 /tmp/lock_produkttext.lock timeout 900 python3 automation/ozon_sicherheit_0612.py
grep -E '^OZON-SICHERHEIT|SELBSTTEST FEHLER|^ABBRUCH' /tmp/_vk_ozon_sich.out 2>/dev/null | tail -3
# 06.12.2026: POD-Lager-Wache (Druck auf Bestellung): Printful-Verfügbarkeit je Katalog-Variante gegen die Kaufbarkeit in Shopify. Anlass: «Unisex T-Shirt – Selbst gestalten» XS war bei Printful
# in allen Regionen ausverkauft und in Shopify weiter kaufbar (CONTINUE). Regionsbewusst (EU/EU_LV/EU_ES = Schweiz), Wortschatz in_stock + stocked_on_demand, «nur US gelistet» wird nur gemeldet,
# unklare Lage nie beschrieben, CAP/Anomalie-Abbruch, Zustand dropship/_pod_lager_zustand.json, Rückweg --zurueck. Selbsttest 65 Prüfungen + Mutationsprobe 7/7 (Kopfzeile pod_lager_wache.py).
# ⚠️ Ans ENDE gehängt, weil diese Datei beim Einhängen schon lief (bash liest ein laufendes Skript fortlaufend: nichts VOR der aktuellen Zeile ändern).
schritt pod_lager 1800 SCHARF=1 timeout 1800 python3 automation/pod_lager_wache.py
grep -E '^POD-LAGER|SELBSTTEST FEHLER|^ABBRUCH|NICHT SPERRBAR|⚠️' /tmp/_vk_pod_lager.out 2>/dev/null | tail -4
# 06.12.2026: CJ-Bestandsalter-Wache (misst das ALTER der letzten GÜLTIGEN CJ-Bestandsprüfung je Risikogruppe: besuchte Seiten, bestellte Produkte, ganzer Katalog). Anlass: die Zusatzkonten
# sind seit 06.10. gesperrt, 8'213 pid-Produkte standen auf «keine-cj-sku», 49 BESUCHTE Seiten ohne eine einzige gültige Prüfung; der Median über den Katalog liegt bei ~48 Tagen, während
# der Verkauf von einem Bestand lebt, der alle 7 Tage geprüft sein soll. Schreibt nichts in Shopify (nur dropship/_cj_lager_alter_stand.json + CJ-LAGER-ALTER.md); Selbsttest 3/3 Mutationen.
# ⚠️ Ans ENDE gehängt (laufende bash-Datei: nichts vor der aktuellen Zeile ändern).
schritt cj_lager_alter 600 timeout 600 python3 automation/cj_lager_alter_wache.py
grep -E '^CJ-BESTANDSALTER|SELBSTTEST FEHLER|^ABBRUCH' /tmp/_vk_cj_lager_alter.out 2>/dev/null | tail -2
# 13.12.2026: Preisfehler-Varianten im GESAMTBESTAND (Plan-Punkt «Preisfehler-Varianten»; 239 Produkte / 1'773 Varianten über 3× EK und 2× Sollpreis, z. B.
# Grillthermometer 193.90 bei EK 6.80). preisfehler_varianten.py ALLE=1: Kandidaten aus dem Export von preis_ausr oben (Cache ≤ 12 h), Entscheid live je Produkt,
# NUR senken (nie unter EK + 8), Ausnahmen Sperrgut/Teile/Zubehör/Set-Titel/POD/Grauzone, Selbsttest-Tor (592 Prüfungen + Node-Gegenprobe gegen cj_preis.mjs),
# Sicherung je Lauf dropship/preisfehler-sicherung/vorher-<Zeit>.json (nie überschrieben), Rücklesen, Ledger dropship/_preisfehler_varianten.tsv, Rückweg --zurueck.
# Erst Trockenlauf (Bericht dropship/PREISFEHLER-1312.md), scharf NUR wenn der Trockenlauf eine Schlusszeile hat; CAP 40 Produkte je Tag, PAUSE bei > 600 Kandidaten.
# ⚠️ Ans ENDE gehängt (laufende bash-Datei: nichts vor der aktuellen Zeile ändern).
[ -e /tmp/preisfehler.log ] || : > /tmp/preisfehler.log
schritt preisfehler_tr 1800 ALLE=1 flock -w 600 /tmp/lock_preisfehler.lock timeout 1700 python3 automation/preisfehler_varianten.py
pf_tr_neu=0; [ /tmp/_vk_preisfehler_tr.out -nt /tmp/preisfehler.log ] && pf_tr_neu=1
if grep -q '^PREISFEHLER (TROCKEN)' /tmp/_vk_preisfehler_tr.out 2>/dev/null; then
  schritt preisfehler 2400 ALLE=1 SCHARF=1 CAP=40 BERICHT_MD=/tmp/preisfehler_scharf.md flock -w 600 /tmp/lock_preisfehler.lock timeout 2300 python3 automation/preisfehler_varianten.py
else
  echo "· preisfehler: scharf übersprungen (Trockenlauf ohne Schlusszeile)"
fi
pf_sch_neu=0; [ /tmp/_vk_preisfehler.out -nt /tmp/preisfehler.log ] && pf_sch_neu=1
{ [ "$pf_tr_neu" = 1 ] && { echo "=== $(date -u +%FT%TZ) trocken"; cat /tmp/_vk_preisfehler_tr.out; }
  [ "$pf_sch_neu" = 1 ] && { echo "=== $(date -u +%FT%TZ) scharf"; cat /tmp/_vk_preisfehler.out; }; } >> /tmp/preisfehler.log 2>/dev/null
grep -hE '^PREISFEHLER|SELBSTTEST FEHLER|^ABBRUCH|Sicherung geschrieben' /tmp/_vk_preisfehler_tr.out /tmp/_vk_preisfehler.out 2>/dev/null | tail -4
# 28.12.2026: tote Links in PRODUKTTEXTEN (28 Ziele an 78 Produkten; Text-Läufe hatten in Adressen geschrieben, Kollektionen wurden umbenannt, Produkte gingen auf Entwurf). Kein anderer
# Link-Wächter liest Produkttexte. produkt_links_heilen.py: Selbsttest-Tor (19), liest jeden Text neu, Sicherung dropship/_produkt_links_vorher.jsonl, Rücklesen, Rückweg --zurueck, CAP 120.
# ⚠️ Ans ENDE gehängt (laufende bash-Datei: nichts vor der aktuellen Zeile ändern).
schritt produkt_links 900 SCHARF=1 CAP=120 timeout 900 python3 automation/produkt_links_heilen.py
grep -E '^PRODUKT-LINKS|FAIL' /tmp/_vk_produkt_links.out 2>/dev/null | tail -2
exit 0
