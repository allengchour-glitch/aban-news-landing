#!/usr/bin/env python3
"""Baut den Budget-Plan (Produkt) und die Gratis-Seite aus EINER Rechen-Engine.

    python3 tools/budget/build.py   # → content/packs/de/budget-plan/budget-plan.html
                                    #   + Engine-Block in budget-rechner-schweiz.html
Feste Marken statt Regex (Lehre aus tools/schulden/build.py: ein zu gieriges Muster löschte die Oberfläche).
"""
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parent.parent
ROOT = TOOLS.parent
sys.path.insert(0, str(ROOT / "automation"))
from build_product_pack import plan_bauen

html, engine = plan_bauen(TOOLS, "budget-plan")
ziel = ROOT / "content" / "packs" / "de" / "budget-plan" / "budget-plan.html"
ziel.parent.mkdir(parents=True, exist_ok=True)
ziel.write_text(html, encoding="utf-8")
print(f"→ {ziel.relative_to(ROOT)}")

seite = ROOT / "budget-rechner-schweiz.html"
if seite.exists():
    s = seite.read_text(encoding="utf-8")
    a, e = "/*ENGINE-START*/", "/*ENGINE-END*/"
    assert s.count(a) == 1 and s.count(e) == 1, "Engine-Marken fehlen oder doppelt"
    neu = s[:s.index(a) + len(a)] + "\n" + engine + "\n" + s[s.index(e):]
    if neu != s:
        seite.write_text(neu, encoding="utf-8")
    print(f"→ {seite.relative_to(ROOT)} (Engine-Block)")
