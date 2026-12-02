#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""projektor_titel_0312.py — Projektor-/Beamer-Titel nennen keine Auflösung, die der Text nicht belegt (02.12.2026, Skeptiker-Plan wf_088eb269-f3b, Punkt V4).

BEFUND (GEMESSEN 02.12.2026, aktive Produkte, Suche «projektor OR beamer OR projector OR heimkino», Titel mit Auflösungswort 4K/8K/2K/1080p/720p/Full HD/HD):
  46 Titel. Beispiele: «YG220 Projektor 1080P» — Beschreibung: Auflösung 480 × 272; «Mini-Projektor T300 HD 1080p» — Auflösung 240×320, nur die maximale
  Eingangsauflösung 1920×1080; «720p Full HD Mini-Beamer» — widersprüchlich; «Mini HD Projektor» — 320×240; «Android 4K Smart Full HD 3D Projektor» — ohne jede Zahl.
  Wer 1080p liest und 320×240 bekommt, schreibt eine Mail, schickt zurück oder meldet «Misrepresentation» (Merchant) — UWG Art. 3 Abs. 1 lit. b.

REGEL (eine Quelle: `urteil()`): Der Titel darf nur eine Auflösung nennen, die der Text als NATIVE Auflösung belegt.
  * native Auflösung bekannt (Zahlenpaar nach «native(n) Auflösung» / «Auflösung (…)» ohne Eingangs-/Maximal-Wörter davor): genannte Stufe (Zeilen) ≤ native Zeilen → bleibt;
    sonst wird das Auflösungswort gestrichen.
  * native Auflösung NICHT belegt: «Full HD», «1080p», «4K», «2K», «8K», «UHD» werden gestrichen; «HD»/«720p» ebenso (kein Beleg = kein Wort).
  * Schreibt NUR den Titel (und den SEO-Titel, wenn er dasselbe Wort trägt). Handles bleiben (Umbenennen braucht 301). Beschreibungstexte bleiben unverändert
    (sie nennen meist die wahre native Auflösung); Texte, die das gestrichene Wort wiederholen, stehen im Bericht.

  python3 automation/projektor_titel_0312.py              # Trockenlauf: Tabelle ALT → NEU je Produkt (schreibt nur /tmp/projektor_titel_plan.json)
  SCHARF=1 python3 automation/projektor_titel_0312.py     # alten Zustand nach dropship/projektor-titel-0312/vorher.json, Titel schreiben, zurücklesen
  SCHARF=1 python3 automation/projektor_titel_0312.py --zurueck   # Titel/SEO-Titel aus vorher.json zurückschreiben (nur wo der Titel noch der neue ist)
  python3 automation/projektor_titel_0312.py --pruefen    # eine Zeile «PROJEKTOR-TITEL: …» (nur lesen)
  python3 automation/projektor_titel_0312.py --selbsttest # ohne Netz
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "projektor-titel-0312")
VORHER = os.path.join(ORDNER, "vorher.json")
MAX_AENDERUNGEN = 25          # je Lauf (täglicher Wächter): mehr = Regel oder Parser prüfen, nicht blind schreiben

PRJ = re.compile(r"projektor|beamer|projector", re.I)
# Auflösungswörter im Titel (Gruppe → Zeilen, die das Wort verspricht). Reihenfolge: längere Wörter zuerst.
WORTE = (
    (re.compile(r"(?<![A-Za-z0-9])(?:ultra\s?hd|uhd|4k|3840\s?[x×*]\s?2160)(?![A-Za-z0-9])", re.I), 2160),
    (re.compile(r"(?<![A-Za-z0-9])8k(?![A-Za-z0-9])", re.I), 4320),
    (re.compile(r"(?<![A-Za-z0-9])2k(?![A-Za-z0-9])", re.I), 1440),
    (re.compile(r"(?<![A-Za-z0-9])(?:full\s?-?hd|fhd|1080\s?p|1920\s?[x×*]\s?1080p?)(?![A-Za-z0-9])", re.I), 1080),
    (re.compile(r"(?<![A-Za-z0-9])(?:720\s?p|1280\s?[x×*]\s?720p?)(?![A-Za-z0-9])", re.I), 720),
    (re.compile(r"(?<![A-Za-z0-9])hd(?![A-Za-z0-9])", re.I), 720),
)
EINGANG = re.compile(r"unterst|maximal|max\.|bis zu|eingang|input|kompatib|abspiel|dekod|signal|akzeptier|unterstützt", re.I)
PAAR = re.compile(r"(\d{3,4})\s*(?:[x×*]|mal)\s*(\d{3,4})\s*(?:p|px|dpi|pixel)?", re.I)
PSTUFE = re.compile(r"(?<![0-9A-Za-z])(1080|720|480|360|2160)\s?[pP](?![A-Za-z0-9])")


def klartext(html):
    t = re.sub(r"<[^>]+>", " ", html or "")
    return re.sub(r"\s+", " ", t.replace("&nbsp;", " ").replace("&times;", "×").replace("&amp;", "&"))


def native_zeilen(text):
    """Zeilenzahl der NATIVEN Auflösung laut Text, oder None. Zahlenpaare werden nach ihrer Umgebung eingeordnet: steht davor (±45 Zeichen) ein
    Eingangs-/Maximalwort, ist es keine native Auflösung. Kleinere Seite = Zeilen (hochkant geschriebene 240×320 zählen 240)."""
    t = klartext(text)
    kandidaten = []
    for m in PAAR.finditer(t):
        a, b = int(m.group(1)), int(m.group(2))
        if not (200 <= a <= 4000 and 200 <= b <= 4000):
            continue
        davor = re.split(r"[.;,]", t[max(0, m.start() - 45):m.start()])[-1]      # nur die eigene Teilaussage (ein «maximal» davor gehört zum Paar davor)
        kandidaten.append((min(a, b), bool(EINGANG.search(davor)), m.start()))
    nativ = [z for z, eingang, _ in kandidaten if not eingang]
    if nativ:
        return nativ[0]
    # keine Paare: «nativen 720p-Auflösung», «Auflösung von 720 P»
    for m in PSTUFE.finditer(t):
        davor = t[max(0, m.start() - 45):m.start()]
        if re.search(r"nativ", davor + t[m.end():m.end() + 25], re.I) and not EINGANG.search(davor):
            return int(m.group(1))
    return None


def behauptet(titel):
    """Höchste im Titel versprochene Zeilenzahl (0 = keine)."""
    return max([z for rx, z in WORTE if rx.search(titel or "")] or [0])


def streichen(titel, nativ=None):
    """Streicht Auflösungswörter samt Fugenwörtern und räumt Trennzeichen auf («… mit Full HD Auflösung», «… · 720p nativ», «, HD-Auflösung»).
    nativ = belegte native Zeilenzahl: nur Wörter, die MEHR versprechen, werden gestrichen («720p Full HD» → «720p»); ohne Beleg (None) alle."""
    t = titel
    for rx, z in WORTE:
        if nativ is not None and z <= nativ:
            continue
        w = rx.pattern
        t = re.sub(r"\s*(?:mit|in|und|&|·|–|—|-|,)?\s*" + w + r"\s*[-–]?\s*(?:aufl[öo]sung|bildqualit[äa]t|qualit[äa]t)\b", " ", t, flags=re.I)
        t = re.sub(r"\s*[·–—-]?\s*" + w + r"\s+nativ\b", " ", t, flags=re.I)
        t = rx.sub(" ", t)
    t = re.sub(r"\s{2,}", " ", t)
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r"(?:\s*[,·–—-]\s*)+$", "", t)
    t = re.sub(r"^\s*[,·–—-]\s*", "", t)
    t = re.sub(r"\s+[·–—-]\s+(?=[·–—-]\s)", " ", t)
    return t.strip(" ,·–—-")


def urteil(titel, text):
    """(Status, neuer Titel, Grund). Status: OK | STREICHEN | NICHT_BELEGT."""
    anspruch = behauptet(titel)
    if not anspruch:
        return "OK", titel, "kein Auflösungswort"
    nativ = native_zeilen(text)
    if nativ is None:
        return "NICHT_BELEGT", streichen(titel), f"Titel verspricht {anspruch} Zeilen, Text nennt keine native Auflösung"
    if anspruch <= nativ:
        return "OK", titel, f"Titel {anspruch} ≤ nativ {nativ} Zeilen"
    return "STREICHEN", streichen(titel, nativ), f"Titel verspricht {anspruch} Zeilen, nativ nur {nativ}"


Q = ('query($c:String){ products(first:100, after:$c, query:"status:active AND (projektor OR beamer OR projector OR heimkino)"){ pageInfo{hasNextPage endCursor} '
     'nodes{ id handle title descriptionHtml seo{title description} } } }')


def laden(gql):
    c, alle = None, []
    while True:
        r = gql(Q, {"c": c})["products"]
        alle += r["nodes"]
        if not r["pageInfo"]["hasNextPage"] or len(alle) > 2000:
            break
        c = r["pageInfo"]["endCursor"]
    return [p for p in alle if PRJ.search(p["title"]) and behauptet(p["title"])]


# Beschreibungs-Korrekturen: nur wo der Text selbst das falsche Wort als Eigenschaft nennt (Sätze wörtlich, je genau 1×; sonst wird nichts geändert)
BESCHREIBUNG = {
    "mini-projektor-1080p-yg300-kompakt-leicht-e96804": [("Der 1080p LED-Projektor kann über einen Powerbank betrieben werden", "Der LED-Projektor kann über eine Powerbank betrieben werden")],
    "ultra-hd-smart-projector-615600": [("diesem Ultra HD Smart Projector", "diesem Smart Projector"), ("Ultra HD-Auflösung von 1280 × 720 Pixeln", "Auflösung von 1280 × 720 Pixeln")],
    "720p-full-hd-mini-beamer-mit-autofokus-623700": [("Dieser tragbare Full HD Mini-Beamer", "Dieser tragbare 720p Mini-Beamer")],
}


def plan_bauen(produkte):
    plan = []
    for p in produkte:
        st, neu, grund = urteil(p["title"], p["descriptionHtml"])
        nativ = native_zeilen(p["descriptionHtml"])
        seo_alt = (p.get("seo") or {}).get("title") or ""
        seo_beschr = (p.get("seo") or {}).get("description") or ""     # ⚠️ Shopify ersetzt das ganze seo-Objekt: immer BEIDE Felder senden (Lehre 30.09.; am 02.12. beim ersten Lauf verletzt)
        seo_neu = streichen(seo_alt, nativ) if seo_alt and behauptet(seo_alt) and st != "OK" else seo_alt
        html_alt = p["descriptionHtml"] or ""
        html_neu, fehlt = html_alt, []
        if st != "OK":
            for alt, ers in BESCHREIBUNG.get(p["handle"], []):
                if html_neu.count(alt) == 1:
                    html_neu = html_neu.replace(alt, ers, 1)
                else:
                    fehlt.append(alt[:40])
        plan.append({"id": p["id"], "handle": p["handle"], "alt": p["title"], "neu": neu, "status": st, "grund": grund,
                     "seo_alt": seo_alt, "seo_neu": seo_neu, "seo_beschr": seo_beschr, "html_alt": html_alt if html_neu != html_alt else "", "html_neu": html_neu if html_neu != html_alt else "",
                     "text_fehlt": fehlt})
    return plan


M_UPD = ('mutation($i:ProductInput!){productUpdate(input:$i){product{id title seo{title}} userErrors{field message}}}')


def selbsttest():
    f = []
    faelle = [
        ("YG220 Projektor 1080P", "Die Auflösung von 480 * 272 und eine Projektionsgrösse von 24 bis 80 Zoll", "STREICHEN", "YG220 Projektor"),
        ("Mini-Projektor T300 HD 1080p für Home Office", "Auflösung beträgt 240×320, die maximale Auflösung 1920×1080", "STREICHEN", "Mini-Projektor T300 für Home Office"),
        ("Full HD Heimprojektor mit Screen Casting", "Auflösung (1920×1080) Helligkeit", "OK", "Full HD Heimprojektor mit Screen Casting"),
        ("Mini-Heimprojektor mit Full HD Auflösung", "Mit einer nativen Full HD Auflösung von 1920x1080p liefert", "OK", "Mini-Heimprojektor mit Full HD Auflösung"),
        ("Mini-Projektor 1080p YG300 – kompakt & leicht", "Der 1080p LED-Projektor kann über eine Powerbank betrieben werden", "NICHT_BELEGT", "Mini-Projektor YG300 – kompakt & leicht"),
        ("Android 4K Smart Full HD 3D Projektor", "Auflösung. Helligkeit", "NICHT_BELEGT", "Android Smart 3D Projektor"),
        ("Tragbarer Mini-Projektor mit WiFi · 720p nativ", "Mit einer nativen 720p-Auflösung (1280 × 720) und", "OK", "Tragbarer Mini-Projektor mit WiFi · 720p nativ"),
        ("Mini HD Projektor", "native Auflösung von 320*240 Pixeln und unterstützt 1080p", "STREICHEN", "Mini Projektor"),
        ("HD Office Mini Android WiFi Beamer", "Auflösung beträgt 1280x720p, wobei er auch 1920x1080p Inhalte unterstützt", "OK", "HD Office Mini Android WiFi Beamer"),
        ("Mini-Beamer YG300 HD", "Mit Stativ", "NICHT_BELEGT", "Mini-Beamer YG300"),
        ("Dream Sternenhimmel Projektor HD Laser", "Sternenhimmel", "NICHT_BELEGT", "Dream Sternenhimmel Projektor Laser"),
        ("Heimprojektor mit Zubehör", "Auflösung 1080p", "OK", "Heimprojektor mit Zubehör"),
        ("720p Full HD Mini-Beamer mit Autofokus", "Auflösung: 720P (1280x720) Leistung: 75W", "STREICHEN", "720p Mini-Beamer mit Autofokus"),
        ("Tragbarer Smart-Projektor P62, HD-Auflösung", "Smart", "NICHT_BELEGT", "Tragbarer Smart-Projektor P62"),
        ("Ultra HD Smart Projector", "Mit einer Auflösung von 720p und einer Helligkeit von 300 ANSI, Ultra HD-Auflösung von 1280 × 720 Pixeln", "STREICHEN", "Smart Projector"),
    ]
    for titel, text, soll_st, soll_neu in faelle:
        st, neu, grund = urteil(titel, text)
        if st != soll_st or (st != "OK" and neu != soll_neu):
            f.append(f"«{titel}»: {st} «{neu}» ({grund}) — erwartet {soll_st} «{soll_neu}»")
    if native_zeilen("Die maximale Auflösung 1920×1080, native Auflösung 800 x 480") != 480:
        f.append("native/max-Trennung")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print(f"Selbsttest OK ({len(faelle) + 1} Fälle)")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    if "--zurueck" in sys.argv:
        alt = json.load(open(VORHER, encoding="utf-8"))
        for e in alt:
            cur = gql('query($i:ID!){product(id:$i){title seo{title}}}', {"i": e["id"]})["product"]
            if cur["title"] != e["neu"]:
                print(f"  {e['handle']}: Titel ist nicht mehr der neue — übersprungen")
                continue
            print(f"  {e['handle']}: «{e['neu']}» → «{e['alt']}»" + ("" if scharf else "  (TROCKEN)"))
            if scharf:
                inp = {"id": e["id"], "title": e["alt"]}
                if e["seo_alt"] != e["seo_neu"]:
                    inp["seo"] = {"title": e["seo_alt"], "description": e.get("seo_beschr") or None}
                if e.get("html_alt"):
                    inp["descriptionHtml"] = e["html_alt"]
                r = gql(M_UPD, {"i": inp})["productUpdate"]
                if r["userErrors"]:
                    print("   userErrors", r["userErrors"])
        return 0
    produkte = laden(gql)
    plan = plan_bauen(produkte)
    if "--pruefen" in sys.argv:
        offen = [p for p in plan if p["status"] != "OK"]
        print(f"PROJEKTOR-TITEL: {'✓' if not offen else '⚠️'} {len(offen)} von {len(plan)} Projektor-Titeln mit Auflösungswort ohne Beleg"
              + (f" (z. B. {offen[0]['handle'][:40]})" if offen else ""))
        return 0
    for p in plan:
        zusatz = ("  + Beschreibung" if p["html_neu"] else "") + (f"  ⚠ Satz nicht gefunden: {p['text_fehlt']}" if p["text_fehlt"] else "")
        print(f"{p['status']:13s} {p['handle'][:42]:42s} «{p['alt']}» → «{p['neu']}»  [{p['grund']}]{zusatz}")
    os.makedirs("/tmp", exist_ok=True)
    json.dump(plan, open("/tmp/projektor_titel_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    zu = [p for p in plan if p["status"] != "OK" and p["neu"] != p["alt"]]
    print(f"\n{len(plan)} Titel mit Auflösungswort, davon {len(zu)} zu ändern ({sum(1 for p in plan if p['status'] == 'OK')} belegt).")
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    if len(zu) > MAX_AENDERUNGEN:
        print(f"PROJEKTOR-TITEL: {len(zu)} Änderungen auf einmal (Grenze {MAX_AENDERUNGEN}) — nichts geschrieben, von Hand prüfen")
        return 2
    os.makedirs(ORDNER, exist_ok=True)
    alt_liste = json.load(open(VORHER, encoding="utf-8")) if os.path.exists(VORHER) else []
    bekannt = {e["id"] for e in alt_liste}
    json.dump(alt_liste + [e for e in zu if e["id"] not in bekannt], open(VORHER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)   # erster alter Stand bleibt
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} projektor_titel_0312", flush=True)
    fehler = 0
    for p in zu:
        inp = {"id": p["id"], "title": p["neu"]}
        if p["seo_alt"] != p["seo_neu"]:
            inp["seo"] = {"title": p["seo_neu"], "description": p["seo_beschr"]}      # BEIDE Felder — sonst wird die Beschreibung gelöscht
        if p["html_neu"]:
            inp["descriptionHtml"] = p["html_neu"]
        r = gql(M_UPD, {"i": inp})["productUpdate"]
        ok = not r["userErrors"] and r["product"]["title"] == p["neu"]
        fehler += not ok
        print(f"  {'✓' if ok else '✗'} {p['handle'][:44]} → «{p['neu']}» {r['userErrors'] or ''}", flush=True)
    print(f"PROJEKTOR-TITEL: {len(zu) - fehler}/{len(zu)} geschrieben und zurückgelesen")
    print(f"FERTIG rc={0 if not fehler else 3} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return 0 if not fehler else 3


if __name__ == "__main__":
    sys.exit(main())
