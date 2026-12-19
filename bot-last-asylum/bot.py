"""Der Bot: eine Schleife, die Regeln abarbeitet.

Die Regeln stehen in einstellungen.json, nicht im Code. Ein neuer Bildschirm
heisst darum: Vorlage aufnehmen, Regel eintragen — kein Programmieren.

Zwei Betriebsarten:
  --probe   erkennt und meldet, tippt aber NICHTS. Immer zuerst so laufen lassen.
  --scharf  tippt wirklich.

Anhalten jederzeit mit Strg+C, oder indem man eine Datei namens STOPP neben
dieses Skript legt — das wirkt auch, wenn das Fenster nicht im Vordergrund ist.

Regeltypen
----------
  vorlage    ein gespeicherter Bildausschnitt wird gesucht und angetippt
  knopf      eine farbige Knopfflaeche (z. B. das gruene "Abholen")
  abzeichen  ein roter Punkt
  marke      eine Standort-Marke der Weltkarte
  folge      mehrere Schritte nacheinander, z. B. Allianz -> Hilfe -> Alle

Jede Regel darf ein "wenn" tragen: eine Bedingung, die im Bild erfuellt sein
muss, sonst wird die Regel uebersprungen. Das ist der wichtigste Schutz
ueberhaupt — ohne ihn tippt eine Regel auch auf einem Bildschirm, fuer den
sie nie gedacht war.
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

    ⚠️ Anteile, nicht Pixel. Sonst muessten alle Regeln neu geschrieben
    werden, sobald die Aufloesung des Emulators sich aendert.
    """
    if not bereich:
        return True
    l, o, r, u = bereich
    return (l * breite) <= x <= (r * breite) and (o * hoehe) <= y <= (u * hoehe)


def suchen(bild, angabe):
    """Sucht, was `angabe` beschreibt. Gibt [(x, y), ...] zurueck.

    Wirft nie — ein unbrauchbarer Eintrag liefert eine leere Liste und einen
    Grund, damit ein Dauerlauf an einer kaputten Regel nicht stirbt.
    """
    hoehe, breite = bild.shape[:2]
    typ = angabe.get("typ", "vorlage")
    grund = None
    roh = []

    if typ == "abzeichen":
        roh = [(x, y) for x, y, _ in sicht.abzeichen(bild)]
    elif typ == "knopf":
        try:
            roh = [(x, y) for x, y, _ in sicht.knoepfe(bild, angabe.get("farbe", "gruen"))]
        except ValueError as e:
            grund = str(e)
    elif typ == "marke":
        try:
            roh = [(x, y) for x, y, _ in sicht.marken(bild, angabe.get("farbe", "blau"))]
        except ValueError as e:
            grund = str(e)
    elif typ == "vorlage":
        vorlage, fehlt = vorlage_laden(angabe.get("datei", ""))
        if vorlage is None:
            grund = "Vorlage %s" % fehlt
        else:
            try:
                fund = sicht.finde(bild, vorlage, float(angabe.get("schwelle", 0.85)))
                roh = [(fund[0], fund[1])] if fund else []
            except sicht.VorlageUntauglich as e:
                grund = "Vorlage untauglich — %s" % e
    else:
        grund = "unbekannter Typ %r" % typ

    bereich = angabe.get("bereich")
    return [(x, y) for x, y in roh if im_bereich(x, y, bereich, breite, hoehe)], grund


class Bot:
    def __init__(self, cfg, scharf=False):
        self.cfg = cfg
        self.scharf = scharf
        self.geraet = adb.Geraet(cfg.get("adb_adresse", "127.0.0.1:6610"))
        self.zuletzt = {}
        self.zaehler = {}
        self.streu = float(cfg.get("tipp_streuung_px", 4))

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

    def _bedingung_erfuellt(self, bild, regel, getan):
        """Prueft das "wenn" einer Regel. Ohne "wenn" gilt die Regel immer."""
        wenn = regel.get("wenn")
        if not wenn:
            return True
        treffer, grund = suchen(bild, wenn)
        if grund:
            getan.append("%s UEBERSPRUNGEN — Bedingung unbrauchbar: %s" % (regel["name"], grund))
            return False
        return bool(treffer) != bool(wenn.get("verneint", False))

    def _rueckweg(self, schritte, getan, name):
        """Nach einem Abbruch zurueck zu einem bekannten Bildschirm.

        Ohne das bliebe der Bot in einem Untermenue stehen und alle folgenden
        Regeln liefen gegen den falschen Bildschirm.
        """
        for _ in range(int(schritte)):
            if self.scharf:
                self.geraet.zurueck()
            time.sleep(0.9)
        if schritte:
            getan.append("%s · Rueckweg: %dx zurueck" % (name, schritte))

    def _folge(self, regel, getan):
        name = regel["name"]
        for nr, schritt in enumerate(regel.get("schritte", []), 1):
            time.sleep(float(schritt.get("vorher_s", 0.8)))
            typ = schritt.get("typ")
            if typ == "warten":
                time.sleep(float(schritt.get("sekunden", 1.0)))
                continue
            if typ == "zurueck":
                if self.scharf:
                    self.geraet.zurueck()
                getan.append("%s · Schritt %d: zurueck" % (name, nr))
                continue

            bild = self.geraet.bild()
            treffer, grund = suchen(bild, schritt)
            if grund:
                getan.append("%s · ABGEBROCHEN bei Schritt %d — %s" % (name, nr, grund))
                self._rueckweg(regel.get("rueckweg", 3), getan, name)
                return False
            if not treffer:
                if schritt.get("darf_fehlen"):
                    getan.append("%s · Schritt %d uebersprungen (nicht da, erlaubt)" % (name, nr))
                    continue
                getan.append("%s · ABGEBROCHEN bei Schritt %d — nichts gefunden" % (name, nr))
                self._rueckweg(regel.get("rueckweg", 3), getan, name)
                return False

            hoechstens = int(schritt.get("hoechstens", 1))
            for x, y in treffer[:hoechstens]:
                self._tippen(x, y, regel)
                getan.append("%s · Schritt %d: (%d|%d)" % (name, nr, x, y))
                time.sleep(float(schritt.get("pause_nach_s", 1.0)))
        self._rueckweg(regel.get("rueckweg_am_ende", 0), getan, name)
        return True

    def runde(self):
        bild = self.geraet.bild()
        getan = []

        for regel in self.cfg.get("regeln", []):
            if not regel.get("aktiv", True) or not self._darf(regel):
                continue
            if not self._bedingung_erfuellt(bild, regel, getan):
                continue

            if regel.get("typ") == "folge":
                self.zuletzt[regel["name"]] = time.time()
                self._folge(regel, getan)
                bild = self.geraet.bild()   # nach einer Folge ist alles anders
                continue

            treffer, grund = suchen(bild, regel)
            if grund:
                getan.append("%s UEBERSPRUNGEN — %s" % (regel["name"], grund))
                continue
            for x, y in treffer[: int(regel.get("hoechstens_je_runde", 1))]:
                self._tippen(x, y, regel)
                getan.append("%s (%d|%d)" % (regel["name"], x, y))
                time.sleep(float(regel.get("pause_nach_s", 1.2)))
                bild = self.geraet.bild()

        return getan

    def laufen(self, minuten):
        ende = time.time() + minuten * 60
        while time.time() < ende:
            if os.path.exists(STOPPDATEI):
                print("STOPP-Datei gefunden — Schluss.")
                break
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
            print("   %-32s %4d" % (name, n))
        if not self.scharf:
            print("\n(PROBELAUF — es wurde nichts angetippt.)")


def am_bild_pruefen(cfg, pfade):
    """Laesst alle Regeln gegen gespeicherte Bilder laufen, ohne Emulator.

    Damit kann man eine Regel pruefen, bevor ADB ueberhaupt eingeschaltet
    ist — und hinterher nachvollziehen, warum der Bot auf einem bestimmten
    Bildschirm etwas getan oder gelassen hat. Es wird nichts angetippt.
    """
    fehler = 0
    for pfad in pfade:
        bild = cv2.imread(pfad, cv2.IMREAD_COLOR)
        if bild is None:
            print("%s — NICHT LESBAR" % pfad)
            fehler += 1
            continue
        hoehe, breite = bild.shape[:2]
        print("\n%s  (%dx%d)" % (os.path.basename(pfad), breite, hoehe))
        for regel in cfg.get("regeln", []):
            name = regel["name"]
            if not regel.get("aktiv", True):
                print("   –  %-34s aus" % name)
                continue
            wenn = regel.get("wenn")
            if wenn:
                w_treffer, w_grund = suchen(bild, wenn)
                if w_grund:
                    print("   ?  %-34s Bedingung unbrauchbar: %s" % (name, w_grund))
                    continue
                if bool(w_treffer) == bool(wenn.get("verneint", False)):
                    print("   –  %-34s Bedingung nicht erfuellt" % name)
                    continue
            if regel.get("typ") == "folge":
                erst = (regel.get("schritte") or [{}])[0]
                treffer, grund = suchen(bild, erst)
                print("   %s  %-34s Folge, erster Schritt: %s"
                      % ("▶" if treffer else "–", name,
                         grund or ("%d Treffer" % len(treffer))))
                continue
            treffer, grund = suchen(bild, regel)
            if grund:
                print("   ?  %-34s %s" % (name, grund))
                continue
            if treffer:
                wuerde = treffer[: int(regel.get("hoechstens_je_runde", 1))]
                print("   ▶  %-34s wuerde tippen: %s%s"
                      % (name, ", ".join("(%d|%d)" % t for t in wuerde),
                         "" if len(treffer) == len(wuerde) else "  (von %d gefunden)" % len(treffer)))
            else:
                print("   –  %-34s nichts gefunden" % name)
    return fehler


def main():
    p = argparse.ArgumentParser(description="Bot fuer das Aufbauspiel in BlueStacks")
    p.add_argument("--bild", nargs="+", metavar="DATEI",
                   help="Regeln gegen gespeicherte Bilder pruefen, ohne Emulator "
                        "und ohne zu tippen")
    p.add_argument("--scharf", action="store_true", help="wirklich tippen (sonst nur erkennen)")
    p.add_argument("--minuten", type=float, default=10, help="Laufzeit in Minuten")
    p.add_argument("--einstellungen", default=os.path.join(HIER, "einstellungen.json"))
    a = p.parse_args()

    cfg = einstellungen_laden(a.einstellungen)

    if a.bild:
        print("Regeln gegen %d Bild(er) — es wird NICHTS angetippt." % len(a.bild))
        print("   ▶ = wuerde tippen   – = nichts   ? = Regel unbrauchbar")
        sys.exit(1 if am_bild_pruefen(cfg, a.bild) else 0)

    if os.path.exists(STOPPDATEI):
        os.remove(STOPPDATEI)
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
    aktiv = [r["name"] for r in cfg.get("regeln", []) if r.get("aktiv", True)]
    print("Aktive Regeln: %s" % (", ".join(aktiv) if aktiv else "keine"))
    print("Betrieb: %s · Laufzeit %g min · Abbruch mit Strg+C oder Datei STOPP\n"
          % ("SCHARF" if a.scharf else "PROBE (tippt nichts)", a.minuten))
    try:
        bot.laufen(a.minuten)
    except KeyboardInterrupt:
        print("\nAbgebrochen.")


if __name__ == "__main__":
    main()
