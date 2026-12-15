"""Nur temporäre Dateien und simulierte Anbieter; keine Kundendaten/Netzaufrufe."""
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from datetime import date
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import generate_report as report
from pruefung_seitenbau import MonitorSeitenbauTest
from pruefung_stripe import StripeAbgleichTest


class ReportStartTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.abo = {"id": "demo", "firma": "Demo-Firma", "branche": "Werkstatt",
                    "ort": "Bern", "leistungen": [], "email": "demo@example.com"}
        (self.root / "abos.example.json").write_text(json.dumps([self.abo]))
        for name, value in {"ROOT": self.root, "ABOS": self.root / "abos.json",
                            "OUT": self.root / "ausgabe", "VERLAUF": self.root / "verlauf.json"}.items():
            patcher = patch.object(report, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_ohne_abos_keine_anbieter_oder_dateien(self):
        with patch.dict(report.os.environ, {"ANTHROPIC_API_KEY": "demo"}, clear=True), \
                patch.object(report.live_check, "run_live") as live, \
                patch.object(report, "claude_check") as claude:
            with self.assertRaises(SystemExit) as result:
                report.main([])
            self.assertNotEqual(result.exception.code, 0)
            live.assert_not_called()
            claude.assert_not_called()
        self.assertFalse(report.OUT.exists())
        self.assertFalse(report.VERLAUF.exists())

    def test_beispiel_ignoriert_keys_und_schuetzt_verlauf(self):
        report.VERLAUF.write_text('{"demo":{"genannt":true}}')
        original = report.VERLAUF.read_bytes()
        report.ABOS.write_text('[{"id":"anderer-fall","firma":"Nicht im Beispiel"}]')
        abos_original = report.ABOS.read_bytes()
        with patch.dict(report.os.environ, {"ANTHROPIC_API_KEY": "demo", "OPENAI_API_KEY": "demo",
                                             "GEMINI_API_KEY": "demo", "PERPLEXITY_API_KEY": "demo"}, clear=True), \
                patch.object(report.live_check, "run_live") as live, \
                patch.object(report, "claude_check") as claude:
            report.main(["--beispiel"])
            live.assert_not_called()
            claude.assert_not_called()
        self.assertEqual(report.VERLAUF.read_bytes(), original)
        files = list((report.OUT / "beispiel").glob("*.html"))
        self.assertEqual(len(files), 1)
        self.assertIn("Offline-Beispiel", files[0].read_text())
        self.assertNotIn("Nicht im Beispiel", files[0].read_text())
        self.assertEqual(report.ABOS.read_bytes(), abos_original)
        self.assertEqual(list(report.OUT.glob("*.html")), [])

    def test_abodatei_nutzt_bestehenden_pruefweg(self):
        report.ABOS.write_text(json.dumps([self.abo]))
        with patch.dict(report.os.environ, {}, clear=True), \
                patch.object(report.live_check, "run_live", return_value=None) as live, \
                patch.object(report, "claude_check") as claude:
            report.main([])
            live.assert_called_once()
            claude.assert_not_called()
        self.assertEqual(len(list(report.OUT.glob("*.html"))), 1)


class MonatslaufTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.abos = self.root / "abos.json"
        self.verlauf = self.root / "verlauf.json"
        self.ausgabe = self.root / "ausgabe"
        self.abo = {"id": "test", "firma": "Beispielfirma", "branche": "Werkstatt"}
        self.abos.write_text(json.dumps([self.abo]))
        self.ergebnis = {"live": True, "genannt": True, "engines": []}
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.log = stack.enter_context(redirect_stdout(io.StringIO()))
        stack.enter_context(redirect_stderr(self.log))
        stack.enter_context(patch.dict(report.os.environ, {}, clear=True))
        self.live = stack.enter_context(patch.object(report.live_check, "run_live", return_value=self.ergebnis))
        self.datum = stack.enter_context(patch.object(report, "date"))
        self.datum.today.return_value = date(2026, 11, 20)

    def starten(self):
        report.main(["--datenordner", str(self.root)])

    def test_gesamte_liste_vor_erster_anfrage(self):
        for falsch in (None, {}, {"id": "test", "firma": "Andere"}, {"id": "TEST", "firma": "Andere"},
                       {"id": "../x", "firma": "Andere"}, {"id": "leer", "firma": " "},
                       {"id": "ab", "firma": "Andere", "paid": False},
                       {"id": "ab", "firma": "Andere", "status": "canceled"},
                       {"id": "ab", "firma": "Andere", "leistungen": "Wartung"}):
            with self.subTest(falsch=falsch):
                self.abos.write_text(json.dumps([self.abo, falsch]))
                with self.assertRaises(SystemExit):
                    self.starten()
                self.live.assert_not_called()
                self.assertFalse(self.verlauf.exists())
                self.assertFalse(self.ausgabe.exists())

    def test_abbruch_nach_messung_und_wiederanlauf(self):
        self.abos.write_text(json.dumps([self.abo, dict(self.abo, id="zwei", firma="Zweite")]))
        schreiben = report.atomar

        def abbruch(ziel, text):
            if ziel.suffix == ".html":
                raise OSError("Test")
            schreiben(ziel, text)

        with patch.object(report, "atomar", side_effect=abbruch), self.assertRaises(SystemExit):
            self.starten()
        self.assertEqual(list(json.loads(self.verlauf.read_text())), ["test"])
        self.assertFalse(list(self.ausgabe.iterdir()))
        self.starten()
        self.assertEqual([c.args[0]["id"] for c in self.live.call_args_list], ["test", "zwei"])
        datei = self.ausgabe / "test-202611.html"
        text = datei.read_text()
        self.assertIn("Beispielfirma", text)
        self.assertNotIn("Zweite", text)
        self.assertNotIn("automatisch wieder", text)
        self.assertIn("Zweite", (self.ausgabe / "zwei-202611.html").read_text())
        self.assertEqual(datei.stat().st_mode & 0o077, 0)
        datei.unlink()
        self.starten()
        self.assertEqual(datei.read_text(), text)
        self.assertEqual(self.live.call_count, 2)
        self.assertNotIn("Beispielfirma", self.log.getvalue())

    def test_monatsauftrag_geaendert_keine_fremde_datei(self):
        self.starten()
        vorher = self.verlauf.read_bytes()
        self.abos.write_text(json.dumps([dict(self.abo, firma="Andere")]))
        with self.assertRaises(SystemExit):
            self.starten()
        self.live.assert_called_once()
        self.assertEqual(self.verlauf.read_bytes(), vorher)
        self.assertNotIn("Andere", (self.ausgabe / "test-202611.html").read_text())

    def test_luecke_hat_ein_datum_und_keinen_erfundenen_vormonat(self):
        self.starten()
        alt = self.verlauf.read_bytes()
        self.datum.today.return_value = date(2026, 12, 1)
        self.live.return_value = dict(self.ergebnis, genannt=None)
        self.starten()
        self.assertEqual(self.verlauf.read_bytes(), alt)
        self.assertIn("unbekannt", (self.ausgabe / "test-202612.html").read_text())
        self.datum.today.return_value = date(2027, 1, 1)
        self.live.return_value = dict(self.ergebnis, genannt=False)
        self.starten()
        self.starten()
        html = (self.ausgabe / "test-202701.html").read_text()
        self.assertIn("Geändert gegenüber 2026-11", html)
        self.assertNotIn("Vormonat", html)
        self.assertEqual(self.live.call_count, 3)

    def test_ausfall_erneut_pruefbar_und_altdaten_ohne_monat(self):
        self.verlauf.write_text('{"test":{"genannt":false}}')
        self.live.side_effect = [RuntimeError("PrivateFehlermeldung"), self.ergebnis]
        self.starten()
        self.starten()
        self.assertEqual(self.live.call_count, 2)
        self.assertNotIn("PrivateFehlermeldung", self.log.getvalue())
        self.assertNotIn("gegenüber", (self.ausgabe / "test-202611.html").read_text())

    def test_fehlerdetails_bleiben_aus_bericht_und_verlauf(self):
        self.live.return_value = dict(self.ergebnis, engines=[{"engine": "Demo", "fehler": "intern"}])
        self.starten()
        for datei in (self.verlauf, self.ausgabe / "test-202611.html"):
            self.assertNotIn("intern", datei.read_text())

    def test_datenordner_im_projekt_oder_verknuepft(self):
        with self.assertRaises(SystemExit):
            report.main(["--datenordner", str(report.ROOT)])
        self.ausgabe.symlink_to(self.root)
        with self.assertRaises(SystemExit):
            self.starten()
        self.live.assert_not_called()

    def test_privater_ordner_in_fremdem_arbeitsbaum(self):
        (self.root / ".git").write_text("gitdir: test")
        with self.assertRaises(SystemExit):
            self.starten()
        self.live.assert_not_called()
        self.assertFalse(self.ausgabe.exists())

    @unittest.skipUnless(report.os.name == "posix", "Ordnersperre für POSIX")
    def test_paralleler_start_nach_ersetzter_abodatei(self):
        with report.lauf_sperren(self.root):
            report.atomar(self.abos, self.abos.read_text())
            with self.assertRaises(SystemExit):
                self.starten()
            self.live.assert_not_called()
        self.starten()
        self.live.assert_called_once()

    def test_offener_bericht_ist_an_seine_firma_gebunden(self):
        self.live.return_value = None
        self.starten()
        self.abos.write_text(json.dumps([dict(self.abo, firma="Andere")]))
        with self.assertRaises(SystemExit):
            self.starten()
        self.live.assert_called_once()
        self.assertFalse(self.verlauf.exists())
        self.assertIn("Beispielfirma", (self.ausgabe / "test-202611.html").read_text())

    def test_anbieterwechsel_ist_kein_rueckgang(self):
        self.starten()
        self.datum.today.return_value = date(2026, 12, 1)
        self.live.return_value = dict(self.ergebnis, genannt=False, engines=[{"engine": "Andere"}])
        self.starten()
        self.assertNotIn("gegenüber", (self.ausgabe / "test-202612.html").read_text())

    def test_defekter_letzter_pruefstand_stoppt_vor_erster_anfrage(self):
        self.starten()
        alt = json.loads(self.verlauf.read_text())
        alt["test"]["messung"]["engines"] = [None]
        self.verlauf.write_text(json.dumps(alt))
        self.abos.write_text(json.dumps([dict(self.abo, id="neu"), self.abo]))
        with self.assertRaises(SystemExit):
            self.starten()
        self.live.assert_called_once()
        self.assertFalse((self.ausgabe / "neu-202611.html").exists())

    def test_ungueltige_stellvertreterantwort_bleibt_unbekannt(self):
        self.live.return_value = None
        with patch.dict(report.os.environ, {"ANTHROPIC_API_KEY": "demo"}), \
                patch("urllib.request.urlopen") as antwort:
            for wert in ({}, {"genannt": "false"}, {"genannt": None}):
                antwort.return_value.__enter__.return_value.read.return_value = json.dumps(
                    {"content": [{"type": "text", "text": json.dumps(wert)}]})
                self.starten()
                self.assertFalse(self.verlauf.exists())
                self.assertIn("unbekannt", (self.ausgabe / "test-202611.html").read_text())
            self.assertEqual(antwort.call_count, 3)


class UnterbrochenePruefungTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.abo = {"id": "demo", "firma": "Demo-Firma", "branche": "Werkstatt"}
        (self.root / "abos.json").write_text(json.dumps([self.abo]))
        self.verlauf = self.root / "verlauf.json"
        self.log = stack.enter_context(redirect_stdout(io.StringIO()))
        self.datum = stack.enter_context(patch.object(report, "date"))
        self.anbieter = Mock()
        stack.enter_context(patch.dict(report.os.environ, {"OPENAI_API_KEY": "demo"}, clear=True))
        stack.enter_context(patch.object(report.live_check, "PROVIDERS", [("ChatGPT Demo", self.anbieter)]))

    def starten(self, monat=11):
        self.datum.today.return_value = date(2026, monat, 1)
        report.main(["--datenordner", str(self.root)])
        return (self.root / "ausgabe" / f"demo-2026{monat:02}.html").read_text()

    def test_treffer_vor_timeout_uebersteht_neubau_ohne_neue_anfragen(self):
        self.anbieter.side_effect = ["Demo-Firma Rohantwort", TimeoutError("Fehlerdetails")]
        html = self.starten()
        (self.root / "ausgabe" / "demo-202611.html").unlink()
        self.assertEqual(self.starten(), html)
        self.assertEqual(self.anbieter.call_count, 2)
        stand = json.loads(self.verlauf.read_text())["demo"]
        self.assertIs(stand["genannt"], True)
        engine, = stand["messung"]["engines"]
        self.assertIs(engine["genannt"], True)
        self.assertIs(engine["fehler"], True)
        self.assertIn("1 von 3 Fragen beantwortet, davon 1 mit Nennung", html)
        self.assertIn("Prüfung unvollständig", html)
        for text in (html, self.log.getvalue(), self.verlauf.read_text()):
            self.assertNotIn("Fehlerdetails", text)
            self.assertNotIn("Rohantwort", text)

    def test_teilpruefung_ohne_treffer_bleibt_offen_und_erneut_pruefbar(self):
        self.anbieter.side_effect = ["Demo-Firma"] * 3 + ["Andere", TimeoutError()] + ["Andere"] * 3
        self.starten(10)
        vorher = self.verlauf.read_bytes()
        self.assertIn("Ergebnis unbekannt", self.starten())
        self.assertEqual(self.verlauf.read_bytes(), vorher)
        self.assertIn("Geändert gegenüber 2026-10", self.starten())
        self.assertEqual(self.anbieter.call_count, 8)

    def test_kein_monatsvergleich_mit_unvollstaendiger_reihe(self):
        self.anbieter.side_effect = ["Andere"] * 3 + ["Demo-Firma", " "] + ["Andere"] * 3
        self.starten(10)
        html = self.starten()
        self.assertIn("Prüfung unvollständig", html)
        self.assertNotIn("gegenüber", html)
        self.assertNotIn("gegenüber", self.starten(12))

    def test_altbericht_ohne_fragenzahl_und_mit_anbieterausfall(self):
        self.anbieter.side_effect = ["Demo-Firma"] * 3
        self.starten()
        stand = json.loads(self.verlauf.read_text())
        engines = stand["demo"]["messung"]["engines"]
        del engines[0]["geplant"]
        engines.append({"engine": "Perplexity", "fehler": True})
        stand["demo"]["vergleich"] = {"monat": "2026-10", "genannt": False}
        self.verlauf.write_text(json.dumps(stand))
        html = self.starten()
        self.assertIn("3 Fragen beantwortet, davon 3 mit Nennung", html)
        self.assertIn("Prüfung unvollständig", html)
        self.assertNotIn("gegenüber", html)
        self.assertEqual(self.anbieter.call_count, 3)

    def test_weitere_anbieter_und_fuenf_fragen_grenze(self):
        for abbruch in (TimeoutError(), None, " ", {}):
            with self.subTest(abbruch=abbruch):
                erster = Mock(side_effect=["Demo-Firma", "Andere", "Demo-Firma", abbruch])
                zweiter = Mock(return_value="Andere")
                with patch.object(report.live_check, "PROVIDERS", [("ChatGPT Demo", erster), ("Perplexity", zweiter)]):
                    ki = report.live_check.run_live(self.abo, list("abcdef"),
                                                    {"OPENAI_API_KEY": "demo", "PERPLEXITY_API_KEY": "demo"})
                self.assertIs(ki["genannt"], True)
                self.assertEqual([erster.call_count, zweiter.call_count], [4, 5])
                self.assertIs(ki["engines"][1]["genannt"], False)
                html = report.render(self.abo, "2026-11", ki, None)
                self.assertIn("3 von 5 Fragen beantwortet, davon 2 mit Nennung", html)
                self.assertEqual(html.count("Prüfung unvollständig"), 1)


class LiveStatusTest(unittest.TestCase):
    def run_engines(self, answers, prompts=None):
        def provider(answer):
            def call(*_):
                if isinstance(answer, Exception):
                    raise answer
                return answer
            return call
        names = ['ChatGPT Demo', 'Perplexity']
        providers = [(names[i], provider(answer)) for i, answer in enumerate(answers)]
        with patch.object(report.live_check, 'PROVIDERS', providers):
            return report.live_check.run_live({'firma': 'Demo-Firma'},
                ['Demo-Frage'] if prompts is None else prompts,
                {'OPENAI_API_KEY': 'demo', 'PERPLEXITY_API_KEY': 'demo'})

    def test_alle_anbieterfehler_sind_unbekannt(self):
        result = self.run_engines([RuntimeError('Demo-Ausfall'), RuntimeError('Demo-Ausfall')])
        self.assertIsNone(result['genannt'])

    def test_teilfehler_ohne_treffer_ist_unbekannt(self):
        self.assertIsNone(self.run_engines(['Andere Firma', RuntimeError('Demo-Ausfall')])['genannt'])

    def test_vollstaendig_ohne_treffer_ist_negativ(self):
        self.assertIs(self.run_engines(['Andere Firma', 'Andere Firma'])['genannt'], False)

    def test_belegter_treffer_bleibt_bei_teilfehler_positiv(self):
        self.assertIs(self.run_engines(['Demo-Firma', RuntimeError('Demo-Ausfall')])['genannt'], True)

    def test_ohne_verwertbare_antwort_unbekannt(self):
        for answer in [None, '', '   ']:
            with self.subTest(answer=answer):
                self.assertIsNone(self.run_engines([answer])['genannt'])
        self.assertIsNone(self.run_engines(['Andere Firma'], prompts=[])['genannt'])

    def test_abgebrochene_promptreihe_ohne_treffer_unbekannt(self):
        provider = Mock(side_effect=['Andere Firma', None])
        with patch.object(report.live_check, 'PROVIDERS', [('ChatGPT Demo', provider)]):
            result = report.live_check.run_live({'firma': 'Demo-Firma'}, ['Frage1', 'Frage2'], {'OPENAI_API_KEY': 'demo'})
        self.assertIsNone(result['genannt'])

    def test_ausfallbericht_ist_keine_negative_messung(self):
        result = self.run_engines([RuntimeError('Demo-Ausfall')])
        html = report.render({'firma': 'Demo-Firma'}, '2026-11', result, True)
        self.assertIn('Nicht vollständig geprüft', html)
        self.assertNotIn('diesen Monat nicht mehr', html)
        self.assertNotIn('Noch nicht in KI-Antworten genannt', html)

    def test_ausfall_erhaelt_bisherigen_status(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            abos = root / 'abos.json'
            verlauf = root / 'verlauf.json'
            abos.write_text(json.dumps([{'id': 'demo', 'firma': 'Demo-Firma'}]))
            verlauf.write_text(json.dumps({'demo': {'genannt': True, 'beleg': 'vorher'}}))
            old = json.loads(verlauf.read_text())
            old_bytes = verlauf.read_bytes()
            with patch.multiple(report, ABOS=abos, VERLAUF=verlauf, OUT=root/'ausgabe'), \
                    patch.dict(report.os.environ, {}, clear=True), \
                    patch.object(report.live_check, 'run_live', return_value={'live': True, 'genannt': None, 'engines': []}):
                report.main([])
            self.assertEqual(json.loads(verlauf.read_text()), old)
            self.assertEqual(verlauf.read_bytes(), old_bytes)


if __name__ == "__main__":
    unittest.main()
