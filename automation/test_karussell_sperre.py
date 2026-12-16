#!/usr/bin/env python3
"""Gleichlauf Bauer ↔ Poster (16.12.2026): tiktok_karussell.SPERR_MUSTER muss genau kanal_sperren.mjs SPERR_MUSTER + «|rueckhol» sein,
sonst baut der Bauer Karussells, die ig_karussell_post.mjs nie postet (Fall 16.12.: 5 ready-Sets mit «rueckhol-0907»).
Aufruf: python3 automation/test_karussell_sperre.py  → Exit 0 = gleich."""
import os, re, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import tiktok_karussell as K
js = open(os.path.join(HIER, "lib", "kanal_sperren.mjs"), encoding="utf-8").read()
m = re.search(r"export const SPERR_MUSTER = /(.+?)/i;", js)
f = 0
def pruefe(name, ist, soll):
    global f
    if ist != soll: print("FEHLER", name, repr(ist), "≠", repr(soll)); f += 1
pruefe("Muster gleich", K.SPERR_MUSTER.pattern, m.group(1) + "|rueckhol")
for tags, soll in ((["rueckhol-0907", "hype-jetzt"], True), (["social-pause-weihnachten"], True), (["nicht-bewerben"], True),
                   (["hype-jetzt", "cj-real", "neu"], False), (["weihnachten-chlager-1612"], False), ([], False)):
    pruefe(f"Tags {tags}", K.social_gesperrt(tags), soll)
# Produkt-Schlüssel wie post_guard.produktKey('', handle) (echte Fälle 16.12.)
pruefe("Schlüssel Karo-Tote", K.produkt_schluessel("karo-tote-alltag-schultertasche-herren-833792"), "slug:karo-tote-alltag-schultertasche-herren")
pruefe("Schlüssel Mantel", K.produkt_schluessel("weisser-kapuzen-shearling-mantel-631600"), "slug:weisser-kapuzen-shearling-mantel")
pruefe("Schlüssel pid", K.produkt_schluessel("x-15466876797313"), "pid:15466876797313")
led = K.gemeinsam_gepostet()
pruefe("Ledger kennt Karo-Tote", K.produkt_schluessel("karo-tote-alltag-schultertasche-herren-833792") in led, True)
print("OK" if not f else f"{f} Fehler"); sys.exit(1 if f else 0)
