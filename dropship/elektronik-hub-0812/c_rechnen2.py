#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""c_rechnen2.py — Auftrag C (08.12.2026), NUR LESEN, kein Netz: Ergänzungen zu c_rechnen.py für den empfohlenen Schnitt A (Smartwatch-Familie ausklammern):
Zählung über alle Status (Admin-productsCount des Hubs), Leiter der Folge-Stufen, Zusammensetzung nach dem Schnitt, Kern-Aufschlüsselung, Zuflussmix der letzten 7 Tage.
Schreibt in c_rechnung.json die Schlüssel «nach_schnitt_A», «leiter», «zufluss_mix_7_tage»."""
import collections, datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_rechnen as R

K, W = R.K, R.W
smart = R.fam["Smartwatches & Wearables"]
nA = R.nots_fuer(smart)
fix = {p["id"] for p in R.BASIS_WAISEN}
pfad = os.path.join(K.HIER, "c_rechnung.json")
out = K.lade(pfad)


def regel_trifft(p, bed):
    return all(K.trifft(p, c, r, k) for c, r, k in bed)


# ── Zählung über alle Status (collection.productsCount) vor/nach ──
alt_alle = sum(1 for p in W.alle if any(t in p["_t"] for t in W.hub_tags))
bed_A = [("TAG", "EQUALS", "elektronik")] + nA
neu_alle = sum(1 for p in W.alle if regel_trifft(p, bed_A) or (p["id"] in fix))
neu_aktiv = sum(1 for p in W.sicht if regel_trifft(p, bed_A) or (p["id"] in fix))
alt_status = collections.Counter(p["status"] for p in W.alle if any(t in p["_t"] for t in W.hub_tags))
neu_status = collections.Counter(p["status"] for p in W.alle if regel_trifft(p, bed_A) or (p["id"] in fix))

b, f, _ = W.schnitt(nA)
rest = b + [p for p in f if p["id"] in fix]
rest_ids = {p["id"] for p in rest}
# Zusammensetzung nach dem Schnitt
typ = collections.Counter(p["productType"] or "(leer)" for p in rest).most_common(10)
gk = collections.Counter(" > ".join((p["g"] or "(leer)").split(" > ")[:3]) for p in rest).most_common(12)
kern = {t.replace("sort-", ""): [len(R.sortmem[t]), len(R.sortmem[t] & rest_ids)] for t in R.SORT}
kern_nur_familie = {}   # Verlust der 12 Kategorien allein durch die Familien-Bedingungen (ohne UND-Nebenwirkung)
basis_b, _, _ = W.schnitt([])
basis_ids = {p["id"] for p in basis_b} | fix
for t in R.SORT:
    kern_nur_familie[t.replace("sort-", "")] = len(R.sortmem[t] & basis_ids) - len(R.sortmem[t] & rest_ids)
out["nach_schnitt_A"] = {
    "regeln": [list(x) for x in bed_A], "sichtbar": len(rest), "alle_status_vorher": alt_alle, "alle_status_nachher": neu_alle,
    "status_vorher": dict(alt_status), "status_nachher": dict(neu_status), "aktiv_nachher_gesamt_export": neu_aktiv,
    "typ_rest": typ, "google_kategorie_ebene3_rest": gk, "kern_12_kategorien_alt_neu": kern, "kern_verlust_nur_durch_familien_bedingungen": kern_nur_familie,
    "kern_summe_alt_neu": [sum(v[0] for v in kern.values()), sum(v[1] for v in kern.values())],
    "waisen_teilbaum": sum(1 for p in f if not p["_in"] and p["id"] not in fix), "waisen_hauptmenue": sum(1 for p in f if not p["_menu"] and p["id"] not in fix),
    "fall_mit_tag_elektronik": sum(1 for p in f if "elektronik" in p["_t"]), "fall_ohne_tag_elektronik": sum(1 for p in f if "elektronik" not in p["_t"] and p["id"] not in fix),
    "waerter_summe_schaetzung": [round(len(rest) * 1.0), round(len(rest) * (1 + 44 / 4644)) + 5]}

# ── Leiter: Folge-Stufen auf Basis A ──
STUFEN = [("Smart Home & smarte Gadgets", "Haushaltsgadgets (Luftbefeuchter, Ventilatoren, Nachtlichter, Aroma, Schädlingsabwehr …) — kaum Kern"),
          ("Sicherheit & Überwachung", "Überwachungskameras, Alarm, GPS-Tracker, Schlösser, Türklingeln — eigener Menüast"),
          ("Büro & Drucker", "Büro-Gadgets, Schreibwaren, Drucker — eigener Menüast"),
          ("Kamera, Foto & Drohnen", "Drohnen/Action-Kameras — Kerngeräte, nur als letzte Stufe")]
akt = list(nA)
ids_akt = set(rest_ids)
leiter = []
for name, bem in STUFEN:
    neu_n = [x for x in R.nots_fuer(R.fam[name]) if x not in akt]
    akt = akt + neu_n
    bs, fs, _ = W.schnitt(akt)
    rid = {p["id"] for p in bs} | fix
    wa = [p for p in fs if not p["_in"] and p["id"] not in fix]
    t_b = W.tempo([p for p in W.hub if p["id"] in rid])
    luft = K.GRENZE - len(rid)
    leiter.append({"stufe": len(leiter) + 2, "familie": name, "bemerkung": bem, "neue_nicht_bedingungen": [list(x) for x in neu_n], "regeln_gesamt": len(akt) + 1,
                   "bleibt": len(rid), "zusaetzlich_raus": len(ids_akt) - len(rid), "waisen_teilbaum": len(wa),
                   "kern_summe_neu": sum(len(R.sortmem[t] & rid) for t in R.SORT), "luft": luft, "tage_11_je_h_alle_bleiben": round(luft / (11 * 24.0), 1), "tage_24h": round(luft / t_b["n24"], 1) if t_b["n24"] else None})
    ids_akt = rid
out["leiter"] = leiter

# ── Zuflussmix der letzten 7 Tage (94 Neue): wohin gehen sie nach Schnitt A? ──
t7 = W.jetzt - dt.timedelta(days=7)
neue = [p for p in W.hub if p["_c"] >= t7]
mix = {"neue_7_tage": len(neue), "bleiben_im_hub": sum(1 for p in neue if p["id"] in rest_ids), "ausgeklammert": sum(1 for p in neue if p["id"] not in rest_ids),
       "bleibende_ohne_kind": sum(1 for p in neue if p["id"] in rest_ids and not p["_in"]), "bleibende_mit_kind": sum(1 for p in neue if p["id"] in rest_ids and p["_in"]),
       "ausgeklammert_typ": dict(collections.Counter(p["productType"] for p in neue if p["id"] not in rest_ids)),
       "bleibende_typ": dict(collections.Counter(p["productType"] for p in neue if p["id"] in rest_ids)),
       "bleibende_uhren_mit_smart_wort_aber_ohne_treffer": [p["title"] for p in neue if p["id"] in rest_ids and p["productType"] == "Uhren"][:12]}
out["zufluss_mix_7_tage"] = mix

# ── Ausgangslage (eigene Zahlen für den Plan-Text) ──
hub_n = len(W.hub)
mit_el = [p for p in W.hub if "elektronik" in p["_t"]]
nur_el = [p for p in W.hub if not any(t in p["_t"] for t in W.hub_tags if t != "elektronik")]
ohne_el = [p for p in W.hub if "elektronik" not in p["_t"]]
serie = collections.Counter(p["_c"].strftime("%m-%d") for p in W.hub if p["_c"] >= W.jetzt - dt.timedelta(days=14))
out["ausgangslage_eigene_zahlen"] = {"hub_sichtbar": hub_n, "mit_tag_elektronik": len(mit_el), "nur_ueber_elektronik": len(nur_el), "ohne_tag_elektronik_nur_sort": len(ohne_el),
                                     "hub_ohne_kind": sum(1 for p in W.hub if not p["_in"]), "neu_je_tag_14_tage": sorted(serie.items()),
                                     "aktiv_gesamt_export": sum(1 for p in W.alle if p["status"] == "ACTIVE"), "sichtbar_gesamt": len(W.sicht),
                                     "typ_hub_alt": collections.Counter(p["productType"] or "(leer)" for p in W.hub).most_common(6)}

# ── Uhren (Entscheid 22.10.) ──
uh = [p for p in W.hub if p["productType"] == "Uhren"]
uh_fall = [p for p in uh if p["id"] not in rest_ids]
uh_bleibt = [p for p in uh if p["id"] in rest_ids]
out["uhren_zahlen"] = {"typ_uhren_im_hub": len(uh), "faellt_mit_A_raus": len(uh_fall), "bleibt_mit_A": len(uh_bleibt), "davon_in_keinem_elektronik_kind": sum(1 for p in uh_bleibt if not p["_in"]),
                       "davon_in_einem_anderen_elektronik_kind": sum(1 for p in uh_bleibt if p["_in"]), "neu_7_tage_bleibend": sum(1 for p in uh_bleibt if p["_c"] >= W.jetzt - dt.timedelta(days=7)),
                       "in_hauptmenue_kollektion_uhren": sum(1 for p in uh_bleibt if "uhren" in p["_menu"])}
json.dump(out, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("nach_schnitt_A",)}, ensure_ascii=False, indent=1)[:3500])
print(json.dumps(out["leiter"], ensure_ascii=False, indent=1)[:2600])
print(json.dumps(out["zufluss_mix_7_tage"], ensure_ascii=False, indent=1))
