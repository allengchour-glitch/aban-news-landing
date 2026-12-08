"""Gegenprobe für die DELTA-AUSGABE der Betreiber-Ampel (08.12.2026, Verbesserung C3b «ampel-delta»).

Regel (betreiber_ampel.py, Block «DELTA-AUSGABE»): ein unveränderter Dauerposten wird höchstens 1× je 24 h voll gedruckt, dazwischen zählt EINE Zählzeile
«+N bekannte Dauerposten (…--alle zeigt alles)» ihn mit; NEUE und GEKIPPTE Posten (Text ändert sich über die Ziffern hinaus) erscheinen sofort voll;
Bestellungen, Zahlungen, Disputes und Lieferbarkeit werden NIE unterdrückt; Zustandsdatei fehlt/kaputt → alles voll (fail-open); `--alle` zeigt alles.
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
         '        _ampel_zustand_schreiben(zustand_pfad or os.environ.get("AMPEL_GESEHEN_DATEI") or AMPEL_ZUSTAND_DATEI, '
         '{n: {"h": _ampel_hash(t), "t": 1.0} for n, t in posten}, 1.0)\n        return\n'),
        ("M15 Handy-Bot wird nicht erkannt", 'return any(os.path.basename(a.decode("utf-8", "ignore")) == "handy_bot.py" for a in f.read().split(b"\\0") if a)', "return False"),
        ("M16 kaputte Zustandsdatei lässt die Ampel abstürzen", "        return aus\n    except Exception:\n        return {}\n", "        return aus\n    except Exception:\n        raise\n"),
        ("M17 fremde Zustandsversion wird geglaubt", 'd.get("v") != 1 or ', ""),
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
        ("M38 Umgebungsvariable für den Zustandspfad wird ignoriert", 'pfad = zustand_pfad or os.environ.get("AMPEL_GESEHEN_DATEI") or AMPEL_ZUSTAND_DATEI',
         "pfad = zustand_pfad or AMPEL_ZUSTAND_DATEI"),
        ("M39 Zustand wird nicht atomar geschrieben", "            os.replace(tmp, pfad)\n",
         '            open(pfad, "w", encoding="utf-8").write(open(tmp, encoding="utf-8").read())\n'),
        ("M35 Zustand trägt den Klartext statt eines Hashes", "return hashlib.sha256(_ampel_norm(text).encode(\"utf-8\")).hexdigest()[:20]", "return _ampel_norm(text)"),
    ]
    env0 = {k: v for k, v in os.environ.items() if k != "AMPEL_MUT_DIR"}
    r0 = subprocess.run([sys.executable, os.path.join(HIER, "test_ampel_delta.py")], capture_output=True, text=True, timeout=180, env=env0)
    print(f"Grundlauf ohne Änderung: Exit {r0.returncode} {'(grün)' if r0.returncode == 0 else '— ABBRUCH, Test ist schon ohne Mutation rot:'}")
    if r0.returncode != 0:
        print(r0.stdout[-2000:], r0.stderr[-1000:])
        return 1
    schlecht = []
    for name, alt, neu in M:
        n = quelle.count(alt)
        if n != 1:
            print(f"  {name}: Mutationsstelle trifft {n}× statt 1× — Mutation ungültig")
            schlecht.append(name)
            continue
        mut = quelle.replace(alt, neu)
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


def pruefe(name, ist, soll):
    ZAEHLER[0] += 1
    if ist != soll:
        FEHLER.append(f"{name}: {ist!r} statt {soll!r}")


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


def lauf(pruefungen, jetzt, pfad, argv=(), handy=False, rest=0, zugang=None, ausgabe=None):
    """Ein Aufruf von main() mit Attrappen; gibt das Gedruckte zurück (eine Zeile, ohne Zeilenende)."""
    puffer = ausgabe if ausgabe is not None else io.StringIO()
    alt = (b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles)
    b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles = (lambda: zugang), (lambda: rest), (lambda ppid=None: handy)
    try:
        with contextlib.redirect_stdout(puffer):
            b.main(argv=list(argv), jetzt=jetzt, pruefungen=pruefungen, zustand_pfad=pfad)
    finally:
        b.zugang_weg, b.offene_punkte, b._ampel_aufrufer_braucht_alles = alt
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
    # GEKIPPT
    for nr, (alt_t, neu_t) in enumerate([("ℹ️ CLAUDE.md 69'181 Byte (Grenze ~70'000)", "⚠️ CLAUDE.md 69'181 Byte (Grenze ~70'000)"),
                                          ("UNTERKATEGORIEN: 5 grosse Hauptkategorie(n) (Uhren 31 %)", "UNTERKATEGORIEN: 5 grosse Hauptkategorie(n) (Uhren 31 %; Schmuck 20 %)"),
                                          ("Hetzner-Wächter STILL seit 53.0 Tagen", "Hetzner-Wächter läuft wieder")], 1):
        _, _, zk = b.ampel_delta([("claude_md_groesse", alt_t)], {}, T0)
        voll, bekannt, _ = b.ampel_delta([("claude_md_groesse", neu_t)], zk, T0 + H)
        pruefe(f"A6.{nr} gekippter Posten erscheint sofort voll", ([g for _, _, g in voll], bekannt), (["gekippt"], 0))
    _, _, zk = b.ampel_delta([("claude_md_groesse", "ℹ️ CLAUDE.md 69'181 Byte, 3 Zeilen")], {}, T0)
    voll, bekannt, _ = b.ampel_delta([("claude_md_groesse", "ℹ️ CLAUDE.md 69'872 Byte, 12 Zeilen")], zk, T0 + H)
    pruefe("A7 nur Ziffern/Dezimalzahlen/Uhrzeiten anders: leise", (len(voll), bekannt), (0, 1))
    pruefe("A7b Normalisierung", b._ampel_norm("69'181 Byte um 05:49 UTC am 08.12. seit 846.0 h"), "# Byte um # UTC am #. seit # h")
    wahr("A7c ℹ️ und ⚠️ sind verschieden", b._ampel_hash("ℹ️ X 1") != b._ampel_hash("⚠️ X 1"))
    wahr("A7d gleicher Text mit anderen Ziffern: gleicher Hash", b._ampel_hash("X 1 h") == b._ampel_hash("X 99 h"))
    wahr("A7e Leerraum (doppelt, Zeilenumbruch, am Rand) zählt nicht", b._ampel_hash("a  b\n c ") == b._ampel_hash("a b c"))
    wahr("A7f …aber ein anderes Wort schon", b._ampel_hash("a b c") != b._ampel_hash("a b d"))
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
        "kein JSON": "{kaputt", "leer": "", "Liste": "[]", "null": "null", "Zahl": "7", "fremde Version": json.dumps({"v": 2, "posten": {"a": gut}}),
        "ohne Version": json.dumps({"posten": {"a": gut}}), "posten ist Liste": json.dumps({"v": 1, "posten": []}),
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
    open(p, "w", encoding="utf-8").write('{"v":1,"posten":{"ok":{"h":"abc","t":1.5},"t_text":{"h":"abc","t":"abc"},"h_zahl":{"h":5,"t":1},"kein_dict":[1],'
                                         '"ohne_t":{"h":"x"},"nan":{"h":"x","t":NaN}}}')
    z = b._ampel_zustand_lesen(p)
    pruefe("B3 nur die brauchbaren Einträge bleiben (Müll fliegt einzeln raus, der Rest wird behalten)", sorted(z), ["nan", "ok"])
    pruefe("B3b Zeit als Zahl", z["ok"], {"h": "abc", "t": 1.5})
    # Schreiben
    p = os.path.join(TMP, "schreiben.json")
    pruefe("B4 schreiben", b._ampel_zustand_schreiben(p, {"a": gut}, T0), True)
    pruefe("B4b Roundtrip", b._ampel_zustand_lesen(p), {"a": gut})
    d = json.load(open(p, encoding="utf-8"))
    pruefe("B4c Version und Stand in der Datei", (d["v"], d["stand"]), (1, "2026-12-08T06:07:28Z"))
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
    # offene Punkte und Zugang weg: Zugang weg ist die Ampel selbst → immer voll; offene Punkte sind ein Dauerposten
    pz = zustand_datei("zugang")
    pr = [attrappe("bot_puls", "BOT STILL 1")]
    l1 = zeile(lauf(pr, T0, pz, rest=3, zugang="⛔ ZUGANG WEG: Shop-Token"))
    pruefe("C14 Zugang weg + offene Punkte + Prüfung: alles voll, Reihenfolge wie früher", l1,
           "BRAUCHT DICH: ⛔ ZUGANG WEG: Shop-Token · BOT STILL 1 · 3 Punkte in COWORK-AUFTRAEGE.md")
    l2 = zeile(lauf(pr, T0 + H, pz, rest=4, zugang="⛔ ZUGANG WEG: Shop-Token"))
    pruefe("C14b zweiter Lauf: Zugang weg bleibt voll, die beiden Dauerposten sind leise (Ziffer 3 → 4 ändert nichts)", l2,
           "BRAUCHT DICH: ⛔ ZUGANG WEG: Shop-Token · " + zaehlzeile(2))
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


# ══ Ergebnis ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
if FEHLER:
    print("ROT:", *FEHLER, sep="\n  ")
    sys.exit(1)
print(f"OK test_ampel_delta: alle {ZAEHLER[0]} Prüfungen grün")
