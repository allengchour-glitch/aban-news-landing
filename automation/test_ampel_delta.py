"""Gegenprobe für die DELTA-AUSGABE der Betreiber-Ampel (08.12.2026, Verbesserung C3b «ampel-delta»).

Regel (betreiber_ampel.py, Block «DELTA-AUSGABE»): ein unveränderter Dauerposten wird höchstens 1× je 24 h voll gedruckt, dazwischen zählt EINE Zählzeile
«+N bekannte Dauerposten (…--alle zeigt alles)» ihn mit; NEUE und GEKIPPTE Posten (Text ändert sich über die Ziffern hinaus) erscheinen sofort voll;
Bestellungen, Zahlungen, Disputes und Lieferbarkeit werden NIE unterdrückt; Zustandsdatei fehlt/kaputt → alles voll (fail-open); `--alle` zeigt alles.
Nachbesserung (Prüfer-Mangel 1): DREI Aufrufer teilen sich das Skript — der LESER (Stundenroutine), der AUFSEHER (`OHNE_AUFSEHER=1`, Ausgabe nur in
engine_keepalive_vom_aufseher.log) und der Neustart-HOOK (Ausgabe nur in engine_keepalive_vom_hook.log). Der Zustand gehört dem KANAL des Aufrufers: ein Log-Lauf
darf dem Leser nie einen neuen oder gekippten Posten wegnehmen. Das prüfen die Gruppen F–I: Kanal-Erkennung, Zustandspfad, die Folge Leser/Aufseher/Hook
in-process UND mit echten Kindprozessen, deren Standardausgabe wie im Betrieb in eine Log- bzw. Task-Datei zeigt.

Alles mit Attrappen-Prüfungen und einer Attrappen-Uhr: kein Netz, keine CJ-/Shopify-Abfrage, die echte Zustandsdatei bleibt unberührt. Fälle in BEIDE
Richtungen (ein Test, der nur «still» kann, ist keiner).

Aufruf:  python3 automation/test_ampel_delta.py                    (Exit 0 = alle Fälle grün)
         python3 automation/test_ampel_delta.py --mutationsprobe   (baut je Schutzbedingung eine Kopie OHNE sie und verlangt ROT; Exit 0 = alle erkannt)
Läuft an jeder Kopie (Pfade aus __file__); AMPEL_MUT_DIR=<Ordner> lädt eine veränderte betreiber_ampel.py von dort (so macht es die Mutationsprobe)."""
import atexit, calendar, contextlib, glob, importlib, io, json, os, shutil, subprocess, sys, tempfile, time, traceback

HIER = os.path.dirname(os.path.abspath(__file__))
MUT_DIR = os.environ.get("AMPEL_MUT_DIR")


def mutationsprobe():
    """Je Schutzbedingung eine Kopie von betreiber_ampel.py ohne sie; der Test muss dort ROT werden. Trifft eine Ersetzung nicht genau einmal → Fehler
    (die Falle «str.replace traf nicht» sähe sonst wie ein grüner Test aus)."""
    quelle = open(os.path.join(HIER, "betreiber_ampel.py"), encoding="utf-8").read()
    ZUSTAND_SCHREIBEN = "        _ampel_zustand_schreiben(pfad, neuer_zustand, jetzt)\n"
    MUSTER_ZEILE = r'AMPEL_LOG_KANAL = re.compile(r"^engine_keepalive_vom_([A-Za-z0-9_-]{1,32})\.log\Z")'     # die Zeile in betreiber_ampel.py, wörtlich
    M = [
        ("M01 geschützte Posten dürfen leise werden", 'if name not in leise or name in laut or "⛔" in text:', 'if name not in leise or "⛔" in text:'),
        ("M02 unklassifizierte Prüfung darf leise werden (fail-closed weg)", 'if name not in leise or name in laut or "⛔" in text:', 'if name in laut or "⛔" in text:'),
        ("M03 «⛔»-Text darf leise werden", 'if name not in leise or name in laut or "⛔" in text:', "if name not in leise or name in laut:"),
        ("M04 neuer Posten wird nicht voll gedruckt", "        alt = zustand.get(name)\n", '        alt = zustand.get(name) or {"h": h, "t": jetzt}\n'),
        ("M05 gekippter Posten bleibt leise", 'elif alt["h"] != h:', "elif False:"),
        ("M06 nach 24 h nie wieder voll", 'elif not 0 <= jetzt - alt["t"] < ttl:', "elif False:"),
        ("M07 Zeitstempel aus der Zukunft gilt als frisch", 'elif not 0 <= jetzt - alt["t"] < ttl:', 'elif not jetzt - alt["t"] < ttl:'),
        ("M08 Ziffernänderung macht Posten zum «gekippten»", '    ohne_zahlen = re.sub(r"\\d+(?:[.,\':]\\d+)*", "#", text)\n', "    ohne_zahlen = text\n"),
        ("M09 unterdrückte Posten werden nicht mitgezählt", "            bekannt += 1\n", "            pass\n"),
        ("M10 verschwundener Posten bleibt im Zustand", "    voll, bekannt, neu = [], 0, {}\n", "    voll, bekannt, neu = [], 0, dict(zustand)\n"),
        ("M11 bekannter Posten setzt seine Zeit zurück (nie wieder fällig)", "            neu[name] = alt                                         # letzte VOLLE Ausgabe bleibt der Bezugspunkt\n",
         '            neu[name] = {"h": h, "t": jetzt}\n'),
        ("M12 Zustand wird nicht fortgeschrieben", ZUSTAND_SCHREIBEN, "        pass\n"),
        ("M13 --alle wird ignoriert", 'if "--alle" in argv or _ampel_aufrufer_braucht_alles():', "if _ampel_aufrufer_braucht_alles():"),
        ("M14 --alle verbraucht den Zustand", '        print("BRAUCHT DICH: " + " · ".join(t for _, t in posten))\n        return\n',
         '        print("BRAUCHT DICH: " + " · ".join(t for _, t in posten))\n'
         '        _ampel_zustand_schreiben(zustand_pfad or os.environ.get("AMPEL_GESEHEN_DATEI") or _ampel_zustand_pfad(_ampel_kanal()), '
         '{n: {"h": _ampel_hash(t), "t": 1.0} for n, t in posten}, 1.0)\n        return\n'),
        ("M15 Handy-Bot wird nicht erkannt", 'return any(os.path.basename(a.decode("utf-8", "ignore")) == "handy_bot.py" for a in f.read().split(b"\\0") if a)', "return False"),
        ("M16 kaputte Zustandsdatei lässt die Ampel abstürzen", "        return aus\n    except Exception:\n        return {}\n", "        return aus\n    except Exception:\n        raise\n"),
        ("M17 fremde Zustandsversion wird geglaubt", 'd.get("v") != AMPEL_ZUSTAND_VERSION or ', ""),
        ("M18 Müll im Zustandseintrag wird geglaubt (h)", 'isinstance(v.get("h"), str) and ', ""),
        ("M19 Müll im Zustandseintrag wird geglaubt (t)", "isinstance(t, (int, float))", "True"),
        ("M20 Schreibfehler stürzt die Ampel ab", "        return True\n    except Exception:\n        return False\n", "        return True\n    except Exception:\n        raise\n"),
        ("M21 Fehler in der Delta-Logik schweigt die Ampel", "    except Exception:                    # ein Fehler in der Delta-Logik", "    except ZeroDivisionError:            # ein Fehler in der Delta-Logik"),
        ("M22 Zustand wird VOR der Ausgabe fortgeschrieben", "    print(zeile)\n    if neuer_zustand is not None:\n        sys.stdout.flush()",
         "    if neuer_zustand is not None:\n        _ampel_zustand_schreiben(pfad, neuer_zustand, jetzt)\n    print(zeile)\n    if neuer_zustand is not None:\n        sys.stdout.flush()"),
        ("M23 Token-Regel entfällt", "if ohne_token and f in MIT_TOKEN:", "if False:"),
        ("M24 leere Antworten werden mitgedruckt", "posten = [(n, t if isinstance(t, str) else str(t)) for n, t in posten if t]", "posten = [(n, t) for n, t in posten]"),
        ("M25 offene Punkte entfallen", '    if rest:\n        posten.append(("offene_punkte"', '    if False:\n        posten.append(("offene_punkte"'),
        ("M26 ohne Posten wird trotzdem gedruckt", "    if not posten:\n        return\n", "    if False:\n        return\n"),
        ("M27 Schlüssel ist nicht der Prüfungsname", "posten.append((f.__name__, f()))", 'posten.append(("x", f()))'),
        ("M28 Zählzeile ohne --alle-Hinweis", 'AMPEL_ALLE_HINWEIS = "python3 automation/betreiber_ampel.py --alle zeigt alles"', 'AMPEL_ALLE_HINWEIS = "bekannt"'),
        ("M29 Wiederholung erst nach 48 h", "AMPEL_WIEDERHOLUNG_S = 24 * 3600", "AMPEL_WIEDERHOLUNG_S = 48 * 3600"),
        ("M30 Wiederholung schon nach 1 h", "AMPEL_WIEDERHOLUNG_S = 24 * 3600", "AMPEL_WIEDERHOLUNG_S = 1 * 3600"),
        ("M31 Dispute nicht mehr geschützt", '"bigbuy_ticket", "cj_dispute_1017", ', '"bigbuy_ticket", '),
        ("M32 Lieferbarkeit (CJ ausgelistet) nicht mehr geschützt", '"druck_profil_netz", "cj_nachpruefung_netz", ', '"druck_profil_netz", '),
        ("M33 Dauerposten fehlt in der Klassifikation", '    "bot_puls", "guard_vollpass_netz",', '    "guard_vollpass_netz",'),
        ("M34 Aufrufer-Erkennung liest den falschen Prozess", 'f"/proc/{os.getppid() if ppid is None else ppid}/cmdline"', 'f"/proc/{os.getpid()}/cmdline"'),
        ("M40 nach einem Delta-Fehler wird der Zustand überschrieben", '        zeile, neuer_zustand = "BRAUCHT DICH: " + " · ".join(t for _, t in posten), None',
         '        zeile, neuer_zustand = "BRAUCHT DICH: " + " · ".join(t for _, t in posten), {}'),
        ("M36 Leerraum-Unterschied macht Posten zum «gekippten»", '    return re.sub(r"\\s+", " ", ohne_zahlen).strip()\n', "    return ohne_zahlen\n"),
        ("M37 falscher Standard-Zustandspfad", 'AMPEL_ZUSTAND_DATEI = "/tmp/_ampel_gesehen.json"', 'AMPEL_ZUSTAND_DATEI = "/tmp/_ampel_anders.json"'),
        ("M38 Umgebungsvariable für den Zustandspfad wird ignoriert", 'pfad = zustand_pfad or os.environ.get("AMPEL_GESEHEN_DATEI") or _ampel_zustand_pfad(_ampel_kanal())',
         "pfad = zustand_pfad or _ampel_zustand_pfad(_ampel_kanal())"),
        ("M39 Zustand wird nicht atomar geschrieben", "            os.replace(tmp, pfad)\n",
         '            open(pfad, "w", encoding="utf-8").write(open(tmp, encoding="utf-8").read())\n'),
        ("M35 Zustand trägt den Klartext statt eines Hashes", "return hashlib.sha256(_ampel_norm(text).encode(\"utf-8\")).hexdigest()[:20]", "return _ampel_norm(text)"),
        # ── Nachbesserung 08.12. (Prüfer-Mängel 1–3) ──
        ("M41 flush() vor dem Zustandsschreiben entfällt (gepufferte Ausgabe scheitert erst beim flush)",
         "        sys.stdout.flush()               # scheitert die Ausgabe (Pipe zu), wird der Zustand NICHT fortgeschrieben\n", "        pass\n"),
        ("M42 offene Punkte wieder als Dauerposten (die Zahl ginge in der Normalisierung unter)",
         ['    "waisen_verzeichnis"})\n', '"alter_lieferblock", "iban_grep", "offene_punkte"})'], ['    "waisen_verzeichnis", "offene_punkte"})\n', '"alter_lieferblock", "iban_grep"})']),
        ("M43 Trennung entfernt: alle Aufrufer teilen die Datei des Lesers", 'os.environ.get("AMPEL_GESEHEN_DATEI") or _ampel_zustand_pfad(_ampel_kanal())',
         'os.environ.get("AMPEL_GESEHEN_DATEI") or AMPEL_ZUSTAND_DATEI'),
        ("M44 Log-Erkennung entfällt (der Hook gälte als Leser)", "        m = AMPEL_LOG_KANAL.match(os.path.basename(ziel))\n        if m:\n            return m.group(1)\n", "        pass\n"),
        ("M45 OHNE_AUFSEHER=1 wird nicht erkannt", '    if (umgebung or {}).get("OHNE_AUFSEHER") == "1":\n        return "aufseher"\n', ""),
        ("M46 Zusatz « (deleted)» wird nicht abgeschnitten", '        if ziel.endswith(" (deleted)"):\n            ziel = ziel[:-len(" (deleted)")]\n', ""),
        ("M47 Log-Muster zu weit (jede .log-Datei ist ein Log-Kanal)", MUSTER_ZEILE, r'AMPEL_LOG_KANAL = re.compile(r"^(.+)\.log\Z")'),
        ("M48 Kanalname ohne Längengrenze", MUSTER_ZEILE, MUSTER_ZEILE.replace("{1,32}", "+")),
        ("M49 Kanalname darf leer sein", MUSTER_ZEILE, MUSTER_ZEILE.replace("{1,32}", "{0,32}")),
        ("M50 Kanalname darf beliebige Zeichen tragen (Leerzeichen, Punkte)", MUSTER_ZEILE, MUSTER_ZEILE.replace("[A-Za-z0-9_-]", "[^/]")),
        ("M51 Fehler in der Kanal-Erkennung stürzen die Ampel ab", "        return _ampel_kanal_aus(_ampel_stdout_ziel(), os.environ)\n    except Exception:\n        return None\n",
         "        return _ampel_kanal_aus(_ampel_stdout_ziel(), os.environ)\n    except ZeroDivisionError:\n        return None\n"),
        ("M52 die alte gemeinsame Zustandsdatei (Version 1) wird geglaubt", "AMPEL_ZUSTAND_VERSION = 2 ", "AMPEL_ZUSTAND_VERSION = 1 "),
        ("M53 der Kanal gewinnt gegen eine ausdrückliche Pfad-Vorgabe", 'pfad = zustand_pfad or os.environ.get("AMPEL_GESEHEN_DATEI") or _ampel_zustand_pfad(_ampel_kanal())',
         'pfad = _ampel_zustand_pfad(_ampel_kanal(), zustand_pfad or os.environ.get("AMPEL_GESEHEN_DATEI"))'),
        ("M54 der Kanalname geht nicht in den Dateinamen ein", '    return f"{wurzel}_{kanal}{endung}"\n', '    return f"{wurzel}{endung}"\n'),
        ("M55 alle Log-Kanäle teilen eine Datei", '    return f"{wurzel}_{kanal}{endung}"\n', '    return f"{wurzel}_log{endung}"\n'),
        ("M56 die Erkennung liest die Fehlerausgabe statt der Standardausgabe", 'os.readlink("/proc/self/fd/1")', 'os.readlink("/proc/self/fd/2")'),
        ("M57 jeder Wert von OHNE_AUFSEHER gilt (auch «0»)", '    if (umgebung or {}).get("OHNE_AUFSEHER") == "1":\n', '    if (umgebung or {}).get("OHNE_AUFSEHER"):\n'),
        ("M58 ein angehängtes Zeilenende gilt noch als Log-Name", MUSTER_ZEILE, MUSTER_ZEILE.replace(r"\Z", "$")),
    ]
    env0 = {k: v for k, v in os.environ.items() if k != "AMPEL_MUT_DIR"}
    r0 = subprocess.run([sys.executable, os.path.join(HIER, "test_ampel_delta.py")], capture_output=True, text=True, timeout=180, env=env0)
    print(f"Grundlauf ohne Änderung: Exit {r0.returncode} {'(grün)' if r0.returncode == 0 else '— ABBRUCH, Test ist schon ohne Mutation rot:'}")
    if r0.returncode != 0:
        print(r0.stdout[-2000:], r0.stderr[-1000:])
        return 1
    schlecht = []
    for name, alt, neu in M:
        paare = list(zip(alt, neu)) if isinstance(alt, list) else [(alt, neu)]          # eine Mutation darf mehrere Stellen ändern; JEDE muss genau 1× treffen
        falsch = [(a, quelle.count(a)) for a, _ in paare if quelle.count(a) != 1]
        if falsch:
            print(f"  {name}: Mutationsstelle trifft {falsch[0][1]}× statt 1× — Mutation ungültig")
            schlecht.append(name)
            continue
        mut = quelle
        for a, ersatz in paare:
            mut = mut.replace(a, ersatz)
        try:
            compile(mut, "mutation", "exec")
        except SyntaxError as e:
            print(f"  {name}: Mutation ist kein gültiger Python-Code ({e.msg}) — ungültig")
            schlecht.append(name)
            continue
        ordner = tempfile.mkdtemp(prefix="ampel_mut_")
        open(os.path.join(ordner, "betreiber_ampel.py"), "w", encoding="utf-8").write(mut)
        r = subprocess.run([sys.executable, os.path.join(HIER, "test_ampel_delta.py")], capture_output=True, text=True, timeout=180,
                           env={**env0, "AMPEL_MUT_DIR": ordner})
        shutil.rmtree(ordner, ignore_errors=True)
        faelle = [z for z in r.stdout.splitlines() if z.startswith("  ") and not z.startswith("   ")]
        if r.returncode == 0:
            print(f"  {name}: GRÜN — der Test hat die fehlende Schutzbedingung NICHT bemerkt")
            schlecht.append(name)
        else:
            print(f"  {name}: ROT ({len(faelle)} Fall/Fälle, z. B. {faelle[0].strip()[:90] if faelle else (r.stderr.strip().splitlines() or ['Absturz'])[-1][:90]})")
    print(f"Mutationsprobe: {len(M) - len(schlecht)} von {len(M)} Schutzbedingungen vom Test erkannt" + ("" if not schlecht else f" — LÜCKEN: {', '.join(schlecht)}"))
    return 1 if schlecht else 0


if "--mutationsprobe" in sys.argv:
    sys.exit(mutationsprobe())

sys.path.insert(0, HIER)
if MUT_DIR:                                        # Mutationsprobe: veränderte Kopie von betreiber_ampel.py aus einem anderen Ordner
    sys.path.insert(0, MUT_DIR)
TMP = tempfile.mkdtemp(prefix="ampel_delta_test_")
atexit.register(shutil.rmtree, TMP, True)
os.environ["AMPEL_GESEHEN_DATEI"] = os.path.join(TMP, "standard_nie_die_echte.json")   # selbst ein Pfad-Versehen träfe nie /tmp/_ampel_gesehen.json
b = importlib.import_module("betreiber_ampel")
ECHTER_STANDARD = b.AMPEL_ZUSTAND_DATEI                           # gemerkt für die Prüfung; danach nie mehr die echte Datei erreichbar (auch nicht per Mutation)
b.AMPEL_ZUSTAND_DATEI = os.path.join(TMP, "standard_konstante_nie_die_echte.json")
FEHLER = []
ERWARTET_ORT = MUT_DIR or HIER
if os.path.dirname(os.path.abspath(b.__file__)) != os.path.abspath(ERWARTET_ORT):
    print(f"ROT: betreiber_ampel kommt aus {b.__file__}, erwartet in {ERWARTET_ORT}")
    sys.exit(1)

HINWEIS = "python3 automation/betreiber_ampel.py --alle zeigt alles"
T0 = float(calendar.timegm((2026, 12, 8, 6, 7, 28)))
H = 3600.0


ZAEHLER = [0]


def kurz(wert, n=260):
    """Lesbare Darstellung für Fehlermeldungen: lange Zeilen werden vorn und hinten gezeigt (die Mitte ist Attrappen-Text)."""
    s = repr(wert)
    return s if len(s) <= n else s[: n // 2] + f" …[{len(s)} Zeichen]… " + s[-n // 2:]


def pruefe(name, ist, soll):
    ZAEHLER[0] += 1
    if ist != soll:
        FEHLER.append(f"{name}: {kurz(ist)} statt {kurz(soll)}")


def wahr(name, bedingung, detail=""):
    ZAEHLER[0] += 1
    if not bedingung:
        FEHLER.append(f"{name}: Bedingung nicht erfüllt {detail}".rstrip())


def gruppe(f):
    """Jede Gruppe läuft für sich: ein Absturz in einer Gruppe verdeckt die anderen nicht (und zählt als ROT)."""
    try:
        f()
    except Exception as e:
        FEHLER.append(f"Absturz in {f.__name__}: {type(e).__name__}: {e} [{traceback.format_exc().splitlines()[-3].strip()}]")
    return f


def zaehlzeile(n):
    return f"+{n} bekannte Dauerposten ({HINWEIS})"


# ── Attrappen: 13 Dauerposten wie im Lauf von 06:07 + 1 geschützter Posten; von Lauf zu Lauf ändern sich NUR Zahlen ──────────────────────────────────
LAUT = "cj_nachpruefung_netz"
LEISE = ["bot_puls", "unterkat_netz", "server_platte_netz", "claude_md_groesse", "lux_assistent_netz", "google_feedback", "kategorie_offen",
         "metricool_kanaele", "social_meta_live", "ki_guthaben", "server_waechter", "judgeme_verdacht", "index_stand"]
LAUF = [0]
SONDER = {}                                                    # Name → fester Text (überschreibt den Zahlentext)


def text_von(name, n):
    return (f"⚠️ {name.upper()}: seit {840 + n}.{n} h, {n + 1} Stück (Stand {n}:{10 + n} UTC) — "
            + ("Lorem ipsum dolor sit amet, " * 9)[:200])


STANDARD = object()


def attrappe(name, text=STANDARD):
    """Attrappen-Prüfung mit dem Namen der echten: Standardtext (nur Zahlen je Lauf anders), fester Text, None/"" (nichts zu melden) oder eine Ausnahme."""
    def f():
        t = text_von(name, LAUF[0]) if text is STANDARD else text
        if text is STANDARD and name in SONDER:
            t = SONDER[name]
        if isinstance(t, Exception):
            raise t
        return t
    f.__name__ = name
    return f


def standard_pruefungen():
    return [attrappe(n) for n in [LAUT] + LEISE]


def lauf(pruefungen, jetzt, pfad, argv=(), handy=False, rest=0, zugang=None, ausgabe=None, kanal=None):
    """Ein Aufruf von main() mit Attrappen; gibt das Gedruckte zurück (eine Zeile, ohne Zeilenende). kanal = der Aufrufer-Kanal, den die Erkennung melden soll
    (None = Leser): die Umgebung des Test-Starters (seine Standardausgabe, OHNE_AUFSEHER) darf nie ins Ergebnis hineinspielen."""
    puffer = ausgabe if ausgabe is not None else io.StringIO()
    alt = (b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles, b._ampel_kanal)
    b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles, b._ampel_kanal = (lambda: zugang), (lambda: rest), (lambda ppid=None: handy), (lambda: kanal)
    try:
        with contextlib.redirect_stdout(puffer):
            b.main(argv=list(argv), jetzt=jetzt, pruefungen=pruefungen, zustand_pfad=pfad)
    finally:
        b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles, b._ampel_kanal = alt
    return puffer.getvalue()


def zeile(ausgabe):
    pruefe("Ausgabe ist genau EINE Zeile", ausgabe.count("\n"), 1 if ausgabe else 0)
    return ausgabe.rstrip("\n")


def voll_erwartet(n):
    return "BRAUCHT DICH: " + " · ".join(text_von(x, n) for x in [LAUT] + LEISE)


def zustand_datei(name):
    return os.path.join(TMP, name + ".json")


# ══ A. Reine Entscheidung (ampel_delta) ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════
def posten_von(n):
    return [(x, text_von(x, n)) for x in [LAUT] + LEISE]


@gruppe
def a_reine_entscheidung():
    voll, bekannt, z = b.ampel_delta(posten_von(0), {}, T0)
    pruefe("A1 erster Lauf: alles voll", (len(voll), bekannt), (14, 0))
    pruefe("A1b Gründe erster Lauf", sorted({g for _, _, g in voll}), ["immer", "neu"])
    pruefe("A1c Zustand trägt nur die 13 Dauerposten (nie den geschützten)", sorted(z), sorted(LEISE))
    voll, bekannt, z2 = b.ampel_delta(posten_von(1), z, T0 + H)
    pruefe("A2 zweiter Lauf, nur Zahlen anders: nur der geschützte Posten voll", [(n, g) for n, _, g in voll], [(LAUT, "immer")])
    pruefe("A2b 13 Dauerposten leise mitgezählt", bekannt, 13)
    pruefe("A2c kein Posten verschwindet ungezählt", len(voll) + bekannt, 14)
    pruefe("A3 Bezugspunkt bleibt die letzte VOLLE Ausgabe (nicht der letzte Lauf)", {v["t"] for v in z2.values()}, {T0})
    # 24-Stunden-Grenze
    voll, bekannt, _ = b.ampel_delta(posten_von(2), z, T0 + 86400 - 1)
    pruefe("A4 eine Sekunde vor 24 h: noch leise", (len(voll), bekannt), (1, 13))
    voll, bekannt, z3 = b.ampel_delta(posten_von(2), z, T0 + 86400)
    pruefe("A4b nach genau 24 h: alle 13 Dauerposten wieder voll (fällig)", (len(voll), bekannt, sorted({g for n, _, g in voll if n != LAUT})), (14, 0, ["faellig"]))
    pruefe("A4c nach der Wiederholung läuft die Frist neu", {v["t"] for v in z3.values()}, {T0 + 86400})
    voll, bekannt, _ = b.ampel_delta(posten_von(3), z3, T0 + 86400 + H)
    pruefe("A4d eine Stunde nach der Wiederholung wieder leise", (len(voll), bekannt), (1, 13))
    voll, bekannt, _ = b.ampel_delta(posten_von(1), z, T0 + 7200, wiederholung_s=7200)
    pruefe("A4e die Frist ist ein Parameter (2 h → fällig)", bekannt, 0)
    # NEU
    ohne = [p for p in posten_von(1) if p[0] != "index_stand"]
    _, _, zo = b.ampel_delta(ohne, z, T0 + H)
    voll, bekannt, _ = b.ampel_delta(posten_von(2), zo, T0 + 2 * H)
    pruefe("A5 neuer Dauerposten (nicht im Zustand) erscheint sofort voll", [(n, g) for n, _, g in voll if n != LAUT], [("index_stand", "neu")])
    pruefe("A5b Rest leise", bekannt, 12)
    # GEKIPPT — Texte, die die ECHTEN Prüfungen erzeugen können (filtergrenze_wache.bewerte: ℹ️ «nahe der Grenze» → ⚠️ «≥ 4'300»); ein Fixture, das die echte
    # Funktion nie liefert, prüft nichts (Prüfer-Mangel 3: claude_md_groesse sagt immer ℹ️ und kippt nie, der frühere Fall A6.1 war unrealistisch)
    for nr, (name, alt_t, neu_t) in enumerate([
            ("filtergrenze_netz", "ℹ️ FILTERGRENZE: nahe der Grenze: elektronik-technik 4123",
             "⚠️ FILTERGRENZE: elektronik-technik 4321 aktive Produkte ≥ 4'300 — die Reserve unter 5'000 ist fast weg: Leiter Stufe 2 am selben Tag schreiben"),
            ("unterkat_netz", "UNTERKATEGORIEN: 5 grosse Hauptkategorie(n) (Uhren 31 %)", "UNTERKATEGORIEN: 5 grosse Hauptkategorie(n) (Uhren 31 %; Schmuck 20 %)"),
            ("server_waechter", "Hetzner-Wächter STILL seit 53.0 Tagen", "Hetzner-Wächter läuft wieder")], 1):
        _, _, zk = b.ampel_delta([(name, alt_t)], {}, T0)
        voll, bekannt, _ = b.ampel_delta([(name, neu_t)], zk, T0 + H)
        pruefe(f"A6.{nr} gekippter Posten ({name}) erscheint sofort voll", ([g for _, _, g in voll], bekannt), (["gekippt"], 0))
    wahr("A6b die drei Beispielposten dürfen leise werden (sonst bewiese A6 nichts)", {"filtergrenze_netz", "unterkat_netz", "server_waechter"} <= b.AMPEL_DAUERPOSTEN)
    _, _, zk = b.ampel_delta([("claude_md_groesse", "ℹ️ CLAUDE.md 69'181 Byte, 3 Zeilen")], {}, T0)
    voll, bekannt, _ = b.ampel_delta([("claude_md_groesse", "ℹ️ CLAUDE.md 69'872 Byte, 12 Zeilen")], zk, T0 + H)
    pruefe("A7 nur Ziffern/Dezimalzahlen/Uhrzeiten anders: leise", (len(voll), bekannt), (0, 1))
    pruefe("A7b Normalisierung", b._ampel_norm("69'181 Byte um 05:49 UTC am 08.12. seit 846.0 h"), "# Byte um # UTC am #. seit # h")
    wahr("A7c ℹ️ und ⚠️ sind verschieden", b._ampel_hash("ℹ️ X 1") != b._ampel_hash("⚠️ X 1"))
    wahr("A7d gleicher Text mit anderen Ziffern: gleicher Hash", b._ampel_hash("X 1 h") == b._ampel_hash("X 99 h"))
    wahr("A7e Leerraum (doppelt, Zeilenumbruch, am Rand) zählt nicht", b._ampel_hash("a  b\n c ") == b._ampel_hash("a b c"))
    wahr("A7f …aber ein anderes Wort schon", b._ampel_hash("a b c") != b._ampel_hash("a b d"))
    # BEKANNTE GRENZE (Prüfer-Mangel 3, Journal 08.12.): eine reine Zahlenänderung bleibt leise — auch über die 70'000-Byte-Grenze von claude_md_groesse, deren Text
    # immer «ℹ️» trägt. Wer die Normalisierung ändert (z. B. nach Stellenzahl), muss diese Zeile bewusst anfassen.
    t_alt = "ℹ️ CLAUDE.md 69'949 Byte (Grenze ~70'000): älteste Index-Einzeilen unter «📚 Jüngste Lehren» VERBATIM ins Journal «📚 Index-Archiv» verschieben"
    t_neu = t_alt.replace("69'949", "70'412")
    _, _, zk = b.ampel_delta([("claude_md_groesse", t_alt)], {}, T0)
    voll, bekannt, _ = b.ampel_delta([("claude_md_groesse", t_neu)], zk, T0 + H)
    pruefe("A7g BEKANNTE GRENZE: 69'949 → 70'412 Byte (gleicher Wortlaut) bleibt bis zur 24-h-Wiederholung leise", (len(voll), bekannt), (0, 1))
    voll, bekannt, _ = b.ampel_delta([("claude_md_groesse", t_neu)], zk, T0 + 86400)
    pruefe("A7h …und steht nach 24 h wieder voll da (die Grenze verschwindet nicht für immer)", ([g for _, _, g in voll], bekannt), (["faellig"], 0))
    # GESCHÜTZT: jeder Name aus IMMER_VOLL, auch mit identischem Text im Zustand
    for name in sorted(b.AMPEL_IMMER_VOLL):
        zs = {name: {"h": b._ampel_hash("gleicher Text 1"), "t": T0}}
        voll, bekannt, zneu = b.ampel_delta([(name, "gleicher Text 2")], zs, T0 + 60, dauerposten=b.AMPEL_DAUERPOSTEN | {name})
        pruefe(f"A8 geschützt {name}: nie unterdrückt (auch wenn jemand ihn zusätzlich als Dauerposten einträgt)", ([g for _, _, g in voll], bekannt), (["immer"], 0))
    # fail-closed
    zs = {"neue_pruefung_xyz": {"h": b._ampel_hash("T 1"), "t": T0}}
    voll, bekannt, _ = b.ampel_delta([("neue_pruefung_xyz", "T 2")], zs, T0 + 60)
    pruefe("A9 unklassifizierte Prüfung wird nie unterdrückt", ([g for _, _, g in voll], bekannt), (["immer"], 0))
    _, _, zk = b.ampel_delta([("bot_puls", "BOT STILL 1")], {}, T0)
    voll, bekannt, _ = b.ampel_delta([("bot_puls", "⛔ BOT STILL 2")], zk, T0 + 60)
    pruefe("A10 Text mit ⛔ ist immer voll (auch bei gleichem Rest)", ([g for _, _, g in voll], bekannt), (["immer"], 0))
    _, _, zk = b.ampel_delta([("bot_puls", "⛔ BOT STILL 1")], {}, T0)
    voll, bekannt, _ = b.ampel_delta([("bot_puls", "⛔ BOT STILL 2")], zk, T0 + 60)
    pruefe("A10b ⛔ auch im zweiten Lauf noch voll", ([g for _, _, g in voll], bekannt), (["immer"], 0))
    # Verschwinden und Wiederkehr
    _, _, zk = b.ampel_delta(posten_von(0), {}, T0)
    _, _, zk2 = b.ampel_delta([p for p in posten_von(1) if p[0] != "bot_puls"], zk, T0 + H)
    wahr("A11 verschwundener Posten fliegt aus dem Zustand", "bot_puls" not in zk2)
    voll, _, _ = b.ampel_delta(posten_von(2), zk2, T0 + 2 * H)
    pruefe("A11b kommt er wieder, ist er neu (voll)", [(n, g) for n, _, g in voll if n == "bot_puls"], [("bot_puls", "neu")])
    # Zeitstempel aus der Zukunft, NaN, inf
    for was, t in (("Zukunft", T0 + 10 * H), ("NaN", float("nan")), ("inf", float("inf")), ("-inf", float("-inf")), ("0", 0.0)):
        voll, bekannt, _ = b.ampel_delta([("bot_puls", "BOT STILL 1")], {"bot_puls": {"h": b._ampel_hash("BOT STILL 1"), "t": t}}, T0)
        pruefe(f"A12 Zeitstempel {was} im Zustand: fällig (voll), nie dauerhaft leise", ([g for _, _, g in voll], bekannt), (["faellig"], 0))
    # Reihenfolge der vollen Posten
    voll, _, _ = b.ampel_delta(posten_von(0), {}, T0)
    pruefe("A13 Reihenfolge wie in der Eingabe", [n for n, _, _ in voll], [LAUT] + LEISE)
    # IMMER gewinnt gegen DAUERPOSTEN
    voll, bekannt, _ = b.ampel_delta([("a", "x 1")], {"a": {"h": b._ampel_hash("x 1"), "t": T0}}, T0 + 60, dauerposten={"a"}, immer_voll={"a"})
    pruefe("A14 in beiden Mengen: IMMER gewinnt", ([g for _, _, g in voll], bekannt), (["immer"], 0))
    voll, bekannt, _ = b.ampel_delta([], {}, T0)
    pruefe("A15 leere Eingabe", (voll, bekannt), ([], 0))


# ══ B. Zustandsdatei ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
@gruppe
def b_zustandsdatei():
    pruefe("B1 Datei fehlt → leerer Zustand", b._ampel_zustand_lesen(os.path.join(TMP, "gibt_es_nicht.json")), {})
    gut = {"h": "abc", "t": T0}
    faelle = {
        "kein JSON": "{kaputt", "leer": "", "Liste": "[]", "null": "null", "Zahl": "7", "fremde Version": json.dumps({"v": 3, "posten": {"a": gut}}),
        "alte gemeinsame Version 1": json.dumps({"v": 1, "posten": {"a": gut}}),
        "ohne Version": json.dumps({"posten": {"a": gut}}), "posten ist Liste": json.dumps({"v": 2, "posten": []}),
        "Binärmüll": None,
    }
    for name, inhalt in faelle.items():
        p = os.path.join(TMP, "kaputt_" + name.replace(" ", "_") + ".json")
        if inhalt is None:
            open(p, "wb").write(b"\xff\xfe\x00\x01garbage")
        else:
            open(p, "w", encoding="utf-8").write(inhalt)
        pruefe(f"B2 kaputte Zustandsdatei «{name}» → leerer Zustand, kein Absturz", b._ampel_zustand_lesen(p), {})
    p = os.path.join(TMP, "gemischt.json")
    open(p, "w", encoding="utf-8").write('{"v":2,"posten":{"ok":{"h":"abc","t":1.5},"t_text":{"h":"abc","t":"abc"},"h_zahl":{"h":5,"t":1},"kein_dict":[1],'
                                         '"ohne_t":{"h":"x"},"nan":{"h":"x","t":NaN}}}')
    z = b._ampel_zustand_lesen(p)
    pruefe("B3 nur die brauchbaren Einträge bleiben (Müll fliegt einzeln raus, der Rest wird behalten)", sorted(z), ["nan", "ok"])
    pruefe("B3b Zeit als Zahl", z["ok"], {"h": "abc", "t": 1.5})
    # Schreiben
    p = os.path.join(TMP, "schreiben.json")
    pruefe("B4 schreiben", b._ampel_zustand_schreiben(p, {"a": gut}, T0), True)
    pruefe("B4b Roundtrip", b._ampel_zustand_lesen(p), {"a": gut})
    d = json.load(open(p, encoding="utf-8"))
    pruefe("B4c Version (2 = Zustand je Kanal) und Stand in der Datei", (d["v"], d["stand"]), (2, "2026-12-08T06:07:28Z"))
    pruefe("B4d keine Temp-Reste", glob.glob(os.path.join(TMP, ".ampel_gesehen.*")), [])
    p = os.path.join(TMP, "atomar.json")
    b._ampel_zustand_schreiben(p, {"alt": gut}, T0)
    vor = open(p, "rb").read()
    echt = os.replace

    def kaputt_ersetzen(*a, **k):
        raise OSError("Attrappe: Ersetzen scheitert")
    os.replace = kaputt_ersetzen
    try:
        ok = b._ampel_zustand_schreiben(p, {"neu": gut}, T0 + H)
    finally:
        os.replace = echt
    pruefe("B4f scheitert das Ersetzen: False, die alte Datei bleibt unversehrt (atomar), keine Temp-Reste",
           (ok, open(p, "rb").read() == vor, glob.glob(os.path.join(TMP, ".ampel_gesehen.*"))), (False, True, []))
    pruefe("B5 Ordner existiert nicht → False, kein Absturz", b._ampel_zustand_schreiben(os.path.join(TMP, "nix", "da", "z.json"), {"a": gut}, T0), False)
    os.makedirs(os.path.join(TMP, "ein_ordner.json"), exist_ok=True)
    pruefe("B5b Ziel ist ein Ordner → False, kein Absturz", b._ampel_zustand_schreiben(os.path.join(TMP, "ein_ordner.json"), {"a": gut}, T0), False)
    pruefe("B5c nach Fehlschlägen keine Temp-Reste", glob.glob(os.path.join(TMP, ".ampel_gesehen.*")), [])
    # Der Zustand trägt keinen Klartext (/tmp ist für jeden lesbar): nur Hash und Zeit
    koeder = "KOEDER-" + "KLARTEXT-" + "NICHT-SPEICHERN"
    p = zustand_datei("ohne_klartext")
    lauf([attrappe("bot_puls", f"BOT STILL {koeder} 7")], T0, p)
    inhalt = open(p, encoding="utf-8").read()
    wahr("B6 Zustandsdatei enthält den Posten-Text nicht", koeder not in inhalt and "BOT STILL" not in inhalt, inhalt[:120])
    pruefe("B6b nur Hash und Zeit je Posten", sorted(json.loads(inhalt)["posten"]["bot_puls"]), ["h", "t"])


# ══ C. main() Ende zu Ende ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
@gruppe
def c_ende_zu_ende():
    p = zustand_datei("c1")
    pr = standard_pruefungen()
    LAUF[0] = 0
    l1 = zeile(lauf(pr, T0, p))
    pruefe("C1 erster Lauf = die ganze Zeile wie früher (gleiches Format, gleiche Reihenfolge)", l1, voll_erwartet(0))
    wahr("C1b Zustand geschrieben", os.path.exists(p))
    LAUF[0] = 1
    l2 = zeile(lauf(pr, T0 + H, p))
    pruefe("C2 zweiter Lauf: nur der geschützte Posten + Zählzeile", l2, "BRAUCHT DICH: " + text_von(LAUT, 1) + " · " + zaehlzeile(13))
    b1, b2 = len(l1.encode("utf-8")), len(l2.encode("utf-8"))
    wahr("C2b zweiter Lauf unter 3'500 Byte (Auftrag)", b2 < 3500, f"({b2} B)")
    wahr("C2c zweiter Lauf höchstens 15 % des ersten", b2 <= 0.15 * b1, f"({b2} von {b1} B)")
    print(f"MESSUNG: erster Lauf {b1} B, zweiter Lauf {b2} B ({100 * b2 / b1:.1f} %), gespart {b1 - b2} B")
    # neuer Posten im dritten Lauf
    neu_text = "⚠️ LEERE-KOLLEKTIONEN: 3 leere Kollektionen im Onlineshop"
    SONDER["koll_leer"] = neu_text
    l3 = zeile(lauf(pr + [attrappe("koll_leer")], T0 + 2 * H, p))
    wahr("C3 neuer Posten erscheint im nächsten Lauf VOLL", neu_text in l3)
    pruefe("C3b dazu der geschützte Posten und die Zählzeile mit den 13 bekannten", l3, f"BRAUCHT DICH: {text_von(LAUT, 1)} · {neu_text} · {zaehlzeile(13)}")
    # gekippter Posten (ℹ️ → ⚠️) im vierten Lauf
    l4a = zeile(lauf(pr + [attrappe("koll_leer")], T0 + 3 * H, p))
    wahr("C3c unverändert bekannt: koll_leer jetzt leise", neu_text not in l4a and l4a.endswith(zaehlzeile(14)), l4a[-120:])
    SONDER["koll_leer"] = neu_text.replace("⚠️", "ℹ️")
    l4b = zeile(lauf(pr + [attrappe("koll_leer")], T0 + 4 * H, p))
    wahr("C4 gekippter Posten (⚠️ → ℹ️) erscheint sofort voll", SONDER["koll_leer"] in l4b and l4b.endswith(zaehlzeile(13)), l4b[-160:])
    # 24 Stunden nach dem ersten Lauf: die Dauerposten kommen wieder voll
    LAUF[0] = 5
    l5 = zeile(lauf(pr + [attrappe("koll_leer")], T0 + 86400, p))
    wahr("C5 nach 24 h erscheinen die 13 ursprünglichen Dauerposten wieder voll", all(text_von(x, 5) in l5 for x in LEISE), l5[:100])
    wahr("C5b …aber nicht der frisch gedruckte koll_leer", SONDER["koll_leer"] not in l5 and l5.endswith(zaehlzeile(1)), l5[-100:])
    l6 = zeile(lauf(pr + [attrappe("koll_leer")], T0 + 86400 + H, p))
    pruefe("C5c eine Stunde später wieder leise", l6, "BRAUCHT DICH: " + text_von(LAUT, 5) + " · " + zaehlzeile(14))
    SONDER.clear()


@gruppe
def c_alle_und_ausfaelle():
    pr = standard_pruefungen()
    LAUF[0] = 0
    p = zustand_datei("c_alle")
    lauf(pr, T0, p)
    vorher = open(p, "rb").read()
    LAUF[0] = 1
    la = zeile(lauf(pr, T0 + H, p, argv=["--alle"]))
    pruefe("C6 --alle zeigt alle Posten voll", la, voll_erwartet(1))
    pruefe("C6b --alle fasst den Zustand nicht an", open(p, "rb").read(), vorher)
    p2 = zustand_datei("c_alle_ohne")
    la = zeile(lauf(pr, T0, p2, argv=["--alle"]))
    pruefe("C6c --alle ohne Zustandsdatei: voll und legt keine an", (la, os.path.exists(p2)), (voll_erwartet(1), False))
    # --alle liefert alle echten Prüfungen (Namen der Modul-Liste): jede erscheint mit ihrem Text
    alle = [attrappe(n.__name__, f"{n.__name__} 1") for n in b._alle_pruefungen()]
    la = zeile(lauf(alle, T0, zustand_datei("c_alle_alle"), argv=["--alle"]))
    pruefe("C6d --alle: alle Prüfungen der Modul-Liste erscheinen", [n.__name__ for n in alle if f"{n.__name__} 1" not in la], [])
    pruefe("C6e …genau so viele Teile wie Prüfungen", la.count(" · ") + 1, len(alle))
    # Zustandsdatei fehlt / kaputt → alles voll
    LAUF[0] = 2
    pruefe("C7 Zustandsdatei fehlt → alles voll", zeile(lauf(pr, T0, zustand_datei("fehlt_noch"))), voll_erwartet(2))
    pk = zustand_datei("kaputt_main")
    open(pk, "w").write("{kaputt")
    pruefe("C7b Zustandsdatei kaputt → alles voll", zeile(lauf(pr, T0, pk)), voll_erwartet(2))
    pruefe("C7c …und wird dabei heil geschrieben", sorted(b._ampel_zustand_lesen(pk)), sorted(LEISE))
    pf = zustand_datei("fremde_version")
    open(pf, "w").write(json.dumps({"v": 99, "posten": {n: {"h": b._ampel_hash(text_von(n, 2)), "t": T0} for n in LEISE}}))
    pruefe("C7d Zustand mit fremder Version → alles voll", zeile(lauf(pr, T0 + 60, pf)), voll_erwartet(2))
    pa = zustand_datei("alte_gemeinsame_datei")
    open(pa, "w").write(json.dumps({"v": 1, "stand": "2026-12-08T10:14:47Z", "posten": {n: {"h": b._ampel_hash(text_von(n, 2)), "t": T0} for n in LEISE}}))
    pruefe("C7e die alte gemeinsame Zustandsdatei (Version 1, von Log-Läufen verbraucht) gilt nicht: der Leser sieht beim Einbau einmal alles",
           zeile(lauf(pr, T0 + 60, pa)), voll_erwartet(2))
    wahr("C7f …und die Datei ist danach auf Version 2", json.load(open(pa, encoding="utf-8")).get("v") == 2)
    # Zustand nicht schreibbar → trotzdem korrekte Ausgabe, kein Absturz
    pruefe("C8 Zustandsordner fehlt → Ausgabe kommt trotzdem (alles voll)", zeile(lauf(pr, T0, os.path.join(TMP, "nix", "z.json"))), voll_erwartet(2))
    # Fehler in der Delta-Logik → wie früher alles
    pd = zustand_datei("delta_fehler")
    lauf(pr, T0, pd)
    vor = open(pd, "rb").read()
    alt = b.ampel_delta
    b.ampel_delta = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("Attrappe: Delta-Logik kaputt"))
    try:
        pruefe("C9 Fehler in der Delta-Logik → volle Zeile, nie Schweigen", zeile(lauf(pr, T0 + H, pd)), voll_erwartet(2))
    finally:
        b.ampel_delta = alt
    pruefe("C9b …und der Zustand bleibt unangetastet", open(pd, "rb").read(), vor)
    # Handy-Bot als Aufrufer
    ph = zustand_datei("handy")
    lauf(pr, T0, ph)
    vor = open(ph, "rb").read()
    LAUF[0] = 3
    pruefe("C10 Handy-Bot als Aufrufer: die ganze Liste", zeile(lauf(pr, T0 + H, ph, handy=True)), voll_erwartet(3))
    pruefe("C10b …und er verbraucht den Zustand des Aufsehers nicht", open(ph, "rb").read(), vor)
    LAUF[0] = 4
    wahr("C10c danach sieht der Aufseher weiter nur das Delta", zeile(lauf(pr, T0 + 2 * H, ph)).endswith(zaehlzeile(13)))
    # Ausgabe scheitert → Zustand wird NICHT fortgeschrieben
    pb = zustand_datei("pipe_zu")

    class Zu(io.StringIO):
        def write(self, s):
            raise BrokenPipeError("Attrappe: Pipe geschlossen")
    try:
        lauf(pr, T0, pb, ausgabe=Zu())
    except BrokenPipeError:
        pass
    pruefe("C11 scheitert die Ausgabe, wird der Zustand nicht fortgeschrieben (der nächste Lauf zeigt alles erneut)", os.path.exists(pb), False)

    class Gepuffert(io.StringIO):
        """Wie eine Pipe oder Logdatei im Betrieb: write() landet im Puffer und geht durch, erst flush() scheitert (Pipe zu, Platte voll)."""
        def flush(self):
            raise BrokenPipeError("Attrappe: flush scheitert")
    pg = zustand_datei("flush_scheitert")
    puffer = Gepuffert()
    fehler = None
    try:
        lauf(pr, T0, pg, ausgabe=puffer)
    except OSError as e:
        fehler = type(e).__name__
    pruefe("C11b scheitert erst das flush (write ging durch), wird der Zustand ebenfalls nicht fortgeschrieben", (fehler, os.path.exists(pg)), ("BrokenPipeError", False))
    wahr("C11c …und die Zeile stand im Puffer (der Fall ist also echt: ohne flush hätte das Schreiben des Zustands folgen müssen)", puffer.getvalue().startswith("BRAUCHT DICH: "))
    # keine Posten → keine Ausgabe
    pn = zustand_datei("leer")
    pruefe("C12 keine Posten → keine Ausgabe, kein Zustand", (lauf([attrappe("bot_puls", None), attrappe("claude_md_groesse", "")], T0, pn), os.path.exists(pn)), ("", False))


@gruppe
def c_pruefungen_und_token():
    # eine kaputte Prüfung wird gemeldet (nie Schweigen); als Dauerposten genau einmal voll, als geschützte immer
    pk = zustand_datei("kaputte_pruefung")
    pr = [attrappe("indexnow_netz", ValueError("x")), attrappe("cj_dispute_1017", RuntimeError("y"))]
    l1 = zeile(lauf(pr, T0, pk))
    pruefe("C13 kaputte Prüfungen erscheinen mit Namen und Fehlerart", l1, "BRAUCHT DICH: indexnow_netz: unklar (ValueError) · cj_dispute_1017: unklar (RuntimeError)")
    l2 = zeile(lauf(pr, T0 + H, pk))
    pruefe("C13b zweiter Lauf: Dauerposten-Fehler leise, geschützte Prüfung weiter voll", l2, "BRAUCHT DICH: cj_dispute_1017: unklar (RuntimeError) · " + zaehlzeile(1))
    # offene Punkte und Zugang weg: Zugang weg ist die Ampel selbst → immer voll; offene Punkte tragen ihr einziges Signal in der ZAHL («1 Punkte» → «5 Punkte»),
    # die Normalisierung macht Zahlen unsichtbar → ebenfalls immer voll (Prüfer-Mangel 3; der frühere Fall C14b zementierte das Verschwinden der Zahl)
    pz = zustand_datei("zugang")
    pr = [attrappe("bot_puls", "BOT STILL 1")]
    l1 = zeile(lauf(pr, T0, pz, rest=3, zugang="⛔ ZUGANG WEG: Shop-Token"))
    pruefe("C14 Zugang weg + offene Punkte + Prüfung: alles voll, Reihenfolge wie früher", l1,
           "BRAUCHT DICH: ⛔ ZUGANG WEG: Shop-Token · BOT STILL 1 · 3 Punkte in COWORK-AUFTRAEGE.md")
    l2 = zeile(lauf(pr, T0 + H, pz, rest=4, zugang="⛔ ZUGANG WEG: Shop-Token"))
    pruefe("C14b zweiter Lauf: Zugang weg UND die offenen Punkte bleiben voll (die neue Zahl 4 ist sichtbar), nur die Prüfung ist leise", l2,
           "BRAUCHT DICH: ⛔ ZUGANG WEG: Shop-Token · 4 Punkte in COWORK-AUFTRAEGE.md · " + zaehlzeile(1))
    pz2 = zustand_datei("punkte_zahl")
    zeile(lauf(pr, T0, pz2, rest=1))
    l3 = zeile(lauf(pr, T0 + H, pz2, rest=5))
    wahr("C14c offene Punkte 1 → 5: die neue Zahl steht im nächsten Lauf voll da", "5 Punkte in COWORK-AUFTRAEGE.md" in l3, l3[-120:])
    # Token-Regel unverändert: ohne Shop-Token laufen die MIT_TOKEN-Prüfungen nicht, mit Token laufen sie
    aufrufe = []

    def stub(name):
        def f():
            aufrufe.append(name)
            return f"{name} 1"
        f.__name__ = name
        return f
    alt = {n: getattr(b, n) for n in ("liechtenstein_gesperrt", "klingen_pingpong", "grow_zaehler", "drafts_ohne_quittung", "datei_speicher_voll",
                                       "video_deckel", "alter_lieferblock")}
    alt_tok = b.TOKPFAD
    try:
        for n in alt:
            setattr(b, n, stub(n))
        ohne_andere = stub("bot_puls")
        b.TOKPFAD = os.path.join(TMP, "kein_token.txt")
        alt_z, alt_o = b.zugang_weg, b.offene_punkte
        b.zugang_weg, b.offene_punkte = (lambda: None), (lambda: 0)
        try:
            b._ampel_sammeln([getattr(b, n) for n in alt] + [ohne_andere])
            pruefe("C15 ohne Shop-Token laufen nur die tokenfreien Prüfungen", aufrufe, ["bot_puls"])
            aufrufe.clear()
            tok = os.path.join(TMP, "token.txt")
            open(tok, "w").write("x")
            b.TOKPFAD = tok
            b._ampel_sammeln([getattr(b, n) for n in alt] + [ohne_andere])
            pruefe("C15b mit Shop-Token laufen alle", sorted(aufrufe), sorted(list(alt) + ["bot_puls"]))
        finally:
            b.zugang_weg, b.offene_punkte = alt_z, alt_o
    finally:
        b.TOKPFAD = alt_tok
        for n, f in alt.items():
            setattr(b, n, f)


@gruppe
def c_standardpfad():
    pruefe("C16 Standard-Zustandsdatei laut Auftrag", ECHTER_STANDARD, "/tmp/_ampel_gesehen.json")
    env_pfad = os.path.join(TMP, "per_umgebung.json")
    alt_env = os.environ.get("AMPEL_GESEHEN_DATEI")
    try:
        os.environ["AMPEL_GESEHEN_DATEI"] = env_pfad
        LAUF[0] = 0
        lauf(standard_pruefungen(), T0, None)
        pruefe("C16b ohne Pfad-Parameter gilt die Umgebungsvariable AMPEL_GESEHEN_DATEI", (os.path.exists(env_pfad), os.path.exists(b.AMPEL_ZUSTAND_DATEI)), (True, False))
        os.environ.pop("AMPEL_GESEHEN_DATEI")
        lauf(standard_pruefungen(), T0, None)
        pruefe("C16c ohne beides gilt die Standardkonstante", os.path.exists(b.AMPEL_ZUSTAND_DATEI), True)
    finally:
        if alt_env is not None:
            os.environ["AMPEL_GESEHEN_DATEI"] = alt_env


# ══ D. Klassifikation: JEDE Prüfung ist ausdrücklich eingeordnet ═══════════════════════════════════════════════════════════════════════════════════
PFLICHT_GESCHUETZT = {          # unabhängig von der Liste im Modul festgehalten: das darf NIE leise werden
    "cj_dispute_1017": "Dispute", "shopify_rechnung": "Zahlung", "bigbuy_ticket": "Zahlung", "cj_sku_netz": "Bestellung (SKU-Erkennung)",
    "kassen_sentinel_netz": "Bestellung (Kassen-Tarif)", "druck_profil_netz": "Bestellung (Druck-Tarif)", "grow_zaehler": "Bestellungen (Zähler)",
    "werbetest": "Kauf-Trichter", "verkauf_gewinn": "verkaufte Varianten", "verlust_kaufbar": "Verlustware kaufbar",
    "klingen_pingpong": "Lieferbarkeit (Klingen)", "waffen_netz": "Lieferbarkeit (Waffen)", "cj_nachpruefung_netz": "Lieferbarkeit (CJ ausgelistet)",
    "drafts_ohne_quittung": "Lieferbarkeit (nicht mehr verfügbar)", "fortura_bestand_alter": "Lieferbarkeit (Bestand)",
    "fortura_zugang": "Lieferbarkeit (Feed-Zugang)", "alter_lieferblock": "Lieferzeit", "kassen_lieferdatum": "Lieferdatum",
    "liechtenstein_gesperrt": "Lieferland", "iban_grep": "Sicherheit", "zugang_weg": "Ampel selbst",
}

PFLICHT_ZAHL_IST_SIGNAL = {      # Posten, deren einziges Signal die ZAHL ist: die Normalisierung (Ziffern → «#») würde eine Verschlechterung verstecken
    "offene_punkte": "offene Betreiber-Punkte in COWORK-AUFTRAEGE.md («1 Punkte» → «5 Punkte»)",
}


@gruppe
def d_klassifikation():
    namen = [f.__name__ for f in b._alle_pruefungen()]
    pruefe("D1 mindestens 62 Prüfungen, alle mit eindeutigem Namen", (len(namen) >= 62, len(namen) == len(set(namen))), (True, True))
    wahr("D1b alle aufrufbar", all(callable(f) for f in b._alle_pruefungen()))
    bekannt = set(namen) | {"zugang_weg", "offene_punkte"}
    leise, laut = set(b.AMPEL_DAUERPOSTEN), set(b.AMPEL_IMMER_VOLL)
    pruefe("D2 keine Prüfung steht in beiden Mengen", sorted(leise & laut), [])
    pruefe("D2b JEDE Prüfung ist eingeordnet (neue Prüfung → in AMPEL_DAUERPOSTEN oder AMPEL_IMMER_VOLL eintragen, mit Begründung)",
           sorted(bekannt - leise - laut), [])
    pruefe("D2c keine Karteileiche (Name ohne Prüfung) in den Mengen", sorted((leise | laut) - bekannt), [])
    pruefe("D3 Pflichtliste (Bestellungen, Zahlungen, Disputes, Lieferbarkeit, Sicherheit, Ampel) ist geschützt", sorted(set(PFLICHT_GESCHUETZT) - laut), [])
    pruefe("D3b …und steht nicht zusätzlich als Dauerposten", sorted(set(PFLICHT_GESCHUETZT) & leise), [])
    pruefe("D3c Posten, deren einziges Signal eine Zahl ist, sind geschützt (Prüfer-Mangel 3)", sorted(set(PFLICHT_ZAHL_IST_SIGNAL) - laut), [])
    pruefe("D3d …und stehen nicht als Dauerposten", sorted(set(PFLICHT_ZAHL_IST_SIGNAL) & leise), [])
    wahr("D4 der Aufseher-Lauf bleibt wirksam: mindestens 35 Dauerposten dürfen leise werden", len(leise) >= 35, f"({len(leise)})")


@gruppe
def e_aufrufer_erkennung():
    if not os.path.isdir("/proc/self"):
        print("E übersprungen: kein /proc auf diesem System (die Erkennung fällt dort auf die Delta-Ausgabe zurück)")
        return
    ordner = os.path.join(TMP, "prozesse")
    os.makedirs(ordner, exist_ok=True)
    kinder = []
    try:
        for name in ("handy_bot.py", "anderes.py", "handy_bot.py.alt"):
            pf = os.path.join(ordner, name)
            open(pf, "w").write("import time\ntime.sleep(25)\n")
            kinder.append((name, subprocess.Popen([sys.executable, pf, "--abholen"])))
        time.sleep(0.4)
        erg = {name: b._ampel_aufrufer_braucht_alles(ppid=p.pid) for name, p in kinder}
        pruefe("E1 Elternprozess handy_bot.py → ganze Liste", erg["handy_bot.py"], True)
        pruefe("E1b anderer Elternprozess → Delta", erg["anderes.py"], False)
        pruefe("E1c ähnlicher Name (handy_bot.py.alt) → Delta", erg["handy_bot.py.alt"], False)
        pruefe("E1d Prozess existiert nicht → Delta, kein Absturz", b._ampel_aufrufer_braucht_alles(ppid=2 ** 22 + 12345), False)
        pruefe("E1e der eigene Elternprozess (Test-Starter) ist nicht der Handy-Bot", b._ampel_aufrufer_braucht_alles(), False)
    finally:
        for _, p in kinder:
            p.kill()
            p.wait()


# ══ F. Kanal-Erkennung (reine Entscheidung) — Prüfer-Mangel 1 ═══════════════════════════════════════════════════════════════════════════════════════
@gruppe
def f_kanal_erkennung():
    k = b._ampel_kanal_aus
    bash_werkzeug = "/tmp/claude-0/projekt/sitzung/tasks/bkbbo9scs.output"        # so sieht die Standardausgabe des Bash-Werkzeugs der Sitzung aus (gemessen 08.12.)
    pruefe("F1 kein Ziel, keine Umgebung → Leser", k(None, {}), None)
    pruefe("F1b Bash-Werkzeug der Sitzung (eigene Datei je Aufruf) → Leser", k(bash_werkzeug, {}), None)
    pruefe("F1c Pipe, Terminal, /dev/null, Socket → Leser", [k(z, {}) for z in ("pipe:[3012352]", "/dev/pts/3", "/dev/null", "socket:[5551]", "anon_inode:[eventfd]")], [None] * 5)
    pruefe("F2 Hook-Log → «hook» (ohne Umgebungsvariable: so ruft autostart.sh)", k("/tmp/engine_keepalive_vom_hook.log", {}), "hook")
    pruefe("F2b Aufseher-Log mit OHNE_AUFSEHER=1 → «aufseher»", k("/tmp/engine_keepalive_vom_aufseher.log", {"OHNE_AUFSEHER": "1"}), "aufseher")
    pruefe("F2c das Log gewinnt gegen die Umgebung (OHNE_AUFSEHER=1 + Hook-Log → «hook»)", k("/tmp/engine_keepalive_vom_hook.log", {"OHNE_AUFSEHER": "1"}), "hook")
    pruefe("F2d es zählt der Dateiname, nicht der Ordner", k("/var/log/x/engine_keepalive_vom_server.log", {}), "server")
    pruefe("F3 weggeräumtes Log: «… (deleted)» zählt wie das Log",
           (k("/tmp/engine_keepalive_vom_hook.log (deleted)", {}), k("/tmp/engine_keepalive_vom_aufseher.log (deleted)", {})), ("hook", "aufseher"))
    pruefe("F4 OHNE_AUFSEHER=1 ohne Log (Standardausgabe unbekannt oder fremd) → «aufseher»", (k(None, {"OHNE_AUFSEHER": "1"}), k(bash_werkzeug, {"OHNE_AUFSEHER": "1"})),
           ("aufseher", "aufseher"))
    pruefe("F4b nur genau «1» zählt (nicht «0», leer, «true», «yes», « 1»)", [k(None, {"OHNE_AUFSEHER": w}) for w in ("0", "", "true", "yes", " 1")], [None] * 5)
    pruefe("F4c Umgebung ohne die Variable oder None → Leser", (k(None, {"ANDERES": "1"}), k(None, None)), (None, None))
    for z in ("/tmp/engine_keepalive_vom_hook.log.1", "/tmp/engine_keepalive_vom_hook.log.gz", "/tmp/xengine_keepalive_vom_hook.log", "/tmp/engine_keepalive_hook.log",
              "/tmp/engine_keepalive_vom_.log", "/tmp/engine_keepalive_vom_a b.log", "/tmp/engine_keepalive_vom_a.b.log", "/tmp/engine_keepalive_vom_" + "x" * 33 + ".log",
              "/tmp/fixer_keepalive.log", "/tmp/anderes.log", "/tmp/engine_keepalive_vom_hook.log/x.output", "/tmp/engine_keepalive_vom_hook.txt",
              "/tmp/ENGINE_KEEPALIVE_VOM_HOOK.LOG", "/tmp/engine_keepalive_vom_hook.log\n"):
        pruefe(f"F5 «…{z[-40:]}» ist kein Log-Kanal → Leser", k(z, {}), None)
    pruefe("F6 Kanalname bis 32 Zeichen, mit Unterstrich, Bindestrich und Ziffern", (k("/tmp/engine_keepalive_vom_" + "x" * 32 + ".log", {}), k("/tmp/engine_keepalive_vom_a-b_C1.log", {})),
           ("x" * 32, "a-b_C1"))
    pruefe("F7 kein Text als Ziel (None, Zahl, Bytes) → Leser, kein Absturz", [k(z, {}) for z in (None, 5, b"/tmp/engine_keepalive_vom_hook.log")], [None] * 3)
    # Der Kanal DIESES Prozesses: Standardausgabe + Umgebung
    alt_ziel, alt_env = b._ampel_stdout_ziel, os.environ.get("OHNE_AUFSEHER")
    try:
        b._ampel_stdout_ziel = lambda: "/tmp/engine_keepalive_vom_hook.log"
        os.environ.pop("OHNE_AUFSEHER", None)
        pruefe("F8 _ampel_kanal(): Hook-Log als Standardausgabe → «hook»", b._ampel_kanal(), "hook")
        b._ampel_stdout_ziel = lambda: bash_werkzeug
        os.environ["OHNE_AUFSEHER"] = "1"
        pruefe("F8b …OHNE_AUFSEHER=1 in der Umgebung → «aufseher»", b._ampel_kanal(), "aufseher")
        os.environ.pop("OHNE_AUFSEHER")
        pruefe("F8c …weder noch → Leser", b._ampel_kanal(), None)

        def kaputt():
            raise RuntimeError("Attrappe: /proc unlesbar")
        b._ampel_stdout_ziel = kaputt
        pruefe("F8d Fehler in der Erkennung → Leser, kein Absturz", b._ampel_kanal(), None)
    finally:
        b._ampel_stdout_ziel = alt_ziel
        if alt_env is None:
            os.environ.pop("OHNE_AUFSEHER", None)
        else:
            os.environ["OHNE_AUFSEHER"] = alt_env
    ziel = b._ampel_stdout_ziel()
    wahr("F9 die echte Erkennung der Standardausgabe liefert Text oder None, nie einen Fehler", ziel is None or isinstance(ziel, str), repr(ziel))


# ══ G. Zustandspfad je Kanal (rein) ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════
@gruppe
def g_zustandspfad():
    p = b._ampel_zustand_pfad
    pruefe("G1 Leser (None) → die Standarddatei, der leere Name ebenso", (p(None, "/x/_z.json"), p("", "/x/_z.json")), ("/x/_z.json", "/x/_z.json"))
    pruefe("G2 Log-Kanal → eigene Datei daneben", (p("hook", "/x/_z.json"), p("aufseher", "/x/_z.json")), ("/x/_z_hook.json", "/x/_z_aufseher.json"))
    pruefe("G3 Basis ohne Endung", p("hook", "/x/z"), "/x/z_hook")
    pruefe("G4 die echten Pfade im Betrieb (Leser unverändert, Kanäle daneben)", (p(None, ECHTER_STANDARD), p("hook", ECHTER_STANDARD), p("aufseher", ECHTER_STANDARD)),
           ("/tmp/_ampel_gesehen.json", "/tmp/_ampel_gesehen_hook.json", "/tmp/_ampel_gesehen_aufseher.json"))
    pruefe("G5 ohne Basis-Argument gilt die Modulkonstante (zur Laufzeit gelesen)", (p(None), p("hook")),
           (b.AMPEL_ZUSTAND_DATEI, os.path.splitext(b.AMPEL_ZUSTAND_DATEI)[0] + "_hook.json"))
    wahr("G6 jeder Kanal hat eine andere Datei", len({p(kn, "/x/_z.json") for kn in (None, "hook", "aufseher", "server")}) == 4)


# ══ H. Folge Leser / Aufseher / Hook mit ECHTEM main() (Kanal gemeldet) ═══════════════════════════════════════════════════════════════════════════
NEU_TEXT = "⚠️ LEERE-KOLLEKTIONEN: 3 leere Kollektionen im Onlineshop"
GEKIPPT_TEXT = "⚠️ SERVER-WÄCHTER: Hetzner-Wächter STILL seit 53.0 Tagen"


def folge_posten(n, neu=False, gekippt=False):
    """Die Attrappen-Posten des Laufs n: 14 wie im Lauf von 06:07 (nur Zahlen ändern sich); gekippt = ein Dauerposten wechselt den Wortlaut, neu = ein Posten mehr."""
    liste = [(x, GEKIPPT_TEXT if (gekippt and x == "server_waechter") else text_von(x, n)) for x in [LAUT] + LEISE]
    return liste + ([("koll_leer", NEU_TEXT)] if neu else [])


def erwartet_delta(n, neu, gekippt, bekannt):
    """Die Zeile, die ein Aufrufer mit eigenem, aktuellem Zustand sieht: der geschützte Posten, dazu das Neue/Gekippte voll, dazu die Zählzeile."""
    teile = [text_von(LAUT, n)] + ([GEKIPPT_TEXT] if gekippt else []) + ([NEU_TEXT] if neu else []) + [zaehlzeile(bekannt)]
    return "BRAUCHT DICH: " + " · ".join(teile)


@contextlib.contextmanager
def ohne_pfad_umgebung():
    """AMPEL_GESEHEN_DATEI weg (der Test-Start setzt sie auf eine Wegwerf-Datei): dann gilt der Weg des Betriebs — Kanal + Modulkonstante (im Test ein Wegwerf-Pfad)."""
    alt = os.environ.pop("AMPEL_GESEHEN_DATEI", None)
    try:
        yield
    finally:
        if alt is not None:
            os.environ["AMPEL_GESEHEN_DATEI"] = alt


@gruppe
def h_kanalfolge_in_prozess():
    """Leser 10:07 → Aufseher 10:20/10:40 → Hook 10:45 → Aufseher 11:00 mit NEUEM + GEKIPPTEM Posten → Leser 11:07 muss BEIDE voll sehen: die Nachstellung des
    Prüfer-Mangels 1 (mit gemeinsamem Zustand sah der Leser nur «+14 bekannte», 18,5 % der neuen Befunde erreichten ihn im ersten Lauf)."""
    basis = zustand_datei("h_basis")
    alt_konstante = b.AMPEL_ZUSTAND_DATEI
    b.AMPEL_ZUSTAND_DATEI = basis
    try:
        with ohne_pfad_umgebung():
            def ruf(n, kanal, neu=False, gekippt=False, uhr=0):
                return zeile(lauf([attrappe(x, t) for x, t in folge_posten(n, neu, gekippt)], T0 + uhr, None, kanal=kanal))
            pruefe("H1 Leser 10:07: erster Lauf, alles voll", ruf(0, None), voll_erwartet(0))
            pruefe("H1b Aufseher 10:20: eigener Zustand, also ebenfalls einmal alles voll", ruf(1, "aufseher", uhr=13 * 60), voll_erwartet(1))
            pruefe("H1c Aufseher 10:40: jetzt leise", ruf(2, "aufseher", uhr=33 * 60), erwartet_delta(2, False, False, 13))
            pruefe("H1d Hook 10:45: eigener Zustand, einmal alles voll", ruf(3, "hook", uhr=38 * 60), voll_erwartet(3))
            leser_zustand = open(basis, "rb").read()
            pruefe("H1e Aufseher 11:00: der neue und der gekippte Posten stehen voll im Log", ruf(4, "aufseher", True, True, uhr=53 * 60), erwartet_delta(4, True, True, 12))
            pruefe("H1f Aufseher und Hook haben die Zustandsdatei des Lesers nicht angerührt", open(basis, "rb").read() == leser_zustand, True)
            pruefe("H1g Leser 11:07 sieht den NEUEN und den GEKIPPTEN Posten VOLL (nicht «+14 bekannte»)", ruf(5, None, True, True, uhr=60 * 60), erwartet_delta(5, True, True, 12))
            pruefe("H1h Hook 11:27: sein eigener Zustand kannte beide noch nicht, auch er zeigt sie voll", ruf(6, "hook", True, True, uhr=80 * 60), erwartet_delta(6, True, True, 12))
            pruefe("H1i Leser 12:07: beide jetzt bekannt, nur der geschützte Posten + Zählzeile", ruf(7, None, True, True, uhr=120 * 60), erwartet_delta(7, False, False, 14))
            dateien = sorted(os.path.basename(f) for f in glob.glob(basis[:-5] + "*.json"))
            pruefe("H1j drei Zustandsdateien: Leser, Aufseher, Hook", dateien, ["h_basis.json", "h_basis_aufseher.json", "h_basis_hook.json"])
            LAUF[0] = 7                                       # ab hier arbeiten die Standard-Attrappen (text_von(x, LAUF[0])) mit der Laufnummer 7
            # --alle fasst im Log-Kanal keinen Zustand an
            b2 = zustand_datei("h_alle_basis")
            b.AMPEL_ZUSTAND_DATEI = b2
            la = zeile(lauf(standard_pruefungen(), T0, None, argv=["--alle"], kanal="hook"))
            pruefe("H2 --alle im Log-Kanal: alles voll und kein Zustand (auch keine Kanal-Datei)", (la, glob.glob(b2[:-5] + "*")), (voll_erwartet(7), []))
            # ausdrückliche Pfad-Vorgabe gewinnt gegen den Kanal
            b.AMPEL_ZUSTAND_DATEI = zustand_datei("h_vorgabe_basis")
            ep = zustand_datei("h_vorgabe_explizit")
            lauf(standard_pruefungen(), T0, ep, kanal="aufseher")
            pruefe("H3 Pfad-Parameter gewinnt gegen den Kanal", (os.path.exists(ep), os.path.exists(ep[:-5] + "_aufseher.json")), (True, False))
            os.environ["AMPEL_GESEHEN_DATEI"] = zustand_datei("h_vorgabe_env")
            try:
                lauf(standard_pruefungen(), T0, None, kanal="aufseher")
            finally:
                os.environ.pop("AMPEL_GESEHEN_DATEI")
            pruefe("H3b Umgebungsvariable AMPEL_GESEHEN_DATEI gewinnt gegen den Kanal",
                   (os.path.exists(zustand_datei("h_vorgabe_env")), os.path.exists(zustand_datei("h_vorgabe_env")[:-5] + "_aufseher.json"), glob.glob(b.AMPEL_ZUSTAND_DATEI[:-5] + "*")),
                   (True, False, []))
            # Fehler in der Kanal-Erkennung schweigen die Ampel nie (echte Erkennung, kaputtes /proc)
            b.AMPEL_ZUSTAND_DATEI = zustand_datei("h_fehler_basis")
            alt = (b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles, b._ampel_stdout_ziel)

            def kaputt():
                raise RuntimeError("Attrappe: /proc unlesbar")
            b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles, b._ampel_stdout_ziel = (lambda: None), (lambda: 0), (lambda ppid=None: False), kaputt
            puffer = io.StringIO()
            try:
                with contextlib.redirect_stdout(puffer):
                    b.main(argv=[], jetzt=T0, pruefungen=standard_pruefungen(), zustand_pfad=None)
            finally:
                b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles, b._ampel_stdout_ziel = alt
            pruefe("H4 kaputte Kanal-Erkennung: die Zeile kommt trotzdem (alles voll), der Zustand liegt in der Datei des Lesers",
                   (puffer.getvalue().rstrip("\n"), os.path.exists(b.AMPEL_ZUSTAND_DATEI)), (voll_erwartet(7), True))
    finally:
        b.AMPEL_ZUSTAND_DATEI = alt_konstante


# ══ I. Dieselbe Folge mit ECHTEN Kindprozessen: Standardausgabe wie im Betrieb in eine Datei, Umgebungsvariable wie im Betrieb ═══════════════════════
KIND_SKRIPT = r'''
import json, os, sys
modulordner, hilfsordner, basis, wurzel, jetzt, posten_datei = sys.argv[1:7]
sys.path.insert(0, hilfsordner)
sys.path.insert(0, modulordner)
os.environ.pop("AMPEL_GESEHEN_DATEI", None)
import betreiber_ampel as b
assert os.path.dirname(os.path.abspath(b.__file__)) == os.path.abspath(modulordner), (b.__file__, modulordner)
b.AMPEL_ZUSTAND_DATEI = basis                       # nie die echte /tmp/_ampel_gesehen.json
b.zugang_weg = lambda: None
b.offene_punkte = lambda: 0
echt = b._ampel_zustand_schreiben


def bewacht(pfad, *a, **k):
    if not os.path.abspath(pfad).startswith(os.path.abspath(wurzel) + os.sep):
        raise AssertionError("SCHUTZ: Schreibversuch ausserhalb der Testwurzel: " + str(pfad))
    return echt(pfad, *a, **k)


b._ampel_zustand_schreiben = bewacht


def attrappe(name, text):
    def f():
        return text
    f.__name__ = name
    return f


posten = json.load(open(posten_datei, encoding="utf-8"))
b.main(argv=[], jetzt=float(jetzt), pruefungen=[attrappe(n, t) for n, t in posten])
'''


@gruppe
def i_echte_aufrufer():
    if not os.path.isdir("/proc/self/fd"):
        print("I übersprungen: kein /proc auf diesem System (die Erkennung fällt dort auf den Leser zurück)")
        return
    wurzel = os.path.join(TMP, "echte_aufrufer")
    os.makedirs(os.path.join(wurzel, "tasks"), exist_ok=True)
    skript = os.path.join(wurzel, "kind.py")
    open(skript, "w", encoding="utf-8").write(KIND_SKRIPT)
    modulordner = MUT_DIR or HIER
    zaehler = [0]

    def kind(basis, ziel, jetzt, posten, umgebung=None, pipe=False):
        """Ein Aufruf als eigener Prozess. ziel = Datei, in die die Standardausgabe zeigt (angehängt, wie `>> log`); pipe=True = Standardausgabe ist eine Pipe."""
        zaehler[0] += 1
        pf = os.path.join(wurzel, f"posten_{zaehler[0]}.json")
        json.dump(posten, open(pf, "w", encoding="utf-8"), ensure_ascii=False)
        env = {k: v for k, v in os.environ.items() if k not in ("OHNE_AUFSEHER", "AMPEL_GESEHEN_DATEI", "AMPEL_MUT_DIR")}
        env["PYTHONIOENCODING"] = "utf-8"
        env.update(umgebung or {})
        kmd = [sys.executable, skript, modulordner, HIER, basis, TMP, str(jetzt), pf]
        if pipe:
            r = subprocess.run(kmd, capture_output=True, env=env, timeout=120)
            text = r.stdout.decode("utf-8")
        else:
            vor = os.path.getsize(ziel) if os.path.exists(ziel) else 0
            with open(ziel, "ab") as f:
                r = subprocess.run(kmd, stdout=f, stderr=subprocess.PIPE, env=env, timeout=120)
            text = open(ziel, "rb").read()[vor:].decode("utf-8")
        if r.returncode != 0:
            FEHLER.append(f"I Kindprozess scheiterte (Exit {r.returncode}): {r.stderr.decode('utf-8', 'replace').strip().splitlines()[-1:]}")
        return text.rstrip("\n")

    basis = os.path.join(wurzel, "_ampel_gesehen.json")
    log_aufseher = os.path.join(wurzel, "engine_keepalive_vom_aufseher.log")
    log_hook = os.path.join(wurzel, "engine_keepalive_vom_hook.log")
    leser_ziel = lambda i: os.path.join(wurzel, "tasks", f"b{i:03d}.output")             # wie das Bash-Werkzeug: eine eigene Datei je Aufruf
    aufseher_env = {"OHNE_AUFSEHER": "1"}
    pruefe("I1 Leser 10:07 (Standardausgabe = Task-Datei, keine Umgebungsvariable): alles voll", kind(basis, leser_ziel(0), T0, folge_posten(0)), voll_erwartet(0))
    pruefe("I1b Aufseher 10:20 (OHNE_AUFSEHER=1, >> Aufseher-Log): eigener Zustand, einmal alles voll",
           kind(basis, log_aufseher, T0 + 13 * 60, folge_posten(1), aufseher_env), voll_erwartet(1))
    pruefe("I1c Aufseher 10:40: leise", kind(basis, log_aufseher, T0 + 33 * 60, folge_posten(2), aufseher_env), erwartet_delta(2, False, False, 13))
    pruefe("I1d Hook 10:45 (>> Hook-Log, OHNE Umgebungsvariable): eigener Zustand, einmal alles voll", kind(basis, log_hook, T0 + 38 * 60, folge_posten(3)), voll_erwartet(3))
    pruefe("I1e Aufseher 11:00: der neue und der gekippte Posten stehen voll im Log",
           kind(basis, log_aufseher, T0 + 53 * 60, folge_posten(4, True, True), aufseher_env), erwartet_delta(4, True, True, 12))
    pruefe("I1f Leser 11:07 sieht den NEUEN und den GEKIPPTEN Posten VOLL (die Nachstellung des Prüfer-Mangels 1, mit echten Prozessen)",
           kind(basis, leser_ziel(1), T0 + 60 * 60, folge_posten(5, True, True)), erwartet_delta(5, True, True, 12))
    pruefe("I1g drei Zustandsdateien: Leser, Aufseher, Hook", sorted(os.path.basename(f) for f in glob.glob(basis[:-5] + "*.json")),
           ["_ampel_gesehen.json", "_ampel_gesehen_aufseher.json", "_ampel_gesehen_hook.json"])
    # Umgebungsvariable allein (Standardausgabe unbekannt/fremd) → Kanal «aufseher»; Pipe als Standardausgabe → Leser
    basis2 = os.path.join(wurzel, "env_allein", "_ampel_gesehen.json")
    os.makedirs(os.path.dirname(basis2), exist_ok=True)
    kind(basis2, leser_ziel(2), T0, folge_posten(0), aufseher_env)
    pruefe("I2 OHNE_AUFSEHER=1 mit fremder Standardausgabe → Datei des Kanals «aufseher», die des Lesers bleibt unberührt",
           sorted(os.path.basename(f) for f in glob.glob(basis2[:-5] + "*.json")), ["_ampel_gesehen_aufseher.json"])
    basis3 = os.path.join(wurzel, "pipe", "_ampel_gesehen.json")
    os.makedirs(os.path.dirname(basis3), exist_ok=True)
    pruefe("I3 Leser mit Pipe als Standardausgabe (z. B. `… | tail`): alles voll", kind(basis3, None, T0, folge_posten(0), pipe=True), voll_erwartet(0))
    pruefe("I3b …Zustand liegt in der Datei des Lesers", sorted(os.path.basename(f) for f in glob.glob(basis3[:-5] + "*.json")), ["_ampel_gesehen.json"])


# ══ Ergebnis ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
if FEHLER:
    print("ROT:", *FEHLER, sep="\n  ")
    sys.exit(1)
print(f"OK test_ampel_delta: alle {ZAEHLER[0]} Prüfungen grün")
