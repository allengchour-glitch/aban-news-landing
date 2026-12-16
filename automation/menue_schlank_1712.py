#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""menue_schlank_1712.py — Handy-Menü-Schublade: 3. Ebene erst mit der Hydrierung (17.12.2026)

ANLASS: dropship/STARTSEITE-SCHLANK-1612.md Vorschlag 1. Jede Seite trug die Handy-Schublade (`header-drawer`) mit
394 KB / 708 Links; davon 91 Unterlisten der 3. Ebene = 208 KB / 547 Links. Horizon rendert die Kopfleiste nach dem
Laden ohnehin ein zweites Mal über die Section-Rendering-API (`hydrate()` in sections/header.liquid, Schlüssel
`data-hydration-key="header-drawer-mobile"`) und morpht sie in die Seite. In diesem zweiten Render ist
`section.index` leer → `eager_loading = true` (Horizons eigenes Muster im Snippet).

ÄNDERUNG (nur snippets/header-drawer.liquid, Akkordeon-Zweig der 3-Ebenen-Menüs):
  Erst-Render (eager_loading false): statt der Unterliste EIN Link «Alles in «X» ansehen» auf die Kollektion der
  2. Ebene (alle 91 haben eine echte /collections/-URL). Ohne JS bleibt so jede Ebene über die Kollektion erreichbar.
  Hydrierung (eager_loading true) und Theme-Editor: die volle Liste wie bisher → nach dem Morph ist das Menü
  identisch mit vorher. Voll gerendert bleibt eine Unterliste auch, wenn ein Eintrag darin aktiv ist
  (child_active), Bilder-Menü (render_link_image) oder ein anderes Menü als main-menu.
Desktop-Mega-Menü bleibt unberührt.

  python3 automation/menue_schlank_1712.py              Trockenlauf
  SCHARF=1 python3 automation/menue_schlank_1712.py     schreibt ins LIVE-Theme (Sicherung theme_backup/<datei>.vor-menue-schlank-1712, Rücklesen)
  python3 automation/menue_schlank_1712.py --pruefen    Marke + Schalter live? (Exit 1 sonst)
  SCHARF=1 python3 automation/menue_schlank_1712.py --zurueck   Sicherung zurück (nur wenn Live-Datei noch unser Stand)
  python3 automation/menue_schlank_1712.py --selbsttest
"""
import hashlib
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
MARKE = "LX-MENUE-SCHLANK-1712"
DATEI = "snippets/header-drawer.liquid"
BACKUP = os.path.join(REPO, "theme_backup")
SUFFIX = ".vor-menue-schlank-1712"
KOPF = ("{%- comment -%}" + MARKE + ": 3. Menü-Ebene der Handy-Schublade erst im Hydrierungs-Render (eager_loading), "
        "im Erst-Render nur «Alles in … ansehen» — automation/menue_schlank_1712.py; Rückweg --zurueck{%- endcomment -%}\n")

REGION_A = "{% capture accordion_children_nested %}"
REGION_B = "{% endcapture %}"
ANKER_IMG = ("            assign render_link_image = true\n"
             "                                          endif\n"
             "                                        endif\n")
SCHALTER = ("                                        assign lx_me3_schlank = false\n"
            "                                        if eager_loading == false and render_link_image == false and childlink.child_active == false and linklist.handle == 'main-menu'\n"
            "                                          assign lx_me3_schlank = true\n"
            "                                        endif\n")
ANKER_FOR = "{%- for grandchildlink in childlink.links -%}"
ANKER_END = "{%- endfor -%}"
FALLBACK = ("{%- if lx_me3_schlank -%}"
            "<li class=\"menu-drawer__list-item\" style=\"--menu-drawer-animation-index: 1;\">"
            "<a href=\"{{ childlink.url }}\" class=\"menu-drawer__menu-item menu-drawer__menu-item--child focus-inset\" data-lx-me3>"
            "<span class=\"menu-drawer__menu-item-text wrap-text\">"
            "{%- if request.locale.iso_code == 'fr' -%}Tout voir dans «&nbsp;{{ childlink.title | escape }}&nbsp;»"
            "{%- else -%}Alles in «{{ childlink.title | escape }}» ansehen{%- endif -%}"
            "</span></a></li>"
            "{%- else -%}")


def anwenden(inhalt):
    """→ (neuer Inhalt, Fehlerliste). Marke schon da → unverändert."""
    if MARKE in inhalt:
        return inhalt, []
    if inhalt.count(REGION_A) != 1:
        return inhalt, [f"Region-Anfang {inhalt.count(REGION_A)}× statt 1×"]
    a = inhalt.find(REGION_A)
    b = inhalt.find(REGION_B, a)
    if b < 0:
        return inhalt, ["Region-Ende fehlt"]
    r = inhalt[a:b]
    f = []
    for anker in (ANKER_IMG, ANKER_FOR, ANKER_END):
        if r.count(anker) != 1:
            f.append(f"Anker {r.count(anker)}× statt 1×: {anker.strip()[:50]}")
    if "eager_loading" not in inhalt[:a]:
        f.append("eager_loading wird vor der Region nicht gesetzt")
    if f:
        return inhalt, f
    r = r.replace(ANKER_IMG, ANKER_IMG + SCHALTER)
    r = r.replace(ANKER_FOR, FALLBACK + ANKER_FOR)
    r = r.replace(ANKER_END, ANKER_END + "{%- endif -%}")
    neu = inhalt[:a] + r + inhalt[b:]
    # Marke nach dem {% doc %}-Block (der soll oben bleiben), sonst ganz oben
    d = neu.find("{%- enddoc -%}\n")
    if 0 <= d < a:
        d += len("{%- enddoc -%}\n")
        return neu[:d] + KOPF + neu[d:], []
    return KOPF + neu, []


def pruefen_text(inhalt):
    out = []
    for t in (MARKE, "assign lx_me3_schlank = true", "{%- if lx_me3_schlank -%}", ANKER_END + "{%- endif -%}"):
        if t not in inhalt:
            out.append("fehlt: " + t[:50])
    return out


def _bk():
    return os.path.join(BACKUP, DATEI.replace("/", "__") + SUFFIX)


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from lux_assistent import _gql, theme_id, datei_lesen, datei_schreiben
    g = _gql()
    tid = theme_id(g)
    scharf = os.environ.get("SCHARF") == "1"
    live = datei_lesen(g, tid, DATEI)
    if live is None:
        print(f"{DATEI}: FEHLT im Live-Theme {tid}")
        return 1
    if "--pruefen" in argv:
        b = pruefen_text(live)
        print(f"{DATEI}: {'ok' if not b else '; '.join(b)}")
        return 1 if b else 0
    if "--zurueck" in argv:
        if not os.path.exists(_bk()):
            print("keine Sicherung"); return 1
        alt = open(_bk(), encoding="utf-8").read()
        soll, _ = anwenden(alt)
        if live != soll:
            print("Live-Datei hat sich seit unserem Stand geändert — nicht zurückgespielt (Hand-Abgleich mit der Sicherung)")
            return 1
        if not scharf:
            print("würde zurückspielen (SCHARF=1)"); return 0
        datei_schreiben(g, tid, DATEI, alt)
        ok = datei_lesen(g, tid, DATEI) == alt
        print(f"zurückgespielt, Rücklesen {'ok' if ok else 'ABWEICHEND'}")
        return 0 if ok else 1
    neu, f = anwenden(live)
    if f:
        print(f"{DATEI}: NICHT geschrieben — " + "; ".join(f)); return 1
    if neu == live:
        print(f"{DATEI}: schon gesetzt"); return 0
    print(f"{DATEI} (Theme {tid}): {len(live)} → {len(neu)} Zeichen")
    if not scharf:
        print("Trockenlauf (SCHARF=1 schreibt)"); return 0
    os.makedirs(BACKUP, exist_ok=True)
    if not os.path.exists(_bk()):
        with open(_bk(), "w", encoding="utf-8") as fh:
            fh.write(live)
    datei_schreiben(g, tid, DATEI, neu)
    ok = datei_lesen(g, tid, DATEI) == neu
    print(f"geschrieben, Rücklesen {'ok' if ok else 'ABWEICHEND'} md5 {hashlib.md5(neu.encode()).hexdigest()[:10]}")
    return 0 if ok else 1


def selbsttest():
    f = []
    ok = lambda b, t: b or f.append(t)
    probe = ("{% liquid\n assign eager_loading = false\n%}\n" + REGION_A + "\nx\n" + ANKER_IMG + "%}\n<ul>" + ANKER_FOR
             + "<li></li>" + ANKER_END + "</ul>\n" + REGION_B + "\n" + ANKER_FOR + ANKER_END)
    neu, e = anwenden(probe)
    ok(not e, "Probe anwendbar: " + "; ".join(e))
    ok(pruefen_text(neu) == [], "Prüfung findet alles")
    ok(anwenden(neu) == (neu, []), "zweiter Lauf ändert nichts")
    ok(neu.count("{%- if lx_me3_schlank -%}") == 1, "nur der Akkordeon-Zweig")
    ok(neu.endswith(ANKER_FOR + ANKER_END), "Zweig ausserhalb der Region unverändert")
    for tag in ("if", "for"):
        ok(neu.count("{%- " + tag + " ") + neu.count("{% " + tag + " ") >= 1, tag)
    ok(neu.count("{%- if ") == neu.count("{%- endif -%}"), "if/endif ausgeglichen")
    _, e = anwenden(probe.replace(ANKER_FOR, "", 1))
    ok(e, "fehlender Anker → nicht schreiben")
    _, e = anwenden(probe.replace("eager_loading", "x"))
    ok(e, "ohne eager_loading → nicht schreiben")
    print("SELBSTTEST " + ("OK" if not f else "FEHLER: " + "; ".join(f)))
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
