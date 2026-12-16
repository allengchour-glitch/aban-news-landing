#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hauptbild_passt_1612.py — zeigt das Hauptbild der meistbesuchten Produktseiten das Produkt aus dem Titel? (16.12.2026, Klasse «Hauptbild passt nicht»)

ANLASS: Der «2-in-1 Haarglätter & Lockenstab» (15451915747713, CHF 31.90) zeigt in BEIDEN Bildern eine Kosmetik-Collage (Rosenseife, Haarserum,
Aloe-Lippenstift, Maskenstift, Glättbürste). Die Text-Wächter (hauptbild_ohne_text.py, textbild_fix.py) sehen so etwas nicht: kein Fremdtext, nur das
falsche Motiv. Das findet nur, wer Titel und Bild nebeneinander sieht.

ABLAUF (die Vision-Beurteilung macht die SITZUNG mit dem Read-Werkzeug auf die Kontaktbögen — kein Modell im Skript):
  python3 automation/hauptbild_passt_1612.py --sammeln [--tage 30] [--top 300]   # ShopifyQL (Mensch, CH/LI, Produkt-Landeseiten) → Produkte + alle Bilder → $HB_DIR/kandidaten.json
  python3 automation/hauptbild_passt_1612.py --boegen                            # 5×6-Kontaktbögen der Hauptbilder mit Nummer + Titel → $HB_DIR/bogen_NN.png
  python3 automation/hauptbild_passt_1612.py --galerie NR [NR …]                  # alle Bilder eines Kandidaten (Nummern aus den Bögen) → $HB_DIR/galerie_NR.png
  python3 automation/hauptbild_passt_1612.py --anwenden PLAN.json                # Trockenlauf
  SCHARF=1 python3 automation/hauptbild_passt_1612.py --anwenden PLAN.json       # schreibt, liest zurück
  SCHARF=1 python3 automation/hauptbild_passt_1612.py --zurueck                  # Reihenfolge/Status/Tags aus der Sicherung zurück
  python3 automation/hauptbild_passt_1612.py --quittieren                       # nach der Sichtung: (Produkt, Erstbild) → dropship/_hauptbild_passt_gesichtet.tsv
  python3 automation/hauptbild_passt_1612.py --wache                            # Zeile «HAUPTBILD-SICHT: n von 300 … ungesichtet» (nur lesen)
  python3 automation/hauptbild_passt_1612.py --sammeln --nur-offen              # nächste Sichtung: nur neue/geänderte Top-Seiten
  python3 automation/hauptbild_passt_1612.py --selbsttest
WAS AUTOMATISCH GEHT: Sammeln, Bögen, Wächter-Zeile, Anwenden eines Plans. WAS NICHT: das Urteil «passt/passt nicht» — das braucht eine Sitzung,
die die Bögen ansieht (kein Bildmodell im Skript; titel_bild_wache.py mit Gemini ist eine andere Klasse: Titel falsch, nicht Bild falsch).

PLAN.json = [{"id": "...", "aktion": "vorn"|"draft"|"pruefen", "typ": "anderes|collage|detail|overlay|tabelle", "ziel_media": "gid://…" (nur vorn), "grund": "…"}]
  vorn    → productReorderMedia: das gesichtete gute Bild an Position 1 (fail-closed: Erstbild noch dasselbe wie beim Sammeln, Ziel READY, Kante ≥ 500 px)
  draft   → Status DRAFT + Tag hauptbild-falsch (nur «anderes Produkt» ohne Alternative)
  pruefen → Tag hauptbild-pruefen (Collage/Detail ohne Alternative; bleibt aktiv)
Sicherung VOR jedem Schreiben: dropship/_hauptbild_fix_vor_1612.jsonl (Media-Reihenfolge, Status, Tags). Quittung für textbild_fix.py (dropship/_textbild_geprueft.txt),
damit der Tagesreiniger das neue Erstbild nicht zurückdreht (Ping-Pong-Lehre hauptbild_qa_0312.py). Kanarien: KANARIEN unten dürfen nie im Plan stehen.
"""
import json
import os
import re
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
HB_DIR = os.environ.get("HB_DIR", "/tmp/hauptbild_1612")
KAND = os.path.join(HB_DIR, "kandidaten.json")
SICHERUNG = os.path.join(REPO, "dropship", "_hauptbild_fix_vor_1612.jsonl")
QUITTUNG = os.path.join(REPO, "dropship", "_textbild_geprueft.txt")
LEDGER = os.path.join(REPO, "dropship", "_hauptbild_passt_geprueft.tsv")
GESICHTET = os.path.join(REPO, "dropship", "_hauptbild_passt_gesichtet.tsv")
LAND = "session_country IN ('Switzerland', 'Liechtenstein')"
MIN_KANTE = 500
# drei gesichtete GUTE Hauptbilder (16.12., Bogen 1): dürfen nie markiert werden
KANARIEN = {"15454601576833": "Herren-Uhr mit Automatikwerk",
            "15510967910785": "Quarz-Edelstahl-Uhr mit Kalenderfunktion",
            "15427282633089": "Tasse bedrucken & selbst gestalten · dein Foto"}


def handle_aus_pfad(pfad):
    m = re.match(r"^(?:/fr|/en|/it)?/products/([^/?#]+)", pfad or "")
    return m.group(1) if m else None


def summiere(rows):
    agg = {}
    for r in rows:
        h = handle_aus_pfad(r.get("landing_page_path"))
        if h:
            agg[h] = agg.get(h, 0) + int(r.get("sessions") or 0)
    return sorted(agg.items(), key=lambda x: (-x[1], x[0]))


def gql(q, v=None):
    from kaufwille_zeile import gql as g
    return g(q, v)


def sammeln(tage, top):
    t = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}',
            {"q": "FROM sessions SHOW sessions GROUP BY landing_page_path "
                  f"WHERE human_or_bot_session = 'human' AND {LAND} AND landing_page_type = 'Product' "
                  f"SINCE -{tage}d UNTIL today ORDER BY sessions DESC LIMIT 1000"})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise SystemExit("ShopifyQL " + str(t["parseErrors"])[:200])
    liste = summiere((t.get("tableData") or {}).get("rows") or [])
    aus = []
    F = ('id title handle status tags totalInventory featuredMedia{id} '
         'media(first:20){nodes{id mediaContentType status ... on MediaImage{image{url width height}}}}')
    for i in range(0, len(liste), 20):
        teil = liste[i:i + 20]
        q = "{" + " ".join(f'p{k}:productByIdentifier(identifier:{{handle:{json.dumps(h)}}}){{{F}}}'
                           for k, (h, _) in enumerate(teil)) + "}"
        d = gql(q)
        for k, (h, s) in enumerate(teil):
            p = d.get(f"p{k}")
            if not p or p["status"] != "ACTIVE":
                continue
            bilder = [{"id": m["id"], "url": m["image"]["url"], "w": m["image"]["width"], "h": m["image"]["height"],
                       "status": m["status"]} for m in p["media"]["nodes"]
                      if m["mediaContentType"] == "IMAGE" and m.get("image")]
            aus.append({"id": p["id"].split("/")[-1], "titel": p["title"], "handle": h, "sitzungen": s,
                        "tags": p["tags"], "erst": (p.get("featuredMedia") or {}).get("id"),
                        "erst_ist_video": bool(p["media"]["nodes"]) and p["media"]["nodes"][0]["mediaContentType"] != "IMAGE",
                        "bilder": bilder})
            if len(aus) >= top:
                break
        if len(aus) >= top:
            break
    for n, a in enumerate(aus, 1):
        a["nr"] = n
    os.makedirs(HB_DIR, exist_ok=True)
    json.dump(aus, open(KAND, "w"), ensure_ascii=False, indent=1)
    print(f"{len(aus)} aktive Produkte aus {len(liste)} besuchten Landeseiten ({tage} T) → {KAND}")


def laden(url, breite, ziel):
    if not os.path.exists(ziel) or os.path.getsize(ziel) < 500:
        sep = "&" if "?" in url else "?"
        subprocess.run(["curl", "-sS", "--max-time", "30", "-o", ziel, f"{url}{sep}width={breite}"], capture_output=True)
    from PIL import Image
    return Image.open(ziel).convert("RGB")


def _font(n):
    from PIL import ImageFont
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", n)
    except Exception:
        return ImageFont.load_default()


def _umbruch(text, zeichen):
    w, z = text.split(), [""]
    for x in w:
        if len(z[-1]) + len(x) + 1 > zeichen:
            z.append(x)
        else:
            z[-1] = (z[-1] + " " + x).strip()
    return z[:3]


def boegen(spalten=5, reihen=6):
    from PIL import Image, ImageDraw
    aus = json.load(open(KAND))
    cache = os.path.join(HB_DIR, "img")
    os.makedirs(cache, exist_ok=True)
    S, T = 260, 58
    fnt = _font(12)
    pro = spalten * reihen
    for b in range(0, len(aus), pro):
        teil = aus[b:b + pro]
        blatt = Image.new("RGB", (spalten * S, reihen * (S + T)), "white")
        d = ImageDraw.Draw(blatt)
        for k, a in enumerate(teil):
            r_, c_ = divmod(k, spalten)
            x0, y0 = c_ * S, r_ * (S + T)
            erst = next((x for x in a["bilder"] if x["id"] == a["erst"]), a["bilder"][0] if a["bilder"] else None)
            if erst:
                try:
                    im = laden(erst["url"], 400, os.path.join(cache, f'{a["id"]}_{erst["id"].split("/")[-1]}.jpg'))
                    im.thumbnail((S - 6, S - 6))
                    blatt.paste(im, (x0 + (S - im.width) // 2, y0 + (S - im.height) // 2))
                except Exception:
                    d.text((x0 + 10, y0 + 100), "LADEFEHLER", fill="red", font=fnt)
            d.rectangle([x0, y0, x0 + S - 1, y0 + S + T - 1], outline="#bbb")
            zeilen = [f'#{a["nr"]} ({len(a["bilder"])} B) ' + a["titel"]]
            for i, z in enumerate(_umbruch(" ".join(zeilen), 40)):
                d.text((x0 + 3, y0 + S + 2 + i * 15), z, fill="black", font=fnt)
        out = os.path.join(HB_DIR, f"bogen_{b // pro + 1:02d}.png")
        blatt.save(out)
        print(out, f"#{teil[0]['nr']}–#{teil[-1]['nr']}")


def galerie(nummern):
    from PIL import Image, ImageDraw
    aus = {a["nr"]: a for a in json.load(open(KAND))}
    cache = os.path.join(HB_DIR, "img")
    os.makedirs(cache, exist_ok=True)
    fnt = _font(13)
    for nr in nummern:
        a = aus[int(nr)]
        S, sp = 300, 5
        n = len(a["bilder"])
        reihen = (n + sp - 1) // sp
        blatt = Image.new("RGB", (sp * S, reihen * (S + 22) + 24), "white")
        d = ImageDraw.Draw(blatt)
        d.text((4, 4), f'#{nr} {a["titel"]}'[:150], fill="black", font=fnt)
        for k, x in enumerate(a["bilder"]):
            r_, c_ = divmod(k, sp)
            try:
                im = laden(x["url"], 500, os.path.join(cache, f'{a["id"]}_{x["id"].split("/")[-1]}_g.jpg'))
                im.thumbnail((S - 6, S - 6))
                blatt.paste(im, (c_ * S + 3, 24 + r_ * (S + 22)))
            except Exception:
                pass
            d.text((c_ * S + 4, 24 + r_ * (S + 22) + S), f'{k + 1}: {x["w"]}×{x["h"]}', fill="blue", font=fnt)
        out = os.path.join(HB_DIR, f"galerie_{nr}.png")
        blatt.save(out)
        print(out)


def plan_pruefen(plan, kand):
    """→ Liste Fehlertexte (rein, testbar)."""
    fehler = []
    for e in plan:
        if e.get("id") in KANARIEN:
            fehler.append(f'Kanarienvogel {e["id"]} im Plan')
        if e.get("aktion") not in ("vorn", "draft", "pruefen"):
            fehler.append(f'{e.get("id")}: unbekannte Aktion {e.get("aktion")}')
        k = kand.get(e.get("id"))
        if not k:
            fehler.append(f'{e.get("id")}: nicht unter den Kandidaten')
            continue
        if e["aktion"] == "vorn":
            z = next((b for b in k["bilder"] if b["id"] == e.get("ziel_media")), None)
            if not z:
                fehler.append(f'{e["id"]}: Zielbild nicht im Produkt')
            elif min(z["w"], z["h"]) < MIN_KANTE:
                fehler.append(f'{e["id"]}: Zielbild nur {z["w"]}×{z["h"]}')
            elif z["id"] == k["erst"]:
                fehler.append(f'{e["id"]}: Zielbild ist schon vorn')
        if e["aktion"] == "draft" and e.get("typ") != "anderes":
            fehler.append(f'{e["id"]}: DRAFT nur bei Typ «anderes»')
    return fehler


def live(pid):
    return gql('query($id:ID!){product(id:$id){id status tags featuredMedia{id} media(first:50){nodes{id status mediaContentType}}}}',
               {"id": f"gid://shopify/Product/{pid}"})["product"]


def anwenden(pfad, scharf):
    plan = json.load(open(pfad))
    kand = {a["id"]: a for a in json.load(open(KAND))}
    f = plan_pruefen(plan, kand)
    if f:
        print("PLAN ABGELEHNT:\n  " + "\n  ".join(f))
        sys.exit(2)
    for e in plan:
        p = live(e["id"])
        k = kand[e["id"]]
        if p["status"] != "ACTIVE":
            print(f'überspringen {e["id"]}: Status {p["status"]}'); continue
        if e["aktion"] == "vorn":
            try:
                from bildtausch_sperre import ist_gesperrt
                if ist_gesperrt(handle=k["handle"], gid=p["id"]):
                    print(f'überspringen {e["id"]}: Google-Bildtausch-Sperre'); continue
            except ImportError:
                pass
        erst = (p.get("featuredMedia") or {}).get("id")
        if erst != k["erst"]:
            print(f'überspringen {e["id"]}: Erstbild seit dem Sammeln geändert'); continue
        print(("TUN " if scharf else "TROCKEN ") + f'{e["id"]} {e["aktion"]} ({e.get("typ")}) {k["titel"][:60]}')
        if not scharf:
            continue
        with open(SICHERUNG, "a", encoding="utf-8") as s:
            s.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": e["id"], "aktion": e["aktion"],
                                "status": p["status"], "tags": p["tags"], "media": [m["id"] for m in p["media"]["nodes"]]},
                               ensure_ascii=False) + "\n")
        gid = f"gid://shopify/Product/{e['id']}"
        if e["aktion"] == "vorn":
            z = next(m for m in p["media"]["nodes"] if m["id"] == e["ziel_media"])
            if z["status"] != "READY":
                print("  Ziel nicht READY"); continue
            with open(QUITTUNG, "a", encoding="utf-8") as q:
                q.write(f'gid://shopify/Product/{e["id"]}\t{e["ziel_media"]}\n')
            r = gql('mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){mediaUserErrors{message}}}',
                    {"id": gid, "m": [{"id": e["ziel_media"], "newPosition": "0"}]})
            err = r["productReorderMedia"]["mediaUserErrors"]
            if err:
                print("  FEHLER", err); continue
            for _ in range(10):
                time.sleep(2)
                if (live(e["id"]).get("featuredMedia") or {}).get("id") == e["ziel_media"]:
                    print("  zurückgelesen: Ziel vorn ✓"); break
            else:
                print("  ⚠️ Rücklesen: Ziel noch nicht vorn")
        else:
            tag = "hauptbild-falsch" if e["aktion"] == "draft" else "hauptbild-pruefen"
            gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": gid, "t": [tag]})
            if e["aktion"] == "draft":
                gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}', {"i": {"id": gid, "status": "DRAFT"}})
            p2 = live(e["id"])
            ok = tag in p2["tags"] and (e["aktion"] != "draft" or p2["status"] == "DRAFT")
            print("  zurückgelesen:", "✓" if ok else "⚠️", p2["status"], tag in p2["tags"])
        with open(LEDGER, "a", encoding="utf-8") as l:
            l.write(f'{e["id"]}\t{e["aktion"]}\t{e.get("typ")}\t{time.strftime("%Y-%m-%d")}\t{e.get("grund", "")}\n')


def zurueck():
    zeilen = [json.loads(l) for l in open(SICHERUNG, encoding="utf-8") if l.strip()]
    for z in reversed(zeilen):
        gid = f'gid://shopify/Product/{z["id"]}'
        if z["aktion"] == "vorn":
            gql('mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){mediaUserErrors{message}}}',
                {"id": gid, "m": [{"id": z["media"][0], "newPosition": "0"}]})
        else:
            gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}',
                {"id": gid, "t": ["hauptbild-falsch", "hauptbild-pruefen"]})
            if z["status"] == "ACTIVE":
                gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}', {"i": {"id": gid, "status": "ACTIVE"}})
        print("zurück", z["id"], z["aktion"])


def gesichtet():
    if not os.path.exists(GESICHTET):
        return set()
    return {tuple(l.split("\t")[:2]) for l in open(GESICHTET, encoding="utf-8") if l.strip() and not l.startswith("#")}


def quittieren():
    """nach der Sichtung: alle Kandidaten (Produkt, aktuelles Erstbild) als gesichtet vermerken."""
    alt = gesichtet()
    neu = 0
    with open(GESICHTET, "a", encoding="utf-8") as f:
        for a in json.load(open(KAND)):
            p = live(a["id"])
            erst = (p.get("featuredMedia") or {}).get("id") or ""
            if (a["id"], erst) not in alt:
                f.write(f'{a["id"]}\t{erst}\t{time.strftime("%Y-%m-%d")}\n'); neu += 1
    print(f"{neu} Produkte als gesichtet quittiert → {GESICHTET}")


def offen_filtern(kand, ges):
    """rein: Kandidaten, deren (ID, Erstbild) noch nicht gesichtet ist."""
    return [a for a in kand if (a["id"], a.get("erst") or "") not in ges]


def wache(tage, top):
    """Zeile für den Tagesbericht: wie viele der meistbesuchten Produktseiten zeigen ein noch ungesichtetes Hauptbild?"""
    global KAND
    KAND = os.path.join(HB_DIR, "wache.json")
    sammeln(tage, top)
    offen = offen_filtern(json.load(open(KAND)), gesichtet())
    zeichen = "⚠️ " if len(offen) >= 10 else ""
    print(f"{zeichen}HAUPTBILD-SICHT: {len(offen)} von {top} meistbesuchten Produktseiten ({tage} T) mit ungesichtetem Hauptbild"
          + (" → Sitzung: --sammeln --nur-offen, --boegen, Read" if offen else " ✓"))


def selbsttest():
    ok = True

    def t(name, ist, soll):
        nonlocal ok
        good = ist == soll
        ok &= good
        print(("✓ " if good else "✗ ") + name, "" if good else f"ist={ist} soll={soll}")

    t("handle DE", handle_aus_pfad("/products/abc"), "abc")
    t("handle FR", handle_aus_pfad("/fr/products/abc?x=1"), "abc")
    t("kein Produkt", handle_aus_pfad("/collections/x"), None)
    t("summiere DE+FR", summiere([{"landing_page_path": "/products/a", "sessions": "2"},
                                  {"landing_page_path": "/fr/products/a", "sessions": "3"},
                                  {"landing_page_path": "/products/b", "sessions": "4"}]), [("a", 5), ("b", 4)])
    k = {"1": {"erst": "m1", "bilder": [{"id": "m1", "w": 800, "h": 800}, {"id": "m2", "w": 800, "h": 800}, {"id": "m3", "w": 400, "h": 800}]}}
    t("vorn ok", plan_pruefen([{"id": "1", "aktion": "vorn", "ziel_media": "m2"}], k), [])
    t("vorn zu klein", len(plan_pruefen([{"id": "1", "aktion": "vorn", "ziel_media": "m3"}], k)), 1)
    t("vorn schon vorn", len(plan_pruefen([{"id": "1", "aktion": "vorn", "ziel_media": "m1"}], k)), 1)
    t("draft nur anderes", len(plan_pruefen([{"id": "1", "aktion": "draft", "typ": "collage"}], k)), 1)
    for kid in KANARIEN:
        t(f"Kanarie {kid} abgelehnt", any("Kanarienvogel" in x for x in plan_pruefen([{"id": kid, "aktion": "pruefen"}], {kid: {"erst": "", "bilder": []}})), True)
    t("Kanarien gesetzt (3)", len(KANARIEN), 3)
    t("offen_filtern", [x["id"] for x in offen_filtern([{"id": "1", "erst": "a"}, {"id": "2", "erst": "b"}], {("1", "a"), ("2", "x")})], ["2"])
    print("SELBSTTEST", "OK" if ok else "FEHLER")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "--selbsttest":
        sys.exit(0 if selbsttest() else 1)
    if a[0] == "--sammeln":
        tage = int(a[a.index("--tage") + 1]) if "--tage" in a else 30
        top = int(a[a.index("--top") + 1]) if "--top" in a else 300
        sammeln(tage, top)
        if "--nur-offen" in a:
            k = offen_filtern(json.load(open(KAND)), gesichtet())
            for n, x in enumerate(k, 1):
                x["nr"] = n
            json.dump(k, open(KAND, "w"), ensure_ascii=False, indent=1)
            print(f"davon ungesichtet: {len(k)}")
    elif a[0] == "--quittieren":
        quittieren()
    elif a[0] == "--wache":
        wache(30, 300)
    elif a[0] == "--boegen":
        boegen()
    elif a[0] == "--galerie":
        galerie(a[1:])
    elif a[0] == "--anwenden":
        anwenden(a[1], os.environ.get("SCHARF") == "1")
    elif a[0] == "--zurueck":
        if os.environ.get("SCHARF") == "1":
            zurueck()
        else:
            print("Trockenlauf: SCHARF=1 nötig")
