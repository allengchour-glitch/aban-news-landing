#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gratisversand_mr_0312.py — «noch CHF X bis zum Gratisversand» wieder mit dem ECHTEN Fehlbetrag rechnen (02.12.2026, Betreiber «hyptnotisiere bis zum kauf»).

BEFUND (GEMESSEN 02.12.2026, Skeptiker-Plan wf_088eb269-f3b, Punkt kk1; Admin-API selbst nachgeprüft 02.12. 23:00 UTC):
  Der Versandbalken (layout/theme.liquid) und der Hinweis in der Warenkorb-Zusammenfassung (snippets/cart-summary.liquid) rechneten «noch X» mit 55.56 (= 50 / 0.9)
  Warenwert VOR Rabatt, weil «2+ Artikel -10 %» auf alles galt. Dieser Rabatt ist seit 27.10.2026 abgelaufen. Heute gibt es nur drei automatische Mengenrabatte, alle an
  Sammlungen mit Tag gebunden: mengenrabatt-a (4'946 Produkte: ab 2 Stück 5 %, ab 3 Stück 10 %) und mengenrabatt-b (1'914 Produkte: ab 3 Stück 5 %).
  Folge: 1× Mini-Projektor CHF 41.90 zeigte «noch CHF 13.66» (Balken 84 %), der echte Fehlbetrag ist CHF 8.10 — eine falsche Aussage zu Ungunsten der Kundschaft.

FIX (drei Dateien, je eine Stelle bzw. vier; Rückweg `--zurueck` oder theme_backup/*.vor-mr-0312):
  * templates/cart.lux-chlager.liquid  → die JSON-Ansicht /cart?view=lux-chlager liefert zusätzlich "kein_mr" (true = keine Ware mit mengenrabatt-a/-b im Korb)
  * snippets/cart-summary.liquid        → Merkmal data-lux-kein-mr="1" am Hinweis; ohne Mengenrabatt-Ware «noch X» = 5000 − Betrag nach Rabatt (sonst die alte, sichere Rechnung)
  * layout/theme.liquid (Balken-Skript) → dieselbe Regel (cart.kein_mr, Rückfall: Merkmal im DOM)
  Körbe MIT Mengenrabatt-Ware rechnen unverändert (Rizinus-Wickel u. a.): die alte Rechnung überschätzt dort «noch X» höchstens, verspricht nie zu früh gratis.
  Die Wächter warenkorb_einig.py (JS_NEU) und warenkorb_gratisversand.py (BLOCK) tragen denselben Soll-Text (LX-MR-0312) — erst die Soll-Texte, dann das Theme.

  python3 automation/gratisversand_mr_0312.py              # Trockenlauf (zeigt, was geändert würde)
  SCHARF=1 python3 automation/gratisversand_mr_0312.py     # sichern (theme_backup/), je Datei schreiben, zurücklesen (idempotent)
  SCHARF=1 python3 automation/gratisversand_mr_0312.py --zurueck
  python3 automation/gratisversand_mr_0312.py --pruefen    # eine Zeile «GRATISVERSAND-MR: …» (nur lesen)
  python3 automation/gratisversand_mr_0312.py --selbsttest # ohne Netz

FAIL-CLOSED: kein Schreiben, wenn das Theme nicht MAIN ist, ein Anker nicht genau einmal vorkommt, `node --check` am Balken-Skript scheitert, die Liquid-Tags nicht
ausgeglichen bleiben oder sich eine Datei seit dem Lesen verändert hat (md5; Exit 4). Geschrieben wird je Datei einzeln, zuerst die Lieferanten des Merkmals
(Vorlage, Zusammenfassung), zuletzt das Skript.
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

MARKE = "LX-MR-0312"
THEME = "layout/theme.liquid"
CHLAGER = "templates/cart.lux-chlager.liquid"
SUMMARY = "snippets/cart-summary.liquid"
DATEIEN = (CHLAGER, SUMMARY, THEME)          # Schreibreihenfolge

# ── layout/theme.liquid (Balken-Skript) ─────────────────────────────────────────────────────────────────────────────────────────────
T_ALT = "var gratis=chl||tot>=5000, rest=gratis?0:Math.max(5556-sub, Math.floor(((5000-tot)*10+8)/9));"
T_NEU = ("var keinMr=(cart.kein_mr===true)||(cart.kein_mr===undefined&&!!document.querySelector('.lux-gratisversand[data-lux-kein-mr=\"1\"]')); "
         "/* LX-MR-0312: seit 27.10.2026 gibt es Mengenrabatt nur noch auf Ware mit Tag mengenrabatt-a/-b; ohne solche Ware zaehlt der Warenwert 1:1 */\n"
         "    var gratis=chl||tot>=5000, rest=gratis?0:(keinMr?Math.max(0,5000-tot):Math.max(5556-sub, Math.floor(((5000-tot)*10+8)/9)));")

# ── templates/cart.lux-chlager.liquid (JSON-Ansicht) ────────────────────────────────────────────────────────────────────────────────
C_ALT = ('{"item_count":{{ cart.item_count | json }},"items_subtotal_price":{{ cart.items_subtotal_price | json }},"total_price":{{ cart.total_price | json }},'
         '"alle_chlager":{{ lux_alle | json }}}')
C_NEU = ("{%- assign lux_kein = true -%}{%- for lux_mi in cart.items -%}{%- if lux_mi.product.tags contains 'mengenrabatt-a' or lux_mi.product.tags contains 'mengenrabatt-b' -%}"
         "{%- assign lux_kein = false -%}{%- break -%}{%- endif -%}{%- endfor -%}\n"
         '{"item_count":{{ cart.item_count | json }},"items_subtotal_price":{{ cart.items_subtotal_price | json }},"total_price":{{ cart.total_price | json }},'
         '"alle_chlager":{{ lux_alle | json }},"kein_mr":{{ lux_kein | json }}}')

# ── snippets/cart-summary.liquid (Hinweis) — vier Stellen ───────────────────────────────────────────────────────────────────────────
S_PAARE = (
    ("      {%- assign lux_alle_chlager = true -%}",
     "      {%- assign lux_kein_mr = true -%}{%- for lux_mi in cart.items -%}{%- if lux_mi.product.tags contains 'mengenrabatt-a' or lux_mi.product.tags contains 'mengenrabatt-b' -%}"
     "{%- assign lux_kein_mr = false -%}{%- break -%}{%- endif -%}{%- endfor -%}\n"
     "      {%- assign lux_alle_chlager = true -%}"),
    ('role="status"{% if lux_alle_chlager %} data-lux-alle-chlager="1"{% endif %} style="font-size:0.92em;',
     'role="status"{% if lux_alle_chlager %} data-lux-alle-chlager="1"{% endif %}{% if lux_kein_mr %} data-lux-kein-mr="1"{% endif %} style="font-size:0.92em;'),
    ("          {%- assign lux_gv_rest = 5556 | minus: cart.items_subtotal_price -%}",
     "          {%- if lux_kein_mr -%}{%- assign lux_gv_rest = 5000 | minus: cart.total_price -%}{%- else -%}\n"
     "          {%- assign lux_gv_rest = 5556 | minus: cart.items_subtotal_price -%}"),
    ("          {%- if lux_gv_rest2 > lux_gv_rest -%}{%- assign lux_gv_rest = lux_gv_rest2 -%}{%- endif -%}",
     "          {%- if lux_gv_rest2 > lux_gv_rest -%}{%- assign lux_gv_rest = lux_gv_rest2 -%}{%- endif -%}{%- endif -%}"),
)

BILANZ = (("if", "endif"), ("unless", "endunless"), ("for", "endfor"), ("capture", "endcapture"), ("comment", "endcomment"), ("case", "endcase"))


def sicherung(name):
    return os.path.join(REPO, "theme_backup", name.replace("/", "__") + ".vor-mr-0312")


def bilanz(t):
    """Netto offene Liquid-Blöcke je Sorte (Anzahl open − Anzahl close)."""
    return {o: len(re.findall(r"\{%-?\s*" + o + r"\b", t)) - len(re.findall(r"\{%-?\s*" + c + r"\b", t)) for o, c in BILANZ}


def paare(name):
    if name == THEME:
        return ((T_ALT, T_NEU),)
    if name == CHLAGER:
        return ((C_ALT, C_NEU),)
    return S_PAARE


def patch(name, raw):
    """(neuer Text, Status) — Status «schon» (alle neuen Stücke stehen), «neu», «anker» (ein alter Anker nicht genau 1×)."""
    t, stati = raw, []
    for alt, neu in paare(name):
        if neu in t:                      # neu enthält bei Paaren 1 und 4 den alten Anker → zuerst auf «schon» prüfen
            stati.append("schon")
        elif t.count(alt) == 1:
            t = t.replace(alt, neu, 1)
            stati.append("neu")
        else:
            stati.append("anker")
    if "anker" in stati:
        return raw, "anker"
    return t, ("schon" if all(x == "schon" for x in stati) else "neu")


def unpatch(name, raw):
    t, stati = raw, []
    for alt, neu in reversed(paare(name)):
        if t.count(neu) == 1:
            t = t.replace(neu, alt, 1)
            stati.append("zurueck")
        elif neu not in t:
            stati.append("schon")         # dieses Stück ist schon weg
        else:
            stati.append("anker")
    if "anker" in stati:
        return raw, "anker"
    return t, ("schon" if all(x == "schon" for x in stati) else "zurueck")


def balken_skript(t):
    m = re.search(r"<script>\s*\(function\(\)\{\s*var SCHWELLE=5000.*?</script>", t, re.S)
    return m.group(0)[len("<script>"):-len("</script>")] if m else None


def node_ok(code):
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(code)
        p = f.name
    try:
        r = subprocess.run(["/opt/node22/bin/node", "--check", p], capture_output=True, text=True, timeout=30)
        return r.returncode == 0, r.stderr[:300]
    finally:
        os.unlink(p)


def pruefungen(name, alt, neu):
    """Rein: Gründe, warum die Änderung NICHT geschrieben werden darf (leer = in Ordnung)."""
    g = []
    if bilanz(alt) != bilanz(neu):
        g.append(f"Liquid-Tags nicht ausgeglichen {bilanz(alt)} → {bilanz(neu)}")
    if name == THEME:
        s_alt, s_neu = balken_skript(alt), balken_skript(neu)
        if s_neu is None:
            g.append("Balken-Skript nicht gefunden")
        else:
            ok, fehler = node_ok(s_neu)
            if not ok:
                g.append(f"node --check am Balken-Skript: {fehler}")
    return g


def lesen(gql, th):
    r = gql('query($i:ID!,$f:[String!]!){theme(id:$i){role files(filenames:$f,first:10){nodes{filename checksumMd5 '
            'body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "f": list(DATEIEN)})["theme"]
    return r["role"], {n["filename"]: (n["body"]["content"], n["checksumMd5"]) for n in r["files"]["nodes"]}


def schreiben(gql, th, name, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files)"
            "{upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{name}: userErrors {r['userErrors']}")


def zeile(texte):
    stand = {n: (MARKE in texte[n][0] if n == THEME else patch(n, texte[n][0])[1] == "schon") for n in DATEIEN if n in texte}
    if len(stand) < len(DATEIEN):
        return "GRATISVERSAND-MR: unklar (Datei nicht lesbar)"
    return ("GRATISVERSAND-MR: ✓ «noch X» ohne Mengenrabatt-Ware = echter Fehlbetrag (3/3 Stellen, LX-MR-0312)" if all(stand.values())
            else f"GRATISVERSAND-MR: ⚠️ Stellen fehlen/abweichend: {[n for n, ok in stand.items() if not ok]}")


def selbsttest():
    f = []
    # 1) Rundlauf an synthetischen Dateien
    theme = ("<script>(function(){var SCHWELLE=5000, VERSAND=700;\n  function x(cart){\n    var sub=1,tot=2,chl=false;\n    " + T_ALT + "\n    var end=1;}\n})();</script>\n")
    chl = "{%- layout none -%}\n{%- assign lux_alle = true -%}\n" + C_ALT + "\n"
    summ = ("{%- unless cart == empty -%}\n" + S_PAARE[0][0] + "\n  <div role=\"status\"" + "{% if lux_alle_chlager %} data-lux-alle-chlager=\"1\"{% endif %} style=\"font-size:0.92em;\">\n"
            "{%- if lux_alle_chlager -%}A{%- else -%}\n" + S_PAARE[2][0] + "\n          {%- assign lux_gv_rest2 = 5000 | minus: cart.total_price | times: 10 | plus: 8 | divided_by: 9 -%}\n"
            + S_PAARE[3][0] + "\n{%- endif -%}\n</div>{%- endunless -%}\n")
    for name, raw in ((THEME, theme), (CHLAGER, chl), (SUMMARY, summ)):
        n1, st = patch(name, raw)
        if st != "neu" or n1 == raw:
            f.append(f"{name}: patch {st}")
            continue
        if patch(name, n1) != (n1, "schon"):
            f.append(f"{name}: nicht idempotent")
        r1, st2 = unpatch(name, n1)
        if st2 != "zurueck" or r1 != raw:
            f.append(f"{name}: Rückbau ergibt nicht den Ausgangstext ({st2})")
        if unpatch(name, raw)[1] != "schon":
            f.append(f"{name}: unpatch am Ausgangstext")
        if bilanz(raw) != bilanz(n1):
            f.append(f"{name}: Bilanz {bilanz(raw)} → {bilanz(n1)}")
        if patch(name, raw + raw)[1] != "anker":
            f.append(f"{name}: doppelter Anker nicht erkannt")
    s_neu = balken_skript(patch(THEME, theme)[0])
    if not s_neu or not node_ok(s_neu)[0]:
        f.append("Balken-Skript nach Patch nicht lesbar")
    if node_ok("var a=;")[0]:
        f.append("node --check erkennt Fehler nicht")
    # 2) Soll-Texte der Wächter tragen dieselben Stücke
    try:
        import warenkorb_einig as w
        import warenkorb_gratisversand as wg
        for zeile_ in T_NEU.splitlines():
            if zeile_.strip() not in [z.strip() for z in w.JS_NEU.splitlines()]:
                f.append(f"JS_NEU (warenkorb_einig) ohne Zeile: {zeile_[:60]}…")
        blk = wg.BLOCK
        for alt, neu in S_PAARE:
            for zeile_ in neu.splitlines():
                if zeile_.strip() and zeile_.strip() not in [z.strip() for z in blk.splitlines()] and zeile_.strip() not in blk:
                    f.append(f"BLOCK (warenkorb_gratisversand) ohne Stück: {zeile_.strip()[:60]}…")
    except Exception as e:  # noqa: BLE001
        f.append(f"Wächter-Import: {e}")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print("Selbsttest OK")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    from main_theme import gid
    scharf = os.environ.get("SCHARF") == "1"
    zurueck = "--zurueck" in sys.argv
    th = gid()
    rolle, texte = lesen(gql, th)
    if rolle != "MAIN":
        print(f"GRATISVERSAND-MR: Theme nicht MAIN ({rolle}) — nichts geändert")
        return 2
    fehlt = [n for n in DATEIEN if n not in texte]
    if fehlt:
        print(f"GRATISVERSAND-MR: Datei(en) nicht lesbar: {fehlt}")
        return 2
    if "--pruefen" in sys.argv:
        print(zeile(texte))
        return 0
    plan, gruende = {}, []
    for n in DATEIEN:
        neu, st = (unpatch if zurueck else patch)(n, texte[n][0])
        plan[n] = (neu, st)
        print(f"  {n}: {st}")
        if st == "anker":
            gruende.append(f"{n}: Anker nicht genau einmal")
        elif st not in ("schon",):
            gruende += [f"{n}: {g}" for g in pruefungen(n, texte[n][0], neu)]
    if gruende:
        print("GRATISVERSAND-MR: nichts geschrieben —", *gruende, sep="\n  ")
        return 2
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt" + (" (zurück)" if zurueck else ""))
        return 0
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} gratisversand_mr_0312", flush=True)
    os.makedirs(os.path.join(REPO, "theme_backup"), exist_ok=True)
    _, aktuell = lesen(gql, th)      # Lese-Schreib-Fenster schliessen
    for n, (neu, st) in plan.items():
        if st != "schon" and aktuell[n][1] != texte[n][1]:
            print(f"GRATISVERSAND-MR: {n} hat sich seit dem Lesen verändert (md5 {texte[n][1][:8]} → {aktuell[n][1][:8]}) — nichts geschrieben, später wiederholen")
            return 4
    for n in DATEIEN:
        neu, st = plan[n]
        if st == "schon":
            continue
        if not zurueck and not os.path.exists(sicherung(n)):
            open(sicherung(n), "w", encoding="utf-8").write(texte[n][0])
        schreiben(gql, th, n, neu)
        _, nach1 = lesen(gql, th)
        ok1 = nach1[n][0] == neu
        print(f"  geschrieben {n}: {'✓ zurückgelesen' if ok1 else '✗ Rücklesen weicht ab — Sicherung ' + sicherung(n)} (md5 {texte[n][1][:8]} → {nach1[n][1][:8]})", flush=True)
        if not ok1:
            return 3
    _, nach = lesen(gql, th)
    ok = all(nach[n][0] == plan[n][0] for n in DATEIEN)
    print(f"GRATISVERSAND-MR: {'✓ geschrieben und zurückgelesen' if ok else '✗ Rücklesen weicht ab — Sicherung theme_backup/*.vor-mr-0312'}")
    print(f"FERTIG rc={0 if ok else 3} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
