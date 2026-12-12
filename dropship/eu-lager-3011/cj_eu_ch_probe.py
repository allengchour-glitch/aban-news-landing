"""Einzelprüfung CJ-Lager in der EU für LuxeStyle. Niemals bestellen oder freischalten."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_CEILING
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'automation'))
import cj_sku
import cj_takt

EU = frozenset("AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split())
QUERY = """query EUProbe($id:ID!) {
  shop { id primaryDomain { host } currencyCode }
  productVariant(id:$id) {
    id title sku price availableForSale inventoryPolicy inventoryItem { tracked }
    product { id title handle status onlineStoreUrl tags variants(first:2){nodes{id}} }
  }
}"""
BLOCK = re.compile(r"nicht-(?:[a-z]+-)?bewerben|google-policy-flag|nicht-live|18plus|adult|"
                   r"compliance-pruefen|verdeckte-ueberwachung|medizinprodukt|social-pause|"
                   r"rueckhol|-raus-|geprueft-gesperrt|marge-verlust|verlust-auto|us-netzteil|nicht-versendbar", re.I)
DETAIL = "/api2.0/v1/product/query"
RATE = "/api2.0/v1/logistic/freightCalculate"


class Unklar(Exception):
    pass


def geld(wert):
    try:
        n = Decimal(str(wert))
        if n.is_finite() and n > 0:
            return n
    except InvalidOperation:
        pass
    raise Unklar("Fehlender oder ungültiger Preis bzw. Kurs")


def artikel(d, gid):
    s = d["shop"]
    if (s["id"], s["primaryDomain"]["host"], s["currencyCode"]) != (
            "gid://shopify/Shop/94368563585", "luxestyle.ch", "CHF"):
        raise Unklar("Shop oder Währung abweichend")
    v = d.get("productVariant")
    if not v or v["id"] != gid or v.get("availableForSale") is not True:
        raise Unklar("Variante fehlt oder derzeit nicht kaufbar")
    p = v["product"]
    tags = [t.lower().strip() for t in p["tags"]]
    if (p["status"] != "ACTIVE" or "cj-real" not in tags
            or any(BLOCK.search(t) for t in tags)
            or p.get("onlineStoreUrl") != "https://luxestyle.ch/products/" + p["handle"]):
        raise Unklar("Produktstatus, Adresse oder Tags blockieren den Kandidaten")
    sku = v["sku"]
    form = cj_sku.form(sku)
    if not form or cj_sku.familie(sku) != "cj":
        raise Unklar("Keine nachgewiesene CJ-SKU")
    pid = form.startswith("pid-")
    if pid and [x["id"] for x in p["variants"]["nodes"]] != [gid]:
        raise Unklar("Produkt-ID ohne eindeutige Shopify-Variante")
    return v, pid, geld(v["price"])


def variante(d, sku, pid):
    key = cj_sku.kern(sku).upper()
    vs = d.get("variants") or []
    if pid:
        if str(d.get("pid", "")).upper() != key or len(vs) != 1:
            raise Unklar("CJ-Produkt-ID nicht eindeutig")
        v, = vs
    else:
        exact = [v for v in vs if (v.get("variantSku") or "").upper() == key]
        if len(exact) != 1:
            raise Unklar("Kein eindeutiger SKU-Treffer")
        v, = exact
    if not re.fullmatch(r"(?:\d{10,20}|[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})",
                        str(v.get("vid") or ""), re.I):
        raise Unklar("Varianten-ID fehlt")
    for src in (d, v):
        if any(src.get(k, "USD") != "USD" for k in ("currencyCode", "currency", "priceCurrency")):
            raise Unklar("Einkaufswährung abweichend")
    return v


def bestand(v, land):
    # Fabrikbestand allein belegt keine in der EU eingelagerte Ware.
    inv = v.get("inventories")
    if not isinstance(inv, list) or not inv:
        raise Unklar("Lagerdaten fehlen")
    rows = [r for r in inv if r.get("countryCode") == land]
    if len(rows) != 1:
        raise Unklar("Kein eindeutiger Lagereintrag für " + land)
    row, = rows
    n, total = row.get("cjInventory"), row.get("totalInventory")
    if type(n) is not int or type(total) is not int or not 0 <= n <= total:
        raise Unklar("Eigener CJ-Lagerbestand fehlt oder ist widersprüchlich")
    if n > 0 and (type(row.get("verifiedWarehouse")) is not int or row["verifiedWarehouse"] != 1):
        raise Unklar("CJ-Bestand nicht verifiziert")
    return n


def hinweise(v, land):
    result = []
    for code in sorted(EU - {land}):
        try:
            if bestand(v, code) > 0:
                result.append(code)
        except Unklar:
            pass
    return result


def pruefe(d, gid, land, kurs, cj):
    if land not in EU:
        raise Unklar("Kein EU-Land")
    shop, pid, vk = artikel(d, gid)
    kurs = geld(kurs)
    sku = shop["sku"]
    pfad = DETAIL + "?" + urllib.parse.urlencode({
        "pid" if pid else "variantSku": cj_sku.kern(sku), "features": "enable_inventory"},
        quote_via=urllib.parse.quote, safe="")
    v = variante(cj(pfad, None), sku, pid)
    n = bestand(v, land)
    result = dict(shopify=gid, sku=sku, vid=v["vid"], land=land, ziel="CH",
                  cj_bestand=n, vk_chf=str(vk), freigabe=False,
                  weitere_eu_hinweise=hinweise(v, land))
    if not n:
        return dict(result, status="kein eigener CJ-Bestand im geprüften Land")
    ek = geld(v.get("variantSellPrice"))
    body = {"startCountryCode": land, "endCountryCode": "CH",
            "products": [{"quantity": 1, "vid": v["vid"]}]}
    lines = cj(RATE, body)
    if not isinstance(lines, list) or not lines:
        raise Unklar("Keine belastbare Frachtauskunft")
    quotes = []
    for x in lines:
        if not isinstance(x, dict) or not isinstance(x.get("logisticName"), str) or not x["logisticName"].strip():
            continue
        if (any(x.get(k, land) != land for k in ("startCountryCode", "fromCountryCode"))
                or any(x.get(k, "CH") != "CH" for k in ("endCountryCode", "shippingCountryCode"))):
            continue
        if x.get("currencyCode", "USD") != "USD" or x.get("currency", "USD") != "USD":
            continue
        try:
            quotes.append((geld(x.get("logisticPrice")), x["logisticName"]))
        except Unklar:
            continue
    if not quotes:
        raise Unklar("Frachtpreis oder Route unklar")
    preis, linie = min(quotes)
    kosten = ((preis + ek) * kurs).quantize(Decimal(".01"), rounding=ROUND_CEILING)
    return dict(result, linie=linie, fracht_usd=str(preis), ek_usd=str(ek), usd_chf=str(kurs),
                rest_vor_gebuehren_chf=str(vk - kosten),
                status="Verlust oder kein Puffer" if vk <= kosten else
                "Nur Prüfkandidat. Gebühren, Zoll, Laufzeit und reale Auftragsroute offen")


class KeineUmleitung(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def client(token):
    def lesen(path, body):
        if not ((path.startswith(DETAIL + "?") and body is None) or
                (path == RATE and body is not None)):
            raise Unklar("Endpunkt gesperrt")
        req = urllib.request.Request("https://developers.cjdropshipping.com" + path,
            data=None if body is None else json.dumps(body).encode(),
            headers={"CJ-Access-Token": token, "Content-Type": "application/json"})
        cj_takt.takt()
        try:
            with urllib.request.build_opener(KeineUmleitung()).open(req, timeout=25) as resp:
                d = json.load(resp)
        except urllib.error.HTTPError as e:
            raise Unklar("CJ HTTP " + str(e.code)) from None
        finally:
            cj_takt.frei()
        if str(d.get("code")) != "200" or d.get("result") is False or d.get("success") is False or d.get("data") is None:
            raise Unklar("CJ-Antwort unbestätigt, Code " + str(d.get("code"))[:16])
        return d["data"]
    return lesen


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("variant_id")
    ap.add_argument("--land", required=True, choices=sorted(EU))
    ap.add_argument("--usd-chf", required=True, help="Aktuell verifizierter Kurs")
    opt = ap.parse_args()
    try:
        if not re.fullmatch(r"[0-9]{10,20}", opt.variant_id):
            raise Unklar("Varianten-ID ungültig")
        gid = "gid://shopify/ProductVariant/" + opt.variant_id
        tok = os.getenv("CJ_ACCESS_TOKEN", "").strip()
        src = Path("/tmp/cj_token.json")
        if not tok and src.is_file():
            tok = (json.loads(src.read_text()).get("accessToken") or "").strip()
        if not tok:
            raise Unklar("CJ-Lesezugang fehlt")
        from kaufwille_zeile import gql
        result = pruefe(gql(QUERY, {"id": gid}), gid, opt.land, opt.usd_chf, client(tok))
    except Exception as exc:
        result = {"status": "unbekannt", "freigabe": False,
                  "grund": str(exc) if isinstance(exc, Unklar) else type(exc).__name__}
    result["zeit_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    print(json.dumps(result, ensure_ascii=False))
    return 2 if result["status"] == "unbekannt" else 0


if __name__ == "__main__":
    sys.exit(main())
