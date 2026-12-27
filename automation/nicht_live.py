#!/usr/bin/env python3
"""nicht_live.py — EINE Frage vor jeder Reaktivierung: Trägt das Produkt einen Tag, der auf «-nicht-live» endet? (27.12.2026)

ANLASS: Die zweite Sitzung (origin/main) stellt rechtlich heikle Ware auf Entwurf und markiert sie mit «recht-<gruppe>-nicht-live», «lizenz-nicht-live»,
«marken-faelschung-nicht-live» … (gemessen 27.12.: 610 Entwürfe, 60 Gründe, 0 wieder aktiv). Unsere Wiederbeleber (CJ-Versand, Lager, Lieferantenref)
kannten diese Endung nicht: sobald so ein Produkt zusätzlich «ausverkauft-lieferant» trug und wieder lieferbar war, hätten sie es online gestellt.

REGEL: Tag endet auf «-nicht-live» → bleibt Entwurf. Aufheben darf ihn nur, wer den Grund geklärt hat (SHARED-MEMORY.md auf main).
Gefragt wird über `klinge_ch_wache.klingen_tor()` (das eine Tor vor jeder Reaktivierung) und in den Sperrlisten der übrigen Rückholer.

    python3 automation/nicht_live.py --wache       eine Zeile; Exit 1, wenn ein so markiertes Produkt aktiv ist (liest den Export der Klingen-Wache, schreibt nichts)
    python3 automation/nicht_live.py --selbsttest
"""
import json
import os
import sys
import time

ENDUNG = "-nicht-live"
EXPORT = os.environ.get("NICHT_LIVE_EXPORT", "/tmp/klinge_voll_export.jsonl")     # ACTIVE + DRAFT mit Tags, täglich von klinge_ch_wache.py
MAX_H = float(os.environ.get("NICHT_LIVE_MAX_H", "50"))


def sperr_tag(tags):
    """→ der erste Tag, der auf «-nicht-live» endet, sonst ''."""
    for t in tags or []:
        if str(t).strip().lower().endswith(ENDUNG):
            return str(t).strip()
    return ""


def zaehle(zeilen):
    """→ (Entwürfe, [(handle, tag) aktiver Produkte], gelesene Produkte)"""
    entwurf, aktiv, n = 0, [], 0
    for z in zeilen:
        if '"status"' not in z:
            continue
        try:
            p = json.loads(z)
        except ValueError:
            continue
        if "tags" not in p:
            continue
        n += 1
        t = sperr_tag(p["tags"])
        if not t:
            continue
        if p.get("status") == "ACTIVE":
            aktiv.append((p.get("handle") or p.get("id") or "?", t))
        else:
            entwurf += 1
    return entwurf, aktiv, n


def wache():
    if not os.path.exists(EXPORT):
        return 1, f"⚠️ NICHT-LIVE: kein Export ({EXPORT}) — nicht gemessen"
    alt = (time.time() - os.path.getmtime(EXPORT)) / 3600
    with open(EXPORT, encoding="utf-8") as f:
        entwurf, aktiv, n = zaehle(f)
    if n < 1000 or alt > MAX_H:
        return 1, f"⚠️ NICHT-LIVE: Export unbrauchbar ({n} Produkte, {alt:.0f} h alt) — nicht gemessen"
    if aktiv:
        return 1, (f"⚠️ NICHT-LIVE: {len(aktiv)} gesperrte Produkte sind wieder AKTIV: " + ", ".join(f"{h} ({t})" for h, t in aktiv[:6])
                   + " → auf Entwurf setzen und den Rückholer suchen, der sie freigab")
    return 0, f"NICHT-LIVE: {entwurf} gesperrte Entwürfe, 0 wieder aktiv ({n} Produkte geprüft, Stand {alt:.0f} h)"


def selbsttest():
    f = []
    ok = lambda name, x: x or f.append(name)                                       # noqa: E731
    ok("Endung erkannt", sperr_tag(["neu", "recht-ipl-nicht-live"]) == "recht-ipl-nicht-live")
    ok("Grossschreibung und Leerzeichen", sperr_tag([" Lizenz-Nicht-Live "]) == "Lizenz-Nicht-Live")
    ok("nur am Ende", sperr_tag(["nicht-live-moebel-sperrig", "recht-ipl-geprueft"]) == "")
    ok("leer", sperr_tag([]) == "" and sperr_tag(None) == "")
    z = [json.dumps(x) for x in ({"id": 1, "status": "ACTIVE", "handle": "a", "tags": ["x-nicht-live"]}, {"id": 2, "status": "DRAFT", "handle": "b", "tags": ["x-nicht-live"]},
                                 {"id": 3, "status": "ACTIVE", "handle": "c", "tags": ["neu"]}, {"sku": "v", "__parentId": 1})] + ["kaputt \"status\""]
    ok("Zählung", zaehle(z) == (1, [("a", "x-nicht-live")], 3))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from klinge_ch_wache import klingen_tor
    ok("das Tor vor der Reaktivierung fragt mit", klingen_tor("Holzbox", ["recht-uvc-nicht-live"])[0] is True and "recht-uvc-nicht-live" in klingen_tor("Holzbox", ["recht-uvc-nicht-live"])[1])
    ok("normale Ware bleibt frei", klingen_tor("Holzbox", ["neu"])[0] is False)
    import lagerstand_hygiene as lh
    ok("Lager-Rückholer kennt die Endung", any(s in "lizenz-nicht-live" for s in lh.SPERR_TAGS))
    hier = os.path.dirname(os.path.abspath(__file__))
    for datei in ("cj_versand_ch_guard.py", "ohne_lieferantenref_guard.py", "cj_versand_ch_revive.py", "cj_verfuegbarkeit.py"):
        ok(f"{datei} fragt das Tor", "klingen_tor(" in open(os.path.join(hier, datei), encoding="utf-8").read())
    print("NICHT-LIVE SELBSTTEST " + ("OK" if not f else "FEHLER: " + "; ".join(f)))
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    rc, zeile = wache()
    print(zeile)
    sys.exit(rc)
