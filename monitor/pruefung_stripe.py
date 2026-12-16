"""Offline-Gegenproben im normalen Monitorlauf. Keine Stripe-Zugangsdaten nötig."""
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from datetime import date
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

    def uebergabe(self, auftrag="intern"):
        report.main(self.args + ["--stripe", "uebergabe", "--auftrag", auftrag])

    def test_uebergabe_nur_fuer_den_gewaehlten_auftrag(self):
        zweite = dict(self.abo, id="zweite", stripe_abo="sub_Zwei", firma="Anderer Betrieb")
        self.datei.write_text(json.dumps([self.abo, zweite]))
        sessions, vertrag = antworten(zweite, stripe.monitor_link())
        erste = self.suche.return_value.to_dict.return_value
        self.suche.return_value.to_dict.side_effect = [erste, sessions, sessions]
        self.abruf.return_value.to_dict.side_effect = [self.vertrag, vertrag, vertrag]
        self.live.return_value = dict(live=False, genannt=False, einschaetzung="Test")
        self.starten()
        quelle, = (self.root / "ausgabe").glob("zweite-*.html")
        (quelle.parent / "alt.html").write_text("Veralteter Bericht")
        vorher = (self.root / "verlauf.json").read_bytes()
        self.uebergabe("zweite")
        ordner, = self.root.glob("uebergabe-*")
        kopie, = ordner.iterdir()
        self.assertEqual(kopie.name, quelle.name.replace("zweite-", "bericht-"))
        self.assertEqual(kopie.read_bytes(), quelle.read_bytes())
        self.assertIn("Anderer Betrieb", kopie.read_text())
        self.assertNotIn("Testbetrieb", kopie.read_text())
        self.assertEqual((self.root / "verlauf.json").read_bytes(), vorher)
        self.assertEqual(ordner.stat().st_mode & 0o077, 0)
        self.assertEqual(kopie.stat().st_mode & 0o077, 0)
        self.assertEqual(self.live.call_count, 2)
        self.assertEqual([a.args[0] for a in self.abruf.call_args_list], ["sub_Muster", "sub_Zwei", "sub_Zwei"])
        self.assertIn(ordner.name, self.log.getvalue())
        for privat in (zweite["stripe_abo"], zweite["email"], "cus_Demo", "in_Demo"):
            self.assertNotIn(privat, self.log.getvalue() + kopie.read_text())

    def test_uebergabe_gesperrt_bei_abgelaufenem_abgleich_oder_lesefehler(self):
        self.starten()
        self.uebergabe()
        ordner, = self.root.glob("uebergabe-*")
        with patch.dict(self.rechnung, {"status": "open"}), self.assertRaises(SystemExit):
            self.uebergabe()
        self.suche.side_effect = RuntimeError("429 Privat")
        with self.assertRaises(SystemExit):
            self.uebergabe()
        self.assertEqual(list(self.root.glob("uebergabe-*")), [ordner])
        self.assertEqual(self.suche.call_count, 4)
        self.assertNotIn("429 Privat", self.log.getvalue())
        self.live.assert_called_once()

    def test_entwurf_nach_schreibabbruch_erst_nach_wiederaufbau_uebergeben(self):
        self.live.return_value = None
        self.starten()
        with self.assertRaises(SystemExit):
            self.uebergabe()
        self.live.return_value = dict(live=False, genannt=True)
        schreiben = report.atomar

        def abbruch(ziel, text):
            if ziel.suffix == ".html":
                raise OSError("Test")
            schreiben(ziel, text)

        with patch.object(report, "atomar", side_effect=abbruch), self.assertRaises(SystemExit):
            self.starten()
        with self.assertRaises(SystemExit):
            self.uebergabe()
        self.assertFalse(list(self.root.glob("uebergabe-*")))
        self.starten()
        self.uebergabe()
        self.assertEqual(len(list(self.root.glob("uebergabe-*/*.html"))), 1)
        self.assertEqual(self.live.call_count, 2)

    def test_uebergabe_lehnt_fremde_fehlende_und_verknuepfte_dateien_ab(self):
        self.starten()
        html, = (self.root / "ausgabe").glob("*.html")
        original = self.root / "original.html"
        html.rename(original)
        with self.assertRaises(SystemExit):
            self.uebergabe()
        html.write_text("Anderer Bericht")
        with self.assertRaises(SystemExit):
            self.uebergabe()
        html.unlink()
        html.symlink_to(original)
        with self.assertRaises(SystemExit):
            self.uebergabe()
        self.assertFalse(list(self.root.glob("uebergabe-*")))
        self.live.assert_called_once()

    def test_uebergabe_nur_mit_passendem_auftrag_und_monat(self):
        with patch.object(report, "date") as datum:
            datum.today.return_value = date(2026, 11, 30)
            self.starten()
            for falsch in (["--stripe", "uebergabe"], ["--auftrag", "intern"],
                           ["--stripe", "berichte", "--auftrag", "intern"],
                           ["--stripe", "uebergabe", "--auftrag", "fremd"]):
                with self.subTest(falsch=falsch), self.assertRaises(SystemExit):
                    report.main(self.args + falsch)
            datum.today.return_value = date(2026, 12, 1)
            with self.assertRaises(SystemExit):
                self.uebergabe()
        self.assertFalse(list(self.root.glob("uebergabe-*")))
        self.live.assert_called_once()

    def test_uebergabe_schreibfehler_hinterlaesst_keine_teilkopie(self):
        self.starten()
        with patch.object(report, "atomar", side_effect=OSError("Test")), self.assertRaises(SystemExit):
            self.uebergabe()
        self.assertFalse(list(self.root.glob("uebergabe-*")))
        self.uebergabe()
        self.assertEqual(len(list(self.root.glob("uebergabe-*/*.html"))), 1)
        self.live.assert_called_once()

    def test_uebergabe_mehrdeutige_auswahl_stoppt_vor_stripe(self):
        self.starten()
        self.leser.reset_mock()
        for extra in (["--auftrag", "andere"], ["--datenordner", str(self.root)], ["--stripe", "berichte"]):
            with self.subTest(extra=extra), self.assertRaises(SystemExit):
                report.main(self.args + extra + ["--stripe", "uebergabe", "--auftrag", "intern"])
        self.leser.assert_not_called()
        self.datei.write_text(json.dumps([self.abo, dict(self.abo, id="doppelt")]))
        self.suche.reset_mock()
        with self.assertRaises(SystemExit):
            self.uebergabe()
        self.suche.assert_not_called()
        self.assertFalse(list(self.root.glob("uebergabe-*")))
        self.live.assert_called_once()
