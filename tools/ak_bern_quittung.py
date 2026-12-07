#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ak_bern_quittung.py — Kundenquittungen (Bestellbelege) als PDF für die Ausgleichskasse (Brief vom 09.07.2026, Frist 31.01.2027).

WAS ES TUT: holt einzelne bezahlte Shopify-Bestellungen per Admin-GraphQL (NUR Bestelldaten, KEINE Kundenfelder), rechnet nach
(Positionen − Rabatt + Versand [+ Steuer] = Total = Summe der Zahlungen) und baut je Bestellung einen A4-Beleg als PDF
(HTML → Chromium/Playwright). Danach liest es jedes PDF zurück (pdftotext) und vergleicht Belegnummer, Datum, Positionen, Summen
und Zahlungen mit den Bestelldaten. Fällt irgendetwas auseinander, endet das Werkzeug mit Fehlercode (nichts wird geschätzt).

⛔ DATENSCHUTZ: Die Abfrage fragt weder Name, E-Mail, Telefon noch Adresse der Kundschaft ab — nur die Kunden-ID (für die Nummer «K<n>»)
und den Ländercode der Lieferadresse. Kunden heissen auf dem Beleg «K1», «K2», … nach DERSELBEN Regel wie in
tools/ak_bern_aufstellung.py (damit Aufstellung und Belege zusammenpassen). Der Beleg nennt nie Name, private Adresse oder AHV-Nummer
des Inhabers; Verkäufer ist die öffentliche Impressum-Adresse. Das Ergebnis gehört NICHT ins Repo (Ausgabe ins Scratchpad/nach /tmp).

  python3 tools/ak_bern_quittung.py --bestellungen 1005,1014 --ausgabe /pfad/ordner [--stand 2026-12-07] [--von 2026-06-10] [--daten-aus daten.json]
  python3 tools/ak_bern_quittung.py --pruefen --bestellungen 1005,1014 --ausgabe /pfad/ordner     # Gegenprobe: frische API-Daten gegen die PDFs
  python3 tools/ak_bern_quittung.py --selbsttest                                                 # ohne Netz, mit Mutationsprobe

Ausgabe: <ausgabe>/Bestellbeleg_<nr>.pdf. Fehlercodes: 0 ok · 1 PDF weicht von den Bestelldaten ab · 2 Bestellung ungeeignet · 3 Rechenprobe der Bestellung scheitert.
Voraussetzungen: Node (/opt/node22/bin/node) + globales Playwright + Chromium (NIE «playwright install»), pdftotext/pdfinfo (poppler).
"""
import argparse
import copy
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zoneinfo
from decimal import Decimal, ROUND_HALF_UP

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
ZH = zoneinfo.ZoneInfo("Europe/Zurich")
CENT = Decimal("0.01")
NODE = os.environ.get("NODE", "/opt/node22/bin/node")
PLAYWRIGHT = os.environ.get("PLAYWRIGHT_PFAD", "/opt/node22/lib/node_modules/playwright/index.mjs")

# Öffentliche Impressum-Angaben des Shops (kein Inhaber-Name, keine private Angabe)
VERKAEUFER = ("LuxeStyle CH", "Hühnerhubelstrasse 37", "3123 Belp, Schweiz", "info@luxestyle.ch", "luxestyle.ch")
FUSS = ("Beleg erstellt am {stand} aus den Bestelldaten des Shop-Systems (Shopify); "
        "die Original-Bestellbestätigung ging per E-Mail an die Kundin bzw. den Kunden.")
KUNDE_HINWEIS = "Name und Adresse zum Schutz der Privatsphäre nicht aufgeführt, auf Verlangen der Kasse nachreichbar."
MWST_HINWEIS = "keine Mehrwertsteuer ausgewiesen"
LAENDER = {"CH": "Schweiz", "LI": "Liechtenstein", "DE": "Deutschland", "AT": "Österreich", "FR": "Frankreich", "IT": "Italien"}
STATUS_TEXT = {"PAID": "bezahlt", "PARTIALLY_REFUNDED": "bezahlt (teilweise erstattet)"}
ART_TEXT = {"SALE": "Zahlung (SALE)", "CAPTURE": "Abbuchung (CAPTURE)", "AUTHORIZATION": "Reservation (AUTHORIZATION)", "REFUND": "Erstattung (REFUND)"}
WALLETS = {"APPLE_PAY": "Apple Pay", "GOOGLE_PAY": "Google Pay", "SHOPIFY_PAY": "Shop Pay"}
LOKAL = {"twint": "TWINT", "klarna": "Klarna", "paypal": "PayPal", "sofort": "Sofort", "ideal": "iDEAL", "bancontact": "Bancontact"}

# ---------------------------------------------------------------------------------------------------------------------------------
# Abfragen — KEINE Kundenfelder (Name, E-Mail, Telefon, Adresse). Die Probe `abfrage_ist_sauber` hält das fest (auch im Selbsttest).
# ---------------------------------------------------------------------------------------------------------------------------------
Q_LISTE = ('query($a:String,$q:String){orders(first:100,after:$a,query:$q,sortKey:CREATED_AT)'
           '{pageInfo{hasNextPage endCursor}nodes{id name createdAt test customer{id}}}}')
Q_DETAIL = '''query($ids:[ID!]!){nodes(ids:$ids){... on Order{
 id name createdAt cancelledAt test displayFinancialStatus currencyCode presentmentCurrencyCode taxesIncluded
 shippingAddress{countryCodeV2}
 discountCodes
 subtotalPriceSet{shopMoney{amount}}
 totalShippingPriceSet{shopMoney{amount}}
 totalDiscountsSet{shopMoney{amount}}
 totalTaxSet{shopMoney{amount}}
 totalPriceSet{shopMoney{amount}}
 totalRefundedSet{shopMoney{amount}}
 taxLines{title rate priceSet{shopMoney{amount}}}
 discountApplications(first:10){nodes{__typename ... on DiscountCodeApplication{code} ... on AutomaticDiscountApplication{title} ... on ManualDiscountApplication{title} ... on ScriptDiscountApplication{title}}}
 shippingLines(first:5){nodes{title originalPriceSet{shopMoney{amount}} discountedPriceSet{shopMoney{amount}}}}
 lineItems(first:100){pageInfo{hasNextPage}nodes{title variantTitle quantity originalUnitPriceSet{shopMoney{amount}} originalTotalSet{shopMoney{amount}} discountedTotalSet{shopMoney{amount}} totalDiscountSet{shopMoney{amount}}}}
 transactions{kind status gateway formattedGateway processedAt test amountSet{shopMoney{amount}} paymentDetails{__typename ... on CardPaymentDetails{company wallet} ... on LocalPaymentMethodsPaymentDetails{paymentMethodName}}}
}}}'''
VERBOTENE_FELDER = ["email", "phone", "firstName", "lastName", "displayName", "address1", "address2", "city", "zip", "province", "country",
                    "billingAddress", "defaultAddress", "note", "customAttributes", "events", "cardholder", "number", "birthDate"]
ERLAUBTE_KARTENFELDER = {"company", "wallet", "paymentMethodName"}


class BelegFehler(Exception):
    """Bestellung ungeeignet (Code 2) oder Rechenprobe scheitert (Code 3)."""

    def __init__(self, text, code=2):
        super().__init__(text)
        self.code = code


# ----------------------------------------------------------------------------------------------------------------------- Hilfen
def dec(x):
    """String/Zahl/None → Decimal auf Rappen (nie float rechnen)."""
    if x is None or x == "":
        return Decimal("0.00")
    return Decimal(str(x)).quantize(CENT, rounding=ROUND_HALF_UP)


def chf(d):
    """Decimal → «1'234.50»; Minus als echtes Minuszeichen (U+2212)."""
    d = Decimal(d).quantize(CENT, rounding=ROUND_HALF_UP)
    ganz, rest = f"{abs(d):.2f}".split(".")
    teile = []
    while len(ganz) > 3:
        teile.insert(0, ganz[-3:])
        ganz = ganz[:-3]
    teile.insert(0, ganz)
    return ("−" if d < 0 else "") + "'".join(teile) + "." + rest


def geld_aus_text(s):
    return Decimal(s.replace("−", "-").replace("'", ""))


def zuerich(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ZH)


def d_text(t):
    return t.strftime("%d.%m.%Y")


def z_text(t):
    return t.strftime("%H:%M")


def stand_text(stand):
    return dt.date.fromisoformat(stand).strftime("%d.%m.%Y") if isinstance(stand, str) else stand.strftime("%d.%m.%Y")


def _n(s):
    """Vergleichsform: ohne Umlaut-Akzente, Satzzeichen, Leerraum, Emoji; nur a–z/0–9, klein."""
    s = unicodedata.normalize("NFKD", s).casefold()
    return re.sub(r"[^0-9a-z]+", "", s)


def geld(feld):
    return dec(((feld or {}).get("shopMoney") or {}).get("amount"))


def abfrage_ist_sauber(q):
    """→ Liste der Verstösse (leer = sauber): keine Kundenfelder in der GraphQL-Abfrage."""
    probleme = []
    for w in VERBOTENE_FELDER:
        if re.search(r"(?<![A-Za-z0-9_])" + re.escape(w) + r"(?![A-Za-z0-9_])", q):
            probleme.append(f"verbotenes Feld «{w}»")
    for m in re.finditer(r"customer\s*\{([^}]*)\}", q):
        if m.group(1).strip() != "id":
            probleme.append(f"customer{{{m.group(1).strip()}}} (nur id erlaubt)")
    for m in re.finditer(r"shippingAddress\s*\{([^}]*)\}", q):
        if m.group(1).strip() != "countryCodeV2":
            probleme.append(f"shippingAddress{{{m.group(1).strip()}}} (nur countryCodeV2 erlaubt)")
    for m in re.finditer(r"CardPaymentDetails\s*\{([^}]*)\}|LocalPaymentMethodsPaymentDetails\s*\{([^}]*)\}", q):
        felder = set((m.group(1) or m.group(2) or "").split())
        if not felder <= ERLAUBTE_KARTENFELDER:
            probleme.append(f"Zahlungsdetails mit {sorted(felder - ERLAUBTE_KARTENFELDER)}")
    return probleme


# ------------------------------------------------------------------------------------------------------------- Shopify (lesen)
def _gql(q, v=None):
    sys.path.insert(0, os.path.join(REPO, "automation"))
    import shop_gql
    r = shop_gql.gql(q, v)
    if r.get("errors") and not r.get("data"):
        raise RuntimeError("GraphQL: " + str(r["errors"])[:300])
    return r["data"]


def eigene_kunden_id():
    p = os.path.join(REPO, "dropship", "_grow_bedingung.txt")
    if os.path.exists(p):
        for z in open(p, encoding="utf-8"):
            if z.startswith("eigene_kunden_id"):
                return z.split("\t", 1)[1].strip()
    return ""


def hole_liste(von):
    """Alle Bestellungen ab `von` (Schweizer Datum) — nur id, Nummer, Zeit, Testflag, Kunden-ID (für die K-Nummern)."""
    rows, a = [], None
    while True:
        d = _gql(Q_LISTE, {"a": a, "q": f"created_at:>={(von - dt.timedelta(days=2)).isoformat()}"})["orders"]
        rows += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        a = d["pageInfo"]["endCursor"]
    return [o for o in rows if zuerich(o["createdAt"]).date() >= von]


def kundennummern(liste, eigene_id):
    """→ {Bestellname: «K<n>» | None (= Eigen-/Testbestellung)}. GLEICHE Regel wie ak_bern_aufstellung.einnahmen_zeilen:
    nach Zeit sortiert, jede Kunden-ID (ohne ID: die Bestellnummer) bekommt beim ersten Auftreten die nächste Nummer — auch unbezahlte."""
    kn, aus = {}, {}
    for o in sorted(liste, key=lambda x: x["createdAt"]):
        kid = (o.get("customer") or {}).get("id") or ""
        if bool(o.get("test")) or (bool(eigene_id) and kid == eigene_id):
            aus[o["name"]] = None
        else:
            kn.setdefault(kid or o["name"], f"K{len(kn) + 1}")
            aus[o["name"]] = kn[kid or o["name"]]
    return aus


def hole_details(ids):
    d = _gql(Q_DETAIL, {"ids": ids})["nodes"]
    return [o for o in d if o]


# --------------------------------------------------------------------------------------------------------------- Normalisieren
def methode_text(d):
    if not d:
        return ""
    t = d.get("__typename")
    if t == "CardPaymentDetails":
        teile = [d.get("company") or "Karte"]
        if d.get("wallet"):
            teile.append(WALLETS.get(d["wallet"], d["wallet"].replace("_", " ").title()))
        return ", ".join(teile)
    if t == "LocalPaymentMethodsPaymentDetails":
        n = d.get("paymentMethodName") or ""
        return LOKAL.get(n.lower(), n.replace("_", " ").title())
    return ""


def normalisiere(o, kunde):
    """Rohdaten einer Bestellung → Beleg-Daten (Decimal). Wirft BelegFehler (Code 2: ungeeignet, Code 3: Rechenprobe)."""
    name = o["name"]
    if kunde is None:
        raise BelegFehler(f"{name}: Eigen-/Testbestellung — keine Kundenquittung")
    if o.get("test"):
        raise BelegFehler(f"{name}: Testbestellung")
    if o.get("cancelledAt"):
        raise BelegFehler(f"{name}: storniert")
    status = o.get("displayFinancialStatus")
    if status not in STATUS_TEXT:
        raise BelegFehler(f"{name}: Status {status} — keine bezahlte Bestellung")
    if (o.get("currencyCode"), o.get("presentmentCurrencyCode")) != ("CHF", "CHF"):
        raise BelegFehler(f"{name}: Währung {o.get('currencyCode')}/{o.get('presentmentCurrencyCode')} ≠ CHF")
    if ((o.get("lineItems") or {}).get("pageInfo") or {}).get("hasNextPage"):
        raise BelegFehler(f"{name}: mehr als 100 Positionen — nicht vollständig geholt")

    probleme = []
    pos = []
    for li in (o.get("lineItems") or {}).get("nodes") or []:
        var = (li.get("variantTitle") or "").strip()
        if var.lower() == "default title":
            var = ""
        p = {"titel": (li.get("title") or "").strip(), "variante": var, "menge": int(li["quantity"]),
             "einzel": geld(li.get("originalUnitPriceSet")), "brutto": geld(li.get("originalTotalSet")),
             "rabatt": geld(li.get("totalDiscountSet")), "netto": geld(li.get("discountedTotalSet"))}
        if p["einzel"] * p["menge"] != p["brutto"]:
            probleme.append(f"Position «{p['titel'][:30]}»: Einzelpreis × Menge ≠ Positionssumme")
        if p["brutto"] - p["rabatt"] != p["netto"]:
            probleme.append(f"Position «{p['titel'][:30]}»: Positionssumme − Rabatt ≠ Betrag")
        pos.append(p)
    if not pos:
        raise BelegFehler(f"{name}: keine Positionen")

    versand_o = sum((geld(s.get("originalPriceSet")) for s in (o.get("shippingLines") or {}).get("nodes") or []), Decimal("0.00"))
    versand = sum((geld(s.get("discountedPriceSet")) for s in (o.get("shippingLines") or {}).get("nodes") or []), Decimal("0.00"))
    versand_titel = " + ".join(s.get("title") or "Versand" for s in (o.get("shippingLines") or {}).get("nodes") or [])
    zwischen = sum((p["brutto"] for p in pos), Decimal("0.00"))
    rabatt_pos = sum((p["rabatt"] for p in pos), Decimal("0.00"))
    netto_sum = sum((p["netto"] for p in pos), Decimal("0.00"))
    versand_rabatt = versand_o - versand
    steuer = geld(o.get("totalTaxSet"))
    steuer_inkl = bool(o.get("taxesIncluded"))
    total = geld(o.get("totalPriceSet"))
    erstattet = geld(o.get("totalRefundedSet"))

    # Rechenprobe 1: Positionen − Rabatt + Versand (+ Steuer, falls nicht im Preis enthalten) = Total
    rechen = netto_sum + versand + (Decimal("0.00") if steuer_inkl else steuer)
    if rechen != total:
        probleme.append(f"Positionen {chf(netto_sum)} + Versand {chf(versand)} (+ Steuer) = {chf(rechen)} ≠ Total {chf(total)}")
    if geld(o.get("subtotalPriceSet")) != netto_sum:
        probleme.append(f"Zwischensumme der API {chf(geld(o.get('subtotalPriceSet')))} ≠ Summe der Positionen {chf(netto_sum)}")
    if geld(o.get("totalShippingPriceSet")) != versand:
        probleme.append(f"Versand der API {chf(geld(o.get('totalShippingPriceSet')))} ≠ Versandzeilen {chf(versand)}")
    if geld(o.get("totalDiscountsSet")) != rabatt_pos + versand_rabatt:
        probleme.append(f"Rabatt der API {chf(geld(o.get('totalDiscountsSet')))} ≠ Positionsrabatte {chf(rabatt_pos)} + Versandrabatt {chf(versand_rabatt)}")

    # Rabatt-Namen (Codes und automatische Aktionen)
    namen = []
    for a in (o.get("discountApplications") or {}).get("nodes") or []:
        t = a.get("code") or a.get("title")
        if t and t not in namen:
            namen.append(t)
    for c in o.get("discountCodes") or []:
        if c not in namen:
            namen.append(c)

    # Zahlungen
    zahl, wirkung = [], Decimal("0.00")
    for t in sorted(o.get("transactions") or [], key=lambda x: x.get("processedAt") or ""):
        if t.get("test"):
            raise BelegFehler(f"{name}: enthält eine Test-Zahlung")
        if t.get("status") != "SUCCESS":
            continue
        art = t.get("kind")
        if art not in ART_TEXT:
            raise BelegFehler(f"{name}: unbekannte Zahlungsart {art}", 3)
        betrag = geld(t.get("amountSet"))
        zaehlt = art in ("SALE", "CAPTURE", "REFUND")
        if art in ("SALE", "CAPTURE"):
            wirkung += betrag
        elif art == "REFUND":
            wirkung -= betrag
        zahl.append({"zeit": zuerich(t["processedAt"]), "gateway": t.get("formattedGateway") or t.get("gateway") or "—", "art": art,
                     "methode": methode_text(t.get("paymentDetails")), "betrag": betrag, "zaehlt": zaehlt})
    if wirkung != total - erstattet:
        probleme.append(f"Zahlungen netto {chf(wirkung)} ≠ Total {chf(total)} − erstattet {chf(erstattet)}")

    # Zahlart-Kurztext: je Gateway (in Reihenfolge des Auftretens) «Gateway (Zahlungsmittel)»
    teile = []
    for z in zahl:
        if not z["zaehlt"] or z["art"] == "REFUND":
            continue
        t = f"{z['gateway']} ({z['methode']})" if z["methode"] else z["gateway"]
        if t not in teile:
            teile.append(t)
    zahlart = " + ".join(teile) if teile else "—"

    steuer_zeilen = [{"titel": (t.get("title") or "MWST"), "satz": Decimal(str(t.get("rate") or 0)) * 100, "betrag": geld(t.get("priceSet"))}
                     for t in o.get("taxLines") or []]
    if steuer != 0 and not steuer_zeilen:
        probleme.append("Steuer ≠ 0, aber keine Steuerzeilen")
    if probleme:
        raise BelegFehler(f"{name}: Rechenprobe scheitert — " + "; ".join(probleme), 3)

    erstellt = zuerich(o["createdAt"])
    return {"name": name, "erstellt": erstellt, "kunde": kunde, "land": ((o.get("shippingAddress") or {}).get("countryCodeV2") or ""),
            "status": status, "status_text": STATUS_TEXT[status], "positionen": pos, "zwischensumme": zwischen, "rabatt": rabatt_pos + versand_rabatt,
            "rabatt_namen": namen, "versand": versand, "versand_titel": versand_titel, "steuer": steuer, "steuer_inkl": steuer_inkl,
            "steuer_zeilen": steuer_zeilen, "total": total, "erstattet": erstattet, "zahlungen": zahl, "zahl_netto": wirkung, "zahlart": zahlart}


def norm_als_json(n):
    """Beleg-Daten ohne Personenbezug als JSON-fähiges Dict (für --daten-aus)."""
    def conv(x):
        if isinstance(x, Decimal):
            return str(x)
        if isinstance(x, dt.datetime):
            return x.isoformat()
        if isinstance(x, dict):
            return {k: conv(v) for k, v in x.items()}
        if isinstance(x, list):
            return [conv(v) for v in x]
        return x
    return conv(n)


# ----------------------------------------------------------------------------------------------------------------------- Beleg-HTML
CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #fff; }
body { font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif; font-size: 9.5pt; line-height: 1.36; color: #1b1b1b; }
.seite { width: 210mm; min-height: 295mm; padding: 13mm 16mm 10mm 16mm; display: flex; flex-direction: column; }
.kopf { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 1.4pt solid #1b1b1b; padding-bottom: 3.2mm; }
.kopf h1 { font-size: 20.5pt; margin: 0; font-weight: 700; }
.kopf .unter { font-size: 8.5pt; color: #555; margin-top: 1mm; }
.kopf .nr { text-align: right; white-space: nowrap; }
.kopf .nr .l { font-size: 9pt; color: #555; }
.kopf .nr .z { font-size: 18pt; font-weight: 700; margin-left: 2mm; }
.zwei { display: flex; gap: 10mm; margin-top: 4.5mm; }
.zwei > div { flex: 1; min-width: 0; }
h2 { font-size: 9pt; margin: 0 0 1.2mm; font-weight: 700; color: #444; }
.verk .n { font-weight: 700; font-size: 11pt; }
table { border-collapse: collapse; width: 100%; }
table.p, table.z { table-layout: fixed; }
table.kv td, table.kv th { padding: 0.55mm 0; vertical-align: top; text-align: left; font-weight: 400; }
table.kv th { width: 27mm; color: #555; padding-right: 3mm; }
table.kv td { font-weight: 700; }
.kunde { margin-top: 3.6mm; padding: 1.9mm 3mm; border: 0.7pt solid #999; font-size: 8.8pt; }
.pos { margin-top: 4.4mm; }
table.p th { background: #efefef; font-size: 8.5pt; text-align: left; padding: 1.4mm 2mm; border-top: 0.8pt solid #1b1b1b; border-bottom: 0.8pt solid #1b1b1b; font-weight: 700; }
table.p td { padding: 1.3mm 2mm; vertical-align: top; border-bottom: 0.5pt solid #bbb; }
table.p tr { page-break-inside: avoid; }
table.p .t { font-weight: 700; }
table.p .v { color: #555; font-size: 8.5pt; line-height: 1.25; }
.r { text-align: right !important; white-space: nowrap; }
.c { text-align: center; }
.summe { margin-top: 3mm; display: flex; justify-content: flex-end; }
table.s { width: 92mm; }
table.s td { padding: 0.85mm 2mm; vertical-align: top; }
table.s tr.sub td { padding-top: 0; font-size: 8.5pt; color: #555; }
table.s tr.tot td { border-top: 1.2pt solid #1b1b1b; border-bottom: 1.2pt solid #1b1b1b; font-weight: 700; font-size: 11.5pt; padding: 1.6mm 2mm; }
.mwst { margin-top: 2mm; text-align: right; font-size: 8.8pt; color: #333; }
.zahl { margin-top: 5mm; break-inside: avoid; }
table.z th { font-size: 8.5pt; text-align: left; padding: 1.2mm 2mm; border-bottom: 0.8pt solid #1b1b1b; font-weight: 700; }
table.z td { padding: 1.1mm 2mm; border-bottom: 0.5pt solid #ccc; vertical-align: top; }
table.z tr.sm td { font-weight: 700; border-bottom: 0; }
.klein { font-size: 8.3pt; color: #555; margin-top: 1.4mm; }
.fuss { margin-top: auto; padding-top: 2.6mm; border-top: 0.7pt solid #999; font-size: 8.3pt; color: #444; break-before: avoid; }
.abstand { height: 4mm; flex: none; }
"""


def rabatt_text(d):
    return "–" if d == 0 else chf(-d)


def html_beleg(n, stand):
    e = html.escape
    zeilen = []
    for i, p in enumerate(n["positionen"], 1):
        var = f'<div class="v">{e(p["variante"])}</div>' if p["variante"] else ""
        zeilen.append(f'<tr><td class="c">{i}</td><td><div class="t">{e(p["titel"])}</div>{var}</td><td class="r">{p["menge"]}</td>'
                      f'<td class="r">{chf(p["einzel"])}</td><td class="r">{rabatt_text(p["rabatt"])}</td><td class="r">{chf(p["netto"])}</td></tr>')
    summ = [f'<tr><td>Zwischensumme Artikel</td><td class="r">{chf(n["zwischensumme"])}</td></tr>',
            f'<tr><td>Rabatt</td><td class="r">{rabatt_text(n["rabatt"])}</td></tr>']
    if n["rabatt_namen"]:
        summ.append(f'<tr class="sub"><td colspan="2">{e(" · ".join(n["rabatt_namen"]))}</td></tr>')
    summ.append(f'<tr><td>Versand{(" (" + e(n["versand_titel"]) + ")") if n["versand_titel"] else ""}</td><td class="r">{chf(n["versand"])}</td></tr>')
    for s in n["steuer_zeilen"]:
        satz = format(Decimal(s["satz"]).normalize(), "f")
        summ.append(f'<tr><td>{"davon " if n["steuer_inkl"] else ""}{e(s["titel"])} {satz} %</td><td class="r">{chf(s["betrag"])}</td></tr>')
    summ.append(f'<tr class="tot"><td>Total CHF</td><td class="r">{chf(n["total"])}</td></tr>')
    if n["erstattet"] != 0:
        summ.append(f'<tr><td>Davon erstattet</td><td class="r">{chf(-n["erstattet"])}</td></tr>')
    mwst = (f'<div class="mwst">MWST-Hinweis: {MWST_HINWEIS} (Steuerbetrag laut Bestelldaten CHF {chf(n["steuer"])}).</div>'
            if n["steuer"] == 0 else "")
    zr = []
    for z in n["zahlungen"]:
        vorz = "−" if z["art"] == "REFUND" else ""
        zr.append(f'<tr><td>{d_text(z["zeit"])} {z_text(z["zeit"])}</td><td>{e(z["gateway"])}</td><td>{e(z["methode"] or "–")}</td>'
                  f'<td>{e(ART_TEXT[z["art"]])}</td><td class="r">{vorz}{chf(z["betrag"])}</td></tr>')
    hinweis = ""
    if any(z["art"] == "AUTHORIZATION" for z in n["zahlungen"]):
        hinweis = '<div class="klein">Eine Reservation (AUTHORIZATION) wird mit der späteren Abbuchung (CAPTURE) desselben Betrags nicht doppelt gezählt.</div>'
    land = LAENDER.get(n["land"], n["land"] or "–")
    landtext = f'{land} ({n["land"]})' if n["land"] else "–"
    v = VERKAEUFER
    return f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Bestellbeleg {e(n["name"])}</title><style>{CSS}</style></head>
<body><div class="seite">
<div class="kopf"><div><h1>Bestellbeleg / Quittung</h1><div class="unter">Auszug aus dem Shop-System (Shopify) · Kundenquittung</div></div>
<div class="nr"><span class="l">Beleg-Nr.</span><span class="z">{e(n["name"])}</span></div></div>
<div class="zwei">
<div class="verk"><h2>Verkäufer</h2><div class="n">{e(v[0])}</div><div>{e(v[1])}</div><div>{e(v[2])}</div><div>{e(v[3])} · {e(v[4])}</div></div>
<div><h2>Beleg</h2><table class="kv">
<tr><th>Datum</th><td>{d_text(n["erstellt"])}</td></tr>
<tr><th>Uhrzeit</th><td>{z_text(n["erstellt"])} Uhr (Schweizer Zeit)</td></tr>
<tr><th>Status</th><td>{e(n["status_text"])}</td></tr>
<tr><th>Zahlart</th><td>{e(n["zahlart"])}</td></tr>
<tr><th>Lieferland</th><td>{e(landtext)}</td></tr>
</table></div></div>
<div class="kunde"><b>Kunde:</b> {e(n["kunde"])} — {e(KUNDE_HINWEIS)}</div>
<div class="pos"><h2>Positionen</h2>
<table class="p"><colgroup><col style="width:11mm"><col><col style="width:15mm"><col style="width:29mm"><col style="width:24mm"><col style="width:24mm"></colgroup>
<tr><th class="c">Pos.</th><th>Artikel</th><th class="r">Menge</th><th class="r">Einzelpreis CHF</th><th class="r">Rabatt CHF</th><th class="r">Betrag CHF</th></tr>
{''.join(zeilen)}</table></div>
<div class="summe"><table class="s">{''.join(summ)}</table></div>
{mwst}
<div class="zahl"><h2>Zahlungsvorgänge (laut Shop-System)</h2>
<table class="z"><colgroup><col style="width:31mm"><col style="width:32mm"><col style="width:39mm"><col><col style="width:22mm"></colgroup>
<tr><th>Zeitpunkt</th><th>Gateway</th><th>Zahlungsmittel</th><th>Art</th><th class="r">Betrag CHF</th></tr>
{''.join(zr)}
<tr class="sm"><td colspan="4">Summe der gezählten Zahlungen (Zahlung + Abbuchung{" − Erstattung" if any(z["art"] == "REFUND" for z in n["zahlungen"]) else ""})</td><td class="r">{chf(n["zahl_netto"])}</td></tr></table>{hinweis}</div>
<div class="abstand"></div><div class="fuss">{e(FUSS.format(stand=stand_text(stand)))}</div>
</div></body></html>"""


# --------------------------------------------------------------------------------------------------------------------- PDF bauen
RENDER_MJS = r"""
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
const { chromium } = await import(process.env.PLAYWRIGHT_PFAD);
const kandidaten = [process.env.CHROME_PFAD, '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', '/opt/pw-browsers/chromium-1194/chrome-linux/chrome'].filter(Boolean);
const exe = kandidaten.find(p => fs.existsSync(p));
if (!exe) { console.error('Chromium nicht gefunden'); process.exit(3); }
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const browser = await chromium.launch({ executablePath: exe, args: ['--no-sandbox', '--disable-gpu'] });
try {
  for (const j of jobs) {
    const page = await browser.newPage();
    await page.goto(pathToFileURL(j.html).href, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({ path: j.pdf, format: 'A4', printBackground: true, preferCSSPageSize: true, margin: { top: '0', right: '0', bottom: '0', left: '0' } });
    await page.close();
  }
} finally { await browser.close(); }
"""


def pdfs_bauen(paare, tmp):
    """paare: [(html_text, pdf_pfad)] → ein Chromium-Lauf für alle (nice 15)."""
    jobs = []
    for i, (h, pdf) in enumerate(paare):
        hp = os.path.join(tmp, f"beleg{i}.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(h)
        os.makedirs(os.path.dirname(os.path.abspath(pdf)), exist_ok=True)
        jobs.append({"html": hp, "pdf": os.path.abspath(pdf)})
    js, jp = os.path.join(tmp, "render.mjs"), os.path.join(tmp, "jobs.json")
    with open(js, "w", encoding="utf-8") as f:
        f.write(RENDER_MJS)
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(jobs, f)
    r = subprocess.run(["nice", "-n", "15", NODE, js, jp], capture_output=True, text=True, timeout=300, env={**os.environ, "PLAYWRIGHT_PFAD": PLAYWRIGHT})
    if r.returncode != 0:
        raise RuntimeError("PDF-Lauf scheitert: " + (r.stderr or r.stdout)[-400:])
    for j in jobs:
        if not os.path.exists(j["pdf"]) or os.path.getsize(j["pdf"]) < 1000:
            raise RuntimeError(f"PDF fehlt oder zu klein: {j['pdf']}")


# -------------------------------------------------------------------------------------------------------------------- PDF prüfen
M = r"[−-]?\d{1,3}(?:'\d{3})*\.\d{2}"
MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
TELEFON = re.compile(r"(?<![\d.])(?:\+|00)\d{2}[\d ]{7,}\d|(?<![\d.])0\d{2} \d{3} \d{2} \d{2}(?!\d)")
PLZ_ORT = re.compile(r"(?<![\d.'])\d{4} [A-ZÄÖÜ][a-zäöüé]{2,}")
STRASSE = re.compile(r"[A-ZÄÖÜ][\wäöüß-]*(?:strasse|gasse|weg|platz|allee) \d+", re.IGNORECASE)


def pdf_text(pdf, modus):
    r = subprocess.run(["pdftotext", modus, "-enc", "UTF-8", pdf, "-"], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError("pdftotext: " + r.stderr[:200])
    return r.stdout


def pdf_seiten(pdf):
    r = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, timeout=30)
    m = re.search(r"Pages:\s+(\d+)", r.stdout)
    return int(m.group(1)) if m else 0


def pii_funde(text):
    """Texte, die nach Kundendaten aussehen: fremde Mail, Telefon, Strasse mit Nummer, PLZ+Ort — Verkäufer-Angaben ausgenommen."""
    t = text
    for erlaubt in (VERKAEUFER[1], VERKAEUFER[2].split(",")[0], VERKAEUFER[3]):
        t = t.replace(erlaubt, " ")
    t = t.replace("3123 Belp", " ")
    funde = [f"E-Mail {m}" for m in MAIL.findall(t)]
    funde += [f"Telefon {m.strip()}" for m in TELEFON.findall(t)]
    funde += [f"Adresse {m}" for m in STRASSE.findall(t)]
    funde += [f"PLZ/Ort {m}" for m in PLZ_ORT.findall(t)]
    return funde


def letzte_seite_nur_fuss(pdf, stand):
    """True, wenn auf der letzten Seite (bei mehr als einer) nur die Fusszeile steht."""
    seiten = pdf_seiten(pdf)
    if seiten < 2:
        return False
    r = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", "-f", str(seiten), "-l", str(seiten), pdf, "-"], capture_output=True, text=True, timeout=60)
    return _n(r.stdout) == _n(FUSS.format(stand=stand_text(stand)))


def pruefe_pdf(pdf, n, stand):
    """PDF gegen die Beleg-Daten `n` — → Liste der Abweichungen (leer = in Ordnung)."""
    pr = []
    try:
        lay, raw = pdf_text(pdf, "-layout"), pdf_text(pdf, "-raw")
    except Exception as ex:  # noqa: BLE001
        return [f"PDF nicht lesbar: {ex}"]
    if pdf_seiten(pdf) < 1:
        pr.append("PDF hat keine Seite")
    if letzte_seite_nur_fuss(pdf, stand):
        pr.append("Die Fusszeile steht allein auf der letzten Seite")
    rn = _n(raw)

    def enthaelt(s, was):
        if _n(s) not in rn:
            pr.append(f"{was} fehlt/abweichend: «{s[:60]}»")

    m = re.search(r"Beleg-Nr\.\s*(#\d+)", lay)
    if not m or m.group(1) != n["name"]:
        pr.append(f"Beleg-Nr {m.group(1) if m else '—'} ≠ {n['name']}")
    m = re.search(r"Datum\s+(\d{2}\.\d{2}\.\d{4})", lay)
    if not m or m.group(1) != d_text(n["erstellt"]):
        pr.append(f"Datum {m.group(1) if m else '—'} ≠ {d_text(n['erstellt'])}")
    m = re.search(r"Uhrzeit\s+(\d{2}:\d{2}) Uhr", lay)
    if not m or m.group(1) != z_text(n["erstellt"]):
        pr.append(f"Uhrzeit {m.group(1) if m else '—'} ≠ {z_text(n['erstellt'])}")
    m = re.search(r"Status\s+(\S.*?)\s*$", lay, re.M)
    if not m or _n(m.group(1)) != _n(n["status_text"]):
        pr.append(f"Status {m.group(1) if m else '—'} ≠ {n['status_text']}")
    m = re.search(r"Kunde:\s*(K\d+)", lay)
    if not m or m.group(1) != n["kunde"]:
        pr.append(f"Kunde {m.group(1) if m else '—'} ≠ {n['kunde']}")
    enthaelt(KUNDE_HINWEIS, "Kunden-Hinweis")
    enthaelt(f"{LAENDER.get(n['land'], n['land'])} ({n['land']})" if n["land"] else "–", "Lieferland")
    enthaelt(n["zahlart"], "Zahlart")
    for s in VERKAEUFER:
        enthaelt(s, "Verkäufer-Angabe")
    enthaelt(FUSS.format(stand=stand_text(stand)), "Fusszeile")

    # Positionen: Zeilen mit «Menge Einzelpreis Rabatt Betrag» am Ende; Zellen dürfen umbrechen, darum prüft ein Block (Zeile bis nächste Position)
    zeilen = lay.splitlines()
    reihe = re.compile(r"(\d+)\s+(" + M + r")\s+(" + M + r"|–)\s+(" + M + r")\s*$")
    idx = [i for i, z in enumerate(zeilen) if reihe.search(z)]
    ende_pos = next((i for i, z in enumerate(zeilen) if re.match(r"^\s*Zwischensumme Artikel", z)), len(zeilen))
    grenzen = idx + [max(ende_pos, idx[-1] + 1 if idx else 0)]
    if len(idx) != len(n["positionen"]):
        pr.append(f"{len(idx)} Positionszeilen im PDF ≠ {len(n['positionen'])} Positionen")
    for i, p in enumerate(n["positionen"]):
        if i >= len(idx):
            break
        z = zeilen[idx[i]]
        mm = reihe.search(z)
        block = " ".join(zeilen[idx[i]:grenzen[i + 1]])
        soll = (str(p["menge"]), chf(p["einzel"]), rabatt_text(p["rabatt"]), chf(p["netto"]))
        ist = (mm.group(1), mm.group(2), mm.group(3), mm.group(4))
        if soll != ist:
            pr.append(f"Position {i + 1}: {ist} ≠ {soll}")
        if _n(p["titel"])[:16] not in _n(block):
            pr.append(f"Position {i + 1}: Titelanfang «{p['titel'][:20]}» nicht in der Zeile")
        enthaelt(p["titel"], f"Titel Position {i + 1}")
        if p["variante"]:
            enthaelt(p["variante"], f"Variante Position {i + 1}")

    # Summen
    def zahl_zeile(muster, soll, was):
        mm = re.search(r"^\s*" + muster + r"\s+(" + M + r"|–)\s*$", lay, re.M)
        if not mm:
            pr.append(f"{was}: Zeile fehlt")
            return
        ist = Decimal("0.00") if mm.group(1) == "–" else geld_aus_text(mm.group(1))
        if ist != soll:
            pr.append(f"{was}: {chf(ist)} ≠ {chf(soll)}")

    zahl_zeile(r"Zwischensumme Artikel", n["zwischensumme"], "Zwischensumme")
    zahl_zeile(r"Rabatt", -n["rabatt"], "Rabatt")
    zahl_zeile(r"Versand(?: \(.*\))?", n["versand"], "Versand")
    zahl_zeile(r"Total CHF", n["total"], "Total")
    zahl_zeile(r"Summe der gezählten Zahlungen.*?", n["zahl_netto"], "Summe Zahlungen")
    if n["rabatt_namen"]:
        enthaelt(" · ".join(n["rabatt_namen"]), "Rabatt-Name")
    for s in n["steuer_zeilen"]:
        if _n(s["titel"]) not in rn:
            pr.append(f"Steuerzeile «{s['titel']}» fehlt")
    if n["steuer"] == 0:
        enthaelt(MWST_HINWEIS, "MWST-Hinweis")
    elif _n(MWST_HINWEIS) in rn:
        pr.append("MWST-Hinweis steht im PDF, obwohl die Bestelldaten Steuer ≠ 0 zeigen")

    # Zahlungsvorgänge (Zellen dürfen umbrechen → Block bis zur nächsten Zahlungszeile)
    zr = [i for i, z in enumerate(zeilen) if re.match(r"^\s*\d{2}\.\d{2}\.\d{4} \d{2}:\d{2}\s", z)]
    ende_z = next((i for i, z in enumerate(zeilen) if re.match(r"^\s*Summe der gezählten Zahlungen", z)), len(zeilen))
    grenzen_z = zr + [max(ende_z, zr[-1] + 1 if zr else 0)]
    if len(zr) != len(n["zahlungen"]):
        pr.append(f"{len(zr)} Zahlungszeilen im PDF ≠ {len(n['zahlungen'])} Zahlungsvorgänge")
    for i, z in enumerate(n["zahlungen"]):
        if i >= len(zr):
            break
        zl = zeilen[zr[i]]
        block = " ".join(zeilen[zr[i]:grenzen_z[i + 1]])
        mm = re.search(r"(" + M + r")\s*$", zl)
        vorz = Decimal("-1") if z["art"] == "REFUND" else Decimal("1")
        if not mm or geld_aus_text(mm.group(1)) != vorz * z["betrag"]:
            pr.append(f"Zahlung {i + 1}: Betrag {mm.group(1) if mm else '—'} ≠ {chf(vorz * z['betrag'])}")
        for was, t in (("Zeitpunkt", f"{d_text(z['zeit'])} {z_text(z['zeit'])}"), ("Gateway", z["gateway"]), ("Art", ART_TEXT[z["art"]]),
                       ("Zahlungsmittel", z["methode"] or "–")):
            if _n(t) not in _n(block):
                pr.append(f"Zahlung {i + 1}: {was} «{t}» nicht in der Zeile")

    if n["total"] != n["zahl_netto"] + n["erstattet"]:
        pr.append("Beleg-Daten: Total ≠ Zahlungen + Erstattung")
    pr += [f"Personenbezug im PDF: {f}" for f in pii_funde(raw)]
    return pr


# ---------------------------------------------------------------------------------------------------------------------- Ablauf
def namen_zu_ids(namen, liste):
    nach = {o["name"]: o["id"] for o in liste}
    fehlt = [x for x in namen if x not in nach]
    if fehlt:
        raise BelegFehler(f"Bestellung(en) {', '.join(fehlt)} nicht gefunden (ab dem Startdatum)")
    return [nach[x] for x in namen]


def hole_normiert(nummern, von):
    """→ (Liste der Beleg-Daten in der Reihenfolge der Nummern)."""
    namen = [("#" + x.strip().lstrip("#")) for x in nummern]
    liste = hole_liste(von)
    k = kundennummern(liste, eigene_kunden_id())
    ids = namen_zu_ids(namen, liste)
    roh = {o["name"]: o for o in hole_details(ids)}
    return [normalisiere(roh[nm], k[nm]) for nm in namen]


def lauf(args):
    problem = abfrage_ist_sauber(Q_LISTE) + abfrage_ist_sauber(Q_DETAIL)
    if problem:
        print("⛔ Abfrage nicht sauber:", problem)
        return 2
    von = dt.date.fromisoformat(args.von)
    nummern = [x for x in args.bestellungen.split(",") if x.strip()]
    try:
        daten = hole_normiert(nummern, von)
    except BelegFehler as ex:
        print(f"⛔ {ex}")
        return ex.code
    kk = [n["kunde"] for n in daten]
    if len(set(kk)) != len(kk):
        print(f"⚠️ Nicht lauter verschiedene Kunden: {kk}")
    os.makedirs(args.ausgabe, exist_ok=True)
    pfade = {n["name"]: os.path.join(args.ausgabe, f"Bestellbeleg_{n['name'].lstrip('#')}.pdf") for n in daten}
    if not args.pruefen:
        tmp = tempfile.mkdtemp(prefix="ak_quittung_")
        try:
            pdfs_bauen([(html_beleg(n, args.stand), pfade[n["name"]]) for n in daten], tmp)
        finally:
            if not args.html_behalten:
                shutil.rmtree(tmp, ignore_errors=True)
    rc = 0
    for n in daten:
        pr = pruefe_pdf(pfade[n["name"]], n, args.stand)
        print(f"{n['name']} {n['kunde']:>4} {d_text(n['erstellt'])} {z_text(n['erstellt'])}  Total CHF {chf(n['total']):>8}  {len(n['positionen'])} Pos.  "
              f"{pdf_seiten(pfade[n['name']])} S.  {'OK' if not pr else 'ABWEICHUNG'}  {pfade[n['name']]}")
        for x in pr:
            print("    ✗", x)
            rc = 1
    if args.daten_aus:
        with open(args.daten_aus, "w", encoding="utf-8") as f:
            json.dump([norm_als_json(n) for n in daten], f, ensure_ascii=False, indent=1)
    return rc


# ------------------------------------------------------------------------------------------------------------------- Selbsttest
def _beispiel():
    """Erfundene Bestellung (kein echter Kunde, keine echte Ware)."""
    def tx(zeit, art, gw, meth, betrag):
        return {"kind": art, "status": "SUCCESS", "gateway": gw.lower().replace(" ", "_"), "formattedGateway": gw, "processedAt": zeit, "test": False,
                "amountSet": {"shopMoney": {"amount": betrag}}, "paymentDetails": meth}
    mo = lambda x: {"shopMoney": {"amount": x}}  # noqa: E731
    return {"id": "gid://shopify/Order/1", "name": "#9001", "createdAt": "2026-09-29T22:16:36Z", "cancelledAt": None, "test": False,
            "displayFinancialStatus": "PAID", "currencyCode": "CHF", "presentmentCurrencyCode": "CHF", "taxesIncluded": True,
            "shippingAddress": {"countryCodeV2": "CH"}, "discountCodes": [],
            "subtotalPriceSet": mo("41.50"), "totalShippingPriceSet": mo("7.00"), "totalDiscountsSet": mo("2.50"), "totalTaxSet": mo("0.0"),
            "totalPriceSet": mo("48.50"), "totalRefundedSet": mo("0.0"), "taxLines": [],
            "discountApplications": {"nodes": [{"__typename": "AutomaticDiscountApplication", "title": "Beispielaktion 10 %"}]},
            "shippingLines": {"nodes": [{"title": "Standard", "originalPriceSet": mo("7.0"), "discountedPriceSet": mo("7.0")}]},
            "lineItems": {"pageInfo": {"hasNextPage": False}, "nodes": [
                {"title": "Beispielartikel Alpha mit Zusatz & Etui", "variantTitle": "Blau / M", "quantity": 2, "originalUnitPriceSet": mo("12.5"),
                 "originalTotalSet": mo("25.0"), "discountedTotalSet": mo("22.5"), "totalDiscountSet": mo("2.5")},
                {"title": "Beispielartikel Beta", "variantTitle": "Default Title", "quantity": 1, "originalUnitPriceSet": mo("19.0"),
                 "originalTotalSet": mo("19.0"), "discountedTotalSet": mo("19.0"), "totalDiscountSet": mo("0.0")}]},
            "transactions": [
                tx("2026-09-29T22:16:30Z", "AUTHORIZATION", "Shop Cash", None, "4.0"),
                tx("2026-09-29T22:16:30Z", "SALE", "Shopify Payments", {"__typename": "CardPaymentDetails", "company": "Visa", "wallet": "APPLE_PAY"}, "44.5"),
                tx("2026-09-29T22:16:40Z", "CAPTURE", "Shop Cash", None, "4.0")]}


def _beispiel_lang(anzahl, lang=True):
    """Erfundene Bestellung mit `anzahl` Positionen (je CHF 10.00, ohne Rabatt) — prüft Seitenumbruch."""
    o = _beispiel()
    mo = lambda x: {"shopMoney": {"amount": x}}  # noqa: E731
    o["name"] = "#9003"
    o["lineItems"]["nodes"] = [{"title": f"Beispielartikel Nummer {i}" + (" mit einem etwas längeren Namen zum Prüfen des Zeilenumbruchs" if lang else ""), "variantTitle": "Grün / L",
                                "quantity": 1, "originalUnitPriceSet": mo("10.0"), "originalTotalSet": mo("10.0"), "discountedTotalSet": mo("10.0"),
                                "totalDiscountSet": mo("0.0")} for i in range(1, anzahl + 1)]
    total = str(10 * anzahl + 7)
    o["subtotalPriceSet"], o["totalDiscountsSet"], o["totalPriceSet"] = mo(str(10 * anzahl)), mo("0.0"), mo(total)
    o["discountApplications"] = {"nodes": []}
    o["transactions"] = [{"kind": "SALE", "status": "SUCCESS", "gateway": "shopify_payments", "formattedGateway": "Shopify Payments", "processedAt": "2026-09-29T22:16:30Z",
                          "test": False, "amountSet": mo(total), "paymentDetails": {"__typename": "LocalPaymentMethodsPaymentDetails", "paymentMethodName": "twint"}}]
    return o


def selbsttest(ausfuehrlich=False):
    from datetime import date
    erg = []

    def pruef(name, ok, detail=""):
        erg.append((name, bool(ok), detail))

    # 1 — Abfragen sauber, und die Probe selbst schlägt an (Mutation)
    pruef("Abfragen ohne Kundenfelder", not abfrage_ist_sauber(Q_LISTE) and not abfrage_ist_sauber(Q_DETAIL))
    for schlecht in (Q_DETAIL.replace("shippingAddress{countryCodeV2}", "shippingAddress{countryCodeV2 city}"),
                     Q_DETAIL.replace("discountCodes", "discountCodes email"), Q_LISTE.replace("customer{id}", "customer{id displayName}"),
                     Q_DETAIL.replace("company wallet", "company wallet number"), Q_DETAIL.replace("name createdAt", "name phone createdAt")):
        pruef("Abfrage-Probe erkennt Kundenfeld", abfrage_ist_sauber(schlecht))
    # 2 — Formate, Zeit, Rechnen
    pruef("chf() Tausender/Minus", chf(Decimal("1234.5")) == "1'234.50" and chf(Decimal("-10.96")) == "−10.96" and chf(Decimal("0")) == "0.00")
    pruef("geld_aus_text rundreise", geld_aus_text(chf(Decimal("-1234.56"))) == Decimal("-1234.56"))
    pruef("Zeit: UTC-Vortag → Zürcher Folgetag (Sommerzeit)", (d_text(zuerich("2026-09-29T22:16:36Z")), z_text(zuerich("2026-09-29T22:16:36Z"))) == ("30.09.2026", "00:16"))
    pruef("Zeit: Winterzeit", z_text(zuerich("2026-11-04T16:01:02Z")) == "17:01")
    # 3 — Kundennummern wie in der Aufstellung
    liste = [{"name": "#1", "createdAt": "2026-06-21T10:00:00Z", "test": False, "customer": {"id": "A"}},
             {"name": "#2", "createdAt": "2026-06-22T10:00:00Z", "test": False, "customer": {"id": "EIGEN"}},
             {"name": "#3", "createdAt": "2026-06-23T10:00:00Z", "test": False, "customer": {"id": "B"}},
             {"name": "#4", "createdAt": "2026-06-24T10:00:00Z", "test": False, "customer": {"id": "A"}},
             {"name": "#5", "createdAt": "2026-06-25T10:00:00Z", "test": True, "customer": {"id": "C"}},
             {"name": "#6", "createdAt": "2026-06-26T10:00:00Z", "test": False, "customer": None}]
    k = kundennummern(liste, "EIGEN")
    pruef("Kundennummern", k == {"#1": "K1", "#2": None, "#3": "K2", "#4": "K1", "#5": None, "#6": "K3"}, str(k))
    # 4 — Normalisieren: Erfolg + Fehlerfälle
    o = _beispiel()
    n = normalisiere(o, "K7")
    pruef("normalisiere: Summen", (n["zwischensumme"], n["rabatt"], n["versand"], n["total"], n["zahl_netto"]) ==
          (Decimal("44.00"), Decimal("2.50"), Decimal("7.00"), Decimal("48.50"), Decimal("48.50")))
    pruef("normalisiere: Zeit/Zahlart", (d_text(n["erstellt"]), n["zahlart"]) == ("30.09.2026", "Shopify Payments (Visa, Apple Pay) + Shop Cash"), n["zahlart"])
    pruef("normalisiere: «Default Title» entfällt", n["positionen"][1]["variante"] == "")

    def fehlt(mut, code):
        c = copy.deepcopy(o)
        mut(c)
        try:
            normalisiere(c, "K7")
        except BelegFehler as ex:
            return ex.code == code
        return False
    pruef("Fehler: unbezahlt", fehlt(lambda c: c.update(displayFinancialStatus="EXPIRED"), 2))
    pruef("Fehler: Test", fehlt(lambda c: c.update(test=True), 2))
    pruef("Fehler: storniert", fehlt(lambda c: c.update(cancelledAt="2026-10-01T00:00:00Z"), 2))
    pruef("Normalfall läuft ohne Fehler durch", not fehlt(lambda c: None, 2))
    try:
        normalisiere(copy.deepcopy(o), None)
        pruef("Fehler: Eigenbestellung", False)
    except BelegFehler as ex:
        pruef("Fehler: Eigenbestellung", ex.code == 2)
    pruef("Rechenprobe: Total +0.01 fällt auf", fehlt(lambda c: c["totalPriceSet"]["shopMoney"].update(amount="48.51"), 3))
    pruef("Rechenprobe: Positionssumme falsch", fehlt(lambda c: c["lineItems"]["nodes"][0]["originalTotalSet"]["shopMoney"].update(amount="26.0"), 3))
    pruef("Rechenprobe: Zahlung fehlt", fehlt(lambda c: c["transactions"].pop(1), 3))
    pruef("Rechenprobe: Rabatt falsch", fehlt(lambda c: c["totalDiscountsSet"]["shopMoney"].update(amount="2.0"), 3))
    pruef("Rechenprobe: Versand falsch", fehlt(lambda c: c["totalShippingPriceSet"]["shopMoney"].update(amount="6.0"), 3))
    # 5 — Personenbezug-Erkennung (reine Textprobe)
    pruef("PII: Mail", bool(pii_funde("Kontakt max.muster@example.org")) and not pii_funde("Kontakt info@luxestyle.ch"))
    pruef("PII: Telefon/Adresse/Ort", bool(pii_funde("Tel +41 00 000 00 00")) and bool(pii_funde("Musterweg 12")) and bool(pii_funde("8000 Zürich"))
          and not pii_funde("Hühnerhubelstrasse 37 3123 Belp, Schweiz info@luxestyle.ch 41.90 158.44"))

    # 6 — PDFs: Original in Ordnung, jede Mutation fällt auf
    stand = date(2026, 12, 7)
    n2 = copy.deepcopy(n)
    n2["steuer"] = Decimal("3.11")
    n2["steuer_zeilen"] = [{"titel": "MWST", "satz": Decimal("8.1"), "betrag": Decimal("3.11")}]
    n2["name"] = "#9002"
    tmp = tempfile.mkdtemp(prefix="ak_quittung_test_")
    try:
        muta = []

        def mut(titel, fn, basis=n):
            m = copy.deepcopy(basis)
            fn(m)
            muta.append((titel, m))
        mut("Total +0.10", lambda m: m.update(total=m["total"] + Decimal("0.10")))
        mut("Zwischensumme +1.00", lambda m: m.update(zwischensumme=m["zwischensumme"] + 1))
        mut("Versand +0.50", lambda m: m.update(versand=m["versand"] + Decimal("0.50")))
        mut("Rabatt anders", lambda m: m.update(rabatt=Decimal("1.00")))
        mut("Einzelpreis +1.00", lambda m: m["positionen"][0].update(einzel=m["positionen"][0]["einzel"] + 1))
        mut("Positionsbetrag −0.01", lambda m: m["positionen"][0].update(netto=m["positionen"][0]["netto"] - Decimal("0.01")))
        mut("Menge +1", lambda m: m["positionen"][0].update(menge=3))
        mut("Titel geändert", lambda m: m["positionen"][1].update(titel="Beispielartikel Gamma"))
        mut("Variante geändert", lambda m: m["positionen"][0].update(variante="Rot / L"))
        mut("Belegnummer", lambda m: m.update(name="#9009"))
        mut("Datum +1 Tag", lambda m: m.update(erstellt=m["erstellt"] + dt.timedelta(days=1)))
        mut("Uhrzeit +1 h", lambda m: m.update(erstellt=m["erstellt"] + dt.timedelta(hours=1)))
        mut("Lieferland", lambda m: m.update(land="DE"))
        mut("Kundennummer", lambda m: m.update(kunde="K8"))
        mut("Status", lambda m: m.update(status_text="offen"))
        mut("Zahlart", lambda m: m.update(zahlart="Rechnung"))
        mut("Zahlung +0.10", lambda m: m["zahlungen"][1].update(betrag=m["zahlungen"][1]["betrag"] + Decimal("0.10")))
        mut("Gateway", lambda m: m["zahlungen"][1].update(gateway="Andere Bank"))
        mut("Summe Zahlungen", lambda m: m.update(zahl_netto=m["zahl_netto"] - 1))
        mut("Rabatt-Name", lambda m: m.update(rabatt_namen=["Gutschein XY"]))
        mut("Position fehlt", lambda m: m["positionen"].pop())
        mut("Zahlung fehlt", lambda m: m["zahlungen"].pop())
        mut("Steuer erscheint (Hinweis fällt weg)", lambda m: (m.update(steuer=Decimal("1.00")), m.update(steuer_zeilen=[{"titel": "MWST", "satz": Decimal("8.1"), "betrag": Decimal("1.00")}])))
        mut("Fremde Mail im Titel", lambda m: m["positionen"][1].update(titel="Beispielartikel Beta max.muster@example.org"))
        mut("Telefon in Variante", lambda m: m["positionen"][0].update(variante="Blau / M Tel +41 00 000 00 00"))
        paare = [(html_beleg(n, stand), os.path.join(tmp, "ok.pdf")), (html_beleg(n2, stand), os.path.join(tmp, "ok2.pdf"))]
        for i, (titel, m) in enumerate(muta):
            paare.append((html_beleg(m, stand), os.path.join(tmp, f"m{i}.pdf")))
        paare.append((html_beleg(n, date(2026, 12, 8)), os.path.join(tmp, "stand.pdf")))
        n6, n16 = normalisiere(_beispiel_lang(6, lang=False), "K9"), normalisiere(_beispiel_lang(16), "K9")
        paare.append((html_beleg(n6, stand), os.path.join(tmp, "p6.pdf")))
        paare.append((html_beleg(n16, stand), os.path.join(tmp, "p16.pdf")))
        paare.append((html_beleg(n, stand).replace('<div class="abstand">', '<div style="break-before:page"></div><div class="abstand">'), os.path.join(tmp, "fussalleine.pdf")))
        pdfs_bauen(paare, tmp)
        pr = pruefe_pdf(os.path.join(tmp, "ok.pdf"), n, stand)
        pruef("PDF: Original ohne Abweichung", not pr, "; ".join(pr))
        pruef("PDF: Original hat 1 Seite", pdf_seiten(os.path.join(tmp, "ok.pdf")) == 1)
        pr2 = pruefe_pdf(os.path.join(tmp, "ok2.pdf"), n2, stand)
        pruef("PDF: Fall mit MWST ohne Abweichung (Hinweis fehlt zu Recht)", not pr2, "; ".join(pr2))
        for i, (titel, m) in enumerate(muta):
            pr = pruefe_pdf(os.path.join(tmp, f"m{i}.pdf"), n, stand)
            pruef(f"Mutation erkannt: {titel}", bool(pr), "")
            if ausfuehrlich:
                print(f"     Mutation «{titel}» → " + (" | ".join(pr)[:300] if pr else "NICHT erkannt"))
        pruef("Mutation erkannt: falscher Stand im Fuss", bool(pruefe_pdf(os.path.join(tmp, "stand.pdf"), n, stand)))
        pruef("Mutation erkannt: Fusszeile allein auf Seite 2", any("allein" in x for x in pruefe_pdf(os.path.join(tmp, "fussalleine.pdf"), n, stand)))
        pr6, pr16 = pruefe_pdf(os.path.join(tmp, "p6.pdf"), n6, stand), pruefe_pdf(os.path.join(tmp, "p16.pdf"), n16, stand)
        pruef("PDF: 6 Positionen passen auf 1 Seite, ohne Abweichung", not pr6 and pdf_seiten(os.path.join(tmp, "p6.pdf")) == 1, "; ".join(pr6) + f" Seiten={pdf_seiten(os.path.join(tmp, 'p6.pdf'))}")
        pruef("PDF: 16 Positionen laufen auf Seite 2, ohne Abweichung, Fusszeile nicht allein", not pr16 and pdf_seiten(os.path.join(tmp, "p16.pdf")) >= 2,
              "; ".join(pr16) + f" Seiten={pdf_seiten(os.path.join(tmp, 'p16.pdf'))}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    schlecht = [e for e in erg if not e[1]]
    for name, ok, detail in erg:
        print(("  ok  " if ok else "  ✗✗  ") + name + (f"  [{detail}]" if (detail and not ok) else ""))
    nmut = sum(1 for e in erg if e[0].startswith("Mutation erkannt") or e[0].startswith("Rechenprobe:") or e[0].startswith("Abfrage-Probe erkennt"))
    print(f"SELBSTTEST {'OK' if not schlecht else 'FEHLER'}: {len(erg) - len(schlecht)}/{len(erg)} Prüfungen (davon {nmut} Mutationsproben)")
    return 0 if not schlecht else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Kundenquittungen (Bestellbelege) als PDF für die Ausgleichskasse")
    ap.add_argument("--bestellungen", help="Bestellnummern, kommagetrennt (z. B. 1005,1014)")
    ap.add_argument("--ausgabe", help="Zielordner für Bestellbeleg_<nr>.pdf")
    ap.add_argument("--stand", default=dt.datetime.now(ZH).date().isoformat(), help="Erstellungsdatum auf dem Beleg (JJJJ-MM-TT)")
    ap.add_argument("--von", default="2026-06-10", help="Beginn der Nummerierung K1, K2 … (gleich wie in der Aufstellung)")
    ap.add_argument("--pruefen", action="store_true", help="nur Gegenprobe: frische API-Daten gegen vorhandene PDFs")
    ap.add_argument("--daten-aus", help="Beleg-Daten (ohne Personenbezug) als JSON ablegen")
    ap.add_argument("--html-behalten", action="store_true", help="Zwischen-HTML nicht löschen (Fehlersuche)")
    ap.add_argument("--selbsttest", action="store_true")
    ap.add_argument("--ausfuehrlich", action="store_true", help="beim Selbsttest: zeigen, woran jede Mutation erkannt wurde")
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest(a.ausfuehrlich)
    if not a.bestellungen or not a.ausgabe:
        ap.error("--bestellungen und --ausgabe sind nötig (oder --selbsttest)")
    a.stand = dt.date.fromisoformat(a.stand)
    return lauf(a)


if __name__ == "__main__":
    sys.exit(main())
