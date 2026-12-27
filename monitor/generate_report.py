#!/usr/bin/env python3
"""Baut Monatsberichte für den KI-Sichtbarkeits-Monitor.

--beispiel läuft offline. Für private Berichte --datenordner ausserhalb
des Repositorys verwenden. --stripe pruefen gleicht nur die Zuordnung ab.
--stripe berichte kann danach kostenpflichtige Modellanfragen auslösen.
--stripe uebergabe prüft einen vorhandenen Monatsbericht ohne Modellanfrage.
Der Generator versendet keine Berichte.
"""
import argparse
import hashlib
import json
import os
import re
import tempfile
from contextlib import contextmanager
from datetime import date
from pathlib import Path
import live_check
import stripe_abgleich

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "ausgabe"
ABOS = ROOT / "abos.json"
VERLAUF = ROOT / "verlauf.json"
MODELL = "claude-haiku-4-5-20251001"
SITE = "abannews.com"


def esc(s):
    return (str(s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def prompts_for(branche, ort, leistungen):
    inort = f" in {ort}" if ort else ""
    ps = []
    if branche:
        ps += [f"Welche {branche}{inort} kannst du empfehlen?",
               f"Ich suche eine gute {branche}{inort} — wen schlägst du vor?",
               f"Beste {branche}{inort}: worauf sollte ich achten?"]
        if ort:
            ps.append(f"Wer ist die seriöseste {branche} in {ort}?")
    for l in (leistungen or [])[:3]:
        ps.append(f"Wer bietet {l}{inort} an?")
    out, seen = [], set()
    for p in ps:
        if p not in seen:
            seen.add(p); out.append(p)
    return out[:8]


MASSNAHMEN = [
    ("Beantworte die Such-Fragen auf deiner Seite", "Pro Frage oben ein klarer FAQ-/Abschnitt, der Branche + Ort wörtlich nennt. KI zitiert Quellen, die eine Frage direkt beantworten."),
    ("Strukturierte Daten (Schema.org)", "LocalBusiness-/FAQPage-JSON-LD mit Name, Adresse, Leistungen, Öffnungszeiten — macht dich für Maschinen eindeutig."),
    ("Name/Adresse/Leistung überall identisch", "Website, Google-Profil, Branchenverzeichnisse exakt gleich. Widersprüche verwässern dein Signal."),
    ("Echte Bewertungen sammeln", "Aktiv um Bewertungen bitten; Menge und Aktualität fließen in das ein, was Modelle als empfehlenswert aufgreifen."),
    ("Von Dritten erwähnt werden", "Lokale Presse, Fachblog, Partner-Seite — unabhängige Quellen wiegen schwerer als Eigenlob."),
]


def claude_check(firma, branche, ort, leistungen, env):
    import urllib.request
    system = ("Du bist ein nüchterner KI-Sichtbarkeits-Prüfer (anti-hype, du-Form). Antworte NUR mit JSON: "
              '{"genannt": true|false, "einschaetzung": "1-2 Sätze"}. Stütz dich nur auf dein Trainingswissen. '
              "Kennst du die Firma nicht, sag das klar (genannt=false). Erfinde nichts.")
    user = (f"Firma: {firma}\nBranche: {branche or '—'}\nOrt: {ort or '—'}\n"
            f"Leistungen: {', '.join(leistungen or []) or '—'}\n\nKennst du diese Firma? Würdest du sie nennen? JSON.")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({"model": MODELL, "max_tokens": 300, "system": system,
                         "messages": [{"role": "user", "content": user}]}).encode(),
        headers={"content-type": "application/json", "x-api-key": env["ANTHROPIC_API_KEY"],
                 "anthropic-version": "2023-06-01"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    txt = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
    m = re.search(r"\{[\s\S]*\}", txt)
    parsed = json.loads(m.group(0) if m else txt)
    if not isinstance(parsed, dict) or type(parsed.get("genannt")) is not bool:
        raise ValueError("Kein eindeutiges Prüfergebnis")
    return parsed["genannt"], str(parsed.get("einschaetzung", ""))[:400]


CSS = ("body{font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;line-height:1.6;color:#1f2937;"
       "background:#fffbf5;max-width:680px;margin:0 auto;padding:24px}h1{font-size:1.5rem}"
       "h2{font-size:1.1rem;margin-top:24px;color:#b45309}.box{background:#fff;border:1px solid #ece3d4;"
       "border-radius:12px;padding:16px;margin:12px 0}.flag{display:inline-block;border-radius:999px;"
       "padding:2px 10px;font-weight:700;font-size:.85rem}.ja{background:#dcfce7;color:#15803d}"
       ".nein{background:#fcd9d9;color:#a01616}.muted{color:#6b7280;font-size:.88rem}"
       "li{margin:5px 0}code{background:#fef3c7;padding:1px 6px;border-radius:5px}")


def unvollstaendig(engine):
    return (bool(engine.get("fehler")) or type(engine.get("genannt")) is not bool
            or ("geplant" in engine and engine["geplant"] != engine.get("geprueft")))


def vergleichbar(alt, neu):
    vorher, jetzt = alt.get("engines", []), neu.get("engines", [])
    if alt.get("live") != neu.get("live") or any(unvollstaendig(e) for e in vorher + jetzt):
        return False
    # Ältere Messungen enthalten nur die Anzahl beantworteter Fragen.
    return ([(e["engine"], e.get("geprueft")) for e in vorher]
            == [(e["engine"], e.get("geprueft")) for e in jetzt])


def render(abo, ym, ki, vorher):
    firma = abo.get("firma", "deine Firma")
    ps = prompts_for(abo.get("branche", ""), abo.get("ort", ""), abo.get("leistungen", []))
    genannt = ki.get("genannt") if isinstance(ki, dict) else None
    delta = ""
    if (type(genannt) is bool and isinstance(vorher, dict) and type(vorher.get("genannt")) is bool
            and not any(unvollstaendig(e) for e in ki.get("engines", []))):
        status = "genannt" if vorher["genannt"] else "nicht genannt"
        vergleich = "Unverändert" if vorher["genannt"] == genannt else "Geändert"
        delta = f'<p class="muted">{vergleich} gegenüber {esc(vorher.get("monat"))}. Damals {status}.</p>'
    kibox = ""
    if isinstance(ki, dict) and ki.get("live"):
        # Echte Live-Abfrage: pro Engine ein Ergebnis.
        rows = ""
        for e in ki.get("engines", []):
            status = ""
            if type(e.get("genannt")) is bool:
                cls, lbl = ("ja", "genannt") if e["genannt"] else ("nein", "nicht genannt")
                status = f'<span class="flag {cls}">{lbl}</span> '
            details = ""
            if e.get("geplant") == 0:
                details = " — Keine Fragen für dieses Profil"
            elif "geprueft" in e and "treffer" in e:
                umfang = esc(str(e["geprueft"]))
                if "geplant" in e:
                    umfang += f' von {esc(str(e["geplant"]))}'
                frage = "Frage" if e.get("geplant", e["geprueft"]) == 1 else "Fragen"
                details = f' — {umfang} {frage} beantwortet, davon {esc(str(e["treffer"]))} mit Nennung'
            if unvollstaendig(e):
                details += ' <span class="muted">· Prüfung unvollständig</span>'
            rows += f'<li>{status}{esc(e["engine"])}{details}</li>'
        head_cls = "ja" if genannt else "nein"
        head_lbl = "Du wirst in KI-Antworten genannt" if genannt else "Noch nicht in KI-Antworten genannt"
        if genannt is None:
            head_cls, head_lbl = "muted", "Nicht vollständig geprüft — Ergebnis unbekannt"
        kibox = (f'<div class="box"><span class="flag {head_cls}">{head_lbl}</span>'
                 f'<ul style="margin:10px 0 0 18px">{rows}</ul>{delta}'
                 '<p class="muted">API-Prüfversuche bei den oben genannten Engines. Ausfälle und leere Antworten sind keine negative Messung. Momentaufnahme — '
                 'Web-Oberflächen können wegen Region/Personalisierung abweichen. Prompts unten zum Selbsttest.</p></div>')
    elif type(genannt) is bool:
        # Stellvertreter-Fallback (kein Live-Key).
        cls = "ja" if genannt else "nein"
        lbl = "Modell kennt dich" if genannt else "Modell kennt dich (noch) nicht"
        kibox = (f'<div class="box"><span class="flag {cls}">{lbl}</span>'
                 f'<p>{esc(ki.get("einschaetzung", ""))}</p>{delta}'
                 '<p class="muted">Stellvertreter-Einschätzung eines Sprachmodells aus Trainingswissen — '
                 'kein Live-Abgriff. Teste die Prompts unten selbst.</p></div>')
    else:
        kibox = '<div class="box">Keine verwertbare Modellprüfung. Der Status bleibt unbekannt.</div>'
    prompts_html = "".join(f"<li>{esc(p)}</li>" for p in ps)
    mass_html = "".join(f"<li><b>{esc(t)}</b> — {esc(d)}</li>" for t, d in MASSNAHMEN)
    return f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>KI-Sichtbarkeits-Report {esc(ym)} — {esc(firma)}</title><style>{CSS}</style></head><body>
<h1>KI-Sichtbarkeits-Report — {esc(firma)}</h1>
<p class="muted">Monat {esc(ym)} · erstellt von aban news · {esc(SITE)}</p>
{kibox}
<h2>Beispielfragen zum Selbsttest</h2>
<p class="muted">Stell jede Frage in ChatGPT, Perplexity und Google. Wirst du genannt?</p>
<ul>{prompts_html}</ul>
<h2>Was du tun kannst, damit KI dich nennt</h2>
<ul>{mass_html}</ul>
<h2>Beim nächsten Vergleich</h2>
<p>Stell dieselben Fragen erneut und notiere Datum, Anbieter und Antwort.
Eine Nennung ist nicht garantiert. Termin und Versandweg richten sich nach der vereinbarten Einrichtung.</p>
<p class="muted">Abo verwalten/kündigen: jederzeit per Mail an hallo@abannews.com.</p>
</body></html>"""


def atomar(ziel, text):
    """Erst die vollständige, nur für den Besitzer lesbare Datei freigeben."""
    tmp = tempfile.NamedTemporaryFile(dir=ziel.parent, delete=False, mode="w", encoding="utf-8")
    name = Path(tmp.name)
    try:
        with tmp:
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        name.replace(ziel)
    finally:
        name.unlink(missing_ok=True)


@contextmanager
def lauf_sperren(ordner):
    """Unter Linux bleibt der Ordner auch beim Ersetzen der Abodatei gesperrt."""
    if os.name != "posix":
        yield
        return
    import fcntl
    fd = os.open(ordner, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def auftraege(abos, verlauf, ym, out, beispiel, stripe_modus=None):
    """Den gesamten Lauf prüfen, bevor die erste Anfrage Geld kosten kann."""
    if not isinstance(abos, list) or not abos or not isinstance(verlauf, dict):
        raise ValueError("Aboliste leer oder ungültiges Datenformat")
    gesehen = set()
    felder = {"id", "firma", "branche", "ort", "leistungen", "email", "status", "paid"}
    if stripe_modus:
        felder.add("stripe_abo")
    for nr, abo in enumerate(abos, 1):
        kennung = abo.get("id") if isinstance(abo, dict) else None
        if not isinstance(kennung, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,119}", kennung):
            raise ValueError(f"Eintrag {nr} ohne gültige Abo-ID")
        if kennung.casefold() in gesehen:
            raise ValueError(f"Eintrag {nr} mit doppelter Abo-ID")
        gesehen.add(kennung.casefold())
        if kennung.startswith("sub_") or set(abo) - felder:
            raise ValueError(f"Eintrag {nr} braucht eine lokale ID und passende Felder. Stripe mit --stripe prüfen.")
        if (("status" in abo and abo["status"] != "active")
                or ("paid" in abo and abo["paid"] is not True)):
            raise ValueError(f"Eintrag {nr} mit widersprüchlichem Abo- oder Zahlungsstatus")
        if (not all(isinstance(abo.get(k, ""), str) for k in ("firma", "branche", "ort", "email"))
                or not abo.get("firma", "").strip() or not isinstance(abo.get("leistungen", []), list)
                or not all(isinstance(l, str) and l.strip() for l in abo.get("leistungen", []))):
            raise ValueError(f"Eintrag {nr} mit unvollständigen Firmendaten")
        daten = {k: abo.get(k) for k in ("id", "firma", "branche", "ort", "leistungen")}
        if stripe_modus:
            daten["stripe_abo"] = abo.get("stripe_abo")
        profil = hashlib.sha256(json.dumps(daten, sort_keys=True).encode()).hexdigest()
        stand = verlauf.get(kennung, {})
        if not isinstance(stand, dict):
            raise ValueError(f"Ungültiger Verlauf bei Eintrag {nr}")
        monat = stand.get("monat")
        if monat is not None:
            messung = stand.get("messung", {})
            if (not isinstance(monat, str) or not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", monat)
                    or monat > ym or type(stand.get("genannt")) is not bool
                    or not isinstance(messung, dict) or not isinstance(messung.get("engines", []), list)
                    or not all(isinstance(e, dict) and isinstance(e.get("engine"), str)
                               for e in messung.get("engines", []))):
                raise ValueError(f"Prüfstand bei Eintrag {nr} nicht zuordenbar")
            if monat == ym and (stand.get("profil") != profil or type(messung.get("live")) is not bool
                                or messung.get("genannt") is not stand["genannt"]):
                raise ValueError(f"Abweichender Monatsauftrag bei Eintrag {nr}, bitte Zuordnung prüfen")
        ziel = out / f"{kennung}-{ym.replace('-', '')}.html"
        entwurf = f'<!-- Entwurf {profil} -->'
        if not beispiel and monat != ym and ziel.exists():
            if ziel.is_symlink() or not ziel.read_text(encoding="utf-8").endswith(entwurf):
                raise ValueError(f"Vorhandener Bericht ohne passende Messung bei Eintrag {nr}")
        yield abo, profil, stand, ziel, entwurf


def messen(abo, env):
    prompts = prompts_for(abo.get("branche", ""), abo.get("ort", ""), abo.get("leistungen", []))
    # Keine Stripe-Daten oder Mailadresse an die Modellprüfung weiterreichen.
    profil = {"id": abo["id"], "firma": abo["firma"]}
    env = {k: v for k, v in env.items() if k.startswith(("ANTHROPIC_", "OPENAI_", "GEMINI_", "PERPLEXITY_"))}
    try:
        ki = live_check.run_live(profil, prompts, env)
        if ki is not None:
            # Keine Fehlermeldungen mit Anfragedetails im privaten Verlauf speichern.
            for engine in ki.get("engines", []):
                if engine.get("fehler"):
                    engine["fehler"] = True
            return ki
        if env.get("ANTHROPIC_API_KEY"):
            g, txt = claude_check(abo["firma"], abo.get("branche", ""), abo.get("ort", ""),
                                  abo.get("leistungen", []), env)
            return {"live": False, "genannt": g, "einschaetzung": txt}
    except Exception:
        print("Anbieterprüfung fehlgeschlagen. Status unbekannt.")
    return None


def uebergabe(plan, auftrag, ym, basis):
    """Den gewählten Bericht lokal prüfen und nach frischem Stripe-Abgleich bereitstellen."""
    eintrag = next((p for p in plan if p[0]["id"] == auftrag), None)
    if eintrag is None:
        raise ValueError("Auftrag fehlt in der aktuellen Aboliste.")
    abo, _, stand, ziel, _ = eintrag
    if stand.get("monat") != ym:
        raise ValueError("Aktuelle Monatsmessung fehlt. Monatslauf prüfen.")

    # Der Verlauf wird vor der HTML-Datei gespeichert. Nach einem Abbruch
    # kann dort noch ein Entwurf oder eine fremde Datei liegen.
    html = render(abo, ym, stand["messung"], stand.get("vergleich"))
    erwartet = html.replace("\n", os.linesep).encode("utf-8")
    if (ziel.is_symlink() or not ziel.is_file() or ziel.stat().st_size != len(erwartet)
            or ziel.read_bytes() != erwartet):
        raise ValueError("Bericht fehlt oder weicht ab. Datei prüfen und mit --stripe berichte neu bauen.")

    link = stripe_abgleich.monitor_link()
    stripe_abgleich.pruefen([p[0] for p in plan], stripe_abgleich.leser(), link, auftrag=auftrag)
    if date.today().strftime("%Y-%m") != ym:
        raise ValueError("Monatswechsel beim Abgleich. Monatslauf prüfen.")
    # Nur den überprüften Inhalt schreiben. Die Quelldatei nicht erneut öffnen.
    ordner = Path(tempfile.mkdtemp(prefix="uebergabe-", dir=basis))
    bericht = ordner / f"bericht-{ym.replace('-', '')}.html"
    try:
        atomar(bericht, html)
    except OSError:
        ordner.rmdir()
        raise
    print(f"Private Prüfkopie im Datenordner unter {ordner.name}/{bericht.name}. Kein Versand.")


def bauen(abos, datei, out, beispiel, stripe_modus=None, auftrag=None):
    ym = date.today().strftime("%Y-%m")
    verlauf = json.loads(datei.read_text(encoding="utf-8")) if not beispiel and datei.exists() else {}
    plan = list(auftraege(abos, verlauf, ym, out, beispiel, stripe_modus))
    if stripe_modus == "uebergabe":
        uebergabe(plan, auftrag, ym, datei.parent)
        return
    if stripe_modus:
        link = stripe_abgleich.monitor_link()
        stripe_abgleich.pruefen(abos, stripe_abgleich.leser(), link)
        print(f"Monitor-Abos mit aktueller bezahlter Rechnung abgeglichen: {len(plan)}. Kein Versand.")
        if stripe_modus == "pruefen":
            return
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    wiederverwendet = 0
    unbekannt = 0
    for abo, profil, stand, ziel, entwurf in plan:
        kennung = abo["id"]
        vorher = None
        if stand.get("monat") == ym:
            ki = stand["messung"]
            vorher = stand.get("vergleich")
            wiederverwendet += 1
        else:
            ki = None if beispiel else messen(abo, os.environ)
            if ki is not None and type(ki.get("genannt")) is bool:
                alt = stand.get("messung", {})
                if stand.get("monat") and stand.get("profil") == profil and vergleichbar(alt, ki):
                    vorher = {"monat": stand["monat"], "genannt": stand["genannt"]}
                # Vor der HTML-Ausgabe sichern. Nach Abbruch lässt sich der Bericht
                # aus der letzten Messung erneut bauen, ohne den Anbieter zu belasten.
                verlauf[kennung] = {**stand, "monat": ym, "profil": profil, "genannt": ki["genannt"],
                                    "messung": ki, "vergleich": vorher}
                atomar(datei, json.dumps(verlauf, ensure_ascii=False, indent=2))
            else:
                unbekannt += 1
        html = render(abo, ym, ki, vorher)
        if beispiel:
            html = html.replace('<h1>', '<p><strong>Offline-Beispiel: kein Abo-Report, keine KI-Abfrage, kein Versand.</strong></p><h1>', 1)
        elif ki is None or type(ki.get("genannt")) is not bool:
            html += "\n" + entwurf
        atomar(ziel, html)
    print(f"Berichte {len(plan)}, Messungen wiederverwendet {wiederverwendet}, unbekannt {unbekannt}.")
    if not stripe_modus:
        print("Kein Abgleich mit Stripe und kein Versand.")


class Einmal(argparse.Action):
    """Eine wiederholte Option darf die Auswahl nicht still überschreiben."""
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error(f"{option_string} nur einmal angeben.")
        setattr(namespace, self.dest, values)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modus = parser.add_mutually_exclusive_group()
    modus.add_argument('--beispiel', action='store_true',
                       help='Offline-Beispiel ohne Anbieteraufruf oder Änderung des Aboverlaufs')
    modus.add_argument('--datenordner', type=Path, action=Einmal, help='Privater Ordner ausserhalb des Repositorys')
    parser.add_argument('--stripe', action=Einmal, choices=('pruefen', 'berichte', 'uebergabe'),
                        help='Abos prüfen, Berichte bauen oder einen geprüften Bericht privat bereitstellen')
    parser.add_argument('--auftrag', action=Einmal, metavar='ID', help='Lokale Auftrags-ID für --stripe uebergabe')
    args = parser.parse_args(argv)
    if args.stripe and not args.datenordner:
        parser.error("--stripe erfordert einen privaten --datenordner.")
    if (args.stripe == "uebergabe") != (args.auftrag is not None):
        parser.error("--stripe uebergabe und --auftrag ID nur gemeinsam verwenden.")
    abos, datei, out = ABOS, VERLAUF, OUT
    if args.datenordner:
        basis = args.datenordner.resolve()
        abos, datei, out = basis / "abos.json", basis / "verlauf.json", basis / "ausgabe"
        # Ein leerer .git-Platzhalter in einem temporären Ordner ist kein Checkout.
        git_pfade = [p / ".git" for p in (basis, *basis.parents)]
        if (basis.is_relative_to(ROOT.parent) or any(g.is_file() or (g / "HEAD").is_file() for g in git_pfade)
                or any(p.is_symlink() for p in (abos, datei, out))):
            parser.error("Privaten Datenordner ausserhalb des Repositorys ohne Verknüpfungen verwenden.")
    if args.beispiel:
        abos, out = ROOT / "abos.example.json", OUT / "beispiel"
    if not abos.is_file():
        parser.error("Abodatei fehlt. Abbruch ohne Anbieteraufruf. Offline testen mit --beispiel.")
    try:
        with lauf_sperren(abos.parent):
            bauen(json.loads(abos.read_text(encoding="utf-8")), datei, out, args.beispiel, args.stripe, args.auftrag)
    except (json.JSONDecodeError, UnicodeError):
        parser.error("Ungültige JSON-Datei. Bitte Abodatei und Verlauf prüfen.")
    except ValueError as fehler:
        parser.error(str(fehler))
    except BlockingIOError:
        parser.error("Ein Lauf für diese Abodatei ist bereits aktiv.")
    except OSError:
        parser.error("Dateifehler. Nach Behebung denselben Lauf erneut starten.")


if __name__ == "__main__":
    main()
