#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""geschenkkarte_leiste_0212.py — die Geschenkkarte als Meldung in der Ankündigungsleiste (02.12.2026).

ANLASS: Die «LuxeStyle Geschenkkarte per E-Mail» (Produkt `luxestyle-gutschein`, CHF 25/50/100, aktiv seit 29.11.) ist das einzige Produkt,
das auch in den letzten Wochen vor Weihnachten noch rechtzeitig ankommt: CJ-Direktversand braucht 10–20 Werktage, die Karte kommt sofort
(oder am gewählten Datum) per E-Mail, ohne Versandkosten. Gemessen 02.12. an der Live-Startseite: «Geschenkkarte»/«Gutschein» kam im ganzen
Seitentext (Leiste, Menü, Inhalt, Fuss) 0× vor — nur die Produktseiten tragen den Satz «Oder die Geschenkkarte – kommt sofort per E-Mail»
(`anlass_hinweis_geschenkkarte_2711.py`). Besucherinnen, die auf der Startseite landen, erfuhren nichts davon.

WAS DAS SKRIPT TUT: legt in `sections/header-group.json` des LIVE-Themes (role MAIN, `main_theme.gid()`) einen EIGENEN Block `ls_announce_gk`
in der Sektion `header_announcements_9jGBFp` an (Reihenfolge: direkt hinter `ls_announce_3`; Aussehen = Einstellungen von `ls_announce_1`),
Text ohne «Weihnachten» — die Meldung ist ganzjährig richtig und braucht keinen Rückbau. Andere Blöcke bleiben unberührt.

  python3 automation/geschenkkarte_leiste_0212.py              # Trockenlauf: zeigt den Plan
  SCHARF=1 python3 automation/geschenkkarte_leiste_0212.py     # sichern, schreiben, zurücklesen (idempotent; auch als Tageswächter)
  python3 automation/geschenkkarte_leiste_0212.py --pruefen    # nur lesen: eine Zeile «GESCHENKKARTE-LEISTE: …»
  SCHARF=1 python3 automation/geschenkkarte_leiste_0212.py --zurueck   # NUR den eigenen Block entfernen + Aus-Marke setzen
  python3 automation/geschenkkarte_leiste_0212.py --selbsttest # ohne Netz

AUS-MARKE: `dropship/_geschenkkarte_leiste_aus.txt` (legt `--zurueck` an). Solange sie existiert, setzt der Tageswächter den Block NICHT wieder —
wer die Meldung bewusst entfernt, bekommt sie nicht täglich zurück. Löschen = wieder an.
FAIL-CLOSED: kein Schreiben, wenn das Produkt nicht ACTIVE/veröffentlicht ist (kein Link auf eine tote Seite), die Sektion fehlt oder das
Theme nicht MAIN ist. Rückweg ohne Skript: Sicherung `theme_backup/sections__header-group.json.vor-geschenkkarte-0212`.
"""
import copy, json, os, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

HG = "sections/header-group.json"
SEK, BLOCK, NACH, VORLAGE = "header_announcements_9jGBFp", "ls_announce_gk", "ls_announce_3", "ls_announce_1"
HANDLE = "luxestyle-gutschein"
TEXT = "🎁 Geschenkkarte ab CHF 25 – kommt sofort per E-Mail, ideal für kurzfristige Geschenke"
LINK = "/products/" + HANDLE
AUS = os.path.join(HIER, "..", "dropship", "_geschenkkarte_leiste_aus.txt")
SICH = os.path.join(HIER, "..", "theme_backup", "sections__header-group.json.vor-geschenkkarte-0212")


def zerlegen(raw):
    """(Kopfkommentar vor dem JSON, geparstes JSON) — Shopify-Vorlagen tragen einen /* … */-Kopf."""
    i = raw.find("{", raw.find("*/") if "*/" in raw else 0)
    return raw[:i], json.loads(raw[i:])


def zusammen(kopf, j):
    return kopf + json.dumps(j, ensure_ascii=False, indent=2)


def neuer_inhalt(raw):
    """Rein: Dateitext → neuer Dateitext mit dem Block, oder None, wenn alles schon stimmt. SystemExit, wenn die Sektion fehlt."""
    kopf, j = zerlegen(raw)
    s = (j.get("sections") or {}).get(SEK)
    if not s or VORLAGE not in s.get("blocks", {}):
        raise SystemExit(f"Sektion {SEK} oder Vorlage-Block {VORLAGE} fehlt — nichts geändert")
    b = s["blocks"].get(BLOCK)
    if b and b["settings"].get("text") == TEXT and b["settings"].get("link") == LINK and BLOCK in s["block_order"]:
        return None
    neu = copy.deepcopy(s["blocks"][VORLAGE])
    neu["settings"]["text"], neu["settings"]["link"] = TEXT, LINK
    s["blocks"][BLOCK] = neu
    o = [x for x in s["block_order"] if x != BLOCK]
    o.insert(o.index(NACH) + 1 if NACH in o else 0, BLOCK)
    s["block_order"] = o
    return zusammen(kopf, j)


def ohne_block(raw):
    """Rein: Dateitext ohne den eigenen Block (und seinen Eintrag in block_order), oder None, wenn er nicht drin steht."""
    kopf, j = zerlegen(raw)
    s = (j.get("sections") or {}).get(SEK) or {}
    if BLOCK not in s.get("blocks", {}) and BLOCK not in s.get("block_order", []):
        return None
    s["blocks"].pop(BLOCK, None)
    s["block_order"] = [x for x in s.get("block_order", []) if x != BLOCK]
    return zusammen(kopf, j)


def lesen(gql, th):
    n = gql('query($i:ID!){theme(id:$i){files(filenames:["%s"]){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}' % HG,
            {"i": th})["theme"]["files"]["nodes"]
    return n[0]["body"]["content"], n[0]["checksumMd5"]


def schreiben(gql, th, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": HG, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{HG}: userErrors {r['userErrors']}")


def produkt_ok(gql):
    p = gql('query($h:String!){productByHandle(handle:$h){status onlineStoreUrl}}', {"h": HANDLE})["productByHandle"]
    return bool(p) and p["status"] == "ACTIVE" and bool(p["onlineStoreUrl"])


def start():
    if "--selbsttest" in sys.argv:
        return
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} geschenkkarte_leiste_0212", flush=True)


def ende(rc):
    if "--selbsttest" not in sys.argv:
        print(f"FERTIG rc={rc} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return rc


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    from main_theme import gid
    scharf = os.environ.get("SCHARF") == "1"
    if scharf or "--pruefen" in sys.argv:
        start()
    try:
        th = gid()
        raw, md5 = lesen(gql, th)
        if "--zurueck" in sys.argv:
            neu = ohne_block(raw)
            if scharf:
                open(AUS, "w", encoding="utf-8").write("bewusst entfernt (--zurueck); Datei löschen = Meldung wieder an\n")
            if neu is None:
                print("GESCHENKKARTE-LEISTE: Block steht nicht drin — nichts zu entfernen" + (" (Aus-Marke gesetzt)" if scharf else ""))
                return ende(0)
            if not scharf:
                print("TROCKEN — SCHARF=1 --zurueck entfernt den Block", BLOCK); return 0
            schreiben(gql, th, neu)
            print(f"GESCHENKKARTE-LEISTE: Block {BLOCK} entfernt, Aus-Marke gesetzt")
            return ende(0)
        steht = neuer_inhalt(raw) is None
        if "--pruefen" in sys.argv:
            kopf, j = zerlegen(raw)
            o = j["sections"][SEK]["block_order"]
            print("GESCHENKKARTE-LEISTE: " + (f"✓ steht (Platz {o.index(BLOCK) + 1} von {len(o)})" if steht else "⚠️ fehlt in der Ankündigungsleiste"))
            return ende(0)
        if os.path.exists(AUS):
            print("GESCHENKKARTE-LEISTE: aus (bewusst entfernt, Marke dropship/_geschenkkarte_leiste_aus.txt)")
            return ende(0) if scharf else 0
        if steht:
            print("GESCHENKKARTE-LEISTE: ✓ steht")
            return ende(0) if scharf else 0
        if not produkt_ok(gql):
            print(f"GESCHENKKARTE-LEISTE: ⚠️ Produkt {HANDLE} ist nicht ACTIVE/veröffentlicht — kein Link auf eine tote Seite, nichts geschrieben")
            return ende(1) if scharf else 1
        neu = neuer_inhalt(raw)
        if not scharf:
            print(f"TROCKEN — SCHARF=1 legt {BLOCK} hinter {NACH} an: «{TEXT}» → {LINK}"); return 0
        os.makedirs(os.path.dirname(SICH), exist_ok=True)
        if not os.path.exists(SICH):
            open(SICH, "w", encoding="utf-8").write(raw)
        schreiben(gql, th, neu)
        ok, md5_2 = False, md5
        for _ in range(5):
            time.sleep(3)
            raw2, md5_2 = lesen(gql, th)
            if neuer_inhalt(raw2) is None:
                ok = True
                break
        print("GESCHENKKARTE-LEISTE: " + (f"gesetzt, zurückgelesen ✓ (md5 {md5} → {md5_2})" if ok else "⚠️ Rücklesen fehlt — Sicherung " + os.path.basename(SICH)))
        return ende(0 if ok else 1)
    except SystemExit as e:
        print(f"GESCHENKKARTE-LEISTE: ⚠️ {e}")
        return ende(1) if scharf else 1
    except Exception as e:  # noqa: BLE001
        print(f"GESCHENKKARTE-LEISTE: unklar ({type(e).__name__}: {str(e)[:80]})")
        return ende(2) if scharf else 2


def selbsttest():
    f, n = [], [0]

    def gl(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")
    def blk(t, link=""):
        return {"type": "_announcement", "settings": {"text": t, "link": link, "font": "var(--font-subheading--family)", "font_size": "0.875rem"}}
    kopf = "/*\n * ----\n */\n"
    basis = {"sections": {
        SEK: {"type": "header-announcements", "settings": {"speed": 6},
              "blocks": {"ls_announce_1": blk("Lieferung"), "ls_announce_2": blk("WELCOME10"), "ls_announce_3": blk("Schweizer Shop"),
                         "ls_announce_4": blk("Kostüme", "/collections/kostueme-ch-lager")},
              "block_order": ["ls_announce_3", "ls_announce_1", "ls_announce_2", "ls_announce_4"]},
        "header": {"type": "header", "blocks": {}, "block_order": []}}, "order": [SEK, "header"]}
    raw = kopf + json.dumps(basis, ensure_ascii=False, indent=2)
    neu = neuer_inhalt(raw)
    k2, j = zerlegen(neu)
    s = j["sections"][SEK]
    gl("Kopfkommentar bleibt", k2, kopf)
    gl("Block angelegt", s["blocks"][BLOCK]["settings"]["text"], TEXT)
    gl("Link gesetzt", s["blocks"][BLOCK]["settings"]["link"], LINK)
    gl("Aussehen von Vorlage-Block", {k: v for k, v in s["blocks"][BLOCK]["settings"].items() if k not in ("text", "link")},
       {k: v for k, v in basis["sections"][SEK]["blocks"][VORLAGE]["settings"].items() if k not in ("text", "link")})
    gl("Typ von Vorlage-Block", s["blocks"][BLOCK]["type"], "_announcement")
    gl("Reihenfolge: direkt hinter ls_announce_3", s["block_order"], ["ls_announce_3", BLOCK, "ls_announce_1", "ls_announce_2", "ls_announce_4"])
    fremd = {k: v for k, v in s["blocks"].items() if k != BLOCK}
    gl("fremde Blöcke unverändert", fremd, basis["sections"][SEK]["blocks"])
    gl("andere Sektionen unverändert", {k: v for k, v in j["sections"].items() if k != SEK}, {k: v for k, v in basis["sections"].items() if k != SEK})
    gl("Sektions-Einstellungen unverändert", s["settings"], basis["sections"][SEK]["settings"])
    gl("idempotent: zweiter Lauf = nichts zu tun", neuer_inhalt(neu), None)
    # alter Text im eigenen Block → wird nachgezogen, Reihenfolge ohne Doppelung
    j2 = json.loads(json.dumps(j)); j2["sections"][SEK]["blocks"][BLOCK]["settings"]["text"] = "alt"
    neu2 = neuer_inhalt(kopf + json.dumps(j2, ensure_ascii=False, indent=2))
    gl("alter Text wird aktualisiert", zerlegen(neu2)[1]["sections"][SEK]["blocks"][BLOCK]["settings"]["text"], TEXT)
    gl("keine Doppelung in block_order", zerlegen(neu2)[1]["sections"][SEK]["block_order"].count(BLOCK), 1)
    # Anker fehlt → vorn einsortieren statt Absturz
    j3 = json.loads(raw[len(kopf):]); j3["sections"][SEK]["block_order"].remove("ls_announce_3")
    gl("ohne Anker: Platz 1", zerlegen(neuer_inhalt(kopf + json.dumps(j3)))[1]["sections"][SEK]["block_order"][0], BLOCK)
    # --zurueck
    weg = ohne_block(neu)
    gl("zurück: Block weg", BLOCK in zerlegen(weg)[1]["sections"][SEK]["blocks"], False)
    gl("zurück: Reihenfolge wie vorher", zerlegen(weg)[1]["sections"][SEK]["block_order"], basis["sections"][SEK]["block_order"])
    gl("zurück: Rest wie vorher", zerlegen(weg)[1], basis)
    gl("zurück ohne Block: None", ohne_block(raw), None)
    # Fail-closed
    for name, defekt in (("ohne Sektion", {"sections": {}}),
                         ("ohne Vorlage-Block", {"sections": {SEK: {"blocks": {}, "block_order": []}}})):
        try:
            neuer_inhalt(kopf + json.dumps(defekt)); gl("Fail-closed " + name, "kein Abbruch", "Abbruch")
        except SystemExit:
            gl("Fail-closed " + name, "Abbruch", "Abbruch")
    # Text-Regeln
    gl("Text ohne «Weihnacht» (ganzjährig richtig)", "weihnacht" in TEXT.lower(), False)
    gl("Text ohne ß (Schweizer Schreibweise)", "ß" in TEXT, False)
    gl("Text höchstens 100 Zeichen (Leiste, Handy)", len(TEXT) <= 100, True)
    gl("Link ist die Produktseite", LINK, "/products/luxestyle-gutschein")
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print(f"SELBSTTEST OK ({n[0]} Prüfungen)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
