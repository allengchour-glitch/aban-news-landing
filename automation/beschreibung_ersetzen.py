#!/usr/bin/env python3
"""beschreibung_ersetzen.py — nur den freien Verkaufstext einer Produktbeschreibung ersetzen, Shop-Bausteine byte-gleich lassen (22.12.2026).

ANLASS: 483 Titel wurden berichtigt (dropship/einwort-titel-2212), rund 280 Beschreibungen nennen noch die alte, teils falsche Ware.

  python3 automation/beschreibung_ersetzen.py --schreiben DATEI            # Trockenlauf mit allen Toren
      DATEI = JSONL, je Zeile {"id","frei_alt_sha","frei_neu"[,"seo_text"][,"beleg"]}
  SCHARF=1 [LAUFZEIT=55] [MAX=n] python3 automation/beschreibung_ersetzen.py --schreiben DATEI   # stoppt nach LAUFZEIT s, nochmal starten = weiter
  [SCHARF=1] python3 automation/beschreibung_ersetzen.py --zurueck [--nur ID,ID]
  python3 automation/beschreibung_ersetzen.py --zerlegen ID                # nur lesen: frei/fest und Prüfsumme live
  python3 automation/beschreibung_ersetzen.py --selbsttest | --mutation    # hermetisch, ohne Netz

FREI = Absätze, Listen, Überschriften des Verkaufstexts. FEST = alles andere: HTML-Kommentare (ls-var-v1, ls-text-v2, ls-xsell-v1 …), jedes <div>
(Sorglos-Block, ls-produktdetails, ls-feed-details, gmc-details, ls-fakten, Ratgeber-Hinweis), Tabellen, Wasserschutz- und Sicherheitsabsatz,
«Das könnte dir auch gefallen», «Warum bei LuxeStyle kaufen?», Fortura-«Details». Der neue Text steht dort, wo der freie Text beginnt.

TORE je Zeile (Verstoss = Zeile wird nicht geschrieben): Live-Text = Prüfsumme · ACTIVE, kein POD · erlaubtes HTML ohne Attribute · altes falsches Wort ·
ss · Floskeln · Heil-/Schutz-/Zulassungsversprechen · Marke als Ware · Preis/Code/Lieferant/Englisch/Sie-Form · Zahl (mit Einheit) und Material nur mit
Beleg aus CJ-Datenblatt, Optionen, Faktenblock oder geprüftem Titel (der ALTE Freitext belegt nichts) · Lieferumfang nur mit Packliste ·
250–1200 sichtbare Zeichen · Bausteine byte-gleich. "beleg" (Bildbeleg) gilt nur für die Zielgruppe, nie für Zahl, Material oder Wasserschutz.
SEO: nur mit "seo_text"; Titel und Beschreibung gehen immer zusammen raus, der SEO-Titel unverändert. Produkttitel und Handle werden nie gesendet.
"""
import collections, csv, fcntl, hashlib, html, json, os, re, subprocess, sys, tempfile, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
from einwort_titel import (FLOSKEL, HEIL, WASSER, WASSER_BELEG, UHR, PREIS, CODE, GRUPPEN, MATERIAL, POD, norm, zahlen, quellen_text, lies_jsonl, jetzt)
ORDNER = os.path.join(REPO, "dropship", "beschreibung-altname-2212")
EINWORT = os.path.join(REPO, "dropship", "einwort-titel-2212")

# ---------------------------------------------------------------- Zerlegen
LEER = {"br", "img", "hr", "input"}
RX_STUECK = re.compile(r"<!--.*?-->|</?([a-zA-Z][a-zA-Z0-9]*)[^>]*>|[^<]+|<", re.S)
FREI_TAGS = {"p", "ul", "ol", "h2", "h3", "h4"}
FEST_KOPF = re.compile(r"^(?:Warum bei LuxeStyle|Technische Daten|Produktdetails|Details$|Sicherheitshinweis|Masstabelle|Grössentabelle)", re.I)
FEST_ABSATZ = re.compile(r"^(?:🛍️|🛡️|📖|Wasserschutz:|Gratis-Versand)")
# Marken, deren nächste n Blöcke zum Baustein gehören
MARKE_DANACH = {"lx-wasser": 1, "ls-gefahr": 2, "ls-xsell": 1}


def sichtbar(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<!--.*?-->|<[^>]+>", " ", h or "", flags=re.S))).strip()


def oben(h):
    """→ [(start, ende, tag oder Kommentar)] der obersten Ebene; ValueError bei kaputter Verschachtelung oder losem Text."""
    out, st = [], []
    for m in RX_STUECK.finditer(h):
        t = m.group(0)
        if t.startswith("<!--"):
            if not st:
                out.append((m.start(), m.end(), t))
        elif m.group(1):
            n = m.group(1).lower()
            if t.startswith("</"):
                if not st or st[-1][0] != n:
                    raise ValueError(f"Verschachtelung </{n}>")
                s = st.pop()
                if not st:
                    out.append((s[1], m.end(), n))
            elif n in LEER or t.endswith("/>"):
                if not st:
                    out.append((m.start(), m.end(), n))
            else:
                st.append((n, m.start()))
        elif not st and t.strip():
            raise ValueError("loser Text")
    if st:
        raise ValueError(f"offenes <{st[0][0]}>")
    return out


def zerlege(h):
    """→ [("frei"|"fest", text)], lückenlos: "".join(text) == h. Leerraum am Rand gehört zum Baustein."""
    art, danach, unter_kopf = [], 0, False
    for a, b, k in oben(h):
        tx = sichtbar(h[a:b])
        if k.startswith("<!--"):
            danach = next((n for m, n in MARKE_DANACH.items() if m in k), 0)
            unter_kopf = False
            fest = True
        elif danach:
            danach -= 1
            fest = True
        elif k in ("h2", "h3", "h4"):
            unter_kopf = fest = bool(FEST_KOPF.match(tx))
        elif k not in FREI_TAGS:
            unter_kopf, fest = False, True
        else:
            fest = unter_kopf or bool(FEST_ABSATZ.match(tx)) or "<a " in h[a:b]
        art.append((a, b, fest))
    teile, pos, i = [], 0, 0
    while i < len(art):
        if art[i][2]:
            i += 1; continue
        j = i
        while j + 1 < len(art) and not art[j + 1][2]:
            j += 1
        if art[i][0] > pos:
            teile.append(("fest", h[pos:art[i][0]]))
        teile.append(("frei", h[art[i][0]:art[j][1]]))
        pos, i = art[j][1], j + 1
    if pos < len(h):
        teile.append(("fest", h[pos:]))
    return teile


def frei_von(h):
    return "\n".join(t for a, t in zerlege(h) if a == "frei")


def fest_von(h):
    return "".join(t for a, t in zerlege(h) if a == "fest")


def sha(t):
    return hashlib.sha256((t or "").encode("utf-8")).hexdigest()[:16]


def norm_html(h):
    """Shopify setzt um li/ul/strong eigene Zeilenumbrüche — Vergleich ohne Leerraum an Tag-Grenzen und ohne Entity-Schreibweise."""
    return re.sub(r"\s*(<[^>]+>)\s*", r"\1", html.unescape(re.sub(r"\s+", " ", h or ""))).strip()


def einsetzen(h, neu):
    """Neuer Text an die Stelle des ersten freien Stücks, weitere freie Stücke entfallen."""
    out, da = [], False
    for a, t in zerlege(h):
        if a == "fest":
            out.append(t)
        elif not da:
            out.append(neu); da = True
    return "".join(out) if da else None


# ---------------------------------------------------------------- Tore
FLOSKEL2 = re.compile(r"sorgt? für|sorgen für|\bjede[nr]? Anlass|alle Gelegenheiten|optimal|unverzichtbar|treue[rn]? Begleiter|\bBegleiter\b|Blickfang|innovativ|langlebig|raffiniert|"
                      r"das gewisse Etwas|besonderes Etwas|verleih(?:t|en)|rundet .{0,30}\bab\b|\bStatement\b|höchste[rnsm]?\b|erstklassig|\bQualität\b|erlebe\b|entdecke\b|geniesse\b|Traum", re.I)
VERSPRECHEN = re.compile(r"\bschütz(?:t|en|end)|\bSchutz (?:vor|gegen|für)|Schutzwirkung|\bUV-?Schutz|\bLSF\b|zertifi|geprüft|\bTÜV\b|\bCE\b|\bEN ?\d{2,}|\bNorm\b|zugelassen|Zulassung|desinfi|steril|antibakt|"
                         r"antimikrob|keimfrei|\bKeime|Bakterien|\bViren\b|\bMilben (?:ab|töt)|abtöt|hypoallergen|allergi|kollagen|(?-i:\bFalten\b)(?! (?:legen|werfen))|aufhell|verjüng|haarwuchs|narben|"
                         r"Verspannung|Muskelkater|Unfall|unzerbrechlich|\bsicherer? (?:Schlaf|Fahrt)|garantier|kindersicher|ungiftig|schadstoff|lebensmittelecht|BPA|nachhaltig|umweltfreundlich|\bbio\b", re.I)
VERSPR_BELEG = {"geprüft": None}
LIEFERANT = re.compile(r"\bCJ\b|dropship|lieferant|alibaba|aliexpress|\btemu\b|\bshein\b|\bfabrik|\bfactory", re.I)
ENGLISCH = re.compile(r"\b(?:the|with|for|and|of|this|your|color|size|genuine|leather|women|men|as shown|piece|pcs)\b", re.I)
SIE = re.compile(r"(?<=[a-zäöüß,] )(?:Sie|Ihnen|Ihr|Ihre[mnrs]?)\b")
LIEFER_SATZ = re.compile(r"lieferumfang|mitgeliefert|geliefert|enthalten|inklusive|\binkl\.|liegt? (?:\w+ )?bei\b|liegen (?:\w+ )?bei\b|\bim Set\b|gehör(?:t|en) (?:auch )?(?:dazu|zum Set)|\bdabei\b", re.I)
LIEFER_NEIN = re.compile(r"\bnicht\b|\bkein|\bohne\b", re.I)
TEIL = {r"adapter|netzteil|ladeger(?:ä|ae)t": r"adapter|charger|power supply|netzteil|ladeger", r"akku|batterie": r"batter|akku|mah", r"power ?bank": r"power ?bank|mobile power", r"(?:lade|usb-?)?kabel": r"cable|kabel|usb line|data line|charging line",
        r"füllung|gefüllt": r"fill|core|insert|füll|cotton pad", r"fernbedienung": r"remote|fernbedien", r"zubehör": r"accessor|zubehör", r"schrauben|montagematerial": r"screw|schraub", r"tasche|beutel|\betui": r"bag|pouch|case|tasche|beutel|etui",
        r"anleitung": r"manual|instruction|anleitung"}
TEIL = [(re.compile(a, re.I), re.compile(b, re.I)) for a, b in TEIL.items()]
KUNSTLEDER = re.compile(r"\b(?:pu|faux|artificial|synthetic|imitation|vegan|microfiber|eco)[- ]*leather(?:ette)?|leatherette|leather(?:[- ]like| look| texture| pattern)|kunstleder|\bpu[- ]?leder|leder(?:optik|look|imitat)|imitat\w*leder|cement leather", re.I)
ZAHLWORT = re.compile(r"\b(?:zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf)(?:er|teilig\w*|fach\w*|stufig\w*)?\b", re.I)
# «kleinen» enthält «leinen», «insgesamt» «samt», «wollen» «woll» — keine Stoffangaben
KEIN_STOFF = re.compile(r"\b(?:ins)?gesamt\w*|mitsamt|(?-i:\bsamt\b)|\b(?:k|al)leine\w*|\bwoll(?:en|te\w*)\b|\bTon[- ]in[- ]Ton\b", re.I)
ERLAUBT = {"p", "ul", "li", "strong", "br", "h2", "h3", "h4"}

EINHEIT = {}
for _d, _u in {"laenge": {"mm": .1, "cm": 1, "centimeter": 1, "zentimeter": 1, "dm": 10, "m": 100, "meter": 100, "metre": 100, "km": 1e5, "zoll": 2.54, "inch": 2.54, "inches": 2.54, '"': 2.54, "″": 2.54},
               "masse": {"mg": .001, "g": 1, "gram": 1, "grams": 1, "gramm": 1, "kg": 1000, "kilogramm": 1000},
               "volumen": {"ml": 1, "cl": 10, "l": 1000, "liter": 1000, "litre": 1000, "litres": 1000, "liters": 1000},
               "spannung": {"v": 1, "volt": 1}, "leistung": {"w": 1, "watt": 1, "kw": 1000}, "ladung": {"mah": 1, "ah": 1000, "ma": 1}, "frequenz": {"hz": 1, "khz": 1000},
               "zeit": {"s": 1 / 60, "sekunden": 1 / 60, "seconds": 1 / 60, "min": 1, "minuten": 1, "minutes": 1, "minute": 1, "h": 60, "std": 60, "stunden": 60, "stunde": 60, "hours": 60, "hour": 60},
               "temperatur": {"°c": 1, "℃": 1, "grad": 1, "°": 1}, "licht": {"lm": 1, "lumen": 1}, "prozent": {"%": 1, "prozent": 1}, "schall": {"db": 1},
               "alter": {"jahre": 1, "jahren": 1, "years": 1}, "stueck": {"stück": 1, "stk": 1, "pcs": 1, "pc": 1, "pieces": 1, "teile": 1, "teilig": 1}}.items():
    for _k, _f in _u.items():
        EINHEIT[_k] = (_d, _f)
RX_ZAHL = re.compile(r"(?<![\d])(\d+(?:[.,]\d+)?)(?![.,]?\d)(?:[\s\u00a0-]*(" + "|".join(sorted(map(re.escape, EINHEIT), key=len, reverse=True)) + r")(?![a-zäöüß]))?", re.I)
KETTE = re.compile(r"^\s*(?:cm|mm)?\s*(?:[x×*/–~,-]|bis|to|und|and|oder|or)\s*(?:ca\.\s*)?$", re.I)


def mengen(t):
    """→ [(wert, dimension|None, faktor)]. In Ketten «30 × 20 cm» erben die vorderen Zahlen die Einheit der letzten."""
    t = re.sub(r"(?<=\d)['’](?=\d{3})", "", t or "").replace("½", ".5")
    fund = [[m.start(1), m.end(), float(m.group(1).replace(",", ".")), EINHEIT.get((m.group(2) or "").lower())] for m in RX_ZAHL.finditer(t)]
    for i in range(len(fund) - 2, -1, -1):
        if not fund[i][3] and fund[i + 1][3] and KETTE.match(t[fund[i][1]:fund[i + 1][0]]):  # MUT kette
            fund[i][3] = fund[i + 1][3]
    return [(w, e[0] if e else None, e[1] if e else 1) for _, _, w, e in fund]


def zahl_fehlt(neu, quellen, extra=()):
    """Zahlen aus neu ohne Beleg. Mit Einheit: gleiche Grösse (umgerechnet) oder dieselbe Zahl ohne Einheit; ohne Einheit: dieselbe Zahl irgendwo."""
    q = mengen(quellen) + [(float(x), None, 1) for x in extra]
    fehlt = []
    for w, d, f in mengen(neu):
        if d and any((d2 == d and abs(w * f - w2 * f2) <= 0.011 * abs(w2 * f2)) or (d2 is None and w == w2) for w2, d2, f2 in q):  # MUT einheit
            continue
        if not d and any(w == w2 for w2, _, _ in q):
            continue
        fehlt.append(f"{w:g}" + (f" ({d})" if d else ""))
    return fehlt


def html_fehler(neu):
    f = []
    try:
        blocks = oben(neu)
    except ValueError as e:
        return [f"HTML: {e}"]
    for m in re.finditer(r"<!--|<(/?)([a-zA-Z][a-zA-Z0-9]*)([^>]*)>|<", neu):
        if not m.group(2) or m.group(2).lower() not in ERLAUBT:  # MUT tags
            f.append(f"HTML nicht erlaubt «{m.group(0)[:20]}»")
        elif m.group(3).strip(" /"):  # MUT attribute
            f.append(f"Attribut «{m.group(0)[:30]}»")
    if any(k not in ("p", "ul", "h2", "h3", "h4") for _, _, k in blocks) or not blocks or blocks[0][2] != "p":  # MUT aufbau
        f.append("Aufbau: oben nur p/ul/h2–h4, zuerst ein Absatz")
    if blocks and blocks[-1][2] in ("h2", "h3", "h4"):  # MUT endkopf
        f.append("Überschrift ohne Inhalt am Ende")
    for u in re.findall(r"<ul>(.*?)</ul>", neu, re.S):
        if re.sub(r"<li>.*?</li>", "", u, flags=re.S).strip() or "<li>" not in u:  # MUT liste
            f.append("in ul nur li")
    if re.search(r"<(p|li|h[234]|strong)>\s*</\1>", neu):  # MUT leer
        f.append("leeres Element")
    if re.search(r"&(?!(?:[a-zA-Z]+|#\d+);)", neu):  # MUT entity
        f.append("& nicht als &amp;")
    return f


def altwort_rx(w):
    """Altes Wort samt Beugung und Bindestrich-Schreibung («Hunde-Bademantel» = «Hundebademantel»), auch mit ä/ae."""
    k = r"-?".join({"ä": "(?:ä|ae)", "ö": "(?:ö|oe)", "ü": "(?:ü|ue)"}.get(c, re.escape(c)) for c in w.lower().replace("ae", "ä").replace("oe", "ö").replace("ue", "ü")) if " " not in w else re.escape(w)
    return re.compile(r"(?<![\wäöüß])" + k + r"(?:e|en|n|s|es|er|ern)?(?![\wäöüß])", re.I)


def satz_fehler(tx, titel, quellen, beleg, alte_woerter):
    """Tore, die für den Text UND die SEO-Beschreibung gelten. Ein Wort, das im geprüften Titel steht, ist erlaubt."""
    from heilversprechen_wache import MUSTER
    from marke_als_ware import marke_als_ware
    f, tl = [], titel.lower()
    for w in alte_woerter:
        if w and not altwort_rx(w).search(titel) and altwort_rx(w).search(tx):  # MUT altwort
            f.append(f"altes Wort «{w}»")
    if "ß" in tx or "ẞ" in tx:  # MUT ss
        f.append("ß")
    rein = re.sub(r"\babnehm(?:bar\w*|en)\b", " ", tx, flags=re.I)
    for name, rx in (("Floskel", FLOSKEL), ("Floskel", FLOSKEL2), ("Heilaussage", HEIL), ("Heilaussage", MUSTER), ("Versprechen", VERSPRECHEN), ("Preis/Werbung", PREIS), ("Code", CODE), ("Lieferant", LIEFERANT), ("Englisch", ENGLISCH), ("Sie-Form", SIE)):  # MUT woerter
        for m in rx.finditer(rein):
            if m.group(0).lower() not in tl:  # MUT titelwort
                f.append(f"{name} «{m.group(0)}»"); break
    if re.search(r"luxe ?style", tx, re.I):  # MUT shopname
        f.append("Shopname")
    marke = next((x for x in map(marke_als_ware, re.split(r"(?<=[.!?])\s+", tx)) if x and x.lower() not in tl), "")
    if marke:  # MUT marke
        f.append(f"Marke «{marke}»")
    m = WASSER.search(tx)
    if m and (UHR.search(titel) or not WASSER_BELEG.search(quellen)):  # MUT wasser
        f.append(f"Wasserschutz ohne Beleg «{m.group(0)}»")
    opt = re.findall(r"⟦(\d+)⟧", quellen)
    q = re.sub(r"⟦\d+⟧", " ", quellen)
    fehlt = zahl_fehlt(tx, q, opt)
    if fehlt:  # MUT zahl
        f.append("Zahl ohne Beleg " + ", ".join(fehlt))
    ohne_ges = KEIN_STOFF.sub(" ", tx)  # MUT kein_stoff
    if re.search(r"hund|welpe|katze|haustier|pferd", titel, re.I):
        ohne_ges = re.sub(r"\b(?:hunde)?leinen?\b", " ", ohne_ges, flags=re.I)  # MUT leine
    for rx, b in MATERIAL:
        m = rx.search(ohne_ges)
        if m and not b.search(q):  # MUT material
            f.append(f"Material ohne Beleg «{m.group(0)}»")
        elif m and m.group(0).lower() == "leder" and not re.search(r"leder|leather|cowhide", KUNSTLEDER.sub(" ", q), re.I):  # MUT kunstleder
            f.append("«Leder», belegt ist nur Kunstleder")
    for rx, b in GRUPPEN:
        m = rx.search(tx)
        if m and not b.search(q) and len((beleg or "").strip()) < 8:  # MUT gruppe
            f.append(f"Zielgruppe ohne Beleg «{m.group(0)}»")
    for s in re.split(r"(?<=[.!?])\s+", tx):
        if LIEFER_SATZ.search(s) and not LIEFER_NEIN.search(s):
            for rx, b in TEIL:
                m = rx.search(s)
                if m and not b.search(q):  # MUT lieferumfang
                    f.append(f"Lieferumfang ohne Beleg «{m.group(0)}»")
    return f


def text_fehler(neu, titel, quellen, beleg="", alte_woerter=()):
    f = html_fehler(neu)
    tx = sichtbar(neu)
    if not 250 <= len(tx) <= 1200:  # MUT laenge
        f.append(f"Länge {len(tx)}")
    return f + satz_fehler(tx, titel, quellen, beleg, alte_woerter)


SEO_ENDE = re.compile(r"(?:\s*[–-])?\s*bei LuxeStyle(?: Schweiz| CH)?(?: – Schweizer Online-Shop)?\.?|Gratis-Versand ab CHF 50(?: nach Rabatt)?[,.]?(?: 30 Tage Rückgabe\.?)?|30 Tage Rückgabe\.?")


def seo_fehler(st, titel, quellen, beleg="", alte_woerter=()):
    f = []
    if not 60 <= len(st) <= 155 or st != re.sub(r"\s+", " ", st).strip() or "<" in st:  # MUT seo_form
        f.append(f"SEO-Länge/Zeichen {len(st)}")
    return f + ["SEO: " + x for x in satz_fehler(SEO_ENDE.sub(" ", st), titel, quellen, beleg, alte_woerter)]


def hinweise(neu, quellen):
    """Kein Tor, nur zum Nachsehen: Zahlwörter ohne Zahl in den Quellen."""
    werte = {"zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12}
    z = zahlen(quellen) | {str(v) for v, w in enumerate("two three four five six seven eight nine ten eleven twelve".split(), 2) if re.search(rf"\b{w}\b", quellen, re.I)}
    return sorted({m.group(0) for m in ZAHLWORT.finditer(sichtbar(neu)) for k, v in werte.items() if m.group(0).lower().startswith(k) and str(v) not in z})


def quellen(p, d):
    """Belege: Datenblatt, Optionen, Faktenblöcke und geprüfter Titel — NICHT der alte Freitext. ⟦n⟧ = Anzahl Werte je Option."""
    fakt = " ".join(t for a, t in zerlege(p["descriptionHtml"]) if a == "fest")  # MUT quelle_frei
    return p["title"] + " \n " + quellen_text({"descriptionHtml": fakt, "options": p.get("options")}, d) + " ".join(f" ⟦{len(o['values'])}⟧" for o in p.get("options") or [])


# ---------------------------------------------------------------- Shopify
LESEN = "query BeschrLesen($i:ID!){product(id:$i){id handle title status tags descriptionHtml seo{title description} options{name values}}}"
SCHREIB = "mutation BeschrSchreib($p:ProductUpdateInput!){productUpdate(product:$p){product{id} userErrors{message}}}"


def schreibe_shop(gql, pid, h, seo):
    e = {"id": pid, "descriptionHtml": h}
    if seo:
        e["seo"] = {"title": seo["title"], "description": seo["description"]}  # MUT seo_beide
    r = gql(SCHREIB, {"p": e})["productUpdate"]
    return str(r["userErrors"])[:150] if r.get("userErrors") else ""


def fest_gleich(a, b):
    """Bausteine byte-gleich; nur Leerraum an der Nahtstelle zum freien Text darf Shopify setzen."""
    x, y = ([t.strip() for k, t in zerlege(h) if k == "fest" and t.strip()] for h in (a, b))
    return "".join(x) == "".join(y)


def ruecklesen(gql, pid, vor, h, seo):
    """→ (Fehlertext, Live-HTML)"""
    p = gql(LESEN, {"i": pid})["product"] or {}
    f, live = [], p.get("descriptionHtml") or ""
    if p.get("title") != vor["title"] or p.get("handle") != vor["handle"]:  # MUT rueck_titel
        f.append("TITEL/HANDLE")
    if norm_html(live) != norm_html(h):  # MUT rueck_text
        f.append("Text")
    try:
        if not fest_gleich(live, h):  # MUT rueck_fest
            f.append("BAUSTEIN")
    except ValueError as e:
        f.append(f"HTML {e}")
    s, soll = p.get("seo") or {}, seo or {k: (vor["seo"] or {}).get(k) or "" for k in ("title", "description")}
    if (s.get("title") or "") != soll["title"] and not (not s.get("title") and soll["title"] == vor["title"]):  # MUT rueck_seo
        f.append("SEO-Titel")
    if (s.get("description") or "") != soll["description"]:  # MUT rueck_seotext
        f.append("SEO-Text")
    return ("Rücklesen ungleich: " + ", ".join(f) if f else ""), live


def protokoll(ordner, name, z):
    with open(os.path.join(ordner, name), "a", encoding="utf-8") as fh:
        fh.write(z + "\n"); fh.flush(); os.fsync(fh.fileno())


def gid(x):
    x = str(x or "")
    return x if x.startswith("gid://") else "gid://shopify/Product/" + x


def schreiben(zeilen, gql, daten, alt, ordner, scharf, laufzeit=1e9, maxn=10**9, leise=False):
    """daten = {id: daten.jsonl-Zeile}, alt = {id: [alte Wörter]}. → Zähler {status: n}."""
    sag = (lambda *a: None) if leise else (lambda *a: print(*a, flush=True))
    t0, z = time.time(), collections.Counter()
    unser = {g["id"]: g for g in lies_jsonl(os.path.join(ordner, "geschrieben.jsonl")) if g.get("art") == "neu"}   # letzte eigene Fassung

    def zaehl(s, pid, titel="", grund=""):
        z[s] += 1
        if s not in ("schon", "ok"):
            sag(f"  {'·' if s == 'trocken' else '⛔'} {s} [{pid.split('/')[-1]}] {titel[:60]} {grund}")
    for k in zeilen:
        if z["ok"] + z["fehler"] >= maxn or time.time() - t0 > laufzeit:
            z["rest"] += 1; continue
        pid, neu, seo_text = gid(k.get("id")), (k.get("frei_neu") or "").strip(), k.get("seo_text")
        if not neu or not k.get("frei_alt_sha"):
            zaehl("zeile-unbrauchbar", pid); continue
        if pid in unser and unser[pid]["frei_neu"] == neu and unser[pid].get("seo_text") == seo_text:  # MUT fortsetzen
            zaehl("schon", pid); continue
        p = gql(LESEN, {"i": pid})["product"]
        if not p or p["status"] != "ACTIVE":  # MUT aktiv
            zaehl("nicht-aktiv", pid); continue
        if any(POD.match(t) for t in p["tags"]):  # MUT pod
            zaehl("pod", pid, p["title"]); continue
        try:
            live_sha = sha(frei_von(p["descriptionHtml"]))
        except ValueError as e:
            zaehl("live-html-kaputt", pid, p["title"], str(e)); continue
        if live_sha != k["frei_alt_sha"] and live_sha != (unser.get(pid) or {}).get("frei_live_sha"):  # MUT pruefsumme
            zaehl("live-text-anders", pid, p["title"], live_sha); continue
        q = quellen(p, daten.get(pid))
        f = text_fehler(neu, p["title"], q, k.get("beleg"), alt.get(pid, ()))
        seo = None
        if seo_text is not None:
            seo = {"title": (p["seo"] or {}).get("title") or "", "description": seo_text}
            f += seo_fehler(seo_text, p["title"], q, k.get("beleg"), alt.get(pid, ()))
        if f:  # MUT regeln
            zaehl("regel", pid, p["title"], "; ".join(f)); continue
        h = einsetzen(p["descriptionHtml"], neu)
        if h is None or fest_von(h) != fest_von(p["descriptionHtml"]) or frei_von(h) != neu:  # MUT bausteine
            zaehl("bausteine", pid, p["title"], "kein freier Teil oder der neue Text sieht wie ein Baustein aus"); continue
        if not scharf:  # MUT trocken
            hw = hinweise(neu, q)
            zaehl("trocken", pid, p["title"], f"{len(sichtbar(neu))} Zeichen" + (f" · nachsehen: Zahlwort {', '.join(hw)}" if hw else "")); continue
        protokoll(ordner, "vorher.jsonl", json.dumps({"zeit": jetzt(), "id": pid, "html": p["descriptionHtml"], "seo": p["seo"], "titel": p["title"], "erster": pid not in unser}, ensure_ascii=False))  # MUT sicherung
        live = ""
        try:
            fehl = schreibe_shop(gql, pid, h, seo)
            if not fehl:
                fehl, live = ruecklesen(gql, pid, p, h, seo)
        except (RuntimeError, OSError) as e:
            fehl = str(e)[:150]
        if live and not fehl:
            unser[pid] = {"art": "neu", "zeit": jetzt(), "id": pid, "frei_neu": neu, "seo_text": seo_text, "frei_live_sha": sha(frei_von(live)), "live_sha": sha(live)}
            protokoll(ordner, "geschrieben.jsonl", json.dumps(unser[pid], ensure_ascii=False))
        protokoll(ordner, "ledger.tsv", "\t".join([jetzt(), pid, p["title"], "FEHLER " + fehl if fehl else "ok", "seo" if seo else ""]))
        zaehl("fehler" if fehl else "ok", pid, p["title"], fehl)
        if "BAUSTEIN" in fehl or "HANDLE" in fehl or z["fehler"] >= 5:  # MUT abbruch
            sag("ABBRUCH: Baustein/Handle verändert oder 5 Fehler"); break
    return dict(z)


def zurueck(gql, ordner, scharf, nur=None, leise=False, laufzeit=1e9):
    """Ursprünglicher Text (+ SEO, falls wir sie schrieben), nur wo der freie Live-Text noch unserer ist. Inzwischen geänderte Bausteine bleiben."""
    t0, z, erste, unser = time.time(), collections.Counter(), {}, {}
    for s in lies_jsonl(os.path.join(ordner, "vorher.jsonl")):
        if s.get("erster"):
            erste[s["id"]] = s
    for g in lies_jsonl(os.path.join(ordner, "geschrieben.jsonl")):
        unser[g["id"]] = g
        if g.get("seo_text") is not None:
            unser[g["id"]]["seo_je"] = True
    for pid, g in unser.items():
        if g["art"] != "neu" or (nur and pid.split("/")[-1] not in nur and pid not in nur):  # MUT nur
            continue
        if time.time() - t0 > laufzeit:
            z["rest"] += 1; continue
        s, p = erste.get(pid), gql(LESEN, {"i": pid})["product"]
        if not s or not p or sha(frei_von(p["descriptionHtml"])) != g["frei_live_sha"]:  # MUT zurueck_live
            z["übersprungen"] += 1; continue
        if sha(p["descriptionHtml"]) == g["live_sha"] or sum(a == "frei" for a, _ in zerlege(s["html"])) != 1:
            h = s["html"] if sha(p["descriptionHtml"]) == g["live_sha"] else None
        else:
            h = einsetzen(p["descriptionHtml"], frei_von(s["html"]))  # MUT zurueck_baustein
        if h is None:
            z["übersprungen"] += 1; continue
        seo = None
        if g.get("seo_text") is not None and (p["seo"] or {}).get("description") == g["seo_text"]:  # MUT zurueck_seo
            seo = {"title": (p["seo"] or {}).get("title") or "", "description": (s["seo"] or {}).get("description") or ""}
        if not scharf:  # MUT zurueck_trocken
            z["trocken"] += 1; continue
        try:
            fehl = schreibe_shop(gql, pid, h, seo) or ruecklesen(gql, pid, p, h, seo)[0]
        except (RuntimeError, OSError) as e:
            fehl = str(e)[:150]
        if not fehl:
            protokoll(ordner, "geschrieben.jsonl", json.dumps({"art": "zurueck", "zeit": jetzt(), "id": pid}))
        protokoll(ordner, "ledger.tsv", "\t".join([jetzt(), pid, p["title"], "FEHLER " + fehl if fehl else "zurueck", "seo" if seo else ""]))
        z["fehler" if fehl else "zurück"] += 1
        if fehl and not leise:
            print("  ⛔", pid, fehl)
    return dict(z)


def alte_woerter():
    """{id: [alte Titelwörter]} aus der Fundliste und dem Titel-Ledger; Wörter, die der Titel noch trägt, sperrt das Tor nicht."""
    out = collections.defaultdict(list)
    p = os.path.join(EINWORT, "beschreibung_altes_wort.tsv")
    if os.path.exists(p):
        for r in list(csv.reader(open(p, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))[1:]:
            out[gid(r[0])].append(r[1])
    p = os.path.join(EINWORT, "ledger.tsv")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            s = l.rstrip("\n").split("\t")
            if len(s) > 4 and s[4] == "ok" and " " not in s[2] and s[2] not in out[gid(s[1])]:
                out[gid(s[1])].append(s[2])
    return out


# ---------------------------------------------------------------- Selbsttest
class Attrappe:
    """Shop im Speicher; verlangt vor dem Schreiben eine Sicherung, leert fehlende SEO-Felder und bricht li-Zeilen um wie Shopify."""
    def __init__(self, ordner, kaputt=None):
        self.o, self.kaputt, self.schreibt, self.ohne_sicherung, self.p, self.gesendet = ordner, kaputt, 0, 0, {}, []

    def __call__(self, q, v):
        if "BeschrLesen" in q:
            return {"product": json.loads(json.dumps(self.p.get(v["i"])))}
        self.schreibt += 1
        e = v["p"]; p = self.p[e["id"]]; self.gesendet.append(e)
        s = os.path.join(self.o, "vorher.jsonl")
        if not os.path.exists(s) or e["id"] not in open(s, encoding="utf-8").read():
            self.ohne_sicherung += 1
        h = e["descriptionHtml"].replace("<li><strong>", "<li>\n<strong>")
        if self.kaputt == "text": h = h.replace("Henkel", "Griff")
        if self.kaputt == "fest": h = h.replace("Sorglos", "Sorglos ")
        if self.kaputt == "titel": p["title"] += "x"
        if self.kaputt == "handle": p["handle"] = "neu"
        p["descriptionHtml"] = h
        if "seo" in e:
            p["seo"] = {"title": e["seo"].get("title") or None, "description": e["seo"].get("description") or None}
        if self.kaputt == "seo": p["seo"]["title"] = "Falsch"
        if self.kaputt == "seotext": p["seo"]["description"] = "Falsch"
        return {"productUpdate": {"product": {}, "userErrors": []}}


SORG = '\n<div style="background:#f7faf7;">\n<strong>🛡️ Sorglos shoppen:</strong> ✅ Geprüfte Angaben · 30 Tage Rückgabe &amp; Klarna.</div>'
XSELL = '<!-- ls-xsell-v1 --><p><strong>🛍️ Das könnte dir auch gefallen:</strong> <a href="/collections/x">X</a></p>'
FAKT = '\n<div class="ls-produktdetails">\n<!--ls-feed-details--><h4>Produktdetails</h4>\n<ul><li>\n<strong>Gewicht:</strong> ca. 450 g</li></ul>\n</div>'
FREI_ALT = "<p>Die Glitzerbox ist aus Seide und wiegt 7 kg.</p><h3>Das zeichnet es aus</h3><ul>\n<li>Hochwertig</li>\n</ul>"
FREI_NEU = ("<p>Die Schultertasche hat einen Henkel und eine Klappe. Das Aussenmaterial ist Leder, die Tasche misst 30 × 20 × 8 cm. Du trägst sie über der Schulter oder am Unterarm.</p>"
            "<h3>Auf einen Blick</h3><ul><li><strong>Breite:</strong> 30 cm</li><li>Gewicht rund 450 g</li><li>Zur Wahl stehen 3 Farben</li><li>Die Klappe schliesst mit einem Magneten, innen liegt ein Fach.</li></ul>")
TITEL = "Schultertasche für Damen aus Leder mit Klappe"
DATEN = {"cj": {"name": "Shoulder Bag", "text": "Material: genuine leather Size: 300x200x80mm Packing list: bag*1", "varianten": ["Black"], "material": ["Leather"]}}


def selbsttest():
    n, rot = [0], [0]

    def ok(name, x):
        n[0] += 1
        if not x:
            rot[0] += 1; print("✗", name)
    H = "<!-- ls-var-v1 -->" + FREI_ALT + FAKT + SORG + XSELL
    # Zerlegen
    ok("lückenlos", "".join(t for _, t in zerlege(H)) == H); ok("frei erkannt", frei_von(H) == FREI_ALT); ok("fest erkannt", fest_von(H) == H.replace(FREI_ALT, ""))
    for name, h, frei in [("Wasserabsatz", "<p>a</p><!-- lx-wasser-1612 --><p>Schutz 3 ATM</p><ul><li>b</li></ul>", "<p>a</p>\n<ul><li>b</li></ul>"), ("Sicherheitshinweis", "<p>a</p><!-- ls-gefahr-v1 --><h3>Achtung</h3><p>UV</p>" + SORG, "<p>a</p>"),
                          ("Fortura-Details", "<p>a</p><h4>Details</h4><ul><li>gold</li></ul><h4>Warum bei LuxeStyle kaufen?</h4><ul><li>x</li></ul>", "<p>a</p>"), ("Tabelle", "<p>a</p><table><tr><td>1</td></tr></table>", "<p>a</p>"),
                          ("text-v2", "<!-- ls-text-v2 --><p>a</p><h4>Material</h4><p>b</p><!-- /ls-text-v2 -->" + SORG, "<p>a</p><h4>Material</h4><p>b</p>"), ("Werbezeile am Ende", "<p>a</p>" + SORG + "\n<p>Gratis-Versand in der Schweiz</p>", "<p>a</p>"),
                          ("Kopf nach festem Kopf wieder frei", "<h4>Technische Daten</h4><p>1</p><h3>Pflege</h3><p>2</p>", "<h3>Pflege</h3><p>2</p>"), ("Absatz mit Link", "<p>a</p><p><a href='/x'>x</a></p>", "<p>a</p>")]:
        ok("Zerlegen: " + name, frei_von(h) == frei and "".join(t for _, t in zerlege(h)) == h)
    for h in ("<p>a", "<p>a</div>", "los <p>a</p>"):
        try: zerlege(h); ok("kaputtes HTML " + h, False)
        except ValueError: ok("kaputtes HTML", True)
    ok("Einsetzen, zwei Stücke", einsetzen("<p>a</p><!-- lx-wasser-1612 --><p>W</p><ul><li>b</li></ul>" + SORG, "<p>N</p>") == "<p>N</p><!-- lx-wasser-1612 --><p>W</p>" + SORG)
    # Zahlen
    Q = "Size: 300x200x80mm, 5V, 2.2W, 12 inch, 1200mAh, weight 0.45kg, 1.5-2 hours"
    for t in ("30 × 20 × 8 cm", "5 V", "2,2 Watt", "1'200 mAh", "450 g", "300 mm", "1,5 bis 2 Stunden", "12 Zoll", "30,5 cm"): ok("belegt " + t, not zahl_fehlt(t, Q))
    for t in ("5 kg", "31 cm", "30 × 25 cm", "7 kg", "12 V", "1200 g", "2 Stück"): ok("unbelegt " + t, zahl_fehlt(t, Q))
    # Tore
    P = {"title": TITEL, "descriptionHtml": H, "options": [{"name": "Farbe", "values": ["Schwarz", "Rot", "Blau"]}]}
    q = quellen(P, DATEN); T = lambda neu, titel=TITEL, qq=q, b="", a=("Glitzerbox",): text_fehler(neu, titel, qq, b, a)
    ok("guter Text " + str(T(FREI_NEU)), not T(FREI_NEU)); ok("alter Freitext belegt nichts", "Seide" not in q and "7 kg" not in q); ok("Faktenblock belegt", "450 g" in q)
    ok("Sorglos-Block belegt nichts", "30 Tage" not in q)
    plus = lambda s: FREI_NEU.replace("</p><h3>", " " + s + "</p><h3>", 1)
    for name, s, stich in [("altes Wort", "Die Glitzerbox glänzt.", "altes Wort"), ("altes Wort gebeugt", "Passend zu Glitzer-Boxen.", "altes Wort") if 0 else ("altes Wort mit Bindestrich", "Eine Glitzer-Box.", "altes Wort"), ("ß", "Sie ist weiß.", "ß"),
                           ("Floskel", "Eine elegante Tasche.", "Floskel «elegant»"), ("Floskel 2", "Der Riemen sorgt für Halt.", "Floskel «sorgt für»"), ("Heil", "Sie lindert Druck.", "Heilaussage «lindert»"), ("Heil Muster", "Bei Migräne geeignet.", "Heilaussage «Migräne»"),
                           ("Versprechen", "Sie schützt den Inhalt.", "Versprechen"), ("Desinfektion", "Das Licht desinfiziert.", "Versprechen"), ("Preis", "Nur CHF 20.", "Preis"), ("Code", "Modell JM-101.", "Code"), ("Lieferant", "Laut Lieferant so.", "Lieferant"),
                           ("Englisch", "Farbe as shown.", "Englisch"), ("Sie-Form", "Damit tragen Sie alles.", "Sie-Form"), ("Shopname", "Von LuxeStyle.", "Shopname"), ("Marke", "Eine Disney Tasche.", "Marke"), ("Wasser", "Die Tasche ist wasserdicht.", "Wasserschutz"),
                           ("Zahl", "Der Riemen ist 120 cm lang.", "Zahl ohne Beleg"), ("Zahl aus altem Text", "Sie wiegt 7 kg.", "Zahl ohne Beleg"), ("Material", "Das Futter ist aus Seide.", "Material ohne Beleg"), ("Gruppe", "Auch für Kinder.", "Zielgruppe"),
                           ("Lieferumfang", "Ein Adapter wird mitgeliefert.", "Lieferumfang"), ("Lieferumfang Akku", "Im Lieferumfang ist ein Akku.", "Lieferumfang")]:
        ok("Tor " + name, any(x.startswith(stich) for x in T(plus(s))))
    ok("Gruppe mit Bildbeleg", not T(plus("Auch für Kinder."), b="Bild: Kind trägt sie")); ok("Zahl trotz Bildbeleg", T(plus("120 cm lang."), b="Bild: klar erkennbar"))
    ok("Lieferumfang verneint", not T(plus("Ein Adapter ist nicht im Lieferumfang angegeben."))); ok("abnehmbar ist keine Heilaussage", not T(plus("Der Riemen ist abnehmbar.")))
    ok("insgesamt ist kein Samt", not T(plus("Sie wirkt insgesamt schmal."))); ok("kleinen ist kein Leinen", not T(plus("Mit einem kleinen Fach."))); ok("Leinen ist Leinen", T(plus("Das Futter ist aus Leinen.")))
    ok("Hundeleinen sind kein Leinen", not T(plus("Daran passen Leinen."), titel=TITEL + " für Hunde")); ok("Samt gross bleibt Material", T(plus("Aussen Samt.")))
    ok("falten ist kein Versprechen, Falten schon", not T(plus("Du kannst sie falten.")) and T(plus("Sie glättet Falten."))); ok("Zahlwort englisch belegt", not hinweise("<p>Mit drei Stufen.</p>", "three levels"))
    ok("Titelwort erlaubt", not T(plus("Eine elegante Form."), titel=TITEL + ", elegant")); ok("altes Wort im Titel erlaubt", not T(plus("Eine Glitzerbox."), titel="Glitzerbox als Schultertasche für Damen"))
    ok("nur Kunstleder belegt", any("Kunstleder" in x for x in text_fehler(FREI_NEU, "Schultertasche für Damen", q.replace(TITEL, "").replace("genuine leather", "PU leather").replace('"Leather"', ""), "", ())))
    ok("Uhr nie wasserdicht", any("Wasser" in x for x in T(plus("Sie ist wasserdicht."), titel="Damenuhr aus Leder", qq=q + " waterproof")))
    ok("Farbanzahl aus Optionen", not zahl_fehlt("3 Farben", "", ["3"])); ok("Hinweis Zahlwort", hinweise("<p>Mit neun Fächern.</p>", "x") == ["neun"])
    for name, h in {"div": FREI_NEU + "<div>x</div>", "Attribut": FREI_NEU.replace("<p>", '<p class="x">', 1), "Kommentar": FREI_NEU + "<!-- x -->", "em innen": FREI_NEU + "<p>Sie ist <em>rot</em>.</p>", "Link innen": FREI_NEU + "<p><a>rot</a></p>", "offen": FREI_NEU + "<p>x", "Liste": FREI_NEU.replace("</ul>", "x</ul>"), "leer": FREI_NEU + "<p></p>", "Kopf am Ende": FREI_NEU + "<h3>Pflege</h3>",
                    "&": FREI_NEU.replace("Henkel und", "Henkel &"), "Liste zuerst": "<ul><li>x</li></ul>" + FREI_NEU, "strong oben": FREI_NEU + "<strong>x</strong>", "zu kurz": "<p>Kurz.</p>", "zu lang": FREI_NEU + "<p>" + "Du trägst sie gern. " * 60 + "</p>"}.items():
        ok("HTML/Länge: " + name, T(h))
    ok("SEO gut", not seo_fehler("Schultertasche aus Leder mit Klappe, 30 × 20 × 8 cm – bei LuxeStyle Schweiz. Gratis-Versand ab CHF 50, 30 Tage Rückgabe.", TITEL, q)); ok("SEO kurz", seo_fehler("Tasche", TITEL, q)); ok("SEO altes Wort", seo_fehler("Diese Glitzerbox ist aus Leder und hat eine Klappe, du trägst sie über der Schulter.", TITEL, q, "", ("Glitzerbox",)))

    def lauf(neu=FREI_NEU, scharf=True, kaputt=None, vor=None, zeile=None, anzahl=1, alt=None, daten=DATEN, h=H):
        o = tempfile.mkdtemp(prefix="beschr_"); s = Attrappe(o, kaputt); zl = []
        for k in range(1, anzahl + 1):
            i = f"gid://shopify/Product/{k}"
            s.p[i] = {**json.loads(json.dumps(P)), "id": i, "handle": f"h{k}", "status": "ACTIVE", "tags": [], "seo": {"title": "SEO-Titel", "description": "Alt"}, "descriptionHtml": h}
            zl.append({"id": i, "frei_alt_sha": sha(frei_von(h)), "frei_neu": neu, **(zeile or {})})
        i = "gid://shopify/Product/1"
        if vor: vor(s.p[i])
        z = schreiben(zl, s, {j: daten for j in s.p}, alt or {i: ["Glitzerbox"]}, o, scharf, leise=True)
        return s, z, o, i, zl
    s, z, o, i, zl = lauf()
    ok("Schreiben " + str(z), z == {"ok": 1} and fest_von(s.p[i]["descriptionHtml"]).strip() == fest_von(H).strip() and "Henkel" in s.p[i]["descriptionHtml"] and "Glitzerbox" not in s.p[i]["descriptionHtml"])
    ok("Sicherung vorher", s.ohne_sicherung == 0); ok("SEO nicht gesendet", "seo" not in s.gesendet[0] and s.p[i]["seo"]["description"] == "Alt"); ok("Titel/Handle nie gesendet", not {"title", "handle"} & set(s.gesendet[0]))
    ok("Ledger", os.path.exists(os.path.join(o, "ledger.tsv")) and "\tok\t" in open(os.path.join(o, "ledger.tsv")).read())
    d = {i: DATEN}; v = s.schreibt; ok("zweiter Lauf: schon", schreiben(zl, s, d, {}, o, True, leise=True) == {"schon": 1} and s.schreibt == v)
    zweit = [{**zl[0], "frei_neu": FREI_NEU.replace("eine Klappe", "eine breite Klappe")}]; ok("Nachbesserung unseres Textes", schreiben(zweit, s, d, {}, o, True, leise=True) == {"ok": 1})
    v = s.schreibt; ok("zurück trocken", zurueck(s, o, False, leise=True) == {"trocken": 1} and s.schreibt == v); ok("zurück --nur fremd", zurueck(s, o, True, {"99"}, True) == {} and s.schreibt == v)
    merk = json.loads(json.dumps(s.p[i])); ok("zurück auf den Urtext", zurueck(s, o, True, leise=True) == {"zurück": 1} and s.p[i]["descriptionHtml"] == H)
    s, z, o, i, zl = lauf(zeile={"seo_text": "Schultertasche aus Leder mit Klappe und Henkel – bei LuxeStyle Schweiz. 30 Tage Rückgabe."})
    ok("SEO beide Felder", z == {"ok": 1} and s.p[i]["seo"]["title"] == "SEO-Titel" and s.p[i]["seo"]["description"].startswith("Schultertasche"))
    s.p[i]["descriptionHtml"] = s.p[i]["descriptionHtml"].replace("ca. 450 g", "ca. 460 g"); r = zurueck(s, o, True, leise=True)
    ok("zurück lässt neuen Baustein", r == {"zurück": 1} and "460 g" in s.p[i]["descriptionHtml"] and FREI_ALT in s.p[i]["descriptionHtml"]); ok("zurück SEO", s.p[i]["seo"] == {"title": "SEO-Titel", "description": "Alt"})
    s, z, o, i, zl = lauf(zeile={"seo_text": "Schultertasche aus Leder mit Klappe und Henkel – bei LuxeStyle Schweiz. 30 Tage Rückgabe."}); s.p[i]["seo"]["description"] = "von Hand"; zurueck(s, o, True, leise=True); ok("zurück lässt fremde SEO", s.p[i]["seo"]["description"] == "von Hand")
    s, z, o, i, zl = lauf(); s.p[i]["descriptionHtml"] = s.p[i]["descriptionHtml"].replace("Henkel", "Bügel"); ok("zurück nur bei unserem Text", zurueck(s, o, True, leise=True) == {"übersprungen": 1})
    for name, soll, kw in [("Prüfsumme", "live-text-anders", {"zeile": {"frei_alt_sha": "x"}}), ("Entwurf", "nicht-aktiv", {"vor": lambda p: p.update(status="DRAFT")}), ("POD", "pod", {"vor": lambda p: p.update(tags=["printful"])}), ("Regel", "regel", {"neu": plus("Eine elegante Tasche.")}),
                           ("SEO-Regel", "regel", {"zeile": {"seo_text": "kurz"}}), ("Baustein-Fälschung", "bausteine", {"neu": FREI_NEU + "<h4>Technische Daten</h4><p>Leder.</p>"}), ("trocken", "trocken", {"scharf": False}), ("ohne freien Teil", "bausteine", {"h": (FAKT + SORG).strip()})]:
        s, z, o, i, zl = lauf(**kw); ok(name + " " + str(z), z == {soll: 1} and s.schreibt == 0)
    for k in ("text", "fest", "titel", "handle", "seo", "seotext"):
        s, z, o, i, zl = lauf(kaputt=k); ok("Rücklesen findet " + k, z == {"fehler": 1})
    s, z, o, i, zl = lauf(kaputt="text", anzahl=8); ok("Abbruch nach 5 Fehlern", z == {"fehler": 5}); s, z, o, i, zl = lauf(kaputt="fest", anzahl=3); ok("Abbruch bei verändertem Baustein", z == {"fehler": 1})
    x = "<p>a</p>" + SORG; ok("fest_gleich", fest_gleich(x, x.replace("<p>a</p>", "<p>b</p>\n")) and not fest_gleich(x, x.replace("Klarna", "Klarna ")))
    print(f"Selbsttest beschreibung_ersetzen: {n[0] - rot[0]}/{n[0]} ok")
    return 1 if rot[0] else 0


MUTATIONEN = [("kette", "if not fund", "if False and not fund"), ("einheit", "d2 == d and ", ""), ("tags", ' or m.group(2).lower() not in ERLAUBT', ""), ("attribute", "elif m.group(3)", "elif False and m.group(3)"), ("aufbau", 'any(k not in ("p", "ul", "h2", "h3", "h4") for _, _, k in blocks)', "False"),
              ("aufbau", ' or blocks[0][2] != "p"', ""), ("endkopf", "if blocks and", "if False and"), ("liste", "if re.sub", "if False and re.sub"), ("leer", "if re.search", "if False and re.search"), ("entity", "if re.search", "if False and re.search"),
              ("altwort", "if w and", "if False and"), ("altwort", "not altwort_rx(w).search(titel) and ", ""), ("ss", '"ß" in tx or "ẞ" in tx', "False")] + \
             [("woerter", f'("{a}", {b}){c}', "") for a, b, c in (("Floskel", "FLOSKEL", ", "), ("Floskel", "FLOSKEL2", ", "), ("Heilaussage", "HEIL", ", "), ("Heilaussage", "MUSTER", ", "), ("Versprechen", "VERSPRECHEN", ", "), ("Preis/Werbung", "PREIS", ", "), ("Code", "CODE", ", "), ("Lieferant", "LIEFERANT", ", "), ("Englisch", "ENGLISCH", ", "))] + [
              ("woerter", ', ("Sie-Form", SIE)', ""), ("titelwort", "m.group(0).lower() not in tl", "True"), ("shopname", "if re.search", "if False and re.search"), ("marke", "if marke:", "if False:"), ("wasser", "UHR.search(titel) or ", ""), ("wasser", "not WASSER_BELEG.search(quellen)", "False"),
              ("zahl", "if fehlt:", "if False:"), ("material", "if m and", "if False and"), ("kein_stoff", 'KEIN_STOFF.sub(" ", tx)', "tx"), ("leine", "ohne_ges = re.sub", "_ = re.sub"), ("kunstleder", "elif m and", "elif False and"), ("gruppe", "if m and", "if False and"), ("gruppe", ' and len((beleg or "").strip()) < 8', ""), ("lieferumfang", "if m and", "if False and"), ("laenge", "250 <= len(tx)", "0 <= len(tx)"), ("laenge", "<= 1200", "<= 99999"),
              ("seo_form", "if not 60", "if False and not 60"), ("quelle_frei", ' if a == "fest"', ""), ("seo_beide", '"title": seo["title"], ', ""), ("rueck_titel", 'p.get("title") != vor["title"] or ', ""), ("rueck_titel", ' or p.get("handle") != vor["handle"]', ""), ("rueck_text", "if norm_html", "if False and norm_html"),
              ("rueck_fest", "if not fest_gleich", "if False and not fest_gleich"), ("rueck_seo", "if (s.get", "if False and (s.get"), ("rueck_seotext", "if (s.get", "if False and (s.get"), ("fortsetzen", "if pid in unser", "if False and pid in unser"), ("aktiv", ' or p["status"] != "ACTIVE"', ""), ("pod", "if any", "if False and any"),
              ("pruefsumme", "if live_sha", "if False and live_sha"), ("pruefsumme", ' and live_sha != (unser.get(pid) or {}).get("frei_live_sha")', ""), ("regeln", "if f:", "if False:"), ("bausteine", " or fest_von(h) != fest_von(p[\"descriptionHtml\"]) or frei_von(h) != neu", ""), ("trocken", "if not scharf", "if False"),
              ("sicherung", '"vorher.jsonl"', '"woanders.jsonl"'), ("abbruch", '"BAUSTEIN" in fehl or ', ""), ("abbruch", ">= 5", ">= 500"), ("nur", "(nur and", "(False and"), ("zurueck_live", ' or sha(frei_von(p["descriptionHtml"])) != g["frei_live_sha"]', ""), ("zurueck_baustein", 'einsetzen(p["descriptionHtml"], frei_von(s["html"]))', 's["html"]'),
              ("zurueck_seo", ' and (p["seo"] or {}).get("description") == g["seo_text"]', ""), ("zurueck_trocken", "if not scharf", "if False")]


def mutation():
    """Je Schutzbedingung eine Kopie ohne sie: der Selbsttest MUSS rot werden, die unveränderte Kopie grün bleiben."""
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    kopf, trenn, rest = src.partition("class Attrappe:")
    schlecht = 0
    for marke, a, b in [("", "", "")] + MUTATIONEN:
        zl = kopf.split("\n")
        if marke:
            tr = [i for i, z in enumerate(zl) if z.endswith("# MUT " + marke) and a in z]
            if len(tr) != 1:
                print("✗ Marke/Text nicht eindeutig:", marke, a); schlecht += 1; continue
            zl[tr[0]] = zl[tr[0]].replace(a, b)
        with tempfile.TemporaryDirectory(prefix="beschrm_") as d:
            p = os.path.join(d, "beschreibung_ersetzen.py")
            open(p, "w", encoding="utf-8").write("\n".join(zl) + trenn + rest)
            r = subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=HIER, PYTHONDONTWRITEBYTECODE="1", TMPDIR=d))
        if (r.returncode != 0) != bool(marke) or (not marke and "Selbsttest beschreibung_ersetzen" not in r.stdout):
            print("✗ Mutation", marke or "(unverändert)", a[:50], "→", r.returncode, r.stdout[-300:], r.stderr[-200:]); schlecht += 1
    print(f"Mutationsprobe: {len(MUTATIONEN) + 1 - schlecht}/{len(MUTATIONEN) + 1} ok")
    return 1 if schlecht else 0


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    if "--mutation" in a:
        return mutation()
    if "--zerlegen" in a:
        from seo_autopilot import gql
        h = gql(LESEN, {"i": gid(a[a.index("--zerlegen") + 1])})["product"]["descriptionHtml"]
        for k, t in zerlege(h):
            print(f"[{k}]", t)
        print("frei_alt_sha", sha(frei_von(h))); return 0
    scharf, laufzeit = os.environ.get("SCHARF") == "1", float(os.environ.get("LAUFZEIT", "55"))
    if "--zurueck" not in a and not ("--schreiben" in a and len(a) > a.index("--schreiben") + 1):
        print(__doc__); return 2
    from seo_autopilot import gql
    if scharf:
        fh = open("/tmp/beschreibung_ersetzen.lock", "a")
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print("Ein anderer Lauf schreibt gerade — Ende"); return 3
    if "--zurueck" in a:
        nur = set(a[a.index("--nur") + 1].split(",")) if "--nur" in a else None
        z = zurueck(gql, ORDNER, scharf, nur, laufzeit=laufzeit)
        print("ZURÜCK", "SCHARF" if scharf else "TROCKEN", z); return 1 if z.get("fehler") else 0
    zeilen = lies_jsonl(a[a.index("--schreiben") + 1])
    daten = {d["id"]: d for d in lies_jsonl(os.path.join(EINWORT, "daten.jsonl"))}
    if not daten:
        print("ABBRUCH: daten.jsonl fehlt (keine Belege)"); return 3
    z = schreiben(zeilen, gql, daten, alte_woerter(), ORDNER, scharf, laufzeit, int(os.environ.get("MAX", "100000")))
    print("FERTIG", "SCHARF" if scharf else "TROCKEN", f"{len(zeilen)} Zeilen:", z, "— «rest» > 0: nochmals starten" if z.get("rest") else "")
    return 1 if z.get("fehler") else 0


if __name__ == "__main__":
    sys.exit(main())
