#!/usr/bin/env python3
"""cj_urteil.py — frische CJ-Verfügbarkeitsfrage je Shop-SKU (05.12.2026, Betreiber «cj details … gleich oder besser»). SCHREIBT NICHTS.

ANLASS: Beim Abgleich der 24 Uhren der Anzeigen-Testliste war CJ bei ZWEI Uhren «Product has been removed from shelves» (API 1602002),
im Shop standen sie ACTIVE, und `dropship/_cj_verfuegbarkeit.txt` führte beide als «ok» (prüft jedes Produkt nur EINMAL). Wer Werbung auf eine
Liste legt, fragt CJ deshalb JETZT, nicht das Ledger. Dieselbe Regel wie `automation/cj_ausgelistet_sichtbar.py` (dort die Begründung):

    ok       CJ liefert das Produkt (code 200/0 mit pid)
    weg      CJ 1602002 «removed from shelves»  → NICHT bewerben, im Shop DRAFT + Tags cj-entfernt / cj-entfernt-<datum>
    unklar   CJ 1602001 «Produkt unbekannt» — ein Urteil über die Abfrage, keins über das Produkt
    eimer    CJ-Tagespunkte leer (16900500) — Kontozustand, kein Produkturteil
    None     Netz/Drossel/sonst nichts

Für eine Werbeliste zählt NUR «ok» (fail-closed): jedes andere Ergebnis nimmt das Produkt aus der Liste.
Eigene Taktung (2.2 s): automation/cj_takt kann hinter Vorrang-Skripten bis zu 90 Min. warten.

    python3 tools/cj_urteil.py --selbsttest
    python3 tools/cj_urteil.py SKU [SKU …]        # fragt CJ je SKU (10–20 Punkte)
"""
import json, os, sys, time, urllib.parse, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HIER), "automation"))
ABSTAND = 2.2
_letzter = [0.0]


def urteil_aus_antwort(j):
    """Rein. j = geparste CJ-Antwort (dict) oder None → 'ok' | 'weg' | 'unklar' | 'eimer' | None."""
    if not isinstance(j, dict):
        return None
    code = str(j.get("code"))
    if code == "1602002":
        return "weg"
    if code in ("200", "0") and isinstance(j.get("data"), dict) and j["data"].get("pid"):
        return "ok"
    if code == "16900500":
        return "eimer"
    if code == "1602001":
        return "unklar"
    return None


def _get(pfad, tok):
    for v in range(5):
        w = ABSTAND - (time.time() - _letzter[0])
        if w > 0:
            time.sleep(w)
        _letzter[0] = time.time()
        try:
            r = urllib.request.Request("https://developers.cjdropshipping.com/api2.0/v1/" + pfad, headers={"CJ-Access-Token": tok})
            j = json.loads(urllib.request.urlopen(r, timeout=30).read())
        except Exception:
            time.sleep(2 + v * 2)
            continue
        if str(j.get("code")) == "1600200" or "Too Many" in str(j.get("message")):
            time.sleep(2 + v * 2)
            continue
        return j
    return None


def frage(sku, tok=None):
    """Frische Frage ohne Zwischenspeicher. → (urteil, (feld, wert) oder None)."""
    import cj_sku
    q = cj_sku.abfrage(str(sku or "").strip())
    if not q:
        return None, None
    if tok is None:
        tok = json.load(open("/tmp/cj_token.json"))["accessToken"]
    j = _get("product/query?" + q[0] + "=" + urllib.parse.quote(q[1], safe=""), tok)
    return urteil_aus_antwort(j), q


def frage_voll(sku, tok=None):
    """Wie `frage`, liefert zusätzlich die CJ-Produktdaten (nur bei «ok», sonst None): (urteil, (feld, wert) oder None, daten oder None)."""
    import cj_sku
    q = cj_sku.abfrage(str(sku or "").strip())
    if not q:
        return None, None, None
    if tok is None:
        tok = json.load(open("/tmp/cj_token.json"))["accessToken"]
    j = _get("product/query?" + q[0] + "=" + urllib.parse.quote(q[1], safe=""), tok)
    u = urteil_aus_antwort(j)
    return u, q, (j.get("data") if u == "ok" else None)


def selbsttest():
    fehler = 0

    def ok(name, bed):
        nonlocal fehler
        fehler += (not bed)
        print(("  ok     " if bed else "  FEHLER ") + name)
    ok("ok: code 200 mit pid", urteil_aus_antwort({"code": 200, "data": {"pid": "1"}}) == "ok")
    ok("ok: code 0 mit pid", urteil_aus_antwort({"code": 0, "data": {"pid": "1"}}) == "ok")
    ok("kein ok ohne pid (leere Daten sind kein Beweis)", urteil_aus_antwort({"code": 200, "data": {}}) is None and urteil_aus_antwort({"code": 200, "data": None}) is None)
    ok("kein ok bei fremdem Code mit pid", urteil_aus_antwort({"code": 1600001, "data": {"pid": "1"}}) is None)
    ok("weg: 1602002 (auch als Text)", urteil_aus_antwort({"code": 1602002}) == "weg" and urteil_aus_antwort({"code": "1602002", "message": "Product has been removed from shelves"}) == "weg")
    ok("unklar: 1602001", urteil_aus_antwort({"code": 1602001}) == "unklar")
    ok("eimer: 16900500", urteil_aus_antwort({"code": 16900500}) == "eimer" and urteil_aus_antwort({"code": "16900500"}) == "eimer")
    ok("Drossel 1600200 und Unsinn → None", urteil_aus_antwort({"code": 1600200}) is None and urteil_aus_antwort(None) is None and urteil_aus_antwort("x") is None and urteil_aus_antwort({}) is None)
    ok("«weg» schlägt ein mitgeliefertes pid (nur 1602002 entscheidet)", urteil_aus_antwort({"code": 1602002, "data": {"pid": "1"}}) == "weg")
    try:  # Unsinn-Filter live: eine Produkt-ID, die es nicht gibt, darf NIE «ok» sein
        u, q = frage("CJ-1234567890123456789")
        if u == "eimer":
            print("  (live übersprungen: CJ-Tagespunkte leer — die reinen Fälle oben gelten weiter)")
        else:
            ok(f"live: unbekannte Produkt-ID ist nicht «ok» (Antwort {u!r}, Abfrage {q})", u != "ok" and q == ("pid", "1234567890123456789"))
        ok("live: keine CJ-SKU → keine Abfrage (None, None)", frage("LX-GESCHENKKARTE") == (None, None) and frage_voll("LX-GESCHENKKARTE") == (None, None, None))
    except Exception as e:
        ok("live: " + str(e)[:100], False)
    print(f"cj_urteil selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a or not a:
        sys.exit(selbsttest())
    for s in a:
        u, q = frage(s)
        print(f"{s}\t{u}\t{q}")
