#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ratgeber_versprechen_wache.py — Rabattcodes und Produkt-Versprechen in Blog-Artikeln (Ratgeber + Magazin, DE + FR) (17.12.2026).

ANLASS (gemessen 17.12.): Artikel werben mit Codes, die es nicht mehr gibt (PAPA25, SUMMER15, BUNDLE20 abgelaufen — ein Code, der im Warenkorb
«ungültig» meldet, ist der schnellste Kaufabbruch), und schreiben verlinkten Produkten Eigenschaften zu, die auf der Produktseite nicht stehen
(«Geschenkbox», «UV400», «Saphirglas», «50 m wasserdicht»). Vorbild/Struktur: ratgeber_preise_wache.py.

REGEL A — Rabattcodes (rein: `codes_finden()`, `codes_bewerten()`):
  · Ein Wort ist ein Code, wenn es (a) ein Shop-Code ist (alle codeDiscountNodes, jeder Status) oder (b) code-artig ist (GROSS+Ziffern, ≥4 Zeichen)
    UND in Code-Kontext steht («Code X», «Gutschein X», «Rabattcode X», «code promo X», «avec le code X», <code>X</code>).
  · gültig = existiert, Status ACTIVE, nicht abgelaufen (endsAt > jetzt). Prozent/Betrag direkt beim Code (Satz, ≤45 Zeichen) muss stimmen;
    «ab CHF X» im selben Satz muss die Mindestbestellung sein (sonst Grenzfall).
  · ungültig → der Satz mit dem Code fällt weg (bzw. der ganze Block, wenn er nur aus diesem Satz besteht). Ist der Satz ein reiner Spar-Aufruf
    («Mit Code X sparst du N %…») und nennt das Feld WELCOME10 noch nicht, wird er durch den echten Satz mit WELCOME10 (ACTIVE, 10 %) ersetzt.
    Falsche Prozentzahl bei gültigem Code → Zahl ersetzt.
REGEL B — Produkt-Versprechen (rein: `versprechen_finden()`, `versprechen_bewerten()`):
  · Behauptung im selben Abschnitt wie ein Produktlink, im selben Satz (Abstand ≤ 220 Zeichen, kein Satzende dazwischen) oder in einer kurzen
    Karte/Listenzeile mit genau EINEM Produkt: wasserdicht/wasserfest/«N m»/«N ATM»/«IPXn», UV400, Geschenkbox, Saphir(glas), 316L, Echtleder.
  · Beleg = Titel + Beschreibung (inkl. Faktenblock) + Text-Metafelder + Variantentitel des verlinkten Produkts. Zahl muss stimmen
    (ATM/bar ×10 = m); «wasserdicht» ohne Zahl braucht wasserdicht/wasserfest/IPX5–8/≥5 ATM im Produkt; Gegenbeleg (Mineralglas, PU-/Kunstleder,
    «nicht wasserdicht», «spritzwassergeschützt») schlägt jeden Treffer.
  · Unbelegt → chirurgisch abschwächen oder entfernen (nur die Behauptung, nie eine neue einsetzen); kein passendes Muster → Grenzfall (Hand).
  · Versand/Lieferzeit (artikelweit): Gratis-Versand-Schwelle muss CHF 50 sein, Versandpreis darunter CHF 4.90; Lieferzeit bei einem Produktlink
    10–20 Werktage, bei Ware ab Schweizer Lager (Tag ch-lager/profil-ch-lager/schweiz-versand, SKU fortura…) 1–3 Werktage; eine allgemeine
    CH-Lieferzusage ohne «je nach Artikel» ausser 10–20 / 2–3 = Grenzfall (Hand).

  python3 automation/ratgeber_versprechen_wache.py              Trockenlauf: Befunde + geplante Änderungen (schreibt nichts)
  SCHARF=1 python3 automation/ratgeber_versprechen_wache.py     schreibt body/summary (articleUpdate) + FR derselben Felder (translationsRegister
                                                                mit frischem Digest; nur wo FR existiert und vorher nicht outdated war)
                                                                Sicherung vorher: dropship/ratgeber-versprechen-1712/vorher.json
  python3 automation/ratgeber_versprechen_wache.py --wache      eine Zeile «RATGEBER-VERSPRECHEN: ok — …» / «⚠️ RATGEBER-VERSPRECHEN: …»
                                                                (Exit 0 / 2 = Befund / 3 = unklar); liest nur
  python3 automation/ratgeber_versprechen_wache.py --selbsttest Kanarien aus echten Fällen + Mutationsprobe (kein Netz)
"""
import datetime
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ratgeber_preise_wache as RP  # noqa: E402  (Abschnitte, Produktlinks, Artikel laden — dieselbe Zerlegung wie die Preis-Wache)

SICHERUNG = os.path.join(REPO, "dropship", "ratgeber-versprechen-1712", "vorher.json")
BUENDEL = 25
WARN = "⚠️"
ERSATZ_CODE = "WELCOME10"
ERSATZ_SATZ = {"de": "Mit Code WELCOME10 sparst du 10 % auf deine erste Bestellung.",
               "fr": "Avec le code WELCOME10, tu économises 10 % sur ta première commande."}
SCHWELLE = 50
VERSANDPREIS = 4.90

# ---------------------------------------------------------------- Teil A: Rabattcodes (rein)

CODEWORT = re.compile(r"(?<![\w/\-.#@])([A-Z][A-Z0-9]{2,19}[0-9][A-Z0-9]*|[A-Z][A-Z0-9]{3,19})(?![\w\-/@])")
CODE_KONTEXT = re.compile(r"(?:\bcodes?|gutschein(?:code)?|rabattcode|promocode|coupon|code promo|code de réduction|avec le code|mit dem code|mit code)"
                          r"\s*[:=«\"„]?\s*(?:<[^>]{0,80}>\s*)*$", re.I)
SATZGRENZE = re.compile(r"(?<=[a-z0-9äöüé%)»\"])[.!?](?=\s|$|<|\")|(?<=\s)[·—–|](?=\s)|[\"]")
PROZENT = re.compile(r"[-−–]?\s?(\d{1,2})\s?%|(\d{1,2})\s?(?:Prozent|pour\s?cent)", re.I)
BETRAG = re.compile(r"CHF\s?(\d{1,3})(?:[.,](?:\d{2}|-))?\s*(?:Rabatt|Nachlass|de réduction)", re.I)
MIND = re.compile(r"\b(?:ab|dès|à partir de)\s+(?:einem Bestellwert von\s+)?CHF\s?(\d{1,4})(?:[.,]\d{2})?", re.I)
SPAR_SATZ = re.compile(r"^\s*(?:💡\s*)?(?:Pro-Tipp:\s*)?(?:Mit (?:dem )?Code|Avec le code)\s+[A-Z0-9]+,?\s+(?:sparst du|spar(?:e|t)|tu économises|économise[sz]?)"
                       r"(?:\s+(?:nochmals|zusätzlich|encore))?\s+[-−]?\d{1,2}\s?%[^.!?]{0,60}[.!?]?\s*$", re.I)


def _jetzt():
    return datetime.datetime.now(datetime.timezone.utc)


def code_gueltig(info, jetzt=None):
    """info = {status, endsAt, startsAt, prozent, betrag, mindest} oder None → (gültig, grund)."""
    if info is None:
        return False, "gibt es nicht"
    if info.get("status") != "ACTIVE":
        return False, "Status %s" % info.get("status")
    j = jetzt or _jetzt()
    if info.get("endsAt"):
        try:
            if datetime.datetime.fromisoformat(info["endsAt"].replace("Z", "+00:00")) <= j:
                return False, "abgelaufen %s" % info["endsAt"][:10]
        except ValueError:
            pass
    return True, "ok"


def _satz(html, p, e, a, b):
    """Satzgrenzen um [p,e) innerhalb des Abschnitts [a,b) — nur Text ausserhalb von Tags zählt. → (s0, s1)."""
    s0 = a
    for m in SATZGRENZE.finditer(html, a, p):
        if not RP._in_tag(html, m.start()):
            s0 = m.end()
    s1 = b
    for m in SATZGRENZE.finditer(html, e, b):
        if not RP._in_tag(html, m.start()):
            s1 = m.end() if m.group(0) in ".!?" else m.start()
            break
    return s0, s1


def codes_finden(html, shop_codes):
    """Rein. → Liste {pos, ende, code, abschnitt(a,b), satz(s0,s1), kontext}. shop_codes = Menge aller Shop-Codes (gross)."""
    funde = []
    for (a, b, tag) in RP.abschnitte(html):
        for m in CODEWORT.finditer(html, a, b):
            p, e, w = m.start(1), m.end(1), m.group(1)
            if RP._in_tag(html, p):
                continue
            vor = html[max(a, p - 120):p]
            im_code_tag = bool(re.search(r"<code[^>]*>\s*$", vor, re.I))
            if w not in shop_codes and not ((CODE_KONTEXT.search(vor) or im_code_tag) and re.search(r"\d", w)):
                continue
            s0, s1 = _satz(html, p, e, a, b)
            funde.append({"pos": p, "ende": e, "code": w, "abschnitt": (a, b), "satz": (s0, s1),
                          "kontext": RP._text(html[max(a, p - 60):min(b, e + 60)])[:140]})
    return funde


def _block_nur_satz(html, s0, s1, a, b):
    """Besteht der Block [a,b) (ohne Tags) nur aus dem Satz [s0,s1)? → (start, ende) des ganzen Blocks inkl. Hülle, sonst None."""
    rest = RP._text(html[a:s0] + html[s1:b])
    if rest.strip(" .!?·—–-"):
        return None
    m = re.match(r"\s*<(p|li|h[1-6])\b[^>]*>", html[a:b], re.I)
    if not m:
        return None
    zu = re.search(r"</%s>" % m.group(1), html[a:], re.I)
    if not zu:
        return None
    return a + m.start(0) + (len(html[a:a + m.start(0)])), a + zu.end()


def codes_bewerten(html, codes_info, lang="de", jetzt=None):
    """Rein. codes_info = {CODE: info}. → (befunde, grenz, aend). aend = (start, ende, neu, beschreibung, art, schluessel)."""
    shop = set(codes_info)
    befunde, grenz, aend = [], [], []
    hat_ersatz = ERSATZ_CODE in html
    erledigt = set()
    for f in codes_finden(html, shop):
        info = codes_info.get(f["code"])
        ok, grund = code_gueltig(info, jetzt)
        s0, s1 = f["satz"]
        satz_txt = RP._text(html[s0:s1])
        if not ok:
            befunde.append((f, "%s %s" % (f["code"], grund)))
            if (s0, s1) in erledigt:
                continue
            erledigt.add((s0, s1))
            if re.search(r"<(?:a|img|script)\b", html[s0:s1], re.I) or s1 - s0 > 400:
                grenz.append((f, "Code %s (%s): Satz enthält Link/Bild oder ist lang — von Hand «%s»" % (f["code"], grund, satz_txt[:120])))
                continue
            ersatz = SPAR_SATZ.match(satz_txt) and not hat_ersatz and code_gueltig(codes_info.get(ERSATZ_CODE), jetzt)[0]
            if ersatz:
                vor = re.match(r"\s*", html[s0:s1]).group(0)
                neu = vor + ERSATZ_SATZ[lang]
                aend.append((s0, s1, neu, "%s (%s) → %s-Satz" % (f["code"], grund, ERSATZ_CODE), "code", ("code", f["code"], "ersetzt")))
                hat_ersatz = True
                continue
            blk = _block_nur_satz(html, s0, s1, *f["abschnitt"])
            if blk:
                aend.append((blk[0], blk[1], "", "%s (%s): Block entfernt «%s»" % (f["code"], grund, satz_txt[:80]), "code", ("code", f["code"], "weg")))
            else:
                st = s0
                while st > 0 and html[st - 1] in " \t\n":   # führenden Leerraum mitnehmen, damit kein Doppel-Leerzeichen bleibt
                    st -= 1
                if st == f["abschnitt"][0] or html[st - 1] == ">":
                    st = s0
                aend.append((st, s1, "", "%s (%s): Satz entfernt «%s»" % (f["code"], grund, satz_txt[:80]), "code", ("code", f["code"], "weg")))
            continue
        # gültig: Prozent/Betrag direkt beim Code, Mindestbestellung im Satz
        nah_html = html[f["ende"]:min(s1, f["ende"] + 120)]
        nah_vor = html[max(s0, f["pos"] - 60):f["pos"]]
        mp = PROZENT.search(RP.TAG_RE.sub(" ", nah_html[:120])) or PROZENT.search(RP.TAG_RE.sub(" ", nah_vor))
        if info.get("prozent") is not None:
            mp_n = None
            for m in PROZENT.finditer(nah_html):
                if not RP._in_tag(html, f["ende"] + m.start()) and len(RP._text(nah_html[:m.start()])) <= 45:
                    mp_n = m
                    break
            if mp_n:
                zahl = int(mp_n.group(1) or mp_n.group(2))
                soll = int(round(info["prozent"] * 100))
                if zahl != soll:
                    befunde.append((f, "%s: Text %d %% ≠ Shop %d %%" % (f["code"], zahl, soll)))
                    g = 1 if mp_n.group(1) else 2
                    st = f["ende"] + mp_n.start(g)
                    aend.append((st, st + len(mp_n.group(g)), str(soll), "%s %d %% → %d %%" % (f["code"], zahl, soll), "code",
                                 ("prozent", f["code"], soll)))
        elif info.get("betrag") is not None and mp:
            befunde.append((f, "%s ist ein Betrags-Code (CHF %.2f), Text nennt Prozent" % (f["code"], info["betrag"])))
            grenz.append((f, "%s: Betrags-Code mit Prozentangabe im Text — von Hand «%s»" % (f["code"], satz_txt[:120])))
        mm = MIND.search(RP._text(html[f["ende"]:s1]))
        if mm and info.get("mindest") is not None and abs(float(mm.group(1)) - info["mindest"]) > 0.01:
            befunde.append((f, "%s: Mindestbestellung Text CHF %s ≠ Shop CHF %.2f" % (f["code"], mm.group(1), info["mindest"])))
            grenz.append((f, "%s: Mindestbestellung im Text ≠ Shop — von Hand «%s»" % (f["code"], satz_txt[:120])))
    return befunde, grenz, aend


# ---------------------------------------------------------------- Teil B: Produkt-Versprechen (rein)

# Behauptung (im Artikel) — Gruppe «zahl» wo es eine gibt
ANSPRUCH = {
    "wasser": re.compile(r"(?P<wort>\b(?:wasserdicht|wasserfest|étanche)(?:e[rsnm]?|s)?\b)|(?P<zahl>\b\d{1,3})\s?(?P<einheit>ATM|bar)\b|"
                         r"\b(?:bis\s+)?(?P<zahl2>\d{2,3})\s?(?:m|Meter|mètres)\b(?=[^.<]{0,25}(?:wasser|étanch|Wasserdichtigkeit|water))|"
                         r"\bIP[X0-6]?(?P<ip>\d)\b", re.I),
    "uv400": re.compile(r"\bUV\s?-?400\b", re.I),
    "geschenkbox": re.compile(r"\b(?:Geschenk-?box(?:en)?|Geschenkverpackung|Geschenk-?schachtel|coffret[\s-]cadeau|boîte[\s-]cadeau|écrin)\b", re.I),
    "saphir": re.compile(r"\bsaphir\w*|\bsapphire\b", re.I),
    "316l": re.compile(r"\b316\s?L\b", re.I),
    "echtleder": re.compile(r"\b(?:Echtleder\w*|echte[nmsr]?\s+Leder\w*|Echt-Leder|Rindsleder\w*|Vollnarben\w*|cuir\s+véritable|cuir\s+de\s+vachette|véritable\s+cuir)", re.I),
}
BELEG = {
    "uv400": re.compile(r"UV\s?-?400|UV-?Schutz\s*400", re.I),
    "geschenkbox": re.compile(r"geschenk\s?-?(?:box|verpackung|schachtel|etui)|gift\s?box|Geschenkset|Schmuckkästchen|Schmuckbox|Etui|Schatulle|"
                              r"\bBox\b|coffret|boîte|écrin", re.I),
    "saphir": re.compile(r"saphir|sapphire", re.I),
    "316l": re.compile(r"316\s?L", re.I),
    "echtleder": re.compile(r"echtleder|echte[nmsr]?\s+leder|echt-leder|rindsleder|kuhleder|vollnarben|genuine\s+leather|cowhide|real\s+leather|"
                            r"cuir\s+véritable|vachette|spaltleder|top[\s-]grain|nappaleder|lammleder|ziegenleder|büffelleder", re.I),
}
GEGEN = {
    "saphir": re.compile(r"mineralglas|mineral\s+glass|acrylglas|hardlex", re.I),
    "echtleder": re.compile(r"\bPU[\s-]?(?:leder|leather)|kunstleder|vegan(?:es|em|er)?\s+leder|lederimitat|leder-?optik|faux\s+leather|similicuir|"
                            r"synthetic\s+leather|\bPU\b", re.I),
    "wasser": re.compile(r"nicht\s+wasserdicht|kein(?:en)?\s+wasserschutz|nicht\s+zum\s+(?:schwimmen|duschen)|non\s+étanche", re.I),
}
WASSER_JA = re.compile(r"wasserdicht|wasserfest|waterproof|étanche|\bIP[X0-6]?[5-8]\b|\b(?:[5-9]|\d{2})\s?ATM\b|\b(?:[5-9]|\d{2})\s?bar\b|\b(?:[5-9]\d|\d{3})\s?m\b", re.I)
WASSER_WERT = re.compile(r"\b(\d{1,3})\s?(ATM|bar)\b|\b(\d{2,3})\s?(?:m|Meter)\b|\bIP[X0-6]?(\d)\b", re.I)

# Abschwächen/Entfernen: Muster um die Behauptung (auf HTML ohne Tags dazwischen); Ersatz «» oder Gruppe. Reihenfolge = Vorrang.
FIX = {
    "wasser": [
        (r",?\s*(?:und\s+)?(?:bis\s+)?\d{2,3}\s?m(?:eter)?\s+(?:Wasserdichtigkeit|wasserdicht)", ""),
        (r"\s+(?:und|mit)\s+(?:bis\s+)?\d{2,3}\s?m(?:eter)?\s+Wasserdichtigkeit", ""),
        (r",?\s*\d{1,3}\s?(?:ATM|bar)\s+wasserdicht", ""),
        (r",?\s*wasserdicht\s+(?:bis\s+)?\d{1,3}\s?(?:m|ATM|bar)\b", ""),
        (r"\b(?:wasserdicht|wasserfest)e[rsnm]?\s+", ""),
        (r",\s*(?:wasserdicht|wasserfest)(?=[,.;)<])", ""),
        (r"\s+(?:wasserdicht|wasserfest)(?=\s)", ""),
        (r"\s+étanches?(?=[\s,.;)<])", ""),
        (r"\s+(?:und|sowie)\s+(?:wasserdicht|wasserfest)(?=[,.;)])", ""),
    ],
    "uv400": [
        (r"UV\s?-?400\s+polarisiert", "polarisiert, mit UV-Schutz", "UV", "de"),
        (r"UV\s?-?400(?:-Schutz|\s+Schutz)?", "UV-Schutz", "UV", "de"),    # «UV400-Schutz» → «UV-Schutz», wenn das Produkt UV-Schutz nennt
        (r"(?:protection\s+)?UV\s?-?400", "protection UV", "UV", "fr"),
        (r"\s+mit\s+UV\s?-?400(?:-Schutz)?(?=[\s.,;)<])", ""),
        (r",\s*UV\s?-?400(?:-Schutz)?(?=[,.;)<])", ""),
        (r"\s*·\s*UV\s?-?400(?:-Schutz)?", ""),
        (r"\s+avec\s+(?:protection\s+)?UV\s?-?400", ""),
        (r"(?<=[.!?]\s)UV\s?-?400(?:-Schutz)?\.\s*", ""),
        (r"\s*UV\s?-?400(?:-Schutz)?\.(?=\s|$|<)", "."),
    ],
    "geschenkbox": [
        (r",?\s+in\s+(?:einer\s+)?(?:edlen?|schönen?|hochwertigen?|eleganten?)?\s*Geschenk-?box\b", ""),
        (r",?\s+(?:inkl\.|inklusive|samt)\s+Geschenk-?box\b", ""),
        (r",?\s+mit\s+(?:edler\s+|schöner\s+)?Geschenk-?box\b", ""),
        (r",?\s+(?:dans\s+(?:un|une)\s+(?:élégant\s+|bel(?:le)?\s+)?(?:coffret|boîte)[\s-]cadeau(?:\s+élégant(?:e)?)?)", ""),
        (r",?\s+avec\s+(?:coffret|boîte)[\s-]cadeau", ""),
    ],
    "saphir": [
        (r"\s+mit\s+Saphirglas(?=[\s.,;)<])", ""),
        (r",?\s+Saphirglas,\s+das\s+sehr\s+kratzresistent\s+ist,\s*", " "),
        (r"Saphirglas,\s+das\s+sehr\s+kratzresistent\s+ist,\s*", ""),
        (r",\s*Saphirglas(?=[,.;)])", ""),
        (r"\s+avec\s+verre\s+saphir", ""),
    ],
    "316l": [
        (r"\b316\s?L[\s-](?=Edelstahl|edelstahl|acier)", ""),
        (r"\s+316\s?L\b", ""),
    ],
    "echtleder": [
        (r"\b(?:aus\s+)?Echtleder(?=\s*[,.;)·])", None),     # None = Grenzfall (Material ganz streichen verändert die Aussage)
    ],
}
LIEFER = re.compile(r"\b(\d{1,2})\s?[–-]\s?(\d{1,2})\s?(?:Werktage|Werktagen|Arbeitstage|Arbeitstagen|jours ouvrables|jours ouvrés)\b", re.I)
LIEFER_ALLG = re.compile(r"(?:Liefer|Versand|livraison|délai)[^.<\"]{0,60}?\b(\d{1,2})\s?[–-]\s?(\d{1,2})\s?(?:Werk|Arbeits)?(?:tage|tagen|jours)\b", re.I)
JE_NACH = re.compile(r"je nach (?:Artikel|Produkt)|selon l'article|selon le produit|\bbis\s+10\s?[–-]\s?20|Schweizer Lager|Druck auf Bestellung|"
                     r"Direktversand|entrepôt suisse|Akku|Produktionszeit|Bart|Trimmen", re.I)
GRATIS = re.compile(r"(?:gratis|kostenlos\w*|versandkostenfrei|Gratis-?Versand|Gratisversand(?:-Schwelle)?|livraison\s+(?:gratuite|offerte)|frais\s+de\s+port\s+offerts?)"
                    r"[^.<\"]{0,30}?\b(?:ab|dès|de|von|à partir de)\s+(?:einem Bestellwert von\s+)?CHF\s?(\d{1,3}(?:[.,]\d{2})?)", re.I)
VERSANDPREIS_RE = re.compile(r"(?:Versand(?:pauschale|kosten)?(?:\s+in der Schweiz)?|sonst|frais de port|livraison)\s*(?:von\s+|:\s*|de\s+)?CHF\s?(\d{1,2}[.,]\d{2})", re.I)


def _produkt_text(info):
    return " ".join([info.get("titel") or "", RP._text(info.get("beschreibung") or ""), " ".join(info.get("meta") or []),
                     " ".join(info.get("varianten") or [])])


def beleg(art, gefunden, info):
    """Rein. art + Behauptungstext (match.group(0)) gegen Produktinfo → (belegt:bool, grund)."""
    if info is None:
        return True, "produkt fehlt"          # tote Links prüft tote_produktlinks_umleiten.py
    t = _produkt_text(info)
    if art in GEGEN and GEGEN[art].search(t) and not (art == "echtleder" and BELEG["echtleder"].search(t) and not re.search(r"kunstleder|\bPU[\s-]?leder", t, re.I)):
        if art != "wasser" or not WASSER_JA.search(re.sub(GEGEN["wasser"], " ", t)):
            return False, "Gegenbeleg «%s»" % GEGEN[art].search(t).group(0)
    if art == "wasser":
        m = WASSER_WERT.search(gefunden)
        if m:
            if m.group(4):
                soll = ("ip", int(m.group(4)))
            else:
                soll = ("m", int(m.group(1)) * 10 if m.group(1) else int(m.group(3)))
            werte = set()
            for w in WASSER_WERT.finditer(t):
                if w.group(4):
                    werte.add(("ip", int(w.group(4))))
                elif w.group(1):
                    werte.add(("m", int(w.group(1)) * 10))
                else:
                    werte.add(("m", int(w.group(3))))
            return (soll in werte), ("Wert passt" if soll in werte else "Wert %s nicht im Produkt (%s)" % (soll[1], sorted(x[1] for x in werte) or "keiner"))
        if WASSER_JA.search(t) and not re.search(r"spritzwasser", t, re.I) or re.search(r"\bIPX?[6-8]\b", t, re.I):
            return True, "belegt"
        return False, "keine Wasserdicht-Angabe im Produkt"
    ok = bool(BELEG[art].search(t))
    return ok, ("belegt" if ok else "nicht im Produkt")


SATZ_ENDE = re.compile(r"[a-zäöüß0-9)»%]{2,}[.!?]\s+[A-ZÄÖÜ«„\"0-9]")
KOPF = ("h1", "h2", "h3", "h4", "h5", "h6")


def _bloecke(html, abs_liste):
    """Je Abschnitt die Nummer seines Überschriften-Blocks (neu ab jeder Überschrift oder <hr>)."""
    nr, out, vorig = 0, [], 0
    for (a, b, tag) in abs_liste:
        if tag in KOPF or re.search(r"<hr\b", html[vorig:a], re.I):
            nr += 1
        out.append(nr)
        vorig = b
    return out


def versprechen_finden(html):
    """Rein. → Liste {art, pos, ende, roh, handle, abschnitt(a,b), kontext}. Nur Behauptungen, die einem Produktlink zugeordnet sind:
    (1) im Linktext, (2) im selben Satz wie ein Link (davor ≤ 220 / danach ≤ 160 Zeichen, kein Satzende dazwischen), (3) in einer
    Karte/Listenzeile/kurzen Zeile mit genau EINEM Produkt, (4) in einer link-losen Listenzeile/Zeile eines Überschriften-Blocks, der genau
    EIN Produkt und keine Kollektion verlinkt (Merkmalliste unter dem Produktabsatz)."""
    funde = []
    abs_liste = RP.abschnitte(html)
    block = _bloecke(html, abs_liste)
    links_je = [[(a + m.start(), a + m.end(), m.group(1).lower()) for m in RP.LINK_RE.finditer(html[a:b])] for (a, b, t) in abs_liste]
    for i, (a, b, tag) in enumerate(abs_liste):
        seg = html[a:b]
        if re.search(r"<script\b", seg, re.I):
            continue
        links = links_je[i]
        if links:
            kurz = len({l[2] for l in links}) == 1 and (tag in ("li", "div", "tr") or len(RP._text(seg)) <= 120)
            nur_block = None
        else:
            # Merkmalliste direkt unter dem Produktabsatz: link-lose <li>, davor nur Listenzeilen bis zu einem Absatz mit genau EINEM Produkt
            kurz, nur_block = False, None
            if tag != "li":
                continue
            j = i - 1
            while j >= 0 and not links_je[j] and (abs_liste[j][2] in ("li", "ul", "ol") or
                                                   (abs_liste[j][2] == "(nach)" and not RP._text(html[abs_liste[j][0]:abs_liste[j][1]]))):
                j -= 1
            if j >= 0 and abs_liste[j][2] in ("p", "(nach)") and len({l[2] for l in links_je[j]}) == 1 and block[j] == block[i] \
                    and not re.search(r"/collections/", html[abs_liste[j][0]:abs_liste[j][1]]):
                nur_block = links_je[j][0][2]
            if not nur_block:
                continue
        for art, rx in ANSPRUCH.items():
            for m in rx.finditer(html, a, b):
                p, e = m.start(), m.end()
                if RP._in_tag(html, p):
                    continue
                handle = nur_block
                drin = [l for l in links if l[0] <= p < l[1]]
                vorher = [l for l in links if l[1] <= p]
                nachher = [l for l in links if l[0] >= e]
                if drin:
                    handle = drin[0][2]
                elif links:
                    if vorher:
                        zw = RP._text(html[vorher[-1][1]:p])
                        if len(zw) <= 220 and not SATZ_ENDE.search(zw):
                            handle = vorher[-1][2]
                    if handle is None and nachher:
                        zw = RP._text(html[e:nachher[0][0]])
                        if len(zw) <= 160 and not SATZ_ENDE.search(zw):
                            handle = nachher[0][2]
                    if handle is None and kurz:
                        handle = links[0][2]
                if handle is None:
                    continue
                funde.append({"art": art, "pos": p, "ende": e, "roh": m.group(0), "handle": handle, "abschnitt": (a, b),
                              "im_link": bool(drin), "linktext": RP._text(html[drin[0][0]:drin[0][1]]) if drin else "", "kontext": RP._text(html[max(a, p - 70):min(b, e + 50)])[:150]})
    return funde


UV_SCHUTZ = re.compile(r"UV-?Schutz|UV-?Filter|UV protection|protection UV|anti-UV", re.I)


def _fix(html, f, info=None, lang="de"):
    """→ (start, ende, neu) oder None. Sucht ein FIX-Muster, das die Behauptung [pos, ende) ganz überdeckt (nur über Text, nicht über Tags)."""
    a, b = f["abschnitt"]
    lo, hi = max(a, f["pos"] - 90), min(b, f["ende"] + 90)
    fenster = html[lo:hi]
    for muster, ersatz, *bed in FIX.get(f["art"], []):
        if bed and bed[0] == "UV" and not (info and UV_SCHUTZ.search(_produkt_text(info))):
            continue
        if len(bed) > 1 and bed[1] != lang:
            continue
        for m in re.finditer(muster, fenster, re.I):
            st, en = lo + m.start(), lo + m.end()
            if st <= f["pos"] and en >= f["ende"] and "<" not in html[st:en] and ">" not in html[st:en]:
                if ersatz is None:
                    return None
                if ersatz and html[st:st + 1].isupper() and ersatz[:1].islower() and re.search(r"(?:^|[.!?>:]|✅|☀️)\s*$", html[max(0, st - 12):st]):
                    ersatz = ersatz[:1].upper() + ersatz[1:]      # «Protection UV400.» → «Protection UV.» (Satzanfang bleibt gross)
                return st, en, ersatz
    return None


def _norm(t):
    return re.sub(r"[^a-z0-9äöüéèàç]+", " ", (t or "").lower()).strip()


def _gleicher_titel(linktext, titel):
    """Linktext ist der (aktuelle) Produkttitel oder ein Stück davon — dann steht die Behauptung im Titel selbst."""
    a, b = _norm(linktext), _norm(titel)
    return bool(a) and (a in b or b in a)


def versprechen_bewerten(html, infos, lang="de"):
    """Rein. → (befunde, grenz, aend) für Produkt-Versprechen + artikelweite Versand-/Lieferaussagen."""
    befunde, grenz, aend = [], [], []
    belegt_n = 0
    for f in versprechen_finden(html):
        info = infos.get(f["handle"])
        if f["im_link"] and info and _gleicher_titel(f["linktext"], info.get("titel") or "") and re.search(re.escape(f["roh"]), info.get("titel") or "", re.I):
            belegt_n += 1
            continue                     # steht im Produkttitel selbst (Linktext = Titel) — Titel-Wahrheit prüfen andere Wächter
        ok, grund = beleg(f["art"], f["roh"], info)
        if ok:
            belegt_n += 1
            continue
        befunde.append((f, "%s «%s» → %s: %s" % (f["art"], f["roh"], f["handle"], grund)))
        if info and info.get("status") != "ACTIVE":
            grenz.append((f, "%s: Produkt %s — Link/Text von Hand prüfen «%s»" % (f["handle"], info.get("status"), f["kontext"])))
            continue
        fx = _fix(html, f, info, lang)
        if fx is None:
            grenz.append((f, "%s «%s» unbelegt bei %s (%s) — kein sicheres Muster, von Hand «%s»" % (f["art"], f["roh"], f["handle"], grund, f["kontext"])))
            continue
        aend.append((fx[0], fx[1], fx[2], "%s «%s» unbelegt (%s): «%s» → «%s»" % (f["art"], f["roh"], f["handle"], RP._text(html[fx[0]:fx[1]]), fx[2]),
                     "versprechen", (f["art"], f["handle"])))
    # Versand: Schwelle + Preis (artikelweit, auch ohne Link)
    for m in GRATIS.finditer(html):
        if RP._in_tag(html, m.start()):
            continue
        wert = float(m.group(1).replace(",", "."))
        if abs(wert - SCHWELLE) > 0.005:
            f = {"art": "gratis", "pos": m.start(), "ende": m.end(), "kontext": RP._text(html[max(0, m.start() - 40):m.end() + 30])}
            befunde.append((f, "Gratis-Versand-Schwelle CHF %s ≠ %d" % (m.group(1), SCHWELLE)))
            st = m.start(1)
            neu = "50" if re.fullmatch(r"\d+", m.group(1)) else ("50.00" if "." in m.group(1) else "50,00")
            aend.append((st, m.end(1), neu, "Gratis-Schwelle %s → %s" % (m.group(1), neu), "versand", ("gratis", m.group(1))))
    for m in VERSANDPREIS_RE.finditer(html):
        if RP._in_tag(html, m.start()):
            continue
        wert = float(m.group(1).replace(",", "."))
        if abs(wert - VERSANDPREIS) > 0.005 and wert < 10:          # ≥ 10 = Liechtenstein (14.90) bzw. Rücksendung, nicht der CH-Tarif
            f = {"art": "versandpreis", "pos": m.start(), "ende": m.end(), "kontext": RP._text(html[max(0, m.start() - 40):m.end() + 40])}
            befunde.append((f, "Versandpreis CHF %s ≠ 4.90" % m.group(1)))
            neu = "4.90" if "." in m.group(1) else "4,90"
            aend.append((m.start(1), m.end(1), neu, "Versandpreis %s → %s" % (m.group(1), neu), "versand", ("versandpreis", m.group(1))))
    # Lieferzeit bei Produktlink / allgemeine Lieferzusage
    for (a, b, tag) in RP.abschnitte(html):
        seg = html[a:b]
        if re.search(r"<script\b", seg, re.I):
            continue
        links = [(a + m.start(), a + m.end(), m.group(1).lower()) for m in RP.LINK_RE.finditer(seg)]
        for m in LIEFER.finditer(html, a, b):
            if RP._in_tag(html, m.start()):
                continue
            von, bis = int(m.group(1)), int(m.group(2))
            satz = RP._text(html[_satz(html, m.start(), m.end(), a, b)[0]:_satz(html, m.start(), m.end(), a, b)[1]])
            if (von, bis) == (10, 20) or JE_NACH.search(satz):
                continue
            vorher = [l for l in links if l[1] <= m.start() and len(RP._text(html[l[1]:m.start()])) <= 220
                      and not SATZ_ENDE.search(RP._text(html[l[1]:m.start()]))]
            f = {"art": "lieferzeit", "pos": m.start(), "ende": m.end(), "kontext": satz[:150]}
            if vorher:
                info = infos.get(vorher[-1][2])
                if info is None:
                    continue
                ch = info.get("ch_lager")
                if ch and bis <= 3:
                    continue
                befunde.append((f, "Lieferzeit %d–%d bei %s (%s)" % (von, bis, vorher[-1][2], "CH-Lager" if ch else "Direktversand 10–20")))
                grenz.append((f, "Lieferzeit «%s» passt nicht zu %s — von Hand" % (satz[:120], vorher[-1][2])))
            elif re.search(r"Schweiz|Suisse|Lieferzeit|Lieferung|Versand|livraison", satz, re.I) and not (von, bis) in ((2, 3), (1, 2), (1, 3)):
                befunde.append((f, "allgemeine Lieferzusage %d–%d Werktage" % (von, bis)))
                grenz.append((f, "allgemeine Lieferzusage «%s» (gültig: 10–20, ab CH-Lager 2–3, je nach Artikel) — von Hand" % satz[:140]))
    for m in LIEFER_ALLG.finditer(html):
        if RP._in_tag(html, m.start()) or LIEFER.search(m.group(0)):
            continue
        von, bis = int(m.group(1)), int(m.group(2))
        if (von, bis) in ((10, 20), (2, 3), (1, 2), (1, 3)):
            continue
        satz = RP._text(html[max(0, m.start() - 80):m.end() + 40])
        if JE_NACH.search(satz):
            continue
        f = {"art": "lieferzeit", "pos": m.start(), "ende": m.end(), "kontext": satz[:150]}
        befunde.append((f, "allgemeine Lieferzusage %d–%d Tage" % (von, bis)))
        grenz.append((f, "allgemeine Lieferzusage «%s» — von Hand" % satz[:140]))
    return befunde, grenz, aend, belegt_n


def bewerte(html, infos, codes_info, lang="de", jetzt=None):
    """Rein. → (befunde, grenz, aend) A + B; überlappende Änderungen: die äussere gewinnt (Satz weg schlägt Zahl im Satz)."""
    b1, g1, a1 = codes_bewerten(html, codes_info, lang, jetzt)
    b2, g2, a2, _ = versprechen_bewerten(html, infos, lang)
    aend = []
    for x in sorted(a1 + a2, key=lambda x: (x[0], -(x[1] - x[0]))):
        if any(x[0] < y[1] and y[0] < x[1] for y in aend):
            continue
        aend.append(x)
    return b1 + b2, g1 + g2, aend


def anwenden(html, aend):
    for (st, en, neu, *_r) in sorted(aend, key=lambda x: x[0], reverse=True):
        html = html[:st] + neu + html[en:]
    return html


def fr_nachziehen(fr_html, de_aend, infos, codes_info, jetzt=None):
    """Rein. Nur Änderungen, deren Schlüssel auch DE geändert hat. → (neues_html, gemacht, fehlend)."""
    _, _, aend = bewerte(fr_html, infos, codes_info, "fr", jetzt)
    soll = {x[5] for x in de_aend}
    nimm = [x for x in aend if x[5] in soll]
    gefunden = {x[5] for x in nimm}
    fehlend = [k for k in soll if k not in gefunden]
    if fehlend:
        # FR hatte die Stelle nie (Übersetzung ohne Code-Satz / ohne Behauptung) → nichts nachzuziehen, nicht «fehlend»
        bef, _, _ = bewerte(fr_html, infos, codes_info, "fr", jetzt)
        offen = {("code", x[0]["code"]) for x in bef if x[0].get("code")} | {(x[0].get("art"), x[0].get("handle")) for x in bef if x[0].get("handle")}
        fehlend = [k for k in fehlend if (k[0], k[1]) in offen or (k[0] in ("code", "prozent") and ("code", k[1]) in offen)]
    return anwenden(fr_html, nimm), nimm, fehlend


# ---------------------------------------------------------------- Handfälle (17.12.2026, gesichtet; nur DE — keiner dieser Artikel hat FR)
# Was die Regel nicht sicher kann (Aussage ohne Schlüsselwort, «hat alle vier», Lieferzusage ohne Produkt) — einmalig von Hand, belegt aus
# dem Produkttext. Idempotent: angewendet wird nur, wenn «alt» noch genau einmal im Feld steht.
HANDFIX = [
    ("vatertag-2026-die-perfekten-geschenke", "body", "\n<li>📦 Beide in Geschenkboxen</li>", "",
     "Geschenkbox: weder Herrenuhr noch Wallet nennen eine Geschenkbox"),
    ("polarisierte-sonnenbrille-was-bedeutet-das-wirklich-komplettguide", "body",
     "<li>✅ UV400 (100% Schutz)</li>\n<li>✅ Polarisiert</li>\n<li>✅ Titan-Alloy Gestell (22g)</li>\n<li>✅ 5 Farbkombinationen</li>\n"
     "<li>✅ Inkl. Hartschalencase + Mikrofasertuch</li>\n</ul><p>Bei CHF 34.90 ist das die beste Preis-Leistung in der Kategorie.</p>",
     "<li>✅ UV-Schutz</li>\n<li>✅ Polarisiert</li>\n<li>✅ Rahmen aus Kunststoff</li>\n<li>✅ 6 Farbvarianten</li>\n"
     "</ul><p>Für CHF 16.90 ein günstiger Einstieg in polarisierte Gläser.</p>",
     "Produkt: UV-Schutz (kein UV400), Material Kunststoff (kein Titan, kein Gewicht), 6 Varianten, kein Etui genannt, Preis 16.90"),
    ("herrenuhr-kaufen-ratgeber-schweiz", "body",
     '">Klassische Herrenuhr aus Edelstahl</a> (CHF 16.90) setzt genau hier an: Gehäuse und Band aus rostfreiem Edelstahl, gebaut für den Alltag und nicht nur für die Schublade.',
     '">Herren-Quarzuhr mit Kalender</a> (CHF 16.90) ist ein günstiger Einstieg: Armband aus Edelstahl, Gehäuse aus einer Legierung, gebaut für den Alltag.',
     "Produkt: Gehäuse aus Legierung, nur das Armband ist Edelstahl"),
    ("herrenuhr-kaufen-ratgeber-schweiz", "body",
     'Wenn du eine vielseitige Uhr suchst, die genau diese Kriterien erfüllt, lohnt ein Blick auf unsere <a href="/products/herren-quarzuhr-mit-kalender-und-edelstahlarmb-626700">'
     'Klassische Herrenuhr aus Edelstahl</a> (CHF 16.90) mit Saphirglas und 50 m Wasserdichtigkeit.',
     'Wenn du einen günstigen Einstieg mit Edelstahlarmband und Kalender suchst, lohnt ein Blick auf unsere <a href="/products/herren-quarzuhr-mit-kalender-und-edelstahlarmb-626700">'
     'Herren-Quarzuhr mit Kalender</a> (CHF 16.90).',
     "Produkt nennt weder Saphirglas noch 50 m noch Edelstahlgehäuse — «erfüllt genau diese Kriterien» war falsch"),
    ("saphirglas-vs-mineralglas-uhrenkauf-guide", "body",
     '<p>Unsere <a href="/products/herren-quarzuhr-mit-kalender-und-edelstahlarmb-626700">klassische Herrenuhr</a> hat alle vier — zu einem fairen Preis, weil wir den Zwischenhandel skippen.</p>',
     '<p>Unsere <a href="/products/herrenuhr-aus-edelstahl-wasserdichtes-quarz-se-412224">klassische Herrenuhr aus Edelstahl</a> hat drei davon: Saphirglas, '
     '316L-Edelstahl und ein japanisches Quarzwerk. Einen Wasserdicht-Prüfwert nennt der Hersteller nicht – sie ist spritzwassergeschützt im Alltag, '
     'aber nichts zum Schwimmen.</p>',
     "«hat alle vier» (Saphir, 316L, 50 m, Japan-Quarz) — verlinkte Quarzuhr hat keins davon; Link auf die Uhr, die 3 von 4 belegt"),
    ("diffuser-kaufen-schweiz-2026", "body", "<li>✅ Versand 7-14 Tage</li>", "<li>✅ Lieferzeit je nach Artikel 2–3 bis 10–20 Werktage</li>",
     "allgemeine Lieferzusage 7–14 Tage stimmt für keinen Versandweg"),
    ("geschenkideen-schweiz-2026-fur-sie-fur-ihn-jeden-anlass", "body", "In der Regel 7–14 Werktage innerhalb der Schweiz.",
     "Je nach Artikel 2–3 Werktage (ab Schweizer Lager) bis 10–20 Werktage – die genaue Angabe steht auf jeder Produktseite.",
     "allgemeine Lieferzusage 7–14 Werktage stimmt für keinen Versandweg"),
]


def handfix_plan(arts):
    """Rein. → Liste (artikel, feld, neu_html, [gründe]) für Handfälle, deren «alt» genau einmal vorkommt."""
    plan = {}
    for a in arts:
        for h, feld, alt, neu, grund in HANDFIX:
            if a["handle"] != h:
                continue
            html = plan.get((a["id"], feld), (a, feld, a.get(feld) or "", []))[2]
            if html.count(alt) == 1:
                x = plan.setdefault((a["id"], feld), (a, feld, html, []))
                plan[(a["id"], feld)] = (a, feld, html.replace(alt, neu), x[3] + [grund])
    return list(plan.values())


# ---------------------------------------------------------------- Netz

def _gql():
    from kaufwille_zeile import gql
    return gql


def codes_laden(gql):
    out, cur = {}, None
    q = ("query($c:String){codeDiscountNodes(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{codeDiscount{__typename "
         "... on DiscountCodeBasic{status startsAt endsAt codes(first:20){nodes{code}} minimumRequirement{... on DiscountMinimumSubtotal{greaterThanOrEqualToSubtotal{amount}}} "
         "customerGets{value{__typename ... on DiscountPercentage{percentage} ... on DiscountAmount{amount{amount}}}}} "
         "... on DiscountCodeFreeShipping{status startsAt endsAt codes(first:20){nodes{code}}} "
         "... on DiscountCodeBxgy{status startsAt endsAt codes(first:20){nodes{code}}}}}}}")
    while True:
        d = gql(q, {"c": cur})["codeDiscountNodes"]
        for n in d["nodes"]:
            c = n["codeDiscount"] or {}
            val = ((c.get("customerGets") or {}).get("value") or {})
            mind = ((c.get("minimumRequirement") or {}).get("greaterThanOrEqualToSubtotal") or {}).get("amount")
            info = {"status": c.get("status"), "endsAt": c.get("endsAt"), "startsAt": c.get("startsAt"), "typ": c.get("__typename"),
                    "prozent": val.get("percentage"), "betrag": float(val["amount"]["amount"]) if val.get("amount") else None,
                    "mindest": float(mind) if mind and float(mind) > 0.01 else None}
            for k in (c.get("codes") or {}).get("nodes") or []:
                out[k["code"].upper()] = info
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out


def fr_alle(gql):
    """→ {article_gid: {key: {value, outdated}}} + digests {gid: {key: digest}} — EINE paginierte Abfrage statt 360 Einzelabfragen."""
    tr, dg, cur = {}, {}, None
    while True:
        d = gql('query($t:TranslatableResourceType!,$c:String){translatableResources(resourceType:$t,first:100,after:$c){pageInfo{hasNextPage endCursor} '
                'nodes{resourceId translatableContent{key digest} translations(locale:"fr"){key value outdated}}}}', {"t": "ARTICLE", "c": cur})
        r = d["translatableResources"]
        for n in r["nodes"]:
            tr[n["resourceId"]] = {t["key"]: t for t in n["translations"]}
            dg[n["resourceId"]] = {c["key"]: c["digest"] for c in n["translatableContent"]}
        if not r["pageInfo"]["hasNextPage"]:
            break
        cur = r["pageInfo"]["endCursor"]
    return tr, dg


def produkte_laden(gql, handles):
    infos = {}
    hs = sorted(handles)
    for i in range(0, len(hs), BUENDEL):
        teil = hs[i:i + BUENDEL]
        kopf = ",".join("$h%d:String!" % j for j in range(len(teil)))
        rumpf = " ".join("p%d:productByIdentifier(identifier:{handle:$h%d}){status title tags descriptionHtml "
                         "metafields(first:40){nodes{type value}} variants(first:40){nodes{title sku}}}" % (j, j) for j in range(len(teil)))
        d = gql("query(%s){%s}" % (kopf, rumpf), {"h%d" % j: h for j, h in enumerate(teil)})
        for j, h in enumerate(teil):
            p = d.get("p%d" % j)
            if not p:
                infos[h] = None
                continue
            tags = {t.lower() for t in p["tags"]}
            skus = [(v.get("sku") or "").lower() for v in p["variants"]["nodes"]]
            infos[h] = {"status": p["status"], "titel": p["title"], "beschreibung": p["descriptionHtml"] or "",
                        "meta": [m["value"] for m in p["metafields"]["nodes"] if m["type"] in ("single_line_text_field", "multi_line_text_field", "rich_text_field")],
                        "varianten": [v["title"] for v in p["variants"]["nodes"]],
                        "ch_lager": bool({"ch-lager", "profil-ch-lager", "schweiz-versand"} & tags) or any(s.startswith("fortura") for s in skus)}
    return infos


def pruefen(gql):
    arts = RP.artikel_laden(gql)
    codes_info = codes_laden(gql)
    fr, digests = fr_alle(gql)
    handles = set()
    texte = []
    for a in arts:
        for feld, key in (("body", "body_html"), ("summary", "summary_html")):
            texte.append(a.get(feld) or "")
            t = fr.get(a["id"], {}).get(key)
            if t and t.get("value"):
                texte.append(t["value"])
    for h in texte:
        for f in versprechen_finden(h):
            handles.add(f["handle"])
        for (a, b, tag) in RP.abschnitte(h):
            for m in RP.LINK_RE.finditer(h[a:b]):
                if LIEFER.search(h[a:b]):
                    handles.add(m.group(1).lower())
    infos = produkte_laden(gql, handles)
    erg = []
    for a in arts:
        je = {}
        for feld, key in (("body", "body_html"), ("summary", "summary_html")):
            je[feld] = bewerte(a.get(feld) or "", infos, codes_info, "de")
            t = fr.get(a["id"], {}).get(key)
            if t and t.get("value"):
                je["fr_" + feld] = bewerte(t["value"], infos, codes_info, "fr")
        erg.append((a, je))
    return arts, infos, codes_info, fr, digests, erg


def main():
    arg = sys.argv[1:]
    if "--selbsttest" in arg:
        sys.exit(selbsttest())
    wache = "--wache" in arg
    scharf = os.environ.get("SCHARF") == "1" and not wache
    try:
        gql = _gql()
        arts, infos, codes_info, fr, digests, erg = pruefen(gql)
    except Exception as e:
        print("RATGEBER-VERSPRECHEN: unklar (%s)" % str(e)[:160])
        sys.exit(3)
    n_bef = sum(len(je[f][0]) for _, je in erg for f in je)
    n_art = sum(1 for _, je in erg if any(je[f][0] for f in je))
    n_aend = sum(len(je[f][2]) for _, je in erg for f in je if not f.startswith("fr_"))
    n_grenz = sum(len(je[f][1]) for _, je in erg for f in je)
    n_codes = sum(1 for _, je in erg for f in je for x in je[f][0] if x[0].get("code"))
    if wache:
        if n_bef:
            bsp = [a["handle"][:40] for a, je in erg if any(je[f][0] for f in je)][:3]
            print("%s RATGEBER-VERSPRECHEN: %d Befunde in %d von %d Artikeln (DE+FR; %d Codes, %d DE-Änderungen eindeutig, %d Grenzfälle) — z. B. %s · %s"
                  % (WARN, n_bef, n_art, len(arts), n_codes, n_aend, n_grenz, ", ".join(bsp),
                     "SCHARF=1 python3 automation/ratgeber_versprechen_wache.py" if n_aend else "Grenzfälle von Hand (Liste: Trockenlauf)"))
            sys.exit(2)
        n_fr = sum(1 for a in arts if fr.get(a["id"], {}).get("body_html"))
        print("RATGEBER-VERSPRECHEN: ok — %d Artikel (%d mit FR), %d Shop-Codes geprüft, %d verlinkte Produkte mit Versprechen" %
              (len(arts), n_fr, len(codes_info), sum(1 for v in infos.values() if v)))
        sys.exit(0)
    for a, je in erg:
        for feld in je:
            bef, grenz, aend = je[feld]
            for x in aend:
                print("ÄNDERN  %s/%s [%s] %s" % (a["blog"], a["handle"], feld, x[3]))
            for f, txt in grenz:
                print("GRENZ   %s/%s [%s] %s" % (a["blog"], a["handle"], feld, txt))
    print("SUMME: %d Artikel, %d Befunde in %d Artikeln (%d Code-Befunde), %d eindeutige DE-Änderungen, %d Grenzfälle%s"
          % (len(arts), n_bef, n_art, n_codes, n_aend, n_grenz, "" if scharf else " · TROCKEN (SCHARF=1 schreibt)"))
    hand = handfix_plan(arts)
    for a, feld, _neu, gruende in hand:
        print("HAND    %s/%s [%s] %s" % (a["blog"], a["handle"], feld, " · ".join(gruende)))
    if not scharf or not (n_aend or hand):
        return
    if hand:
        os.makedirs(os.path.dirname(SICHERUNG), exist_ok=True)
        alt = json.load(open(SICHERUNG)) if os.path.exists(SICHERUNG) else []
        bekannt = {x["id"] for x in alt}
        alt += [{"id": a["id"], "blog": a["blog"], "handle": a["handle"], "body": a["body"], "summary": a["summary"], "fr": {}}
                for a, *_r in hand if a["id"] not in bekannt]
        json.dump(alt, open(SICHERUNG, "w"), ensure_ascii=False, indent=1)
        for a, feld, neu_html, gruende in hand:
            if fr.get(a["id"], {}).get(feld + "_html"):
                print("HAND %s: hat FR — ausgelassen (FR erst von Hand nachziehen)" % a["handle"])
                continue
            r = gql("mutation($id:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$id,article:$a){article{id} userErrors{field message}}}",
                    {"id": a["id"], "a": {feld: neu_html}})["articleUpdate"]
            print("HAND GESCHRIEBEN %s [%s]%s" % (a["handle"], feld, (" FEHLER %s" % r["userErrors"]) if r["userErrors"] else ""))
        time.sleep(2)
        arts, infos, codes_info, fr, digests, erg = pruefen(gql)     # frisch, damit die Regel-Änderungen auf dem neuen Stand rechnen
    zu = [(a, je) for a, je in erg if je["body"][2] or je["summary"][2]]
    if not zu:
        print("FERTIG: nur Handfälle")
        return
    os.makedirs(os.path.dirname(SICHERUNG), exist_ok=True)
    alt = []
    if os.path.exists(SICHERUNG):
        try:
            alt = json.load(open(SICHERUNG))
        except Exception:
            alt = []
    bekannt = {x["id"] for x in alt}
    vorher = [{"id": a["id"], "blog": a["blog"], "handle": a["handle"], "body": a["body"], "summary": a["summary"],
               "fr": {k: {"value": v["value"], "outdated": v["outdated"]} for k, v in fr.get(a["id"], {}).items() if k in ("body_html", "summary_html")}}
              for a, je in zu]
    json.dump(alt + [v for v in vorher if v["id"] not in bekannt], open(SICHERUNG, "w"), ensure_ascii=False, indent=1)
    print("Sicherung: %s (%d Artikel)" % (os.path.relpath(SICHERUNG, REPO), len(vorher)))
    fr_ok = fr_skip = 0
    for a, je in zu:
        neu = {k: anwenden(a[k] or "", je[k][2]) for k in ("body", "summary") if je[k][2]}
        r = gql("mutation($id:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$id,article:$a){article{id body summary} userErrors{field message}}}",
                {"id": a["id"], "a": neu})["articleUpdate"]
        if r["userErrors"]:
            print("FEHLER %s: %s" % (a["handle"], r["userErrors"]))
            continue
        rueck = r["article"]
        for k, v in neu.items():
            if (rueck[k] or "") != v:
                print("HINWEIS %s [%s]: Rücklese weicht ab (Normalisierung) — Nachlauf --wache prüft" % (a["handle"], k))
        time.sleep(1.0)
        c, t = RP.fr_laden(gql, a["id"])
        regs = []
        for feld, key in (("body", "body_html"), ("summary", "summary_html")):
            if not je[feld][2] or key not in t:
                continue
            if fr.get(a["id"], {}).get(key, {}).get("outdated"):
                print("FR %s [%s]: war schon vorher outdated — nicht registriert" % (a["handle"], key))
                fr_skip += 1
                continue
            fr_neu, gemacht, fehlend = fr_nachziehen(t[key]["value"], je[feld][2], infos, codes_info)
            if fehlend:
                print("FR %s [%s]: nicht wiedergefunden %s — nicht registriert" % (a["handle"], key, fehlend))
                fr_skip += 1
                continue
            regs.append({"key": key, "value": fr_neu, "locale": "fr", "translatableContentDigest": c[key]["digest"]})
        if regs:
            rr = gql("mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message} translations{key outdated}}}",
                     {"id": a["id"], "t": regs})["translationsRegister"]
            if rr["userErrors"]:
                print("FR-FEHLER %s: %s" % (a["handle"], rr["userErrors"]))
                fr_skip += 1
            else:
                fr_ok += len(regs)
                print("FR %s: %s registriert" % (a["handle"], ",".join(x["key"] for x in regs)))
        print("GESCHRIEBEN %s/%s: %d Änderungen" % (a["blog"], a["handle"], len(je["body"][2]) + len(je["summary"][2])))
    print("FERTIG: %d Artikel geschrieben, FR %d Felder registriert, %d FR-Felder ausgelassen" % (len(zu), fr_ok, fr_skip))


# ---------------------------------------------------------------- Selbsttest

def selbsttest():
    fehler = []
    n = [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append("%s: %r ≠ %r" % (name, ist, soll))

    J = datetime.datetime(2026, 12, 17, 12, 0, tzinfo=datetime.timezone.utc)
    C = lambda st="ACTIVE", pr=None, ende=None, mind=None, betrag=None: {"status": st, "endsAt": ende, "prozent": pr, "betrag": betrag, "mindest": mind}
    codes = {"WELCOME10": C(pr=0.10, ende="2027-12-31T23:59:59Z"), "FIRST15": C(pr=0.15, mind=40.0), "PAPA25": C("EXPIRED", 0.25, "2026-06-08T23:59:59Z"),
             "SUMMER15": C("EXPIRED", 0.15, "2026-09-30T23:59:59Z"), "BUNDLE20": C("EXPIRED", 0.20, "2026-10-02T16:06:02Z", 80.0),
             "LAG10": C("ACTIVE", 0.10, "2026-12-01T00:00:00Z"), "FREUND5": C(betrag=5.0), "NEWYEAR15": C("SCHEDULED", 0.15, "2027-01-07T23:59:59Z")}
    P = lambda titel, text="", st="ACTIVE", ch=False: {"status": st, "titel": titel, "beschreibung": "<p>%s</p>" % text, "meta": [], "varianten": [], "ch_lager": ch}
    infos = {"retro-polarisierte-sonnenbrille-616000": P("Retro Polarisierte Sonnenbrille", "kombiniert UV-Schutz mit einem trendigen Look. Material: Kunststoff"),
             "brille-ohne": P("Brille", "Material: Kunststoff"),
             "polarisierte-sonnenbrille-625800": P("Polarisierte Sonnenbrille", "UV400/ANSI Z80.3 Schutznorm"),
             "jade-roller-premium-doppelseitig": P("Jade Roller", "1 × Jade Gua Sha Stein, Premium-Geschenkbox mit Magnetverschluss"),
             "herrenuhr-quarz": P("Herren-Quarzuhr mit Kalender", "Gehäuse aus einer hochwertigen Legierung, Edelstahlarmband. Mineralglas"),
             "uhr-5atm": P("Sportuhr", "Wasserdicht bis 5 ATM"),
             "uhr-3atm": P("Uhr", "wasserdicht 3 ATM"),
             "wasserdichter-bluetooth-lautsprecher-fur-bad-666048": P("Wasserdichter Bluetooth-Lautsprecher für Bad", "Dank seiner Wasserdichtigkeit"),
             "kulturbeutel-pu": P("Kulturbeutel mit 3 Fächern PU-Leder", "aus PU-Leder"),
             "fortura-kerze": P("Kerze", "", ch=True), "cj-lampe": P("Lampe", ""),
             "sportuhr-wd": P("Sportuhr Herren wasserdicht", "Wasserschutz: spritzwassergeschützt im Alltag.")}

    # A1 PAPA25 (echter Fall vatertag-2026 summary): abgelaufen → echter WELCOME10-Satz (Feld nennt WELCOME10 noch nicht)
    h = "Vatertag steht vor der Tür. Hier sind 5 Geschenkideen — von praktisch bis luxuriös. Mit Code PAPA25 sparst du 25%."
    b, g, ae = bewerte(h, {}, codes, "de", J)
    gleich("PAPA25 erkannt", [x[0]["code"] for x in b], ["PAPA25"])
    gleich("PAPA25 → WELCOME10", anwenden(h, ae), "Vatertag steht vor der Tür. Hier sind 5 Geschenkideen — von praktisch bis luxuriös. "
           "Mit Code WELCOME10 sparst du 10 % auf deine erste Bestellung.")
    # A2 BUNDLE20 mit «nochmals» und «!» (echter Fall 10-wellness summary)
    h = "Hier sind 10 Ideen unter CHF 50. Mit Code BUNDLE20 sparst du nochmals 20%!"
    gleich("BUNDLE20 → WELCOME10", anwenden(h, bewerte(h, {}, codes, "de", J)[2]).endswith("Mit Code WELCOME10 sparst du 10 % auf deine erste Bestellung."), True)
    # A3 Feld nennt WELCOME10 schon → Satz fällt weg (kein Doppel); als einziger Satz im <p> → ganzer Block weg
    h = "<p>Tipp: Code WELCOME10 = 10% auf die erste Bestellung.</p><p>Mit Code SUMMER15 sparst du 15%.</p><p>Weiter.</p>"
    gleich("Block weg, WELCOME10 bleibt", anwenden(h, bewerte(h, {}, codes, "de", J)[2]), "<p>Tipp: Code WELCOME10 = 10% auf die erste Bestellung.</p><p>Weiter.</p>")
    h = "<p>Schöne Ideen. Mit Code WELCOME10 sparst du 10%. Mit Code SUMMER15 sparst du 15%. Viel Spass.</p>"
    gleich("Satz weg, Rest bleibt", anwenden(h, bewerte(h, {}, codes, "de", J)[2]), "<p>Schöne Ideen. Mit Code WELCOME10 sparst du 10%. Viel Spass.</p>")
    # A4 gültiger Code: Prozent stimmt / falsch → Zahl ersetzt; Mindestbestellung
    h = "<p>Mit Code <strong>WELCOME10</strong> sparst du 10% auf deine erste Bestellung.</p>"
    gleich("WELCOME10 ok", bewerte(h, {}, codes, "de", J)[0], [])
    h = "<p>−15% mit Code WELCOME10 . Mit Code WELCOME10 sparst du 15% auf deine erste Bestellung.</p>"
    gleich("WELCOME10 15 % → 10 %", "sparst du 10% auf" in anwenden(h, bewerte(h, {}, codes, "de", J)[2]), True)
    h = "<p>Mit Code FIRST15 (15% für Erstbesteller, ab CHF 40) wird das Geschenk günstiger.</p>"
    gleich("FIRST15 ab CHF 40 ok", bewerte(h, {}, codes, "de", J)[0], [])
    b, g, ae = bewerte(h.replace("CHF 40", "CHF 30"), {}, codes, "de", J)
    gleich("FIRST15 ab CHF 30 → Grenzfall", (len(g), ae), (1, []))
    # A5 Status-Verzug: ACTIVE, aber endsAt vorbei → ungültig; Betrags-Code mit Prozent → Grenzfall
    gleich("endsAt vorbei", code_gueltig(codes["LAG10"], J)[0], False)
    gleich("SCHEDULED ungültig", code_gueltig(codes["NEWYEAR15"], J)[0], False)
    b, g, ae = bewerte("<p>Mit Code FREUND5 sparst du 5%.</p>", {}, codes, "de", J)
    gleich("Betrags-Code mit Prozent", len(g), 1)
    # A6 unbekannter Code nur im Code-Kontext; technische Kürzel (IPX7, MAX7, DDR4) nie
    b, _, _ = bewerte("<p>Mit dem Code XMAS2026 sparst du 20%. Die IPX7-Box, MAX7 und DDR4-3200.</p>", {}, codes, "de", J)
    gleich("unbekannter Code erkannt, Kürzel nicht", [x[0]["code"] for x in b], ["XMAS2026"])
    gleich("Code im alt-Attribut ignoriert", bewerte('<p><img alt="Code PAPA25"> Hallo</p>', {}, codes, "de", J)[0], [])

    # B1 Retro-Brille UV400 (echter Fall vatertag/sommer): Produkt nennt UV-Schutz → «UV400-Schutz» wird «UV-Schutz»
    h = '<p>Zeit für coole <a href="/products/retro-polarisierte-sonnenbrille-616000">Retro-Sonnenbrillen mit UV400-Schutz</a>. Toll.</p>'
    gleich("UV400 im Linktext → UV-Schutz", anwenden(h, bewerte(h, infos, codes, "de", J)[2]),
           '<p>Zeit für coole <a href="/products/retro-polarisierte-sonnenbrille-616000">Retro-Sonnenbrillen mit UV-Schutz</a>. Toll.</p>')
    h = ('<p>Festival-Klassiker: <a href="/products/retro-polarisierte-sonnenbrille-616000">Polarisierte Retro-Sonnenbrille</a>.</p><ul>\n'
         '<li>☀️ UV400 polarisiert</li>\n<li>🕶️ Vintage</li>\n</ul>')
    gleich("Merkmalliste unter dem Produkt", "<li>☀️ Polarisiert, mit UV-Schutz</li>" in anwenden(h, bewerte(h, infos, codes, "de", J)[2]), True)
    h = '<p>Die <a href="/products/brille-ohne">Brille</a> mit UV400 für CHF 16.90.</p>'
    gleich("ohne UV-Schutz im Produkt → weg", anwenden(h, bewerte(h, infos, codes, "de", J)[2]), '<p>Die <a href="/products/brille-ohne">Brille</a> für CHF 16.90.</p>')
    h = '<p>Unsere <a href="/products/polarisierte-sonnenbrille-625800">Brille</a> hat UV400-Schutz.</p>'
    gleich("UV400 belegt", bewerte(h, infos, codes, "de", J)[0], [])
    # FR: «protection UV», gross nur am Satzanfang
    h = '<p><a href="/fr/products/retro-polarisierte-sonnenbrille-616000">Lunettes</a> 6 couleurs, UV400, monture légère. UV400.</p>'
    neu_fr = anwenden(h, bewerte(h, infos, codes, "fr", J)[2])
    gleich("FR klein mitten im Satz", "6 couleurs, protection UV, monture" in neu_fr, True)
    gleich("FR gross am Satzanfang", "légère. Protection UV.</p>" in neu_fr, True)
    # B2 Geschenkbox (echter Fall vatertag): Merkmalliste, Produkt ohne Box → weg; mit Box → ok; unter Kollektionslink → keine Zuordnung
    h = ('<p>Unser <a href="/products/herrenuhr-quarz">Uhr</a> ist schlicht.</p><ul>\n<li>⌚ Quarz</li>\n<li>📦 Elegant, mit Geschenkbox</li>\n</ul>')
    b, g, ae = bewerte(h, infos, codes, "de", J)
    gleich("Geschenkbox unbelegt", "<li>📦 Elegant</li>" in anwenden(h, ae), True)
    h = '<p>Der <a href="/products/jade-roller-premium-doppelseitig">Jade Roller</a>, in edler Geschenkbox.</p>'
    gleich("Geschenkbox belegt", bewerte(h, infos, codes, "de", J)[0], [])
    h = ('<p>Unser <a href="/collections/geschenke-fuer-ihn">Bundle</a> kombiniert die <a href="/products/herrenuhr-quarz">Uhr</a> + Wallet.</p>'
         '<ul>\n<li>📦 Beide in Geschenkboxen</li>\n</ul>')
    gleich("Kollektionslink: keine Produktzuordnung", bewerte(h, infos, codes, "de", J)[0], [])
    # B3 Saphir/316L/50 m (echter Fall herrenuhr-kaufen-ratgeber-schweiz): Gegenbeleg Mineralglas, Wert fehlt
    h = '<p>Blick auf unsere <a href="/products/herrenuhr-quarz">Herrenuhr</a> (CHF 16.90) mit Saphirglas und 50 m Wasserdichtigkeit. Bei uns</p>'
    b, g, ae = bewerte(h, infos, codes, "de", J)
    gleich("Saphir + 50 m weg", anwenden(h, ae), '<p>Blick auf unsere <a href="/products/herrenuhr-quarz">Herrenuhr</a> (CHF 16.90). Bei uns</p>')
    gleich("Mineralglas = Gegenbeleg", beleg("saphir", "Saphirglas", dict(infos["herrenuhr-quarz"], beschreibung="Saphir-Look, Mineralglas"))[0], False)
    gleich("5 ATM = 50 m", beleg("wasser", "50 m", infos["uhr-5atm"])[0], True)
    gleich("3 ATM ≠ 50 m", beleg("wasser", "50 m", infos["uhr-3atm"])[0], False)
    gleich("wasserdicht ohne Wert belegt", beleg("wasser", "wasserdicht", infos["uhr-5atm"])[0], True)
    gleich("spritzwasser ≠ wasserdicht", beleg("wasser", "wasserdicht", infos["sportuhr-wd"])[0], False)
    gleich("nicht wasserdicht = Gegenbeleg", beleg("wasser", "wasserdicht", P("Uhr", "Hinweis: nicht wasserdicht"))[0], False)
    gleich("Echtleder bei PU-Produkt", beleg("echtleder", "Echtleder", infos["kulturbeutel-pu"])[0], False)
    # Prüfung 17.12.: IP67/IP68 (Staub+Wasser, zwei Ziffern) wurde nicht erkannt; inaktives Produkt nur Grenzfall; <code>-Tag; Ersatz nur mit gültigem WELCOME10
    gleich("IP67 belegt", beleg("wasser", "IP67", P("Smartwatch", "Wasserdicht: IP67"))[0], True)
    gleich("IP68 ≠ IP67", beleg("wasser", "IP68", P("Smartwatch", "Wasserdicht: IP67"))[0], False)
    h = '<p>Die <a href="/products/uhr-3atm">Smartwatch</a> mit IP68 Wasserdichtigkeit.</p>'
    gleich("IP68 im Artikel erkannt", [x[0].get("roh") for x in bewerte(h, infos, codes, "de", J)[0]], ["IP68"])
    b, g, ae = bewerte('<p>Die <a href="/products/brille-ohne">Brille</a> mit UV400.</p>', dict(infos, **{"brille-ohne": dict(infos["brille-ohne"], status="DRAFT")}), codes, "de", J)
    gleich("inaktives Produkt → Grenzfall, keine Änderung", (len(g), ae), (1, []))
    gleich("<code>-Tag zählt als Code-Kontext", [x[0]["code"] for x in bewerte("<p>Gib <code>XMAS2026</code> ein.</p>", {}, codes, "de", J)[0]], ["XMAS2026"])
    h = "<p>Toll. Mit Code SUMMER15 sparst du 15%.</p>"
    gleich("kein Ersatz, wenn WELCOME10 ungültig", "WELCOME10" in anwenden(h, bewerte(h, {}, dict(codes, WELCOME10=C("EXPIRED", 0.10)), "de", J)[2]), False)
    # B4 Titel im Linktext = Beleg; Satzende trennt; Liste VOR dem Produktabsatz und Überschrift zählen nicht; alt-Text nicht
    h = '<p>Unser <a href="/products/wasserdichter-bluetooth-lautsprecher-fur-bad-666048">Wasserdichter Bluetooth-Lautsprecher</a> ist kompakt.</p>'
    gleich("Titel im Linktext", bewerte(h, infos, codes, "de", J)[0], [])
    h = ('<ul>\n<li>IPX7: hält Untertauchen aus.</li>\n</ul><p>Ein Lautsprecher wie unser <a href="/products/wasserdichter-bluetooth-lautsprecher-fur-bad-666048">'
         'Speaker</a> ist für das Bad gebaut – die Schutzklasse gibt der Hersteller an. Wichtig: IPX7 ist auf Süsswasser ausgelegt.</p>')
    gleich("Liste davor + Satzende trennen", bewerte(h, infos, codes, "de", J)[0], [])
    h = '<h2>Wasserdicht mit UV400</h2><p>Die <a href="/products/brille-ohne">Brille</a> ist schön.</p>'
    gleich("Überschrift ohne Link ist Thema", bewerte(h, infos, codes, "de", J)[0], [])
    h = '<p>Die <a href="/products/sportuhr-wd">Sportuhr Herren wasserdicht</a> – CHF 18.90</p>'
    gleich("Linktext = Produkttitel", bewerte(h, infos, codes, "de", J)[0], [])
    h = '<p>Die <a href="/products/sportuhr-wd">Sportuhr wasserdicht Chronograph</a> – CHF 18.90</p>'
    gleich("Linktext = alter Titel → weg", anwenden(h, bewerte(h, infos, codes, "de", J)[2]), '<p>Die <a href="/products/sportuhr-wd">Sportuhr Chronograph</a> – CHF 18.90</p>')
    h = '<p><a href="/products/brille-ohne"><img alt="Brille UV400"></a> Schön.</p>'
    gleich("alt-Text ignoriert", bewerte(h, infos, codes, "de", J)[0], [])
    # B5 Versand: Schwelle und Preis
    h = "<p>Gratis-Versand ab CHF 49 · Versand CHF 7.00 · 30 Tage Rückgabe</p>"
    neu = anwenden(h, bewerte(h, infos, codes, "de", J)[2])
    gleich("Schwelle + Versandpreis", ("ab CHF 50" in neu, "Versand CHF 4.90" in neu), (True, True))
    h = "<p>Gratis-Versand ab CHF 50 · Versand CHF 4.90 · Versand nach Liechtenstein CHF 14.90</p>"
    gleich("gültiger Versand ok", bewerte(h, infos, codes, "de", J)[0], [])
    # B6 Lieferzeit: bei Produktlink 10–20 bzw. CH-Lager 1–3; allgemeine Zusage nur «je nach Artikel»
    h = '<p>Die <a href="/products/cj-lampe">Lampe</a> ist in 2–3 Werktagen bei dir.</p>'
    gleich("Direktversand 2–3 → Grenzfall", len(bewerte(h, infos, codes, "de", J)[1]), 1)
    h = '<p>Die <a href="/products/fortura-kerze">Kerze</a> ist in 2–3 Werktagen bei dir.</p>'
    gleich("CH-Lager 2–3 ok", bewerte(h, infos, codes, "de", J)[0], [])
    h = "<p><strong>Wie schnell?</strong> In der Regel 7–14 Werktage innerhalb der Schweiz.</p>"
    gleich("allgemeine Zusage 7–14 → Grenzfall", len(bewerte(h, infos, codes, "de", J)[1]), 1)
    h = "<p>Die Lieferzeit steht auf jeder Produktseite: ab Schweizer Lager meist 2–3 Werktage, Druck auf Bestellung 7–14 Werktage.</p>"
    gleich("Lieferweg genannt ok", bewerte(h, infos, codes, "de", J)[0], [])
    # B7 FR nachziehen: nur DE-Schlüssel; FR ohne die Stelle = nicht fehlend
    de = '<p>Die <a href="/products/brille-ohne">Brille</a> mit UV400 für CHF 16.90.</p>'
    de_ae = bewerte(de, infos, codes, "de", J)[2]
    fr = ('<p>Les <a href="/fr/products/brille-ohne">lunettes</a> avec UV400 pour CHF 16.90. '
          'Les <a href="/fr/products/herrenuhr-quarz">montre</a> avec verre saphir.</p>')
    fneu, gemacht, fehlend = fr_nachziehen(fr, de_ae, infos, codes, J)
    gleich("FR nachgezogen, nur DE-Schlüssel", ("UV400" in fneu, "verre saphir" in fneu, fehlend), (False, True, []))
    fneu, gemacht, fehlend = fr_nachziehen("<p>Sans lunettes.</p>", de_ae, infos, codes, J)
    gleich("FR ohne Stelle: nicht fehlend", fehlend, [])
    # B8 Handfälle idempotent
    art = {"id": "x", "handle": "diffuser-kaufen-schweiz-2026", "body": "<ul><li>✅ Versand 7-14 Tage</li></ul>", "summary": ""}
    plan = handfix_plan([art])
    gleich("Handfall geplant", plan[0][2], "<ul><li>✅ Lieferzeit je nach Artikel 2–3 bis 10–20 Werktage</li></ul>")
    gleich("Handfall idempotent", handfix_plan([dict(art, body=plan[0][2])]), [])

    if os.environ.get("RV_MUTATION") != "1" and not fehler:
        import subprocess
        import tempfile
        quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
        mutanten = [
            ("Status ignoriert", 'if info.get("status") != "ACTIVE":\n        return False', 'if False:\n        return False'),
            ("endsAt ignoriert", 'if datetime.datetime.fromisoformat(info["endsAt"].replace("Z", "+00:00")) <= j:', 'if False:'),
            ("Ersatzsatz aus", 'ersatz = SPAR_SATZ.match(satz_txt) and not hat_ersatz', 'ersatz = False and not hat_ersatz'),
            ("Doppel-WELCOME10", 'hat_ersatz = ERSATZ_CODE in html', 'hat_ersatz = False'),
            ("Block-Entfernung aus", 'blk = _block_nur_satz(html, s0, s1, *f["abschnitt"])', 'blk = None'),
            ("Prozentprüfung aus", 'if zahl != soll:', 'if False:'),
            ("Mindestbestellung aus", 'if mm and info.get("mindest") is not None', 'if False and info.get("mindest") is not None'),
            ("Code-Kontext aus", 'if w not in shop_codes and not ((CODE_KONTEXT.search(vor)', 'if w not in shop_codes and not ((True'),
            ("Code im Tag", 'if RP._in_tag(html, p):\n                continue\n            vor = html', 'if False:\n                continue\n            vor = html'),
            ("Betrags-Code aus", 'elif info.get("betrag") is not None and mp:', 'elif False:'),
            ("UV-Abschwächung aus", '(r"UV\\s?-?400(?:-Schutz|\\s+Schutz)?", "UV-Schutz", "UV", "de"),', ''),
            ("UV-Bedingung aus", 'if bed and bed[0] == "UV" and not (info and UV_SCHUTZ.search(_produkt_text(info))):', 'if False:'),
            ("Sprachfilter aus", 'if len(bed) > 1 and bed[1] != lang:', 'if False:'),
            ("Grossschreibung immer", 'and re.search(r"(?:^|[.!?>:]|✅|☀️)\\s*$", html[max(0, st - 12):st]):', ':'),
            ("Merkmalliste aus", 'if tag != "li":\n                continue', 'if True:\n                continue'),
            ("Kollektion zählt", 'and not re.search(r"/collections/", html[abs_liste[j][0]:abs_liste[j][1]]):', ':'),
            ("Liste davor zählt", 'if not nur_block:\n                continue\n',
             'if not nur_block:\n                nx = [l for k in range(i + 1, min(i + 5, len(abs_liste))) for l in links_je[k]]\n'
             '                nur_block = nx[0][2] if nx else None\n            if not nur_block:\n                continue\n'),
            ("Satzende aus", 'if len(zw) <= 220 and not SATZ_ENDE.search(zw):', 'if len(zw) <= 220:'),
            ("Titel-Beleg aus", 'if f["im_link"] and info and _gleicher_titel(', 'if False and _gleicher_titel('),
            ("Titel-Vergleich aus", 'return bool(a) and (a in b or b in a)', 'return True'),
            ("Gegenbeleg aus", 'if art in GEGEN and GEGEN[art].search(t)', 'if False and GEGEN[art].search(t)'),
            ("ATM-Umrechnung aus", 'werte.add(("m", int(w.group(1)) * 10))', 'werte.add(("m", int(w.group(1))))'),
            ("Spritzwasser zählt", 'if WASSER_JA.search(t) and not re.search(r"spritzwasser", t, re.I)', 'if WASSER_JA.search(t)'),
            ("Schwelle aus", 'if abs(wert - SCHWELLE) > 0.005:', 'if False:'),
            ("Versandpreis aus", 'if abs(wert - VERSANDPREIS) > 0.005 and wert < 10', 'if False'),
            ("CH-Lager aus", 'if ch and bis <= 3:', 'if False:'),
            ("je nach Artikel aus", 'if (von, bis) == (10, 20) or JE_NACH.search(satz):', 'if (von, bis) == (10, 20):'),
            ("FR-Filter aus", 'nimm = [x for x in aend if x[5] in soll]', 'nimm = aend'),
            ("FR-sauber aus", 'fehlend = [k for k in fehlend if (k[0], k[1]) in offen', 'fehlend = [k for k in fehlend if True'),
            ("Handfall nicht idempotent", 'if html.count(alt) == 1:', 'if True:'),
        ]
        ueberlebt = []
        with tempfile.TemporaryDirectory() as td:
            for name, alt, neu in mutanten:
                if alt not in quelle:
                    ueberlebt.append(name + " (Muster fehlt)")
                    continue
                pf = os.path.join(td, "ratgeber_versprechen_mut.py")
                open(pf, "w", encoding="utf-8").write(quelle.replace(alt, neu, 1))
                umg = dict(os.environ, RV_MUTATION="1", PYTHONPATH=HIER)
                rc = subprocess.run([sys.executable, pf, "--selbsttest"], env=umg, cwd=HIER,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
                if rc == 0:
                    ueberlebt.append(name)
        if ueberlebt:
            fehler.append("Mutanten überlebt: " + ", ".join(ueberlebt))
        else:
            print("Mutationsprobe %d/%d gefangen" % (len(mutanten), len(mutanten)))
    if fehler:
        print("SELBSTTEST FEHLER (%d von %d):\n  " % (len(fehler), n[0]) + "\n  ".join(fehler))
        return 1
    print("SELBSTTEST OK (%d Kanarien)" % n[0])
    return 0


if __name__ == "__main__":
    main()
