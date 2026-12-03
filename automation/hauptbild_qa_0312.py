#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hauptbild_qa_0312.py — 27 Hauptbilder, die die Ware nicht zeigen, gegen ein VORHANDENES sauberes Bild desselben Produkts tauschen (03.12.2026, Top-Landeseiten-QA, Bündel B22 und B23).

BEFUND (zwei unabhängige Prüfer, je am echten Shop nachgestellt und an den Bildern selbst gesichtet): bei diesen Produkten ist das erste Medium (= Kachel in der Kollektion, Hero-Kollage, og:image, Google-Bild
bei Produkten ohne Variantenbild) eine Lieferanten-Infografik, eine Masszeichnung mit «40cm/15.74inch», ein Farbmuster («ROPE COLOR S160»), eine leere Verpackung oder ein Logo-Bild — das Foto der Ware liegt weiter hinten.
Gruppe B22 (13 + 3): das Lieferanten-Erstbild wurde ungeprüft übernommen; die Wächter sind für Mass-/Codebeschriftung und helle Schrift auf dunklem Grund blind (`hauptbild_ohne_text.py` zählt nur lateinische Wörter ≥ 4).
Gruppe B23 (11): hier hat der eigene Tagesreiniger `textbild_fix.py` das Erstbild VERSCHLECHTERT — seine Dunkel-Lauf-Heuristik hält ruhige Fotos mit Struktur für «Text» (Score 22–79) und stellte das «leerste» Bild nach vorn
(leere Schachtel, dunkle Deckelkante, Roségold statt Silber). Belegt am Ledger `dropship/_textbild_hits.txt` («44->0», «22->0», «78->0», «56->1») und an den Alt-Texten (CJ-Originalreihenfolge).

WAS ES TUT: je Produkt EIN `productReorderMedia` — das vorhandene, gesichtete Bild kommt an Position 1. Kein Upload, kein Löschen, nur die Reihenfolge (umkehrbar: `--zurueck` stellt das alte Erstbild wieder vorn).
Vorher je Produkt fail-closed geprüft: Produkt ACTIVE, Zielbild im Produkt, READY, beide Kanten ≥ 500 px, das aktuelle Erstbild ist noch genau das gesichtete (hat jemand anderes es inzwischen geändert, wird NICHT überschrieben),
Produkt nicht in der Bildtausch-Sperre und nicht in der Werbetest-Sperre. Danach zurückgelesen (`featuredMedia` = Ziel).
SCHUTZ GEGEN PING-PONG: `textbild_fix.py` überspringt ein Produkt, dessen Quittung (Produkt → Media-ID des Hauptbilds) zur ersten Media-ID passt (`dropship/_textbild_geprueft.txt`). Die Quittung für das neue Erstbild wird VOR dem Umsortieren
angehängt — sonst stuft der Reiniger 7 der 11 Ziele aus B23 (und das saubere Foto der Gaming-Maus) wieder als «Textbild» ein und dreht zurück. Zusätzlich eine Zeile in `dropship/_hauptbild_umsortiert.txt` (Sichtungs-Ledger der Sitzung).

NICHT angefasst (Entscheid/Sichtung je Produkt nötig): Variantenbilder, die selbst die Infografik sind (Kristallzweig, Vintage-Cap), Bauhaus-Wanddeko (einziges sauberes Foto 418 px), Skull-Ring (nur zwei Medien, beide mit Logo),
Scheich-Karton (Konzept «Textbild bleibt als Zusatzansicht»), Wolfszahn-Kette (Massangabe zulässig), POD-Rohlinge, Rizinus-Seite.

  python3 automation/hauptbild_qa_0312.py                       # Trockenlauf: je Produkt «tun / schon / überspringen» mit Grund
  python3 automation/hauptbild_qa_0312.py --bogen ORDNER       # Vorher/Nachher-Kontaktbögen (alt | neu) zum Ansehen schreiben
  SCHARF=1 python3 automation/hauptbild_qa_0312.py             # schreibt (Ledger dropship/hauptbild-qa-0312.json), liest zurück
  SCHARF=1 python3 automation/hauptbild_qa_0312.py --zurueck   # altes Erstbild wieder nach vorn
  python3 automation/hauptbild_qa_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "hauptbild-qa-0312.json")
QUITTUNG = os.path.join(REPO, "dropship", "_textbild_geprueft.txt")
SICHTUNG = os.path.join(REPO, "dropship", "_hauptbild_umsortiert.txt")
MIN_KANTE = 500

# (Produkt-ID, neues erstes Medium, bisheriges erstes Medium, Name) — aus den Fix-Listen der beiden Prüfer, vom Skript nachgemessen und von der Sitzung an den Kontaktbögen gesichtet.
PLAN = [
    ("15450834370945", "69887001952641", "69887001919873", "Glowing Gaming Maus"),
    ("15479401873793", "70341396398465", "70341396038017", "Over-Ear Gaming Headset"),
    ("16613782159751", "77488849813895", "77488849781127", "Gaming-Tastatur Hintergrundbeleuchtung"),
    ("16655152841095", "77791386927495", "77791386861959", "Smart Lamp"),
    ("16603321893255", "77434746110343", "77434746044807", "Kurzmantel mit Fellkragen"),
    ("15454914871681", "69942142468481", "69942142206337", "Wellen Lockenstab"),
    ("15485614752129", "70397162357121", "70397161668993", "Ohrclips Zirkonia"),
    ("15470352040321", "70136290115969", "70136290083201", "Blumen-Ohrclip"),
    ("15450829750657", "69886890541441", "69886890246529", "Schmetterling Ohrclip"),
    ("15509924544897", "70628680237441", "70628680139137", "Fire Maple Kochsystem"),
    ("16639107531143", "77671323566471", "77671322288519", "Abstrakte Linien Wandbilder"),
    ("15428421386625", "69664280478081", "69664280445313", "Kreuz-Halskette Gold"),
    ("16655205466503", "77791807963527", "77791807799687", "28-teiliges Kugel-Set"),
    ("16603324744071", "77434762756487", "77434762723719", "Kompakter Fellkapuzenmantel"),
    ("15509380432257", "70626644230529", "70626644033921", "Biolomix Stabmixer"),
    ("16652078940551", "77778001265031", "77778001396103", "Wandbild mit Landschaftsmotiv"),
    ("15509364244865", "70625126220161", "70625126351233", "Quarz-Uhr"),
    ("15491989438849", "70458785661313", "70458784514433", "Herz-Halskette"),
    ("15516217606529", "70676733821313", "70676733952385", "Kerzenhalter"),
    ("16752079602055", "78296296358279", "78296296227207", "Gesichtspflegegerät"),
    ("15431537033601", "69696676594049", "77410482717063", "Goutte"),
    ("15493618893185", "70473480307073", "70473480143233", "Swan Make-up-Set"),
    ("15525272977793", "70808440865153", "70808441061761", "35-Farben-Glitter-Palette"),
    ("15455517966721", "69947355758977", "69947355660673", "Latein-Tanzschuhe"),
    ("15509388984705", "70626783691137", "70626783592833", "Familiennamen-Armband"),
    ("15508405059969", "70613374763393", "70613374599553", "3D-Kupferarmband"),
    ("15481774211457", "70361850413441", "70361850118529", "Tanzschuhe antik"),
]

Q = ('query($id:ID!){ product(id:$id){ id handle title status featuredMedia{ id } '
     'media(first:60){ nodes{ id mediaContentType ... on MediaImage{ status image{ url width height } } } } } }')
M_MOVE = 'mutation($id:ID!,$m:[MoveInput!]!){ productReorderMedia(id:$id,moves:$m){ userErrors{ field message } } }'


def gid_p(n):
    return f"gid://shopify/Product/{n}"


def gid_m(n):
    return f"gid://shopify/MediaImage/{n}"


def bewerten(p, neu, alt, kante_pruefen=True):
    """(aktion, grund) — aktion 'tun' | 'schon' | 'skip'. Rein, ohne Netz; p = Produkt-Dict der Abfrage Q (oder None). Im Rückweg ohne Kantenprüfung (das alte Erstbild muss zurück dürfen)."""
    if not p:
        return "skip", "Produkt nicht gefunden"
    if p.get("status") != "ACTIVE":
        return "skip", f"Produkt nicht aktiv ({p.get('status')})"
    medien = [m for m in (p.get("media") or {}).get("nodes", []) if m]
    ids = [m.get("id") for m in medien]
    if gid_m(neu) not in ids:
        return "skip", "Zielbild nicht mehr im Produkt"
    ziel = medien[ids.index(gid_m(neu))]
    if ziel.get("mediaContentType") != "IMAGE" or ziel.get("status") != "READY":
        return "skip", "Zielbild nicht fertig (kein READY-Bild)"
    bild = ziel.get("image") or {}
    kante = min(bild.get("width") or 0, bild.get("height") or 0)
    if kante_pruefen and kante < MIN_KANTE:
        return "skip", f"Zielbild zu klein ({bild.get('width')}×{bild.get('height')} < {MIN_KANTE} px)"
    erst = ids[0] if ids else None
    if erst == gid_m(neu):
        return "schon", "Zielbild steht schon vorn"
    if erst != gid_m(alt):
        return "skip", f"Erstbild hat sich seit der Sichtung geändert ({str(erst).split('/')[-1]} statt {alt}) — nicht überschrieben"
    return "tun", f"Zielbild an Position {ids.index(gid_m(neu)) + 1} → 1"


def quittungszeile(pid, neu):
    return f"{gid_p(pid)}\t{gid_m(neu)}\n"


def sichtungszeile(pid, pos, grund):
    return f"{pid}\tbild-{pos}-nach-vorn\t{grund}\n"


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")

    def prod(erst="1", ziel="2", status="ACTIVE", zs="READY", w=800, h=800, typ="IMAGE", extra=()):
        nodes = [{"id": gid_m(erst), "mediaContentType": "IMAGE", "status": "READY", "image": {"url": "u", "width": 900, "height": 900}}]
        nodes.append({"id": gid_m(ziel), "mediaContentType": typ, "status": zs, "image": {"url": "v", "width": w, "height": h}})
        nodes += list(extra)
        return {"id": gid_p(9), "handle": "x", "status": status, "media": {"nodes": nodes}}
    gleich("alles in Ordnung → tun", bewerten(prod(), "2", "1")[0], "tun")
    gleich("Position im Grund", bewerten(prod(), "2", "1")[1], "Zielbild an Position 2 → 1")
    gleich("Ziel steht schon vorn → schon", bewerten(prod(erst="2", ziel="1"), "2", "1")[0], "schon")
    gleich("Erstbild anders als gesichtet → skip (nie überschreiben)", bewerten(prod(erst="7"), "2", "1")[0], "skip")
    gleich("Produkt DRAFT → skip", bewerten(prod(status="DRAFT"), "2", "1")[0], "skip")
    gleich("Produkt fehlt → skip", bewerten(None, "2", "1")[0], "skip")
    gleich("Zielbild fehlt → skip", bewerten(prod(), "5", "1")[0], "skip")
    gleich("Zielbild nicht READY → skip", bewerten(prod(zs="PROCESSING"), "2", "1")[0], "skip")
    gleich("Zielbild 499 px → skip", bewerten(prod(w=499, h=900), "2", "1")[0], "skip")
    gleich("Zielbild 500 px → tun", bewerten(prod(w=500, h=500), "2", "1")[0], "tun")
    gleich("Ziel ist ein Video → skip", bewerten(prod(typ="VIDEO"), "2", "1")[0], "skip")
    gleich("Rückweg: altes Erstbild unter 500 px darf trotzdem zurück", bewerten(prod(w=300, h=300), "2", "1", kante_pruefen=False)[0], "tun")
    gleich("27 Einträge", len(PLAN), 27)
    gleich("alle Produkte verschieden", len({p for p, _, _, _ in PLAN}), 27)
    gleich("kein Eintrag mit gleichem alt und neu", [p for p, a, b, _ in PLAN if a == b], [])
    gleich("alle IDs numerisch und lang genug", all(x.isdigit() and len(x) >= 14 for e in PLAN for x in e[:3]), True)
    gleich("kein Rizinus-/Geschenkkarten-Eintrag", [e[3] for e in PLAN if "izinus" in e[3] or "eschenkkarte" in e[3]], [])
    gleich("Quittungszeile: Produkt-GID TAB Media-GID", quittungszeile("5", "7"), "gid://shopify/Product/5\tgid://shopify/MediaImage/7\n")
    gleich("Quittungszeile wird von textbild_fix so gelesen (zwei Spalten, Schlüssel = Produkt)", dict([quittungszeile("5", "7").rstrip("\n").split("\t")[:2]]), {"gid://shopify/Product/5": "gid://shopify/MediaImage/7"})
    gleich("Sichtungszeile im Format von erstbild_nach_vorn.py", sichtungszeile("5", 4, "qa0312"), "5\tbild-4-nach-vorn\tqa0312\n")
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def gesperrt(handle, pid):
    """Bildtausch-Sperre (Google-Bildtausch hat das Hauptbild bewusst gesetzt) oder Werbetest-Sperre → nicht anfassen."""
    try:
        import bildtausch_sperre
        if bildtausch_sperre.ist_gesperrt(handle=handle, gid=gid_p(pid)):
            return "Bildtausch-Sperre"
    except Exception as e:
        return f"Bildtausch-Sperre nicht lesbar ({type(e).__name__}) — fail-closed"
    try:
        import werbetest_sperre
        if werbetest_sperre.gesperrt(handle) or werbetest_sperre.gesperrt(gid_p(pid)):
            return "Werbetest-Sperre"
    except Exception as e:
        return f"Werbetest-Sperre nicht lesbar ({type(e).__name__}) — fail-closed"
    return ""


def bogen(gql, ordner):
    """Je 5 Produkte ein Blatt: links das heutige Erstbild, rechts das Zielbild — zum Ansehen (ob das Zielbild die Ware besser zeigt, entscheidet kein Skript)."""
    import io
    import urllib.request
    from PIL import Image, ImageDraw
    os.makedirs(ordner, exist_ok=True)
    zeilen = []
    for pid, neu, alt, name in PLAN:
        p = gql(Q, {"id": gid_p(pid)}).get("product")
        if not p:
            continue
        nodes = {m["id"]: m for m in p["media"]["nodes"] if m}
        erst = p["media"]["nodes"][0]
        ziel = nodes.get(gid_m(neu))
        if not ziel:
            continue

        def holen(m):
            url = ((m or {}).get("image") or {}).get("url")
            if not url:
                return Image.new("RGB", (260, 260), (200, 200, 200))
            try:
                im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())).convert("RGB")
            except Exception:
                return Image.new("RGB", (260, 260), (200, 100, 100))
            im.thumbnail((260, 260))
            fond = Image.new("RGB", (260, 260), (245, 245, 245))
            fond.paste(im, ((260 - im.width) // 2, (260 - im.height) // 2))
            return fond
        zeilen.append((name, pid, holen(erst), holen(ziel), erst["id"].split("/")[-1], neu))
    blatt = 0
    for i in range(0, len(zeilen), 5):
        teil = zeilen[i:i + 5]
        b = Image.new("RGB", (560 + 300, 300 * len(teil)), (255, 255, 255))
        d = ImageDraw.Draw(b)
        for j, (name, pid, a, n, ae, ne) in enumerate(teil):
            y = j * 300
            b.paste(a, (10, y + 20))
            b.paste(n, (290, y + 20))
            d.text((10, y + 3), f"HEUTE vorn  {ae}", fill=(160, 0, 0))
            d.text((290, y + 3), f"NEU vorn    {ne}", fill=(0, 110, 0))
            d.text((570, y + 20), name[:34], fill=(0, 0, 0))
            d.text((570, y + 40), f"Produkt {pid}", fill=(90, 90, 90))
        blatt += 1
        b.save(os.path.join(ordner, f"vorher_nachher_{blatt}.jpg"), quality=82)
    print(f"{blatt} Blätter nach {ordner} ({len(zeilen)} Produkte)")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    if "--bogen" in argv:
        bogen(gql, argv[argv.index("--bogen") + 1])
        return 0
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    zaehler = {"tun": 0, "schon": 0, "skip": 0, "ok": 0, "fehler": 0}
    for pid, neu, alt, name in PLAN:
        p = (gql(Q, {"id": gid_p(pid)}) or {}).get("product")
        if rueck:
            e = ledger.get(pid)
            if not e:
                print(f"{name[:34]:34} — nicht im Ledger, nichts zurückzustellen")
                continue
            neu, alt = e["alt"], e["neu"]            # Richtung umdrehen: das ALTE Erstbild soll wieder vorn stehen
        aktion, grund = bewerten(p, neu, alt, kante_pruefen=not rueck)
        zaehler[aktion] += 1
        print(f"{name[:34]:34} {aktion:5} {grund}" + ("" if scharf or aktion != "tun" else "  (TROCKEN)"))
        if aktion != "tun" or not scharf:
            continue
        if not rueck:
            sp = gesperrt(p.get("handle"), pid)
            if sp:
                print(f"{'':34} ↳ übersprungen: {sp}")
                zaehler["tun"] -= 1
                zaehler["skip"] += 1
                continue
            ledger.setdefault(pid, {"alt": alt, "neu": neu, "name": name, "handle": p.get("handle"), "reihenfolge_vorher": [m["id"].split("/")[-1] for m in p["media"]["nodes"] if m]})
            json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
            with open(QUITTUNG, "a", encoding="utf-8") as q:      # VOR dem Umsortieren: textbild_fix überspringt das Produkt, solange diese Media-ID vorn steht
                q.write(quittungszeile(pid, neu))
        pos = [m["id"] for m in p["media"]["nodes"] if m].index(gid_m(neu)) + 1
        r = gql(M_MOVE, {"id": gid_p(pid), "m": [{"id": gid_m(neu), "newPosition": "0"}]})["productReorderMedia"]
        if r["userErrors"]:
            print(f"{'':34} ↳ FEHLER {r['userErrors']}")
            zaehler["fehler"] += 1
            continue
        ok = False
        for _ in range(10):
            time.sleep(2.0)
            q = (gql(Q, {"id": gid_p(pid)}) or {}).get("product") or {}
            erst = ((q.get("media") or {}).get("nodes") or [{}])[0].get("id")
            ok = erst == gid_m(neu) and (q.get("featuredMedia") or {}).get("id") == gid_m(neu)
            if ok:
                break
        print(f"{'':34} ↳ " + ("RÜCKGELESEN ✓ Erstbild + featuredMedia = Ziel" if ok else "⚠️ RÜCKLESEN FEHLT (Erstbild noch nicht umgestellt?)"))
        zaehler["ok" if ok else "fehler"] += 1
        if ok and not rueck:
            with open(SICHTUNG, "a", encoding="utf-8") as s:
                s.write(sichtungszeile(pid, pos, "qa0312-hauptbild"))
    print(f"SUMME: tun {zaehler['tun']} · schon {zaehler['schon']} · übersprungen {zaehler['skip']}" + (f" · zurückgelesen {zaehler['ok']} · Fehler {zaehler['fehler']}" if scharf else "  (TROCKEN — SCHARF=1 schreibt)"))
    return 0 if not zaehler["fehler"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
