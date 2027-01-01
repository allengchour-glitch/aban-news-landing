"""Private Gegenprobe mit ReportLab, pypdf und Node. Aufruf mit python3 -I -B tools/pruefe_notfall_lieferung.py.

Nur die vorhandenen Bauprogramme in einen leeren Ordner kopieren. Die
Produktzuordnung gilt ausschliesslich dort. Kein Upload, kein Stripe-Aufruf.
"""
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, NumberObject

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
            de = root / "data/kit-catalog.json"
            en = root / "data/kit-catalog-en.json"
            eintrag = {"slug": SLUG, "standalone": True}
            ziel = root / "downloads/kits"
            bau = "automation/build_kit_zips.py"
            abgleich = "automation/build_product_pack.py"
            for deutsch, englisch in (([], []), ([], [eintrag]), ([{"slug": SLUG}], []),
                                       ([dict(eintrag, available=False)], []),
                                       ([dict(eintrag, bundle=True)], []), ([eintrag, eintrag], [])):
                de.write_text(json.dumps(deutsch))
                en.write_text(json.dumps(englisch))
                with self.assertRaises(subprocess.CalledProcessError):
                    bauen(bau)
                self.assertFalse(ziel.exists())

            de.write_text(json.dumps([eintrag]))
            en.write_text("[]")
            # Eine manuelle Kopie und der allgemeine ZIP-Export sind kein Lieferweg.
            paket = root / "content/packs/de" / SLUG
            paket.mkdir(parents=True)
            (paket / "LIESMICH.txt").write_text("Test")
            shutil.copyfile(ausgabe / f"{SLUG}-leseprobe.pdf", paket / pdf.name)
            with self.assertRaises(subprocess.CalledProcessError):
                bauen(bau)
            self.assertFalse(ziel.exists())
            shutil.rmtree(paket)
            leseprobe = (ausgabe / f"{SLUG}-leseprobe.pdf").read_bytes()
            volltext = pdf.read_bytes()
            shutil.rmtree(ausgabe)
            bauen(abgleich, "--slugs", SLUG)
            self.assertFalse(ziel.exists())
            self.assertFalse((root / "downloads/packs").exists())
            bauen(bau)
            datei, = ziel.iterdir()
            vorher = datei.read_bytes()
            with zipfile.ZipFile(datei) as archiv:
                self.assertCountEqual(archiv.namelist(), [pdf.name, "LIESMICH.txt"])
                self.assertTrue(archiv.read("LIESMICH.txt").strip())
                geliefert = PdfReader(BytesIO(archiv.read(pdf.name)), strict=True)
                self.assertEqual(len(geliefert.pages), 15)
                self.assertEqual(len(geliefert.get_fields()), 233)
                self.assertTrue(all(a.extract_text() == b.extract_text()
                                    for a, b in zip(voll.pages, geliefert.pages)),
                                "Inhalt weicht von der Vollversion ab")

            def stoppt():
                with self.assertRaises(subprocess.CalledProcessError):
                    bauen(bau)
                self.assertTrue(datei.read_bytes() == vorher, "Letztes geprüftes Paket wurde ersetzt")
                self.assertFalse((root / "downloads/packs").exists())
                self.assertFalse(ausgabe.exists())

            # Falsche Generatorausgaben einschleusen, nur in der privaten Testkopie.
            generator = root / quelle
            generator.unlink()
            stoppt()
            generator.write_text("from pathlib import Path\n"
                                 "def bauen(probe, *, ziel):\n"
                                 "    ziel.write(Path('test.pdf').read_bytes())\n")
            falsch = [leseprobe, volltext[:1000]]
            for alt, neu in ((b"/AS /Off", b"/AS /Yes"), (b"/V /Off", b"/V /Yes"),
                             (b"/DV ()", b"/DV(X)"), (b"/V ()", b"/V(X)")):
                self.assertEqual(len(alt), len(neu))
                self.assertTrue(alt in volltext, "Testfeld fehlt im Formular")
                falsch.append(volltext.replace(alt, neu, 1))
            # Schon ein nicht nutzbares Feld muss die Auslieferung stoppen.
            for name, wert in (("/Ff", 1), ("/F", 6), ("/F", 36), ("/F", 0)):
                writer = PdfWriter(clone_from=PdfReader(BytesIO(volltext)))
                feld = next(ref.get_object() for seite in writer.pages for ref in seite.get("/Annots", []))
                feld[NameObject(name)] = NumberObject(wert)
                daten = BytesIO()
                writer.write(daten)
                falsch.append(daten.getvalue())
            for daten in falsch:
                (root / "test.pdf").write_bytes(daten)
                stoppt()
            with self.assertRaises(subprocess.CalledProcessError):
                bauen(abgleich, "--slugs", SLUG)

            shutil.copyfile(ROOT / quelle, generator)
            paket.mkdir()
            (paket / "notfall-ordner-kopie.pdf").write_bytes(falsch[5])
            stoppt()
            shutil.rmtree(paket)
            bauen(bau)
            self.assertFalse((root / "downloads/packs").exists())
            self.assertFalse(ausgabe.exists())
            self.assertEqual(list(ziel.iterdir()), [datei])
            # Die echte Download-Funktion muss genau dieses Paket finden.
            node = shutil.which("node")
            self.assertIsNotNone(node, "Node fehlt für die Prüfung der Freigabe")
            subprocess.run([node, ROOT / "tools/pruefe_kit_freigabe.mjs", SLUG], cwd=root,
                           env={"PATH": os.defpath}, check=True, timeout=15)
            print(f"Privater Paketbau geprüft. {len(voll.pages)} A4-Seiten, {len(voll.get_fields())} Formularfelder.")


if __name__ == "__main__":
    unittest.main()
