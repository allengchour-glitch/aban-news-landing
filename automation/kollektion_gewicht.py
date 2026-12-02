#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kollektion_gewicht.py — Wächter «Luft der grossen Kollektionsseiten bis zur Googlebot-Grenze» (02.12.2026, Runde «weiter»).

ANLASS: Journal 02.12. («STARTSEITEN-GEWICHT: das Dauer-Rot war das Menü» und «Seitengewicht Kollektionen»). Das Menü im Header (Desktop-
Mega-Menü + mobiler Drawer, rund 1'477 Links, rund 557 KB) steht auf JEDER Seite. Googlebot liest laut Google-Doku nur die ersten 2 MiB
(unkomprimiert, startseite_gewicht.GOOGLEBOT_LIMIT); was dahinter liegt — Fussleiste, Rechtstexte-Links, im schlimmsten Fall die letzten
Produktkarten — fehlt der Indexierung. Nur die Startseite hatte einen Gewichts-Wächter; die Kategorie-Bauten (kategorien_anlegen,
schmuck_/rucksaecke_/mode_menue, menue_unterkat_ordnen) lassen das Menü aber weiter wachsen.

GEMESSEN 02.12. 14:05 UTC (iPhone-Kennung, frisch gerendert, processing 0.8–1.8 s): Fussleiste ab Byte schuhe 1'731'591 (Luft bis 2 MiB 365 KB),
elektronik-technik 1'815'206 (281 KB), beauty-pflege 1'778'280 (318 KB), damen-mode 1'427'198 (669 KB). Je Menüeintrag zwei Renderings
(Desktop + Drawer) à ~377 B je Link → rund 0.75 KB; auf elektronik-technik passen bis zum Ziel noch rund 178 Einträge.

WAS ER TUT (nur lesen): curl mit iPhone-Kennung über den Proxy, vier Seiten mit 6 s Pause (serielle Abrufe löst die Cloudflare-
Challenge aus, CLAUDE.md/Journal 02.12.). Pro Seite: Gesamtgrösse, Byte-Position der Fussleiste, Kopf (Menü) in KB und Links.
⚠️ wenn eine Fussleiste hinter WARN_FUSS (= startseite_gewicht.ZIEL_FUSS 1'950'000, Luft ≈ 147 KB) beginnt. Nicht messbar zählt NICHT:
«Challenge» (Antwort < MIN_BYTES, die Cloudflare-Seite ist ~13 KB) und «Cache» (server-timing processing fehlt oder < 100 ms = alte
Bot-Cache-Kopie unserer IP, CLAUDE.md 19.08.). Verlauf: dropship/_kollektion_gewicht.tsv.

WAS DIE ⚠️ BEDEUTET: Das Menü darf nicht weiter wachsen, bevor es schlanker ist — Optionen (Desktop-Menü als <template>, Section-
Rendering-API, 3. Ebene kürzen) in dropship/STARTSEITE-MENUE-GEWICHT-2026-12-02.md; Entscheid beim Betreiber (Navigation).

  python3 automation/kollektion_gewicht.py              misst, druckt START / Zeile / FERTIG, schreibt den Verlauf
  python3 automation/kollektion_gewicht.py --selbsttest
"""
import datetime as dt
import os
import re
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import startseite_gewicht as sg  # noqa: E402

REPO = os.path.dirname(HIER)
LEDGER = os.path.join(REPO, "dropship", "_kollektion_gewicht.tsv")
SEITEN = ("schuhe", "elektronik-technik", "beauty-pflege", "damen-mode")
LIMIT = sg.GOOGLEBOT_LIMIT      # 2'097'152
WARN_FUSS = sg.ZIEL_FUSS        # 1'950'000: die Fussleiste muss VOR dem Googlebot-Schnitt mit Luft stehen
MIN_BYTES = 300_000             # kürzer ist keine Kollektionsseite (Cloudflare-Challenge ~13 KB, Fehlerseite)
CACHE_MS = 100                  # processing darunter = Bot-Cache-Kopie unserer IP
PAUSE_S = 6


def holen(handle):
    r = subprocess.run(["curl", "-s", "-A", sg.UA, "-D", "-", "--max-time", "90", f"https://luxestyle.ch/collections/{handle}"],
                       capture_output=True)
    roh = r.stdout.decode("utf-8", "replace")
    kopf, _, html = roh.partition("\r\n\r\n")
    while kopf.startswith("HTTP/") and html.startswith("HTTP/"):      # Proxy-CONNECT / Weiterleitungen
        kopf, _, html = html.partition("\r\n\r\n")
    m = re.search(r"processing;dur=([\d.]+)", kopf)
    return html, (float(m.group(1)) if m else None)


def bewerten(handle, html, proc):
    """Reine Funktion → Messwerte einer Seite. status: ok | cache | challenge."""
    z = sg.zaehlen(html)
    e = {"handle": handle, "bytes": z["bytes"], "fuss": z["fuss"], "kopf_bytes": z["kopf_bytes"], "kopf_links": z["kopf_links"],
         "karten": z["karten"], "proc": proc, "luft": LIMIT - z["fuss"], "warn": False}
    if z["bytes"] < MIN_BYTES:
        e["status"] = "challenge"
    elif proc is None or proc < CACHE_MS:
        e["status"] = "cache"
    else:
        e["status"] = "ok"
        e["warn"] = z["fuss"] > WARN_FUSS
    return e


def eintraege_bis_warn(fuss, kopf_bytes, kopf_links):
    """Wie viele Menüeinträge (je zwei Renderings à Kopf-Bytes/Kopf-Links) passen noch, bis die Fussleiste hinter WARN_FUSS beginnt."""
    if not kopf_links:
        return 0
    je_eintrag = 2 * kopf_bytes / kopf_links
    return max(0, int((WARN_FUSS - fuss) // je_eintrag))


def kurz(e):
    if e["status"] != "ok":
        return f"{e['handle']} nicht messbar ({e['status']})"
    return f"{e['handle']} Fuss {e['fuss'] / 1e6:.2f} M · Luft {e['luft'] // 1000} KB" + (" ⚠️" if e["warn"] else "")


def zeile(erg):
    ok = [e for e in erg if e["status"] == "ok"]
    if not ok:
        return f"KOLLEKTION-GEWICHT: nicht messbar ({', '.join(e['status'] for e in erg)}) — zählt nicht"
    warn = [e for e in ok if e["warn"]]
    eng = min(ok, key=lambda e: e["luft"])
    n = eintraege_bis_warn(eng["fuss"], eng["kopf_bytes"], eng["kopf_links"])
    s = (f"KOLLEKTION-GEWICHT: {'⚠️ ' if warn else ''}" + " · ".join(kurz(e) for e in erg)
         + f" · Menü-Kopf {eng['kopf_bytes'] // 1000} KB / {eng['kopf_links']} Links"
         + f" · engste Seite {eng['handle']}: noch ≈ {n} Menüeinträge bis Fussleiste > {WARN_FUSS / 1e6:.2f} M (Googlebot 2 MiB)")
    if warn:
        s += (" · ⚠️ Menü schlanker machen, bevor weitere Kategorien ins Menü kommen "
              "(dropship/STARTSEITE-MENUE-GEWICHT-2026-12-02.md)")
    return s


def ledger_zeile(jetzt, e):
    return "\t".join([jetzt, e["handle"], e["status"], str(e["bytes"]), str(e["fuss"]), str(e["luft"]), str(e["kopf_bytes"]),
                      str(e["kopf_links"]), str(e["karten"]), "" if e["proc"] is None else f"{e['proc']:.0f}"])


def verlauf_schreiben(erg):
    jetzt = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    neu = not os.path.exists(LEDGER)
    with open(LEDGER, "a", encoding="utf-8") as f:
        if neu:
            f.write("# zeit\thandle\tstatus\tbytes\tfuss\tluft_bis_2MiB\tkopf_bytes\tkopf_links\tkarten\tproc_ms  (kollektion_gewicht.py, 02.12.2026)\n")
        for e in erg:
            f.write(ledger_zeile(jetzt, e) + "\n")


# ───────────────────────────── Selbsttest ─────────────────────────────

def _html(fuss, gesamt, links=1477):
    """Gebaute Seite: Kopf mit `links` Links, Fussleiste exakt ab Byte `fuss`, Gesamtgrösse `gesamt` (nur ASCII → Bytes = Zeichen)."""
    vor = "<html><body><header>" + '<a href="/collections/x">x</a>' * links + "</header><main>"
    mitte = "x" * (fuss - len(vor) - len("</main>"))
    s = vor + mitte + "</main><footer>f</footer>"
    return s + "y" * (gesamt - len(s))


def pruefungen(f):
    """Gibt (fehlgeschlagene Fälle, Anzahl Fälle) zurück. `f` = Namensraum mit bewerten/zeile/eintraege_bis_warn/ledger_zeile."""
    bad, n = [], [0]

    def ok(name, bedingung):
        n[0] += 1
        if not bedingung:
            bad.append(name)

    a = f["bewerten"]("elektronik-technik", _html(1_815_206, 1_970_000), 1790.0)
    ok("ok-Seite: Status", a["status"] == "ok")
    ok("ok-Seite: Fussleiste exakt", a["fuss"] == 1_815_206)
    ok("ok-Seite: Luft 281946", a["luft"] == 281_946)
    ok("ok-Seite: keine Warnung", a["warn"] is False)
    ok("Grenze genau 1'950'000: keine Warnung", f["bewerten"]("x", _html(1_950_000, 2_050_000), 900.0)["warn"] is False)
    ok("Grenze 1'950'001: Warnung", f["bewerten"]("x", _html(1_950_001, 2_050_000), 900.0)["warn"] is True)
    c = f["bewerten"]("x", _html(2_000_000, 2_100_000), 50.0)
    ok("Cache (50 ms): Status cache", c["status"] == "cache")
    ok("Cache zählt nicht (keine Warnung trotz Fuss 2.0 M)", c["warn"] is False)
    ok("Header fehlt: Cache", f["bewerten"]("x", _html(1_815_206, 1_970_000), None)["status"] == "cache")
    ch = f["bewerten"]("x", "<html>" + "c" * 13_000 + "</html>", 800.0)
    ok("Challenge (13 KB): Status", ch["status"] == "challenge")
    ok("Challenge zählt nicht", ch["warn"] is False)
    ok("Menü-Budget 178 Einträge", f["eintraege_bis_warn"](1_815_206, 557_000, 1477) == 178)
    ok("Menü-Budget nie negativ", f["eintraege_bis_warn"](2_000_000, 557_000, 1477) == 0)
    z_ok = f["zeile"]([a])
    ok("Zeile: ohne ⚠️ wenn alles unter der Grenze", "⚠️" not in z_ok)
    ok("Zeile: nennt Luft 281 KB", "Luft 281 KB" in z_ok)
    ok("Zeile: nennt Einträge-Budget", "noch ≈ " in z_ok and "Menüeinträge" in z_ok)
    z_w = f["zeile"]([a, f["bewerten"]("schuhe", _html(1_960_000, 2_060_000), 900.0)])
    ok("Zeile: ⚠️ vorn bei Warnung", z_w.startswith("KOLLEKTION-GEWICHT: ⚠️"))
    ok("Zeile: nennt die Warn-Seite", "schuhe Fuss 1.96 M" in z_w)
    z_n = f["zeile"]([c, ch])
    ok("Zeile: nur nicht Messbares → keine ⚠️", "⚠️" not in z_n and "nicht messbar" in z_n)
    row = f["ledger_zeile"]("2026-12-02T14:05Z", a).split("\t")
    ok("Verlaufszeile: 10 Spalten", len(row) == 10)
    ok("Verlaufszeile: Fussleiste in Spalte 5", row[4] == "1815206")
    return bad, n[0]


def _mutiere(src, alt, neu):
    assert src.count(alt) == 1, f"Mutante «{alt}» kommt {src.count(alt)}× vor (muss genau 1× vorkommen)"
    i = src.index(alt)
    zeilenanfang = src.rfind("\n", 0, i) + 1
    assert not src[zeilenanfang:i].lstrip().startswith("#"), f"Mutante «{alt}» liegt in einem Kommentar"
    return src.replace(alt, neu, 1)


def selbsttest():
    namen = ("bewerten", "zeile", "eintraege_bis_warn", "ledger_zeile")
    echt = {k: globals()[k] for k in namen}
    bad, faelle = pruefungen(echt)
    if bad:
        print("SELBSTTEST kollektion_gewicht: FEHLER " + "; ".join(bad))
        return 1
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    # Die Suchtexte der Mutanten stehen hier in Stücken, damit sie als zusammenhängender Text NUR im echten Code vorkommen
    # (sonst fände _mutiere sie zweimal: einmal im Code, einmal in dieser Liste).
    mutanten = [
        ("Grenze > zu >=", ('e["warn"] = z["fuss"] ', '> WARN_FUSS'), 'e["warn"] = z["fuss"] >= WARN_FUSS'),
        ("Cache-Vergleich gedreht", ("proc is None or ", "proc < CACHE_MS"), "proc is None or proc > CACHE_MS"),
        ("Challenge-Grenze weg", ('if z["bytes"] ', '< MIN_BYTES:'), 'if z["bytes"] < 0:'),
        ("Luft-Vorzeichen", ('"luft": LIMIT ', '- z["fuss"], "warn": False}'), '"luft": z["fuss"] - LIMIT, "warn": False}'),
        ("Menü-Rendering einfach statt doppelt", ("je_eintrag = 2 ", "* kopf_bytes / kopf_links"), "je_eintrag = 1 * kopf_bytes / kopf_links"),
        ("Budget darf negativ werden", ("return max(0, int(", "(WARN_FUSS - fuss) // je_eintrag))"), "return int((WARN_FUSS - fuss) // je_eintrag)"),
        ("Cache/Challenge dürfen warnen", ('"luft": LIMIT - z["fuss"], ', '"warn": False}'), '"luft": LIMIT - z["fuss"], "warn": z["fuss"] > WARN_FUSS}'),
        ("⚠️ immer in der Zeile", ("{'⚠️ ' ", "if warn else ''}"), "{'⚠️ '}"),
    ]
    erkannt = 0
    for name, teile, neu in mutanten:
        ns = {"__name__": "mutant", "__file__": os.path.abspath(__file__)}
        exec(compile(_mutiere(src, "".join(teile), neu), "mutant", "exec"), ns)
        if pruefungen({k: ns[k] for k in namen})[0]:
            erkannt += 1
        else:
            print(f"  MUTANT ÜBERLEBT: {name}")
    if erkannt != len(mutanten):
        print(f"SELBSTTEST kollektion_gewicht: FEHLER — {erkannt}/{len(mutanten)} Mutanten erkannt")
        return 1
    print(f"SELBSTTEST kollektion_gewicht: OK ({faelle} Fälle, {erkannt}/{len(mutanten)} Mutanten erkannt)")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    print(f"START kollektion_gewicht {dt.datetime.now(dt.timezone.utc).strftime('%H:%M')}Z")
    erg = []
    for i, h in enumerate(SEITEN):
        if i:
            time.sleep(PAUSE_S)
        try:
            html, proc = holen(h)
            erg.append(bewerten(h, html, proc))
        except Exception as ex:   # eine Seite fällt aus → die anderen zählen weiter
            erg.append({"handle": h, "status": f"fehler:{type(ex).__name__}", "bytes": 0, "fuss": 0, "kopf_bytes": 0, "kopf_links": 0,
                        "karten": 0, "proc": None, "luft": 0, "warn": False})
    print(zeile(erg))
    try:
        verlauf_schreiben(erg)
    except OSError as ex:
        print(f"KOLLEKTION-GEWICHT: Verlauf nicht geschrieben ({ex})")
    print(f"FERTIG rc={1 if any(e['warn'] for e in erg) else 0} kollektion_gewicht")
    return 0


if __name__ == "__main__":
    sys.exit(main())
