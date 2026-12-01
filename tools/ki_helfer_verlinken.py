#!/usr/bin/env python3
"""Setzt auf jeder Branchenseite ki-fuer-*.html mit Kit-Kasten einen kurzen Hinweis auf den KI-Helfer.

Ankern: nach dem Kit-Kasten (<aside data-aban-kit ...>), sonst nach der Newsletter-Box
(<div class="cta-box" id="abo">). Seiten ohne beides (ki-fuer-lehrer, -bewerbung, -excel ...)
sind keine Firmen-Branchen und bleiben unverändert. Idempotent über den Marker
data-aban-helfer. Vorgabe ist ein Trockenlauf; --schreiben ändert die Dateien.
"""
import glob, html, re, sys

MARKER = "data-aban-helfer"
CTA = re.compile(r'<div class="cta-box"(?: id="abo")?>(?:(?!<div).)*?</div>', re.S)
H1 = re.compile(r'<h1[^>]*>\s*KI für (.+?)(?:\s+[—–-]\s|:|<)', re.S)
KIT = re.compile(r'(<aside data-aban-kit data-kit-slug="([^"]+)" aria-label="KI-Starter-Kit für (.*?) kaufen".*?</aside>)', re.S)


def kasten(slug: str, branche: str) -> str:
    b = html.unescape(branche)
    return (
        f'\n<aside {MARKER} aria-label="KI-Helfer für {html.escape(b)}" style="max-width:760px;margin:22px auto;padding:16px 18px;'
        'background:#eef0ff;border:1px solid #c7cbff;border-left:4px solid #4f46e5;border-radius:14px;color:#1f2937;font-size:.95rem;line-height:1.55">'
        '<strong>Lieber gleich fertige Texte?</strong> Der KI-Helfer schreibt Offerten, Antworten auf Kundenmails und Bewertungen '
        'im Stil deines Betriebs. 14 Tage gratis testen, danach ab CHF 29 im Monat, monatlich kündbar.<br>'
        f'<a href="/ki-helfer?utm_source=branche&amp;utm_medium=hinweis&amp;utm_campaign={html.escape(slug)}" '
        'style="display:inline-block;background:#4f46e5;color:#fff;text-decoration:none;font-weight:700;padding:11px 18px;border-radius:8px;margin:.7rem 0 .2rem">'
        'KI-Helfer gratis ausprobieren</a></aside>'
    )


def bearbeiten(text: str, slug: str = ""):
    if MARKER in text:
        return None, "schon"
    m = KIT.search(text)
    if m:
        return text[: m.end()] + kasten(m.group(2), m.group(3)) + text[m.end():], "neu"
    c, h = CTA.search(text), H1.search(text)
    if c:
        branche = re.sub(r"<[^>]+>", "", h.group(1)).strip() if h else "deinen Betrieb"
        return text[: c.end()] + kasten(slug, branche) + text[c.end():], "neu"
    return None, "ohne-anker"


def main():
    schreiben = "--schreiben" in sys.argv
    zahl = {"neu": 0, "schon": 0, "ohne-anker": 0}
    ohne = []
    for p in sorted(glob.glob("ki-fuer-*.html")):
        t = open(p, encoding="utf-8").read()
        neu, art = bearbeiten(t, p[len("ki-fuer-"):-len(".html")])
        zahl[art] += 1
        if art == "ohne-anker":
            ohne.append(p)
        if neu and schreiben:
            open(p, "w", encoding="utf-8").write(neu)
    print(("GESCHRIEBEN" if schreiben else "TROCKENLAUF"), zahl)
    if ohne:
        print("ohne Anker (unverändert):", " ".join(ohne))


if __name__ == "__main__":
    main()
