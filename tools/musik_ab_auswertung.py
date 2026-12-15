#!/usr/bin/env python3
"""musik_ab_auswertung.py — Musik-A/B auf TikTok auswerten (15.12.2026, Musik-Workflow Schritt 5c).

TEST: Gruppe A = eigene Musik (eingebrannter Ton), Gruppe B = Trendton aus TikToks Commercial Music Library (TT_TREND).
Zuteilung je Reel: SHA-256 «<warengruppe>|<produkt-id>» (automation/musik_ab.py = lib/musik_ab.mjs), Spalte 9 von
social/_musik_verlauf.txt; der Poster (metricool_tiktok_post.mjs) gibt den Trendton nur Gruppe B.

MESSGRÖSSE: Ø Sehdauer je Post (Metricool analytics/posts/tiktok, Feld averageTimeWatched, Sekunden) — Mittelwert über Posts je Gruppe.
Gezählt werden TikTok-Posts, deren Reel NACH AB_START geplant wurde (posted_at in reels_seed.csv) und die ≥ 48 h alt sind.
ERGEBNIS erst ab n ≥ 30 je Gruppe UND |Ø B − Ø A| ≥ 0,3 s UND 95 %-Spanne ohne 0 (15.12.); sonst «noch kein Ergebnis» bzw. «kein Unterschied ≥ 0,3 s».
Zusätzlich: Einhaltung (B mit Trendton laut social/_tt_trend_verlauf.txt, A ohne) und Placebo Instagram (dort bekommt keine Gruppe
einen Trendton → ein Unterschied dort zeigt Zufall/Schieflage der Zuteilung, nicht die Musik).

    python3 tools/musik_ab_auswertung.py              # liest Metricool (nur GET), druckt die Tabelle
    python3 tools/musik_ab_auswertung.py --json       # dasselbe als JSON
    python3 tools/musik_ab_auswertung.py --selbsttest # ohne Netz; Gegenprobe: jeder Mutant der Regel muss rot werden
"""
import csv
import datetime as dt
import json
import math
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "automation"))
from musik_ab import ab_aus_feldern  # noqa: E402

AB_START = os.environ.get("MUSIK_AB_START", "2026-12-15T21:00:00Z")   # Poster-Tor live; vorher geplante Reels bekamen fast alle denselben Ton
# (MUSIK_AB_START nur für die Rauchprobe der Datenstrecke). VOR_START = Beginn der Vorperiode (gleiche Zuteilung, fast ohne Trendton).
VOR_START = "2026-10-01T00:00:00Z"
MIN_N = 30
MIN_DIFF_S = 0.3
MIN_ALTER_H = 48
CSV = os.path.join(REPO, "automation", "reels_seed.csv")
VERLAUF = os.path.join(REPO, "social", "_musik_verlauf.txt")
TREND = os.path.join(REPO, "social", "_tt_trend_verlauf.txt")
ADRESSEN = os.path.join(REPO, "social", "_post_adressen.tsv")
POSTER = os.path.join(REPO, "automation", "metricool_tiktok_post.mjs")
TT_VID = re.compile(r"tiktok\.com/@[^/\s]+/video/(\d+)")
IG_KC = re.compile(r"instagram\.com/(?:reel|reels|p)/([\w-]+)")


def _ms(iso):
    try:
        return dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00")).timestamp() * 1000
    except ValueError:
        return None


def mittel(xs):
    return sum(xs) / len(xs) if xs else None


def sd(xs):
    if len(xs) < 2:
        return None
    m = mittel(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def auswerten(beob, min_n=MIN_N, min_diff=MIN_DIFF_S, jetzt_ms=None, start_ms=None, min_alter_h=MIN_ALTER_H, mit_spanne=True):
    """beob = [{gruppe:'A'|'B', sek:float, t_post:ms (Veröffentlichung), t_plan:ms (Planung)}] → Ergebnis-dict (reine Funktion)."""
    jetzt_ms = jetzt_ms if jetzt_ms is not None else dt.datetime.now(dt.timezone.utc).timestamp() * 1000
    start_ms = start_ms if start_ms is not None else _ms(AB_START)
    g = {"A": [], "B": []}
    for b in beob:
        if b.get("gruppe") not in g or not (isinstance(b.get("sek"), (int, float)) and 0 < b["sek"] <= 3600):
            continue
        if (b.get("t_plan") or 0) < start_ms or jetzt_ms - (b.get("t_post") or jetzt_ms) < min_alter_h * 3600000:
            continue
        g[b["gruppe"]].append(float(b["sek"]))
    a, bb = g["A"], g["B"]
    res = {"n_A": len(a), "n_B": len(bb), "mittel_A": mittel(a), "mittel_B": mittel(bb), "sd_A": sd(a), "sd_B": sd(bb),
           "min_n": min_n, "min_diff_s": min_diff}
    res["diff_B_minus_A"] = (res["mittel_B"] - res["mittel_A"]) if a and bb else None
    if len(a) < min_n or len(bb) < min_n:
        res["urteil"] = "noch kein Ergebnis"
        res["grund"] = f"n A={len(a)}, n B={len(bb)} (je ≥ {min_n} nötig)"
    elif abs(res["diff_B_minus_A"]) < min_diff - 1e-9:   # 2.3 − 2.0 = 0.29999… zählt als 0,3
        res["urteil"] = "kein Unterschied"
        res["grund"] = f"|Ø B − Ø A| = {abs(res['diff_B_minus_A']):.2f} s < {min_diff} s"
    else:
        se = math.sqrt((res["sd_A"] or 0) ** 2 / len(a) + (res["sd_B"] or 0) ** 2 / len(bb))
        res["spanne95"] = 1.96 * se
        if mit_spanne and 1.96 * se >= abs(res["diff_B_minus_A"]):
            # 15.12.2026 (Prüfer wf_30eddd9f-295): bei ±0,56 s Streuung meldet «≥ 0,3 s» allein falsche Treffer (schon die Vorperiode
            # ohne Trendton lag darüber). Ein Urteil braucht zusätzlich eine 95 %-Spanne, die die 0 nicht enthält.
            res["urteil"] = "kein sicherer Unterschied"
            res["grund"] = f"Ø B − Ø A = {res['diff_B_minus_A']:+.2f} s, aber 95 %-Spanne ± {1.96 * se:.2f} s enthält 0"
        else:
            res["urteil"] = "B (Trendton) hält länger" if res["diff_B_minus_A"] > 0 else "A (eigene Musik) hält länger"
            res["grund"] = f"Ø B − Ø A = {res['diff_B_minus_A']:+.2f} s (± {1.96 * se:.2f} s 95 %-Spanne)"
    return res


def vorperiode(tt, start_ms, jetzt_ms=None):
    """Posts der Vorperiode: geplant VOR dem Tor (AB_START), ab VOR_START — gleiche Zuteilung, (fast) ohne Trendton."""
    return auswerten([b for b in tt if (b.get("t_plan") or 0) < start_ms], start_ms=_ms(VOR_START), jetzt_ms=jetzt_ms)


# ------------------------------------------------------------------ Daten
def seed_lesen():
    with open(CSV, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def gruppen_lesen():
    g = {}
    try:
        for z in open(VERLAUF, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) >= 5 and f[4].strip():
                g[f[4].strip()] = (ab_aus_feldern(f), f[3].strip())
    except OSError:
        pass
    return g


def trend_ids():
    s = set()
    try:
        for z in open(TREND, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) >= 5:
                s.add(f[4].strip())
    except OSError:
        pass
    return s


def zuordnung(rows):
    """('tt', videoId) / ('ig', kurzcode) → reel_id; aus post_url + social/_post_adressen.tsv"""
    m = {}
    for r in rows:
        pu = r.get("post_url") or ""
        for v in TT_VID.findall(pu):
            m[("tt", v)] = r["id"]
        for k in IG_KC.findall(pu):
            m[("ig", k)] = r["id"]
    try:
        for z in open(ADRESSEN, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) >= 4:
                for v in TT_VID.findall(f[3]):
                    m.setdefault(("tt", v), f[0])
                for k in IG_KC.findall(f[3]):
                    m.setdefault(("ig", k), f[0])
    except OSError:
        pass
    return m


def metricool(pfad, von):
    import post_adressen_nachtrag as pa   # gleicher Token-/GET-Weg (nur lesen)
    bis = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=1)
    return pa._get(f"v2/analytics/{pfad}", {"from": f"{von}T00:00:00", "to": f"{bis:%Y-%m-%d}T23:59:59", "timezone": "Europe/Zurich"})


def _mc_zeit(d):
    if isinstance(d, dict):
        d = d.get("dateTime") or ""
    t = _ms(str(d)[:19] + ("Z" if len(str(d)) >= 19 and "+" not in str(d)[10:] and "Z" not in str(d) else ""))
    return t


def sammeln():
    rows = seed_lesen()
    plan = {r["id"]: _ms(r.get("posted_at") or "") for r in rows if r.get("id")}
    gruppen, trend, zu = gruppen_lesen(), trend_ids(), zuordnung(rows)
    von = min(VOR_START, AB_START)[:10]   # Vorperiode mitlesen
    tt, ig = [], []
    for p in metricool("posts/tiktok", von):
        rid = zu.get(("tt", str(p.get("videoId") or "")))
        gr = gruppen.get(rid, (None, None))[0] if rid else None
        tt.append({"reel": rid, "gruppe": gr, "sek": p.get("averageTimeWatched"), "aufrufe": p.get("viewCount"),
                   "t_post": _ms(p.get("createTime") or "") or _mc_zeit(p.get("createTime")), "t_plan": plan.get(rid), "trend": rid in trend})
    for p in metricool("reels/instagram", von):
        k = (IG_KC.findall(p.get("url") or "") or [None])[0]
        rid = zu.get(("ig", k)) if k else None
        gr = gruppen.get(rid, (None, None))[0] if rid else None
        ig.append({"reel": rid, "gruppe": gr, "sek": p.get("averageWatchTime"), "aufrufe": p.get("views"),
                   "t_post": _mc_zeit(p.get("publishedAt")), "t_plan": plan.get(rid), "trend": False})
    return tt, ig


def einhaltung(tt, start_ms):
    z = [b for b in tt if b["gruppe"] in ("A", "B") and (b.get("t_plan") or 0) >= start_ms]
    return {"B_mit_Trend": sum(b["gruppe"] == "B" and b["trend"] for b in z), "B_gesamt": sum(b["gruppe"] == "B" for b in z),
            "A_ohne_Trend": sum(b["gruppe"] == "A" and not b["trend"] for b in z), "A_gesamt": sum(b["gruppe"] == "A" for b in z),
            "ohne_Zuordnung": sum(1 for b in tt if not b["reel"] and (b.get("t_post") or 0) >= start_ms)}


def bericht(als_json=False):
    tt, ig = sammeln()
    start = _ms(AB_START)
    # Vorperiode: dieselbe Zuteilung VOR dem Tor (Trendton bei 4 von 55 B-Posts, gemessen 15.12.) = Zufallsabstand der Gruppen ohne Wirkung
    vor = vorperiode(tt, start)
    r = {"ab_start": AB_START, "tiktok": auswerten(tt), "einhaltung_tiktok": einhaltung(tt, start), "placebo_instagram": auswerten(ig),
         "vorperiode_tiktok": vor}
    if als_json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    f = lambda x: "—" if x is None else f"{x:.2f} s"   # noqa: E731
    t, e, p = r["tiktok"], r["einhaltung_tiktok"], r["placebo_instagram"]
    print(f"MUSIK-A/B TikTok (seit {AB_START}, Posts ≥ {MIN_ALTER_H} h): A eigene Musik n={t['n_A']} Ø {f(t['mittel_A'])} · "
          f"B Trendton n={t['n_B']} Ø {f(t['mittel_B'])} → {t['urteil']} ({t['grund']})")
    print(f"  Einhaltung: B mit Trendton {e['B_mit_Trend']}/{e['B_gesamt']} · A ohne Trendton {e['A_ohne_Trend']}/{e['A_gesamt']} · "
          f"TikTok-Posts ohne Reel-Zuordnung {e['ohne_Zuordnung']}")
    print(f"  Placebo Instagram (kein Trendton): A n={p['n_A']} Ø {f(p['mittel_A'])} · B n={p['n_B']} Ø {f(p['mittel_B'])} → {p['urteil']}")
    v = r["vorperiode_tiktok"]
    print(f"  Vorperiode TikTok (ab {VOR_START[:10]}, vor dem Tor, gleiche Zuteilung): A n={v['n_A']} Ø {f(v['mittel_A'])} · B n={v['n_B']} Ø {f(v['mittel_B'])}"
          f" · B − A {f(v['diff_B_minus_A'])} = Abstand OHNE Trendton (zum Vergleich: Wirkung ≈ Abstand jetzt − Abstand Vorperiode)")
    return 0


# ------------------------------------------------------------------ Selbsttest mit Gegenprobe
def _faelle(fn):
    """Fälle gegen eine Auswertungsfunktion → Liste der Abweichungen (leer = grün)."""
    T0 = _ms("2026-12-16T00:00:00Z")
    J = T0 + 30 * 86400000            # «jetzt»: alles alt genug
    def beob(gr, sek, n, plan=T0, post=None):
        return [{"gruppe": gr, "sek": sek, "t_plan": plan, "t_post": post or plan + 3600000} for _ in range(n)]
    abw = []
    def t(name, soll, b, **kw):
        ist = fn(b, jetzt_ms=J, start_ms=T0 - 3600000, **kw)["urteil"]
        if ist != soll:
            abw.append(f"{name}: erwartet {soll!r}, gemessen {ist!r}")
    t("29 je Gruppe = zu wenig", "noch kein Ergebnis", beob("A", 2.0, 29) + beob("B", 3.0, 29))
    t("30 je Gruppe, +0,5 s", "B (Trendton) hält länger", beob("A", 2.0, 30) + beob("B", 2.5, 30))
    t("30 je Gruppe, −0,4 s", "A (eigene Musik) hält länger", beob("A", 2.4, 30) + beob("B", 2.0, 30))
    t("30 je Gruppe, +0,25 s", "kein Unterschied", beob("A", 2.0, 30) + beob("B", 2.25, 30))
    t("genau 0,3 s zählt", "B (Trendton) hält länger", beob("A", 2.0, 30) + beob("B", 2.3, 30))
    t("Mittelwert, nicht Median", "B (Trendton) hält länger", beob("A", 2.0, 30) + beob("B", 2.0, 16) + beob("B", 3.0, 14))
    t("vor AB_START geplant zählt nicht", "noch kein Ergebnis", beob("A", 2.0, 30) + beob("B", 3.0, 30, plan=T0 - 7200000))
    t("zu jung (< 48 h) zählt nicht", "noch kein Ergebnis", beob("A", 2.0, 30) + beob("B", 3.0, 30, post=J - 3600000))
    t("ohne Gruppe/kaputte Sehdauer zählt nicht", "noch kein Ergebnis",
      beob("A", 2.0, 30) + beob("B", 3.0, 29) + beob(None, 3.0, 5) + beob("B", 0, 3) + beob("B", None, 3))
    # 15.12.: Streuung — +0,35 s bei Werten 1/3 (sd ≈ 1) und n = 30 → Spanne ± 0,51 s enthält 0
    t("Streuung: +0,35 s ist nicht sicher", "kein sicherer Unterschied",
      [{"gruppe": "A", "sek": 1.0 + 2 * (i % 2), "t_plan": T0, "t_post": T0 + 3600000} for i in range(30)]
      + [{"gruppe": "B", "sek": 1.35 + 2 * (i % 2), "t_plan": T0, "t_post": T0 + 3600000} for i in range(30)])
    return abw


def _vorperiode_faelle(fn):
    """Vorperiode: nur Posts VOR dem Tor und ab VOR_START zählen."""
    vs, tor = _ms(VOR_START), _ms("2026-12-15T21:00:00Z")
    b = ([{"gruppe": "A", "sek": 2.0, "t_plan": vs + 86400000, "t_post": vs + 90000000} for _ in range(3)]
         + [{"gruppe": "A", "sek": 9.0, "t_plan": tor + 3600000, "t_post": tor + 7200000} for _ in range(5)]     # nach dem Tor: zählt nicht
         + [{"gruppe": "A", "sek": 9.0, "t_plan": vs - 86400000, "t_post": vs - 80000000} for _ in range(5)])   # vor VOR_START: zählt nicht
    r = fn(b, tor, tor + 30 * 86400000)
    return [] if (r["n_A"] == 3 and abs((r["mittel_A"] or 0) - 2.0) < 1e-9) else [f"Vorperiode: n_A={r['n_A']} Ø {r['mittel_A']} (soll 3 / 2.00)"]


def _poster_verdrahtung(quelle):
    """Der Poster muss Gruppe ≠ B vor dem Trendton-Aufruf abfangen."""
    i_tor, i_track = quelle.find("_abGruppe !== 'B'"), quelle.find("trendTrack({")
    return i_tor > 0 and i_track > 0 and i_tor < i_track and "gruppeAusVerlauf(" in quelle


def selbsttest():
    fehler = []
    abw = _faelle(auswerten)
    fehler += abw
    fehler += _vorperiode_faelle(vorperiode)
    for name, fn in {"Vorperiode ohne Torfilter": lambda tt, st, j: auswerten(tt, start_ms=_ms(VOR_START), jetzt_ms=j),
                     "Vorperiode ohne VOR_START": lambda tt, st, j: auswerten([b for b in tt if (b.get("t_plan") or 0) < st], start_ms=0, jetzt_ms=j)}.items():
        if not _vorperiode_faelle(fn):
            fehler.append(f"Gegenprobe: Mutant «{name}» bleibt grün")
    # Gegenprobe: jeder Mutant der Regel muss mindestens einen Fall rot machen
    mutanten = {
        "n ≥ 29 statt 30": lambda b, **kw: auswerten(b, min_n=29, **kw),
        "Unterschied ≥ 0,2 s statt 0,3": lambda b, **kw: auswerten(b, min_diff=0.2, **kw),
        "Unterschied ≥ 0,31 s": lambda b, **kw: auswerten(b, min_diff=0.31, **kw),
        "ohne Altersfilter": lambda b, **kw: auswerten(b, min_alter_h=0, **kw),
        "ohne Startfilter": lambda b, **kw: auswerten(b, **{**kw, "start_ms": 0}),
        "Median statt Mittel": lambda b, **kw: _median_mutant(b, **kw),
        "ohne 95 %-Spanne": lambda b, **kw: auswerten(b, mit_spanne=False, **kw),
    }
    rot = {}
    for name, fn in mutanten.items():
        rot[name] = len(_faelle(fn))
        if rot[name] == 0:
            fehler.append(f"Gegenprobe: Mutant «{name}» bleibt grün")
    # Verdrahtung Poster (+ Mutant: Tor entfernt)
    try:
        q = open(POSTER, encoding="utf-8").read()
        if not _poster_verdrahtung(q):
            fehler.append("Poster: A/B-Tor fehlt oder steht nach trendTrack")
        if _poster_verdrahtung(q.replace("_abGruppe !== 'B'", "true")):
            fehler.append("Gegenprobe Poster: Tor entfernt, Prüfung bleibt grün")
    except OSError:
        fehler.append("Poster nicht lesbar")
    # Zuteilung auf den echten Verlauf: beide Gruppen vertreten, je Warengruppe mit ≥ 10 Reels 25–75 % B
    g = gruppen_lesen()
    je = {}
    for gr, wg in g.values():
        if gr:
            je.setdefault(wg, []).append(gr)
    schief = [f"{wg} {l.count('B')}/{len(l)}" for wg, l in je.items() if len(l) >= 10 and not 0.25 <= l.count("B") / len(l) <= 0.75]
    if schief:
        fehler.append("Zuteilung schief: " + ", ".join(schief))
    gesamt = [gr for gr, _ in g.values() if gr]
    info = f"Verlauf {len(gesamt)} Reels: A {gesamt.count('A')} / B {gesamt.count('B')}; Mutanten rot: " + ", ".join(f"{k} ({v})" for k, v in rot.items())
    print(("musik_ab_auswertung Selbsttest ROT:\n  " + "\n  ".join(fehler)) if fehler else f"musik_ab_auswertung Selbsttest grün (9 Fälle, 6 Mutanten rot, Poster-Tor + Gegenprobe, Zuteilung) — {info}")
    return 1 if fehler else 0


def _median_mutant(b, **kw):
    global mittel
    alt = mittel
    mittel = lambda xs: sorted(xs)[len(xs) // 2] if xs else None   # noqa: E731
    try:
        return auswerten(b, **kw)
    finally:
        mittel = alt


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    sys.exit(bericht(als_json="--json" in sys.argv))
