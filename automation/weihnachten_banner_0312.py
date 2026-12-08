#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""weihnachten_banner_0312.py — Weihnachts-Block in der Ankündigungsleiste (03.12.2026, «weiter verb»; Saison-Autopilot Schritt «banner»).

ANLASS: `saison_wache.py` führte «Weihnachten 24.12.2026 — Aufbau seit 03.12. fällig, offen: kollektion, klaviyo, metricool, banner». Die Kollektion `weihnachten-2026` (388 Artikel,
ehrliche Lieferhinweise) und der Block «Geschenkkarte … kurzfristige Geschenke» stehen schon; die Startseite und die Leiste sagten zu Weihnachten sonst nichts.
Die einzige echte Stärke im Dezember ist die Ware ab Schweizer Lager: die Kollektion `blitzversand-schweiz` («🇨🇭 Alles ab Schweizer Lager», 2'942 Artikel) nennt selbst
«meist in 2–3 Werktagen bei dir, das genaue Lieferdatum steht auf jeder Produktseite und in der Kasse». Genau dieser Satz — und kein Weihnachts-Termin — kommt in den Block.

WAS ES TUT (sections/header-group.json, Section `header_announcements_9jGBFp`, Muster `blackweek_aufraeumen_3011.py`):
  fügt den Block `ls_announce_xmas` ein, direkt hinter `ls_announce_3` (die Vertrauenszeile bleibt die erste Meldung), Text ohne Datumsversprechen und ohne Knappheit,
  Link `/collections/blitzversand-schweiz`. Ein zweiter Lauf ändert nichts (idempotent); `--zurueck` nimmt Block und block_order-Eintrag wieder heraus.

  python3 automation/weihnachten_banner_0312.py              # Trockenlauf
  SCHARF=1 python3 automation/weihnachten_banner_0312.py     # sichern, schreiben, zurücklesen (md5-Fenster: Datei darf sich seit dem Lesen nicht ändern, sonst Exit 4)
  SCHARF=1 python3 automation/weihnachten_banner_0312.py --zurueck   # Rückbau (nach dem Fest; die Zeile «SAISON-RÜCKBAU» der Saison-Wache nennt den Befehl)
  python3 automation/weihnachten_banner_0312.py --pruefen    # eine Zeile «WEIHNACHTS-BANNER: …» (nur lesen)
  python3 automation/weihnachten_banner_0312.py --selbsttest # ohne Netz

Rückweg ohne Skript: Sicherung theme_backup/sections__header-group.json.vor-xmas-banner-0312 per themeFilesUpsert zurückschreiben.

08.12.2026 (Prüfung wf_4cb29a16-89e, Befund 12): SEIT DEM führt die Anlass-Wache (anlass_lieferzeit_wache.py, data/anlass_kollektionen.json → band.block = ls_announce_xmas) Text und Link dieses Blocks
selbst — mit Datum, Bestellschluss und französischer Fassung. Dieses Skript trägt noch den ALTEN Text («meist in 2–3 Werktagen bei dir»); ein Wiederholungslauf würde den Wache-Text bei jedem
SCHARF-Lauf auf dieses alte Versprechen zurücksetzen. Darum BRICHT es ab (Exit 5), solange die Config den Block führt — auch im Trockenlauf. Erlaubt bleiben --zurueck (der Rückbau am 25.12.,
Befehl der Saison-Wache), --pruefen und --selbsttest. Den Block neu anlegen, falls er fehlt: von Hand im Theme-Editor oder diese Sperre nur mit Absicht und danach die Wache laufen lassen.
"""
import copy
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

TABELLE = os.path.join(HIER, "..", "data", "anlass_kollektionen.json")
HG = "sections/header-group.json"
SEK = "header_announcements_9jGBFp"
BLOCK = "ls_announce_xmas"
NACH_BLOCK = "ls_announce_3"          # der neue Block steht direkt dahinter (Vertrauenszeile bleibt die erste Meldung)
TEXT = "🎄 Geschenke ab Schweizer Lager: Plüsch & Spielzeug meist in 2–3 Werktagen bei dir (genaues Lieferdatum auf der Produktseite)"
LINK = "/collections/spielzeug-ch-lager"   # 03.12. (QA-Befund b5a-7): die Ankündigung führte auf Taschen/Partyware zuoberst — Plüsch & Spielzeug ab CH-Lager passen zum Geschenke-Versprechen
SICH = os.path.join(HIER, "..", "theme_backup", "sections__header-group.json.vor-xmas-banner-0312")
MAX_TEXT = 140

EINSTELLUNGEN = {"text": TEXT, "link": LINK, "font": "var(--font-subheading--family)", "font_size": "0.875rem", "weight": "",
                 "letter_spacing": "normal", "case": "none"}


def wache_fuehrt_block(tab=None):
    """True, wenn data/anlass_kollektionen.json den Block BLOCK als «band» eines Anlasses führt (dann schreibt ihn die Anlass-Wache). Nicht lesbar → True (fail-closed: im Zweifel nichts überschreiben)."""
    try:
        if tab is None:
            tab = json.load(open(TABELLE, encoding="utf-8"))
        return any(isinstance(a.get("band"), dict) and a["band"].get("block") == BLOCK for a in tab.get("anlaesse") or [])
    except (OSError, ValueError, AttributeError, TypeError):
        return True


def abbruch_grund(zurueck, tab=None):
    """Text, warum dieser Lauf nicht schreiben darf (oder None). Der Rückbau (--zurueck) ist immer erlaubt."""
    if zurueck or not wache_fuehrt_block(tab):
        return None
    return (f"ABBRUCH: Block {BLOCK} wird von der Anlass-Wache geführt (data/anlass_kollektionen.json → band.block). Dieses Skript trägt den ALTEN Text und würde den Wache-Text auf das alte "
            "Versprechen zurücksetzen. Erlaubt: --zurueck, --pruefen, --selbsttest.")


def zerlegen(raw):
    """(Kommentarkopf, JSON-Objekt). Der Kopf `/* … */` bleibt unverändert erhalten."""
    i = raw.find("{", raw.find("*/") if "*/" in raw else 0)
    return raw[:i], json.loads(raw[i:])


def pruefen(j):
    """Fehlerliste (leer = in Ordnung): die Section stimmt, block_order und blocks passen zusammen."""
    f = []
    s = (j.get("sections") or {}).get(SEK)
    if not s:
        return [f"Section {SEK} fehlt"]
    if s.get("type") != "header-announcements":
        f.append(f"Section-Typ {s.get('type')!r}")
    ordn, bl = s.get("block_order") or [], s.get("blocks") or {}
    if len(set(ordn)) != len(ordn):
        f.append("block_order enthält Doppelte")
    for b in ordn:
        if b not in bl:
            f.append(f"block_order nennt {b}, Block fehlt")
    for b in bl:
        if b not in ordn:
            f.append(f"Block {b} steht nicht in block_order")
    if NACH_BLOCK not in bl:
        f.append(f"Anker-Block {NACH_BLOCK} fehlt")
    return f


def neu_inhalt(raw, zurueck=False):
    """Rein: (neuer Dateiinhalt, Meldungen). Ändert nur den Block BLOCK (einfügen, aktualisieren oder entfernen); bei Fehlern ValueError (fail-closed)."""
    kopf, j = zerlegen(raw)
    fehler = pruefen(j)
    if fehler:
        raise ValueError("; ".join(fehler))
    s = j["sections"][SEK]
    meld = []
    if zurueck:
        if BLOCK in s["blocks"]:
            del s["blocks"][BLOCK]
            meld.append(f"{BLOCK} entfernt")
        if BLOCK in s["block_order"]:
            s["block_order"].remove(BLOCK)
    else:
        if len(TEXT) > MAX_TEXT:
            raise ValueError(f"Text zu lang ({len(TEXT)} > {MAX_TEXT})")
        if BLOCK not in s["blocks"]:
            s["blocks"][BLOCK] = {"type": "_announcement", "settings": copy.deepcopy(EINSTELLUNGEN), "blocks": {}}
            meld.append(f"{BLOCK} eingefügt")
        elif s["blocks"][BLOCK].get("settings") != EINSTELLUNGEN:
            s["blocks"][BLOCK]["settings"] = copy.deepcopy(EINSTELLUNGEN)
            meld.append(f"{BLOCK} aktualisiert")
        if BLOCK not in s["block_order"]:
            s["block_order"].insert(s["block_order"].index(NACH_BLOCK) + 1, BLOCK)
            if not any("eingefügt" in m for m in meld):
                meld.append(f"{BLOCK} in block_order ergänzt")
    if not meld:
        return raw, meld
    neu = kopf + json.dumps(j, ensure_ascii=False, indent=2)
    fehler = pruefen(zerlegen(neu)[1])
    if fehler:
        raise ValueError("nach der Änderung: " + "; ".join(fehler))
    return neu, meld


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")

    def probe(extra_order=None, ohne_anker=False, order=None):
        bl = {b: {"type": "_announcement", "settings": {"text": b, "link": ""}, "blocks": {}} for b in ["ls_announce_3", "ls_announce_gk", "ls_announce_1", "ls_announce_4"]}
        if ohne_anker:
            del bl["ls_announce_3"]
        sek = {"type": "header-announcements", "blocks": bl, "block_order": order or [b for b in ["ls_announce_3", "ls_announce_gk", "ls_announce_1", "ls_announce_4"] if b in bl],
               "name": "t:names.announcement_bar", "settings": {"speed": 6}}
        return "/* kopf */\n" + json.dumps({"sections": {SEK: sek, "andere": {"type": "x"}}, "order": [SEK, "andere"]}, ensure_ascii=False, indent=2)
    roh = probe()
    neu, meld = neu_inhalt(roh)
    k, j = zerlegen(neu)
    s = j["sections"][SEK]
    gleich("Einfügen meldet", meld, [f"{BLOCK} eingefügt"])
    gleich("Reihenfolge: direkt hinter ls_announce_3", s["block_order"], ["ls_announce_3", BLOCK, "ls_announce_gk", "ls_announce_1", "ls_announce_4"])
    gleich("Einstellungen exakt", s["blocks"][BLOCK]["settings"], EINSTELLUNGEN)
    gleich("Typ des Blocks", s["blocks"][BLOCK]["type"], "_announcement")
    gleich("Kommentarkopf bleibt", neu.startswith("/* kopf */\n{"), True)
    gleich("fremde Section bleibt", j["sections"]["andere"], {"type": "x"})
    gleich("Text ohne Datum, ohne Knappheit", any(w in TEXT.lower() for w in ("bis zum", "nur noch", "heute noch", "garantiert", "rechtzeitig", "24.12", "weihnachten")), False)
    gleich("Text hat die Lieferdatum-Verweisung", "Lieferdatum" in TEXT and "Werktagen" in TEXT, True)
    gleich("kein ß (Schweizer Schreibweise)", "ß" in TEXT, False)
    neu2, meld2 = neu_inhalt(neu)
    gleich("zweiter Lauf: nichts zu tun, Datei unverändert", (meld2, neu2 == neu), ([], True))
    # veralteter Text → aktualisiert
    alt = json.loads(neu[neu.find("{"):])
    alt["sections"][SEK]["blocks"][BLOCK]["settings"]["text"] = "alt"
    neu3, meld3 = neu_inhalt("/* kopf */\n" + json.dumps(alt, ensure_ascii=False, indent=2))
    gleich("alter Text wird aktualisiert", (meld3, zerlegen(neu3)[1]["sections"][SEK]["blocks"][BLOCK]["settings"]["text"]), ([f"{BLOCK} aktualisiert"], TEXT))
    # Block da, aber nicht in block_order → ergänzt
    alt2 = json.loads(neu[neu.find("{"):])
    alt2["sections"][SEK]["block_order"].remove(BLOCK)
    try:
        neu_inhalt("/* kopf */\n" + json.dumps(alt2, ensure_ascii=False, indent=2))
        gleich("Block ohne block_order-Eintrag → fail-closed", "kein Fehler", "ValueError")
    except ValueError:
        gleich("Block ohne block_order-Eintrag → fail-closed", "ValueError", "ValueError")
    # Rückweg stellt den Ausgangszustand her
    zur, meld4 = neu_inhalt(neu, zurueck=True)
    gleich("Rückweg meldet", meld4, [f"{BLOCK} entfernt"])
    gleich("Rückweg = Ausgangsstruktur", zerlegen(zur)[1], zerlegen(roh)[1])
    zur2, meld5 = neu_inhalt(zur, zurueck=True)
    gleich("Rückweg zweimal: nichts zu tun", (meld5, zur2 == zur), ([], True))
    # fail-closed
    for name, r in (("ohne Anker-Block", probe(ohne_anker=True)),
                    ("block_order nennt fehlenden Block", probe(order=["ls_announce_3", "gibtsnicht", "ls_announce_gk", "ls_announce_1", "ls_announce_4"])),
                    ("Doppelte in block_order", probe(order=["ls_announce_3", "ls_announce_3", "ls_announce_gk", "ls_announce_1", "ls_announce_4"])),
                    ("Section fehlt", '/* x */\n{"sections":{"a":{"type":"x"}}}')):
        try:
            neu_inhalt(r)
            gleich(f"fail-closed: {name}", "kein Fehler", "ValueError")
        except ValueError:
            gleich(f"fail-closed: {name}", "ValueError", "ValueError")
    # 08.12.2026 (Befund 12): die Wache führt den Block → Setzen/Aktualisieren bricht ab, der Rückbau nicht
    fuehrt = {"anlaesse": [{"handle": "weihnachten-2026", "band": {"block": BLOCK, "text": "t"}}]}
    gleich("Wache führt den Block → True", wache_fuehrt_block(fuehrt), True)
    gleich("anderer Block → False", wache_fuehrt_block({"anlaesse": [{"band": {"block": "ls_announce_4"}}]}), False)
    gleich("Anlass ohne Band → False", wache_fuehrt_block({"anlaesse": [{"handle": "x"}]}), False)
    gleich("leere Tabelle → False", wache_fuehrt_block({}), False)
    gleich("Band kein Objekt → False (kein Absturz)", wache_fuehrt_block({"anlaesse": [{"band": "x"}]}), False)
    gleich("Tabelle kaputt → True (fail-closed)", wache_fuehrt_block({"anlaesse": 5}), True)
    gleich("Setzen/Aktualisieren bricht ab", abbruch_grund(False, fuehrt) is not None and abbruch_grund(False, fuehrt).startswith("ABBRUCH"), True)
    gleich("Rückbau --zurueck bleibt erlaubt", abbruch_grund(True, fuehrt), None)
    gleich("führt die Wache den Block nicht, läuft das Skript wie bisher", abbruch_grund(False, {"anlaesse": []}), None)
    gleich("die AUSGELIEFERTE Tabelle führt den Block (sonst wäre die Sperre unwirksam)", wache_fuehrt_block(), True)
    # 08.12.2026 (Prüfer-Mangel 2, Mutant X04): die Verdrahtung — main() ohne Flag bricht mit der AUSGELIEFERTEN Tabelle ab (Exit 5), BEVOR es das Theme anfasst; der Rückbau (--zurueck) bleibt erlaubt.
    # main_theme.gid wird für diesen Fall zur Falle: greift main() dennoch auf das Theme zu (Abbruch-Wache fehlt), schlägt sie an, und es wird nichts gelesen oder geschrieben.
    import contextlib
    import io
    import main_theme
    zugriffe = []
    gid_alt = main_theme.gid

    def gid_falle(*a, **k):
        zugriffe.append("gid")
        raise RuntimeError("Theme-Zugriff trotz Abbruch-Wache")

    def lauf_main(argv):
        puffer = io.StringIO()
        with contextlib.redirect_stdout(puffer):
            try:
                rc = main(argv)
            except Exception as e:  # noqa: BLE001
                rc = f"{type(e).__name__}: {e}"
        return rc, puffer.getvalue()
    main_theme.gid = gid_falle
    scharf_alt = os.environ.pop("SCHARF", None)
    try:
        rc, aus = lauf_main([])
        gleich("main([]) mit der ausgelieferten Tabelle: Rückgabe 5, kein Theme-Zugriff", (rc, zugriffe), (5, []))
        gleich("main([]): die Ausgabe nennt ABBRUCH und --zurueck", ("ABBRUCH" in aus, "--zurueck" in aus), (True, True))
        os.environ["SCHARF"] = "1"
        rc, aus = lauf_main([])
        gleich("main([]) mit SCHARF=1: ebenfalls Rückgabe 5, kein Theme-Zugriff", (rc, zugriffe), (5, []))
        del os.environ["SCHARF"]
        rc, aus = lauf_main(["--zurueck"])
        gleich("main([--zurueck]): der Rückbau ist erlaubt (er greift aufs Theme zu — hier die Falle)", (rc, zugriffe), ("RuntimeError: Theme-Zugriff trotz Abbruch-Wache", ["gid"]))
    finally:
        main_theme.gid = gid_alt
        os.environ.pop("SCHARF", None)
        if scharf_alt is not None:
            os.environ["SCHARF"] = scharf_alt
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th):
    gql = _gql()
    n = gql('query($i:ID!){theme(id:$i){files(filenames:["%s"]){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}' % HG, {"i": th})["theme"]["files"]["nodes"][0]
    return n["body"]["content"], n["checksumMd5"]


def schreiben(th, inhalt):
    gql = _gql()
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": HG, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {r['userErrors']}")


def zeile():
    from main_theme import gid
    raw, md5 = lesen(gid())
    s = zerlegen(raw)[1]["sections"].get(SEK) or {}
    da = BLOCK in (s.get("blocks") or {})
    pos = (s.get("block_order") or []).index(BLOCK) + 1 if da and BLOCK in (s.get("block_order") or []) else None
    return f"WEIHNACHTS-BANNER: {'live (Position ' + str(pos) + ' von ' + str(len(s.get('block_order') or [])) + ')' if da else 'nicht live'} · Datei md5 {md5[:8]}"


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            print(zeile())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"WEIHNACHTS-BANNER: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    from main_theme import gid
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    grund = abbruch_grund(zur)
    if grund:
        print(grund)
        return 5
    th = gid(frisch=True)
    raw, md5 = lesen(th)
    try:
        neu, meld = neu_inhalt(raw, zurueck=zur)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed): {e}")
        return 3
    print("Theme", th, "| Datei md5", md5, "|", "; ".join(meld) or "nichts zu tun")
    kopf0, j0 = zerlegen(raw)
    print("Formatierung stabil (Neu-Serialisierung ohne Änderung = Original):", json.dumps(j0, ensure_ascii=False, indent=2) == raw[len(kopf0):])
    if not meld:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    raw2, md5_2 = lesen(th)                      # md5-Fenster: nichts darf sich seit dem Lesen geändert haben
    if md5_2 != md5:
        print(f"ABBRUCH: Datei hat sich geändert ({md5} → {md5_2}) — erneut starten")
        return 4
    if not os.path.exists(SICH):
        open(SICH, "w", encoding="utf-8").write(raw)
        print("Sicherung:", os.path.relpath(SICH, os.path.join(HIER, "..")))
    schreiben(th, neu)
    ok = False
    for _ in range(8):                           # das Rücklesen hinkt kurz hinterher (Prüfsumme neu, Inhalt alt) — geduldig warten
        time.sleep(2.5)
        raw3, md5_3 = lesen(th)
        ok = (BLOCK not in raw3) if zur else (BLOCK in raw3 and TEXT in raw3)
        if ok:
            break
    print(("RÜCKGELESEN ✓" if ok else "⚠️ RÜCKLESEN FEHLT") + f" md5 {md5} → {md5_3}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
