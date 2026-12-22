#!/usr/bin/env python3
"""overlay_stau_wache.py — liegt «Promotional overlay on image» unbearbeitet herum? (21.12.2026, Ampel «OVERLAY-STAU»)

ANLASS (gemessen 21.12.): grösste Free-Listings-Blocker-Klasse (17 von 36). google_bild_tausch.py legte 8 Produkte seit
10.–21.12. nur als «variantenbild»/«behalten» ab (Übergabe an google_variantenbild_overlay.py), aber niemand nahm sie auf:
Gemini/Zweitprüfer urteilen dort nicht mehr, die Sichtung (google_overlay_sichtung.py) läuft nur, wenn eine Sitzung sie
startet. Ein Übergabe-Vermerk ohne Abnehmer ist ein stiller Stau.

NACHTRAG 21.12.2026 abends — MERCHANT ALS EINGANG: product.feedback (dropship/_google_feedback_stand.json) kannte 17 Overlay-
Produkte, Merchant sperrte zur selben Zeit 52 lebende Angebote an 38 Produkten (Feed de 20, fr 21, it 35 Produkte; 16 nur im
it-Feed), gemeinsam waren 8 — 30 Produkte standen in keiner Liste, und die Wache meldete «0 liegen». Seither zählt auch
dropship/_merchant_sperren_stand.json als «gemeldet»: je Angebot (pid, vid) mit Gratis-Sperre image_unwanted_overlays, die
Feed-Sprachen aus codes_je_sprache (ältere Stände: codes + sprachen). Nur LEBENDE Angebote zählen (Variante existiert, Produkt
ACTIVE, im Google-Kanal); der Abgleich nutzt merchant_sperren_klassen.produkte_laden + art (Admin-API, nur lesen, Zeitbudget
LADE_S; dazu die Handles in einer zweiten kleinen Abfrage). Was nicht lebt, läuft bei Google aus und ist keine Arbeit am Shop.

REGEL: Jeder gemeldete Fall ist genau eines von
  gelöst      — feedback (je Produkt): Zeile zuschneiden/tauschen in dropship/_google_variantenbild_overlay.tsv ODER Tausch-Art
                (tausch*, nachgesetzt, bereinigt) als LETZTE Zeile in dropship/_google_bild_tausch.tsv;
                Merchant (je Variante): Zeile zuschneiden/tauschen mit dieser Variante in Spalte «varianten» (eine spätere
                «zurueck»-Zeile hebt sie auf), Eintrag (pid, vid) in dropship/_merchant_overlay_geloest.json, oder die
                Tausch-Art als letzte Bildtausch-Zeile (Hauptbild, gilt für alle Varianten des Produkts);
                «wartet» = Google hat noch nicht neu gelesen;
  offen mit Grund — Zeile in dropship/_overlay_offen_grund.tsv (Sitzung hat entschieden, nicht zu reparieren). Optionale
                4. Spalte = Varianten-IDs mit Komma: dann gilt der Grund nur für diese Varianten (leer = ganzes Produkt);
  liegt       — sonst. Alter = Tage seit der jüngsten Bildtausch-Zeile (oder 0 für product.feedback ohne Zeile). Ein Merchant-
                Angebot ohne jede Spur hat KEIN Datum (Merchant liefert keinen Erstmeldetag; niemand nimmt Merchant-Fälle
                automatisch ab) und zählt als «ohne Datum» → ⚠️ sofort.
Ein Produkt trägt den schlechtesten Zustand seiner Fälle (liegt > wartet-lange > offen-grund > gelöst); die Zeile zählt Produkte.
⚠️ wenn ein Fall länger als STAU_TAGE (2) oder ohne Datum liegt → Sitzung: `python3 automation/google_overlay_sichtung.py boegen
<handle …>` und den Ablauf im Kopf jenes Skripts (Liste der Handles: --liste). ⚠️ auch, wenn ein gelöster Fall nach WARTE_TAGE (6)
noch gemeldet wird (dann neu sichten).

Liest lokale Dateien und (nur für Merchant) die Admin-API; schreibt nichts.
  python3 automation/overlay_stau_wache.py                Ampelzeile (+ Liste je Produkt/Variante mit --liste)
  python3 automation/overlay_stau_wache.py --ohne-shop    ohne Admin-API (Merchant-Teil dann «unklar»)
  python3 automation/overlay_stau_wache.py --selbsttest   Kanarien inkl. Gegenprobe auf einer Kopie an anderem Pfad (kein Netz)
"""
import datetime as dt, json, os, shutil, signal, sys, tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
KLASSE = "Promotional overlay on image"
CODE = "image_unwanted_overlays"
FREE = "FREE_LISTINGS"
STAU_TAGE, WARTE_TAGE = 2, 6
MERCHANT_ALT_TAGE = 4          # wie merchant_sperren_klassen.MAX_TAGE: älter = Zahlen nur Erinnerung
LADE_S = 35                    # Zeitbudget Admin-API (fixer_keepalive ruft mit timeout 60)
TAUSCH_ARTEN = ("tausch", "tausch-g", "tausch-q", "tausch-u", "tausch-m", "nachgesetzt", "bereinigt")
RANG = {"liegt": 3, "wartet-lange": 2, "offen-grund": 1, "gelöst": 0}


def _tsv(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return [l.rstrip("\n").split("\t") for l in f if l.strip() and not l.startswith("#")]
    except OSError:
        return []


def _tag(s):
    try:
        return dt.date.fromisoformat(s[:10])
    except (ValueError, TypeError):
        return None


def merchant_lesen(basis):
    """→ (stand, [{pid, vid, sprachen, titel}]) — nur Angebote mit Gratis-Sperre CODE; (None, []) ohne Datei."""
    try:
        s = json.load(open(os.path.join(basis, "dropship", "_merchant_sperren_stand.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None, []
    out = []
    for a in s.get("angebote") or []:
        je = a.get("codes_je_sprache")
        if je:
            spr = sorted(l for l, c in je.items() if FREE in ((c or {}).get(CODE) or []))
        else:
            spr = sorted(a.get("sprachen") or ["?"]) if FREE in (((a.get("codes") or {}).get(CODE)) or []) else []
        if spr and a.get("pid") and a.get("vid"):
            out.append({"pid": str(a["pid"]), "vid": str(a["vid"]), "sprachen": spr, "titel": a.get("titel", "")})
    return s.get("stand"), out


class _Zeit(Exception):
    pass


def produkte_laden(pids):
    """Admin-API (nur lesen): merchant_sperren_klassen.produkte_laden (status, onG, vids) + Handles. Zeitbudget LADE_S."""
    import merchant_sperren_klassen as msk
    from kaufwille_zeile import gql

    def wecker(*_):
        raise _Zeit(f"Admin-API > {LADE_S} s")
    alt = signal.signal(signal.SIGALRM, wecker)
    signal.alarm(LADE_S)
    try:
        out = msk.produkte_laden(pids)
        ids = sorted(out)
        for i in range(0, len(ids), 50):
            r = gql("query($ids:[ID!]!){nodes(ids:$ids){... on Product{id handle}}}",
                    {"ids": [f"gid://shopify/Product/{p}" for p in ids[i:i + 50]]})
            for n in r["nodes"]:
                if n and n["id"].split("/")[-1] in out:
                    out[n["id"].split("/")[-1]]["handle"] = n["handle"]
        return out
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, alt)


def _art(angebot, produkt):
    try:
        import merchant_sperren_klassen as msk
        return msk.art(angebot, produkt)
    except ImportError:          # nur, wenn das Modul fehlt — gleiche Regel
        if not produkt or str(angebot["vid"]) not in produkt["vids"]:
            return "tot"
        return "draft" if produkt["status"] != "ACTIVE" else ("lebend" if produkt.get("onG") else "ohneG")


def _ledger(basis):
    """→ (vgo_handle {h: datum}, vgo_var {(pid, vid): datum}, bildtausch {h: (art, datum)}, grund {h: [(vids|None, text)]},
    geloest {(pid, vid): datum})."""
    je_bild, vgo, vgo_var = {}, {}, {}
    for z in _tsv(os.path.join(basis, "dropship", "_google_variantenbild_overlay.tsv")):
        if len(z) < 4 or not _tag(z[0]):
            continue
        d = _tag(z[0])
        k_bild = (z[1], z[4] if len(z) > 4 else "")          # je ALTEM Medium: eine «zurueck»-Zeile hebt nur diese Änderung auf
        if z[3] in ("zuschneiden", "tauschen"):
            je_bild[k_bild] = max(je_bild.get(k_bild, d), d)
        elif z[3] == "zurueck":
            je_bild.pop(k_bild, None)
        if len(z) > 6 and z[3] in ("zuschneiden", "tauschen", "zurueck"):
            for v in z[6].split(","):
                if v.strip():
                    if z[3] == "zurueck":
                        vgo_var.pop((z[2], v.strip()), None)
                    else:
                        vgo_var[(z[2], v.strip())] = max(vgo_var.get((z[2], v.strip()), d), d)
    for (h, _), d in je_bild.items():
        vgo[h] = max(vgo.get(h, d), d)
    bt = {}
    for z in _tsv(os.path.join(basis, "dropship", "_google_bild_tausch.tsv")):
        if len(z) > 2 and _tag(z[1]):
            bt[z[0]] = (z[2], _tag(z[1]))
    grund = {}
    for z in _tsv(os.path.join(basis, "dropship", "_overlay_offen_grund.tsv")):
        vids = frozenset(v.strip() for v in z[3].split(",") if v.strip()) if len(z) > 3 and z[3].strip() else None
        grund.setdefault(z[0], []).append((vids, z[2] if len(z) > 2 else ""))
    gel = {}
    try:
        for e in json.load(open(os.path.join(basis, "dropship", "_merchant_overlay_geloest.json"), encoding="utf-8")).get("eintraege", []):
            if e.get("pid") and e.get("vid") and CODE in (e.get("codes") or [CODE]) and _tag(e.get("datum", "")):
                k = (str(e["pid"]), str(e["vid"]))
                gel[k] = max(gel.get(k, _tag(e["datum"])), _tag(e["datum"]))
    except (OSError, ValueError, AttributeError):
        pass
    return vgo, vgo_var, bt, grund, gel


def bewerten(basis, heute=None, produkte=None):
    """produkte: None = Admin-API laden · dict {pid: {status, onG, vids:set, handle}} (Selbsttest) · False = ohne Shop.
    → (aus, meta). aus: handle → (zustand, alter|None, quelle, herkunft, angebote); zustand ∈ gelöst | wartet-lange |
    offen-grund | liegt; herkunft ∈ feedback | merchant | beide; angebote = ((vid, sprachen, zustand), …) der Merchant-Fälle."""
    try:
        stand = json.load(open(os.path.join(basis, "dropship", "_google_feedback_stand.json"), encoding="utf-8"))
    except (OSError, ValueError):
        stand = {}
    fb = list(dict.fromkeys((stand.get("handles") or {}).get(KLASSE) or []))
    m_stand, m_alle = merchant_lesen(basis)
    tage = [t for t in (_tag(stand.get("stand")), _tag(m_stand)) if t]
    heute = heute or (max(tage) if tage else dt.date.today())
    vgo, vgo_var, bt, grund, gel = _ledger(basis)
    meta = {"feedback": len(fb), "merchant": "kein Stand" if m_stand is None else "", "m_stand": m_stand,
            "m_alter": (heute - _tag(m_stand)).days if _tag(m_stand) else None, "m_produkte": 0, "m_angebote": 0,
            "sprachen": {}, "beide": 0}

    def bt_geloest(h):
        art, d = bt.get(h, ("", None))
        return d if art in TAUSCH_ARTEN else None

    faelle = {}          # handle → [(zustand, alter, quelle)]
    for h in fb:
        geloest = vgo.get(h)
        d_bt = bt_geloest(h)
        if d_bt:
            geloest = max(geloest, d_bt) if geloest else d_bt
        if geloest:
            alter = (heute - geloest).days
            faelle.setdefault(h, []).append(("wartet-lange" if alter > WARTE_TAGE else "gelöst", alter, "Ledger"))
        elif h in grund:
            faelle.setdefault(h, []).append(("offen-grund", 0, grund[h][0][1]))
        else:
            art, d = bt.get(h, ("", None))
            faelle.setdefault(h, []).append(("liegt", (heute - d).days if d else 0, art or "kein Ledger"))
    angebote = {}
    if m_alle and produkte is not False:
        if produkte is None:
            try:
                produkte = produkte_laden({a["pid"] for a in m_alle})
            except Exception as e:      # Netz, Token, Drossel, Zeitbudget: Zeile bleibt, Merchant-Teil «unklar»
                meta["merchant"] = f"unklar ({type(e).__name__}: {str(e)[:50]})"
                produkte = False
    elif m_alle:
        meta["merchant"] = "unklar (ohne Shop)"
    if m_alle and produkte is not False:
        for a in m_alle:
            p = produkte.get(a["pid"])
            if _art(a, p) != "lebend":
                continue
            h = p.get("handle") or f"pid:{a['pid']}"
            meta["m_angebote"] += 1
            for s in a["sprachen"]:
                meta["sprachen"].setdefault(s, set()).add(a["pid"])
            k = (a["pid"], a["vid"])
            geloest = [d for d in (vgo_var.get(k), gel.get(k), bt_geloest(h)) if d]
            g = [t for vids, t in grund.get(h, []) if vids is None or a["vid"] in vids]
            if geloest:
                alter = (heute - max(geloest)).days
                z = ("wartet-lange" if alter > WARTE_TAGE else "gelöst", alter, "Ledger")
            elif g:
                z = ("offen-grund", 0, g[0])
            else:
                art, d = bt.get(h, ("", None))
                z = ("liegt", (heute - d).days if d else None, art or "Merchant, keine Spur")
            faelle.setdefault(h, []).append(z)
            angebote.setdefault(h, []).append((a["vid"], ",".join(a["sprachen"]), z[0]))
        meta["m_produkte"] = len(angebote)
        meta["beide"] = len(set(angebote) & set(fb))
        meta["sprachen"] = {s: len(v) for s, v in sorted(meta["sprachen"].items())}
    aus = {}
    for h, zs in faelle.items():
        schlecht = max(RANG[z[0]] for z in zs)
        auswahl = [z for z in zs if RANG[z[0]] == schlecht]
        if auswahl[0][0] == "liegt":
            bekannt = [z[1] for z in auswahl if z[1] is not None]
            # ein Merchant-Angebot ohne Datum macht das Produkt «ohne Datum», es sei denn, ein bekannter Fall ist schon zu alt
            alter = max(bekannt) if bekannt and (max(bekannt) > STAU_TAGE or len(bekannt) == len(auswahl)) else None
        else:
            alter = max(z[1] for z in auswahl)
        herkunft = "beide" if h in fb and h in angebote else ("feedback" if h in fb else "merchant")
        aus[h] = (auswahl[0][0], alter, auswahl[0][2], herkunft, tuple(angebote.get(h, ())))
    return aus, meta


def zeile(aus, meta):
    n = len(aus)
    z = lambda k: [h for h, v in aus.items() if v[0] == k]
    liegt = z("liegt")
    alt = [h for h in liegt if aus[h][1] is not None and aus[h][1] > STAU_TAGE]
    ohne = [h for h in liegt if aus[h][1] is None]
    lange = z("wartet-lange")
    warn = "⚠️ " if alt or ohne or lange else ""
    s = (f"{warn}OVERLAY-STAU: {n} gemeldet · {len(z('gelöst')) + len(lange)} gelöst ({len(lange)} > {WARTE_TAGE} T noch gemeldet) · "
         f"{len(z('offen-grund'))} offen mit Grund · {len(liegt)} liegen ({len(alt)} > {STAU_TAGE} T, {len(ohne)} ohne Datum)")
    if meta["merchant"]:
        quelle = f"Merchant {meta['merchant']}"
    else:
        spr = ", ".join(f"{k} {v}" for k, v in meta["sprachen"].items())
        quelle = (f"Merchant {meta['m_produkte']} P./{meta['m_angebote']} lebende Angebote ({spr or '–'})"
                  + (f", Stand {meta['m_alter']} T alt" if (meta["m_alter"] or 0) > MERCHANT_ALT_TAGE else ""))
    s += f" · Quellen: feedback {meta['feedback']}, {quelle}, beide {meta['beide']}"
    if alt or ohne or lange:
        s += " → google_overlay_sichtung.py boegen (Handles: --liste)"
    return s


def selbsttest():
    f = n = 0

    def soll(x, y, t):
        nonlocal f, n
        n += 1
        if x != y:
            f += 1
            print(f"FALSCH {t}: {x!r} ≠ {y!r}")

    tmp = tempfile.mkdtemp(prefix="overlay_stau_")
    try:
        os.makedirs(os.path.join(tmp, "dropship"))
        w = lambda name, txt: open(os.path.join(tmp, "dropship", name), "w", encoding="utf-8").write(txt)
        w("_google_feedback_stand.json", json.dumps({"stand": "2026-12-21T07:29Z", "handles": {KLASSE: ["a", "b", "c", "d", "e", "f"]}}))
        w("_google_variantenbild_overlay.tsv", "2026-12-20\ta\t1\tzuschneiden\tx\ty\tv\tm\tn\n2026-12-01\te\t1\tzuschneiden\tx\ty\tv\tm\tn\n"
                                               "2026-12-20\tf\t1\tbegonnen-zuschneiden\tx\ty\tv\tm\tn\n")
        w("_google_bild_tausch.tsv", "b\t2026-12-10\tvariantenbild\tx\t\tg\nc\t2026-12-20\ttausch-m\tx\ty\tg\nd\t2026-12-10\tvariantenbild\tx\t\tg\n"
                                     "f\t2026-12-20\tbehalten\tx\t\tg\n")
        w("_overlay_offen_grund.tsv", "# kopf\nd\t2026-12-17\tFehlurteil\n")
        a, ma = bewerten(tmp, produkte=False)
        soll(a["a"][0], "gelöst", "Zuschnitt-Zeile = gelöst")
        soll(a["b"][:2], ("liegt", 11), "nur «variantenbild» = liegt, Alter 11")
        soll(a["c"][0], "gelöst", "tausch-m als letzte Bildtausch-Zeile = gelöst")
        soll(a["d"][0], "offen-grund", "Grund-Tabelle = offen mit Grund")
        soll(a["e"][0], "wartet-lange", "Lösung 20 T alt und noch gemeldet")
        soll(a["f"][0], "liegt", "begonnen-zuschneiden zählt NICHT als gelöst")
        soll(zeile(a, ma).startswith("⚠️ OVERLAY-STAU: 6 gemeldet"), True, "Ampel warnt")
        soll(ma["merchant"], "kein Stand", "ohne Merchant-Datei: «kein Stand», feedback läuft weiter")
        # Gegenprobe: dieselbe Kopie, Stau behoben → keine Warnung
        w("_google_variantenbild_overlay.tsv", "2026-12-20\ta\t1\tzuschneiden\tx\ty\tv\tm\tn\n2026-12-20\tb\t1\tzuschneiden\tx\ty\tv\tm\tn\n"
                                               "2026-12-20\te\t1\ttauschen\tx\ty\tv\tm\tn\n2026-12-20\tf\t1\tzuschneiden\tx\ty\tv\tm\tn\n")
        b, mb = bewerten(tmp, produkte=False)
        soll([v[0] for v in b.values()].count("liegt"), 0, "Gegenprobe: nach Bearbeitung liegt nichts")
        soll(zeile(b, mb).startswith("OVERLAY-STAU"), True, "Gegenprobe: keine Warnung")
        # nur EIN Fall liegt > 2 T (nichts wartet lange) → die Ampel warnt allein deswegen
        w("_google_variantenbild_overlay.tsv", "2026-12-20\ta\t1\tzuschneiden\tx\ty\tv\tm\tn\n"
                                               "2026-12-20\te\t1\ttauschen\tx\ty\tv\tm\tn\n2026-12-20\tf\t1\tzuschneiden\tx\ty\tv\tm\tn\n")
        b1, mb1 = bewerten(tmp, produkte=False)
        soll((zeile(b1, mb1).startswith("⚠️ "), "(1 > 2 T, 0 ohne Datum)" in zeile(b1, mb1)), (True, True),
             "nur «liegt 11 T» → Warnung")
        w("_google_variantenbild_overlay.tsv", "2026-12-20\ta\t1\tzuschneiden\tx\ty\tv\tm\tn\n2026-12-20\tb\t1\tzuschneiden\tx\ty\tv\tm\tn\n"
                                               "2026-12-20\te\t1\ttauschen\tx\ty\tv\tm\tn\n2026-12-20\tf\t1\tzuschneiden\tx\ty\tv\tm\tn\n")

        # ── Merchant als Eingang (21.12. abends) ──
        # Produkte: P10 «b» (auch feedback), P20 «m» nur Merchant, P30 «it» nur im it-Feed, P40 Draft, P50 ohne Kanal,
        # P60 «g» gelöst per Gelöst-Liste, P70 «v» Grund nur für Variante 71, P80 «z» Zuschnitt + späteres «zurueck»
        J = lambda *spr: {s: {CODE: ["DISPLAY_ADS", FREE, "SHOPPING_ADS"]} for s in spr}
        A = lambda pid, vid, je: {"pid": pid, "vid": vid, "titel": "t", "sprachen": sorted(je), "codes": {CODE: [FREE]}, "codes_je_sprache": je}
        w("_merchant_sperren_stand.json", json.dumps({"stand": "2026-12-21T18:02Z", "angebote": [
            A("10", "11", J("de", "fr", "it")),                     # beide: feedback «b» + Merchant
            A("20", "21", J("de")), A("20", "22", J("de", "fr")),   # nur Merchant, keine Spur
            A("30", "31", J("it")),                                 # nur it-Feed
            A("40", "41", J("de")), A("50", "51", J("de")),          # Draft / ohne Google-Kanal → zählt nicht
            A("10", "19", J("de")),                                 # Variante gibt es nicht mehr → tot
            A("60", "61", J("fr")),
            A("70", "71", J("it")), A("70", "72", J("it")),
            A("80", "81", J("de")),
            {"pid": "90", "vid": "91", "titel": "alt", "sprachen": ["de"], "codes": {CODE: ["DISPLAY_ADS", FREE]}},  # Stand ohne je_sprache
            {"pid": "95", "vid": "96", "titel": "nur Ads", "sprachen": ["de"], "codes": {CODE: ["SHOPPING_ADS"]},
             "codes_je_sprache": {"de": {CODE: ["SHOPPING_ADS"]}}},                                                 # keine Gratis-Sperre
        ]}))
        P = lambda h, vids, status="ACTIVE", onG=True: {"status": status, "onG": onG, "vids": set(vids), "handle": h}
        prod = {"10": P("b", {"11"}), "20": P("m", {"21", "22"}), "30": P("it", {"31"}), "40": P("dr", {"41"}, "DRAFT"),
                "50": P("og", {"51"}, onG=False), "60": P("g", {"61"}), "70": P("v", {"71", "72"}), "80": P("z", {"81"}),
                "90": P("alt", {"91"}), "95": P("ads", {"96"})}
        w("_merchant_overlay_geloest.json", json.dumps({"eintraege": [{"pid": "60", "vid": "61", "datum": "2026-12-20",
                                                                       "codes": [CODE]}]}))
        w("_overlay_offen_grund.tsv", "# kopf\nd\t2026-12-17\tFehlurteil\nv\t2026-12-21\tnur Variante 71\t71\n")
        w("_google_variantenbild_overlay.tsv", "2026-12-20\ta\t1\tzuschneiden\tx\ty\tv\tm\tn\n2026-12-20\tb\t1\tzuschneiden\tx\ty\tv\tm\tn\n"
                                               "2026-12-20\te\t1\ttauschen\tx\ty\tv\tm\tn\n2026-12-20\tf\t1\tzuschneiden\tx\ty\tv\tm\tn\n"
                                               "2026-12-19\tz\t80\tzuschneiden\tx\ty\t81\tm\tn\n2026-12-20\tz\t80\tzurueck\tx\ty\t81\tm\tn\n")
        c, mc = bewerten(tmp, produkte=prod)
        soll((c["m"][0], c["m"][1], c["m"][3]), ("liegt", None, "merchant"), "Fall nur in Merchant: liegt, ohne Datum")
        soll(c["b"][3], "beide", "Fall in beiden Quellen: Herkunft «beide»")
        soll(c["b"][0], "liegt", "Fall in beiden: feedback gelöst, Merchant-Variante 11 ohne Spur → liegt")
        soll(c["a"][3], "feedback", "Fall nur in product.feedback bleibt gezählt")
        soll((c["it"][0], c["it"][4]), ("liegt", (("31", "it", "liegt"),)), "Fall nur im it-Feed: Sprache it")
        soll([h for h in ("dr", "og") if h in c], [], "Draft / ohne Google-Kanal zählen nicht")
        soll(mc["m_angebote"], 9, "lebende Angebote (tot, Draft, ohne Kanal, nur Ads nicht)")
        soll(c["g"][0], "gelöst", "Gelöst-Liste (pid, vid) = gelöst")
        soll((c["v"][0], dict((x[0], x[2]) for x in c["v"][4])), ("liegt", {"71": "offen-grund", "72": "liegt"}),
             "Grund mit Varianten-Spalte gilt nur für diese Variante")
        soll(c["z"][0], "liegt", "spätere «zurueck»-Zeile hebt den Zuschnitt auf")
        soll(c["alt"][4], (("91", "de", "liegt"),), "älterer Stand ohne codes_je_sprache: Sprachen aus «sprachen»")
        soll("ads" in c, False, "nur Shopping-Ads-Sperre ist kein Gratis-Fall")
        soll(mc["sprachen"], {"de": 4, "fr": 3, "it": 3}, "Feed-Sprachen je Produkt (P10, P20, P80, P90 de)")
        soll((mc["m_produkte"], mc["beide"]), (7, 1), "Merchant-Produkte (lebend) und Schnittmenge")
        zc = zeile(c, mc)
        soll((zc.startswith("⚠️ OVERLAY-STAU"), "ohne Datum" in zc, "beide 1" in zc), (True, True, True), "Ampel warnt bei Merchant ohne Spur")
        soll(zc.count("\n"), 0, "Ampel bleibt EINE Zeile")
        # Gegenprobe Merchant: alles bearbeitet → keine Warnung, nichts liegt
        w("_merchant_overlay_geloest.json", json.dumps({"eintraege": [{"pid": p, "vid": v, "datum": "2026-12-21", "codes": [CODE]}
                                                                      for p, v in (("60", "61"), ("10", "11"), ("20", "21"), ("30", "31"),
                                                                                   ("70", "72"), ("80", "81"), ("90", "91"))]}))
        w("_overlay_offen_grund.tsv", "# kopf\nd\t2026-12-17\tFehlurteil\nv\t2026-12-21\tnur Variante 71\t71\nm\t2026-12-21\tCollage\t22\n")
        d2, md = bewerten(tmp, produkte=prod)
        soll([v[0] for v in d2.values()].count("liegt"), 0, "Gegenprobe Merchant: nach Bearbeitung liegt nichts")
        soll(zeile(d2, md).startswith("OVERLAY-STAU"), True, "Gegenprobe Merchant: keine Warnung")
        # nur EIN Merchant-Angebot ohne Spur (Grund für 22 weg) → die Ampel warnt allein wegen «ohne Datum»
        w("_overlay_offen_grund.tsv", "# kopf\nd\t2026-12-17\tFehlurteil\nv\t2026-12-21\tnur Variante 71\t71\n")
        d3, md3 = bewerten(tmp, produkte=prod)
        soll((zeile(d3, md3).startswith("⚠️ "), "(0 > 2 T, 1 ohne Datum)" in zeile(d3, md3), d3["m"][4]),
             (True, True, (("21", "de", "gelöst"), ("22", "de,fr", "liegt"))), "nur «Merchant ohne Spur» → Warnung")
        w("_overlay_offen_grund.tsv", "# kopf\nd\t2026-12-17\tFehlurteil\nv\t2026-12-21\tnur Variante 71\t71\nm\t2026-12-21\tCollage\t22\n")
        # Merchant ohne Shop-Abgleich: Zeile bleibt, sagt «unklar», behauptet nicht «0 liegen» ohne Zusatz
        e2, me = bewerten(tmp, produkte=False)
        soll("Merchant unklar" in zeile(e2, me), True, "ohne Shop: Merchant-Teil «unklar»")
        # ── Mutationslücken (21.12. nachts) ──
        w("_merchant_overlay_geloest.json", json.dumps({"eintraege": []}))
        w("_overlay_offen_grund.tsv", "# kopf\n")
        w("_google_variantenbild_overlay.tsv", "")
        w("_google_bild_tausch.tsv", "")
        w("_google_feedback_stand.json", json.dumps({"stand": "2026-12-21T07:29Z", "handles": {KLASSE: []}}))
        w("_merchant_sperren_stand.json", json.dumps({"stand": "2026-12-21T18:02Z", "angebote": [
            A("20", "21", J("de")), A("20", "22", J("de"))]}))
        nur = {"20": P("m", {"21", "22"})}
        V = lambda d, art, var: f"{d}\tm\t20\t{art}\talt1\tneu1\t{var}\tmeth\tn\n"
        lage = lambda: dict((x[0], x[2]) for x in bewerten(tmp, produkte=nur)[0]["m"][4])
        soll(lage(), {"21": "liegt", "22": "liegt"}, "Ausgangslage ohne Ledger")
        w("_google_variantenbild_overlay.tsv", V("2026-12-20", "zuschneiden", "21"))
        soll(lage(), {"21": "gelöst", "22": "liegt"}, "Varianten-Zeile im Ledger zählt als gelöst, nur für ihre Variante")
        w("_google_variantenbild_overlay.tsv", V("2026-12-20", "tauschen", "21,22"))
        soll(lage(), {"21": "gelöst", "22": "gelöst"}, "Tausch-Zeile mit zwei Varianten löst beide")
        w("_google_variantenbild_overlay.tsv", V("2026-12-20", "begonnen-zuschneiden", "21"))
        soll(lage(), {"21": "liegt", "22": "liegt"}, "begonnen-Zeile löst keine Variante")
        w("_google_variantenbild_overlay.tsv", V("2026-12-10", "zuschneiden", "21,22"))
        al = bewerten(tmp, produkte=nur)[0]
        soll((al["m"][0], al["m"][1]), ("wartet-lange", 11), "Merchant: Lösung 11 T alt und noch gesperrt = wartet-lange")
        soll(zeile(*bewerten(tmp, produkte=nur)).startswith("⚠️ "), True, "Merchant: wartet-lange warnt")
        w("_google_variantenbild_overlay.tsv", V("2026-12-15", "zuschneiden", "21,22"))
        soll(bewerten(tmp, produkte=nur)[0]["m"][:2], ("gelöst", 6), "Grenze: 6 T ist noch «gelöst»")
        w("_google_variantenbild_overlay.tsv", V("2026-12-01", "zuschneiden", "21,22"))
        w("_google_bild_tausch.tsv", "m\t2026-12-20\ttausch-m\tx\ty\tg\n")
        soll(bewerten(tmp, produkte=nur)[0]["m"][:2], ("gelöst", 1), "die JÜNGSTE Lösung zählt, nicht die älteste")
        w("_google_variantenbild_overlay.tsv", "")
        w("_google_bild_tausch.tsv", "m\t2026-12-20\ttausch-m\tx\ty\tg\n")
        soll(lage(), {"21": "gelöst", "22": "gelöst"}, "Hauptbild-Tausch zählt für alle Merchant-Varianten")
        w("_google_bild_tausch.tsv", "m\t2026-12-20\ttausch-m\tx\ty\tg\nm\t2026-12-21\tvariantenbild\tx\t\tg\n")
        soll(lage(), {"21": "liegt", "22": "liegt"}, "nur die LETZTE Bildtausch-Zeile zählt")
        w("_google_bild_tausch.tsv", "")
        w("_overlay_offen_grund.tsv", "# kopf\nm\t2026-12-21\tganzes Produkt\n")
        soll(lage(), {"21": "offen-grund", "22": "offen-grund"}, "Grund ohne Variantenspalte gilt fürs ganze Produkt")
        w("_overlay_offen_grund.tsv", "# kopf\nm\t2026-12-21\tganzes Produkt\t\n")
        soll(lage(), {"21": "offen-grund", "22": "offen-grund"}, "Grund mit LEERER Variantenspalte gilt fürs ganze Produkt")
        w("_overlay_offen_grund.tsv", "# kopf\n")
        # «zurueck» hebt auch den product.feedback-Fall auf — aber nur für dieses Bild
        w("_google_feedback_stand.json", json.dumps({"stand": "2026-12-21T07:29Z", "handles": {KLASSE: ["m"]}}))
        w("_google_variantenbild_overlay.tsv", V("2026-12-20", "zuschneiden", "21") + V("2026-12-21", "zurueck", "21"))
        soll(bewerten(tmp, produkte=False)[0]["m"][0], "liegt", "feedback: «zurueck» hebt «gelöst» auf")
        w("_google_variantenbild_overlay.tsv", V("2026-12-20", "zuschneiden", "21")
          + V("2026-12-20", "zuschneiden", "22").replace("alt1", "alt2") + V("2026-12-21", "zurueck", "21"))
        soll(bewerten(tmp, produkte=False)[0]["m"][0], "gelöst", "feedback: «zurueck» eines anderen Bildes lässt die übrige Lösung")
        # verschluckter Fehler beim Shop-Abgleich → «unklar», nie eine stille Null
        w("_google_variantenbild_overlay.tsv", "")
        echt = globals()["produkte_laden"]

        def kaputt(pids):
            raise OSError("Netz weg")
        globals()["produkte_laden"] = kaputt
        try:
            u, mu = bewerten(tmp, produkte=None)
        finally:
            globals()["produkte_laden"] = echt
        soll((mu["merchant"].startswith("unklar (OSError: Netz weg"), mu["m_angebote"], sorted(u), u["m"][0]),
             (True, 0, ["m"], "liegt"), "Ladefehler: Merchant «unklar», feedback zählt weiter")
        soll(("Merchant unklar (OSError" in zeile(u, mu), "Merchant 0 P." in zeile(u, mu)), (True, False),
             "Ladefehler steht in der Zeile, keine erfundene 0")
        # ── Prüfer 21.12.: Rangfolge, Grenzen, Datumswahl ──
        m2 = lambda: bewerten(tmp, produkte=nur)[0]["m"]
        w("_google_feedback_stand.json", json.dumps({"stand": "2026-12-21T07:29Z", "handles": {KLASSE: []}}))
        w("_google_variantenbild_overlay.tsv", V("2026-12-10", "zuschneiden", "21"))
        soll(m2()[0], "liegt", "Rang: liegt vor wartet-lange")
        w("_overlay_offen_grund.tsv", "m\t2026-12-21\tnur 22\t22\n")
        soll(m2()[0], "wartet-lange", "Rang: wartet-lange vor offen-grund")
        w("_google_variantenbild_overlay.tsv", V("2026-12-20", "zuschneiden", "21"))
        soll(m2()[0], "offen-grund", "Rang: offen-grund vor gelöst")
        w("_overlay_offen_grund.tsv", "m\t2026-12-21\tganzes Produkt\n")
        soll(lage(), {"21": "gelöst", "22": "offen-grund"}, "eine Lösung schlägt den Grund")
        w("_overlay_offen_grund.tsv", "# kopf\n")
        w("_google_variantenbild_overlay.tsv", "")
        w("_google_bild_tausch.tsv", "m\t2026-12-19\tvariantenbild\tx\t\tg\n")
        soll(zeile(*bewerten(tmp, produkte=nur)).startswith("OVERLAY-STAU"), True, "Grenze: 2 T liegen warnt noch nicht")
        w("_google_bild_tausch.tsv", "")
        w("_merchant_overlay_geloest.json", json.dumps({"eintraege": [
            {"pid": "20", "vid": "21", "datum": "2026-12-20", "codes": ["image_too_small"]}]}))
        soll(lage()["21"], "liegt", "Gelöst-Liste: Eintrag einer anderen Klasse zählt nicht")
        w("_merchant_overlay_geloest.json", json.dumps({"eintraege": []}))
        w("_google_feedback_stand.json", json.dumps({"stand": "2026-12-21T07:29Z", "handles": {KLASSE: ["m"]}}))
        fbz = lambda: bewerten(tmp, produkte=False)[0]["m"][:2]
        w("_google_variantenbild_overlay.tsv", V("2026-12-15", "zuschneiden", "21"))
        soll(fbz(), ("gelöst", 6), "Grenze feedback: 6 T ist noch «gelöst»")
        w("_google_variantenbild_overlay.tsv", V("2026-12-20", "zuschneiden", "21") + V("2026-12-01", "zuschneiden", "22").replace("alt1", "alt2"))
        soll(fbz(), ("gelöst", 1), "feedback: jüngste Lösung über mehrere Bilder")
        w("_google_variantenbild_overlay.tsv", "")
        # zurück auf den Stand vor den Mutationslücken für den Kopie-Vergleich
        d2, md = bewerten(tmp, produkte=nur)

        # Kopie an anderem Pfad liefert dasselbe Urteil (kein fester Pfad im Code)
        tmp2 = tmp + "_kopie"
        shutil.copytree(tmp, tmp2)
        soll(bewerten(tmp2, produkte=nur), (d2, md), "Kopie an anderem Pfad: gleiches Urteil")
        shutil.rmtree(tmp2, ignore_errors=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"SELBSTTEST {'OK' if not f else 'FEHLER'}: {n - f}/{n}")
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    aus, meta = bewerten(REPO, produkte=False if "--ohne-shop" in sys.argv else None)
    if "--liste" in sys.argv:
        for h, (z, a, q, her, ang) in sorted(aus.items(), key=lambda x: (-RANG[x[1][0]], x[0])):
            print(f"{z:13} {('–' if a is None else a):>3} T  {her:8} {h[:58]:58} {q[:50]}")
            for vid, spr, zz in ang:
                print(f"{'':30}↳ {vid} [{spr}] {zz}")
    print(zeile(aus, meta))
