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
  python3 automation/saison_wache.py --selbsttest

Ein Ausfall meldet «unklar», nie Schweigen.
"""
import datetime as dt
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAND = os.path.join(REPO, "dropship", "_saison_stand.json")
VORLAUF_TAGE = 21      # Betreiber-Auftrag: drei Wochen vor dem Anlass
ZU_SPAET_TAGE = 10     # weniger als 10 Tage vor dem Anlass kommt Direktversand (10–20 Werktage) nicht mehr an: keine «fällig»-Zeile
RUECKBAU_TAGE = 10     # so lange nach dem Anlass meldet die Wache «Rückbau offen»
SCHRITTE = ("kollektion", "klaviyo", "metricool", "banner")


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
                out.append(f"SAISON-RÜCKBAU: {name} vorbei seit {(heute - d).days} T — zurück: banner, anlass_kollektionen.json-Eintrag, Sortierung (Muster Black Week)")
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


def erledigt(key, paare):
    stand = lade_stand()
    e = stand.setdefault(key, {})
    for p in paare:
        k, _, v = p.partition("=")
        e[k] = v or True
    with open(STAND, "w", encoding="utf-8") as f:
        json.dump(stand, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(f"{key}: {e}")


def selbsttest():
    fehler = []

    def gleich(name, ist, soll):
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
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print("SELBSTTEST OK (13 Prüfungen)")
    return 0


def main(argv):
    heute = dt.datetime.now(dt.timezone.utc).date()
    if "--selbsttest" in argv:
        return selbsttest()
    if "--liste" in argv:
        liste(heute)
        return 0
    if "--erledigt" in argv:
        i = argv.index("--erledigt")
        erledigt(argv[i + 1], argv[i + 2:])
        return 0
    try:
        for z in zeilen(heute):
            print(z)
    except Exception as e:  # noqa: BLE001 — Ausfall meldet «unklar», nie Schweigen
        print(f"SAISON: unklar ({type(e).__name__}: {str(e)[:80]})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
