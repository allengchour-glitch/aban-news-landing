#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bewertungsbilder_scan_0712.py — findet Judge.me-Bewertungsfotos, die Personendaten Dritter oder Marktplatz-Oberflächen zeigen (07.12.2026).

ANLASS (gemessen 07.12.2026 beim Wiederzeigen der 1–3★, automation/sterne_zeigen_0712.py): importierte Bewertungen (CJ/AliExpress-Käufer) tragen Fotos, und ein Teil davon ist KEIN Produktfoto:
Versandetiketten mit Name, Telefon und Anschrift der Käuferin (Belgien, Spanien), Zollpapiere, Bestell-/Chat-/Tracking-Screenshots der Marktplätze. In 495 Bewertungen mit 879 Fotos: 24 Bewertungen
(6 Etikett/Dokument, 18 Screenshot). Dieselbe Klasse steckt vermutlich in den schon sichtbaren 4–5★ mit Foto (NICHT gemessen). Personendaten Dritter auf einer Produktseite sind ein Datenschutzrisiko (DSG/DSGVO).

WAS ES TUT (nur lesen): lädt die Fotos der angegebenen Bewertungen (Judge.me-CDN, Originalgrösse), liest sie per OCR (tesseract, ein Thread je Prozess) und markiert KANDIDATEN:
  Zone A = Personendaten-stark (Telefonnummer, Mail, Anschrift-Stichwörter), Zone B = Dokument/Screenshot (viel Text, Marktplatz-Wörter, kyrillisch/chinesisch), Zone C = Grenzfall (10–24 Wörter).
  Die OCR ist ein Vorfilter, KEIN Urteil: Fotos mit Datumsstempel oder Packungstext landen fälschlich in A/B, Etiketten mit unleserlicher Schrift fehlen. Darum schreibt `--kontaktbogen` die Kandidaten als Bild
  (nach /tmp, enthält Personendaten — NIE ins Repo) und der Mensch (oder die Sitzung per Bildansicht) entscheidet. Die gesamte Bildmenge zusätzlich als Kontaktbogen sichten (das Etikett mit Anschrift hatte im
  Probelauf teils kein OCR-Merkmal).
AUSGABE: dropship/sterne-0712/bild_kandidaten.tsv — id<TAB>Bild-Nr<TAB>Zone<TAB>Kennzahlen (Wörter, Telefon, Mail, Anschrift, Markt, Nichtlateinisch); KEINE erkannten Texte, keine Adressen.
Entschiedene Treffer gehören in dropship/sterne-0712/bild_ausnahmen.tsv (id<TAB>Grund); Judge.me-Bewertungen mit Treffer ausblenden: PUT curated=spam (umkehrbar), nie löschen.

  python3 automation/bewertungsbilder_scan_0712.py --ids-datei PFAD      # Review-IDs, eine je Zeile (# = Kommentar)
  python3 automation/bewertungsbilder_scan_0712.py --sichtbar-1-3         # alle veröffentlichten Bewertungen mit 1–3★ und Foto
  python3 automation/bewertungsbilder_scan_0712.py --ids-datei PFAD --kontaktbogen /tmp/kandidaten.png
  python3 automation/bewertungsbilder_scan_0712.py --selbsttest
Cache (Fotos, OCR-Texte): /tmp/bewertungsbilder_scan/ — Personendaten, nicht ins Repo, nach der Sichtung löschen.
"""
import collections
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
CACHE = "/tmp/bewertungsbilder_scan"
AUSGABE = os.path.join(REPO, "dropship", "sterne-0712", "bild_kandidaten.tsv")

TELEFON = re.compile(r"(?<!\d)\+?\d[\d \-/().]{7,}\d(?!\d)")
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
ANSCHRIFT = re.compile(r"\b(address|adresse|addr|street|straat|strasse|straße|str\.|rue|avenue|zip|postcode|postal|tel|telefono|telefon|phone|mobile|consignee|recipient|receiver|ship\s*to|sender|name|to|from|plz|ort|city|country)\b\s*[:：]", re.I)
ANSCHRIFT2 = re.compile(r"\b(address|adresse|street|straat|strasse|postcode|zip code|consignee|recipient|delivery information)\b", re.I)
DATUM = re.compile(r"\b\d{4}[/.\-]\d{1,2}[/.\-]\d{1,2}\b|\b\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}\b|\b\d{1,2}:\d{2}(?::\d{2})?\b")   # Datums-/Zeitstempel sind keine Telefonnummern
MARKT = re.compile(r"aliexpress|alibaba|cainiao|dispute|refund|tracking|seller|buyer|cjdropshipping|\bcj\b|temu|amazon|shein|order|ordered|delivered|logistics|parcel|package|message|chat|store|shop|verkäufer|bestellung|sendung", re.I)


def merkmale(text):
    """Reine Funktion: Kennzahlen eines OCR-Textes (keine Texte weitergeben)."""
    text = text or ""
    woerter = re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", text)
    tel = [m.group(0) for m in TELEFON.finditer(DATUM.sub(" ", text)) if len(re.sub(r"\D", "", m.group(0))) >= 8]
    return {"woerter": len(woerter), "telefon": len(tel), "mail": len(MAIL.findall(text)),
            "anschrift": len(ANSCHRIFT.findall(text)) + len(ANSCHRIFT2.findall(text)),
            "markt": len(MARKT.findall(text)), "nichtlateinisch": len(re.findall(r"[Ѐ-ӿ一-鿿]", text)), "zeichen": len(text.strip())}


def zone(m):
    """A = Personendaten-stark · B = Dokument/Screenshot · C = Grenzfall · None."""
    if m["mail"] > 0 or m["telefon"] > 0 or m["anschrift"] >= 2 or (m["anschrift"] >= 1 and m["zeichen"] > 60):
        return "A"
    if m["woerter"] >= 25 or (m["markt"] >= 2 and m["woerter"] >= 8) or m["nichtlateinisch"] >= 15:
        return "B"
    if 10 <= m["woerter"] < 25:
        return "C"
    return None


def lade_ids(pfad):
    ids = []
    for z in open(pfad, encoding="utf-8"):
        z = z.strip().split()[0] if z.strip() and not z.startswith("#") else ""
        if z.isdigit():
            ids.append(int(z))
    return ids


def bild_urls(x):
    """Reine Funktion: Foto-Adressen einer Judge.me-Bewertung (Eintrag {"urls": {"original", "huge", "compact", "small"}, …} oder blanke Adresse)."""
    urls = []
    for p in x.get("pictures") or []:
        d = (p.get("urls") or p) if isinstance(p, dict) else {"original": p}
        u = d.get("original") or d.get("huge") or d.get("compact")
        if u:
            urls.append(u)
    return urls


def lese_bewertungen(env, nur_ids=None, ratings=(1, 2, 3), nur_veroeffentlicht=True):
    """→ {id: [Bild-URL (1024 px), …]} für Bewertungen mit Foto."""
    import judgeme_doppel_wache as w
    from judgeme_fake_wache import hole
    b = w.basis(env)
    erg = {}
    for st in ratings:
        for seite in range(1, 101):
            rs = hole(f"{w.API}/reviews?" + urllib.parse.urlencode({**b, "per_page": 100, "page": seite, "rating": st})).get("reviews") or []
            for x in rs:
                if nur_ids is not None and x["id"] not in nur_ids:
                    continue
                if nur_veroeffentlicht and not (x.get("published") and x.get("curated") in (None, "ok")):
                    continue
                urls = bild_urls(x)
                if urls:
                    erg[x["id"]] = urls
            if len(rs) < 100:
                break
    return erg


def ocr_bild(rid, nr, url):
    os.makedirs(CACHE, exist_ok=True)
    bild, txt = f"{CACHE}/{rid}_{nr}.jpg", f"{CACHE}/{rid}_{nr}.txt"
    if not os.path.exists(txt):
        if not os.path.exists(bild):
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40) as r:
                open(bild, "wb").write(r.read())
        p = subprocess.run(["nice", "-n", "15", "env", "OMP_THREAD_LIMIT=1", "tesseract", bild, "stdout", "-l", "eng+deu", "--psm", "11"], capture_output=True, text=True, timeout=120)
        open(txt, "w", encoding="utf-8").write(p.stdout)
    return open(txt, encoding="utf-8", errors="replace").read()


def scan(bilder, arbeiter=3):
    """bilder = {id: [url, …]} → Liste (id, nr, zone, kennzahlen); nur Zone ≠ None."""
    jobs = [(rid, i, u) for rid, urls in bilder.items() for i, u in enumerate(urls)]

    def arbeit(j):
        rid, i, u = j
        try:
            m = merkmale(ocr_bild(rid, i, u))
        except Exception as e:  # noqa: BLE001
            return (rid, i, "?", {"fehler": type(e).__name__})
        return (rid, i, zone(m), m)
    with concurrent.futures.ThreadPoolExecutor(max_workers=arbeiter) as ex:
        res = list(ex.map(arbeit, jobs))
    return [r for r in res if r[2] is not None], len(jobs)


def kontaktbogen(kandidaten, pfad, spalten=6, kante=210):
    from PIL import Image, ImageDraw
    zeilen = (len(kandidaten) + spalten - 1) // spalten
    blatt = Image.new("RGB", (spalten * kante, max(1, zeilen) * kante), "white")
    dr = ImageDraw.Draw(blatt)
    for n, (rid, i, z, _m) in enumerate(kandidaten):
        try:
            im = Image.open(f"{CACHE}/{rid}_{i}.jpg").convert("RGB")
        except OSError:
            continue
        im.thumbnail((kante - 6, kante - 6))
        x, y = (n % spalten) * kante, (n // spalten) * kante
        blatt.paste(im, (x + 3, y + 3))
        dr.rectangle([x, y, x + 52, y + 12], fill="black")
        dr.text((x + 2, y + 1), f"{n}{z} {str(rid)[-5:]}", fill="yellow")
    blatt.save(pfad)


def schreibe(kandidaten):
    os.makedirs(os.path.dirname(AUSGABE), exist_ok=True)
    with open(AUSGABE, "w", encoding="utf-8") as f:
        f.write("# OCR-Kandidaten (Vorfilter, KEIN Urteil): Bewertungsfotos mit Etikett/Dokument/Screenshot-Merkmalen. Spalten: id\tBild-Nr\tZone\tKennzahlen. Keine Texte. Sichtprüfung nötig (--kontaktbogen).\n")
        for rid, i, z, m in sorted(kandidaten):
            f.write(f"{rid}\t{i}\t{z}\t" + ",".join(f"{k}={v}" for k, v in m.items() if k != "zeichen") + "\n")


def selbsttest():
    fehler, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {ist!r} ≠ {soll!r}")
    etikett = "To: Max Muster\nTel: +32479365702\nAddress: Musterstrasse 19 Brussels, Belgium\nZIP: 1831"
    chat = "Order inquiry Order status: Awaiting shopper confirmation Sorry, this item cannot be shipped immediately, please apply for a refund. Alibaba Translate Store seller chat message"
    produkt = "Quartz 5ATM"
    datum = "2026/1/4 17:44"
    gleich("Etikett mit Name/Telefon/Anschrift → A", zone(merkmale(etikett)), "A")
    gleich("Chat-Screenshot → B", zone(merkmale(chat)), "B")
    gleich("Produktfoto mit wenig Text → keine Zone", zone(merkmale(produkt)), None)
    gleich("Datumsstempel allein ist keine Telefonnummer", merkmale(datum)["telefon"], 0)
    gleich("10 Wörter → Grenzfall C", zone(merkmale(" ".join(["Packung"] * 12))), "C")
    gleich("Mail → A", zone(merkmale("write to anna.muster@example.com for help")), "A")
    gleich("leerer Text → keine Zone", zone(merkmale("")), None)
    gleich("Foto-Adressen: verschachtelt {urls:{original}}", bild_urls({"pictures": [{"urls": {"original": "https://x/a.jpg", "small": "https://x/s.jpg"}}]}), ["https://x/a.jpg"])
    gleich("Foto-Adressen: Rückfall huge/compact", bild_urls({"pictures": [{"urls": {"huge": "https://x/h.jpg"}}, {"urls": {"compact": "https://x/c.jpg"}}]}), ["https://x/h.jpg", "https://x/c.jpg"])
    gleich("Foto-Adressen: blanke Adresse", bild_urls({"pictures": ["https://x/b.jpg"]}), ["https://x/b.jpg"])
    gleich("Foto-Adressen: keine Bilder", bild_urls({"pictures": None}), [])
    gleich("Kennzahlen enthalten keine Texte", all(isinstance(v, int) for v in merkmale(etikett).values()), True)
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write("# Kopf\n123 Kommentar\n456\nabc\n")
    gleich("ID-Datei: Kopf, Kommentar und Müll", lade_ids(f.name), [123, 456])
    os.unlink(f.name)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"OK ({n[0]} Prüfungen)"))
    return 1 if fehler else 0


def main(arg):
    from judgeme_fake_wache import lade_env
    env = lade_env()
    if not env.get("JUDGEME_PRIVATE_TOKEN"):
        print("ABBRUCH: kein privater Judge.me-Token (/tmp/judgeme.env)")
        return 2
    bogen = None
    if "--kontaktbogen" in arg:
        bogen = arg[arg.index("--kontaktbogen") + 1]
    if "--ids-datei" in arg:
        ids = set(lade_ids(arg[arg.index("--ids-datei") + 1]))
        bilder = lese_bewertungen(env, nur_ids=ids, ratings=(1, 2, 3, 4, 5), nur_veroeffentlicht=False)
    else:
        bilder = lese_bewertungen(env)
    kand, anzahl = scan(bilder)
    schreibe(kand)
    z = collections.Counter(k[2] for k in kand)
    print(f"BILDER-SCAN: {len(bilder)} Bewertungen mit Foto, {anzahl} Bilder gelesen, Kandidaten {len(kand)} {dict(sorted(z.items()))} → {os.path.relpath(AUSGABE, REPO)} (nur Kennzahlen)")
    if bogen:
        kontaktbogen(sorted(kand), bogen)
        print(f"Kontaktbogen: {bogen} (enthält Personendaten — nach der Sichtung löschen, nie ins Repo)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a and a[0] in ("--ids-datei", "--sichtbar-1-3") and (a[0] != "--ids-datei" or len(a) >= 2) and all(x.startswith("--") or i > 0 for i, x in enumerate(a)):
        sys.exit(main(a))
    print("Unbekannte Schalter — erlaubt: --ids-datei PFAD [--kontaktbogen PNG] | --sichtbar-1-3 [--kontaktbogen PNG] | --selbsttest")
    sys.exit(2)
