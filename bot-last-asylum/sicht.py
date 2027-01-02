"""Sehen: Vorlagen finden und rote Abzeichen finden.

Zwei getrennte Wege, weil sie verschiedene Staerken haben:

1. VORLAGEN (`finde`, `finde_alle`) — fuer feste Knoepfe, die immer gleich
   aussehen: "Sammeln", "Hilfe", das Schliessen-Kreuz. Braucht ein Bildchen.

2. ROTE ABZEICHEN (`abzeichen`) — fuer die roten Punkte, die in diesem Spiel an
   allem haengen, was fertig oder einsammelbar ist. Braucht KEINE Vorlage: Rot
   ist Rot. Das ist der robustere Weg, denn die Punkte sitzen nie zweimal an
   derselben Stelle, und ein Vorlagenbild je Gebaeude waere Unsinn.

⚠️ DIE FALLE VON matchTemplate, an der jeder einmal haengenbleibt:
TM_CCOEFF_NORMED liefert auf EINFARBIGEN Flaechen fast beliebige Werte — eine
graue Vorlage findet auf grauem Grund "99 % Uebereinstimmung" an einer zufaelligen
Stelle. Wer nur auf die Zahl schaut, baut einen Bot, der ins Leere tippt. Darum
prueft `finde` zusaetzlich, ob die Vorlage ueberhaupt Struktur hat (Streuung der
Helligkeit), und meldet sonst, dass sie untauglich ist. test_sicht.py haelt genau
das fest.
"""
import numpy as np
import cv2


# --------------------------------------------------------------------------
# 1. Vorlagen
# --------------------------------------------------------------------------
MIN_STREUUNG = 8.0      # Standardabweichung der Graustufen; darunter ist die
                        # Vorlage zu flach, um verlaesslich gefunden zu werden.


class VorlageUntauglich(ValueError):
    pass


def streuung(bild):
    grau = cv2.cvtColor(bild, cv2.COLOR_BGR2GRAY) if bild.ndim == 3 else bild
    return float(grau.std())


def finde(bildschirm, vorlage, schwelle=0.85, pruefe_streuung=True):
    """Beste Fundstelle einer Vorlage.

    Rueckgabe: (x, y, guete) mit x,y als MITTE des Fundes, oder None.
    """
    if pruefe_streuung and streuung(vorlage) < MIN_STREUUNG:
        raise VorlageUntauglich(
            "Diese Vorlage ist zu einfarbig (Streuung %.1f < %.1f). Auf flachen "
            "Flaechen liefert die Mustersuche Zufallstreffer. Schneide die Vorlage "
            "enger um etwas Kontrastreiches (Schrift, Rand, Symbol)." %
            (streuung(vorlage), MIN_STREUUNG)
        )
    vh, vb = vorlage.shape[:2]
    bh, bb = bildschirm.shape[:2]
    if vh > bh or vb > bb:
        return None
    karte = cv2.matchTemplate(bildschirm, vorlage, cv2.TM_CCOEFF_NORMED)
    _, beste, _, ort = cv2.minMaxLoc(karte)
    if beste < schwelle:
        return None
    return (ort[0] + vb // 2, ort[1] + vh // 2, float(beste))


def finde_alle(bildschirm, vorlage, schwelle=0.85, mindestabstand=None):
    """Alle Fundstellen, Doppelfunde am selben Ort zusammengefasst."""
    if streuung(vorlage) < MIN_STREUUNG:
        raise VorlageUntauglich("Vorlage zu einfarbig (Streuung %.1f)." % streuung(vorlage))
    vh, vb = vorlage.shape[:2]
    karte = cv2.matchTemplate(bildschirm, vorlage, cv2.TM_CCOEFF_NORMED)
    ys, xs = np.where(karte >= schwelle)
    kasten = [(int(x), int(y), vb, vh, float(karte[y, x])) for x, y in zip(xs, ys)]
    abstand = mindestabstand if mindestabstand else max(vb, vh) // 2
    return [(x + vb // 2, y + vh // 2, g) for x, y, _, _, g in _entdoppeln(kasten, abstand)]


def _entdoppeln(kasten, abstand):
    """Nahe beieinanderliegende Funde auf den jeweils besten eindampfen."""
    kasten = sorted(kasten, key=lambda k: -k[4])
    behalten = []
    for k in kasten:
        if all(abs(k[0] - b[0]) > abstand or abs(k[1] - b[1]) > abstand for b in behalten):
            behalten.append(k)
    return behalten


# --------------------------------------------------------------------------
# 2. Rote Abzeichen
# --------------------------------------------------------------------------
# Rot liegt im HSV-Farbkreis an beiden Enden, darum zwei Bereiche.
ROT_UNTEN = ((0, 150, 110), (10, 255, 255))
ROT_OBEN = ((170, 150, 110), (180, 255, 255))

# Anteil der Bildflaeche, den ein Abzeichen belegt. An echten Spielbildern
# gemessen (520x887): Post-Punkte 0,048 %, Reiter-Punkt 0,069 %, das
# faelschlich erkannte orange Fahnensymbol 0,217 %. Die Obergrenze trennt
# sauber zwischen beidem und waechst mit der Aufloesung mit.
ANTEIL_MIN = 0.00004
ANTEIL_MAX = 0.0012


def abzeichen(bildschirm, min_flaeche=None, max_flaeche=None, rundheit=0.55):
    """Findet rote Abzeichen (die Punkte, die "da ist etwas Neues" bedeuten).

    Braucht KEINE Vorlage und ueberlebt darum jedes Spiel-Update, das nur
    Knoepfe umfaerbt oder verschiebt.

    ⚠️ Die Flaechengrenzen sind ANTEILE am Bild, nicht feste Pixel. Gemessen
    an echten Bildern: ein Abzeichen belegt rund 0,05 % bis 0,07 % der Flaeche.
    Feste Pixelwerte waeren falsch, sobald der Emulator eine andere Aufloesung
    hat — bei doppelter Breite ist dasselbe Abzeichen viermal so gross.
    """
    hoehe, breite = bildschirm.shape[:2]
    bildflaeche = float(hoehe * breite)
    if min_flaeche is None:
        min_flaeche = max(12.0, ANTEIL_MIN * bildflaeche)
    if max_flaeche is None:
        max_flaeche = ANTEIL_MAX * bildflaeche

    hsv = cv2.cvtColor(bildschirm, cv2.COLOR_BGR2HSV)
    maske = cv2.bitwise_or(
        cv2.inRange(hsv, np.array(ROT_UNTEN[0]), np.array(ROT_UNTEN[1])),
        cv2.inRange(hsv, np.array(ROT_OBEN[0]), np.array(ROT_OBEN[1])),
    )
    kern = np.ones((3, 3), np.uint8)
    maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, kern)

    konturen, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    treffer = []
    for k in konturen:
        flaeche = cv2.contourArea(k)
        if flaeche < min_flaeche or flaeche > max_flaeche:
            continue
        (mx, my), r = cv2.minEnclosingCircle(k)
        if r <= 0:
            continue
        # Rundheit: ein Abzeichen ist ein Kreis. Rote Daecher, Fahnen und
        # Feuer sind laenglich oder zackig und fallen hier heraus.
        if flaeche / (np.pi * r * r) < rundheit:
            continue
        treffer.append((int(mx), int(my), float(flaeche)))
    treffer.sort(key=lambda t: (t[1], t[0]))
    return treffer


# --------------------------------------------------------------------------
# Farbige Knoepfe (z. B. das gruene "Abholen") — ebenfalls ohne Vorlage.
# --------------------------------------------------------------------------
# An einem echten Bild gemessen (483x886, Tagesquests): der gruene Knopf ist
# 125x44 Pixel, fuellt sein Rechteck zu 95 % und belegt 1,23 % des Bildes.
# Die blauen "Los"-Knoepfe sind 126x45 bei 95 % — geometrisch GLEICH. Nur die
# Farbe trennt sie, darum steht der Farbton hier an erster Stelle.
FARBEN = {
    "gruen": ((35, 80, 80), (85, 255, 255)),
    "blau": ((95, 80, 80), (130, 255, 255)),
    "gelb": ((20, 110, 120), (33, 255, 255)),
}
ANTEIL_KNOPF_MIN = 0.004
ANTEIL_KNOPF_MAX = 0.05


def knoepfe(bildschirm, farbe="gruen", min_anteil=ANTEIL_KNOPF_MIN,
            max_anteil=ANTEIL_KNOPF_MAX, min_fuellung=0.80,
            seitenverhaeltnis=(1.4, 6.0)):
    """Findet farbige, rechteckige Knoepfe. Gibt [(x, y, flaeche), ...] zurueck.

    Die drei Filter machen zusammen die Arbeit, einzeln taugt keiner:
      Farbe       trennt "Abholen" von "Los",
      Anteil      wirft die grosse Hintergrundflaeche des Fensters hinaus
                  (gemessen 16 % des Bildes — ein Knopf hat 1,2 %),
      Fuellung    wirft alles hinaus, was kein Rechteck ist,
      Seitenverh. wirft die Kopfleiste hinaus (gemessen 10:1 statt 2,8:1).
    """
    if farbe not in FARBEN:
        raise ValueError("Unbekannte Farbe %r — bekannt sind %s"
                         % (farbe, ", ".join(sorted(FARBEN))))
    hoehe, breite = bildschirm.shape[:2]
    bildflaeche = float(hoehe * breite)
    lo, hi = FARBEN[farbe]

    hsv = cv2.cvtColor(bildschirm, cv2.COLOR_BGR2HSV)
    maske = cv2.inRange(hsv, np.array(lo), np.array(hi))
    maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))

    konturen, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    treffer = []
    for k in konturen:
        flaeche = cv2.contourArea(k)
        anteil = flaeche / bildflaeche
        if anteil < min_anteil or anteil > max_anteil:
            continue
        x, y, bw, bh = cv2.boundingRect(k)
        if bh <= 0 or bw <= 0:
            continue
        if flaeche / float(bw * bh) < min_fuellung:
            continue
        sv = bw / float(bh)
        if sv < seitenverhaeltnis[0] or sv > seitenverhaeltnis[1]:
            continue
        treffer.append((x + bw // 2, y + bh // 2, float(flaeche)))
    treffer.sort(key=lambda t: (t[1], t[0]))
    return treffer


# --------------------------------------------------------------------------
# Marken auf der Weltkarte — ebenfalls ohne Vorlage.
# --------------------------------------------------------------------------
# An einem echten Kartenbild gemessen (460x789): 19 blaue und 25 weisse
# Marken, Flaeche 56 bis 284 Pixel (Median 180), also 0,015 % bis 0,078 % des
# Bildes. Deutlich kleiner als jeder Knopf (1,2 %), darum trennen die Grenzen
# Marken und Knoepfe von selbst.
MARKEN_FARBEN = {
    "blau": ((95, 120, 140), (115, 255, 255)),
    "weiss": ((0, 0, 205), (180, 45, 255)),
    "lila": ((125, 90, 140), (155, 255, 255)),
}
ANTEIL_MARKE_MIN = 0.00012
ANTEIL_MARKE_MAX = 0.0012


def marken(bildschirm, farbe="blau", min_anteil=ANTEIL_MARKE_MIN,
           max_anteil=ANTEIL_MARKE_MAX):
    """Findet die kleinen Standort-Marken der Weltkarte.

    Gibt [(x, y, flaeche), ...] zurueck, sortiert von oben nach unten.

    ⚠️ Was Blau oder Weiss im Spiel bedeutet, sagt dieses Werkzeug NICHT.
    Es zaehlt Marken, es deutet sie nicht. Welche Farbe eine eigene, eine
    verbuendete oder eine freie Kachel ist, muss am Spiel geprueft werden,
    bevor eine Regel darauf tippt.
    """
    if farbe not in MARKEN_FARBEN:
        raise ValueError("Unbekannte Markenfarbe %r — bekannt sind %s"
                         % (farbe, ", ".join(sorted(MARKEN_FARBEN))))
    hoehe, breite = bildschirm.shape[:2]
    bildflaeche = float(hoehe * breite)
    lo, hi = MARKEN_FARBEN[farbe]

    hsv = cv2.cvtColor(bildschirm, cv2.COLOR_BGR2HSV)
    maske = cv2.inRange(hsv, np.array(lo), np.array(hi))
    maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))

    konturen, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    treffer = []
    for k in konturen:
        flaeche = cv2.contourArea(k)
        anteil = flaeche / bildflaeche
        if anteil < min_anteil or anteil > max_anteil:
            continue
        x, y, bw, bh = cv2.boundingRect(k)
        if bh <= 0 or bw <= 0:
            continue
        # Eine Marke ist hoch wie ein Tropfen, nie ein breiter Streifen.
        if bw / float(bh) > 2.2:
            continue
        treffer.append((x + bw // 2, y + bh // 2, float(flaeche)))
    treffer.sort(key=lambda t: (t[1], t[0]))
    return treffer
