#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""uhren_wasser_beleg.py — Wasseraussagen bei Uhren nur mit Wert aus dem CJ-Datenblatt (16.12.2026, Folgeaufgabe #114).

BEFUND (Bulk 16.12., 2'225 aktive Produkte mit Tag `uhren`): 1'184 tragen eine positive Wasseraussage («wasserdicht», «wasserfest»,
«zum Schwimmen», «hält kurzem Untertauchen stand» …), 536 davon ohne irgendeinen Wert. Quelle: die Groq-Texte der CJ-Importer
(«Wasserdicht für den Alltag», Titel «Wasserdichte Quarzuhr …») — CJ schreibt «Waterproof» in fast jeden Uhren-Produktnamen.

REGEL (automation/data/uhren_wasser_regel.json, dieselbe Datei nutzt der Importer cj_copy_prompt.mjs wasserSicher):
  Zustand je Uhr = Wert aus dem Datenblatt: (1) Faktenblock «Produktdetails» (cj_specs.mjs, aus dem CJ-Datenblatt) oder
  (2) CJ product/query (description + productNameEn), Ergebnis im Cache dropship/_uhren_wasser_cj.json.
    wert ≤ 30 m (≤ 3 ATM) → «laut Herstellerangabe … spritzwassergeschützt, nicht zum Schwimmen, Duschen oder Tauchen»
    wert 31–99 m          → «… bei Regen und beim Händewaschen, nicht zum Schwimmen oder Tauchen»
    wert ≥ 100 m          → «… zum Schwimmen geeignet, nicht zum Tauchen»  (Schwimmen nur ab 10 ATM)
    IPxx                  → «Schutzart IPxx … spritzwassergeschützt im Alltag, nicht zum Schwimmen oder Tauchen»
    ja ohne Wert          → «spritzwassergeschützt im Alltag; einen Prüfwert nennt der Hersteller nicht …»
    nein / nichts         → Aussage raus + ehrlicher Satz «nennt keinen Wasserschutz / nicht wasserdicht … ablegen»
  Freitext-Aussagen (Titel, SEO-Titel/-Text, Absätze, Stichpunkte) fallen: Attribut weg («Die wasserdichte Uhr» → «Die Uhr»),
  sonst Satz bzw. Stichpunkt weg; EIN Absatz mit Marke <!-- lx-wasser-1612 --> sagt den Datenblatt-Stand. Die Faktenblock-Zeilen
  von cj_specs bleiben (sie sind der Beleg); «Wasserdicht: ja» dort → «spritzwassergeschützt im Alltag (kein Prüfwert angegeben)».
  Bleibt nach dem Plan irgendwo eine Aussage stehen oder wird ein Titel unsauber → Produkt NICHT geschrieben, im Bericht gelistet.

  python3 automation/uhren_wasser_beleg.py --selbsttest
  python3 automation/uhren_wasser_beleg.py --messen                       # Bulk, zählt (Wächter-Zeile «UHREN-WASSER: …»), schreibt nichts
  python3 automation/uhren_wasser_beleg.py --wache                        # wie --messen, für taegliche_pruefungen (⚠️ + Exit 1 bei Rest, fail-closed)
  python3 automation/uhren_wasser_beleg.py --lauf [--max-cj 560]          # Trockenlauf: Plan + Beispiele, CJ-Abfragen nur mit CJ=1
  CJ=1 SCHARF=1 python3 automation/uhren_wasser_beleg.py --lauf --max-cj 560 [--deckel N]
  SCHARF=1 python3 automation/uhren_wasser_beleg.py --zurueck             # stellt aus dropship/_uhren_wasser_vor_1612/ wieder her (nur unveränderte)
"""
import hashlib
import html as htmlmod
import json
import os
import re
import sys
import time
import urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
REGEL = json.load(open(os.path.join(HIER, "data", "uhren_wasser_regel.json"), encoding="utf-8"))
UHR = re.compile(REGEL["uhr"], re.I)
ZUBEHOER = re.compile(REGEL["zubehoer"], re.I)   # 17.12.: Uhrenarmband/-box ≠ Uhr


def ist_uhr(titel):
    return bool(UHR.search(titel or "")) and not ZUBEHOER.search(titel or "")
ANSPRUCH = re.compile(REGEL["anspruch"], re.I)
VERNEINT = re.compile(REGEL["verneint"], re.I)
KEIN = re.compile(REGEL["kein_anspruch"], re.I)
ATTR_WEG = re.compile(REGEL["attribut_weg"], re.I)
TITEL_WEG = [(re.compile(a, re.I), b) for a, b in REGEL["titel_weg"]]
SATZ_WEG = [(re.compile(a, re.I), b) for a, b in REGEL["satz_weg"]]
ANSPRUCH_FR = re.compile(REGEL["anspruch_fr"], re.I)
VERNEINT_FR = re.compile(REGEL["verneint_fr"], re.I)
KAPUTT = [re.compile(a, re.I) for a in REGEL.get("satz_kaputt", [])]


def kaputt(n, min_woerter=3):
    """Prüfer 16.12.: bearbeiteter Satz grammatisch zerbrochen («Die Uhr somit ideal», «ist bis 30 m verfügt», «Robustes, Design»)?"""
    t = klartext(n)
    return len(t.split()) < min_woerter or any(rx.search(t) for rx in KAPUTT)

MARKE = "<!-- lx-wasser-1612 -->"
MARKE_ALT = "<!-- ls-wasser-0612 -->"
CACHE = os.path.join(REPO, "dropship", "_uhren_wasser_cj.json")
# 17.12.: zusätzlich eine Zeile je CJ-Abfrage (sofort geschrieben) — ein Neustart mitten im Lauf verliert nichts mehr
CJ_LEDGER = os.path.join(REPO, "dropship", "_uhren_wasser_cj.tsv")
SICHER_DIR = os.path.join(REPO, "dropship", "_uhren_wasser_vor_1612")
VORHER_JSONL = os.path.join(REPO, "dropship", "uhren-wasser-" + time.strftime("%d%m", time.gmtime()), "vorher.jsonl")
LEDGER = os.path.join(REPO, "dropship", "_uhren_wasser_1612.tsv")
BERICHT = os.path.join(REPO, "dropship", "UHREN-WASSER-1612.md")
EXPORT = os.environ.get("UHREN_EXPORT", "/tmp/uhren_wasser_export.jsonl")
JA_BLOCK = "spritzwassergeschützt im Alltag (kein Prüfwert angegeben)"


# ---------------------------------------------------------------- Erkennen
def klartext(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def anspruch(text, fr=False):
    """Positive Wasseraussagen in einem Klartext (Verneinungen und Stil-Wörter wie «Taucher-Stil» abgezogen)."""
    t = (VERNEINT_FR if fr else VERNEINT).sub(" ", text or "")
    if not fr:
        t = KEIN.sub(" ", t)
    return [m.group(0) for m in (ANSPRUCH_FR if fr else ANSPRUCH).finditer(t)]


def meter_aus(text):
    """Kleinster Wert in Metern aus «30M», «30 meters», «3ATM», «5 bar» (None, wenn keiner)."""
    werte = []
    for m in re.finditer(r"(?<![\d.])(\d{1,3})\s?(m|meters?|metres?|meter)\b", text, re.I):
        werte.append(int(m.group(1)))
    for m in re.finditer(r"(?<![\d.])(\d{1,2})\s?(atm|bar)\b", text, re.I):
        werte.append(int(m.group(1)) * 10)
    werte = [w for w in werte if 10 <= w <= 300]
    return min(werte) if werte else None


CJ_WASSER = r"water\s?-?(proof|resist)|swim\s?-?proof"   # 17.12. Prüfer: «Black (50m swimproof)» galt sonst als «nichts»


def cj_wasser(d):
    """CJ product/query-Daten → {'art': wert|ip|ja|nein|keine, 'm', 'ip', 'quelle', 'beleg'}. Reine Funktion."""
    desc = d.get("description") or ""
    zeilen = [klartext(z) for z in re.split(r"<br\s*/?>|</p>|</li>|\n", desc)]
    name = d.get("productNameEn") or ""
    nein = ja = False
    werte, ips, beleg = [], [], []
    for z in zeilen:
        if not z:
            continue
        m = re.match(r"^\s*([^:：]{2,40})[:：]\s*(.+)$", z)
        if m and re.search(CJ_WASSER, m.group(1), re.I):
            v = m.group(2).strip().lower()
            beleg.append(z[:80])
            if re.match(r"^(no\b|none|not|non[\s-]?waterproof|without)", v):
                nein = True
                continue
            w = meter_aus(v)
            ip = re.search(r"\bip\s?x?\d{1,2}\b", v, re.I)
            if w:
                werte.append(w)
            elif ip:
                ips.append(ip.group(0).upper().replace(" ", ""))
            elif re.search(r"yes|life|daily|splash|waterproof|water resist|rain", v):
                ja = True
            continue
        if re.search(CJ_WASSER, z, re.I):
            # freie Zeile «30M waterproof», «Waterproof depth 50 meters», «Life waterproof»
            if re.search(r"\bnot\s+water|\bnon[\s-]?waterproof", z, re.I):
                nein = True; beleg.append(z[:80]); continue
            w = meter_aus(z)
            if w:
                werte.append(w); beleg.append(z[:80])
            elif re.search(r"\bip\s?x?\d{2}\b", z, re.I):
                ips.append(re.search(r"\bip\s?x?\d{2}\b", z, re.I).group(0).upper().replace(" ", "")); beleg.append(z[:80])
            else:
                ja = True; beleg.append(z[:80])
    quelle = "Datenblatt"
    if not (nein or werte or ips or ja) and re.search(CJ_WASSER, name, re.I):
        quelle = "Produktname"
        w = meter_aus(name)
        if w:
            werte.append(w)
        else:
            ja = True
        beleg.append(name[:80])
    if nein:
        return {"art": "nein", "quelle": quelle, "beleg": beleg[:3]}
    if werte:
        return {"art": "wert", "m": min(werte), "quelle": quelle, "beleg": beleg[:3]}
    if ips:
        return {"art": "ip", "ip": sorted(ips)[0], "quelle": quelle, "beleg": beleg[:3]}
    if ja:
        return {"art": "ja", "quelle": quelle, "beleg": beleg[:3]}
    return {"art": "keine", "quelle": "Datenblatt", "beleg": []}


def block_zustand(html):
    """Zustand aus dem cj_specs-Faktenblock (<div class="ls-produktdetails">) oder None."""
    m = re.search(r'<div class="ls-produktdetails">.*?</div>', html or "", re.S)
    if not m:
        return None
    zeilen = {k.strip().rstrip(":").strip(): klartext(v) for k, v in
              re.findall(r"<li>\s*<strong>([^<]*?)</strong>\s*(.*?)</li>", m.group(0), re.S)}
    if "Wasserdicht" in zeilen and zeilen["Wasserdicht"].lower().startswith("nein"):
        return {"art": "nein", "quelle": "Faktenblock"}
    if "Wasserdichtigkeit" in zeilen:
        w = meter_aus(zeilen["Wasserdichtigkeit"])
        if w:
            return {"art": "wert", "m": w, "quelle": "Faktenblock"}
    if "Wasserdicht" in zeilen:
        v = zeilen["Wasserdicht"]
        ip = re.search(r"\bIPX?\d{2}\b", v)
        if ip:
            return {"art": "ip", "ip": ip.group(0), "quelle": "Faktenblock"}
        if v.lower() in ("ja", JA_BLOCK.lower()):
            return {"art": "ja", "quelle": "Faktenblock"}
    return None


# ---------------------------------------------------------------- Sätze
def _atm(m):
    a = m / 10
    return str(int(a)) if a == int(a) else str(a).replace(".", ",")


def satz_de(z):
    a = z["art"]
    if a == "wert":
        m = z["m"]
        kopf = f"Wasserschutz: {_atm(m)} ATM ({m} m) laut Herstellerangabe."
        if m <= 30:
            return kopf + " Das heisst: spritzwassergeschützt im Alltag, nicht zum Schwimmen, Duschen oder Tauchen."
        if m < 100:
            return kopf + " Das heisst: geschützt bei Regen und beim Händewaschen, nicht zum Schwimmen oder Tauchen."
        return kopf + " Das heisst: zum Schwimmen geeignet, nicht zum Tauchen."
    if a == "ip":
        return f"Wasserschutz: Schutzart {z['ip']} laut Herstellerangabe. Spritzwassergeschützt im Alltag, nicht zum Schwimmen oder Tauchen."
    if a == "ja":
        return ("Wasserschutz: spritzwassergeschützt im Alltag. Einen Prüfwert (ATM oder Meter) nennt der Hersteller nicht – "
                "trage die Uhr deshalb nicht beim Schwimmen, Duschen oder Tauchen.")
    if a == "nein":
        return "Wasserschutz: Diese Uhr ist laut Hersteller nicht wasserdicht. Leg sie vor dem Händewaschen, Duschen oder Schwimmen ab."
    return "Wasserschutz: Für diese Uhr nennt der Hersteller keinen Wasserschutz. Leg sie vor dem Händewaschen, Duschen oder Schwimmen ab."


def satz_fr(z):
    a = z["art"]
    if a == "wert":
        m = z["m"]
        kopf = f"Protection contre l'eau : {_atm(m)} ATM ({m} m) selon le fabricant."
        if m <= 30:
            return kopf + " Elle résiste aux éclaboussures au quotidien, mais pas à la natation, à la douche ni à la plongée."
        if m < 100:
            return kopf + " Elle résiste à la pluie et au lavage des mains, mais pas à la natation ni à la plongée."
        return kopf + " Elle convient à la natation, mais pas à la plongée."
    if a == "ip":
        return f"Protection contre l'eau : indice {z['ip']} selon le fabricant. Résiste aux éclaboussures au quotidien, mais pas à la natation ni à la plongée."
    if a == "ja":
        return ("Protection contre l'eau : résiste aux éclaboussures au quotidien. Le fabricant n'indique aucune valeur (ATM ou mètres) – "
                "ne la portez donc pas pour nager, vous doucher ou plonger.")
    if a == "nein":
        return "Protection contre l'eau : selon le fabricant, cette montre n'est pas étanche. Retirez-la avant de vous laver les mains, de vous doucher ou de nager."
    return "Protection contre l'eau : le fabricant n'indique aucune protection. Retirez-la avant de vous laver les mains, de vous doucher ou de nager."


# ---------------------------------------------------------------- Umschreiben
def titel_neu(t):
    """Titel ohne Wasseraussage, oder None, wenn das nicht sauber geht."""
    if not anspruch(t):
        return t
    if re.search(r"tauch", t, re.I) and not KEIN.search(t):
        return None                                    # «Taucheruhr»: Warenwort, nur von Hand
    n = t
    for rx, neu in TITEL_WEG:
        n = rx.sub(neu, n)
    n = re.sub(r"\s{2,}", " ", n)
    n = re.sub(r"\s+([,·])", r"\1", n)
    n = re.sub(r"([,·–&])\s*([,·–&])+", r"\1", n)
    n = re.sub(r"^[\s,·–&-]+|[\s,·–&-]+$", "", n)
    n = re.sub(r"\(\s*\)", "", n).strip()
    n = re.sub(r"(?<=\w)- (?!(und|oder|bzw|bis)\b)(?=\w)", "-", n)
    if n and n[0].islower():
        n = n[0].upper() + n[1:]
    if anspruch(n) or len(n) < 8 or not UHR.search(n) and UHR.search(t):
        return None
    if re.search(r"\b(mit|für|und|aus|im|in)$", n, re.I):
        return None
    return n


def _saetze(inner):
    return re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ«\"„0-9])", inner)


def satz_saeubern(s, fr=False, min_woerter=3):
    """Satz ohne Aussage oder '' (Satz fällt). Erst Attribut weg, sonst ganzer Satz."""
    if not anspruch(klartext(s), fr):
        return s
    if not fr:
        n = ATTR_WEG.sub("", s)
        for rx, neu in SATZ_WEG:
            if not anspruch(klartext(n)):
                break
            n = rx.sub(neu, n)
        n = n.strip()
        if n != s.strip() and klartext(n) and not anspruch(klartext(n)) and not kaputt(n, min_woerter):
            return n[0].upper() + n[1:] if n and n[0].islower() and s.strip()[:1].isupper() else n
    return ""


def html_neu(h, zustand, fr=False, erzwingen=False):
    """→ (neues HTML, geändert?, offene Treffer). Faktenblock und Marken-Absätze bleiben; Freitext wird gesäubert; ein Satz kommt dazu."""
    h = h or ""
    schutz = []

    def merken(m):
        schutz.append(m.group(0))
        return f"\x00{len(schutz) - 1}\x00"
    # Faktenblock (Beleg) und unsere eigenen Absätze schützen; «Wasserdicht: ja» im Block wird zur ehrlichen Formulierung
    def block(m):
        schutz.append(re.sub(r"(<strong>Wasserdicht:</strong>\s*)ja(\s*</li>)", r"\g<1>" + JA_BLOCK + r"\g<2>", m.group(0)))
        return f"\x00{len(schutz) - 1}\x00"
    h = re.sub(r'<div class="ls-produktdetails">.*?</div>', block, h, flags=re.S)
    hatte_marke = MARKE in h
    h = re.sub(re.escape(MARKE) + r"\s*<p>.*?</p>", "", h, flags=re.S)          # alter eigener Satz → wird neu gesetzt
    h = re.sub(re.escape(MARKE_ALT) + r"\s*<p>.*?</p>", lambda m: merken(m), h, flags=re.S)
    vorher = h

    def li(m):
        if not anspruch(klartext(m.group(1)), fr):
            return m.group(0)
        if not fr and not re.search(r"<", m.group(1)):
            n = satz_saeubern(m.group(1).strip(), min_woerter=1)
            if n and len(klartext(n)) >= 4:
                return m.group(0).replace(m.group(1), n[0].upper() + n[1:])
        return ""
    h = re.sub(r"<li[^>]*>(.*?)</li>\s*", li, h, flags=re.S)
    h = re.sub(r"(<h[34][^>]*>[^<]*</h[34]>\s*)?<ul[^>]*>\s*</ul>", "", h)

    def kopf(m):
        # Zwischentitel der neueren Texte («Farben und Wasserschutz», «Glas, Krone und Wasserschutz», «Schutz gegen Wasser, aber kein Tauchgerät»):
        # Wasser-Teil weg, Rest bleibt; bleibt nichts, fällt der Titel.
        txt = klartext(m.group(2))
        if not re.search(r"wasser|tauch|schwimm|étanch|\beau\b|natation|plong", txt, re.I):
            return m.group(0)
        if re.search(r",\s*aber\b|, mais\b", txt, re.I):
            return ""
        teile = [t.strip() for t in re.split(r",\s*|\s+und\s+|\s+et\s+", txt) if t.strip()]
        rest = [t for t in teile if not re.search(r"wasser|tauch|schwimm|étanch|\beau\b|natation|plong", t, re.I)]
        if not rest:
            return ""
        neu = rest[0] if len(rest) == 1 else ", ".join(rest[:-1]) + (" et " if fr else " und ") + rest[-1]
        return f"{m.group(1)}{neu[0].upper() + neu[1:]}{m.group(3)}"
    h = re.sub(r"(<h[2-5][^>]*>)(.*?)(</h[2-5]>)", kopf, h, flags=re.S)

    def p(m):
        auf, inner, zu = m.group(1), m.group(2), m.group(3)
        if not anspruch(klartext(inner), fr):
            return m.group(0)
        if re.search(r"<(a|img|ul|div|table)\b", inner, re.I):
            return m.group(0)                          # bleibt offen → Prüfung unten meldet es
        teile = [satz_saeubern(s, fr) for s in _saetze(inner)]
        neu = " ".join(t for t in teile if t.strip()).strip()
        return f"{auf}{neu}{zu}" if klartext(neu) else ""
    h = re.sub(r"(<p[^>]*>)(.*?)(</p>)", p, h, flags=re.S)
    geaendert = h != vorher
    # Rest: Text ausserhalb von p/li (z. B. h3, td, loser Text)
    rest = anspruch(klartext(re.sub(r"\x00\d+\x00", " ", h)), fr)
    satz = (satz_fr if fr else satz_de)(zustand)
    block = schutz_block_hat_wert = False
    if any('ls-produktdetails' in s for s in schutz):
        block = True
    # Satz setzen: wenn Freitext gesäubert wurde, der Zustand nicht positiv belegt ist oder ein alter eigener Satz da war
    braucht = geaendert or hatte_marke or erzwingen
    if braucht:
        neu_p = f"{MARKE}<p>{satz}</p>"
        anker = re.search(r"<h3[^>]*>\s*(Das zeichnet|Ce qui)", h)
        if anker:
            h = h[:anker.start()] + neu_p + h[anker.start():]
        elif "\x00" in h and any('ls-produktdetails' in s for s in schutz):
            i = next(k for k, s in enumerate(schutz) if 'ls-produktdetails' in s)
            h = h.replace(f"\x00{i}\x00", neu_p + f"\x00{i}\x00", 1)
        else:
            # vor den Schluss-Kästen (👉 Passt dazu, 📖 Ratgeber, 🛡️ Sorglos, 🛍️ …), sonst ans Ende
            k = re.search(r"<(p|div)[^>]*>\s*(<[^>]+>\s*)*(👉|📖|🛡️|🛍️)", h)
            h = h[:k.start()] + neu_p + h[k.start():] if k else h + neu_p
    for i, s in enumerate(schutz):
        h = h.replace(f"\x00{i}\x00", s)
    return h, True, rest


def plan(p, zustand):
    """Produkt (title, descriptionHtml, seo, translations) + Zustand → Änderungsplan oder ('offen', Grund)."""
    alt_html = p.get("descriptionHtml") or ""
    neu_html, _, rest = html_neu(alt_html, zustand)
    if rest:
        return None, f"Text: offen {sorted(set(x.lower() for x in rest))[:3]}"
    t = titel_neu(p["title"])
    if t is None:
        return None, f"Titel nicht sauber: {p['title']}"
    seo = p.get("seo") or {}
    st_alt, sd_alt = seo.get("title") or "", seo.get("description") or ""
    st = titel_neu(st_alt) if st_alt else st_alt
    if st is None:
        st = st_alt.replace(p["title"], t) if p["title"] in st_alt else None
        if st is None or anspruch(st):
            return None, f"SEO-Titel nicht sauber: {st_alt}"
    sd = " ".join(x for x in (satz_saeubern(s) for s in _saetze(sd_alt)) if x.strip()) if sd_alt else sd_alt
    if sd_alt and anspruch(sd_alt) and len(sd) < 50:
        sd = (t + " bei LuxeStyle – Schweizer Online-Shop. 30 Tage Rückgabe.") if not anspruch(t) else ""
    neu = {"title": t, "descriptionHtml": neu_html, "seo": {"title": st, "description": sd}}
    fr = {}
    tr = {x["key"]: x["value"] for x in (p.get("translations") or [])}
    de_geaendert = {"title": t != p["title"], "body_html": neu_html != alt_html, "meta_title": st != st_alt, "meta_description": sd != sd_alt}
    for key in ("title", "body_html", "meta_title", "meta_description"):
        v = tr.get(key)
        if not v:
            continue
        if not anspruch(klartext(v), fr=True):
            if key == "body_html" and MARKE in neu_html and MARKE not in v:
                fr[key] = html_neu(v, zustand, fr=True, erzwingen=True)[0]     # FR bekommt denselben Datenblatt-Satz
            elif de_geaendert[key]:
                fr[key] = v                                                    # FR war sauber: neu registrieren (sonst «veraltet»)
            continue
        if key == "body_html":
            nv, _, r = html_neu(v, zustand, fr=True, erzwingen=MARKE in neu_html)
            if r:
                return None, f"FR-Text offen {r[:2]}"
        else:
            nv = " ".join(x for x in (satz_saeubern(s, fr=True) for s in _saetze(v)) if x.strip())
            nv = re.sub(r"(?i)\s*[,–-]?\s*(étanche|résistant à l'eau)\s*", " ", nv).strip(" ,–-") if anspruch(nv, True) else nv
            if anspruch(nv, True) or len(nv) < 8:
                return None, f"FR {key} nicht sauber"
        fr[key] = nv
    neu["fr"] = fr
    return neu, None


def zustand_fuer(p, cj_cache):
    """Faktenblock zuerst — ausser «Wasserdicht: ja», während der Freitext einen Wert nennt: dann hat cj_specs die Tiefe vermutlich
    nicht erkannt (Schlüssel unbekannt) und das Datenblatt entscheidet (sonst stünde «kein Prüfwert» neben einer echten Angabe)."""
    h = p.get("descriptionHtml") or ""
    z = block_zustand(h)
    frei = klartext(re.sub(r'<div class="ls-produktdetails">.*?</div>', " ", h, flags=re.S)) + " " + p.get("title", "")
    if z and not (z["art"] == "ja" and meter_aus(frei)):
        return z
    return cj_cache.get(p["id"])


def braucht_cj(p):
    return block_zustand(p.get("descriptionHtml")) is None


# ---------------------------------------------------------------- Shopify / CJ
def gql(q, v=None):
    from kaufwille_zeile import gql as g
    return g(q, v)


def bulk_export(ziel=EXPORT):
    from bulk_laden import bulk_laden
    q = ('{products(query:"status:active tag:uhren"){edges{node{id handle title descriptionHtml seo{title description} '
         'variants(first:3){edges{node{sku}}} translations(locale:"fr"){key value}}}}}')
    d = gql('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}', {"q": q})
    if d["bulkOperationRunQuery"]["userErrors"]:
        raise RuntimeError(str(d["bulkOperationRunQuery"]["userErrors"])[:200])
    bid = d["bulkOperationRunQuery"]["bulkOperation"]["id"]
    for _ in range(240):
        time.sleep(5)
        n = gql('query($id:ID!){node(id:$id){... on BulkOperation{status url errorCode}}}', {"id": bid})["node"]
        if n["status"] not in ("CREATED", "RUNNING"):
            break
    if n["status"] != "COMPLETED" or not n.get("url"):
        raise RuntimeError(f"Bulk {n['status']} {n.get('errorCode')}")
    if not bulk_laden(n["url"], ziel):
        raise RuntimeError("Bulk-Datei nicht geladen")
    return lesen(ziel)


def lesen(pfad):
    P, ordnung = {}, []
    for z in open(pfad, encoding="utf-8"):
        r = json.loads(z)
        if "handle" in r:
            r["skus"] = []
            P[r["id"]] = r; ordnung.append(r["id"])
        elif "sku" in r and r.get("__parentId") in P:
            P[r["__parentId"]]["skus"].append(r["sku"])
    return [P[i] for i in ordnung]


_K2_LETZT = [0.0]


def cj_konto2(url):
    """17.12.: CJ-Zusatzkonto 2 (/tmp/cj_konten_token.json['2'], 50k Punkte/Tag, product/query 1000/Tag — wie cj_specs_backfill CJ_KONTO=2).
    Eigener Takt (≥ 1,5 s), nicht cj_takt (das gehört dem Hauptkonto, dessen Punkte die Grind-Runner leeren). None = nicht erreicht.
    SystemExit bei 16900500 (Punkte leer) — der Lauf stoppt dann die Abfragen und plant mit dem, was da ist."""
    import urllib.request
    import urllib.error
    from cj_stecker_pruefen import CTX
    tk = json.load(open("/tmp/cj_konten_token.json"))["2"]["accessToken"]
    for i in range(6):
        warte = _K2_LETZT[0] + 1.5 - time.time()
        if warte > 0:
            time.sleep(warte)
        _K2_LETZT[0] = time.time()
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"CJ-Access-Token": tk}), context=CTX, timeout=40).read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(3 + 3 * i); continue
            return None
        except Exception:  # noqa: BLE001
            time.sleep(2 + 2 * i); continue
        if d.get("code") == 1600200 or "QPS" in str(d.get("message", "")):
            time.sleep(3 + 3 * i); continue
        if d.get("code") == 16900500:
            raise SystemExit("PAUSE: CJ-Konto 2 Punkte erschoepft (16900500)")
        return d
    return None


def cj_abfragen(p):
    """→ Zustand-dict, {'art':'keine', 'grund':'nicht gefunden'} oder None (nicht erreicht → kein Urteil).
    CJ_KONTO=2 → Zusatzkonto (cj_konto2), sonst Hauptkonto über cj_takt."""
    from cj_sku import abfrage
    if os.environ.get("CJ_KONTO") == "2":
        cj = cj_konto2
    else:
        from cj_stecker_pruefen import cj
    for sku in p.get("skus") or []:
        a = abfrage(sku)
        if not a:
            continue
        f, w = a
        d = cj(f"https://developers.cjdropshipping.com/api2.0/v1/product/query?{f}={urllib.parse.quote(w, safe='')}")
        if d is None:
            return None
        if d.get("code") == 200 and d.get("data"):
            z = cj_wasser(d["data"])
            z["pid"] = d["data"].get("pid")
            return z
        return {"art": "keine", "quelle": "CJ", "grund": f"CJ {d.get('code')} {str(d.get('message'))[:40]}", "beleg": []}
    return {"art": "keine", "quelle": "keine CJ-SKU", "grund": "keine CJ-SKU", "beleg": []}


M_U = '''mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'''
Q_R = '''query($id:ID!){ product(id:$id){ title descriptionHtml seo{ title description } } }'''
Q_T = '''query($id:ID!){ translatableResource(resourceId:$id){ translatableContent{ key digest locale } } }'''
M_T = '''mutation($id:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$id, translations:$t){ userErrors{ field message } } }'''


def pruefsumme(d):
    return hashlib.sha1(json.dumps([d["title"], d["descriptionHtml"], d["seo"]["title"], d["seo"]["description"]],
                                   ensure_ascii=False).encode()).hexdigest()[:16]


def schreiben(p, neu):
    os.makedirs(SICHER_DIR, exist_ok=True)
    gid = p["id"]; nr = gid.rsplit("/", 1)[1]
    vorher = {"id": gid, "handle": p["handle"], "title": p["title"], "descriptionHtml": p["descriptionHtml"],
              "seo": p.get("seo") or {}, "translations": p.get("translations") or []}
    nachher = {"title": neu["title"], "descriptionHtml": neu["descriptionHtml"], "seo": neu["seo"]}
    vorher["nachher_pruefsumme"] = pruefsumme(nachher)
    jetzt = gql(Q_R, {"id": gid})["product"]
    jetzt["seo"] = {"title": (jetzt.get("seo") or {}).get("title") or "", "description": (jetzt.get("seo") or {}).get("description") or ""}
    if pruefsumme(jetzt) != pruefsumme({"title": p["title"], "descriptionHtml": p["descriptionHtml"],
                                        "seo": {"title": (p.get("seo") or {}).get("title") or "", "description": (p.get("seo") or {}).get("description") or ""}}):
        return "übersprungen: seit dem Export verändert"
    json.dump(vorher, open(os.path.join(SICHER_DIR, f"{nr}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    os.makedirs(os.path.dirname(VORHER_JSONL), exist_ok=True)
    with open(VORHER_JSONL, "a", encoding="utf-8") as f:   # 17.12.: zusätzlich eine Zeile je Schreibvorgang (Tagessicherung)
        f.write(json.dumps(dict(vorher, zeit=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())), ensure_ascii=False) + "\n")
    r = gql(M_U, {"p": {"id": gid, "title": neu["title"], "descriptionHtml": neu["descriptionHtml"],
                        "seo": {"title": neu["seo"]["title"], "description": neu["seo"]["description"]}}})["productUpdate"]
    if r["userErrors"]:
        return f"Fehler {r['userErrors']}"
    if neu.get("fr"):
        dig = {c["key"]: c["digest"] for c in gql(Q_T, {"id": gid})["translatableResource"]["translatableContent"]}
        tr = [{"locale": "fr", "key": k, "value": v, "translatableContentDigest": dig[k]} for k, v in neu["fr"].items() if k in dig]
        e = gql(M_T, {"id": gid, "t": tr})["translationsRegister"]["userErrors"] if tr else []
        if e:
            return f"FR-Fehler {e}"
    zur = gql(Q_R, {"id": gid})["product"]
    zur["seo"] = {"title": (zur.get("seo") or {}).get("title") or "", "description": (zur.get("seo") or {}).get("description") or ""}
    if pruefsumme(zur) != vorher["nachher_pruefsumme"]:
        return "Rücklesen weicht ab"
    return "ok"


def zurueck():
    n = 0
    for f in sorted(os.listdir(SICHER_DIR)):
        v = json.load(open(os.path.join(SICHER_DIR, f), encoding="utf-8"))
        jetzt = gql(Q_R, {"id": v["id"]})["product"]
        jetzt["seo"] = jetzt.get("seo") or {"title": "", "description": ""}
        if pruefsumme(jetzt) != v["nachher_pruefsumme"]:
            print(f"  übersprungen (seither verändert): {v['handle']}"); continue
        if os.environ.get("SCHARF") == "1":
            gql(M_U, {"p": {"id": v["id"], "title": v["title"], "descriptionHtml": v["descriptionHtml"],
                            "seo": {"title": v["seo"].get("title") or "", "description": v["seo"].get("description") or ""}}})
        n += 1
    print(f"{n} Produkte {'zurückgesetzt' if os.environ.get('SCHARF') == '1' else 'würden zurückgesetzt (SCHARF=1)'}")


# ---------------------------------------------------------------- Lauf
def einordnen(produkte, cache):
    """→ dict Gruppe → [Produkte]; Gruppen: kein_anspruch, keine_uhr, ok, plan, offen, wartet_cj."""
    g = {k: [] for k in ("kein_anspruch", "keine_uhr", "plan", "offen", "wartet_cj", "unveraendert")}
    for p in produkte:
        t = " ".join([p["title"], klartext(p.get("descriptionHtml")), (p.get("seo") or {}).get("title") or "",
                      (p.get("seo") or {}).get("description") or ""])
        t_ohne_block = " ".join([p["title"], klartext(re.sub(r'<div class="ls-produktdetails">.*?</div>|' + re.escape(MARKE) + r"\s*<p>.*?</p>|"
                                + re.escape(MARKE_ALT) + r"\s*<p>.*?</p>", " ", p.get("descriptionHtml") or "", flags=re.S)),
                                 (p.get("seo") or {}).get("title") or "", (p.get("seo") or {}).get("description") or ""])
        block_ja = bool(re.search(r"<strong>Wasserdicht:</strong>\s*ja\s*</li>", p.get("descriptionHtml") or ""))
        if not anspruch(t_ohne_block) and not block_ja:
            g["kein_anspruch"].append(p); continue
        if not ist_uhr(p["title"]):
            g["keine_uhr"].append(p); continue
        z = zustand_fuer(p, cache)
        if z is None:
            g["wartet_cj"].append(p); continue
        neu, grund = plan(p, z)
        if neu is None:
            p["_grund"] = grund; g["offen"].append(p); continue
        if neu["title"] == p["title"] and neu["descriptionHtml"] == p["descriptionHtml"] and neu["seo"]["title"] == ((p.get("seo") or {}).get("title") or "") \
                and neu["seo"]["description"] == ((p.get("seo") or {}).get("description") or "") and not neu["fr"]:
            g["unveraendert"].append(p); continue
        p["_neu"], p["_z"] = neu, z
        g["plan"].append(p)
    return g


def cache_laden():
    try:
        c = json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        c = {}
    try:  # Ledger gewinnt (jüngste Zeile je Produkt); Spalte 5 = Zustand als JSON
        for z in open(CJ_LEDGER, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) >= 5 and f[1].startswith("gid://"):
                try:
                    c[f[1]] = json.loads(f[4])
                except ValueError:
                    pass
    except OSError:
        pass
    return c


def cj_ledger_schreiben(p, z):
    with open(CJ_LEDGER, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{p['id']}\t{p['handle']}\t{z.get('art')}\t"
                f"{json.dumps(z, ensure_ascii=False)}\n")


def lauf(argv):
    max_cj = int(argv[argv.index("--max-cj") + 1]) if "--max-cj" in argv else 0
    deckel = int(argv[argv.index("--deckel") + 1]) if "--deckel" in argv else 10 ** 6
    scharf = os.environ.get("SCHARF") == "1"
    produkte = lesen(EXPORT) if os.environ.get("UHREN_EXPORT_VORHANDEN") == "1" and os.path.exists(EXPORT) else bulk_export()
    cache = cache_laden()
    g = einordnen(produkte, cache)
    # CJ für wartende: zuerst die ohne jeden Wert im Text, dann die mit Textwert (unbelegt)
    warten = sorted(g["wartet_cj"], key=lambda p: bool(meter_aus(klartext(p.get("descriptionHtml")) + " " + p["title"])))
    if os.environ.get("CJ") == "1" and max_cj:
        n = 0
        for p in warten:
            if n >= max_cj:
                break
            try:
                z = cj_abfragen(p); n += 1
            except SystemExit as e:  # 17.12.: CJ-Punkte leer (16900500) — Abfragen stoppen, Gefundenes trotzdem planen/schreiben
                print(f"  CJ-Abfragen gestoppt nach {n}: {e}", flush=True)
                break
            if z is None:
                continue
            cache[p["id"]] = z
            cj_ledger_schreiben(p, z)
            if n % 25 == 0:
                json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
                print(f"  CJ {n}/{min(max_cj, len(warten))}", flush=True)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        g = einordnen(produkte, cache)
    arten = {}
    for p in g["plan"]:
        k = p["_z"]["art"] + ("" if p["_z"]["art"] != "wert" else ("≤30" if p["_z"]["m"] <= 30 else ("<100" if p["_z"]["m"] < 100 else "≥100")))
        arten[k] = arten.get(k, 0) + 1
    print(f"{len(produkte)} aktive Uhren-Produkte · ohne Aussage {len(g['kein_anspruch'])} · Plan {len(g['plan'])} {arten} · "
          f"unverändert {len(g['unveraendert'])} · offen {len(g['offen'])} · wartet auf CJ {len(g['wartet_cj'])} · keine Uhr {len(g['keine_uhr'])}")
    if not scharf:
        for p in g["plan"][:int(os.environ.get("ZEIGEN", "6"))]:
            n = p["_neu"]
            print(f"\n=== {p['handle']} [{p['_z']['art']} {p['_z'].get('m') or p['_z'].get('ip') or ''} {p['_z'].get('quelle')}]")
            if n["title"] != p["title"]:
                print(f"  Titel: {p['title']}  →  {n['title']}")
            print("  vorher:", klartext(p["descriptionHtml"])[:420])
            print("  nachher:", klartext(n["descriptionHtml"])[:420])
        for p in g["offen"][:15]:
            print(f"  OFFEN {p['handle']}: {p['_grund']}")
        return g
    ok = feh = 0
    with open(LEDGER, "a", encoding="utf-8") as led:
        for p in g["plan"][:deckel]:
            r = schreiben(p, p["_neu"])
            led.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{p['handle']}\t{p['_z']['art']}\t{p['_z'].get('m') or p['_z'].get('ip') or ''}\t{p['_z'].get('quelle')}\t{r}\n")
            ok += r == "ok"; feh += r != "ok"
            if r != "ok":
                print(f"  {p['handle']}: {r}")
    print(f"SCHARF: {ok} geschrieben und zurückgelesen, {feh} Fehler")
    rest = len(g["offen"]) + len(g["wartet_cj"]) + feh + max(0, len(g["plan"]) - deckel)
    print(f"UHREN-WASSER: {'⚠️ ' if rest else ''}{rest} von {len(produkte)} Uhren noch mit unbelegter Wasseraussage "
          f"(von Hand {len(g['offen'])}, wartet CJ {len(g['wartet_cj'])}, Fehler {feh})")
    bericht(g)
    return g


def bericht(g):
    z = [f"# Uhren: Wasseraussagen nur mit Datenblatt-Wert ({time.strftime('%d.%m.%Y %H:%M UTC', time.gmtime())})", "",
         "Werkzeug `automation/uhren_wasser_beleg.py`, Regel `automation/data/uhren_wasser_regel.json`.", "",
         f"- geschrieben (Plan): {len(g['plan'])}", f"- offen (von Hand): {len(g['offen'])}", f"- wartet auf CJ-Abfrage: {len(g['wartet_cj'])}",
         f"- Produkte mit Tag uhren, aber ohne Uhr im Titel (nicht angefasst): {len(g['keine_uhr'])}", "", "## Offen", ""]
    z += [f"- `{p['handle']}` — {p['_grund']}" for p in g["offen"]]
    z += ["", "## Keine Uhr im Titel (Armbänder, Tracker …)", ""] + [f"- `{p['handle']}` {p['title']}" for p in g["keine_uhr"]]
    open(BERICHT, "w", encoding="utf-8").write("\n".join(z) + "\n")


def messen():
    produkte = bulk_export()
    g = einordnen(produkte, cache_laden())
    offen = len(g["plan"]) + len(g["offen"]) + len(g["wartet_cj"])
    zeichen = "⚠️ " if offen else ""
    print(f"UHREN-WASSER: {zeichen}{offen} von {len(produkte)} Uhren mit unbelegter Wasseraussage (Plan {len(g['plan'])}, "
          f"von Hand {len(g['offen'])}, wartet CJ {len(g['wartet_cj'])})")
    return offen


def wache():
    """17.12.: täglicher Lesemodus für tools/taegliche_pruefungen.py (Art «wache»): eigener Bulk der aktiven Uhren, schreibt NICHTS
    (auch keinen Cache). ⚠️-Zeile, sobald eine aktive Uhr — auch ein Neuimport — eine Wasseraussage ohne Datenblatt-Beleg trägt
    (Plan, von Hand, wartet auf CJ). Fehler = «unklar» mit ⚠️ (fail-closed), nie «ok»."""
    try:
        produkte = bulk_export()
        g = einordnen(produkte, cache_laden())
    except Exception as e:  # noqa: BLE001
        print(f"⚠️ UHREN-WASSER: unklar ({type(e).__name__}: {str(e)[:80]})")
        return 2
    if len(produkte) < 500:
        print(f"⚠️ UHREN-WASSER: unklar (nur {len(produkte)} aktive Uhren im Export — erwartet > 2'000)")
        return 2
    offen = len(g["plan"]) + len(g["offen"]) + len(g["wartet_cj"])
    if offen:
        bsp = ", ".join(p["handle"] for p in (g["offen"] + g["plan"] + g["wartet_cj"])[:3])
        print(f"⚠️ UHREN-WASSER: {offen} von {len(produkte)} aktiven Uhren mit unbelegter Wasseraussage (Plan {len(g['plan'])}, "
              f"von Hand {len(g['offen'])}, wartet CJ {len(g['wartet_cj'])}) — z. B. {bsp}; Tageslauf fixer_keepalive arbeitet sie ab")
        return 1
    print(f"UHREN-WASSER: ok — {len(produkte)} aktive Uhren, jede Wasseraussage mit Datenblatt-Beleg (ohne Aussage {len(g['kein_anspruch'])}, "
          f"Armbänder ohne «Uhr» im Titel {len(g['keine_uhr'])} nicht geprüft)")
    return 0


# ---------------------------------------------------------------- Selbsttest
def selbsttest():
    f = 0

    def ok(b, was):
        nonlocal f
        if not b:
            f += 1; print("  FEHLER:", was)
    for s in REGEL["kanarien_kein_anspruch"]:
        ok(not anspruch(s), f"kein Anspruch: {s}")
    for s in REGEL["kanarien_anspruch"]:
        ok(bool(anspruch(s)), f"Anspruch: {s}")
    # CJ-Datenblatt
    ok(cj_wasser({"description": "<p>Waterproof: Yes<br>Waterproof performance: 30M<br>Movement: Quartz</p>"}) ["m"] == 30, "30M")
    ok(cj_wasser({"description": "Water resistance: 3ATM"})["m"] == 30, "3ATM = 30 m")
    ok(cj_wasser({"description": "Waterproof Depth: 50 meters"})["m"] == 50, "50 meters")
    ok(cj_wasser({"description": "Waterproof: No<br>Waterproof performance: 30M"})["art"] == "nein", "No schlägt 30M")
    ok(cj_wasser({"description": "Waterproof: Life waterproof"})["art"] == "ja", "Life waterproof = ja")
    ok(cj_wasser({"description": "Style: Casual", "productNameEn": "Mens Waterproof Luminous Watch"})["art"] == "ja", "nur Name → ja")
    ok(cj_wasser({"description": "Style: Casual", "productNameEn": "Mens 30M Waterproof Watch"}) == {"art": "wert", "m": 30, "quelle": "Produktname", "beleg": ["Mens 30M Waterproof Watch"]}, "Name mit 30M")
    ok(cj_wasser({"description": "Style: Casual<br>Dial diameter: 40mm", "productNameEn": "Quartz Watch"})["art"] == "keine", "nichts → keine")
    ok(cj_wasser({"description": "Waterproof grade: IP68"})["art"] == "ip", "IP68")
    ok(cj_wasser({"description": "Dial diameter: 40mm<br>Strap length: 24cm"})["art"] == "keine", "40mm/24cm sind keine Wassertiefe")
    ok(cj_wasser({"description": "Waterproof: 100M"})["m"] == 100, "100M")
    # Prüfer 16.12.: zerbrochene Sätze nach dem Ausschneiden fallen ganz (Funde aus dem ersten SCHARF-Lauf)
    for kaputt_satz in ("Die Uhr ist wasserdicht und somit der ideale Begleiter für jeden Tag.",
                        "Sie ist wasserdicht und daher perfekt für den täglichen Gebrauch.",
                        "Die Uhr ist täglich wasserdicht und kann beim Händewaschen getragen werden.",
                        "Die Uhr ist bis 30 m wasserdicht und verfügt über eine Leuchtfunktion.",
                        "Sie ist IP68 wasserdicht und somit bestens für den Alltag geeignet.",
                        "Die Uhr kann dauerhaft im Wasser getragen werden.",
                        "Die Uhr ist wasserdicht und in verschiedenen Farbvarianten erhältlich.",
                        "Das wasserdichte Gehäuse das Zifferblatt wird durch ein Saphirglas geschützt.",
                        "Diese modische Uhr hat ein wasserdichtes Design.".replace("hat ein ", "").replace("Diese modische Uhr ", "") ):
        ok(satz_saeubern(kaputt_satz) == "", f"zerbrochen → Satz fällt: {kaputt_satz}")
    ok(satz_saeubern("Die Uhr ist wasserdicht und verfügt über eine Leuchtfunktion.") == "Die Uhr verfügt über eine Leuchtfunktion.", "ist wasserdicht und verfügt → bleibt sauber")
    h_li = html_neu("<ul><li>Wasserdichtes Design</li><li>Robustes, wasserdichtes Design</li><li>Wasserdichtes Design für den Alltag</li></ul>", {"art": "ja"})[0]
    ok("<li>Design</li>" not in h_li and "Robustes, Design" not in h_li and "Design für den Alltag" in h_li, "Stichpunkt-Stummel fallen")
    ok(titel_neu("Wasserdichte Sport- und Freizeituhr mit Mesh-Armband") == "Sport- und Freizeituhr mit Mesh-Armband", "Ergänzungsstrich bleibt")
    # Sätze
    ok("nicht zum Schwimmen" in satz_de({"art": "wert", "m": 30}) and "3 ATM (30 m)" in satz_de({"art": "wert", "m": 30}), "Satz 30 m")
    ok("zum Schwimmen geeignet" in satz_de({"art": "wert", "m": 100}), "Satz 100 m")
    ok("spritzwassergeschützt im Alltag, nicht zum Schwimmen, Duschen" in satz_de({"art": "wert", "m": 30}), "Satz 30 m = Spritzwasser")
    ok(meter_aus("Waterproof: 0M") is None and meter_aus("Waterproof: 999M") is None and meter_aus("5 bar") == 50, "Wertebereich 10–300 m")
    ok("nicht zum Schwimmen" in satz_de({"art": "wert", "m": 50}), "Satz 50 m: kein Schwimmen")
    for z in ({"art": "wert", "m": 30}, {"art": "ja"}, {"art": "nein"}, {"art": "keine"}, {"art": "ip", "ip": "IP68"}, {"art": "wert", "m": 50}):
        ok("nicht zum Schwimmen" in satz_de(z) or "Schwimmen ab" in satz_de(z) or "beim Schwimmen" in satz_de(z), f"eigener Satz warnt vor dem Schwimmen: {z}")
        ok("nager" in satz_fr(z) or "natation" in satz_fr(z), f"FR-Satz warnt vor dem Schwimmen: {z}")
    # Titel
    for a, b in [("Wasserdichte Quarzuhr für Erwachsene", "Quarzuhr für Erwachsene"), ("Herren Sport-Quarzuhr, wasserdicht", "Herren Sport-Quarzuhr"),
                 ("Retro-Sportuhr für Herren, wasserdicht, leuchtend", "Retro-Sportuhr für Herren, leuchtend"),
                 ("Quarz-Uhr mit Lederarmband, 30 m wasserdicht", "Quarz-Uhr mit Lederarmband"), ("Business-Quarzuhr mit 30-m-Wasserschutz", "Business-Quarzuhr"),
                 ("Multifunktionaler Quartz-Wasserdichter Business-Armbanduhr", "Multifunktionaler Quartz-Business-Armbanduhr"),
                 ("Herren-Sportuhr wasserdicht & leuchtend", "Herren-Sportuhr leuchtend"), ("Herrenuhr, Automatik, wasserdicht, Kalender", "Herrenuhr, Automatik, Kalender"),
                 ("Quarz-Uhr mit Luminanz & Wasserdicht", "Quarz-Uhr mit Luminanz"), ("Wasserdichte Quarz-Uhr 30 m", "Quarz-Uhr"),
                 ("Uhr für Männer und Frauen – Wasserfest 30 m", "Uhr für Männer und Frauen"), ("Herren Quarzuhr, 30M wasserdicht, leuchtend", "Herren Quarzuhr, leuchtend"),
                 ("Butterfly-Clip Stahlarmband Herren-Wasseruhr Leuchtfunktion", "Butterfly-Clip Stahlarmband Herren-Uhr Leuchtfunktion"),
                 ("Tourbillon \"Water Ghost\" Automatikuhr für Herren", "Tourbillon \"Water Ghost\" Automatikuhr für Herren"),
                 ("Vintage Wassertröpfchen Armbanduhren Quarz", "Vintage Wassertröpfchen Armbanduhren Quarz"),
                 # 17.12. echte Fälle: «und» blieb hängen / nackte Tiefe blieb stehen
                 ("Sportuhr mit Chronograph und wasserdichtem Edelstahlarmband", "Sportuhr mit Chronograph und Edelstahlarmband"),
                 ("Wasserdichte Quarz-Uhr 30 m, 54 mm, Metallgehäuse", "Quarz-Uhr, 54 mm, Metallgehäuse"),
                 ("Herrenuhr 30 mm Edelstahl", "Herrenuhr 30 mm Edelstahl")]:
        ok(titel_neu(a) == b, f"Titel «{a}» → «{titel_neu(a)}» (soll «{b}»)")
    ok(titel_neu("Solar Taucheruhr aus Edelstahl") is None, "Taucheruhr nur von Hand")
    # 17.12.: Zubehör mit «uhr» im Titel ist keine Uhr (echte Fälle aus dem Lauf 17.12.: Band bekam sonst «trage die Uhr nicht beim Schwimmen»)
    for t_ in ("Sportliches Taucher-Uhrenarmband aus Silikon", "Silikonarmband für Taucheruhren", "Armband für Smartwatch", "Uhrenbox für 6 Uhren"):
        ok(not ist_uhr(t_), f"Zubehör ist keine Uhr: {t_}")
    for t_ in ("Quarzuhr mit Milanaise-Armband für Damen", "Herrenuhr mit Lederarmband", "Damenuhr mit Armbändern", "Smartwatch mit Silikonarmband"):
        ok(ist_uhr(t_), f"Uhr bleibt Uhr: {t_}")
    # 17.12.: Datenblatt-Formen aus dem CJ-Lauf 17.12. (echte Zeilen)
    ok(cj_wasser({"description": "[Watch Waterproof] :30ATM"}).get("m") == 300, "«[Watch Waterproof] :30ATM» = 300 m")
    ok(cj_wasser({"description": "Water Resistance: Yes"})["art"] == "ja", "«Water Resistance: Yes» = ja ohne Wert")
    ok(cj_wasser({"description": "Its large dial ensures clear readability, while its water resistance makes it suitable for everyday wear."})["art"] == "ja", "Fliesstext «water resistance» = ja ohne Wert")
    ok(cj_wasser({"description": "Please note: the life is waterproof. It cannot be worn for swimming, bathing"})["art"] == "ja", "«life is waterproof» = ja")
    ok(cj_wasser({"description": "Water resistance: 10ATM watch"}).get("m") == 100, "«10ATM watch» = 100 m")
    ok(cj_wasser({"description": "Color: Black (50m swimproof), Army Green (50m swimproof)"}).get("m") == 50, "«50m swimproof» = 50 m (Prüfer 17.12.)")
    ok(titel_neu("Lumenwasserfeste Quarz-Uhr") is None, "Kompositum ohne Bindestrich → von Hand")
    # HTML
    h = ('<p>Diese Uhr hat ein Quarzwerk. Die wasserdichte Herrenuhr leuchtet im Dunkeln. Sie ist bis 30 Meter wasserdicht und hält kurzem Untertauchen stand.</p>'
         '<h3>Das zeichnet es aus</h3><ul><li>Quarzwerk</li><li>Wasserdicht für den Alltag</li></ul>'
         '<div class="ls-produktdetails"><!--ls-feed-details--><h4>Produktdetails</h4><ul><li><strong>Wasserdichtigkeit:</strong> 30 m (nur spritzwassergeschützt, nicht zum Schwimmen)</li></ul></div>')
    z = block_zustand(h)
    ok(z == {"art": "wert", "m": 30, "quelle": "Faktenblock"}, f"Faktenblock-Zustand {z}")
    n, _, rest = html_neu(h, z)
    ok(not rest, "kein Rest")
    ok("Die Herrenuhr leuchtet im Dunkeln." in n, "Attribut weg, Satz bleibt")
    ok("Untertauchen" not in n and "<li>Wasserdicht" not in n, "Übertreibung und Stichpunkt weg")
    ok(n.count(MARKE) == 1 and n.index(MARKE) < n.index("Das zeichnet"), "eigener Satz genau einmal vor «Das zeichnet es aus»")
    ok("30 m (nur spritzwassergeschützt" in n, "Faktenblock bleibt")
    n2, _, _ = html_neu(n, z)
    ok(n2 == n, "idempotent")
    pj = {"id": "x", "title": "Uhr", "descriptionHtml": '<p>Bis 30 m wasserdicht.</p><div class="ls-produktdetails"><ul><li><strong>Wasserdicht:</strong> ja</li></ul></div>'}
    ok(zustand_fuer(pj, {}) is None and zustand_fuer(pj, {"x": {"art": "wert", "m": 30}})["m"] == 30, "Block «ja» + Textwert → Datenblatt fragen")
    hj = '<p>Schlicht.</p><div class="ls-produktdetails"><ul><li><strong>Wasserdicht:</strong> ja</li></ul></div>'
    nj, _, _ = html_neu(hj, block_zustand(hj))
    ok(JA_BLOCK in nj and "<strong>Wasserdicht:</strong> ja<" not in nj, "Block «ja» → ehrliche Formulierung")
    hn = '<p>Leicht und wasserdicht.</p><ul><li>Leuchtzeiger</li></ul>'
    nn, _, r = html_neu(hn, {"art": "keine"})
    ok(not r and "keinen Wasserschutz" in nn and "Leicht und wasserdicht" not in nn, "nichts belegt → Satz weg, ehrlicher Satz")
    hx = '<p>Ohne Wasser.</p><p>Diese Uhr ist nicht wasserdicht.</p>'
    ok(html_neu(hx, {"art": "keine"})[0] == hx, "verneinte Aussage bleibt unberührt")
    for a_, b_ in [("Sie ist wasserdicht und verfügt über Leuchtzeiger.", "Sie verfügt über Leuchtzeiger."),
                   ("Das Gehäuse ist robust und wasserdicht, während das Mineralglas schützt.", "Das Gehäuse ist robust, während das Mineralglas schützt."),
                   ("Die Uhr ist bis 30 Meter wasserdicht.", ""), ("Dank ihrer Wasserdichtigkeit ist sie perfekt fürs Schwimmen geeignet.", "")]:
        ok(satz_saeubern(a_) == b_, f"Satz «{a_}» → «{satz_saeubern(a_)}»")
    nl, _, _ = html_neu("<ul><li>Wasserdicht und leuchtende Zeigeranzeige</li><li>Quarzwerk, wasserdicht</li><li>Wasserdicht bis 30 m</li></ul>", {"art": "keine"})
    ok("<li>Leuchtende Zeigeranzeige</li>" in nl and "<li>Quarzwerk</li>" in nl and "30 m" not in nl, f"Stichpunkte: {nl}")
    hk = ('<h4>Glas, Krone und Wasserschutz</h4><p>Mineralglas. Beim Wasserschutz sind 30 m angegeben.</p><h4>Schutz gegen Wasser, aber kein Tauchgerät</h4>'
          '<p>Die Uhr ist bis 30 M wasserresistent.</p><h4>Leuchten und Wasser</h4><p>Leuchtzeiger.</p>')
    nk, _, r = html_neu(hk, {"art": "wert", "m": 30})
    ok(not r and "<h4>Glas und Krone</h4>" in nk and "Tauchgerät" not in nk and "<h4>Leuchten</h4>" in nk and "<p></p>" not in nk, f"Zwischentitel: {nk}")
    # Plan: SEO
    p = {"id": "gid://shopify/Product/1", "title": "Wasserdichte Quarzuhr für Damen", "descriptionHtml": hn,
         "seo": {"title": "Wasserdichte Quarzuhr für Damen | LuxeStyle CH", "description": "Wasserdichte Quarzuhr für Damen bei LuxeStyle. 30 Tage Rückgabe."}, "translations": []}
    neu, grund = plan(p, {"art": "keine"})
    ok(neu and neu["title"] == "Quarzuhr für Damen" and neu["seo"]["title"] == "Quarzuhr für Damen | LuxeStyle CH"
       and neu["seo"]["description"].startswith("Quarzuhr für Damen bei LuxeStyle"), f"Plan SEO {neu and neu['seo']} {grund}")
    # FR
    pf = dict(p, translations=[{"key": "body_html", "value": "<p>Montre légère et étanche.</p><ul><li>Étanche 30 m</li></ul>"}])
    neu, grund = plan(pf, {"art": "wert", "m": 30})
    ok(neu and "étanche" not in neu["fr"]["body_html"].lower().replace("n'est pas étanche", "") and "selon le fabricant" in neu["fr"]["body_html"], f"FR {neu and neu['fr']} {grund}")
    print(f"Selbsttest: {'OK' if not f else f'{f} FEHLER'}")
    return f


def mutationen():
    """Mutationsprobe: jede Mutation muss den Selbsttest rot machen."""
    import subprocess
    quelle = open(__file__, encoding="utf-8").read()
    proben = [
        ("if m <= 30:", "if m <= 3:"),
        ("if m < 100:", "if m < 10:"),
        ('if nein:\n        return {"art": "nein"', 'if False:\n        return {"art": "nein"'),
        ("t = KEIN.sub(\" \", t)", "t = t"),
        ("werte = [w for w in werte if 10 <= w <= 300]", "werte = [w for w in werte if 0 <= w]"),
        ("        n = ATTR_WEG.sub(\"\", s)", "        n = s"),
        ("        for rx, neu in SATZ_WEG:", "        for rx, neu in []:"),
        ("and not ZUBEHOER.search(titel or \"\")", ""),
        ("for m in re.finditer(r\"(?<![\\d.])(\\d{1,2})\\s?(atm|bar)\\b\", text, re.I):", "for m in []:"),
    ]
    tot = 0
    for a, b in proben:
        if a not in quelle:
            print("  Probe passt nicht:", a[:50]); continue
        pfad = os.path.join(HIER, "_mut_uhren_wasser.py")
        open(pfad, "w", encoding="utf-8").write(quelle.replace(a, b, 1))
        r = subprocess.run([sys.executable, pfad, "--selbsttest"], capture_output=True, text=True, cwd=HIER)
        os.remove(pfad)
        rot = "FEHLER" in r.stdout or r.returncode != 0   # 17.12.: Absturz (KeyError) zählt als rot
        tot += rot
        print(f"  {'gefangen' if rot else 'ÜBERLEBT'}: {a[:50]}")
    print(f"Mutationen: {tot}/{len(proben)} gefangen")
    return len(proben) - tot


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(1 if selbsttest() else 0)
    if "--mutationen" in a:
        sys.exit(1 if mutationen() else 0)
    if "--messen" in a:
        messen(); sys.exit(0)
    if "--wache" in a:
        sys.exit(wache())
    if "--zurueck" in a:
        zurueck(); sys.exit(0)
    if "--lauf" in a:
        lauf(a); sys.exit(0)
    print(__doc__)
