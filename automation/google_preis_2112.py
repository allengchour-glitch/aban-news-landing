#!/usr/bin/env python3
"""google_preis_2112.py — Google-Vergleichspreis, Strang P (21.12.2026): wenige CJ-Angebote auf/unter den Google-Vergleichspreis senken,
nie unter den Boden, nie Fortura/CH-Lager, nie Klasse C/D, keine Dauerautomatik.

ANLASS (Plan «Google-Gratis-Einträge» 21.12., Bericht dropship/GOOGLE-PREIS-2112.md): Betreiber «mach mehr verkäufe». Der Merchant-Bericht
«price competitiveness» (HYPD, Konto 5797470070, 5 Seiten, 1'243 Zeilen) hat nur für 462 von ~67'000 Angeboten einen Vergleichspreis; CJ liegt im
Median bei 0,90 × Vergleichspreis, Fortura bei 1,48 (DPD-Paket je Stück). Klasse B (Boden ≤ 0,99 × Vergleichspreis < Preis) = 6 CJ-Angebote, keines
mit ausgewiesener Impression → bewusst klein und einmalig; die Messung prüft vor allem, dass nichts schadet.

EINGABE: dropship/_preis_benchmark_merchant_2112.json ({"quelle", "geholt", "rows"}), Zeilen wie der Merchant-Bericht (offerId shopify_ZZ_<produkt>_<variante>,
benchmarkPrice in Micros). Vergleichspreis je Angebot = höchster Wert über de/fr/it (preis_benchmark.benchmarks; vorsichtig = kleinste Senkung).
Das Skript ruft keine Merchant-API; SCHARF verweigert Daten, die älter als MAX_ALTER_TAGE (7) sind.

REGELN je Variante (live aus Shopify gelesen) — die erste zutreffende entscheidet:
  aus     nicht ACTIVE · heute schon von der Preisfehler-/Uhren-Kette bearbeitet · kein Vergleichspreis · Produkt nicht vollständig gelesen
  A ok    Preis ≤ Vergleichspreis
  melden  EK fehlt
  C / D   Boden > ZIEL_FAKTOR (0,99) × Vergleichspreis (C: Boden < Preis, D: Boden ≥ Preis) → nur melden (Plan: keine Klasse C)
  B       Ziel = max(Boden, höchster .90-Preis ≤ 0,99 × Vergleichspreis) (ab_neunzig: nie über den Vergleichspreis aufrunden). Gesenkt nur, wenn
          ALLE Tore offen sind: nicht Fortura · CJ-Ware (cj_sku.familie = «cj», EINE Quelle mit dem Bestellmotor) · kein Tag profil-ch-lager ·
          keine Sperrklasse (Kostüm, heikel/Erotik, Rauchzubehör, Klinge, Tag google-gesperrt*) · kein Streichpreis (Selbstvergleich, PBV) ·
          Preis ≤ ANKER_FAKTOR (3) × Vergleichspreis (sonst gehört der Vergleich vermutlich zu einem anderen Produkt) · Senkung ≥ MIN_SENKUNG (5 %) ·
          Senkung ≤ MAX_SENKUNG (25 %; grösser = Vergleichsprodukt von Hand prüfen, nur melden).
          Invarianten vor jedem Schreiben: Ziel ≥ Boden, Ziel > EK, Ziel endet auf .90, Ziel ≤ 0,99 × Vergleichspreis, Ziel < Preis.
  Boden   = preis_benchmark.boden(EK, Gramm, Mengenrabatt) = max(EK + 8 auf .90, CJ-Formel aus EK, Verlustschutz 15 % Code-Reserve); Tag
          mengenrabatt-a/-b → zusätzlich Boden / 0,9. Dieselbe Quelle wie die Rückholer (mindest_stueckgewinn, preis_verlustschutz) — sonst hebt
          der Tageslauf den Preis wieder an. Fortura-EK + Paketpauschale 2027 (nur für die Klasse; Fortura wird nie gesenkt).
  Wertleiter: Geschwister-Varianten (ohne eigenen Vergleichspreis) eines gesenkten Ankers im selben Produkt mit EK ≤ Anker-EK und höherem Preis
          bekommen das Anker-Ziel — dieselben Tore, Ziel ≥ eigener Boden, Senkung 5–25 %. Sonst kostet dieselbe Ware je nach Ausführung mehr.

SCHREIBEN (nur SCHARF=1): ganze Produkte (Anker + Wertleiter) oder keins, grösste Senkung zuerst; Tagesdeckel DECKEL (20) Varianten je UTC-Tag
(Ledger), PROBE=N begrenzt einen Lauf zusätzlich. Je Produkt: live nachlesen (Preis, EK, Status, Streichpreis seit dem Plan unverändert, sonst das
ganze Produkt auslassen) → Sicherung dropship/google-preis-2112/sicherung_<Lauf>.jsonl (fsync VOR der Mutation) → EIN productVariantsBulkUpdate mit
NUR `price` (compareAtPrice wird nie gesendet) → frisch zurücklesen (geschrieben = Ziel und Streichpreis unverändert, Geschwister unverändert) →
Ledger dropship/google-preis-2112/ledger.tsv. Eimer-Etikette: der gql-Helfer kaufwille_zeile.gql ruft eimer_etikette.nachlauf.
Ein FEHLER bricht den Lauf ab (Exit 2).

AUFRUF
  python3 automation/google_preis_2112.py                      Trockenlauf (Standard) → dropship/google-preis-2112/PLAN.md, schreibt nichts im Shop
  SCHARF=1 PROBE=10 python3 automation/google_preis_2112.py    Probe: höchstens 10 Varianten; danach ohne PROBE der Rest bis zum Tagesdeckel
  python3 automation/google_preis_2112.py --zurueck            Rückweg-Trockenlauf; mit SCHARF=1: Preis aus der ERSTEN Sicherung zurück, nur wo der
                                                               Live-Preis noch dem zuletzt gesetzten Ziel entspricht
  NUR=<Variante|Produkt>,… … --zurueck                         Rückweg nur für diese Varianten-/Produktnummern (Prüfer 21.12.: vorher ging nur
                                                               «alles zurück»); steht eine Nummer in keiner Sicherung → nichts tun, Exit 1
  python3 automation/google_preis_2112.py --pruefen            Wächter (nur lesen): jede gesenkte Variante ≥ Boden (EK live) und ohne Streichpreis;
                                                               Exit 1 = ⚠️, Exit 3 = unklar (kein Shop-Zugang)
  python3 automation/google_preis_2112.py --selbsttest         Regeln + simulierte Läufe gegen einen Attrappen-Shop (kein Netz, Wegwerf-Ordner)
  python3 automation/google_preis_2112.py --mutation           Mutationsprobe: Kopie unter /tmp, je Schutzbedingung ein Mutant, jeder muss den
                                                               Selbsttest rot machen (Gegenprobe: die unveränderte Kopie ist grün)
Kein Eintrag im Aufseher (Plan: keine Dauerautomatik); der Wächter steht in tools/taegliche_pruefungen.py (GOOGLE-PREIS, -TEST, -MUTATION).
"""
import glob, json, math, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(1, os.path.join(REPO, "tools"))

import preis_benchmark as pb      # noqa: E402  Boden (EINE Quelle mit den Rückholern), Merchant-Zeilen, Sperre «heute bearbeitet»
import cj_sku                     # noqa: E402  EINE Quelle für «CJ-Ware?» (Bestellmotor)
import google_sperrliste as gs    # noqa: E402  Kostüm, heikel/Erotik, Rauchzubehör, google-gesperrt-Tag
import klingenregel as kr         # noqa: E402  Klingen (Werbung + Versand)

D = os.path.join(REPO, "dropship")
ORDNER = os.environ.get("ORDNER", os.path.join(D, "google-preis-2112"))
MERCHANT = os.environ.get("MERCHANT", os.path.join(D, "_preis_benchmark_merchant_2112.json"))
MAX_ALTER_TAGE = 7
CH_LAGER_TAG = "profil-ch-lager"
MR_TAGS = ("mengenrabatt-a", "mengenrabatt-b")
WARN = "\u26a0\ufe0f"
STANDARD = {"ziel_faktor": 0.99, "min_senkung": 0.05, "max_senkung": 0.25, "anker_faktor": 3.0, "deckel": 20}
HART = {"ziel_faktor": 1.0, "max_senkung": 0.5, "anker_faktor": 3.0, "deckel": 50}   # Obergrenzen, die keine Umgebung lockern kann


def konf_aus_env(env=None):
    """Schwellen aus der Umgebung, an die harten Grenzen geklemmt (ein Tippfehler wie MAX_SENKUNG=0.9 darf nicht 90 % senken)."""
    env = os.environ if env is None else env
    k = {"ziel_faktor": float(env.get("ZIEL_FAKTOR", STANDARD["ziel_faktor"])), "min_senkung": float(env.get("MIN_SENKUNG", STANDARD["min_senkung"])),
         "max_senkung": float(env.get("MAX_SENKUNG", STANDARD["max_senkung"])), "anker_faktor": float(env.get("ANKER_FAKTOR", STANDARD["anker_faktor"])),
         "deckel": int(env.get("DECKEL", STANDARD["deckel"]))}
    for n, grenze in HART.items():   # K-HART
        k[n] = min(k[n], grenze)
    return k


# ------------------------------------------------------------------ reine Regeln
def ab_neunzig(x):
    """Höchster .90-Preis ≤ x — nie über den Vergleichspreis aufrunden (pb.auf_neunzig rundet auf)."""
    b = math.floor(x) + 0.90
    if b > x + 1e-9:
        b -= 1.0
    return round(b, 2)


def endet_90(x):
    return round(float(x) * 100) % 100 == 90


def ist_fortura(sku):
    return (sku or "").strip().lower().startswith("fortura-")


def sperrklasse(titel, typ="", tags=()):
    f = []
    if gs.ist_kostuem(titel or "", typ or ""):
        f.append("Kostüm")
    if gs.ist_heikel(titel or "", typ or ""):
        f.append("heikel")
    if gs.ist_rauchzubehoer(titel or "", typ or ""):
        f.append("Rauchzubehör")
    if kr.ist_klinge(titel or "") or kr.ist_handklinge(titel or ""):
        f.append("Klinge")
    if gs.tag_gesperrt(list(tags or [])):
        f.append("google-gesperrt")
    return ",".join(f)


def boden_von(v):
    """(Boden, EK für den Boden). Fortura: EK + Paketpauschale 2027; Mengenrabatt-Ware: Boden / 0,9 (pb.boden)."""
    ek = float(v["ek"])
    if ist_fortura(v.get("sku")):
        ek = round(ek + pb.FORTURA_ZUSCHLAG, 2)  # T-ZUSCHLAG
    mr = any(t in MR_TAGS for t in v.get("tags") or [])  # T-MR
    return pb.boden(ek, v.get("gramm"), mr), ek


def tor(v):
    """Grund, warum eine Variante NIE gesenkt wird, oder ''."""
    sku = v.get("sku") or ""
    if ist_fortura(sku):  # T-FORTURA
        return "Fortura-Ware: nur melden (Plan 21.12.: Paketpauschale 2027, CH-Lager)"
    if cj_sku.familie(sku) != "cj":  # T-CJ
        return f"nicht CJ-Ware (SKU «{sku[:24]}»): nur melden"
    if CH_LAGER_TAG in (v.get("tags") or []):  # T-CHLAGER
        return "CH-Lager-Ware (Tag profil-ch-lager): nur melden"
    sk = sperrklasse(v.get("titel"), v.get("typ"), v.get("tags"))
    if sk:  # T-SPERR
        return f"Sperrklasse {sk}: nur melden"
    if v.get("streich"):  # T-STREICH
        return "Streichpreis gesetzt: nie zusammen mit einer Senkung (Selbstvergleich, PBV)"
    return ""


def invarianten(z, b, ek, grenze, p):
    """'' oder der erste Verstoss. Schutz gegen Rechenfehler: eine verletzte Invariante wird nie geschrieben."""
    if z < b - 0.005:  # I-BODEN
        return f"Ziel {z:.2f} < Boden {b:.2f}"
    if z <= ek + 0.005:  # I-EK
        return f"Ziel {z:.2f} ≤ EK {ek:.2f}"
    if not endet_90(z):  # I-90
        return f"Ziel {z:.2f} endet nicht auf .90"
    if z > grenze + 0.005:  # I-GRENZE
        return f"Ziel {z:.2f} > Grenze {grenze:.2f}"
    if z >= p - 0.005:  # I-PREIS
        return f"Ziel {z:.2f} nicht unter dem Preis {p:.2f}"
    return ""


def plane(v, bm, gesperrt=False, k=STANDARD):
    """v = {status, preis, streich, ek, gramm, tags, sku, titel, typ}, bm = Vergleichspreis CHF →
    {aktion: senken|ok|klein|melden|aus, klasse: A|B|C|D|'', grund, boden, ziel, senkung, ek_eff}."""
    e = {"aktion": "ok", "klasse": "", "grund": "", "boden": None, "ziel": None, "senkung": None, "ek_eff": None}
    p = float(v["preis"])
    if v.get("status") != "ACTIVE":  # T-STATUS
        return {**e, "aktion": "aus", "grund": f"Status {v.get('status')}"}
    if gesperrt:  # T-GESPERRT
        return {**e, "aktion": "aus", "grund": "heute schon von der Preisfehler-/Uhren-Kette bearbeitet"}
    if not bm or bm <= 0:
        return {**e, "aktion": "aus", "grund": "kein Vergleichspreis"}
    if p <= bm + 1e-9:  # T-A
        return {**e, "klasse": "A", "grund": f"Preis {p:.2f} ≤ Vergleichspreis {bm:.2f}"}
    if not v.get("ek") or v["ek"] <= 0:
        return {**e, "aktion": "melden", "grund": "EK fehlt"}
    b, ek_eff = boden_von(v)
    grenze = bm * k["ziel_faktor"]
    e.update(boden=b, ek_eff=ek_eff)
    if b > grenze + 1e-9:  # T-CD
        kl = "C" if b < p - 0.005 else "D"
        return {**e, "aktion": "melden", "klasse": kl,
                "grund": f"Klasse {kl}: Boden {b:.2f} > {k['ziel_faktor']:g} × Vergleichspreis ({grenze:.2f}) — nur melden"}
    z = max(b, ab_neunzig(grenze))
    s = (p - z) / p
    e.update(klasse="B", ziel=z, senkung=s)
    sperre = tor(v)
    if sperre:
        return {**e, "aktion": "melden", "grund": sperre}
    if p > k["anker_faktor"] * bm + 1e-9:  # T-ANKER
        return {**e, "aktion": "melden",
                "grund": f"Anker: Preis {p / bm:.1f}× Vergleichspreis > {k['anker_faktor']:g} — Vergleich gehört vermutlich zu einem anderen Produkt"}
    if s < k["min_senkung"] - 1e-9:  # T-MIN
        return {**e, "aktion": "klein", "grund": f"Senkung {s:.1%} < {k['min_senkung']:.0%}"}
    if s > k["max_senkung"] + 1e-9:  # T-MAX
        return {**e, "aktion": "melden", "grund": f"Senkung {s:.0%} > {k['max_senkung']:.0%} — Vergleichsprodukt von Hand prüfen"}
    fehler = invarianten(z, b, float(v["ek"]), grenze, p)  # T-INV
    if fehler:
        return {**e, "aktion": "melden", "grund": "Invariante verletzt: " + fehler}
    return {**e, "aktion": "senken", "grund": f"{p:.2f} → {z:.2f} (Vergleichspreis {bm:.2f}, Boden {b:.2f})"}


def basis(v):
    return {k: v.get(k) for k in ("vnum", "pnum", "vid", "pid", "handle", "titel", "vtitel", "sku", "preis", "ek", "gramm", "tags")}


def wertleiter(plan, live, anker_ledger=None, gesperrt=frozenset(), k=STANDARD, ausschluss=frozenset()):
    """Geschwister (ohne eigenen Plan-Eintrag) gesenkter Anker: EK ≤ Anker-EK und Preis > Anker-Ziel → Anker-Ziel, mit denselben Toren.
    Anker = Plan-Einträge «senken» + noch gesenkte Varianten aus dem eigenen Ledger. `ausschluss` = alle Varianten, die dieses Werkzeug schon
    gesenkt hat (auch von Hand wieder geändert): nie Geschwister. → neue Plan-Einträge (art «wertleiter»)."""
    anker = {}
    for e in plan:
        if e["aktion"] == "senken":
            anker.setdefault(e["pnum"], []).append((e["ziel"], float(e["ek"]), e["bm"], e["vnum"]))
    for vnum, r in (anker_ledger or {}).items():
        anker.setdefault(r["pnum"], []).append((r["neu"], r["ek"], r["bm"], vnum))
    im_plan = {e["vnum"] for e in plan}
    neu = []
    for vnum, v in sorted(live.items()):
        if v["pnum"] not in anker or vnum in im_plan or vnum in (anker_ledger or {}) or not v.get("ek") or v["ek"] <= 0:  # W-IMPLAN
            continue
        if vnum in ausschluss:  # W-AUSSCHLUSS
            continue
        passend = [a for a in anker[v["pnum"]]
                   if v["ek"] <= a[1] + 1e-9  # W-EK
                   and v["preis"] > a[0] + 0.005]  # W-PREIS
        if not passend:
            continue
        z, _ek_a, bm, a_vnum = max(passend)  # W-MAX-ANKER: mehrere Anker → das höchste Ziel (kleinste Senkung)
        p = float(v["preis"])
        b, ek_eff = boden_von(v)
        s = (p - z) / p
        e = {**basis(v), "bm": bm, "art": "wertleiter", "klasse": "W", "anker": a_vnum, "boden": b, "ziel": z, "senkung": s, "ek_eff": ek_eff}
        sperre = tor(v)
        if v.get("status") != "ACTIVE":  # W-STATUS
            e.update(aktion="aus", grund=f"Status {v.get('status')}")
        elif vnum in gesperrt or v["pnum"] in gesperrt:  # W-GESPERRT
            e.update(aktion="aus", grund="heute schon von der Preisfehler-/Uhren-Kette bearbeitet")
        elif sperre:  # W-TOR
            e.update(aktion="melden", grund="Wertleiter: " + sperre)
        elif z < b - 0.005:  # W-BODEN
            e.update(aktion="melden", grund=f"Wertleiter: Anker-Ziel {z:.2f} unter eigenem Boden {b:.2f}")
        elif s < k["min_senkung"] - 1e-9:  # W-MIN
            e.update(aktion="klein", grund=f"Wertleiter: Senkung {s:.1%} < {k['min_senkung']:.0%}")
        elif s > k["max_senkung"] + 1e-9:  # W-MAX
            e.update(aktion="melden", grund=f"Wertleiter: Senkung {s:.0%} > {k['max_senkung']:.0%}")
        elif invarianten(z, b, float(v["ek"]), z, p):
            e.update(aktion="melden", grund="Wertleiter: Invariante verletzt: " + invarianten(z, b, float(v["ek"]), z, p))
        else:
            e.update(aktion="senken", grund=f"Wertleiter: Geschwister {a_vnum} (EK ≥ {v['ek']:.2f}) steht auf {z:.2f}")
        neu.append(e)
    return neu


def auswahl(plan, heute, deckel, probe=None):
    """Ganze Produkte (alle «senken» eines Produkts) in Reihenfolge der grössten Senkung, bis der Rest von Tagesdeckel/PROBE voll ist."""
    rest = max(0, deckel - heute)  # D-DECKEL
    if probe is not None:  # D-PROBE
        rest = min(rest, probe)
    gruppen = {}
    for e in plan:
        if e["aktion"] == "senken":
            gruppen.setdefault(e["pnum"], []).append(e)
    out = []
    for g in sorted(gruppen.values(), key=lambda g: (-max(x["senkung"] for x in g), g[0]["pnum"])):
        if len(out) + len(g) > rest:  # D-GRUPPE
            continue
        out += g
    return out


def mutation_eingabe(paare):
    """NUR id + price — compareAtPrice wird nie gesendet (Streichpreis bleibt, wie er ist)."""
    return [{"id": vid, "price": f"{float(pr):.2f}"} for vid, pr in paare]  # S-NURPREIS


def netto(preis, ek):
    from marge_wahrheit import netto as n
    return n(float(preis), float(ek), 0.0)     # Gratisversand, ohne Rabattcode, heutiger EK


# ------------------------------------------------------------------ Ledger / Dateien
SPALTEN = ("zeit", "lauf", "art", "pnum", "handle", "vnum", "alt", "neu", "ek", "boden", "bm", "status", "grund")


def ledger_lesen(pfad):
    if not os.path.exists(pfad):
        return []
    out = []
    for z in open(pfad, encoding="utf-8"):
        f = z.rstrip("\n").split("\t")
        if len(f) >= len(SPALTEN) - 1 and f[0] != "zeit":
            out.append(dict(zip(SPALTEN, f + [""] * (len(SPALTEN) - len(f)))))
    return out


def ledger_schreiben(pfad, zeilen):
    neu = not os.path.exists(pfad)
    with open(pfad, "a", encoding="utf-8") as f:
        if neu:
            f.write("\t".join(SPALTEN) + "\n")
        for r in zeilen:
            f.write("\t".join(str(r.get(s, "")).replace("\t", " ").replace("\n", " ") for s in SPALTEN) + "\n")
        f.flush()
        os.fsync(f.fileno())


def ledger_aktiv(pfad):
    """{vnum: Zeile} der Varianten, die dieses Werkzeug gesenkt hat und die seither nicht zurückgesetzt wurden (letzte ok-Zeile zählt)."""
    akt = {}
    for r in ledger_lesen(pfad):
        if r["status"] != "ok":
            continue
        if r["art"] in ("benchmark", "wertleiter"):
            akt[r["vnum"]] = {**r, "neu": float(r["neu"]), "alt": float(r["alt"]), "ek": float(r["ek"] or 0), "bm": float(r["bm"] or 0)}
        elif r["art"] == "zurueck":
            akt.pop(r["vnum"], None)
    return akt


def heute_geschrieben(pfad, tag):
    return sum(1 for r in ledger_lesen(pfad) if r["status"] == "ok" and r["art"] in ("benchmark", "wertleiter") and r["zeit"].startswith(tag))  # D-HEUTE


def jetzt_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ Shop (echt) und Attrappe (Selbsttest)
class Shop:
    """Shopify über kaufwille_zeile.gql (Drossel-Geduld + Eimer-Etikette). Liest ganze Produkte (alle Varianten)."""
    Q = ('query($ids:[ID!]!){nodes(ids:$ids){... on Product{id handle title status productType tags variantsCount{count} '
         'variants(first:100){nodes{id title sku price compareAtPrice inventoryItem{unitCost{amount} measurement{weight{value unit}}}}}}}}')

    def __init__(self):
        from kaufwille_zeile import gql
        self.gql = gql

    def lies(self, pnums):
        from preisfehler_varianten import gewicht_gramm
        out = {}
        pnums = sorted({str(p) for p in pnums})
        for i in range(0, len(pnums), 40):
            for p in self.gql(self.Q, {"ids": [f"gid://shopify/Product/{x}" for x in pnums[i:i + 40]]})["nodes"]:
                if not p:
                    continue
                unvoll = (p.get("variantsCount") or {}).get("count", 0) > len(p["variants"]["nodes"])  # SHOP-UNVOLL
                for v in p["variants"]["nodes"]:
                    ii = v.get("inventoryItem") or {}
                    uc = (ii.get("unitCost") or {}).get("amount")
                    out[v["id"].rsplit("/", 1)[-1]] = {
                        "vnum": v["id"].rsplit("/", 1)[-1], "pnum": p["id"].rsplit("/", 1)[-1], "vid": v["id"], "pid": p["id"], "handle": p["handle"],
                        "titel": p["title"], "typ": p.get("productType") or "", "vtitel": v.get("title"), "status": p["status"], "tags": p["tags"],
                        "sku": v.get("sku") or "", "preis": float(v["price"]), "streich": float(v["compareAtPrice"]) if v.get("compareAtPrice") else None,
                        "ek": float(uc) if uc not in (None, "") else None, "gramm": gewicht_gramm((ii.get("measurement") or {}).get("weight")),
                        "unvollstaendig": unvoll}
        return out

    def setze(self, pid, paare):
        r = self.gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){'
                     'productVariants{id price compareAtPrice} userErrors{field message}}}',
                     {"p": pid, "v": mutation_eingabe(paare)})["productVariantsBulkUpdate"]
        if r["userErrors"]:  # SHOP-FEHLER
            raise RuntimeError(str(r["userErrors"])[:300])
        return {x["id"]: float(x["price"]) for x in r["productVariants"]}


class Attrappe:
    """Spielt den Shop für den Selbsttest. setze() prüft, dass die Sicherung VOR der Mutation auf der Platte steht."""

    def __init__(self, varianten, ordner=None):
        self.v = {k: dict(x) for k, x in varianten.items()}
        self.ordner = ordner
        self.mutationen = []
        self.falscher_preis = {}      # vnum → Preis, den die Mutation «schreibt» (stiller Fehlschlag, Antwort sagt es)
        self.rueck_anders = {}        # vnum → Preis, der danach im Shop steht, obwohl die Antwort das Ziel meldet
        self.streich_nachher = {}     # vnum → Streichpreis, der nach der Mutation gesetzt ist
        self.geschwister_mit = {}     # vnum → (Geschwister-vnum, Preis): Fehler, der ein Geschwister mitändert
        self.setze_fehler = set()     # pid, deren Mutation scheitert (userErrors)
        self.lese_fehler = False

    def lies(self, pnums):
        if self.lese_fehler:
            raise RuntimeError("Attrappe: Netz weg")
        s = {str(p) for p in pnums}
        return {k: dict(x) for k, x in self.v.items() if x["pnum"] in s}

    def setze(self, pid, paare):
        if self.ordner is not None:
            inhalt = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(self.ordner, "sicherung_*.jsonl")))
            for vid, _ in paare:
                if f'"{vid}"' not in inhalt:
                    raise AssertionError("Mutation ohne Sicherung")
        if pid in self.setze_fehler:
            raise RuntimeError("Attrappe: userErrors")
        self.mutationen.append((pid, mutation_eingabe(paare)))
        out = {}
        for vid, pr in paare:
            vnum = vid.rsplit("/", 1)[-1]
            self.v[vnum]["preis"] = self.falscher_preis.get(vnum, round(float(pr), 2))
            out[vid] = self.v[vnum]["preis"]
            if vnum in self.rueck_anders:
                self.v[vnum]["preis"] = self.rueck_anders[vnum]
            if vnum in self.streich_nachher:
                self.v[vnum]["streich"] = self.streich_nachher[vnum]
            if vnum in self.geschwister_mit:
                g, gp = self.geschwister_mit[vnum]
                self.v[g]["preis"] = gp
        return out


# ------------------------------------------------------------------ Lauf
def merchant_laden(pfad):
    d = json.load(open(pfad, encoding="utf-8"))
    rows = d["rows"] if isinstance(d, dict) else d
    geholt = (d.get("geholt") if isinstance(d, dict) else None) or max((r.get("_geholt") or "" for r in rows), default="")
    quelle = d.get("quelle", "") if isinstance(d, dict) else ""
    return rows, geholt, quelle


def planen(shop, rows, ordner, gesperrt=None, k=STANDARD):
    """→ (plan, live). Liest alle Produkte mit Vergleichspreis live; Wertleiter aus Plan + eigenem Ledger."""
    bms = pb.benchmarks(rows)
    live = shop.lies({p for p, _ in bms})
    gesperrt = pb.heute_gesperrt() if gesperrt is None else gesperrt  # P-SPERRE: echter Lauf (None) fragt die Tagessperre der Preisfehler-/Uhren-Kette
    led_alle = ledger_aktiv(os.path.join(ordner, "ledger.tsv"))
    led_anker = {x: r for x, r in led_alle.items() if x in live and abs(live[x]["preis"] - r["neu"]) < 0.005}   # nur Anker, die noch auf unserem Ziel stehen
    plan = []
    for (pnum, vnum), b in sorted(bms.items()):
        v = live.get(vnum)
        if not v or v["pnum"] != pnum:
            plan.append({"vnum": vnum, "pnum": pnum, "titel": b["titel"], "preis": b["preis_mc"], "bm": b["bm"], "art": "benchmark", "aktion": "aus",
                         "klasse": "", "grund": "Variante gibt es nicht mehr", "boden": None, "ziel": None, "senkung": None, "ek": None, "sku": ""})
            continue
        if v.get("unvollstaendig"):  # P-UNVOLL
            plan.append({**basis(v), "bm": b["bm"], "art": "benchmark", "aktion": "aus", "klasse": "", "grund": "Produkt > 100 Varianten, nicht vollständig gelesen",
                         "boden": None, "ziel": None, "senkung": None})
            continue
        if vnum in led_alle and vnum not in led_anker:  # P-HAND
            plan.append({**basis(v), "bm": b["bm"], "art": "benchmark", "aktion": "aus", "klasse": "",
                         "grund": f"seit unserer Senkung auf {led_alle[vnum]['neu']:.2f} anders gesetzt — nicht erneut senken", "boden": None, "ziel": None, "senkung": None})
            continue
        e = plane(v, b["bm"], vnum in gesperrt or pnum in gesperrt, k)
        plan.append({**basis(v), "bm": b["bm"], "art": "benchmark", **e})
    plan += wertleiter(plan, {x: v for x, v in live.items() if not v.get("unvollstaendig")}, led_anker, gesperrt, k, ausschluss=set(led_alle))
    return plan, live


def frisch_grund(e, v):
    """'' wenn die Variante seit dem Plan unverändert ist (Preis, EK, Status, Streichpreis), sonst der Grund."""
    if not v:
        return f"{e['vnum']}: nicht mehr lesbar"
    if v.get("status") != "ACTIVE":  # S-F-STATUS
        return f"{e['vnum']}: Status {v.get('status')}"
    if abs(float(v["preis"]) - float(e["preis"])) >= 0.005:  # S-FRISCH
        return f"{e['vnum']}: Preis seit dem Plan geändert ({e['preis']:.2f} → {v['preis']:.2f})"
    if v.get("streich"):  # S-F-STREICH
        return f"{e['vnum']}: Streichpreis seit dem Plan gesetzt"
    if abs(float(v.get("ek") or 0) - float(e.get("ek") or 0)) >= 0.005:  # S-F-EK
        return f"{e['vnum']}: EK seit dem Plan geändert"
    return ""


def schreiben(wahl, shop, ordner, lauf, jetzt):
    """Schreibt die Auswahl je Produkt (alles oder nichts), Sicherung VOR der Mutation, Rücklesen danach, Ledger. → (ergebnisse, geschwister_fehler)."""
    os.makedirs(ordner, exist_ok=True)
    sich, led = os.path.join(ordner, f"sicherung_{lauf}.jsonl"), os.path.join(ordner, "ledger.tsv")
    gruppen = {}
    for e in wahl:
        gruppen.setdefault(e["pnum"], []).append(e)
    vorher = shop.lies(list(gruppen)) if gruppen else {}
    erg, abbruch, geschrieben_p = [], "", set()
    for pnum, es in gruppen.items():
        if abbruch:  # S-ABBRUCH
            erg += [[e, "nicht versucht", abbruch] for e in es]
            continue
        gruende = [g for g in (frisch_grund(e, vorher.get(e["vnum"])) for e in es) if g]
        if gruende:
            erg += [[e, "übersprungen", "; ".join(gruende)[:200]] for e in es]
            continue
        with open(sich, "a", encoding="utf-8") as f:  # S-SICHERUNG
            for e in es:
                v = vorher[e["vnum"]]
                f.write(json.dumps({"lauf": lauf, "produkt": v["pid"], "variante": v["vid"], "handle": v["handle"], "titel": v["titel"], "vtitel": v.get("vtitel"),
                                    "preis_vorher": v["preis"], "streich_vorher": v["streich"], "ziel": e["ziel"], "ek": v["ek"], "boden": e["boden"],
                                    "bm": e["bm"], "art": e["art"], "gesichert": jetzt}, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        try:
            antwort = shop.setze(vorher[es[0]["vnum"]]["pid"], [(vorher[e["vnum"]]["vid"], e["ziel"]) for e in es])
        except Exception as x:
            abbruch = f"Mutation fehlgeschlagen: {type(x).__name__}: {x}"[:200]
            erg += [[e, "FEHLER", abbruch] for e in es]
            continue
        geschrieben_p.add(pnum)
        for e in es:
            ok = abs(float(antwort.get(vorher[e["vnum"]]["vid"], -1)) - e["ziel"]) < 0.005
            erg.append([e, "ok" if ok else "FEHLER", "" if ok else f"Mutationsantwort {antwort.get(vorher[e['vnum']]['vid'])}"])
            if not ok:
                abbruch = "Mutationsantwort ≠ Ziel"
    nach = shop.lies(list(geschrieben_p)) if geschrieben_p else {}
    for r in erg:
        e, st = r[0], r[1]
        if st != "ok":
            continue
        v = nach.get(e["vnum"])
        if not v or abs(v["preis"] - e["ziel"]) >= 0.005:  # S-RUECK
            r[1], r[2] = "FEHLER", f"Rücklesen {v and v['preis']} ≠ Ziel {e['ziel']:.2f}"
        elif (v.get("streich") or None) != (vorher[e["vnum"]].get("streich") or None):  # S-RUECK-STREICH
            r[1], r[2] = "FEHLER", "Rücklesen: Streichpreis verändert"
    gezielt = {e["vnum"] for e in wahl}
    geschwister_fehler = sorted(x for x, v in nach.items()
                                if x not in gezielt and x in vorher and abs(v["preis"] - vorher[x]["preis"]) >= 0.005)  # S-GESCHW
    zeilen = [{"zeit": jetzt, "lauf": lauf, "art": e["art"], "pnum": e["pnum"], "handle": e.get("handle", ""), "vnum": e["vnum"],
               "alt": f"{float(e['preis']):.2f}", "neu": f"{e['ziel']:.2f}", "ek": f"{float(e['ek']):.2f}", "boden": f"{e['boden']:.2f}",
               "bm": f"{e['bm']:.2f}", "status": st, "grund": g} for e, st, g in erg]
    zeilen += [{"zeit": jetzt, "lauf": lauf, "art": "geschwister", "pnum": nach[x]["pnum"], "handle": nach[x]["handle"], "vnum": x,
                "alt": f"{vorher[x]['preis']:.2f}", "neu": f"{nach[x]['preis']:.2f}", "status": "FEHLER", "grund": "Geschwister mitverändert"}
               for x in geschwister_fehler]
    if zeilen:
        ledger_schreiben(led, zeilen)
    return erg, geschwister_fehler


def plan_bericht(pfad, plan, quelle, stand, ergebnis=None, k=STANDARD):
    from collections import Counter
    sen = sorted([e for e in plan if e["aktion"] == "senken"], key=lambda e: (-e["senkung"], e["pnum"]))
    kl = Counter(e["klasse"] or "–" for e in plan if e["art"] == "benchmark")
    ak = Counter(e["aktion"] for e in plan)
    dmarge = sum(netto(e["ziel"], e["ek"]) - netto(e["preis"], e["ek"]) for e in sen)
    L = ["# Google-Vergleichspreis 21.12.2026 — Plan (automatisch, `automation/google_preis_2112.py`)", "",
         f"Stand {stand}. Quelle: {quelle or MERCHANT}. Schwellen: Ziel ≤ {k['ziel_faktor']:g} × Vergleichspreis, Senkung {k['min_senkung']:.0%}–"
         f"{k['max_senkung']:.0%}, Anker ≤ {k['anker_faktor']:g} ×, Deckel {k['deckel']}/Tag. Nur CJ-Ware; Fortura, CH-Lager, Sperrklassen, Streichpreise nie.", "",
         f"- Angebote mit Vergleichspreis: **{sum(kl.values())}** · Klassen " + ", ".join(f"{a} {n}" for a, n in sorted(kl.items())) + ".",
         "- Plan: " + ", ".join(f"{a} {n}" for a, n in sorted(ak.items())) + ".",
         f"- Zu senken: **{len(sen)}** Varianten in {len({e['pnum'] for e in sen})} Produkten (davon Wertleiter {sum(1 for e in sen if e['art'] == 'wertleiter')}), "
         f"Preise zusammen CHF {sum(e['ziel'] - float(e['preis']) for e in sen):.2f}, Nettomarge je verkauftes Stück zusammen CHF {dmarge:+.2f} "
         "(Gratisversand, ohne Code, heutiger EK).", ""]
    if ergebnis is not None:
        erg, gf = ergebnis
        c = Counter(st for _, st, _ in erg)
        L += [f"**Scharf {stand}:** " + ", ".join(f"{a} {n}" for a, n in sorted(c.items())) + (f", Geschwister verändert {len(gf)}" if gf else "")
              + ". Sicherung `dropship/google-preis-2112/sicherung_*.jsonl`, Ledger `dropship/google-preis-2112/ledger.tsv`, Rückweg "
              "`SCHARF=1 python3 automation/google_preis_2112.py --zurueck`.", ""]
    akt = ledger_aktiv(os.path.join(os.path.dirname(pfad), "ledger.tsv"))
    if akt:
        L += [f"## Bereits gesenkt (Ledger, nicht zurückgesetzt): {len(akt)} Varianten, Preise zusammen CHF "
              f"{sum(r['neu'] - r['alt'] for r in akt.values()):.2f}", "",
              "| Zeit | Produkt | Variante | Art | alt | neu | EK | Boden | Vergleich |", "|---|---|---|---|---|---|---|---|---|"]
        for vnum, r in sorted(akt.items(), key=lambda x: (x[1]["zeit"], x[1]["handle"])):
            L.append(f"| {r['zeit']} | {r['handle']} | {vnum} | {r['art']} | {r['alt']:.2f} | {r['neu']:.2f} | {r['ek']:.2f} | {r['boden']} | {r['bm']:.2f} |")
        L.append("")
    L += ["## Senken (offen)", "", "| Produkt | Variante | Art | Preis | EK | Boden | Vergleich | Ziel | Senkung | Netto/Stück |", "|---|---|---|---|---|---|---|---|---|---|"]
    for e in sen:
        L.append(f"| [{(e['titel'] or '')[:55].replace('|', '/')}](https://luxestyle.ch/products/{e['handle']}) | {(e.get('vtitel') or '')[:20]} | {e['art']} | "
                 f"{float(e['preis']):.2f} | {float(e['ek']):.2f} | {e['boden']:.2f} | {e['bm']:.2f} | {e['ziel']:.2f} | −{e['senkung']:.1%} | "
                 f"{netto(e['preis'], e['ek']):.2f} → {netto(e['ziel'], e['ek']):.2f} |")
    teile = [("Klasse B, aber gesperrt/gemeldet", lambda e: e["klasse"] in ("B", "W") and e["aktion"] in ("melden", "klein")),
             ("Klasse C (Boden über 0,99 × Vergleichspreis, unter dem Preis) — nur gemeldet", lambda e: e["klasse"] == "C"),
             ("Ausgelassen", lambda e: e["aktion"] == "aus")]
    for titel, f in teile:
        z = sorted([e for e in plan if f(e)], key=lambda e: -(float(e["preis"] or 0) / (e["bm"] or 1)))
        L += ["", f"## {titel} ({len(z)})", "", "| Produkt | SKU | Preis | EK | Boden | Vergleich | Grund |", "|---|---|---|---|---|---|---|"]
        for e in z[:60]:
            L.append(f"| {(e['titel'] or '')[:55].replace('|', '/')} | {(e.get('sku') or '')[:14]} | {float(e['preis'] or 0):.2f} | "
                     f"{e['ek'] if e.get('ek') is not None else '—'} | {'%.2f' % e['boden'] if e.get('boden') else '—'} | {e['bm']:.2f} | {e['grund']} |")
        if len(z) > 60:
            L.append(f"| … {len(z) - 60} weitere | | | | | | |")
    nd = sum(1 for e in plan if e["klasse"] == "D")
    L += ["", f"Klasse D (Boden ≥ Preis, schon zum Boden über dem Vergleichspreis): {nd} Angebote, davon Fortura "
          f"{sum(1 for e in plan if e['klasse'] == 'D' and ist_fortura(e.get('sku')))} — nur gezählt.", ""]
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    open(pfad, "w", encoding="utf-8").write("\n".join(L) + "\n")
    return sen


def lauf(shop, merchant, ordner, scharf=False, probe=None, k=None, gesperrt=None, jetzt=None, heute=None):
    """Trockenlauf/Scharf. Exit-Code: 0 ok, 2 Fehler beim Schreiben, 4 Daten zu alt für SCHARF."""
    k = k or konf_aus_env()
    jetzt = jetzt or jetzt_utc()
    heute = heute or jetzt[:10]
    rows, geholt, quelle = merchant_laden(merchant)
    if scharf:
        try:
            alter = (datetime.strptime(heute, "%Y-%m-%d") - datetime.strptime(geholt[:10], "%Y-%m-%d")).days
        except ValueError:
            alter = 10 ** 6
        if alter > MAX_ALTER_TAGE:  # D-ALTER
            print(f"{WARN} GOOGLE-PREIS: Vergleichspreise vom {geholt or '?'} sind {alter} Tage alt (> {MAX_ALTER_TAGE}) — SCHARF verweigert, erst neu holen")
            return 4
    plan, _live = planen(shop, rows, ordner, gesperrt, k)
    led = os.path.join(ordner, "ledger.tsv")
    berichtpfad = os.path.join(ordner, "PLAN.md")
    sen = plan_bericht(berichtpfad, plan, quelle, jetzt, None, k)
    from collections import Counter
    print(f"Angebote {sum(1 for e in plan if e['art'] == 'benchmark')} · Klassen "
          + " ".join(f"{a}={n}" for a, n in sorted(Counter(e['klasse'] or '–' for e in plan if e['art'] == 'benchmark').items()))
          + f" · senken {len(sen)} (Wertleiter {sum(1 for e in sen if e['art'] == 'wertleiter')}) → {berichtpfad}")
    for e in sen:
        print(f"  senken {e['handle']} {e.get('vtitel') or ''} [{e['art']}] {float(e['preis']):.2f} → {e['ziel']:.2f} (Vergleich {e['bm']:.2f}, Boden {e['boden']:.2f})")
    if not scharf:  # L-TROCKEN
        return 0
    schon = heute_geschrieben(led, heute)
    wahl = auswahl(plan, schon, k["deckel"], probe)
    print(f"Deckel {k['deckel']}/Tag, heute schon {schon}, PROBE {probe} → Auswahl {len(wahl)} Varianten")
    lauf_id = jetzt.replace("-", "").replace(":", "")
    erg, gf = schreiben(wahl, shop, ordner, lauf_id, jetzt)
    plan_bericht(berichtpfad, plan, quelle, jetzt, (erg, gf), k)
    for e, st, g in erg:
        print(f"  {st:14} {e['handle']} {e.get('vtitel') or ''} → {e['ziel']:.2f} {g}")
    fehler = sum(1 for _, st, _ in erg if st == "FEHLER") + len(gf)
    print(f"geschrieben ok {sum(1 for _, st, _ in erg if st == 'ok')}, übersprungen {sum(1 for _, st, _ in erg if st == 'übersprungen')}, FEHLER {fehler}")
    return 2 if fehler else 0


def nur_aus_env(env=None):
    """NUR=«1061, 102,» → {"1061", "102"}; leer/fehlend → None (= alle)."""
    env = os.environ if env is None else env
    s = {x.strip() for x in (env.get("NUR") or "").split(",") if x.strip()}
    return s or None  # NUR-ENV


def zurueck(shop, ordner, scharf=False, jetzt=None, nur=None):
    """Rückweg: Preis aus der ERSTEN Sicherung je Variante, nur wo der Live-Preis noch dem ZULETZT gesetzten Ziel entspricht.
    `nur` = Varianten- oder Produktnummern: nur diese (Teil-Rückweg); eine Nummer ohne Sicherung → nichts tun, Exit 1 (Tippfehler ≠ «alles»)."""
    jetzt = jetzt or jetzt_utc()
    erst, letzt = {}, {}
    for pfad in sorted(glob.glob(os.path.join(ordner, "sicherung_*.jsonl"))):
        for z in open(pfad, encoding="utf-8"):
            if z.strip():
                o = json.loads(z)
                erst.setdefault(o["variante"], o)  # Z-ERST
                letzt[o["variante"]] = o  # Z-LETZT
    if not erst:
        print("GOOGLE-PREIS --zurueck: keine Sicherung")
        return 0
    if nur:  # Z-NUR
        nur = {str(x).strip() for x in nur if str(x).strip()}
        bekannt = {o["variante"].rsplit("/", 1)[-1] for o in erst.values()} | {o["produkt"].rsplit("/", 1)[-1] for o in erst.values()}
        fremd = sorted(nur - bekannt)
        if fremd:  # Z-NUR-FREMD
            print(f"{WARN} GOOGLE-PREIS --zurueck: NUR nennt Nummern ohne Sicherung: {', '.join(fremd)} — nichts geändert")
            return 1
        erst = {vid: o for vid, o in erst.items() if vid.rsplit("/", 1)[-1] in nur or o["produkt"].rsplit("/", 1)[-1] in nur}
    live = shop.lies({o["produkt"].rsplit("/", 1)[-1] for o in erst.values()})
    nach_p, liste = {}, []
    for vid, o in erst.items():
        v, z = live.get(vid.rsplit("/", 1)[-1]), float(letzt[vid]["ziel"])
        if not v:
            print(f"  übersprungen (nicht mehr lesbar): {o['handle']}")
            continue
        if abs(v["preis"] - z) > 0.005:  # Z-LIVE
            print(f"  übersprungen (Preis seither geändert {v['preis']:.2f} ≠ {z:.2f}): {o['handle']} {o.get('vtitel') or ''}")
            continue
        if abs(float(o["preis_vorher"]) - v["preis"]) < 0.005:
            continue
        nach_p.setdefault(o["produkt"], []).append((vid, float(o["preis_vorher"])))
        liste.append((o, v))
    print(f"Rückweg: {len(liste)} Varianten in {len(nach_p)} Produkten" + ("" if scharf else " (Trockenlauf)"))
    for o, v in liste:
        print(f"  {o['handle']} {o.get('vtitel') or ''}: {v['preis']:.2f} → {float(o['preis_vorher']):.2f}")
    if not scharf or not liste:
        return 0
    for pid, paare in nach_p.items():
        shop.setze(pid, paare)
    rueck = shop.lies({pid.rsplit("/", 1)[-1] for pid in nach_p})
    zeilen, fehler = [], 0
    for o, v in liste:
        n = rueck.get(v["vnum"])
        ok = bool(n) and abs(n["preis"] - float(o["preis_vorher"])) < 0.005  # Z-RUECK
        fehler += 0 if ok else 1
        zeilen.append({"zeit": jetzt, "lauf": "zurueck-" + jetzt.replace("-", "").replace(":", ""), "art": "zurueck", "pnum": v["pnum"], "handle": o["handle"],
                       "vnum": v["vnum"], "alt": f"{v['preis']:.2f}", "neu": f"{float(o['preis_vorher']):.2f}",
                       **{s: (f"{float(o[s]):.2f}" if o.get(s) else "") for s in ("ek", "boden", "bm")},   # wie die Senkungszeilen (Prüfer 21.12.: vorher «32.9»/«34.93874»)
                       "status": "ok" if ok else "FEHLER", "grund": "" if ok else f"Rücklesen {n and n['preis']}"})
    ledger_schreiben(os.path.join(ordner, "ledger.tsv"), zeilen)
    print(f"zurückgesetzt {len(liste) - fehler}, FEHLER {fehler}")
    return 2 if fehler else 0


def pruefen(shop, ordner):
    """Wächter (nur lesen). Exit 0 ok, 1 ⚠️ (unter Boden / Streichpreis), 3 unklar."""
    akt = ledger_aktiv(os.path.join(ordner, "ledger.tsv"))
    if not akt:
        print("GOOGLE-PREIS: ok · noch keine gesenkte Variante im Ledger")
        return 0
    try:  # P-UNKLAR
        live = shop.lies({r["pnum"] for r in akt.values()})
    except Exception as x:
        print(f"{WARN} GOOGLE-PREIS: unklar ({type(x).__name__}: {str(x)[:120]})")
        return 3
    unter, streich, anders, weg, ohne_ek = [], [], 0, 0, 0
    for vnum, r in akt.items():
        v = live.get(vnum)
        if not v or v.get("status") != "ACTIVE":
            weg += 1
            continue
        if not v.get("ek"):
            ohne_ek += 1
            continue
        b, _ = boden_von(v)
        if v["preis"] < b - 0.005:  # P-BODEN
            unter.append(f"{r['handle']} {v['preis']:.2f}<{b:.2f}")
        if v.get("streich"):  # P-STREICH
            streich.append(f"{r['handle']} Streichpreis {v['streich']:.2f}")
        if abs(v["preis"] - r["neu"]) >= 0.005:
            anders += 1
    np = len({r["pnum"] for r in akt.values()})
    if unter or streich:
        teile = ([f"{len(unter)} unter Boden: " + "; ".join(unter[:4])] if unter else []) + ([f"{len(streich)} mit Streichpreis: " + "; ".join(streich[:4])] if streich else [])
        print(f"{WARN} GOOGLE-PREIS: " + " · ".join(teile) + " → dropship/GOOGLE-PREIS-2112.md")
        return 1
    print(f"GOOGLE-PREIS: ok · {len(akt)} gesenkte Varianten in {np} Produkten, alle ≥ Boden, kein Streichpreis · seither anders {anders}"
          + (f" · weg/inaktiv {weg}" if weg else "") + (f" · ohne EK {ohne_ek}" if ohne_ek else ""))
    return 0


# ------------------------------------------------------------------ Selbsttest
def _v(**w):
    v = {"status": "ACTIVE", "preis": 70.90, "streich": None, "ek": 37.52, "gramm": 1520, "tags": [], "sku": "CJMY179044403CX",
         "titel": "Whac-a-mole Holzspielzeug für Katzen", "typ": "Haustierbedarf"}
    v.update(w)
    return v


def _attrappen_shop():
    """9 Produkte nach der Messung 21.12. (Zahlen echt, IDs erfunden) + die Merchant-Zeilen dazu."""
    def var(pnum, vnum, preis, ek, g, sku, titel, vtitel="Default Title", streich=None, tags=(), status="ACTIVE"):
        return vnum, {"vnum": vnum, "pnum": pnum, "vid": f"gid://shopify/ProductVariant/{vnum}", "pid": f"gid://shopify/Product/{pnum}", "handle": f"h-{pnum}",
                      "titel": titel, "typ": "", "vtitel": vtitel, "status": status, "tags": list(tags), "sku": sku, "preis": preis, "streich": streich,
                      "ek": ek, "gramm": g, "unvollstaendig": False}
    vs = dict([
        var("101", "1011", 70.90, 37.52, 1520, "CJMY179044403CX", "Whac-a-mole Holzspielzeug für Katzen", "8 Löcher"),
        var("101", "1012", 49.90, 32.22, 1230, "CJMY179044401AZ", "Whac-a-mole Holzspielzeug für Katzen", "Mausstil"),
        var("101", "1013", 49.90, 32.22, 1230, "CJMY179044402BY", "Whac-a-mole Holzspielzeug für Katzen", "Puppenstil"),
        var("102", "1021", 51.90, 33.11, 214, "CJZBNSSY02927-GP0091A", "BOBO BIRD Holz-Quarzuhr", "Modell 1"),
        var("102", "1022", 51.90, 33.11, 214, "CJZBNSSY02927-GP0092A", "BOBO BIRD Holz-Quarzuhr", "Modell 2"),
        var("102", "1023", 51.90, 33.11, 214, "CJZBNSSY02927-GP0093A", "BOBO BIRD Holz-Quarzuhr", "Modell 3"),
        var("103", "1031", 72.90, 50.43, 380, "CJYX123548201AZ", "GameSir X2 Type-C Bluetooth Gamepad", "Bluetooth-Version"),
        var("103", "1032", 88.90, 64.26, 380, "CJYX123548202BY", "GameSir X2 Type-C Bluetooth Gamepad", "USB-C"),
        var("104", "1041", 99.90, 52.66, 284, "CJYD234406302BY", "Kabelloser Glättungskamm", "Bonbonrosa"),
        var("104", "1042", 99.90, 52.66, 284, "CJYD234406303CX", "Kabelloser Glättungskamm", "Klassisch Schwarz"),
        var("105", "1051", 98.00, 63.78, None, "fortura-4013", "Plüsch Husky mit Geschirr 62 cm", tags=["profil-ch-lager"]),
        var("106", "1061", 41.90, 24.48, 240, "CJYD238603402BY", "ToolkitRC C4 UAV LiPo Balance-Ladegerät"),
        var("107", "1071", 25.90, 12.70, 250, "CJJJCWGY03012-Pink", "Strassbesetztes Haustier-Geschirr", "Rosa"),
        var("108", "1081", 59.90, 20.00, 200, "CJLS291603531EV", "Lampe mit Streichpreis", streich=79.90),
    ])

    def row(pnum, vnum, bm, preis, sprache="de"):
        return {"id": f"{sprache}~CHF_1~shopify_ZZ_{pnum}_{vnum}", "offerId": f"shopify_ZZ_{pnum}_{vnum}", "title": "t",
                "price": {"amountMicros": str(int(round(preis * 1e6)))}, "benchmarkPrice": {"amountMicros": str(int(round(bm * 1e6)))}}
    rows = [row("101", "1011", 56.484189, 70.90), row("102", "1023", 47.033387, 51.90), row("102", "1023", 46.0, 51.90, "fr"),
            row("103", "1031", 68.477882, 72.90), row("104", "1042", 70.839395, 99.90), row("105", "1051", 87.217507, 98.00),
            row("106", "1061", 34.93874, 41.90), row("107", "1071", 25.55375, 25.90), row("108", "1081", 50.0, 59.90), row("109", "9999", 20.0, 30.0)]
    return vs, rows


def selbsttest():
    import contextlib, io
    fehler, n = [], [0]

    def t(name, ok):
        n[0] += 1
        if not ok:
            fehler.append(name)
        print(("OK   " if ok else "FEHL ") + name)

    def leise(f, *a, **kw):
        with contextlib.redirect_stdout(io.StringIO()):
            return f(*a, **kw)
    K = dict(STANDARD)
    wegwerf = tempfile.TemporaryDirectory(prefix="gp_st_")    # für die Plan-Läufe ohne eigenen Ordner; wird am Ende entfernt
    # .90-Rundung nach unten
    t("ab_neunzig 70.13 → 69.90", ab_neunzig(70.13) == 69.90)
    t("ab_neunzig 25.29 → 24.90", ab_neunzig(25.29) == 24.90)
    t("ab_neunzig 25.90 → 25.90 (Grenzwert bleibt)", ab_neunzig(25.90) == 25.90)
    t("ab_neunzig 10.00 → 9.90", ab_neunzig(10.00) == 9.90)
    t("ab_neunzig nie über x (2.00…99.99)", all(ab_neunzig(x / 100) <= x / 100 + 1e-9 and endet_90(ab_neunzig(x / 100)) for x in range(200, 10000, 7)))
    t("endet_90: 69.90 ja, 69.95/70.00 nein", endet_90(69.90) and not endet_90(69.95) and not endet_90(70.0))
    # Klasse B: die vier Senkungen der Messung 21.12. (Ziel = höchster .90-Preis ≤ 0.99 × Vergleichspreis, nie unter dem Boden)
    for name, v, bm, ziel in (("Whac-a-mole 8 Löcher", _v(), 56.484189, 55.90),
                              ("ToolkitRC C4", _v(preis=41.90, ek=24.48, gramm=240, sku="CJYD238603402BY", titel="ToolkitRC C4 Ladegerät"), 34.93874, 33.90),
                              ("BOBO BIRD Modell 3", _v(preis=51.90, ek=33.11, gramm=214, sku="CJZBNSSY02927-GP0093A", titel="BOBO BIRD Holz-Quarzuhr"), 47.033387, 45.90),
                              ("GameSir X2", _v(preis=72.90, ek=50.43, gramm=380, sku="CJYX123548201AZ", titel="GameSir X2 Gamepad"), 68.477882, 66.90)):
        e = plane(v, bm, k=K)
        t(f"B senken {name} → {ziel:.2f}", e["aktion"] == "senken" and e["klasse"] == "B" and e["ziel"] == ziel)
        t(f"B {name}: Ziel ≥ Boden (pb.boden), > EK + 8, ≤ 0.99 × Vergleich",
          e["ziel"] >= pb.boden(v["ek"], v["gramm"]) and e["ziel"] >= v["ek"] + 8 and e["ziel"] <= 0.99 * bm + 1e-9)
    w = plane(_v(preis=99.90, ek=52.66, gramm=284, sku="CJYD234406303CX", titel="Kabelloser Glättungskamm"), 70.839395, k=K)
    t("MAX: Glättungskamm −30 % → nur melden («Senkung … >»)", w["aktion"] == "melden" and w["grund"].startswith("Senkung") and w["ziel"] == 69.90)
    w = plane(_v(preis=25.90, ek=12.70, gramm=250, sku="CJJJCWGY03012-Pink", titel="Haustier-Geschirr"), 25.55375, k=K)
    t("MIN: Haustier-Geschirr −3.9 % → klein", w["aktion"] == "klein" and w["ziel"] == 24.90)
    t("A: Preis ≤ Vergleichspreis → ok", plane(_v(preis=14.90), 16.97, k=K)["klasse"] == "A" and plane(_v(preis=14.90), 16.97, k=K)["aktion"] == "ok")
    w = plane(_v(preis=64.90, ek=40.0, gramm=300), 48.23, k=K)
    t("Klasse C: Boden > 0.99 × Vergleich, < Preis → melden «Klasse C»", w["aktion"] == "melden" and w["klasse"] == "C" and w["grund"].startswith("Klasse C"))
    w = plane(_v(preis=24.90, ek=16.21, gramm=300), 8.52, k=K)
    t("Klasse D: Boden ≥ Preis → melden «Klasse D»", w["aktion"] == "melden" and w["klasse"] == "D" and w["grund"].startswith("Klasse D"))
    t("Status DRAFT → aus", plane(_v(status="DRAFT"), 56.48, k=K)["aktion"] == "aus")
    t("heute bearbeitet → aus", plane(_v(), 56.48, gesperrt=True, k=K)["aktion"] == "aus")
    t("kein Vergleichspreis → aus", plane(_v(), 0, k=K)["aktion"] == "aus")
    t("EK fehlt → melden", plane(_v(ek=None), 56.48, k=K)["grund"] == "EK fehlt")
    # Tore — jedes entscheidet in seinem Fall allein (die Eingabe wäre sonst «senken»)
    t("Tor Fortura (sonst Klasse B) → «Fortura»", plane(_v(sku="fortura-4013", ek=30.0), 56.484189, k=K)["grund"].startswith("Fortura"))
    t("Tor CJ: Printful-SKU → «nicht CJ»", plane(_v(sku="5599797_4012"), 56.484189, k=K)["grund"].startswith("nicht CJ"))
    t("Tor CJ: leere SKU → «nicht CJ»", plane(_v(sku=""), 56.484189, k=K)["grund"].startswith("nicht CJ"))
    t("Tor CJ: «CJ-<pid>» ist CJ-Ware → senken", plane(_v(sku="CJ-1758012345678901234"), 56.484189, k=K)["aktion"] == "senken")
    t("Tor CH-Lager (CJ-SKU + Tag) → «CH-Lager»", plane(_v(tags=["profil-ch-lager"]), 56.484189, k=K)["grund"].startswith("CH-Lager"))
    t("Tor Sperrklasse Kostüm → «Sperrklasse»", plane(_v(titel="Polizei Kostüm Herren"), 56.484189, k=K)["grund"].startswith("Sperrklasse"))
    t("Tor Sperrklasse Rauchzubehör (Kräutermühle) → «Sperrklasse … Rauchzubehör»",
      plane(_v(titel="Vierteilige Kräutermühle aus Aluminium"), 56.484189, k=K)["grund"].startswith("Sperrklasse") and "Rauchzubehör" in sperrklasse("Vierteilige Kräutermühle aus Aluminium"))
    t("Tor Sperrklasse Klinge → «Sperrklasse»", plane(_v(titel="Küchenmesser Set 5 Stück"), 56.484189, k=K)["grund"].startswith("Sperrklasse"))
    t("Tor Sperrklasse Tag google-gesperrt-adult → «Sperrklasse»", plane(_v(tags=["google-gesperrt-adult"]), 56.484189, k=K)["grund"].startswith("Sperrklasse"))
    t("Gegenprobe Sperrklasse: Katzenspielzeug ist keine", sperrklasse("Whac-a-mole Holzspielzeug für Katzen", "Haustierbedarf", ["katze"]) == "")
    t("Tor Streichpreis → «Streichpreis»", plane(_v(streich=89.90), 56.484189, k=K)["grund"].startswith("Streichpreis"))
    t("Tor Anker: Preis > 3 × Vergleich → «Anker» (nicht MAX)", plane(_v(preis=99.90, ek=5.0, gramm=100), 30.0, k=K)["grund"].startswith("Anker"))
    t("Anker-Grenze: Preis ≤ 3 × Vergleich → MAX entscheidet", plane(_v(preis=89.90, ek=5.0, gramm=100), 30.0, k=K)["grund"].startswith("Senkung"))
    # Mengenrabatt / Fortura-Zuschlag verschieben die Klasse
    t("Mengenrabatt: ohne Tag Klasse B (senken)", plane(_v(preis=36.90, ek=20.0, gramm=200), 31.0, k=K)["aktion"] == "senken")
    t("Mengenrabatt: Tag mengenrabatt-a → Boden / 0.9 → Klasse C",
      plane(_v(preis=36.90, ek=20.0, gramm=200, tags=["mengenrabatt-a"]), 31.0, k=K)["klasse"] == "C")
    t("Fortura-Zuschlag 2027 im Boden → Klasse C (ohne Zuschlag wäre es B)", plane(_v(preis=29.90, ek=10.0, gramm=200, sku="fortura-1"), 24.0, k=K)["klasse"] == "C")
    # Invarianten: jede Klausel allein
    t("Invariante Boden", invarianten(45.90, 46.90, 30, 60, 70).startswith("Ziel 45.90 < Boden"))
    t("Invariante EK", "EK" in invarianten(45.90, 40.90, 45.90, 60, 70))
    t("Invariante .90", ".90" in invarianten(45.95, 40.90, 30, 60, 70))
    t("Invariante Grenze", "Grenze" in invarianten(55.90, 40.90, 30, 50.0, 70))
    t("Invariante Preis", "nicht unter dem Preis" in invarianten(55.90, 40.90, 30, 60, 55.90))
    t("Invarianten ok", invarianten(55.90, 46.90, 37.52, 55.92, 70.90) == "")
    # Invarianten werden in plane() wirklich aufgerufen (Rundung kaputt → nie schreiben) und der Boden steht im max()
    alt = globals()["ab_neunzig"]
    try:
        globals()["ab_neunzig"] = lambda x: round(x, 2)
        w = plane(_v(), 56.484189, k=K)
    finally:
        globals()["ab_neunzig"] = alt
    t("plane ruft die Invarianten: kaputte Rundung → melden «Invariante»", w["aktion"] == "melden" and w["grund"].startswith("Invariante"))
    alt_b = pb.boden
    try:
        pb.boden = lambda ek, g, mr=False: 45.95
        w = plane(_v(preis=59.90, ek=30.0), 46.47, k=K)
    finally:
        pb.boden = alt_b
    t("Boden ausserhalb des .90-Rasters wird nie unterboten (max(Boden, …)) → «endet nicht auf .90»", w["aktion"] == "melden" and "endet nicht auf .90" in w["grund"])
    # Konfiguration: harte Grenzen
    kk = konf_aus_env({"MAX_SENKUNG": "0.9", "DECKEL": "500", "ANKER_FAKTOR": "10", "ZIEL_FAKTOR": "1.5"})
    t("harte Grenzen: MAX 0.5, Deckel 50, Anker 3, Ziel-Faktor 1.0", (kk["max_senkung"], kk["deckel"], kk["anker_faktor"], kk["ziel_faktor"]) == (0.5, 50, 3.0, 1.0))
    t("Standard ohne Umgebung", konf_aus_env({}) == STANDARD)
    # Merchant-Zeilen: höchster Vergleichspreis über die Sprachen (vorsichtig)
    vs, rows = _attrappen_shop()
    t("Vergleichspreis = höchster über de/fr", round(pb.benchmarks(rows)[("102", "1023")]["bm"], 2) == 47.03)
    # Payload: nur id + price
    t("Mutation sendet NUR id + price", mutation_eingabe([("gid://shopify/ProductVariant/1", 55.9)]) == [{"id": "gid://shopify/ProductVariant/1", "price": "55.90"}])
    # Wertleiter
    shop = Attrappe(vs)
    plan, live = leise(planen, shop, rows, os.path.join(wegwerf.name, "w"), set(), K)
    s = {e["vnum"]: e for e in plan if e["aktion"] == "senken"}
    t("Plan: genau 1011, 1023, 1021, 1022, 1031, 1061 senken", sorted(s) == ["1011", "1021", "1022", "1023", "1031", "1061"])
    t("Wertleiter: BOBO Modell 1+2 → 45.90 (art wertleiter)", all(s[x]["ziel"] == 45.90 and s[x]["art"] == "wertleiter" for x in ("1021", "1022")))
    t("Wertleiter: GameSir USB-C (EK höher) nicht gesenkt", "1032" not in s and not any(e["vnum"] == "1032" for e in plan))
    t("Wertleiter: Whac-a-mole-Geschwister (49.90 < 55.90) unberührt", not any(e["vnum"] in ("1012", "1013") for e in plan))
    t("Wertleiter: Glättungskamm ohne Anker → Bonbonrosa nicht im Plan", not any(e["vnum"] == "1041" for e in plan))
    t("Fortura-Plüsch → nicht senken", plan_by(plan, "1051")["aktion"] != "senken")
    t("Streichpreis-Lampe → «Streichpreis»", plan_by(plan, "1081")["grund"].startswith("Streichpreis"))
    t("Angebot ohne Variante → aus", plan_by(plan, "9999")["aktion"] == "aus")
    anker = [{"aktion": "senken", "pnum": "102", "ziel": 45.90, "ek": 33.11, "bm": 47.03, "vnum": "1023"}]
    lv = {k: dict(v) for k, v in vs.items() if v["pnum"] == "102" and k != "1023"}
    lv["1021"]["streich"] = 59.90
    lv["1022"]["ek"] = 40.0
    t("Wertleiter: Geschwister mit EK > Anker-EK bleibt", [e["vnum"] for e in wertleiter(anker, lv, {}, set(), K)] == ["1021"])
    t("Wertleiter: Tor gilt (Streichpreis → melden)", wertleiter(anker, lv, {}, set(), K)[0]["aktion"] == "melden")
    lv = {k: dict(v) for k, v in vs.items() if v["pnum"] == "102" and k != "1023"}
    lv["1021"]["preis"] = 47.90
    lv["1022"]["status"] = "DRAFT"
    ww = {e["vnum"]: e for e in wertleiter(anker, lv, {}, set(), K)}
    t("Wertleiter: Senkung < 5 % → klein", ww["1021"]["aktion"] == "klein")
    t("Wertleiter: Entwurf → aus", ww["1022"]["aktion"] == "aus")
    t("Wertleiter: heute von der Preisfehler-Kette bearbeitet → aus", wertleiter(anker, {"1021": dict(vs["1021"])}, {}, {"1021"}, K)[0]["aktion"] == "aus")
    t("Wertleiter: Ausschluss (schon einmal von uns gesenkt) → kein Eintrag", wertleiter(anker, {"1021": dict(vs["1021"])}, {}, set(), K, ausschluss={"1021"}) == [])
    lv = {k: dict(v) for k, v in vs.items() if v["pnum"] == "102" and k != "1023"}
    lv["1021"]["tags"] = ["mengenrabatt-a"]          # Boden 46.90 > Anker-Ziel 45.90
    lv["1022"]["preis"] = 69.90                      # −34 %
    ww = {e["vnum"]: e for e in wertleiter(anker, lv, {}, set(), K)}
    t("Wertleiter: Anker-Ziel unter eigenem Boden → melden «Anker-Ziel»", ww["1021"]["aktion"] == "melden" and ww["1021"]["grund"].startswith("Wertleiter: Anker-Ziel"))
    t("Wertleiter: Senkung > 25 % → melden", ww["1022"]["aktion"] == "melden" and "Senkung" in ww["1022"]["grund"])
    # Auswahl: ganze Produkte, Deckel, PROBE
    t("Auswahl PROBE 3: Whac, Toolkit, GameSir (BOBO 3 Var. passt nicht)", sorted(e["vnum"] for e in auswahl(plan, 0, 20, 3)) == ["1011", "1031", "1061"])
    t("Auswahl Deckel 20, heute 18 → 2 Einzelprodukte", sorted(e["vnum"] for e in auswahl(plan, 18, 20)) == ["1011", "1061"])
    t("Auswahl Deckel erreicht → nichts", auswahl(plan, 20, 20) == [])
    t("Auswahl ohne Grenze → alle 6", len(auswahl(plan, 0, 20)) == 6)
    # Simulierter SCHARF-Lauf gegen die Attrappe (Wegwerf-Ordner; die Merchant-Datei liegt im Wegwerf-Ordner)
    with tempfile.TemporaryDirectory(prefix="gp_lauf_") as td:
        mpfad = os.path.join(td, "m.json")
        json.dump({"quelle": "Attrappe", "geholt": "2026-12-21", "rows": rows}, open(mpfad, "w"))
        ordner = os.path.join(td, "ordner")
        os.makedirs(ordner)
        shop = Attrappe(vs, ordner)
        rc = leise(lauf, shop, mpfad, ordner, False, None, K, set(), "2026-12-21T18:00:00Z")
        t("Trockenlauf: Exit 0, keine Mutation, PLAN.md geschrieben", rc == 0 and shop.mutationen == [] and os.path.exists(os.path.join(ordner, "PLAN.md")))
        rc = leise(lauf, shop, mpfad, ordner, True, 3, K, set(), "2026-12-21T18:01:00Z")
        led = ledger_lesen(os.path.join(ordner, "ledger.tsv"))
        t("Probe 3: Exit 0, 3 ok-Zeilen (Whac, Toolkit, GameSir)", rc == 0 and sorted(r["vnum"] for r in led if r["status"] == "ok") == ["1011", "1031", "1061"])
        t("Probe 3: Preise = Ziel, Geschwister unverändert",
          (shop.v["1011"]["preis"], shop.v["1061"]["preis"], shop.v["1031"]["preis"], shop.v["1032"]["preis"], shop.v["1012"]["preis"]) == (55.90, 33.90, 66.90, 88.90, 49.90))
        t("Probe 3: jede Mutation sendet nur id + price", all(set(x) == {"id", "price"} for _, p in shop.mutationen for x in p))
        sich = glob.glob(os.path.join(ordner, "sicherung_*.jsonl"))
        t("Probe 3: Sicherung mit preis_vorher", len(sich) == 1 and sorted(json.loads(z)["preis_vorher"] for z in open(sich[0])) == [41.90, 70.90, 72.90])
        rc = leise(lauf, shop, mpfad, ordner, True, None, K, set(), "2026-12-21T18:02:00Z")
        t("Zweiter Lauf: BOBO (3 Varianten) geschrieben, Rest unverändert",
          rc == 0 and [shop.v[x]["preis"] for x in ("1021", "1022", "1023")] == [45.90, 45.90, 45.90] and shop.v["1011"]["preis"] == 55.90)
        t("Heute geschrieben = 6", heute_geschrieben(os.path.join(ordner, "ledger.tsv"), "2026-12-21") == 6)
        n_mut = len(shop.mutationen)
        rc = leise(lauf, shop, mpfad, ordner, True, None, K, set(), "2026-12-21T18:03:00Z")
        t("Dritter Lauf: nichts mehr zu tun (keine Mutation)", rc == 0 and len(shop.mutationen) == n_mut)
        # Wächter
        t("pruefen: ok", leise(pruefen, shop, ordner) == 0)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            pruefen(shop, ordner)
        t("pruefen: Zeile «GOOGLE-PREIS: ok · 6 gesenkte Varianten»", out.getvalue().startswith("GOOGLE-PREIS: ok · 6 gesenkte Varianten in 4 Produkten"))
        shop.v["1061"]["preis"] = 30.00
        t("pruefen: Preis unter Boden → Exit 1", leise(pruefen, shop, ordner) == 1)
        shop.v["1061"]["preis"] = 33.90
        shop.v["1031"]["streich"] = 79.90
        t("pruefen: Streichpreis seither → Exit 1", leise(pruefen, shop, ordner) == 1)
        shop.v["1031"]["streich"] = None
        shop.v["1061"]["ek"] = 27.00              # Prüfer 21.12.: EK steigt (CJ teurer) → Boden live 35.90 > 33.90; der Wächter rechnet mit dem LIVE-EK, nicht mit dem Ledger
        t("pruefen: EK seither gestiegen, Preis unter dem neuen Boden → Exit 1", leise(pruefen, shop, ordner) == 1)
        shop.v["1061"]["ek"] = 24.48
        shop.lese_fehler = True
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = pruefen(shop, ordner)
        t("pruefen: kein Shop → Exit 3 «unklar»", rc == 3 and "unklar" in out.getvalue())
        shop.lese_fehler = False
        # Rückweg: nur wo live = gesetztes Ziel
        shop.v["1031"]["preis"] = 69.90           # seither von Hand geändert
        t("zurueck Trockenlauf: keine Mutation", leise(zurueck, shop, ordner, False, "2026-12-21T18:04:00Z") == 0 and len(shop.mutationen) == n_mut)
        rc = leise(zurueck, shop, ordner, True, "2026-12-21T18:05:00Z")
        t("zurueck scharf: alte Preise zurück, GameSir (geändert) übersprungen",
          rc == 0 and [shop.v[x]["preis"] for x in ("1011", "1061", "1021", "1022", "1023", "1031")] == [70.90, 41.90, 51.90, 51.90, 51.90, 69.90])
        t("nach zurueck: Ledger kennt nur noch GameSir als gesenkt", sorted(ledger_aktiv(os.path.join(ordner, "ledger.tsv"))) == ["1031"])
        pl_h, _ = leise(planen, shop, rows, ordner, set(), K)
        t("von Hand geändert (GameSir 69.90 statt unserer 66.90) → aus, nicht erneut senken",
          plan_by(pl_h, "1031")["aktion"] == "aus" and plan_by(pl_h, "1031")["grund"].startswith("seit unserer Senkung"))
        # Deckel aus dem Ledger: heute schon 6 ok (die Rückweg-Zeilen zählen nicht) → bei Deckel 6 wird nichts mehr geschrieben, bei 7 ein Einzelprodukt
        n_mut = len(shop.mutationen)
        rc = leise(lauf, shop, mpfad, ordner, True, None, dict(K, deckel=6), set(), "2026-12-21T18:06:00Z")
        t("Deckel aus dem Ledger: heute 6, Deckel 6 → nichts mehr geschrieben", rc == 0 and len(shop.mutationen) == n_mut)
        rc = leise(lauf, shop, mpfad, ordner, True, None, dict(K, deckel=7), set(), "2026-12-21T18:07:00Z")
        t("Deckel aus dem Ledger: Deckel 7 → genau eine Variante (Whac, grösste Senkung)",
          rc == 0 and len(shop.mutationen) == n_mut + 1 and shop.v["1011"]["preis"] == 55.90 and shop.v["1061"]["preis"] == 41.90)
        t("Folgetag: Deckel zählt nur den Tag", heute_geschrieben(os.path.join(ordner, "ledger.tsv"), "2026-12-22") == 0)
    # Frische, stiller Fehlschlag, Geschwister, Alter, fehlende Sicherung
    with tempfile.TemporaryDirectory(prefix="gp_fehler_") as td:
        vs2, rows2 = _attrappen_shop()
        ordner = os.path.join(td, "o")
        os.makedirs(ordner)
        shop = Attrappe(vs2, ordner)
        plan, _ = leise(planen, shop, rows2, ordner, set(), K)
        wahl = [e for e in plan if e["vnum"] in ("1061", "1011")]
        shop.v["1061"]["preis"] = 42.90           # zwischen Plan und Schreiben geändert
        erg, gf = schreiben(wahl, shop, ordner, "L1", "2026-12-21T19:00:00Z")
        st = {e["vnum"]: s for e, s, _ in erg}
        t("Frische: geänderte Variante übersprungen, andere geschrieben", st == {"1061": "übersprungen", "1011": "ok"} and shop.v["1061"]["preis"] == 42.90)
        shop.v["1061"]["preis"] = 41.90
        shop.falscher_preis["1031"] = 72.90       # Mutation meldet Erfolg, Preis bleibt
        erg, gf = schreiben([e for e in plan if e["vnum"] == "1031"], shop, ordner, "L2", "2026-12-21T19:01:00Z")
        t("stiller Fehlschlag → FEHLER im Ledger", erg[0][1] == "FEHLER" and any(r["status"] == "FEHLER" and r["vnum"] == "1031" for r in ledger_lesen(os.path.join(ordner, "ledger.tsv"))))
        shop.falscher_preis.clear()
        shop.v["1031"]["preis"] = 72.90
        shop.geschwister_mit["1031"] = ("1032", 80.00)
        erg, gf = schreiben([e for e in plan if e["vnum"] == "1031"], shop, ordner, "L3", "2026-12-21T19:02:00Z")
        t("Geschwister mitverändert → gemeldet", gf == ["1032"])
        shop.geschwister_mit.clear()
        shop.v["1031"]["preis"], shop.v["1032"]["preis"] = 72.90, 88.90
        shop.rueck_anders["1031"] = 70.00         # Antwort meldet das Ziel, im Shop steht danach etwas anderes
        erg, gf = schreiben([e for e in plan if e["vnum"] == "1031"], shop, ordner, "L3b", "2026-12-21T19:02:10Z")
        t("Rücklesen: Antwort = Ziel, Shop ≠ Ziel → FEHLER «Rücklesen»", erg[0][1] == "FEHLER" and erg[0][2].startswith("Rücklesen"))
        shop.rueck_anders.clear()
        shop.v["1031"]["preis"] = 72.90
        shop.streich_nachher["1031"] = 99.90      # Streichpreis taucht nach dem Schreiben auf
        erg, gf = schreiben([e for e in plan if e["vnum"] == "1031"], shop, ordner, "L3c", "2026-12-21T19:02:20Z")
        t("Rücklesen: Streichpreis verändert → FEHLER", erg[0][1] == "FEHLER" and "Streichpreis" in erg[0][2])
        shop.streich_nachher.clear()
        shop.v["1031"].update(preis=72.90, streich=None)
        for feld, wert, name in (("status", "DRAFT", "Status"), ("streich", 89.90, "Streichpreis"), ("ek", 51.00, "EK")):
            alt_w = shop.v["1061"][feld]
            shop.v["1061"][feld] = wert
            erg, gf = schreiben([e for e in plan if e["vnum"] == "1061"], shop, ordner, "LF" + feld, "2026-12-21T19:02:30Z")
            t(f"Frische: {name} seit dem Plan geändert → übersprungen", erg[0][1] == "übersprungen" and name in erg[0][2] and shop.v["1061"]["preis"] == 41.90)
            shop.v["1061"][feld] = alt_w
        shop.v["1011"]["preis"] = 70.90           # die Frische-Probe oben hat 1011 geschrieben; zurück auf den Planstand
        shop.setze_fehler.add("gid://shopify/Product/101")
        wahl2 = [e for e in plan if e["vnum"] in ("1011", "1061")]
        erg, gf = schreiben(wahl2, shop, ordner, "L3d", "2026-12-21T19:02:40Z")
        t("Abbruch: nach gescheiterter Mutation wird kein weiteres Produkt versucht",
          [s_ for _, s_, _ in erg] == ["FEHLER", "nicht versucht"] and shop.v["1061"]["preis"] == 41.90)
        shop.setze_fehler.clear()
        shop2 = Attrappe(vs2, os.path.join(td, "leer"))
        os.makedirs(os.path.join(td, "leer"))
        erg, gf = schreiben([e for e in plan if e["vnum"] == "1061"], AttrappeOhneSicherung(shop2), os.path.join(td, "leer"), "L4", "2026-12-21T19:03:00Z")
        t("Attrappe prüft «Sicherung vor Mutation» (Gegenprobe ohne Sicherungsdatei → FEHLER)", erg[0][1] == "FEHLER" and shop2.v["1061"]["preis"] == 41.90)
        mpfad = os.path.join(td, "alt.json")
        json.dump({"quelle": "alt", "geholt": "2026-12-01", "rows": rows2}, open(mpfad, "w"))
        n0 = len(shop.mutationen)
        rc = leise(lauf, shop, mpfad, ordner, True, None, K, set(), "2026-12-21T19:05:00Z")
        t("SCHARF mit 20 Tage alten Vergleichspreisen → Exit 4, keine Mutation", rc == 4 and len(shop.mutationen) == n0)
        t("Trockenlauf mit alten Daten erlaubt", leise(lauf, shop, mpfad, ordner, False, None, K, set(), "2026-12-21T19:06:00Z") == 0)
    # Rückweg über zwei Läufe: Preis aus der ERSTEN Sicherung, Vergleich mit dem ZULETZT gesetzten Ziel
    with tempfile.TemporaryDirectory(prefix="gp_zwei_") as td:
        vs3, _ = _attrappen_shop()
        vs3["1011"]["preis"] = 55.90
        shop = Attrappe(vs3, td)
        for lauf_id, vorher, ziel in (("A", 70.90, 60.90), ("B", 60.90, 55.90)):
            with open(os.path.join(td, f"sicherung_{lauf_id}.jsonl"), "w", encoding="utf-8") as f:
                f.write(json.dumps({"produkt": "gid://shopify/Product/101", "variante": "gid://shopify/ProductVariant/1011", "handle": "h-101",
                                    "preis_vorher": vorher, "ziel": ziel}) + "\n")
        rc = leise(zurueck, shop, td, True, "2026-12-22T10:00:00Z")
        t("zurueck über zwei Läufe: 55.90 → 70.90 (erste Sicherung, letztes Ziel)", rc == 0 and shop.v["1011"]["preis"] == 70.90)
        shop.v["1011"]["preis"] = 60.90                # steht auf dem ERSTEN Ziel → seither verändert, nicht unser letzter Stand
        n0 = len(shop.mutationen)
        leise(zurueck, shop, td, True, "2026-12-22T10:01:00Z")
        t("zurueck: Live = altes Zwischenziel (nicht das letzte) → nichts", len(shop.mutationen) == n0 and shop.v["1011"]["preis"] == 60.90)
    # Prüfer 21.12.: Teil-Rückweg (NUR), Rücklesen nach dem Rückweg, Tagessperre im echten Lauf, Wertleiter mit zwei Ankern
    t("NUR aus der Umgebung: « 1061 , 102 ,» → {1061, 102}; leer → None (alle)",
      nur_aus_env({"NUR": " 1061 , 102 ,"}) == {"1061", "102"} and nur_aus_env({"NUR": " , "}) is None and nur_aus_env({}) is None)
    with tempfile.TemporaryDirectory(prefix="gp_nur_") as td:
        vs6, _ = _attrappen_shop()
        neu6 = (("106", "1061", 41.90, 33.90), ("103", "1031", 72.90, 66.90), ("102", "1021", 51.90, 45.90), ("102", "1022", 51.90, 45.90),
                ("102", "1023", 51.90, 45.90))
        with open(os.path.join(td, "sicherung_N.jsonl"), "w", encoding="utf-8") as f:
            for pn, vn, vorher, ziel in neu6:
                vs6[vn]["preis"] = ziel
                f.write(json.dumps({"produkt": f"gid://shopify/Product/{pn}", "variante": f"gid://shopify/ProductVariant/{vn}", "handle": f"h-{pn}",
                                    "preis_vorher": vorher, "ziel": ziel}) + "\n")
        shop = Attrappe(vs6, td)
        rc = leise(zurueck, shop, td, True, "2026-12-22T12:00:00Z", nur=["1061", "1031"])
        t("zurueck NUR=1061,1031: genau diese zwei zurück, BOBO bleibt gesenkt",
          rc == 0 and [shop.v[x]["preis"] for x in ("1061", "1031", "1021", "1022", "1023")] == [41.90, 72.90, 45.90, 45.90, 45.90]
          and sorted(r["vnum"] for r in ledger_lesen(os.path.join(td, "ledger.tsv"))) == ["1031", "1061"])
        n0 = len(shop.mutationen)
        rc = leise(zurueck, shop, td, True, "2026-12-22T12:01:00Z", nur=["102", "99999"])
        t("zurueck NUR mit einer Nummer ohne Sicherung → Exit 1, keine Mutation", rc == 1 and len(shop.mutationen) == n0 and shop.v["1021"]["preis"] == 45.90)
        rc = leise(zurueck, shop, td, True, "2026-12-22T12:02:00Z", nur=["102"])
        t("zurueck NUR=Produkt 102: alle drei BOBO zurück", rc == 0 and [shop.v[x]["preis"] for x in ("1021", "1022", "1023")] == [51.90, 51.90, 51.90])
    with tempfile.TemporaryDirectory(prefix="gp_rueck_") as td:
        vs5, _ = _attrappen_shop()
        vs5["1061"]["preis"] = 33.90
        with open(os.path.join(td, "sicherung_R.jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"produkt": "gid://shopify/Product/106", "variante": "gid://shopify/ProductVariant/1061", "handle": "h-106",
                                "preis_vorher": 41.90, "ziel": 33.90}) + "\n")
        shop = Attrappe(vs5, td)
        shop.rueck_anders["1061"] = 33.90          # die Mutation «klappt», im Shop bleibt der gesenkte Preis stehen
        rc = leise(zurueck, shop, td, True, "2026-12-22T13:00:00Z")
        t("zurueck: Rücklesen ≠ alter Preis → Exit 2, FEHLER im Ledger",
          rc == 2 and [r["status"] for r in ledger_lesen(os.path.join(td, "ledger.tsv"))] == ["FEHLER"])
    alt_hg = pb.heute_gesperrt
    try:
        pb.heute_gesperrt = lambda tag=None: {"1061"}
        vs7, rows7 = _attrappen_shop()
        pl7, _ = leise(planen, Attrappe(vs7), rows7, os.path.join(wegwerf.name, "g"), None, K)
        with tempfile.TemporaryDirectory(prefix="gp_sperre_") as td:
            mp7 = os.path.join(td, "m.json")
            json.dump({"quelle": "Attrappe", "geholt": "2026-12-21", "rows": rows7}, open(mp7, "w"))
            shop7 = Attrappe(vs7, td)
            rc7 = leise(lauf, shop7, mp7, td, True, None, K, None, "2026-12-21T20:00:00Z")
    finally:
        pb.heute_gesperrt = alt_hg
    t("planen ohne Vorgabe fragt die Tagessperre: ToolkitRC heute von der Preisfehler-Kette bearbeitet → aus",
      plan_by(pl7, "1061")["aktion"] == "aus" and plan_by(pl7, "1061")["grund"].startswith("heute"))
    t("lauf ohne Vorgabe (wie der echte Aufruf): gesperrte Variante bleibt, die anderen werden geschrieben",
      rc7 == 0 and shop7.v["1061"]["preis"] == 41.90 and shop7.v["1011"]["preis"] == 55.90)
    anker2 = [{"aktion": "senken", "pnum": "102", "ziel": 45.90, "ek": 33.11, "bm": 47.03, "vnum": "1023"},
              {"aktion": "senken", "pnum": "102", "ziel": 47.90, "ek": 33.11, "bm": 49.00, "vnum": "1022"}]
    w2 = wertleiter(anker2, {"1021": dict(vs["1021"])}, {}, set(), K)
    t("Wertleiter mit zwei Ankern: das HÖHERE Anker-Ziel gilt (kleinste Senkung)", len(w2) == 1 and w2[0]["ziel"] == 47.90 and w2[0]["anker"] == "1022")
    # Produkt mit > 100 Varianten (nicht vollständig gelesen) → aus
    vs4, rows4 = _attrappen_shop()
    for x in vs4.values():
        if x["pnum"] == "106":
            x["unvollstaendig"] = True
    plan4, _ = leise(planen, Attrappe(vs4), rows4, os.path.join(wegwerf.name, "u"), set(), K)
    t("Produkt nicht vollständig gelesen → aus", plan_by(plan4, "1061")["aktion"] == "aus")
    # Shop (echt) mit gespieltem gql: Felder, unvollständige Produkte, userErrors, Payload
    s_ = Shop()
    antworten = []
    s_.gql = lambda q, v: antworten.append((q, v)) or {"nodes": [{"id": "gid://shopify/Product/7", "handle": "h", "title": "T", "status": "ACTIVE", "productType": "",
                                                                  "tags": ["a"], "variantsCount": {"count": 3}, "variants": {"nodes": [
        {"id": "gid://shopify/ProductVariant/70", "title": "X", "sku": "CJAB1234567", "price": "41.90", "compareAtPrice": None,
         "inventoryItem": {"unitCost": {"amount": "24.48"}, "measurement": {"weight": {"value": 240.0, "unit": "GRAMS"}}}},
        {"id": "gid://shopify/ProductVariant/71", "title": "Y", "sku": "", "price": "45.00", "compareAtPrice": "59.90", "inventoryItem": {"unitCost": None}}]}}]}
    lv = s_.lies(["7"])
    t("Shop.lies: Preis, EK, Gramm, Streichpreis, unvollständig (3 Varianten, 2 gelesen)",
      (lv["70"]["preis"], lv["70"]["ek"], lv["70"]["gramm"], lv["70"]["streich"], lv["71"]["streich"], lv["71"]["ek"], lv["70"]["unvollstaendig"])
      == (41.90, 24.48, 240.0, None, 59.90, None, True))
    s_.gql = lambda q, v: {"productVariantsBulkUpdate": {"productVariants": [], "userErrors": [{"field": "price", "message": "x"}]}}
    try:
        s_.setze("gid://shopify/Product/7", [("gid://shopify/ProductVariant/70", 33.9)])
        t("Shop.setze: userErrors → Ausnahme", False)
    except RuntimeError:
        t("Shop.setze: userErrors → Ausnahme", True)
    gesendet = []
    s_.gql = lambda q, v: gesendet.append(v) or {"productVariantsBulkUpdate": {"productVariants": [{"id": "gid://shopify/ProductVariant/70", "price": "33.90"}],
                                                                                "userErrors": []}}
    t("Shop.setze: sendet mutation_eingabe (nur id + price), liest die Antwort",
      s_.setze("gid://shopify/Product/7", [("gid://shopify/ProductVariant/70", 33.9)]) == {"gid://shopify/ProductVariant/70": 33.90}
      and gesendet[0]["v"] == [{"id": "gid://shopify/ProductVariant/70", "price": "33.90"}])
    # Eimer-Etikette im gql-Helfer, den Shop() benutzt
    import kaufwille_zeile
    t("Eimer-Etikette: kaufwille_zeile.gql ruft eimer_etikette.nachlauf", getattr(kaufwille_zeile._nachlauf, "__module__", "") == "eimer_etikette")
    t("Shop() benutzt kaufwille_zeile.gql (ohne Netz erzeugbar)", Shop().gql is kaufwille_zeile.gql)
    wegwerf.cleanup()
    print(f"SELBSTTEST {'grün' if not fehler else 'ROT'} ({n[0] - len(fehler)}/{n[0]})" + ("" if not fehler else ": " + "; ".join(fehler[:6])))
    return not fehler


def plan_by(plan, vnum):
    return next(e for e in plan if e["vnum"] == vnum)


class AttrappeOhneSicherung:
    """Gegenprobe der Attrappe: schreibt in einen Ordner, in dem es keine Sicherung gibt (setze() muss ablehnen)."""

    def __init__(self, inner):
        self.inner = inner
        self.inner.ordner = os.path.join(inner.ordner, "anderswo")
        os.makedirs(self.inner.ordner, exist_ok=True)

    def lies(self, pnums):
        return self.inner.lies(pnums)

    def setze(self, pid, paare):
        return self.inner.setze(pid, paare)


# ------------------------------------------------------------------ Mutationsprobe
MUTANTEN = [
    ("K-HART: harte Grenzen aus", "    for n, grenze in HART.items():   # K-HART\n        k[n] = min(k[n], grenze)", "    pass   # K-HART"),
    ("ab_neunzig rundet auf", "    if b > x + 1e-9:\n        b -= 1.0\n    return round(b, 2)", "    return round(b, 2)"),
    ("T-ZUSCHLAG aus", "ek = round(ek + pb.FORTURA_ZUSCHLAG, 2)  # T-ZUSCHLAG", "ek = ek  # T-ZUSCHLAG"),
    ("T-MR aus", "mr = any(t in MR_TAGS for t in v.get(\"tags\") or [])  # T-MR", "mr = False  # T-MR"),
    ("T-FORTURA aus", "if ist_fortura(sku):  # T-FORTURA", "if False:  # T-FORTURA"),
    ("T-CJ aus", "if cj_sku.familie(sku) != \"cj\":  # T-CJ", "if False:  # T-CJ"),
    ("T-CJ zu eng (nur nackte CJ-SKU)", "if cj_sku.familie(sku) != \"cj\":  # T-CJ", "if not sku.startswith(\"CJ\") or sku.startswith(\"CJ-\"):  # T-CJ"),
    ("T-CHLAGER aus", "if CH_LAGER_TAG in (v.get(\"tags\") or []):  # T-CHLAGER", "if False:  # T-CHLAGER"),
    ("T-SPERR aus", "if sk:  # T-SPERR", "if False:  # T-SPERR"),
    ("Sperrklasse ohne Klinge", "if kr.ist_klinge(titel or \"\") or kr.ist_handklinge(titel or \"\"):", "if False:"),
    ("Sperrklasse ohne Rauch", "if gs.ist_rauchzubehoer(titel or \"\", typ or \"\"):", "if False:"),
    ("Sperrklasse ohne Tag", "if gs.tag_gesperrt(list(tags or [])):", "if False:"),
    ("T-STREICH aus", "if v.get(\"streich\"):  # T-STREICH", "if False:  # T-STREICH"),
    ("I-BODEN aus", "if z < b - 0.005:  # I-BODEN", "if False:  # I-BODEN"),
    ("I-EK aus", "if z <= ek + 0.005:  # I-EK", "if False:  # I-EK"),
    ("I-90 aus", "if not endet_90(z):  # I-90", "if False:  # I-90"),
    ("I-GRENZE aus", "if z > grenze + 0.005:  # I-GRENZE", "if False:  # I-GRENZE"),
    ("I-PREIS aus", "if z >= p - 0.005:  # I-PREIS", "if False:  # I-PREIS"),
    ("T-STATUS aus", "if v.get(\"status\") != \"ACTIVE\":  # T-STATUS", "if False:  # T-STATUS"),
    ("T-GESPERRT aus", "if gesperrt:  # T-GESPERRT", "if False:  # T-GESPERRT"),
    ("T-A aus", "if p <= bm + 1e-9:  # T-A", "if False:  # T-A"),
    ("T-CD aus", "if b > grenze + 1e-9:  # T-CD", "if False:  # T-CD"),
    ("Ziel ohne Boden", "z = max(b, ab_neunzig(grenze))", "z = ab_neunzig(grenze)"),
    ("Ziel-Faktor ignoriert", "grenze = bm * k[\"ziel_faktor\"]", "grenze = bm"),
    ("T-ANKER aus", "if p > k[\"anker_faktor\"] * bm + 1e-9:  # T-ANKER", "if False:  # T-ANKER"),
    ("T-MIN aus", "if s < k[\"min_senkung\"] - 1e-9:  # T-MIN", "if False:  # T-MIN"),
    ("T-MAX aus", "if s > k[\"max_senkung\"] + 1e-9:  # T-MAX", "if False:  # T-MAX"),
    ("T-INV aus", "fehler = invarianten(z, b, float(v[\"ek\"]), grenze, p)  # T-INV", "fehler = \"\"  # T-INV"),
    ("W-EK aus", "if v[\"ek\"] <= a[1] + 1e-9  # W-EK", "if True  # W-EK"),
    ("W-PREIS aus", "and v[\"preis\"] > a[0] + 0.005]  # W-PREIS", "and True]  # W-PREIS"),
    ("W-STATUS aus", "if v.get(\"status\") != \"ACTIVE\":  # W-STATUS", "if False:  # W-STATUS"),
    ("W-TOR aus", "elif sperre:  # W-TOR", "elif False:  # W-TOR"),
    ("W-BODEN aus", "elif z < b - 0.005:  # W-BODEN", "elif False:  # W-BODEN"),
    ("W-MIN aus", "elif s < k[\"min_senkung\"] - 1e-9:  # W-MIN", "elif False:  # W-MIN"),
    ("W-MAX aus", "elif s > k[\"max_senkung\"] + 1e-9:  # W-MAX", "elif False:  # W-MAX"),
    ("D-DECKEL aus", "rest = max(0, deckel - heute)  # D-DECKEL", "rest = 10 ** 6  # D-DECKEL"),
    ("D-PROBE aus", "if probe is not None:  # D-PROBE", "if False:  # D-PROBE"),
    ("D-GRUPPE: Produkte zerreissen", "if len(out) + len(g) > rest:  # D-GRUPPE\n            continue\n        out += g",
     "out += g[:max(0, rest - len(out))]  # D-GRUPPE"),
    ("S-NURPREIS: Streichpreis mitsenden", "return [{\"id\": vid, \"price\": f\"{float(pr):.2f}\"} for vid, pr in paare]  # S-NURPREIS",
     "return [{\"id\": vid, \"price\": f\"{float(pr):.2f}\", \"compareAtPrice\": None} for vid, pr in paare]  # S-NURPREIS"),
    ("S-FRISCH aus", "if abs(float(v[\"preis\"]) - float(e[\"preis\"])) >= 0.005:  # S-FRISCH", "if False:  # S-FRISCH"),
    ("S-SICHERUNG nach /dev/null", "with open(sich, \"a\", encoding=\"utf-8\") as f:  # S-SICHERUNG", "with open(os.devnull, \"a\", encoding=\"utf-8\") as f:  # S-SICHERUNG"),
    ("S-RUECK aus", "if not v or abs(v[\"preis\"] - e[\"ziel\"]) >= 0.005:  # S-RUECK", "if False:  # S-RUECK"),
    ("S-GESCHW aus", "if x not in gezielt and x in vorher and abs(v[\"preis\"] - vorher[x][\"preis\"]) >= 0.005)  # S-GESCHW", "if False)  # S-GESCHW"),
    ("D-ALTER aus", "if alter > MAX_ALTER_TAGE:  # D-ALTER", "if False:  # D-ALTER"),
    ("Z-LIVE aus", "if abs(v[\"preis\"] - z) > 0.005:  # Z-LIVE", "if False:  # Z-LIVE"),
    ("P-BODEN aus", "if v[\"preis\"] < b - 0.005:  # P-BODEN", "if False:  # P-BODEN"),
    ("P-STREICH aus", "if v.get(\"streich\"):  # P-STREICH", "if False:  # P-STREICH"),
    ("P-UNKLAR: Fehler verschluckt", "        print(f\"{WARN} GOOGLE-PREIS: unklar ({type(x).__name__}: {str(x)[:120]})\")\n        return 3",
     "        live = {}"),
    ("S-F-STATUS aus", "if v.get(\"status\") != \"ACTIVE\":  # S-F-STATUS", "if False:  # S-F-STATUS"),
    ("S-F-STREICH aus", "if v.get(\"streich\"):  # S-F-STREICH", "if False:  # S-F-STREICH"),
    ("S-F-EK aus", "if abs(float(v.get(\"ek\") or 0) - float(e.get(\"ek\") or 0)) >= 0.005:  # S-F-EK", "if False:  # S-F-EK"),
    ("S-ABBRUCH aus", "if abbruch:  # S-ABBRUCH", "if False:  # S-ABBRUCH"),
    ("S-RUECK-STREICH aus", "elif (v.get(\"streich\") or None) != (vorher[e[\"vnum\"]].get(\"streich\") or None):  # S-RUECK-STREICH", "elif False:  # S-RUECK-STREICH"),
    ("L-TROCKEN: Trockenlauf schreibt", "if not scharf:  # L-TROCKEN", "if False:  # L-TROCKEN"),
    ("Z-ERST: letzte statt erste Sicherung", "erst.setdefault(o[\"variante\"], o)  # Z-ERST", "erst[o[\"variante\"]] = o  # Z-ERST"),
    ("Z-LETZT: erstes statt letztes Ziel", "letzt[o[\"variante\"]] = o  # Z-LETZT", "letzt.setdefault(o[\"variante\"], o)  # Z-LETZT"),
    ("D-HEUTE zählt alle Zeilen", "if r[\"status\"] == \"ok\" and r[\"art\"] in (\"benchmark\", \"wertleiter\") and r[\"zeit\"].startswith(tag))  # D-HEUTE",
     "if r[\"zeit\"].startswith(tag))  # D-HEUTE"),
    ("W-IMPLAN: Anker bekommt eine zweite Zeile", "if v[\"pnum\"] not in anker or vnum in im_plan or vnum in (anker_ledger or {}) or not v.get(\"ek\") or v[\"ek\"] <= 0:  # W-IMPLAN",
     "if v[\"pnum\"] not in anker or vnum in (anker_ledger or {}) or not v.get(\"ek\") or v[\"ek\"] <= 0:  # W-IMPLAN"),
    ("P-UNVOLL aus", "if v.get(\"unvollstaendig\"):  # P-UNVOLL", "if False:  # P-UNVOLL"),
    ("SHOP-FEHLER: userErrors ignoriert", "if r[\"userErrors\"]:  # SHOP-FEHLER", "if False:  # SHOP-FEHLER"),
    ("P-HAND: von Hand geänderte Ledger-Variante erneut planen", "if vnum in led_alle and vnum not in led_anker:  # P-HAND", "if False:  # P-HAND"),
    ("W-AUSSCHLUSS aus", "if vnum in ausschluss:  # W-AUSSCHLUSS", "if False:  # W-AUSSCHLUSS"),
    ("W-GESPERRT aus", "elif vnum in gesperrt or v[\"pnum\"] in gesperrt:  # W-GESPERRT", "elif False:  # W-GESPERRT"),
    ("SHOP-UNVOLL: nie unvollständig", "unvoll = (p.get(\"variantsCount\") or {}).get(\"count\", 0) > len(p[\"variants\"][\"nodes\"])  # SHOP-UNVOLL",
     "unvoll = False  # SHOP-UNVOLL"),
    # Prüfer 21.12.: vier Mutanten, die den Selbsttest vorher NICHT rot machten (Lücken geschlossen), dazu der Teil-Rückweg NUR
    ("P-EK-LIVE: Wächter-Boden aus dem Ledger statt aus dem Live-EK", "        b, _ = boden_von(v)\n        if v[\"preis\"] < b - 0.005:  # P-BODEN",
     "        b = float(r[\"boden\"])\n        if v[\"preis\"] < b - 0.005:  # P-BODEN"),
    ("Z-RUECK: Rücklesen nach dem Rückweg ignoriert", "ok = bool(n) and abs(n[\"preis\"] - float(o[\"preis_vorher\"])) < 0.005  # Z-RUECK", "ok = True  # Z-RUECK"),
    ("P-SPERRE: echter Lauf fragt die Tagessperre nie", "gesperrt = pb.heute_gesperrt() if gesperrt is None else gesperrt  # P-SPERRE",
     "gesperrt = set() if gesperrt is None else gesperrt  # P-SPERRE"),
    ("L-SPERRE: lauf gibt eine leere Sperre weiter", "plan, _live = planen(shop, rows, ordner, gesperrt, k)", "plan, _live = planen(shop, rows, ordner, gesperrt or set(), k)"),
    ("W-MAX-ANKER: tiefstes Anker-Ziel", "z, _ek_a, bm, a_vnum = max(passend)  # W-MAX-ANKER", "z, _ek_a, bm, a_vnum = min(passend)  # W-MAX-ANKER"),
    ("Z-NUR aus: Teil-Rückweg setzt alles zurück", "if nur:  # Z-NUR", "if False:  # Z-NUR"),
    ("Z-NUR-FREMD aus: Tippfehler wird übergangen", "if fremd:  # Z-NUR-FREMD", "if False:  # Z-NUR-FREMD"),
    ("NUR-ENV: Liste verschluckt (= alles zurück)", "return s or None  # NUR-ENV", "return None  # NUR-ENV"),
]


def mutation():
    """Je Schutzbedingung ein Mutant an einer KOPIE (anderer Pfad); jeder muss den Selbsttest rot machen. Gegenprobe: die unveränderte Kopie ist grün."""
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([HIER, os.path.join(REPO, "tools"), os.environ.get("PYTHONPATH", "")]).rstrip(os.pathsep))
    for x in ("SCHARF", "PROBE", "DECKEL", "MAX_SENKUNG", "MIN_SENKUNG", "ZIEL_FAKTOR", "ANKER_FAKTOR", "ORDNER", "MERCHANT", "NUR"):
        env.pop(x, None)
    with tempfile.TemporaryDirectory(prefix="gp_mut_") as td:
        def probe(nr, text):
            d = os.path.join(td, f"m{nr:03d}")
            os.makedirs(d)
            pfad = os.path.join(d, "google_preis_2112.py")
            open(pfad, "w", encoding="utf-8").write(text)
            try:
                r = subprocess.run([sys.executable, pfad, "--selbsttest"], capture_output=True, text=True, timeout=180, env=env, cwd=d)
                return r.returncode, (r.stdout or "") + (r.stderr or "")
            except subprocess.TimeoutExpired:
                return None, "Zeitüberschreitung"
        rc0, out0 = probe(999, quelle)
        if rc0 != 0:
            print(f"{WARN} MUTATION: die unveränderte Kopie ist NICHT grün (Exit {rc0}): " + (out0.strip().splitlines() or ["?"])[-1][:200])
            return 1
        kopf, trenner, liste = quelle.partition("\nMUTANTEN = [")     # nur den Code mutieren, nicht die Liste der Mutanten selbst
        fehlt = [n for n, alt, _ in MUTANTEN if kopf.count(alt) != 1]
        if fehlt or not trenner:
            print(f"{WARN} MUTATION: {len(fehlt)} Mutanten passen nicht genau einmal auf die Quelle: " + "; ".join(fehlt[:5]))
            return 1
        with ThreadPoolExecutor(4) as ex:
            erg = list(ex.map(lambda im: (im[1][0],) + probe(im[0], kopf.replace(im[1][1], im[1][2], 1) + trenner + liste), enumerate(MUTANTEN)))
    ueberlebt = [n for n, rc, _ in erg if rc == 0]
    for n, rc, out in erg:
        print(f"{'rot ' if rc != 0 else 'GRÜN'} {n}")
    if ueberlebt:
        print(f"{WARN} MUTATION: {len(ueberlebt)} von {len(erg)} Mutanten überleben: " + "; ".join(ueberlebt))
        return 1
    print(f"MUTATION: alle {len(erg)} Mutanten rot, unveränderte Kopie grün")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(0 if selbsttest() else 1)
    if "--mutation" in a:
        sys.exit(mutation())
    if "--pruefen" in a:
        try:
            s = Shop()
        except Exception as x:
            print(f"{WARN} GOOGLE-PREIS: unklar ({type(x).__name__}: {str(x)[:120]})")
            sys.exit(3)
        sys.exit(pruefen(s, ORDNER))
    scharf = os.environ.get("SCHARF") == "1"
    if "--zurueck" in a:
        sys.exit(zurueck(Shop(), ORDNER, scharf, nur=nur_aus_env()))
    probe_n = int(os.environ["PROBE"]) if os.environ.get("PROBE") else None
    sys.exit(lauf(Shop(), MERCHANT, ORDNER, scharf, probe_n))
