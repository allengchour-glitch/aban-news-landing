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
"""
import csv, math, os, re, sys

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
  variants(first:60){ nodes{ id title price availableForSale } } } } }''' % ak.GOOGLE_PUB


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
    wahl = waehle(nur_geprueft(rows, gp), n, bild_sperre())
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


def pruefen():
    """Liest die Dateien FRISCH gegen den Shop (nicht gegen das Lauf-Protokoll)."""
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
    for gid, vids in pids.items():
        p = prod.get(gid)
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
    sys.exit(selbsttest() if "--selbsttest" in a else pruefen() if "--pruefen" in a else main(a))
