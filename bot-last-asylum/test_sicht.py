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

print("\n5) Bereiche sind Anteile, nicht Pixel")
pruefe("Punkt im Bereich", bot.im_bereich(450, 250, [0.75, 0.15, 1.0, 0.85], 500, 900), True)
pruefe("Punkt ausserhalb", bot.im_bereich(100, 250, [0.75, 0.15, 1.0, 0.85], 500, 900), False)
pruefe("ohne Bereich gilt alles", bot.im_bereich(1, 1, None, 500, 900), True)
pruefe("derselbe Anteil bei doppelter Aufloesung",
       bot.im_bereich(900, 500, [0.75, 0.15, 1.0, 0.85], 1000, 1800), True)

if fehler:
    print("\nFEHLGESCHLAGEN: %d von %d — %s" % (len(fehler), gezaehlt[0], ", ".join(fehler)))
else:
    print("\nALLES GRUEN — %d von %d Pruefungen bestanden." % (gezaehlt[0], gezaehlt[0]))
sys.exit(1 if fehler else 0)
