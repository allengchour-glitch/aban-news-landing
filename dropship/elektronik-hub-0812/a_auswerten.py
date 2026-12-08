#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""a_auswerten.py — Auftrag A «Mitglieder-Analyse des Hubs Elektronik & Technik» (08.12.2026). NUR LESEN, kein Netz, schreibt nur a_mitglieder.json.

EINGANG (alles unter dropship/elektronik-hub-0812/ ausser dem grossen Export):
  katalog.json   Voll-Export (a_export.py, Scratchpad, unversioniert): alle Produkte mit status, productType, tags, createdAt, publishedAt, Online-Store-Stand, Google-Kategorie
  a_unterbaum.json   Menü-Teilbaum «Elektronik» (main-menu) mit den Regeln aller 94 Kollektionen (a_unterbaum.py)
  a_hauptmenue.json  alle 758 Kollektionen des Hauptmenüs mit Regeln (a_hauptmenue.py)
  sf_hub.json    Storefront-Paging des Hubs (a_storefront.py): die Menge, die der KUNDE sieht
  wache_messen.json  Ausgabe von tools/elektronik_filter_wache.py --messen --json (Zähler je Kollektion)

DEFINITIONEN (die Zahlen im Bericht hängen daran):
  sichtbar        status ACTIVE und im Onlineshop veröffentlicht (publishedOnPublication «Online Store»). Gemessen: alle 59'343 aktiven sind veröffentlicht.
  Hub-Mitglied    sichtbar UND mindestens einer der 13 Tag-Regeln (ODER), Vergleich ohne Gross/Klein (Shopify).
  Regel einer Kind-Kollektion  TAG EQUALS = Tag vorhanden (ohne Gross/Klein), TITLE CONTAINS = Teilstring im Titel (ohne Gross/Klein), ODER/UND wie gespeichert.
                  Gegenprobe: alle 94 Zähler stimmen mit dem Storefront-Zähler «Auf Lager» überein (0 Abweichungen).
  Waise (Teilbaum) Mitglied, das nach dem Schnitt aus dem Hub fällt UND in KEINER anderen der 93 Kollektionen des Menü-Teilbaums «Elektronik» steht (Hub selbst zählt nicht).
  Waise (Hauptmenü) wie oben, aber «in keiner anderen Kollektion des ganzen Hauptmenüs» (753 von 757 Kollektionen ausser dem Hub berechenbar: bestseller + premium-schmuck sind
                  manuell, babykleidung + 💎-premium-ab-chf-80 haben Kategorie-/Preis-Regeln → die Hauptmenü-Zahlen sind Obergrenzen).
  Schnitt «Regel entfernen»   ODER-Satz minus Regel(n).
  Schnitt «UND-Umbau»         Hub = Tag elektronik UND NICHT(Gruppe); Nebenwirkung: Mitglieder ohne Tag elektronik (nur sort-*-Regeln) fallen mit heraus.
"""
import collections
import datetime as dt
import itertools
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/a0812"
P_KATALOG = os.environ.get("A_KATALOG", os.path.join(SCR, "katalog.json"))
P_SF = os.environ.get("A_SF", os.path.join(SCR, "sf_hub.json"))
P_WACHE = os.environ.get("A_WACHE", os.path.join(SCR, "wache_messen.json"))
P_UNTER = os.path.join(HIER, "a_unterbaum.json")
P_MENUE = os.path.join(HIER, "a_hauptmenue.json")
P_AUS = os.path.join(HIER, "a_mitglieder.json")
HUB = "elektronik-technik"
GRENZE = 5000
RESERVE = 1000


def lade(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def zeit(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc) if s else None


def z(n):
    return f"{n:,}".replace(",", "'")


# ───────────── Regeln auswerten (Shopify-Semantik, gegen Storefront kalibriert) ─────────────
def trifft(p, r):
    c = r["condition"].lower()
    col, rel = r["column"], r["relation"]
    if col == "TAG":
        ist = c in p["_t"]
    elif col == "TITLE":
        ist = c in p["_ti"]
    elif col == "TYPE":
        ist = p["_ty"] == c
    else:
        raise ValueError(col)
    if rel in ("EQUALS", "CONTAINS"):
        return ist
    if rel in ("NOT_EQUALS", "NOT_CONTAINS"):
        return not ist
    raise ValueError(rel)


def mitglied(p, k):
    t = [trifft(p, r) for r in k["regeln"]]
    return any(t) if k["angewandt_oder"] else all(t)


def berechenbar(k):
    return bool(k.get("smart")) and all(r["column"] in ("TAG", "TITLE", "TYPE") for r in k["regeln"])


def ausdrueckbar(k):
    """Kann die Menge dieser Kollektion als Folge von NICHT-Bedingungen in einem UND-Satz verneint werden? ODER-Satz (jede Regel einzeln verneinbar) oder Einzelregel."""
    return berechenbar(k) and (k["angewandt_oder"] or len(k["regeln"]) == 1) and all(r["relation"] in ("EQUALS", "CONTAINS") for r in k["regeln"])


def bedingungen(k):
    return [(r["column"], r["relation"], r["condition"]) for r in k["regeln"]]


def bewerte(hub, neu):
    """neu: Prädikat auf Hub-Mitglieder → bleibt. Gibt Kennzahlen des Schnitts zurück."""
    bleibt = [p for p in hub if neu(p)]
    fall = [p for p in hub if not neu(p)]
    return {"bleibt": len(bleibt), "faellt_raus": len(fall), "waisen_teilbaum": sum(1 for p in fall if not p["_in"]),
            "waisen_hauptmenue": sum(1 for p in fall if not p["_menu"])}


def haupt():
    kat = lade(P_KATALOG)
    unter = lade(P_UNTER)
    menue = lade(P_MENUE)["kollektionen"]
    sf = lade(P_SF)
    wache = lade(P_WACHE)
    jetzt = zeit(kat["stand"])
    alle = kat["produkte"]
    out = {"stand_export": kat["stand"], "stand_unterbaum": unter["stand"], "stand_storefront": sf["stand"], "stand_wache": wache["stand"]}

    # ── sichtbar ──
    for p in alle:
        p["_t"] = {t.lower() for t in p["tags"]}
        p["_ti"] = p["title"].lower()
        p["_ty"] = (p["productType"] or "").lower()
    status = collections.Counter(p["status"] for p in alle)
    sicht = [p for p in alle if p["status"] == "ACTIVE" and p["os"]]
    out["export"] = {"produkte": len(alle), "status": dict(status), "aktiv_und_im_onlineshop": len(sicht),
                     "aktiv_aber_nicht_im_onlineshop": sum(1 for p in alle if p["status"] == "ACTIVE" and not p["os"]),
                     "vollstaendig": kat["vollstaendig"]}

    # ── Hub ──
    regeln = unter["hub"]["regeln"]
    ht = [r["condition"].lower() for r in regeln]
    assert all(r["column"] == "TAG" and r["relation"] == "EQUALS" for r in regeln) and unter["hub"]["angewandt_oder"]
    hub = [p for p in sicht if any(t in p["_t"] for t in ht)]
    for p in hub:
        p["_mask"] = sum(1 << i for i, t in enumerate(ht) if t in p["_t"])
    n_hub = len(hub)
    hub_ids = {p["id"] for p in hub}
    sf_ids = {n["id"] for n in sf["produkte"]}
    alle_mit_tag = sum(1 for p in alle if any(t in p["_t"] for t in ht))
    hub_wache = next(k for k in wache["kollektionen"] if k["handle"] == HUB)
    av = dict(next(f for f in hub_wache["filter"] if f["id"] == "filter.v.availability")["werte"])
    pt_sum = sum(c for _, c in next(f for f in hub_wache["filter"] if f["id"] == "filter.p.product_type")["werte"])
    out["kalibrierung_hub"] = {
        "hub_sichtbar_berechnet": n_hub, "storefront_paging": sf["eindeutig"], "mengen_differenz_nur_export": len(hub_ids - sf_ids),
        "mengen_differenz_nur_storefront": len(sf_ids - hub_ids), "wache_messen_produkte_summe_verfuegbarkeit": hub_wache["produkte"],
        "wache_auf_lager": av.get("Auf Lager"), "wache_nicht_vorraetig": av.get("Nicht vorrätig"), "wache_produkttyp_summe": pt_sum,
        "admin_productsCount_hub_alle_status": unter["hub"]["anzahl_admin"], "export_hub_tag_alle_status": alle_mit_tag,
        "hub_tag_nach_status": dict(collections.Counter(p["status"] for p in alle if any(t in p["_t"] for t in ht))),
        "deutung": ("Die Wache-Zahl (4'688) ist die SUMME der beiden Verfügbarkeits-Zähler; 44 Produkte stehen in «Auf Lager» UND «Nicht vorrätig» (einige Varianten ausverkauft) "
                    "und werden doppelt gezählt. Die Zahl der verschiedenen sichtbaren Produkte ist «Auf Lager» = Summe «Produkttyp» = Storefront-Paging = berechnet."),
    }

    # ── Teilbaum + Hauptmenü: Zugehörigkeit ──
    ks = [k for k in unter["kollektionen"] if k["handle"] != HUB]
    for k in ks:
        assert berechenbar(k), k["handle"]
    # Kalibrierung aller 94 Zähler gegen die Storefront
    wm = {k["handle"]: k for k in wache["kollektionen"] if not k.get("fehler")}
    kal = []
    for k in unter["kollektionen"]:
        n = sum(1 for p in sicht if mitglied(p, k))
        w = wm.get(k["handle"])
        auf = dict(next(f for f in w["filter"] if f["id"] == "filter.v.availability")["werte"]).get("Auf Lager", 0) if w else None
        kal.append((k["handle"], n, auf, w["produkte"] if w else None))
    out["kalibrierung_kollektionen"] = {"anzahl": len(kal), "abweichungen_gegen_auf_lager": sum(1 for h, n, a, s in kal if n != a),
                                        "abweichungen_gegen_wache_summe": sum(1 for h, n, a, s in kal if n != s),
                                        "summe_abweichung_wache_summe_minus_berechnet": sum((s or 0) - n for h, n, a, s in kal)}
    for p in hub:
        p["_in"] = {k["handle"] for k in ks if mitglied(p, k)}
    hk = []
    nicht_ber = []
    for h, k in menue.items():
        if h == HUB or k.get("fehler"):
            continue
        kk = {"handle": h, "regeln": k.get("regeln"), "angewandt_oder": k.get("angewandt_oder"), "smart": k.get("smart")}
        if berechenbar(kk):
            hk.append(kk)
        else:
            nicht_ber.append(h)
    for p in hub:
        p["_menu"] = {k["handle"] for k in hk if mitglied(p, k)}
    out["hauptmenue"] = {"kollektionen": len(menue), "berechenbar": len(hk), "nicht_berechenbar": nicht_ber}
    waisen_alle = [p for p in hub if not p["_in"]]
    out["hub_gesamt"] = {"sichtbar": n_hub, "in_keiner_anderen_teilbaum_kollektion": len(waisen_alle),
                         "davon_in_keiner_hauptmenue_kollektion": sum(1 for p in waisen_alle if not p["_menu"]),
                         "in_mindestens_einer": n_hub - len(waisen_alle)}

    # ── Zeitgrössen ──
    for p in hub:
        p["_c"] = zeit(p["createdAt"])
    t7 = jetzt - dt.timedelta(days=7)
    t24 = jetzt - dt.timedelta(hours=24)
    heute0 = jetzt.replace(hour=0, minute=0, second=0, microsecond=0)
    stunden_heute = max((jetzt - heute0).total_seconds() / 3600.0, 0.01)

    def rate(menge):
        n7 = sum(1 for p in menge if p["_c"] >= t7)
        n24 = sum(1 for p in menge if p["_c"] >= t24)
        nh = sum(1 for p in menge if p["_c"] >= heute0)
        return {"neu_7_tage": n7, "neu_24_h": n24, "neu_heute_seit_00_utc": nh, "pro_tag_7d": round(n7 / 7.0, 1), "pro_stunde_heute": round(nh / stunden_heute, 1)}

    def tage(bleibt, menge_bleibt):
        luft = GRENZE - bleibt
        r = rate(menge_bleibt)
        f = lambda x: None if x <= 0 else round(luft / x, 1)
        return {"luft_bis_5000": luft, "tage_bei_7d_schnitt": f(r["pro_tag_7d"]), "tage_bei_24h": f(r["neu_24_h"]), "tage_bei_heutigem_tempo": f(r["pro_stunde_heute"] * 24)}

    # ── Regeln ──
    reg = []
    for i, r in enumerate(regeln):
        t = r["condition"]
        mem = [p for p in hub if p["_mask"] >> i & 1]
        ein = [p for p in mem if p["_mask"] == (1 << i)]
        typ = collections.Counter(p["productType"] or "(leer)" for p in mem).most_common(6)
        typ_ein = collections.Counter(p["productType"] or "(leer)" for p in ein).most_common(6)
        gk = collections.Counter(p["g"] or "(leer)" for p in ein).most_common(5)
        reg.append({"regel": f"Tag = {t}", "tag": t, "mitglieder": len(mem), "anteil_hub_prozent": round(100.0 * len(mem) / n_hub, 1),
                    "einzig_durch_diese_regel": len(ein), "auch_ueber_andere_regel": len(mem) - len(ein),
                    "mit_tag_elektronik_zusaetzlich": sum(1 for p in mem if p["_mask"] & 1 and i != 0),
                    "typ_mitglieder": typ, "typ_einzig": typ_ein, "google_kategorie_einzig_top": gk, "google_kategorie_mitglieder_ebene3_top": collections.Counter(" > ".join((p["g"] or "(leer)").split(" > ")[:3]) for p in mem).most_common(4),
                    "entfernen": {"bleibt": n_hub - len(ein), "faellt_raus": len(ein), "waisen_teilbaum": sum(1 for p in ein if not p["_in"]),
                                  "waisen_hauptmenue": sum(1 for p in ein if not p["_menu"])},
                    "mitglieder_in_keiner_anderen_teilbaum_kollektion": sum(1 for p in mem if not p["_in"]),
                    "wachstum": rate(mem)})
    out["regeln"] = reg
    paare = collections.Counter()
    for p in hub:
        bits = [i for i in range(len(ht)) if p["_mask"] >> i & 1]
        for a, b in itertools.combinations(bits, 2):
            paare[(ht[a], ht[b])] += 1
    out["ueberlappung_paare"] = [{"a": a, "b": b, "gemeinsam": n} for (a, b), n in paare.most_common()]
    out["hub_tags_je_produkt"] = dict(collections.Counter(bin(p["_mask"]).count("1") for p in hub))
    gross = sorted(range(len(ht)), key=lambda i: -reg[i]["mitglieder"])[:5]
    out["ueberlappung_matrix_grosse_regeln"] = {"regeln": [ht[i] for i in gross],
                                                "matrix": [[sum(1 for p in hub if p["_mask"] >> i & 1 and p["_mask"] >> j & 1) for j in gross] for i in gross]}

    # ── Typen / Kategorien ──
    smart_handles = {"smartwatches-wearables", "smartwatches", "fitness-tracker-smartbands", "uhrenarmbaender-smartwatch", "smartwatch-zubehoer", "smarte-brillen-ki"}
    typen = []
    for t, n in collections.Counter(p["productType"] or "(leer)" for p in hub).most_common():
        mem = [p for p in hub if (p["productType"] or "(leer)") == t]
        typen.append({"typ": t, "mitglieder": n, "nur_ueber_tag_elektronik": sum(1 for p in mem if p["_mask"] == 1), "waisen_teilbaum": sum(1 for p in mem if not p["_in"]),
                      "waisen_hauptmenue": sum(1 for p in mem if not p["_menu"]), "im_smartwatch_teilbaum": sum(1 for p in mem if p["_in"] & smart_handles),
                      "neu_7_tage": sum(1 for p in mem if p["_c"] >= t7)})
    out["typen"] = typen
    out["google_kategorie_top"] = collections.Counter(p["g"] or "(leer)" for p in hub).most_common(25)
    gk2 = collections.Counter(" > ".join((p["g"] or "(leer)").split(" > ")[:3]) for p in hub)
    out["google_kategorie_ebene3"] = gk2.most_common(20)
    out["shopify_kategorie_ebene2"] = collections.Counter(" > ".join((p["kat"] or "(leer)").split(" > ")[:2]) for p in hub).most_common(20)
    out["google_kategorie_leer"] = sum(1 for p in hub if not p["g"])
    ein_el = [p for p in hub if p["_mask"] == 1]
    out["einzig_elektronik"] = {"mitglieder": len(ein_el), "typ": collections.Counter(p["productType"] for p in ein_el).most_common(8),
                                "google_kategorie_ebene3": collections.Counter(" > ".join((p["g"] or "(leer)").split(" > ")[:3]) for p in ein_el).most_common(12),
                                "waisen_teilbaum": sum(1 for p in ein_el if not p["_in"])}

    # ── Uhren ──
    uh = [p for p in hub if (p["productType"] or "") == "Uhren"]
    rx_zub = re.compile(r"^zifferblatt|zifferblatt für|\bleucht\w*[- ]zifferblatt|uhrwerk|uhrgehäuse|uhrenhalter|uhrenkronenschutz|ladeplatz|schutzschale|case für|(apple|pixel|galaxy) watch[ -]armband|armband (für|mit trendigen)", re.I)
    rx_smart = re.compile(r"smart|touchscreen|pulsmesser|pulsuhr|pager|schlafhilfe|bluetooth|kabellos|\bapp\b|herzfrequenz|blutdruck|\bgps\b|fitness|tracker", re.I)
    rx_sonst = re.compile(r"wanduhr|tischuhr|küchenuhr|stoppuhr|taschenradio|nixie|wecker", re.I)
    kl_streng, kl_klar, smart_titel, zubehoer = [], [], [], []
    for p in uh:
        if p["_in"] & smart_handles:
            continue
        kl_streng.append(p)
        if rx_zub.search(p["title"]):
            zubehoer.append(p)
        elif rx_smart.search(p["title"]) or {"anschluss-bluetooth", "such-smartband"} & p["_t"]:
            smart_titel.append(p)
        else:
            kl_klar.append(p)
    uhr_sonst = [p for p in kl_klar if rx_sonst.search(p["title"])]
    uhr_in = collections.Counter()
    for p in uh:
        for h in p["_in"]:
            uhr_in[h] += 1
    menue_uhren = collections.Counter()
    for p in kl_streng:
        for h in p["_menu"]:
            menue_uhren[h] += 1
    kategorie_uhr = [p for p in hub if "kategorie-uhr" in p["_t"]]
    out["uhren"] = {
        "typ_uhren_im_hub": len(uh), "davon_nur_ueber_regel_elektronik": sum(1 for p in uh if p["_mask"] == 1), "regel_ueber_die_sie_kommen": "Tag = elektronik (968 von 968, keine sort-Regel)",
        "im_smartwatch_teilbaum": sum(1 for p in uh if p["_in"] & smart_handles), "nicht_im_smartwatch_teilbaum": len(kl_streng),
        "davon_klassisch_ohne_smart_merkmal": len(kl_klar), "davon_titel_mit_smart_merkmal": len(smart_titel), "davon_uhren_zubehoer": len(zubehoer), "klassisch_davon_wand_tisch_stoppuhr_radio": len(uhr_sonst),
        "klassisch_waisen_teilbaum": sum(1 for p in kl_klar if not p["_in"]), "klassisch_waisen_hauptmenue": sum(1 for p in kl_klar if not p["_menu"]),
        "nicht_smartwatch_teilbaum_waisen_teilbaum": sum(1 for p in kl_streng if not p["_in"]),
        "nicht_smartwatch_teilbaum_waisen_hauptmenue": sum(1 for p in kl_streng if not p["_menu"]),
        "nicht_smartwatch_teilbaum_in_kollektion_uhren_des_hauptmenues": sum(1 for p in kl_streng if "uhren" in p["_menu"]),
        "nicht_smartwatch_teilbaum_andere_hauptmenue_kollektionen_top": menue_uhren.most_common(8),
        "typ_uhren_in_kollektionen_des_teilbaums": uhr_in.most_common(10),
        "tag_kategorie_uhr_im_hub": len(kategorie_uhr), "tag_kategorie_uhr_mit_anderem_typ": collections.Counter(p["productType"] for p in kategorie_uhr if p["productType"] != "Uhren").most_common(6),
        "google_kategorie_watches_im_hub": sum(1 for p in hub if (p["g"] or "").endswith("> Watches")),
        "google_kategorie_watch_bands_im_hub": sum(1 for p in hub if "Watch Bands" in (p["g"] or "") or "Watch Accessories" in (p["g"] or "")),
        "neu_7_tage_typ_uhren": sum(1 for p in uh if p["_c"] >= t7),
        "beispiele_titel_smart_merkmal": [p["title"] for p in smart_titel][:12], "beispiele_zubehoer": [p["title"] for p in zubehoer][:12], "beispiele_wand_tisch_stoppuhr": [p["title"] for p in uhr_sonst][:8],
        "definition": ("klassisch = Produkttyp «Uhren», in KEINER Kollektion des Smartwatch-Teilbaums (smartwatches-wearables, smartwatches, fitness-tracker-smartbands, "
                       "uhrenarmbaender-smartwatch, smartwatch-zubehoer, smarte-brillen-ki), Titel ohne Smart-/Fitness-/Tracker-/Bluetooth-/Pulsmerkmal und kein Uhren-Zubehör (Armband, Gehäuse …)."),
    }
    smart_kl = [p for p in kl_streng]  # alle Typ-Uhren ausserhalb des Smartwatch-Teilbaums
    try:   # zweite Zählung mit der Smart-Wortliste des Importers (automation/data/gruppenstempel_typ.json): kein Smartwatch-Teilbaum UND Titel ohne smart_wort
        rx_imp = re.compile(lade(os.path.join(os.path.dirname(os.path.dirname(HIER)), "automation", "data", "gruppenstempel_typ.json"))["smart_wort"], re.I)
        out["uhren"]["klassisch_nach_wortliste_des_importers"] = sum(1 for p in kl_streng if not rx_imp.search(p["title"]))
    except Exception as e:   # Wortliste nicht lesbar: nur die eigene Zählung
        out["uhren"]["klassisch_nach_wortliste_des_importers"] = None

    # ── Smartwatch-Familie + Menü-Familien ──
    fam = collections.OrderedDict()
    for k in unter["kollektionen"]:
        if k["handle"] == HUB:
            continue
        for pfad in k["pfade"]:
            teile = [t.strip() for t in pfad.split("›")]
            if len(teile) >= 2 and teile[0] == "Elektronik":   # Familie = Menüpunkt der zweiten Ebene samt seinen Unterpunkten (die Eltern-Kollektion zählt mit)
                fam.setdefault(teile[1], set()).add(k["handle"])
                break
    kmap = {k["handle"]: k for k in unter["kollektionen"]}
    familien = []
    for fname, hs in fam.items():
        ex = [h for h in hs if ausdrueckbar(kmap[h])]
        nicht = [h for h in hs if h not in ex]
        in_f = [p for p in hub if p["_in"] & hs]
        in_ex = [p for p in hub if p["_in"] & set(ex)]
        nur_f = [p for p in in_f if p["_in"] <= hs]
        conds = sorted({c for h in ex for c in bedingungen(kmap[h])})
        familien.append({"familie": fname, "kollektionen": len(hs), "handles": sorted(hs), "hub_mitglieder_in_familie": len(in_f), "davon_nur_in_dieser_familie": len(nur_f),
                         "ausschliessbar_mit_nicht_bedingungen": len(in_ex), "bedingungen_noetig": len(conds), "nicht_ausdrueckbar": nicht,
                         "neu_7_tage": sum(1 for p in in_ex if p["_c"] >= t7)})
    familien.sort(key=lambda f: -f["ausschliessbar_mit_nicht_bedingungen"])
    out["familien"] = familien

    # ── Kinder einzeln ──
    kinder = []
    for k in ks:
        mem = [p for p in hub if k["handle"] in p["_in"]]
        kinder.append({"handle": k["handle"], "titel": k["titel"], "regel": ("ODER" if k["angewandt_oder"] else "UND") + ": " + "; ".join(f"{c[0][0]}{'=' if c[1]=='EQUALS' else '~'}{c[2]}" for c in bedingungen(k))[:140],
                       "hub_mitglieder": len(mem), "davon_nur_in_diesem_kind": sum(1 for p in mem if p["_in"] == {k["handle"]}), "ausdrueckbar": ausdrueckbar(k)})
    kinder.sort(key=lambda x: -x["hub_mitglieder"])
    out["kinder"] = kinder

    # ── Wachstum ──
    tage_liste = [(jetzt - dt.timedelta(days=i)).date().isoformat() for i in range(7, -1, -1)]
    je_tag = {d: collections.Counter() for d in tage_liste}
    for p in hub:
        d = p["_c"].date().isoformat()
        if d in je_tag:
            je_tag[d]["_alle"] += 1
            for i, t in enumerate(ht):
                if p["_mask"] >> i & 1:
                    je_tag[d][t] += 1
    shop_neu = collections.defaultdict(collections.Counter)
    for p in alle:
        shop_neu[zeit(p["createdAt"]).date().isoformat()][p["status"]] += 1
    neu7 = [p for p in hub if p["_c"] >= t7]
    stunden = collections.Counter(p["_c"].strftime("%d.%m. %H") for p in hub if p["_c"] >= jetzt - dt.timedelta(hours=30))
    out["wachstum"] = {
        "export_zeit": kat["stand"], "tage_utc": tage_liste, "heute_ist_teilweise_bis_stunden": round(stunden_heute, 1),
        "neu_sichtbar_im_hub_je_tag": {d: je_tag[d].get("_alle", 0) for d in tage_liste},
        "neu_je_regel_und_tag": {t: {d: je_tag[d].get(t, 0) for d in tage_liste} for t in ht},
        "summe_7_tage": len(neu7), "summe_24_h": sum(1 for p in hub if p["_c"] >= t24), "summe_heute": sum(1 for p in hub if p["_c"] >= heute0),
        "neu_7_tage_nach_regel_maske": collections.Counter("+".join(ht[i] for i in range(len(ht)) if p["_mask"] >> i & 1) for p in neu7).most_common(),
        "neu_7_tage_nach_typ": collections.Counter(p["productType"] for p in neu7).most_common(),
        "neu_7_tage_top_tags": collections.Counter(t for p in neu7 for t in p["_t"]).most_common(14),
        "neu_7_tage_google_kategorie_top": collections.Counter(" > ".join((p["g"] or "(leer)").split(" > ")[-2:]) for p in neu7).most_common(12),
        "neu_7_tage_in_kollektionen_top": collections.Counter(h for p in neu7 for h in p["_in"]).most_common(8),
        "neu_7_tage_in_keiner_anderen_teilbaum_kollektion": sum(1 for p in neu7 if not p["_in"]),
        "neu_7_tage_im_smartwatch_teilbaum": sum(1 for p in neu7 if p["_in"] & smart_handles),
        "neu_pro_stunde_letzte_30h": sorted(stunden.items(), key=lambda kv: (kv[0][3:5], kv[0][6:8])),
        "neu_pro_stunde_und_typ_letzte_30h": {h: dict(collections.Counter(p["productType"] for p in hub if p["_c"].strftime("%d.%m. %H") == h and p["_c"] >= jetzt - dt.timedelta(hours=30))) for h in sorted(stunden, key=lambda s: (s[3:5], s[6:8]))},
        "erste_und_letzte_anlage_heute": [min((p["createdAt"] for p in hub if p["_c"] >= heute0), default=None), max((p["createdAt"] for p in hub if p["_c"] >= heute0), default=None)],
        "anlage_je_tag_nach_typ_7_tage": {d: dict(collections.Counter(p["productType"] for p in hub if p["_c"].date().isoformat() == d)) for d in tage_liste},
        "shopweit_neu_je_tag_status": {d: dict(shop_neu[d]) for d in sorted(shop_neu) if d >= tage_liste[0]},
        "hub_anteil_an_shopweit_neu_aktiv_prozent": {d: (round(100.0 * je_tag[d].get("_alle", 0) / shop_neu[d].get("ACTIVE", 1), 1) if shop_neu[d].get("ACTIVE") else None) for d in tage_liste},
        "hub_nach_anlage_monat": sorted(collections.Counter(p["_c"].strftime("%Y-%m") for p in hub).items()),
        "tempo_gesamt": rate(hub), "projektion_gesamt": tage(n_hub, hub),
        "hinweis": ("createdAt = Anlage des Produkts (die CJ-Importer legen aktiv an: publishedAt = createdAt bei allen 94 Neuen). Abgänge (Entwurf, Archiv, Tag-Wechsel) sind in einem "
                    "Schnappschuss nicht sichtbar: netto = brutto − Abgänge; das Netto misst a_storefront.py in zwei Läufen."),
    }

    # ── Szenarien: Regeln entfernen (alle 2^13 Teilmengen exakt) ──
    gruppen = collections.Counter((p["_mask"], bool(p["_in"]), bool(p["_menu"])) for p in hub)
    neu_mask = collections.Counter(p["_mask"] for p in hub if p["_c"] >= t7)
    nr = len(ht)
    alle_ts = []
    for s in range(1 << nr):  # s = Menge der ENTFERNTEN Regeln
        bleibt = fall = w_t = w_m = 0
        for (m, in_sub, in_menu), c in gruppen.items():
            if m & ~s:
                bleibt += c
            else:
                fall += c
                w_t += 0 if in_sub else c
                w_m += 0 if in_menu else c
        alle_ts.append((s, bleibt, fall, w_t, w_m))

    def namen(s):
        return [ht[i] for i in range(nr) if s >> i & 1]
    singles = [{"entfernt": namen(1 << i), **dict(zip(("bleibt", "faellt_raus", "waisen_teilbaum", "waisen_hauptmenue"), alle_ts[1 << i][1:]))} for i in range(nr)]
    out["szenarien_regeln"] = {"einzeln": singles}
    sort_alle = sum(1 << i for i in range(1, nr))
    sort_ohne_sh = sum(1 << i for i in range(1, nr) if ht[i] != "sort-smart-home-geraete")
    kombi = []
    for name, s in (("alle 12 sort-Regeln", sort_alle), ("alle sort-Regeln ausser smart-home-geraete", sort_ohne_sh), ("nur elektronik", 1), ("elektronik + alle 12 sort-Regeln", (1 << nr) - 1)):
        kombi.append({"entfernt": name, **dict(zip(("bleibt", "faellt_raus", "waisen_teilbaum", "waisen_hauptmenue"), alle_ts[s][1:]))})
    out["szenarien_regeln"]["kombinationen"] = kombi
    ohne_waise = [t for t in alle_ts if t[3] == 0 and t[0]]
    beste_ohne_waise = max(ohne_waise, key=lambda t: t[2])
    out["szenarien_regeln"]["beste_ohne_waisen_teilbaum"] = {"entfernt": namen(beste_ohne_waise[0]), "bleibt": beste_ohne_waise[1], "faellt_raus": beste_ohne_waise[2]}
    unter_4000 = [t for t in alle_ts if t[1] <= GRENZE - RESERVE and t[1] > 0]
    out["szenarien_regeln"]["teilmengen_gesamt"] = len(alle_ts)
    out["szenarien_regeln"]["teilmengen_mit_bleibt_höchstens_4000_und_mindestens_1"] = len(unter_4000)
    out["szenarien_regeln"]["alle_teilmengen_die_den_hub_auf_hoechstens_4000_bringen_enthalten_regel_elektronik"] = all(t[0] & 1 for t in unter_4000)
    out["szenarien_regeln"]["geringste_waisen_bei_bleibt_hoechstens_4000"] = min(((t[3], t[4], t[1], namen(t[0])) for t in unter_4000), default=None)
    out["szenarien_regeln"]["ohne_waisen_teilbaum_anzahl_teilmengen"] = len(ohne_waise)
    out["szenarien_regeln"]["ohne_waisen_teilbaum_max_faellt_raus"] = beste_ohne_waise[2]

    # ── Gruppen-Ausschlüsse (UND-Umbau: Tag elektronik UND NICHT Gruppe) ──
    base = lambda p: bool(p["_mask"] & 1)
    kandidaten = []
    n_ohne_tag = sum(1 for p in hub if not base(p))

    def kand(name, pred, wie, ausdr=True, zusatz=None, art="gruppe", hs=None):
        neu = lambda p: base(p) and not pred(p)
        grp = [p for p in hub if pred(p)]
        e = bewerte(hub, neu)
        isoliert = bewerte(hub, lambda p: not pred(p))
        bleibt_menge = [p for p in hub if neu(p)]
        d = {"gruppe": name, "art": art, "wie": wie, "ausdrueckbar": ausdr, "mitglieder_in_gruppe": len(grp),
             "typ_in_gruppe": collections.Counter(p["productType"] or "(leer)" for p in grp).most_common(4),
             "isoliert": isoliert,  # nur die Gruppe verlässt den Hub (Marker-Tag / Tag-Pflege am Produkt)
             "und_umbau": {**e, "nebenwirkung_mitglieder_ohne_tag_elektronik_ausserhalb_der_gruppe": sum(1 for p in hub if not base(p) and not pred(p)),
                           "tempo_bleibender": rate(bleibt_menge), "projektion": tage(e["bleibt"], bleibt_menge)},
             "neu_7_tage_in_gruppe": sum(1 for p in grp if p["_c"] >= t7),
             "nur_ueber_diese_kollektionen_erreichbar": (sum(1 for p in grp if p["_in"] <= hs) if hs else None)}
        if zusatz:
            d.update(zusatz)
        kandidaten.append(d)
        return d

    def fam_ex(fname):
        f = next(x for x in familien if x["familie"] == fname)
        return {h for h in f["handles"] if ausdrueckbar(kmap[h])}, f
    # Produkttypen
    for t in typen:
        if t["mitglieder"] >= 5 and t["typ"] != "(leer)":
            tt = t["typ"]
            kand(f"Produkttyp {tt}", lambda p, tt=tt: (p["productType"] or "") == tt, f"UND-Satz + Typ ≠ {tt}", art="typ")
    # Uhren-Gruppen (nicht als UND-Bedingung ausdrückbar: Typ ≠ Uhren trifft auch die 780 Smartwatch-Uhren → Marker-Tag oder Typ-Pflege nötig)
    kl_ids = {p["id"] for p in kl_klar}
    kl_str = {p["id"] for p in kl_streng}
    kand("klassische Uhren (Typ Uhren, kein Smartwatch-Merkmal, kein Zubehör)", lambda p: p["id"] in kl_ids, "Marker-Tag nötig (Typ ≠ Uhren träfe auch die Smartwatches)", ausdr=False, art="uhren")
    kand("Typ Uhren ausserhalb des Smartwatch-Teilbaums (klassisch + Zubehör + Smart-ähnlich)", lambda p: p["id"] in kl_str, "Marker-Tag nötig", ausdr=False, art="uhren")
    # Menü-Familien (Eltern-Kollektion + Unterpunkte)
    for f in familien:
        ex, _ = fam_ex(f["familie"])
        kand(f"Familie «{f['familie']}»", lambda p, ex=ex: bool(p["_in"] & ex), f"UND-Satz + {f['bedingungen_noetig']} NICHT-Bedingungen", zusatz={"kollektionen": f["kollektionen"]}, art="familie", hs=set(f["handles"]))
    # Kombinationen
    ex_sw, _ = fam_ex("Smartwatches & Wearables")
    ex_an, _ = fam_ex("Nach Anschluss")
    ex_hl, _ = fam_ex("Handy & Laden")
    kand("Kombi: Smartwatches-Familie + Typ Uhren", lambda p: bool(p["_in"] & ex_sw) or (p["productType"] or "") == "Uhren", "UND-Satz + 11 NICHT-Bedingungen + Typ ≠ Uhren", art="kombi")
    kand("Kombi: Smartwatches-Familie + Nach Anschluss", lambda p: bool(p["_in"] & (ex_sw | ex_an)), "UND-Satz + 17 NICHT-Bedingungen", art="kombi", hs=set(next(x for x in familien if x["familie"] == "Smartwatches & Wearables")["handles"]) | set(next(x for x in familien if x["familie"] == "Nach Anschluss")["handles"]))
    kand("Kombi: Smartwatches-Familie + Nach Anschluss + Handy & Laden", lambda p: bool(p["_in"] & (ex_sw | ex_an | ex_hl)), "UND-Satz + 25 NICHT-Bedingungen", art="kombi")
    kand("Kombi: Typ Uhren + Typ Gadget", lambda p: (p["productType"] or "") in ("Uhren", "Gadget"), "UND-Satz + Typ ≠ Uhren + Typ ≠ Gadget", art="kombi")
    # einzelne Kollektionen des Teilbaums (ab 60 Hub-Mitgliedern, als NICHT-Bedingung ausdrückbar)
    for k in kinder:
        if k["hub_mitglieder"] >= 60 and k["ausdrueckbar"]:
            hh = k["handle"]
            kand(f"Kollektion {hh}", lambda p, hh=hh: hh in p["_in"], f"UND-Satz + NICHT-Bedingungen von {hh}", art="kollektion", hs={hh})
    # einzelne Tags
    for tg in ("kategorie-uhr", "uhr", "uhren", "such-smartband", "trend", "neuheit", "auswahl-nachgeruestet", "sort-kinder-baby", "sort-spielfahrzeuge", "geschenkidee", "sort-uhrenarmbaender", "anschluss-bluetooth"):
        kand(f"Tag {tg}", lambda p, tg=tg: tg in p["_t"], f"UND-Satz + Tag ≠ {tg}", art="tag")
    kandidaten.sort(key=lambda d: -d["und_umbau"]["faellt_raus"])
    out["gruppen_kandidaten"] = kandidaten
    out["umbau_basis"] = {"regel": "UND[Tag = elektronik]", **bewerte(hub, base), "mitglieder_ohne_tag_elektronik": n_ohne_tag,
                          "waisen_teilbaum_dieser": sum(1 for p in hub if not base(p) and not p["_in"]),
                          "waisen_titel": [p["title"] for p in hub if not base(p) and not p["_in"]][:5],
                          "typ_dieser_mitglieder": collections.Counter(p["productType"] for p in hub if not base(p)).most_common(5)}

    # ── Greedy: Waisen-freie Ausschlüsse (Teilbaum-Kollektionen/Familien) bis Zielgrösse ──
    pool = []
    for k in kinder:
        if k["ausdrueckbar"] and k["hub_mitglieder"] > 0:
            pool.append((f"Kollektion {k['handle']}", {p["id"] for p in hub if k["handle"] in p["_in"]}))
    for f in familien:
        ex, _ = fam_ex(f["familie"])
        pool.append((f"Familie «{f['familie']}»", {p["id"] for p in hub if p["_in"] & ex}))
    basis_ids = {p["id"] for p in hub if base(p)}
    greedy = {}
    for ziel in (4000, 3500, 3000):
        gewaehlt, weg = [], set()
        while len(basis_ids - weg) > ziel:
            beste = max(pool, key=lambda x: len((x[1] & basis_ids) - weg))
            gewinn = len((beste[1] & basis_ids) - weg)
            if gewinn <= 0:
                break
            gewaehlt.append((beste[0], gewinn))
            weg |= beste[1]
        rest = [p for p in hub if p["id"] in basis_ids and p["id"] not in weg]
        e = bewerte(hub, lambda p: p["id"] in basis_ids and p["id"] not in weg)
        greedy[str(ziel)] = {"schritte": gewaehlt, **e, "tempo_bleibender": rate(rest), "projektion": tage(e["bleibt"], rest)}
    out["greedy_waisenfrei"] = greedy

    # ── Top-8 (aus den berechneten Kennzahlen gebaut, nichts von Hand eingetippt) ──
    def kd(name):
        return next(d for d in kandidaten if d["gruppe"] == name)

    def dez(x):
        return "–" if x is None else str(x).replace(".", ",")

    def zeile(d):
        u, i = d["und_umbau"], d["isoliert"]
        w = "0 Waisen" if i["waisen_teilbaum"] == 0 else f"{i['waisen_teilbaum']} Waisen im Teilbaum Elektronik / {i['waisen_hauptmenue']} im Hauptmenü"
        t24 = u["projektion"]["tage_bei_24h"]
        nur = d.get("nur_ueber_diese_kollektionen_erreichbar")
        w = w + (f"; davon {z(nur)} nur über die Kollektionen der Gruppe selbst erreichbar" if nur else "")
        return (f"{d['gruppe']}: Hub −{z(u['faellt_raus'])} → bleibt {z(u['bleibt'])} (die Gruppe selbst −{z(i['faellt_raus'])}, dazu {z(u['faellt_raus'] - i['faellt_raus'])} ohne Tag elektronik durch den UND-Umbau); "
                f"{w}; Weg: {d['wie']}; 5'000 bei {dez(t24)} Tagen (24-h-Tempo)")
    kz = {r["entfernt"][0]: r for r in singles if len(r["entfernt"]) == 1}
    el = kz["elektronik"]
    sort12 = next(k for k in kombi if k["entfernt"] == "alle 12 sort-Regeln")
    top = [zeile(kd("Kombi: Smartwatches-Familie + Nach Anschluss")), zeile(kd("Familie «Nach Anschluss»")), zeile(kd("Familie «Smartwatches & Wearables»")),
           zeile(kd("Kollektion elektronik-kleinteile")), zeile(kd("Produkttyp Gadget")), zeile(kd("Produkttyp Uhren"))]
    top.append(f"Regel «elektronik» entfernen (ODER-Satz bleibt, Hub = nur die 12 sort-Regeln): Hub −{z(el['faellt_raus'])} → bleibt {z(el['bleibt'])}; {el['waisen_teilbaum']} Waisen im Teilbaum Elektronik / {el['waisen_hauptmenue']} im Hauptmenü — jede der {z(out['szenarien_regeln']['teilmengen_mit_bleibt_höchstens_4000_und_mindestens_1'])} Regel-Teilmengen, die den Hub auf höchstens 4'000 bringt, enthält diese Regel")
    top.append(f"alle 12 sort-Regeln entfernen (Hub = nur Tag elektronik): Hub −{z(sort12['faellt_raus'])} → bleibt {z(sort12['bleibt'])}; {sort12['waisen_teilbaum']} Waise (sort-smart-home-geraete; ohne diese Regel −{z(out['szenarien_regeln']['beste_ohne_waisen_teilbaum']['faellt_raus'])}, 0 Waisen) — reicht allein nie")
    out["top8"] = top

    # ── Waisen: wer sind sie ──
    w_t = [p for p in hub if not p["_in"]]
    w_m = [p for p in hub if not p["_menu"]]
    cov = collections.Counter(h for p in w_t for h in p["_menu"])
    out["waisen_analyse"] = {
        "teilbaum": len(w_t), "typ": collections.Counter(p["productType"] or "(leer)" for p in w_t).most_common(8),
        "nach_anlage_monat": sorted(collections.Counter(p["_c"].strftime("%Y-%m") for p in w_t).items()), "davon_neu_7_tage": sum(1 for p in w_t if p["_c"] >= t7),
        "anteil_an_den_94_neuen_der_7_tage_prozent": round(100.0 * sum(1 for p in w_t if p["_c"] >= t7) / max(sum(1 for p in hub if p["_c"] >= t7), 1), 1),
        "deckung_im_hauptmenue_top": cov.most_common(12),
        "hauptmenue": len(w_m), "hauptmenue_typ": collections.Counter(p["productType"] or "(leer)" for p in w_m).most_common(5),
        "hauptmenue_nach_monat": sorted(collections.Counter(p["_c"].strftime("%Y-%m") for p in w_m).items()),
        "hauptmenue_beispiele": [p["title"] for p in w_m][:14],
    }

    # ── Gegenprobe (Shopify-eigene Zähler) und zweite Storefront-Messung ──
    gp = os.path.join(HIER, "a_gegenprobe.json")
    if os.path.exists(gp):
        g = lade(gp)
        out["gegenprobe_admin"] = {"stand": g["stand"], "kollektionen": len(g["kollektionen"]), "abweichungen": sum(1 for x in g["kollektionen"] if x["admin"] != x["berechnet"]), "waisen": g["waisen"]}
    p2 = os.environ.get("A_SF2", os.path.join(SCR, "sf_hub_3.json" if os.path.exists(os.path.join(SCR, "sf_hub_3.json")) else "sf_hub_2.json"))
    if os.path.exists(p2):
        s2 = lade(p2)
        a_ids, b_ids = sf_ids, {n["id"] for n in s2["produkte"]}
        out["storefront_zweite_messung"] = {"stand_1": sf["stand"], "stand_2": s2["stand"], "anzahl_1": len(a_ids), "anzahl_2": len(b_ids), "neu_dazu": len(b_ids - a_ids), "weg": len(a_ids - b_ids),
                                            "letzte_anlage_im_hub_createdAt": max(p["createdAt"] for p in hub)}
    out["quellen_der_neuware"] = [
        "automation/cj_category_fill.mjs Z. 318–323: Gruppe cjelektronik (Typ «Elektronik», CJ-Kategorien Charger, TV Sticks, Wearable Devices, Smart Wristbands, Smart Watches, Action Cameras, Projectors, Speakers, Earphones, Microphones, Power Bank, Holders & Stands, SSD, USB Flash Drives, Memory Cards, External Hard Drives, Gamepads, Handheld Game Players) und cjgadgets (Typ «Gadget») setzen die Tags elektronik+tech+gadget(+trend)+cj-real+dropship",
        "automation/cj_trending_import.mjs Z. 148–153: dieselben beiden Gruppen mit zusätzlichem Tag neuheit",
        "automation/gruppenstempel_typ.mjs + automation/data/gruppenstempel_typ.json (Import in cj_category_fill.mjs Z. 37, Hinweis Z. 974): korrigiert nur den Typ (z. B. «Uhren» statt «Elektronik»), «Tag elektronik bleibt»; Bestand täglich über automation/gruppenstempel_typ.py",
        "automation/kategorie_rein_2.py (CFG Z. 106–245) setzt täglich die Regeln von handy-zubehoer (Tag kat-handy), buro-home-office (kat-buero) und sub-aroma-diffuser (kat-aroma) auf koll_regeln() zurück — das betrifft drei Kinder des Teilbaums, NICHT den Hub (`elektronik-technik` steht nicht in der CFG)",
        "kein Skript in automation/, tools/ oder dropship/*.mjs|py schreibt das ruleSet von elektronik-technik oder erzeugt die sort-*-Tags des Hubs (Suche nach «elektronik-technik», «sort-computer-maeuse», «sort-konsolen-zubehoer-ladestationen», collectionUpdate): "
        "ein Tageslauf überschreibt einen Schnitt am Hub-Regelsatz nach diesem Befund nicht; die Schreiber der sort-*-Tags sind im Sitzungszweig nicht auffindbar (Inhalte von origin/main nicht durchsucht)",
    ]
    out["fallen"] = [
        "Admin-Suche `tag:elektronik` ist ein TOKEN-Treffer: 4'511 aktive statt 4'443 (die Kollektionsregel «Tag gleich» ist exakt) — 68 Produkte tragen nur `sort-elektronik-kleinteile`. Nie `productsCount(tag:…)` als Mitgliederzahl einer Tag-Regel nehmen.",
        "Admin-Suche: `-collection_id:` und `collection_id:` werden in einer Abfrage MIT `tag:` ignoriert bzw. liefern 0 (gemessen 08.12. in allen API-Versionen 2024-10 bis unstable); mit `product_type:`/`status:` funktionieren sie. "
        "→ `automation/filtergrenze_reparieren.waisen_abfrage()` für TAG-Regeln (Hub-Regel `elektronik` ist eine) meldet dann alle Mitglieder als Waisen (fail-closed, kein Schnitt) oder, bei Positiv-Filter, 0; für Waisen-Prüfung dieses Hubs diese Export-Rechnung (a_auswerten.py) oder Typ-Abfragen verwenden.",
        "tools/elektronik_filter_wache.py `--messen`/`--pruefen`: «produkte» = Summe der beiden Verfügbarkeits-Zähler, zählt Produkte mit teils ausverkauften Varianten doppelt (Hub 44, in 35 der 94 Kollektionen zusammen 160). Verschiedene Produkte = «Auf Lager» = Summe «Produkttyp».",
        "automation/katalog_bulk.mjs liegt nur auf origin/main (nicht im Sitzungszweig) und liest nur status:active ohne createdAt/Veröffentlichung; tools/shop_gql.py gibt es nicht — Ersatz: automation/shop_gql.py (gleicher Code wie /tmp/shop_gql.py).",
        "Der grosse Export liegt bewusst unter dem Scratchpad, nicht unter dropship/: der Autocommitter nimmt `git add -A dropship/` in seinen Commit (57 MB).",
    ]

    with open(P_AUS + ".tmp", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=list)
    os.replace(P_AUS + ".tmp", P_AUS)
    print("geschrieben:", P_AUS)
    return out


if __name__ == "__main__":
    haupt()
