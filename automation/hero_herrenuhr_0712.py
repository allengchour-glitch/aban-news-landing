#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hero_herrenuhr_0712.py — Startseite: Herrenuhr als Hero-Pin auf Platz 3 (Betreiber 07.12.2026 «entscheide alles selber und mache alles selber fix sehr professionell alles»).

AUSGANG (GEMESSEN 07.12.2026 ~22:50 UTC): Einstellung `home_hero_products` (templates/index.json, Abschnitt luxe_home = sections/luxe-edit-home.liquid, Live-Theme
«LuxeStyle – Startseite 21.11.2026») trägt 9 Handles (Betreiber 29.11., dropship/hero-produkte-2911/LIESMICH.md). Platz 3 war `nibosi-herrenuhr-wasserdicht-kalender-quarz-867614`
— am 05.12. gedraftet (Zifferblatt «SWISS BRAND», Wasseraussage im Titel). Ein Draft-Produkt rendert in der Hero-Reihe NICHTS: die Reihe «Trends entdecken» zeigte 20 statt 21 Karten.

ERSATZ = die Herrenuhr, die ALLE Tore besteht (Auftrag, alle am Live-Stand gelesen, nichts aus dem Gedächtnis):
  (a) ACTIVE, im «Online Store» veröffentlicht, kaufbar; die Karte wird wirklich gezeigt (die Bedingungen der Liquid-Schleife nachgebaut, Stopp-Tags LIVE aus
      sections/luxe-edit-home.liquid gelesen, `rueckhol` gilt für Pins nicht — wie dort)
  (b) CJ-geprüft: Tag `cj-real`, alle Varianten-SKU `CJ…` (Lieferantenreferenz), nicht in dropship/_cj_versand_ch.txt (nicht versendbar), Versand CH belegt
      (dropship/_besuchte_seiten_geprueft.tsv `ja` oder dropship/_cj_versand_ch_pruef.txt `ok`)
  (c) Titel + Beschreibung + SEO-Titel/-Text OHNE Wasseraussage (wasser…, water…, IP, ATM, bar, Schwimmen/Tauchen/Duschen) und OHNE Markenname
  (d) mindestens 1 Bestellung (nicht storniert, kein Test)
  dazu: Herrenuhr (Tag herren/maenner oder «Herren» im Titel), mindestens 2 Bilder, Preis ab CHF 19, im Google-Kanal (Veröffentlichung «Google & YouTube», nicht vom GMC-Schaufenster
  abgewählt, kein google-gesperrt-Tag).

  python3 automation/hero_herrenuhr_0712.py                       Trockenlauf: Hero-Liste + Status der 9 Handles, Kandidaten mit allen Toren, Diff — schreibt NICHTS
  SCHARF=1 python3 automation/hero_herrenuhr_0712.py --tauschen   Tore für den Ersatz erneut prüfen, Sicherung, NUR Platz 3 tauschen, zurücklesen, Stand schreiben
  python3 automation/hero_herrenuhr_0712.py --pruefen             Rücklesen: 9 Handles, alle ACTIVE + Online Store + kaufbar, Platz 3 = Ersatz (Exit 0 nur dann)
  SCHARF=1 python3 automation/hero_herrenuhr_0712.py --zurueck    RÜCKWEG: schreibt die gesicherte Datei zurück — NUR wenn die Live-Datei noch genau unserem Nachher-Stand
                                                                  entspricht (SHA-256); sonst Exit 3, nichts überschrieben
  SCHARF=1 python3 automation/hero_herrenuhr_0712.py --zurueck --nur-handle   Rückweg, wenn die Datei inzwischen anders geändert wurde: tauscht nur den Handle an Platz 3 zurück
  python3 automation/hero_herrenuhr_0712.py --selbsttest | --mutation   offline (Köder, Fixturen) bzw. Mutationsprobe des Selbsttests (im Prozess, kein Unterprozess)
Umgebung: HERO_NEU=<handle> wählt einen anderen Ersatz (muss alle Tore bestehen).
Sicherung/Stand: dropship/hero-herrenuhr-0712/sicherung/templates__index.json.vor-herrenuhr-0712, dropship/hero-herrenuhr-0712/stand.json (Prüfsummen, keine Personendaten).
Rückweg ohne dieses Werkzeug: die Sicherungsdatei per themeFilesUpsert nach templates/index.json des Live-Themes schreiben (nur wenn dessen Prüfsumme dem Nachher-Stand entspricht).
Liest nur Shopify (Theme, Produkte, Bestellpositionen ohne Kundendaten) und Dateien im Repo; KEIN CJ-Aufruf, KEIN git.
"""
import difflib
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(REPO, "tools"))

ORDNER = os.path.join(REPO, "dropship", "hero-herrenuhr-0712")
SICHERUNG = os.path.join(ORDNER, "sicherung", "templates__index.json.vor-herrenuhr-0712")
STAND = os.path.join(ORDNER, "stand.json")
DATEI = "templates/index.json"
LIQUID = "sections/luxe-edit-home.liquid"
PLATZ = 2                                    # 0-basiert: Platz 3
ALT = "nibosi-herrenuhr-wasserdicht-kalender-quarz-867614"
NEU_STANDARD = "exquisite-herren-quarzuhr-604500"
MIN_PREIS = 19.0
MIN_BILDER = 2
HERREN_TAGS = {"herren", "maenner", "maennliche"}
MARKEN_TAGS = ("marken-pruefen", "swiss-aufdruck", "marke-faelschung")   # Tags der Marken-/Herkunftswächter (bild_lizenz_sweep, marke_als_ware): Tor (c) rot

# (c) Wasseraussagen: jedes «wasser…»/«water…», IP-/ATM-/bar-Werte, Schwimmen/Tauchen/Duschen, regen-/spritz-Zusagen
WASSER = re.compile(r"wasser|water|\bip\s?-?[0-9x]{1,2}\b|\b\d+\s?-?\s?atm\b|\b\d+\s?bar\b|schwimm|tauch|dusch|regenfest|regendicht|spritz", re.I)
MARKEN_UHREN = ["nibosi", "lige", "chenxi", "curren", "naviforce", "skmei", "poedagar", "megir", "tevise", "olevs", "benyar", "binbond", "sanda", "ochstin",
                "jedir", "fngeen", "lobinni", "kademan", "cuena", "kitoh"]
MARKEN_WEITERE = ["rolex", "omega", "cartier", "patek", "audemars", "hublot", "breitling", "panerai", "tag heuer", "iwc", "longines", "tissot", "seiko",
                  "citizen", "casio", "g-shock", "swatch", "fossil", "michael kors", "armani", "diesel", "hugo boss", "gucci", "chanel", "dior", "versace",
                  "burberry", "tommy", "calvin klein", "nike", "adidas", "puma", "apple", "samsung", "huawei", "xiaomi", "garmin", "fitbit", "richard mille",
                  "vacheron", "tudor", "rado", "hamilton", "bulova", "timex", "daniel wellington", "skagen", "suunto", "amazfit", "montblanc", "mont blanc",
                  "star wars", "disney", "marvel", "ferrari", "porsche", "mercedes"]
MARKE = re.compile(r"(?<![A-Za-zÄÖÜäöüß])(?:" + "|".join(re.escape(m) for m in MARKEN_UHREN + MARKEN_WEITERE) + r")(?![A-Za-zÄÖÜäöüß])", re.I)
GROSSWORT = re.compile(r"\b[A-ZÄÖÜ]{4,}\b")  # Eigenname in Grossbuchstaben im Titel (NIBOSI, CHENXI) — Hausregel: Titel in normaler Schreibung


# ----------------------------------------------------------------------------- rein (ohne Netz)
def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def klartext(html):
    import html as _h
    t = re.sub(r"<[^>]+>", " ", html or "")
    return _h.unescape(re.sub(r"\s+", " ", t)).strip()


def text_befunde(titel, beschreibung_html, seo_titel="", seo_text=""):
    """Tor (c): Liste Befunde in Titel, Beschreibung, SEO-Titel, SEO-Text. Leer = sauber."""
    quellen = (("Titel", titel or ""), ("Beschreibung", klartext(beschreibung_html)), ("SEO-Titel", seo_titel or ""), ("SEO-Text", seo_text or ""))
    out = []
    for name, t in quellen:
        for m in sorted(set(x.group(0).lower() for x in WASSER.finditer(t))):
            out.append(f"Wasseraussage in {name}: «{m}»")
        for m in sorted(set(x.group(0).lower() for x in MARKE.finditer(t))):
            out.append(f"Markenname in {name}: «{m}»")
    for m in sorted(set(GROSSWORT.findall(titel or ""))):
        out.append(f"Eigenname in Grossbuchstaben im Titel: «{m}»")
    return out


def hero_liste(text):
    """→ (Liste der Hero-Handles, geparster Inhalt). Genau EINE Section trägt home_hero_products."""
    m = re.match(r"^(\s*/\*.*?\*/\s*)", text, flags=re.S)
    vor = m.group(1) if m else ""
    daten = json.loads(text[len(vor):])
    treffer = [s["settings"]["home_hero_products"] for s in daten.get("sections", {}).values()
               if isinstance(s.get("settings"), dict) and "home_hero_products" in s["settings"]]
    if len(treffer) != 1:
        raise ValueError(f"home_hero_products muss in genau einer Section stehen (gefunden {len(treffer)})")
    return treffer[0], daten


def tausche(text, alt, neu, platz=None):
    """Tauscht NUR den Handle an `platz` (0-basiert) per Textersatz; alles andere bleibt Byte für Byte. ValueError bei jeder Abweichung."""
    platz = PLATZ if platz is None else platz
    handles, _daten = hero_liste(text)
    if platz >= len(handles) or handles[platz] != alt:
        raise ValueError(f"Platz {platz + 1} ist nicht «{alt}» (steht: {handles[platz] if platz < len(handles) else '—'})")
    if '"' + neu + '"' in text:
        raise ValueError(f"«{neu}» kommt in der Datei schon vor — nichts zu tauschen, erst von Hand entscheiden")
    if text.count('"' + alt + '"') != 1:
        raise ValueError(f"«{alt}» kommt nicht genau einmal in der Datei vor (gefunden {text.count(chr(34) + alt + chr(34))})")
    neu_text = text.replace('"' + alt + '"', '"' + neu + '"', 1)
    h2, _d2 = hero_liste(neu_text)
    soll = list(handles)
    soll[platz] = neu
    if h2 != soll:
        raise ValueError("Gegenprobe: die Hero-Liste nach dem Tausch stimmt nicht (Sonderzeichen im Handle?)")
    return neu_text


def zeilen_diff(a, b):
    """Geänderte Zeilen zwischen zwei Texten (nur Anzeige und Test): Liste mit '-…'/'+…'."""
    return [z for z in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=0) if z[:1] in "+-" and z[:3] not in ("+++", "---")]


def stops_aus_liquid(liquid):
    m = re.search(r"assign lx_trend_stops = '([^']+)' \| split: ','", liquid or "")
    if not m:
        raise ValueError("lx_trend_stops in sections/luxe-edit-home.liquid nicht gefunden")
    return [s for s in m.group(1).split(",") if s]


def rot_max_aus_liquid(liquid):
    """Höchstzahl wechselnder Karten der Trend-Reihe (`lx_rot_taken < N` in der Liquid). None = nicht gefunden."""
    m = re.search(r"lx_rot_taken < (\d+)", liquid or "")
    return int(m.group(1)) if m else None


def grenze_hinweis(n_pins, rot_max, grenze=20):
    """Shopify: `all_products` kennt höchstens 20 verschiedene Handles je Seite (shopify.dev, Liquid-Objekt all_products). Pins + wechselnde Karten über der Grenze →
    die Karte über der Grenze erscheint doppelt (GEMESSEN 07.12.2026: 9 Pins + 12 = 21 Handles → 21. Karte = Dublette der 20.). → Text oder ''."""
    if rot_max is None:
        return "Höchstzahl der wechselnden Karten in der Liquid nicht lesbar — Grenze von 20 Handles je Seite ungeprüft"
    if n_pins + rot_max > grenze:
        return (f"{n_pins} Pins + bis zu {rot_max} wechselnde Karten = {n_pins + rot_max} Handles; Shopify erlaubt für `all_products` nur {grenze} verschiedene je Seite → "
                f"die {grenze + 1}. Karte der Reihe erscheint als Dublette der {grenze}. (Abhilfe in sections/luxe-edit-home.liquid: Schleife nach {grenze} Abfragen abbrechen)")
    return ""


def deckel_vorhanden(liquid):
    """08.12.2026: die Trend-Schleife trägt die Marke LX-TREND-LIMIT20-0812 und `limit: 20` (automation/hero_trend_deckel_0812.py) → die 20-Handles-Grenze von `all_products`
    ist abgefangen, der Hinweis von grenze_hinweis() entfällt."""
    return "LX-TREND-LIMIT20-0812" in (liquid or "") and "lx_trend_handles limit: 20" in (liquid or "")


def karte_gezeigt(p, stops, gepinnt=True):
    """Bildet die Bedingungen der Liquid-Schleife nach. → (ok, Grund). `rueckhol` sperrt Pins NICHT (LX-HERO-PINS-2911)."""
    if p.get("status") != "ACTIVE":
        return False, f"Status {p.get('status')}"
    pubs = {n["publication"]["name"]: n["isPublished"] for n in p.get("resourcePublicationsV2", {}).get("nodes", [])}
    if not pubs.get("Online Store"):
        return False, "nicht im Online Store veröffentlicht"
    vs = p.get("variants", {}).get("nodes", [])
    if not any(v.get("availableForSale") for v in vs):
        return False, "keine kaufbare Variante"
    if not p.get("featuredMedia"):
        return False, "kein Titelbild"
    preise = [float(v["price"]) for v in vs]
    if not preise or min(preise) <= 0:
        return False, "Preis 0"
    tags = p.get("tags", [])
    if not tags:
        return False, "keine Tags"
    text = "|".join(tags).lower()
    for s in stops:
        if s in text and not (s == "rueckhol" and gepinnt):
            return False, f"Stopp-Tag «{s}»"
    for t in tags:
        tl = t.lower()
        if "nicht-" in tl and "bewerben" in tl:
            return False, f"Tag «{t}»"
    return True, "wird gezeigt"


def bestell_zaehler(bestellungen):
    """bestellungen: Liste GraphQL-Knoten → {Produkt-GID: [Bestellnummern]} (ohne stornierte und Testbestellungen)."""
    out = {}
    for o in bestellungen:
        if o.get("cancelledAt") or o.get("test"):
            continue
        for li in (o.get("lineItems") or {}).get("nodes", []):
            pr = li.get("product")
            if pr and o["name"] not in out.setdefault(pr["id"], []):
                out[pr["id"]].append(o["name"])
    return out


def tore(p, bestell, stops, beleg):
    """Alle Tore für ein Produkt. beleg = dict mit ch (Text oder None), cj_nicht_versendbar (bool), google (bool), google_grund (Text).
    → Liste (Kürzel, bestanden, Beleg)."""
    tags = p.get("tags", [])
    z = []
    ok, grund = karte_gezeigt(p, stops)
    z.append(("a", ok, grund))
    vs = p.get("variants", {}).get("nodes", [])
    cj = "cj-real" in tags and bool(vs) and all(str(v.get("sku", "")).upper().startswith("CJ") for v in vs)
    ch = beleg.get("ch")
    b_ok = cj and not beleg.get("cj_nicht_versendbar") and bool(ch)
    z.append(("b", b_ok, "Tag cj-real + CJ-SKU; " + (ch or "Versand CH NICHT belegt") + ("; steht in _cj_versand_ch.txt (nicht versendbar)" if beleg.get("cj_nicht_versendbar") else "")
              if cj else "kein cj-real/CJ-SKU"))
    bef = text_befunde(p.get("title"), p.get("descriptionHtml"), (p.get("seo") or {}).get("title"), (p.get("seo") or {}).get("description"))
    bef += [f"Tag «{t}» (Marken-/Herkunftswächter)" for t in tags if t.lower().startswith(MARKEN_TAGS)]
    z.append(("c", not bef, "Titel/Beschreibung/SEO ohne Wasseraussage und Marke, kein Marken-Tag" if not bef else "; ".join(bef)))
    n = len(bestell.get(p["id"], []))
    z.append(("d", n >= 1, f"{n} Bestellung(en): " + ", ".join(bestell.get(p["id"], [])) if n else "keine Bestellung"))
    herren = bool(HERREN_TAGS & set(tags)) or "herren" in (p.get("title") or "").lower()
    z.append(("Herren", herren, "Tag herren/maenner oder «Herren» im Titel" if herren else "kein Herrenuhr-Merkmal (Tag/Titel)"))
    bilder = sum(1 for m in p.get("media", {}).get("nodes", []) if m.get("mediaContentType") == "IMAGE")
    z.append(("Bilder", bilder >= MIN_BILDER, f"{bilder} Bilder"))
    preise = [float(v["price"]) for v in vs] or [0.0]
    z.append(("Preis", min(preise) >= MIN_PREIS, f"CHF {min(preise):.2f}–{max(preise):.2f}"))
    z.append(("Google", bool(beleg.get("google")), beleg.get("google_grund", "")))
    return z


def waehle(kandidaten):
    """kandidaten: Liste (handle, tore, info) mit info = dict(bestellungen, google_behalten, bilder, preis). Bester = alle Tore bestanden; Rang: Bestellungen,
    Tag google-behalten, Bilder, niedrigster Preis, Handle. → handle oder None."""
    gut = [k for k in kandidaten if all(t[1] for t in k[1])]
    if not gut:
        return None
    gut.sort(key=lambda k: (-k[2]["bestellungen"], not k[2]["google_behalten"], -k[2]["bilder"], k[2]["preis"], k[0]))
    return gut[0][0]


def zurueck_pruefen(live_text, stand):
    """Rückweg-Schutz: nur wenn die Live-Datei noch genau unserem Nachher-Stand entspricht. → (ok, Grund)."""
    if sha(live_text) != stand["nachher_sha256"]:
        return False, "die Live-Datei hat sich seit unserem Tausch verändert (Prüfsumme weicht ab)"
    return True, "Live-Datei = Nachher-Stand"


# ----------------------------------------------------------------------------- Shopify (lesend, ausser schreiben)
def _gql():
    import shop_gql
    return shop_gql.gql


def theme_main(gql):
    d = gql("{ themes(first:5, roles:[MAIN]){ nodes{ id name role } } }")
    n = (d.get("data") or {}).get("themes", {}).get("nodes", [])
    if len(n) != 1:
        raise SystemExit(f"⛔ erwartet genau ein Live-Theme, gefunden {len(n)}")
    return n[0]


def datei_lesen(gql, tid, name):
    d = gql("query($id:ID!,$f:[String!]){ theme(id:$id){ files(filenames:$f){ nodes{ filename checksumMd5 updatedAt body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }",
            {"id": tid, "f": [name]})
    n = (((d.get("data") or {}).get("theme") or {}).get("files") or {}).get("nodes") or []
    if not n or not n[0].get("body"):
        raise SystemExit(f"⛔ {name} im Theme nicht lesbar: {d.get('errors')}")
    return {"content": n[0]["body"]["content"], "md5": n[0]["checksumMd5"], "updated": n[0]["updatedAt"]}


def datei_schreiben(gql, tid, name, text):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$id, files:$files){ upsertedThemeFiles{ filename } userErrors{ field message } } }",
            {"id": tid, "files": [{"filename": name, "body": {"type": "TEXT", "value": text}}]})
    ue = ((r.get("data") or {}).get("themeFilesUpsert") or {}).get("userErrors")
    if r.get("errors") or ue:
        raise SystemExit(f"⛔ Schreiben fehlgeschlagen: {r.get('errors') or ue}")


def zuruecklesen(gql, tid, name, soll_text, versuche=5, warte=4):
    """Shopify liefert direkt nach dem Upsert teils noch die alte Datei (Lehre 23.09.2026) → bis zu 5× lesen."""
    f = None
    for _ in range(versuche):
        time.sleep(warte)
        f = datei_lesen(gql, tid, name)
        if f["content"] == soll_text:
            return f, True
    return f, False


PRODUKT_FELDER = ("id handle title status productType tags descriptionHtml seo{ title description } featuredMedia{ id } "
                  "media(first:50){ nodes{ mediaContentType } } resourcePublicationsV2(first:30){ nodes{ isPublished publication{ name } } } "
                  "variants(first:50){ nodes{ sku price availableForSale } }")


def produkte(gql, handles):
    handles = list(handles)
    deklar = ",".join(f"$h{i}:String!" for i in range(len(handles)))
    teile = " ".join("p%d: productByIdentifier(identifier:{handle:$h%d}){ %s }" % (i, i, PRODUKT_FELDER) for i in range(len(handles)))
    d = gql("query(" + deklar + "){ " + teile + " }", {f"h{i}": h for i, h in enumerate(handles)})
    if not d.get("data"):
        raise SystemExit(f"⛔ Produkte nicht lesbar: {d.get('errors')}")
    return {h: d["data"].get(f"p{i}") for i, h in enumerate(handles)}


def bestellungen_lesen(gql):
    q = ("query($after:String){ orders(first:100, after:$after, sortKey:CREATED_AT, reverse:true){ pageInfo{ hasNextPage endCursor } "
         "nodes{ name cancelledAt test lineItems(first:40){ nodes{ product{ id } } } } } }")
    out, after = [], None
    while True:
        d = gql(q, {"after": after})
        if not d.get("data"):
            raise SystemExit(f"⛔ Bestellungen nicht lesbar: {d.get('errors')}")
        o = d["data"]["orders"]
        out += o["nodes"]
        if not o["pageInfo"]["hasNextPage"]:
            return out
        after = o["pageInfo"]["endCursor"]


def _zeilen(pfad):
    try:
        with open(os.path.join(REPO, pfad), encoding="utf-8") as f:
            return [z.rstrip("\n").split("\t") for z in f if z.strip()]
    except OSError:
        return []


def _datum(epoch):
    try:
        return time.strftime("%d.%m.%Y %H:%M UTC", time.gmtime(int(epoch)))
    except (TypeError, ValueError, OverflowError):
        return "?"


_SCHAUFENSTER = {}


def _schaufenster_ids():
    """GMC-Schaufenster-Abgewählte (fail-closed: wirft bei unlesbarem/altem Manifest), einmal je Prozess gelesen."""
    if "ids" not in _SCHAUFENSTER:
        import google_sperrliste as gs
        _SCHAUFENSTER["ids"] = gs.schaufenster_ids(fetch=False)
    return _SCHAUFENSTER["ids"]


def beleg_lesen(p):
    """Belege aus den Ledgern der Wächter (nur Lesen, JE LEDGER ZÄHLT DIE LETZTE ZEILE): Versand CH, nicht-versendbar-Liste, Lager, Google-Kanal."""
    h, gid = p["handle"], p["id"]
    ch = None
    letzte = None
    for z in _zeilen("dropship/_besuchte_seiten_geprueft.tsv"):
        if z and z[0] == h and len(z) >= 4:
            letzte = z
    if letzte and letzte[2] == "ja":
        ch = "Versand CH geprüft " + _datum(letzte[1]) + " (_besuchte_seiten_geprueft: ja, " + letzte[3] + ")"
    if letzte is None:
        for z in _zeilen("dropship/_cj_versand_ch_pruef.txt"):
            if z and z[0] == h and len(z) >= 5:
                letzte = z
        if letzte and letzte[4] == "ok":
            ch = f"Versand CH geprüft (_cj_versand_ch_pruef: ok, {letzte[2]} Optionen, ab USD {letzte[3]})"
    nicht = any(z and z[0] == gid for z in _zeilen("dropship/_cj_versand_ch.txt"))
    lager = None
    for z in _zeilen("dropship/_cj_lager.tsv"):
        if z and z[0] == gid and len(z) >= 3:
            lager = (z[1], z[2])
    google, grund = False, ""
    try:
        import google_sperrliste as gs
        pubs = {n["publication"]["name"]: n["isPublished"] for n in p.get("resourcePublicationsV2", {}).get("nodes", [])}
        ab = gs.id_zahl(gid) in _schaufenster_ids()
        gesperrt = not gs.darf_zu_google(gid, p.get("tags", []))
        google = bool(pubs.get("Google & YouTube")) and not ab and not gesperrt
        grund = ("Veröffentlichung «Google & YouTube» " + ("ja" if pubs.get("Google & YouTube") else "NEIN") + ", GMC-Schaufenster-abgewählt: " + ("JA" if ab else "nein")
                 + ", Sperrliste/Tag: " + ("JA" if gesperrt else "nein"))
    except Exception as e:  # noqa: BLE001 — fail-closed: unklar = nicht bestanden
        grund = f"unklar ({type(e).__name__}: {e})"
    return {"ch": ch, "cj_nicht_versendbar": nicht, "google": google, "google_grund": grund,
            "lager": ("CJ-Bestand «" + lager[1] + "» " + _datum(lager[0])) if lager else "kein Lagerabgleich"}


def kandidaten_lesen(gql, extra=()):
    """Alle Uhren mit mindestens einer Bestellung (+ extra Handles) mit allen Toren."""
    best = bestell_zaehler(bestellungen_lesen(gql))
    # Produkt-GIDs der bestellten Uhren (Handle über Bestellpositionen nicht nötig: zweite Abfrage über die GIDs)
    ids = list(best.keys())
    handles = []
    for i in range(0, len(ids), 40):
        teil = ids[i:i + 40]
        d = gql("query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id handle productType tags } } }", {"ids": teil})
        for n in (d.get("data") or {}).get("nodes", []):
            if n and ("uhr" in n["tags"] or n["productType"] == "Uhren"):
                handles.append(n["handle"])
    for h in extra:
        if h not in handles:
            handles.append(h)
    return best, handles


def pruefen_kandidaten(gql, stops, best, handles):
    prods = produkte(gql, handles)
    out = []
    for h in handles:
        p = prods.get(h)
        if not p:
            out.append((h, [("a", False, "Produkt nicht gefunden")], {"bestellungen": 0, "google_behalten": False, "bilder": 0, "preis": 0.0}, None, {}))
            continue
        b = beleg_lesen(p)
        t = tore(p, best, stops, b)
        info = {"bestellungen": len(best.get(p["id"], [])), "google_behalten": "google-behalten" in p["tags"],
                "bilder": sum(1 for m in p["media"]["nodes"] if m["mediaContentType"] == "IMAGE"), "preis": min(float(v["price"]) for v in p["variants"]["nodes"])}
        out.append((h, t, info, p, b))
    return out


def drucke_kandidaten(erg):
    for h, t, info, p, b in erg:
        gut = all(x[1] for x in t)
        print(("✅ " if gut else "✖  ") + h + (f"  [{p['title']}]" if p else ""))
        for k, ok, bel in t:
            print(f"     {'✓' if ok else '✗'} {k:7s} {bel}")
        if b and b.get("lager"):
            print(f"       (Info) {b['lager']}")


# ----------------------------------------------------------------------------- Läufe
def status_liste(gql, handles, stops):
    prods = produkte(gql, handles)
    zeilen, alle_ok = [], True
    for i, h in enumerate(handles, 1):
        p = prods.get(h)
        if not p:
            zeilen.append(f"  {i}. {h}: NICHT GEFUNDEN")
            alle_ok = False
            continue
        ok, grund = karte_gezeigt(p, stops)
        alle_ok &= ok
        google = any(n["publication"]["name"] == "Google & YouTube" and n["isPublished"] for n in p["resourcePublicationsV2"]["nodes"])
        zeilen.append(f"  {i}. {'✓' if ok else '✗'} {p['status']:7s} {h}  ({grund}; Google-Kanal {'ja' if google else 'nein'})")
    return zeilen, alle_ok


def messen():
    gql = _gql()
    th = theme_main(gql)
    f = datei_lesen(gql, th["id"], DATEI)
    li = datei_lesen(gql, th["id"], LIQUID)
    stops = stops_aus_liquid(li["content"])
    handles, _ = hero_liste(f["content"])
    print(f"Live-Theme: {th['name']} ({th['id']}) · {DATEI} md5 {f['md5']} sha256 {sha(f['content'])[:16]}… geändert {f['updated']}")
    print(f"Hero-Liste ({len(handles)} Handles), Stopp-Tags aus der Liquid: {len(stops)}")
    zeilen, ok = status_liste(gql, handles, stops)
    print("\n".join(zeilen))
    print(f"→ {sum(1 for z in zeilen if '✓' in z)} von {len(handles)} Handles werden als Karte gezeigt")
    hin = "" if deckel_vorhanden(li["content"]) else grenze_hinweis(len(handles), rot_max_aus_liquid(li["content"]))
    if hin:
        print("⚠️ " + hin)
    best, hs = kandidaten_lesen(gql)
    erg = pruefen_kandidaten(gql, stops, best, hs)
    print(f"\nUhren mit mindestens einer Bestellung: {len(hs)}")
    drucke_kandidaten(erg)
    wahl = waehle([(h, t, info) for h, t, info, _p, _b in erg])
    print(f"\nBESTER nach Regel: {wahl or '— keiner besteht alle Tore'}")
    neu = os.environ.get("HERO_NEU") or NEU_STANDARD
    print(f"Geplanter Ersatz an Platz {PLATZ + 1}: {neu}" + ("  (= Bester)" if neu == wahl else "  (⚠️ weicht vom Besten ab)"))
    try:
        neu_text = tausche(f["content"], ALT, neu)
        d = zeilen_diff(f["content"], neu_text)
        print(f"Diff (Trockenlauf), {len(d) // 2} Zeile geändert; JSON gültig; neue Prüfsumme {sha(neu_text)[:16]}…")
        for z in d:
            print("   " + z.strip())
    except ValueError as e:
        print(f"Diff nicht möglich: {e}")
    return 0


def tauschen():
    scharf = os.environ.get("SCHARF") == "1"
    neu = os.environ.get("HERO_NEU") or NEU_STANDARD
    gql = _gql()
    th = theme_main(gql)
    f = datei_lesen(gql, th["id"], DATEI)
    li = datei_lesen(gql, th["id"], LIQUID)
    stops = stops_aus_liquid(li["content"])
    best, hs = kandidaten_lesen(gql, extra=[neu])
    erg = {h: (t, p) for h, t, _i, p, _b in pruefen_kandidaten(gql, stops, best, [neu])}
    t, p = erg[neu]
    for k, ok, bel in t:
        print(f"  {'✓' if ok else '✗'} {k:7s} {bel}")
    if not all(x[1] for x in t):
        print(f"⛔ «{neu}» besteht nicht alle Tore — nichts geschrieben")
        return 4
    try:
        neu_text = tausche(f["content"], ALT, neu)
    except ValueError as e:
        print(f"⛔ {e} — nichts geschrieben")
        return 3
    if not scharf:
        print(f"TROCKENLAUF: würde {DATEI} schreiben ({len(f['content'])} → {len(neu_text)} Zeichen), Sicherung nach {os.path.relpath(SICHERUNG, REPO)}. SCHARF=1 setzen zum Schreiben.")
        return 0
    os.makedirs(os.path.dirname(SICHERUNG), exist_ok=True)
    if not os.path.exists(SICHERUNG):
        with open(SICHERUNG, "w", encoding="utf-8", newline="") as w:
            w.write(f["content"])
    with open(SICHERUNG, encoding="utf-8", newline="") as r:
        if r.read() != f["content"]:
            print("⛔ Die vorhandene Sicherung weicht von der Live-Datei ab (jemand hat templates/index.json seit der Sicherung geändert) — nichts geschrieben")
            return 3
    vorher = {"sha256": sha(f["content"]), "md5": f["md5"], "geaendert": f["updated"]}
    datei_schreiben(gql, th["id"], DATEI, neu_text)
    back, gleich = zuruecklesen(gql, th["id"], DATEI, neu_text)
    handles2, _ = hero_liste(back["content"])
    stand = {"zeit": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "theme_id": th["id"], "theme_name": th["name"], "datei": DATEI, "platz": PLATZ + 1,
             "handle_alt": ALT, "handle_neu": neu, "vorher_sha256": vorher["sha256"], "vorher_md5": vorher["md5"], "nachher_sha256": sha(back["content"]),
             "nachher_md5": back["md5"], "sicherung": os.path.relpath(SICHERUNG, REPO), "zurueckgelesen_identisch": gleich}
    with open(STAND, "w", encoding="utf-8") as w:
        json.dump(stand, w, ensure_ascii=False, indent=1)
        w.write("\n")
    print(f"GESCHRIEBEN {DATEI}: vorher sha256 {vorher['sha256'][:16]}… → nachher {stand['nachher_sha256'][:16]}… · zurückgelesen identisch: {gleich}")
    print(f"Hero-Liste live ({len(handles2)}): Platz {PLATZ + 1} = {handles2[PLATZ]}")
    return 0 if gleich and handles2[PLATZ] == neu else 5


def pruefen():
    gql = _gql()
    th = theme_main(gql)
    f = datei_lesen(gql, th["id"], DATEI)
    li = datei_lesen(gql, th["id"], LIQUID)
    stops = stops_aus_liquid(li["content"])
    handles, _ = hero_liste(f["content"])
    neu = os.environ.get("HERO_NEU") or NEU_STANDARD
    zeilen, alle_ok = status_liste(gql, handles, stops)
    print(f"Live-Theme {th['name']} · {DATEI} md5 {f['md5']} geändert {f['updated']}")
    print("\n".join(zeilen))
    platz_ok = len(handles) == 9 and handles[PLATZ] == neu
    print(f"Platz {PLATZ + 1} = {handles[PLATZ] if len(handles) > PLATZ else '—'} → {'✓' if platz_ok else '✗ erwartet ' + neu}; {len(handles)} Handles; alle gezeigt: {'✓' if alle_ok else '✗'}")
    hin = "" if deckel_vorhanden(li["content"]) else grenze_hinweis(len(handles), rot_max_aus_liquid(li["content"]))
    if hin:
        print("⚠️ Hinweis (ändert den Exit-Code nicht): " + hin)
    return 0 if (alle_ok and platz_ok) else 1


def zurueck():
    scharf = os.environ.get("SCHARF") == "1"
    nur_handle = "--nur-handle" in sys.argv
    if not os.path.exists(STAND):
        print("⛔ kein Stand (dropship/hero-herrenuhr-0712/stand.json) — es wurde nichts getauscht")
        return 3
    stand = json.load(open(STAND, encoding="utf-8"))
    gql = _gql()
    th = theme_main(gql)
    if th["id"] != stand["theme_id"]:
        print(f"⛔ Das Live-Theme ist ein anderes als beim Tausch ({th['id']} statt {stand['theme_id']}) — nichts geschrieben")
        return 3
    f = datei_lesen(gql, th["id"], DATEI)
    if nur_handle:
        try:
            text = tausche(f["content"], stand["handle_neu"], stand["handle_alt"])
        except ValueError as e:
            print(f"⛔ {e} — nichts geschrieben")
            return 3
        ziel = f"nur Platz {PLATZ + 1}: «{stand['handle_neu']}» → «{stand['handle_alt']}»"
    else:
        with open(SICHERUNG, encoding="utf-8", newline="") as r:
            text = r.read()
        if sha(text) != stand["vorher_sha256"]:
            print("⛔ Die Sicherungsdatei stimmt nicht mehr mit der Prüfsumme im Stand überein — nichts geschrieben")
            return 3
        ok, grund = zurueck_pruefen(f["content"], stand)
        if not ok:
            print(f"⛔ {grund} — nichts überschrieben. Nur den Platz zurücksetzen: SCHARF=1 python3 automation/hero_herrenuhr_0712.py --zurueck --nur-handle")
            return 3
        ziel = "ganze Datei aus der Sicherung"
    if not scharf:
        print(f"TROCKENLAUF Rückweg ({ziel}). SCHARF=1 setzen zum Schreiben.")
        return 0
    datei_schreiben(gql, th["id"], DATEI, text)
    back, gleich = zuruecklesen(gql, th["id"], DATEI, text)
    handles, _ = hero_liste(back["content"])
    stand["zurueckgesetzt"] = {"zeit": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "art": "nur-handle" if nur_handle else "datei", "sha256": sha(back["content"])}
    with open(STAND, "w", encoding="utf-8") as w:
        json.dump(stand, w, ensure_ascii=False, indent=1)
        w.write("\n")
    print(f"RÜCKWEG geschrieben ({ziel}); zurückgelesen identisch: {gleich}; Platz {PLATZ + 1} = {handles[PLATZ]}")
    return 0 if gleich else 5


# ----------------------------------------------------------------------------- Selbsttest (offline)
FIXTUR_INDEX = '''/*
 * ------------------------------------------------------------
 * IMPORTANT: The contents of this file are auto-generated.
 * ------------------------------------------------------------
 */
{
  "sections": {
    "luxe_home": {
      "type": "luxe-edit-home",
      "settings": {
        "home_feature_products": [
          "keramik-vorratsdose-fur-die-kuche-886976"
        ],
        "home_hero_products": [
          "mini-projektor-1080p-yg300-kompakt-leicht-e96804",
          "thermo-strumpfhose-mit-fleece-futter-065536",
          "nibosi-herrenuhr-wasserdicht-kalender-quarz-867614",
          "dreifach-led-makeup-spiegel-mit-usb-ladefunkti-605600",
          "winterschlupfer-702976",
          "smartwatch-fur-damen-mit-bluetooth-telefonie-645200",
          "magnetisches-kabelloses-ladegerat-fur-handy-613400",
          "kurze-kapuzenjacke-mit-fellkragen-626300",
          "herzliches-liebespaar-statue-kunstharz-deko-797440"
        ],
        "more_products": [
          "led-leucht-brustgeschirr-reissfest-933632"
        ],
        "hero_scroll_enabled": true
      }
    },
    "luxe_reviews": {
      "type": "luxe-home-reviews",
      "settings": {}
    }
  },
  "order": [
    "luxe_home",
    "luxe_reviews"
  ]
}'''

# Echte Produkttexte vom 07.12.2026 (öffentliche Shop-Texte, keine Personendaten)
T_EXQUISITE = ("Diese exquisite Herren Quarzuhr vereint Stil und Funktionalität in einem zeitlosen Design. Mit einem Gehäusedurchmesser von 43 mm und einer Dicke von 11 mm ist sie ein markantes "
               "Accessoire am Handgelenk. Das 22 mm breite Armband und die Gesamtlänge von 220 mm sorgen für einen angenehmen Tragekomfort. Die Uhr ist in verschiedenen ansprechenden Farbvarianten "
               "erhältlich, darunter „2519 All Black Silver Nails“, „2519 All Gold Black Surface“, „2519 All Gold Blue Surface“ und „2519 Stainless Steel Blue Surface“. Das Gehäuse und der Uhrenboden "
               "aus hochwertigem Edelstahl garantieren Langlebigkeit und Robustheit. Produktdetails Dicke: 11 mm Material: Metall Gewicht: ca. 127 g Durchmesser: 43MM Stil: Casual Für: Herren "
               "Stromversorgung: Batterie/Akku 🛡️ Sorglos shoppen: ✅ Geprüfte Angaben · 🚚 Lieferung 10–20 Werktage · 🔄 30 Tage Rückgabe · 🇨🇭 Schweizer Shop · 💳 TWINT, Karte & Klarna.")
T_MONDPHASE = ("Das Gehäuse besteht aus Zinklegierung, über dem Zifferblatt liegt mineralverstärktes Glas. Der Wasserschutz ist mit 30 Meter angegeben. Der Stil der Uhr ist Business. "
               "Produktdetails Uhrwerk: Quarz Wasserdichtigkeit: 30 m (nur spritzwassergeschützt, nicht zum Schwimmen) Stil: Business")
T_STAHLBAND = ("Die Uhr ist bis 30 Meter wasserdicht, was sie alltagstauglich macht. Das zeichnet es aus Quarzwerk für präzise Zeitanzeige Wasserdichtigkeit bis 30 Meter Leuchtfunktion")
T_TASCHENUHR = ("Diese mechanische Taschenuhr im Antik-Stil vereint zeitlose Eleganz mit präziser Technik. Das Gehäuse aus Legierung und das Zifferblatt mit römischen Ziffern verleihen ihr einen klassischen Look. "
                "Die Zwiebelkrone ermöglicht eine einfache Bedienung und unterstreicht das historische Design.")


def _prod(handle, titel, text, tags, preise=("23.90",), medien=8, status="ACTIVE", pubs=("Online Store", "Google & YouTube"), sku="CJNS220155701AZ", verfuegbar=True, seo=("", "")):
    return {"id": "gid://shopify/Product/" + str(abs(hash(handle)) % 10 ** 10), "handle": handle, "title": titel, "status": status, "tags": list(tags), "descriptionHtml": "<p>" + text + "</p>",
            "seo": {"title": seo[0], "description": seo[1]}, "featuredMedia": {"id": "m1"} if medien else None,
            "media": {"nodes": [{"mediaContentType": "IMAGE"}] * medien},
            "resourcePublicationsV2": {"nodes": [{"isPublished": True, "publication": {"name": n}} for n in pubs]},
            "variants": {"nodes": [{"sku": sku, "price": p, "availableForSale": verfuegbar} for p in preise]}}


def erster(liste):
    return liste[0] if liste else ""


def selbsttest(leise=False):
    fehler = []

    def ok(b, t):
        if not b:
            fehler.append(t)

    def wirft(f, teil, t):
        try:
            f()
        except ValueError as e:
            ok(teil in str(e), f"{t}: falsche Meldung ({e})")
            return
        except Exception as e:  # noqa: BLE001
            fehler.append(f"{t}: falsche Ausnahme {type(e).__name__}")
            return
        fehler.append(f"{t}: keine Ausnahme")

    # --- Tausch
    neu = "exquisite-herren-quarzuhr-604500"
    text = FIXTUR_INDEX
    t2 = tausche(text, ALT, neu)
    h2, d2 = hero_liste(t2)
    h1, _ = hero_liste(text)
    ok(len(h2) == 9 and h2[2] == neu, "Platz 3 trägt den Ersatz")
    ok([x for i, x in enumerate(h2) if i != 2] == [x for i, x in enumerate(h1) if i != 2], "die übrigen 8 Handles bleiben in Reihenfolge")
    ok(t2.replace(neu, ALT) == text, "ausser dem einen Handle ist die Datei Byte für Byte gleich (Kopfkommentar eingeschlossen)")
    zd = zeilen_diff(text, t2)
    ok(len(zd) == 2 and zd[0].startswith("-") and zd[1].startswith("+") and ALT in zd[0] and neu in zd[1], f"genau eine Zeile geändert ({zd})")
    ok(t2.startswith("/*") and json.loads(t2[t2.index("{\n"):]) is not None, "Kopfkommentar bleibt, JSON gültig")
    wirft(lambda: tausche(text, "winterschlupfer-702976", neu), "ist nicht", "falscher Handle an Platz 3 wird abgelehnt")
    wirft(lambda: tausche(text, ALT, "winterschlupfer-702976"), "schon vor", "Ersatz schon in der Hero-Liste wird abgelehnt")
    wirft(lambda: tausche(text, ALT, "led-leucht-brustgeschirr-reissfest-933632"), "schon vor", "Ersatz schon an anderer Stelle der Datei wird abgelehnt")
    wirft(lambda: tausche(text, ALT, "a\\nb"), "Gegenprobe", "Handle mit Sonderzeichen (Backslash) wird abgelehnt")
    wirft(lambda: tausche(text.replace('"more_products": [\n          "led-leucht', '"more_products": [\n          "' + ALT + '",\n          "led-leucht'), ALT, neu), "genau einmal", "Handle zweimal in der Datei wird abgelehnt")
    wirft(lambda: tausche(text, ALT, neu, platz=3), "ist nicht", "falscher Platz wird abgelehnt")
    wirft(lambda: hero_liste(text.replace('"home_hero_products"', '"x_hero"')), "genau einer Section", "ohne Hero-Einstellung → Fehler")
    ok(tausche(t2, neu, ALT) == text, "Rückwärts-Tausch stellt die Fixtur wieder her")
    if os.path.exists(SICHERUNG):
        s = open(SICHERUNG, encoding="utf-8", newline="").read()
        hs, _ = hero_liste(s)
        ok(len(hs) == 9 and hs[2] == ALT, "echte Sicherung: 9 Handles, Platz 3 = alter Eintrag")
        ok(hero_liste(tausche(s, ALT, neu))[0][2] == neu, "echte Sicherung lässt sich tauschen")
    # --- Tor (c)
    ok(text_befunde("Exquisite Herren Quarzuhr", T_EXQUISITE, "Exquisite Herren Quarzuhr | LuxeStyle CH", "Diese exquisite Herren Quarzuhr vereint Stil. Gehäusedurchmesser: 43 mm.") == [], "Exquisite: sauber (kein Wasser, keine Marke)")
    ok(text_befunde("Mechanische Taschenuhr im Antik-Stil", T_TASCHENUHR) == [], "Taschenuhr: sauber")
    ok(any("Wasser" in b for b in text_befunde("Herrenuhr mit Mondphase", T_MONDPHASE)), "Mondphase: Wasserwert in der Beschreibung wird gefunden")
    ok(any("Wasser" in b for b in text_befunde("Herren-Quarzuhr", T_STAHLBAND)), "Stahlband: «wasserdicht» wird gefunden")
    b = text_befunde("NIBOSI Herrenuhr – Wasserdicht, Kalender, Quarz", "<p>schlank</p>")
    ok(any("Markenname" in x for x in b) and any("Wasseraussage in Titel" in x for x in b) and any("Grossbuchstaben" in x for x in b), "NIBOSI-Titel: Marke, Wasser und Grosswort")
    ok(any("Markenname" in x for x in text_befunde("Quarzuhr", "Die Chenxi Herrenuhr zeigt das Datum.")), "Marke im Text wird gefunden")
    ok(erster(text_befunde("Quarzuhr", "Datum 3 ATM Sportuhr")).startswith("Wasseraussage"), "«3 ATM» wird gefunden")
    ok(erster(text_befunde("Quarzuhr", "Schutzklasse IP67 laut Datenblatt")).startswith("Wasseraussage"), "«IP67» wird gefunden")
    ok(text_befunde("Quarzuhr", "Armbandbreite 22 mm, Gewicht 127 g, Durchmesser 43 mm") == [], "Masse ohne Wasserbezug sind sauber (kein «bar»/«IP» in «Armband»)")
    ok(erster(text_befunde("Quarzuhr", "Wasserschutz nicht angegeben", "", "")).startswith("Wasseraussage"), "auch die Verneinung nennt Wasser → nicht für den Hero")
    # --- Tore a..d, Ränge
    stops = ["google-policy-flag", "nicht-live", "rueckhol", "-raus-", "nicht-versendbar", "adult"]
    best = {}
    p = _prod("exquisite-herren-quarzuhr-604500", "Exquisite Herren Quarzuhr", T_EXQUISITE, ["cj-real", "herren", "uhr", "rueckhol-0907", "google-behalten"], preise=("23.90", "25.90"))
    best[p["id"]] = ["#1053"]
    beleg = {"ch": "Versand CH geprüft", "cj_nicht_versendbar": False, "google": True, "google_grund": "ok"}
    t = tore(p, best, stops, beleg)
    ok(all(x[1] for x in t), f"Exquisite besteht alle Tore ({[x[0] for x in t if not x[1]]})")
    ok(karte_gezeigt(p, stops, gepinnt=True)[0] and not karte_gezeigt(p, stops, gepinnt=False)[0], "Tag rueckhol-0907 sperrt Pins nicht, normale Karten schon")
    q = _prod("x", "Exquisite Herren Quarzuhr", T_EXQUISITE, ["cj-real", "herren", "nicht-live"]); best[q["id"]] = ["#1"]
    ok(not tore(q, best, stops, beleg)[0][1], "Stopp-Tag «nicht-live» → Tor a rot")
    ok(not karte_gezeigt(_prod("x", "t", "t", ["cj-real", "nicht-fuer-bewerben-x"]), stops)[0], "Tag «nicht-…bewerben» → keine Karte")
    ok(not karte_gezeigt(_prod("x", "t", "t", ["cj-real"], status="DRAFT"), stops)[0], "DRAFT → keine Karte")
    ok(not karte_gezeigt(_prod("x", "t", "t", ["cj-real"], pubs=("Google & YouTube",)), stops)[0], "ohne Online Store → keine Karte")
    ok(not karte_gezeigt(_prod("x", "t", "t", ["cj-real"], verfuegbar=False), stops)[0], "ausverkauft → keine Karte")
    ok(not karte_gezeigt(_prod("x", "t", "t", ["cj-real"], medien=0), stops)[0], "ohne Titelbild → keine Karte")
    ok(not [x for x in tore(_prod("x", "t Herren", "t", ["cj-real", "herren"], sku="ABC-1"), best, stops, beleg) if x[0] == "b"][0][1], "SKU ohne CJ-Präfix → Tor b rot")
    ok(not [x for x in tore(p, best, stops, dict(beleg, ch=None)) if x[0] == "b"][0][1], "Versand CH nicht belegt → Tor b rot")
    ok(not [x for x in tore(p, best, stops, dict(beleg, cj_nicht_versendbar=True)) if x[0] == "b"][0][1], "in _cj_versand_ch.txt → Tor b rot")
    ok(not [x for x in tore(p, {}, stops, beleg) if x[0] == "d"][0][1], "ohne Bestellung → Tor d rot")
    ok(not [x for x in tore(dict(p, tags=p["tags"] + ["swiss-aufdruck"]), best, stops, beleg) if x[0] == "c"][0][1], "Tag swiss-aufdruck → Tor c rot")
    ok(not [x for x in tore(dict(p, tags=p["tags"] + ["marken-pruefen"]), best, stops, beleg) if x[0] == "c"][0][1], "Tag marken-pruefen → Tor c rot")
    ok(not [x for x in tore(_prod("t", "Mechanische Taschenuhr", "t", ["cj-real", "uhr"]), best, stops, beleg) if x[0] == "Herren"][0][1], "Taschenuhr ohne Herren-Merkmal → Tor Herren rot")
    ok(not [x for x in tore(_prod("t", "Herrenuhr", "t", ["cj-real", "herren"], medien=1), best, stops, beleg) if x[0] == "Bilder"][0][1], "1 Bild → Tor Bilder rot")
    ok(not [x for x in tore(_prod("t", "Herrenuhr", "t", ["cj-real", "herren"], preise=("18.90",)), best, stops, beleg) if x[0] == "Preis"][0][1], "CHF 18.90 → Tor Preis rot")
    ok(not [x for x in tore(p, best, stops, dict(beleg, google=False)) if x[0] == "Google"][0][1], "nicht im Google-Kanal → Tor Google rot")
    k = [("a", [("a", True, "")], {"bestellungen": 1, "google_behalten": False, "bilder": 10, "preis": 28.9}),
         ("b", [("a", True, "")], {"bestellungen": 1, "google_behalten": True, "bilder": 8, "preis": 23.9}),
         ("c", [("a", False, "")], {"bestellungen": 5, "google_behalten": True, "bilder": 9, "preis": 10.0})]
    ok(waehle(k) == "b", "Rang: mehr Bestellungen zählt nur bei bestandenen Toren, dann Tag google-behalten")
    ok(waehle([k[2]]) is None, "kein Kandidat besteht → None")
    # --- Bestellungen
    o = [{"name": "#1", "cancelledAt": None, "test": False, "lineItems": {"nodes": [{"product": {"id": "A"}}, {"product": None}]}},
         {"name": "#2", "cancelledAt": "2026-12-01", "test": False, "lineItems": {"nodes": [{"product": {"id": "B"}}]}},
         {"name": "#3", "cancelledAt": None, "test": True, "lineItems": {"nodes": [{"product": {"id": "C"}}]}},
         {"name": "#4", "cancelledAt": None, "test": False, "lineItems": {"nodes": [{"product": {"id": "A"}}, {"product": {"id": "A"}}]}}]
    z = bestell_zaehler(o)
    ok(z == {"A": ["#1", "#4"]}, f"Bestellungen: storniert/Test zählen nicht, gelöschtes Produkt stört nicht, Doppelposition einmal ({z})")
    # --- 20-Handles-Grenze von all_products
    ok(rot_max_aus_liquid("{% if lx_rot_taken < 12 and lx_rot_ok != blank %}") == 12 and rot_max_aus_liquid("nichts") is None, "Höchstzahl wechselnder Karten aus der Liquid gelesen")
    g = grenze_hinweis(9, 12)
    ok("21 Handles" in g and "20 verschiedene" in g and "21. Karte" in g, f"9 Pins + 12 wechselnde: Hinweis auf die Grenze ({g})")
    ok(grenze_hinweis(8, 12) == "" and grenze_hinweis(9, 11) == "", "bis 20 Handles kein Hinweis")
    ok(grenze_hinweis(9, None) != "", "Höchstzahl unbekannt → Hinweis statt Schweigen")
    ok(deckel_vorhanden("LX-TREND-LIMIT20-0812 {% for lx_trend_handle in lx_trend_handles limit: 20 %}") and not deckel_vorhanden("{% for lx_trend_handle in lx_trend_handles %}")
       and not deckel_vorhanden("LX-TREND-LIMIT20-0812") and not deckel_vorhanden(None), "Deckel (Marke + limit: 20) erkannt, ohne eines von beiden nicht")
    # --- Liquid
    ok(stops_aus_liquid("{% assign lx_trend_stops = 'a,b-c,rueckhol' | split: ',' %}") == ["a", "b-c", "rueckhol"], "Stopp-Tags aus der Liquid gelesen")
    wirft(lambda: stops_aus_liquid("nichts"), "nicht gefunden", "fehlende Stopp-Liste → Fehler statt Raten")
    # --- Rückweg-Schutz
    stand = {"nachher_sha256": sha(t2)}
    ok(zurueck_pruefen(t2, stand)[0], "Rückweg: Live = Nachher-Stand → erlaubt")
    ok(not zurueck_pruefen(t2 + " ", stand)[0], "Rückweg: Live verändert → verweigert")
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    if not leise:
        print("SELBSTTEST OK")
    return 0


# ---- MUTATIONSPROBE (alles darunter wird für die Mutanten NICHT mitgezählt; alle Muster stehen im Code darüber)
MUTATIONEN = [
    ("Platzprüfung entfernt", "if platz >= len(handles) or handles[platz] != alt:", "if False:"),
    ("Neu-schon-in-Datei-Prüfung entfernt", "if '\"' + neu + '\"' in text:", "if False:"),
    ("Einmal-in-Datei-Prüfung entfernt", "if text.count('\"' + alt + '\"') != 1:", "if False:"),
    ("Gegenprobe der Liste entfernt", "if h2 != soll:", "if False:"),
    ("Platz 3 → Platz 4", "PLATZ = 2 ", "PLATZ = 3 "),
    ("Wasser-Muster entschärft", 'WASSER = re.compile(r"wasser|water|', 'WASSER = re.compile(r"zzzzz|water|'),
    ("ATM-Muster entschärft", r"\b\d+\s?-?\s?atm\b|", r"\b\d+\s?-?\s?zzz\b|"),
    ("Marken-Tag-Prüfung entfernt", 'bef += [f"Tag «{t}» (Marken-/Herkunftswächter)" for t in tags if t.lower().startswith(MARKEN_TAGS)]', "bef += []"),
    ("Marke NIBOSI entfernt", 'MARKEN_UHREN = ["nibosi", "lige", "chenxi",', 'MARKEN_UHREN = ["zzzzz", "lige", "zzzzzz",'),
    ("Grosswort-Tor entfernt", "for m in sorted(set(GROSSWORT.findall(titel or \"\"))):", "for m in []:"),
    ("Stornos zählen mit", 'if o.get("cancelledAt") or o.get("test"):', "if False:"),
    ("Rückweg ohne Prüfsumme", "if sha(live_text) != stand[\"nachher_sha256\"]:", "if False:"),
    ("rueckhol sperrt auch Pins", 'not (s == "rueckhol" and gepinnt)', "True"),
    ("Herren-Tor immer grün", 'herren = bool(HERREN_TAGS & set(tags)) or "herren" in (p.get("title") or "").lower()', "herren = True"),
    ("Versand-CH-Beleg nicht verlangt", "b_ok = cj and not beleg.get(\"cj_nicht_versendbar\") and bool(ch)", "b_ok = cj"),
    ("Online-Store-Prüfung entfernt", 'if not pubs.get("Online Store"):', "if False:"),
]


def mutation():
    """Mutationsprobe im Prozess (kein Unterprozess, keine Selbst-Rekursion): jede Schutzbedingung wird einzeln entschärft, der Selbsttest muss rot werden."""
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    code = quelle.split("# ---- MUTATIONSPROBE", 1)[0]
    import contextlib
    import io

    def lauf(src):
        ns = {"__name__": "mutant", "__file__": os.path.abspath(__file__)}
        exec(compile(src, "<mutant>", "exec"), ns)  # noqa: S102 — eigener Quelltext
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                return ns["selbsttest"](leise=True)
        except Exception:  # noqa: BLE001 — ein Mutant, der den Test zum Absturz bringt, ist erkannt
            return 1

    kontrolle = lauf(code)
    print(f"Kontrolle (unveränderter Code): Selbsttest {'grün' if kontrolle == 0 else 'ROT'}")
    if kontrolle != 0:
        return 1
    erkannt, schlecht = 0, []
    for name, alt, neu in MUTATIONEN:
        n = code.count(alt)
        if n != 1:
            schlecht.append(f"{name}: Muster kommt {n}× vor (erwartet 1)")
            continue
        if lauf(code.replace(alt, neu, 1)) != 0:
            erkannt += 1
        else:
            schlecht.append(f"{name}: ÜBERLEBT")
    print(f"Mutationsprobe: {erkannt} von {len(MUTATIONEN)} erkannt")
    for s in schlecht:
        print("  ✗ " + s)
    return 0 if erkannt == len(MUTATIONEN) and not schlecht else 1


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    if "--mutation" in a:
        return mutation()
    if "--pruefen" in a:
        return pruefen()
    if "--zurueck" in a:
        return zurueck()
    if "--tauschen" in a:
        return tauschen()
    return messen()


if __name__ == "__main__":
    sys.exit(main())
