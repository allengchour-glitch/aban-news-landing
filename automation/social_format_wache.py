#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""social_format_wache.py — hält die Betreiber-Regel «keine Bild-Beiträge und keine Bild-Storys mehr, nur Videos» (01.12.2026) im Blick.

Betreiber 01.12.2026: «keine Bild-Beiträge und keine Bild-Storys mehr, nur Videos. Sonst legt sie morgen wieder Bild-Beiträge an … auch gute Karussells
sind in Ordnung, oder Karussell mit verschiedenen Produkten.»  → Regeldatei dropship/_social_formate_aus.txt (bild, story_bild), Wächter in den Postern
(automation/lib/social_formate.mjs), im Autopiloten und im Vorlauf-Planer. DIESE Wache ist der vierte Riegel: sie liest den Metricool-Planer und meldet
jeden Eintrag, der NACH dem Regel-Zeitpunkt («# seit …» in der Regeldatei) gesendet wird/wurde und ein ausgeschaltetes Format ist — gleich von wem er stammt
(Autopilot, Planer, fremde Sitzung, Codex, von Hand). Sie ÄNDERT NICHTS (Löschen entscheidet der Betreiber).

Erkennung (Planer-Eintrag → Format):
  bild        art «post» (Instagram/Facebook/Threads) mit GENAU EINEM Medium, das kein Video ist
  story_bild  art «story» mit Bild
  zählt nie:  Karussell (mehrere Medien), Reels/Videos (mp4/mov/…, TikTok/YouTube), Pinterest-Pins, Entwürfe

Ausgabe: EINE Zeile «SOCIAL-FORMAT: …» — «ok» oder «⚠️ … N Verstösse …» oder «unklar (…)».
  python3 automation/social_format_wache.py            # liest den Planer
  python3 automation/social_format_wache.py --selbsttest
"""
import os
import re
import sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import social_formate as SF  # noqa: E402

UTC = timezone.utc
VIDEO = re.compile(r"\.(mp4|mov|m4v|webm)(\?|#|$)", re.I)


def art(p):
    """Wie social_vorlauf.art_des_eintrags (hier eigenständig, damit die Wache auch ohne den Planer-Treiber läuft)."""
    typen = {str((p.get("instagramData") or {}).get("type", "")).upper(), str((p.get("facebookData") or {}).get("type", "")).upper()}
    if "STORY" in typen:
        return "story"
    if p.get("pinterestData"):
        return "pin"
    if "REEL" in typen or any(x.get("network") in ("tiktok", "youtube") for x in p.get("providers", [])):
        return "reel"
    return "post"


def klassifizieren(p):
    """→ 'bild' | 'story_bild' | 'karussell' | 'video' | 'pin' | 'sonst'"""
    a = art(p)
    medien = [m for m in (p.get("media") or []) if isinstance(m, str)]
    if a == "pin":
        return "pin"
    if medien and any(VIDEO.search(m) for m in medien):
        return "video"
    if a == "reel":
        return "video"
    if a == "story":
        return "story_bild" if medien else "sonst"
    if a == "post":
        if len(medien) == 1:
            return "bild"
        if len(medien) > 1:
            return "karussell"
    return "sonst"


def termin_utc(p):
    try:
        t = datetime.fromisoformat(p["publicationDate"]["dateTime"])
    except (KeyError, TypeError, ValueError):
        return None
    if t.tzinfo is None:   # Metricool liefert Zürcher Ortszeit ohne Offset
        from zoneinfo import ZoneInfo
        t = t.replace(tzinfo=ZoneInfo(p.get("publicationDate", {}).get("timezone") or "Europe/Zurich"))
    return t.astimezone(UTC)


def netze(p):
    return [x.get("network") for x in p.get("providers", []) if x.get("network")]


def status(p):
    return "/".join(sorted({str(x.get("status") or "?") for x in p.get("providers", [])}))


def befunde(posten, seit_utc, aus):
    """→ (verstoesse[(termin, id, format, netze, status)], zaehler{format: n}) — nur nicht-Entwürfe ab seit_utc."""
    verstoesse, zaehler = [], {}
    for p in posten:
        if p.get("draft"):
            continue
        t = termin_utc(p)
        if t is None or t < seit_utc:
            continue
        f = klassifizieren(p)
        zaehler[f] = zaehler.get(f, 0) + 1
        if f in aus:
            verstoesse.append((t, p.get("id"), f, "+".join(netze(p)), status(p)))
    return sorted(verstoesse), zaehler


def zeile(posten, jetzt=None, datei=None):
    aus = SF.formate_aus(datei)
    if not aus:
        return "SOCIAL-FORMAT: keine Formate abgeschaltet (Regeldatei leer oder fehlt) — nichts zu prüfen"
    seit = SF.seit(datei)
    if seit is None:
        return "SOCIAL-FORMAT: unklar (Regeldatei ohne «# seit <ISO-UTC>»)"
    v, z = befunde(posten, seit, {x for x in aus})
    ab = seit.strftime("%d.%m. %H:%M UTC")
    kontext = ", ".join(f"{k} {n}" for k, n in sorted(z.items()) if k not in aus) or "nichts anderes"
    if not v:
        return f"SOCIAL-FORMAT: ok — {', '.join(sorted(aus))} aus seit {ab}, 0 Verstösse (im Planer seither: {kontext})"
    teile = [f"{f} {i} ({n}, {t.strftime('%d.%m. %H:%M')} UTC, {s})" for t, i, f, n, s in v[:4]]
    return (f"⚠️ SOCIAL-FORMAT: {len(v)} Verstoss/Verstösse gegen «{', '.join(sorted(aus))} aus» seit {ab}: " + "; ".join(teile)
            + " → Quelle suchen (/tmp/social_autopilot.log, dropship/_vorlauf_log.tsv, fremde Sitzung/Codex/Hand); gelöscht wird nur auf Anweisung des Betreibers")


def main():
    try:
        import metricool_planer_wache as W
        posten = W.holen(datetime.now(UTC))
    except Exception as e:  # noqa: BLE001
        print(f"SOCIAL-FORMAT: unklar (Planer nicht lesbar: {type(e).__name__} {str(e)[:80]})")
        return 1
    print(zeile(posten))
    return 0


def selbsttest():
    import tempfile
    f = []

    def ok(b, was):
        if not b:
            f.append(was)
    jpg = "https://cdn.shopify.com/s/files/1/x/files/a.jpg?v=1&format=pjpg&width=1080"
    mk = lambda **kw: {"id": kw.get("id", 1), "draft": kw.get("draft", False), "media": kw.get("media", [jpg]),
                       "providers": [{"network": n, "status": kw.get("status", "PENDING")} for n in kw.get("netze", ["instagram"])],
                       "publicationDate": {"dateTime": kw.get("zeit", "2026-12-02T10:00:00"), "timezone": "Europe/Zurich"},
                       "instagramData": kw.get("ig", {"type": "POST"}), "facebookData": kw.get("fb"), "pinterestData": kw.get("pin")}
    ok(klassifizieren(mk()) == "bild", "ein Bild, Instagram POST → bild")
    ok(klassifizieren(mk(netze=["facebook"], ig=None, fb={"type": "POST"})) == "bild", "ein Bild, Facebook → bild")
    ok(klassifizieren(mk(netze=["threads"], ig=None)) == "bild", "ein Bild, Threads → bild")
    ok(klassifizieren(mk(media=[jpg, jpg, jpg])) == "karussell", "mehrere Bilder → karussell (erlaubt)")
    ok(klassifizieren(mk(ig={"type": "STORY"})) == "story_bild", "Story mit Bild → story_bild")
    ok(klassifizieren(mk(ig={"type": "STORY"}, media=["https://x/y.mp4"])) == "video", "Story mit Video → video (erlaubt)")
    ok(klassifizieren(mk(ig={"type": "REEL"}, media=["https://x/y.mp4"])) == "video", "Reel → video")
    ok(klassifizieren(mk(netze=["tiktok"], ig=None, media=["https://x/y.mp4"])) == "video", "TikTok-Video → video")
    ok(klassifizieren(mk(netze=["pinterest"], ig=None, pin={"boardId": "1"})) == "pin", "Pin → pin (nicht betroffen)")
    ok(klassifizieren(mk(media=["https://x/y.MOV?dl=1"])) == "video", "MOV mit Parameter → video")
    seit = datetime(2026, 12, 1, 16, 35, tzinfo=UTC)
    aus = {"bild", "story_bild"}
    # Zürcher Winterzeit = UTC+1: 17:31 Ortszeit = 16:31 UTC (vor «seit») → kein Verstoss; 17:40 → 16:40 UTC → Verstoss
    v, _ = befunde([mk(id=1, zeit="2026-12-01T17:31:00")], seit, aus)
    ok(not v, "17:31 Zürcher Zeit (16:31 UTC) liegt VOR der Regel → kein Verstoss")
    v, _ = befunde([mk(id=2, zeit="2026-12-01T17:40:00")], seit, aus)
    ok(len(v) == 1 and v[0][1] == 2 and v[0][2] == "bild", "17:40 Zürcher Zeit (16:40 UTC) nach der Regel → Verstoss")
    v, _ = befunde([mk(id=3, zeit="2026-12-02T10:00:00", draft=True)], seit, aus)
    ok(not v, "Entwurf zählt nie")
    v, z = befunde([mk(id=4, media=[jpg, jpg]), mk(id=5, ig={"type": "REEL"}, media=["https://x/y.mp4"]), mk(id=6, ig={"type": "STORY"}, zeit="2026-12-02T09:00:00")], seit, aus)
    ok(len(v) == 1 and v[0][2] == "story_bild" and z.get("karussell") == 1 and z.get("video") == 1, f"Karussell und Reel erlaubt, nur die Bild-Story ist Verstoss ({v}, {z})")
    # Gegenprobe: ohne Regel kein Befund; mit Regel und Verstoss steht ⚠️ in der Zeile
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as t:
        t.write("# seit 2026-12-01T16:35:00Z\nbild\nstory_bild\n")
        regel = t.name
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as t:
        t.write("# nichts abgeschaltet\n")
        leer = t.name
    posten = [mk(id=7, zeit="2026-12-02T10:00:00")]
    ok(zeile(posten, datei=regel).startswith("⚠️ SOCIAL-FORMAT: 1 Verstoss"), f"Zeile mit Verstoss trägt ⚠️: {zeile(posten, datei=regel)[:80]}")
    ok("keine Formate abgeschaltet" in zeile(posten, datei=leer), "ohne Regel keine Prüfung (Gegenprobe)")
    ok(zeile([mk(id=8, media=[jpg, jpg])], datei=regel).startswith("SOCIAL-FORMAT: ok"), "nur Karussell → ok")
    os.unlink(regel)
    os.unlink(leer)
    if f:
        print("SELBSTTEST FEHLER:\n - " + "\n - ".join(f))
        return 1
    print("SELBSTTEST OK: social_format_wache.py (13 Fälle)")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    sys.exit(main())
