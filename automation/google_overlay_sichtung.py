#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""google_overlay_sichtung.py — «Promotional overlay on image» OHNE Vision-Kontingent: die SITZUNG sichtet die Bilder (02.12.2026).

ANLASS: google_variantenbild_overlay.py urteilt mit Gemini UND einem Zweitprüfer; war Gemini leer (HTTP 402, 02.12.), stand die Klasse
still (11 Produkte). Die Sitzung sah sich die Kontaktbögen selbst an, entschied je Bild und wandte die Änderung über dieselben
Ablauf-Funktionen an (Ledger «begonnen-…», Rückbau bei Fehler, --zurueck-fähig): 28 Bilder an 9 Produkten, alle READY, öffentlich bestätigt.
Dieses Werkzeug macht daraus einen festen Weg: Bögen → Urteile als Datei → Kandidaten ansehen → anwenden.

ABLAUF (schreibt in den Shop nur «anwenden» mit SCHARF=1):
  1. boegen [handle …]        Kontaktbögen (alle Produktbilder nummeriert, Variantenbilder rot mit Variante) nach /tmp/overlay_sichtung/boegen/.
                              Ohne Handle: die Produkte der Klasse aus dropship/_google_feedback_stand.json. DIE PNG ANSEHEN (Read).
  2. kandidaten urteile.json  baut je Eintrag das Bild (textweg | fill | crop | patch), legt es nach /tmp/overlay_sichtung/final/ und je Produkt einen
                              Prüfbogen «Original | Kandidat» nach /tmp/overlay_sichtung/pruef/; druckt den OCR-Rest. AUCH DIE ANSEHEN.
  3. anwenden urteile.json    SCHARF=1: je Eintrag die Varianten umhängen (neues Medium bzw. Tausch), Ledger dropship/_google_variantenbild_overlay.tsv;
                              verlangt die Datei aus Schritt 2 (angewendet wird, was angesehen wurde). Ohne SCHARF nur «würde …».
  Rückweg: SCHARF=1 python3 automation/google_variantenbild_overlay.py --zurueck <handle>

  4. galerie-weg datei.json  LÖSCHT Galeriebilder mit eingebranntem Werbetext/Infografik (05.12.2026: Google las «The new upgrade · EASY TO USE …»,
                              «PRODUCT FEATURES · shop now» in NICHT-Hauptbildern, an denen keine Variante hängt). [{"handle": "…", "media": ["86433", …], "grund": "…"}]
                              Nie das Hauptbild, nie ein Variantenbild, mindestens 2 Bilder bleiben; Rücklesen; Zeile in
                              dropship/_bild_werbetext_entfernt.txt (URL bleibt, Rückholung möglich) UND im Ledger (art «galerie-geloescht»).
                              Ohne SCHARF=1 nur «würde …». Ein gelöschtes ALTES Variantenbild (Spalte alte_media der Zuschnitt-Zeilen) macht --zurueck dafür unmöglich.

urteile.json = Liste von Einträgen; «media» = die letzten Ziffern der Bild-ID aus dem Bogen (muss unter den Medien des Produkts eindeutig sein):
  {"handle": "…", "media": "50480769", "methode": "textweg"}                                        # bild_text_weg.bearbeite (OCR, nur gleichmässiger Grund)
  {"handle": "…", "media": "62811527", "methode": "fill", "region": [0, .74, 1, .97], "pad": 8}      # Text in der Region (Bruchteile) mit Randfarbe füllen
  {"handle": "…", "media": "83561351", "methode": "crop", "box": [0, .27, 1, 1]}                     # Zuschnitt (links, oben, rechts, unten als Bruchteile)
  {"handle": "…", "media": "73728903", "methode": "patch", "quelle": [0, 94, 126, 144], "ziel": [0, 40]}   # Fläche aus dem Bild darüberkopieren (px)
  {"handle": "…", "media": "83659655", "methode": "tausch", "ersatz": "83626887"}                    # Variante zeigt künftig ein anderes Galeriebild
  optional bei textweg/fill/crop/patch: "kor": [{"box": [x0, y0, x1, y1], "farbe_aus": [x0, y0, x1, y1]}]   # Reste im KANDIDATEN (px) übermalen

REGELN (aus der Sichtung 02.12., mit Absicht eng):
  · Text nur löschen, wo er auf gleichmässigem Grund steht (textweg/fill); sonst zuschneiden. Nie den Artikel anfassen; kein Zuschnitt durch das Produkt.
  · OCR-Rest soll 0 sein — Aufdrucke des Artikels selbst (Verpackung, Gravur) darf die Sichtung stehen lassen.
  · Tausch nur gegen ein Bild DERSELBEN Ausführung (Farbe/Modell); sonst zuschneiden.
  · Ist bei der Mehrzahl der Variantenbilder Text/Balken über dem Artikel (Rucksack: 6 von 8), lohnt keine Reparatur: google-gesperrt-fehlalarm
    (Tag + dropship/_merchant_issue_done.txt + automation/google_sperrtags_durchsetzen.py), Onlineshop bleibt.
  · Erst messen, ob die Klasse noch gemeldet wird (google_feedback_wache.py), dann nachlegen: Google braucht Tage, um Bilder neu zu lesen.

  python3 automation/google_overlay_sichtung.py --selbsttest
"""
import io, json, os, statistics, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(REPO, "tools"))
from PIL import Image, ImageDraw, ImageFont

ARBEIT = os.environ.get("SICHTUNG_DIR", "/tmp/overlay_sichtung")
SCHARF = os.environ.get("SCHARF") == "1"
METHODEN = ("textweg", "fill", "crop", "patch", "tausch")
PFLICHT = {"textweg": (), "fill": ("region",), "crop": ("box",), "patch": ("quelle", "ziel"), "tausch": ("ersatz",)}


# ───────────────────────────── reine Teile (ohne Netz) ─────────────────────────────

def finde_medium(medien, kurz):
    """Die eine Media-ID aus «medien», die auf «kurz» endet. ValueError bei keiner oder mehreren."""
    treffer = [m for m in medien if m.endswith(str(kurz))]
    if len(treffer) != 1:
        raise ValueError(f"Bild «{kurz}»: {len(treffer)} Treffer unter den Produktmedien (eindeutig muss es sein)")
    return treffer[0]


def galerie_pruefen(liste):
    """Prüft die Datei für «galerie-weg»: [{handle, media: [Endziffern…], grund?}]. ValueError bei Formfehlern."""
    if not isinstance(liste, list) or not liste:
        raise ValueError("galerie-weg: Liste von Einträgen erwartet")
    for i, e in enumerate(liste):
        if not isinstance(e, dict) or not e.get("handle") or not isinstance(e.get("media"), list) or not e["media"] \
                or not all(isinstance(k, (str, int)) and str(k).strip() for k in e["media"]):
            raise ValueError(f"Eintrag {i}: handle und eine nichtleere media-Liste sind Pflicht")
    return liste


def galerie_plan(alle, hauptbild, an_variante, ziele, mindest=2):
    """Rein: (weg, probleme). Nie das Hauptbild, nie ein Variantenbild, und es müssen mindestens «mindest» Bilder bleiben."""
    weg, probleme = [], []
    for z in ziele:
        if z in weg:
            continue
        if z == hauptbild:
            probleme.append(f"…{z[-8:]} ist das Hauptbild")
        elif z in an_variante:
            probleme.append(f"…{z[-8:]} hängt an einer Variante (erst umhängen/zuschneiden)")
        else:
            weg.append(z)
    if not probleme and len(alle) - len(weg) < mindest:
        probleme.append(f"es blieben nur {len(alle) - len(weg)} Bild(er) (Mindestzahl {mindest})")
    return weg, probleme


def urteile_pruefen(liste):
    """Form der Urteilsdatei prüfen. → Liste der Einträge; ValueError mit Eintrag-Nummer bei Fehlern."""
    if not isinstance(liste, list) or not liste:
        raise ValueError("Urteilsdatei muss eine nicht leere Liste sein")
    for i, e in enumerate(liste, 1):
        if not isinstance(e, dict) or not e.get("handle") or not e.get("media") or e.get("methode") not in METHODEN:
            raise ValueError(f"Eintrag {i}: handle, media und methode ∈ {METHODEN} sind Pflicht")
        for k in PFLICHT[e["methode"]]:
            if k not in e:
                raise ValueError(f"Eintrag {i} ({e['methode']}): «{k}» fehlt")
        if e["methode"] == "crop":
            l, t, r, b = e["box"]
            if not (0 <= l < r <= 1 and 0 <= t < b <= 1):
                raise ValueError(f"Eintrag {i}: crop-box muss 0 ≤ links < rechts ≤ 1 und 0 ≤ oben < unten ≤ 1 sein")
        if e["methode"] == "fill" and not (len(e["region"]) == 4 and all(0 <= x <= 1 for x in e["region"])):
            raise ValueError(f"Eintrag {i}: fill-region = vier Bruchteile 0…1")
    return liste


def schluessel(e):
    return f"{e['handle'][:24]}_{e['media']}"


def median_farbe(im, box):
    px = im.load()
    x0, y0, x1, y1 = box
    w = [px[x, y] for x in range(max(0, x0), min(im.width, x1)) for y in range(max(0, y0), min(im.height, y1))]
    if not w:
        raise ValueError(f"leere Farbfläche {box}")
    return tuple(int(statistics.median([p[c] for p in w])) for c in range(3))


def _ring_farbe(im, box):
    """Randfarbe um eine Box: Median der hellen Ring-Pixel (Text liegt auf hellem Grund), sonst aller."""
    x0, y0, x1, y1 = box
    px = im.load()
    ring = []
    for x in range(max(0, x0 - 4), min(im.width, x1 + 4)):
        for y in list(range(max(0, y0 - 4), y0)) + list(range(y1, min(im.height, y1 + 4))):
            ring.append(px[x, y])
    for y in range(y0, y1):
        for x in list(range(max(0, x0 - 4), x0)) + list(range(x1, min(im.width, x1 + 4))):
            ring.append(px[x, y])
    hell = [p for p in ring if min(p) > 200] or ring
    return tuple(int(statistics.median([p[c] for p in hell])) for c in range(3))


def ocr_woerter(im):
    import bild_text_weg as btw
    return btw._woerter(im)


def fuellen(im, region, pad, woerter=None):
    """Text in der Region (Bruchteile) finden und die Fläche mit der Randfarbe füllen. → (neu|None, Info)."""
    w, h = im.size
    rx0, ry0, rx1, ry1 = int(region[0] * w), int(region[1] * h), int(region[2] * w), int(region[3] * h)
    wort = [t for t in (woerter if woerter is not None else ocr_woerter(im)) if t[0] >= rx0 and t[2] <= rx1 and t[1] >= ry0 and t[3] <= ry1]
    if not wort:
        return None, "kein Text in der Region"
    box = (max(0, min(t[0] for t in wort) - pad), max(0, min(t[1] for t in wort) - pad),
           min(w, max(t[2] for t in wort) + pad), min(h, max(t[3] for t in wort) + pad))
    farbe = _ring_farbe(im, box)
    neu = im.copy()
    ImageDraw.Draw(neu).rectangle(box, fill=farbe)
    return neu, f"Box {box} Farbe {farbe} · {len(wort)} Wort/Wörter"


def zuschneiden(im, box):
    w, h = im.size
    l, t, r, b = box
    return im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))


def flicken(im, quelle, ziel):
    """Fläche «quelle» (px) aus dem Bild an «ziel» (px) darüberkopieren — für senkrecht gleichförmige Flächen (Wand, Himmel)."""
    neu = im.copy()
    neu.paste(im.crop(tuple(quelle)), tuple(ziel))
    return neu


def korrigieren(im, kor):
    neu = im.copy()
    for k in kor or []:
        farbe = median_farbe(neu, tuple(k["farbe_aus"]))
        ImageDraw.Draw(neu).rectangle(tuple(k["box"]), fill=farbe)
    return neu


def bauen(orig, e, textweg_bild=None):
    """Kandidat zu einem Urteil. textweg_bild = Ergebnis von bild_text_weg.bearbeite (nur bei «textweg»). → (Bild|None, Info)."""
    m = e["methode"]
    if m == "textweg":
        if textweg_bild is None:
            return None, "bild_text_weg meldet nicht «bereinigt» (Rand unruhig / Text auf Balken / Rest-Text) → fill, crop oder lassen"
        neu, info = textweg_bild, "bild_text_weg bereinigt"
    elif m == "fill":
        neu, info = fuellen(orig, e["region"], int(e.get("pad", 8)))
    elif m == "crop":
        neu = zuschneiden(orig, e["box"])
        info = f"Zuschnitt {e['box']} → {neu.size}"
    elif m == "patch":
        neu, info = flicken(orig, e["quelle"], e["ziel"]), f"Fläche {e['quelle']} nach {e['ziel']} kopiert"
    else:
        return None, "tausch hat kein eigenes Bild"
    if neu is not None and e.get("kor"):
        neu = korrigieren(neu, e["kor"])
        info += f" · {len(e['kor'])} Rest(e) übermalt"
    return neu, info


# ───────────────────────────── Shopify / Dateien ─────────────────────────────

def _gvo():
    import google_variantenbild_overlay as gvo
    return gvo


def produkt(h):
    gvo = _gvo()
    p = (gvo.gql(gvo.Q_PROD, {"h": h}).get("data") or {}).get("p")
    if not p:
        raise ValueError(f"Produkt «{h}» nicht gefunden")
    return p


def cmd_boegen(handles):
    gvo = _gvo()
    if not handles:
        stand = json.load(open(os.path.join(REPO, "dropship", "_google_feedback_stand.json")))
        handles = stand["handles"].get("Promotional overlay on image") or []
        # 16.12.2026: Merchant sperrt fast doppelt so viele wie product.feedback meldet (35 statt 19) → auch die
        # «variantenbild»-Fälle aus dem Merchant-Plan (automation/merchant_overlay_tausch.py schreibt ihn).
        try:
            mp = json.load(open(os.path.join(REPO, "dropship", "_merchant_overlay_plan.json")))["plan"]
            handles = list(dict.fromkeys(handles + [h for h, e in mp.items() if e.get("art") == "variantenbild"]))
        except (OSError, ValueError, KeyError):
            pass
    os.makedirs(os.path.join(ARBEIT, "boegen"), exist_ok=True)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        klein = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except Exception:
        font = klein = ImageFont.load_default()
    for h in handles:
        p = produkt(h)
        medien = [m for m in p["media"]["nodes"] if (m.get("image") or {}).get("url")]
        je_media = {}
        for v in gvo.varianten_lesen(p["id"]):
            if v["media"]:
                je_media.setdefault(v["media"], []).append(v["title"])
        T, cols = 250, 4
        rows = (len(medien) + cols - 1) // cols
        bogen = Image.new("RGB", (cols * T, max(1, rows) * (T + 34)), (255, 255, 255))
        dr = ImageDraw.Draw(bogen)
        for i, m in enumerate(medien):
            try:
                b = gvo.laden(m["image"]["url"], 420)
            except Exception:
                b = Image.new("RGB", (420, 420), (200, 0, 0))
            b.thumbnail((T - 6, T - 6))
            x, y = (i % cols) * T, (i // cols) * (T + 34)
            bogen.paste(b, (x + 3, y + 3))
            vs = je_media.get(m["id"], [])
            dr.rectangle([x, y, x + 34, y + 26], fill=(0, 0, 0))
            dr.text((x + 5, y + 2), str(i + 1), fill=(255, 255, 0), font=font)
            dr.text((x + 3, y + T + 2), ("V: " + ", ".join(vs))[:46] if vs else "(kein Variantenbild)", fill=(180, 0, 0) if vs else (90, 90, 90), font=klein)
            dr.text((x + 3, y + T + 16), "…" + gvo.kurz(m["id"])[-8:], fill=(90, 90, 90), font=klein)
        pfad = os.path.join(ARBEIT, "boegen", h + ".png")
        bogen.save(pfad)
        print(f"{h}: {len(medien)} Bilder, {len(je_media)} Variantenbilder → {pfad}")


def cmd_kandidaten(datei):
    import bild_text_weg as btw
    gvo = _gvo()
    liste = urteile_pruefen(json.load(open(datei, encoding="utf-8")))
    for sub in ("orig", "final", "pruef"):
        os.makedirs(os.path.join(ARBEIT, sub), exist_ok=True)
    je = {}
    cache = {}
    for e in liste:
        h = e["handle"]
        if h not in cache:
            p = produkt(h)
            cache[h] = (p, {m["id"]: m["image"]["url"] for m in p["media"]["nodes"] if (m.get("image") or {}).get("url")})
        p, url = cache[h]
        mid = finde_medium(list(url), e["media"])
        orig = gvo.laden(url[mid], 2048)
        orig.save(os.path.join(ARBEIT, "orig", schluessel(e) + ".jpg"), quality=92)
        if e["methode"] == "tausch":
            er = finde_medium(list(url), e["ersatz"])
            kand = gvo.laden(url[er], 2048)
            info = f"Tausch → {e['ersatz']} (Ersatzbild gesichtet?)"
        else:
            tw = None
            if e["methode"] == "textweg":
                st, tinfo, neu = btw.bearbeite(orig)
                tw = neu if st == "bereinigt" else None
                if tw is None:
                    print(f"  textweg {schluessel(e)}: Status {st} {json.dumps(tinfo, ensure_ascii=False)[:120]}")
            kand, info = bauen(orig, e, tw)
        if kand is None:
            print(f"✗ {schluessel(e):44} {e['methode']:8} {info}")
            continue
        rest = [] if e["methode"] == "tausch" else [t[4] for t in ocr_woerter(kand)]
        if e["methode"] != "tausch":
            kand.save(os.path.join(ARBEIT, "final", schluessel(e) + ".jpg"), quality=92)
        print(f"✓ {schluessel(e):44} {e['methode']:8} {info[:90]} · OCR-Rest {rest[:6]}")
        T = 380
        a, b = orig.copy(), kand.copy()
        a.thumbnail((T, T)); b.thumbnail((T, T))
        z = Image.new("RGB", (2 * T + 12, T + 22), (140, 140, 140))
        z.paste(a, (0, 22)); z.paste(b, (T + 12, 22))
        d = ImageDraw.Draw(z); d.rectangle((0, 0, 2 * T + 12, 20), fill=(0, 0, 0))
        d.text((4, 5), f"{e['media']} {e['methode']}  {orig.size} → {kand.size}", fill=(255, 255, 0))
        je.setdefault(h, []).append(z)
    for h, zeilen in je.items():
        cols = 2 if len(zeilen) > 2 else 1
        rows = (len(zeilen) + cols - 1) // cols
        bogen = Image.new("RGB", (cols * (2 * 380 + 22) - 10, rows * (380 + 32) - 10), (60, 60, 60))
        for i, z in enumerate(zeilen):
            bogen.paste(z, ((i % cols) * (2 * 380 + 22), (i // cols) * (380 + 32)))
        pfad = os.path.join(ARBEIT, "pruef", h + ".jpg")
        bogen.save(pfad, quality=88)
        print("Prüfbogen", pfad)


def cmd_anwenden(datei):
    import werbetest_sperre as wts
    gvo = _gvo()
    liste = urteile_pruefen(json.load(open(datei, encoding="utf-8")))
    heute = time.strftime("%Y-%m-%d")
    n_ok = 0
    for e in liste:
        h = e["handle"]
        if wts.gesperrt(h):
            print("SPERRE (Werbetest)", h); continue
        p = produkt(h)
        if p["status"] != "ACTIVE":
            print("nicht aktiv", h); continue
        medien = [m["id"] for m in p["media"]["nodes"]]
        alt = finde_medium(medien, e["media"])
        haengt = [v for v in gvo.varianten_lesen(p["id"]) if v["media"] == alt]
        if not haengt:
            print(f"keine Variante hängt mehr an {e['media']} → übersprungen ({h})"); continue
        vids = [v["id"] for v in haengt]
        if e["methode"] == "tausch":
            ersatz, kand = finde_medium(medien, e["ersatz"]), None
        else:
            f = os.path.join(ARBEIT, "final", schluessel(e) + ".jpg")
            if not os.path.exists(f):
                print(f"✗ {schluessel(e)}: erst «kandidaten» laufen lassen und das Bild ansehen ({f} fehlt)"); continue
            ersatz, kand = "", Image.open(f).convert("RGB")
        if not SCHARF:
            print(f"würde {e['methode']:8} {h[:40]:40} {e['media']} · {len(vids)} Variante(n) ({haengt[0]['title'][:30]})"); continue
        methode = "sichtung-" + ("tausch" if e["methode"] == "tausch" else "text-weg" if e["methode"] in ("textweg", "fill") else "zuschnitt")
        t0 = time.time()
        if kand is None:
            art, neu, grund = gvo._aendern(p, h, alt, vids, "tauschen", ersatz, None, "", methode, "Sichtung der Sitzung")
        else:
            alt_text = f"{p['title']} – {gvo.farbwert(haengt)}".rstrip(" –")
            art, neu, grund = gvo._aendern(p, h, alt, vids, "zuschneiden", "", kand, alt_text, methode, "Sichtung der Sitzung")
        gvo.ledger_schreiben(datum=heute, handle=h, produkt=gvo.kurz(p["id"]), art=art, alte_media=alt, neue_media=neu,
                             varianten=",".join(gvo.kurz(v) for v in vids), methode=methode,
                             notiz=(grund or f"von der Sitzung gesichtet (Gemini leer): {e['methode']}")[:400])
        print(f"{time.time() - t0:4.0f}s {art:22} {h[:40]:40} {e['media']} → {gvo.kurz(neu)} · {haengt[0]['title'][:30]} ({len(vids)} Var.) {grund[:100]}", flush=True)
        n_ok += art in ("zuschneiden", "tauschen")
    print(f"FERTIG{'' if SCHARF else ' (TROCKEN — SCHARF=1 schreibt)'}: {n_ok} Änderung(en) von {len(liste)} Urteil(en)")
    return 0


ENTFERNT = os.path.join(REPO, "dropship", "_bild_werbetext_entfernt.txt")
Q_GALERIE = ('query($id:ID!){product(id:$id){featuredMedia{id} media(first:100){nodes{id ... on MediaImage{image{url}}}}}}')
M_GAL_DEL = ('mutation($id:ID!,$m:[ID!]!){productDeleteMedia(productId:$id,mediaIds:$m)'
             '{deletedMediaIds mediaUserErrors{field message}}}')


def cmd_galerie_weg(datei):
    import werbetest_sperre as wts
    gvo = _gvo()
    liste = galerie_pruefen(json.load(open(datei, encoding="utf-8")))
    heute = time.strftime("%Y-%m-%d")
    iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    n_weg = n_fehl = 0
    for e in liste:
        h = e["handle"]
        if wts.gesperrt(h):
            print("SPERRE (Werbetest)", h); continue
        p = produkt(h)
        if p["status"] != "ACTIVE":
            print("nicht aktiv", h); continue
        d = gvo.gql(Q_GALERIE, {"id": p["id"]})["data"]["product"]
        haupt = (d.get("featuredMedia") or {}).get("id")
        alle = [m["id"] for m in d["media"]["nodes"]]
        urls = {m["id"]: (m.get("image") or {}).get("url", "") for m in d["media"]["nodes"]}
        an_var = {v["media"] for v in gvo.varianten_lesen(p["id"]) if v["media"]}
        ziele = [finde_medium(alle, k) for k in e["media"]]
        weg, probleme = galerie_plan(alle, haupt, an_var, ziele)
        if probleme:
            n_fehl += 1
            print(f"✗ {h[:44]}: {'; '.join(probleme)} → nichts gelöscht"); continue
        if not SCHARF:
            print(f"würde löschen {h[:44]:44} {len(weg)} von {len(alle)} Bildern: " + ", ".join("…" + gvo.kurz(w)[-8:] for w in weg)); continue
        r = ((gvo.gql(M_GAL_DEL, {"id": p["id"], "m": weg}).get("data") or {}).get("productDeleteMedia") or {})
        if r.get("mediaUserErrors"):
            print(f"⚠️ {h[:44]}: {str(r['mediaUserErrors'][0])[:120]}")
        d2 = gvo.gql(Q_GALERIE, {"id": p["id"]})["data"]["product"]
        danach = {m["id"] for m in d2["media"]["nodes"]}
        haupt2 = (d2.get("featuredMedia") or {}).get("id")
        for mid in weg:
            if mid in danach:
                n_fehl += 1
                print(f"⛔ …{gvo.kurz(mid)[-8:]} steht nach der Mutation NOCH — nicht quittiert"); continue
            with open(ENTFERNT, "a", encoding="utf-8") as fh:
                fh.write("\t".join([p["id"], mid, urls.get(mid, ""), iso]) + "\n")
            gvo.ledger_schreiben(datum=heute, handle=h, produkt=gvo.kurz(p["id"]), art="galerie-geloescht", alte_media=mid, neue_media="",
                                 varianten="", methode="sichtung-galerie-weg",
                                 notiz=((e.get("grund") or "Werbetext im Galeriebild") + " · URL: " + urls.get(mid, ""))[:400])
            n_weg += 1
        print(f"✅ {h[:44]:44} {len(weg)} gelöscht · {len(danach)} Bilder übrig · Hauptbild {'unverändert' if haupt2 == haupt else 'GEÄNDERT ' + str(haupt2)}", flush=True)
    print(f"FERTIG{'' if SCHARF else ' (TROCKEN — SCHARF=1 schreibt)'}: {n_weg} gelöscht, {n_fehl} Problem(e)")
    return 1 if n_fehl else 0


# ───────────────────────────── Selbsttest ─────────────────────────────

def selbsttest():
    f = n = 0

    def soll(x, y, t):
        nonlocal f, n
        n += 1
        if x != y:
            f += 1
            print(f"FALSCH {t}: {x!r} ≠ {y!r}")

    def wirft(fn, t):
        nonlocal f, n
        n += 1
        try:
            fn()
        except ValueError:
            return
        f += 1
        print(f"FALSCH {t}: kein ValueError")

    ids = ["gid://shopify/MediaImage/111150480769", "gid://shopify/MediaImage/111150579073", "gid://shopify/MediaImage/222250480769"]
    soll(finde_medium(ids, "50579073"), ids[1], "Medium: eindeutiger Treffer")
    wirft(lambda: finde_medium(ids, "50480769"), "Medium: zwei Treffer (…50480769 gleich lang)")
    wirft(lambda: finde_medium(ids, "99999999"), "Medium: kein Treffer")
    ok = [{"handle": "h", "media": "1", "methode": "textweg"}, {"handle": "h", "media": "2", "methode": "crop", "box": [0, .3, 1, 1]},
          {"handle": "h", "media": "3", "methode": "tausch", "ersatz": "4"}, {"handle": "h", "media": "5", "methode": "fill", "region": [0, .7, 1, 1]},
          {"handle": "h", "media": "6", "methode": "patch", "quelle": [0, 5, 4, 9], "ziel": [0, 0]}]
    soll(len(urteile_pruefen(ok)), 5, "Urteile: gültige Datei")
    wirft(lambda: urteile_pruefen([]), "Urteile: leer")
    wirft(lambda: urteile_pruefen([{"handle": "h", "media": "1", "methode": "zaubern"}]), "Urteile: unbekannte Methode")
    wirft(lambda: urteile_pruefen([{"handle": "h", "media": "1", "methode": "crop"}]), "Urteile: crop ohne box")
    wirft(lambda: urteile_pruefen([{"handle": "h", "media": "1", "methode": "crop", "box": [.5, 0, .4, 1]}]), "Urteile: crop mit links ≥ rechts")
    wirft(lambda: urteile_pruefen([{"handle": "h", "media": "1", "methode": "tausch"}]), "Urteile: tausch ohne ersatz")
    # Geometrie
    im = Image.new("RGB", (100, 200), (255, 255, 255))
    soll(zuschneiden(im, [0, .5, 1, 1]).size, (100, 100), "crop: untere Hälfte")
    soll(zuschneiden(im, [.2, 0, .7, .25]).size, (50, 50), "crop: Ausschnitt")
    # patch: obere Fläche rot, untere blau → blaue Fläche nach oben kopiert
    p = Image.new("RGB", (40, 40), (255, 0, 0))
    ImageDraw.Draw(p).rectangle((0, 20, 39, 39), fill=(0, 0, 255))
    q = flicken(p, [0, 20, 39, 39], [0, 0])
    soll((q.getpixel((5, 5)), q.getpixel((5, 30)), p.getpixel((5, 5))), ((0, 0, 255), (0, 0, 255), (255, 0, 0)), "patch: Ziel überdeckt, Original unberührt")
    # Korrektur: Rest in der Ecke mit Farbe aus der Nachbarschaft übermalen
    c = Image.new("RGB", (60, 60), (200, 150, 150))
    ImageDraw.Draw(c).rectangle((0, 0, 9, 9), fill=(250, 100, 0))
    k = korrigieren(c, [{"box": [0, 0, 12, 12], "farbe_aus": [20, 0, 40, 12]}])
    soll((k.getpixel((3, 3)), k.getpixel((30, 30)), c.getpixel((3, 3))), ((200, 150, 150), (200, 150, 150), (250, 100, 0)), "kor: Rest übermalt, Rest des Bildes gleich")
    # bauen: textweg ohne Ergebnis wird abgelehnt, tausch hat kein Bild
    soll(bauen(im, {"methode": "textweg"})[0], None, "bauen: textweg ohne «bereinigt» → kein Kandidat")
    soll(bauen(im, {"methode": "tausch"})[0], None, "bauen: tausch ohne Bild")
    rot = im.copy()
    ImageDraw.Draw(rot).rectangle((0, 0, 4, 4), fill=(255, 0, 0))
    neu, info = bauen(rot, {"methode": "crop", "box": [0, 0, 1, .5], "kor": [{"box": [0, 0, 5, 5], "farbe_aus": [10, 0, 20, 5]}]})
    soll((neu.size, "übermalt" in info, neu.getpixel((2, 2))), ((100, 100), True, (255, 255, 255)), "bauen: crop + kor (roter Rest wirklich übermalt)")
    # Randfarbe: dunkle Nachbarschaft (Verpackung) auf drei Seiten darf die helle Fläche nicht färben
    rf = Image.new("RGB", (100, 100), (255, 255, 255))
    dr = ImageDraw.Draw(rf)
    dr.rectangle((36, 36, 63, 39), fill=(30, 30, 30)); dr.rectangle((36, 60, 63, 63), fill=(30, 30, 30)); dr.rectangle((36, 40, 39, 59), fill=(30, 30, 30))
    soll(_ring_farbe(rf, (40, 40, 60, 60)), (255, 255, 255), "Randfarbe: helle Pixel zählen, dunkle Nachbarschaft nicht")
    # fill mit echtem Text (Tesseract): Text unten rechts auf Weiss, Artikel (Kreis) in der Mitte bleibt unverändert
    try:
        sch = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
        a = Image.new("RGB", (800, 800), (250, 250, 250))
        d = ImageDraw.Draw(a)
        d.ellipse((250, 150, 550, 450), fill=(40, 70, 120))
        d.text((380, 650), "SALE 50%", fill=(10, 10, 10), font=sch)
        neu, info = fuellen(a, [.3, .75, 1, 1], 8)
        artikel_gleich = neu is not None and neu.crop((250, 150, 550, 450)).tobytes() == a.crop((250, 150, 550, 450)).tobytes()
        soll((neu is not None and ocr_woerter(neu) == [], artikel_gleich), (True, True), "fill: Text weg (OCR), Artikel unverändert")
        soll(fuellen(a, [0, 0, .3, .3], 8)[0], None, "fill: Region ohne Text → nichts")
    except OSError:
        print("Hinweis: DejaVu-Schrift fehlt — fill-Test übersprungen")
    A = ["gid://x/M/1", "gid://x/M/2", "gid://x/M/3", "gid://x/M/4"]
    soll(galerie_plan(A, A[0], {A[1]}, [A[2]]), ([A[2]], []), "Galerie: normales Bild geht weg")
    soll(galerie_plan(A, A[0], {A[1]}, [A[2], A[2]])[0], [A[2]], "Galerie: doppelt genannt zählt einmal")
    soll(galerie_plan(A, A[0], set(), [A[0]])[0], [], "Galerie: Hauptbild bleibt")
    soll(len(galerie_plan(A, A[0], set(), [A[0]])[1]), 1, "Galerie: Hauptbild meldet Problem")
    soll(galerie_plan(A, A[0], {A[1]}, [A[1]])[0], [], "Galerie: Variantenbild bleibt")
    soll(len(galerie_plan(A[:3], A[0], set(), [A[1], A[2]])[1]), 1, "Galerie: nie unter 2 Bilder")
    soll(galerie_plan(A[:3], A[0], set(), [A[1]]), ([A[1]], []), "Galerie: drei Bilder, eines weg → zwei bleiben")
    wirft(lambda: galerie_pruefen([]), "Galerie: leere Liste")
    wirft(lambda: galerie_pruefen([{"handle": "h", "media": []}]), "Galerie: leere media")
    soll(len(galerie_pruefen([{"handle": "h", "media": ["123", 456]}])), 1, "Galerie: gültiger Eintrag")
    print(f"SELBSTTEST {'OK' if not f else 'FEHLER'}: {n - f}/{n}")
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if len(argv) >= 1 and argv[0] == "boegen":
        cmd_boegen(argv[1:]); return 0
    if len(argv) == 2 and argv[0] == "kandidaten":
        cmd_kandidaten(argv[1]); return 0
    if len(argv) == 2 and argv[0] == "anwenden":
        return cmd_anwenden(argv[1])
    if len(argv) == 2 and argv[0] == "galerie-weg":
        return cmd_galerie_weg(argv[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
