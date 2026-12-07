#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ak_bern_cj_belege.py — Lieferantenbelege (CJ Dropshipping) für die Ausgleichskasse Bern (Brief vom 09.07.2026, Frist 31.01.2027).

WARUM ES DAS GIBT: Die Ausgleichskasse verlangt «verschiedene Lieferantenrechnungen». Die Schnittstelle von CJ (API v2.0) hat KEINEN Rechnungs-Endpunkt
(gemessen 07.12.2026 an der offiziellen Schnittstellenliste); die Rechnungsfunktion gibt es nur im Web-Konto (My CJ → Orders → «Invoice», Login nötig).
Dieses Werkzeug baut deshalb aus den Auftragsdaten (getOrderDetail, NUR LESEN) je Auftrag einen «Auftragsbeleg» (PDF, A4): ausdrücklich ein AUSZUG aus dem
CJ-Konto und kein Rechnungsdokument von CJ. Dazu druckt es Auszüge aus Zahlungs-E-Mails (Namen, Adressen und Karten-Endziffern geschwärzt) und schreibt eine Index.csv.

⛔ DATENSCHUTZ (eingebaut, im Selbsttest geprüft):
  * Ein Beleg wird AUS EINER WEISSEN LISTE gebaut (`beleg_bauen`): Name, Adresse, Telefon, Ort, Tracking-Nummer und Freitext der Empfängerin/des Empfängers
    werden nie gelesen, nie weitergereicht, nie gedruckt. Die Shopify-Bestellnummer wird nur per Muster «Shopify #NNNN» aus dem Bemerkungsfeld gezogen.
  * Die Rohantworten von CJ enthalten Personendaten: `--roh` gehört NICHT ins Repo und NICHT in das Paket; nach dem Bauen löschen.
  * Der Besteller (Shop) kommt per `--besteller` herein (öffentliche Impressum-Angaben); Name, private Adresse und AHV-Nummer des Inhabers kommen nie vor.
  * Zahlungs-Mails: `schwaerzen()` ersetzt Anrede-Namen, E-Mail-Adressen (ausser öffentlichen Firmenadressen) und Karten-Endziffern.

NICHTS wird geschätzt: Was die Quelle nicht liefert, bleibt leer («–»); stimmt eine Summe nicht, bricht das Werkzeug ab (`pruefen`).

AUFRUF
  python3 tools/ak_bern_cj_belege.py --abrufen "LX9001=SD…,9002=DP…" --roh ROHDIR            # holt getOrderDetail (zählt jeden HTTP-Aufruf, Obergrenze 20)
  python3 tools/ak_bern_cj_belege.py --bauen --roh ROHDIR --schluessel LX9001,9002 --ausgabe DIR --stand 07.12.2026 \
        --besteller "LuxeStyle CH · Strasse Nr. · PLZ Ort · info@…" [--liste liste.json] [--shopify shopify.json] [--mails mails.json] [--zusatz zusatz.json]
  python3 tools/ak_bern_cj_belege.py --selbsttest

ROHDIR enthält detail_<SCHLÜSSEL>.json (Antwort von shopping/order/getOrderDetail). --liste: Antwort von shopping/order/list (nur für die SKU je Position).
--shopify: {"#9001": {"lines": [{"title","variantTitle","sku","qty"}]}} (Artikelbezeichnungen aus der Shopify-Bestellung, ohne Kundendaten).
--mails: [{"datei","titel","absender","datum_utc","betreff","text","zuordnung":[…],"hinweise":[…],"index":{…}}]  --zusatz: weitere Index-Zeilen (Originale).
"""
import argparse
import csv
import datetime as dt
import html as _html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from decimal import Decimal, InvalidOperation

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
NODE = os.environ.get("NODE_PFAD", "/opt/node22/bin/node")
PLAYWRIGHT = os.environ.get("PLAYWRIGHT_PFAD", "/opt/node22/lib/node_modules/playwright/index.mjs")
CHROME_KANDIDATEN = [os.environ.get("CHROME_PFAD"), "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome",
                     "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"]
CJ_BASIS = "https://developers.cjdropshipping.com/api2.0/v1/"
MAX_AUFRUFE = 20                      # Auftrag des Betreibers: höchstens 20 CJ-Aufrufe je Lauf
UNBEZAHLT = {"CREATED", "IN_CART", "UNPAID"}
STATUS_TEXT = {"CLOSED": "geschlossen", "DELIVERED": "zugestellt", "SHIPPED": "versendet, unterwegs",
               "UNSHIPPED": "bezahlt, noch nicht versendet"}
ERLAUBTE_ADRESSEN = {"info@luxestyle.ch", "support@cjdropshipping.com", "noreply@cjdropshipping.com", "no-reply@checkout.com"}
INDEX_KOPF = ["Auftrag", "Datum", "Betrag USD", "Datei", "Art", "Shopify", "CJ-Auftragscode", "Vorgang", "Bemerkung"]


# ---------------------------------------------------------------------------------------------------------------- kleine Helfer
def dez(x):
    """→ Decimal oder None (nie raten)."""
    if x is None or x == "":
        return None
    try:
        return Decimal(str(x))
    except InvalidOperation:
        return None


def fmt(x):
    return "–" if x is None else format(x.quantize(Decimal("0.01")), "f")


def esc(x):
    return _html.escape("" if x is None else str(x), quote=True)


def zeit(s):
    """«2026-11-04 16:11:47» → «04.11.2026 16:11:47 UTC» (CJ liefert UTC). Kaputtes Datum → ValueError, nie Müll."""
    if not s:
        return "–"
    return dt.datetime.strptime(str(s)[:19], "%Y-%m-%d %H:%M:%S").strftime("%d.%m.%Y %H:%M:%S") + " UTC"


def datum_iso(s):
    return dt.datetime.strptime(str(s)[:10], "%Y-%m-%d").strftime("%Y-%m-%d")


def shop_nr(d):
    """Shopify-Nummer NUR per Muster aus dem Bemerkungsfeld («Shopify #9001») oder aus einer Auftragsnummer «#9002»; der übrige Freitext wird verworfen."""
    m = re.search(r"Shopify\s*#\s*(\d{3,6})\b", str(d.get("remark") or ""))
    if m:
        return "#" + m.group(1)
    m = re.fullmatch(r"#(\d{3,6})", str(d.get("orderNum") or "").strip())
    return "#" + m.group(1) if m else None


def norm_sku(s):
    """Shop-SKU «CJ-CJ…» und CJ-SKU «CJ…» vergleichbar machen."""
    s = (s or "").strip().upper()
    return s[3:] if s.startswith("CJ-CJ") else s


def dateiname(b):
    return "CJ-Auftragsbeleg_" + re.sub(r"[^A-Za-z0-9]+", "", b["auftrag"]) + ".pdf"


# ---------------------------------------------------------------------------------------------------------------- Beleg aus Auftragsdaten
def beleg_bauen(antwort, liste_zeile=None, shopify_zeilen=None):
    """CJ-Antwort (getOrderDetail) → Beleg-Dict AUS EINER WEISSEN LISTE. Unbekannte Felder (auch Personendaten) kommen nie hinein."""
    d = antwort.get("data") if isinstance(antwort, dict) and isinstance(antwort.get("data"), dict) else antwort
    if not isinstance(d, dict) or not d.get("orderNum"):
        raise ValueError("keine Auftragsdaten in der Antwort")
    pl = d.get("productList") or []
    skus = [None] * len(pl)
    if liste_zeile and len(liste_zeile.get("products") or []) == len(pl):
        kand = [(p or {}).get("sku") for p in liste_zeile["products"]]
        preise_ok = all(dez((p or {}).get("originalPrice")) == dez(pl[i].get("sellPrice")) for i, p in enumerate(liste_zeile["products"]))
        if preise_ok:
            skus = kand
    pos = []
    for i, p in enumerate(pl):
        pos.append({"vid": str(p.get("vid") or ""), "menge": int(p.get("quantity") or 0), "preis": dez(p.get("sellPrice")),
                    "sku": skus[i], "bezeichnung": None, "variante": None, "zuordnung": None})
    b = {
        "auftrag": str(d["orderNum"]).strip(), "shop_nr": shop_nr(d), "order_id": str(d.get("orderId") or ""),
        "cj_order_id": str(d.get("cjOrderId") or ""), "cj_code": str(d.get("cjOrderCode") or ""),
        "status": str(d.get("orderStatus") or ""), "angelegt": d.get("createDate"), "bezahlt": d.get("paymentDate"),
        "warenausgang": d.get("outWarehouseTime"), "waehrung": str(d.get("currency") or ""),
        "total": dez(d.get("orderAmount")), "ware": dez(d.get("productAmount")), "versand": dez(d.get("postageAmount")),
        "ioss_steuer": dez(d.get("iossTaxes")), "ioss_gebuehr": dez(d.get("iossTaxHandlingFee")),
        "zoll": dez(d.get("tariff")), "abfertigung": dez(d.get("logisticsClearanceOperationFee")),
        "land": str(d.get("shippingCountryCode") or ""), "von": str(d.get("fromCountryCode") or ""),
        "versandart": str(d.get("logisticName") or ""), "lager": str(d.get("storageName") or ""),
        "komplett": d.get("isComplete"), "positionen": pos,
    }
    zuordnen(b["positionen"], shopify_zeilen)
    return b


def zuordnen(positionen, shopify_zeilen):
    """Artikelbezeichnung aus der Shopify-Bestellung: 1) gleiche SKU + gleiche Menge, 2) einzige Position gegen einzige Zeile, 3) Ausschluss. Sonst leer."""
    rest = [dict(z) for z in (shopify_zeilen or [])]
    for p in positionen:
        if not p["sku"]:
            continue
        kand = [z for z in rest if norm_sku(z.get("sku")) == norm_sku(p["sku"]) and int(z.get("qty") or 0) == p["menge"]]
        if len(kand) == 1:
            p["bezeichnung"], p["variante"], p["zuordnung"] = kand[0].get("title"), kand[0].get("variantTitle"), "SKU"
            rest.remove(kand[0])
    offen = [p for p in positionen if p["bezeichnung"] is None]
    if len(offen) == 1 and len(rest) == 1 and int(rest[0].get("qty") or 0) == offen[0]["menge"]:
        p = offen[0]
        p["bezeichnung"], p["variante"] = rest[0].get("title"), rest[0].get("variantTitle")
        p["zuordnung"] = "einzige Position" if len(positionen) == 1 else "Ausschluss"


def pruefen(b):
    """→ Liste von Fehlern. Leer = der Beleg ist in sich stimmig. Eine Summe, die nicht aufgeht, wird NIE schöngerechnet."""
    f = []
    if b["waehrung"] != "USD":
        f.append(f"Währung {b['waehrung']!r} statt USD")
    if not b["bezahlt"]:
        f.append("kein Zahlungsdatum (Auftrag nicht bezahlt)")
    if b["status"] in UNBEZAHLT:
        f.append(f"Status {b['status']} = unbezahlt")
    if not b["positionen"]:
        f.append("keine Positionen")
    if None in (b["total"], b["ware"], b["versand"]):
        f.append("Betragsfelder fehlen")
        return f
    summe = sum((p["preis"] or Decimal(0)) * p["menge"] for p in b["positionen"])
    if any(p["preis"] is None for p in b["positionen"]):
        f.append("Positionspreis fehlt")
    if summe != b["ware"]:
        f.append(f"Positionen ergeben {summe}, CJ nennt Warenwert {b['ware']}")
    weitere = sum((x or Decimal(0)) for x in (b["ioss_steuer"], b["ioss_gebuehr"], b["zoll"], b["abfertigung"]))
    if b["ware"] + b["versand"] + weitere != b["total"]:
        f.append(f"Ware {b['ware']} + Versand {b['versand']} + Gebühren {weitere} ergeben nicht Total {b['total']}")
    return f


# ---------------------------------------------------------------------------------------------------------------- HTML
CSS = """
@page { size: A4; margin: 12mm 14mm 12mm 14mm; }
* { box-sizing: border-box; }
body { font-family: "Liberation Sans","DejaVu Sans",Arial,sans-serif; font-size: 9.6pt; color: #111; line-height: 1.32; margin: 0; }
h1 { font-size: 16pt; margin: 0 0 0.8mm; }
h2 { font-size: 10.5pt; margin: 4mm 0 1.2mm; border-bottom: 0.45mm solid #333; padding-bottom: 0.5mm; }
.sub { color: #444; margin: 0 0 3mm; font-size: 10pt; }
.hinweis { border: 0.3mm solid #777; background: #f2f2f2; padding: 2.2mm 3mm; margin: 0 0 2mm; font-size: 9pt; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
td, th { padding: 1.1mm 1.6mm; vertical-align: top; overflow-wrap: anywhere; }
tr { page-break-inside: avoid; }
thead { display: table-header-group; }
.kv td, .kv2 td { border-bottom: 0.25mm solid #d6d6d6; }
.kv td.l, .kv2 td:first-child { color: #444; font-size: 8.6pt; }
.kv2 td:first-child { width: 58mm; }
.pos th { text-align: left; background: #e8e8e8; border-bottom: 0.4mm solid #555; font-size: 8.4pt; }
.pos td { border-bottom: 0.25mm solid #d6d6d6; font-size: 9pt; }
.r { text-align: right; white-space: nowrap; }
.mono { font-family: "DejaVu Sans Mono","Liberation Mono",monospace; font-size: 7.2pt; word-break: break-all; color: #333; }
.sum { width: 92mm; margin-left: auto; margin-top: 1.5mm; }
.sum td { padding: 0.9mm 1.6mm; }
.sum td:first-child { width: 72mm; }
.sum tr.total td { font-weight: bold; border-top: 0.5mm solid #222; }
.fuss { font-size: 8.2pt; color: #333; margin: 2.5mm 0 0; padding-left: 5mm; }
.fuss li { margin-bottom: 0.6mm; }
.text { border: 0.3mm solid #aaa; padding: 3mm 4mm; white-space: pre-wrap; overflow-wrap: anywhere; font-size: 9.4pt; background: #fff; }
.klein { font-size: 8pt; color: #444; }
"""


def seite(titel, inhalt):
    return ('<!doctype html><html lang="de"><head><meta charset="utf-8"><title>' + esc(titel) + "</title><style>" + CSS +
            "</style></head><body>" + inhalt + "</body></html>")


def beleg_html(b, stand, besteller):
    def z1(l, v):
        return '<tr><td class="l">' + esc(l) + '</td><td colspan="3">' + esc(v) + "</td></tr>"

    def z2(l1, v1, l2, v2):
        return '<tr><td class="l">' + esc(l1) + "</td><td>" + esc(v1) + '</td><td class="l">' + esc(l2) + "</td><td>" + esc(v2) + "</td></tr>"
    status = b["status"] + (" (" + STATUS_TEXT[b["status"]] + ")" if b["status"] in STATUS_TEXT else "") + \
        (" · isComplete = " + str(b["komplett"]) if b["komplett"] is not None else "")
    kv = (z1("Besteller", besteller) + z1("Lieferant", "CJ Dropshipping (cjdropshipping.com)") +
          z2("Auftragsnummer (orderNum)", b["auftrag"], "Shopify-Bestellung", b["shop_nr"] or "–") +
          z2("CJ-Auftragscode (cjOrderCode)", b["cj_code"] or "–", "CJ-Auftrags-ID (cjOrderId)", b["cj_order_id"] or "–") +
          z2("Auftrags-ID Schnittstelle (orderId)", b["order_id"] or "–", "Lieferland (Code)", b["land"] or "–") +
          z2("Auftrag angelegt", zeit(b["angelegt"]), "Bezahlt (Zahlungsdatum laut CJ)", zeit(b["bezahlt"])) +
          z2("Warenausgang laut CJ", zeit(b["warenausgang"]), "Versandart", b["versandart"] or "–") +
          z2("Versand ab / Lager", (b["von"] or "–") + " / " + (b["lager"] or "–"), "Status laut CJ", status))
    zeilen = []
    for i, p in enumerate(b["positionen"], 1):
        name = esc(p["bezeichnung"]) if p["bezeichnung"] else '<span class="klein">Bezeichnung nicht ermittelt</span>'
        ids = ("<div>" + esc(p["sku"]) + "</div>" if p["sku"] else '<div class="klein">SKU nicht in den Auftragsdaten</div>') + \
              '<div class="mono">vid ' + esc(p["vid"]) + "</div>"
        zeilen.append("<tr><td>" + str(i) + "</td><td>" + name + "</td><td>" + esc(p["variante"] or "–") + "</td><td>" + ids +
                      '</td><td class="r">' + str(p["menge"]) + '</td><td class="r">' + fmt(p["preis"]) + '</td><td class="r">' +
                      fmt((p["preis"] or Decimal(0)) * p["menge"]) + "</td></tr>")
    weitere = sum((x or Decimal(0)) for x in (b["ioss_steuer"], b["ioss_gebuehr"], b["zoll"], b["abfertigung"]))
    summen = ('<table class="sum">'
              '<tr><td>Warenwert (productAmount)</td><td class="r">' + fmt(b["ware"]) + '</td></tr>'
              '<tr><td>Versandkosten (postageAmount)</td><td class="r">' + fmt(b["versand"]) + '</td></tr>'
              '<tr><td>Steuern/Gebühren laut CJ</td><td class="r">' + fmt(weitere) + '</td></tr>'
              '<tr class="total"><td>Auftragsbetrag (orderAmount), USD</td><td class="r">' + fmt(b["total"]) + "</td></tr></table>")
    arten = {}
    for p in b["positionen"]:
        k = p["zuordnung"] or "ohne Zuordnung"
        arten[k] = arten.get(k, 0) + 1
    zu = ", ".join(f"{n}× {a}" for a, n in sorted(arten.items()))
    fuss = [
        "Datum und Uhrzeit sind UTC, wie im CJ-System gespeichert. Alle Beträge sind in USD, der Währung der CJ-Aufträge.",
        "Die Auftragsdaten von CJ nennen je Position nur Variant-ID (vid), Preis und Menge. Artikelbezeichnung und Variante stammen aus der Shopify-Bestellung "
        + (b["shop_nr"] or "–") + " (Zuordnung: " + zu + ").",
        "Erstattungen und Reklamationen (Disputes) bei CJ sind in diesem Beleg nicht berücksichtigt.",
        "Dieser Beleg enthält keine Angaben zur Empfängerin oder zum Empfänger der Ware (Name, Adresse, Telefon, E-Mail).",
        "Quelle: CJ-Dropshipping-Schnittstelle, Abfrage shopping/order/getOrderDetail (nur Lesen); die Daten wurden nicht verändert.",
    ]
    inhalt = (
        "<h1>CJ Dropshipping – Auftragsbeleg</h1>"
        '<p class="sub">Auftrag ' + esc(b["auftrag"]) + (" · Shopify-Bestellung " + esc(b["shop_nr"]) if b["shop_nr"] else "") +
        " · Bezahlt am " + esc(zeit(b["bezahlt"])) + "</p>"
        '<div class="hinweis"><b>Auszug aus dem CJ-Dropshipping-Konto, erstellt am ' + esc(stand) + " aus den Auftragsdaten (API).</b> "
        "Dies ist kein von CJ ausgestelltes Rechnungsdokument, sondern eine Zusammenstellung der im CJ-Konto gespeicherten Auftragsdaten.</div>"
        "<h2>Auftragsdaten</h2>"
        '<table class="kv"><colgroup><col style="width:38mm"><col style="width:53mm"><col style="width:38mm"><col style="width:53mm"></colgroup>' + kv + "</table>"
        "<h2>Positionen</h2>"
        '<table class="pos"><colgroup><col style="width:10mm"><col style="width:51mm"><col style="width:29mm"><col style="width:43mm">'
        '<col style="width:12mm"><col style="width:17mm"><col style="width:20mm"></colgroup>'
        '<thead><tr><th>Pos.</th><th>Artikel (laut Shopify-Bestellung)</th><th>Variante (Shop)</th><th>CJ-SKU / Variant-ID</th>'
        '<th class="r">Menge</th><th class="r">Preis<br>USD</th><th class="r">Summe<br>USD</th></tr></thead><tbody>' + "".join(zeilen) + "</tbody></table>" + summen +
        '<ul class="fuss">' + "".join("<li>" + esc(f) + "</li>" for f in fuss) + "</ul>"
    )
    return seite("CJ-Auftragsbeleg " + b["auftrag"], inhalt)


def schwaerzen(text):
    """Anrede-Namen, E-Mail-Adressen (ausser öffentlichen Firmenadressen) und Karten-Endziffern ersetzen."""
    t = str(text or "")
    t = re.sub(r"(?i)\b(Dear|Hi|Hello|Hallo|Sehr geehrte[rs]?)\s+[^,\n<]{1,60},", lambda m: m.group(1) + " [Name geschwärzt],", t)
    t = re.sub(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}",
               lambda m: m.group(0) if m.group(0).lower() in ERLAUBTE_ADRESSEN else "[E-Mail geschwärzt]", t)
    t = re.sub(r"(?i)\b(mastercard|visa|american express|amex|maestro|karte|card)([\s·•*.\-–]*)\d{4}\b", r"\1\2[Endziffern geschwärzt]", t)
    t = re.sub(r"(·{2,}|•{2,}|\*{2,})\s*\d{4}\b", r"\1[Endziffern geschwärzt]", t)
    return t


def mail_html(m, stand):
    kv = [("Absender", schwaerzen(m.get("absender"))), ("Datum", zeit(m.get("datum_utc"))), ("Betreff", schwaerzen(m.get("betreff"))),
          ("Empfänger", "[geschwärzt]")]
    kvh = "".join("<tr><td>" + esc(k) + "</td><td>" + esc(v) + "</td></tr>" for k, v in kv)
    zu = "".join("<li>" + esc(schwaerzen(z)) + "</li>" for z in (m.get("zuordnung") or []))
    hi = "".join("<li>" + esc(schwaerzen(z)) + "</li>" for z in (m.get("hinweise") or []))
    inhalt = (
        "<h1>" + esc(m.get("titel") or "E-Mail-Auszug") + "</h1>"
        '<p class="sub">Auszug aus einer E-Mail im Posteingang (nur gelesen, nichts verändert)</p>'
        '<div class="hinweis"><b>Auszug, gedruckt am ' + esc(stand) + ".</b> Der Inhalt der E-Mail ist übernommen (Tabellenzeilen als «Bezeichnung: Wert» "
        "geschrieben, Symbole weggelassen, Links als Text ausgeschrieben). Name und E-Mail-Adresse der Empfängerin oder des Empfängers sowie Endziffern "
        "von Zahlungskarten sind geschwärzt. Werbe- und Fusszeilen wurden weggelassen.</div>"
        '<table class="kv2">' + kvh + "</table><h2>Text der E-Mail</h2>"
        '<div class="text">' + esc(schwaerzen(m.get("text"))) + "</div>" +
        ("<h2>Zuordnung zu den Auftragsdaten</h2><ul class='fuss'>" + zu + "</ul>" if zu else "") +
        ("<h2>Hinweise</h2><ul class='fuss'>" + hi + "</ul>" if hi else "")
    )
    return seite(m.get("titel") or "E-Mail-Auszug", inhalt)


# ---------------------------------------------------------------------------------------------------------------- Index
def index_csv(zeilen):
    """zeilen: Liste von Dicts mit den Schlüsseln aus INDEX_KOPF. Standard-CSV (Komma, UTF-8)."""
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(INDEX_KOPF)
    for z in zeilen:
        w.writerow([("" if z.get(k) is None else z.get(k)) for k in INDEX_KOPF])
    return out.getvalue()


def index_zeile_beleg(b, datei):
    return {"Auftrag": b["auftrag"], "Datum": datum_iso(b["bezahlt"]), "Betrag USD": fmt(b["total"]), "Datei": datei,
            "Art": "Auszug aus CJ-Auftragsdaten (kein CJ-Rechnungsdokument)", "Shopify": b["shop_nr"] or "", "CJ-Auftragscode": b["cj_code"],
            "Vorgang": "CJ " + b["auftrag"], "Bemerkung": f"Status {b['status']}; Warenwert {fmt(b['ware'])}, Versand {fmt(b['versand'])}; Datum = Zahlungsdatum (UTC)"}


# ---------------------------------------------------------------------------------------------------------------- PDF
DRUCK_JS = r"""
import fs from 'node:fs';
const [,, plw, chrome, jobsPfad] = process.argv;
const { chromium } = await import(plw);
const jobs = JSON.parse(fs.readFileSync(jobsPfad, 'utf8'));
const b = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox'] });
const ctx = await b.newContext();
await ctx.route('**/*', r => r.request().url().startsWith('file:') ? r.continue() : r.abort());   // kein Netz: die Belege sind in sich geschlossen
for (const j of jobs) {
  const p = await ctx.newPage();
  await p.goto('file://' + j.html, { waitUntil: 'load' });
  await p.pdf({ path: j.pdf, format: 'A4', printBackground: true, preferCSSPageSize: true });
  await p.close();
}
await b.close();
"""


def chrome_pfad():
    for p in CHROME_KANDIDATEN:
        if p and os.path.exists(p):
            return p
    return None


def pdf_moeglich():
    return os.path.exists(NODE) and os.path.exists(PLAYWRIGHT) and chrome_pfad() is not None


def pdfs_drucken(jobs):
    """jobs = [(html_pfad, pdf_pfad)] → druckt alle in EINEM Browserlauf. Wirft bei Fehler."""
    if not pdf_moeglich():
        raise RuntimeError("Node, Playwright oder Chromium fehlt — kein PDF-Druck möglich")
    with tempfile.TemporaryDirectory() as t:
        js, jp = os.path.join(t, "drucken.mjs"), os.path.join(t, "jobs.json")
        open(js, "w", encoding="utf-8").write(DRUCK_JS)
        json.dump([{"html": h, "pdf": p} for h, p in jobs], open(jp, "w"))
        r = subprocess.run([NODE, js, PLAYWRIGHT, chrome_pfad(), jp], capture_output=True, text=True, timeout=240, cwd=t)
        if r.returncode != 0:
            raise RuntimeError("PDF-Druck fehlgeschlagen: " + (r.stderr or r.stdout)[-400:])
    for _, p in jobs:
        if not os.path.exists(p) or os.path.getsize(p) < 1000:
            raise RuntimeError("PDF fehlt oder ist leer: " + p)


# ---------------------------------------------------------------------------------------------------------------- CJ-Abruf (nur Lesen)
def cj_get_echt(pfad, tok):
    """Ein einzelner GET gegen die CJ-API (gemeinsamer Takt cj_takt). Wirft bei Netzfehlern; HTTP-Fehler mit JSON-Körper werden zurückgegeben."""
    sys.path.insert(0, os.path.join(REPO, "automation"))
    from cj_takt import takt
    takt()
    req = urllib.request.Request(CJ_BASIS + pfad, headers={"CJ-Access-Token": tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"code": e.code, "result": False, "message": "HTTP-Fehler"}


def abrufen(ziele, roh_dir, get=None, tok=None, max_aufrufe=MAX_AUFRUFE):
    """ziele = [(schluessel, orderId)] → roh_dir/detail_<schluessel>.json. Zählt JEDEN Aufruf; ein weiterer als `max_aufrufe` wirft. → Anzahl Aufrufe."""
    os.makedirs(roh_dir, exist_ok=True)
    if get is None:
        sys.path.insert(0, os.path.join(REPO, "automation"))
        import cj_zahlung_offen as cz
        tok, get = cz.token(), cj_get_echt
    n = 0
    for key, oid in ziele:
        if n >= max_aufrufe:
            raise RuntimeError(f"Obergrenze von {max_aufrufe} CJ-Aufrufen erreicht — Rest nicht abgerufen")
        n += 1
        d = get("shopping/order/getOrderDetail?orderId=" + urllib.parse.quote(oid), tok)
        if not isinstance(d, dict) or d.get("result") is False or not (d.get("data") or {}).get("orderNum"):
            raise RuntimeError(f"{key}: CJ liefert keinen Auftrag (code {d.get('code') if isinstance(d, dict) else '?'}, {d.get('message') if isinstance(d, dict) else ''})")
        json.dump(d, open(os.path.join(roh_dir, f"detail_{re.sub(r'[^A-Za-z0-9]+', '', key)}.json"), "w"))
    return n


# ---------------------------------------------------------------------------------------------------------------- Bauen
def liste_laden(pfad):
    if not pfad:
        return []
    d = json.load(open(pfad, encoding="utf-8"))
    if isinstance(d, dict):
        d = ((d.get("data") or {}).get("list")) or []
    return d


def bauen(roh_dir, schluessel, ausgabe, stand, besteller, liste_pfad=None, shopify_pfad=None, mails_pfad=None, zusatz_pfad=None):
    liste = liste_laden(liste_pfad)
    shop = json.load(open(shopify_pfad, encoding="utf-8")) if shopify_pfad else {}
    os.makedirs(ausgabe, exist_ok=True)
    belege, index, jobs = [], [], []
    with tempfile.TemporaryDirectory() as t:
        for key in schluessel:
            antwort = json.load(open(os.path.join(roh_dir, f"detail_{re.sub(r'[^A-Za-z0-9]+', '', key)}.json"), encoding="utf-8"))
            d = antwort.get("data") or {}
            zeile = next((z for z in liste if str(z.get("orderId")) == str(d.get("orderId"))), None)
            nr = shop_nr(d)
            b = beleg_bauen(antwort, zeile, ((shop.get(nr) or {}).get("lines")) if nr else None)
            f = pruefen(b)
            if f:
                raise SystemExit(f"{key}: Beleg nicht stimmig — " + "; ".join(f))
            datei = dateiname(b)
            h = os.path.join(t, datei + ".html")
            open(h, "w", encoding="utf-8").write(beleg_html(b, stand, besteller))
            jobs.append((h, os.path.join(ausgabe, datei)))
            index.append(index_zeile_beleg(b, datei))
            belege.append(b)
        if mails_pfad:
            for m in json.load(open(mails_pfad, encoding="utf-8")):
                rel = m["datei"]
                h = os.path.join(t, os.path.basename(rel) + ".html")
                open(h, "w", encoding="utf-8").write(mail_html(m, stand))
                os.makedirs(os.path.dirname(os.path.join(ausgabe, rel)) or ausgabe, exist_ok=True)
                jobs.append((h, os.path.join(ausgabe, rel)))
                z = dict(m.get("index") or {})
                z["Datei"] = rel
                index.append(z)
        pdfs_drucken(jobs)
    if zusatz_pfad:
        index += json.load(open(zusatz_pfad, encoding="utf-8"))
    open(os.path.join(ausgabe, "Index.csv"), "w", encoding="utf-8", newline="").write(index_csv(index))
    return belege, index


# ---------------------------------------------------------------------------------------------------------------- Selbsttest
def _fake_detail(**ueber):
    """Erfundene Auftragsdaten MIT erfundenen Personendaten — die dürfen nirgends im Ergebnis auftauchen."""
    d = {"orderId": "9000000000000000001", "orderNum": "LX9001", "cjOrderId": "CJ9000000000000000001", "cjOrderCode": "SD9000000000000000001",
         "orderStatus": "CLOSED", "createDate": "2026-01-02 10:00:00", "paymentDate": "2026-01-02 10:05:00", "outWarehouseTime": "2026-01-04 08:00:00",
         "orderAmount": 20.0, "productAmount": 12.0, "postageAmount": 8.0, "currency": "USD", "shippingCountryCode": "CH", "fromCountryCode": "CN",
         "logisticName": "TestLine", "storageName": "Testlager", "isComplete": 1, "remark": "Shopify #9001 Erika Testfrau wünscht Geschenkpapier",
         "shippingCustomerName": "Erika Testfrau", "shippingAddress": "Teststrasse 99", "shippingPhone": "+41 79 000 00 00",
         "shippingCity": "Testingen", "shippingProvince": "TG", "trackNumber": "TRACK-GEHEIM-123", "trackingUrl": "https://example.invalid/t/GEHEIM",
         "geheimesFeld": "NIE-DRUCKEN",
         "productList": [{"vid": "VID-A", "quantity": 2, "sellPrice": 3.0}, {"vid": "VID-B", "quantity": 1, "sellPrice": 6.0}],
         "iossTaxes": 0.0, "iossTaxHandlingFee": 0.0, "tariff": None, "logisticsClearanceOperationFee": None}
    d.update(ueber)
    return {"code": 200, "result": True, "data": d}


PERSONEN = ["Erika Testfrau", "Teststrasse 99", "+41 79 000 00 00", "Testingen", "TRACK-GEHEIM-123", "GEHEIM", "NIE-DRUCKEN", "Geschenkpapier"]


def selbsttest():
    fehler = []

    def pruefe(name, ok, info=""):
        print(f"  {'OK  ' if ok else 'FEHL'} {name}{(' — ' + info) if (info and not ok) else ''}")
        if not ok:
            fehler.append(name)

    liste = {"orderId": "9000000000000000001", "products": [{"sku": "CJAAA111", "originalPrice": 3.0}, {"sku": "CJBBB222-Black-S", "originalPrice": 6.0}]}
    shop = [{"title": "Artikel Eins <b>&</b>", "variantTitle": "Rot / M", "sku": "CJAAA111", "qty": 2},
            {"title": "Artikel Zwei", "variantTitle": None, "sku": "CJ-CJBBB222-Black-S", "qty": 1}]
    b = beleg_bauen(_fake_detail(), liste, shop)
    pruefe("Beleg: Kopfdaten", b["auftrag"] == "LX9001" and b["shop_nr"] == "#9001" and b["cj_code"] == "SD9000000000000000001" and b["total"] == Decimal("20.0"))
    pruefe("Beleg: Zuordnung per SKU (auch «CJ-CJ…»-Präfix)", [p["zuordnung"] for p in b["positionen"]] == ["SKU", "SKU"] and b["positionen"][1]["bezeichnung"] == "Artikel Zwei")
    pruefe("Beleg: stimmig → keine Fehler", pruefen(b) == [], str(pruefen(b)))
    dump = json.dumps(b, default=str, ensure_ascii=False)
    pruefe("Datenschutz: weisse Liste (kein Personenfeld im Beleg)", not any(p in dump for p in PERSONEN), dump[:200])
    h = beleg_html(b, "07.12.2026", "Testbesteller")
    pruefe("Datenschutz: keine Personendaten im HTML", not any(p in h for p in PERSONEN))
    pruefe("HTML: Pflichttext + Beträge", "Auszug aus dem CJ-Dropshipping-Konto, erstellt am 07.12.2026 aus den Auftragsdaten (API)" in h and "20.00" in h and "12.00" in h and "8.00" in h)
    pruefe("HTML: maskiert <b>&</b>", "<b>&</b>" not in h and "&lt;b&gt;&amp;&lt;/b&gt;" in h)
    # Ohne Liste/Shopify: nichts erfinden
    b0 = beleg_bauen(_fake_detail(), None, None)
    pruefe("ohne Quelle: Bezeichnung bleibt leer", all(p["bezeichnung"] is None and p["sku"] is None for p in b0["positionen"]))
    pruefe("ohne Quelle: HTML sagt es offen", "Bezeichnung nicht ermittelt" in beleg_html(b0, "07.12.2026", "X"))
    # einzige Position
    e = beleg_bauen(_fake_detail(productList=[{"vid": "V1", "quantity": 1, "sellPrice": 12.0}], productAmount=12.0), None,
                    [{"title": "Nur Eins", "variantTitle": None, "sku": "ganz-anders", "qty": 1}])
    pruefe("einzige Position gegen einzige Zeile", e["positionen"][0]["zuordnung"] == "einzige Position" and e["positionen"][0]["bezeichnung"] == "Nur Eins")
    e2 = beleg_bauen(_fake_detail(productList=[{"vid": "V1", "quantity": 1, "sellPrice": 12.0}], productAmount=12.0), None,
                     [{"title": "Falsche Menge", "variantTitle": None, "sku": "x", "qty": 3}])
    pruefe("Menge passt nicht → keine Zuordnung", e2["positionen"][0]["bezeichnung"] is None)
    # Gegenproben der Prüfung
    pruefe("Prüfung: falscher Total wird erkannt", any("Total" in x for x in pruefen(beleg_bauen(_fake_detail(orderAmount=21.0), liste, shop))))
    pruefe("Prüfung: falscher Warenwert wird erkannt", any("Warenwert" in x for x in pruefen(beleg_bauen(_fake_detail(productAmount=13.0, orderAmount=21.0), liste, shop))))
    pruefe("Prüfung: unbezahlt wird erkannt", len(pruefen(beleg_bauen(_fake_detail(paymentDate=None, orderStatus="UNPAID"), liste, shop))) >= 2)
    pruefe("Prüfung: Fremdwährung wird erkannt", any("Währung" in x for x in pruefen(beleg_bauen(_fake_detail(currency="EUR"), liste, shop))))
    pruefe("Prüfung: Zoll zählt mit", pruefen(beleg_bauen(_fake_detail(tariff=2.0, orderAmount=22.0), liste, shop)) == [])
    pruefe("Liste mit anderem Preis → SKU wird nicht übernommen", beleg_bauen(_fake_detail(), {"products": [{"sku": "X", "originalPrice": 99}, {"sku": "Y", "originalPrice": 6.0}]}, shop)["positionen"][0]["sku"] is None)
    try:
        beleg_bauen({"code": 1600300, "data": None})
        pruefe("leere Antwort wird abgelehnt", False)
    except ValueError:
        pruefe("leere Antwort wird abgelehnt", True)
    try:
        zeit("kein-datum")
        pruefe("kaputtes Datum wird abgelehnt", False)
    except ValueError:
        pruefe("kaputtes Datum wird abgelehnt", True)
    pruefe("Datum: UTC-Anzeige", zeit("2026-11-04 16:11:47") == "04.11.2026 16:11:47 UTC")
    pruefe("Shopify-Nummer aus «#9002»", shop_nr({"orderNum": "#9002", "remark": None}) == "#9002" and shop_nr({"orderNum": "LX1", "remark": "irgendwas"}) is None)
    pruefe("Dateiname", dateiname({"auftrag": "#9002"}) == "CJ-Auftragsbeleg_9002.pdf" and dateiname({"auftrag": "LX9001"}) == "CJ-Auftragsbeleg_LX9001.pdf")
    # Schwärzen
    s = schwaerzen("Dear Erika Testfrau,\nmail erika@example.com or support@cjdropshipping.com\nMASTERCARD ····1234 / Mastercard - 5678 / Visa 4242 / ····9999")
    pruefe("Schwärzen: Name, Adresse, Karte weg", all(x not in s for x in ("Erika", "erika@example.com", "1234", "5678", "4242", "9999")), s)
    pruefe("Schwärzen: Firmenadresse bleibt, Anrede bleibt", "support@cjdropshipping.com" in s and s.startswith("Dear [Name geschwärzt],"), s)
    m = {"titel": "Test-Mail", "absender": "CJ <noreply@cjdropshipping.com>", "datum_utc": "2026-01-02 10:05:00", "betreff": "Successful Payment",
         "text": "Dear Erika Testfrau,\nYour order #CJ1 is paid. erika@example.com", "zuordnung": ["Auftrag LX9001"], "hinweise": []}
    mh = mail_html(m, "07.12.2026")
    pruefe("Mail-Auszug: geschwärzt und gekennzeichnet", "Erika" not in mh and "erika@example.com" not in mh and "geschwärzt" in mh and "Auszug" in mh)
    # Index
    csvtext = index_csv([index_zeile_beleg(b, "CJ-Auftragsbeleg_LX9001.pdf"), {"Auftrag": 'A, "B"', "Datum": "2026-01-01", "Betrag USD": "1.00", "Datei": "x.pdf"}])
    rows = list(csv.reader(io.StringIO(csvtext)))
    pruefe("Index: Kopf, Zeilen, Anführungszeichen", rows[0][:4] == ["Auftrag", "Datum", "Betrag USD", "Datei"] and rows[1][:4] == ["LX9001", "2026-01-02", "20.00", "CJ-Auftragsbeleg_LX9001.pdf"]
           and rows[2][0] == 'A, "B"' and len(rows) == 3)
    pruefe("Index: keine Personendaten", not any(p in csvtext for p in PERSONEN))
    # Abruf: Zähler und Obergrenze (ohne Netz)
    with tempfile.TemporaryDirectory() as t:
        n_get = []

        def fake_get(pfad, tok):
            n_get.append(pfad)
            return _fake_detail()
        n = abrufen([("LX9001", "SD1"), ("LX9002", "SD2")], t, get=fake_get, tok="x", max_aufrufe=3)
        pruefe("Abruf: zählt Aufrufe, schreibt Rohdatei", n == 2 and len(n_get) == 2 and os.path.exists(os.path.join(t, "detail_LX9001.json")))
        try:
            abrufen([("A", "1"), ("B", "2"), ("C", "3")], t, get=fake_get, tok="x", max_aufrufe=2)
            pruefe("Abruf: Obergrenze wird durchgesetzt", False)
        except RuntimeError:
            pruefe("Abruf: Obergrenze wird durchgesetzt", len(n_get) == 4)
        try:
            abrufen([("A", "1")], t, get=lambda p, k: {"code": 1600300, "result": False, "message": "order not found", "data": None}, tok="x")
            pruefe("Abruf: «not found» wird laut", False)
        except RuntimeError:
            pruefe("Abruf: «not found» wird laut", True)
    # PDF-Probe (nur wenn Node/Chromium da sind)
    if pdf_moeglich():
        with tempfile.TemporaryDirectory() as t:
            hp, pp = os.path.join(t, "a.html"), os.path.join(t, "a.pdf")
            open(hp, "w", encoding="utf-8").write(h)
            try:
                pdfs_drucken([(hp, pp)])
                ok = os.path.getsize(pp) > 1000
                txt = ""
                if shutil.which("pdftotext"):
                    txt = subprocess.run(["pdftotext", "-layout", pp, "-"], capture_output=True, text=True).stdout
                    ok = ok and "LX9001" in txt and "20.00" in txt and not any(p in txt for p in PERSONEN)
                pruefe("PDF-Probe: gedruckt, Text lesbar, ohne Personendaten", ok, txt[:200])
            except Exception as ex:   # noqa: BLE001
                pruefe("PDF-Probe", False, str(ex))
    else:
        print("  --   PDF-Probe übersprungen (Node/Playwright/Chromium nicht gefunden)")
    print("SELBSTTEST", "OK" if not fehler else f"FEHLER ({len(fehler)}): {fehler}")
    return 0 if not fehler else 1


def main():
    ap = argparse.ArgumentParser(description="CJ-Lieferantenbelege für die Ausgleichskasse (nur Lesen; Selbsttest mit --selbsttest)")
    ap.add_argument("--selbsttest", action="store_true")
    ap.add_argument("--abrufen", help='«SCHLÜSSEL=orderId,SCHLÜSSEL=orderId» → getOrderDetail nach --roh (höchstens 20 Aufrufe)')
    ap.add_argument("--bauen", action="store_true")
    ap.add_argument("--roh")
    ap.add_argument("--schluessel", help="Komma-getrennt, Reihenfolge = Reihenfolge im Index")
    ap.add_argument("--ausgabe")
    ap.add_argument("--stand", default=dt.date.today().strftime("%d.%m.%Y"))
    ap.add_argument("--besteller", default="LuxeStyle CH")
    ap.add_argument("--liste")
    ap.add_argument("--shopify")
    ap.add_argument("--mails")
    ap.add_argument("--zusatz")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    try:
        os.nice(15)     # schwere Läufe immer mit niedriger Priorität
    except OSError:
        pass
    if a.abrufen:
        if not a.roh:
            ap.error("--abrufen braucht --roh")
        ziele = [tuple(x.split("=", 1)) for x in a.abrufen.split(",") if "=" in x]
        n = abrufen(ziele, a.roh)
        print(f"{n} CJ-Aufruf(e), Rohdaten in {a.roh} (enthalten Personendaten — nicht ins Repo, nicht ins Paket, nach dem Bauen löschen)")
        return 0
    if a.bauen:
        if not (a.roh and a.schluessel and a.ausgabe):
            ap.error("--bauen braucht --roh, --schluessel und --ausgabe")
        belege, index = bauen(a.roh, [x.strip() for x in a.schluessel.split(",") if x.strip()], a.ausgabe, a.stand, a.besteller,
                              a.liste, a.shopify, a.mails, a.zusatz)
        print(f"{len(belege)} Auftragsbelege, {len(index)} Index-Zeilen → {a.ausgabe}")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
