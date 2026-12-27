#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""termine_lauf.py — Termine, die nicht an der Sitzung hängen (27.12.2026).

ANLASS: Der Weihnachts-Rückbau war am 25.12.2026 fällig und geschah erst am 27.12. abends. Alle Einmal-Termine feuern in die
Hauptsitzung (persistent_session_id, dropship/ERINNERUNGEN-SICHERUNG.tsv); steht sie still (Token-Limit, Neustart), sind sie
verloren, und niemand meldet es. Der Aufseher läuft weiter. Darum: Was ein fertiger Befehl ist, führt der AUFSEHER aus; was Urteil
braucht (Sitzung) oder eine Handlung (Betreiber), steht ab dem Tag in der Ampel, bis es quittiert oder gemessen erledigt ist.

Abgrenzung: saison_wache.py rechnet Anlässe und meldet Aufbau/Rückbau; tools/erinnerungen_vergleich.py prüft, ob die Erinnerungen der
Plattform noch da sind. Hier stehen nur Termine mit Datum aus automation/termine.json, jeder mit Fundstelle.

  python3 automation/termine_lauf.py --zeile       # Ampel, EINE Zeile «TERMINE: …» (liest nur Dateien, ⚠️ nur wenn jemand etwas tun muss)
  python3 automation/termine_lauf.py --lauf        # Aufseher: fällige Befehle ausführen, fällige Prüfungen messen
  python3 automation/termine_lauf.py --trocken     # wie --lauf, führt aber nichts aus und schreibt nichts
  python3 automation/termine_lauf.py --liste       # alle Termine mit Stand
  python3 automation/termine_lauf.py --erledigt <id> "<Beleg>"   # Sitzung quittiert (Beleg Pflicht)
  python3 automation/termine_lauf.py --selbsttest
Kleine Prüfbefehle für termine.json (Exit 0 = erfüllt):
  … --pruefe-feld <datei.json> <a.b.c>      Feld ist gesetzt und nicht leer
  … --pruefe-text <datei> <regex>           Muster steht in der Datei
  … --pruefe-queue <liste.json>             queue_auffuellen.py hätte aus dieser Liste nichts mehr anzuhängen

EINTRAG in termine.json: id · titel · ab / bis (UTC, «2027-01-02T00:30Z») · art «befehl» | «sitzung» | «betreiber» · befehl (Argumentliste,
nur bei «befehl») · umgebung · pruefen (Argumentliste; bei «befehl» Pflicht) · zeitlimit_s · hinweis · quelle (Pflicht).

SCHUTZ (je Punkt eine Gegenprobe in automation/termine_lauf_gegenprobe.py):
  S1 erledigt ist erledigt: nach gemessenem Erfolg läuft ein Befehl nie wieder.
  S2 vor dem Befehl misst «pruefen»; ist das Ziel schon erreicht (Sitzung war schneller, Lauf starb nach dem Schreiben) → erledigt ohne Befehl.
  S3 Exit 0 genügt nicht: erst «pruefen» danach macht ihn erledigt.
  S4 höchstens MAX_VERSUCHE mit ABSTAND; danach ⚠️ statt Dauerschleife.
  S5 ein abgebrochener Lauf (Neustart) kommt sofort wieder dran, aber höchstens MAX_ABBRUECHE-mal.
  S6 nach «bis» wird nie mehr ausgeführt, nur gemeldet.
  S7 ein Lauf zur Zeit; der laufende Befehl erbt die Sperre — stirbt nur dieser Lauf, startet kein zweiter daneben.
  S8 Zeitlimit beendet die ganze Prozessgruppe des Befehls.
  S9 Stand oder Liste unlesbar → nichts ausführen, ⚠️ unklar (nie von vorn anfangen).
  S10 kein Befehl, der zahlt, mailt, postet oder wirbt (VERBOTEN im Namen, VERBOTEN_INHALT im Quelltext des Skripts); nur Skripte aus diesem Repo.
Ausgaben der Befehle stehen nur im Log (/tmp/termine_lauf.log), nie im Stand: der Stand liegt im öffentlichen Repo.
"""
import datetime as dt
import fcntl
import json
import os
import re
import signal
import subprocess
import sys

REPO = os.environ.get("TERMINE_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTE = os.environ.get("TERMINE_LISTE") or os.path.join(REPO, "automation", "termine.json")
STAND = os.environ.get("TERMINE_STAND") or os.path.join(REPO, "dropship", "_termine_stand.json")
SPERRE = os.environ.get("TERMINE_SPERRE") or "/tmp/termine_lauf.lock"
MAX_VERSUCHE = 3
ABSTAND_MIN = 60          # zwischen zwei Versuchen desselben Befehls
MAX_ABBRUECHE = 6         # so oft darf ein Lauf mittendrin sterben (Container-Neustart), bevor die Ampel ruft
PRUEF_ABSTAND_MIN = 180   # Messung für Sitzung-/Betreiber-Termine (schont Shopify-Punkte)
ZEITLIMIT_S = 600
ZEITLIMIT_MAX_S = 1200    # der Aufseher gibt dem ganzen Lauf mehr Zeit als einem Befehl
PRUEF_LIMIT_S = 300
STILL_STUNDEN = 6         # fälliger Befehl so lange ohne Bewegung (nie versucht, hängt oder kein zweiter Versuch): dann läuft der Aufseher nicht
ARTEN = ("befehl", "sitzung", "betreiber")
PROGRAMME = {"python3": "python3", "node": "/opt/node22/bin/node"}
VERBOTEN = re.compile(r"zahlung|bezahl|\bpay|order_engine|bestell|mail|klaviyo|metricool|(?:^|[/_\-])ads?(?:[_\-./]|$)|werbung|kampagne|campaign|"
                      r"_post\b|_post\.|poster|autopost|reel_post|tiktok|push\.py|refund|erstatt|fulfill|telegram|autopilot|karussell|(?:^|[/_\-])(?:posts?|story|stories|comment|dm|fb|ig|meta)[_\-]", re.I)
# Prüfung 27.12.2026: der Name allein genügt nicht (cj_fulfill_engine.py zahlt, social_karussell.mjs postet, ein Dutzend Skripte sendet Nachrichten) → auch der Quelltext des Skripts wird gelesen.
VERBOTEN_INHALT = re.compile(r"payBalance|shopping/pay|createOrder|media_publish|graph\.facebook\.com|sendMessage|smtplib|/scheduler/posts|createScheduledPost|googleads\.googleapis|"
                             r"business-api\.tiktok|refundCreate|draftOrderInvoiceSend|gmail\.googleapis", re.I)
UTC = dt.timezone.utc


def zeit(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)


def text(z):
    return z.strftime("%Y-%m-%dT%H:%MZ")


def _argv_fehler(argv, name, befehl):
    if not isinstance(argv, list) or not argv or not all(isinstance(a, str) and a for a in argv):
        return f"{name} ist keine Argumentliste"
    if argv[0] not in PROGRAMME or len(argv) < 2:
        return f"{name}: Programm «{argv[0]}» nicht erlaubt (nur {', '.join(PROGRAMME)} + Skript)"
    p = os.path.normpath(argv[1])
    if os.path.isabs(argv[1]) or p.startswith("..") or p.split(os.sep)[0] not in ("automation", "tools", "dropship"):
        return f"{name}: Skript muss relativ unter automation/, tools/ oder dropship/ liegen"
    if not os.path.isfile(os.path.join(REPO, p)):
        return f"{name}: {argv[1]} fehlt"
    if befehl and VERBOTEN.search(" ".join(argv)):
        return f"{name}: gesperrte Klasse (Zahlung, Mail, Werbung, Posten)"
    if befehl:
        with open(os.path.join(REPO, p), encoding="utf-8", errors="replace") as f:
            tr = VERBOTEN_INHALT.search(f.read())
        if tr:
            return f"{name}: gesperrte Klasse im Quelltext («{tr.group(0)}»)"
    return None


def pruefe_eintrag(e):
    """Rein bis auf die Frage, ob das Skript existiert: Fehlertext oder None."""
    if not isinstance(e, dict) or not re.fullmatch(r"[a-z0-9][a-z0-9\-]{2,60}", str(e.get("id", ""))):
        return "id fehlt oder hat falsche Form"
    if e.get("art") not in ARTEN:
        return "art muss befehl, sitzung oder betreiber sein"
    for f in ("titel", "hinweis", "quelle"):
        if not str(e.get(f) or "").strip():
            return f"{f} fehlt"
    try:
        if zeit(e["ab"]) >= zeit(e["bis"]):
            return "ab liegt nicht vor bis"
    except (KeyError, ValueError, TypeError):
        return "ab/bis fehlt oder nicht «JJJJ-MM-TTThh:mmZ»"
    if e["art"] == "befehl":
        if not e.get("pruefen"):
            return "befehl ohne pruefen"
        f = _argv_fehler(e.get("befehl"), "befehl", True)
        if f:
            return f
    elif e.get("befehl"):
        return "befehl nur bei art «befehl»"
    if e.get("pruefen"):
        f = _argv_fehler(e["pruefen"], "pruefen", False)
        if f:
            return f
    if not isinstance(e.get("umgebung", {}), dict) or not all(isinstance(v, str) for v in e.get("umgebung", {}).values()):
        return "umgebung muss ein Objekt mit Text-Werten sein"
    z = e.get("zeitlimit_s", ZEITLIMIT_S)
    if type(z) is not int or not 1 <= z <= ZEITLIMIT_MAX_S:
        return f"zeitlimit_s ausserhalb 1–{ZEITLIMIT_MAX_S}"
    return None


def lade():
    """→ (gültige Einträge, Fehlertexte, Stand). Unlesbare Dateien werfen (S9)."""
    with open(LISTE, encoding="utf-8") as f:
        roh = json.load(f)["termine"]
    gut, fehler, ids = [], [], set()
    for e in roh:
        f = pruefe_eintrag(e)
        i = str(e.get("id", "?")) if isinstance(e, dict) else "?"
        if not f and i in ids:
            f = "id doppelt"
        ids.add(i)
        if f:
            fehler.append(f"{i}: {f}")
        else:
            gut.append(e)
    return gut, fehler, lade_stand()


def lade_stand():
    try:
        with open(STAND, encoding="utf-8") as f:
            s = json.load(f)
    except FileNotFoundError:
        return {}
    if not isinstance(s, dict) or not all(isinstance(v, dict) for v in s.values()):
        raise ValueError("Stand hat falsche Form")
    return s


def schreibe_stand(s):
    os.makedirs(os.path.dirname(STAND), exist_ok=True)
    tmp = f"{STAND}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, STAND)


def lage(e, s, jetzt):
    """Rein: was gilt für diesen Eintrag? erledigt · spaeter · verfallen · gescheitert · warten · dran."""
    if s.get("erledigt"):
        return "erledigt"
    if jetzt < zeit(e["ab"]):
        return "spaeter"
    if jetzt > zeit(e["bis"]):
        return "verfallen"
    if e["art"] == "befehl":
        if s.get("versuche", 0) >= MAX_VERSUCHE or s.get("abbrueche", 0) >= MAX_ABBRUECHE:
            return "gescheitert"
        if s.get("letzter") and not s.get("laeuft") and jetzt - zeit(s["letzter"]) < dt.timedelta(minutes=ABSTAND_MIN):
            return "warten"
        return "dran"
    if not e.get("pruefen"):
        return "warten"
    if s.get("gemessen") and jetzt - zeit(s["gemessen"]) < dt.timedelta(minutes=PRUEF_ABSTAND_MIN):
        return "warten"
    return "dran"


def ausfuehren(argv, umgebung, limit, erbe=()):
    """→ Exit-Code oder None (Zeitlimit/Startfehler). Eigene Prozessgruppe; `erbe` = Datei-Nummern, die der Befehl mitbekommt (Sperre, S7)."""
    env = {**os.environ, **(umgebung or {})}
    print(f"  $ {' '.join(argv)}", flush=True)
    try:
        p = subprocess.Popen([PROGRAMME[argv[0]]] + argv[1:], cwd=REPO, env=env, stdin=subprocess.DEVNULL, start_new_session=True, pass_fds=tuple(erbe))
    except OSError as x:
        print(f"  Startfehler: {type(x).__name__}")
        return None
    try:
        return p.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        p.wait()
        print(f"  Zeitlimit {limit} s — beendet")
        return None


def lauf(jetzt=None, trocken=False):
    fix = jetzt
    uhr = lambda: fix or dt.datetime.now(UTC)  # noqa: E731
    sperre = None
    if not trocken:
        sperre = open(SPERRE, "a")
        try:
            fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print("TERMINE-LAUF: ein Lauf ist noch dabei")
            return 0
    termine, fehler, stand = lade()
    for f in fehler:
        print("UNGÜLTIG", f)
    erbe = (sperre.fileno(),) if sperre else ()
    for e in termine:
        s = stand.get(e["id"], {})
        l = lage(e, s, uhr())
        if l != "dran":
            continue
        print(f"{text(uhr())} {e['id']} ({e['art']})", flush=True)
        if trocken:
            print("  würde", "messen: " + " ".join(e["pruefen"]) if e.get("pruefen") else "", "→ " + " ".join(e["befehl"]) if e.get("befehl") else "")
            continue

        def merke(**f):
            s.update(f)
            for k in [k for k, v in s.items() if v is None]:
                del s[k]
            # neu lesen: die Sitzung kann inzwischen einen anderen Termin quittiert haben
            frisch = lade_stand()
            if frisch.get(e["id"], {}).get("erledigt"):
                s.update({k: frisch[e["id"]][k] for k in ("erledigt", "beleg") if k in frisch[e["id"]]})
            frisch[e["id"]] = dict(s)
            schreibe_stand(frisch)
        if s.get("laeuft"):   # der letzte Lauf starb mittendrin (die Sperre ist frei, also lebt er nicht mehr)
            merke(laeuft=None, abbrueche=s.get("abbrueche", 0) + 1)
            print(f"  voriger Lauf abgebrochen ({s['abbrueche']}×) — wieder dran")
            if s["abbrueche"] >= MAX_ABBRUECHE:
                continue
        gemessen = e.get("pruefen") and ausfuehren(e["pruefen"], e.get("umgebung"), PRUEF_LIMIT_S, erbe) == 0
        if gemessen:
            merke(erledigt=text(uhr()), beleg="gemessen: Ziel erreicht, kein Befehl nötig")
            print("  schon erreicht — erledigt")
            continue
        if e["art"] != "befehl":
            merke(gemessen=text(uhr()))
            continue
        merke(laeuft=text(uhr()))
        rc = ausfuehren(e["befehl"], e.get("umgebung"), e.get("zeitlimit_s", ZEITLIMIT_S), erbe)
        danach = ausfuehren(e["pruefen"], e.get("umgebung"), PRUEF_LIMIT_S, erbe)
        if danach == 0:
            merke(laeuft=None, letzter=text(uhr()), versuche=s.get("versuche", 0) + 1, erledigt=text(uhr()), beleg=f"Aufseher: Exit {rc}, Messung danach erfüllt")
            print("  ERLEDIGT (gemessen)")
        else:
            merke(laeuft=None, letzter=text(uhr()), versuche=s.get("versuche", 0) + 1, exit=("Zeitlimit" if rc is None else rc), mess_exit=("Zeitlimit" if danach is None else danach))
            print(f"  nicht erreicht: Exit {rc}, Messung {danach} (Versuch {s['versuche']}/{MAX_VERSUCHE})")
    return 0


def zeile(jetzt=None):
    """Eine Zeile. ⚠️ genau dann, wenn jemand etwas tun muss."""
    jetzt = jetzt or dt.datetime.now(UTC)
    termine, fehler, stand = lade()
    tu, ruhig, naechste = [], [], []
    tag = lambda s: f"{zeit(s):%d.%m.}"  # noqa: E731
    for e in termine:
        s = stand.get(e["id"], {})
        l = lage(e, s, jetzt)
        if l == "erledigt":
            continue
        if l == "spaeter":
            naechste.append((e["ab"], e["id"], e["art"]))
        elif l == "verfallen":
            stand_text = f"{s.get('versuche', 0)}× versucht, Ziel nicht gemessen" if s.get("versuche") or s.get("laeuft") or s.get("abbrueche") else "nicht ausgeführt" if e["art"] == "befehl" else "nicht quittiert"
            tu.append((0, f"VERFALLEN {e['id']} (Frist {tag(e['bis'])}, {stand_text})"))
        elif e["art"] != "befehl":
            tu.append(({"betreiber": 1, "sitzung": 2}[e["art"]], f"{e['art'].capitalize()}: {e['titel']} (bis {tag(e['bis'])})"))
        elif l == "gescheitert":
            grund = f"{s.get('versuche', 0)}× versucht" if s.get("versuche", 0) >= MAX_VERSUCHE else f"{s.get('abbrueche')}× abgebrochen"
            tu.append((0, f"GESCHEITERT {e['id']} ({grund}, Exit {s.get('exit', '–')}) — Sitzung von Hand"))
        elif jetzt - max(zeit(x) for x in (e["ab"], s.get("laeuft"), s.get("letzter")) if x) > dt.timedelta(hours=STILL_STUNDEN):
            tu.append((0, f"{e['id']} seit {tag(e['ab'])} fällig, {'steht seit über ' + str(STILL_STUNDEN) + ' h' if s else 'nie versucht'} — Aufseher prüfen"))
        else:
            ruhig.append(f"{e['id']} läuft im Aufseher")
    if fehler:
        tu.append((0, f"{len(fehler)} ungültige Einträge ({fehler[0]})"))
    nx = min(naechste) if naechste else None
    anhang = f"nächster {tag(nx[0])} {nx[1]}" if nx else "kein weiterer Termin eingetragen"
    if tu:
        tu = [t for _, t in sorted(tu, key=lambda x: x[0])]
        return f"⚠️ TERMINE: {len(tu)} offen · " + " · ".join(tu[:4]) + (f" · +{len(tu) - 4}" if len(tu) > 4 else "") + " — `python3 automation/termine_lauf.py --liste`"
    return "TERMINE: " + (" · ".join(ruhig[:2]) if ruhig else "nichts fällig") + f" · {anhang}"


def liste(jetzt=None):
    jetzt = jetzt or dt.datetime.now(UTC)
    termine, fehler, stand = lade()
    for e in sorted(termine, key=lambda e: e["ab"]):
        s = stand.get(e["id"], {})
        print(f"{e['ab'][:10]} → {e['bis'][:10]}  {lage(e, s, jetzt):<11} {e['art']:<9} {e['id']}  {e['titel']}")
        print(f"      {e['hinweis']}  [{e['quelle']}]" + (f"  Beleg: {s['beleg']}" if s.get("beleg") else ""))
    for f in fehler:
        print("UNGÜLTIG", f)
    return 1 if fehler else 0


def erledigt(i, beleg):
    if not beleg.strip():
        print("Beleg fehlt (z. B. Journal-Abschnitt oder Messwert)")
        return 2
    termine, _, stand = lade()
    if i not in {e["id"] for e in termine}:
        print(f"unbekannte id «{i}»")
        return 2
    stand.setdefault(i, {}).update(erledigt=text(dt.datetime.now(UTC)), beleg=beleg.strip()[:300])
    stand[i].pop("laeuft", None)
    schreibe_stand(stand)
    print(f"{i}: erledigt — {beleg}")
    return 0


def pruefe_feld(datei, pfad):
    d = json.load(open(os.path.join(REPO, datei), encoding="utf-8"))
    for k in pfad.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return 0 if d else 1


def pruefe_queue(datei):
    sys.path.insert(0, os.path.join(REPO, "automation"))
    import queue_auffuellen as q
    d = json.load(open(os.path.join(REPO, datei), encoding="utf-8"))
    ok, _ = q.pruefen((d.get("liste") if isinstance(d, dict) else d) or [], q.verlauf())
    print(f"Queue: {len(ok)} Begriffe aus {datei} fehlen noch")
    return 1 if ok else 0


def main(a):
    if "--selbsttest" in a:
        return subprocess.call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "termine_lauf_gegenprobe.py"), os.path.abspath(__file__)])
    if a[:1] == ["--pruefe-feld"] and len(a) == 3:
        return pruefe_feld(a[1], a[2])
    if a[:1] == ["--pruefe-text"] and len(a) == 3:
        return 0 if re.search(a[2], open(os.path.join(REPO, a[1]), encoding="utf-8").read()) else 1
    if a[:1] == ["--pruefe-queue"] and len(a) == 2:
        return pruefe_queue(a[1])
    try:
        if a[:1] == ["--zeile"]:
            print(zeile())
            return 0
        if a[:1] in (["--lauf"], ["--trocken"]):
            return lauf(trocken=a[0] == "--trocken")
        if a[:1] == ["--liste"]:
            return liste()
        if a[:1] == ["--erledigt"] and len(a) == 3:
            return erledigt(a[1], a[2])
    except Exception as x:  # noqa: BLE001 — S9: Ausfall heisst «unklar» und führt nichts aus
        print(f"⚠️ TERMINE: unklar ({type(x).__name__}: {str(x)[:100]}) — nichts ausgeführt")
        return 0 if a[:1] == ["--zeile"] else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
