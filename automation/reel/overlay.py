#!/usr/bin/env python3
"""overlay.py — Text-Ebenen fuer Reels als PNG (PIL), weil die statische ffmpeg-Fassung im Container
KEIN drawtext hat (gemessen 22.09.2026: `ffmpeg -filters` ohne drawtext; die alte make_reel.sh konnte
hier gar nicht rendern). Vorteil: echte Typografie, Zeilenumbruch, weiche Schatten.
Aufruf: overlay.py <static.png> <hook.png> "<Titel 1>" "<Titel 2>" "<Preis>" "<Hook>" [<info.png>]

WERBESTIL 20.12.2026 (Kopie, nicht im Repo): die Ebenen sind jetzt zeitlich trennbar.
  * Ohne 7. Argument: wie bisher (static.png = Info-Ebene: Marke-Kopfleiste, Titel, Preis, Fusszeile; hook.png = nur Hook).
  * Mit 7. Argument <info.png>: die Info-Ebene liegt in info.png, static.png wird als leere (transparente) Ebene geschrieben.
    make_reel.sh blendet info.png erst ab 1,5 s ein, hook.png steht ab 0 s (bis 3,2 s) und liegt IMMER obenauf.
  * Hook: hart <= 40 Zeichen (an der Wortgrenze gekuerzt, nie «…» im Wort, nichts dazuerfunden), Ziel <= 24 (nur Messgroesse).
  * Fusszeile 40 px Bold, hoechstens zwei Zeilen, Textzone x <= 940 (CX_FUSS 470), y <= 1470.
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
GOLD = (245, 214, 122, 255); WHITE = (255, 255, 255, 255)

def font(p, s):
    return ImageFont.truetype(p, s)

def text_c(draw, y, s, f, fill, shadow=True):
    s = ohne_emoji(s)
    w = draw.textlength(s, font=f)
    x = (W - w) / 2
    if shadow: draw.text((x + 2, y + 3), s, font=f, fill=(0, 0, 0, 160))
    draw.text((x, y), s, font=f, fill=fill)

def spaced(draw, y, s, f, fill, sp=6):
    w = sum(draw.textlength(ch, font=f) + sp for ch in s) - sp
    x = (W - w) / 2
    for ch in s:
        draw.text((x + 2, y + 3), ch, font=f, fill=(0, 0, 0, 150)); draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + sp

def ohne_emoji(s):
    """DejaVu hat keine Emoji-Glyphen: 👀 wurde im Bild zu einem leeren Kästchen «□» (Probe-Render 25.09.2026).
    Emojis gehören in die Caption, nicht ins Bild. Entfernt Zeichen ausserhalb der BMP, Variationsselektoren und ZWJ."""
    import re
    s = re.sub(r"[\U00010000-\U0010FFFF☀-➿︎️‍]", "", s or "")
    return re.sub(r"\s{2,}", " ", s).strip()

def wrap(draw, s, f, maxw, maxlines=2):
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
FUSS_Y = 1170           # Fussfeld 1170-1440 (Video liegt bei 600-1162, siehe make_reel.sh)
FUSS_ENDE = 1440
CX_FUSS = 470           # Mitte der Textzone links der Knopfleiste (0-940)
# --- Werbestil 20.12.2026 -------------------------------------------------------------------------------
INFO_ENDE = 1470        # harte Unterkante der sicheren Zone (Fussfeld darf bis hier reichen; FUSS_ENDE bleibt 1440 fuer Altaufrufer)
ZONE_X_MAX = 940        # Knopfleiste rechts: Text im unteren Teil endet bei x = 940
FUSS_TEXT = "luxestyle.ch · Klarna & TWINT · Gratis Versand ab CHF 50"   # bestehende, ehrliche Aussage, unveraendert
FUSS_PX = 40            # Fusszeile 36-40 px Bold
HOOK_ZIEL = 24          # Zeichen (Messgroesse)
HOOK_HART = 40          # Zeichen (Pflicht)
_FUELLWORT = {"und", "mit", "für", "fuer", "oder", "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem",
              "im", "in", "am", "an", "auf", "zu", "zum", "zur", "von", "vom", "bei", "ohne", "nur", "noch", "als", "wie",
              "dass", "ab", "aus", "bis", "um", "nach", "über", "ueber", "unter", "&", "+", "-", "–", "·"}

def text_cx(draw, cx, y, s, f, fill, shadow=True):
    s = ohne_emoji(s)
    w = draw.textlength(s, font=f)
    x = cx - w / 2
    if shadow: draw.text((x + 2, y + 3), s, font=f, fill=(0, 0, 0, 160))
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

def info_ebene(t1, t2, price):
    """Info-Ebene: Marke-Kopfleiste + Fussfeld (Titel, Preis, Fusszeile). Gibt das RGBA-Bild zurueck."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    fT, fF = font(F_BOLD, 46), font(F_BOLD, FUSS_PX)
    zeilen = [z for z in (t1, t2) if z] or [""]
    if len(zeilen) == 1: zeilen = wrap(d, zeilen[0], fT, 800, 2)
    zeilen = [z for z in zeilen if d.textlength(z, font=fT) <= 820] or [wrap(d, " ".join(zeilen), fT, 800, 2)[0]]
    zeilen = zeilen[:2]
    fuss = fuss_zeilen(d, fF, 2 * CX_FUSS - 40)          # Textbreite <= 900, links/rechts 20 px Luft innerhalb 0-940
    y = FUSS_Y + 24
    pos_titel = []
    for z in zeilen: pos_titel.append((y, z)); y += 50
    y_preis = y + 2; y = y_preis + 80
    pos_fuss = []
    for z in fuss: pos_fuss.append((y, z)); y += 46
    ende = min(INFO_ENDE, y + 6)
    d.rectangle((0, KOPF_Y, W, KOPF_Y + 130), fill=(20, 20, 20, 140))                       # Kopfleiste
    spaced(d, KOPF_Y + 26, "LUXESTYLE", font(F_SERIF, 44), WHITE, sp=8)
    d.rectangle((W/2 - 60, KOPF_Y + 92, W/2 + 60, KOPF_Y + 96), fill=GOLD)
    d.rectangle((0, FUSS_Y, W, ende), fill=(20, 20, 20, 168))                               # Fussfeld
    d.rectangle((CX_FUSS - 100, FUSS_Y + 12, CX_FUSS + 100, FUSS_Y + 16), fill=GOLD)
    for yy, z in pos_titel: text_cx(d, CX_FUSS, yy, z, fT, WHITE)
    text_cx(d, CX_FUSS, y_preis, price, font(F_BOLD, 68), GOLD)
    for yy, z in pos_fuss: text_cx(d, CX_FUSS, yy, z, fF, (235, 235, 235, 255))
    return img

def hook_ebene(hook):
    hk = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(hk)
    hook = hook_kuerzen(hook)
    if hook:
        fH = font(F_BOLD, 58); lines = wrap(d2, hook, fH, 880, 2)
        hgt = 56 + 72 * len(lines)
        box = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle((60, HOOK_Y, W - 60, HOOK_Y + hgt), radius=28, fill=(20, 20, 20, 165))
        hk = Image.alpha_composite(hk, box); d2 = ImageDraw.Draw(hk)
        yy = HOOK_Y + 28
        for l in lines: text_c(d2, yy, l, fH, GOLD); yy += 72
    return hk

def main(out_static, out_hook, t1, t2, price, hook, out_info=None):
    info = info_ebene(t1, t2, price)
    if out_info:
        info.save(out_info)
        Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(out_static)   # leer: die Info-Ebene liegt in out_info
    else:
        info.save(out_static)                                       # wie bisher: static.png = Info-Ebene
    hook_ebene(hook).save(out_hook)

if __name__ == "__main__":
    a = sys.argv[1:] + [""] * 6
    main(a[0], a[1], a[2], a[3], a[4], a[5], (sys.argv[7] if len(sys.argv) > 7 and sys.argv[7] else None))
