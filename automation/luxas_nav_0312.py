#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""luxas_nav_0312.py — Hilfe-Knopf über die Handy-Leiste der Startseite heben (03.12.2026, Top-Landeseiten-QA, Befund b1a-4).

BEFUND (Prüfer + eigene Echtprobe, 390 × 844): Auf der Handy-Startseite liegt der Hilfe-Knopf `#luxas` (z-index 5, `bottom: 14 px`, Pille 115 × 58 px bei y 772–830)
fast ganz UNTER der festen Handy-Leiste `.lx-bottom-nav` (z-index 20, 70 px hoch, y 774–844). An der Knopfmitte liegt ein Link der Leiste (`elementFromPoint` → «A ← NAV»),
sichtbar bleiben 2 px; die Hinweisblase («Automatischer Assistent: Fragen zu Versand, Rückgabe oder Produkten?») erscheint trotzdem über der Leiste — ohne Knopf darunter.
Ursache: `halten()` in `sections/lux-assistent.liquid` hebt den Knopf (`luxas-up`, 92 px) nur für die Sticky-Kaufleiste der Produktseite; die Leiste der Startseite
(`.lx-bottom-nav`, `assets/luxe-edit.css`, nur ≤ 760 px sichtbar) kam später dazu.

WAS ES TUT (zwei Textänderungen, je mit Marker `LX-LUXAS-NAV-0312`, beide rückbaubar):
  1. sections/lux-assistent.liquid: `halten()` setzt `luxas-up` auch, solange `.lx-bottom-nav` sichtbar ist (Knopf 92 px, Fenster 162 px über dem Rand, Blase folgt dem Knopf).
     Die Repo-Fassung automation/theme/lux-assistent.liquid wird nach dem Live-Schreiben gleich geändert (die Wache `lux_assistent.py --wache` vergleicht Live = Repo).
  2. layout/theme.liquid (Block «Dein Warenkorb wartet», LX-WARENKORB-WARTET-0312): auf der Startseite (≤ 760 px, `body:has(.lx-bottom-nav)`) sitzt der Streifen 158 px über dem Rand
     statt 88 px — sonst läge der angehobene Knopf auf dem Streifen (Schliessen-Kreuz und «Zum Warenkorb» wären verdeckt).

  python3 automation/luxas_nav_0312.py               # Trockenlauf (zeigt die Änderung)
  SCHARF=1 python3 automation/luxas_nav_0312.py      # sichern, schreiben (erst theme.liquid, dann der Abschnitt), zurücklesen, Repo-Fassung nachziehen
  SCHARF=1 python3 automation/luxas_nav_0312.py --zurueck
  python3 automation/luxas_nav_0312.py --pruefen     # eine Zeile «LUXAS-NAV: …» (nur lesen)
  python3 automation/luxas_nav_0312.py --selbsttest  # ohne Netz (Anker, Idempotenz, Rückweg, Fail-closed, Syntax der neuen Funktion mit node)

Rückweg ohne Skript: die Sicherungen theme_backup/sections__lux-assistent.liquid.vor-luxas-nav-0312 und theme_backup/layout__theme.liquid.vor-luxas-nav-0312 per themeFilesUpsert zurückschreiben.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-LUXAS-NAV-0312"

# ---- Änderung 1: Abschnitt des Assistenten -------------------------------------------------------------------------------------------
A_DATEI = "sections/lux-assistent.liquid"
A_REPO = os.path.join(REPO, "automation", "theme", "lux-assistent.liquid")
A_SICH = os.path.join(REPO, "theme_backup", "sections__lux-assistent.liquid.vor-luxas-nav-0312")
A_ANKER = "    var up=!!document.querySelector('.sticky-add-to-cart__bar[data-stuck=\"true\"]');\n"
A_NEU = ("    /* " + MARKER + ": Die feste Handy-Leiste der Startseite (.lx-bottom-nav, z-index 20) deckt den Knopf (z-index 5, 14 px über dem Rand) sonst fast ganz zu — Knopf und Blase darüber. */\n"
         "    if(!up){var nv=document.querySelector('.lx-bottom-nav');if(nv){var cn=getComputedStyle(nv);up=cn.display!=='none'&&cn.visibility!=='hidden'&&nv.getClientRects().length>0}}\n")

# ---- Änderung 2: Streifen «Dein Warenkorb wartet» im Theme-Layout ---------------------------------------------------------------------
W_DATEI = "layout/theme.liquid"
W_SICH = os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-luxas-nav-0312")
W_ANKER = "@media (max-width:749px){body:has(main[data-template^='product']) #lx-ww{right:72px}}\n"
W_NEU = ("@media (max-width:760px){body:has(.lx-bottom-nav) #lx-ww{bottom:calc(158px + env(safe-area-inset-bottom,0px))}} /* " + MARKER
         + ": Startseite — der Streifen sitzt über dem Hilfe-Knopf, der dort über der Handy-Leiste steht */\n")

PLAN = [  # Reihenfolge beim Schreiben: erst der Streifen (steht ohne den angehobenen Knopf nur etwas höher), dann der Knopf
    {"name": W_DATEI, "anker": W_ANKER, "neu": W_NEU, "sich": W_SICH, "repo": None},
    {"name": A_DATEI, "anker": A_ANKER, "neu": A_NEU, "sich": A_SICH, "repo": A_REPO},
]


def patchen(inhalt, anker, neu):
    """(Text, Meldung). Idempotent; fail-closed (ValueError), wenn der Anker nicht genau einmal steht oder der Marker ohne die erwartete Einfügung da ist."""
    if inhalt.count(MARKER) not in (0, 1):
        raise ValueError(f"Marker {MARKER} steht {inhalt.count(MARKER)}× (erwartet 0 oder 1)")
    if inhalt.count(anker) != 1:
        raise ValueError(f"Anker steht {inhalt.count(anker)}× (erwartet 1): {anker[:60]!r}")
    if MARKER in inhalt:
        if (anker + neu) not in inhalt:
            raise ValueError("Marker vorhanden, aber nicht genau die erwartete Einfügung hinter dem Anker (von Hand geändert?)")
        return inhalt, ""
    return inhalt.replace(anker, anker + neu, 1), "eingefügt"


def entpatchen(inhalt, anker, neu):
    if MARKER not in inhalt:
        return inhalt, ""
    if inhalt.count(anker + neu) != 1:
        raise ValueError("Rückbau: die Einfügung steht nicht genau einmal hinter dem Anker (von Hand geändert?)")
    return inhalt.replace(anker + neu, anker, 1), "entfernt"


def md5(t):
    return hashlib.md5(t.encode("utf-8")).hexdigest()


def js_syntax_ok(inhalt):
    """Zieht `function halten(){…}` aus dem Abschnitt und lässt node die Syntax prüfen (None = node fehlt)."""
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        return None
    i = inhalt.find("function halten(){")
    j = inhalt.find("function zeigen(){", i)
    if i < 0 or j < 0:
        return False
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write("(function(){var root=document.body,HALT=[];\n" + inhalt[i:j] + "\n})();\n")
        pfad = f.name
    try:
        return subprocess.run([node, "--check", pfad], capture_output=True, timeout=30).returncode == 0
    finally:
        os.unlink(pfad)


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

    # --- Abschnitt: echte Repo-Fassung ---
    quelle = open(A_REPO, encoding="utf-8").read()
    gleich("Anker (Abschnitt) steht genau einmal", quelle.count(A_ANKER), 1)
    gleich("Repo-Fassung ist noch ungeändert (kein Marker)", MARKER in quelle, False)
    neu, m = patchen(quelle, A_ANKER, A_NEU)
    gleich("Einfügen meldet", m, "eingefügt")
    gleich("Marker genau einmal", neu.count(MARKER), 1)
    gleich("Länge = alt + Einfügung", len(neu), len(quelle) + len(A_NEU))
    neu2, m2 = patchen(neu, A_ANKER, A_NEU)
    gleich("zweiter Lauf: nichts zu tun, unverändert", (m2, neu2 == neu), ("", True))
    zur, mz = entpatchen(neu, A_ANKER, A_NEU)
    gleich("Rückweg meldet", mz, "entfernt")
    gleich("Rückweg = Ausgangstext (Byte für Byte)", zur == quelle, True)
    gleich("Rückweg zweimal: nichts zu tun", entpatchen(zur, A_ANKER, A_NEU), (quelle, ""))
    gleich("Syntax der neuen Funktion halten() (node)", js_syntax_ok(neu) in (True, None), True)
    gleich("Syntax der alten Funktion halten() (node)", js_syntax_ok(quelle) in (True, None), True)
    gleich("kaputte Funktion wird erkannt", js_syntax_ok(neu.replace("up=cn.display!=='none'", "up=cn.display!=='none' &&&")) in (False, None), True)
    gleich("Einfügung enthält kein Liquid-Zeichen ({{ oder {%)", ("{{" in A_NEU) or ("{%" in A_NEU), False)
    gleich("Einfügung greift .lx-bottom-nav und getComputedStyle", (".lx-bottom-nav" in A_NEU, "getComputedStyle(nv)" in A_NEU), (True, True))
    gleich("Einfügung steht VOR dem Setzen der Klasse (toggle)", neu.find(MARKER) < neu.find("root.classList.toggle('luxas-up',up)"), True)
    # Fail-closed
    wirft("Anker fehlt", lambda: patchen(quelle.replace(A_ANKER, "x\n"), A_ANKER, A_NEU))
    wirft("Anker doppelt", lambda: patchen(quelle + A_ANKER, A_ANKER, A_NEU))
    wirft("Marker ohne Einfügung", lambda: patchen(quelle.replace(A_ANKER, A_ANKER + "/* " + MARKER + " */\n"), A_ANKER, A_NEU))
    wirft("Marker doppelt", lambda: patchen(neu + "/* " + MARKER + " */", A_ANKER, A_NEU))
    wirft("Einfügung von Hand geändert → Rückbau verweigert", lambda: entpatchen(neu.replace("nv.getClientRects().length>0", "true"), A_ANKER, A_NEU))
    # --- Streifen im Layout: synthetische Umgebung mit dem echten Anker ---
    layout = "<style>\n#lx-ww{x}\n" + W_ANKER + "html:has(dialog[open]) #lx-ww{display:none!important}\n</style>\n"
    l2, ml = patchen(layout, W_ANKER, W_NEU)
    gleich("Layout: eingefügt direkt hinter dem Anker", (ml, l2.find(W_ANKER) + len(W_ANKER) == l2.find(W_NEU)), ("eingefügt", True))
    gleich("Layout: Rückweg = Ausgangstext", entpatchen(l2, W_ANKER, W_NEU)[0] == layout, True)
    gleich("Layout: zweiter Lauf unverändert", patchen(l2, W_ANKER, W_NEU)[0] == l2, True)
    wirft("Layout: Anker fehlt", lambda: patchen("<style></style>", W_ANKER, W_NEU))
    gleich("Layout: Regel nur auf der Startseite und nur ≤ 760 px", ("body:has(.lx-bottom-nav)" in W_NEU, "max-width:760px" in W_NEU), (True, True))
    gleich("Layout: Streifen über dem Knopf (158 > 92 + 58 = 150 px)", "158px" in W_NEU and 158 > 92 + 58, True)
    gleich("Layout: Klammern ausgeglichen", W_NEU.count("{") == W_NEU.count("}"), True)
    gleich("Pflichttext des Streifens bleibt unberührt (kein Eingriff in die Regeln für Produktseiten)", "data-template^='product'" in W_ANKER and "data-template^='product'" not in W_NEU, True)
    gleich("kein ß", ("ß" in A_NEU) or ("ß" in W_NEU), False)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, name):
    n = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": [name]})["theme"]["files"]["nodes"]
    if not n:
        raise SystemExit(f"{name}: live nicht lesbar")
    return n[0]["body"]["content"], n[0]["checksumMd5"]


def schreiben(th, name, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {r['userErrors']}")


def zeile():
    from main_theme import gid
    th = gid()
    a, _ = lesen(th, A_DATEI)
    w, _ = lesen(th, W_DATEI)
    stand = {"Abschnitt": MARKER in a, "Streifen": MARKER in w}
    ok = all(stand.values())
    teil = " · ".join(f"{k} {'live' if v else 'nicht live'}" for k, v in stand.items())
    return f"LUXAS-NAV: {teil}" + ("" if ok or not any(stand.values()) else " ⚠️ nur halb eingebaut")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            print(zeile())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"LUXAS-NAV: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    from main_theme import gid
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    arbeit = []
    for p in PLAN:
        raw, md5_0 = lesen(th, p["name"])
        try:
            neu, meld = (entpatchen if zur else patchen)(raw, p["anker"], p["neu"])
        except ValueError as e:
            print(f"ABBRUCH (fail-closed) in {p['name']}: {e}")
            return 3
        print(f"{p['name']}: md5 {md5_0} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
        if meld:
            arbeit.append((p, raw, md5_0, neu))
    if not arbeit:
        return 0
    if not scharf:
        for p, raw, md5_0, neu in arbeit:
            i = neu.find(MARKER) if not zur else raw.find(MARKER)
            print(f"--- {p['name']} (Ausschnitt um den Marker)\n{(neu if not zur else raw)[max(0, i - 200): i + 520]}")
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    if not zur:
        for p, raw, md5_0, neu in arbeit:           # Sicherung vor dem ersten Schreiben
            if not os.path.exists(p["sich"]):
                open(p["sich"], "w", encoding="utf-8").write(raw)
                print("Sicherung:", os.path.relpath(p["sich"], REPO))
        # die Repo-Fassung des Abschnitts muss dem Live-Stand vor der Änderung entsprechen, sonst bliebe die Wache dauerhaft ⚠️
        for p, raw, md5_0, neu in arbeit:
            if p["repo"] and open(p["repo"], encoding="utf-8").read() != raw:
                print(f"ABBRUCH: {os.path.relpath(p['repo'], REPO)} weicht vom Live-Stand ab — erst angleichen")
                return 5
    alle_ok = True
    for p, raw, md5_0, neu in (arbeit if not zur else list(reversed(arbeit))):   # Rückbau in umgekehrter Reihenfolge
        _, md5_1 = lesen(th, p["name"])             # md5-Fenster: nichts darf sich seit dem Lesen geändert haben
        if md5_1 != md5_0:
            print(f"ABBRUCH: {p['name']} hat sich geändert ({md5_0} → {md5_1}) — erneut starten")
            return 4
        schreiben(th, p["name"], neu)
        ok = False
        for _ in range(8):                           # das Rücklesen hinkt kurz hinterher (Prüfsumme neu, Inhalt alt) — geduldig warten
            time.sleep(2.5)
            raw3, md5_3 = lesen(th, p["name"])
            ok = raw3 == neu
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{p['name']} md5 {md5_0} → {md5_3}")
        alle_ok = alle_ok and ok
        if not ok:
            return 2
        if p["repo"]:                                # Repo-Fassung nachziehen (Wache: Live = Repo)
            open(p["repo"], "w", encoding="utf-8").write(neu)
            print("Repo-Fassung nachgezogen:", os.path.relpath(p["repo"], REPO))
    return 0 if alle_ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
