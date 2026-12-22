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
REGEL C — Mengenrabatt-Versprechen (17.12.2026; rein: `mengen_regeln()`, `mengen_finden()`, `mengen_urteil()`, `mengen_bewerten()`), DE + FR,
  Artikel, Seiten und Kollektionen (bis 17.12. Seiten nur gemeldet; jetzt geschrieben ausser NUR_MELDEN_SEITEN und JSON-LD):
  · Paar «ab N Stück/Artikeln … P %» (auch «P % dès N pièces», «N+ Artikel», Zahlwörter) im selben Teilsatz, sonst die Prozentzahl eines
    Teilsatzes ohne eigene Mengenangabe; der Satz braucht Rabatt-Kontext (Rabatt/rabais/réduction/automatisch/Warenkorb/panier …).
  · Wahrheit = LIVE aktive automatische Rabatte (Status ACTIVE, endsAt in der Zukunft, Mindestmenge, Prozent, allItems oder Kollektionen).
    Gültig, wenn ein Rabatt mit genau N/P existiert UND (er gilt für alle Artikel ODER alle Produkte, die der Block verlinkt, sind in seiner
    Kollektion (Product.inCollection) ODER — ohne Produktlink — Satz/Block grenzen ein: «ausgewählte Artikel», «dieser Auswahl»,
    «sélection», Link auf die Rabatt-Kollektion).
  · Ungültig → Block entfernen, wenn er nur aus diesem Satz besteht (nie im JSON-LD); sonst Grenzfall (von Hand, FAQ + JSON-LD gemeinsam).

SEIT 17.12.2026 (zweite Stufe, dropship/SEITEN-VERSPRECHEN-1712.md): ALLE Regeln laufen auch über veröffentlichte SEITEN (ohne internal-*) und
KOLLEKTIONSTEXTE (published_status:published), DE + FR, und werden dort auch GESCHRIEBEN (pageUpdate / collectionUpdate nur descriptionHtml;
FR per translationsRegister mit frischem Digest). Ausnahme NUR_MELDEN_SEITEN (Impressum, Policies …): Befund = Grenzfall. Neu: Regel D (Spar-
Versprechen), E (Prozent-Rabatt ohne Code/Menge), LI (Liechtenstein ohne Gratisversand, CHF 14.90, Lieferzeit 15–45 Tage ist wahr) — siehe Teil D.
Sicherung Seiten/Kollektionen: dropship/seiten-versprechen-1712/vorher.json; HANDFIX-Schlüssel «seite:<handle>» / «kollektion:<handle>».

  python3 automation/ratgeber_versprechen_wache.py              Trockenlauf: Befunde + geplante Änderungen (schreibt nichts)
  SCHARF=1 python3 automation/ratgeber_versprechen_wache.py     schreibt body/summary (articleUpdate) + FR derselben Felder (translationsRegister
                                                                mit frischem Digest; nur wo FR existiert und vorher nicht outdated war)
                                                                Sicherung vorher: dropship/ratgeber-versprechen-1712/vorher.json
  python3 automation/ratgeber_versprechen_wache.py --wache      eine Zeile «RATGEBER-VERSPRECHEN: ok — …» / «⚠️ RATGEBER-VERSPRECHEN: …»
                                                                (Exit 0 / 2 = Befund / 3 = unklar); liest nur
  python3 automation/ratgeber_versprechen_wache.py --selbsttest Kanarien aus echten Fällen + Mutationsprobe (kein Netz)
"""
import datetime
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
LI_LIEFERZEIT = (15, 45)   # Liechtenstein: eigene Linie, «in der Regel 15–45 Tage» (versand-lieferung, faq-versand-lieferung) ist wahr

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
            if (von, bis) == (10, 20) or JE_NACH.search(satz) or ((von, bis) == LI_LIEFERZEIT and re.search(r"Liechtenstein", satz)):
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
        if JE_NACH.search(satz) or ((von, bis) == LI_LIEFERZEIT and re.search(r"Liechtenstein", RP._text(html[max(0, m.start() - 250):m.start()]))):
            continue
        f = {"art": "lieferzeit", "pos": m.start(), "ende": m.end(), "kontext": satz[:150]}
        befunde.append((f, "allgemeine Lieferzusage %d–%d Tage" % (von, bis)))
        grenz.append((f, "allgemeine Lieferzusage «%s» — von Hand" % satz[:140]))
    return befunde, grenz, aend, belegt_n


# ---------------------------------------------------------------- Teil C: Mengenrabatt-Versprechen (rein) — 17.12.2026
# ANLASS: 6 Artikel versprachen «ab 2 Artikeln automatisch 10 %» — der automatische Rabatt «Bundle: 2+ Artikel -10%» ist seit 27.10.2026
# EXPIRED; seither gilt nur noch die Kollektion mengenrabatt-ab-2-stueck (Tag mengenrabatt-a: ab 2 Stück 5 %, ab 3 Stück 10 %) bzw.
# mengenrabatt-ab-3-stueck (Tag mengenrabatt-b: ab 3 Stück 5 %). Wahrheit = die LIVE aktiven automatischen Rabatte, nicht diese Zeile.
# REGEL: Paar (N Stück, P %) in einem Teilsatz mit Rabatt-Kontext im Satz. Gültig, wenn ein aktiver automatischer Rabatt mit Mindestmenge N
# und P % existiert UND (er gilt für alle Artikel ODER alle im selben Block verlinkten Produkte sind in seiner Kollektion ODER — ohne
# Produktlink — der Satz/Block grenzt ein: «ausgewählte Artikel», «dieser Auswahl», «sélection…» oder Link auf die Rabatt-Kollektion).
# Sonst Befund; besteht der Block nur aus diesem Satz (und steht er nicht im JSON-LD), fällt der Block weg, sonst Grenzfall (von Hand).

ZAHLWORT = {"zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5}
MENGE_Q = re.compile(r"(?:\bab|\bdès|\bà partir de)\s+(?:dem\s+)?(\d|zwei|drei|vier|fünf|deux|trois|quatre|cinq)"
                     r"(?:\s+(?:Artikeln?|Stück|Stk\.?|Produkten?|Teilen|articles?|pièces?|produits?)\b|(?=\s*(?:[),.;(]|$)))"
                     r"|\b(\d)\s?\+\s?(?:Artikel|Stück|articles?|pièces?)", re.I)
MENGE_P = re.compile(r"(?<![\d.,])[-−–]?\s?(\d{1,2})\s?%")
MENGE_KONTEXT = re.compile(r"rabatt|rabais|réduction|remise|nachlass|günstiger|sparst|économ|automatisch|automatiquement|warenkorb|panier", re.I)
MENGE_SCOPE = re.compile(r"ausgewählt|dieser Auswahl|bestimmte[nr]? Artikel|mit Mengenrabatt-Hinweis|sélectionn|cette sélection|certains articles", re.I)
MENGE_SATZ = re.compile(r"(?<=[a-zäöüéèàç0-9%)»])(?<![Ss]tk)[.!?](?=\s|$|\")|\"|\n")   # «Stk.» ist kein Satzende (Prüfer 17.12.)
MENGE_TEIL = re.compile(r"[,;]|\s[—–]\s(?!\d)")


def mengen_regeln(nodes, jetzt=None):
    """Rein. automaticDiscountNodes-Knoten (wie die API sie liefert) → Liste {n, p, alle, kollektionen:set(handles), produkte:set(handles), titel} der JETZT
    gültigen Mengenrabatte (Status ACTIVE, endsAt in der Zukunft, Mindestmenge, Prozent)."""
    j = jetzt or _jetzt()
    out = []
    for nd in nodes:
        d = nd.get("automaticDiscount") or {}
        if d.get("status") != "ACTIVE":
            continue
        if d.get("endsAt"):
            try:
                if datetime.datetime.fromisoformat(d["endsAt"].replace("Z", "+00:00")) <= j:
                    continue
            except ValueError:
                pass
        mq = (d.get("minimumRequirement") or {}).get("greaterThanOrEqualToQuantity")
        val = ((d.get("customerGets") or {}).get("value") or {})
        if not mq or val.get("percentage") is None:
            continue
        items = (d.get("customerGets") or {}).get("items") or {}
        kolls = {c["handle"] for c in ((items.get("collections") or {}).get("nodes") or [])}
        out.append({"n": int(mq), "p": int(round(float(val["percentage"]) * 100)), "alle": bool(items.get("allItems")),
                    "kollektionen": kolls, "produkte": {x["handle"] for x in ((items.get("products") or {}).get("nodes") or [])}, "titel": d.get("title") or ""})
    return out


def _klartext(html, a, b):
    """Text des Blocks [a,b) ohne Tags (Tag = ein Leerzeichen), &nbsp;/NBSP = Leerzeichen → (text, idx) mit idx[i] = HTML-Position."""
    t, idx, i = [], [], a
    while i < b:
        c = html[i]
        if c == "<":
            k = html.find(">", i, b)
            k = b - 1 if k < 0 else k
            t.append(" ")
            idx.append(i)
            i = k + 1
            continue
        for ent, ers in (("&nbsp;", " "), ("&#160;", " "), ("&amp;", "&")):
            if html.startswith(ent, i):
                t.append(ers)
                idx.append(i)
                i += len(ent)
                break
        else:
            t.append(" " if c == "\xa0" else c)
            idx.append(i)
            i += 1
    return "".join(t), idx


def mengen_finden(html):
    """Rein. → Liste {n, p, pos, ende (HTML), satz (HTML s0,s1), abschnitt, handles (Produktlinks im Block), scope (bool), links_koll
    (Kollektions-Handles im Block), im_script, kontext}."""
    funde = []
    for (a, b, tag) in RP.abschnitte(html):
        if not MENGE_Q.search(RP._text(html[a:b])) and "+" not in html[a:b]:
            continue
        text, idx = _klartext(html, a, b)
        seg = html[a:b]
        handles = sorted({m.group(1).lower() for m in RP.LINK_RE.finditer(seg)})
        links_koll = set(re.findall(r"/collections/([a-z0-9\-]+)(?!/products)", seg))
        grenzen = [0] + [m.end() for m in MENGE_SATZ.finditer(text)] + [len(text)]
        for si in range(len(grenzen) - 1):
            s0, s1 = grenzen[si], grenzen[si + 1]
            satz = text[s0:s1]
            if not MENGE_KONTEXT.search(satz):
                continue
            # Paarung: zuerst im selben Teilsatz («ab 2 Stück 5 %, ab 3 Stück 10 %»); hat der Teilsatz keine Prozentzahl, die nächste Prozentzahl
            # des Satzes aus einem Teilsatz OHNE eigene Mengenangabe («Dès 2 articles dans le panier, vous obtenez … 10 %»)
            teile = [0] + [m.end() for m in MENGE_TEIL.finditer(satz)] + [len(satz)]
            tq, tp = [], []
            for ti in range(len(teile) - 1):
                t0, t1 = s0 + teile[ti], s0 + teile[ti + 1]
                tq.append([q for q in MENGE_Q.finditer(text, t0, t1)])
                tp.append([(m.start(), m.end(), int(m.group(1))) for m in MENGE_P.finditer(text, t0, t1)])
            frei = [x for ti in range(len(tq)) if not tq[ti] for x in tp[ti]]
            for ti in range(len(tq)):
                for q in tq[ti]:
                    w = (q.group(1) or q.group(2) or "").lower()
                    n = int(w) if w.isdigit() else ZAHLWORT.get(w)
                    ps = tp[ti] or frei
                    if not n or n < 2 or not ps:
                        continue
                    p = min(ps, key=lambda x: min(abs(x[0] - q.end()), abs(q.start() - x[1])))
                    st, en = min(q.start(), p[0]), max(q.end(), p[1])
                    while st < en and text[st] == " ":
                        st += 1
                    h0 = idx[s0] if s0 < len(idx) else b
                    h1 = (idx[s1 - 1] + 1) if s1 - 1 < len(idx) else b
                    vor = html[:idx[st]].lower()
                    im_script = vor.rfind("<script") > vor.rfind("</script")
                    funde.append({"n": n, "p": p[2], "pos": idx[st], "ende": idx[en - 1] + 1, "satz": (h0, h1), "abschnitt": (a, b),
                                  "handles": handles, "scope": bool(MENGE_SCOPE.search(satz) or MENGE_SCOPE.search(text)),
                                  "links_koll": links_koll, "im_script": im_script, "art": "mengenrabatt",
                                  "kontext": re.sub(r"\s+", " ", satz).strip()[:150]})
    return funde


def mengen_urteil(f, regeln, mitglied):
    """Rein. → (ok, grund). mitglied = {produkt-handle: set(kollektions-handles)} (nur Rabatt-Kollektionen nötig)."""
    # 22.12.2026 Wickel-Kombi: ein automatischer Rabatt NUR auf ein Produkt (items.products). Er gilt für Aussagen, deren verlinkte Produkte alle dazugehören —
    # und er macht dort die kleinere Kollektions-Stufe («ab 2 Stück 5 %») zur veralteten Aussage.
    eigen = [r for r in regeln if f["handles"] and r.get("produkte") and set(f["handles"]) <= r["produkte"]]
    if any(r["n"] == f["n"] and r["p"] == f["p"] for r in eigen):
        return True, "Produktrabatt «%s»" % next(r["titel"] for r in eigen if r["n"] == f["n"] and r["p"] == f["p"])
    besser = [r for r in eigen if r["n"] == f["n"] and r["p"] > f["p"]]
    if besser:
        return False, "veraltet: für dieses Produkt gilt «%s»" % besser[0]["titel"]
    kand = [r for r in regeln if r["n"] == f["n"] and r["p"] == f["p"] and (r["alle"] or r["kollektionen"])]
    if not kand:
        aktiv = ", ".join("ab %d → %d %%%s" % (r["n"], r["p"], "" if r["alle"] else " (nur " + "/".join(sorted(r["kollektionen"] | r.get("produkte", set()))) + ")") for r in regeln)
        return False, "kein aktiver automatischer Rabatt «ab %d Stück %d %%» (aktiv: %s)" % (f["n"], f["p"], aktiv or "keiner")
    if any(r["alle"] for r in kand):
        return True, "gilt für alle Artikel"
    kolls = set().union(*(r["kollektionen"] for r in kand))
    if f["handles"]:
        fehlt = [h for h in f["handles"] if not (mitglied.get(h) or set()) & kolls]
        if fehlt:
            return False, "verlinkte Produkte nicht in %s: %s" % ("/".join(sorted(kolls)), ", ".join(fehlt[:3]))
        return True, "Produkt in %s" % "/".join(sorted(kolls))
    if f["scope"] or f["links_koll"] & kolls:
        return True, "eingegrenzt auf die Auswahl"
    return False, "allgemein versprochen, gilt nur für %s" % "/".join(sorted(kolls))


def mengen_bewerten(html, regeln, mitglied):
    """Rein. → (befunde, grenz, aend). aend nur, wenn der Block allein aus dem Satz besteht und nicht im JSON-LD steht."""
    befunde, grenz, aend = [], [], []
    erledigt = set()
    for f in mengen_finden(html):
        ok, grund = mengen_urteil(f, regeln, mitglied)
        if ok:
            continue
        befunde.append((f, "Mengenrabatt «ab %d / %d %%»: %s" % (f["n"], f["p"], grund)))
        if f["satz"] in erledigt:
            continue
        erledigt.add(f["satz"])
        blk = None if f["im_script"] else _block_nur_satz(html, f["satz"][0], f["satz"][1], *f["abschnitt"])
        if blk:
            aend.append((blk[0], blk[1], "", "Mengenrabatt «ab %d / %d %%» (%s): Block entfernt «%s»" % (f["n"], f["p"], grund, f["kontext"][:80]),
                         "mengen", ("mengen", f["n"], f["p"])))
        else:
            grenz.append((f, "Mengenrabatt «ab %d / %d %%» (%s)%s — von Hand «%s»" % (f["n"], f["p"], grund,
                                                                                  " [JSON-LD]" if f["im_script"] else "", f["kontext"][:140])))
    return befunde, grenz, aend


# ---------------------------------------------------------------- Teil D: Spar-, Rabatt- und Liechtenstein-Versprechen (rein) — 17.12.2026
# ANLASS: Seiten versprechen «Spar 20 CHF mit unserem Travel-Set» (reise-packliste-1-woche), «Vatertag-Box (Spare CHF 70)», «Studenten-Starter-
# Box – CHF 89.90 (spare 35!)» — die Sets gibt es nicht, der Link führt auf eine Kollektion. REGEL D: Spar-Versprechen («spar(e|st) N CHF»,
# «N % günstiger», «Set-Preis») gilt nur, wenn es einem verlinkten PRODUKT zugeordnet ist (wie Regel B) und dieses einen Vergleichspreis mit
# mindestens dieser Ersparnis hat (CHF: Vergleichspreis − Preis ≥ N; %: Ersparnis ≥ N %; «Set-Preis»: Produkt ist ein Set/Bundle oder hat einen
# Vergleichspreis). Codes (Regel A), Mengenrabatte (C), Empfehlungs-/Newsletter-Gutscheine und Energie/Platz/Zeit-Ersparnis sind ausgenommen.
# Unbelegt → Klammerzusatz «(Spare CHF 70)» chirurgisch weg; ganzer Block aus nur diesem Satz ohne Link → Block weg; sonst Grenzfall (Hand).
# REGEL E: «N % Rabatt» ohne Code und ohne Mengenangabe braucht einen aktiven Rabatt mit genau N % (Code oder automatisch); Spannen
# («10-30% Rabatt», Marktaussage) zählen nicht. REGEL LI: «Liechtenstein» + Gratisversand im selben Teilsatz (ohne «kein/ohne/pas de/sans»)
# = Befund (Hand); Versandpreis direkt nach «Liechtenstein» muss CHF 14.90 sein (eindeutig → Zahl ersetzt).

LI_VERSAND = 14.90
_T = r"(?:\s|&nbsp;|<[^>]{0,60}>)+"        # Leerraum, auch über Tags: «spart <strong>CHF 5</strong>»
SPAR_RE = re.compile(
    r"(?P<verb>\b(?:spar(?:e|st|t)?|économise[rz]?|économises)(?:" + _T + r"du)?" + _T + r"(?:(?:nochmals|nochmal|zusätzlich|bis\s+zu|jusqu'à|encore)" + _T + r")?"
    r"(?:(?:CHF|Fr\.)\s?(?P<z1>\d{1,3}(?:[.,]\d{2})?)|(?P<z2>\d{1,3}(?:[.,]\d{2})?)\s?(?P<e2>%|CHF|Franken|francs|Prozent)?)(?![\d.,]\d))"
    r"|(?P<z3>\d{1,3}(?:[.,]\d{2})?)\s?(?P<e3>%|CHF|Franken|Prozent)" + _T + r"(?:sparen|günstiger|billiger|moins\s+cher|d'économie)\b"
    r"|(?P<set>\b(?:Set-?Preis|Bundle-?Preis|Paketpreis|Kombi-?Preis|prix\s+(?:du\s+)?(?:set|lot|pack))\b)", re.I)
SPAR_AUS = re.compile(r"\bcode\b|gutschein|coupon|rabattcode|newsletter|anmeld|empfehl|freund|dankesch|erste[nr]? bestellung|première commande|"
                      r"parrain|ersten mal|warenwert|bestellwert|ab\s+\d\s+(?:stück|artikel)|dès\s+\d\s+(?:articles|pièces)|mengenrabatt", re.I)
SPAR_NICHT_GELD = re.compile(r"^\s*(?:an\s+)?(?:Energie|Strom|Wasser|Platz|Zeit|Akku|Heizkosten|Stromkosten|énergie|place|temps|d'énergie)", re.I)
SPAR_KLAMMER = re.compile(r"\s*\((?:spare?|spar|sparst du|économise[zr]?)\s+(?:CHF\s?|Fr\.\s?)?\d{1,3}(?:[.,]\d{2})?(?:\s?(?:CHF|Franken|%))?\s*!?\)", re.I)
SET_TITEL = re.compile(r"\bset\b|bundle|\bkit\b|\d+\s?er[\s-]|\d+[\s-]?(?:teilig|stück|stk|pcs|pack)|\bbox\b|\bduo\b|\btrio\b", re.I)
RABATT_RE = re.compile(r"(?<![\d–-])(\d{1,2})\s?%\s*(?:Rabatt|rabais|de réduction|Nachlass)|(?:Rabatt|rabais|réduction)\s+(?:von\s+|de\s+)?(\d{1,2})\s?%(?!\s*[–-]\s*\d)", re.I)
LI_GRATIS = re.compile(r"gratis|kostenlos|versandkostenfrei|gratuit|offert", re.I)
LI_NEIN = re.compile(r"\bkein|\bohne\b|pas de|\bsans\b|nicht", re.I)
LI_TEILGRENZE = re.compile(r"[.!?](?=\s|$)|(?<!\d)[.!?](?!\d)|[·;\n]")     # Teilsatz-Grenze; «CHF 14.90» trennt nicht, «CHF 4.90. Nach» schon
LI_PREIS = re.compile(r"Liechtenstein[^.<]{0,60}?CHF\s?(\d{1,3}[.,]\d{2})", re.I)


def _ersparnis(info):
    """→ (max. Ersparnis CHF, max. Ersparnis %) aus den Varianten (Vergleichspreis − Preis)."""
    chf = pct = 0.0
    for v in (info or {}).get("varianten_preise") or []:
        p, c = v
        if c and c > p:
            chf = max(chf, c - p)
            pct = max(pct, (c - p) / c * 100)
    return chf, pct


def _zuordnung(html, a, b, p, e, links):
    """Produkt-Handle für eine Aussage [p,e) im Abschnitt [a,b) — wie Regel B: im Linktext, im selben Satz davor (≤ 220) oder danach (≤ 160),
    oder kurze Zeile mit genau EINEM Produkt."""
    drin = [l for l in links if l[0] <= p < l[1]]
    if drin:
        return drin[0][2]
    vorher = [l for l in links if l[1] <= p]
    if vorher:
        zw = RP._text(html[vorher[-1][1]:p])
        if len(zw) <= 220 and not SATZ_ENDE.search(zw):
            return vorher[-1][2]
    nachher = [l for l in links if l[0] >= e]
    if nachher:
        zw = RP._text(html[e:nachher[0][0]])
        if len(zw) <= 160 and not SATZ_ENDE.search(zw):
            return nachher[0][2]
    if len({l[2] for l in links}) == 1 and len(RP._text(html[a:b])) <= 160:
        return links[0][2]
    return None


def spar_bewerten(html, infos, codes_info=None, mengen=None):
    """Rein. Regeln D (Spar-Versprechen), E (Prozent-Rabatt ohne Code) und LI. → (befunde, grenz, aend)."""
    befunde, grenz, aend = [], [], []
    aktive_pct = {int(round(i["prozent"] * 100)) for i in (codes_info or {}).values()
                  if i and i.get("prozent") is not None and code_gueltig(i)[0]} | {r["p"] for r in ((mengen or ([], {}))[0] or [])}
    for (a, b, tag) in RP.abschnitte(html):
        seg = html[a:b]
        if re.search(r"<script\b", seg, re.I):
            continue
        links = [(a + m.start(), a + m.end(), m.group(1).lower()) for m in RP.LINK_RE.finditer(seg)]
        for m in SPAR_RE.finditer(html, a, b):
            p, e = m.start(), m.end()
            if RP._in_tag(html, p):
                continue
            s0, s1 = _satz(html, p, e, a, b)
            satz = RP._text(html[s0:s1])
            if SPAR_AUS.search(satz) or (m.group("verb") and SPAR_NICHT_GELD.match(RP._text(html[e:e + 30]))):
                continue
            if m.group("verb") and m.group("z2") and not m.group("e2") and not re.search(r"\(\s*$", RP._text(html[max(a, p - 3):p]) + " ") \
                    and not re.match(r"\s*!?\)", html[e:e + 3]):
                continue                     # «spart 3 Schritte» — Zahl ohne Einheit nur im Klammerzusatz «(spare 35!)» als Geld
            zahl_s = m.group("z1") or m.group("z2") or m.group("z3")
            einheit = "%" if (m.group("e2") or m.group("e3") or "").lower() in ("%", "prozent") else ("set" if m.group("set") else "chf")
            h = _zuordnung(html, a, b, p, e, links)
            info = infos.get(h) if h else None
            if h and info is None and h in infos:
                continue                     # tote Produktlinks prüft ein anderer Wächter
            ok, grund = False, "kein Produkt verlinkt (Kollektion oder ohne Link) — Ersparnis unbelegt"
            if info:
                chf, pct = _ersparnis(info)
                if einheit == "set":
                    ok = bool(SET_TITEL.search(info.get("titel") or "")) or chf > 0
                    grund = "Produkt ist kein Set/Bundle und hat keinen Vergleichspreis"
                else:
                    z = float(zahl_s.replace(",", "."))
                    ok = (z <= chf + 0.5) if einheit == "chf" else (z <= pct + 0.5)
                    grund = "Vergleichspreis-Ersparnis CHF %.2f / %.0f %% < versprochen %s%s" % (chf, pct, zahl_s, " %" if einheit == "%" else " CHF")
            if ok:
                continue
            f = {"art": "spar", "pos": p, "ende": e, "roh": m.group(0), "handle": h, "abschnitt": (a, b), "kontext": satz[:150]}
            befunde.append((f, "Spar-Versprechen «%s»%s: %s" % (m.group(0).strip(), " → " + h if h else "", grund)))
            if info and info.get("status") != "ACTIVE":
                grenz.append((f, "Spar-Versprechen bei %s (%s) — von Hand «%s»" % (h, info.get("status"), satz[:120])))
                continue
            kl = None
            for k in SPAR_KLAMMER.finditer(html, max(a, p - 4), min(b, e + 4)):
                if k.start() <= p and k.end() >= e - 1 and "<" not in html[k.start():k.end()]:
                    kl = k
            if kl:
                aend.append((kl.start(), kl.end(), "", "Spar-Versprechen «%s» weg (%s)" % (RP._text(kl.group(0)), grund[:60]), "spar", ("spar", RP._text(kl.group(0)))))
                continue
            blk = _block_nur_satz(html, s0, s1, a, b)
            if blk and not re.search(r"<a\b", html[blk[0]:blk[1]], re.I):
                aend.append((blk[0], blk[1], "", "Spar-Versprechen: Block entfernt «%s»" % satz[:80], "spar", ("spar", satz[:40])))
                continue
            grenz.append((f, "Spar-Versprechen «%s» (%s) — von Hand «%s»" % (m.group(0).strip(), grund[:70], satz[:140])))
        # E: Prozent-Rabatt ohne Code/Menge
        for m in RABATT_RE.finditer(html, a, b):
            if RP._in_tag(html, m.start()):
                continue
            s0, s1 = _satz(html, m.start(), m.end(), a, b)
            satz = RP._text(html[s0:s1])
            if CODE_KONTEXT.search(satz + " code") and re.search(r"\bcode\b|gutschein|coupon", satz, re.I):
                continue
            if MENGE_Q.search(satz) or re.search(r"\d\s?[–-]\s?\d{1,2}\s?%", RP._text(html[max(a, m.start() - 12):m.end()])) or re.search(r"newsletter|anmeld|erste[nr]? bestellung|première commande", satz, re.I):
                continue
            n = int(m.group(1) or m.group(2))
            if n in aktive_pct:
                continue
            f = {"art": "rabatt", "pos": m.start(), "ende": m.end(), "kontext": satz[:150]}
            befunde.append((f, "Rabatt «%s» ohne aktiven Rabatt mit %d %%" % (m.group(0), n)))
            grenz.append((f, "Rabatt-Aussage «%s» — kein aktiver Code/Automatik-Rabatt mit %d %%, von Hand «%s»" % (m.group(0), n, satz[:120])))
    # LI: Gratisversand nach Liechtenstein / falscher LI-Versandpreis
    text, idx = _klartext(html, 0, len(html))
    grenzen = [0] + [g.end() for g in LI_TEILGRENZE.finditer(text)] + [len(text)]
    for t0, t1 in zip(grenzen, grenzen[1:]):
        if "Liechtenstein" not in text[t0:t1]:
            continue
        m = re.match(r"\s*(.*?)\s*$", text[t0:t1], re.S)
        m = re.compile(re.escape(m.group(1))).search(text, t0, t1)
        teil = m.group(0)
        if LI_GRATIS.search(teil) and not LI_NEIN.search(teil) and re.search(r"versand|liefer|livraison|exp[ée]di", teil, re.I):
            vor = html[:idx[m.start()]].lower() if m.start() < len(idx) else ""
            if vor.rfind("<script") > vor.rfind("</script"):
                continue
            f = {"art": "li", "pos": idx[m.start()], "ende": idx[m.end() - 1] + 1, "kontext": teil.strip()[:150]}
            befunde.append((f, "Liechtenstein mit Gratisversand"))
            grenz.append((f, "Liechtenstein hat keinen Gratisversand (CHF 14.90) — von Hand «%s»" % teil.strip()[:140]))
    for m in LI_PREIS.finditer(html):
        if RP._in_tag(html, m.start()) or re.search(r"rücksend|retour|ab\s*$|dès\s*$", RP._text(html[m.start():m.start(1)]), re.I):
            continue
        wert = float(m.group(1).replace(",", "."))
        if abs(wert - LI_VERSAND) < 0.005 or abs(wert - SCHWELLE) < 0.005 or not re.search(r"versand|livraison|exp[ée]di|frais|porto", RP._text(m.group(0)), re.I):
            continue
        f = {"art": "li_preis", "pos": m.start(), "ende": m.end(), "kontext": RP._text(m.group(0))[:150]}
        befunde.append((f, "Liechtenstein-Versand CHF %s ≠ 14.90" % m.group(1)))
        neu = "14.90" if "." in m.group(1) else "14,90"
        aend.append((m.start(1), m.end(1), neu, "Liechtenstein-Versand %s → %s" % (m.group(1), neu), "versand", ("li_preis", m.group(1))))
    return befunde, grenz, aend



def bewerte(html, infos, codes_info, lang="de", jetzt=None, mengen=None):
    """Rein. → (befunde, grenz, aend) A + B (+ C, wenn mengen = (regeln, mitglied) gegeben); überlappende Änderungen: die äussere gewinnt
    (Satz weg schlägt Zahl im Satz)."""
    b1, g1, a1 = codes_bewerten(html, codes_info, lang, jetzt)
    b2, g2, a2, _ = versprechen_bewerten(html, infos, lang)
    b3, g3, a3 = mengen_bewerten(html, *mengen) if mengen is not None else ([], [], [])
    b4, g4, a4 = spar_bewerten(html, infos, codes_info, mengen)
    aend = []
    for x in sorted(a1 + a2 + a3 + a4, key=lambda x: (x[0], -(x[1] - x[0]))):
        if any(x[0] < y[1] and y[0] < x[1] for y in aend):
            continue
        aend.append(x)
    return b1 + b2 + b3 + b4, g1 + g2 + g3 + g4, aend


def anwenden(html, aend):
    for (st, en, neu, *_r) in sorted(aend, key=lambda x: x[0], reverse=True):
        html = html[:st] + neu + html[en:]
    return html


def fr_nachziehen(fr_html, de_aend, infos, codes_info, jetzt=None, mengen=None):
    """Rein. Nur Änderungen, deren Schlüssel auch DE geändert hat. → (neues_html, gemacht, fehlend)."""
    _, _, aend = bewerte(fr_html, infos, codes_info, "fr", jetzt, mengen)
    soll = {x[5] for x in de_aend}
    nimm = [x for x in aend if x[5] in soll]
    gefunden = {x[5] for x in nimm}
    fehlend = [k for k in soll if k not in gefunden]
    if fehlend:
        # FR hatte die Stelle nie (Übersetzung ohne Code-Satz / ohne Behauptung) → nichts nachzuziehen, nicht «fehlend»
        bef, _, _ = bewerte(fr_html, infos, codes_info, "fr", jetzt, mengen)
        offen = {("code", x[0]["code"]) for x in bef if x[0].get("code")} | {(x[0].get("art"), x[0].get("handle")) for x in bef if x[0].get("handle")} \
            | {("mengen", x[0]["n"]) for x in bef if x[0].get("art") == "mengenrabatt"}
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
    # 17.12.2026 Seiten (gesichtet, alle ohne FR): erfundene Sets/Boxen mit Spar-Versprechen hinter Kollektionslinks — Set-Name UND Ersparnis
    # gibt es nicht; ersetzt durch den echten Kollektionsnamen (Titel per API gelesen), ohne neues Versprechen.
    ("seite:reise-packliste-1-woche", "body",
     '<h2>🎁 Bundle-Tipp</h2><p>Spar 20 CHF mit unserem <a href="/collections/sub-reise">Travel-Set Premium</a></p>',
     '<h2>🎁 Reise-Tipp</h2><p>Weitere Reise-Helfer findest du in unserer <a href="/collections/sub-reise">Kollektion Reise &amp; Outdoor</a>.</p>',
     "«Spar 20 CHF mit unserem Travel-Set Premium»: kein Set, Link = Kollektion sub-reise (Reise & Outdoor)"),
    ("seite:reise-essentials-sommerferien-2026", "body",
     '<h2>🎁 BONUS: Das komplette Travel-Set</h2><p>Statt einzeln kaufst du das Travel-Set Premium – mit Reisepass-Hülle + Kartenetui + Toilettentasche – '
     'und sparst CHF 20!</p><p><a href="/collections/sub-reise">👉 Travel-Set ansehen</a></p>',
     '<h2>🎁 BONUS: Noch mehr für die Reise</h2><p>Weitere Reise-Helfer findest du gesammelt in unserer Kollektion Reise &amp; Outdoor.</p>'
     '<p><a href="/collections/sub-reise">👉 Reise &amp; Outdoor ansehen</a></p>',
     "«Travel-Set Premium … sparst CHF 20»: kein Set, Link = Kollektion sub-reise"),
    ("seite:maennerpflege-guide-2026", "body",
     '<li><a href="/collections/herren-uhren">🎁 Vatertag-Box (Spare CHF 70)</a></li>', '<li><a href="/collections/herren-uhren">⌚ Herren-Uhren</a></li>',
     "«Vatertag-Box (Spare CHF 70)»: keine Box, Link = Kollektion herren-uhren"),
    ("seite:schweizer-lifestyle-sommer-2026", "body",
     '<li><a href="/products/matte-sport-yoga-set-mit-shorts-und-bh-747905">🏃 Sport-Set (Spare CHF 28)</a></li>\n'
     '<li><a href="/collections/premium-geschenke">💆 Selfcare-Box (Spare CHF 30)</a></li>',
     '<li><a href="/products/matte-sport-yoga-set-mit-shorts-und-bh-747905">🏃 Sport-Set mit Shorts und BH</a></li>\n'
     '<li><a href="/collections/premium-geschenke">🎁 Geschenkideen</a></li>',
     "Sport-Set ohne Vergleichspreis (CHF 31.90, keine Ersparnis); «Selfcare-Box»: keine Box, Link = Kollektion premium-geschenke"),
    ("seite:schweizer-geschenke-herbst-winter-2026", "body",
     '<li><a href="/collections/premium-geschenke">🎄 Weihnachts-Set Deluxe (Spare CHF 40)</a></li>\n'
     '<li><a href="/collections/premium-geschenke">💆 Selfcare-Box (Spare CHF 30)</a></li>\n'
     '<li><a href="/collections/premium-geschenke">🎄 Adventskalender Beauty</a></li>',
     '<li><a href="/collections/premium-geschenke">🎁 Geschenkideen für Herbst und Winter</a></li>',
     "drei erfundene Sets/Boxen mit Ersparnis, alle drei Links = dieselbe Kollektion premium-geschenke"),
    ("seite:studentengeschenke-premium", "body",
     '<h2>Komplett-Set</h2><p>👉 <a href="/collections/geschenke-unter-50-franken">Studenten-Starter-Box</a> – CHF 89.90 (spare 35!)</p>',
     '<h2>Alles an einem Ort</h2><p>👉 <a href="/collections/geschenke-unter-50-franken">Geschenke unter CHF 50</a></p>',
     "«Studenten-Starter-Box – CHF 89.90 (spare 35!)»: keine Box, Link = Kollektion geschenke-unter-50-franken"),
    ("seite:polarisierte-sonnenbrillen-vorteile", "body",
     '<p>Unsere <a href="/products/retro-polarisierte-sonnenbrille-616000">Retro Sonnenbrille</a> erfüllt alle Kriterien – mit UV400 + Polarisation, in 6 Farben.</p>',
     '<p>Unsere <a href="/products/retro-polarisierte-sonnenbrille-616000">Retro Sonnenbrille</a> ist polarisiert, hat UV-Schutz und kommt in 6 Farben.</p>',
     "«erfüllt alle Kriterien» schloss «Etui & Putztuch inklusive» und UV400 ein — Produkt nennt UV-Schutz, kein UV400, kein Etui"),
]


def _hf_passt(a, h):
    """HANDFIX-Schlüssel: «handle» = Artikel; «seite:handle» / «kollektion:handle» = Seite / Kollektion."""
    typ, _, hh = h.rpartition(":")
    return a["handle"] == hh and a.get("typ", "artikel") == (typ or "artikel")


def handfix_plan(arts):
    """Rein. → Liste (dokument, feld, neu_html, [gründe]) für Handfälle, deren «alt» genau einmal vorkommt. Dokumente (mit «felder») oder
    Artikel-Dicts (body/summary direkt)."""
    plan = {}
    for a in arts:
        for h, feld, alt, neu, grund in HANDFIX:
            if not _hf_passt(a, h):
                continue
            start = (a.get("felder") or {}).get(feld, a.get(feld)) or ""
            html = plan.get((a["id"], feld), (a, feld, start, []))[2]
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


def _produkte_teil(gql, teil):
    kopf = ",".join("$h%d:String!" % j for j in range(len(teil)))
    rumpf = " ".join("p%d:productByIdentifier(identifier:{handle:$h%d}){status title tags descriptionHtml "
                     "metafields(first:40){nodes{type value}} variants(first:40){nodes{title sku price compareAtPrice}}}" % (j, j) for j in range(len(teil)))
    d = gql("query(%s){%s}" % (kopf, rumpf), {"h%d" % j: h for j, h in enumerate(teil)})
    infos = {}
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
                    "varianten_preise": [(float(v["price"]), float(v["compareAtPrice"]) if v.get("compareAtPrice") else None) for v in p["variants"]["nodes"]],
                    "ch_lager": bool({"ch-lager", "profil-ch-lager", "schweiz-versand"} & tags) or any(s.startswith("fortura") for s in skus)}
    return infos


def produkte_laden(gql, handles):
    hs = sorted(handles)
    infos = {}
    for teil in RP.parallel({i: (lambda t=hs[i:i + BUENDEL]: _produkte_teil(gql, t)) for i in range(0, len(hs), BUENDEL)}).values():
        infos.update(teil)
    return infos


MENGEN_Q = ("query($c:String){automaticDiscountNodes(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{automaticDiscount{__typename "
            "... on DiscountAutomaticBasic{title status startsAt endsAt minimumRequirement{... on DiscountMinimumQuantity{greaterThanOrEqualToQuantity}} "
            "customerGets{value{... on DiscountPercentage{percentage}} items{... on AllDiscountItems{allItems} "
            "... on DiscountCollections{collections(first:20){nodes{id handle}}} ... on DiscountProducts{products(first:20){nodes{handle}}}}}}}}}}")


def mengen_laden(gql):
    """→ (regeln, kollektions-gids {handle: gid}) der live aktiven automatischen Mengenrabatte."""
    nodes, cur = [], None
    while True:
        d = gql(MENGEN_Q, {"c": cur})["automaticDiscountNodes"]
        nodes += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    gids = {}
    for nd in nodes:
        items = ((nd.get("automaticDiscount") or {}).get("customerGets") or {}).get("items") or {}
        for c in (items.get("collections") or {}).get("nodes") or []:
            gids[c["handle"]] = c["id"]
    return mengen_regeln(nodes), gids


def mitglied_laden(gql, handles, gids):
    """→ {produkt-handle: set(Rabatt-Kollektionen, in denen es ist)} über Product.inCollection (Wahrheit der Kollektion, nicht der Tag)."""
    out = {}
    hs, ks = sorted(handles), sorted(gids)
    if not ks:
        return {h: set() for h in hs}
    for i in range(0, len(hs), BUENDEL):
        teil = hs[i:i + BUENDEL]
        kopf = ",".join(["$h%d:String!" % j for j in range(len(teil))] + ["$k%d:ID!" % k for k in range(len(ks))])
        rumpf = " ".join("p%d:productByIdentifier(identifier:{handle:$h%d}){%s}" % (j, j, " ".join("c%d:inCollection(id:$k%d)" % (k, k) for k in range(len(ks))))
                         for j in range(len(teil)))
        var = {"h%d" % j: h for j, h in enumerate(teil)}
        var.update({"k%d" % k: gids[h] for k, h in enumerate(ks)})
        d = gql("query(%s){%s}" % (kopf, rumpf), var)
        for j, h in enumerate(teil):
            p = d.get("p%d" % j) or {}
            out[h] = {ks[k] for k in range(len(ks)) if p.get("c%d" % k)}
    return out


def pruefen(gql, cache_s=0):
    """Artikel, Seiten (veröffentlicht, ohne internal-*) und Kollektionen (veröffentlicht, mit Text), DE + FR, gegen alle Regeln A–E/LI.
    cache_s > 0 (nur --wache): Texte aus dem gemeinsamen Cache der Preis-Wache (Bündelung im Tageslauf)."""
    los = RP.parallel({"docs": lambda: RP.dokumente_laden(gql, cache_s=cache_s), "codes": lambda: codes_laden(gql), "mengen": lambda: mengen_laden(gql)})
    docs, codes_info, (regeln, gids) = los["docs"], los["codes"], los["mengen"]
    handles, m_handles = set(), set()
    for d in docs:
        for feld, lang, h in RP.felder_je_dok(d):
            for f in versprechen_finden(h):
                handles.add(f["handle"])
            for (a, b, tag) in RP.abschnitte(h):
                seg = h[a:b]
                if LIEFER.search(seg) or SPAR_RE.search(seg):
                    handles |= {m.group(1).lower() for m in RP.LINK_RE.finditer(seg)}
            for f in mengen_finden(h):
                m_handles |= set(f["handles"])
    los = RP.parallel({"infos": lambda: produkte_laden(gql, handles), "mitglied": lambda: mitglied_laden(gql, m_handles, gids)})
    infos, mengen = los["infos"], (regeln, los["mitglied"])
    erg = [(d, dok_bewerten(d, infos, codes_info, mengen)) for d in docs]
    return docs, infos, codes_info, erg, mengen


def dok_bewerten(d, infos, codes_info, mengen, jetzt=None):
    """Rein. Ein Dokument (Artikel/Seite/Kollektion), DE + FR → {feld: (befunde, grenz, aend)}. Nur-melden-Seiten: jede Änderung wird Grenzfall."""
    je = {}
    for feld, lang, h in RP.felder_je_dok(d):
        b, g, ae = bewerte(h, infos, codes_info, lang, jetzt, mengen)
        if RP.nur_melden(d) and ae:
            g = g + [(x, "Nur-melden-Seite: " + x[3]) for x in ae]
            ae = []
        je[feld] = (b, g, ae)
    return je


def main():
    arg = sys.argv[1:]
    if "--selbsttest" in arg:
        sys.exit(selbsttest())
    wache = "--wache" in arg
    scharf = os.environ.get("SCHARF") == "1" and not wache
    try:
        gql = _gql()
        docs, infos, codes_info, erg, mengen = pruefen(gql, RP.CACHE_S if wache else 0)
    except Exception as e:
        print("RATGEBER-VERSPRECHEN: unklar (%s)" % str(e)[:160])
        sys.exit(3)
    z = RP.zaehlen(erg)
    n_codes = sum(1 for _, je in erg for f in je for x in je[f][0] if x[0].get("code"))
    if wache:
        if z["n_abw"]:
            bsp = ["%s/%s" % (d["typ"][:5], d["handle"][:40]) for d, je in erg if any(je[f][0] for f in je)][:3]
            print("%s RATGEBER-VERSPRECHEN: %d Befunde in %d von %d Dokumenten (%s; DE+FR; %d Codes, %d Änderungen eindeutig, %d Grenzfälle) — z. B. %s · %s"
                  % (WARN, z["n_abw"], z["n_dok"], len(docs), ", ".join("%s %d" % kv for kv in sorted(z["je_typ"].items())), n_codes, z["n_aend"],
                     z["n_grenz"], ", ".join(bsp), "SCHARF=1 python3 automation/ratgeber_versprechen_wache.py" if z["n_aend"] else "Grenzfälle von Hand (Liste: Trockenlauf)"))
            sys.exit(2)
        n_m = sum(len(mengen_finden(h)) for d in docs for _, _, h in RP.felder_je_dok(d))
        print("RATGEBER-VERSPRECHEN: ok — %s (DE+FR), %d Shop-Codes geprüft, %d verlinkte Produkte mit Versprechen, "
              "%d Mengenrabatt-Aussagen gegen %d aktive Mengenrabatte" %
              (RP._typen_text(docs), len(codes_info), sum(1 for v in infos.values() if v), n_m, len(mengen[0])))
        sys.exit(0)
    for d, je in erg:
        for feld in je:
            bef, grenz, aend = je[feld]
            for x in aend:
                print("ÄNDERN  %s/%s [%s] %s" % (d["blog"], d["handle"], feld, x[3]))
            for f, txt in grenz:
                print("GRENZ   %s/%s [%s] %s" % (d["blog"], d["handle"], feld, txt))
    print("SUMME: %s, %d Befunde in %d Dokumenten (%d Code-Befunde), %d eindeutige Änderungen (DE+FR), %d Grenzfälle%s"
          % (RP._typen_text(docs), z["n_abw"], z["n_dok"], n_codes, z["n_aend"], z["n_grenz"], "" if scharf else " · TROCKEN (SCHARF=1 schreibt)"))
    hand = handfix_plan(docs)
    for d, feld, _neu, gruende in hand:
        print("HAND    %s/%s [%s] %s" % (d["blog"], d["handle"], feld, " · ".join(gruende)))
    if not scharf or not (z["n_aend"] or hand):
        return

    def sichern(liste):
        for pfad, typen in ((SICHERUNG, ("artikel",)), (RP.SICHERUNG_SEITEN, ("seite", "kollektion"))):
            eintr = [{"wache": "versprechen", "typ": d["typ"], "id": d["id"], "blog": d["blog"], "handle": d["handle"], "felder": d["felder"],
                      "fr": {k: {"value": v["value"], "outdated": v["outdated"]} for k, v in d["fr"].items() if k in RP.FR_KEY.values()},
                      "zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())} for d in liste if d["typ"] in typen]
            if eintr:
                print("Sicherung: %s (+%d)" % (os.path.relpath(pfad, REPO), RP.sicherung_schreiben(pfad, eintr)))

    if hand:
        sichern([d for d, *_r in hand])
        for d, feld, neu_html, gruende in hand:
            if d["fr"].get(RP.FR_KEY[feld]):
                print("HAND %s: hat FR — ausgelassen (FR erst von Hand nachziehen)" % d["handle"])
                continue
            fehler, _ = RP.schreiben(gql, d, {feld: neu_html})
            print("HAND GESCHRIEBEN %s/%s [%s]%s" % (d["typ"], d["handle"], feld, (" FEHLER %s" % fehler) if fehler else ""))
        time.sleep(2)
        docs, infos, codes_info, erg, mengen = pruefen(gql)     # frisch, damit die Regel-Änderungen auf dem neuen Stand rechnen
    zu = [(d, je) for d, je in erg if not RP.nur_melden(d) and any(je[f][2] for f in je)]
    if not zu:
        print("FERTIG: nur Handfälle")
        return
    sichern([d for d, je in zu])
    fr_ok = fr_skip = 0
    for d, je in zu:
        neu = {f: anwenden(d["felder"][f], je[f][2]) for f in d["felder"] if je.get(f) and je[f][2]}
        if neu:
            fehler, rueck = RP.schreiben(gql, d, neu)
            if fehler:
                print("FEHLER %s/%s: %s" % (d["typ"], d["handle"], fehler))
                continue
            for k, v in neu.items():
                if (rueck.get(k) or "") != v:
                    print("HINWEIS %s [%s]: Rücklese weicht ab (Normalisierung) — Nachlauf --wache prüft" % (d["handle"], k))
        ok, skip = RP.fr_schreiben(gql, d, je, lambda h: bewerte(h, infos, codes_info, "fr", None, mengen)[2], d["fr"])
        fr_ok += ok
        fr_skip += skip
        print("GESCHRIEBEN %s/%s: %d Änderungen" % (d["blog"], d["handle"], sum(len(je[f][2]) for f in je)))
    print("FERTIG: %d Dokumente geschrieben, FR %d Felder registriert, %d FR-Felder ausgelassen" % (len(zu), fr_ok, fr_skip))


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

    # C Mengenrabatt (17.12.2026, echte Fälle): Live-Knoten wie die API — Bundle 2+ −10 % EXPIRED, A (ab 2 → 5 %, ab 3 → 10 %), B (ab 3 → 5 %)
    KN = lambda st, n, pr, kolls=None, ende=None, titel="": {"automaticDiscount": {"title": titel, "status": st, "endsAt": ende,
        "minimumRequirement": {"greaterThanOrEqualToQuantity": str(n)}, "customerGets": {"value": {"percentage": pr},
        "items": {"allItems": True} if kolls is None else {"collections": {"nodes": [{"handle": k} for k in kolls]}}}}}
    knoten = [KN("EXPIRED", 2, 0.1, None, "2026-10-27T06:36:00Z", "Bundle: 2+ Artikel -10%"), KN("EXPIRED", 3, 0.1, None, "2026-10-27T06:36:00Z"),
              KN("ACTIVE", 2, 0.05, ["mengenrabatt-ab-2-stueck"]), KN("ACTIVE", 3, 0.1, ["mengenrabatt-ab-2-stueck"]),
              KN("ACTIVE", 3, 0.05, ["mengenrabatt-ab-3-stueck"]), {"automaticDiscount": {"status": "ACTIVE", "title": "Gratis-Versand ab CHF 50"}},
              KN("ACTIVE", 2, 0.15, None, "2026-11-30T22:59:59Z", "Black Week (Status hinkt nach)"), KN("SCHEDULED", 2, 0.2, None, None, "Neujahr geplant")]
    regeln = mengen_regeln(knoten, J)
    gleich("nur 3 aktive Mengenrabatte", sorted((r["n"], r["p"], r["alle"]) for r in regeln), [(2, 5, False), (3, 5, False), (3, 10, False)])
    mit = {"rizinusol-wickel-wiederverwendbar-bauch-nacken": {"mengenrabatt-ab-2-stueck"}, "6er-set-atherische-ole-16061b": set(),
           "rosenquarz-roller": {"mengenrabatt-ab-3-stueck"}}
    M = (regeln, mit)
    mb = lambda h: mengen_bewerten(h, *M)
    h = ("<ul>\n<li>\n<strong>Klassik-Set:</strong> Slim Wallet + Herrenuhr = CHF 68.80</li>\n</ul><p>Ab 2 Artikeln im Warenkorb gibt’s automatisch "
         "10 % Rabatt — zum Beispiel, wenn du zwei Geschenke kombinierst.</p><h2>Was sicher NICHT ankommt</h2>")
    b, g, ae = mb(h)
    gleich("C manner: Befund + Block weg", (len(b), anwenden(h, ae)), (1, h.replace("<p>Ab 2 Artikeln im Warenkorb gibt’s automatisch 10 % Rabatt — zum Beispiel, "
                                                                                  "wenn du zwei Geschenke kombinierst.</p>", "")))
    h = "<p>Dès 2 articles dans le panier, vous obtenez automatiquement 10 % de réduction — par exemple en combinant deux cadeaux.</p>"
    gleich("C manner FR (Menge und % in zwei Teilsätzen)", [(x[0]["n"], x[0]["p"]) for x in mb(h)[0]], [(2, 10)])
    h = ('<p>Du willst noch tiefer gehen? Unser <a href="/collections/beauty-selfcare">Beauty Self-Care Set</a> kombiniert Jade Roller mit Aroma Diffuser '
         '— für Spa-Feeling pur. Ab 2 Artikeln gibt’s automatisch 10 % Rabatt im Warenkorb.</p>')
    b, g, ae = mb(h)
    gleich("C 5-Minuten: Satz im Absatz → Grenzfall, keine Änderung", (len(b), len(g), ae), (1, 1, []))
    h = "<ul>\n<li> <strong>Ab 2 Artikeln:</strong> automatisch -10 % im Warenkorb</li> <li>Perfekt für: Diffuser + Öle-Set</li>\n</ul>"
    gleich("C Diffuser-Liste (Tag zwischen Menge und %)", [(x[0]["n"], x[0]["p"]) for x in mb(h)[0]], [(2, 10)])
    h = ('<h3>Gibt es Rabatte beim Kauf von Diffuser und Ölen?</h3><p>Ja, ab zwei Artikeln im Warenkorb wird automatisch ein Rabatt von 10 % gewährt.</p>'
         '<script type="application/ld+json">{"mainEntity": [{"@type": "Question", "acceptedAnswer": {"@type": "Answer", "text": "Ja, ab zwei Artikeln im '
         'Warenkorb wird automatisch ein Rabatt von 10 % gewährt. Das ist ideal."}}]}</script>')
    b, g, ae = mb(h)
    gleich("C FAQ HTML + JSON-LD (Zahlwort)", (len(b), sum(1 for x in g if "[JSON-LD]" in x[1]), all(not (x[0] <= h.find("<script") < x[1]) for x in ae)), (2, 1, True))
    h = "<li>Mengenrabatt: –10 % ab 2 Artikeln, automatisch im Warenkorb.</li>"
    gleich("C Firmen-Seite alt (−10 % ab 2)", [(x[0]["n"], x[0]["p"]) for x in mb(h)[0]], [(2, 10)])
    h = ('<li>Mengenrabatt auf <a href="/collections/mengenrabatt-ab-2-stueck">ausgewählte Artikel</a>: ab 2 Stück 5 %, ab 3 Stück 10 %, automatisch im '
         'Warenkorb.</li>')
    gleich("C Firmen-Seite neu ok", mb(h)[0], [])
    gleich("C Firmen-Seite neu: 2 Paare erkannt", sorted((f["n"], f["p"]) for f in mengen_finden(h)), [(2, 5), (3, 10)])
    gleich("C nur Kollektionslink grenzt ein", mb(h.replace("ausgewählte Artikel", "diese Artikel"))[0], [])
    gleich("C ohne Eingrenzung = allgemein", len(mb("<p>Ab 2 Stück 5 % Rabatt, ab 3 Stück 10 %, automatisch im Warenkorb.</p>")[0]), 2)
    h = ('<p><strong>Am häufigsten bestellt:</strong> <a href="/products/rizinusol-wickel-wiederverwendbar-bauch-nacken?variant=66048961577351">Bauchwickel '
         'Rosa mit Klett – CHF 16.90</a>. Ab 2 Stück 5\xa0% Rabatt, ab 3 Stück 10\xa0% (auch gemischt, im Warenkorb abgezogen).</p>')
    gleich("C Rizinus (Produkt in A) ok", mb(h)[0], [])
    gleich("C Rizinus: Paare", sorted((f["n"], f["p"]) for f in mengen_finden(h)), [(2, 5), (3, 10)])
    h_fr = ('<p><strong>Le plus commandé :</strong> <a href="/fr/products/rizinusol-wickel-wiederverwendbar-bauch-nacken?variant=1">Compresse – CHF 16.90</a>. '
            '5 % de rabais dès 2 pièces, 10 % dès 3 (même panachées, déduit dans le panier).</p>')
    gleich("C Rizinus FR «10 % dès 3» ok", (sorted((f["n"], f["p"]) for f in mengen_finden(h_fr)), mb(h_fr)[0]), ([(2, 5), (3, 10)], []))
    h = h.replace("rizinusol-wickel-wiederverwendbar-bauch-nacken", "6er-set-atherische-ole-16061b")
    gleich("C Produkt NICHT in der Kollektion → Befund", len(mb(h)[0]), 2)
    gleich("C Header «ab 3 Stück bis –10%» ok", mb("<p>Mengenrabatt bei ausgewählten Artikeln: ab 2 Stück –5%, ab 3 Stück bis –10% — automatisch im Warenkorb</p>")[0], [])
    gleich("C B-Produkt ab 3 → 5 % ok", mb('<p>Der <a href="/products/rosenquarz-roller">Roller</a>: ab 3 Stück 5 % Rabatt im Warenkorb.</p>')[0], [])
    gleich("C B-Produkt ab 3 → 10 % falsch", len(mb('<p>Der <a href="/products/rosenquarz-roller">Roller</a>: ab 3 Stück 10 % Rabatt im Warenkorb.</p>')[0]), 1)
    gleich("C korrigierte FAQ-Antwort ohne Paar", mb("<p>Einen allgemeinen Mengenrabatt gibt es nicht: Er gilt nur für ausgewählte Artikel, und die "
                                                     "Produktseite zeigt ihn dann direkt an. Mit dem Code WELCOME10 sparst du 10 %.</p>")[0], [])
    gleich("C kein Rabatt-Kontext / andere Einheit", mb("<p>Ab 3 Jahren geeignet, 100 % Baumwolle. Das 6er-Set ab 2 Stück im Karton.</p>")[0], [])
    gleich("C Prozent ohne Rabatt-Kontext", mb("<p>Ab 2 Stück 90 % Baumwolle, robust.</p>")[0], [])
    gleich("C «Stk.» trennt den Satz nicht", [(x[0]["n"], x[0]["p"]) for x in mb("<p>Ab 2 Stk. –10 % im Warenkorb.</p>")[0]], [(2, 10)])
    # Wickel-Kombi (22.12.2026): zwei automatische Rabatte nur auf EIN Produkt (items.products)
    KP = lambda n, pr: {"automaticDiscount": {"title": "Wickel-Kombi", "status": "ACTIVE", "endsAt": None, "minimumRequirement": {"greaterThanOrEqualToQuantity": str(n)},
        "customerGets": {"value": {"percentage": pr}, "items": {"products": {"nodes": [{"handle": "rizinusol-wickel-wiederverwendbar-bauch-nacken"}]}}}}}
    MW = (mengen_regeln(knoten + [KP(2, 0.1), KP(3, 0.15)], J), mit)
    L = '<a href="/products/rizinusol-wickel-wiederverwendbar-bauch-nacken">Wickel</a>'
    h_neu = "<p>%s Wickel-Kombi: 2 Stück nach Wahl −10\xa0%%, ab 3 Stück −15\xa0%%, frei mischbar, im Warenkorb automatisch abgezogen.</p>" % L
    gleich("C Wickel-Kombi: neue Zusage ok (alle Regeln)", bewerte(h_neu, {}, codes, "de", J, mengen=MW)[0], [])
    gleich("C Wickel-Kombi FR ok", bewerte("<p>%s 2 pièces −10\xa0%%, dès 3 pièces −15\xa0%%, déduit automatiquement dans le panier.</p>" % L.replace('"/', '"/fr/'), {}, codes, "fr", J, mengen=MW)[0], [])
    gleich("C Wickel-Kombi: «ab 3 Stück −15 %» ohne diesen Rabatt = Befund", len(mb(h_neu)[0]), 1)
    gleich("C Wickel-Kombi: alte 5/10-Zeile am Wickel = veraltet", [("veraltet" in x[1]) for x in mengen_bewerten("<p>%s Ab 2 Stück 5 %% Rabatt, ab 3 Stück 10 %%.</p>" % L, *MW)[0]], [True, True])
    gleich("C Wickel-Kombi: −15 % an einem ANDEREN Produkt = Befund", len(mengen_bewerten(h_neu.replace("rizinusol-wickel-wiederverwendbar-bauch-nacken", "rosenquarz-roller"), *MW)[0]), 1)
    gleich("C Wickel-Kombi: −15 % ohne Produktlink = Befund", len(mengen_bewerten("<p>Bei ausgewählten Artikeln ab 3 Stück 15 % Rabatt.</p>", *MW)[0]), 1)
    gleich("C Wickel-Kombi ändert andere Aussagen nicht", mengen_bewerten('<p>Der <a href="/products/rosenquarz-roller">Roller</a>: ab 3 Stück 5 % Rabatt im Warenkorb.</p>', *MW)[0], [])
    gleich("C alt-Bundle als allItems gültig", mengen_bewerten("<p>Ab 2 Artikeln gibt’s automatisch 10 % Rabatt.</p>",
                                                              mengen_regeln([KN("ACTIVE", 2, 0.1)], J), {})[0], [])
    de = "<p>Toll.</p><p>Ab 2 Artikeln im Warenkorb gibt’s automatisch 10 % Rabatt.</p>"
    fr = "<p>Super.</p><p>Dès 2 articles dans le panier, vous obtenez automatiquement 10 % de réduction.</p>"
    fneu, _, fehlend = fr_nachziehen(fr, bewerte(de, {}, codes, "de", J, M)[2], {}, codes, J, M)
    gleich("C FR nachgezogen", (fneu, fehlend), ("<p>Super.</p>", []))
    fneu, _, fehlend = fr_nachziehen("<p>Super. " + fr[16:], bewerte(de, {}, codes, "de", J, M)[2], {}, codes, J, M)
    gleich("C FR mit Satz im Absatz = fehlend (nicht registrieren)", fehlend, [("mengen", 2, 10)])

    # D/E/LI (17.12.2026, echte Fälle Seiten): erfundene Sets mit Spar-Versprechen hinter Kollektionslinks, Empfehlungs-Gutschein, Code,
    # Liechtenstein; Seiten/Kollektionen laufen durch dieselben Regeln, Nur-melden-Seiten schreiben nie
    infos_d = dict(infos, **{"sport-set": dict(P("Matte Sport Yoga-Set mit Shorts und BH"), varianten_preise=[(31.90, None)]),
                             "uhr-sale": dict(P("Uhr"), varianten_preise=[(49.90, 79.90)])})
    h = '<h2>🎁 Bundle-Tipp</h2><p>Spar 20 CHF mit unserem <a href="/collections/sub-reise">Travel-Set Premium</a></p>'
    b, g, ae = bewerte(h, infos_d, codes, "de", J)
    gleich("D reise-packliste: Befund, Link im Block → Hand", ([x[0]["art"] for x in b], len(g), ae), (["spar"], 1, []))
    h = '<ul>\n<li><a href="/collections/herren-uhren">🎁 Vatertag-Box (Spare CHF 70)</a></li>\n</ul>'
    gleich("D Vatertag-Box: Klammer weg", anwenden(h, bewerte(h, infos_d, codes, "de", J)[2]), '<ul>\n<li><a href="/collections/herren-uhren">🎁 Vatertag-Box</a></li>\n</ul>')
    h = '<li><a href="/products/sport-set">🏃 Sport-Set (Spare CHF 28)</a></li>'
    gleich("D Produkt ohne Vergleichspreis: Klammer weg", anwenden(h, bewerte(h, infos_d, codes, "de", J)[2]), '<li><a href="/products/sport-set">🏃 Sport-Set</a></li>')
    gleich("D Produkt mit Ersparnis 30 ≥ 28 ok", bewerte('<li><a href="/products/uhr-sale">Uhr (Spare CHF 28)</a></li>', infos_d, codes, "de", J)[0], [])
    gleich("D Prozent belegt (37.5 % ≥ 35 %, CHF-Ersparnis nur 30)", bewerte('<p>Die <a href="/products/uhr-sale">Uhr</a> ist 35 % günstiger.</p>', infos_d, codes, "de", J)[0], [])
    gleich("D Prozent unbelegt", len(bewerte('<p>Die <a href="/products/uhr-sale">Uhr</a> ist 45 % günstiger.</p>', infos_d, codes, "de", J)[0]), 1)
    h = '<h2>Komplett-Set</h2><p>👉 <a href="/collections/geschenke-unter-50-franken">Studenten-Starter-Box</a> – CHF 89.90 (spare 35!)</p>'
    gleich("D «(spare 35!)» weg", "(spare 35!)" in anwenden(h, bewerte(h, infos_d, codes, "de", J)[2]), False)
    gleich("D Satz allein ohne Link → Block weg", anwenden("<p>Statt einzeln kaufst du das Set und sparst CHF 20!</p><p>X</p>",
                                                         bewerte("<p>Statt einzeln kaufst du das Set und sparst CHF 20!</p><p>X</p>", infos_d, codes, "de", J)[2]), "<p>X</p>")
    gleich("D Code-Satz gehört zu A", [x[0].get("art") for x in bewerte("<p>Mit Code HOCHZEIT15 nochmal 15% sparen.</p>", infos_d,
                                                                       dict(codes, HOCHZEIT15=C(pr=0.15)), "de", J)[0]], [])
    gleich("D Empfehlungs-Gutschein (über Tag) ausgenommen", bewerte("<p>Wer damit zum ersten Mal bestellt, spart <strong>CHF 5</strong> (ab CHF 55 "
                                                                    "Warenwert).</p>", infos_d, codes, "de", J)[0], [])
    gleich("D über Tag erkannt", [x[0]["roh"] for x in bewerte('<p>Mit dem Set spart <strong>CHF 9</strong> wer schnell ist.</p>', infos_d, codes, "de", J)[0]],
           ["spart <strong>CHF 9"])
    gleich("D Energie-Ersparnis ausgenommen", bewerte("<p>Die Lampe spart bis zu 80 % Strom.</p>", infos_d, codes, "de", J)[0], [])
    gleich("D Zahl ohne Einheit ausserhalb Klammer", bewerte("<p>So sparst du 3 Schritte am Morgen.</p>", infos_d, codes, "de", J)[0], [])
    gleich("D Set-Preis ohne Produkt", [x[0]["art"] for x in bewerte('<p>Zum Set-Preis in der <a href="/collections/x">Auswahl</a>.</p>', infos_d, codes, "de", J)[0]], ["spar"])
    gleich("D Set-Preis bei Set-Produkt ok", bewerte('<p>Das <a href="/products/sport-set">Sport-Set</a> zum Set-Preis.</p>', infos_d, codes, "de", J)[0], [])
    gleich("D FR «économisez 20 CHF»", len(bewerte('<p>Avec le <a href="/collections/x">set</a>, vous économisez 20 CHF.</p>', infos_d, codes, "fr", J)[0]), 1)
    gleich("E Rabatt ohne aktiven Rabatt", [x[0]["art"] for x in bewerte("<p>Jetzt 25 % Rabatt auf alles im Shop.</p>", infos_d, codes, "de", J)[0]], ["rabatt"])
    gleich("E Rabatt mit aktivem Code-Prozent ok", bewerte("<p>Jetzt 10 % Rabatt auf alles im Shop.</p>", infos_d, codes, "de", J)[0], [])
    gleich("E Marktspanne ausgenommen", bewerte("<p>Kuratierte Sets mit 10-30% Rabatt sind beliebt.</p>", infos_d, codes, "de", J)[0], [])
    gleich("E Marktspanne mit Leerzeichen ausgenommen", bewerte("<p>Kuratierte Sets mit 10 – 30 % Rabatt sind beliebt.</p>", infos_d, codes, "de", J)[0], [])
    gleich("LI Gratisversand → Befund", [x[0]["art"] for x in bewerte("<p>Gratisversand in die Schweiz und nach Liechtenstein ab CHF 50.</p>", infos_d, codes, "de", J)[0]], ["li"])
    gleich("LI getrennter Teilsatz ok", bewerte("<p>Gratis-Versand ab CHF 50 · 30 Tage Rückgabe · Lieferung in die Schweiz und nach Liechtenstein.</p>",
                                                infos_d, codes, "de", J)[0], [])
    gleich("LI Satzende nach Preis trennt (echter Fall Kollektion weihnachten-2026)", bewerte(
        "<p>Ab CHF 50 Bestellwert nach Abzug von Rabatten ist der Standardversand in die Schweiz gratis, darunter kostet er CHF 4.90. "
        "Nach Liechtenstein kostet der Versand CHF 14.90.</p>", infos_d, codes, "de", J)[0], [])
    gleich("LI «ohne Gratisversand» ok", bewerte("<p>Nach Liechtenstein kostet der Versand pauschal CHF 14.90 (ohne Gratisversand).</p>", infos_d, codes, "de", J)[0], [])
    h = "<p>Nach Liechtenstein kostet der Versand pauschal CHF 12.90.</p>"
    gleich("LI Versandpreis → 14.90", anwenden(h, bewerte(h, infos_d, codes, "de", J)[2]), "<p>Nach Liechtenstein kostet der Versand pauschal CHF 14.90.</p>")
    gleich("LI Lieferzeit 15–45 wahr", bewerte("<p>Nach Liechtenstein kostet der Versand CHF 14.90, und die Lieferung dauert länger: in der Regel 15–45 Tage.</p>",
                                               infos_d, codes, "de", J)[0], [])
    gleich("15–45 ohne Liechtenstein = Befund", len(bewerte("<p>Die Lieferung dauert in der Regel 15–45 Tage.</p>", infos_d, codes, "de", J)[0]), 1)
    seite = {"typ": "seite", "id": "s", "handle": "impressum", "blog": "seite", "felder": {"body": "<p>Mit Code SUMMER15 sparst du 15%.</p>"}, "fr": {}}
    je = dok_bewerten(seite, infos_d, codes, None, J)
    gleich("Seiten nur melden: Impressum → Grenzfall, keine Änderung", (len(je["body"][0]), len(je["body"][1]) >= 1, je["body"][2]), (1, True, []))
    je = dok_bewerten(dict(seite, handle="reise-tipps"), infos_d, codes, None, J)
    gleich("normale Seite wird geschrieben", len(je["body"][2]), 1)
    koll = {"typ": "kollektion", "id": "k", "handle": "k", "blog": "kollektion", "felder": {"body": "<p>A</p>"},
            "fr": {"body_html": {"value": "<p>Avec le code SUMMER15, tu économises 15 %.</p>", "outdated": False}}}
    gleich("Kollektion FR geprüft", [x[0]["code"] for x in dok_bewerten(koll, infos_d, codes, None, J)["fr_body"][0]], ["SUMMER15"])
    dok = {"typ": "seite", "id": "p1", "handle": "reise-packliste-1-woche", "felder": {"body": "<h2>🎁 Bundle-Tipp</h2><p>Spar 20 CHF mit unserem "
           '<a href="/collections/sub-reise">Travel-Set Premium</a></p><hr>'}, "fr": {}}
    plan = handfix_plan([dok])
    gleich("Handfall Seite geplant", ("Spar 20" in plan[0][2], "Kollektion Reise &amp; Outdoor" in plan[0][2]), (False, True))
    gleich("Handfall Seite trifft keinen Artikel gleichen Namens", handfix_plan([dict(dok, typ="artikel")]), [])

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
            ("je nach Artikel aus", 'if (von, bis) == (10, 20) or JE_NACH.search(satz) or ((von, bis) == LI_LIEFERZEIT', 'if (von, bis) == (10, 20) or ((von, bis) == LI_LIEFERZEIT'),
            ("FR-Filter aus", 'nimm = [x for x in aend if x[5] in soll]', 'nimm = aend'),
            ("FR-sauber aus", 'fehlend = [k for k in fehlend if (k[0], k[1]) in offen', 'fehlend = [k for k in fehlend if True'),
            ("Handfall nicht idempotent", 'if html.count(alt) == 1:', 'if True:'),
            ("C Status egal", 'if d.get("status") != "ACTIVE":\n            continue\n        if d.get("endsAt"):', 'if False:\n            continue\n        if d.get("endsAt"):'),
            ("C endsAt egal", 'if datetime.datetime.fromisoformat(d["endsAt"].replace("Z", "+00:00")) <= j:\n                    continue',
             'if False:\n                    continue'),
            ("C Prozent egal", 'if r["n"] == f["n"] and r["p"] == f["p"] and (r["alle"]', 'if r["n"] == f["n"] and (r["alle"]'),
            ("C Produktrabatt egal", 'if any(r["n"] == f["n"] and r["p"] == f["p"] for r in eigen):', 'if False:'),
            ("C veraltete Stufe egal", 'if besser:', 'if False:'),
            ("C Produktrabatt gilt überall", 'set(f["handles"]) <= r["produkte"]]', 'True]'),
            ("C Mitgliedschaft egal", 'fehlt = [h for h in f["handles"] if not (mitglied.get(h) or set()) & kolls]', 'fehlt = []'),
            ("C Eingrenzung immer", 'if f["scope"] or f["links_koll"] & kolls:', 'if True:'),
            ("C Eingrenzung nie", '"scope": bool(MENGE_SCOPE.search(satz) or MENGE_SCOPE.search(text)),', '"scope": False,'),
            ("C Kollektionslink egal", 'if f["scope"] or f["links_koll"] & kolls:', 'if f["scope"]:'),
            ("C allItems egal", 'if any(r["alle"] for r in kand):', 'if False:'),
            ("C Teilsatz-Paarung aus", 'ps = tp[ti] or frei', 'ps = [x for y in tp for x in y]'),
            ("C Fallback-Paarung aus", 'ps = tp[ti] or frei', 'ps = tp[ti]'),
            ("C Kontext aus", 'if not MENGE_KONTEXT.search(satz):\n                continue', 'if False:\n                continue'),
            ("C Zahlwort aus", 'n = int(w) if w.isdigit() else ZAHLWORT.get(w)', 'n = int(w) if w.isdigit() else None'),
            ("C nicht in bewerte", 'b3, g3, a3 = mengen_bewerten(html, *mengen) if mengen is not None else ([], [], [])', 'b3, g3, a3 = [], [], []'),
            ("D aus", 'b4, g4, a4 = spar_bewerten(html, infos, codes_info, mengen)', 'b4, g4, a4 = [], [], []'),
            ("D Ausnahmen aus", 'if SPAR_AUS.search(satz) or (m.group("verb")', 'if (m.group("verb")'),
            ("D Energie zählt", 'and SPAR_NICHT_GELD.match(RP._text(html[e:e + 30]))', 'and False'),
            ("D Zahl ohne Einheit zählt", '                continue                     # «spart 3 Schritte»', '                pass                         # «spart 3 Schritte»'),
            ("D Ersparnis egal", 'ok = (z <= chf + 0.5) if einheit == "chf" else (z <= pct + 0.5)', 'ok = True'),
            ("D Prozent als CHF", 'ok = (z <= chf + 0.5) if einheit == "chf" else (z <= pct + 0.5)', 'ok = (z <= chf + 0.5)'),
            ("D Set-Titel egal", 'ok = bool(SET_TITEL.search(info.get("titel") or "")) or chf > 0', 'ok = chf > 0'),
            ("D Klammer aus", 'if kl:\n                aend.append', 'if False:\n                aend.append'),
            ("D Block mit Link weg", 'if blk and not re.search(r"<a\\b", html[blk[0]:blk[1]], re.I):', 'if blk:'),
            ("D über Tags aus", '_T = r"(?:\\s|&nbsp;|<[^>]{0,60}>)+"', '_T = r"\\s+"'),
            ("E Spanne zählt", 'or re.search(r"\\d\\s?[–-]\\s?\\d{1,2}\\s?%", RP._text(html[max(a, m.start() - 12):m.end()]))', ''),
            ("E aktive Prozente egal", 'if n in aktive_pct:\n                continue', 'if False:\n                continue'),
            ("LI Gratis aus", 'befunde.append((f, "Liechtenstein mit Gratisversand"))', 'continue'),
            ("LI Verneinung egal", 'if LI_GRATIS.search(teil) and not LI_NEIN.search(teil) and', 'if LI_GRATIS.search(teil) and'),
            ("LI Teilsatz egal", 'LI_TEILGRENZE = re.compile(r"[.!?](?=\\s|$)|(?<!\\d)[.!?](?!\\d)|[·;\\n]")', 'LI_TEILGRENZE = re.compile(r"(?<!\\d)[.!?](?!\\d)|[;\\n]")'),
            ("LI Satzende nach Zahl", 'LI_TEILGRENZE = re.compile(r"[.!?](?=\\s|$)|', 'LI_TEILGRENZE = re.compile(r"'),
            ("LI Preis egal", 'if abs(wert - LI_VERSAND) < 0.005 or abs(wert - SCHWELLE) < 0.005', 'if True'),
            ("LI Lieferzeit-Ausnahme aus", 'LI_LIEFERZEIT = (15, 45)', 'LI_LIEFERZEIT = (0, 0)'),
            ("Nur-melden in dok_bewerten aus", 'if RP.nur_melden(d) and ae:', 'if False:'),
            ("FR nicht bewertet", 'for feld, lang, h in RP.felder_je_dok(d):\n        b, g, ae', 'for feld, lang, h in RP.felder_je_dok(d)[:1]:\n        b, g, ae'),
            ("Handfall-Typ egal", 'return a["handle"] == hh and a.get("typ", "artikel") == (typ or "artikel")', 'return a["handle"] == hh'),
            ("C FR-Schlüssel fehlt", '| {("mengen", x[0]["n"]) for x in bef if x[0].get("art") == "mengenrabatt"}', ''),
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
