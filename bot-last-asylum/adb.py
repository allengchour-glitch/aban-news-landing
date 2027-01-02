"""ADB-Bruecke zu BlueStacks.

Alles, was den Emulator beruehrt, steht hier und NUR hier. Der Rest des Bots
kennt nur Bilder und Koordinaten. So laesst sich die Bilderkennung testen, ohne
dass ein Emulator laeuft — und genau das tut test_sicht.py.

⚠️ `exec-out screencap -p` statt `shell screencap`. Der Unterschied ist nicht
Geschmack: `shell` schickt das PNG durch einen Pseudo-Terminal-Kanal, der unter
Windows jedes 0x0A zu 0x0D 0x0A aufblaest. Das Bild kommt dann als Datenmuell an
und cv2.imdecode gibt None zurueck. `exec-out` umgeht den Kanal.
"""
import subprocess
import time
import numpy as np
import cv2


class AdbFehler(RuntimeError):
    pass


class Geraet:
    def __init__(self, adresse="127.0.0.1:6610", adb="adb", zeitlimit=30):
        self.adresse = adresse
        self.adb = adb
        self.zeitlimit = zeitlimit

    # ---------- unterste Ebene ----------
    def _lauf(self, args, binaer=False):
        befehl = [self.adb, "-s", self.adresse] + args
        try:
            p = subprocess.run(befehl, capture_output=True, timeout=self.zeitlimit)
        except FileNotFoundError:
            raise AdbFehler(
                "adb wurde nicht gefunden. Installiere die Android-Platform-Tools "
                "und lege sie in den PATH."
            )
        except subprocess.TimeoutExpired:
            raise AdbFehler("adb hat nicht innerhalb von %d s geantwortet." % self.zeitlimit)
        if p.returncode != 0:
            raise AdbFehler(
                "adb %s schlug fehl: %s" % (" ".join(args), p.stderr.decode("utf-8", "replace").strip())
            )
        return p.stdout if binaer else p.stdout.decode("utf-8", "replace")

    def verbinden(self):
        """Stellt die Verbindung her und prueft sie wirklich nach.

        ⚠️ `adb connect` meldet auch dann Erfolg, wenn danach nichts geht —
        es sagt "connected to ..." und das Geraet steht gleich darauf auf
        `offline`. Darum wird hier zusaetzlich `get-state` abgefragt.
        """
        try:
            subprocess.run([self.adb, "connect", self.adresse],
                           capture_output=True, timeout=self.zeitlimit)
        except FileNotFoundError:
            raise AdbFehler("adb wurde nicht gefunden (Android-Platform-Tools fehlen).")
        zustand = self._lauf(["get-state"]).strip()
        if zustand != "device":
            raise AdbFehler(
                "Geraet %s meldet Zustand '%s' statt 'device'. "
                "Ist in BlueStacks unter Erweitert der Schalter "
                "'Agent- & ADB-Zugriff' eingeschaltet und BlueStacks danach neu gestartet?"
                % (self.adresse, zustand)
            )
        return True

    # ---------- sehen ----------
    def bild(self):
        """Ein Bildschirmfoto als BGR-Feld (wie cv2 es erwartet)."""
        roh = self._lauf(["exec-out", "screencap", "-p"], binaer=True)
        if not roh:
            raise AdbFehler("screencap lieferte 0 Bytes.")
        feld = cv2.imdecode(np.frombuffer(roh, dtype=np.uint8), cv2.IMREAD_COLOR)
        if feld is None:
            raise AdbFehler(
                "Das Bildschirmfoto liess sich nicht lesen (%d Bytes). "
                "Meist heisst das, dass die Daten durch einen Terminal-Kanal "
                "verfaelscht wurden — exec-out statt shell verwenden." % len(roh)
            )
        return feld

    def aufloesung(self):
        h, b = self.bild().shape[:2]
        return b, h

    # ---------- handeln ----------
    def tippen(self, x, y):
        self._lauf(["shell", "input", "tap", str(int(x)), str(int(y))])

    def wischen(self, x1, y1, x2, y2, dauer_ms=300):
        self._lauf(["shell", "input", "swipe",
                    str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(int(dauer_ms))])

    def zurueck(self):
        self._lauf(["shell", "input", "keyevent", "4"])

    def app_starten(self, paket):
        self._lauf(["shell", "monkey", "-p", paket, "-c",
                    "android.intent.category.LAUNCHER", "1"])

    def vordergrund(self):
        """Paketname der App, die gerade vorn ist — oder '' wenn unklar."""
        try:
            aus = self._lauf(["shell", "dumpsys", "window", "displays"])
        except AdbFehler:
            return ""
        for zeile in aus.splitlines():
            if "mCurrentFocus" in zeile or "mFocusedApp" in zeile:
                for stueck in zeile.replace("/", " ").split():
                    if "." in stueck and not stueck.endswith(":"):
                        return stueck
        return ""


def warte(sekunden):
    time.sleep(max(0.0, sekunden))
