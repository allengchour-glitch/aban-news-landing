#!/usr/bin/env python3
"""E-Mail-Dateien lokal lesen und ungesendete Antwortentwürfe als EML erstellen."""
import argparse
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import formatdate, make_msgid
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import stat

from assistent import VERSION, einordnen, entwurf
from pruefseite import erstellen
from kommentar_antworter import wissen_lesen

MAX_BYTES = 2 * 1024 * 1024


class Klartext(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.teile = []
        self.verborgen = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.verborgen += 1
        if not self.verborgen and tag in ("br", "p", "div", "li"):
            self.teile.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.verborgen:
            self.verborgen -= 1
        elif not self.verborgen and tag in ("p", "div", "li"):
            self.teile.append("\n")

    def handle_data(self, data):
        if not self.verborgen:
            self.teile.append(data)


def adresse(wert):
    if not wert or len(str(wert)) > 400:
        raise ValueError("Eine gültige einzelne E-Mail-Adresse ist erforderlich.")
    probe = EmailMessage(policy=policy.default)
    probe["To"] = str(wert)
    header = probe["To"]
    if header.defects or len(header.addresses) != 1:
        raise ValueError("Eine gültige einzelne E-Mail-Adresse ist erforderlich.")
    a = header.addresses[0]
    if not a.username or not a.domain or any(ord(c) < 32 for c in a.addr_spec):
        raise ValueError("Eine gültige einzelne E-Mail-Adresse ist erforderlich.")
    return a


def _auto_submitted_manuell(wert):
    """Eindeutiges ASCII-no mit CFWS und optionalen MIME-Parametern erkennen."""
    if any((ord(c) < 32 and c not in "\t\r\n") or ord(c) > 126 for c in wert):
        return False
    wert = re.sub(r"\r?\n(?=[ \t])", "", wert)
    if "\r" in wert or "\n" in wert:
        return False
    teile, tiefe, zitat, escape = [], 0, False, False
    for c in wert:
        if escape:
            if not tiefe:
                teile.append(c)
            escape = False
        elif c == "\\" and (tiefe or zitat):
            if not tiefe:
                teile.append(c)
            escape = True
        elif tiefe:
            if c == "(":
                tiefe += 1
            elif c == ")":
                tiefe -= 1
        elif c == "(" and not zitat:
            tiefe = 1
            teile.append(" ")  # n(Kommentar)o darf nicht zu no werden.
        else:
            teile.append(c)
            if c == '"':
                zitat = not zitat
    if tiefe or zitat or escape:
        return False
    # RFC 3834 §5.1: ein Schlüsselwort und optionale RFC-2045-Parameter.
    token = r"[!#$%&'*+\-.0-9A-Z^_`a-z{|}~]+"
    quoted = r'"(?:[\t\x20-\x21\x23-\x5b\x5d-\x7e]|\\[\t\x20-\x7e])*"'
    muster = r"[ \t]*no(?:[ \t]*;[ \t]*" + token + r"[ \t]*=[ \t]*(?:" + token + "|" + quoted + r"))*[ \t]*"
    return re.fullmatch(muster, "".join(teile), re.I | re.ASCII) is not None


def mail_lesen(datei, absender):
    if datei.stat().st_size > MAX_BYTES:
        raise ValueError("Eine E-Mail überschreitet das Limit von 2 MiB.")
    msg = BytesParser(policy=policy.default).parsebytes(datei.read_bytes())
    try:
        # Bereits der Headerzugriff kann bei beschädigten Adressen scheitern.
        if len(msg.get_all("From", [])) != 1 or len(msg.get_all("Reply-To", [])) > 1:
            return None, "Absender unklar; manuell prüfen"
        original = adresse(msg["From"])
        ziel = adresse(msg["Reply-To"] if "Reply-To" in msg else msg["From"])
    except (ValueError, IndexError):
        return None, "Antwortadresse unklar; manuell prüfen"
    # Rohwerte statt RFC-2047-Decodierung; höchstens ein solches Feld ist eindeutig.
    auto = [wert for name, wert in msg.raw_items() if name.casefold() == "auto-submitted"]
    if len(auto) > 1 or (auto and not _auto_submitted_manuell(auto[0])):
        return None, "Automatische Nachricht oder unklare Auto-Submitted-Angabe"
    if "List-Id" in msg or msg.get("Precedence", "").strip().lower() in ("bulk", "list", "junk"):
        return None, "Rundmail oder Newsletter"
    if msg.get("Return-Path", "").strip() == "<>" or msg.get_content_type() == "multipart/report":
        return None, "Zustellbericht"
    for a in (original, ziel):
        if a.addr_spec.casefold() == absender.addr_spec.casefold():
            return None, "Eigene Absenderadresse"
        if re.search(r"^(no[._-]?reply|mailer-daemon|postmaster)(?:[+._-]|$)", a.username, re.I):
            return None, "Keine Antwortadresse"
    part = msg.get_body(preferencelist=("plain", "html"))
    if part is None or part.get_content_maintype() != "text":
        return None, "Kein unterstützter Nachrichtentext"
    try:
        text = part.get_content()
        # Manche Mailprogramme liefern einen leeren Textteil neben der HTML-Anfrage.
        # Nur dann wechseln; get_body schliesst als Anhang markierte Teile aus.
        if part.get_content_subtype() == "plain" and not text.strip():
            html = msg.get_body(preferencelist=("html",))
            if html is not None:
                part = html
                text = part.get_content()
    except (LookupError, UnicodeError):
        return None, "Textkodierung unbekannt; manuell prüfen"
    if part.get_content_subtype() == "html":
        parser = Klartext()
        parser.feed(text)
        text = "".join(parser.teile)
    text = text.strip()
    if not text or len(text) > 20000:
        return None, "Text leer oder zu lang; manuell prüfen"
    betreff = str(msg.get("Subject", "Ohne Betreff"))
    if "\r" in betreff or "\n" in betreff or len(betreff) > 500:
        return None, "Betreff unklar; manuell prüfen"
    ids = re.findall(r"<[^<>\s]{1,200}>", str(msg.get("Message-ID", "")))
    mid = ids[0] if len(ids) == 1 else None
    refs = re.findall(r"<[^<>\s]{1,200}>", str(msg.get("References", "")))
    return {"ziel": ziel, "betreff": betreff, "text": text, "message_id": mid, "references": refs}, None


def firmenantwort(mail, faq):
    """Nur einen eindeutigen Stichworttreffer als prüfbaren Entwurf übernehmen."""
    text = (mail["betreff"] + " " + mail["text"]).casefold()
    kategorie, prioritaet = einordnen(mail["betreff"], mail["text"])
    if kategorie in ("reklamation", "rechnung") or prioritaet != "normal":
        return None, "Beschwerde, Zahlung oder dringendes Anliegen persönlich prüfen."
    treffer = [item for item in faq if any(
        re.search(r"(?<!\w)" + re.escape(k.strip().casefold()) + r"(?!\w)", text)
        for k in item["stichwoerter"])]
    if len(treffer) != 1:
        return None, "Keine eindeutige Firmenantwort hinterlegt; Inhalt persönlich prüfen."
    return treffer[0]["antwort"].strip(), None


def antwort_erstellen(mail, absender, firma, antwort=None):
    kategorie, prioritaet = einordnen(mail["betreff"], mail["text"])
    reply = EmailMessage(policy=policy.SMTP)
    reply["From"] = absender
    reply["To"] = mail["ziel"]
    reply["Subject"] = mail["betreff"] if re.match(r"^re\s*:", mail["betreff"], re.I) else "Re: " + mail["betreff"]
    reply["Date"] = formatdate(localtime=False)
    reply["Message-ID"] = make_msgid(domain=absender.domain)
    reply["Auto-Submitted"] = "auto-generated"
    reply["X-Unsent"] = "1"
    if mail["message_id"]:
        reply["In-Reply-To"] = mail["message_id"]
        refs = list(dict.fromkeys(mail["references"] + [mail["message_id"]]))[-20:]
        reply["References"] = " ".join(refs)
    reply.set_content(entwurf(kategorie, firma) if antwort is None else
                      "Guten Tag\n\n" + antwort + "\n\nFreundliche Grüsse\n" + firma
                      + "\n\n[Entwurf aus Firmenwissen: Inhalt und Kontext vor dem Versand prüfen.]")
    return reply, kategorie, prioritaet


def _ausgabe_schreiben(out, dateien):
    """Neue Ausgabe exklusiv schreiben; bei Schreibfehlern eigene Dateien bereinigen."""
    out.mkdir(parents=True)
    ordner = out.lstat()
    erstellt = []

    def eigener_ordner():
        try:
            jetzt = out.lstat()
            return (stat.S_ISDIR(ordner.st_mode) and stat.S_ISDIR(jetzt.st_mode)
                    and (jetzt.st_dev, jetzt.st_ino) == (ordner.st_dev, ordner.st_ino))
        except OSError:
            return False

    try:
        for name, inhalt in dateien.items():
            if not eigener_ordner():
                raise OSError("Ausgabeordner wurde geändert; manuell prüfen.")
            pfad = out / name
            # Keine vorhandene Datei und keinen eingeschobenen Symlink überschreiben.
            with pfad.open("xb") as f:
                info = os.fstat(f.fileno())
                erstellt.append((pfad, (info.st_dev, info.st_ino)))
                if f.write(inhalt) != len(inhalt):
                    raise OSError("Ausgabedatei wurde nicht vollständig geschrieben.")
    except OSError:
        # Nur eigene noch vorgefundene Dateien entfernen, nie rekursiv löschen.
        # Ein fremder oder ersetzter Inhalt bleibt zur manuellen Prüfung stehen.
        for pfad, identitaet in reversed(erstellt):
            if not eigener_ordner():
                break
            try:
                info = pfad.lstat()
                if (info.st_dev, info.st_ino) == identitaet:
                    pfad.unlink()
            except OSError:
                pass
        if eigener_ordner():
            try:
                out.rmdir()
            except OSError:
                pass
        raise


def verarbeiten(eingabe, ausgabe, firma, absender_text, wissen=None):
    absender = adresse(absender_text)
    faq = wissen_lesen(wissen) if wissen is not None else None
    if not firma.strip() or len(firma) > 120 or "\n" in firma or "\r" in firma:
        raise ValueError("Firmenname braucht 1 bis 120 Zeichen in einer Zeile.")
    source, out = Path(eingabe), Path(ausgabe)
    dateien = sorted(p for p in source.iterdir() if p.is_file() and p.suffix.lower() == ".eml") if source.is_dir() else [source]
    if not dateien or len(dateien) > 1000 or any(not p.is_file() or p.suffix.lower() != ".eml" for p in dateien):
        raise ValueError("Eine EML-Datei oder ein Ordner mit 1 bis 1000 EML-Dateien ist erforderlich.")
    if out.exists():
        raise ValueError("Ausgabeordner existiert bereits; neuen Ordner wählen.")
    # Erst einlesen und prüfen; Anhänge bleiben unberührt und werden nicht übernommen.
    gelesen = [mail_lesen(p, absender) for p in dateien]
    ausgabedateien = {}
    seen, ergebnisse, ansicht = set(), [], []
    for nummer, (mail, grund) in enumerate(gelesen, 1):
        quelle = dateien[nummer - 1].name
        if mail and mail["message_id"] in seen:
            mail, grund = None, "Message-ID in diesem Stapel bereits verarbeitet"
        if mail and mail["message_id"]:
            seen.add(mail["message_id"])
        antwort = None
        if mail and faq is not None:
            antwort, grund = firmenantwort(mail, faq)
            if antwort is None:
                ansicht.append({"nummer": nummer, "quelldatei": quelle, "status": "Manuell prüfen", "grund": grund,
                                "betreff": mail["betreff"], "original": mail["text"]})
                ergebnisse.append({"nummer": nummer, "quelldatei": quelle, "status": "Manuell prüfen", "grund": grund})
                continue
        if mail:
            reply, kategorie, prioritaet = antwort_erstellen(mail, absender, firma, antwort)
            name = f"antwort-{nummer:04d}.eml"
            ausgabedateien[name] = reply.as_bytes()
            ansicht.append({"nummer": nummer, "quelldatei": quelle, "betreff": mail["betreff"], "empfaenger": str(mail["ziel"]),
                            "original": mail["text"], "entwurf": reply.get_content(),
                            "kategorie": kategorie, "prioritaet": prioritaet})
            ergebnisse.append({"nummer": nummer, "quelldatei": quelle, "status": "Entwurf prüfen", "datei": name,
                               "kategorie": kategorie, "prioritaet": prioritaet})
        else:
            ansicht.append({"nummer": nummer, "quelldatei": quelle, "grund": grund})
            ergebnisse.append({"nummer": nummer, "quelldatei": quelle, "status": "Übersprungen", "grund": grund})
    ausgabedateien["index.html"] = erstellen(ansicht, firma).encode("utf-8")
    bericht = {"version": VERSION, "gelesen": len(dateien), "entwuerfe": sum("datei" in r for r in ergebnisse),
               "manuell_pruefen": sum(r["status"] == "Manuell prüfen" for r in ergebnisse),
               "versendet": 0, "verfahren": "Freigegebenes Firmenwissen und Wortregeln, kein Sprachmodell" if faq is not None else "Lokale Regeln und Vorlagen, kein Sprachmodell",
               "ergebnisse": ergebnisse}
    ausgabedateien["bericht.json"] = json.dumps(bericht, ensure_ascii=False, indent=2).encode("utf-8")
    _ausgabe_schreiben(out, ausgabedateien)
    return bericht


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eingabe", type=Path)
    parser.add_argument("ausgabe", type=Path)
    parser.add_argument("--firma", required=True)
    parser.add_argument("--absender", required=True)
    parser.add_argument("--wissen", type=Path, help="Freigegebene Firmen-FAQ; unbekannte oder mehrdeutige Anliegen bleiben manuell.")
    args = parser.parse_args()
    try:
        bericht = verarbeiten(args.eingabe, args.ausgabe, args.firma, args.absender, args.wissen)
    except (ValueError, OSError) as e:
        parser.exit(2, "Abbruch: " + str(e) + "\n")
    print(json.dumps({k: bericht[k] for k in ("gelesen", "entwuerfe", "versendet")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
