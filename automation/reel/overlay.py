#!/usr/bin/env python3
"""overlay.py — Text-Ebenen fuer Reels als PNG (PIL), weil die statische ffmpeg-Fassung im Container
KEIN drawtext hat (gemessen 22.09.2026: `ffmpeg -filters` ohne drawtext; die alte make_reel.sh konnte
hier gar nicht rendern). Vorteil: echte Typografie, Zeilenumbruch, weiche Schatten.
Aufruf: overlay.py <static.png> <hook.png> "<Titel 1>" "<Titel 2>" "<Preis>" "<Hook>" [<info.png>] [<schluss.png>]

WERBESTIL 20.12.2026 (dropship/WERBESTIL-1912.md §4):
  * Ebenen zeitlich trennbar (Punkt 1-2). Ohne 7. Argument wie bisher (static.png = Info-Ebene: Marke-Kopfleiste, Titel,
    Preis, Fusszeile; hook.png = nur Hook). Mit 7. Argument <info.png> liegt die Info-Ebene dort, static.png wird leer
    (transparent) geschrieben; make_reel.sh blendet info.png ab 1,5 s ein, hook.png steht ab 0 s und liegt obenauf.
  * Mit 8. Argument <schluss.png>: Schlusskarte (Punkt 13) fuer die letzten ~1,5 s — Marke, Preis in CHF,
    «Gratis ab CHF 50 · Klarna & TWINT», «Link in Bio · luxestyle.ch». Ein Lieferzeit-Satz NUR wenn die Umgebungs-
    variable LIEFERZEIT gesetzt ist (z. B. LIEFERZEIT="Lieferung 10–20 Werktage"); Standard AUS, weil Ware ab
    Schweizer Lager schneller ist und nicht jede Ware gleich lang braucht. Nie «nur heute», nie ein Rabatt.
  * Hook hart <= 40 Zeichen (Wortgrenze, nie «…»), Ziel <= 24 (Messgroesse). Fusszeile 40 px Bold, <= 2 Zeilen.
  * Titel (Punkt 4): mindestens so gross wie der Preis; passt eine Zeile nicht, wird die SCHRIFT kleiner oder der
    Titel auf bis zu drei Zeilen umgebrochen — nie «…», nie ein Wort abgeschnitten oder weggelassen.
  * Farben (Punkt 5) nur im Block «Farben» unten; dunkle Balken einheitlich Alpha 153 (0,6); Bordeaux nur Schlusskarte.
  * Schrift (Punkt 6): Inter Display (SIL OFL 1.1, fonts/OFL.txt) fuer Hook/Titel/Preis/Fusszeile, Serif nur fuer die
    Marke (DejaVu Serif, Markenschrift = Betreiber-Entscheid). Fehlt die Inter-Datei, faellt alles auf DejaVu zurueck;
    fehlt in Inter eine Glyphe, wird DIESE Zeile in DejaVu gesetzt (kein leeres Kaestchen).
  * F_BOLD/F_REG/F_SERIF bleiben DejaVu: schnitt.py, promo_montage.py, bild_reel.py und schnitt_test.py importieren sie.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter  # noqa: F401  (ImageFilter: Altaufrufer)
W, H = 1080, 1920
HIER = os.path.dirname(os.path.abspath(__file__))
# Altaufrufer (schnitt.py, promo_montage.py, bild_reel.py, schnitt_test.py) — unveraendert DejaVu
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def _erste(*pfade):
    for p in pfade:
        if p and os.path.isfile(p):
            return p
    return pfade[-1]


# Werbestil-Schriften: Repo-Kopie zuerst, dann Systempaket fonts-inter, dann DejaVu (Rueckfall)
F_SANS_XB = _erste(os.path.join(HIER, "fonts", "InterDisplay-ExtraBold.otf"),
                   "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf", F_BOLD)
F_SANS_B = _erste(os.path.join(HIER, "fonts", "InterDisplay-Bold.otf"),
                  "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", F_BOLD)
F_MARKE = F_SERIF   # Serif nur fuer die Marke

# --- Farben (EINE Stelle; Palette WERBESTIL-1912 R10) ------------------------------------------------------
TINTE = (20, 20, 20)            # #141414 Balken, Textbox
WEISS = (255, 255, 255)         # Hook, Titel
GOLD_RGB = (245, 214, 122)      # #F5D67A Preis, Markenstrich
SAND = (239, 230, 216)          # #EFE6D8 (Karussell; im Reel unbenutzt)
BORDEAUX = (142, 27, 45)        # #8E1B2D Signal — NUR Schlusskarte
HELLGRAU = (235, 235, 235)      # #EBEBEB Fusszeile
SCHWARZ = (0, 0, 0)
BALKEN_ALPHA = 153              # 0,6 — alle dunklen Balken (vorher 140/165/168)
SCHLUSS_ALPHA = 235             # Schlusskarte deckend genug, dass Gold/Weiss auf hellem Video lesbar bleiben
SCHATTEN_ALPHA = 160
GOLD = GOLD_RGB + (255,)
WHITE = WEISS + (255,)
GRAU = HELLGRAU + (255,)
SCHATTEN = SCHWARZ + (SCHATTEN_ALPHA,)
BALKEN = TINTE + (BALKEN_ALPHA,)
KARTE = BORDEAUX + (SCHLUSS_ALPHA,)
LEER = (0, 0, 0, 0)
# --- Ende Farben --------------------------------------------------------------------------------------------

_FONTS = {}


def font(p, s):
    k = (p, int(s))
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(p, int(s))
    return _FONTS[k]


_NOTDEF = {}


def glyphen_ok(f, s):
    """True, wenn jede Glyphe von s in Schrift f existiert (PIL zeichnet sonst das .notdef-Kaestchen)."""
    k = (getattr(f, "path", ""), getattr(f, "size", 0))
    if k not in _NOTDEF:
        _NOTDEF[k] = bytes(f.getmask("\U000F0000"))
    return all(ch.isspace() or bytes(f.getmask(ch)) != _NOTDEF[k] for ch in s)


def sicher(f, s):
    """Schrift fuer s: f, oder DejaVu Bold in gleicher Groesse, wenn f eine Glyphe fehlt (kein leeres Kaestchen)."""
    if glyphen_ok(f, s):
        return f
    return font(F_BOLD, getattr(f, "size", 40))


def text_c(draw, y, s, f, fill, shadow=True):
    s = ohne_emoji(s); f = sicher(f, s)
    w = draw.textlength(s, font=f)
    x = (W - w) / 2
    if shadow: draw.text((x + 2, y + 3), s, font=f, fill=SCHATTEN)
    draw.text((x, y), s, font=f, fill=fill)


def spaced(draw, y, s, f, fill, sp=6):
    w = sum(draw.textlength(ch, font=f) + sp for ch in s) - sp
    x = (W - w) / 2
    for ch in s:
        draw.text((x + 2, y + 3), ch, font=f, fill=SCHWARZ + (150,)); draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + sp


def ohne_emoji(s):
    """DejaVu hat keine Emoji-Glyphen: 👀 wurde im Bild zu einem leeren Kästchen «□» (Probe-Render 25.09.2026).
    Emojis gehören in die Caption, nicht ins Bild. Entfernt Zeichen ausserhalb der BMP, Variationsselektoren und ZWJ."""
    import re
    s = re.sub(r"[\U00010000-\U0010FFFF☀-➿︎️‍]", "", s or "")
    return re.sub(r"\s{2,}", " ", s).strip()


def wrap(draw, s, f, maxw, maxlines=2):
    """Altaufrufer (schnitt.py, promo_montage.py): unveraendert, kuerzt die letzte Zeile mit «…». Eigene Ebenen nutzen umbruch()."""
    words, lines, cur = ohne_emoji(s).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    if len(lines) > maxlines:
        lines = lines[:maxlines]; lines[-1] = lines[-1][:max(0, len(lines[-1]) - 1)].rstrip() + "…"
    return lines


def umbruch(draw, s, f, maxw):
    """Wortgrenzen-Umbruch OHNE Kuerzung: gibt alle Zeilen zurueck (Aufrufer prueft Anzahl/Breite)."""
    lines, cur = [], ""
    for w in ohne_emoji(s).split():
        t = (cur + " " + w).strip()
        if not cur or draw.textlength(t, font=f) <= maxw: cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


# --- Sichere Zone (23.09.2026, Betreiber-Screenshot des ersten TikTok-Posts) ------------------------------
# TikTok/IG legen ihre eigene Oberflaeche UEBER das Video: oben Suchleiste (~0-200 px), unten Nutzername,
# Caption, Fortschrittsbalken und Werbebanner (~1440-1920 px), rechts die Knopfleiste (x > 930, y ~950-1500).
# Das alte Fussfeld (1530-1920) lag exakt unter der Caption: Titel und Preis waren im Screenshot unlesbar,
# die Kopfleiste (0-190) unter der Suchleiste. Alles Wichtige steht jetzt zwischen 200 und 1470 px und
# Fusszeile/Preis sind auf die linke Mitte (CX_FUSS) zentriert, damit die Knopfleiste nichts verdeckt.
# ⚠️ 25.09.2026 (Betreiber-Screenshot des IG-Profils): Im PROFILRASTER schneidet Instagram Reels auf 3:4 zu, also
# y 240-1680. Die alte Kopfleiste (Text ab 226) war oben halb abgeschnitten. Das Reel-Symbol der Kachel liegt bei etwa
# x 890-1015 und y 270-355 und verdeckte die alte Hook-Zeile ab 350 («Kleines Upgrade, grosse…»). Deshalb beginnt
# die Kopfleiste bei 250 und der Hook unter dem Symbol bei 400. Die Kopfleiste darf das Symbol überdecken, denn ihr
# Text steht mittig.
KOPF_Y = 250            # Kopfleiste 250-380
HOOK_Y = 400            # Hook-Box ab 400 (2 Zeilen: bis 600 = Oberkante Videoband in make_reel.sh)
FUSS_Y = 1170           # Fussfeld 1170-1470 (Video liegt bei 600-1162, siehe make_reel.sh)
FUSS_ENDE = 1440
CX_FUSS = 470           # Mitte der Textzone links der Knopfleiste (0-940)
# --- Werbestil 20.12.2026 -------------------------------------------------------------------------------
INFO_ENDE = 1470        # harte Unterkante der sicheren Zone (Fussfeld darf bis hier reichen; FUSS_ENDE bleibt 1440 fuer Altaufrufer)
ZONE_X_MAX = 940        # Knopfleiste rechts: Text im unteren Teil endet bei x = 940
FUSS_TEXT = "luxestyle.ch · Klarna & TWINT · Gratis Versand ab CHF 50"   # bestehende, ehrliche Aussage, unveraendert
FUSS_PX = 40            # Fusszeile 36-40 px Bold
FUSS_SCHRITT = 44
HOOK_ZIEL = 24          # Zeichen (Messgroesse)
HOOK_HART = 40          # Zeichen (Pflicht)
TEXT_BREITE = 2 * CX_FUSS - 40   # 900: links/rechts 20 px Luft innerhalb 0-940
TITEL_MAX, TITEL_MIN, TITEL_NOT = 64, 40, 28   # Titel-Schrift (px): Wunsch, Untergrenze, Notbremse fuer Riesenwoerter
PREIS_MAX = 60          # Preis nie groesser als der Titel (Punkt 4), hoechstens 60
SCHLUSS_TEXT = "Gratis ab CHF 50 · Klarna & TWINT"                    # Punkt 13 — wahr fuer CH (Versand-Schwelle CHF 50)
SCHLUSS_LINK = "Link in Bio · luxestyle.ch"
SCHLUSS_PREIS_PX = 84
_FUELLWORT = {"und", "mit", "für", "fuer", "oder", "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem",
              "im", "in", "am", "an", "auf", "zu", "zum", "zur", "von", "vom", "bei", "ohne", "nur", "noch", "als", "wie",
              "dass", "ab", "aus", "bis", "um", "nach", "über", "ueber", "unter", "&", "+", "-", "–", "·"}


def text_cx(draw, cx, y, s, f, fill, shadow=True):
    s = ohne_emoji(s); f = sicher(f, s)
    w = draw.textlength(s, font=f)
    x = cx - w / 2
    if shadow: draw.text((x + 2, y + 3), s, font=f, fill=SCHATTEN)
    draw.text((x, y), s, font=f, fill=fill)


def hook_kuerzen(s, hart=HOOK_HART):
    """Hook auf <= hart Zeichen: an der Wortgrenze kuerzen, haengende Fuellwoerter/Satzzeichen am Ende entfernen,
    nie «…», nie ein halbes Wort, nichts hinzufuegen. Leer bleibt leer. Ein erstes Wort > hart ergibt einen leeren Hook."""
    s = ohne_emoji(s)
    if len(s) <= hart:
        return s
    out = []
    for w in s.split():
        t = " ".join(out + [w])
        if len(t) > hart:
            break
        out.append(w)
    while out and (out[-1].lower().strip(".,;:!?-–") in _FUELLWORT or not out[-1].strip(".,;:!?-–")):
        out.pop()
    if not out:
        return ""
    return " ".join(out).rstrip(" ,;:-–")


def fuss_zeilen(draw, f, maxw, text=FUSS_TEXT, maxlines=2):
    """Fusszeile an « · »-Grenzen auf hoechstens zwei Zeilen umbrechen; passt es nicht, ist das ein Fehler (nie abschneiden)."""
    teile, zeilen, cur = text.split(" · "), [], ""
    for t in teile:
        probe = (cur + " · " + t) if cur else t
        if draw.textlength(probe, font=f) <= maxw:
            cur = probe
        else:
            if cur: zeilen.append(cur)
            cur = t
    if cur: zeilen.append(cur)
    if len(zeilen) > maxlines or any(draw.textlength(z, font=f) > maxw for z in zeilen):
        raise ValueError("Fusszeile passt nicht in %d Zeilen / %d px: %r" % (maxlines, maxw, zeilen))
    return zeilen


def _schritt(px, faktor=1.12):
    return int(round(px * faktor))


TITEL_ZEILE = 1.04      # Zeilenabstand Titel (Inter Display: enge Display-Zeilen sind lesbar, spart Hoehe fuer groessere Schrift)
PREIS_ZEILE = 1.10
INFO_OBEN, INFO_LUECKE, INFO_UNTEN = 24, 4, 6


def _info_hoehe(n_titel, t_px, p_px, n_fuss):
    return (INFO_OBEN + n_titel * _schritt(t_px, TITEL_ZEILE) + INFO_LUECKE + _schritt(p_px, PREIS_ZEILE)
            + n_fuss * FUSS_SCHRITT + INFO_UNTEN)


def titel_satz(draw, t1, t2, n_fuss, maxw=TEXT_BREITE, platz=INFO_ENDE - FUSS_Y):
    """(Titelzeilen, Titel-px, Preis-px). Reihenfolge: (1) Zeilen des Motors so gross wie moeglich (64 -> 40 px),
    (2) Woerter neu auf bis zu drei Zeilen umbrechen (52 -> 40 px), (3) Notbremse fuer ein Riesenwort: kleiner bis 28 px.
    Nie «…», nie ein Wort weg; der Preis ist nie groesser als der Titel."""
    zeilen = [ohne_emoji(z) for z in (t1, t2) if ohne_emoji(z)]
    if not zeilen:
        return [], 0, PREIS_MAX
    passt = lambda ls, px: all(draw.textlength(z, font=sicher(font(F_SANS_XB, px), z)) <= maxw for z in ls)
    for px in range(TITEL_MAX, TITEL_MIN - 1, -2):
        pp = min(PREIS_MAX, px)
        if passt(zeilen, px) and _info_hoehe(len(zeilen), px, pp, n_fuss) <= platz:
            return zeilen, px, pp
    woerter = " ".join(zeilen)
    for px in range(52, TITEL_NOT - 1, -2):
        ls = umbruch(draw, woerter, font(F_SANS_XB, px), maxw)
        pp = min(PREIS_MAX, px)
        if len(ls) <= 3 and passt(ls, px) and _info_hoehe(len(ls), px, pp, n_fuss) <= platz:
            return ls, px, pp
    raise ValueError("Titel passt nicht in die Zone, ohne Woerter abzuschneiden: %r" % zeilen)


def info_ebene(t1, t2, price):
    """Info-Ebene: Marke-Kopfleiste + Fussfeld (Titel, Preis, Fusszeile). Gibt das RGBA-Bild zurueck."""
    img = Image.new("RGBA", (W, H), LEER); d = ImageDraw.Draw(img)
    fF = font(F_SANS_B, FUSS_PX)
    fuss = fuss_zeilen(d, fF, TEXT_BREITE)
    zeilen, t_px, p_px = titel_satz(d, t1, t2, len(fuss))
    fT, fP = font(F_SANS_XB, t_px or PREIS_MAX), font(F_SANS_XB, p_px)
    y = FUSS_Y + INFO_OBEN
    pos_titel = []
    for z in zeilen: pos_titel.append((y, z)); y += _schritt(t_px, TITEL_ZEILE)
    y_preis = y + INFO_LUECKE; y = y_preis + _schritt(p_px, PREIS_ZEILE)
    pos_fuss = []
    for z in fuss: pos_fuss.append((y, z)); y += FUSS_SCHRITT
    ende = min(INFO_ENDE, y + 6)
    kopf(d)
    d.rectangle((0, FUSS_Y, W, ende), fill=BALKEN)                                          # Fussfeld
    d.rectangle((CX_FUSS - 100, FUSS_Y + 12, CX_FUSS + 100, FUSS_Y + 16), fill=GOLD)
    for yy, z in pos_titel: text_cx(d, CX_FUSS, yy, z, fT, WHITE)
    text_cx(d, CX_FUSS, y_preis, price, fP, GOLD)
    for yy, z in pos_fuss: text_cx(d, CX_FUSS, yy, z, fF, GRAU)
    return img


def kopf(d):
    """Marken-Kopfleiste (250-380): Serif nur hier."""
    d.rectangle((0, KOPF_Y, W, KOPF_Y + 130), fill=BALKEN)
    spaced(d, KOPF_Y + 26, "LUXESTYLE", font(F_MARKE, 44), WHITE, sp=8)
    d.rectangle((W / 2 - 60, KOPF_Y + 92, W / 2 + 60, KOPF_Y + 96), fill=GOLD)


def hook_ebene(hook):
    hk = Image.new("RGBA", (W, H), LEER); d2 = ImageDraw.Draw(hk)
    hook = hook_kuerzen(hook)
    if hook:
        lines, px = [hook], 44
        for px in range(60, 43, -2):
            lines = umbruch(d2, hook, font(F_SANS_XB, px), 880)
            if len(lines) <= 2 and all(d2.textlength(l, font=sicher(font(F_SANS_XB, px), l)) <= 880 for l in lines):
                break
        fH = font(F_SANS_XB, px); schritt = _schritt(px) + 4
        hgt = 56 + schritt * len(lines)
        box = Image.new("RGBA", (W, H), LEER); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle((60, HOOK_Y, W - 60, HOOK_Y + hgt), radius=28, fill=BALKEN)
        hk = Image.alpha_composite(hk, box); d2 = ImageDraw.Draw(hk)
        yy = HOOK_Y + 28
        for l in lines: text_c(d2, yy, l, fH, WHITE); yy += schritt
    return hk


def schluss_ebene(price, lieferzeit=None):
    """Schlusskarte (letzte ~1,5 s): Kopfleiste + Bordeaux-Karte im Fussfeld (1170-1470, links der Knopfleiste zentriert)
    mit Preis, «Gratis ab CHF 50 · Klarna & TWINT», optional Lieferzeit (nur per Argument/LIEFERZEIT), «Link in Bio»."""
    if lieferzeit is None:
        lieferzeit = os.environ.get("LIEFERZEIT", "")
    lieferzeit = ohne_emoji(lieferzeit)
    img = Image.new("RGBA", (W, H), LEER); d = ImageDraw.Draw(img)
    fS = font(F_SANS_B, FUSS_PX)
    zeilen = [SCHLUSS_TEXT] + ([lieferzeit] if lieferzeit else []) + [SCHLUSS_LINK]
    for z in zeilen:
        if d.textlength(z, font=sicher(fS, z)) > TEXT_BREITE:
            raise ValueError("Schlusskarte: Zeile zu breit: %r" % z)
    p_px = SCHLUSS_PREIS_PX
    while p_px > 48 and d.textlength(price, font=font(F_SANS_XB, p_px)) > TEXT_BREITE:
        p_px -= 4
    inhalt = lambda px: _schritt(px, PREIS_ZEILE) + 8 + len(zeilen) * FUSS_SCHRITT
    while p_px > 48 and 24 + inhalt(p_px) + 6 > INFO_ENDE - FUSS_Y:
        p_px -= 4
    kopf(d)
    d.rectangle((0, FUSS_Y, W, INFO_ENDE), fill=KARTE)
    d.rectangle((CX_FUSS - 100, FUSS_Y + 12, CX_FUSS + 100, FUSS_Y + 16), fill=GOLD)
    y = FUSS_Y + 24 + max(0, (INFO_ENDE - FUSS_Y - 30 - inhalt(p_px)) // 2)   # Inhalt in der Karte senkrecht mittig
    text_cx(d, CX_FUSS, y, price, font(F_SANS_XB, p_px), GOLD); y += _schritt(p_px, PREIS_ZEILE) + 8
    for i, z in enumerate(zeilen):
        text_cx(d, CX_FUSS, y, z, fS, WHITE if i == 0 else GRAU); y += FUSS_SCHRITT
    return img


def main(out_static, out_hook, t1, t2, price, hook, out_info=None, out_schluss=None):
    info = info_ebene(t1, t2, price)
    if out_info:
        info.save(out_info)
        Image.new("RGBA", (W, H), LEER).save(out_static)   # leer: die Info-Ebene liegt in out_info
    else:
        info.save(out_static)                               # wie bisher: static.png = Info-Ebene
    hook_ebene(hook).save(out_hook)
    if out_schluss:
        schluss_ebene(price).save(out_schluss)


if __name__ == "__main__":
    a = sys.argv[1:] + [""] * 8
    main(a[0], a[1], a[2], a[3], a[4], a[5], a[6] or None, a[7] or None)
