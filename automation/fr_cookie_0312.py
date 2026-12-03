#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_cookie_0312.py — der Cookie-Banner spricht auf den /fr/-Seiten Französisch (03.12.2026, Betreiber «maximum push bis jemand einkauft»).

BEFUND (GEMESSEN 03.12.2026, Browser 390 px auf https://luxestyle.ch/fr/): Der eigene Cookie-Banner `#lx-cookie-banner` (layout/theme.liquid) erscheint bei jedem Erstbesuch sofort — auf der
französischen Seite mit deutschem Text («Nur notwendige», «Alle akzeptieren», «Wir nutzen Cookies …»). 4 von 31 Bestellungen seit 01.10. (13 %) kamen über /fr/-Seiten; der Banner ist das Erste, was
diese Besucherinnen sehen. Dieselbe Klasse wie die 24 Übersetzungen von fr_rahmen_0312.py (Lieferart-Namen, Leiste, Warenkorb, 404), aber hart im Theme verdrahtet, darum ein Liquid-Zweig.

WAS DAS SKRIPT TUT: vier Textstellen im Banner bekommen `{% if request.locale.iso_code == 'fr' %}…{% else %}<deutsch unverändert>{% endif %}`, dazu eine Marke (Liquid-Kommentar).
  «Wir nutzen Cookies für das beste Einkaufserlebnis. Mehr in der » → «Nous utilisons des cookies pour améliorer votre expérience d’achat. Plus d’informations dans la »
  «Cookie-Richtlinie» → «politique relative aux cookies»   (Link bleibt wie er ist)
  «Nur notwendige» → «Refuser»   (= nur notwendige Cookies, `lxCookieDecline`; kurz genug für die einzeilige Handy-Leiste)
  «Alle akzeptieren» → «Tout accepter»
Deutsche Seiten: byte-gleiche Ausgabe wie vorher (der else-Zweig ist der alte Text). Keine neue Zusage, kein Verhalten geändert (nur Text).

  python3 automation/fr_cookie_0312.py              # Trockenlauf
  SCHARF=1 python3 automation/fr_cookie_0312.py     # sichern (theme_backup/layout__theme.liquid.vor-fr-cookie-0312), schreiben, zurücklesen
  SCHARF=1 python3 automation/fr_cookie_0312.py --zurueck
  python3 automation/fr_cookie_0312.py --pruefen    # eine Zeile «FR-COOKIE: …» (nur lesen)
  python3 automation/fr_cookie_0312.py --selbsttest # ohne Netz
FAIL-CLOSED wie kaufleiste_0312.py (Theme MAIN, jeder Anker genau einmal, Liquid-Bilanz, md5-Fenster, Rücklesen mit Geduld).
"""
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)

MARKE = "LX-FR-COOKIE-0312"
THEME = "layout/theme.liquid"
BILANZ = (("if", "endif"), ("unless", "endunless"), ("for", "endfor"), ("capture", "endcapture"), ("comment", "endcomment"), ("case", "endcase"))
FR = "{% if request.locale.iso_code == 'fr' %}"

ERSETZUNGEN = [
    ("Banner-Marke", '<div id="lx-cookie-banner"', "{% comment %}" + MARKE + ": Cookie-Banner auf /fr/ franzoesisch (03.12.2026), Ruecknahme: automation/fr_cookie_0312.py --zurueck{% endcomment %}\n    " + '<div id="lx-cookie-banner"'),
    ("Satz", "Wir nutzen Cookies für das beste Einkaufserlebnis. Mehr in der ",
     FR + "Nous utilisons des cookies pour améliorer votre expérience d’achat. Plus d’informations dans la {% else %}Wir nutzen Cookies für das beste Einkaufserlebnis. Mehr in der {% endif %}"),
    ("Link", '<span class="lx-ck-lang">Cookie-Richtlinie</span>',
     '<span class="lx-ck-lang">' + FR + "politique relative aux cookies{% else %}Cookie-Richtlinie{% endif %}</span>"),
    ("Knopf nur notwendige", ">Nur notwendige</button>", ">" + FR + "Refuser{% else %}Nur notwendige{% endif %}</button>"),
    ("Knopf alle akzeptieren", ">Alle akzeptieren</button>", ">" + FR + "Tout accepter{% else %}Alle akzeptieren{% endif %}</button>"),
]


def sicherung():
    return os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-fr-cookie-0312")


def bilanz(t):
    return {o: len(re.findall(r"\{%-?\s*" + o + r"\b", t)) - len(re.findall(r"\{%-?\s*" + c + r"\b", t)) for o, c in BILANZ}


def unpatch(raw):
    t = raw
    for _n, alt, neu in reversed(ERSETZUNGEN):
        c = t.count(neu)
        if c == 0:
            continue
        if c != 1:
            return raw, "anker"
        t = t.replace(neu, alt)
    if MARKE in t:
        return raw, "anker"
    return t, ("zurueck" if t != raw else "schon")


def patch(raw):
    """→ (Text, «neu» | «schon» | «aktualisiert» | «anker»)."""
    ohne, st = unpatch(raw)
    if st == "anker":
        return raw, "anker"
    t = ohne
    for _n, alt, neu in ERSETZUNGEN:
        if t.count(alt) != 1:
            return raw, "anker"
        t = t.replace(alt, neu)
    if t == raw:
        return raw, "schon"
    return t, ("neu" if st == "schon" else "aktualisiert")


def pruefungen(alt, neu):
    g = []
    if bilanz(alt) != bilanz(neu):
        g.append(f"Liquid-Tags nicht ausgeglichen {bilanz(alt)} → {bilanz(neu)}")
    if neu.count(MARKE) != 1:
        g.append(f"Marke {neu.count(MARKE)}× (soll 1)")
    if neu.count('id="lx-cookie-banner"') != 1:
        g.append("Banner-Element nicht genau einmal")
    for d in ("onclick=\"lxCookieDecline()\"", "onclick=\"lxCookieAccept()\""):
        if neu.count(d) != alt.count(d):
            g.append(f"Aufruf {d} verändert")
    for s in ("Refuser", "Tout accepter", "politique relative aux cookies"):
        if neu.count(s) != 1:
            g.append(f"«{s}» nicht genau einmal")
    if "ß" in neu.replace("Strasse", "").replace("Grösse", "") and neu.count("ß") != alt.count("ß"):
        g.append("neues Eszett")
    return g


def lesen(gql, th):
    r = gql('query($i:ID!,$f:[String!]!){theme(id:$i){role files(filenames:$f,first:2){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "f": [THEME]})["theme"]
    n = r["files"]["nodes"][0]
    return r["role"], n["body"]["content"], n["checksumMd5"]


def schreiben(gql, th, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": THEME, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{THEME}: userErrors {r['userErrors']}")


def zeile(raw):
    if MARKE not in raw:
        return "FR-COOKIE: ⚠️ Marke fehlt — Cookie-Banner auf /fr/ wieder deutsch (SCHARF=1 python3 automation/fr_cookie_0312.py)"
    if patch(raw)[1] != "schon":
        return "FR-COOKIE: ⚠️ steht veraltet oder halb im Theme (python3 automation/fr_cookie_0312.py zeigt den Befund)"
    return "FR-COOKIE: ✓ Cookie-Banner auf /fr/ französisch (LX-FR-COOKIE-0312, nur lesen)"


def selbsttest():
    f = []
    theme = ("<html>{% if a %}x{% endif %}\n    <div id=\"lx-cookie-banner\" style=\"x\"><p>🍪 <span class=\"lx-ck-lang\">Wir nutzen Cookies für das beste Einkaufserlebnis. Mehr in der </span>"
             "<a href=\"/pages/cookie-richtlinie\"><span class=\"lx-ck-lang\">Cookie-Richtlinie</span></a></p>"
             "<button onclick=\"lxCookieDecline()\">Nur notwendige</button><button onclick=\"lxCookieAccept()\">Alle akzeptieren</button></div></html>\n")
    n1, st = patch(theme)
    if st != "neu" or MARKE not in n1:
        f.append(f"patch: {st}")
    if patch(n1) != (n1, "schon"):
        f.append("patch nicht idempotent")
    r1, st2 = unpatch(n1)
    if st2 != "zurueck" or r1 != theme:
        f.append(f"unpatch ergibt nicht den Ausgangstext ({st2})")
    if unpatch(theme)[1] != "schon":
        f.append("unpatch am Ausgangstext")
    if patch(theme + theme)[1] != "anker":
        f.append("doppelter Anker nicht erkannt")
    if patch("<html></html>")[1] != "anker":
        f.append("fehlender Anker nicht erkannt")
    if bilanz(theme) != bilanz(n1):
        f.append("Bilanz")
    g = pruefungen(theme, n1)
    if g:
        f.append(f"pruefungen am gepatchten Text: {g}")
    if not pruefungen(theme, n1.replace("{% endif %}</button>", "</button>", 1)):
        f.append("fehlendes endif nicht erkannt")
    # veraltet: ein Stück (Link) geändert → «aktualisiert» ist hier nicht möglich (halber Stand), darum fail-closed «anker»
    halb = n1.replace("politique relative aux cookies", "politique cookies", 1)
    if patch(halb)[1] not in ("anker", "aktualisiert"):
        f.append("halber Stand nicht sicher behandelt")
    # deutsche Ausgabe byte-gleich: alles Liquid auswerten, als wäre Sprache de
    de = re.sub(r"\{% if request\.locale\.iso_code == 'fr' %\}.*?\{% else %\}(.*?)\{% endif %\}", r"\1", n1, flags=re.S)
    de = re.sub(r"\{% comment %\}.*?\{% endcomment %\}\n    ", "", de, flags=re.S)
    if de != theme:
        f.append("deutsche Ausgabe weicht vom Original ab")
    # französische Ausgabe: keine deutschen Knopftexte mehr
    fr = re.sub(r"\{% if request\.locale\.iso_code == 'fr' %\}(.*?)\{% else %\}.*?\{% endif %\}", r"\1", n1, flags=re.S)
    for de_text in ("Nur notwendige", "Alle akzeptieren", "Wir nutzen", "Cookie-Richtlinie"):
        if de_text in fr:
            f.append(f"französische Ausgabe enthält noch «{de_text}»")
    for verboten in ("nur noch", "garanti", "offre limitée"):
        if verboten in fr.lower():
            f.append(f"französische Ausgabe sagt «{verboten}»")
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
    rolle, raw, md5 = lesen(gql, th)
    if rolle != "MAIN":
        print(f"FR-COOKIE: Theme nicht MAIN ({rolle}) — nichts geändert")
        return 2
    if "--pruefen" in sys.argv:
        print(zeile(raw))
        return 0
    neu, st = unpatch(raw) if zurueck else patch(raw)
    print(f"  {THEME}: {st}")
    if st == "anker":
        print("FR-COOKIE: nichts geschrieben — Anker nicht genau einmal / Marke ohne Stücke")
        return 2
    g = [] if (st == "schon" or zurueck) else pruefungen(raw, neu)
    if g:
        print("FR-COOKIE: nichts geschrieben —", *g, sep="\n  ")
        return 2
    if st == "schon" or not scharf:
        print(("schon so — nichts zu tun" if st == "schon" else "TROCKEN — SCHARF=1 schreibt" + (" (zurück)" if zurueck else "")) + f" · md5 {md5[:8]} · {len(raw)} → {len(neu)} Zeichen")
        return 0
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} fr_cookie_0312", flush=True)
    os.makedirs(os.path.join(REPO, "theme_backup"), exist_ok=True)
    _, _, md5b = lesen(gql, th)
    if md5b != md5:
        print(f"FR-COOKIE: {THEME} hat sich seit dem Lesen verändert (md5 {md5[:8]} → {md5b[:8]}) — nichts geschrieben, später wiederholen")
        return 4
    if not zurueck and not os.path.exists(sicherung()):
        open(sicherung(), "w", encoding="utf-8").write(raw)
    schreiben(gql, th, neu)
    ok, md5c, nach = False, "", ""
    for _ in range(6):
        time.sleep(2.5)
        _, nach, md5c = lesen(gql, th)
        ok = nach == neu
        if ok:
            break
    print(f"  geschrieben: {'✓ zurückgelesen' if ok else '✗ Rücklesen weicht ab — Sicherung ' + sicherung()} (md5 {md5[:8]} → {md5c[:8]}, {len(raw)} → {len(nach)} Zeichen)")
    print(f"FERTIG rc={0 if ok else 3} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
