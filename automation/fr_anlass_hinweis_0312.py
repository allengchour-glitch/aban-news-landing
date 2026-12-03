#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_anlass_hinweis_0312.py — der gelbe Kasten «Lieferung vor Weihnachten nicht garantiert» erscheint auf /fr auf Französisch (03.12.2026, Top-Landeseiten-QA, Bündel B11, Teil 2 der Nachprüfung).

BEFUND: Der Block `lux_anlass_hinweis` (templates/product*.json, Marke LUX-ANLASS-HINWEIS) sagt auf Produktseiten mit Weihnachts-Tag in einer gelben Box: «Lieferung vor Weihnachten (Do, 24. Dez.) nicht garantiert – Direktversand aus Asien.»
samt Link «Am schnellsten: Spielzeug ab Schweizer Lager» und «Oder die Geschenkkarte». Auf /fr stand das auf Deutsch — direkt neben dem französischen Lieferfenster im grünen Kasten. Eine Französin, die den deutschen Vorbehalt nicht liest,
sieht nur «livraison estimée du 17 déc. au 4 janv.» (ehrlichkeitsrelevant; FR = 13 % der Bestellungen seit 01.10., 4 von 31). Der Kasten läuft am 24.12. von selbst aus (Zeitfenster im Metafeld `luxe.anlass_hinweis`).

WAS ES TUT: in den DREI Produktvorlagen (`product.json`, `product.lxszene.json`, `product.viele-varianten.json`) wird die Liquid-Einstellung des Blocks `lux_anlass_hinweis` 1:1 in ein `capture` gefasst; auf /fr ersetzt eine Kette von `replace`-Filtern
die sichtbaren Wortgruppen, auf allen anderen Sprachen wird die Erfassung unverändert ausgegeben (Muster LX-FR-0911 — die deutschen Zeilen werden NICHT umgeschrieben, deshalb bleiben die Wächter `anlass_lieferzeit_wache.py`
(sucht Marke + Metafeld-Zugriff) und die Einbau-Skripte unberührt). Die deutsche Ausgabe ist Byte für Byte die alte (Ruby-Liquid-Test an den echten Live-Blöcken). Keine neue Zusage und kein neues Datum: «non garantie» bleibt «non garantie»,
«Kommt erst nach» wird «Arrive seulement après». Links bekommen auf /fr den Präfix /fr/. Unbekannte Linktexte (künftige Wächter-Einträge) bleiben deutsch, bis sie in die Kette aufgenommen werden.
Fail-closed: genau eine Fundstelle je Datei, alle drei Dateien werden gelesen, bevor eine geschrieben wird, md5-Fenster je Datei, Rücklesen. Rückweg: `--zurueck` oder `theme_backup/templates__product*.json.vor-fr-anlass-0312`.

  python3 automation/fr_anlass_hinweis_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/fr_anlass_hinweis_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/fr_anlass_hinweis_0312.py --zurueck
  python3 automation/fr_anlass_hinweis_0312.py --pruefen     # eine Zeile «FR-ANLASS-HINWEIS: …» (nur lesen)
  python3 automation/fr_anlass_hinweis_0312.py --selbsttest  # ohne Netz
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-FR-ANLASS-0312"
BLOCK_MARKE = "LUX-ANLASS-HINWEIS"
DATEIEN = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]

KETTE = [
    ("<strong>Lieferung vor Weihnachten (", "<strong>Livraison avant Noël ("),
    ("<strong>Kommt erst nach Weihnachten (", "<strong>Arrive seulement après Noël ("),
    (") nicht garantiert</strong> &ndash; Direktversand aus Asien.", ") non garantie</strong> &ndash; expédition directe depuis l’Asie."),
    (") an</strong> &ndash; Direktversand aus Asien.", ")</strong> &ndash; expédition directe depuis l’Asie."),
    ("(Mo, ", "(lun. "), ("(Di, ", "(mar. "), ("(Mi, ", "(mer. "), ("(Do, ", "(jeu. "), ("(Fr, ", "(ven. "), ("(Sa, ", "(sam. "), ("(So, ", "(dim. "),
    (". Dez.)", " déc.)"), (". Nov.)", " nov.)"),
    ("Am schnellsten: ", "Le plus rapide : "),
    ("Rechtzeitig vor Weihnachten: ", "À temps pour Noël : "),
    ("Taschen &amp; Halsketten ab Schweizer Lager", "Sacs &amp; colliers depuis l’entrepôt suisse"),
    ("Spielzeug ab Schweizer Lager", "Jouets depuis l’entrepôt suisse"),
    ("das genaue Lieferdatum zeigt die Kasse", "la date de livraison exacte s’affiche à la caisse"),
    # Zeile «bestellt bis Di, 15. Dez.» (nur wenn das Metafeld `mit_datum` setzt = erste Fortura-Zustellung belegt)
    ("bestellt bis Mo, ", "commandez avant le lun. "), ("bestellt bis Di, ", "commandez avant le mar. "), ("bestellt bis Mi, ", "commandez avant le mer. "), ("bestellt bis Do, ", "commandez avant le jeu. "),
    ("bestellt bis Fr, ", "commandez avant le ven. "), ("bestellt bis Sa, ", "commandez avant le sam. "), ("bestellt bis So, ", "commandez avant le dim. "),
    (". Dez.</span>", " déc.</span>"), (". Nov.</span>", " nov.</span>"),
    ("Oder die Geschenkkarte &ndash; kommt sofort per E-Mail &rarr;", "Ou la carte cadeau &ndash; envoyée aussitôt par e-mail &rarr;"),
    ('href="/products/luxestyle-gutschein"', 'href="/fr/products/luxestyle-gutschein"'),
    ('href="/collections/', 'href="/fr/collections/'),
]


def _lq(x):
    return "'" + x + "'" if '"' in x else '"' + x + '"'


KETTE_LIQUID = "".join(f" | replace: {_lq(a)}, {_lq(b)}" for a, b in KETTE)
KOPF = "{%- comment -%} " + MARKER + " (03.12.2026, Landeseiten-QA B11): auf /fr die sichtbaren Wortgruppen französisch, sonst die Erfassung unverändert; die deutschen Zeilen darunter bleiben unangetastet. {%- endcomment -%}{%- capture lx_fr_anlass -%}"
FUSS = "{%- endcapture -%}{%- if request.locale.iso_code == 'fr' -%}{{ lx_fr_anlass" + KETTE_LIQUID + " }}{%- else -%}{{ lx_fr_anlass }}{%- endif -%}"


def umhuellen(alt):
    return KOPF + alt + FUSS


def entumhuellen(neu):
    if not (neu.startswith(KOPF) and neu.endswith(FUSS)):
        raise ValueError("Umhüllung nicht genau in der erwarteten Form — Rückweg abgebrochen")
    return neu[len(KOPF):-len(FUSS)]


def json_teil(raw):
    """Shopify-JSON-Vorlagen beginnen oft mit einem /* … */-Kopf (automatisch erzeugt) — vor dem Parsen abziehen."""
    return json.loads(re.sub(r"^\s*(?:/\*.*?\*/\s*)+", "", raw, count=1, flags=re.S))


def esc(s):
    """Der Inhalt eines JSON-Strings, wie ihn die Theme-Datei trägt (ohne die äusseren Anführungszeichen)."""
    return json.dumps(s, ensure_ascii=False)[1:-1]


def block_einstellung(raw):
    """(schluessel, wert) der Liquid-Einstellung des Blocks lux_anlass_hinweis; genau eine, sonst ValueError."""
    j = json_teil(raw)
    try:
        bl = j["sections"]["main"]["blocks"]["product-details"]["blocks"]["lux_anlass_hinweis"]["settings"]
    except KeyError as e:
        raise ValueError(f"Block lux_anlass_hinweis nicht gefunden ({e})")
    treffer = [(k, v) for k, v in bl.items() if isinstance(v, str) and BLOCK_MARKE in v]
    if len(treffer) != 1:
        raise ValueError(f"{len(treffer)} Einstellungen mit {BLOCK_MARKE} statt 1")
    return treffer[0]


def patchen(raw):
    k, alt = block_einstellung(raw)
    if MARKER in alt:
        if not (alt.startswith(KOPF) and alt.endswith(FUSS)):
            raise ValueError("Marker vorhanden, aber die Umhüllung hat nicht die erwartete Form — Datei prüfen")
        return raw, None
    if "lx_fr_anlass" in alt:
        raise ValueError("lx_fr_anlass kommt ohne Marker vor — Datei prüfen")
    if raw.count(esc(alt)) != 1:
        raise ValueError(f"Block-Text steht {raw.count(esc(alt))}× statt 1× in der Rohdatei (andere JSON-Schreibweise?)")
    neu = raw.replace(esc(alt), esc(umhuellen(alt)), 1)
    json_teil(neu)
    return neu, "gelber Weihnachts-Kasten auf /fr französisch (deutsche Ausgabe unverändert)"


def entpatchen(raw):
    k, alt = block_einstellung(raw)
    if MARKER not in alt:
        return raw, None
    inner = entumhuellen(alt)
    if raw.count(esc(alt)) != 1:
        raise ValueError("Block-Text nicht genau einmal in der Rohdatei — Rückweg abgebrochen")
    neu = raw.replace(esc(alt), esc(inner), 1)
    json_teil(neu)
    return neu, "gelber Weihnachts-Kasten wieder nur deutsch"


def sicherung(datei):
    return os.path.join(REPO, "theme_backup", datei.replace("/", "__") + ".vor-fr-anlass-0312")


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
    block = ("{%- comment -%} LUX-ANLASS-HINWEIS (13.10.2026) {%- endcomment -%}\n{%- assign lx_ah = shop.metafields.luxe.anlass_hinweis.value -%}\n"
             "<span>{%- if lx_heute >= lx_hk -%}<strong>Kommt erst nach {{ lx_h.anlass }} ({{ lx_h.datum_text }}) an</strong> &ndash; Direktversand aus Asien.{%- else -%}"
             "<strong>Lieferung vor {{ lx_h.anlass }} ({{ lx_h.datum_text }}) nicht garantiert</strong> &ndash; Direktversand aus Asien.{%- endif -%}\n"
             "<br><a href=\"{{ lx_h.link }}\">{% if lx_h.mit_datum %}Rechtzeitig vor {{ lx_h.anlass }}: {% else %}Am schnellsten: {% endif %}{{ lx_h.link_text | escape }} &rarr;</a> "
             "<span>{% if lx_h.mit_datum %}bestellt bis {{ lx_h.schnell_bis_text }}{% else %}das genaue Lieferdatum zeigt die Kasse{% endif %}</span>\n"
             "<br><a href=\"/products/luxestyle-gutschein\">Oder die Geschenkkarte &ndash; kommt sofort per E-Mail &rarr;</a></span>")
    roh = '{"sections":{"main":{"blocks":{"product-details":{"blocks":{"lux_anlass_hinweis":{"type":"custom-liquid","settings":{"custom_liquid":' + json.dumps(block, ensure_ascii=False) + '}}}}}}},"order":["main"]}'
    roh = "/*\n * IMPORTANT: auto-generated\n */\n" + roh
    neu, meld = patchen(roh)
    gleich("Meldung", bool(meld), True)
    gleich("Kommentarkopf bleibt erhalten", neu.startswith("/*\n * IMPORTANT"), True)
    gleich("JSON bleibt gültig", bool(json_teil(neu)), True)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    k, w = block_einstellung(neu)
    gleich("Marker genau einmal im Block", w.count(MARKER), 1)
    gleich("der alte Block steht unverändert in der Umhüllung (deutsche Zeilen bleiben)", block in w, True)
    gleich("Block-Marke der Wächter bleibt (LUX-ANLASS-HINWEIS)", BLOCK_MARKE in w and "metafields.luxe.anlass_hinweis" in w, True)
    gleich("capture/endcapture je einmal", (w.count("capture lx_fr_anlass"), w.count("endcapture")), (1, 1))
    gleich("französischer Zweig nur bei Sprache fr", "request.locale.iso_code == 'fr'" in w and w.count("{%- else -%}{{ lx_fr_anlass }}{%- endif -%}") == 1, True)
    # jede Regel der Kette trifft den Beispielblock (sonst bliebe Deutsch stehen), ausser den beiden Varianten, die sich ausschliessen
    ohne_treffer = [a for a, _ in KETTE if a not in block and a not in ("(Mo, ", "(Di, ", "(Mi, ", "(Do, ", "(Fr, ", "(Sa, ", "(So, ", ". Dez.)", ". Nov.)", 'href="/collections/', "Taschen &amp; Halsketten ab Schweizer Lager", "Spielzeug ab Schweizer Lager",
                                                                    "<strong>Lieferung vor Weihnachten (", "<strong>Kommt erst nach Weihnachten (", "Rechtzeitig vor Weihnachten: ",
                                                                    "bestellt bis Mo, ", "bestellt bis Di, ", "bestellt bis Mi, ", "bestellt bis Do, ", "bestellt bis Fr, ", "bestellt bis Sa, ", "bestellt bis So, ", ". Dez.</span>", ". Nov.</span>")]   # Rest steht im Quelltext, diese drei erst nach dem Rendern
    gleich("jede Regel der Kette findet ihren deutschen Text im Block", ohne_treffer, [])
    alle_fr = "".join(b for _, b in KETTE)
    gleich("kein Eszett, kein deutsches Wort in den französischen Ersätzen", any(w in alle_fr for w in ("ß", "Lieferung", "Weihnachten", "Geschenkkarte", "nicht garantiert")), False)
    gleich("jedes «avant Noël» nur zusammen mit «non garantie» (keine Zusage)", ("avant Noël" in alle_fr) == ("non garantie" in alle_fr), True)
    gleich("Links bekommen /fr/", all(b.count("/fr/") == 1 for a, b in KETTE if a.startswith("href=")), True)
    gleich("Liquid-Strings: Anführungszeichen im Text → einfache Anführungszeichen", _lq('href="/x"'), "'href=\"/x\"'")
    wirft("Block fehlt", lambda: patchen('{"sections":{"main":{"blocks":{}}}}'))
    wirft("Marker ohne Umhüllung", lambda: patchen(roh.replace("LUX-ANLASS-HINWEIS (13.10.2026)", "LUX-ANLASS-HINWEIS " + MARKER)))
    wirft("Rückweg: Umhüllung beschädigt", lambda: entpatchen(neu.replace("{%- endcapture -%}", "{%- endcapture  -%}")))
    wirft("Block-Text nicht in der Rohdatei (andere Schreibweise)", lambda: patchen(roh.replace("→", "\\u2192") if "→" in roh else roh.replace("&ndash;", "\\u0026ndash;")))
    print("SELBSTTEST " + ("FEHLER:\\n  " + "\\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, namen):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": namen})["theme"]["files"]["nodes"]
    aus = {x["filename"]: (x["body"]["content"], x["checksumMd5"]) for x in nd}
    fehlt = [d for d in namen if d not in aus]
    if fehlt:
        raise SystemExit(f"live nicht lesbar: {fehlt}")
    return aus


def schreiben(th, datei, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": datei, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {datei}: {r['userErrors']}")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from main_theme import gid
    if "--pruefen" in argv:
        try:
            aus = lesen(gid(), DATEIEN)
            live = [d for d in DATEIEN if MARKER in aus[d][0]]
            print("FR-ANLASS-HINWEIS: " + (f"live in allen {len(DATEIEN)} Vorlagen" if len(live) == len(DATEIEN) else f"nur in {len(live)} von {len(DATEIEN)} Vorlagen (läuft am 24.12. ohnehin aus)"))
            return 0 if len(live) == len(DATEIEN) else 1
        except Exception as e:  # noqa: BLE001
            print(f"FR-ANLASS-HINWEIS: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    aus = lesen(th, DATEIEN)
    plan = {}
    for d in DATEIEN:
        raw, md5 = aus[d]
        try:
            neu, meld = (entpatchen if zur else patchen)(raw)
        except ValueError as e:
            print(f"{d}: ABBRUCH (fail-closed): {e}")
            return 3
        print(f"{d}: md5 {md5} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
        if meld:
            plan[d] = (raw, md5, neu)
    if not plan:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    rc = 0
    for d, (raw, md5, neu) in plan.items():
        if not zur and not os.path.exists(sicherung(d)):
            open(sicherung(d), "w", encoding="utf-8").write(raw)
            print("Sicherung:", os.path.relpath(sicherung(d), REPO))
    jetzt = lesen(th, list(plan))
    for d, (raw, md5, neu) in plan.items():
        if jetzt[d][1] != md5:
            print(f"ABBRUCH: {d} hat sich geändert ({md5} → {jetzt[d][1]}) — nichts geschrieben, erneut starten")
            return 4
    for d, (raw, md5, neu) in plan.items():
        schreiben(th, d, neu)
        ok = False
        md5_3 = None
        for _ in range(8):
            time.sleep(2.5)
            raw3, md5_3 = lesen(th, [d])[d]
            ok = raw3 == neu
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{d} md5 {md5} → {md5_3}")
        rc = rc or (0 if ok else 2)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
