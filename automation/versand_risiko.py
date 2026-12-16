#!/usr/bin/env python3
"""Versand-Risikoklasse «Drohne / Lithium-Akkupack» — EINE Regel für Bestellmotor und Bestell-Ampel.

16.12.2026 (Folge von LX1061 → LX1064/LX1066, dropship/CJ-DROHNEN-LINIE-1712.md):
  * «CJPacket Sensitive», «CJPacket EQ Sensitive» und «(CJPacket) Ordinary VIP» laufen nach CH über den Spediteur
    equick (Sendungsnummer EQKPT…). equick weist Drohnen als verbotene Ware ab: LX1061 (M22-Drohne) kam am 14.12. nach
    Shanghai zurück. Nur die YT-/YunExpress-Linien gingen bisher an Yunexpress. CJ-Support schlug «CJPacket Sensitive Z» vor.
  * Ein Angebot von freightCalculate heisst NICHT, dass die Linie Drohnen annimmt (Lehre #1017). Darum wählt der Motor
    für diese Klasse NUR aus einer Vorzugsliste (Z → YunExpress Sensitive → andere YT/Yun-Linien) und nie aus dem
    übrigen Angebot. Die Sperrliste dropship/_versand_sperre_drohne.txt nimmt darüber hinaus jede Linie heraus, auch eine,
    die sonst auf die Vorzugsliste passen würde («wort: Ordinary» = Linien für Ware OHNE Akku, «wort: EQ» = equick).
  * Findet sich keine erlaubte Linie, legt der Motor NICHTS an, sondern schreibt einen Vorab-Fall
    (dropship/_cj_drohne_vorab.jsonl), aus dem cj_nachfrage_queue.py die CJ-Mail «drohne_linie_vorab» baut.

Dieses Modul hat KEINE Abhängigkeiten (läuft auch in der Engine-Kopie der Zahlungswache). Pfade relativ zu $REPO,
sonst zum Repo dieses Moduls. Aufruf: python3 automation/versand_risiko.py --selbsttest
"""
import datetime as dt
import json
import os
import re

# Gemeinsamer Test (vorher nur in bestell_ampel.py). «lipo» ohne Wortgrenze traf Lipolyse/Lipo-Laser/Lipobalm (Prüfer 16.12.).
DROHNE_AKKU = re.compile(r"drohne|quadcopter|quadrocopter|\bfpv\b|\buav\b|powerbank|power bank|ersatz-?akku|akku-?pack|\blipo\b(?!-?laser)", re.I)

_HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("REPO") or os.path.dirname(_HIER)
SPERRE_DATEI = os.path.join(REPO, "dropship", "_versand_sperre_drohne.txt")
VORAB_DATEI = os.path.join(REPO, "dropship", "_cj_drohne_vorab.jsonl")

# Rückfall, falls die Datei fehlt (z. B. frische Engine-Kopie): dieselben Einträge wie die Datei — nie «leer = alles erlaubt».
SPERRE_VORGABE = ["CJPacket Sensitive", "CJPacket EQ Sensitive", "CJPacket Ordinary VIP", "Ordinary VIP", "wort: EQ", "wort: Ordinary"]
VORZUG = [("CJPacket Sensitive Z", 1), ("YunExpress Sensitive", 2)]          # exakter Name → Rang
YUN_YT = re.compile(r"\byun|\byt\b", re.I)                                    # «andere YT/Yun-Linien» → Rang 3
MEHRPREIS_MAX_USD = 6.0


def ist_drohne_akku(texte):
    """texte = Titel/Variantentitel der Positionen → True, wenn mindestens eine Position eine Drohne oder ein Akkupack ist."""
    return any(DROHNE_AKKU.search(t or "") for t in texte or [])


def _n(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def lade_sperre(pfad=None):
    """→ Liste der Einträge (exakte Namen bzw. «wort: X»). Datei fehlt/unlesbar → SPERRE_VORGABE (fail-closed)."""
    try:
        zeilen = [z.split("#", 1)[0].strip() for z in open(pfad or SPERRE_DATEI, encoding="utf-8")]
        return [z for z in zeilen if z]
    except OSError:
        return list(SPERRE_VORGABE)


def gesperrt(name, sperre):
    n = _n(name)
    for e in sperre:
        if _n(e).startswith("wort:"):
            w = _n(e)[5:].strip()
            if w and re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", n):
                return True
        elif _n(e) == n:
            return True
    return False


def rang(name):
    n = _n(name)
    for v, r in VORZUG:
        if _n(v) == n:
            return r
    return 3 if YUN_YT.search(name or "") else None


def waehle_drohne(opts, sperre=None):
    """opts = freightCalculate-Optionen. → (wahl|None, hinweise). Wählt NUR eine nicht gesperrte Vorzugslinie (Rang, dann Preis).
    Hinweis «Mehrpreis», wenn die Wahl mehr als MEHRPREIS_MAX_USD über der billigsten angebotenen Linie liegt."""
    sperre = lade_sperre() if sperre is None else sperre
    kand = [o for o in opts or [] if o.get("logisticPrice") is not None and rang(o.get("logisticName")) and not gesperrt(o.get("logisticName"), sperre)]
    if not kand:
        return None, ["DROHNE: keine drohnentaugliche Linie → CJ-Mail"]
    wahl = min(kand, key=lambda o: (rang(o["logisticName"]), float(o["logisticPrice"])))
    billigst = min(float(o["logisticPrice"]) for o in opts if o.get("logisticPrice") is not None)
    mehr = float(wahl["logisticPrice"]) - billigst
    hin = []
    if mehr > MEHRPREIS_MAX_USD:
        hin.append(f"DROHNE: Linie {wahl['logisticName']} kostet USD {mehr:.2f} mehr als die billigste → Marge prüfen")
    return wahl, hin


def vorab_merken(lx, ware, angebot, pfad=None, jetzt=None):
    """Vorab-Fall für cj_nachfrage_queue (Grund drohne_linie_vorab). Ein Eintrag je LX; wirft nie. → True, wenn neu geschrieben."""
    pfad = pfad or VORAB_DATEI
    try:
        if os.path.exists(pfad):
            for z in open(pfad, encoding="utf-8"):
                try:
                    if json.loads(z).get("lx") == lx:
                        return False
                except ValueError:
                    continue
        jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
        e = {"lx": lx, "erstellt": jetzt.strftime("%Y-%m-%dT%H:%MZ"), "ware": (ware or "")[:60],
             "angebot": [f"{o.get('logisticName')} {o.get('logisticPrice')}" for o in (angebot or [])][:12]}
        with open(pfad, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
        return True
    except OSError:
        return False


def vorab_lesen(pfad=None):
    aus = []
    try:
        for z in open(pfad or VORAB_DATEI, encoding="utf-8"):
            try:
                aus.append(json.loads(z))
            except ValueError:
                continue
    except OSError:
        pass
    return aus


# ── Kanarien: Optionen GEMESSEN (dropship/_cj_versandoptionen.tsv bzw. freightCalculate Konto 2, 16./16.12.2026) ──
def _o(liste):
    return [{"logisticName": n, "logisticPrice": p, "logisticAging": a} for n, p, a in liste]


M22 = _o([("CJPacket EQ Sensitive", 14.65, "6-10"), ("YunExpress Sensitive", 16.47, "8-17"), ("CJPacket Sensitive", 15.91, "5-10"),
          ("CJPacket Sensitive Pro", 18.88, "15-35"), ("CJPacket Liquid Line", 16.75, "5-10"), ("PostNL", 21.11, "15-45"),
          ("CJPacket Postal", 21.99, "12-50")])           # #1064, M22 6K 3 Akkus (vid 2506130550021601400)
F8 = _o([("CJPacket EQ Sensitive", 22.17, "6-10"), ("YunExpress Sensitive", 26.04, "8-17"), ("CJPacket Sensitive", 24.45, "5-10"),
         ("CJPacket Sensitive Pro", 28.73, "15-35"), ("CJPacket Liquid Line", 25.65, "5-10"), ("PostNL", 32.01, "15-45"),
         ("CJPacket Postal", 35.07, "12-50")])            # #1066, F8 8K (vid 1519975296387264513)
KLEIN = _o([("YunExpress Ordinary", 8.29, "8-15"), ("CJPacket YT Ordinary", 7.86, "9-10"), ("CJPacket EQ Ordinary", 8.37, "5-9"),
            ("CJPacket Ordinary VIP", 8.16, "7-10"), ("CJPacket Ordinary F", 8.51, "5-12"), ("YunExpress Sensitive", 9.03, "8-17"),
            ("CJPacket Ordinary", 8.83, "5-11"), ("CJPacket Sensitive", 8.88, "5-10"), ("CJPacket EQ Sensitive", 9.11, "6-10"),
            ("CJPacket Eub", 9.34, "12-50"), ("CJPacket Liquid Line", 9.43, "5-10"), ("CJPacket Sensitive Pro", 10.77, "15-35"),
            ("CJPacket Fast Ordinary", 9.77, "5-8"), ("CJPacket Postal", 11.22, "12-50"), ("PostNL", 12.14, "15-45"),
            ("DHL Official", 37.19, "3-7")])               # #1063 (kleine Ware, volles Angebot)
NUR_ORD_EQ = [o for o in KLEIN if "Ordinary" in o["logisticName"] or "EQ" in o["logisticName"]]   # kein Sensitive-Angebot


def kanarien(sperre):
    """→ Liste (name, ok). Mit der echten Sperrliste müssen alle ok sein; mit leerer Sperrliste muss mindestens einer kippen."""
    def wahl(opts):
        w, _ = waehle_drohne(opts, sperre)
        return w and w["logisticName"]
    return [
        ("M22-Drohne → YunExpress Sensitive (nicht EQ Sensitive 14.65)",
         ist_drohne_akku(["M22 Drohne mit 4K- oder 6K-Kamera und bürstenlosem Motor", "6K · 3 Akkus"]) and wahl(M22) == "YunExpress Sensitive"),
        ("F8 8K → YunExpress Sensitive 26.04 (Mehrpreis 3.87 ≤ 6, kein Hinweis)",
         ist_drohne_akku(["8K Drohne für Profi-Aufnahmen F8 · 8K · Gimbal"]) and wahl(F8) == "YunExpress Sensitive"
         and waehle_drohne(F8, sperre)[1] == []),
        ("Z im Angebot schlägt YunExpress", wahl(F8 + _o([("CJPacket Sensitive Z", 27.0, "7-12")])) == "CJPacket Sensitive Z"),
        ("Kinderuhr ohne Akku-Wort ist nicht in der Klasse", not ist_drohne_akku(["Kinder-Telefonuhr mit vielen Sprachen"])),
        ("Powerbank in der Klasse → YunExpress Sensitive (nicht YT Ordinary 7.86)",
         ist_drohne_akku(["Powerbank 20000 mAh"]) and wahl(KLEIN) == "YunExpress Sensitive"),
        ("nur Ordinary/EQ angeboten → keine Linie (CJ-Mail)", wahl(NUR_ORD_EQ) is None),
        ("nur equick-Sensitive angeboten → keine Linie", wahl(_o([("CJPacket Sensitive", 15.91, "5-10"), ("CJPacket EQ Sensitive", 14.65, "6-10")])) is None),
        ("Liquid Line/PostNL/Postal allein → keine Linie (unbelegt für Drohnen)",
         wahl(_o([("CJPacket Liquid Line", 16.75, "5-10"), ("PostNL", 21.11, "15-45"), ("CJPacket Postal", 21.99, "12-50")])) is None),
        ("Mehrpreis > USD 6 → Hinweis, Wahl bleibt", (lambda w: w[0] and w[0]["logisticName"] == "YunExpress Sensitive" and w[1] and "Marge prüfen" in w[1][0])(
            waehle_drohne(_o([("CJPacket EQ Sensitive", 10.0, "6-10"), ("YunExpress Sensitive", 16.5, "8-17")]), sperre))),
        ("Lipo-Laser/Lipobalm keine Drohne", not ist_drohne_akku(["Lipo-Laser Bauchgurt Lipolyse", "Lipobalm Pflege"])),
        ("LiPo Akku 3S ja, UAV ja", ist_drohne_akku(["LiPo Akku 3S 2200mAh"]) and ist_drohne_akku(["Fernbedienung bürstenloses UAV"])),
    ]


def selbsttest():
    import tempfile
    fehler = []

    def ok(name, bed):
        print(f"  {'OK  ' if bed else 'FEHL'} {name}")
        if not bed:
            fehler.append(name)

    echt = lade_sperre()
    ok("Sperrdatei gelesen und nicht leer", bool(echt))
    for n in ("CJPacket Sensitive", "CJPacket EQ Sensitive", "CJPacket Ordinary VIP", "CJPacket EQ Ordinary"):
        ok(f"gesperrt: {n}", gesperrt(n, echt))
    for n in ("CJPacket Sensitive Z", "YunExpress Sensitive"):
        ok(f"nicht gesperrt: {n}", not gesperrt(n, echt))
    ok("«wort: EQ» trifft nicht «Sequoia»-artige Teilwörter", not gesperrt("CJPacket Sequence", ["wort: EQ"]))
    for name, bed in kanarien(echt):
        ok("Kanarie: " + name, bed)
    # Gegenprobe: leere Sperrliste → mindestens eine Kanarie kippt (sonst prüft der Test die Sperrliste nicht)
    gekippt = [n for n, b in kanarien([]) if not b]
    ok(f"Gegenprobe Sperrliste leer → rot ({len(gekippt)} Kanarien kippen: {gekippt[:2]})", bool(gekippt))
    ok("Datei fehlt → Vorgabe (fail-closed), nicht leer", lade_sperre("/nicht/da.txt") == SPERRE_VORGABE)
    d = tempfile.mkdtemp()
    p = os.path.join(d, "v.jsonl")
    ok("vorab_merken schreibt neu", vorab_merken("LX9001", "M22 Drohne", M22[:2], pfad=p))
    ok("vorab_merken zweimal → kein Doppel", not vorab_merken("LX9001", "M22 Drohne", M22[:2], pfad=p) and len(vorab_lesen(p)) == 1)
    ok("vorab-Eintrag hat Angebot und Zeit", vorab_lesen(p)[0]["angebot"][0].startswith("CJPacket EQ Sensitive") and vorab_lesen(p)[0]["erstellt"][:2] == "20")
    print("SELBSTTEST", "OK" if not fehler else f"FEHLER ({len(fehler)}: {fehler})")
    return 1 if fehler else 0


if __name__ == "__main__":
    import sys
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else 0)
