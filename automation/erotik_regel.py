#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""erotik_regel.py — Erotik-Ware nach Titel/Typ (21.12.2026, dropship/EROTIK-TOR-2112.md).

ANLASS (Messung 21.12.2026, Voll-Export 101'813 Produkte): 13 AKTIVE Erotik-Artikel im Shop (Bondage-Timer, Bondage-Harness,
Penispumpe, Potenzöle, Latex-Fetischhauben, Armbinder, Hentai-Sticker …), dazu 38 Entwürfe. Kein CJ-Importer hatte ein Anlege-Tor
gegen die Klasse; jede Welle (07.07., 02.08., 22./23.09.) wurde von Hand gedraftet, ein Tor kam nie dazu.

HAUSREGEL: Der Shop verkauft KEINE Erotik-Ware (Sexspielzeug, Fetisch-/Bondage-Ausrüstung, Erotik-Kostüme, Gleitmittel/Kondome,
explizit sexuelle Aufdrucke). Dessous, Reizwäsche, «sexy» Kleider, Fasnachtskostüme sind Mode bzw. GRENZFALL und NIE ein Treffer.
Im Zweifel GRENZFALL statt Entwurf.

EINE Regel: data/erotik_regel.json, Kanarien data/erotik_kanarien.json. JS-Zwilling für die Importer: automation/erotik_regel.mjs;
Gleichlauf py=js über den ganzen Titel-Korpus: automation/erotik_gleichlauf_test.mjs.

WARUM EIN EIGENES MODUL (nicht google_sperrliste.py wie ist_rauchzubehoer): google_sperrliste ist die Sperrliste des GOOGLE-KANALS
(«Nichts hier draften oder löschen»), jeder Google-Publizierer importiert sie. Erotik ist eine Klasse für den GANZEN Shop (Entwurf),
also eine andere Folge; ihr Ausschluss aus Google steht dort schon (ist_heikel: «dessous|reizw|erotik|18+», bewusst unverändert).
Ein eigenes Modul hält beide Regeln entkoppelt: eine kaputte Erotik-Datei bricht keinen Google-Publizierer.

  python3 automation/erotik_regel.py --kanarien        Kanarien (Exit 1 bei Fehler)
  python3 automation/erotik_regel.py --mutation        Mutationsprobe: je Schutzbedingung (Wortgrenze, Ausnahme «nicht»,
                                                       Kompositum «nur_mit», Tag-Bedingung eines Einzelurteils) eine Kopie ohne sie —
                                                       mindestens ein Kanarienvogel MUSS kippen; dazu jede Klasse, jede Treffer-
                                                       Alternative (ausser «mitbewacht»), jedes Einzelurteil, die Normierung
  python3 automation/erotik_regel.py --text            Textregel (22.12.2026): Kanarien data/erotik_text_kanarien.json + Mutationsprobe
  python3 automation/erotik_regel.py --selbsttest      beides + Wache-Selbsttest (Attrappe, kein Netz)
  python3 automation/erotik_regel.py --wache-selbsttest   nur die Wache gegen gefälschten Export + gefälschtes gql (22 Fälle)
  python3 automation/erotik_regel.py --wache-mutation  je Schutzbedingung der Wache eine Kopie ohne sie → ihr Selbsttest MUSS rot werden
  python3 automation/erotik_regel.py --korpus DATEI    Treffer im Export (jsonl: title, productType, tags, status) + Abgleich mit
                                                       dem Urteil (URTEIL=korpus_urteil.json, KORREKTUR=…); JSON=… schreibt die Liste
  python3 automation/erotik_regel.py --wache           aktive Produkte: Export /tmp/export.jsonl (EXPORT=…) + Neuanlagen seit dem
                                                       Export live, jeder Treffer live gegengeprüft; NUR LESEN. Exit 0 = 0 Treffer,
                                                       2 = Treffer (⚠️), 3 = unklar
"""
import copy
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))


def _repo():
    """Wie google_sperrliste._repo(): die Datei kann als /tmp-Spiegelkopie laufen — gültig nur ein Ordner mit data/ UND automation/."""
    for k in (os.environ.get("REPO"), os.path.dirname(HIER), os.getcwd(), "/home/user/aban-news-landing"):
        if k and os.path.isdir(os.path.join(k, "data")) and os.path.isdir(os.path.join(k, "automation")):
            return k
    return os.path.dirname(HIER)


REPO = _repo()
REGEL_PFAD = os.path.join(REPO, "data", "erotik_regel.json")
KANARIEN_PFAD = os.path.join(REPO, "data", "erotik_kanarien.json")
REGEL = json.load(open(REGEL_PFAD, encoding="utf-8"))   # fehlt die Datei: Absturz (fail-closed), kein stilles «nie Erotik»
LOOKAROUND = re.compile(r"\(\?<?[!=][^()]*\)")


def norm(s):
    """Klein, ß→ss, ä→ae, ö→oe, ü→ue — sonst nichts (Zwilling: erotik_regel.mjs norm())."""
    s = "" if s is None else str(s)
    return s.lower().replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")


def _tags(tags):
    if tags is None:
        return set()
    if isinstance(tags, str):
        tags = tags.split(",")
    return {norm(t).strip() for t in tags if t is not None}


def cj_muster(cj, opt=()):
    """Regex-Quelltext der CJ-Namens-Liste (Zwilling: erotik_regel.mjs cjMuster()). «gespreizt»: zwischen je zwei Buchstaben darf EIN
    Leerzeichen/Bindestrich stehen («Masturb Ation»); LINKE Wortgrenze seit Prüfer R2 («Acrylic Lit Organizer» traf «c lit or»), rechts
    offen («Vaginal», «Masturbator»). «wort»: Alternativen mit beiden Wortgrenzen; « ?» im Quelltext heisst «Leerzeichen oder
    Bindestrich, wahlweise». opt (nur Mutationsprobe): ohne_spreizung, ohne_links_gespreizt, ohne_links, ohne_rechts."""
    teile = []
    fuge = "" if "ohne_spreizung" in opt else "[ -]?"
    links = "" if "ohne_links_gespreizt" in opt else "(?<![a-z0-9])"
    for w in cj.get("gespreizt") or []:
        if not re.fullmatch(r"[a-z]+", w):
            raise ValueError(f"cj_name.gespreizt: nur Kleinbuchstaben erlaubt: {w!r}")
        teile.append(links + fuge.join(w))
    if cj.get("wort"):
        teile.append(("" if "ohne_links" in opt else "(?<![a-z0-9])") + "(?:" + cj["wort"].replace(" ?", "[ -]?") + ")"
                     + ("" if "ohne_rechts" in opt else "(?![a-z0-9])"))
    return "|".join(teile)


def baue(regel=None, normf=None, opt=()):
    """Kompiliert die Regel (oder eine mutierte Kopie). normf/opt: nur für die Mutationsprobe (opt: ohne_gid + die von cj_muster)."""
    r = REGEL if regel is None else regel
    kl = []
    for name, k in r.get("klassen", {}).items():
        kl.append({"name": name, "muster": re.compile(k["muster"]),
                   "nur_mit": re.compile(k["nur_mit"]) if k.get("nur_mit") else None,
                   "nicht": re.compile(k["nicht"]) if k.get("nicht") else None})
    nf = normf or norm
    ez = [{"titel_n": nf(e["titel"]), "tags_any": {norm(t) for t in (e.get("tags_any") or [])}, "gid": str(e["gid"])}
          for e in r.get("einzel", [])]
    cj = r.get("cj_name") or {}
    cjm = cj_muster(cj, opt)
    return {"klassen": kl, "einzel": ez, "norm": nf, "opt": set(opt), "cj": re.compile(cjm) if cjm else None}


_KOMP = baue()


def ist_erotik(titel, typ="", tags=None, komp=None, gid=None):
    """Treffer «klasse:wort» bzw. «einzel:<gid>» oder "" — Titel + Typ (+ Tags nur für Einzelurteile). Beschreibung zählt nie.
    gid (Wache/Durchsetzer geben sie mit): ein Einzelurteil trifft AUCH über die gid des beurteilten Produkts — der Adult-Tag kann
    entfernt (google_urteil_tags.py --zurueck) oder der Titel ergänzt worden sein («· 30 Stück»), das Produkt bleibt dasselbe."""
    k = komp or _KOMP
    nf = k["norm"]
    tn, yn = nf(titel), nf(typ)
    text = tn + " | " + yn
    for c in k["klassen"]:
        m = c["muster"].search(text)
        if not m:
            continue
        if c["nur_mit"] is not None and not c["nur_mit"].search(text):
            continue
        if c["nicht"] is not None and c["nicht"].search(text):
            continue
        return c["name"] + ":" + m.group(0)
    if k["einzel"]:
        tg = _tags(tags)
        gz = gid_zahl(gid) if gid else ""
        for e in k["einzel"]:
            if gz and gz == e["gid"] and "ohne_gid" not in k["opt"]:
                return "einzel:" + e["gid"]
            if tn == e["titel_n"] and (not e["tags_any"] or (tg & e["tags_any"])):
                return "einzel:" + e["gid"]
    return ""


def ist_erotik_cj(name, kategorie="", komp=None):
    """Importer-Tor am ENGLISCHEN CJ-Namen (+ CJ-Kategorie): ist_erotik ODER die breitere Liste «cj_name» (Treffer «cj_name:wort»).
    Nur für Neuanlagen — nie für Bestandsprodukte (Wache, Durchsetzer): dort gilt allein ist_erotik."""
    g = ist_erotik(name, kategorie, None, komp)
    if g:
        return g
    k = komp or _KOMP
    if k["cj"] is None:
        return ""
    m = k["cj"].search(k["norm"](name) + " | " + k["norm"](kategorie))
    return "cj_name:" + m.group(0) if m else ""


# 📝 22.12.2026 Textregel (JSON «text_regel», Zwilling: erotik_regel.mjs istErotikText()): Beschreibung bzw. CJ-Beschreibung, bewusst ENG.
TEXT_KANARIEN_PFAD = os.path.join(REPO, "data", "erotik_text_kanarien.json")
ENTI = (("&nbsp;", " "), ("&amp;", "&"), ("&auml;", "ä"), ("&ouml;", "ö"), ("&uuml;", "ü"), ("&Auml;", "Ä"), ("&Ouml;", "Ö"), ("&Uuml;", "Ü"), ("&szlig;", "ß"))


def klartext(h):
    s = re.sub(r"<[^>]*>", " ", "" if h is None else str(h))
    for a, b in ENTI:
        s = s.replace(a, b)
    return norm(re.sub("[ \t\r\n\u00a0\u202f]+", " ", re.sub("[\u2010-\u2015\u2212]", "-", s)))


def ist_erotik_text(titel="", text="", typ="", name="", regel=None):
    """«text:wort» oder "": «offener Schritt» u. ä. höchstens «fenster» Zeichen neben einem Wäschewort; nie bei Formwäsche, Baby-/Kinder-
    oder Tanzware. Dessous, Strumpfhosen und das blosse Wort «Sex Toy» (CJ-Kategorie eines Korsetts) sind KEIN Treffer."""
    r = (REGEL if regel is None else regel).get("text_regel")
    if not r or not text:
        return ""
    ware, t = klartext(" | ".join(x or "" for x in (titel, typ, name))), klartext(text)
    if r.get("nicht_ware") and re.search(r["nicht_ware"], ware):
        return ""
    if r.get("nicht_text") and re.search(r["nicht_text"], t):
        return ""
    for m in re.finditer(r["muster"], t):
        if not r.get("nur_mit") or re.search(r["nur_mit"], t[max(0, m.start() - r["fenster"]):m.end() + r["fenster"]]):
            return "text:" + m.group(0)
    return ""


def text_kanarien_fehler(regel=None):
    return [k for k in json.load(open(TEXT_KANARIEN_PFAD, encoding="utf-8"))["kanarien"]
            if bool(ist_erotik_text(k.get("t"), k.get("x"), k.get("typ"), k.get("n"), regel)) != k["soll"]]


def text_probe():
    """Kanarien + Mutationsprobe der Textregel: ohne jede Alternative/Bedingung MUSS ein Kanarienvogel kippen."""
    n = len(json.load(open(TEXT_KANARIEN_PFAD, encoding="utf-8"))["kanarien"])
    f = text_kanarien_fehler()
    for k in f:
        print(f"  FEHLER Text «{k.get('t') or k.get('n')}» erwartet {k['soll']} ({k['q']})")
    mut, r0 = [], REGEL["text_regel"]
    for feld in ("muster", "nur_mit", "nicht_ware", "nicht_text"):
        r = copy.deepcopy(REGEL); r["text_regel"][feld] = "(?!)" if feld == "muster" else ""
        mut.append((f"{feld} aus", r))
    for a in top_alternativen(r0["muster"]):
        r = copy.deepcopy(REGEL); r["text_regel"]["muster"] = "|".join(x for x in top_alternativen(r0["muster"]) if x != a)
        mut.append((f"muster «{a}» aus", r))
    r = copy.deepcopy(REGEL); r["text_regel"]["fenster"] = 5000
    mut.append(("fenster unbegrenzt", r))
    r = copy.deepcopy(REGEL); r["text_regel"]["nur_mit"] = r0["nur_mit"].replace("(?!per)", "")
    mut.append(("slip ohne Ausnahme «per»", r))
    r = copy.deepcopy(REGEL); r["text_regel"]["nicht_ware"] = r0["nicht_ware"].replace("(?!doll)", "")
    mut.append(("baby ohne Ausnahme «doll»", r))
    ueber = [x for x, r in mut if not text_kanarien_fehler(r)]
    for x in ueber:
        print(f"  NICHT ERKANNT (Textregel): {x}")
    print(f"TEXTREGEL: Kanarien {n - len(f)}/{n}, Mutationen {len(mut) - len(ueber)}/{len(mut)} erkannt")
    return 1 if f or ueber else 0


def gid_zahl(g):
    return str(g or "").rsplit("/", 1)[-1]


def kanarien():
    """[(titel, typ, tags, soll, quelle, fkt, gid)] aus data/erotik_kanarien.json. fkt «cj» = Importer-Tor am CJ-Namen (ist_erotik_cj),
    sonst ist_erotik; gid nur bei «mit_gid» (Einzelurteil über die gid)."""
    d = json.load(open(KANARIEN_PFAD, encoding="utf-8"))
    return [(k["t"], k.get("typ", ""), k.get("tags", []), bool(k["soll"]), k.get("q", ""), k.get("f", ""), k.get("mit_gid") or None)
            for k in d["kanarien"]]


def kanarie_wert(k, komp=None):
    """Treffer-Zeichenkette eines Kanarienvogels mit der Funktion, die er bewacht."""
    if k[5] == "cj":
        return ist_erotik_cj(k[0], k[1], komp)
    return ist_erotik(k[0], k[1], k[2], komp, k[6])


def kanarien_fehler(komp=None, kan=None):
    kan = kanarien() if kan is None else kan
    return [k for k in kan if bool(kanarie_wert(k, komp)) != k[3]]


def top_alternativen(p):
    teile, tiefe, cur, esc, klasse = [], 0, "", False, False
    for ch in p:
        if esc:
            cur += ch; esc = False; continue
        if ch == "\\":
            cur += ch; esc = True; continue
        if ch == "[" and not klasse:
            klasse = True
        elif ch == "]" and klasse:
            klasse = False
        elif not klasse and ch == "(":
            tiefe += 1
        elif not klasse and ch == ")":
            tiefe -= 1
        if ch == "|" and tiefe == 0 and not klasse:
            teile.append(cur); cur = ""
        else:
            cur += ch
    teile.append(cur)
    return teile


def lookarounds(a):
    """Alle Lookarounds «(?=…)», «(?!…)», «(?<=…)», «(?<!…)» einer Alternative MIT ausgeglichenen Klammern (auch verschachtelt:
    «(?=.*(?:couples?|lovers?))») — die frühere Regex LOOKAROUND kannte nur Lookarounds ohne innere Klammer."""
    out, i = [], 0
    while i < len(a):
        if a[i] == "\\":
            i += 2; continue
        if a.startswith(("(?=", "(?!", "(?<=", "(?<!"), i):
            tiefe, j = 0, i
            while j < len(a):
                if a[j] == "\\":
                    j += 2; continue
                if a[j] == "(":
                    tiefe += 1
                elif a[j] == ")":
                    tiefe -= 1
                    if tiefe == 0:
                        break
                j += 1
            out.append(a[i:j + 1]); i = j + 1; continue
        i += 1
    return out


def mutationen():
    """[(name, regel_kopie, normf, art)] — art «pflicht»: mindestens ein Kanarienvogel MUSS kippen; «mitbewacht»: darf NICHT allein kippen."""
    out = []
    mitb = REGEL.get("mitbewacht", {})

    def kopie():
        return copy.deepcopy(REGEL)
    for name, k in REGEL["klassen"].items():
        r = kopie(); del r["klassen"][name]
        out.append((f"Klasse «{name}» aus", r, None, "pflicht"))
        alts = top_alternativen(k["muster"])
        for i, a in enumerate(alts):
            if len(alts) > 1:
                r = kopie(); r["klassen"][name]["muster"] = "|".join(x for j, x in enumerate(alts) if j != i)
                out.append((f"{name}: Treffer «{a}» aus", r, None, "mitbewacht" if a in mitb else "pflicht"))
            for lk in lookarounds(a):
                r = kopie(); ohne = a.replace(lk, "", 1)
                r["klassen"][name]["muster"] = "|".join(ohne if j == i else x for j, x in enumerate(alts))
                out.append((f"{name}: Wortgrenze {lk} an «{a}» aus", r, None, "pflicht"))
        for feld in ("nur_mit", "nicht"):
            if not k.get(feld):
                continue
            r = kopie(); del r["klassen"][name][feld]
            out.append((f"{name}: «{feld}» ganz aus", r, None, "pflicht"))
            falts = top_alternativen(k[feld])
            if len(falts) > 1:
                for i, a in enumerate(falts):
                    r = kopie(); r["klassen"][name][feld] = "|".join(x for j, x in enumerate(falts) if j != i)
                    out.append((f"{name}: {feld} «{a}» aus", r, None, "pflicht"))
                    for lk in lookarounds(a):
                        r = kopie(); r["klassen"][name][feld] = "|".join(a.replace(lk, "", 1) if j == i else x for j, x in enumerate(falts))
                        out.append((f"{name}: {feld} Wortgrenze {lk} an «{a}» aus", r, None, "pflicht"))
    for i, e in enumerate(REGEL.get("einzel", [])):
        r = kopie(); del r["einzel"][i]
        out.append((f"Einzelurteil {e['gid']} aus", r, None, "pflicht"))
        if e.get("tags_any"):
            r = kopie(); r["einzel"][i]["tags_any"] = []
            out.append((f"Einzelurteil {e['gid']}: Tag-Bedingung {e['tags_any']} aus", r, None, "pflicht"))
        r = kopie(); r["einzel"][i]["gid"] = "0"
        out.append((f"Einzelurteil {e['gid']}: gid-Treffer aus", r, None, "pflicht"))
    out.append(("Einzelurteile: gid-Treffer ganz aus", kopie(), None, "pflicht", ("ohne_gid",)))
    cj = REGEL.get("cj_name") or {}
    if cj:
        r = kopie(); del r["cj_name"]
        out.append(("cj_name ganz aus", r, None, "pflicht"))
        for i, w in enumerate(cj.get("gespreizt") or []):
            r = kopie(); del r["cj_name"]["gespreizt"][i]
            out.append((f"cj_name: gespreizt «{w}» aus", r, None, "pflicht"))
        walts = top_alternativen(cj.get("wort") or "")
        for i, a in enumerate(walts):
            if len(walts) > 1:
                r = kopie(); r["cj_name"]["wort"] = "|".join(x for j, x in enumerate(walts) if j != i)
                out.append((f"cj_name: wort «{a}» aus", r, None, "pflicht"))
            for lk in lookarounds(a):   # Schutz-Ausnahme einer Alternative («spanking(?! ?new)», «(?<!bottle )nipple …»): ohne sie MUSS ein Vogel kippen
                r = kopie(); r["cj_name"]["wort"] = "|".join(a.replace(lk, "", 1) if j == i else x for j, x in enumerate(walts))
                out.append((f"cj_name: Ausnahme {lk} an «{a[:40]}» aus", r, None, "pflicht"))
        for o, n in (("ohne_spreizung", "Spreizung (Leerzeichen im Wort)"), ("ohne_links_gespreizt", "linke Wortgrenze der gespreizten Wörter"),
                     ("ohne_links", "linke Wortgrenze der Wörter"),
                     ("ohne_rechts", "rechte Wortgrenze der Wörter")):
            out.append((f"cj_name: {n} aus", kopie(), None, "pflicht", (o,)))
    out.append(("Normierung ohne Kleinschreibung", kopie(),
                lambda s: ("" if s is None else str(s)).replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue"), "pflicht"))
    out.append(("Normierung ohne Umlaut-Abbildung", kopie(), lambda s: ("" if s is None else str(s)).lower(), "pflicht"))
    return out


def mutationsprobe(laut=True):
    kan = kanarien()
    fehl = kanarien_fehler(kan=kan)
    if laut:
        print(f"Kanarien: {len(kan)}, falsch: {len(fehl)}")
        for k in fehl[:20]:
            print(f"  FEHLER «{k[0]}» [{k[1]}] erwartet {k[3]} ({k[4]})")
    if fehl:
        print("FERTIG: Mutationsprobe nicht gelaufen — erst die Kanarien grün machen")
        return 1
    nicht_erkannt, mitb_falsch, n = [], [], 0
    for name, r, nf, art, *rest in mutationen():
        n += 1
        rot = kanarien_fehler(baue(r, nf, rest[0] if rest else ()), kan)
        if art == "pflicht" and not rot:
            nicht_erkannt.append(name)
        if art == "mitbewacht" and rot:
            mitb_falsch.append(name)
    # mitbewacht: jeder Eintrag steht in einer Klasse und trifft seinen benannten (echten) Kanarienvogel
    alle_alts = {a for k in REGEL["klassen"].values() for a in top_alternativen(k["muster"])}
    beleg = []
    kan_titel = {(k[0]): k for k in kan if k[3]}
    for a, t in REGEL.get("mitbewacht", {}).items():
        if a not in alle_alts:
            beleg.append(f"«{a}» steht in keiner Klasse")
        elif t not in kan_titel:
            beleg.append(f"«{a}»: Beleg-Kanarienvogel «{t[:50]}» fehlt (oder soll ≠ true)")
        elif not re.search(a, norm(t) + " | " + norm(kan_titel[t][1])):
            beleg.append(f"«{a}» trifft seinen Beleg «{t[:50]}» nicht")
    # Gegenprobe der Probe: eine leere und eine alles treffende Regel MÜSSEN auffallen
    leer = copy.deepcopy(REGEL); leer["klassen"] = {}; leer["einzel"] = []
    alles = copy.deepcopy(REGEL); alles["klassen"] = {"alles": {"muster": ""}}
    selbst = [x for x, r in (("leere Regel", leer), ("alles-Regel", alles)) if not kanarien_fehler(baue(r), kan)]
    if laut:
        for x in nicht_erkannt:
            print(f"  NICHT ERKANNT (kein Kanarienvogel kippt): {x}")
        for x in mitb_falsch:
            print(f"  MITBEWACHT, ABER ALLEIN ENTSCHEIDEND (aus «mitbewacht» nehmen): {x}")
        for x in beleg:
            print(f"  MITBEWACHT OHNE BELEG: {x}")
        for x in selbst:
            print(f"  SELBSTTEST DER PROBE: {x} blieb unbemerkt")
        print(f"Mutationen: {n}, nicht erkannt: {len(nicht_erkannt)}, mitbewacht {len(REGEL.get('mitbewacht', {}))} "
              f"(falsch eingeordnet {len(mitb_falsch)}, ohne Beleg {len(beleg)}), Selbstprobe {2 - len(selbst)}/2")
    f = len(nicht_erkannt) + len(mitb_falsch) + len(beleg) + len(selbst)
    print("FERTIG:", "OK" if not f else f"{f} Fehler")
    return 1 if f else 0


def kanarien_cli():
    kan = kanarien()
    f = kanarien_fehler(kan=kan)
    for k in f:
        print(f"  FEHLER «{k[0]}» [{k[1]}] erwartet {k[3]} ({k[4]})")
    q = {}
    for k in kan:
        q[k[4]] = q.get(k[4], 0) + 1
    print(f"KANARIEN {len(kan) - len(f)}/{len(kan)} ({', '.join(f'{a} {b}' for a, b in sorted(q.items()))})")
    return 1 if f else 0


# ── Urteil (Korpus-Messung 21.12.) ───────────────────────────────────────────────────────────────────────────────────────
URTEIL_REPO = os.path.join(REPO, "dropship", "erotik-tor-2112", "urteil_erwachsen.json")
URTEIL_STD = URTEIL_REPO   # Standard = Repo-Kopie (nur ERWACHSENEN-WARE). Das volle Urteil (939, Scratchpad der Bausitzung) nur über URTEIL=…
KORREKTUR_STD = os.path.join(REPO, "dropship", "erotik-tor-2112", "urteil_korrekturen.json")


def urteil_laden(pfad=None, korrektur=None):
    """{gid_zahl: urteil}. Standard = Repo-Kopie dropship/erotik-tor-2112/urteil_erwachsen.json ({"produkte": [...]}, nur
    ERWACHSENEN-WARE); URTEIL=… kann das volle Urteil nennen (Liste [{gid, urteil}], alle 939). Kein sitzungsgebundener Pfad im Code:
    nach einem Neustart gilt dasselbe Urteil. Korrekturen (urteil_korrekturen.json) gewinnen. Rückgabe (urteile, quelle)."""
    pfad = pfad or os.environ.get("URTEIL") or URTEIL_STD
    urt, quelle = {}, ""
    if os.path.exists(pfad):
        d = json.load(open(pfad, encoding="utf-8"))
        if isinstance(d, dict):
            for x in d["produkte"]:
                urt[gid_zahl(x["gid"])] = x.get("urteil") or "ERWACHSENEN-WARE"
        else:
            for x in d:
                urt[gid_zahl(x["gid"])] = x["urteil"]
        quelle = pfad
    korrektur = korrektur or os.environ.get("KORREKTUR") or KORREKTUR_STD
    if os.path.exists(korrektur):
        for x in json.load(open(korrektur, encoding="utf-8"))["korrekturen"]:
            urt[gid_zahl(x["gid"])] = x["neu"]
    return urt, quelle


def korpus(datei):
    urt, quelle = urteil_laden()
    treffer, n = [], 0
    with open(datei, encoding="utf-8") as f:
        for z in f:
            if not z.strip():
                continue
            x = json.loads(z)
            n += 1
            g = ist_erotik(x.get("title"), x.get("productType"), x.get("tags"), None, x.get("id"))
            if g:
                treffer.append({"gid": gid_zahl(x["id"]), "titel": x.get("title"), "status": x.get("status"), "typ": x.get("productType"),
                                "grund": g, "urteil": urt.get(gid_zahl(x["id"]), "—")})
    abw = [t for t in treffer if t["urteil"] != "ERWACHSENEN-WARE"]
    erw = {g for g, u in urt.items() if u == "ERWACHSENEN-WARE"}
    getroffen = {t["gid"] for t in treffer}
    fehlt = sorted(erw - getroffen)
    print(f"KORPUS {datei}: {n} Produkte, {len(treffer)} Treffer ({sum(1 for t in treffer if t['status'] == 'ACTIVE')} aktiv), "
          f"Urteil {quelle} ({len(erw)} ERWACHSENEN-WARE)")
    for t in abw:
        print(f"  ABWEICHUNG {t['gid']} «{t['titel'][:60]}» {t['status']} {t['grund']} — Urteil {t['urteil']}")
    for g in fehlt:
        print(f"  NICHT GETROFFEN {g} (Urteil ERWACHSENEN-WARE)")
    if os.environ.get("JSON"):
        json.dump(treffer, open(os.environ["JSON"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"FERTIG: Abweichungen {len(abw)}, nicht getroffen {len(fehlt)}")
    return 1 if abw or fehlt else 0


# ── Wache (nur lesen) ────────────────────────────────────────────────────────────────────────────────────────────────────
WARN = "\u26a0\ufe0f"
EXPORT_MAX_H = 50


PUPPEN_REGEX = os.path.join(HIER, "erwachsenen_puppe.regex")   # bestehende Regel vom 06.12. (kinder_erwachsenenpuppen_0612.py)
Q_NEU = ("query($c:String,$q:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor} "
         "nodes{id title productType tags status}}}")
# 22.12.2026: Beschreibungen stehen nicht im Tages-Export → Shopify-Volltextsuche (deckt die Beschreibung ab, gemessen), dann entscheidet ist_erotik_text.
TEXT_SUCHE = ('status:active AND ("offener schritt" OR "offenem schritt" OR "offenen schritt" OR "offene schritt" OR schrittoffen OR schrittoffene '
              'OR schrittoffener OR ouvert OR crotchless OR "open crotch" OR "im schritt offen" OR "öffnung im schritt" OR schrittfrei OR schrittfreier)')
TEXT_SONDE = "gid://shopify/Product/15448108695937"   # Body Shaper «Offener Schritt …» (kein Treffer): fehlt er in der Suche, obwohl aktiv → unklar
Q_TEXT = ("query textsuche($c:String,$q:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} "
          "nodes{id title productType status descriptionHtml}}}")
Q_NODES = "query($ids:[ID!]!){nodes(ids:$ids){... on Product{id title productType tags status}}}"


def _puppen_muster():
    """Partygag-/Erwachsenenpuppen (automation/erwachsenen_puppe.regex): KEIN Erotik-Treffer, sondern offener Betreiber-Entscheid
    (Prüfer R1: «Aufblasbare Frauenpuppe/Männerpuppe», Widmann «Sexy Fun», GRENZFALL). Die Wache zählt sie nur mit."""
    try:
        return re.compile(open(PUPPEN_REGEX, encoding="utf-8").read().strip(), re.I)
    except (OSError, re.error):
        return None


def betreiber_offen(korrektur=None):
    """{gid: titel} der GRENZFÄLLE mit offenem Betreiber-Entscheid (urteil_korrekturen.json, «betreiber_entscheid»: true) — Prüfer R2:
    neben den Partygag-Puppen auch das «Date Night Würfel Spiel für Paare». Die Wache zählt sie NICHT als Erotik, nennt aber jeden
    aktiven beim Namen, bis entschieden ist. Datei fehlt/kaputt → {} (die Puppen-Regel greift weiter)."""
    try:
        d = json.load(open(korrektur or os.environ.get("KORREKTUR") or KORREKTUR_STD, encoding="utf-8"))
        return {"gid://shopify/Product/" + gid_zahl(x["gid"]): x.get("titel") or "" for x in d["korrekturen"] if x.get("betreiber_entscheid")}
    except (OSError, ValueError, KeyError):
        return {}


def wache(gql=None, export=None, korrektur=None):
    """gql/export/korrektur: nur für den Selbsttest (Attrappe, eigene Korrektur-Liste — der Selbsttest hängt an keiner Datei unter dropship/).
    Live: kaufwille_zeile.gql + EXPORT bzw. /tmp/export.jsonl + dropship/erotik-tor-2112/urteil_korrekturen.json."""
    exp = export or os.environ.get("EXPORT", "/tmp/export.jsonl")
    if not os.path.exists(exp):
        print(f"{WARN} EROTIK: unklar — kein Export {exp} (hype_export_bauen.py baut ihn täglich)")
        return 3
    alter_h = (time.time() - os.path.getmtime(exp)) / 3600
    if alter_h > EXPORT_MAX_H:
        print(f"{WARN} EROTIK: unklar — Export {exp} ist {alter_h:.0f} h alt (> {EXPORT_MAX_H} h)")
        return 3
    pm = _puppen_muster()
    einzel_gids = {"gid://shopify/Product/" + e["gid"] for e in _KOMP["einzel"]}
    betreiber = betreiber_offen(korrektur)
    kand, n, puppen = {}, 0, {}
    try:
        with open(exp, encoding="utf-8") as f:
            for z in f:
                if not z.strip():
                    continue
                x = json.loads(z)
                if x.get("status") != "ACTIVE":
                    continue
                n += 1
                if ist_erotik(x.get("title"), x.get("productType"), x.get("tags"), None, x["id"]):
                    kand[x["id"]] = x.get("title")
                elif pm is not None and pm.search(x.get("title") or ""):
                    puppen[x["id"]] = x.get("title")
    except (ValueError, KeyError) as e:
        print(f"{WARN} EROTIK: unklar — Export nicht lesbar ({type(e).__name__}: {e})"[:200])
        return 3
    if n < 1000:
        print(f"{WARN} EROTIK: unklar — Export trägt nur {n} aktive Produkte (falsches Format?)")
        return 3
    try:
        if gql is None:
            sys.path.insert(0, HIER)
            from kaufwille_zeile import gql
        seit = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(exp) - 3600))   # 1 h Überlappung
        neu, cur = 0, None
        while True:
            d = gql(Q_NEU, {"c": cur, "q": f"status:active AND created_at:>'{seit}'"})["products"]
            for p in d["nodes"]:
                neu += 1
                if ist_erotik(p["title"], p.get("productType"), p.get("tags"), None, p["id"]):
                    kand[p["id"]] = p["title"]
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        texttreffer, gesehen, cur = [], set(), None
        while True:
            d = gql(Q_TEXT, {"c": cur, "q": TEXT_SUCHE})["products"]
            for p in d["nodes"]:
                gesehen.add(p["id"])
                g = ist_erotik_text(p["title"], p.get("descriptionHtml"), p.get("productType")) if p.get("status") == "ACTIVE" else ""
                if g:
                    texttreffer.append((gid_zahl(p["id"]), p["title"], g))
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        if TEXT_SONDE not in gesehen:
            s = (gql(Q_NODES, {"ids": [TEXT_SONDE]})["nodes"] or [None])[0]
            if s and s.get("status") == "ACTIVE":
                raise RuntimeError("Textsuche findet die Sonde 15448108695937 nicht")
        # Einzelurteile immer live gegenprüfen (gid): ein nach dem Export wieder aktiviertes beurteiltes Produkt zählt auch
        pruef = list(dict.fromkeys(list(kand) + sorted(einzel_gids) + list(puppen) + sorted(betreiber)))
        treffer, offen = [], {}
        for b in range(0, len(pruef), 50):   # EINE Sammelabfrage je 50 (vorher eine je Kandidat: 2 min 20 s für 13 unter Last)
            for p in gql(Q_NODES, {"ids": pruef[b:b + 50]})["nodes"]:
                if not p or p.get("status") != "ACTIVE":
                    continue
                g = ist_erotik(p["title"], p.get("productType"), p.get("tags"), None, p["id"])
                if g:
                    treffer.append((gid_zahl(p["id"]), p["title"], g))
                elif p["id"] in puppen and pm is not None and pm.search(p.get("title") or ""):
                    offen[p["id"]] = p.get("title") or ""
                elif p["id"] in betreiber:
                    offen[p["id"]] = p.get("title") or ""
        treffer += [x for x in texttreffer if x[0] not in {t[0] for t in treffer}]
    except Exception as e:
        print(f"{WARN} EROTIK: unklar — Shopify {type(e).__name__}: {e}"[:200])
        return 3
    stand = time.strftime("%d.%m. %H:%M", time.gmtime(os.path.getmtime(exp)))
    zusatz = (f" · Betreiber-Entscheid offen: {len(offen)} aktiv (GRENZFALL, nicht gezählt: "
              + "; ".join(f"«{t[:40]}»" for t in sorted(offen.values())[:6]) + (" …" if len(offen) > 6 else "") + ")") if offen else ""
    if treffer:
        bsp = "; ".join(f"{g} «{t[:45]}» ({w})" for g, t, w in treffer[:3])
        print(f"{WARN} EROTIK: {len(treffer)} aktiv — {bsp} → python3 automation/erotik_durchsetzen.py (Trockenlauf){zusatz}")
        rest = treffer[3:]   # JEDER Treffer namentlich (Prüfer R2: bei 13 fehlte der 13.); erst ab 60 Zeilen eine Summenzeile
        for g, t, w in rest[:60]:
            print(f"   {g} «{t[:60]}» ({w})")
        if len(rest) > 60:
            print(f"   … und {len(rest) - 60} weitere (ganze Liste: python3 automation/erotik_durchsetzen.py)")
        return 2
    print(f"EROTIK: ok — 0 aktiv ({n} aktive im Export {stand} UTC + {neu} Neuanlagen live, {len(gesehen)} Beschreibungen, {len(pruef)} gegengeprüft){zusatz}")
    return 0


# ── Wache-Selbsttest (Attrappe: gefälschter Export + gefälschtes gql, kein Netz) — Prüfer R1, 21.12. ─────────────────────────────
def wache_selbsttest(laut=True):
    import contextlib
    import io
    import tempfile
    P = lambda gid, t, st="ACTIVE", ty="Sport & Outdoor", tg=("cj-real",): {
        "id": "gid://shopify/Product/" + gid, "title": t, "status": st, "productType": ty, "tags": list(tg)}
    L = lambda p, **kw: {p["id"]: {"title": kw.get("title", p["title"]), "productType": p["productType"],
                                   "tags": kw.get("tags", p["tags"]), "status": kw.get("status", p["status"])}}

    def export_bauen(pfad, extra=(), n=1200, alter_h=0):
        with open(pfad, "w", encoding="utf-8") as f:
            for i in range(n):
                f.write(json.dumps({"id": f"gid://shopify/Product/9{i:06d}", "title": f"Baumwoll-Shirt Modell {i}", "status": "ACTIVE",
                                    "productType": "Damenmode", "tags": ["cj-real"]}, ensure_ascii=False) + "\n")
            for x in extra:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
        if alter_h:
            t = time.time() - alter_h * 3600
            os.utime(pfad, (t, t))

    SONDE = {"id": TEXT_SONDE, "title": "Nahtloser Body Shaper für Damen", "productType": "Damenmode", "status": "ACTIVE",
             "descriptionHtml": "<li>Offener Schritt für einfache Handhabung</li>"}

    def lauf(export, live, neu=(), kaputt=False, texte=(SONDE,)):
        aufrufe = []

        def gql(q, v=None):
            aufrufe.append(q[:30])
            if kaputt:
                raise RuntimeError("HTTP 503 (Attrappe)")
            if "textsuche" in q:   # 22.12.2026: die Sonde ist da, ausser der Fall prüft ihr Fehlen
                ok = str((v or {}).get("q")).startswith("status:active AND (") and '"offenem schritt"' in str((v or {}).get("q"))
                return {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": list(texte) if ok else []}}
            if "products(first" in q:
                # 22.12.2026 (Prüfer R3): die Attrappe filtert wie Shopify — eine falsche Suchabfrage liefert KEINE Neuanlage
                passt = re.fullmatch(r"status:active AND created_at:>'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ'", str((v or {}).get("q")))
                return {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": list(neu) if passt else []}}
            if "nodes(ids" in q:
                return {"nodes": [({"id": i, **live[i]} if i in live else None) for i in v["ids"]]}
            raise AssertionError(q[:60])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = wache(gql=gql, export=export, korrektur=korr)
        return rc, buf.getvalue().strip().split("\n")[0], aufrufe, buf.getvalue()

    faelle = []
    with tempfile.TemporaryDirectory() as d:
        e = os.path.join(d, "export.jsonl")
        korr = os.path.join(d, "korrekturen.json")   # eigene Korrektur-Liste (hermetisch): ein GRENZFALL mit Betreiber-Entscheid, einer ohne
        json.dump({"korrekturen": [
            {"gid": "gid://shopify/Product/15450850623873", "titel": "Date Night Würfel Spiel für Paare", "neu": "GRENZFALL", "betreiber_entscheid": True},
            {"gid": "gid://shopify/Product/15446137897345", "titel": "Einlauf Showerplay", "neu": "ERWACHSENEN-WARE"}]}, open(korr, "w", encoding="utf-8"))
        pp = P("111", "Penispumpe mit Vakuumpumpe und Expander")
        export_bauen(e); faelle.append(("sauberer Export, nichts live", lauf(e, {}), 0, "ok — 0 aktiv"))
        export_bauen(e, [pp]); faelle.append(("Erotik-Titel aktiv im Export UND live aktiv", lauf(e, L(pp)), 2, "1 aktiv"))
        faelle.append(("… live inzwischen Entwurf", lauf(e, L(pp, status="DRAFT")), 0, "ok"))
        faelle.append(("… live gelöscht", lauf(e, {}), 0, "ok"))
        faelle.append(("… live Titel inzwischen harmlos", lauf(e, L(pp, title="Vakuumpumpe für Weinflaschen")), 0, "ok"))
        export_bauen(e); nd = P("222", "Silikon-Analdildo mit Saugnapf")
        faelle.append(("sauberer Export, Erotik nur als Neuanlage live", lauf(e, L(nd), neu=[nd]), 2, "1 aktiv"))
        export_bauen(e, [pp]); faelle.append(("Shopify-Fehler → unklar", lauf(e, L(pp), kaputt=True), 3, "unklar"))
        export_bauen(e, [pp], alter_h=60); faelle.append(("Export 60 h alt → unklar", lauf(e, L(pp)), 3, "unklar"))
        faelle.append(("Export fehlt → unklar", lauf(os.path.join(d, "gibtsnicht.jsonl"), L(pp)), 3, "unklar"))
        export_bauen(e, [pp], n=500); faelle.append(("Export nur 501 aktive → unklar", lauf(e, L(pp)), 3, "unklar"))
        ez = P("15447929979265", "Enger Lederhandschuh für Damen", ty="Accessoires", tg=("adult-nicht-bewerben", "cj-real"))
        export_bauen(e, [ez]); faelle.append(("Einzelurteil mit Tag, aktiv", lauf(e, L(ez)), 2, "1 aktiv"))
        faelle.append(("Einzelurteil: Tag live entfernt, gleiche gid → bleibt Treffer", lauf(e, L(ez, tags=["cj-real"])), 2, "einzel:15447929979265"))
        ez2 = P("16767253938567", "Auto-Sticker mit 30 japanischen Motiven · 30 Stück", ty="Auto-Zubehör", tg=("google-gesperrt-adult",))
        export_bauen(e, [ez2]); faelle.append(("Einzelurteil: Titel um «· 30 Stück» ergänzt, gleiche gid → Treffer", lauf(e, L(ez2)), 2, "einzel:16767253938567"))
        fr = P("777", "Enger Lederhandschuh für Damen", ty="Accessoires", tg=("cj-real", "dropship"))
        export_bauen(e, [fr]); faelle.append(("FREMDES Produkt, Einzelurteil-Titel, nur normale Tags → kein Treffer", lauf(e, L(fr)), 0, "ok"))
        export_bauen(e); ez3 = P("15448811438465", "PU-Haube für den ganzen Kopf", ty="Accessoires", tg=("google-gesperrt-adult",))
        faelle.append(("Einzelurteil fehlt im Export (war Entwurf), live wieder aktiv → Treffer", lauf(e, L(ez3)), 2, "einzel:15448811438465"))
        hs = P("444", "Sexy Abendkleid mit schrägen Schulter", ty="Damenmode")
        dg = P("445", "Tragbarer Y-förmiger Hunde-Harness für Spaziergang", ty="Haustierbedarf")
        export_bauen(e, [hs, dg]); faelle.append(("sexy Kleid + Hundegeschirr aktiv → ok", lauf(e, {**L(hs), **L(dg)}), 0, "ok"))
        pu = P("15469990314369", "Aufblasbare Frauenpuppe", ty="Spielzeug & Spiele")
        export_bauen(e, [pu]); faelle.append(("Partygag-Puppe aktiv → ok, aber als Betreiber-Entscheid genannt", lauf(e, L(pu)), 0, "Betreiber-Entscheid offen: 1"))
        wd = P("15450850623873", "Date Night Würfel Spiel für Paare", ty="Spielzeug & Spiele", tg=("kat-kinder-baby",))
        export_bauen(e, [wd]); faelle.append(("GRENZFALL mit Betreiber-Entscheid (Korrektur-Liste) aktiv → ok, beim Namen genannt", lauf(e, L(wd)), 0, "Betreiber-Entscheid offen: 1 aktiv (GRENZFALL, nicht gezählt: «Date Night Würfel Spiel für Paare»"))
        export_bauen(e); faelle.append(("… derselbe GRENZFALL fehlt im Export, ist live aktiv → trotzdem genannt", lauf(e, L(wd)), 0, "«Date Night Würfel Spiel für Paare»"))
        faelle.append(("… live Entwurf → nicht genannt", lauf(e, L(wd, status="DRAFT")), 0, "gegengeprüft)"))
        dreizehn = [P(str(7000 + i), f"Analdildo Nummer {i}") for i in range(13)]
        export_bauen(e, dreizehn)
        live13 = {}
        for x in dreizehn:
            live13.update(L(x))
        r13 = lauf(e, live13)
        fehlend13 = [x["id"].rsplit("/", 1)[-1] for x in dreizehn if x["id"].rsplit("/", 1)[-1] not in r13[3]]
        tx = {"id": "gid://shopify/Product/16811577442695", "title": "Durchsichtiges Schlafanzug-Set mit BH und Slip", "productType": "Damenmode",
              "status": "ACTIVE", "descriptionHtml": "Der Slip ist als String‑Bikini mit offenem Schritt gestaltet"}
        export_bauen(e); faelle.append(("Textregel: nur die Beschreibung sagt «offener Schritt» am Slip → Treffer", lauf(e, {}, texte=(SONDE, tx)), 2, "16811577442695"))
        faelle.append(("Textregel: derselbe Text als Entwurf → kein Treffer", lauf(e, {}, texte=(SONDE, {**tx, "status": "DRAFT"})), 0, "ok"))
        faelle.append(("Textsuche leer, Sonde live aktiv → unklar", lauf(e, {TEXT_SONDE: {"title": SONDE["title"], "productType": "Damenmode", "tags": [], "status": "ACTIVE"}}, texte=()), 3, "unklar"))
        faelle.append(("Textsuche leer, Sonde nicht mehr aktiv → ok", lauf(e, {}, texte=()), 0, "ok"))
        export_bauen(e, dreizehn)
        faelle.append(("13 Treffer → 13 gezählt", r13, 2, "13 aktiv"))
        viele = [P(str(5000 + i), f"Silikon-Dildo Modell {i}") for i in range(120)]
        export_bauen(e, viele)
        live = {}
        for x in viele:
            live.update(L(x))
        r = lauf(e, live)
        faelle.append(("120 Treffer → 120 gezählt", r, 2, "120 aktiv"))
        nodes_aufrufe = sum(1 for a in r[2] if "nodes(ids" in a)
    fehler = []
    for name, (rc, zeile, _, _voll), soll, text in faelle:
        if rc != soll or text not in zeile:
            fehler.append(f"{name}: Exit {rc} (soll {soll}), Zeile «{zeile[:110]}» (soll «{text}»)")
    if fehlend13:
        fehler.append(f"13 Treffer: {len(fehlend13)} fehlen namentlich in der Ausgabe ({', '.join(fehlend13)})")
    if "… und 57 weitere" not in r[3] or r[3].count("\n   ") != 61:
        fehler.append("120 Treffer: erwartet 3 in der Kopfzeile + 60 Zeilen + «… und 57 weitere»")
    if nodes_aufrufe > 4:
        fehler.append(f"Sammelabfrage: {nodes_aufrufe} nodes-Abfragen für 120 Kandidaten (soll ≤ 4)")
    if laut:
        for f in fehler:
            print("  FEHLER", f)
    print(f"WACHE-SELBSTTEST: {'grün' if not fehler else 'ROT ' + str(len(fehler))} ({len(faelle)} Fälle, {nodes_aufrufe} Sammelabfragen für 120 Kandidaten)")
    return 1 if fehler else 0


# je Schutzbedingung der Wache: (Name, Anker im Quelltext, Ersatz) — die Kopie MUSS im --wache-selbsttest rot werden.
# Bewusst NICHT in der Liste (gleichwertige Mutanten, vom Selbsttest nicht unterscheidbar, weil eine zweite Schicht dasselbe leistet):
# der ACTIVE-Filter beim Lesen des Exports und der gid-Treffer beim Lesen des Exports — beides fängt die Live-Gegenprüfung.
WACHE_SCHUTZ = [
    ("Shopify-Fehler = unklar (fail-closed)", '        print(f"{WARN} EROTIK: unklar — Shopify {type(e).__name__}: {e}"[:200])\n        return 3',
     '        print("EROTIK: ok — 0 aktiv")\n        return 0'),
    ("Live-Gegenprüfung des Status", '                if not p or p.get("status") != "ACTIVE":\n                    continue\n', '                if not p:\n                    continue\n'),
    ("Live-Gegenprüfung der Regel (Titel inzwischen harmlos)", "                if g:\n                    treffer.append((gid_zahl(p[\"id\"]), p[\"title\"], g))",
     "                if True:\n                    treffer.append((gid_zahl(p[\"id\"]), p[\"title\"], g))"),
    ("Neuanlagen seit dem Export", '                if ist_erotik(p["title"], p.get("productType"), p.get("tags"), None, p["id"]):\n                    kand[p["id"]] = p["title"]\n', '                pass\n'),
    ("Suchabfrage der Neuanlagen: nur aktive", "status:active AND created_at:>", "status:draft AND created_at:>"),
    ("Suchabfrage der Neuanlagen: NACH dem Export", "status:active AND created_at:>", "status:active AND created_at:<"),
    ("Textregel in der Wache", "                if g:\n                    texttreffer.append(", "                if False:\n                    texttreffer.append("),
    ("Texttreffer nur aktive", ' if p.get("status") == "ACTIVE" else ""', ""),
    ("Sonde der Textsuche", "        if TEXT_SONDE not in gesehen:", "        if False:"),
    ("Export-Alter", "    if alter_h > EXPORT_MAX_H:", "    if False:"),
    ("Export-Mindestgrösse", "    if n < 1000:", "    if False:"),
    ("Einzelurteil über die gid (live)", '                g = ist_erotik(p["title"], p.get("productType"), p.get("tags"), None, p["id"])\n                if g:',
     '                g = ist_erotik(p["title"], p.get("productType"), p.get("tags"))\n                if g:'),
    ("Einzelurteile immer live gegenprüfen", "pruef = list(dict.fromkeys(list(kand) + sorted(einzel_gids) + list(puppen) + sorted(betreiber)))", "pruef = list(dict.fromkeys(list(kand) + list(puppen) + sorted(betreiber)))"),
    ("Sammelabfrage je 50", "for b in range(0, len(pruef), 50):", "for b in range(0, len(pruef), 1):"),
    ("Partygag-Puppen als Betreiber-Entscheid nennen", '                elif p["id"] in puppen and pm is not None and pm.search(p.get("title") or ""):\n                    offen[p["id"]] = p.get("title") or ""\n',
     '                elif p["id"] in puppen and pm is not None and pm.search(p.get("title") or ""):\n                    pass\n'),
    ("GRENZFÄLLE der Korrektur-Liste als Betreiber-Entscheid nennen", '                elif p["id"] in betreiber:\n                    offen[p["id"]] = p.get("title") or ""', '                elif p["id"] in betreiber:\n                    pass'),
    ("Betreiber-GRENZFÄLLE immer live prüfen (auch ohne Export-Zeile)", " + list(puppen) + sorted(betreiber)))", " + list(puppen)))"),
    ("jeder Treffer namentlich (nicht nur 12)", "        for g, t, w in rest[:60]:", "        for g, t, w in rest[:9]:"),
    ("Treffer = Exit 2", "(ganze Liste: python3 automation/erotik_durchsetzen.py)\")\n        return 2", "(ganze Liste: python3 automation/erotik_durchsetzen.py)\")\n        return 0"),
]


def wache_mutation():
    import subprocess
    import tempfile
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    nicht, fehlt = [], []
    with tempfile.TemporaryDirectory() as d:
        code = quelle[:quelle.index("WACHE_SCHUTZ = [")]   # der Anker muss im CODE stehen — steht er nur noch in dieser Liste, ersetzt die Probe sich selbst (Runde 2)
        for name, alt, neu in WACHE_SCHUTZ:
            if alt not in code:
                fehlt.append(name); continue
            p = os.path.join(d, "erotik_regel.py")
            open(p, "w", encoding="utf-8").write(quelle.replace(alt, neu, 1))
            if os.path.exists(PUPPEN_REGEX):
                open(os.path.join(d, "erwachsenen_puppe.regex"), "w", encoding="utf-8").write(open(PUPPEN_REGEX, encoding="utf-8").read())
            r = subprocess.run([sys.executable, p, "--wache-selbsttest"], capture_output=True, text=True, timeout=300, env={**os.environ, "REPO": REPO})
            if r.returncode == 0:
                nicht.append(name)
    for x in fehlt:
        print(f"  ANKER FEHLT (Probe veraltet): {x}")
    for x in nicht:
        print(f"  NICHT ERKANNT: Wache-Selbsttest bleibt grün ohne «{x}»")
    print(f"WACHE-MUTATION: {len(WACHE_SCHUTZ) - len(nicht) - len(fehlt)}/{len(WACHE_SCHUTZ)} Schutzbedingungen erkannt")
    return 1 if (nicht or fehlt) else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--kanarien" in a:
        sys.exit(kanarien_cli())
    if "--mutation" in a:
        sys.exit(mutationsprobe())
    if "--wache-selbsttest" in a:
        sys.exit(wache_selbsttest())
    if "--text" in a:
        sys.exit(text_probe())
    if "--wache-mutation" in a:
        sys.exit(wache_mutation())
    if "--selbsttest" in a:
        r1 = kanarien_cli()
        r2 = mutationsprobe()
        r3 = wache_selbsttest()
        r4 = text_probe()
        sys.exit(1 if r1 or r2 or r3 or r4 else 0)
    if "--korpus" in a:
        sys.exit(korpus(a[a.index("--korpus") + 1]))
    if "--wache" in a:
        sys.exit(wache())
    print(__doc__)
