#!/usr/bin/env python3
"""Rückbau der Schäden aus der Textrunde der anderen KI (Shopify Muse Connector, 24.-27.12.2026, Tag text-optimiert-2026).

Ändert NICHT die neuen Texte, sondern nur, was nachweislich kaputtging. Vorlage = Katalogstand vom 24.12.2026 09:57 UTC,
Plan: dropship/text-rueckbau-2712/plan.jsonl.gz (rund 3'200 Produkte, gebaut 27.12.2026 aus dem Vollabzug aller 11'893 Produkte).

KLASSE=
  worte     falsche Umlaute zurück («fläche Sohle» → «flache Sohle», «Länge Hose» → «Lange Hose») in Text, Titel, Suchtext
  seotitel  mitten im Satz abgeschnittener Suchtitel → leer (Shopify zeigt dann den Produkttitel)
  suchtext  wiederholter, abgeschnittener Satz am Ende der Suchbeschreibung raus («… für den Alltag. Diese eng anliegenden.»)
  warnung   entfernter Pflicht-Warnhinweis Kleinteile zurück (Schuhe und Ware «für Erwachsene» ausgenommen). Am 27.12. ~20:55 UTC hat
            kinder_sicherheit.py (Aufseher) die meisten schon selbst nachgetragen; was da ist, wird übersprungen
  fakten    entfernter Block «Produktdetails» zurück, nur Zeilen (Masse, Material, Strom, Volumen usw.), zu denen der heutige Text nichts sagt
Aufruf:
  KLASSE=worte python3 automation/text_rueckbau_2712.py                    Probelauf (Standard, schreibt nichts)
  SCHARF=1 KLASSE=worte CAP=300 python3 automation/text_rueckbau_2712.py   schreiben, Sicherung zuerst, danach Rücklesen
  python3 automation/text_rueckbau_2712.py --zurueck [--nur ID]            Probelauf Rückweg; mit SCHARF=1 schreiben
  python3 automation/text_rueckbau_2712.py --selbsttest
"""
import datetime as dt, fcntl, gzip, html, json, os, re, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "text-rueckbau-2712")
PLAN, SICHER = os.path.join(ORDNER, "plan.jsonl.gz"), os.path.join(ORDNER, "sicherung.jsonl")
SCHARF, KLASSE, CAP = os.environ.get("SCHARF") == "1", os.environ.get("KLASSE", "worte"), int(os.environ.get("CAP", "300"))
SCHUH = re.compile(r"Schuh|Sandale|Pumps|Stiefel|Sneaker|Ballerina|Finkli", re.I)
SEP = r"((?:</?[a-z][^>]*>|&[a-z]+;|[^\w<&]){1,6})"      # Trenner zwischen zwei Wörtern, auch über Tags
WARNUNG = ('<p class="ls-warnhinweis" style="background:#fff6f6;border:1px solid #f0d4d4;border-radius:10px;padding:10px 14px;'
           'font-size:13px;margin:14px 0 0">⚠️ <strong>Achtung!</strong> Nicht für Kinder unter 36 Monaten geeignet. '
           'Erstickungsgefahr wegen verschluckbarer Kleinteile. Altersempfehlung: ab 3 Jahren.</p>')
LESEN = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status descriptionHtml seo{title description}}}}"
SCHREIBEN = ("mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id title descriptionHtml seo{title description}} "
             "userErrors{message}}}")


def worte(text, liste):
    """Ersetzt nur das Paar «falsches Wort + Folgewort»; Gross-/Kleinschreibung wie im Live-Text."""
    for falsch, richtig, danach in liste:
        def neu(m, r=richtig):
            r = r[0].upper() + r[1:] if m.group(1)[0].isupper() else r[0].lower() + r[1:]
            return r + m.group(2) + m.group(3)
        text = re.sub(r"(?<!\w)(" + re.escape(falsch) + ")" + SEP + "(" + re.escape(danach) + r")(?!\w)", neu, text or "", flags=re.I)
    return text


def abgeschnitten(kern, titel):
    """Nur echte Schnitte: nach dem Suchtitel folgt im Produkttitel direkt ein Wort, nicht «·», «–» oder «|» (das ist gewollt kürzer)."""
    rest = titel[len(kern):].strip() if titel.lower().startswith(kern.lower()) else ""
    return bool(rest) and rest[0].isalnum()


ZAHL = re.compile(r"\d+(?:[.,]\d+)?")
STOFF = re.compile(r"baumwoll|polyester|nylon|leder|stahl|eisen|kunststoff|plastik|\babs\b|\bp[cpeu]\b|\bp[ev]t\b|\bpvc\b|\btp[ure]\b|\beva\b|\bpla\b|polycarbonat|polypropylen|"
                   r"silikon|holz|bambus|glas|keramik|acryl|alumin|legierung|alloy|metall|messing|kupfer|zink|silber|gummi|latex|kautschuk|papier|karton|woll|seide|"
                   r"leinen|denim|plüsch|fleece|samt|harz|resin|viskose|modal|chiffon|satin|canvas|mesh|stein|\bton\b|porzellan|steingut|filz|stroh|kork|gips|marmor|titan|carbon|karbon|\bps\b|kohlen?faser|velours|wildleder", re.I)
# Nennt der heutige Text zu dieser Angabe schon etwas, bleibt die alte Zeile weg (Doppelung oder Widerspruch). Prüfung 27.12. abends.
SCHON_DA = {"Material": STOFF, "Masse": re.compile(r"\d\s*(?:mm|cm|m|zoll)\b", re.I), "Gewicht": re.compile(r"\d\s*k?g\b", re.I),
            "Spannung": re.compile(r"\d\s*v(?:olt)?\b", re.I), "Eingang": re.compile(r"\d\s*v(?:olt)?\b", re.I), "Leistung": re.compile(r"\d\s*w(?:att)?\b", re.I),
            "Stromversorgung": re.compile(r"usb|netz(?:teil|stecker|betrieb|kabel)|steckdose|akku|batterie|mah\b|aufladbar|wiederauflad|solar|\d\s*v(?:olt)?\b", re.I),
            "Netzstecker": re.compile(r"\beu\b|eu-|europäisch|netzstecker|1[0-2]\d\s*(?:v|bis|[-–‑])", re.I),
            "Fassungsvermögen": re.compile(r"\d\s*(?:ml|l|liter[n]?)\b", re.I), "Akku-Kapazität": re.compile(r"mah\b", re.I), "Kapazität": re.compile(r"\d\s*(?:mah|ml|l|liter)\b", re.I),
            "Akkutyp": re.compile(r"lithium|li-ion|akku", re.I), "Ladezeit": re.compile(r"lade(?:zeit|dauer)|stunden|\bmin", re.I), "Laufzeit": re.compile(r"laufzeit|stunden", re.I),
            "Bildschirmgrösse": re.compile(r"\d\s*(?:zoll|\")", re.I), "Uhrglas": re.compile(r"glas", re.I), "Absatzhöhe": re.compile(r"flach|absatz", re.I),
            "Anschluss": re.compile(r"usb|bluetooth", re.I), "Dicke": re.compile(r"dick|dünn|stärke", re.I), "Wasserdicht": re.compile(r"wasser|spritz|\bip\s?[x\d]", re.I)}


def fehlt_noch(k, v, klar):
    if k == "Bildschirmgrösse" and "zoll" not in v.lower(): return False
    if k == "Masse" and not re.search(r"\d\s*(?:mm|cm|m)\b", v): return False      # «14 Zoll» bei einem Rucksack ist kein Mass
    if v == "Batterie/Akku" and re.search(r"lade(?:gerät|station|pad|kabel|adapter)|netzteil|spielball", klar): return False   # CJ-Versandklasse, keine Produktangabe
    if k in SCHON_DA: return not SCHON_DA[k].search(klar)
    return v.replace("ca. ", "").lower() not in klar


def fakten_block(zeilen, h, titel=""):
    """Nur Angaben, zu denen Titel und Text heute NICHTS sagen. Ohne mindestens eine KONKRETE Angabe kein Eingriff: Gewicht, «Material: Kunststoff»
    und «Batterie/Akku» allein sind grobe Lieferantenklassen, dafür fasst man keine 850 Texte an."""
    klar = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", titel + " " + h))).lower()
    gut = [(k, v) for k, v in zeilen if fehlt_noch(k, v, klar)]
    if not any(k not in ("Gewicht", "Material") and v != "Batterie/Akku" for k, v in gut): return ""
    li = [f"<li>\n<strong>{html.escape(k)}:</strong> {html.escape(v)}</li>" for k, v in gut]
    return '<div class="ls-produktdetails">\n<!--ls-feed-details--><h4>Produktdetails</h4>\n<ul>\n' + "\n".join(li) + "\n</ul>\n</div>\n"


def suchtext(sd):
    """Sätze, die nur der (abgeschnittene) Anfang oder die Kopie eines anderen Satzes sind, fallen weg: «A mit B und C. A mit B.» → «A mit B und C.»"""
    saetze = [x.strip() for x in re.split(r"(?<=[.!?…])\s+", sd.strip()) if x.strip()]
    k = [" ".join(re.findall(r"\w+", x.lower())) for x in saetze]
    gut = [x for i, x in enumerate(saetze) if len(k[i].split()) < 3 or not any(
        j != i and (k[j].startswith(k[i] + " ") or (k[j] == k[i] and j < i)) for j in range(len(k)))]
    return " ".join(gut)


def soll(e, d, klasse):
    """Gibt das ProductUpdateInput zurück oder None, wenn nichts (mehr) zu tun ist."""
    h, s, neu = d["descriptionHtml"] or "", d.get("seo") or {}, {}
    if klasse == "worte":
        alle = e.get("worte", []) + e.get("titel_worte", [])
        if not alle:
            return None
        if worte(h, alle) != h: neu["descriptionHtml"] = worte(h, alle)
        if worte(d["title"], e.get("titel_worte", [])) != d["title"]: neu["title"] = worte(d["title"], e["titel_worte"])
        st, sd = s.get("title") or "", s.get("description") or ""
        if worte(st, alle) != st or worte(sd, alle) != sd: neu["seo"] = {"title": worte(st, alle), "description": worte(sd, alle)}
    elif klasse == "seotitel" and e.get("seo_titel_ist"):
        ist = s.get("title") or ""; kern = lambda x: re.sub(r"\s*\|\s*LuxeStyle.*$", "", x).strip()
        if ist and kern(ist) == kern(e["seo_titel_ist"]) and kern(ist) != d["title"].strip() and abgeschnitten(kern(ist), d["title"]):
            neu["seo"] = {"title": "", "description": s.get("description") or ""}
    elif klasse == "suchtext" and e.get("suchtext"):
        ist = s.get("description") or ""
        if suchtext(ist) != ist and len(suchtext(ist)) >= 50: neu["seo"] = {"title": s.get("title") or "", "description": suchtext(ist)}
    elif klasse == "warnung" and e.get("warnung"):
        if "Erstickungsgefahr" not in h and not SCHUH.search(d["title"]) and "für Erwachsene" not in d["title"]: neu["descriptionHtml"] = h + "\n" + WARNUNG
    elif klasse == "fakten" and e.get("fakten"):
        if "Produktdetails" in h or "Technische Daten" in h: return None
        block = fakten_block(e["fakten"], h, d["title"])
        if block:
            orte = [m.start() for m in (re.search(r'<h3[^>]*>\s*Versand (?:&amp;|&) Lieferung', h), re.search(r"<div style=[^>]*>\s*<strong>🛡️ Sorglos", h),
                                        re.search(r'<p class="ls-warnhinweis"', h)) if m]
            p = min(orte) if orte else len(h)
            neu["descriptionHtml"] = h[:p] + block + h[p:]
    return neu or None


def gql_holen():
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    return gql


def schreibe(gql, gid, neu):
    r = gql(SCHREIBEN, {"p": dict(id=gid, **neu)})["productUpdate"]
    if r["userErrors"]: return str(r["userErrors"])[:200]
    p = r["product"]
    if "title" in neu and p["title"] != neu["title"]: return "Titel nicht übernommen"
    if "seo" in neu and ((p["seo"] or {}).get("title") or "") != (neu["seo"].get("title") or ""): return "Suchtitel nicht übernommen"
    if "seo" in neu and ((p["seo"] or {}).get("description") or "") != (neu["seo"].get("description") or ""): return "Suchtext nicht übernommen"
    if "descriptionHtml" in neu:
        k = lambda x: re.sub(r"\W+", "", html.unescape(re.sub(r"<[^>]+>", "", x)))
        if k(p["descriptionHtml"]) != k(neu["descriptionHtml"]): return "Text nicht übernommen"
    return ""


def sperre():
    f = open("/tmp/lock_produkttext.lock", "w")
    try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: sys.exit("PAUSE: Text-Sperre belegt, später noch einmal starten")
    return f


def lauf():
    if KLASSE not in ("worte", "seotitel", "suchtext", "warnung", "fakten"): sys.exit("KLASSE unbekannt")
    gql = gql_holen(); feld = {"worte": ("worte", "titel_worte"), "seotitel": ("seo_titel_ist",), "suchtext": ("suchtext",), "warnung": ("warnung",), "fakten": ("fakten",)}[KLASSE]
    plan = [e for e in map(json.loads, gzip.open(PLAN, "rt", encoding="utf-8")) if any(e.get(x) for x in feld)]
    halt = sperre() if SCHARF else None
    ok = fehler = weg = 0
    for x in range(0, len(plan), 40):
        if ok >= CAP: break
        live = {d["id"]: d for d in gql(LESEN, {"i": [e["id"] for e in plan[x:x + 40]]})["nodes"] if d}
        for e in plan[x:x + 40]:
            d = live.get(e["id"])
            if ok >= CAP: break
            neu = soll(e, d, KLASSE) if d and d["status"] == "ACTIVE" else None
            if not neu: weg += 1; continue
            if ok < 12:
                zeig = neu.get("title") or (neu.get("seo") or {}).get("description" if KLASSE == "suchtext" else "title") or ""
                print(f"  {e['id'][-14:]} {d['title'][:55]} | {'+'.join(neu)} {zeig[:60]} {(e.get('worte') or e.get('fakten') or '')}"[:230])
            if SCHARF:
                with open(SICHER, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"zeit": dt.datetime.now(dt.timezone.utc).isoformat()[:19], "klasse": KLASSE, "id": e["id"],
                                        "vor": {"title": d["title"], "descriptionHtml": d["descriptionHtml"], "seo": d["seo"]}, "neu": neu}, ensure_ascii=False) + "\n")
                    f.flush(); os.fsync(f.fileno())
                grund = schreibe(gql, e["id"], neu)
                if grund:
                    fehler += 1; print("  FEHLER", e["id"][-14:], grund)
                    if fehler > 5: sys.exit("Abbruch nach 6 Fehlern")
                    continue
                time.sleep(0.3)
            ok += 1
    print(f"{'GESCHRIEBEN' if SCHARF else 'PROBELAUF'} {KLASSE}: {ok} Produkte · {weg} ohne Bedarf · {fehler} Fehler · Plan {len(plan)} · CAP {CAP}")


def zurueck(nur):
    gql = gql_holen(); halt = sperre() if SCHARF else None; n = 0
    zeilen = [json.loads(l) for l in open(SICHER, encoding="utf-8")] if os.path.exists(SICHER) else []
    for z in reversed(zeilen):
        if nur and not z["id"].endswith(nur): continue
        d = gql(LESEN, {"i": [z["id"]]})["nodes"][0]
        alt = {k: (v if k != "seo" else {"title": v.get("title") or "", "description": v.get("description") or ""}) for k, v in z["vor"].items() if k in z["neu"]}
        k = lambda x: re.sub(r"\W+", "", html.unescape(re.sub(r"<[^>]+>", "", x or "")))
        if not d or ("descriptionHtml" in alt and k(d["descriptionHtml"]) != k(z["neu"]["descriptionHtml"])):
            print("  übersprungen, seither geändert:", z["id"][-14:]); continue
        if "seo" in alt and any(((d["seo"] or {}).get(x) or "") != (z["neu"]["seo"].get(x) or "") for x in ("title", "description")):
            print("  übersprungen, Suchangaben seither geändert:", z["id"][-14:]); continue
        if SCHARF:
            grund = schreibe(gql, z["id"], alt)
            if grund: print("  FEHLER", z["id"][-14:], grund); continue
        n += 1
    print(f"{'ZURÜCKGESCHRIEBEN' if SCHARF else 'PROBELAUF Rückweg'}: {n} von {len(zeilen)}")


def selbsttest():
    f = lambda **k: dict({"title": "T", "descriptionHtml": "", "seo": {"title": "", "description": ""}}, **k)
    p = []
    p.append(worte("Die fläche Sohle. <li>Fläche Sohle</li> Die Fläche ist gross.", [["fläche", "Flache", "Sohle"]]) == "Die flache Sohle. <li>Flache Sohle</li> Die Fläche ist gross.")
    p.append(worte("Länge, eckige Nägel", [["Länge", "Lange", "eckige"]]) == "Lange, eckige Nägel")
    p.append(soll({"seo_titel_ist": "A mit dicker | LuxeStyle CH"}, f(title="A mit dicker Sohle", seo={"title": "A mit dicker", "description": "x"}), "seotitel") == {"seo": {"title": "", "description": "x"}})
    p.append(soll({"seo_titel_ist": "A mit dicker | LuxeStyle CH"}, f(title="A mit dicker Sohle", seo={"title": "A mit dicker Sohle", "description": "x"}), "seotitel") is None)
    p.append(soll({"seo_titel_ist": "Tasse gestalten"}, f(title="Tasse gestalten · dein Foto", seo={"title": "Tasse gestalten", "description": "x"}), "seotitel") is None)
    p.append(soll({"warnung": 1}, f(title="Mädchen-Sandalen"), "warnung") is None)
    p.append("Erstickungsgefahr" in soll({"warnung": 1}, f(title="Klemmbausteine"), "warnung")["descriptionHtml"])
    r = soll({"fakten": [["Masse", "5 cm"], ["Gewicht", "ca. 9 g"]]}, f(descriptionHtml="<p>wiegt 9 g</p><h3>Versand &amp; Lieferung</h3>"), "fakten")["descriptionHtml"]
    p.append(r.index("Produktdetails") < r.index("Versand") and "Gewicht" not in r)
    f_ = lambda z, text, titel="T": fakten_block(z, "<p>" + text + "</p>", titel)
    p.append(f_([["Masse", "60 × 28cm"], ["Gewicht", "ca. 500 g"]], "Es misst 60 cm × 28 cm.") == "")
    p.append(f_([["Material", "Metall"], ["Masse", "7 cm"]], "aus leichtem Resin").count("Metall") == 0 and f_([["Material", "Metall"]], "aus leichtem Resin") == "" and f_([["Material", "Metall"]], "aus PC gefertigt") == "")
    p.append(f_([["Stromversorgung", "Batterie/Akku"]], "Strom kommt über USB") == "" and f_([["Netzstecker", "EU-Version"]], "Nennspannung von 100 bis 125 V") == "")
    p.append(f_([["Bildschirmgrösse", "1.32"]], "Uhr") == "")
    p.append(suchtext("Diese Leggings sind die ideale Basis. Diese Leggings sind die.") == "Diese Leggings sind die ideale Basis.")
    p.append(suchtext("Tasse aus Keramik. Mit Deckel und Löffel.") == "Tasse aus Keramik. Mit Deckel und Löffel.")
    p.append(f_([["Masse", "14 Zoll"]], "Rucksack") == "" and "7 cm" in f_([["Masse", "7 cm"]], "schlicht"))
    p.append(soll({"warnung": 1}, f(title="Plüsch-Kostüm Einhorn für Erwachsene"), "warnung") is None)
    p.append(soll({"fakten": [["Masse", "5 cm"]]}, f(descriptionHtml="Produktdetails"), "fakten") is None)
    print(f"Selbsttest {sum(p)}/{len(p)}"); sys.exit(0 if all(p) else 1)


if __name__ == "__main__":
    if "--selbsttest" in sys.argv: selbsttest()
    elif "--zurueck" in sys.argv: zurueck(sys.argv[sys.argv.index("--nur") + 1] if "--nur" in sys.argv else "")
    else: lauf()
