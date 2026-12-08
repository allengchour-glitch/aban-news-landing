#!/usr/bin/env python3
"""e_waisen.py — Prüfung E (08.12.2026), NUR LESEN: (4) Waisen. Rechnet aus dem eigenen frischen Export (e_export.py: aktive Produkte mit einem der 13 ODER-Tags +
von Shopify berechnete Kollektions-Mitgliedschaft) und den frisch gelesenen Kindern (e_menue_kinder.py → e5_kinder_live.json).
Zwei unabhängige Wege: (A) Shopifys eigene Mitgliedschaft (Product.collections), (B) eigene Auswertung der Kind-Regeln (TAG gleich / TITLE enthält) auf den Exportdaten.
Waise = vorher im Hub (aktiv + einer der 13 Tags), jetzt NICHT im neuen Hub und in KEINEM der 93 anderen Kollektionen des Menü-Teilbaums «Elektronik»."""
import json, os, sys, time, collections
HIER = os.path.dirname(os.path.abspath(__file__))
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/e0812"
HUB = "elektronik-technik"
ORIG = {"elektronik", "sort-powerbanks", "sort-ladegeraete-netzteile", "sort-kabellos-laden", "sort-ladekabel-datenkabel", "sort-tastaturen", "sort-computer-maeuse",
        "sort-kopfhoerer-ohrhoerer", "sort-bluetooth-lautsprecher-boxen", "sort-beamer-heimprojektoren", "sort-fernbedienungen-universal", "sort-smart-home-geraete",
        "sort-konsolen-zubehoer-ladestationen"}
exp = json.load(open(os.path.join(SCR, "e_export.json")))
prod = exp["produkte"]
kinder_live = json.load(open(os.path.join(SCR, "e5_kinder_live.json")))
kinder = sorted(h for h in kinder_live if h != HUB)
os_kinder = {h for h in kinder if kinder_live[h].get("os")}
low = lambda ts: {t.lower() for t in ts}

def regel_passt(rs, p):
    """Auswertung einer Smart-Regel auf einem Exportprodukt (nur die Spalten, die im Teilbaum vorkommen: TAG gleich/nicht gleich, TITLE enthält/enthält nicht)."""
    tags, titel = low(p["tags"]), p["title"].lower()
    erg = []
    for r in rs["rules"]:
        col, rel, cond = r["column"], r["relation"], str(r["condition"]).lower()
        if col == "TAG":
            hit = cond in tags
            erg.append(hit if rel == "EQUALS" else (not hit) if rel == "NOT_EQUALS" else None)
        elif col == "TITLE":
            hit = cond in titel
            erg.append(hit if rel == "CONTAINS" else (not hit) if rel == "NOT_CONTAINS" else None)
        else:
            erg.append(None)
    if any(x is None for x in erg): return None
    return any(erg) if rs["appliedDisjunctively"] else all(erg)

alt = [p for p in prod if p["status"] == "ACTIVE" and (low(p["tags"]) & ORIG)]
neu = {p["id"] for p in alt if HUB in p["kolls"]}
faellt = [p for p in alt if p["id"] not in neu]
def waise(p, nur_os=True):
    kk = set(p["kolls"]) & (os_kinder if nur_os else set(kinder))
    return not kk
w_A = [p for p in faellt if waise(p)]
w_A_alle = [p for p in faellt if waise(p, nur_os=False)]
sichtbar_alt = [p for p in alt if p["os"]]
faellt_sichtbar = [p for p in faellt if p["os"]]
w_A_sichtbar = [p for p in faellt_sichtbar if waise(p)]

# Weg B: eigene Regelauswertung der 93 Kinder auf den Exportdaten, verglichen mit Shopifys Mitgliedschaft
abw_B = collections.Counter(); nicht_auswertbar = set()
bsp_abw = []
for p in alt:
    for h in kinder:
        rs = kinder_live[h]["ruleSet"]
        mein = regel_passt(rs, p)
        if mein is None: nicht_auswertbar.add(h); continue
        shop = h in p["kolls"]
        if mein != shop:
            abw_B["eigene_regel_ja_shop_nein" if mein else "eigene_regel_nein_shop_ja"] += 1
            if len(bsp_abw) < 8: bsp_abw.append((p["handle"], h, mein, shop))
w_B = []
for p in faellt:
    kk = [h for h in kinder if regel_passt(kinder_live[h]["ruleSet"], p)]
    if not kk: w_B.append(p)

# Hub: neue Mitglieder laut eigener Regel auf dem Export vs Shopifys Mitgliedschaft
hub_rs = kinder_live[HUB]["ruleSet"]
hub_B = {p["id"] for p in alt if regel_passt(hub_rs, p)}
# Storefront-Mitglieder des Hubs (e_sichtbar.py) vs Export
sf = {p["id"] for p in json.load(open(os.path.join(SCR, "hub_storefront_mitglieder.json")))}
erg = {
  "gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
  "export_stand": exp["stand"], "export_produkte": len(prod), "export_objekte": exp["objekte"],
  "alt_hub_aktiv_eigene_rechnung_13_tags": len(alt), "davon_im_onlineshop_sichtbar": len(sichtbar_alt),
  "neu_hub_laut_shopify_mitgliedschaft": len(neu), "neu_hub_laut_eigener_regelauswertung": len(hub_B),
  "neu_hub_shopify_gleich_eigene_regel": neu == hub_B,
  "neu_hub_storefront_liste_0610": len(sf), "storefront_minus_export_neu": len(sf - neu), "export_neu_minus_storefront": len(neu - sf),
  "faellt_raus": len(faellt), "faellt_raus_sichtbar": len(faellt_sichtbar),
  "waisen_weg_A_shopify_mitgliedschaft_nur_onlineshop_kinder": len(w_A),
  "waisen_weg_A_alle_93_kinder_egal_ob_veroeffentlicht": len(w_A_alle),
  "waisen_weg_A_nur_sichtbare": len(w_A_sichtbar),
  "waisen_weg_B_eigene_regelauswertung": len(w_B),
  "kinder_im_onlineshop": len(os_kinder), "kinder_gesamt": len(kinder),
  "kind_regeln_nicht_auswertbar": sorted(nicht_auswertbar),
  "abweichung_eigene_regel_vs_shopify_mitgliedschaft": dict(abw_B), "beispiele_abweichung": bsp_abw,
  "waisen_beispiele": [(p["handle"], p["title"][:60]) for p in (w_A + w_B)[:10]],
}
# Aufschlüsselung der Gefallenen
je_kind = collections.Counter()
for p in faellt:
    for h in set(p["kolls"]) & set(kinder): je_kind[h] += 1
erg["gefallene_je_kind_top"] = je_kind.most_common(10)
erg["gefallene_mit_tag_elektronik"] = sum(1 for p in faellt if "elektronik" in low(p["tags"]))
erg["gefallene_ohne_tag_elektronik"] = sum(1 for p in faellt if "elektronik" not in low(p["tags"]))
erg["gefallene_mit_smartwatch_titel_oder_tag"] = sum(1 for p in faellt if ("smartwatch" in p["title"].lower() or "sort-smartwatches" in low(p["tags"])))
# Vorarbeit-Produkt
vp = next((p for p in prod if p["id"] == "gid://shopify/Product/15523186475393"), None)
erg["vorarbeit_produkt"] = None if not vp else {"handle": vp["handle"], "titel": vp["title"], "tags": sorted(vp["tags"]), "im_neuen_hub": HUB in vp["kolls"], "kinder": sorted(set(vp["kolls"]) & set(kinder))}
os.makedirs(os.path.join(HIER, "e_belege"), exist_ok=True)
json.dump(erg, open(os.path.join(HIER, "e_belege", "e4_waisen.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(erg, ensure_ascii=False, indent=1))
