#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""psa_schuhe_wache.py — keine «Sicherheitsschuhe» ohne Prüfnorm (13.10.2026, Betreiber «4 entscheide du sauber»).

GEMESSEN 13.10. (Voll-Export + Admin-API): 134 aktive CJ-Schuhe, alle im Google-Kanal, nennen sich «Sicherheitsschuhe»,
«Schutzschuhe», «Sicherheitsstiefel», «Sicherheits-Sneaker» (230 Vorkommen in Titel, Text, SEO) — KEINER nennt eine Norm
(EN ISO 20345, S1/S3: 0 Treffer in den Schuhtexten), keiner hat ein Zertifikat. «Sicherheitsschuh» ist in der Schweiz und
der EU die Bezeichnung für persönliche Schutzausrüstung (PSA, Kategorie II; PSAV SR 930.115 / VO (EU) 2016/425, Norm
EN ISO 20345). Wer ihn ohne Konformität so anbietet, verspricht Schutz, den niemand geprüft hat — UWG-Risiko und, schlimmer,
ein Fuss auf der Baustelle.

ENTSCHEID (Variante A): Bezeichnung → «Arbeitsschuh/-stiefel/-Sneaker» (die Stahlkappe bleibt als Ausstattung genannt),
dazu ein Hinweis im Text: keine geprüfte PSA. Variante B (Zertifikate bei CJ) verworfen: dauert, und ohne geprüfte
Unterlagen bliebe die Bezeichnung trotzdem falsch.

REGEL: nur Schuhe (Typ oder Titel: schuh/stiefel/sneaker/boot), nur PSA-Bezeichnungen — «Arbeitsschuh», «Stahlkappe»,
«rutschfest» bleiben. Der Hinweis-Absatz trägt die Marke `data-psa-hinweis`; er nennt «Sicherheitsschuhe» bewusst und wird
beim Prüfen herausgeschnitten.

    python3 automation/psa_schuhe_wache.py --kanarien   # Ersetzungsregeln gegen Beispiele
    python3 automation/psa_schuhe_wache.py              # Trockenlauf: Liste der Änderungen
    SCHARF=1 python3 automation/psa_schuhe_wache.py     # schreiben (Altwerte ins Ledger), täglich im Aufseher
    LAUF=<lauf-id> python3 automation/psa_schuhe_wache.py --zurueck   # Rückweg aus dem Ledger
NACHTRAG 27.12.2026 — SCHUTZVERSPRECHEN: Bis heute wechselte dieses Skript nur die BEZEICHNUNG. GEMESSEN 27.12.: von 143 Schuhen mit dem Hinweis «keine
geprüfte PSA» versprachen 119 im selben Text Schutz («schützt zuverlässig vor elektrischen Gefahren», «vor Explosions- und Stichgefahr», «hält 200 J stand»,
«speziell für Schweisser, feuerfest»). Jetzt fallen Sätze und Punkte mit Schutzversprechen weg (versprechen_raus), Bauteile bleiben genannt («Stahlkappe»),
Titel (titel_sachlich) und Suchtext (seo_sachlich) ebenso. Verneinungen («nicht für Arbeiten an Strom») und Wetterschutz bleiben.
Quelle der Kandidaten: Voll-Export /tmp/export.jsonl (≤ 30 h) — die Titelsuche findet nur Wortanfänge — plus Live-Gegenprüfung.
"""
import fcntl
import datetime as dt
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

LEDGER = os.path.join(REPO, "dropship", "_psa_schuhe_ledger.jsonl")
EXPORT = os.environ.get("EXPORT", "/tmp/export.jsonl")
TEXTE = os.environ.get("TEXTE", "/tmp/versprechen_export.jsonl")   # Export mit Beschreibungen (versprechen-Wächter), freiwillig
SCHARF = os.environ.get("SCHARF") == "1"
MAX = int(os.environ.get("MAX", "400"))

SCHUH = re.compile(r"schuh|stiefel|sneaker|\bboots?\b|stiefelette", re.I)
# Reihenfolge: lange Formen zuerst. (Muster, Ersatz) — Ersatz behält die Grossschreibung des ersten Buchstabens.
ERSATZ = [
    (r"arbeits-?\s*(?:und|&|\+|/)\s*sicherheits-?schuh(e|en|s)?", r"Arbeitsschuh\1"),
    (r"arbeitssicherheits-?schuh(e|en|s)?", r"Arbeitsschuh\1"),
    (r"sicherheits-?arbeits(schuh|stiefel)(e|en|n|s)?", r"Arbeits\1\2"),
    (r"industrie-?schutzschuh(e|en|s)?", r"Industrie-Arbeitsschuh\1"),
    (r"arbeitsschutz-?schuh(e|en|s)?", r"Arbeitsschuh\1"),
    (r"sicherheits-?halbschuh(e|en|s)?", r"Arbeits-Halbschuh\1"),
    (r"sicherheits-?schuh(e|en|s)?", r"Arbeitsschuh\1"),
    (r"sicherheitschuh(e|en|s)?", r"Arbeitsschuh\1"),
    (r"sicherheits-?stiefel(n|s)?", r"Arbeitsstiefel\1"),
    (r"sicherheits-?sneakers?", r"Arbeits-Sneaker"),
    (r"sicherheits-?boots?", r"Arbeitsstiefel"),
    (r"schutzschuh(e|en|s)?", r"Arbeitsschuh\1"),
    (r"safety\s?shoes?", r"Arbeitsschuhe"),
    # «europäische Stahlkappe» klingt nach EU-Norm, ohne Beleg (GEMESSEN Trockenlauf 13.10.) → nur «Stahlkappe»
    (r"europäische(n|r|s)?\s+(?=stahl)", r""),
]
ERSATZ_RX = [(re.compile(m, re.I), e) for m, e in ERSATZ]
BEZEICHNUNG = re.compile(r"sicherheits-?\w*schuh|sicherheitschuh|sicherheits-?stiefel|sicherheits-?sneaker|sicherheits-?boot|"
                         r"schutzschuh|safety\s?shoe", re.I)
HINWEIS = ('<p data-psa-hinweis="1"><strong>Hinweis:</strong> Robuster Arbeitsschuh – keine geprüfte persönliche '
           'Schutzausrüstung (PSA) nach EN ISO 20345. Wo Sicherheitsschuhe vorgeschrieben sind, bitte zertifizierte '
           'Schuhe tragen.</p>')
# auch die umgeschriebene Fassung ohne Marke und der Satz «Es sind keine geprüften Sicherheitsschuhe …» sind ein Hinweis (27.12.: sonst würde daraus «keine geprüften Arbeitsschuhe»)
HINWEIS_RX = re.compile(r'<p data-psa-hinweis="1">.*?</p>|<p\b[^>]*>(?:(?!</p>).)*keine geprüfte persönliche Schutzausrüstung(?:(?!</p>).)*</p>|Es sind keine geprüften Sicherheitsschuhe[^.<]*\.', re.S)


def _gross(alt, neu):
    if not neu:
        return neu
    return neu[:1].upper() + neu[1:] if alt[:1].isupper() else neu[:1].lower() + neu[1:]


def ersetzen(text):
    """PSA-Bezeichnungen → Arbeitsschuh-Formen; Doppelungen («Arbeitsschuhe Arbeitsschuhe») zusammenziehen."""
    if not text:
        return text
    rest = HINWEIS_RX.split(text)   # Muster ohne Gruppen, sonst mischt split() sie ein
    hinweise = HINWEIS_RX.findall(text)
    neu_teile = []
    for teil in rest:
        for rx, e in ERSATZ_RX:
            teil = rx.sub(lambda m, e=e: _gross(m.group(0), m.expand(e)), teil)
        teil = re.sub(r"\b(Arbeits(?:schuh\w*|stiefel\w*))\s*(?:[,/&+]|und|oder)?\s*\1\b", r"\1", teil, flags=re.I)
        teil = re.sub(r"\b(Arbeitsschuh\w*)\s+(Arbeitsschuh\w*)\b", r"\1", teil, flags=re.I)
        neu_teile.append(teil)
    out = neu_teile[0]
    for h, t in zip(hinweise, neu_teile[1:]):
        out += h + t
    return out


# GEMESSEN Trockenlauf 13.10.: «Schutzschuhe für Fussverletzungen» ist ein Verbandsschuh (Medizin), kein Sicherheitsschuh —
# «Arbeitsschuh» wäre dort falsch. Medizinischer Zusammenhang = nicht anfassen.
# «Schutzschuhe für Senioren» = Seniorenschuh (Sturz/Rutsch), auch kein PSA-Schuh → ebenfalls nicht anfassen.
MEDIZIN = re.compile(r"verletzung|verband|orthop|gips|post-?op|diabet|wund|fraktur|vorfuss|entlastung|senior|ältere", re.I)


def ist_schuh(p):
    if MEDIZIN.search((p.get("title") or "") + " " + (p.get("productType") or "")):
        return False
    return bool(SCHUH.search(p.get("productType") or "") or SCHUH.search(p.get("title") or ""))


def braucht_hinweis(p):
    roh = HINWEIS_RX.sub("", p.get("descriptionHtml") or "")
    return ist_schuh(p) and (BEZEICHNUNG.search(p.get("title") or "") or BEZEICHNUNG.search(roh)
                              or re.search(r"stahlkappe|zehenschutzkappe|durchtritt", (p.get("title") or "") + roh, re.I))


# ---------------------------------------------------------------- Schutzversprechen (27.12.2026)
ARBEIT = re.compile(r"arbeits-?\s?(?:schuh|stiefel|halbschuh|sneaker|boot|clog|schutz)|arbeitschuh|stahlkapp|stahlzehe|schweisser|\bwelder", re.I)   # Titel
ARBEIT_TEXT = re.compile(r"stahlkapp|kunststoffkappe|zehenschutzkappe|durchtritt(?:schutz|sicher|fest|hemm)|eindringen spitzer|persönliche schutzausr", re.I)
# GEMESSEN Probelauf 27.12.: «Mädchen Sandalen mit Zehenschutz» (= vorn geschlossen) wäre zu «Arbeitsschuhe» geworden → nie anfassen
NICHT_ARBEIT = re.compile(r"sandale|slipper|pantolette|hausschuh|badeschuh|wasserschuh|schwimmschuh|kinder|mädchen|jungen|\bbaby|überzug|überschuh|gamasche|flip-?flop|ballerina|heels?\b|stiletto|keil", re.I)
VERSPRECHEN = re.compile(
    r"schütz|geschützt|(?<!spritz)(?<!knick)(?<!kratz)schutz(?!ausr|leder)|sicherheit|standhalt|\bhält\b[^.]{0,80}\bstand\b|widersteht|durchst[iaeo]\w*ch|durchst[ao]\w*[nsz]|durchtritt|durchdring|durchbohr|"
    r"durchschlag|quetsch|zerdrück|aufprall|anprall|zerschmett|schlagfest|stossfest|stossbelast|prallschutz|stich(?!nah)|isol|\b\d+ ?kv\b|\bnkv\b|antistat|anti.statisch|elektrostat|"
    r"feuerfest|feuersicher|explos|verletz|gefahr|gefährlich|\bkn\b|joule|\b\d{3,4} ?[jn]\b|pannensicher|pannenschutz|unfall|umknick|"
    r"anti[- ‑]?(?:smash|punct|punkt|punkt?ur|pierc|stab|stech|stich|stoss|schlag|quetsch|bruch|schnitt|durch)|verbrüh|hitzebeständig|"
    r"(?:für|wie) (?:elektriker|schweisser)|(?:berg|stahl)werk|\bminen?\b|schmelz|chemi(?:e|kali|sch)|elektrizität|europäische\w* standard|standard.stahlkappe|gb ?\d{3,}|"
    r"baustell|bergbau|baubranche|bauwesen|bauindustrie|\bbau\b|\bbau-|elektroschweiss|schweissindustrie|schweiss-|schweissarbeit|\bwelder|erdöl|maschinenbau|metallverarbeit|stahlindustrie|"
    r"industrie-?(?:umgebung|einsatz|bereich|anwend)|\bindustrien?\b|fabrik|säure|laugen|protection|sichere\w* (?:und \w+ )?(?:arbeits|schuh|leichtgewicht|begleiter)|sicher(?:es)? (?:arbeiten|unterwegs|bei der arbeit)", re.I)
HARMLOS = re.compile(r"stossdämpf|schock|schweiss(?:absorb|hemm|auf|ableit|transport)\w*|industrie-arbeitsschuh\w*|(?:vor|gegen) (?:regen|nässe|kälte|schmutz|wasser|wind|schnee|sonne|staub|feuchtigkeit)|schützt (?:vor )?(?:regen|kälte)", re.I)
EHRLICH = re.compile(r"\b(?:nicht|kein\w*)\b[^.]*(?:voraussetz|einsetz|geprüft|norm|automatisch|zertifi|antistat|beschrieben)|kläre vorher|zertifizierte schuhe", re.I)
SORGLOS = re.compile(r"sorglos shoppen|lieferung \d+[–-]\d+ werktage", re.I)
BAUTEIL = re.compile(r"\b(?:stahl|kunststoff|verbund|zehen|komposit)\w*kappe|kevlar|mikrofaser|pu-|gummi|eva|obermaterial|einlage|schaft|sohle|profil|material", re.I)
SAETZE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ«0-9])")


def verspricht(t):
    """Rein: verspricht dieser Satz/Punkt Schutz, den niemand geprüft hat?"""
    x = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t or "")).replace("‑", "-")
    if EHRLICH.search(x) or SORGLOS.search(x):
        return False
    return bool(VERSPRECHEN.search(HARMLOS.sub(" ", x)))


def _punkt(t):
    """Listenpunkt mit Versprechen → das Bauteil davor («Stahlkappe für Aufprallschutz» → «Stahlkappe») oder '' (weg)."""
    x = re.sub(r"\s+", " ", t).strip()
    x = re.sub(r",?\s*(?:öl-,?\s*)?säure-?,?\s*(?:und\s*)?laugen\w*\s*", " ", x, flags=re.I)
    kopf = re.split(r"\s+(?:für|zum|zur|gegen|als|schützt|bietet|mit|nach)\b|\s*[(:–]", re.sub(r"^(?:Funktion|Material|Zehenschutz)\s*:\s*", "", x))[0].strip(" ,;")
    kopf = re.sub(r"^(?:Schützende|Durchtrittsichere|Durchtritthemmende|Stichfeste|Durchstichfeste|Anti\S*)\s+", "", kopf)
    kopf = re.sub(r"^(?:Robuste|Integrierte|Runde|Rundes|Verstärkte)\s+", "", kopf)
    if kopf.lower() in ("sohle", "zehenkappe", "konstruktion", "material", "fluggewebe") or len(kopf) < 5:
        return ""
    return kopf[:1].upper() + kopf[1:] if BAUTEIL.search(kopf) and not verspricht(kopf) else ""


OHNE_KAPPE = re.compile(r"(?:ohne|keine?n?)\s+(?:\w+\s+)?(?:stahl|kunststoff|zehen)\w*kappen?", re.I)
MATERIAL = [("Rindsleder", r"rind(?:s|er)?-?leder|kuhleder"), ("Wildleder", r"wildleder|velours|suede|spaltleder"), ("Mikrofaserleder", r"mikrofaser-?leder|microfaser-?leder"), ("PU-Leder", r"pu-?leder"),
            ("Strickgewebe", r"strick|fly.?knit"), ("Textilgewebe", r"fluggewebe|flugnetz|flying.?(?:woven|weave|net|cloth)|fly-?wea?v\w*|fliegen\w* gewebe|fliegengewe\w*"), ("Mesh", r"\bmesh"), ("Mikrofaser", r"mi[kc]rofaser")]


def material(text):
    """Rein: das Obermaterial, wie der Text es nennt; ohne Nennung ''."""
    ober = " ".join(re.findall(r"[^.•]*obermaterial[^.•]*", text, re.I)) or text
    for name, rx in MATERIAL:
        if re.search(rx, ober, re.I):
            return name
    return ""


def _teile(roh):
    """Bauteile, die nur im gestrichenen Satz standen — als kurzer, sachlicher Satz."""
    aus = []
    roh = OHNE_KAPPE.sub(" ", roh)   # «ohne Stahlkappe» darf nie zu «mit Stahlkappe» werden
    if re.search(r"stahl(?:zehen)?kappe|zehenkappe aus stahl|stahlverstärkte zehen|zehenschutz aus stahl", roh, re.I):
        aus.append("Stahlkappe")
    elif re.search(r"(?:kunststoff|plastik|verbund|komposit)\S*\s?-?(?:zehen)?kappe|kappe aus kunststoff", roh, re.I):
        aus.append("Kunststoffkappe")
    return aus


def versprechen_raus(html, titel):
    """Rein: Sätze und Listenpunkte mit Schutzversprechen entfernen; Hinweis, Lieferzeile und alles andere bleiben Zeichen für Zeichen."""
    if not html:
        return html
    weg = []

    def absatz(m):
        saetze = SAETZE.split(m.group(2).strip())
        if "data-psa-hinweis" in m.group(1) or SORGLOS.search(m.group(2)) or not any(verspricht(x) for x in saetze):   # je Satz: ein ehrlicher Satz deckt den Nachbarn nicht
            return m.group(0)
        rest = [x for x in saetze if not verspricht(x)]
        weg.extend(x for x in saetze if verspricht(x))
        return f"{m.group(1)}{' '.join(rest)}</p>" if "".join(re.sub(r"<[^>]+>", "", x).strip() for x in rest) else ""

    def punkt(m):
        if not verspricht(m.group(2)) or SORGLOS.search(m.group(2)):
            return m.group(0)
        weg.append(m.group(2))
        k = _punkt(re.sub(r"<[^>]+>", "", m.group(2)))
        return f"{m.group(1)}{k}</li>" if k else ""
    neu = re.sub(r"(<p\b[^>]*>)((?:(?!</p>).)*)</p>", absatz, html, flags=re.S | re.I)
    neu = re.sub(r"(<li\b[^>]*>)((?:(?!</li>).)*)</li>", punkt, neu, flags=re.S | re.I)
    if neu == html:
        return html
    gesehen = set()

    def doppelt(m):   # zweimal «Stahlkappe» in derselben Liste
        k = re.sub(r"<[^>]+>|\s+", "", m.group(0)).lower()
        if k in gesehen:
            return ""
        gesehen.add(k)
        return m.group(0)
    neu = re.sub(r"<li\b[^>]*>(?:(?!</li>).)*</li>", doppelt, neu, flags=re.S | re.I)
    neu = re.sub(r"(?:<h[2-6][^>]*>(?:(?!</h[2-6]>).)*</h[2-6]>\s*)?<ul[^>]*>\s*</ul>\s*", "", neu, flags=re.S | re.I)
    sicht = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", HINWEIS_RX.sub("", neu)))
    kopf = re.sub(r"\s*·\s*Modell \d+$", "", titel).strip()
    satz = f"{kopf}, gedacht für " + ("Werkstatt, Lager und Alltag." if re.search(r"arbeits|arbeitschuh|worker", kopf, re.I) else "den Alltag.")
    fehlt = [b for b in _teile(" ".join(weg)) if b.lower() not in (sicht + " " + kopf).lower()]
    if fehlt:
        satz += f" Mit {fehlt[0]} im Zehenbereich."
    erster = re.search(r"<p\b[^>]*>", neu, re.I)
    erste_alt = re.search(r"<p\b[^>]*>((?:(?!</p>).)*)</p>", html, flags=re.S | re.I)
    if erste_alt and verspricht(SAETZE.split(erste_alt.group(1).strip())[0]):   # der Einstieg ist weg → sachlicher Einstieg
        if erster and "data-psa-hinweis" not in erster.group(0) and not SORGLOS.search(neu[erster.end():erster.end() + 200]):
            danach = neu[erster.end():].lstrip()
            if re.search(r"(?:schuhe|sneakers?|boots|stiefel)(?!\w)", kopf, re.I) and not re.match(r"\w+er\b", kopf):   # Mehrzahl: «Er ist …» → «Sie sind …»
                for a, b in (("Er ist ", "Sie sind "), ("Er bietet ", "Sie bieten "), ("Er hat ", "Sie haben ")):
                    danach = b + danach[len(a):] if danach.startswith(a) else danach
            neu = neu[:erster.end()] + satz + " " + danach
        else:
            neu = f"<p>{satz}</p>\n" + neu
    elif fehlt and erster:
        ende = neu.find("</p>", erster.end())
        neu = neu[:ende] + f" Mit {fehlt[0]} im Zehenbereich." + neu[ende:]
    return neu


def titel_sachlich(titel, text=""):
    """Rein: Schutzwörter aus dem Titel nehmen («Arbeitsschuhe mit Stahlkappe und Durchtrittschutz» → «Arbeitsschuhe mit Stahlkappe»)."""
    if titel in TITEL_HAND:
        return TITEL_HAND[titel]
    if not verspricht(titel):
        return titel
    art = re.search(r"arbeits-?(?:halb)?(?:schuhe?|stiefel|sneaker)|herrenschuhe|damenschuhe|schuhe?", titel, re.I)
    wort = "Arbeitsschuhe" if not art or re.fullmatch(r"schuhe?|herrenschuhe|damenschuhe", art.group(0), re.I) else art.group(0)[:1].upper() + art.group(0)[1:]
    vorn = " ".join(w for w in re.split(r"[\s,]+", titel[:art.start()] if art else "") if w and not verspricht(w) and re.match(r"(?:leicht|robust|hoh|atmungsaktiv|rutschfest|bequem|wasserdicht|gefüttert)\w*$", w, re.I))
    neu = (vorn + " " + wort).strip()
    stoff = material(text)
    if stoff:
        neu += f" aus {stoff}"
    roh = OHNE_KAPPE.sub(" ", titel + " " + text)
    if OHNE_KAPPE.search(titel):
        neu += " ohne Stahlkappe"
    elif re.search(r"stahl(?:zehen)?kappe", roh, re.I):
        neu += " mit Stahlkappe"
    elif re.search(r"(?:kunststoff|plastik|verbund)\w*-?\s?(?:zehen)?kappe", roh, re.I):
        neu += " mit Kunststoffkappe"
    for wer in ("Herren", "Damen"):
        if re.search(rf"\b{wer}", titel):
            neu += f" für {wer}"; break
    return neu[:1].upper() + neu[1:]


def seo_sachlich(p, titel, st, sd):
    """Rein: Suchtitel und -beschreibung ohne Schutzversprechen, sonst unverändert."""
    if st and verspricht(st):
        st = (titel if len(titel) <= 48 else titel[:48].rsplit(" ", 1)[0]) + " | LuxeStyle"
    if sd and verspricht(sd):
        opt = {o["name"].lower(): o["values"] for o in p.get("options") or []}
        gr = [v for k, vs in opt.items() if k.startswith(("grösse", "größe", "size", "groesse")) for v in vs if re.fullmatch(r"\d{2}(?:[.,]5)?", v)]
        fa = [v for k, vs in opt.items() if k.startswith(("farbe", "color")) for v in vs if not verspricht(v)]
        teile = [titel + "."]
        if len(gr) > 1:
            zahl = lambda v: float(v.replace(",", "."))   # «49,5»
            teile.append(f"Grössen {min(gr, key=zahl)}–{max(gr, key=zahl)}" + (f", {len(fa)} Farben." if len(fa) > 1 else "."))
        elif len(fa) > 1:
            teile.append(f"{len(fa)} Farben zur Wahl.")
        teile.append("Lieferung 10–20 Werktage, 30 Tage Rückgabe, TWINT oder Rechnung.")
        sd = " ".join(teile)
    return st, sd


TITEL_HAND = {   # nur Angaben aus dem jeweiligen Text (27.12.2026), wo die Regel einen kahlen Titel ergäbe
    "Stahlkappe Kampfstiefel": "Kampfstiefel mit Stahlkappe", "Sichere Leichtgewicht-Schuhe": "Leichte Arbeitsschuhe mit Stahlkappe und TPU-Sohle", "Sicherer Arbeitsschuh mit Stahlkappe": "Arbeitsschuh mit Stahlkappe, wasserdicht",
    "Antischlauch Schuhe mit atmungsaktiver Isolierung": "Atmungsaktive Arbeitsschuhe", "Arbeitsschuhe mit durchtrittsicherer Sohle": "Leichte Arbeitsschuhe in Schwarz-Rot und Schwarz-Gelb",
    "Arbeitsschuh mit Zehenschutz und Strick-Obermaterial": "Arbeitsschuh mit Textil-Obermaterial und Schnürung", "Unzerstörbare schlagfeste Arbeitsschuhe": "Arbeitsschuhe im Camouflage-Look",
    "Arbeitsschuhe mit Schutzkappe und durchtrittsicherer Sohle": "Arbeitsschuhe mit Kunststoffkappe und EVA-Sohle", "Arbeitsschuh mit Zehenschutz und Durchtrittschutz": "Arbeitsschuh mit Innenfutter aus Schweinsleder",
    "Arbeitsschuhe mit Stich- und Aufprallschutz": "Hohe Arbeitsschuhe in Braun für Herren", "Leichte Arbeitsschuhe mit Durchtrittschutz": "Leichte Arbeitsschuhe aus Leder, auch mit Baumwollfutter",
    "Leichte Arbeitsschuhe mit Stichschutz": "Leichte Arbeitsschuhe aus Leder in Orange, Grau und Bunt", "Leichte Arbeitsschuhe mit Zehenschutz": "Leichte Arbeitsschuhe aus Leder in Schwarz, Grau und Khaki",
    "Arbeitsschuhe gegen Stoss und Stich": "Arbeitsschuhe mit Stahlkappe, niedrig oder mit hohem Schaft", "Attack Shield Anti-Stich Arbeitsschuhe": "Leichte Arbeitsschuhe aus Leder mit Stahlkappe",
    "Herren-Arbeitsschuhe mit Schutzkappe und durchtrittsicherer Sohle": "Herren-Arbeitsschuhe mit Stahlkappe und Drehverschluss", "Sicherer Arbeitsschuh mit Stahlkappe und atmungsaktivem Leder": "Arbeitsschuh aus Schweinsleder mit Stahlkappe",
    "Hohe Arbeitsstiefel mit Schutzkappe": "Hohe Arbeitsstiefel aus Leder und Mesh", "Arbeitsstiefel mit Verbundschutzkappe": "Arbeitsstiefel aus Leder und Mesh, Kappe ohne Metall",
    "Antistatischer Arbeitsschuh mit Strick-Obermaterial": "Arbeitsschuh mit Strick-Obermaterial", "Fly Knit Leichte Sportschuhe für Kinder": "Leichte Strick-Sportschuhe für Kinder",
    "Robuste Herrenschuhe – Zehenschutz & Rutschfest": "Robuste Herrenschuhe mit Kunststoffkappe, rutschfest"}
# «Flyknit» ist eine Marke (Nike); CJ nennt so jedes Strickgewebe. GEMESSEN 27.12.: 107 Schuhtexte. Reihenfolge: lange Formen zuerst.
FLYKNIT = [(re.compile(r"Fly[- ‑]?knit(?:ting)?[-‑ ](?=Obermaterial|Oberfläche|Mesh|Membran|Design|Stoff)", re.I), "Strick-"), (re.compile(r"Fly[- ‑]?knit(?:ting)?[-‑ ]?Gewebe", re.I), "Strickgewebe"),
           (re.compile(r"\bFly[- ‑]?knit(?:ting)?\b", re.I), "Strickgewebe"), (re.compile(r"Fila[-‑ ]Fussbett[-‑ ]", re.I), "")]


def ohne_marke(t):
    for rx, e in FLYKNIT:
        t = rx.sub(e, t) if t else t
    return t


def titel_frei(neu, belegt):
    """Rein: ist der neue Titel schon vergeben, «· Modell N» mit der nächsten freien Nummer (so heissen Zwillinge im Shop schon)."""
    if neu.lower() not in belegt:
        return neu
    n = 2
    while f"{neu} · modell {n}".lower() in belegt:
        n += 1
    return f"{neu} · Modell {n}"


def plan(p, belegt=()):
    """→ dict mit den neuen Feldern (nur geänderte) oder None. belegt = vergebene Titel (klein geschrieben)."""
    if not ist_schuh(p):
        return None
    neu = {}
    roh = re.sub(r"<[^>]+>", " ", HINWEIS_RX.sub("", p.get("descriptionHtml") or ""))
    arbeit = bool((ARBEIT.search(p["title"]) or ARBEIT_TEXT.search(roh)) and not NICHT_ARBEIT.search(p["title"]))
    t = ohne_marke(ersetzen(TITEL_HAND.get(p["title"], p["title"])))
    if arbeit:
        t = titel_sachlich(t, roh)
        t = titel_frei(t, belegt) if t != p["title"] else t
    if t != p["title"]:
        neu["title"] = t
    d = p.get("descriptionHtml") or ""
    d2 = ohne_marke(ersetzen(d))
    sauber = versprechen_raus(d2, t) if arbeit else d2
    if not HINWEIS_RX.search(d2) and (BEZEICHNUNG.search(p["title"] + d) or (arbeit and (sauber != d2 or braucht_hinweis(p)))) and not NICHT_ARBEIT.search(p["title"]):
        sauber = sauber.rstrip() + "\n" + HINWEIS   # wer Schutz versprach oder eine Kappe hat, bekommt den Hinweis; Stilettos «mit Durchtritt 7 cm» nicht
    d2 = sauber
    if d2 != d:
        neu["descriptionHtml"] = d2
    st, sd = (p.get("seo") or {}).get("title"), (p.get("seo") or {}).get("description")
    st2, sd2 = ohne_marke(ersetzen(st)), ohne_marke(ersetzen(sd))
    if arbeit:
        st2, sd2 = seo_sachlich(p, t, st2, sd2)
    if (st2, sd2) != (st, sd):
        neu["seo"] = {"title": st2, "description": sd2}
    return neu or None


TEXTFAELLE = [   # (Titel, HTML, muss drin sein, darf nicht drin sein)
    ("Leichte Arbeitsschuhe mit Stahlkappe", "<p>Sie sind mit einer 6KV-Isolation ausgestattet und schützen zuverlässig vor elektrischen Gefahren. Das Obermaterial ist Mesh.</p><ul><li>Stahlkappe für Aufprallschutz</li><li>Gummisohle</li></ul>",
     ["Das Obermaterial ist Mesh.", "<li>Stahlkappe</li>", "<li>Gummisohle</li>", "gedacht für Werkstatt"], ["6KV", "schützen", "Aufprall"]),
    ("Arbeitsschuhe für Herren", "<p>Eine Kappe aus Kunststoff schützt die Zehen. Als Schutz bei Arbeiten an Strom solltest du sie nicht einsetzen.</p>", ["nicht einsetzen", "Mit Kunststoffkappe im Zehenbereich."], ["schützt die Zehen"]),
    ("Arbeitsschuhe mit Stahlkappe", "<p>Schuh aus Leder. Er schützt vor Regen und Kälte.</p>", ["Er schützt vor Regen und Kälte."], ["gedacht für"]),
    ("Arbeitsschuhe mit Stahlkappe", "<p>Mesh leitet Wärme ab. Rutschfeste Sohle für sicheren Halt.</p><ul><li>Schweissabsorbierend und bequem</li><li>EVA-Sohle für Stossdämpfung</li></ul>",
     ["Rutschfeste Sohle für sicheren Halt.", "Schweissabsorbierend und bequem", "EVA-Sohle für Stossdämpfung"], ["gedacht für"]),
    ("Leichte Arbeitsschuhe mit Stahlkappe", "<h4>Vorteile</h4><ul><li>Schutz vor Durchstichen</li></ul><p>Ideal für Baustelle und Bergbau.</p><p>🛡️ Sorglos shoppen: Lieferung 10–20 Werktage</p>", ["Sorglos shoppen"], ["Vorteile", "<ul>", "Baustelle", "Durchstich"]),
    ("Arbeitsschuhe mit Stahlkappe", "<ul><li>Rutschfeste, öl-, säure- und laugenbeständige Gummisohle</li></ul>", ["Rutschfeste Gummisohle"], ["säure"]),
]
TITELFAELLE = [("Arbeitsschuhe mit Stahlkappe und Durchtrittschutz", "", "Arbeitsschuhe mit Stahlkappe"), ("Feuerfeste Schweisser-Arbeitsschuhe", "mit Stahlkappe", "Arbeitsschuhe mit Stahlkappe"),
               ("Leichte Herren-Arbeitsschuhe mit Stoss- und Stichschutz", "", "Leichte Arbeitsschuhe für Herren"), ("Rutschfeste Arbeitsschuhe", "schützt", "Rutschfeste Arbeitsschuhe"),
               ("Hohe Arbeitsstiefel mit Stichschutz", "Kappe aus Kunststoff, Kunststoffkappe", "Hohe Arbeitsstiefel mit Kunststoffkappe"),
               ("Isolierende Arbeits-Sneaker ohne Stahlkappe", "Das Obermaterial ist PU-Leder, eine Stahlkappe fehlt", "Arbeits-Sneaker aus PU-Leder ohne Stahlkappe"),
               ("Arbeitsschuhe mit Stichschutz", "Sohle aus Gummi. Das Obermaterial besteht aus Wildleder. Futter aus Mesh. Mit Stahlkappe.", "Arbeitsschuhe aus Wildleder mit Stahlkappe")]

KANARIEN = [
    # (Typ, Titel, erwarteter Titel; None = nicht anfassen)
    ("Herrenschuhe", "Leichte Sicherheitsschuhe mit Stahlkappe", "Leichte Arbeitsschuhe mit Stahlkappe"),
    ("Schuhe", "Sicherheits-Schuhe mit Stahlkappe", "Arbeitsschuhe mit Stahlkappe"),
    ("Sportschuhe", "Sicherheitschuhe mit Stahlkappe", "Arbeitsschuhe mit Stahlkappe"),
    ("Herrenschuhe", "Militär-Sicherheitsstiefel mit Stahlkappe", "Militär-Arbeitsstiefel mit Stahlkappe"),
    ("Sportschuhe", "Leichte Sicherheits-Sneaker mit Stahlkappe", "Leichte Arbeits-Sneaker mit Stahlkappe"),
    ("Sportschuhe", "Leichte Industrieschutzschuhe", "Leichte Industrie-Arbeitsschuhe"),
    ("Herrenschuhe", "Deo-Zehenkappe leichter Schutzschuh", "Deo-Zehenkappe leichter Arbeitsschuh"),
    ("Herrenschuhe", "Arbeitsschuhe Sicherheitsschuhe Herren", "Arbeitsschuhe Herren"),
    ("Herrenschuhe", "Arbeits- und Sicherheitsschuhe für Herren", "Arbeitsschuhe für Herren"),
    ("Sportschuhe", "Stahlkappe Arbeitsschuhe", None),
    ("Herrenschuhe", "Herren Arbeitsstiefel", None),
    ("Gaming-Zubehör", "S1 Mini Wireless Bygoad mit Maus-Tastatur", None),
    ("Herrenschuhe", "Viersaisonale Arbeitssicherheitsschuhe für Herren", "Viersaisonale Arbeitsschuhe für Herren"),
    ("Herrenschuhe", "Arbeits- & Sicherheitsschuhe mit Stahlkappe", "Arbeitsschuhe mit Stahlkappe"),
    ("Herrenschuhe", "Schutzschuhe für Fussverletzungen", None),
    ("Herrenschuhe", "Schutzschuhe für Senioren", None),
    ("Sportschuhe", "Atmungsaktive Sicherheits-Halbschuhe mit Stahlkappe", "Atmungsaktive Arbeits-Halbschuhe mit Stahlkappe"),
    ("Haushalt", "Kantenschutz für Möbel · 8 Stück", None),
    ("Herrenschuhe", "Arbeitsschuhe mit europäischer Stahlkappe", "Arbeitsschuhe mit Stahlkappe"),
    ("Herrenschuhe", "Leichte Sicherheits-Arbeitsschuhe für Herren", "Leichte Arbeitsschuhe für Herren"),
    ("Uhren", "Sicherheits-Armbanduhr mit SOS", None),
]


def kanarien():
    fehler = []
    for typ, titel, soll in KANARIEN:
        p = {"title": titel, "productType": typ, "descriptionHtml": "", "seo": {"title": None, "description": None}}
        pl = plan(p)
        ist = (pl or {}).get("title")
        if ist != soll:
            fehler.append((titel, soll, ist))
    # Hinweis: genau einmal, Prüfung schneidet ihn heraus
    p = {"title": "Leichte Sicherheitsschuhe", "productType": "Schuhe", "descriptionHtml": "<p>Diese Sicherheitsschuhe …</p>",
         "seo": {"title": "Sicherheitsschuhe | LuxeStyle", "description": None}}
    pl = plan(p)
    d = pl["descriptionHtml"]
    if d.count('data-psa-hinweis="1"') != 1 or "Diese Arbeitsschuhe" not in d or pl["seo"]["title"] != "Arbeitsschuhe | LuxeStyle":
        fehler.append(("Hinweis/SEO", "1 Hinweis + Arbeitsschuhe", d[:120]))
    p2 = {"title": "Leichte Arbeitsschuhe", "productType": "Schuhe", "descriptionHtml": d, "seo": {"title": None, "description": None}}
    if plan(p2) is not None:
        fehler.append(("zweiter Lauf", "keine Änderung", plan(p2)))
    for titel, h, drin, weg in TEXTFAELLE:
        x = versprechen_raus(h, titel)
        f = [d for d in drin if d not in x] + ["!" + w for w in weg if w in x]
        if f:
            fehler.append((titel + " / Text", f, x[:260]))
        elif versprechen_raus(x, titel) != x:
            fehler.append((titel + " / Text", "zweiter Lauf ohne Änderung", versprechen_raus(x, titel)[:200]))
    for titel, text, soll in TITELFAELLE:
        if titel_sachlich(titel, text) != soll:
            fehler.append((titel, soll, titel_sachlich(titel, text)))
    for t in ("Mädchen Sandalen mit Zehenschutz", "Kinder-Sandalen mit Punkten und Zehenschutz", "Camouflage Schuhüberzug Schlangenstichschutz", "Herren Sandalen mit Zehenschutz"):
        if plan({"title": t, "productType": "Schuhe", "descriptionHtml": "<p>Vorne geschlossen, das schützt die Zehen.</p>", "seo": {"title": t, "description": None}}):
            fehler.append((t, "nicht anfassen", "geändert"))
    st = plan({"title": "Schwarze Stilettosandalen", "productType": "Schuhe", "descriptionHtml": "<p>Mittlerer Durchtritt von 7–11 cm.</p>", "seo": {}})
    if st:
        fehler.append(("Stiletto", "nicht anfassen", str(st)[:80]))
    if ohne_marke("Obermaterial aus Fly-knit Mesh, Flyknit-Gewebe und Flyknit") != "Obermaterial aus Strick-Mesh, Strickgewebe und Strickgewebe":
        fehler.append(("Marke Flyknit", "Strick…", ohne_marke("Obermaterial aus Fly-knit Mesh, Flyknit-Gewebe und Flyknit")))
    for t, a, soll in [("Hohe Arbeitsschuhe in Braun", "Arbeitsschuhe mit Stich- und Aufprallschutz – Bild 2 | LuxeStyle", "Hohe Arbeitsschuhe in Braun – Bild 2 | LuxeStyle"),
                       ("Leichte Arbeitsschuhe für Herren", "Leichte Sicherheitsschuhe für Herren", "Leichte Arbeitsschuhe für Herren"), ("Mädchen Sandalen mit Zehenschutz", "Mädchen Sandalen mit Zehenschutz – Bild 1", None),
                       ("Strick-Sneaker", "Flyknit Sneaker – Bild 3 | LuxeStyle", "Strickgewebe Sneaker – Bild 3 | LuxeStyle"), ("Arbeitsschuhe mit Stahlkappe", "Arbeitsschuhe mit Stahlkappe – Bild 1 | LuxeStyle", None)]:
        if alt_neu(t, a) != soll:
            fehler.append((a, soll, alt_neu(t, a)))
    e = "<p>Halbhohe Schuhe. Es sind keine geprüften Sicherheitsschuhe nach EN ISO 20345.</p>"
    if ersetzen(e) != e or plan({"title": "Halbhohe Herren-Schnürschuhe", "productType": "Schuhe", "descriptionHtml": e, "seo": {}}):
        fehler.append(("ehrlicher Satz", "unverändert", ersetzen(e)))
    if "Mit Stahlkappe" in versprechen_raus("<p>Für Umgebungen mit Verbrühungsschutz, jedoch keine Stahlkappe nötig. Aus Leder.</p>", "Arbeits-Sneaker ohne Stahlkappe"):
        fehler.append(("ohne Stahlkappe", "kein «Mit Stahlkappe»", ""))
    if titel_frei("Arbeitsschuhe", {"arbeitsschuhe", "arbeitsschuhe · modell 2"}) != "Arbeitsschuhe · Modell 3":
        fehler.append(("Modellnummer", "· Modell 3", titel_frei("Arbeitsschuhe", {"arbeitsschuhe", "arbeitsschuhe · modell 2"})))
    return len(KANARIEN) + 2 + len(TEXTFAELLE) + len(TITELFAELLE) + 14, fehler


def gql(q, v=None):
    from kaufwille_zeile import gql as g
    return g(q, v)


Q = """query($ids:[ID!]!){nodes(ids:$ids){... on Product{id handle title productType status descriptionHtml
  options{name values} seo{title description}}}}"""


def kandidaten():
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 30 * 3600:
        raise SystemExit(f"⚠️ PSA-SCHUHE: Export fehlt/zu alt ({EXPORT}) — nichts geprüft")
    ids, belegt = [], set()
    for z in open(EXPORT, encoding="utf-8"):
        try:
            x = json.loads(z)
        except Exception:
            continue
        if x.get("status") == "ACTIVE" and x.get("title"):
            belegt.add(x["title"].lower())
        if x.get("status") == "ACTIVE" and (BEZEICHNUNG.search(x.get("title") or "")
                                            or (SCHUH.search((x.get("title") or "") + " " + (x.get("productType") or ""))
                                                and (ARBEIT.search(x.get("title") or "") or verspricht(x.get("title") or "")))):
            ids.append(x["id"])
    if os.path.exists(TEXTE) and time.time() - os.path.getmtime(TEXTE) < 30 * 3600:   # Schutz- und Markenwörter, die nur im Text stehen
        da = set(ids)
        for z in open(TEXTE, encoding="utf-8"):
            if not re.search(r"stahlkapp|durchtritt|fly.?knit|zehenschutz|Schutzausr", z, re.I):
                continue
            x = json.loads(z)
            if x.get("id") not in da and SCHUH.search((x.get("title") or "") + " " + (x.get("productType") or "")):
                ids.append(x["id"])
    out = []
    for i in range(0, len(ids), 25):
        out += [n for n in gql(Q, {"ids": ids[i:i + 25]})["nodes"] if n and n["status"] == "ACTIVE"]
    return out, belegt


def schreiben(p, neu, lauf):
    eingabe = {"id": p["id"]}
    if "title" in neu:
        eingabe["title"] = neu["title"]
    if "descriptionHtml" in neu:
        eingabe["descriptionHtml"] = neu["descriptionHtml"]
    if "seo" in neu:
        eingabe["seo"] = neu["seo"]
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps({"lauf": lauf, "zeit": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "id": p["id"],
                            "handle": p["handle"], "alt": {"title": p["title"], "descriptionHtml": p["descriptionHtml"],
                                                           "seo": p["seo"]}, "neu": list(neu)}, ensure_ascii=False) + "\n")
    r = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{title descriptionHtml seo{title description}} "
            "userErrors{field message}}}", {"p": eingabe})["productUpdate"]
    if r["userErrors"]:
        return f"abgelehnt {r['userErrors']}"
    pr = r["product"]
    if "title" in neu and pr["title"] != neu["title"]:
        return "Titel nicht zurückgelesen"
    if "descriptionHtml" in neu and any(verspricht(x) for m in re.finditer(r"<(p|li)\b[^>]*>((?:(?!</\1>).)*)</\1>", HINWEIS_RX.sub("", pr["descriptionHtml"] or ""), re.S | re.I) for x in SAETZE.split(m.group(2))) and ARBEIT.search(pr["title"]) and not NICHT_ARBEIT.search(pr["title"]):
        return "Schutzversprechen noch da"
    if BEZEICHNUNG.search(pr["title"]) or BEZEICHNUNG.search(HINWEIS_RX.sub("", pr["descriptionHtml"] or "")):
        return "Bezeichnung noch da"
    return ""


QA = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title media(first:40){nodes{id alt}}}}}"
MA = "mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id alt} userErrors{field message}}}"


def alt_neu(titel, alt):
    """Rein: neuer Bildtext oder None. GEMESSEN 27.12.: 736 Bildtexte an 77 Schuhen trugen nach der Text-Berichtigung noch «Stich- und Aufprallschutz – Bild 1»."""
    if not alt:
        return None
    arbeit = ARBEIT.search(titel) and not NICHT_ARBEIT.search(titel)
    if BEZEICHNUNG.search(alt) or (arbeit and verspricht(alt)):
        m = re.search(r"(?:\s[–-]\s(?:Bild|Ansicht)\s?\d+)?(?:\s\|\s*LuxeStyle(?: CH)?)?$", alt)
        neu = titel + (m.group(0) if m else "")
        return neu if neu != alt else None   # Titel trägt das Wort selbst («Schutzschuhe für Senioren»): hier nichts zu gewinnen
    neu = ohne_marke(alt)
    return neu if neu != alt else None


def alt_lauf(ids, lauf):
    """Bildtexte nachziehen: 25 je Aufruf, alte Fassung vorher ins Ledger, danach zurücklesen."""
    faellig = []
    for i in range(0, len(ids), 20):
        for n in gql(QA, {"i": ids[i:i + 20]})["nodes"]:
            for m in ((n or {}).get("media") or {}).get("nodes") or []:
                neu = alt_neu(n["title"], m.get("alt"))
                if neu:
                    faellig.append((m["id"], m["alt"], neu, n["id"]))
    ok = 0
    for i in range(0, len(faellig) if SCHARF else 0, 25):
        teil = faellig[i:i + 25]
        with open(LEDGER, "a", encoding="utf-8") as f:
            for mid, alt, neu, pid in teil:
                f.write(json.dumps({"lauf": lauf, "id": pid, "medium": mid, "alt_text": alt}, ensure_ascii=False) + "\n")
        r = gql(MA, {"f": [{"id": mid, "alt": neu} for mid, _, neu, _ in teil]})["fileUpdate"]
        if r["userErrors"]:
            print(f"    ⚠️ Bildtexte abgelehnt: {str(r['userErrors'])[:200]}")
        soll = {mid: neu for mid, _, neu, _ in teil}
        ok += sum(1 for x in r["files"] or [] if soll.get(x["id"]) == x["alt"])
    print(f"PSA-SCHUHE BILDTEXTE: {len(faellig)} fällig · geschrieben {ok}")
    return len(faellig) - ok if SCHARF else 0


def zurueck(lauf):
    n = 0
    for z in open(LEDGER, encoding="utf-8"):
        e = json.loads(z)
        if e["lauf"] != lauf:
            continue
        if "medium" in e:
            n += not gql(MA, {"f": [{"id": e["medium"], "alt": e["alt_text"]}]})["fileUpdate"]["userErrors"]
            continue
        a = e["alt"]
        r = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}",
                {"p": {"id": e["id"], "title": a["title"], "descriptionHtml": a["descriptionHtml"], "seo": a["seo"]}})
        n += not r["productUpdate"]["userErrors"]
    print(f"ZURÜCK {lauf}: {n} Produkte wiederhergestellt")


def schloss_nehmen(fh, warte=1500):
    for _ in range(max(1, warte // 5)):
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            time.sleep(5)
    return False


def main():
    n, f = kanarien()
    for t, s, i in f:
        print(f"  ✗ «{t}» soll {s!r} ist {i!r}")
    if "--kanarien" in sys.argv:
        print(f"KANARIEN: {n - len(f)}/{n}")
        return 1 if f else 0
    if f:
        print(f"⚠️ PSA-SCHUHE: Kanarien {len(f)} rot — nichts geschrieben")
        return 1
    if "--zurueck" in sys.argv:
        zurueck(os.environ["LAUF"])
        return 0
    lauf = dt.datetime.utcnow().strftime("%Y-%m-%dT%H%MZ")
    ps, belegt = kandidaten()
    plaene = []
    for p in ps:
        pl = plan(p, belegt)
        if pl:
            plaene.append((p, pl))
            belegt.add(pl.get("title", "").lower())   # zwei neue Titel dürfen sich nicht treffen
    print(f"Kandidaten {len(ps)} · zu ändern {len(plaene)}{' (SCHARF, Lauf ' + lauf + ')' if SCHARF else ' (Trockenlauf)'}")
    ok = fehler = 0
    schloss = open("/tmp/lock_produkttext.lock", "w")   # EIN Schloss für alle Schreiber auf descriptionHtml; bis 27.12. fehlte es hier
    if SCHARF and plaene and not schloss_nehmen(schloss):
        print("⚠️ PSA-SCHUHE: Text-Schloss 25 min belegt — nichts geschrieben, nächster Lauf")
        return 1
    for p, pl in plaene[:MAX]:
        if SCHARF:   # direkt vor dem Schreiben frisch lesen: ein anderer Wächter kann den Text seit dem Einlesen geändert haben
            frisch = (gql(Q, {"ids": [p["id"]]})["nodes"] or [None])[0]
            if not frisch or frisch["status"] != "ACTIVE":
                continue
            if any(frisch[k] != p[k] for k in ("title", "descriptionHtml", "seo")):
                p, pl = frisch, plan(frisch, belegt - {pl.get("title", "").lower()})
                if not pl:
                    continue
        print(f"  {p['handle'][:44]:44} | {p['title'][:52]:52} → {pl.get('title', '=')[:52]} | {','.join(pl)}")
        if SCHARF:
            e = schreiben(p, pl, lauf)
            if e:
                fehler += 1
                print(f"    ⚠️ {e}")
            else:
                ok += 1
    fehler += alt_lauf([p["id"] for p in ps], lauf)
    rest = sum(1 for p in ps if BEZEICHNUNG.search(p["title"]) and ist_schuh(p)) - (ok if SCHARF else 0)
    print(f"PSA-SCHUHE: {len(plaene)} zu ändern · geschrieben {ok} · Fehler {fehler}" + (f" · Lauf {lauf}" if SCHARF else "")
          + (f" · Titel mit Bezeichnung offen {max(0, rest)}" if SCHARF else ""))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
