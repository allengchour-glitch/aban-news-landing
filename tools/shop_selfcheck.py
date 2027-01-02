#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""aban news — Shop-Selbsttest (prüft die interne Konsistenz der Verkaufskette).

Verifiziert standardmäßig OHNE Netz/Live-Kauf, dass alles zusammenpasst:
  Katalog ↔ Shop-Export ↔ gespeicherter Stripe-Status ↔ geschützte Kit-ZIPs.
  Im Deploy zusätzlich die fertigen Kaufkarten und Ersatzkataloge beider Sprachen.

Mit gesetztem DOWNLOAD_SALT prüft es zusätzlich, dass jeder Kit-ZIP exakt den vom
Gate (functions/api/kit-download.js) erwarteten Namen `sha256(slug:salt)[:24].zip` trägt.

    python3 tools/shop_selfcheck.py
    python3 tools/shop_selfcheck.py --stripe-link ki-sichtbarkeit-audit  # zusätzlich nur Stripe-GET
    python3 tools/shop_selfcheck.py --stripe-kaufziele  # beide Shopsprachen bei Stripe lesen
    DOWNLOAD_SALT=… python3 tools/shop_selfcheck.py   # zusätzlich Hash-Namen prüfen
    python3 tools/shop_selfcheck.py --vorschau  # Kaufkarten in _site auch ohne Salt
    DOWNLOAD_SALT=… python3 tools/shop_selfcheck.py --deploy  # zusätzlich Pakete in _site prüfen

Exit 0 = ok, Exit 1 = Abweichung, Exit 2 = Stripe-Abgleich nicht möglich.
"""
from __future__ import annotations

import argparse
import filecmp
import hashlib
import http.client
import json
import os
import sys
import re
import urllib.error
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ok, warn, fail = [], [], []


def dl_hash(slug: str, salt: str) -> str:
    return hashlib.sha256(f"{slug}:{salt}".encode("utf-8")).hexdigest()[:24]


def shoppreis(text):
    """Einheitliche Preisangabe für Katalog, Kaufziel und Ratgeber, ohne Rundung."""
    if not isinstance(text, str):
        return None
    match = re.fullmatch(r'\s*(CHF|EUR|USD|€|\$)\s*([0-9]+)(?:\.([0-9]{1,2}))?\s*', text)
    if not match:
        return None
    waehrung = {'€': 'eur', '$': 'usd'}.get(match[1], match[1].lower())
    try:
        cents = int(match[2] + (match[3] or '').ljust(2, '0'))
    except ValueError:
        return None
    return cents, waehrung


def preisfehler(catalog, produkte, *, site=None, englisch=False):
    """Gespeicherten Shop-Export mit dem Katalog vergleichen, ohne Kontozugriff."""
    katalog = {k['slug']: k for k in catalog}
    anzahl = Counter(k['slug'] for k in catalog)
    fehler = []
    for p in produkte:
        slug = p.get('slug')
        if slug not in katalog:
            fehler.append(f"Produkt {slug}: keine Katalogzuordnung")
            continue
        if not p.get('buy'):
            continue  # Kein kaufbares Angebot; bisherige Hinweisregel bleibt.
        k = katalog[slug]
        if anzahl[slug] != 1 or k.get('available', True) is not True or p.get('available', True) is not True:
            fehler.append(f"Produkt {slug}: Kaufziel ohne eindeutige freigegebene Quelle")
            continue
        if slug == 'notfall-ordner':
            from automation.stripe_sync import notfall_angebot_passt
            if (englisch or p.get('bundle') or p.get('title') != k.get('title') or p.get('price') != '€19'
                    or not notfall_angebot_passt(k, (site or REPO) / 'notfall-ordner.html')):
                fehler.append("Notfall-Ordner: Kaufziel passt nicht zur deutschen Einzelausgabe")
                continue
        if type(k.get('price_cents')) is not int or not isinstance(k.get('currency'), str):
            fehler.append(f"Produkt {slug}: Preiszuordnung nicht prüfbar")
        elif shoppreis(p.get('price')) != (k['price_cents'], k['currency'].lower()):
            fehler.append(f"Produkt {slug}: Preis oder Währung weicht vom Katalog ab")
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
        elif (type(eintrag.get('cents')) is not int
              or shoppreis(p.get('price')) != (eintrag['cents'], eintrag.get('currency'))):
            fehler.append(f"Produkt {slug}: Betrag oder Währung im gespeicherten Stripe-Status nicht bestätigt")
    return fehler


def anzeigenfehler(site, produkte, suffix):
    """Nach dem Bau dieselben Vorlagen wie beim Export prüfen, ohne etwas zu schreiben."""
    if __package__:
        from .shop_jsonld import einbetten, ersatzkatalog
    else:
        from shop_jsonld import einbetten, ersatzkatalog
    seite = 'en/shop.html' if suffix else 'shop.html'
    skript = f'js/shop-config{suffix}.js'
    variable = 'ABAN_SHOP_EN' if suffix else 'ABAN_SHOP'
    fehler = []
    try:
        html = (site / seite).read_text(encoding='utf-8')
        if einbetten(html, produkte, variable) != html:
            fehler.append(f"Kaufkarten in {seite} stimmen nicht mit dem Shop-Export überein")
    except (OSError, ValueError):
        fehler.append(f"Kaufkarten in {seite} nicht prüfbar")
    try:
        erwartet = ersatzkatalog(produkte, f'data/shop-products{suffix}.json', variable)
        if (site / skript).read_text(encoding='utf-8') != erwartet:
            fehler.append(f"Ersatzkatalog in {skript} stimmt nicht mit dem Shop-Export überein")
    except (OSError, ValueError):
        fehler.append(f"Ersatzkatalog in {skript} nicht prüfbar")
    return fehler


def paketkennungen(katalog, produkte):
    # Dieselbe Auswahl wie beim Paketbau. Ein aktives Kaufziel braucht auch
    # dann ein Paket, wenn die Freigabe im Katalog versehentlich fehlt.
    return ({k['slug'] for k in katalog if k.get('available', True) is True}
            | {p['slug'] for p in produkte if p.get('buy')})


def stripe_liste(ziele, key):
    """Nur die gesuchten Zahlungslinks behalten. Auch nach Treffern auf Duplikate prüfen."""
    from automation import stripe_sync as sync

    pfad = '/payment_links?limit=100&expand[]=data.line_items'
    nach = ''
    gesehen = set()
    treffer = {ziel: [] for ziel in ziele}
    for _ in range(20):
        seite = sync.stripe_get(pfad + nach, key)
        if (not isinstance(seite, dict) or seite.get('object') != 'list'
                or type(seite.get('has_more')) is not bool or not isinstance(seite.get('data'), list)
                or len(seite['data']) > 100 or ((nach or seite['has_more']) and not seite['data'])):
            raise ValueError('Unvollständige Antwort')
        for link in seite['data']:
            if (not isinstance(link, dict) or link.get('object') != 'payment_link'
                    or not isinstance(link.get('url'), str) or not link['url'].strip()
                    or not isinstance(link.get('id'), str)
                    or not re.fullmatch(r'plink_[A-Za-z0-9]+', link['id']) or link['id'] in gesehen):
                raise ValueError('Unklare oder wiederholte Stripe-Antwort')
            gesehen.add(link['id'])
            if link['url'] in treffer:
                if not isinstance(link.get('line_items'), dict):
                    raise ValueError('Kaufpositionen nicht mitgeliefert')
                treffer[link['url']].append(link)
        if not seite['has_more']:
            return treffer
        nach = '&starting_after=' + seite['data'][-1]['id']
    raise ValueError('Seitengrenze erreicht')


def stripe_pruefen(deutsch, englisch, slug=None):
    """Einen Link oder alle angebotenen Kaufziele prüfen. Keine Kunden, Sitzungen oder Schreibaufrufe."""
    from automation import stripe_sync as sync

    produkte = [(suffix, p) for suffix, liste in (('', deutsch), ('-en', englisch))
                for p in liste if (p.get('buy') if slug is None else p['slug'] == slug)]
    if slug is not None and (len(produkte) != 1 or not produkte[0][1].get('buy')):
        fail.append("Kein eindeutiger angebotener Checkout für diese Kennung")
        return 1
    sprachen = {suffix for suffix, _ in produkte}
    if slug is None and (len(sprachen) != 2 or len({p['slug'] for _, p in produkte}) != len(produkte)):
        fail.append("Kaufziele einer Sprache fehlen oder Produktkennungen sind mehrdeutig")
        return 1
    status = {s: json.loads((REPO / f'data/stripe-state{s}.json').read_text(encoding='utf-8')) for s in sprachen}
    key = os.environ.get("STRIPE_API_KEY", "").strip()
    if not key:
        fail.append("Stripe nicht geprüft. STRIPE_API_KEY fehlt")
        return 2
    if sync.API != 'https://api.stripe.com/v1' or sync.SITE != 'https://abannews.com':
        fail.append("Stripe nicht geprüft. Abweichendes Produktionsziel")
        return 2
    try:
        if slug is None:
            treffer = stripe_liste((p['buy'] for s, p in produkte), key)
        else:
            suffix, produkt = produkte[0]
            link_id = status[suffix][slug].get('link_id') or sync.link_id_finden(produkt['buy'], key)
            if not isinstance(link_id, str) or not re.fullmatch(r'plink_[A-Za-z0-9]+', link_id):
                fail.append("Stripe nicht geprüft. Link-ID nicht eindeutig ermittelt")
                return 2
            link = sync.stripe_get(f"/payment_links/{link_id}?expand[]=line_items", key)
            if not isinstance(link, dict) or link.get('id') != link_id or link.get('url') != produkt['buy']:
                fail.append("Stripe bestätigt das angebotene Kaufziel nicht")
                return 1
            treffer = {produkt['buy']: [link]}
    except urllib.error.HTTPError as exc:
        fail.append(f"Stripe nicht geprüft. HTTP {exc.code}")
        return 2
    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError, AttributeError):
        fail.append("Stripe nicht geprüft. Abruf oder Antwort unvollständig")
        return 2

    bestaetigt = {'': 0, '-en': 0}
    for suffix, produkt in produkte:
        name = produkt['slug']
        eintrag = status[suffix][name]
        links = treffer[produkt['buy']]
        if len(links) != 1 or (eintrag.get('link_id') and eintrag['link_id'] != links[0]['id']):
            fail.append(f"{name}: Stripe bestätigt das Kaufziel nicht eindeutig")
            continue
        danke = '/en/danke-kit.html' if suffix else '/danke-kit.html'
        try:
            sync.pruefe_kaufweg(links[0], name, danke, eintrag, bestand=True)
        except ValueError as exc:
            fail.append(f"{name}: Stripe-Abgleich fehlgeschlagen. {exc}")
            continue
        bestaetigt[suffix] += 1
    if fail:
        return 1
    if slug is None:
        ok.append(f"Stripe bestätigt alle angebotenen Kaufziele (DE {bestaetigt['']}, EN {bestaetigt['-en']}) "
                  "mit Paket, Einmalpreis und Rückkehrseite")
    else:
        ok.append(f"Stripe bestätigt aktives Kaufziel, Paket, Einmalpreis und Rückkehrseite für {slug}")
    return 0


def main(deploy=False, vorschau=False, stripe_link=None, stripe_kaufziele=False) -> int:
    ok.clear()
    warn.clear()
    fail.clear()
    ausgabe = deploy or vorschau
    site = REPO / '_site' if ausgabe else REPO
    # 1) Pflicht-Dateien der Verkaufskette
    pflicht = ["shop.html", "danke-kit.html", "functions/api/kit-download.js"]
    if ausgabe:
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
    fail.extend(preisfehler(catalog, live, site=site))
    belegte_ziele = set()
    fail.extend(kaufzielfehler(live, REPO / 'data/stripe-state.json', belegte_ziele))
    # Englischer Export hat einen eigenen Katalog und darf keine DE-Zuordnung erben.
    en_cat, en_shop = REPO / 'data/kit-catalog-en.json', site / 'data/shop-products-en.json'
    en_catalog, englisch = [], []
    if en_cat.exists() and en_shop.exists():
        en_catalog = json.loads(en_cat.read_text(encoding='utf-8'))
        englisch = json.loads(en_shop.read_text(encoding='utf-8'))
        fail.extend(preisfehler(en_catalog, englisch, site=site, englisch=True))
        fail.extend(kaufzielfehler(englisch, REPO / 'data/stripe-state-en.json', belegte_ziele))
    elif ausgabe:
        fail.append("Englischer Kit-Katalog oder Shop-Export fehlt")
    if ausgabe:
        if not live or not englisch:
            fail.append("Leerer Shop-Export in der Ausgabe")
        fail.extend(anzeigenfehler(site, live, ''))
        fail.extend(anzeigenfehler(site, englisch, '-en'))
    if not fail:
        ok.append(f"{len(belegte_ziele)} Kaufziele mit Betrag und Währung im gespeicherten Stripe-Status bestätigt")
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
        for slug in sorted(de | en):
            name = f"{dl_hash(slug, salt)}.zip"
            if name not in zips:
                fail.append(f"ZIP für '{slug}' fehlt")
            elif ausgabe:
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
    elif vorschau and (kits_dir.is_symlink() or kits_dir.is_file() or any(kits_dir.glob("*"))):
        fail.append("Vorschau ohne Schlüssel enthält ungeprüfte Paketdateien")
    else:
        warn.append("DOWNLOAD_SALT nicht gesetzt → Hash-Namen der ZIPs nicht geprüft "
                    "(lokal optional; im CI/Cloudflare ist das Secret entscheidend)")

    ergebnis = 1 if fail else 0
    if (stripe_link is not None or stripe_kaufziele) and not fail:
        ergebnis = stripe_pruefen(live, englisch, stripe_link)
    _report()
    return ergebnis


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
    modus = parser.add_mutually_exclusive_group()
    modus.add_argument("--deploy", action="store_true", help="Kaufkarten und Pakete in _site prüfen")
    modus.add_argument("--vorschau", action="store_true", help="Kaufkarten in _site auch ohne Salt prüfen")
    modus.add_argument("--stripe-link", metavar="SLUG", help="Einen angebotenen Link bei Stripe nur lesen")
    modus.add_argument("--stripe-kaufziele", action="store_true", help="Alle angebotenen Links bei Stripe nur lesen")
    args = parser.parse_args()
    sys.path.insert(0, str(REPO))
    sys.exit(main(**vars(args)))
