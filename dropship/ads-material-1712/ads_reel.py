#!/usr/bin/env python3
"""ads_reel.py — Foto-Reel 1080x1920 nach einem Skript aus dropship/ADS-LERNEN-1712.md (Set Teil fuer Teil / Makro).

Weil keines der drei Produkte ein CJ-Lieferantenvideo hat (queryVideosByProductId = [] am 17.12.2026), entsteht das Reel
aus den Shopfotos. Regeln aus den Skills videoschnitt/werbevideo: erste Sekunde drei harte Schnitte (0,4 s), Hook <= 24 Zeichen
nur in den ersten ~3 s, Text nur per PIL, Text in der sicheren Zone y 200-1440, kein Voiceover, Musik aus automation/music
(nicht gesperrt), -14 LUFS, True Peak am fertigen MP4 gemessen. Katalog-Freisteller (weisser Grund) werden freigestellt und
auf einen dunklen Grund gesetzt (Reel-Regel 1: keine weissen Katalog-Freisteller).

  python3 ads_reel.py plan.json
"""
import json, os, subprocess, sys, tempfile, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
REPO = '/home/user/aban-news-landing'
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
GOLD, WEISS, CREME = (212, 175, 55), (255, 255, 255), (238, 230, 218)
FELD_OBEN, FELD_UNTEN = 440, 1185


def font(p, s):
    return ImageFont.truetype(p, s)


def verlauf():
    a = np.linspace(0, 1, H)[:, None]
    oben, unten = np.array([30, 26, 23]), np.array([12, 11, 10])
    g = (oben * (1 - a) + unten * a)[:, None, :].repeat(W, axis=1).reshape(H, W, 3)
    return Image.fromarray(g.astype(np.uint8))


def freisteller(im):
    g = im.convert("RGB").resize((120, 120)); px = g.load(); b = 7
    rahmen = [px[x, y] for y in range(120) for x in range(120) if x < b or x >= 120 - b or y < b or y >= 120 - b]
    return sum(1 for p in rahmen if min(p) >= 235) / len(rahmen) >= 0.50


def ausschneiden(im):
    """Weissen Grund (randverbunden) entfernen → RGBA mit weicher Kante."""
    import cv2
    a = np.array(im.convert("RGB"))
    weiss = (a.min(axis=2) >= 232).astype(np.uint8)
    h, w = weiss.shape
    maske = np.zeros((h + 2, w + 2), np.uint8)
    hint = np.zeros((h, w), np.uint8)
    for (x, y) in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if weiss[y, x]:
            m2 = np.zeros((h + 2, w + 2), np.uint8)
            cv2.floodFill(weiss.copy(), m2, (x, y), 2, 0, 0, flags=4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY)
            maske |= m2
    grund = maske[1:-1, 1:-1] > 0
    alpha = np.where(grund, 0, 255).astype(np.uint8)
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8))
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
    rgba = np.dstack([a, alpha])
    out = Image.fromarray(rgba, "RGBA")
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def unscharf_grund(im):
    s = max(W / im.width, H / im.height)
    g = im.resize((int(im.width * s) + 2, int(im.height * s) + 2)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))
    return Image.blend(g, Image.new("RGB", (W, H), (14, 13, 12)), 0.55)


class Motiv:
    def __init__(self, pfad):
        im = Image.open(pfad).convert("RGB")
        self.frei = freisteller(im)
        if self.frei:
            self.fg = ausschneiden(im); self.bg = verlauf()
        else:
            self.fg = im.convert("RGBA"); self.bg = unscharf_grund(im)

    def frame(self, zoom, schwenk=0.0):
        f = self.bg.copy()
        fh, fwmax = FELD_UNTEN - FELD_OBEN, 980
        s = min(fwmax / self.fg.width, fh / self.fg.height) * (float(os.environ.get("FREI_SKALA","0.86")) if self.frei else 1.0)
        tw, th = int(self.fg.width * s * zoom), int(self.fg.height * s * zoom)
        g = self.fg.resize((tw, th), Image.BICUBIC)
        cx, cy = W // 2 + int(schwenk * 90), (FELD_OBEN + FELD_UNTEN) // 2
        x, y = cx - tw // 2, cy - th // 2
        if not self.frei:   # Foto: auf das Feld beschneiden (Rand fest)
            feld = Image.new("RGBA", (W, H), (0, 0, 0, 0)); feld.paste(g, (x, y))
            box = (max(0, (W - int(self.fg.width * s)) // 2), FELD_OBEN, min(W, (W + int(self.fg.width * s)) // 2), FELD_UNTEN)
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle(box, fill=255)
            f.paste(feld, (0, 0), Image.composite(feld.split()[3], Image.new("L", (W, H), 0), m))
        else:
            sch = Image.new("RGBA", (tw + 80, th + 80), (0, 0, 0, 0))
            sch.paste((0, 0, 0, 150), (40, 60), g.split()[3])
            sch = sch.filter(ImageFilter.GaussianBlur(22))
            f.paste(sch, (x - 40, y - 30), sch)
            f.paste(g, (x, y), g)
        return f


def zentriert(d, y, text, f, fill, stroke=0):
    d.text((W / 2, y), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))


def ebene(hook=None, z1=None, z2=None, preis=None):
    e = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(e)
    zentriert(d, 262, "L U X E S T Y L E", font(F_SERIF, 50), GOLD, 2)
    if hook:
        d.rounded_rectangle((90, 312, W - 90, 418), 26, fill=(0, 0, 0, 170))
        zentriert(d, 365, hook, font(F_BOLD, 62), WEISS)
    if z1:
        unten = 1420 if preis else 1350
        d.rounded_rectangle((70, 1205, W - 70, unten), 26, fill=(0, 0, 0, 175))
        f1 = font(F_BOLD, 52)
        while d.textlength(z1, font=f1) > W - 180 and f1.size > 34:
            f1 = font(F_BOLD, f1.size - 2)
        zentriert(d, 1252, z1, f1, WEISS)
        if z2:
            f2 = font(F_REG, 40)
            while d.textlength(z2, font=f2) > W - 180 and f2.size > 28:
                f2 = font(F_REG, f2.size - 2)
            zentriert(d, 1312, z2, f2, CREME)
        if preis:
            zentriert(d, 1375, preis, font(F_BOLD, 58), GOLD)
    return e


def schlusskarte(motiv, name, preis, zeilen, t):
    f = verlauf()
    m = motiv.fg.copy()
    s = min(700 / m.width, 520 / m.height) * (1.0 + 0.20 * t)
    g = m.resize((int(m.width * s), int(m.height * s)), Image.BICUBIC)
    f.paste(g, ((W - g.width) // 2, 340 + (520 - g.height) // 2), g)
    d = ImageDraw.Draw(f)
    zentriert(d, 262, "L U X E S T Y L E", font(F_SERIF, 50), GOLD)
    fn = font(F_BOLD, 50)
    while d.textlength(name, font=fn) > W - 140 and fn.size > 32:
        fn = font(F_BOLD, fn.size - 2)
    zentriert(d, 930, name, fn, WEISS)
    zentriert(d, 1008, preis, font(F_BOLD, 66), GOLD)
    y = 1085
    for z in zeilen:
        gold = z.startswith("!")
        z = z.lstrip("!")
        zentriert(d, y, z, font(F_BOLD if gold else F_REG, 42 if not gold else 46), GOLD if gold else WEISS)
        y += 62
    return f


def main():
    plan = json.load(open(sys.argv[1]))
    tmp = tempfile.mkdtemp(prefix="adsreel_")
    n = 0

    def schreibe(img):
        nonlocal n
        img.convert("RGB").save(f"{tmp}/f{n:05d}.jpg", quality=92); n += 1

    hook = plan["hook"]
    assert len(hook) <= 24, "Hook > 24 Zeichen"
    t = 0.0
    lay_hook = ebene(hook)
    for i, p in enumerate(plan["intro"]):
        mo = Motiv(p)
        k_n = int(0.4 * FPS)
        for k in range(k_n):
            f = mo.frame(1.0 + 0.05 * k / k_n, (-1) ** i * k / k_n); f.paste(lay_hook, (0, 0), lay_hook); schreibe(f); t += 1 / FPS
    for j, dia in enumerate(plan["dias"]):
        mo = Motiv(dia["bild"]); dauer = dia.get("dauer", 2.4); k_n = int(dauer * FPS)
        rein = j % 2 == 0
        for k in range(k_n):
            u = k / k_n; e = u * u * (3 - 2 * u)
            z = 1.0 + 0.32 * (e if rein else 1 - e)
            lay = ebene(hook if t < 3.0 else None, dia.get("z1"), dia.get("z2"), dia.get("preis"))
            f = mo.frame(z, (e - 0.5) * (1 if rein else -1)); f.paste(lay, (0, 0), lay); schreibe(f); t += 1 / FPS
    sk = plan["schluss"]; mo = Motiv(sk["bild"]); k_n = int(sk.get("dauer", 2.6) * FPS)
    for k in range(k_n):
        schreibe(schlusskarte(mo, sk["name"], sk["preis"], sk["zeilen"], k / k_n))
    dauer = n / FPS
    musik = os.path.join(REPO, "automation/music", plan["musik"])
    gesperrt = {z.split("\t")[0] for z in open(os.path.join(REPO, "automation/music/_gesperrt.txt")) if z.strip() and not z.startswith("#")}
    assert plan["musik"] not in gesperrt, "Musik gesperrt"
    roh = plan["out"] + ".roh.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.jpg",
                    "-ss", str(plan["musik_start"]), "-i", musik, "-t", f"{dauer:.3f}", "-filter_complex",
                    f"[1:a]aresample=48000,afade=t=in:d=0.15,afade=t=out:st={dauer - 0.8:.2f}:d=0.8,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", roh], check=True)
    subprocess.run(["rm", "-rf", tmp])
    # True Peak + Lautheit AM MP4 messen, bei > -1.5 dBTP nachregeln (Skill videoschnitt Regel 12)
    def mess(p):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
        return i, tp
    i, tp = mess(roh)
    if tp > -1.5:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", roh, "-af",
                        "aresample=192000,alimiter=limit=0.70:level=false,aresample=48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", plan["out"]], check=True)
        os.remove(roh)
    else:
        os.replace(roh, plan["out"])
    i, tp = mess(plan["out"])
    print(json.dumps({"out": plan["out"], "dauer": round(dauer, 2), "bilder": n, "lufs": i, "true_peak": tp}))


if __name__ == "__main__":
    main()
