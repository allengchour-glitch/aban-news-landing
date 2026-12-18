"""Der Bot: eine Schleife, die Regeln abarbeitet.

Die Regeln stehen in einstellungen.json, nicht im Code. Ein neuer Bildschirm
heisst darum: Vorlage aufnehmen, Regel eintragen — kein Programmieren.

Zwei Betriebsarten:
  --probe   erkennt und meldet, tippt aber NICHTS. Immer zuerst so laufen lassen.
  --scharf  tippt wirklich.

Anhalten jederzeit mit Strg+C, oder indem man eine Datei namens STOPP neben
dieses Skript legt — das wirkt auch, wenn das Fenster nicht im Vordergrund ist.
"""
import argparse
import json
import os
import random
import sys
import time

import cv2

import adb
import sicht

HIER = os.path.dirname(os.path.abspath(__file__))
STOPPDATEI = os.path.join(HIER, "STOPP")


def einstellungen_laden(pfad):
    with open(pfad, encoding="utf-8") as f:
        return json.load(f)


def vorlage_laden(datei):
    pfad = datei if os.path.isabs(datei) else os.path.join(HIER, "vorlagen", datei)
    if not os.path.exists(pfad):
        return None, "fehlt (%s)" % pfad
    bild = cv2.imread(pfad, cv2.IMREAD_COLOR)
    if bild is None:
        return None, "nicht lesbar (%s)" % pfad
    return bild, None


def im_bereich(x, y, bereich, breite, hoehe):
    """bereich ist [links, oben, rechts, unten] in ANTEILEN 0..1, oder None.

    ⚠️ Anteile, nicht Pixel. Sonst muessten alle Regeln neu geschrieben werden,
    sobald die Aufloesung des Emulators sich aendert.
    """
    if not bereich:
        return True
    l, o, r, u = bereich
    return (l * breite) <= x <= (r * breite) and (o * hoehe) <= y <= (u * hoehe)


class Bot:
    def __init__(self, cfg, scharf=False):
        self.cfg = cfg
        self.scharf = scharf
        self.geraet = adb.Geraet(cfg.get("adb_adresse", "127.0.0.1:6610"))
        self.zuletzt = {}          # Regelname -> Zeitpunkt der letzten Ausfuehrung
        self.zaehler = {}
        self.streu = float(cfg.get("tipp_streuung_px", 4))

    # ---------- Hilfen ----------
    def _darf(self, regel):
        abstand = float(regel.get("hoechstens_alle_s", 0))
        if abstand <= 0:
            return True
        return (time.time() - self.zuletzt.get(regel["name"], 0)) >= abstand

    def _tippen(self, x, y, regel):
        """Tippt mit kleiner Streuung — nie zweimal exakt denselben Pixel.

        Das ist keine Kosmetik: immer derselbe Pixel ist das auffaelligste
        Muster, das eine Automatik hinterlaesst.
        """
        dx = random.uniform(-self.streu, self.streu)
        dy = random.uniform(-self.streu, self.streu)
        if self.scharf:
            self.geraet.tippen(x + dx, y + dy)
        self.zuletzt[regel["name"]] = time.time()
        self.zaehler[regel["name"]] = self.zaehler.get(regel["name"], 0) + 1

    # ---------- eine Runde ----------
    def runde(self):
        bild = self.geraet.bild()
        hoehe, breite = bild.shape[:2]
        getan = []

        for regel in self.cfg.get("regeln", []):
            if not regel.get("aktiv", True) or not self._darf(regel):
                continue

            if regel.get("typ") == "abzeichen":
                treffer = sicht.abzeichen(
                    bild,
                    min_flaeche=regel.get("min_flaeche", 18),
                    max_flaeche=regel.get("max_flaeche", 1400),
                )
                treffer = [t for t in treffer if im_bereich(t[0], t[1], regel.get("bereich"), breite, hoehe)]
                if not treffer:
                    continue
                for x, y, _ in treffer[: int(regel.get("hoechstens_je_runde", 1))]:
                    self._tippen(x, y, regel)
                    getan.append("%s (%d|%d)" % (regel["name"], x, y))
                    time.sleep(float(regel.get("pause_nach_s", 1.2)))
                continue

            if regel.get("typ") == "knopf":
                treffer = sicht.knoepfe(bild, regel.get("farbe", "gruen"))
                treffer = [t for t in treffer if im_bereich(t[0], t[1], regel.get("bereich"), breite, hoehe)]
                for x, y, _ in treffer[: int(regel.get("hoechstens_je_runde", 1))]:
                    self._tippen(x, y, regel)
                    getan.append("%s (%d|%d)" % (regel["name"], x, y))
                    time.sleep(float(regel.get("pause_nach_s", 1.2)))
                continue

            vorlage, fehler = vorlage_laden(regel.get("datei", ""))
            if vorlage is None:
                getan.append("%s UEBERSPRUNGEN — Vorlage %s" % (regel["name"], fehler))
                continue
            try:
                fund = sicht.finde(bild, vorlage, float(regel.get("schwelle", 0.85)))
            except sicht.VorlageUntauglich as e:
                getan.append("%s UNTAUGLICH — %s" % (regel["name"], e))
                continue
            if not fund:
                continue
            x, y, guete = fund
            if not im_bereich(x, y, regel.get("bereich"), breite, hoehe):
                continue
            self._tippen(x, y, regel)
            getan.append("%s (%d|%d) Guete %.2f" % (regel["name"], x, y, guete))
            time.sleep(float(regel.get("pause_nach_s", 1.2)))

        return getan

    # ---------- Dauerlauf ----------
    def laufen(self, minuten):
        ende = time.time() + minuten * 60
        runde = 0
        while time.time() < ende:
            if os.path.exists(STOPPDATEI):
                print("STOPP-Datei gefunden — Schluss.")
                break
            runde += 1
            try:
                getan = self.runde()
            except adb.AdbFehler as e:
                print("ADB-Fehler: %s" % e)
                print("Warte 20 s und versuche es noch einmal.")
                time.sleep(20)
                continue
            marke = time.strftime("%H:%M:%S")
            if getan:
                for g in getan:
                    print("%s  %s%s" % (marke, "" if self.scharf else "[PROBE] ", g))
            else:
                print("%s  nichts zu tun" % marke)
            pause = float(self.cfg.get("rundenpause_s", 8))
            time.sleep(pause * random.uniform(0.8, 1.35))
        print("\nFertig. Ausgefuehrt je Regel:")
        for name, n in sorted(self.zaehler.items(), key=lambda t: -t[1]):
            print("   %-28s %4d" % (name, n))
        if not self.scharf:
            print("\n(PROBELAUF — es wurde nichts angetippt.)")


def main():
    p = argparse.ArgumentParser(description="Bot fuer das Aufbauspiel in BlueStacks")
    p.add_argument("--scharf", action="store_true", help="wirklich tippen (sonst nur erkennen)")
    p.add_argument("--minuten", type=float, default=10, help="Laufzeit in Minuten")
    p.add_argument("--einstellungen", default=os.path.join(HIER, "einstellungen.json"))
    a = p.parse_args()

    if os.path.exists(STOPPDATEI):
        os.remove(STOPPDATEI)

    cfg = einstellungen_laden(a.einstellungen)
    bot = Bot(cfg, scharf=a.scharf)
    try:
        bot.geraet.verbinden()
    except adb.AdbFehler as e:
        print("Keine Verbindung: %s" % e)
        sys.exit(1)
    b, h = bot.geraet.aufloesung()
    print("Verbunden mit %s — Bildschirm %dx%d" % (bot.geraet.adresse, b, h))
    erwartet = cfg.get("aufloesung")
    if erwartet and [b, h] != list(erwartet):
        print("⚠️  Die Aufloesung weicht von der ab, mit der die Vorlagen geschnitten "
              "wurden (%dx%d). Vorlagen passen dann nicht mehr — entweder BlueStacks "
              "zurueckstellen oder die Vorlagen neu aufnehmen." % (erwartet[0], erwartet[1]))
    print("Betrieb: %s · Laufzeit %g min · Abbruch mit Strg+C oder Datei STOPP\n"
          % ("SCHARF" if a.scharf else "PROBE (tippt nichts)", a.minuten))
    try:
        bot.laufen(a.minuten)
    except KeyboardInterrupt:
        print("\nAbgebrochen.")


if __name__ == "__main__":
    main()
