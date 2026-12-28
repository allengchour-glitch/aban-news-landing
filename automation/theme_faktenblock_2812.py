#!/usr/bin/env python3
"""theme_faktenblock_2812.py — Produktseite: Faktenblock mit Tabelle nicht mehr verschlucken, Versandgewicht richtig nennen (28.12.2026).

BEFUND (gemessen 28.12. am Nachbau über 67'268 aktive Artikel und an der ausgelieferten Seite):
 1. Der Baustein «lux_beschreibung» schneidet <div class="ls-produktdetails"> aus dem Text, «lux_spezifikationen» zeigt daraus nur Listenzeilen mit fettem Stichwort.
    72 Artikel tragen darin eine Tabelle «Technische Daten», dazu «Lieferumfang» und «Gut zu wissen»: Kundinnen sahen nichts davon.
    Ausserdem kannte nur product.json die Ausnahme für «Deine Vorteile» (LX-VORTEILE-2612), die zwei Schwester-Vorlagen nicht.
 2. Fehlt im Text eine Gewichtszeile, zeigt «lux_spezifikationen» das Gewicht der Ausführung als «Gewicht». Das ist das Versandgewicht mit Verpackung (Tablett 17 × 9 cm: «380 g»).
REGEL: Steht im Rahmen eine Tabelle oder die Liste «Deine Vorteile», wird der Rahmen neutral (<div>): alles bleibt im Text. Die Ersatzzeile heisst «Gewicht mit Verpackung».

  python3 automation/theme_faktenblock_2812.py               # Probelauf (liest live, zeigt die Änderungen)
  SCHARF=1 python3 automation/theme_faktenblock_2812.py      # Sicherung nach theme_backup/, schreiben, zurücklesen
  SCHARF=1 python3 automation/theme_faktenblock_2812.py --zurueck   # nur wo live noch unser Stand steht
"""
import difflib
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
VORLAGEN = ("templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json")
BEDINGUNG = "lx_innen contains 'Vorteile</h3>' or lx_innen contains '<table'"
TEXT_ALT = "  assign d = product.description\n"
TEXT_NEU = TEXT_ALT + """  comment
    LX-VORTEILE-2612 / LX-TABELLE-2812: Steht im Rahmen «ls-produktdetails» die Liste «Deine Vorteile» oder eine Tabelle, ist es Text und keine Faktenliste: Rahmen neutral machen, sonst verschwindet sie.
  endcomment
  if d contains '<div class="ls-produktdetails">'
    assign lx_innen = d | split: '<div class="ls-produktdetails">' | last | split: '</div>' | first
    if """ + BEDINGUNG + """
      assign d = d | replace: '<div class="ls-produktdetails">', '<div>'
    endif
  endif
"""
SPEZ_ALT = "{%- assign d = product.description -%}\n"
SPEZ_NEU = SPEZ_ALT + ("{%- if d contains '<div class=\"ls-produktdetails\">' -%}{%- assign lx_innen = d | split: '<div class=\"ls-produktdetails\">' | last | split: '</div>' | first -%}"
                       "{%- if " + BEDINGUNG + " -%}{%- assign d = d | replace: '<div class=\"ls-produktdetails\">', '<div>' -%}{%- endif -%}{%- endif -%}\n")
GEW_ALT = "{%- if v.weight > 0 and hat_gewicht == false -%}<tr><th>Gewicht</th>"
GEW_NEU = "{%- if v.weight > 0 and hat_gewicht == false -%}<tr><th>Gewicht mit Verpackung</th>"
FR_ALT = "| replace: '<tr><th>Gewicht</th>', '<tr><th>Poids</th>' "
FR_NEU = FR_ALT + "| replace: '<tr><th>Gewicht mit Verpackung</th>', '<tr><th>Poids avec emballage</th>' "
VORTEILE_TEXT = re.compile(r"  comment\n    LX-VORTEILE-2612.*?endcomment\n  if d contains '<div class=\"ls-produktdetails\">'\n.*?\n    endif\n  endif\n", re.S)
VORTEILE_SPEZ = re.compile(r"\{%- if d contains '<div class=\"ls-produktdetails\">' -%\}\{%- assign lx_innen.*?\{%- endif -%\}\{%- endif -%\}\n", re.S)


def einmal(t, alt, neu, name):
    if t.count(alt) != 1:
        raise ValueError(f"{name}: Anker {t.count(alt)}-mal gefunden")
    return t.replace(alt, neu)


def text_neu(t):
    """Baustein lux_beschreibung → neue Fassung; schon umgestellt → unverändert."""
    if BEDINGUNG in t:
        return t
    return einmal(VORTEILE_TEXT.sub("", t), TEXT_ALT, TEXT_NEU, "Beschreibung")


def spez_neu(t):
    if BEDINGUNG not in t:
        t = einmal(VORTEILE_SPEZ.sub("", t), SPEZ_ALT, SPEZ_NEU, "Spezifikationen")
    if GEW_NEU not in t:
        t = einmal(einmal(t, GEW_ALT, GEW_NEU, "Gewicht"), FR_ALT, FR_NEU, "Gewicht FR")
    return t


def bloecke(roh):
    d = json.loads(re.sub(r"^\s*/\*.*?\*/", "", roh, flags=re.S))
    return d, d["sections"]["main"]["blocks"]["product-details"]["blocks"]


def datei_neu(roh):
    """Nur die zwei Zeichenketten im Rohtext tauschen, damit der Rest der Datei bytegleich bleibt."""
    d, b = bloecke(roh)
    for name, f in (("lux_beschreibung", text_neu), ("lux_spezifikationen", spez_neu)):
        alt = b[name]["settings"]["custom_liquid"]
        neu = f(alt)
        if neu == alt:
            continue
        for kod in (lambda s: json.dumps(s, ensure_ascii=False).replace("/", "\\/"), lambda s: json.dumps(s, ensure_ascii=False), lambda s: json.dumps(s).replace("/", "\\/"), json.dumps):
            if roh.count(kod(alt)) == 1:
                roh = roh.replace(kod(alt), kod(neu))
                break
        else:
            raise ValueError(name + ": Zeichenkette im Rohtext nicht eindeutig gefunden")
        b[name]["settings"]["custom_liquid"] = neu
    if bloecke(roh)[0] != d:
        raise ValueError("Datei weicht nach dem Tausch an anderer Stelle ab")
    return roh


def main(argv):
    from kaufwille_zeile import gql
    scharf, zurueck = os.environ.get("SCHARF") == "1", "--zurueck" in argv
    tid = gql('{themes(first:1,roles:[MAIN]){nodes{id name}}}')["themes"]["nodes"][0]
    lies = lambda: {f["filename"]: f["body"]["content"] for f in gql(
        "query($t:ID!,$f:[String!]){theme(id:$t){files(filenames:$f,first:5){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}", {"t": tid["id"], "f": list(VORLAGEN)})["theme"]["files"]["nodes"]}
    live, plan = lies(), {}
    print("Theme:", tid["name"])
    for v in VORLAGEN:
        sich = os.path.join(REPO, "theme_backup", v.replace("/", "__") + ".vor-faktenblock-2812")
        if zurueck:
            alt = open(sich, encoding="utf-8").read()
            if datei_neu(alt) != live[v]:
                print("  ", v, "live anders als unser Stand → nicht angefasst"); continue
            plan[v] = alt
        else:
            neu = datei_neu(live[v])
            if neu != live[v]:
                plan[v] = neu
                if scharf:
                    open(sich, "w", encoding="utf-8").write(live[v])
        if v in plan:
            for k in ("lux_beschreibung", "lux_spezifikationen"):
                a, b = (bloecke(x)[1][k]["settings"]["custom_liquid"].splitlines() for x in (live[v], plan[v]))
                print(f"  {v} · {k}"); print("\n".join("    " + z[:170] for z in difflib.unified_diff(a, b, lineterm="", n=0) if not z.startswith(("---", "+++", "@@"))))
    if not plan:
        print("FAKTENBLOCK: nichts zu tun"); return 0
    if not scharf:
        print(f"FAKTENBLOCK: {len(plan)} Vorlagen offen (Probelauf)"); return 0
    if lies() != live:
        print("⚠️ Theme wurde inzwischen geändert → nichts geschrieben"); return 2
    r = gql("mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}",
            {"t": tid["id"], "f": [{"filename": v, "body": {"type": "TEXT", "value": plan[v]}} for v in plan]})["themeFilesUpsert"]
    if r["userErrors"]:
        print("⚠️", r["userErrors"]); return 2
    for _ in range(6):
        time.sleep(5)
        jetzt = lies()
        if all(bloecke(jetzt[v])[0] == bloecke(plan[v])[0] for v in plan):
            print(f"FAKTENBLOCK: {len(plan)} Vorlagen geschrieben und zurückgelesen · md5", {k: hashlib.md5(bloecke(jetzt[VORLAGEN[0]])[1][k]["settings"]["custom_liquid"].encode()).hexdigest() for k in ("lux_beschreibung", "lux_spezifikationen")})
            return 0
    print("⚠️ Rücklesen weicht ab"); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
