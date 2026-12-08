#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hero_trend_deckel_0812.py — Startseite «Trends entdecken»: höchstens 20 Abfragen, damit die 21. Karte nicht als Dublette erscheint (Routine-Runde 08.12.2026, Aufgabe #137).

AUSGANG (GEMESSEN 08.12.2026 ~03:45 UTC, rawHtml der Startseite über Firecrawl, `maxAge: 0`): 21 Karten `lx-trend-card`, 20 verschiedene Handles — die 21. Karte
(«Abendkleid Sirène») ist eine Dublette der 20. Ursache: Shopifys Liquid-Objekt `all_products` kennt je Seite höchstens 20 verschiedene Handles (shopify.dev); die Reihe fragt
9 Hero-Pins (Betreiber 29.11., Einstellung `home_hero_products`) + bis zu 12 wechselnde Karten = 21 Handles ab (vorher war ein Pin ein Draft und rendert nichts → 20).
Die anderen Reihen der Seite (14 × 4 + 2 × 8 Karten `lx-edit-product-card`, ebenfalls `all_products`, aber in kurzen Schleifen; `lx-more-card` 10, `lxh-karte` 4) zeigen alle erwarteten Karten
ohne Dublette: gemessen trifft die Grenze nur die EINE Schleife mit 21 Abfragen (die 21. Abfrage liefert die 20. noch einmal; die id-Prüfung der Trend-Reihe lässt sie durch).

FIX (eine Zeile + eine Marke) in `sections/luxe-edit-home.liquid` des Live-Themes:
  {% for lx_trend_handle in lx_trend_handles %}   →   {% for lx_trend_handle in lx_trend_handles limit: 20 %}
  davor eine Liquid-Kommentarzeile mit der Marke LX-TREND-LIMIT20-0812 (die Theme-Marken-Wache meldet, wenn ein Theme-Update sie überschreibt).
Pins stehen vorn und bleiben alle erhalten; die letzte wechselnde Karte entfällt (11 statt 12).

  python3 automation/hero_trend_deckel_0812.py                         Trockenlauf: Live-Stand lesen, Diff zeigen — schreibt NICHTS
  SCHARF=1 python3 automation/hero_trend_deckel_0812.py --anwenden     Sicherung, Datei-Prüfsumme direkt vor dem Schreiben erneut lesen (abbrechen, wenn sie sich geändert hat),
                                                                       schreiben, zurücklesen (bis 5×), Stand schreiben
  python3 automation/hero_trend_deckel_0812.py --pruefen               Live-Datei trägt Marke + `limit: 20` und die alte Schleife ist weg (Exit 0 nur dann)
  python3 automation/hero_trend_deckel_0812.py --html <Datei>          Kundensicht: rawHtml der Startseite zählen — höchstens 20 Karten, keine Dublette (Exit 0 nur dann)
  SCHARF=1 python3 automation/hero_trend_deckel_0812.py --zurueck      RÜCKWEG: gesicherte Datei zurückschreiben — NUR wenn die Live-Datei noch genau dem Nachher-Stand entspricht (SHA-256), sonst Exit 3
  python3 automation/hero_trend_deckel_0812.py --selbsttest            offline (Fixturen, Gegenproben, Mutationsprobe), Exit 0 = grün
Sicherung/Stand: dropship/hero-trend-deckel-0812/ (Prüfsummen, keine Personendaten). Liest und schreibt nur diese eine Theme-Datei; KEIN CJ-Aufruf, KEIN git.
"""
import difflib
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(REPO, "tools"))

ORDNER = os.path.join(REPO, "dropship", "hero-trend-deckel-0812")
SICHERUNG = os.path.join(ORDNER, "sicherung", "sections__luxe-edit-home.liquid.vor-deckel-0812")
STAND = os.path.join(ORDNER, "stand.json")
LIQUID = "sections/luxe-edit-home.liquid"
MARKE = "LX-TREND-LIMIT20-0812"
GRENZE = 20
ALT_SCHLEIFE = "{% for lx_trend_handle in lx_trend_handles %}"
NEU_SCHLEIFE = "{% for lx_trend_handle in lx_trend_handles limit: " + str(GRENZE) + " %}"
ANKER = "{% assign lx_trend_count = 0 %}"
KOMMENTAR = ("{%- comment -%} " + MARKE + " (08.12.2026): höchstens " + str(GRENZE) + " Abfragen in «Trends entdecken» — Shopifys all_products kennt je Seite nur " + str(GRENZE)
             + " verschiedene Handles, die 21. Karte war eine Dublette der 20. Rückbau: limit-Angabe an der Schleife und diese Zeile entfernen "
             + "(SCHARF=1 python3 automation/hero_trend_deckel_0812.py --zurueck). {%- endcomment -%}")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ist_gedeckelt(liquid):
    """Marke vorhanden, Schleife mit limit, die ungedeckelte Schleife ist weg."""
    return MARKE in liquid and NEU_SCHLEIFE in liquid and ALT_SCHLEIFE not in liquid


def anwenden_text(liquid):
    """Text mit Deckel. Schon angewendet → unverändert. Sonst müssen Schleife und Anker GENAU einmal vorkommen (sonst ValueError, nichts raten)."""
    if ist_gedeckelt(liquid):
        return liquid
    if MARKE in liquid or NEU_SCHLEIFE in liquid:
        raise ValueError("halb angewendet (Marke ODER limit vorhanden) — von Hand klären")
    if liquid.count(ALT_SCHLEIFE) != 1:
        raise ValueError(f"Schleife der Trend-Reihe {liquid.count(ALT_SCHLEIFE)}× gefunden (erwartet genau 1×)")
    zeilen = [z for z in liquid.split("\n") if z.strip() == ANKER]
    if len(zeilen) != 1:
        raise ValueError(f"Anker «{ANKER}» {len(zeilen)}× als eigene Zeile gefunden (erwartet genau 1×)")
    ein = zeilen[0][: len(zeilen[0]) - len(zeilen[0].lstrip())]
    neu = liquid.replace(ALT_SCHLEIFE, NEU_SCHLEIFE)
    neu = neu.replace(zeilen[0], ein + KOMMENTAR + "\n" + zeilen[0], 1)
    return neu


def zeilen_diff(a, b):
    return [z for z in difflib.unified_diff(a.split("\n"), b.split("\n"), lineterm="", n=0) if z[:1] in "+-" and z[:3] not in ("+++", "---")]


def karten(html):
    """Handles der Karten `lx-trend-card` in Reihenfolge des Quelltexts."""
    out = []
    for a in re.findall(r"<a\b([^>]*)>", html or ""):
        c = re.search(r'class="([^"]*)"', a)
        if not c or "lx-trend-card" not in c.group(1).split():
            continue
        m = re.search(r'data-trend-handle="([^"]+)"', a)
        out.append(m.group(1) if m else "?")
    return out


def bewerte_html(html):
    """→ (ok, Text). ok = mindestens 1 Karte, höchstens 20 und keine Dublette."""
    k = karten(html)
    dup = sorted({h for h in k if k.count(h) > 1})
    if not k:
        return False, "keine Karte `lx-trend-card` im HTML gefunden (Seite nicht geladen oder Abschnitt fehlt)"
    if len(k) > GRENZE or dup:
        return False, f"{len(k)} Karten, {len(set(k))} verschieden" + (f", doppelt: {', '.join(d[:40] for d in dup)}" if dup else "")
    return True, f"{len(k)} Karten, alle verschieden"


# ---------- Shopify ----------
def _h():
    import hero_herrenuhr_0712 as h   # liest/schreibt Theme-Dateien (themeFilesUpsert), derselbe Weg wie der Hero-Pin
    return h


def live_lesen():
    h = _h()
    gql = h._gql()
    th = h.theme_main(gql)
    f = h.datei_lesen(gql, th["id"], LIQUID)
    return h, gql, th, f


def trockenlauf():
    h, gql, th, f = live_lesen()
    print(f"Live-Theme: {th['name']} ({th['id']}) · {LIQUID} md5 {f['md5']} sha256 {sha(f['content'])[:16]}… geändert {f['updated']}")
    if ist_gedeckelt(f["content"]):
        print("schon angewendet: Marke + limit vorhanden — nichts zu tun")
        return 0
    try:
        neu = anwenden_text(f["content"])
    except ValueError as e:
        print(f"⛔ {e}")
        return 2
    d = zeilen_diff(f["content"], neu)
    print(f"Diff (Trockenlauf): {len([z for z in d if z[0] == '-'])} Zeile entfernt, {len([z for z in d if z[0] == '+'])} Zeilen neu; neue Prüfsumme {sha(neu)[:16]}…")
    for z in d:
        print("   " + z.strip()[:230])
    return 0


def anwenden():
    if os.environ.get("SCHARF") != "1":
        print("Trockenlauf (SCHARF=1 fehlt) — nichts geschrieben")
        return trockenlauf()
    h, gql, th, f = live_lesen()
    if ist_gedeckelt(f["content"]):
        print("schon angewendet — nichts zu tun")
        return 0
    try:
        neu = anwenden_text(f["content"])
    except ValueError as e:
        print(f"⛔ {e}")
        return 2
    os.makedirs(os.path.dirname(SICHERUNG), exist_ok=True)
    if not os.path.exists(SICHERUNG):
        with open(SICHERUNG, "w", encoding="utf-8") as fh:
            fh.write(f["content"])
    # direkt vor dem Schreiben erneut lesen: hat inzwischen jemand die Datei geändert, nichts überschreiben
    f2 = h.datei_lesen(gql, th["id"], LIQUID)
    if f2["md5"] != f["md5"]:
        print(f"⛔ Datei hat sich zwischen Lesen und Schreiben geändert (md5 {f['md5']} → {f2['md5']}) — abgebrochen, nichts geschrieben")
        return 2
    h.datei_schreiben(gql, th["id"], LIQUID, neu)
    f3, ok = h.zuruecklesen(gql, th["id"], LIQUID, neu)
    stand = {"gesetzt": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "theme": th["id"], "datei": LIQUID, "vorher_sha256": sha(f["content"]), "vorher_md5": f["md5"],
             "nachher_sha256": sha(neu), "nachher_md5": f3["md5"] if f3 else None, "zurueckgelesen": bool(ok), "marke": MARKE}
    os.makedirs(ORDNER, exist_ok=True)
    with open(STAND, "w", encoding="utf-8") as fh:
        json.dump(stand, fh, indent=1, ensure_ascii=False)
    if not ok:
        print("⛔ Rücklesen weicht ab — Stand geschrieben, bitte --pruefen und notfalls --zurueck")
        return 3
    print(f"OK: {LIQUID} geschrieben und zurückgelesen (sha256 {sha(neu)[:16]}…), Sicherung {os.path.relpath(SICHERUNG, REPO)}")
    return 0


def pruefen():
    h, gql, th, f = live_lesen()
    if ist_gedeckelt(f["content"]):
        print(f"OK: Marke {MARKE} + limit: {GRENZE} in {LIQUID} (md5 {f['md5']}, geändert {f['updated']})")
        return 0
    print(f"⚠️ HERO-DECKEL: Marke/limit fehlt in {LIQUID} (md5 {f['md5']}, geändert {f['updated']}) — Theme-Update hat die Zeile überschrieben? → SCHARF=1 --anwenden")
    return 1


def zurueck():
    if not os.path.exists(STAND) or not os.path.exists(SICHERUNG):
        print("⛔ kein Stand/keine Sicherung — nichts zu tun")
        return 2
    stand = json.load(open(STAND, encoding="utf-8"))
    h, gql, th, f = live_lesen()
    if sha(f["content"]) != stand["nachher_sha256"]:
        print("⛔ Live-Datei entspricht nicht dem Nachher-Stand (inzwischen anders geändert) — NICHT überschrieben. Von Hand: limit-Angabe und Markenzeile entfernen.")
        return 3
    alt = open(SICHERUNG, encoding="utf-8").read()
    if sha(alt) != stand["vorher_sha256"]:
        print("⛔ Sicherung stimmt nicht mit dem Vorher-Stand überein — abgebrochen")
        return 3
    if os.environ.get("SCHARF") != "1":
        print("Trockenlauf (SCHARF=1 fehlt): würde die Sicherung zurückschreiben")
        return 0
    h.datei_schreiben(gql, th["id"], LIQUID, alt)
    _f, ok = h.zuruecklesen(gql, th["id"], LIQUID, alt)
    print("OK: zurückgeschrieben und zurückgelesen" if ok else "⛔ Rücklesen weicht ab")
    return 0 if ok else 3


def html_pruefen(pfad):
    ok, text = bewerte_html(open(pfad, encoding="utf-8", errors="replace").read())
    print(("OK: " if ok else "⚠️ HERO-KARTEN: ") + text)
    return 0 if ok else 1


# ---------- Selbsttest ----------
FIXTUR = "\n".join([
    "{% comment %}Fixtur (nachgebaut, kein echtes Theme){% endcomment %}",
    "    {% assign lx_pin_h = '' | split: ',' %}",
    "    {% for lx_trend_handle_x in lx_trend_handles_x %}decoy{% endfor %}",
    "    " + ANKER,
    "    {% capture lx_trend_cards %}",
    "      " + ALT_SCHLEIFE,
    "        {% assign lx_trend = all_products[lx_trend_handle] %}",
    "      {% endfor %}",
    "    {% endcapture %}",
])


def _html(handles):
    return "".join(f'<div><a class="lx-trend-card" href="/products/{h}" data-trend-product-id="1" data-trend-handle="{h}"></a></div>' for h in handles)


def selbsttest(fn=None):
    """fn = Namespace der geprüften Funktionen (Mutationsprobe tauscht einzelne aus). → Anzahl Fehlschläge."""
    fn = fn or globals()
    fehler = []

    def ok(b, t):
        if not b:
            fehler.append(t)

    def wirft(f, t):
        try:
            f()
        except ValueError:
            return
        except Exception as e:  # noqa: BLE001
            fehler.append(f"{t} (falsche Ausnahme {type(e).__name__})")
            return
        fehler.append(t)

    neu = fn["anwenden_text"](FIXTUR)
    ok(not fn["ist_gedeckelt"](FIXTUR), "Fixtur vorher nicht gedeckelt")
    ok(fn["ist_gedeckelt"](neu), "nach dem Anwenden gedeckelt (Marke + limit, alte Schleife weg)")
    ok(neu.count(MARKE) == 1 and neu.count(NEU_SCHLEIFE) == 1, "Marke und limit je genau einmal")
    d = fn["zeilen_diff"](FIXTUR, neu)
    ok(len([z for z in d if z[0] == "-"]) == 1 and len([z for z in d if z[0] == "+"]) == 2, "Diff = eine Schleifenzeile ersetzt + eine Kommentarzeile neu, sonst nichts")
    ok("lx_trend_handle_x in lx_trend_handles_x" in neu, "ähnliche Schleife (Köder) unberührt")
    ok(fn["anwenden_text"](neu) == neu, "zweites Anwenden ändert nichts (idempotent)")
    ok(neu.split("\n")[3].startswith("    {%- comment -%} " + MARKE), "Kommentarzeile steht vor dem Anker mit gleicher Einrückung")
    wirft(lambda: fn["anwenden_text"](FIXTUR.replace(ALT_SCHLEIFE, "")), "Schleife fehlt → ValueError")
    wirft(lambda: fn["anwenden_text"](FIXTUR + "\n" + ALT_SCHLEIFE), "Schleife doppelt → ValueError")
    wirft(lambda: fn["anwenden_text"](FIXTUR.replace(ANKER, "")), "Anker fehlt → ValueError")
    wirft(lambda: fn["anwenden_text"](FIXTUR.replace("    " + ANKER, "    " + ANKER + " " + ANKER)), "Anker nicht als eigene Zeile → ValueError")
    wirft(lambda: fn["anwenden_text"](FIXTUR.replace(ALT_SCHLEIFE, NEU_SCHLEIFE)), "halb angewendet (limit ohne Marke) → ValueError")
    ok(not fn["ist_gedeckelt"](FIXTUR.replace(ALT_SCHLEIFE, NEU_SCHLEIFE)), "limit allein ohne Marke gilt nicht als gedeckelt")
    ok(not fn["ist_gedeckelt"](neu.replace(MARKE, "X")), "Marke fehlt → nicht gedeckelt")
    ok(not fn["ist_gedeckelt"](neu + "\n" + ALT_SCHLEIFE), "ungedeckelte Schleife daneben → nicht gedeckelt")
    # Kundensicht
    zwanzig = [f"p{i}" for i in range(20)]
    ok(fn["bewerte_html"](_html(zwanzig))[0], "20 verschiedene Karten → ok")
    ok(not fn["bewerte_html"](_html(zwanzig + ["p19"]))[0], "21 Karten mit Dublette (Befund 08.12.) → nicht ok")
    ok(not fn["bewerte_html"](_html(zwanzig + ["p20"]))[0], "21 verschiedene Karten → nicht ok (über der Grenze)")
    ok(not fn["bewerte_html"](_html(["a", "b", "a"]))[0], "Dublette bei wenigen Karten → nicht ok")
    ok(fn["bewerte_html"](_html(["a", "b", "c"]))[0], "3 verschiedene Karten → ok")
    ok(not fn["bewerte_html"]("<html></html>")[0], "keine Karte → nicht ok (Seite nicht geladen ist kein «sauber»)")
    ok(fn["karten"](_html(["a"]) + '<a class="lx-trend-card-x" data-trend-handle="no">') == ["a"], "ähnliche Klasse zählt nicht als Karte")
    return fehler


def mutation():
    """Mutationsprobe: je eine kaputte Fassung der Kernfunktionen — der Selbsttest muss jede erkennen."""
    ns = dict(globals())
    mutanten = {
        "anwenden_text ohne limit": lambda l: l.replace(ALT_SCHLEIFE, ALT_SCHLEIFE) if ALT_SCHLEIFE in l else l,
        "anwenden_text ersetzt auch den Köder": lambda l: l.replace("{% for lx_trend_handle_x in lx_trend_handles_x %}", NEU_SCHLEIFE).replace(ALT_SCHLEIFE, NEU_SCHLEIFE),
        "anwenden_text ohne Marke": lambda l: l.replace(ALT_SCHLEIFE, NEU_SCHLEIFE),
    }
    miss = 0
    for name, f in mutanten.items():
        m = dict(ns)
        m["anwenden_text"] = f
        try:
            fe = selbsttest(m)
        except Exception:  # noqa: BLE001
            fe = ["Absturz"]
        print(("  erkannt: " if fe else "  ⚠️ NICHT erkannt: ") + name)
        miss += 0 if fe else 1
    m = dict(ns)
    m["bewerte_html"] = lambda html: (True, "immer ok")
    erk = bool(selbsttest(m))
    print(("  erkannt: " if erk else "  ⚠️ NICHT erkannt: ") + "bewerte_html lässt alles durch")
    miss += 0 if erk else 1
    m = dict(ns)
    m["ist_gedeckelt"] = lambda l: True
    erk = bool(selbsttest(m))
    print(("  erkannt: " if erk else "  ⚠️ NICHT erkannt: ") + "ist_gedeckelt immer wahr")
    miss += 0 if erk else 1
    return miss


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        fe = selbsttest()
        for t in fe:
            print("  ✗ " + t)
        miss = mutation() if not fe else 0
        if fe or miss:
            print(f"SELBSTTEST FEHLER ({len(fe)} Prüfungen, {miss} Mutanten nicht erkannt)")
            return 1
        print("SELBSTTEST OK (Fixturen, Gegenproben, Mutationsprobe)")
        return 0
    if "--html" in a:
        i = a.index("--html")
        return html_pruefen(a[i + 1])
    if "--pruefen" in a:
        return pruefen()
    if "--zurueck" in a:
        return zurueck()
    if "--anwenden" in a:
        return anwenden()
    return trockenlauf()


if __name__ == "__main__":
    sys.exit(main())
