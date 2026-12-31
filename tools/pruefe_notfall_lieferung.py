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
    def test_englische_ausgabe_und_oeffentliche_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            self.assertFalse(root.is_relative_to(ROOT), "Temporären Ordner ausserhalb des Projekts wählen")
            for datei in ("generate_notfallordner.py", "generate_emergency_binder.py"):
                shutil.copyfile(ROOT / "produkt-imperium" / datei, root / datei)
            subprocess.run([sys.executable, "-I", "-B", "-c",
                            "import sys; sys.path.insert(0, '.'); from generate_emergency_binder import bauen; bauen(probe=False)"],
                           cwd=root, env={"PATH": os.defpath}, check=True, capture_output=True, timeout=30)
            pdf = PdfReader(root / "ausgabe/emergency-binder.pdf", strict=True)
            self.assertEqual(len(pdf.pages), 15)
            self.assertEqual(len(pdf.get_fields() or {}), 243)
            probe = PdfReader(ROOT / "downloads/emergency-binder-preview.pdf", strict=True)
            self.assertEqual(len(probe.pages), 4)
            self.assertEqual(len(probe.get_fields() or {}), 23)
            for formular in (pdf, probe):
                for seite in formular.pages:
                    for ref in seite.get("/Annots", []):
                        feld = ref.get_object()
                        for name in ("/V", "/DV", "/AS"):
                            self.assertTrue(feld.get(name) in (None, "", "/Off"), "Formular ist ausgefüllt")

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
            # Der Name allein darf weder die Probe noch ein beschädigtes
            # oder bereits ausgefülltes Formular als Vollversion freigeben.
            ziel = root / "downloads/kits"
            volltext = pdf.read_bytes()
            falsch_belegt = []
            for alt, neu in ((b"/AS /Off", b"/AS /Yes"), (b"/V /Off", b"/V /Yes"),
                             (b"/DV ()", b"/DV(X)"), (b"/V ()", b"/V(X)")):
                # Gleiche Länge hält die PDF-Querverweise intakt.
                self.assertEqual(len(alt), len(neu))
                self.assertTrue(alt in volltext, "Testfeld fehlt im Formular")
                falsch_belegt.append(volltext.replace(alt, neu, 1))
            for falsch in ((ausgabe / leseprobe.name).read_bytes(), volltext[:1000], *falsch_belegt):
                (paket / pdf.name).write_bytes(falsch)
                with self.assertRaises(subprocess.CalledProcessError):
                    bauen("automation/build_kit_zips.py")
                self.assertFalse(ziel.exists())
            shutil.copyfile(pdf, paket / pdf.name)
            bauen("automation/build_kit_zips.py")
            datei, = ziel.iterdir()
            with zipfile.ZipFile(datei) as archiv:
                self.assertCountEqual(archiv.namelist(), [pdf.name, "LIESMICH.txt"])
                self.assertTrue(archiv.read(pdf.name) == pdf.read_bytes(), "Vollversion weicht ab")
            vorher = datei.read_bytes()
            # Eine ausgefüllte Kopie neben dem leeren Original darf nicht mitreisen.
            kopie = paket / "notfall-ordner-kopie.pdf"
            kopie.write_bytes(falsch_belegt[-1])
            with self.assertRaises(subprocess.CalledProcessError):
                bauen("automation/build_kit_zips.py")
            self.assertTrue(datei.read_bytes() == vorher, "Letztes geprüftes Paket wurde ersetzt")
            kopie.unlink()
            shutil.copyfile(ausgabe / leseprobe.name, paket / pdf.name)
            with self.assertRaises(subprocess.CalledProcessError):
                bauen("automation/build_kit_zips.py")
            self.assertTrue(datei.read_bytes() == vorher, "Letztes geprüftes Paket wurde ersetzt")
            shutil.copyfile(pdf, paket / pdf.name)
            bauen("automation/build_kit_zips.py")
            # Die echte Download-Funktion muss genau dieses Paket finden.
            node = shutil.which("node")
            self.assertIsNotNone(node, "Node fehlt für die Prüfung der Freigabe")
            subprocess.run([node, ROOT / "tools/pruefe_kit_freigabe.mjs", SLUG], cwd=root,
                           env={"PATH": os.defpath}, check=True, timeout=15)
            print(f"Privater Paketbau geprüft. {len(voll.pages)} A4-Seiten, {len(voll.get_fields())} Formularfelder.")


if __name__ == "__main__":
    unittest.main()
