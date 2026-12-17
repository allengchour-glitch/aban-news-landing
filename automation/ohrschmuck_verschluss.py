#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ohrschmuck_verschluss.py — «Ohrclip/Ohrklemme» und «ohne Ohrloch/Piercing» nur mit Lieferanten-Beleg (17.12.2026).

Quelle schliessen (dropship/OHRSCHMUCK-QUELLE-1712.md): CJ nennt Ohrstecker, Haken und Huggie-Creolen «Ear Clip»,
«Ear Cuffs», «Clip Earrings», «Ear Bone Clip»; die Text-KI machte daraus Klemm-Titel und Ohrloch-Versprechen.
EINE Regel: automation/data/ohrschmuck_verschluss_regel.json. Importer-Zwilling: automation/ohrschmuck_verschluss.mjs
(läuft in cj_copy_prompt.fallenSicher, also in allen drei CJ-Importern). Bestandswächter bleibt
automation/ohrloch_versprechen_wache.py (liest den Shop, schreibt nie). Diese Datei schreibt NIE in den Shop.

  python3 automation/ohrschmuck_verschluss.py --selbsttest   # Kanarien aus der Regeldatei, Exit 0/1
  python3 automation/ohrschmuck_verschluss.py --mutation     # jede Schutzbedingung einzeln aus → mind. 1 Kanarie rot
"""
import json
import os
import re
import sys

REGEL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "ohrschmuck_verschluss_regel.json"), encoding="utf-8"))
I = re.I


def _rx(k):
    return re.compile(REGEL[k], I)


OHR_DE, OHR_EN, KEIN = _rx("ohrschmuck_de"), _rx("ohrschmuck_en"), _rx("kein_ohrschmuck")
BELEG, BELEG_CUFF = _rx("beleg_ohne_loch"), _rx("beleg_cuff")
VERSPRECHEN, VERNEINT = _rx("versprechen"), _rx("verneint_vor")
TITEL_WEG = _rx("titel_versprechen_weg")
VERBOTEN_T, CUFF_T = _rx("titel_wort_verboten"), _rx("titel_cuff_wort")
ERSATZ = [(re.compile(a, I), b, c) for a, b, c in REGEL["wort_ersatz"]]
ARTIKEL = [(re.compile(a), m) for a, m in REGEL["artikel_fem"]]
KANARIEN = REGEL["kanarien"]
NICHT_NACH = _rx("ersatz_nicht_nach")

# Schutzbedingungen (Namen = Mutationsprobe; leer = alle an)
SCHUTZ = ["gate", "kein_ohrschmuck", "beleg", "beleg_magnet_eng", "beleg_clip_eng", "beleg_cuff", "verneinung",
          "piercing", "titel_ersatz", "titel_versprechen", "text_streichen", "text_ersatz", "artikel", "kompositum", "ersatz_verneint"]


def _flach(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()


def ist_ohrschmuck(titel, name_en, aus=frozenset()):
    t, n = titel or "", name_en or ""
    if "kein_ohrschmuck" not in aus and (KEIN.search(t) or KEIN.search(n)):
        return False
    if "gate" in aus:
        return True
    return bool(OHR_DE.search(t) or OHR_EN.search(n) or OHR_EN.search(t))


def hat_beleg(name_en, quelle, aus=frozenset()):
    s = f"{name_en or ''} {_flach(quelle)}"
    if "beleg" in aus:
        return False
    if "beleg_magnet_eng" in aus and re.search(r"magnet", s, I):
        return True
    if "beleg_clip_eng" in aus and re.search(r"clip", s, I):
        return True
    return bool(BELEG.search(s))


def hat_cuff_beleg(name_en, quelle, aus=frozenset()):
    return "beleg_cuff" not in aus and bool(BELEG_CUFF.search(f"{name_en or ''} {_flach(quelle)}"))


def _versprechen_rx(aus):
    if "piercing" not in aus:
        return VERSPRECHEN
    return re.compile(REGEL["versprechen"].replace("|piercings?", ""), I)


def versprechen(text, aus=frozenset()):
    """Erste NICHT verneinte Ohrloch-/Piercing-Aussage oder None (Text darf HTML sein)."""
    t = _flach(text)
    for m in _versprechen_rx(aus).finditer(t):
        if "verneinung" in aus or not VERNEINT.search(t[max(0, m.start() - 30):m.start()]):
            return m.group(0)
    return None


def _ersetzen(s, cuff, aus):
    if "artikel" not in aus:
        for rx, mp in ARTIKEL:
            s = rx.sub(lambda m: mp.get(m.group(1), m.group(1)) + m.group(2), s)
    for rx, ohne, mit in ERSATZ:
        def f(m, ziel=(mit if cuff else ohne)):
            if "ersatz_verneint" not in aus and NICHT_NACH.search(m.string[max(0, m.start() - 40):m.start()]):
                return m.group(0)   # «keine Ohrklemmen», «Bezeichnung Ohrclip»: Klarstellung, kein Versprechen
            vor = m.string[m.start() - 1] if m.start() > 0 else ""
            if "kompositum" not in aus and re.match(r"[a-zäöüß]", vor, I):
                return ziel[0].lower() + ziel[1:]
            return ziel
        s = rx.sub(f, s)
    return s


def _text_saeubern(html, cuff, aus):
    vrx = _versprechen_rx(aus)

    def schlecht(seg):
        t = _flach(seg)
        for m in vrx.finditer(t):
            if "verneinung" in aus or not VERNEINT.search(t[max(0, m.start() - 30):m.start()]):
                return True
        return False

    h = html or ""
    if "text_streichen" not in aus:
        h = re.sub(r"<li>(.*?)</li>", lambda m: "" if schlecht(m.group(1)) else m.group(0), h, flags=re.S | re.I)

        def p_fix(m):
            teile = re.split(r"(?<=[.!?])(?!\d)\s+", m.group(1))
            bleibt = [x for x in teile if not schlecht(x)]
            if len(bleibt) == len(teile):
                return m.group(0)
            neu = " ".join(bleibt).strip()
            return f"<p>{neu}</p>" if neu else ""
        h = re.sub(r"<p>(.*?)</p>", p_fix, h, flags=re.S | re.I)
        h = re.sub(r"<ul>\s*</ul>", "", h, flags=re.I)
    if "text_ersatz" not in aus:
        h = re.sub(r"(<[^>]*>)|([^<]+)", lambda m: m.group(1) or _ersetzen(m.group(2), cuff, aus), h)
    return h


def ohrschmuck_sicher(titel, html, name_en="", quelle="", aus=frozenset()):
    """→ (titel, html, gruende). Ändert nur Ohrschmuck ohne Lieferanten-Beleg für «ohne Ohrloch»."""
    if not ist_ohrschmuck(titel, name_en, aus) or hat_beleg(name_en, quelle, aus):
        return titel, html, []
    cuff = hat_cuff_beleg(name_en, quelle, aus)
    gr = []
    t = titel or ""
    if "titel_ersatz" not in aus:
        t2 = _ersetzen(t, cuff, aus)
        if t2 != t:
            gr.append("titel-wort")
        t = t2
    if "titel_versprechen" not in aus:
        t2 = re.sub(r"\s{2,}", " ", TITEL_WEG.sub("", t)).strip(" –—-,")
        if t2 != t:
            gr.append("titel-versprechen")
        t = t2
    h = _text_saeubern(html, cuff, aus)
    if h != (html or ""):
        gr.append("text")
    return t, h, gr


def eigenschaften(titel, html):
    return {"clip_titel": bool(VERBOTEN_T.search(titel or "")), "cuff_titel": bool(CUFF_T.search(titel or "")),
            "versprechen": bool(versprechen(titel) or versprechen(html))}


def kanarien_fehler(aus=frozenset()):
    fehl = []
    for k in KANARIEN:
        t, h, _ = ohrschmuck_sicher(k["titel"], k["html"], k["name_en"], k["quelle"], aus)
        e = eigenschaften(t, h)
        e["unveraendert"] = (t == k["titel"] and h == k["html"])
        s = k["soll"]
        falsch = [x for x in ("clip_titel", "cuff_titel", "versprechen", "unveraendert") if e[x] != s[x]]
        if "titel" in s and t != s["titel"]:
            falsch.append(f"titel «{t}»")
        if "html_enthaelt" in s and s["html_enthaelt"] not in h:
            falsch.append(f"html ohne «{s['html_enthaelt']}»")
        if falsch:
            fehl.append((k["name"], falsch, t, h))
    return fehl


def selbsttest():
    f = kanarien_fehler()
    for n, falsch, t, h in f:
        print(f"  ✗ {n}: {', '.join(falsch)} | {t} | {_flach(h)[:120]}")
    print(f"OHRSCHMUCK-VERSCHLUSS-TEST: {len(KANARIEN) - len(f)}/{len(KANARIEN)} Kanarien ok")
    return 0 if not f else 1


def mutation():
    if kanarien_fehler():
        print("OHRSCHMUCK-VERSCHLUSS-MUTATION: Grundzustand schon rot"); return 1
    tot = []
    for s in SCHUTZ:
        n = len(kanarien_fehler(frozenset([s])))
        print(f"  {'✓' if n else '✗'} ohne «{s}»: {n} Kanarie(n) rot")
        if not n:
            tot.append(s)
    print(f"OHRSCHMUCK-VERSCHLUSS-MUTATION: {len(SCHUTZ) - len(tot)}/{len(SCHUTZ)} Schutzbedingungen bewacht" + (f" — unbewacht: {', '.join(tot)}" if tot else ""))
    return 0 if not tot else 1


if __name__ == "__main__":
    if "--mutation" in sys.argv:
        sys.exit(mutation())
    sys.exit(selbsttest())
