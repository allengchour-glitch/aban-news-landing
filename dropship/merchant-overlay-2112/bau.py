#!/usr/bin/env python3
"""bau.py urteile.json [schluessel …] — baut Kandidaten für Einträge mit «bau» (eigene Schritte, nur PIL + OpenCV, gratis) und legt sie
dorthin, wo google_overlay_sichtung.py anwenden sie sucht: $SICHTUNG_DIR/final/<handle[:24]>_<media>.jpg. Dazu Prüfbogen
$SICHTUNG_DIR/pruef/bau_<handle>.jpg (Original | Kandidat) und OCR-Rest.

Schritte in e["bau"] (Reihenfolge zählt; Koordinaten als Bruchteile des AKTUELLEN Bildes):
  {"op": "inpaint", "box": [x0,y0,x1,y1], "wahl": "sat"|"dunkel"|"nichtweiss"|"alles", "schwelle": n, "dehnen": px}
       Maske = Pixel in der Box nach Kriterium (sat: HSV-Sättigung > schwelle; dunkel: Helligkeit < schwelle;
       nichtweiss: max. Abweichung von Weiss > schwelle), gedehnt, dann cv2.inpaint (Telea).
  {"op": "flaeche", "box": [...], "farbe_aus": [...]}   Rechteck mit dem Median der Farbe aus «farbe_aus» füllen.
  {"op": "crop", "box": [...]}                          zuschneiden.
  {"op": "schutz", "box": [...]}                        (nur Doku) Bereich, den keine Maske berühren darf — wird geprüft.
"""
import json, os, sys, statistics
import numpy as np, cv2
REPO = "/home/user/aban-news-landing"
sys.path.insert(0, REPO + "/automation"); sys.path.insert(0, REPO + "/tools")
from PIL import Image, ImageDraw
import google_variantenbild_overlay as gvo
ARBEIT = os.environ["SICHTUNG_DIR"]


def url_von(h, suf):
    for l in open(REPO + "/dropship/merchant-overlay-2112/vorher2.jsonl"):
        p = json.loads(l)["produkt"]
        if p["handle"] == h:
            t = [m for m in p["media"]["nodes"] if m["id"].endswith(str(suf))]
            if len(t) != 1:
                raise SystemExit(f"{h} {suf}: {len(t)} Treffer")
            return t[0]["image"]["url"]
    raise SystemExit(f"{h} nicht in vorher2.jsonl")


def px(box, w, h):
    return int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)


def schritt(im, s, schutz):
    a = np.asarray(im.convert("RGB")).copy()
    h, w = a.shape[:2]
    if s["op"] == "crop":
        x0, y0, x1, y1 = px(s["box"], w, h)
        return Image.fromarray(a[y0:y1, x0:x1]), schutz
    if s["op"] == "flaeche":
        x0, y0, x1, y1 = px(s["farbe_aus"], w, h)
        f = np.median(a[y0:y1, x0:x1].reshape(-1, 3), axis=0).astype(np.uint8)
        x0, y0, x1, y1 = px(s["box"], w, h)
        # Nahtprüfung: der Rand rund um die Fläche muss (fast) die Füllfarbe haben, sonst sieht man das Rechteck
        ring = np.concatenate([a[max(0, y0 - 2):y0, x0:x1].reshape(-1, 3), a[y1:min(h, y1 + 2), x0:x1].reshape(-1, 3),
                               a[y0:y1, max(0, x0 - 2):x0].reshape(-1, 3), a[y0:y1, x1:min(w, x1 + 2)].reshape(-1, 3)]).astype(int)
        if len(ring):
            ab = np.abs(ring - f.astype(int)).max(axis=1)
            anteil = float((ab > s.get("naht_tol", 12)).mean())
            print(f"    flaeche {s['box']}: Farbe {tuple(int(v) for v in f)} · Rand weicht ab bei {anteil:.1%} der Randpixel (max {int(ab.max())})")
            if anteil > s.get("naht_max", 0.02):
                raise SystemExit(f"Naht sichtbar bei {s['box']}: {anteil:.1%} der Randpixel weichen > {s.get('naht_tol', 12)} ab")
        a[y0:y1, x0:x1] = f
        return Image.fromarray(a), schutz
    if s["op"] == "schutz":
        return im, schutz + [s["box"]]
    if s["op"] == "kreis":                            # runder Detail-Einsatz auf einfarbigem Grund → Grundfarbe
        fx0, fy0, fx1, fy1 = px(s.get("farbe_aus", [0.0, 0.0, 0.03, 0.03]), w, h)
        f = np.median(a[fy0:fy1, fx0:fx1].reshape(-1, 3), axis=0).astype(np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        m = ((xx - s["mitte"][0] * w) ** 2 + (yy - s["mitte"][1] * h) ** 2) <= (s["radius"] * w) ** 2
        m &= xx >= s.get("x_min", 0) * w
        ring = (cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~m & (xx >= s.get("x_min", 0) * w + 3)
        ab = np.abs(a[ring].astype(int) - f.astype(int)).max(axis=1)
        anteil = float((ab > s.get("naht_tol", 14)).mean()) if ab.size else 0.0
        print(f"    kreis {s['mitte']} r={s['radius']}: {int(m.sum())} px → {tuple(int(v) for v in f)} · Rand weicht ab bei {anteil:.1%}")
        if anteil > s.get("naht_max", 0.03):
            ex = SystemExit(f"kreis: Naht {anteil:.1%}")
            a2 = a.copy(); a2[m] = f; ex.bild = Image.fromarray(a2)
            raise ex
        if s.get("fuell") == "inpaint":
            a = cv2.inpaint(a, m.astype(np.uint8) * 255, s.get("radius_fuell", 9), cv2.INPAINT_TELEA)
        else:
            a[m] = f
        return Image.fromarray(a), schutz
    if s["op"] == "freistellen":
        # Einfarbiger Grund: der Artikel ist die grösste zusammenhängende Fläche (dazu Flächen ≥ «anteil» der grössten und alles,
        # dessen Schwerpunkt in einer «behalten»-Box liegt). Alle ANDEREN Flächen (Schrift, Etiketten, Masslinien, Symbole) werden
        # samt Saum mit der Grundfarbe gefüllt. Was den Artikel berührt, zählt zum Artikel und bleibt (nie in die Ware malen).
        fx0, fy0, fx1, fy1 = px(s.get("farbe_aus", [0.0, 0.0, 0.03, 0.03]), w, h)
        bg = np.median(a[fy0:fy1, fx0:fx1].reshape(-1, 3), axis=0)
        diff = np.abs(a.astype(int) - bg.astype(int)).max(axis=2)
        fg = (diff > s.get("schwelle", 40)).astype(np.uint8)
        fg_l = fg
        if s.get("schliessen"):                       # Bruchstücke des Artikels (durchsichtige Ware, feine Konturen) verbinden
            k = 2 * int(s["schliessen"]) + 1
            fg_l = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(fg_l, 8)
        if n < 2:
            raise SystemExit("freistellen: keine Fläche gefunden")
        fl = st[1:, cv2.CC_STAT_AREA]
        gross = int(fl.max())
        behalten = set(int(i) + 1 for i in np.where(fl >= s.get("anteil", 0.25) * gross)[0])
        def in_box(c, boxen):
            return any(b[0] * w <= c[0] <= b[2] * w and b[1] * h <= c[1] <= b[3] * h for b in boxen)
        for i in range(1, n):
            if in_box(cen[i], s.get("behalten", [])):
                behalten.add(i)
            if in_box(cen[i], s.get("weg", [])) and st[i, cv2.CC_STAT_AREA] < gross:
                behalten.discard(i)
        ware = np.isin(lab, list(behalten)).astype(np.uint8)
        rest = ((fg > 0) & (ware == 0)).astype(np.uint8)
        if s.get("nur"):                              # nur Flächen entfernen, deren Schwerpunkt in einer dieser Boxen liegt
            ziel = [i for i in range(1, n) if i not in behalten and in_box(cen[i], s["nur"])]
            rest = np.isin(lab, ziel).astype(np.uint8)
        d, dw = s.get("saum", 5), s.get("abstand", 3)
        weg = cv2.dilate(rest, np.ones((2 * d + 1, 2 * d + 1), np.uint8)) > 0
        weg &= cv2.dilate(ware, np.ones((2 * dw + 1, 2 * dw + 1), np.uint8)) == 0
        # Naht: Pixel direkt um die gefüllte Fläche (ohne Ware) müssen nahe an der Grundfarbe liegen
        ring = (cv2.dilate(weg.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~weg & (ware == 0)
        ab = diff[ring]
        naht = float((ab > s.get("naht_tol", 14)).mean()) if ab.size else 0.0
        if s.get("fuell") == "inpaint":
            a = cv2.inpaint(a, weg.astype(np.uint8) * 255, s.get("radius", 7), cv2.INPAINT_TELEA)
        else:
            a[weg] = bg.astype(np.uint8)
        print(f"    freistellen: Grund {tuple(int(v) for v in bg)} · {n - 1} Flächen, behalten {len(behalten)} "
              f"({int(ware.sum())} px), entfernt {int(rest.sum())} px (+Saum {int(weg.sum())}) · Naht {naht:.1%}")
        if naht > s.get("naht_max", 0.06) and s.get("fuell") != "inpaint":
            ex = SystemExit(f"freistellen: Naht {naht:.1%} — Grund nicht einfarbig genug (Schatten/Verlauf unter der Einblendung)")
            ex.bild = Image.fromarray(a)
            raise ex
        return Image.fromarray(a), schutz
    if s["op"] == "inpaint":
        x0, y0, x1, y1 = px(s["box"], w, h)
        m = np.zeros((h, w), np.uint8)
        teil = a[y0:y1, x0:x1].astype(int)
        wahl, thr = s.get("wahl", "alles"), s.get("schwelle", 60)
        if wahl == "sat":
            hsv = cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_RGB2HSV)
            sel = hsv[..., 1] > thr
            if s.get("farbton"):                     # OpenCV-Farbton 0–179, [von, bis]; von > bis = über Rot hinweg
                lo, hi = s["farbton"]
                hh = hsv[..., 0]
                sel &= ((hh >= lo) & (hh <= hi)) if lo <= hi else ((hh >= lo) | (hh <= hi))
        elif wahl == "dunkel":
            sel = teil.mean(axis=2) < thr
        elif wahl == "nichtweiss":
            sel = (255 - teil).max(axis=2) > thr
        elif wahl == "schwarz":                      # dunkel UND unbunt (Schrift), Blätter/Farbflächen bleiben
            hsv = cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_RGB2HSV)
            sel = (teil.mean(axis=2) < thr) & (hsv[..., 1] < s.get("max_sat", 80))
        elif wahl == "grau_ohne_ware":               # unbunte Linien/Schrift, ausser in der Nähe bunter Ware (Gold) und deren kleinen Löchern
            hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
            ware = ((hsv[..., 1] > s.get("ware_sat", 70)) & (hsv[..., 2] > 60)).astype(np.uint8) * 255
            k = s.get("abstand", 10)
            schutzmaske = cv2.dilate(ware, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
            inv = (schutzmaske == 0).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
            rand = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
            for i in range(1, n):
                if i not in rand and st[i, cv2.CC_STAT_AREA] < s.get("loecher", 20000):
                    schutzmaske[lab == i] = 255
            hsv_t = hsv[y0:y1, x0:x1]
            sel = (hsv_t[..., 1] < 50) & (hsv_t[..., 2] < s.get("schwelle", 225)) & (schutzmaske[y0:y1, x0:x1] == 0)
        else:
            sel = np.ones(teil.shape[:2], bool)
        m[y0:y1, x0:x1][sel] = 255
        d = s.get("dehnen", 3)
        if d:
            m = cv2.dilate(m, np.ones((2 * d + 1, 2 * d + 1), np.uint8))
        for b in schutz:
            bx0, by0, bx1, by1 = px(b, w, h)
            if m[by0:by1, bx0:bx1].any():
                raise SystemExit(f"Maske berührt Schutzbereich {b} ({int((m[by0:by1, bx0:bx1] > 0).sum())} px)")
        if s.get("fuell") == "weiss":               # Maske mit der Hintergrundfarbe füllen (reiner Grund) statt Inpainting
            fx0, fy0, fx1, fy1 = px(s.get("farbe_aus", [0.0, 0.0, 0.02, 0.02]), w, h)
            f = np.median(a[fy0:fy1, fx0:fx1].reshape(-1, 3), axis=0).astype(np.uint8)
            a[m > 0] = f
            print(f"    weiss: {int((m > 0).sum())} px → {tuple(int(v) for v in f)}")
            return Image.fromarray(a), schutz
        out = cv2.inpaint(a, m, s.get("radius", 5), cv2.INPAINT_TELEA)
        return Image.fromarray(out), schutz
    raise SystemExit(f"unbekannter Schritt {s}")


def ocr_rest(im, btw, sek=60):
    """OCR-Rest mit Zeitgrenze (die Maschine ist unter Last: tesseract braucht sonst Minuten)."""
    import signal
    def wecker(*_):
        raise TimeoutError
    alt_h = signal.signal(signal.SIGALRM, wecker)
    signal.alarm(sek)
    try:
        k = im.copy()
        k.thumbnail((900, 900))
        return [t[4] for t in btw._woerter(k)]
    except TimeoutError:
        return ["(OCR: Zeit abgelaufen)"]
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, alt_h)


def main():
    liste = json.load(open(sys.argv[1], encoding="utf-8"))
    nur = set(sys.argv[2:])
    for sub in ("final", "pruef", "orig"):
        os.makedirs(os.path.join(ARBEIT, sub), exist_ok=True)
    import bild_text_weg as btw
    for e in liste:
        if "bau" not in e:
            continue
        key = f"{e['handle'][:24]}_{e['media']}"
        if nur and key not in nur and e["handle"] not in nur and not any(e["handle"].startswith(x) for x in nur):
            continue
        orig = gvo.laden(url_von(e["handle"], e["media"]), 2048).convert("RGB")
        orig.save(os.path.join(ARBEIT, "orig", key + ".jpg"), quality=92)
        im, schutz = orig, []
        try:
            for s in e["bau"]:
                im, schutz = schritt(im, s, schutz)
        except SystemExit as ex:
            print(f"✗ {key:44} {ex}")
            if getattr(ex, "bild", None) is not None:      # zum Ansehen, NICHT nach final/
                T = 520
                x, y = orig.copy(), ex.bild.copy()
                x.thumbnail((T, T)); y.thumbnail((T, T))
                zz = Image.new("RGB", (2 * T + 12, T + 22), (200, 60, 60))
                zz.paste(x, (0, 22)); zz.paste(y, (T + 12, 22))
                zz.save(os.path.join(ARBEIT, "pruef", f"NAHT_{key}.jpg"), quality=90)
            for sub in ("final", "pruef"):
                f = os.path.join(ARBEIT, sub, ("bau_" if sub == "pruef" else "") + key + ".jpg")
                if os.path.exists(f):
                    os.remove(f)          # kein alter Kandidat darf liegen bleiben (anwenden nimmt, was in final/ liegt)
            continue
        im.save(os.path.join(ARBEIT, "final", key + ".jpg"), quality=92)
        rest = ocr_rest(im, btw)
        T = 520
        a, b = orig.copy(), im.copy()
        a.thumbnail((T, T)); b.thumbnail((T, T))
        z = Image.new("RGB", (2 * T + 12, T + 22), (140, 140, 140))
        z.paste(a, (0, 22)); z.paste(b, (T + 12, 22))
        ImageDraw.Draw(z).text((4, 5), f"{e['media']} bau {orig.size} -> {im.size}  OCR-Rest {rest[:8]}", fill=(255, 255, 0))
        pfad = os.path.join(ARBEIT, "pruef", f"bau_{key}.jpg")
        z.save(pfad, quality=90)
        print(f"✓ {key:44} {orig.size} → {im.size} · OCR-Rest {rest[:10]} · {pfad}")


if __name__ == "__main__":
    main()
