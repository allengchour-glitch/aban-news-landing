#!/usr/bin/env bash
# Baut ein sauberes Publish-Verzeichnis _site/ für den Cloudflare-Pages-Git-Deploy.
#
# Warum: Das Repo enthält schwere/nicht-öffentliche Verzeichnisse (v. a.
# video-prototypes/ mit Dateien > 25 MiB = Cloudflare-Pages-Limit). Ein direkter
# Git-Upload würde daran scheitern. Dieses Skript kopiert nur die echte Website
# (inkl. functions/ = Pages-Edge-API, _headers, _redirects) nach _site/ und spiegelt
# damit exakt die Excludes des bisherigen GitHub-Action-Direct-Upload-Deploys.
#
# Cloudflare-Pages-Einstellung:
#   Build command:            bash build-pages.sh
#   Build output directory:   _site
set -euo pipefail

# Der Direktupload veröffentlicht immer auf main, auch bei einem Handstart.
# Beim Git-Build setzt Cloudflare selbst den Zielzweig. Vor jeder Änderung
# an _site abbrechen, wenn die geschützten Downloads nicht gebaut werden können.
if [[ $# -gt 1 || ( $# -eq 1 && $1 != --produktion ) ]]; then
  echo "Aufruf: bash build-pages.sh [--produktion]" >&2
  exit 2
fi
if [[ ${1:-} == --produktion || ${CF_PAGES_BRANCH:-} == main ]]; then
  if [[ ! ${DOWNLOAD_SALT:-} =~ [^[:space:]] ]]; then
    echo "Hauptseite gestoppt. DOWNLOAD_SALT fehlt. Vor dem Wiederanlauf die vorhandene Konfiguration prüfen." >&2
    exit 1
  fi
fi

python3 tools/gen_markets_mini.py || true

rm -rf _site
mkdir -p _site

# Geschützte Kit-ZIPs aus DOWNLOAD_SALT (Cloudflare-Pages-Env) bauen →
# downloads/kits/<sha256(slug:salt)[:24]>.zip, exakt wie kit-download.js sie ausliefert.
# So funktioniert der Kauf-Download mit JEDEM dauerhaften Salt, ganz ohne GitHub Actions.
# Nur die Vorschau darf ohne geschützte Pakete gebaut werden.
if command -v python3 >/dev/null 2>&1; then
  # Wie bei der privaten Lieferprüfung nur mit den Projektmodulen und der
  # Standardbibliothek bauen. Eine fehlende Pflichtdatei stoppt vor dem Kopieren.
  python3 -I -B automation/build_kit_zips.py || {
    rc=$?
    echo "Paketbau gestoppt. Beim gemeldeten Kit die Quelle und Sprache prüfen, bei Bundles die Einzelpakete abgleichen. Nach Korrektur den Seitenbau erneut starten." >&2
    exit "$rc"
  }
elif [ -n "${DOWNLOAD_SALT:-}" ]; then
  echo "FEHLER: Geschützte Kit-ZIPs benötigen Python — Deploy abgebrochen." >&2
  exit 1
else
  echo "Kit-Bau ohne DOWNLOAD_SALT übersprungen"
fi

# Seitensuche-Index aktuell halten (data/site-index.json) — damit die eigene Suche
# (suchmaschine.html) immer alle neuen Seiten findet. Tolerant; bricht den Build nicht ab.
( command -v python3 >/dev/null 2>&1 && python3 tools/build_search_index.py ) || echo "build_search_index übersprungen"

# Suchseiten fuer en/ fr/ it/ aus suchmaschine.html erzeugen — drei handgepflegte
# Kopien wuerden garantiert auseinanderdriften. Bricht LAUT ab, wenn sich die
# deutsche Vorlage geaendert hat (dann Skript und Vorlage abgleichen). Tolerant.
( command -v python3 >/dev/null 2>&1 && python3 tools/build_suche_sprachen.py ) || echo "build_suche_sprachen übersprungen"

# Rechtslinks (Impressum/Datenschutz) auf oeffentlichen Seiten sicherstellen. Vor dem
# 27.08.2026 fehlten sie auf 98 Seiten — Rechnern, Vorlagen und Minispielen. Vollbild-
# Seiten (body overflow:hidden) und noindex-Werkzeuge bleiben bewusst aussen vor. Tolerant.
( command -v python3 >/dev/null 2>&1 && python3 tools/rechtslinks_footer.py --fix ) || echo "rechtslinks_footer übersprungen"

# Vollbild-Spiele (body overflow:hidden) koennen keine Fusszeile tragen und bekommen
# ihre Rechtslinks als kleine Ecke bzw. im Startbildschirm. Tolerant.
( command -v python3 >/dev/null 2>&1 && python3 tools/spiele_rechtslinks.py --fix ) || echo "spiele_rechtslinks übersprungen"

# Neue Seiten bekommen den Such-Link in der Fusszeile. Ohne diesen Schritt ist eine
# frisch angelegte Seite eine Sackgasse — die Suche deckt 2632 Seiten ab, war aber
# vor dem 27.08.2026 von nur 10 Seiten aus verlinkt. Tolerant.
( command -v python3 >/dev/null 2>&1 && python3 tools/such_link_footer.py --fix ) || echo "such_link_footer übersprungen"

# Fremde Einbettungen unterhalb des ersten Bildschirms verzoegert laden. Ohne diesen
# Schritt laedt eine neue Seite ihr Newsletter-iframe bei jedem Aufruf mit, obwohl es
# rund 26 Bildschirme weiter unten sitzt. Tolerant.
( command -v python3 >/dev/null 2>&1 && python3 tools/lazy_embeds.py --fix ) || echo "lazy_embeds übersprungen"

# Seiten ohne eingehenden Link melden (nur Bericht, keine Aenderung): eine Seite,
# auf die nichts verweist, findet nur, wer die Adresse kennt.
( command -v python3 >/dev/null 2>&1 && python3 tools/verwaiste_seiten.py >/dev/null || true ) 2>/dev/null
( command -v python3 >/dev/null 2>&1 && python3 tools/verwaiste_seiten.py | head -8 ) || true

# Tote interne Links melden (bricht den Build NICHT ab — der Bericht soll sichtbar
# sein, aber ein einzelner Tippfehler darf kein Deploy verhindern). Stand nach der
# Einfuehrung: 0 tote Ziele bei 54'161 geprueften Links.
( command -v python3 >/dev/null 2>&1 && python3 tools/link_check.py ) || true

# Verzeichnis-Adressen, die ins Leere laufen (/vergleich/ war 404 mit 197 Seiten
# dahinter). Meldet nur; entweder index.html anlegen oder Regel in _redirects.
( command -v python3 >/dev/null 2>&1 && python3 tools/verzeichnis_urls.py ) || true

# Neue Seiten in die sitemap.xml nachtragen + Dubletten entfernen. Es gibt keinen
# Generator, der die Sitemap neu baut — ohne diesen Schritt fehlen neue Rubriken
# bei Google (gemessen 2026-08-26: 21 Minispiele + 8 Märkte + 6 Seiten fehlten).
# Tolerant; bricht den Build nicht ab.
( command -v python3 >/dev/null 2>&1 && python3 tools/sitemap_luecken.py --fix ) || echo "sitemap_luecken übersprungen"
( command -v python3 >/dev/null 2>&1 && python3 tools/ki_helfer_version.py ) || echo "ki_helfer_version übersprungen"

# Kaufberater-Pillar-Hub (kaufberater-schweiz.html) aus allen *-kaufen-schweiz.html neu bauen
# (Pillar-Cluster-SEO: alle Ratgeber ≤2 Klicks von der Startseite). Tolerant.
( command -v python3 >/dev/null 2>&1 && python3 tools/build_kaufberater_hub.py ) || echo "build_kaufberater_hub übersprungen"
( command -v python3 >/dev/null 2>&1 && python3 tools/build_ki_hub.py ) || echo "build_ki_hub übersprungen"

# RSS-Feed (feed.xml) aus den Newsletter-Ausgaben in archive/ — Distribution + Discoverability. Tolerant.
( command -v python3 >/dev/null 2>&1 && python3 tools/build_feed.py ) || echo "build_feed übersprungen"

# Portabel (kein rsync nötig): mit tar kopieren und dabei ausschließen.
# Bei einer Vorschau ohne Schlüssel könnten noch ZIPs vom letzten Bau vorliegen.
kit_filter=()
if [[ -z ${DOWNLOAD_SALT:-} ]]; then
  kit_filter=(--exclude='./downloads/kits')
fi
tar -cf - \
  "${kit_filter[@]}" \
  --exclude='./.git' \
  --exclude='./.github' \
  --exclude='./_site' \
  --exclude='./node_modules' \
  --exclude='./spiele-dev' \
  --exclude='./game' \
  --exclude='./video-prototypes' \
  --exclude='./reels' \
  --exclude='./social' \
  --exclude='./dropship' \
  --exclude='./ki-schriftsteller' \
  --exclude='./luxestyle-3d' \
  --exclude='./luxestyle-shop' \
  --exclude='./mediakit' \
  --exclude='./tools' \
  --exclude='./content' \
  --exclude='./produkt-imperium' \
  --exclude='generate_sichtbarkeit_buch.*' \
  --exclude='./downloads/ki-sichtbarkeit-buch.pdf' \
  --exclude='./downloads/ki-sichtbarkeit-buch-en.pdf' \
  --exclude='./downloads/notfall-ordner.pdf' \
  --exclude='./downloads/notfall-ordner.zip' \
  --exclude='./downloads/emergency-binder.pdf' \
  --exclude='./downloads/emergency-binder.zip' \
  --exclude='./downloads/finanz-kompass.zip' \
  --exclude='./downloads/Budget-Plan-Anleitung.pdf' \
  --exclude='./downloads/Schulden-Plan-Anleitung.pdf' \
  --exclude='ki-sichtbarkeit-buch*.epub' \
  --exclude='ki-sichtbarkeit-buch.zip' \
  --exclude='./downloads/packs' \
  --exclude='./buero' \
  --exclude='./monitor' \
  --exclude='./apps' \
  --exclude='./automation' \
  --exclude='./server' \
  --exclude='./linkedin' \
  --exclude='./reports' \
  --exclude='./ki-tools-radar' \
  --exclude='./data/issue-*.html' \
  . | tar -xf - -C _site

# Pflicht-Checks: functions/ MUSS dabei sein (sonst sind /api/* tot).
# ⚠️ Interne Notizen NICHT veroeffentlichen. GEMESSEN 2026-09-23: abannews.com lieferte CLAUDE.md,
# SHARED-MEMORY.md, PROJEKT.md … (183 .md-Dateien) oeffentlich aus — Strategie, Shop-Interna,
# Projektplaene. Keine Schluessel darin (nur Praefixe wie „sk_live_"), aber nichts davon gehoert ins Netz.
# Ausnahme downloads/: dort liegen Produkt-Dateien (z. B. ki-prompt-pack-selbststaendige.md).
find _site -name '*.md' -not -path '_site/downloads/*' -print -delete | wc -l | sed 's/^/Interne .md-Dateien aus dem Deploy entfernt: /'
# Verknuepfungen ins Leere raus (node_modules_pw brach seit 04.09. jeden wrangler-Deploy ab).
find _site -xtype l -print -delete | sed 's/^/Verknuepfung ins Leere entfernt: /'
test -d _site/functions && echo "functions/ ok" || { echo "::error::functions/ fehlt"; exit 1; }
test -f _site/_redirects && echo "_redirects ok"
test -f _site/_headers   && echo "_headers ok"

# Auch ohne JavaScript nur die Kaufziele der aktuellen Shopausgabe anbieten.
python3 -B tools/add_kit_crosslink.py --ausgabe

# aban-Engine in alle Seiten injizieren (gemeinsamer Kopf/Nav/Suche). Quelle bleibt sauber.
# Tolerant: bricht den Build nicht ab, falls node fehlt.
( command -v node >/dev/null 2>&1 && node automation/inject-engine.mjs _site ) || echo "inject-engine übersprungen (node fehlt)"

# 3D-Modelle zusätzlich gepackt ausliefern (models/klein/, gleiches Bild, rund ein Viertel der
# Grösse). Der Lader holt zuerst die kleine Fassung, sonst das Original, das liegen bleibt.
# GEMESSEN 2027-01-02: Traumhaus lud am Handy 388 Modelle mit 183 MB. Anleitung und Prüfung:
# tools/modelle_klein/README.md. Tolerant: ohne diesen Schritt gelten die Originale.
( command -v node >/dev/null 2>&1 && node tools/modelle_klein/packen.mjs _site ) || echo "kleine Modelle übersprungen"

# Selbst gemeldete Adressen (rel="canonical", og:url, Sitemap-<loc>) auf die Adresse
# ziehen, die auch mit 200 antwortet. GEMESSEN 2026-10-24: Cloudflare Pages beantwortet
# jede .html-Adresse mit 308 auf die Adresse ohne .html — 2662 von 2667 Sitemap-Einträgen
# waren Umleitungen, und jede Seite nannte sich selbst unter der .html-Adresse. Google
# wertet eine kanonische Adresse, die umleitet, nicht. Läuft NACH inject-engine, damit
# auch dort gesetzte Angaben erfasst werden; die Quelle bleibt unangetastet.
# Tolerant: bricht den Build nicht ab.
( command -v python3 >/dev/null 2>&1 && python3 tools/kanonische_urls.py _site ) || echo "kanonische_urls übersprungen"

# Bezahlte Produkt-Quellen (content/packs) dürfen NIE öffentlich werden — sie werden nur als
# geschützte ZIPs (downloads/kits, gehashter Name) nach verifizierter Zahlung ausgeliefert.
if [ -e _site/content ]; then echo "FEHLER: content/ ist im Deploy (bezahlte Produkte öffentlich) — Abbruch." >&2; exit 1; fi
# Der Generator und lokal erzeugte Vollversionen bleiben ausserhalb der Website.
# Die freigegebenen Leseproben liegen getrennt unter downloads/.
for privat in _site/produkt-imperium _site/generate_sichtbarkeit_buch.* \
              _site/downloads/{notfall-ordner,emergency-binder}.{pdf,zip} _site/downloads/finanz-kompass.zip \
              _site/downloads/{Budget,Schulden}-Plan-Anleitung.pdf \
              _site/__pycache__/generate_sichtbarkeit_buch.* \
              _site/downloads/ki-sichtbarkeit-buch.pdf _site/downloads/ki-sichtbarkeit-buch-en.pdf \
              _site/downloads/ki-sichtbarkeit-buch*.epub _site/downloads/ki-sichtbarkeit-buch.zip; do
  if [ -e "$privat" ] || [ -L "$privat" ]; then
    echo "FEHLER: Interne Produktquellen in der Website. Veröffentlichung abgebrochen." >&2
    exit 1
  fi
done
# downloads/packs/ = ungeschützte Zwischenstufe von build_kit_zips.py (Klartext-Namen wie schulden-plan.zip).
# Bis 01.10.2026 lag sie im Deploy: alle bezahlten Pakete waren unter /downloads/packs/<slug>.zip frei abrufbar.
if [ -e _site/downloads/packs ]; then echo "FEHLER: downloads/packs/ ist im Deploy (bezahlte Produkte öffentlich) — Abbruch." >&2; exit 1; fi
# buero/ = Rechnungen und Offerten aus tools/buero.py: Kundennamen, Betraege, IBAN, Zahlungsjournal.
# Bisher schuetzte nur .gitignore — das greift beim Deploy aus einem Checkout, aber NICHT bei einem
# lokalen "bash build-pages.sh" mit vorhandenen Rechnungen. Gemessen 04.10.2026: ein Testlauf legte
# buero/2026-001-rechnung.html an, und build-pages.sh haette sie mitkopiert.
if [ -e _site/buero ]; then echo "FEHLER: buero/ ist im Deploy (Rechnungen mit Kundendaten und IBAN oeffentlich) — Abbruch." >&2; exit 1; fi
# Lokale Abodaten, Verlauf und Berichte sind auch bei ignorierten Dateien für tar sichtbar.
if [ -e _site/monitor ] || [ -L _site/monitor ]; then echo "FEHLER: monitor/ ist im Deploy (private Abodaten und Berichte) — Abbruch." >&2; exit 1; fi
# Projektbau frisch prüfen und nur drei öffentliche Entwicklerstationen verbinden.
python3 -B tools/buero/projektstatus.py _site/ki-buero.html

# Begrenzte technische Reparatur mit Gegenprüfung; Fehler stoppen die Veröffentlichung.
python3 -B tools/buero/auto_reparatur.py _site --anwenden --bericht _site/buero-reparatur.json

# Browser und Spiele-Worker müssen dieselben geprüften Regeln für den Kaufweg erhalten.
for datei in _headers sw.js js/kit-preis.js js/kit-download.js js/checkout-config.js functions/api/kit-download.js; do
  if ! cmp -s "$datei" "_site/$datei"; then
    echo "FEHLER: $datei fehlt oder weicht vom geprüften Kauf- und Lieferweg ab." >&2
    exit 1
  fi
done

# Kauf- und Zahlungsprüfung dürfen nicht auf einen zweiten Skriptabruf warten.
# Nur die oben abgeglichenen öffentlichen Skripte einbetten, keine Paketdaten.
python3 -I -B - <<'PY'
from pathlib import Path

import sys

site = Path('_site')
sys.path.insert(0, str(Path('tools/entwicklerbuero').resolve()))
from verbund import eintrag

def einbetten(name, seiten, vor):
    skript = (site / f'js/{name}.js').read_text(encoding='utf-8')
    if not skript.strip() or '</script' in skript.lower() or '<!--' in skript:
        raise SystemExit(f'{name} fehlt oder kann nicht sicher eingebettet werden.')
    tag = f'<script src="/js/{name}.js"></script>'
    for pfad in seiten:
        seite = site / pfad
        html = seite.read_text(encoding='utf-8')
        if html.count(tag) != 1 or f'<script data-{name}' in html or html.index(tag) >= html.find(vor):
            raise SystemExit(f'{seite} muss {name} genau einmal vor der Prüfung laden.')
        seite.write_text(html.replace(tag, f'<script data-{name}>\n{skript}</script>'), encoding='utf-8')

einbetten('kit-download', ('danke-kit.html', 'en/danke-kit.html'), 'fetch(api,')
# Dieselbe statische Prüfung wie im Projektregister. Ein leerer Wert aktiviert den Katalog.
eintrag(site, 'checkout-config.js', 'AUDIT_BUY_URL')
einbetten('checkout-config', ('ki-sichtbarkeit-audit.html',), 'window.ABAN_CHECKOUT.AUDIT_BUY_URL')
PY

# Erst die fertige Ausgabe abgleichen. Die Kaufkarten müssen auch in
# der Vorschau ohne geschützte Pakete zum gespeicherten Preis passen.
if [ -n "${DOWNLOAD_SALT:-}" ]; then
  python3 -B tools/shop_selfcheck.py --deploy
else
  python3 -B tools/shop_selfcheck.py --vorschau
fi

# Die Offline-Liste enthält die endgültigen Fassungen der Kursdateien.
if [ -f _site/gitarrenstudio.html ]; then
  python3 -B tools/gitarre_offline.py _site
fi

if [[ -f spiele.html ]]; then
  python3 -B tools/spielpakete.py _site/app-daten/v1 || exit 1
  grep -Fq '/js/arcade-net.js' _site/spiele.html || exit 1
fi

echo "Dateien im Deploy: $(find _site -type f | wc -l)"
echo "Dateien > 24 MiB (müssen 0 sein):"
find _site -type f -size +24M -printf '%s  %p\n' | sed -E 's|_site/downloads/kits/.*|_site/downloads/kits/[geschützt]|' | sort -rn | head || true
