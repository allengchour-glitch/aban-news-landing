#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""elektronik_specs_tag.py — Tagesjob: Faktenblock «Produktdetails» für Elektronik ohne Block (16.12.2026, Betreiber «spezifikationen zu wenig bei elektronik»).

Was der Lauf macht (einmal am Tag, nach dem CJ-Punkte-Reset 00:00 UTC und nach dem Vorrang-Fenster 00:00–01:30 UTC):
  1. Schloss /tmp/lock_elektronik_specs_tag.lock (fcntl, nicht blockierend) — ein zweiter Start endet sofort mit Exit 0.
  2. Zeitfenster 02:00–03:59 UTC (`--jetzt` übergeht es, nur für Handläufe), Tagesmarke dropship/_elektronik_specs_tag.json («fertig» für heute → Exit 0).
  3. Deckel 250 Produkte je UTC-Tag, gezählt im Ledger dropship/_elektronik_specs_tag_ledger.tsv (handle, datum, ergebnis) — ein abgebrochener Lauf macht
     beim nächsten Start im Fenster mit dem Rest weiter.
  4. Tests: cj_specs_test.mjs, specs_fr_test.mjs, elektronik_specs_1612.py --selbsttest, eigener Selbsttest. Einer rot → Exit 2, kein Lauf.
  5. Katalog /tmp/elektronik_katalog.jsonl (Bulk-Export) frisch halten (älter als 20 h → neu lesen; Fehler → Exit 3).
  6. Liste dropship/_cj_specs_elektronik_tag.txt (elektronik_specs_1612.liste_schreiben: besuchte Seiten zuerst, dann ohne Block, dann dünne Blöcke),
     OHNE Handles, die der Ledger in den letzten 45 Tagen schon führt.
  7. cj_specs_backfill.mjs mit CJ-Konto 2 (≥ 1,2 s je Aufruf, 429 = warten im Skript), UPGRADE=1, eigener Bericht/Sicherung.
     Wachhund: 50 Min. Gesamtzeit; steht die Schlusszeile «geprüft N · gesetzt …» im Log und der Prozess endet nicht binnen 30 s, wird er beendet
     (am 16.12. blieb der Lauf einmal nach der Schlusszeile hängen). Jede Ergebniszeile geht SOFORT in den Ledger (Container startet ~stündlich neu).
  8. Verlauf dropship/_elektronik_specs_tag_verlauf.tsv (eine Zeile je Lauf) → `--fortschritt` für die Ampel (tools/taegliche_pruefungen.py).

Ohne SCHARF=1 ist es ein Trockenlauf (DRY=1 an den Nachtrag, kein Ledger, keine Marke, kein Verlauf).

    SCHARF=1 python3 automation/elektronik_specs_tag.py            # Aufseher (fixer_keepalive.sh), stündlich geprüft, läuft nur im Fenster
    python3 automation/elektronik_specs_tag.py --jetzt [--deckel 5] # Trockenlauf von Hand
    python3 automation/elektronik_specs_tag.py --fortschritt        # eine Zeile «ELEKTRONIK-SPECS-TAG: …» + «Tempo: …» (⚠️ TEMPO, wenn > 2 Tage kein Lauf)
    python3 automation/elektronik_specs_tag.py --selbsttest

Exit: 0 ok / nichts zu tun · 2 Tests rot · 3 Katalog nicht lesbar · 4 Token fehlt · 5 Nachtrag abgebrochen (Zeit/Fehler) · 6 Liste leer trotz offenem Rest.
"""
import datetime as dt
import fcntl
import json
import os
import queue
import re
import signal
import subprocess
import sys
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
NODE = "/opt/node22/bin/node"
DECKEL = 250
FENSTER = (2, 4)                     # [von, bis) Stunde UTC — nach Reset 00:00 und Vorrang-Fenster 00:00–01:30
SPERR_TAGE = 45                      # ein versuchtes Produkt kommt erst nach 45 Tagen wieder auf die Liste
ZEIT_GESAMT = 3000                   # s — unter der Stunde bis zum nächsten Container-Neustart
ZEIT_LAUF = 3300                     # s — ganzer Lauf inkl. Tests und Bulk-Export (Aufseher: timeout 3500); der Nachtrag bekommt nur den Rest
T_START = time.time()
KIND = []                            # laufender Node-Prozess — bei SIGTERM (timeout des Aufsehers) mit beenden, sonst bliebe er verwaist
NACH_SCHLUSS = 30                    # s nach der Schlusszeile, dann wird beendet
KATALOG_ALTER = 20 * 3600
LOCK = "/tmp/lock_elektronik_specs_tag.lock"
CACHE = "/tmp/elektronik_specs_cjcache"
D = lambda n: os.path.join(REPO, "dropship", n)
STAND = D("_elektronik_specs_tag.json")
LEDGER = D("_elektronik_specs_tag_ledger.tsv")
VERLAUF = D("_elektronik_specs_tag_verlauf.tsv")
LISTE = D("_cj_specs_elektronik_tag.txt")
BERICHT = D("_elektronik_specs_tag.jsonl")
SICHERUNG = D("_elektronik_specs_tag_vor.jsonl")
SCHARF = os.environ.get("SCHARF") == "1"

# Ergebniszeilen von cj_specs_backfill.mjs → (handle, ergebnis). Was hier nicht steht («unklar» mit Drosselung, «⛔ nicht geschrieben»,
# «⏭ Block live …»), wird NICHT quittiert und kommt am nächsten Tag wieder dran.
MUSTER = [
    (re.compile(r"^\s*✔ UPGRADE (\S+) \((\d+) → (\d+) Zeilen\)"), "erweitert"),
    (re.compile(r"^\s*✔ (\S+) \((\d+) Zeilen\)"), "neu"),
    (re.compile(r"^\s*keine belegten Fakten (\S+)"), "keine-fakten"),
    (re.compile(r"^\s*⏭ (\S+?)(?: \(live\))?: "), "abgelehnt"),
    (re.compile(r"^\s*keine CJ-SKU (\S+)"), "keine-cj-sku"),
    (re.compile(r"^\s*⛔ bei CJ ausgelistet \(1602002\): (\S+)"), "cj-entfernt"),
    (re.compile(r"^\s*hat-liste \(fremd oder ohne UPGRADE=1\): (\S+)"), "fremde-liste"),
    (re.compile(r"^\s*\? nicht gefunden (\S+)"), "nicht-gefunden"),
    (re.compile(r"^\s*unklar (\S+) .*(?:not found|nicht gefunden)", re.I), "cj-nicht-gefunden"),
]
SCHLUSS = re.compile(r"geprüft (\d+) · gesetzt (\d+) · ohne Fakten (\d+)")
BUDGET = re.compile(r"CJ-Tagesbudget erschöpft")


def heute():
    return dt.datetime.utcnow().strftime("%Y-%m-%d")


def p(*a):
    print(time.strftime("%H:%M:%S", time.gmtime()), *a, flush=True)


def ergebnis(zeile):
    """Rein: Ausgabezeile des Nachtrags → (handle, ergebnis) oder None."""
    for rx, was in MUSTER:
        m = rx.search(zeile)
        if m:
            return m.group(1), was
    return None


def ledger_lesen(pfad=LEDGER):
    """→ Liste (handle, datum, ergebnis)."""
    if not os.path.exists(pfad):
        return []
    out = []
    for l in open(pfad, encoding="utf-8"):
        t = l.rstrip("\n").split("\t")
        if len(t) >= 3 and not l.startswith("#"):
            out.append((t[0], t[1], t[2]))
    return out


def gesperrt(eintraege, tag, tage=SPERR_TAGE):
    """Rein: Handles, die in den letzten `tage` Tagen (bezogen auf `tag`) schon einen Eintrag haben."""
    grenze = (dt.date.fromisoformat(tag) - dt.timedelta(days=tage)).isoformat()
    return {h for h, d, _ in eintraege if d >= grenze}


def heute_schon(eintraege, tag):
    return sum(1 for _, d, _ in eintraege if d == tag)


def im_fenster(stunde):
    return FENSTER[0] <= stunde < FENSTER[1]


def stand_lesen():
    try:
        return json.load(open(STAND, encoding="utf-8"))
    except Exception:
        return {}


def stand_schreiben(s):
    tmp = STAND + ".tmp"
    json.dump(s, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, STAND)


def tests():
    """→ Liste der roten Tests (leer = grün)."""
    rot = []
    for name, cmd in [("cj_specs_test", [NODE, "automation/cj_specs_test.mjs"]),
                      ("specs_fr_test", [NODE, "automation/specs_fr_test.mjs"]),
                      ("elektronik_specs_1612 --selbsttest", ["python3", "automation/elektronik_specs_1612.py", "--selbsttest"]),
                      ("elektronik_specs_tag --selbsttest", ["python3", "automation/elektronik_specs_tag.py", "--selbsttest"])]:
        try:
            r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                rot.append(f"{name} (Exit {r.returncode}: {((r.stdout or '') + (r.stderr or '')).strip().splitlines()[-1:]})")
        except Exception as e:
            rot.append(f"{name} ({type(e).__name__})")
    return rot


def katalog_frisch():
    try:
        alt = time.time() - os.path.getmtime(os.environ.get("ELEKTRONIK_KATALOG", "/tmp/elektronik_katalog.jsonl"))
    except OSError:
        alt = 1e9
    if alt < KATALOG_ALTER:
        p(f"Katalog {alt/3600:.1f} h alt — wird verwendet")
        return True
    p("Katalog älter als 20 h — Bulk-Export")
    try:
        r = subprocess.run(["python3", "automation/elektronik_specs_1612.py", "--lesen"], cwd=REPO, timeout=1500)
        return r.returncode == 0
    except subprocess.TimeoutExpired:
        return False


def nachtrag(limit, dry):
    """Startet cj_specs_backfill.mjs, liest die Ausgabe Zeile für Zeile. → (status, zaehler). status: schluss | budget | zeit | fehler."""
    env = dict(os.environ, CJ_KONTO="2", CJ_CACHE=CACHE, UPGRADE="1", LISTE=LISTE, LIMIT=str(limit), BESUCHT="0", VORN="0",
               BERICHT=BERICHT, SICHERUNG=SICHERUNG)
    env.pop("HANDLES", None)
    if dry:
        env["DRY"] = "1"
    else:
        env.pop("DRY", None)
    pr = subprocess.Popen([NODE, "automation/cj_specs_backfill.mjs"], cwd=REPO, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, bufsize=1, stdin=subprocess.DEVNULL)
    KIND.append(pr)
    frist = max(60, min(ZEIT_GESAMT, ZEIT_LAUF - (time.time() - T_START)))
    q = queue.Queue()

    def lesen():
        for z in pr.stdout:
            q.put(z)
        q.put(None)
    threading.Thread(target=lesen, daemon=True).start()
    t0 = time.time()
    schluss_t = None
    status = None
    zaehler = {}
    tag = heute()
    while True:
        if time.time() - t0 > frist:
            p(f"Wachhund: {frist:.0f} s um — Nachtrag wird beendet")
            status = status or "zeit"
            break
        if schluss_t and time.time() - schluss_t > NACH_SCHLUSS:
            p(f"Wachhund: Schlusszeile seit {NACH_SCHLUSS} s da, Prozess hängt — wird beendet")
            break
        try:
            z = q.get(timeout=5)
        except queue.Empty:
            if pr.poll() is not None and q.empty():
                break
            continue
        if z is None:
            break
        z = z.rstrip("\n")
        print(z, flush=True)
        if dry:
            m = re.search(r"\[DRY\] (UPGRADE )?\S+", z)
            if m and not SCHLUSS.search(z):
                k = "dry-erweitert" if m.group(1) else "dry-neu"
                zaehler[k] = zaehler.get(k, 0) + 1
        e = ergebnis(z)
        if e:
            zaehler[e[1]] = zaehler.get(e[1], 0) + 1
            if not dry:
                with open(LEDGER, "a", encoding="utf-8") as f:
                    f.write(f"{e[0]}\t{tag}\t{e[1]}\n")
        if BUDGET.search(z):
            status = "budget"
        if SCHLUSS.search(z):
            status = status or "schluss"
            schluss_t = time.time()
    if pr.poll() is None:
        pr.terminate()
        try:
            pr.wait(10)
        except subprocess.TimeoutExpired:
            pr.kill()
            pr.wait(5)
    if status is None:
        status = "fehler" if pr.returncode not in (0, None) else "fehler-ohne-schluss"
    return status, zaehler


def _sigterm(_s, _f):
    for k in KIND:
        if k.poll() is None:
            k.terminate()
    p("SIGTERM — Nachtrag beendet, Ende")
    sys.exit(5)


def lauf(a):
    signal.signal(signal.SIGTERM, _sigterm)
    lk = open(LOCK, "w")
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        p("läuft schon (Schloss belegt) — Ende")
        return 0
    jetzt = "--jetzt" in a
    tag = heute()
    std = dt.datetime.utcnow().hour
    if not jetzt and not im_fenster(std):
        p(f"ausserhalb des Fensters {FENSTER[0]:02d}:00–{FENSTER[1]:02d}:00 UTC — Ende")
        return 0
    st = stand_lesen()
    if SCHARF and st.get("datum") == tag and st.get("fertig"):
        p(f"heute schon fertig ({st.get('status')}) — Ende")
        return 0
    deckel = int(a[a.index("--deckel") + 1]) if "--deckel" in a else DECKEL
    eintraege = ledger_lesen()
    rest = deckel - (heute_schon(eintraege, tag) if SCHARF else 0)
    if rest <= 0:
        p(f"Tagesdeckel {deckel} erreicht")
        if SCHARF:
            stand_schreiben({**st, "datum": tag, "fertig": True, "status": "deckel"})
        return 0
    p(f"{'SCHARF' if SCHARF else 'TROCKENLAUF'} · Deckel heute noch {rest} · Ledger {len(eintraege)}")
    rot = tests()
    if rot:
        p("⚠️ TESTS ROT — kein Lauf: " + " · ".join(rot))
        return 2
    p("Tests grün (cj_specs_test, specs_fr_test, Selbsttests)")
    if not (os.path.exists("/tmp/cj_shop_token.txt") and os.path.exists("/tmp/cj_konten_token.json")):
        p("⚠️ Token fehlt (/tmp/cj_shop_token.txt oder /tmp/cj_konten_token.json) — kein Lauf")
        return 4
    if not katalog_frisch():
        p("⚠️ Katalog nicht lesbar — kein Lauf")
        return 3
    import elektronik_specs_1612 as es
    k = es.kennzahlen(es.katalog())
    sperre = gesperrt(eintraege, tag)
    es.liste_schreiben(rest, ausschluss=sperre, datei=LISTE)
    n_liste = sum(1 for l in open(LISTE, encoding="utf-8") if l.strip() and not l.startswith("#"))
    if n_liste == 0:
        p(f"Liste leer (ohne Block {k['ohne_block']}, gesperrt {len(sperre)})")
        if SCHARF:
            stand_schreiben({"datum": tag, "fertig": True, "status": "liste-leer", "ohne_block": k["ohne_block"]})
        return 6 if k["ohne_block"] > len(sperre) else 0
    status, z = nachtrag(rest, dry=not SCHARF)
    neu, erw = z.get("neu", 0), z.get("erweitert", 0)
    dryt = f" · [DRY] würde neu {z.get('dry-neu', 0)}, erweitert {z.get('dry-erweitert', 0)}" if not SCHARF else ""
    p(f"ELEKTRONIK-SPECS-TAG Lauf: {status} · neu {neu} · erweitert {erw} · ohne Fakten {z.get('keine-fakten', 0)} · "
      f"sonst {sum(v for kk, v in z.items() if kk not in ('neu', 'erweitert', 'keine-fakten', 'dry-neu', 'dry-erweitert'))} · ohne Block vorher {k['ohne_block']}{dryt}")
    if SCHARF:
        fertig = status in ("schluss", "budget")
        stand_schreiben({"datum": tag, "fertig": fertig, "status": status, "zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                         "ohne_block_vorher": k["ohne_block"], "aktiv": k["aktiv"], "zaehler": z})
        neu_datei = not os.path.exists(VERLAUF)
        with open(VERLAUF, "a", encoding="utf-8") as f:
            if neu_datei:
                f.write("datum\tzeit\tstatus\taktiv\tohne_block_vorher\tneu\terweitert\tgeprueft\n")
            f.write(f"{tag}\t{time.strftime('%H:%M', time.gmtime())}\t{status}\t{k['aktiv']}\t{k['ohne_block']}\t{neu}\t{erw}\t{sum(z.values())}\n")
    return 0 if status in ("schluss", "budget") else 5


def verlauf_lesen(pfad=VERLAUF):
    if not os.path.exists(pfad):
        return []
    zeilen = [l.rstrip("\n").split("\t") for l in open(pfad, encoding="utf-8")][1:]
    return [{"datum": t[0], "status": t[2], "aktiv": int(t[3]), "ohne": int(t[4]), "neu": int(t[5]), "erw": int(t[6]), "geprueft": int(t[7])}
            for t in zeilen if len(t) >= 8]


def fortschritt_zeilen(v, tag):
    """Rein: Verlauf → Ausgabezeilen (erste = Kennzahl, «Tempo: …», ggf. «⚠️ TEMPO: …»)."""
    if not v:
        return ["ELEKTRONIK-SPECS-TAG: noch kein Lauf (Tagesjob 02:00–04:00 UTC, Deckel 250)"]
    l = v[-1]
    ohne_jetzt = max(0, l["ohne"] - l["neu"])
    tage7 = (dt.date.fromisoformat(tag) - dt.timedelta(days=7)).isoformat()
    w = [x for x in v if x["datum"] > tage7]
    neu7 = sum(x["neu"] for x in w)
    tage_mit = len({x["datum"] for x in w}) or 1
    tempo = neu7 / tage_mit
    out = [f"ELEKTRONIK-SPECS-TAG: ohne Block ≈ {ohne_jetzt} von {l['aktiv']} (Lauf {l['datum']}, {l['status']}: +{l['neu']} Blöcke, +{l['erw']} erweitert, {l['geprueft']} geprüft)",
           f"Tempo: Ø {tempo:.0f} neue Blöcke je Lauftag (7 T, {tage_mit} Lauftage)" + (f" · Rest ≈ {ohne_jetzt / tempo:.0f} Tage" if tempo > 0 else "")]
    alter = (dt.date.fromisoformat(tag) - dt.date.fromisoformat(l["datum"])).days
    if alter > 2:
        out.append(f"⚠️ TEMPO: seit {alter} Tagen kein Lauf (letzter {l['datum']}) — Log /tmp/elektronik_specs_tag.log, Marke dropship/_elektronik_specs_tag.json")
    elif len(w) >= 3 and neu7 == 0:
        out.append("⚠️ TEMPO: 3+ Läufe ohne neuen Block — Liste/CJ-Konto 2 prüfen")
    return out


def selbsttest():
    f = 0

    def ok(n, ist, soll):
        nonlocal f
        if ist != soll:
            f += 1
            print(f"✗ {n}: {ist!r} ≠ {soll!r}")
    ok("neu", ergebnis("  ✔ akku-drohne-x (9 Zeilen) kein-fr"), ("akku-drohne-x", "neu"))
    ok("upgrade", ergebnis("  ✔ UPGRADE mp3-player (3 → 5 Zeilen) fr+2"), ("mp3-player", "erweitert"))
    ok("keine fakten", ergebnis("  keine belegten Fakten kabel-usb"), ("kabel-usb", "keine-fakten"))
    ok("abgelehnt", ergebnis("  ⏭ m22-beamer: Zeile «Stromversorgung» würde sich ändern"), ("m22-beamer", "abgelehnt"))
    ok("abgelehnt live", ergebnis("  ⏭ m22-beamer (live): x"), ("m22-beamer", "abgelehnt"))
    ok("block live → kein Ledger", ergebnis("  ⏭ Block live nicht mehr da m22"), None)
    ok("ausgelistet", ergebnis("  ⛔ bei CJ ausgelistet (1602002): drohne-z → DRAFT + cj-entfernt"), ("drohne-z", "cj-entfernt"))
    ok("nicht geschrieben → kein Ledger", ergebnis("  ⛔ nicht geschrieben drohne-z []"), None)
    ok("unklar drossel → kein Ledger", ergebnis("  unklar kopfhoerer-a Too Many Requests"), None)
    ok("unklar not found", ergebnis("  unklar kopfhoerer-a Product not found"), ("kopfhoerer-a", "cj-nicht-gefunden"))
    ok("fremde liste", ergebnis("  hat-liste (fremd oder ohne UPGRADE=1): lampe-b"), ("lampe-b", "fremde-liste"))
    ok("dry-zeile → kein Ledger", ergebnis("  [DRY] drohne-q → 5 Zeilen: Akku"), None)
    ok("schluss", bool(SCHLUSS.search("geprüft 200 · gesetzt 58 · ohne Fakten 39")), True)
    ok("schluss dry", bool(SCHLUSS.search("[DRY] geprüft 3 · gesetzt 2 · ohne Fakten 1")), True)
    e = [("a", "2026-12-16", "neu"), ("b", "2026-10-01", "keine-fakten"), ("c", "2026-12-17", "abgelehnt")]
    ok("gesperrt 45 T", gesperrt(e, "2026-12-17"), {"a", "c"})
    ok("heute_schon", heute_schon(e, "2026-12-17"), 1)
    ok("fenster 01", im_fenster(1), False)
    ok("fenster 02", im_fenster(2), True)
    ok("fenster 03", im_fenster(3), True)
    ok("fenster 04", im_fenster(4), False)
    v = [{"datum": "2026-12-17", "status": "schluss", "aktiv": 5720, "ohne": 3350, "neu": 200, "erw": 3, "geprueft": 250}]
    z = fortschritt_zeilen(v, "2026-12-18")
    ok("fortschritt kennzahl", z[0].startswith("ELEKTRONIK-SPECS-TAG: ohne Block ≈ 3150 von 5720"), True)
    ok("fortschritt tempo", z[1].startswith("Tempo: Ø 200"), True)
    ok("fortschritt kein alarm", any("⚠️" in x for x in z), False)
    ok("fortschritt alt", any("⚠️ TEMPO: seit 4 Tagen" in x for x in fortschritt_zeilen(v, "2026-12-21")), True)
    ok("fortschritt leer", fortschritt_zeilen([], "2026-12-17")[0].startswith("ELEKTRONIK-SPECS-TAG: noch kein Lauf"), True)
    print("SELBSTTEST", "grün" if not f else f"ROT ({f})")
    return 1 if f else 0


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    if "--fortschritt" in a:
        for z in fortschritt_zeilen(verlauf_lesen(), heute()):
            print(z)
        return 0
    return lauf(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
