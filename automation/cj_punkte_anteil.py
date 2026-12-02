#!/usr/bin/env python3
"""cj_punkte_anteil.py — wer verbraucht die CJ-PUNKTE (nicht die Aufrufe)? (Vorschlag Spähtrupp cj-punkte, 02.12.2026)

ANLASS: Der Takt-Bericht (cj_takt_bericht.py) zählt AUFRUFE. cj_perpetual stand darin bei 5,9 % — es verbrannte aber 39,5 % der
Tagespunkte (563 Messsonden = product/list à 50 + 770 Sweep-Seiten à 50, null Produkte). Punkte ≠ Aufrufe (Journal 29.09.: Video-Index
2'025 Aufrufe = 81 % des Tages). Dieses Skript rechnet Aufrufe × Punkte je Aufruf und meldet eine Zeile für die Aufseher-Ausgabe.

Preise (GEMESSEN/Doku): product/list 50 · product/query, variant/query, stock, freightCalculate 10 · Bestell-/Zahl-/Track-/Dispute-Endpunkte 0.
category_fill 29 = Mischpreis (≈ 47 % Listen à 50, Rest query à 10), per Regression 00:22–00:46 am 02.12. Die 1600300-Sweep-Seiten von
cj_trending_import laufen OHNE Takt: gezählt werden die Zeilen «API-Fehler code=1600300» in /tmp/cj_perp.log (je 50 Punkte).
  python3 automation/cj_punkte_anteil.py            # Zeile «CJ-PUNKTE: …»
  python3 automation/cj_punkte_anteil.py --test
"""
import collections, glob, os, re, sys, time

PREISE = (("cj_category_fill", 29), ("cj_sku_import", 29), ("cj_perpetual", 50), ("cj_video_index", 50),
          ("cj_order", 0), ("cj_fulfill", 0), ("cj_zahlung", 0), ("versand_stillstand", 0), ("paket_waechter", 0),
          ("cj_dispute", 0), ("bestell", 0), ("cj_takt", 0))
STANDARD = 10                      # alles andere ist ein product/query-artiger Aufruf
OHNE_ERGEBNIS = ("cj_perpetual", "cj_trending_import")   # Klasse «verbrennt Punkte, liefert 0 Produkte» (Stand 02.12.)
WARN_ANTEIL = 0.10


def preis(name):
    for pre, p in PREISE:
        if name.startswith(pre):
            return p
    return STANDARD


def rechnen(zeilen, sweep_fehler=0):
    """zeilen: Takt-Protokoll «epoche\\tskript» → (Counter Punkte je Skript, Counter Aufrufe)."""
    n, pk = collections.Counter(), collections.Counter()
    for z in zeilen:
        t = z.rstrip("\n").split("\t")
        if len(t) == 2:
            n[t[1]] += 1
            pk[t[1]] += preis(t[1])
    if sweep_fehler:
        pk["cj_trending_import (ohne Takt)"] += 50 * sweep_fehler
    return pk, n


def sweeps_heute(pfad="/tmp/cj_perp.log", tag=None):
    tag = tag or time.strftime("%Y-%m-%d", time.gmtime())
    heute, z = False, 0
    try:
        for l in open(pfad, errors="replace"):
            m = re.match(r"^\[(\d{4}-\d\d-\d\d) ", l)
            if m:
                heute = m.group(1) == tag
            if heute and "API-Fehler code=1600300" in l:
                z += 1
    except OSError:
        pass
    return z


def zeile(pk, n, total=None):
    summe = sum(pk.values()) or 1
    teile = []
    for name, p in pk.most_common(4):
        teile.append(f"{name.replace('.mjs', '').replace('.py', '')} {100 * p / summe:.0f} %")
    verschwendet = sum(p for k, p in pk.items() if k.startswith(OHNE_ERGEBNIS))
    warn = verschwendet / summe > WARN_ANTEIL
    kopf = "⚠️ " if warn else ""
    tb = f" von 2×Total {2 * total:,}".replace(",", "'") if total else ""
    z = f"{kopf}CJ-PUNKTE: ≈ {summe:,}".replace(",", "'") + tb + " · " + " · ".join(teile)
    if warn:
        z += f" · {100 * verschwendet / summe:.0f} % ohne Ergebnis ({', '.join(OHNE_ERGEBNIS)}) → dropship/_CJ_PERPETUAL_AUS"
    return z


def total_lesen():
    try:
        t = [int(m) for m in re.findall(r"total=(\d+)", open("/tmp/besuchte_seiten_lieferbar.log", errors="replace").read())]
        return t[-1] if t else None
    except OSError:
        return None


def test():
    z = ["1\tcj_kosten_backfill.mjs"] * 100 + ["2\tcj_perpetual.mjs"] * 10 + ["3\tcj_order_engine.py"] * 50 + ["4\tcj_category_fill.mjs"] * 10
    pk, n = rechnen(z, sweep_fehler=70)
    assert pk["cj_kosten_backfill.mjs"] == 1000 and pk["cj_perpetual.mjs"] == 500 and pk["cj_order_engine.py"] == 0, pk
    assert pk["cj_trending_import (ohne Takt)"] == 3500 and pk["cj_category_fill.mjs"] == 290, pk
    assert zeile(pk, n).startswith("⚠️ CJ-PUNKTE"), zeile(pk, n)
    pk2, n2 = rechnen(z[:100] + z[110:], sweep_fehler=0)
    assert not zeile(pk2, n2).startswith("⚠️"), zeile(pk2, n2)
    mutant = dict(pk); mutant["cj_perpetual.mjs"] = 0; mutant["cj_trending_import (ohne Takt)"] = 0
    assert not zeile(collections.Counter(mutant), n).startswith("⚠️"), "Mutant (Verschwendung 0) darf nicht warnen"
    print("Selbsttest 5/5")


if __name__ == "__main__":
    if "--test" in sys.argv:
        test(); sys.exit(0)
    tag = time.strftime("%Y-%m-%d", time.gmtime())
    try:
        zl = open(f"/tmp/cj_takt_{tag}.log", errors="replace").readlines()
    except OSError:
        print("CJ-PUNKTE: kein Takt-Protokoll heute"); sys.exit(0)
    pk, n = rechnen(zl, sweeps_heute(tag=tag))
    print(zeile(pk, n, total_lesen()))
