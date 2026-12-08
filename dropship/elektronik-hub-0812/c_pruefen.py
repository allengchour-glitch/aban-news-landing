#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""c_pruefen.py — Vorher-/Nachher-Prüfer für den Hub-Schnitt «Elektronik & Technik» (Plan C, 08.12.2026). NUR LESEN (Admin-/Storefront-Lesezugriffe, eine Bulk-LESE-Abfrage).

  python3 c_pruefen.py --vorher [--neu] [--simuliere-vorarbeit]   GO / NO-GO vor dem Schreiben
  python3 c_pruefen.py --nachher                                  OK / ROLLBACK nach dem Schreiben (immer frischer Export)
  python3 c_pruefen.py --rueckweg                                 nach dem Rückweg: Hub wieder die 13 ODER-Regeln, Zähler wie vorher
  python3 c_pruefen.py --selbsttest                               hermetisch (kein Netz)

Eingang: c_plan.json «ausfuehrung» (alt_regel, ziel_regel, vorarbeit_tags, grenzen). Der Export (a_export.py, ~2–3 Minuten, neustartfest) und die Regeln der 94 Kollektionen
(c_lesen.py) liegen im Scratchpad (nie im Repo). Ergebnisse: <Scratchpad>/c0812/c_pruefen_<modus>.json. Exit 0 = GO/OK, 1 = NO-GO/ROLLBACK, 2 = nicht prüfbar.
--vorher ohne --simuliere-vorarbeit meldet das Produkt ohne Vorarbeit-Tag als Waise (das ist Absicht: Schritt 2 muss vor dem Schreiben gelaufen sein)."""
import collections, datetime as dt, json, os, subprocess, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(REPO, "automation"))
import c_kern as K

SCR = K.SCR
PLAN = os.path.join(HIER, "c_plan.json")


# ───────────── reine Funktionen (hermetisch getestet) ─────────────
def regel_trifft(p, satz):
    t = [K.trifft(p, r["column"], r["relation"], r["condition"]) for r in satz["rules"]]
    return any(t) if satz["appliedDisjunctively"] else all(t)


def gleich(a, b):
    f = lambda s: (bool(s["appliedDisjunctively"]), sorted((r["column"], r["relation"], r["condition"].lower()) for r in s["rules"]))
    return f(a) == f(b)


def entscheide(z, g, nachher):
    """z = Kennzahlen, g = grenzen aus c_plan.json → Liste der Gründe gegen GO/OK (leer = in Ordnung). Rein."""
    gr = []
    if z["kalibrierung_abweichung"] > g["kalibrierung_max_abweichung"]:
        gr.append(f"Kalibrierung: Export-Rechnung des alten Hubs weicht um {z['kalibrierung_abweichung']} von der Storefront ab (max. {g['kalibrierung_max_abweichung']})")
    if z["sichtbar_nachher"] > g["max_sichtbar_nachher"]:
        gr.append(f"sichtbar nachher {z['sichtbar_nachher']} > {g['max_sichtbar_nachher']}")
    if z["sichtbar_nachher"] < g["min_sichtbar_nachher"]:
        gr.append(f"sichtbar nachher {z['sichtbar_nachher']} < {g['min_sichtbar_nachher']} (Schnitt zu gross)")
    if z["waisen_teilbaum"] != 0:
        gr.append(f"{z['waisen_teilbaum']} Waisen im Teilbaum Elektronik (Beispiele: {'; '.join(z['waisen_beispiele'][:3])})")
    if z["kern_summe_prozent"] < g["kern_min_summe_prozent"]:
        gr.append(f"Kern-Kategorien nur {z['kern_summe_prozent']} % (min. {g['kern_min_summe_prozent']} %)")
    for n, pr in z["kern_beispiele_prozent"].items():
        if pr < g["kern_beispiele_min_prozent"]:
            gr.append(f"Kern-Beispiel {n} nur {pr} % (min. {g['kern_beispiele_min_prozent']} %)")
    if nachher:
        if not z["regel_live_gleich_ziel"]:
            gr.append("Live-Regel des Hubs entspricht nicht der ziel_regel")
        for name in ("admin_aktiv", "storefront"):
            if z.get(name) is None:
                gr.append(f"{name} nicht lesbar")
            elif abs(z[name] - z["sichtbar_nachher"]) > g["max_abweichung_export_live"]:
                gr.append(f"{name} {z[name]} weicht von der Export-Rechnung {z['sichtbar_nachher']} um mehr als {g['max_abweichung_export_live']} ab (Neuberechnung unfertig oder hängt)")
        if z.get("storefront") is not None and z["storefront"] > g["max_sichtbar_nachher"]:
            gr.append(f"Storefront zeigt {z['storefront']} > {g['max_sichtbar_nachher']}")
    else:
        if not z["regel_live_gleich_alt"]:
            gr.append("Live-Regel des Hubs ist NICHT mehr die gesicherte ODER-Regel mit 13 Tags — jemand hat sie geändert → neu planen")
        if z["hub_aktiv_vorher"] <= g["max_sichtbar_nachher"]:
            gr.append(f"Hub hat schon nur {z['hub_aktiv_vorher']} sichtbare Produkte (≤ {g['max_sichtbar_nachher']}) — nichts zu tun")
    return gr


# ───────────── Netz / Dateien ─────────────
def gql():
    from shop_gql import gql as g
    return g


def lese_hub(g, hub_handle):
    c = g('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id ruleSet{appliedDisjunctively rules{column relation condition}} updatedAt}}', {"h": hub_handle})["data"]["collectionByIdentifier"]
    n = g('query($q:String!){productsCount(query:$q,limit:null){count}}', {"q": "collection_id:%s status:active" % c["id"].split("/")[-1]})["data"]["productsCount"]["count"]
    return c, n


def export_frisch(neu):
    ziel = os.path.join(SCR, "katalog.json")
    if os.path.exists(ziel) and not neu and time.time() - os.path.getmtime(ziel) < 25 * 60:
        return ziel
    zustand = ziel + ".zustand.json"
    if os.path.exists(zustand):
        os.remove(zustand)          # sonst nimmt a_export.py die alte, fertige Operation wieder auf (veralteter Stand!)
    r = subprocess.run([sys.executable, os.path.join(HIER, "a_export.py"), ziel], capture_output=True, text=True, timeout=1500)
    if r.returncode != 0:
        raise SystemExit("Export fehlgeschlagen: " + (r.stdout + r.stderr)[-400:])
    return ziel


def lies_unterbaum():
    r = subprocess.run([sys.executable, os.path.join(HIER, "c_lesen.py")], capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise SystemExit("Regeln der Kollektionen nicht lesbar: " + (r.stdout + r.stderr)[-400:])


def storefront(hub_handle):
    ziel = os.path.join(SCR, "sf_hub_c.json")
    r = subprocess.run([sys.executable, os.path.join(HIER, "a_storefront.py"), hub_handle, ziel], capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        return None, None
    d = K.lade(ziel)
    return d["eindeutig"], {n["id"] for n in d["produkte"]}


def rechne(plan, neu_export, nachher, simuliere_vorarbeit=False):
    ex, g = plan["ausfuehrung"], plan["ausfuehrung"]["grenzen"]
    hub_handle = ex["hub_handle"]
    G = gql()
    live, n_admin = lese_hub(G, hub_handle)
    k_alt = {"appliedDisjunctively": ex["alt_regel"]["appliedDisjunctively"], "rules": ex["alt_regel"]["rules"]}
    k_ziel = {"appliedDisjunctively": ex["ziel_regel"]["appliedDisjunctively"], "rules": ex["ziel_regel"]["rules"]}
    export_frisch(neu_export or nachher)
    lies_unterbaum()
    sf_n, sf_ids = storefront(hub_handle)
    kat = K.lade(os.path.join(SCR, "katalog.json"))
    unter = K.lade(os.path.join(SCR, "unterbaum_frisch.json"))
    alle = kat["produkte"]
    for p in alle:
        p["_t"] = {t.lower() for t in p["tags"]}
        p["_ti"] = p["title"].lower()
        p["_ty"] = (p["productType"] or "").lower()
    sicht = [p for p in alle if p["status"] == "ACTIVE" and p["os"]]
    hub_alt = [p for p in sicht if regel_trifft(p, k_alt)]
    vorarbeit = {v["produkt_id"] for v in ex["vorarbeit_tags"]}
    kinder = [k for k in unter["kollektionen"] if k["handle"] != hub_handle and K.berechenbar(k)]
    bleibt, fall = [], []
    for p in hub_alt:
        ok = regel_trifft(p, k_ziel) or (simuliere_vorarbeit and p["id"] in vorarbeit)
        (bleibt if ok else fall).append(p)
    waisen = [p for p in fall if not any(K.kind_mitglied(p, k) for k in kinder)]
    sortt = [r["condition"].lower() for r in ex["alt_regel"]["rules"] if r["condition"].lower().startswith("sort-")]
    bid = {p["id"] for p in bleibt}
    kern_a = {t: sum(1 for p in hub_alt if t in p["_t"]) for t in sortt}
    kern_n = {t: sum(1 for p in bleibt if t in p["_t"]) for t in sortt}
    kern_summe = round(100.0 * sum(kern_n.values()) / max(sum(kern_a.values()), 1))
    kern_bsp = {n: round(100.0 * kern_n["sort-" + n] / max(kern_a["sort-" + n], 1)) for n in g["kern_beispiele"]}
    z = {"stand_export": kat["stand"], "export_vollstaendig": kat["vollstaendig"], "hub_aktiv_vorher": len(hub_alt), "admin_aktiv": n_admin, "storefront": sf_n,
         "kalibrierung_abweichung": abs(len(hub_alt) - sf_n) if (sf_n is not None and not nachher) else (0 if nachher else 999),
         "kalibrierung_menge_diff": (len({p["id"] for p in hub_alt} ^ sf_ids) if (sf_ids is not None and not nachher) else None),
         "sichtbar_nachher": len(bleibt), "faellt_raus": len(fall), "waisen_teilbaum": len(waisen),
         "waisen_beispiele": [f"{p['title'][:60]} ({p['id'].split('/')[-1]})" for p in waisen[:5]],
         "kern_summe_prozent": kern_summe, "kern_beispiele_prozent": kern_bsp, "kern_je_kategorie": {t.replace("sort-", ""): [kern_a[t], kern_n[t]] for t in sortt},
         "regel_live_gleich_alt": gleich(live["ruleSet"], k_alt), "regel_live_gleich_ziel": gleich(live["ruleSet"], k_ziel), "hub_updatedAt": live["updatedAt"],
         "neue_7_tage_im_rest": sum(1 for p in bleibt if K.zeit(p["createdAt"]) >= K.zeit(kat["stand"]) - dt.timedelta(days=7))}
    if nachher:
        # nachher: der Hub ist schon neu — Admin-/Storefront-Zahl gegen die Export-Rechnung der ZIEL-Regel (nicht gegen den alten Hub)
        z["kalibrierung_abweichung"] = 0
    return z


def ausgabe(z, gruende, modus):
    print(f"=== c_pruefen --{modus}  (Export {z['stand_export']}) ===")
    print(f"alter Hub (13 ODER) berechnet {z['hub_aktiv_vorher']} · Admin aktiv {z['admin_aktiv']} · Storefront {z['storefront']} · Kalibrierung Abweichung {z['kalibrierung_abweichung']} (Mengendifferenz {z['kalibrierung_menge_diff']})")
    print(f"Regel live: = alt {z['regel_live_gleich_alt']} · = ziel {z['regel_live_gleich_ziel']} · updatedAt {z['hub_updatedAt']}")
    print(f"nach der ziel_regel: sichtbar {z['sichtbar_nachher']} (raus {z['faellt_raus']}) · Waisen Teilbaum {z['waisen_teilbaum']} · neu 7 T im Rest {z['neue_7_tage_im_rest']}")
    print(f"Kern 12 Kategorien {z['kern_summe_prozent']} % · Beispiele {z['kern_beispiele_prozent']}")
    if z["waisen_beispiele"]:
        print("Waisen:", "; ".join(z["waisen_beispiele"]))
    print(("OK" if modus == "nachher" else "GO") if not gruende else ("ROLLBACK" if modus == "nachher" else "NO-GO") + ": " + " | ".join(gruende))


def selbsttest():
    f = []
    base = {"kalibrierung_abweichung": 0, "sichtbar_nachher": 3425, "waisen_teilbaum": 0, "waisen_beispiele": [], "kern_summe_prozent": 81, "kern_beispiele_prozent": {"a": 52, "b": 99},
            "regel_live_gleich_ziel": True, "regel_live_gleich_alt": True, "admin_aktiv": 3426, "storefront": 3425, "hub_aktiv_vorher": 4644}
    g = {"kalibrierung_max_abweichung": 3, "max_sichtbar_nachher": 4000, "min_sichtbar_nachher": 3000, "kern_min_summe_prozent": 75, "kern_beispiele_min_prozent": 50, "max_abweichung_export_live": 5}
    if entscheide(base, g, False) or entscheide(base, g, True):
        f.append("ok-Fall muss ohne Grund durchgehen")
    for name, aend, nachher, stichwort in [("Waise", {"waisen_teilbaum": 1, "waisen_beispiele": ["x"]}, False, "Waisen"), ("zu gross", {"sichtbar_nachher": 4001}, False, "sichtbar nachher"),
                                           ("zu klein", {"sichtbar_nachher": 2999}, False, "zu gross"), ("Kern", {"kern_summe_prozent": 74}, False, "Kern"), ("Beispiel", {"kern_beispiele_prozent": {"a": 49}}, False, "Kern-Beispiel"),
                                           ("Eichung", {"kalibrierung_abweichung": 4}, False, "Kalibrierung"), ("Regel schon geändert", {"regel_live_gleich_alt": False}, False, "NICHT mehr"),
                                           ("Hub schon klein", {"hub_aktiv_vorher": 4000}, False, "nichts zu tun"), ("Regel nicht geschrieben", {"regel_live_gleich_ziel": False}, True, "ziel_regel"),
                                           ("Admin weicht ab", {"admin_aktiv": 3431}, True, "admin_aktiv"), ("Storefront weicht ab", {"storefront": 3419}, True, "storefront"),
                                           ("Storefront nicht lesbar", {"storefront": None}, True, "nicht lesbar"), ("Storefront zu gross", {"storefront": 4001, "sichtbar_nachher": 4001}, True, "Storefront zeigt")]:
        gr = entscheide(dict(base, **aend), g, nachher)
        if not any(stichwort in x for x in gr):
            f.append(f"{name}: erwarteter Grund «{stichwort}» fehlt ({gr})")
    # Regelauswertung
    p = {"_t": {"elektronik", "such-x"}, "_ti": "smartwatch pro", "_ty": "uhren"}
    ziel = {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": "elektronik"}, {"column": "TITLE", "relation": "NOT_CONTAINS", "condition": "Smartwatch"}]}
    if regel_trifft(p, ziel):
        f.append("UND-Satz: Titel «smartwatch pro» muss durch NOT_CONTAINS fallen")
    p2 = dict(p, _ti="powerbank 10000")
    if not regel_trifft(p2, ziel):
        f.append("UND-Satz: Powerbank muss bleiben")
    oder = {"appliedDisjunctively": True, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": "sort-y"}, {"column": "TAG", "relation": "EQUALS", "condition": "elektronik"}]}
    if not regel_trifft(p2, oder) or regel_trifft(dict(p2, _t=set()), oder):
        f.append("ODER-Satz falsch ausgewertet")
    a = {"appliedDisjunctively": True, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": "A"}]}
    if not gleich(a, {"appliedDisjunctively": True, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": "a"}]}) or gleich(a, dict(a, appliedDisjunctively=False)):
        f.append("gleich(): Gross/klein egal, ODER/UND verschieden")
    if f:
        print("SELBSTTEST FEHLGESCHLAGEN:\n  " + "\n  ".join(f))
        return 1
    print("SELBSTTEST OK: 13 Grenzfälle der Entscheidung + Regelauswertung + gleich()")
    return 0


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    plan = K.lade(PLAN)
    g = plan["ausfuehrung"]["grenzen"]
    if "--rueckweg" in a:
        G = gql()
        si = K.lade(os.path.join(HIER, "c_sicherung_hub_regel_vorher.json"))
        live, n = lese_hub(G, plan["ausfuehrung"]["hub_handle"])
        gr = []
        if not gleich(live["ruleSet"], si["regelsatz"]):
            gr.append("Live-Regel ist nicht die gesicherte ODER-Regel")
        if n < 0.97 * si["mitglieder_aktiv_admin"]:
            gr.append(f"Admin-Zähler {n} noch weit unter dem alten Stand {si['mitglieder_aktiv_admin']} (Neuberechnung läuft noch?)")
        print(("RÜCKWEG OK" if not gr else "RÜCKWEG UNFERTIG: " + " | ".join(gr)) + f" — Regeln {len(live['ruleSet']['rules'])} {'ODER' if live['ruleSet']['appliedDisjunctively'] else 'UND'}, Admin aktiv {n}")
        return 1 if gr else 0
    nachher = "--nachher" in a
    if not nachher and "--vorher" not in a:
        print(__doc__)
        return 2
    z = rechne(plan, "--neu" in a, nachher, "--simuliere-vorarbeit" in a)
    gruende = entscheide(z, g, nachher)
    ausgabe(z, gruende, "nachher" if nachher else "vorher")
    json.dump({"modus": "nachher" if nachher else "vorher", "gruende": gruende, "kennzahlen": z, "zeit": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ")},
              open(os.path.join(SCR, "c_pruefen_%s.json" % ("nachher" if nachher else "vorher")), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 1 if gruende else 0


if __name__ == "__main__":
    sys.exit(main())
