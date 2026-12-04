#!/usr/bin/env python3
"""Eimer-Sonde (04.12.2026, Aufgabe #42 «Vormittags-Drosselung»). NUR LESEN.

Liest den Shopify-Kostenpunkte-Eimer mehrmals (je 1 Punkt, Abstand ABSTAND s) und haengt EINE Zeile an
dropship/_eimer_verlauf.tsv:  Zeit · Betriebszeit der Maschine (min) · Eimer-Messwerte · Zahl und Namen der
laufenden Schreib-Skripte. So laesst sich der «tiefe Eimer» trennen in
  - Neustart-Stoss  (Betriebszeit < ~15 min: alle Dauerlaeufer starten zugleich) und
  - Dauerzustand    (Betriebszeit >= 30 min: echte Konkurrenz um den Eimer).
Hintergrund: 02.12. 08:00-08:05 UTC lag der Eimer bei 150-210/2000 mit 17 Shopify-Prozessen; die Wachen halten ihn
absichtlich bei ihrem Boden (eimer_etikette.py: Preislauf 250, Verzeichnis 100, Standard 600) — ein Wert in der
Naehe eines Bodens heisst «die Etikette arbeitet», nicht «etwas ist kaputt». Schaden zeigt sich erst, wenn
Tages-Waechter an «dauerhaft gedrosselt» sterben (Bestell-Engine 04.12.: 3 Fehler in 2'127 Laeufen, keiner am Vormittag).

Aufruf:  python3 automation/eimer_probe.py [MARKE]      (MARKE = freier Text, z. B. «vormittag»)
Ausgabe: eine Zeile mit Urteil; Exit 0 auch ohne Token (dann «KEIN-TOKEN»).
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.environ.get("EIMER_VERLAUF", os.path.join(HIER, "..", "dropship", "_eimer_verlauf.tsv"))
SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
N = int(os.environ.get("EIMER_PROBE_N", "4"))
ABSTAND = float(os.environ.get("EIMER_PROBE_ABSTAND", "8"))
# Prozesse, die den Shopify-Eimer tatsaechlich trinken koennen (Skriptname aus der Kommandozeile).
SCHREIBER = re.compile(
    r"(preis_verlustschutz|kosten_neu_runner|mindest_stueckgewinn|lagerstand_hygiene|bild_werbetext_rueckholer|"
    r"cj_publish|cj_category_fill|cj_sku_import|google_neuimport|kategorien_verzeichnis|auswahl_durchlauf|"
    r"auswahl_nachruesten|cj_ausgelistet_sichtbar|website_hygiene_runner|textbild_fix|cj_verfuegbarkeit|"
    r"fortura_image_backfill|produkttexte_du_form|cj_reviews_import|cj_video_reel_engine|ch_lager_profil|"
    r"druck_profil|kassen_sentinel|tierschutz_guard|versandschwelle_rabatt|such_boost|kategorie_neuware|"
    r"cj_fulfill_runner|verkauf_gewinn_wache|shopify_schranke)"
)


def betriebszeit_min():
    try:
        with open("/proc/uptime") as f:
            return int(float(f.read().split()[0]) // 60)
    except Exception:  # noqa: BLE001
        return -1


def schreiber():
    try:
        aus = subprocess.run(["ps", "-eo", "args", "--no-headers"], capture_output=True, text=True, timeout=20).stdout
    except Exception:  # noqa: BLE001
        return []
    namen = set()
    for zeile in aus.splitlines():
        if "eimer_probe" in zeile or zeile.lstrip().startswith("timeout "):
            continue  # die Sonde selbst und «timeout N …»-Huellen zaehlen nicht doppelt
        m = SCHREIBER.search(zeile)
        if m and m.group(1) != "shopify_schranke":  # die Schranke ist nur der Huellprozess des eigentlichen Skripts
            namen.add(m.group(1))
    return sorted(namen)


def eimer_lesen(tok):
    req = urllib.request.Request(
        f"https://{SHOP}/admin/api/2026-01/graphql.json",
        data=json.dumps({"query": "{ shop { id } }"}).encode(),
        headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"},
    )
    d = json.load(urllib.request.urlopen(req, timeout=40))
    ts = ((d.get("extensions") or {}).get("cost") or {}).get("throttleStatus") or {}
    return float(ts.get("currentlyAvailable")), float(ts.get("maximumAvailable") or 2000)


def main():
    marke = " ".join(sys.argv[1:]) or "-"
    jetzt = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    up = betriebszeit_min()
    try:
        tok = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
    except Exception:  # noqa: BLE001
        print(f"{jetzt} KEIN-TOKEN (/tmp/cj_shop_token.txt fehlt) — nichts gemessen")
        return 0
    werte, maximum = [], 2000.0
    for i in range(N):
        try:
            w, maximum = eimer_lesen(tok)
            werte.append(w)
        except Exception as e:  # noqa: BLE001
            werte.append(float("nan"))
            print(f"  Messung {i + 1}: Fehler {str(e)[:80]}")
        if i < N - 1:
            time.sleep(ABSTAND)
    gut = sorted(w for w in werte if w == w)
    if not gut:
        print(f"{jetzt} KEINE-MESSUNG (alle {N} Aufrufe fehlgeschlagen)")
        return 0
    mitte = gut[len(gut) // 2]
    lauf = schreiber()
    phase = "NEUSTART-STOSS" if 0 <= up < 15 else ("anlaufend" if 0 <= up < 30 else "DAUERZUSTAND")
    if mitte >= 1000:
        urteil = "frei"
    elif mitte >= 400:
        urteil = "Etikette arbeitet (Boden)"
    else:
        urteil = "TIEF"
    zeile = "\t".join([
        jetzt, f"up{up}min", phase, f"min{gut[0]:.0f}", f"med{mitte:.0f}", f"max{gut[-1]:.0f}", f"von{maximum:.0f}",
        urteil, f"{len(lauf)}Skripte", ",".join(lauf) or "-", marke,
    ])
    os.makedirs(os.path.dirname(os.path.abspath(LEDGER)), exist_ok=True)
    neu = not os.path.exists(LEDGER)
    with open(LEDGER, "a", encoding="utf-8") as f:
        if neu:
            f.write("# Zeit\tbetrieb\tphase\tmin\tmedian\tmax\tvon\turteil\tschreiber\tnamen\tmarke  (automation/eimer_probe.py, nur lesen)\n")
        f.write(zeile + "\n")
    print(f"{jetzt} up {up} min · {phase} · Eimer {gut[0]:.0f}/{mitte:.0f}/{gut[-1]:.0f} von {maximum:.0f} (min/med/max) · {urteil} · {len(lauf)} Skripte: {', '.join(lauf) or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
