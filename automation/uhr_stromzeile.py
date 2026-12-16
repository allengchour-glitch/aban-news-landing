#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""uhr_stromzeile.py — «Stromversorgung: Batterie/Akku» bei Uhren richtigstellen (16.12.2026, Spur «Landeseiten 17–32»).

BEFUND (Landeseiten Rang 17–32, 9 von 16 sind Uhren; Katalog-Export 16.12. 11:18): cj_specs.mjs schreibt für JEDES Produkt mit dem
CJ-Versandmerkmal BATTERY die Zeile «Stromversorgung: Batterie/Akku». Bei einer analogen Quarzuhr ist «Akku» falsch (die Kundin
erwartet ein Ladekabel), bei einer Automatik-/Handaufzugsuhr ist die ganze Zeile ein Widerspruch («ohne Batterie» im Text).
Seit 27.11. kennt cj_specs den mechanischen Fall (stromWiderspruch), seit 16.12. den Quarz-Fall (Quelle behoben) — der BESTAND
trägt die alte Zeile weiter.

REGEL (eine Funktion `entscheid`, dieselbe Logik wie cj_specs.mjs `quarzBatterie`):
  nur Uhren (Produkttyp «Uhren» oder «…uhr» im Titel; nicht Spieluhr/Sanduhr/Uhrenbox/Uhrenbeweger)
  Zeile «Uhrwerk: Automatik|Mechanisch» (oder ohne Uhrwerk-Zeile: Titel nennt Automatik/mechanisch, nirgends Quarz) → Zeile WEG
  Zeile «Uhrwerk: Quarz» (oder ohne Uhrwerk-Zeile: Quarz/Quartz im Titel/Text) UND kein Hinweis auf Akku-Technik
      (smart, solar, aufladbar, USB, Ladekabel, Bluetooth, digital, LED, Fitness, Schrittzähler, elektronisch, kinetic)
      → «Stromversorgung: Batterie»
  alles andere bleibt (Smartwatch, LED-/Digitaluhr, unklar).
  FR: «Alimentation : Batterie/accumulateur» → «Pile» bzw. Zeile weg — nur wenn die FR-Übersetzung NICHT schon «outdated» war
  (sonst würde das Neuregistrieren einen veralteten Text als aktuell markieren; die Zahl steht im Bericht).

    python3 automation/uhr_stromzeile.py --selbsttest
    python3 automation/uhr_stromzeile.py --messen              # Bulk-Export (aktiv), Zeile «UHR-STROM: …», schreibt nichts
    python3 automation/uhr_stromzeile.py --plan [--deckel N]   # Trockenlauf mit Beispielen
    SCHARF=1 python3 automation/uhr_stromzeile.py --schreiben [--deckel N]
    SCHARF=1 python3 automation/uhr_stromzeile.py --zurueck    # aus dropship/_uhr_strom_vor_1612.jsonl, nur unveränderte
Sicherung je Produkt VOR dem Schreiben: dropship/_uhr_strom_vor_1612.jsonl (DE-Body + FR-Body).
"""
import html as htmlmod
import json
import os
import re
import sys
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "_uhr_strom_vor_1612.jsonl")
EXPORT = "/tmp/uhr_strom_export.jsonl"
EXPORT_MAX_ALTER = 6 * 3600

ZEILE = re.compile(r"(<strong>Stromversorgung:</strong>\s*)Batterie/Akku(\s*</li>)")
ZEILE_LI = re.compile(r"<li>\s*<strong>Stromversorgung:</strong>\s*Batterie/Akku\s*</li>\s*")
ZEILE_FR = re.compile(r"(<strong>Alimentation\s*:?\s*</strong>\s*)Batterie/accumulateur(\s*</li>)", re.I)
ZEILE_FR_LI = re.compile(r"<li>\s*<strong>Alimentation\s*:?\s*</strong>\s*Batterie/accumulateur\s*</li>\s*", re.I)
UHRWERK = re.compile(r"<strong>Uhrwerk:</strong>\s*([^<]+?)\s*</li>")
NICHT_UHR = re.compile(r"spieluhr|sanduhr|eieruhr|uhrenbox|uhren-?box|uhrenbeweger|uhrbeweger|watch\s*winder|kuckucksuhr|uhrenarmband|uhrenkoffer", re.I)
UHR_TITEL = re.compile(r"uhr(?:en)?\b|\bwatch(?:es)?\b|chronograph", re.I)
AKKU_HINWEIS = re.compile(r"\b(?:smart\w*|solar\w*|\w*aufladbar\w*|usb|lade\w*|lädt|aufladen|bluetooth|digital\w*|led|fitness\w*|"
                          r"schrittz\w*|herzfrequenz\w*|elektronisch\w*|kinetic|rechargeable|charging|akku\w*)\b", re.I)
QUARZ = re.compile(r"quarz|quartz", re.I)
MECH = re.compile(r"automatik|automatic|mechanisch|mechanical|self.?winding|handaufzug", re.I)


def klartext(h):
    return htmlmod.unescape(re.sub(r"<[^>]+>", " ", h or ""))


def ist_uhr(titel, typ):
    if NICHT_UHR.search(titel or ""):
        return False
    return (typ or "").strip() in ("Uhren", "Uhr", "Armbanduhren") or bool(UHR_TITEL.search(titel or ""))


def entscheid(titel, typ, body):
    """→ ('quarz'|'mech'|None, grund). Reine Funktion (Selbsttest)."""
    if not ZEILE.search(body or ""):
        return None, "keine-zeile"
    if not ist_uhr(titel, typ):
        return None, "keine-uhr"
    rest = ZEILE.sub(r"\1\2", body)                 # die Zeile selbst («Akku») zählt nicht als Akku-Hinweis
    text = f"{titel} {klartext(rest)}"
    m = UHRWERK.search(body)
    werk = (m.group(1).strip() if m else "")
    if werk in ("Automatik", "Mechanisch"):
        return "mech", f"uhrwerk={werk}"
    if werk == "Quarz" or (not werk and QUARZ.search(text)):
        # Prüfer 16.12.: ohne Uhrwerk-Zeile entscheidet nicht der Titel allein — «Herren Sport Quarz Uhr» mit «Das mechanische
        # Uhrwerk …» im Text ist ein Widerspruch, kein Beleg für Quarz (Ratgeber-Link «Chronograph oder Automatik?» zählt nicht).
        if not werk and MECH.search(text.split("Passend dazu im Ratgeber")[0]):
            return None, "unklar-mechanisch-im-text"
        if AKKU_HINWEIS.search(text):
            return None, "akku-hinweis:" + AKKU_HINWEIS.search(text).group(0).lower()
        return "quarz", f"uhrwerk={werk or 'Text: Quarz'}"
    if not werk and MECH.search(titel or "") and not QUARZ.search(text):
        return "mech", "titel=mechanisch"
    return None, f"unklar:{werk or 'ohne-uhrwerk'}"


def neu_de(body, art):
    if art == "quarz":
        return ZEILE.sub(r"\1Batterie\2", body)
    if art == "mech":
        return ZEILE_LI.sub("", body)
    return body


def neu_fr(body, art):
    if not body:
        return body
    if art == "quarz":
        return ZEILE_FR.sub(r"\1Pile\2", body)
    if art == "mech":
        return ZEILE_FR_LI.sub("", body)
    return body


# ---------------------------------------------------------------- Shopify
def gql(q, v=None):
    from kaufwille_zeile import gql as _g
    return _g(q, v)


BULK = '{ products(query:"status:active") { edges { node { id handle title productType descriptionHtml } } } }'


def export():
    if os.path.exists(EXPORT) and time.time() - os.path.getmtime(EXPORT) < EXPORT_MAX_ALTER:
        return [json.loads(l) for l in open(EXPORT, encoding="utf-8") if l.strip()]
    d = gql("mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}", {"q": BULK})
    d = d["bulkOperationRunQuery"]
    if d["userErrors"]:
        raise RuntimeError("Bulk abgelehnt: " + str(d["userErrors"]))
    bid = d["bulkOperation"]["id"]
    for _ in range(240):
        time.sleep(10)
        c = gql("query($i:ID!){node(id:$i){... on BulkOperation{status url errorCode}}}", {"i": bid})["node"]
        if c["status"] == "COMPLETED":
            break
        if c["status"] in ("FAILED", "CANCELED"):
            raise RuntimeError(f"Bulk {c['status']} {c.get('errorCode')}")
    else:
        raise RuntimeError("Bulk Zeitgrenze")
    roh = urllib.request.urlopen(c["url"], timeout=600).read().decode("utf-8") if c.get("url") else ""
    open(EXPORT + ".tmp", "w", encoding="utf-8").write(roh)
    os.replace(EXPORT + ".tmp", EXPORT)
    alle = [json.loads(l) for l in roh.splitlines() if l.strip()]
    soll = gql('{productsCount(query:"status:active",limit:null){count}}')["productsCount"]["count"]
    if len(alle) < 0.97 * soll:
        raise RuntimeError(f"Export unvollständig: {len(alle)} von {soll}")
    return alle


def kandidaten(alle):
    zaehl = {"quarz": [], "mech": []}
    gruende = {}
    for p in alle:
        art, grund = entscheid(p.get("title"), p.get("productType"), p.get("descriptionHtml"))
        if art:
            zaehl[art].append(p)
        elif grund not in ("keine-zeile", "keine-uhr"):
            k = grund.split(":")[0] + (":" + grund.split(":")[1] if grund.startswith("akku") else "")
            gruende[k] = gruende.get(k, 0) + 1
    return zaehl, gruende


def messen():
    try:
        z, g = kandidaten(export())
    except Exception as e:  # noqa: BLE001
        print(f"UHR-STROM: unklar ({str(e)[:80]})")
        return 2
    n = len(z["quarz"]) + len(z["mech"])
    print(f"UHR-STROM: {'⚠️ ' if n else ''}{len(z['quarz'])} Quarzuhren mit «Batterie/Akku», {len(z['mech'])} mechanische mit Stromzeile"
          f" · bewusst gelassen: {', '.join(f'{k} {v}' for k, v in sorted(g.items(), key=lambda x: -x[1])[:6]) or '–'}")
    return 1 if n else 0


Q1 = '''query($id:ID!){product(id:$id){id handle title productType status descriptionHtml}
 translatableResource(resourceId:$id){translatableContent{key digest} translations(locale:"fr"){key value outdated}}}'''


def schreiben(argv):
    scharf = os.environ.get("SCHARF") == "1" and "--schreiben" in argv
    deckel = int(argv[argv.index("--deckel") + 1]) if "--deckel" in argv else 10 ** 6
    z, g = kandidaten(export())
    liste = (z["mech"] + z["quarz"])[:deckel]
    print(f"{'SCHREIBEN' if scharf else 'TROCKENLAUF'}: {len(z['quarz'])} Quarz, {len(z['mech'])} mechanisch; dieser Lauf {len(liste)} · gelassen {g}")
    for p in liste[:6]:
        art, grund = entscheid(p["title"], p.get("productType"), p["descriptionHtml"])
        print(f"  Beispiel {art:5} {grund:24} {p['handle'][:60]}")
    if not scharf:
        return 0
    ok = fr_ok = fr_alt = fehl = 0
    for p in liste:
        try:
            d = gql(Q1, {"id": p["id"]})
            live = d["product"]
            if not live or live["status"] != "ACTIVE":
                continue
            art, grund = entscheid(live["title"], live.get("productType"), live["descriptionHtml"])
            if not art:
                continue
            neu = neu_de(live["descriptionHtml"], art)
            fr = {t["key"]: t for t in (d["translatableResource"] or {}).get("translations") or []}
            frb = fr.get("body_html")
            with open(SICHERUNG, "a", encoding="utf-8") as f:
                f.write(json.dumps({"zeit": time.strftime("%FT%TZ", time.gmtime()), "id": live["id"], "handle": live["handle"], "art": art,
                                    "body": live["descriptionHtml"], "neu": neu, "fr_body": frb["value"] if frb else None,
                                    "fr_outdated": frb["outdated"] if frb else None}, ensure_ascii=False) + "\n")
            r = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{descriptionHtml} userErrors{message}}}',
                    {"p": {"id": live["id"], "descriptionHtml": neu}})["productUpdate"]
            if r["userErrors"]:
                raise RuntimeError(str(r["userErrors"]))
            # Rücklesen per product(id:) — der Suchindex hinkt nach
            zur = gql('query($id:ID!){product(id:$id){descriptionHtml}}', {"id": live["id"]})["product"]["descriptionHtml"]
            if ZEILE.search(zur):
                raise RuntimeError("Rücklesen: Zeile steht noch")
            ok += 1
            if frb and "Batterie/accumulateur" in frb["value"]:
                if frb["outdated"]:
                    fr_alt += 1
                else:
                    dig = {c["key"]: c["digest"] for c in gql(Q1, {"id": live["id"]})["translatableResource"]["translatableContent"]}
                    e = gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}',
                            {"id": live["id"], "t": [{"locale": "fr", "key": "body_html", "value": neu_fr(frb["value"], art),
                                                      "translatableContentDigest": dig["body_html"]}]})["translationsRegister"]["userErrors"]
                    if e:
                        raise RuntimeError("FR: " + str(e))
                    fr_ok += 1
            elif frb and not frb["outdated"]:
                # FR ohne die Zeile: unverändert mit frischem Digest neu registrieren, sonst gilt sie nach unserem DE-Schreiben als veraltet
                dig = {c["key"]: c["digest"] for c in gql(Q1, {"id": live["id"]})["translatableResource"]["translatableContent"]}
                gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}',
                    {"id": live["id"], "t": [{"locale": "fr", "key": "body_html", "value": frb["value"], "translatableContentDigest": dig["body_html"]}]})
        except Exception as e:  # noqa: BLE001
            fehl += 1
            print(f"  FEHLER {p['handle'][:50]}: {str(e)[:120]}", flush=True)
    print(f"FERTIG: {ok} geschrieben und zurückgelesen · FR {fr_ok} nachgeführt, {fr_alt} FR schon veraltet (nicht angefasst) · {fehl} Fehler")
    return 1 if fehl else 0


def zurueck():
    if os.environ.get("SCHARF") != "1":
        print("TROCKENLAUF (SCHARF=1 für echtes Zurückstellen)")
    n = 0
    for l in open(SICHERUNG, encoding="utf-8"):
        s = json.loads(l)
        cur = gql('query($id:ID!){product(id:$id){descriptionHtml}}', {"id": s["id"]})["product"]["descriptionHtml"]
        if cur != s["neu"]:
            print(f"  übersprungen (seither verändert): {s['handle']}")
            continue
        n += 1
        if os.environ.get("SCHARF") == "1":
            gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {"p": {"id": s["id"], "descriptionHtml": s["body"]}})
    print(f"zurück: {n}")


def selbsttest():
    f = 0

    def ok(name, ist, soll):
        nonlocal f
        if ist != soll:
            f += 1
        print(("  ✓ " if ist == soll else "  ✗ ") + f"{name}: {ist!r}" + ("" if ist == soll else f" (soll {soll!r})"))

    li = lambda k, v: f"<li>\n<strong>{k}:</strong> {v}</li>\n"  # noqa: E731
    quarz = "<p>Quarzuhr.</p><ul>" + li("Uhrwerk", "Quarz") + li("Anzeige", "Analog (Zeiger)") + li("Stromversorgung", "Batterie/Akku") + "</ul>"
    ok("Quarzuhr mit Uhrwerk-Zeile", entscheid("Herren Quarzuhr mit Chronograph", "Uhren", quarz)[0], "quarz")
    ok("→ Batterie", "Batterie</li>" in neu_de(quarz, "quarz") and "Akku" not in neu_de(quarz, "quarz"), True)
    ohne = "<p>Präzises Quarzwerk.</p><ul>" + li("Material", "Metall") + li("Stromversorgung", "Batterie/Akku") + "</ul>"
    ok("Quarz nur im Text (kein Uhrwerk-Feld)", entscheid("Multifunktionale Sport-Chronograph Uhr", "Uhren", ohne)[0], "quarz")
    mech = "<ul>" + li("Uhrwerk", "Automatik") + li("Stromversorgung", "Batterie/Akku") + li("Lieferumfang", "1 × Uhr") + "</ul>"
    ok("Automatik → Zeile weg", entscheid("Automatische Skelett-Herrenuhr", "Uhren", mech)[0], "mech")
    ok("Zeile weg, Rest bleibt", ("Stromversorgung" in neu_de(mech, "mech"), "Lieferumfang" in neu_de(mech, "mech")), (False, True))
    ok("Titel mechanisch ohne Uhrwerk-Feld", entscheid("Mechanische Armbanduhr mit grossem Zifferblatt", "Uhren",
                                                       "<ul>" + li("Stromversorgung", "Batterie/Akku") + "</ul>")[0], "mech")
    ok("Smartwatch bleibt", entscheid("Smartwatch «Vital» · Fitness & Anrufe", "Uhren", quarz)[0], None)
    dig = "<ul>" + li("Uhrwerk", "Quarz") + li("Anzeige", "Analog + Digital") + li("Stromversorgung", "Batterie/Akku") + "</ul>"
    ok("Analog + Digital bleibt", entscheid("Sportuhr Quarz", "Uhren", dig)[0], None)
    usb = "<p>Quarzwerk, Laden per USB-Kabel.</p><ul>" + li("Stromversorgung", "Batterie/Akku") + "</ul>"
    ok("USB-Laden im Text bleibt", entscheid("Damenuhr Quarz", "Uhren", usb)[0], None)
    ok("Spieluhr ist keine Uhr", entscheid("Mini-Spieluhr Nähmaschine Retro", "Uhren", mech)[0], None)
    ok("Nicht-Uhr (Lampe)", entscheid("LED-Nachtlicht", "Beleuchtung", quarz)[0], None)
    ok("ohne Zeile nichts", entscheid("Herrenuhr Quarz", "Uhren", "<p>Quarz</p>")[0], None)
    ok("«Leuchtzeiger» ist kein LED-Hinweis", entscheid("Quarzuhr", "Uhren", quarz.replace("Quarzuhr.", "Leuchtzeiger, Kalender."))[0], "quarz")
    ok("Akku-Wort der Zeile selbst zählt nicht", entscheid("Quarzuhr", "Uhren", quarz)[1], "uhrwerk=Quarz")
    ok("Titel Automatik, Text Quarz, ohne Uhrwerk → unklar", entscheid("Automatik-Look Uhr", "Uhren", ohne)[0], None)
    widersp = "<p>Das mechanische Uhrwerk sorgt für Präzision.</p><ul>" + li("Stromversorgung", "Batterie/Akku") + "</ul>"
    ok("Titel Quarz, Text mechanisch, ohne Uhrwerk → unklar", entscheid("Herren Sport Quarz Uhr", "Uhren", widersp)[0], None)
    ok("Titel mechanisch + Quarz → unklar", entscheid("Mechanische Herren-Uhr mit Kalenderquarz", "Uhren", ohne)[0], None)
    rat = ohne.replace("</ul>", "</ul><p>📖 Passend dazu im Ratgeber: Chronograph oder Automatik? Uhrwerke verstehen</p>")
    ok("Ratgeber-Link «Automatik» zählt nicht", entscheid("Sportliche Herren-Quarzuhr mit Chronograph", "Uhren", rat)[0], "quarz")
    fr = "<ul><li>\n<strong>Alimentation :</strong> Batterie/accumulateur</li>\n<li>\n<strong>Poids :</strong> env. 80 g</li></ul>"
    ok("FR Quarz → Pile", "Pile</li>" in neu_fr(fr, "quarz"), True)
    ok("FR mech → Zeile weg", ("Alimentation" in neu_fr(fr, "mech"), "Poids" in neu_fr(fr, "mech")), (False, True))
    ok("idempotent", neu_de(neu_de(quarz, "quarz"), "quarz"), neu_de(quarz, "quarz"))
    print("alle Fälle bestanden" if not f else f"{f} FEHLER")
    return 1 if f else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--messen" in a:
        sys.exit(messen())
    if "--zurueck" in a:
        sys.exit(zurueck())
    if "--plan" in a or "--schreiben" in a:
        sys.exit(schreiben(a))
    print(__doc__)
