#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""meta_one_messung.py — Entscheid-Messgerät für das Meta-One-Abo: BLEIBEN oder KÜNDIGEN (21.12.2026).

ANLASS: Betreiber 18.12.2026 «Meta One höchstes Niveau nutzen und maximieren; läuft es bis 23.12. gut, bleibe ich, sonst
kündigen», am 21.12. «meta one und so nutzen», «nutze alles». Abo laut Google-Play-Beleg: «Meta One Advanced (Instagram)»,
Probe ab 18.12.2026 00:23 MEZ (= 17.12. 23:23 UTC), Ende 25.12.2026, danach CHF 74.00/Monat. Die Entscheid-Erinnerung
trig_01Js7bgAuYJpZHYfssKT8ohf (23.12. 18:00 UTC) rief bisher tools/besucher_quellen.py auf (nur «Mensch», Käufe aus Sitzungen):
das sieht keine Bestellungen und zählt seit 18.12. eine Welle mit — Verweis lm.facebook.com OHNE UTM, gemessen 21.12. 17:49 UTC:
7'545 Sitzungen, 0 Warenkörbe, 6'186 davon (82 %) von Shopify selbst als Bot erkannt, vor dem 18.12. 0–7 am Tag (01.–17.12.; im Oktober
bis 17, Prüfer-Nachmessung 21.12. 18:01 UTC) — auch echte Facebook-Klicks laufen über lm.facebook.com; im Fenster ab 18.12. zählen sie mit der Welle nicht.

REGEL (Betreiber 18.12., Journal): BLEIBEN bei mindestens 1 Kauf aus Meta-Kanälen ODER (mindestens 100 Sitzungen UND mindestens
3 Warenkörbe), sonst KÜNDIGEN. Die Entscheidung trifft der Betreiber; dieses Gerät liefert nur die Zahl.

SETZUNGEN (Begründung in dropship/META-ONE-2112.md):
  - Meta-Sitzung = utm_campaign meta-one / meta-one-link / boost-* ODER utm_source instagram/facebook/ig/fb/msg/an ODER Verweis
    facebook/instagram OHNE UTM. Eine fremde UTM (z. B. google) schlägt den Verweis.
  - NIE gezählt: Verweis lm.facebook.com OHNE UTM (die Welle seit 18.12.) — eigene Zeile «nicht gezählt», Sitzungen UND Körbe.
    Mit UTM zählt ein Klick über lm.facebook.com normal (echte Seitenlinks laufen über diesen Umweg).
  - Schwelle Sitzungen/Körbe: nur Schweiz + Liechtenstein (der Shop liefert nur dorthin; der Boost brachte 35 von 48 Sitzungen aus
    Luxemburg). Alle Länder stehen daneben; ergäbe «alle Länder» ein anderes Urteil, sagt die Zeile es.
  - Kein Mensch-Filter (human_or_bot_session versteckt echte Käufe); Bots stehen im Bericht daneben.
  - Kauf = Bestellung ab Abo-Beginn, nicht storniert, kein Test, nicht die eigene Kunden-ID (dropship/_grow_bedingung.txt), deren
    Kundenreise beim ersten ODER letzten Besuch Meta zeigt. Bestellungen sind nie Bots: ein Kauf über lm.facebook.com zählt.
    Bestellungen ohne Herkunft (oder mit noch nicht fertiger Kundenreise) stehen einzeln als «unklar» in der Zeile.
  - Sitzungen ab 18.12. 00:00 Zürich (ShopifyQL kennt nur Tage; Abo-Beginn war 00:23), Bestellungen ab der genauen Startzeit.

STEUERDATEI dropship/_meta_one_aktiv.txt (Schlüssel<TAB>Wert: start, probe_ende, entscheid_tag, kuendigen_bis, preis). Fehlt sie,
schweigt die Zeile (nach der Kündigung löschen). Ab entscheid_tag trägt ein KÜNDIGEN ein ⚠️ (Betreiber-Schritt fällig).
LEDGER dropship/_meta_one_stand.jsonl: mit --ledger höchstens eine Zeile je UTC-Tag (--erzwingen schreibt trotzdem).
Schreibt NIE in den Shop: nur ShopifyQL- und GraphQL-Lesen (automation/kaufwille_zeile.gql).

    python3 tools/meta_one_messung.py                 Bericht + Zeile (Exit 3 = unklar)
    python3 tools/meta_one_messung.py --zeile         nur die Zeile für den Aufseher (immer Exit 0; «unklar», nie eine erfundene 0)
    python3 tools/meta_one_messung.py --ledger        dazu den Tagesstand ins Ledger (auch mit --zeile). Schlägt das Schreiben fehl (OSError), hängt
                                                      «· Ledger nicht geschrieben (…)» an: mit --zeile weiter EINE Zeile und Exit 0, im Bericht Exit 1
    python3 tools/meta_one_messung.py --json PFAD     Messung als JSON
    python3 tools/meta_one_messung.py --selbsttest    hermetisch (kein Netz, schreibt nur in Wegwerf-Ordner), mit Gegenprobe auf einer Kopie
    python3 tools/meta_one_messung.py --mutation      Mutationsprobe: je Schutzbedingung eine Kopie ohne sie, ihr Selbsttest MUSS rot werden

Umgebung (nur für Tests): META_ONE_AKTIV, META_ONE_LEDGER, META_ONE_GROW (Pfade), META_ONE_ATTRAPPE (JSON mit Attrappen-Daten statt
Shopify; die Zeile heisst dann «META-ONE (ATTRAPPE)» und das Standard-Ledger wird nie beschrieben).
"""
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
TZ = ZoneInfo("Europe/Zurich")

AKTIV = os.environ.get("META_ONE_AKTIV") or os.path.join(REPO, "dropship", "_meta_one_aktiv.txt")
LEDGER = os.environ.get("META_ONE_LEDGER") or os.path.join(REPO, "dropship", "_meta_one_stand.jsonl")
GROW = os.environ.get("META_ONE_GROW") or os.path.join(REPO, "dropship", "_grow_bedingung.txt")
ATTRAPPE = os.environ.get("META_ONE_ATTRAPPE", "")

# Regel des Betreibers (18.12.2026)
SITZ_MIN = 100
KORB_MIN = 3
KAUF_MIN = 1

LAENDER = ("Switzerland", "Liechtenstein")                   # session_country ist englisch (gemessen 15.12., besucher_quellen.py)
META_QUELLEN = ("instagram", "facebook", "ig", "fb", "msg", "an")   # utm_source; ig/fb/msg/an = Metas {{site_source_name}}
META_VERWEIS = ("facebook", "instagram")                     # ShopifyQL referrer_name
META_HOSTS = ("facebook.com", "instagram.com", "fb.com", "fb.me", "instagr.am")
WELLE_DOMAIN = "lm.facebook.com"                             # Welle seit 18.12.2026: Verweis lm.facebook.com OHNE UTM
LIMIT = 1000                                                 # Zeilen der Sitzungsabfrage; gemessen 21.12.: 116
ANKER_KAMPAGNE, ANKER_MIN, ANKER_TAG = "boost-schmuck-1712", 48, dt.date(2026, 12, 18)   # gemessen 18.–21.12.: 48 Sitzungen
UNSINN = "zzz-meta-one-gibt-es-nicht"
ZUKUNFT = "created_at:>=2099-01-01T00:00:00Z"


class Messfehler(Exception):
    pass


def _s(x):
    return str(x or "").strip().lower()


def _i(x):
    try:
        return int(float(x or 0))
    except (TypeError, ValueError):
        return 0


def _z(n):
    return f"{int(n):,}".replace(",", "'")


def _zeit(x):
    """ISO-Zeit → aware datetime (UTC) oder None."""
    try:
        t = dt.datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else None


def _host(url):
    try:
        return (urlparse(str(url or "")).hostname or "").lower()
    except ValueError:
        return ""


def _liste(werte):
    return ", ".join(f"'{w}'" for w in werte)


def _meta_host(host):
    h = _s(host)
    return any(h == m or h.endswith("." + m) for m in META_HOSTS)


# ---------------------------------------------------------------- reine Regeln

def entscheid(sitzungen, koerbe, kaeufe):
    """Die Regel des Betreibers. Eingaben sind bereits ohne Welle gezählt. → «BLEIBEN» | «KÜNDIGEN»."""
    for x in (sitzungen, koerbe, kaeufe):
        if isinstance(x, bool) or not isinstance(x, int) or x < 0:
            raise ValueError(f"Zahl erwartet, nicht {x!r}")
    if kaeufe >= KAUF_MIN:
        return "BLEIBEN"
    if sitzungen >= SITZ_MIN and koerbe >= KORB_MIN:
        return "BLEIBEN"
    return "KÜNDIGEN"


def gruppe_sitzung(r):
    """Eine ShopifyQL-Zeile (oder ein Bestell-Besuch in derselben Form) → Gruppe; None = kein Meta-Verkehr, «welle» = nie gezählt.
    Vorrang: Kampagne vor Quelle vor Verweis; eine fremde UTM schlägt den Verweis; nur lm.facebook.com OHNE UTM ist Welle."""
    kamp, quelle, medium = _s(r.get("utm_campaign")), _s(r.get("utm_source")), _s(r.get("utm_medium"))
    name, dom = _s(r.get("referrer_name")), _s(r.get("referrer_domain"))
    if kamp == "meta-one-link" or (kamp == "meta-one" and medium == "post_link"):
        return "meta-one-link"
    if kamp == "meta-one":
        return "meta-one"
    if kamp.startswith("boost-") and (not quelle or quelle in META_QUELLEN):
        return "boost:" + kamp
    if quelle in META_QUELLEN:
        return "meta-utm:" + (kamp or "(ohne Kampagne)")
    if quelle or kamp:
        return None                     # fremde UTM gewinnt (Google-Link, auf Facebook geteilt)
    if dom == WELLE_DOMAIN:
        return "welle"
    if name in META_VERWEIS:
        return "verweis:" + name
    if _meta_host(dom):
        return "verweis:" + ("instagram" if "instagr" in dom else "facebook")
    return None


def _leer():
    return {"sitz_alle": 0, "sitz_chli": 0, "koerbe_alle": 0, "koerbe_chli": 0, "kasse_alle": 0, "bots_alle": 0}


def zaehlen(rows):
    """ShopifyQL-Zeilen → {"gruppen": {gruppe: Summen}, "gezaehlt": Summen, "welle": Summen, "zeilen": n}."""
    gruppen, gezaehlt, welle = {}, _leer(), _leer()
    for r in rows:
        g = gruppe_sitzung(r)
        if g is None:
            continue
        s, k, c = _i(r.get("sessions")), _i(r.get("sessions_with_cart_additions")), _i(r.get("sessions_that_completed_checkout"))
        chli = r.get("session_country") in LAENDER
        bot = _s(r.get("human_or_bot_session")) == "bot"
        ziel = welle if g == "welle" else gezaehlt
        for z in (gruppen.setdefault(g, _leer()), ziel):
            z["sitz_alle"] += s
            z["koerbe_alle"] += k
            z["kasse_alle"] += c
            z["bots_alle"] += s if bot else 0
            if chli:
                z["sitz_chli"] += s
                z["koerbe_chli"] += k
    return {"gruppen": gruppen, "gezaehlt": gezaehlt, "welle": welle, "zeilen": len(rows)}


def besuch_gruppe(b):
    """Besuch aus customerJourneySummary (firstVisit/lastVisit) → Meta-Gruppe oder None.
    Bestellungen sind nie Bots: ein Besuch über lm.facebook.com ohne UTM zählt hier als Facebook-Verweis."""
    utm = b.get("utmParameters") or {}
    host = _host(b.get("referrerUrl"))
    text = _s(b.get("source"))
    name = ""
    if "instagram" in text or "instagr" in host:
        name = "instagram"
    elif "facebook" in text or _meta_host(host):
        name = "facebook"
    g = gruppe_sitzung({"utm_campaign": utm.get("campaign"), "utm_source": utm.get("source"), "utm_medium": utm.get("medium"),
                        "referrer_name": name, "referrer_domain": host})
    if g == "welle":
        return "verweis:facebook (lm.facebook.com)"
    return g


def _besuch_text(b):
    utm = b.get("utmParameters") or {}
    return str(utm.get("source") or b.get("source") or _host(b.get("referrerUrl")) or "?")[:40]


def bestellung_urteil(o, eigene_id, seit):
    """Bestellung → (art, text); art ∈ meta | andere | unklar | raus. Die Fenstergrenze zuerst: was davor liegt, heisst immer «vor Abo-Beginn»."""
    erstellt = _zeit(o.get("createdAt"))
    if erstellt is None:
        return "unklar", "ohne Datum"
    if erstellt < seit:
        return "raus", "vor Abo-Beginn"
    if o.get("test"):
        return "raus", "Testbestellung"
    if o.get("cancelledAt"):
        return "raus", "storniert"
    kunde = (o.get("customer") or {}).get("id") or ""
    if eigene_id and kunde == eigene_id:
        return "raus", "eigene Bestellung"
    cj = o.get("customerJourneySummary")
    if not cj:
        return "unklar", "keine Kundenreise"
    if cj.get("ready") is False:
        return "unklar", "Kundenreise noch nicht fertig"
    besuche = [b for b in (cj.get("lastVisit"), cj.get("firstVisit")) if b]
    if not besuche:
        return "unklar", "ohne Herkunft"
    for b in besuche:
        meta_g = besuch_gruppe(b)
        if meta_g:
            return "meta", meta_g
    return "andere", _besuch_text(besuche[0])


# ---------------------------------------------------------------- Steuerdatei, Abfragen, Messung

def cfg_lesen(pfad):
    werte = {}
    with open(pfad, encoding="utf-8") as f:
        for z in f:
            if z.startswith("#") or "\t" not in z:
                continue
            k, _, v = z.rstrip("\n").partition("\t")
            werte[k.strip()] = v.strip()
    fehlt = [k for k in ("start", "probe_ende", "entscheid_tag", "kuendigen_bis", "preis") if not werte.get(k)]
    if fehlt:
        raise ValueError("Steuerdatei ohne " + ", ".join(fehlt))
    start = _zeit(werte["start"])
    if start is None:
        raise ValueError(f"start unlesbar: {werte['start']!r}")
    return {"start": start, "probe_ende": dt.date.fromisoformat(werte["probe_ende"]),
            "entscheid_tag": dt.date.fromisoformat(werte["entscheid_tag"]),
            "kuendigen_bis": dt.date.fromisoformat(werte["kuendigen_bis"]), "preis": werte["preis"]}


def eigene_id_lesen(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            for z in f:
                k, _, v = z.rstrip("\n").partition("\t")
                if k == "eigene_kunden_id":
                    return v.strip()
    except OSError:
        pass
    return ""


def abfrage_haupt(seit_tag):
    return ("FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout "
            "GROUP BY utm_campaign, utm_source, utm_medium, referrer_name, referrer_domain, session_country, human_or_bot_session "
            f"WHERE referrer_name IN ({_liste(META_VERWEIS)}) OR utm_source IN ({_liste(META_QUELLEN)}) "
            "OR utm_campaign IN ('meta-one', 'meta-one-link') OR utm_campaign STARTS WITH 'boost-' "
            f"SINCE {seit_tag.isoformat()} UNTIL today ORDER BY sessions DESC LIMIT {LIMIT}")


def abfrage_unsinn(seit_tag):
    return f"FROM sessions SHOW sessions WHERE utm_campaign = '{UNSINN}' SINCE {seit_tag.isoformat()} UNTIL today"


BESTELL_Q = ('query($q:String!,$n:String){orders(first:100,after:$n,query:$q,sortKey:CREATED_AT,reverse:true){'
             'pageInfo{hasNextPage endCursor} nodes{name createdAt test cancelledAt displayFinancialStatus customer{id} '
             'customerJourneySummary{ready momentsCount{count} '
             'firstVisit{source referrerUrl landingPage utmParameters{source medium campaign content}} '
             'lastVisit{source referrerUrl landingPage utmParameters{source medium campaign content}}}}}}')


def ql_ueber(gql_f, q):
    t = gql_f('query($q:String!){shopifyqlQuery(query:$q){tableData{columns{name} rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise Messfehler("ShopifyQL: " + str(t["parseErrors"])[:160])
    return (t.get("tableData") or {}).get("rows") or []


def bestellungen_holen(gql_f, seit):
    """Bestellungen ab dem Vortag des Abo-Beginns, neueste zuerst; die genaue Grenze zieht bestellung_urteil (gemessen 21.12.: der Filter
    «created_at:>=2026-12-17T23:23:23Z» lieferte auch #1067/#1068 vom 17.12. 18:35/20:59 UTC — Shopify rechnet hier in Tagen).
    Gegenprobe: ein Filter in der Zukunft MUSS 0 liefern."""
    zukunft = gql_f(BESTELL_Q, {"q": ZUKUNFT, "n": None})["orders"]["nodes"]
    if zukunft:
        raise Messfehler("Bestell-Filter wirkt nicht (Zukunftsfilter liefert Bestellungen)")
    alle, weiter = [], None
    for _ in range(10):
        d = gql_f(BESTELL_Q, {"q": "created_at:>=" + (seit - dt.timedelta(days=1)).strftime("%Y-%m-%d"), "n": weiter})["orders"]
        alle += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return alle
        weiter = d["pageInfo"]["endCursor"]
    raise Messfehler("mehr als 1000 Bestellungen im Fenster — Abfrage gekappt")


def messen(cfg, jetzt, ql, gql_f, eigene_id):
    """Eine Messung. ql(abfrage) → ShopifyQL-Zeilen, gql_f(query, variablen) → data. Wirft Messfehler statt einer erfundenen Null."""
    seit = cfg["start"]
    seit_tag = seit.astimezone(TZ).date()
    unsinn = sum(_i(r.get("sessions")) for r in ql(abfrage_unsinn(seit_tag)))
    if unsinn != 0:
        raise Messfehler(f"Unsinn-Kampagne liefert {unsinn} Sitzungen — ShopifyQL filtert nicht")
    rows = ql(abfrage_haupt(seit_tag))
    if len(rows) >= LIMIT:
        raise Messfehler(f"Sitzungsabfrage gekappt ({len(rows)} Zeilen)")
    agg = zaehlen(rows)
    if seit_tag <= ANKER_TAG <= jetzt.astimezone(TZ).date():
        b = agg["gruppen"].get("boost:" + ANKER_KAMPAGNE, {}).get("sitz_alle", 0)
        if b < ANKER_MIN:
            raise Messfehler(f"Anker {ANKER_KAMPAGNE}: {b} statt mindestens {ANKER_MIN} Sitzungen")
    bestellungen = []
    for o in bestellungen_holen(gql_f, seit):
        art, text = bestellung_urteil(o, eigene_id, seit)
        if (art, text) != ("raus", "vor Abo-Beginn"):        # der Vortag wird nur geholt, damit am Rand nichts fehlt
            bestellungen.append({"name": o.get("name"), "zeit": o.get("createdAt"), "art": art, "text": text})
    kaeufe = sum(1 for b in bestellungen if b["art"] == "meta")
    gz = agg["gezaehlt"]
    return {"stand": jetzt.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "seit": seit.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "seit_tag": seit_tag.isoformat(), "gruppen": agg["gruppen"], "gezaehlt": gz, "welle": agg["welle"], "zeilen": agg["zeilen"],
            "bestellungen": bestellungen, "kaeufe": kaeufe,
            "entscheid": entscheid(gz["sitz_chli"], gz["koerbe_chli"], kaeufe),
            "entscheid_alle": entscheid(gz["sitz_alle"], gz["koerbe_alle"], kaeufe)}


def zeile(m, cfg, jetzt, attrappe=False):
    """Die EINE Zeile für den Aufseher."""
    gz, w, e = m["gezaehlt"], m["welle"], m["entscheid"]
    heute = jetzt.astimezone(TZ).date()
    if e == "KÜNDIGEN" and heute <= cfg["kuendigen_bis"]:
        frist = f" bis {cfg['kuendigen_bis']:%d.%m.} (sonst {cfg['preis']})"
    elif e == "KÜNDIGEN":
        frist = f" (Probe vorbei, Abo kostet {cfg['preis']})"
    else:
        frist = f" (ab {cfg['probe_ende']:%d.%m.} {cfg['preis']})"
    teile = [f"{_z(gz['sitz_chli'])} Sitz. CH+LI (alle {_z(gz['sitz_alle'])})", f"{_z(gz['koerbe_chli'])} Körbe",
             f"{m['kaeufe']} Käufe → {e}{frist}"]
    if m["entscheid_alle"] != e:
        teile.append(f"alle Länder: {m['entscheid_alle']}")
    unklar = [str(b["name"]) for b in m["bestellungen"] if b["art"] == "unklar"]
    if unklar:
        teile.append(f"{len(unklar)} Bestellung(en) ohne Herkunft ({', '.join(unklar[:3])})")
    teile.append(f"Welle lm.facebook.com {_z(w['sitz_alle'])} nicht gezählt")
    warn = e == "KÜNDIGEN" and heute >= cfg["entscheid_tag"]
    kopf = ("\u26a0\ufe0f " if warn else "") + "META-ONE" + (" (ATTRAPPE)" if attrappe else "")
    return f"{kopf}: " + " · ".join(teile)


def unklar_zeile(grund):
    return f"META-ONE: unklar ({str(grund)[:120]})"


def ledger_schreiben(pfad, m, z, jetzt, erzwingen=False):
    """Höchstens eine Zeile je UTC-Tag. → True, wenn geschrieben."""
    tag = jetzt.astimezone(dt.timezone.utc).strftime("%Y-%m-%d")
    letzter_tag = ""
    if os.path.exists(pfad):
        try:
            with open(pfad, encoding="utf-8") as f:
                zeilen = [l for l in f if l.strip()]
            if zeilen:
                letzter_tag = json.loads(zeilen[-1]).get("tag", "")
        except (OSError, ValueError):
            letzter_tag = ""
    if not erzwingen and letzter_tag == tag:
        return False
    gz, w = m["gezaehlt"], m["welle"]
    eintrag = {"tag": tag, "stand": m["stand"], "seit": m["seit"], "entscheid": m["entscheid"], "entscheid_alle": m["entscheid_alle"],
               "sitz_chli": gz["sitz_chli"], "sitz_alle": gz["sitz_alle"], "koerbe_chli": gz["koerbe_chli"], "koerbe_alle": gz["koerbe_alle"],
               "kaeufe": m["kaeufe"], "welle_sitz": w["sitz_alle"], "welle_koerbe": w["koerbe_alle"],
               "gruppen": {g: v["sitz_alle"] for g, v in m["gruppen"].items()},
               "bestellungen": [f"{b['name']} {b['art']} {b['text']}" for b in m["bestellungen"]], "zeile": z}
    with open(pfad, "a", encoding="utf-8") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False, sort_keys=True) + "\n")
    return True


def ledger_fehler_text(e):
    """OSError beim Ledger-Schreiben → kurzer Hinweis für das Ende der Zeile (ohne Pfad, der steht im Kopf dieser Datei)."""
    return f"Ledger nicht geschrieben ({type(e).__name__}: {str(e.strerror or e)[:80]})"


def bericht_drucken(m, cfg):
    kauf_je = {}
    for b in m["bestellungen"]:
        if b["art"] == "meta":
            kauf_je[b["text"]] = kauf_je.get(b["text"], 0) + 1
    gruppen = ["meta-one", "meta-one-link"] + sorted(g for g in set(m["gruppen"]) | set(kauf_je) if g not in ("meta-one", "meta-one-link", "welle"))
    print(f"Meta One — Messung seit {m['seit']} (Sitzungen ab {m['seit_tag']} 00:00 Zürich), Stand {m['stand']}, {m['zeilen']} Abfragezeilen")
    print(f"{'Gruppe':42} {'Sitz.':>7} {'CH+LI':>6} {'Bots':>5} {'Körbe':>6} {'CH+LI':>6} {'Käufe':>6}")
    for g in gruppen:
        v = m["gruppen"].get(g, _leer())
        print(f"{g[:42]:42} {_z(v['sitz_alle']):>7} {_z(v['sitz_chli']):>6} {_z(v['bots_alle']):>5} {_z(v['koerbe_alle']):>6} {_z(v['koerbe_chli']):>6} {kauf_je.get(g, 0):>6}")
    gz, w = m["gezaehlt"], m["welle"]
    print(f"{'GEZÄHLT':42} {_z(gz['sitz_alle']):>7} {_z(gz['sitz_chli']):>6} {_z(gz['bots_alle']):>5} {_z(gz['koerbe_alle']):>6} {_z(gz['koerbe_chli']):>6} {m['kaeufe']:>6}")
    print(f"{'NICHT gezählt: Welle lm.facebook.com o. UTM':42} {_z(w['sitz_alle']):>7} {_z(w['sitz_chli']):>6} {_z(w['bots_alle']):>5} {_z(w['koerbe_alle']):>6} {_z(w['koerbe_chli']):>6} {'-':>6}")
    print(f"Bestellungen ab Abo-Beginn: {len(m['bestellungen'])} (Meta {m['kaeufe']}, andere "
          f"{sum(1 for b in m['bestellungen'] if b['art'] == 'andere')}, unklar {sum(1 for b in m['bestellungen'] if b['art'] == 'unklar')}, "
          f"nicht gezählt {sum(1 for b in m['bestellungen'] if b['art'] == 'raus')})")
    for b in m["bestellungen"]:
        print(f"  {b['name']}  {b['zeit']}  {b['art']:7} {b['text']}")
    print(f"Entscheid (Schweiz + Liechtenstein): {m['entscheid']} — {gz['sitz_chli']} Sitzungen (ab {SITZ_MIN}), {gz['koerbe_chli']} Warenkörbe "
          f"(ab {KORB_MIN}), {m['kaeufe']} Käufe (ab {KAUF_MIN}); alle Länder: {m['entscheid_alle']}")


def _attrappe_laden(pfad):
    with open(pfad, encoding="utf-8") as f:
        d = json.load(f)

    def ql(q):
        return d.get("unsinn", []) if UNSINN in q else d.get("haupt", [])

    def gql_f(q, v=None):
        knoten = d.get("zukunft", []) if (v or {}).get("q") == ZUKUNFT else d.get("bestellungen", [])
        return {"orders": {"nodes": knoten, "pageInfo": {"hasNextPage": False, "endCursor": None}}}
    return ql, gql_f


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest(kopie="--ohne-kopie" not in argv)
    if "--mutation" in argv:
        return mutation()
    nur_zeile = "--zeile" in argv
    if not os.path.exists(AKTIV):
        if nur_zeile:
            return 0                     # Abo nicht (mehr) aktiv: die Zeile verstummt
        print(f"Meta One nicht aktiv: {AKTIV} fehlt (nach der Kündigung gelöscht?)")
        return 3
    jetzt = dt.datetime.now(dt.timezone.utc)
    try:
        cfg = cfg_lesen(AKTIV)
        if ATTRAPPE:
            ql, gql_f = _attrappe_laden(ATTRAPPE)
        else:
            sys.path.insert(0, os.path.join(REPO, "automation"))
            from kaufwille_zeile import gql as gql_f
            ql = lambda q: ql_ueber(gql_f, q)  # noqa: E731
        m = messen(cfg, jetzt, ql, gql_f, eigene_id_lesen(GROW))
    except Exception as e:  # jeder Fehler wird «unklar», nie eine erfundene Null
        print(unklar_zeile(f"{type(e).__name__}: {e}"))
        return 0 if nur_zeile else 3
    z = zeile(m, cfg, jetzt, attrappe=bool(ATTRAPPE))
    # Prüfer 21.12.2026: ein Schreibfehler am Ledger (OSError) endete mit Exit 1, der Aufseher druckte dann zur Messzeile noch
    # «META-ONE: unklar …». Jetzt: mit --zeile immer EINE Zeile und Exit 0, der Hinweis hängt hinten an; im Bericht eigene Zeile, Exit 1.
    hinweis, schreibfehler = "", False
    if "--ledger" in argv:
        if ATTRAPPE and not os.environ.get("META_ONE_LEDGER"):
            hinweis = "Ledger nicht geschrieben (Attrappen-Daten gehören nie ins Standard-Ledger)"
        else:
            try:
                geschrieben = ledger_schreiben(LEDGER, m, z, jetzt, erzwingen="--erzwingen" in argv)
            except OSError as e:
                geschrieben, hinweis, schreibfehler = True, ledger_fehler_text(e), True
            if not geschrieben and not nur_zeile:
                hinweis = "Ledger: heute schon geschrieben (--erzwingen schreibt trotzdem)"
    if nur_zeile:
        print(z + (" · " + hinweis if hinweis else ""))
    else:
        bericht_drucken(m, cfg)
        print(z)
        if hinweis:
            print(hinweis)
    if "--json" in argv:
        pfad = argv[argv.index("--json") + 1]
        with open(pfad, "w", encoding="utf-8") as f:
            json.dump(dict(m, zeile=z), f, ensure_ascii=False, indent=1)
    return 1 if schreibfehler and not nur_zeile else 0


# === MUTATIONSLISTE === (die Mutationsprobe verändert nur den Code VOR dieser Zeile)
MUTATIONEN = [
    ("Kauf-Schwelle ≥ → >", "    if kaeufe >= KAUF_MIN:\n", "    if kaeufe > KAUF_MIN:\n"),
    ("Sitzungs-Schwelle ≥ → >", "    if sitzungen >= SITZ_MIN and koerbe >= KORB_MIN:\n", "    if sitzungen > SITZ_MIN and koerbe >= KORB_MIN:\n"),
    ("Korb-Schwelle ≥ → >", "    if sitzungen >= SITZ_MIN and koerbe >= KORB_MIN:\n", "    if sitzungen >= SITZ_MIN and koerbe > KORB_MIN:\n"),
    ("UND → ODER", "    if sitzungen >= SITZ_MIN and koerbe >= KORB_MIN:\n", "    if sitzungen >= SITZ_MIN or koerbe >= KORB_MIN:\n"),
    ("Welle wird gezählt", "    if dom == WELLE_DOMAIN:\n", "    if False:\n"),
    ("Welle auch mit UTM", "    kamp, quelle, medium = _s(r.get(\"utm_campaign\")), _s(r.get(\"utm_source\")), _s(r.get(\"utm_medium\"))\n",
     "    if _s(r.get(\"referrer_domain\")) == WELLE_DOMAIN:\n        return \"welle\"\n"
     "    kamp, quelle, medium = _s(r.get(\"utm_campaign\")), _s(r.get(\"utm_source\")), _s(r.get(\"utm_medium\"))\n"),
    ("fremde UTM schlägt Verweis nicht mehr", "    if quelle or kamp:\n", "    if False:\n"),
    ("Beitragslink nur über Kampagne", "    if kamp == \"meta-one-link\" or (kamp == \"meta-one\" and medium == \"post_link\"):\n",
     "    if kamp == \"meta-one-link\":\n"),
    ("boost-* auch mit fremder Quelle", "    if kamp.startswith(\"boost-\") and (not quelle or quelle in META_QUELLEN):\n",
     "    if kamp.startswith(\"boost-\"):\n"),
    ("Quelle «ig» fehlt", "META_QUELLEN = (\"instagram\", \"facebook\", \"ig\", \"fb\", \"msg\", \"an\")",
     "META_QUELLEN = (\"instagram\", \"facebook\", \"fb\", \"msg\", \"an\")"),
    ("Host-Vergleich ungenau", "    return any(h == m or h.endswith(\".\" + m) for m in META_HOSTS)\n", "    return any(m in h for m in META_HOSTS)\n"),
    ("Länderfilter aus", "        chli = r.get(\"session_country\") in LAENDER\n", "        chli = True\n"),
    ("Testbestellung zählt", "    if o.get(\"test\"):\n", "    if False:\n"),
    ("Stornierte zählt", "    if o.get(\"cancelledAt\"):\n", "    if False:\n"),
    ("eigene Bestellung zählt", "    if eigene_id and kunde == eigene_id:\n", "    if False:\n"),
    ("vor Abo-Beginn zählt", "    if erstellt < seit:\n", "    if False:\n"),
    ("ohne Herkunft still als «andere»", "        return \"unklar\", \"ohne Herkunft\"\n", "        return \"andere\", \"ohne Herkunft\"\n"),
    ("jede Herkunft ist Meta", "        if meta_g:\n", "        if True:\n"),
    ("unfertige Kundenreise zählt", "    if cj.get(\"ready\") is False:\n", "    if False:\n"),
    ("Kauf über lm.facebook.com fällt weg", "        return \"verweis:facebook (lm.facebook.com)\"\n", "        return None\n"),
    ("Unsinn-Anker aus", "    if unsinn != 0:\n", "    if False:\n"),
    ("Kappung nicht erkannt", "    if len(rows) >= LIMIT:\n", "    if False:\n"),
    ("Boost-Anker aus", "        if b < ANKER_MIN:\n", "        if False:\n"),
    ("Zukunftsfilter-Gegenprobe aus", "    if zukunft:\n", "    if False:\n"),
    ("Vortags-Bestellungen in der Liste", "        if (art, text) != (\"raus\", \"vor Abo-Beginn\"):", "        if True:"),
    ("Bestellabfrage ab der genauen Startzeit", "(seit - dt.timedelta(days=1)).strftime(\"%Y-%m-%d\")", "seit.strftime(\"%Y-%m-%dT%H:%M:%SZ\")"),
    ("Ledger mehrmals täglich", "    if not erzwingen and letzter_tag == tag:\n", "    if False:\n"),
    ("⚠️ schon vor dem Entscheidtag", "    warn = e == \"KÜNDIGEN\" and heute >= cfg[\"entscheid_tag\"]\n", "    warn = e == \"KÜNDIGEN\"\n"),
    ("Fehler wird zur Null", "    return f\"META-ONE: unklar ({str(grund)[:120]})\"\n",
     "    return \"META-ONE: 0 Sitz. CH+LI (alle 0) · 0 Körbe · 0 Käufe → KÜNDIGEN\"\n"),
    ("Attrappe ins Standard-Ledger", "        if ATTRAPPE and not os.environ.get(\"META_ONE_LEDGER\"):\n", "        if False:\n"),
    ("ohne Steuerdatei redet die Zeile", "            return 0                     # Abo nicht (mehr) aktiv: die Zeile verstummt\n",
     "            print(\"META-ONE: ?\")\n            return 0\n"),
    ("Fehler mit --zeile bricht ab", "        return 0 if nur_zeile else 3\n", "        return 3\n"),
    # Prüfer 21.12.2026: sechs Schutzbedingungen, die vorher keine Mutante hatten (Selbsttest blieb grün) — je ein Testfall dazu
    ("Verweis über referrer_name fehlt", "    if name in META_VERWEIS:\n", "    if False:\n"),
    ("Welle schluckt Klicks mit fremder UTM", "    if quelle or kamp:\n", "    if (quelle or kamp) and dom != WELLE_DOMAIN:\n"),
    ("Kündigungsfrist am letzten Tag schon vorbei", "    if e == \"KÜNDIGEN\" and heute <= cfg[\"kuendigen_bis\"]:\n",
     "    if e == \"KÜNDIGEN\" and heute < cfg[\"kuendigen_bis\"]:\n"),
    ("Zeile rechnet in UTC statt Zürich", "    heute = jetzt.astimezone(TZ).date()\n", "    heute = jetzt.astimezone(dt.timezone.utc).date()\n"),
    ("Sitzungsfenster ab dem UTC-Tag", "    seit_tag = seit.astimezone(TZ).date()\n", "    seit_tag = seit.astimezone(dt.timezone.utc).date()\n"),
    ("Bestellungen nur eine Seite", "    for _ in range(10):\n", "    for _ in range(1):\n"),
    # Prüfer 21.12.2026: Ledger-Schreibfehler (OSError) — mit --zeile EINE Zeile und Exit 0, im Bericht Exit 1
    ("Ledger-Schreibfehler nicht abgefangen", "            except OSError as e:\n", "            except ValueError as e:\n"),
    ("--zeile verschluckt den Ledger-Hinweis", "        print(z + (\" · \" + hinweis if hinweis else \"\"))\n", "        print(z)\n"),
    ("--zeile druckt den Ledger-Hinweis als zweite Zeile", "        print(z + (\" · \" + hinweis if hinweis else \"\"))\n",
     "        print(z)\n        if hinweis:\n            print(hinweis)\n"),
    ("Ledger-Fehler im Bericht mit Exit 0", "    return 1 if schreibfehler and not nur_zeile else 0\n", "    return 0\n"),
    ("Ledger-Fehler mit --zeile: Exit 1", "    return 1 if schreibfehler and not nur_zeile else 0\n", "    return 1 if schreibfehler else 0\n"),
]


# ---------------------------------------------------------------- Selbsttest (hermetisch: kein Netz, nur Wegwerf-Ordner)

START = dt.datetime(2026, 12, 17, 23, 23, 23, tzinfo=dt.timezone.utc)
CFG = {"start": START, "probe_ende": dt.date(2026, 12, 25), "entscheid_tag": dt.date(2026, 12, 23),
       "kuendigen_bis": dt.date(2026, 12, 24), "preis": "CHF 74/Mt"}
EIGEN = "gid://shopify/Customer/900000000001"


def _z_row(kamp, quelle, medium, name, dom, land, bot, s, k=0, c=0):
    return {"utm_campaign": kamp, "utm_source": quelle, "utm_medium": medium, "referrer_name": name, "referrer_domain": dom,
            "session_country": land, "human_or_bot_session": "bot" if bot else "human", "sessions": str(s),
            "sessions_with_cart_additions": str(k), "sessions_that_completed_checkout": str(c)}


def _heute_zeilen():
    """Nachbau der Messung vom 21.12.2026 (Boost 48, davon CH 4; Verweise ohne UTM 4, davon CH 1; Welle verkleinert)."""
    b = ("boost-schmuck-1712", "instagram", "paid")
    return [
        _z_row(None, None, None, "facebook", "lm.facebook.com", "Switzerland", True, 3606),
        _z_row(None, None, None, "facebook", "lm.facebook.com", "Switzerland", False, 959),
        _z_row(None, None, None, "facebook", "lm.facebook.com", "Poland", True, 65),
        _z_row(None, None, None, "facebook", "lm.facebook.com", "Spain", True, 64),
        _z_row(*b, "facebook", "facebook.com", "Luxembourg", False, 19),
        _z_row(*b, "facebook", "m.facebook.com", "Luxembourg", False, 10),
        _z_row(*b, "instagram", "instagram.com", "Luxembourg", False, 5),
        _z_row(*b, "instagram", "instagram.com", "Switzerland", False, 2),
        _z_row(*b, "facebook", "facebook.com", "United States", True, 2),
        _z_row(*b, "facebook", "facebook.com", "Switzerland", False, 1),
        _z_row(*b, "facebook", "m.facebook.com", "Switzerland", False, 1),
        _z_row(*b, "facebook", "m.facebook.com", "Germany", False, 1),
        _z_row(*b, None, None, "Finland", True, 1),
        _z_row(*b, "instagram", "instagram.com", "Italy", True, 1),
        _z_row(*b, "facebook", "facebook.com", "Spain", False, 1),
        _z_row(*b, None, "luxestyle.ch", "Luxembourg", False, 1),
        _z_row(*b, "facebook", "facebook.com", "Serbia", False, 1),
        _z_row(*b, "facebook", "facebook.com", "Germany", False, 1),
        _z_row(*b, "facebook", "m.facebook.com", "Hungary", False, 1),
        _z_row(None, None, None, "facebook", "m.facebook.com", "United States", True, 2),
        _z_row(None, None, None, "facebook", "facebook.com", "United States", True, 1),
        _z_row(None, None, None, "facebook", "m.facebook.com", "Switzerland", True, 1),
    ]


def _besuch(quelle_text=None, url=None, utm=None):
    return {"source": quelle_text, "referrerUrl": url, "landingPage": "https://luxestyle.ch/", "utmParameters": utm}


def _bestellung(name, zeit="2026-12-20T10:00:00Z", erster=None, letzter=None, test=False, storno=None, kunde="gid://shopify/Customer/1",
                ready=True, reise=True):
    cj = None
    if reise:
        cj = {"ready": ready, "momentsCount": {"count": int(bool(erster or letzter))}, "firstVisit": erster, "lastVisit": letzter}
    return {"name": name, "createdAt": zeit, "test": test, "cancelledAt": storno, "customer": {"id": kunde}, "customerJourneySummary": cj}


def _attrappen(rows, bestellungen, unsinn=0, zukunft=None):
    def ql(q):
        return [{"sessions": str(unsinn)}] if UNSINN in q else rows

    def gql_f(q, v=None):
        knoten = (zukunft or []) if (v or {}).get("q") == ZUKUNFT else bestellungen
        return {"orders": {"nodes": knoten, "pageInfo": {"hasNextPage": False, "endCursor": None}}}
    return ql, gql_f


def _schnappschuss(pfade):
    aus = {}
    for p in pfade:
        try:
            st = os.stat(p)
            aus[p] = (st.st_size, st.st_mtime_ns)
        except OSError:
            aus[p] = None
    return aus


def _umgebung(**neu):
    env = {k: v for k, v in os.environ.items() if not k.startswith("META_ONE_")}
    env.update({k: v for k, v in neu.items() if v is not None})
    return env


def selbsttest(kopie=True):
    ergebnisse = []

    def pruefe(name, bed):
        ergebnisse.append((name, bool(bed)))
        if not bed:
            print("  FEHLER  " + name)

    echte = [os.path.join(REPO, "dropship", "_meta_one_stand.jsonl"), os.path.join(REPO, "dropship", "_meta_one_aktiv.txt")]
    vorher = _schnappschuss(echte)
    jetzt = dt.datetime(2026, 12, 21, 18, 0, tzinfo=dt.timezone.utc)

    # 1) Regel: Grenzfälle 99/100 Sitzungen, 2/3 Körbe, 0/1 Kauf — je Bedingung ein Fall, in dem nur sie entscheidet
    pruefe("100 Sitzungen + 3 Körbe → BLEIBEN", entscheid(100, 3, 0) == "BLEIBEN")
    pruefe("99 Sitzungen + 3 Körbe → KÜNDIGEN", entscheid(99, 3, 0) == "KÜNDIGEN")
    pruefe("100 Sitzungen + 2 Körbe → KÜNDIGEN", entscheid(100, 2, 0) == "KÜNDIGEN")
    pruefe("1 Kauf ohne Sitzungen → BLEIBEN", entscheid(0, 0, 1) == "BLEIBEN")
    pruefe("0 Käufe, 0 Sitzungen → KÜNDIGEN", entscheid(0, 0, 0) == "KÜNDIGEN")
    pruefe("10'000 Sitzungen ohne Korb → KÜNDIGEN", entscheid(10000, 0, 0) == "KÜNDIGEN")
    pruefe("99 Sitzungen + 50 Körbe → KÜNDIGEN", entscheid(99, 50, 0) == "KÜNDIGEN")
    for falsch in (-1, None, True, 1.5, "3"):
        try:
            entscheid(falsch, 3, 0)
            pruefe(f"Unsinn-Eingabe {falsch!r} wird abgelehnt", False)
        except ValueError:
            pruefe(f"Unsinn-Eingabe {falsch!r} wird abgelehnt", True)

    # 2) Zuordnung je Zeile
    g = gruppe_sitzung
    pruefe("meta-one (Bio)", g(_z_row("meta-one", "instagram", "bio", "instagram", "l.instagram.com", "Switzerland", False, 1)) == "meta-one")
    pruefe("meta-one-link (Kampagne)", g(_z_row("meta-one-link", "instagram", "social", None, None, "Switzerland", False, 1)) == "meta-one-link")
    pruefe("meta-one + post_link → meta-one-link", g(_z_row("meta-one", "instagram", "post_link", None, None, "Switzerland", False, 1)) == "meta-one-link")
    pruefe("boost-* mit Meta-Quelle", g(_z_row("boost-x", "instagram", "paid", None, None, "Switzerland", False, 1)) == "boost:boost-x")
    pruefe("boost-* ohne Quelle", g(_z_row("boost-x", None, None, None, None, "Switzerland", False, 1)) == "boost:boost-x")
    pruefe("boost-* mit fremder Quelle (google) ist kein Meta", g(_z_row("boost-x", "google", "cpc", None, None, "Switzerland", False, 1)) is None)
    pruefe("utm_source «ig» (Meta-Anzeige) → meta-utm", g(_z_row("x1", "ig", "paid", None, None, "Switzerland", False, 1)) == "meta-utm:x1")
    pruefe("utm_source facebook ohne Kampagne", g(_z_row(None, "facebook", "page", None, None, "Switzerland", False, 1)) == "meta-utm:(ohne Kampagne)")
    pruefe("Welle: lm.facebook.com ohne UTM", g(_z_row(None, None, None, "facebook", "lm.facebook.com", "Switzerland", True, 1)) == "welle")
    pruefe("lm.facebook.com MIT utm meta-one zählt", g(_z_row("meta-one", "facebook", "page", "facebook", "lm.facebook.com", "Switzerland", False, 1)) == "meta-one")
    pruefe("Verweis m.facebook.com ohne UTM zählt", g(_z_row(None, None, None, "facebook", "m.facebook.com", "Switzerland", False, 1)) == "verweis:facebook")
    pruefe("Verweis instagram.com ohne UTM zählt", g(_z_row(None, None, None, "instagram", "instagram.com", "Switzerland", False, 1)) == "verweis:instagram")
    pruefe("Verweis nur über die Domain (l.instagram.com)", g(_z_row(None, None, None, None, "l.instagram.com", "Switzerland", False, 1)) == "verweis:instagram")
    pruefe("fremde UTM (google) schlägt den Facebook-Verweis", g(_z_row("sag_organic", "google", "product_sync", "facebook", "facebook.com", "Switzerland", False, 1)) is None)
    pruefe("notfacebook.com ist kein Meta", g(_z_row(None, None, None, None, "notfacebook.com", "Switzerland", False, 1)) is None)
    pruefe("ChatGPT ist kein Meta", g(_z_row(None, "chatgpt.com", None, "chatgpt", "chatgpt.com", "Switzerland", False, 1)) is None)
    pruefe("TikTok ist kein Meta", g(_z_row(None, None, None, "tiktok", "tiktok.com", "Switzerland", False, 1)) is None)
    # Prüfer 21.12.2026: zwei Zuordnungsfälle ohne Testfall
    pruefe("Verweis nur über referrer_name (Domain leer) zählt", g(_z_row(None, None, None, "facebook", None, "Switzerland", False, 1)) == "verweis:facebook")
    pruefe("lm.facebook.com mit fremder UTM ist weder Meta noch Welle",
           g(_z_row("sag_organic", "google", "product_sync", "facebook", "lm.facebook.com", "Switzerland", False, 1)) is None)

    # 3) Summen: Nachbau vom 21.12., Welle nie gezählt, Länderfilter
    a = zaehlen(_heute_zeilen())
    pruefe("gezählt alle = 52 (Boost 48 + Verweis 4)", a["gezaehlt"]["sitz_alle"] == 52)
    pruefe("gezählt CH+LI = 5 (Boost 4 + Verweis 1)", a["gezaehlt"]["sitz_chli"] == 5)
    pruefe("Boost 48, davon CH+LI 4", a["gruppen"]["boost:boost-schmuck-1712"]["sitz_alle"] == 48 and a["gruppen"]["boost:boost-schmuck-1712"]["sitz_chli"] == 4)
    pruefe("Welle 4'694 steht getrennt", a["welle"]["sitz_alle"] == 4694 and a["welle"]["sitz_chli"] == 4565)
    pruefe("Bots gezählt 8 (Boost 4 + Verweis 4)", a["gezaehlt"]["bots_alle"] == 8)
    li = zaehlen([_z_row("meta-one", "instagram", "bio", None, None, "Liechtenstein", False, 3, 1)])
    pruefe("Liechtenstein zählt zur Schwelle", li["gezaehlt"]["sitz_chli"] == 3 and li["gezaehlt"]["koerbe_chli"] == 1)
    gross = _heute_zeilen() + [_z_row(None, None, None, "facebook", "lm.facebook.com", "Switzerland", False, 7462, 3)]
    b2 = zaehlen(gross)
    pruefe("7'462 Wellen-Sitzungen mit 3 Körben ändern die gezählten Zahlen nicht",
           b2["gezaehlt"] == a["gezaehlt"] and b2["welle"]["sitz_alle"] == 4694 + 7462 and b2["welle"]["koerbe_alle"] == 3)
    pruefe("… und das Urteil bleibt KÜNDIGEN", entscheid(b2["gezaehlt"]["sitz_chli"], b2["gezaehlt"]["koerbe_chli"], 0) == "KÜNDIGEN")

    # 4) Bestellungen
    ig = _besuch("Instagram", "https://l.instagram.com/", {"source": "instagram", "medium": "post_link", "campaign": "meta-one", "content": "Dg5mJSETff8"})
    lm = _besuch("Facebook", "https://lm.facebook.com/", None)
    gpt = _besuch("ChatGPT", None, {"source": "chatgpt.com", "medium": None, "campaign": None, "content": None})
    goo = _besuch("Google", "https://www.google.com/", {"source": "google", "medium": "product_sync", "campaign": "sag_organic", "content": None})
    u = bestellung_urteil
    pruefe("Kauf über Instagram-Beitragslink → meta-one-link", u(_bestellung("#1", letzter=ig, erster=ig), EIGEN, START) == ("meta", "meta-one-link"))
    pruefe("Kauf: erster Besuch Instagram, letzter Google → Meta", u(_bestellung("#2", erster=ig, letzter=goo), EIGEN, START)[0] == "meta")
    pruefe("Kauf nur über Verweis l.instagram.com", u(_bestellung("#3", letzter=_besuch(None, "https://l.instagram.com/x", None)), EIGEN, START) == ("meta", "verweis:instagram"))
    pruefe("Kauf über lm.facebook.com ohne UTM zählt (Bestellungen sind nie Bots)",
           u(_bestellung("#4", letzter=lm, erster=lm), EIGEN, START) == ("meta", "verweis:facebook (lm.facebook.com)"))
    pruefe("Kauf mit ChatGPT-Herkunft ist kein Meta-Kauf", u(_bestellung("#5", letzter=gpt, erster=gpt), EIGEN, START) == ("andere", "chatgpt.com"))
    pruefe("Bestellung ohne Herkunft → unklar", u(_bestellung("#6"), EIGEN, START) == ("unklar", "ohne Herkunft"))
    pruefe("Bestellung ohne Kundenreise → unklar", u(_bestellung("#7", reise=False), EIGEN, START) == ("unklar", "keine Kundenreise"))
    pruefe("unfertige Kundenreise mit Meta-Besuch → unklar (noch nicht zählen)", u(_bestellung("#8", letzter=ig, ready=False), EIGEN, START)[0] == "unklar")
    pruefe("stornierte Meta-Bestellung zählt nicht", u(_bestellung("#9", letzter=ig, storno="2026-12-20T11:00:00Z"), EIGEN, START)[0] == "raus")
    pruefe("Test-Meta-Bestellung zählt nicht", u(_bestellung("#10", letzter=ig, test=True), EIGEN, START)[0] == "raus")
    pruefe("eigene Meta-Bestellung zählt nicht", u(_bestellung("#11", letzter=ig, kunde=EIGEN), EIGEN, START)[0] == "raus")
    pruefe("Meta-Bestellung vor Abo-Beginn zählt nicht", u(_bestellung("#12", zeit="2026-12-17T20:59:00Z", letzter=ig), EIGEN, START)[0] == "raus")
    pruefe("Bestellung ohne Datum → unklar", u(_bestellung("#13", zeit="kaputt", letzter=ig), EIGEN, START)[0] == "unklar")
    pruefe("eigene Bestellung VOR Abo-Beginn heisst «vor Abo-Beginn» (Fenster zuerst)",
           u(_bestellung("#1067", zeit="2026-12-17T18:35:36Z", kunde=EIGEN, storno="2026-12-18T00:00:00Z"), EIGEN, START) == ("raus", "vor Abo-Beginn"))
    pruefe("ohne eigene ID zählt die Kunden-ID nicht als eigene", u(_bestellung("#14", letzter=ig, kunde=""), "", START)[0] == "meta")

    # 5) Messung durch die echte Kette (Attrappen), Zeile, Anker, Fehlerwege
    ql, gq = _attrappen(_heute_zeilen(), [_bestellung("#1067", zeit="2026-12-17T18:35:36Z", letzter=_besuch("direct"), kunde=EIGEN)])
    m = messen(CFG, jetzt, ql, gq, EIGEN)
    soll = ("META-ONE: 5 Sitz. CH+LI (alle 52) · 0 Körbe · 0 Käufe → KÜNDIGEN bis 24.12. (sonst CHF 74/Mt) · "
            "Welle lm.facebook.com 4'694 nicht gezählt")
    pruefe("Zeile vom 21.12. (Nachbau) wörtlich", zeile(m, CFG, jetzt) == soll)
    pruefe("Bestellungen vor dem Abo-Beginn stehen nicht in der Liste", m["bestellungen"] == [])
    pruefe("am 23.12. trägt KÜNDIGEN ein ⚠️", zeile(m, CFG, dt.datetime(2026, 12, 23, 18, 0, tzinfo=dt.timezone.utc)).startswith("\u26a0\ufe0f META-ONE: "))
    pruefe("am 22.12. noch kein ⚠️", zeile(m, CFG, dt.datetime(2026, 12, 22, 22, 59, tzinfo=dt.timezone.utc)).startswith("META-ONE: "))
    pruefe("nach dem 24.12.: Probe vorbei", "Probe vorbei, Abo kostet CHF 74/Mt" in zeile(m, CFG, dt.datetime(2026, 12, 26, 9, 0, tzinfo=dt.timezone.utc)))
    # Prüfer 21.12.2026: der letzte Kündigungstag und die Zürcher Mitternacht hatten keinen Testfall
    pruefe("am 24.12. (letzter Kündigungstag) steht noch «bis 24.12.»",
           "KÜNDIGEN bis 24.12. (sonst CHF 74/Mt)" in zeile(m, CFG, dt.datetime(2026, 12, 24, 20, 0, tzinfo=dt.timezone.utc)))
    pruefe("Zürcher Tag zählt: 22.12. 23:30 UTC (= 23.12. 00:30 Zürich) trägt ⚠️",
           zeile(m, CFG, dt.datetime(2026, 12, 22, 23, 30, tzinfo=dt.timezone.utc)).startswith("\u26a0\ufe0f META-ONE: "))
    pruefe("Attrappen-Zeile ist als solche markiert", zeile(m, CFG, jetzt, attrappe=True).startswith("META-ONE (ATTRAPPE): "))
    mit_kauf = _bestellung("#1070", letzter=ig, erster=ig)
    m2 = messen(CFG, jetzt, *_attrappen(_heute_zeilen(), [mit_kauf, _bestellung("#1071")]), EIGEN)
    z2 = zeile(m2, CFG, dt.datetime(2026, 12, 23, 18, 0, tzinfo=dt.timezone.utc))
    pruefe("1 Meta-Kauf → BLEIBEN, ohne ⚠️", m2["entscheid"] == "BLEIBEN" and z2.startswith("META-ONE: ") and "→ BLEIBEN (ab 25.12. CHF 74/Mt)" in z2)
    pruefe("Bestellung ohne Herkunft steht in der Zeile", "1 Bestellung(en) ohne Herkunft (#1071)" in z2)
    viel = [_z_row("meta-one", "instagram", "bio", None, None, "Luxembourg", False, 150, 5)]
    m3 = messen(CFG, jetzt, *_attrappen(_heute_zeilen() + viel, []), EIGEN)
    pruefe("150 Sitzungen + 5 Körbe nur im Ausland → KÜNDIGEN mit Hinweis «alle Länder: BLEIBEN»",
           m3["entscheid"] == "KÜNDIGEN" and m3["entscheid_alle"] == "BLEIBEN" and "alle Länder: BLEIBEN" in zeile(m3, CFG, jetzt))
    rand = [_z_row("meta-one", "instagram", "bio", None, None, "Switzerland", False, 95, 3)]
    pruefe("Kette: CH+LI 100 Sitzungen + 3 Körbe → BLEIBEN", messen(CFG, jetzt, *_attrappen(_heute_zeilen() + rand, []), EIGEN)["entscheid"] == "BLEIBEN")
    rand99 = [_z_row("meta-one", "instagram", "bio", None, None, "Switzerland", False, 94, 3)]
    pruefe("Kette: CH+LI 99 Sitzungen + 3 Körbe → KÜNDIGEN", messen(CFG, jetzt, *_attrappen(_heute_zeilen() + rand99, []), EIGEN)["entscheid"] == "KÜNDIGEN")

    def wirft(name, **kw):
        rows = kw.get("rows", _heute_zeilen())
        try:
            messen(kw.get("cfg", CFG), kw.get("jetzt", jetzt), *_attrappen(rows, [], kw.get("unsinn", 0), kw.get("zukunft")), EIGEN)
            pruefe(name, False)
        except Messfehler:
            pruefe(name, True)
    wirft("Unsinn-Kampagne mit Sitzungen → unklar", unsinn=5)
    wirft("gekappte Abfrage (1000 Zeilen) → unklar", rows=_heute_zeilen() + [_z_row(None, None, None, "tiktok", "tiktok.com", "Spain", True, 1)] * 978)
    wirft("Boost-Anker 47 statt 48 → unklar", rows=[r for r in _heute_zeilen() if not (r["session_country"] == "Hungary")])
    wirft("Bestell-Zukunftsfilter liefert Bestellungen → unklar", zukunft=[_bestellung("#9999")])
    try:
        cfg_spaet = dict(CFG, start=dt.datetime(2026, 12, 19, 0, 0, tzinfo=dt.timezone.utc))
        messen(cfg_spaet, jetzt, *_attrappen([], []), EIGEN)
        pruefe("Fenster ohne den 18.12.: kein Boost-Anker verlangt", True)
    except Messfehler:
        pruefe("Fenster ohne den 18.12.: kein Boost-Anker verlangt", False)
    gesehen = []

    def gql_mitschrift(q, v=None):
        gesehen.append((v or {}).get("q"))
        return {"orders": {"nodes": [], "pageInfo": {"hasNextPage": False, "endCursor": None}}}
    bestellungen_holen(gql_mitschrift, START)
    pruefe("Bestellabfrage: Zukunfts-Gegenprobe, dann ab dem Vortag (Shopify rechnet in Tagen)", gesehen == [ZUKUNFT, "created_at:>=2026-12-16"])
    # Prüfer 21.12.2026: Sitzungsfenster (Zürcher Tag des Abo-Beginns) und Blättern der Bestellungen hatten keinen Testfall
    abfragen = []

    def ql_mitschrift(q):
        abfragen.append(q)
        return [{"sessions": "0"}] if UNSINN in q else _heute_zeilen()
    messen(CFG, jetzt, ql_mitschrift, _attrappen([], [])[1], EIGEN)
    pruefe("Sitzungsfenster ab dem Zürcher Tag des Abo-Beginns (18.12., nicht der UTC-Tag 17.12.)",
           any("SINCE 2026-12-18 UNTIL today" in q for q in abfragen) and not any("2026-12-17" in q for q in abfragen))
    seiten = {None: ("#A", True, "c1"), "c1": ("#B", False, None)}

    def gql_seiten(q, v=None):
        v = v or {}
        if v.get("q") == ZUKUNFT:
            return {"orders": {"nodes": [], "pageInfo": {"hasNextPage": False, "endCursor": None}}}
        name, weiter, cursor = seiten[v.get("n")]
        return {"orders": {"nodes": [{"name": name}], "pageInfo": {"hasNextPage": weiter, "endCursor": cursor}}}
    try:
        geholt = [o["name"] for o in bestellungen_holen(gql_seiten, START)]
    except Messfehler:
        geholt = None
    pruefe("Bestellungen über zwei Seiten werden vollständig geholt", geholt == ["#A", "#B"])
    pruefe("Fehlerzeile sagt «unklar», nie eine Zahl", unklar_zeile("x") == "META-ONE: unklar (x)")
    try:
        ql_ueber(lambda q, v=None: {"shopifyqlQuery": {"parseErrors": ["kaputt"], "tableData": None}}, "FROM x")
        pruefe("ShopifyQL-Parsefehler → Messfehler", False)
    except Messfehler:
        pruefe("ShopifyQL-Parsefehler → Messfehler", True)
    pruefe("Hauptabfrage: Kampagnen, Quellen, Verweise, Länder, Limit", all(t in abfrage_haupt(dt.date(2026, 12, 18)) for t in (
        "utm_campaign STARTS WITH 'boost-'", "'meta-one', 'meta-one-link'", "referrer_name IN ('facebook', 'instagram')",
        "session_country", "SINCE 2026-12-18 UNTIL today", f"LIMIT {LIMIT}")))

    # 6) Ledger, CLI und Steuerdatei — alles in einem Wegwerf-Ordner, Kommandozeile immer auf einer KOPIE (deren Standardpfade liegen im Wegwerf-Ordner)
    tmp = tempfile.mkdtemp(prefix="meta_one_test_")
    try:
        lp = os.path.join(tmp, "ledger.jsonl")
        pruefe("Ledger: erste Zeile des Tages", ledger_schreiben(lp, m, soll, jetzt) is True)
        pruefe("Ledger: zweite am selben Tag nicht", ledger_schreiben(lp, m, soll, jetzt + dt.timedelta(hours=3)) is False)
        pruefe("Ledger: --erzwingen schreibt trotzdem", ledger_schreiben(lp, m, soll, jetzt, erzwingen=True) is True)
        pruefe("Ledger: neuer Tag schreibt", ledger_schreiben(lp, m, soll, jetzt + dt.timedelta(days=1)) is True)
        with open(lp, encoding="utf-8") as f:
            zl = [json.loads(x) for x in f if x.strip()]
        pruefe("Ledger: 3 Zeilen, Felder da, keine Kundendaten", len(zl) == 3 and zl[0]["sitz_chli"] == 5 and zl[0]["welle_sitz"] == 4694
               and "customer" not in json.dumps(zl))
        werk = os.path.join(tmp, "werk")
        os.makedirs(os.path.join(werk, "tools"))
        os.makedirs(os.path.join(werk, "dropship"))
        prog = os.path.join(werk, "tools", "meta_one_messung.py")
        shutil.copy2(os.path.abspath(__file__), prog)
        aktiv = os.path.join(tmp, "aktiv.txt")
        with open(aktiv, "w", encoding="utf-8") as f:
            f.write("# Test\nstart\t2026-12-17T23:23:23Z\nprobe_ende\t2026-12-25\nentscheid_tag\t2099-12-30\nkuendigen_bis\t2099-12-31\npreis\tCHF 74/Mt\n")
        grow = os.path.join(tmp, "grow.txt")
        with open(grow, "w", encoding="utf-8") as f:
            f.write(f"eigene_kunden_id\t{EIGEN}\n")
        att = os.path.join(tmp, "attrappe.json")
        with open(att, "w", encoding="utf-8") as f:
            json.dump({"unsinn": [{"sessions": "0"}], "haupt": _heute_zeilen(), "zukunft": [],
                       "bestellungen": [_bestellung("#1070", letzter=ig, erster=ig, kunde=EIGEN)]}, f)
        att_kaputt = os.path.join(tmp, "attrappe_kaputt.json")
        with open(att_kaputt, "w", encoding="utf-8") as f:
            json.dump({"unsinn": [{"sessions": "3"}], "haupt": _heute_zeilen(), "zukunft": [], "bestellungen": []}, f)
        lc = os.path.join(tmp, "ledger_cli.jsonl")

        def lauf(*args, **env):
            r = subprocess.run([sys.executable, prog, *args], cwd=tmp, env=_umgebung(**env), capture_output=True, text=True, timeout=120)
            return r.returncode, r.stdout.strip()
        rc, out = lauf("--zeile", META_ONE_AKTIV=aktiv, META_ONE_GROW=grow, META_ONE_ATTRAPPE=att)
        pruefe("CLI --zeile: Exit 0, eine Zeile, eigene Bestellung nicht gezählt",
               rc == 0 and out == "META-ONE (ATTRAPPE): 5 Sitz. CH+LI (alle 52) · 0 Körbe · 0 Käufe → KÜNDIGEN bis 31.12. (sonst CHF 74/Mt) · Welle lm.facebook.com 4'694 nicht gezählt")
        laeufe = [lauf("--zeile", "--ledger", META_ONE_AKTIV=aktiv, META_ONE_GROW=grow, META_ONE_ATTRAPPE=att, META_ONE_LEDGER=lc) for _ in range(2)]
        with open(lc, encoding="utf-8") as f:
            pruefe("CLI --ledger zweimal am selben Tag → 1 Zeile", sum(1 for x in f if x.strip()) == 1)
        pruefe("CLI --zeile --ledger (schreibbar): beide Läufe Exit 0, je EINE Zeile ohne Ledger-Hinweis",
               all(rc == 0 and len(out.splitlines()) == 1 and "Ledger" not in out for rc, out in laeufe))
        rc, out = lauf("--zeile", "--ledger", META_ONE_AKTIV=aktiv, META_ONE_GROW=grow, META_ONE_ATTRAPPE=att)
        pruefe("CLI: Attrappe schreibt nie ins Standard-Ledger", rc == 0 and not os.path.exists(os.path.join(werk, "dropship", "_meta_one_stand.jsonl")))
        pruefe("CLI: … und mit --zeile steht der Hinweis in derselben EINEN Zeile (Prüfer 21.12.)", len(out.splitlines()) == 1
               and out.endswith(" nicht gezählt · Ledger nicht geschrieben (Attrappen-Daten gehören nie ins Standard-Ledger)"))
        # Prüfer 21.12.2026: Ledger nicht schreibbar (Ordner fehlt) — vorher Exit 1 und im Aufseher eine zweite Zeile «unklar»
        kaputt = os.path.join(tmp, "gibt_es_nicht", "ledger.jsonl")
        rc, out = lauf("--zeile", "--ledger", META_ONE_AKTIV=aktiv, META_ONE_GROW=grow, META_ONE_ATTRAPPE=att, META_ONE_LEDGER=kaputt)
        pruefe("CLI --zeile --ledger, Ledger nicht schreibbar: Exit 0, EINE Zeile mit Messung und «Ledger nicht geschrieben (…)»",
               rc == 0 and len(out.splitlines()) == 1 and out.startswith("META-ONE (ATTRAPPE): 5 Sitz. CH+LI (alle 52)")
               and " nicht gezählt · Ledger nicht geschrieben (FileNotFoundError: " in out and out.endswith(")") and not os.path.exists(kaputt))
        rc, out = lauf("--ledger", META_ONE_AKTIV=aktiv, META_ONE_GROW=grow, META_ONE_ATTRAPPE=att, META_ONE_LEDGER=kaputt)
        pruefe("CLI Bericht --ledger, Ledger nicht schreibbar: Bericht, Zeile, Hinweis als eigene Zeile, Exit 1 (kein Absturz)",
               rc == 1 and "GEZÄHLT" in out and out.splitlines()[-1].startswith("Ledger nicht geschrieben (FileNotFoundError")
               and out.splitlines()[-2].startswith("META-ONE (ATTRAPPE): 5 Sitz."))
        rc, out = lauf("--zeile", META_ONE_AKTIV=os.path.join(tmp, "fehlt.txt"), META_ONE_ATTRAPPE=att)
        pruefe("CLI ohne Steuerdatei: --zeile schweigt (Exit 0)", rc == 0 and out == "")
        rc, out = lauf(META_ONE_AKTIV=os.path.join(tmp, "fehlt.txt"), META_ONE_ATTRAPPE=att)
        pruefe("CLI ohne Steuerdatei: Bericht → Exit 3", rc == 3)
        rc, out = lauf("--zeile", META_ONE_AKTIV=aktiv, META_ONE_GROW=grow, META_ONE_ATTRAPPE=att_kaputt)
        pruefe("CLI Messfehler mit --zeile: «META-ONE: unklar (…)», Exit 0", rc == 0 and out.startswith("META-ONE: unklar (Messfehler: Unsinn-Kampagne"))
        rc, out = lauf(META_ONE_AKTIV=aktiv, META_ONE_GROW=grow, META_ONE_ATTRAPPE=att_kaputt)
        pruefe("CLI Messfehler im Bericht → Exit 3", rc == 3 and "unklar" in out)
        rc, out = lauf("--json", os.path.join(tmp, "m.json"), META_ONE_AKTIV=aktiv, META_ONE_GROW=grow, META_ONE_ATTRAPPE=att)
        with open(os.path.join(tmp, "m.json"), encoding="utf-8") as f:
            mj = json.load(f)
        pruefe("CLI Bericht + --json: Exit 0, Tabelle und JSON stimmen", rc == 0 and "GEZÄHLT" in out and mj["gezaehlt"]["sitz_alle"] == 52
               and mj["bestellungen"][0]["art"] == "raus")

        # 7) Gegenprobe: der ganze Selbsttest auf einer Kopie an einem anderen Pfad (fängt fest verdrahtete Pfade)
        if kopie:
            ziel = os.path.join(tmp, "anderer", "pfad", "tief", "meta_one_messung.py")
            os.makedirs(os.path.dirname(ziel))
            shutil.copy2(os.path.abspath(__file__), ziel)
            r = subprocess.run([sys.executable, ziel, "--selbsttest", "--ohne-kopie"], cwd=tmp, env=_umgebung(), capture_output=True, text=True, timeout=300)
            pruefe("Kopie an anderem Pfad: Selbsttest grün", r.returncode == 0 and "SELBSTTEST OK" in r.stdout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    pruefe("echte Ledger-/Steuerdatei unberührt", _schnappschuss(echte) == vorher)

    falsch = [n for n, ok in ergebnisse if not ok]
    if falsch:
        print(f"SELBSTTEST FEHLER ({len(falsch)} von {len(ergebnisse)})")
        return 1
    print(f"SELBSTTEST OK ({len(ergebnisse)} Prüfungen)")
    return 0


def mutation():
    """Je Schutzbedingung eine Kopie OHNE sie (an einem anderen Pfad); ihr Selbsttest MUSS rot werden."""
    with open(os.path.abspath(__file__), encoding="utf-8") as f:
        quelle = f.read()
    marke = "# === MUTATIONS" + "LISTE ==="
    kopf, trenner, rest = quelle.partition(marke)
    if not trenner:
        print("MUTATION: Marke fehlt")
        return 1
    tmp = tempfile.mkdtemp(prefix="meta_one_mut_")
    erkannt, fehler = 0, []
    try:
        for i, (name, alt, neu) in enumerate(MUTATIONEN):
            n = kopf.count(alt)
            if n != 1:
                fehler.append(f"{name}: Stelle {n}× statt 1× im Code")
                continue
            ziel = os.path.join(tmp, f"m{i:02d}", "meta_one_messung.py")
            os.makedirs(os.path.dirname(ziel))
            with open(ziel, "w", encoding="utf-8") as f:
                f.write(kopf.replace(alt, neu) + trenner + rest)
            try:
                r = subprocess.run([sys.executable, ziel, "--selbsttest", "--ohne-kopie"], cwd=os.path.dirname(ziel), env=_umgebung(),
                                   capture_output=True, text=True, timeout=300)
                rot = r.returncode != 0
            except subprocess.TimeoutExpired:
                rot = True
            if rot:
                erkannt += 1
            else:
                fehler.append(f"{name}: NICHT erkannt")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for x in fehler:
        print("  " + x)
    print(f"MUTATION: {erkannt}/{len(MUTATIONEN)} erkannt" + ("" if not fehler else f" — {len(fehler)} Lücke(n)"))
    return 0 if not fehler and erkannt == len(MUTATIONEN) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
