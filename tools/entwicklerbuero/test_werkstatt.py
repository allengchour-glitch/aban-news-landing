import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import werkstatt


class WerkstattTest(unittest.TestCase):
    def test_beide_pakete_enthalten_die_bisherigen_programme(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'bau'
            self.assertEqual(werkstatt.lauf(out), 0)
            status = json.loads((out / 'status.json').read_text())
            self.assertEqual(status['stationen']['bauen'], 'bestanden')
            self.assertEqual([p['prozent'] for p in status['projekte']], [57] * 4)
            with zipfile.ZipFile(out / 'anfragen-assistent.zip') as einzeln, \
                    zipfile.ZipFile(out / 'automationen.zip') as gesamt:
                self.assertEqual(len(einzeln.namelist()), 16)
                self.assertEqual(len(gesamt.namelist()), 20)
                for name in ('email_antworter.py', 'kommentar_antworter.py', 'demo-email.eml', 'demo-faq.json'):
                    soll = (werkstatt.PRODUKT / name).read_bytes()
                    self.assertEqual(einzeln.read('anfragen-assistent/' + name), soll)
                    self.assertEqual(gesamt.read('anfragen_assistent/' + name), soll)
                self.assertEqual(gesamt.read('automationen.py'), (werkstatt.ROOT / 'automationen.py').read_bytes())

    def test_abweichendes_paket_bestaetigt_keinen_bau(self):
        bauen = werkstatt.projekte.pakete_bauen

        def fehlerhafter_bau(out):
            bauen(out)
            with zipfile.ZipFile(out / 'automationen.zip', 'a') as z:
                z.writestr('fremd.txt', 'Gegenprobe')

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'bau'
            with patch.object(werkstatt.projekte, 'pakete_bauen', fehlerhafter_bau):
                with self.assertRaises(ValueError):
                    werkstatt.lauf(out)
            status = json.loads((out / 'status.json').read_text())
            self.assertEqual(status['stationen']['bauen'], 'offen')
            self.assertNotIn('projekte', status)

    def test_fehlerhafte_pruefung_gibt_kein_paket_frei(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            produkt = root / "produkt"
            produkt.mkdir()
            (produkt / "test_rot.py").write_text("import unittest\nclass Rot(unittest.TestCase):\n def test_rot(self): self.fail('Absichtliche Gegenprobe')\n")
            with patch.object(werkstatt, "PRODUKT", produkt):
                self.assertEqual(werkstatt.lauf(root / "ausgabe"), 1)
            status = json.loads((root / "ausgabe/status.json").read_text())
            self.assertEqual(status["stationen"]["pruefen"], "fehlgeschlagen")
            self.assertEqual(status["stationen"]["bauen"], "offen")
            self.assertFalse((root / "ausgabe/anfragen-assistent.zip").exists())

    def test_bestehende_ausgabe_wird_nicht_ueberschrieben(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                werkstatt.lauf(Path(tmp))

    def test_buero_lehnt_unbelegte_paketfreigabe_ab(self):
        path = Path(__file__).resolve().parents[1] / "buero/make_buero.py"
        spec = importlib.util.spec_from_file_location("buero", path)
        buero = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(buero)
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "status.json"
            report.write_text(json.dumps({"version": 1, "projekt": "anfragen-assistent", "dauerlauf": False,
                "gemessen": "2026-11-07T23:00:00Z", "stationen": {"bauen": "bestanden", "pruefen": "fehlgeschlagen", "angebot": "offen"}}))
            with self.assertRaises(ValueError):
                buero.werkstatt_einlesen(report, buero.ROWS)
            self.assertTrue(all(r["status"] == "gelb" for r in buero.ROWS if r["id"].startswith("dev_")))


if __name__ == "__main__":
    unittest.main()
