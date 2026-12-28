#!/usr/bin/env python3
"""netzspannung_wache.py — Netzgeräte, deren Angaben nur 110–127 V oder nur einen fremden Stecker nennen, aus dem Verkauf (28.12.2026).

BEFUND (GEMESSEN 28.12.): 24 aktive Artikel nannten im Text nur «110 V» oder «120 V», darunter Haartrockner, Heizdecke und Deckenleuchten. In der Schweiz sind es 230 V: das Gerät geht kaputt oder wird heiss.
Bei sieben war die EU-Ausführung an Artikelnummer oder Auswahl belegt, dort war nur der Text falsch (berichtigt). Bei zwölf gab es keinen solchen Beleg → Entwurf, bis das CJ-Datenblatt 220 V nennt.

REGEL in data/netzspannung_regel.json, dieselbe sperrt neue Importe (lib/neuware_tore.mjs, netzspannungTor):
  sperre  = nur 110–127 V oder nur fremder Stecker, kein Hinweis auf EU/220 V in Text, Auswahl oder Artikelnummer, kein Akku/USB/Fahrzeug  → Entwurf + Tag netzspannung-110v-nicht-live
  ansehen = wie oben, aber mit EU-Beleg oder Akku/USB → der Text ist falsch, wird nur gemeldet (berichtigen mit texte_von_hand.py)
    python3 automation/netzspannung_wache.py --selbsttest
    python3 automation/netzspannung_wache.py                    # Trockenlauf über den Export, Treffer werden live nachgelesen
    SCHARF=1 CAP=20 python3 automation/netzspannung_wache.py    # Aufseher täglich
    python3 automation/netzspannung_wache.py --zurueck ID,ID    # nur wenn 220–240 V belegt ist (und im Text steht): aktiv, Tag netzspannung-geprueft
Ledger dropship/_netzspannung.tsv. Letzte Zeile = «NETZSPANNUNG: …».
"""
import json
import os
import re
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from fuellstoff_wache import EXPORT, M, T, auf_entwurf, nackt  # noqa: E402

SPERRTAG, FREITAG = "netzspannung-110v-nicht-live", "netzspannung-geprueft"
LEDGER = os.path.join(os.path.dirname(HIER), "dropship", "_netzspannung.tsv")
REGEL = json.load(open(os.path.join(HIER, "data", "netzspannung_regel.json"), encoding="utf-8"))
V110, V220, EU, OHNE, FREMD = (re.compile(REGEL[k], re.I) for k in ("v110", "v220", "eu", "ohne_netz", "fremdstecker"))
Q = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status tags descriptionHtml options{name values} variants(first:100){nodes{sku}}}}}"
ALLE_NETZE = re.compile(r"1[0-2]0\s*v?\s*-?\s*2[2-6]0\s*v?", re.I)
strich = lambda t: re.sub(r"[‐‑‒–−]", "-", t)


def netz(titel, text="", auswahl=""):
    """→ (art, Fundstelle), art = 'sperre' | 'ansehen' | ''."""
    t, a = strich((titel or "") + " | " + nackt(text)), strich(auswahl or "")
    v, f = V110.search(t), FREMD.search(t)
    if v and not V220.search(t):
        return ("ansehen" if EU.search(t + " | " + a) or OHNE.search(t + " | " + a) else "sperre"), v[0]
    if f and not v and not EU.search(ALLE_NETZE.sub("", t + " | " + a)):   # «100-240 V» allein sagt nichts über den Stecker
        return ("ansehen" if re.search(r"batterie|akku|batter(?:y|ies)|\busb-kabel", t, re.I) else "sperre"), f[0]
    return "", ""


def auswahl(p):
    return " | ".join([w for o in p.get("options") or [] for w in o["values"] if w != "Default Title"] + [v["sku"] or "" for v in ((p.get("variants") or {}).get("nodes") or [])])


def selbsttest():
    K, fehler = REGEL["kanarien"], []
    faelle = [(art, t) for art in ("sperre", "ansehen", "frei") for t in K[art]]
    fehler += [f"{art} erwartet: {t} → {netz(*t)}" for art, t in faelle if (netz(*t)[0] or "frei") != art]
    p = {"options": [{"name": "Farbe", "values": ["Schwarz EU", "Default Title"]}], "variants": {"nodes": [{"sku": "CJ1-EU"}, {"sku": None}]}}
    if auswahl(p) != "Schwarz EU | CJ1-EU | " or auswahl({}) != "":
        fehler.append("auswahl: " + auswahl(p))
    js = ("import('" + os.path.join(HIER, "lib", "neuware_tore.mjs") + "').then(m=>{let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(([t,x,a])=>m.netzspannungTor(t,x,a?a.split(' | '):[])))))})")
    try:
        node = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
        aus = json.loads(subprocess.run([node, "-e", js], input=json.dumps([t for _, t in faelle]), capture_output=True, text=True, timeout=30).stdout)
        fehler += [f"JS weicht ab: {t} «{j}»" for (art, t), j in zip(faelle, aus) if bool(j) != (art == "sperre")]
    except Exception as e:
        fehler.append(f"JS nicht prüfbar: {str(e)[:80]}")
    n = len(faelle) * 2 + 1
    print(f"netzspannung_wache Selbsttest: {n - len(fehler)}/{n}")
    for x in fehler:
        print("  FAIL", x)
    return not fehler


def merken(gid, aktion, titel):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), gid.split("/")[-1], aktion, titel]) + "\n")


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    if not selbsttest():
        print("NETZSPANNUNG: ABBRUCH, Selbsttest rot"); return 1
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        for i in sys.argv[sys.argv.index("--zurueck") + 1].split(","):
            g = "gid://shopify/Product/" + i.strip()
            gql(T % "tagsRemove", {"i": g, "t": [SPERRTAG]}); gql(T % "tagsAdd", {"i": g, "t": [FREITAG]})
            print(i, gql(M, {"p": {"id": g, "status": "ACTIVE"}})["productUpdate"]); merken(g, "zurueck", "")
        return 0
    scharf, cap, n, treffer = os.environ.get("SCHARF") == "1", int(os.environ.get("CAP", "20")), 0, []
    for l in open(EXPORT, encoding="utf-8"):
        try:
            p = json.loads(l)
        except ValueError:
            continue
        if "descriptionHtml" in p:
            n += 1
            if FREITAG not in (p.get("tags") or []) and netz(p["title"], p["descriptionHtml"])[0]:
                treffer.append(p["id"])
    if n < 40000:
        print(f"NETZSPANNUNG: ABBRUCH, Export unvollständig ({n} Produkte)"); return 1
    weg = fehler = offen = sehen = 0
    for k in range(0, len(treffer), 25):
        for p in gql(Q, {"i": treffer[k:k + 25]})["nodes"]:
            if not p or p["status"] != "ACTIVE" or FREITAG in p["tags"]:
                continue
            art, stelle = netz(p["title"], p["descriptionHtml"], auswahl(p))
            if art == "ansehen":
                sehen += 1; print(f"  {p['id'].split('/')[-1]} ansehen ({stelle}): {p['title'][:70]}")
            elif art and (not scharf or weg >= cap):
                offen += 1; print(f"  {p['id'].split('/')[-1]} {stelle}: {p['title'][:70]}")
            elif art:
                ok, was = auf_entwurf(gql, p["id"], [SPERRTAG]); weg += ok; fehler += not ok
                merken(p["id"], f"entwurf:{stelle}" if ok else "FEHLER", p["title"])
                print(f"  {p['id'].split('/')[-1]} → Entwurf ({stelle}): {p['title'][:70]}" if ok else f"  FEHLER {p['id']} {was}")
    print(f"NETZSPANNUNG: {weg} auf Entwurf, {offen} offen, {sehen} mit falscher Voltangabe im Text, {fehler} Fehler ({n} geprüft)" + (" ⚠️" if offen or sehen or fehler else ""))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
