#!/usr/bin/env python3
"""e_waisen_storefront.py — Prüfung E (08.12.2026), NUR LESEN: (4) Waisen aus KUNDENSICHT. Liest die Mitglieder aller 93 Kind-Kollektionen über die Storefront-API
(was die Kundin im Shop sieht, nur sichtbare Ware) und prüft, dass jedes aus dem Hub gefallene Produkt (eigener Export e_export.py) in mindestens einem Kind steht."""
import json, os, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HIER)), "automation"))
import e_sichtbar as S
SCR = S.SCR
HUB = "elektronik-technik"
ORIG = {"elektronik", "sort-powerbanks", "sort-ladegeraete-netzteile", "sort-kabellos-laden", "sort-ladekabel-datenkabel", "sort-tastaturen", "sort-computer-maeuse",
        "sort-kopfhoerer-ohrhoerer", "sort-bluetooth-lautsprecher-boxen", "sort-beamer-heimprojektoren", "sort-fernbedienungen-universal", "sort-smart-home-geraete",
        "sort-konsolen-zubehoer-ladestationen"}
exp = json.load(open(os.path.join(SCR, "e_export.json")))
alt = [p for p in exp["produkte"] if p["status"] == "ACTIVE" and ({t.lower() for t in p["tags"]} & ORIG)]
kinder = sorted(h for h in json.load(open(os.path.join(SCR, "e5_kinder_live.json"))) if h != HUB)
tok = S.sf_token()
t0 = time.time()
je_kind, union, fehler = {}, set(), []
for h in kinder:
    m = S.mitglieder(h, tok)
    if m is None: fehler.append(h); continue
    je_kind[h] = len(m); union |= {p["id"] for p in m}
hub = {p["id"] for p in S.mitglieder(HUB, tok)}
faellt = [p for p in alt if p["id"] not in hub]
waisen = [p for p in faellt if p["id"] not in union]
erg = {"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "dauer_s": round(time.time() - t0, 1),
       "kinder_gelesen": len(je_kind), "kinder_nicht_lesbar": fehler, "summe_mitgliedschaften": sum(je_kind.values()), "union_sichtbar": len(union),
       "alt_hub_aktiv": len(alt), "hub_jetzt_storefront": len(hub), "faellt_raus": len(faellt), "waisen_storefront": len(waisen),
       "waisen_beispiele": [(p["handle"], p["title"][:50]) for p in waisen[:10]],
       "im_hub_aber_nicht_im_export_alt": len(hub - {p["id"] for p in alt})}
json.dump(erg, open(os.path.join(HIER, "e_belege", "e4b_waisen_storefront.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(erg, ensure_ascii=False, indent=1))
