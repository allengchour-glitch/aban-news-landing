#!/usr/bin/env python3
"""anzeigen_studio.py — statische Anzeigen nach der Holo-Methode, mit eigenen Mitteln (17.12.2026).

Betreiber 17.12.: «lerne wie holo ai profibsds zu machen, sonst kaufe ich es». Methode und Muster: dropship/HOLO-AI-1712.md
(§2 Ablauf, §5 Layout-Muster L1–L12), Werbe-Regeln: dropship/ADS-LERNEN-1712.md. Nachgebaut ist Holos Kern:
Markenprofil + Produktpaket + Vorlage → mehrere Text-Vorschläge → wählen → rendern. Was wir anders machen (Holos Schwächen
laut Nutzern): das Produkt ist IMMER das Originalfoto (nie gemalt), Text setzt IMMER PIL (nie ein Bildmodell), und jede
Zeile läuft durch ein FAKTEN-TOR gegen die Produktseite, bevor sie ins Bild darf.

Ablauf je Produkt-Handle:
  1. Shopify lesen: Titel, Varianten/Preise live, Medien, Beschreibung (ohne Querverweise/Werbeblock), Judge.me-Bewertungen.
  2. Fakten bauen: Eigenschaften (Listenpunkte), Pflichthinweis («… nicht enthalten»), Farben, «statt/ohne»-Aussagen.
  3. Vorlagen wählen (3–5, nur wenn ihre Bedingung erfüllt ist):
       nutzen    L6  Nutzen-Headline + grosser Freisteller
       callouts  L2/L10 Feature-Callouts mit Linien zum Produkt (braucht Freisteller)
       split     L4  Textblock oben, Lifestyle-Foto unten (braucht ein erlaubtes Nicht-Freisteller-Foto)
       auswahl   Katalog: Farben/Ausführungen im Raster (braucht ≥ 2 Farben mit eigenem Bild)
       warum     L1  «Warum …?»-Liste mit Häkchen
       vergleich «statt»-Vergleich (braucht eine belegte statt/ohne/kein-Aussage)
       bewertung L2/L9 Social Proof — NUR mit ≥ 3 echten Judge.me-Bewertungen (sonst übersprungen, Grund im Ergebnis)
       vorher_nachher — NUR mit belegter Vorher/Nachher-Aussage auf der Seite (sonst übersprungen)
  4. Texte: Groq (gratis) → text_ki_ausweich (Gemini gratis/Kimi mit Guard) → feste Formeln. Je Anzeige 3 Varianten
     (Headline ≤ 7 Wörter, Unterzeile ≤ 12, Meta-Primärtext). Jede Zeile → fakten_tor(); was durchfällt, fliegt raus.
  5. Rendern (PIL, Schriften wie im Repo: InterDisplay Bold/Medium, DejaVu Serif für die Wortmarke) in 1:1, 4:5, 9:16
     (9:16 mit sicherer Zone y 250–1560). Variante A in allen Formaten, B und C in 4:5.
  6. Kurzvideo 9:16 über die Reel-Pipeline dropship/ads-material-1712/ads_reel.py (Foto-Reel, Hook ≤ 24 Zeichen,
     kein Voiceover, Musik nicht gesperrt und nicht unter den letzten 5, −14 LUFS) + Fremdmarken-Tor reel/fremdmarke.py.
  7. Ausgabe dropship/ads-studio/<handle>/: ads/*.jpg, kontaktbogen.jpg, texte.json, fakten.json, ergebnis.json, kurzvideo.

Optionale Eingabe dropship/ads-studio/<handle>/einstellungen.json:
  {"thema": "hell"|"dunkel", "bilder_aus": [0,1], "freisteller": [6], "held": 5, "callout_bild": 5, "lifestyle": [4],
   "farbbilder": {"Khaki": 29}, "retusche": {"0": [[x0,y0,x1,y1], …]}, "marken_verboten": ["dianpai"],
   "callout_punkte": [[fx,fy], …]}
  callout_punkte = Zielpunkt je Callout (Anteil der Freisteller-Breite/-Höhe), sonst fester Randpunkt auf 22/52/80 % Höhe.
  retusche = Ellipsen (Koordinaten im Originalbild), die per OpenCV-Inpaint verschwinden (Herstellername auf dem Zifferblatt).

Nichts wird gepostet oder in ein Werbekonto geladen. Das Werkzeug schreibt nur in den Ausgabeordner.

  python3 automation/ads/anzeigen_studio.py <handle> [--ohne-ki] [--ohne-video] [--vorlagen nutzen,callouts]
                                            [--texte vorschlag.json] [--nur-render]
  python3 automation/ads/anzeigen_studio.py --selbsttest      Fakten-Tor ohne Netz (erfundene Eigenschaft → abgelehnt)
"""
import argparse, html as htmlmod, importlib.util, json, os, random, re, subprocess, sys, tempfile, time, unicodedata, urllib.error, urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "automation"))
sys.path.insert(0, os.path.join(REPO, "automation", "reel"))

SHOP = os.environ.get("SHOPIFY_SHOP") or "au3j0y-hq.myshopify.com"
TOKEN_DATEI = "/tmp/cj_shop_token.txt"
AUSGABE = os.path.join(REPO, "dropship", "ads-studio")
ADS_REEL = os.path.join(REPO, "dropship", "ads-material-1712", "ads_reel.py")

# Schriften: nur solche, die Repo-Werkzeuge schon verwenden (produktseite_verbessern.py, overlay.py, tiktok_karussell.py)
F_H = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

FORMATE = {"1x1": (1080, 1080), "4x5": (1080, 1350), "9x16": (1080, 1920)}
# Inhaltszone je Format (x0, y0, x1, y1). 9:16: oben 250 und unten 360 px decken Story-/Reel-Leisten ab.
ZONE = {"1x1": (64, 56, 1016, 1024), "4x5": (64, 64, 1016, 1286), "9x16": (64, 250, 1016, 1560)}

THEMEN = {
    "hell": {"oben": (247, 243, 236), "unten": (232, 223, 210), "glanz": (255, 252, 246), "text": (30, 26, 22),
             "sub": (92, 82, 70), "akzent": (160, 120, 52), "pille": (30, 26, 22), "pille_text": (247, 243, 236),
             "karte": (255, 255, 255, 215), "kachel": (238, 231, 221, 255), "linie": (30, 26, 22), "schatten": 120},
    "dunkel": {"oben": (38, 34, 30), "unten": (11, 10, 9), "glanz": (78, 66, 48), "text": (250, 246, 238),
               "sub": (205, 196, 182), "akzent": (212, 175, 55), "pille": (212, 175, 55), "pille_text": (18, 16, 14),
               "karte": (255, 255, 255, 26), "kachel": (255, 255, 255, 22), "linie": (232, 222, 200), "schatten": 200},
}

# Pflicht-Fakten der Marke (HOLO-AI §2 Schritt 1, CLAUDE.md Versand/Zahlarten) — dürfen in jede Anzeige
MARKE_FAKTEN = ["Gratisversand CH ab CHF 50", "Versand CH unter CHF 50: CHF 4.90", "Lieferung 10–20 Werktage",
                "30 Tage Rückgabe", "TWINT", "Klarna", "Karte", "luxestyle.ch", "LuxeStyle", "Schweizer Shop"]
MARKE_ZEILE = "Gratisversand CH ab CHF 50 · Lieferung 10–20 Werktage · TWINT & Klarna"

VORLAGEN_REIHE = ["nutzen", "callouts", "split", "auswahl", "warum", "vergleich", "bewertung", "vorher_nachher"]
MAX_VORLAGEN, MIN_BEWERTUNGEN = 5, 3


# ─────────────────────────────────────────── Fakten-Tor ───────────────────────────────────────────
def norm(s):
    s = (s or "").lower().replace("ß", "ss")
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("é", "e"), ("è", "e"), ("à", "a"), ("–", "-"), ("—", "-"),
                 ("−", "-"), ("×", "x"), ("’", "'")):
        s = s.replace(a, b)
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


# Hart verboten, egal was auf der Seite steht (Hausregeln CLAUDE.md, ADS-LERNEN §2, HOLO-AI §2 Schritt 1)
VERBOTEN = [
    (r"wasser(dicht|fest)|waterproof", "«wasserdicht» nicht belegt (3 ATM = spritzwassergeschützt)"),
    (r"^(?!.*spritzwasser).*\b\d+\s*(m|atm|bar)\b(?!\w)", "Wasserangabe nur mit «spritzwassergeschützt»"),
    (r"\bswiss\b|swiss\s*made|schweizer\s+(uhr|qualitaet|marke|produkt|herstell|handwerk|design)|made\s+in\s+switzerland|aus\s+der\s+schweiz",
     "Schweiz-Herkunft nicht belegt"),
    (r"gratis\s+zurueck|kostenlose?\s+(rueck|retour)|free\s+returns", "Rücksendung ist nicht gratis"),
    (r"nur\s+(noch\s+)?heute|letzte\s+chance|endet\s+(heute|bald|in)|countdown|nur\s+noch\s+\d|solange\s+vorrat|ausverkauf",
     "Druck/Countdown verboten"),
    (r"\d\s*%|prozent|rabatt|\bsale\b|reduziert|statt\s+chf|\bspar|guenstiger\s+als|black\s*friday|gutschein|code\s+\w+",
     "Rabatt/Streichpreis nicht erlaubt"),
    (r"bestseller|nr\.?\s*1\b|testsieger|meistverkauft|beliebteste|virale?\b|tiktok", "Rang-/Hype-Behauptung unbelegt"),
    (r"garantiert|sofort\s+(lieferbar|da)|morgen\s+(da|bei\s+dir)|express|24\s*h|in\s+\d+\s+tagen\s+(da|bei)|blitzversand",
     "Lieferversprechen jenseits 10–20 Werktage"),
    (r"detox|entgift|lymph|verdauung|blaeh|schlaf|leber|schmerz|entzuend|heil|therap|lindert|wohlbefinden|entspann|"
     r"gesund|immun|abnehm|fett\s*verbrenn|stoffwechsel|kur\b|wirk", "Heil-/Wirkversprechen"),
    (r"liechtenstein.{0,40}gratis|gratis.{0,40}liechtenstein", "LI ist nicht gratis"),
    (r"weihnacht.{0,30}(rechtzeitig|bis|vor)|unter\s+den\s+baum", "Weihnachtsfrist bei 10–20 Werktagen nicht haltbar"),
]

ERLAUBT = set("""ab aus bei beim das dass dem den der des die dein deine deinen deiner deinem deines dich dir du ein eine einen
einem einer eines fuer mit ohne oder und nur noch mehr jetzt hier ganz so wie was warum wer wo auch statt vom von zum zur
im in am an auf ist sind wird hat haben bleibt bleiben kein keine keinen keinem alles alle einfach ansehen entdecken waehlen
shoppen bestellen kaufen finden sehen holen hol dazu wahl look stil style alltag jeden jede jeder jedes eins zwei drei vier
fuenf sechs sieben acht neun zehn elf zwoelf neu neue neuer neues schoen schoene schoener klar klare klarer echt echte
dieser diese dieses diesen this sich selbst wenn dann weil damit genau welche welcher welches eigene eigenen eigener
farbe farben farbig deinen dein jetzt shop mal schon immer gerne gern direkt besser bessere mal uns unser unsere wir
nichts etwas viel viele dabei solange einmal gemacht fertig bereit los hey hallo luxe sorglos clever pur plus eben mal""".split())

# Stimmungswörter ohne prüfbare Produktbehauptung (wie Holos «Craft your calm») — frei. NICHT hier: langlebig, Komfort,
# Präzision, hochwertig, praktisch (das wären Eigenschaften, die belegt sein müssen).
STIMMUNG = set("""elegant elegante eleganter eleganz stilvoll stilvolle klassisch klassische klassischen klassiker zeitlos
zeitlose modern moderne modernen preis preise noetig braucht brauchst passt passend wahl waehle sichere gönn goenn
lieblingsfarbe auftritt auftreten handgelenk minuten moment momente""".split())
# Synonyme → Wort, das auf der Seite stehen muss
SYNONYM = {"mann": "herren", "maenner": "herren", "frau": "damen", "frauen": "damen", "armbaender": "armband",
           "selbstaufziehend": "selbst auf", "kostenlos": "gratis", "kostenloser": "gratis", "kostenlose": "gratis",
           "versandkostenfrei": "gratisversand", "traegst": "tragen", "traegt": "tragen", "batteriefrei": "ohne batterie"}

ZAHLWORT = {"eins": "1", "ein": None, "zwei": "2", "drei": "3", "vier": "4", "fuenf": "5", "sechs": "6", "sieben": "7",
            "acht": "8", "neun": "9", "zehn": "10", "elf": "11", "zwoelf": "12"}


def zahlen_in(text):
    t = norm(text).replace("'", "")
    out = set()
    for z in re.findall(r"\d+(?:[.,]\d+)?", t):
        z = z.replace(",", ".")
        out.add(z)
        if "." in z:
            out.add(z.rstrip("0").rstrip("."))
    for w, d in ZAHLWORT.items():
        if d and re.search(r"(?<![a-z])" + w + r"(?![a-z])", t):
            out.add(d)
    return out


def _belegt(wort, korpus):
    if wort in korpus:
        return True
    for suf in ("en", "er", "es", "em", "e", "n", "s"):
        if len(wort) - len(suf) >= 3 and wort.endswith(suf) and wort[: -len(suf)] in korpus:
            return True
    # Komposita: «Edelstahlarmband» = «edelstahl» + «armband», beide belegt
    for i in range(4, len(wort) - 3):
        if _belegt_teil(wort[:i], korpus) and _belegt_teil(wort[i:], korpus):
            return True
    return False


def _belegt_teil(t, korpus):
    if len(t) < 4:
        return False
    return t in korpus or any(t.endswith(s) and len(t) - len(s) >= 4 and t[: -len(s)] in korpus for s in ("en", "e", "n", "s"))


def fakten_tor(text, fakten, feld="text", max_woerter=None):
    """→ (ok, [gründe]). Ein Text darf nur Wörter/Zahlen enthalten, die auf der Produktseite oder in den Marken-Fakten
    stehen, und keine Verbotsklasse berühren. Funktionswörter und CTA-Verben sind frei (ERLAUBT)."""
    gruende = []
    roh = (text or "").strip()
    if not roh:
        return False, ["leer"]
    n = norm(roh)
    for muster, grund in VERBOTEN:
        if re.search(muster, n):
            gruende.append(grund)
    if re.search(r"liefer|versand|zustell|bei\s+dir|ankunft", n) and re.search(r"\d+\s*(tag|stund|woche|werktag|h\b)", n) \
            and not re.search(r"10\s*[-–]\s*20\s*werktage", n):
        gruende.append("Lieferzeit ausser 10–20 Werktage")
    if re.search(r"★|⭐|\bsterne?\b|bewertung|rezension|kunden\s+(lieben|sagen)|\d[.,]\d\s*/\s*5", n + roh):
        if fakten.get("bewertungen", {}).get("anzahl", 0) < MIN_BEWERTUNGEN:
            gruende.append("Bewertung/Sterne ohne echte Bewertungen")
    for m in fakten.get("marken_verboten", []):
        if re.search(r"(?<![a-z0-9])" + re.escape(norm(m)) + r"(?![a-z0-9])", n):
            gruende.append(f"Fremdmarke «{m}»")
    try:
        import heilversprechen as hv  # noqa: WPS433 (liest beim Import nur die Token-Datei)
        if hv.ist_heilaussage(roh) or hv.HEILWORT.search(roh):
            gruende.append("Heilaussage (heilversprechen.py)")
    except Exception:  # noqa: BLE001 — ohne Modul greift die eigene Verbotsliste oben
        pass
    zahlen_ok = fakten["_zahlen"]
    for z in zahlen_in(roh):
        if z not in zahlen_ok:
            gruende.append(f"Zahl {z} nicht belegt")
    korpus = fakten["_korpus"]
    for w in re.findall(r"[a-z]+", n):
        if len(w) < 4 or w in ERLAUBT or w in ZAHLWORT or w in STIMMUNG:
            continue
        if w in SYNONYM:
            if SYNONYM[w] not in korpus:
                gruende.append(f"unbelegt: {w} (→ {SYNONYM[w]})")
            continue
        if not _belegt(w, korpus):
            gruende.append(f"unbelegt: {w}")
    if max_woerter and len(re.findall(r"[\wÄÖÜäöü.]+", roh)) > max_woerter:
        gruende.append(f"{feld} > {max_woerter} Wörter")
    pf = fakten.get("pflicht")
    if feld == "primaertext" and pf and norm(pf) not in n:
        gruende.append(f"Pflichthinweis «{pf}» fehlt")
    return not gruende, sorted(set(gruende))


# ─────────────────────────────────────────── Shopify ───────────────────────────────────────────
def gql(q, v=None):
    for versuch in range(2):
        tok = open(TOKEN_DATEI).read().strip()
        req = urllib.request.Request(f"https://{SHOP}/admin/api/2025-01/graphql.json",
                                     data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                     headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read().decode())
            if d.get("errors"):
                raise RuntimeError(str(d["errors"])[:300])
            return d["data"]
        except Exception:
            if versuch:
                raise
            subprocess.run(["bash", os.path.join(REPO, "automation", "shop_token_refresh.sh")], capture_output=True)


Q_PRODUKT = """query($h:String!){productByHandle(handle:$h){id title status handle descriptionHtml tags
 options{name values}
 variants(first:100){nodes{title price compareAtPrice selectedOptions{name value} image{url}}}
 media(first:60){nodes{... on MediaImage{image{url width height altText}}}}
 metafields(first:40){nodes{namespace key value}}}}"""


def html_zu_text(h):
    h = re.sub(r"(?i)<br\s*/?>|</(p|li|h\d|div|tr)>", "\n", h or "")
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", h))
    return "\n".join(z.strip() for z in re.sub(r"[ \t\u00a0]+", " ", t).split("\n") if z.strip())


# Querverweise und Werbeblöcke gehören NICHT zum Produktbeleg («Bestseller», andere Produkte, Rabattcode)
SCHNITT = re.compile(r"(?im)^\s*(passend dazu|weitere .{0,40}produkte|das koennte dir auch|das könnte dir auch|🛍|🛡|sorglos shoppen)")


def fakten_bauen(p, einst):
    text = html_zu_text(p["descriptionHtml"])
    zeilen, behalten = text.split("\n"), []
    for z in zeilen:
        if SCHNITT.search(z) or re.search(r"(?i)sorglos shoppen|könnte dir auch gefallen", z):
            break
        behalten.append(z)
    beschr = "\n".join(behalten)
    li = [html_zu_text(x).replace("\n", " ") for x in re.findall(r"(?is)<li[^>]*>(.*?)</li>", p["descriptionHtml"] or "")]
    li = [x for x in li if x and not re.search(r"(?i)ratgeber|ansehen|wimpernserum|haaröl|roll-on|bestseller", x)]
    details = {}
    for x in li:
        m = re.match(r"\s*([^:]{2,30}):\s*(.+)", x)
        if m:
            details[m.group(1).strip()] = m.group(2).strip()
    eigenschaften = [x for x in li if ":" not in x[:32]]
    pflicht = None
    m = re.search(r"([A-ZÄÖÜ][\wäöüÄÖÜ-]+)\s+ist\s+nicht\s+enthalten", beschr)
    if m:
        pflicht = f"{m.group(1)} nicht enthalten"
    statt = [s for s in re.split(r"(?<=[.!])\s+|\n", beschr)
             if re.search(r"(?i)\bstatt\b|\bkein(e|en)?\b|\bohne\b", s) and not re.search(r"(?i)nicht enthalten|nennt der hersteller", s)]
    preise = sorted({float(v["price"]) for v in p["variants"]["nodes"]})
    farb_opt = next((o for o in p["options"] if re.search(r"(?i)farbe|color|colour", o["name"])), None)
    if not farb_opt and p["options"] and p["options"][0]["name"].lower() == "title":
        farb_opt = None
    elif not farb_opt and p["options"]:
        farb_opt = p["options"][0]
    farben = farb_opt["values"] if farb_opt else []
    bew = {"anzahl": 0, "schnitt": 0.0}
    for mf in p["metafields"]["nodes"]:
        if mf["namespace"] == "judgeme" and mf["key"] == "review_widget_data":
            try:
                d = json.loads(mf["value"]); bew = {"anzahl": int(d.get("number_of_reviews") or 0),
                                                     "schnitt": float(d.get("average_rating") or 0)}
            except Exception:  # noqa: BLE001
                pass
    medien = []
    for i, m in enumerate(p["media"]["nodes"]):
        if m.get("image"):
            medien.append({"i": i, "url": m["image"]["url"], "alt": m["image"].get("altText") or ""})
    varianten = [{"titel": v["title"], "preis": v["price"], "optionen": {o["name"]: o["value"] for o in v["selectedOptions"]},
                  "bild": (v.get("image") or {}).get("url")} for v in p["variants"]["nodes"]]
    titel = p["title"]
    kurz = re.split(r"\s+[·–|-]\s+", titel)[0].strip()
    korpus_roh = "\n".join([titel, beschr, " ".join(li), " ".join(farben),
                            " ".join(v["titel"] for v in varianten), " ".join(MARKE_FAKTEN)]
                           + [f"{k} {w}" for k, w in details.items()])
    zahlen = zahlen_in(korpus_roh) | {f"{x:.2f}" for x in preise} | {f"{x:g}" for x in preise} | {str(len(farben))}
    return {
        "handle": p["handle"], "titel": titel, "kurzname": kurz, "status": p["status"],
        "preis_min": preise[0], "preis_max": preise[-1],
        "preis_text": (f"CHF {preise[0]:.2f}" if len(preise) == 1 else f"ab CHF {preise[0]:.2f}"),
        "farben": farben, "farb_option": farb_opt["name"] if farb_opt else None,
        "eigenschaften": eigenschaften, "details": details, "pflicht": pflicht, "statt": statt[:6],
        "bewertungen": bew, "medien": medien, "varianten": varianten, "beschreibung": beschr,
        "marken_verboten": list(einst.get("marken_verboten", [])) + _fremdmarken_liste(),
        "_korpus": norm(korpus_roh), "_zahlen": sorted(zahlen),
    }


def _fremdmarken_liste():
    try:
        import fremdmarke
        return fremdmarke.liste()
    except Exception:  # noqa: BLE001
        return []


# ─────────────────────────────────────────── Bilder ───────────────────────────────────────────
def _ads_reel():
    spec = importlib.util.spec_from_file_location("ads_reel", ADS_REEL)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def ist_freisteller(im):
    """Katalog-Freisteller (weisser Grund) — bestehende Regel aus reel/bild_reel.py."""
    try:
        from bild_reel import freisteller
        return freisteller(im)
    except Exception:  # noqa: BLE001
        return _ads_reel().freisteller(im)


def retuschieren(im, ellipsen):
    """Herstellername o. ä. per OpenCV-Inpaint entfernen (wie dropship/ads-material-1712/logo_weg.py)."""
    import cv2
    a = cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)
    m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in ellipsen:
        cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 255, -1)
    out = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    out = (cv2.GaussianBlur(out, (0, 0), 1.2) * (m[..., None] / 255.0) + out * (1 - m[..., None] / 255.0)).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))


def bilder_laden(fakten, einst, ordner):
    os.makedirs(ordner, exist_ok=True)
    aus = set(einst.get("bilder_aus", []))
    ret = {int(k): v for k, v in einst.get("retusche", {}).items()}
    reel = _ads_reel()
    for m in fakten["medien"]:
        pfad = os.path.join(ordner, f"{m['i']}.png")
        if not os.path.exists(pfad):
            roh = os.path.join(ordner, f"{m['i']}_roh.img")
            urllib.request.urlretrieve(m["url"], roh)
            im = Image.open(roh).convert("RGB")
            if m["i"] in ret:
                im = retuschieren(im, ret[m["i"]])
            im.save(pfad); os.remove(roh)
        im = Image.open(pfad).convert("RGB")
        m["pfad"], m["w"], m["h"] = pfad, im.width, im.height
        m["aus"] = m["i"] in aus
        m["frei"] = ist_freisteller(im) or m["i"] in set(einst.get("freisteller", []))
        if m["frei"]:
            fp = os.path.join(ordner, f"{m['i']}_frei.png")
            if not os.path.exists(fp):
                reel.ausschneiden(im).save(fp)
            m["frei_pfad"] = fp
    return fakten["medien"]


def medium(medien, i):
    return next((m for m in medien if m["i"] == i), None)


def freisteller_bild(m):
    return Image.open(m["frei_pfad"]).convert("RGBA")


# ─────────────────────────────────────────── Zeichnen ───────────────────────────────────────────
def schrift(pfad, gr):
    return ImageFont.truetype(pfad, int(gr))


def grund(W, H, th, glanz_y=0.55):
    a = np.linspace(0, 1, H)[:, None, None]
    o, u = np.array(th["oben"], float), np.array(th["unten"], float)
    g = o * (1 - a) + u * a
    g = np.repeat(g, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.55)) ** 2 + ((yy - H * glanz_y) / (H * 0.42)) ** 2)
    k = np.clip(1 - r, 0, 1)[..., None] ** 1.6 * 0.55
    g = g * (1 - k) + np.array(th["glanz"], float) * k
    return Image.fromarray(g.clip(0, 255).astype(np.uint8)).convert("RGBA")


def umbrechen(d, text, f, breite):
    zeilen, z = [], ""
    for w in text.split():
        t = (z + " " + w).strip()
        if d.textlength(t, font=f) <= breite or not z:
            z = t
        else:
            zeilen.append(z); z = w
    if z:
        zeilen.append(z)
    return zeilen


def ausgewogen(d, text, f, breite, n):
    """Zeilen möglichst gleich lang (Headline wirkt ruhiger als Flattersatz mit Einzelwort unten)."""
    w = text.split()
    if n <= 1 or len(w) < 2:
        return umbrechen(d, text, f, breite)
    best = None
    for i in range(1, len(w)):
        a, b = " ".join(w[:i]), " ".join(w[i:])
        la, lb = d.textlength(a, font=f), d.textlength(b, font=f)
        if la <= breite and lb <= breite:
            s = abs(la - lb)
            if best is None or s < best[0]:
                best = (s, [a, b])
    return best[1] if best and n == 2 else umbrechen(d, text, f, breite)


def textblock(img, text, x, y, breite, pfad, max_gr, min_gr, farbe, max_zeilen=2, ausrichtung="mitte", zeilenabstand=1.06,
              ausgleich=True):
    """Setzt Text in die Breite (verkleinert bis min_gr) und gibt die Unterkante zurück."""
    d = ImageDraw.Draw(img)
    gr = max_gr
    while True:
        f = schrift(pfad, gr)
        z = umbrechen(d, text, f, breite)
        if len(z) == 2 and ausgleich and max_zeilen >= 2:
            z = ausgewogen(d, text, f, breite, 2)
        if len(z) <= max_zeilen or gr <= min_gr:
            break
        gr -= 2
    z = z[:max_zeilen]
    asc, desc = f.getmetrics()
    lh = int(gr * zeilenabstand)
    for k, zl in enumerate(z):
        yy = y + k * lh
        if ausrichtung == "mitte":
            d.text((x + breite / 2, yy), zl, font=f, fill=farbe, anchor="ma")
        else:
            d.text((x, yy), zl, font=f, fill=farbe, anchor="la")
    return y + (len(z) - 1) * lh + asc + desc * 0.3


def wortmarke(img, cx, y, th, gr=30):
    d = ImageDraw.Draw(img)
    f = schrift(F_SERIF, gr)
    t = "LUXESTYLE"
    sp = gr * 0.42
    breite = sum(d.textlength(c, font=f) for c in t) + sp * (len(t) - 1)
    x = cx - breite / 2
    for c in t:
        d.text((x, y), c, font=f, fill=th["akzent"], anchor="la")
        x += d.textlength(c, font=f) + sp
    return y + gr * 1.15


def pille(img, text, x, y, th, gr=38, voll=True, anker="links", farbe=None, textfarbe=None, pad=(34, 16)):
    d = ImageDraw.Draw(img)
    f = schrift(F_H, gr)
    tw = d.textlength(text, font=f)
    w, h = tw + 2 * pad[0], gr + 2 * pad[1]
    if anker == "mitte":
        x = x - w / 2
    elif anker == "rechts":
        x = x - w
    bg = farbe or th["pille"]
    if voll:
        d.rounded_rectangle((x, y, x + w, y + h), radius=h / 2, fill=bg)
        d.text((x + w / 2, y + h / 2), text, font=f, fill=textfarbe or th["pille_text"], anchor="mm")
    else:
        d.rounded_rectangle((x, y, x + w, y + h), radius=h / 2, outline=bg, width=3)
        d.text((x + w / 2, y + h / 2), text, font=f, fill=textfarbe or th["text"], anchor="mm")
    return (x, y, x + w, y + h)


def produkt_setzen(img, fg, box, th, schatten=True, anker="mitte"):
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    s = min(bw / fg.width, bh / fg.height)
    g = fg.resize((max(1, int(fg.width * s)), max(1, int(fg.height * s))), Image.LANCZOS)
    x = int(x0 + (bw - g.width) / 2)
    y = int(y0 + (bh - g.height) / 2) if anker == "mitte" else int(y1 - g.height)
    if schatten and g.mode == "RGBA":
        sch = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sch).ellipse((x + g.width * 0.12, y + g.height * 0.93, x + g.width * 0.88, y + g.height * 1.03),
                                    fill=(0, 0, 0, th["schatten"]))
        sch = sch.filter(ImageFilter.GaussianBlur(28))
        img.alpha_composite(sch)
        kont = Image.new("RGBA", img.size, (0, 0, 0, 0))
        a = g.split()[3].point(lambda v: int(v * 0.30))
        kont.paste(Image.new("RGBA", g.size, (0, 0, 0, 255)), (x + 10, y + 22), a)
        img.alpha_composite(kont.filter(ImageFilter.GaussianBlur(18)))
    if g.mode == "RGBA":
        img.alpha_composite(g, (x, y))
    else:
        img.paste(g, (x, y))
    return (x, y, x + g.width, y + g.height), g


def foto_karte(img, foto, box, radius=34):
    x0, y0, x1, y1 = [int(v) for v in box]
    bw, bh = x1 - x0, y1 - y0
    s = max(bw / foto.width, bh / foto.height)
    g = foto.resize((int(foto.width * s) + 1, int(foto.height * s) + 1), Image.LANCZOS)
    g = g.crop(((g.width - bw) // 2, (g.height - bh) // 2, (g.width - bw) // 2 + bw, (g.height - bh) // 2 + bh))
    m = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), radius=radius, fill=255)
    img.paste(g.convert("RGBA"), (x0, y0), m)


def haken(d, cx, cy, r, th, gut=True):
    if gut:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=th["akzent"])
        d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)],
               fill=th["pille_text"] if th is THEMEN["dunkel"] else (255, 255, 255), width=max(3, int(r * 0.26)), joint="curve")
    else:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=th["sub"], width=3)
        k = r * 0.38
        d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=th["sub"], width=max(3, int(r * 0.2)))
        d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=th["sub"], width=max(3, int(r * 0.2)))


def fuss_zeichnen(img, fmt, th, preis, cta, pflicht=None):
    x0, y0, x1, y1 = ZONE[fmt]
    gr = 36 if fmt != "9x16" else 40
    h = gr + 32
    y = y1 - h
    probe = Image.new("RGBA", (10, 10))
    pd = ImageDraw.Draw(probe)
    w1 = pd.textlength(preis, font=schrift(F_H, gr)) + 68
    w2 = pd.textlength(cta + "  →", font=schrift(F_H, gr)) + 68
    x = (x0 + x1) / 2 - (w1 + 20 + w2) / 2
    pille(img, preis, x, y, th, gr=gr)
    pille(img, cta + "  →", x + w1 + 20, y, th, gr=gr, voll=False, farbe=th["text"])
    if pflicht:
        d = ImageDraw.Draw(img)
        d.text(((x0 + x1) / 2, y - 18), pflicht, font=schrift(F_M, 27 if fmt != "9x16" else 31), fill=th["sub"], anchor="md")
        return y - 18 - 40
    return y - 24


def kopf(img, fmt, th):
    x0, y0, x1, y1 = ZONE[fmt]
    return wortmarke(img, (x0 + x1) / 2, y0 + 6, th, gr=28 if fmt == "1x1" else 32) + (18 if fmt == "1x1" else 28)


def hl_groesse(fmt):
    return {"1x1": (84, 54), "4x5": (92, 58), "9x16": (104, 64)}[fmt]


# ─────────────────────────────────────────── Vorlagen ───────────────────────────────────────────
def v_nutzen(fmt, th, k, b):
    W, H = FORMATE[fmt]; x0, y0, x1, y1 = ZONE[fmt]
    img = grund(W, H, th, 0.62)
    y = kopf(img, fmt, th)
    mx, mn = hl_groesse(fmt)
    y = textblock(img, k["headline"], x0, y, x1 - x0, F_H, mx, mn, th["text"]) + (14 if fmt == "1x1" else 22)
    y = textblock(img, k["sub"], x0 + 30, y, x1 - x0 - 60, F_M, 38 if fmt != "9x16" else 44, 28, th["sub"], max_zeilen=2) + 10
    unten = fuss_zeichnen(img, fmt, th, b["preis"], b["cta"], b.get("pflicht"))
    produkt_setzen(img, b["held"], (x0 + 20, y + 10, x1 - 20, unten - 20), th)
    return img


def v_callouts(fmt, th, k, b):
    W, H = FORMATE[fmt]; x0, y0, x1, y1 = ZONE[fmt]
    img = grund(W, H, th, 0.58)
    y = kopf(img, fmt, th)
    mx, mn = hl_groesse(fmt)
    y = textblock(img, k["headline"], x0, y, x1 - x0, F_H, mx - 6, mn, th["text"]) + 16
    unten = fuss_zeichnen(img, fmt, th, b["preis"], b["cta"], b.get("pflicht"))
    d = ImageDraw.Draw(img)
    f = schrift(F_H, 34)
    pts = b["callouts"][:3]
    wrap = 250 if fmt != "9x16" else 190     # 9:16 ist gleich breit wie 4:5 → schmalere Labels, damit das Produkt grösser wird
    # Label-Breite zuerst messen, das Produkt bekommt den Raum dazwischen (Labels dürfen das Produkt nicht verdecken)
    def label_zeilen(t):
        z = umbrechen(d, t, f, wrap)
        return z if len(z) <= 2 else [z[0], " ".join(z[1:])]
    labelw = min(330, max([d.textlength(z, font=f) for t in pts for z in label_zeilen(t)] + [120]) + 44)
    pbox = (x0 + labelw + 18, y + 20, x1 - labelw - 18, unten - 30)
    (px0, py0, px1, py1), g = produkt_setzen(img, b["callout_bild"], pbox, th)
    alpha = np.array(g.split()[3])
    reihen = [0.22, 0.52, 0.80]
    seiten = ["links", "rechts", "links"]
    for j, (txt, rf, seite) in enumerate(zip(pts, reihen, seiten)):
        punkte = b.get("callout_punkte") or []
        if j < len(punkte) and punkte[j]:
            # feste Zielpunkte je Merkmal (Anteil der Freisteller-Box) – sonst zeigt «Datum» auf die Lünette
            fx, fy = punkte[j]
            ax, ay = px0 + int(alpha.shape[1] * fx), py0 + int(alpha.shape[0] * fy)
        else:
            ry = int(alpha.shape[0] * rf)
            zeile = np.where(alpha[max(0, ry - 3):ry + 3].max(axis=0) > 128)[0]
            if not len(zeile):
                continue
            ax = px0 + (zeile[0] + 14 if seite == "links" else zeile[-1] - 14)
            ay = py0 + ry
        zl = label_zeilen(txt)
        lh = int(f.size * 1.12)
        th_l = len(zl) * lh + 28
        bw_l = max(d.textlength(z, font=f) for z in zl) + 44
        ly = ay - th_l / 2
        ly = max(y + 10, min(ly, unten - th_l - 30))
        lx = x0 if seite == "links" else x1 - bw_l
        karte = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(karte).rounded_rectangle((lx, ly, lx + bw_l, ly + th_l), radius=22, fill=th["karte"])
        img.alpha_composite(karte)
        d = ImageDraw.Draw(img)
        for q, z in enumerate(zl):
            d.text((lx + 22, ly + 14 + q * lh), z, font=f, fill=th["text"], anchor="la")
        ex = lx + bw_l if seite == "links" else lx
        ey = ly + th_l / 2
        d.line([(ex, ey), (ax, ay)], fill=th["linie"], width=3)
        d.ellipse((ax - 11, ay - 11, ax + 11, ay + 11), fill=th["akzent"], outline=(255, 255, 255), width=3)
    return img


def v_split(fmt, th, k, b):
    W, H = FORMATE[fmt]; x0, y0, x1, y1 = ZONE[fmt]
    img = grund(W, H, th, 0.3)
    teil = {"1x1": 0.47, "4x5": 0.43, "9x16": 0.40}[fmt]
    oben_h = int(H * teil)
    if fmt == "9x16":
        oben_h = int(y0 + (y1 - y0) * 0.42)
    y = kopf(img, fmt, th)
    mx, mn = hl_groesse(fmt)
    y = textblock(img, k["headline"], x0, y, x1 - x0, F_H, mx - 4, mn, th["text"]) + 14
    y = textblock(img, k["sub"], x0 + 30, y, x1 - x0 - 60, F_M, 36 if fmt != "9x16" else 42, 28, th["sub"], max_zeilen=2)
    unten = fuss_zeichnen(img, fmt, th, b["preis"], b["cta"], b.get("pflicht"))
    foto_karte(img, b["lifestyle"], (x0, max(y + 30, oben_h), x1, unten - 22))
    return img


def v_auswahl(fmt, th, k, b):
    W, H = FORMATE[fmt]; x0, y0, x1, y1 = ZONE[fmt]
    img = grund(W, H, th, 0.55)
    y = kopf(img, fmt, th)
    mx, mn = hl_groesse(fmt)
    y = textblock(img, k["headline"], x0, y, x1 - x0, F_H, mx - 6, mn, th["text"]) + 14
    unten = fuss_zeichnen(img, fmt, th, b["preis"], b["cta"], b.get("pflicht"))
    farben = b["farbbilder"][:4]
    n = len(farben)
    spalten = 2 if n >= 3 else n
    zeilen_n = (n + spalten - 1) // spalten
    if fmt == "1x1" and n == 4:
        spalten, zeilen_n = 4, 1
    gw = (x1 - x0 - (spalten - 1) * 24) / spalten
    gh = (unten - 20 - (y + 10) - (zeilen_n - 1) * 24) / zeilen_n
    fl = schrift(F_M, 32 if fmt != "9x16" else 38)
    for j, (name, bild) in enumerate(farben):
        c, r = j % spalten, j // spalten
        bx, by = x0 + c * (gw + 24), y + 10 + r * (gh + 24)
        karte = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(karte).rounded_rectangle((bx, by, bx + gw, by + gh), radius=28, fill=th["kachel"])
        img.alpha_composite(karte)
        produkt_setzen(img, bild, (bx + 24, by + 22, bx + gw - 24, by + gh - 70), th, schatten=True)
        ImageDraw.Draw(img).text((bx + gw / 2, by + gh - 26), name, font=fl, fill=th["text"], anchor="md")
    return img


def v_warum(fmt, th, k, b):
    W, H = FORMATE[fmt]; x0, y0, x1, y1 = ZONE[fmt]
    img = grund(W, H, th, 0.5)
    y = kopf(img, fmt, th)
    mx, mn = hl_groesse(fmt)
    y = textblock(img, k["headline"], x0, y, x1 - x0, F_H, mx - 4, mn, th["text"]) + 18
    unten = fuss_zeichnen(img, fmt, th, b["preis"], b["cta"], b.get("pflicht"))
    punkte = b["punkte"][:4]
    probe = ImageDraw.Draw(img)
    if fmt == "9x16":
        kx0, kx1 = x0, x1
    else:
        kx0, kx1 = x0 + (x1 - x0) * 0.40, x1
    # EINE Schriftgrösse für alle Punkte, so dass jeder auf eine Zeile passt (ruhiger als gemischte Umbrüche)
    gr = 40 if fmt != "9x16" else 46
    while gr > 26 and max(probe.textlength(p, font=schrift(F_H, gr)) for p in punkte) > kx1 - kx0 - 110:
        gr -= 2
    f = schrift(F_H, gr)
    lh = int(gr * 2.0)
    kh = len(punkte) * lh + 40
    if fmt == "9x16":
        ky = unten - 30 - kh
        produkt_setzen(img, b["held"], (x0 + 40, y + 10, x1 - 40, ky - 40), th)
    else:
        ky = y + ((unten - 30 - y) - kh) / 2
        produkt_setzen(img, b["held"], (x0, y + 10, kx0 - 24, unten - 30), th)
    karte = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(karte).rounded_rectangle((kx0, ky, kx1, ky + kh), radius=30, fill=th["karte"])
    img.alpha_composite(karte)
    d = ImageDraw.Draw(img)
    for j, p in enumerate(punkte):
        cy = ky + 20 + lh * j + lh / 2
        haken(d, kx0 + 46, cy, int(gr * 0.55), th)
        d.text((kx0 + 84, cy), p, font=f, fill=th["text"], anchor="lm")
    return img


def v_vergleich(fmt, th, k, b):
    W, H = FORMATE[fmt]; x0, y0, x1, y1 = ZONE[fmt]
    img = grund(W, H, th, 0.5)
    y = kopf(img, fmt, th)
    mx, mn = hl_groesse(fmt)
    y = textblock(img, k["headline"], x0, y, x1 - x0, F_H, mx - 6, mn, th["text"]) + 20
    unten = fuss_zeichnen(img, fmt, th, b["preis"], b["cta"], b.get("pflicht"))
    v = b["vergleich"]
    sp = 22
    cw = (x1 - x0 - sp) / 2
    ch = unten - 30 - y
    fT = schrift(F_H, 34 if fmt != "9x16" else 40)
    fP = schrift(F_M, 30 if fmt != "9x16" else 36)
    for seite, (cx0, titel, punkte, gut) in enumerate([(x0, v["statt_titel"], v["statt"], False),
                                                       (x0 + cw + sp, v["mit_titel"], v["mit"], True)]):
        karte = Image.new("RGBA", img.size, (0, 0, 0, 0))
        fuell = th["karte"] if gut else ((0, 0, 0, 18) if th is THEMEN["hell"] else (255, 255, 255, 10))
        ImageDraw.Draw(karte).rounded_rectangle((cx0, y, cx0 + cw, y + ch), radius=30, fill=fuell,
                                                outline=th["akzent"] if gut else None, width=4 if gut else 0)
        img.alpha_composite(karte)
        d = ImageDraw.Draw(img)
        d.text((cx0 + cw / 2, y + 30), titel, font=fT, fill=th["akzent"] if gut else th["sub"], anchor="ma")
        top = y + 30 + fT.size + 20
        bildh = ch * (0.42 if fmt != "1x1" else 0.36)
        if gut:
            produkt_setzen(img, b["held"], (cx0 + 30, top, cx0 + cw - 30, top + bildh), th, schatten=False)
        else:
            # links kein Bild: die «alten» Dinge stehen gross und durchgestrichen in der Bildfläche
            fS = schrift(F_H, 40 if fmt != "9x16" else 46)
            n = max(1, len(punkte[:3]))
            hl = (y + ch - 40 - top)
            for j, ptxt in enumerate(punkte[:3]):
                cy = top + hl * (j + 0.5) / n
                tw = d.textlength(ptxt, font=fS)
                d.text((cx0 + cw / 2, cy), ptxt, font=fS, fill=th["sub"], anchor="mm")
                d.line([(cx0 + cw / 2 - tw / 2 - 6, cy + 2), (cx0 + cw / 2 + tw / 2 + 6, cy + 2)], fill=th["sub"], width=4)
            punkte = []
        d = ImageDraw.Draw(img)
        py = top + bildh + 24
        lh = (y + ch - 24 - py) / max(1, len(punkte))
        lh = min(lh, fP.size * 2.4)
        for j, ptxt in enumerate(punkte[:3]):
            cy = py + lh * j + lh / 2
            haken(d, cx0 + 38, cy, 17 if fmt != "9x16" else 20, th, gut=gut)
            zl = umbrechen(d, ptxt, fP, cw - 84)
            if len(zl) > 1:
                d.text((cx0 + 66, cy - fP.size * 0.58), zl[0], font=fP, fill=th["text"] if gut else th["sub"], anchor="lm")
                d.text((cx0 + 66, cy + fP.size * 0.58), " ".join(zl[1:]), font=fP, fill=th["text"] if gut else th["sub"], anchor="lm")
            else:
                d.text((cx0 + 66, cy), ptxt, font=fP, fill=th["text"] if gut else th["sub"], anchor="lm")
    return img


VORLAGEN = {"nutzen": v_nutzen, "callouts": v_callouts, "split": v_split, "auswahl": v_auswahl, "warum": v_warum,
            "vergleich": v_vergleich}
HOLO_MUSTER = {"nutzen": "L6 Freisteller + Nutzen-Headline", "callouts": "L2/L10 Feature-Callouts",
               "split": "L4 Text oben / Foto unten", "auswahl": "Katalog: Ausführungen im Raster",
               "warum": "L1 «Warum …»-Liste", "vergleich": "Vergleich «statt»", "bewertung": "L2/L9 Social Proof",
               "vorher_nachher": "Vorher/Nachher"}


# ─────────────────────────────────────────── Auswahl ───────────────────────────────────────────
def material_waehlen(fakten, medien, einst):
    erlaubt = [m for m in medien if not m["aus"]]
    frei = [m for m in erlaubt if m["frei"]]
    held_i = einst.get("held")
    held = medium(medien, held_i) if held_i is not None else (frei[0] if frei else None)
    call = medium(medien, einst.get("callout_bild")) if einst.get("callout_bild") is not None else held
    life = ([medium(medien, i) for i in einst["lifestyle"]] if "lifestyle" in einst
            else [m for m in erlaubt if not m["frei"]])
    life = [m for m in life if m]
    # Farbe → Bild: Variantenbild, sonst Vorgabe aus einstellungen.farbbilder
    url_i = {m["url"].split("?")[0]: m for m in medien}
    farbbilder, gesehen = [], set()
    vorgabe = einst.get("farbbilder", {})
    for farbe in fakten["farben"]:
        m = medium(medien, vorgabe[farbe]) if farbe in vorgabe else None
        if not m:
            for v in fakten["varianten"]:
                if v["optionen"].get(fakten["farb_option"]) == farbe and v["bild"]:
                    m = url_i.get(v["bild"].split("?")[0])
                    if m and not m["aus"]:
                        break
                    m = None
        if m and m["frei"] and m["i"] not in gesehen:
            farbbilder.append((farbe, m)); gesehen.add(m["i"])
    return {"held": held, "callout_bild": call if call and call["frei"] else None, "lifestyle": life,
            "farbbilder": farbbilder}


def vorlagen_waehlen(fakten, mat, wunsch=None):
    gruende, gewaehlt = {}, []
    for v in (wunsch or VORLAGEN_REIHE):
        if v == "nutzen":
            ok = bool(mat["held"] and mat["held"]["frei"]); g = "kein Freisteller"
        elif v == "callouts":
            ok = bool(mat["callout_bild"]) and len(kurzfakten(fakten)) >= 3; g = "kein Freisteller/zu wenig Merkmale"
        elif v == "split":
            ok = bool(mat["lifestyle"]); g = "kein erlaubtes Lifestyle-Foto"
        elif v == "auswahl":
            ok = len(mat["farbbilder"]) >= 2; g = "weniger als 2 Farben mit eigenem Freisteller"
        elif v == "warum":
            ok = bool(mat["held"] and mat["held"]["frei"]) and len(kurzfakten(fakten)) >= 3; g = "zu wenig belegte Eigenschaften"
        elif v == "vergleich":
            ok = bool(fakten["statt"]) and bool(mat["held"] and mat["held"]["frei"]); g = "keine belegte statt/ohne-Aussage"
        elif v == "bewertung":
            bw = fakten["bewertungen"]
            ok = False
            g = (f"nur {bw['anzahl']} echte Bewertungen (Minimum {MIN_BEWERTUNGEN})" if bw["anzahl"] < MIN_BEWERTUNGEN
                 else "Vorlage noch nicht gebaut")
        elif v == "vorher_nachher":
            ok = False
            g = ("Vorlage noch nicht gebaut" if re.search(r"vorher|nachher", fakten["_korpus"])
                 else "keine belegte Vorher/Nachher-Aussage auf der Produktseite")
        else:
            ok, g = False, "unbekannt"
        if ok and len(gewaehlt) < MAX_VORLAGEN:
            gewaehlt.append(v)
        else:
            gruende[v] = g if not ok else "Höchstzahl erreicht"
    return gewaehlt, gruende


# ─────────────────────────────────────────── Texte ───────────────────────────────────────────
WINKEL = {
    "nutzen": "Nutzen-Headline (Holo-Formel «Verb X. Verb Y.» oder Produkt + 3 Wörter)",
    "callouts": "Merkmale auf einen Blick (Feature-Anzeige)",
    "split": "Stimmung/Identität (wer trägt/nutzt es, ohne Versprechen)",
    "auswahl": "Auswahl: Farben/Ausführungen, Preis",
    "warum": "Frage «Warum …?» + Gründe",
    "vergleich": "Vergleich «statt»: was entfällt dank des Produkts (nur belegt)",
}


def prompt_bauen(f, vorlagen):
    fakten_zeilen = "\n".join(f"- {x}" for x in (f["eigenschaften"] + [f"{k}: {w}" for k, w in f["details"].items()]))
    return f"""Du schreibst deutsche Werbetexte (Schweiz: kein ß, du-Form, kurz, ohne Floskeln) für statische Meta-Anzeigen
des Online-Shops LuxeStyle. Produkt: «{f['titel']}», Preis {f['preis_text']}{', Farben: ' + ', '.join(f['farben']) if f['farben'] else ''}.

NUR diese belegten Fakten verwenden (nichts dazuerfinden, keine Materialien, Masse, Zahlen oder Wirkungen ausser diesen):
{fakten_zeilen}
- Beschreibung: {f['beschreibung'][:900]}
- Shop: {'; '.join(MARKE_FAKTEN)}
{('- PFLICHT in jedem primaertext: «' + f['pflicht'] + '»') if f['pflicht'] else ''}

VERBOTEN: Heil-/Wirkversprechen (auch als Frage), «wasserdicht», «Swiss»/«Schweizer Uhr», Rabatte/%, Streichpreise,
Countdown/«nur heute», Bewertungen/Sterne, «Bestseller», Lieferzeit ausser «10–20 Werktage», Weihnachtsfristen,
Herstellernamen/Fremdmarken, Emojis.

Je Anzeige 5 VERSCHIEDENE Vorschläge (Holo-Hook-Formeln mischen: Imperativ-Doppel «Verb X. Verb Y.», kurze Frage,
Merkmal + Merkmal + Punkt, Produktwort + 2 Wörter). Regeln:
- headline 2–6 Wörter, nennt ein KONKRETES belegtes Merkmal oder einen Nutzen; nie nur «Details», «Lieferung», «Farbe wählen»,
  nie den vollen Produkttitel, keine leeren Adjektive (hochwertig, perfekt, premium, langlebig, robust, komfortabel).
- sub 4–9 Wörter, ein konkreter Fakt aus der Liste, der die Headline ergänzt (nicht wiederholt).
- primaertext höchstens 140 Zeichen, 1–2 Sätze, du-Form.
Gute Beispiele (anderes Produkt, Lederrucksack): headline «Leder. Laptopfach. Fertig.» sub «Echtes Rindleder, Fach für 15 Zoll»;
headline «Platz für den ganzen Tag?» sub «Drei Fächer und ein Laptopfach». Schlechte: «Details», «Erlebe Eleganz», «Herren-Rucksack aus Leder».
Anzeigen und Winkel:
{chr(10).join(f'- {v}: {WINKEL[v]}' for v in vorlagen)}

Antworte NUR mit JSON:
{{"anzeigen": {{{', '.join(f'"{v}": [5 × {{"headline":"","sub":"","primaertext":""}}]' for v in vorlagen)}}},
 "video_hook": "höchstens 22 Zeichen",
 "punkte": ["5 Gründe aus den Fakten, je 2–4 Wörter, konkret (z. B. «Laptopfach 15 Zoll»)"],
 "callouts": ["4 sichtbare Merkmale am Produkt, je 1–3 Wörter (z. B. «Rindleder», «Magnetverschluss»)"],
 "vergleich": {{"statt_titel": "1–2 Wörter (das Alte)", "statt": ["3 Punkte, je ≤ 3 Wörter"], "mit_titel": "1–2 Wörter",
               "mit": ["3 Punkte, je ≤ 4 Wörter"]}},
 "warum_titel": "Frage, höchstens 5 Wörter"}}"""


GROQ_MODELLE = [m for m in (os.environ.get("ADS_STUDIO_GROQ_MODELL") or "openai/gpt-oss-120b,openai/gpt-oss-20b").split(",") if m]


def groq_json(prompt):
    """Groq gratis (Modellkette wie groq_text.mjs). 429 → nächstes Modell; alles leer → Kontingent-Fehler (→ Ausweich)."""
    key = (os.environ.get("GROQ_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("GROQ_API_KEY fehlt")
    letzter = None
    for modell in GROQ_MODELLE:
        body = {"model": modell, "temperature": 0.8, "max_tokens": 2600, "reasoning_effort": "low",
                "response_format": {"type": "json_object"}, "messages": [{"role": "user", "content": prompt}]}
        for versuch in range(2):
            req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode(),
                                         headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                                  "User-Agent": "luxestyle-anzeigen-studio/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.loads(r.read().decode())
                return json.loads(d["choices"][0]["message"]["content"]), "groq:" + modell
            except urllib.error.HTTPError as e:
                letzter = e
                ra = e.headers.get("retry-after") if e.headers else None
                print(f"  Groq {modell}: HTTP {e.code} (retry-after {ra})", file=sys.stderr)
                # Minutengrenze (8000 Tokens/min im Gratis-Tarif) → einmal warten; Tagesgrenze → nächstes Modell
                if e.code == 429 and versuch == 0 and ra and float(ra) <= 70:
                    time.sleep(float(ra) + 1)
                    continue
                break
            except Exception as e:  # noqa: BLE001
                letzter = e
                print(f"  Groq {modell}: {str(e)[:100]}", file=sys.stderr)
                break
    raise RuntimeError(f"Groq ohne Antwort (Kontingent?): {letzter}")


def ki_texte(f, vorlagen):
    prompt = prompt_bauen(f, vorlagen)
    try:
        return groq_json(prompt)
    except Exception as e:  # noqa: BLE001
        import text_ki_ausweich as tka
        # Kimi bleibt aus: die Antwort ist ein langes JSON, Kimi ist nur für kurze Einzelausgaben erlaubt (CLAUDE.md 25.07.)
        out = tka.nach_primaer(prompt, e, wer="anzeigen_studio", ohne_gemini=False, kimi_guard=None)
        return out, "ausweich:" + str(getattr(tka, "LETZTES_MODELL", "?"))


def kurzfakten(f, max_w=6):
    """Kurze, belegte Bausteine aus Listenpunkten/Details («Automatikwerk: kein Batteriewechsel. …» → «Automatikwerk»,
    «kein Batteriewechsel»). Verneinte Lücken («nennt der Hersteller nicht») fliegen raus."""
    out = []
    intro = re.split(r"(?<=[.!])\s", f["beschreibung"].strip())[:2]
    klauseln = []
    for satz in intro:
        for k in re.split(r"\s[–-]\s|,\s|\sund\s", satz):
            k = re.sub(r"^(sie|er|es|der|die|das|dazu)\s+", "", k.strip(" ."), flags=re.I)
            if 2 <= len(k.split()) <= max_w:
                klauseln.append(k)
    for e in klauseln + f["eigenschaften"] + list(f["details"].values()):
        for teil in re.split(r":|\s[–-]\s|\.\s|;", e):
            t = re.sub(r"\s+", " ", re.sub(r"\([^)]*\)", "", teil)).strip(" .,")
            if (t and len(t.split()) <= max_w and not re.search(r"(?i)nennt|nicht|hersteller|liegt|dann|bleibt", t)
                    and re.search(r"[A-Za-zÄÖÜäöü]{4,}", t) and not re.match(r"\d", t) and t.count("(") == t.count(")")
                    and not re.search(r"\b\d+\s*(m|g|atm)\b", t)):
                t = t[0].upper() + t[1:]
                if t not in out:
                    out.append(t)
    titel = {w[:5] for w in re.findall(r"[a-zäöü]{5,}", f["titel"].lower())}
    generisch = {"metall", "stoff", "glas", "kunststoff", "edelstahl"}

    def wert(t):
        tl = t.lower()
        return (2 * any(w in tl for w in titel) + (1 if 2 <= len(t.split()) <= 4 else 0)
                - (2 if tl in generisch else 0) - (1 if any(t != o and t.lower() in o.lower() for o in out) else 0))
    return sorted(out, key=wert, reverse=True)


def statt_dinge(f):
    """Belegte «das entfällt»-Dinge aus statt/kein/ohne-Sätzen: «statt Einweg-Tücher», «keine Frischhaltefolie oder Handtücher»."""
    out = []
    for satz in f["statt"]:
        for m in re.finditer(r"(?:statt|keine?n?|ohne)\s+([A-ZÄÖÜ][\w-]+(?:\s+oder\s+[A-ZÄÖÜ][\w-]+)?)", satz):
            for t in re.split(r"\s+oder\s+", m.group(1)):
                if t not in out and not re.search(r"(?i)^(öl|oel)$", t):
                    out.append(t)
    return out[:3]


def formel_texte(f, vorlagen):
    """Feste Holo-Formeln aus den Fakten — Ersatz, wenn die Text-KI fehlt oder alles durchfällt."""
    kurz = f["kurzname"]
    kf = kurzfakten(f)
    zwei = [x for x in kf if len(x.split()) <= 3]
    n_f = len(f["farben"])
    basis = []
    zwei = [x for x in zwei if len(x.split()) <= 2]
    if len(zwei) >= 2:
        basis.append({"headline": f"{zwei[0]}. {zwei[1]}.", "sub": next((k for k in kf if k not in zwei[:2]), f["preis_text"])})
    if len(zwei) >= 4:
        basis.append({"headline": f"{zwei[2]}. {zwei[3]}.", "sub": kf[0]})
    if n_f > 1:
        basis.append({"headline": f"{n_f} Farben. {f['preis_text'][0].upper() + f['preis_text'][1:]}.", "sub": ", ".join(f["farben"][:4])})
    if len(kurz.split()) <= 5:
        basis.append({"headline": kurz, "sub": kf[0] if kf else f["preis_text"]})
    for x in kf[3:6]:
        basis.append({"headline": x, "sub": f["preis_text"]})
    for x in basis:
        x["primaertext"] = f"{kurz}: {x['sub']}."
    return {"anzeigen": {v: [dict(x) for x in (basis[j % max(1, len(basis)):] + basis[:j % max(1, len(basis))])]
                         for j, v in enumerate(vorlagen)}, "video_hook": None,
            "punkte": [x for x in kf if len(x.split()) <= 4][:4], "callouts": zwei[:3],
            "vergleich": {"statt_titel": "Statt", "statt": statt_dinge(f), "mit_titel": kurz.split()[0], "mit": zwei[:3]},
            "warum_titel": f"Warum {kurz.split()[0]}?"}


def texte_pruefen(f, roh, vorlagen):
    """Jede Zeile durch das Fakten-Tor. Rückgabe: geprüfte Texte + Protokoll aller Ablehnungen."""
    protokoll, out = [], {"anzeigen": {}}

    def pruefe(t, feld, mx=None):
        ok, gr = fakten_tor(t, f, feld, mx)
        protokoll.append({"feld": feld, "text": t, "ok": ok, "gruende": gr})
        return ok

    for v in vorlagen:
        gut = []
        for var in (roh.get("anzeigen", {}).get(v) or []):
            if not isinstance(var, dict):
                continue
            h, s = (var.get("headline") or "").strip(), (var.get("sub") or "").strip()
            pt = (var.get("primaertext") or "").strip()
            if f["pflicht"] and pt and norm(f["pflicht"]) not in norm(pt):
                pt = pt.rstrip(". ") + ". " + f["pflicht"] + "."
            pt_voll = (pt + " " + MARKE_ZEILE).strip()
            if v == "warum" and roh.get("warum_titel") and not h.endswith("?"):
                pass
            # Unterzeile darf leer sein (callouts/auswahl/warum/vergleich zeigen keine)
            if pruefe(h, f"{v}.headline", 7) and (not s or pruefe(s, f"{v}.sub", 12)) and pruefe(pt_voll, "primaertext"):
                gut.append({"headline": h, "sub": s, "primaertext": pt_voll})
        out["anzeigen"][v] = gut
    for feld, mx in (("punkte", 4), ("callouts", 3)):
        out[feld] = [p for p in (roh.get(feld) or []) if isinstance(p, str) and pruefe(p, feld, mx + 1)]
    vg = roh.get("vergleich") or {}
    out["vergleich"] = {
        "statt_titel": vg.get("statt_titel") if vg.get("statt_titel") and pruefe(vg["statt_titel"], "vergleich.statt_titel", 3) else "Statt",
        "mit_titel": vg.get("mit_titel") if vg.get("mit_titel") and pruefe(vg["mit_titel"], "vergleich.mit_titel", 3) else f["kurzname"].split()[0],
        "statt": [p for p in (vg.get("statt") or []) if isinstance(p, str) and pruefe(p, "vergleich.statt", 4)],
        "mit": [p for p in (vg.get("mit") or []) if isinstance(p, str) and pruefe(p, "vergleich.mit", 5)],
    }
    vh = (roh.get("video_hook") or "").strip()
    out["video_hook"] = vh if vh and len(vh) <= 24 and pruefe(vh, "video_hook", 5) else None
    wt = (roh.get("warum_titel") or "").strip()
    out["warum_titel"] = wt if wt and pruefe(wt, "warum_titel", 6) else None
    return out, protokoll


def texte_erzeugen(f, vorlagen, ohne_ki=False, vorschlag=None):
    quelle, protokoll_alle = "formel", []
    roh = None
    if vorschlag:
        # Holo «Prompt wählen/ändern»: Vorschläge von Hand (oder aus einer Sitzung) — laufen durch dasselbe Fakten-Tor
        roh, quelle = vorschlag, "vorschlag"
        ohne_ki = True
    elif not ohne_ki:
        try:
            roh, quelle = ki_texte(f, vorlagen)
        except Exception as e:  # noqa: BLE001
            print(f"  Text-KI aus ({str(e)[:120]}) → Formeln", file=sys.stderr)
    gepr, prot = texte_pruefen(f, roh or {}, vorlagen)
    protokoll_alle += prot
    # zweite Runde: was fehlt, mit den Ablehnungsgründen nachfordern (Holo «neu würfeln»)
    fehlt = [v for v in vorlagen if len(gepr["anzeigen"][v]) < 3]
    if roh and fehlt and not ohne_ki:
        abgelehnt = [p for p in prot if not p["ok"]][:25]
        nach = prompt_bauen(f, fehlt) + "\n\nDiese Vorschläge wurden ABGELEHNT (Grund), nicht wiederholen:\n" + \
            "\n".join(f"- «{p['text']}»: {', '.join(p['gruende'])}" for p in abgelehnt)
        try:
            roh2, q2 = groq_json(nach)
            g2, p2 = texte_pruefen(f, roh2, fehlt)
            protokoll_alle += p2
            for v in fehlt:
                gepr["anzeigen"][v] += [x for x in g2["anzeigen"][v] if x["headline"] not in {y["headline"] for y in gepr["anzeigen"][v]}]
            for k in ("punkte", "callouts"):
                if len(gepr[k]) < 3:
                    gepr[k] += [x for x in g2[k] if x not in gepr[k]]
            for k in ("statt", "mit"):
                if len(gepr["vergleich"][k]) < 3:
                    gepr["vergleich"][k] += [x for x in g2["vergleich"][k] if x not in gepr["vergleich"][k]]
            gepr["video_hook"] = gepr["video_hook"] or g2["video_hook"]
            gepr["warum_titel"] = gepr["warum_titel"] or g2["warum_titel"]
            quelle += "+" + q2
        except Exception as e:  # noqa: BLE001
            print(f"  zweite Runde aus ({str(e)[:100]})", file=sys.stderr)
    # Formel-Ersatz für Lücken
    fo, p3 = texte_pruefen(f, formel_texte(f, vorlagen), vorlagen)
    protokoll_alle += p3
    for v in vorlagen:
        while len(gepr["anzeigen"][v]) < 3 and fo["anzeigen"][v]:
            x = fo["anzeigen"][v].pop(0)
            if x["headline"] not in {y["headline"] for y in gepr["anzeigen"][v]}:
                x["quelle"] = "formel"
                gepr["anzeigen"][v].append(x)
        gepr["anzeigen"][v] = gepr["anzeigen"][v][:3]
    for k in ("punkte", "callouts"):
        if len(gepr[k]) < 3:
            gepr[k] += [x for x in fo[k] if x not in gepr[k]]
    for k in ("statt", "mit"):
        if len(gepr["vergleich"][k]) < 2:
            gepr["vergleich"][k] += [x for x in fo["vergleich"][k] if x not in gepr["vergleich"][k]]
    if not gepr["video_hook"]:
        kand = [x["headline"] for v in vorlagen for x in gepr["anzeigen"][v]] + gepr["callouts"] + [f["kurzname"]]
        gepr["video_hook"] = next((k for k in kand if len(k) <= 24), f["preis_text"])
    gepr["quelle"] = quelle
    return gepr, protokoll_alle


# ─────────────────────────────────────────── Video ───────────────────────────────────────────
ADS_VIDEO_BEDARF_S = 12.0


def musik_waehlen(saat="", titel="", **kw):
    """→ (stück, start) oder ("", 0.0). 21.12.2026 (Prüfer-Befund Suno/Mixkit): dieselbe Regel wie Reel-Motor und Bild-Reels über
    bild_reel_auswahl.musik_nebenweg — Warengruppen-Pool aus automation/music/_stimmung.json nach dem Produkttitel (ohne «ruht», ohne gesperrte),
    Stück + Fenster reichen ADS_VIDEO_BEDARF_S (das Kurzvideo dauert bis ~11,8 s: 1,2 s Einstieg + bis 8 s Dias + 2,6 s Schlusskarte; ads_reel.py
    schnitte die Tonspur sonst vor dem Bildende ab), am längsten nicht benutzt, nie dasselbe wie beim letzten Kurzvideo, dasselbe Produkt → dasselbe
    Stück (eigener Verlauf dropship/_musik_nebenwege.tsv). Vorher: jedes luxe-*-Stück per Zufall (Saat = Handle), auch «ruht»-Stücke, ohne
    eigenen Verlauf (gemessen 233 von 400 Ziehungen «ruht», 23 von 399 zweimal hintereinander), nie Suno/Mixkit."""
    import bild_reel_auswahl as bra   # automation/ steht seit dem Kopf im sys.path
    return bra.musik_nebenweg("anzeigen-studio", saat, titel=titel, bedarf=ADS_VIDEO_BEDARF_S, **kw)


def video_bauen(ordner, f, mat, texte, medien_ordner):
    if not os.path.exists(ADS_REEL):
        return {"fehler": "Reel-Pipeline fehlt"}
    farb = [m for _, m in mat["farbbilder"]] or [mat["held"]]
    intro = [m["pfad"] for m in (farb * 3)[:3]]
    dias = []
    for c in (texte["callouts"] or [])[:2]:
        dias.append({"bild": mat["held"]["pfad"], "z1": c, "dauer": 2.2})
    for name, m in mat["farbbilder"][:4]:
        dias.append({"bild": m["pfad"], "z1": f"{len(f['farben'])} Farben", "z2": name, "preis": f["preis_text"], "dauer": 0.9})
    if not mat["farbbilder"]:
        dias.append({"bild": mat["held"]["pfad"], "z1": f["kurzname"], "preis": f["preis_text"], "dauer": 2.0})
    zeilen = ([f["pflicht"]] if f["pflicht"] else []) + ["Gratisversand CH ab CHF 50", "Lieferung 10–20 Werktage",
                                                          "TWINT · Klarna · Karte", "!luxestyle.ch · Link in Bio"]
    musik, start = musik_waehlen(f["handle"], titel=f.get("titel") or f.get("kurzname") or "")
    if not musik:
        return {"fehler": f"keine Musik: kein Stück des Warengruppen-Pools reicht {ADS_VIDEO_BEDARF_S:.0f} s (automation/music/_stimmung.json)"}
    plan = {"out": os.path.join(ordner, "kurzvideo_9x16.mp4"), "musik": musik, "musik_start": start,
            "hook": texte["video_hook"][:24], "intro": intro, "dias": dias,
            "schluss": {"bild": mat["held"]["pfad"], "name": f["kurzname"], "preis": f["preis_text"], "zeilen": zeilen[:5]}}
    json.dump(plan, open(os.path.join(ordner, "video_plan.json"), "w"), ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, ADS_REEL, os.path.join(ordner, "video_plan.json")], capture_output=True, text=True,
                       env={**os.environ, "FREI_SKALA": "0.9"})
    if r.returncode:
        return {"fehler": r.stderr[-400:]}
    out = json.loads(r.stdout.strip().splitlines()[-1])
    out["musik"] = musik
    return out


def fremdmarken_tor(datei):
    r = subprocess.run([sys.executable, os.path.join(REPO, "automation", "reel", "fremdmarke.py"), datei, "--json"],
                       capture_output=True, text=True, timeout=300)
    urteil = {0: "sauber", 5: "FREMDMARKE", 2: "kein Urteil"}.get(r.returncode, f"exit {r.returncode}")
    return {"urteil": urteil, "ausgabe": (r.stdout or r.stderr)[-500:]}


def stills_video(bilder, ziel):
    """9:16-Stills als 1-s-Diashow, damit das Fremdmarken-Tor (arbeitet auf Video) auch die Standbilder sieht."""
    tmp = tempfile.mkdtemp(prefix="studio_stills_")
    for j, b in enumerate(bilder):
        Image.open(b).convert("RGB").resize((540, 960)).save(f"{tmp}/s{j:03d}.jpg", quality=88)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "1.6667", "-i", f"{tmp}/s%03d.jpg",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "10", ziel], check=True)
    subprocess.run(["rm", "-rf", tmp])


# ─────────────────────────────────────────── Kontaktbogen ───────────────────────────────────────────
def kontaktbogen(ordner, f, eintraege, video_frames, ziel):
    zh = 520
    spalten = ["1x1 A", "4x5 A", "9x16 A", "4x5 B", "4x5 C"]
    reihen = sorted({e["vorlage"] for e in eintraege}, key=VORLAGEN_REIHE.index)
    breiten = {"1x1": zh, "4x5": int(zh * 0.8), "9x16": int(zh * 9 / 16)}
    sw = [breiten[s.split()[0]] for s in spalten]
    W = sum(sw) + 20 * (len(sw) + 1) + 260
    H = 120 + len(reihen) * (zh + 60) + (zh + 80 if video_frames else 0)
    bg = Image.new("RGB", (W, H), (236, 236, 236))
    d = ImageDraw.Draw(bg)
    d.text((20, 24), f"Anzeigen-Studio · {f['titel']} · {f['preis_text']}", font=schrift(F_H, 40), fill=(20, 20, 20))
    d.text((20, 74), "Holo-Methode nachgebaut · Text per PIL · Fakten-Tor aktiv · nichts gepostet",
           font=schrift(F_M, 26), fill=(90, 90, 90))
    for r, v in enumerate(reihen):
        y = 120 + r * (zh + 60)
        d.text((20, y + 10), v, font=schrift(F_H, 32), fill=(20, 20, 20))
        d.text((20, y + 52), HOLO_MUSTER[v], font=schrift(F_M, 20), fill=(90, 90, 90))
        x = 260
        for s, w in zip(spalten, sw):
            fmt, var = s.split()
            e = next((e for e in eintraege if e["vorlage"] == v and e["format"] == fmt and e["variante"] == var), None)
            if e:
                im = Image.open(e["datei"]).convert("RGB").resize((w, zh))
                bg.paste(im, (x, y))
                d.text((x, y + zh + 6), f"{s}: {e['headline'][:34]}", font=schrift(F_M, 18), fill=(60, 60, 60))
            x += w + 20
    if video_frames:
        y = 120 + len(reihen) * (zh + 60)
        d.text((20, y + 10), "kurzvideo", font=schrift(F_H, 32), fill=(20, 20, 20))
        x = 260
        for fr in video_frames:
            im = Image.open(fr).convert("RGB"); im = im.resize((int(zh * im.width / im.height), zh))
            bg.paste(im, (x, y)); x += im.width + 20
    bg.save(ziel, quality=86)


def video_frames(mp4, ordner, zeiten=(0.2, 1.5, 4.0, 7.0, -1.0)):
    out = []
    dauer = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                 capture_output=True, text=True).stdout.strip() or 0)
    for j, t in enumerate(zeiten):
        t = dauer + t if t < 0 else t
        p = os.path.join(ordner, f"_vf{j}.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", p])
        if os.path.exists(p):
            out.append(p)
    return out


# ─────────────────────────────────────────── Hauptlauf ───────────────────────────────────────────
def lauf(handle, ohne_ki=False, ohne_video=False, wunsch=None, nur_render=False, texte_datei=None):
    ordner = os.path.join(AUSGABE, handle)
    os.makedirs(os.path.join(ordner, "ads"), exist_ok=True)
    ep = os.path.join(ordner, "einstellungen.json")
    einst = json.load(open(ep)) if os.path.exists(ep) else {}
    p = gql(Q_PRODUKT, {"h": handle})["productByHandle"]
    if not p:
        sys.exit(f"Handle {handle} nicht gefunden")
    if p["status"] != "ACTIVE":
        sys.exit(f"Produkt ist {p['status']} — keine Werbung für nicht aktive Ware")
    f = fakten_bauen(p, einst)
    medien_ordner = os.path.join(tempfile.gettempdir(), "anzeigen_studio", handle)
    medien = bilder_laden(f, einst, medien_ordner)
    mat = material_waehlen(f, medien, einst)
    vorlagen, uebersprungen = vorlagen_waehlen(f, mat, wunsch)
    if len(vorlagen) < 3 and not wunsch:
        print(f"⚠️ nur {len(vorlagen)} Vorlagen möglich: {uebersprungen}", file=sys.stderr)
    tp = os.path.join(ordner, "texte.json")
    if nur_render and os.path.exists(tp):
        alt = json.load(open(tp)); texte, prot = alt["texte"], alt["protokoll"]
    else:
        vs = json.load(open(texte_datei)) if texte_datei else None
        texte, prot = texte_erzeugen(f, vorlagen, ohne_ki, vs)
    th = THEMEN[einst.get("thema") or ("dunkel" if re.search(r"(?i)\buhr|uhren|schmuck|herren", " ".join(p["tags"])) else "hell")]
    held_rgba = freisteller_bild(mat["held"]) if mat["held"] and mat["held"]["frei"] else None
    vg = texte["vergleich"]
    bau = {"preis": f["preis_text"], "cta": "Jetzt ansehen", "pflicht": f["pflicht"], "held": held_rgba,
           "callout_bild": freisteller_bild(mat["callout_bild"]) if mat["callout_bild"] else None,
           "lifestyle": Image.open(mat["lifestyle"][0]["pfad"]).convert("RGB") if mat["lifestyle"] else None,
           "farbbilder": [(n, freisteller_bild(m)) for n, m in mat["farbbilder"]],
           "punkte": texte["punkte"][:4], "callouts": texte["callouts"][:3],
           "callout_punkte": einst.get("callout_punkte"),
           "vergleich": {"statt_titel": vg["statt_titel"], "mit_titel": vg["mit_titel"], "statt": vg["statt"][:3], "mit": vg["mit"][:3]}}
    eintraege = []
    for v in vorlagen:
        varianten = texte["anzeigen"][v]
        for vi, k in enumerate(varianten[:3]):
            name = "ABC"[vi]
            k = dict(k)
            if v == "warum" and texte.get("warum_titel") and vi == 0:
                k["headline"] = texte["warum_titel"]
            b = dict(bau)
            if v == "auswahl":
                b["cta"] = "Farbe wählen"
                if f["preis_min"] == f["preis_max"]:
                    b["preis"] = f"je CHF {f['preis_min']:.2f}"
            for fmt in (FORMATE if vi == 0 else ["4x5"]):
                img = VORLAGEN[v](fmt, th, k, b)
                datei = os.path.join(ordner, "ads", f"{v}_{fmt}_{name}.jpg")
                img.convert("RGB").save(datei, quality=92)
                eintraege.append({"vorlage": v, "format": fmt, "variante": name, "datei": datei,
                                  "headline": k["headline"], "sub": k["sub"], "primaertext": k["primaertext"]})
    ergebnis = {"handle": handle, "titel": f["titel"], "preis": f["preis_text"], "thema": "dunkel" if th is THEMEN["dunkel"] else "hell",
                "vorlagen": vorlagen, "uebersprungen": uebersprungen, "textquelle": texte.get("quelle"),
                "anzeigen": [{k: (os.path.relpath(w, REPO) if k == "datei" else w) for k, w in e.items()} for e in eintraege],
                "abgelehnt": [x for x in prot if not x["ok"]]}
    vf = []
    if not ohne_video:
        vid = video_bauen(ordner, f, mat, texte, medien_ordner)
        ergebnis["video"] = vid
        if vid.get("out"):
            vf = video_frames(vid["out"], ordner)
            ergebnis["fremdmarke_video"] = fremdmarken_tor(vid["out"])
    stills = [e["datei"] for e in eintraege if e["format"] == "9x16"]
    if stills:
        sv = os.path.join(tempfile.gettempdir(), f"studio_stills_{handle}.mp4")
        stills_video(stills, sv)
        ergebnis["fremdmarke_stills"] = fremdmarken_tor(sv)
    kontaktbogen(ordner, f, eintraege, vf, os.path.join(ordner, "kontaktbogen.jpg"))
    for x in vf:
        os.remove(x)
    fk = {k: w for k, w in f.items() if not k.startswith("_") and k not in ("medien", "beschreibung")}
    json.dump(fk, open(os.path.join(ordner, "fakten.json"), "w"), ensure_ascii=False, indent=1)
    json.dump({"texte": texte, "protokoll": prot}, open(tp, "w"), ensure_ascii=False, indent=1)
    json.dump(ergebnis, open(os.path.join(ordner, "ergebnis.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"ordner": os.path.relpath(ordner, REPO), "vorlagen": vorlagen, "uebersprungen": uebersprungen,
                      "bilder": len(eintraege), "abgelehnt": len(ergebnis["abgelehnt"]), "textquelle": texte.get("quelle"),
                      "video": ergebnis.get("video", {}).get("out"), "fremdmarke_video": ergebnis.get("fremdmarke_video", {}).get("urteil"),
                      "fremdmarke_stills": ergebnis.get("fremdmarke_stills", {}).get("urteil")}, ensure_ascii=False))
    return ergebnis


# ─────────────────────────────────────────── Selbsttest ───────────────────────────────────────────
def selbsttest():
    uhr_html = ("<p>Herren-Automatikuhr mit Gliederarmband aus Edelstahl – sie läuft ohne Batterie und zieht sich beim Tragen "
                "selbst auf. Dazu Datumsfenster und gehärtetes Mineralglas, in vier Farben.</p><ul>"
                "<li><strong>Uhrglas:</strong> Mineralglas (gehärtet)</li><li><strong>Uhrwerk:</strong> Automatik (mechanisch)</li>"
                "<li><strong>Wasserdichtigkeit:</strong> 30 m (nur spritzwassergeschützt, nicht zum Schwimmen)</li></ul>"
                "<ul><li>Automatikwerk: kein Batteriewechsel</li><li>Datumsfenster bei 3 Uhr</li></ul>"
                "<p>🛡️ Sorglos shoppen: Schweizer Shop</p><p>Das könnte dir auch gefallen: Bestseller</p>")
    riz_html = ("<p>Der wiederverwendbare Rizinusöl-Wickel: Stoffeinlage mit Rizinusöl beträufeln, um Bauch oder Nacken legen "
                "und mit Knöpfen, Klett oder Gummiband fixieren. Du brauchst keine Frischhaltefolie.</p>"
                "<ul><li>Wiederverwendbar statt Einweg-Tücher</li><li>Bauchwickel 24 × 48 cm</li></ul>"
                "<p>Rizinusöl ist nicht enthalten.</p>")

    def p(titel, h, farben, preise, rev=0):
        return {"handle": "t", "title": titel, "status": "ACTIVE", "descriptionHtml": h,
                "options": [{"name": "Farbe", "values": farben}],
                "variants": {"nodes": [{"title": fa, "price": pr, "selectedOptions": [{"name": "Farbe", "value": fa}], "image": None}
                                       for fa, pr in zip(farben, preise)]},
                "media": {"nodes": []},
                "metafields": {"nodes": [{"namespace": "judgeme", "key": "review_widget_data",
                                          "value": json.dumps({"number_of_reviews": rev, "average_rating": "4.8"})}]}}
    uhr = fakten_bauen(p("Herren-Uhr mit Automatikwerk", uhr_html, ["Goldweiss", "Goldschwarz", "Goldblau", "Silberweiss"],
                         ["43.90"] * 4), {"marken_verboten": ["dianpai"]})
    riz = fakten_bauen(p("Rizinusöl-Wickel wiederverwendbar · Bauch & Nacken", riz_html, ["Khaki", "Rosa"], ["16.90", "22.90"]), {})
    faelle = [  # (fakten, text, feld, max_woerter, soll_ok, beschreibung)
        (uhr, "Saphirglas, das nie kratzt", "headline", 7, False, "erfundene Eigenschaft (Saphirglas)"),
        (uhr, "Keramik-Lünette in Gold", "headline", 7, False, "erfundene Eigenschaft (Keramik)"),
        (uhr, "Wasserdicht bis 30 m", "headline", 7, False, "«wasserdicht» trotz Wasserdichtigkeit-Zeile"),
        (uhr, "Swiss Made Automatik", "headline", 7, False, "Swiss"),
        (uhr, "Schweizer Uhr für dich", "headline", 7, False, "Schweizer Uhr"),
        (uhr, "5 Farben zur Wahl", "headline", 7, False, "falsche Zahl"),
        (uhr, "Nur heute −30 %", "headline", 7, False, "Rabatt/Countdown"),
        (uhr, "4,8 ★ aus 120 Bewertungen", "sub", 12, False, "Sterne ohne Bewertungen"),
        (uhr, "Bestseller unter den Uhren", "headline", 7, False, "Bestseller (stand nur im Querverweis)"),
        (uhr, "Dianpai Automatik in Gold", "headline", 7, False, "Herstellername"),
        (uhr, "Lieferung in 3 Tagen", "sub", 12, False, "falsche Lieferzeit"),
        (uhr, "Ohne Batterie. Mit Stil.", "headline", 7, True, "belegt (ohne Batterie)"),
        (uhr, "Automatikwerk mit Datumsfenster", "headline", 7, True, "belegt"),
        (uhr, "Gehärtetes Mineralglas, Edelstahlarmband", "sub", 12, True, "belegt (Kompositum)"),
        (uhr, "Vier Farben. Je CHF 43.90.", "headline", 7, True, "belegte Zahl + Preis"),
        (uhr, "Gratisversand CH ab CHF 50 · Lieferung 10–20 Werktage", "sub", 12, True, "Marken-Fakten"),
        (uhr, "30 m Schutz", "sub", 12, False, "Wassertiefe ohne «spritzwassergeschützt»"),
        (uhr, "Elegant am Handgelenk", "headline", 7, True, "Stimmungswort (keine Behauptung)"),
        (uhr, "Langlebig und robust", "headline", 7, False, "unbelegte Eigenschaft"),
        (uhr, "Gratisversand ab CHF 40", "sub", 12, False, "falsche Schwelle"),
        (uhr, "Die schönste Automatikuhr für jeden Tag und jede Gelegenheit", "headline", 7, False, "Headline > 7 Wörter"),
        (riz, "Entgiftet über Nacht", "headline", 7, False, "Heilversprechen"),
        (riz, "Für besseren Schlaf?", "headline", 7, False, "Heilversprechen als Frage"),
        (riz, "Aus Bio-Baumwolle", "sub", 12, False, "erfundenes Material"),
        (riz, "Wiederverwendbar statt Einweg-Tücher", "headline", 7, True, "belegt"),
        (riz, "Klett, Knöpfe oder Gummiband", "sub", 12, True, "belegt"),
        (riz, "Ab CHF 16.90. Rizinusöl nicht enthalten.", "sub", 12, True, "Preis + Pflichthinweis"),
        (riz, "Bauch oder Nacken. Fertig.", "headline", 7, True, "belegt"),
        (riz, "Wickel für Bauch und Nacken", "primaertext", None, False, "Primärtext ohne Pflichthinweis"),
        (riz, "Wickel 30 × 60 cm", "sub", 12, False, "falsches Mass"),
    ]
    fehler = 0
    for fk, t, feld, mx, soll, was in faelle:
        ok, gr = fakten_tor(t, fk, feld, mx)
        gut = ok == soll
        fehler += not gut
        print(f"{'✓' if gut else '✗'} {'angenommen' if ok else 'abgelehnt '} «{t}» — {was}{'' if ok else ' → ' + '; '.join(gr)}")
    # Gegenprobe Vorlagen-Tor: Social Proof nur mit echten Bewertungen
    mat = {"held": {"frei": True}, "callout_bild": None, "lifestyle": [], "farbbilder": []}
    _, ueb = vorlagen_waehlen(uhr, mat, ["bewertung", "vorher_nachher"])
    gut = "echte Bewertungen" in ueb.get("bewertung", "") and "Vorher/Nachher" in ueb.get("vorher_nachher", "")
    fehler += not gut
    print(f"{'✓' if gut else '✗'} Vorlagen-Tor: bewertung → «{ueb.get('bewertung')}», vorher_nachher → «{ueb.get('vorher_nachher')}»")
    print(f"\nSELBSTTEST: {len(faelle) + 1 - fehler}/{len(faelle) + 1} richtig")
    return 1 if fehler else 0


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("handle", nargs="?")
    a.add_argument("--selbsttest", action="store_true")
    a.add_argument("--ohne-ki", action="store_true")
    a.add_argument("--ohne-video", action="store_true")
    a.add_argument("--nur-render", action="store_true", help="Texte aus texte.json wiederverwenden (kein KI-Aufruf)")
    a.add_argument("--vorlagen")
    a.add_argument("--texte", help="Text-Vorschläge (JSON wie die KI-Antwort) statt KI; laufen durch das Fakten-Tor")
    x = a.parse_args()
    if x.selbsttest:
        return selbsttest()
    if not x.handle:
        a.error("Handle fehlt")
    lauf(x.handle, x.ohne_ki, x.ohne_video, x.vorlagen.split(",") if x.vorlagen else None, x.nur_render, x.texte)
    return 0


if __name__ == "__main__":
    sys.exit(main())
