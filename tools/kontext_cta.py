#!/usr/bin/env python3
"""Kontext-CTAs: ersetzt den generischen Newsletter-Kasten der Top-Tools durch einen
Text, der den Gedanken des Besuchers fortsetzt (Recherche 2026-09: gezielte Seite +
passender Hinweis ~5 % statt < 1 % beim generischen Formular).

- Ändert NUR <strong>, <p> und Knopftext im <aside data-aban-news-cta>.
- Hängt ?utm_source=abannews&utm_medium=tool&utm_campaign=<slug> an den beehiiv-Link
  (Link-Parameter, kein Cookie/Pixel auf unserer Seite) → beehiiv zeigt, welches Tool Abos bringt.
- Kasten bekommt data-cta-kontext="<slug>". Nach einer Textänderung einfach neu laufen lassen;
  ohne Änderung ändert ein zweiter Lauf nichts.
- Versprochen wird nur, was der Newsletter liefert (Text in SUB). Tools werden vorgestellt,
  nicht selbst getestet; die Ausgaben sind mit KI erstellt.

Aufruf:  python3 tools/kontext_cta.py [--check]
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUBSCRIBE = "https://abannews.beehiiv.com/subscribe"
FOOT = "Gratis · 1-Klick-Abmeldung · kein Tracking-Pixel."

# Unterzeile für alle Kästen. Hier steht das Versprechen an genau einer Stelle:
# nur ändern, wenn der Newsletter es auch hält.
SUB = ("Neustart in Vorbereitung: werktags in rund 5 Minuten 3 KI-Updates mit klarem Urteil, "
       "1 vorgestelltes Tool und 1 Prompt zum Kopieren. Mit KI erstellt, jede Meldung mit Quelle.")

# Überschrift und Knopf je Seite: [{"slug": ..., "head": ..., "btn": ...}, ...]
CTAS: dict[str, tuple[str, str]] = {
    row["slug"]: (row["head"], row["btn"])
    for row in json.loads(Path(__file__).with_name("kontext_ctas.json").read_text(encoding="utf-8"))
}

ASIDE_RE = re.compile(r"<aside data-aban-news-cta(?P<attrs>[^>]*)>(?P<body>.*?)</aside>", re.S)
STRONG_RE = re.compile(r"(<strong[^>]*>)(.*?)(</strong>)", re.S)
P_RE = re.compile(r"(<p[^>]*>)(.*?)(</p>)", re.S)
A_RE = re.compile(r'(<a href=")' + re.escape(SUBSCRIBE) + r'[^"]*("[^>]*>)(.*?)(</a>)', re.S)


def rewrite(text: str, slug: str) -> tuple[str, bool]:
    head, btn = CTAS[slug]
    m = ASIDE_RE.search(text)
    if not m:
        raise ValueError("kein <aside data-aban-news-cta>")
    attrs, body = m.group("attrs"), m.group("body")
    attrs = re.sub(r' data-cta-kontext="[^"]*"', "", attrs)
    e = html.escape
    new_body, n1 = STRONG_RE.subn(lambda x: x.group(1) + e(head, quote=False) + x.group(3), body, count=1)
    new_body, n2 = P_RE.subn(
        lambda x: x.group(1) + e(SUB, quote=False)
        + f'<br><span style="font-size:.82rem;color:#6b7280">{e(FOOT, quote=False)}</span>'
        + x.group(3), new_body, count=1)
    url = f"{SUBSCRIBE}?utm_source=abannews&amp;utm_medium=tool&amp;utm_campaign={slug}"
    new_body, n3 = A_RE.subn(lambda x: x.group(1) + url + x.group(2) + e(btn, quote=False) + x.group(4),
                             new_body, count=1)
    if (n1, n2, n3) != (1, 1, 1):
        raise ValueError(f"Kasten unerwartet aufgebaut (strong/p/a = {n1}/{n2}/{n3})")
    new_aside = f'<aside data-aban-news-cta data-cta-kontext="{slug}"{attrs}>{new_body}</aside>'
    out = text[:m.start()] + new_aside + text[m.end():]
    return out, out != text


def main() -> int:
    check = "--check" in sys.argv
    changed, errors = 0, 0
    for slug in CTAS:
        p = ROOT / f"{slug}.html"
        if not p.exists():
            print(f"⚠️  fehlt: {p.name}")
            errors += 1
            continue
        src = p.read_text(encoding="utf-8")
        try:
            out, did = rewrite(src, slug)
        except ValueError as ex:
            print(f"❌ {p.name}: {ex}")
            errors += 1
            continue
        if did:
            changed += 1
            if not check:
                p.write_text(out, encoding="utf-8")
            print(f"{'würde ändern' if check else '✅ geändert'}: {p.name}")
    print(f"\n{changed} geändert · {len(CTAS) - changed - errors} unverändert · {errors} Fehler")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
