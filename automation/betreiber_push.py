#!/usr/bin/env python3
"""betreiber_push.py — sofortige Handy-Nachricht an den Betreiber über ntfy.sh (07.10.2026).

ANLASS (Betreiber 07.10. 16:15): «kannst du cj verbinden und bei bestellung sofort alles erledigen und mir den paylink
schicken». CJ ist verbunden, `cj_order_engine.py` legt jede bezahlte Shopify-Bestellung selbst bei CJ an — aber die
Meldung «liegt im CJ-Warenkorb, zu zahlen $X» stand nur im Log und in der stündlichen Ampel. Bezahlen kann nur der
Betreiber — seit 22.12.2026 zahlt cj_autozahlung.py innerhalb fester Grenzen selbst aus dem CJ-Guthaben, der Betreiber nur den Rest.

KANAL: ntfy.sh — gratis, ohne Konto; der Betreiber abonniert in der ntfy-App (iOS/Android) ein GEHEIMES Thema.
Das Thema steht NIE im Repo (öffentlich): Quelle der Reihe nach Env NTFY_TOPIC, /etc/luxe/secrets.env (NTFY_TOPIC=…),
/tmp/ntfy_topic. Kein Thema → kein Versand, Rückgabe False (Aufrufer laufen ungestört weiter).
Jede Meldung trägt einen Schlüssel; dropship/_betreiber_push.txt verhindert Doppel (z. B. «LX1023-angelegt»).

  python3 automation/betreiber_push.py --test            # schickt eine Probe-Nachricht
  python3 automation/betreiber_push.py --kanal           # zeigt, ob ein Thema gefunden wird (ohne es auszugeben)
Aus Python: from betreiber_push import senden; senden("LX1023-angelegt", "Titel", "Text", klick="https://…")
"""
import os, sys, time, urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(REPO, "dropship", "_betreiber_push.txt")
CJ_BESTELLUNGEN = "https://cjdropshipping.com/mine/dropshipping/orderList?orderType=5"   # Liste der Bestellungen, die auf Zahlung warten (Betreiber-Link 11.10.)


def thema():
    t = os.environ.get("NTFY_TOPIC", "").strip()
    if t:
        return t
    for p in ("/etc/luxe/secrets.env",):
        try:
            for l in open(p):
                if l.startswith("NTFY_TOPIC="):
                    return l.split("=", 1)[1].strip().strip('"')
        except OSError:
            pass
    try:
        return open("/tmp/ntfy_topic").read().strip()
    except OSError:
        return ""


def schon(schluessel):
    try:
        return any(l.split("\t")[0] == schluessel for l in open(LEDGER))
    except OSError:
        return False


def kein_push_grund(pfad_abs=None, pfad_real=None, umgebung=None, thema_wert=None):
    """Grund, warum dieser Aufruf NICHT an den Betreiber pushen darf — sonst '' (08.12.2026 13:26–13:31 UTC).
    ANLASS: Der Prozess-Test eines Bauers kopierte dieses Modul nach /tmp/fm_prozess_<zufall>/automation/ und rief die CLI
    als Kindprozess; die Kopie las /tmp/ntfy_topic und schickte je Lauf eine ECHTE Meldung — acht Mal «Fortura: Problem zu
    LX1060» in fünf Minuten (die Bestellung gibt es nicht; der Betreiber schickte Screenshots).
    REGEL: Nur der echte Repo-Baum darf an den echten Kanal. Jeder Baum UNTER /tmp (Kopie, Spiegelbaum, Testverzeichnis, auch
    per Symlink: ein Pfad genügt) und jeder Prozess mit LUXE_KEIN_PUSH=1 (Tests setzen es für ihre Kindprozesse) schickt nichts.
    AUSNAHME (nur für Kopien unter /tmp): gibt es KEIN Thema oder ein Test-Thema («TESTTHEMA-…»), kann nichts beim Betreiber
    ankommen — die Engine-Tests bauen solche Kopien mit festem Test-Thema und abgefangenem urlopen. Ein echtes Thema (Umgebung,
    /etc/luxe/secrets.env, /tmp/ntfy_topic) wird in einer Kopie nie benutzt."""
    u = os.environ if umgebung is None else umgebung
    if str(u.get("LUXE_KEIN_PUSH", "")).strip() not in ("", "0"):
        return "LUXE_KEIN_PUSH gesetzt"
    for p in (os.path.abspath(__file__) if pfad_abs is None else pfad_abs,
              os.path.realpath(__file__) if pfad_real is None else pfad_real):
        if str(p).startswith(("/tmp/", "/var/tmp/")):
            t = thema() if thema_wert is None else thema_wert
            if not t or str(t).startswith("TESTTHEMA-"):
                return ""
            return "Kopie unter /tmp"
    return ""


def senden(schluessel, titel, text, klick=None, prio="high", tags="moneybag"):
    """True = zugestellt (oder schon früher zugestellt); False = kein Kanal / Fehler / Testbaum."""
    grund = kein_push_grund()
    if grund:
        print(f"   (Push: {grund} — kein Versand an den echten Kanal)", flush=True)
        return False
    if schluessel and schon(schluessel):
        return True
    t = thema()
    if not t:
        print("   (Push: kein ntfy-Thema eingerichtet — Meldung nur im Log)", flush=True)
        return False
    h = {"Title": titel.encode("utf-8").decode("latin-1", "ignore"), "Priority": prio, "Tags": tags}
    if klick:
        h["Click"] = klick
        h["Actions"] = f"view, Öffnen, {klick}".encode("utf-8").decode("latin-1", "ignore")
    for v in range(3):
        try:
            req = urllib.request.Request(f"https://ntfy.sh/{t}", data=text.encode("utf-8"), headers=h, method="POST")
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status == 200:
                    if schluessel:
                        with open(LEDGER, "a", encoding="utf-8") as f:
                            f.write(f"{schluessel}\t{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\n")
                    return True
        except Exception as e:
            print(f"   (Push-Versuch {v + 1} gescheitert: {type(e).__name__})", flush=True)
            time.sleep(3 * (v + 1))
    return False


def selbsttest():
    """Selbsttest mit Gegenprobe (08.12.2026): Kopien unter /tmp und LUXE_KEIN_PUSH erreichen den echten Kanal NIE.
    A = reine Regel (Pfade, Schalter), B = Kopie als Kindprozess (urlopen darf nie laufen), C = Verdrahtung im echten Baum
    (nur wenn dieses Modul nicht unter /tmp liegt: genau ein Versand, Doppel verhindert, mit Schalter kein Versand)."""
    import subprocess, tempfile, shutil
    ergebnis = []

    def pruef(name, bed, info=""):
        ergebnis.append(bool(bed))
        print(("  OK   " if bed else "  FAIL ") + name + ("" if bed else f"  -> {info}"))

    echt = "/home/user/aban-news-landing/automation/betreiber_push.py"
    kopie = "/tmp/fm_prozess_x/automation/betreiber_push.py"
    echtes_thema = "echtes-geheimes-thema-nur-attrappe"
    g = lambda *a, **k: kein_push_grund(*a, thema_wert=k.pop("t", echtes_thema), **k)
    pruef("A1 echter Baum: kein Grund", g(echt, echt, {}) == "", g(echt, echt, {}))
    pruef("A2 /tmp-Kopie mit echtem Thema: gesperrt", g(kopie, kopie, {}) != "")
    pruef("A3 Symlink: Pfad unter /tmp genügt (realpath echt)", g("/tmp/x/automation/betreiber_push.py", echt, {}) != "")
    pruef("A4 Symlink umgekehrt: realpath unter /tmp genügt (Pfad echt)", g(echt, "/tmp/x/betreiber_push.py", {}) != "")
    pruef("A5 /var/tmp gesperrt", g("/var/tmp/x/betreiber_push.py", "/var/tmp/x/betreiber_push.py", {}) != "")
    pruef("A6 /tmpfoo ist KEIN /tmp-Baum", g("/tmpfoo/a/betreiber_push.py", "/tmpfoo/a/betreiber_push.py", {}) == "")
    pruef("A7 LUXE_KEIN_PUSH=1 sperrt auch den echten Baum", g(echt, echt, {"LUXE_KEIN_PUSH": "1"}) != "")
    pruef("A8 LUXE_KEIN_PUSH=0 oder leer sperrt nicht", g(echt, echt, {"LUXE_KEIN_PUSH": "0"}) == "" and g(echt, echt, {"LUXE_KEIN_PUSH": ""}) == "")
    pruef("A9 /tmp-Kopie mit Test-Thema (TESTTHEMA-…): erlaubt, es kann nichts ankommen", g(kopie, kopie, {}, t="TESTTHEMA-nie-echt") == "")
    pruef("A10 /tmp-Kopie ganz ohne Thema: erlaubt (nichts zu verhindern)", g(kopie, kopie, {}, t="") == "")
    pruef("A11 LUXE_KEIN_PUSH=1 schlägt das Test-Thema", g(kopie, kopie, {"LUXE_KEIN_PUSH": "1"}, t="TESTTHEMA-nie-echt") != "")
    pruef("A12 ein Thema, das nur ähnlich beginnt, gilt als echt", g(kopie, kopie, {}, t="testthema-klein") != "" and g(kopie, kopie, {}, t="XTESTTHEMA-nie") != "")

    # B: Kopie unter /tmp als Kindprozess — Thema vorhanden, urlopen darf NIE aufgerufen werden
    td = tempfile.mkdtemp(prefix="bp_selbsttest_")
    try:
        os.makedirs(os.path.join(td, "automation")); os.makedirs(os.path.join(td, "dropship"))
        shutil.copy(os.path.abspath(__file__), os.path.join(td, "automation", "betreiber_push.py"))
        code = ('import sys, urllib.request\nsys.path.insert(0, sys.argv[1] + "/automation")\nn = []\n'
                'def falsch(*a, **k):\n    n.append(1); raise RuntimeError("urlopen darf nie laufen")\n'
                'urllib.request.urlopen = falsch\nimport betreiber_push as bp\n'
                'r = bp.senden("selbsttest-schluessel", "T", "X")\nprint("ERGEBNIS", r, len(n))\n')
        env = dict(os.environ, NTFY_TOPIC="kein-echtes-thema-nur-selbsttest")
        env.pop("LUXE_KEIN_PUSH", None)
        r = subprocess.run([sys.executable, "-I", "-c", code, td], env=env, capture_output=True, text=True, timeout=60)
        pruef("B1 Kopie unter /tmp: senden() liefert False und ruft urlopen NIE auf", "ERGEBNIS False 0" in r.stdout, (r.stdout + r.stderr)[-300:])
        pruef("B2 Kopie unter /tmp: nichts ins Ledger geschrieben", not os.path.exists(os.path.join(td, "dropship", "_betreiber_push.txt")))
        env3 = dict(env, NTFY_TOPIC="TESTTHEMA-nie-echt-selbsttest")
        r3 = subprocess.run([sys.executable, "-I", "-c", code.replace('urllib.request.urlopen = falsch', 'urllib.request.urlopen = lambda *a, **k: (n.append(1), (_ for _ in ()).throw(OSError("abgefangen")))[1]'), td],
                            env=env3, capture_output=True, text=True, timeout=120)
        pruef("B3 Kopie unter /tmp mit TESTTHEMA: senden() erreicht den (abgefangenen) urlopen — die Ausnahme sperrt nur echte Themen", "ERGEBNIS False 3" in r3.stdout or "ERGEBNIS False 1" in r3.stdout or "ERGEBNIS False 2" in r3.stdout, (r3.stdout + r3.stderr)[-300:])
    finally:
        shutil.rmtree(td, ignore_errors=True)

    # C: Verdrahtung im echten Baum
    liegt_unter_tmp = kein_push_grund() == "Kopie unter /tmp"
    if liegt_unter_tmp:
        print("  --   C übersprungen: dieses Modul liegt selbst unter /tmp (Kopie)")
    else:
        import urllib.request
        alt_open, alt_ledger, alt_env = urllib.request.urlopen, globals()["LEDGER"], dict(os.environ)
        td2 = tempfile.mkdtemp(prefix="bp_selbsttest_")
        aufrufe = []

        class _Antwort:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *a): return False

        def _urlopen(req, timeout=0):
            aufrufe.append(req.full_url); return _Antwort()
        try:
            globals()["LEDGER"] = os.path.join(td2, "ledger.txt")
            urllib.request.urlopen = _urlopen
            os.environ["NTFY_TOPIC"] = "kein-echtes-thema-nur-selbsttest"
            os.environ.pop("LUXE_KEIN_PUSH", None)
            r1 = senden("selbsttest-c", "T", "X")
            r2 = senden("selbsttest-c", "T", "X")
            pruef("C1 echter Baum: genau EIN Versand, das Doppel wird vom Ledger verhindert", r1 is True and r2 is True and len(aufrufe) == 1, (r1, r2, aufrufe))
            os.environ["LUXE_KEIN_PUSH"] = "1"
            r3 = senden("selbsttest-c2", "T", "X")
            pruef("C2 echter Baum mit LUXE_KEIN_PUSH=1: kein Versand", r3 is False and len(aufrufe) == 1, (r3, aufrufe))
        finally:
            urllib.request.urlopen = alt_open
            globals()["LEDGER"] = alt_ledger
            os.environ.clear(); os.environ.update(alt_env)
            shutil.rmtree(td2, ignore_errors=True)
    n_ok = sum(ergebnis)
    print(f"Selbsttest {n_ok}/{len(ergebnis)}")
    return 0 if n_ok == len(ergebnis) else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--kanal" in sys.argv:
        print("ntfy-Thema gefunden" if thema() else "KEIN ntfy-Thema (NTFY_TOPIC / /etc/luxe/secrets.env / /tmp/ntfy_topic)")
    elif "--test" in sys.argv:
        ok = senden(None, "LuxeStyle: Testnachricht", "So sieht eine Bestell-Meldung aus. Tippen öffnet die CJ-Bestellungen.",
                    klick=CJ_BESTELLUNGEN, prio="default", tags="white_check_mark")
        print("zugestellt" if ok else "NICHT zugestellt")
    else:
        print(__doc__)
