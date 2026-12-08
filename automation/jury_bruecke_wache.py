#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jury_bruecke_wache.py — macht die Jury-Brücke sichtbar (08.12.2026, Betreiber «automation verfeinern und verbessern, auch bei Social Media»).

ANLASS (gemessen 08.12.2026): ALLE API-Stufen der Reel-Jury waren leer — Gemini frei (/tmp/gemini_text_leer 04:45Z, HTTP 402), Gemini bezahlt
(/tmp/gemini_leer 05:49Z, 402), das Groq-Bildmodell auf jedem Schlüssel (/tmp/groq_leer_<n>); OpenAI ist gewollt ohne API (dropship/_openai_ohne_api.txt,
Betreiber 19.10.) und zählt nie. Die Sitzung kann als Jury einspringen (automation/jury_sitzung.py), aber kein Wächter sagte, dass sie es sollte:
Instagram stand 33 h, YouTube 22 h ohne Post, 3 von 6 ready-Reels ohne Urteil. «Kein Urteil = kein Post», und ohne Puffer steht das Posten still,
sobald die nächste Fälligkeit kommt.

WAS DER WÄCHTER TUT (nur lesen — kein API-Aufruf, kein Modell; einzige Schreibstelle ist der kleine Signatur-Cache /tmp/jury_bruecke_sigs.json):
  1. API leer? Jede Stufe einzeln: Gemini frei (Marke g.FREI_MARKE, gültig g.FREI_GUELTIG_S), Gemini bezahlt (z.GEMINI_MARKE, 6 h), Groq-Bildmodell
     (/tmp/groq_leer_<n> mit dem Bildmodell im Inhalt, JEDER Schlüssel, 6 h — wie gemini_jury.kontingent_leer(), nur mit 6 h statt der 20 Minuten der
     Poster, damit die Zeile zwischen zwei Versuchen nicht verschwindet). Ein fehlender Schlüssel = Stufe leer. API leer = ALLE Stufen leer.
     Erholt (kein Alarm): ein Eintrag im Jury-Cache, der NICHT von der Sitzung stammt (`modell` != «sitzung»), ist mehr als 15 min jünger als die jüngste
     Marke — die API liefert wieder, die Marken stehen nur noch bis zum Ablauf. (Marken derselben Anfrage liegen Sekunden vor dem Urteil; der Abstand
     trennt «eine Stufe fiel aus, die nächste antwortete» von «die Lage hat sich gedreht».)
  2. Reels mit status=ready (jury_sitzung.reels_lesen) einzeln: Urteil im Jury-Cache über DENSELBEN Schlüssel sha1(Video-Bytes + Caption)
     (jury_sitzung.sig_von) und DIESELBE Gültigkeit (jury_sitzung.cache_urteil → gemini_jury.cache_gueltig) wie beim Poster:
       ohne Urteil | gültiges OK-Urteil (= Puffer: postbar ohne API) | durchgefallen (der Poster markiert jury-skip) | nicht prüfbar (Download scheitert).
     Videos: lokale Kopie social/reels/<name>.mp4, sonst curl (höchstens 20 s je Video, 40 s insgesamt). Je (Video-URL, Caption) merkt sich der Wächter
     die Signatur 12 h in /tmp/jury_bruecke_sigs.json — der stündliche Lauf lädt also nichts, solange die Reels dieselben bleiben.
  3. Ist die API NICHT leer, endet der Lauf nach Schritt 1 (kein Download, keine CSV).

AUSGABE: GENAU EINE Zeile und NUR, wenn gehandelt werden muss — API leer UND (ready ohne Urteil > 0 ODER gültige Urteile im Puffer < PUFFER_MIN):
  ⚠️ JURY-BRÜCKE: n ready ohne Urteil, m gültige im Puffer, API leer seit hh:mm UTC — Sitzung urteilt: python3 automation/jury_sitzung.py --vorbereiten, …
Sonst keine Ausgabe (Exit 0). Ein Lauf, der nicht lesen kann, druckt «⚠️ JURY-BRÜCKE: unklar (…)» — nie Stille bei Blindheit.
«seit hh:mm» = die Zeit des jüngsten API-Urteils im Jury-Cache, falls später als die älteste frische Marke, sonst diese Marke (die letzte Stunde, in der die
API nachweislich lieferte bzw. die erste Stunde der aktuellen Ausfälle) — eine Untergrenze, kein Messwert der Sekunde.

GRENZEN (gewollt): /tmp/groq_tpd_leer.json ist der Merker der Groq-TEXT-Kette (groq_text.mjs, Produkttexte), nicht des Bildmodells — die Jury liest ihn nie, der
Wächter auch nicht. Karussell- und Pin-Urteile (Typ bild/karussell) zählt er nicht; der Rückfall auf frühere Urteile derselben Datei (gemini_jury.frueheres_urteil)
auch nicht — er zählt nur, was der Poster ohne API sicher findet. Eine Stufe, die ohne Marke ausfällt (Schlüssel ungültig), sieht er nicht. Schreibt der Textpfad (zweitmodell.groq_json mit dem Bildmodell als Ausweichmodell)
eine Groq-Marke auch für das Bildmodell, zählt sie wie eine echte — im Zweifel Alarm (gemessen 08.12. 07:55Z: Schlüssel 3, Tageslimit des TEXT-Modells).
Die Strenge «JEDER Groq-Schlüssel gemerkt» spiegelt kontingent_leer(); wer früher warnen will, tauscht in stufen_pruefen() all() gegen any() (mehr Fehlalarme).
Sammelvideos (id «montage-…», Datei social/montage_proben/): der Poster hasht die LOKALE Datei (post_guard.montageQuelle), jury_sitzung.quelle_fuer() kennt nur social/reels/ —
die Wache lädt dann die URL und hasht deren Bytes. Weichen sie von der lokalen Datei ab (Stand des Branches), stimmt der Schlüssel nicht (die Wache meldet «ohne Urteil», ein Urteil der
Sitzung fände der Poster nicht); ist die URL nicht lesbar, steht das Reel unter «nicht prüfbar». Gemessen 08.12.2026: 0 ready-Montagen (2 Montage-Zeilen, beide posted-youtube); dieselbe Lücke hat jury_sitzung.py.

WER STARTET IHN: automation/engine_keepalive.sh (eine Zeile `jury_bruecke_wache.py` hinter reel_vorrat_wache, `timeout 90`; bei Absturz oder Zeitüberschreitung druckt sie selbst
«⚠️ JURY-BRÜCKE: unklar»). Dieses Skript ruft die stündliche Keepalive-Routine auf (Zeile erscheint in deren Meldung) und alle 20 min der Aufseher (Ausgabe dann in
/tmp/engine_keepalive_vom_aufseher.log); fixer_keepalive.sh selbst enthält keinen Aufruf der Wache. Der Selbsttest samt Mutationsprobe läuft täglich über
tools/taegliche_pruefungen.py (Zeile JURY-BRUECKE-TEST → automation/test_jury_bruecke_wache.py).

  python3 automation/jury_bruecke_wache.py              # still oder EINE Zeile
  python3 automation/jury_bruecke_wache.py --erklaere   # zeigt je Stufe und je Reel, warum (liest alles, auch bei lebender API)
  python3 automation/jury_bruecke_wache.py --selbsttest # Attrappen für CSV, Cache, Marken, Zeit, Download (kein Netz, schreibt nur ins Wegwerf-Verzeichnis)
"""
import calendar
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import gemini_jury as g  # noqa: E402
import jury_sitzung as js  # noqa: E402
import zweitmodell as z  # noqa: E402

WARN = "\u26a0\ufe0f"  # MUT warn — «⚠️» MIT Variationsselektor, so beginnen alle Aufseher-Zeilen
PUFFER_MIN = 6  # gültige OK-Urteile, die ohne API postbar sind: gut 16 h bei 9 Reels am Tag (IG 2 + TikTok 4 + YouTube 3)
ERHOLT_MARGE_S = 900  # ein API-Urteil, das SO viel jünger ist als die jüngste Marke, beweist: die API liefert wieder (ein Poster-Takt)
SIG_TTL_S = 12 * 3600
SIG_CACHE = os.environ.get("JURY_BRUECKE_SIGS") or os.path.join(tempfile.gettempdir(), "jury_bruecke_sigs.json")
DL_FRIST_S = 20  # je Video
DL_BUDGET_S = 40  # alle Videos zusammen (der Aufseher gibt dem Lauf 90 s)
DL_MAX_BYTES = 80 * 1024 * 1024


# ── Signatur-Cache und Download ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def sig_key(url, caption):
    return hashlib.sha1((url + "\x00" + caption).encode()).hexdigest()  # MUT sig_key


def sigs_lesen(pfad):
    try:
        d = json.load(open(pfad, encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def sigs_schreiben(pfad, d):
    try:
        tmp = f"{pfad}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(tmp, pfad)
    except OSError:
        pass  # Cache ist nur Tempo; der nächste Lauf lädt eben noch einmal


def holen_curl(url, frist=DL_FRIST_S):
    """Wie gemini_jury.lokal(): curl über den Proxy der Umgebung, mindestens 2000 Bytes — hier mit -f (HTTP-Fehlerseite ist kein Video) und Zeitbudget."""
    befehl = ["curl", "-sfL", "--proto", "=http,https", "--proto-redir", "=http,https",
              "--max-time", str(int(frist)), "--max-filesize", str(DL_MAX_BYTES), url]
    try:
        r = subprocess.run(befehl, capture_output=True, timeout=frist + 5)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 and len(r.stdout) >= 2000 else None


def holen_mit_budget(budget=DL_BUDGET_S, frist=DL_FRIST_S):
    ende = time.monotonic() + budget

    def holen(url):
        rest = ende - time.monotonic()
        return holen_curl(url, min(frist, rest)) if rest >= 3 else None  # Budget verbraucht → nicht prüfbar statt Zeitüberschreitung

    return holen


# ── Stufen der API ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _marke(pfad, gueltig, jetzt, modell=None):
    """mtime der Marke, wenn sie noch gilt (jünger als `gueltig`; eine Marke aus der Zukunft gilt wie bei der Jury) und — mit `modell` — dieses Modell nennt; sonst None."""
    try:
        mt = os.path.getmtime(pfad)
        if not jetzt - mt < gueltig:  # MUT marke_gueltig
            return None
        if modell is not None and modell not in open(pfad, encoding="utf-8", errors="replace").read():  # MUT marke_modell
            return None
        return mt
    except OSError:
        return None


def stufen_pruefen(jetzt, marken, schluessel):
    """→ {stufe: {"leer": bool, "marken": [mtime, …], "kein_schluessel": bool}} — leer = diese Stufe kann jetzt kein Urteil liefern."""
    out = {}
    for name in ("frei", "bezahlt"):
        pfad, gueltig = marken[name]
        mt = _marke(pfad, gueltig, jetzt)
        out["gemini_" + name] = {"leer": (not schluessel[name]) or mt is not None,  # MUT schluessel_praesenz
                                 "marken": [mt] if mt is not None else [], "kein_schluessel": not schluessel[name]}
    mts = [_marke(p, gu, jetzt, marken["groq_modell"]) for p, gu in marken["groq"]]
    out["groq_bild"] = {"leer": all(m is not None for m in mts),  # MUT groq_alle
                        "marken": [m for m in mts if m is not None], "kein_schluessel": not marken["groq"]}
    return out


def letztes_api_urteil(cache):
    """Zeit (epoch) des jüngsten Eintrags im Jury-Cache, der NICHT von der Sitzung stammt — die letzte Stunde, in der die API nachweislich lieferte."""
    best = None
    try:
        with open(cache, encoding="utf-8") as f:
            for zeile in f:
                t = zeile.rstrip("\n").split("\t")
                if len(t) < 3 or (best is not None and t[1] <= best):
                    continue
                try:
                    v = json.loads(t[2])
                    calendar.timegm(time.strptime(t[1], "%Y-%m-%dT%H:%M:%SZ"))
                except ValueError:
                    continue
                if isinstance(v, dict) and v.get("modell") != "sitzung":  # MUT api_ohne_sitzung
                    best = t[1]
    except OSError:
        return None
    return calendar.timegm(time.strptime(best, "%Y-%m-%dT%H:%M:%SZ")) if best else None


# ── Reels ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def reel_pruefen(r, e, sigs, benutzt):
    """→ (zustand, urteil): 'ohne' | 'ok' | 'durchgefallen' | 'unpruefbar'. Wie der Poster: lokale Datei vor URL; derselbe Schlüssel, dieselbe Gültigkeit."""
    url, caption = r["video_url"], r["caption"]
    try:
        quelle = js.quelle_fuer(url)
        if not re.match(r"^https?://", quelle):
            sig = js.sig_von(open(os.path.join(js.REPO, quelle), "rb").read(), caption)
        else:
            k = sig_key(url, caption)
            ein = sigs.get(k)
            if isinstance(ein, dict) and e["jetzt"] - float(ein.get("t", 0)) < SIG_TTL_S:  # MUT sig_ttl
                sig = ein["sig"]
            else:
                roh = e["holen"](url)
                if roh is None:
                    return "unpruefbar", None  # MUT download_fehler
                sig = js.sig_von(roh, caption)
                sigs[k] = {"sig": sig, "t": e["jetzt"]}
            benutzt.add(k)
        v = js.cache_urteil(sig, e["cache"])
    except Exception:  # noqa: BLE001 — ein kaputter Reel darf den Wächter nicht lahmlegen; er zählt als «nicht prüfbar»
        return "unpruefbar", None
    if v is None:
        return "ohne", None
    if v.get("ok") is True:  # MUT ok_streng
        return "ok", v
    return "durchgefallen", v


def lauf(e, voll=False):
    """e = Eingaben (jetzt, csv, cache, sigs, schluessel, marken, holen) → Befund. Ohne `voll` endet der Lauf, sobald die API nicht leer ist."""
    st = stufen_pruefen(e["jetzt"], e["marken"], e["schluessel"])
    leer = all(s["leer"] for s in st.values())  # MUT stufen_alle
    t_api = letztes_api_urteil(e["cache"]) if leer or voll else None  # bei lebender API genügen die Marken
    zeiten = [t for s in st.values() for t in s["marken"]]
    neu, alt = (max(zeiten), min(zeiten)) if zeiten else (None, None)
    erholt = leer and neu is not None and t_api is not None and t_api > neu + ERHOLT_MARGE_S  # MUT erholt_regel
    seit = max(t_api, alt) if t_api is not None and alt is not None else (t_api if t_api is not None else alt)  # MUT seit
    b = {"stufen": st, "t_api": t_api, "neu": neu, "alt": alt, "leer": leer, "erholt": erholt, "api_leer": leer and not erholt, "seit": seit,
         "ready": 0, "ohne": 0, "gueltig": 0, "durchgefallen": 0, "unpruefbar": 0, "reels": [], "zeile": None}
    if not b["api_leer"] and not voll:  # MUT frueher_ausstieg
        return b
    sigs = sigs_lesen(e["sigs"]) if e.get("sigs") else {}
    vorher = json.dumps(sigs, sort_keys=True)
    benutzt = set()
    for r in js.reels_lesen(e["csv"]):
        zustand, v = reel_pruefen(r, e, sigs, benutzt)
        b["ready"] += 1
        b[{"ohne": "ohne", "ok": "gueltig", "durchgefallen": "durchgefallen", "unpruefbar": "unpruefbar"}[zustand]] += 1
        b["reels"].append((r["id"], zustand, v))
    if e.get("sigs"):
        sigs = {k: x for k, x in sigs.items() if k in benutzt}  # nur die aktuellen Reels behalten
        if json.dumps(sigs, sort_keys=True) != vorher:
            sigs_schreiben(e["sigs"], sigs)
    b["zeile"] = zeile_bauen(b)
    return b


def zeile_bauen(b):
    """Die EINE Zeile — oder None, wenn nichts zu tun ist."""
    if not b["api_leer"]:
        return None
    if not (b["ohne"] > 0 or b["gueltig"] < PUFFER_MIN):  # MUT bedarf
        return None
    seit = "seit " + time.strftime("%H:%M", time.gmtime(b["seit"])) + " UTC" if b["seit"] is not None else "(Schlüssel fehlen)"
    unp = f" (+{b['unpruefbar']} nicht prüfbar)" if b["unpruefbar"] else ""
    kopf = f"{WARN} JURY-BRÜCKE: {b['ohne']} ready ohne Urteil{unp}, {b['gueltig']} gültige im Puffer, API leer {seit} — "
    regel = "python3 automation/jury_sitzung.py --vorbereiten, Kontaktblätter ansehen, --urteil ehrlich benoten (Schnitt 7.0, tiefste Note 5)"
    if b["ohne"] > 0:
        return kopf + "Sitzung urteilt: " + regel
    return kopf + f"nichts zu beurteilen, Puffer unter {PUFFER_MIN}: neue ready-Reels sofort beurteilen mit " + regel


def _hm(t):
    return time.strftime("%H:%M:%S", time.gmtime(t)) + " UTC" if t is not None else "–"


def erklaerung(b, jetzt):
    """Mehrzeilige Begründung für --erklaere (die Aufseher-Zeile bleibt die eine Zeile)."""
    z_ = [f"JURY-BRÜCKE Stand {_hm(jetzt)} (Marken gelten 6 h; PUFFER_MIN {PUFFER_MIN}; Erholt-Abstand {ERHOLT_MARGE_S // 60} min)"]
    for name, s in b["stufen"].items():
        z_.append(f"  Stufe {name:<15} {'LEER' if s['leer'] else 'frei'}  " + ("kein Schlüssel; " if s["kein_schluessel"] else "")
                  + ("Marken " + ", ".join(_hm(t) for t in s["marken"]) if s["marken"] else "keine frische Marke"))
    z_.append(f"  letztes API-Urteil im Jury-Cache: {_hm(b['t_api'])} (Sitzungs-Urteile zählen nicht) · jüngste Marke {_hm(b['neu'])} · älteste {_hm(b['alt'])}")
    z_.append("  API: " + ("ERHOLT (API-Urteil nach der jüngsten Marke) — kein Alarm" if b["erholt"] else
                           ("LEER seit " + _hm(b["seit"]) if b["api_leer"] else "nicht leer — mindestens eine Stufe antwortet")))
    z_.append(f"  Reels ready {b['ready']}: gültig OK {b['gueltig']} (Puffer, Soll ≥ {PUFFER_MIN}) · durchgefallen {b['durchgefallen']} · ohne Urteil {b['ohne']} · nicht prüfbar {b['unpruefbar']}")
    for rid, zustand, v in b["reels"]:
        z_.append(f"    {rid[:44]:<44} {zustand}" + (f" (Note {v.get('schnitt')}, {v.get('modell', 'api')})" if v else ""))
    z_.append("  → " + (b["zeile"] or "keine Zeile (nichts zu tun)"))
    return "\n".join(z_)


def standard_eingaben(jetzt=None):
    k = len(z.groq_schluessel())
    return {"jetzt": jetzt if jetzt is not None else time.time(), "csv": js.CSV_PFAD, "cache": g.CACHE, "sigs": SIG_CACHE,
            "schluessel": {"frei": bool(g.frei_schluessel()), "bezahlt": bool(g.schluessel()), "groq": k},
            "marken": {"frei": (g.FREI_MARKE, g.FREI_GUELTIG_S), "bezahlt": (z.GEMINI_MARKE, z.LEER_GUELTIG_S),
                       "groq": [(z._groq_leer_marke(n), z.LEER_GUELTIG_S) for n in range(1, k + 1)], "groq_modell": z.GROQ_BILD},
            "holen": holen_mit_budget()}


# ── Selbsttest ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def selbsttest():
    """Attrappen für CSV, Jury-Cache, Marken, Schlüssel, Zeit und Download; Köder UND echte Fälle von heute (08.12.2026). Schreibt nur ins Wegwerf-Verzeichnis."""
    import atexit
    import contextlib
    import csv
    import http.server
    import io
    import shutil
    import threading
    fehler = []
    tmp = tempfile.mkdtemp(prefix="jury_bruecke_test_")
    atexit.register(shutil.rmtree, tmp, True)  # auch bei Absturz (Mutationsprobe) bleibt nichts im Temp-Ordner liegen
    JETZT = calendar.timegm((2026, 12, 8, 8, 20, 0))  # 08.12.2026 08:20:00Z
    KRIT = js.KRIT
    zaehler = [0]
    serviert, zugriffe = {}, []  # lokaler Wegwerf-Server: Pfad → Bytes (von welt(basis=…) gefüllt) · jeder abgerufene Pfad in der Reihenfolge des Eintreffens

    def pruefe(name, ist, soll):
        if ist != soll:
            fehler.append(f"{name}: {ist!r} statt {soll!r}")

    def verdikt(art):
        """Urteile wie im Cache: 'ok'/'durch' = Sitzung (klar), 'ok_api'/'durch_api' = klares API-Urteil (ohne modell), 'grenz_api'/'grenz_sitzung' = Grenzband."""
        klar_ok, klar_durch, grenz = min(10.0, g.MIN + g.BAND + 1.0), max(0.0, g.MIN - g.BAND - 2.5), g.MIN + 0.2  # klar = ausserhalb des Grenzbands der Jury
        s = {"ok": klar_ok, "durch": klar_durch, "ok_api": klar_ok, "durch_api": klar_durch, "grenz_api": grenz, "grenz_sitzung": grenz}[art]
        v = {"ok": art.startswith(("ok", "grenz")), "schnitt": s, "noten": {k: s for k in KRIT}, "ko": [], "gruende": "Attrappe", "verbesserung": ""}
        if art in ("ok", "durch", "grenz_sitzung"):
            v["modell"] = "sitzung"
        return v

    def welt(reels, marken=None, schluessel=None, api_urteile=(), holen=None, mit_sigs=True, jetzt=JETZT, basis=None):
        """reels: Liste (nr, status, urteilsart|None[, caption_im_csv]). marken: {frei, bezahlt: Alter in h|None, groq: [Alter in h|None, …]}; api_urteile: [Alter in min, …].
        jetzt: die Uhr der Welt (Vorgabe JETZT; die End-to-End-Probe W baut sie relativ zur echten Uhr, weil standard_eingaben() time.time() nimmt).
        basis: URL des lokalen Wegwerf-Servers — die Videos liegen dann dort (`serviert`) statt unter cdn.invalid."""
        zaehler[0] += 1
        d = os.path.join(tmp, f"w{zaehler[0]}")
        os.makedirs(d)
        videos, anrufe = {}, []
        csvp, cachep = os.path.join(d, "reels.csv"), os.path.join(d, "jury.tsv")
        zeilen_cache = []
        with open(csvp, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "scheduled_date", "video_url", "caption", "hashtags", "platforms", "status", "posted_at", "post_url"])
            for rr in reels:
                nr, status, art = rr[0], rr[1], rr[2]
                cap_csv = rr[3] if len(rr) > 3 else f"Caption {nr}\nCHF 19.90"
                url = f"https://cdn.invalid/files/reel_{nr}.mp4?v=1" if basis is None else f"{basis}/reel_{nr}.mp4"
                videos[url] = (b"VIDEO-%d-" % nr) * 400
                if basis is not None:
                    serviert[f"/reel_{nr}.mp4"] = videos[url]
                w.writerow([f"cjreel-{nr}", "", url, cap_csv, "", "instagram,facebook", status, "", ""])
                if art:
                    sig = js.sig_von(videos[url], f"Caption {nr}\nCHF 19.90")
                    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(jetzt - 3600))
                    zeilen_cache.append(f"{sig}\t{ts}\t{json.dumps(verdikt(art))}\t{url}\n")
        for i, alter_min in enumerate(api_urteile):  # API-Urteile ohne Bezug zu den Reels (Erholt-Regel)
            ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(jetzt - alter_min * 60))
            zeilen_cache.append(f"api{i:038d}\t{ts}\t{json.dumps(verdikt('ok_api'))}\tx\n")
        with open(cachep, "w", encoding="utf-8") as f:
            f.writelines(zeilen_cache)
        m = {"frei": 3.5, "bezahlt": 2.5, "groq": [2.4, 2.4, 0.4]}  # Lage von heute: alle Stufen frisch gemerkt
        m.update(marken or {})
        pf = {"frei": os.path.join(d, "gemini_text_leer"), "bezahlt": os.path.join(d, "gemini_leer")}
        for name in ("frei", "bezahlt"):
            if m[name] is not None:
                open(pf[name], "w").write("2026-12-08T04:45Z HTTP 402\n")
                os.utime(pf[name], (jetzt - m[name] * 3600, jetzt - m[name] * 3600))
        gpf = []
        for n, alter in enumerate(m["groq"], 1):
            p = os.path.join(d, f"groq_leer_{n}")
            gpf.append((p, 6 * 3600))
            if alter is not None:
                inhalt = f"2026-12-08T05:47Z {z.GROQ_BILD} Groq-Tageskontingent leer\n"
                if isinstance(alter, tuple):  # (Alter, 'text'): Marke trägt nur ein anderes Modell
                    alter, inhalt = alter[0], "2026-12-08T05:47Z openai/gpt-oss-120b Groq-Tageskontingent leer\n"
                open(p, "w").write(inhalt)
                os.utime(p, (jetzt - alter * 3600, jetzt - alter * 3600))

        def holen_std(url):
            anrufe.append(url)
            return videos.get(url)

        e = {"jetzt": jetzt, "csv": csvp, "cache": cachep, "sigs": os.path.join(d, "sigs.json") if mit_sigs else None,
             "schluessel": schluessel or {"frei": True, "bezahlt": True, "groq": 3},
             "marken": {"frei": (pf["frei"], g.FREI_GUELTIG_S), "bezahlt": (pf["bezahlt"], z.LEER_GUELTIG_S), "groq": gpf, "groq_modell": z.GROQ_BILD},
             "holen": holen or holen_std}
        e["anrufe"] = anrufe
        e["videos"] = videos
        return e

    class Leer(dict):
        """Ersatzbefund nach einem Absturz der Wache: jeder Schlüssel liefert None, die Vergleiche der Proben schlagen dann als benannte Fehler an (statt eines Tracebacks)."""
        def __missing__(self, k):
            return None

    def z_von(e, jetzt=None, voll=False, name="lauf()"):
        """lauf() mit den Eingaben `e`. Ein Absturz der Wache ist hier der BEFUND, nicht der Abbruch des Selbsttests: benannter Fehler + Leer()-Befund — so wird jeder Mutant, der lauf()
        zum Absturz bringt, durch eine Prüfung rot (Hausregel: rot = eine Prüfung schlägt an), nicht durch einen Traceback."""
        if jetzt is not None:
            e = dict(e, jetzt=jetzt)
        try:
            return lauf(e, voll=voll)
        except Exception as ex:  # noqa: BLE001
            fehler.append(f"{name}: Ausnahme {type(ex).__name__}: {ex}")
            return Leer()

    def sicher(name, f, *a):
        """Direktaufruf einer Funktion der Wache: ein Absturz ist hier der Befund (benannter Fehler, Rückgabe None), kein Abbruch des Selbsttests."""
        try:
            return f(*a)
        except Exception as ex:  # noqa: BLE001
            fehler.append(f"{name}: Ausnahme {type(ex).__name__}: {ex}")
            return None

    def cache_zeile(jetzt, alter_min, art, sig):
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(jetzt - alter_min * 60))
        return f"{sig}\t{ts}\t{json.dumps(verdikt(art))}\tx\n"

    def sig_inhalt(pfad):
        """Schlüsselmenge der Signatur-Cache-Datei, gelesen OHNE die geprüfte Funktion sigs_lesen(): None, wenn die Datei fehlt oder kein JSON-Objekt ist (so wird ein Mutant, der
        sigs_lesen() ausbaut, zum benannten Fehler der Probe und nicht zum Absturz beim Nachlesen)."""
        try:
            d = json.load(open(pfad, encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return set(d) if isinstance(d, dict) else None

    def api_gemischt(pfad, jetzt, neu_schreiben, muell=False):
        """Vier Urteile in dieser Reihenfolge: API vor 30 h · Sitzung vor 1 min (NEUER als alle) · API vor 2 min (das jüngste API-Urteil) · API vor 10 h. Weder das erste noch das letzte
        API-Urteil ist das jüngste, und das jüngste Urteil überhaupt gehört nicht der API — nur «jüngstes Nicht-Sitzungs-Urteil» liefert die Zeit von vor 2 min.
        muell=True stellt zwei kaputte Zeilen davor (kein JSON · keine Zeit): letztes_api_urteil() muss sie überspringen, nicht abstürzen."""
        with open(pfad, "w" if neu_schreiben else "a", encoding="utf-8") as f:
            if muell:
                f.write("m" * 40 + "\t2026-12-08T07:00:00Z\t{kaputt\tx\n" + "n" * 40 + "\tkeine-zeit\t" + json.dumps(verdikt("ok_api")) + "\tx\n")
            f.write(cache_zeile(jetzt, 30 * 60, "ok_api", "a" * 40) + cache_zeile(jetzt, 1, "ok", "b" * 40) + cache_zeile(jetzt, 2, "ok_api", "c" * 40) + cache_zeile(jetzt, 10 * 60, "ok_api", "d" * 40))

    # Wegwerf-Server für den echten curl-Weg (127.0.0.1, kein Internet): die End-to-End-Probe W und die Download-Probe T benutzen ihn
    class Antwort(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            zugriffe.append(self.path)
            if self.path in serviert:  # die Videos der End-to-End-Probe W (welt(basis=…))
                code, rumpf = 200, serviert[self.path]
            elif self.path == "/ok.mp4":
                code, rumpf = 200, b"V" * 5000
            elif self.path == "/mittel.mp4":
                code, rumpf = 200, b"V" * 2500
            elif self.path == "/klein.mp4":
                code, rumpf = 200, b"V" * 500
            elif self.path == "/abgebrochen.mp4":  # verspricht 5000 Bytes, liefert 3000 und legt auf: curl endet mit Exit 18, auf stdout stehen trotzdem 3000 Bytes (≥ 2000)
                self.send_response(200)
                self.send_header("Content-Length", "5000")
                self.end_headers()
                self.wfile.write(b"V" * 3000)
                return
            elif self.path == "/traege.mp4":
                time.sleep(4)  # ein träger Server: curl muss nach seiner Frist aufgeben (die Antwort käme erst nach 4 s)
                code, rumpf = 200, b"V" * 5000
            else:
                code, rumpf = 404, b"<html>" + b"nicht gefunden " * 300 + b"</html>"
            self.send_response(code)
            self.send_header("Content-Length", str(len(rumpf)))
            self.end_headers()
            self.wfile.write(rumpf)

        def log_message(self, *a):
            pass

    class Wegwerf(http.server.ThreadingHTTPServer):
        def handle_error(self, request, client_address):  # curl bricht beim trägen Server ab: die gekappte Verbindung ist gewollt, kein Traceback auf stderr
            pass

    @contextlib.contextmanager
    def lokal():
        """Startet den Wegwerf-Server und legt 127.0.0.1 an NO_PROXY (der Proxy der Umgebung gilt nur für das Internet); danach Server zu, Umgebung zurück. → Basis-URL"""
        server = Wegwerf(("127.0.0.1", 0), Antwort)
        threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()  # kurzer Takt: das Herunterfahren wartet höchstens 10 ms
        alt_np = {k: os.environ.get(k) for k in ("NO_PROXY", "no_proxy")}
        os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"
        try:
            yield f"http://127.0.0.1:{server.server_address[1]}"
        finally:
            server.shutdown()
            server.server_close()
            for k, v in alt_np.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    @contextlib.contextmanager
    def verdrahtet(e, frei, bezahlt, groq):
        """Biegt die QUELLEN von standard_eingaben() auf die Wegwerf-Welt `e` (CSV, Jury-Cache, Signatur-Cache, Marken-Wege, die drei Schlüssel-Funktionen mit Attrappen) — sonst nichts:
        die Verdrahtung selbst (welcher Name wohin, Flags, Uhr, Download-Weg) bleibt das Original. Danach alles zurück."""
        gp = [p for p, _ in e["marken"]["groq"]]
        ziele = [(js, "CSV_PFAD", e["csv"]), (g, "CACHE", e["cache"]), (g, "FREI_MARKE", e["marken"]["frei"][0]), (z, "GEMINI_MARKE", e["marken"]["bezahlt"][0]),
                 (z, "_groq_leer_marke", lambda n: gp[n - 1]), (g, "frei_schluessel", lambda: frei), (g, "schluessel", lambda: bezahlt), (z, "groq_schluessel", lambda: list(groq))]
        alt = [(o, n, getattr(o, n)) for o, n, _ in ziele]
        alt_sigs = globals()["SIG_CACHE"]
        for o, n, w in ziele:
            setattr(o, n, w)
        globals()["SIG_CACHE"] = e["sigs"]
        try:
            yield
        finally:
            for o, n, w in alt:
                setattr(o, n, w)
            globals()["SIG_CACHE"] = alt_sigs

    AMPEL = re.compile(r"^\u26a0\ufe0f JURY-BRÜCKE: (\d+) ready ohne Urteil(?: \(\+(\d+) nicht prüfbar\))?, (\d+) gültige im Puffer, API leer (seit \d\d:\d\d UTC|\(Schlüssel fehlen\)) — (.*)$")

    # A — ECHTER FALL (08.12. ~07:50Z): 3 ready ohne Urteil, 3 mit Sitzungs-Urteil, alle Stufen leer, letztes API-Urteil 05:49:27Z
    e = welt([(1, "ready", "ok"), (2, "ready", "ok"), (3, "ready", "ok"), (4, "ready", None), (5, "ready", None), (6, "ready", None)], api_urteile=[150])
    b = z_von(e)
    pruefe("A Zeile da", b["zeile"] is not None, True)
    mm = AMPEL.match(b["zeile"] or "")
    pruefe("A Format (eine Zeile, Ampelkopf)", bool(mm) and "\n" not in b["zeile"], True)
    pruefe("A Zahlen 3 ohne / 3 im Puffer", (mm.group(1), mm.group(3)) if mm else None, ("3", "3"))
    pruefe("A seit = jüngstes API-Urteil (05:50Z, 150 min vor 08:20), nicht die älteste Marke (04:50)", mm.group(4) if mm else None, "seit 05:50 UTC")
    pruefe("A Rest der Zeile nennt die Brücke", bool(mm) and mm.group(5).startswith("Sitzung urteilt: python3 automation/jury_sitzung.py --vorbereiten") and "tiefste Note 5" in mm.group(5), True)
    pruefe("A Warnzeichen mit Variationsselektor", (b["zeile"] or "")[:2], "\u26a0\ufe0f")
    # B — ECHTER FALL (08.12. 08:20Z): alles beurteilt (3 OK, 2 durchgefallen), Puffer 3 < 6
    e = welt([(1, "ready", "ok"), (2, "ready", "ok"), (3, "ready", "ok"), (4, "ready", "durch"), (5, "ready", "durch")], api_urteile=[150])
    b = z_von(e)
    mm = AMPEL.match(b["zeile"] or "")
    pruefe("B Zeile trotz 0 ohne Urteil (Puffer 3 < 6)", (mm.group(1), mm.group(3)) if mm else None, ("0", "3"))
    pruefe("B Rest: nichts zu beurteilen, neue Reels sofort", bool(mm) and mm.group(5).startswith("nichts zu beurteilen") and "jury_sitzung.py --vorbereiten" in mm.group(5), True)
    pruefe("B durchgefallene zählen nicht zum Puffer", (b["gueltig"], b["durchgefallen"], b["ohne"]), (3, 2, 0))
    # C — Köder: API lebt → still, und es wird nichts geladen
    e = welt([(1, "ready", None), (2, "ready", None), (3, "ready", None)], marken={"frei": 7.0})
    b = z_von(e)
    pruefe("C eine Stufe frei (Gratis-Marke 7 h alt) → still", b["zeile"], None)
    pruefe("C kein Download bei lebender API", e["anrufe"], [])
    e = welt([(1, "ready", None)], marken={"frei": None, "bezahlt": None, "groq": [None, None, None]})
    pruefe("C ohne jede Marke (Schlüssel da) → still", z_von(e)["zeile"], None)
    e = welt([(1, "ready", None)], marken={"bezahlt": 7.0})
    pruefe("C bezahlte Marke 7 h alt → still", z_von(e)["zeile"], None)
    # D — Puffergrenze: 5 → Zeile, 6 → still, 7 → still
    for ok_n, soll in ((5, True), (6, False), (7, False)):
        e = welt([(i, "ready", "ok") for i in range(1, ok_n + 1)])
        pruefe(f"D Puffer {ok_n} → Zeile {soll}", z_von(e)["zeile"] is not None, soll)
    e = welt([(i, "ready", "ok") for i in range(1, 7)] + [(7, "ready", None)])
    b = z_von(e)
    mm = AMPEL.match(b["zeile"] or "")
    pruefe("D Puffer 6, aber 1 Reel ohne Urteil → Zeile (ein ungeprüftes Reel genügt)", (mm.group(1), mm.group(3)) if mm else None, ("1", "6"))
    pruefe("D … und bei genau EINEM Reel ohne Urteil lautet der Satz «Sitzung urteilt: …» (es wartet auf die Sitzung), nicht «nichts zu beurteilen»",
           bool(mm) and mm.group(5).startswith("Sitzung urteilt: python3 automation/jury_sitzung.py --vorbereiten"), True)
    # E — Ready-Filter: nicht-ready-Zeilen ohne Urteil zählen nicht
    e = welt([(i, "ready", "ok") for i in range(1, 7)] + [(10, "posted-tiktok", None), (11, "jury-skip", None), (12, "pending", None), (13, "archived-deadurl", None)])
    b = z_von(e)
    pruefe("E nur ready zählt (6 ok, 4 fremde ohne Urteil) → still", (b["zeile"], b["ready"], b["ohne"]), (None, 6, 0))
    # F — Gültigkeit wie beim Poster: API-Urteil im Grenzband ohne «runden» ist KEIN Urteil; ein Sitzungs-Urteil im Grenzband schon
    e = welt([(i, "ready", "grenz_api") for i in range(1, 7)])
    b = z_von(e)
    if g.RUNDEN > 1:
        pruefe("F API-Grenzband-Urteile zählen nicht (6 ohne, 0 Puffer)", (b["ohne"], b["gueltig"]), (6, 0))
    e = welt([(i, "ready", "grenz_sitzung") for i in range(1, 7)])
    b = z_von(e)
    pruefe("F Sitzungs-Urteile im Grenzband zählen (Puffer 6 → still)", (b["gueltig"], b["zeile"]), (6, None))
    e = welt([(i, "ready", "ok_api") for i in range(1, 7)])
    pruefe("F klare API-Urteile zählen (Puffer 6 → still)", z_von(e)["zeile"], None)
    # G — der Schlüssel enthält die Caption: anderes Caption in der CSV als beim Urteil = kein Urteil
    e = welt([(1, "ready", "ok", "Neue Caption CHF 21.90")] + [(i, "ready", "ok") for i in range(2, 7)])
    b = z_von(e)
    pruefe("G geänderte Caption → 1 ohne Urteil, 5 im Puffer", (b["ohne"], b["gueltig"]), (1, 5))
    # H — Download scheitert: nicht prüfbar, kein «ohne Urteil», in der Zeile genannt
    e = welt([(i, "ready", "ok") for i in range(1, 5)] + [(5, "ready", None)], holen=lambda url: None)
    b = z_von(e)
    pruefe("H alle Downloads scheitern → 5 nicht prüfbar, 0 ohne, 0 im Puffer", (b["unpruefbar"], b["ohne"], b["gueltig"]), (5, 0, 0))
    mm = AMPEL.match(b["zeile"] or "")
    pruefe("H Zeile nennt die nicht prüfbaren", mm.group(2) if mm else None, "5")
    # I — Signatur-Cache: zweiter Lauf lädt nichts; geänderte Caption oder Ablauf (12 h) lädt neu; Fehlschlag wird nicht gemerkt
    e = welt([(i, "ready", "ok") for i in range(1, 4)])
    z_von(e, voll=True)
    pruefe("I erster Lauf lädt 3 Videos", len(e["anrufe"]), 3)
    z_von(e, voll=True)
    pruefe("I zweiter Lauf lädt nichts (Signatur-Cache)", len(e["anrufe"]), 3)
    z_von(e, jetzt=JETZT + SIG_TTL_S + 60, voll=True)
    pruefe("I nach 12 h wird neu geladen", len(e["anrufe"]), 6)
    z_von(e, jetzt=JETZT + SIG_TTL_S + 120, voll=True)
    pruefe("I … und danach wieder aus dem Cache", len(e["anrufe"]), 6)
    rows = list(csv.reader(open(e["csv"], encoding="utf-8")))
    rows[1][3] = rows[1][3] + " (neu)"
    with open(e["csv"], "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    z_von(e, jetzt=JETZT + SIG_TTL_S + 180, voll=True)
    pruefe("I geänderte Caption lädt dieses eine Video neu (Schlüssel enthält die Caption)", len(e["anrufe"]), 7)
    e2 = welt([(1, "ready", "ok")], holen=lambda url: None)
    z_von(e2, voll=True)
    pruefe("I Fehlschlag wird nicht als Signatur gemerkt", sigs_lesen(e2["sigs"]), {})
    # J — Groq: JEDER Schlüssel muss gemerkt sein, und die Marke muss das Bildmodell nennen
    e = welt([(1, "ready", None)], marken={"groq": [2.4, 2.4, None]})
    pruefe("J Schlüssel 3 ohne Marke → Groq frei → still", z_von(e)["zeile"], None)
    e = welt([(1, "ready", None)], marken={"groq": [2.4, 2.4, (0.4, "text")]})
    pruefe("J Schlüssel 3 nur mit Textmodell-Marke → still", z_von(e)["zeile"], None)
    e = welt([(1, "ready", None)], marken={"groq": [2.4, 7.0, 0.4]})
    pruefe("J Schlüssel 2 mit Marke von 7 h → still", z_von(e)["zeile"], None)
    e = welt([(1, "ready", None)], marken={"groq": [2.4, 2.4, 0.4]})
    pruefe("J alle drei Schlüssel gemerkt → Zeile", z_von(e)["zeile"] is not None, True)
    # K — Schlüssel: ohne Gratis-Schlüssel ist die Stufe leer (auch ohne Marke); mit Schlüssel und ohne Marke ist sie frei
    e = welt([(1, "ready", None)], marken={"frei": None}, schluessel={"frei": False, "bezahlt": True, "groq": 3})
    pruefe("K kein Gratis-Schlüssel, übrige Stufen leer → Zeile", z_von(e)["zeile"] is not None, True)
    e = welt([(1, "ready", None)], marken={"frei": None}, schluessel={"frei": True, "bezahlt": True, "groq": 3})
    pruefe("K Gratis-Schlüssel da und ohne Marke → frei → still", z_von(e)["zeile"], None)
    e = welt([(1, "ready", None)], marken={"frei": None, "bezahlt": None, "groq": []}, schluessel={"frei": False, "bezahlt": False, "groq": 0})
    b = z_von(e)
    pruefe("K gar keine Schlüssel → leer, Zeile ohne Zeitangabe", (b["api_leer"], "(Schlüssel fehlen)" in (b["zeile"] or "")), (True, True))
    # K (Nachbesserung 08.12.): keine Schlüssel und keine frischen Marken (neu = None), aber ein API-Urteil im Jury-Cache — der Vergleich «t_api > neu + …» stürzte mit TypeError ab
    # (main() hätte «unklar» gedruckt statt der Zeile); ein Absturz wird hier als benannter Fehler gemeldet, nicht als blosser Traceback
    e = welt([(1, "ready", None)], marken={"frei": None, "bezahlt": None, "groq": []}, schluessel={"frei": False, "bezahlt": False, "groq": 0}, api_urteile=[150])
    b = z_von(e, name="K ohne Schlüssel und Marken, aber mit API-Urteil im Cache")  # ein Absturz (TypeError) wird als benannter Fehler gemeldet
    pruefe("K ohne Schlüssel/Marken, API-Urteil im Cache → kein Absturz, API leer, nicht «erholt»", (b["api_leer"], b["erholt"]), (True, False))
    pruefe("K … die Zeile sagt «seit» = jüngstes API-Urteil (05:50Z)", "seit 05:50 UTC" in (b["zeile"] or ""), True)
    # L — Erholt-Regel: API-Urteil deutlich NACH der jüngsten Marke (jüngste Marke 0,4 h = 24 min vor 08:20 → 07:56)
    e = welt([(1, "ready", None)], api_urteile=[2])  # 08:18 = 22 min nach der Marke
    b = z_von(e)
    pruefe("L API-Urteil 22 min nach der jüngsten Marke → erholt, still", (b["erholt"], b["zeile"]), (True, None))
    e = welt([(1, "ready", None)], api_urteile=[20])  # 08:00 = 4 min nach der Marke (07:56) → dieselbe Anfrage, nicht erholt
    b = z_von(e)
    pruefe("L API-Urteil nur 4 min nach der Marke → nicht erholt, Zeile", (b["erholt"], b["zeile"] is not None), (False, True))
    e = welt([(1, "ready", None)], api_urteile=[])
    with open(e["cache"], "a", encoding="utf-8") as f:
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(JETZT - 60))
        f.write(f"sitz{0:036d}\t{ts}\t{json.dumps(verdikt('ok'))}\tx\n")
    b = z_von(e)
    pruefe("L ein Sitzungs-Urteil nach der Marke macht die API nicht «erholt»", (b["erholt"], b["zeile"] is not None), (False, True))
    # L (Nachbesserung 08.12., Zweitprüfer): das JÜNGSTE API-Urteil, wenn der Cache mehrere trägt — API vor 30 h, Sitzung vor 1 min (neuer als alle), API vor 2 min, API vor 10 h, in dieser
    # Reihenfolge. Das frische API-Urteil liegt 22 min nach der jüngsten Marke (07:56) = die Erholung. Wer das erste, das letzte oder das älteste wählt (oder das Sitzungs-Urteil mitzählt),
    # meldet fälschlich «API leer seit 04:50» und lässt die Zeile bis zu 6 h nach der Erholung stehen.
    e = welt([(1, "ready", None)])
    api_gemischt(e["cache"], JETZT, True, muell=True)  # + zwei kaputte Zeilen vorn: ohne ValueError-Zweig stürzte letztes_api_urteil() ab
    pruefe("L letztes_api_urteil: das frische API-Urteil (vor 2 min) — nicht das erste (30 h), nicht das letzte (10 h), nicht das Sitzungs-Urteil (1 min); kaputte Zeilen werden übersprungen",
           sicher("L letztes_api_urteil", letztes_api_urteil, e["cache"]), JETZT - 2 * 60)
    b = z_von(e, name="L gemischter Cache")
    pruefe("L zwei API-Urteile + ein Sitzungs-Urteil in EINEM Cache: erholt, still, «seit» und t_api = jüngstes API-Urteil", (b["erholt"], b["zeile"], b["t_api"], b["seit"]), (True, None, JETZT - 2 * 60, JETZT - 2 * 60))
    # M — lokale Kopie vor URL: kein Download, Urteil gefunden (js.REPO auf das Wegwerf-Verzeichnis gelegt)
    d = os.path.join(tmp, "repo_lokal")
    os.makedirs(os.path.join(d, "social", "reels"))
    video = b"LOKAL-" * 600
    open(os.path.join(d, "social", "reels", "lokal_1.mp4"), "wb").write(video)
    e = welt([(1, "ready", None)])
    rows = list(csv.reader(open(e["csv"], encoding="utf-8")))
    rows[1][2] = "https://raw.invalid/o/r/main/social/reels/lokal_1.mp4"
    with open(e["csv"], "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    with open(e["cache"], "a", encoding="utf-8") as f:
        f.write(f"{js.sig_von(video, rows[1][3])}\t2026-12-08T07:00:00Z\t{json.dumps(verdikt('ok'))}\tsocial/reels/lokal_1.mp4\n")
    alt_repo = js.REPO
    js.REPO = d
    try:
        b = z_von(e)
    finally:
        js.REPO = alt_repo
    pruefe("M lokale Kopie: kein Download, Urteil gefunden", (e["anrufe"], b["gueltig"], b["ohne"]), ([], 1, 0))
    # N — kaputte Zeile in der CSV / Cache fehlt: kein Absturz bei fehlendem Cache (alle ohne Urteil), Fehler beim Lesen der CSV steigt zu main()
    e = welt([(1, "ready", None)])
    os.remove(e["cache"])
    b = z_von(e)
    pruefe("N fehlender Jury-Cache → 1 ohne Urteil, Zeile da", (b["ohne"], b["zeile"] is not None), (1, True))
    e = welt([])
    b = z_von(e)
    pruefe("N null ready-Reels bei leerer API → Puffer 0 → Zeile", (b["ready"], b["gueltig"], b["zeile"] is not None), (0, 0, True))
    # O — --erklaere: läuft durch und nennt Puffer und Stufen
    e = welt([(1, "ready", "ok"), (2, "ready", None)])
    b = z_von(e, voll=True)
    txt = erklaerung(b, JETZT)
    pruefe("O Erklärung nennt Stufen, Puffer und die Zeile", all(w in txt for w in ("gemini_frei", "gemini_bezahlt", "groq_bild", "Puffer", "→ " + WARN)), True)
    e = welt([(1, "ready", None)], marken={"frei": 7.0})
    b = z_von(e, voll=True)
    pruefe("O voll=True liest die Reels auch bei lebender API (Zeile bleibt None)", (b["ready"], b["zeile"]), (1, None))
    # P — Verdrahtung: die Standard-Eingaben lösen sich gegen die echten Module auf (Namen, Pfade, Gültigkeiten) — fängt Umbenennungen in gemini_jury / zweitmodell
    se = standard_eingaben(JETZT)
    pruefe("P Standard-Eingaben vollständig", sorted(se), sorted(["jetzt", "csv", "cache", "sigs", "schluessel", "marken", "holen"]))
    pruefe("P Marken: frei/bezahlt/Groq-Bild", (se["marken"]["frei"][0].endswith("gemini_text_leer") or bool(os.environ.get("JURY_FREI_MARKE")), se["marken"]["bezahlt"][0].endswith("gemini_leer"),
                                                    se["marken"]["groq_modell"] == z.GROQ_BILD, se["marken"]["frei"][1] == 6 * 3600, se["marken"]["bezahlt"][1] == 6 * 3600), (True,) * 5)
    pruefe("P Groq-Marken tragen die Nummer des Schlüssels", [p for p, _ in se["marken"]["groq"]], [f"/tmp/groq_leer_{n}" for n in range(1, se["schluessel"]["groq"] + 1)])
    # P (Nachbesserung 08.12.): dieselbe Verdrahtung mit DREI Groq-Schlüsseln — Attrappen ohne Token-Gestalt, unabhängig davon, was die Umgebung trägt. Ohne Schlüssel in der
    # Umgebung liefen die Groq-Prüfungen oben leer (k = 0), und die Gültigkeit der Groq-Marken (6 h) stand in keinem Test.
    alt_gs = z.groq_schluessel
    z.groq_schluessel = lambda: ["a", "b", "c"]
    try:
        se3 = standard_eingaben(JETZT)
    finally:
        z.groq_schluessel = alt_gs
    pruefe("P Groq mit drei Schlüsseln: Schlüsselzahl 3 und drei Marken mit den Nummern 1–3 (zweitmodell._groq_leer_marke)",
           (se3["schluessel"]["groq"], [p for p, _ in se3["marken"]["groq"]]), (3, [z._groq_leer_marke(n) for n in (1, 2, 3)]))
    pruefe("P Groq mit drei Schlüsseln: jede Marke gilt 6 h wie die übrigen Stufen (nicht 20 min wie beim Vorrang-Poster)", [gu for _, gu in se3["marken"]["groq"]], [6 * 3600] * 3)
    # R — CLI-Vertrag von main(): genau eine Zeile oder nichts, Exit 0; ein Lauf, der nicht lesen kann, meldet «unklar» statt zu schweigen
    def cli(eingaben, argv=()):
        alt_std = globals()["standard_eingaben"]
        globals()["standard_eingaben"] = lambda jetzt=None: eingaben
        puffer = io.StringIO()
        try:
            with contextlib.redirect_stdout(puffer), contextlib.redirect_stderr(io.StringIO()):
                rc = main(list(argv))
        except Exception as ex:  # noqa: BLE001 — main() darf nie eine Ausnahme nach aussen geben (Aufseher: «unklar» statt Absturz)
            rc = f"Ausnahme {type(ex).__name__}"
        finally:
            globals()["standard_eingaben"] = alt_std
        return rc, puffer.getvalue()

    e = welt([(1, "ready", "ok"), (2, "ready", None)], api_urteile=[150])
    rc, out = cli(e)
    pruefe("R tote API: Exit 0, genau eine Zeile, Ampelkopf", (rc, len(out.splitlines()), AMPEL.match(out.rstrip("\n")) is not None), (0, 1, True))
    e = welt([(1, "ready", None)], marken={"frei": 7.0})
    rc, out = cli(e)
    pruefe("R lebende API: Exit 0, keine Ausgabe", (rc, out), (0, ""))
    e = welt([(1, "ready", None)])
    e["csv"] = os.path.join(tmp, "gibt_es_nicht.csv")
    rc, out = cli(e)
    pruefe("R unlesbare CSV bei toter API: Exit 0 und «unklar»-Zeile", (rc, len(out.splitlines()), out.startswith(WARN + " JURY-BRÜCKE: unklar (")), (0, 1, True))
    rc, out = cli(welt([(1, "ready", "ok")]), ["--erklaere"])
    pruefe("R --erklaere druckt die Begründung mehrzeilig", (rc, len(out.splitlines()) > 5, "Stufe gemini_frei" in out), (0, True, True))
    rc, out = cli(welt([(1, "ready", "ok")]), ["--unbekannt"])
    pruefe("R unbekannte Option: Exit 2 und keine Zeile auf stdout", (rc, out), (2, ""))
    # S (Nachbesserung 08.12.) — Randfälle: Marke aus der Zukunft (Uhrabweichung); Reel, dessen Quelle sich nicht lesen lässt
    e = welt([(1, "ready", None)], marken={"frei": -2.0, "bezahlt": -2.0, "groq": [-2.0, -2.0, -2.0]})  # Alter -2 h = mtime 2 h NACH «jetzt»
    b = z_von(e)
    pruefe("S Marken aus der Zukunft (+2 h) gelten wie bei der Jury (jetzt − mtime < 6 h) → alle Stufen leer, Zeile", (b["api_leer"], b["zeile"] is not None), (True, True))
    e = welt([(1, "ready", None), (2, "ready", "ok")])
    rows = list(csv.reader(open(e["csv"], encoding="utf-8")))
    rows[1][2] = "social/reels/gibt_es_nicht_c4.mp4"  # relativer Pfad, den es nicht gibt (keine URL, keine lokale Datei): open() scheitert
    with open(e["csv"], "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    b = z_von(e)
    pruefe("S Reel mit nicht vorhandenem relativem Pfad → «nicht prüfbar», nicht «ohne Urteil»; das zweite Reel zählt weiter", (b["unpruefbar"], b["ohne"], b["gueltig"]), (1, 0, 1))
    # U (Nachbesserung 08.12., Zweitprüfer) — Signatur-Cache: eine beschädigte Datei (kein JSON, kein Objekt, leer) wird übergangen und vom Lauf repariert; fällt ein Reel aus der CSV,
    # ist sein Schlüssel nach dem Lauf weg (der Cache wächst nicht ohne Ende). Ohne die Probe lässt ein beschädigter Cache jeden stündlichen Lauf «unklar» melden.
    e = welt([(i, "ready", "ok") for i in range(1, 4)])
    b0 = z_von(e, voll=True, name="U erster Lauf")
    soll_u = (b0["gueltig"], b0["ohne"], b0["unpruefbar"])
    rows = list(csv.reader(open(e["csv"], encoding="utf-8")))
    sk = {r[0]: sig_key(r[2], r[3]) for r in rows[1:]}  # Reel-ID → Schlüssel im Signatur-Cache
    pruefe("U erster Lauf: drei gültige Urteile, die Schlüssel der drei Reels gemerkt", (soll_u, sig_inhalt(e["sigs"])), ((3, 0, 0), set(sk.values())))
    for kaputt in ("{kaputt", "[1]", ""):
        with open(e["sigs"], "w", encoding="utf-8") as f:
            f.write(kaputt)
        vor = len(e["anrufe"])
        b = z_von(e, voll=True, name=f"U Signatur-Cache {kaputt!r}")
        pruefe(f"U Signatur-Cache {kaputt!r}: das normale Ergebnis (keine Ausnahme, nichts «nicht prüfbar»)", (b["gueltig"], b["ohne"], b["unpruefbar"]), soll_u)
        pruefe(f"U Signatur-Cache {kaputt!r}: Videos neu geladen, Datei danach repariert (alle drei Schlüssel wieder da)", (len(e["anrufe"]) - vor, sig_inhalt(e["sigs"])), (3, set(sk.values())))
    rows.pop(3)  # Reel 3 fällt aus der Warteschlange (Kopfzeile + drei Reels → Index 3)
    with open(e["csv"], "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    z_von(e, voll=True, name="U Stutzen")
    pruefe("U Reel aus der CSV verschwunden: sein Schlüssel ist nach dem Lauf weg, die beiden anderen bleiben", sig_inhalt(e["sigs"]), {sk["cjreel-1"], sk["cjreel-2"]})

    # V (Zusatz 08.12., eigene Sonde — nicht in der Mängelliste) — Schutz-Handler, die der Selbsttest nie auslöste: ein kaputtes Urteil im Jury-Cache, ein nicht beschreibbarer Signatur-Cache und
    # ein nicht startbares curl dürfen den stündlichen Lauf nicht lahmlegen (sonst meldet er «unklar» statt der Zeile; ein Reel mit solchem Fehler zählt als «nicht prüfbar»)
    e = welt([(1, "ready", None), (2, "ready", "ok")])
    url1 = "https://cdn.invalid/files/reel_1.mp4?v=1"
    with open(e["cache"], "a", encoding="utf-8") as f:  # Urteilszeile zu Reel 1: gültiges JSON, aber kein Objekt → cache_gueltig() wirft AttributeError
        f.write(f"{js.sig_von(e['videos'][url1], 'Caption 1' + chr(10) + 'CHF 19.90')}\t{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(JETZT - 3600))}\t[1]\tx\n")
    b = z_von(e, name="V kaputte Urteilszeile")
    pruefe("V kaputte Urteilszeile (kein JSON-Objekt) zu Reel 1: dieses Reel «nicht prüfbar», das zweite zählt weiter, kein Absturz", (b["unpruefbar"], b["ohne"], b["gueltig"]), (1, 0, 1))
    e = welt([(1, "ready", "ok")])
    e["sigs"] = os.path.join(tmp, "gibt_es_nicht_v", "sigs.json")  # der Ordner fehlt: das Schreiben des Signatur-Caches scheitert mit OSError
    b = z_von(e, voll=True, name="V Signatur-Cache nicht beschreibbar")
    pruefe("V Signatur-Cache nicht beschreibbar: normales Ergebnis, kein Absturz, nichts geschrieben", (b["gueltig"], b["ohne"], b["unpruefbar"], os.path.exists(e["sigs"])), (1, 0, 0, False))
    alt_pfad = os.environ.get("PATH")
    os.environ["PATH"] = os.path.join(tmp, "leerer_pfad")  # kein curl auffindbar → subprocess wirft FileNotFoundError
    try:
        roh = sicher("V curl nicht auffindbar", holen_curl, "http://127.0.0.1:9/x.mp4", 5)
    finally:
        if alt_pfad is None:
            os.environ.pop("PATH", None)
        else:
            os.environ["PATH"] = alt_pfad
    pruefe("V curl nicht auffindbar → None («nicht prüfbar»), kein Absturz", roh, None)

    # W — DIE ECHTE VERDRAHTUNG (Nachbesserung 08.12., Zweitprüfer): main([]) OHNE Ersatz von standard_eingaben(), so startet der Aufseher die Wache. Nur die QUELLEN werden auf Wegwerf-Dateien
    # gebogen (verdrahtet()); der Download läuft über das echte curl gegen den lokalen Wegwerf-Server, die Uhr ist die echte (die Welt wird relativ zu ihr gebaut). Ohne diese Probe blieben
    # «CSV und Cache vertauscht», «jetzt = 0», «holen = None», «sigs = None» und die Schlüssel-Flags unentdeckt, weil cli() (R) standard_eingaben() immer durch Attrappen ersetzt.
    with lokal() as basis:
        jetzt0 = int(time.time())
        wsigs = os.path.join(tmp, "w_sigs.json")  # EIN Signatur-Cache für alle Läufe dieser Probe: nur der erste lädt Videos
        reels_w = [(1, "ready", "ok"), (2, "ready", "ok"), (3, "ready", "ok"), (4, "ready", None), (5, "ready", None), (6, "ready", None)]

        def welt_w(**kw):
            kw.setdefault("api_urteile", [150])  # jüngstes API-Urteil vor 150 min (Fall A: 05:50 bei 08:20)
            e_ = welt(reels_w, jetzt=jetzt0, basis=basis, **kw)
            e_["sigs"] = wsigs
            return e_

        def fahre(e_, argv=(), frei="attrappe-frei", bezahlt="attrappe-bezahlt", groq=("a", "b", "c")):
            """main() so, wie der Aufseher es ruft → (Exit, stdout, neu abgerufene Pfade des Wegwerf-Servers)."""
            vor_ = len(zugriffe)
            puffer = io.StringIO()
            with verdrahtet(e_, frei, bezahlt, groq):
                try:
                    ziel = standard_eingaben(jetzt0)["sigs"]
                    if ziel is not None and not str(ziel).startswith(tmp):  # Sicherung: der Lauf schreibt nur ins Wegwerf-Verzeichnis, nie in den echten Signatur-Cache
                        fehler.append(f"W Verdrahtung: der Signatur-Cache liegt ausserhalb des Wegwerf-Verzeichnisses ({ziel}) — Lauf nicht gestartet")
                        return "kein Lauf", "", []
                    with contextlib.redirect_stdout(puffer), contextlib.redirect_stderr(io.StringIO()):
                        rc_ = main(list(argv))
                except Exception as ex:  # noqa: BLE001 — main() darf nie eine Ausnahme nach aussen geben (Aufseher: «unklar» statt Absturz); wirft schon standard_eingaben(), ist das ein benannter Befund
                    rc_ = f"Ausnahme {type(ex).__name__}"
            return rc_, puffer.getvalue(), zugriffe[vor_:]

        hm = time.strftime("%H:%M", time.gmtime(jetzt0 - 150 * 60))
        # (a) alle Stufen leer, 3 Reels mit Sitzungs-Urteil und 3 ohne, jüngstes API-Urteil 150 min alt: genau die Zeile; die 6 Videos kommen über den echten curl; die Signaturen werden gemerkt
        e = welt_w()
        rc, out, neu = fahre(e)
        mm = AMPEL.match(out.rstrip("\n"))
        pruefe("W (a) alle Stufen leer: Exit 0, GENAU eine Zeile mit Ampelkopf", (rc, len(out.splitlines()), mm is not None), (0, 1, True))
        pruefe("W (a) 3 ready ohne Urteil, nichts nicht prüfbar, 3 gültige im Puffer, «seit» = jüngstes API-Urteil", (mm.group(1), mm.group(2), mm.group(3), mm.group(4)) if mm else None, ("3", None, "3", f"seit {hm} UTC"))
        pruefe("W (a) der Rest nennt die Brücke", bool(mm) and mm.group(5).startswith("Sitzung urteilt: python3 automation/jury_sitzung.py --vorbereiten"), True)
        pruefe("W (a) alle 6 Videos über den lokalen Server geholt (echter curl)", sorted(neu), [f"/reel_{n}.mp4" for n in range(1, 7)])
        pruefe("W (a) je Reel ein Schlüssel im Signatur-Cache der Verdrahtung", sorted(sig_inhalt(wsigs) or ()), sorted(sig_key(f"{basis}/reel_{n}.mp4", f"Caption {n}\nCHF 19.90") for n in range(1, 7)))
        rc2, out2, neu2 = fahre(e)
        pruefe("W (a) zweiter Lauf: dieselbe Zeile und KEIN Download (Signatur-Cache über die echte Verdrahtung)", (rc2, out2, neu2), (rc, out, []))
        # (b) Schlüssel da, Marke fehlt (Rest leer): die Stufe ist FREI → still, kein Download. Ein Flag «Schlüssel da» fest auf False machte sie leer und die Zeile erschiene.
        rc, out, neu = fahre(welt_w(marken={"bezahlt": None}))
        pruefe("W (b) bezahlter Schlüssel da, keine bezahlte Marke → still, kein Download", (rc, out, neu), (0, "", []))
        rc, out, neu = fahre(welt_w(marken={"frei": None}))
        pruefe("W (b) Gratis-Schlüssel da, keine Gratis-Marke → still, kein Download", (rc, out, neu), (0, "", []))
        # (c) Schlüssel fehlt (und damit die Marke), Rest leer: die Stufe ist LEER → Zeile. Ein Flag «Schlüssel da» fest auf True machte sie frei und die Zeile bliebe aus.
        rc, out, neu = fahre(welt_w(marken={"frei": None}), frei="")
        mm = AMPEL.match(out.rstrip("\n"))
        pruefe("W (c) kein Gratis-Schlüssel, Rest leer → Exit 0 und die Zeile (3 ohne, 3 im Puffer)", (rc, (mm.group(1), mm.group(3)) if mm else None, neu), (0, ("3", "3"), []))
        rc, out, neu = fahre(welt_w(marken={"bezahlt": None}), bezahlt="")
        mm = AMPEL.match(out.rstrip("\n"))
        pruefe("W (c) kein bezahlter Schlüssel, Rest leer → Exit 0 und die Zeile (3 ohne, 3 im Puffer)", (rc, (mm.group(1), mm.group(3)) if mm else None, neu), (0, ("3", "3"), []))
        # (d) abgelaufene Marke: Gratis-Marke 7 h alt (Rest leer) → die API lebt → still. Steht die Uhr der Verdrahtung auf 0, gilt jede Marke (jetzt − mtime < 6 h) und die Zeile erschiene.
        rc, out, neu = fahre(welt_w(marken={"frei": 7.0}))
        pruefe("W (d) Gratis-Marke 7 h alt (abgelaufen) → still, kein Download", (rc, out, neu), (0, "", []))
        # (e) Erholung über die echte Verdrahtung: der Jury-Cache trägt alt (30 h), Sitzung (1 min), frisch (2 min), mittel (10 h) — das jüngste API-Urteil liegt nach der jüngsten Marke (24 min)
        e = welt_w(api_urteile=[])
        api_gemischt(e["cache"], jetzt0, False)
        rc, out, neu = fahre(e)
        pruefe("W (e) das jüngste API-Urteil (2 min) liegt nach der jüngsten Marke (24 min) → erholt: still, kein Download", (rc, out, neu), (0, "", []))
        # (f) --erklaere liest die Reels auch bei lebender API (main() reicht voll=True durch): die Begründung nennt die 6 ready-Reels, 3 gültige, 3 ohne Urteil — und «nicht leer»
        rc, out, neu = fahre(welt_w(marken={"frei": 7.0}), argv=("--erklaere",))
        pruefe("W (f) --erklaere bei lebender API: Exit 0, mehrzeilig, liest die Reels (6 ready: 3 gültig, 3 ohne Urteil), meldet «nicht leer», keine neuen Downloads",
               (rc, len(out.splitlines()) > 5, "Reels ready 6: gültig OK 3" in out and "ohne Urteil 3" in out, "nicht leer" in out, neu), (0, True, True, True, []))

    # T (Nachbesserung 08.12., Zeitbudget ohne Warten): Attrappen-Uhr und Attrappen-curl, der Server hängt — jeder Aufruf bekommt höchstens den Rest des Budgets, und der Lauf
    # wird nie länger aufgehalten als das Budget (Zusage «Lauf unter 60 s», Aufseher: timeout 90). Die Uhr steht still, solange nichts sie vorstellt: Messung ohne Zufall.
    uhr, frist_je_aufruf = [1000.0], []
    alt_curl, alt_uhr = globals()["holen_curl"], time.monotonic

    def curl_haengt(url, frist=DL_FRIST_S):  # ein hängender Server verbraucht seine ganze Frist und liefert nichts
        frist_je_aufruf.append(float(frist))
        uhr[0] += frist
        return None

    def mit_uhr(urls, budget=None, frist=None):
        uhr[0] = 1000.0
        frist_je_aufruf.clear()
        holen = holen_mit_budget() if budget is None else holen_mit_budget(budget, frist)  # ohne Angaben: die Vorgaben des Aufsehers (DL_BUDGET_S, DL_FRIST_S)
        for u in urls:
            holen(u)
        return list(frist_je_aufruf), uhr[0] - 1000.0

    globals()["holen_curl"], time.monotonic = curl_haengt, lambda: uhr[0]
    try:
        klein_verlauf, klein_gesamt = mit_uhr("abcd", budget=30, frist=20)
        std_verlauf, std_gesamt = mit_uhr([f"u{i}" for i in range(10)])
    finally:
        globals()["holen_curl"], time.monotonic = alt_curl, alt_uhr
    pruefe("T Budget 30 s, Frist 20 s, hängender Server: 1. Aufruf 20 s, 2. nur noch der Rest (10 s), danach kein Aufruf mehr", klein_verlauf, [20.0, 10.0])
    pruefe("T … und zusammen höchstens das Budget", klein_gesamt <= 30, True)
    pruefe("T Vorgaben des Aufsehers: 10 Videos, hängender Server → der Lauf wird höchstens 45 s aufgehalten", std_gesamt <= 45, True)
    pruefe("T … und kein Aufruf bekommt mehr als DL_FRIST_S", all(f <= DL_FRIST_S for f in std_verlauf), True)
    pruefe("T Grenzen der Zusage: DL_BUDGET_S ≤ 45 s und DL_FRIST_S ≤ DL_BUDGET_S", (DL_BUDGET_S <= 45, DL_FRIST_S <= DL_BUDGET_S), (True, True))

    # T — der echte Download-Weg (curl gegen einen lokalen Wegwerf-Server, kein Internet): gutes Video, zu kleine Datei, HTTP-404-Seite MIT Rumpf, file://-URL, Zeitbudget,
    # Grössengrenze (--max-filesize), träger Server (--max-time) und abgebrochener Transfer (Exit 18 trotz 3000 gelieferter Bytes)
    with lokal() as basis:
        pruefe("T gutes Video wird geladen", holen_curl(basis + "/ok.mp4", 10), b"V" * 5000)
        pruefe("T zu kleine Datei (< 2000 Bytes) gilt als Fehlschlag", holen_curl(basis + "/klein.mp4", 10), None)
        pruefe("T HTTP-Fehlerseite mit Rumpf (404) ist kein Video", holen_curl(basis + "/weg.mp4", 10), None)
        pruefe("T abgebrochener Transfer (verspricht 5000 Bytes, liefert 3000, Verbindung zu: curl-Exit 18, 3000 Bytes auf stdout) ist kein Video", holen_curl(basis + "/abgebrochen.mp4", 10), None)
        datei = os.path.join(tmp, "lokal.bin")
        open(datei, "wb").write(b"X" * 5000)
        pruefe("T file://-URL wird abgelehnt (nur http/https)", holen_curl("file://" + datei, 10), None)
        pruefe("T Zeitbudget verbraucht → None, ohne es zu versuchen", holen_mit_budget(budget=0)(basis + "/ok.mp4"), None)
        pruefe("T Zeitbudget da → lädt", holen_mit_budget(budget=30)(basis + "/ok.mp4"), b"V" * 5000)
        alt_max = globals()["DL_MAX_BYTES"]
        globals()["DL_MAX_BYTES"] = 3000  # Obergrenze für den Test klein gesetzt: 2500 Bytes passen, 5000 sind zu gross (curl --max-filesize)
        try:
            pruefe("T Datei unter der Grössengrenze (2500 von höchstens 3000 Bytes) wird geladen — Bytes", len(holen_curl(basis + "/mittel.mp4", 10) or b""), 2500)
            pruefe("T Datei über der Grössengrenze (5000 von höchstens 3000 Bytes) wird abgelehnt — Bytes", len(holen_curl(basis + "/ok.mp4", 10) or b""), 0)
        finally:
            globals()["DL_MAX_BYTES"] = alt_max
        if os.environ.get("JURY_BRUECKE_OHNE_ECHTZEIT") != "1":  # nur die Mutationsprobe spart sich diese Sekunde (bei Mutanten, die sie nicht braucht); jeder andere Lauf misst sie
            t0 = time.monotonic()
            roh = holen_curl(basis + "/traege.mp4", 1)
            dauer = time.monotonic() - t0
            pruefe("T träger Server (Antwort erst nach 4 s) bei Frist 1 s → aufgegeben statt abgewartet (curl --max-time) — Bytes, unter 3 s", (len(roh or b""), dauer < 3.0), (0, True))
    # Q — keine Schlüssel im Befund, nur Zahlen
    pruefe("Q Eingaben tragen nur Wahrheitswerte/Zahlen als Schlüsselangabe", all(isinstance(v, (bool, int)) for v in se["schluessel"].values()), True)
    if fehler:
        print("SELBSTTEST FEHLER (jury_bruecke_wache):\n  " + "\n  ".join(fehler))
        return 1
    print("SELBSTTEST OK (jury_bruecke_wache: Echtfälle 07:50Z und 08:20Z, Köder lebende API / Puffergrenze / Ready-Filter / Grenzband / Caption / Download / Signatur-Cache / Groq-Schlüssel / Erholt-Regel / Groq-Verdrahtung / Download-Grenzen und Zeitbudget / Zukunfts-Marke / echte Verdrahtung über main() / jüngstes API-Urteil / Signatur-Cache-Reparatur / curl-Abbruch / Schutz-Handler)")
    return 0


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    if "--selbsttest" in a:
        return selbsttest()
    if "-h" in a or "--help" in a:
        print(__doc__)
        return 0
    if [x for x in a if x != "--erklaere"]:
        print("Aufruf: python3 automation/jury_bruecke_wache.py [--erklaere | --selbsttest]", file=sys.stderr)
        return 2
    try:
        e = standard_eingaben()
        b = lauf(e, voll="--erklaere" in a)
    except Exception as ex:  # noqa: BLE001 — ein blinder Wächter meldet sich, statt zu schweigen
        print(f"{WARN} JURY-BRÜCKE: unklar ({type(ex).__name__}: {str(ex)[:120]}) — python3 automation/jury_sitzung.py --liste")
        return 0
    if "--erklaere" in a:
        print(erklaerung(b, e["jetzt"]))
    elif b["zeile"]:
        print(b["zeile"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
