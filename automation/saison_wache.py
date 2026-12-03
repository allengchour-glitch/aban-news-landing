#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""saison_wache.py — Saison-Autopilot: Kalender der Schweizer Anlässe + «fällig»-Meldung (29.11.2026).

AUFTRAG (Betreiber «ja fix alles», Punkt 4 der PC-Sitzung): Drei Wochen vor jedem Anlass soll alles bereitstehen —
Kollektion mit SEO-Text aus Keywords (Search Console / OpenSEO / Semrush), Banner, Klaviyo-Kampagne als ENTWURF,
Metricool-Beiträge — und nach dem Anlass wieder zurückgebaut werden (Vorbild: Black Week).

WAS DIESES SKRIPT TUT: Es rechnet die Daten selbst (Ostern nach Gauss, Muttertag/Vatertag/Black Friday nach Wochentag,
Basler Fasnacht = Montag nach Aschermittwoch) und druckt in der Keepalive-Ampel EINE Zeile, nur wenn etwas fällig ist:
  SAISON: <Anlass> <Datum> (in n T) — Aufbau seit <Start> fällig, offen: kollektion, klaviyo, metricool, banner
  SAISON-RÜCKBAU: <Anlass> vorbei — zurück: banner, anlass_kollektionen.json-Eintrag, Sortierung
Es BAUT nichts selbst: die Sitzung, die die Zeile liest, baut (Skill `kategorien-nach-google`, `shopify-publizieren`) und
trägt Erledigtes in `dropship/_saison_stand.json` ein. Nichts geht ohne Freigabe an Kunden: Klaviyo nur als Entwurf,
Metricool nur nach den Hausregeln, Rabatte nur mit Betreiber-Ja (nie über 15 %).

  python3 automation/saison_wache.py              # Ampel-Zeile(n), schweigt wenn nichts fällig
  python3 automation/saison_wache.py --liste      # Kalender der nächsten 12 Monate mit Start-Tag und Stand
  python3 automation/saison_wache.py --erledigt silvester-2026 kollektion=silvester-neujahr klaviyo=ABC123
  python3 automation/saison_wache.py --reste black-week   # Live-Scan: steht der Anlass noch im Theme / in veröffentlichten Seiten / Kollektionen?
  python3 automation/saison_wache.py --selbsttest

ABNAHME DES RÜCKBAUS (02.12.2026): `--erledigt <anlass-jahr> rueckbau=ja` speichert nur noch, wenn der Live-Scan KEINE Reste findet
(Muster je Anlass in REST_MUSTER; `--trotzdem` setzt eine bewusste Ausnahme, z. B. eine Ratgeber-Seite, die bleiben soll).
Anlass: Der Black-Week-Rückbau vom 30.11. stand als «erledigt» (rueckbau=ja), und trotzdem steckte noch ein toter Hinweis-Block im Live-
Warenkorb-Snippet (hielt den Wächter «WARENKORB-VERSAND» zwei Tage auf ⚠️), und die Seite «Black Friday 2026: Die echten Premium-Deals»
war veröffentlicht (mit unbelegter Zusage «Box-Wert 3x höher als Preis»). Ein «erledigt», das niemand misst, ist eine Behauptung.

Ein Ausfall meldet «unklar», nie Schweigen.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAND = os.path.join(REPO, "dropship", "_saison_stand.json")
VORLAUF_TAGE = 21      # Betreiber-Auftrag: drei Wochen vor dem Anlass
ZU_SPAET_TAGE = 10     # weniger als 10 Tage vor dem Anlass kommt Direktversand (10–20 Werktage) nicht mehr an: keine «fällig»-Zeile
RUECKBAU_TAGE = 10     # so lange nach dem Anlass meldet die Wache «Rückbau offen»
SCHRITTE = ("kollektion", "klaviyo", "metricool", "banner")
# 03.12.2026 «weiter verb»: Der Rückbau-Live-Scan (alle Theme-Dateien + Seiten + Kollektionen) braucht ~3–4 Minuten, der Keepalive ruft die Wache aber
# mit `timeout 30` — jede Stunde stand «SAISON: unklar (Wache abgebrochen)» und der Rückbau wurde NIE nachgemessen. Darum: Zwischenspeicher + Messung im Hintergrund.
RESTE_CACHE = os.path.join(REPO, "dropship", "_saison_reste_cache.json")
RESTE_FRISCH_H = 6        # so lange gilt eine Rest-Messung als frisch; danach wird im Hintergrund neu gemessen (die alte Messung bleibt sichtbar)
RESTE_ALT_H = 36          # älter als das: nicht mehr als Ergebnis zeigen, nur «Messung läuft»
RESTE_SPERRE = "/tmp/saison_reste_messung.lock"
RESTE_SPERRE_MIN = 30     # so lange gilt eine gestartete Hintergrundmessung als laufend (danach darf eine neue starten)
# Rückbau-Befehle je Anlass (03.12.2026): die Zeile «SAISON-RÜCKBAU» nennt den Befehl, damit der Rückbau nicht an der Erinnerung hängt.
RUECKBAU_BEFEHL = {"weihnachten": "Ankündigungsleiste: SCHARF=1 python3 automation/weihnachten_banner_0312.py --zurueck"}


def ostern(jahr):
    """Ostersonntag (Gauss, gregorianisch)."""
    a, b, c = jahr % 19, jahr // 100, jahr % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    monat = (h + l - 7 * m + 114) // 31
    tag = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(jahr, monat, tag)


def nter_wochentag(jahr, monat, wochentag, n):
    """n-ter Wochentag (Mo=0 … So=6) des Monats."""
    d = dt.date(jahr, monat, 1)
    d += dt.timedelta(days=(wochentag - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def anlaesse(jahr):
    """[(id, Name, Datum)] — alle selbst berechnet. Handle-Vorschläge stehen in KOLLEKTION."""
    o = ostern(jahr)
    black_friday = nter_wochentag(jahr, 11, 3, 4) + dt.timedelta(days=1)   # Tag nach dem 4. Donnerstag
    return [
        ("dreikoenig", "Dreikönigstag", dt.date(jahr, 1, 6)),
        ("valentinstag", "Valentinstag", dt.date(jahr, 2, 14)),
        ("fasnacht", "Fasnacht (Basel, Montag nach Aschermittwoch)", o - dt.timedelta(days=41)),
        ("ostern", "Ostern", o),
        ("muttertag", "Muttertag", nter_wochentag(jahr, 5, 6, 2)),
        ("vatertag", "Vatertag", nter_wochentag(jahr, 6, 6, 1)),
        ("bundesfeier", "Bundesfeier", dt.date(jahr, 8, 1)),
        ("halloween", "Halloween", dt.date(jahr, 10, 31)),
        ("singles-day", "Singles Day", dt.date(jahr, 11, 11)),
        ("black-week", "Black Friday", black_friday),
        ("nikolaus", "Nikolaus", dt.date(jahr, 12, 6)),
        ("weihnachten", "Weihnachten (Heiligabend)", dt.date(jahr, 12, 24)),
        ("silvester", "Silvester", dt.date(jahr, 12, 31)),
    ]


# Vorhandene bzw. vorgesehene Kollektionen (Stand 29.11.2026, am Shop gemessen). «neu» = beim Aufbau anzulegen.
KOLLEKTION = {
    "silvester": "silvester-neujahr",          # existiert, 0 Produkte → füllen
    "fasnacht": "kostueme-fasnacht",           # existiert, 1807 Produkte
    "vatertag": "vatertag-2026-papa",          # Jahres-Kollektion, 9 Produkte
    "weihnachten": "weihnachten-2026",
    "halloween": "halloween",
    "black-week": "black-week",
}
# Such-Keywords als Startpunkt (am Aufbau-Tag gegen Search Console / OpenSEO / Semrush für CH/de-CH prüfen).
KEYWORDS = {
    "valentinstag": ["valentinstag geschenk", "geschenk für freundin", "geschenk für ihn valentinstag"],
    "fasnacht": ["fasnachtskostüm", "fasnacht kostüm damen", "kostüm fasnacht kinder"],
    "ostern": ["osterdeko", "ostergeschenke kinder", "osternest füllen"],
    "muttertag": ["muttertagsgeschenk", "geschenk für mama", "muttertag schmuck"],
    "vatertag": ["vatertagsgeschenk", "geschenk für papa"],
    "silvester": ["silvester deko", "silvester outfit damen", "partyzubehör silvester"],
    "dreikoenig": ["dreikönigskuchen deko", "krone kinder"],
}


# Woran man einen Anlass im Live-Shop erkennt (klein, ohne Umlaut-Tricks; «i»-Flag). Weihnachten fehlt bewusst: der Begriff steckt
# nach dem Anlass noch lange legitim im Sortiment — dort entscheidet der Rückbau-Plan, nicht ein Muster.
REST_MUSTER = {
    "black-week": r"black[\s\-]*(?:week|friday)|blackweek|cyber[\s\-]*monday",
    "valentinstag": r"valentin",
    "muttertag": r"muttertag",
    "vatertag": r"vatertag",
    "ostern": r"ostern\b|osterhas|osternest|osterei|ostergeschenk",
    "halloween": r"halloween",
    "singles-day": r"singles?[\s\-]*day",
    "nikolaus": r"nikolaus|samichlaus|schmutzli",
    "silvester": r"silvester|neujahr",
    "dreikoenig": r"dreikönig|dreikoenig",
    "fasnacht": r"fasnacht|fastnacht|karneval",
}
ONLINE_STORE = "gid://shopify/Publication/301970915713"


def finde(muster, theme, seiten, kollektionen):
    """Rein: [(Bereich, Name, Beleg)] — wo steht der Anlass noch? theme {datei: text}; seiten [{handle,title,body}] und
    kollektionen [{handle,title}] nur die VERÖFFENTLICHTEN (die Abfrage filtert). assets/ und locales/ zählen nicht (Skripte,
    Standard-Übersetzungen: nicht die Kundenfläche)."""
    rx = re.compile(muster, re.I)
    out = []
    for fn, c in sorted(theme.items()):
        if fn.startswith(("assets/", "locales/")):
            continue
        m = rx.search(c)
        if m:
            out.append(("theme", fn, c[max(0, m.start() - 40):m.end() + 60].replace("\n", " ")))
    for p in seiten:
        for feld in ("handle", "title", "body"):
            m = rx.search(p.get(feld) or "")
            if m:
                t = p.get(feld) or ""
                out.append(("seite", p["handle"], f"{feld}: " + t[max(0, m.start() - 40):m.end() + 60].replace("\n", " ")))
                break
    for k in kollektionen:
        for feld in ("handle", "title"):
            m = rx.search(k.get(feld) or "")
            if m:
                out.append(("kollektion", k["handle"], f"{feld}: {k.get(feld)}"))
                break
    return out


def rueckbau_erlaubt(reste, trotzdem=False):
    """Rein: darf «rueckbau» gespeichert werden? Nur ohne Reste — oder mit ausdrücklichem --trotzdem."""
    return (not reste) or bool(trotzdem)


def live_reste(aid):
    """Netz: holt Theme-Dateien, veröffentlichte Seiten und Kollektionen im Online Store und wendet finde() an."""
    if aid not in REST_MUSTER:
        return None
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kaufwille_zeile import gql
    from liefergebiet_text_wache import theme_dateien
    theme = theme_dateien()
    seiten, after = [], None
    while True:
        d = gql('query($a:String){pages(first:100,after:$a){pageInfo{hasNextPage endCursor} nodes{handle title body isPublished}}}', {"a": after})["pages"]
        seiten += [p for p in d["nodes"] if p["isPublished"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        after = d["pageInfo"]["endCursor"]
    kolls, after = [], None
    while True:
        d = gql('query($a:String,$p:ID!){collections(first:250,after:$a){pageInfo{hasNextPage endCursor} nodes{handle title publishedOnPublication(publicationId:$p)}}}',
                {"a": after, "p": ONLINE_STORE})["collections"]
        kolls += [k for k in d["nodes"] if k["publishedOnPublication"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        after = d["pageInfo"]["endCursor"]
    return finde(REST_MUSTER[aid], theme, seiten, kolls)


def zeige_reste(aid, reste):
    print(f"RESTE {aid}: {len(reste)} live" + ("" if reste else " — sauber"))
    for b, n, beleg in reste[:30]:
        print(f"  {b:<10} {n[:60]:<60} | {beleg[:110]}")


def cache_lesen(aid, jetzt, datei=None):
    """→ (reste|None, alter_h|None). Datei fehlt, kaputt oder ohne diesen Anlass = keine Messung."""
    try:
        with open(datei or RESTE_CACHE, encoding="utf-8") as f:
            e = json.load(f)[aid]
        zeit = dt.datetime.fromisoformat(e["zeit"])
        return [tuple(x) for x in e["reste"]], (jetzt - zeit).total_seconds() / 3600
    except Exception:  # noqa: BLE001
        return None, None


def cache_schreiben(aid, reste, jetzt, datei=None):
    datei = datei or RESTE_CACHE
    try:
        with open(datei, encoding="utf-8") as f:
            alles = json.load(f)
        if not isinstance(alles, dict):
            alles = {}
    except Exception:  # noqa: BLE001
        alles = {}
    alles[aid] = {"zeit": jetzt.replace(microsecond=0).isoformat(), "reste": [list(r) for r in reste]}
    tmp = datei + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(alles, f, ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(tmp, datei)


def _hintergrund(aid):
    """Startet `saison_wache.py --reste-messen <aid>` losgelöst (eigene Sitzung): überlebt das `timeout 30` des Keepalive."""
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "--reste-messen", aid], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True, close_fds=True)


def messung_starten(aid, sperre=None, jetzt_ts=None, start=None):
    """True = Hintergrundmessung gestartet; False = es läuft schon eine (Sperrdatei jünger als RESTE_SPERRE_MIN)."""
    sperre = sperre or RESTE_SPERRE
    ts = time.time() if jetzt_ts is None else jetzt_ts
    try:
        if ts - os.path.getmtime(sperre) < RESTE_SPERRE_MIN * 60:
            return False
    except OSError:
        pass
    try:
        with open(sperre, "w", encoding="utf-8") as f:
            f.write(str(int(ts)))
    except OSError:
        return False
    (start or _hintergrund)(aid)
    return True


def rest_zeilen(heute, scan=None, schnell=False, jetzt=None, auffrischen=None, cache_datei=None):
    """Zeilen für Anlässe, deren Rückbau schon als «ja» eingetragen ist, aber live noch Reste stehen — nur im Rückbau-Fenster
    (RUECKBAU_TAGE nach dem Anlass), damit der Live-Scan nicht dauerhaft läuft. Auch eine vor der Abnahme (02.12.2026) eingetragene
    Erledigung wird so nachgemessen.
    schnell=True (Aufruf aus dem Keepalive, `timeout 30`): scannt NIE selbst, liest den Zwischenspeicher und stösst bei Alter > RESTE_FRISCH_H
    (oder ohne Messung) die Messung im Hintergrund an."""
    scan = scan or live_reste
    stand = lade_stand()
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    out = []
    for aid, name, d in alle(heute):
        if d < heute <= d + dt.timedelta(days=RUECKBAU_TAGE) and aid in REST_MUSTER and stand.get(schluessel(aid, d), {}).get("rueckbau"):
            alter = None
            if schnell:
                reste, alter = cache_lesen(aid, jetzt, cache_datei)
                if reste is None or alter > RESTE_FRISCH_H:
                    (auffrischen or messung_starten)(aid)
                if reste is None or alter > RESTE_ALT_H:
                    out.append(f"SAISON-RÜCKBAU: {name} — Rest-Messung läuft im Hintergrund (Ergebnis mit dem nächsten Lauf)")
                    continue
            else:
                reste = scan(aid)
            if reste:
                out.append(f"SAISON-RÜCKBAU: {name} als erledigt eingetragen, aber live noch {len(reste)} Rest(e): "
                           + "; ".join(f"{b} {n}" for b, n, _ in reste[:4]) + f" — `python3 automation/saison_wache.py --reste {aid}`"
                           + (f" (gemessen vor {alter:.0f} h)" if alter is not None else ""))
    return out


def lade_stand():
    try:
        with open(STAND, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def schluessel(aid, datum):
    return f"{aid}-{datum.year}"


def alle(heute, monate=14):
    ende = heute + dt.timedelta(days=30 * monate)
    out = []
    for jahr in (heute.year - 1, heute.year, heute.year + 1):
        for aid, name, d in anlaesse(jahr):
            if heute - dt.timedelta(days=RUECKBAU_TAGE + 1) <= d <= ende:
                out.append((aid, name, d))
    return sorted(out, key=lambda x: x[2])


def offen(stand, aid, datum):
    e = stand.get(schluessel(aid, datum), {})
    # banner ist nur dort nötig, wo ein Banner vorgesehen ist: hier für alle grossen Anlässe, nicht für Dreikönig/Bundesfeier
    brauchen = [s for s in SCHRITTE if not (s == "banner" and aid in ("dreikoenig", "bundesfeier", "nikolaus"))]
    return [s for s in brauchen if not e.get(s)]


def zeilen(heute):
    stand = lade_stand()
    out = []
    for aid, name, d in alle(heute):
        start = d - dt.timedelta(days=VORLAUF_TAGE)
        e = stand.get(schluessel(aid, d), {})
        if start <= heute <= d - dt.timedelta(days=ZU_SPAET_TAGE):
            o = offen(stand, aid, d)
            if o:
                out.append(f"SAISON: {name} {d:%d.%m.%Y} (in {(d - heute).days} T) — Aufbau seit {start:%d.%m.} fällig, offen: {', '.join(o)}"
                           + (f" · Kollektion {KOLLEKTION[aid]}" if aid in KOLLEKTION else " · Kollektion neu"))
        elif d < heute <= d + dt.timedelta(days=RUECKBAU_TAGE):
            if e and not e.get("rueckbau"):
                out.append(f"SAISON-RÜCKBAU: {name} vorbei seit {(heute - d).days} T — zurück: banner, anlass_kollektionen.json-Eintrag, Sortierung (Muster Black Week)"
                           + (f" · {RUECKBAU_BEFEHL[aid]}" if aid in RUECKBAU_BEFEHL else ""))
    return out


def liste(heute):
    stand = lade_stand()
    print(f"Kalender ab {heute:%d.%m.%Y} (Vorlauf {VORLAUF_TAGE} T)")
    for aid, name, d in alle(heute):
        start = d - dt.timedelta(days=VORLAUF_TAGE)
        o = offen(stand, aid, d)
        zustand = ("erledigt" if not o and start <= heute else
                   "geplant" if heute < start else
                   "vorbei" if d < heute else
                   "zu spät für Direktversand" if o and (d - heute).days < ZU_SPAET_TAGE else "Aufbau fällig")
        print(f"  {d:%a %d.%m.%Y}  {name:<46} Start {start:%d.%m.}  {zustand}" + (f"  [{', '.join(o)}]" if o and start <= heute <= d else ""))
        if aid in KEYWORDS and start - dt.timedelta(days=10) <= heute <= d and zustand == "Aufbau fällig":
            print(f"      Keywords: {', '.join(KEYWORDS[aid])}")


def anlass_aus_key(key):
    """«black-week-2026» → «black-week» (Jahr am Ende abgeschnitten)."""
    return re.sub(r"-\d{4}$", "", key)


def erledigt(key, paare, trotzdem=False):
    ruck = [p for p in paare if p.partition("=")[0] == "rueckbau" and p.partition("=")[2].lower() not in ("", "nein", "0", "false")]
    if ruck:
        aid = anlass_aus_key(key)
        reste = live_reste(aid)
        if reste is None:
            print(f"(kein Rest-Muster für «{aid}» — Rückbau wird ohne Live-Scan gespeichert)")
        else:
            zeige_reste(aid, reste)
            if not rueckbau_erlaubt(reste, trotzdem):
                print(f"NICHT gespeichert: {len(reste)} Rest(e) live. Erst zurückbauen und erneut messen (`--reste {aid}`); "
                      "bleibt ein Treffer mit Absicht stehen (Ratgeber, Archiv), `--trotzdem` anhängen.")
                return 1
    stand = lade_stand()
    e = stand.setdefault(key, {})
    for p in paare:
        k, _, v = p.partition("=")
        e[k] = v or True
    with open(STAND, "w", encoding="utf-8") as f:
        json.dump(stand, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(f"{key}: {e}")
    return 0


def selbsttest():
    fehler = []
    zaehler = [0]

    def gleich(name, ist, soll):
        zaehler[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {ist} ≠ {soll}")
    gleich("Ostern 2026", ostern(2026), dt.date(2026, 4, 5))
    gleich("Ostern 2027", ostern(2027), dt.date(2027, 3, 28))
    gleich("Ostern 2028", ostern(2028), dt.date(2028, 4, 16))
    a26 = {a: d for a, _, d in anlaesse(2026)}
    a27 = {a: d for a, _, d in anlaesse(2027)}
    gleich("Basler Fasnacht 2026", a26["fasnacht"], dt.date(2026, 2, 23))
    gleich("Basler Fasnacht 2027", a27["fasnacht"], dt.date(2027, 2, 15))
    gleich("Muttertag 2026", a26["muttertag"], dt.date(2026, 5, 10))
    gleich("Muttertag 2027", a27["muttertag"], dt.date(2027, 5, 9))
    gleich("Vatertag 2026", a26["vatertag"], dt.date(2026, 6, 7))
    gleich("Black Friday 2026", a26["black-week"], dt.date(2026, 11, 27))
    gleich("Black Friday 2027", a27["black-week"], dt.date(2027, 11, 26))
    gleich("Muttertag ist Sonntag", a27["muttertag"].weekday(), 6)
    # Zeilenlogik: Silvester 2026 am 10.12. fällig, am 09.12. nicht, nach Erledigung still
    global STAND
    alt = STAND
    STAND = "/nonexistent/stand.json"
    try:
        gleich("09.12. still", [z for z in zeilen(dt.date(2026, 12, 9)) if "Silvester" in z], [])
        z = [z for z in zeilen(dt.date(2026, 12, 10)) if "Silvester" in z]
        gleich("10.12. fällig", len(z), 1)
        gleich("Zeile nennt Kollektion", "silvester-neujahr" in (z[0] if z else ""), True)
    finally:
        STAND = alt
    # Rückbau-Befehl für Weihnachten (03.12.2026): erscheint nach dem Fest, solange rueckbau fehlt — und nicht, wenn er eingetragen ist
    import tempfile as _tf
    _alt, _t = STAND, _tf.mkdtemp()
    try:
        STAND = os.path.join(_t, "stand.json")
        with open(STAND, "w", encoding="utf-8") as _f:
            json.dump({"weihnachten-2026": {"banner": "ja"}}, _f)
        _z = [z for z in zeilen(dt.date(2026, 12, 26)) if "Weihnachten" in z]
        gleich("Weihnachten nach dem Fest: Rückbau-Zeile mit Banner-Befehl", (len(_z), "weihnachten_banner_0312.py --zurueck" in (_z[0] if _z else "")), (1, True))
        with open(STAND, "w", encoding="utf-8") as _f:
            json.dump({"weihnachten-2026": {"banner": "ja", "rueckbau": "ja"}}, _f)
        gleich("Weihnachten: Rückbau eingetragen → still", [z for z in zeilen(dt.date(2026, 12, 26)) if "Weihnachten" in z], [])
        gleich("Rückbau-Befehl nur für Weihnachten (Black Week bleibt ohne)", "weihnachten_banner" in "".join(z for z in zeilen(dt.date(2026, 12, 1)) if "Black" in z), False)
    finally:
        STAND = _alt
        import shutil as _sh
        _sh.rmtree(_t, ignore_errors=True)
    # Rückbau-Abnahme (02.12.2026): Fälle aus dem echten Black-Week-Rückbau
    theme = {"snippets/cart-summary.liquid": "<div>...</div> {%- if d.title contains 'Black Week' -%} 🖤 Black-Week-Rabatt 15 % ist aktiv {%- endif -%}",
             "layout/theme.liquid": "<html>kein Anlass</html>", "assets/app.js": "var x='Black Friday';", "locales/de.json": '{"bf":"Black Friday"}'}
    seiten = [{"handle": "black-friday-2026-guide", "title": "Black Friday 2026: Die echten Premium-Deals", "body": "x"},
              {"handle": "versand", "title": "Versand", "body": "Lieferung in die Schweiz"},
              {"handle": "ratgeber", "title": "Ratgeber", "body": "Wann Cyber Monday sinnvoll ist"}]
    kolls = [{"handle": "black-week", "title": "Black Week"}, {"handle": "weihnachten-2026", "title": "Weihnachten"}]
    r = finde(REST_MUSTER["black-week"], theme, seiten, kolls)
    namen = {(b, n) for b, n, _ in r}
    gleich("Rest: Warenkorb-Snippet gefunden", ("theme", "snippets/cart-summary.liquid") in namen, True)
    gleich("Rest: Guide-Seite gefunden", ("seite", "black-friday-2026-guide") in namen, True)
    gleich("Rest: Cyber-Monday im Seitentext gefunden", ("seite", "ratgeber") in namen, True)
    gleich("Rest: Kollektion black-week gefunden", ("kollektion", "black-week") in namen, True)
    gleich("kein Rest: assets/ und locales/ zählen nicht", any(n.startswith(("assets/", "locales/")) for _, n, _ in r), False)
    gleich("kein Rest: unbeteiligte Seite/Datei/Kollektion", any(n in ("versand", "layout/theme.liquid", "weihnachten-2026") for _, n, _ in r), False)
    gleich("sauberer Shop → keine Reste", finde(REST_MUSTER["black-week"], {"layout/theme.liquid": "x"}, [], []), [])
    gleich("Abnahme verweigert bei Resten", rueckbau_erlaubt(r), False)
    gleich("Abnahme erlaubt ohne Reste", rueckbau_erlaubt([]), True)
    gleich("Abnahme erlaubt mit --trotzdem", rueckbau_erlaubt(r, trotzdem=True), True)
    gleich("Anlass aus Schlüssel", anlass_aus_key("black-week-2026"), "black-week")
    gleich("Anlass ohne Jahr bleibt", anlass_aus_key("silvester"), "silvester")
    gleich("Valentinstag-Muster trifft «Valentinstags-Geschenk»", bool(re.search(REST_MUSTER["valentinstag"], "Valentinstags-Geschenk", re.I)), True)
    gleich("Ostern-Muster trifft nicht «Österreich»", bool(re.search(REST_MUSTER["ostern"], "Österreich", re.I)), False)
    gleich("jeder Anlass der Tabelle hat ein gültiges Muster", all(re.compile(m) for m in REST_MUSTER.values()), True)
    # erledigt() end-to-end: Live-Scan untergeschoben, Stand in eine Wegwerf-Datei (nie die echte)
    import tempfile
    global live_reste   # STAND ist weiter oben in dieser Funktion schon als global erklärt
    alt_stand, alt_live = STAND, live_reste
    tmp = tempfile.mkdtemp()
    STAND = os.path.join(tmp, "stand.json")
    try:
        live_reste = lambda aid: [("theme", "snippets/cart-summary.liquid", "Black Week")]
        rc = erledigt("black-week-2026", ["banner=ja", "rueckbau=ja"])
        gleich("erledigt: Reste → Exit 1", rc, 1)
        gleich("erledigt: Reste → nichts gespeichert", os.path.exists(STAND), False)
        rc = erledigt("black-week-2026", ["banner=ja", "rueckbau=ja"], trotzdem=True)
        gleich("erledigt: --trotzdem speichert", (rc, lade_stand().get("black-week-2026", {}).get("rueckbau")), (0, "ja"))
        os.remove(STAND)
        live_reste = lambda aid: []
        rc = erledigt("black-week-2026", ["rueckbau=ja"])
        gleich("erledigt: sauber → gespeichert", (rc, lade_stand().get("black-week-2026", {}).get("rueckbau")), (0, "ja"))
        os.remove(STAND)
        live_reste = lambda aid: [("theme", "x", "y")]
        rc = erledigt("black-week-2026", ["banner=ja"])
        gleich("erledigt: andere Schritte brauchen den Scan nicht", (rc, lade_stand().get("black-week-2026", {}).get("banner")), (0, "ja"))
        os.remove(STAND)
        rc = erledigt("black-week-2026", ["rueckbau=nein"])
        gleich("erledigt: rueckbau=nein löst keinen Scan aus", rc, 0)
        # rest_zeilen: nachgemessene Erledigung (Black Friday 2026 = 27.11., Fenster bis 07.12.)
        with open(STAND, "w", encoding="utf-8") as f:
            json.dump({"black-week-2026": {"rueckbau": "ja"}}, f)
        mit = lambda aid: [("theme", "snippets/cart-summary.liquid", "Black Week")]
        z = rest_zeilen(dt.date(2026, 12, 2), scan=mit)
        gleich("rest_zeilen: Reste im Fenster → 1 Zeile", (len(z), "cart-summary" in (z[0] if z else "")), (1, True))
        gleich("rest_zeilen: sauber → still", rest_zeilen(dt.date(2026, 12, 2), scan=lambda aid: []), [])
        gleich("rest_zeilen: nach dem Fenster → still (kein Dauer-Scan)", rest_zeilen(dt.date(2026, 12, 20), scan=mit), [])
        gleich("rest_zeilen: letzter Fenstertag (Anlass + 10 T) → Zeile", len(rest_zeilen(dt.date(2026, 12, 7), scan=mit)), 1)
        gleich("rest_zeilen: Tag danach (Anlass + 11 T; alle() liefert ihn noch) → still", rest_zeilen(dt.date(2026, 12, 8), scan=mit), [])
        gleich("rest_zeilen: vor dem Anlass → still", rest_zeilen(dt.date(2026, 11, 20), scan=mit), [])
        with open(STAND, "w", encoding="utf-8") as f:
            json.dump({"black-week-2026": {"banner": "ja"}}, f)
        gleich("rest_zeilen: Rückbau nicht eingetragen → andere Zeile zuständig, hier still", rest_zeilen(dt.date(2026, 12, 2), scan=mit), [])
        os.remove(STAND)
        # 03.12.2026: schnelle Rückbau-Zeilen — Zwischenspeicher + Hintergrundmessung; der Keepalive-Aufruf scannt NIE selbst
        with open(STAND, "w", encoding="utf-8") as f:
            json.dump({"black-week-2026": {"rueckbau": "ja"}}, f)
        h_fenster, h_danach = dt.date(2026, 12, 2), dt.date(2026, 12, 20)
        jetzt = dt.datetime(2026, 12, 2, 12, 0, tzinfo=dt.timezone.utc)
        cdat, aufrufe = os.path.join(tmp, "reste.json"), []

        def boom(aid):
            raise AssertionError("schnell darf nie scannen")

        def schnell(heute=h_fenster):
            try:
                return rest_zeilen(heute, scan=boom, schnell=True, jetzt=jetzt, auffrischen=aufrufe.append, cache_datei=cdat)
            except AssertionError:
                return ["SCAN AUFGERUFEN"]
        z = schnell()
        gleich("schnell: ohne Messung → Hinweis + Messung angestossen, kein Scan", (len(z), "Hintergrund" in (z[0] if z else ""), aufrufe), (1, True, ["black-week"]))
        aufrufe.clear()
        cache_schreiben("black-week", [("theme", "snippets/cart-summary.liquid", "Black Week")], jetzt - dt.timedelta(hours=1), cdat)
        z = schnell()
        gleich("schnell: frische Messung mit Rest → Zeile mit Alter, keine neue Messung",
               (len(z), "cart-summary" in (z[0] if z else ""), "vor 1 h" in (z[0] if z else ""), aufrufe), (1, True, True, []))
        cache_schreiben("black-week", [], jetzt - dt.timedelta(hours=2), cdat)
        gleich("schnell: frisch + sauber → still, keine neue Messung", (schnell(), aufrufe), ([], []))
        cache_schreiben("black-week", [("theme", "x", "y")], jetzt - dt.timedelta(hours=8), cdat)
        z = schnell()
        gleich("schnell: 8 h alt → alte Zeile bleibt UND Messung angestossen", (len(z), "vor 8 h" in (z[0] if z else ""), aufrufe), (1, True, ["black-week"]))
        aufrufe.clear()
        cache_schreiben("black-week", [("theme", "x", "y")], jetzt - dt.timedelta(hours=40), cdat)
        z = schnell()
        gleich("schnell: älter als 36 h → nur «läuft im Hintergrund» + Messung", (len(z), "Hintergrund" in (z[0] if z else ""), aufrufe), (1, True, ["black-week"]))
        aufrufe.clear()
        with open(cdat, "w", encoding="utf-8") as f:
            f.write("{kaputt")
        z = schnell()
        gleich("schnell: kaputter Zwischenspeicher → wie ohne Messung", (len(z), aufrufe), (1, ["black-week"]))
        aufrufe.clear()
        gleich("schnell: nach dem Rückbau-Fenster → still, nichts angestossen", (schnell(h_danach), aufrufe), ([], []))
        cache_schreiben("black-week", [("a", "b", "c")], jetzt, cdat)
        cache_schreiben("halloween", [], jetzt, cdat)
        gleich("Zwischenspeicher: zweiter Anlass überschreibt den ersten nicht",
               (cache_lesen("black-week", jetzt, cdat)[0], cache_lesen("halloween", jetzt, cdat)[0]), ([("a", "b", "c")], []))
        gleich("Zwischenspeicher: unbekannter Anlass → keine Messung", cache_lesen("ostern", jetzt, cdat), (None, None))
        sp, starts, t0 = os.path.join(tmp, "sperre.lock"), [], time.time()
        gleich("Sperre: erste Messung startet", messung_starten("black-week", sperre=sp, jetzt_ts=t0, start=starts.append), True)
        gleich("Sperre: zweite innerhalb der Frist startet nicht", messung_starten("black-week", sperre=sp, jetzt_ts=t0 + 60, start=starts.append), False)
        gleich("Sperre: nach Ablauf darf eine neue starten",
               (messung_starten("black-week", sperre=sp, jetzt_ts=t0 + RESTE_SPERRE_MIN * 60 + 5, start=starts.append), starts), (True, ["black-week", "black-week"]))
        os.remove(STAND)
    finally:
        STAND, live_reste = alt_stand, alt_live
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK ({zaehler[0]} Prüfungen)")
    return 0


def main(argv):
    heute = dt.datetime.now(dt.timezone.utc).date()
    if "--selbsttest" in argv:
        return selbsttest()
    if "--liste" in argv:
        liste(heute)
        return 0
    if "--reste" in argv:
        aid = argv[argv.index("--reste") + 1] if len(argv) > argv.index("--reste") + 1 else ""
        try:
            reste = live_reste(anlass_aus_key(aid))
        except Exception as e:  # noqa: BLE001
            print(f"RESTE {aid}: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
        if reste is None:
            print(f"RESTE {aid}: kein Muster in REST_MUSTER ({', '.join(sorted(REST_MUSTER))})")
            return 2
        zeige_reste(anlass_aus_key(aid), reste)
        return 1 if reste else 0
    if "--reste-messen" in argv:   # Hintergrundmessung (von rest_zeilen(schnell=True) gestartet): Live-Scan → Zwischenspeicher, Sperre am Ende frei
        aid = anlass_aus_key(argv[argv.index("--reste-messen") + 1]) if len(argv) > argv.index("--reste-messen") + 1 else ""
        try:
            reste = live_reste(aid)
            if reste is not None:
                cache_schreiben(aid, reste, dt.datetime.now(dt.timezone.utc))
            rc = 0
        except Exception as e:  # noqa: BLE001
            print(f"RESTE {aid}: unklar ({type(e).__name__}: {str(e)[:80]})")
            rc = 1
        try:
            os.remove(RESTE_SPERRE)
        except OSError:
            pass
        return rc
    if "--erledigt" in argv:
        i = argv.index("--erledigt")
        rest = [a for a in argv[i + 2:] if a != "--trotzdem"]
        return erledigt(argv[i + 1], rest, trotzdem="--trotzdem" in argv)
    try:
        for z in zeilen(heute):
            print(z)
        for z in rest_zeilen(heute, schnell=True):
            print(z)
    except Exception as e:  # noqa: BLE001 — Ausfall meldet «unklar», nie Schweigen
        print(f"SAISON: unklar ({type(e).__name__}: {str(e)[:80]})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
