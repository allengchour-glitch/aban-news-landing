#!/usr/bin/env python3
"""bild_lizenz_sweep.py — Hauptbild-OCR über eine Produktgruppe auf Lizenz-/Fremdmarken-Schrift (05.12.2026). NUR LESEN.

ANLASS: «Quarz-Armbanduhr mit Dual-Display, 56 mm» trug auf jedem Bild «STAR WARS» + «DISNEY CUTIES», stand wochenlang im Google-Kanal und
20 Minuten in der Uhren-Kampagne (Journal 05.12. 🟢). Die Titelregel `marke_als_ware.py` sieht nur Titel; die Bild-Wache `tools/ads_bild_ocr.py`
lief nur über Anzeigen-Listen und kannte keine Lizenzmarken. Dieser Lauf prüft das Hauptbild JEDES aktiven Produkts einer Gruppe.

SCHREIBT NICHTS in Shopify. Treffer → `dropship/_bild_lizenz_sweep.tsv` (zum SICHTEN am Kontaktbogen; erst dann Urteil nach Hausregel:
Fälschung → `automation/marke_als_ware.py --draften ID GRUND=marke-faelschung`, unklar → Tag `marken-pruefen`, Ware echt → `marke-ok`).
Fortschritt → `dropship/_bild_lizenz_sweep_done.txt` (eine Produkt-ID je Zeile) — neustartfest, ein zweiter Aufruf macht weiter.

  python3 automation/bild_lizenz_sweep.py --selbsttest
  OCR_ARBEITER=2 python3 automation/bild_lizenz_sweep.py --tags uhr,uhren,kategorie-uhr      # alle aktiven Uhren, Google-Kanal zuerst
  python3 automation/bild_lizenz_sweep.py --tags uhr --limit 40                              # Stichprobe
Eingabe: /tmp/export.jsonl (`automation/hype_export_bauen.py`: id, title, status, tags, g = im Google-Kanal). Fehlt sie oder ist sie älter als
24 h, wird sie neu gebaut.
Grenze (ehrlich): gelesen wird NUR das Hauptbild; «kein Treffer» heisst «nichts gelesen», nicht «sauber» (Lehre ads_bild_ocr).
"""
import io, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(ROOT, "tools"))

EXPORT = os.environ.get("EXPORT", "/tmp/export.jsonl")
TREFFER = os.environ.get("TREFFER_DATEI", os.path.join(ROOT, "dropship", "_bild_lizenz_sweep.tsv"))
FERTIG = os.environ.get("FERTIG_DATEI", os.path.join(ROOT, "dropship", "_bild_lizenz_sweep_done.txt"))


def waehle(zeilen, tags, done, nur_google=False):
    """Rein: IDs der aktiven Produkte mit mindestens einem der Tags, ohne die schon erledigten; Google-Kanal zuerst, dann nach ID."""
    tags = set(tags)
    aus = []
    for d in zeilen:
        if d.get("status") != "ACTIVE" or d["id"] in done:
            continue
        if not (set(d.get("tags") or []) & tags):
            continue
        if nur_google and not d.get("g"):
            continue
        aus.append(d)
    aus.sort(key=lambda d: (not d.get("g"), d["id"]))
    return aus


def lade_done(pfad=FERTIG):
    if not os.path.exists(pfad):
        return set()
    return {z.strip() for z in open(pfad, encoding="utf-8") if z.strip()}


def export_zeilen():
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 86400:
        subprocess.run([sys.executable, os.path.join(HIER, "hype_export_bauen.py")],
                       env={**os.environ, "ZIEL": EXPORT, "MAXALTER": "86400"}, check=True)
    for z in open(EXPORT, encoding="utf-8"):
        try:
            yield json.loads(z)
        except Exception:
            continue


def bilder_laden(ids):
    """GID → (handle, Hauptbild-URL) in Paketen zu 50."""
    from kaufwille_zeile import gql
    aus = {}
    for i in range(0, len(ids), 50):
        d = gql("query($ids:[ID!]!){nodes(ids:$ids){... on Product{ id handle featuredImage{url} }}}", {"ids": ids[i:i + 50]})
        d = d.get("data", d)
        for n in d.get("nodes") or []:
            if n and n.get("featuredImage"):
                aus[n["id"]] = (n["handle"], n["featuredImage"]["url"])
    return aus


def lauf(tags, limit=0, nur_google=False, arbeiter=2, paket=100):
    import ads_bild_ocr as O
    done = lade_done()
    todo = waehle(export_zeilen(), tags, done, nur_google)
    if limit:
        todo = todo[:limit]
    print(f"{time.strftime('%H:%M:%S')} START {len(todo)} Produkte offen (schon erledigt {len(done)}), Tags {sorted(tags)}, Arbeiter {arbeiter}", flush=True)
    gelesen = treffer_n = fehler = 0
    for s in range(0, len(todo), paket):
        stueck = todo[s:s + paket]
        urls = bilder_laden([d["id"] for d in stueck])

        def eins(d):
            if d["id"] not in urls:
                return d, None, "kein Hauptbild"
            try:
                t = O.ocr(urls[d["id"]][1])
            except Exception as e:  # Netz/Tesseract: nicht als erledigt markieren
                return d, None, str(e)[:60]
            return d, O.treffer(t), " ".join(t.split())[:90]

        zeilen_ok, ids_ok = [], []
        with ThreadPoolExecutor(arbeiter) as ex:
            for d, tr, txt in ex.map(eins, stueck):
                if tr is None:
                    fehler += 1
                    if txt == "kein Hauptbild":      # endgültig: ohne Bild gibt es nichts zu lesen
                        ids_ok.append(d["id"])
                    continue
                gelesen += 1
                ids_ok.append(d["id"])
                m, sw = tr
                if m or sw:
                    treffer_n += 1
                    zeilen_ok.append("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), d["id"], urls[d["id"]][0], "google" if d.get("g") else "-",
                                                ",".join(m) + (" swiss" if sw else ""), (d.get("title") or "")[:70], txt]))
        if zeilen_ok:
            with open(TREFFER, "a", encoding="utf-8") as f:
                f.write("\n".join(zeilen_ok) + "\n")
        with open(FERTIG, "a", encoding="utf-8") as f:
            f.write("".join(i + "\n" for i in ids_ok))
        print(f"{time.strftime('%H:%M:%S')} [{min(s + paket, len(todo))}/{len(todo)}] gelesen {gelesen} · Treffer {treffer_n} · Fehler {fehler}", flush=True)
    print(f"FERTIG gelesen {gelesen} · Treffer {treffer_n} · Fehler/ohne Bild {fehler} → {os.path.relpath(TREFFER, ROOT)}", flush=True)
    return 0


def selbsttest():
    fehler = 0

    def ok(n, b):
        nonlocal fehler
        if not b:
            fehler += 1
        print(("  ok     " if b else "  FEHLER ") + n)

    zeilen = [
        {"id": "gid://shopify/Product/3", "status": "ACTIVE", "tags": ["uhr"], "g": False},
        {"id": "gid://shopify/Product/1", "status": "ACTIVE", "tags": ["uhren", "x"], "g": True},
        {"id": "gid://shopify/Product/2", "status": "DRAFT", "tags": ["uhr"], "g": True},
        {"id": "gid://shopify/Product/4", "status": "ACTIVE", "tags": ["tasse"], "g": True},
        {"id": "gid://shopify/Product/5", "status": "ACTIVE", "tags": ["uhr"], "g": True},
    ]
    w = waehle(zeilen, ["uhr", "uhren"], {"gid://shopify/Product/5"})
    ok("Auswahl: aktiv + Tag + nicht erledigt, Google-Kanal zuerst", [d["id"].split("/")[-1] for d in w] == ["1", "3"])
    ok("Auswahl: nur Google", [d["id"].split("/")[-1] for d in waehle(zeilen, ["uhr", "uhren"], set(), True)] == ["1", "5"])
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "done.txt")
        ok("Fortschritt: leere Datei = nichts erledigt", lade_done(p) == set())
        open(p, "w").write("a\nb\n\n")
        ok("Fortschritt: zwei Einträge, Leerzeile ignoriert", lade_done(p) == {"a", "b"})
    try:
        import ads_bild_ocr as O
        from PIL import Image, ImageDraw, ImageFont
        f = None
        for pf in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
            if os.path.exists(pf):
                f = ImageFont.truetype(pf, 120)
                break
        im = Image.new("RGB", (1000, 400), "black")
        ImageDraw.Draw(im).text((60, 120), "STAR-WARS", fill="white", font=f)   # weiss auf schwarz, mit Bindestrich wie auf dem Zifferblatt
        m, _ = O.treffer(O.ocr_bild(im))
        ok(f"künstliches weisses «STAR-WARS» auf Schwarz wird gelesen → {m}", "star wars" in " ".join(m))
        im2 = Image.new("RGB", (1000, 400), "white")
        ImageDraw.Draw(im2).text((60, 120), "QUARZ 30M", fill="black", font=f)
        ok("Köder: «QUARZ 30M» ist kein Treffer", O.treffer(O.ocr_bild(im2)) == ([], False))
    except Exception as e:
        ok("OCR-Gegenprobe: " + str(e)[:80], False)
    print(f"bild_lizenz_sweep selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    tags = a[a.index("--tags") + 1].split(",") if "--tags" in a else []
    if not tags:
        sys.exit("--tags fehlt (z. B. --tags uhr,uhren,kategorie-uhr)")
    limit = int(a[a.index("--limit") + 1]) if "--limit" in a else 0
    return lauf(tags, limit, "--nur-google" in a, int(os.environ.get("OCR_ARBEITER", "2")))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
