"""Nur den Kopierschritt und die Monitorsperre mit Testdateien ausführen."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


class MonitorSeitenbauTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.site = self.root / "_site"
        self.site.mkdir()
        (self.root / "monitor/ausgabe").mkdir(parents=True)
        for name in ("monitor/abos.json", "monitor/verlauf.json", "monitor/ausgabe/test.html"):
            (self.root / name).write_text("privat")
        (self.root / "ki-sichtbarkeit-monitor.html").write_text("öffentlich")
        build = (Path(__file__).resolve().parents[1] / "build-pages.sh").read_text()
        ende = ". | tar -xf - -C _site"
        self.kopie = build[build.index("tar -cf -"):build.index(ende) + len(ende)]
        self.sperre = next(s for s in build.splitlines() if s.startswith("if [ -e _site/monitor ]"))

    def bauen(self):
        return subprocess.run(["bash", "-euo", "pipefail", "-c", self.kopie + "\n" + self.sperre],
                              cwd=self.root, capture_output=True, text=True)

    def test_angebotsseite_ohne_private_dateien(self):
        lauf = self.bauen()
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        self.assertEqual((self.site / "ki-sichtbarkeit-monitor.html").read_text(), "öffentlich")
        self.assertFalse((self.site / "monitor").exists())

    def test_monitor_im_ziel_stoppt_bau(self):
        (self.site / "monitor").mkdir()
        lauf = self.bauen()
        self.assertNotEqual(lauf.returncode, 0)
        self.assertIn("monitor/ ist im Deploy", lauf.stderr)

    def test_cache_leert_alte_monitorquellen_und_keine_lokalen_dateien(self):
        workflow = Path(__file__).resolve().parents[1] / ".github/workflows/cf-deploy-mainsite.yml"
        liste = re.search(r'(?m)^ +((?:\{ )?git ls-files .+?) \| python3 -c "$', workflow.read_text())
        self.assertIsNotNone(liste)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        intern = {"monitor/generate_report.py", "monitor/README.md", "content/werk.html", "intern.md"}
        dateien = intern | {"downloads/test.md", "ki-sichtbarkeit-monitor.html"}
        for datei in dateien:
            (self.root / datei).parent.mkdir(exist_ok=True)
            (self.root / datei).touch()
        subprocess.run(["git", "add", "--", *dateien], cwd=self.root, check=True)
        ausgabe = subprocess.check_output(["bash", "-euo", "pipefail", "-c", liste[1]],
                                          cwd=self.root, text=True)
        self.assertCountEqual(ausgabe.splitlines(), intern)
