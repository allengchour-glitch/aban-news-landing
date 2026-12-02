#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ueber_uns_belege_0312.py — «Über uns»: keine unbelegten Vergleiche, keine Zusage ohne Leistung (02.12.2026, Skeptiker-Plan wf_088eb269-f3b, Punkt V6).

BEFUND (GEMESSEN 02.12.2026, Admin-API body der Seite /pages/ueber-uns, je 1 Treffer):
  1. «Ein Seiden-Kissenbezug kostet in Boutique-Shops schnell CHF 80–150.»   — Vergleich mit Dritten ohne Beleg (UWG Art. 3 Abs. 1 lit. e)
  2. «Vergleichbare Ware direkt aus dem Lieferantenlager? Oft ein Bruchteil davon.»   — dito
  3. «Die Differenz geht in Marketing · Boutique-Miete · Brand-Aufschlag. Nicht in dich.»   — dito
  4. «Fair-Pricing · direkt ab Lieferantenlager, ohne Boutique-Aufschlag»   — dito
  5. «Echte Bewertungen · keine 5-Sterne-Marketing-Fakes» — die Seite erklärt weiter unten selbst, dass die Sterne vom Lieferanten-Katalog stammen (Widerspruch)
  6. «Service in Deutsch · English · Français · Italiano» — die Kontaktseite nennt nur Deutsch, Englisch, Französisch
  Dazu locales/de.json: «[count] Bewertungen» ergibt bei einer Bewertung «1 Bewertungen».
  NICHT angefasst (Betreiber/Recht): der Satz «… von echten Käuferinnen und Käufern desselben Artikels …» (steht zweimal, je Bewertung unbelegt).

  python3 automation/ueber_uns_belege_0312.py                # Trockenlauf
  SCHARF=1 python3 automation/ueber_uns_belege_0312.py       # alten Text nach dropship/ueber-uns-0312/, schreiben, zurücklesen (idempotent)
  SCHARF=1 python3 automation/ueber_uns_belege_0312.py --zurueck
  python3 automation/ueber_uns_belege_0312.py --pruefen      # eine Zeile «UEBER-UNS: …» (nur lesen)
  python3 automation/ueber_uns_belege_0312.py --selbsttest

FAIL-CLOSED: nichts wird geschrieben, wenn ein alter Text nicht genau einmal vorkommt (und der neue nicht schon steht), das Theme nicht MAIN ist, de.json danach
kein gültiges JSON wäre oder sich die Datei seit dem Lesen verändert hat.
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "ueber-uns-0312")

SEITE = (
    ("Ein Seiden-Kissenbezug kostet in Boutique-Shops schnell CHF 80–150.", "Viele Artikel kommen direkt aus dem Lager des Lieferanten zu dir."),
    ("Vergleichbare Ware direkt aus dem Lieferantenlager? Oft ein Bruchteil davon.", "Dafür dauert die Lieferung länger; das Datum steht bei jedem Artikel."),
    ("<p>Die Differenz geht in Marketing · Boutique-Miete · Brand-Aufschlag. Nicht in dich.</p>", ""),
    ("<strong>Fair-Pricing · direkt ab Lieferantenlager, ohne Boutique-Aufschlag</strong>", "<strong>Direkt ab Lieferantenlager · Preise ohne Streichpreise</strong>"),
    ("<strong>Echte Bewertungen</strong> · keine 5-Sterne-Marketing-Fakes",
     "<strong>Bewertungen mit ehrlicher Herkunft</strong> · nichts erfunden; woher die Sterne kommen, steht weiter unten"),
    ("Service in Deutsch · English · Français · Italiano", "Service in Deutsch · English · Français"),
)
LOCALE = "locales/de.json"
L_ALT = '"reviews_summary": "[rating] von [scale] · [count] Bewertungen",'
L_NEU = '"reviews_summary": "[rating] von [scale] · Bewertungen: [count]",'


def seite_patch(body, zurueck=False):
    """(neuer Text, Status). Status «neu», «schon» oder «anker» (ein Anker nicht genau 1×)."""
    t, st = body, []
    for alt, neu in SEITE:
        a, n = (neu, alt) if zurueck else (alt, neu)
        if not a:                       # Absatz war gestrichen: Rückweg stellt ihn nicht wörtlich wieder her (steht im Sicherungstext)
            st.append("schon")
            continue
        if a == "" or (n and n in t and a not in t) or (not n and a not in t):
            st.append("schon")
        elif t.count(a) == 1:
            t = t.replace(a, n, 1)
            st.append("neu")
        else:
            st.append("anker")
    return t, ("anker" if "anker" in st else ("schon" if all(x == "schon" for x in st) else "neu"))


def locale_patch(raw, zurueck=False):
    a, n = (L_NEU, L_ALT) if zurueck else (L_ALT, L_NEU)
    if a not in raw and n in raw:
        return raw, "schon"
    if raw.count(a) != 1:
        return raw, "anker"
    neu = raw.replace(a, n, 1)
    try:
        json.loads(neu[neu.find("{"):])
    except Exception:  # noqa: BLE001  (Theme-Locale kann einen /* */-Kopf tragen)
        try:
            import re
            json.loads(re.sub(r"/\*.*?\*/", "", neu, flags=re.S))
        except Exception:  # noqa: BLE001
            return raw, "json"
    return neu, "neu"


Q_SEITE = 'query{pages(first:1,query:"handle:ueber-uns"){nodes{id body isPublished}}}'
M_SEITE = 'mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){page{id} userErrors{field code message}}}'


def lesen_locale(gql, th):
    r = gql('query($i:ID!,$f:[String!]!){theme(id:$i){role files(filenames:$f,first:2){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}',
            {"i": th, "f": [LOCALE]})["theme"]
    n = r["files"]["nodes"][0]
    return r["role"], n["body"]["content"], n["checksumMd5"]


def selbsttest():
    f = []
    body = "<p>A</p>" + "".join(a if a else "" for a, _ in SEITE) + "<p>Z</p>"
    n1, st = seite_patch(body)
    if st != "neu" or any(a and a in n1 for a, _ in SEITE):
        f.append(f"seite_patch: {st}")
    if seite_patch(n1)[1] != "schon":
        f.append("seite nicht idempotent")
    if seite_patch(body + SEITE[0][0])[1] != "anker":
        f.append("doppelter Anker nicht erkannt")
    if seite_patch("<p>nichts</p>")[1] != "anker":
        f.append("Text ohne Anker und ohne Ergebnis muss «anker» ergeben (fail-closed)")
    raw = '/* kopf */\n{"x": {"reviews_summary": "[rating] von [scale] · [count] Bewertungen", "y": "z"}}'
    n2, st2 = locale_patch(raw)
    if st2 != "neu" or L_NEU not in n2 or locale_patch(n2)[1] != "schon" or locale_patch(n2, zurueck=True)[0] != raw:
        f.append(f"locale_patch: {st2}")
    if locale_patch(raw.replace(L_ALT, L_ALT + "\n" + L_ALT))[1] != "anker":
        f.append("locale doppelter Anker")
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
    seite = gql(Q_SEITE)["pages"]["nodes"]
    if not seite:
        print("UEBER-UNS: Seite nicht gefunden")
        return 2
    seite = seite[0]
    th = gid()
    rolle, raw, md5 = lesen_locale(gql, th)
    if rolle != "MAIN":
        print(f"UEBER-UNS: Theme nicht MAIN ({rolle}) — nichts geändert")
        return 2
    if "--pruefen" in sys.argv:
        offen = [a[:30] for a, n in SEITE if a and a in seite["body"]]
        print("UEBER-UNS: " + ("✓ keine unbelegten Vergleiche, Sprachen = Kontakt, «Bewertungen: n» (nur lesen)" if not offen and L_NEU in raw
                               else f"⚠️ noch alt: {offen}{'' if L_NEU in raw else ' · de.json reviews_summary'}"))
        return 0
    if zurueck:
        vorher = os.path.join(ORDNER, "body-vorher.html")
        if not os.path.exists(vorher):
            print("UEBER-UNS: keine Sicherung vorhanden")
            return 2
        neu_body, st = open(vorher, encoding="utf-8").read(), "neu"
    else:
        neu_body, st = seite_patch(seite["body"])
    neu_loc, st2 = locale_patch(raw, zurueck)
    print(f"  Seite: {st} · de.json: {st2}")
    if st == "anker" or st2 in ("anker", "json"):
        print("UEBER-UNS: nichts geschrieben — Anker nicht genau einmal oder JSON ungültig")
        return 2
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt" + (" (zurück)" if zurueck else ""))
        return 0
    os.makedirs(ORDNER, exist_ok=True)
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} ueber_uns_belege_0312", flush=True)
    if not zurueck:
        if not os.path.exists(os.path.join(ORDNER, "body-vorher.html")):
            open(os.path.join(ORDNER, "body-vorher.html"), "w", encoding="utf-8").write(seite["body"])
        if not os.path.exists(os.path.join(ORDNER, "de.json-vorher.txt")):
            open(os.path.join(ORDNER, "de.json-vorher.txt"), "w", encoding="utf-8").write(raw)
    ok = True
    if st == "neu":
        r = gql(M_SEITE, {"id": seite["id"], "p": {"body": neu_body}})["pageUpdate"]
        if r["userErrors"]:
            print("UEBER-UNS: userErrors", r["userErrors"])
            return 3
    if st2 == "neu":
        _, aktuell, md5b = lesen_locale(gql, th)
        if md5b != md5:
            print(f"UEBER-UNS: de.json hat sich seit dem Lesen verändert (md5 {md5[:8]} → {md5b[:8]}) — nicht geschrieben")
            return 4
        w = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
                {"id": th, "files": [{"filename": LOCALE, "body": {"type": "TEXT", "value": neu_loc}}]})["themeFilesUpsert"]
        if w["userErrors"]:
            print("UEBER-UNS: userErrors", w["userErrors"])
            return 3
    # zurücklesen
    s2 = gql(Q_SEITE)["pages"]["nodes"][0]
    _, raw2, _ = lesen_locale(gql, th)
    if not zurueck:
        ok &= all((not a or a not in s2["body"]) and (not n or n in s2["body"]) for a, n in SEITE)
        ok &= L_NEU in raw2
    else:
        ok &= all(a in s2["body"] for a, _ in SEITE if a)
        ok &= L_ALT in raw2
    print(f"UEBER-UNS: {'✓ geschrieben und zurückgelesen' if ok else '✗ Rücklesen weicht ab — Sicherung dropship/ueber-uns-0312/'}")
    print(f"FERTIG rc={0 if ok else 3} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
