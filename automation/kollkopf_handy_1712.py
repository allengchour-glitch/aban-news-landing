#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kollkopf_handy_1712.py — Kollektionsseiten am Handy: zuerst Produkte und Preise, dann der Rest (17.12.2026, Verkaufsklasse K1).

BEFUND (dropship/VERKAUFSKLASSE-1712.md): Kollektions-Landungen 14 T (03.–17.12., Menschen) 326 S → 10 Körbe → 4 Kassen → 0 Käufe, am Handy 259 → 8 → 4 → 0
(Produkt-Landeseiten 419 → 20 → 15 → 10). Die Section `lx-collection-welten` vor `main-collection` zeigte am Handy zuerst eine Kopfkarte mit 3 Vorschaubildern
(dieselben Produkte wie die erste Kartenreihe), dann grosse Unterkategorie-Bildkacheln im 2er-Raster, dann die Filter. Gemessen mit
automation/kollektion_erster_bildschirm.mjs (390×844, Cookie-Banner offen): 0/10 der meistbesuchten Kollektionen mit Preis im ersten Bildschirm.

WAS ES ÄNDERT (nur `sections/lx-collection-welten.liquid`, Marker LX-KOLLKOPF-HANDY-1712; alles Sichtbare nur unter @media (max-width: 749px)):
  · Section trägt `data-lx-kollkopf="1712"` (Marker im ausgelieferten HTML → die Messung erkennt, welche Fassung der Cache ausliefert).
  · Bilder im Kopf (3 Vorschaubilder, Titelbild, Editorial) und die Beauty-Produktreihe ausgeblendet — doppelt zu den Karten darunter.
  · Kopf ohne Kasten: Titel 1.45rem, Einleitung auf 1 Zeile gekürzt + Knopf «mehr» (2 Zeilen reichten gemessen nur für 6/10, s. Bericht) (ganzer Text bleibt im HTML).
  · «Alle Produkte ansehen ↓» / «Kategorie wählen» ausgeblendet (die Produkte stehen jetzt direkt darunter); «Auf Lager» wird erster Chip der Wischleiste.
  · Unterkategorie-Kacheln als waagrechte Wischleiste aus Text-Chips (44 px) statt 2er-Bildraster; alle Kategorien drin, Knopf «Alle n Kategorien» weg.
  Desktop: einziger Unterschied ist ein ausgeblendetes Element (`.lx-welten__chip-lager{display:none}`) und das data-Attribut. main-collection, Filter, Karten,
  Selbstgestalten-Vorlagen (`?view=luxe-gestalten` hat eine eigene Vorlage) unberührt.

  python3 automation/kollkopf_handy_1712.py                 # Trockenlauf
  SCHARF=1 python3 automation/kollkopf_handy_1712.py        # sichern, schreiben (md5-Fenster), zurücklesen
  python3 automation/kollkopf_handy_1712.py --zurueck       # Trockenlauf Rückweg
  SCHARF=1 python3 automation/kollkopf_handy_1712.py --zurueck
  python3 automation/kollkopf_handy_1712.py --pruefen       # eine Zeile «KOLLKOPF-HANDY: …» (nur lesen; Wache in tools/taegliche_pruefungen.py)
  python3 automation/kollkopf_handy_1712.py --selbsttest    # ohne Netz (Anker, Idempotenz, Rückweg Byte für Byte, Fail-closed, Desktop-Regeln)

Rückweg ohne Skript: dropship/verkaufsklasse-1712/sections__lx-collection-welten.liquid.vor-kollkopf-1712 per themeFilesUpsert zurückschreiben.
"""
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-KOLLKOPF-HANDY-1712"
SEK = "sections/lx-collection-welten.liquid"
ORDNER = os.path.join(REPO, "dropship", "verkaufsklasse-1712")
SICH = os.path.join(ORDNER, "sections__lx-collection-welten.liquid.vor-kollkopf-1712")
FIXTURE = os.path.join(ORDNER, "fixture_lx-collection-welten_vorher.liquid")

CSS = """  /* """ + MARKER + """: am Handy zuerst Produkte und Preise (Verkaufsklasse K1, 17.12.2026, automation/kollkopf_handy_1712.py). Desktop unverändert. */
  .lx-welten__chip-lager { display: none; }
  @media (max-width: 749px) {
    .lx-welten[data-lx-kollkopf] { padding-block-end: .25rem; }
    .lx-welten[data-lx-kollkopf] > .lx-kp { padding-block: 2px; }
    .lx-welten[data-lx-kollkopf] .lx-welten__intro-media,
    .lx-welten[data-lx-kollkopf] .lx-welten__beauty-products,
    .lx-welten[data-lx-kollkopf] .lx-welten__mehr { display: none; }
    .lx-welten[data-lx-kollkopf]:not(.lx-welten--compact) .lx-welten__intro,
    .lx-welten[data-lx-kollkopf]:not(.lx-welten--compact) .lx-welten__intro.lx-welten__intro--image {
      display: block; min-height: 0; margin-block: .15rem .5rem; padding: 0; overflow: visible; border: 0; border-radius: 0; background: none;
    }
    .lx-welten[data-lx-kollkopf] .lx-welten__intro .lx-welten__intro-copy { min-height: 0; padding: 0; background: none; }
    .lx-welten[data-lx-kollkopf] .lx-welten__title { max-width: none; font-size: 1.45rem; line-height: 1.15; }
    .lx-welten[data-lx-kollkopf] .lx-welten__lead {
      position: relative; display: -webkit-box; margin-top: .2rem; overflow: hidden; font-size: .9375rem; line-height: 1.4;
      -webkit-box-orient: vertical; -webkit-line-clamp: 1; line-clamp: 1;
    }
    .lx-welten[data-lx-kollkopf] .lx-welten__lead.lx-offen { display: block; overflow: visible; -webkit-line-clamp: unset; line-clamp: none; }
    .lx-welten__lead-mehr {
      position: absolute; right: 0; bottom: 0; padding: 0 0 0 2.25rem; border: 0; font: inherit; font-weight: 650; line-height: inherit;
      color: var(--color-foreground-heading); text-decoration: underline; cursor: pointer;
      background: linear-gradient(90deg, rgb(var(--color-background-rgb, 250 247 241) / 0%), var(--color-background) 2rem);
    }
    .lx-welten[data-lx-kollkopf] .lx-welten__actions { margin-block-start: .5rem; gap: .5rem; }
    .lx-welten[data-lx-kollkopf] .lx-welten__actions > .lx-welten__all-products:not(.lxof-start):not(.lx-welten__stock) { display: none; }
    .lx-welten[data-lx-kollkopf] .lx-welten__actions:not(:has(.lxof-start)):not(:has(.lx-welten__stock)),
    .lx-welten[data-lx-kollkopf] .lx-welten__inner:has(.lx-welten__chip-lager) .lx-welten__actions:not(:has(.lxof-start)) { display: none; }
    .lx-welten[data-lx-kollkopf] .lx-welten__inner:has(.lx-welten__chip-lager) .lx-welten__actions .lx-welten__stock { display: none; }
    .lx-welten[data-lx-kollkopf] .lx-welten__actions .lx-welten__all-products { padding: .45rem .85rem; font-size: .9375rem; }
    .lx-welten[data-lx-kollkopf] .lx-welten__quick-navigation { margin-block: 0 .5rem; }
    .lx-welten[data-lx-kollkopf] .lx-welten__quick-navigation p { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; white-space: nowrap; }
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation {
      display: flex; gap: .5rem; margin: 0 -1rem .35rem; padding: 0 1rem .15rem; overflow-x: auto; overscroll-behavior-x: contain;
      scrollbar-width: none; -webkit-overflow-scrolling: touch;
    }
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation::-webkit-scrollbar,
    .lx-welten[data-lx-kollkopf] .lx-welten__quick-navigation p::-webkit-scrollbar { display: none; }
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__grid { display: flex; flex: none; flex-wrap: nowrap; gap: .5rem; }
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__grid > .lx-welten__item { display: block; flex: none; }
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__card,
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__chip-lager {
      display: inline-flex; flex: none; box-sizing: border-box; width: auto; min-width: 0; min-height: 44px; aspect-ratio: auto; align-items: center;
      padding: .4rem .95rem; overflow: visible; border: 1px solid rgb(var(--color-foreground-rgb) / 24%); border-radius: 999px;
      background: var(--color-background); color: var(--color-foreground-heading); font-weight: 600; text-decoration: none; white-space: nowrap;
    }
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__chip-lager { border-color: #ece2d6; background: #faf7f1; color: #29241e; }
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__card::after,
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__card-image,
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__card-arrow { display: none; content: none; }
    .lx-welten[data-lx-kollkopf] .lx-welten__navigation .lx-welten__card-title {
      position: static; max-width: none; padding: 0; color: inherit; font-size: .9375rem; font-weight: 600; line-height: 1.2;
      white-space: nowrap; -webkit-hyphens: none; hyphens: none; overflow-wrap: normal;
    }
  }
"""

LEAD_ALT = '        <p class="lx-welten__lead">{{ lx_intro | escape }}</p>\n'
LEAD_NEU = ('        <p class="lx-welten__lead">{{ lx_intro | escape }}</p>\n'
            '        {%- comment -%} ' + MARKER + ': am Handy 1 Zeile + «mehr» (CSS am Ende der Section) {%- endcomment -%}\n'
            "        <script>(function(){var l=document.currentScript.previousElementSibling;function f(){if(!l||!window.matchMedia('(max-width: 749px)').matches||l.classList.contains('lx-offen')||l.querySelector('.lx-welten__lead-mehr'))return;"
            "if(l.scrollHeight-l.clientHeight<4)return;var b=document.createElement('button');b.type='button';b.className='lx-welten__lead-mehr';b.setAttribute('aria-expanded','false');"
            "b.textContent='{%- case request.locale.iso_code -%}{%- when 'fr' -%}plus{%- when 'en' -%}more{%- else -%}mehr{%- endcase -%}';"
            "b.addEventListener('click',function(){l.classList.add('lx-offen');b.remove();});l.appendChild(b);}"
            "if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',f);}else{f();}})();</script>\n")

H2_ALT = "        <h2 class=\"visually-hidden\">{{ 'lx_welten.choose_category' | t | escape }}</h2>\n"
H2_NEU = (H2_ALT +
          '        {%- comment -%} ' + MARKER + ': «Auf Lager» als erster Chip der Wischleiste (nur am Handy sichtbar) {%- endcomment -%}\n'
          "        {%- if lx_stock_filter != blank -%}{%- unless lx_quick_navigation contains 'filter.v.availability=1' %}\n"
          '        <a class="lx-welten__chip-lager" href="{{ lx_stock_filter.url_to_add | escape }}">{{ lx_stock_filter.label | escape }}</a>\n'
          '        {%- endunless -%}{%- endif %}\n')

SEC_ALT = '<section class="lx-welten color-{{ section.settings.color_scheme }}{% if lx_is_compact %} lx-welten--compact{% endif %}" aria-labelledby='
SEC_NEU = '<section class="lx-welten color-{{ section.settings.color_scheme }}{% if lx_is_compact %} lx-welten--compact{% endif %}" data-lx-kollkopf="1712" aria-labelledby='

ENDE_ALT = "  </style>\n</section>\n"
ENDE_NEU = CSS + "  </style>\n</section>\n"

# (Anker, Ersatz) — jeder Anker steht im Original genau einmal
EINGRIFFE = [(SEC_ALT, SEC_NEU), (LEAD_ALT, LEAD_NEU), (H2_ALT, H2_NEU), (ENDE_ALT, ENDE_NEU)]


def patchen(inhalt):
    """(Text, Meldung). Idempotent; ValueError, wenn die Anker nicht genau einmal stehen oder halb gepatcht ist."""
    if MARKER in inhalt or 'data-lx-kollkopf' in inhalt:
        for i, (a, b) in enumerate(EINGRIFFE, 1):
            if b not in inhalt:
                raise ValueError(f"Marker vorhanden, aber Einfügung {i} fehlt (halb gepatcht oder von Hand geändert)")
        return inhalt, ""
    for i, (a, b) in enumerate(EINGRIFFE, 1):
        if inhalt.count(a) != 1:
            raise ValueError(f"Anker {i} steht {inhalt.count(a)}× (erwartet 1)")
    for a, b in EINGRIFFE:
        inhalt = inhalt.replace(a, b, 1)
    return inhalt, "eingefügt"


def entpatchen(inhalt):
    if MARKER not in inhalt and 'data-lx-kollkopf' not in inhalt:
        return inhalt, ""
    for i, (a, b) in enumerate(EINGRIFFE, 1):
        if inhalt.count(b) != 1:
            raise ValueError(f"Rückbau: Einfügung {i} steht {inhalt.count(b)}× (erwartet 1) — von Hand geändert?")
    for a, b in reversed(EINGRIFFE):
        inhalt = inhalt.replace(b, a, 1)
    return inhalt, "entfernt"


def css_ausserhalb_handy(css):
    """Alle CSS-Regeln, die NICHT in @media (max-width: 749px) stehen (Desktop-Wirkung)."""
    i = css.index("@media (max-width: 749px)")
    return css[:i]


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
            f.append(f"{name}: kein Fehler (ValueError erwartet)")
        except ValueError:
            pass
    orig = open(FIXTURE, encoding="utf-8").read()
    gleich("Fixture ungepatcht", MARKER in orig, False)
    for i, (a, b) in enumerate(EINGRIFFE, 1):
        gleich(f"Anker {i} genau einmal", orig.count(a), 1)
    neu, m = patchen(orig)
    gleich("Einfügen meldet", m, "eingefügt")
    gleich("data-Attribut genau einmal", neu.count('data-lx-kollkopf="1712"'), 1)
    gleich("Marker in CSS, Lead, Chip", neu.count(MARKER), 3)
    neu2, m2 = patchen(neu)
    gleich("zweiter Lauf: nichts zu tun", (m2, neu2 == neu), ("", True))
    zur, mz = entpatchen(neu)
    gleich("Rückweg meldet", mz, "entfernt")
    gleich("Rückweg = Original (Byte für Byte)", zur == orig, True)
    gleich("Rückweg zweimal: nichts zu tun", entpatchen(zur), (orig, ""))
    wirft("Anker fehlt", lambda: patchen(orig.replace(H2_ALT, "x\n")))
    wirft("Anker doppelt", lambda: patchen(orig + LEAD_ALT))
    wirft("halb gepatcht", lambda: patchen(orig.replace(SEC_ALT, SEC_NEU)))
    wirft("Einfügung von Hand geändert → Rückbau verweigert", lambda: entpatchen(neu.replace("lx-welten__chip-lager\" href", "lx-welten__chip-lager x\" href")))
    # Desktop-Schutz: ausserhalb der Handy-Media-Query nur das Verstecken des neuen Chips
    aussen = css_ausserhalb_handy(CSS)
    regeln = [r.strip() for r in re.findall(r"([^{}]+)\{", re.sub(r"/\*.*?\*/", "", aussen, flags=re.S)) if r.strip()]
    gleich("Desktop: nur eine Regel ausserhalb der Media-Query", regeln, [".lx-welten__chip-lager"])
    gleich("Desktop: diese Regel versteckt nur", re.search(r"\.lx-welten__chip-lager \{ display: none; \}", aussen) is not None, True)
    gleich("genau eine Handy-Media-Query, max-width 749px", CSS.count("@media"), 1)
    gleich("CSS-Klammern ausgeglichen", CSS.count("{"), CSS.count("}"))
    gleich("jede Handy-Regel ist an data-lx-kollkopf gebunden oder eigene neue Klasse",
           all(("[data-lx-kollkopf]" in s) or (".lx-welten__lead-mehr" in s) for s in
               [re.sub(r"/\*.*?\*/", "", s, flags=re.S).strip() for s in re.findall(r"([^{}]+)\{", CSS[CSS.index("@media"):])[1:]]), True)
    gleich("main-collection/Karten-Klassen nicht angefasst", any(k in CSS for k in ("#ResultsList", "product-card", ".product-grid", "facets")), False)
    gleich("Script nur am Handy (matchMedia max-width 749px)", "matchMedia('(max-width: 749px)')" in LEAD_NEU, True)
    gleich("Lead-Text bleibt vollständig im HTML (nur CSS-Kürzung)", LEAD_NEU.startswith(LEAD_ALT), True)
    gleich("Liquid case/endcase im Script ausgeglichen", LEAD_NEU.count("case request.locale"), LEAD_NEU.count("endcase"))
    gleich("Chip: if/endif + unless/endunless", (H2_NEU.count("{%- if "), H2_NEU.count("endif"), H2_NEU.count("{%- unless "), H2_NEU.count("endunless")), (1, 1, 1, 1))
    gleich("kein ß im Code", "ß" in CSS + LEAD_NEU + H2_NEU, False)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def zeile():
    from main_theme import gid
    from kollektion_intro_0312 import lesen
    s, md5 = lesen(gid(), SEK)
    if not s:
        return "KOLLKOPF-HANDY: unklar (Section nicht lesbar)"
    try:
        patchen(s)
    except ValueError as e:
        return f"KOLLKOPF-HANDY: ⚠️ halb eingebaut ({e})"
    voll = all(b in s for _, b in EINGRIFFE)
    return f"KOLLKOPF-HANDY: {'aktiv ✓' if voll else '⚠️ FEHLT (Section überschrieben? SCHARF=1 python3 automation/kollkopf_handy_1712.py)'} · md5 {md5[:8]}"


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            z = zeile()
            print(z)
            return 0 if "✓" in z else 1
        except Exception as e:  # noqa: BLE001
            print(f"KOLLKOPF-HANDY: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    from main_theme import gid
    from kollektion_intro_0312 import lesen, schreiben, warten_bis
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    raw, md5_0 = lesen(th, SEK)
    if raw is None:
        print("ABBRUCH: Section live nicht lesbar"); return 3
    try:
        neu, meld = (entpatchen if zur else patchen)(raw)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed): {e}"); return 3
    print(f"{SEK} (Theme {th.split('/')[-1]}): md5 {md5_0} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
    if not meld:
        return 0
    if zur and os.path.exists(SICH):
        gl = open(SICH, encoding="utf-8").read() == neu
        print(f"Rückbau = Sicherung vom 17.12.: {'ja (Byte für Byte)' if gl else 'nein (Datei wurde seither anderswo geändert; Rückbau entfernt nur die eigenen Einfügungen)'}")
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt"); return 0
    if not zur and not os.path.exists(SICH):
        os.makedirs(ORDNER, exist_ok=True)
        open(SICH, "w", encoding="utf-8").write(raw)
        print("Sicherung:", os.path.relpath(SICH, REPO), "md5", md5_0)
    _, md5_1 = lesen(th, SEK)
    if md5_1 != md5_0:                      # md5-Fenster
        print(f"ABBRUCH: Section hat sich geändert ({md5_0} → {md5_1}) — erneut starten"); return 4
    schreiben(th, SEK, neu)
    ok, md5_3 = warten_bis(th, SEK, lambda c: c == neu)
    print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"md5 {md5_0} → {md5_3}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
