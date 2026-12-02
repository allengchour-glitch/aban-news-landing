#!/usr/bin/env python3
"""suche_wache.py — misst täglich, ob die Shop-Suche die volumenstärksten Suchbegriffe (Semrush CH) trifft (05.10.2026).

ANLASS (12-h-Fixlauf Punkt 11): Kein Werkzeug prüfte die Suchfunktion. Die erste Messung zeigte: Treffer gibt es
immer (26/26 Begriffe je 10 Vorschläge), das Problem ist die RELEVANZ oben — «schuhe» zeigte 9 Schulrucksäcke
(Shopify korrigiert «schuhe» zu «schule»), «teppich» 43 Wandteppiche über ein falsches Suchwort-Tag.

WAS ES MISST (nur lesend, Storefront, kein Admin-Token nötig)
  je Begriff: /search/suggest.json (Produkte, 10) + Kollektionen (4)
  «fremd oben» = unter den ersten 3 Produkten ist keines, dessen Titel den Wortstamm des Begriffs trägt
  (Stamm = Begriff ohne Plural-Endung, Umlaute normalisiert; bei Mehrwort-Begriffen genügt ein Wort).
  Schwelle: «fremd» = weniger als 2 der ersten 3 Titel tragen den Stamm (oder einen Alias aus ALIAS).
  02.12.2026 kalibriert: 4 von 5 gemeldeten Begriffen waren Fehlalarme der Wortstamm-Prüfung («uhren»: Titel sagen «Uhr»,
  «adventskalender»: Titel sagen «Weihnachtskalender», «halloween»: Titel sagen «Kostüm», «geschenkideen»: Oberbegriff) —
  Lärm in jeder Aufseher-Zeile versteckt den echten Fund («pool»: das Such-Dropdown zeigt Nagel-Polygel).
    python3 automation/suche_wache.py               misst live (Storefront, schreibt das Ledger)
    python3 automation/suche_wache.py --selbsttest  prüft die Bewertung ohne Netz und ohne Ledger
AMPEL  «SUCHE: 26 Begriffe · 0 ohne Treffer · 3 fremd oben (schuhe, webcam, pool) · 7 ohne Kollektion»
Ledger dropship/_suche_wache.tsv (Datum, Begriff, Treffer, fremd, Kollektionen, Top-3) — Verlauf, nie überschrieben.
Bericht der Erstmessung + Massnahmen: dropship/SUCHE-2026-10-05.md.
"""
import datetime as dt, json, os, re, subprocess, sys, time, urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LEDGER = os.path.join(REPO, "dropship", "_suche_wache.tsv")
# Die 26 volumenstärksten Begriffe aus dropship/semrush/ (05.10.2026; «tasch» = Fragment, «luxury for you» = Fremdmarke raus).
BEGRIFFE = ["geschenkideen", "nintendo switch", "adventskalender", "halloween", "staubsauger", "uhren", "webcam",
            "elektronik", "3d drucker", "bikini", "gaming pc", "kaffeemaschine", "parfum", "schuhe", "t-shirt",
            "teppich", "bettwäsche", "kopfhörer", "pool", "powerbank", "smartwatch", "sneaker", "ventilator",
            "vorhänge", "dirndl", "aquarium",
            "spiegel"]   # 02.12.2026: zweites Dropdown-Opfer der Anfrage-Umschreibung (4× Spielkonsole), Ergebnisseite richtig
# Begriffe, bei denen das Sortiment nur Zubehör führt — Titel tragen den Begriff nicht, die Treffer sind trotzdem richtig.
NUR_ZUBEHOER = {"3d drucker": "", "gaming pc": "gaming", "nintendo switch": "switch", "elektronik": "",
                # Oberbegriff: Titel tragen «Geschenkideen» nie; die Relevanz sichern die Such-Boost-Familien geschenk-frau/-mann/wichteln.
                "geschenkideen": ""}
# Begriffe, die der Katalog anders schreibt (alle klein, ohne Umlaute, wie norm()): zählt wie der Stamm selbst.
ALIAS = {"adventskalender": ("advent", "weihnachtskalender", "countdown"),
         "halloween": ("kostum", "verkleidung")}


def norm(s):
    """Kleinbuchstaben, Umlaute auf den Grundvokal (ä/ae → a): «Parfüm» und «parfum», «Vorhänge» und «Vorhang»
    treffen sich so — der Vergleich ist grob gewollt, er sucht nur den Wortstamm."""
    s = s.lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss"), ("ae", "a"), ("oe", "o"), ("ue", "u")):
        s = s.replace(a, b)
    return s


def stamm(begriff):
    w = norm(begriff)
    if w in NUR_ZUBEHOER:
        return NUR_ZUBEHOER[w] or None
    # ab 5 Buchstaben: «uhren» → «uhr» (die Titel sagen «Uhr», nie «Uhren»); kürzere Begriffe («pool») bleiben ganz.
    w = re.sub(r"(en|e|n|s)$", "", w) if len(w) > 4 else w
    return w


def traegt(st, titel):
    """Trägt der Titel den Stamm? Lange Stämme (≥ 5 Zeichen) zählen als Teilstring; KURZE («uhr», «pool») nur an der
    Wortgrenze — «uhr» steckt sonst in «Schuhregal» und «Schuhreiniger» (Gegenprobe im Selbsttest, 02.12.2026).
    Erlaubt: Wortanfang («Uhrwerk»), Wortende mit Plural («Armbanduhr», «Wanduhren»)."""
    t = norm(titel)
    if len(st) > 4:
        return st in t
    return re.search(r"(?<![a-z])" + re.escape(st) + r"|" + re.escape(st) + r"(?:en|e|n|s)?(?![a-z])", t) is not None


def fremd_oben(begriff, top3):
    """True = «fremd oben»: weniger als 2 der ersten drei Titel tragen den Wortstamm (oder einen Alias) des Begriffs.
    Rein, ohne Netz — der Selbsttest und main() nutzen genau diese Funktion."""
    st = stamm(begriff)
    if st is None:
        return False
    # norm() faltet Umlaute UND ae/oe/ue schon (02.12.2026 gemessen: die frühere zweite «Digraph-Form» war für alle 26 Begriffe
    # identisch mit dem Stamm = toter Code, kein Selbsttest-Fall konnte sie je aufdecken).
    staemme = {st} | set(ALIAS.get(norm(begriff), ()))
    passend = sum(1 for t in top3 if any(traegt(x, t) for x in staemme))
    return passend < 2


def suggest(q, typ, lim):
    url = "https://luxestyle.ch/search/suggest.json?" + urllib.parse.urlencode(
        {"q": q, "resources[type]": typ, "resources[limit]": str(lim)})
    for _ in range(3):
        r = subprocess.run(["curl", "-s", "--max-time", "40", "-A", "Mozilla/5.0 (LuxeStyle-Suchwache)", url],
                           capture_output=True, text=True)
        try:
            return json.loads(r.stdout)["resources"]["results"]
        except Exception:
            time.sleep(5)
    return None


def main():
    neu = not os.path.exists(LEDGER)
    f = open(LEDGER, "a")
    if neu:
        f.write("datum\tbegriff\ttreffer\tfremd_oben\tkollektionen\ttop3\n")
    heute = dt.datetime.utcnow().strftime("%Y-%m-%d")
    ohne, fremd, ohne_koll, fehler = [], [], [], []
    for b in BEGRIFFE:
        p = suggest(b, "product", 10)
        k = suggest(b, "collection", 4)
        if p is None:
            fehler.append(b)
            continue
        prods = p.get("products", [])
        kolls = (k or {}).get("collections", [])
        top3 = [x["title"] for x in prods[:3]]
        # «fremd oben» = Mehrheit der ersten drei trägt den Begriff nicht (schuhe: 1/3 Schuh, 2/3 Schulrucksack).
        ist_fremd = bool(prods) and fremd_oben(b, top3)
        if not prods:
            ohne.append(b)
        if ist_fremd:
            fremd.append(b)
        if not kolls:
            ohne_koll.append(b)
        f.write(f"{heute}\t{b}\t{len(prods)}\t{'ja' if ist_fremd else 'nein'}\t{len(kolls)}\t{' · '.join(t[:40] for t in top3)}\n")
        f.flush()
        time.sleep(0.5)
    zeile = (f"SUCHE: {len(BEGRIFFE)} Begriffe · {len(ohne)} ohne Treffer"
             + (f" ({', '.join(ohne)})" if ohne else "")
             + f" · {len(fremd)} fremd oben" + (f" ({', '.join(fremd)})" if fremd else "")
             + f" · {len(ohne_koll)} ohne Kollektion"
             + (f" · ⚠️ {len(fehler)} nicht messbar ({', '.join(fehler)})" if fehler else ""))
    print(zeile)


def selbsttest():
    """Kanarien ohne Netz: echte Fälle aus den Messungen vom 05.10. und 01.12.2026 — jeder Fall hat seine Gegenprobe."""
    faelle = [
        # (Name, Begriff, Top-3-Titel, erwartet fremd)
        ("schuhe zeigt Schulrucksäcke (05.10.: 1/3 Schuh)", "schuhe",
         ["Schulrucksack Set", "Kinder Schulrucksack", "Sneaker-Schuh Damen"], True),
        ("schuhe: Mehrheit Schuh = in Ordnung", "schuhe",
         ["Damen Schuhe Leder", "Herren Schuh Sneaker", "Schulrucksack"], False),
        ("pool zeigt Nagel-Polygel (01.12.)", "pool",
         ["Poly Extension Nail Gel Set – 12 Farben", "MSHARE Poly Gel für Nagelverlängerung", "Polygel-Set mit 3 Farben"], True),
        ("pool: echte Pool-Ware", "pool",
         ["Aufblasbare Wasserliege für Pool und See", "Rechteckiger Pool für Outdoor", "Schwimmring mit Sonnenschutz"], False),
        ("spiegel zeigt Spielkonsolen (02.12.: «spiegel» wird zu «spiel…» umgeschrieben)", "spiegel",
         ["GD20 Spielkonsole mit HDMI-Anschluss", "SFC HD 821 TV-Spielkonsole in Grau", "X10 PRO TV-Spielkonsole mit HDMI"], True),
        ("spiegel: echte Spiegel (Kompositum «Handspiegel» zählt)", "spiegel",
         ["Drehbares Make-up-Spiegel-Set", "Faltbarer Handspiegel für Make-up", "Taschenspiegel mit Relief-Design"], False),
        ("uhren: Titel sagen «Uhr» (Fehlalarm 01.12.)", "uhren",
         ["Damen Roségold Quarz-Uhr mit Strassstein", "Damen-Uhr mit Strasssteinen", "Damen-Armbanduhr mit Stahlband"], False),
        ("uhren: Fremdware bleibt fremd", "uhren",
         ["Schuhregal", "Handyhülle", "Damen-Uhr mit Strasssteinen"], True),
        ("adventskalender: Weihnachtskalender/Countdown (Fehlalarm 01.12.)", "adventskalender",
         ["24-Tage Überraschungsbox mit Weihnachts-Kalender", "Weihnachtskalender aus MDF – mit 24 Tagen", "Weihnachts-Countdown-Set aus Sperrholz"], False),
        ("adventskalender: Wandkalender zählt nicht", "adventskalender",
         ["Wandkalender 2027", "Tischkalender", "Taschenkalender"], True),
        ("halloween: Kostüme (Fehlalarm 01.12.)", "halloween",
         ["Kostüm Hexe schwarz-weiss", "Kostüm Priester Zombie", "Kostüm Hosenanzug Geist"], False),
        ("halloween: Fremdware bleibt fremd", "halloween",
         ["Wasserkocher", "Staubsauger", "Kostüm Hexe"], True),
        ("geschenkideen: Oberbegriff wird nicht am Titel gemessen", "geschenkideen",
         ["Weihnachts-Duftkerze", "Überraschungsbox", "Kerzenständer"], False),
        ("vorhänge: Umlaut-Plural trifft «Vorhang»", "vorhänge",
         ["Vorhang blickdicht", "Vorhänge mit Ösen", "Gardinenstange"], False),
        ("Grenze: genau 2 von 3 = in Ordnung", "powerbank",
         ["Powerbank 10000", "Solar-Powerbank mit Lampe", "Handyhülle"], False),
        ("Schreibweise «Power Bank» (mit Leerzeichen) zählt beim Stamm «powerbank» NICHT — bekannte Grenze", "powerbank",
         ["Powerbank 10000", "Power Bank Solar", "Handyhülle"], True),
        ("uhren: «Wanduhren»/«Armbanduhr» zählen, «Schuhregal» nicht", "uhren",
         ["Wanduhren Set modern", "Armbanduhr Herren", "Schuhregal Holz"], False),
        ("uhren: «Schuhregal» + «Schuhreiniger» sind keine Uhren", "uhren",
         ["Schuhregal Holz", "Schuhreiniger Set", "Damen-Uhr mit Strasssteinen"], True),
        ("pool: «Whirlpool» und «Poolzubehör» zählen", "pool",
         ["Whirlpool aufblasbar", "Poolzubehör Set", "Handyhülle"], False),
        ("Grenze: genau 1 von 3 = fremd", "powerbank",
         ["Powerbank 10000", "Handyhülle", "Ladekabel"], True),
        ("3d drucker: Sortiment führt nur Zubehör, nie «fremd»", "3d drucker",
         ["Filament PLA", "Netzteil 12V", "Touch Sensor"], False),
    ]
    stamm_faelle = [("uhren", "uhr"), ("pool", "pool"), ("schuhe", "schuh"), ("webcam", "webcam"), ("vorhänge", "vorhang")]
    ok = 0
    for name, b, top3, soll in faelle:
        ist = fremd_oben(b, top3)
        gut = ist == soll
        ok += gut
        print(f"  {'ok ' if gut else 'FEHLER'} {name}: fremd={ist} (soll {soll})")
    for b, soll in stamm_faelle:
        ist = stamm(b)
        gut = ist == soll
        ok += gut
        print(f"  {'ok ' if gut else 'FEHLER'} stamm({b!r}) = {ist!r} (soll {soll!r})")
    n = len(faelle) + len(stamm_faelle)
    print(f"SELBSTTEST {'OK' if ok == n else 'FEHLER'}: {ok}/{n}")
    return ok == n


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Ein unbekannter Schalter darf NIE still live messen (Lehre 5, 01.12.2026: ein «--selbsttest» an einem Skript ohne
        # Argumentprüfung lief produktiv).
        if sys.argv[1:] == ["--selbsttest"]:
            sys.exit(0 if selbsttest() else 1)
        print(f"unbekannter Schalter {sys.argv[1:]} — erlaubt: keiner (misst live) oder --selbsttest", file=sys.stderr)
        sys.exit(2)
    main()
