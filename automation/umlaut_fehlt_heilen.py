#!/usr/bin/env python3
"""umlaut_fehlt_heilen.py — «fur, uber, verfugbar, Grossen S–XL» in Produkttexten zurück zu ü/ö/ä (28.12.2026).

BEFUND (GEMESSEN, Export 27.12. 21:10): 264 von 67'262 aktiven Produkten tragen Wörter, denen der Umlaut ganz FEHLT («fur» 141×, «tragst» 32×, «uber» 24×,
«verfugbar» 20×) — auch Importe vom Dezember («glanzende Lackoberflache», «Lange Armel»). `umschrift_heilen.py` heilt die andere Klasse («fuer», «ueber»).

REGEL in data/umlaut_fehlt_regel.json (dieselbe für die Importe: lib/umlaut_fehlt.mjs): «sicher» ersetzt immer, «weit» nur neben einem sicheren Treffer im
selben Produkt, «muster» = feste Wendungen («verschiedenen Grossen», «Das kompaktes Design»). Nur TEXTKNOTEN: Adressen («/blogs/…-fur-frauen») bleiben, «Faux Fur» auch.
Zusätzlich werden zerlegte Umlaute (u + U+0308) zu einem Zeichen zusammengesetzt (Suche findet «für» sonst nicht).
    python3 automation/umlaut_fehlt_heilen.py --selbsttest
    python3 automation/umlaut_fehlt_heilen.py                 # Trockenlauf über den Export
    SCHARF=1 CAP=400 python3 automation/umlaut_fehlt_heilen.py
    python3 automation/umlaut_fehlt_heilen.py --zurueck       # alter Stand aus dropship/_umlaut_fehlt_vorher.jsonl (nur bei unverändertem Text)
"""
import fcntl
import json
import os
import re
import sys
import time
import unicodedata

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
EXPORT = os.environ.get("EXPORT", "/tmp/versprechen_export.jsonl")
LEDGER = os.path.join(REPO, "dropship", "_umlaut_fehlt.tsv")
VORHER = os.path.join(REPO, "dropship", "_umlaut_fehlt_vorher.jsonl")
CAP = int(os.environ.get("CAP", "300"))
SCHARF = os.environ.get("SCHARF") == "1"

REGEL = json.load(open(os.path.join(HIER, "data", "umlaut_fehlt_regel.json"), encoding="utf-8"))
SICHER, WEIT = REGEL["sicher"], REGEL["weit"]
WORT = re.compile(r"(?<![A-Za-zÄÖÜäöüß0-9/@#_.])[A-Za-zÄÖÜäöüß]{3,}(?![A-Za-zÄÖÜäöüß0-9@_]|\.[a-z])")
FUR_NACH = re.compile(r"(?:^|[^A-Za-z])(?:" + REGEL["fur_nicht_nach"] + r")[\s-]+$", re.I)
FUR_VOR = re.compile(r"^[\s-]+(?:" + REGEL["fur_nicht_vor"] + r")(?![a-zäöü])", re.I)
MUSTER = [(re.compile(m), re.sub(r"\{(\d)\}", r"\\\1", e)) for m, e in REGEL["muster"]]
STAEMME = [(re.compile(m), re.sub(r"\{(\d)\}", r"\\\1", e)) for m, e in REGEL["staemme"]]
TAG = re.compile(r"(<[^>]*>)")
FELDER = ("titel", "text", "seo_titel", "seo_text")


def _ersatz(wort, s, a, b, weit):
    """→ Ersatzwort oder None."""
    if wort in SICHER:
        if wort.lower() == "fur" and (FUR_NACH.search(s[max(0, a - 24):a]) or FUR_VOR.search(s[b:b + 20])):
            return None
        return SICHER[wort]
    if not weit:
        return None
    if wort in WEIT:
        return WEIT[wort]
    neu = wort
    for rx, ers in STAEMME:                       # Zusammensetzungen: «Lackoberflache», «Lesegerate»
        neu = rx.sub(ers, neu)
    return neu if neu != wort else None


def knoten_treffer(s):
    return [m.group(0) for m in WORT.finditer(s) if m.group(0) in SICHER and _ersatz(m.group(0), s, m.start(), m.end(), False)]


def knoten_heilen(s, weit):
    aus, ende, liste = [], 0, []
    for m in WORT.finditer(s):
        e = _ersatz(m.group(0), s, m.start(), m.end(), weit)
        if e:
            aus += [s[ende:m.start()], e]
            ende = m.end()
            liste.append(f"{m.group(0)}→{e}")
    s = "".join(aus) + s[ende:]
    for rx, ers in MUSTER:
        neu = rx.sub(ers, s)
        if neu != s:
            liste.append(rx.pattern[:24])
            s = neu
    return s, liste


def _teile(h):
    return TAG.split(h or "")


def heilen(p):
    """p = {titel, text(html), seo_titel, seo_text} → (neu, Liste der Ersetzungen). Reine Funktion."""
    vor = {k: unicodedata.normalize("NFC", p.get(k) or "") for k in FELDER}
    liste = ["NFC"] if any(vor[k] != (p.get(k) or "") for k in FELDER) else []
    weit = any(knoten_treffer(t) for k in FELDER for t in _teile(vor[k]) if not t.startswith("<"))
    neu = {}
    for k in FELDER:
        st = []
        for t in _teile(vor[k]):
            if not t.startswith("<"):
                t, l = knoten_heilen(t, weit)
                liste += l
            st.append(t)
        neu[k] = "".join(st)
    return neu, liste


def selbsttest():
    f = lambda text="", titel="", st="", sd="": {"titel": titel, "text": text, "seo_titel": st, "seo_text": sd}
    F = [
        ("<p>Ideal fur jeden Tag, uber Nacht verfugbar.</p>", "<p>Ideal für jeden Tag, über Nacht verfügbar.</p>"),
        ('<a href="/blogs/ratgeber/geschenke-fur-frauen">Geschenke fur Frauen</a>', '<a href="/blogs/ratgeber/geschenke-fur-frauen">Geschenke für Frauen</a>'),
        ("<li>Kragen aus Faux Fur</li><li>fur collar</li>", "<li>Kragen aus Faux Fur</li><li>fur collar</li>"),
        ("<p>Kalte Handwäsche, das fordert deinen Hund. Beim Stossen und Rollen.</p>", "<p>Kalte Handwäsche, das fordert deinen Hund. Beim Stossen und Rollen.</p>"),
        ("<p>Die Schuhe besitzen eine glanzende Lackoberflache.</p>", "<p>Die Schuhe besitzen eine glänzende Lackoberfläche.</p>"),
        ("<p>Lackoberflache ohne zweiten Beleg.</p>", "<p>Lackoberflache ohne zweiten Beleg.</p>"),
        ("<p>Ein Zitat fur dein Habitat, massig Platz, Lesegerate, regelmassig geraten.</p>", "<p>Ein Zitat für dein Habitat, massig Platz, Lesegeräte, regelmässig geraten.</p>"),
        ("<p>Der Schlussel bleibt allein.</p>", "<p>Der Schlussel bleibt allein.</p>"),                       # «weit» ohne sicheren Treffer: unberührt
        ("<p>Der Schlussel passt fur dich.</p>", "<p>Der Schlüssel passt für dich.</p>"),                      # «weit» neben sicherem Treffer
        ("<p>In verschiedenen Grossen erhältlich, Farben und Grossen.</p>", "<p>In verschiedenen Grössen erhältlich, Farben und Grössen.</p>"),
        ("<li>Grossen: S, M, L</li><li>Erhältlich in den Grossen S bis XL</li>", "<li>Grössen: S, M, L</li><li>Erhältlich in den Grössen S bis XL</li>"),
        ("<p>Pakete ausliefern wie die Grossen: mit Paketbote. Für die Grossen und Kleinen.</p>", "<p>Pakete ausliefern wie die Grossen: mit Paketbote. Für die Grossen und Kleinen.</p>"),
        ("<p>Das kompaktes Design passt. Das kariertes Muster auch.</p>", "<p>Das kompakte Design passt. Das karierte Muster auch.</p>"),
        ("<p>Das alles Nötige ist dabei. Das dieses Set kann. Ein schönes Kleid.</p>", "<p>Das alles Nötige ist dabei. Das dieses Set kann. Ein schönes Kleid.</p>"),
        ("<li>Lange Länge</li>", "<li>Langer Schnitt</li>"),
        ("<p>Fu\u0308r dich</p>", "<p>Für dich</p>"),
        ("<p>Schau auf uber.com und @fur_shop vorbei.</p>", "<p>Schau auf uber.com und @fur_shop vorbei.</p>"),
    ]
    fehler = []
    for roh, soll in F:
        neu, _ = heilen(f(roh))
        if neu["text"] != soll:
            fehler.append(f"{roh!r} → {neu['text']!r}")
    n, _ = heilen(f("<p>Alles gut.</p>", "Gurtel fur Damen", "Gurtel fur Damen", "Der Knopf fur den Schlussel"))
    if n["titel"] != "Gürtel für Damen" or n["seo_text"] != "Der Knopf für den Schlüssel":
        fehler.append(f"Titel/Suchtext: {n}")
    n2, l2 = heilen(n)
    if n2 != n or l2:
        fehler.append(f"nicht idempotent: {l2}")
    # jede Zielform muss einen Umlaut tragen, sonst ist die Liste kaputt
    kaputt = [k for d in (SICHER, WEIT) for k, v in d.items() if not re.search("[äöüÄÖÜ]", v) or k == v or v.translate(str.maketrans("äöüÄÖÜ", "aouAOU")) != k]
    if kaputt or len(SICHER) < 250 or len(WEIT) < 1500:
        fehler.append(f"Liste: {len(SICHER)}/{len(WEIT)}, kaputt {kaputt[:5]}")
    print(f"umlaut_fehlt_heilen Selbsttest: {len(F) + 3 - len(fehler)}/{len(F) + 3}")
    for x in fehler:
        print("  FAIL", x)
    return not fehler


def felder(p):
    s = p.get("seo") or {}
    return {"titel": p.get("title") or "", "text": p.get("descriptionHtml") or "", "seo_titel": s.get("title") or "", "seo_text": s.get("description") or ""}


def kandidaten():
    out = []
    for l in open(EXPORT, encoding="utf-8"):
        try:
            p = json.loads(l)
        except ValueError:
            continue
        if not p.get("title") or "descriptionHtml" not in p:
            continue
        neu, liste = heilen(felder(p))
        if liste:
            out.append((p["id"], p["title"], liste))
    return out


M = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{title descriptionHtml seo{title description}} userErrors{message}}}"
Q = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status descriptionHtml seo{title description}}}}"


def schreiben(kl, pid, neu, alt):
    ein = {"id": pid}
    if neu["titel"] != alt["titel"]:
        ein["title"] = neu["titel"]
    if neu["text"] != alt["text"]:
        ein["descriptionHtml"] = neu["text"]
    seo = {}
    if neu["seo_titel"] != alt["seo_titel"]:
        seo["title"] = neu["seo_titel"]
    if neu["seo_text"] != alt["seo_text"]:
        seo["description"] = neu["seo_text"]
    if seo:
        ein["seo"] = seo
    if len(ein) == 1:
        return True, None
    pu = (kl.gql(M, {"p": ein}).get("productUpdate") or {})
    zur = felder(pu.get("product") or {})
    ok = not pu.get("userErrors") and zur["titel"] == neu["titel"] and re.sub(r"\s+", " ", zur["text"]) == re.sub(r"\s+", " ", neu["text"])
    return ok, pu.get("userErrors") or (None if ok else "Rücklesen weicht ab")


def sperre():
    lock = open("/tmp/lock_produkttext.lock", "w")
    for _ in range(40):
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return lock
        except OSError:
            time.sleep(3)
    return None


def zurueck():
    import kollektion_leer as kl
    letzte = {}
    for l in open(VORHER, encoding="utf-8"):
        z = json.loads(l)
        letzte.setdefault(z["id"], z)
    lock = sperre()
    if not lock:
        print("PAUSE: Text-Sperre belegt")
        return 1
    n = 0
    for pid, z in letzte.items():
        p = kl.gql(Q, {"i": [pid]})["nodes"][0]
        if p and felder(p) == z["nachher"]:
            ok, f = schreiben(kl, pid, z["vorher"], z["nachher"])
            n += ok
            if f:
                print(pid, f)
    print(f"FERTIG: {n} von {len(letzte)} zurück")
    return 0


def main():
    import kollektion_leer as kl
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 4 * 86400:
        print(f"PAUSE: Export {EXPORT} fehlt oder ist älter als 4 Tage (versprechen_wache baut ihn täglich)", flush=True)
        return 0
    k = kandidaten()
    print(f"{len(k)} Kandidaten im Export · CAP {CAP} · {'SCHARF' if SCHARF else 'Trockenlauf'}", flush=True)
    if not SCHARF:
        for pid, t, l in k:
            print(f"  {pid.split('/')[-1]} {t[:44]} · {', '.join(l)[:200]}")
        return 0
    geaendert = fehler = 0
    ids = [x[0] for x in k[:CAP]]
    for a in range(0, len(ids), 20):                       # kurze Sperre je 20 Produkte (Lehre 27.12.: nie über den ganzen Lauf halten)
        lock = sperre()
        if not lock:
            print("PAUSE: Text-Sperre belegt — nächster Lauf", flush=True)
            break
        try:
            for p in kl.gql(Q, {"i": ids[a:a + 20]})["nodes"]:
                if not p or p["status"] != "ACTIVE":
                    continue
                alt = felder(p)
                neu, liste = heilen(alt)
                if not liste or neu == alt:
                    continue
                with open(VORHER, "a", encoding="utf-8") as v:
                    v.write(json.dumps({"id": p["id"], "vorher": alt, "nachher": neu}, ensure_ascii=False) + "\n")
                ok, f = schreiben(kl, p["id"], neu, alt)
                if ok:
                    geaendert += 1
                    with open(LEDGER, "a", encoding="utf-8") as led:
                        led.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{p['id'].split('/')[-1]}\t{', '.join(liste)[:160]}\n")
                else:
                    fehler += 1
                    print(f"  ⚠️ {p['id']}: {f}", flush=True)
        finally:
            lock.close()
    print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: {geaendert} Produkte berichtigt, {fehler} Fehler", flush=True)
    return 1 if fehler else 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--selbsttest":
            sys.exit(0 if selbsttest() else 1)
        if sys.argv[1] == "--zurueck":
            sys.exit(zurueck())
        print(f"unbekannter Schalter {sys.argv[1]!r} — Abbruch (kein Lauf)")
        sys.exit(2)
    sys.exit(main())
