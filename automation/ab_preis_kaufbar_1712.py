#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ab_preis_kaufbar_1712.py — Karten zeigen den Preis der günstigsten KAUFBAREN Variante (17.12.2026, Bericht
dropship/TOP-SEITEN-OHNE-WARENKORB-1712.md, Abschnitt «Gestrichene Varianten shopweit»).

BEFUND (M22-Drohne): die 3 günstigen 4K-Varianten (ab CHF 54.90) sind gestrichen (nicht kaufbar), kaufbar erst 89.90.
Die Zusatzzeile der Produktkarte (`.product-grid-view-zoom-out--details`, Block `_product-card-gallery`) zeigte
`product.price` = günstigste Variante ÜBERHAUPT → «CHF 54.90». Dasselbe Muster (`price_min`/`price_varies` über alle
Varianten, auch nicht kaufbare) steht in den eigenen Startseiten-Karten: `snippets/lx-edit-karte`, `sections/luxe-edit-home`
(Trends, Edit, «Mehr»), `snippets/lxh-hero` (Hero-Pins). Der Hauptpreis der Horizon-Karte und der Produktseite
(`snippets/price`, `selected_or_first_available_variant`) war schon richtig und bleibt unberührt; `sections/luxe-category`
(nur POD, immer kaufbar) ebenfalls.

WAS ES TUT (Marker LX-ABPREIS-KAUFBAR-1712):
  - neues Snippet `snippets/lx-kaufbar-preis.liquid`: gibt «V|CENT» aus — V=1, wenn die kaufbaren Varianten
    verschiedene Preise haben («ab»), CENT = günstigster kaufbarer Preis. Ist nichts kaufbar: altes Verhalten
    (price_varies / price_min).
  - Zoom-out-Zeile: Preis/Vergleichspreis der günstigsten kaufbaren Variante, sonst wie bisher.
  - 5 «ab»-Stellen: `{% capture %}{% render 'lx-kaufbar-preis' %}` statt price_min/price_varies.

  python3 automation/ab_preis_kaufbar_1712.py               # Trockenlauf (zeigt je Datei, was sich ändert)
  SCHARF=1 python3 automation/ab_preis_kaufbar_1712.py      # sichern (theme_backup/*.vor-abpreis-1712), schreiben, zurücklesen
  SCHARF=1 python3 automation/ab_preis_kaufbar_1712.py --zurueck
  python3 automation/ab_preis_kaufbar_1712.py --pruefen     # eine Zeile «ABPREIS-KAUFBAR: …» (nur lesen)
  python3 automation/ab_preis_kaufbar_1712.py --selbsttest  # ohne Netz
Rückweg ohne Skript: die Sicherungen theme_backup/<datei>.vor-abpreis-1712 per themeFilesUpsert zurückschreiben und
snippets/lx-kaufbar-preis.liquid löschen (themeFilesDelete).
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-ABPREIS-KAUFBAR-1712"
SNIPPET = "snippets/lx-kaufbar-preis.liquid"
SNIPPET_INHALT = (
    "{%- comment -%}" + MARKER + " (17.12.2026, automation/ab_preis_kaufbar_1712.py): Ausgabe «V|CENT» für die «ab»-Preise der "
    "eigenen Karten. CENT = günstigste KAUFBARE Variante, V = 1, wenn die kaufbaren Varianten verschiedene Preise haben. "
    "Nichts kaufbar → wie vorher price_varies/price_min. Parameter: p (Produkt). Anlass: M22-Drohne, gestrichene 4K-Varianten "
    "ab 54.90, kaufbar erst 89.90.{%- endcomment -%}\n"
    "{%- liquid\n"
    "  assign lxab_av = p.variants | where: 'available' | sort: 'price'\n"
    "  if lxab_av.size > 0\n"
    "    assign lxab_lo = lxab_av.first.price\n"
    "    assign lxab_hi = lxab_av.last.price\n"
    "    if lxab_hi > lxab_lo\n"
    "      echo '1|'\n"
    "    else\n"
    "      echo '0|'\n"
    "    endif\n"
    "    echo lxab_lo\n"
    "  else\n"
    "    if p.price_varies\n"
    "      echo '1|'\n"
    "    else\n"
    "      echo '0|'\n"
    "    endif\n"
    "    echo p.price_min\n"
    "  endif\n"
    "-%}\n")


def _cap(var):
    return ("{%- comment -%}" + MARKER + "{%- endcomment -%}{%- capture lxab_kp -%}{%- render 'lx-kaufbar-preis', p: " + var
            + " -%}{%- endcapture -%}{%- assign lxab_kp = lxab_kp | strip | split: '|' -%}")


def _ab(var, klasse, ab_html):
    alt = f'<p class="{klasse}">{{% if {var}.price_varies %}}{ab_html} {{% endif %}}{{{{ {var}.price_min | money_with_currency }}}}</p>'
    neu = _cap(var) + f'<p class="{klasse}">{{% if lxab_kp[0] == \'1\' %}}{ab_html} {{% endif %}}{{{{ lxab_kp[1] | plus: 0 | money_with_currency }}}}</p>'
    return alt, neu


_MOB = "<span>{{ 'luxe_home.mobile.from' | t }}</span>"

ZOOM_ALT = ("    <span class=\"h6\">\n"
            "      {%- if product.compare_at_price > product.price -%}<s>{{ product.compare_at_price | money }}</s> {% endif -%}\n"
            "      {{ product.price | money }}\n"
            "    </span>\n")
ZOOM_NEU = ("    {%- comment -%}" + MARKER + ": Preis der günstigsten KAUFBAREN Variante (vorher product.price = günstigste überhaupt, "
            "auch gestrichene); nichts kaufbar → wie vorher.{%- endcomment -%}\n"
            "    {%- liquid\n"
            "      assign lxab_zp = product.price\n"
            "      assign lxab_zc = product.compare_at_price\n"
            "      assign lxab_zv = product.variants | where: 'available' | sort: 'price' | first\n"
            "      if lxab_zv\n"
            "        assign lxab_zp = lxab_zv.price\n"
            "        assign lxab_zc = lxab_zv.compare_at_price\n"
            "      endif\n"
            "    -%}\n"
            "    <span class=\"h6\">\n"
            "      {%- if lxab_zc > lxab_zp -%}<s>{{ lxab_zc | money }}</s> {% endif -%}\n"
            "      {{ lxab_zp | money }}\n"
            "    </span>\n")

HERO_ALT = ('<span class="lxh-preis">{% if p.price_varies %}<span class="lxh-ab">{{ \'luxe_home.hero.ab\' | t }} </span>{% endif %}'
            '<span class="lxh-betrag">{{ p.price | money }}</span></span>')
HERO_NEU = (_cap("p") + '<span class="lxh-preis">{% if lxab_kp[0] == \'1\' %}<span class="lxh-ab">{{ \'luxe_home.hero.ab\' | t }} </span>{% endif %}'
            '<span class="lxh-betrag">{{ lxab_kp[1] | plus: 0 | money }}</span></span>')

# Datei → Liste (alt, neu); jedes «alt» muss genau 1× vorkommen.
ERSATZ = {
    "blocks/_product-card-gallery.liquid": [(ZOOM_ALT, ZOOM_NEU)],
    "snippets/lx-edit-karte.liquid": [_ab("p", "lx-edit-product-price", _MOB)],
    "sections/luxe-edit-home.liquid": [_ab("lx_trend", "lx-trend-price", _MOB),
                                       _ab("lx_edit_product", "lx-edit-product-price", _MOB),
                                       _ab("lx_more_product", "lx-more-price", _MOB)],
    "snippets/lxh-hero.liquid": [(HERO_ALT, HERO_NEU)],
}


def sich_pfad(datei):
    return os.path.join(REPO, "theme_backup", datei.replace("/", "__") + ".vor-abpreis-1712")


def patchen(raw, paare):
    if MARKER in raw:
        return raw, None
    for alt, _ in paare:
        n = raw.count(alt)
        if n != 1:
            raise ValueError(f"Anker {n}× statt 1×: {alt[:70]!r}")
    for alt, neu in paare:
        raw = raw.replace(alt, neu, 1)
    return raw, f"{len(paare)} Stelle(n)"


def entpatchen(raw, paare):
    if MARKER not in raw:
        return raw, None
    for alt, neu in paare:
        if raw.count(neu) != 1:
            raise ValueError("Einfügung nicht unverändert — Rückweg nur per Sicherung")
        raw = raw.replace(neu, alt, 1)
    return raw, f"{len(paare)} Stelle(n) zurück"


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
        except ValueError:
            return
        f.append(f"{name}: hätte ValueError werfen müssen")

    for datei, paare in ERSATZ.items():
        roh = "<div>\n" + "\n<hr>\n".join(a for a, _ in paare) + "\n</div>"
        neu, m = patchen(roh, paare)
        gleich(f"{datei}: Meldung", bool(m), True)
        gleich(f"{datei}: Marker drin", MARKER in neu, True)
        gleich(f"{datei}: kein price_min/product.price mehr an den Stellen", any(a in neu for a, _ in paare), False)
        gleich(f"{datei}: zweiter Lauf = nichts", patchen(neu, paare)[1], None)
        gleich(f"{datei}: Rückweg = Original", entpatchen(neu, paare)[0], roh)
        wirft(f"{datei}: Anker doppelt", lambda: patchen(roh + paare[0][0], paare))
        wirft(f"{datei}: Anker fehlt", lambda: patchen("<div></div>", paare))
        for _, neu_t in paare:
            gleich(f"{datei}: Liquid-Klammern ausgeglichen", (neu_t.count("{%"), neu_t.count("{{")), (neu_t.count("%}"), neu_t.count("}}")))
    import re
    gleich("Snippet: Klammern", SNIPPET_INHALT.count("{%"), SNIPPET_INHALT.count("%}"))
    gleich("Snippet: if/endif ausgeglichen", len(re.findall(r"^\s*if ", SNIPPET_INHALT, re.M)), SNIPPET_INHALT.count("endif"))
    gleich("Snippet: nur kaufbare Varianten", "where: 'available'" in SNIPPET_INHALT and "sort: 'price'" in SNIPPET_INHALT, True)
    gleich("Snippet: Rückfall price_min", "echo p.price_min" in SNIPPET_INHALT, True)
    gleich("kein ß", any("ß" in x for x in [SNIPPET_INHALT, ZOOM_NEU, HERO_NEU]), False)
    gleich("Variablen ohne Kollision mit lx_kp (lx-kopf-kompakt)", "lx_kp" in (SNIPPET_INHALT + ZOOM_NEU + HERO_NEU).replace("lxab_kp", ""), False)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, dateien):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n,first:20){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}',
                {"i": th, "n": list(dateien)})["theme"]["files"]["nodes"]
    return {x["filename"]: (x["body"]["content"], x["checksumMd5"]) for x in nd}


def schreiben(th, files):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": k, "body": {"type": "TEXT", "value": v}} for k, v in files.items()]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors: {r['userErrors']}")


def loeschen(th, datei):
    r = _gql()("mutation($id:ID!,$f:[String!]!){themeFilesDelete(themeId:$id,files:$f){deletedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "f": [datei]})["themeFilesDelete"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors delete: {r['userErrors']}")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from main_theme import gid
    alle = list(ERSATZ) + [SNIPPET]
    if "--pruefen" in argv:
        try:
            ist = lesen(gid(), alle)
            live = [d for d in ERSATZ if d in ist and MARKER in ist[d][0]]
            sn = SNIPPET in ist and ist[SNIPPET][0] == SNIPPET_INHALT
            print(f"ABPREIS-KAUFBAR: {'ok' if len(live) == len(ERSATZ) and sn else '⚠️'} {len(live)}/{len(ERSATZ)} Dateien, Snippet {'da' if sn else 'FEHLT'}")
            return 0 if len(live) == len(ERSATZ) and sn else 1
        except Exception as e:  # noqa: BLE001
            print(f"ABPREIS-KAUFBAR: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    ist = lesen(th, alle)
    neu, md5_0 = {}, {}
    for d, paare in ERSATZ.items():
        if d not in ist:
            print(f"ABBRUCH: {d} live nicht lesbar")
            return 3
        raw, md5_0[d] = ist[d]
        try:
            x, meld = (entpatchen if zur else patchen)(raw, paare)
        except ValueError as e:
            print(f"ABBRUCH (fail-closed) {d}: {e}")
            return 3
        print(f"{d}: md5 {md5_0[d]} · {meld or 'nichts zu tun'} ({len(raw)} → {len(x)} Zeichen)")
        if meld:
            neu[d] = x
    snippet_da = SNIPPET in ist
    if not zur and (not snippet_da or ist[SNIPPET][0] != SNIPPET_INHALT):
        neu[SNIPPET] = SNIPPET_INHALT
        print(f"{SNIPPET}: {'neu anlegen' if not snippet_da else 'ersetzen'}")
    if not neu and not (zur and snippet_da):
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    if not zur:
        for d in ERSATZ:
            if d in neu and not os.path.exists(sich_pfad(d)):
                open(sich_pfad(d), "w", encoding="utf-8").write(ist[d][0])
                print("Sicherung:", os.path.relpath(sich_pfad(d), REPO))
    nochmal = lesen(th, list(ERSATZ))
    for d in ERSATZ:
        if nochmal[d][1] != md5_0[d]:
            print(f"ABBRUCH: {d} hat sich geändert — erneut starten")
            return 4
    if not zur:
        # Snippet zuerst, sonst rendert die Karte kurz «Liquid error: Could not find asset»
        if SNIPPET in neu:
            schreiben(th, {SNIPPET: neu.pop(SNIPPET)})
            time.sleep(1.5)
        if neu:
            schreiben(th, neu)
    else:
        if neu:
            schreiben(th, neu)
            time.sleep(1.5)
        if snippet_da:
            loeschen(th, SNIPPET)
    ok = False
    for _ in range(8):
        time.sleep(2.5)
        r = lesen(th, alle)
        ok = all(r.get(d, ("",))[0] == v for d, v in neu.items())
        ok = ok and ((not zur and r.get(SNIPPET, ("",))[0] == SNIPPET_INHALT) or (zur and SNIPPET not in r))
        if ok:
            break
    print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + ", ".join(sorted(set(list(neu) + [SNIPPET]))))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
