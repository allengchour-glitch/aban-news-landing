#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kollektion_intro_0312.py — Einleitungstext der Kollektionsseiten nicht mehr mitten im Satz abschneiden (03.12.2026, Top-Landeseiten-QA, Befunde b5a-2…b5a-6).

BEFUND (Prüfer, 5 von 10 gesichteten Kollektionen; eigene Messung an allen 1'748 Kollektionen): die Einleitung unter dem Titel («lx-welten__lead») kürzt den ersten Absatz der Beschreibung mit
`truncatewords: 24` — bei 476 Kollektionen (27 %) steht darum ein abgebrochener Satz mit «...» («…macht die Deko aus:...», «…und in...», «Wähle, für...»). Betroffen u. a. die grossen
Seiten damen-mode, beauty-pflege, elektronik-gadgets, neu-eingetroffen, die Weihnachts- und Geschenk-Kollektionen.

WAS ES TUT:
  1. neues Snippet `snippets/lx-intro-kuerzen.liquid`: gibt höchstens `grenze` (24) Wörter aus, aber nur ganze Sätze (Trennung an «. »); ist schon der erste Satz länger, gilt er bis `maximum` (48) Wörter ganz,
     erst darüber wird hart mit « …» gekürzt (5 von 476 Kollektionen).
  2. `sections/lx-collection-welten.liquid`: der Block, der `lx_intro` aus dem Beschreibungstext holt, merkt sich den Rohtext in `lx_roh` und ruft nach dem Capture das Snippet auf;
     ein von Hand gesetzter `section.settings.intro` bleibt unberührt (wie vorher: nur wenn `lx_intro` leer ist).
  Reihenfolge beim Schreiben: erst das Snippet, dann der Abschnitt (nie ein hängender Verweis). Rückbau: Abschnitt zurück, dann Snippet löschen.

  python3 automation/kollektion_intro_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/kollektion_intro_0312.py      # sichern, schreiben (md5-Fenster), zurücklesen
  SCHARF=1 python3 automation/kollektion_intro_0312.py --zurueck
  python3 automation/kollektion_intro_0312.py --pruefen     # eine Zeile «KOLLEKTION-INTRO: …» (nur lesen)
  python3 automation/kollektion_intro_0312.py --selbsttest  # ohne Netz (Anker, Idempotenz, Rückweg, Fail-closed, Referenz-Nachbau des Snippets)

Rückweg ohne Skript: theme_backup/sections__lx-collection-welten.liquid.vor-intro-0312 per themeFilesUpsert zurückschreiben, danach snippets/lx-intro-kuerzen.liquid löschen.
"""
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-INTRO-KUERZEN-0312"
SEK = "sections/lx-collection-welten.liquid"
SNIP = "snippets/lx-intro-kuerzen.liquid"
SICH = os.path.join(REPO, "theme_backup", "sections__lx-collection-welten.liquid.vor-intro-0312")
FIXTURE = os.path.join(REPO, "dropship", "kollektion-intro-0312", "fixture_block_vorher.txt")
GRENZE, MAXIMUM = 24, 48

SNIPPET = """{%- comment -%}
  """ + MARKER + """: kürzt einen Einleitungstext auf ganze Sätze (03.12.2026).
  text: Klartext · grenze: Wunschlänge in Wörtern · maximum: Obergrenze, wenn schon der erste Satz länger ist (darüber: harte Kürzung mit « …»).
  Ersetzt `truncatewords: 24`, das Sätze mitten im Wort-Strom abgeschnitten hat. Ausgabe ohne Umbrüche; der Aufrufer escaped.
{%- endcomment -%}
{%- assign lx_k_t = text | strip -%}
{%- assign lx_k_w = lx_k_t | split: ' ' -%}
{%- if lx_k_w.size <= grenze -%}
  {{- lx_k_t -}}
{%- else -%}
  {%- assign lx_k_satz = lx_k_t | split: '. ' -%}
  {%- assign lx_k_out = '' -%}
  {%- assign lx_k_n = 0 -%}
  {%- assign lx_k_k = 0 -%}
  {%- for lx_k_s in lx_k_satz -%}
    {%- assign lx_k_sn = lx_k_s | split: ' ' | size -%}
    {%- assign lx_k_nn = lx_k_n | plus: lx_k_sn -%}
    {%- if lx_k_k > 0 and lx_k_nn > grenze -%}
      {%- break -%}
    {%- endif -%}
    {%- assign lx_k_out = lx_k_out | append: lx_k_s | append: '. ' -%}
    {%- assign lx_k_n = lx_k_nn -%}
    {%- assign lx_k_k = lx_k_k | plus: 1 -%}
  {%- endfor -%}
  {%- if lx_k_k == lx_k_satz.size -%}
    {%- assign lx_k_out = lx_k_t -%}
  {%- endif -%}
  {%- if lx_k_n > maximum -%}
    {{- lx_k_t | truncatewords: grenze, ' …' -}}
  {%- else -%}
    {{- lx_k_out | strip -}}
  {%- endif -%}
{%- endif -%}
"""

# (Anker, Ersatz) — jeder Anker steht im Original genau einmal
EINGRIFFE = [
    ("  assign lx_intro = section.settings.intro\n  capture lx_quick_navigation\n",
     "  assign lx_intro = section.settings.intro\n  # " + MARKER + ": Rohtext des ersten Absatzes; gekürzt wird nach dem Capture (Kommentare im liquid-Tag nur in eigener Zeile)\n  assign lx_roh = ''\n  capture lx_quick_navigation\n"),
    ("        elsif lx_intro == blank and lx_part contains '<p>'\n          unless lx_part contains '<p><a '\n          assign lx_intro = lx_part | strip_html | strip | replace: '&amp;', '&' | replace: '&nbsp;', ' ' | truncatewords: 24\n          endunless\n",
     "        elsif lx_intro == blank and lx_roh == blank and lx_part contains '<p>'\n          unless lx_part contains '<p><a '\n          assign lx_roh = lx_part | strip_html | strip | replace: '&amp;', '&' | replace: '&nbsp;', ' '\n          endunless\n"),
    ("      if lx_intro == blank and collection.description != blank\n        assign lx_intro = collection.description | strip_html | strip | replace: '&amp;', '&' | truncatewords: 24\n      endif\n    endunless\n  endcapture\n  assign lx_quick_navigation = lx_quick_navigation | strip\n",
     "      if lx_intro == blank and lx_roh == blank and collection.description != blank\n        assign lx_roh = collection.description | strip_html | strip | replace: '&amp;', '&'\n      endif\n    endunless\n  endcapture\n"
     "  # " + MARKER + ": ganze Sätze statt truncatewords: 24 (siehe snippets/lx-intro-kuerzen.liquid)\n"
     "  if lx_intro == blank and lx_roh != blank\n    capture lx_kurz\n      render 'lx-intro-kuerzen', text: lx_roh, grenze: " + str(GRENZE) + ", maximum: " + str(MAXIMUM) + "\n    endcapture\n    assign lx_intro = lx_kurz | strip\n  endif\n"
     "  assign lx_quick_navigation = lx_quick_navigation | strip\n"),
]


def patchen(inhalt):
    """(Text, Meldung). Idempotent; ValueError, wenn die Anker nicht genau einmal stehen oder halb gepatcht ist."""
    if MARKER in inhalt:
        for a, b in EINGRIFFE:
            if b not in inhalt:
                raise ValueError("Marker vorhanden, aber nicht jede erwartete Einfügung (halb gepatcht oder von Hand geändert)")
        return inhalt, ""
    for i, (a, b) in enumerate(EINGRIFFE, 1):
        if inhalt.count(a) != 1:
            raise ValueError(f"Anker {i} steht {inhalt.count(a)}× (erwartet 1)")
    for a, b in EINGRIFFE:
        inhalt = inhalt.replace(a, b, 1)
    return inhalt, "eingefügt"


def entpatchen(inhalt):
    if MARKER not in inhalt:
        return inhalt, ""
    for i, (a, b) in enumerate(EINGRIFFE, 1):
        if inhalt.count(b) != 1:
            raise ValueError(f"Rückbau: Einfügung {i} steht {inhalt.count(b)}× (erwartet 1) — von Hand geändert?")
    for a, b in EINGRIFFE:
        inhalt = inhalt.replace(b, a, 1)
    return inhalt, "entfernt"


def kuerzen_referenz(text, grenze=GRENZE, maximum=MAXIMUM):
    """Python-Nachbau des Snippets (Zeichen für Zeichen dieselbe Logik) — für die Selbstprüfung und die Messung an allen Kollektionen."""
    t = text.strip()
    if len(t.split(" ")) <= grenze:
        return t
    satz = t.split(". ")
    out, n, k = "", 0, 0
    for s in satz:
        sn = len(s.split(" "))
        nn = n + sn
        if k > 0 and nn > grenze:
            break
        out += s + ". "
        n, k = nn, k + 1
    if k == len(satz):
        out = t
    if n > maximum:
        w = t.split(" ")
        return " ".join(w[:grenze]) + " …"
    return out.strip()


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
            f.append(f"{name}: kein Fehler (ValueError erwartet)")
        except ValueError:
            pass
    orig = open(FIXTURE, encoding="utf-8").read()
    gleich("Fixture ungepatcht", MARKER in orig, False)
    for i, (a, b) in enumerate(EINGRIFFE, 1):
        gleich(f"Anker {i} genau einmal", orig.count(a), 1)
    neu, m = patchen(orig)
    gleich("Einfügen meldet", m, "eingefügt")
    gleich("kein «| truncatewords: 24» mehr im Code", "| truncatewords: 24" in neu, False)
    gleich("Snippet wird aufgerufen", "render 'lx-intro-kuerzen', text: lx_roh, grenze: 24, maximum: 48" in neu, True)
    gleich("Marker mindestens zweimal (Init + Aufruf)", neu.count(MARKER) >= 2, True)
    neu2, m2 = patchen(neu)
    gleich("zweiter Lauf: nichts zu tun", (m2, neu2 == neu), ("", True))
    zur, mz = entpatchen(neu)
    gleich("Rückweg meldet", mz, "entfernt")
    gleich("Rückweg = Original (Byte für Byte)", zur == orig, True)
    gleich("Rückweg zweimal: nichts zu tun", entpatchen(zur), (orig, ""))
    wirft("Anker fehlt", lambda: patchen(orig.replace(EINGRIFFE[1][0], "x\n")))
    wirft("Anker doppelt", lambda: patchen(orig + EINGRIFFE[0][0]))
    wirft("halb gepatcht", lambda: patchen(orig.replace(EINGRIFFE[0][0], EINGRIFFE[0][1])))
    wirft("Einfügung von Hand geändert → Rückbau verweigert", lambda: entpatchen(neu.replace("lx_roh == blank and lx_part", "lx_part")))
    # Struktur der Liquid-Schlüsselwörter im Block: jedes if/unless/for/capture hat sein Ende
    for kw, ende in (("capture", "endcapture"), ("unless", "endunless"), ("for", "endfor")):
        a = len(re.findall(r"^\s*" + kw + r"\b", neu, re.M))
        b = len(re.findall(r"^\s*" + ende + r"\b", neu, re.M))
        gleich(f"Block ausgeglichen: {kw}/{ende}", a, b)
    ifs = len(re.findall(r"^\s*if\b", neu, re.M))
    gleich("Block ausgeglichen: if/endif", ifs, len(re.findall(r"^\s*endif\b", neu, re.M)))
    # Snippet: Tags ausgeglichen
    gleich("Snippet if/endif", len(re.findall(r"\{%-?\s*if\b", SNIPPET)), len(re.findall(r"\{%-?\s*endif\b", SNIPPET)))
    gleich("Snippet for/endfor", len(re.findall(r"\{%-?\s*for\b", SNIPPET)), len(re.findall(r"\{%-?\s*endfor\b", SNIPPET)))
    gleich("Snippet enthält Marker, break, truncatewords mit Auslassung", (MARKER in SNIPPET, "{%- break -%}" in SNIPPET, "truncatewords: grenze, ' …'" in SNIPPET), (True, True, True))
    gleich("Snippet ohne ß", "ß" in SNIPPET, False)
    # Referenz-Nachbau
    kurz = "Alles für den Winter."
    gleich("kurzer Text bleibt", kuerzen_referenz(kurz), kurz)
    z = "Erster Satz mit einigen Wörtern hier. Zweiter Satz folgt gleich danach auch noch. Dritter Satz kommt noch dazu und ist länger als erwartet, damit es reicht."
    gleich("Sätze: nur ganze Sätze innerhalb der Grenze", kuerzen_referenz(z, 16, 40), "Erster Satz mit einigen Wörtern hier. Zweiter Satz folgt gleich danach auch noch.")
    lang1 = "Entdecke " + " ".join(["wort"] * 70) + "."
    gleich("erster Satz zu lang (> Maximum): harte Kürzung mit «…»", kuerzen_referenz(lang1, 24, 48).endswith(" …"), True)
    gleich("harte Kürzung hat genau 24 Wörter vor «…»", len(kuerzen_referenz(lang1, 24, 48).split(" ")) - 1, 24)
    mittel = "Entdecke " + " ".join(["wort"] * 35) + " am Schluss."
    gleich("erster Satz 37 Wörter (≤ Maximum): ganz", kuerzen_referenz(mittel, 24, 48), mittel)
    gleich("nie «...» (drei Punkte) am Ende", "..." in kuerzen_referenz(lang1, 24, 48), False)
    mehr = "Satz eins ist kurz. Satz zwei ist auch kurz. " + " ".join(["wort"] * 30) + " ende."
    gleich("erster Satz passt, zweiter auch, dritter nicht", kuerzen_referenz(mehr, 24, 48), "Satz eins ist kurz. Satz zwei ist auch kurz.")
    gleich("endet nie mitten im Satz (Zeichen am Schluss)", re.search(r"[.!?…]$", kuerzen_referenz(z, 16, 40)) is not None, True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, name):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": [name]})["theme"]["files"]["nodes"]
    if not nd:
        return None, None
    return nd[0]["body"]["content"], nd[0]["checksumMd5"]


def schreiben(th, name, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {name}: {r['userErrors']}")


def loeschen(th, name):
    r = _gql()("mutation($id:ID!,$f:[String!]!){themeFilesDelete(themeId:$id,files:$f){deletedThemeFiles{filename} userErrors{field message}}}", {"id": th, "f": [name]})["themeFilesDelete"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors löschen {name}: {r['userErrors']}")


def warten_bis(th, name, pruefung):
    for _ in range(8):
        time.sleep(2.5)
        c, md5 = lesen(th, name)
        if pruefung(c):
            return True, md5
    return False, md5


def zeile():
    from main_theme import gid
    th = gid()
    s, _ = lesen(th, SEK)
    n, _ = lesen(th, SNIP)
    return f"KOLLEKTION-INTRO: Abschnitt {'gepatcht' if s and MARKER in s else 'Original'} · Snippet {'da' if n else 'fehlt'}" + (" ⚠️ halb eingebaut" if bool(s and MARKER in s) != bool(n) else "")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            print(zeile())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"KOLLEKTION-INTRO: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    from main_theme import gid
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    raw, md5_0 = lesen(th, SEK)
    if raw is None:
        print("ABBRUCH: Abschnitt live nicht lesbar"); return 3
    try:
        neu, meld = (entpatchen if zur else patchen)(raw)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed): {e}"); return 3
    snip_live, _ = lesen(th, SNIP)
    print(f"{SEK}: md5 {md5_0} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen) · Snippet live: {'ja' if snip_live else 'nein'}")
    if not meld and (zur or snip_live == SNIPPET):
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt"); return 0
    if not zur and not os.path.exists(SICH):
        open(SICH, "w", encoding="utf-8").write(raw)
        print("Sicherung:", os.path.relpath(SICH, REPO))
    if zur:
        _, md5_1 = lesen(th, SEK)
        if md5_1 != md5_0:
            print("ABBRUCH: Datei hat sich geändert — erneut starten"); return 4
        schreiben(th, SEK, neu)
        ok, md5_3 = warten_bis(th, SEK, lambda c: c == neu)
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"Abschnitt md5 {md5_0} → {md5_3}")
        if not ok:
            return 2
        if snip_live:
            loeschen(th, SNIP)
            print("Snippet gelöscht")
        return 0
    # einbauen: erst das Snippet, dann der Abschnitt
    if snip_live != SNIPPET:
        schreiben(th, SNIP, SNIPPET)
        ok, _ = warten_bis(th, SNIP, lambda c: c == SNIPPET)
        print(("Snippet geschrieben ✓" if ok else "⚠️ Snippet nicht zurückgelesen"))
        if not ok:
            return 2
    if meld:
        _, md5_1 = lesen(th, SEK)
        if md5_1 != md5_0:                      # md5-Fenster
            print(f"ABBRUCH: Abschnitt hat sich geändert ({md5_0} → {md5_1}) — Snippet bleibt (unschädlich), erneut starten"); return 4
        schreiben(th, SEK, neu)
        ok, md5_3 = warten_bis(th, SEK, lambda c: c == neu)
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"Abschnitt md5 {md5_0} → {md5_3}")
        return 0 if ok else 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
