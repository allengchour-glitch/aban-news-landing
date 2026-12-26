"""Private Gegenprobe mit ReportLab, pypdf und Node. Aufruf mit python3 -I -B tools/pruefe_notfall_lieferung.py.

Nur die vorhandenen Bauprogramme in einen leeren Ordner kopieren. Die
Produktzuordnung gilt ausschliesslich dort. Kein Upload, kein Stripe-Aufruf.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SLUG = "notfall-ordner"


class NotfallLieferung(unittest.TestCase):
    def test_vollversion_im_einzelpaket(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            self.assertFalse(root.is_relative_to(ROOT), "Temporären Ordner ausserhalb des Projekts wählen")
            for datei in ("produkt-imperium/generate_notfallordner.py",
                          "automation/build_product_pack.py", "automation/build_kit_zips.py"):
                (root / datei).parent.mkdir(exist_ok=True)
                shutil.copyfile(ROOT / datei, root / datei)

            def bauen(datei, *optionen):
                subprocess.run([sys.executable, "-I", "-B", datei, *optionen], cwd=root,
                               env={"PATH": os.defpath, "DOWNLOAD_SALT": "nur-lokaler-test"},
                               check=True, capture_output=True, timeout=30)

            quelle = "produkt-imperium/generate_notfallordner.py"
            bauen(quelle, "--probe")
            bauen(quelle)
            ausgabe = root / "produkt-imperium/ausgabe"
            probe = PdfReader(ausgabe / f"{SLUG}-leseprobe.pdf", strict=True)
            pdf = ausgabe / f"{SLUG}.pdf"
            voll = PdfReader(pdf, strict=True)
            self.assertLess(len(probe.pages), 15)
            self.assertEqual(len(voll.pages), 15)
            self.assertGreaterEqual(len(voll.get_fields() or {}), 230)
            for seite in voll.pages:
                self.assertAlmostEqual(float(seite.mediabox.width), 595, delta=1)
                self.assertAlmostEqual(float(seite.mediabox.height), 842, delta=1)

            # Wie beim Seitenbau, aber mit einem eigenen, flüchtigen Testkatalog.
            (root / "data").mkdir()
            (root / "data/kit-catalog.json").write_text(json.dumps([{"slug": SLUG, "standalone": True}]))
            (root / "data/kit-catalog-en.json").write_text("[]")
            paket = root / "content/packs/de" / SLUG
            paket.mkdir(parents=True)
            with self.assertRaises(subprocess.CalledProcessError):
                bauen("automation/build_kit_zips.py")
            self.assertFalse((root / "downloads/kits").exists())

            (paket / "LIESMICH.txt").write_text("Privater Test des ausfüllbaren PDF-Formulars.")
            leseprobe = paket / f"{SLUG}-leseprobe.pdf"
            shutil.copyfile(ausgabe / leseprobe.name, leseprobe)
            with self.assertRaises(subprocess.CalledProcessError):
                bauen("automation/build_kit_zips.py")
            self.assertFalse((root / "downloads/kits").exists())

            leseprobe.unlink()
            shutil.copyfile(pdf, paket / pdf.name)
            bauen("automation/build_kit_zips.py")
            ziel = root / "downloads/kits"
            datei, = ziel.iterdir()
            with zipfile.ZipFile(datei) as archiv:
                self.assertCountEqual(archiv.namelist(), [pdf.name, "LIESMICH.txt"])
                self.assertTrue(archiv.read(pdf.name) == pdf.read_bytes(), "Vollversion weicht ab")
            # Die echte Download-Funktion muss genau dieses Paket finden.
            node = shutil.which("node")
            self.assertIsNotNone(node, "Node fehlt für die Prüfung der Freigabe")
            subprocess.run([node, ROOT / "tools/pruefe_kit_freigabe.mjs", SLUG], cwd=root,
                           env={"PATH": os.defpath}, check=True, timeout=15)
            print(f"Privater Paketbau geprüft. {len(voll.pages)} A4-Seiten, {len(voll.get_fields())} Formularfelder.")


if __name__ == "__main__":
    unittest.main()
