#!/usr/bin/env python3
"""cj_sku.py — EINE Quelle für «Ist das eine CJ-SKU, und welcher CJ-Stamm steckt darin?» (20.10.2026).

ANLASS (Runde 22:00, Vollmessung über alle 552'927 Shopify-Varianten): 23'186 Varianten tragen eine «nackte» CJ-SKU
(ohne «CJ-»), und die verbreitete Regel `^CJ[A-Z]{2}\\d{6,}` erkannte 3'466 davon NICHT. Es sind die Formen mit längerem
Buchstabenteil und/oder Optionsanhang:
    CJYDQXHB00011-BROWN-39     (CJ + 6 Buchstaben + 5 Ziffern + «-» + Option)      ← 3'123
    CJZBGJZZ00080-14K-15CM     (Anhang beginnt mit Ziffern)
    CJJJYSSD00017-A            (Anhang ein Buchstabe)
    CJJJJTJT22925              (Produkt-SKU ohne Anhang, 6 Buchstaben)
Folge im Bestellmotor (`cj_order_engine.ist_cj`): Bestellung gälte als «anderer Lieferant», der Kunde hätte bezahlt, bei CJ
würde NICHTS bestellt. Im Lagerabgleich (`produkt_sku`) und in den Auslistungs-Wächtern (`cj_ref`) fehlten diese Produkte
ganz — ein bei CJ ausgelistetes Produkt blieb im Verkauf. 32 Agenten (Workflow wf_becd84b7-451) fanden ~14 Stellen.

Diese Datei hat KEINE Abhängigkeiten (nur `re`), damit jeder Verbraucher sie ohne Seiteneffekte einbinden kann.

  ist_cj_form(sku)  True, wenn hinter einem optionalen «CJ-» die FORM einer CJ-Referenz steht (pid-Zahl, pid-UUID, Varianten-SKU
                    mit/ohne Anhang, Produkt-SKU-Stamm). Das Präfix allein genügt NICHT (Slugs wie «CJ-ANTIGRAV-HUMID»).
  nackt(sku)        True für CJ-SKUs ohne «CJ-» (CJYD…, CJZB…).
  stamm(sku)        productSku-Stamm für product/query, sonst None:
                       CJLS291603531EV            → CJLS2916035      (Anhang = 2 Ziffern + 2 Buchstaben, Form A)
                       CJYDQXHB00011-BROWN-39     → CJYDQXHB00011    (Anhang hinter «-», Form B)
                       CJJJJTJT22925              → CJJJJTJT22925    (Stamm ohne Anhang)
                       CJLT29620500001            → CJLT2962050      (Stamm 7 Ziffern + Index 4 Ziffern, Form C, 06.12.2026)
  variant_sku(sku)  die variantSku für product/query?variantSku=… (Präfix «CJ-» ab, sonst unverändert), oder None.
  form(sku)         Name der Form für Statistik/Meldung.

  python3 automation/cj_sku.py --selbsttest       Proben + Mutationsbeweis
  python3 automation/cj_sku.py --liste DATEI      Bevölkerungsprobe: erste Spalte jeder Zeile = SKU; zählt Formen, meldet «unbekannt»
"""
import re
import sys

_UUID = r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}"
_PRAEFIX = re.compile(r"^CJ-", re.I)
# Form A: Stamm + Varianten-Anhang (2 Ziffern + 2 Buchstaben), z. B. CJLS291603531EV → Stamm CJLS2916035
_A = re.compile(r"^(CJ[A-Z]{2,8}\d{5,9})(\d{2}[A-Z]{2})$", re.I)
# Form B: Stamm (5–9 Ziffern) mit oder ohne «-Option», z. B. CJYDQXHB00011-BROWN-39 oder CJJJJTJT22925
_B = re.compile(r"^(CJ[A-Z]{2,8}\d{5,9})(?:-.*)?$", re.I | re.S)
# Form C (06.12.2026): Stamm (CJ + 2 Buchstaben + 7 Ziffern) + vierstelliger Varianten-Index OHNE Buchstaben, z. B. CJLT29620500001 → Stamm CJLT2962050.
# GEMESSEN: product/query?productSku=CJLT2962050 → 88 Varianten, darunter CJLT29620500001; die ganze SKU sowie CJLT296205 / CJLT29620500 → «Product not found»;
# zweiter Beleg CJZJ25718660002 → Stamm CJZJ2571866 (8 Varianten). Betrifft 56 aktive Produkte, die nie eine gültige Bestandsprüfung hatten (vorher Form «weit», kein Stamm).
_C = re.compile(r"^(CJ[A-Z]{2}\d{7})(\d{4})$", re.I)
# Weitester Rahmen (wie cj_real_luecke.cj_form): CJ + 2–8 Buchstaben + mind. 5 Ziffern
_WEIT = re.compile(r"^CJ[A-Z]{2,8}\d{5,}", re.I)
# Leerzeichen-Form (06.12.2026, Lieferanten-Plan Rang 5): «CJY 104734501AZ» — Buchstabenteil, LEERZEICHEN, Ziffern, Anhang. GEMESSEN am Export 06.12. 08:50: 6 aktive Produkte tragen sie (Leckmatte für Hunde & Katzen
# — am 04.12. als Instagram-Karussell beworben —, Futterball, Krallenschutz, Futterschale, Zahnpflegeball, dazu der Trolley-Rucksack MIT «CJ-»-Präfix). Der Bestellmotor hielt eine Bestellung mit dieser SKU für «anderer Lieferant»
# und übersprang sie ohne ein Wort (der Kunde hätte bezahlt, bei CJ wäre nichts bestellt worden). BEWUSST NICHT Teil von ist_cj_form(): die Lager-/Auslistungs-Wächter dürfen diese SKUs nicht auf Verdacht gegen CJ prüfen
# (ein falsches «nicht gefunden» liesse sich als Auslistung lesen); nur der Bestellmotor nimmt sie an — dort wird eine unbekannte variantSku LAUT gemeldet statt still übersprungen.
_LEER = re.compile(r"^CJ[A-Z]{1,8} \d{6,12}[A-Z]{0,3}$", re.I)


def kern(sku):
    """SKU ohne Randleerzeichen und ohne führendes «CJ-»."""
    return _PRAEFIX.sub("", (sku or "").strip(), count=1)


def nackt(sku):
    s = (sku or "").strip()
    return bool(re.match(r"^CJ", s, re.I)) and not _PRAEFIX.match(s)


def form(sku):
    k = kern(sku)
    if not (sku or "").strip().upper().startswith("CJ"):
        return None
    if re.fullmatch(r"\d{10,20}", k):
        return "pid-zahl"
    if re.fullmatch(_UUID, k):
        return "pid-uuid"
    if _A.match(k):
        return "variante-a"
    if _C.match(k):
        return "variante-c"
    m = _B.match(k)
    if m:
        return "variante-b" if "-" in k[len(m.group(1)):] else "stamm"
    if _WEIT.match(k):
        return "weit"
    return None


def ist_cj_form(sku):
    return form(sku) is not None


def leerzeichen_form(sku):
    """True für «CJY 104734501AZ» (mit oder ohne «CJ-»-Präfix): echte CJ-Varianten-SKU mit Leerzeichen hinter dem Buchstabenteil. Nur für den Bestellmotor (siehe oben)."""
    return bool(_LEER.match(kern(sku)))


# Eigener Bestellweg (06.12.2026, Lieferanten-Plan Rang 5): Ware, um die sich ein ANDERER Automat kümmert als cj_order_engine.
#   fortura-<ArtNr>            fortura_bestell_engine.py (XML an Fortura)
#   <6–8 Ziffern>_<4–6 Ziffern>  Printful — «5599797_4012», Editor-Ware «9000001_10163»; die Shopify-App legt den Druckauftrag an
#   GLOBAL-…                   Prodigi (prodigi_sync) — «GLOBAL-FAP-A3»
# GEMESSEN 06.12. an den letzten 52 Bestellungen (64 Positionen): 49 CJ, 3 Printful, 2 Fortura, 10 «andere» (Mister-DTF-Transfer, Kristall-Set, BigBuy, WM-Trikot, SKU leer) —
# jede davon lief über einen Menschen. Alles ausserhalb dieser drei Formen UND der CJ-Formen hat keinen Automaten: eine bezahlte Bestellung damit blieb liegen, bis jemand sie sah.
_EIGENER_WEG = re.compile(r"^(?:fortura-\S+|\d{6,8}_\d{4,6}|GLOBAL-\S+)$", re.I)


# 29.12.2026: Artikel aus der App DSers tragen AliExpress-Merkmalnummern («14:193», «136:173#Black;200000531:193#4000K»). Bestellen kann sie nur ein Mensch in DSers → familie «ohne»,
# aber mit eigenem Hinweis in der Bestell-Ampel; belegt ist die Quelle über dropship/_dsers_artikel.tsv (dsers_pflege.py).
_ALI = re.compile(r"^\d{1,12}:-?\d+(?:#[^;]*)?(?:;\d{1,12}:-?\d+(?:#[^;]*)?)*$")


def aliexpress_form(sku):
    """True für die Merkmalnummern, die DSers als Artikelnummer schreibt."""
    return bool(_ALI.match((sku or "").strip()))


def eigener_weg(sku):
    """True, wenn ein anderer Automat als der CJ-Bestellmotor diese Ware bestellt (Fortura, Printful, Prodigi). CJ selbst zählt NICHT dazu."""
    return bool(_EIGENER_WEG.match((sku or "").strip()))


def familie(sku, zugeordnet=None):
    """Welcher Automat bestellt diese Ware? EINE Quelle für Bestellmotor und Bestell-Ampel (06.12.2026, Rang 5):
       'cj'    cj_order_engine bestellt sie: «CJ-»-Präfix, eine CJ-Form (auch die Leerzeichen-Form) oder eine belegte Ersatz-Zuordnung (zugeordnet(sku) → wahr)
       'eigen' ein anderer Automat: Fortura, Printful, Prodigi (eigener_weg)
       'ohne'  KEIN Automat (SET-…, LX-BUNDLE-…, Transfer, BigBuy, leere SKU) — eine bezahlte Bestellung damit liegt, bis ein Mensch sie sieht."""
    s = (sku or "").strip()
    if s.upper().startswith("CJ-") or ist_cj_form(s) or leerzeichen_form(s) or (zugeordnet is not None and zugeordnet(s)):
        return "cj"
    return "eigen" if eigener_weg(s) else "ohne"


def stamm(sku):
    k = kern(sku)
    if not k.upper().startswith("CJ"):
        return None
    m = _A.match(k)
    if m:
        return m.group(1).upper()
    m = _C.match(k)
    if m:
        return m.group(1).upper()
    m = _B.match(k)
    if m:
        return m.group(1).upper()
    return None


def variant_sku(sku):
    """variantSku für CJ; None, wenn die SKU keine Varianten-/Stamm-Form ist (pid-Formen haben keine)."""
    if form(sku) in ("variante-a", "variante-b", "variante-c", "stamm", "weit"):
        return kern(sku)
    return None


# Alte Regel der Auslistungs-Wächter (cj_ausgelistet_sichtbar/ek_luecke_cj): bleibt für alles, was sie traf, unverändert variantSku
_ALT_VAR = re.compile(r"^(?:CJ-)?(CJ[A-Z]{2,4}[0-9]{6,}[A-Z0-9]*)$")


def abfrage(sku):
    """→ (feld, wert) für CJ `product/query?<feld>=<wert>` oder None, wenn die SKU keine CJ-Referenz ist.
       pid-Zahl/UUID hinter «CJ-»        → ('pid', pid)
       alles, was die alte Wächter-Regel traf → ('variantSku', …) — unverändert, damit bestehende Urteile gleich bleiben
       Optionsanhang («CJYDQXHB00011-BROWN-39») → ('variantSku', ganze SKU ohne «CJ-»); Wert VOR dem Einsetzen in eine URL quoten
       Stamm ohne Anhang («CJJJJTJT22925») → ('productSku', Stamm)  — als variantSku gäbe CJ «nicht gefunden»
    Der Wert wird NICHT ge-quotet (Leerzeichen kommen vor): urllib.parse.quote(wert, safe='') beim Bauen der URL."""
    s = (sku or "").strip()
    f = form(s)
    if f is None:
        return None
    k = kern(s)
    if f in ("pid-zahl", "pid-uuid"):
        return ("pid", k) if _PRAEFIX.match(s) else None
    m = _ALT_VAR.match(s.upper())
    if m:
        return ("variantSku", m.group(1))
    if f == "stamm":
        return ("productSku", stamm(s))
    return ("variantSku", k)


def _selbsttest():
    faelle = []

    def ok(name, bedingung):
        faelle.append((name, bool(bedingung)))

    gut = ["CJYD225829901AZ", "CJ-CJYD225829901AZ", "CJLS291603531EV", "CJJJJTJT22925", "CJYDQXHB00011-BROWN-39",
           "CJZBGJZZ00080-14K-15CM", "CJJJJFKD00942-3STYLE-30X50CM", "CJJJCWGX00422-S-GOLDEN", "CJJJYSSD00017-A",
           "CJBJPFMZ00313-S0482A813 STYLE-Q10PCS", "CJXFLPJY00276-3", "CJJZGJSD00830-A 6INCH", "CJJZGJSD00802-7.5X7.5CM-Q4PCS",
           "cj-cjyd225829901az", "CJ-2608071241571604000", "CJ-65D5329E-AA72-4C3A-9F00-1234567890AB", "CJBJMRJF00040-EU plug"]
    for s in gut:
        ok(f"erkannt: {s}", ist_cj_form(s))
    schlecht = ["", None, "fortura-123456", "bb-1234567", "LX-BUNDLE-ABC", "5599797_4012", "WATCH-001", "CJ-ANTIGRAV-HUMID", "cj-bag-capri",
                "CJ", "CJ-", "CJYD12", "XCJYD225829901AZ", "CJ 123"]
    for s in schlecht:
        ok(f"verworfen: {s!r}", not ist_cj_form(s))
    # Stamm für product/query
    erwartet = {"CJLS291603531EV": "CJLS2916035", "CJ-CJLS291603531EV": "CJLS2916035", "CJYDQXHB00011-BROWN-39": "CJYDQXHB00011",
                "CJJJJTJT22925": "CJJJJTJT22925", "CJXFLPJY00276-3": "CJXFLPJY00276", "cjyd225829901az": "CJYD2258299",
                "CJBJMRJF00040-EU plug": "CJBJMRJF00040", "CJ-2608071241571604000": None, "fortura-1": None, "": None,
                # Form C (06.12.2026, am echten Fall «Eleganter Jumpsuit»): Köder JA …
                "CJLT29620500001": "CJLT2962050", "CJ-CJZJ25718660002": "CJZJ2571866", "cjlt29620500001": "CJLT2962050",
                # … Köder NEIN: genau 11 Ziffern, sonst kein Stamm (10 und 12 Ziffern sind keine bekannte Form); die alten Formen bleiben, was sie waren
                "CJLT2962050000": None, "CJLT296205000012": None, "CJFZ101392201AZ": "CJFZ1013922"}
    for s, soll in erwartet.items():
        ok(f"Stamm {s!r} → {soll!r}", stamm(s) == soll)
    ok("variant_sku behält Option und Leerzeichen", variant_sku("CJ-CJBJMRJF00040-EU plug") == "CJBJMRJF00040-EU plug")
    ok("variant_sku für pid-Form = None", variant_sku("CJ-2608071241571604000") is None)
    ok("nackt: ohne Präfix wahr, mit Präfix falsch", nackt("CJYD225829901AZ") and not nackt("CJ-CJYD225829901AZ") and not nackt("fortura-1"))
    # abfrage(): welches CJ-Feld
    ok("abfrage pid", abfrage("CJ-2608071241571604000") == ("pid", "2608071241571604000"))
    ok("abfrage pid ohne Präfix = keine CJ-Referenz", abfrage("2608071241571604000") is None)
    ok("abfrage alte Form bleibt variantSku", abfrage("CJ-CJLY291609201AZ") == ("variantSku", "CJLY291609201AZ") and abfrage("CJYD304327501AZ") == ("variantSku", "CJYD304327501AZ"))
    ok("abfrage Optionsanhang = variantSku mit Anhang", abfrage("CJYDQXHB00011-BROWN-39") == ("variantSku", "CJYDQXHB00011-BROWN-39"))
    ok("abfrage Leerzeichen bleibt erhalten", abfrage("CJBJMRJF00040-EU plug") == ("variantSku", "CJBJMRJF00040-EU plug"))
    ok("abfrage Stamm ohne Anhang = productSku", abfrage("CJJJJTJT22925") == ("productSku", "CJJJJTJT22925"))
    ok("abfrage Fremd-SKU = None", abfrage("fortura-123") is None and abfrage("") is None and abfrage(None) is None)
    ok("Form C: Name, variant_sku, abfrage unverändert", (form("CJLT29620500001"), variant_sku("CJ-CJLT29620500001"), abfrage("CJLT29620500001"))
       == ("variante-c", "CJLT29620500001", ("variantSku", "CJLT29620500001")))
    ok("Form C: alte Formen behalten ihren Namen", (form("CJFZ101392201AZ"), form("CJJJJTJT22925")) == ("variante-a", "stamm"))
    ok("Form-Namen", (form("CJYDQXHB00011-BROWN-39"), form("CJJJJTJT22925"), form("CJLS291603531EV"), form("CJ-2608071241571604000"))
       == ("variante-b", "stamm", "variante-a", "pid-zahl"))
    # Leerzeichen-Form (06.12.2026): erkannt NUR von leerzeichen_form, nie von ist_cj_form (Lager-/Auslistungs-Wächter bleiben unberührt)
    for s in ("CJY 104734501AZ", "CJY 102445103CX", "cjy 104747601az", "CJ-CJY 104172601AZ", "CJY 104734501", " CJY 104734501AZ "):
        ok(f"Leerzeichen-Form erkannt: {s!r}", leerzeichen_form(s))
    for s in ("", None, "CJYD225829901AZ", "CJ-CJYD225829901AZ", "CJY  104734501AZ", "XCJY 104734501AZ", "CJY 1047", "CJY 104734501AZZZZ", "fortura-123 456", "CJ 123", "CJBJMRJF00040-EU plug"):
        ok(f"Leerzeichen-Form verworfen: {s!r}", not leerzeichen_form(s))
    ok("Anlass: ist_cj_form kennt die Leerzeichen-Form NICHT (bleibt so — die Wächter prüfen sie nicht auf Verdacht)", not ist_cj_form("CJY 104734501AZ") and not ist_cj_form("CJY 104734501AZ".upper()))
    # Eigener Bestellweg (06.12.2026): Köder JA = echte Formen der drei Automaten, Köder NEIN = die «anderen» der letzten 52 Bestellungen und die Handkuratierung
    for s in ("fortura-1234", "FORTURA-8834-1", "5599797_4012", "9000001_10163", "GLOBAL-FAP-A4", "global-mug-11oz", " 5599797_4012 "):
        ok(f"eigener Weg erkannt: {s!r}", eigener_weg(s))
    for s in ("", None, "CJYD225829901AZ", "CJ-2608071241571604000", "CJY 104734501AZ", "SET-AURA-3", "LX-BUNDLE-ABC", "LX-23-KRISTALL-SET-3-TEILIG", "MUGSET-KINGQUEEN-11",
              "SHIRT-KQ-KING-S", "LXSCH-GIFT-1", "200000182:193#Red", "BB-659558", "bb-S3414715", "TRANSFER-A3", "WM-TRIKOT-RO-XL", "9000001_4012_x", "LS_12", "fortura-",
              "GLOBAL-", "12345_4012", "5599797_40", "X5599797_4012", "fortura- 12"):
        ok(f"eigener Weg verworfen: {s!r}", not eigener_weg(s))
    # familie(): EINE Antwort für Motor und Ampel
    ok("familie cj", all(familie(x) == "cj" for x in ("CJ-2608071241571604000", "cj-slug-egal", "CJYDQXHB00011-BROWN-39", "CJY 104734501AZ", "CJLS291603531EV")))
    ok("AliExpress-Form (DSers): Merkmalnummern ja, CJ/Printful/Uhrzeit-artige Slugs nein, Bestellweg bleibt «ohne»",
       all(aliexpress_form(x) and familie(x) == "ohne" for x in ("14:193", "14:691#P4D Silver Foam;200007763:201336100", "136:173#Black;200000531:193#4000K;200007763:201336100;272777098:1669#with 18650 battery", "14:29#3 colors; "[:-2]))
       and not any(aliexpress_form(x) for x in ("CJ-2608071241571604000", "CJYD385792501AZ", "5599797_4012", "", None, "fortura-14:193", "14:", "SET-14:193", "14:193;")))
    ok("familie eigen", all(familie(x) == "eigen" for x in ("fortura-1234", "5599797_4012", "9000001_10163", "GLOBAL-FAP-A4")))
    ok("familie ohne", all(familie(x) == "ohne" for x in ("SET-AURA-3", "", None, "BB-659558", "TRANSFER-A3", "WM-TRIKOT-RO-XL", "LX-BUNDLE-ABC", "9000001_4012_x")))
    ok("familie: belegte Zuordnung macht eine Fremd-SKU zu 'cj'", familie("LX-23-KRISTALL-SET-3-TEILIG", lambda s: s == "LX-23-KRISTALL-SET-3-TEILIG") == "cj"
       and familie("LX-23-KRISTALL-SET-3-TEILIG", lambda s: False) == "ohne" and familie("LX-23-KRISTALL-SET-3-TEILIG") == "ohne")
    ok("familie: CJ schlägt eigener Weg nie um (CJ-Präfix gewinnt gegen Printful-Form)", familie("CJ-5599797_4012") == "cj")
    # Gegenprobe Altregel: sie hätte genau die Hyphen-Formen verfehlt
    alt = re.compile(r"^CJ[A-Z]{2}\d{6,}")
    ok("Altregel verfehlt die Hyphen-Form (Anlass)", not alt.match("CJYDQXHB00011-BROWN-39") and not alt.match("CJJJJTJT22925"))
    for n, r in faelle:
        print(("  ok   " if r else "  FEHL ") + n)
    return all(r for _, r in faelle)


def _liste(pfad):
    import collections
    z = collections.Counter(); bsp = {}
    for zeile in open(pfad, encoding="utf-8"):
        s = zeile.split("\t")[0].strip()
        if not s:
            continue
        f = form(s) or "UNBEKANNT"
        z[f] += 1; bsp.setdefault(f, s)
    for f, n in z.most_common():
        print(f"{n:7d}  {f:12s} z. B. {bsp[f]}")
    return 1 if z.get("UNBEKANNT") else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        print("Selbsttest cj_sku:")
        sys.exit(0 if _selbsttest() else 1)
    if "--liste" in sys.argv:
        sys.exit(_liste(sys.argv[sys.argv.index("--liste") + 1]))
    print(__doc__)
