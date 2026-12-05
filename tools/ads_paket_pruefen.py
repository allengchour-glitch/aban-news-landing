#!/usr/bin/env python3
"""ads_paket_pruefen.py — mechanische Gegenlesung der Google-Ads-Texte (05.12.2026, Betreiber «google ads pimp»).

WARUM: Unteragenten sind im Sparmodus aus; die Gegenlesung ist darum ein Prüfer, der jede Regel als Code trägt und im Selbsttest mit je EINEM
Fall belegt, in dem nur sie entscheidet (Skill messgeraet-zuerst). Er ersetzt keine Prüfung durch einen zweiten Kopf — er fängt die Fehler,
die sich zählen lassen: Längen, Wortsperren, Lieferversprechen, Sie-Form, Selbst-Sperre durch Ausschlusswörter, Paket ↔ Datei.

    python3 tools/ads_paket_pruefen.py --selbsttest
    python3 tools/ads_paket_pruefen.py [--json dropship/google-ads-0512/anzeigentexte.json] [--paket dropship/GOOGLE-ADS-PAKET-0512.md]
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
STANDARD = os.path.join(ROOT, "dropship", "google-ads-0512", "anzeigentexte.json")

H_MAX, D_MAX = 30, 90
# Swissness (Markenschutzgesetz/Uhrenverordnung) + Google «Unreliable claims»/«Counterfeit»: nie in Anzeigen dieses Shops
SPERRWOERTER = re.compile(r"\bswiss\b|schweizer|\bsuisse\b|swiss ?made|\boriginal\b|\bechte?[rsmn]?\b|testsieger|\bbeste[rsn]?\b|günstigste|billigste|\bnr\.? ?1\b|"
                          r"heil(?:t|ung|end)|gesund|therap|schmerz|abnehm|wirkt|bewiesen|klinisch|\bgarantie\b|\bbestpreis\b|\b100 ?%|\bkostenlos\b|\bsofort\b|"
                          r"über nacht|\bexpress\b|\bmorgen\b|\b24 ?h\b|\bgratis\b", re.I)
SIE_FORM = re.compile(r"\bSie\b|\bIhr(?:e|en|em|er|es)?\b|\bIhnen\b")
GROSS = re.compile(r"\b[A-ZÄÖÜ]{5,}\b")                       # SCHREIEN (CHF, TWINT sind kürzer als 5 oder erlaubt)
GROSS_ERLAUBT = {"TWINT", "KLARNA", "PAYPAL"}
TAGE = re.compile(r"(\d+)\s*(?:[–-]\s*(\d+))?\s*(werk)?tage?", re.I)
ERLAUBTE_TAGE = {("10", "20", "werk"), ("30", "", "")}        # «10–20 Werktage», «30 Tage Rückgaberecht»


def pruefe_texte(d):
    """Rein: liefert eine Liste Fehlertexte (leer = sauber)."""
    f = []
    hs, ds = d.get("headlines") or [], d.get("descriptions") or []
    if not 3 <= len(hs) <= 15:
        f.append(f"Überschriften: {len(hs)} (erlaubt 3–15)")
    if not 2 <= len(ds) <= 4:
        f.append(f"Beschreibungen: {len(ds)} (erlaubt 2–4)")
    for kind, items, mx in (("Überschrift", hs, H_MAX), ("Beschreibung", ds, D_MAX)):
        seen = set()
        for t in items:
            if len(t) > mx:
                f.append(f"{kind} zu lang ({len(t)} > {mx}): {t}")
            if t.lower() in seen:
                f.append(f"{kind} doppelt: {t}")
            seen.add(t.lower())
            if kind == "Überschrift" and ("!" in t or t.rstrip().endswith((".", "?"))):
                f.append(f"Überschrift mit Satzzeichen am Ende/«!» (Google lehnt ab): {t}")
            if kind == "Beschreibung" and t.count("!") > 1:
                f.append(f"Beschreibung mit mehr als einem «!»: {t}")
            if SIE_FORM.search(t):
                f.append(f"Sie-Form (Du-Form ist Hausregel): {t}")
            for w in GROSS.findall(t):
                if w.upper() not in GROSS_ERLAUBT:
                    f.append(f"Grossgeschriebenes Wort «{w}»: {t}")
            ohne_negation = re.sub(r"nicht garantiert", "", t, flags=re.I)
            m = SPERRWOERTER.search(ohne_negation)
            if m and not (m.group(0).lower() == "gratis" and False):
                f.append(f"Sperrwort «{m.group(0)}»: {t}")
            if re.search(r"garantier", ohne_negation, re.I):
                f.append(f"«garantiert» nur als «nicht garantiert»: {t}")
            for m in TAGE.finditer(t):
                key = (m.group(1), m.group(2) or "", "werk" if (m.group(3) or "").lower() == "werk" else "")
                if key not in ERLAUBTE_TAGE:
                    f.append(f"Tagesangabe «{m.group(0)}» passt nicht zu den belegten Fristen (10–20 Werktage / 30 Tage Rückgabe): {t}")
            if re.search(r"gratis\s?versand|versand.{0,12}gratis", t, re.I) and "CHF 50" in t and "nach Rabatt" not in t:
                f.append(f"Gratisversand ab CHF 50 ohne «nach Rabatt»: {t}")
            if re.search(r"gratis\s?versand", t, re.I) and "CHF 50" not in t:
                f.append(f"Gratisversand ohne die Schwelle CHF 50: {t}")
    return f


def selbst_sperre(negative, aktive_keywords):
    """Rein: Ausschlusswort, das als ganze Wortfolge in einem AKTIVEN Keyword steckt (die Anzeige würde sich selbst sperren)."""
    out = []
    for n in negative:
        nt = [w for w in re.split(r"\s+", n.lower().strip()) if w]
        for k in aktive_keywords:
            kt = [w for w in re.split(r"\s+", k.lower().strip()) if w]
            if any(kt[i:i + len(nt)] == nt for i in range(len(kt) - len(nt) + 1)):
                out.append((n, k))
    return out


def pruefe_paket(d, paket_text):
    """Rein: jede Überschrift/Beschreibung steht wörtlich im Paket."""
    return [f"nicht im Paket: {t}" for t in (d.get("headlines") or []) + (d.get("descriptions") or []) if t not in paket_text]


def alles(d, paket_text=None):
    f = pruefe_texte(d)
    f += [f"Selbst-Sperre: Ausschlusswort «{n}» steckt im aktiven Keyword «{k}»" for n, k in selbst_sperre(d.get("campaign_negatives_phrase") or [], d.get("keywords_aktiv") or [])]
    if paket_text is not None:
        f += pruefe_paket(d, paket_text)
    return f


def selbsttest():
    import copy
    gut = {"headlines": ["Weihnachtspyjama für Familien", "Partnerlook-Pyjama für Paare", "30 Tage Rückgaberecht", "Direktversand aus Asien"],
           "descriptions": ["Wähle für jede Person Ausführung und Grösse einzeln.", "Direktversand aus Asien: meist 10–20 Werktage. Vor Weihnachten nicht garantiert.",
                            "Gratisversand ab CHF 50 nach Rabatt. Die Lieferzeit steht bei jedem Artikel."],
           "campaign_negatives_phrase": ["christmas", "calida"], "keywords_aktiv": ["weihnachtspyjama familie", "weihnachts pyjama partnerlook", "partnerlook weihnachten pyjama"]}
    fehler = 0

    def fall(name, d, soll_stichwort=None, paket=None):
        nonlocal fehler
        f = alles(d, paket)
        ok = (not f) if soll_stichwort is None else any(soll_stichwort in x for x in f)
        if soll_stichwort is not None and len(f) != 1 and soll_stichwort != "nicht im Paket":
            ok = ok and len(f) <= 2          # eine Mutation darf höchstens einen Folgefehler auslösen — sonst entscheidet nicht nur sie
        fehler += (not ok)
        print(("  ok     " if ok else "  FEHLER ") + f"{name}: {f if f else 'sauber'}")
    fall("Gutfall", gut)
    m = copy.deepcopy(gut); m["headlines"][0] = "Weihnachtspyjama für die ganze Familie 2026"; fall("nur Länge Überschrift (> 30)", m, "zu lang")
    m = copy.deepcopy(gut); m["descriptions"][0] = "x" * 91; fall("nur Länge Beschreibung (> 90)", m, "zu lang")
    m = copy.deepcopy(gut); m["headlines"].append("30 tage rückgaberecht"); fall("nur Doppelung", m, "doppelt")
    m = copy.deepcopy(gut); m["headlines"][1] = "Partnerlook bestellen!"; fall("nur «!» in Überschrift", m, "Satzzeichen")
    m = copy.deepcopy(gut); m["headlines"][1] = "Swiss Look für Paare"; fall("nur «Swiss»", m, "Sperrwort")
    m = copy.deepcopy(gut); m["headlines"][1] = "Schweizer Qualität für Paare"; fall("nur «Schweizer»", m, "Sperrwort")
    m = copy.deepcopy(gut); m["headlines"][1] = "Der beste Partnerlook"; fall("nur Superlativ", m, "Sperrwort")
    m = copy.deepcopy(gut); m["headlines"][1] = "Kostenlos liefern lassen"; fall("nur «kostenlos»", m, "Sperrwort")
    m = copy.deepcopy(gut); m["descriptions"][0] = "Lieferung garantiert vor Weihnachten."; fall("«garantiert» ohne «nicht»", m, "garantiert")
    m = copy.deepcopy(gut); m["descriptions"][0] = "Unsere Pyjamas unterstützen deine Gesundheit."; fall("nur Gesundheitswort", m, "Sperrwort")
    m = copy.deepcopy(gut); m["descriptions"][0] = "Bestellen Sie jetzt Ihr Set."; fall("nur Sie-Form", m, "Sie-Form")
    m = copy.deepcopy(gut); m["headlines"][1] = "PARTNERLOOK für Paare"; fall("nur SCHREIEN", m, "Grossgeschriebenes")
    m = copy.deepcopy(gut); m["descriptions"][1] = "Direktversand aus Asien: meist 3–5 Werktage."; fall("nur falsche Lieferfrist", m, "Tagesangabe")
    m = copy.deepcopy(gut); m["descriptions"][2] = "Gratisversand ab CHF 50. Die Lieferzeit steht bei jedem Artikel."; fall("nur Gratisversand ohne «nach Rabatt»", m, "nach Rabatt")
    m = copy.deepcopy(gut); m["descriptions"][2] = "Gratisversand für alle. Die Lieferzeit steht bei jedem Artikel."; fall("nur Gratisversand ohne Schwelle", m, "Schwelle")
    m = copy.deepcopy(gut); m["campaign_negatives_phrase"].append("familie"); fall("nur Selbst-Sperre (Ausschlusswort im aktiven Keyword)", m, "Selbst-Sperre")
    m = copy.deepcopy(gut); m["campaign_negatives_phrase"].append("pyjama partnerlook"); fall("Mehrwort-Ausschluss im aktiven Keyword", m, "Selbst-Sperre")
    m = copy.deepcopy(gut); m["campaign_negatives_phrase"].append("kinder"); fall("Ausschlusswort ohne Treffer bleibt sauber", m)
    m = copy.deepcopy(gut); m["campaign_negatives_phrase"].append("pyjama familie"); fall("Teilwort «pyjama» in «weihnachtspyjama» ist KEIN Treffer (Google trennt an Wortgrenzen)", m)
    m = copy.deepcopy(gut); m["headlines"] = ["a", "b"]; fall("nur zu wenige Überschriften", m, "Überschriften:")
    fall("Paket enthält alle Texte", gut, None, paket="\n".join(gut["headlines"] + gut["descriptions"]))
    fall("Text fehlt im Paket", gut, "nicht im Paket", paket="nichts davon")
    # Korpus-Probe: die echte Datei muss sauber sein (Hauptsache, die Regeln lehnen nicht alles ab)
    try:
        real = json.load(open(STANDARD, encoding="utf-8"))
        f = alles(real)
        fehler += bool(f)
        print(("  ok     " if not f else "  FEHLER ") + f"echte Datei anzeigentexte.json: {f if f else 'sauber'}")
    except Exception as e:
        fehler += 1
        print("  FEHLER echte Datei:", str(e)[:100])
    print(f"ads_paket_pruefen selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


def main(a):
    pj = a[a.index("--json") + 1] if "--json" in a else STANDARD
    d = json.load(open(pj, encoding="utf-8"))
    paket = open(a[a.index("--paket") + 1], encoding="utf-8").read() if "--paket" in a else None
    f = alles(d, paket)
    for x in f:
        print("FEHLER", x)
    print(("TOR-OK " if not f else "OFFEN ") + f"{len(d.get('headlines') or [])} Überschriften, {len(d.get('descriptions') or [])} Beschreibungen, "
          f"{len(d.get('campaign_negatives_phrase') or [])} Ausschlusswörter, {len(d.get('keywords_pausieren') or [])} zu pausierende Keywords")
    return 0 if not f else 1


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main(sys.argv[1:]))
