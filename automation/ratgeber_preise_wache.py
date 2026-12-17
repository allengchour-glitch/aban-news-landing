#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ratgeber_preise_wache.py — Preise in Blog-Artikeln (Ratgeber + Magazin) gegen den Shop-Preis des verlinkten Produkts (17.12.2026).

ANLASS (gemessen 17.12. bei der FR-Übersetzung): Artikel nennen Preise, die nicht mehr zum Shop passen — Salzlampe «CHF 24.90» (Shop 26.90),
Sonnenbrille 39.90 (Shop 16.90), Slow-Feeder-Napf 15.90 (Shop 19.90; die Kombi-Summe «= CHF 32.80» war damit auch falsch). Wer im Ratgeber
einen Preis liest und im Warenkorb einen anderen sieht, kauft nicht (und Preisangaben müssen stimmen, PBV).

SEIT 17.12.2026 (zweite Stufe): dieselben Regeln auch für veröffentlichte SEITEN (ohne internal-*) und KOLLEKTIONSTEXTE (published_status:published,
descriptionHtml), jeweils DE + FR (dropship/SEITEN-VERSPRECHEN-1712.md). Neu: KOLLEKTIONSKARTE — ein Preis, der nur einer Kollektion zugeordnet ist
(Karte/kurze Zeile mit genau EINER Kollektion und keinem Produkt, oder Preiszeile/Überschrift eines Blocks, der genau EINE Kollektion verlinkt;
Diffuser-Ratgeber «<li>Preis: CHF 49.90</li><li><a href=/collections/sub-aroma-diffuser>…»), gilt als «ab»-Preis: wahr, wenn die Kollektion aktive
Produkte hat und der Preis ≥ ihrem kleinsten aktiven Preis ist; sonst «ab <min>» (eindeutig) bzw. Grenzfall (keine aktiven Produkte / grosser Sprung).
Ein Kollektionslink zwischen Produktlink und Preis nimmt den Preis dem Produkt weg. Nur-melden-Seiten (NUR_MELDEN_SEITEN: Impressum, Policies …)
werden nie geschrieben; Kollektionen nur descriptionHtml. Seiten/Kollektionen-Sicherung: dropship/seiten-versprechen-1712/vorher.json.
--wache liest die Texte aus einem 20-min-Cache (DOK_CACHE), den beide Wachen teilen (Bündelung im Tageslauf); jedes Schreiben verwirft ihn.

REGEL (rein, ohne Netz testbar: `finde()`, `korrigiere()`):
  · Ein Artikel wird in Abschnitte geteilt (p, li, tr, h1–h6, Karten bleiben als Ganzes zusammen, weil div NICHT trennt).
  · Ein Preis («CHF 24.90», «ab CHF 19.90», «24.90 CHF», «Fr. 24.90», «(16.90)» direkt nach einem Produktlink) gehört zum NÄCHSTEN Produktlink
    DAVOR im selben Abschnitt (Textabstand ≤ 260 Zeichen). Steht er vor jedem Link, nur wenn der Abschnitt genau EIN Produkt verlinkt.
    Preis in einer Zwischenüberschrift ohne Link → das Produkt des folgenden Abschnitts bis zur nächsten Überschrift, wenn es genau eines ist.
    Eigene Preiszeile (<li>/<p>, die NUR den Preis trägt: «💰 CHF 39.90», «Preis: CHF 16.90») → das Produkt des <p> darüber, wenn dazwischen
    nur link-lose Listenzeilen stehen und dieser Absatz genau EIN Produkt und keine Kollektion verlinkt (17.12.: sommer-2026 «<li>💰 CHF 39.90</li>»).
  · Kein Produktpreis (wird nie verglichen): Versand/Gratis-Schwelle/Gutschein/Budget («unter», «bis», «über»), Vergleichspreis («statt», UVP,
    <s>/<del>), Näherung («ca.», «rund», «etwa»). Summe («zusammen», «insgesamt», «Total», «=»): wird aus den Bestandteilen im selben Abschnitt
    neu gerechnet, wenn sie vorher genau deren Summe war — sonst Grenzfall (nicht angefasst).
  · Vergleich: «ab x» = minVariantPrice; sonst ok, wenn x der Preis irgendeiner Variante ist. Abweichung → Soll = Shop-Preis, wenn das Produkt
    EINEN Preis hat oder «ab» davor steht; mehrere Variantenpreise ohne «ab» = Grenzfall (nicht eindeutig). Nur ACTIVE-Produkte werden korrigiert.

  python3 automation/ratgeber_preise_wache.py              Trockenlauf: Liste der Abweichungen + Grenzfälle + KARTE-Zeilen (schreibt nichts)
  SCHARF=1 python3 automation/ratgeber_preise_wache.py     korrigiert body_html/summary_html (articleUpdate) + FR-Übersetzung derselben Felder
                                                           (translationsRegister mit frischem Digest; nur wo FR existiert und nicht schon outdated war).
                                                           Sicherung vorher: dropship/ratgeber-preise-1712/vorher.json
  python3 automation/ratgeber_preise_wache.py --wache      eine Zeile «RATGEBER-PREISE: ok — N Artikel» oder «⚠️ RATGEBER-PREISE: M Abweichungen …»
                                                           (Exit 0 / 2 = Abweichung / 3 = unklar); liest nur
  python3 automation/ratgeber_preise_wache.py --selbsttest Kanarien aus den echten Fällen + Mutationsprobe (kein Netz)
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SICHERUNG = os.path.join(REPO, "dropship", "ratgeber-preise-1712", "vorher.json")
SICHERUNG_SEITEN = os.path.join(REPO, "dropship", "seiten-versprechen-1712", "vorher.json")   # Seiten + Kollektionen (beide Wachen)
# Rechtliche/technische Seiten: Befunde nur melden, nie automatisch schreiben (Hand; Rechtstexte ändert nur eine Sitzung mit Lesen)
NUR_MELDEN_SEITEN = {"impressum", "privacy-policy-en", "refund-policy-en", "cookie-richtlinie", "garantie", "tiktok-callback"}
BLOGS = ("ratgeber", "magazin")
BUENDEL = 40
WARN = "⚠️"

# ---------------------------------------------------------------- reine Regel

BLOCK_RE = re.compile(r"<(/?)(p|li|tr|h[1-6]|ul|ol|table|blockquote|section|article)\b[^>]*>", re.I)
TAG_RE = re.compile(r"<[^>]*>")
DIV_RE = re.compile(r"<(/?)div\b[^>]*>", re.I)
LINK_RE = re.compile(r"<a\b[^>]*?href=[\"'](?:https?://(?:www\.)?luxestyle\.ch)?(?:/fr)?(?:/collections/[\w\-]+)?/products/([a-z0-9][a-z0-9\-]*)[^\"']*[\"'][^>]*>(.*?)</a>", re.I | re.S)
WS = r"(?:\s|&nbsp;|&#160;| )*"
ZAHL = r"(\d{1,4}(?:['’]\d{3})?(?:[.,]\d{2}|[.,]-{1,2}|[.,]–)?)"
PREIS_RE = re.compile(
    r"(?P<ab>\b(?:ab|dès|à partir de)" + WS + r")?"
    r"(?:(?P<w1>CHF|Fr\.|SFr\.?)" + WS + ZAHL.replace("(", "(?P<z1>", 1) +
    r"|" + ZAHL.replace("(", "(?P<z2>", 1) + WS + r"(?P<w2>CHF|Franken|francs)\b)", re.I)
# Kollektionslink (nicht /collections/x/products/…) — 17.12.2026: Preis auf einer Karte/Preiszeile, die NUR eine Kollektion verlinkt
KOLL_RE = re.compile(r"<a\b[^>]*?href=[\"'](?:https?://(?:www\.)?luxestyle\.ch)?(?:/fr)?/collections/([a-z0-9][a-z0-9\-]*)/?(?:[?#][^\"']*)?[\"']", re.I)
KOLL_KURZ = 140   # Abschnitt mit genau einer Kollektion und ohne Produkt: nur kurze Karten/Zeilen (Fliesstext bleibt ohne Zuordnung)
KLAMMER_RE = re.compile(r"\(" + WS + r"(?P<z>\d{1,4}[.,]\d{2})" + WS + r"\)")   # «(16.90)» direkt nach einem Produktlink

VERSAND_W = re.compile(r"versand|porto|gratis|kostenlos|frei\b|lieferung|liefer|rücksend|rückversand|gutschein|rabatt|bestellwert|warenwert|"
                       r"mindest|budget|livraison|gratuit|offert|frais|retour", re.I)
NAH_W = re.compile(r"(?:\bunter|\bbis(?: zu)?|\büber|\bmax(?:imal)?\.?|\bweniger als|\bmoins de|\bjusqu'à|\bsous|\bplus de|\bbudget)" + WS + r"(?:\(|ab\b)?" + WS + "$", re.I)
VERGL_W = re.compile(r"statt|anstatt|uvp|regulär|vorher|sonst|vergleich|einzeln|au lieu de|prix barré|ersparnis|sparst|spare|\bspar\b|économ", re.I)
NAEHER_W = re.compile(r"(?:\bca\.|\brund|\betwa|\bungefähr|\bknapp|\benviron|~)" + WS + "$", re.I)
SUMME_W = re.compile(r"zusammen|insgesamt|\btotal|summe|gesamtpreis|kombipreis|für beide|beide zusammen|ensemble|au total|=\s*$", re.I)

STUECK_W = re.compile(r"(?:pro|je|par|/)\s*(?:Stück|Stk|Brille|Paar|Person|Monat|Tag|Woche|Jahr|Nutzung|Tasse|Anwendung|pièce|personne|mois|jour)\b", re.I)
SATZENDE = re.compile(r"[a-zäöüß]{3,}[.!?]\s+[A-ZÄÖÜ«„\"]")
BINDE_W = re.compile(r"\b(?:und|sowie|oder|plus|neben|daneben|et|ou)\s+(?:im|in der|in einem|in einer|einem|einer|eine|ein|der|die|das|den|dem|le|la|les|un|une)\b", re.I)
STAND_RE = re.compile(r"^(\s*[,(]?\s*Stand\s+)(\d{4}-\d{2}-\d{2})")
HEUTE = time.strftime("%Y-%m-%d", time.gmtime())
SPRUNG = (0.55, 1.8)    # Faktor Soll/Ist: ausserhalb → Grenzfall (Text beschreibt evtl. ein anderes Produkt als den Link)
# Nach Sichtung freigegebene grosse Sprünge (Artikel-Handle, Produkt-Handle) — Text beschreibt nachweislich das verlinkte Produkt
# (gesichtet 17.12.2026: Name im Text = Produkttitel bzw. Beschreibung passt; nur der Preis hat sich bewegt)
FREIGABE_SPRUNG = {
    ("fitness-ohne-gym-5-effektive-ubungen-fur-zuhause-2026", "fitness-yogamatte-10mm-93a2aa"),
    ("akupressurmatte-anwendung-wirkung", "fitness-yogamatte-10mm-93a2aa"),
    ("faszienrolle-uebungen-anleitung", "fitness-yogamatte-10mm-93a2aa"),
    ("smartwatch-einsteiger-ratgeber-2026", "fitness-yogamatte-10mm-93a2aa"),
    ("9-geschenkideen-fur-frauen-unter-chf-60-muttertag-geburtstag-amp-mehr", "retro-polarisierte-sonnenbrille-616000"),  # «6 Farben, UV400» = Produkt
    ("bluetooth-speaker-wasserdicht-outdoor-guide", "retro-polarisierte-sonnenbrille-616000"),
    ("die-richtige-armbanduhr-quarz-automatik-oder-digital", "armbanduhr-rettangolo-rechteckig-unisex"),   # Liste «Passend dazu», Titel = Produkt
    ("trinkbrunnen-katzen-groesse-material-ratgeber", "keramik-trinkbrunnen-fur-katzen-hunde-609600"),     # Karte, Titel = Produkt
    ("sommer-2026-must-haves-festival-strand-reise", "retro-polarisierte-sonnenbrille-616000"),
    ("polarisierte-sonnenbrillen-vorteile", "retro-polarisierte-sonnenbrille-616000"),   # Seite: «Retro Sonnenbrille … in 6 Farben» = Produkt (17.12.)
    ("mini-tasche-crossbody-damen", "alltags-umhangetasche-selbst-gestalten"),          # Seite: Linktext «Alltags-Umhängetasche» = Produkt, POD-Preis ab 52.90  # «<li>💰 CHF 39.90</li>» unter «Polarisierte
    # Retro-Sonnenbrille mit UV-Schutz» (Unisex, Vintage = Produkt; gesichtet 17.12.2026, alter Preis wie in den Fällen oben)
}
# Bewusst NICHT freigegeben: uv400-polarisiert-sonnenbrillen-guide (Text beschreibt ein 5er-Set «CHF 7.98 pro Brille», Produkt ist eine Einzelbrille),
# Herrenuhr «mit Saphirglas … CHF 129.90» → Produkt Herren-Quarzuhr CHF 16.90 (3 Artikel; Text verspricht Eigenschaften eines anderen Produkts),
# «Kabelloser Mini-Staubsauger 5000Pa CHF 14.90» → Produkt «… mit Gebläse», Sets ab CHF 44.90.
# → alle drei am 17.12.2026 von Hand gelöst (Text auf belegte Produkte umgeschrieben; dropship/RATGEBER-PREISE-1712.md «Handfälle gelöst»).

MAX_ABSTAND = 260
CACHE_S = 1200   # --wache: Texte höchstens 20 min alt aus DOK_CACHE (die zweite Wache im Tageslauf lädt nicht neu)
PAUSE = 1.0     # Sekunden vor dem frischen FR-Lesen (Shopify rechnet den Digest nach dem DE-Schreiben neu); Selbsttest setzt 0
# Eigene Preiszeile (Listenzeile/Absatz, der NUR den Preis trägt: «💰 CHF 39.90», «💰 Nur CHF 49.90», «Preis: CHF 16.90») — nur sie wird dem
# Produktabsatz darüber zugeordnet; ein Satz wie «ein Hut kostet CHF 19.90» bleibt ohne Produkt.
PREISZEILE = re.compile(r"^[\W_]*(?:(?:nur|preis|prix|seulement|jetzt|aktuell|neu)[\W_]*)*$", re.I)


def _num(s):
    s = s.replace("’", "").replace("'", "")
    s = re.sub(r"[.,](?:-{1,2}|–)$", "", s)
    return round(float(s.replace(",", ".")), 2)


def _text(html):
    return re.sub(r"\s+", " ", TAG_RE.sub(" ", html).replace("&nbsp;", " ").replace("&amp;", "&")).strip()


def abschnitte(html):
    """→ Liste (start, ende, tag) der Abschnitte. Trennung an Blocktags und an Anfang/Ende JEDES äussersten div (eine Produktkarte = ein
    Abschnitt, auch wenn ihr «Ansehen»-Knopf erst nach dem Preis kommt); div im Innern trennt nicht (die Karte bleibt ganz)."""
    marken = []
    for m in BLOCK_RE.finditer(html):
        marken.append((m.start() if not m.group(1) else m.end(), m.group(2).lower() if not m.group(1) else "(nach)"))
    tiefe = 0
    for m in DIV_RE.finditer(html):
        if m.group(1):
            tiefe = max(0, tiefe - 1)
            if tiefe == 0:
                marken.append((m.end(), "(nach)"))
        else:
            if tiefe == 0:
                marken.append((m.start(), "div"))
            tiefe += 1
    marken.sort(key=lambda x: x[0])
    grenzen = [0] + [x[0] for x in marken] + [len(html)]
    tags = ["(start)"] + [x[1] for x in marken]
    out = []
    for i in range(len(grenzen) - 1):
        a, b = grenzen[i], grenzen[i + 1]
        if b > a:
            out.append((a, b, tags[i]))
    return out


def _in_tag(html, pos):
    lt = html.rfind("<", 0, pos)
    gt = html.rfind(">", 0, pos)
    return lt > gt


def _in_streich(html, pos, a):
    vor = html[a:pos].lower()
    for t in ("s", "del", "strike"):
        if vor.rfind("<%s>" % t) > vor.rfind("</%s>" % t) or vor.rfind("<%s " % t) > vor.rfind("</%s>" % t):
            return True
    return bool(re.search(r"text-decoration:\s*line-through[^>]*>[^<]*$", vor))


def finde(html):
    """Rein. → Liste von Funden {pos, ende, roh, zahl, ab, art, handle, z_start, z_ende, abschnitt}.
    art: preis | summe | versand | vergleich | naeherung | ohne_link | koll (Preis gehört zu einer Kollektionskarte: f["koll"] = Handle)."""
    funde = []
    abs_liste = abschnitte(html)
    links_je = []
    for (a, b, tag) in abs_liste:
        seg = html[a:b]
        links_je.append([(a + m.start(), a + m.end(), m.group(1).lower()) for m in LINK_RE.finditer(seg)])
    kolls_je = [{m.group(1).lower() for m in KOLL_RE.finditer(html[a:b])} for (a, b, tag) in abs_liste]
    kpos_je = [[a + m.start() for m in KOLL_RE.finditer(html[a:b])] for (a, b, tag) in abs_liste]
    for idx, (a, b, tag) in enumerate(abs_liste):
        seg = html[a:b]
        links = links_je[idx]
        kandidaten = []
        for m in PREIS_RE.finditer(seg):
            g = "z1" if m.group("z1") else "z2"
            kandidaten.append((a + m.start(), a + m.end(), a + m.start(g), a + m.end(g), m.group(g), bool(m.group("ab"))))
        for m in KLAMMER_RE.finditer(seg):
            p = a + m.start()
            vorher = [l for l in links if l[1] <= p]
            if vorher and len(_text(html[vorher[-1][1]:p])) <= 2:
                kandidaten.append((p, a + m.end(), a + m.start("z"), a + m.end("z"), m.group("z"), False))
        for (p, e, zs, ze, z, ab) in sorted(kandidaten):
            if _in_tag(html, p):
                continue
            try:
                zahl = _num(z)
            except ValueError:
                continue
            kontext = _text(html[max(a, p - 400):p])[-70:]
            kurz = kontext[-28:]
            f = {"pos": p, "ende": e, "z_start": zs, "z_ende": ze, "roh": html[p:e], "zahl": zahl, "ab": ab, "handle": None,
                 "abschnitt": idx, "kontext": (kontext + " ‹" + _text(html[p:e]) + "›")[-110:]}
            if _in_streich(html, p, a) or VERGL_W.search(kontext[-45:]):
                f["art"] = "vergleich"
            elif VERSAND_W.search(kontext[-40:]) or NAH_W.search(kurz):
                f["art"] = "versand"
            elif NAEHER_W.search(kurz):
                f["art"] = "naeherung"
            elif SUMME_W.search(kontext[-35:]):
                f["art"] = "summe"
            else:
                f["art"] = "preis"
            nach = _text(html[e:e + 80])
            if f["art"] == "preis" and STUECK_W.match(nach):
                f["art"] = "stueckpreis"                 # «CHF 7.98 pro Brille»
            elif f["art"] == "preis" and re.match(r"[–-]\s*\d", nach):
                mb = re.match(r"[–-]\s*(\d{1,4}(?:[.,]\d{2})?)\b", nach)
                if mb and re.search(r"[.,]\d{2}$", z):
                    f["art"], f["bis"] = "spanne", _num(mb.group(1))   # «CHF 38.90–41.90» = Produkt-Preisspanne (min–max)
                else:
                    f["art"] = "budget"                  # «CHF 30-80 Sonnenbrille · Wallet» = Budgetstufe, kein Produktpreis
            if f["art"] in ("preis", "naeherung", "vergleich", "spanne"):
                vorher = [l for l in links if l[1] <= p]
                zwischen = _text(html[vorher[-1][1]:p]) if vorher else ""
                # verbraucht: zwischen Link und diesem Preis stand schon ein Produktpreis → dieser gehört zu etwas Unverlinktem
                verbraucht = vorher and any(g["pos"] >= vorher[-1][1] and g["art"] in ("preis", "naeherung", "ohne_link", "spanne")
                                            for g in funde if g["abschnitt"] == idx)
                drin = [l for l in links if l[0] <= p < l[1]]
                # Kollektionslink zwischen Produktlink und Preis (bzw. vor dem Preis, wenn das Produkt erst danach kommt): der Preis gehört
                # zur Kollektion, nicht zum Produkt (17.12.: «die <a collections>Urban-Tasche</a> (ab CHF 31.50) und die <a products>Alltags…»)
                koll_vor = [k for k in kpos_je[idx] if k < p and (not vorher or k >= vorher[-1][1])]
                if drin:
                    f["handle"] = drin[0][2]             # Preis im Linktext: «<a …>Teleskop-Faszienrolle (ab CHF 39.90)</a>»
                elif koll_vor:
                    pass
                elif vorher and len(zwischen) <= MAX_ABSTAND and not verbraucht and not SATZENDE.search(zwischen) \
                        and not BINDE_W.search(zwischen):
                    f["handle"] = vorher[-1][2]
                elif not vorher and len({l[2] for l in links}) == 1 and len(_text(html[p:links[0][0]])) <= 80:
                    f["handle"] = links[0][2]
                elif not links and tag in ("h2", "h3", "h4", "h5", "h6"):
                    # Zwischenüberschrift «8. Pflegeset — CHF 15.90», Link im folgenden Abschnitt bis zur nächsten Überschrift
                    hs = set()
                    for j in range(idx + 1, len(abs_liste)):
                        if abs_liste[j][2] in ("h1", "h2", "h3", "h4", "h5", "h6"):
                            break
                        hs |= {l[2] for l in links_je[j]}
                    if len(hs) == 1:
                        f["handle"] = hs.pop()
                elif not links and tag in ("li", "p") and PREISZEILE.match(PREIS_RE.sub(" ", _text(seg))) and not re.search(r"<a\b", seg, re.I):
                    # Merkmalliste / eigene Preiszeile direkt unter einem Produktabsatz (17.12.: sommer-2026 «<li>💰 CHF 39.90</li>» zur
                    # Retro-Brille 16.90; vatertag «<p><strong>💰 CHF 16.90</strong></p>» hinter <ul>). Rückwärts nur über link-lose
                    # Listenzeilen/leere Zwischenstücke bis zu einem <p> mit genau EINEM Produktlink und ohne Kollektionslink; jede andere
                    # Zeile (Überschrift, Absatz ohne Produkt, Kollektionslink, Absatz mit 2 Produkten) bricht ab → keine Zuordnung.
                    j = idx - 1
                    while j >= 0 and not re.search(r"<a\b", html[abs_liste[j][0]:abs_liste[j][1]], re.I) and \
                            (abs_liste[j][2] in ("li", "ul", "ol") or (abs_liste[j][2] == "(nach)" and not _text(html[abs_liste[j][0]:abs_liste[j][1]]))):
                        j -= 1
                    if j >= 0 and abs_liste[j][2] == "p" and len({l[2] for l in links_je[j]}) == 1 \
                            and not re.search(r"/collections/(?![\w\-]+/products/)", html[abs_liste[j][0]:abs_liste[j][1]]):
                        f["handle"] = links_je[j][0][2]
                if f["handle"] is None and f["art"] == "preis":
                    f["art"] = "ohne_link"
                    k = _koll_zuordnung(html, abs_liste, links_je, kolls_je, idx, seg, tag, nach)
                    if k:
                        f["art"], f["koll"] = "koll", k
            funde.append(f)
    return funde


def _koll_zuordnung(html, abs_liste, links_je, kolls_je, idx, seg, tag, nach=""):
    """Rein. Preis ohne Produktlink → Kollektions-Handle, wenn er auf einer Kollektionskarte steht (17.12.2026, Diffuser-Ratgeber: «<li>Preis:
    CHF 49.90</li><li>👉 <a href=/collections/sub-aroma-diffuser>Hier ansehen</a></li>»): (a) eigener Abschnitt verlinkt genau EINE Kollektion
    und kein Produkt und ist eine Karte (div) oder kurz (≤ KOLL_KURZ Zeichen); (b) Preiszeile/Zwischenüberschrift ohne Link, deren
    Überschriften-Block genau EINE Kollektion und kein Produkt verlinkt. Sonst None."""
    if links_je[idx] or VERSAND_W.search(nach[:30]):
        return None                                  # «Ab CHF 50 liefern wir gratis» = Schwelle, keine Karte
    if len(kolls_je[idx]) == 1:
        if tag == "div" or len(_text(seg)) <= KOLL_KURZ:
            return next(iter(kolls_je[idx]))
        return None
    if kolls_je[idx] or re.search(r"<a\b", seg, re.I):
        return None
    if not (tag in ("h2", "h3", "h4", "h5", "h6") or (tag in ("li", "p") and PREISZEILE.match(PREIS_RE.sub(" ", _text(seg))))):
        return None
    kopf = ("h1", "h2", "h3", "h4", "h5", "h6")
    lo = idx
    if tag not in kopf:
        while lo > 0 and abs_liste[lo - 1][2] not in kopf:
            lo -= 1
        lo = max(0, lo - 1)
    hi = idx + 1
    while hi < len(abs_liste) and abs_liste[hi][2] not in kopf:
        hi += 1
    if any(links_je[j] for j in range(lo, hi)):
        return None
    ks = set().union(*(kolls_je[j] for j in range(lo, hi)))
    return ks.pop() if len(ks) == 1 else None


def urteil_koll(f, kinfo):
    """Rein. Kollektionskarte: der Preis ist ein «ab»-Preis → wahr, wenn die Kollektion aktive Produkte hat und der Preis ≥ ihr kleinster
    Preis ist. kinfo = {aktiv:int, min:float|None, preise:set} oder None → (ok, soll, grund, ab_einfuegen)."""
    if kinfo is None:
        return True, None, "kollektion fehlt", False     # tote Kollektionslinks prüfen andere Wächter
    if not kinfo.get("aktiv") or kinfo.get("min") is None:
        return False, None, "Kollektion ohne aktives Produkt", False
    if f["zahl"] >= kinfo["min"] - 0.005:
        return True, None, "ok", False
    return False, kinfo["min"], "Kollektion ab %.2f" % kinfo["min"], not f["ab"]


def urteil(f, info):
    """Rein. info = {status, min, max, preise:set, vergleich:set} oder None → (ok:bool, soll:float|None, grund, ab_einfuegen:bool)."""
    if info is None:
        return True, None, "produkt fehlt", False          # tote Links prüft tote_produktlinks_umleiten.py
    z = f["zahl"]
    if f["ab"]:
        if abs(z - info["min"]) < 0.005:
            return True, None, "ok", False
        return False, info["min"], "ab ≠ min", False
    if any(abs(z - p) < 0.005 for p in info["preise"]):
        return True, None, "ok", False
    if any(abs(z - p) < 0.005 for p in info["vergleich"]):
        return True, None, "vergleichspreis", False
    if abs(info["min"] - info["max"]) < 0.005:
        return False, info["min"], "abweichung", False
    # mehrere Variantenpreise, Textpreis ist keiner davon → «ab <min>» ist die einzige eindeutig wahre Aussage
    return False, info["min"], "mehrere Variantenpreise → ab min", True


def _fmt(alt_roh, neu):
    """Zahl im Stil der Vorlage: Komma bleibt Komma, «CHF 20» bleibt ganzzahlig, wenn der neue Preis ganz ist."""
    komma = "," in alt_roh and not re.search(r"\d,\d{3}", alt_roh)
    if re.fullmatch(r"\d+(?:[.,](?:-{1,2}|–))?", alt_roh) and abs(neu - round(neu)) < 0.005:
        return str(int(round(neu))) + alt_roh[len(re.match(r"\d+", alt_roh).group(0)):]
    s = "%.2f" % neu
    return s.replace(".", ",") if komma else s


def _ersatz(html, f, soll, ab_einfuegen, lang):
    """→ (start, ende, neuer Text) für einen Preisfund: Zahl ersetzen; bei ab_einfuegen «ab »/«dès » davor (ein «für »/«pour » davor fällt weg);
    ein «(Stand JJJJ-MM-TT» direkt danach bekommt das heutige Datum."""
    zs, ze = f["z_start"], f["z_ende"]
    neu_z = _fmt(html[zs:ze], soll)
    start, ende = zs, ze
    neu = neu_z
    if ab_einfuegen:
        start = f["pos"]                     # ganzer Preis inkl. Währung
        roh = html[f["pos"]:ze]
        mitte = roh[:zs - f["pos"]] + neu_z  # «CHF 31.90» oder «31.90 » (Währung danach bleibt)
        wort = "dès " if lang == "fr" else "ab "
        vor = html[max(0, start - 6):start]
        m = re.search(r"(?:für|pour)(\s|&nbsp;)+$", vor, re.I)
        if m:
            start -= len(m.group(0))
        neu = wort + mitte
    m = STAND_RE.match(html[f["ende"]:f["ende"] + 30])
    if m:
        neu = neu + html[ze:f["ende"]] + m.group(1) + HEUTE
        ende = f["ende"] + m.end()
    return start, ende, neu


def bewerte(html, infos, artikel=None, lang="de"):
    """Rein. → (abweichungen, grenzfaelle, aenderungen) für einen HTML-Text.
    aenderungen = Liste (start, ende, neu_text, beschreibung, handle, alt, neu, art)."""
    funde = finde(html)
    abw, grenz, aend = [], [], []
    for f in funde:
        if f["art"] == "spanne" and f["handle"]:
            # Spanne «CHF a–b» muss genau min–max des Produkts sein (17.12. Prüfung: 5 veraltete Spannen blieben sonst still)
            info = infos.get(f["handle"])
            if info and not (abs(f["zahl"] - info["min"]) < 0.005 and abs(f["bis"] - info["max"]) < 0.005):
                abw.append((f, "spanne", None))
                grenz.append((f, "Spanne %.2f–%.2f ≠ Shop %.2f–%.2f (nicht angefasst) «%s»" % (f["zahl"], f["bis"], info["min"], info["max"], f["kontext"])))
            continue
        if f["art"] == "koll":
            kinfo = infos.get("koll:" + f["koll"])
            ok, soll, grund, ab_ein = urteil_koll(f, kinfo)
            if kinfo and kinfo.get("aktiv") and not any(abs(f["zahl"] - x) < 0.005 for x in kinfo.get("preise") or ()):
                f["hinweis"] = "kein aktives Produkt in %s kostet genau %.2f" % (f["koll"], f["zahl"])
            if ok:
                continue
            abw.append((f, grund, soll))
            if soll is None:
                grenz.append((f, "%s: %s — Karte von Hand prüfen" % (f["koll"], grund)))
                continue
            faktor = soll / f["zahl"] if f["zahl"] else 99
            if faktor < SPRUNG[0] or faktor > SPRUNG[1]:
                grenz.append((f, "%s: Kartenpreis %.2f, Kollektion ab %.2f (Faktor %.2f) — nicht angefasst" % (f["koll"], f["zahl"], soll, faktor)))
                continue
            st, en, txt = _ersatz(html, f, soll, ab_ein, lang)
            aend.append((st, en, txt, "Kollektion %s %.2f → %s%.2f" % (f["koll"], f["zahl"], "ab " if ab_ein else "", soll), "koll:" + f["koll"],
                         f["zahl"], soll, "preis"))
            continue
        if f["art"] == "naeherung" and f["handle"]:
            ok, soll, grund, _ = urteil(f, infos.get(f["handle"]))
            if not ok:
                grenz.append((f, "Näherung «%s» ≠ Shop (nicht angefasst)" % f["kontext"]))
            continue
        if f["art"] != "preis" or not f["handle"]:
            continue
        info = infos.get(f["handle"])
        ok, soll, grund, ab_ein = urteil(f, info)
        f["alt"], f["neu"] = f["zahl"], f["zahl"]
        if ok:
            continue
        abw.append((f, grund, soll))
        if info.get("status") != "ACTIVE":
            grenz.append((f, "%s: Produkt %s — nicht korrigiert" % (f["handle"], info.get("status"))))
            continue
        faktor = soll / f["zahl"] if f["zahl"] else 99
        if not (SPRUNG[0] <= faktor <= SPRUNG[1]) and (artikel, f["handle"]) not in FREIGABE_SPRUNG:
            grenz.append((f, "%s: Sprung %.2f → %.2f (Faktor %.2f) — Text beschreibt evtl. ein anderes Produkt, nicht angefasst"
                          % (f["handle"], f["zahl"], soll, faktor)))
            continue
        f["neu"] = soll
        st, en, txt = _ersatz(html, f, soll, ab_ein, lang)
        aend.append((st, en, txt, "%s %.2f → %s%.2f" % (f["handle"], f["zahl"], "ab " if ab_ein else "", soll), f["handle"], f["zahl"], soll, "preis"))
    # Summen: nur wenn sie vorher genau die Summe der Produktpreise davor im selben Abschnitt war
    for f in funde:
        if f["art"] != "summe":
            continue
        teile = [g for g in funde if g["abschnitt"] == f["abschnitt"] and g["art"] == "preis" and g["handle"] and g["pos"] < f["pos"]]
        if not teile:
            continue
        alt_s = round(sum(g.get("alt", g["zahl"]) for g in teile), 2)
        neu_s = round(sum(g.get("neu", g["zahl"]) for g in teile), 2)
        geaendert = any(abs(g.get("neu", g["zahl"]) - g["zahl"]) > 0.004 for g in teile)
        if abs(alt_s - f["zahl"]) < 0.005:
            if geaendert:
                st, en, txt = _ersatz(html, f, neu_s, False, lang)
                aend.append((st, en, txt, "Summe %.2f → %.2f" % (f["zahl"], neu_s), None, f["zahl"], neu_s, "summe"))
                abw.append((f, "summe", neu_s))
        elif abs(neu_s - f["zahl"]) > 0.004 and geaendert:
            grenz.append((f, "Summe «%s» passt nicht zu den Teilen (%.2f) — nicht angefasst" % (f["kontext"], alt_s)))
            abw.append((f, "summe unklar", None))
    return abw, grenz, sorted(aend)


def anwenden(html, aend):
    """Rein. Ersetzt von hinten nach vorn."""
    for (zs, ze, neu, *_r) in sorted(aend, reverse=True):
        html = html[:zs] + neu + html[ze:]
    return html


def fr_nachziehen(fr_html, de_aend, infos, artikel=None):
    """Rein. Zieht die DE-Korrekturen in die FR-Fassung nach: gleiche Prüfung auf dem FR-Text, aber nur Änderungen für Handles/Summen,
    die auch in DE geändert wurden (ein FR-Preis, den DE nicht hatte, bleibt der FR-Übersetzung überlassen).
    → (neues_html, gemacht, fehlend): fehlend = DE-Änderungen, die in FR nicht wiedergefunden wurden."""
    abw, grenz, aend = bewerte(fr_html, infos, artikel, "fr")
    soll = {(a[4], a[5], a[6]) for a in de_aend if a[7] == "preis"}
    soll_s = {(a[5], a[6]) for a in de_aend if a[7] == "summe"}
    nimm = [a for a in aend if (a[7] == "preis" and (a[4], a[5], a[6]) in soll) or (a[7] == "summe" and (a[5], a[6]) in soll_s)]
    gefunden = {(a[4], a[5], a[6]) for a in nimm if a[7] == "preis"} | {("Σ", a[5], a[6]) for a in nimm if a[7] == "summe"}
    fehlend = [k for k in soll if k not in gefunden] + [("Σ",) + k for k in soll_s if ("Σ",) + k not in gefunden]
    return anwenden(fr_html, nimm), nimm, fehlend


# ---------------------------------------------------------------- Netz

def _gql():
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    return gql


def artikel_laden(gql):
    """Alle Artikel der Blogs BLOGS. Oberste articles-Abfrage (250 je Seite, < 1 s) — die frühere Abfrage je Blog (articles unter blog, 50 je
    Seite) brauchte gemessen 36 s für dieselben 360 Artikel (17.12.2026)."""
    out, cur = [], None
    while True:
        d = gql("query($c:String){articles(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title body summary isPublished blog{handle}}}}",
                {"c": cur})["articles"]
        for n in d["nodes"]:
            n["blog"] = (n.pop("blog") or {}).get("handle")
            if n["blog"] in BLOGS:
                out.append(n)
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out


# ---------------------------------------------------------------- Seiten + Kollektionen (17.12.2026) — dieselben Regeln wie für Artikel
# Ein «Dokument» = {typ: artikel|seite|kollektion, id, handle, blog (Blog-Handle bzw. «seite»/«kollektion»), titel, felder {body, summary},
# fr {body_html|summary_html: {value, outdated}}}. Seiten: veröffentlicht, ohne internal-*. Kollektionen: published_status:published mit Text.
FR_KEY = {"body": "body_html", "summary": "summary_html"}


def seiten_laden(gql):
    out, cur = [], None
    while True:
        d = gql("query($c:String){pages(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title body isPublished}}}", {"c": cur})["pages"]
        out += [n for n in d["nodes"] if n["isPublished"] and not n["handle"].startswith("internal-")]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out


def kollektionen_laden(gql):
    out, cur = [], None
    while True:
        d = gql('query($c:String){collections(first:250,after:$c,query:"published_status:published"){pageInfo{hasNextPage endCursor} '
                "nodes{id handle title descriptionHtml}}}", {"c": cur})["collections"]
        out += [n for n in d["nodes"] if (n.get("descriptionHtml") or "").strip()]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out


def fr_uebersetzungen(gql, ids):
    """→ {gid: {key: {value, outdated}}} — NUR translations (schnell); translatableContent/digest kostet gemessen 4× mehr und wird erst beim
    Schreiben frisch geholt (fr_laden)."""
    out = {}
    ids = list(ids)
    for i in range(0, len(ids), 250):
        d = gql('query($ids:[ID!]!){translatableResourcesByIds(resourceIds:$ids,first:250){nodes{resourceId translations(locale:"fr"){key value outdated}}}}',
                {"ids": ids[i:i + 250]})
        for n in d["translatableResourcesByIds"]["nodes"]:
            out[n["resourceId"]] = {t["key"]: t for t in n["translations"] if t.get("value")}
    return out


def parallel(jobs):
    """{name: callable} → {name: Ergebnis}; gleichzeitig (Netz-Wartezeit), Ausnahme wird weitergereicht."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=max(1, min(6, len(jobs)))) as ex:   # ≤ 6 gleichzeitig: der Eimer ist geteilt
        fut = {k: ex.submit(f) for k, f in jobs.items()}
        return {k: f.result() for k, f in fut.items()}


DOK_CACHE = "/tmp/ratgeber_dokumente_cache.json"   # Bündelung: beide Wachen im selben Tageslauf lesen die Texte nur einmal


def cache_frisch(stand, jetzt, max_s, typen):
    """Rein. Cache-Kopf {zeit, typen} → wiederverwendbar? (nur gleiche Typen, jünger als max_s, nicht aus der Zukunft)."""
    return bool(stand) and max_s > 0 and sorted(stand.get("typen") or []) == sorted(typen) and 0 <= jetzt - float(stand.get("zeit") or 0) <= max_s


def dokumente_laden(gql, typen=("artikel", "seite", "kollektion"), cache_s=0):
    """→ Liste Dokumente (siehe oben) inkl. FR. Artikel, Seiten und Kollektionen werden gleichzeitig geladen. cache_s > 0 (nur --wache):
    ein höchstens so alter Stand aus DOK_CACHE wird wiederverwendet und ein frisch geladener dort abgelegt (gemessen 17.12.: der Eimer der App
    wird von anderen Motoren leer gehalten — dieselben 2051 Texte brauchten je nach Last 5 s oder 73 s). SCHARF lädt immer frisch."""
    if cache_s > 0:
        try:
            st = json.load(open(DOK_CACHE))
            if cache_frisch(st, time.time(), cache_s, typen):
                return st["docs"]
        except Exception:
            pass
    docs = _dokumente_laden(gql, typen)
    if cache_s > 0:
        try:
            tmp = DOK_CACHE + ".%d" % os.getpid()
            json.dump({"zeit": time.time(), "typen": list(typen), "docs": docs}, open(tmp, "w"), ensure_ascii=False)
            os.replace(tmp, DOK_CACHE)
        except Exception:
            pass
    return docs


def _dokumente_laden(gql, typen):
    jobs = {}
    if "artikel" in typen:
        jobs["artikel"] = lambda: artikel_laden(gql)
    if "seite" in typen:
        jobs["seite"] = lambda: seiten_laden(gql)
    if "kollektion" in typen:
        jobs["kollektion"] = lambda: kollektionen_laden(gql)
    roh = parallel(jobs)
    docs = []
    for a in roh.get("artikel", []):
        docs.append({"typ": "artikel", "id": a["id"], "handle": a["handle"], "blog": a["blog"], "titel": a.get("title"),
                     "felder": {"body": a.get("body") or "", "summary": a.get("summary") or ""}, "roh": a})
    for x in roh.get("seite", []):
        docs.append({"typ": "seite", "id": x["id"], "handle": x["handle"], "blog": "seite", "titel": x.get("title"),
                     "felder": {"body": x.get("body") or ""}, "roh": x})
    for x in roh.get("kollektion", []):
        docs.append({"typ": "kollektion", "id": x["id"], "handle": x["handle"], "blog": "kollektion", "titel": x.get("title"),
                     "felder": {"body": x.get("descriptionHtml") or ""}, "roh": x})
    ids = [d["id"] for d in docs]
    teile = [ids[i:i + 250] for i in range(0, len(ids), 250)]
    fr = {}
    for teil in parallel({i: (lambda t=t: fr_uebersetzungen(gql, t)) for i, t in enumerate(teile)}).values():
        fr.update(teil)
    for d in docs:
        d["fr"] = fr.get(d["id"], {})
    return docs


def schreiben(gql, doc, neu):
    """neu = {feld: html} → (fehler|None, rueck {feld: html}). Kollektionen: NUR descriptionHtml (nie Regeln, Produkte, Titel).
    Jedes Schreiben verwirft den Text-Cache der Wachen (sonst meldete die nächste --wache den alten Stand)."""
    try:
        os.remove(DOK_CACHE)
    except OSError:
        pass
    if doc["typ"] == "artikel":
        r = gql("mutation($id:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$id,article:$a){article{body summary} userErrors{field message}}}",
                {"id": doc["id"], "a": neu})["articleUpdate"]
        return r["userErrors"] or None, (r.get("article") or {})
    if doc["typ"] == "seite":
        r = gql("mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){page{body} userErrors{field message}}}",
                {"id": doc["id"], "p": {"body": neu["body"]}})["pageUpdate"]
        return r["userErrors"] or None, {"body": (r.get("page") or {}).get("body")}
    if doc["typ"] == "kollektion":
        assert set(neu) == {"body"}
        r = gql("mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{descriptionHtml} userErrors{field message}}}",
                {"i": {"id": doc["id"], "descriptionHtml": neu["body"]}})["collectionUpdate"]
        return r["userErrors"] or None, {"body": (r.get("collection") or {}).get("descriptionHtml")}
    raise ValueError(doc["typ"])


def _preise_teil(gql, teil, varianten=True):
    """varianten=False: nur Preisspanne + Vergleichspreis-Spanne (≈ 3 Kostenpunkte je Produkt statt ≈ 100 mit variants(first:100) —
    gemessen 17.12.: 695 Produkte mit Varianten = 28 s Drosselung, ohne < 3 s)."""
    kopf = ",".join("$h%d:String!" % j for j in range(len(teil)))
    var = "variants(first:100){nodes{price compareAtPrice}}" if varianten else ""
    rumpf = " ".join("p%d:productByIdentifier(identifier:{handle:$h%d}){status priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}} "
                     "compareAtPriceRange{minVariantCompareAtPrice{amount} maxVariantCompareAtPrice{amount}} %s}" % (j, j, var) for j in range(len(teil)))
    d = gql("query(%s){%s}" % (kopf, rumpf), {"h%d" % j: h for j, h in enumerate(teil)})
    infos = {}
    for j, h in enumerate(teil):
        p = d.get("p%d" % j)
        if not p:
            infos[h] = None
            continue
        mn, mx = float(p["priceRangeV2"]["minVariantPrice"]["amount"]), float(p["priceRangeV2"]["maxVariantPrice"]["amount"])
        cr = p.get("compareAtPriceRange") or {}
        vg = {round(float((cr.get(k) or {}).get("amount") or 0), 2) for k in ("minVariantCompareAtPrice", "maxVariantCompareAtPrice")} - {0.0}
        if varianten:
            vs = p["variants"]["nodes"]
            preise = {round(float(v["price"]), 2) for v in vs}
            vg = {round(float(v["compareAtPrice"]), 2) for v in vs if v.get("compareAtPrice")}
        else:
            preise = {round(mn, 2), round(mx, 2)}
        infos[h] = {"status": p["status"], "min": mn, "max": mx, "preise": preise, "vergleich": vg, "varianten": varianten}
    return infos


def _koll_eins(gql, h, seiten=12):
    """Kollektion → {aktiv, min, preise}: Produkte nach Preis aufsteigend (sortKey PRICE), blättern bis zum ersten ACTIVE (gemessen 17.12.:
    in baby-kleinkind sind die 100 günstigsten alles Entwürfe); min = kleinster Preis der aktiven Produkte dieser Seite. None = gibt es nicht."""
    cur, ps = None, []
    for _ in range(seiten):
        d = gql("query($h:String!,$c:String){collectionByIdentifier(identifier:{handle:$h}){products(first:250,after:$c,sortKey:PRICE){"
                "pageInfo{hasNextPage endCursor} nodes{status priceRangeV2{minVariantPrice{amount}}}}}}", {"h": h, "c": cur})
        c = d.get("collectionByIdentifier")
        if not c:
            return None
        ps += [round(float(n["priceRangeV2"]["minVariantPrice"]["amount"]), 2) for n in c["products"]["nodes"] if n["status"] == "ACTIVE"]
        if ps or not c["products"]["pageInfo"]["hasNextPage"]:
            break
        cur = c["products"]["pageInfo"]["endCursor"]
    return {"aktiv": len(ps), "min": min(ps) if ps else None, "preise": set(ps)}


def varianten_noetig(infos, textpreise):
    """Rein. Handles, deren Variantenliste das Urteil entscheidet: ein Textpreis ist weder min noch max und liegt strikt dazwischen oder das
    Produkt hat Vergleichspreise. Sonst genügt die Spanne (min/max/Vergleichsspanne) für dasselbe Urteil."""
    return [h for h in sorted(textpreise) if infos.get(h) and any(
        not (abs(z - infos[h]["min"]) < 0.005 or abs(z - infos[h]["max"]) < 0.005) and
        (infos[h]["min"] < z < infos[h]["max"] or infos[h]["vergleich"]) for z in textpreise[h])]


def preise_laden(gql, handles, kollektionen=(), textpreise=None):
    """Produkt-Preise + Kollektions-Mindestpreise («koll:<h>»), Bündel gleichzeitig. Zweistufig: erst nur Spannen; Varianten (teuer) nur für
    Produkte, bei denen ein Textpreis strikt zwischen min und max liegt (oder ein Vergleichspreis im Spiel ist) — nur dort entscheidet die
    Variantenliste. textpreise = {handle: {zahl, …}}; None = für alle Varianten laden."""
    hs, ks = sorted(handles), sorted(kollektionen)
    jobs = {("p", i): (lambda t=hs[i:i + BUENDEL]: _preise_teil(gql, t, textpreise is None)) for i in range(0, len(hs), BUENDEL)}
    jobs.update({("k", h): (lambda h=h: {"koll:" + h: _koll_eins(gql, h)}) for h in ks})
    infos = {}
    for teil in parallel(jobs).values() if jobs else []:
        infos.update(teil)
    if textpreise is not None:
        nach = varianten_noetig(infos, textpreise)
        for teil in parallel({i: (lambda t=nach[i:i + 10]: _preise_teil(gql, t, True)) for i in range(0, len(nach), 10)}).values():
            infos.update(teil)
    return infos


def felder_je_dok(d):
    """→ Liste (feld, sprache, html): DE-Felder und vorhandene FR-Übersetzungen derselben Felder."""
    out = [(f, "de", h or "") for f, h in d["felder"].items()]
    for f in d["felder"]:
        t = d.get("fr", {}).get(FR_KEY[f])
        if t and t.get("value"):
            out.append(("fr_" + f, "fr", t["value"]))
    return out


def pruefen(gql, typen=("artikel", "seite", "kollektion"), cache_s=0):
    docs = dokumente_laden(gql, typen, cache_s)
    textpreise, kolls = {}, set()
    for d in docs:
        for feld, lang, html in felder_je_dok(d):
            for f in finde(html):
                if f["handle"]:
                    textpreise.setdefault(f["handle"], set()).update({f["zahl"], f.get("bis", f["zahl"])})
                if f.get("koll"):
                    kolls.add(f["koll"])
    infos = preise_laden(gql, set(textpreise), kolls, textpreise)
    erg = []
    for d in docs:
        je = {}
        for feld, lang, html in felder_je_dok(d):
            je[feld] = bewerte(html, infos, d["handle"], lang)
        erg.append((d, je))
    return docs, infos, erg


def fr_laden(gql, gid):
    d = gql('query($id:ID!){translatableResource(resourceId:$id){translatableContent{key value digest locale} translations(locale:"fr"){key value outdated}}}', {"id": gid})
    r = d.get("translatableResource") or {}
    return {c["key"]: c for c in r.get("translatableContent") or []}, {t["key"]: t for t in r.get("translations") or []}


def nur_melden(d):
    """Rechtliche/technische Seiten werden nie automatisch geschrieben (Befund = Hand), auch wenn die Regel eindeutig wäre."""
    return d["typ"] == "seite" and d["handle"] in NUR_MELDEN_SEITEN


def sicherung_schreiben(pfad, eintraege):
    """Hängt Einträge an (je (id, wache) nur der ÄLTESTE Stand bleibt — der Rückweg führt zum Original)."""
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    alt = []
    if os.path.exists(pfad):
        try:
            alt = json.load(open(pfad))
        except Exception:
            alt = []
    bekannt = {(x["id"], x.get("wache", "")) for x in alt}
    neu = [e for e in eintraege if (e["id"], e.get("wache", "")) not in bekannt]
    json.dump(alt + neu, open(pfad, "w"), ensure_ascii=False, indent=1)
    return len(neu)


def zaehlen(erg):
    """→ dict mit n_abw, n_dok, n_aend (DE+FR, ohne Nur-melden-Seiten), n_grenz, je_typ {typ: Dokumente mit Befund}."""
    z = {"n_abw": 0, "n_dok": 0, "n_aend": 0, "n_grenz": 0, "je_typ": {}}
    for d, je in erg:
        b = sum(len(je[f][0]) for f in je)
        z["n_abw"] += b
        z["n_grenz"] += sum(len(je[f][1]) for f in je)
        if not nur_melden(d):
            z["n_aend"] += sum(len(je[f][2]) for f in je)
        if b:
            z["n_dok"] += 1
            z["je_typ"][d["typ"]] = z["je_typ"].get(d["typ"], 0) + 1
    return z


def _typen_text(docs):
    n = {}
    for d in docs:
        n[d["typ"]] = n.get(d["typ"], 0) + 1
    return "%d Artikel, %d Seiten, %d Kollektionen" % (n.get("artikel", 0), n.get("seite", 0), n.get("kollektion", 0))


def fr_schreiben(gql, d, je, bewerte_fr, vorher_fr):
    """FR derselben Felder nachziehen: frische Übersetzung + frischer Digest holen, die Regel auf dem FRISCHEN FR-Text neu rechnen und
    registrieren — nur wo FR existiert und vor dem Lauf nicht schon outdated war. bewerte_fr(html) → aend. → (registriert, ausgelassen)."""
    if not any(je.get("fr_" + f, ((), (), ()))[2] for f in d["felder"]):
        return 0, 0
    time.sleep(PAUSE)
    c, t = fr_laden(gql, d["id"])
    regs, skip = [], 0
    for f in d["felder"]:
        key = FR_KEY[f]
        if not je.get("fr_" + f, ((), (), ()))[2] or key not in t or key not in c:
            continue
        if (vorher_fr.get(key) or {}).get("outdated"):
            print("FR %s [%s]: war schon vorher outdated — nicht registriert" % (d["handle"], key))
            skip += 1
            continue
        aend = bewerte_fr(t[key]["value"])
        if not aend:
            continue
        regs.append({"key": key, "value": anwenden(t[key]["value"], aend), "locale": "fr", "translatableContentDigest": c[key]["digest"]})
    if regs:
        rr = gql("mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message} translations{key outdated}}}",
                 {"id": d["id"], "t": regs})["translationsRegister"]
        if rr["userErrors"]:
            print("FR-FEHLER %s: %s" % (d["handle"], rr["userErrors"]))
            return 0, skip + len(regs)
        print("FR %s: %s registriert" % (d["handle"], ",".join(x["key"] for x in regs)))
    return len(regs), skip


def main():
    arg = sys.argv[1:]
    if "--selbsttest" in arg:
        sys.exit(selbsttest())
    wache = "--wache" in arg
    scharf = os.environ.get("SCHARF") == "1" and not wache
    try:
        gql = _gql()
        docs, infos, erg = pruefen(gql, cache_s=CACHE_S if wache else 0)
    except Exception as e:
        print("RATGEBER-PREISE: unklar (%s)" % str(e)[:160])
        sys.exit(3)
    z = zaehlen(erg)
    if wache:
        if z["n_abw"]:
            bsp = ["%s/%s" % (d["typ"][:5], d["handle"][:40]) for d, je in erg if any(je[f][0] for f in je)][:3]
            print("%s RATGEBER-PREISE: %d Abweichungen in %d von %d Dokumenten (%s; DE+FR; davon %d eindeutig korrigierbar, %d Grenzfälle) — z. B. %s · %s"
                  % (WARN, z["n_abw"], z["n_dok"], len(docs), ", ".join("%s %d" % kv for kv in sorted(z["je_typ"].items())), z["n_aend"], z["n_grenz"],
                     ", ".join(bsp), "SCHARF=1 python3 automation/ratgeber_preise_wache.py" if z["n_aend"] else "Grenzfälle von Hand: Text/Link prüfen (Liste: Trockenlauf)"))
            sys.exit(2)
        print("RATGEBER-PREISE: ok — %s (DE+FR), %d Produkte + %d Kollektionen mit Preis im Text"
              % (_typen_text(docs), sum(1 for k, v in infos.items() if v and not k.startswith("koll:")),
                 sum(1 for k, v in infos.items() if v and k.startswith("koll:"))))
        sys.exit(0)
    for d, je in erg:
        for feld in je:
            abw, grenz, aend = je[feld]
            for x in aend:
                print("%s  %s/%s [%s] %s" % ("MELDEN" if nur_melden(d) else "ÄNDERN", d["blog"], d["handle"], feld, x[3]))
            for f, txt in grenz:
                print("GRENZ   %s/%s [%s] %s | %s" % (d["blog"], d["handle"], feld, txt, f["kontext"]))
    for d, je in erg:
        for feld, lang, html in felder_je_dok(d):
            for f in finde(html):
                if f.get("art") == "koll":
                    kinfo = infos.get("koll:" + f["koll"]) or {}
                    print("KARTE   %s/%s [%s] %s %.2f (Kollektion ab %s, %d aktive auf der ersten Preisseite)%s"
                          % (d["blog"], d["handle"], feld, f["koll"], f["zahl"], kinfo.get("min"), kinfo.get("aktiv") or 0,
                             "" if any(abs(f["zahl"] - x) < 0.005 for x in kinfo.get("preise") or ()) else " · kein Produkt zu genau diesem Preis"))
    print("SUMME: %s, %d Abweichungen in %d Dokumenten, %d eindeutige Änderungen (DE+FR), %d Grenzfälle%s"
          % (_typen_text(docs), z["n_abw"], z["n_dok"], z["n_aend"], z["n_grenz"], "" if scharf else " · TROCKEN (SCHARF=1 schreibt)"))
    if not scharf or not z["n_aend"]:
        return
    zu = [(d, je) for d, je in erg if not nur_melden(d) and any(je[f][2] for f in je)]
    for pfad, typen in ((SICHERUNG, ("artikel",)), (SICHERUNG_SEITEN, ("seite", "kollektion"))):
        eintr = [{"wache": "preise", "typ": d["typ"], "id": d["id"], "blog": d["blog"], "handle": d["handle"], "felder": d["felder"],
                  "fr": {k: {"value": v["value"], "outdated": v["outdated"]} for k, v in d["fr"].items() if k in FR_KEY.values()},
                  "zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())} for d, je in zu if d["typ"] in typen]
        if eintr:
            print("Sicherung: %s (+%d)" % (os.path.relpath(pfad, REPO), sicherung_schreiben(pfad, eintr)))
    fr_ok = fr_skip = 0
    for d, je in zu:
        neu = {f: anwenden(d["felder"][f], je[f][2]) for f in d["felder"] if je.get(f) and je[f][2]}
        if neu:
            fehler, rueck = schreiben(gql, d, neu)
            if fehler:
                print("FEHLER %s/%s: %s" % (d["typ"], d["handle"], fehler))
                continue
            for k, v in neu.items():
                if (rueck.get(k) or "") != v:
                    print("HINWEIS %s [%s]: Rücklese weicht im HTML ab (Normalisierung) — Nachlauf --wache prüft" % (d["handle"], k))
        ok, skip = fr_schreiben(gql, d, je, lambda h: bewerte(h, infos, d["handle"], "fr")[2], d["fr"])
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

    I = lambda p, st="ACTIVE", pr=None, vg=(): {"status": st, "min": min(pr or [p]), "max": max(pr or [p]), "preise": set(pr or [p]), "vergleich": set(vg)}
    infos = {"ufo-kristall-salzlampe-900a8e": I(26.90), "premium-bambus-aroma-diffuser-300ml": I(39.90),
             "leuchtendes-led-hundehalsband-680704": I(16.90), "anti-rutsch-slow-feeder-napf-fur-hunde-610600": I(19.90),
             "sonnenbrille-retro": I(16.90), "set-mehrfach": I(19.90, pr=[19.90, 24.90]), "kissen": I(29.90, vg=[39.90]),
             "baby-pflegeset": I(17.90), "entwurf": I(10.00, st="DRAFT")}
    # 1 Salzlampe im Fliesstext (echter Fall): 24.90 → 26.90
    h = '<p>die <a href="/products/ufo-kristall-salzlampe-900a8e">UFO Kristall-Salzlampe</a> — eine Kuppel, 99 × 99 × 65 mm, 380 g, dimmbar, für CHF 24.90. Wer</p>'
    a, g, ae = bewerte(h, infos)
    gleich("Salzlampe erkannt", [x[3] for x in ae], ["ufo-kristall-salzlampe-900a8e 24.90 → 26.90"])
    gleich("Salzlampe geschrieben", "für CHF 26.90." in anwenden(h, ae), True)
    # 2 Karte (div, Bild-Link vor dem Preis, Versand danach darf nicht getroffen werden)
    karte = ('<div style="display:flex"><a href="/products/ufo-kristall-salzlampe-900a8e"><img src="x.jpg" alt="Salzlampe CHF 24.90"></a><div><div>Aus dem Shop</div>'
             '<div>UFO Kristall-Salzlampe</div><div>CHF 24.90 · Versand CHF 4.90, gratis ab CHF 50 · 30 Tage Rückgabe</div>'
             '<a href="/products/ufo-kristall-salzlampe-900a8e">Zum Produkt</a></div></div>')
    a, g, ae = bewerte(karte, infos)
    gleich("Karte: genau 1 Änderung (Alt-Text, Versand und Schwelle nicht)", len(ae), 1)
    gleich("Karte: Versand bleibt 4.90", "Versand CHF 4.90, gratis ab CHF 50" in anwenden(karte, ae), True)
    gleich("Karte: Alt-Text unberührt", 'alt="Salzlampe CHF 24.90"' in anwenden(karte, ae), True)
    # 3 Preis eines ANDEREN Produkts im selben Absatz wird diesem zugeordnet, nicht dem ersten
    h = ('<p>Zur <a href="/products/ufo-kristall-salzlampe-900a8e">Salzlampe</a> passt ein <a href="/products/premium-bambus-aroma-diffuser-300ml">Diffuser</a> '
         'für CHF 39.90.</p>')
    a, g, ae = bewerte(h, infos)
    gleich("anderes Produkt: Diffuser-Preis stimmt → keine Änderung", (a, ae), ([], []))
    # 4 Kombi mit Klammerpreisen und Summe (echter Fall Magazin Muttertag): 15.90 → 19.90, 32.80 → 36.80
    h = ('<p>Kombination: <a href="/products/leuchtendes-led-hundehalsband-680704">LED-Hundehalsband</a> (16.90) + '
         '<a href="/products/anti-rutsch-slow-feeder-napf-fur-hunde-610600">Slow Feeder</a> (15.90) = CHF 32.80. Mit Code</p>')
    a, g, ae = bewerte(h, infos)
    neu = anwenden(h, ae)
    gleich("Kombi: Napf korrigiert", "(19.90)" in neu, True)
    gleich("Kombi: Halsband bleibt", "(16.90)" in neu, True)
    gleich("Kombi: Summe neu", "= CHF 36.80" in neu, True)
    # 5 Summe, die nicht zu den Teilen passt → Grenzfall, nicht angefasst
    h2 = h.replace("32.80", "30.00")
    a, g, ae = bewerte(h2, infos)
    gleich("Summe unklar: Summe bleibt", "CHF 30.00" in anwenden(h2, ae), True)
    gleich("Summe unklar: Grenzfall gemeldet", any("Summe" in t for _, t in g), True)
    # 6 Sonnenbrille 39.90 → 16.90 (echter Fall, Faktor 0.42): ohne Freigabe Grenzfall, mit Freigabe (Artikel, Produkt) korrigiert; Li-Punkt
    h = '<ul><li><a href="/products/sonnenbrille-retro">Retro-Sonnenbrille</a> — CHF 39.90</li><li>Nichts</li></ul>'
    a, g, ae = bewerte(h, infos)
    gleich("Sprung ohne Freigabe → Grenzfall", (len(g), ae), (1, []))
    FREIGABE_SPRUNG.add(("test-artikel", "sonnenbrille-retro"))
    a, g, ae = bewerte(h, infos, "test-artikel")
    gleich("Sprung mit Freigabe", [x[3] for x in ae], ["sonnenbrille-retro 39.90 → 16.90"])
    # 7 «ab»-Preis: ab = min ok; ab falsch → min; ohne ab bei mehreren Variantenpreisen = Grenzfall
    a, g, ae = bewerte('<p><a href="/products/set-mehrfach">Set</a> ab CHF 19.90</p>', infos)
    gleich("ab = min ok", a, [])
    a, g, ae = bewerte('<p><a href="/products/set-mehrfach">Set</a> ab CHF 17.90</p>', infos)
    gleich("ab ≠ min → min", [x[3] for x in ae], ["set-mehrfach 17.90 → 19.90"])
    a, g, ae = bewerte('<p><a href="/products/set-mehrfach">Set</a> in Gross für CHF 24.90</p>', infos)
    gleich("Variantenpreis ok", a, [])
    h = '<p>Das <a href="/products/set-mehrfach">Set</a> ist für CHF 21.90 zu haben</p>'
    a, g, ae = bewerte(h, infos)
    gleich("mehrere Preise ohne ab → «ab min», «für» fällt weg", anwenden(h, ae), '<p>Das <a href="/products/set-mehrfach">Set</a> ist ab CHF 19.90 zu haben</p>')
    h = '<p>La <a href="/products/set-mehrfach">set</a> pour CHF 21.90</p>'
    gleich("FR: «dès»", anwenden(h, bewerte(h, infos, None, "fr")[2]), '<p>La <a href="/products/set-mehrfach">set</a> dès CHF 19.90</p>')
    # 8 Durchgestrichen / Vergleichspreis kein Fehler
    a, g, ae = bewerte('<p><a href="/products/kissen">Kissen</a> <s>CHF 49.90</s> jetzt CHF 29.90</p>', infos)
    gleich("durchgestrichen kein Fehler", (a, ae), ([], []))
    a, g, ae = bewerte('<p><a href="/products/kissen">Kissen</a> für CHF 29.90 statt CHF 59.90</p>', infos)
    gleich("statt kein Fehler", (a, ae), ([], []))
    a, g, ae = bewerte('<p><a href="/products/kissen">Kissen</a>, Vergleichspreis CHF 39.90</p>', infos)
    gleich("Vergleichspreis kein Fehler", a, [])
    # 9 Überschrift mit Preis, Link im Absatz danach (echter Fall Magazin «8. Baby Beauty- und Pflegeset — CHF 15.90»)
    h = '<h3>8. Baby Pflegeset — CHF 15.90</h3><p>Für Eltern. <a href="/products/baby-pflegeset">Hier ansehen</a>.</p><h3>9. Anderes</h3>'
    a, g, ae = bewerte(h, infos)
    gleich("Überschrift → Produkt danach", [x[3] for x in ae], ["baby-pflegeset 15.90 → 17.90"])
    # 10 Budget/Schwelle/Näherung nie Produktpreis
    a, g, ae = bewerte('<p><a href="/products/sonnenbrille-retro">Brille</a> und mehr Ideen unter CHF 60, Gratis-Versand ab CHF 50.</p>', infos)
    gleich("Budget/Schwelle kein Preis", (a, ae), ([], []))
    a, g, ae = bewerte('<p><a href="/products/sonnenbrille-retro">Brille</a> für rund CHF 20</p>', infos)
    gleich("Näherung nicht geändert", ae, [])
    # 11 Entwurf wird nicht korrigiert; Format mit Komma bleibt Komma
    a, g, ae = bewerte('<p><a href="/products/entwurf">X</a> für CHF 12.90</p>', infos)
    gleich("Entwurf nicht korrigiert", (len(a), ae), (1, []))
    a, g, ae = bewerte('<p><a href="/products/sonnenbrille-retro">Lunettes</a> pour 19,90 CHF</p>', infos)
    gleich("Komma-Format FR", anwenden('<p><a href="/products/sonnenbrille-retro">Lunettes</a> pour 19,90 CHF</p>', ae).endswith("16,90 CHF</p>"), True)
    # 12 FR nachziehen: nur, was DE geändert hat; fehlend gemeldet
    de = '<p>die <a href="/products/ufo-kristall-salzlampe-900a8e">Lampe</a> für CHF 24.90.</p>'
    _, _, de_ae = bewerte(de, infos)
    fr = '<p>la <a href="/fr/products/ufo-kristall-salzlampe-900a8e">lampe</a> pour CHF 24.90. Le <a href="/products/sonnenbrille-retro">X</a> CHF 39.90</p>'
    fneu, gemacht, fehlend = fr_nachziehen(fr, de_ae, infos)
    gleich("FR nachgezogen", ("CHF 26.90" in fneu, "CHF 39.90" in fneu, fehlend), (True, True, []))
    fneu, gemacht, fehlend = fr_nachziehen('<p>sans prix <a href="/products/ufo-kristall-salzlampe-900a8e">lampe</a></p>', de_ae, infos)
    gleich("FR fehlend gemeldet", len(fehlend), 1)
    # 13 Abschnitte: Preis im nächsten Absatz gehört nicht zum Link davor
    a, g, ae = bewerte('<p><a href="/products/sonnenbrille-retro">Brille</a> ist toll</p><p>ein Hut kostet CHF 19.90</p>', infos)
    gleich("Absatzgrenze", ae, [])

    # 14 Preis im Linktext gehört zu DIESEM Link, nicht zum Link davor
    h = ('<p>Die <a href="/products/ufo-kristall-salzlampe-900a8e">Lampe (CHF 26.90)</a> und der '
         '<a href="/products/baby-pflegeset">Pflegeset (CHF 15.90)</a> passen.</p>')
    gleich("Preis im Linktext", [x[3] for x in bewerte(h, infos)[2]], ["baby-pflegeset 15.90 → 17.90"])
    # 15 Karte mit «Ansehen»-Knopf NACH dem Preis: Preis gehört zur eigenen Karte, nicht zum Knopf der Karte davor
    h = ('<div style="b"><div>Lampe</div><div>CHF 26.90 · Versand CHF 4.90</div><a href="/products/ufo-kristall-salzlampe-900a8e">Ansehen</a></div>\n'
         '<div style="b"><div>Brille</div><div>CHF 19.90 (Stand 2026-10-05) · Versand CHF 4.90</div><a href="/products/sonnenbrille-retro">Ansehen</a></div>\n'
         '<div style="b"><div>Kratzbaum</div><div>CHF 64.90</div><a href="/collections/kratzbaeume">Ansehen</a></div>')
    a, g, ae = bewerte(h, infos)
    gleich("Karte Knopf danach", [x[3] for x in ae], ["sonnenbrille-retro 19.90 → 16.90"])
    gleich("Stand-Datum mitgezogen", "CHF 16.90 (Stand %s)" % HEUTE in anwenden(h, ae), True)
    gleich("Karte ohne Produktlink bleibt", "CHF 64.90" in anwenden(h, ae), True)
    # 16 Stückpreis und Satzende/Bindewort trennen
    a, g, ae = bewerte('<p><a href="/products/sonnenbrille-retro">Brillen</a> im Fünferpack: nur CHF 13.90 pro Brille.</p>', infos)
    gleich("Stückpreis kein Produktpreis", ae, [])
    a, g, ae = bewerte('<p>Der <a href="/products/sonnenbrille-retro">Brille</a> hilft. Wer mehr will, findet im 6er-Set Öle für CHF 14.90 etwas.</p>', infos)
    gleich("Satzende trennt", ae, [])
    a, g, ae = bewerte('<p>In der <a href="/products/sonnenbrille-retro">Brille</a> und im Massageball für CHF 19.90 steckt viel.</p>', infos)
    gleich("Bindewort trennt", ae, [])
    a, g, ae = bewerte('<p><a href="/products/sonnenbrille-retro">Brille</a>: Versand CHF 19.90 ins Ausland.</p>', infos)
    gleich("Versandpreis kein Produktpreis", ae, [])

    # 17 (Nachprüfung 17.12.): Spanne, Budgetstufe, verbrauchter Link, Vergleichspreis, Abstand, FR nur DE-Handles
    a, g, ae = bewerte('<ul><li><a href="/products/set-mehrfach">Set</a> – CHF 18.90–24.90</li></ul>', infos)
    gleich("Spanne veraltet → Abweichung, nicht angefasst", (len(a), ae), (1, []))
    a, g, ae = bewerte('<ul><li><a href="/products/set-mehrfach">Set</a> – CHF 19.90–24.90</li></ul>', infos)
    gleich("Spanne = min–max ok", a, [])
    a, g, ae = bewerte('<p>Mehr: <a href="/products/sonnenbrille-retro">Brille</a> CHF 30-80 Sonnenbrille · Wallet</p>', infos)
    gleich("Budgetstufe kein Produktpreis", a, [])
    a, g, ae = bewerte('<p><a href="/products/sonnenbrille-retro">Brille</a> CHF 16.90, dazu ein Etui CHF 12.90</p>', infos)
    gleich("zweiter Preis nach Link verbraucht", ae, [])
    a, g, ae = bewerte('<p><a href="/products/kissen">Kissen</a> für CHF 39.90</p>', infos)
    gleich("Vergleichspreis des Produkts ok", a, [])
    a, g, ae = bewerte('<p><a href="/products/sonnenbrille-retro">Brille</a> ' + 'wort ' * 60 + 'für CHF 14.90</p>', infos)
    gleich("Abstand > MAX_ABSTAND", ae, [])
    fneu, gemacht, fehlend = fr_nachziehen(fr + '<p><a href="/products/baby-pflegeset">set</a> CHF 15.90</p>', de_ae, infos)
    gleich("FR: nur von DE geänderte Handles", "CHF 15.90" in fneu, True)

    # 17.12.2026 Preiszeile unter dem Produktabsatz (echte Fälle sommer-2026 / vatertag): <li>/<p>, die NUR den Preis tragen
    infos["herrenuhr"] = I(45.90)
    sommer = ('<h2>1. 🕶️ Polarisierte Retro-Sonnenbrille</h2><p>Festival-Klassiker 2026: <a href="/products/sonnenbrille-retro">Polarisierte '
              'Retro-Sonnenbrille mit UV-Schutz</a>.</p><ul>\n<li>☀️ UV-Schutz (essentiell!)</li>\n<li>👫 Unisex</li>\n<li>💰 CHF 19.90</li>\n</ul>'
              '<h2>2. 💆 Jade Roller</h2>')
    a, g, ae = bewerte(sommer, infos)
    gleich("Preiszeile <li> → Produkt darüber", [x[3] for x in ae], ["sonnenbrille-retro 19.90 → 16.90"])
    gleich("Preiszeile <li> geschrieben", "<li>💰 CHF 16.90</li>" in anwenden(sommer, ae), True)
    vater = ('<h2>3. 🕶️ Für den Sommer-Papa</h2><p>Zeit für coole <a href="/products/sonnenbrille-retro">Retro-Sonnenbrillen</a>. Polarisiert.</p><ul>\n'
             '<li>☀️ Polarisiert</li>\n<li>👫 Unisex</li>\n</ul><p><strong>💰 CHF %s</strong></p><hr>')
    gleich("Preiszeile <p> hinter <ul> stimmt", bewerte(vater % "16.90", infos)[0], [])
    gleich("Preiszeile <p> hinter <ul> falsch", [x[3] for x in bewerte(vater % "19.90", infos)[2]], ["sonnenbrille-retro 19.90 → 16.90"])
    wallet = ('<h2>2. 👛 Slim Wallet</h2><p>Unser <a href="/collections/portemonnaie">Slim Wallet</a> ist dünn.</p><ul>\n<li>📏 8mm</li>\n</ul>'
              '<p><strong>💰 Nur CHF 49.90</strong></p>')
    gleich("Preiszeile unter Kollektionslink → keine Zuordnung", bewerte(wallet, infos), ([], [], []))
    gleich("Preiszeile nach Überschrift (anderer Abschnitt) → keine", bewerte(wallet.replace('<a href="/collections/portemonnaie">Slim Wallet</a>', "Slim Wallet")
                                                                              .replace("<h2>2.", '<p><a href="/products/sonnenbrille-retro">X</a></p><h2>2.'), infos)[2], [])
    zwei = ('<p>Die <a href="/products/herrenuhr">Uhr</a> ist schlicht.</p><ul>\n<li>⌚ Quarz</li>\n</ul><p>Dazu die <a href="/products/sonnenbrille-retro">'
            'Brille</a>.</p><ul>\n<li>☀️ UV</li>\n<li>💰 CHF 19.90</li>\n</ul>')
    gleich("Liste nach einem ANDEREN Produkt → das nähere", [x[3] for x in bewerte(zwei, infos)[2]], ["sonnenbrille-retro 19.90 → 16.90"])
    koll = ('<p>Die <a href="/products/herrenuhr">Uhr</a> ist schlicht.</p><ul>\n<li>⌚ Quarz</li>\n<li>👉 <a href="/collections/uhren">Alle Uhren</a></li>\n'
            '<li>💰 CHF 19.90</li>\n</ul>')
    gleich("Kollektionslink dazwischen → keine Zuordnung", bewerte(koll, infos), ([], [], []))
    gleich("Absatz mit 2 Produkten → keine Zuordnung", bewerte('<p><a href="/products/herrenuhr">Uhr</a> und <a href="/products/sonnenbrille-retro">Brille</a>'
                                                               '</p><ul>\n<li>💰 CHF 19.90</li>\n</ul>', infos), ([], [], []))
    gleich("Beschreibungsabsatz dazwischen → keine", bewerte('<p><a href="/products/herrenuhr">Uhr</a></p><p>Schlicht und flach gebaut.</p>'
                                                            '<p>💰 CHF 19.90</p>', infos), ([], [], []))
    gleich("Satz mit Preis ≠ Preiszeile", bewerte('<p><a href="/products/herrenuhr">Uhr</a></p><ul>\n<li>Ein Etui kostet CHF 19.90</li>\n</ul>', infos), ([], [], []))
    gleich("Preiszeile mit eigenem Link → keine", bewerte('<p><a href="/products/herrenuhr">Uhr</a></p><ul>\n<li>💰 CHF 19.90 <a href="/collections/uhren">👉</a>'
                                                         '</li>\n</ul>', infos), ([], [], []))
    gleich("Produktabsatz mit Kollektionslink → keine", bewerte('<p><a href="/products/herrenuhr">Uhr</a> aus der <a href="/collections/uhren">Auswahl</a></p>'
                                                              '<ul>\n<li>💰 CHF 19.90</li>\n</ul>', infos), ([], [], []))
    gleich("«Preis:» zählt als Preiszeile", [x[3] for x in bewerte('<p><a href="/products/herrenuhr">Uhr</a></p><ul>\n<li><strong>Preis:</strong> CHF 39.90'
                                                                   '</li>\n</ul>', infos)[2]], ["herrenuhr 39.90 → 45.90"])

    # 17.12.2026 Seiten + Kollektionen: Kollektionskarten (echter Fall Diffuser-Ratgeber), Kollektionslink zwischen Produkt und Preis
    # (echter Fall Seite mini-tasche-crossbody-damen), «Spar 20 CHF» (Seite reise-packliste-1-woche), Schwelle neben Kollektion (Artikel
    # geschenke-unter-30-franken-2026), Nur-melden-Seiten, Kollektion schreibt nur descriptionHtml, FR mit frischem Digest
    K = lambda mn, n=5, pr=(): {"aktiv": n, "min": mn, "preise": set(pr)}
    diff = ('<h3>1. 🔥 Flame Diffuser</h3><p>Der TikTok-Liebling.</p><ul>\n<li>\n<strong>Vorteile:</strong> 7 Farben</li>\n<li>\n'
            '<strong>Preis:</strong> CHF 49.90</li>\n<li>👉 <a href="/collections/sub-aroma-diffuser">Hier ansehen</a>\n</li>\n</ul><h3>2. Weiter</h3>')
    gleich("Karte erkannt", [(f["art"], f.get("koll")) for f in finde(diff)], [("koll", "sub-aroma-diffuser")])
    gleich("Karte ≥ min ok (Diffuser: Kollektion ab 12.90)", bewerte(diff, {"koll:sub-aroma-diffuser": K(12.90)}), ([], [], []))
    a, g, ae = bewerte(diff, {"koll:sub-aroma-diffuser": K(54.90)})
    gleich("Karte < min → «ab min»", "<strong>Preis:</strong> ab CHF 54.90</li>" in anwenden(diff, ae), True)
    a, g, ae = bewerte(diff, {"koll:sub-aroma-diffuser": K(None, 0)})
    gleich("Kollektion ohne aktives Produkt → Grenzfall", (len(a), len(g), ae), (1, 1, []))
    a, g, ae = bewerte(diff, {"koll:sub-aroma-diffuser": K(149.90)})
    gleich("Karte: grosser Sprung → Grenzfall", (len(g), ae), (1, []))
    gleich("Karte ab-Preis ≥ min ok", bewerte('<div><div>Diffuser</div><div>ab CHF 19.90</div><a href="/collections/d">Ansehen</a></div>',
                                                {"koll:d": K(17.90)})[0], [])
    gleich("Karte div erkannt", [f.get("koll") for f in finde('<div><div>Diffuser</div><div>CHF 9.90</div><a href="/collections/d">Ansehen</a></div>')], ["d"])
    lang_txt = '<p>In unserer <a href="/collections/d">Auswahl</a> ' + "steht viel " * 15 + 'und manches kostet CHF 9.90 oder mehr.</p>'
    gleich("Fliesstext mit Kollektionslink: keine Karte", [f["art"] for f in finde(lang_txt)], ["ohne_link"])
    gleich("Zwei Kollektionen im Block: keine Karte", [f["art"] for f in finde('<h3>X</h3><ul><li>Preis: CHF 9.90</li><li><a href="/collections/a">A</a>'
                                                                              '</li><li><a href="/collections/b">B</a></li></ul>')], ["ohne_link"])
    schwelle = '<p>In unserer <a href="/collections/hype-jetzt">Trend-Kollektion</a> steht viel. Ab CHF 50 liefern wir gratis.</p>'
    gleich("Schwelle neben Kollektion ≠ Karte", [f.get("koll") for f in finde(schwelle)], [None])
    tasche = ('<p>Zwei Modelle: die <a href="/collections/sub-taschen">Urban-Umhängetasche</a> (ab CHF 31.50) und die '
              '<a href="/products/alltags-umhangetasche-selbst-gestalten">Alltags-Umhängetasche</a> (ab CHF 27.50).</p>')
    gleich("Kollektionslink vor dem Preis: Preis nicht dem Produkt danach", [(f["zahl"], f["handle"]) for f in finde(tasche)],
           [(31.50, None), (27.50, "alltags-umhangetasche-selbst-gestalten")])
    gleich("Kollektionslink zwischen Produkt und Preis", [f["handle"] for f in finde('<p>Die <a href="/products/x">X</a> und die '
                                                                                    '<a href="/collections/y">Y-Auswahl</a> ab CHF 12.90</p>')], [None])
    gleich("«Spar 20 CHF» ist kein Kartenpreis", [f["art"] for f in finde('<h2>🎁 Bundle-Tipp</h2><p>Spar 20 CHF mit unserem '
                                                                           '<a href="/collections/sub-reise">Travel-Set Premium</a></p>')], ["vergleich"])
    gleich("Nur-melden: Impressum", (nur_melden({"typ": "seite", "handle": "impressum"}), nur_melden({"typ": "artikel", "handle": "impressum"}),
                                     nur_melden({"typ": "seite", "handle": "faq"})), (True, False, False))
    ae1 = [(0, 1, "x", "d", "h", 1, 2, "preis")]
    z = zaehlen([({"typ": "seite", "handle": "impressum"}, {"body": ([1], [], ae1)}), ({"typ": "kollektion", "handle": "k"}, {"body": ([1], [], ae1)})])
    gleich("Seiten nur melden: Befund zählt, Änderung nicht", (z["n_abw"], z["n_aend"], z["je_typ"]), (2, 1, {"seite": 1, "kollektion": 1}))
    gleich("Cache frisch", cache_frisch({"zeit": 1000, "typen": ["artikel", "seite"]}, 1500, 1200, ("seite", "artikel")), True)
    gleich("Cache alt / andere Typen / Zukunft / aus", [cache_frisch({"zeit": 1000, "typen": ["artikel"]}, 2300, 1200, ("artikel",)),
                                                       cache_frisch({"zeit": 1000, "typen": ["artikel"]}, 1100, 1200, ("artikel", "seite")),
                                                       cache_frisch({"zeit": 9000, "typen": ["artikel"]}, 1100, 1200, ("artikel",)),
                                                       cache_frisch({"zeit": 1000, "typen": ["artikel"]}, 1100, 0, ("artikel",))], [False] * 4)
    gleich("FR-Feld wird mitgeprüft", [x[0] for x in felder_je_dok({"felder": {"body": "a"}, "fr": {"body_html": {"value": "b"}, "title": {"value": "t"}}})],
           ["body", "fr_body"])
    gleich("Varianten nur wo nötig", varianten_noetig({"a": {"min": 10, "max": 20, "vergleich": set()}, "b": {"min": 10, "max": 20, "vergleich": set()},
                                                       "c": {"min": 10, "max": 10, "vergleich": {15.0}}}, {"a": {10.0, 20.0}, "b": {15.0}, "c": {12.0}}), ["b", "c"])
    gesendet = []

    def fake(q, v=None):
        gesendet.append((q, v))
        if "collectionUpdate" in q:
            return {"collectionUpdate": {"collection": {"descriptionHtml": v["i"]["descriptionHtml"]}, "userErrors": []}}
        if "translatableResource(" in q:
            return {"translatableResource": {"translatableContent": [{"key": "body_html", "value": "neu", "digest": "frisch"}],
                                             "translations": [{"key": "body_html", "value": "<p>X CHF 9.90</p>", "outdated": True}]}}
        if "translationsRegister" in q:
            return {"translationsRegister": {"userErrors": [], "translations": []}}
        raise AssertionError(q)
    dk = {"typ": "kollektion", "id": "gid://shopify/Collection/1", "handle": "k", "felder": {"body": "<p>a</p>"}, "fr": {}}
    schreiben(fake, dk, {"body": "<p>b</p>"})
    gleich("Kollektion: nur id + descriptionHtml", (sorted(gesendet[-1][1]["i"]), "collectionUpdate" in gesendet[-1][0]), (["descriptionHtml", "id"], True))
    try:
        schreiben(fake, dk, {"body": "x", "summary": "y"})
        gleich("Kollektion: fremdes Feld abgelehnt", False, True)
    except AssertionError:
        gleich("Kollektion: fremdes Feld abgelehnt", True, True)
    global PAUSE
    PAUSE = 0
    gesendet.clear()
    je = {"body": ([], [], []), "fr_body": ([1], [], [(0, 1, "", "", "", 0, 0, "preis")])}
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        r1 = fr_schreiben(fake, dk, je, lambda h: [(h.find("9.90"), h.find("9.90") + 4, "8.90")], {})[0]
        reg = gesendet[-1][1]["t"][0]
        r2 = fr_schreiben(fake, dk, je, lambda h: [(0, 1, "x")], {"body_html": {"outdated": True}})
    gleich("FR: mit frischem Digest registriert", (r1, reg["translatableContentDigest"], reg["value"]), (1, "frisch", "<p>X CHF 8.90</p>"))
    gleich("FR: vorher outdated → nicht registriert", r2, (0, 1))

    # Mutationsprobe: jede Schutzregel wird einzeln ausgeschaltet → mindestens ein Kanarienvogel muss fallen
    if os.environ.get("RP_MUTATION") != "1" and not fehler:
        import subprocess
        import tempfile
        quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
        mutanten = [
            ("Versand-Wörter aus", 'VERSAND_W = re.compile(r"versand|', 'VERSAND_W = re.compile(r"xxversandxx|'),
            ("Vergleich aus", 'if _in_streich(html, p, a) or VERGL_W.search(kontext[-45:]):', 'if False:'),
            ("Summe aus", 'elif SUMME_W.search(kontext[-35:]):', 'elif False:'),
            ("nächster statt erster Link", 'f["handle"] = vorher[-1][2]', 'f["handle"] = vorher[0][2]'),
            ("Alt-Text-Schutz aus", 'if _in_tag(html, p):\n                continue', 'if False:\n                continue'),
            ("ab ignoriert", 'if f["ab"]:\n        if abs', 'if False:\n        if abs'),
            ("ab nicht eingefügt", 'return False, info["min"], "mehrere Variantenpreise → ab min", True', 'return False, info["min"], "mehrere Variantenpreise → ab min", False'),
            ("Überschrift aus", 'elif not links and tag in ("h2"', 'elif False and tag in ("h2"'),
            ("Klammerpreis aus", 'if vorher and len(_text(html[vorher[-1][1]:p])) <= 2:', 'if False:'),
            ("Entwurf korrigiert", 'if info.get("status") != "ACTIVE":', 'if False:'),
            ("Preis im Linktext aus", 'drin = [l for l in links if l[0] <= p < l[1]]', 'drin = []'),
            ("Karten-Trennung aus", 'DIV_RE = re.compile(r"<(/?)div', 'DIV_RE = re.compile(r"<(/?)xxdiv'),
            ("Stückpreis aus", 'if f["art"] == "preis" and STUECK_W.match(nach):', 'if False:'),
            ("Satzende aus", 'and not SATZENDE.search(zwischen)', 'and True'),
            ("Bindewort aus", 'and not BINDE_W.search(zwischen):', 'and True:'),
            ("Sprung-Schutz aus", 'if not (SPRUNG[0] <= faktor <= SPRUNG[1])', 'if False'),
            ("Stand-Datum aus", 'm = STAND_RE.match(html[f["ende"]:f["ende"] + 30])', 'm = None'),
            ("für bleibt stehen", 'm = re.search(r"(?:für|pour)', 'm = re.search(r"(?:xxfür|pour)'),
            ("Spannen-Prüfung aus", 'if info and not (abs(f["zahl"] - info["min"]) < 0.005', 'if False and not (abs(f["zahl"] - info["min"]) < 0.005'),
            ("Budgetstufe als Spanne", 'if mb and re.search(r"[.,]\\d{2}$", z):', 'if mb:'),
            ("verbraucht aus", 'and not verbraucht and', 'and'),
            ("Vergleichspreis-ok aus", 'if any(abs(z - p) < 0.005 for p in info["vergleich"]):', 'if False:'),
            ("Abstand aus", 'MAX_ABSTAND = 260', 'MAX_ABSTAND = 99999'),
            ("FR-Filter aus", 'nimm = [a for a in aend if (', 'nimm = [a for a in aend if True or ('),
            ("Absatzgrenze aus", 'BLOCK_RE = re.compile(r"<(/?)(p|li|tr|', 'BLOCK_RE = re.compile(r"<(/?)(xxp|'),
            ("Preiszeile aus", 'elif not links and tag in ("li", "p") and PREISZEILE.match(', 'elif False and PREISZEILE.match('),
            ("Preiszeile: jeder Satz", 'and PREISZEILE.match(PREIS_RE.sub(" ", _text(seg))) and not re.search(r"<a\\b", seg, re.I):',
             'and not re.search(r"<a\\b", seg, re.I):'),
            ("Preiszeile: Link in Zeile egal", 'and PREISZEILE.match(PREIS_RE.sub(" ", _text(seg))) and not re.search(r"<a\\b", seg, re.I):',
             'and PREISZEILE.match(PREIS_RE.sub(" ", _text(seg))):'),
            ("Preiszeile: Links dazwischen egal", 'while j >= 0 and not re.search(r"<a\\b", html[abs_liste[j][0]:abs_liste[j][1]], re.I) and',
             'while j >= 0 and'),
            ("Preiszeile: Absätze dazwischen", '(abs_liste[j][2] in ("li", "ul", "ol") or (abs_liste[j][2] == "(nach)"',
             '(abs_liste[j][2] in ("li", "ul", "ol", "p", "h2") or (abs_liste[j][2] == "(nach)"'),
            ("Preiszeile: 2 Produkte ok", 'if j >= 0 and abs_liste[j][2] == "p" and len({l[2] for l in links_je[j]}) == 1',
             'if j >= 0 and abs_liste[j][2] == "p" and len({l[2] for l in links_je[j]}) >= 1'),
            ("Karten-Zuordnung aus", 'k = _koll_zuordnung(html, abs_liste, links_je, kolls_je, idx, seg, tag, nach)', 'k = None'),
            ("Karte: min egal", 'if f["zahl"] >= kinfo["min"] - 0.005:', 'if True:'),
            ("Karte: leere Kollektion ok", 'if not kinfo.get("aktiv") or kinfo.get("min") is None:\n        return False', 'if False:\n        return False'),
            ("Karte: Länge egal", 'KOLL_KURZ = 140', 'KOLL_KURZ = 99999'),
            ("Karte: Schwelle danach egal", 'if links_je[idx] or VERSAND_W.search(nach[:30]):', 'if links_je[idx]:'),
            ("Karte: Sprung egal", 'if faktor < SPRUNG[0] or faktor > SPRUNG[1]:', 'if False:'),
            ("Karte: zwei Kollektionen ok", 'return ks.pop() if len(ks) == 1 else None', 'return ks.pop() if ks else None'),
            ("Kollektion zwischen egal", 'elif koll_vor:\n                    pass', 'elif False:\n                    pass'),
            ("«spar» kein Vergleich", '|\\bspar\\b|', '|'),
            ("Nur-melden aus", 'return d["typ"] == "seite" and d["handle"] in NUR_MELDEN_SEITEN', 'return False'),
            ("Kollektion schreibt Titel mit", '{"i": {"id": doc["id"], "descriptionHtml": neu["body"]}}', '{"i": {"id": doc["id"], "descriptionHtml": neu["body"], "title": "x"}}'),
            ("Kollektion: Feldprüfung aus", 'assert set(neu) == {"body"}', 'pass'),
            ("FR outdated egal", 'if (vorher_fr.get(key) or {}).get("outdated"):', 'if False:'),
            ("FR alter Digest", '"translatableContentDigest": c[key]["digest"]', '"translatableContentDigest": "alt"'),
            ("FR-Feld nicht geprüft", 'out.append(("fr_" + f, "fr", t["value"]))', 'pass'),
            ("Cache ohne Alter", 'and 0 <= jetzt - float(stand.get("zeit") or 0) <= max_s', ''),
            ("Cache ohne Typ-Prüfung", 'and sorted(stand.get("typen") or []) == sorted(typen)', ''),
            ("Varianten nie nachgeladen", '(infos[h]["min"] < z < infos[h]["max"] or infos[h]["vergleich"]) for z in textpreise[h])]', 'False for z in textpreise[h])]'),
            ("Preiszeile: Kollektion ok", 'and not re.search(r"/collections/(?![\\w\\-]+/products/)", html[abs_liste[j][0]:abs_liste[j][1]]):\n                        f["handle"] = links_je[j][0][2]',
             ':\n                        f["handle"] = links_je[j][0][2]'),
        ]
        ueberlebt = []
        with tempfile.TemporaryDirectory() as td:
            for name, alt, neu in mutanten:
                if alt not in quelle:
                    ueberlebt.append(name + " (Muster fehlt)")
                    continue
                pf = os.path.join(td, "m.py")
                open(pf, "w", encoding="utf-8").write(quelle.replace(alt, neu, 1))
                rc = subprocess.run([sys.executable, "-I", pf, "--selbsttest"], env=dict(os.environ, RP_MUTATION="1"),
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
