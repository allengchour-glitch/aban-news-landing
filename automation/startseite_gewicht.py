#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""startseite_gewicht.py — Messgerät «Gewicht der Startseite» (Stufe A, Schritt A0, 14.10.2026)

ANLASS: dropship/STARTSEITE-UMBAU-PLAN-2026-10-13.md. Die Startseite wiegt 2'907'136 B HTML (gemessen 14.10. 09:31, iPhone-
Kennung, frisch gerendert: server-timing processing 1'031 ms). Sie hat 832 Links, 151 Überschriften und eine einzige H1 «LuxeStyle»,
die versteckt ist. Dazu kommen 360× «?variant=», 124 Produktkarten, 405 <img>, 120× das Häkchen-SVG «checkmark-burst» und
120× «zoom-out--details». Ohne Messgerät lässt sich weder ein Gewinn der Verschlankung belegen noch eine neue Aufblähung
(neue Reihe, App, Theme-Update) bemerken. Die vorhandene Bildlast-Wache (startseite_bildlast.mjs) zählt nur Bilder beim Öffnen.

MESSUNG: curl mit iPhone-Kennung über den Proxy. ⚠️ Unsere IP bekommt manchmal eine alte Bot-Cache-Kopie (CLAUDE.md 19.08.):
Wenn der Server-Timing-Kopf fehlt oder processing < 100 ms, gilt das als Cache-Treffer. Die Zeile wird dann als «Cache» markiert
und zählt nicht für Grenzen.
  python3 automation/startseite_gewicht.py              misst https://luxestyle.ch/ → Zeile + Ledger dropship/_startseite_gewicht.tsv
  python3 automation/startseite_gewicht.py --datei X     misst eine gespeicherte HTML-Datei (kein Ledger)
  python3 automation/startseite_gewicht.py --selbsttest
GRENZEN (14.10. nach Stufe A2–A5 nachgezogen, Messwert + ~10 %): Bytes 2'700'000 · Links 920 · Überschriften 35 ·
?variant= 10 · genau 1 H1, sichtbar.

GOOGLEBOT-2-MiB (21.10.2026, Spähtrupp wf_32ed9d12 L2, QUELLE developers.google.com/search/docs/crawling-indexing/googlebot: «crawls the
first 2MB of a supported file type», Grenze gilt für die UNKOMPRIMIERTEN Daten, danach bricht der Abruf ab): Die Startseite wiegt 2.48 MB, die
Fussleiste beginnt bei Byte ~2'407'000 — hinter dem Schnitt liegen die CREATED_DESC-Reihen sport-outdoor/make-up (Neuware-Links), die
Vertrauens-Kacheln und alle Rechtstexte-Links des Fusses. Die Grenze 2'700'000 oben schlägt am 2-MiB-Limit nie an. Darum zeigt die Zeile jetzt
«Fussleiste bei Byte N (Googlebot 2 MiB: +M KB zu viel)» als Hinweis; GRENZE['fuss'] hält die Fussleiste mindestens dort, wo sie heute steht
(Wachstum = ⚠️), ZIEL_FUSS ist das Ziel des Umbaus (Plan dropship/STARTSEITE-UMBAU-PLAN-2026-10-13.md, offene Punkte A6–A9: 2-MiB-Ziel ≤ 1.95 MB).
"""
import datetime as dt
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(REPO, "dropship", "_startseite_gewicht.tsv")
URL = "https://luxestyle.ch/"
UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
      "Version/17.0 Mobile/15E148 Safari/604.1")
# 14.10. 10:30 nach A2–A5 nachgezogen (gemessen 2.46 MB · 833 Links · 30 Ü · 0× ?variant=) — Messwert + ~10 %:
# 02.12.2026 NEU GEEICHT (Theme-Wechsel 21.11., gemessen 1.28 MB · 1680 Links · 126 Ü): Das Menü im Header (Desktop-Mega-Menü + Drawer) trägt 542 KB und
# 1451 der 1680 Links, steht auf JEDER Seite und ist mit den Kategorie-Bauten vom Oktober bewusst gewachsen — «links 1680 > 920» war darum Dauer-Rot ohne
# Aussagekraft für die Startseite. Jetzt getrennt: Kopf (Menü) und Inhalt (<main>) je mit eigener Grenze auf Messwert + Luft; die Gesamtzahlen bleiben in
# der Zeile und im Ledger, lösen aber nichts mehr aus. Hebel fürs Menü: dropship/STARTSEITE-MENUE-GEWICHT-2026-12-02.md.
GRENZE = {"bytes": 1_600_000, "variant_links": 10, "fuss": 1_400_000,
          "kopf_links": 1_700, "kopf_bytes": 650_000, "inhalt_links": 200, "inhalt_ue": 140}
GOOGLEBOT_LIMIT = 2_097_152          # 2 MiB unkomprimiert (Google-Doku, 21.10.2026)
ZIEL_FUSS = 1_950_000                # Umbauziel: Fussleiste VOR dem Googlebot-Schnitt, mit Luft
H1_SICHTBAR_PFLICHT = True           # seit A5 steht die H1 sichtbar im Hero


def abschnitt(html, anfang, ende):
    """Text zwischen dem ersten «anfang» und dem folgenden «ende» (Kleinschreibung egal); leer, wenn eine Marke fehlt."""
    low = html.lower()
    i = low.find(anfang)
    j = low.find(ende, i + 1) if i >= 0 else -1
    return html[i:j] if i >= 0 and j > i else ""


def zaehlen(html):
    h1 = re.findall(r"<h1\b([^>]*)>(.*?)</h1>", html, re.S | re.I)
    roh = html.encode("utf-8")
    fuss = roh.find(b"<footer")
    kopf = abschnitt(html, "<header", "</header>")      # Menü: Desktop-Mega-Menü + mobiler Drawer, steht auf JEDER Seite
    inhalt = abschnitt(html, "<main", "</main>")        # eigentliche Startseite
    return {
        "bytes": len(roh),
        "fuss": fuss if fuss >= 0 else len(roh),
        "links": len(re.findall(r"<a\s[^>]*href=", html, re.I)),
        "ueberschriften": len(re.findall(r"<h[1-6]\b", html, re.I)),
        "kopf_bytes": len(kopf.encode("utf-8")),
        "kopf_links": len(re.findall(r"<a\s[^>]*href=", kopf, re.I)),
        "inhalt_links": len(re.findall(r"<a\s[^>]*href=", inhalt, re.I)),
        "inhalt_ue": len(re.findall(r"<h[1-6]\b", inhalt, re.I)),
        "h1": len(h1),
        "h1_versteckt": sum(1 for attr, _ in h1 if "visually-hidden" in attr),
        "h1_text": re.sub(r"<[^>]+>|\s+", " ", h1[0][1]).strip()[:60] if h1 else "",
        "variant_links": len(re.findall(r"\?variant=\d", html)),
        "karten": len(re.findall(r"<product-card\b", html)),
        "img": len(re.findall(r"<img\b", html, re.I)),
        "burst": html.count("checkmark-burst"),
        "zoom_out": html.count("zoom-out--details"),
    }


def befunde(z, cache):
    if cache:
        return []
    b = [f"{k} {z[k]} > {g}" for k, g in GRENZE.items() if k in z and z[k] > g and k != "fuss"]
    if z.get("fuss", 0) > GRENZE["fuss"]:
        b.append(f"Fussleiste bei Byte {z['fuss']} (Wachstum über {GRENZE['fuss']})")
    if z["h1"] != 1:
        b.append(f"H1 {z['h1']}× (Soll 1)")
    if H1_SICHTBAR_PFLICHT and z["h1_versteckt"]:
        b.append("H1 versteckt")
    return b


def holen():
    r = subprocess.run(["curl", "-s", "-A", UA, "-D", "-", "--max-time", "90", URL], capture_output=True)
    roh = r.stdout.decode("utf-8", "replace")
    kopf, _, html = roh.partition("\r\n\r\n")
    while kopf.startswith("HTTP/") and html.startswith("HTTP/"):      # Weiterleitungen/100-continue
        kopf, _, html = html.partition("\r\n\r\n")
    m = re.search(r"processing;dur=([\d.]+)", kopf)
    proc = float(m.group(1)) if m else None
    return html, proc


def zeile(z, proc, cache, b):
    return (f"STARTSEITE-GEWICHT: {'⚠️ ' if b else ''}{z['bytes'] / 1e6:.2f} MB · {z['links']} Links · {z['ueberschriften']} Ü · "
            f"H1 {z['h1']}× ({'versteckt' if z['h1_versteckt'] else 'sichtbar'} «{z['h1_text']}») · {z['variant_links']}× ?variant= · "
            f"{z['karten']} Karten · {z['img']} img · {z['burst']}× Häkchen-SVG"
            f" · Kopf (Menü) {z['kopf_bytes'] // 1000} KB / {z['kopf_links']} Links · Inhalt {z['inhalt_links']} Links / {z['inhalt_ue']} Ü"
            f" · Fussleiste bei Byte {z['fuss']}"
            f"{' (Googlebot liest 2 MiB: ' + format((z['fuss'] - GOOGLEBOT_LIMIT) // 1000, ',').replace(',', chr(39)) + ' KB davor zu viel, Ziel ≤ ' + format(ZIEL_FUSS // 1000, ',').replace(',', chr(39)) + ' KB)' if z['fuss'] > GOOGLEBOT_LIMIT else ' (vor dem Googlebot-Schnitt)'}"
            f"{' · Cache-Kopie (zählt nicht)' if cache else f' · proc {proc:.0f} ms' if proc else ''}"
            + (" · " + "; ".join(b) if b else ""))


def selbsttest():
    karte = '<product-card><a href="/products/x?variant=1">x</a><h3>T</h3><img src=a.jpg>checkmark-burst zoom-out--details</product-card>'
    basis = '<html><h1 class="visually-hidden">LuxeStyle</h1><h2>Hero</h2>' + karte * 3 + '</html>'
    z = zaehlen(basis)
    faelle = [
        ("Grundzählung", (z["karten"], z["links"], z["ueberschriften"], z["h1"], z["h1_versteckt"], z["variant_links"]), (3, 3, 5, 1, 1, 3)),
        ("doppelte Reihe zählt", zaehlen(basis.replace(karte * 3, karte * 6))["karten"], 6),
        ("zweite H1 → Befund", bool(befunde(zaehlen(basis + '<h1>Neu</h1>'), False)), True),
        ("Cache-Kopie → keine Befunde", befunde(zaehlen(basis + '<h1>x</h1>'), True), []),
        ("Grenze Inhalt-Links (201 > 200)", any("inhalt_links" in x for x in befunde(dict(z, inhalt_links=201, h1_versteckt=0), False)), True),
        ("Gesamt-Links lösen nichts mehr aus (Menü trägt sie, 02.12.)", befunde(dict(z, links=5000, ueberschriften=500, h1_versteckt=0), False), []),
        ("Menü wächst über die Grenze (1701 > 1700) → Befund", any("kopf_links" in x for x in befunde(dict(z, kopf_links=1701, h1_versteckt=0), False)), True),
        ("Menü-Gewicht wächst (650 001 B > 650 000) → Befund", any("kopf_bytes" in x for x in befunde(dict(z, kopf_bytes=650_001, h1_versteckt=0), False)), True),
        ("Menü auf dem Stand (02.12.: 542 KB / 1451 Links) → kein Befund", befunde(dict(z, kopf_bytes=542_000, kopf_links=1451, inhalt_links=153, inhalt_ue=116, h1_versteckt=0), False), []),
        ("Überschriften im Inhalt wachsen (141 > 140) → Befund", any("inhalt_ue" in x for x in befunde(dict(z, inhalt_ue=141, h1_versteckt=0), False)), True),
        ("Zählung trennt Kopf und Inhalt", (lambda k: (k["kopf_links"], k["inhalt_links"], k["inhalt_ue"], k["links"]))(zaehlen(
            '<html><header><a href="/a">a</a><a href="/b">b</a></header><main><h2>x</h2><a href="/c">c</a></main><footer><a href="/d">d</a></footer></html>')), (2, 1, 1, 4)),
        ("ohne <header>/<main>: Kopf und Inhalt = 0 (keine Ausnahme)", (lambda k: (k["kopf_bytes"], k["kopf_links"], k["inhalt_links"], k["inhalt_ue"]))(zaehlen("<html>abc</html>")), (0, 0, 0, 0)),
        ("Zeile nennt Kopf und Inhalt", "Kopf (Menü)" in zeile(dict(z, kopf_bytes=542_000, kopf_links=1451), 500, False, []), True),
        ("120× ?variant= → Befund", any("variant" in x for x in befunde(dict(z, variant_links=120, h1_versteckt=0), False)), True),
        ("versteckte H1 → Befund", "H1 versteckt" in befunde(z, False), True),
        ("H1-Text", z["h1_text"], "LuxeStyle"),
        ("?variant= nur mit Ziffer", zaehlen('<a href="/p?variant=">x</a>')["variant_links"], 0),
        ("Fussleiste-Offset", zaehlen('<html>' + 'x' * 1000 + '<footer>f</footer></html>')["fuss"], 6 + 1000),
        ("ohne Fussleiste: Länge", zaehlen('<html>abc</html>')["fuss"], len('<html>abc</html>')),
        ("Fussleiste wächst → Befund", any("Fussleiste" in x for x in befunde(dict(z, fuss=GRENZE["fuss"] + 1), False)), True),
        ("Fussleiste auf Stand (02.12.: Byte 1'126'613) → kein Befund", any("Fussleiste" in x for x in befunde(dict(z, fuss=1_126_613), False)), False),
        ("Fussleiste hinter Byte 1 400 001 → Befund (feste Zahl, nicht aus der Konstante)", any("Fussleiste" in x for x in befunde(dict(z, fuss=1_400_001, h1_versteckt=0), False)), True),
        ("Ledger-Zeile ohne fuss rechnet weiter", befunde({"bytes": 1, "links": 1, "ueberschriften": 1, "h1": 1, "h1_versteckt": 0, "variant_links": 0}, False), []),
        ("Zeile nennt Googlebot-Schnitt", "Googlebot liest 2 MiB" in zeile(dict(z, fuss=2_407_353, karten=1, img=1, burst=1), 500, False, []), True),
        ("Zeile: vor dem Schnitt", "vor dem Googlebot-Schnitt" in zeile(dict(z, fuss=1_900_000, karten=1, img=1, burst=1), 500, False, []), True),
    ]
    ok = 0
    for name, ist, soll in faelle:
        print(f"  {'OK  ' if ist == soll else 'FEHL'} {name} → {ist}")
        ok += ist == soll
    print("SELBSTTEST", "OK" if ok == len(faelle) else f"FEHLER ({len(faelle) - ok})")
    return 0 if ok == len(faelle) else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--datei" in a:
        z = zaehlen(open(a[a.index("--datei") + 1], encoding="utf-8", errors="replace").read())
        print(zeile(z, None, False, befunde(z, False)))
        sys.exit(0)
    html, proc = holen()
    if len(html) < 100_000:
        print(f"STARTSEITE-GEWICHT: unklar (nur {len(html)} B geladen)")
        sys.exit(1)
    cache = proc is None or proc < 100
    z = zaehlen(html)
    b = befunde(z, cache)
    print(zeile(z, proc, cache, b))
    kopf_alt = "zeit\tbytes\tlinks\tueberschriften\th1\th1_versteckt\tvariant\tkarten\timg\tburst\tzoom_out\tproc_ms\tcache\tfuss"
    kopf_neu = kopf_alt + "\tkopf_bytes\tkopf_links\tinhalt_links\tinhalt_ue"
    if os.path.exists(LEDGER):                         # 02.12.2026: vier Spalten hinten; der alte Kopf wird einmal ersetzt, alte Zeilen bleiben kürzer
        zeilen = open(LEDGER, encoding="utf-8").read().split("\n")
        if zeilen and zeilen[0] == kopf_alt:
            zeilen[0] = kopf_neu
            open(LEDGER, "w", encoding="utf-8").write("\n".join(zeilen))
    neu = not os.path.exists(LEDGER)
    with open(LEDGER, "a", encoding="utf-8") as f:
        if neu:
            f.write(kopf_neu + "\n")
        f.write("\t".join(map(str, [dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), z["bytes"], z["links"],
                                    z["ueberschriften"], z["h1"], z["h1_versteckt"], z["variant_links"], z["karten"], z["img"],
                                    z["burst"], z["zoom_out"], f"{proc:.0f}" if proc else "", int(cache), z["fuss"],
                                    z["kopf_bytes"], z["kopf_links"], z["inhalt_links"], z["inhalt_ue"]])) + "\n")
    sys.exit(0)        # Befund steht in der Zeile; Exit 1 nur bei «unklar» (sonst misst der Aufseher stündlich neu)
