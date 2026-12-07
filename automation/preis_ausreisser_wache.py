#!/usr/bin/env python3
"""preis_ausreisser_wache.py — aktive Produkte mit absurd hohem Preis für ihre Art (06.12.2026, Routine «Autonome Verbesserungsrunde» 08:25 UTC).

GEMESSEN 06.12. 08:36 UTC (die 60 jüngsten Importe): «Kissenbezug aus Baumwolle, Quadrat 48 × 48 cm» (CJ-pid 1583782063549984768, Tag
`auswahl-offen`, eine Variante «Default Title») stand ACTIVE in 7 Kanälen (auch Google) für CHF 441.90 bei einem Einstand von CHF 322.28 — der
Nachbar «Kissenbezug 50 × 50 cm grau» kostet CHF 21.90.
URSACHE (gelesen in `cj_preis.mjs`, nicht vermutet): `obereGrenze()` nimmt von einer CJ-Preisspanne («3.2 -- 390») die OBERE Zahl (Schutz vor
Verlust, wenn die Kundin die teuerste Variante bekommt). Solange die Auswahl-Pipeline das Produkt nicht in echte Varianten zerlegt hat, trägt die
EINE Standardvariante den Höchstpreis — im Shop, im Google-Feed, in jeder Kollektion. Der Gruppenfilter des Importers (`cj_category_fill.mjs`
Zeile ~743, `pr>grp.maxP`) liest nur die UNTERE Zahl der Spanne und lässt solche Listings durch.
GEMESSEN AM GANZEN BESTAND (06.12. 08:50, 58'086 aktive): 40 Treffer der Regel unten (0,07 %), davon 2 in den letzten 24 h neu, 3 mit `auswahl-offen`.
Die übrigen 37 sind überwiegend echt teure Nischenware (Hanteln, Werkzeuge, 2-kW-Standheizung, 10-TB-Festplatte) — Messwerte, KEIN Urteil: ein
Produkt mit Einstand bis CHF 3'041 verlangt von der Betreiberin eine Vorauszahlung bei CJ (Guthaben immer 0) — ob ein EK-Deckel gelten soll, ist
ihre Entscheidung (Bericht dropship/PREIS-AUSREISSER.md, Frage in der Routine-Meldung).
ENTSCHIEDEN 07.12.2026: KEIN EK-Deckel (Betreiber «egal habe KK die ich immer zahlen kann»); die Wache misst weiter, die Frage wird nicht mehr gestellt.

Diese Wache misst am aktiven Bestand (EIN Bulk-Export, ohne Eimer-Kosten) und schreibt Bericht + Zustand. HEILUNG (`--drafts`, nur mit SCHARF=1) ist
bewusst eng: DRAFT NUR für Treffer der Regel (a) mit Tag `auswahl-offen` UND genau einer Variante — dort ist weder Variante noch Preis belastbar, und
die Bestell-Engine hielte eine bezahlte Bestellung an (SKU `CJ-<pid>` mehrdeutig). Höchstens CAP je Lauf, Ledger, Rückweg `--zurueck`.
⚠️ Rückweg-Falle: eine Wache für gedraftete Produkte kann /products/<handle> auf eine Kollektion umleiten (gemessen am Adventskalender 06.12.); beim
Wiederbeleben diese Weiterleitung löschen, sonst bleibt die Seite unerreichbar.

REGEL (SETZUNG, am Bestand kalibriert): ein Produkt ist Treffer, wenn sein BILLIGSTER Preis
  (a) ≥ MIN_PREIS (CHF 100) UND ≥ FAKTOR (8) × Median der billigsten Preise seiner Produktart (nur Arten mit ≥ MIN_GRUPPE = 30 Produkten), oder
  (b) einer Art ohne belastbaren Median angehört und ≥ ABS_PREIS (CHF 250) kostet.
«Billigster Preis», weil eine Variante für CHF 21.90 das Produkt verkäuflich macht, auch wenn eine andere CHF 441.90 kostet.

VARIANTEN-VERHÄLTNIS (06.12.2026 abends, Auftrag neu_preisfehler_varianten): Die Regel oben sieht nur den BILLIGSTEN Preis eines Produkts. Zehn Produkte
trugen Varianten, deren Preis ein Vielfaches des EIGENEN Einkaufspreises war (Holz-Fotorahmen 135×, Kettensäge 38×, Dumbbell 20×), obwohl ihr billigster
Preis die Regel nicht auslöste. Zweiter Messwert (`variantenfehler`): je Produkt die Varianten mit Preis > 3 × EK UND über dem Sollpreis der Formel
(`preisfehler_varianten.sollpreis_aus_ek`, + CHF 3 Toleranz für das unbekannte Gewicht; der Preisboden 16.90 ist bei EK ≤ 5.6 legitim über 3×).
Bericht: Abschnitt «Varianten über 3× Einkaufspreis», Zustand `variantenverhaeltnis`. Heilung: `automation/preisfehler_varianten.py` (nur senken, mit Sicherung).

  python3 automation/preis_ausreisser_wache.py --selbsttest     # Köder + Mutationsprobe je Schutzbedingung
  python3 automation/preis_ausreisser_wache.py                  # Export (Cache ≤ 12 h wiederverwendet), Bericht, Zustand
  python3 automation/preis_ausreisser_wache.py --neu            # Export erzwingen
  python3 automation/preis_ausreisser_wache.py --drafts         # Trockenlauf der Heilung (zeigt die Auswahl)
  SCHARF=1 python3 automation/preis_ausreisser_wache.py --drafts   # schreibt (CAP je Lauf), liest zurück
  SCHARF=1 python3 automation/preis_ausreisser_wache.py --zurueck  # Rückweg laut Ledger (Status ACTIVE, Tag weg)
"""
import json
import os
import statistics
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

CACHE = "/tmp/preis_export.jsonl"
CACHE_STUNDEN = 12
BERICHT = os.path.join(REPO, "dropship", "PREIS-AUSREISSER.md")
ZUSTAND = os.path.join(REPO, "dropship", "_preis_ausreisser.json")
LEDGER = os.path.join(REPO, "dropship", "_preis_ausreisser_drafts.tsv")
TAG = "preis-ausreisser-auto"
CAP = 10              # Heilung: höchstens so viele DRAFTs je Lauf

MIN_PREIS = 100.0     # SETZUNG: darunter ist ein hoher Faktor kein Befund (CHF 60 bei Median 7 ist ein teures, aber verkäufliches Set)
FAKTOR = 8.0          # SETZUNG: Vielfaches des Medians der Produktart
MIN_GRUPPE = 30       # unter 30 Produkten ist ein Median Zufall
ABS_PREIS = 250.0     # Arten ohne belastbaren Median
HOCHPREIS_ARTEN = set()   # nur nach Messung füllen (Art, in der teure Ware der Normalfall ist)

BULK = ('{ products(query: "status:active") { edges { node { id handle title productType tags createdAt '
        'variants(first: 50) { edges { node { id sku price inventoryItem { unitCost { amount } } } } } } } } }')


def lies_export(pfad):
    """JSONL des Bulk-Exports → {id: {handle, titel, art, tags, erstellt, preise[], ek[]}} (Varianten hängen per __parentId am Produkt)."""
    prod = {}
    with open(pfad, encoding="utf-8") as f:
        for z in f:
            z = z.strip()
            if not z:
                continue
            o = json.loads(z)
            pid = o.get("__parentId")
            if pid is None:
                prod[o["id"]] = {"handle": o.get("handle", ""), "titel": o.get("title", ""), "art": o.get("productType") or "",
                                 "tags": o.get("tags") or [], "erstellt": o.get("createdAt") or "", "preise": [], "ek": [], "paare": []}
            elif pid in prod and "/ProductVariant/" in o.get("id", ""):
                try:
                    prod[pid]["preise"].append(float(o.get("price")))
                except (TypeError, ValueError):
                    pass
                uc = ((o.get("inventoryItem") or {}).get("unitCost") or {}).get("amount")
                try:
                    if uc is not None:
                        prod[pid]["ek"].append(float(uc))
                except (TypeError, ValueError):
                    pass
                try:    # Paar (Preis, EK) je Variante für das Verhältnis (06.12.2026); EK None, wenn keiner hinterlegt ist
                    prod[pid]["paare"].append((float(o.get("price")), float(uc) if uc is not None else None))
                except (TypeError, ValueError):
                    pass
    return prod


def bewerte(prod, min_preis=MIN_PREIS, faktor=FAKTOR, min_gruppe=MIN_GRUPPE, abs_preis=ABS_PREIS, hoch=None, preis_wahl=min):
    """Reine Funktion: Treffer (dicts, mit Regel-Grund) und Median je Produktart. Kein Netz, kein Schreiben.
    `preis_wahl` ist nur für die Mutationsprobe parametrisiert (min = billigste Variante zählt)."""
    hoch = HOCHPREIS_ARTEN if hoch is None else hoch
    gruppen = defaultdict(list)
    for p in prod.values():
        if p["preise"]:
            gruppen[p["art"]].append(preis_wahl(p["preise"]))
    median = {a: statistics.median(v) for a, v in gruppen.items() if len(v) >= min_gruppe}
    funde = []
    for pid, p in prod.items():
        if not p["preise"] or p["art"] in hoch:
            continue
        pmin, pmax = preis_wahl(p["preise"]), max(p["preise"])
        med = median.get(p["art"])
        if med:
            grund = f"a: ≥ {min_preis:.0f} und {pmin / med:.1f}× Median {med:.2f}" if (pmin >= min_preis and pmin >= faktor * med) else None
        else:
            grund = f"b: Art ohne Median, ≥ {abs_preis:.0f}" if pmin >= abs_preis else None
        if grund:
            funde.append({"id": pid, "handle": p["handle"], "titel": p["titel"], "art": p["art"], "pmin": pmin, "pmax": pmax,
                          "ek": max(p["ek"]) if p["ek"] else None, "varianten": len(p["preise"]), "median": med,
                          "faktor": round(pmin / med, 1) if med else None, "auswahl_offen": "auswahl-offen" in p["tags"],
                          "erstellt": p["erstellt"], "grund": grund})
    funde.sort(key=lambda x: (x["faktor"] or 999, x["pmin"]), reverse=True)
    return funde, median


def variantenfehler(prod, schwelle=None, toleranz=3.0, boden=True):
    """Reine Funktion: Produkte mit Varianten, deren Preis über schwelle (3) × EK UND über dem Sollpreis der Formel (+ toleranz) liegt.
    `boden=False` (Mutationsprobe) lässt die Sollpreis-Ausnahme weg — dann wäre der legitime Preisboden 16.90 bei EK 5 ein Treffer."""
    from preisfehler_varianten import sollpreis_aus_ek, PREIS_EK_MAX
    schwelle = PREIS_EK_MAX if schwelle is None else schwelle
    funde = []
    for pid, p in prod.items():
        n_ueber, mx, mx_preis, mx_ek = 0, 0.0, None, None
        for preis, ek in p.get("paare") or []:
            if not ek or ek <= 0 or preis <= schwelle * ek + 1e-9:
                continue
            if boden and preis <= sollpreis_aus_ek(ek, None) + toleranz:
                continue
            n_ueber += 1
            if preis / ek > mx:
                mx, mx_preis, mx_ek = preis / ek, preis, ek
        if n_ueber:
            funde.append({"id": pid, "handle": p["handle"], "titel": p["titel"], "varianten": len(p["paare"]), "ueber": n_ueber,
                          "max": round(mx, 1), "preis": mx_preis, "ek": mx_ek})
    funde.sort(key=lambda x: (x["max"], x["ueber"]), reverse=True)
    return funde


def drafts_auswahl(funde, cap=CAP):
    """Reine Funktion: wen die Heilung anfasst — Regel (a) UND auswahl-offen UND genau eine Variante (eng, siehe Kopf)."""
    return [x for x in funde if x["grund"].startswith("a") and x["auswahl_offen"] and x["varianten"] == 1][:cap]


def heilbar_jetzt(z, tag_auswahl="auswahl-offen"):
    """Reine Funktion auf dem FRISCH gelesenen Ist-Zustand {status, tags, anzahl}: DRAFT nur, wenn das Produkt noch ACTIVE, auswahl-offen und einvariantig ist."""
    return z.get("status") == "ACTIVE" and tag_auswahl in (z.get("tags") or []) and z.get("anzahl") == 1


def export(neu=False):
    """EIN Bulk-Export nach CACHE (Regeln: eigene Bulk-ID abfragen, atomar laden). True = Cache brauchbar."""
    if not neu and os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < CACHE_STUNDEN * 3600:
        return True
    from kollektionstexte_nachbessern import gql
    from bulk_laden import bulk_laden
    bid = None
    for _ in range(20):
        m = gql('mutation { bulkOperationRunQuery(query: """%s""") { bulkOperation { id } userErrors { message } } }' % BULK)["bulkOperationRunQuery"]
        if not m["userErrors"]:
            bid = m["bulkOperation"]["id"]
            break
        print("  Bulk-Start abgelehnt:", m["userErrors"], "— warte 30 s", flush=True)
        time.sleep(30)
    if not bid:
        print("PAUSE: kein Bulk-Platz in 10 Minuten", flush=True)
        return False
    ende = time.time() + 25 * 60
    while time.time() < ende:
        time.sleep(15)
        b = gql('query($i:ID!){node(id:$i){... on BulkOperation{status objectCount url errorCode}}}', {"i": bid})["node"]
        print("   bulk:", b["status"], b["objectCount"], flush=True)
        if b["status"] == "COMPLETED":
            return bool(bulk_laden(b["url"], CACHE))
        if b["status"] in ("FAILED", "CANCELED", "EXPIRED"):
            print("PAUSE: Bulk", b["status"], b.get("errorCode"), flush=True)
            return False
    print("PAUSE: Bulk nach 25 Minuten nicht fertig", flush=True)
    return False


def schreibe(prod, funde):
    jetzt = datetime.now(timezone.utc)
    grenze24 = (jetzt - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    neu24 = [x for x in funde if x["erstellt"] >= grenze24]
    offen = [x for x in funde if x["auswahl_offen"]]
    vf = variantenfehler(prod)
    zustand = {"stand": jetzt.strftime("%Y-%m-%dT%H:%M:%SZ"), "aktiv": len(prod), "ausreisser": len(funde), "neu_24h": len(neu24),
               "auswahl_offen": len(offen), "regel": {"min_preis": MIN_PREIS, "faktor": FAKTOR, "min_gruppe": MIN_GRUPPE, "abs_preis": ABS_PREIS},
               "handles": [x["handle"] for x in funde[:200]],
               "variantenverhaeltnis": {"produkte": len(vf), "varianten": sum(x["ueber"] for x in vf), "max": vf[0]["max"] if vf else 0,
                                        "handles": [x["handle"] for x in vf[:100]]}}
    with open(ZUSTAND, "w", encoding="utf-8") as f:
        json.dump(zustand, f, ensure_ascii=False, indent=1)
    z = [f"# Preis-Ausreisser (aktive Produkte) — Stand {zustand['stand']}", "",
         f"Aktiv gemessen: **{len(prod)}** · Treffer nach Regel: **{len(funde)}** (davon neu in 24 h: {len(neu24)}, Tag auswahl-offen: {len(offen)}).", "",
         f"Regel: billigster Preis ≥ CHF {MIN_PREIS:.0f} UND ≥ {FAKTOR:.0f}× Median der Produktart (Arten ab {MIN_GRUPPE} Produkten); ohne Median ab CHF {ABS_PREIS:.0f}. "
         "Ursache und Herleitung im Kopf von `automation/preis_ausreisser_wache.py`. **Messwerte, kein Urteil** — echt teure Nischenware steht hier mit.", "",
         "| Preis | Spanne | EK | Faktor | Art | Auswahl offen | Titel |", "|---|---|---|---|---|---|---|"]
    for x in funde[:60]:
        z.append(f"| {x['pmin']:.2f} | {x['pmin']:.0f}–{x['pmax']:.0f} | {x['ek'] if x['ek'] is not None else '—'} | {x['faktor'] or '—'} | {x['art'] or '—'} | "
                 f"{'ja' if x['auswahl_offen'] else 'nein'} | [{x['titel'][:70]}](https://luxestyle.ch/products/{x['handle']}) |")
    z += ["", "## Varianten über 3× Einkaufspreis", "",
          f"**{len(vf)}** aktive Produkte mit mindestens einer Variante, deren Preis über dem 3-fachen des eigenen EK UND über dem Sollpreis der Formel liegt "
          f"(zusammen {sum(x['ueber'] for x in vf)} Varianten; Sollpreis + CHF 3 Toleranz, weil das Gewicht im Export fehlt). Heilung: "
          "`SCHARF=1 python3 automation/preisfehler_varianten.py` (nur senken, Sicherung, Rücklesen). **Messwerte, kein Urteil** — Sperrgut und Zubehör-Varianten "
          "nimmt das Heilwerkzeug bewusst aus.", "",
          "| höchstes Verhältnis | Varianten über 3× / alle | Preis | EK | Titel |", "|---|---|---|---|---|"]
    for x in vf[:40]:
        z.append(f"| {x['max']}× | {x['ueber']} / {x['varianten']} | {x['preis']:.2f} | {x['ek']:.2f} | [{x['titel'][:70]}](https://luxestyle.ch/products/{x['handle']}) |")
    with open(BERICHT, "w", encoding="utf-8") as f:
        f.write("\n".join(z) + "\n")
    return zustand


def _ledger_zeile(*felder):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in felder) + "\n")


def heile(funde, scharf):
    """DRAFT + Tag für die enge Auswahl. Rücklesen je Produkt; ein Fehler bricht NICHT die Reihe ab, wird aber laut gezählt."""
    sel = drafts_auswahl(funde)
    print(f"DRAFT-AUSWAHL: {len(sel)} (Regel a · auswahl-offen · eine Variante · CAP {CAP}) · {'SCHARF' if scharf else 'TROCKEN'}", flush=True)
    ok = fehler = uebersprungen = 0
    for x in sel:
        print(f"   {x['pmin']:8.2f} (EK {x['ek']}) {x['art'] or '—'} | {x['titel'][:70]} | {x['handle']}", flush=True)
        if not scharf:
            continue
        try:
            from kollektionstexte_nachbessern import gql
            # IST-ZUSTAND FRISCH LESEN (06.12. 09:00, beim Einbau-Test gefunden): der Export-Cache gilt bis 12 h und zeigt Produkte noch als ACTIVE,
            # die schon gedraftet — oder inzwischen mit echten Varianten wiederbelebt — wurden. Ohne diese Prüfung sperrt ein zweiter Lauf Wiederbelebtes blind.
            b0 = gql('query($id: ID!){ product(id: $id){ status tags variantsCount { count } } }', {"id": x["id"]})["product"]
            ist = {"status": (b0 or {}).get("status"), "tags": (b0 or {}).get("tags"), "anzahl": ((b0 or {}).get("variantsCount") or {}).get("count")}
            if not heilbar_jetzt(ist):
                uebersprungen += 1
                print(f"   ↷ {x['handle']}: Ist-Zustand weicht ab (Status {ist['status']}, Varianten {ist['anzahl']}) — nichts geschrieben", flush=True)
                continue
            r = gql('mutation($p: ProductUpdateInput!){ productUpdate(product: $p){ product{ id } userErrors{ message } } }',
                    {"p": {"id": x["id"], "status": "DRAFT"}})["productUpdate"]
            if r["userErrors"]:
                raise RuntimeError(f"productUpdate: {r['userErrors']}")
            t = gql('mutation($id: ID!, $t: [String!]!){ tagsAdd(id: $id, tags: $t){ userErrors{ message } } }', {"id": x["id"], "t": [TAG]})["tagsAdd"]
            if t["userErrors"]:
                raise RuntimeError(f"tagsAdd: {t['userErrors']}")
            b = gql('query($id: ID!){ product(id: $id){ status tags } }', {"id": x["id"]})["product"]
            if b["status"] != "DRAFT" or TAG not in b["tags"]:
                raise RuntimeError(f"Rücklesen weicht ab: {b}")
            _ledger_zeile(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), x["id"], x["handle"], "ACTIVE", x["pmin"], x["ek"], x["titel"])
            ok += 1
        except Exception as e:      # laut zählen, Reihe fortsetzen
            fehler += 1
            print(f"   ✗ {x['handle']}: {str(e)[:200]}", flush=True)
    if scharf:
        print(f"HEILUNG: {ok} gedraftet (zurückgelesen), {uebersprungen} übersprungen (Ist-Zustand), {fehler} Fehler", flush=True)
    return fehler == 0


def zurueck(scharf):
    """Rückweg laut Ledger: Status ACTIVE, Tag weg. Weiterleitung auf /products/<handle> bleibt Sache der Weiterleitungs-Wache (siehe Kopf)."""
    if not os.path.exists(LEDGER):
        print("ZURÜCK: kein Ledger — nichts zu tun")
        return True
    zeilen = [z.rstrip("\n").split("\t") for z in open(LEDGER, encoding="utf-8") if z.strip()]
    print(f"ZURÜCK: {len(zeilen)} Ledger-Zeilen · {'SCHARF' if scharf else 'TROCKEN'}", flush=True)
    for z in zeilen:
        print(f"   {z[2]} (war {z[3]}, CHF {z[4]})", flush=True)
        if scharf:
            from kollektionstexte_nachbessern import gql
            gql('mutation($p: ProductUpdateInput!){ productUpdate(product: $p){ userErrors{ message } } }', {"p": {"id": z[1], "status": "ACTIVE"}})
            gql('mutation($id: ID!, $t: [String!]!){ tagsRemove(id: $id, tags: $t){ userErrors{ message } } }', {"id": z[1], "t": [TAG]})
    return True


def selbsttest():
    """Köder JA/NEIN je Schutzbedingung + Mutationsprobe (jede Bedingung ausgebaut MUSS einen Köder kippen). Rein, ohne Netz."""
    def gruppe(art, n, basis, extra=(), schritt=0.5):
        d = {}
        for i in range(n):
            d[f"{art}-{i}"] = {"handle": f"{art}-{i}", "titel": f"{art} {i}", "art": art, "tags": [], "erstellt": "",
                               "preise": [basis + i * schritt], "ek": [basis / 2]}
        for k, (preise, tags) in enumerate(extra):
            d[f"{art}-x{k}"] = {"handle": f"{art}-x{k}", "titel": f"{art} Sonderfall {k}", "art": art, "tags": list(tags),
                                "erstellt": "", "preise": list(preise), "ek": [100.0]}
        return d

    prod = {}
    # Deko: 40 Produkte 20–39.5 (Median ≈ 31) + drei Sonderfälle
    prod.update(gruppe("Deko", 40, 20.0, [([441.90], ["auswahl-offen"]),     # x0 echter Fall (Kissenbezug): MUSS treffen
                                          ([441.90, 21.90], [])]))            # x1 billigste Variante 21.90: darf NICHT treffen (Wahl = billigster Preis)
    # Billig: 40 Produkte 5.0–8.9 (Median ≈ 7); 90 ist ≥ 12× Median, aber unter dem Preisboden 100 → NUR der Preisboden entscheidet
    prod.update(gruppe("Billig", 40, 5.0, [([90.0], [])], schritt=0.1))
    # Technik: 40 Produkte 40–59.5 (Median ≈ 50); x0 = 150 (3×, über dem Boden) → NUR der Faktor entscheidet; x1 = 450 (9×) trifft
    prod.update(gruppe("Technik", 40, 40.0, [([150.0], []), ([450.0], [])]))
    # Klein10: 10 Produkte → kein Median → absolute Regel: 260 trifft (b), 240 nicht
    prod.update(gruppe("Klein10", 10, 20.0, [([260.0], []), ([240.0], [])]))
    # Gruppengrenze: 30 Produkte → Median → Regel a; 29 Produkte → kein Median → Regel b
    prod.update(gruppe("Grenze", 29, 20.0, [([300.0], [])]))
    prod.update(gruppe("Grenze29", 28, 20.0, [([300.0], [])]))
    funde, _ = bewerte(prod)
    treffer = {x["handle"] for x in funde}
    regel = {x["handle"]: x["grund"][0] for x in funde}
    fehler, n = [], [0]

    def pruefe(ok, text):
        n[0] += 1
        if not ok:
            fehler.append(text)
    for h, ja, was in [("Deko-x0", True, "echter Fall (Kissenbezug 441.90)"), ("Deko-x1", False, "billigste Variante 21.90 zählt"),
                       ("Billig-x0", False, "Preisboden allein (90 bei Faktor 12)"), ("Technik-x0", False, "Faktor allein (150 bei Faktor 3)"),
                       ("Technik-x1", True, "Faktor erreicht (450 bei Faktor 9)"), ("Klein10-x0", True, "Art ohne Median ab 250"),
                       ("Klein10-x1", False, "Art ohne Median unter 250")]:
        pruefe((h in treffer) == ja, f"{was}: {h} {'fehlt' if ja else 'ist zu viel'}")
    pruefe(regel.get("Grenze-x0") == "a", f"30 Produkte → Regel a, ist {regel.get('Grenze-x0')}")
    pruefe(regel.get("Grenze29-x0") == "b", f"29 Produkte → Regel b, ist {regel.get('Grenze29-x0')}")
    sel = {x["handle"] for x in drafts_auswahl(funde)}
    pruefe(sel == {"Deko-x0"}, f"Heilauswahl soll genau {{Deko-x0}} sein (a · auswahl-offen · 1 Variante), ist {sel}")
    # Ist-Zustand vor dem Schreiben: jeder Gegenfall weicht vom Gutfall in GENAU einer Bedingung ab
    gut = {"status": "ACTIVE", "tags": ["x", "auswahl-offen"], "anzahl": 1}
    pruefe(heilbar_jetzt(gut) is True, "Ist-Zustand ACTIVE · auswahl-offen · 1 Variante soll heilbar sein")
    pruefe(heilbar_jetzt({**gut, "status": "DRAFT"}) is False, "schon DRAFT darf nicht noch einmal angefasst werden")
    pruefe(heilbar_jetzt({**gut, "tags": ["x"]}) is False, "ohne Tag auswahl-offen (z. B. Auswahl inzwischen gebaut) darf nicht gedraftet werden")
    pruefe(heilbar_jetzt({**gut, "anzahl": 2}) is False, "zwei Varianten (Auswahl inzwischen gebaut) darf nicht gedraftet werden")
    pruefe(heilbar_jetzt({"status": None, "tags": None, "anzahl": None}) is False, "Produkt nicht lesbar → nichts schreiben")
    # Mutationsprobe: jede ausgebaute Schutzbedingung MUSS einen Köder kippen
    for name, kw, kopf in [("min_preis=0", dict(min_preis=0.0), "Billig-x0"), ("faktor=1", dict(faktor=1.0), "Technik-x0"),
                           ("preis_wahl=max", dict(preis_wahl=max), "Deko-x1"), ("min_gruppe=1", dict(min_gruppe=1), "Klein10-x1"),
                           ("abs_preis=0", dict(abs_preis=0.0), "Klein10-x1"), ("hoch={Deko}", dict(hoch={"Deko"}), "Deko-x0")]:
        f3, _ = bewerte(prod, **kw)
        pruefe((kopf in {x["handle"] for x in f3}) != (kopf in treffer), f"Mutation {name} kippt {kopf} NICHT — die Bedingung wird nicht geprüft")
    # Variantenverhältnis (06.12.2026): jedes Produkt prüft GENAU eine Bedingung
    def vp(paare, name):
        return {"handle": name, "titel": name, "art": "X", "tags": [], "erstellt": "", "preise": [p for p, _ in paare],
                "ek": [e for _, e in paare if e], "paare": list(paare)}
    vprod = {"fehler": vp([(150.0, 30.0), (40.0, 30.0)], "fehler"),   # 5× UND weit über dem Sollpreis → Treffer; die zweite Variante (1.3×) nicht
             "knapp": vp([(90.0, 30.0)], "knapp"),                      # genau 3× → kein Treffer
             "boden": vp([(16.90, 5.0)], "boden"),                      # Preisboden bei EK 5: 3.4×, aber nicht über dem Sollpreis → kein Treffer
             "tol": vp([(18.90, 5.0)], "tol"),                          # 3.8×, über dem Sollpreis 16.90, aber innerhalb der CHF-3-Toleranz → kein Treffer
             "ohne_ek": vp([(500.0, None)], "ohne_ek")}                 # kein EK → nicht messbar
    vt = {x["handle"]: x for x in variantenfehler(vprod)}
    pruefe(set(vt) == {"fehler"}, f"Variantenverhältnis: Treffer soll genau {{fehler}} sein, ist {set(vt)}")
    pruefe((vt.get("fehler") or {}).get("ueber") == 1 and (vt.get("fehler") or {}).get("varianten") == 2 and (vt.get("fehler") or {}).get("max") == 5.0,
           f"Variantenverhältnis: Zählung/Höchstwert falsch: {vt.get('fehler')}")
    for name, kw, kopf in [("schwelle=1", dict(schwelle=1.0), "knapp"), ("boden aus", dict(boden=False), "boden"), ("toleranz=0", dict(toleranz=0.0), "tol")]:
        pruefe(kopf in {x["handle"] for x in variantenfehler(vprod, **kw)}, f"Mutation {name} kippt {kopf} NICHT — die Bedingung wird nicht geprüft")
    if fehler:
        print(f"SELBSTTEST FEHLER ({len(fehler)} von {n[0]}):")
        for x in fehler:
            print("  ✗", x)
        return False
    print(f"SELBSTTEST BESTANDEN ({n[0]}/{n[0]})")
    return True


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    scharf = os.environ.get("SCHARF") == "1"
    if "--zurueck" in sys.argv:
        sys.exit(0 if zurueck(scharf) else 1)
    if not selbsttest():                          # kein Lauf mit totem Messgerät
        print("ABBRUCH: Selbsttest rot — keine Messung, keine Heilung")
        sys.exit(2)
    if not export("--neu" in sys.argv):
        sys.exit(3)
    prod = lies_export(CACHE)
    funde, _ = bewerte(prod)
    z = schreibe(prod, funde)
    print(f"PREIS-AUSREISSER: {z['ausreisser']} von {z['aktiv']} aktiven · neu 24 h {z['neu_24h']} · auswahl-offen {z['auswahl_offen']}", flush=True)
    vv = z["variantenverhaeltnis"]
    print(f"VARIANTEN-VERHÄLTNIS: {vv['produkte']} Produkte mit {vv['varianten']} Varianten über 3× EK (höchstens {vv['max']}×)", flush=True)
    for x in funde[:8]:
        print(f"   {x['pmin']:8.2f} (EK {x['ek']}) ×{x['faktor']} {x['art'] or '—'} | {x['titel'][:70]} | {'auswahl-offen' if x['auswahl_offen'] else ''}", flush=True)
    if "--drafts" in sys.argv:
        sys.exit(0 if heile(funde, scharf) else 4)


if __name__ == "__main__":
    main()
