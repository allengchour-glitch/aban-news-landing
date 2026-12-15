"""Offline-Gegenproben im normalen Monitorlauf. Keine Stripe-Zugangsdaten nötig."""
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import generate_report as report
import stripe_abgleich as stripe


def liste(eintrag):
    return {"has_more": False, "data": [eintrag]}


def antworten(abo, link):
    sid = abo["stripe_abo"]
    kunde = dict(id="cus_Demo", email=abo["email"], livemode=True)
    preis = dict(id="price_Demo", product="prod_Demo", currency="eur", unit_amount=900, livemode=True,
                 recurring=dict(interval="month", interval_count=1))
    session = dict(mode="subscription", subscription=sid, customer=kunde["id"], status="complete",
                   payment_status="paid", livemode=True, payment_link=dict(url=link, livemode=True),
                   line_items=liste(dict(quantity=1, price=preis.copy())))
    posten = dict(subscription=sid, id="si_Demo", price=preis, quantity=1,
                  current_period_start=100, current_period_end=200)
    details = dict(subscription=sid, subscription_item=posten["id"], proration=False)
    zeile = dict(invoice="in_Demo", parent=dict(subscription_item_details=details), livemode=True,
                 currency="eur", period=dict(start=100, end=200), quantity=1,
                 pricing=dict(price_details=dict(price=preis["id"], product=preis["product"])))
    rechnung = dict(id="in_Demo", status="paid", currency="eur", customer=kunde["id"], livemode=True,
                    amount_paid=900, amount_remaining=0, post_payment_credit_notes_amount=0, lines=liste(zeile),
                    parent=dict(subscription_details=dict(subscription=sid)))
    vertrag = dict(id=sid, customer=kunde, latest_invoice=rechnung, status="active", currency="eur",
                   livemode=True, pause_collection=None, items=liste(posten))
    return liste(session), vertrag


class StripeAbgleichTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.log = stack.enter_context(redirect_stdout(StringIO()))
        stack.enter_context(redirect_stderr(self.log))
        stack.enter_context(patch.dict(report.os.environ, {}, clear=True))
        stack.enter_context(patch.object(stripe.time, "time", return_value=150))
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.abo = dict(id="intern", firma="Testbetrieb", stripe_abo="sub_Muster", email="demo@example.invalid")
        self.datei = self.root / "abos.json"
        self.datei.write_text(json.dumps([self.abo]))
        self.args = ["--datenordner", str(self.root)]
        self.echter_leser = stripe.leser
        self.leser = stack.enter_context(patch.object(stripe, "leser"))
        self.live = stack.enter_context(patch.object(report.live_check, "run_live",
                                                    return_value=dict(live=True, genannt=True, engines=[])))
        self.suche = self.leser.return_value.v1.checkout.sessions.list
        self.abruf = self.leser.return_value.v1.subscriptions.retrieve
        sessions, self.vertrag = antworten(self.abo, stripe.monitor_link())
        self.session = sessions["data"][0]
        self.rechnung = self.vertrag["latest_invoice"]
        self.zeile = self.rechnung["lines"]["data"][0]
        self.suche.return_value.to_dict.return_value = sessions
        self.abruf.return_value.to_dict.return_value = self.vertrag

    def starten(self, modus="berichte"):
        report.main(self.args + ["--stripe", modus])

    def abgelehnt(self):
        with self.assertRaises(SystemExit) as ende:
            self.starten()
        self.assertEqual(ende.exception.code, 2)
        self.live.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [self.datei])

    def test_leseprobe_ohne_ausgabe(self):
        self.starten("pruefen")
        self.suche.assert_called_once_with(params={"subscription": self.abo["stripe_abo"], "limit": 2,
                                                 "expand": ["data.payment_link", "data.line_items"]})
        self.abruf.assert_called_once_with(self.abo["stripe_abo"], params={"expand": ["customer", "latest_invoice"]})
        self.live.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [self.datei])

    def test_fehlender_lesezugang_und_sdk_protokolle(self):
        self.leser.side_effect = self.echter_leser
        self.abgelehnt()
        for modus in ("debug", "info"):
            with patch.dict(report.os.environ, {"STRIPE_LOG": modus}):
                with self.assertRaisesRegex(ValueError, "Protokollierung"):
                    self.echter_leser()
        self.suche.assert_not_called()

    def test_link_muss_eindeutig_sein(self):
        config = Path(stripe.KONFIG).read_text()
        for inhalt in ("", config + "\n" + config):
            with patch.object(stripe, "KONFIG") as quelle:
                quelle.read_text.return_value = inhalt
                self.abgelehnt()
        self.leser.assert_not_called()

    def test_keine_stille_uebernahme_im_manuellen_modus(self):
        for extra in ({"stripe_abo": "sub_Muster"}, {"livemode": False},
                      {"paid": True, "status": "active", "product": "Fremdprodukt", "currency": "chf"}):
            with self.subTest(extra=extra):
                self.datei.write_text(json.dumps([dict(id="intern", firma="Testbetrieb", **extra)]))
                with self.assertRaises(SystemExit):
                    report.main(self.args)
        self.leser.assert_not_called()
        self.live.assert_not_called()

    def test_stripe_nur_mit_privatem_ordner(self):
        for args in ([], ["--beispiel"]):
            with self.assertRaises(SystemExit):
                report.main(args + ["--stripe", "pruefen"])
        self.leser.assert_not_called()

    def test_erst_alle_zuordnungen_vollstaendig_und_eindeutig(self):
        for extra in ({}, {"stripe_abo": "sub_Zwei", "email": ""}, {"stripe_abo": "keine-id"}):
            self.datei.write_text(json.dumps([self.abo, {**self.abo, "id": "zweite", **extra}]))
            self.abgelehnt()
        self.suche.assert_not_called()

    def test_kein_teilbau_wenn_zweite_abfrage_scheitert(self):
        self.datei.write_text(json.dumps([self.abo, dict(self.abo, id="zweite", stripe_abo="sub_Zwei")]))
        self.suche.side_effect = [self.suche.return_value, RuntimeError("429 sub_Zwei demo@example.invalid")]
        self.abgelehnt()
        self.assertEqual(self.suche.call_count, 2)
        self.assertEqual(self.abruf.call_count, 1)
        for privat in ("sub_Zwei", self.abo["stripe_abo"], self.abo["email"]):
            self.assertNotIn(privat, self.log.getvalue())

    def test_abweichung_stoppt_vor_der_messung(self):
        posten = self.vertrag["items"]["data"][0]
        for objekt, feld, falsch in [
            (self.session, "payment_status", "unpaid"), (self.session, "mode", "payment"),
            (self.session, "status", "open"), (self.session, "customer", "cus_Fremd"),
            (self.session["payment_link"], "url", "https://buy.stripe.com/Fremd"),
            (self.session["line_items"], "has_more", True), (self.session["line_items"], "data", []),
            (self.vertrag, "status", "past_due"), (self.vertrag, "pause_collection", {}),
            (self.vertrag, "livemode", False), (self.vertrag["customer"], "email", "andere@example.invalid"),
            (self.vertrag, "latest_invoice", "in_nicht_aufgeloest"),
            (posten["price"], "currency", "chf"), (posten["price"], "unit_amount", 2900),
            (posten["price"]["recurring"], "interval", "year"), (posten, "quantity", 2),
            (self.rechnung, "status", "open"), (self.rechnung, "amount_paid", 0),
            (self.rechnung, "amount_remaining", 1), (self.rechnung, "amount_paid_off_stripe", 900),
            (self.rechnung, "post_payment_credit_notes_amount", 900),
            (self.rechnung, "customer", "cus_Fremd"), (self.rechnung["lines"], "has_more", True),
            (self.zeile["parent"]["subscription_item_details"], "subscription", "sub_Andere"),
            (self.zeile["parent"]["subscription_item_details"], "proration", True),
            (self.zeile["pricing"]["price_details"], "product", "prod_Anderes"),
            (self.zeile["period"], "end", 149),
        ]:
            with self.subTest(feld=feld, wert=falsch), patch.dict(objekt, {feld: falsch}):
                self.abgelehnt()

    def test_zeitraum_ende_exklusiv(self):
        for zeit in (99, 200):
            with patch.object(stripe.time, "time", return_value=zeit):
                self.abgelehnt()
        with patch.object(stripe.time, "time", return_value=100):
            self.starten("pruefen")

    def test_wiederaufnahme_prueft_erneut_und_erhaelt_den_letzten_bericht(self):
        with patch.dict(report.os.environ, {"STRIPE_READ_ONLY_KEY": "offline"}):
            self.starten()
        profil, _, env = self.live.call_args.args
        self.assertNotIn("stripe_abo", profil)
        self.assertNotIn("email", profil)
        self.assertNotIn("STRIPE_READ_ONLY_KEY", env)
        html, = (self.root / "ausgabe").glob("*.html")
        verlauf = self.root / "verlauf.json"
        vorher = (html.read_bytes(), verlauf.read_bytes())
        html.unlink()
        self.starten()
        self.vertrag["status"] = "canceled"
        with self.assertRaises(SystemExit):
            self.starten()
        self.assertEqual(self.abruf.call_count, 3)
        self.live.assert_called_once()
        self.assertEqual(vorher, (html.read_bytes(), verlauf.read_bytes()))
        for privat in (self.abo["stripe_abo"], self.abo["email"], "cus_Demo", "in_Demo"):
            self.assertNotIn(privat, self.log.getvalue() + html.read_text() + verlauf.read_text())

    def test_anderes_abo_unter_gleicher_kennung(self):
        self.starten()
        self.datei.write_text(json.dumps([dict(self.abo, stripe_abo="sub_Zwei")]))
        with self.assertRaises(SystemExit):
            self.starten()
        self.live.assert_called_once()
        self.suche.assert_called_once()
