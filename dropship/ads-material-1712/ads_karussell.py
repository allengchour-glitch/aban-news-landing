#!/usr/bin/env python3
"""ads_karussell.py — IG-Karussell (4:5) nach ADS-LERNEN-1712 §2.1B/§2.2B mit den Slide-Bausteinen aus
automation/tiktok_karussell.py (FORMAT=ig). Schreibt Slides, caption.txt und preisbeleg.json wie schreibe() dort, aber die
Queue-Zeile bekommt den Status aus --status (Standard «hold»), damit Reel und Karussell derselben Ware nicht beide «ready»
stehen (Doppelpost-Verbot, post_guard.produktGepostet).

  python3 ads_karussell.py plan.json
"""
import hashlib, json, os, sys
from io import BytesIO
os.environ["FORMAT"] = "ig"
REPO = "/home/user/aban-news-landing"
sys.path.insert(0, os.path.join(REPO, "automation"))
os.chdir(REPO)
import tiktok_karussell as tk  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def vertrauen(titel, zeilen):
    """Schluss-Slide im Stil von slide_cta(), mit den Pflichtzeilen des Skripts."""
    img = Image.new("RGB", (tk.B, tk.H), tk.INK)
    d = ImageDraw.Draw(img)
    for i in range(3):
        d.rectangle([54 + i, 54 + i, tk.B - 54 - i, tk.H - 54 - i], outline=tk.GOLD)
    d.text((tk.B / 2, int(tk.H * 0.18)), "L U X E S T Y L E", font=tk.f(tk.SANSB, 46), fill=tk.WEISS, anchor="mm")
    d.line([(tk.B / 2 - 150, int(tk.H * 0.215)), (tk.B / 2 + 150, int(tk.H * 0.215))], fill=tk.GOLD, width=3)
    g = 62
    while d.textlength(titel, font=tk.f(tk.SERIF, g)) > tk.B - 220 and g > 36:
        g -= 4
    d.text((tk.B / 2, int(tk.H * 0.30)), titel, font=tk.f(tk.SERIF, g), fill=tk.CREME, anchor="mm")
    y = int(tk.H * 0.40)
    for z in zeilen:
        d.text((tk.B / 2, y), z, font=tk.f(tk.SANS, 42), fill=tk.WEISS, anchor="mm")
        y += 78
    d.text((tk.B / 2, y + 60), "luxestyle.ch", font=tk.f(tk.SANSB, 62), fill=tk.GOLD, anchor="mm")
    cta = tk.cta_abschluss()
    if cta:
        d.text((tk.B / 2, y + 140), cta, font=tk.f(tk.SANS, 40), fill=tk.WEISS, anchor="mm")
    d.text((tk.B / 2, y + 230), "Kleiner Schweizer Shop aus Belp", font=tk.f(tk.SANSB, 38), fill=tk.WEISS, anchor="mm")
    return img


def main():
    plan = json.load(open(sys.argv[1]))
    status = plan.get("status", "hold")
    slides = []
    gesamt = len(plan["slides"]) + 2
    h = plan["hook"]
    slides.append(tk.slide_hook(h["bild"], h["kicker"], h["gross"], h["titel"], 1, gesamt))
    for i, s in enumerate(plan["slides"], 2):
        slides.append(tk.slide_produkt(s["bild"], s["titel"], s["preis"], i, gesamt, zeile=s.get("zeile")))
    slides.append(vertrauen(plan["schluss_titel"], plan["schluss_zeilen"]))
    slug, handle = plan["slug"], plan["handle"]
    assert slug == handle, "Slug == Handle ist Vertragsbasis des Posters"
    vorschau = os.environ.get("VORSCHAU")
    ordner = os.path.join(vorschau or tk.AUS, slug)
    if vorschau:
        os.makedirs(ordner, exist_ok=True)
        for i, im in enumerate(slides, 1):
            im.save(os.path.join(ordner, f"{i:02d}.jpg"), quality=85)
        print(json.dumps({"vorschau": ordner, "slides": len(slides)})); return
    if os.path.exists(ordner):
        sys.exit(f"⛔ {ordner} existiert schon")
    os.makedirs(ordner)
    pfade, hashes = [], []
    for i, im in enumerate(slides, 1):
        b = BytesIO(); im.save(b, "JPEG", quality=92, optimize=True); inhalt = b.getvalue()
        hashes.append(hashlib.sha256(inhalt).hexdigest())
        p = os.path.join(ordner, f"{i:02d}.jpg"); open(p, "wb").write(inhalt); pfade.append(p)
    caption = plan["caption"].rstrip("\n")
    cb = (caption + "\n").encode("utf-8")
    open(os.path.join(ordner, "caption.txt"), "wb").write(cb)
    json.dump({"produkte": [handle], "caption": hashlib.sha256(cb).hexdigest(), "slides": hashes},
              open(os.path.join(ordner, "preisbeleg.json"), "w"))
    neu = tk.queue_anhaengen(tk.QUEUE, [[slug, "produkt", len(pfade), os.path.relpath(ordner, REPO), handle,
                                          caption.replace("\n", " ⏎ "), status]])
    if not neu:
        sys.exit(f"⛔ {slug} steht schon in {tk.QUEUE}")
    with open(tk.LEDGER, "a") as fh:
        fh.write(f"{handle}\t{slug}\tprodukt\n")
    print(json.dumps({"slug": slug, "ordner": os.path.relpath(ordner, REPO), "slides": len(pfade), "status": status}))


if __name__ == "__main__":
    main()
