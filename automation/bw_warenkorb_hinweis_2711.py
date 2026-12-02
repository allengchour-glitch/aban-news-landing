#!/usr/bin/env python3
"""bw_warenkorb_hinweis_2711.py — Black-Week-Hinweis im Warenkorb (27.11.2026, Betreiber «push für mehr einkäufe»).

ANLASS (Workflow mehr-einkaeufe-push): Rabatt «Black Week: 15 % ab CHF 80» seit 24.11. aktiv, asyncUsageCount 0;
snippets/cart-summary.liquid erwähnte die Aktion nicht. Neu unter dem Gratisversand-Hinweis (nur bis Mo 30.11.
22:59:59 UTC, Unix 1796079599, danach rendert der Block nichts mehr):
  - Rabatt angewendet  → «🖤 Black-Week-Rabatt 15 % ist aktiv»
  - Warenwert ≥ CHF 40 → «🖤 Noch CHF X bis 15 % Black-Week-Rabatt (automatisch, bis Mo 30.11.)»
  - darunter nichts (der Gratisversand-Hinweis bleibt allein).

  python3 automation/bw_warenkorb_hinweis_2711.py            # Trockenlauf
  SCHARF=1 python3 automation/bw_warenkorb_hinweis_2711.py   # Live holen, sichern, einfügen, zurücklesen
  python3 automation/bw_warenkorb_hinweis_2711.py --zurueck  # Trockenlauf des Rückbaus (Block entfernen, nur der markierte Teil)
  SCHARF=1 python3 automation/bw_warenkorb_hinweis_2711.py --zurueck   # Rückbau live (Sicherung, schreiben, zurücklesen)
  python3 automation/bw_warenkorb_hinweis_2711.py --selbsttest         # ohne Netz: Einfügen + Entfernen = Byte-Umkehr an der echten Sicherung

02.12.2026: der Block rendert seit 30.11. 22:59 UTC nichts mehr, hielt aber den Wächter `warenkorb_gratisversand.py --pruefen` täglich auf
«Hinweis-Text im Live-Snippet ≠ Soll» (Zeile 16 = dieser Block) und damit die Aufseher-Zeile ⚠️. Die frühere `--zurueck`-Zeile ließ die
Einrückung der Folgezeile verrutschen (`lstrip` → 6 statt 4 Leerzeichen vor `{%- endunless -%}`: der Wächter fände das Blockende nicht mehr) und
schrieb ohne SCHARF; jetzt exakte Umkehr (`ohne_block`) und beide Richtungen nur mit SCHARF=1.
"""
import os, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402
from main_theme import gid  # noqa: E402

DATEI = "snippets/cart-summary.liquid"
SICHERUNG = os.path.join(HIER, "..", "theme_backup", "snippets__cart-summary.liquid.vor-bw-hinweis-2711")
SICHERUNG_RUECKBAU = os.path.join(HIER, "..", "theme_backup", "snippets__cart-summary.liquid.vor-bw-rueckbau-0212")
ANKER = "(ab CHF 50 nach Rabatt)</span>\n        {%- endif -%}\n      </div>\n"
START, ENDE = "{%- comment -%} LUX-BW-HINWEIS-2711 {%- endcomment -%}", "{%- comment -%} /LUX-BW-HINWEIS-2711 {%- endcomment -%}"
BLOCK = (START + "\n"
         "      {%- assign lux_jetzt = 'now' | date: '%s' | plus: 0 -%}\n"
         "      {%- if lux_jetzt < 1796079599 -%}\n"
         "        {%- assign lux_bw_an = false -%}\n"
         "        {%- for d in cart.cart_level_discount_applications -%}{%- if d.title contains 'Black Week' -%}{%- assign lux_bw_an = true -%}{%- endif -%}{%- endfor -%}\n"
         "        {%- if lux_bw_an -%}\n"
         "          <div class=\"cart-totals__item cart-primary-typography\" style=\"font-size:0.92em;justify-content:center;text-align:center;\"><span>🖤 Black-Week-Rabatt 15 % ist aktiv</span></div>\n"
         "        {%- elsif cart.items_subtotal_price >= 4000 -%}\n"
         "          {%- assign lux_bw_rest = 8000 | minus: cart.items_subtotal_price -%}\n"
         "          <div class=\"cart-totals__item cart-primary-typography\" style=\"font-size:0.92em;justify-content:center;text-align:center;\"><span>🖤 Noch <strong>{{ lux_bw_rest | money }}</strong> bis 15 % Black-Week-Rabatt (automatisch, bis Mo 30.11.)</span></div>\n"
         "        {%- endif -%}\n"
         "      {%- endif -%}\n"
         "      " + ENDE + "\n")


def einfuegen_text(raw):
    """Rein: raw mit dem Block hinter dem Anker (genau 1 Anker), sonst None."""
    return raw.replace(ANKER, ANKER + "      " + BLOCK, 1) if raw.count(ANKER) == 1 else None


def ohne_block(raw):
    """Rein: raw ohne den markierten Block — die EXAKTE Umkehr von einfuegen_text (ganze Zeilen von START bis ENDE samt Einrückung).
    None, wenn die Marken nicht genau 1× vorkommen."""
    if raw.count(START) != 1 or raw.count(ENDE) != 1:
        return None
    a = raw.rfind("\n", 0, raw.index(START)) + 1          # Zeilenanfang der START-Zeile
    e = raw.index(ENDE) + len(ENDE)
    e = raw.index("\n", e) + 1 if "\n" in raw[e:] else len(raw)   # bis einschliesslich Zeilenende der ENDE-Zeile
    return raw[:a] + raw[e:]


def selbsttest():
    sich = os.path.join(HIER, "..", "theme_backup", "snippets__cart-summary.liquid.vor-bw-hinweis-2711")
    raw0 = open(sich, encoding="utf-8").read()
    mit = einfuegen_text(raw0)
    erg = [
        ("Sicherung (Stand vor dem Einfügen) enthält den Block nicht", START not in raw0),
        ("Einfügen setzt den Block genau 1×", mit is not None and mit.count(START) == 1 and mit.count(ENDE) == 1),
        ("Entfernen ist die Byte-genaue Umkehr des Einfügens", ohne_block(mit) == raw0),
        ("Entfernen lässt «    {%- endunless -%}» mit 4 Leerzeichen stehen", "\n    {%- endunless -%}\n" in ohne_block(mit)),
        ("Marke doppelt → None (nicht raten)", ohne_block(mit + mit[mit.index(START):mit.index(ENDE) + len(ENDE)]) is None),
        ("Marke fehlt → None", ohne_block(raw0) is None),
        ("Anker fehlt → Einfügen None", einfuegen_text("nichts") is None),
        ("Block ohne Zeilenende am Dateiende wird sauber entfernt", ohne_block("x\n  " + START + "\n  " + ENDE) == "x\n"),
    ]
    ok = 0
    for name, gut in erg:
        ok += bool(gut)
        print(f"  {'ok ' if gut else 'FEHLER'} {name}")
    print(f"SELBSTTEST {'OK' if ok == len(erg) else 'FEHLER'}: {ok}/{len(erg)}")
    return ok == len(erg)


def lesen(th):
    n = gql('query($i:ID!){theme(id:$i){files(filenames:["%s"]){nodes{checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}' % DATEI,
            {"i": th})["theme"]["files"]["nodes"][0]
    return n["body"]["content"], n["checksumMd5"]


def schreiben(th, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": DATEI, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors: {r['userErrors']}")


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    unbekannt = [a for a in sys.argv[1:] if a not in ("--zurueck",)]
    if unbekannt:    # nie still live arbeiten (Lehre 5)
        print(f"unbekannter Schalter {unbekannt} — erlaubt: --zurueck, --selbsttest", file=sys.stderr)
        return 2
    th = gid()
    raw, md5 = lesen(th)
    zurueck = "--zurueck" in sys.argv
    if zurueck:
        if START not in raw:
            print("Block nicht drin"); return 0
        neu = ohne_block(raw)
        if neu is None:
            raise SystemExit(f"Marken nicht eindeutig ({raw.count(START)}× START, {raw.count(ENDE)}× ENDE) — nicht raten")
    else:
        if START in raw:
            print("schon drin"); return 0
        if raw.count(ANKER) != 1:
            raise SystemExit(f"Anker {raw.count(ANKER)}× (erwartet 1)")
        neu = einfuegen_text(raw)
    print(("ENTFERNE" if zurueck else "FÜGE EIN") + f" ({len(raw)} → {len(neu)} Zeichen, md5 {md5})")
    if os.environ.get("SCHARF") != "1":
        print("TROCKEN — SCHARF=1 schreibt"); return 0
    if zurueck:
        open(SICHERUNG_RUECKBAU, "w", encoding="utf-8").write(raw)
    else:
        open(SICHERUNG, "w", encoding="utf-8").write(raw)
    schreiben(th, neu)
    for _ in range(5):
        time.sleep(3)
        raw2, md5_2 = lesen(th)
        ok = (START in raw2) != zurueck
        if ok:
            break
    print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"md5 {md5} → {md5_2}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
