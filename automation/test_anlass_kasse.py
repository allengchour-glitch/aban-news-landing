#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_anlass_kasse.py — die Kassen-Regel der Anlass-Wache (kassen_fenster / kassen_letzter_bestelltag) gegen die Wirklichkeit (08.12.2026, Prüfer-Befund 1).

WARUM: Der Datumstext auf Band und Satz darf nur versprechen, was Produktseite und Kasse zeigen (UWG Art. 3 Abs. 1 lit. b; Hausregel «dasselbe Datum an jeder Stelle»). Die Wache rechnet das
Lieferfenster der Schweizer-Lager-Ware darum selbst nach. Diese Datei prüft die Nachbildung auf zwei Wegen:

  python3 automation/test_anlass_kasse.py          # OFFLINE: die Orakel-Tabelle (gemessene Fenster: Kasse am 02.12., Produktseite live am 08.12. 11:15 sowie unmittelbar vor/nach dem Bestellschluss 11:59/12:00, Prüfer-Messungen)
  python3 automation/test_anlass_kasse.py --live   # zusätzlich: liest die ECHTE Liquid-Rechnung aus dem Live-Theme (nur lesen), rendert sie mit Ruby-Liquid zu 2'496 gefälschten
                                                   # Uhrzeiten (stündlich + 59 Min. vor dem Bestellschluss, 25.11.2026–15.01.2027, Feiertage und Wochenenden dabei) und vergleicht
                                                   # Zeitpunkt für Zeitpunkt mit kassen_fenster(). Gemessen 08.12.2026: 2496 verglichen, 0 Abweichungen.

FEINSCHLIFF 08.12.2026 nachmittags (Prüfer-Mangel 3): die Rechnung steht in VIER Live-Dateien — den drei Produktvorlagen (product.json, product.lxszene.json, product.viele-varianten.json) und dem Warenkorb
(cart.json). --live liest alle vier, verlangt jedes Zeilenstück der Regel in jeder davon und vergleicht den Rechenkern der drei Produktvorlagen Byte für Byte (der kürzeste Liquid-Block steht unverändert in den
beiden anderen; product.json trägt ihn nur zusätzlich in einer Geschenkkarten-Hülle). Die Vergleichslogik (kassen_pruefung) ist reine Funktion und wird OFFLINE mit gebauten Vorlagen geprüft.

Exit 0 = grün · 1 = Abweichung · 3 = --live nicht prüfbar (kein Ruby/Liquid-Gem, kein Netz) — dann gilt NUR die Tabelle. Vor dem Freigeben einer Zusage (frei: true) und am Stichtag laufen lassen:
hat jemand die Kasse umgestellt, zeigt das die Abweichung, bevor ein falsches Datum auf der Seite steht.
"""
import ast
import datetime as dt
import importlib
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
D = dt.date

# (Schweizer Zeit des Bestellens, Transit (min, max), erwartetes Fenster, Quelle) — GEMESSEN, nicht aus dem Code der Wache
ORAKEL = [
    (dt.datetime(2026, 12, 8, 11, 15), (1, 2), (D(2026, 12, 10), D(2026, 12, 11)), "Produktseite Plüsch Alligator (CH-Lager), live gemessen am 08.12.2026 11:15 Schweizer Zeit: «10. Dez. – 11. Dez.»"),
    (dt.datetime(2026, 12, 8, 1, 2), (1, 2), (D(2026, 12, 10), D(2026, 12, 11)), "dropship/_seite_kasse_fenster.json, Stand 08.12. 00:02 UTC: CH-Lager «10.12.–11.12.» (Seite = Kasse)"),
    (dt.datetime(2026, 12, 8, 11, 59), (1, 2), (D(2026, 12, 10), D(2026, 12, 11)),
     "Produktseite Plüsch Alligator live gemessen 08.12.2026, Abruf vor 11:59:52 Schweizer Zeit (10:59:52 UTC): «10. Dez. – 11. Dez.» — kurz VOR dem Bestellschluss"),
    (dt.datetime(2026, 12, 8, 12, 0), (1, 2), (D(2026, 12, 11), D(2026, 12, 14)),
     "Produktseite Plüsch Alligator live gemessen 08.12.2026, Abruf nach 12:00:04 Schweizer Zeit (11:00:04 UTC): «11. Dez. – 14. Dez.» — der Bestellschluss 12 Uhr in der echten Seite (Fenster springt über das Wochenende)"),
    (dt.datetime(2026, 12, 22, 10, 0), (1, 2), (D(2026, 12, 24), D(2026, 12, 28)), "Prüfer 08.12. (Kassen-Replik): Di 22.12. 10:00 → «24.–28. Dez.»"),
    (dt.datetime(2026, 12, 22, 16, 0), (1, 2), (D(2026, 12, 28), D(2026, 12, 29)), "Prüfer 08.12.: Di 22.12. 16:00 → «28.–29. Dez.»"),
    (dt.datetime(2026, 12, 21, 10, 0), (1, 2), (D(2026, 12, 23), D(2026, 12, 24)), "Prüfer 08.12.: Mo 21.12. vor 12 Uhr → «23.–24. Dez.»"),
    (dt.datetime(2026, 12, 2, 22, 1), (9, 19), (D(2026, 12, 17), D(2027, 1, 4)),
     "ECHTE KASSE am 02.12.2026 21:01 UTC (Asien-Tarif 9–19): «Standard Do., 17. Dez–Mo., 4. Jan» — belegt Feiertage (25.12., 1.1. zählen nicht) und den Bestellschluss in der Kasse selbst"),
    (dt.datetime(2026, 12, 8, 11, 39), (9, 19), (D(2026, 12, 22), D(2027, 1, 7)), "Produktseite Direktversand live gemessen 08.12.2026 11:39 Schweizer Zeit: «22. Dez. – 7. Jan.»"),
]

RUBY = r'''# Rendert die ECHTE Liquid-Rechnung der Produktseite (Block lux_delivery) zu gefälschten Uhrzeiten (Schweizer Zeit). Aufruf: ruby orakel.rb <liquid> <zeiten.txt> [tags]
require 'liquid'
ENV['TZ'] = 'Europe/Zurich'
Encoding.default_external = Encoding::UTF_8
class << Time
  alias_method :__orig_now, :now
  def now; $FAKE_NOW || __orig_now; end
end
tpl = Liquid::Template.parse(File.read(ARGV[0], encoding: 'UTF-8'), error_mode: :lax)
tags = (ARGV[2] || 'fortura,ch-lager,profil-ch-lager').split(',')
File.readlines(ARGV[1], chomp: true).each do |z|
  next if z.strip.empty?
  m = z.match(/(\d+)-(\d+)-(\d+)T(\d+):(\d+)/)
  $FAKE_NOW = Time.new(m[1].to_i, m[2].to_i, m[3].to_i, m[4].to_i, m[5].to_i, 0)
  ctx = { 'closest' => { 'product' => { 'tags' => tags, 'id' => 1, 'gift_card?' => false, 'description' => '', 'available' => true,
            'selected_or_first_available_variant' => { 'available' => true, 'inventory_management' => 'shopify', 'inventory_policy' => 'deny', 'inventory_quantity' => 50 } } },
          'product' => { 'price_min' => 1500 }, 'shop' => { 'metafields' => { 'luxe' => {} } },
          'localization' => { 'country' => { 'iso_code' => 'CH' } }, 'request' => { 'locale' => { 'iso_code' => 'de' } } }
  out = tpl.render(ctx)
  mm = out.match(/voraussichtlich <strong>(\d+)\. (\S+) &ndash; (\d+)\. (\S+)<\/strong>/)
  puts "#{z}\t" + (mm ? "#{mm[1]}\t#{mm[2]}\t#{mm[3]}\t#{mm[4]}" : "KEIN-TREFFER")
end
'''
MON = ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."]


def tabelle(m):
    """Die Orakel-Tabelle → [(ok, Text)]."""
    out = []
    for t, transit, soll, quelle in ORAKEL:
        ist = m.kassen_fenster(t.date(), t.hour, transit)
        out.append((ist == soll, f"{t:%d.%m.%Y %H:%M} Transit {transit}: {ist[0]}–{ist[1]} (erwartet {soll[0]}–{soll[1]}) · {quelle}"))
    return out


PRODUKTVORLAGEN = ("templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json")


def liquid_bloecke(text, m):
    """Die Liquid-Texte mit der Kassen-Rechnung (Marken lx_von + LUX-KASSENDATUM) in einer Vorlagen-Datei (JSON mit Kommentarkopf) → [str]. Kein lesbares JSON → ValueError."""
    _, j = m.json_teile(text)
    treffer = []

    def suche(x):
        if isinstance(x, dict):
            for v in x.values():
                suche(v)
        elif isinstance(x, list):
            for v in x:
                suche(v)
        elif isinstance(x, str) and "lx_von" in x and "LUX-KASSENDATUM" in x:
            treffer.append(x)
    suche(j)
    return treffer


def kassen_pruefung(inhalte, m):
    """inhalte {Dateiname: Dateitext} der vier Live-Dateien (m.KASSEN_DATEIEN) → [Probleme] (leer = in Ordnung).
    (a) jedes Zeilenstück der Regel (m.KASSEN_REGEL_TEILE) steht in JEDER der vier Dateien;
    (b) jede Produktvorlage trägt genau EINEN Liquid-Block mit der Rechnung, und der kürzeste der drei steht Byte für Byte in den beiden anderen — der Rechenkern ist in allen drei Vorlagen derselbe
        (product.json trägt ihn nur zusätzlich in einer Geschenkkarten-Hülle)."""
    probleme = []
    for d in m.KASSEN_DATEIEN:
        if d not in inhalte:
            probleme.append(f"{d}: Datei nicht gelesen (fehlt im Live-Theme?)")
            continue
        fehlen = [t for t in m.KASSEN_REGEL_TEILE if t not in inhalte[d]]
        if fehlen:
            probleme.append(f"{d}: {len(fehlen)} von {len(m.KASSEN_REGEL_TEILE)} Zeilenstücken der Regel fehlen")
    bloecke = {}
    for d in PRODUKTVORLAGEN:
        if d not in inhalte:
            continue
        try:
            b = liquid_bloecke(inhalte[d], m)
        except ValueError as e:
            probleme.append(f"{d}: kein lesbares JSON ({str(e)[:60]})")
            continue
        if len(b) != 1:
            probleme.append(f"{d}: {len(b)} Liquid-Blöcke mit der Kassen-Rechnung (erwartet genau 1)")
            continue
        bloecke[d] = b[0]
    if len(bloecke) == len(PRODUKTVORLAGEN):
        # Referenz = der Block, der in den MEISTEN Produktvorlagen Byte für Byte vorkommt (bei Gleichstand der kürzeste): so trägt die abweichende Vorlage das Problem, nicht die ordentlichen.
        steht_in = {d: sum(1 for b2 in bloecke.values() if b in b2) for d, b in bloecke.items()}
        ref = max(bloecke, key=lambda d: (steht_in[d], -len(bloecke[d])))
        if steht_in[ref] == 1:
            probleme.append("die drei Produktvorlagen haben keinen gemeinsamen Rechenkern (" + ", ".join(bloecke) + ")")
        else:
            for d, b in bloecke.items():
                if bloecke[ref] not in b:
                    probleme.append(f"{d}: der Rechenkern weicht von den anderen Produktvorlagen ab (Referenz: {ref})")
    return probleme


def kern_proben(m):
    """kassen_pruefung() OFFLINE gegen gebaute Vorlagen → [(ok, Text)]. Jeder Fall nennt die Datei, die das Problem trägt (Mangel 3: product.json allein genügte nicht)."""
    teile = " ".join(m.KASSEN_REGEL_TEILE)
    kern = "{%- comment -%} KERN {%- endcomment -%}LUX-KASSENDATUM lx_von " + teile
    huelle = "{%- if closest.product.gift_card? -%}Geschenkkarte{%- else -%}" + kern + "{%- endif -%}"

    def vorlage(*liquid):       # die Liquid-Texte enthalten weder Anführungszeichen noch Rückstriche noch Zeilenumbrüche (hier geprüft) → ohne json-Modul als JSON-Text einsetzbar
        assert not any(c in l for l in liquid for c in '"\\\n'), "Testvorlage nicht JSON-tauglich"
        return '/* kopf */\n{"sections":{"main":{"blocks":{' + ",".join('"b%d":{"settings":{"custom_liquid":"%s"}}' % (i, l) for i, l in enumerate(liquid)) + "}}}}"
    ok = {"templates/product.json": vorlage(huelle), "templates/product.lxszene.json": vorlage(kern), "templates/product.viele-varianten.json": vorlage(kern), "templates/cart.json": teile}
    ohne = lambda text, teil: text.replace(teil, "")  # noqa: E731
    faelle = [
        ("alles in Ordnung (product.json mit Geschenkkarten-Hülle)", ok, lambda p: p == []),
        ("Zeilenstück fehlt NUR im Warenkorb → ein Problem, das cart.json nennt", dict(ok, **{"templates/cart.json": ohne(teile, m.KASSEN_REGEL_TEILE[6])}),
         lambda p: len(p) == 1 and "templates/cart.json" in p[0]),
        ("Zeilenstück fehlt NUR in product.lxszene.json → Problem nennt diese Datei", dict(ok, **{"templates/product.lxszene.json": vorlage(ohne(kern, m.KASSEN_REGEL_TEILE[3]))}),
         lambda p: [x.split(":")[0] for x in p] == ["templates/product.lxszene.json", "templates/product.lxszene.json"] and "Zeilenstücke" in p[0] and "Rechenkern" in p[1]),
        ("Zeilenstück fehlt NUR in product.viele-varianten.json → Problem nennt diese Datei", dict(ok, **{"templates/product.viele-varianten.json": vorlage(ohne(kern, m.KASSEN_REGEL_TEILE[0]))}),
         lambda p: [x.split(":")[0] for x in p] == ["templates/product.viele-varianten.json", "templates/product.viele-varianten.json"] and "Zeilenstücke" in p[0] and "Rechenkern" in p[1]),
        ("Rechenkern einer Vorlage weicht ab (alle Zeilenstücke da) → ein Problem, das diese Vorlage nennt", dict(ok, **{"templates/product.viele-varianten.json": vorlage(kern.replace("KERN", "ANDERS"))}),
         lambda p: len(p) == 1 and "product.viele-varianten.json" in p[0] and "Rechenkern" in p[0]),
        ("Rechenkern von product.json weicht ab → ein Problem, das product.json nennt", dict(ok, **{"templates/product.json": vorlage(huelle.replace("KERN", "ANDERS"))}),
         lambda p: len(p) == 1 and "templates/product.json" in p[0] and "Rechenkern" in p[0]),
        ("drei verschiedene Rechenkerne → «kein gemeinsamer Rechenkern»", dict(ok, **{"templates/product.lxszene.json": vorlage(kern.replace("KERN", "X1")), "templates/product.viele-varianten.json": vorlage(kern.replace("KERN", "X2"))}),
         lambda p: len(p) == 1 and "keinen gemeinsamen Rechenkern" in p[0]),
        ("zwei Blöcke in einer Vorlage → Problem «2 Liquid-Blöcke»", dict(ok, **{"templates/product.lxszene.json": vorlage(kern, kern)}),
         lambda p: any("product.lxszene.json" in x and "2 Liquid-Blöcke" in x for x in p)),
        ("kein Block in einer Vorlage → Problem «0 Liquid-Blöcke»", dict(ok, **{"templates/product.lxszene.json": vorlage("nichts")}),
         lambda p: any("product.lxszene.json" in x and "0 Liquid-Blöcke" in x for x in p) and any("Zeilenstücke" in x for x in p)),
        ("eine Datei fehlt im Live-Theme → Problem «nicht gelesen»", {k: v for k, v in ok.items() if k != "templates/cart.json"},
         lambda p: len(p) == 1 and "templates/cart.json" in p[0] and "nicht gelesen" in p[0]),
        ("kaputtes JSON in einer Vorlage → Problem «kein lesbares JSON»", dict(ok, **{"templates/product.lxszene.json": "{kaputt"}),
         lambda p: any("product.lxszene.json" in x and "kein lesbares JSON" in x for x in p)),
    ]
    out = []
    for name, inhalte, bedingung in faelle:
        p = kassen_pruefung(inhalte, m)
        out.append((bool(bedingung(p)), f"kassen_pruefung: {name} → {p}"))
    return out


DATEIEN_OHNE_TOTE_IMPORTE = ("anlass_lieferzeit_wache.py", "test_anlass_lauf.py", "test_anlass_kasse.py", "weihnachten_banner_0312.py")


def ungenutzte_importe(pfad):
    """Namen, die eine Python-Datei importiert und nirgends benutzt (Prüfer-Nit 08.12.2026: `import json` in dieser Datei) → [Name]. Reine AST-Prüfung (kein pyflakes nötig)."""
    baum = ast.parse(open(pfad, encoding="utf-8").read())
    namen = {}
    for k in ast.walk(baum):
        if isinstance(k, ast.Import):
            for a in k.names:
                namen[(a.asname or a.name).split(".")[0]] = k.lineno
        elif isinstance(k, ast.ImportFrom):
            for a in k.names:
                if a.name != "*":
                    namen[a.asname or a.name] = k.lineno
    benutzt = {n.id for n in ast.walk(baum) if isinstance(n, ast.Name)}
    return sorted(n for n in namen if n not in benutzt)


def import_proben():
    """Keine toten Importe in den vier Dateien der Anlass-Wache → [(ok, Text)]."""
    out = []
    for name in DATEIEN_OHNE_TOTE_IMPORTE:
        tot = ungenutzte_importe(os.path.join(HIER, name))
        out.append((tot == [], f"keine ungenutzten Importe in {name} → {tot}"))
    return out


def live(m):
    """→ (Rückgabecode, Meldung). Liest die Live-Dateien mit der Kassen-Rechnung (m.KASSEN_DATEIEN: drei Produktvorlagen + Warenkorb), prüft sie (kassen_pruefung), rendert den Block der product.json
    mit Ruby-Liquid und vergleicht mit kassen_fenster()."""
    inhalte = {}
    try:
        gql = m._gql()
        from main_theme import gid
        theme = gid(frisch=True)
        for d in m.KASSEN_DATEIEN:
            r = gql('query($id:ID!,$f:[String!]){theme(id:$id){files(filenames:$f, first:1){nodes{body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"id": theme, "f": [d]})
            nodes = r["theme"]["files"]["nodes"]
            if nodes:                                   # eine Datei, die es nicht gibt, meldet kassen_pruefung()
                inhalte[d] = nodes[0]["body"]["content"]
    except Exception as e:  # noqa: BLE001
        return 3, f"NICHT PRÜFBAR: Live-Theme nicht lesbar ({type(e).__name__}: {str(e)[:80]})"
    probleme = kassen_pruefung(inhalte, m)
    if probleme:
        return 1, "Kassen-Rechnung in den Live-Dateien: " + " | ".join(probleme)
    if not shutil.which("ruby"):
        return 3, "NICHT PRÜFBAR: kein ruby (die vier Dateien selbst sind geprüft und in Ordnung)"
    if subprocess.run(["ruby", "-e", "require 'liquid'"], capture_output=True).returncode != 0:
        return 3, "NICHT PRÜFBAR: Ruby-Gem «liquid» fehlt (gem install liquid; die vier Dateien selbst sind geprüft und in Ordnung)"
    treffer = liquid_bloecke(inhalte["templates/product.json"], m)       # genau einer (kassen_pruefung hat es verlangt); der Rechenkern ist in den drei Vorlagen derselbe
    ordner = tempfile.mkdtemp(prefix="anlass_kasse_")
    try:
        liq, zeiten, rb = (os.path.join(ordner, n) for n in ("lux_delivery.liquid", "zeiten.txt", "orakel.rb"))
        open(liq, "w", encoding="utf-8").write(treffer[0])
        open(rb, "w", encoding="utf-8").write(RUBY)
        tage = [D(2026, 11, 25) + dt.timedelta(days=i) for i in range((D(2027, 1, 15) - D(2026, 11, 25)).days + 1)]
        punkte = [dt.datetime(t.year, t.month, t.day, h, mi) for t in tage for h in range(24) for mi in (0, 59)]
        open(zeiten, "w", encoding="utf-8").write("\n".join(p.strftime("%Y-%m-%dT%H:%M") for p in punkte) + "\n")
        p = subprocess.run(["ruby", rb, liq, zeiten], capture_output=True, text=True, timeout=300)
        if p.returncode != 0:
            return 3, f"NICHT PRÜFBAR: Ruby-Lauf scheiterte: {p.stderr[:120]}"
        zeilen = [z.split("\t") for z in p.stdout.splitlines() if z.strip()]
        if len(zeilen) != len(punkte):
            return 1, f"Ruby lieferte {len(zeilen)} statt {len(punkte)} Zeilen"
        abw = []
        for z in zeilen:
            t = dt.datetime.strptime(z[0], "%Y-%m-%dT%H:%M")
            von, bis = m.kassen_fenster(t.date(), t.hour)
            soll = [str(von.day), MON[von.month - 1], str(bis.day), MON[bis.month - 1]]
            if z[1:5] != soll:
                abw.append(f"{z[0]}: Liquid {z[1:5]} ≠ kassen_fenster {soll}")
        msg = f"{len(zeilen)} Zeitpunkte mit der ECHTEN Liquid-Rechnung verglichen, {len(abw)} Abweichungen"
        return (1, msg + " · " + " | ".join(abw[:5])) if abw else (0, msg + f" · alle {len(m.KASSEN_REGEL_TEILE)} Zeilenstücke der Regel stehen in allen {len(m.KASSEN_DATEIEN)} Live-Dateien "
                                                                  f"({', '.join(d.split('/')[-1] for d in m.KASSEN_DATEIEN)}), der Rechenkern der drei Produktvorlagen ist gleich")
    finally:
        shutil.rmtree(ordner, ignore_errors=True)


def main(argv):
    m = importlib.import_module("anlass_lieferzeit_wache")
    rc = 0
    for ok, text in tabelle(m) + kern_proben(m) + import_proben():
        print(("  OK   " if ok else "  FEHL ") + text)
        rc |= 0 if ok else 1
    if "--live" in argv:
        r, msg = live(m)
        print(("  OK   " if r == 0 else "  FEHL " if r == 1 else "  --   ") + "LIVE: " + msg)
        rc = rc or r
    print("KASSEN-REGEL-TEST:", {0: "OK", 1: "FEHLER", 3: "NUR TABELLE (--live nicht prüfbar)"}.get(rc, rc))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
