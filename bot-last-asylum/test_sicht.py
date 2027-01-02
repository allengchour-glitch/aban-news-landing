"""Selbsttest. Laeuft ohne Emulator und ohne Spielbilder.

   python3 test_sicht.py

Jede Pruefung hat eine GEGENPROBE: es genuegt nicht, dass etwas gefunden
wird — es muss auch nichts gefunden werden, wo nichts ist. Ein Messgeraet,
das immer "ja" sagt, ist wertlos.
"""
import sys

import cv2
import numpy as np

import bot
import sicht

fehler = []
gezaehlt = [0]


def pruefe(name, ist, soll):
    gezaehlt[0] += 1
    ok = ist == soll
    print("  %s %-52s ist=%-6s soll=%s" % ("✅" if ok else "❌", name, ist, soll))
    if not ok:
        fehler.append(name)


def rauschen(h, b, saat):
    r = np.random.RandomState(saat)
    return r.randint(0, 255, (h, b, 3), dtype=np.uint8)


print("\n1) Streuung — misst, ob eine Vorlage ueberhaupt Struktur hat")
pruefe("einfarbige Flaeche ist untauglich", sicht.streuung(np.full((40, 40, 3), 200, np.uint8)) < sicht.MIN_STREUUNG, True)
pruefe("Rauschen ist tauglich", sicht.streuung(rauschen(40, 40, 1)) > sicht.MIN_STREUUNG, True)

print("\n2) Vorlagensuche")
szene = rauschen(400, 300, 7)
marke = rauschen(30, 40, 99)
szene[120:150, 80:120] = marke
fund = sicht.finde(szene, marke, 0.9)
pruefe("findet die Marke an der richtigen Stelle", fund[:2] if fund else None, (100, 135))
pruefe("findet nichts in einer fremden Szene", sicht.finde(rauschen(400, 300, 8), marke, 0.9), None)
try:
    sicht.finde(szene, np.full((20, 20, 3), 128, np.uint8))
    pruefe("einfarbige Vorlage wird abgelehnt", False, True)
except sicht.VorlageUntauglich:
    pruefe("einfarbige Vorlage wird abgelehnt", True, True)
# ⚠️ Das ist die Falle, die MIN_STREUUNG abfaengt: eine einfarbige Vorlage
# erreicht mit TM_CCOEFF_NORMED auf glatten Flaechen Werte nahe 1,0 und wuerde
# den Bot an einer beliebigen Stelle tippen lassen.
pruefe("... und wuerde sonst falsch 'passen'",
       bool(sicht.finde(np.full((200, 200, 3), 128, np.uint8), np.full((20, 20, 3), 128, np.uint8),
                        0.9, pruefe_streuung=False)), True)

print("\n3) Rote Abzeichen (ohne Vorlage)")
leer = np.full((900, 500, 3), 90, np.uint8)
mit = leer.copy()
cv2.circle(mit, (430, 250), 9, (40, 40, 220), -1)
cv2.circle(mit, (430, 500), 9, (40, 40, 220), -1)
pruefe("zwei gesetzte Punkte werden gefunden", len(sicht.abzeichen(mit)), 2)
pruefe("GEGENPROBE leere Seite", len(sicht.abzeichen(leer)), 0)
pruefe("GEGENPROBE ganz rotes Bild", len(sicht.abzeichen(np.full((900, 500, 3), (40, 40, 220), np.uint8))), 0)
laenglich = leer.copy()
cv2.rectangle(laenglich, (100, 300), (260, 316), (40, 40, 220), -1)
pruefe("GEGENPROBE roter Balken ist kein Abzeichen", len(sicht.abzeichen(laenglich)), 0)
gross = cv2.resize(mit, None, fx=2.1, fy=2.1, interpolation=cv2.INTER_CUBIC)
# ⚠️ Diese Pruefung haelt die Flaechengrenzen als ANTEILE fest. Mit festen
# Pixelwerten faende der Bot auf einem hoeher aufgeloesten Emulator nichts.
pruefe("2,1x groesseres Bild liefert dieselbe Zahl", len(sicht.abzeichen(gross)), 2)

print("\n4) Farbige Knoepfe (ohne Vorlage)")
seite = np.full((886, 483, 3), 200, np.uint8)
cv2.rectangle(seite, (318, 376), (443, 420), (90, 190, 90), -1)   # gruen
cv2.rectangle(seite, (318, 506), (444, 551), (200, 130, 60), -1)  # blau
pruefe("findet genau den gruenen Knopf", len(sicht.knoepfe(seite, "gruen")), 1)
pruefe("GEGENPROBE blau wird nicht gruen", len(sicht.knoepfe(seite, "blau")), 1)
riesig = np.full((886, 483, 3), 200, np.uint8)
cv2.rectangle(riesig, (10, 10), (470, 600), (90, 190, 90), -1)
pruefe("GEGENPROBE grosse Flaeche ist kein Knopf", len(sicht.knoepfe(riesig, "gruen")), 0)
leiste = np.full((886, 483, 3), 200, np.uint8)
cv2.rectangle(leiste, (5, 20), (478, 62), (90, 190, 90), -1)
pruefe("GEGENPROBE Kopfleiste ist kein Knopf", len(sicht.knoepfe(leiste, "gruen")), 0)
try:
    sicht.knoepfe(seite, "tuerkis")
    pruefe("unbekannte Farbe wird abgelehnt", False, True)
except ValueError:
    pruefe("unbekannte Farbe wird abgelehnt", True, True)

print("\n5) Kartenmarken")
karte = np.full((789, 460, 3), (60, 120, 60), np.uint8)
for mx, my in ((100, 200), (150, 260), (300, 400)):
    cv2.circle(karte, (mx, my), 7, (230, 150, 40), -1)
pruefe("drei Marken werden gefunden", len(sicht.marken(karte, "blau")), 3)
pruefe("GEGENPROBE leere Wiese", len(sicht.marken(np.full((789, 460, 3), (60, 120, 60), np.uint8), "blau")), 0)
breit = np.full((789, 460, 3), (60, 120, 60), np.uint8)
cv2.rectangle(breit, (80, 300), (200, 318), (230, 150, 40), -1)
pruefe("GEGENPROBE blauer Streifen ist keine Marke", len(sicht.marken(breit, "blau")), 0)
try:
    sicht.marken(karte, "pink")
    pruefe("unbekannte Markenfarbe wird abgelehnt", False, True)
except ValueError:
    pruefe("unbekannte Markenfarbe wird abgelehnt", True, True)

print("\n6) Bereiche sind Anteile, nicht Pixel")
pruefe("Punkt im Bereich", bot.im_bereich(450, 250, [0.75, 0.15, 1.0, 0.85], 500, 900), True)
pruefe("Punkt ausserhalb", bot.im_bereich(100, 250, [0.75, 0.15, 1.0, 0.85], 500, 900), False)
pruefe("ohne Bereich gilt alles", bot.im_bereich(1, 1, None, 500, 900), True)
pruefe("derselbe Anteil bei doppelter Aufloesung",
       bot.im_bereich(900, 500, [0.75, 0.15, 1.0, 0.85], 1000, 1800), True)


print("\n7) Regelwerk: Bedingung, Bereich, Folge")


class AttrappeGeraet(object):
    """Ein Geraet, das vorgegebene Bilder liefert und Tipps mitschreibt."""

    def __init__(self, bilder):
        self.bilder = list(bilder)
        self.getippt = []
        self.zurueck_gezaehlt = 0
        self.adresse = "attrappe"

    def bild(self):
        return self.bilder[0] if len(self.bilder) == 1 else self.bilder.pop(0)

    def tippen(self, x, y):
        self.getippt.append((int(x), int(y)))

    def zurueck(self):
        self.zurueck_gezaehlt += 1


def baue(regeln, bilder, scharf=True):
    b = bot.Bot({"regeln": regeln, "rundenpause_s": 0}, scharf=scharf)
    b.geraet = AttrappeGeraet(bilder)
    return b


seite_gruen = np.full((886, 483, 3), 200, np.uint8)
cv2.rectangle(seite_gruen, (318, 376), (443, 420), (90, 190, 90), -1)
seite_leer = np.full((886, 483, 3), 200, np.uint8)

b = baue([{"name": "gruen", "typ": "knopf", "farbe": "gruen", "pause_nach_s": 0}], [seite_gruen, seite_gruen])
b.runde()
pruefe("Knopfregel tippt den gruenen Knopf", len(b.geraet.getippt), 1)

b = baue([{"name": "gruen", "typ": "knopf", "farbe": "gruen", "pause_nach_s": 0}], [seite_leer])
b.runde()
pruefe("GEGENPROBE kein Knopf, kein Tipp", len(b.geraet.getippt), 0)

# ⚠️ Die wichtigste Pruefung: ohne "wenn" tippt eine Regel auch dort, wo sie
# nie gedacht war. Mit "wenn" bleibt sie still.
b = baue([{"name": "gruen", "typ": "knopf", "farbe": "gruen", "pause_nach_s": 0,
           "wenn": {"typ": "marke", "farbe": "blau"}}], [seite_gruen])
b.runde()
pruefe("Bedingung nicht erfuellt -> kein Tipp", len(b.geraet.getippt), 0)

karte_gruen = seite_gruen.copy()
cv2.circle(karte_gruen, (100, 200), 7, (230, 150, 40), -1)
b = baue([{"name": "gruen", "typ": "knopf", "farbe": "gruen", "pause_nach_s": 0,
           "wenn": {"typ": "marke", "farbe": "blau"}}], [karte_gruen, karte_gruen])
b.runde()
pruefe("Bedingung erfuellt -> Tipp", len(b.geraet.getippt), 1)

b = baue([{"name": "gruen", "typ": "knopf", "farbe": "gruen", "pause_nach_s": 0,
           "bereich": [0.0, 0.0, 0.3, 1.0]}], [seite_gruen])
b.runde()
pruefe("Bereich schliesst den Knopf aus", len(b.geraet.getippt), 0)

b = baue([{"name": "fehlt", "typ": "vorlage", "datei": "gibtsnicht.png"}], [seite_gruen])
meldung = b.runde()
pruefe("fehlende Vorlage wird gemeldet statt zu stuerzen",
       any("UEBERSPRUNGEN" in m for m in meldung), True)

folge = {"name": "Folge", "typ": "folge", "rueckweg": 2,
         "schritte": [{"typ": "knopf", "farbe": "gruen", "vorher_s": 0, "pause_nach_s": 0},
                      {"typ": "knopf", "farbe": "gruen", "vorher_s": 0, "pause_nach_s": 0}]}
b = baue([folge], [seite_gruen, seite_gruen, seite_gruen, seite_gruen])
b.runde()
pruefe("Folge tippt beide Schritte", len(b.geraet.getippt), 2)

b = baue([folge], [seite_gruen, seite_gruen, seite_leer, seite_leer])
meldung = b.runde()
pruefe("Folge bricht ab, wenn Schritt 2 fehlt", len(b.geraet.getippt), 1)
# ⚠️ Ohne Rueckweg bliebe der Bot im Untermenue stehen und alle folgenden
# Regeln liefen gegen den falschen Bildschirm.
pruefe("... und geht den Rueckweg", b.geraet.zurueck_gezaehlt, 2)
pruefe("... und meldet den Abbruch", any("ABGEBROCHEN" in m for m in meldung), True)

b = baue([{"name": "gruen", "typ": "knopf", "farbe": "gruen", "pause_nach_s": 0}],
         [seite_gruen, seite_gruen], scharf=False)
b.runde()
pruefe("PROBELAUF tippt nichts", len(b.geraet.getippt), 0)

if fehler:
    print("\nFEHLGESCHLAGEN: %d von %d — %s" % (len(fehler), gezaehlt[0], ", ".join(fehler)))
else:
    print("\nALLES GRUEN — %d von %d Pruefungen bestanden." % (gezaehlt[0], gezaehlt[0]))
sys.exit(1 if fehler else 0)
