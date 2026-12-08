#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bewertungsbilder_scan_0712.py — findet Judge.me-Bewertungsfotos, die Personendaten Dritter oder Marktplatz-Oberflächen zeigen (07.12.2026).

ANLASS (gemessen 07.12.2026 beim Wiederzeigen der 1–3★, automation/sterne_zeigen_0712.py): importierte Bewertungen (CJ/AliExpress-Käufer) tragen Fotos, und ein Teil davon ist KEIN Produktfoto:
Versandetiketten mit Name, Telefon und Anschrift der Käuferin (Belgien, Spanien), Zollpapiere, Bestell-/Chat-/Tracking-Screenshots der Marktplätze. In 495 Bewertungen mit 879 Fotos: 24 Bewertungen
(6 Etikett/Dokument, 18 Screenshot). Personendaten Dritter auf einer Produktseite sind ein Datenschutzrisiko (DSG/DSGVO).
GEMESSEN 08.12.2026 an den VERÖFFENTLICHTEN Bewertungen (3'397 Bewertungen mit 6'156 Fotos; die API liest je Stern höchstens 10'000): 516 Kandidaten (A 24 · B 108 · C 262 · W 122). Am Kontaktbogen gesichtet: alle 24 der Zone A,
alle 71 Kandidaten im Fenster des 24.09.-Nachhol-Laufs (IDs 1,349–1,351 Mrd., dort lagen die 6 Etiketten der ausgeblendeten Bewertungen) und der einzige Marktplatz-Screenshot der Zone B. Befund: 2 Fotos mit Personendaten
Dritter (Versandetikett mit Name, Strasse, Ort, PLZ; Screenshot mit Name und Gutscheincode) und 1 Marktplatz-Screenshot, alle 3 ausgeblendet (`--ausblenden`, Ledger bild_ausgeblendet_sichtbar.tsv). Etiketten und Screenshots
liegen fast nur in 1★-Bewertungen (Lieferbeschwerden): unter den veröffentlichten gibt es kaum welche. NICHT gesichtet: Zone B (ausser 24.09.-Fenster), C und W der übrigen Zeiträume — Rest-Risiko, nur per Sichtung am Kontaktbogen zu schliessen.

WAS ES TUT (nur lesen): lädt die Fotos der angegebenen Bewertungen (Judge.me-CDN, Originalgrösse), liest sie per OCR (tesseract, ein Thread je Prozess) und markiert KANDIDATEN:
  Zone A = Personendaten-stark (Telefonnummer, Mail, Anschrift-Stichwörter), Zone B = Dokument/Screenshot (viel Text, Marktplatz-Wörter, kyrillisch/chinesisch), Zone C = Grenzfall (10–24 Wörter).
  Zone W = dokumentartig (Weissanteil der Pixel ≥ 0,20, fängt Bildschirmfotos/Chat-Screenshots).
  Die Automatik ist ein Vorfilter, KEIN Urteil. GEMESSEN am geprüften Bestand (495 Bewertungen/879 Fotos, 24 echte Treffer, 07.12.2026): OCR-Zonen A/B/C finden 17 von 24, plus Zone W 21 von 24 (Bildschirmfotos 18 von 18);
  die 6 Etikett-/Dokument-Fotos nur 3 von 6 (Fotos von Paketaufklebern ohne lesbare Schrift haben weder OCR- noch Helligkeitsmerkmal), Fehlalarme ~5 % der Bewertungen. Darum schreibt `--kontaktbogen` die Kandidaten
  als Bild (nach /tmp, enthält Personendaten — NIE ins Repo), und der Mensch (oder die Sitzung per Bildansicht) entscheidet. Für Etiketten hilft nur die Sichtung der GANZEN Bildmenge am Kontaktbogen.
AUSGABE: dropship/sterne-0712/bild_kandidaten_<ids|sichtbar>.tsv — id<TAB>Bild-Nr<TAB>Zone<TAB>Kennzahlen (Wörter, Telefon, Mail, Anschrift, Markt, Nichtlateinisch); KEINE erkannten Texte, keine Adressen.
Entschiedene Treffer gehören in dropship/sterne-0712/bild_ausnahmen.tsv (id<TAB>Grund); Judge.me-Bewertungen mit Treffer ausblenden: PUT curated=spam (umkehrbar), nie löschen.

  python3 automation/bewertungsbilder_scan_0712.py --ids-datei PFAD                 # Review-IDs, eine je Zeile (# = Kommentar), egal ob sichtbar
  python3 automation/bewertungsbilder_scan_0712.py --sichtbar [--sterne 4,5]        # alle VERÖFFENTLICHTEN Bewertungen mit Foto (Standard: 1–5★; die API liest je Stern höchstens 10'000)
  python3 automation/bewertungsbilder_scan_0712.py --sichtbar --nur-zaehlen        # nur zählen (Bewertungen/Fotos), nichts herunterladen
  python3 automation/bewertungsbilder_scan_0712.py --sichtbar --kontaktbogen /tmp/kb   # zusätzlich Kontaktbögen /tmp/kb_1.png, /tmp/kb_2.png … (24 Bilder je Bogen)
  SCHARF=1 python3 automation/bewertungsbilder_scan_0712.py --ausblenden PFAD       # blendet die gesichteten Treffer aus (PUT curated=spam, nie löschen; PFAD: eine ID je Zeile + Grund; ohne SCHARF nur Trockenlauf)
  SCHARF=1 python3 automation/bewertungsbilder_scan_0712.py --zurueck-ausgeblendet  # zeigt genau die damit ausgeblendeten wieder (Ledger dropship/sterne-0712/bild_ausgeblendet_sichtbar.tsv)
  python3 automation/bewertungsbilder_scan_0712.py --selbsttest
Echte Kundenbewertungen (kein Importer-Absender) fasst `--ausblenden` nie an.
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


def weissanteil(pfad):
    """Anteil der (fast) weissen Pixel (Grau ≥ 225) eines Fotos — Bildschirmfotos/Chats/Dokumente liegen weit über Produktfotos (Median 0,70 gegen 0,008)."""
    from PIL import Image
    im = Image.open(pfad).convert("L")
    im.thumbnail((160, 160))
    px = im.tobytes()
    return sum(1 for p in px if p >= 225) / max(1, len(px))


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


def lese_einzeln(env, ids):
    """→ {id: [Bild-URL, …]} für genau diese Bewertungen (eine Anfrage je ID, egal ob sichtbar); nicht lesbare IDs werden gemeldet."""
    import judgeme_doppel_wache as w
    from judgeme_fake_wache import hole
    b = w.basis(env)
    erg, fehl = {}, []
    try:                                                   # Zwischenspeicher einer früheren --sichtbar-Lesung: spart eine Anfrage je ID
        zs = {int(k): v for k, v in json.load(open(f"{CACHE}/bilder_sichtbar.json")).items()}
    except (OSError, ValueError):
        zs = {}
    for rid in sorted(ids):
        if rid in zs:
            erg[rid] = zs[rid]
            continue
        try:
            d = hole(f"{w.API}/reviews/{rid}?" + urllib.parse.urlencode(b))
            urls = bild_urls(d.get("review") or d)
            if urls:
                erg[rid] = urls
        except Exception as e:  # noqa: BLE001
            fehl.append((rid, type(e).__name__))
    if fehl:
        print(f"WARNUNG: {len(fehl)} IDs nicht lesbar: {fehl[:5]}")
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
            z = zone(m)
            if z is None:
                m["weiss_promille"] = int(1000 * weissanteil(f"{CACHE}/{rid}_{i}.jpg"))
                if m["weiss_promille"] >= 200:
                    z = "W"
            return (rid, i, z, m)
        except Exception as e:  # noqa: BLE001
            return (rid, i, "?", {"fehler": type(e).__name__})
    with concurrent.futures.ThreadPoolExecutor(max_workers=arbeiter) as ex:
        res = list(ex.map(arbeit, jobs))
    return [r for r in res if r[2] is not None], len(jobs)


def kontaktbogen(kandidaten, prefix, spalten=6, zeilen=4, kante=300):
    """Schreibt Kontaktbögen prefix_1.png, prefix_2.png … (je spalten×zeilen Bilder); Rückgabe: Dateiliste."""
    from PIL import Image, ImageDraw
    je, dateien = spalten * zeilen, []
    for seite, start in enumerate(range(0, len(kandidaten), je), 1):
        blatt = Image.new("RGB", (spalten * kante, zeilen * kante), "white")
        dr = ImageDraw.Draw(blatt)
        for n, (rid, i, z, _m) in enumerate(kandidaten[start:start + je]):
            try:
                im = Image.open(f"{CACHE}/{rid}_{i}.jpg").convert("RGB")
            except OSError:
                continue
            im.thumbnail((kante - 6, kante - 6))
            x, y = (n % spalten) * kante, (n // spalten) * kante
            blatt.paste(im, (x + 3, y + 3))
            dr.rectangle([x, y, x + 104, y + 12], fill="black")
            dr.text((x + 2, y + 1), f"{start + n}{z} …{str(rid)[-6:]}", fill="yellow")
        pfad = f"{prefix}_{seite}.png"
        blatt.save(pfad)
        dateien.append(pfad)
    return dateien


def schreibe(kandidaten, pfad):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write("# OCR-Kandidaten (Vorfilter, KEIN Urteil): Bewertungsfotos mit Etikett/Dokument/Screenshot-Merkmalen. Spalten: id\tBild-Nr\tZone\tKennzahlen. Keine Texte. Sichtprüfung nötig (--kontaktbogen).\n")
        for rid, i, z, m in sorted(kandidaten, key=lambda k: (k[0], k[1])):
            f.write(f"{rid}\t{i}\t{z}\t" + ",".join(f"{k}={v}" for k, v in m.items() if k != "zeichen") + "\n")


LEDGER_AUS = os.path.join(REPO, "dropship", "sterne-0712", "bild_ausgeblendet_sichtbar.tsv")


def lade_eintraege(pfad):
    """Datei → [(id, grund)]; eine ID je Zeile, Rest der Zeile = Grund; # = Kommentar."""
    erg = []
    for z in open(pfad, encoding="utf-8"):
        if not z.strip() or z.lstrip().startswith("#"):
            continue
        teile = re.split(r"[\t ]+", z.strip(), maxsplit=1)
        if teile[0].isdigit():
            erg.append((int(teile[0]), teile[1].strip() if len(teile) > 1 else "bild:personendaten"))
    return erg


def _ledger_aus(*felder):
    os.makedirs(os.path.dirname(LEDGER_AUS), exist_ok=True)
    with open(LEDGER_AUS, "a", encoding="utf-8") as f:
        f.write("\t".join(str(x) for x in felder) + "\n")


def ausblenden(env, eintraege, scharf):
    """Blendet gesichtete Treffer aus (PUT curated=spam) und liest zurück; Ledger-Zeile SOFORT nach dem PUT. Echte Kundenbewertungen werden nie angefasst."""
    import time as _t
    import sterne_zeigen_0712 as z
    fehler = 0
    for rid, grund in eintraege:
        e = z._eintrag(z.lies(env, rid))
        if not e["import"]:
            print(f"{rid}: ÜBERSPRUNGEN (echte Kundenbewertung wird nie angefasst)")
            continue
        if not e["published"]:
            print(f"{rid}: schon ausgeblendet")
            continue
        if not scharf:
            print(f"{rid}: TROCKEN — würde ausblenden ({grund})")
            continue
        res = z.put(env, rid, "spam")
        _ledger_aus(rid, _t.strftime("%FT%TZ", _t.gmtime()), "ausblenden", "put-ok" if res == "ok" else res, grund)
        nach = z.lies(env, rid)
        ok = res == "ok" and not nach.get("published") and nach.get("curated") == "spam"
        fehler += 0 if ok else 1
        print(f"{rid}: {'ausgeblendet und zurückgelesen' if ok else 'FEHLER ' + res}")
    return 1 if fehler else 0


def zurueck_ausgeblendet(env, scharf):
    """Zeigt genau die IDs wieder (curated=ok), die `ausblenden` laut Ledger ausgeblendet hat."""
    import time as _t
    import sterne_zeigen_0712 as z
    ids = []
    try:
        for zl in open(LEDGER_AUS, encoding="utf-8"):
            f = zl.rstrip("\n").split("\t")
            if len(f) >= 4 and f[0].isdigit():
                if f[2] == "ausblenden" and f[3] == "put-ok" and int(f[0]) not in ids:
                    ids.append(int(f[0]))
                elif f[2] == "wieder-zeigen" and f[3] == "put-ok" and int(f[0]) in ids:
                    ids.remove(int(f[0]))
    except OSError:
        pass
    print(f"{len(ids)} Bewertungen laut Ledger ausgeblendet" + ("" if scharf else " — TROCKEN (SCHARF=1 zeigt sie wieder)"))
    fehler = 0
    for rid in ids if scharf else []:
        res = z.put(env, rid, "ok")
        _ledger_aus(rid, _t.strftime("%FT%TZ", _t.gmtime()), "wieder-zeigen", "put-ok" if res == "ok" else res, "rueckweg")
        nach = z.lies(env, rid)
        ok = res == "ok" and nach.get("published")
        fehler += 0 if ok else 1
        print(f"{rid}: {'wieder sichtbar' if ok else 'FEHLER ' + res}")
    return 1 if fehler else 0


def parse_args(a):
    """Reine Funktion: → (modus, optionen) oder None bei jedem unbekannten oder unvollständigen Schalter. modus: selbsttest | ids | sichtbar."""
    opt = {"ids_datei": None, "sterne": (1, 2, 3, 4, 5), "bogen": None, "zaehlen": False}
    if a == ["--selbsttest"]:
        return "selbsttest", opt
    if a == ["--zurueck-ausgeblendet"]:
        return "zurueck_aus", opt
    if len(a) == 2 and a[0] == "--ausblenden" and not a[1].startswith("--"):
        opt["ids_datei"] = a[1]
        return "ausblenden", opt
    modus, i = None, 0
    while i < len(a):
        s, nxt = a[i], (a[i + 1] if i + 1 < len(a) else None)
        if s == "--ids-datei" and nxt and not nxt.startswith("--") and modus is None:
            modus, opt["ids_datei"], i = "ids", nxt, i + 2
        elif s == "--sichtbar" and modus is None:
            modus, i = "sichtbar", i + 1
        elif s == "--sterne" and nxt and re.fullmatch(r"[1-5](,[1-5])*", nxt):
            opt["sterne"], i = tuple(sorted({int(x) for x in nxt.split(",")})), i + 2
        elif s == "--kontaktbogen" and nxt and not nxt.startswith("--"):
            opt["bogen"], i = nxt, i + 2
        elif s == "--nur-zaehlen":
            opt["zaehlen"], i = True, i + 1
        else:
            return None
    if modus is None or (modus == "ids" and "--sterne" in a):
        return None
    return modus, opt


def selbsttest():
    fehler, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {ist!r} ≠ {soll!r}")
    etikett = "To: Max Muster\nTel: +32470000000\nAddress: Musterstrasse 19 Musterstadt, Belgium\nZIP: 1000"   # erfundene Testdaten (nie Daten aus echten Etiketten verwenden)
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
    gleich("Kennzahlen enthalten keine Texte", all(isinstance(v, int) for v in merkmale(etikett).values()), True)
    gleich("Foto-Adressen: verschachtelt {urls:{original}}", bild_urls({"pictures": [{"urls": {"original": "https://x/a.jpg", "small": "https://x/s.jpg"}}]}), ["https://x/a.jpg"])
    gleich("Foto-Adressen: Rückfall huge/compact", bild_urls({"pictures": [{"urls": {"huge": "https://x/h.jpg"}}, {"urls": {"compact": "https://x/c.jpg"}}]}), ["https://x/h.jpg", "https://x/c.jpg"])
    gleich("Foto-Adressen: blanke Adresse", bild_urls({"pictures": ["https://x/b.jpg"]}), ["https://x/b.jpg"])
    gleich("Foto-Adressen: keine Bilder", bild_urls({"pictures": None}), [])
    from PIL import Image
    import tempfile as _t
    with _t.TemporaryDirectory() as td:
        Image.new("L", (200, 300), 255).save(td + "/weiss.png")
        Image.new("L", (200, 300), 40).save(td + "/dunkel.png")
        gleich("Weissanteil: weisses Bild ≈ 1", round(weissanteil(td + "/weiss.png"), 2), 1.0)
        gleich("Weissanteil: dunkles Bild ≈ 0", round(weissanteil(td + "/dunkel.png"), 2), 0.0)
    gleich("CLI: --sichtbar", parse_args(["--sichtbar"])[0], "sichtbar")
    gleich("CLI: --sichtbar --sterne 5,4", parse_args(["--sichtbar", "--sterne", "5,4"])[1]["sterne"], (4, 5))
    gleich("CLI: --ids-datei PFAD --kontaktbogen X", parse_args(["--ids-datei", "/tmp/i.txt", "--kontaktbogen", "/tmp/kb"])[1]["bogen"], "/tmp/kb")
    gleich("CLI: --ausblenden PFAD", parse_args(["--ausblenden", "/tmp/x.txt"]), ("ausblenden", {"ids_datei": "/tmp/x.txt", "sterne": (1, 2, 3, 4, 5), "bogen": None, "zaehlen": False}))
    gleich("CLI: --ausblenden ohne Pfad → None", parse_args(["--ausblenden"]), None)
    gleich("CLI: --zurueck-ausgeblendet", parse_args(["--zurueck-ausgeblendet"])[0], "zurueck_aus")
    gleich("CLI: --zurueck-ausgeblendet mit Zusatz → None", parse_args(["--zurueck-ausgeblendet", "--sichtbar"]), None)
    with _t.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f2:
        f2.write("# Kopf\n1337811112 bild:etikett\n1347534556\tbild:name\n999\nabc kein\n")
    gleich("Ausblenden-Liste: ID + Grund, Standardgrund, Müll", lade_eintraege(f2.name), [(1337811112, "bild:etikett"), (1347534556, "bild:name"), (999, "bild:personendaten")])
    os.unlink(f2.name)
    gleich("CLI: --nur-zaehlen", parse_args(["--sichtbar", "--nur-zaehlen"])[1]["zaehlen"], True)
    gleich("CLI: unbekannter Schalter → None", parse_args(["--sichtbar", "--loeschen"]), None)
    gleich("CLI: --ids-datei ohne Pfad → None", parse_args(["--ids-datei"]), None)
    gleich("CLI: ohne Modus → None", parse_args(["--kontaktbogen", "/tmp/kb"]), None)
    gleich("CLI: Sterne 6 → None", parse_args(["--sichtbar", "--sterne", "6"]), None)
    gleich("CLI: nichts → None", parse_args([]), None)
    gleich("CLI: beide Modi → None", parse_args(["--sichtbar", "--ids-datei", "/tmp/i.txt"]), None)
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write("# Kopf\n123 Kommentar\n456\nabc\n")
    gleich("ID-Datei: Kopf, Kommentar und Müll", lade_ids(f.name), [123, 456])
    os.unlink(f.name)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"OK ({n[0]} Prüfungen)"))
    return 1 if fehler else 0


def main(modus, opt):
    from judgeme_fake_wache import lade_env
    env = lade_env()
    if not env.get("JUDGEME_PRIVATE_TOKEN"):
        print("ABBRUCH: kein privater Judge.me-Token (/tmp/judgeme.env)")
        return 2
    if modus == "ausblenden":
        return ausblenden(env, lade_eintraege(opt["ids_datei"]), os.environ.get("SCHARF") == "1")
    if modus == "zurueck_aus":
        return zurueck_ausgeblendet(env, os.environ.get("SCHARF") == "1")
    if modus == "ids":
        ids = set(lade_ids(opt["ids_datei"]))
        bilder = lese_einzeln(env, ids)
    else:
        bilder = lese_bewertungen(env, ratings=opt["sterne"])
    os.makedirs(CACHE, exist_ok=True)
    json.dump({str(k): v for k, v in bilder.items()}, open(f"{CACHE}/bilder_{modus}.json", "w"))
    if opt["zaehlen"]:
        print(f"ZÄHLUNG: {len(bilder)} Bewertungen mit Foto, {sum(len(v) for v in bilder.values())} Fotos (Adressen unter {CACHE}/bilder_{modus}.json, nichts geladen)")
        return 0
    kand, anzahl = scan(bilder)
    aus = os.path.join(REPO, "dropship", "sterne-0712", f"bild_kandidaten_{modus}.tsv")
    schreibe(kand, aus)
    z = collections.Counter(k[2] for k in kand)
    print(f"BILDER-SCAN: {len(bilder)} Bewertungen mit Foto, {anzahl} Bilder gelesen, Kandidaten {len(kand)} {dict(sorted(z.items()))} → {os.path.relpath(aus, REPO)} (nur Kennzahlen; '?' = Bild nicht ladbar)")
    if opt["bogen"] and kand:
        dateien = kontaktbogen(sorted(kand, key=lambda k: (k[0], k[1])), opt["bogen"])
        print(f"Kontaktbögen: {len(dateien)} Datei(en) {opt['bogen']}_1.png … (enthalten Personendaten — nach der Sichtung löschen, nie ins Repo)")
    return 0


if __name__ == "__main__":
    erg = parse_args(sys.argv[1:])
    if erg is None:
        print("Unbekannte oder unvollständige Schalter — erlaubt: --ids-datei PFAD [--kontaktbogen PREFIX] | --sichtbar [--sterne 4,5] [--nur-zaehlen] [--kontaktbogen PREFIX] | --selbsttest")
        sys.exit(2)
    sys.exit(selbsttest() if erg[0] == "selbsttest" else main(*erg))
