#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""farbwert_dubletten.py — legt «Blue» und «Blau» im selben Auswahlfeld zusammen.

WARUM ES DAS BRAUCHT: `farbwerte_uebersetzen.py` uebersetzt englische Farbwerte ueber
`automation/farben_de.json`. Traegt ein Produkt BEIDE Schreibweisen — «Blau» aus dem
Importer und «Blue» aus einem spaeteren Nachruester —, lehnt Shopify das Umbenennen mit
«Option value already exists» ab. Das ist richtig so: Ein Umbenennen wuerde die beiden
Werte VERSCHMELZEN und damit Varianten zusammenlegen, die verschiedene Lieferanten-SKUs
haben. Der Lauf vom 23.08. meldete diesen Fehler bei mehreren Dutzend Produkten.

Sichtbar wurde es durch die Groessen-Reparatur desselben Tages: Beim «Floralen Etuikleid»
steckten die englischen Werte vorher in «Blue-0XL»; jetzt steht «Blau» neben «Blue» in
derselben Liste, und die Kundin sieht zwei Farben, wo eine ist.

DER WEG IST DERSELBE WIE BEI groesse_im_farbwert.py: nicht umbenennen, sondern die
VARIANTEN an ihr Ziel umhaengen — und vorher pruefen, ob dieses Ziel belegt ist. Belegt
heisst hier: Es gibt bereits eine Variante mit derselben Farbe UND derselben Groesse.
Dann bleibt das GANZE Produkt unberuehrt; halb zusammengelegt ist schlimmer als roh.

⚠️ Zusammengelegt wird NUR, wenn `farben_de.json` beide Werte auf DASSELBE deutsche Wort
abbildet (oder der eine Wert bereits das Ziel des anderen ist). Zwei Farben, die sich nur
aehnlich sehen — «Hellblau» und «Himmelblau» —, bleiben getrennt: das waere geraten.


SEIT 28.12.2026 AUCH DIESELBE ANGABE IN ZWEI SCHREIBWEISEN, in Farb- UND Grössenfeldern: «Gelb-Grün»/«Gelbgrün», «16Farben»/«16 Farben»,
«QUEEN»/«Queen», «22CM»/«22cm», «XXL»/«2XL». Die Kundin sah zwei Farben mit je halber Grössenliste («Orangeblau» S–L, «Orange-Blau» XL–3XL).
Zusammengelegt wird je Wertepaar und nur ohne belegtes Ziel: Tragen beide Schreibweisen DIESELBE Grösse, sind es zwei verschiedene Artikel des Lieferanten
(gemessen: 36 von 53 Paaren, z. B. ein Lautsprecher in zwei Grössen, beide «Schwarz») — die brauchen einen Namen nach dem Bild, von Hand.
«XXL» und «2XL» bleiben getrennt, wenn es auch 0XL oder 1XL gibt (dann beginnt dort die Übergrössen-Reihe).

ENV: DRY=1 · IDS=… · MAX=n · QUELLE=<options-export.jsonl> · --selbsttest
Ledger: dropship/_farbwert_dubletten.txt
"""
import collections, json, os, re, subprocess, sys, time

SHOP = "au3j0y-hq.myshopify.com"
TOK = open("/tmp/cj_shop_token.txt").read().strip() if os.path.exists("/tmp/cj_shop_token.txt") else ""
DRY = os.environ.get("DRY") == "1"
MAX = int(os.environ.get("MAX") or 0)
QUELLE = os.environ.get("QUELLE", "/tmp/opts_frisch.jsonl")
LEDGER = "dropship/_farbwert_dubletten.txt"
FARBE = {k.lower(): v for k, v in json.load(
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "farben_de.json"),
         encoding="utf-8")).items()}
FARBFELD = ("farbe", "color", "colour", "farben")


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}})
    for i in range(8):
        r = subprocess.run(["curl", "-s", "--max-time", "60",
                            f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK,
                            "-H", "Content-Type: application/json", "-d", p],
                           capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if d.get("data"):
                return d
            if d.get("errors"):
                if "THROTTL" in json.dumps(d["errors"]).upper():
                    time.sleep(4 + i * 3); continue
                print("  GraphQL:", json.dumps(d["errors"])[:160], flush=True)
                return None
        except Exception:
            pass
        time.sleep(2 + i)
    return None


Q = ('query($id:ID!){ product(id:$id){ id title status '
     'options{ id name optionValues{ name } } '
     'variants(first:250){ nodes{ id selectedOptions{ name value } } } } }')


TRENNER = re.compile(r"[\s\-–—/·,._()]+")                # was zwei Schreibweisen unterscheidet; alles andere («S+», «A#») zählt mit
GROESSENFELD = re.compile(r"gr(?:ö|oe)sse|size", re.I)


def schluessel(w, xl=False):
    """Gleicher Schlüssel = dieselbe Angabe. Zwischen zwei Ziffern bleibt die Trennung stehen («1-2» ist nicht «12», «5,5» = «5.5»)."""
    teile = [t for t in TRENNER.split(w.strip().lower().replace("ß", "ss")) if t]; s = ""
    for t in teile:
        s += ("|" if s and s[-1].isdigit() and t[0].isdigit() else "") + t
    m = re.fullmatch(r"(x{2,7})l", s) if xl else None
    return f"{len(m.group(1))}xl" if m else s


def schreibpaare(werte, groesse=False, anzahl=None):
    """{Quellwert: Zielwert} für dieselbe Angabe in zwei Schreibweisen. Ziel = «3XL» vor «XXXL», «22 cm» vor «22CM», sonst die Schreibweise mit den meisten Ausführungen, sonst die erste."""
    xl = groesse and not any(re.fullmatch(r"[01]xl", w.strip().lower()) for w in werte); g = collections.OrderedDict()
    for w in werte:
        g.setdefault(schluessel(w, xl), []).append(w)
    aus = {}
    for k, W in g.items():
        if k and len(W) > 1:
            ziel = max(W, key=lambda w: (xl and bool(re.fullmatch(r"[3-9]XL", w)), not re.search(r"\d\s*(CM|MM|ML|KG)\b", w), (anzahl or {}).get(w, 0), -W.index(w)))
            aus.update({w: ziel for w in W if w != ziel})
    return aus


def umhaengen(feld, umzug, varianten):
    """(Eingaben, belegte Paare). varianten = [{id, sel{Feld: Wert}}]. Ein Wertepaar mit belegtem Ziel bleibt ganz stehen."""
    ein, belegt = [], []
    for alt, neu in umzug.items():
        da = {tuple(sorted(v["sel"].items())) for v in varianten}; dazu = []
        for v in varianten:
            if v["sel"].get(feld) == alt:
                z = dict(v["sel"]); z[feld] = neu
                if tuple(sorted(z.items())) in da:
                    dazu = None; break
                dazu.append((v, z))
        if dazu is None:
            belegt.append((alt, neu)); continue
        for v, z in dazu:
            v["sel"] = z; ein.append(v["id"])
    return ein, belegt


def felder_mit_doppel(optionen):
    """[(Feldname, {Quelle: Ziel})] aus [(Feldname, Werte)] — nur Farb- und Grössenfelder."""
    aus = []
    for n, W in optionen:
        g = bool(GROESSENFELD.search(n or ""))
        if g or (n or "").strip().lower() in FARBFELD:
            u = schreibpaare(W, g)
            if u:
                aus.append((n, u))
    return aus


def paare(werte):
    """Liefert {Quellwert: Zielwert} fuer Werte, die dasselbe Deutsch meinen."""
    ziel = {}
    for w in werte:
        d = FARBE.get(w.strip().lower())
        if d:
            ziel.setdefault(d, []).append(w)
    umzug = {}
    for deutsch, gruppe in ziel.items():
        # Nur zusammenlegen, wenn das deutsche Wort selbst schon als Wert dasteht
        # ODER mehrere Schreibweisen auf dasselbe Wort zeigen.
        vorhanden = [w for w in werte if w.strip() == deutsch]
        if vorhanden:
            for w in gruppe:
                if w.strip() != deutsch:
                    umzug[w] = deutsch
        elif len(gruppe) > 1:
            for w in gruppe[1:]:
                umzug[w] = gruppe[0]
    return umzug


def kandidaten_aus_export():
    ids = []
    for zeile in open(QUELLE, encoding="utf-8"):
        try:
            p = json.loads(zeile)
        except Exception:
            continue
        if not str(p.get("id", "")).startswith("gid://shopify/Product/"):
            continue
        if p.get("status") not in (None, "ACTIVE"):
            continue
        alle = [(o.get("name") or "", [(v.get("name") if isinstance(v, dict) else v) or "" for v in (o.get("optionValues") or o.get("values") or [])])
                for o in (p.get("options") or [])]
        if felder_mit_doppel(alle):
            ids.append(p["id"].split("/")[-1]); continue
        for o in (p.get("options") or []):
            if (o.get("name") or "").strip().lower() not in FARBFELD:
                continue
            werte = [(v.get("name") if isinstance(v, dict) else v) or ""
                     for v in (o.get("optionValues") or o.get("values") or [])]
            if paare(werte):
                ids.append(p["id"].split("/")[-1])
            break
    return ids


def schreibweisen(liste):
    """Je Artikel live lesen, je Wertepaar zusammenlegen, zurücklesen. Kein Ledger-Tor: entscheidend ist der Live-Stand."""
    ok = va = stehen = 0
    for pid in liste:
        d = gql(Q, {"id": f"gid://shopify/Product/{pid}"})
        p = ((d or {}).get("data") or {}).get("product")
        if not p or p["status"] != "ACTIVE":
            continue
        V = [{"id": v["id"], "sel": {s["name"]: s["value"] for s in v["selectedOptions"]}} for v in p["variants"]["nodes"]]
        if len(V) >= 250:
            continue
        anz = {o["name"]: collections.Counter(v["sel"].get(o["name"]) for v in V) for o in p["options"]}; geaendert, zeilen = set(), []
        for o in p["options"]:
            g = bool(GROESSENFELD.search(o["name"] or ""))
            if not g and (o["name"] or "").strip().lower() not in FARBFELD:
                continue
            u = schreibpaare([v["name"] for v in o["optionValues"]], g, anz[o["name"]])
            if u:
                ein, belegt = umhaengen(o["name"], u, V); geaendert |= set(ein); stehen += len(belegt)
                zeilen += [f"{a}→{b}" for a, b in u.items() if (a, b) not in belegt] + [f"⛔ {a} | {b} (zwei Artikel, Name von Hand)" for a, b in belegt]
        if not zeilen:
            continue
        print(f"  {'✅' if geaendert else '⛔'} {pid} {p['title'][:46]} · {len(geaendert)} Varianten · " + ", ".join(zeilen)[:200], flush=True)
        if not geaendert or DRY:
            ok += bool(geaendert); va += len(geaendert); continue
        vorher = {v["id"]: [s["value"] for s in v["selectedOptions"]] for v in p["variants"]["nodes"] if v["id"] in geaendert}
        r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}',
                {"p": p["id"], "v": [{"id": v["id"], "optionValues": [{"optionName": n, "name": w} for n, w in v["sel"].items()]} for v in V if v["id"] in geaendert]})
        fe = (((r or {}).get("data") or {}).get("productVariantsBulkUpdate") or {}).get("userErrors")
        if fe is None or fe:
            print(f"       ⚠️ nicht zusammengelegt: {json.dumps(fe)[:110] if fe else 'keine Antwort'}", flush=True); continue
        ok += 1; va += len(geaendert)
        with open(LEDGER, "a") as f:
            f.write(f"{pid}\tschreibweise:{len(geaendert)}\t{p['title'][:60]}\t{json.dumps(vorher, ensure_ascii=False)}\n")
        time.sleep(0.5)
    print(f"SCHREIBWEISEN: {ok} Artikel · {va} Varianten zusammengelegt · {stehen} Paare sind zwei verschiedene Artikel (Name von Hand)", flush=True)


def selbsttest():
    f = []
    def ok(n, b):
        if not b:
            f.append(n)
    s = schluessel
    ok("Bindestrich", s("Gelb-Grün") == s("Gelbgrün") == s("gelb / grün")); ok("Leerzeichen", s("16Farben") == s("16 Farben")); ok("ß", s("Weiß") == s("Weiss"))
    ok("Bereich bleibt", s("1-2") != s("12")); ok("Komma = Punkt", s("5,5") == s("5.5") != s("55")); ok("Plus zählt", s("S+") != s("S")); ok("Reihenfolge zählt", s("Rot / Blau") != s("Blau / Rot"))
    ok("XXL nur im Grössenfeld", s("XXL", True) == s("2XL", True) and s("XXL") != s("2XL")); ok("XXS bleibt", s("XXS", True) == "xxs")
    ok("Ziel = häufigste", schreibpaare(["A-B", "AB"], False, {"A-B": 1, "AB": 3}) == {"A-B": "AB"}); ok("Gleichstand = erste", schreibpaare(["A-B", "AB"]) == {"AB": "A-B"})
    ok("Übergrössen getrennt", schreibpaare(["XL", "XXL", "1XL", "2XL"], True) == {} and schreibpaare(["XL", "XXL", "0XL", "2XL"], True) == {}); ok("XXL → 2XL", schreibpaare(["2XL", "XXL"], True) == {"XXL": "2XL"})
    ok("3XL vor XXXL", schreibpaare(["XXXL", "3XL"], True, {"XXXL": 5, "3XL": 1}) == {"XXXL": "3XL"}); ok("cm klein", schreibpaare(["22CM", "22cm"], True, {"22CM": 5}) == {"22CM": "22cm"})
    V = lambda *p: [{"id": k, "sel": {"Farbe": a, "Grösse": b}} for k, (a, b) in enumerate(p)]
    v = V(("A-B", "S"), ("AB", "M")); ok("zusammenlegen", umhaengen("Farbe", {"AB": "A-B"}, v) == ([1], []) and v[1]["sel"] == {"Farbe": "A-B", "Grösse": "M"})
    v = V(("A-B", "S"), ("AB", "S"), ("AB", "M")); ok("belegt bleibt ganz stehen", umhaengen("Farbe", {"AB": "A-B"}, v) == ([], [("AB", "A-B")]) and v[2]["sel"]["Farbe"] == "AB")
    v = V(("A", "2XL"), ("A", "XXL"), ("B", "XXXL")); ok("anderes Paar geht trotzdem", umhaengen("Grösse", {"XXL": "2XL", "XXXL": "3XL"}, v) == ([2], [("XXL", "2XL")]))
    ok("nur Farb- und Grössenfelder", felder_mit_doppel([("Modell", ["A-B", "AB"]), ("Farbe", ["A-B", "AB"]), ("Schuhgrösse", ["M", "m"])]) == [("Farbe", {"AB": "A-B"}), ("Schuhgrösse", {"m": "M"})])
    print("FARBWERT-DUBLETTEN Selbsttest: " + ("OK (18)" if not f else "FEHLER " + " | ".join(f)))
    return 1 if f else 0


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if os.environ.get("IDS"):
        liste = [i.strip() for i in os.environ["IDS"].split(",") if i.strip()]
    elif os.path.exists(QUELLE):
        liste = kandidaten_aus_export()
    else:
        print(f"PAUSE ({QUELLE} fehlt — frischen Options-Export bauen)")
        return
    schreibweisen(liste)
    erledigt = set()
    if os.path.exists(LEDGER):
        # ⚠️ Ein «uebersprungen» ist KEIN Erledigt-Zeichen. Der Grund kann morgen weg sein:
        # eine Kollision loest sich auf, sobald ein anderer Lauf den doppelten Wert
        # bereinigt hat. Wer die Zeile als erledigt liest, sperrt das Produkt fuer immer
        # aus — dieselbe Falle wie beim Produktdetails-Ledger (Lehre 12.08.).
        erledigt = {z.split("\t")[0] for z in open(LEDGER)
                    if not z.split("\t")[1:2] or not z.split("\t")[1].startswith("uebersprungen")}
    offen = [i for i in liste if i not in erledigt]
    if MAX:
        offen = offen[:MAX]
    print(f"{len(liste)} Kandidaten · {len(offen)} offen" + (" · DRY" if DRY else ""),
          flush=True)

    ok = uebersprungen = varianten = 0
    for pid in offen:
        d = gql(Q, {"id": f"gid://shopify/Product/{pid}"})
        if d is None:
            print("PAUSE (Shopify antwortet nicht)"); return
        p = (d.get("data") or {}).get("product")
        if not p or p["status"] != "ACTIVE":
            continue
        fopt = next((o for o in p["options"]
                     if (o["name"] or "").strip().lower() in FARBFELD), None)
        if not fopt:
            continue
        umzug = paare([v["name"] for v in fopt["optionValues"]])
        if not umzug:
            continue
        vs = p["variants"]["nodes"]
        belegt = {tuple(sorted((s["name"], s["value"]) for s in v["selectedOptions"]))
                  for v in vs}
        eingaben, konflikt = [], None
        for v in vs:
            sel = {s["name"]: s["value"] for s in v["selectedOptions"]}
            alt = sel.get(fopt["name"], "")
            if alt not in umzug:
                continue
            ziel = dict(sel); ziel[fopt["name"]] = umzug[alt]
            schluessel = tuple(sorted(ziel.items()))
            if schluessel in belegt:
                konflikt = f"{alt} -> {umzug[alt]} kollidiert"
                break
            belegt.add(schluessel)
            eingaben.append({"id": v["id"],
                             "optionValues": [{"optionName": fopt["name"],
                                               "name": umzug[alt]}]})
        if konflikt or not eingaben:
            uebersprungen += 1
            print(f"  ⛔ {p['title'][:52]:52} — {konflikt or 'nichts zu tun'}", flush=True)
            if not DRY and konflikt:
                with open(LEDGER, "a") as f:
                    f.write(f"{pid}\tuebersprungen:{konflikt}\t{p['title'][:60]}\n")
            continue

        print(f"  ✅ {p['title'][:52]:52} {len(eingaben)} Varianten · "
              + ", ".join(f"{a}→{b}" for a, b in list(umzug.items())[:3]), flush=True)
        if DRY:
            ok += 1; varianten += len(eingaben); continue

        r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){'
                'productVariantsBulkUpdate(productId:$p,variants:$v)'
                '{userErrors{field message}}}', {"p": p["id"], "v": eingaben})
        fe = (((r or {}).get("data") or {}).get("productVariantsBulkUpdate") or {}).get("userErrors")
        if r is None or fe is None or fe:
            print(f"       ⚠️ nicht zusammengelegt: "
                  f"{json.dumps(fe)[:110] if fe else 'keine Antwort'}")
            uebersprungen += 1; time.sleep(1); continue
        ok += 1; varianten += len(eingaben)
        with open(LEDGER, "a") as f:
            f.write(f"{pid}\tzusammengelegt:{len(eingaben)}\t{p['title'][:60]}\n")
        time.sleep(0.8)

    print(f"\n{ok} Produkte · {varianten} Varianten · {uebersprungen} uebersprungen")
    print("FERTIG")


if __name__ == "__main__":
    main()
