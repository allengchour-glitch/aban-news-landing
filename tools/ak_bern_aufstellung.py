#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ak_bern_aufstellung.py — «Aufstellung über Einnahmen und Ausgaben» für die Ausgleichskasse (Brief vom 09.07.2026, Frist 31.01.2027).

WAS ES TUT: liest die Shopify-Bestellungen (Einnahmen) und die CJ-Aufträge (Ware, USD) und baut ein Excel mit vier Blättern: Übersicht (Formeln), Einnahmen, Ausgaben (mit
Zeilen zum Ergänzen: Shopify-Abo, Apps, Server, KI-Abos, Werbung …), Hinweise. Werbeausgaben und weitere Posten kommen aus einer JSON-Datei (--extern), die die Sitzung aus den
Werbekonten (Google, Microsoft, TikTok, Meta) füllt; alles, was nur aus dem Kreditkartenauszug des Betreibers stammt, bleibt als leere Zeile stehen.

⛔ DATENSCHUTZ: Das Excel enthält KEINE Kundennamen, Adressen oder E-Mails (Kunden heissen «K1», «K2», … je Kunden-ID; Eigenbestellungen des Inhabers sind gekennzeichnet und zählen
nicht als Einnahmen). Name, Adresse und AHV-Nummer des Betreibers kommen NIE hinein. Das Ergebnis gehört NICHT ins Repo: Ausgabe nach /tmp oder ins Scratchpad und per SendUserFile liefern.

  python3 tools/ak_bern_aufstellung.py --von 2026-06-10 --bis 2026-12-31 --ausgabe /pfad/Aufstellung.xlsx [--extern extern.json] [--ohne-cj]
  python3 tools/ak_bern_aufstellung.py --selbsttest

extern.json: {"ausgaben":[{"datum":"2026-11-25","kategorie":"Werbung","beschreibung":"Google Ads (Konto …)","beleg":"Google-Ads-Bericht","betrag":28.35,"waehrung":"CHF","bemerkung":""}, …]}
"""
import argparse
import datetime as dt
import json
import os
import sys
import zoneinfo

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "automation"))
ZH = zoneinfo.ZoneInfo("Europe/Zurich")
USD_CHF = float(os.environ.get("USD_CHF", "0.82435"))   # wie automation/bestell_marge_wahrheit.py (Kurs 23.10.2026)
WECHSEL = 0.015                                         # 1,5 % Wechselverlust der Karte (Näherung, wie dort)
UNBEZAHLT = {"CREATED", "IN_CART", "UNPAID"}
TOT = {"TRASH", "CANCELLED"}
KATEGORIEN = ["Ware", "Werbung", "Software", "Zahlungsgebühren", "Übrige"]

Q_ORDERS = '''query($a:String,$q:String){orders(first:100,after:$a,query:$q,sortKey:CREATED_AT){pageInfo{hasNextPage endCursor}nodes{
 name createdAt cancelledAt test displayFinancialStatus
 totalPriceSet{shopMoney{amount currencyCode}} totalRefundedSet{shopMoney{amount}}
 paymentGatewayNames customer{id} shippingAddress{countryCodeV2}
 lineItems(first:50){nodes{quantity}}
 transactions{kind status gateway fees{amount{amount}}}
}}}'''


def eigene_kunden_id():
    p = os.path.join(REPO, "dropship", "_grow_bedingung.txt")
    if os.path.exists(p):
        for z in open(p, encoding="utf-8"):
            if z.startswith("eigene_kunden_id"):
                return z.split("\t", 1)[1].strip()
    return ""


def lokal_datum(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ZH).date()


def shopify_orders(von, bis):
    import shop_gql
    rows, a = [], None
    while True:
        r = shop_gql.gql(Q_ORDERS, {"a": a, "q": f"created_at:>={(von - dt.timedelta(days=2)).isoformat()}"})
        if r.get("errors") and not r.get("data"):
            raise RuntimeError(str(r["errors"])[:300])
        d = r["data"]["orders"]
        rows += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        a = d["pageInfo"]["endCursor"]
    return [o for o in rows if von <= lokal_datum(o["createdAt"]) <= bis]


def einnahmen_zeilen(orders, eigene_id):
    """→ Liste von Zeilen (dict); Kundennamen kommen nicht vor, Kunden heissen K1, K2, …"""
    kn, out = {}, []
    for o in sorted(orders, key=lambda x: x["createdAt"]):
        kid = (o.get("customer") or {}).get("id") or ""
        eigen = bool(o.get("test")) or (bool(eigene_id) and kid == eigene_id)
        if eigen:
            kunde = "Eigenbestellung (Test des Inhabers)"
        else:
            kn.setdefault(kid or o["name"], f"K{len(kn) + 1}")
            kunde = kn[kid or o["name"]]
        total = float(o["totalPriceSet"]["shopMoney"]["amount"])
        erst = float(((o.get("totalRefundedSet") or {}).get("shopMoney") or {}).get("amount") or 0)
        status = o["displayFinancialStatus"]
        bezahlt = status in ("PAID", "PARTIALLY_REFUNDED", "REFUNDED", "PARTIALLY_PAID")
        gebuehr = 0.0
        for t in o.get("transactions") or []:
            if t.get("status") == "SUCCESS":
                for f in t.get("fees") or []:
                    gebuehr += float(f["amount"]["amount"])
        out.append({
            "datum": lokal_datum(o["createdAt"]), "art": "Eigenbestellung" if eigen else "Kunde", "name": o["name"], "kunde": kunde,
            "land": ((o.get("shippingAddress") or {}).get("countryCodeV2") or ""), "zahlart": ", ".join(o.get("paymentGatewayNames") or []),
            "status": status, "stueck": sum(n["quantity"] for n in (o.get("lineItems") or {}).get("nodes", [])),
            "total": total if bezahlt else 0.0, "erstattet": erst if bezahlt else 0.0, "gebuehr": round(gebuehr, 2) if bezahlt else 0.0,
            "bemerkung": "" if bezahlt else "nicht bezahlt (abgelaufen) — keine Einnahme",
        })
    return out


def cj_zeilen(von, bis):
    """CJ-Aufträge mit LX-Nummer, die bezahlt wurden (USD). Nur Lesen."""
    import cj_zahlung_offen as cz
    tok = cz.token()
    alle = []
    for seite in range(1, 8):
        d = cz.cj(f"shopping/order/list?pageNum={seite}&pageSize=100", tok)
        lst = ((d.get("data") or {}).get("list")) or []
        alle += lst
        if len(lst) < 100:
            break
    return cj_aus_liste(alle, von, bis)


def cj_aus_liste(alle, von, bis):
    out = []
    for o in alle:
        nr = str(o.get("orderNum") or "").strip().lstrip("#").upper()
        st = str(o.get("orderStatus") or "")
        if not nr.startswith("LX") or st in UNBEZAHLT or st in TOT:
            continue
        betrag = float(o.get("orderAmount") or 0)
        if betrag <= 0:
            continue
        ds = str(o.get("createDate") or "")[:10]
        try:
            d = dt.date.fromisoformat(ds)
        except ValueError:
            continue
        if von <= d <= bis:
            out.append({"datum": d, "kategorie": "Ware", "beschreibung": f"CJ Dropshipping, Auftrag {nr} (Ware und Versand)", "beleg": "CJ-Konto → Orders",
                        "betrag": betrag, "waehrung": "USD", "bemerkung": st})
    return sorted(out, key=lambda z: (z["datum"], z["beschreibung"]))


VORLAGEN = [
    ("Ware", "CJ-Erstattungen/Streitfälle (als MINUS-Betrag, in USD)", "CJ-Konto → Zahlungsverlauf / Dispute"),
    ("Software", "Shopify-Abo (monatliche Rechnungen)", "Shopify-Admin → Einstellungen → Abrechnung → Rechnungsverlauf (PDF)"),
    ("Software", "Shopify-Apps (z. B. Klaviyo, Judge.me, weitere)", "Rechnungen/Kreditkartenauszug"),
    ("Software", "Domain luxestyle.ch / E-Mail (Zoho)", "Rechnung des Anbieters"),
    ("Software", "Server (Hetzner)", "Hetzner-Rechnungen"),
    ("Software", "KI- und Werkzeug-Abos (Anthropic/Claude, OpenAI, Gemini, Groq, Kimi, Metricool, OpenSEO, Opus Growth, vidIQ, Higgsfield …)", "Kreditkartenauszug"),
    ("Werbung", "TikTok Ads (altes Konto, Aug.–Sep. 2026)", "TikTok-Ads-Manager → Abrechnung → Rechnungen (Login des alten Kontos)"),
    ("Werbung", "Meta Ads", "Meta-Rechnungen (bisher keine Ausgabe)"),
    ("Übrige", "Weitere Aufwände (Verpackung, Muster, Gebühren, Porto …)", "Beleg"),
    ("Übrige", "", ""), ("Übrige", "", ""), ("Übrige", "", ""),
]


def schreibe_xlsx(pfad, von, bis, stand, einnahmen, ausgaben):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    fett = Font(bold=True)
    kopf = PatternFill("solid", fgColor="2C2C2C")
    kopf_font = Font(bold=True, color="FFFFFF")
    hell = PatternFill("solid", fgColor="F3EFE8")
    gelb = PatternFill("solid", fgColor="FFF4C2")
    geld = '#,##0.00'
    rand = Border(bottom=Side(style="thin", color="BBBBBB"))

    def kopfzeile(ws, zeile, titel):
        for i, t in enumerate(titel, 1):
            c = ws.cell(row=zeile, column=i, value=t)
            c.fill, c.font = kopf, kopf_font
            c.alignment = Alignment(wrap_text=True, vertical="center")

    def breiten(ws, werte):
        for i, w in enumerate(werte, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    # ---- Einnahmen
    we = wb.active
    we.title = "Einnahmen"
    kopfzeile(we, 1, ["Datum", "Art", "Bestellung", "Kunde (anonym)", "Land", "Zahlart", "Status", "Stück", "Total CHF", "Erstattet CHF", "Netto CHF", "Zahlungsgebühr CHF", "Bemerkung"])
    for r, z in enumerate(einnahmen, 2):
        we.cell(r, 1, z["datum"]).number_format = "DD.MM.YYYY"
        for c, k in enumerate(["art", "name", "kunde", "land", "zahlart", "status", "stueck"], 2):
            we.cell(r, c, z[k])
        we.cell(r, 9, z["total"]).number_format = geld
        we.cell(r, 10, z["erstattet"]).number_format = geld
        we.cell(r, 11, f"=I{r}-J{r}").number_format = geld
        we.cell(r, 12, z["gebuehr"]).number_format = geld
        we.cell(r, 13, z["bemerkung"])
    letzte_e = max(len(einnahmen) + 1, 2)
    we.freeze_panes = "A2"
    breiten(we, [12, 16, 12, 30, 7, 24, 20, 7, 12, 13, 12, 14, 38])

    # ---- Ausgaben
    wa = wb.create_sheet("Ausgaben")
    kopfzeile(wa, 1, ["Datum", "Kategorie", "Beschreibung", "Beleg / Quelle", "Betrag (Original)", "Währung", "Betrag CHF", "Bemerkung"])
    r = 2
    zeilen = list(ausgaben) + [{"datum": None, "kategorie": k, "beschreibung": b, "beleg": q, "betrag": None, "waehrung": "CHF", "bemerkung": "von dir zu ergänzen (Kreditkartenauszug)", "leer": True}
                               for k, b, q in VORLAGEN]
    for z in zeilen:
        if z.get("datum"):
            wa.cell(r, 1, z["datum"]).number_format = "DD.MM.YYYY"
        wa.cell(r, 2, z["kategorie"])
        wa.cell(r, 3, z["beschreibung"])
        wa.cell(r, 4, z["beleg"])
        if z.get("betrag") is not None:
            wa.cell(r, 5, z["betrag"]).number_format = geld
        wa.cell(r, 6, z["waehrung"])
        wa.cell(r, 7, f'=IF(E{r}="","",IF(F{r}="USD",ROUND(E{r}*Übersicht!$B$20*(1+Übersicht!$B$21),2),E{r}))').number_format = geld
        wa.cell(r, 8, z.get("bemerkung", ""))
        if z.get("leer"):
            for c in range(1, 9):
                wa.cell(r, c).fill = gelb
        r += 1
    letzte_a = 400   # Platz zum Ergänzen
    wa.freeze_panes = "A2"
    breiten(wa, [12, 16, 60, 46, 14, 9, 13, 36])

    # ---- Übersicht
    wu = wb.create_sheet("Übersicht", 0)
    wu["A1"] = "Aufstellung der Einnahmen und Ausgaben"
    wu["A1"].font = Font(bold=True, size=15)
    wu["A2"] = "Einzelunternehmen — Onlineshop «LuxeStyle CH» (luxestyle.ch)"
    wu["A3"] = f"Zeitraum: {von.strftime('%d.%m.%Y')} bis {bis.strftime('%d.%m.%Y')} · Stand der Daten: {stand}"
    wu["A4"] = "Beträge in CHF. Blätter «Einnahmen» und «Ausgaben» enthalten die Einzelposten; gelbe Zeilen sind von Hand zu ergänzen."
    zeilen_u = [
        (6, "EINNAHMEN", None, True),
        (7, "Bestellungen von Kundinnen und Kunden (Anzahl)", f'=COUNTIFS(Einnahmen!B2:B{letzte_e},"Kunde",Einnahmen!I2:I{letzte_e},">0")', False),
        (8, "Verschiedene Kundinnen und Kunden (Anzahl, anonym)", f'=SUMPRODUCT(((Einnahmen!B2:B{letzte_e}="Kunde")*(Einnahmen!I2:I{letzte_e}>0))/(COUNTIFS(Einnahmen!D2:D{letzte_e},Einnahmen!D2:D{letzte_e}&"",Einnahmen!B2:B{letzte_e},"Kunde",Einnahmen!I2:I{letzte_e},">0")+(((Einnahmen!B2:B{letzte_e}="Kunde")*(Einnahmen!I2:I{letzte_e}>0))=0)))', False),
        (9, "Umsatz brutto (inkl. Versand)", f'=SUMIFS(Einnahmen!I2:I{letzte_e},Einnahmen!B2:B{letzte_e},"Kunde")', False),
        (10, "– Rückerstattungen an Kundinnen und Kunden", f'=SUMIFS(Einnahmen!J2:J{letzte_e},Einnahmen!B2:B{letzte_e},"Kunde")', False),
        (11, "Einnahmen netto (Umsatz minus Rückerstattungen)", "=B9-B10", True),
        (12, "Nicht gezählt: Eigenbestellungen/Tests des Inhabers (Anzahl)", f'=COUNTIFS(Einnahmen!B2:B{letzte_e},"Eigenbestellung")', False),
        (14, "AUSGABEN", None, True),
        (15, "Ware und Versand von CJ Dropshipping", f'=SUMIFS(Ausgaben!G2:G{letzte_a},Ausgaben!B2:B{letzte_a},"Ware")', False),
        (16, "Zahlungsgebühren Shopify Payments (aus den Bestellungen)", f'=SUMIFS(Einnahmen!L2:L{letzte_e},Einnahmen!B2:B{letzte_e},"Kunde")+SUMIFS(Ausgaben!G2:G{letzte_a},Ausgaben!B2:B{letzte_a},"Zahlungsgebühren")', False),
        (17, "Werbung", f'=SUMIFS(Ausgaben!G2:G{letzte_a},Ausgaben!B2:B{letzte_a},"Werbung")', False),
        (18, "Software, Abos, Server, Domain", f'=SUMIFS(Ausgaben!G2:G{letzte_a},Ausgaben!B2:B{letzte_a},"Software")', False),
        (19, "Übrige Aufwände", f'=SUMIFS(Ausgaben!G2:G{letzte_a},Ausgaben!B2:B{letzte_a},"Übrige")', False),
        (22, "Ausgaben total", "=SUM(B15:B19)", True),
        (24, "ERGEBNIS (Einnahmen netto − Ausgaben)", "=B11-B22", True),
    ]
    for rr, text, formel, b in zeilen_u:
        wu.cell(rr, 1, text).font = fett if b else Font()
        if formel:
            c = wu.cell(rr, 2, formel)
            c.number_format = geld if rr not in (7, 8, 12) else "0"
            c.font = fett if b else Font()
            c.border = rand
    wu["A20"] = "Kurs USD→CHF (Näherung)"
    wu["B20"] = USD_CHF
    wu["A21"] = "Wechselverlust der Karte"
    wu["B21"] = WECHSEL
    wu["B21"].number_format = "0.0%"
    for rr in (20, 21):
        wu.cell(rr, 2).fill = gelb
    wu.column_dimensions["A"].width = 64
    wu.column_dimensions["B"].width = 16
    for rr in (6, 14):
        wu.cell(rr, 1).fill = hell
        wu.cell(rr, 2).fill = hell

    # ---- Hinweise
    wh = wb.create_sheet("Hinweise")
    hin = [
        "So ist die Aufstellung entstanden",
        f"• Einnahmen: alle Bestellungen des Onlineshops (Shopify) vom {von.strftime('%d.%m.%Y')} bis {bis.strftime('%d.%m.%Y')}, Datum nach Schweizer Zeit. Kundennamen sind nicht aufgeführt (Kunden: K1, K2 …).",
        "• Eigenbestellungen/Tests des Inhabers sind gekennzeichnet und zählen nicht als Einnahmen; nicht bezahlte Bestellungen zählen ebenfalls nicht.",
        "• Rückerstattungen sind je Bestellung ausgewiesen und von den Einnahmen abgezogen.",
        "• Zahlungsgebühren stammen aus den Zahlungsvorgängen von Shopify Payments.",
        "• Ausgaben für Ware: Aufträge beim Lieferanten CJ Dropshipping (USD); Umrechnung mit dem Kurs auf der Übersicht (Näherung). Massgeblich ist der Kreditkartenauszug.",
        "• Gelbe Zeilen im Blatt «Ausgaben» sind von Hand aus Rechnungen/Kreditkartenauszug zu ergänzen; die Übersicht rechnet automatisch mit.",
        "• Es sind keine Mehrwertsteuer-Beträge ausgewiesen (Umsatz unter der Grenze für die Steuerpflicht).",
    ]
    for i, t in enumerate(hin, 1):
        wh.cell(i, 1, t).alignment = Alignment(wrap_text=True, vertical="top")
    wh["A1"].font = Font(bold=True, size=13)
    wh.column_dimensions["A"].width = 120
    wb.save(pfad)
    return pfad


def formelprobe(pfad):
    """Rechnet das Excel mit LibreOffice nach und sucht Formelfehler (#DIV/0!, #VALUE!, #NAME? …). → (ok, Text)"""
    import shutil
    import subprocess
    import tempfile
    so = shutil.which("soffice") or shutil.which("libreoffice")
    if not so:
        return None, "LibreOffice fehlt — Formelprobe übersprungen"
    out = tempfile.mkdtemp(prefix="ak_recalc_")
    subprocess.run(["nice", "-n", "15", "timeout", "150", so, "--headless", "--norestore", "--convert-to", "xlsx", "--outdir", out, pfad], capture_output=True)
    from openpyxl import load_workbook
    neu = os.path.join(out, os.path.basename(pfad))
    if not os.path.exists(neu):
        return None, "LibreOffice lieferte keine Datei"
    wb = load_workbook(neu, data_only=True)
    fehler = [f"{ws.title}!{c.coordinate}={c.value}" for ws in wb for row in ws.iter_rows() for c in row
              if isinstance(c.value, str) and c.value[:2] in ("#D", "#V", "#N", "#R", "#E") and c.value.endswith(("!", "?", "A"))]
    u = wb["Übersicht"]
    return (not fehler), ("Formelprobe ok: Umsatz %s, Netto %s, Ausgaben %s, Ergebnis %s, Kunden %s" % (u["B9"].value, u["B11"].value, u["B22"].value, u["B24"].value, u["B8"].value)
                          if not fehler else "Formelfehler: " + "; ".join(fehler[:6]))


def bauen(von, bis, pfad, extern=None, mit_cj=True):
    stand = dt.datetime.now(ZH).strftime("%d.%m.%Y %H:%M")
    eig = eigene_kunden_id()
    ein = einnahmen_zeilen(shopify_orders(von, bis), eig)
    aus = []
    if mit_cj:
        aus += cj_zeilen(von, bis)
    if extern:
        for z in json.load(open(extern, encoding="utf-8")).get("ausgaben", []):
            z = dict(z)
            z["datum"] = dt.date.fromisoformat(z["datum"]) if z.get("datum") else None
            aus.append(z)
    schreibe_xlsx(pfad, von, bis, stand, ein, aus)
    k = [z for z in ein if z["art"] == "Kunde" and z["total"] > 0]
    return {"bestellungen_kunden": len(k), "brutto": round(sum(z["total"] for z in k), 2), "erstattet": round(sum(z["erstattet"] for z in k), 2),
            "eigen": sum(1 for z in ein if z["art"] == "Eigenbestellung"), "cj_auftraege": sum(1 for z in aus if z["kategorie"] == "Ware"), "ausgaben_zeilen": len(aus)}


def selbsttest():
    f = []

    def ok(name, ist, soll):
        if ist != soll:
            f.append(f"{name}: {ist!r} != {soll!r}")

    orders = [
        {"name": "#1001", "createdAt": "2026-06-20T10:00:00Z", "test": False, "displayFinancialStatus": "PAID", "totalPriceSet": {"shopMoney": {"amount": "50.00"}}, "totalRefundedSet": {"shopMoney": {"amount": "0.0"}},
         "paymentGatewayNames": ["shopify_payments"], "customer": {"id": "gid://shopify/Customer/1"}, "shippingAddress": {"countryCodeV2": "CH"}, "lineItems": {"nodes": [{"quantity": 2}]},
         "transactions": [{"kind": "SALE", "status": "SUCCESS", "fees": [{"amount": {"amount": "1.60"}}]}]},
        {"name": "#1002", "createdAt": "2026-07-01T10:00:00Z", "test": False, "displayFinancialStatus": "REFUNDED", "totalPriceSet": {"shopMoney": {"amount": "30.00"}}, "totalRefundedSet": {"shopMoney": {"amount": "30.00"}},
         "paymentGatewayNames": ["shopify_payments"], "customer": {"id": "gid://shopify/Customer/2"}, "shippingAddress": {"countryCodeV2": "CH"}, "lineItems": {"nodes": [{"quantity": 1}]},
         "transactions": [{"kind": "SALE", "status": "SUCCESS", "fees": [{"amount": {"amount": "1.00"}}]}]},
        {"name": "#1003", "createdAt": "2026-07-02T10:00:00Z", "test": False, "displayFinancialStatus": "PAID", "totalPriceSet": {"shopMoney": {"amount": "20.00"}}, "totalRefundedSet": {"shopMoney": {"amount": "0"}},
         "paymentGatewayNames": ["shopify_payments"], "customer": {"id": "gid://shopify/Customer/9"}, "shippingAddress": {"countryCodeV2": "CH"}, "lineItems": {"nodes": [{"quantity": 1}]}, "transactions": []},
        {"name": "#1004", "createdAt": "2026-07-03T10:00:00Z", "test": False, "displayFinancialStatus": "EXPIRED", "totalPriceSet": {"shopMoney": {"amount": "99.00"}}, "totalRefundedSet": {"shopMoney": {"amount": "0"}},
         "paymentGatewayNames": [], "customer": {"id": "gid://shopify/Customer/3"}, "shippingAddress": None, "lineItems": {"nodes": [{"quantity": 1}]}, "transactions": []},
        {"name": "#1005", "createdAt": "2026-07-03T23:30:00Z", "test": False, "displayFinancialStatus": "PAID", "totalPriceSet": {"shopMoney": {"amount": "10.00"}}, "totalRefundedSet": {"shopMoney": {"amount": "0"}},
         "paymentGatewayNames": ["shopify_payments"], "customer": {"id": "gid://shopify/Customer/1"}, "shippingAddress": {"countryCodeV2": "LI"}, "lineItems": {"nodes": [{"quantity": 1}]}, "transactions": []},
    ]
    z = einnahmen_zeilen(orders, "gid://shopify/Customer/9")
    ok("Zeilen", len(z), 5)
    ok("Art Kunde", [x["art"] for x in z], ["Kunde", "Kunde", "Eigenbestellung", "Kunde", "Kunde"])
    ok("Kunden anonym, derselbe Kunde = dieselbe Nummer", [x["kunde"] for x in z], ["K1", "K2", "Eigenbestellung (Test des Inhabers)", "K3", "K1"])
    ok("unbezahlt = 0", (z[3]["total"], z[3]["status"]), (0.0, "EXPIRED"))
    ok("Gebühr", z[0]["gebuehr"], 1.6)
    ok("Datum nach Schweizer Zeit (23:30 UTC am 03.07. = 04.07. 01:30)", z[4]["datum"], dt.date(2026, 7, 4))
    ok("Stück", z[0]["stueck"], 2)
    # keine Namen/E-Mail im Ergebnis
    blob = json.dumps(z, default=str)
    ok("keine E-Mail im Ergebnis", "@" in blob, False)
    # CJ
    cj = cj_aus_liste([
        {"orderNum": "LX1010", "orderStatus": "DELIVERED", "orderAmount": 12.5, "createDate": "2026-08-01 10:00:00"},
        {"orderNum": "LX1011", "orderStatus": "UNPAID", "orderAmount": 40, "createDate": "2026-08-02 10:00:00"},
        {"orderNum": "#1012", "orderStatus": "CREATED", "orderAmount": 0, "createDate": "2026-08-03 10:00:00"},
        {"orderNum": "LX1013", "orderStatus": "CANCELLED", "orderAmount": 9, "createDate": "2026-08-04 10:00:00"},
        {"orderNum": "LX1014", "orderStatus": "SHIPPED", "orderAmount": 7.25, "createDate": "2025-01-01 10:00:00"},
    ], dt.date(2026, 6, 10), dt.date(2026, 12, 31))
    ok("CJ nur bezahlte LX im Zeitraum", [("LX1010" in c["beschreibung"]) for c in cj], [True])
    ok("CJ Betrag/Währung", (cj[0]["betrag"], cj[0]["waehrung"]), (12.5, "USD"))
    # Excel
    import tempfile
    from openpyxl import load_workbook
    p = os.path.join(tempfile.mkdtemp(prefix="ak_test_"), "t.xlsx")
    schreibe_xlsx(p, dt.date(2026, 6, 10), dt.date(2026, 12, 31), "Test", z, cj)
    wb = load_workbook(p)
    ok("Blätter", wb.sheetnames, ["Übersicht", "Einnahmen", "Ausgaben", "Hinweise"])
    ok("Formel Umsatz", wb["Übersicht"]["B9"].value.startswith("=SUMIFS(Einnahmen!I2"), True)
    ok("Vorlagenzeilen gelb", wb["Ausgaben"].cell(3, 1).fill.fgColor.rgb in ("00FFF4C2", "FFFFF4C2"), True)
    alle = " ".join(str(c.value) for ws in wb for row in ws.iter_rows() for c in row if c.value is not None)
    ok("kein Klartext-Kunde im Excel", ("Customer/" in alle) or ("@" in alle), False)
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print("SELBSTTEST ok (Anonymisierung, Eigenbestellung, unbezahlt, Zeitzone, CJ-Filter, Excel-Blätter/Formeln, keine Personendaten)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--von", default="2026-06-10")
    ap.add_argument("--bis", default="2026-12-31")
    ap.add_argument("--ausgabe", default="")
    ap.add_argument("--extern", default="")
    ap.add_argument("--ohne-cj", action="store_true")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        sys.exit(selbsttest())
    if not a.ausgabe:
        ap.error("--ausgabe fehlt")
    if os.path.abspath(a.ausgabe).startswith(REPO + os.sep):
        sys.exit("⛔ Die Aufstellung gehört NICHT ins Repo (Geschäftsdaten): Ausgabe nach /tmp oder ins Scratchpad.")
    r = bauen(dt.date.fromisoformat(a.von), dt.date.fromisoformat(a.bis), a.ausgabe, a.extern or None, not a.ohne_cj)
    print(json.dumps(r, ensure_ascii=False))
    ok, text = formelprobe(a.ausgabe)
    print(text)
    if ok is False:
        sys.exit(1)


if __name__ == "__main__":
    main()
