#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_jury_bruecke_wache.py — Gegenprobe der Jury-Brücke (08.12.2026): Selbsttest am Original UND an einer Kopie an anderem Pfad, danach die Mutationsprobe.

Die Mutationsprobe baut je Schutzbedingung eine KAPUTTE Kopie (ein Textersatz in einer Kopie der Wache oder der drei Jury-Module, nie im Original), lässt dort
`jury_bruecke_wache.py --selbsttest` laufen und verlangt, dass er ROT wird. ROT heisst: eine PRÜFUNG schlägt an (der Selbsttest druckt den Fehlerkopf «SELBSTTEST FEHLER»);
ein Mutant, der nur an einem Absturz (Traceback) oder Syntaxfehler stirbt, gilt als Fehler (Hausregel messgeraet-zuerst). Wird eine Kopie nicht rot, schützt der Selbsttest die
Bedingung nicht (Mutant «ÜBERLEBT»); findet der Ersatz seinen Anker nicht mehr, wurde der Quelltext umgebaut und die Probe muss nachgezogen werden (ebenfalls Fehler — lieber ein lauter
Kanarienvogel als eine Probe, die stillschweigend nichts mehr mutiert).
Der Selbsttest selbst prüft auch die ECHTE Verdrahtung: main([]) ohne Ersatz von standard_eingaben() gegen Wegwerf-Dateien und einen lokalen Wegwerf-Server (Probe W).

Kein Netz, keine echten Marken, kein echter Jury-Cache: alles läuft im Wegwerf-Verzeichnis; die echten Dateien werden nicht angefasst.
Zeit: der Aufseher wartet auf die täglichen Prüfungen synchron (timeout 900 für ALLE), darum bleibt dieser Test kurz: die Echtzeitprobe des Selbsttests (1 s gegen einen trägen Wegwerf-Server,
curl --max-time) läuft nur im grünen Lauf am Original, an der Kopie und beim einen Mutanten, den nur sie entdeckt (NUR_ECHTZEIT); alle übrigen Mutanten laufen mit JURY_BRUECKE_OHNE_ECHTZEIT=1.
  python3 automation/test_jury_bruecke_wache.py      # Exit 0 = Original + Kopie grün und jeder Mutant rot (≈ 30-40 s auf der geteilten Maschine, 63 Mutanten)
"""
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
WACHE = "jury_bruecke_wache.py"
DATEIEN = (WACHE, "gemini_jury.py", "zweitmodell.py", "jury_sitzung.py")  # die Wache importiert die drei Jury-Module aus ihrem eigenen Ordner

BS = chr(92)  # Rückstrich: die Anker für WARN müssen die Escape-Folge «\u26a0\ufe0f» als TEXT enthalten, nicht das Zeichen selbst
ANKER_WARN = 'WARN = "' + BS + 'u26a0' + BS + 'ufe0f"'
NEU_WARN = 'WARN = "' + BS + 'u26a0"'

MUT_MAX_TIME = "curl ohne --max-time (träger Server hält den Lauf auf)"
NUR_ECHTZEIT = (MUT_MAX_TIME,)  # nur dieser Mutant wird erst von der Echtzeitprobe (träger Server) entdeckt; alle anderen laufen ohne sie

# (Name, Datei, Anker = EXAKT einmal im Quelltext, Ersatz)
MUTANTEN = [
    # ── Marken und Stufen
    ("Marken-Gültigkeit ausgebaut (abgelaufene Marke zählt)", WACHE, "if not jetzt - mt < gueltig:  # MUT marke_gueltig", "if False:  # MUT marke_gueltig"),
    ("Groq-Marke ohne Bildmodell zählt", WACHE,
     'if modell is not None and modell not in open(pfad, encoding="utf-8", errors="replace").read():  # MUT marke_modell', "if False:  # MUT marke_modell"),
    ("fehlender Schlüssel macht die Stufe nicht leer", WACHE, '{"leer": (not schluessel[name]) or mt is not None,  # MUT schluessel_praesenz', '{"leer": mt is not None,  # MUT schluessel_praesenz'),
    ("Groq leer, sobald EIN Schlüssel gemerkt ist (any statt all)", WACHE, '"leer": all(m is not None for m in mts),  # MUT groq_alle', '"leer": any(m is not None for m in mts),  # MUT groq_alle'),
    ("API leer, sobald EINE Stufe leer ist (any statt all)", WACHE, 'leer = all(s["leer"] for s in st.values())  # MUT stufen_alle', 'leer = any(s["leer"] for s in st.values())  # MUT stufen_alle'),
    # ── Erholt-Regel und «seit»
    ("Sitzungs-Urteile zählen als API-Urteil", WACHE, 'if isinstance(v, dict) and v.get("modell") != "sitzung":  # MUT api_ohne_sitzung', "if isinstance(v, dict):  # MUT api_ohne_sitzung"),
    ("Erholt-Regel ausgebaut", WACHE, "erholt = leer and neu is not None and t_api is not None and t_api > neu + ERHOLT_MARGE_S  # MUT erholt_regel", "erholt = False  # MUT erholt_regel"),
    ("Erholt-Abstand 0 (dieselbe Anfrage gilt als Erholung)", WACHE, "ERHOLT_MARGE_S = 900", "ERHOLT_MARGE_S = 0"),
    ("«seit» nimmt nur die älteste Marke", WACHE,
     "seit = max(t_api, alt) if t_api is not None and alt is not None else (t_api if t_api is not None else alt)  # MUT seit", "seit = alt  # MUT seit"),
    ("früher Ausstieg bei lebender API ausgebaut (lädt trotzdem Videos)", WACHE, 'if not b["api_leer"] and not voll:  # MUT frueher_ausstieg', "if False:  # MUT frueher_ausstieg"),
    # ── Zeile und Schwellen
    ("Puffer-Schwelle ausgebaut", WACHE, 'if not (b["ohne"] > 0 or b["gueltig"] < PUFFER_MIN):  # MUT bedarf', 'if not (b["ohne"] > 0):  # MUT bedarf'),
    ("Puffer-Grenze: <= statt <", WACHE, 'b["gueltig"] < PUFFER_MIN):  # MUT bedarf', 'b["gueltig"] <= PUFFER_MIN):  # MUT bedarf'),
    ("Bedarf: und statt oder", WACHE, 'b["ohne"] > 0 or b["gueltig"] < PUFFER_MIN', 'b["ohne"] > 0 and b["gueltig"] < PUFFER_MIN'),
    ("ungeprüfte Reels lösen nicht aus", WACHE, 'if not (b["ohne"] > 0 or b["gueltig"] < PUFFER_MIN):  # MUT bedarf', 'if not (b["gueltig"] < PUFFER_MIN):  # MUT bedarf'),
    ("Zeile auch bei nicht leerer API", WACHE, 'if not b["api_leer"]:\n        return None', "if False:\n        return None"),
    ("Warnzeichen ohne Variationsselektor", WACHE, ANKER_WARN, NEU_WARN),
    # ── Reels
    ("durchgefallene Urteile zählen als OK", WACHE, 'if v.get("ok") is True:  # MUT ok_streng', "if True:  # MUT ok_streng"),
    ("Download-Fehler zählt als «ohne Urteil»", WACHE, 'return "unpruefbar", None  # MUT download_fehler', 'return "ohne", None  # MUT download_fehler'),
    ("Signatur-Cache ohne Ablauf", WACHE, 'if isinstance(ein, dict) and e["jetzt"] - float(ein.get("t", 0)) < SIG_TTL_S:  # MUT sig_ttl', "if isinstance(ein, dict):  # MUT sig_ttl"),
    ("Signatur-Cache-Schlüssel ohne Caption", WACHE, r'hashlib.sha1((url + "\x00" + caption).encode())', "hashlib.sha1((url).encode())"),
    # ── die drei Jury-Module (Kopien): die Wache muss ihre Regeln WIRKLICH benutzen
    ("Ready-Filter von reels_lesen ausgebaut", "jury_sitzung.py", 'if len(r) > ix["status"] and r[ix["status"]] == "ready" and r[ix["video_url"]]:',
     'if len(r) > ix["status"] and r[ix["video_url"]]:'),
    ("Urteils-Schlüssel ohne Caption (sig_von)", "jury_sitzung.py", "return hashlib.sha1(roh + caption.encode()).hexdigest()", "return hashlib.sha1(roh).hexdigest()"),
    ("cache_urteil prüft die Gültigkeit nicht", "jury_sitzung.py", "            if not g.cache_gueltig(v):\n                continue", "            if False:\n                continue"),
    ("cache_gueltig lässt jedes Urteil gelten", "gemini_jury.py",
     'return v.get("modell") == "sitzung" or not (RUNDEN > 1 and grenzfall(v) and "runden" not in v)', "return True"),
    # ── Download-Weg (curl)
    ("curl ohne -f (HTTP-404-Seite gilt als Video)", WACHE, '"-sfL"', '"-sL"'),
    ("Mindestgrösse 2000 Bytes ausgebaut", WACHE, "len(r.stdout) >= 2000", "len(r.stdout) >= 0"),
    ("curl ohne Protokoll-Beschränkung (file:// erlaubt)", WACHE, '"--proto", "=http,https", "--proto-redir", "=http,https",\n              ', ""),
    ("Zeitbudget des Downloads ignoriert", WACHE, "if rest >= 3 else None", "if True else None"),
    # ── Nachbesserung 08.12.2026 (unabhängiger Prüfer C4): Download-Grenzen, Verdrahtung der Groq-Marken, Randfälle — jeder dieser Mutanten hatte den alten Selbsttest überlebt
    ("curl ohne --max-filesize (beliebig grosse Datei wird geladen)", WACHE, '"--max-filesize", str(DL_MAX_BYTES), ', ""),
    (MUT_MAX_TIME, WACHE, '"--max-time", str(int(frist)), ', ""),
    ("Frist des Aufrufs ignoriert den Rest des Budgets (min(frist, rest) → frist)", WACHE, "holen_curl(url, min(frist, rest))", "holen_curl(url, frist)"),
    ("Gesamtbudget des Downloads 4000 s statt 40 s", WACHE, "DL_BUDGET_S = 40  #", "DL_BUDGET_S = 4000  #"),
    ("Frist je Video 200 s statt 20 s", WACHE, "DL_FRIST_S = 20  #", "DL_FRIST_S = 200  #"),
    ("Groq-Marken gelten 20 min statt 6 h (Verdrahtung in standard_eingaben)", WACHE,
     '"groq": [(z._groq_leer_marke(n), z.LEER_GUELTIG_S) for n in range(1, k + 1)]', '"groq": [(z._groq_leer_marke(n), 1200) for n in range(1, k + 1)]'),
    ("Groq-Marken: der letzte Schlüssel fehlt (range(1, k))", WACHE, "for n in range(1, k + 1)]", "for n in range(1, k)]"),
    ("Erholt-Regel ohne «neu is not None» (Absturz, wenn keine frische Marke da ist)", WACHE,
     "erholt = leer and neu is not None and t_api is not None and t_api > neu + ERHOLT_MARGE_S", "erholt = leer and t_api is not None and t_api > neu + ERHOLT_MARGE_S"),
    ("Marke aus der Zukunft gilt nicht (Uhrabweichung)", WACHE, "if not jetzt - mt < gueltig:  # MUT marke_gueltig", "if not 0 <= jetzt - mt < gueltig:  # MUT marke_gueltig"),
    ("unlesbare Reel-Quelle zählt als «ohne Urteil» statt «nicht prüfbar»", WACHE, 'return "unpruefbar", None\n    if v is None:', 'return "ohne", None\n    if v is None:'),
    # ── CLI-Vertrag
    ("main() ohne Fangnetz (blinder Lauf schweigt nicht mehr sauber)", WACHE, "    except Exception as ex:  # noqa: BLE001 — ein blinder Wächter", "    except ZeroDivisionError as ex:  # noqa: BLE001 — ein blinder Wächter"),
    ("unbekannte Option endet mit Exit 0", WACHE, 'file=sys.stderr)\n        return 2', 'file=sys.stderr)\n        return 0'),
    # ── Nachbesserung 08.12.2026 (Zweitprüfer C4): die ECHTE Verdrahtung (main() ohne Ersatz von standard_eingaben), das jüngste API-Urteil, curl-Abbruch, Satzvariante, Signatur-Cache
    ("Verdrahtung: CSV und Jury-Cache vertauscht", WACHE, '"csv": js.CSV_PFAD, "cache": g.CACHE,', '"csv": g.CACHE, "cache": js.CSV_PFAD,'),
    ("Verdrahtung: die Uhr steht auf 0 (jetzt immer 0)", WACHE, '"jetzt": jetzt if jetzt is not None else time.time()', '"jetzt": 0'),
    ("Verdrahtung: kein Download-Weg (holen = None)", WACHE, '"holen": holen_mit_budget()}', '"holen": None}'),
    ("Verdrahtung: kein Signatur-Cache (sigs = None)", WACHE, '"sigs": SIG_CACHE,', '"sigs": None,'),
    ("Verdrahtung: Flag «bezahlter Schlüssel da» immer False", WACHE, '"bezahlt": bool(g.schluessel())', '"bezahlt": False'),
    ("Verdrahtung: Flag «bezahlter Schlüssel da» immer True", WACHE, '"bezahlt": bool(g.schluessel())', '"bezahlt": True'),
    ("Verdrahtung: Flag «Gratis-Schlüssel da» immer True", WACHE, '"frei": bool(g.frei_schluessel())', '"frei": True'),
    ("Verdrahtung: Flag «Gratis-Schlüssel da» immer False", WACHE, '"frei": bool(g.frei_schluessel())', '"frei": False'),
    ("Verdrahtung: --erklaere ruft lauf() ohne voll (liest bei lebender API keine Reels)", WACHE, 'b = lauf(e, voll="--erklaere" in a)', "b = lauf(e, voll=False)"),
    ("jüngstes API-Urteil: ein älterer Eintrag ersetzt den jüngeren (>= statt <=)", WACHE, "t[1] <= best", "t[1] >= best"),
    ("jüngstes API-Urteil: das ERSTE API-Urteil gewinnt", WACHE, "(best is not None and t[1] <= best)", "best is not None"),
    ("jüngstes API-Urteil: das LETZTE API-Urteil gewinnt", WACHE, "(best is not None and t[1] <= best)", "False"),
    ("curl-Abbruch mitten im Transfer gilt als Video (returncode ungeprüft)", WACHE, "r.returncode == 0 and ", ""),
    ("ein einzelnes Reel ohne Urteil bekommt den Satz «nichts zu beurteilen» (ohne > 1 statt > 0)", WACHE, 'if b["ohne"] > 0:\n        return kopf', 'if b["ohne"] > 1:\n        return kopf'),
    ("Signatur-Cache: ein beschädigtes JSON lässt den Lauf abstürzen (ValueError nicht gefangen)", WACHE, "except (OSError, ValueError):\n        return {}", "except OSError:\n        return {}"),
    ("Signatur-Cache: ein JSON-Array statt Objekt wird übernommen", WACHE, "return d if isinstance(d, dict) else {}", "return d"),
    ("Signatur-Cache: veraltete Schlüssel werden nie gestutzt", WACHE, "sigs = {k: x for k, x in sigs.items() if k in benutzt}  # nur die aktuellen Reels behalten", "pass  # nur die aktuellen Reels behalten"),
    # ── Zusatz 08.12.2026 (eigene Sonde, nicht in der Mängelliste): die Schutz-Handler (except-Zweige) — jeder überlebte den Selbsttest oder starb nur an einem Absturz
    ("reel_pruefen: ein kaputtes Reel legt den Lauf lahm (except Exception → nur OSError)", WACHE,
     "    except Exception:  # noqa: BLE001 — ein kaputter Reel darf den Wächter nicht lahmlegen; er zählt als «nicht prüfbar»", "    except OSError:  # noqa: BLE001"),
    ("sigs_schreiben: ein Schreibfehler des Signatur-Caches wird nicht mehr geschluckt", WACHE,
     "    except OSError:\n        pass  # Cache ist nur Tempo; der nächste Lauf lädt eben noch einmal", "    except ZeroDivisionError:\n        pass"),
    ("_marke: eine fehlende Marke (OSError) wird nicht mehr geschluckt", WACHE, "        return mt\n    except OSError:\n        return None", "        return mt\n    except ZeroDivisionError:\n        return None"),
    ("letztes_api_urteil: ein fehlender Jury-Cache wird nicht mehr geschluckt", WACHE,
     "    except OSError:\n        return None\n    return calendar.timegm", "    except ZeroDivisionError:\n        return None\n    return calendar.timegm"),
    ("letztes_api_urteil: eine kaputte Zeile (kein JSON / keine Zeit) wird nicht mehr übersprungen", WACHE,
     "                except ValueError:\n                    continue\n                if isinstance(v, dict)", "                except ZeroDivisionError:\n                    continue\n                if isinstance(v, dict)"),
    ("holen_curl: ein nicht startbares curl (OSError) wird nicht mehr geschluckt", WACHE,
     "    except (OSError, subprocess.SubprocessError):\n        return None", "    except ZeroDivisionError:\n        return None"),
]


def kopie(wurzel, mutant=None):
    """Legt <wurzel>/automation/ mit Kopien der vier Dateien an; wendet den Mutanten an. → (Pfad der Wache, Fehlertext|None)"""
    ordner = os.path.join(wurzel, "automation")
    os.makedirs(ordner)
    for d in DATEIEN:
        shutil.copy(os.path.join(HIER, d), os.path.join(ordner, d))
    if mutant:
        _, datei, alt, neu = mutant
        pfad = os.path.join(ordner, datei)
        src = open(pfad, encoding="utf-8").read()
        if src.count(alt) != 1:
            return None, f"Anker {alt[:60]!r} kommt {src.count(alt)}× in {datei} vor (nicht genau 1×) — Mutationsprobe nachziehen"
        mutiert = src.replace(alt, neu, 1)
        try:
            compile(mutiert, f"<mutant {datei}>", "exec")  # ein Mutant, der nur an einem Syntaxfehler stirbt, bewiese nichts
        except SyntaxError as ex:
            return None, f"Mutant ist kein gültiger Python-Code ({ex.msg}) — Ersatztext prüfen"
        open(pfad, "w", encoding="utf-8").write(mutiert)
    return os.path.join(ordner, WACHE), None


def selbsttest(pfad, echtzeit=True):
    """Startet `--selbsttest` der Wache an `pfad`. Mit echtzeit=False entfällt die Echtzeitprobe des Selbsttests (1 s Wartezeit gegen einen trägen Server, JURY_BRUECKE_OHNE_ECHTZEIT=1):
    der Aufseher wartet synchron auf die täglichen Prüfungen, darum läuft sie nur dort, wo sie gebraucht wird — im grünen Lauf am Original und an der Kopie und beim Mutanten,
    der nur sie entdeckt. Ein Mutant, der sie bräuchte und ohne sie läuft, bliebe grün — und würde als ÜBERLEBT gemeldet, nie stillschweigend durchgewunken."""
    env = dict(os.environ)
    if echtzeit:
        env.pop("JURY_BRUECKE_OHNE_ECHTZEIT", None)
    else:
        env["JURY_BRUECKE_OHNE_ECHTZEIT"] = "1"
    r = subprocess.run([sys.executable, pfad, "--selbsttest"], capture_output=True, text=True, timeout=180, cwd=os.path.dirname(pfad), env=env)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    fehler, zeilen = [], []
    wurzel = tempfile.mkdtemp(prefix="jury_bruecke_kopie_")
    try:
        for d in DATEIEN + (os.path.basename(__file__),):
            try:
                py_compile.compile(os.path.join(HIER, d), cfile=os.path.join(wurzel, "pyc", d + "c"), doraise=True)  # Syntaxprüfung ohne Spuren im Repo oder in /tmp
            except py_compile.PyCompileError as ex:
                fehler.append(f"Syntax {d}: {str(ex)[:160]}")
        rc, out = selbsttest(os.path.join(HIER, WACHE))
        if rc != 0:
            fehler.append("Selbsttest am Original rot: " + out[-300:])
        pfad, f0 = kopie(os.path.join(wurzel, "gruen"))
        rc, out = selbsttest(pfad)
        if rc != 0:
            fehler.append("Selbsttest an der Kopie (anderer Pfad) rot — fest verdrahteter Pfad? " + out[-300:])
        tot = 0
        for m in MUTANTEN:
            pfad, f = kopie(os.path.join(wurzel, f"m{tot}"), m)
            tot += 1
            if f:
                fehler.append(f"Mutant «{m[0]}»: {f}")
                continue
            rc, out = selbsttest(pfad, echtzeit=m[0] in NUR_ECHTZEIT)
            if rc == 0:
                fehler.append(f"Mutant ÜBERLEBT: «{m[0]}» — der Selbsttest bleibt grün, obwohl die Bedingung fehlt")
            elif "SELBSTTEST FEHLER" not in out:  # rot heisst: eine PRÜFUNG schlägt an (Fehlerkopf des Selbsttests) — ein Traceback allein ist ein Absturz, kein Beleg für eine Schutzbedingung
                fehler.append(f"Mutant «{m[0]}» wird nur durch einen ABSTURZ rot, keine Prüfung schlägt an (kein «SELBSTTEST FEHLER»): {out[-200:]!r}")
            else:
                zeilen.append(f"  rot erkannt: {m[0]}")
    finally:
        shutil.rmtree(wurzel, ignore_errors=True)
    erkannt = len(zeilen)
    if fehler:
        print("\n".join(zeilen))
        print("TEST FEHLER (jury_bruecke_wache):\n  " + "\n  ".join(fehler))
        print(f"MUTATIONSPROBE: {erkannt} von {len(MUTANTEN)} Mutanten rot")
        return 1
    print(f"TEST OK (jury_bruecke_wache): Selbsttest am Original und an einer Kopie grün · MUTATIONSPROBE: {erkannt} von {len(MUTANTEN)} Mutanten rot")
    return 0


if __name__ == "__main__":
    sys.exit(main())
