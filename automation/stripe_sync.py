#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""aban news — Stripe-Shop autonom einrichten (no-op-sicher).

Für jedes Kit aus data/kit-catalog.json wird per Stripe-API (im Gegensatz zu Lemon
Squeezy erlaubt Stripe das!) idempotent angelegt:
  - Produkt + Preis (EUR)
  - Payment Link (Checkout) mit Redirect auf die Danke-Seite (geschützter Download)

Ergebnis: data/shop-products.json (liest shop.html) + data/stripe-state.json (IDs, idempotent).
Die Download-Datei wird unter einem mit DOWNLOAD_SALT gehashten Namen ausgeliefert
(unrätbar) — die Cloudflare-Function functions/api/kit-download.js gibt sie erst nach
verifizierter Stripe-Zahlung frei.

No-op ohne STRIPE_API_KEY (Exit 0).

    python3 automation/stripe_sync.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "data" / "kit-catalog.json"
STATE = REPO / "data" / "stripe-state.json"
OUT = REPO / "data" / "shop-products.json"
SITE = os.environ.get("ABAN_SITE_URL", "https://abannews.com").rstrip("/")
API = os.environ.get("STRIPE_API_BASE", "https://api.stripe.com/v1")


def dl_hash(slug: str, salt: str) -> str:
    return hashlib.sha256(f"{slug}:{salt}".encode("utf-8")).hexdigest()[:24]


def stripe_get(path: str, key: str) -> dict:
    req = urllib.request.Request(f"{API}{path}", headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def link_id_finden(url: str, key: str) -> str:
    """Payment-Link-ID zu einer URL (ältere Status-Einträge haben nur die URL)."""
    nach = ""
    for _ in range(20):
        seite = stripe_get(f"/payment_links?limit=100{'&starting_after=' + nach if nach else ''}", key)
        for pl in seite.get("data", []):
            if pl.get("url") == url:
                return pl["id"]
        if not seite.get("has_more") or not seite.get("data"):
            return ""
        nach = seite["data"][-1]["id"]
    return ""


def stripe(path: str, params: list[tuple], key: str) -> dict:
    data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(f"{API}{path}", data=data,
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def kaufziel(status: dict, cents: int, currency: str) -> str:
    """Nur einen zum beworbenen Betrag bekannten Checkout übernehmen."""
    if (not isinstance(status, dict) or type(status.get("cents")) is not int
            or status["cents"] != cents or status.get("currency") != currency):
        return ""
    link = status.get("link", "")
    return link if isinstance(link, str) else ""


def workbook_preis_passt(kit: dict) -> bool:
    """Die eigene Verkaufsseite des Workbooks und der Shop müssen dasselbe anbieten."""
    if type(kit.get("price_cents")) is not int or not isinstance(kit.get("currency"), str):
        return False
    try:
        seite = (REPO / "ki-sichtbarkeit-audit.html").read_text(encoding="utf-8")
        # Genau das Produkt, das auch der Kaufknopf liest. Bei fehlender oder
        # doppelter Auszeichnung bleibt der E-Mail-Weg bestehen.
        produkt, = re.findall(r'<script\b[^>]*\sid="workbook-produkt"[^>]*>(.*?)</script>', seite, re.S)
        sichtbar, = re.findall(r'<div class="price">\s*([^<]+)<small>', seite)
        angebot = json.loads(produkt)["offers"]
        preis = angebot["price"]
        waehrung = angebot["priceCurrency"]
    except (OSError, ValueError, KeyError, TypeError):
        return False
    if not isinstance(preis, str) or not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{2})?", preis):
        return False
    anzeige = re.fullmatch(r"([0-9]{1,9}(?:[.,][0-9]{2})?)\s*(€|EUR|CHF|USD|\$)", sichtbar.strip())
    if not anzeige:
        return False
    einheit = {"€": "EUR", "$": "USD"}.get(anzeige[2], anzeige[2])

    def cents(wert):
        betrag, _, rest = wert.replace(",", ".").partition(".")
        return int(betrag) * 100 + int(rest or "0")

    return (kit["currency"].upper() == waehrung == einheit
            and kit["price_cents"] == cents(preis) == cents(anzeige[1]) > 0)


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--catalog", default=str(CATALOG))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--state", default=str(STATE))
    ap.add_argument("--danke", default="/danke-kit.html", help="Redirect-Ziel nach Kauf")
    args = ap.parse_args()
    catalog_path, out_path, state_path = Path(args.catalog), Path(args.out), Path(args.state)

    key = os.environ.get("STRIPE_API_KEY", "").strip()
    if not catalog_path.exists():
        print(f"Kein {catalog_path} — nichts zu tun.")
        return 0
    salt = os.environ.get("DOWNLOAD_SALT", "").strip()
    if not salt:
        print("::warning::DOWNLOAD_SALT fehlt — Download-Namen wären rätbar. Setze ein Secret DOWNLOAD_SALT.")
    if not key:
        # WICHTIG (Lehre 2026-06-11): KEINE Stripe-Calls, aber die Shop-Datei TROTZDEM
        # vollständig aus Katalog + bekanntem Status neu schreiben. So kann ein fehlender
        # ODER falscher Key (z. B. Publishable statt Secret → 403 secret_key_required) den
        # Shop NIE mehr leeren — neue/unbestätigte Produkte erscheinen als „bald verfügbar".
        print("STRIPE_API_KEY nicht gesetzt → keine Stripe-Calls; Shop-Datei wird "
              "non-destruktiv aus Katalog + Status neu geschrieben.")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    products = []
    SYM = {"eur": "€", "chf": "CHF ", "usd": "$"}
    created = 0
    for kit in catalog:
        slug, title = kit["slug"], kit["title"]
        if slug == "ki-sichtbarkeit-audit" and not workbook_preis_passt(kit):
            print("::warning::Audit-Workbook ausgelassen. Betrag und Währung auf der Verkaufsseite "
                  "und im Katalog abgleichen. Kein Stripe-Aufruf für das Workbook.")
            continue
        cents = int(kit["price_cents"])
        cur = kit.get("currency", "eur").lower()
        available = kit.get("available", True) is True
        if not available:
            print(f"• Angebot gesperrt: {slug} — keine freigegebene Lieferquelle")
        if key and available:
            try:
                if slug not in state or state[slug].get("currency") != cur:
                    prod = stripe("/products", [("name", title), ("metadata[slug]", slug)], key)
                    price = stripe("/prices", [("product", prod["id"]), ("unit_amount", str(cents)),
                                               ("currency", cur)], key)
                    # Zahlarten kommen automatisch aus den Dashboard-Einstellungen
                    # (Karte immer; TWINT erscheint bei CHF, sobald im Stripe-Dashboard aktiviert).
                    link = stripe("/payment_links", [
                        ("line_items[0][price]", price["id"]), ("line_items[0][quantity]", "1"),
                        ("metadata[slug]", slug),
                        ("after_completion[type]", "redirect"),
                        ("after_completion[redirect][url]",
                         f"{SITE}{args.danke}?slug={slug}&session_id={{CHECKOUT_SESSION_ID}}")], key)
                    state[slug] = {"product": prod["id"], "price": price["id"],
                                   "link": link["url"], "link_id": link.get("id", ""), "cents": cents, "currency": cur}
                    created += 1
                    print(f"✓ Stripe angelegt: {slug} ({cur.upper()}) → {link['url']}")
                elif int(state[slug].get("cents", cents)) != cents:
                    # Preis geändert → neuer Preis + neuer Link auf dasselbe Produkt, alter Link wird abgeschaltet.
                    # (Sonst zeigt die Seite den neuen Preis, die Kasse verlangt aber weiter den alten.)
                    alt = state[slug]
                    price = stripe("/prices", [("product", alt["product"]), ("unit_amount", str(cents)),
                                               ("currency", cur)], key)
                    link = stripe("/payment_links", [
                        ("line_items[0][price]", price["id"]), ("line_items[0][quantity]", "1"),
                        ("metadata[slug]", slug),
                        ("after_completion[type]", "redirect"),
                        ("after_completion[redirect][url]",
                         f"{SITE}{args.danke}?slug={slug}&session_id={{CHECKOUT_SESSION_ID}}")], key)
                    alte_id = alt.get("link_id") or link_id_finden(alt.get("link", ""), key)
                    if alte_id:
                        stripe(f"/payment_links/{alte_id}", [("active", "false")], key)
                    if alt.get("price"):
                        stripe(f"/prices/{alt['price']}", [("active", "false")], key)
                    state[slug] = {"product": alt["product"], "price": price["id"], "link": link["url"],
                                   "link_id": link.get("id", ""), "cents": cents, "currency": cur}
                    print(f"✓ Preis geändert: {slug} {alt.get('cents')} → {cents} ({cur.upper()}), neuer Link {link['url']}"
                          + ("" if alte_id else " — ⚠ alten Link nicht gefunden, bitte im Stripe-Dashboard deaktivieren"))
                else:
                    print(f"• schon da: {slug}")
            except urllib.error.HTTPError as e:
                # NICHT mehr 'continue' → Produkt bleibt als 'bald verfügbar' gelistet (nicht entfernt).
                print(f"::warning::Stripe {slug} HTTP {e.code}: {e.read().decode('utf-8','ignore')[:160]} "
                      "(bleibt als 'bald verfügbar' gelistet)")
            except Exception as e:  # noqa: BLE001
                print(f"::warning::Stripe {slug}: {e} (bleibt als 'bald verfügbar' gelistet)")
        sym = SYM.get(cur, cur.upper() + " ")
        # Auch ohne Schlüssel oder nach API-Fehlern darf kein alter Checkout zu
        # einem anderen oder unbekannten Preis als Kaufziel erscheinen.
        status = state.get(slug, {})
        buy = kaufziel(status, cents, cur) if available else ""
        if available and status and not buy:
            print(f"::warning::Kaufziel für {slug} zurückgehalten: "
                  "Betrag, Währung oder Link nicht passend belegt; Status bleibt erhalten.")
        betrag = str(cents // 100) if cents % 100 == 0 else f"{cents // 100}.{cents % 100:02d}"
        entry = {"slug": slug, "title": title, "desc": kit.get("desc", ""),
                 "price": f"{sym}{betrag}", "buy": buy}
        if kit.get("bundle"):
            entry["bundle"] = True
        products.append(entry)

    # Bundle-Angebote zuerst anzeigen (Spar-Angebot oben).
    products.sort(key=lambda p: 0 if p.get("bundle") else 1)

    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    out_path.write_text(json.dumps(products, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    buyable = sum(1 for p in products if p["buy"])
    print(f"✓ {len(products)} Produkt(e) im Shop ({buyable} kaufbar, {len(products)-buyable} 'bald verfügbar')"
          f"{f', {created} neu angelegt' if created else ''} → {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
