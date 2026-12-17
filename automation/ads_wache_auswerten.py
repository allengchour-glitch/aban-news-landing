#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ads_wache_auswerten.py — rechenbare Stopp-Entscheidung der Google-Ads-Wache (17.12.2026).

WARUM: Seit 17.12. ~22:00 UTC koennen die Shopping-Kampagnen «Bessere Produkte 1712» (24637553211) und «Schmuck 1712» (24648692050) Geld kosten.
Die Stopp-Regeln standen nur als Satz im Bericht (GOOGLE-ADS-SCHMUCK-1712.md §5). Dieses Skript macht daraus eine Zeile «ADS: …» + Exit-Code.

Das Skript ruft NIE Google/HYPD auf (HYPD gibt es nur in Sitzungen). Die Sitzung fuehrt die Abfragen aus automation/ads_wache_gaql.json aus,
speichert das Ergebnis als JSON (Schema dort unter eingabe_schema; GAQL-Zeilen flach oder verschachtelt, cost_micros oder cost_chf) und uebergibt die Datei.
Es schreibt nichts (weder Shop noch Konto noch Repo). Pause-Entwuerfe sind nur TEXT fuer google_ads_draft_*; approve/apply nur auf Betreiber-Wort.

  python3 automation/ads_wache_auswerten.py DATEI.json   Auswerten. Exit 0 = ok, 1 = ⚠️ (Stopp/Entwurf noetig), 2 = unklar (Eingabe leer/kaputt)
  python3 automation/ads_wache_auswerten.py --selbsttest  Koeder + Gegenproben + Grenzwerte (kein Netz, schreibt nichts)
  python3 automation/ads_wache_auswerten.py --mutation    Mutationsprobe: jede absichtlich kaputte Variante MUSS den Selbsttest brechen
"""
import copy
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG_PFAD = os.path.join(REPO, "automation", "ads_wache_gaql.json")
KONTO = "7198263241"


def lade_cfg():
    with open(CFG_PFAD, encoding="utf-8") as f:
        return json.load(f)


# ---------- Eingabe glaetten ----------
def _get(row, *pfade):
    """Liest den ersten vorhandenen Pfad; flach ('campaign.id') oder verschachtelt ({'campaign': {'id':…}}), snake oder camel."""
    for p in pfade:
        if p in row:
            return row[p]
        cur = row
        ok = True
        for teil in p.split("."):
            if isinstance(cur, dict):
                kamel = re.sub(r"_([a-z])", lambda m: m.group(1).upper(), teil)
                if teil in cur:
                    cur = cur[teil]
                elif kamel in cur:
                    cur = cur[kamel]
                else:
                    ok = False
                    break
            else:
                ok = False
                break
        if ok:
            return cur
    return None


def _zahl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def _chf(row):
    mikro = _get(row, "cost_micros", "metrics.cost_micros")
    if mikro is not None:
        return _zahl(mikro) / 1_000_000.0
    return _zahl(_get(row, "cost_chf", "cost"))


def glatt_kampagne(r):
    return {
        "id": str(_get(r, "id", "campaign.id") or ""),
        "name": _get(r, "name", "campaign.name") or "",
        "status": str(_get(r, "status", "campaign.status") or "ENABLED").upper(),  # fehlt der Status: fail-closed wie ENABLED
        "start": _get(r, "start_date", "campaign.start_date"),
        "chf": _chf(r),
        "klicks": _zahl(_get(r, "clicks", "metrics.clicks")),
        "impr": _zahl(_get(r, "impressions", "metrics.impressions")),
        "conv": _zahl(_get(r, "conversions", "metrics.conversions")),
    }


def glatt_produkt(r):
    c = _get(r, "conversions", "metrics.conversions")
    a = _get(r, "all_conversions", "metrics.all_conversions")
    return {
        "kid": str(_get(r, "kampagne_id", "campaign.id") or ""),
        "item": str(_get(r, "item_id", "segments.product_item_id") or ""),
        "chf": _chf(r),
        "klicks": _zahl(_get(r, "clicks", "metrics.clicks")),
        # «Warenkorb» = alle Conversion-Aktionen (auch sekundaere); fehlt all_conversions, zaehlt conversions
        "conv": max(_zahl(c), _zahl(a)),
    }


def glatt_term(r):
    return {
        "kid": str(_get(r, "kampagne_id", "campaign.id") or ""),
        "term": str(_get(r, "term", "search_term_view.search_term") or "").lower(),
        "chf": _chf(r),
        "klicks": _zahl(_get(r, "clicks", "metrics.clicks")),
    }


def _zeit(s):
    if not s:
        return None
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _treffer(term, woerter, mut=None):
    for w in woerter:
        w = w.lower()
        if mut == "ohne_wortgrenze":
            if w in term:
                return w
        elif re.search(r"(?<![0-9a-zäöüß])" + re.escape(w) + r"(?![0-9a-zäöüß])", term):
            return w
    return None


# ---------- die Entscheidung ----------
def bewerte(daten, cfg=None, mut=None):
    """Gibt (zeilen, exit) zurueck. zeilen[0] ist die «ADS: …»-Zeile, der Rest sind Befunde/Pause-Entwuerfe. mut = nur fuer die Mutationsprobe."""
    cfg = cfg or lade_cfg()
    s = cfg["schwellen"]
    mf = cfg["muellfilter"]
    if not isinstance(daten, dict) or not daten.get("kampagnen"):
        return ["ADS: unklar — keine Kampagnenzeilen in der Eingabe (Abfrage «kampagne» aus ads_wache_gaql.json leer oder nicht gelaufen)"], 2
    stand = _zeit(daten.get("stand")) or datetime.now(timezone.utc)
    kamp = [glatt_kampagne(r) for r in daten["kampagnen"]]
    prod = [glatt_produkt(r) for r in daten.get("produkte") or []]
    terme = [glatt_term(r) for r in daten.get("suchbegriffe") or []]
    kauf = daten.get("kauf_aktion") if isinstance(daten.get("kauf_aktion"), dict) else None
    warn, draft = [], []
    namen = {k["id"]: k["name"] or k["id"] for k in kamp}
    laufend = {k["id"] for k in kamp if (k["status"] == "ENABLED" or mut == "ignoriere_status")}

    def ge(a, b):
        return a > b if mut == "gt_statt_ge" else a >= b

    # 1. Kampagne ohne Kauf
    for k in kamp:
        conv = 0.0 if mut == "ignoriere_conv" else k["conv"]
        if k["id"] in laufend and ge(k["chf"], s["kampagne_ohne_kauf_chf"]) and conv <= 0:
            warn.append(f"Kampagne «{k['name']}» ({k['id']}) CHF {k['chf']:.2f} ohne Kauf (Grenze {s['kampagne_ohne_kauf_chf']})")
            draft.append(f"PAUSE-ENTWURF: google_ads_draft_status_changes, Konto {KONTO}, Kampagne {k['id']} «{k['name']}» → PAUSED. "
                         f"Grund: CHF {k['chf']:.2f} Kosten, {int(k['klicks'])} Klicks, 0 Kaeufe (Stopp-Regel CHF {s['kampagne_ohne_kauf_chf']}). Nur Entwurf; approve/apply erst auf Betreiber-Wort.")
    # 2. Produkt ohne Warenkorb
    ohne = {}
    for p in prod:
        conv = 0.0 if mut == "ignoriere_conv" else p["conv"]
        if (p["kid"] in laufend or not p["kid"]) and ge(p["chf"], s["produkt_ohne_warenkorb_chf"]) and conv <= 0 and p["item"]:
            ohne.setdefault(p["kid"], []).append(p)
    for kid, liste in ohne.items():
        liste.sort(key=lambda p: -p["chf"])
        summe = sum(p["chf"] for p in liste)
        warn.append(f"{len(liste)} Produkt(e) in «{namen.get(kid, kid or '?')}» je ≥ CHF {s['produkt_ohne_warenkorb_chf']} ohne Warenkorb (zusammen CHF {summe:.2f})")
        ids = ", ".join(f"{p['item']} (CHF {p['chf']:.2f}, {int(p['klicks'])} Kl.)" for p in liste[:10])
        draft.append(f"PAUSE-ENTWURF: google_ads_draft_product_group_changes, Konto {KONTO}, Kampagne {kid or '?'}: item_id ausschliessen: {ids}. "
                     f"Grund: ≥ CHF {s['produkt_ohne_warenkorb_chf']} Kosten, 0 Conversions. Nur Entwurf.")
    # 3. Suchbegriffe: Marken-/Muellanteil je Kampagne
    for kid in sorted({t["kid"] for t in terme}):
        mine = [t for t in terme if t["kid"] == kid]
        gesamt = sum(t["chf"] for t in mine)
        if gesamt <= 0:
            continue
        schlecht, treffer = 0.0, {}
        for t in mine:
            w = _treffer(t["term"], mf["marken"] + mf["muell"], mut)
            if w:
                schlecht += t["chf"]
                treffer[w] = treffer.get(w, 0.0) + t["chf"]
        anteil = schlecht / gesamt
        if kid in laufend and ge(anteil, s["marken_anteil_max"]):
            top = ", ".join(f"{w} (CHF {c:.2f})" for w, c in sorted(treffer.items(), key=lambda x: -x[1])[:8])
            warn.append(f"{anteil * 100:.0f} % der Suchbegriff-Kosten in «{namen.get(kid, kid)}» gehen an Marken-/Muellbegriffe (Grenze {s['marken_anteil_max'] * 100:.0f} %)")
            draft.append(f"NEGATIV-ENTWURF: google_ads_draft_negative_keyword_list_changes, Konto {KONTO}, Kampagne {kid}: PHRASE ergaenzen: {', '.join(sorted(treffer))}. "
                         f"Kosten bisher: {top}. Hilft das nicht → Kampagne pausieren (Entwurf google_ads_draft_status_changes). Nur Entwurf.")
    # 4. Laufzeit
    for k in kamp:
        st = _zeit(k["start"])
        if k["id"] in laufend and st and stand - st >= timedelta(days=s["laufzeit_max_tage"]):
            warn.append(f"Kampagne «{k['name']}» laeuft seit {str(k['start'])[:10]} ≥ {s['laufzeit_max_tage']} Tage (Laufzeitgrenze, Urteil faellig)")
            draft.append(f"PAUSE-ENTWURF: google_ads_draft_status_changes, Konto {KONTO}, Kampagne {k['id']} «{k['name']}» → PAUSED. Grund: Laufzeit 14 Tage erreicht, Urteil je Produkt faellig. Nur Entwurf.")
    # 5. Tracking der Aktion «Kauf»
    tinfo = "Kauf-Aktion nicht gelesen"
    if kauf is None:
        if laufend:
            warn.append("Aktion «Kauf» nicht gelesen (Abfrage kauf_aktion fehlt) — Tracking unbewiesen")
    else:
        lr = _zeit(kauf.get("last_received"))
        tinfo = "Kauf-Aufruf zuletzt " + (lr.strftime("%d.%m. %H:%M UTC") if lr else "nie") + \
                ", Kauf zugeordnet " + (str(kauf.get("last_conversion"))[:16] if kauf.get("last_conversion") else "nie")
        if laufend and lr is None:
            warn.append("Aktion «Kauf» hat nie einen Aufruf empfangen, waehrend eine Kampagne laeuft (Tracking kaputt)")
        elif laufend and lr and stand - lr > timedelta(hours=s["tracking_alter_max_stunden"]):
            warn.append(f"Aktion «Kauf»: letzter Aufruf vor {int((stand - lr).total_seconds() // 3600)} h (> {s['tracking_alter_max_stunden']} h) — Tag pruefen")
    chf = sum(k["chf"] for k in kamp)
    kl = int(sum(k["klicks"] for k in kamp))
    cv = sum(k["conv"] for k in kamp)
    lauf = len(laufend)
    kopf = f"{len(kamp)} Kampagnen ({lauf} laufen), CHF {chf:.2f}, {kl} Klicks, {cv:g} Kaeufe; {tinfo}"
    if warn:
        return [f"ADS: ⚠️ {kopf} — " + "; ".join(warn)] + draft, 1
    return [f"ADS: ✅ {kopf}"], 0


def auswerten_datei(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            daten = json.load(f)
    except (OSError, ValueError) as e:
        return [f"ADS: unklar — Eingabe nicht lesbar ({type(e).__name__})"], 2
    return bewerte(daten)


# ---------- Selbsttest ----------
def _k(id_="24637553211", chf=0.0, conv=0.0, status="ENABLED", start="2026-12-17", klicks=10):
    return {"id": id_, "name": "Test " + id_, "status": status, "start_date": start, "cost_micros": int(chf * 1_000_000), "clicks": klicks, "impressions": 500, "conversions": conv}


def _p(chf, conv=0.0, item="shopify_ZZ_1_2", kid="24637553211", allc=None):
    r = {"kampagne_id": kid, "item_id": item, "cost_micros": int(chf * 1_000_000), "clicks": 5, "conversions": conv}
    if allc is not None:
        r["all_conversions"] = allc
    return r


def _t(term, chf, kid="24637553211"):
    return {"kampagne_id": kid, "term": term, "cost_micros": int(chf * 1_000_000), "clicks": 3}


JETZT = "2026-12-18T10:00:00Z"
GUT = {"last_received": "2026-12-18T08:00:00Z", "last_conversion": None}


def _d(**kw):
    d = {"stand": JETZT, "kampagnen": [_k()], "kauf_aktion": GUT}
    d.update(kw)
    return d


def suite(cfg=None, mut=None):
    """Alle Koeder/Gegenproben. Gibt die Liste der Fehlschlaege zurueck (leer = alles stimmt)."""
    cfg = cfg or lade_cfg()
    fehler = []

    def pruefe(name, daten, soll_exit, enthaelt=None, nicht=None):
        zeilen, ex = bewerte(daten, cfg, mut)
        text = "\n".join(zeilen)
        if ex != soll_exit:
            fehler.append(f"{name}: Exit {ex} ≠ {soll_exit}")
        if enthaelt and enthaelt not in text:
            fehler.append(f"{name}: fehlt «{enthaelt}»")
        if nicht and nicht in text:
            fehler.append(f"{name}: unerwartet «{nicht}»")
        if not zeilen[0].startswith("ADS:"):
            fehler.append(f"{name}: erste Zeile beginnt nicht mit ADS:")

    # Kampagne: Koeder, Gegenprobe, Grenze, pausiert
    pruefe("K1 CHF 31 ohne Conversion → ⚠️", _d(kampagnen=[_k(chf=31)]), 1, "⚠️")
    pruefe("K1b Pause-Entwurf nennt die Kampagne", _d(kampagnen=[_k(chf=31)]), 1, "google_ads_draft_status_changes")
    pruefe("K2 CHF 31 MIT Conversion → ok", _d(kampagnen=[_k(chf=31, conv=1)]), 0, "✅")
    pruefe("K3 CHF 29.99 → ok (unter Grenze)", _d(kampagnen=[_k(chf=29.99)]), 0, "✅")
    pruefe("K4 CHF 30.00 → ⚠️ (Grenze zaehlt)", _d(kampagnen=[_k(chf=30.0)]), 1, "⚠️")
    pruefe("K5 pausierte Kampagne CHF 31 → ok", _d(kampagnen=[_k(chf=31, status="PAUSED")], kauf_aktion=None), 0, "✅")
    pruefe("K6 Status fehlt → wie ENABLED (fail-closed)", _d(kampagnen=[{**_k(chf=31), "status": None}]), 1, "⚠️")
    # Produkt
    pruefe("P1 Produkt CHF 8 ohne Warenkorb → ⚠️", _d(kampagnen=[_k(chf=8)], produkte=[_p(8.0)]), 1, "item_id ausschliessen")
    pruefe("P2 Produkt CHF 7.99 → ok", _d(kampagnen=[_k(chf=8)], produkte=[_p(7.99)]), 0, "✅")
    pruefe("P3 Produkt CHF 12 mit Warenkorb (all_conversions) → ok", _d(kampagnen=[_k(chf=12)], produkte=[_p(12, 0, allc=1)]), 0, "✅")
    # Suchbegriffe
    pruefe("S1 40 % Marke → ⚠️", _d(suchbegriffe=[_t("apple watch armband", 4), _t("perlenkette damen", 6)]), 1, "NEGATIV-ENTWURF")
    pruefe("S2 10 % Marke → ok", _d(suchbegriffe=[_t("casio uhr", 1), _t("perlenkette damen", 9)]), 0, "✅")
    pruefe("S3 Wortgrenze: «christmas» ist nicht «christ»", _d(suchbegriffe=[_t("christmas schmuck", 9), _t("perlenkette", 1)]), 0, "✅")
    pruefe("S4 Muell «echtgold» zaehlt", _d(suchbegriffe=[_t("kette echtgold 585", 5), _t("fusskette", 5)]), 1, "echtgold")
    # Laufzeit
    pruefe("L1 14 Tage Laufzeit → ⚠️", _d(kampagnen=[_k(start="2026-12-04")]), 1, "Laufzeit")
    pruefe("L2 13 Tage → ok", _d(kampagnen=[_k(start="2026-12-05")]), 0, "✅")
    # Tracking
    pruefe("T1 nie ein Aufruf bei laufender Kampagne → ⚠️", _d(kauf_aktion={"last_received": None, "last_conversion": None}), 1, "nie einen Aufruf")
    pruefe("T2 Aufruf 5 Tage alt → ⚠️", _d(kauf_aktion={"last_received": "2026-12-13T08:00:00Z", "last_conversion": None}), 1, "Tag pruefen")
    pruefe("T3 Aktion nicht gelesen bei laufender Kampagne → ⚠️", _d(kauf_aktion=None), 1, "nicht gelesen")
    # Eingabeform
    nested = {"stand": JETZT, "kampagnen": [{"campaign": {"id": "24648692050", "name": "N", "status": "ENABLED", "startDate": "2026-12-17"}, "metrics": {"costMicros": "31000000", "clicks": "9", "conversions": 0}}], "kauf_aktion": GUT}
    pruefe("E1 verschachtelte GAQL-Zeile (camelCase, Strings) → ⚠️", nested, 1, "24648692050")
    pruefe("E2 leere Eingabe → unklar (2)", {"kampagnen": []}, 2, "unklar")
    pruefe("E3 kein Objekt → unklar (2)", [], 2, "unklar")
    return fehler


def selbsttest():
    cfg = lade_cfg()
    f = suite(cfg)
    # Datei-Weg + Exit-Codes ueber auswerten_datei
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "e.json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(_d(kampagnen=[_k(chf=31)]), fh)
        z, ex = auswerten_datei(p)
        if ex != 1 or not z[0].startswith("ADS: ⚠️"):
            f.append(f"Datei-Weg: {ex} {z[0][:40]}")
        z, ex = auswerten_datei(os.path.join(td, "fehlt.json"))
        if ex != 2:
            f.append("Datei fehlt → muss 2 sein")
    # Konfig-Sanity: die Schwellen stimmen mit den Berichten ueberein (Schmuck §5)
    s = cfg["schwellen"]
    if (s["kampagne_ohne_kauf_chf"], s["produkt_ohne_warenkorb_chf"], s["laufzeit_max_tage"]) != (30, 8, 14):
        f.append("Schwellen weichen von GOOGLE-ADS-SCHMUCK-1712.md §5 ab")
    if not {"24637553211", "24648692050"} <= set(cfg["kampagnen"].values()):
        f.append("Kampagnen-IDs fehlen in der Konfig")
    if f:
        print("⚠️ ADS-WACHE Selbsttest: " + "; ".join(f))
        return 1
    print("ADS-WACHE Selbsttest OK (Koeder + Gegenproben + Grenzwerte + Eingabeformen)")
    return 0


MUTANTEN = [
    ("Kampagnen-Grenze 30→300", lambda c: c["schwellen"].update(kampagne_ohne_kauf_chf=300), None),
    ("Produkt-Grenze 8→80", lambda c: c["schwellen"].update(produkt_ohne_warenkorb_chf=80), None),
    ("Marken-Anteil 0.30→2", lambda c: c["schwellen"].update(marken_anteil_max=2), None),
    ("Laufzeit 14→999", lambda c: c["schwellen"].update(laufzeit_max_tage=999), None),
    ("Tracking-Alter 72→99999 h", lambda c: c["schwellen"].update(tracking_alter_max_stunden=99999), None),
    ("Markenliste leer", lambda c: c["muellfilter"].update(marken=[], muell=[]), None),
    ("Conversions ignoriert", lambda c: None, "ignoriere_conv"),
    ("Status ignoriert (pausierte zaehlen)", lambda c: None, "ignoriere_status"),
    ("> statt >= an der Grenze", lambda c: None, "gt_statt_ge"),
    ("Suchbegriff ohne Wortgrenze", lambda c: None, "ohne_wortgrenze"),
]


def mutation():
    cfg0 = lade_cfg()
    if suite(cfg0):
        print("⚠️ ADS-WACHE Mutation: der unveraenderte Selbsttest ist schon rot")
        return 1
    ueberlebt = []
    for name, aendere, mut in MUTANTEN:
        c = copy.deepcopy(cfg0)
        aendere(c)
        if not suite(c, mut):
            ueberlebt.append(name)
    if ueberlebt:
        print("⚠️ ADS-WACHE Mutation: ueberlebende Mutanten (Selbsttest zu schwach): " + "; ".join(ueberlebt))
        return 1
    print(f"ADS-WACHE Mutation OK: {len(MUTANTEN)} von {len(MUTANTEN)} Mutanten vom Selbsttest erkannt")
    return 0


def main(argv):
    if len(argv) > 1 and argv[1] == "--selbsttest":
        return selbsttest()
    if len(argv) > 1 and argv[1] == "--mutation":
        return mutation()
    if len(argv) < 2:
        print(__doc__)
        return 2
    zeilen, ex = auswerten_datei(argv[1])
    print("\n".join(zeilen))
    return ex


if __name__ == "__main__":
    sys.exit(main(sys.argv))
