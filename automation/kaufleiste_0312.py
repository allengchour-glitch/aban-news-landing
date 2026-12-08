#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kaufleiste_0312.py — Handy-Kaufleiste «Auswählen» statt Rätselknopf (03.12.2026, Betreiber «maximum push bis jemand einkauft»).

HERKUNFT: Workflow wf_5533c3eb-6ab (7 Spähtrupps + Skeptiker), Skeptiker-Plan Punkt kb1 (Spähtrupp «Kaufweg am Handy», Fassung A1 final).

BEFUND (GEMESSEN 02./03.12.2026, 390 px): Die feste Kaufleiste unten auf der Produktseite (`sticky-add-to-cart`) wird seit 25.11. schon vor den Kaufknöpfen gezeigt; bei Produkten MIT Auswahl
springt der Tipp nur zur Auswahl (nie still die erste Variante einlegen) — der Knopf trug aber das Warenkorb-Symbol und versprach «einlegen». Bei langen Angaben (Thermo-Strumpfhose) wuchs die Leiste auf
114 statt 68 px und verdeckte Bild und Preis.

WAS DAS SKRIPT TUT (zwei Theme-Dateien, Marke LX-KAUFLEISTE-0312):
  sections/product-information.liquid  · CSS-Block vor `{% endstylesheet %}` (Handy ≤ 749 px: je Angabe höchstens eine Zeile, Bild 48 px, Knopf mit Text «Auswählen» / auf /fr/ «Choisir», solange er nur
                                         zur Auswahl springt) und das Attribut `data-lx-leiste="an"` am `<sticky-add-to-cart>` (Rizinus-Seite: «aus» = altes Verhalten, Betreiber-Regel «keine Rizinus-Änderungen»)
  assets/sticky-add-to-cart.js         · merkt die EIGENE Wahl der Besucherin (`#lxGewaehlt`): nach der Wahl legt ein einziger Tipp ein (statt nochmals zur Auswahl zu springen) und der Knopf
                                         zeigt wieder das Warenkorb-Symbol; `#lxLabel()` setzt `data-lx-waehlen`. Nur wirksam bei `data-lx-leiste='an'` — ohne das Attribut bleibt jede Zeile wie vorher
                                         (darum ist die Reihenfolge JS → Liquid unkritisch, in beiden Zwischenständen verhält sich die Seite wie früher).
  Ehrlich: keine neuen Versprechen, kein Timer, keine Knappheit; ausverkaufte Ausführung zeigt weiter den Theme-Text («Ausverkauft»).

  python3 automation/kaufleiste_0312.py              # Trockenlauf
  SCHARF=1 python3 automation/kaufleiste_0312.py     # sichern (theme_backup/), JS dann Liquid schreiben, zurücklesen (idempotent)
  SCHARF=1 python3 automation/kaufleiste_0312.py --zurueck
  python3 automation/kaufleiste_0312.py --pruefen    # eine Zeile «KAUFLEISTE: …» (nur lesen)
  python3 automation/kaufleiste_0312.py --selbsttest # ohne Netz

FAIL-CLOSED: nichts wird geschrieben, wenn das Theme nicht MAIN ist, ein Anker nicht genau einmal vorkommt, `node --check` am JS scheitert, die Liquid-Tags nicht ausgeglichen bleiben oder sich eine Datei
seit dem Lesen verändert hat (md5; Exit 4). Rückweg ohne Skript: Sicherungen `theme_backup/*.vor-kaufleiste-0312`.
"""
import os
import re
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)

MARKE = "LX-KAUFLEISTE-0312"
LIQUID = "sections/product-information.liquid"
JS = "assets/sticky-add-to-cart.js"
CSS_DATEI = os.path.join(REPO, "dropship", "kaufleiste-0312", "kaufleiste.css")
BILANZ = (("if", "endif"), ("unless", "endunless"), ("for", "endfor"), ("capture", "endcapture"), ("comment", "endcomment"), ("case", "endcase"), ("stylesheet", "endstylesheet"), ("schema", "endschema"))

# Die zuletzt gemessenen Stände vor dem Eingriff (nur Hinweis im Trockenlauf; geprüft wird über die Anker, nicht über die Summe).
MD5_VORHER = {LIQUID: "3ff540b0d14d2b5f45572039a9c02ffb", JS: "dd518fff0e5f36d1b751016d0ea41ef3"}
MD5_NACHHER = {LIQUID: "7cfdd89f65926b19c5ad06f1de8d1bf6", JS: "23829757ba81b4795906bdce47dce0c6"}

# 08.12.2026: über dem A1-Stand liegt im Theme die Änderung «zweiter Tipp» (Marke ZWEITER, dropship/zweiter-tipp-0712/apply.mjs; sie erweitert zwei der hier eingefügten Stücke).
# Der A1-Vergleich (zeile / --pruefen) zieht sie vorher mit DEMSELBEN Werkzeug wieder ab (apply.mjs --ohne-aenderung = entfernen()), damit A1 weiter streng gegen den eigenen Stand geprüft wird
# und kein Dauer-Fehlalarm «veraltet oder halb» entsteht. Schreiben (SCHARF=1) bleibt bei der Marke gesperrt: erst den zweiten Tipp zurücknehmen (ZURUECK=1 LIVE=1 node …/apply.mjs).
ZWEITER = "LX-KAUFLEISTE-ZWEITER-TIPP-0712"
ZWEITER_APPLY = os.path.join(REPO, "dropship", "zweiter-tipp-0712", "apply.mjs")
NODE = "/opt/node22/bin/node"


def ohne_zweiten_tipp(text):
    """Text ohne die Änderung «zweiter Tipp» (ohne Marke, ohne Node oder bei Fehler: unverändert → der Vergleich meldet dann wie bisher «halb»)."""
    if not text or ZWEITER not in text:
        return text
    try:
        r = subprocess.run([NODE if os.path.exists(NODE) else "node", ZWEITER_APPLY, "--ohne-aenderung"], input=text, capture_output=True, text=True, timeout=60)
    except Exception:
        return text
    return r.stdout if r.returncode == 0 and r.stdout else text


ATTR_ALT = "data-default-variant-title=\"{{ 'products.product.default_title' | t }}\"\n  >"
ATTR_NEU = ("data-default-variant-title=\"{{ 'products.product.default_title' | t }}\"\n"
            "    data-lx-leiste=\"{% if product.handle == 'rizinusol-wickel-wiederverwendbar-bauch-nacken' %}aus{% else %}an{% endif %}\"\n  >")


def css():
    t = open(CSS_DATEI, encoding="utf-8").read().rstrip("\n")
    assert t.lstrip().startswith("/* " + MARKE) and t.rstrip().endswith("/* /" + MARKE + " */"), "CSS-Datei hat nicht die erwartete Form"
    return t


def ersetzungen():
    """Je Datei eine Liste (Name, alt, neu). Jedes `alt` muss im Ausgangstext genau einmal vorkommen."""
    c = css()
    return {
        LIQUID: [
            ("CSS vor endstylesheet", "{% endstylesheet %}", c + "\n{% endstylesheet %}"),
            ("Attribut am Element", ATTR_ALT, ATTR_NEU),
        ],
        JS: [
            ("Feld #lxGewaehlt", "\n  #earlyMobile = false;\n",
             "\n  #earlyMobile = false;\n"
             "  /* LX-KAUFLEISTE-0312: hat die Besucherin selbst eine Ausfuehrung gewaehlt? Dann legt der Tipp direkt ein (statt noch einmal zu springen). */\n"
             "  #lxGewaehlt = false;\n"),
            ("eigene Wahl merken",
             "    const variantId = event.detail.resource?.id;\n    if (!variantId) return;\n    this.dataset.currentVariantId = variantId;",
             "    // LX-KAUFLEISTE-0312: eigene Wahl merken (das Ereignis kommt nur aus dem Variantenwaehler); Rizinus-Seite: data-lx-leiste='aus' = altes Verhalten\n"
             "    if (this.dataset.lxLeiste === 'an') {\n      this.#lxGewaehlt = true;\n      this.#lxLabel();\n    }\n"
             "    const variantId = event.detail.resource?.id;\n    if (!variantId) return;\n    this.dataset.currentVariantId = variantId;"),
            ("Tipp springt nur ohne eigene Wahl",
             "if (this.#earlyMobile && this.#hatAuswahl()) {",
             "if (this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt) {"),
            ("Beschriftung beim Zeigen der Leiste",
             "  #showStickyBar() {\n    const { stickyBar } = this.refs;\n    this.#isStuck = true;\n    stickyBar.dataset.stuck = 'true';\n  }",
             "  #showStickyBar() {\n    const { stickyBar } = this.refs;\n    this.#isStuck = true;\n    stickyBar.dataset.stuck = 'true';\n    this.#lxLabel();\n  }\n\n"
             "  /**\n   * LX-KAUFLEISTE-0312: «Auswaehlen» (CSS: data-lx-waehlen), solange der Tipp nur zur Auswahl springt; sonst der normale Knopftext.\n   */\n"
             "  #lxLabel() {\n    if (this.dataset.lxLeiste !== 'an') return;\n"
             "    this.dataset.lxWaehlen = this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt ? 'true' : 'false';\n  }"),
        ],
    }


def sicherung(datei):
    return os.path.join(REPO, "theme_backup", datei.replace("/", "__") + ".vor-kaufleiste-0312")


def bilanz(t):
    return {o: len(re.findall(r"\{%-?\s*" + o + r"\b", t)) - len(re.findall(r"\{%-?\s*" + c + r"\b", t)) for o, c in BILANZ}


def unpatch(datei, raw, ers=None):
    """Alle eingefügten Stücke wieder gegen das Original tauschen → (Text, «zurueck» | «schon» | «anker»)."""
    ers = ers if ers is not None else ersetzungen()
    t = raw
    for _name, alt, neu in reversed(ers[datei]):
        n = t.count(neu)
        if n == 0:
            continue
        if n != 1:
            return raw, "anker"
        t = t.replace(neu, alt)
    if datei == LIQUID and MARKE in t:
        # ein älterer CSS-Block (anderer Wortlaut): von der Anfangs- bis zur Schlussmarke samt Zeilenumbruch entfernen
        t = re.sub(r"  /\* " + MARKE + r" .*?/\* /" + MARKE + r" \*/\n", "", t, count=1, flags=re.S)
    # «LX-KAUFLEISTE-0312b» (Sprungziel der Auswahl, Nachbesserung vom 03.12. spät, #lxZurAuswahl) ist ein eigenes späteres Stück und gehört NICHT zu den hier eingefügten: es darf stehen bleiben
    # (bis 08.12.2026 meldete der Vergleich deswegen «veraltet oder halb», auch auf dem unveränderten A1-Stand — gemessen an der Sicherung vor dem zweiten Tipp)
    if re.search(re.escape(MARKE) + r"(?!b)", t):
        return raw, "anker"          # ein Rest der Marke ausserhalb unserer Stücke → nicht raten
    return t, ("zurueck" if t != raw else "schon")


def patch(datei, raw, ers=None):
    """→ (neuer Text, Status): «neu» | «schon» | «aktualisiert» (Stück stand veraltet im Theme) | «anker» (ein Anker nicht genau einmal)."""
    ers = ers if ers is not None else ersetzungen()
    ohne, st = unpatch(datei, raw, ers)
    if st == "anker":
        return raw, "anker"
    t = ohne
    for _name, alt, neu in ers[datei]:
        if t.count(alt) != 1:
            return raw, "anker"
        t = t.replace(alt, neu)
    if t == raw:
        return raw, "schon"
    return t, ("neu" if st == "schon" else "aktualisiert")


def node_ok(code):
    with tempfile.NamedTemporaryFile("w", suffix=".mjs", delete=False, encoding="utf-8") as f:
        f.write(code)
        p = f.name
    try:
        r = subprocess.run(["/opt/node22/bin/node", "--check", p], capture_output=True, text=True, timeout=30)
        return r.returncode == 0, r.stderr[:300]
    finally:
        os.unlink(p)


def klammern_ok(t):
    return t.count("{") == t.count("}")


def pruefungen(datei, alt, neu):
    """Rein: Gründe, warum NICHT geschrieben werden darf (leer = in Ordnung)."""
    g = []
    if bilanz(alt) != bilanz(neu):
        g.append(f"{datei}: Liquid-Tags nicht ausgeglichen {bilanz(alt)} → {bilanz(neu)}")
    if datei == LIQUID:
        if neu.count("{% endstylesheet %}") != 1 or neu.count("{% stylesheet %}") != 1:
            g.append(f"{datei}: stylesheet-Tags nicht je einmal")
        if neu.count("/* " + MARKE + " (") != 1 or neu.count("/* /" + MARKE + " */") != 1:
            g.append(f"{datei}: Anfangs-/Schlussmarke des CSS-Blocks nicht je einmal")
        if neu.count('data-lx-leiste="') != 1:
            g.append(f"{datei}: Attribut data-lx-leiste {neu.count('data-lx-leiste=' + chr(34))}× (soll 1)")
        block = re.search(r"/\* " + MARKE + r" .*?/\* /" + MARKE + r" \*/", neu, re.S)
        if not block:
            g.append(f"{datei}: CSS-Block nicht gefunden")
        elif not klammern_ok(block.group(0)):
            g.append(f"{datei}: geschweifte Klammern im CSS-Block nicht ausgeglichen")
    else:
        ok, fehler = node_ok(neu)
        if not ok:
            g.append(f"{datei}: node --check: {fehler}")
        if neu.count("#lxGewaehlt = false;") != 1:
            g.append(f"{datei}: Feld #lxGewaehlt nicht genau einmal angelegt")
        if neu.count("#lxLabel() {") != 1:
            g.append(f"{datei}: #lxLabel nicht genau einmal definiert")
        if neu.count("this.#lxLabel();") != 2:
            g.append(f"{datei}: #lxLabel() {neu.count('this.#lxLabel();')}× aufgerufen (soll 2: eigene Wahl, Zeigen der Leiste)")
    return g


def lesen(gql, th, dateien):
    r = gql('query($i:ID!,$f:[String!]!){theme(id:$i){role files(filenames:$f,first:5){nodes{filename checksumMd5 '
            'body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "f": list(dateien)})["theme"]
    return r["role"], {n["filename"]: (n["body"]["content"], n["checksumMd5"]) for n in r["files"]["nodes"]}


def schreiben(gql, th, datei, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files)"
            "{upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": datei, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{datei}: userErrors {r['userErrors']}")


def zeile(dateien):
    """dateien: {name: Text} → Zeile «KAUFLEISTE: …» (nur lesen)."""
    ers = ersetzungen()
    fehlt, alt = [], []
    for d in (LIQUID, JS):
        t = dateien.get(d)
        if d == JS:
            t = ohne_zweiten_tipp(t)
        if t is None or MARKE not in t:
            fehlt.append(d)
        elif patch(d, t, ers)[1] != "schon":
            alt.append(d)
    if fehlt:
        return "KAUFLEISTE: ⚠️ Marke fehlt in " + ", ".join(fehlt) + f" (SCHARF=1 python3 automation/kaufleiste_0312.py schreibt sie neu)"
    if alt:
        return "KAUFLEISTE: ⚠️ steht veraltet oder halb in " + ", ".join(alt) + " (python3 automation/kaufleiste_0312.py zeigt den Befund; SCHARF=1 aktualisiert, soweit eindeutig)"
    return "KAUFLEISTE: ✓ Handy-Kaufleiste «Auswählen» im Theme (LX-KAUFLEISTE-0312, nur lesen)"


# ---------------------------------------------------------------- Selbsttest
def _attrappe():
    liquid = ("{% schema %}{}{% endschema %}\n<sticky-add-to-cart\n    data-default-variant-title=\"{{ 'products.product.default_title' | t }}\"\n  >\n</sticky-add-to-cart>\n"
              "{% stylesheet %}\n  .a { color: red; }\n{% endstylesheet %}\n")
    js = ("import x from 'y';\nclass Z {\n  /* alt */\n  #earlyMobile = false;\n  #buyButtonsBlock = null;\n  #isStuck = false;\n\n"
          "  #hatAuswahl() { return true; }\n"
          "  handleAddToCartClick = async () => {\n    if (this.#earlyMobile && this.#hatAuswahl()) {\n      return;\n    }\n  };\n"
          "  #handleVariantSelected = (event) => {\n    // The variant update event will follow\n    const variantId = event.detail.resource?.id;\n    if (!variantId) return;\n    this.dataset.currentVariantId = variantId;\n  };\n"
          "  #showStickyBar() {\n    const { stickyBar } = this.refs;\n    this.#isStuck = true;\n    stickyBar.dataset.stuck = 'true';\n  }\n}\n")
    # die Attrappe braucht das echte Vorkommen: Tags für node --check unkritisch (Liquid steht nur in der .liquid-Datei)
    return liquid, js


def selbsttest():
    f = []
    ers = ersetzungen()
    liquid, js = _attrappe()
    for datei, text in ((LIQUID, liquid), (JS, js)):
        n1, st = patch(datei, text, ers)
        if st != "neu" or n1 == text:
            f.append(f"{datei}: patch → {st}")
            continue
        if patch(datei, n1, ers) != (n1, "schon"):
            f.append(f"{datei}: patch nicht idempotent")
        r1, st2 = unpatch(datei, n1, ers)
        if st2 != "zurueck" or r1 != text:
            f.append(f"{datei}: unpatch ergibt nicht den Ausgangstext ({st2})")
        if unpatch(datei, text, ers)[1] != "schon":
            f.append(f"{datei}: unpatch am Ausgangstext")
        if bilanz(text) != bilanz(n1):
            f.append(f"{datei}: Bilanz {bilanz(text)} → {bilanz(n1)}")
        g = pruefungen(datei, text, n1)
        if g:
            f.append(f"{datei}: pruefungen am gepatchten Text: {g}")
        # doppelter / fehlender Anker
        for _name, alt, _neu in ers[datei]:
            if patch(datei, text + "\n" + text, ers)[1] != "anker":
                f.append(f"{datei}: doppelter Anker «{_name}» nicht erkannt")
                break
        if patch(datei, "nichts davon", ers)[1] != "anker":
            f.append(f"{datei}: fehlender Anker nicht erkannt")
        # veralteter Stand (nur ein Stück aus unserem Block fehlt) → «aktualisiert»
        alt_stand = n1.replace("gap: 10px; padding: 8px 10px;", "gap: 4px;", 1) if datei == LIQUID else n1.replace("this.#lxLabel();\n    }", "}", 1)
        if alt_stand != n1:
            n_alt, st_alt = patch(datei, alt_stand, ers)
            if datei == LIQUID and (st_alt != "aktualisiert" or n_alt != n1):
                f.append(f"{datei}: Aktualisierung eines veralteten CSS-Blocks: {st_alt}")
            if datei == JS and (st_alt != "anker" or n_alt != alt_stand):
                f.append(f"{datei}: ein halb eingebautes JS muss fail-closed «anker» ergeben, nicht raten: {st_alt}")
        # Mutationen müssen auffallen
        if datei == LIQUID and not pruefungen(datei, text, n1.replace("{% endstylesheet %}", "", 1)):
            f.append("fehlendes endstylesheet nicht erkannt")
        if datei == JS and not pruefungen(datei, text, n1.replace("this.#lxLabel();", "", 1)):
            f.append("fehlender #lxLabel-Aufruf nicht erkannt")
        if datei == JS and not pruefungen(datei, text, n1 + "\n var a = ;"):
            f.append("node --check erkennt Fehler nicht")
    # Zeile
    n_l, _ = patch(LIQUID, liquid, ers)
    n_j, _ = patch(JS, js, ers)
    if "✓" not in zeile({LIQUID: n_l, JS: n_j}):
        f.append("zeile: gepatcht ≠ ✓")
    if "⚠️" not in zeile({LIQUID: liquid, JS: n_j}):
        f.append("zeile: Marke fehlt → kein ⚠️")
    # 08.12.2026: mit der Änderung «zweiter Tipp» darüber bleibt A1 grün; fehlt die A1-Marke darunter, schlägt es weiter an (Quelle: die echte A1-Fassung aus der Sicherung des zweiten Tipps)
    a1_echt = os.path.join(REPO, "dropship", "zweiter-tipp-0712", "sicherung", "sticky-add-to-cart.js.vor-zweiter-tipp-0712")
    if os.path.exists(a1_echt) and os.path.exists(NODE):
        sich = open(a1_echt, encoding="utf-8").read()
        if "✓" not in zeile({LIQUID: n_l, JS: sich}):
            f.append("zeile: echte A1-Fassung (Sicherung) ≠ ✓")
        with tempfile.TemporaryDirectory() as td:
            aus = os.path.join(td, "mit.js")
            r = subprocess.run([NODE, ZWEITER_APPLY, "--ausgabe", aus], capture_output=True, text=True, timeout=60, env=dict(os.environ, SPIEGEL=a1_echt))
            if r.returncode != 0 or not os.path.exists(aus):
                f.append("zweiter Tipp: --ausgabe scheitert: " + (r.stderr or r.stdout)[:120])
            else:
                mit = open(aus, encoding="utf-8").read()
                if ZWEITER not in mit or mit == sich:
                    f.append("zweiter Tipp: Überlagerung nicht erzeugt")
                elif "✓" not in zeile({LIQUID: n_l, JS: mit}):
                    f.append("zeile: A1 + zweiter Tipp ≠ ✓ (Fehlalarm «veraltet oder halb»)")
                if "⚠️" not in zeile({LIQUID: n_l, JS: mit.replace(MARKE, "LX-WEG")}):
                    f.append("zeile: A1-Marke fehlt unter dem zweiten Tipp → kein ⚠️")
                if "⚠️" not in zeile({LIQUID: n_l, JS: mit.replace("#lxGewaehlt = false;", "#lxGewaehlt = true;", 1)}):
                    f.append("zeile: A1-Stück verändert unter dem zweiten Tipp → kein ⚠️")
    # Inhalt: ehrlich (kein Timer, keine Knappheit, kein Rabatt, keine Datumszusage) — nur die Texte, die die Kundin sieht
    c = css()
    sichtbar = " ".join(re.findall(r"content:\s*'([^']*)'", c)).lower()
    if "auswählen" not in sichtbar or "choisir" not in sichtbar:
        f.append(f"sichtbare Knopftexte nicht gefunden ({sichtbar!r})")
    for verboten in ("nur noch", "rabatt", "countdown", "läuft ab", "bis morgen", "heute noch", "sparen", "gutschein", "knapp", "letzte chance", "gratis"):
        if verboten in sichtbar:
            f.append(f"Knopf zeigt der Kundin «{verboten}»")
    for pflicht in ("data-lx-leiste='an'", "data-variant-available='true'", "max-width: 749px", "max-width: 349px", "data-lx-waehlen='true'", ":lang(fr)"):
        if pflicht not in c:
            f.append(f"CSS ohne «{pflicht}»")
    if "rizinusol-wickel-wiederverwendbar-bauch-nacken" not in ATTR_NEU or "{% else %}an{% endif %}" not in ATTR_NEU:
        f.append("Rizinus-Ausnahme fehlt im Attribut")
    if node_ok("var a=;")[0]:
        f.append("node --check erkennt Fehler nicht")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print("Selbsttest OK")
    return 0


# ---------------------------------------------------------------- Lauf
def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    from main_theme import gid
    scharf = os.environ.get("SCHARF") == "1"
    zurueck = "--zurueck" in sys.argv
    th = gid()
    rolle, dat = lesen(gql, th, (LIQUID, JS))
    if rolle != "MAIN":
        print(f"KAUFLEISTE: Theme nicht MAIN ({rolle}) — nichts geändert")
        return 2
    if set(dat) != {LIQUID, JS}:
        print(f"KAUFLEISTE: Datei(en) nicht gelesen ({sorted(dat)}) — nichts geändert")
        return 2
    if "--pruefen" in sys.argv:
        print(zeile({d: dat[d][0] for d in dat}))
        return 0
    if ZWEITER in dat[JS][0]:
        print(f"KAUFLEISTE: {JS} trägt {ZWEITER} (08.12.2026, dropship/zweiter-tipp-0712) — nichts geändert. Soll A1 neu geschrieben oder zurückgenommen werden: "
              "zuerst ZURUECK=1 LIVE=1 node dropship/zweiter-tipp-0712/apply.mjs, dann diesen Lauf, dann den zweiten Tipp wieder einbauen (LIVE=1 node …/apply.mjs)")
        return 2
    ers = ersetzungen()
    plan = {}
    for d in (JS, LIQUID):           # Reihenfolge des Schreibens: JS zuerst (mit altem Liquid verhält sich die Seite wie vorher)
        raw = dat[d][0]
        neu, st = unpatch(d, raw, ers)[0:2] if zurueck else patch(d, raw, ers)
        if zurueck:
            st = {"zurueck": "zurueck", "schon": "schon", "anker": "anker"}[st]
        print(f"  {d}: {st}")
        if st == "anker":
            print("KAUFLEISTE: nichts geschrieben — Anker/Marke nicht eindeutig")
            return 2
        g = [] if st == "schon" else (pruefungen(d, raw, neu) if not zurueck else [])
        if g:
            print("KAUFLEISTE: nichts geschrieben —", *g, sep="\n  ")
            return 2
        plan[d] = (raw, neu, st)
    if all(st == "schon" for _r, _n, st in plan.values()) or not scharf:
        if all(st == "schon" for _r, _n, st in plan.values()):
            print("schon so — nichts zu tun")
        else:
            print("TROCKEN — SCHARF=1 schreibt" + (" (zurück)" if zurueck else ""))
        for d, (raw, neu, _st) in plan.items():
            print(f"  {d}: md5 {dat[d][1][:8]} · {len(raw)} → {len(neu)} Zeichen")
        return 0
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} kaufleiste_0312", flush=True)
    os.makedirs(os.path.join(REPO, "theme_backup"), exist_ok=True)
    _, dat2 = lesen(gql, th, (LIQUID, JS))      # Lese-Schreib-Fenster schliessen
    for d in plan:
        if dat2[d][1] != dat[d][1]:
            print(f"KAUFLEISTE: {d} hat sich seit dem Lesen verändert (md5 {dat[d][1][:8]} → {dat2[d][1][:8]}) — nichts geschrieben, später wiederholen")
            return 4
    rc = 0
    for d, (raw, neu, st) in plan.items():
        if st == "schon":
            continue
        if not zurueck and not os.path.exists(sicherung(d)):
            open(sicherung(d), "w", encoding="utf-8").write(raw)
        schreiben(gql, th, d, neu)
        for versuch in range(6):       # Shopify liefert direkt nach dem Schreiben kurz noch den alten Text (03.12.2026 gemessen: Prüfsumme neu, Inhalt alt) → bis zu ~15 s warten
            time.sleep(2.5)
            _, nach = lesen(gql, th, (d,))
            inhalt, md5c = nach[d]
            ok = inhalt == neu
            if ok:
                break
        print(f"  {d}: {'✓ zurückgelesen' if ok else '✗ Rücklesen weicht ab — Sicherung ' + sicherung(d)} (md5 {dat[d][1][:8]} → {md5c[:8]}, {len(raw)} → {len(inhalt)} Zeichen)")
        if not ok:
            rc = 3
            break                      # die zweite Datei NICHT mehr anfassen
    print(f"FERTIG rc={rc} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main())
