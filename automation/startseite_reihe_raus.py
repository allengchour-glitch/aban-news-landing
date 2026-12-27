#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""startseite_reihe_raus.py — eine Saison-Reihe aus der Startseite nehmen (27.12.2026).

ANLASS: Der Rückbau der Reihe «Silvester-Party» stand als Erinnerung für den 02.01.2027 mit dem Befehl
`ZURUECK=1 LIVE=1 python3 dropship/silvester-1612/theme.py`. GEMESSEN 27.12.: dieser Befehl bricht ab — er trägt die feste
Theme-ID 214565814663, seit dem 26.12. ist «Hell mit Lampe» (217034654087) live. Auch die DATEI stimmt nicht mehr: die Startseite
nutzt jetzt sections/lx-home-hell.liquid; sections/luxe-edit-home.liquid liegt noch im Theme, wird aber nicht angezeigt.

Dieses Skript nimmt immer das LIVE-Theme (main_theme.gid frisch), liest aus templates/index.json, welche Section die Startseite
WIRKLICH zeigt, und entfernt dort genau EINEN Eintrag der Liste `lx_edit_groups` («schlüssel|sammlung|pool»). Sonst ändert es kein Zeichen. Texte (locales) und Sammlungen
bleiben, sie erscheinen ohne den Eintrag nicht mehr und sind nächstes Jahr wieder da.

  python3 automation/startseite_reihe_raus.py silvester                 # Trockenlauf
  SCHARF=1 python3 automation/startseite_reihe_raus.py silvester        # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/startseite_reihe_raus.py silvester --zurueck   # Eintrag an seinen alten Platz zurück
  python3 automation/startseite_reihe_raus.py silvester --pruefen       # Exit 0 = Reihe ist weg · 1 = steht noch · 3 = unklar
  python3 automation/startseite_reihe_raus.py --selbsttest
Sicherung: theme_backup/<datei>.vor-<schlüssel>-raus (Volltext) und dropship/_startseite_reihe_raus.json
(Eintrag, Nachbar, Theme). Ein Theme-Wechsel zwischen Lesen und Schreiben oder eine fremde Änderung bricht ab (Exit 4).
"""
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
VORLAGE = "templates/index.json"
LEDGER = os.path.join(REPO, "dropship", "_startseite_reihe_raus.json")
LISTE = re.compile(r"(\{%-?\s*assign lx_edit_groups = ')([^'\n]*)(' \| split: ',' -?%\})")
# Zweite Form seit 27.12.2026 22:02 UTC (LX-REIHEN-2712): Grundliste, davor befristete Reihen — die Frist zählt in Schweizer Zeit wie «now» in Liquid.
GRUND = re.compile(r"\{%-?\s*assign lx_edit_liste = '([^'\n]*)' -?%\}")
FRIST = re.compile(r"(\{%-?\s*if lx_heute <= )(\d{8})( -?%\}\{%-?\s*assign lx_edit_liste = ')([^'\n]*?),?(' \| append: lx_edit_liste -?%\}\{%-?\s*endif -?%\})")
TEILER = re.compile(r"\{%-?\s*assign lx_edit_groups = lx_edit_liste \| split: ',' -?%\}")
MIN_REIHEN = 2   # nie eine fast leere Startseite schreiben (live am 27.12.: 4 Reihen)


def heute():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("Europe/Zurich")).strftime("%Y%m%d")


def befristet(text):
    """Rein: True, wenn die Startseite die Form «Grundliste + Fristen» trägt (genau eine Grundliste, genau ein Teiler)."""
    return len(GRUND.findall(text)) == 1 and len(TEILER.findall(text)) == 1 and not LISTE.search(text)


def liste(text, tag=None):
    """Rein: Einträge der Reihen-Liste, die am Tag «tag» gezeigt werden. Der Anker muss genau einmal vorkommen, sonst ValueError (nie raten)."""
    if befristet(text):
        aktiv = [x for _, bis, _, e, _ in FRIST.findall(text) if (tag or heute()) <= bis for x in e.split(",")]
        return aktiv + GRUND.findall(text)[0].split(",")
    t = LISTE.findall(text)
    if len(t) != 1:
        raise ValueError(f"Anker lx_edit_groups {len(t)}× gefunden (erwartet 1)")
    return t[0][1].split(",")


def steht(text, key, tag=None):
    return any(e.split("|")[0] == key for e in liste(text, tag))


def frist_setzen(text, key, bis):
    """Rein: (neuer Text, alte Frist) — nur die acht Ziffern der Frist dieser Reihe ändern sich."""
    alt = [m[1] for m in FRIST.findall(text) if key in [x.split("|")[0] for x in m[3].split(",")]]
    if len(alt) != 1:
        raise ValueError(f"Frist für «{key}» {len(alt)}× gefunden (erwartet 1)")
    return FRIST.sub(lambda m: (m.group(1) + bis + m.group(0)[len(m.group(1)) + 8:]) if key in [x.split("|")[0] for x in m.group(4).split(",")] else m.group(0), text), alt[0]


def _setzen(text, eintraege):
    return LISTE.sub(lambda m: m.group(1) + ",".join(eintraege) + m.group(3), text, count=1)


def raus(text, key):
    """Rein: (neuer Text, Eintrag, Schlüssel des Nachbarn davor oder None)."""
    e = liste(text)
    tr = [i for i, x in enumerate(e) if x.split("|")[0] == key]
    if len(tr) != 1:
        raise ValueError(f"Reihe «{key}» {len(tr)}× in der Liste (erwartet 1)")
    i = tr[0]
    rest = e[:i] + e[i + 1:]
    if len(rest) < MIN_REIHEN:
        raise ValueError(f"nur {len(rest)} Reihen übrig (Boden {MIN_REIHEN})")
    return _setzen(text, rest), e[i], (e[i - 1].split("|")[0] if i else None)


def rein(text, eintrag, davor):
    """Rein: Eintrag wieder einsetzen — hinter dem alten Nachbarn, sonst an den Anfang."""
    e = liste(text)
    if eintrag.split("|")[0] in [x.split("|")[0] for x in e]:
        raise ValueError("Reihe steht schon in der Liste")
    pos = next((i + 1 for i, x in enumerate(e) if davor and x.split("|")[0] == davor), 0)
    return _setzen(text, e[:pos] + [eintrag] + e[pos:])


def md5(t):
    return hashlib.md5(t.encode("utf-8")).hexdigest()


def sections(index_json):
    """Rein: Section-Dateien, die die Startseite zeigt (Reihenfolge, ohne abgeschaltete)."""
    d = json.loads(re.sub(r"^\s*/\*.*?\*/", "", index_json, count=1, flags=re.S))
    aus = []
    for k in d.get("order") or []:
        s = d["sections"][k]
        if not s.get("disabled"):
            aus.append(f"sections/{s['type']}.liquid")
    return aus


def waehle(dateien):
    """Rein: {Datei: Text} der gezeigten Sections → die EINE Datei mit der Reihen-Liste, sonst ValueError."""
    tr = [fn for fn, c in dateien.items() if LISTE.search(c) or befristet(c)]
    if len(tr) != 1:
        raise ValueError(f"Reihen-Liste in {len(tr)} gezeigten Sections (erwartet 1): {', '.join(tr) or ', '.join(dateien)}")
    return tr[0]


def lies_dateien(th, namen):
    from kaufwille_zeile import gql
    n = gql('query($i:ID!,$f:[String!]!){theme(id:$i){role files(filenames:$f){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}',
            {"i": th, "f": namen})["theme"]
    if n["role"] != "MAIN":
        raise RuntimeError("Theme ist nicht mehr live")
    d = {k["filename"]: (k.get("body") or {}).get("content") or "" for k in n["files"]["nodes"]}
    if any(not d.get(x) for x in namen):
        raise RuntimeError("Live-Datei nicht lesbar")
    return d


def holen():
    """→ (Theme, Datei, Text) — die Datei, die die Startseite im Live-Theme wirklich zeigt."""
    from main_theme import gid
    th = gid(frisch=True)
    d = lies_dateien(th, sections(lies_dateien(th, [VORLAGE])[VORLAGE]))
    fn = waehle(d)
    return th, fn, d[fn]


def schreiben(th, datei, text):
    from kaufwille_zeile import gql
    r = gql('mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}',
            {"t": th, "f": [{"filename": datei, "body": {"type": "TEXT", "value": text}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise RuntimeError(f"Shopify: {r['userErrors']}")


def ledger():
    try:
        return json.load(open(LEDGER, encoding="utf-8"))
    except FileNotFoundError:
        return {}


def selbsttest():
    n = [0, 0]

    def ok(name, wahr):
        n[0] += 1
        if not wahr:
            n[1] += 1
            print("FEHLER", name)
    L = "vor {% assign lx_edit_groups = 'christmas|a|b,silvester|silvester-neujahr|silvester,tech|t|t,winter|w|w,mens|m|m,shoes|s|s,home|h|h' | split: ',' %} nach silvester|x"
    neu, ein, davor = raus(L, "silvester")
    ok("Eintrag weg, Rest zeichengleich", neu == L.replace("silvester|silvester-neujahr|silvester,", ""))
    ok("Eintrag und Nachbar gemerkt", (ein, davor) == ("silvester|silvester-neujahr|silvester", "christmas"))
    ok("steht: vorher ja, nachher nein", (steht(L, "silvester"), steht(neu, "silvester")) == (True, False))
    ok("Rückweg ergibt genau den alten Text", rein(neu, ein, davor) == L)
    n2, e2, d2 = raus(L, "christmas")
    ok("erste Reihe: Rückweg ebenfalls genau", d2 is None and rein(n2, e2, d2) == L)
    n3, e3, d3 = raus(L, "home")
    ok("letzte Reihe: Rückweg ebenfalls genau", rein(n3, e3, d3) == L)

    def bricht(f):
        try:
            f()
            return False
        except ValueError:
            return True
    ok("unbekannte Reihe bricht ab", bricht(lambda: raus(L, "ostern")))
    ok("Teilwort trifft nicht («silv»)", bricht(lambda: raus(L, "silv")))
    ok("Anker fehlt → Abbruch statt «Reihe ist weg»", bricht(lambda: steht("kein Anker", "silvester")))
    ok("Anker doppelt → Abbruch", bricht(lambda: steht(L + L, "silvester")))
    kurz = "{% assign lx_edit_groups = 'a|1|1,b|2|2' | split: ',' %}"
    ok("Boden: unter 2 Reihen nie schreiben", bricht(lambda: raus(kurz, "a")))
    vorl = '/* Kopf */ {"sections":{"a":{"type":"lx-home-hell"},"b":{"type":"bewertungen"},"c":{"type":"luxe-edit-home","disabled":true}},"order":["a","b","c"]}'
    ok("nur gezeigte Sections, abgeschaltete nicht", sections(vorl) == ["sections/lx-home-hell.liquid", "sections/bewertungen.liquid"])
    ok("wählt die Section mit der Liste", waehle({"x": "nichts", "y": L}) == "y")
    ok("Liste in keiner gezeigten Section → Abbruch, nicht «weg»", bricht(lambda: waehle({"x": "nichts"})))
    ok("Liste in zwei Sections → Abbruch", bricht(lambda: waehle({"x": L, "y": L})))
    ok("doppelt einsetzen bricht ab", bricht(lambda: rein(L, ein, davor)))
    B = ("{% comment %}Alte Liste: silvester|x{% endcomment %}\n{% assign lx_edit_liste = 'tech|elektronik-technik|technik' %}\n{% if lx_heute <= 20261229 %}{% assign lx_edit_liste = "
         "'silvester|silvester-neujahr|silvester,' | append: lx_edit_liste %}{% endif %}\n{% assign lx_edit_groups = lx_edit_liste | split: ',' %}")
    ok("Fristform: bis zur Frist sichtbar, danach weg", [steht(B, "silvester", t) for t in ("20261227", "20261229", "20261230", "20270102")] == [True, True, False, False])
    ok("Fristform: Grundliste bleibt, Kommentar zählt nicht", liste(B, "20270102") == ["tech|elektronik-technik|technik"] and liste(B, "20261228")[0].startswith("silvester|"))
    f1, fa = frist_setzen(B, "silvester", "20261226")
    ok("Fristform: vorziehen ändert nur das Datum", fa == "20261229" and f1 == B.replace("20261229", "20261226") and not steht(f1, "silvester", "20261227"))
    ok("Fristform: Rückweg genau", frist_setzen(f1, "silvester", fa)[0] == B)
    ok("Fristform: unbekannte Reihe bricht ab", bricht(lambda: frist_setzen(B, "ostern", "20261226")))
    ok("Fristform: wird als Startseite erkannt", waehle({"x": "nichts", "y": B}) == "y")
    ok("Fristform: ohne Teiler unklar", bricht(lambda: steht(B.replace("| split", "| teile"), "silvester", "20261227")))
    print(f"SELBSTTEST {'OK' if not n[1] else 'FEHLER'} ({n[0]} Prüfungen, {n[1]} Fehler)")
    return 1 if n[1] else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    keys = [a for a in argv if not a.startswith("--")]
    if len(keys) != 1:
        print(__doc__)
        return 2
    key, scharf = keys[0], os.environ.get("SCHARF") == "1"
    try:
        th, datei, alt = holen()
        da = steht(alt, key)
    except Exception as e:  # noqa: BLE001 — unklar ist nie «weg»
        print(f"STARTSEITE-REIHE {key}: unklar ({type(e).__name__}: {str(e)[:120]})")
        return 3
    if "--pruefen" in argv:
        print(f"STARTSEITE-REIHE {key}: {'steht noch' if da else 'weg'} ({datei}, Theme {th.rsplit('/', 1)[-1]})")
        return 1 if da else 0
    led = ledger()
    try:
        if "--zurueck" in argv:
            e = led.get(key)
            if not e:
                print(f"kein Eintrag für «{key}» in {os.path.basename(LEDGER)}")
                return 2
            neu = frist_setzen(alt, key, e["frist"])[0] if e.get("frist") else rein(alt, e["eintrag"], e["davor"])
        else:
            if not da:
                print(f"STARTSEITE-REIHE {key}: schon weg, nichts zu tun")
                return 0
            if befristet(alt):   # Reihe mit Frist: gestern beenden, sonst nichts anfassen
                from datetime import datetime, timedelta
                neu, frist = frist_setzen(alt, key, (datetime.strptime(heute(), "%Y%m%d") - timedelta(days=1)).strftime("%Y%m%d"))
                eintrag, davor = next(x for x in liste(alt) if x.split("|")[0] == key), None
            else:
                (neu, eintrag, davor), frist = raus(alt, key), None
            led[key] = {"frist": frist, "eintrag": eintrag, "davor": davor, "theme": th, "datei": datei, "zeit": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "md5_vor": md5(alt)}
    except ValueError as e:
        print("ABBRUCH:", e)
        return 4
    print(f"{datei} ({th.rsplit('/', 1)[-1]}): {len(alt)} → {len(neu)} Zeichen · Reihen: {', '.join(x.split('|')[0] for x in liste(neu))}")
    if not scharf:
        print("Trockenlauf — nichts geschrieben.")
        return 0
    if "--zurueck" not in argv:
        os.makedirs(os.path.join(REPO, "theme_backup"), exist_ok=True)
        with open(os.path.join(REPO, "theme_backup", f"{datei.replace('/', '__')}.vor-{key}-raus"), "w", encoding="utf-8") as f:
            f.write(alt)
        with open(LEDGER + ".tmp", "w", encoding="utf-8") as f:
            json.dump(led, f, ensure_ascii=False, indent=1, sort_keys=True)
        os.replace(LEDGER + ".tmp", LEDGER)
    th2, datei2, jetzt = holen()
    if (th2, datei2, md5(jetzt)) != (th, datei, md5(alt)):
        print("ABBRUCH: Live-Datei oder Live-Theme hat sich seit dem Lesen geändert — nichts geschrieben")
        return 4
    schreiben(th, datei, neu)
    time.sleep(3)
    if md5(holen()[2]) != md5(neu):
        print("RÜCKLESEN WEICHT AB")
        return 2
    print("geschrieben und zurückgelesen: gleich")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
