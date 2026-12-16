#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""startseite_alt_1612.py — Startseite: Bilder bekommen alt-Texte (HYPD-Hebel 5, 16.12.2026)

ANLASS: dropship/HYPD-MESSUNG-1612.md Hebel 5 + dropship/STARTSEITE-SCHLANK-1612.md. Lab-Messung (HYPD lp_audit_instant,
mobil, 16.12. 21:54 UTC): failed_checks «no_image_alt»; curl der Startseite: 158 <img>, davon 138 ohne alt-Text. Die
Produktkarten aller Reihen (Trends, Bereichs-Reihen, Streetwear/Glamour über lx-edit-karte, «Mehr entdecken», Spotlight),
die Kategorie-Kacheln «Was passt zu dir?», die Entdecken-Karten, die Saison- und Budget-Kacheln sowie die Produktbilder
unter den Kundenbewertungen tragen alt="". Neu: alt = Produkttitel bzw. Kategorie-/Kachelname (aus den Übersetzungen,
also auf /fr französisch). Lazy-Loading, Breiten und Hero (fetchpriority) waren schon richtig und bleiben unverändert.

Jede Änderung = (Datei, alter Text, neuer Text, erwartete Anzahl). Marke LX-STARTSEITE-SCHLANK-1612 oben in jeder Datei.
  python3 automation/startseite_alt_1612.py              Trockenlauf: zeigt je Datei, was ersetzt würde
  SCHARF=1 python3 automation/startseite_alt_1612.py     schreibt ins LIVE-Theme (Sicherung theme_backup/<datei>.vor-schlank-1612, Rücklesen)
  python3 automation/startseite_alt_1612.py --pruefen    Marke + neue alt-Texte live vorhanden? (Exit 1 sonst)
  SCHARF=1 python3 automation/startseite_alt_1612.py --zurueck   spielt die Sicherungen zurück (nur wenn die Live-Datei noch unser Stand ist)
  python3 automation/startseite_alt_1612.py --selbsttest
"""
import hashlib
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
MARKE = "LX-STARTSEITE-SCHLANK-1612"
BACKUP = os.path.join(REPO, "theme_backup")
SUFFIX = ".vor-schlank-1612"
KOPF = "{%- comment -%}" + MARKE + ": Bilder mit alt-Text (Produkttitel/Kachelname), automation/startseite_alt_1612.py; Rückweg --zurueck{%- endcomment -%}\n"

SEK = "sections/luxe-edit-home.liquid"
ERS = {
    SEK: [
        # Kategorie-Kacheln «Was passt zu dir?»: Name aus der Übersetzung
        ("{% assign lx_world_sizes = '(max-width: 760px) 40px, 48px' %}",
         "{% assign lx_world_alt = lx_label_key | t | strip_html %}{% assign lx_world_sizes = '(max-width: 760px) 40px, 48px' %}", 1),
        ('sizes="{{ lx_world_sizes }}" width="1536" height="1024" loading="lazy" decoding="async" alt="">',
         'sizes="{{ lx_world_sizes }}" width="1536" height="1024" loading="lazy" decoding="async" alt="{{ lx_world_alt | escape }}">', 2),
        ("sizes: lx_world_sizes, alt: '' }}", "sizes: lx_world_sizes, alt: lx_world_alt }}", 1),
        # Trends entdecken (Hero-Pins + wechselnde Karten): Produkttitel
        ("sizes: '(max-width: 760px) 42vw, (max-width: 1100px) 28vw, 21vw', alt: '' }}",
         "sizes: '(max-width: 760px) 42vw, (max-width: 1100px) 28vw, 21vw', alt: lx_trend.title }}", 1),
        # Saison-Kacheln Winter / Weihnachten
        ('{{ lx_winter_scene | escape }}&amp;width=1000 1000w" sizes="(max-width: 760px) 82vw, (max-width: 1100px) 42vw, 28vw" width="1536" height="1024" loading="lazy" decoding="async" alt="">',
         '{{ lx_winter_scene | escape }}&amp;width=1000 1000w" sizes="(max-width: 760px) 82vw, (max-width: 1100px) 42vw, 28vw" width="1536" height="1024" loading="lazy" decoding="async" alt="{{ \'luxe_home.extra.winter\' | t | strip_html | escape }}">', 1),
        ('{{ lx_christmas_scene | escape }}&amp;width=1000 1000w" sizes="(max-width: 760px) 82vw, (max-width: 1100px) 42vw, 28vw" width="1536" height="1024" loading="lazy" decoding="async" alt="">',
         '{{ lx_christmas_scene | escape }}&amp;width=1000 1000w" sizes="(max-width: 760px) 82vw, (max-width: 1100px) 42vw, 28vw" width="1536" height="1024" loading="lazy" decoding="async" alt="{{ \'luxe_home.extra.christmas\' | t | strip_html | escape }}">', 1),
        # Schmuck/Wohnen-Karten (all_products-Weg)
        ("sizes: '(max-width: 760px) 68vw, 31vw', alt: '' }}", "sizes: '(max-width: 760px) 68vw, 31vw', alt: lx_edit_product.title }}", 1),
        # Entdecken-Karten
        ("{% assign lx_discover_note = 'luxe_home.discovery.' | append: lx_discover_parts[1] %}",
         "{% assign lx_discover_note = 'luxe_home.discovery.' | append: lx_discover_parts[1] %}{% assign lx_discover_alt = lx_discover_name | t | strip_html %}", 1),
        ('loading="lazy" decoding="async" alt="" style="object-fit:cover">',
         'loading="lazy" decoding="async" alt="{{ lx_discover_alt | escape }}" style="object-fit:cover">', 2),
        ("sizes: '(max-width: 760px) 44vw, (max-width: 1100px) 45vw, 22vw', alt: '' }}",
         "sizes: '(max-width: 760px) 44vw, (max-width: 1100px) 45vw, 22vw', alt: lx_discover_alt }}", 1),
        # «Mehr entdecken» + Spotlight «Ideen für dein Zuhause»
        ("sizes: '(max-width: 760px) 44vw, 22vw', alt: '' }}", "sizes: '(max-width: 760px) 44vw, 22vw', alt: lx_more_product.title }}", 1),
        ("sizes: '(min-width: 761px) 44vw, 45vw', loading: 'lazy', alt: '' }}",
         "sizes: '(min-width: 761px) 44vw, 45vw', loading: 'lazy', alt: lx_spotlight_product.title }}", 1),
        # Budget-Kacheln
        ('sizes="(max-width: 760px) 82vw, 30vw" width="1536" height="1024" loading="lazy" decoding="async" alt="">',
         'sizes="(max-width: 760px) 82vw, 30vw" width="1536" height="1024" loading="lazy" decoding="async" alt="{{ lx_budget_label | t | strip_html | escape }}">', 1),
    ],
    # Karte der Pool-Reihen (Technik, Saison, Bereiche, Streetwear, Glamour)
    "snippets/lx-edit-karte.liquid": [
        ("sizes: '(max-width: 760px) 68vw, 23vw', alt: '' }}", "sizes: '(max-width: 760px) 68vw, 23vw', alt: p.title }}", 1),
    ],
    # Produktbild unter den Kundenbewertungen der Startseite
    "sections/luxe-home-reviews.liquid": [
        ("sizes: '120px', alt: '' }}", "sizes: '120px', alt: review_product.title }}", 1),
    ],
}


def anwenden(inhalt, ersetzungen):
    """→ (neuer Inhalt, Liste Fehler). Bereits gesetzt (Marke da) → unverändert, keine Fehler."""
    if MARKE in inhalt:
        return inhalt, []
    fehler, neu = [], inhalt
    for alt, ers, n in ersetzungen:
        ist = neu.count(alt)
        if ist != n:
            fehler.append(f"Anker {ist}× statt {n}×: {alt[:70]}")
            continue
        neu = neu.replace(alt, ers)
    if fehler:
        return inhalt, fehler
    return KOPF + neu, []


def pruefen_text(inhalt, ersetzungen):
    """Live-Prüfung: Marke und jeder neue Text stehen da."""
    out = []
    if MARKE not in inhalt:
        out.append("Marke fehlt")
    for _, ers, _n in ersetzungen:
        if ers not in inhalt:
            out.append("fehlt: " + ers[-60:])
    return out


def _bk(name):
    return os.path.join(BACKUP, name.replace("/", "__") + SUFFIX)


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from lux_assistent import _gql, theme_id, datei_lesen, datei_schreiben
    g = _gql()
    tid = theme_id(g)
    scharf = os.environ.get("SCHARF") == "1"
    rc = 0
    for name, ers in ERS.items():
        live = datei_lesen(g, tid, name)
        if live is None:
            print(f"{name}: FEHLT im Live-Theme"); rc = 1; continue
        if "--pruefen" in argv:
            b = pruefen_text(live, ers)
            print(f"{name}: {'ok' if not b else '; '.join(b)}"); rc |= bool(b); continue
        if "--zurueck" in argv:
            if not os.path.exists(_bk(name)):
                print(f"{name}: keine Sicherung"); rc = 1; continue
            alt = open(_bk(name), encoding="utf-8").read()
            soll, _ = anwenden(alt, ers)
            if live != soll:
                print(f"{name}: Live-Datei hat sich seit unserem Stand geändert — nicht zurückgespielt (Hand-Abgleich)"); rc = 1; continue
            if scharf:
                datei_schreiben(g, tid, name, alt)
                print(f"{name}: zurückgespielt ({'ok' if datei_lesen(g, tid, name) == alt else 'RÜCKLESEN FEHLT'})")
            else:
                print(f"{name}: würde zurückspielen (SCHARF=1)")
            continue
        neu, f = anwenden(live, ers)
        if f:
            print(f"{name}: NICHT geschrieben — " + "; ".join(f)); rc = 1; continue
        if neu == live:
            print(f"{name}: schon gesetzt"); continue
        print(f"{name}: {len(ers)} Ersetzungen, {len(live)} → {len(neu)} Zeichen")
        if scharf:
            os.makedirs(BACKUP, exist_ok=True)
            if not os.path.exists(_bk(name)):
                with open(_bk(name), "w", encoding="utf-8") as fh:
                    fh.write(live)
            datei_schreiben(g, tid, name, neu)
            zur = datei_lesen(g, tid, name)
            ok = zur == neu
            print(f"  geschrieben, Rücklesen {'ok' if ok else 'ABWEICHEND'} md5 {hashlib.md5(neu.encode()).hexdigest()[:10]}")
            rc |= not ok
    return rc


def selbsttest():
    f = []
    ok = lambda b, t: b or f.append(t)
    ers = [("alt: '' }}", "alt: p.title }}", 1)]
    neu, e = anwenden("x {{ i | image_tag: alt: '' }} y", ers)
    ok(not e and MARKE in neu and "alt: p.title" in neu, "einfacher Fall")
    ok(anwenden(neu, ers) == (neu, []), "zweiter Lauf ändert nichts (Marke da)")
    _, e = anwenden("alt: '' }} alt: '' }}", ers)
    ok(e and "2×" in e[0], "Anker doppelt → nicht schreiben")
    _, e = anwenden("nichts", ers)
    ok(e, "Anker fehlt → nicht schreiben")
    ok(pruefen_text(neu, ers) == [], "Prüfung findet neuen Text")
    ok(pruefen_text("alt", ers), "Prüfung meldet Fehlen")
    for name, l in ERS.items():
        for alt, ers2, n in l:
            ok(alt != ers2 and n >= 1, f"{name}: Ersetzung verändert etwas")
            ok("alt=\"\"" not in ers2 and "alt: ''" not in ers2, f"{name}: neuer Text ohne leeres alt")
    print("SELBSTTEST " + ("OK" if not f else "FEHLER: " + "; ".join(f)))
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
