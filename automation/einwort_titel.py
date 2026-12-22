#!/usr/bin/env python3
"""einwort_titel.py — Ein-Wort-/Platzhalter-Titel («Schuhe», «Produkt 12») zählen und geprüft durch Suchtitel ersetzen (22.12.2026).

ANLASS: rund 490 aktive Produkte hiessen mit einem einzigen Wort. Google-Gratis-Einträge sind der wichtigste Kanal; solche Titel findet kaum jemand.
Regel «Ein-Wort» = automation/data/einwort_regel.json, gemeinsam mit dem Importer-Tor automation/lib/einwort_tor.mjs.

  python3 automation/einwort_titel.py --wache                       # nur lesen: Ampelzeile «EINWORT-TITEL: …»
  python3 automation/einwort_titel.py --schreiben DATEI             # Trockenlauf; DATEI = JSONL, je Zeile {"id","alt","neu"[,"beleg"]}
  SCHARF=1 [LAUFZEIT=55] [MAX=n] python3 automation/einwort_titel.py --schreiben DATEI   # stoppt nach LAUFZEIT s, nochmal starten = weiter
  [SCHARF=1] python3 automation/einwort_titel.py --zurueck [--nur ID,ID]   # Titel, SEO, Alt-Texte aus der Sicherung
  python3 automation/einwort_titel.py --selbsttest | --mutation     # hermetisch, ohne Netz

TOR je Zeile: Live-Titel == alt, ACTIVE, kein POD/Ausnahme-Produkt; Titelregeln (25–70 Zeichen, ≥ 2 Wörter, ss, keine Floskel/Marke/Preis/Code/
Heilaussage); jede Zahl, Zielgruppe und jedes Material im neuen Titel muss in den Produktdaten (daten.jsonl + live) stehen — nur im Bild sichtbar? →
Feld "beleg" mit dem Satz, was auf dem Bild zu sehen ist (gilt NICHT für Wasserschutz, bei Uhren nie). Keine Dublette zu einem aktiven Titel.
SEO: Titel folgt nur, wenn er aus dem alten Titel stammt; Beschreibung: Titel am Anfang → neuer Titel; steht das alte Wort mitten im Satz, bleibt der
Satz, solange es im neuen Titel steckt, sonst neutraler Satz. title+description immer zusammen (Shopify leert sonst das fehlende Feld). Handle nie.
"""
import datetime as dt, fcntl, glob, html, json, os, re, subprocess, sys, tempfile, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "einwort-titel-2212")
EXPORT = "/tmp/export.jsonl"
TOR_LEDGER = os.path.join(REPO, "dropship", "_einwort_tor.tsv")
REGEL = json.load(open(os.path.join(HIER, "data", "einwort_regel.json"), encoding="utf-8"))
RX_PLATZ = re.compile(REGEL["platzhalter"], re.I)
RX_MENGE_ENDE = re.compile(r"\s*(?:·\s*\d+\s*(?:Stück|Stk\.?)|\(\s*\d+\s*(?:Stück|Stk\.?)\s*\))\s*$", re.I)


def ist_einwort(titel):
    """True = Titel aus einem einzigen Wort (Mengenzusatz zählt nicht) oder Platzhalter. Zwilling: automation/lib/einwort_tor.mjs."""
    t = re.sub(r"[‐‑‒⁃]", "-", titel or "")
    t = RX_MENGE_ENDE.sub("", re.sub(r"\s+", " ", t).strip())
    t = t.strip(" .,;:!·–-|")
    if not t or RX_PLATZ.match(t):
        return True
    if " " in t:
        return False
    return "-" not in REGEL["neutral_bindestrich"].get(t.lower(), t) and "/" not in t


# ---------------------------------------------------------------- Titelregeln
FLOSKEL = re.compile(r"hochwertig|elegant|premium|\bideal|perfekt|vielseitig|stilvoll|luxuriös|\bluxus|exklusiv|einzigartig|trendig|\bmodisch|must-?have|"
                     r"hingucker|\bbeste[rsn]?\b|\btop-|angesagt|wunderschön|\bschicke?[rsn]?\b|zeitlos|bezaubernd|revolution", re.I)
HEIL = re.compile(r"medizin|therap|\bheil|schmerz|orthop|lindert|\bgegen\b|anti-?(?:aging|falten|akne|schnarch)|verjüng|straffend|korrektur|korrigier|"
                  r"durchblut|entgift|detox|abnehm|gesundheit|blutdruck|\bEKG\b|blutzucker|glukose|aufhellend|\bheilsam", re.I)
WASSER = re.compile(r"wasser(?:dicht|fest|geschützt|abweisend|resistent)|waterproof|\bIP[X\d]\d\b|\b\d+\s*ATM\b|\bTaucheruhr", re.I)
WASSER_BELEG = re.compile(r"wasser(?:dicht|fest|geschützt|abweisend|resistent)|water[- ]?(?:proof|resist|repell)|\bIP[X\d]\d\b", re.I)
UHR = re.compile(r"uhr(?:en)?\b|\bwatch", re.I)
PREIS = re.compile(r"\bCHF\b|\bFr\.|€|\bEUR\b|\$|\bRabatt|\bSale\b|\d\s*%\s*(?:auf|reduz|rabatt)|gratis", re.I)
CODE = re.compile(r"\b(?!(?:LED|USB|UV|SPF|PM|MP|CR|RJ|TR|HD|XX|WM)\d)(?!(?:E14|E27|E17|E40|GU\d+|A[3-6]|B5|M\d{1,2}|T\d{1,2}|PS[345]|H\d{1,2}|G\d)\b)[A-Z]{1,6}-?\d{2,}[A-Z\d-]*\b|\bCJ[A-Z\d]{4,}\b|\b\d{5,}\b")
MENGE = re.compile(r"(?<![\d,.])(\d+)(?:\s*|-)(?:Stück|Stk|Paar\b|er[- ]?(?:Set|Pack)|teilig)", re.I)
GRUPPEN = [(re.compile(r"\b(?:Damen|Frauen|Mutter)", re.I), re.compile(r"damen|frauen|\bwom[ae]n|\blad(?:y|ies)|female|\bgirl|für sie\b|weiblich", re.I)),
           (re.compile(r"\b(?:Herren|Männer)", re.I), re.compile(r"herren|m(?:ä|ae)nner|(?<!wo)\bm[ae]n(?:'?s)?\b|\bmale\b|m(?:ä|ae)nnlich", re.I)),
           (re.compile(r"\b(?:Kinder|Mädchen|Jungen|Baby|Kleinkind|Buben)", re.I), re.compile(r"kinder|m(?:ä|ae)dchen|jungen|baby|kleinkind|\bkids?|child|\bboy|\bgirl|toddler|infant|jahre", re.I)),
           (re.compile(r"\b(?:Hunde?|Welpen)", re.I), re.compile(r"hund|welpe|\bdog|puppy|haustier|\bpet", re.I)), (re.compile(r"\bKatzen?", re.I), re.compile(r"katze|\bcat|kitten|haustier|\bpet", re.I))]
MATERIAL = {r"kunstleder|\bPU\b": r"kunstleder|\bpu\b|faux|synthetic leather|imitat|artificial leather", r"(?<!kunst)leder(?!optik|look)": r"leder|leather|cowhide",
            r"edelstahl": r"edelstahl|stainless|rostfrei|titan(?:ium)? steel", r"\bstahl|carbonstahl": r"stahl|steel", r"aluminium|\balu\b": r"alu", r"titan": r"titan", r"messing": r"messing|brass|copper",
            r"kupfer": r"kupfer|copper", r"holz|bambus": r"holz|wood|bamb|bamboo|eiche|walnu|kiefer|buche", r"keramik|porzellan|\bton\b": r"keramik|ceramic|porzellan|porcelain|steingut", r"\bglas(?!ur)|kristall": r"glas|crystal|kristall",
            r"silikon": r"silikon|silicon|silica", r"baumwoll": r"baumwoll|cotton", r"leinen": r"leinen|linen|flax", r"seide|satin": r"seide|silk|satin", r"\bwoll|kaschmir|merino": r"woll|wool|kaschmir|cashmere|merino",
            r"polyester": r"polyester", r"nylon": r"nylon|polyamid", r"samt\b": r"samt|velvet|velour", r"plüsch|fleece|teddy": r"plüsch|plush|fleece|teddy|sherpa", r"gummi|latex": r"gummi|rubber|latex|tpr|eva", r"acryl": r"acryl", r"kunststoff": r"kunststoff|plasti|\bpp\b|\babs\b|\bpvc\b|\bpe\b",
            r"silber(?!farb|ton)": r"silver|silber", r"gold(?!farb|ton)": r"gold", r"\bperle": r"perle|pearl", r"memory": r"memory", r"diamant|moissanit|zirkon": r"diamant|diamond|moissanit|zirkon|zircon"}
MATERIAL = [(re.compile(a, re.I), re.compile(b, re.I)) for a, b in MATERIAL.items()]
POD = re.compile(r"^(?:pod|printful|selbst-gestalten)$", re.I)


def norm(t):
    t = (t or "").lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def zahlen(t):
    return {z.replace(",", ".").rstrip(".") for z in re.findall(r"\d+(?:[.,]\d+)?", t or "")}


def titel_fehler(neu, quellen="", beleg="", ware=""):
    """→ Liste der Verstösse (leer = in Ordnung). quellen = alle Produktdaten als Text, beleg = Bildbeleg aus der Zeile, ware = alter Titel."""
    from heilversprechen_wache import MUSTER
    from marke_als_ware import marke_als_ware
    f, n = [], neu or ""
    if not 25 <= len(n) <= 70:  # MUT laenge
        f.append(f"Länge {len(n)}")
    if n != re.sub(r"\s+", " ", n).strip() or re.search(r"[‐‑‒\u00a0\u202f|!?…]|[.,;:·–-]$|^[^A-ZÄÖÜ\d]", n):  # MUT zeichen
        f.append("Zeichen/Rand")
    if ist_einwort(n):  # MUT einwort
        f.append("nur ein Wort")
    if "ß" in n or "ẞ" in n:  # MUT ss
        f.append("ß")
    for name, rx in (("Floskel", FLOSKEL), ("Preis/Werbung", PREIS), ("Code", CODE), ("Heilaussage", HEIL), ("Heilaussage", MUSTER)):  # MUT woerter
        m = rx.search(n)
        if m:
            f.append(f"{name} «{m.group(0)}»")
    if re.search(r"luxe ?style", n, re.I):  # MUT shopname
        f.append("Shopname")
    marke = marke_als_ware(n)
    if marke:  # MUT marke
        f.append(f"Marke «{marke}»")
    if WASSER.search(n) and (UHR.search(n + " " + ware) or not WASSER_BELEG.search(quellen)):  # MUT wasser
        f.append("Wasserschutz ohne Beleg")
    m = MENGE.search(n)
    if m and not re.search(r" · \d+ Stück$", n):  # MUT menge
        f.append("Stückzahl nicht als «· N Stück» am Ende")
    bild = len((beleg or "").strip()) >= 8
    fehlt = sorted(zahlen(n) - zahlen(quellen))
    if fehlt and not bild:  # MUT zahl
        f.append("Zahl ohne Beleg " + ",".join(fehlt))
    for rx, b in GRUPPEN:
        m = rx.search(n)
        if m and not b.search(quellen) and not bild:  # MUT gruppe
            f.append(f"Zielgruppe ohne Beleg «{m.group(0)}»")
    for rx, b in MATERIAL:
        m = rx.search(n)
        if m and not b.search(quellen) and not bild:  # MUT material
            f.append(f"Material ohne Beleg «{m.group(0)}»")
    return f


# ---------------------------------------------------------------- SEO + Alt-Texte
NEUTRAL = "{} – bei LuxeStyle Schweiz. Gratis-Versand ab CHF 50, 30 Tage Rückgabe."


def seo_neu(alt, neu, seo):
    """→ {'title','description'} (immer beide) oder None, wenn nichts zu ändern ist."""
    from seo_titel_grenze import seo_titel, formen, kuerzen
    st, sd = (seo or {}).get("title") or "", (seo or {}).get("description") or ""
    n_st = seo_titel(neu) if st.strip() in formen(alt) or norm(re.sub(r"\s*[|–]\s*LuxeStyle.*$", "", st)) == norm(alt) else st  # MUT seo_fremd
    n_sd = sd
    if re.match(re.escape(alt) + r"(?=\s+bei\b|\s*[–:|-]|\s*·|$)", sd):
        n_sd = neu + sd[len(alt):]
    elif re.search(r"(?<![\wäöüß-])" + re.escape(alt) + r"(?![\wäöüß-])", sd) and norm(alt) not in norm(neu):  # MUT seo_satz
        n_sd = NEUTRAL.format(neu)
    if n_sd != sd:
        n_sd = kuerzen(n_sd, 155)
    return None if (n_st, n_sd) == (st, sd) else {"title": n_st, "description": n_sd}


def alt_plan(alt, neu, medien):
    """→ [(media-id, alt-text alt, alt-text neu)] — nur Alt-Texte, deren Titelteil der alte Titel ist (Schema aus alt_titel_abgleich)."""
    from alt_titel_abgleich import SCHEMA, neu_alt, nz
    out = []
    for m in medien:
        a = m.get("alt")
        s = SCHEMA.match(nz(a))
        if s and nz(s.group(1)) == nz(alt):  # MUT alt_fremd
            out.append((m["id"], a, neu_alt(a, neu)))
        elif a and nz(a) == nz(alt):
            out.append((m["id"], a, neu))
    return out


# ---------------------------------------------------------------- Shopify
FELD = "id handle title status tags descriptionHtml seo{title description} options{name values} media(first:50){nodes{id alt}}"
LESEN = "query EinwortLesen($i:ID!){product(id:$i){%s}}" % FELD
SUCHEN = "query EinwortSuche($q:String!){products(first:15,query:$q){nodes{id title}}}"
SCHREIB = "mutation EinwortSchreib($p:ProductUpdateInput!){productUpdate(product:$p){product{id title} userErrors{message}}}"
MEDIEN = "mutation EinwortMedien($i:ID!,$m:[UpdateMediaInput!]!){productUpdateMedia(productId:$i,media:$m){media{id alt} mediaUserErrors{message}}}"


def jetzt():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def lies_jsonl(p):
    return [json.loads(z) for z in open(p, encoding="utf-8") if z.strip()] if os.path.exists(p) else []


def schreibe_shop(gql, p_id, titel, seo, alts):
    """Titel (+ SEO, beide Felder) und Alt-Texte schreiben. → Fehlertext oder ''. Der Handle wird nie gesendet."""
    e = {"id": p_id, "title": titel}
    if seo:
        e["seo"] = {"title": seo["title"], "description": seo["description"]}  # MUT seo_beide
    r = gql(SCHREIB, {"p": e})["productUpdate"]
    if r.get("userErrors"):
        return str(r["userErrors"])[:150]
    if alts:
        r = gql(MEDIEN, {"i": p_id, "m": [{"id": i, "alt": n} for i, _, n in alts]})["productUpdateMedia"]
        if r.get("mediaUserErrors"):
            return "Alt: " + str(r["mediaUserErrors"])[:150]
    return ""


def ruecklesen(gql, p_id, vor, titel, seo, alts):
    """Frisch lesen, Gleichheit verlangen. → Fehlertext oder ''. SEO-Titel null ist richtig, wenn er dem Produkttitel gleicht."""
    p = gql(LESEN, {"i": p_id})["product"] or {}
    soll = seo or {"title": (vor["seo"] or {}).get("title") or "", "description": (vor["seo"] or {}).get("description") or ""}
    s = p.get("seo") or {}
    f = []
    if p.get("title") != titel:  # MUT rueck_titel
        f.append("Titel")
    if p.get("handle") != vor["handle"]:  # MUT rueck_handle
        f.append("HANDLE")
    if (s.get("title") or "") != soll["title"] and not (not s.get("title") and soll["title"] == titel):  # MUT rueck_seo
        f.append("SEO-Titel")
    if (s.get("description") or "") != soll["description"]:  # MUT rueck_seotext
        f.append("SEO-Text")
    live = {m["id"]: m.get("alt") for m in (p.get("media") or {}).get("nodes", [])}
    if any(live.get(i) != n for i, _, n in alts):  # MUT rueck_alt
        f.append("Alt-Text")
    return "Rücklesen ungleich: " + ", ".join(f) if f else ""


def ausnahmen():
    from titel_kauderwelsch_wache import AUSNAHMEN
    return AUSNAHMEN


BAUSTEINE = re.compile(r"(?:🛡️\s*)?Sorglos shoppen.*?(?:Klarna\.|$)|Warum bei LuxeStyle kaufen.*?(?:info@luxestyle\.ch|$)|(?:🛍️\s*)?Das könnte dir auch gefallen.*?(?:Bestseller|$)|"
                       r"Gratis-Versand ab CHF \d+[^.]{0,80}|Angaben aus dem Datenblatt.*?möglich\.")


def ohne_bausteine(text):
    """Shop-Bausteine raus: «30 Tage», «10–20 Werktage», «Das könnte dir auch gefallen: Damenmode» belegen nichts über die Ware. Technische Daten dahinter bleiben."""
    return re.sub(r"\s+", " ", BAUSTEINE.sub(" ", re.sub(r"\s+", " ", text or ""))).strip()


def quellen_text(p, d):
    """Alle Belege als Text — ohne alten Titel, Tags und Kategorie (alle drei hat dieselbe Text-KI geraten)."""
    c = (d or {}).get("cj") or {}
    t = html.unescape(re.sub(r"<[^>]+>", " ", p.get("descriptionHtml") or ""))
    t = ohne_bausteine(t)  # MUT trust
    opt = " ".join(o["name"] + " " + " ".join(o["values"]) for o in p.get("options") or [])
    return " \n ".join([t, opt, c.get("name") or "", c.get("kat") or "", c.get("text") or "", json.dumps(c.get("material") or "", ensure_ascii=False), " ".join(x or "" for x in c.get("varianten") or [])])


def schreiben(zeilen, gql, aktive, daten, ordner, scharf, laufzeit=1e9, maxn=10**9, sperr=frozenset(), leise=False):
    """aktive = {norm-Titel: {ids}} aus dem Export. → Zähler {status: n}."""
    sag = (lambda *a: None) if leise else (lambda *a: print(*a, flush=True))
    t0, z = time.time(), {}
    vergeben = {}
    led = os.path.join(ordner, "ledger.tsv")
    fertig = {s[1] for s in (l.rstrip("\n").split("\t") for l in open(led, encoding="utf-8"))} if os.path.exists(led) else set()

    def zaehl(s, k, grund=""):
        z[s] = z.get(s, 0) + 1
        if s not in ("schon", "ok", "trocken"):
            sag(f"  ⛔ {s}: {k.get('alt')} → {k.get('neu')} [{str(k.get('id')).split('/')[-1]}] {grund}")
    for k in zeilen:
        if z.get("ok", 0) + z.get("fehler", 0) + z.get("trocken", 0) >= maxn or time.time() - t0 > laufzeit:
            z["rest"] = z.get("rest", 0) + 1
            continue
        pid, alt, neu = k.get("id") or "", k.get("alt") or "", (k.get("neu") or "")
        if not pid.startswith("gid://shopify/Product/") or not alt or not neu or alt == neu:
            zaehl("zeile-unbrauchbar", k); continue
        p = gql(LESEN, {"i": pid})["product"]
        if p and p["title"] == neu and pid in fertig:
            vergeben[norm(neu)] = pid
            zaehl("schon", k); continue
        if not p or p["title"] != alt:  # MUT live_alt
            zaehl("live-titel-anders", k, f"live «{(p or {}).get('title')}»"); continue
        if p["status"] != "ACTIVE":  # MUT aktiv
            zaehl("nicht-aktiv", k); continue
        if pid in sperr or any(POD.match(t) for t in p["tags"]):  # MUT pod
            zaehl("ausnahme/pod", k); continue
        f = titel_fehler(neu, quellen_text(p, daten.get(pid)), k.get("beleg"), alt)
        if f:  # MUT regeln
            zaehl("titelregel", k, "; ".join(f)); continue
        nn = norm(neu)
        if aktive.get(nn, set()) - {pid}:  # MUT dublette_export
            zaehl("dublette", k, "Export"); continue
        if vergeben.get(nn, pid) != pid:  # MUT dublette_datei
            zaehl("dublette", k, "in dieser Datei"); continue
        such = gql(SUCHEN, {"q": 'status:active title:"%s"' % re.sub(r'["\\]', "", neu)})["products"]["nodes"]
        if any(norm(x["title"]) == nn and x["id"] != pid for x in such):  # MUT dublette_live
            zaehl("dublette", k, "live"); continue
        vergeben[nn] = pid
        seo, alts = seo_neu(alt, neu, p["seo"]), alt_plan(alt, neu, p["media"]["nodes"])
        if not scharf:  # MUT trocken
            zaehl("trocken", k)
            sag(f"  {alt} → {neu}" + (f"\n      SEO {seo}" if seo else "") + f" · {len(alts)} Alt-Texte"); continue
        with open(os.path.join(ordner, "sicherung.jsonl"), "a", encoding="utf-8") as fh:  # MUT sicherung
            fh.write(json.dumps({"zeit": jetzt(), "id": pid, "handle": p["handle"], "titel": alt, "seo": p["seo"], "neu": neu, "seo_neu": seo, "alts": alts}, ensure_ascii=False) + "\n")
            fh.flush(); os.fsync(fh.fileno())
        try:
            fehl = schreibe_shop(gql, pid, neu, seo, alts) or ruecklesen(gql, pid, p, neu, seo, alts)
        except RuntimeError as e:
            fehl = str(e)[:150]
        with open(led, "a", encoding="utf-8") as fh:  # MUT ledger
            fh.write("\t".join([jetzt(), pid, alt, neu, "FEHLER " + fehl if fehl else "ok", "seo" if seo else "", str(len(alts))]) + "\n")
        zaehl("fehler" if fehl else "ok", k, fehl)
        if "HANDLE" in fehl or z.get("fehler", 0) >= 5:  # MUT abbruch
            sag("ABBRUCH: Handle geändert oder 5 Fehler"); break
    return z


def zurueck(gql, ordner, scharf, nur=None, leise=False):
    """Stellt Titel, SEO und Alt-Texte wieder her — nur, wenn der Live-Titel noch unser neuer ist; fremd geänderte SEO-/Alt-Felder bleiben."""
    z, erste = {}, {}
    for s in lies_jsonl(os.path.join(ordner, "sicherung.jsonl")):
        erste[s["id"]] = s                      # letzte Sicherung je Produkt (eine frühere ist durch sie überholt)
    for pid, s in erste.items():
        if nur and pid.split("/")[-1] not in nur and pid not in nur:  # MUT nur
            continue
        p = gql(LESEN, {"i": pid})["product"]
        if not p or p["title"] != s["neu"]:  # MUT zurueck_live
            z["übersprungen"] = z.get("übersprungen", 0) + 1; continue
        live = {m["id"]: m.get("alt") for m in p["media"]["nodes"]}
        alts = [(i, n, a or "") for i, a, n in s["alts"] if live.get(i) == n]
        seo, ls = None, p["seo"] or {}
        if s["seo_neu"] and (ls.get("description") or "") == s["seo_neu"]["description"] and (ls.get("title") or s["neu"]) == (s["seo_neu"]["title"] or s["neu"]):  # MUT zurueck_seo
            seo = {"title": (s["seo"] or {}).get("title") or "", "description": (s["seo"] or {}).get("description") or ""}
        if not scharf:  # MUT zurueck_trocken
            z["trocken"] = z.get("trocken", 0) + 1; continue
        fehl = schreibe_shop(gql, pid, s["titel"], seo, alts) or ruecklesen(gql, pid, p, s["titel"], seo, alts)
        with open(os.path.join(ordner, "ledger.tsv"), "a", encoding="utf-8") as fh:
            fh.write("\t".join([jetzt(), pid, s["neu"], s["titel"], "FEHLER " + fehl if fehl else "zurueck", "", str(len(alts))]) + "\n")
        z["fehler" if fehl else "zurück"] = z.get("fehler" if fehl else "zurück", 0) + 1
        if fehl and not leise:
            print("  ⛔", pid, fehl)
    return z


# ---------------------------------------------------------------- Wache
def export_lesen(pfad):
    return [r for r in lies_jsonl(pfad) if r.get("status") == "ACTIVE" and "title" in r]


def wache_zeile(kandidaten, neue, alter_h, abgelehnt):
    """kandidaten = live geprüfte aktive Ein-Wort-Titel, neue = alle aktiven Produkte der letzten 48 h ({'title'})."""
    n = [x for x in neue if ist_einwort(x["title"])]
    warn = "⚠️ " if n or alter_h > 48 else ""  # MUT wache_warn
    return (f"{warn}EINWORT-TITEL: {len(kandidaten)} aktive Ein-Wort-/Platzhalter-Titel · Neuimporte 48 h: {len(n)} von {len(neue)}"
            + (" (" + ", ".join("«" + x["title"][:30] + "»" for x in n[:4]) + ")" if n else "") + f" · Importer-Tor 48 h: {abgelehnt} abgelehnt"
            + (f" · Export {alter_h:.0f} h alt" if alter_h > 48 else ""))


def wache(gql, pfad=EXPORT):
    if not os.path.exists(pfad):
        print("⚠️ EINWORT-TITEL: unklar — kein Export"); return 0
    ab = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")
    neue, c = [], None
    while True:
        r = gql("query($q:String!,$c:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{id title}}}", {"q": f"status:active created_at:>='{ab}'", "c": c})["products"]
        neue += r["nodes"]; c = r["pageInfo"]["endCursor"]
        if not r["pageInfo"]["hasNextPage"]:
            break
    ids = sorted({r["id"] for r in export_lesen(pfad) + neue if ist_einwort(r["title"])})
    live = []
    for i in range(0, len(ids), 100):
        live += [n for n in gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id title status}}}", {"i": ids[i:i + 100]})["nodes"] if n and n["status"] == "ACTIVE" and ist_einwort(n["title"])]
    ab_tor = [z for z in open(TOR_LEDGER, encoding="utf-8") if z[:19] >= ab[:19]] if os.path.exists(TOR_LEDGER) else []
    print(wache_zeile(live, neue, (time.time() - os.path.getmtime(pfad)) / 3600, len(ab_tor)))
    return 0


# ---------------------------------------------------------------- Selbsttest
class Attrappe:
    """Shop im Speicher; verlangt beim Schreiben eine vorhandene Sicherung und leert fehlende SEO-Felder wie Shopify."""
    def __init__(self, ordner, kaputt=None):
        self.o, self.kaputt, self.schreibt, self.ohne_sicherung, self.p = ordner, kaputt, 0, 0, {}

    def neu(self, n, titel, seo=None, alts=(), **kw):
        i = f"gid://shopify/Product/{n}"
        self.p[i] = {"id": i, "handle": f"h{n}", "title": titel, "status": "ACTIVE", "tags": [], "descriptionHtml": "<p>Material: Leder. Für Damen. 30 cm.</p>",
                     "seo": seo or {"title": None, "description": None}, "options": [], "media": {"nodes": [{"id": f"m{n}{j}", "alt": a} for j, a in enumerate(alts)]}, **kw}
        return i

    def __call__(self, q, v):
        if "EinwortLesen" in q:
            return {"product": json.loads(json.dumps(self.p.get(v["i"])))}
        if "EinwortSuche" in q:
            return {"products": {"nodes": [{"id": x["id"], "title": x["title"]} for x in self.p.values() if x["status"] == "ACTIVE"]}}
        self.schreibt += 1
        pid = v.get("i") or v["p"]["id"]; p = self.p[pid]
        s = os.path.join(self.o, "sicherung.jsonl")
        if not os.path.exists(s) or pid not in open(s, encoding="utf-8").read():
            self.ohne_sicherung += 1
        if "EinwortSchreib" in q:
            e = v["p"]
            if self.kaputt != "titel": p["title"] = e["title"]
            if self.kaputt == "handle": p["handle"] = "neu"
            if "seo" in e:
                p["seo"] = {"title": e["seo"].get("title") or None, "description": e["seo"].get("description") or None}
                if p["seo"]["title"] == p["title"]: p["seo"]["title"] = None
                if self.kaputt == "seo": p["seo"]["title"] = "Falsch"
                if self.kaputt == "seotext": p["seo"]["description"] = "Falsch"
            return {"productUpdate": {"product": {}, "userErrors": []}}
        for m in v["m"]:
            for n in p["media"]["nodes"]:
                if n["id"] == m["id"] and self.kaputt != "alt": n["alt"] = m["alt"]
        return {"productUpdateMedia": {"media": [], "mediaUserErrors": []}}


def selbsttest():
    n, rot = [0], [0]

    def ok(name, x):
        n[0] += 1
        if not x:
            rot[0] += 1; print("✗", name)
    for t in REGEL["faelle_ja"]: ok("Einwort " + repr(t), ist_einwort(t))
    for t in REGEL["faelle_nein"]: ok("kein Einwort " + t, not ist_einwort(t))
    Q = "Material: Leder, cotton. Für Damen, women. 30 cm, 5 Stück. waterproof"
    gut = "Schultertasche für Damen aus Leder, 30 cm"
    ok("guter Titel", not titel_fehler(gut, Q)); ok("Menge am Ende", not titel_fehler("Geschirrtücher aus Baumwolle · 5 Stück", Q))
    for name, t in {"Länge": "Tasche aus Leder", "Länge 71": "Tasche aus Leder mit " + "a" * 60, "Rand": gut + " ", "Rand-": gut + " –", "Zeichen": gut + "|x", "klein": "schultertasche für Damen aus Leder", "ein Wort": "Schultertaschenaufbewahrungsbox",
                    "ß": "Fußmatte aus Baumwolle für innen", "Floskel": "Elegante Schultertasche aus Leder", "Preis": "Schultertasche aus Leder CHF 30", "Code": "Schultertasche aus Leder JM-101", "Heil": "Haltungskorrektur-Gurt aus Leder",
                    "Heil 2": "Salbei-Räucherwerk bei Migräne im Set", "Shopname": "Schultertasche aus Leder LuxeStyle", "Marke": "Disney Schultertasche aus Leder", "Uhr Wasser": "Wasserdichte Armbanduhr für Damen", "Menge Mitte": "5 Stück Geschirrtücher aus Baumwolle"}.items():
        ok("Tor: " + name, titel_fehler(t, Q + " JM-101"))
    ok("Wasser mit Beleg", not titel_fehler("Wasserdichte Schultertasche aus Leder", Q)); ok("Wasser ohne Beleg", titel_fehler("Wasserdichte Schultertasche aus Leder", "Leder", "Bild zeigt Wassertropfen"))
    ok("Wasser: alter Titel nennt Uhr", titel_fehler("Wasserdichtes Modell für Damen", Q, "", "Sportuhr"))
    for name, t in {"Zahl": "Schultertasche aus Leder, 40 cm", "Gruppe": "Schultertasche für Herren aus Leder", "Material": "Schultertasche für Damen aus Seide"}.items():
        ok(name + " ohne Beleg", titel_fehler(t, Q)); ok(name + " mit Bildbeleg", not titel_fehler(t, Q, "Bild: klar erkennbar"))
    ok("women belegt nicht Herren", titel_fehler("Schultertasche für Herren aus Leder", "women leather"))
    # SEO
    S = lambda a, b, t, d: seo_neu(a, b, {"title": t, "description": d})
    r = S("Schuhe", gut, "Schuhe | LuxeStyle CH", "Schuhe bei LuxeStyle – Schweizer Online-Shop."); ok("SEO aus altem Titel", r["title"].startswith(gut) and r["description"].startswith(gut + " bei LuxeStyle"))
    ok("SEO fremd bleibt", S("Schuhe", gut, "Schuhe für Büro kaufen", "Text ohne Titel") is None)
    r = S("Schuhe", gut, "Eigener Titel", "Schuhe – bei uns"); ok("SEO-Titel fremd, Text folgt, beide Felder", r["title"] == "Eigener Titel" and r["description"].startswith(gut))
    ok("Satz bleibt, Wort noch wahr", S("Schuhe", "Wanderschuhe aus Leder für Damen", "X", "Diese Schuhe sind leicht.") is None)
    r = S("Schuhe", gut, "X", "Diese Schuhe sind leicht."); ok("Satz mit falschem Wort → neutral", r and "Schuhe" not in r["description"] and r["description"].startswith(gut))
    ok("SEO-Text ≤ 155", len(S("Schuhe", gut, "X", "Schuhe bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code WELCOME10.")["description"]) <= 155)
    ok("leere SEO bleibt leer", seo_neu("Schuhe", gut, {"title": None, "description": None}) is None)
    a = alt_plan("Tasche", gut, [{"id": "1", "alt": "Tasche | LuxeStyle"}, {"id": "2", "alt": "Tasche – Bild 2 | LuxeStyle"}, {"id": "3", "alt": "Tasche von hinten | LuxeStyle"}, {"id": "4", "alt": None}, {"id": "5", "alt": "Tasche"}])
    ok("Alt-Texte", [(x[0], x[2]) for x in a] == [("1", gut + " | LuxeStyle"), ("2", gut + " – Bild 2 | LuxeStyle"), ("5", gut)])
    ok("Glasur, Badminton, Quietschton sind kein Material", not titel_fehler("Schale mit Glasur für Badminton mit Quietschton", "x"))
    qt = quellen_text({"title": "Damentasche", "descriptionHtml": "<p>Leder</p><div>🛡️ Sorglos shoppen: 30 Tage Rückgabe · TWINT, Karte &amp; Klarna.</div><p>Technische Daten Höhe 13 mm</p><p>🛍️ Das könnte dir auch gefallen: Damenmode · Bestseller</p>", "options": []}, None)
    ok("Bausteine und alter Titel belegen nichts, Datenblatt dahinter bleibt", "30 Tage" not in qt and "Damen" not in qt and "13 mm" in qt and "Leder" in qt)

    def lauf(titel="Tasche", neu=gut, scharf=True, kaputt=None, aktive=None, extra=None, zeilen=None, sperr=frozenset(), kw=None):
        o = tempfile.mkdtemp(prefix="einw_"); s = Attrappe(o, kaputt)
        i = s.neu(1, titel, {"title": "Tasche | LuxeStyle CH", "description": "Tasche bei LuxeStyle"}, ["Tasche | LuxeStyle"], **(kw or {}))
        if extra: extra(s)
        z = schreiben(zeilen or [{"id": i, "alt": "Tasche", "neu": neu}], s, aktive or {}, {}, o, scharf, sperr=sperr, leise=True)
        return s, z, o, i
    s, z, o, i = lauf()
    ok("Schreiben ok", z == {"ok": 1} and s.p[i]["title"] == gut and s.p[i]["seo"]["description"].startswith(gut) and s.p[i]["media"]["nodes"][0]["alt"] == gut + " | LuxeStyle")
    ok("Sicherung vor dem Schreiben", s.ohne_sicherung == 0); ok("Handle unverändert", s.p[i]["handle"] == "h1")
    ok("Ledger", open(os.path.join(o, "ledger.tsv")).read().split("\t")[4] == "ok") if os.path.exists(os.path.join(o, "ledger.tsv")) else ok("Ledger", False)
    vorher = s.schreibt; ok("zweiter Lauf: schon", schreiben([{"id": i, "alt": "Tasche", "neu": gut}], s, {}, {}, o, True, leise=True) == {"schon": 1} and s.schreibt == vorher)
    zt = zurueck(s, o, False, leise=True); ok("Rückweg trocken schreibt nicht", zt == {"trocken": 1} and s.schreibt == vorher)
    ok("Rückweg --nur fremde id", zurueck(s, o, True, {"99"}, True) == {} and s.schreibt == vorher)
    s2 = json.loads(json.dumps(s.p[i])); zurueck(s, o, True, leise=True)
    ok("Rückweg", s.p[i]["title"] == "Tasche" and s.p[i]["seo"] == {"title": "Tasche | LuxeStyle CH", "description": "Tasche bei LuxeStyle"} and s.p[i]["media"]["nodes"][0]["alt"] == "Tasche | LuxeStyle")
    s.p[i] = json.loads(json.dumps(s2)); s.p[i]["seo"]["description"] = "von Hand"; zurueck(s, o, True, leise=True); ok("Rückweg lässt fremde SEO stehen", s.p[i]["seo"]["description"] == "von Hand" and s.p[i]["title"] == "Tasche")
    s.p[i]["title"] = "Von Hand geändert"; ok("Rückweg nur bei unserem Titel", zurueck(s, o, True, leise=True) == {"übersprungen": 1} and s.p[i]["title"] == "Von Hand geändert")
    for name, soll, kw in [("Live-Titel anders", "live-titel-anders", {"titel": "Lederbeutel"}), ("Entwurf", "nicht-aktiv", {"kw": {"status": "DRAFT"}}), ("POD", "ausnahme/pod", {"kw": {"tags": ["printful"]}}),
                           ("Ausnahme", "ausnahme/pod", {"sperr": {"gid://shopify/Product/1"}}), ("Titelregel", "titelregel", {"neu": "Schuhe"}), ("Dublette Export (Umlaut)", "dublette", {"neu": "Grosse Schultertasche für Damen", "aktive": {"grosse schultertasche fuer damen": {"x"}}}),
                           ("Dublette live", "dublette", {"extra": lambda s: s.neu(2, gut.replace("ü", "ue"))}), ("trocken", "trocken", {"scharf": False})]:
        s, z, o, i = lauf(**kw); ok(name, z == {soll: 1} and s.schreibt == 0)
    s, z, o, i = lauf(aktive={norm(gut): {"gid://shopify/Product/1"}}); ok("eigener Export-Eintrag ist keine Dublette", z == {"ok": 1})
    zz = [{"id": f"gid://shopify/Product/{k}", "alt": "Tasche", "neu": gut} for k in (1, 2)]
    s, z, o, i = lauf(scharf=False, zeilen=zz, extra=lambda s: s.neu(2, "Tasche")); ok("Dublette in der Datei", z == {"trocken": 1, "dublette": 1})
    for k in ("titel", "handle", "seo", "seotext", "alt"):
        s, z, o, i = lauf(kaputt=k); ok("Rücklesen findet " + k, z == {"fehler": 1})
    zz = [{"id": f"gid://shopify/Product/{k}", "alt": "Tasche", "neu": f"Schultertasche aus Leder Farbe {chr(64 + k)}{chr(96 + k)}n"} for k in range(1, 9)]
    s, z, o, i = lauf(zeilen=zz, kaputt="titel", extra=lambda s: [s.neu(k, "Tasche") for k in range(2, 9)]); ok("Abbruch nach 5 Fehlern", z == {"fehler": 5})
    s, z, o, i = lauf(kw={"seo": {"title": "Fremder Titel", "description": "Tasche bei LuxeStyle"}} and None, extra=lambda s: s.p["gid://shopify/Product/1"].update(seo={"title": "Fremder Titel", "description": "Tasche bei LuxeStyle"}))
    ok("fremder SEO-Titel überlebt die SEO-Mutation", z == {"ok": 1} and s.p[i]["seo"]["title"] == "Fremder Titel")
    ok("Wache warnt bei Neuimport", "⚠️" in wache_zeile([], [{"title": "Schuhe"}], 1, 0) and "1 von 1" in wache_zeile([], [{"title": "Schuhe"}], 1, 0)); ok("Wache ruhig", "⚠️" not in wache_zeile([1], [{"title": gut}], 1, 0)); ok("Wache: alter Export", "⚠️" in wache_zeile([], [], 60, 0))
    print(f"Selbsttest einwort_titel: {n[0] - rot[0]}/{n[0]} ok")
    return 1 if rot[0] else 0


MUTATIONEN = [  # (Marke «# MUT x», Text in der Zeile, Ersatz)
    ("laenge", "not 25 <= len(n) <= 70", "False"), ("zeichen", "if n != re.sub", "if False and n != re.sub"), ("einwort", "ist_einwort(n)", "False"), ("ss", '"ß" in n or "ẞ" in n', "False"),
    ("woerter", '("Floskel", FLOSKEL), ', ""), ("woerter", '("Preis/Werbung", PREIS), ', ""), ("woerter", '("Code", CODE), ', ""), ("woerter", '("Heilaussage", HEIL), ', ""), ("woerter", ', ("Heilaussage", MUSTER)', ""),
    ("shopname", "if re.search", "if False and re.search"), ("marke", "if marke:", "if False:"), ("wasser", "UHR.search(n + \" \" + ware) or ", ""), ("wasser", "not WASSER_BELEG.search(quellen)", "False"), ("menge", "if m and", "if False and"),
    ("zahl", "if fehlt and", "if False and"), ("gruppe", "if m and", "if False and"), ("material", "if m and", "if False and"), ("seo_fremd", "if st.strip() in", "if True or st.strip() in"), ("seo_satz", " and norm(alt) not in norm(neu)", ""), ("seo_satz", "elif re.search", "elif False and re.search"),
    ("alt_fremd", " and nz(s.group(1)) == nz(alt)", ""), ("seo_beide", '"description": seo["description"]', ""), ("rueck_titel", 'p.get("title") != titel', "False"), ("rueck_handle", 'p.get("handle") != vor["handle"]', "False"),
    ("rueck_seo", "if (s.get", "if False and (s.get"), ("rueck_seotext", "if (s.get", "if False and (s.get"), ("rueck_alt", "if any", "if False and any"), ("trust", "ohne_bausteine(t)", "t"),
    ("live_alt", ' or p["title"] != alt', ""), ("aktiv", 'p["status"] != "ACTIVE"', "False"), ("pod", "pid in sperr or ", ""), ("pod", 'any(POD.match(t) for t in p["tags"])', "False"), ("regeln", "if f:", "if False:"),
    ("dublette_export", "if aktive", "if False and aktive"), ("dublette_export", " - {pid}", ""), ("dublette_datei", "if vergeben", "if False and vergeben"), ("dublette_live", "if any", "if False and any"), ("trocken", "if not scharf", "if False"),
    ("sicherung", '"sicherung.jsonl"', '"woanders.jsonl"'), ("ledger", "led,", '"/dev/null",'), ("abbruch", ">= 5", ">= 500"), ("nur", "if nur and", "if False and"), ("zurueck_live", ' or p["title"] != s["neu"]', ""),
    ("zurueck_seo", ' and (ls.get("description") or "") == s["seo_neu"]["description"]', ""), ("zurueck_trocken", "if not scharf", "if False"), ("wache_warn", "if n or", "if False or"), ("wache_warn", "or alter_h > 48", "")]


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
        with tempfile.TemporaryDirectory(prefix="einwm_") as d:
            p = os.path.join(d, "einwort_titel.py")
            os.makedirs(os.path.join(d, "data")); open(os.path.join(d, "data", "einwort_regel.json"), "w").write(json.dumps(REGEL))
            open(p, "w", encoding="utf-8").write("\n".join(zl) + trenn + rest)
            r = subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=HIER, PYTHONDONTWRITEBYTECODE="1", TMPDIR=d))
        if (r.returncode != 0) != bool(marke) or "Selbsttest einwort_titel" not in r.stdout:
            print("✗ Mutation", marke or "(unverändert)", a[:40], "→", r.returncode, r.stderr[-200:]); schlecht += 1
    print(f"Mutationsprobe: {len(MUTATIONEN) + 1 - schlecht}/{len(MUTATIONEN) + 1} ok")
    return 1 if schlecht else 0


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    if "--mutation" in a:
        return mutation()
    from seo_autopilot import gql
    if "--wache" in a:
        return wache(gql)
    scharf = os.environ.get("SCHARF") == "1"
    os.makedirs(ORDNER, exist_ok=True)
    fh = open("/tmp/einwort_titel.lock", "a")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("Ein anderer Lauf schreibt gerade — Ende"); return 3
    if "--zurueck" in a:
        nur = set(a[a.index("--nur") + 1].split(",")) if "--nur" in a else None
        print("ZURÜCK", "SCHARF" if scharf else "TROCKEN", zurueck(gql, ORDNER, scharf, nur)); return 0
    if "--schreiben" in a and len(a) > a.index("--schreiben") + 1:
        zeilen = lies_jsonl(a[a.index("--schreiben") + 1])
        quellen = [p for p in glob.glob(os.path.join(ORDNER, "live_titel.jsonl")) + [EXPORT] if os.path.exists(p)]
        frisch = max(quellen, key=os.path.getmtime) if quellen else None
        if not frisch or time.time() - os.path.getmtime(frisch) > 36 * 3600:
            print("ABBRUCH: kein Titel-Export jünger als 36 h (Dubletten-Schutz blind)"); return 3
        aktive = {}
        for r in export_lesen(frisch):
            aktive.setdefault(norm(r["title"]), set()).add(r["id"])
        if len(aktive) < 20000:
            print(f"ABBRUCH: Export unplausibel klein ({len(aktive)})"); return 3
        daten = {d["id"]: d for d in lies_jsonl(os.path.join(ORDNER, "daten.jsonl"))}
        z = schreiben(zeilen, gql, aktive, daten, ORDNER, scharf, float(os.environ.get("LAUFZEIT", "55")), int(os.environ.get("MAX", "100000")), ausnahmen())
        print("FERTIG", "SCHARF" if scharf else "TROCKEN", f"{len(zeilen)} Zeilen:", z, "— «rest» > 0: nochmals starten" if z.get("rest") else ""); return 1 if z.get("fehler") else 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
