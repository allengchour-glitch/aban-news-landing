#!/usr/bin/env python3
"""Schreibt automatisch EINE neue Vorlagen-Seite (vorlage-<slug>.html) für Kleinfirmen.

Themen kommen nur aus data/vorlagen-themen.json (keine erfundenen Themen). Claude schreibt nach festem
Aufbau als JSON; danach Prüfungen: Länge, keine Prozent-/Studienzahlen, keine Preise als Tatsache,
Brand-Voice-Linter --strict. Fällt eine Prüfung durch, wird nichts geschrieben (Exit 2).
Schalter: Datei data/vorlagen-PAUSE hält alles an. TROCKEN=1 schreibt nach AUSGABE statt ins Repo.
Env: ANTHROPIC_API_KEY, MODELL (Vorgabe claude-sonnet-5-5).
"""
import datetime as dt, html, json, os, re, subprocess, sys, tempfile, urllib.request

THEMEN = "data/vorlagen-themen.json"
MODELL = os.environ.get("MODELL", "claude-sonnet-5-5")
SPERRE = [
    (re.compile(r"\d+(?:[.,]\d+)?\s?%|\bProzent\b", re.I), "Prozentzahl"),
    (re.compile(r"\b(Studie|Umfrage|Statistik|laut einer|Forscher)\w*", re.I), "Studienbehauptung"),
    (re.compile(r"\b(garantiert|immer mehr Kunden|verdoppeln|Umsatz steigern)\b", re.I), "Versprechen"),
    (re.compile(r"(?:CHF|Fr\.)\s?\d", re.I), "konkreter Preis"),
    (re.compile(r"ß"), "ß statt ss"),
]
# Reihenfolge und Überschriften der Arten auf der Übersicht (vorlagen.html). Eine neue Art hier eintragen.
ARTEN = (
    ("offerte", "Offerten"),
    ("nachfassen", "Nachfass-Mails"),
    ("preis-einwand", "Antworten auf Preis-Einwände"),
    ("schlechte-bewertung", "Antworten auf schlechte Bewertungen"),
    ("gute-bewertung", "Dank für gute Bewertungen"),
    ("terminabsage", "Termine absagen oder verschieben"),
)


def verdeckt(regeln, seiten):
    """Regeln aus _redirects, die eine unserer Seiten unerreichbar machen (als «von -> nach»).
    Cloudflare Pages kürzt /x.html auf /x und wendet _redirects auch dann an, wenn es die Datei gibt.
    Gemessen 30.12.2026: «/vorlagen -> /vorlagen-set.html» verdeckte die Übersicht seit ihrem Start am 03.12."""
    treffer = []
    for zeile in regeln.splitlines():
        teile = zeile.split()
        # Andere Codes wendet Cloudflare nicht an («/* /404.html 404»: die Seiten antworten trotzdem mit 200).
        if len(teile) < 2 or (len(teile) > 2 and teile[2] not in ("200", "301", "302", "303", "307", "308")):
            continue
        muster = re.sub(r"\\\*", ".*", re.sub(r":[A-Za-z]\w*", "[^/]+", re.escape(teile[0])))
        if any(re.fullmatch(muster, adresse) for s in seiten for adresse in ("/" + s, "/" + s.removesuffix(".html"))):
            treffer.append(f"{teile[0]} -> {teile[1]}")
    return treffer


def naechstes_thema(themen, vorhanden):
    for t in themen:
        if f"vorlage-{t['slug']}.html" not in vorhanden:
            return t
    return None


def prompt(t):
    return f"""Schreibe eine hilfreiche Ratgeber-Seite auf Deutsch (Schweizer Schreibweise mit ss, Anrede «du») zum Thema:
«{t['titel']}» für einen {t['branche']} in der Schweiz.
Antworte NUR mit JSON in genau dieser Form:
{{"beschreibung": "1 Satz, max. 155 Zeichen, für die Suchmaschine",
 "einleitung": "2-3 Sätze: worum es geht und wann man diesen Text braucht",
 "checkliste": ["4-6 kurze Punkte, was in den Text gehört"],
 "mustertext": "der vollständige Mustertext an die Endkundin oder den Endkunden, DURCHGEHEND in der Sie-Form (Sie, Ihnen, Ihre), nie du/dein mit Platzhaltern in eckigen Klammern wie [Name], [Datum], [Betrag]; Zeilenumbrüche als \\n",
 "fehler": ["3-4 typische Fehler mit je einem Satz"],
 "tipp": "1-2 Sätze Praxistipp"}}
Regeln: Einleitung, Checkliste, Fehler und Tipp sprechen den Betrieb mit «du» an; der Mustertext spricht die Kundschaft mit «Sie» an. Keine erfundenen Zahlen, Prozente, Studien oder Statistiken. Keine konkreten Preise, nur [Betrag]. Keine Versprechen über Umsatz.
Sachlich, freundlich, konkret für die Branche. Der Mustertext soll direkt verwendbar sein."""


def claude(text, key, post=None):
    body = json.dumps({"model": MODELL, "max_tokens": 2500, "messages": [{"role": "user", "content": text}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST", headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    if post:
        return post(req)
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.loads(r.read())
    text, befund = text_aus(d)
    if befund:
        print(befund)
    return text


def text_aus(d):
    """Text der Antwort und, wenn er keinen JSON-Block trägt, eine Zeile Befund für das Protokoll.
    10.12.2026: zwei Versuche endeten mit «kein JSON», im Protokoll stand nichts über die Antwort selbst."""
    teile = d.get("content", []) if isinstance(d, dict) else []
    text = "".join(b.get("text", "") for b in teile if isinstance(b, dict) and b.get("type") == "text")
    if "{" in text and "}" in text:
        return text, ""
    arten = ",".join(str(b.get("type")) for b in teile if isinstance(b, dict)) or "keine"
    nutzung = d.get("usage", {}).get("output_tokens") if isinstance(d, dict) and isinstance(d.get("usage"), dict) else None
    kopf = " ".join(text.split())[:120]
    stop = d.get("stop_reason") if isinstance(d, dict) else None
    return text, f"Antwort ohne JSON: stop_reason={stop}, Blöcke={arten}, Ausgabe-Tokens={nutzung}, Länge={len(text)}, Anfang={kopf!r}"


def lesen(roh):
    m = re.search(r"\{.*\}", roh, re.S)
    if not m:
        raise ValueError("kein JSON")
    d = json.loads(m.group(0))
    for f, typ in (("beschreibung", str), ("einleitung", str), ("checkliste", list), ("mustertext", str), ("fehler", list), ("tipp", str)):
        if not isinstance(d.get(f), typ) or not d[f]:
            raise ValueError(f"Feld {f} fehlt")
    return d


def klartext(d):
    return "\n".join([d["einleitung"], *d["checkliste"], d["mustertext"], *d["fehler"], d["tipp"]])


def pruefen(d, linter=True):
    fehler = []
    text = klartext(d)
    worte = len(text.split())
    if not 250 <= worte <= 1200:
        fehler.append(f"Länge {worte} Wörter")
    if len(d["beschreibung"]) > 160:
        fehler.append("Beschreibung zu lang")
    if not (4 <= len(d["checkliste"]) <= 8 and 2 <= len(d["fehler"]) <= 6):
        fehler.append("Aufbau (Checkliste/Fehler) passt nicht")
    if re.search(r"\b(du|dich|dir|dein|deine|deinen|deinem|deiner)\b", d["mustertext"], re.I) and re.search(r"\b(Sie|Ihnen|Ihre?)\b", d["mustertext"]):
        fehler.append("Mustertext mischt du und Sie")
    if "[" not in d["mustertext"]:
        fehler.append("Mustertext ohne Platzhalter")
    for rx, name in SPERRE:
        if rx.search(text + d["beschreibung"]):
            fehler.append(name)
    if linter and not fehler:
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write("\n".join([d["einleitung"], *d["checkliste"], *d["fehler"], d["tipp"]]))  # Mustertext ist Kundenbrief (Sie), nicht prüfen
        r = subprocess.run([sys.executable, "tools/brand-voice-linter.py", "--strict", f.name], capture_output=True, text=True)
        os.unlink(f.name)
        if r.returncode != 0:
            fehler.append("Brand-Voice-Linter: " + " ".join(r.stdout.split())[:200])
    return fehler


def seite(t, d, heute):
    e = html.escape
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    url = f"https://abannews.com/vorlage-{t['slug']}.html"
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": t["titel"], "description": d["beschreibung"],
                     "inLanguage": "de-CH", "datePublished": heute, "dateModified": heute, "mainEntityOfPage": url,
                     "author": {"@type": "Organization", "name": "abannews"}, "publisher": {"@type": "Organization", "name": "abannews"}}, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="de-CH">
<head>
  <meta charset="UTF-8">
  <meta name="aban-nav" content="off">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{e(t['titel'])} | abannews</title>
  <meta name="description" content="{e(d['beschreibung'])}">
  <meta name="theme-color" content="#07080d">
  <meta name="robots" content="index,follow">
  <link rel="canonical" href="{url}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/css/ki-helfer.css">
  <script type="application/ld+json">{ld}</script>
</head>
<body class="kh" data-seite="vorlage">
  <header class="kh-top"><div class="kh-wrap">
    <a class="kh-logo" href="/ki-helfer.html"><b>K</b>KI-Helfer</a>
    <nav class="kh-nav" aria-label="Seitennavigation"><a class="kh-weg" href="/vorlagen.html">Alle Vorlagen</a><a class="kh-btn klein" href="/ki-helfer.html?utm_source=vorlage&amp;utm_campaign={e(t['slug'])}">Gratis testen</a></nav>
  </div></header>
  <main class="kh-wrap kh-prose kh-seite">
    <h1 class="kh-titel">{e(t['titel'])}</h1>
    <p class="kh-lead">{e(d['einleitung'])}</p>
    <h2>Das gehört hinein</h2>
    <ul>{li(d['checkliste'])}</ul>
    <h2>Mustertext zum Kopieren</h2>
    <div class="kh-ausgabe" id="mustertext">{e(d['mustertext'])}</div>
    <p class="kh-hinweis">Ersetze alle Werte in [eckigen Klammern] durch deine Angaben.</p>
    <h2>Typische Fehler</h2>
    <ul>{li(d['fehler'])}</ul>
    <h2>Tipp aus der Praxis</h2>
    <p>{e(d['tipp'])}</p>
    <div class="kh-karte kh-abstand">
      <h3>Lieber gleich einen fertigen Entwurf?</h3>
      <p>Der KI-Helfer schreibt diesen Text für deinen Betrieb, mit deinen Preisen und in deinem Ton. Du prüfst und sendest selbst. 14 Tage gratis testen.</p>
      <p class="kh-abstand-klein"><a class="kh-btn" href="/ki-helfer.html?utm_source=vorlage&amp;utm_campaign={e(t['slug'])}#demo">KI-Helfer ausprobieren</a></p>
    </div>
    <p class="kh-hinweis kh-abstand">Stand: {heute}. Dieser Text ist eine Vorlage und keine Rechtsberatung.</p>
  </main>
  <footer class="kh-fuss"><div class="kh-wrap"><span>Vorlagen für Kleinfirmen · abannews.com</span><span><a href="/vorlagen.html">Alle Vorlagen</a> · <a href="/ki-helfer.html">KI-Helfer</a> · <a href="/impressum.html">Impressum</a></span></div></footer>
</body>
</html>
"""


def uebersicht(themen, vorhanden):
    """Übersicht der vorhandenen Seiten, nach Art gruppiert. Sie nennt nur Arten, von denen es schon eine Seite gibt."""
    e = html.escape
    da = [t for t in themen if f"vorlage-{t['slug']}.html" in vorhanden]
    gruppen = [(name, [t for t in da if t.get("art") == art]) for art, name in ARTEN]
    gruppen.append(("Weitere Mustertexte", [t for t in da if t.get("art") not in dict(ARTEN)]))
    gruppen = [(name, ts) for name, ts in gruppen if ts]
    namen = [name for name, _ in gruppen]
    arten = " und ".join([", ".join(namen[:-1]), namen[-1]] if len(namen) > 1 else namen)
    listen = "\n    ".join(f"<h2>{e(name)}</h2>\n    <ul>" + "".join(
        f'<li><a href="/vorlage-{e(t["slug"])}.html">{e(t["titel"])}</a></li>' for t in ts) + "</ul>" for name, ts in gruppen)
    return f"""<!DOCTYPE html>
<html lang="de-CH">
<head>
  <meta charset="UTF-8">
  <meta name="aban-nav" content="off">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>Offerte-Vorlagen und Mustertexte für Kleinfirmen | abannews</title>
  <meta name="description" content="Kostenlose Offerte-Vorlagen und Mustertexte für Schweizer Kleinfirmen: nach Branche, mit Checkliste und typischen Fehlern, zum Kopieren und Anpassen.">
  <meta name="theme-color" content="#07080d">
  <link rel="canonical" href="https://abannews.com/vorlagen.html">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/css/ki-helfer.css">
</head>
<body class="kh" data-seite="vorlagen">
  <header class="kh-top"><div class="kh-wrap"><a class="kh-logo" href="/ki-helfer.html"><b>K</b>KI-Helfer</a><nav class="kh-nav" aria-label="Seitennavigation"><a class="kh-btn klein" href="/ki-helfer.html?utm_source=vorlagen">Gratis testen</a></nav></div></header>
  <main class="kh-wrap kh-prose kh-seite">
    <h1 class="kh-titel">Offerte-Vorlagen und Mustertexte für Kleinfirmen</h1>
    <p class="kh-lead">Kostenlos zum Kopieren und Anpassen, geschrieben für Schweizer Betriebe. Zurzeit hier: {e(arten)}.</p>
    {listen}
    <div class="kh-karte kh-abstand">
      <h3>Lieber viele Vorlagen auf einmal?</h3>
      <p>Das Klartext-Vorlagen-Set ist kostenpflichtig und enthält 26 Vorlagen für Kunden, Akquise, Termine und Rechnungen als PDF, auf Deutsch und Englisch.</p>
      <p class="kh-abstand-klein"><a class="kh-btn sek" href="/vorlagen-set.html">Vorlagen-Set ansehen</a></p>
    </div>
  </main>
  <footer class="kh-fuss"><div class="kh-wrap"><span>Vorlagen für Kleinfirmen · abannews.com</span><span><a href="/ki-helfer.html">KI-Helfer</a> · <a href="/impressum.html">Impressum</a></span></div></footer>
</body>
</html>
"""


def veroeffentlichungsdaten(verzeichnis="."):
    """Daten (datePublished) der vorhandenen Vorlagen-Seiten vorlage-*.html. Unlesbare Seiten zählen nicht."""
    out = []
    for name in os.listdir(verzeichnis):
        if not (name.startswith("vorlage-") and name.endswith(".html")):
            continue
        try:
            m = re.search(r'"datePublished":\s*"(\d{4}-\d{2}-\d{2})"', open(os.path.join(verzeichnis, name), encoding="utf-8").read())
            if m:
                out.append(dt.date.fromisoformat(m.group(1)))
        except (OSError, ValueError):
            continue
    return out


def abstand_ok(daten, heute, min_tage=3, max_woche=2):
    """Takt unabhängig vom Wochentag des täglichen Laufs: mindestens min_tage seit dem letzten Artikel
    und höchstens max_woche Artikel in den letzten 7 Tagen. Spätere Daten als heute werden ignoriert."""
    d = [x for x in daten if x <= heute]
    if d and (heute - max(d)).days < min_tage:
        return False
    return sum(1 for x in d if (heute - x).days < 7) < max_woche


def rueckmeldung(fehler):
    """Zusatz für den nächsten Versuch: was die Prüfung am letzten Entwurf bemängelt hat (14.12.2026: zwei Versuche
    mit demselben Prompt scheiterten beide am Linter, «Sie» ausserhalb des Mustertexts)."""
    if not fehler:
        return ""
    return ("\n\nDein letzter Entwurf wurde abgelehnt: " + "; ".join(str(f) for f in fehler)[:600]
            + ". Behebe genau das. «Sie» steht nur im Mustertext, alle anderen Felder sprechen den Betrieb mit «du» an.")


def main():
    if os.path.exists("data/vorlagen-PAUSE") and os.environ.get("TROCKEN") != "1":
        print("Pausiert (data/vorlagen-PAUSE).")
        return 0
    min_tage = int(os.environ.get("MIN_ABSTAND_TAGE", "3") or 0)
    if min_tage > 0 and os.environ.get("TROCKEN") != "1" and not abstand_ok(veroeffentlichungsdaten(), dt.date.today(), min_tage):
        print(f"Noch zu früh für den nächsten Artikel (mindestens {min_tage} Tage Abstand, höchstens 2 in 7 Tagen). Nichts zu tun.")
        return 0
    themen = json.load(open(THEMEN, encoding="utf-8"))
    vorhanden = set(os.listdir("."))
    t = naechstes_thema(themen, vorhanden)
    if not t:
        print("Alle Themen erledigt.")
        return 0
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        print("ANTHROPIC_API_KEY fehlt")
        return 1
    print("Thema:", t["titel"])
    fehler = ["kein Versuch"]
    for versuch in (1, 2, 3):
        try:
            d = lesen(claude(prompt(t) + (rueckmeldung(fehler) if versuch > 1 else ""), key))
            fehler = pruefen(d)
        except Exception as ex:
            fehler = [f"{type(ex).__name__}: {ex}"]
        print(f"Versuch {versuch}:", fehler or "ok")
        if not fehler:
            break
    if fehler:
        print("NICHT veröffentlicht:", "; ".join(fehler))
        return 2
    heute = dt.date.today().isoformat()
    ziel = os.environ.get("AUSGABE", ".") if os.environ.get("TROCKEN") == "1" else "."
    os.makedirs(ziel, exist_ok=True)
    datei = f"vorlage-{t['slug']}.html"
    open(os.path.join(ziel, datei), "w", encoding="utf-8").write(seite(t, d, heute))
    open(os.path.join(ziel, "vorlagen.html"), "w", encoding="utf-8").write(uebersicht(themen, vorhanden | {datei}))
    print("geschrieben:", datei)
    print("---\n" + klartext(d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
