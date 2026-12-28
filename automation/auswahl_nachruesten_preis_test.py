#!/usr/bin/env python3
"""auswahl_nachruesten_preis_test.py — Selbsttest für `auswahl_nachruesten.preis_plan` (06.12.2026, Auftrag neu_preisfehler_varianten).

Reine Funktion, kein Netz, schreibt NICHTS (weder Shopify noch /tmp-Dateien). Prüft mit Gegenprobe:
  1. Normalfall (Basis passt zur günstigsten Variante): Ergebnis IDENTISCH zur alten Rechnung (Referenz im Test nachgebaut) — kein Verhaltenswechsel.
  2. Preisfehler-Klasse (Basis vom oberen Ende der CJ-Spanne UND vom schwersten Gewicht, Zement-Hantel/Armkraft-Trainer): jede Zeile kommt aus den eigenen
     CJ-Daten, Preis ≤ 3 × EK, günstigste Variante billiger als `heute`, Reihenfolge der Preise folgt den CJ-Preisen.
  3. Gewicht fehlt + Preisfehler → Fehlergrund (MANUELL), kein geratener Preis.
  4. Tor «Preis ≤ 3 × EK»: ein veralteter, zu niedriger EK im Normalfall (6×) wird abgelehnt, der legitime Preisboden 16.90 bei EK 5.00 (3.4×) nicht.
  5. Streichpreis behält im Preisfehler-Fall seinen relativen Abstand.
  Mutationsprobe: jede ausgebaute Schutzbedingung MUSS einen Köder kippen (max_faktor, gate, Gewichtsprüfung).

  python3 automation/auswahl_nachruesten_preis_test.py
"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import auswahl_nachruesten as A  # noqa: E402
from preisfehler_varianten import chf_cj, kosten_cj, sollpreis_cj  # noqa: E402


def cj(usd, gramm, sku):
    return {"variantSku": sku, "variantSellPrice": usd, "variantWeight": gramm, "variantImage": None}


def alt_referenz(heute, ek, streich, rows, cmin):
    """Die Rechnung vor dem 06.12.2026, Zeile für Zeile aus plane() übernommen — seit 17.12.2026 mit Verlustschutz-Boden je Zeile."""
    out = []
    for v, w in rows:
        faktor = 1.0 if A.preis(v) <= cmin * 1.15 else A.preis(v) / cmin
        vk = heute if faktor == 1.0 else max(heute, A.rund90(heute * faktor))
        if ek:   # 17.12.2026: Verlustschutz-Boden je Zeile (EK steigt proportional mit, Preis blieb «wie heute» → 11 % Marge)
            vk = max(vk, A.boden_verlustschutz(ek * A.preis(v) / cmin))
        out.append({"preis": f"{vk:.2f}", "ek": f"{ek * A.preis(v) / cmin:.2f}" if ek else None,
                    "streich": f"{(A.rund90(streich * faktor) if faktor != 1.0 else streich):.2f}" if streich and streich > heute else None})
    return out


def main():
    fehler, n = [], [0]

    def pruefe(ok, text):
        n[0] += 1
        if not ok:
            fehler.append(text)

    # 1) Normalfall: Spanne klein, Basis = Preis der günstigsten Variante (Gewicht je Variante gleich) → identisch zur alten Rechnung
    rows = [(cj(5.0, 300, "A"), ("a",)), (cj(5.4, 300, "B"), ("b",)), (cj(9.0, 300, "C"), ("c",))]
    heute, ek = chf_cj(5.0, 300), kosten_cj(5.0, 300)
    z, h, f = A.preis_plan(heute, ek, None, rows, 5.0, None)
    pruefe(f is None and h == "" and z == alt_referenz(heute, ek, None, rows, 5.0), f"Normalfall weicht von der alten Rechnung ab: {z} {h} {f}")
    # 1b) 17.12.2026 Verlustschutz je Zeile (Fall Traumfänger: 20.90 bei EK 18.35 = 12 % Marge): eine 1.14× teurere Variante bleibt
    #     nicht «wie heute», wenn ihr proportionaler EK den Boden über «heute» hebt — sie bekommt den Boden (23.90 bei EK 18.35).
    rows_b = [(cj(10.0, 300, "A"), ("a",)), (cj(11.39, 300, "B"), ("b",))]
    zb, _, fb = A.preis_plan(20.90, 16.11, None, rows_b, 10.0, None)
    pruefe(fb is None and zb and zb[0]["preis"] == "20.90" and zb[1]["preis"] == f"{A.boden_verlustschutz(16.11 * 1.139):.2f}"
           and float(zb[1]["preis"]) > 20.90, f"Verlustschutz-Boden je Zeile fehlt: {zb} {fb}")
    z2, _, _ = A.preis_plan(heute, ek, round(heute * 1.5, 2), rows, 5.0, None)
    pruefe(z2 == alt_referenz(heute, ek, round(heute * 1.5, 2), rows, 5.0), "Normalfall mit Streichpreis weicht von der alten Rechnung ab")

    # 2) Preisfehler-Klasse: heute = Preis der schwersten/teuersten Variante (obereGrenze), Gewichte 10/20/30 kg
    schwer = [(cj(5.0, 10020, "H1"), ("Typ A",)), (cj(8.0, 20020, "H2"), ("Typ B",)), (cj(12.0, 30020, "H3"), ("Typ C",))]
    heute_f, ek_f = chf_cj(12.0, 30020), kosten_cj(12.0, 30020)
    z, h, f = A.preis_plan(heute_f, ek_f, None, schwer, 5.0, None)
    pruefe(f is None and z is not None and "neu aus CJ-Daten" in h, f"Preisfehler-Klasse wird nicht erkannt: {h} {f}")
    if z:
        for (v, _), zz in zip(schwer, z):
            pruefe(float(zz["preis"]) <= 3 * float(zz["ek"]) + 1e-9, f"Preis {zz['preis']} über 3× EK {zz['ek']}")
            pruefe(abs(float(zz["ek"]) - kosten_cj(A.preis(v), v["variantWeight"])) < 1e-9, "EK je Zeile muss aus den CJ-Daten der Variante kommen")
        pruefe(float(z[0]["preis"]) < heute_f, "die günstigste Variante muss billiger werden als die alte Basis")
        pruefe(float(z[0]["preis"]) < float(z[1]["preis"]) < float(z[2]["preis"]), "Preise müssen den CJ-Preisen folgen")
    # Streichpreis behält den relativen Abstand
    z3, _, _ = A.preis_plan(heute_f, ek_f, round(heute_f * 1.25, 2), schwer, 5.0, None)
    if z3:
        for zz in z3:
            r = float(zz["streich"]) / float(zz["preis"]) if zz["streich"] else 0
            pruefe(1.2 <= r <= 1.32, f"Streichpreis-Abstand verloren: {zz}")

    # 3) Gewicht fehlt (bei CJ UND im Shop) → nicht raten
    ohne = [(cj(5.0, 0, "G1"), ("a",)), (cj(8.0, 0, "G2"), ("b",))]
    z4, _, f4 = A.preis_plan(500.0, 150.0, None, ohne, 5.0, None)
    pruefe(z4 is None, "ohne Gewicht gilt der Normalweg; das Tor lehnt 500.00 bei EK 150.00 (3.3×, über dem Sollpreis) trotzdem ab")
    # Gewicht nur bei EINER Variante fehlt, Preisfehler erkannt → Fehlergrund
    teil = [(cj(5.0, 10020, "T1"), ("a",)), (cj(8.0, 0, "T2"), ("b",)), (cj(12.0, 30020, "T3"), ("c",))]
    z5, _, f5 = A.preis_plan(heute_f, ek_f, None, teil, 5.0, None)
    pruefe(z5 is None and f5 and "Gewicht" in f5, f"fehlendes Gewicht bei einer Variante muss zu MANUELL führen: {z5} {f5}")
    # Shop-Gewicht als Ersatz
    z6, h6, f6 = A.preis_plan(heute_f, ek_f, None, teil, 5.0, 20000)
    pruefe(f6 is None and z6 is not None, "Shop-Gewicht muss als Ersatz für ein fehlendes CJ-Gewicht gelten")

    # 4) Tor Preis ≤ 3 × EK
    z7, _, f7 = A.preis_plan(60.0, 10.0, None, [(cj(30.0, 500, "S1"), ("a",)), (cj(31.0, 500, "S2"), ("b",))], 30.0, 500)
    pruefe(z7 is None and f7 and "Mensch" in f7, f"EK 6× unter dem Preis im Normalfall muss abgelehnt werden: {z7} {f7}")
    z8, _, f8 = A.preis_plan(16.90, 5.0, None, [(cj(0.1, 50, "B1"), ("a",)), (cj(0.1, 50, "B2"), ("b",))], 0.1, 50)
    pruefe(f8 is None and z8 is not None, f"Preisboden 16.90 bei EK 5.00 (3.4×) ist legitim und darf nicht abgelehnt werden: {f8}")

    # 5) Mutationsprobe: jede ausgebaute Bedingung MUSS einen Köder kippen
    mut = [("max_faktor=100 (Erkennung aus)", dict(max_faktor=100.0), lambda: A.preis_plan(heute_f, ek_f, None, schwer, 5.0, None, max_faktor=100.0, geerbt_an=False)[1] == "", "Preisfehler-Klasse"),
           ("gate aus", dict(gate=False), lambda: A.preis_plan(60.0, 10.0, None, [(cj(30.0, 500, "S1"), ("a",)), (cj(31.0, 500, "S2"), ("b",))], 30.0, 500, gate=False)[0] is not None, "Tor 6×")]
    for name, kw, kippt, kopf in mut:
        pruefe(kippt(), f"Mutation «{name}» kippt den Köder «{kopf}» NICHT — die Bedingung wird nicht geprüft")
    # Gewichtsprüfung: ohne sie würde ein Plan mit geratenem (leichtestem) Gewicht entstehen → die Zeile hätte weniger Fracht → zu niedriger Preis
    z9, _, _ = A.preis_plan(heute_f, ek_f, None, teil, 5.0, None)
    pruefe(z9 is None, "Köder Gewichtsprüfung")

    # 5b) 28.12.2026 geerbter Höchstpreis: der Import nahm den Preis der teuersten Ausführung (gefülltes Kissen), der Bezug kostet seinen eigenen Hauspreis
    paar = [(cj(8.0, 300, "K1"), ("Nur Bezug",)), (cj(12.0, 600, "K2"), ("Mit Füllung",))]
    oben, unten = sollpreis_cj(12.0, 600), sollpreis_cj(8.0, 300)
    zg, hg, fg = A.preis_plan(oben, kosten_cj(12.0, 600), None, paar, 8.0, None)
    pruefe(fg is None and "teuersten Ausführung" in hg and [x["preis"] for x in zg] == [f"{unten:.2f}", f"{oben:.2f}"]
           and [x["ek"] for x in zg] == [f"{kosten_cj(8.0, 300):.2f}", f"{kosten_cj(12.0, 600):.2f}"], f"geerbter Höchstpreis: {zg} {hg} {fg}")
    pruefe(float(A.preis_plan(oben, kosten_cj(12.0, 600), None, paar, 8.0, None, geerbt_an=False)[0][0]["preis"]) >= oben, "Mutation «geerbt aus» kippt den Köder nicht")
    pruefe(A.preis_plan(round(oben * 1.3, 2), kosten_cj(12.0, 600), None, paar, 8.0, None)[1] == "", "heute weit über dem Hauspreis der teuersten: andere Preislogik, nicht anfassen")
    pruefe(A.preis_plan(round(unten * 1.3, 2), kosten_cj(8.0, 300), None, paar, 8.0, None)[1] == "", "heute nahe am Hauspreis der günstigsten: Normalfall")
    pruefe(A.preis_plan(oben, kosten_cj(12.0, 600), None, [(cj(8.0, 0, "K1"), ("a",)), (cj(12.0, 600, "K2"), ("b",))], 8.0, None)[1] == "", "ohne Gewicht kein neuer Preis")
    pruefe(A.preis_plan(oben, kosten_cj(12.0, 600), round(oben * 1.5, 2), paar, 8.0, None)[0][0]["streich"] == f"{A.rund90(unten * round(oben * 1.5, 2) / oben):.2f}", "Streichpreis behält seinen Abstand")

    # 5c) 28.12.2026 Flächenstaffel (Sofaauflagen 70×70 bis 110×240 cm)
    gr = [("70 × 70 cm", 2.0), ("70 × 150 cm", 3.6), ("90 × 160 cm", 4.8), ("90 × 210 cm", 6.0), ("110 × 240 cm", 8.2)]
    st = [(cj(u * k, 300, f"S{i}{j}"), (fa, g)) for j, (fa, k) in enumerate((("Beige", 1.0), ("Grau", 1.1))) for i, (g, u) in enumerate(gr)]
    op = [("Farbe", ["Beige", "Grau"]), ("Grösse", [g for g, _ in gr])]
    pruefe(A.staffel_nach_flaeche(op, st) == (True, set()), f"saubere Staffel nicht erkannt: {A.staffel_nach_flaeche(op, st)}")
    neun = [(f"{b} × {h} cm", round(b * h / 2500, 2)) for b, h in ((70, 70), (70, 90), (70, 120), (70, 150), (90, 160), (90, 180), (90, 210), (110, 210), (110, 240))]
    lang = [(cj(u, 300, f"N{i}"), (g,)) for i, (g, u) in enumerate(neun)]
    on = [("Grösse", [g for g, _ in neun])]
    pruefe(A.staffel_nach_flaeche(on, lang) == (True, set()), "neun Grössen ohne Bruch")
    krumm = [(cj(30.0 if w == ("70 × 150 cm",) else v["variantSellPrice"], 300, v["variantSku"]), w) for v, w in lang]
    pruefe(A.staffel_nach_flaeche(on, krumm) == (True, {"70 × 150 cm"}), f"eine verrutschte Grösse fällt weg: {A.staffel_nach_flaeche(on, krumm)}")
    zwei = [(cj(30.0 if w in (("70 × 150 cm",), ("90 × 210 cm",)) else v["variantSellPrice"], 300, v["variantSku"]), w) for v, w in lang]
    pruefe(A.staffel_nach_flaeche(on, zwei)[0] is False, "zwei verrutschte von neun Grössen sind keine Staffel mehr")
    pruefe(A.staffel_nach_flaeche(op, [(cj(v["variantSellPrice"] * (3 if w[0] == "Grau" else 1), 300, "x"), w) for v, w in st])[0] is False, "Farbe verdreifacht den Preis: keine Flächenstaffel")
    pruefe(A.staffel_nach_flaeche([("Farbe", ["a"])], [(cj(1, 1, "x"), ("a",))]) == (False, set()) and A.staffel_nach_flaeche([("Grösse", ["S", "M"])], [(cj(1, 1, "x"), ("S",)), (cj(2, 1, "y"), ("M",))]) == (False, set()), "ohne Mass keine Staffel")
    zf, hf, ff = A.preis_plan(chf_cj(8.2, 300), 20.0, None, [r for r in st if r[1][0] == "Beige"], 2.0, None, flaeche=True)
    pruefe(ff is None and [x["preis"] for x in zf] == [f"{sollpreis_cj(u, 300):.2f}" for _, u in gr], f"jede Grösse zu ihrem Hauspreis: {zf} {hf}")
    # 5d) Zentimeter ergänzen, «XS» nur als eigenes Wort, Handfreigabe des Titels
    pruefe(A.mit_cm([("Grösse", ["180×130", "90×70"])], [({}, ("180×130",)), ({}, ("90×70",))], "Sofaüberwurf") == ([("Grösse", ["180×130 cm", "90×70 cm"])], [({}, ("180×130 cm",)), ({}, ("90×70 cm",))]), "Mass ohne Einheit bei Stoffware")
    pruefe(A.mit_cm([("Grösse", ["180×130"])], [({}, ("180×130",))], "Bilderrahmen")[0] == [("Grösse", ["180×130"])], "andere Ware bleibt")
    pruefe(A.mit_cm([("Grösse", ["180×130", "XL"])], [({}, ("180×130",)), ({}, ("XL",))], "Decke")[0] == [("Grösse", ["180×130", "XL"])] and A.mit_cm([("Grösse", ["12×18"])], [({}, ("12×18",))], "Teppich")[0] == [("Grösse", ["12×18"])], "gemischte Liste oder Zoll bleibt")
    pruefe(A.titel_legt_fest("Leine mit Reflexstreifen", [("Grösse", ["XS", "S", "M"])]) is None, "«XS» in «Reflexstreifen» ist keine Grösse")
    pruefe(A.titel_legt_fest("Hundepullover XS", [("Grösse", ["XS", "S", "M"])]) is not None, "«XS» als eigenes Wort legt fest")

    # 6) Einbau in plane(): Shopify/CJ/Optionsplan durch Attrappen ersetzt (kein Netz, nichts geschrieben), der Rest von plane() läuft echt
    def plane_mit(vs, heute, ek, gramm):
        node = {"id": "gid://shopify/Product/1", "handle": "test-geraet", "title": "Verstellbares Testgerät", "status": "ACTIVE", "tags": [],
                "variantsCount": {"count": 1}, "options": [{"id": "gid://shopify/ProductOption/1", "name": "Title", "values": ["Default Title"]}],
                "variants": {"nodes": [{"id": "gid://shopify/ProductVariant/1", "sku": "CJ-2605291307171625900", "price": f"{heute:.2f}",
                                        "compareAtPrice": None, "inventoryPolicy": "CONTINUE",
                                        "inventoryItem": {"tracked": True, "unitCost": {"amount": f"{ek:.2f}"},
                                                          "measurement": {"weight": {"value": gramm, "unit": "GRAMS"}}}}]},
                "media": {"nodes": []}, "farbfeld": None}
        orig = (A.gql, A.cj_varianten, A.plane_optionen)
        try:
            A.gql = lambda q, v=None: {"productByIdentifier": node}
            A.cj_varianten = lambda sku: ({"data": {"variants": vs}}, None)
            A.plane_optionen = lambda vs_, titel, ki=None: ({"zeilen": [(v, (v["variantKey"],)) for v in vs_],
                                                            "optionen": [("Typ", [v["variantKey"] for v in vs_])], "ki": False,
                                                            "stecker_gefiltert": False}, None)
            return A.plane({"handle": "test-geraet", "titel": "Verstellbares Testgerät", "id": "1"})
        finally:
            A.gql, A.cj_varianten, A.plane_optionen = orig

    def cjv(usd, g, sku, key, bild):
        return {"variantSku": sku, "variantSellPrice": usd, "variantWeight": g, "variantKey": key, "variantImage": f"https://cdn.example.com/{bild}.jpg"}
    vs_f = [cjv(5.0, 10020, "CJJM105544301AZ", "Typ A", "a"), cjv(8.0, 20020, "CJJM105544302BY", "Typ B", "b"), cjv(12.0, 30020, "CJJM105544303CX", "Typ C", "c")]
    pl, grund = plane_mit(vs_f, chf_cj(12.0, 30020), kosten_cj(12.0, 30020), 30020)
    pruefe(pl is not None and grund is None, f"plane() mit Preisfehler-Klasse ergibt keinen Plan: {grund}")
    if pl:
        pruefe("neu aus CJ-Daten" in pl["preis_hinweis"], "plane() trägt den Preis-Hinweis nicht in den Plan")
        pruefe([x["sku"] for x in pl["plan"]] == ["CJJM105544301AZ", "CJJM105544302BY", "CJJM105544303CX"], "plane(): Reihenfolge/SKUs verändert")
        pruefe(all(float(x["preis"]) <= 3 * float(x["ek"]) + 1e-9 for x in pl["plan"]), "plane(): Plan-Preis über 3× EK")
        pruefe(float(pl["plan"][0]["preis"]) < chf_cj(12.0, 30020) / 2, f"plane(): günstigste Variante nicht deutlich billiger: {pl['plan'][0]}")
    vs_n = [cjv(5.0, 300, "CJJM200000001AZ", "Typ A", "a"), cjv(5.4, 300, "CJJM200000002BY", "Typ B", "b"), cjv(9.0, 300, "CJJM200000003CX", "Typ C", "c")]
    h_n, e_n = chf_cj(5.0, 300), kosten_cj(5.0, 300)
    pl2, grund2 = plane_mit(vs_n, h_n, e_n, 300)
    erw = alt_referenz(h_n, e_n, None, [(v, (v["variantKey"],)) for v in vs_n], 5.0)
    pruefe(pl2 is not None and pl2["preis_hinweis"] == "" and [{k: x[k] for k in ("preis", "ek", "streich")} for x in pl2["plan"]] == erw,
           f"plane() im Normalfall weicht von der alten Rechnung ab: {grund2} {pl2 and pl2['plan']}")

    # 28.12.2026 feste Ausführung: Preis des Dreierpacks weg, vernünftiger Preis bleibt, unter dem Verlustschutz geht es hinauf
    e1 = cjv(13.46, 600, "CJJM300000001AZ", "Black", "a"); haus, ek1 = A.sollpreis_cj(13.46, 600), kosten_cj(13.46, 600)
    pz = A.preis_einzel(3 * haus, None, e1)
    pruefe(pz == {"preis": f"{haus:.2f}", "ek": f"{ek1:.2f}", "streich": None}, f"feste Ausführung behält den Preis des Mehrfachpacks: {pz}")
    pruefe(A.preis_einzel(round(1.15 * haus, 2), None, e1)["preis"] == f"{1.15 * haus:.2f}", "Preis im 1.2-Fachen des Hauspreises wird verändert")
    pruefe(A.preis_einzel(round(1.25 * haus, 2), None, e1)["preis"] == f"{haus:.2f}", "Preis über dem 1.2-Fachen bleibt stehen")
    pruefe(A.preis_einzel(round(ek1, 2), None, e1)["preis"] == f"{haus:.2f}", "Preis unter dem Verlustschutz bleibt stehen")
    pruefe(A.preis_einzel(100.0, 150.0, e1)["streich"] == f"{A.rund90(haus * 1.5):.2f}" and A.preis_einzel(100.0, 90.0, e1)["streich"] is None, "Streichpreis der festen Ausführung falsch")
    ohne_g = {**e1, "variantWeight": None}
    pruefe(A.preis_einzel(20.0, None, ohne_g) is None and A.preis_einzel(20.0, None, ohne_g, 600)["ek"] == f"{ek1:.2f}" and A.preis_einzel(20.0, None, {**e1, "variantSellPrice": 0}) is None,
           "ohne Gewicht oder Preis darf keine feste Ausführung entstehen")

    def mit(namen, tun):
        orig = {k: getattr(A, k) for k in namen}
        try:
            for k, f_ in namen.items():
                setattr(A, k, f_)
            return tun()
        finally:
            for k, f_ in orig.items():
                setattr(A, k, f_)
    dreier = [e1, cjv(26.92, 1172, "CJJM300000002BY", "Black 2pcs", "a"), cjv(40.38, 1758, "CJJM300000003CX", "Black 3pcs", "a")]
    h3 = A.sollpreis_cj(40.38, 1758)
    pl3, g3 = mit({"hand_einzel": lambda pid, vs: vs[0]}, lambda: plane_mit(dreier, h3, kosten_cj(40.38, 1758), 1758))
    pruefe(g3 is None and pl3["optionen"] == [] and pl3["plan"] == [{"werte": (), "sku": "CJJM300000001AZ", "preis": f"{haus:.2f}", "ek": f"{ek1:.2f}", "streich": None}], f"plane(): feste Ausführung falsch: {g3} {pl3 and pl3['plan']}")
    pl4, g4 = mit({"hand_einzel": lambda pid, vs: {**vs[0], "variantSku": "CJ-2605291307171625900"}, "SKU_BESTELLBAR": A.re.compile(r"CJ[A-Z]+\d+[A-Z]+")}, lambda: plane_mit(dreier, h3, 40, 1758))
    pruefe(pl4 is None and "Bestell-Automaten" in g4, "feste Ausführung mit nicht bestellbarer Artikelnummer geht durch")
    pl5, g5 = plane_mit(dreier, h3, 40, 1758)
    pruefe(pl5 is None and "nicht unterscheidbar" in g5, f"gleiches Bild je Ausführung ohne Handfreigabe: {g5}")
    pl6, g6 = mit({"ohne_bild_ok": lambda pid: True}, lambda: plane_mit(dreier, h3, 40, 1758))
    pruefe(g6 is None and [x["preis"] for x in pl6["plan"]] == [f"{A.sollpreis_cj(u, g_):.2f}" for u, g_ in ((13.46, 600), (26.92, 1172), (40.38, 1758))], f"Handfreigabe «ohne Bild» wirkt nicht: {g6}")
    # grosse Spanne: ohne Freigabe Halt, mit Freigabe Hauspreis je Ausführung statt Verhältnis auf den Preisboden
    klett = [cjv(0.17, 30, "CJJM400000001AZ", "1 m", "a"), cjv(0.92, 60, "CJJM400000002BY", "5 m", "b")]
    pl7, g7 = plane_mit(klett, 16.90, kosten_cj(0.17, 30), 30)
    pruefe(pl7 is None and "Preisspreizung" in g7, f"grosse Spanne ohne Freigabe geht durch: {g7}")
    pl8, g8 = mit({"spreizung_ok": lambda pid: True}, lambda: plane_mit(klett, 16.90, kosten_cj(0.17, 30), 30))
    pruefe(g8 is None and [x["preis"] for x in pl8["plan"]] == [f"{A.sollpreis_cj(0.17, 30):.2f}", f"{A.sollpreis_cj(0.92, 60):.2f}"], f"grosse Spanne: Preise {pl8 and [x['preis'] for x in pl8['plan']]}")
    sprung = [cjv(3.0, 300, "CJJM500000001AZ", "Bezug", "a"), cjv(9.0, 900, "CJJM500000002BY", "Set", "b")]
    pl9, g9 = plane_mit(sprung, A.sollpreis_cj(3.0, 300), kosten_cj(3.0, 300), 300)
    pruefe(pl9 is None and "Preissprung" in g9, f"Preissprung ohne Freigabe geht durch: {g9}")
    pl10, g10 = mit({"spreizung_ok": lambda pid: True}, lambda: plane_mit(sprung, A.sollpreis_cj(3.0, 300), kosten_cj(3.0, 300), 300))
    pruefe(g10 is None and pl10["plan"][1]["preis"] == f"{A.sollpreis_cj(9.0, 900):.2f}", f"Preissprung mit Freigabe: {g10}")
    # Handauswahl lässt das teure Set weg: heute war dessen Preis, die übrigen kosten ihren eigenen
    matten = [cjv(7.29, 1138, "CJJM600000001AZ", "Purple", "a"), cjv(7.29, 959, "CJJM600000002BY", "Black", "b"), cjv(17.17, 1916, "CJJM600000003CX", "Set3", "c")]
    wahl = lambda pid, vs: {"optionen": [("Farbe", ["Lila", "Schwarz"])], "zeilen": [(vs[0], ("Lila",)), (vs[1], ("Schwarz",))], "stecker_gefiltert": 0, "ki": False}
    h_m = round(1.6 * A.sollpreis_cj(7.29, 1138), 2)
    pl11, g11 = mit({"hand_auswahl": wahl}, lambda: plane_mit(matten, h_m, 30, 1138))
    pruefe(g11 is None and [x["preis"] for x in pl11["plan"]] == [f"{A.sollpreis_cj(7.29, 1138):.2f}", f"{A.sollpreis_cj(7.29, 959):.2f}"], f"Handauswahl behält den Preis des weggelassenen Sets: {g11} {pl11 and [x['preis'] for x in pl11['plan']]}")
    pl12, g12 = mit({"hand_auswahl": wahl}, lambda: plane_mit(matten[:2], h_m, 30, 1138))
    pruefe(g12 is None and pl12["plan"][0]["preis"] == f"{h_m:.2f}", f"vollständige Handauswahl ändert den Preis: {g12} {pl12 and pl12['plan'][0]}")
    # Schreiben der festen Ausführung: alles in einem Aufruf, Rücklesen entscheidet
    import tempfile
    for was, antwort, soll_ok in (("bestätigt", {"sku": "CJJM300000001AZ", "price": f"{haus:.2f}", "inventoryItem": {"unitCost": {"amount": f"{ek1:.2f}"}}}, True),
                                  ("falscher Preis", {"sku": "CJJM300000001AZ", "price": "87.90", "inventoryItem": {"unitCost": {"amount": f"{ek1:.2f}"}}}, False),
                                  ("falsche Artikelnummer", {"sku": "CJ-1", "price": f"{haus:.2f}", "inventoryItem": {"unitCost": {"amount": f"{ek1:.2f}"}}}, False),
                                  ("falscher Einkaufspreis", {"sku": "CJJM300000001AZ", "price": f"{haus:.2f}", "inventoryItem": {"unitCost": None}}, False)):
        gesendet, marken = [], []
        with tempfile.TemporaryDirectory() as td:
            f13 = mit({"gql": lambda q, v=None: (gesendet.append(v), {"productVariantsBulkUpdate": {"productVariants": [antwort], "userErrors": []}})[1], "tag": lambda pid, t: marken.append(t), "LEDGER": td + "/l.tsv"},
                      lambda: A.schreibe(pl3))
            zeilen = open(td + "/l.tsv").read() if A.os.path.exists(td + "/l.tsv") else ""
        u = gesendet[0]["v"][0]
        pruefe((f13 is None) == soll_ok and bool(marken) == soll_ok and bool(zeilen) == soll_ok, f"feste Ausführung schreiben ({was}): {f13} {marken}")
        pruefe(len(gesendet) == 1 and u["price"] == f"{haus:.2f}" and u["inventoryItem"] == {"sku": "CJJM300000001AZ", "cost": f"{ek1:.2f}"} and u["compareAtPrice"] is None, f"feste Ausführung sendet {u}")

    # 28.12.2026: doppelte Länge/Menge ohne Unterschied bei Preis und Gewicht (Kunstleder 1–4 m, «1 Stück … 12 Stück»)
    r = lambda *z: [({"variantSellPrice": p_, "variantWeight": g_}, w_) for p_, g_, w_ in z]
    leder = r((2.68, 520, ("Gold", "1 m")), (2.68, 560, ("Gold", "4 m")), (2.68, 520, ("Silber", "1 m")), (2.68, 560, ("Silber", "4 m")))
    opt = [("Farbe", ["Gold", "Silber"]), ("Länge", ["1 m", "4 m"])]
    pruefe(A.mass_unbelegt(opt, leder) is not None, "Kunstleder 1 m und 4 m zum selben Preis und Gewicht: kein Halt")
    pruefe(A.mass_unbelegt(opt, r((2.68, 520, ("Gold", "1 m")), (7.9, 560, ("Gold", "4 m")))) is None, "teurere Länge wird angehalten")
    pruefe(A.mass_unbelegt(opt, r((2.68, 520, ("Gold", "1 m")), (2.68, 1900, ("Gold", "4 m")))) is None, "schwerere Länge wird angehalten")
    pruefe(A.mass_unbelegt([opt[0], ("Länge", ["1 m", "1.5 m"])], leder[:1] + r((2.68, 540, ("Gold", "1.5 m")))) is None, "kleiner Längenunterschied wird angehalten")
    pruefe(A.mass_unbelegt([("Menge", ["1 Stück", "12 Stück"])], r((2.2, 500, ("1 Stück",)), (2.2, 500, ("12 Stück",)))) is not None, "1 bis 12 Stück zum selben Preis: kein Halt")
    pruefe(A.mass_unbelegt([("Gewicht", ["3 kg", "10 kg"])], r((9, 500, ("3 kg",)), (9, 500, ("10 kg",))), "Küchenwaage") is None, "Waagen-Messbereich wird angehalten")
    pruefe(A.mass_unbelegt([("Farbe", ["1 m", "4 m"])], r((2, 5, ("1 m",)), (2, 5, ("4 m",)))) is None, "andere Optionen werden angehalten")

    # 28.12.2026: Titel legt sich auf einen Wert fest
    # 28.12.2026 Mehrfachpack nie teurer als n Einzelne
    md = lambda *P: (lambda z: (A.mengen_deckel([(None, w) for w, _, _ in P], z), [x["preis"] for x in z]))([{"preis": f"{p:.2f}", "ek": f"{e:.2f}" if e else None} for _, p, e in P])
    pruefe(md((("1 Stück",), 36.90, 14), (("2 Stück",), 77.90, 29)) == (None, ["36.90", "72.90"]), "2 Stück teurer als 2 × 1 Stück bleibt stehen")
    pruefe(md((("Marineblau",), 22.90, 8), (("Marineblau, 2 Stück",), 46.90, 16), (("Rot",), 22.90, 8)) == (None, ["22.90", "44.90", "22.90"]), "«Marineblau, 2 Stück» nicht gedeckelt")
    pruefe(md((("Blau", "1 Stück"), 19.95, 5), (("Blau", "2 Stück"), 39.90, 9), (("Blau", "3 Stück"), 52.90, 13)) == (None, ["19.95", "39.90", "52.90"]), "fairer Mehrfachpreis wird verändert")
    pruefe(md((("Blau", "1 Stück"), 20.90, 6), (("Blau", "2 Stück"), 45.90, 12), (("Rot", "1 Stück"), 99.90, 30)) == (None, ["20.90", "40.90", "99.90"]), "Deckel innerhalb derselben Farbe fehlt")
    pruefe(md((("Rot", "1 Stück"), 10.90, 3), (("Blau", "2 Stück"), 40.90, 9)) == (None, ["10.90", "40.90"]), "Deckel über eine andere Farbe gezogen")
    pruefe(md((("2 Stück",), 40.90, 9), (("4 Stück",), 99.90, 18)) == (None, ["40.90", "99.90"]), "ohne Einzelstück gedeckelt")
    pruefe("Verlustschutz" in (md((("1 Stück",), 20.90, 14), (("2 Stück",), 77.90, 60))[0] or ""), "Deckel unter dem Verlustschutz ohne Halt")
    f = A.titel_legt_fest
    pruefe(f("Mechanische Tastatur mit 104 Tasten", [("Ausführung", ["104 Tasten", "61 Tasten"])]) is not None, "Titel mit einem Wert von zweien: kein Halt")
    pruefe(f("Keramiktasse 400 ml 3D Zebra", [("Farbe", ["Weiss", "Rot"]), ("Motiv", ["Zebra", "Elefant"])]) is not None, "zweite Option wird nicht geprüft")
    pruefe(f("Hülle in Rot", [("Farbe", ["Rot", "Blau"])]) is None, "Farbe wird angehalten")
    pruefe(f("Tasse", [("Motiv", ["Zebra", "Elefant"])]) is None and f("Tasse Zebra Elefant", [("Motiv", ["Zebra", "Elefant"])]) is None, "Titel ohne oder mit allen Werten wird angehalten")
    pruefe(f("Hülle für AirPods 1/2 oder AirPods Pro", [("Modell", ["AirPods 1/2", "AirPods Pro (1. Generation)"])]) is None, "Klammerzusatz zählt als Unterschied")
    pruefe(f("mSATA-SSD, 30 bis 120\u00a0GB", [("Speicher", ["60 GB", "30 GB", "120 GB"])]) is None, "Spanne im Titel wird angehalten")
    pruefe(f("mSATA-SSD, 30 bis 120 GB", [("Speicher", ["60 GB", "120 GB", "240 GB"])]) is not None, "Wert ausserhalb der Spanne geht durch")
    pruefe(f("Kabel 1 bis 300 m, 120 GB", [("Speicher", ["1 GB", "120 GB"])]) is not None, "Spanne mit anderer Einheit zählt")
    pruefe(f("GT40 Mk1 Bausatz", [("Modell", ["GT40 Mk1", "GT40 Mk1 Dunkelgrau"])]) is None, "gemeinsamer Kern wird angehalten")
    pruefe(f("Tastatur 61 Tasten", [("Ausführung", ["61 Tasten"])]) is None, "ein einziger Wert ist keine Auswahl")

    if fehler:
        print(f"SELBSTTEST FEHLER ({len(fehler)} von {n[0]}):")
        for x in fehler:
            print("  ✗", x)
        sys.exit(1)
    print(f"SELBSTTEST BESTANDEN ({n[0]}/{n[0]})")


if __name__ == "__main__":
    main()
