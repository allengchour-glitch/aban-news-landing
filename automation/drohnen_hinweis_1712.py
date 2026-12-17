#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""drohnen_hinweis_1712.py — BAZL-Hinweis «keine EU-Klassenkennzeichnung (C0–C4)» auf jede AKTIVE Drohnen-Produktseite (17.12.2026,
Betreiber «ja», Bericht dropship/DROHNEN-HINWEIS-1712.md).

ANLASS: Kundenanruf zu Drohnen (Registrierung/Flugerlaubnis). Die Seiten tragen seit 13.12. den Block «Vor dem Kauf» (<!--lx-drohnen-hinweis-->)
und seit 14.12. den Flugwetter-Hinweis; was fehlte: dass unsere Drohnen KEINE EU-Klassenkennzeichnung haben und das BAZL regelt, wo sie fliegen.

WAS: Block mit Marke <!-- LX-DROHNE-BAZL-1712 --> direkt nach dem ersten </p> (ohne </p>: am Anfang). Idempotent über die Marke.
Hat das Produkt eine FR-Übersetzung von body_html, wird die französische Fassung an derselben Stelle ergänzt und mit dem NEUEN
Digest registriert (sonst wäre sie veraltet). Nennt ein Text ausdrücklich eine C-Klasse (C0/C1/C2 …) → KEIN Hinweis, im Bericht.

KLASSIERUNG (Titel, Wortgrenzen, deutsche Komposita):
  · Kopf = Titel bis zum ersten « mit », « im », « in », « für », « und », « · », « – », «,» (Nebensätze beschreiben, der Kopf benennt).
  · DROHNE, wenn ein Kopf-Wort als LETZTER Kompositumteil drohne/drone/quadcopter/quadrocopter/uav ist («4K-Drohne», «Flugdrohne»,
    «Vogel-Drohne», «Profi-UAV») oder «Drohnenflieger»/«Drohnen-Set» heisst — und kein Kopf-Teil ein Zubehör-Nomen ist (Akku, Propeller,
    Koffer, Tasche, Rucksack, Bag, Ständer, Halterung, Rahmen …).
  · «Drohnen-Akku», «Drohnenkoffer», «Drohnenpropeller»: «drohnen» ist ERSTER Teil → kein Drohnen-Kopf → ZUBEHÖR.
  · «Propeller für Mini-Drohne»: die Drohne steht hinter «für» → Kopf «Propeller» → ZUBEHÖR.
  · «Dröhnender Lautsprecher»: ö ≠ o → nichts.

  python3 automation/drohnen_hinweis_1712.py --selbsttest     # offline: Kanarien + Mutationsprobe je Schutzbedingung
  python3 automation/drohnen_hinweis_1712.py --trocken        # misst, listet, schreibt nichts
  python3 automation/drohnen_hinweis_1712.py --scharf         # Sicherung dropship/_drohnen_hinweis_vor_1712.json, schreibt, liest jede Seite zurück
  python3 automation/drohnen_hinweis_1712.py --zurueck <gid>  # stellt DE (und FR, falls gesichert) aus der Sicherung wieder her
  python3 automation/drohnen_hinweis_1712.py --wache          # liest nur; «DROHNEN-HINWEIS: ok n/n» oder «⚠️ …»; Exit 0 ok · 2 Befund · 3 unklar
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "_drohnen_hinweis_vor_1712.json")

MARKE = "<!-- LX-DROHNE-BAZL-1712 -->"
_STIL = 'style="background:#fff8e6;border:1px solid #f0d58a;border-radius:10px;padding:11px 14px;margin:12px 0;font-size:14px;line-height:1.5;"'
BLOCK_DE = (MARKE + '<div ' + _STIL + '><strong>✈️ Wichtig vor dem ersten Flug (Schweiz):</strong> Diese Drohne hat '
            '<strong>keine EU-Klassenkennzeichnung (C0–C4)</strong>. Ob und wo du sie draussen fliegen darfst, regelt das Bundesamt für '
            'Zivilluftfahrt (BAZL) – bitte vor dem Flug auf bazl.admin.ch (Rubrik «Drohnen») prüfen. Für Drohnen mit Kamera ist die '
            'Registrierung als Pilot auf UAS.gate Pflicht, ab 250 g zusätzlich der Online-Test A1/A3 und eine Haftpflichtversicherung.</div>')
BLOCK_FR = (MARKE + '<div ' + _STIL + '><strong>✈️ Important avant le premier vol (Suisse) :</strong> ce drone ne porte '
            '<strong>aucune marque de classe UE (C0–C4)</strong>. Où et s\'il peut voler en extérieur relève de l\'Office fédéral de '
            'l\'aviation civile (OFAC) – vérifiez sur bazl.admin.ch (rubrique « Drones ») avant de voler. Pour un drone avec caméra, '
            'l\'enregistrement en tant que pilote sur UAS.gate est obligatoire ; dès 250 g, également le test en ligne A1/A3 et une '
            'assurance responsabilité civile.</div>')

SUCHE = ("status:active AND (title:*drohne* OR title:*Drohne* OR title:*drone* OR title:*Drone* OR title:*Quadcopter* OR title:*quadcopter* "
         "OR title:*Quadrocopter* OR title:*quadrocopter* OR title:*FPV* OR title:*UAV* OR product_type:*Drohne* OR product_type:*Drone* "
         "OR tag:*drohne* OR tag:*drone* OR tag:*quadcopter* OR tag:*quadrocopter* OR tag:*fpv* OR tag:*uav*)")

# PRÜFER 17.12.: Quadrocopter, deren Titel kein Drohnen-Wort trägt («Fluggerät», «Helikopter», «Vier-Achsen-Flugzeug») — per Bild
# (Kontaktbogen) und CJ-Text als Drohne bestätigt. Die Titel-Regel kann sie nicht finden; sie werden hier fest mitgemessen.
ZUSATZ_DROHNEN = {
    "gid://shopify/Product/16732272984455",   # Vier-Achsen-Fernsteuerungs-Flugzeug-Spielzeug (2 Kameras, 344–381 g)
    "gid://shopify/Product/15495731151233",   # F181 Smart Glare UFO Ferngesteuertes Fluggerät (Karton «Light Drone»)
    "gid://shopify/Product/15496357642625",   # Mini-Falt-Helikopter mit Kamera (Bild «PRO Quadcopter»)
    "gid://shopify/Product/15447565664641",   # Ferngesteuertes Fluggerät mit Hindernisvermeidung (Quadrocopter mit Kamera)
    "gid://shopify/Product/15490909405569",   # Faltbares Fluggerät (4K-Kamera, 1000 m Reichweite)
}

# Schutzbedingungen (für die Mutationsprobe einzeln abschaltbar)
AUS = set()
KOPF_TRENNER = re.compile(r"\s+(?:mit|im|in|für|fuer|und|inkl\.?)\s+|\s*[·–—,(]\s*", re.I)
DROHNE_ENDE = re.compile(r"^[a-zäöüß0-9]*(?:drohne|drone|quadcopter|quadrocopter|uav)$")   # letzter Kompositumteil
DROHNE_GANZ = {"drohnenflieger", "drohnen-set"}
NACHSILBE_OK = {"spielzeug"}
ZUBEHOER_TEIL = re.compile(
    r"^(?:\w*akkus?|\w*batterie\w*|\w*propeller\w*|rotorbl\w*|\w*koffer|\w*taschen?|\w*rucksack|bag|box|\w*ständer|\w*halterung|\w*halter|"
    r"\w*ladeger\w*t|\w*lader|\w*lautsprecher|megaphon|landeplatz|abwurf\w*|warnleucht\w*|\w*rahmen|frame|flugsteuerung|flugcontroller|"
    r"empfänger|\w*chip|monitor|antenne|filter\w*|\w*abdeckung|\w*schutz\w*|gimbal|motor|ersatz\w*|fernbedienung|paddle|blade|zubehör|"
    r"schwenkarm|kabel|brille|goggles)$")
SIGNAL = re.compile(r"drohn|drone|quadcopter|quadrocopter|\buav\b|\bfpv\b|\bdji\b|mavic", re.I)   # ö bleibt ö: «Dröhnend» trifft nicht
C_KLASSE = re.compile(r"(?:klasse|class|label|kennzeichnung|klassenkennzeichnung|zertifi\w*|certif\w*)\W{0,12}c\s?[0-6]\b"
                      r"|\bc[0-6]\W{0,4}(?:klasse|class|label|zertifi\w*|certif\w*)", re.I)


def kopf(titel):
    t = titel or ""
    if "fuer" not in AUS:
        t = KOPF_TRENNER.split(t, maxsplit=1)[0]
    return t


def klasse(titel):
    """'drohne' | 'zubehoer' | 'nichts'."""
    t = titel or ""
    if not SIGNAL.search(t):
        return "nichts"
    woerter = [w.strip(".,;:!?\"'«»()").lower() for w in kopf(t).split()]
    woerter = [w for w in woerter if w]
    # Zubehör-Nomen zählt nur im LETZTEN Kopf-Wort (das Grundwort benennt das Produkt): «X2000 Gimbal 4K Drohne» = Drohne,
    # «2S Drone Blue Schulter-Messenger Bag» = Tasche.
    teile = [p for p in (woerter[-1].split("-") if woerter else []) if p]
    ist_drohne = False
    for w in woerter:
        if w in DROHNE_GANZ:
            ist_drohne = True
        stuecke = [p for p in w.split("-") if p]
        while len(stuecke) > 1 and stuecke[-1] in NACHSILBE_OK:   # «Quadrocopter-Spielzeug» = Drohne als Spielzeug
            stuecke = stuecke[:-1]
        letzte = stuecke[-1] if stuecke else ""
        if "kompositum" in AUS:
            if re.search(r"drohne|drone|quadcopter|quadrocopter|uav", w):
                ist_drohne = True
        elif DROHNE_ENDE.match(letzte):
            ist_drohne = True
    if ist_drohne and "zubehoer" not in AUS and any(ZUBEHOER_TEIL.match(p) for p in teile):
        return "zubehoer"
    return "drohne" if ist_drohne else "zubehoer"


def nennt_c_klasse(html):
    if "cklasse" in AUS:
        return False
    h = html or ""
    if "eigenblock" not in AUS:   # unser eigener Block nennt «Klassenkennzeichnung (C0–C4)» — er darf sich nicht selbst ausschliessen
        h = re.sub(re.escape(MARKE) + r"<div[^>]*>.*?</div>", " ", h, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", h)
    return bool(C_KLASSE.search(text))


def einsetzen(html, block):
    """(neues_html, geaendert). Block direkt nach dem ersten </p>; ohne </p> am Anfang. Idempotent über MARKE."""
    h = html or ""
    if MARKE in h and "marke" not in AUS:
        return h, False
    if "absatz" in AUS:
        return h + block, True
    i = h.find("</p>")
    if i < 0:
        return block + h, True
    i += len("</p>")
    return h[:i] + block + h[i:], True


# ---------------------------------------------------------------- Selbsttest
KANARIEN = [
    ("Faltbare 4K-Drohne", "drohne"),
    ("Drohnen-Akku 3er-Set", "zubehoer"),
    ("Propeller für Mini-Drohne", "zubehoer"),
    ("Drohnenkoffer", "zubehoer"),
    ("Dröhnender Lautsprecher", "nichts"),
    ("Mini-Drohne im Koffer-Design", "drohne"),
    ("Mini Quadrocopter mit Schutzring", "drohne"),
    ("Falteste Flugdrohne", "drohne"),
    ("Fliegende Vogel-Drohne", "drohne"),
    ("Profi-UAV mit HD-Kamera", "drohne"),
    ("Faltbarer Drohnenflieger", "drohne"),
    ("Faltbares Drohnen-Set", "drohne"),
    ("K900 MAX Drohne mit Bildschirm-Fernbedienung und Hinderniserkennung · 3 Akkus", "drohne"),
    ("X13 Quadcopter Fernbedienungs-Helikopter", "drohne"),
    ("3-in-1 RC Drohne, Landfahrzeug & Boot", "drohne"),
    ("Kamera-Drohne für Kinder", "drohne"),
    ("Flugcontroller F7 für Drohnen", "zubehoer"),
    ("GPS-Chip für Drohnen", "zubehoer"),
    ("Drohnenpropeller", "zubehoer"),
    ("Drohnen-Rucksack mit Hartschale", "zubehoer"),
    ("2S Drone Blue Schulter-Messenger Bag", "zubehoer"),
    ("Umhängetasche für Drohne und Zubehör", "zubehoer"),
    ("Drohnen-Display-Ständer", "zubehoer"),
    ("Propellerschutz für 5-Zoll-FPV-Drohnen · 4 Stück", "zubehoer"),
    ("FPV-Monitor 4,3 Zoll mit DVR", "zubehoer"),
    ("Filterset für DJI Mavic", "zubehoer"),
    ("Herren-Jacke", "nichts"),
    ("X2000 Gimbal 4K Drohne", "drohne"),
    ("F69 ferngesteuertes Quadrocopter-Spielzeug", "drohne"),
    ("Drohnen-Landelicht", "zubehoer"),   # nur die Kompositum-Regel fängt das (kein Zubehör-Nomen in der Liste)
    ("Drohnenfernsteuerung", "zubehoer"),
]
HTML_KANARIEN = [
    # (html, block, erwartet_geaendert, erwartet_index_der_marke_relativ)
    ("<p>A</p><p>B</p>", True, "<p>A</p>" + "{B}" + "<p>B</p>"),
    ("<!-- ls-var-v1 --><p>A</p>", True, "<!-- ls-var-v1 --><p>A</p>{B}"),
    ("Text ohne Absatz", True, "{B}Text ohne Absatz"),
    ("<p>A</p>" + MARKE + "<div>x</div>", False, "<p>A</p>" + MARKE + "<div>x</div>"),
]
C_KANARIEN = [
    ("<p>Drohne mit EU-Klasse C0, unter 250 g.</p>", True),
    ("<p>Class C1 certified.</p>", True),
    ("<p>C0-Klasse</p>", True),
    ("<p>Ausführung A hat 1 Akku, B 2, C 3 und D 4</p>", False),
    ("<p>ToolkitRC C4 ist ein Ladegerät</p>", False),
    ("<p>Drohne</p>" + BLOCK_DE, False),          # eigener Block ist kein C-Klassen-Beleg
    ("<p>Drohne</p>" + BLOCK_FR, False),
]


def kanarien_fehler():
    f = []
    for t, soll in KANARIEN:
        ist = klasse(t)
        if ist != soll:
            f.append(f"klasse({t!r})={ist} soll {soll}")
    for html, soll_g, soll in HTML_KANARIEN:
        neu, g = einsetzen(html, "{B}")
        if g != soll_g or neu != soll:
            f.append(f"einsetzen({html!r}) -> {neu!r},{g}")
    neu, g = einsetzen(einsetzen("<p>x</p>", BLOCK_DE)[0], BLOCK_DE)
    if g or neu.count(MARKE) != 1:
        f.append("Idempotenz verletzt")
    for html, soll in C_KANARIEN:
        if nennt_c_klasse(html) != soll:
            f.append(f"nennt_c_klasse({html!r}) soll {soll}")
    if "C0–C4" not in BLOCK_DE or "UAS.gate" not in BLOCK_DE or "aucune marque de classe UE" not in BLOCK_FR:
        f.append("Blocktext unvollständig")
    return f


def selbsttest():
    f = kanarien_fehler()
    if f:
        print("SELBSTTEST ROT:\n  " + "\n  ".join(f))
        return 1
    # Mutationsprobe: jede Schutzbedingung einzeln abschalten → mindestens eine Kanarie muss rot werden
    bedingungen = ["fuer", "kompositum", "zubehoer", "cklasse", "eigenblock", "marke", "absatz"]
    tot = []
    for b in bedingungen:
        AUS.clear(); AUS.add(b)
        try:
            n = len(kanarien_fehler())
        except Exception:
            n = 1
        finally:
            AUS.clear()
        if n == 0:
            tot.append(b)
    if tot:
        print("SELBSTTEST ROT: Mutationsprobe überlebt (Schutz ohne Kanarie): " + ", ".join(tot))
        return 1
    print(f"SELBSTTEST GRÜN: {len(KANARIEN)} Titel-Kanarien, {len(HTML_KANARIEN)} Einsetz-Kanarien, {len(C_KANARIEN)} C-Klassen-Kanarien, "
          f"Mutationsprobe {len(bedingungen)}/{len(bedingungen)} erkannt")
    return 0


# ---------------------------------------------------------------- Shopify
def _gql():
    from kaufwille_zeile import gql   # Eimer-Etikette (nachlauf) steckt im Helfer
    return gql


def messen():
    gql = _gql()
    out, cur = {}, None
    while True:
        r = gql('query($q:String!,$a:String){products(first:100,query:$q,after:$a){pageInfo{hasNextPage endCursor} '
                'nodes{id handle title productType status descriptionHtml}}}', {"q": SUCHE, "a": cur})["products"]
        for n in r["nodes"]:
            if n["status"] == "ACTIVE":
                out[n["id"]] = n
        if not r["pageInfo"]["hasNextPage"]:
            break
        cur = r["pageInfo"]["endCursor"]
    zr = gql('query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title productType status descriptionHtml}}}',
             {"i": sorted(ZUSATZ_DROHNEN)})["nodes"]
    for n in zr:
        if n and n.get("status") == "ACTIVE":
            out[n["id"]] = n
    prod = sorted(out.values(), key=lambda p: p["title"])
    dr = [p for p in prod if klasse(p["title"]) == "drohne" or p["id"] in ZUSATZ_DROHNEN]
    zu = [p for p in prod if not (klasse(p["title"]) == "drohne" or p["id"] in ZUSATZ_DROHNEN)]
    return dr, zu


def fr_lesen(gid):
    r = _gql()('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest value} translations(locale:"fr"){key value outdated}}}',
               {"i": gid})["translatableResource"]
    dig = next((c["digest"] for c in r["translatableContent"] if c["key"] == "body_html"), None)
    fr = next((t for t in r["translations"] if t["key"] == "body_html"), None)
    return dig, fr


def bericht_zeilen(dr, zu):
    print(f"Gemessen: {len(dr) + len(zu)} aktive Produkte mit Drohnen-Signal · Drohnen {len(dr)} · Zubehör/anderes {len(zu)}")
    for p in dr:
        st = "C-KLASSE" if nennt_c_klasse(p["descriptionHtml"]) else ("hat Marke" if MARKE in (p["descriptionHtml"] or "") else "neu")
        print(f"  DROHNE  [{st:9}] {p['title'][:90]}")
    for p in zu:
        print(f"  ZUBEHÖR             {p['title'][:90]}")


def trocken():
    dr, zu = messen()
    bericht_zeilen(dr, zu)
    neu = [p for p in dr if MARKE not in (p["descriptionHtml"] or "") and not nennt_c_klasse(p["descriptionHtml"])]
    print(f"Würde schreiben: {len(neu)}")
    return 0


def scharf():
    gql = _gql()
    dr, zu = messen()
    bericht_zeilen(dr, zu)
    ziele = [p for p in dr if MARKE not in (p["descriptionHtml"] or "") and not nennt_c_klasse(p["descriptionHtml"])]
    sich = json.load(open(SICHERUNG, encoding="utf-8")) if os.path.exists(SICHERUNG) else {}
    # 1) Sicherung VOR jedem Schreiben (DE + FR), Datei sofort schreiben
    for p in ziele:
        if p["id"] in sich:
            continue
        _, fr = fr_lesen(p["id"])
        sich[p["id"]] = {"handle": p["handle"], "title": p["title"], "descriptionHtml": p["descriptionHtml"],
                         "fr_body_html": fr["value"] if fr else None}
        time.sleep(0.2)
    with open(SICHERUNG, "w", encoding="utf-8") as fh:
        json.dump(sich, fh, ensure_ascii=False, indent=1)
    ok = fr_ok = fehler = 0
    for p in ziele:
        neu, g = einsetzen(p["descriptionHtml"], BLOCK_DE)
        if not g:
            continue
        r = gql('mutation($i:ProductInput!){productUpdate(input:$i){product{descriptionHtml} userErrors{field message}}}',
                {"i": {"id": p["id"], "descriptionHtml": neu}})["productUpdate"]
        if r["userErrors"]:
            fehler += 1; print("  FEHLER", p["title"], r["userErrors"]); continue
        # Zurücklesen
        zur = gql('query($i:ID!){product(id:$i){descriptionHtml}}', {"i": p["id"]})["product"]["descriptionHtml"] or ""
        if zur.count(MARKE) != 1:
            fehler += 1; print("  RÜCKLESEN ROT", p["title"]); continue
        ok += 1
        # FR
        alt_fr = sich.get(p["id"], {}).get("fr_body_html")
        if alt_fr:
            dig, _ = fr_lesen(p["id"])
            neu_fr, gf = einsetzen(alt_fr, BLOCK_FR)
            if gf and dig:
                rr = gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}',
                         {"i": p["id"], "t": [{"locale": "fr", "key": "body_html", "value": neu_fr, "translatableContentDigest": dig}]})
                ue = rr["translationsRegister"]["userErrors"]
                _, fr = fr_lesen(p["id"])
                if ue or not fr or MARKE not in (fr["value"] or "") or fr.get("outdated"):
                    fehler += 1; print("  FR ROT", p["title"], ue)
                else:
                    fr_ok += 1
        time.sleep(0.4)
    print(f"Geschrieben+zurückgelesen: {ok}/{len(ziele)} DE · FR ergänzt {fr_ok} · Fehler {fehler}")
    return 0 if fehler == 0 else 2


def zurueck(gid):
    gql = _gql()
    sich = json.load(open(SICHERUNG, encoding="utf-8"))
    d = sich.get(gid)
    if not d:
        print("nicht in der Sicherung:", gid); return 3
    r = gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}', {"i": {"id": gid, "descriptionHtml": d["descriptionHtml"]}})
    print("DE zurück:", r["productUpdate"]["userErrors"] or "ok")
    if d.get("fr_body_html"):
        dig, _ = fr_lesen(gid)
        rr = gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}',
                 {"i": gid, "t": [{"locale": "fr", "key": "body_html", "value": d["fr_body_html"], "translatableContentDigest": dig}]})
        print("FR zurück:", rr["translationsRegister"]["userErrors"] or "ok")
    return 0


def wache():
    try:
        dr, _ = messen()
    except Exception as e:
        print(f"DROHNEN-HINWEIS: unklar ({str(e)[:80]})"); return 3
    pflicht = [p for p in dr if not nennt_c_klasse(p["descriptionHtml"])]
    ohne = [p for p in pflicht if MARKE not in (p["descriptionHtml"] or "")]
    if not pflicht:
        print("DROHNEN-HINWEIS: unklar (0 aktive Drohnen gefunden — Suche kaputt?)"); return 3
    if ohne:
        print(f"DROHNEN-HINWEIS: ⚠️ {len(ohne)} aktive Drohne(n) ohne BAZL-Hinweis · " + " · ".join(p["title"][:40] for p in ohne[:4])
              + " → python3 automation/drohnen_hinweis_1712.py --scharf")
        return 2
    print(f"DROHNEN-HINWEIS: ok {len(pflicht)}/{len(pflicht)}")
    return 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--trocken" in argv:
        return trocken()
    if "--scharf" in argv:
        return scharf()
    if "--zurueck" in argv:
        i = argv.index("--zurueck")
        return zurueck(argv[i + 1]) if i + 1 < len(argv) else 3
    if "--wache" in argv:
        return wache()
    print(__doc__); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
