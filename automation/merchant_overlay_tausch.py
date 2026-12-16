#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""merchant_overlay_tausch.py — «Promotional overlay on image» nach MERCHANT-Wahrheit statt nach product.feedback (16.12.2026).

ANLASS (GEMESSEN 16.12., HYPD merchant_center_list_disapproved_products, 214 Zeilen = 126 Angebote, vollständig):
  Merchant sperrt für Free Listings CH 35 aktive Produkte wegen «image_unwanted_overlays»; die App «Google & YouTube» meldet in
  product.feedback nur 19 davon (dropship/GOOGLE-FEEDBACK.md: 87.8 % der aktiven Produkte ohne Rückmeldung). Alle bisherigen
  Overlay-Werkzeuge (google_bild_tausch, google_overlay_bereinigen, google_variantenbild_overlay, google_overlay_sichtung) holen
  ihre Klassenmitglieder NUR aus dropship/_google_feedback_stand.json → 18 gesperrte Produkte sah kein Werkzeug je.

QUELLE der Klasse: dropship/_merchant_sperren_stand.json — die Sitzung schreibt sie aus HYPD (Merchant nur LESEN), siehe Bericht
  dropship/MERCHANT-SPERREN-1612.md. Ein Cron-Lauf kann Merchant nicht selbst lesen; ohne frische Datei (älter MAX_TAGE) läuft nichts.

VERFAHREN je Produkt mit Overlay-Sperre (Free Listings, CH):
  0. Nur ACTIVE, im Google-Kanal, ohne Tag google-gesperrt-*, nicht in bildtausch_sperre (bewusst gesetzter Tausch) → sonst «skip».
  1. Gesperrtes Bild = Variantenbild der gesperrten Variante, sonst Hauptbild (so baut die App image_link; additionalImageLinks
     sind bei uns leer — gemessen am Angebot Grillabdeckung 16.12.).
  1b. Gibt es KEINE der gesperrten Varianten mehr im Shop → «veraltet» (GEMESSEN 16.12.: 54 von 126 gesperrten Angeboten, darunter 7 Overlay-Angebote; dazu alle
     image_too_small/live_animals/local_requirements/Gutschein-Angebote; Google lässt sie auslaufen) — nichts zu tun.
  2. Trägt eine gesperrte Variante ein EIGENES Bild → «variantenbild» (Fall für google_overlay_sichtung.py, Sitzungssichtung).
     Umsortieren wirkt dort nicht (Tor 14.10. in google_bild_tausch.py).
  3. Sonst: erstes Galeriebild, das (a) an KEINER Variante hängt, (b) bildtext_pruefen.hauptbild_tauglich ist (< WORTGRENZE Wörter,
     keine Massangabe) und (c) nicht das gesperrte Bild ist → Plan «tausch» (productReorderMedia an Stelle 1, nichts gelöscht).
     Kein solches Bild → «kein-ersatz». Gesperrtes Bild ohne lesbaren Text (Rahmen/Badge) bleibt trotzdem Tausch-Kandidat, die
     Sichtung entscheidet am Prüfbogen.
  2b. Tragen ALLE Varianten dasselbe Bild = Hauptbild (CJ hängt das Hauptbild an jede Variante; GEMESSEN 16.12.: so bei den
     meisten der 25 «variantenbild»-Fälle) → Plan «tausch-v»: Galeriebild nach vorn UND an jeder Variante altes Bild abhängen,
     Ersatz anhängen (productVariantDetachMedia/AppendMedia). Nichts gelöscht. Rückweg: Varianten von Hand zurückhängen
     (Ledger Spalte 4 = altes Bild) + --rueckweg.
     ⚠️ GEMESSEN 16.12. (erster Lauf): OCR hält Infografiken für «sauber» — Smartwatch-Ersatz trug «4G net IP67 waterproofing»,
     Schraubenschlüssel-Ersatz war eine Szenen-Collage, LED-Maske ein Doppel des Hauptbilds. 0 von 4 OCR-Kandidaten bestanden die
     Sichtung. Deshalb tauscht SCHARF nie ohne FREIGABE.
  4. Trockenlauf schreibt je Plan einen Prüfbogen «gesperrt | Ersatz» nach BOEGEN; SCHARF tauscht NUR Handles aus FREIGABE
     (Datei, eine Zeile je gesichtetem Handle) — angewendet wird, was angesehen wurde. Deckel DECKEL (Standard 200).
  5. Ledger dropship/_google_bild_tausch.tsv, Art «tausch-m» (sperrt andere Umsortierer, bildtausch_sperre.GETAUSCHT);
     Rückweg: SCHARF=1 python3 automation/google_bild_tausch.py --rueckweg <handle>. Rücklesen nach jedem Tausch.

  python3 automation/merchant_overlay_tausch.py                    # Trockenlauf + Prüfbögen
  SCHARF=1 FREIGABE=datei python3 automation/merchant_overlay_tausch.py
  python3 automation/merchant_overlay_tausch.py --zahl             # eine Zeile «MERCHANT-OVERLAY: …» für Aufseher/Bericht
  python3 automation/merchant_overlay_tausch.py --selbsttest       # Planregeln mit Wegwerf-Daten (kein Netz)
"""
import datetime, io, json, os, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

STAND = os.path.join(REPO, "dropship/_merchant_sperren_stand.json")
PLAN = os.path.join(REPO, "dropship/_merchant_overlay_plan.json")   # handle → art; google_overlay_sichtung.py boegen liest «variantenbild»
LEDGER = os.path.join(REPO, "dropship/_google_bild_tausch.tsv")
IDS = os.path.join(REPO, "dropship/_google_bild_tausch_ids.tsv")
GOOGLE = "gid://shopify/Publication/302872297857"
CODE = "image_unwanted_overlays"
SCHARF = os.environ.get("SCHARF") == "1"
DECKEL = int(os.environ.get("DECKEL", "200"))
MAX_TAGE = float(os.environ.get("MAX_TAGE", "4"))
BOEGEN = os.environ.get("BOEGEN", "/tmp/merchant_overlay_boegen")
ART = "tausch-m"

Q = """query($id:ID!,$g:ID!){product(id:$id){id handle status tags onG:publishedOnPublication(publicationId:$g)
 featuredMedia{id}
 media(first:30){nodes{id mediaContentType ... on MediaImage{image{url}}}}
 variants(first:100){nodes{id title media(first:1){nodes{id}}}}}}"""


def stand_laden(pfad=STAND):
    s = json.load(open(pfad))
    t = datetime.datetime.strptime(s["stand"], "%Y-%m-%dT%H:%MZ")
    alter = (datetime.datetime.utcnow() - t).total_seconds() / 86400
    je = {}
    for a in s["angebote"]:
        if "FREE_LISTINGS" in (a["codes"].get(CODE) or []):
            je.setdefault(a["pid"], set()).add(a["vid"])
    return s, alter, je


def bereinigte_medien(pfad=os.path.join(REPO, "dropship/_google_variantenbild_overlay.tsv")):
    """Neue (bereinigte) Variantenbilder aus dem Sichtungs-Ledger: hängt eine gesperrte Variante schon daran, wartet sie nur
    auf Merchant (1–3 T). Ohne das las der Plan die am 16.12. bereinigten Fälle erneut als «variantenbild» (Prüfer 16.12.)."""
    try:
        return {z[5] for z in (l.rstrip("\n").split("\t") for l in open(pfad, encoding="utf-8"))
                if len(z) > 5 and z[3] in ("zuschneiden", "tauschen", "ersetzen") and z[5]}
    except OSError:
        return set()


def plan(p, gesperrte_vids, tauglich, gesperrt_tausch=False, bereinigt=frozenset()):
    """→ (art, gesperrtes_media, ersatz_media, notiz). tauglich(media_id) → bool (OCR), nur für Galeriebilder gerufen."""
    if p["status"] != "ACTIVE":
        return "skip", "", "", "nicht ACTIVE"
    if not p.get("onG"):
        return "skip", "", "", "nicht im Google-Kanal"
    if any(t.startswith("google-gesperrt") for t in p.get("tags") or []):
        return "skip", "", "", "Tag google-gesperrt-*"
    if gesperrt_tausch:
        return "skip", "", "", "bildtausch_sperre (bewusst gesetzter Tausch)"
    lebend = {v["id"].split("/")[-1] for v in p["variants"]["nodes"]}
    if not (set(gesperrte_vids) & lebend):
        # GEMESSEN 16.12.: Merchant hält Angebote von Varianten, die es im Shop nicht mehr gibt (Varianten neu angelegt) —
        # Google lässt sie auslaufen (googleExpirationDate). Am Shop gibt es dafür nichts zu tun.
        return "veraltet", "", "", "gesperrte Variante(n) gibt es im Shop nicht mehr — Angebot läuft bei Google aus"
    med = [m for m in p["media"]["nodes"] if m.get("mediaContentType") == "IMAGE" and (m.get("image") or {}).get("url")]
    if len(med) < 2:
        return "kein-ersatz", (med[0]["id"] if med else ""), "", "nur ein Bild"
    haupt = (p.get("featuredMedia") or {}).get("id") or med[0]["id"]
    an_var = {}
    for v in p["variants"]["nodes"]:
        vm = v["media"]["nodes"]
        if vm:
            an_var[vm[0]["id"]] = an_var.get(vm[0]["id"], []) + [v["id"].split("/")[-1]]
    eigene = [v for v in p["variants"]["nodes"] if v["id"].split("/")[-1] in gesperrte_vids and v["media"]["nodes"]]
    offen = [v for v in eigene if v["media"]["nodes"][0]["id"] not in bereinigt]
    if eigene and not offen and all(v["media"]["nodes"] for v in p["variants"]["nodes"] if v["id"].split("/")[-1] in gesperrte_vids):
        return "erledigt", "", "", "Variantenbild schon bereinigt (Sichtungs-Ledger) — wartet auf Merchant"
    eigene = offen or eigene
    art, alt = "tausch", haupt
    if eigene:
        alt = eigene[0]["media"]["nodes"][0]["id"]
        # Variante(n) tragen ein eigenes Bild. Nur sicher, wenn ALLE Varianten des Produkts dasselbe Bild tragen (eine
        # Ausführung, CJ hängt das Hauptbild an jede Variante) — dann zeigt jedes Galeriebild dieselbe Ausführung.
        # Sonst (Farben mit eigenem Bild) ist es ein Fall für die Sitzungssichtung (google_overlay_sichtung.py).
        alle = {(v["media"]["nodes"] or [{}])[0].get("id") for v in p["variants"]["nodes"]}
        if alle != {alt} or alt != haupt:
            return "variantenbild", alt, "", f"{len(eigene)} gesperrte Variante(n) mit eigenem Bild, Ausführungen verschieden → google_overlay_sichtung.py"
        art = "tausch-v"
    for m in med:
        if m["id"] == haupt or (m["id"] in an_var and art == "tausch"):
            continue
        if tauglich(m):
            return art, alt, m["id"], "erstes textfreies Galeriebild" + (" (Varianten tragen das Hauptbild → umhängen)" if art == "tausch-v" else " ohne Variante")
    return "kein-ersatz", alt, "", "kein textfreies Galeriebild"


def _laden(url, px=None):
    from PIL import Image
    raw = subprocess.run(["curl", "-sL", "--max-time", "30", url], capture_output=True).stdout
    if not raw:
        raise IOError("leer")
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if px:
        im.thumbnail((px, px))
    return raw, im


def bogen(handle, alt_url, neu_url):
    from PIL import Image, ImageDraw
    os.makedirs(BOEGEN, exist_ok=True)
    b = Image.new("RGB", (840, 440), (255, 255, 255))
    d = ImageDraw.Draw(b)
    for i, (u, t) in enumerate(((alt_url, "GESPERRT (jetzt Hauptbild)"), (neu_url, "ERSATZ (wird Hauptbild)"))):
        try:
            _, im = _laden(u, 400)
            b.paste(im, (10 + i * 420, 30))
        except Exception:
            pass
        d.text((10 + i * 420, 8), t, fill=(180, 0, 0) if i == 0 else (0, 120, 0))
    pfad = os.path.join(BOEGEN, handle + ".png")
    b.save(pfad)
    return pfad


def ledger(h, alt, neu, notiz):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join([h, datetime.date.today().isoformat(), ART, alt, neu, notiz]) + "\n")


def ids_merken(h, gid):
    try:
        if h in open(IDS).read():
            return
    except FileNotFoundError:
        pass
    with open(IDS, "a") as f:
        f.write(f"{h}\t{gid}\n")


def lauf():
    from kaufwille_zeile import gql
    import bildtext_pruefen as bp
    import bildtausch_sperre as bs
    s, alter, je = stand_laden()
    if alter > MAX_TAGE:
        print(f"MERCHANT-OVERLAY: Stand {s['stand']} ist {alter:.1f} T alt (> {MAX_TAGE}) — nichts getan; Sitzung schreibt ihn neu (HYPD).")
        return 3
    frei = set()
    if SCHARF:
        f = os.environ.get("FREIGABE")
        if not f or not os.path.exists(f):
            print("SCHARF verlangt FREIGABE=<datei> mit gesichteten Handles — nichts getan.")
            return 2
        frei = {l.strip() for l in open(f) if l.strip() and not l.startswith("#")}
    gesperrt = bs.gesperrte_handles()
    bereinigt = bereinigte_medien()
    zaehl, getauscht, ergebnisse, plan_aus = {}, 0, [], {}
    for pid, vids in sorted(je.items()):
        p = gql(Q, {"id": f"gid://shopify/Product/{pid}", "g": GOOGLE})["product"]
        if not p:
            zaehl["fehlt"] = zaehl.get("fehlt", 0) + 1
            continue
        url = {m["id"]: (m.get("image") or {}).get("url") for m in p["media"]["nodes"]}

        def tauglich(m):
            try:
                raw = subprocess.run(["curl", "-sL", "--max-time", "30", m["image"]["url"]], capture_output=True).stdout
                return bool(raw) and bp.hauptbild_tauglich(raw)
            except Exception:
                return False
        art, alt, neu, notiz = plan(p, vids, tauglich, p["handle"] in gesperrt, bereinigt)
        zaehl[art] = zaehl.get(art, 0) + 1
        zeile = f"{art:13} {p['handle'][:55]:55} {notiz}"
        if art in ("tausch", "tausch-v"):
            pf = bogen(p["handle"], url.get(alt), url.get(neu))
            zeile += f" · Bogen {pf}"
            if SCHARF and p["handle"] in frei and getauscht < DECKEL:
                r = gql('mutation($p:ID!,$m:[MoveInput!]!){productReorderMedia(id:$p,moves:$m){mediaUserErrors{message}}}',
                        {"p": p["id"], "m": [{"id": neu, "newPosition": "0"}]})
                fe = (r.get("productReorderMedia") or {}).get("mediaUserErrors") or []
                if art == "tausch-v" and not fe:
                    vs = [v["id"] for v in p["variants"]["nodes"] if (v["media"]["nodes"] or [{}])[0].get("id") == alt]
                    for k in range(0, len(vs), 50):
                        teil = vs[k:k + 50]
                        r1 = gql('mutation($p:ID!,$v:[ProductVariantDetachMediaInput!]!){productVariantDetachMedia(productId:$p,variantMedia:$v){userErrors{message}}}',
                                 {"p": p["id"], "v": [{"variantId": v, "mediaIds": [alt]} for v in teil]})
                        r2 = gql('mutation($p:ID!,$v:[ProductVariantAppendMediaInput!]!){productVariantAppendMedia(productId:$p,variantMedia:$v){userErrors{message}}}',
                                 {"p": p["id"], "v": [{"variantId": v, "mediaIds": [neu]} for v in teil]})
                        fe += (r1.get("productVariantDetachMedia") or {}).get("userErrors") or []
                        fe += (r2.get("productVariantAppendMedia") or {}).get("userErrors") or []
                import time
                for _ in range(10):
                    time.sleep(2)
                    nach = gql(Q, {"id": p["id"], "g": GOOGLE})["product"]
                    vbild = {(v["media"]["nodes"] or [{}])[0].get("id") for v in nach["variants"]["nodes"]}
                    if (nach.get("featuredMedia") or {}).get("id") == neu and (art == "tausch" or vbild == {neu}):
                        break
                ok = (nach.get("featuredMedia") or {}).get("id") == neu and (art == "tausch" or vbild == {neu})
                if ok and not fe:
                    ledger(p["handle"], alt, neu, ("Varianten umgehängt · " if art == "tausch-v" else "") + f"Merchant {CODE} (Stand {s['stand']}), Sitzung gesichtet: {notiz}")
                    ids_merken(p["handle"], p["id"])
                    getauscht += 1
                    zeile += " · GETAUSCHT, zurückgelesen"
                else:
                    zeile += f" · FEHLER {fe} rückgelesen={ok}"
        ergebnisse.append(zeile)
        plan_aus[p["handle"]] = {"art": art, "notiz": notiz, "gesperrt_media": alt}
        print(zeile, flush=True)
    json.dump({"stand": s["stand"], "lauf": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "plan": plan_aus},
              open(PLAN, "w"), ensure_ascii=False, indent=0)
    print(f"MERCHANT-OVERLAY: {sum(zaehl.values())} Produkte · " + " · ".join(f"{k} {v}" for k, v in sorted(zaehl.items()))
          + (f" · getauscht {getauscht}" if SCHARF else " · Trockenlauf") + f" · Stand {s['stand']}")
    return 0


def zahl():
    try:
        s, alter, je = stand_laden()
        print(f"MERCHANT-OVERLAY: {len(je)} Produkte gesperrt (Free Listings CH) · Stand {s['stand']} ({alter:.1f} T)"
              + (" ⚠️ Stand veraltet" if alter > MAX_TAGE else ""))
    except Exception as e:
        print(f"MERCHANT-OVERLAY: unklar ({type(e).__name__}: {e})")


def selbsttest():
    def P(status="ACTIVE", onG=True, tags=(), media=3, var=None):
        return {"status": status, "onG": onG, "tags": list(tags), "featuredMedia": {"id": "m0"},
                "media": {"nodes": [{"id": f"m{i}", "mediaContentType": "IMAGE", "image": {"url": f"u{i}"}} for i in range(media)]},
                "variants": {"nodes": var or [{"id": "gid://shopify/ProductVariant/1", "media": {"nodes": []}}]}}
    ja = lambda m: True
    nein = lambda m: False
    nur2 = lambda m: m["id"] == "m2"
    faelle = [
        ("veraltetes Angebot", plan(P(), {"999"}, ja)[0], "veraltet"),
        ("draft", plan(P(status="DRAFT"), {"1"}, ja)[0], "skip"),
        ("ohne Google", plan(P(onG=False), {"1"}, ja)[0], "skip"),
        ("gesperrt-Tag", plan(P(tags=["google-gesperrt-fehlalarm"]), {"1"}, ja)[0], "skip"),
        ("Bildtausch-Sperre", plan(P(), {"1"}, ja, True)[0], "skip"),
        ("ein Bild", plan(P(media=1), {"1"}, ja)[0], "kein-ersatz"),
        ("Tausch m1", plan(P(), {"1"}, ja)[2], "m1"),
        ("Textbild übersprungen", plan(P(), {"1"}, nur2)[2], "m2"),
        ("kein sauberes", plan(P(), {"1"}, nein)[0], "kein-ersatz"),
        ("gesperrte Variante mit fremdem Bild", plan(P(var=[{"id": "gid://shopify/ProductVariant/1", "media": {"nodes": [{"id": "m1"}]}}]), {"1"}, ja)[0], "variantenbild"),
        ("alle Varianten tragen Hauptbild → tausch-v", plan(P(var=[{"id": "gid://shopify/ProductVariant/1", "media": {"nodes": [{"id": "m0"}]}},
                                                                  {"id": "gid://shopify/ProductVariant/2", "media": {"nodes": [{"id": "m0"}]}}]), {"1"}, ja)[:3], ("tausch-v", "m0", "m1")),
        ("Farben mit eigenen Bildern → variantenbild", plan(P(var=[{"id": "gid://shopify/ProductVariant/1", "media": {"nodes": [{"id": "m0"}]}},
                                                                   {"id": "gid://shopify/ProductVariant/2", "media": {"nodes": [{"id": "m1"}]}}]), {"1"}, ja)[0], "variantenbild"),
        ("fremdes Variantenbild nie Ersatz", plan(P(var=[{"id": "gid://shopify/ProductVariant/1", "media": {"nodes": []}},
                                                         {"id": "gid://shopify/ProductVariant/2", "media": {"nodes": [{"id": "m1"}]}}]), {"1"}, ja)[2], "m2"),
        ("bereinigtes Variantenbild → erledigt", plan(P(var=[{"id": "gid://shopify/ProductVariant/1", "media": {"nodes": [{"id": "m1"}]}},
                                                            {"id": "gid://shopify/ProductVariant/2", "media": {"nodes": [{"id": "m2"}]}}]), {"1"}, ja, False, {"m1"})[0], "erledigt"),
        ("teils bereinigt → offene Variante", plan(P(var=[{"id": "gid://shopify/ProductVariant/1", "media": {"nodes": [{"id": "m1"}]}},
                                                         {"id": "gid://shopify/ProductVariant/2", "media": {"nodes": [{"id": "m2"}]}}]), {"1", "2"}, ja, False, {"m1"})[:2], ("variantenbild", "m2")),
    ]
    f = 0
    for n, ist, soll in faelle:
        ok = ist == soll
        f += not ok
        print(("ok    " if ok else "FEHLER") + f" {n}: {ist!r} (soll {soll!r})")
    print(f"SELBSTTEST: {len(faelle) - f}/{len(faelle)}")
    return 1 if f else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--zahl" in a:
        zahl()
        sys.exit(0)
    sys.exit(lauf())
