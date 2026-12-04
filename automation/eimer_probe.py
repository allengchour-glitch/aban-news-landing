#!/usr/bin/env python3
"""Eimer-Sonde + Wache (04.12.2026, Aufgabe #42 «Vormittags-Drosselung»). NUR LESEN.

Liest den Shopify-Kostenpunkte-Eimer mehrmals (je 1 Punkt, Abstand ABSTAND s) und haengt EINE Zeile an
dropship/_eimer_verlauf.tsv:  Zeit · Betriebszeit der Maschine (min) · Phase · Eimer-Messwerte · laufende Schreib-Skripte.
So laesst sich der «tiefe Eimer» trennen in
  - NEUSTART-STOSS (Betriebszeit < 15 min; «anlaufend» < 30 min): alle Dauerlaeufer starten zugleich, und
  - DAUERZUSTAND   (Betriebszeit >= 30 min): echte Konkurrenz um den Eimer.
Hintergrund: 02.12. 08:00-08:05 UTC lag der Eimer bei 150-210/2000 mit 17 Shopify-Prozessen; die Wachen halten ihn
absichtlich bei ihrem Boden (eimer_etikette.py: Preislauf 250, Verzeichnis 100, Standard 600) — ein Wert in der
Naehe eines Bodens heisst «die Etikette arbeitet», nicht «etwas ist kaputt». Schaden zeigt sich erst, wenn
Tages-Waechter an «dauerhaft gedrosselt» sterben (Bestell-Engine 04.12.: 3 Fehler in 2'127 Laeufen, keiner am Vormittag).

Aufruf:
  python3 automation/eimer_probe.py [MARKE]    misst, haengt eine Zeile an, druckt sie        (Aufseher: alle ~20 min)
  python3 automation/eimer_probe.py --wache    liest nur den Verlauf; druckt EINE ⚠️-Zeile, wenn die letzten drei Messungen
                                               alle DAUERZUSTAND waren, alle mit Median < 250 und zusammen <= 100 min,
                                               die juengste nicht aelter als 45 min — sonst nichts (schweigen = in Ordnung)
Exit 0 immer (auch ohne Token: «KEIN-TOKEN»). Test: python3 automation/test_eimer_probe.py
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
KOPF = "# Zeit\tbetrieb\tphase\tmin\tmedian\tmax\tvon\turteil\tschreiber\tnamen\tmarke  (automation/eimer_probe.py, nur lesen)\n"
ZEIT = "%Y-%m-%dT%H:%M:%SZ"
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


def phase_von(up):
    """Betriebszeit der Maschine in Minuten -> Phase. Unlesbar (-1) ist «unbekannt», nie «DAUERZUSTAND»."""
    if up < 0:
        return "unbekannt"
    if up < 15:
        return "NEUSTART-STOSS"
    if up < 30:
        return "anlaufend"
    return "DAUERZUSTAND"


def urteil_von(mitte):
    if mitte >= 1000:
        return "frei"
    if mitte >= 400:
        return "Etikette arbeitet (Boden)"
    return "TIEF"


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


def zeile_bauen(jetzt, up, gut, maximum, lauf, marke):
    """gut = sortierte, gueltige Messwerte. Gibt (tsv_zeile, konsolenzeile) zurueck."""
    mitte = gut[len(gut) // 2]
    phase, urteil = phase_von(up), urteil_von(mitte)
    tsv = "\t".join([
        jetzt, f"up{up}min", phase, f"min{gut[0]:.0f}", f"med{mitte:.0f}", f"max{gut[-1]:.0f}", f"von{maximum:.0f}",
        urteil, f"{len(lauf)}Skripte", ",".join(lauf) or "-", marke or "-",
    ])
    konsole = (f"{jetzt} up {up} min · {phase} · Eimer {gut[0]:.0f}/{mitte:.0f}/{gut[-1]:.0f} von {maximum:.0f} (min/med/max) · "
               f"{urteil} · {len(lauf)} Skripte: {', '.join(lauf) or '-'}")
    return tsv, konsole


def ledger_kuerzen(pfad, hoechst=3000, behalten=2000):
    """Haelt die Datei klein: ueber `hoechst` Zeilen -> Kopf + die letzten `behalten`."""
    try:
        with open(pfad, encoding="utf-8") as f:
            zeilen = f.readlines()
    except OSError:
        return False
    if len(zeilen) <= hoechst:
        return False
    kopf = [z for z in zeilen[:1] if z.startswith("#")]
    with open(pfad, "w", encoding="utf-8") as f:
        f.writelines(kopf + zeilen[-behalten:])
    return True


def _zeilen_lesen(pfad):
    erg = []
    try:
        with open(pfad, encoding="utf-8") as f:
            for roh in f:
                t = roh.rstrip("\n").split("\t")
                if len(t) < 10 or t[0].startswith("#"):
                    continue
                try:
                    zeit = dt.datetime.strptime(t[0], ZEIT).replace(tzinfo=dt.timezone.utc)
                    med = float(t[4].replace("med", "", 1))
                except ValueError:
                    continue
                erg.append({"zeit": zeit, "phase": t[2], "med": med, "namen": t[9]})
    except OSError:
        return []
    return erg


def wache(pfad, jetzt=None, schwelle=250.0, anzahl=3, spanne_min=100, frisch_min=45):
    """Leerer String = in Ordnung (schweigen). Sonst eine ⚠️-Zeile: die letzten `anzahl` Messungen sind alle DAUERZUSTAND,
    alle mit Median unter `schwelle` (= unter dem Boden der Etikette-Schreiber, also konkurrieren Schreiber OHNE Etikette),
    liegen zusammen in `spanne_min` Minuten, und die juengste ist hoechstens `frisch_min` Minuten alt."""
    z = _zeilen_lesen(pfad)
    if len(z) < anzahl:
        return ""
    letzte = z[-anzahl:]
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    if any(r["phase"] != "DAUERZUSTAND" or r["med"] >= schwelle for r in letzte):
        return ""
    if (letzte[-1]["zeit"] - letzte[0]["zeit"]).total_seconds() > spanne_min * 60:
        return ""
    if (jetzt - letzte[-1]["zeit"]).total_seconds() > frisch_min * 60:
        return ""
    namen = sorted({n for r in letzte for n in r["namen"].split(",") if n and n != "-"})
    meds = "/".join(f"{r['med']:.0f}" for r in letzte)
    von, bis = letzte[0]["zeit"].strftime("%H:%M"), letzte[-1]["zeit"].strftime("%H:%M")
    return (f"⚠️ EIMER: Dauerzustand tief — Median {meds} von 2000 in {anzahl} Messungen ({von}–{bis} UTC, Maschine ≥ 30 min oben, "
            f"Schwelle {schwelle:.0f} = Boden der Etikette) · Schreib-Skripte: {', '.join(namen) or '-'} — den schwersten staffeln/drosseln "
            f"(dropship/_eimer_verlauf.tsv, Aufgabe #42)")


def messen(marke):
    jetzt = dt.datetime.now(dt.timezone.utc).strftime(ZEIT)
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
    tsv, konsole = zeile_bauen(jetzt, up, gut, maximum, schreiber(), marke)
    os.makedirs(os.path.dirname(os.path.abspath(LEDGER)), exist_ok=True)
    neu = not os.path.exists(LEDGER)
    with open(LEDGER, "a", encoding="utf-8") as f:
        if neu:
            f.write(KOPF)
        f.write(tsv + "\n")
    ledger_kuerzen(LEDGER)
    print(konsole)
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--wache"]:
        meldung = wache(LEDGER)
        if meldung:
            print(meldung)
        return 0
    return messen(" ".join(argv) or "-")


if __name__ == "__main__":
    sys.exit(main())
