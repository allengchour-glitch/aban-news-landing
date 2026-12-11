#!/usr/bin/env python3
"""Wächter für den KI-Helfer: prüft live, nur lesend, ob alles funktioniert. Telegram nur bei Fehlern.

Prüfungen: Angebotsseite (200, Bezahlknöpfe), CSS/JS-Version im HTML = ausgelieferte Datei,
Bezahllinks (stripe.json, buy.stripe.com antwortet), Demo-Funktion (ungültige Anfrage = 400),
Profil ohne Schlüssel = 401. Mit ECHT=1 zusätzlich eine echte Demo-Anfrage (kostet einen KI-Aufruf).
Bestätigung nur mit HTTP200, ok=true und nichtleerem Antworttext; 429 bleibt unbestätigt.
Zustand (Fehlerzähler) in ZUSTAND (Datei); gemeldet wird beim 1. Fehler, dann alle 8 Läufe, und bei Erholung.
Env: BASIS (Vorgabe https://abannews.com), TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, TROCKEN=1, ZUSTAND.
"""
import hashlib, json, os, re, sys, time, urllib.error, urllib.request

BASIS = os.environ.get("BASIS", "https://abannews.com").rstrip("/")
UA = {"User-Agent": "abannews-waechter/1.0"}


def holen(url, methode="GET", daten=None, timeout=25):
    h = dict(UA)
    if daten is not None:
        h["content-type"] = "application/json"
    req = urllib.request.Request(url, data=daten, method=methode, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read() or b""


def pruefen(holen=holen, echt=False):
    fehler = []
    cb = str(int(time.time()))
    s, b = holen(f"{BASIS}/ki-helfer?cb={cb}")
    html = b.decode("utf-8", "replace")
    if s != 200:
        fehler.append(f"Angebotsseite HTTP {s}")
    else:
        if 'data-plan="starter"' not in html or 'data-plan="pro"' not in html:
            fehler.append("Bezahlknöpfe fehlen auf der Angebotsseite")
        for pfad, ver in re.findall(r'["\'](/(?:css|js)/ki-helfer[a-z-]*\.(?:css|js))\?v=([0-9a-f]{12})["\']', html):
            s2, inhalt = holen(f"{BASIS}{pfad}?v={ver}")
            if s2 != 200:
                fehler.append(f"{pfad} HTTP {s2}")
            elif hashlib.sha256(inhalt).hexdigest()[:12] != ver:
                fehler.append(f"{pfad}: Version {ver} passt nicht zum Inhalt (Cache?)")
    s, b = holen(f"{BASIS}/data/ki-helfer-stripe.json?cb={cb}")
    try:
        st = json.loads(b) if s == 200 else {}
    except ValueError:
        st = {}
    for plan in ("starter", "pro"):
        link = (st.get(plan) or {}).get("link", "")
        if not link.startswith("https://buy.stripe.com/"):
            fehler.append(f"Bezahllink {plan} fehlt")
            continue
        s3, _ = holen(link)
        if s3 != 200:
            fehler.append(f"Bezahllink {plan} HTTP {s3}")
    s, _ = holen(f"{BASIS}/api/helfer-demo", "POST", b'{"aufgabe":"keine","text":"Wachter-Probe ohne Inhalt"}')
    if s != 400:
        fehler.append(f"Demo-Funktion antwortet {s} statt 400")
    s, _ = holen(f"{BASIS}/api/helfer-profil")
    if s != 401:
        fehler.append(f"Profil ohne Schlüssel antwortet {s} statt 401")
    if echt:
        s, b = holen(f"{BASIS}/api/helfer-demo", "POST", json.dumps({"aufgabe": "mail", "text": "Haben Sie am Samstag offen?", "branche": "maler"}).encode(), timeout=40)
        try:
            antwort = json.loads(b) if s == 200 else None
            text = antwort.get("text") if isinstance(antwort, dict) else None
            ok = isinstance(antwort, dict) and antwort.get("ok") is True and isinstance(text, str) and bool(text.strip())
        except ValueError:
            ok = False
        if s == 429:
            fehler.append("Echte Demo-Anfrage gedrosselt (HTTP 429); Antworttext nicht geprüft")
        elif not ok:
            fehler.append(f"Echte Demo-Anfrage ohne bestätigten Antworttext (HTTP {s})")
    return fehler


def melden(text):
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if os.environ.get("TROCKEN") == "1" or not (tok and chat):
        print("(nicht gesendet)", text)
        return
    body = json.dumps({"chat_id": chat, "text": text}).encode()
    urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{tok}/sendMessage", data=body, headers={"content-type": "application/json"}), timeout=20).read()


def entscheiden(fehler, vorher):
    """Gibt (neuer Zähler, Meldung oder None) zurück."""
    if not fehler:
        return 0, ("KI-Helfer wieder in Ordnung." if vorher > 0 else None)
    n = vorher + 1
    if n == 1 or n % 8 == 0:
        return n, "KI-Helfer-Wächter: Fehler gefunden\n- " + "\n- ".join(fehler) + (f"\n(seit {n} Läufen)" if n > 1 else "")
    return n, None


def main():
    pfad = os.environ.get("ZUSTAND", ".waechter-zustand")
    try:
        vorher = int(open(pfad).read().strip() or 0)
    except (OSError, ValueError):
        vorher = 0
    fehler = pruefen(echt=os.environ.get("ECHT") == "1")
    n, meldung = entscheiden(fehler, vorher)
    open(pfad, "w").write(str(n))
    print("Fehler:", fehler or "keine")
    if meldung:
        melden(meldung)
    return 0


if __name__ == "__main__":
    sys.exit(main())
