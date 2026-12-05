#!/usr/bin/env python3
"""ads_artikel_ids.py — Artikel-IDs für die Google-Ads-Testliste (05.12.2026, Betreiber «google ads pimp, mehr besucher»). SCHREIBT NICHTS in den Shop.

WARUM IDs STATT ETIKETTEN: Ein Etikett (`mm-google-shopping.custom_label_0`) zu schreiben ändert das Produkt; Aurora stand 32 Min. danach auf
«Over capacity» (dropship/MEHR-KAEUFER-2026-10-13.md §5, WERBETEST-GESCHENKE-VORBEREITUNG §1 Punkt 5). Artikel-IDs brauchen keinen Schreibvorgang:
Google Ads → Kampagne «Sales-Shopping-1» (pausiert, CHF 10/Tag) → Produktgruppen → nach Artikel-ID unterteilen → diese IDs einschliessen,
«Alles andere» ausschliessen. Format der App «Google & YouTube»: `shopify_zz_<Produkt-ID>_<Varianten-ID>` (ZZ ist das echte Länderkürzel).

AUSWAHL (rein, `waehle`): alle «ads-gewinner» (belegte Nachfrage) + Uhren; die Hälfte der freien Plätze aus dem Preisband bis CHF 36.90 (10 von 12 verkauften
Uhren seit 01.10. kosten CHF 23.90–35.90 — SETZUNG: dort ist Kaufverhalten belegt), der Rest nach Score. Ausgeschlossen: `bild_sperre.txt`.

    python3 tools/ads_artikel_ids.py --selbsttest
    python3 tools/ads_artikel_ids.py [--n 24]          # schreibt dropship/google-ads-0512/artikel_ids.{txt,csv}
    python3 tools/ads_artikel_ids.py --pruefen         # liest die Dateien frisch gegen den Shop; druckt TOR-OK
    python3 tools/ads_artikel_ids.py --pruefen --cj-frisch   # fragt zusätzlich JEDES Produkt jetzt bei CJ (≈ 10–20 Punkte je Produkt) — vor dem Einfügen der IDs

CJ-TOR (05.12.2026): Vor der Aufnahme fragt das Werkzeug CJ je Produkt (`tools/cj_urteil.py`): nur «ok» kommt in die Liste; eine bei CJ ausgelistete Uhr («removed from shelves»,
1602002) wird ersetzt und gemeldet — gemessen: 2 der 24 Produkte der ersten Liste waren bei CJ weg, im Shop ACTIVE, im Ledger `_cj_verfuegbarkeit.txt` «ok» (prüft nur einmal).
Das Urteil steht in `cj_urteil.tsv` (handle, Datum, Urteil, CJ-Abfrage); `--pruefen` verlangt zu jedem Produkt der Liste ein «ok» von höchstens CJ_MAX_TAGE Tagen.
"""
import csv, datetime, math, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(ROOT, "automation"))
import ads_kandidaten as ak

ORDNER = os.path.join(ROOT, "dropship", "google-ads-0512")
CSV_KAND = os.path.join(ORDNER, "kandidaten.csv")
SPERRE = os.path.join(ORDNER, "bild_sperre.txt")
GEPRUEFT = os.path.join(ORDNER, "bild_geprueft.txt")
TXT = os.path.join(ORDNER, "artikel_ids.txt")
CSV_OUT = os.path.join(ORDNER, "artikel_ids.csv")
CJ_LEDGER = os.path.join(ORDNER, "cj_urteil.tsv")
CJ_MAX_TAGE = 3
BAND_MAX = 36.9
ID_RE = re.compile(r"^shopify_zz_(\d+)_(\d+)$")


def item_id(pid, vid):
    return f"shopify_zz_{str(pid).split('/')[-1]}_{str(vid).split('/')[-1]}"


def bild_sperre(pfad=SPERRE):
    if not os.path.exists(pfad):
        return set()
    return {l.split("#")[0].strip() for l in open(pfad, encoding="utf-8") if l.split("#")[0].strip()}


def geprueft_laden(pfad=GEPRUEFT):
    """Handles, deren Hauptbild per Bildlesung (tools/ads_bild_ocr.py) gelesen wurde. Ohne Datei: leere Menge = keine Liste."""
    return bild_sperre(pfad)


def nur_geprueft(rows, geprueft):
    """Rein: nur Kandidaten, deren Hauptbild gelesen wurde (Fremdmarken-/Swiss-Schrift ausgeschlossen, bevor sie in eine Anzeige kommen)."""
    return [r for r in rows if r["handle"] in geprueft]


def waehle(rows, n=24, sperre=frozenset(), band_max=BAND_MAX):
    """Rein. rows = Zeilen der kandidaten.csv (dicts, bereits nach Rang sortiert). Rückgabe: Liste von höchstens n Zeilen."""
    frei = [r for r in rows if r["handle"] not in sperre]
    gew = [r for r in frei if r["gruppe"] == "ads-gewinner"]
    rest = [r for r in frei if r["gruppe"] != "ads-gewinner"]
    platz = max(0, n - len(gew))
    band = [r for r in rest if float(r["preis_max"]) <= band_max]
    ausser = [r for r in rest if float(r["preis_max"]) > band_max]
    nimm_band = band[: math.ceil(platz / 2)]
    nimm_rest = [r for r in rest if r not in nimm_band][: platz - len(nimm_band)]
    return gew[:n] + sorted(nimm_band + nimm_rest, key=lambda r: int(r["rang"]))


def waehle_mit_cj(rows, n, sperre, urteil_fn, max_runden=8):
    """Rein (das CJ-Urteil kommt als Funktion von aussen). Wählt wie `waehle`, fragt CJ je Produkt EINMAL und ersetzt jedes, dessen Urteil nicht «ok» ist,
    durch den nächsten Kandidaten. Rückgabe: (Auswahl, {handle: urteil} aller gefragten). Gehen die Kandidaten aus, wird die Liste kürzer — nie länger."""
    urteile, sp = {}, set(sperre)
    for _ in range(max_runden):
        wahl = waehle(rows, n, sp)
        for r in wahl:
            if r["handle"] not in urteile:
                urteile[r["handle"]] = urteil_fn(r)
        schlecht = [r["handle"] for r in wahl if urteile[r["handle"]] != "ok"]
        if not schlecht:
            return wahl, urteile
        sp |= set(schlecht)
    return [r for r in waehle(rows, n, sp) if urteile.get(r["handle"]) == "ok"], urteile


def urteil_mit_wasser(urteil, wasser):
    """Rein. urteil = CJ-Urteil («ok» …), wasser = Urteil des Messgeräts cj_details_vergleich zur Wasserdichtigkeit (oder None). Ein Produkt, dessen Titel oder Text
    «wasserdicht» verspricht, ohne dass CJ es belegt («unbelegt_im_shop») oder gar gegen CJ («schlechter»), kommt nicht in eine Werbeliste: Das Shopping-Inserat
    zeigt den Titel. Das CJ-Urteil schlägt alles (ein ausgelistetes Produkt bleibt «weg»)."""
    if urteil == "ok" and wasser in ("unbelegt_im_shop", "schlechter"):
        return "wasser_" + wasser
    return urteil


def cj_ledger_parse(text):
    """Rein. Zeilen «handle<TAB>JJJJ-MM-TT<TAB>urteil<TAB>abfrage» → {handle: (datum, urteil)}; der jüngste Eintrag gilt (bei gleichem Datum der spätere)."""
    out = {}
    for l in (text or "").splitlines():
        t = l.rstrip("\n").split("\t")
        if len(t) >= 3 and re.match(r"^\d{4}-\d{2}-\d{2}$", t[1]) and t[1] >= out.get(t[0], ("", ""))[0]:
            out[t[0]] = (t[1], t[2])
    return out


def cj_ok_frisch(ledger, handle, heute, max_tage=CJ_MAX_TAGE):
    """Rein. True nur, wenn der jüngste Ledger-Eintrag des Produkts «ok» ist und höchstens max_tage Tage alt."""
    e = ledger.get(handle)
    if not e or e[1] != "ok":
        return False
    try:
        alter = (datetime.date.fromisoformat(heute) - datetime.date.fromisoformat(e[0])).days
    except ValueError:
        return False
    return 0 <= alter <= max_tage


def pruefe_id(p, vid):
    """Rein. p = Produkt-Dict (siehe ABFRAGE) oder None. Rückgabe: Liste von Gründen (leer = bewerbbar)."""
    if not p:
        return ["produkt_fehlt"]
    g = []
    if p.get("status") != "ACTIVE":
        g.append("nicht_aktiv")
    if not p.get("publishedOnGoogle"):
        g.append("nicht_im_google_kanal")
    tags = {t.lower() for t in (p.get("tags") or [])}
    if tags & ak.NIE_BEWERBEN_TAGS or any(t.startswith(("google-gesperrt", "google-kanal-")) for t in tags):
        g.append("sperre")
    if "shopping_ads" in (((p.get("exd") or {}).get("value")) or "").lower():
        g.append("ads_ausgeschlossen")
    v = next((x for x in ((p.get("variants") or {}).get("nodes") or []) if str(x.get("id", "")).endswith("/" + str(vid))), None)
    if not v:
        g.append("variante_fehlt")
    elif not v.get("availableForSale"):
        g.append("nicht_lieferbar")
    return g


ABFRAGE = '''query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product{ id handle title status tags
  publishedOnGoogle: publishedOnPublication(publicationId:"%s")
  exd: metafield(namespace:"mm-google-shopping", key:"excluded_destination"){ value }
  variants(first:60){ nodes{ id title price availableForSale sku } } } } }''' % ak.GOOGLE_PUB


def lies_produkte(ids):
    gql = ak._gql()
    out = {}
    ids = list(ids)
    for i in range(0, len(ids), 40):
        blk = ids[i:i + 40]
        for gid, n in zip(blk, gql(ABFRAGE, {"ids": blk})["nodes"]):
            out[gid] = n
    return out


def main(a):
    n = int(a[a.index("--n") + 1]) if "--n" in a else 24
    rows = list(csv.DictReader(open(CSV_KAND, encoding="utf-8"), delimiter=";"))
    gp = geprueft_laden()
    if not gp:
        print("ABBRUCH: keine bild_geprueft.txt — erst `python3 tools/ads_bild_ocr.py --schreiben` laufen lassen"); return 2
    import cj_urteil
    heute = datetime.date.today().isoformat()
    refs = {}

    def cj_fn(r):
        """Frische CJ-Frage zum Produkt (erste Variante → SKU → cj_sku.abfrage); jede Lücke = kein «ok»."""
        p = lies_produkte([r["id"]]).get(r["id"])
        sku = next((v.get("sku") for v in ((p or {}).get("variants") or {}).get("nodes") or [] if v.get("sku")), None)
        if not sku:
            refs[r["handle"]] = "keine SKU"
            return "keine_sku"
        try:
            u, q, daten = cj_urteil.frage_voll(sku)
        except FileNotFoundError:
            raise SystemExit("ABBRUCH: kein CJ-Token (/tmp/cj_token.json) — ohne CJ-Urteil entsteht keine Liste (fail-closed)")
        refs[r["handle"]] = f"{q[0]}={q[1]}" if q else "keine CJ-Referenz"
        wasser = None
        if u == "ok" and daten:
            import cj_details_vergleich as cdv
            shop = cdv.shop_laden(r["handle"])
            if shop:
                wasser = next((x["urteil"] for x in cdv.analysiere(shop, daten) if x["feld"] == "wasserdichtigkeit"), None)
        u = urteil_mit_wasser(u, wasser)
        return u or ("keine_cj_referenz" if q is None else "kein_urteil")
    wahl, urteile = waehle_mit_cj(nur_geprueft(rows, gp), n, bild_sperre(), cj_fn)
    with open(CJ_LEDGER, "a", encoding="utf-8") as f:
        for h, u in urteile.items():
            f.write(f"{h}\t{heute}\t{u}\t{refs.get(h, '')}\n")
    weg = [h for h, u in urteile.items() if u == "weg"]
    nicht_ok = {h: u for h, u in urteile.items() if u != "ok"}
    if nicht_ok:
        print(f"CJ-TOR: {len(nicht_ok)} Produkt(e) aus der Auswahl genommen und ersetzt: {nicht_ok}")
    if weg:
        print("⚠️ Bei CJ ausgelistet, im Shop vermutlich noch aktiv → DRAFT + Tags cj-entfernt / cj-entfernt-<datum> (Regel: automation/cj_ausgelistet_sichtbar.py):", ", ".join(weg))
    prod = lies_produkte([r["id"] for r in wahl])
    zeilen, ohne = [], []
    for r in wahl:
        p = prod.get(r["id"])
        if not p or pruefe_id(p, "0") == ["produkt_fehlt"]:
            ohne.append((r["handle"], "produkt_fehlt")); continue
        for v in p["variants"]["nodes"]:
            g = [x for x in pruefe_id(p, v["id"].split("/")[-1]) if x != "variante_fehlt"]
            if g:
                ohne.append((r["handle"] + "/" + (v.get("title") or ""), ",".join(g))); continue
            zeilen.append([item_id(p["id"], v["id"]), r["handle"], r["titel"], v.get("title") or "", v["price"], r["marge_netto_min"], r["gruppe"], r["rang"]])
    os.makedirs(ORDNER, exist_ok=True)
    with open(TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(z[0] for z in zeilen) + "\n")
    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["artikel_id", "handle", "titel", "variante", "preis", "marge_netto_min", "gruppe", "rang"])
        w.writerows(zeilen)
    print(f"Auswahl: {len(wahl)} Produkte → {len(zeilen)} Artikel-IDs → {os.path.relpath(TXT, ROOT)} (+ .csv); übersprungen: {len(ohne)} {ohne[:6]}")
    return 0


def pruefen(cj_frisch=False):
    """Liest die Dateien FRISCH gegen den Shop (nicht gegen das Lauf-Protokoll). Dazu CJ: jedes Produkt braucht ein «ok» von höchstens CJ_MAX_TAGE Tagen;
    mit cj_frisch fragt es jedes Produkt jetzt noch einmal bei CJ (und schreibt die Antwort ins Ledger)."""
    zeilen = list(csv.DictReader(open(CSV_OUT, encoding="utf-8"), delimiter=";"))
    ids = [l.strip() for l in open(TXT, encoding="utf-8") if l.strip()]
    f = []
    if len(ids) < 20:
        f.append(f"nur {len(ids)} IDs (< 20)")
    if len(set(ids)) != len(ids):
        f.append("doppelte IDs")
    if ids != [z["artikel_id"] for z in zeilen]:
        f.append("txt und csv weichen ab")
    kand = {r["handle"]: r for r in csv.DictReader(open(CSV_KAND, encoding="utf-8"), delimiter=";")}
    sp = bild_sperre()
    gp = geprueft_laden()
    pids = {}
    for i in ids:
        m = ID_RE.match(i)
        if not m:
            f.append("ungültige ID " + i); continue
        pids.setdefault("gid://shopify/Product/" + m.group(1), []).append(m.group(2))
    prod = lies_produkte(pids)
    heute = datetime.date.today().isoformat()
    led = cj_ledger_parse(open(CJ_LEDGER, encoding="utf-8").read()) if os.path.exists(CJ_LEDGER) else {}
    if cj_frisch:
        import cj_urteil
        for gid in pids:
            p = prod.get(gid) or {}
            sku = next((v.get("sku") for v in (p.get("variants") or {}).get("nodes") or [] if v.get("sku")), None)
            try:
                u, q = cj_urteil.frage(sku) if sku else ("keine_sku", None)
            except FileNotFoundError:
                f.append("kein CJ-Token (/tmp/cj_token.json)"); break
            u = u or ("keine_cj_referenz" if q is None else "kein_urteil")
            with open(CJ_LEDGER, "a", encoding="utf-8") as lf:
                lf.write(f"{p.get('handle', gid)}\t{heute}\t{u}\t{(q[0] + '=' + q[1]) if q else ''}\n")
            led[p.get("handle", gid)] = (heute, u)
    for gid, vids in pids.items():
        p = prod.get(gid)
        hh = (p or {}).get("handle")
        if hh and not cj_ok_frisch(led, hh, heute):
            f.append(f"{hh}: kein CJ-Urteil «ok» von höchstens {CJ_MAX_TAGE} Tagen (Ledger: {led.get(hh, 'fehlt')}) — `--pruefen --cj-frisch` fragt CJ jetzt")
        for v in vids:
            g = pruefe_id(p, v)
            if g:
                f.append(f"{(p or {}).get('handle', gid)}/{v}: {','.join(g)}")
        h = (p or {}).get("handle")
        if h and h not in kand:
            f.append(f"{h}: nicht in kandidaten.csv")
        if h in sp:
            f.append(f"{h}: in bild_sperre.txt")
        if h and h not in gp:
            f.append(f"{h}: Hauptbild nicht gelesen (bild_geprueft.txt)")
    for x in f[:12]:
        print("FEHLER", x)
    print(("TOR-OK " if not f else "OFFEN ") + f"{len(ids)} IDs aus {len(pids)} Produkten, frisch gegen den Shop gelesen")
    return 0 if not f else 1


def selbsttest():
    fehler = 0

    def ok(name, bed):
        nonlocal fehler
        fehler += (not bed)
        print(("  ok     " if bed else "  FEHLER ") + name)
    ok("Item-ID-Form (Produkt-/Varianten-GID → shopify_zz_…)", item_id("gid://shopify/Product/12", "gid://shopify/ProductVariant/34") == "shopify_zz_12_34" and bool(ID_RE.match("shopify_zz_12_34")))
    ok("ungültige ID wird abgelehnt (Grossbuchstaben, fehlender Teil)", not ID_RE.match("shopify_ZZ_12_34") and not ID_RE.match("shopify_zz_12"))
    rows = ([dict(rang=str(i), gruppe="ads-gewinner", handle=f"g{i}", preis_max="30") for i in range(1, 4)] +
            [dict(rang=str(3 + i), gruppe="ads-uhren", handle=f"teuer{i}", preis_max="44.9") for i in range(1, 11)] +
            [dict(rang=str(13 + i), gruppe="ads-uhren", handle=f"band{i}", preis_max="31.9") for i in range(1, 11)])
    w = waehle(rows, 9)
    hs = [r["handle"] for r in w]
    ok(f"alle Gewinner sind drin, Auswahl ≤ n ({len(w)})", all(f"g{i}" in hs for i in (1, 2, 3)) and len(w) == 9)
    ok("Preisband bekommt die Hälfte der freien Plätze (3 von 6)", sum(h.startswith("band") for h in hs) == 3 and sum(h.startswith("teuer") for h in hs) == 3)
    ok("nur gelesene Bilder kommen in Frage (nur_geprueft)", [r["handle"] for r in nur_geprueft(rows, {"g1", "band2"})] == ["g1", "band2"] and nur_geprueft(rows, set()) == [])
    ok("Sperre schliesst aus (nur sie entscheidet)", "band1" not in [r["handle"] for r in waehle(rows, 9, sperre={"band1"})])
    ok("Auswahl ist nach Rang sortiert", [int(r["rang"]) for r in w if r["gruppe"] == "ads-uhren"] == sorted(int(r["rang"]) for r in w if r["gruppe"] == "ads-uhren"))
    gut = dict(id="gid://shopify/Product/1", handle="x", status="ACTIVE", tags=["uhren"], publishedOnGoogle=True, exd=None,
               variants={"nodes": [{"id": "gid://shopify/ProductVariant/9", "availableForSale": True}]})
    ok("Gutfall bewerbbar", pruefe_id(gut, "9") == [])
    import copy
    for name, mut, grund in (("nur Status", lambda p: p.update(status="DRAFT"), "nicht_aktiv"), ("nur Google-Kanal", lambda p: p.update(publishedOnGoogle=False), "nicht_im_google_kanal"),
                             ("nur Sperr-Tag", lambda p: p.update(tags=["uhren", "nicht-bewerben"]), "sperre"), ("nur Sperr-Präfix", lambda p: p.update(tags=["google-kanal-desinfektion"]), "sperre"),
                             ("nur Ads-Ausschluss", lambda p: p.update(exd={"value": '["Shopping_ads"]'}), "ads_ausgeschlossen"),
                             ("nur nicht lieferbar", lambda p: p["variants"]["nodes"][0].update(availableForSale=False), "nicht_lieferbar")):
        m = copy.deepcopy(gut); mut(m)
        ok(f"{name} → {grund}", pruefe_id(m, "9") == [grund])
    ok("falsche Varianten-ID → variante_fehlt", pruefe_id(gut, "10") == ["variante_fehlt"])
    ok("Produkt fehlt (None) → produkt_fehlt", pruefe_id(None, "9") == ["produkt_fehlt"])
    # --- CJ-Tor (je Bedingung ein Fall, in dem NUR sie entscheidet)
    kand = [dict(rang=str(i), gruppe="ads-uhren", handle=f"u{i}", preis_max="30") for i in range(1, 9)]
    ruf = []

    def fn(urteile):
        def f(r):
            ruf.append(r["handle"])
            return urteile.get(r["handle"], "ok")
        return f
    w, u = waehle_mit_cj(kand, 3, set(), fn({}))
    ok("CJ-Tor: alle «ok» → dieselbe Auswahl wie ohne Tor", [r["handle"] for r in w] == [r["handle"] for r in waehle(kand, 3)] == ["u1", "u2", "u3"])
    ruf.clear()
    w, u = waehle_mit_cj(kand, 3, set(), fn({"u2": "weg"}))
    ok("CJ-Tor: bei CJ ausgelistet («weg») → ersetzt durch den nächsten Kandidaten", [r["handle"] for r in w] == ["u1", "u3", "u4"] and u["u2"] == "weg")
    ok("CJ-Tor: jedes Produkt wird nur EINMAL gefragt (CJ-Punkte)", len(ruf) == len(set(ruf)))
    for was in ("unklar", "eimer", "kein_urteil", "keine_sku", "keine_cj_referenz", None):
        w, u = waehle_mit_cj(kand, 3, set(), fn({"u1": was}))
        ok(f"CJ-Tor: Urteil {was!r} ist KEIN «ok» (fail-closed) → u1 fällt", "u1" not in [r["handle"] for r in w] and len(w) == 3)
    w, u = waehle_mit_cj(kand, 3, set(), fn({r["handle"]: "weg" for r in kand}))
    ok("CJ-Tor: gehen die Kandidaten aus, wird die Liste kürzer (leer), nie länger und nie endlos", w == [])
    w, u = waehle_mit_cj(kand, 3, set(), fn({"u1": "weg", "u2": "weg", "u3": "weg", "u4": "weg"}), max_runden=2)
    ok("CJ-Tor: Runden aufgebraucht → nur geprüfte «ok» bleiben (keine ungefragten)", all(u.get(r["handle"]) == "ok" for r in w))
    ok("Wasser-Tor: «unbelegt_im_shop» (Titel/Text verspricht, CJ schweigt) → kein «ok»", urteil_mit_wasser("ok", "unbelegt_im_shop") == "wasser_unbelegt_im_shop")
    ok("Wasser-Tor: «schlechter» (CJ sagt NICHT wasserdicht, Shop sagt ja) → kein «ok»", urteil_mit_wasser("ok", "schlechter") == "wasser_schlechter")
    ok("Wasser-Tor: belegt/stumm lässt durch (gleich, fehlt_im_shop, cj_hat_es_nicht, None)", all(urteil_mit_wasser("ok", w) == "ok" for w in ("gleich", "fehlt_im_shop", "cj_hat_es_nicht", None)))
    ok("Wasser-Tor: das CJ-Urteil schlägt das Wasserurteil (weg bleibt weg, unklar bleibt unklar)", urteil_mit_wasser("weg", "unbelegt_im_shop") == "weg" and urteil_mit_wasser("unklar", "schlechter") == "unklar" and urteil_mit_wasser(None, "schlechter") is None)
    led = cj_ledger_parse("a\t2026-12-05\tok\tpid=1\nb\t2026-12-05\tweg\tpid=2\nc\t2026-12-01\tok\tpid=3\nd\t2026-12-01\tok\tx\nd\t2026-12-05\tweg\tx\ne\t2026-12-01\tweg\tx\ne\t2026-12-05\tok\tx\nkaputt\n")
    ok("CJ-Ledger: frisches «ok» zählt", cj_ok_frisch(led, "a", "2026-12-05") is True)
    ok("CJ-Ledger: «weg» zählt nie", cj_ok_frisch(led, "b", "2026-12-05") is False)
    ok("CJ-Ledger: «ok» von 4 Tagen ist zu alt, von 3 Tagen noch gültig", cj_ok_frisch(led, "c", "2026-12-05") is False and cj_ok_frisch(led, "c", "2026-12-04") is True)
    ok("CJ-Ledger: der jüngste Eintrag gilt (ok, später weg → False; weg, später ok → True)", cj_ok_frisch(led, "d", "2026-12-05") is False and cj_ok_frisch(led, "e", "2026-12-05") is True)
    ok("CJ-Ledger: fehlendes Produkt und Datum in der Zukunft → False", cj_ok_frisch(led, "zz", "2026-12-05") is False and cj_ok_frisch(led, "a", "2026-12-01") is False)
    try:  # Unsinn-Filter live: eine Produkt-ID, die es nicht gibt, MUSS als fehlend gelten
        p = lies_produkte(["gid://shopify/Product/1"])
        ok("live: unbekannte Produkt-ID liefert None (Prüfer sieht den Unterschied)", p["gid://shopify/Product/1"] is None)
        prod = lies_produkte([wahl["id"] for wahl in list(csv.DictReader(open(CSV_KAND, encoding="utf-8"), delimiter=";"))[:2]])
        echt = next(iter(prod.values()))
        ok("live: echtes Produkt hat Varianten", bool(echt and echt["variants"]["nodes"]))
        ok("live: echtes Produkt mit erfundener Variante fällt durch", pruefe_id(echt, "1") == ["variante_fehlt"] or "variante_fehlt" in pruefe_id(echt, "1"))
    except Exception as e:
        ok("live: " + str(e)[:100], False)
    print(f"ads_artikel_ids selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(selbsttest() if "--selbsttest" in a else pruefen("--cj-frisch" in a) if "--pruefen" in a else main(a))
