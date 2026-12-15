#!/usr/bin/env python3
"""musik_ab.py — Musik-A/B auf TikTok (15.12.2026), Python-Zwilling von automation/lib/musik_ab.mjs.

Zuteilung: SHA-256 über «<warengruppe>|<produkt-id>» → erstes Byte gerade = A (eigene Musik), ungerade = B (Trendton TikTok).
Produkt-ID = Reel-ID ohne «cjreel-»/«bildreel-»; andere Reels haben keine Gruppe. Spalte 9 von social/_musik_verlauf.txt = «ab:A|B»;
ältere Zeilen ohne Spalte 9 bekommen beim Lesen dieselbe Rechnung.

    python3 automation/musik_ab.py --selbsttest     # inkl. Vergleich mit dem JS-Zwilling (node), wenn node da ist
"""
import hashlib
import os
import re
import subprocess
import sys

_PID = re.compile(r"^(?:cjreel|bildreel)-(.+)$")


def produkt_id(reel_id):
    m = _PID.match(str(reel_id or "").strip())
    return m.group(1).strip() if m else None


def ab_gruppe(warengruppe, reel_id):
    pid = produkt_id(reel_id)
    if not pid:
        return None
    wg = str(warengruppe or "").strip().lower() or "allgemein"
    return "B" if hashlib.sha256(f"{wg}|{pid}".encode("utf-8")).digest()[0] & 1 else "A"


def ab_aus_feldern(f):
    m = re.match(r"^ab:([AB])$", (f[8] if len(f) > 8 else "").strip())
    return m.group(1) if m else ab_gruppe(f[3] if len(f) > 3 else "", f[4] if len(f) > 4 else "")


def mit_ab_spalte(zeile, gruppe):
    """Spalte 9 anhängen, nur wenn es noch keine gibt; fehlende Spalte 8 bleibt leer (nichts wird verschoben)."""
    if not gruppe:
        return zeile
    f = zeile.split("\t")
    if len(f) >= 9:
        return zeile
    f += [""] * (8 - len(f))
    f.append(f"ab:{gruppe}")
    return "\t".join(f)


def selbsttest():
    fehler = []

    def t(n, soll, ist):
        if soll != ist:
            fehler.append(f"{n}: erwartet {soll!r}, gemessen {ist!r}")

    t("produktId cj", "1772796977965707264", produkt_id("cjreel-1772796977965707264"))
    t("produktId montage", None, produkt_id("montage-2026-12-01"))
    t("Vektor 1", "B", ab_gruppe("home", "cjreel-1772796977965707264"))
    t("Vektor 2", "B", ab_gruppe("mode", "cjreel-1723221132863610880"))
    t("Vektor 3", "A", ab_gruppe("beauty", "bildreel-augencreme-ringe-und-feuchtigkeit-261504"))
    t("Gross/Leer", ab_gruppe("mode", "cjreel-1"), ab_gruppe(" MODE", "cjreel-1"))
    t("leer = allgemein", ab_gruppe("allgemein", "cjreel-9"), ab_gruppe("", "cjreel-9"))
    t("7 → 9", "a\tb\tc\td\tcjreel-1\tstimme:nein\tanteil\t\tab:A", mit_ab_spalte("a\tb\tc\td\tcjreel-1\tstimme:nein\tanteil", "A"))
    t("8 → 9", "a\tb\tc\td\te\tf\tg\tquelle:bild\tab:B", mit_ab_spalte("a\tb\tc\td\te\tf\tg\tquelle:bild", "B"))
    t("9 bleibt", "1\t2\t3\t4\t5\t6\t7\t8\tx", mit_ab_spalte("1\t2\t3\t4\t5\t6\t7\t8\tx", "B"))
    t("Spalte 9 gewinnt", "A", ab_aus_feldern(["t", "m", "0", "home", "cjreel-1772796977965707264", "", "", "", "ab:A"]))
    t("gerechnet", "B", ab_aus_feldern(["t", "m", "0", "home", "cjreel-1772796977965707264", "", ""]))
    b = sum(ab_gruppe("gadget", f"cjreel-{i}") == "B" for i in range(2000))
    if not 900 <= b <= 1100:
        fehler.append(f"Balance {b}/2000")
    # Zwilling: 300 Paare gegen node
    node = next((n for n in ("/opt/node22/bin/node", "node") if os.path.exists(n) or n == "node"), "node")
    js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib", "musik_ab.mjs")
    paare = [(wg, f"{pre}-{i}x{wg[:2]}") for i in range(50) for wg in ("mode", "home", "") for pre in ("cjreel", "bildreel")]
    try:
        r = subprocess.run([node, js, "--viele"], input="\n".join(f"{w}\t{i}" for w, i in paare) + "\n", capture_output=True, text=True, timeout=30)
        js_g = r.stdout.split()
        py_g = [ab_gruppe(w, i) or "-" for w, i in paare]
        if js_g != py_g:
            fehler.append(f"JS/Python verschieden ({sum(a != b for a, b in zip(js_g, py_g))} von {len(paare)}, {len(js_g)} JS-Zeilen)")
        zwilling = f"JS=Python {len(paare)}/{len(paare)}" if js_g == py_g else "JS≠Python"
    except (OSError, subprocess.SubprocessError) as e:
        zwilling = f"JS-Vergleich übersprungen ({type(e).__name__})"
    return fehler, zwilling


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        f, z = selbsttest()
        print(("musik_ab.py Selbsttest ROT:\n  " + "\n  ".join(f)) if f else f"musik_ab.py Selbsttest grün (13 Prüfungen, {z})")
        sys.exit(1 if f else 0)
    if len(sys.argv) == 3:
        print(ab_gruppe(sys.argv[1], sys.argv[2]) or "-")
