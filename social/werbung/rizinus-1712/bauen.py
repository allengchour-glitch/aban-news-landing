#!/usr/bin/env python3
"""bauen.py — zwei Werbeschnitte (9:16, 1080x1920, 30 fps) fuer den Rizinusoel-Wickel aus den Shopify-Produktbildern (17.12.2026).

Keine CJ-Videoquelle (dropship/_cj_reel_kein_video.txt: CJYD169874501AZ, 30.09.), kein Shopify-Video -> Bild-Schnitt:
  0,0-1,2 s  drei harte Schnitte a 0,4 s (Produkt am Koerper bzw. Set), Hook ab Bild 0
  danach     Dias a 1,8-2,0 s, Ken Burns 1,000 -> 1,05, je eine Faktenzeile (nur Aussagen aus der Produktbeschreibung)
  Schluss    3,0 s Karte: Foto, Name, LIVE-Preise, luxestyle.ch, «Rizinusoel nicht enthalten»
Text nur per PIL (ffmpeg ohne drawtext), alle Texte in der Meta-Anzeigenzone y 269-1248, keine Stimme, Musik aus
automation/music/ (nicht gesperrt), -14 LUFS / TP -1.5 (am MP4 nachgemessen).
Freisteller (weisser Katalog-Grund) werden auf einen warmen Cremeton gelegt (Weiss -> Creme), Lifestyle-Fotos auf
unscharfen Grund.

  python3 social/werbung/rizinus-1712/bauen.py <bilderordner> <ausgabeordner> --preis-bauch 16.90 --preis-set 22.90
Die Preise MUESSEN vorher live aus Shopify gelesen sein (Aufrufer).
"""
import argparse, json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H, FPS = 1080, 1920, 30
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
GOLD, WEISS, DUNKEL, CREME = (212, 175, 55), (255, 255, 255), (24, 20, 18), (243, 236, 228)
FELD_O, FELD_U = 400, 1480          # Bildfeld volle Breite (1. Render 430-1250 liess das Produkt klein, Kontaktbogen 17.12.);
                                    # Hook/Infozeile liegen als Kasten darueber, beide in der Meta-Zone 269-1248


def freisteller(im):
    g = im.convert("L").resize((100, 100)); px = g.load()
    rand = [px[x, y] for x in range(100) for y in (0, 1, 98, 99)] + [px[x, y] for y in range(100) for x in (0, 1, 98, 99)]
    return sum(v >= 235 for v in rand) / len(rand) >= 0.8


def creme(im):
    """weisse Flaechen -> Creme (weicher Uebergang), Produktfarben bleiben."""
    im = im.convert("RGB")
    g = im.convert("L").point(lambda v: 0 if v < 228 else min(255, (v - 228) * 10))
    return Image.composite(Image.new("RGB", im.size, CREME), im, g.filter(ImageFilter.GaussianBlur(1)))


def grund(im):
    if freisteller(im):
        return Image.new("RGB", (W, H), CREME)
    s = max(W / im.width, H / im.height)
    bg = im.resize((int(im.width * s) + 1, int(im.height * s) + 1)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))
    return Image.blend(bg, Image.new("RGB", (W, H), DUNKEL), 0.45)


def feld(im, bg, zoom, fokus=(0.5, 0.5)):
    """Bild so gross wie moeglich ins Feld (volle Breite oder volle Feldhoehe), Zoom um `fokus`."""
    if freisteller(im): im = creme(im)
    fh = FELD_U - FELD_O; fw = int(im.width * fh / im.height)
    if fw > W: fw = W; fh = int(im.height * W / im.width)
    big = im.resize((max(fw, int(fw * zoom)), max(fh, int(fh * zoom))), Image.LANCZOS)
    x0 = int((big.width - fw) * fokus[0]); y0 = int((big.height - fh) * fokus[1])
    out = bg.copy(); out.paste(big.crop((x0, y0, x0 + fw, y0 + fh)), ((W - fw) // 2, FELD_O + (FELD_U - FELD_O - fh) // 2))
    return out


def passend(d, txt, pfad, groesse, maxb):
    while groesse > 30:
        f = ImageFont.truetype(pfad, groesse)
        if d.textlength(txt, font=f) <= maxb: return f
        groesse -= 2
    return ImageFont.truetype(pfad, 30)


def ebene(hook=None, zeile=None, preis=None, oben=None):
    e = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(e)
    if hook and "\n" in hook:                       # zweizeilig: Zeile 2 gold (Preis) — einzeilig war der Set-Hook nur 38 px hoch
        z1, z2 = hook.split("\n", 1)
        d.rounded_rectangle((60, 280, W - 60, 470), 26, fill=(0, 0, 0, 180))
        d.text((W / 2, 335), z1, font=passend(d, z1, F_BOLD, 66, W - 170), fill=WEISS, anchor="mm")
        d.text((W / 2, 418), z2, font=passend(d, z2, F_BOLD, 70, W - 170), fill=GOLD, anchor="mm")
    elif hook:
        d.rounded_rectangle((60, 285, W - 60, 410), 26, fill=(0, 0, 0, 175))
        d.text((W / 2, 348), hook, font=passend(d, hook, F_BOLD, 64, W - 170), fill=WEISS, anchor="mm")
    if oben:                                      # Faktenzeile oben (Bild, dessen Produkt unten im Feld liegt)
        d.rounded_rectangle((80, 290, W - 80, 400), 24, fill=(0, 0, 0, 165))
        d.text((W / 2, 345), oben, font=passend(d, oben, F_BOLD, 50, W - 220), fill=WEISS, anchor="mm")
    if zeile or preis:
        d.rounded_rectangle((80, 1110, W - 80, 1240), 24, fill=(0, 0, 0, 165))
        if zeile and preis:
            d.text((W / 2, 1148), zeile, font=passend(d, zeile, F_BOLD, 44, W - 220), fill=WEISS, anchor="mm")
            d.text((W / 2, 1206), preis, font=passend(d, preis, F_BOLD, 52, W - 220), fill=GOLD, anchor="mm")
        else:
            t = zeile or preis
            d.text((W / 2, 1175), t, font=passend(d, t, F_BOLD, 50, W - 220), fill=WEISS if zeile else GOLD, anchor="mm")
    return e


def schlusskarte(foto, zeilen_preis, haupt):
    bg = Image.new("RGB", (W, H), CREME); d = ImageDraw.Draw(bg)
    t = foto.copy(); t.thumbnail((560, 560), Image.LANCZOS)
    m = Image.new("L", t.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, t.width, t.height), 30, fill=255)
    bg.paste(t, ((W - t.width) // 2, 290), m)
    y = 290 + t.height + 40
    d.text((W / 2, y + 30), "Rizinusöl-Wickel", font=ImageFont.truetype(F_SERIF, 64), fill=DUNKEL, anchor="mm")
    d.text((W / 2, y + 100), "wiederverwendbar · Bauch & Nacken", font=ImageFont.truetype(F_REG, 40), fill=DUNKEL, anchor="mm")
    y += 170
    for i, (txt, pr) in enumerate(zeilen_preis):
        f = ImageFont.truetype(F_BOLD, 58 if i == haupt else 42)
        d.text((W / 2, y + 30), f"{txt}  CHF {pr}", font=f, fill=(150, 112, 20) if i == haupt else DUNKEL, anchor="mm")
        y += 80 if i == haupt else 62
    d.rounded_rectangle((200, y + 20, W - 200, y + 120), 50, fill=DUNKEL)
    d.text((W / 2, y + 70), "luxestyle.ch", font=ImageFont.truetype(F_BOLD, 56), fill=WEISS, anchor="mm")
    d.text((W / 2, y + 165), "Rizinusöl nicht enthalten  ·  TWINT  ·  Klarna", font=ImageFont.truetype(F_REG, 32), fill=DUNKEL, anchor="mm")
    return bg


def rendern(plan, bilder, out, preise):
    tmp = tempfile.mkdtemp(prefix="riz_"); n = 0

    def schreibe(img):
        nonlocal n
        img.convert("RGB").save(f"{tmp}/f{n:05d}.jpg", quality=92); n += 1

    lade = lambda i: Image.open(os.path.join(bilder, f"{i:02d}.jpg")).convert("RGB")
    t = 0.0
    for st in plan["stuecke"]:
        im = lade(st["bild"]); bg = grund(im); k_n = int(round(st["d"] * FPS))
        z0, z1 = st.get("zoom", (1.0, 1.05))
        for k in range(k_n):
            lay = ebene(plan["hook"] if t < plan.get("hook_bis", 3.0) else None, st.get("zeile"), st.get("preis"), st.get("oben"))
            f = feld(im, bg, z0 + (z1 - z0) * k / max(1, k_n - 1), st.get("fokus", (0.5, 0.5))); f.paste(lay, (0, 0), lay)
            schreibe(f); t += 1 / FPS
    karte = schlusskarte(lade(plan["karte_bild"]), plan["karte_preise"], plan["karte_haupt"])
    for _ in range(int(3.0 * FPS)): schreibe(karte)
    dauer = n / FPS
    musik = os.path.join(REPO, "automation/music", plan["musik"])
    gesperrt = open(os.path.join(REPO, "automation/music/_gesperrt.txt")).read()
    if plan["musik"] in gesperrt: sys.exit(f"Musik gesperrt: {plan['musik']}")
    ein = json.load(open(os.path.join(REPO, "automation/music/_einstiege.json"))).get(plan["musik"], {}).get("einstiege", [0])[0]
    roh = out + ".roh.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.jpg", "-ss", str(ein), "-i", musik,
                    "-t", f"{dauer:.3f}", "-filter_complex",
                    f"[1:a]aresample=48000,afade=t=in:d=0.2,afade=t=out:st={dauer - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-2:LRA=11[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", roh], check=True)
    # True Peak am MP4 messen und nachregeln (Skill videoschnitt Regel 12)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", roh, "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    if float(j["input_tp"]) > -1.5:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", roh, "-af",
                        "aresample=192000,alimiter=limit=0.79:level=false,aresample=48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", out], check=True)
        os.remove(roh)
    else:
        os.replace(roh, out)
    subprocess.run(["rm", "-rf", tmp])
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    return {"out": out, "dauer_s": round(dauer, 2), "bilder": n, "lufs": float(j["input_i"]), "true_peak": float(j["input_tp"]),
            "mb": round(os.path.getsize(out) / 1e6, 2)}


def plaene(pb, ps):
    return {
        "a_abendritual": {
            "hook": "Abends Zeit für dich", "musik": "luxe-premium.wav",
            "stuecke": [
                # Jury 17.12. (8,83): «erstes Bild zeigt das Produkt nur teilweise» -> Bild 0 = Nahaufnahme des angelegten Wickels
                {"bild": 1, "d": 0.4, "zoom": (1.35, 1.38), "fokus": (0.45, 0.62)},
                {"bild": 0, "d": 0.4, "zoom": (1.15, 1.18), "fokus": (0.5, 0.55)},
                {"bild": 1, "d": 0.4, "zoom": (1.0, 1.03)},
                {"bild": 0, "d": 2.0, "zeile": "Rizinusöl-Wickel · Bauch & Nacken", "preis": f"ab CHF {pb}"},
                {"bild": 3, "d": 2.2, "zoom": (1.0, 1.03)},
                {"bild": 9, "d": 1.8, "zeile": "Ohne Folie, ohne Handtuch"},
                {"bild": 4, "d": 1.8, "zeile": "Wiederverwendbar · 4 Farben"},
                {"bild": 2, "d": 2.0, "zoom": (1.0, 1.03)},  # Prüfer 17.12.: Faktenzeile lag über den Beschriftungen der Grafik (die nennt Knöpfe/Klett/Gummiband selbst)
            ],
            "karte_bild": 0, "karte_preise": [("Bauchwickel ab", pb), ("Set Bauch + Nacken", ps)], "karte_haupt": 0,
        },
        "b_set": {
            "hook": f"Set Bauch + Nacken\nCHF {ps}", "musik": "luxe-epic-glamour.wav",
            "stuecke": [
                # Jury 17.12. (8,83): «erstes Bild etwas karg» -> zuerst die Kundin mit dem Wickel, dann die Set-Teile
                {"bild": 1, "d": 0.4, "zoom": (1.3, 1.33), "fokus": (0.45, 0.62)},
                {"bild": 10, "d": 0.4, "zoom": (1.0, 1.03)},
                {"bild": 16, "d": 0.4, "zoom": (1.0, 1.03)},
                {"bild": 9, "d": 2.0, "zeile": "Bauch- und Nackenwickel im Set", "preis": f"CHF {ps}"},
                {"bild": 1, "d": 1.8, "oben": "Umlegen, schliessen, entspannen"},
                {"bild": 3, "d": 2.2, "zoom": (1.0, 1.03)},
                {"bild": 26, "d": 1.8, "zeile": "Auch in Schwarz, Rosa, Weiss"},
                {"bild": 0, "d": 2.0, "zeile": "Wiederverwendbar statt Einweg", "preis": f"Set CHF {ps}"},
            ],
            "karte_bild": 1, "karte_preise": [("Set Bauch + Nacken", ps), ("Bauchwickel ab", pb)], "karte_haupt": 0,
        },
    }


def main():
    a = argparse.ArgumentParser(); a.add_argument("bilder"); a.add_argument("aus")
    a.add_argument("--preis-bauch", required=True); a.add_argument("--preis-set", required=True); a.add_argument("--nur", default="")
    x = a.parse_args(); os.makedirs(x.aus, exist_ok=True)
    for name, plan in plaene(x.preis_bauch, x.preis_set).items():
        if x.nur and x.nur != name: continue
        print(json.dumps({name: rendern(plan, x.bilder, os.path.join(x.aus, f"rizinus_{name}.mp4"), None)}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
