#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""aban news — Shop-Selbsttest (prüft die interne Konsistenz der Verkaufskette).

Verifiziert OHNE Netz/Live-Kauf, dass alles zusammenpasst:
  Katalog ↔ Live-Produkte (shop-products.json) ↔ geschützte Kit-ZIPs ↔ Download-Gate-Hash.

Mit gesetztem DOWNLOAD_SALT prüft es zusätzlich, dass jeder Kit-ZIP exakt den vom
Gate (functions/api/kit-download.js) erwarteten Namen `sha256(slug:salt)[:24].zip` trägt.

    python3 tools/shop_selfcheck.py
    DOWNLOAD_SALT=… python3 tools/shop_selfcheck.py   # zusätzlich Hash-Namen prüfen
    DOWNLOAD_SALT=… python3 tools/shop_selfcheck.py --deploy  # fertige Ausgabe in _site

Exit 0 = ok (ggf. mit Hinweisen), Exit 1 = harter Fehler (Kette gebrochen).
"""
from __future__ import annotations

import argparse
import filecmp
import hashlib
import json
import os
import sys
from decimal import Decimal, InvalidOperation
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ok, warn, fail = [], [], []


def dl_hash(slug: str, salt: str) -> str:
    return hashlib.sha256(f"{slug}:{salt}".encode("utf-8")).hexdigest()[:24]


def preisfehler(catalog, produkte):
    """Gespeicherten Shop-Export mit dem Katalog vergleichen, ohne Kontozugriff."""
    katalog = {k['slug']: k for k in catalog}
    fehler = []
    for p in produkte:
        slug = p.get('slug')
        if slug not in katalog:
            fehler.append(f"Produkt {slug}: keine Katalogzuordnung")
            continue
        if not p.get('buy'):
            continue  # Kein kaufbares Angebot; bisherige Hinweisregel bleibt.
        match = re.fullmatch(r'\s*(CHF|EUR|USD|€|\$)\s*(\d+(?:\.\d{1,2})?)\s*', str(p.get('price', '')))
        try:
            waehrung = {'€': 'eur', '$': 'usd'}.get(match[1], match[1].lower()) if match else None
            cents = Decimal(match[2]) * 100 if match else None
            k = katalog[slug]
            if cents != k['price_cents'] or waehrung != k['currency'].lower():
                fehler.append(f"Produkt {slug}: Preis oder Währung weicht vom Katalog ab")
        except (InvalidOperation, KeyError, AttributeError, TypeError):
            fehler.append(f"Produkt {slug}: Preiszuordnung nicht prüfbar")
    return fehler


def kaufzielfehler(produkte, datei, belegte_ziele):
    """Kaufziele mit dem gespeicherten Stripe-Status der jeweiligen Sprache vergleichen."""
    status = json.loads(datei.read_text(encoding='utf-8')) if datei.exists() else {}
    fehler = []
    kennungen = set()
    for p in produkte:
        slug = p.get('slug')
        if slug in kennungen:
            fehler.append(f"Produkt {slug}: mehrfache Kennung im Shop")
        kennungen.add(slug)
        ziel = p.get('buy')
        if ziel == '':
            continue  # Bewusst gesperrte Angebote dürfen ihren alten Status behalten.
        if not isinstance(ziel, str) or not re.fullmatch(r'https://buy\.stripe\.com/[A-Za-z0-9]+', ziel):
            fehler.append(f"Produkt {slug}: ungültiges Stripe-Kaufziel")
            continue
        if ziel in belegte_ziele:
            fehler.append(f"Produkt {slug}: mehrfach verwendetes Kaufziel")
        belegte_ziele.add(ziel)
        eintrag = status.get(slug) if isinstance(status, dict) else None
        if not isinstance(eintrag, dict) or eintrag.get('link') != ziel:
            fehler.append(f"Produkt {slug}: Kaufziel im gespeicherten Stripe-Status nicht bestätigt")
    return fehler


def paketkennungen(katalog, produkte):
    # Dieselbe Auswahl wie beim Paketbau. Ein aktives Kaufziel braucht auch
    # dann ein Paket, wenn die Freigabe im Katalog versehentlich fehlt.
    return ({k['slug'] for k in katalog if k.get('available', True) is True}
            | {p['slug'] for p in produkte if p.get('buy')})


def main(deploy=False) -> int:
    ok.clear()
    warn.clear()
    fail.clear()
    site = REPO / '_site' if deploy else REPO
    # 1) Pflicht-Dateien der Verkaufskette
    pflicht = ["shop.html", "danke-kit.html", "functions/api/kit-download.js"]
    if deploy:
        pflicht.extend(["en/shop.html", "en/danke-kit.html", "data/shop-products.json",
                        "data/shop-products-en.json"])
    for rel in pflicht:
        (ok if (site / rel).is_file() else fail).append(f"Datei {rel}")

    cat_path = REPO / "data" / "kit-catalog.json"
    if not cat_path.exists():
        fail.append("Deutscher Kit-Katalog fehlt")
        _report()
        return 1
    catalog = json.loads(cat_path.read_text(encoding="utf-8"))
    cat_slugs = [k["slug"] for k in catalog]
    ok.append(f"Katalog: {len(cat_slugs)} Kits ({', '.join(cat_slugs)})")

    # 2) Live-Produkte (vom Stripe-Workflow erzeugt)
    sp = site / "data" / "shop-products.json"
    live = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else []
    live_slugs = {p["slug"] for p in live}
    fail.extend(preisfehler(catalog, live))
    belegte_ziele = set()
    fail.extend(kaufzielfehler(live, REPO / 'data/stripe-state.json', belegte_ziele))
    # Englischer Export hat einen eigenen Katalog und darf keine DE-Zuordnung erben.
    en_cat, en_shop = REPO / 'data/kit-catalog-en.json', site / 'data/shop-products-en.json'
    en_catalog, englisch = [], []
    if en_cat.exists() and en_shop.exists():
        en_catalog = json.loads(en_cat.read_text(encoding='utf-8'))
        englisch = json.loads(en_shop.read_text(encoding='utf-8'))
        fail.extend(preisfehler(en_catalog, englisch))
        fail.extend(kaufzielfehler(englisch, REPO / 'data/stripe-state-en.json', belegte_ziele))
    elif deploy:
        fail.append("Englischer Kit-Katalog oder Shop-Export fehlt")
    for p in live:
        buy = str(p.get("buy", "")).strip()
        if not buy:
            # leer = bewusst „Bald verfügbar" (Shop zeigt sauberen Fallback) -> nur Hinweis
            warn.append(f"Produkt {p.get('slug')}: Bezahllink noch leer (zeigt 'Bald verfügbar')")
    ok.append(f"Live-Produkte (shop-products.json): {len(live)}")
    for s in cat_slugs:
        if s not in live_slugs:
            warn.append(f"Kit '{s}' fehlt im Shop. Vor dem Stripe-Abgleich Betrag, Währung und Lieferzuordnung prüfen.")

    # 3) Geschützte ZIPs
    kits_dir = site / "downloads" / "kits"
    zips = {p.name for p in kits_dir.glob("*.zip") if not p.is_symlink() and p.is_file()}
    ok.append(f"Kit-ZIPs in downloads/kits/: {len(zips)}")

    # 4) Die internen Dateinamen gewähren Zugriff und gehören nie ins Prüfprotokoll.
    salt = os.environ.get("DOWNLOAD_SALT", "").strip()
    if salt:
        de = paketkennungen(catalog, live)
        en = paketkennungen(en_catalog, englisch)
        if de & en:
            fail.append("Gleiche Paketkennung für zwei Sprachversionen")
        if deploy and (not live or not englisch):
            fail.append("Leerer Shop-Export im Deploy")
        for slug in sorted(de | en):
            name = f"{dl_hash(slug, salt)}.zip"
            if name not in zips:
                fail.append(f"ZIP für '{slug}' fehlt")
            elif deploy:
                # Mit der bereits beim Bau geprüften Datei byteweise abgleichen.
                quelle = REPO / "downloads" / "kits" / name
                try:
                    gleich = filecmp.cmp(quelle, kits_dir / name, shallow=False)
                except OSError:
                    gleich = False
                if not gleich:
                    fail.append(f"ZIP für '{slug}' stimmt nicht mit dem Paketbau überein")
        if not fail:
            ok.append(f"ZIP-Zuordnungen geprüft (DE {len(de)}, EN {len(en)})")
    elif deploy:
        fail.append("ZIP-Zuordnung im Deploy ohne DOWNLOAD_SALT nicht prüfbar")
    else:
        warn.append("DOWNLOAD_SALT nicht gesetzt → Hash-Namen der ZIPs nicht geprüft "
                    "(lokal optional; im CI/Cloudflare ist das Secret entscheidend)")

    _report()
    return 1 if fail else 0


def _report():
    for x in ok:
        print(f"  ✓ {x}")
    for x in warn:
        print(f"  ⚠ {x}")
    for x in fail:
        print(f"  ✗ {x}")
    print(f"\n{'✗ FEHLER' if fail else '✓ OK'}: "
          f"{len(ok)} ok · {len(warn)} Hinweise · {len(fail)} Fehler")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deploy", action="store_true", help="Dateien im fertigen Verzeichnis _site prüfen")
    sys.exit(main(deploy=parser.parse_args().deploy))
