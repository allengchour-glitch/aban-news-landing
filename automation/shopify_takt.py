"""shopify_takt.py — EIN gemeinsamer Eimer fuer ALLE Shopify-Admin-GraphQL-Verbraucher (13.12.2026).

ANLASS: Am 13.12. brachen >= 9 Laeufe an THROTTLED ab (u. a. cj_ausgelistet_sichtbar 143x «Throttled» im Log, website_hygiene
31x im Schritt kollektion_prompttext, der Printful-Sync). Fuer CJ gibt es cj_takt (eine Uhr fuer alle), fuer Shopify nur die
Eimer-Etikette (eimer_etikette.py): jeder Schreiber liest NACH seiner Antwort den throttleStatus und wartet, wenn der Eimer unter
dem Boden liegt. Das ist hoeflich, aber blind: zehn Prozesse sehen denselben vollen Eimer, starten gleichzeitig und leeren ihn
zusammen (Lehre 22.09. «die Schranke begrenzt, wie viele STARTEN, nicht wie viel ein Laufender TRINKT»).

Dieses Modul baut auf der Etikette auf und ergaenzt das, was ihr fehlt — eine GEMEINSAME Buchfuehrung:
  * Zustandsdatei /tmp/shopify_takt.json: zuletzt GEMESSENER Eimer (currentlyAvailable, maximumAvailable, restoreRate, Zeit)
    plus die Reservierungen aller Prozesse seither. Geschaetzter Stand jetzt = min(max, verfuegbar + rate * vergangene Zeit).
  * reservieren(kosten): unter flock (/tmp/shopify_takt.lock) den Stand schaetzen, die Kosten abziehen und zurueckgeben, wie
    lange der Aufrufer warten muss, bis nach Abzug noch BODEN Punkte uebrig bleiben. Der Abzug geschieht SOFORT — der naechste
    Prozess sieht ihn und reiht sich dahinter ein (wie die reservierten Startzeiten in cj_takt).
  * melden(antwort): nach jeder Antwort ersetzt der echte throttleStatus die Schaetzung (Wahrheit schlaegt Buchhaltung).
    THROTTLED ohne Kostenangabe -> Eimer gilt als leer.
  * Vorrang fuer den Bestellpfad: Skripte in VORRANG (oder SHOPIFY_VORRANG=1) reservieren mit Boden 0 und frischen
    /tmp/shopify_vorrang auf; solange diese Datei juenger als VORRANG_FRISCH_S ist, halten alle anderen einen hoeheren Boden
    (VORRANG_BODEN) frei. Niemand wartet laenger als DECKEL Sekunden je Aufruf (Bremse, nie Sperre).
  * Die Etikette (eimer_etikette.nachlauf) bleibt unangetastet; wer beides nutzt, verliert nichts.

Python-Nutzung:  import shopify_takt as st ; st.takt(query) ; d = <Antwort-JSON> ; st.melden(d, query)
Node-Nutzung:    shopify_takt.mjs (ruft diese Datei als CLI auf, damit es EINE Buchfuehrung und EINE flock-Sperre gibt)
CLI:             python3 shopify_takt.py --reservieren <kosten|-> [--vorrang]   -> druckt Wartesekunden
                 python3 shopify_takt.py --melden [--abfrage-hash H] < antwort.json
                 python3 shopify_takt.py --warten [ZIEL]   (blockiert, bis der geschaetzte Eimer >= ZIEL liegt, hoechstens WARTEN_MAX_S)
                 python3 shopify_takt.py --stand
Umgebung: SHOPIFY_TAKT_DIR (Standard /tmp), SHOPIFY_TAKT_BODEN (600 = EIMER_BODEN), SHOPIFY_TAKT_VORRANG_BODEN (1200),
          SHOPIFY_TAKT_DECKEL (30 s), SHOPIFY_TAKT_KOSTEN (50, Annahme bei unbekannter Abfrage), SHOPIFY_VORRANG=1, SHOPIFY_TAKT_AUS=1.
"""
import fcntl, hashlib, json, os, sys, time

DIR = os.environ.get("SHOPIFY_TAKT_DIR", "/tmp")
SPERRE = os.path.join(DIR, "shopify_takt.lock")
ZUSTAND = os.path.join(DIR, "shopify_takt.json")
VORRANG_DATEI = os.path.join(DIR, "shopify_vorrang")
BODEN = float(os.environ.get("SHOPIFY_TAKT_BODEN", os.environ.get("EIMER_BODEN", "600")))
VORRANG_BODEN = float(os.environ.get("SHOPIFY_TAKT_VORRANG_BODEN", "1200"))
VORRANG_FRISCH_S = float(os.environ.get("SHOPIFY_TAKT_VORRANG_FRISCH_S", "120"))
DECKEL = float(os.environ.get("SHOPIFY_TAKT_DECKEL", "30"))
KOSTEN_STANDARD = float(os.environ.get("SHOPIFY_TAKT_KOSTEN", "50"))
WARTEN_MAX_S = float(os.environ.get("SHOPIFY_TAKT_WARTEN_MAX_S", "120"))
AUS = os.environ.get("SHOPIFY_TAKT_AUS") == "1"
# Bestellpfad zuerst (Kundinnen vor Hygiene) — dieselbe Idee wie IMMER_FREI in cj_takt.py.
VORRANG = ("cj_fulfill", "cj_order", "cj_zahlung", "bestell", "fortura_bestell", "versand_stillstand", "paket_waechter")
_TEST_PAUSE = float(os.environ.get("SHOPIFY_TAKT_TEST_PAUSE", "0"))   # nur Selbsttest: macht Wettlaeufe sichtbar
_bilanz = {"n": 0, "s": 0.0}


_SKRIPT = None   # CLI: --skript <name> (Node-Aufrufer gibt seinen eigenen Namen mit)


def _skript():
    return _SKRIPT or os.path.basename(sys.argv[0] or "?") or "?"


def ist_vorrang(vorrang=None):
    if vorrang is not None:
        return bool(vorrang)
    return os.environ.get("SHOPIFY_VORRANG") == "1" or any(_skript().startswith(v) for v in VORRANG)


def abfrage_hash(query):
    return hashlib.sha1((query or "").encode()).hexdigest()[:12] if query else ""


class _Gesperrt:
    def __enter__(self):
        os.makedirs(DIR, exist_ok=True)
        self.f = open(SPERRE, "a")
        fcntl.flock(self.f, fcntl.LOCK_EX)
        return self

    def __exit__(self, *a):
        try:
            fcntl.flock(self.f, fcntl.LOCK_UN)
        finally:
            self.f.close()


def _lesen():
    try:
        z = json.load(open(ZUSTAND))
        return z if isinstance(z, dict) else {}
    except Exception:
        return {}


def _schreiben(z):
    tmp = ZUSTAND + f".{os.getpid()}.tmp"
    with open(tmp, "w") as f:
        json.dump(z, f)
    os.replace(tmp, ZUSTAND)


def _schaetzen(z, jetzt):
    """Geschaetzter Eimer jetzt, oder None (nie gemessen -> keine Annahme, kein Warten)."""
    try:
        avail, mx, rate, t = float(z["avail"]), float(z["max"]), float(z["rate"]), float(z["t"])
    except (KeyError, TypeError, ValueError):
        return None
    return min(mx, avail + rate * max(0.0, jetzt - t))


def _vorrang_frisch(jetzt):
    try:
        return jetzt - os.stat(VORRANG_DATEI).st_mtime <= VORRANG_FRISCH_S
    except FileNotFoundError:
        return False


def reservieren(kosten=None, vorrang=None, query=None):
    """Bucht `kosten` Punkte im gemeinsamen Eimer und gibt die Wartezeit (s) zurueck, ohne zu schlafen."""
    if AUS:
        return 0.0
    vr = ist_vorrang(vorrang)
    jetzt = time.time()
    if vr:
        try:
            os.makedirs(DIR, exist_ok=True)
            with open(VORRANG_DATEI, "w") as f:
                f.write(_skript())
        except Exception:
            pass
    with _Gesperrt():
        z = _lesen()
        if kosten is None:
            kosten = float((z.get("kosten") or {}).get(abfrage_hash(query), KOSTEN_STANDARD))
        est = _schaetzen(z, jetzt)
        if _TEST_PAUSE:
            time.sleep(_TEST_PAUSE)
        if est is None:          # nie gemessen: nicht raten, nur buchen sobald die erste Antwort kommt
            return 0.0
        rate = float(z.get("rate") or 0)
        boden = 0.0 if vr else (VORRANG_BODEN if _vorrang_frisch(jetzt) else BODEN)
        boden = min(boden, float(z.get("max") or boden) * 0.9)   # kleiner Eimer: Boden nie ueber 90 % des Maximums
        fehlt = kosten + boden - est
        warte = 0.0 if fehlt <= 0 else (min(DECKEL, fehlt / rate) if rate > 0 else DECKEL)
        z["avail"], z["t"] = est - kosten, jetzt
        z["reserviert"] = int(z.get("reserviert") or 0) + 1
        _schreiben(z)
    return warte


def takt(query=None, kosten=None, vorrang=None):
    """Reservieren und die noetige Zeit schlafen. Gibt die Wartezeit zurueck."""
    w = reservieren(kosten, vorrang, query)
    if w > 0:
        _bilanz["n"] += 1; _bilanz["s"] += w
        time.sleep(w)
    return w


def melden(d, query=None, abfrage_h=None):
    """Echten throttleStatus aus einer GraphQL-Antwort uebernehmen. Gibt die Wartezeit zurueck, die ein THROTTLED-Aufrufer
    vor dem naechsten Versuch einhalten sollte (0 bei normaler Antwort)."""
    if AUS or not isinstance(d, dict):
        return 0.0
    cost = (d.get("extensions") or {}).get("cost") or {}
    ts = cost.get("throttleStatus") or {}
    gedrosselt = any("THROTTL" in json.dumps(e) for e in (d.get("errors") or []))
    jetzt = time.time()
    with _Gesperrt():
        z = _lesen()
        try:
            z["avail"], z["max"], z["rate"] = float(ts["currentlyAvailable"]), float(ts["maximumAvailable"]), float(ts["restoreRate"])
            z["t"] = jetzt
        except (KeyError, TypeError, ValueError):
            if gedrosselt:       # Koeder 13.12.: THROTTLED ohne extensions.cost -> Eimer gilt als leer
                z["avail"], z["t"] = 0.0, jetzt
                z.setdefault("max", 2000.0); z.setdefault("rate", 100.0)
        h = abfrage_h or abfrage_hash(query)
        try:
            req = float(cost.get("requestedQueryCost"))
            if h:
                k = z.get("kosten") or {}
                k[h] = req
                if len(k) > 200:
                    k = dict(list(k.items())[-200:])
                z["kosten"] = k
        except (TypeError, ValueError):
            req = KOSTEN_STANDARD
        if gedrosselt:
            z["gedrosselt"] = int(z.get("gedrosselt") or 0) + 1
        _schreiben(z)
    if not gedrosselt:
        return 0.0
    rate = float(z.get("rate") or 100.0)
    fehlt = req + BODEN - float(z.get("avail") or 0)
    return min(DECKEL, max(1.0, fehlt / rate)) if rate > 0 else DECKEL


def warten(ziel=None, max_s=None):
    """Blockiert, bis der geschaetzte Eimer >= ziel liegt (fuer Shell-Laeufer vor einem Schritt). Gibt gewartete s zurueck."""
    ziel = float(os.environ.get("EIMER_ZIEL", "1000")) if ziel is None else float(ziel)
    max_s = WARTEN_MAX_S if max_s is None else max_s
    start = time.time()
    while time.time() - start < max_s:
        with _Gesperrt():
            z = _lesen()
            est = _schaetzen(z, time.time())
            rate = float(z.get("rate") or 0)
        if est is None or est >= ziel or rate <= 0:
            break
        time.sleep(min(max_s - (time.time() - start), (ziel - est) / rate + 0.1, 30))
    return time.time() - start


def stand():
    z = _lesen(); est = _schaetzen(z, time.time())
    return {"geschaetzt": None if est is None else round(est, 1), "max": z.get("max"), "rate": z.get("rate"),
            "reserviert": z.get("reserviert", 0), "gedrosselt": z.get("gedrosselt", 0), "vorrang_frisch": _vorrang_frisch(time.time())}


def bilanz():
    return f"Shopify-Takt: {_bilanz['n']}x gewartet, {_bilanz['s']:.0f} s gesamt"


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--skript" in a:
        _SKRIPT = a[a.index("--skript") + 1]
    if a[:1] == ["--reservieren"]:
        k = None if len(a) < 2 or a[1] == "-" else float(a[1])
        h = a[a.index("--abfrage-hash") + 1] if "--abfrage-hash" in a else None
        vr = True if "--vorrang" in a else None
        if k is None and h:
            with _Gesperrt():
                k = float((_lesen().get("kosten") or {}).get(h, KOSTEN_STANDARD))
        print(f"{reservieren(k, vr):.3f}")
    elif a[:1] == ["--melden"]:
        h = a[a.index("--abfrage-hash") + 1] if "--abfrage-hash" in a else None
        try:
            d = json.load(sys.stdin)
        except Exception:
            d = {}
        print(f"{melden(d, abfrage_h=h):.3f}")
    elif a[:1] == ["--warten"]:
        print(f"Shopify-Takt: {warten(float(a[1]) if len(a) > 1 else None):.0f} s gewartet · {json.dumps(stand())}")
    else:
        print(json.dumps(stand()))
