#!/usr/bin/env python3
"""social_tor.py — Zwilling von automation/lib/social_tor.mjs (22.12.2026). Regel: automation/data/social_tor.json.
  python3 automation/social_tor.py --selbsttest     Kanarien + Gleichlauf mit der JS-Fassung"""
import json, os, re, subprocess, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import klingenregel as K  # noqa: E402

REGEL = json.load(open(os.path.join(HIER, "data", "social_tor.json"), encoding="utf-8"))


def _bauen(liste):
    return [(x["grund"], re.compile(x["muster"], re.I), re.compile(x["ausser"], re.I) if x.get("ausser") else None) for x in liste]


TEXT, TITEL, TAGS = _bauen(REGEL["text"]), _bauen(REGEL["titel"]), set(REGEL["tags"])


def kandidaten(row):
    cap = str(row.get("caption") or row.get("text") or "").replace("⏎", "\n")
    aus = re.findall(r"«([^»]{3,160})»", cap)
    aus += [z.strip() for z in cap.split("\n") if z.strip() and not z.strip().startswith("#")][:2]
    aus += [row.get("titel"), row.get("title")]
    slugs = [row.get("handle"), row.get("id"), row.get("slug"), *str(row.get("produkte") or "").split(),
             *re.findall(r"/products/([a-z0-9][a-z0-9-]*)", cap)]
    for s in slugs:
        if s:
            aus.append(re.sub(r"[-_]+", " ", re.sub(r"^(?:bildreel|cjreel|story|ki|kimi|img|clip|post|auto)-", "", str(s))))
    return [str(a) for a in aus if a]


def social_tor(row):
    """'' (erlaubt) oder Grund."""
    tags = row.get("tags") or []
    if isinstance(tags, str):
        tags = re.split(r"[,\s]+", tags)
    for t in (str(x).lower() for x in tags):
        if t in TAGS or t.endswith("-nicht-bewerben"):
            return "tag:" + t
    kand = kandidaten(row)
    alles = "\n".join([str(row.get("caption") or row.get("text") or ""), *kand])
    for grund, rx, aus in TEXT:
        if rx.search(alles) and not (aus and aus.search(alles)):
            return grund
    for k in kand:
        for grund, rx, aus in TITEL:
            if rx.search(k) and not (aus and aus.search(k)):
                return grund
        if K.ist_handklinge(k):
            return "klinge"
    return ""


def selbsttest():
    fehler = []
    faelle = [(t, c, True) for t, c in REGEL["kanarien_ja"]] + [(t, c, False) for t, c in REGEL["kanarien_nein"]]
    for t, c, soll in faelle:
        if bool(social_tor({"titel": t, "caption": c})) != soll:
            fehler.append(f"{'nicht gesperrt' if soll else 'faelschlich gesperrt'}: {t or c.splitlines()[0]}")
    # Gleichlauf mit JS: gleicher Grund je Fall, dazu alle Titel aus der Reel-Queue
    import csv
    rows = [{"titel": t, "caption": c} for t, c, _ in faelle]
    rows += [{"id": r.get("id"), "caption": r.get("caption")} for r in csv.DictReader(open(os.path.join(HIER, "reels_seed.csv"), encoding="utf-8"))]
    js = ("import {socialTor} from './lib/social_tor.mjs';import fs from 'fs';"
          "console.log(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(r=>socialTor(r))))")
    r = subprocess.run([os.environ.get("NODE", "/opt/node22/bin/node"), "--input-type=module", "-e", js], cwd=HIER,
                       input=json.dumps(rows), capture_output=True, text=True, timeout=300)
    if r.returncode:
        fehler.append("JS-Lauf gescheitert: " + r.stderr[-300:])
    else:
        for row, a, b in zip(rows, [social_tor(x) for x in rows], json.loads(r.stdout)):
            if a != b:
                fehler.append(f"Gleichlauf: py={a!r} js={b!r} {str(row.get('titel') or row.get('id'))[:60]}")
    for f in fehler[:20]:
        print("✗", f)
    print(f"SOCIAL-TOR (py) {'ROT' if fehler else 'OK'} · {len(faelle)} Kanarien · Gleichlauf {len(rows)} Zeilen · {len(fehler)} Fehler")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(selbsttest())
