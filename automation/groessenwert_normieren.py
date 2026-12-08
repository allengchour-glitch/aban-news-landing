#!/usr/bin/env python3
"""groessenwert_normieren.py — eine Schreibweise je Grösse im Storefront-Filter (04.10.2026).

Betreiber: «kategorien und fein filter verbessern». Der Filter «Grösse» (Search & Discovery, Quelle Option «Grösse»)
führt jede Schreibweise als eigenen Wert: auf /collections/sub-kleider standen «US10» und «US 10», «S To M»,
«L To XL» und «F». Gemessen am Bulk-Export (16'895 Produkte mit Grössen, 1'204 Werte):
  «140cm» 458× neben «140 cm» 738× → «140 cm» · «US 10» 14× neben «US10» 56× → «US10» · «F» (einziger Wert) →
  «Einheitsgrösse» · «S to M» → «S/M» · «Girls 3 To 4Y» → «3–4 Jahre» · «M 50 To 55» → «M (50–55)» ·
  Kauderwelsch «Light Blue-European And American Size XS» / «Extra Small XS-Snake Head Manicure» → «XS».
NICHT angefasst: «0XL»/«1XL» (200 Produkte) — ob 0XL = XL meint, ist nicht belegbar; falsch umbenannt = Fehlkauf.
Kollision (neuer Wert existiert schon in derselben Option) → nichts schreiben, melden.
Quelle: /tmp/farbmuster_export.jsonl (Bulk mit Optionen, täglich von farbmuster_filter.py).

08.12.2026 (Betreiber «Elektronik-Filter … sehr professionell», Sitzung «entscheide alles selber»): MILLIMETER. Auf /collections/uhrenarmbaender-smartwatch
(246 Produkte) zeigte «Grösse» 100 Werte (die Obergrenze der Facette; gezählt waren mindestens 126 verschiedene → mindestens 26 fehlten ganz): «38MM», «38 mm» und «38mm» als drei
Einträge, «38or40or41MM», «38to40to41mm», «38.40.41mm», «38mm40mm41mm» für dieselbe Gruppe. `mm_wert()`: eine Schreibweise je Angabe —
  «22MM»/«22mm» → «22 mm» · «2.5mm» → «2.5 mm» · Gehäusegrössen-Gruppen von Smartwatch-Armbändern (nur wenn JEDE Zahl eine Uhrengrösse ist:
  38 40 41 42 44 45 46 49) → «38/40/41 mm» (aufsteigend, Schrägstrich) · «38to41mm» = alle Gehäusegrössen von 38 bis 41 → «38/40/41 mm» ·
  stetiger Bereich («4to5mm», «5-6mm») → «4–5 mm».
Faustregel wie bei «0XL»: nur umschreiben, was verlustfrei dasselbe sagt. NIE angefasst: Fremdtext vor/hinter der Angabe («7generations 41mm»,
«Apple 38mm40mm41mm»), Masse mit Einheitenmix («32mmx70cm», «350×250mm»), Zahlen ohne Einheit («38or40or41», «38–40»), Grösse+Länge («38L», «38 mm L»),
Tippfehler («42or44or44mm», «40to38mm»), Dezimalzahlen mit zwei Stellen («58.35mm»).
Sicherheit: Produkte mit Tag printful_personalized_product (Editor/POD) werden übersprungen; nach jedem Schreiben liest das Werkzeug die Optionswerte zurück.
  python3 automation/groessenwert_normieren.py         (trocken)
  SCHARF=1 python3 automation/groessenwert_normieren.py
  LEDGER=<datei> SCHARF=1 python3 automation/groessenwert_normieren.py     (Ledger-Datei für einen einzelnen Lauf, z. B. unter dropship/<aufgabe>/sicherung/)
  python3 automation/groessenwert_normieren.py --selbsttest                (kein Netz, schreibt nichts)
  python3 automation/groessenwert_normieren.py --zurueck <ledger.tsv>      (trocken; mit SCHARF=1 stellt es alt für neu wieder her, Kollision → überspringen)
"""
import json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORT = os.environ.get("EXPORT", "/tmp/farbmuster_export.jsonl")
LEDGER = os.environ.get("LEDGER") or os.path.join(REPO, "dropship/_groessenwert_normiert.tsv")
SCHARF = os.environ.get("SCHARF") == "1"
POD_TAG = "printful_personalized_product"   # Editor/POD («Selbst gestalten») ist heilig: dort schreibt dieses Werkzeug nie
GROESSE = re.compile(r"grösse|groesse|size", re.I)
REGELN = [
    (re.compile(r"^(\d{2,3})\s?cm$", re.I), lambda m: f"{m.group(1)} cm"),
    (re.compile(r"^US (\d{1,2}W?)$"), lambda m: f"US{m.group(1)}"),   # 06.10.: + Plus-Grössen «US 16W»
    (re.compile(r"^Girls (\d+) To (\d+)Y$", re.I), lambda m: f"{m.group(1)}–{m.group(2)} Jahre"),
    (re.compile(r"^(XXS|XS|S|M|L|XL|XXL|XXXL) (\d+) To (\d+)$", re.I), lambda m: f"{m.group(1).upper()} ({m.group(2)}–{m.group(3)})"),
    (re.compile(r"^(XXS|XS|S|M|L|XL|XXL|XXXL) to (XXS|XS|S|M|L|XL|XXL|XXXL)$", re.I), lambda m: f"{m.group(1).upper()}/{m.group(2).upper()}"),
    (re.compile(r"^.*European And American Size (XXS|XS|S|M|L|XL|XXL|XXXL)$", re.I), lambda m: m.group(1).upper()),
    (re.compile(r"^(?:Extra Small|Small Size|Medium|Large) (XS|S|M|L)-Snake Head Manicure$", re.I), lambda m: m.group(1).upper()),
]


# ───────────── Millimeter (08.12.2026) ─────────────
# Smartwatch-Gehäusegrössen in mm (Apple Watch u. a.). Nur wenn JEDE Zahl einer Angabe hier steht, darf eine Aufzählung/ein «to»-Bereich zur
# Gruppe «a/b/c mm» zusammengefasst werden — «38.40mm» ist dann KEINE Dezimalzahl, «2.5mm» und «58.35mm» schon.
UHR_MM = [38, 40, 41, 42, 44, 45, 46, 49]
_TOK = re.compile(r"\d+|mm|or|to|und|and|[./,–\-]|\s+", re.I)


def _uhr_liste(z):
    if len(z) < 2 or len(set(z)) != len(z) or not all(x in UHR_MM for x in z):
        return None
    return "/".join(str(x) for x in sorted(z)) + " mm"


def mm_wert(w):
    """Eine Schreibweise je Millimeter-Angabe → neuer Wert oder None (nichts tun: schon richtig oder nicht eindeutig). Rein, kein Netz."""
    t = (w or "").strip().lower()
    if not t.endswith("mm") or not t[:1].isdigit():
        return None
    toks = _TOK.findall(t)
    if "".join(toks) != t:
        return None                                       # Fremdtext («7generations 41mm», «32mmx70cm», «350×250mm») bleibt unberührt
    m = re.fullmatch(r"(\d{1,3}(?:[.,]\d)?)\s?mm", t)    # Einzelwert «22MM» → «22 mm», «2.5mm» → «2.5 mm»
    if m:
        return f"{m.group(1).replace(',', '.')} mm"
    m = re.fullmatch(r"((?:\d{2}){2,5})\s?mm", t)        # «384041MM» = 38/40/41 (zusammengeschrieben)
    if m:
        s = m.group(1)
        return _uhr_liste([int(s[i:i + 2]) for i in range(0, len(s), 2)])
    zahlen = [int(k) for k in toks if k.isdigit()]
    seps = [k for k in toks if not k.isdigit() and k != "mm" and not k.isspace()]
    if len(zahlen) < 2 or any(len(k) > 3 for k in toks if k.isdigit()):
        return None
    bereich = [k for k in seps if k in ("to", "–", "-")]
    liste = [k for k in seps if k in ("or", "und", "and", "/", ",", ".")]
    if len(bereich) + len(liste) != len(seps) or (bereich and liste):
        return None
    if bereich:
        if len(zahlen) == 2 and zahlen[0] < zahlen[1]:
            if all(x in UHR_MM for x in zahlen):          # «38to41mm» = alle Gehäusegrössen von 38 bis 41 (höchstens 4)
                ganz = [x for x in UHR_MM if zahlen[0] <= x <= zahlen[1]]
                return _uhr_liste(ganz) if len(ganz) <= 4 else None
            return f"{zahlen[0]}–{zahlen[1]} mm"           # stetiger Bereich («4to5mm», «5-6mm»)
        return _uhr_liste(zahlen) if len(zahlen) >= 3 else None   # «38to40to41mm» = Aufzählung
    return _uhr_liste(zahlen)                             # reine Aufzählung (or / und / . / Leerzeichen / wiederholte Einheit)


def neuer_wert(w, alle):
    if w == "F" and alle == ["F"]:
        return "Einheitsgrösse"
    for rx, f in REGELN:
        m = rx.match(w)
        if m:
            n = f(m)
            return n if n != w else None
    n = mm_wert(w)
    return n if n and n != w else None


def baue_plan(zeilen):
    """Export-Zeilen (Text oder dict) → (plan, kollisionen). plan = [(produkt-id, titel, optionsname, {alt: neu})]. Rein, kein Netz."""
    plan, kollision = [], 0
    for z in zeilen:
        p = json.loads(z) if isinstance(z, str) else z
        for o in p.get("options") or []:
            if not GROESSE.search(o.get("name", "")):
                continue
            alle = [v["name"] for v in o.get("optionValues", [])]
            aend = {w: neuer_wert(w, alle) for w in alle}
            aend = {a: n for a, n in aend.items() if n}
            if not aend:
                continue
            ziel = [aend.get(w, w) for w in alle]
            if len(set(ziel)) != len(ziel):
                kollision += 1; print("  Kollision", p["title"][:50], aend); continue
            plan.append((p["id"], p["title"], o["name"], aend))
    return plan, kollision


def main():
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 30 * 3600:
        print(f"PAUSE: {EXPORT} fehlt oder ist älter als 30 h"); return
    plan, kollision = baue_plan(open(EXPORT))
    print(f"{'SCHARF' if SCHARF else 'TROCKEN'}: {len(plan)} Produkte, {sum(len(a) for *_, a in plan)} Werte, {kollision} Kollisionen")
    for pid, t, on, a in plan[:8]:
        print("  ", t[:50], a)
    if not SCHARF:
        return
    ok = fehl = pod = abweich = 0
    for pid, t, on, a in plan:
        live = gql('query($id:ID!){product(id:$id){tags options{id name optionValues{id name}}}}', {"id": pid})["product"]
        if live and POD_TAG in (live.get("tags") or []):
            pod += 1; continue
        o = next((x for x in (live or {}).get("options", []) if x["name"] == on), None)
        if not o:
            continue
        werte = [{"id": v["id"], "name": a[v["name"]]} for v in o["optionValues"] if v["name"] in a]
        if not werte:
            continue
        r = gql('mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,'
                'option:$o,optionValuesToUpdate:$v){userErrors{message}}}', {"p": pid, "o": {"id": o["id"]}, "v": werte})
        if r["productOptionUpdate"]["userErrors"]:
            fehl += 1; print("  ⚠️", t[:50], r["productOptionUpdate"]["userErrors"]); continue
        ok += 1
        geschrieben = {v["name"]: a[v["name"]] for v in o["optionValues"] if v["name"] in a}   # was LIVE stand (nur das schreiben wir ins Ledger)
        with open(LEDGER, "a", encoding="utf-8") as f:
            for alt, neu in geschrieben.items():
                f.write(f"{time.strftime('%Y-%m-%d')}\t{pid}\t{on}\t{alt}\t{neu}\n")
        # Rücklesen: die neuen Werte stehen da, die alten nicht mehr
        nach = gql('query($id:ID!){product(id:$id){options{name optionValues{name}}}}', {"id": pid})["product"]
        namen = {v["name"] for x in (nach or {}).get("options", []) if x["name"] == on for v in x["optionValues"]}
        if not (set(geschrieben.values()) <= namen and not (set(geschrieben) & namen)):
            abweich += 1; print("  ⚠️ Rücklesen weicht ab:", t[:50], sorted(namen)[:8])
    print(f"FERTIG: {ok} Produkte umbenannt, {fehl} Fehler" + (f", {pod} Editor/POD übersprungen" if pod else "")
          + f", Rücklesen {ok - abweich} von {ok} ok")


def zurueck(pfad):
    """Rückweg: stellt für jede Ledger-Zeile (Datum, Produkt, Option, alt, neu) den alten Wert wieder her. Trocken, ausser SCHARF=1."""
    je = {}
    for z in open(pfad, encoding="utf-8"):
        f = z.rstrip("\n").split("\t")
        if len(f) == 5:
            je.setdefault((f[1], f[2]), {})[f[4]] = f[3]
    print(f"{'SCHARF' if SCHARF else 'TROCKEN'} ZURÜCK: {len(je)} Produkt/Option-Paare aus {pfad}")
    if not SCHARF:
        return
    ok = kol = 0
    for (pid, on), karte in je.items():
        live = gql('query($id:ID!){product(id:$id){options{id name optionValues{id name}}}}', {"id": pid})["product"]
        o = next((x for x in (live or {}).get("options", []) if x["name"] == on), None)
        if not o:
            continue
        namen = [v["name"] for v in o["optionValues"]]
        ziel = [karte.get(n, n) for n in namen]
        if len(set(ziel)) != len(ziel):
            kol += 1; print("  Kollision beim Zurückstellen, übersprungen:", pid, on); continue
        werte = [{"id": v["id"], "name": karte[v["name"]]} for v in o["optionValues"] if v["name"] in karte]
        if not werte:
            continue
        r = gql('mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,'
                'option:$o,optionValuesToUpdate:$v){userErrors{message}}}', {"p": pid, "o": {"id": o["id"]}, "v": werte})
        if r["productOptionUpdate"]["userErrors"]:
            print("  ⚠️", pid, r["productOptionUpdate"]["userErrors"]); continue
        ok += 1
    print(f"ZURÜCK FERTIG: {ok} Produkte wiederhergestellt, {kol} Kollisionen übersprungen")


# ───────────── Selbsttest ─────────────
MM_FAELLE = [
    # (Eingabe, erwartet; None = unverändert lassen)
    ("22MM", "22 mm"), ("22mm", "22 mm"), ("22 mm", None), ("8MM", "8 mm"), ("2.5mm", "2.5 mm"), ("16.5MM", "16.5 mm"), ("2,5mm", "2.5 mm"),
    ("38.40mm", "38/40 mm"), ("38.40.41mm", "38/40/41 mm"), ("42.44.45.49mm", "42/44/45/49 mm"), ("38or40or41MM", "38/40/41 mm"),
    ("41or40or38MM", "38/40/41 mm"), ("38mm40mm41mm", "38/40/41 mm"), ("38MM40MM41MM", "38/40/41 mm"), ("38mm 40mm 41mm", "38/40/41 mm"),
    ("38to40to41mm", "38/40/41 mm"), ("38to41mm", "38/40/41 mm"), ("42to45mm", "42/44/45 mm"), ("42to44mm", "42/44 mm"),
    ("42or44or45or49or46MM", "42/44/45/46/49 mm"), ("384041MM", "38/40/41 mm"), ("42444549MM", "42/44/45/49 mm"),
    ("38 40mm", "38/40 mm"), ("38 40 mm", "38/40 mm"), ("42 44mm", "42/44 mm"), ("38–40 mm", "38/40 mm"), ("38–40mm", "38/40 mm"),
    ("38 und 41 mm", "38/41 mm"), ("40mmor38mm", "38/40 mm"), ("40mmto41mm", "40/41 mm"), ("38/40/41mm", "38/40/41 mm"), ("45or49mm", "45/49 mm"),
    ("38 mm", "38 mm"), (" 38 mm ", "38 mm"),
    ("4to5mm", "4–5 mm"), ("5-6mm", "5–6 mm"), ("11 to 12MM", "11–12 mm"), ("8–15 mm", None), ("4–5 mm", None),
    # unverändert: schon richtig oder nicht eindeutig
    ("38/40 mm", None), ("38/40/41 mm", None), ("38 mm", None), ("3.17 mm", None), ("58.35mm", None), ("0.26 4.1mm", None), ("7.1 9.0mm", None),
    ("32mmx70cm", None), ("32MMx40CM", None), ("350×250mm", None), ("5x15to6x17mm", None), ("Inner Ring 165mm", None), ("7generations 41mm", None),
    ("Apple 38mm40mm41mm", None), ("Watch 49mm", None), ("38 mm L", None), ("38L", None), ("38XS", None), ("42or44or44mm", None), ("40to38mm", None),
    ("38–45 mm", None), ("20or22mm", None), ("2-3-4mm", None), ("38or40or41", None), ("38–40", None), ("38", None), ("L", None), ("", None),
    ("Silber, 2 mm × 35 cm", None), ("12MMx270CM", None), ("Rot-38MM", None), ("38to41mm Small Size", None), ("3837mm", None),
    ("5to4mm", None), ("10–4 mm", None), ("38x40mm", None), ("38×40mm", None), ("38to40or41mm", None), ("38 40 41", None), ("42to44to43mm", None), ("40/38mm", "38/40 mm"),
    # die alten Regeln bleiben, wie sie waren
    ("140cm", "140 cm"), ("US 10", "US10"), ("S to M", "S/M"), ("US 16W", "US16W"), ("Girls 3 To 4Y", "3–4 Jahre"),
]
ZIELFORM = re.compile(r"^(?:\d{1,3}(?:\.\d)?|\d{1,3}–\d{1,3}|\d{2}(?:/\d{2})+) mm$")


def selbsttest():
    fehler = []
    for ein, erw in MM_FAELLE:
        got = neuer_wert(ein, [ein])
        if got != erw:
            fehler.append(f"neuer_wert({ein!r}) = {got!r}, erwartet {erw!r}")
        if erw and not ZIELFORM.match(erw) and "mm" in erw and not ein.lower().startswith(("us", "girls")) and "cm" not in erw:
            fehler.append(f"Zielform unzulässig: {erw!r}")
        if erw and neuer_wert(erw, [erw]) is not None:
            fehler.append(f"nicht idempotent: {erw!r} ändert sich nochmals")
    # Plan: Kollision (zwei Schreibweisen derselben Grösse in EINEM Produkt) → nichts schreiben
    p1 = {"id": "p1", "title": "A", "options": [{"name": "Grösse", "optionValues": [{"name": "38MM"}, {"name": "38 mm"}]}]}
    p2 = {"id": "p2", "title": "B", "options": [{"name": "Grösse", "optionValues": [{"name": "38MM"}, {"name": "40MM"}, {"name": "41MM"}]}]}
    p3 = {"id": "p3", "title": "C", "options": [{"name": "Farbe", "optionValues": [{"name": "38MM"}]}]}      # keine Grössen-Option → nie anfassen
    p4 = {"id": "p4", "title": "D", "options": [{"name": "Grösse", "optionValues": [{"name": "42to44mm"}, {"name": "38 mm L"}]}]}
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        plan, kol = baue_plan([p1, p2, p3, p4])
    if kol != 1:
        fehler.append(f"Kollisionen {kol}, erwartet 1")
    ids = [x[0] for x in plan]
    if ids != ["p2", "p4"]:
        fehler.append(f"Plan {ids}, erwartet ['p2', 'p4']")
    if plan and plan[0][3] != {"38MM": "38 mm", "40MM": "40 mm", "41MM": "41 mm"}:
        fehler.append(f"Plan p2 falsch: {plan[0][3]}")
    if len(plan) > 1 and plan[1][3] != {"42to44mm": "42/44 mm"}:
        fehler.append(f"Plan p4 falsch: {plan[1][3]}")
    for f in fehler:
        print("⚠️", f)
    print(f"SELBSTTEST groessenwert_normieren: {len(MM_FAELLE)} Fälle + Plan/Kollision, {len(fehler)} Fehler")
    return 1 if fehler else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zurueck" in sys.argv:
        i = sys.argv.index("--zurueck")
        if i + 1 >= len(sys.argv):
            sys.exit("--zurueck braucht den Pfad der Ledger-Datei")
        zurueck(sys.argv[i + 1])
    else:
        main()
