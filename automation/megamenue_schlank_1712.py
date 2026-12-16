#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""megamenue_schlank_1712.py — Desktop-Mega-Menü: 3. Ebene erst mit der Hydrierung + Plus-Symbole ohne Inline-SVG (17.12.2026)

ANLASS: dropship/MENUE-SCHLANK-1712.md «Nächste Stufe». Jede Seite trug das Desktop-Mega-Menü (`<header-menu>`) mit 162 KB /
812 Links und 91 inline `icon-plus`-SVGs (je 425 B) in den Akkordeons der Handy-Schublade. Horizon rendert die Kopfleiste nach dem
Laden ein zweites Mal über die Section-Rendering-API (`hydrate()`, Schlüssel `data-hydration-key="header-menu"`) und morpht sie in
die Seite; in diesem zweiten Render ist `section.index` leer (Horizons Muster `eager_loading`).

ÄNDERUNGEN (Marke LX-MEGAMENUE-SCHLANK-1712, drei Dateien):
  1. snippets/mega-menu-list.liquid — Spalten mit Unterliste: im Erst-Render (section.index gesetzt, kein Theme-Editor) nur
     Spaltenkopf-Link + «Alle ansehen»/«Tout voir» auf die Kollektion der 2. Ebene; im Hydrierungs-Render die volle Liste wie bisher.
     Ohne JS und vor der Hydrierung bleibt jeder Eintrag über die Kollektion der Spalte erreichbar.
  2. blocks/_header-menu.liquid — ein kleines Skript nach </header-menu> (nur Erst-Render): ist beim Ende der Hydrierung ein
     Mega-Menü offen (Hover in den ersten Millisekunden), werden --submenu-height und --full-open-header-height neu gesetzt, damit
     die nachgeladene 3. Ebene nicht abgeschnitten bleibt (Horizons eigener Beobachter läuft nur 500 ms und setzt nur die eine Grösse).
  3. snippets/header-drawer.liquid — `icon-plus.svg` inline (425 B) → zwei <i>-Striche (vertical/horizontal) in .lx-plus, mit CSS
     im Stylesheet des Snippets. Die base.css-Regeln `summary .icon-plus :is(.horizontal, .vertical)` drehen die Striche beim Öffnen
     genau wie die SVG-Pfade (Plus → Minus).

  python3 automation/megamenue_schlank_1712.py              Trockenlauf (zeigt Grössen)
  SCHARF=1 python3 automation/megamenue_schlank_1712.py     schreibt ins LIVE-Theme (Sicherungen theme_backup/<datei>.vor-megamenue-schlank-1712, Rücklesen)
  python3 automation/megamenue_schlank_1712.py --pruefen    Marken + Schalter live? (Exit 1 sonst)
  SCHARF=1 python3 automation/megamenue_schlank_1712.py --zurueck   Sicherungen zurück (je Datei nur, wenn sie noch unser Stand ist)
  python3 automation/megamenue_schlank_1712.py --selbsttest
"""
import hashlib
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
MARKE = "LX-MEGAMENUE-SCHLANK-1712"
BACKUP = os.path.join(REPO, "theme_backup")
SUFFIX = ".vor-megamenue-schlank-1712"
WARUM = "automation/megamenue_schlank_1712.py; Rückweg --zurueck"

# ---------- 1. Mega-Menü-Liste ----------
D_LIST = "snippets/mega-menu-list.liquid"
L_ENDDOC = "{%- enddoc -%}\n"
L_KOPF = ("{%- comment -%}" + MARKE + ": 3. Ebene des Mega-Menüs erst im Hydrierungs-Render (section.index leer), im Erst-Render "
          "Spaltenkopf + «Alle ansehen» — " + WARUM + "{%- endcomment -%}\n"
          "{%- liquid\n"
          "  assign lx_mm_schlank = false\n"
          "  if section.index != blank and request.design_mode == false\n"
          "    assign lx_mm_schlank = true\n"
          "  endif\n"
          "-%}\n")
L_FOR = ("              {%- for child in link.links -%}\n"
         "                <li><a class=\"lxm__link\" href=\"{{ child.url }}\"><span class=\"wrap-text\">{{ child.title }}</span></a></li>\n"
         "              {%- endfor -%}\n")
L_NEU = ("              {%- if lx_mm_schlank -%}"
         "<li><a class=\"lxm__link\" href=\"{{ link.url }}\" data-lx-mm><span class=\"wrap-text\">"
         "{%- if request.locale.iso_code == 'fr' -%}Tout voir{%- else -%}Alle ansehen{%- endif -%}&nbsp;→</span></a></li>"
         "{%- else -%}\n" + L_FOR.rstrip("\n") + "{%- endif -%}\n")

# ---------- 2. Header-Menü-Block: Höhe nach der Hydrierung nachziehen ----------
D_BLOCK = "blocks/_header-menu.liquid"
B_ANKER = "    </header-menu>\n"
B_SKRIPT = (
    "    {%- comment -%}" + MARKE + ": Höhe eines offenen Mega-Menüs nach der Hydrierung nachziehen (auch Hover während des Morphs, 5 s lang) — " + WARUM + "{%- endcomment -%}\n"
    "    {%- unless section.index == blank or request.design_mode -%}<script>(function(){var s=document.currentScript,"
    "sec=s&&s.closest('.shopify-section');if(!sec||!window.MutationObserver)return;"
    "function fix(){var a=sec.querySelector('header-menu .menu-list__link[aria-expanded=\\\"true\\\"]');if(!a||a.parentElement.slot==='overflow')return;"
    "var sm=a.parentElement.querySelector('.menu-list__submenu'),hc=a.closest('header-component');if(!sm||!hc||!sm.offsetHeight)return;"
    "var h=sm.offsetHeight,top=hc.hasAttribute('data-submenu-overlap-bottom-row')?((hc.querySelector('.header__row--top')||{}).offsetHeight||0):hc.offsetHeight;"
    "if(Math.abs(parseFloat(hc.style.getPropertyValue('--submenu-height'))-h)<3&&Math.abs(parseFloat(hc.style.getPropertyValue('--full-open-header-height'))-h-top)<3)return;"
    "hc.style.setProperty('--submenu-height',h+'px');hc.style.setProperty('--full-open-header-height',(h+top)+'px')}"
    "function spaet(){requestAnimationFrame(function(){requestAnimationFrame(fix)});setTimeout(fix,250);setTimeout(fix,700)}"
    "var mo=new MutationObserver(function(){if(sec.dataset.hydrated!=='true')return;mo.disconnect();spaet();"
    "var hm=sec.querySelector('header-menu');if(hm){hm.addEventListener('pointerover',spaet);setTimeout(function(){hm.removeEventListener('pointerover',spaet)},5000)}});"
    "mo.observe(sec,{attributes:true,attributeFilter:['data-hydrated']})})();</script>{%- endunless -%}\n")

# ---------- 3. Handy-Schublade: Plus-Symbol ohne Inline-SVG ----------
D_DRAWER = "snippets/header-drawer.liquid"
P_ALT = "{{- 'icon-plus.svg' | inline_asset_content -}}"
P_NEU = "<span class=\"lx-plus\" aria-hidden=\"true\"><i class=\"vertical\"></i><i class=\"horizontal\"></i></span>"
P_CSS_ANKER = "{% stylesheet %}\n"
# Geometrie wie icon-plus.svg: viewBox 14, Striche 2.75→11.25 mit runden Enden (Strich 1.5) = 2.0→12.0, Mitte 7.
P_CSS = ("  /* " + MARKE + ": Plus/Minus der Akkordeons als zwei Striche statt Inline-SVG (je −390 B) */\n"
         "  .lx-plus { position: relative; display: block; width: var(--icon-size-xs); height: var(--icon-size-xs); }\n"
         "  .lx-plus > i { position: absolute; display: block; background: currentcolor; border-radius: 999px; }\n"
         "  .lx-plus > .vertical { left: 14.2857%; right: 14.2857%; top: calc(50% - var(--icon-size-xs) * 0.75 / 14); height: calc(var(--icon-size-xs) * 1.5 / 14); }\n"
         "  .lx-plus > .horizontal { top: 14.2857%; bottom: 14.2857%; left: calc(50% - var(--icon-size-xs) * 0.75 / 14); width: calc(var(--icon-size-xs) * 1.5 / 14); }\n")


def _kommentar(text):
    return "{%- comment -%}" + text + "{%- endcomment -%}\n"


def anwenden_list(t):
    if MARKE in t:
        return t, []
    f = []
    if t.count(L_ENDDOC) != 1:
        f.append(f"enddoc {t.count(L_ENDDOC)}×")
    if t.count(L_FOR) != 1:
        f.append(f"Spalten-Schleife {t.count(L_FOR)}× statt 1×")
    if "section" not in t.split(L_ENDDOC)[0]:
        f.append("Parameter section fehlt im doc")
    if f:
        return t, f
    t = t.replace(L_FOR, L_NEU).replace(L_ENDDOC, L_ENDDOC + L_KOPF)
    return t, []


def anwenden_block(t):
    if MARKE in t:
        return t, []
    if t.count(B_ANKER) != 1:
        return t, [f"</header-menu> {t.count(B_ANKER)}× statt 1×"]
    if 'data-hydration-key="header-menu"' not in t:
        return t, ["data-hydration-key header-menu fehlt"]
    return t.replace(B_ANKER, B_ANKER + B_SKRIPT), []


def anwenden_drawer(t):
    if MARKE in t:
        return t, []
    f = []
    n = t.count(P_ALT)
    if n < 1:
        f.append("icon-plus fehlt")
    if t.count(P_CSS_ANKER) != 1:
        f.append(f"stylesheet {t.count(P_CSS_ANKER)}×")
    if f:
        return t, f
    t = t.replace(P_ALT, P_NEU).replace(P_CSS_ANKER, P_CSS_ANKER + P_CSS)
    return t, []


DATEIEN = [(D_LIST, anwenden_list), (D_BLOCK, anwenden_block), (D_DRAWER, anwenden_drawer)]
PRUEF = {
    D_LIST: [MARKE, "assign lx_mm_schlank = true", "{%- if lx_mm_schlank -%}", "data-lx-mm", "{%- endfor -%}{%- endif -%}"],
    D_BLOCK: [MARKE, "attributeFilter:['data-hydrated']"],
    D_DRAWER: [MARKE, 'class="lx-plus"', ".lx-plus > .horizontal"],
}


def pruefen_text(datei, t):
    out = [("fehlt: " + x[:40]) for x in PRUEF[datei] if x not in t]
    if datei == D_DRAWER and P_ALT in t:
        out.append("noch Inline-icon-plus")
    return out


def _bk(datei):
    return os.path.join(BACKUP, datei.replace("/", "__") + SUFFIX)


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from lux_assistent import _gql, theme_id, datei_lesen, datei_schreiben
    g = _gql()
    tid = theme_id(g)
    scharf = os.environ.get("SCHARF") == "1"
    live = {}
    for d, _ in DATEIEN:
        live[d] = datei_lesen(g, tid, d)
        if live[d] is None:
            print(f"{d}: FEHLT im Live-Theme {tid}")
            return 1
    if "--pruefen" in argv:
        rc = 0
        for d, _ in DATEIEN:
            b = pruefen_text(d, live[d])
            print(f"{d}: {'ok' if not b else '; '.join(b)}")
            rc |= bool(b)
        return 1 if rc else 0
    if "--zurueck" in argv:
        rc = 0
        for d, fn in DATEIEN:
            if not os.path.exists(_bk(d)):
                print(f"{d}: keine Sicherung"); rc = 1; continue
            alt = open(_bk(d), encoding="utf-8").read()
            soll, _ = fn(alt)
            if live[d] == alt:
                print(f"{d}: schon zurück"); continue
            if live[d] != soll:
                print(f"{d}: Live-Datei hat sich seit unserem Stand geändert — nicht zurückgespielt (Hand-Abgleich mit {_bk(d)})")
                rc = 1; continue
            if not scharf:
                print(f"{d}: würde zurückspielen (SCHARF=1)"); continue
            datei_schreiben(g, tid, d, alt)
            ok = datei_lesen(g, tid, d) == alt
            print(f"{d}: zurückgespielt, Rücklesen {'ok' if ok else 'ABWEICHEND'}")
            rc |= not ok
        return 1 if rc else 0
    neu = {}
    for d, fn in DATEIEN:
        n, f = fn(live[d])
        if f:
            print(f"{d}: NICHT geschrieben — " + "; ".join(f)); return 1
        neu[d] = n
        print(f"{d} (Theme {tid}): {len(live[d])} → {len(n)} Zeichen{' (schon gesetzt)' if n == live[d] else ''}")
    if not scharf:
        print("Trockenlauf (SCHARF=1 schreibt)"); return 0
    os.makedirs(BACKUP, exist_ok=True)
    rc = 0
    for d, _ in DATEIEN:
        if neu[d] == live[d]:
            continue
        if not os.path.exists(_bk(d)):
            with open(_bk(d), "w", encoding="utf-8") as fh:
                fh.write(live[d])
        datei_schreiben(g, tid, d, neu[d])
        ok = datei_lesen(g, tid, d) == neu[d]
        print(f"{d}: geschrieben, Rücklesen {'ok' if ok else 'ABWEICHEND'} md5 {hashlib.md5(neu[d].encode()).hexdigest()[:10]}")
        rc |= not ok
    return 1 if rc else 0


def selbsttest():
    f = []
    ok = lambda b, t: b or f.append(t)
    lp = "{%- doc -%}\n  @param {object} [section] - x\n" + L_ENDDOC + "<div>\n" + "<ul>\n" + L_FOR + "</ul>\n</div>\n"
    n, e = anwenden_list(lp)
    ok(not e, "Liste anwendbar: " + "; ".join(e))
    ok(pruefen_text(D_LIST, n) == [], "Liste geprüft: " + "; ".join(pruefen_text(D_LIST, n)))
    ok(anwenden_list(n) == (n, []), "Liste zweiter Lauf")
    ok(n.count("{%- if ") == n.count("{%- endif -%}") and n.count("{%- for ") == n.count("{%- endfor -%}"), "Liste if/for ausgeglichen")
    ok(n.index(L_KOPF) > n.index(L_ENDDOC), "Kopf nach doc")
    ok(anwenden_list(lp.replace(L_FOR, ""))[1], "Liste ohne Anker → nicht schreiben")
    bp = '<header-menu data-hydration-key="header-menu">\n' + B_ANKER + "x\n"
    n, e = anwenden_block(bp)
    ok(not e and pruefen_text(D_BLOCK, n) == [], "Block")
    ok(n.count("<script>") == 1 and n.count("</script>") == 1, "Block ein Skript")
    ok(n.count("{%- unless") == n.count("{%- endunless -%}") == 1, "Block unless")
    ok(anwenden_block(bp + B_ANKER)[1], "Block doppelter Anker → nicht schreiben")
    dp = "a<span class=\"svg-wrapper icon-plus\">" + P_ALT + "</span>b" + P_ALT + "\n" + P_CSS_ANKER + "  .x{}\n{% endstylesheet %}"
    n, e = anwenden_drawer(dp)
    ok(not e and pruefen_text(D_DRAWER, n) == [], "Schublade: " + "; ".join(e + pruefen_text(D_DRAWER, n)))
    ok(n.count('class="lx-plus"') == 2 and "<style" not in n.split(P_CSS_ANKER)[0], "Schublade 2 Ersetzungen, kein <style> im HTML")
    ok("<script" not in P_NEU and "<style" not in P_NEU, "Plus-Markup ohne script/style (Schublade komprimiert sonst nicht)")
    ok(len(P_NEU) < 140, "Plus-Markup kurz")
    print("SELBSTTEST " + ("OK" if not f else "FEHLER: " + "; ".join(f)))
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
