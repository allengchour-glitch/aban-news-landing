#!/usr/bin/env python3
"""Baut den Finanz-Kompass (Produkt) aus den VIER Rechen-Engines (Budget, Schulden, Mietzins, Kompass).

    python3 tools/kompass/build.py   # → content/packs/de/finanz-kompass/finanz-kompass.html
Feste Marke /*ENGINES*/ statt Regex (Lehre aus tools/schulden/build.py).
"""
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parent.parent
ROOT = TOOLS.parent
sys.path.insert(0, str(ROOT / "automation"))
from build_product_pack import plan_bauen

html, engine = plan_bauen(TOOLS, "finanz-kompass")
ziel = ROOT / "content" / "packs" / "de" / "finanz-kompass" / "finanz-kompass.html"
ziel.parent.mkdir(parents=True, exist_ok=True)
ziel.write_text(html, encoding="utf-8")
print(f"→ {ziel.relative_to(ROOT)}")

seite = ROOT / "finanz-kompass-schweiz.html"
s = seite.read_text(encoding="utf-8")
a, e = "/*ENGINE-START*/", "/*ENGINE-END*/"
assert s.count(a) == 1 and s.count(e) == 1, "Engine-Marken fehlen oder doppelt"
neu = s[:s.index(a) + len(a)] + "\n" + engine + "\n" + s[s.index(e):]
if neu != s:
    seite.write_text(neu, encoding="utf-8")
print(f"→ {seite.relative_to(ROOT)} (Engine-Block)")
