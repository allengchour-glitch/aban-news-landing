#!/usr/bin/env python3
"""jin_gewicht.py — chinesische Pfund (Jin, 斤 = 0.5 kg), die im Kleidertext als «kg» stehen, auf echte Kilogramm umrechnen (28.12.2026).

ANLASS: Bei der Markensichtung fiel eine Damen-Strickjacke auf: «Einheitsgrösse für 90–135 kg» — gemeint sind 90–135 Jin = 45–67.5 kg.
Die CJ-Datenblätter übersetzen 斤 mit «kg». Eine Kundin mit 60 kg liest «M (80–100 kg)» und bestellt nichts oder die falsche Grösse.
Gemessen 28.12.: 16 aktive Artikel mit Jin als «kg», 19 mit dem Wort «Jin» oder «Catties» im deutschen Text.

REGEL: Jede Spanne mit Grösse davor wird mit dem üblichen Gewicht dieser (asiatischen) Grösse verglichen. Liegt die Mitte beim ≥ 1.55-Fachen,
ist es Jin; ≤ 1.3 ist es kg; dazwischen oder ohne Grösse «unklar» → nichts ändern, nur melden (Entscheid von Hand in data/jin_gewicht.json).
Widersprechen sich die Spannen eines Textes, gewinnt niemand → unklar. Steht «Jin» ausdrücklich da, wird immer umgerechnet.

  python3 automation/jin_gewicht.py --selbsttest
  python3 automation/jin_gewicht.py              # Probelauf über den Export (EXPORT=…, Std. /tmp/versprechen_export.jsonl) + Neuware der letzten 3 Tage
  SCHARF=1 python3 automation/jin_gewicht.py     # schreibt (Live-Text, Sicherung dropship/_jin_gewicht_vorher.jsonl, Rücklesen)
  python3 automation/jin_gewicht.py --zurueck    # stellt aus der Sicherung wieder her (nur, wo der Text seither unverändert ist)
"""
import fcntl, json, os, re, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.environ.get("REPO") or os.path.dirname(HIER)
if not os.path.isdir(os.path.join(REPO, "dropship")):
    REPO = "/home/user/aban-news-landing"
EXPORT = os.environ.get("EXPORT", "/tmp/versprechen_export.jsonl")
SICHERUNG = os.path.join(REPO, "dropship", "_jin_gewicht_vorher.jsonl")
HAND = os.path.join(REPO, "automation", "data", "jin_gewicht.json")
SCHLOSS = "/tmp/lock_produkttext.lock"

ZAHL = r"\d{1,3}(?:[.,]\d{1,2})?"
BIND = r"[-‐‑‒–—−]|bis|to"                          # auch das geschützte Trennzeichen U+2011 («5‑10 Jin» wurde sonst «5‑5 kg»)
JIN = r"jin|catt(?:y|ies)|斤"
SPANNE = re.compile(rf"(?<![\d.,×x/‐‑‒–—−-])({ZAHL})\s*(kg|{JIN})?\s*({BIND})\s*({ZAHL})(\s*-?\s*)(kg|kilogramm|{JIN})(?![\w²])(?!\s*/\s*m)", re.I)
EINZEL = re.compile(rf"(?<![\d.,×x/‐‑‒–—−-])({ZAHL})(\s*)({JIN})(?![\w²])", re.I)
WERT = rf"{ZAHL}(?:\s*(?:kg|{JIN})?\s*(?:{BIND})\s*{ZAHL})?"
# Doppelangaben: das Pfund entfällt, die Kilogramm stehen schon da
DOPPEL_A = re.compile(rf"{WERT}\s*(?:{JIN})\s*\(\s*(?:ca\.?|circa|etwa|≈|=|entspricht)?\s*({WERT}\s*kg)\s*\)", re.I)
DOPPEL_B = re.compile(rf"({WERT}\s*kg)\s*\(\s*(?:ca\.?|circa|etwa|≈|=|entspricht)?\s*{WERT}\s*(?:{JIN})\s*\)", re.I)
NOTIZ = re.compile(r"\s*\((?:basierend|bezogen|gemessen)\s+auf\s+Jin-Angaben\)", re.I)
GROESSE = re.compile(r"(?<![A-Za-z0-9])(XXS|XS|S|M|L|XL|XXL|XXXL|XXXXL|[2-9]XL|Einheitsgr(?:ö|oe)sse|One Size|Free Size)(?![A-Za-z0-9])[^A-Za-z0-9]{0,4}"
                     r"(?:(?:Gr(?:ö|oe)sse|ca\.?|für|passend|passt|geeignet|empfohlen|Personen|mit|von|Gewicht|Körpergewicht|bei|bis|zu|zirka|rund)[^A-Za-z0-9]{0,3}){0,5}$", re.I)
# übliche Mitte des Körpergewichts je Grösse in CJ-Tabellen (kg), gemessen an 296 Spannen, die richtig in kg stehen
MITTE = {"XXS": 40, "XS": 42, "S": 45, "M": 50, "L": 57, "XL": 64, "XXL": 72, "2XL": 72, "XXXL": 80, "3XL": 80, "XXXXL": 88, "4XL": 88, "5XL": 97, "6XL": 105,
         "7XL": 113, "8XL": 120, "9XL": 127, "EINHEITSGRÖSSE": 55, "EINHEITSGROESSE": 55, "ONE SIZE": 55, "FREE SIZE": 55}
MODE = re.compile(r"mode|kleid|dessous|bade|pyjama|nachtw|kostüm|unterwäsche|strumpf|strick|jacke|mantel|yoga|sportbekl", re.I)


def f(s):
    return float(s.replace(",", "."))


def z(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def spannen(text):
    """[(Grösse|None, von, bis, Einheit)] — nur echte Spannen (bis > von)."""
    out = []
    for m in SPANNE.finditer(text):
        a, b = f(m[1]), f(m[4])
        if b <= a:
            continue
        g = GROESSE.search(re.sub(r"<[^>]+>", " ", text[max(0, m.start() - 90):m.start()]))
        out.append((g[1].upper() if g else None, a, b, m[6].lower()))
    return out


def urteil(text):
    """'jin' (umrechnen) | 'kg' (richtig) | 'unklar' (Mensch) | None (keine Angabe)"""
    sp = spannen(text)
    if any(e not in ("kg", "kilogramm") for *_, e in sp) or EINZEL.search(text) or NOTIZ.search(text):
        return "jin"
    sp = [x for x in sp if x[2] >= 30]                     # «3–5 kg» (Haustier, Warengewicht) ist keine Personenangabe
    if not sp:
        return None
    st, klein = [], None
    for g, a, b, _ in sp:
        if g and g in MITTE:
            q = (a + b) / 2 / MITTE[g]
            st.append("jin" if q >= 1.55 else "kg" if q <= 1.3 else "unklar")
            if klein is None or MITTE[g] < klein[0]:
                klein = (MITTE[g], st[-1])
        elif a >= 75 and b >= 100:
            st.append("unklar")
    if not st:
        return "kg"
    if klein and klein[0] <= 57 and klein[1] == "kg":        # die kleinste Grösse (S–L) stimmt in kg → der ganze Text ist in kg («4XL 125–150 kg» gibt es)
        return "kg"
    if "jin" in st and "kg" not in st:
        return "jin"
    if "jin" in st or all(s == "unklar" for s in st):
        return "unklar"
    return "kg"


def richten(text, alles=False):
    """Jin → kg. Ausdrückliche Jin-Angaben immer; «kg» nur, wenn der Text laut urteil() verwechselte Pfund trägt oder alles=True (Handentscheid)."""
    t = NOTIZ.sub("", DOPPEL_B.sub(r"\1", DOPPEL_A.sub(r"\1", text)))
    kg_auch = alles or (urteil(t) == "jin" and all(e in ("kg", "kilogramm") for *_, e in spannen(t)) and not EINZEL.search(t))

    def ers(m):
        a, b, e = f(m[1]), f(m[4]), m[6].lower()
        if b <= a or (e in ("kg", "kilogramm") and not (kg_auch and b >= 30)):
            return m[0]
        return f"{z(a / 2)}{' kg' if m[2] else ''}{m[3] if len(m[3]) == 1 else ' ' + m[3] + ' '}{z(b / 2)} kg"
    t = SPANNE.sub(ers, t)
    return EINZEL.sub(lambda m: f"{z(f(m[1]) / 2)} kg", t)


def entscheid(handle, text, hand):
    """(Urteil, von_hand) — ein Handentscheid «jin» gilt nur, solange die Original-Spanne noch dasteht."""
    if handle in (hand.get("kg") or []):
        return (urteil(text) if re.search(rf"\b(?:{JIN})\b", text, re.I) else "kg"), False
    s = (hand.get("jin") or {}).get(handle)
    if s and any([a, b] == [float(s[0]), float(s[1])] for _, a, b, _ in spannen(text)):
        return "jin", True
    return urteil(text), False


def ist_mode(p):
    return bool(MODE.search((p.get("productType") or "") + " " + (p.get("title") or "")))


def selbsttest():
    F = 0

    def ok(name, ist, soll):
        nonlocal F
        if ist != soll:
            F += 1; print("FEHLER", name, "\n  ist ", ist, "\n  soll", soll)
    ok("Einheitsgrösse", urteil("Einheitsgrösse für 90–135 kg"), "jin")
    ok("Einheitsgrösse kg", urteil("Einheitsgrösse für 45–67 kg"), "kg")
    ok("S M L", urteil("S (80–95kg), M (96–106kg), L (107–117kg)"), "jin")
    ok("richtige Tabelle", urteil("M (45–55 kg), L (55–65 kg), XL (65–75 kg), XXL (75–85 kg), XXXL (85–95 kg)"), "kg")
    ok("grosse Grössen richtig", urteil("in Grössen von XL (für 50–59 kg) bis 8XL (für 105–115 kg)"), "kg")
    ok("5XL richtig", urteil("von S (42.5–47.5 kg) bis 5XL (95–105 kg)"), "kg")
    ok("Jin ausdrücklich", urteil("wobei M für 100–120 jin passt"), "jin")
    ok("ohne Grösse", urteil("für Körpergewichte von 120 bis 200 kg ausgelegt"), "unklar")
    ok("3XL allein", urteil("Grösse 3XL (100 – 115 kg)"), "unklar")
    ok("Tag dazwischen", urteil("<li>M: <strong>80–100 kg</strong></li><li>L: 100–115 kg</li>"), "jin")
    ok("keine Angabe", urteil("Gewicht: ca. 450 g – 480 g"), None)
    ok("Traglast", urteil("trägt 120 kg"), None)
    ok("halbieren", richten("S (80–95kg), M (96–106kg)"), "S (40–47.5 kg), M (48–53 kg)")
    ok("bis", richten("von 120 bis 200 kg", alles=True), "von 60 bis 100 kg")
    ok("beide Einheiten", richten("70 kg bis 130 kg", alles=True), "35 kg bis 65 kg")
    ok("ohne Auftrag bleibt kg", richten("M 50–60 kg"), "M 50–60 kg")
    ok("Jin → kg", richten("4 (85-100 jin), 6 (100-110 jin)"), "4 (42.5-50 kg), 6 (50-55 kg)")
    ok("gemischt", richten("M 100–120 Jin (50–60 kg)"), "M 50–60 kg")
    ok("Tabelle mit Tags", richten("<td>M</td><td>80-100kg</td>", alles=True), "<td>M</td><td>40-50 kg</td>")
    ok("Masse bleiben", richten("Länge 80–100 cm, Gewicht 450–480 g", alles=True), "Länge 80–100 cm, Gewicht 450–480 g")
    ok("Flächengewicht", richten("Stoff 90-120 kg/m²", alles=True), "Stoff 90-120 kg/m²")
    ok("geschütztes Trennzeichen", richten("S (3‑5 Jin), M (5‑10 Jin), XL (20‑30 Jin)"), "S (1.5‑2.5 kg), M (2.5‑5 kg), XL (10‑15 kg)")
    ok("einstellig", richten("XS passt zu Haustieren von 1–3 jin, S für 3–5 jin"), "XS passt zu Haustieren von 0.5–1.5 kg, S für 1.5–2.5 kg")
    ok("Doppelangabe hinten", richten("Katzen von 1 bis 25 Jin (ca. 0.5 – 12.5 kg) Lieferung"), "Katzen von 0.5 – 12.5 kg Lieferung")
    ok("Doppelangabe vorn", richten("bis zu ca. 10 kg (20 Jin) geeignet"), "bis zu ca. 10 kg geeignet")
    ok("Traglast Jin", richten("bis zu 100 Jin (ca. 50 kg) eignet"), "bis zu 50 kg eignet")
    ok("Einzelwerte", richten("Kapazität 13 Catties für Katze, 10 Jin für Hund. Gewicht 1,2 kg"), "Kapazität 6.5 kg für Katze, 5 kg für Hund. Gewicht 1,2 kg")
    ok("Notiz", richten("M, L, XL, XXL (basierend auf Jin-Angaben)"), "M, L, XL, XXL")
    ok("XL-Grösse", urteil("wobei die XL‑Grösse für 80–105 kg empfohlen wird"), "unklar")
    ok("Haustier in kg", urteil("S für 3–5 kg, M für 5–8 kg"), None)
    ok("Warengewicht bleibt", richten("Einheitsgrösse 90–135 kg, Gewicht 1–2 kg"), "Einheitsgrösse 45–67.5 kg, Gewicht 1–2 kg")
    ok("Jin neben richtigem kg", richten("M: 100–120 Jin, L: 60–70 kg"), "M: 50–60 kg, L: 60–70 kg")
    ok("kein Wort in jinx", urteil("Jinx 20 Jinja"), None)
    ok("kleinste Grösse entscheidet", urteil("M (40–50 kg) bis 4XL (125–150 kg)"), "kg")
    H = {"jin": {"mantel": [80, 105]}, "kg": ["gurt"]}
    ok("Hand jin", entscheid("mantel", "XL‑Grösse für 80–105 kg", H), ("jin", True))
    ok("Hand jin nur einmal", entscheid("mantel", richten("XL‑Grösse für 80–105 kg", alles=True), H), ("kg", False))
    ok("Hand kg", entscheid("gurt", "Einheitsgrösse, passend für 50–105 kg", H), ("kg", False))
    ok("nicht doppelt", urteil(richten("Einheitsgrösse für 90–135 kg")), "kg")
    print("JIN-SELBSTTEST", "OK" if not F else f"{F} FEHLER"); return F


def kandidaten():
    """Export + Neuware der letzten 3 Tage (live) — der Export kann 30 h alt sein."""
    P = {}
    try:
        for l in open(EXPORT, encoding="utf-8"):
            p = json.loads(l)
            if "descriptionHtml" in p:
                P[p["id"]] = p
    except FileNotFoundError:
        pass
    from kaufwille_zeile import gql
    ab = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 3 * 86400)); after = None
    for _ in range(40):
        r = gql('query($q:String!,$a:String){products(first:100,after:$a,query:$q){pageInfo{hasNextPage endCursor} nodes{id handle title productType descriptionHtml seo{description}}}}',
                {"q": f"status:active created_at:>={ab}", "a": after})["products"]
        for p in r["nodes"]:
            P[p["id"]] = p
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]
    return P


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(1 if selbsttest() else 0)
    if selbsttest():
        sys.exit(2)
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    LIES = 'query($i:ID!){product(id:$i){id handle title status productType descriptionHtml seo{title description}}}'
    SCHREIB = 'mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}'
    if "--zurueck" in sys.argv:
        for l in open(SICHERUNG, encoding="utf-8"):
            s = json.loads(l); p = gql(LIES, {"i": s["id"]})["product"]
            if p and p["descriptionHtml"] == s["neu"]:
                print("zurück", s["handle"], gql(SCHREIB, {"p": {"id": s["id"], "descriptionHtml": s["alt"], "seo": s["seo_alt"]}})["productUpdate"]["userErrors"])
            else:
                print("übersprungen (Text seither geändert)", s["handle"])
        return
    try:
        hand = json.load(open(HAND, encoding="utf-8"))
    except FileNotFoundError:
        hand = {}
    ziele, unklar = [], []
    for p in kandidaten().values():
        t = p["descriptionHtml"] or ""
        if not re.search(r"kg|jin|斤|catt", t, re.I) or not (ist_mode(p) or re.search(r"jin\b|斤", t, re.I)):
            continue
        u, h = entscheid(p["handle"], t, hand)
        if u == "jin" and richten(t, alles=h) != t:
            ziele.append(p)
        elif u == "unklar":
            unklar.append(p)
    print(f"JIN-GEWICHT: {len(ziele)} umzurechnen, {len(unklar)} unklar")
    for p in unklar:
        print("  ? ", p["handle"], [(g, z(a), z(b), e) for g, a, b, e in spannen(p["descriptionHtml"])][:5])
    n = fehler = 0
    for p in ziele:
        q = gql(LIES, {"i": p["id"]})["product"]                      # immer den LIVE-Text nehmen
        if not q or q["status"] != "ACTIVE":
            continue
        t = q["descriptionHtml"] or ""; u, h = entscheid(q["handle"], t, hand)
        if u != "jin":
            continue
        neu = richten(t, alles=h); seo = dict(q["seo"] or {}); alt_seo = dict(seo)
        if seo.get("description") and (h or urteil(seo["description"]) in ("jin", "unklar")):
            seo["description"] = richten(seo["description"], alles=True)
        vor = [x[1:3] for x in spannen(t)][:4]; nach = [x[1:3] for x in spannen(neu)][:4]
        print("  → ", q["handle"], vor, "→", nach)
        if not scharf or neu == t:
            continue
        with open(SCHLOSS, "w") as s:
            fcntl.flock(s, fcntl.LOCK_EX)
            open(SICHERUNG, "a", encoding="utf-8").write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "id": q["id"], "handle": q["handle"],
                                                                     "alt": t, "neu": neu, "seo_alt": alt_seo}, ensure_ascii=False) + "\n")
            e = gql(SCHREIB, {"p": {"id": q["id"], "descriptionHtml": neu, "seo": seo}})["productUpdate"]["userErrors"]
        r = gql(LIES, {"i": q["id"]})["product"]
        if e or entscheid(q["handle"], r["descriptionHtml"], hand)[0] == "jin":
            fehler += 1; print("  FEHLER", q["handle"], e)
        else:
            n += 1
    if fehler:
        print(f"JIN-GEWICHT: {n} berichtigt, {fehler} Fehler"); sys.exit(1)
    print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: {n} berichtigt, {len(unklar)} unklar{'' if scharf else ' (Probelauf)'}")


if __name__ == "__main__":
    main()
