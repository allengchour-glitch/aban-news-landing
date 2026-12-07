#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""theme_satz_fr_0712.py — Mega-Menü: «Alles in «X» ansehen →» spricht auf /fr/ Französisch (07.12.2026).

BEFUND (Landeseiten-QA 03.12., Entscheid «Theme-Satz ja» 07.12.2026 ~22:35 UTC): in snippets/mega-menu-list.liquid steht der Satz «Alles in «{{ parent_link.title }}» ansehen» fest
auf Deutsch; auf /fr/ erscheint er 19-mal im Menü (Landeseiten-QA-Bericht, Teil Französisch).

WAS ES TUT (Muster LX-FR-0911: die deutsche Ausgabe bleibt Byte für Byte die alte): der Inhalt des <span class="wrap-text"> wird in {%- if request.locale.iso_code == 'fr' -%} … {%- else -%} <alter Text> {%- endif -%}
gefasst; auf Französisch steht «Tout voir dans «&nbsp;X&nbsp;»» (X = Menüeintrag in der jeweiligen Sprache). Marke LX-FR-MEGAMENUE-0712 (Liquid-Kommentar im französischen Zweig, gibt nichts aus).

BEWEIS vor und nach dem Schreiben: Ruby-Liquid 5.14 (automation/theme_satz_fr_0712_render.rb) rendert die alte und die neue Datei mit Attrappen für /de und /fr — Deutsch muss GLEICH sein
(byte-gleich), Französisch darf kein «Alles in» und kein «ansehen» enthalten. Besteht der Beweis nach dem Schreiben nicht, rollt das Skript selbst zurück (Exit 3).

SCHUTZ: fail-closed (die alte Fundstelle genau einmal, sonst Abbruch ohne Schreiben); md5-Fenster (die Live-Datei muss beim Schreiben noch die gelesene sein); Sicherung der GANZEN Datei unter
dropship/theme-satz-fr-0712/sicherung/; Rücklesen; --zurueck nimmt chirurgisch nur diesen Umbau weg (und nur, wenn die Marke noch drin steht).

  python3 automation/theme_satz_fr_0712.py                 # Trockenlauf (liest live, rendert, schreibt nichts)
  SCHARF=1 python3 automation/theme_satz_fr_0712.py        # sichern, schreiben, zurücklesen, rendern, bei Fehlschlag zurück
  SCHARF=1 python3 automation/theme_satz_fr_0712.py --zurueck
  python3 automation/theme_satz_fr_0712.py --pruefen       # eine Zeile «FR-MEGAMENUE: …» (nur lesen)
  python3 automation/theme_satz_fr_0712.py --selbsttest    # ohne Netz (Ruby-Liquid, Gegenproben)
"""
import hashlib
import json
import os
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
DATEI = "snippets/mega-menu-list.liquid"
MARKER = "LX-FR-MEGAMENUE-0712"
SICHERUNG = os.path.join(REPO, "dropship", "theme-satz-fr-0712", "sicherung")

ALT = '<span class="wrap-text">Alles in «{{ parent_link.title }}» ansehen</span>'
NEU = ('<span class="wrap-text">{%- if request.locale.iso_code == \'fr\' -%}{%- comment -%}' + MARKER + '{%- endcomment -%}'
       'Tout voir dans «&nbsp;{{ parent_link.title }}&nbsp;»{%- else -%}Alles in «{{ parent_link.title }}» ansehen{%- endif -%}</span>')


def md5(t):
    return hashlib.md5(t.encode("utf-8")).hexdigest()


def einbauen(inhalt):
    """→ (neu, Fehlertext oder None)"""
    if MARKER in inhalt:
        return inhalt, "bereits eingebaut"
    n = inhalt.count(ALT)
    if n != 1:
        return inhalt, f"die alte Fundstelle kommt {n}-mal vor (erwartet genau 1)"
    return inhalt.replace(ALT, NEU), None


def ausbauen(inhalt):
    if NEU not in inhalt:
        return inhalt, "Marke/Umbau nicht in der erwarteten Form vorhanden"
    return inhalt.replace(NEU, ALT), None


def rendern(inhalt):
    """Ruby-Liquid: {'de': …, 'fr': …}"""
    p = subprocess.run(["ruby", os.path.join(HIER, "theme_satz_fr_0712_render.rb")], input=inhalt, capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        raise RuntimeError("Ruby-Liquid: " + (p.stderr or p.stdout)[-300:])
    return json.loads(p.stdout)


def beweis(alt, neu):
    """→ Liste von Fehlern (leer = bestanden)"""
    a, n = rendern(alt), rendern(neu)
    f = []
    if a["de"] != n["de"]:
        f.append("Deutsch ist NICHT byte-gleich")
    if a["fr"] != a["de"]:
        f.append("Vorbedingung: die alte Datei sollte auf /fr/ dasselbe wie auf /de/ ausgeben")
    if "Tout voir dans" not in n["fr"] or "Mode" not in n["fr"]:
        f.append("Französisch zeigt den neuen Satz nicht")
    if "Alles in" in n["fr"] or "ansehen" in n["fr"]:
        f.append("Französisch enthält noch Deutsch")
    if MARKER in n["de"] or MARKER in n["fr"]:
        f.append("die Marke wird mit ausgegeben")
    return f


def _gql():
    import shop_gql
    return lambda q, v=None: shop_gql.gql(q, v)["data"]


def _theme(gql):
    return gql('{themes(first:5,roles:[MAIN]){nodes{id name}}}')["themes"]["nodes"][0]["id"]


def holen(gql, tid):
    n = gql('query($t:ID!,$f:[String!]){theme(id:$t){files(filenames:$f,first:3){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}',
            {"t": tid, "f": [DATEI]})["theme"]["files"]["nodes"]
    if not n:
        raise RuntimeError("Datei nicht gefunden: " + DATEI)
    return n[0]["body"]["content"], n[0]["checksumMd5"]


def schreiben(gql, tid, inhalt):
    r = gql('mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{filename code message}}}',
            {"t": tid, "f": [{"filename": DATEI, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise RuntimeError("themeFilesUpsert: " + str(r["userErrors"])[:300])


def lauf(scharf):
    gql = _gql()
    tid = _theme(gql)
    alt, m0 = holen(gql, tid)
    neu, fehler = einbauen(alt)
    if fehler:
        print(("✅ " if fehler == "bereits eingebaut" else "⛔ ") + fehler)
        return 0 if fehler == "bereits eingebaut" else 2
    fb = beweis(alt, neu)
    print(f"Live-Datei md5 {m0}, {len(alt)} → {len(neu)} Zeichen; Beweis (Ruby-Liquid): {'bestanden' if not fb else 'FEHLER ' + str(fb)}")
    if fb:
        return 2
    if not scharf:
        print("Trockenlauf: nichts geschrieben. Scharf: SCHARF=1")
        return 0
    os.makedirs(SICHERUNG, exist_ok=True)
    with open(os.path.join(SICHERUNG, "mega-menu-list.liquid.vor-0712"), "w", encoding="utf-8") as f:
        f.write(alt)
    with open(os.path.join(SICHERUNG, "mega-menu-list.liquid.vor-0712.json"), "w", encoding="utf-8") as f:
        json.dump({"datei": DATEI, "md5_alt": m0, "md5_neu": md5(neu), "theme": tid}, f, indent=1)
    _, m1 = holen(gql, tid)
    if m1 != m0:
        print("⛔ Die Live-Datei hat sich zwischen Lesen und Schreiben geändert — Abbruch, nichts geschrieben.")
        return 2
    schreiben(gql, tid, neu)
    zurueck_gelesen, _ = holen(gql, tid)
    if zurueck_gelesen != neu:
        print("⛔ Rücklesen weicht ab — Rückweg wird ausgeführt")
        schreiben(gql, tid, alt)
        return 3
    fb = beweis(alt, zurueck_gelesen)
    if fb:
        print("⛔ Beweis nach dem Schreiben nicht bestanden: " + str(fb) + " — Rückweg wird ausgeführt")
        schreiben(gql, tid, alt)
        return 3
    print("✅ geschrieben, zurückgelesen, Deutsch byte-gleich, Französisch ohne Deutsch")
    return 0


def zurueck():
    gql = _gql()
    tid = _theme(gql)
    live, _ = holen(gql, tid)
    alt, fehler = ausbauen(live)
    if fehler:
        print("⛔ " + fehler)
        return 2
    schreiben(gql, tid, alt)
    l2, _ = holen(gql, tid)
    print("zurück" if l2 == alt and MARKER not in l2 else "⛔ Rücklesen weicht ab")
    return 0 if l2 == alt else 3


def pruefen():
    gql = _gql()
    live, _ = holen(gql, _theme(gql))
    if MARKER in live and NEU in live:
        print("FR-MEGAMENUE: ok (französischer Zweig im Mega-Menü vorhanden)")
        return 0
    print("FR-MEGAMENUE: ⚠️ Marke fehlt — python3 automation/theme_satz_fr_0712.py (SCHARF=1)")
    return 1


def selbsttest():
    fehler = []
    vorlage = ('{%- doc -%}x{%- enddoc -%}<div class="lxm"><a class="lxm__all" href="{{ parent_link.url }}">' + ALT + ' <span aria-hidden="true">→</span></a>'
               '<ul>{%- for link in parent_link.links -%}<li>{{ link.title }}</li>{%- endfor -%}</ul></div>{% stylesheet %}.a{color:red}{% endstylesheet %}')
    neu, f = einbauen(vorlage)
    if f:
        fehler.append("einbauen: " + f)
    else:
        b = beweis(vorlage, neu)
        if b:
            fehler.append("Beweis: " + str(b))
        r = rendern(neu)
        if r["de"] != rendern(vorlage)["de"]:
            fehler.append("de nicht gleich")
        if 'Tout voir dans «&nbsp;Mode&nbsp;»' not in r["fr"]:
            fehler.append("fr-Satz: " + r["fr"][:200])
        # Idempotenz und Rückbau
        n2, f2 = einbauen(neu)
        if f2 != "bereits eingebaut" or n2 != neu:
            fehler.append("nicht idempotent")
        a, f3 = ausbauen(neu)
        if f3 or a != vorlage:
            fehler.append("ausbauen stellt die Vorlage nicht wieder her")
    # Gegenproben: Fundstelle fehlt / doppelt
    if einbauen("nichts")[1] is None:
        fehler.append("fehlende Fundstelle nicht erkannt")
    if einbauen(ALT + ALT)[1] is None:
        fehler.append("doppelte Fundstelle nicht erkannt")
    # Mutationsprobe: ein Zweig, der Deutsch auf /de verändert, muss auffallen
    # (Ein blosses Leerzeichen nach «{%- else -%}» wäre KEINE Mutante: die Strich-Schreibweise schneidet es ab — darum der Ausdruck {{ '' }}, der das Abschneiden beendet.)
    mutanten = {
        "führendes Leerzeichen im deutschen Zweig": neu.replace("{%- else -%}Alles in", "{%- else -%}{{ '' }} Alles in"),
        "Tippfehler im deutschen Zweig": neu.replace("Alles in «{{ parent_link.title }}» ansehen{%- endif -%}", "Alle in «{{ parent_link.title }}» ansehen{%- endif -%}"),
        "kein Französisch": neu.replace("Tout voir dans", "Alles in"),
        "Deutsch auch auf /fr/ (falscher Sprachcode)": neu.replace("iso_code == 'fr'", "iso_code == 'it'"),
    }
    for name, m in mutanten.items():
        if not f and (m == neu or not beweis(vorlage, m)):
            fehler.append("Mutante nicht erkannt: " + name)
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print("SELBSTTEST ok (Ruby-Liquid: Deutsch byte-gleich, Französisch ohne Deutsch, Idempotenz, Rückbau, 2 Gegenproben, 4 Mutanten)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--pruefen" in a:
        sys.exit(pruefen())
    if "--zurueck" in a:
        if os.environ.get("SCHARF") != "1":
            print("Rückweg nur mit SCHARF=1")
            sys.exit(2)
        sys.exit(zurueck())
    sys.exit(lauf(os.environ.get("SCHARF") == "1"))
