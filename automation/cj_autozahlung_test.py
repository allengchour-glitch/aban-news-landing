#!/usr/bin/env python3
"""Selbsttest + Mutationsprobe zu cj_autozahlung.py — HERMETISCH: kein Netz (Socket gesperrt), kein echtes CJ/Shopify, kein Push, nur Wegwerf-Dateien.
Kanarie = der gemessene LX1069-Ablauf zahlt; jeder weitere Fall aendert GENAU EINE Sache und darf payBalanceV2 nie erreichen.
Aufruf: python3 automation/cj_autozahlung.py --selbsttest | --mutation"""
import builtins, contextlib, copy, datetime as dt, io, json, os, re, shutil, socket, subprocess, sys, tempfile, types
from decimal import Decimal

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.join(HIER, "cj_autozahlung.py")
sys.path.insert(0, HIER)
SD, SHIP, PAY = "SD100", "CJ200", "P300"
T0 = dt.datetime(2026, 12, 22, 12, 0, tzinfo=dt.timezone.utc)
SCHALT = {"aktiv": True, "max_auftrag_usd": 100, "max_tag_usd": 250}
KOPF = "# CJ-Autozahlung\n"


class NetzVerboten(Exception):
    pass


def _netz(*a, **k):
    raise NetzVerboten("Netz im Selbsttest")


def modul(quelle):
    m = types.ModuleType("cj_autozahlung")
    m.__file__ = QUELLE
    exec(compile(quelle, QUELLE, "exec"), m.__dict__)
    m.TEST = True
    return m


def engine():
    """Die ECHTE Bestell-Engine (Zuordnung, Laender, Ersatz), aber Token-Dateien, Kurs, CJ und Shopify gespielt."""
    echt_open = builtins.open
    alt = os.environ.get("USD_CHF")
    os.environ["USD_CHF"] = "0.8"
    builtins.open = lambda p, *a, **k: io.StringIO("x") if p in ("/tmp/_cjtok", "/tmp/cj_shop_token.txt") else echt_open(p, *a, **k)
    try:
        import cj_order_engine as e
    finally:
        builtins.open = echt_open
        os.environ.pop("USD_CHF") if alt is None else os.environ.update(USD_CHF=alt)
    e.USD_CHF, e.gql = 0.8, _netz
    e.ERSATZ_DATEI = "/nicht/da"
    e.eu_freigabe = lambda land: (None, "nicht freigegeben")
    e.CJANTWORT = None

    def cj(pfad, body=None, einmal=False):
        if e.CJANTWORT is not None:
            return e.CJANTWORT
        sku = pfad.split("variantSku=")[-1]
        return {"code": 200, "data": {"variants": [{"vid": "V" + sku[-3:], "variantSku": sku}]}}
    e.cj = cj
    return e


class Welt:
    """CJ + Shopify als kleiner Zustandsautomat. `x` = Abweichungen des Falls."""
    def __init__(self, m, e, x):
        self.m, self.e, self.x, self.t = m, e, x, T0
        self.posts, self.pushes, self.logs = [], [], []
        self.status = x.get("status", "CREATED")
        self.auftrag = {"orderId": "1", "orderNum": "LX1070", "cjOrderId": SD, "orderAmount": 15.03, "createDate": "2026-12-22 11:50:00", "paymentDate": None}
        self.auftrag.update(x.get("auftrag", {}))
        self.d = {"cjOrderCode": SD, "isSandbox": 0, "shippingCountryCode": "CH", "orderAmount": self.auftrag["orderAmount"],
                  "productList": [{"vid": "V001", "quantity": 1}, {"vid": "V002", "quantity": 2}]}
        self.d.update(x.get("detail", {}))
        li = lambda n, q: {"title": "Ledertasche", "sku": "CJYD123456" + n, "variantTitle": None, "currentQuantity": q, "customAttributes": [{"key": "_intern"}],  # noqa: E731
                           "product": {"handle": "h", "tags": ["cj-real"], "options": []}}
        g = lambda b: {"shopMoney": {"amount": b, "currencyCode": "CHF"}}  # noqa: E731
        self.s = {"name": "#1070", "cancelledAt": None, "test": False, "displayFinancialStatus": "PAID", "displayFulfillmentStatus": "UNFULFILLED",
                  "totalPriceSet": g("37.97"), "totalRefundedSet": g("0.0"), "risk": {"recommendation": "ACCEPT", "assessments": [{"riskLevel": "LOW"}]},
                  "shippingAddress": {"countryCodeV2": "CH"}, "lineItems": {"pageInfo": {"hasNextPage": False}, "nodes": [li("001", 1), li("002", 2)]}}
        if "shopify" in x:
            self.s = x["shopify"](self.s)

    def jetzt(self): return self.t
    def schlafen(self, s): self.t += dt.timedelta(seconds=s)
    def eng(self): return self.e
    def guthaben(self): return Decimal(str(self.x.get("guthaben", "2290.70")))
    def shopify(self, nr):
        if self.x.get("shopify_vor_zahlung") and self.posts:
            self.s = self.x["shopify_vor_zahlung"](self.s)
        return copy.deepcopy(self.s) if nr == "1070" else None
    def push(self, k, titel, text, **kw): self.pushes.append((k, titel, text, kw))
    def liste(self): return [dict(self.auftrag, orderStatus=self.status)] + copy.deepcopy(self.x.get("weitere", []))

    def detail(self, oid):
        if self.status == "UNPAID" and self.x.get("detail_vor_zahlung") and "order/saveGenerateParentOrder" in [p for p, _ in self.posts]:
            self.d.update(self.x["detail_vor_zahlung"])
        if self.x.get("anderer_schneller") and "order/saveGenerateParentOrder" in [p for p, _ in self.posts]:
            self.status = "UNSHIPPED"
        if self.x.get("detail_weg") and self.gezahlt():
            raise RuntimeError("Detail weg")
        ship = SHIP if self.status not in ("CREATED", "IN_CART") else None
        return dict(self.d, orderNum=self.auftrag["orderNum"], orderStatus=self.status, cjOrderId=self.x.get("detail_ship", ship))

    def gezahlt(self): return [b for p, b in self.posts if p == "pay/payBalanceV2"]
    def abgebucht(self, ship, seit):
        if self.x.get("abgebucht") == "weg":
            raise RuntimeError("Buchungsliste nicht lesbar")
        return self.x.get("abgebucht", False)

    def post(self, pfad, body):
        self.posts.append((pfad, body))
        if self.x.get("aus_nach") == pfad:
            open(self.m.NOT_AUS, "w").close()
        if pfad == "pay/payBalanceV2":
            self.ledger_beim_zahlen = open(self.m.LEDGER).read()
            if self.x.get("bucht", True):
                self.status = "UNSHIPPED"
            return self.x.get("zahl_antwort", {"code": 200, "data": SHIP})
        r = self.x.get(pfad)
        if isinstance(r, list):
            r = r.pop(0) if r else None
        if r is None:
            r = {"order/addCart": {"addSuccessOrders": [SD], "interceptOrders": []},
                 "order/addCartConfirm": {"result": 0, "shipmentsId": SHIP, "interceptOrders": []},
                 "order/saveGenerateParentOrder": {"result": 0, "payId": PAY, "orderMoney": 15.03, "successOrders": [SD]}}[pfad]
        if "code" not in r:
            r = {"code": 200, "data": r}
        if r["code"] == 200 and isinstance(r.get("data"), dict):
            if pfad == "order/addCart":
                self.status = "IN_CART"
            elif r["data"].get("result") == 0 and pfad == "order/addCartConfirm":
                self.status = "UNPAID"
        return r


def _s(**kw):
    return lambda s: dict(s, **kw)


def _li(**kw):
    def f(s):
        s["lineItems"]["nodes"][0].update(kw)
        return s
    return f


def _seite(s):
    s["lineItems"]["pageInfo"]["hasNextPage"] = True
    return s


def _weg(s):
    return None


def _z(schritt, zeit="2026-12-22T11:55:00Z", sd=SD, lx="LX1070", betrag="15.03", notiz="", ship=SHIP):
    return "\t".join([zeit, lx, sd, ship, PAY, betrag, schritt, notiz]) + "\n"


def _an(num, sd, betrag, status="UNSHIPPED", bezahlt=None):
    return {"orderId": "9" + sd, "orderNum": num, "cjOrderId": sd, "orderAmount": betrag, "orderStatus": status, "paymentDate": bezahlt, "createDate": "2026-12-22 08:00:00"}


ABFANG = [{"orderCode": SD, "interceptReason": [{"interceptReasonCode": 35, "simpleTip": "Low margin"}]}]
HEUTE = "2026-12-22 07:00:00"
ALLE4 = ["order/addCart", "order/addCartConfirm", "order/saveGenerateParentOrder", "pay/payBalanceV2"]
UNP = {"status": "UNPAID"}
# (Name, Abweichung, soll gezahlt (Anzahl), Text in der Ausgabezeile)
FAELLE = [
    ("KANARIE CREATED → vier Aufrufe, bezahlt", {}, 1, "✅ bezahlt: LX1070 $15.03"),
    ("KANARIE IN_CART → ab addCartConfirm", {"status": "IN_CART"}, 1, "✅ bezahlt"),
    ("KANARIE UNPAID → nur Zahlung erzeugen + zahlen", UNP, 1, "✅ bezahlt"),
    ("KANARIE Liechtenstein", {"detail": {"shippingCountryCode": "LI"}, "shopify": _s(shippingAddress={"countryCodeV2": "LI"})}, 1, "✅"),
    ("KANARIE result 9, dann 0", {"order/saveGenerateParentOrder": [{"result": 9}, None]}, 1, "✅"),
    ("KANARIE leere Connector-Hülle «#1070» stört nicht", {"weitere": [_an("#1070", "DP1", None, "CREATED")]}, 1, "✅"),
    ("KANARIE verworfener Zweitauftrag stört nicht", {"weitere": [_an("LX1070", "SD999", 15.03, "TRASH")]}, 1, "✅"),
    ("KANARIE genau 100 USD", {"auftrag": {"orderAmount": 100}, "shopify": _s(totalPriceSet={"shopMoney": {"amount": "200", "currencyCode": "CHF"}}),
                              "order/saveGenerateParentOrder": {"result": 0, "payId": PAY, "orderMoney": 100}}, 1, "✅"),
    ("KANARIE Tagessumme genau 250, Handzahlung + Ledger je Auftrag nur einmal", {"weitere": [_an("LX1060", "SD7", 234.97, bezahlt=HEUTE)],
        "ledger": _z("zahle", sd="SD7", lx="LX1060", betrag="234.97") + _z("bezahlt", sd="SD7", lx="LX1060", betrag="234.97")}, 1, "✅"),
    ("KANARIE gestern bezahlt zählt nicht", {"weitere": [_an("LX1060", "SD7", 249, bezahlt="2026-12-21 23:59:59")]}, 1, "✅"),
    ("KANARIE Marge genau null", {"shopify": _s(totalPriceSet={"shopMoney": {"amount": "12.03", "currencyCode": "CHF"}})}, 1, "✅"),
    # 1 Nummer, Status, Sperrliste, Doppel
    ("1 fremde Nummer LX1070E", {"auftrag": {"orderNum": "LX1070E"}}, 0, "nicht LX<Nummer>"),
    ("1 Connector-Auftrag «#1070» mit Preis wird nie angefasst", {"auftrag": {"orderNum": "#1070"}, "status": "UNPAID"}, 0, "nichts offen"),
    ("1 schon bezahlt (UNSHIPPED)", {"status": "UNSHIPPED"}, 0, "nichts offen"),
    ("1 Sperrliste nach orderId", {"sperre": "1\tSchatten\n"}, 0, "_cj_nicht_bezahlen"),
    ("1 Sperrliste nach SD-Nummer", {"sperre": SD + "\tSchatten\n"}, 0, "_cj_nicht_bezahlen"),
    ("1 zweiter Stamm unbezahlt", {"weitere": [_an("LX1070", "SD999", 15.03, "CREATED")]}, 0, "Doppel"),
    ("1 zweiter Stamm schon bezahlt", {"weitere": [_an("LX1070", "SD999", 15.03, "SHIPPED")]}, 0, "Doppel"),
    ("1 CJ-Teilung SD100-2", {"weitere": [_an("LX1070", "SD100-2", 5, "UNPAID")]}, 0, "geteilt"),
    ("1 CJ-Teilung, zweiter Teil noch ohne Betrag", {"weitere": [_an("LX1070", "SD100-2", None, "UNSHIPPED")]}, 0, "hat den Auftrag geteilt"),
    ("1 bepreister Zwilling «#1070»", {"weitere": [_an("#1070", "DP1", 15.03, "UNSHIPPED")]}, 0, "zweiter bepreister"),
    ("1 bepreister Ersatz «LX1070-2»", {"weitere": [_an("LX1070-2", "SD8", 9, "SHIPPED")]}, 0, "zweiter bepreister"),
    ("1 SD-Nummer fremd", {"auftrag": {"cjOrderId": "DP100"}}, 0, "keine ganze SD-Nummer"),
    ("1 Detail gehört zu anderem Auftrag", {"detail": {"cjOrderCode": "SD555"}}, 0, "Detail gehört nicht"),
    ("1 bepreister Zwilling «1070» ohne Vorsatz", {"weitere": [_an("Order 1070", "DP1", 15.03, "UNPAID")]}, 0, "zweiter bepreister"),
    ("1 bezahlter Zwilling ohne Betrag", {"weitere": [_an("#1070", "DP1", None, "UNSHIPPED", "2026-12-21 08:00:00")]}, 0, "zweiter bepreister"),
    ("1 KANARIE fremde Nummer 10701 ist kein Zwilling", {"weitere": [_an("LX10701", "SD8", 9, "SHIPPED")]}, 1, "✅"),
    ("1 Sperrliste fehlt → nichts zahlen", {"sperre": None}, 0, "fehlt) — bezahlt wird nichts"),
    # 2 Shopify
    ("2 keine Shopify-Bestellung (Ersatzauftrag)", {"shopify": _weg}, 0, "handangelegt"),
    ("2 teilweise erstattet (Status)", {"shopify": _s(displayFinancialStatus="PARTIALLY_REFUNDED")}, 0, "Zahlstatus PARTIALLY_REFUNDED"),
    ("2 nur autorisiert", {"shopify": _s(displayFinancialStatus="AUTHORIZED")}, 0, "Zahlstatus AUTHORIZED"),
    ("2 PAID, aber Erstattungsbetrag > 0", {"shopify": _s(totalRefundedSet={"shopMoney": {"amount": "5.0"}})}, 0, "erstattet"),
    ("2 storniert", {"shopify": _s(cancelledAt="2026-12-22T11:00:00Z")}, 0, "storniert"),
    ("2 Testbestellung", {"shopify": _s(test=True)}, 0, "Testbestellung"),
    ("2 schon erfüllt", {"shopify": _s(displayFulfillmentStatus="FULFILLED")}, 0, "Versandstatus FULFILLED"),
    ("2 Risiko HIGH", {"shopify": _s(risk={"recommendation": "INVESTIGATE", "assessments": [{"riskLevel": "LOW"}, {"riskLevel": "HIGH"}]})}, 0, "Risiko HOCH"),
    ("2 Risiko-Empfehlung CANCEL", {"shopify": _s(risk={"recommendation": "CANCEL", "assessments": []})}, 0, "Risiko HOCH"),
    ("2 Risiko noch in Prüfung", {"shopify": _s(risk={"recommendation": "NONE", "assessments": [{"riskLevel": "PENDING"}]})}, 0, "prüft das Risiko noch"),
    ("2 Risiko nicht lesbar", {"shopify": _s(risk=None)}, 0, "Risiko nicht lesbar"),
    ("2 Land DE nicht freigegeben", {"detail": {"shippingCountryCode": "DE"}, "shopify": _s(shippingAddress={"countryCodeV2": "DE"})}, 0, "Lieferland DE"),
    ("2 Land IT", {"detail": {"shippingCountryCode": "IT"}, "shopify": _s(shippingAddress={"countryCodeV2": "IT"})}, 0, "Lieferland IT nicht"),
    ("2 wird während des Laufs erstattet", {"shopify_vor_zahlung": _s(displayFinancialStatus="REFUNDED")}, 0, "Zahlstatus REFUNDED"),
    ("2 wird während des Laufs storniert", {"shopify_vor_zahlung": _s(cancelledAt="2026-12-22T12:00:00Z")}, 0, "storniert"),
    # 3 Positionen, Land, Sandbox
    ("3 Menge falsch", {"detail": {"productList": [{"vid": "V001", "quantity": 1}, {"vid": "V002", "quantity": 1}]}}, 0, "passen nicht"),
    ("3 Variante falsch", {"detail": {"productList": [{"vid": "V009", "quantity": 1}, {"vid": "V002", "quantity": 2}]}}, 0, "passen nicht"),
    ("3 Artikel fehlt bei CJ", {"detail": {"productList": [{"vid": "V001", "quantity": 1}]}}, 0, "passen nicht"),
    ("3 Artikel zu viel bei CJ", {"detail": {"productList": [{"vid": "V001", "quantity": 1}, {"vid": "V002", "quantity": 2}, {"vid": "V3", "quantity": 1}]}}, 0, "passen nicht"),
    ("3 nichts mehr bestellt, CJ leer", {"detail": {"productList": []}, "shopify": lambda s: _li()(dict(s, lineItems={"pageInfo": {"hasNextPage": False},
        "nodes": [dict(s["lineItems"]["nodes"][0])]})) and dict(s, lineItems={"pageInfo": {"hasNextPage": False}, "nodes": []})}, 0, "passen nicht"),
    ("3 mehr als 50 Positionen", {"shopify": _seite}, 0, "50 Positionen"),
    ("3 gemischte Bestellung", {"shopify": _li(sku="fortura-1")}, 0, "gemischte Bestellung"),
    ("3 Zuordnung scheitert", {"cj": {"code": 1602002}}, 0, "Zuordnung"),
    ("3 CJ-Punkte leer → wartet, nicht «gesperrt»", {"cj": {"code": 16900500}}, 0, "wartet: LX1070 (Zuordnung"),
    ("3 Lieferland verschieden", {"detail": {"shippingCountryCode": "LI"}}, 0, "Lieferland bei CJ"),
    ("3 Sandbox", {"detail": {"isSandbox": 1}}, 0, "Sandbox"),
    # 4 Betrag
    ("4 orderMoney 1 Rappen mehr", {"order/saveGenerateParentOrder": {"result": 0, "payId": PAY, "orderMoney": 15.04}}, 0, "statt USD 15.03"),
    ("4 orderMoney fehlt", {"order/saveGenerateParentOrder": {"result": 0, "payId": PAY}}, 0, "statt USD 15.03"),
    ("4 kein Betrag", {"detail": {"orderAmount": None}}, 0, "kein Betrag"),
    ("4 über 100 USD", {"auftrag": {"orderAmount": 100.01}, "shopify": _s(totalPriceSet={"shopMoney": {"amount": "200", "currencyCode": "CHF"}}),
                       "order/saveGenerateParentOrder": {"result": 0, "payId": PAY, "orderMoney": 100.01}}, 0, "Grenze von USD 100"),
    ("4 Schalterdatei kann die 5000 nicht anheben", {"schalter": dict(SCHALT, max_auftrag_usd=99999, max_tag_usd=99999), "auftrag": {"orderAmount": 5000.01}, "guthaben": "9000",
        "shopify": _s(totalPriceSet={"shopMoney": {"amount": "9000", "currencyCode": "CHF"}}), "order/saveGenerateParentOrder": {"result": 0, "payId": PAY, "orderMoney": 5000.01}},
     0, "Grenze von USD 5000"),
    ("4 grosser Auftrag wird bezahlt (Betreiber: alles abbuchen)", {"schalter": dict(SCHALT, max_auftrag_usd=5000, max_tag_usd=5000), "auftrag": {"orderAmount": 279.9}, "guthaben": "2290.7",
        "shopify": _s(totalPriceSet={"shopMoney": {"amount": "349.9", "currencyCode": "CHF"}}), "order/saveGenerateParentOrder": {"result": 0, "payId": PAY, "orderMoney": 279.9}},
     1, "bezahlt"),
    ("4 Schalterdatei senkt die Grenze", {"schalter": dict(SCHALT, max_auftrag_usd=10)}, 0, "Grenze von USD 10"),
    ("4 Tagesgrenze: heute von Hand bezahlt (CJ-Liste)", {"weitere": [_an("LX1060", "SD7", 234.98, bezahlt=HEUTE)]}, 0, "Tagesgrenze"),
    ("4 Tagesgrenze: Ledger", {"ledger": _z("zahle", sd="SD7", lx="LX1060", betrag="234.98")}, 0, "Tagesgrenze"),
    ("4 Schalterdatei kann die 5000 je Tag nicht anheben", {"schalter": dict(SCHALT, max_tag_usd=99999), "weitere": [_an("LX1060", "SD7", 4984.98, bezahlt=HEUTE)]}, 0, "Tagesgrenze USD 5000"),
    ("4 heute bezahlt ohne Betrag", {"weitere": [_an("#1060", "DP7", None, bezahlt=HEUTE)]}, 0, "Tagessumme unklar"),
    ("4 Guthaben reicht nicht", {"guthaben": "15.02"}, 0, "Guthaben reicht nicht"),
    ("4 Marge negativ", {"shopify": _s(totalPriceSet={"shopMoney": {"amount": "12.02", "currencyCode": "CHF"}})}, 0, "Marge negativ"),
    ("4 fremde Währung", {"shopify": _s(totalPriceSet={"shopMoney": {"amount": "99", "currencyCode": "EUR"}})}, 0, "nicht in CHF"),
    # 5 Alter, Personalisierung
    ("5 4 min alt", {"auftrag": {"createDate": "2026-12-22 11:55:30"}}, 0, "jünger als 5 min"),
    ("5 Anlagezeit unlesbar", {"auftrag": {"createDate": None}}, 0, "Anlagezeit"),
    ("5 Kundenwunsch eingegeben", {"shopify": _li(customAttributes=[{"key": "Name"}])}, 0, "Wunsch eingegeben"),
    ("5 Sperr-Tag Personalisierung", {"shopify": _li(product={"handle": "h", "tags": ["personalisierung-ohne-upload-0312"], "options": []})}, 0, "Sperr-Tag"),
    ("5 Titel verspricht Gravur", {"shopify": _li(title="Personalisiertes Armband mit Namen")}, 0, "verspricht Personalisierung"),
    # 6 nie doppelt
    ("6 laut Ledger bezahlt, CJ hinkt", {"status": "UNPAID", "ledger": _z("zahle") + _z("bezahlt")}, 0, "laut Ledger schon bezahlt"),
    ("6 Ledger bezahlt unter anderer SD derselben LX", {"ledger": _z("bezahlt", sd="SD50")}, 0, "laut Ledger schon bezahlt"),
    ("6 Antwort verloren, Status UNPAID → unklar, KEIN zweiter Aufruf", {"zahl_antwort": {"code": "unklar"}, "bucht": False}, 1, "⚠️ unklar: LX1070"),
    ("6 Antwort verloren, aber gebucht → bezahlt", {"zahl_antwort": {"code": "unklar"}}, 1, "✅ bezahlt"),
    ("6 Status nach dem Zahlen nicht lesbar → unklar", {"detail_weg": True}, 1, "⚠️ unklar"),
    ("6 KANARIE zweiter Versuch mit derselben payId", dict(UNP, ledger=_z("zahle") + _z("unklar", notiz="code=unklar status=UNPAID")), 1, "✅ bezahlt"),
    ("6 zweiter Versuch zu früh", dict(UNP, ledger=_z("zahle", "2026-12-22T11:57:00Z")), 0, "gerade erst"),
    ("6 kein dritter Versuch", dict(UNP, ledger=_z("zahle", "2026-12-22T11:00:00Z") + _z("zahle")), 0, "zwei Zahlversuche"),
    ("6 erster Versuch meldete Code 200 → nie wiederholen", dict(UNP, ledger=_z("zahle") + _z("unklar", notiz="code=200 status=UNPAID")), 0, "meldete Erfolg"),
    ("6 Abbuchung in der Buchungsliste → nie wiederholen", dict(UNP, abgebucht=True, ledger=_z("zahle")), 0, "Buchungsliste"),
    ("6 payId abgelaufen", dict(UNP, ledger=_z("zahle", "2026-12-21T12:30:00Z")), 0, "abgelaufen"),
    ("6 anderer Zahlauftrag als beim ersten Versuch", dict(UNP, ledger=_z("zahle", ship="CJ999")), 0, "passt nicht mehr"),
    ("6 Betrag anders als beim ersten Versuch", dict(UNP, ledger=_z("zahle", betrag="14.00")), 0, "passt nicht mehr"),
    ("6 nach Zahlversuch wieder im Warenkorb", {"status": "IN_CART", "ledger": _z("zahle")}, 0, "passt nicht mehr"),
    ("6 Lauf starb nach «zahle», CJ zeigt bezahlt → Ledger abschliessen", {"status": "UNSHIPPED", "ledger": _z("zahle")}, 0, "✅ bezahlt: LX1070"),
    ("6 Betrag ändert sich vor dem Zahlen", {"detail_vor_zahlung": {"orderAmount": 20}}, 0, "vor dem Zahlen geändert"),
    ("6 Ledger fehlt → nichts zahlen", {"ledger": None}, 0, "AUSNAHME"),
    ("6 Ledger ohne Kopf → nichts zahlen", {"ledger_roh": ""}, 0, "AUSNAHME"),
    ("6 Ledger-Zeile kaputt → nichts zahlen", {"ledger": "2026-12-22T11:55:00Z\tLX1070\n"}, 0, "AUSNAHME"),
    ("6 Ledger nach Neustart leer, UNPAID, aber schon gebucht → nie zahlen", dict(UNP, abgebucht=True), 0, "Buchungsliste"),
    ("6 Buchungsliste nicht lesbar → nicht zahlen", dict(UNP, abgebucht="weg"), 0, "wartet: LX1070 (nicht prüfbar"),
    ("6 anderer Rechner war zwischen Erzeugen und Zahlen schneller", {"anderer_schneller": True}, 0, "vor dem Zahlen geändert"),
    ("6 zwei Ledger-Zeilen verklebt → nichts zahlen", {"ledger": _z("zahle").rstrip("\n") + _z("zahle")}, 0, "AUSNAHME"),
    ("6 Drosselcode beim Zahlen → unklar, KEIN zweiter Aufruf", {"zahl_antwort": {"code": 1600200}, "bucht": False}, 1, "⚠️ unklar: LX1070"),
    ("6 Guthabenfehler beim Zahlen → unklar", {"zahl_antwort": {"code": 1604000}, "bucht": False}, 1, "⚠️ unklar: LX1070"),
    # 7 abgefangen
    ("7 addCart abgefangen", {"order/addCart": {"addSuccessOrders": [SD], "interceptOrders": ABFANG}}, 0, "abgefangen (35"),
    ("7 addCart nennt den Auftrag nicht", {"order/addCart": {"addSuccessOrders": []}}, 0, "nicht im Warenkorb"),
    ("7 Confirm result 1", {"order/addCartConfirm": {"result": 1, "shipmentsId": SHIP}}, 0, "addCartConfirm: result 1"),
    ("7 Confirm result 0 mit Abfang", {"order/addCartConfirm": {"result": 0, "shipmentsId": SHIP, "interceptOrders": ABFANG}}, 0, "abgefangen"),
    ("7 Confirm ohne Zahlungsnummer", {"order/addCartConfirm": {"result": 0, "shipmentsId": None}}, 0, "keine CJ-Zahlungsnummer"),
    ("7 Zahlung result 2", {"order/saveGenerateParentOrder": {"result": 2, "payId": PAY, "orderMoney": 15.03}}, 0, "result 2"),
    ("7 Zahlung nur Warnung (unMatchOrderCodes)", {"order/saveGenerateParentOrder": {"result": 0, "payId": PAY, "orderMoney": 15.03, "unMatchOrderCodes": [SD]}}, 0, "abgefangen"),
    ("7 dreimal result 9", {"order/saveGenerateParentOrder": [{"result": 9}, {"result": 9}, {"result": 9}, None]}, 0, "result 9"),
    ("7 ohne payId", {"order/saveGenerateParentOrder": {"result": 0, "payId": None, "orderMoney": 15.03}}, 0, "result 0"),
    ("7 fremder Auftrag in derselben Zahlung", {"order/saveGenerateParentOrder": {"result": 0, "payId": PAY, "orderMoney": 15.03, "successOrders": [SD, "SD77"]}}, 0, "andere Aufträge"),
    ("7 CJ beschäftigt (1006) → wartet", {"order/addCart": {"code": 1006}}, 0, "wartet: LX1070 (addCart: CJ-Code 1006"),
    ("7 Fehlercode 7003 → gesperrt", {"order/saveGenerateParentOrder": {"code": 7003}}, 0, "⚠️ nicht automatisch"),
    # 8 Schalter
    ("8 Not-Aus-Datei", {"not_aus": True}, 0, "Not-Aus-Datei"),
    ("8 Not-Aus während des Laufs", {"aus_nach": "order/saveGenerateParentOrder"}, 0, "während des Laufs abgeschaltet"),
    ("8 Schalterdatei fehlt", {"schalter": None}, 0, "fehlt oder unlesbar"),
    ("8 Schalterdatei kaputt", {"schalter": "{kaputt"}, 0, "fehlt oder unlesbar"),
    ("8 aktiv false", {"schalter": dict(SCHALT, aktiv=False)}, 0, "nicht true"),
    ("8 aktiv «ja» (Text) ist nicht true", {"schalter": dict(SCHALT, aktiv="ja")}, 0, "nicht true"),
    ("8 Grenze null", {"schalter": dict(SCHALT, max_tag_usd=0)}, 0, "unbrauchbar"),
    ("8 Trockenlauf", {"scharf": False}, 0, "[Trockenlauf]"),
    ("8 anderer Rechner meldet nur", {"rechner": False}, 0, "meldet nur"),
]


def fall(m, e, x):
    """→ (Welt, Zeile, Ledger-Text nachher)"""
    td = tempfile.mkdtemp(prefix="cjauto_")
    import cj_zahlung_offen as cz
    alt = cz.SPERRE
    try:
        m.SCHALTER, m.NOT_AUS, m.LEDGER, m.STAND = (os.path.join(td, n) for n in ("s.json", "aus", "l.tsv", "stand.json"))
        cz.SPERRE = os.path.join(td, "sperre")
        if x.get("sperre", "") is not None:
            open(cz.SPERRE, "w").write(x.get("sperre", ""))
        s = x.get("schalter", SCHALT)
        if s is not None:
            open(m.SCHALTER, "w").write(s if isinstance(s, str) else json.dumps(s))
        if x.get("not_aus"):
            open(m.NOT_AUS, "w").close()
        roh = x.get("ledger_roh", None if x.get("ledger", "") is None else KOPF + x.get("ledger", ""))
        if roh is not None:
            open(m.LEDGER, "w").write(roh)
        e.CJANTWORT = x.get("cj")
        w = Welt(m, e, copy.deepcopy({k: v for k, v in x.items() if k != "shopify"}) | ({"shopify": x["shopify"]} if "shopify" in x else {}))
        try:
            z = m.lauf(w, x.get("scharf", True), x.get("rechner", True))
        except Exception as ex:  # noqa: BLE001
            z = f"AUSNAHME {type(ex).__name__}: {ex}"
        led = open(m.LEDGER).read() if os.path.exists(m.LEDGER) else ""
        w.stand = json.load(open(m.STAND)) if os.path.exists(m.STAND) else None
        return w, z, led
    finally:
        cz.SPERRE = alt
        shutil.rmtree(td, ignore_errors=True)


def pruefen(m, e, laut=True):
    """→ Anzahl Fehler"""
    n = 0

    def ok(bed, name, info=""):
        nonlocal n
        n += not bed
        if not bed and not laut:
            raise Rot(name)                               # Mutationsprobe: der erste Fehler genuegt
        if laut:
            print(f"  {'OK  ' if bed else 'FEHL'} {name}{'' if bed else ' → ' + str(info)[:400]}")
    namen = {}
    for name, x, soll_n, text in FAELLE:
        w, z, led = fall(m, e, x)
        namen[name] = (w, z, led)
        g = w.gezahlt()
        gut = len(g) == soll_n and text in z and all(b == {"shipmentOrderId": SHIP, "payId": PAY} for b in g)
        if soll_n:                                        # «zahle» muss VOR dem Aufruf auf der Platte stehen
            neu = w.ledger_beim_zahlen[len(KOPF + x.get("ledger", "")):]
            gut = gut and neu.count("\tzahle\t") == 1 and SD in neu and "bezahlt" not in neu
        if not x.get("scharf", True) or not x.get("rechner", True):
            gut = gut and not w.posts and not w.pushes and w.stand is None
        ok(gut, name, (z, [p for p, _ in w.posts]))
    w, z, led = namen["KANARIE CREATED → vier Aufrufe, bezahlt"]
    ok([p for p, _ in w.posts] == ALLE4, "Reihenfolge der vier Aufrufe", w.posts)
    ok(led.count("\tzahle\t") == 1 and led.count("\tbezahlt\tUNSHIPPED") == 1, "Ledger: zahle + bezahlt", led)
    ok(len(w.pushes) == 1 and w.pushes[0][1] == "✅ LX1070 automatisch bezahlt · $15.03" and "klick" not in w.pushes[0][3], "Push nach Erfolg, ohne Zahllink", w.pushes)
    w, z, led = namen["KANARIE IN_CART → ab addCartConfirm"]
    ok([p for p, _ in w.posts] == ALLE4[1:], "IN_CART überspringt addCart", w.posts)
    w, z, led = namen["KANARIE UNPAID → nur Zahlung erzeugen + zahlen"]
    ok([p for p, _ in w.posts] == ALLE4[2:], "UNPAID überspringt addCart/Confirm", w.posts)
    w, z, led = namen["6 KANARIE zweiter Versuch mit derselben payId"]
    ok([p for p, _ in w.posts] == ALLE4[3:], "zweiter Versuch erzeugt keine neue Zahlung", w.posts)
    w, z, led = namen["6 Antwort verloren, Status UNPAID → unklar, KEIN zweiter Aufruf"]
    ok("\tunklar\tcode=unklar status=UNPAID" in led and len(w.pushes) == 1 and "unklar" in w.pushes[0][1], "unklar: Ledger + Warn-Push", (led, w.pushes))
    w, z, led = namen["6 Lauf starb nach «zahle», CJ zeigt bezahlt → Ledger abschliessen"]
    ok(led.count("\tbezahlt\tnachgelesen") == 1 and len(w.pushes) == 1, "Nachlesen schliesst das Ledger und meldet einmal", (led, w.pushes))
    # zwei Auftraege in einem Lauf: Guthaben und Tagesgrenze zaehlen den ersten mit
    zwei = {"weitere": [dict(_an("LX1071", "SD101", 15.03, "CREATED"), orderId="2")]}
    w, z, led = fall(m, e, dict(zwei))
    ok("LX1070 $15.03" in z and "LX1071" in z and len(w.gezahlt()) == 1, "zweiter Auftrag ohne Shopify-Bestellung blockiert den ersten nicht", z)
    # Rechnerwahl
    cl = {"CLAUDE_CODE_REMOTE": "true"}
    for host, umg, zweig, soll in (("vm", cl, m.ZWEIG, True), ("ubuntu-4gb-nbg1-1", cl, m.ZWEIG, False), ("vm", dict(cl, CJ_AUTOZAHLUNG="0"), m.ZWEIG, False),
                                   ("vm", dict(cl, GITHUB_ACTIONS="true"), m.ZWEIG, False), ("vm", dict(cl, CI="1"), m.ZWEIG, False),
                                   ("ubuntu-4gb-nbg1-1", dict(cl, CJ_AUTOZAHLUNG="1"), m.ZWEIG, False), ("neuer-server", {}, m.ZWEIG, False),
                                   ("vm", cl, "main", False), ("vm", cl, "", False)):
        ok(m.rechner_zahlt(host, umg, zweig) is soll, f"rechner_zahlt({host}, {umg}, {zweig}) → {soll}")
    chaos(m, e, ok)
    sperre_pruefen(m, ok)
    # Auskunft fuer Zahlungswache und Engine
    td = tempfile.mkdtemp(prefix="cjauto_")
    try:
        m.SCHALTER, m.NOT_AUS, m.STAND, m.LEDGER = (os.path.join(td, k) for k in ("s.json", "aus", "stand.json", "l.tsv"))
        open(m.LEDGER, "w").write((KOPF + _z("zahle")).rstrip("\n"))
        m.ledger_schreiben(T0, "LX1070", SD, SHIP, PAY, Decimal("15.03"), "bezahlt")
        ok([x["schritt"] for x in m.ledger_lesen()] == ["zahle", "bezahlt"], "Ledger ohne Zeilenende: neue Zeile verklebt nicht")
        ok(m.auskunft("1", 15, 1)[0] is False and not m.automatik_fuer(15), "Auskunft: ohne Schalterdatei Betreiber")
        json.dump(SCHALT, open(m.SCHALTER, "w"))
        ok(m.auskunft("1", 15, 10, 1000) == (True, ""), "Auskunft: frisch, innerhalb der Grenzen → automatisch")
        a, g = m.auskunft("1", 15, 10, 1000, "LX1070")
        ok(not a and bool(m.NICHT_ZAHLEN.search(g)) and m.auskunft("1", 15, 10, 1000, "LX1071")[0], "Auskunft: Zahlversuch im Ledger → auch der Betreiber zahlt nicht", g)
        ok(not m.NICHT_ZAHLEN.search(m.auskunft("1", 15, 61, 1000)[1]) and not m.NICHT_ZAHLEN.search(m.auskunft("1", 101, 1, 1000)[1]), "Auskunft: normale Gründe behalten den Zahllink")
        ok(m.auskunft("1", 100.01, 10, 1000)[0] is False and not m.automatik_fuer(100.01) and m.automatik_fuer(100), "Auskunft: über 100 USD → Betreiber")
        ok(m.auskunft("1", 15, 61, 1000)[0] is False and m.auskunft("1", 15, None, 1000)[0] is False, "Auskunft: nach 60 min oder Alter unbekannt → Betreiber")
        json.dump({"zeit": 1000, "auftraege": {"1": {"lx": "LX1", "art": "gesperrt", "grund": "Risiko"}}}, open(m.STAND, "w"))
        ok(m.auskunft("1", 15, 10, 1010) == (False, "Risiko"), "Auskunft: gesperrt → Betreiber mit Grund")
        ok(m.auskunft("1", 15, 10, 1000 + 46 * 60) == (True, ""), "Auskunft: alter Stand zählt nicht")
        open(m.NOT_AUS, "w").close()
        ok(m.auskunft("1", 15, 10, 1000)[0] is False and not m.automatik_fuer(15), "Auskunft: Not-Aus → Betreiber")
    finally:
        shutil.rmtree(td, ignore_errors=True)
    echt_pruefen(m, ok)      # zaehlt ueber ok() in n — «return n + …» haette n VOR dem Aufruf gelesen
    return n


class Rot(Exception):
    pass


class Absturz(BaseException):
    pass


class Chaos(Welt):
    """Boshaftes CJ: bucht bei JEDEM payBalanceV2 ohne Rueckfrage, zeigt den bezahlten Status auf Wunsch NIE. Stirbt vor/nach dem k-ten Aussenschritt."""
    def __init__(self, m, e, x, k):
        super().__init__(m, e, x)
        self.k, self.n, self.buchungen = k, 0, 0

    def tick(self):
        self.n += 1
        if self.n == self.k:
            raise Absturz()

    def post(self, pfad, body):
        self.tick()
        if pfad == "pay/payBalanceV2" and self.x["bucht_wirklich"]:
            self.buchungen += 1
        r = super().post(pfad, body)
        self.tick()
        return r

    def detail(self, oid):
        self.tick()
        return super().detail(oid)

    def shopify(self, nr):
        self.tick()
        return super().shopify(nr)

    def push(self, *a, **kw):
        self.tick()
        super().push(*a, **kw)

    def abgebucht(self, ship, seit):
        self.tick()
        return self.buchungen > 0


def chaos(m, e, ok):
    """Absturz an jeder Stelle × Status haengt × Antwort weg × Ledger nach dem Neustart zurueckgesetzt, danach 5 weitere Laeufe: hoechstens EINE Buchung."""
    import cj_zahlung_offen as cz
    td, alt, alt_schreiben = tempfile.mkdtemp(prefix="cjchaos_"), cz.SPERRE, m.ledger_schreiben
    schlecht, offen, laeufe = [], [], 0
    try:
        m.SCHALTER, m.NOT_AUS, m.LEDGER, m.STAND, cz.SPERRE = (os.path.join(td, n) for n in ("s.json", "aus", "l.tsv", "stand.json", "sperre"))
        json.dump(SCHALT, open(m.SCHALTER, "w"))
        open(cz.SPERRE, "w").close()
        for haengt in (False, True):
            for antw in ({"code": 200, "data": SHIP}, {"code": "unklar"}):
                for zurueck in (False, True):
                    for k in range(1, 40):
                        open(m.LEDGER, "w").write(KOPF)
                        w = Chaos(m, e, {"bucht": not haengt, "bucht_wirklich": True, "zahl_antwort": antw}, k)

                        def schreiben(*a, **kw):
                            w.tick()
                            alt_schreiben(*a, **kw)
                            w.tick()
                        m.ledger_schreiben = schreiben
                        for lauf in range(6):
                            laeufe += 1
                            try:
                                m.lauf(w, True, True)
                            except Absturz:
                                pass
                            except Exception:  # noqa: BLE001 — main() faengt das ebenso
                                pass
                            w.t += dt.timedelta(minutes=6)
                            if zurueck:                       # alter Schnappschuss: alle Zahl-Zeilen weg
                                open(m.LEDGER, "w").write(KOPF)
                        if w.k > w.n:                         # k liegt hinter dem letzten Schritt: alle Stellen geprueft
                            break
                        if w.buchungen > 1:
                            schlecht.append((haengt, antw["code"], zurueck, k, w.buchungen))
                        if not haengt and w.buchungen != 1:
                            offen.append((antw["code"], zurueck, k))
        ok(not schlecht, f"CHAOS: {laeufe} Läufe mit Absturz/Neustart/altem Ledger → nie zwei Buchungen", schlecht[:5])
        ok(not offen, "CHAOS: nach dem Absturz wird der Auftrag trotzdem genau einmal bezahlt", offen[:5])
        # Zeitueberschreitung OHNE Buchung: hoechstens zwei Aufrufe, beide mit derselben payId, dann Schluss
        open(m.LEDGER, "w").write(KOPF)
        w = Chaos(m, e, {"bucht": False, "bucht_wirklich": False, "zahl_antwort": {"code": "unklar"}}, 0)
        m.ledger_schreiben = alt_schreiben
        for lauf in range(8):
            z = m.lauf(w, True, True)
            w.t += dt.timedelta(minutes=6)
        ok(len(w.gezahlt()) == 2 and w.gezahlt()[0] == w.gezahlt()[1] and "zwei Zahlversuche" in z, "CHAOS: Zeitüberschreitung ohne Buchung → genau 2 Versuche, gleiche payId", (len(w.gezahlt()), z))
    finally:
        cz.SPERRE, m.ledger_schreiben = alt, alt_schreiben
        shutil.rmtree(td, ignore_errors=True)


def sperre_pruefen(m, ok):
    """main(): haelt ein anderer Prozess die Sperre, wird CJ gar nicht erst angefasst; die Sperre liegt ueber dem ganzen Lauf."""
    import fcntl
    td, gerufen = tempfile.mkdtemp(prefix="cjlock_"), []
    alt = m.SPERRDATEI, m.Echt, m.lauf
    try:
        m.SPERRDATEI = os.path.join(td, "l")
        m.Echt = lambda: None

        def lauf(*a):
            with open(m.SPERRDATEI, "a") as f:
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    gerufen.append("ohne Sperre")
                except OSError:
                    gerufen.append("mit Sperre")
            return ""
        m.lauf = lauf
        with contextlib.redirect_stdout(io.StringIO()):
            m.main()
            with open(m.SPERRDATEI, "a") as f:
                fcntl.flock(f, fcntl.LOCK_EX)
                m.main()
        ok(gerufen == ["mit Sperre"], "zwei Prozesse gleichzeitig: nur einer läuft", gerufen)
    finally:
        m.SPERRDATEI, m.Echt, m.lauf = alt
        shutil.rmtree(td, ignore_errors=True)


def echt_pruefen(m, ok):
    """Echt.post/liste/abgebucht mit gespieltem urlopen: genau EIN Aufruf, unvollstaendige Liste wirft. Fehler zaehlt ok() selbst."""
    import cj_takt
    alt_takt, alt_open = cj_takt.takt, m.urllib.request.urlopen
    w = object.__new__(m.Echt)
    w._tok, w._eng, rufe = "x", None, []
    antw = {}

    class R(io.BytesIO):
        pass

    def urlopen(req, timeout=0):
        rufe.append(req.full_url)
        if antw["roh"] is None:
            raise TimeoutError()
        return R(antw["roh"])
    try:
        cj_takt.takt = lambda: None
        m.urllib.request.urlopen = urlopen
        for roh, soll in ((None, "unklar"), (b"<html>", "unklar"), (b"[]", "unklar"), (b'{"code":1600200}', 1600200), (b'{"code":200}', 200)):
            rufe.clear()
            antw["roh"] = roh
            ok(w.post("pay/payBalanceV2", {})["code"] == soll and len(rufe) == 1, f"post(): Antwort {roh} → {soll}, genau 1 Aufruf")
        for l, total, ship, soll in (([{"cjOrderId": SHIP, "status": "1"}], 1, SHIP, True), ([{"cjOrderId": SHIP, "status": "2"}], 1, SHIP, False),
                                     ([{"cjOrderId": "CJ9", "status": "1"}], 1, SHIP, False), ([], 5, SHIP, "wirft")):
            antw["roh"] = json.dumps({"code": 200, "data": {"total": total, "list": l}}).encode()
            try:
                r = w.abgebucht(ship, "2026-12-22T11:00:00Z")
            except RuntimeError:
                r = "wirft"
            ok(r == soll, f"abgebucht(): {l} von {total} → {soll}")
        for seiten, total, soll in (([[{"orderId": i} for i in range(100)], [{"orderId": 100}]], 101, 101), ([[{"orderId": 1}]], 2, "wirft"), ([[]], 0, "wirft")):
            s = list(seiten)
            w.lesen = lambda pfad: {"total": total, "list": s.pop(0)}
            try:
                r = len(w.liste())
            except RuntimeError:
                r = "wirft"
            ok(r == soll, f"liste(): {total} gemeldet → {soll}")
    finally:
        cj_takt.takt, m.urllib.request.urlopen = alt_takt, alt_open


def _vorbereiten():
    socket.socket.connect = _netz
    socket.create_connection = _netz
    os.environ["LUXE_KEIN_PUSH"] = "1"
    os.chdir(os.path.dirname(HIER))
    e = engine()
    e.subprocess = types.SimpleNamespace(run=_netz)
    return e


def selbsttest():
    e = _vorbereiten()
    n = pruefen(modul(open(QUELLE, encoding="utf-8").read()), e)
    print("SELBSTTEST", "OK" if not n else f"FEHLER ({n})")
    return 1 if n else 0


# jede Schutzbedingung einzeln ausgebaut (Text → Ersatz); «True or/False and» laesst die Zeile stehen
def mutanten(q):
    out = []
    for i, z in enumerate(q.splitlines()):               # 1. jedes `if …:` direkt vor einem raise Stopp → nie
        zeilen = q.splitlines()
        if re.match(r"\s+(if|elif) .*:$", z) and i + 1 < len(zeilen) and re.match(r"\s+raise Stopp\(", zeilen[i + 1]):
            neu = list(zeilen)
            neu[i] = re.sub(r"^(\s+)(if|elif) (.*):$", r"\1\2 False and (\3):", z)
            out.append((f"Z{i + 1} {z.strip()[:90]}", "\n".join(neu)))
    for name, a, b in (
            ("Not-Aus zählt nicht", "if os.path.lexists(NOT_AUS):", "if False:"),
            ("unbekannter Rechner zahlt", 'if u.get("CLAUDE_CODE_REMOTE") != "true":', "if False:"),
            ("fremder Zweig zahlt", "!= ZWEIG:", "== '-':"),
            ("Sperre ohne Wirkung", "fcntl.flock(sp, fcntl.LOCK_EX | fcntl.LOCK_NB)", "pass"),
            ("Bestellstand vor dem Zahlen nicht neu gelesen", "    pruefe_bestellstand(w.shopify(num[2:]))\n", ""),
            ("Sperrliste fehlt egal", "if not os.path.exists(cz.SPERRE):", "if False:"),
            ("Ledger verklebt", '("" if roh.endswith("\\n") else "\\n") + ', ""),
            ("überlange Ledger-Zeile geduldet", "if not 7 <= len(f) <= 8 or", "if len(f) < 7 or"),
            ("Handzahlung trotz Zahlversuch", "if lx and offener_versuch(lx):", "if False:"),
            ("bezahlter Zwilling ohne Betrag egal", ' or x.get("paymentDate"))', ")"),
            ("aktiv nur «wahr»", "if aktiv is not True:", "if not aktiv:"),
            ("Deckel Auftrag anhebbar", "min(a, DECKEL_AUFTRAG)", "a"),
            ("Deckel Tag anhebbar", "min(t, DECKEL_TAG)", "t"),
            ("Server zahlt auch", 'return not (host if host is not None else socket.gethostname()).startswith("ubuntu-4gb-")', "return True"),
            ("Rechnerwahl ignoriert", "scharf = scharf and zahlrechner", "pass"),
            ("Trockenlauf zahlt", "        if not scharf:\n            return b\n", ""),
            ("Ledger «zahle» nach dem Aufruf", '    ledger_schreiben(w.jetzt(), num, sd, ship, pay, b, "zahle", f"Versuch {versuch}")\n', ""),
            ("Ledger ohne Kopf erlaubt", 'raise ValueError("Ledger ohne Kopfzeile")', "pass"),
            ("kaputte Ledger-Zeile übersprungen", 'raise ValueError("Ledger-Zeile unlesbar")', "continue"),
            ("abgebucht nur nach Status 1 egal", 'str(b.get("status")) not in ("2", "4")', "True"),
            ("Liste unvollständig egal", "if not alle or len(alle) < total:", "if False:"),
            ("Buchungsliste unvollständig egal", 'if len(l) < int(d["data"]["total"]):', "if False:"),
            ("Sperre nur orderId", ' or sd in sperre', ""),
            ("Doppel: Tote zählen mit", 'if x.get("orderStatus") not in cz.TOT]', "]"),
            ("Zwilling nur mit #", r'(?<!\d){m', '#{m'),
            ("Zwilling nur mit LX", r'(?<!\d){m', 'LX{m'),
            ("Zwilling auch bei längerer Nummer", r'(?!\d)", str', '", str'),
            ("CANCEL-Empfehlung egal", ' or risk["recommendation"] == "CANCEL"', ""),
            ("nur CANCEL zählt", '"HIGH" in stufen or ', ""),
            ("Marge ohne Kurs", "b * Decimal(str(eng.USD_CHF)) >", "b * 0 >"),
            ("Positionen: Menge egal", 'int(p.get("quantity") or 0)', "1"),
            ("Tagessumme ohne CJ-Liste", 'if str(o.get("paymentDate") or "")[:10] == heute:', "if False:"),
            ("Tagessumme ohne Ledger", 'if e["zeit"][:10] == heute:', "if False:"),
            ("Tagessumme zählt doppelt", 's[e["sd"]] = max(s.get(e["sd"], Decimal(0)), e["betrag"])', 's["L" + e["sd"]] = e["betrag"]'),
            ("Abfang nur interceptOrders", ' or d.get("unMatchOrderCodes") or d.get("unMatchProductCodes")', ""),
            ("Abfang ohne interceptOrders", 'd.get("interceptOrders") or d.get("unMatchOrderCodes")', 'd.get("unMatchOrderCodes")'),
            ("Betrag: Auftrag geändert egal", ' or geld(d.get("orderAmount")) != b', ""),
            ("Status nach dem Zahlen nicht gelesen", "if st in BEZAHLT:", "if True:"),
            ("Not-Aus im Lauf egal", "    if grund:\n        raise Stopp(\"wartet\", \"während", "    if False:\n        raise Stopp(\"wartet\", \"während"),
            ("post wiederholt", "            with urllib.request.urlopen(req, timeout=90) as r:", "            urllib.request.urlopen(req, timeout=90)\n            with urllib.request.urlopen(req, timeout=90) as r:"),
            ("Auskunft: gesperrt egal", 'if e and e["art"] in ("gesperrt", "unklar"):', "if False:"),
            ("Auskunft: ewig automatisch", "if alter_min is None or alter_min > AUTO_GEDULD_MIN:", "if False:"),
            ("Nachlesen doppelt", 'if e["sd"] in fertig or ', "if "),
            ("Mindestalter 0", "MIN_ALTER_MIN = 5", "MIN_ALTER_MIN = 0")):
        if q.count(a) < 1:
            out.append((f"MUTANT PASST NICHT MEHR: {name}", None))
        else:
            out.append((name, q.replace(a, b, 1)))
    return out


# gleichwertig: eine zweite, unabhaengige Bedingung faengt denselben Fall (Tiefenstaffelung) — mit Grund, nicht stillschweigend
GLEICHWERTIG = {
    'if o.get("orderStatus") not in ZAHLBAR:': "lauf() waehlt schon nur ZAHLBAR",
    'if d.get("orderStatus") not in ZAHLBAR:': "zahlen()/zahlung_erzeugen() scheitern dann an Status bzw. Zahlungsnummer",
    "if (w.jetzt() - start).total_seconds() > LAUF_MAX_S:": "nur Laufzeit, kein Geldschutz",
    "if not isinstance(d, dict):": "ohne diese Zeile wirft der naechste Zugriff, der Lauf zahlt ebenfalls nicht",
    'if a.get("result") == 3:': "faellt sonst auf result != 0 (gesperrt statt wartet)",
}


def mutation():
    e = _vorbereiten()
    q = open(QUELLE, encoding="utf-8").read()
    try:
        pruefen(modul(q), e, laut=False)
    except Rot as r:
        print(f"MUTATION: Original ist rot ({r}) — zuerst den Selbsttest reparieren")
        return 1
    leben, tot, gleich = [], 0, 0
    for name, text in mutanten(q):
        if any(k in name for k in GLEICHWERTIG):
            gleich += 1
            continue
        rot = False
        if text is not None:
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rot = pruefen(modul(text), e, laut=False) > 0
            except Exception:  # noqa: BLE001 — Absturz = rot
                rot = True
        tot += rot
        if not rot:
            leben.append(name)
    for x in leben:
        print("  LEBT", x)
    print(f"MUTATION: {tot} Mutanten rot, {gleich} gleichwertig (begründet), {len(leben)} überlebt")
    return 1 if leben else 0


if __name__ == "__main__":
    sys.exit(mutation() if "--mutation" in sys.argv else selbsttest())
