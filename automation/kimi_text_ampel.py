#!/usr/bin/env python3
"""KIMI-TEXT — Ampelzeile für die bezahlte letzte Reserve der Textkette (groq_text.mjs, 06.12.2026).

Die Importer holen Titel + Beschreibung zuerst gratis (Groq, Gemini-Gratis), dann DeepSeek, dann Kimi k2.6 (bezahlt, Tagesdeckel + Boden). Ein bezahlter Ersatz, der still
übernimmt, macht aus einem Ausfall eine Rechnung (14.09., Gemini: neun Tage) — darum steht jede Anfrage als Zeile in /tmp/kimi_text_log.tsv und diese Zeile zeigt den Tagesstand.
Kein Netz. Liest nur die zwei Dateien des Moduls (KIMI_LOG_DATEI, KIMI_SPERRE_DATEI).

  python3 automation/kimi_text_ampel.py --zeile       eine Zeile für den Aufseher (engine_keepalive.sh)
  python3 automation/kimi_text_ampel.py --selbsttest  Gegenprobe (Exit 0 = alles grün)
"""
import json, os, sys, time, tempfile, datetime

LOG = os.environ.get("KIMI_LOG_DATEI", "/tmp/kimi_text_log.tsv")
SPERRE = os.environ.get("KIMI_SPERRE_DATEI", "/tmp/kimi_text_sperre.json")


def _zahl(name, vorgabe):
    try:
        v = os.environ.get(name)
        return float(v) if v not in (None, "") else vorgabe
    except ValueError:
        return vorgabe


def stand(jetzt=None, log=None, sperre=None, hat_schluessel=None, tag_max=None, boden=None):
    jetzt = time.time() if jetzt is None else jetzt
    log = LOG if log is None else log
    sperre = SPERRE if sperre is None else sperre
    hat = bool((os.environ.get("KIMI_API_KEY") or "").strip()) if hat_schluessel is None else hat_schluessel
    tag_max = _zahl("KIMI_TAG_MAX_USD", 1.0) if tag_max is None else tag_max
    boden = _zahl("KIMI_MIN_GUTHABEN_USD", 8.0) if boden is None else boden
    tag = datetime.datetime.utcfromtimestamp(jetzt).strftime("%Y-%m-%d")
    usd, n, erfunden, verworfen = 0.0, 0, 0, 0
    try:
        for z in open(log, encoding="utf-8"):
            sp = z.rstrip("\n").split("\t")
            if not sp[0].startswith(tag) or len(sp) < 7:
                continue
            try:
                usd += float(sp[1])
            except ValueError:
                continue
            if sp[6] == "ok":
                n += 1
            elif sp[6].startswith("erfundene-zahlen"):
                erfunden += 1
            elif sp[6].startswith("verworfen-zahlen"):
                verworfen += 1
    except OSError:
        pass
    s = {}
    try:
        s = json.load(open(sperre)) or {}
    except Exception:
        pass
    bis = float(s.get("bis") or 0) / 1000
    gesetzt = float(s.get("gesetzt") or 0) / 1000
    aktiv = jetzt < bis <= jetzt + 8 * 3600 and not gesetzt > jetzt + 120      # wie kimiSperreLesen() im Modul: unplausibel = keine Sperre
    guth = s.get("guthaben")
    return dict(hat=hat, usd=usd, n=n, erfunden=erfunden, verworfen=verworfen, tag_max=tag_max, boden=boden, sperre=(s.get("grund"), bis) if aktiv else None,
                guthaben=float(guth) if isinstance(guth, (int, float)) else None)


def zeile(st):
    if not st["hat"]:
        return "KIMI-TEXT: aus (kein KIMI_API_KEY) — Textkette endet bei Groq/Gemini/DeepSeek"
    teile = [f"heute ${st['usd']:.2f} von ${st['tag_max']:.2f} · {st['n']} Texte"]
    if st["erfunden"] or st["verworfen"]:
        teile.append(f"{st['erfunden']}× erfundene Zahl bemerkt, {st['verworfen']} Produkte deshalb verworfen")
    if st["guthaben"] is not None:
        teile.append(f"Guthaben ${st['guthaben']:.2f} (Boden ${st['boden']:.0f})")
    warn = False
    if st["sperre"]:
        grund, bis = st["sperre"]
        warn = grund in ("schluessel", "guthaben", "boden")
        teile.append(("GESPERRT " if warn else "kurz gesperrt ") + f"bis {time.strftime('%H:%M', time.gmtime(bis))} UTC ({grund})")
    elif st["usd"] >= st["tag_max"]:
        teile.append("Tagesdeckel erreicht — bis 00:00 UTC nur Groq/Gemini gratis")
    return ("⚠️ " if warn else "") + "KIMI-TEXT: " + " · ".join(teile)


def selbsttest():
    n = fehler = 0

    def pruefe(name, ist, soll):
        nonlocal n, fehler
        n += 1
        if ist != soll:
            fehler += 1
            print(f"FEHLER {name}: {ist!r} ≠ {soll!r}")

    jetzt = time.time()
    heute = datetime.datetime.utcfromtimestamp(jetzt).strftime("%Y-%m-%dT12:00:00.000Z")
    gestern = datetime.datetime.utcfromtimestamp(jetzt - 86400).strftime("%Y-%m-%dT12:00:00.000Z")
    with tempfile.TemporaryDirectory() as d:
        log, sp = os.path.join(d, "log.tsv"), os.path.join(d, "sperre.json")
        open(log, "w").write(f"{gestern}\t5.000000\t2200\t2048\t220\tkimi-k2.6\tok\n{heute}\t0.001352\t2200\t2048\t220\tkimi-k2.6\tok\n{heute}\t0.001352\t2200\t2048\t220\tkimi-k2.6\tok\n{heute}\t0.000000\t\t\t\tkimi-k2.6\terfundene-zahlen:2032 | Remote\n{heute}\t0.000000\t\t\t\tkimi-k2.6\tverworfen-zahlen:2032 | Remote\n")
        st = stand(jetzt, log, sp, True, 1.0, 8.0)
        pruefe("zählt nur heute (gestern 5 USD nicht)", (round(st["usd"], 6), st["n"], st["erfunden"]), (0.002704, 2, 1))
        pruefe("Zeile ohne Sperre", zeile(st), "KIMI-TEXT: heute $0.00 von $1.00 · 2 Texte · 1× erfundene Zahl bemerkt, 1 Produkte deshalb verworfen")
        pruefe("ohne Schlüssel", zeile(stand(jetzt, log, sp, False, 1.0, 8.0)).startswith("KIMI-TEXT: aus"), True)
        open(sp, "w").write(json.dumps({"bis": (jetzt + 3000) * 1000, "gesetzt": jetzt * 1000, "grund": "boden", "guthaben": 7.6}))
        z = zeile(stand(jetzt, log, sp, True, 1.0, 8.0))
        pruefe("Boden → ⚠️ GESPERRT", (z.startswith("⚠️ KIMI-TEXT"), "GESPERRT" in z, "(boden)" in z, "Guthaben $7.60" in z), (True, True, True, True))
        open(sp, "w").write(json.dumps({"bis": (jetzt + 300) * 1000, "gesetzt": jetzt * 1000, "grund": "stoerung"}))
        z = zeile(stand(jetzt, log, sp, True, 1.0, 8.0))
        pruefe("Störung → keine ⚠️-Meldung, nur Hinweis", (z.startswith("KIMI-TEXT"), "kurz gesperrt" in z), (True, True))
        open(sp, "w").write(json.dumps({"bis": (jetzt + 90 * 3600) * 1000, "gesetzt": jetzt * 1000, "grund": "schluessel"}))
        pruefe("unplausible Sperre (90 h voraus) zählt nicht", "gesperrt" in zeile(stand(jetzt, log, sp, True, 1.0, 8.0)).lower(), False)
        open(sp, "w").write(json.dumps({"bis": (jetzt - 10) * 1000, "gesetzt": (jetzt - 600) * 1000, "grund": "schluessel"}))
        pruefe("abgelaufene Sperre zählt nicht", "gesperrt" in zeile(stand(jetzt, log, sp, True, 1.0, 8.0)).lower(), False)
        os.remove(sp)
        pruefe("Deckel erreicht", "Tagesdeckel erreicht" in zeile(stand(jetzt, log, sp, True, 0.002, 8.0)), True)
        pruefe("keine Dateien: Zeile bleibt, 0 Texte", zeile(stand(jetzt, os.path.join(d, "fehlt.tsv"), sp, True, 1.0, 8.0)), "KIMI-TEXT: heute $0.00 von $1.00 · 0 Texte")
    print(f"{'SELBSTTEST OK' if not fehler else 'SELBSTTEST FEHLER'} (kimi_text_ampel, {n} Prüfungen)")
    return 0 if not fehler else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    print(zeile(stand()))
