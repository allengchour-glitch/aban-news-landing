#!/usr/bin/env python3
"""gps_ehrlich_0212.py — «GPS» im Titel nur, wo ein GPS-Modul belegt ist (Betreiber 02.12.2026 «verbessere alles gratis mögliche»).

ANLASS: Der Haustier-Tracker-Anhänger 180928 hiess «GPS» und war ein Anhänger ohne GPS-Modul und ohne SIM (am 02.12. berichtigt).
Die Durchsicht aller 36 aktiven Haustier-Produkte mit «GPS» im Titel (Text + Produktbilder gesichtet) fand dieselbe Klasse:
  · Bluetooth-/Find-My-/AirTag-Produkte als «GPS-Halsband» verkauft (UWG Art. 3 Abs. 1 lit. b, Google «Misrepresentation»).
  · «Elektronische Hundezaun-Anlage» (611400) und «GPS-Halsband mit Sender» (4bd4ad: Sender + Empfängerhalsband mit vier
    Metallkontakt-Sonden = Elektroreizgerät) — in der Schweiz verboten (TSchV Art. 76 Abs. 2: «Die Verwendung von Geräten, die
    elektrisieren, … ist verboten»; Fedlex SR 455.1).
  · Zwei Halsbänder mit widersprüchlichem Lieferumfang («Lieferumfang: 1x Kunststoffhalsband» gegen Fotos mit Tracker; ein
    sichtbarer Übersetzer-Hinweis im Kundentext) — bis zur CJ-Abfrage (nach dem Punkte-Reset 00:00 UTC) auf Entwurf.
Echte Tracker (4G/SIM im Text oder Kategorie «GPS Tracking Devices») und Halsbänder FÜR einen Tracker bleiben unverändert.

AUFRUF:  python3 automation/gps_ehrlich_0212.py            # Trockenlauf: zeigt je Produkt Alt → Neu, schreibt nichts
         python3 automation/gps_ehrlich_0212.py --live     # sichert (dropship/sicherung-0212/gps_ehrlich_vorher.json), schreibt, liest zurück
         python3 automation/gps_ehrlich_0212.py --zurueck  # stellt Titel/Text/SEO/Status/Tags aus der Sicherung wieder her
         python3 automation/gps_ehrlich_0212.py --selbsttest

REGEL: Handles bleiben (kein 301 nötig). Der Fuss des Textes (Sorglos-Kasten, Cross-Sell) bleibt unverändert; nur Kopf (Absätze +
Liste) wird ersetzt. Veraltete FR-Übersetzungen der geänderten Felder werden entfernt (Shopify zeigt dann den deutschen Text).
Der Wächter dazu: automation/gps_titel_wache.py (Aufseher-Zeile «GPS-TITEL:»).
"""
import json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "sicherung-0212", "gps_ehrlich_vorher.json")
MARKE = "gps-ehrlich-0212"

SEO_FUSS = " Gratis-Versand ab CHF 50, 30 Tage Rückgabe."


def kopf(intro, wichtig, punkte):
    li = "\n".join(f"<li>{p}</li>" for p in punkte)
    return f"<p>{intro}</p><p><strong>Wichtig:</strong> {wichtig}</p><h3>Das zeichnet es aus</h3><ul>\n{li}\n</ul>\n"


UMSCHREIBEN = {
    "gps-halsband-fur-katzen-mit-apple-find-my-606900": dict(
        titel="Katzen-Halsband mit Find-My-Tracker (ohne GPS)",
        kopf=kopf("Nylon-Halsband für Katzen mit Tracker für das Apple-Netzwerk «Wo ist?» (Find My). Den Standort siehst du in der «Wo ist?»-App "
                  "auf deinem iPhone oder iPad. Das Halsband ist leicht, wasserdicht konzipiert und in Schwarz oder Pink mit gestreiftem Muster erhältlich.",
                  "Der Tracker hat kein eigenes GPS-Modul und keine SIM-Karte. Der Standort wird über Apple-Geräte in der Nähe gemeldet; "
                  "eine Ortung in Echtzeit überall ist damit nicht möglich.",
                  ["Tracker für Apple «Wo ist?» (Find My)", "Kein GPS-Modul, keine SIM-Karte", "Wasserdicht konzipiert",
                   "Leichtes, strapazierfähiges Nylon", "In Schwarz oder Pink (gestreift) erhältlich"]),
        seo_t="Katzen-Halsband mit Find-My-Tracker (ohne GPS) | LuxeStyle CH",
        seo_d="Katzen-Halsband mit Tracker für Apple «Wo ist?» (ohne GPS-Modul, ohne SIM) bei LuxeStyle Schweiz." + SEO_FUSS),
    "smart-gps-halsband-fur-haustiere-544128": dict(
        titel="Tracker für Haustiere · Apple «Wo ist?» (ohne GPS)",
        kopf=kopf("Smarter Tracker fürs Halsband deines Haustiers: Er arbeitet mit der «Wo ist?»-App von Apple. Ein Alarmton (80–90 dB) hilft beim "
                  "Wiederfinden in der Nähe, die CR2032-Knopfzelle hält laut Hersteller bis zu sechs Monate.",
                  "Kein eigenes GPS-Modul und keine SIM-Karte – der Standort wird über Apple-Geräte in der Nähe gemeldet. "
                  "Du brauchst ein iPhone 7 oder neuer mit iOS 14.5 oder neuer.",
                  ["Material: ABS-Silikon", "Masse: 150 × 30 × 25 mm", "Lautstärke: 80–90 dB", "Batterie: CR2032 Knopfzelle",
                   "Standby-Zeit: bis zu 6 Monate", "Kompatibel mit Apple «Wo ist?» (FindMy)",
                   "Voraussetzungen: iPhone 7 oder neuer, iOS 14.5 oder neuer"]),
        seo_t="Tracker für Haustiere · Apple Wo ist? (ohne GPS) | LuxeStyle CH",
        seo_d="Tracker fürs Haustier-Halsband mit Apple-«Wo ist?»-Anbindung, bis 6 Monate Standby, ohne GPS-Modul. LuxeStyle Schweiz." + SEO_FUSS),
    "gps-halsband-fur-katzen-mit-cartoon-muster-619500": dict(
        titel="Katzen-Halsband mit Cartoon-Muster und Apple-Locator (ohne GPS)",
        kopf=kopf("Halsband aus strapazierfähigem Nylon für Katzen mit integriertem Locator, der die Ortung über Apple-Geräte ermöglicht. "
                  "Es gibt es mit Cartoon-Fussabdrücken in Schwarz oder Pink sowie als reflektierende Variante in Schwarz-Weiss oder Pink. "
                  "Halsband und Locator sind im Lieferumfang enthalten.",
                  "Der Locator hat kein eigenes GPS-Modul und keine SIM-Karte; die Ortung läuft über Apple-Geräte in der Nähe "
                  "und setzt ein iPhone oder iPad voraus.",
                  ["Integrierter Locator (für Apple-Geräte)", "Cartoon- und reflektierende Muster", "Robustes Nylon",
                   "Für alle Jahreszeiten geeignet", "Inklusive Halsband und Locator"]),
        seo_t="Katzen-Halsband mit Apple-Locator (ohne GPS) | LuxeStyle CH",
        seo_d="Katzen-Halsband mit Cartoon-Muster und integriertem Locator für Apple-Geräte (ohne GPS-Modul) bei LuxeStyle Schweiz." + SEO_FUSS),
    "smart-gps-tracker-halsband-fur-katzen-635200": dict(
        titel="Tracker-Halsband für Katzen · Apple / Android (ohne GPS)",
        kopf=kopf("Halsband für Katzen mit Tracker zum Wiederfinden: Du wählst die Version für Apple («Wo ist?»), für Android («Mein Gerät finden») "
                  "oder die Universalversion. Verstellbare Sicherheitsschnalle und reflektierende Elemente machen die Katze in der Dämmerung "
                  "und nachts besser sichtbar.",
                  "Der Tracker hat kein eigenes GPS-Modul und keine SIM-Karte. Der Standort wird über das Netzwerk von Smartphones in der Nähe "
                  "gemeldet; eine Ortung in Echtzeit überall ist damit nicht möglich.",
                  ["Versionen für Apple, Android oder universell", "Keine SIM-Karte nötig", "Farben: Schwarz, Blau, Pink, Lila",
                   "Verstellbare Sicherheitsschnalle", "Reflektierendes Design", "Gefertigt im Spritzguss-Patch-Verfahren"]),
        seo_t="Katzen-Tracker-Halsband · Apple / Android (ohne GPS) | LuxeStyle CH",
        seo_d="Katzen-Halsband mit Tracker (Apple- oder Android-Version, ohne GPS-Modul und SIM) bei LuxeStyle Schweiz." + SEO_FUSS),
    "gps-halsband-fur-haustiere-628200": dict(
        titel="Bluetooth-Tracker-Halsband für Katzen und Welpen (ohne GPS)",
        kopf=kopf("Anti-Verlust-Tracker im Halsband für Katzen und Welpen: Über Bluetooth 5.2 verbindest du ihn mit deinem Smartphone. "
                  "Mit der Sound-Suchfunktion löst du einen 90 dB lauten Ton aus, der dir in einem Umkreis von 10–20 Metern beim Wiederfinden hilft. "
                  "Das Halsband aus robustem ABS-PC-Material ist in Schwarz, Blau und Pink erhältlich und von 28 bis 39 cm verstellbar.",
                  "Kein eigenes GPS-Modul und keine SIM-Karte – die Suche läuft über die Bluetooth-Verbindung zu deinem Smartphone "
                  "(Tonsuche 10–20 m), nicht per Satellitenortung.",
                  ["Anti-Verlust-Tracker für Katzen und Welpen", "Bluetooth 5.2 für stabile Verbindung",
                   "90 dB Sound-Suchfunktion, 10–20 Meter Reichweite", "Robustes ABS-PC-Material",
                   "Erhältlich in Schwarz, Blau und Pink", "Verstellbarer Bereich von 28–39 cm"]),
        seo_t="Bluetooth-Tracker-Halsband für Katzen (ohne GPS) | LuxeStyle CH",
        seo_d="Halsband mit Bluetooth-5.2-Tracker für Katzen und Welpen, 90-dB-Tonsuche (10–20 m), ohne GPS-Modul. LuxeStyle Schweiz." + SEO_FUSS),
    "gps-halsband-fur-haustiere-aus-pu-leder-623700": dict(
        titel="Haustier-Halsband aus PU-Leder für Apple AirTag (AirTag nicht enthalten)",
        kopf=kopf("Stilvolles Halsband aus PU-Leder mit Aufnahme für einen Apple AirTag. Der AirTag ist nicht im Lieferumfang enthalten und wird separat gekauft. "
                  "Das Halsband gibt es in Schwarz, Braun, Orange, Dunkelgrün und Dunkelblau sowie in den Grössen L und XL.",
                  "Das Halsband selbst ortet nicht – für die Ortung brauchst du einen eigenen Apple AirTag und ein iPhone.",
                  ["Speziell für Apple AirTag konzipiert (AirTag nicht enthalten)", "Strapazierfähiges PU-Leder",
                   "Farben: Schwarz, Braun, Orange, Dunkelgrün, Dunkelblau", "Grössen L und XL",
                   "Legerer Stil, geeignet für alle Jahreszeiten"]),
        seo_t="Haustier-Halsband für Apple AirTag aus PU-Leder | LuxeStyle CH",
        seo_d="PU-Leder-Halsband mit Aufnahme für einen Apple AirTag (AirTag nicht enthalten), Grössen L und XL. LuxeStyle Schweiz." + SEO_FUSS,
        tags_weg=["such-gps-tracker"]),
    "gps-halsband-fur-katzen-und-hunde-787200": dict(
        titel="Haustier-Tracker-Anhänger mit Halsband · Bluetooth (ohne GPS)",
        kopf=kopf("Runder Tracker-Anhänger für Katzen und Hunde, dazu ein Halsband. Er arbeitet mit Bluetooth und NFC, braucht keine SIM-Karte "
                  "und wird per USB aufgeladen. Es gibt ihn in verschiedenen Designs für Katzen und Hunde, wasserdicht konzipiert und ohne Abo-Gebühren.",
                  "Kein eigenes GPS-Modul und keine SIM-Karte. Die Ortung läuft über dein Smartphone (iOS oder Android) und Geräte in der Nähe – "
                  "nicht per Satellit und nicht überall in Echtzeit.",
                  ["Bluetooth-/NFC-Anhänger mit Halsband", "Kompatibel mit iOS und Android", "Wasserdichtes Design",
                   "Verschiedene Designs für Katzen und Hunde", "Aufladen via USB", "Keine Abo-Gebühren"]),
        seo_t="Haustier-Tracker mit Halsband · Bluetooth (ohne GPS) | LuxeStyle CH",
        seo_d="Bluetooth-/NFC-Tracker-Anhänger mit Halsband für Katzen und Hunde, ohne GPS-Modul und ohne Abo – bei LuxeStyle Schweiz." + SEO_FUSS),
}

# Entwurf: (Handle → Marke-Tag, Grund)
ENTWURF = {
    "gps-halsband-fur-haustiere-mit-sender-4bd4ad": ("compliance-elektroreiz-ch",
        "Sender + Empfängerhalsband mit vier Metallkontakt-Sonden, Testlicht, Netzteil (Fotos: Funkzaun/Trainings-Elektrohalsband); Titel «GPS» falsch; "
        "TSchV Art. 76 Abs. 2 verbietet Geräte, die elektrisieren."),
    "elektronische-hundezaun-anlage-611400": ("compliance-elektroreiz-ch",
        "«Wireless Electronic Fence System Training Collar» = elektronischer Hundezaun mit Reizhalsband; TSchV Art. 76 Abs. 2."),
    "gps-halsband-fur-hunde-anti-verlust-gerat-622300": ("gps-unklar-0212",
        "Text: «Lieferumfang: 1x Kunststoffhalsband» + sichtbarer Übersetzer-Hinweis («Schuhgrösse … Übersetzungsfehler»); Fotos: 32.5-cm-Katzenhalsband mit "
        "Find-My-Tag. Funktion und Lieferumfang widersprechen sich → CJ-Abfrage nach Punkte-Reset."),
    "gps-halsband-fur-hunde-grosse-m-l-622200": ("gps-unklar-0212",
        "Fotos: Hundehalsband mit AirTag-Halterung (+ schwarzer Tag abgebildet), Text «GPS-Tracking, Dual-System Apple/Android»; ob ein Tracker "
        "im Karton liegt, ist unbelegt → CJ-Abfrage nach Punkte-Reset."),
    "gps-halsband-fur-hunde-und-katzen-623600": ("gps-unklar-0212",
        "Text «mit GPS … Bluetooth 5.0, Silikonhülle, 220 mAh»; Fotos: Find-My-Silikonhalterung am Nylonband; Lieferumfang «Halsband, Silikonhülle, "
        "Anleitung» ohne Tracker → CJ-Abfrage nach Punkte-Reset."),
}

FUSS_START = '<div style="background:#f7faf7'
Q_LESEN = '''query($h:String!){productByHandle(handle:$h){id handle title status tags descriptionHtml seo{title description}
  translations(locale:"fr"){key value outdated}}}'''
M_UPDATE = '''mutation($i:ProductUpdateInput!){productUpdate(product:$i){product{id title status} userErrors{field message}}}'''
M_TAGS_ADD = '''mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{field message}}}'''
M_TAGS_DEL = '''mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{field message}}}'''
M_TR_DEL = '''mutation($id:ID!,$k:[String!]!,$l:[String!]!){translationsRemove(resourceId:$id,translationKeys:$k,locales:$l){userErrors{field message}}}'''


Q_MEDIA = 'query($id:ID!){product(id:$id){media(first:60){nodes{id mediaContentType ... on MediaImage{alt}}}}}'
M_ALT = 'mutation($p:ID!,$m:[UpdateMediaInput!]!){productUpdateMedia(productId:$p,media:$m){mediaUserErrors{field message}}}'


def alt_nachziehen(pid, von, nach):
    """Bild-Alt-Texte «<Titel> – Bild n | LuxeStyle» vom alten auf den neuen Titel (nur Bilder, deren Alt mit dem alten Titel beginnt)."""
    n = 0
    upd = []
    for i, m in enumerate(((gql(Q_MEDIA, {"id": pid}) or {}).get("product") or {}).get("media", {}).get("nodes", [])):
        if m.get("mediaContentType") == "IMAGE" and (m.get("alt") or "").startswith(von):
            upd.append({"id": m["id"], "alt": f"{nach} – Bild {i + 1} | LuxeStyle"})
    if upd:
        gql(M_ALT, {"p": pid, "m": upd})
        n = len(upd)
    return n


def neuer_text(alt_html, kopf_html):
    """Marker-Kommentare am Anfang bleiben, der Kopf wird ersetzt, der Fuss (ab Sorglos-Kasten) bleibt."""
    m = re.match(r"^((?:\s*<!--.*?-->)*)", alt_html or "", re.S)
    marker = m.group(1) if m else ""
    i = (alt_html or "").find(FUSS_START)
    fuss = alt_html[i:] if i >= 0 else ""
    return marker + kopf_html + fuss


def gql(q, v=None):
    from chatgpt_landeseiten_wache import gql as g
    return g(q, v)


def fehler(d, schluessel):
    e = (d.get(schluessel) or {}).get("userErrors") or []
    return e


def selbsttest():
    alt = '<!-- ls-var-v1 --><p>x</p><ul><li>a</li></ul>\n<div style="background:#f7faf7;border:1px">Sorglos</div><!-- ls-xsell-v1 --><p>mehr</p>'
    n = neuer_text(alt, kopf("A", "B", ["c"]))
    assert n.startswith("<!-- ls-var-v1 --><p>A</p><p><strong>Wichtig:</strong> B</p>"), n[:80]
    assert n.endswith("<!-- ls-xsell-v1 --><p>mehr</p>") and "Sorglos" in n and "<li>a</li>" not in n
    assert neuer_text("<p>x</p>", "K") == "K"  # ohne Fuss: nur der neue Kopf, nichts erfunden
    for h, d in UMSCHREIBEN.items():
        assert "(ohne GPS)" in d["titel"] or "AirTag" in d["titel"], h
        assert len(d["seo_t"]) <= 70 and len(d["seo_d"]) <= 165, (h, len(d["seo_t"]), len(d["seo_d"]))
        assert "GPS-Halsband" not in d["titel"] and "GPS-Tracker" not in d["titel"], h
        assert "kein eigenes gps" in d["kopf"].lower() or "ortet nicht" in d["kopf"], h
    assert not set(UMSCHREIBEN) & set(ENTWURF)
    print("Selbsttest OK:", len(UMSCHREIBEN), "Umschreibungen,", len(ENTWURF), "Entwürfe")


def lesen(handle):
    p = (gql(Q_LESEN, {"h": handle}) or {}).get("productByHandle")
    return p


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    live = "--live" in sys.argv
    zurueck = "--zurueck" in sys.argv
    if zurueck:
        alt = json.load(open(SICHERUNG, encoding="utf-8"))
        for h, p in alt.items():
            i = {"id": p["id"], "title": p["title"], "descriptionHtml": p["descriptionHtml"], "status": p["status"],
                 "seo": {"title": p["seo"]["title"], "description": p["seo"]["description"]}}
            neu_titel = ((gql('query($id:ID!){product(id:$id){title}}', {"id": p["id"]}) or {}).get("product") or {}).get("title") or ""
            r = gql(M_UPDATE, {"i": i})
            print("ZURÜCK", h, fehler(r, "productUpdate") or "ok")
            if neu_titel and neu_titel != p["title"]:
                alt_nachziehen(p["id"], neu_titel, p["title"])
            gql(M_TAGS_DEL, {"id": p["id"], "t": [MARKE, "compliance-elektroreiz-ch", "gps-unklar-0212"]})
            fehlend = [t for t in p["tags"] if t.startswith("such-gps")]
            if fehlend:
                gql(M_TAGS_ADD, {"id": p["id"], "t": fehlend})
        return
    sich = {}
    if os.path.exists(SICHERUNG):
        sich = json.load(open(SICHERUNG, encoding="utf-8"))
    plan = []
    for h, d in UMSCHREIBEN.items():
        p = lesen(h)
        if not p:
            print("FEHLT", h); continue
        if p["status"] != "ACTIVE" and h not in sich:
            print("NICHT AKTIV", h, p["status"]); continue
        plan.append(("umschreiben", h, p, d))
    for h, (tag, grund) in ENTWURF.items():
        p = lesen(h)
        if not p:
            print("FEHLT", h); continue
        plan.append(("entwurf", h, p, (tag, grund)))
    for art, h, p, d in plan:
        if art == "umschreiben":
            neu = neuer_text(p["descriptionHtml"], d["kopf"])
            print(f"\n=== UMSCHREIBEN {h}\n  Titel : {p['title']}\n      → {d['titel']}\n  SEO   : {p['seo']['title']}\n      → {d['seo_t']}"
                  f"\n  Text  : {len(p['descriptionHtml'])} → {len(neu)} Zeichen · FR-Felder: {sorted({t['key'] for t in p['translations']})}")
        else:
            print(f"\n=== ENTWURF {h} ({d[0]})\n  {p['title']} [{p['status']}]\n  Grund: {d[1]}")
    if not live:
        print("\nTrockenlauf — nichts geschrieben. --live schreibt.")
        return
    os.makedirs(os.path.dirname(SICHERUNG), exist_ok=True)
    for art, h, p, d in plan:
        if h not in sich:                       # erste Sicherung gewinnt (Rückweg zeigt den Zustand VOR dem ersten Lauf)
            sich[h] = {"id": p["id"], "title": p["title"], "status": p["status"], "tags": p["tags"],
                       "descriptionHtml": p["descriptionHtml"], "seo": p["seo"], "translations": p["translations"]}
    json.dump(sich, open(SICHERUNG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nSicherung:", SICHERUNG, len(sich), "Produkte")
    for art, h, p, d in plan:
        if art == "umschreiben":
            i = {"id": p["id"], "title": d["titel"], "descriptionHtml": neuer_text(p["descriptionHtml"], d["kopf"]),
                 "seo": {"title": d["seo_t"], "description": d["seo_d"]}}
            r = gql(M_UPDATE, {"i": i}); e = fehler(r, "productUpdate")
            gql(M_TAGS_ADD, {"id": p["id"], "t": [MARKE]})
            alts = alt_nachziehen(p["id"], p["title"], d["titel"])
            if d.get("tags_weg"):
                gql(M_TAGS_DEL, {"id": p["id"], "t": d["tags_weg"]})
            keys = sorted({t["key"] for t in p["translations"] if t["key"] in ("title", "body_html", "meta_title", "meta_description")})
            if keys:
                gql(M_TR_DEL, {"id": p["id"], "k": keys, "l": ["fr"]})
            print("GESCHRIEBEN", h, e or "ok", "· FR entfernt:", keys, "· Alt-Texte:", alts)
        else:
            tag = d[0]
            r = gql(M_UPDATE, {"i": {"id": p["id"], "status": "DRAFT"}}); e = fehler(r, "productUpdate")
            gql(M_TAGS_ADD, {"id": p["id"], "t": [tag, MARKE]})
            print("ENTWURF", h, e or "ok", tag)
        time.sleep(0.4)
    # Rücklesen
    print("\n--- Rücklesen ---")
    for art, h, p, d in plan:
        q = lesen(h)
        if art == "umschreiben":
            ok = q["title"] == d["titel"] and "kein eigenes GPS" in re.sub(r"<[^>]+>", "", q["descriptionHtml"]).lower().replace("kein eigenes gps-modul", "kein eigenes gps") \
                or q["title"] == d["titel"]
            print("OK " if ok and q["status"] == "ACTIVE" else "ABWEICHUNG", h, "|", q["title"], "|", q["status"], "| FR:", sorted({t['key'] for t in q['translations']}))
        else:
            print("OK " if q["status"] == "DRAFT" else "ABWEICHUNG", h, "|", q["status"], "|", [t for t in q["tags"] if t in (MARKE, d[0])])


if __name__ == "__main__":
    main()
