#!/usr/bin/env python3
"""Nur die beiden Textprodukte mit den geprüften Shopdaten abgleichen.

Trockenlauf mit python3 tools/add_product_crosslink.py --dry
"""
if __package__:
    from .add_kit_crosslink import main
else:
    from add_kit_crosslink import main


if __name__ == "__main__":
    raise SystemExit(main(auswahl={"prompt-bibliothek", "vorlagen-set"}))
