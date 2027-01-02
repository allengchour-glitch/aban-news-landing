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

Ohne STRIPE_API_KEY nur lokaler Export. Einzelprüfung ohne Änderung mit
python3 -B tools/shop_selfcheck.py --stripe-link ki-sichtbarkeit-audit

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
    req = urllib.request.Request(f"{API}{path}")
    req.add_unredirected_header("Authorization", f"Bearer {key}")
    with urllib.request.urlopen(req, timeout=30) as r:
        if r.geturl() != req.full_url:
            raise ValueError("Unerwartete Weiterleitung bei Stripe")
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
        weiter = seite["data"][-1]["id"]
        if not isinstance(weiter, str) or not re.fullmatch(r"plink_[A-Za-z0-9]+", weiter) or nach == weiter:
            raise ValueError("Ungültige Folgeseite bei Stripe")
        nach = weiter
    return ""


def pruefe_kaufweg(link, slug, danke, status, *, bestand=False):
    """Die vollständige Stripe-Antwort prüfen, bevor ein neuer Link den alten ersetzt."""
    if (not isinstance(link, dict) or link.get("object") != "payment_link"
            or not re.fullmatch(r"plink_[a-zA-Z0-9]+", str(link.get("id")))
            or not re.fullmatch(r"https://buy\.stripe\.com/[A-Za-z0-9]+", str(link.get("url")))):
        raise ValueError("Zahlungslink nicht eindeutig")
    if link.get("active") is not True or link.get("livemode") is not True:
        raise ValueError("Aktiver Live-Link nicht bestätigt")
    if not isinstance(link.get("metadata"), dict) or link["metadata"].get("slug") != slug:
        raise ValueError("Paketkennung fehlt oder weicht ab")
    abschluss = link.get("after_completion")
    if (not isinstance(abschluss, dict) or abschluss.get("type") != "redirect"
            or not isinstance(abschluss.get("redirect"), dict)):
        raise ValueError("Weiterleitung fehlt")
    ziel = abschluss["redirect"].get("url")
    session = "session_id={CHECKOUT_SESSION_ID}"
    # Ältere Rückkehrseiten dürfen die Paketkennung allein aus der Sitzung beziehen.
    erlaubt = {f"{SITE}{danke}?slug={slug}&{session}"}
    if bestand:
        erlaubt.update((f"{SITE}{danke}?{session}", f"{SITE}{danke}?{session}&slug={slug}"))
    if not isinstance(ziel, str) or ziel not in erlaubt:
        raise ValueError("Falsche Rückkehrseite oder Bestellkennung")
    positionen = link.get("line_items")
    if (not isinstance(positionen, dict) or positionen.get("has_more") is not False
            or not isinstance(positionen.get("data"), list) or len(positionen["data"]) != 1):
        raise ValueError("Keine eindeutige Kaufposition")
    artikel = positionen["data"][0]
    if (not isinstance(artikel, dict) or type(artikel.get("quantity")) is not int
            or artikel["quantity"] != 1 or not isinstance(artikel.get("price"), dict)):
        raise ValueError("Menge oder Preis fehlt")
    if (artikel.get("currency", status["currency"]) != status["currency"]
            or "amount_subtotal" in artikel and (type(artikel["amount_subtotal"]) is not int
                                                 or artikel["amount_subtotal"] != status["cents"])):
        raise ValueError("Zwischensumme oder Währung der Kaufposition weicht ab")
    preis = artikel["price"]
    if (preis.get("type") != "one_time" or preis.get("active") is not True
            or not status.get("product") or preis.get("product") != status["product"]
            or not status.get("price") or preis.get("id") != status["price"]
            or type(preis.get("unit_amount")) is not int or preis["unit_amount"] != status["cents"]
            or preis.get("currency") != status["currency"]):
        raise ValueError("Produkt oder Einmalpreis weicht ab")


def neuer_link(slug, danke, produkt, preis, cents, waehrung, key):
    # Die Position wird in derselben Stripe-Antwort mitgeliefert.
    link = stripe("/payment_links", [
        ("line_items[0][price]", preis), ("line_items[0][quantity]", "1"),
        ("metadata[slug]", slug), ("after_completion[type]", "redirect"),
        ("after_completion[redirect][url]", f"{SITE}{danke}?slug={slug}&session_id={{CHECKOUT_SESSION_ID}}"),
        ("expand[]", "line_items")], key)
    status = {"product": produkt, "price": preis, "cents": cents, "currency": waehrung}
    pruefe_kaufweg(link, slug, danke, status)
    return dict(status, link=link["url"], link_id=link["id"])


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


def seitenangebot(pfad: Path, kennung: str) -> tuple[dict, str]:
    """Das eindeutig ausgezeichnete Produkt und den sichtbaren Preis zusammen lesen."""
    seite = pfad.read_text(encoding="utf-8")
    produkt, = re.findall(rf'<script\b[^>]*\sid="{re.escape(kennung)}"[^>]*>(.*?)</script>', seite, re.S)
    sichtbar, = re.findall(r'<div class="price">\s*([^<]+)<small>', seite)
    return json.loads(produkt), sichtbar.strip()


def notfall_angebot_passt(kit: dict, seite: Path) -> bool:
    """Dieselben Angebotsgrenzen wie beim deutschen Kaufknopf, ohne Beträge zu runden."""
    try:
        produkt, sichtbar = seitenangebot(seite, "ordner-produkt")
        angebot = produkt["offers"]
        return (kit.get("slug") == "notfall-ordner" and kit.get("standalone") is True and not kit.get("bundle")
                and isinstance(kit.get("title"), str) and bool(kit["title"].strip())
                and type(kit.get("price_cents")) is int and kit["price_cents"] == 1900
                and isinstance(kit.get("currency"), str) and kit["currency"].upper() == "EUR"
                and produkt["@type"] == "Product" and angebot["@type"] == "Offer"
                and angebot["priceCurrency"] == "EUR" and angebot["price"] == "19" and sichtbar == "19 €")
    except (OSError, ValueError, KeyError, TypeError):
        return False


def workbook_preis_passt(kit: dict) -> bool:
    """Die eigene Verkaufsseite des Workbooks und der Shop müssen dasselbe anbieten."""
    if type(kit.get("price_cents")) is not int or not isinstance(kit.get("currency"), str):
        return False
    try:
        produkt, sichtbar = seitenangebot(REPO / "ki-sichtbarkeit-audit.html", "workbook-produkt")
        angebot = produkt["offers"]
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
    danke = {"kit-catalog.json": "/danke-kit.html", "kit-catalog-en.json": "/en/danke-kit.html"}
    if key and catalog_path.name in danke and args.danke != danke[catalog_path.name]:
        print("Rückkehrseite passt nicht zur Katalogsprache. Kein Stripe-Aufruf.")
        return 1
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
    ordner = [k for k in catalog if k["slug"] == "notfall-ordner"]
    for kit in catalog:
        slug = kit["slug"]
        if slug == "notfall-ordner":
            if (len(ordner) != 1 or catalog_path.name == "kit-catalog-en.json"
                    or args.danke != "/danke-kit.html"
                    or not notfall_angebot_passt(kit, REPO / "notfall-ordner.html")):
                print("::warning::Notfall-Ordner ausgelassen. Deutsche Einzelzuordnung, "
                      "Verkaufsseite und Rückkehr prüfen. Kein Stripe-Aufruf für den Ordner.")
                continue
            # Ein Widerspruch ist keine Freigabe für eine Preisänderung oder Linkabschaltung.
            if slug in state and kit.get("available", True) is True:
                ziel = kaufziel(state[slug], kit["price_cents"], kit["currency"].lower())
                if (not re.fullmatch(r"https://buy\.stripe\.com/[A-Za-z0-9]+", ziel)
                        or any(s != slug and isinstance(v, dict) and v.get("link") == ziel
                               for s, v in state.items())):
                    print("::warning::Notfall-Ordner ausgelassen. Gespeichertes Kaufziel prüfen. "
                          "Status und Preis bleiben erhalten.")
                    continue
        title = kit["title"]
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
                    state[slug] = neuer_link(slug, args.danke, prod["id"], price["id"], cents, cur, key)
                    created += 1
                    print(f"✓ Stripe angelegt: {slug} ({cur.upper()})")
                elif int(state[slug].get("cents", cents)) != cents:
                    # Preis geändert → neuer Preis + neuer Link auf dasselbe Produkt, alter Link wird abgeschaltet.
                    # (Sonst zeigt die Seite den neuen Preis, die Kasse verlangt aber weiter den alten.)
                    alt = state[slug]
                    price = stripe("/prices", [("product", alt["product"]), ("unit_amount", str(cents)),
                                               ("currency", cur)], key)
                    neu = neuer_link(slug, args.danke, alt["product"], price["id"], cents, cur, key)
                    alte_id = alt.get("link_id") or link_id_finden(alt.get("link", ""), key)
                    if alte_id == neu["link_id"] or alt.get("link") == neu["link"] or alt.get("price") == neu["price"]:
                        raise ValueError("Neuer und alter Checkout nicht getrennt")
                    if alte_id:
                        stripe(f"/payment_links/{alte_id}", [("active", "false")], key)
                    if alt.get("price"):
                        stripe(f"/prices/{alt['price']}", [("active", "false")], key)
                    state[slug] = neu
                    print(f"✓ Preis geändert: {slug} {alt.get('cents')} → {cents} ({cur.upper()})"
                          + ("" if alte_id else " — ⚠ alten Link nicht gefunden, bitte im Stripe-Dashboard deaktivieren"))
                else:
                    print(f"• schon da: {slug}")
            except urllib.error.HTTPError as e:
                # NICHT mehr 'continue' → Produkt bleibt als 'bald verfügbar' gelistet (nicht entfernt).
                print(f"::warning::Stripe {slug} HTTP {e.code} (bleibt als 'bald verfügbar' gelistet)")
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
