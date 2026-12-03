#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""warenkorb_wartet_0312.py — Hinweis «Dein Warenkorb wartet» für Rückkehrerinnen mit gefülltem Warenkorb (03.12.2026, Betreiber «maximum push bis jemand einkauft»).

HERKUNFT: Workflow wf_5533c3eb-6ab (7 Spähtrupps + Skeptiker), Skeptiker-Plan `dropship/…/plan-push.json`, Punkt rw-1. Der Skeptiker hat den Block gegenüber dem Spähtrupp-Entwurf
korrigiert (Selektor `main[data-template^='product']` statt `='product'`, Abstand 124 px über der Kaufleiste, Attribute in einfachen Anführungszeichen) und `node --check` laufen lassen.

BEFUND (GEMESSEN 03.12.2026): Der Abbruch-Flow in Klaviyo erreicht nur Menschen mit E-Mail-Adresse (30 T: 12 Empfängerinnen, 0 Klicks, 0 Bestellungen); 5 von 24 Web-Käufen (21 %) fielen erst
im zweiten oder späteren Besuch; im Theme gab es 0 Treffer für «Warenkorb wartet», «Willkommen zurück» o. ä. Wer mit gefülltem Warenkorb zurückkommt, sah nichts davon.

WAS DER BLOCK TUT (`dropship/warenkorb-wartet-0312/block.liquid`, vor `</body>` in layout/theme.liquid, Marke LX-WARENKORB-WARTET-0312):
  Nach ≥ 30 Minuten Pause und nur mit gefülltem Warenkorb (`/cart.js`) erscheint 3 s nach dem Laden eine schmale Zeile unten: «Dein Warenkorb wartet: n Artikel · CHF x» (französisch auf /fr/)
  mit Link zum Warenkorb und «×» (24 h Ruhe nach dem Schliessen). EHRLICH: nur Anzahl und Summe aus dem echten Warenkorb — kein Timer, keine Knappheit, kein Rabatt. Nicht auf Warenkorb, Kasse,
  Passwortseite und im Designmodus; nicht, solange Newsletter-Popup oder Cookie-Banner sichtbar sind; z-index 3 (unter Drawern, Regel «Mobile-Sticky-Layer-Falle»), versteckt bei offenem Dialog/Menü.
  Beim Antippen setzt der Link das Warenkorb-Attribut `lx_hinweis = warenkorb-wartet` (Messung: Admin-API orders → customAttributes), nichts Personenbezogenes.

  python3 automation/warenkorb_wartet_0312.py              # Trockenlauf: zeigt, was geändert würde
  SCHARF=1 python3 automation/warenkorb_wartet_0312.py     # sichern (theme_backup/), schreiben, zurücklesen (idempotent)
  SCHARF=1 python3 automation/warenkorb_wartet_0312.py --zurueck   # Block wieder entfernen
  python3 automation/warenkorb_wartet_0312.py --pruefen    # eine Zeile «WARENKORB-WARTET: …» (nur lesen)
  python3 automation/warenkorb_wartet_0312.py --selbsttest # ohne Netz

FAIL-CLOSED: kein Schreiben, wenn das Theme nicht MAIN ist, der Anker `</body>` nicht genau einmal vorkommt, `node --check` am Skript scheitert, die Liquid-Tags nicht ausgeglichen bleiben
oder sich die Datei seit dem Lesen verändert hat (md5; Exit 4). Rückweg ohne Skript: Sicherung `theme_backup/layout__theme.liquid.vor-ww-0312`.
"""
import os
import re
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)

MARKE = "LX-WARENKORB-WARTET-0312"
THEME = "layout/theme.liquid"
ANKER = "</body>"
BLOCK_DATEI = os.path.join(REPO, "dropship", "warenkorb-wartet-0312", "block.liquid")
BLOCK_ANFANG = "<!-- " + MARKE
BLOCK_ENDE = "{%- endunless -%}"
BILANZ = (("if", "endif"), ("unless", "endunless"), ("for", "endfor"), ("capture", "endcapture"), ("comment", "endcomment"), ("case", "endcase"))


def block():
    t = open(BLOCK_DATEI, encoding="utf-8").read().rstrip("\n")
    assert t.startswith(BLOCK_ANFANG) and t.endswith(BLOCK_ENDE), "Block-Datei hat nicht die erwartete Form"
    return t


def sicherung():
    return os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-ww-0312")


def bilanz(t):
    return {o: len(re.findall(r"\{%-?\s*" + o + r"\b", t)) - len(re.findall(r"\{%-?\s*" + c + r"\b", t)) for o, c in BILANZ}


def vorhanden(raw):
    """Der im Theme stehende Block (Marke bis endunless) oder None."""
    m = re.search(re.escape(BLOCK_ANFANG) + r".*?" + re.escape(BLOCK_ENDE), raw, flags=re.S)
    return m.group(0) if m else None


def patch(raw, b=None):
    """→ (neuer Text, Status): «neu» | «schon» | «aktualisiert» (Block stand veraltet im Theme) | «anker» (</body> nicht genau einmal)."""
    b = b or block()
    if MARKE in raw:
        if vorhanden(raw) == b:
            return raw, "schon"
        ohne, st = unpatch(raw)
        if st != "zurueck" or ohne.count(ANKER) != 1:
            return raw, "anker"
        return ohne.replace(ANKER, b + "\n" + ANKER, 1), "aktualisiert"
    if raw.count(ANKER) != 1:
        return raw, "anker"
    return raw.replace(ANKER, b + "\n" + ANKER, 1), "neu"


def unpatch(raw):
    """Block von der Marke bis zum schliessenden endunless samt Zeilenumbruch entfernen → (Text, «zurueck» | «schon»)."""
    if MARKE not in raw:
        return raw, "schon"
    neu = re.sub(re.escape(BLOCK_ANFANG) + r".*?" + re.escape(BLOCK_ENDE) + r"\n?", "", raw, count=1, flags=re.S)
    return neu, ("zurueck" if MARKE not in neu else "anker")


def node_ok(code):
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(code)
        p = f.name
    try:
        r = subprocess.run(["/opt/node22/bin/node", "--check", p], capture_output=True, text=True, timeout=30)
        return r.returncode == 0, r.stderr[:300]
    finally:
        os.unlink(p)


def skript_aus(b):
    """JS aus dem Block (Liquid-Ausgabe durch einen Textwert ersetzt) für node --check."""
    m = re.search(r"<script>(.*?)</script>", b, re.S)
    if not m:
        return None
    return re.sub(r"\{\{[^}]*\}\}", '"de"', m.group(1))


def pruefungen(alt, neu):
    """Rein: Gründe, warum NICHT geschrieben werden darf (leer = in Ordnung)."""
    g = []
    if bilanz(alt) != bilanz(neu):
        g.append(f"Liquid-Tags nicht ausgeglichen {bilanz(alt)} → {bilanz(neu)}")
    if neu.count(ANKER) != 1:
        g.append(f"</body> kommt {neu.count(ANKER)}× vor (soll 1)")
    if neu.count(MARKE) not in (0, 1):
        g.append(f"Marke {neu.count(MARKE)}× (soll höchstens 1)")
    if MARKE in neu:
        s = skript_aus(block())
        if s is None:
            g.append("Skript im Block nicht gefunden")
        else:
            ok, fehler = node_ok(s)
            if not ok:
                g.append(f"node --check: {fehler}")
        if "'" not in block() or '"' in re.sub(r"<script>.*?</script>", "", block(), flags=re.S):
            g.append("HTML-Teil des Blocks soll nur einfache Anführungszeichen tragen")
    return g


def lesen(gql, th):
    r = gql('query($i:ID!,$f:[String!]!){theme(id:$i){role files(filenames:$f,first:2){nodes{filename checksumMd5 '
            'body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "f": [THEME]})["theme"]
    n = r["files"]["nodes"][0]
    return r["role"], n["body"]["content"], n["checksumMd5"]


def schreiben(gql, th, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files)"
            "{upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": THEME, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{THEME}: userErrors {r['userErrors']}")


def zeile(raw):
    ok = MARKE in raw and raw.count("id='lx-ww'") == 1
    if ok and vorhanden(raw) != block():
        return "WARENKORB-WARTET: ⚠️ Block steht veraltet im Theme (SCHARF=1 python3 automation/warenkorb_wartet_0312.py aktualisiert ihn)"
    return ("WARENKORB-WARTET: ✓ Rückkehr-Hinweis «Dein Warenkorb wartet» im Theme (LX-WARENKORB-WARTET-0312, nur lesen)" if ok
            else "WARENKORB-WARTET: ⚠️ Block fehlt oder ist doppelt (LX-WARENKORB-WARTET-0312)")


def selbsttest():
    f = []
    b = block()
    theme = "<html>\n{%- if true -%}x{%- endif -%}\n<body>\n<p>Inhalt</p>\n" + ANKER + "\n</html>\n"
    n1, st = patch(theme, b)
    if st != "neu" or n1 == theme or MARKE not in n1:
        f.append(f"patch: {st}")
    if patch(n1, b) != (n1, "schon"):
        f.append("patch nicht idempotent")
    r1, st2 = unpatch(n1)
    if st2 != "zurueck" or r1 != theme:
        f.append(f"unpatch ergibt nicht den Ausgangstext ({st2})")
    if unpatch(theme)[1] != "schon":
        f.append("unpatch am Ausgangstext")
    if patch(theme + theme, b)[1] != "anker":
        f.append("doppelter Anker nicht erkannt")
    if patch("<html></html>", b)[1] != "anker":
        f.append("fehlender Anker nicht erkannt")
    veraltet = n1.replace("bottom:calc(88px", "bottom:calc(12px", 1)       # ältere Fassung im Theme
    n_alt, st_alt = patch(veraltet, b)
    if st_alt != "aktualisiert" or n_alt != n1:
        f.append(f"Aktualisierung eines veralteten Blocks: {st_alt}")
    if patch(n_alt, b)[1] != "schon":
        f.append("Aktualisierung nicht idempotent")
    if bilanz(theme) != bilanz(n1):
        f.append(f"Bilanz {bilanz(theme)} → {bilanz(n1)}")
    if pruefungen(theme, n1):
        f.append(f"pruefungen am gepatchten Text: {pruefungen(theme, n1)}")
    # Mutationen müssen auffallen
    kaputt = n1.replace(BLOCK_ENDE, "", 1)
    if not pruefungen(theme, kaputt):
        f.append("fehlendes endunless nicht erkannt")
    s = skript_aus(b)
    if not s or not node_ok(s)[0]:
        f.append("Skript des Blocks nicht lesbar")
    if node_ok("var a=;")[0]:
        f.append("node --check erkennt Fehler nicht")
    # Inhalt des Blocks: ehrlich (kein Timer, keine Knappheit, kein Rabatt, keine Datumszusage)
    # nur, was die Kundin SIEHT: HTML-Text ohne Kommentar/Style/Liquid-Tags plus die Textliteralen des Skripts
    html = re.sub(r"<!--.*?-->", "", b, flags=re.S)
    html = re.sub(r"<style>.*?</style>", "", html, flags=re.S)
    html = re.sub(r"\{%.*?%\}|\{\{.*?\}\}", "", html, flags=re.S)
    js = re.search(r"<script>(.*?)</script>", html, re.S)
    sichtbar = (re.sub(r"<script>.*?</script>", " ", html, flags=re.S) + " " + " ".join(re.findall(r"'([^'\n]{6,})'", js.group(1) if js else ""))).lower()
    for verboten in ("nur noch", "rabatt", "countdown", "läuft ab", "bis morgen", "heute noch", "sparen", "gutschein", "knapp", "letzte chance"):
        if verboten in sichtbar:
            f.append(f"Block zeigt der Kundin «{verboten}»")
    if "dein warenkorb wartet" not in sichtbar or "votre panier vous attend" not in sichtbar:
        f.append("sichtbare Texte nicht gefunden (Extraktion kaputt?)")
    for pflicht in ("Dein Warenkorb wartet", "Votre panier vous attend", "lxWwLetzte", "lxWwZu", "1800000", "z-index:3", "lx_hinweis", "bottom:calc(88px", "bottom:calc(124px", "luxas-nudge"):
        if pflicht not in b:
            f.append(f"Block ohne «{pflicht}»")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print("Selbsttest OK")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    from main_theme import gid
    scharf = os.environ.get("SCHARF") == "1"
    zurueck = "--zurueck" in sys.argv
    th = gid()
    rolle, raw, md5 = lesen(gql, th)
    if rolle != "MAIN":
        print(f"WARENKORB-WARTET: Theme nicht MAIN ({rolle}) — nichts geändert")
        return 2
    if "--pruefen" in sys.argv:
        print(zeile(raw))
        return 0
    neu, st = unpatch(raw) if zurueck else patch(raw)
    print(f"  {THEME}: {st}")
    if st == "anker":
        print("WARENKORB-WARTET: nichts geschrieben — Anker nicht genau einmal")
        return 2
    gruende = [] if st == "schon" else pruefungen(raw, neu)
    if gruende:
        print("WARENKORB-WARTET: nichts geschrieben —", *gruende, sep="\n  ")
        return 2
    if st == "schon" or not scharf:
        print(("schon so — nichts zu tun" if st == "schon" else "TROCKEN — SCHARF=1 schreibt" + (" (zurück)" if zurueck else "")) + f" · md5 {md5[:8]} · {len(raw)} → {len(neu)} Zeichen")
        return 0
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} warenkorb_wartet_0312", flush=True)
    os.makedirs(os.path.join(REPO, "theme_backup"), exist_ok=True)
    _, _, md5b = lesen(gql, th)      # Lese-Schreib-Fenster schliessen
    if md5b != md5:
        print(f"WARENKORB-WARTET: {THEME} hat sich seit dem Lesen verändert (md5 {md5[:8]} → {md5b[:8]}) — nichts geschrieben, später wiederholen")
        return 4
    if not zurueck and not os.path.exists(sicherung()):
        open(sicherung(), "w", encoding="utf-8").write(raw)
    schreiben(gql, th, neu)
    _, nach, md5c = lesen(gql, th)
    ok = nach == neu and (MARKE not in nach if zurueck else (nach.count(MARKE) == 1 and nach.count(ANKER) == 1))
    print(f"  geschrieben: {'✓ zurückgelesen' if ok else '✗ Rücklesen weicht ab — Sicherung ' + sicherung()} (md5 {md5[:8]} → {md5c[:8]}, {len(raw)} → {len(nach)} Zeichen)")
    print(f"FERTIG rc={0 if ok else 3} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
