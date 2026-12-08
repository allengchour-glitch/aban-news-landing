#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""c_rechnen.py — Auftrag C «PLAN» (08.12.2026): rechnet alle Optionen, den Hub «Elektronik & Technik» unter die 5000er-Filtergrenze zu bringen. NUR LESEN, kein Netz.
Eingang: Scratchpad c0812/katalog.json (frischer Voll-Export), unterbaum_frisch.json (Regeln der 94 Kollektionen), sf_hub_c.json (Storefront-Menge), A-Datei a_hauptmenue.json (Regeln aller Hauptmenü-Kollektionen).
Ausgang: dropship/elektronik-hub-0812/c_rechnung.json (alle Zahlen als Daten; c_plan.py baut daraus c_plan.json/.md).
Aufruf: python3 c_rechnen.py"""
import collections, datetime as dt, itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_kern as K

W = K.Welt()
HUB = K.HUB
kmap = {k["handle"]: k for k in W.kinder}
SORT = [t for t in W.hub_tags if t.startswith("sort-")]
sortmem = {t: {p["id"] for p in W.hub if t in p["_t"]} for t in SORT}
hub_ids = {p["id"] for p in W.hub}

# ── Hauptmenü-Zugehörigkeit (nur Hinweis: «erreichbar irgendwo im Hauptmenü»), A-Datei a_hauptmenue.json ──
menue = K.lade(os.path.join(K.HIER, "a_hauptmenue.json"))["kollektionen"]
hk = []
for h, k in menue.items():
    if h == HUB or k.get("fehler"):
        continue
    kk = {"handle": h, "regeln": k.get("regeln"), "angewandt_oder": k.get("angewandt_oder"), "smart": k.get("smart")}
    if K.berechenbar(kk):
        hk.append(kk)
for p in W.hub:
    p["_menu"] = {k["handle"] for k in hk if K.kind_mitglied(p, k)}

# ── Familien (Menüpunkt zweiter Ebene unter «Elektronik») ──
fam = collections.OrderedDict()
for k in W.kinder:
    for pfad in k["pfade"]:
        teile = [t.strip() for t in pfad.split("›")]
        if len(teile) >= 2 and teile[0] == "Elektronik":
            fam.setdefault(teile[1], []).append(k["handle"])
            break


def nots_fuer(handles, ohne=()):
    out = []
    for h in handles:
        k = kmap[h]
        if not K.ausdrueckbar(k) or h in ohne:
            continue
        for r in k["regeln"]:
            n = K.nicht_von(r)
            if n not in out:
                out.append(n)
    return out


T_ALT = W.tempo(W.hub)
STUNDEN = max((W.jetzt - W.jetzt.replace(hour=0, minute=0, second=0, microsecond=0)).total_seconds() / 3600.0, 0.01)
SCHNITT_STOSS = T_ALT["heute"] / STUNDEN            # gemessen: neue Hub-Produkte je Stunde seit 00:00 UTC
TEMPI = {"stoss_gemessen_11_je_h": 11 * 24.0, "stoss_heute_seit_00_utc": SCHNITT_STOSS * 24, "spitze_15_je_h": 15 * 24.0}


def bewerte(name, nots, beschreibung="", basis=("TAG", "EQUALS", "elektronik"), ausnahmen_tag=()):
    """Eine Option: Hub-Regel = UND[basis] + nots. ausnahmen_tag: Produkt-IDs, die per Einzel-Tag `elektronik` im Hub bleiben (Vorarbeit)."""
    b, f, bed = W.schnitt(nots, basis)
    bid = {p["id"] for p in b}
    fall = [p for p in f if p["id"] not in ausnahmen_tag]
    b2 = b + [p for p in f if p["id"] in ausnahmen_tag]
    waisen_t = [p for p in fall if not p["_in"]]
    waisen_h = [p for p in fall if not p["_menu"]]
    bleibt_ids = {p["id"] for p in b2}
    t_b = W.tempo(b2)
    luft = K.GRENZE - len(b2)
    tage = {}
    for nm, tag_rate in TEMPI.items():       # konservativ: ALLE Neuzugänge bleiben im Hub
        tage[nm + "_alle_bleiben"] = round(luft / tag_rate, 1)
    anteil = (t_b["n7"] / T_ALT["n7"]) if T_ALT["n7"] else 1.0
    for nm, tag_rate in TEMPI.items():       # realistisch: nur der Anteil der Neuzugänge, der nach den NICHT-Bedingungen im Hub bleibt (Zusammensetzung der letzten 7 Tage)
        tage[nm + "_realistisch"] = round(luft / (tag_rate * anteil), 1) if anteil > 0 else None
    tage["rate_24h"] = round(luft / t_b["n24"], 1) if t_b["n24"] else None
    tage["rate_7d_schnitt"] = round(luft / (t_b["n7"] / 7.0), 1) if t_b["n7"] else None
    kern = {t.replace("sort-", ""): [len(sortmem[t]), len(sortmem[t] & bleibt_ids)] for t in SORT}
    kern_summe = [sum(v[0] for v in kern.values()), sum(v[1] for v in kern.values())]
    typ_neu = collections.Counter(p["productType"] or "(leer)" for p in b2).most_common(8)
    # Rest ohne Kind
    ohne_kind = sum(1 for p in b2 if not p["_in"])
    # Kinder: wie viele ihrer Hub-Mitglieder bleiben
    kinder_ret = {}
    for k in W.kinder:
        mem = [p for p in W.hub if k["handle"] in p["_in"]]
        if mem:
            kinder_ret[k["handle"]] = [len(mem), sum(1 for p in mem if p["id"] in bleibt_ids)]
    return {"name": name, "beschreibung": beschreibung, "regeln": [list(x) for x in bed], "anzahl_regeln": len(bed),
            "bleibt": len(b2), "faellt_raus": len(fall), "waisen_teilbaum": len(waisen_t), "waisen_hauptmenue": len(waisen_h),
            "waisen_beispiele": [{"id": p["id"], "handle": p["handle"], "titel": p["title"], "typ": p["productType"], "tags_auszug": sorted(p["tags"])[:12]} for p in waisen_t[:5]],
            "luft_bis_5000": luft, "reserve_unter_5000_ok": len(b2) <= K.GRENZE - K.RESERVE, "tage_bis_5000": tage, "anteil_neuzugaenge_die_bleiben": round(anteil, 3),
            "neu_in_rest": t_b, "kern_sort_kategorien": kern, "kern_summe_alt_neu": kern_summe, "typ_rest": typ_neu, "rest_ohne_kind": ohne_kind,
            "kinder_retention": kinder_ret}


# Die EINE Waise der UND-Nebenwirkung (Hub-Mitglied nur über sort-smart-home-geraete, in keinem Kind): Vorarbeit = Einzel-Tag `elektronik` an diesem Produkt.
_B0, _F0, _ = W.schnitt([])
BASIS_WAISEN = [p for p in _F0 if not p["_in"]]


def bewerte_mit_waisen_fix(name, nots, beschreibung=""):
    """Wie bewerte(), aber NUR die Waise(n) der UND-Basis (Tag elektronik allein) werden durch ein Einzel-Tag `elektronik` abgefangen; alle weiteren Waisen bleiben Waisen und zählen."""
    ids = {p["id"] for p in BASIS_WAISEN}
    r = bewerte(name, nots, beschreibung, ausnahmen_tag=ids)
    r["waisen_vorarbeit_einzel_tag"] = [{"id": p["id"], "handle": p["handle"], "titel": p["title"], "typ": p["productType"], "tags": sorted(p["tags"])} for p in BASIS_WAISEN]
    return r


if __name__ == "__main__":
    out = {"stand_export": W.kat_stand, "stand_unterbaum": W.unter["stand"], "stand_storefront": W.sf["stand"],
           "kalibrierung": {"produkte_export": len(W.alle), "status": dict(W.status), "sichtbar": len(W.sicht), "hub_berechnet": len(W.hub), "hub_storefront": len(W.sf_ids),
                            "nur_export": len(hub_ids - W.sf_ids), "nur_storefront": len(W.sf_ids - hub_ids), "hub_ohne_kind": sum(1 for p in W.hub if not p["_in"]),
                            "kinder": len(W.kinder), "kinder_berechenbar": sum(1 for k in W.kinder if K.berechenbar(k)), "hauptmenue_berechenbar": len(hk)},
           "tempo_hub_alt": T_ALT, "tempo_stunden_seit_00_utc": round(STUNDEN, 2), "tempo_stoss_je_stunde": round(SCHNITT_STOSS, 1), "tempi_tag": TEMPI}
    smart = fam["Smartwatches & Wearables"]
    opt = {}
    opt["A_smartwatch_familie"] = bewerte_mit_waisen_fix("A Smartwatch-Familie ausklammern", nots_fuer(smart), "Hub = Tag elektronik UND NICHT (6 Kollektionen der Familie «Smartwatches & Wearables»)")
    opt["A2_ohne_smarte_brillen"] = bewerte_mit_waisen_fix("A2 wie A, aber smarte Brillen bleiben", nots_fuer(smart, ohne=("smarte-brillen-ki",)), "wie A ohne die Bedingung sort-smartebrillen")
    opt["B_smartwatch_plus_sicherheit"] = bewerte_mit_waisen_fix("B Smartwatch-Familie + Sicherheit & Überwachung", nots_fuer(smart + fam["Sicherheit & Überwachung"]), "A plus 6 Kollektionen Sicherheit")
    opt["B2_smartwatch_plus_smarthome"] = bewerte_mit_waisen_fix("B2 Smartwatch-Familie + Smart Home & smarte Gadgets", nots_fuer(smart + fam["Smart Home & smarte Gadgets"]), "A plus 10 Kollektionen Smart Home")
    opt["C_nach_anschluss"] = bewerte_mit_waisen_fix("C Nach Anschluss ausklammern", nots_fuer(fam["Nach Anschluss"]), "6 NICHT-Tags anschluss-*")
    opt["C2_handy_laden"] = bewerte_mit_waisen_fix("C2 Handy & Laden ausklammern", nots_fuer(fam["Handy & Laden"]), "9 NICHT-Bedingungen")
    opt["C3_kleinteile"] = bewerte_mit_waisen_fix("C3 Elektronik-Kleinteile ausklammern", nots_fuer(fam["Elektronik-Kleinteile"]), "Tag sort-elektronik-kleinteile")
    opt["D_typ_uhren"] = bewerte_mit_waisen_fix("D Typ Uhren ausklammern (Entscheid 22.10.: klassische Uhren raus, aber der Typ trennt nicht von Smartwatches)", [("TYPE", "NOT_EQUALS", "Uhren")], "Typ ≠ Uhren")
    opt["D2_smart_plus_typ_uhren"] = bewerte_mit_waisen_fix("D2 Smartwatch-Familie + Typ Uhren", nots_fuer(smart) + [("TYPE", "NOT_EQUALS", "Uhren")], "A plus Typ ≠ Uhren (klassische Uhren raus)")
    opt["E_typ_gadget"] = bewerte_mit_waisen_fix("E Typ Gadget ausklammern", [("TYPE", "NOT_EQUALS", "Gadget")], "Typ ≠ Gadget")
    opt["F_typ_elektronik_nur"] = bewerte_mit_waisen_fix("F Hub auf Typ Elektronik einengen", [("TYPE", "EQUALS", "Elektronik")], "Tag elektronik UND Typ = Elektronik")
    out["optionen"] = opt
    # ODER-Satz-Varianten: Regel «elektronik» entfernen/einengen
    ids_ohne_el = {p["id"] for p in W.hub if any(t in p["_t"] for t in W.hub_tags if t != "elektronik")}
    fall_el = [p for p in W.hub if p["id"] not in ids_ohne_el]
    out["optionen"]["G_regel_elektronik_entfernen"] = {"name": "G Regel «elektronik» entfernen (Hub = nur die 12 sort-Regeln, ODER)", "bleibt": len(ids_ohne_el), "faellt_raus": len(fall_el),
                                                       "waisen_teilbaum": sum(1 for p in fall_el if not p["_in"]), "waisen_hauptmenue": sum(1 for p in fall_el if not p["_menu"]),
                                                       "neuzugaenge_7_tage_im_rest": 0, "hinweis": "neue Importe tragen nur `elektronik` → kein Neuzugang mehr im Hub, aber auch in keinem Kind (55 von 94 Neuen ohne Kind)"}
    ids_nur_sort = {p["id"] for p in W.hub if any(t in p["_t"] for t in W.hub_tags if t != "elektronik")}
    # H: alle 12 sort-Regeln entfernen
    b_h = [p for p in W.hub if "elektronik" in p["_t"]]
    f_h = [p for p in W.hub if "elektronik" not in p["_t"]]
    out["optionen"]["H_nur_sort_regeln_entfernen"] = {"name": "H alle 12 sort-Regeln entfernen (Hub = nur Tag elektronik)", "bleibt": len(b_h), "faellt_raus": len(f_h), "waisen_teilbaum": sum(1 for p in f_h if not p["_in"]), "waisen_hauptmenue": sum(1 for p in f_h if not p["_menu"])}
    json.dump(out, open(os.path.join(K.HIER, "c_rechnung.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in opt.items():
        if "anzahl_regeln" not in v:
            continue
        print(k, "→ bleibt", v["bleibt"], "raus", v["faellt_raus"], "Waisen T/H", v["waisen_teilbaum"], v["waisen_hauptmenue"], "Regeln", v["anzahl_regeln"], "Kern", v["kern_summe_alt_neu"],
              "Tage(11/h alle)", v["tage_bis_5000"]["stoss_gemessen_11_je_h_alle_bleiben"], "Tage(24h)", v["tage_bis_5000"]["rate_24h"], "Anteil", v["anteil_neuzugaenge_die_bleiben"])
    print("G", out["optionen"]["G_regel_elektronik_entfernen"]["bleibt"], out["optionen"]["G_regel_elektronik_entfernen"]["waisen_teilbaum"], out["optionen"]["G_regel_elektronik_entfernen"]["waisen_hauptmenue"])
    print("H", out["optionen"]["H_nur_sort_regeln_entfernen"])
