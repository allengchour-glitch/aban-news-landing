#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ads_wache_auswerten.py — rechenbare Stopp-Entscheidung der Google-Ads-Wache (17.12.2026; HYPD-Rohformat seit 21.12.2026).

WARUM: Seit 17.12. ~22:00 UTC koennen die Shopping-Kampagnen «Bessere Produkte 1712» (24637553211) und «Schmuck 1712» (24648692050) Geld kosten.
Die Stopp-Regeln standen nur als Satz im Bericht (GOOGLE-ADS-SCHMUCK-1712.md §5). Dieses Skript macht daraus eine Zeile «ADS: …» + Exit-Code.

21.12.2026 (Prüfer-Befund «blind für HYPD», nachgemessen mit echten HYPD-Antworten): HYPD google_ads_run_gaql liefert
{"googleAdsId", "result": {"columns", "rows"}, "truncated"} mit Feldern wie campaign__id, metrics__cost (FRANKEN, nicht Mikros) und
campaign__start_date_time («2026-12-17 22:15:12», Kontozeit Europe/Zurich). Das Skript las davon nichts: eine ENABLED-Kampagne mit CHF 31 ergab
«✅ … CHF 0.00», eine abgelehnte Abfrage brach mit Traceback ab, die Produktregel galt je Zeile. Seither:
  - HYPD-Antwort (Hülle) oder ihre Zeilen werden direkt gelesen; flache/verschachtelte GAQL-Zeilen und cost_micros gelten weiter.
  - Fehlt ein Pflichtfeld (Kampagnen-ID, Kosten, Klicks, Conversions, Artikel-ID), ist eine Zahl keine Zahl, liegen Kosten über CHF 10'000
    (Mikros?), hat HYPD die Abfrage abgelehnt (query_rejected) oder abgeschnitten (truncated), oder kommen genau LIMIT Zeilen zurück
    → «unklar», Exit 2. Nie still 0.
  - Produktregel je PRODUKT-ID: Kosten aller Zeilen und Varianten (Artikel-ID shopify_<land>_<produkt>_<variante>; HYPD teilt eine Artikel-ID
    zudem nach Titel in mehrere Zeilen) werden summiert, erst dann gilt die Schwelle. Kampagnenzeilen werden je Kampagne summiert.
  - Nur PAUSED/REMOVED gelten als ruhend; jeder andere Status (ENABLED, UNKNOWN, fehlt) zählt wie ENABLED. Zeiten ohne Zone = Kontozeit.
  - Laufzeit ab dem späteren von Kampagnenstart und «start» der Konfig (= Tag des letzten Einschaltens; nach einem Neustart dort setzen).

Das Skript ruft NIE Google/HYPD auf (HYPD gibt es nur in Sitzungen). Die Sitzung holt die Abfragen mit `--abfragen` (Datumsbereich eingesetzt;
HYPD lehnt offene Zeiträume ab), legt die HYPD-Antworten UNVERÄNDERT in EINE JSON-Datei (Schlüssel: ads_wache_gaql.json «eingabe_schema»)
und übergibt die Datei. Es schreibt nichts (weder Shop noch Konto noch Repo). Pause-Entwürfe sind nur TEXT für google_ads_draft_*; approve/apply nur
auf Betreiber-Wort.

  python3 automation/ads_wache_auswerten.py DATEI.json             Auswerten. Exit 0 = ok, 1 = ⚠️ (Stopp/Entwurf nötig), 2 = unklar (Eingabe leer/kaputt/unvollständig)
  python3 automation/ads_wache_auswerten.py --abfragen [JJJJ-MM-TT] die GAQL-Abfragen mit START (Konfig) bis HEUTE (ohne Angabe: heute in Kontozeit)
  python3 automation/ads_wache_auswerten.py --selbsttest           Köder + Gegenproben + Grenzwerte + echte HYPD-Antworten (kein Netz, schreibt nichts)
  python3 automation/ads_wache_auswerten.py --mutation             Mutationsprobe: jede absichtlich kaputte Variante MUSS den Selbsttest brechen
"""
import copy
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:                                   # ohne zoneinfo: fester Notbehelf in konto_zone()
    ZoneInfo = None

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG_PFAD = os.path.join(REPO, "automation", "ads_wache_gaql.json")
KONTO = "7198263241"
OBERGRENZE_CHF = 10000.0                              # Kosten darüber sind keine Franken (Mikros unter falschem Namen?) → unklar
RUHEND = ("PAUSED", "REMOVED")                        # nur diese Stati gelten als «läuft nicht»
_ZAHL_RE = re.compile(r"^\d+(?:\.\d+)?$")
_TAG_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SHOPIFY_ARTIKEL = re.compile(r"^shopify_[a-z]{2}_(\d+)_(\d+)$", re.I)   # Google-Artikel-ID der Shopify-App: Land, Produkt-ID, Varianten-ID
_PLATZHALTER = ("{START}", "{HEUTE}")
_BEREICH = "segments.date BETWEEN '{START}' AND '{HEUTE}'"


class Unlesbar(Exception):
    """Die Eingabe trägt ein Feld oder eine Zahl nicht eindeutig → «unklar» (Exit 2), nie still 0."""


def lade_cfg():
    with open(CFG_PFAD, encoding="utf-8") as f:
        return json.load(f)


def konto_zone(cfg):
    """Zeitzone des Kontos (HYPD liefert Zeiten ohne Zone in Kontozeit)."""
    name = cfg.get("zeitzone") or "Europe/Zurich"
    if ZoneInfo is not None:
        try:
            return ZoneInfo(name)
        except Exception:
            pass
    return timezone(timedelta(hours=1))               # Notbehelf ohne Zeitzonen-Datenbank: MEZ (Winter)


# ---------- Eingabe glätten ----------
def _flach(row, vor="", mut=None):
    """Zeile → {name: wert} mit Namen wie «campaign.id», «metrics.cost_micros». HYPD «campaign__id», GAQL «campaign.id»,
    verschachtelt {"campaign": {"id": …}} und camelCase («costMicros») ergeben denselben Namen."""
    aus = {}
    for k, v in row.items():
        k = str(k)
        if mut != "ohne_hypd":
            k = k.replace("__", ".")
        k = re.sub(r"(?<=[a-z0-9])([A-Z])", lambda m: "_" + m.group(1).lower(), k)
        name = f"{vor}.{k}" if vor else k
        if isinstance(v, dict):
            aus.update(_flach(v, name, mut))
        else:
            aus[name] = v
    return aus


def _hole(fl, *namen):
    """(gefunden, wert) des ersten vorhandenen Namens."""
    for n in namen:
        if n in fl:
            return True, fl[n]
    return False, None


def _zahl(wert, feld):
    """Zahl: int/float oder Text wie «22.85» (Microsoft/TikTok liefern Text). Fehlt sie, ist sie negativ, unendlich oder Text wie «1.68%» → Unlesbar."""
    if wert is None or (isinstance(wert, str) and not wert.strip()):
        raise Unlesbar(f"{feld} fehlt")
    if isinstance(wert, bool):
        raise Unlesbar(f"{feld}: «{wert}» ist keine Zahl")
    if isinstance(wert, (int, float)):
        x = float(wert)
    elif isinstance(wert, str) and _ZAHL_RE.match(wert.strip()):
        x = float(wert.strip())
    else:
        raise Unlesbar(f"{feld}: «{wert}» ist keine Zahl")
    if x != x or x in (float("inf"), float("-inf")) or x < 0:
        raise Unlesbar(f"{feld}: «{wert}» ist negativ oder keine endliche Zahl")
    return x


def _pflichtzahl(fl, wo, *namen):
    gefunden, wert = _hole(fl, *namen)
    if not gefunden:
        raise Unlesbar(f"{wo}: {namen[0]} fehlt (Spalte nicht abgefragt?)")
    return _zahl(wert, f"{wo}: {namen[0]}")


def _id(wert):
    if wert is None or isinstance(wert, bool):
        return ""
    if isinstance(wert, float) and wert.is_integer():
        wert = int(wert)
    return str(wert).strip()


def _chf(fl, wo, mut=None):
    """Kosten in Franken. HYPD: metrics.cost (schon Franken); GAQL: metrics.cost_micros (÷ 1'000'000); von Hand: cost_chf."""
    for name, teiler in (("metrics.cost_micros", 1e6), ("cost_micros", 1e6), ("metrics.cost", 1.0), ("cost_chf", 1.0), ("cost", 1.0)):
        if name in fl:
            chf = _zahl(fl[name], f"{wo}: {name}") / teiler
            if chf > OBERGRENZE_CHF and mut != "ohne_obergrenze":
                raise Unlesbar(f"{wo}: Kosten {chf:g} liegen über {OBERGRENZE_CHF:g} — Mikros statt Franken? (HYPD metrics__cost ist schon in Franken)")
            return chf
    if mut == "kosten_still_0":
        return 0.0
    raise Unlesbar(f"{wo}: Kosten fehlen (erwartet metrics__cost von HYPD oder cost_micros)")


def _zeit(s, zone=timezone.utc, mut=None, streng=False):
    """ISO-Zeit → UTC. Ohne Zone gilt `zone` (HYPD: «2026-12-16 20:56:35.018800» ist Kontozeit). Leer → None. streng: kein Zeittext → Unlesbar."""
    if s is None or (isinstance(s, str) and not s.strip()):
        return None
    try:
        t = datetime.fromisoformat(str(s).strip().replace("Z", "+00:00"))
    except ValueError:
        if streng:
            raise Unlesbar(f"«{s}» ist keine Zeit")
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc if mut == "naiv_utc" else zone)
    return t.astimezone(timezone.utc)


def _ist_huelle(wert):
    return isinstance(wert, dict) and any(k in wert for k in ("result", "rows", "query_rejected", "truncated"))


def zeilen_aus(wert, name, mut=None):
    """Zeilen aus einer Liste oder einer HYPD-Antwort. None = nicht geliefert. Abgelehnt, abgeschnitten oder kaputt → Unlesbar."""
    if wert is None:
        return None
    if isinstance(wert, list):
        zeilen = wert
    elif _ist_huelle(wert):
        if wert.get("query_rejected"):
            if mut == "abgelehnt_leer":
                return []
            raise Unlesbar(f"HYPD hat die Abfrage «{name}» abgelehnt: {str(wert.get('guidance') or wert.get('error') or '')[:200]}")
        if wert.get("truncated") and mut != "truncated_ok":
            raise Unlesbar(f"HYPD-Antwort «{name}» ist abgeschnitten (truncated) — Zeitraum teilen")
        res = wert["result"] if isinstance(wert.get("result"), dict) else wert
        zeilen = res.get("rows")
        if not isinstance(zeilen, list):
            raise Unlesbar(f"HYPD-Antwort «{name}» ohne result.rows")
    else:
        raise Unlesbar(f"«{name}»: weder Zeilenliste noch HYPD-Antwort")
    for nr, r in enumerate(zeilen, 1):
        if not isinstance(r, dict):
            raise Unlesbar(f"«{name}» Zeile {nr} ist kein Objekt")
    return zeilen


def _limit(cfg, abfrage):
    m = re.search(r"\bLIMIT\s+(\d+)", str(cfg.get("abfragen", {}).get(abfrage, "")))
    return int(m.group(1)) if m else None


def _nicht_gekappt(zeilen, cfg, abfrage, mut=None):
    """Genau LIMIT Zeilen = womöglich gekappt (GAQL schneidet ohne Hinweis ab) → die billigsten Zeilen eines Produkts fehlten in der Summe."""
    grenze = _limit(cfg, abfrage)
    if grenze and len(zeilen) >= grenze and mut != "limit_ungeprueft":
        raise Unlesbar(f"Abfrage «{abfrage}» lieferte {len(zeilen)} Zeilen = LIMIT {grenze} — womöglich gekappt, Zeitraum teilen")


def glatt_kampagne(r, mut=None):
    fl = _flach(r, mut=mut)
    kid = _id(_hole(fl, "campaign.id", "id")[1])
    if not kid:
        raise Unlesbar("Kampagnenzeile ohne campaign.id")
    wo = f"Kampagne {kid}"
    st = _hole(fl, "campaign.status", "status")[1]
    return {
        "id": kid,
        "name": str(_hole(fl, "campaign.name", "name")[1] or ""),
        "status": str(st).strip().upper() if st not in (None, "") else "ENABLED",   # fehlt der Status: fail-closed wie ENABLED
        "start": _hole(fl, "campaign.start_date_time", "campaign.start_date", "start_date")[1],
        "chf": _chf(fl, wo, mut),
        "klicks": _pflichtzahl(fl, wo, "metrics.clicks", "clicks"),
        "conv": _pflichtzahl(fl, wo, "metrics.conversions", "conversions"),
    }


def kampagnen_summe(kamp, mut=None):
    """Mehrere Zeilen derselben Kampagne (z. B. mit segments.date) → eine Kampagne mit summierten Kosten, Klicks, Conversions."""
    if mut == "kampagne_je_zeile":
        return kamp
    je = {}
    for k in kamp:
        if k["id"] not in je:
            je[k["id"]] = dict(k)
            continue
        a = je[k["id"]]
        if a["status"] != k["status"]:
            raise Unlesbar(f"Kampagne {k['id']}: zwei verschiedene Stati in einer Antwort ({a['status']}/{k['status']})")
        for f in ("chf", "klicks", "conv"):
            a[f] += k[f]
        a["start"] = a["start"] or k["start"]
    return list(je.values())


def glatt_produkt(r, mut=None):
    fl = _flach(r, mut=mut)
    item = _id(_hole(fl, "segments.product_item_id", "item_id")[1])
    if not item:
        raise Unlesbar("Produktzeile ohne segments.product_item_id")
    wo = f"Produkt {item}"
    c_da, c = _hole(fl, "metrics.conversions", "conversions")
    a_da, a = _hole(fl, "metrics.all_conversions", "all_conversions")
    if not c_da and not a_da:
        raise Unlesbar(f"{wo}: weder metrics.conversions noch metrics.all_conversions (Spalte nicht abgefragt?)")
    m = _SHOPIFY_ARTIKEL.match(item)
    return {
        "kid": _id(_hole(fl, "campaign.id", "kampagne_id")[1]),
        "item": item,
        "pid": m.group(1) if m else item,               # Produkt-ID: Summe über alle Varianten; fremdes Format → die Artikel-ID selbst
        "titel": str(_hole(fl, "segments.product_title", "titel")[1] or ""),
        "chf": _chf(fl, wo, mut),
        "klicks": _pflichtzahl(fl, wo, "metrics.clicks", "clicks"),
        # «Warenkorb» = alle Conversion-Aktionen (auch sekundäre); fehlt all_conversions, zählt conversions
        "conv": max(_zahl(c, f"{wo}: conversions") if c_da else 0.0, _zahl(a, f"{wo}: all_conversions") if a_da else 0.0),
    }


def glatt_term(r, mut=None):
    fl = _flach(r, mut=mut)
    term = _hole(fl, "search_term_view.search_term", "term")[1]
    if term in (None, ""):
        raise Unlesbar("Suchbegriff-Zeile ohne search_term_view.search_term")
    return {"kid": _id(_hole(fl, "campaign.id", "kampagne_id")[1]), "term": str(term).lower(), "chf": _chf(fl, f"Suchbegriff «{term}»", mut)}


def kauf_aus(wert, zone, mut=None):
    """Kauf-Aktion → {"lr": Zeit|None, "lc": Text|None}; None = nicht gelesen (keine Abfrage, Aktion nicht gefunden).
    Altformat {last_received, last_conversion} (von Hand übertragen) oder HYPD-Antwort/-Zeile der Abfrage «kauf_aktion»."""
    if wert is None:
        return None
    if isinstance(wert, dict) and not _ist_huelle(wert) and ("last_received" in wert or "last_conversion" in wert):
        lr, lc = wert.get("last_received"), wert.get("last_conversion")
    else:
        zeilen = zeilen_aus(wert if (isinstance(wert, list) or _ist_huelle(wert)) else [wert], "kauf_aktion", mut)
        if not zeilen:
            return None
        if mut == "kauf_ohne_hypd":
            return {"lr": None, "lc": None}
        fl = _flach(zeilen[0], mut=mut)
        gefunden, lr = _hole(fl, "metrics.conversion_last_received_request_date_time")
        if not gefunden:
            raise Unlesbar("kauf_aktion: metrics.conversion_last_received_request_date_time fehlt (Abfrage «kauf_aktion» aus ads_wache_gaql.json nehmen)")
        lc = _hole(fl, "metrics.conversion_last_conversion_date")[1]
    return {"lr": _zeit(lr, zone, mut, streng=True), "lc": lc}


def _titel(g, n):
    return f" «{g['titel'][:n]}»" if g["titel"] else ""


def _treffer(term, woerter, mut=None):
    for w in woerter:
        w = w.lower()
        if mut == "ohne_wortgrenze":
            if w in term:
                return w
        elif re.search(r"(?<![0-9a-zäöüß])" + re.escape(w) + r"(?![0-9a-zäöüß])", term):
            return w
    return None


# ---------- Abfragen und Konfig ----------
def abfragen_text(cfg, heute, mut=None):
    """[(name, GAQL)] mit eingesetztem Datumsbereich START (Konfig «start») bis HEUTE."""
    if not _TAG_RE.match(str(heute)):
        raise ValueError(f"«{heute}» ist kein Datum JJJJ-MM-TT")
    aus = []
    for name, q in cfg["abfragen"].items():
        if name.endswith("_hinweis") or not isinstance(q, str):
            continue
        if mut != "platzhalter_bleiben":
            q = q.replace("{START}", cfg["start"]).replace("{HEUTE}", heute)
        aus.append((name, q))
    return aus


def konfig_befunde(cfg):
    """Was an der Konfig nicht stimmt (leer = gut). Schwellen wie im Bericht (Schmuck §5), IDs, Zeitzone, endlicher Datumsbereich."""
    f = []
    s = cfg.get("schwellen", {})
    if (s.get("kampagne_ohne_kauf_chf"), s.get("produkt_ohne_warenkorb_chf"), s.get("laufzeit_max_tage")) != (30, 8, 14):
        f.append("Schwellen weichen von GOOGLE-ADS-SCHMUCK-1712.md §5 ab")
    if not {"24637553211", "24648692050"} <= set(cfg.get("kampagnen", {}).values()):
        f.append("Kampagnen-IDs fehlen in der Konfig")
    if not _TAG_RE.match(str(cfg.get("start", ""))):
        f.append("«start» fehlt oder ist kein Datum JJJJ-MM-TT")
    if cfg.get("zeitzone") != "Europe/Zurich":
        f.append("«zeitzone» ist nicht Europe/Zurich (Konto 7198263241, gemessen)")
    for name, q in cfg.get("abfragen", {}).items():
        if name.endswith("_hinweis") or not isinstance(q, str):
            continue
        if "segments.date" in q and _BEREICH not in q:
            f.append(f"Abfrage «{name}»: segments.date ohne «{_BEREICH}» — HYPD lehnt offene Zeiträume ab (gemessen 21.12.2026)")
    if "metrics.conversion_last_received_request_date_time" not in str(cfg.get("abfragen", {}).get("kauf_aktion", "")):
        f.append("Abfrage «kauf_aktion» liest den letzten Aufruf nicht (metrics.conversion_last_received_request_date_time)")
    return f


# ---------- die Entscheidung ----------
def bewerte(daten, cfg=None, mut=None):
    """Gibt (zeilen, exit) zurück. zeilen[0] ist die «ADS: …»-Zeile, der Rest sind Pause-/Negativ-Entwürfe. mut = nur für die Mutationsprobe."""
    cfg = cfg or lade_cfg()
    try:
        return _bewerte(daten, cfg, mut)
    except Unlesbar as e:
        return [f"ADS: unklar — {e}"], 2


def _bewerte(daten, cfg, mut):
    s = cfg["schwellen"]
    mf = cfg["muellfilter"]
    zone = konto_zone(cfg)
    if not isinstance(daten, dict):
        raise Unlesbar("Eingabe ist kein Objekt {stand, kampagnen, produkte, suchbegriffe, kauf_aktion}")
    kamp_roh = zeilen_aus(daten.get("kampagnen"), "kampagne", mut)
    if not kamp_roh:
        raise Unlesbar("keine Kampagnenzeilen in der Eingabe (Abfrage «kampagne» aus ads_wache_gaql.json leer oder nicht gelaufen)")
    stand = _zeit(daten.get("stand"), streng=True) or datetime.now(timezone.utc)
    kamp = kampagnen_summe([glatt_kampagne(r, mut) for r in kamp_roh], mut)
    prod_roh = zeilen_aus(daten.get("produkte"), "produkt", mut) or []
    _nicht_gekappt(prod_roh, cfg, "produkt", mut)
    prod = [glatt_produkt(r, mut) for r in prod_roh]
    term_roh = zeilen_aus(daten.get("suchbegriffe"), "suchbegriff", mut) or []
    _nicht_gekappt(term_roh, cfg, "suchbegriff", mut)
    terme = [glatt_term(r, mut) for r in term_roh]
    kauf = kauf_aus(daten.get("kauf_aktion"), zone, mut)
    warn, draft = [], []
    namen = {k["id"]: k["name"] or k["id"] for k in kamp}
    if mut == "ignoriere_status":
        laufend = {k["id"] for k in kamp}
    elif mut == "status_nur_enabled":
        laufend = {k["id"] for k in kamp if k["status"] == "ENABLED"}
    else:
        laufend = {k["id"] for k in kamp if k["status"] not in RUHEND}

    def ge(a, b):
        return a > b if mut == "gt_statt_ge" else a >= b

    # 1. Kampagne ohne Kauf
    for k in kamp:
        conv = 0.0 if mut == "ignoriere_conv" else k["conv"]
        if k["id"] in laufend and ge(round(k["chf"], 2), s["kampagne_ohne_kauf_chf"]) and conv <= 0:
            warn.append(f"Kampagne «{k['name']}» ({k['id']}) CHF {k['chf']:.2f} ohne Kauf (Grenze {s['kampagne_ohne_kauf_chf']})")
            draft.append(f"PAUSE-ENTWURF: google_ads_draft_status_changes, Konto {KONTO}, Kampagne {k['id']} «{k['name']}» → PAUSED. "
                         f"Grund: CHF {k['chf']:.2f} Kosten, {int(k['klicks'])} Klicks, 0 Käufe (Stopp-Regel CHF {s['kampagne_ohne_kauf_chf']}). Nur Entwurf; approve/apply erst auf Betreiber-Wort.")
    # 2. Produkt ohne Warenkorb: je PRODUKT-ID über alle Zeilen und Varianten summiert
    gruppen = {}
    for nr, p in enumerate(prod):
        schl = nr if mut == "je_zeile" else (p["item"] if mut == "je_item" else p["pid"])
        g = gruppen.setdefault(schl, {"pid": p["pid"], "titel": p["titel"], "chf": 0.0, "klicks": 0.0, "conv": 0.0, "items": set(), "kids": set()})
        g["chf"] += p["chf"]
        g["klicks"] += p["klicks"]
        g["conv"] += p["conv"]
        g["items"].add(p["item"])
        g["kids"].add(p["kid"])
    raus = []
    for g in gruppen.values():
        conv = 0.0 if mut == "ignoriere_conv" else g["conv"]
        aktiv = sorted(kid for kid in g["kids"] if kid in laufend or not kid)
        if aktiv and ge(round(g["chf"], 2), s["produkt_ohne_warenkorb_chf"]) and conv <= 0:
            raus.append((g, aktiv))
    if raus:
        raus.sort(key=lambda x: -x[0]["chf"])
        warn.append(f"{len(raus)} Produkt(e) je ≥ CHF {s['produkt_ohne_warenkorb_chf']} ohne Warenkorb (je Produkt-ID über alle Varianten summiert, "
                    f"zusammen CHF {sum(g['chf'] for g, _ in raus):.2f}): " + ", ".join(f"{g['pid']}{_titel(g, 30)} CHF {g['chf']:.2f}" for g, _ in raus[:5]))
        je_kampagne = {}
        for g, aktiv in raus:
            for kid in aktiv:
                je_kampagne.setdefault(kid, []).append(g)
        for kid, liste in sorted(je_kampagne.items()):
            teile = "; ".join(f"Produkt {g['pid']}{_titel(g, 40)} CHF {g['chf']:.2f}, {int(g['klicks'])} Kl.: item_id {', '.join(sorted(g['items']))}" for g in liste[:10])
            draft.append(f"PAUSE-ENTWURF: google_ads_draft_product_group_changes, Konto {KONTO}, Kampagne {kid or '?'} «{namen.get(kid, kid or '?')}»: "
                         f"item_id ausschliessen — {teile}. Weitere Varianten derselben Produkte (ohne Kosten, nicht in der Liste) ebenfalls ausschliessen. "
                         f"Grund: ≥ CHF {s['produkt_ohne_warenkorb_chf']} je Produkt, 0 Warenkörbe. Nur Entwurf.")
    # 3. Suchbegriffe: Marken-/Müllanteil je Kampagne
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
        if (kid in laufend or not kid) and ge(anteil, s["marken_anteil_max"]):
            top = ", ".join(f"{w} (CHF {c:.2f})" for w, c in sorted(treffer.items(), key=lambda x: -x[1])[:8])
            warn.append(f"{anteil * 100:.0f} % der Suchbegriff-Kosten in «{namen.get(kid, kid or '?')}» gehen an Marken-/Müllbegriffe (Grenze {s['marken_anteil_max'] * 100:.0f} %)")
            draft.append(f"NEGATIV-ENTWURF: google_ads_draft_negative_keyword_list_changes, Konto {KONTO}, Kampagne {kid or '?'}: PHRASE ergänzen: {', '.join(sorted(treffer))}. "
                         f"Kosten bisher: {top}. Hilft das nicht → Kampagne pausieren (Entwurf google_ads_draft_status_changes). Nur Entwurf.")
    # 4. Laufzeit: ab dem späteren von Kampagnenstart und Konfig «start» (Tag des letzten Einschaltens)
    cfg_start = _zeit(cfg.get("start"), zone, mut) if cfg.get("start") else None
    for k in kamp:
        st = _zeit(k["start"], zone, mut)
        if cfg_start is not None and mut != "laufzeit_kampagnenstart":
            st = cfg_start if st is None else max(st, cfg_start)
        if k["id"] in laufend and st and stand - st >= timedelta(days=s["laufzeit_max_tage"]):
            warn.append(f"Kampagne «{k['name']}» läuft seit {st.astimezone(zone).strftime('%Y-%m-%d')} ≥ {s['laufzeit_max_tage']} Tage (Laufzeitgrenze, Urteil fällig)")
            draft.append(f"PAUSE-ENTWURF: google_ads_draft_status_changes, Konto {KONTO}, Kampagne {k['id']} «{k['name']}» → PAUSED. "
                         f"Grund: Laufzeit {s['laufzeit_max_tage']} Tage erreicht, Urteil je Produkt fällig. Nur Entwurf.")
    # 5. Tracking der Aktion «Kauf»
    tinfo = "Kauf-Aktion nicht gelesen"
    if kauf is None:
        if laufend:
            warn.append("Aktion «Kauf» nicht gelesen (Abfrage kauf_aktion fehlt) — Tracking unbewiesen")
    else:
        lr = kauf["lr"]
        tinfo = "Kauf-Aufruf zuletzt " + (lr.strftime("%d.%m. %H:%M UTC") if lr else "nie") + \
                ", Kauf zugeordnet " + (str(kauf["lc"])[:16] if kauf["lc"] else "nie")
        if laufend and lr is None:
            warn.append("Aktion «Kauf» hat nie einen Aufruf empfangen, waehrend eine Kampagne laeuft (Tracking kaputt)")
        elif laufend and lr and stand - lr > timedelta(hours=s["tracking_alter_max_stunden"]):
            warn.append(f"Aktion «Kauf»: letzter Aufruf vor {int((stand - lr).total_seconds() // 3600)} h (> {s['tracking_alter_max_stunden']} h) — Tag pruefen")
    chf = sum(k["chf"] for k in kamp)
    kl = int(sum(k["klicks"] for k in kamp))
    cv = sum(k["conv"] for k in kamp)
    kopf = f"{len(kamp)} Kampagnen ({len(laufend)} laufen), CHF {chf:.2f}, {kl} Klicks, {cv:g} Kaeufe; {tinfo}"
    if warn:
        return [f"ADS: ⚠️ {kopf} — " + "; ".join(warn)] + draft, 1
    return [f"ADS: ✅ {kopf}"], 0


def auswerten_datei(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            daten = json.load(f)
    except (OSError, ValueError) as e:
        return [f"ADS: unklar — Eingabe nicht lesbar ({type(e).__name__})"], 2
    try:
        return bewerte(daten)
    except Exception as e:                                   # ein Absturz darf nie wie ⚠️ (Exit 1) oder ✅ aussehen
        return [f"ADS: unklar — Werkzeug-Fehler {type(e).__name__}: {str(e)[:160]}"], 2


# ---------- Selbsttest ----------
# Echte HYPD-Antworten (google_ads_run_gaql, Konto 7198263241, gelesen 21.12.2026 ~18:45 UTC, nur Lesen). Wörtlich; die Produkt- und
# Suchbegriff-Antworten auf die Zeilen gekürzt, die die Tests brauchen (die Zeilen selbst unverändert).
ECHT_KAMPAGNE = {"googleAdsId": "7198263241", "result": {"columns": ["campaign__id", "campaign__name", "campaign__status", "campaign__start_date_time", "metrics__cost",
                 "metrics__clicks", "metrics__impressions", "metrics__conversions", "metrics__conversions_value"], "rows": [
    {"campaign__id": 24637553211, "campaign__name": "Bessere Produkte 1712", "campaign__status": "PAUSED", "campaign__start_date_time": "2026-12-17 22:15:12",
     "metrics__cost": 22.85, "metrics__clicks": 59, "metrics__impressions": 5321, "metrics__conversions": 0, "metrics__conversions_value": 0},
    {"campaign__id": 24648692050, "campaign__name": "Schmuck 1712", "campaign__status": "PAUSED", "campaign__start_date_time": "2026-12-17 22:15:19",
     "metrics__cost": 1.78, "metrics__clicks": 5, "metrics__impressions": 642, "metrics__conversions": 0, "metrics__conversions_value": 0}]}, "truncated": False}
ECHT_PRODUKTE = {"googleAdsId": "7198263241", "result": {"columns": ["campaign__id", "segments__product_item_id", "segments__product_title", "metrics__cost", "metrics__clicks",
                 "metrics__impressions", "metrics__conversions", "metrics__all_conversions"], "rows": [
    {"campaign__id": 24637553211, "segments__product_item_id": "shopify_zz_15516100788609_56177791664513", "segments__product_title": "Senioren-Smartwatch mit GPS und 4G, Silikonarmband, 1,3 Zoll",
     "metrics__cost": 5.03, "metrics__clicks": 12, "metrics__impressions": 825, "metrics__conversions": 0, "metrics__all_conversions": 0},
    {"campaign__id": 24637553211, "segments__product_item_id": "shopify_zz_15443496927617_56052115964289", "segments__product_title": "Fitness-Tracker Armband mit Herzfrequenz, Schrittzähler und Roségold Stahlband",
     "metrics__cost": 4.25, "metrics__clicks": 10, "metrics__impressions": 738, "metrics__conversions": 0, "metrics__all_conversions": 0},
    {"campaign__id": 24637553211, "segments__product_item_id": "shopify_zz_15443496927617_56052116095361", "segments__product_title": "Fitness-Tracker Armband mit Herzfrequenz, Schrittzähler und Schwarz Magnetisch Silikonarmband",
     "metrics__cost": 1.28, "metrics__clicks": 3, "metrics__impressions": 261, "metrics__conversions": 0, "metrics__all_conversions": 0},
    {"campaign__id": 24637553211, "segments__product_item_id": "shopify_zz_15443496927617_56052116062593", "segments__product_title": "Fitness-Tracker Armband mit Herzfrequenz, Schrittzähler und Roségold Magnetband",
     "metrics__cost": 0.95, "metrics__clicks": 2, "metrics__impressions": 237, "metrics__conversions": 0, "metrics__all_conversions": 0},
    {"campaign__id": 24648692050, "segments__product_item_id": "shopify_zz_15448899584385_56064960692609", "segments__product_title": "Perlenkette mit Schleife, Damen-Halskette im Schleifendesign Modell 5",
     "metrics__cost": 0.67, "metrics__clicks": 2, "metrics__impressions": 33, "metrics__conversions": 0, "metrics__all_conversions": 0},
    {"campaign__id": 24637553211, "segments__product_item_id": "shopify_zz_15443496927617_56052116095361", "segments__product_title": "ActiveBand – Bracelet connecté avec podomètre Boîtier noir, bracelet noir à reliefs",
     "metrics__cost": 0.39, "metrics__clicks": 1, "metrics__impressions": 53, "metrics__conversions": 0, "metrics__all_conversions": 0},
    {"campaign__id": 24637553211, "segments__product_item_id": "shopify_zz_15516100788609_56177791664513", "segments__product_title": "Montre connectée pour seniors avec GPS, 4G et écran de 1,3′′",
     "metrics__cost": 0.31, "metrics__clicks": 1, "metrics__impressions": 106, "metrics__conversions": 0, "metrics__all_conversions": 0}]}, "truncated": False}
ECHT_SUCHBEGRIFFE = {"googleAdsId": "7198263241", "result": {"columns": ["campaign__id", "search_term_view__search_term", "metrics__cost", "metrics__clicks", "metrics__conversions"], "rows": [
    {"campaign__id": 24637553211, "search_term_view__search_term": "bracelet connecté", "metrics__cost": 0.79, "metrics__clicks": 2, "metrics__conversions": 0},
    {"campaign__id": 24637553211, "search_term_view__search_term": "guess smart watch", "metrics__cost": 0.79, "metrics__clicks": 2, "metrics__conversions": 0},
    {"campaign__id": 24637553211, "search_term_view__search_term": "senioren notruf testsieger schweiz", "metrics__cost": 0.5, "metrics__clicks": 1, "metrics__conversions": 0},
    {"campaign__id": 24648692050, "search_term_view__search_term": "halsschmuck damen", "metrics__cost": 0.5, "metrics__clicks": 1, "metrics__conversions": 0},
    {"campaign__id": 24637553211, "search_term_view__search_term": "cargo hose herren", "metrics__cost": 0.48, "metrics__clicks": 1, "metrics__conversions": 0},
    {"campaign__id": 24637553211, "search_term_view__search_term": "teddybär", "metrics__cost": 0.47, "metrics__clicks": 1, "metrics__conversions": 0}]}, "truncated": False}
ECHT_KAUF = {"googleAdsId": "7198263241", "result": {"columns": ["conversion_action__id", "conversion_action__name", "conversion_action__status",
             "metrics__conversion_last_received_request_date_time", "metrics__conversion_last_conversion_date"], "rows": [
    {"conversion_action__id": 7840141331, "conversion_action__name": "Kauf", "conversion_action__status": "ENABLED",
     "metrics__conversion_last_received_request_date_time": "2026-12-16 20:56:35.018800", "metrics__conversion_last_conversion_date": None}]}, "truncated": False}
ECHT_ABGELEHNT = {"query_rejected": True, "guidance": "Expects filters on the following field to limit a finite date range: 'segments.date'"}   # Abfrage mit «segments.date >= '2026-12-17'»


def _k(id_="24637553211", chf=0.0, conv=0.0, status="ENABLED", start="2026-12-17", klicks=10):
    return {"id": id_, "name": "Test " + id_, "status": status, "start_date": start, "cost_micros": int(chf * 1_000_000), "clicks": klicks, "impressions": 500, "conversions": conv}


def _p(chf, conv=0.0, item="shopify_ZZ_1_2", kid="24637553211", allc=None):
    r = {"kampagne_id": kid, "item_id": item, "cost_micros": int(chf * 1_000_000), "clicks": 5, "conversions": conv}
    if allc is not None:
        r["all_conversions"] = allc
    return r


def _t(term, chf, kid="24637553211"):
    return {"kampagne_id": kid, "term": term, "cost_micros": int(chf * 1_000_000), "clicks": 3}


def _echt_kampagne(i, **aenderung):
    """Eine echte HYPD-Kampagnenzeile (Kopie) mit einzelnen geänderten Feldern."""
    r = copy.deepcopy(ECHT_KAMPAGNE["result"]["rows"][i])
    r.update(aenderung)
    return r


def _huelle(zeilen, vorlage=ECHT_KAMPAGNE):
    h = copy.deepcopy(vorlage)
    h["result"]["rows"] = copy.deepcopy(zeilen)
    return h


def _hypd_produkt(item, chf, titel="Testzeile im HYPD-Format", kid=24637553211):
    return {"campaign__id": kid, "segments__product_item_id": item, "segments__product_title": titel, "metrics__cost": chf,
            "metrics__clicks": 2, "metrics__impressions": 50, "metrics__conversions": 0, "metrics__all_conversions": 0}


JETZT = "2026-12-18T10:00:00Z"
GUT = {"last_received": "2026-12-18T08:00:00Z", "last_conversion": None}


def _d(**kw):
    d = {"stand": JETZT, "kampagnen": [_k()], "kauf_aktion": GUT}
    d.update(kw)
    return d


def suite(cfg=None, mut=None, zaehler=None):
    """Alle Köder/Gegenproben. Gibt die Liste der Fehlschläge zurück (leer = alles stimmt). zaehler (Liste) bekommt die Zahl der Prüfungen."""
    cfg = cfg or lade_cfg()
    fehler = []
    zahl = [0]

    def pruefe(name, daten, soll_exit, enthaelt=None, nicht=None, c=None):
        zahl[0] += 1
        zeilen, ex = bewerte(daten, c or cfg, mut)
        text = "\n".join(zeilen)
        if ex != soll_exit:
            fehler.append(f"{name}: Exit {ex} ≠ {soll_exit} ({zeilen[0][:120]})")
        if enthaelt and enthaelt not in text:
            fehler.append(f"{name}: fehlt «{enthaelt}»")
        if nicht and nicht in text:
            fehler.append(f"{name}: unerwartet «{nicht}»")
        if not zeilen[0].startswith("ADS:"):
            fehler.append(f"{name}: erste Zeile beginnt nicht mit ADS:")

    # Kampagne: Köder, Gegenprobe, Grenze, pausiert
    pruefe("K1 CHF 31 ohne Conversion → ⚠️", _d(kampagnen=[_k(chf=31)]), 1, "⚠️")
    pruefe("K1b Pause-Entwurf nennt die Kampagne", _d(kampagnen=[_k(chf=31)]), 1, "google_ads_draft_status_changes")
    pruefe("K2 CHF 31 MIT Conversion → ok", _d(kampagnen=[_k(chf=31, conv=1)]), 0, "✅")
    pruefe("K3 CHF 29.99 → ok (unter Grenze)", _d(kampagnen=[_k(chf=29.99)]), 0, "✅")
    pruefe("K4 CHF 30.00 → ⚠️ (Grenze zählt)", _d(kampagnen=[_k(chf=30.0)]), 1, "⚠️")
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
    pruefe("S4 Müll «echtgold» zählt", _d(suchbegriffe=[_t("kette echtgold 585", 5), _t("fusskette", 5)]), 1, "echtgold")
    # Laufzeit (Konfig-Start früher gelegt, damit der Kampagnenstart zählt)
    frueh = copy.deepcopy(cfg)
    frueh["start"] = "2026-12-01"
    pruefe("L1 14 Tage Laufzeit → ⚠️", _d(kampagnen=[_k(start="2026-12-04")]), 1, "Laufzeit", c=frueh)
    pruefe("L2 13 Tage → ok", _d(kampagnen=[_k(start="2026-12-05")]), 0, "✅", c=frueh)
    # Tracking
    pruefe("T1 nie ein Aufruf bei laufender Kampagne → ⚠️", _d(kauf_aktion={"last_received": None, "last_conversion": None}), 1, "nie einen Aufruf")
    pruefe("T2 Aufruf 5 Tage alt → ⚠️", _d(kauf_aktion={"last_received": "2026-12-13T08:00:00Z", "last_conversion": None}), 1, "Tag pruefen")
    pruefe("T3 Aktion nicht gelesen bei laufender Kampagne → ⚠️", _d(kauf_aktion=None), 1, "nicht gelesen")
    # Eingabeform
    nested = {"stand": JETZT, "kampagnen": [{"campaign": {"id": "24648692050", "name": "N", "status": "ENABLED", "startDate": "2026-12-17"}, "metrics": {"costMicros": "31000000", "clicks": "9", "conversions": 0}}], "kauf_aktion": GUT}
    pruefe("E1 verschachtelte GAQL-Zeile (camelCase, Strings) → ⚠️", nested, 1, "24648692050")
    pruefe("E2 leere Eingabe → unklar (2)", {"kampagnen": []}, 2, "unklar")
    pruefe("E3 kein Objekt → unklar (2)", [], 2, "unklar")

    # --- echte HYPD-Antworten (Befund 21.12.2026: «ENABLED mit CHF 31 ergibt ✅ … CHF 0.00») ---
    STAND_H = "2026-12-21T18:45:00Z"
    GUT_H = {"last_received": "2026-12-21T08:00:00Z", "last_conversion": None}

    def h(**kw):
        d = {"stand": STAND_H, "kampagnen": copy.deepcopy(ECHT_KAMPAGNE), "kauf_aktion": GUT_H}
        d.update(kw)
        return d

    pruefe("H1 echte HYPD-Antwort (beide PAUSED) → ✅, Kosten und Klicks gelesen statt 0", h(kauf_aktion=copy.deepcopy(ECHT_KAUF)), 0, "2 Kampagnen (0 laufen), CHF 24.63, 64 Klicks")
    pruefe("H1b echte Kauf-Aktion: 20:56 Kontozeit Zürich = 19:56 UTC", h(kauf_aktion=copy.deepcopy(ECHT_KAUF)), 0, "Kauf-Aufruf zuletzt 16.12. 19:56 UTC")
    pruefe("H2 echte HYPD-Zeile ENABLED mit CHF 31 → ⚠️ (vorher ✅ CHF 0.00)", h(kampagnen=[_echt_kampagne(0, campaign__status="ENABLED", metrics__cost=31.0)]), 1, "CHF 31.00 ohne Kauf")
    pruefe("H2b dasselbe als ganze HYPD-Hülle → Pause-Entwurf", h(kampagnen=_huelle([_echt_kampagne(0, campaign__status="ENABLED", metrics__cost=31.0)])), 1, "google_ads_draft_status_changes")
    bp_laeuft = h(kampagnen=_huelle([_echt_kampagne(0, campaign__status="ENABLED")]))       # CHF 22.85 < 30
    pruefe("H3 echte Produktzeilen (höchstens CHF 6.87 je Produkt) bei laufender Kampagne → ✅", dict(bp_laeuft, produkte=copy.deepcopy(ECHT_PRODUKTE)), 0, "✅")
    drei = copy.deepcopy(ECHT_PRODUKTE)
    drei["result"]["rows"].append(_hypd_produkt("shopify_zz_15443496927617_56052116062593", 1.13))
    pruefe("H3b Fitness-Tracker: 3 Varianten in 5 Zeilen, keine über CHF 4.25, zusammen CHF 8.00 → ⚠️ (je Produkt-ID summiert)",
           dict(bp_laeuft, produkte=drei), 1, "item_id ausschliessen")
    pruefe("H3c der Entwurf nennt alle drei Varianten-IDs des Produkts", dict(bp_laeuft, produkte=drei), 1,
           "item_id shopify_zz_15443496927617_56052115964289, shopify_zz_15443496927617_56052116062593, shopify_zz_15443496927617_56052116095361")
    titel = copy.deepcopy(ECHT_PRODUKTE)
    titel["result"]["rows"].append(_hypd_produkt("shopify_zz_15516100788609_56177791664513", 2.66))
    pruefe("H3d Senioren-Smartwatch: dieselbe Artikel-ID in drei Zeilen (HYPD teilt nach Titel) 5.03 + 0.31 + 2.66 = 8.00 → ⚠️",
           dict(bp_laeuft, produkte=titel), 1, "Produkt 15516100788609")
    pruefe("H3e dieselben Produkte, Kampagne pausiert → kein ⚠️", h(produkte=drei), 0, "✅")
    gekappt = copy.deepcopy(cfg)
    gekappt["abfragen"]["produkt"] = re.sub(r"LIMIT \d+", "LIMIT 7", gekappt["abfragen"]["produkt"])
    pruefe("H3f genau LIMIT Produktzeilen (womöglich gekappt) → unklar", dict(bp_laeuft, produkte=copy.deepcopy(ECHT_PRODUKTE)), 2, "LIMIT 7", c=gekappt)
    pruefe("H4 echte Kauf-Aktion bei laufender Kampagne: letzter Aufruf vor 118 h (Kontozeit, nicht UTC) → ⚠️",
           h(kampagnen=_huelle([_echt_kampagne(0, campaign__status="ENABLED", metrics__cost=5.0)]), kauf_aktion=copy.deepcopy(ECHT_KAUF)), 1, "letzter Aufruf vor 118 h")
    pruefe("H5 von HYPD abgelehnte Kampagnenabfrage → unklar (vorher Traceback)", h(kampagnen=copy.deepcopy(ECHT_ABGELEHNT)), 2, "abgelehnt")
    pruefe("H5b abgelehnte Produktabfrage neben laufender Kampagne → unklar, nicht ✅", dict(bp_laeuft, produkte=copy.deepcopy(ECHT_ABGELEHNT)), 2, "abgelehnt")
    abgeschnitten = copy.deepcopy(ECHT_PRODUKTE)
    abgeschnitten["truncated"] = True
    pruefe("H6 abgeschnittene HYPD-Antwort (truncated) → unklar", dict(bp_laeuft, produkte=abgeschnitten), 2, "abgeschnitten")
    ohne_kosten = _echt_kampagne(0, campaign__status="ENABLED")
    del ohne_kosten["metrics__cost"]
    pruefe("H7 HYPD-Zeile ohne metrics__cost → unklar, nie still CHF 0", h(kampagnen=[ohne_kosten]), 2, "Kosten fehlen")
    pruefe("H8 Mikros unter metrics__cost (31'000'000) → unklar", h(kampagnen=[_echt_kampagne(0, metrics__cost=31000000)]), 2, "Mikros")
    pruefe("H9 Kosten «1.68%» → unklar", h(kampagnen=[_echt_kampagne(0, metrics__cost="1.68%")]), 2, "keine Zahl")
    pruefe("H9b Kosten als Text «31.00» gelten", h(kampagnen=[_echt_kampagne(0, campaign__status="ENABLED", metrics__cost="31.00")]), 1, "CHF 31.00 ohne Kauf")
    ohne_conv = _echt_kampagne(0, campaign__status="ENABLED", metrics__cost=31.0)
    del ohne_conv["metrics__conversions"]
    pruefe("H9c Conversions fehlen → unklar (nicht still «ohne Kauf»)", h(kampagnen=[ohne_conv]), 2, "conversions fehlt")
    pruefe("H10 unbekannter Status «UNKNOWN» zählt wie ENABLED (CHF 31 → ⚠️)", h(kampagnen=[_echt_kampagne(0, campaign__status="UNKNOWN", metrics__cost=31.0)]), 1, "CHF 31.00 ohne Kauf")
    t1 = dict(_echt_kampagne(0, campaign__status="ENABLED", metrics__cost=16.0), segments__date="2026-12-20")
    t2 = dict(_echt_kampagne(0, campaign__status="ENABLED", metrics__cost=15.0), segments__date="2026-12-21")
    pruefe("H11 Tageszeilen derselben Kampagne werden summiert (16 + 15 = 31 → ⚠️)", h(kampagnen=[t1, t2]), 1, "CHF 31.00 ohne Kauf")
    pruefe("H11b … und zählen als EINE Kampagne", h(kampagnen=[t1, t2]), 1, "1 Kampagnen (1 laufen)")
    pruefe("H12 echte Suchbegriffe (keine Marke der Liste) → ✅", dict(bp_laeuft, suchbegriffe=copy.deepcopy(ECHT_SUCHBEGRIFFE)), 0, "✅")
    marke = copy.deepcopy(ECHT_SUCHBEGRIFFE)
    marke["result"]["rows"].append({"campaign__id": 24637553211, "search_term_view__search_term": "samsung galaxy watch armband", "metrics__cost": 4.0, "metrics__clicks": 8, "metrics__conversions": 0})
    pruefe("H12b HYPD-Suchbegriff mit Fremdmarke über 30 % → NEGATIV-ENTWURF", dict(bp_laeuft, suchbegriffe=marke), 1, "NEGATIV-ENTWURF")
    neustart = copy.deepcopy(cfg)
    neustart["start"] = "2026-12-26"
    lauf_k = _huelle([_echt_kampagne(0, campaign__status="ENABLED", metrics__cost=5.0)])
    pruefe("H13 Laufzeit ab dem letzten Einschalten (Konfig start 26.12.): 08.01. = 13 Tage → kein ⚠️",
           {"stand": "2027-01-08T10:00:00Z", "kampagnen": lauf_k, "kauf_aktion": {"last_received": "2027-01-08T08:00:00Z"}}, 0, "✅", c=neustart)
    pruefe("H13b … 09.01. = 14 Tage → ⚠️ Laufzeit",
           {"stand": "2027-01-09T10:00:00Z", "kampagnen": lauf_k, "kauf_aktion": {"last_received": "2027-01-09T08:00:00Z"}}, 1, "Laufzeit", c=neustart)

    # --- Konfig und --abfragen ---
    zahl[0] += 1
    for befund in konfig_befunde(cfg):
        fehler.append("Konfig: " + befund)
    abf = dict(abfragen_text(cfg, "2026-12-21", mut))
    zahl[0] += 1
    if any(p in q for q in abf.values() for p in _PLATZHALTER):
        fehler.append("--abfragen: Platzhalter {START}/{HEUTE} nicht eingesetzt")
    zahl[0] += 1
    if f"segments.date BETWEEN '{cfg.get('start')}' AND '2026-12-21'" not in abf.get("kampagne", ""):
        fehler.append("--abfragen: Kampagnenabfrage ohne «segments.date BETWEEN START AND HEUTE»")
    zahl[0] += 1
    if set(abf) != {"kampagne", "produkt", "suchbegriff", "kauf_aktion"}:
        fehler.append(f"--abfragen: erwartet kampagne/produkt/suchbegriff/kauf_aktion, da sind {sorted(abf)}")
    if zaehler is not None:
        zaehler.append(zahl[0])
    return fehler


def selbsttest():
    cfg = lade_cfg()
    zaehler = []
    f = suite(cfg, zaehler=zaehler)
    n = zaehler[0] if zaehler else 0
    # Datei-Weg + Exit-Codes über auswerten_datei
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        def datei(name, inhalt):
            p = os.path.join(td, name)
            with open(p, "w", encoding="utf-8") as fh:
                if isinstance(inhalt, str):
                    fh.write(inhalt)
                else:
                    json.dump(inhalt, fh, ensure_ascii=False)
            return p

        n += 1
        z, ex = auswerten_datei(datei("e.json", _d(kampagnen=[_k(chf=31)])))
        if ex != 1 or not z[0].startswith("ADS: ⚠️"):
            f.append(f"Datei-Weg: {ex} {z[0][:40]}")
        n += 1
        z, ex = auswerten_datei(os.path.join(td, "fehlt.json"))
        if ex != 2:
            f.append("Datei fehlt → muss 2 sein")
        n += 1
        z, ex = auswerten_datei(datei("hypd.json", {"stand": "2026-12-21T18:45:00Z", "kampagnen": ECHT_KAMPAGNE, "produkte": ECHT_PRODUKTE,
                                                    "suchbegriffe": ECHT_SUCHBEGRIFFE, "kauf_aktion": ECHT_KAUF}))
        if ex != 0 or "CHF 24.63" not in z[0]:
            f.append(f"Datei-Weg mit echten HYPD-Antworten: {ex} {z[0][:80]}")
        n += 1
        z, ex = auswerten_datei(datei("text.json", '{"kampagnen": "kaputt"}'))
        if ex != 2 or not z[0].startswith("ADS: unklar"):
            f.append(f"Datei-Weg kampagnen als Text: {ex} {z[0][:60]} (muss unklar/2 sein, nie Traceback)")
    if f:
        print("⚠️ ADS-WACHE Selbsttest: " + "; ".join(f))
        return 1
    print(f"ADS-WACHE Selbsttest OK ({n} Prüfungen: Köder + Gegenproben + Grenzwerte + Eingabeformen + echte HYPD-Antworten vom 21.12.2026)")
    return 0


def _abfrage_mit(c, name, alt, neu):
    c["abfragen"][name] = c["abfragen"][name].replace(alt, neu)


MUTANTEN = [
    ("Kampagnen-Grenze 30→300", lambda c: c["schwellen"].update(kampagne_ohne_kauf_chf=300), None),
    ("Produkt-Grenze 8→80", lambda c: c["schwellen"].update(produkt_ohne_warenkorb_chf=80), None),
    ("Marken-Anteil 0.30→2", lambda c: c["schwellen"].update(marken_anteil_max=2), None),
    ("Laufzeit 14→999", lambda c: c["schwellen"].update(laufzeit_max_tage=999), None),
    ("Tracking-Alter 72→99999 h", lambda c: c["schwellen"].update(tracking_alter_max_stunden=99999), None),
    ("Markenliste leer", lambda c: c["muellfilter"].update(marken=[], muell=[]), None),
    ("Conversions ignoriert", lambda c: None, "ignoriere_conv"),
    ("Status ignoriert (pausierte zählen)", lambda c: None, "ignoriere_status"),
    ("> statt >= an der Grenze", lambda c: None, "gt_statt_ge"),
    ("Suchbegriff ohne Wortgrenze", lambda c: None, "ohne_wortgrenze"),
    # 21.12.2026: HYPD-Rohformat und Produktregel je Produkt-ID
    ("HYPD-Doppelunterstrich wird nicht übersetzt (blind für HYPD)", lambda c: None, "ohne_hypd"),
    ("fehlende Kosten gelten still als CHF 0", lambda c: None, "kosten_still_0"),
    ("Mikros unter metrics__cost werden als Franken genommen", lambda c: None, "ohne_obergrenze"),
    ("abgelehnte HYPD-Abfrage gilt als leer", lambda c: None, "abgelehnt_leer"),
    ("abgeschnittene HYPD-Antwort (truncated) wird hingenommen", lambda c: None, "truncated_ok"),
    ("genau LIMIT Zeilen werden hingenommen", lambda c: None, "limit_ungeprueft"),
    ("Produktregel je Zeile statt je Produkt-ID", lambda c: None, "je_zeile"),
    ("Produktregel je Variante (Artikel-ID) statt je Produkt-ID", lambda c: None, "je_item"),
    ("Tageszeilen einer Kampagne werden nicht summiert", lambda c: None, "kampagne_je_zeile"),
    ("Zeit ohne Zone gilt als UTC statt Kontozeit", lambda c: None, "naiv_utc"),
    ("unbekannter Status gilt als ruhend (nur ENABLED läuft)", lambda c: None, "status_nur_enabled"),
    ("Laufzeit ab Kampagnenstart statt ab letztem Einschalten", lambda c: None, "laufzeit_kampagnenstart"),
    ("HYPD-Kauf-Aktion wird nicht gelesen", lambda c: None, "kauf_ohne_hypd"),
    ("--abfragen setzt START/HEUTE nicht ein", lambda c: None, "platzhalter_bleiben"),
    ("Kampagnenabfrage mit offenem Datumsbereich (HYPD lehnt ab)", lambda c: _abfrage_mit(c, "kampagne", "BETWEEN '{START}' AND '{HEUTE}'", ">= '{START}'"), None),
    ("Kauf-Abfrage ohne letzten Aufruf", lambda c: _abfrage_mit(c, "kauf_aktion", "metrics.conversion_last_received_request_date_time, ", ""), None),
    ("Kontozeit UTC statt Europe/Zurich", lambda c: c.update(zeitzone="UTC"), None),
]


def mutation():
    cfg0 = lade_cfg()
    if suite(cfg0):
        print("⚠️ ADS-WACHE Mutation: der unveränderte Selbsttest ist schon rot")
        return 1
    ueberlebt = []
    for name, aendere, mut in MUTANTEN:
        c = copy.deepcopy(cfg0)
        aendere(c)
        try:
            rot = bool(suite(c, mut))
        except Exception:                                  # ein Absturz im Selbsttest ist auch «rot»
            rot = True
        if not rot:
            ueberlebt.append(name)
    if ueberlebt:
        print("⚠️ ADS-WACHE Mutation: überlebende Mutanten (Selbsttest zu schwach): " + "; ".join(ueberlebt))
        return 1
    print(f"ADS-WACHE Mutation OK: {len(MUTANTEN)} von {len(MUTANTEN)} Mutanten vom Selbsttest erkannt")
    return 0


def main(argv):
    if len(argv) > 1 and argv[1] == "--selbsttest":
        return selbsttest()
    if len(argv) > 1 and argv[1] == "--mutation":
        return mutation()
    if len(argv) > 1 and argv[1] == "--abfragen":
        cfg = lade_cfg()
        heute = argv[2] if len(argv) > 2 else datetime.now(konto_zone(cfg)).strftime("%Y-%m-%d")
        try:
            liste = abfragen_text(cfg, heute)
        except ValueError as e:
            print(f"--abfragen: {e}")
            return 2
        print(f"# HYPD google_ads_run_gaql, googleAdsId {cfg.get('konto', KONTO)}, Zeitraum {cfg['start']} bis {heute} "
              f"(START = Tag des letzten Einschaltens laut ads_wache_gaql.json; nach einem Neustart dort anpassen)")
        for name, q in liste:
            print(f"{name}: {q}")
        return 0
    if len(argv) < 2:
        print(__doc__)
        return 2
    zeilen, ex = auswerten_datei(argv[1])
    print("\n".join(zeilen))
    return ex


if __name__ == "__main__":
    sys.exit(main(sys.argv))
