#!/usr/bin/env python3
"""filtergrenze_wache.py — Shopify blendet ALLE Filter einer Kollektion aus, sobald sie > 5'000 aktive Produkte hat.

GEMESSEN 04.10.2026: «Schmuck & Uhren» 4'932 aktiv → Filter da; «Schuhe» 5'498 → keine; nach Umstellung (ohne Kinderschuhe,
eigener Menüpunkt) 4'293 → Filter da. «Wohnen & Garten» ohne Küche (eigener Menüpunkt) 6'513 → 4'772 → Filter da.
QUELLE: help.shopify.com/en/manual/online-store/storefront-search/search-and-discovery-filters.
Bewusst über der Grenze (Inhalt würde sonst verfälscht): «Damen» (~9'800), Preis-Geschenkseiten (28'000–45'000).
Meldet jede Hauptmenü-Kollektion ab WARN (4'800) aktiven Produkten — Neuimporte schieben Kategorien über die Grenze.
Schreibt keine Shop-Daten. Eine Zeile «FILTERGRENZE: …»; seit 22.10.2026 zusätzlich dropship/_filtergrenze_stand.json (Stand der letzten Messung) und eine
Ampelzeile (`zeile()`): GEMESSEN 22.10. standen drei Menü-Kollektionen wieder über der Grenze (5'323 / 5'656 / 5'307), obwohl die Wache seit 04.10. täglich lief —
ihr Ergebnis landete nur in /tmp/filtergrenze_wache.log, das niemand las. Abhilfe-Werkzeug: automation/filtergrenze_reparieren.py.

HUB «Elektronik & Technik» (08.12.2026, dropship/elektronik-hub-0812/c_plan.md): der Hub steht im PLAN als UND-Umbau (Tag elektronik UND NICHT die Familie «Smartwatches & Wearables»,
3'425 sichtbar). Seine Schwellen sind enger: ℹ️ ab 4'000 (die Reserve von 1'000 ist aufgebraucht → Leiter Stufe 2 vorbereiten), ⚠️ ab 4'300 (Stufe 2 JETZT; bei Stosstempo 11 je Stunde
sind es dann noch 2,7 Tage bis 5'000 — die alte Schwelle 4'800 = 0,7 Tage kam für einen Tageslauf zu spät). Dazu die Spiegel-Prüfung (`spiegel_befunde`): «keine Waisen» gilt nur, solange
jede NICHT-Bedingung des Hubs durch die Regel eines Kind-Menüpunkts gespiegelt ist; ein Handwerkzeug (suchbegriff_kollektionen.py, kategorien_anlegen.mjs …), das ein Familien-Kind
verkürzt, würde sonst still Waisen erzeugen. → ⚠️ FILTERGRENZE-REGEL; nicht prüfbar → ℹ️, nie still «ok».
"""
import json, os, sys, urllib.parse
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql  # noqa: E402

WARN = int(os.environ.get("WARN", "4800"))
SCHWELLE = {"elektronik-technik": (4000, 4300)}   # Handle → (ℹ️ ab, ⚠️ ab); alle anderen: ℹ️ ab WARN, ⚠️ erst über 5'000
BEWUSST = {"damen-mode", "unter-chf-25", "kleine-geschenke-mitbringsel", "geschenke-unter-50-franken",
           "geschenke-unter-100-franken", "🎁-geschenke-bis-chf-30"}


STAND = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dropship", "_filtergrenze_stand.json")
STAND_ALT_H = 36


def bewerte(stand, jetzt=None):
    """Rein: Ampeltext oder None. ⚠️ ab Überschreitung der Grenze, ℹ️ bei Annäherung oder veralteter Messung, sonst schweigen."""
    jetzt = jetzt or datetime.now(timezone.utc)
    if not stand or "zeit" not in stand:
        return "FILTERGRENZE: unklar (keine Messung in dropship/_filtergrenze_stand.json)"
    try:
        alter = (jetzt - datetime.fromisoformat(stand["zeit"])).total_seconds() / 3600.0
    except Exception:
        return "FILTERGRENZE: unklar (Zeitstempel unlesbar)"
    ueber = {h: n for h, n in (stand.get("werte") or {}).items() if n > 5000}
    if ueber:
        return ("⚠️ FILTERGRENZE: " + " · ".join(f"{h} {n}" for h, n in sorted(ueber.items())) + " aktive Produkte > 5'000 — Shopify blendet dort ALLE Filter aus; "
                "Abhilfe automation/filtergrenze_reparieren.py (PLAN anpassen: Regel einer Unterkategorie mit eigenem Menüpunkt streichen); "
                "steht die Kollektion in kategorie_rein_2.py CFG (Kinder & Baby, Haustier, Handy, Büro …), dort `ohne_tags` setzen — sonst schreibt der Tageslauf die Regel zurück")
    waisen = {h: n for h, n in (stand.get("waisen") or {}).items() if n is not None and n > 0}
    if waisen:
        return ("⚠️ FILTERGRENZE-WAISEN: " + " · ".join(f"{h} {n}" for h, n in sorted(waisen.items())) + " aktive Produkte der beim Filtergrenzen-Schnitt entfernten Regel stehen in KEINER "
                "Kollektion des Menü-Teilbaums mehr (nicht mehr auffindbar) — automation/filtergrenze_reparieren.py (KIND_ERWEITERN / TAGS_AUS_TYP)")
    eng = {h: n for h, n in (stand.get("werte") or {}).items() if h in SCHWELLE and n >= SCHWELLE[h][1]}
    if eng:
        return ("⚠️ FILTERGRENZE: " + " · ".join(f"{h} {n}" for h, n in sorted(eng.items())) + f" aktive Produkte ≥ {SCHWELLE[sorted(eng)[0]][1]:,}".replace(",", "'") + " — die Reserve unter 5'000 ist fast weg: "
                "Leiter Stufe 2 am selben Tag schreiben (dropship/elektronik-hub-0812/c_plan.md §11; automation/filtergrenze_reparieren.py: NICHT-Bedingungen anhängen, ERWARTET_SPANNE anpassen, "
                "NUR=elektronik-technik, erst Trockenlauf)")
    drift = {h: b for h, b in (stand.get("regel_drift") or {}).items() if b}
    if drift:
        return ("⚠️ FILTERGRENZE-REGEL: " + " · ".join(f"{h}: {'; '.join(b[:3])}" for h, b in sorted(drift.items())) + " — die Waisenfreiheit des Hub-Schnitts gilt nur bei unveränderter Spiegelung: "
                "klären, wer das Kind oder den Hub verändert hat; Hub-Regel notfalls mit automation/filtergrenze_reparieren.py (NUR=<handle>, SCHARF=1) auf den PLAN setzen")
    if alter > STAND_ALT_H:
        return f"ℹ️ FILTERGRENZE: letzte Messung vor {alter:.0f} h (Aufseher-Lauf täglich)"
    if any(n is None for n in (stand.get("waisen") or {}).values()):
        return "ℹ️ FILTERGRENZE: Erreichbarkeit nach dem Schnitt nicht prüfbar (Menü/Teilbaum unlesbar)"
    if any(b is None for b in (stand.get("regel_drift") or {}).values()):
        return "ℹ️ FILTERGRENZE: Regel/Spiegelung des Hubs nicht prüfbar (Hub, Kind oder Menü unlesbar)"
    nah = {h: n for h, n in (stand.get("werte") or {}).items() if n >= SCHWELLE.get(h, (WARN,))[0]}
    if nah:
        return "ℹ️ FILTERGRENZE: nahe der Grenze: " + " · ".join(f"{h} {n}" for h, n in sorted(nah.items()))
    return None


def zeile():
    try:
        return bewerte(json.load(open(STAND, encoding="utf-8")))
    except (OSError, ValueError):
        return bewerte(None)


def schreibe_stand(werte, waisen, pfad=None, jetzt=None, regel_drift=None):
    """Stand atomar schreiben (tmp + rename). Ohne Messwerte NICHT schreiben (ein leerer Lauf darf den letzten guten Stand nicht überdecken). → True, wenn geschrieben."""
    if not werte:
        return False
    pfad = pfad or STAND
    tmp = pfad + ".tmp"
    json.dump({"zeit": (jetzt or datetime.now(timezone.utc)).isoformat(timespec="seconds"), "werte": werte, "warn": WARN, "waisen": waisen, "regel_drift": regel_drift or {}}, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
    os.replace(tmp, pfad)
    return True


def spiegel_befunde(live_satz, plan_satz, kinder, baum, spiegel, gleich):
    """Rein: Befunde zur Spiegelung des UND-Umbaus (Liste von Texten, leer = in Ordnung) oder None (nicht prüfbar: Hub oder Menü-Teilbaum unlesbar).
    live_satz = ruleSet des Hubs live, plan_satz = Soll (filtergrenze_reparieren.PLAN), kinder = {Kind-Handle: ruleSet oder None (fehlt/keine Smart-Kollektion)},
    baum = Handles im Menü-Teilbaum des Hubs, spiegel = HUB_SPIEGEL {(Spalte, Beziehung, Wert) der NICHT-Bedingung: (Kind, (Spalte, Beziehung, Wert) der positiven Kind-Regel)}.
    Waisenfrei ist der Schnitt nur, solange (1) die Live-Regel dem PLAN entspricht und (2) jedes ausgeklammerte Produkt die positive Regel eines Kindes erfüllt, das im Menü steht."""
    if live_satz is None or not baum:
        return None
    b = []
    if not gleich(live_satz, plan_satz):
        b.append("Regel des Hubs weicht vom PLAN ab (live %s, %d Regeln)" % ("ODER" if live_satz.get("appliedDisjunctively") else "UND", len(live_satz.get("rules") or [])))
    for (c1, r1, k1), (kind, (c2, r2, k2)) in sorted(spiegel.items(), key=lambda x: (x[1][0], x[0])):
        satz = kinder.get(kind)
        if not satz or not satz.get("rules"):
            b.append(f"Kind {kind} fehlt oder ist keine Smart-Kollektion (spiegelt {c1} {r1} {k1})")
            continue
        if kind not in baum:
            b.append(f"Kind {kind} steht nicht mehr im Menü-Teilbaum des Hubs (spiegelt {c1} {r1} {k1})")
        if not (satz.get("appliedDisjunctively") or len(satz["rules"]) == 1):
            b.append(f"Kind {kind} ist eine UND-Regel mit mehreren Bedingungen (die Regel {c2} {k2} gälte nicht mehr einzeln)")
        elif not any(x["column"] == c2 and x["relation"] == r2 and x["condition"].lower() == k2.lower() for x in satz["rules"]):
            b.append(f"Kind {kind} trägt die Regel {c2} {r2} {k2} nicht mehr (Hub schliesst sie aus → Waisen)")
    return list(dict.fromkeys(b))


def hub_drift(gql, fr, handle, items):
    """Live: spiegel_befunde() für einen UND-Umbau im PLAN. Jeder Lesefehler → None (nicht prüfbar), nie «in Ordnung»."""
    def regeln(h):
        c = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){ruleSet{appliedDisjunctively rules{column relation condition}}}}', {"h": h})["collectionByIdentifier"]
        return (c or {}).get("ruleSet") if c else None
    try:
        kinder = {k: regeln(k) for k in sorted({k for k, _ in fr.HUB_SPIEGEL.values()})}
        return spiegel_befunde(regeln(handle), fr.und_satz(fr.PLAN[handle][1]), kinder, set(fr.teilbaum(items, handle)) if items else None, fr.HUB_SPIEGEL, fr.gleich)
    except Exception:
        return None


def main():
    werte = {}
    menue = [m for m in gql('{menus(first:30){nodes{handle items{url items{url items{url}}}}}}')["menus"]["nodes"]
             if m["handle"] == "main-menu"][0]["items"]
    hs = []
    def walk(it):
        for i in it:
            u = i.get("url") or ""
            if "/collections/" in u:
                hs.append(urllib.parse.unquote(u.split("/collections/")[1].split("?")[0]))
            walk(i.get("items") or [])
    walk(menue)
    befund = []
    for h in dict.fromkeys(hs):
        if h in BEWUSST:
            continue
        c = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id}}', {"h": h})["collectionByIdentifier"]
        if not c:
            continue
        n = gql('query($q:String!){productsCount(query:$q,limit:null){count}}',
                {"q": f"collection_id:{c['id'].split('/')[-1]} status:active"})["productsCount"]["count"]
        werte[h] = n
        if n >= SCHWELLE.get(h, (WARN,))[0]:   # Hub: ab 4'000 (ℹ️), alle anderen ab WARN
            befund.append(f"{h} {n}{' ⛔ ohne Filter' if n > 5000 else ''}")
    # 22.10.2026: Erreichbarkeit nach dem Schnitt (Prüfung): Waisen = aktive Produkte der geschnittenen Regel, die in keiner Kollektion des Teilbaums mehr stehen
    waisen = {}
    drift = {}
    try:
        import filtergrenze_reparieren as fr
        items = fr.menue_items(gql)
        for h in fr.PLAN:
            if h in fr.ERWARTET_SPANNE:   # UND-Umbau mit Spiegelung (Hub «Elektronik & Technik»)
                drift[h] = hub_drift(gql, fr, h, items)
        for h, (art, arg) in fr.PLAN.items():
            if art == "entfernen":
                if items and not fr.teilbaum(items, h):
                    # 01.12.2026: steht nicht (mehr) im Hauptmenü → es gibt keinen Teilbaum, in dem etwas verwaisen könnte. `schmuck-uhren` steht seit der Trennung
                    # in «Schmuck» und «Uhren» nicht mehr im Menü; vorher meldete die Ampel dafür dauerhaft «Erreichbarkeit nicht prüfbar» (None = unlesbar).
                    continue
                w = fr.verwaist(gql, h, arg, items)
                waisen[h] = None if w is None else w[0]
    except Exception as e:  # Messung darf die Wache nie umwerfen
        print(f"FILTERGRENZE: Waisenprüfung fehlgeschlagen ({type(e).__name__}: {e})")
        waisen = {h: None for h in waisen} or {}
    schreibe_stand(werte, waisen, regel_drift=drift)
    wais_txt = "".join(f" · WAISEN {h} {n}" for h, n in sorted(waisen.items()) if n)
    wais_txt += "".join(f" · REGEL-DRIFT {h} {len(b)}" if b else f" · REGEL-DRIFT {h} nicht prüfbar" for h, b in sorted(drift.items()) if b is None or b)
    print("FILTERGRENZE: " + ("ok (alle Menü-Kollektionen < %d aktiv)" % WARN if not befund else " · ".join(befund)) + wais_txt)


def selbsttest():
    import types
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    jetzt = datetime(2026, 10, 22, 18, 0, tzinfo=timezone.utc)
    frisch = "2026-10-22T10:00:00+00:00"

    def faelle(m):
        f = []
        if not (m.bewerte({"zeit": frisch, "werte": {"fur-ihn": 5323, "uhren": 2100}}, jetzt) or "").startswith("⚠️ FILTERGRENZE: fur-ihn 5323"):
            f.append("A Überschreitung muss ⚠️ melden")
        if m.bewerte({"zeit": frisch, "werte": {"a": 3000}}, jetzt) is not None:
            f.append("B alles unter der Warnschwelle muss schweigen")
        if not (m.bewerte({"zeit": frisch, "werte": {"a": 4900}}, jetzt) or "").startswith("ℹ️ FILTERGRENZE: nahe"):
            f.append("C nahe der Grenze muss ℹ️ melden")
        if not (m.bewerte({"zeit": "2026-10-20T10:00:00+00:00", "werte": {"a": 3000}}, jetzt) or "").startswith("ℹ️ FILTERGRENZE: letzte Messung"):
            f.append("D veraltete Messung muss gemeldet werden")
        if "unklar" not in (m.bewerte(None, jetzt) or ""):
            f.append("E ohne Stand muss «unklar» heissen")
        if m.bewerte({"zeit": frisch, "werte": {"a": 5000}}, jetzt) is not None and (m.bewerte({"zeit": frisch, "werte": {"a": 5000}}, jetzt) or "").startswith("⚠️"):
            f.append("F genau 5'000 ist noch erlaubt (Grenze: MEHR als 5'000)")
        w = m.bewerte({"zeit": frisch, "werte": {"a": 3000}, "waisen": {"schmuck-uhren": 221, "fur-ihn": 0}}, jetzt) or ""
        if not w.startswith("⚠️ FILTERGRENZE-WAISEN: schmuck-uhren 221") or "fur-ihn" in w:
            f.append(f"G Waisen müssen ⚠️ melden (nur Handles mit n > 0): {w[:80]}")
        if m.bewerte({"zeit": frisch, "werte": {"a": 3000}, "waisen": {"schmuck-uhren": 0, "fur-ihn": 0}}, jetzt) is not None:
            f.append("H 0 Waisen muss schweigen")
        if "nicht prüfbar" not in (m.bewerte({"zeit": frisch, "werte": {"a": 3000}, "waisen": {"fur-ihn": None}}, jetzt) or ""):
            f.append("I unmessbare Erreichbarkeit (None) darf nicht still als ok gelten")
        if not (m.bewerte({"zeit": frisch, "werte": {"a": 5400}, "waisen": {"fur-ihn": 9}}, jetzt) or "").startswith("⚠️ FILTERGRENZE: a 5400"):
            f.append("J Grenzüberschreitung geht den Waisen vor")
        # K Stand schreiben: Inhalt rücklesbar, bewertet gleich; ohne Werte kein Schreiben und kein Überdecken
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            pf = os.path.join(d, "stand.json")
            if not m.schreibe_stand({"a": 3000}, {"fur-ihn": 9}, pf, jetzt):
                f.append("K1 Stand mit Werten muss geschrieben werden")
            else:
                gelesen = json.load(open(pf, encoding="utf-8"))
                if gelesen.get("waisen") != {"fur-ihn": 9} or gelesen.get("werte") != {"a": 3000} or not (m.bewerte(gelesen, jetzt) or "").startswith("⚠️ FILTERGRENZE-WAISEN"):
                    f.append(f"K2 gelesener Stand falsch: {gelesen}")
            if m.schreibe_stand({}, {"fur-ihn": 9}, pf, jetzt) or json.load(open(pf, encoding="utf-8")).get("werte") != {"a": 3000}:
                f.append("K3 ohne Messwerte darf der letzte gute Stand nicht überschrieben werden")
            m.schreibe_stand({"a": 3000}, {}, pf, jetzt, regel_drift={"elektronik-technik": ["Kind x fehlt"]})
            if json.load(open(pf, encoding="utf-8")).get("regel_drift") != {"elektronik-technik": ["Kind x fehlt"]}:
                f.append("K4 regel_drift muss im Stand stehen")
        # ── 08.12.2026 Hub «Elektronik & Technik»: Schwellen, Regel-Drift, Spiegel-Prüfung ──
        hub = "elektronik-technik"
        if m.bewerte({"zeit": frisch, "werte": {hub: 3999}}, jetzt) is not None:
            f.append("L1 Hub 3'999 muss schweigen")
        for n in (4000, 4299):
            if not (m.bewerte({"zeit": frisch, "werte": {hub: n}}, jetzt) or "").startswith("ℹ️ FILTERGRENZE: nahe"):
                f.append(f"L2 Hub {n} muss ℹ️ melden (Reserve aufgebraucht)")
        w = m.bewerte({"zeit": frisch, "werte": {hub: 4300}}, jetzt) or ""
        if not w.startswith("⚠️ FILTERGRENZE: elektronik-technik 4300") or "Stufe 2" not in w:
            f.append(f"L3 Hub 4'300 muss ⚠️ melden und Stufe 2 nennen: {w[:90]}")
        if m.bewerte({"zeit": frisch, "werte": {"a": 4799}}, jetzt) is not None or not (m.bewerte({"zeit": frisch, "werte": {"a": 4800}}, jetzt) or "").startswith("ℹ️ FILTERGRENZE: nahe"):
            f.append("L4 andere Handles behalten die Schwelle 4'800 (4'799 schweigt, 4'800 ℹ️)")
        drift_hub = {"zeit": frisch, "werte": {hub: 3425}, "regel_drift": {hub: ["Kind smartwatches fehlt oder ist keine Smart-Kollektion (spiegelt TAG NOT_EQUALS sort-smartwatches)"]}}
        if not (m.bewerte(drift_hub, jetzt) or "").startswith("⚠️ FILTERGRENZE-REGEL: elektronik-technik"):
            f.append("M1 Regel-Drift muss ⚠️ FILTERGRENZE-REGEL melden")
        if m.bewerte({"zeit": frisch, "werte": {hub: 3425}, "regel_drift": {hub: []}}, jetzt) is not None:
            f.append("M2 leere Befundliste (alles gespiegelt) muss schweigen")
        w = m.bewerte({"zeit": frisch, "werte": {hub: 3425}, "regel_drift": {hub: None}}, jetzt) or ""
        if not w.startswith("ℹ️") or "nicht prüfbar" not in w:
            f.append(f"M3 nicht prüfbare Spiegelung (None) darf nicht still als ok gelten: {w[:70]}")
        if not (m.bewerte(dict(drift_hub, werte={"a": 5400}), jetzt) or "").startswith("⚠️ FILTERGRENZE: a 5400"):
            f.append("M4 Grenzüberschreitung geht dem Regel-Drift vor")
        if not (m.bewerte(dict(drift_hub, werte={hub: 4350}), jetzt) or "").startswith("⚠️ FILTERGRENZE: elektronik-technik 4350"):
            f.append("M5 Hub ≥ 4'300 geht dem Regel-Drift vor (die Reserve ist das Dringendere)")
        import filtergrenze_reparieren as fr
        plan = fr.und_satz(fr.PLAN[fr.HUB][1])

        def kinder_ok():
            out = {}
            for (c1, r1, k1), (kind, (c2, r2, k2)) in fr.HUB_SPIEGEL.items():
                out.setdefault(kind, {"appliedDisjunctively": True, "rules": []})["rules"].append({"column": c2, "relation": r2, "condition": k2})
            return out
        baum = {fr.HUB} | set(kinder_ok())

        def sb(live=plan, kinder=None, b=baum):
            return m.spiegel_befunde(live, plan, kinder_ok() if kinder is None else kinder, b, fr.HUB_SPIEGEL, fr.gleich)
        if sb() != []:
            f.append(f"N1 vollständige Spiegelung muss ohne Befund sein: {sb()}")
        k = kinder_ok()
        k["smartwatches"] = None
        if not any("smartwatches fehlt" in x for x in (sb(kinder=k) or [])):
            f.append("N2 Kind weg / keine Smart-Kollektion muss gemeldet werden")
        k = kinder_ok()
        k["smartwatches"]["rules"] = [{"column": "TAG", "relation": "EQUALS", "condition": "anderes"}]
        if not any("trägt die Regel" in x for x in (sb(kinder=k) or [])):
            f.append("N3 Kind ohne die positive Regel muss gemeldet werden")
        k = kinder_ok()
        k["smartwatches-wearables"]["appliedDisjunctively"] = False
        if not any("UND-Regel" in x for x in (sb(kinder=k) or [])):
            f.append("N4 Kind mit UND-Regel aus mehreren Bedingungen muss gemeldet werden")
        if not any("Menü-Teilbaum" in x for x in (sb(b=baum - {"smarte-brillen-ki"}) or [])):
            f.append("N5 Kind ausserhalb des Menü-Teilbaums muss gemeldet werden")
        live = {"appliedDisjunctively": True, "rules": plan["rules"]}
        if not any("weicht vom PLAN ab" in x for x in (sb(live=live) or [])):
            f.append("N6 Live-Regel ≠ PLAN muss gemeldet werden")
        if sb(live=None) is not None or sb(b=set()) is not None:
            f.append("N7 Hub oder Menü unlesbar → None (nicht prüfbar), nie «in Ordnung»")
        return f
    fehler = faelle(sys.modules[__name__])
    mut = [("Leerer Lauf überschreibt", "    if not werte:\n        return False\n", "    pass\n"),
           ("Waisen nicht im Stand", '"warn": WARN, "waisen": waisen, ', '"warn": WARN, '),
           ("Grenze zu tief", "if n > 5000}", "if n > 4000}"), ("Veraltung ignoriert", "if alter > STAND_ALT_H:", "if False:"),
           ("Unklar wird still", 'return "FILTERGRENZE: unklar (keine Messung in dropship/_filtergrenze_stand.json)"', "return None"),
           ("Waisen werden ignoriert", "    if waisen:\n        return", "    if False:\n        return"),
           ("None zählt als ok", "if any(n is None for n in", "if False and any(n is None for n in"),
           ("Waisen mit 0 zählen", "if n is not None and n > 0}", "if n is not None and n >= 0}"),
           # 08.12.2026 Hub
           ("Hub-Warnschwelle ignoriert", "if h in SCHWELLE and n >= SCHWELLE[h][1]}", "if h in SCHWELLE and n >= 99999}"),
           ("Hub-Infoschwelle ignoriert", "if n >= SCHWELLE.get(h, (WARN,))[0]}", "if n >= WARN}"),
           ("Regel-Drift wird ignoriert", '    drift = {h: b for h, b in (stand.get("regel_drift") or {}).items() if b}\n    if drift:', '    drift = {h: b for h, b in (stand.get("regel_drift") or {}).items() if b}\n    if False:'),
           ("Spiegelung nicht prüfbar wird still", 'if any(b is None for b in (stand.get("regel_drift") or {}).values()):', 'if False and any(b is None for b in (stand.get("regel_drift") or {}).values()):'),
           ("regel_drift nicht im Stand", '"waisen": waisen, "regel_drift": regel_drift or {}}', '"waisen": waisen}'),
           ("Kind-Schwund unbemerkt", '            b.append(f"Kind {kind} fehlt oder ist keine Smart-Kollektion (spiegelt {c1} {r1} {k1})")\n            continue', '            continue'),
           ("Menü-Teilbaum ignoriert", '        if kind not in baum:', '        if False:'),
           ("UND-Kind unbemerkt", '        if not (satz.get("appliedDisjunctively") or len(satz["rules"]) == 1):', '        if False:'),
           ("Live-Regel nicht verglichen", '    if not gleich(live_satz, plan_satz):', '    if False:'),
           ("Nicht prüfbar = in Ordnung", '    if live_satz is None or not baum:\n        return None', '    if live_satz is None or not baum:\n        return []')]
    erkannt = 0
    for name, alt, neu in mut:
        if quelle.count(alt) < 1:
            fehler.append(f"Mutant «{name}»: Stelle fehlt")
            continue
        m = types.ModuleType("mutant")
        m.__file__ = os.path.abspath(__file__)
        exec(compile(quelle.replace(alt, neu, 1), "mutant", "exec"), m.__dict__)
        try:
            ok = bool(faelle(m))
        except Exception:   # ein Mutant, der die Prüfung zum Absturz bringt, ist ebenfalls aufgefallen
            ok = True
        if ok:
            erkannt += 1
        else:
            fehler.append(f"Mutant «{name}» NICHT erkannt")
    if fehler:
        print("SELBSTTEST FEHLGESCHLAGEN:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK: 14 Fallgruppen, {erkannt}/{len(mut)} Mutanten erkannt")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zeile" in sys.argv:
        print(zeile() or "")
        sys.exit(0)
    main()
