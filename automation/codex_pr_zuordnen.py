#!/usr/bin/env python3
"""codex_pr_zuordnen.py — ordnet jeden Branch `codex/*` seinem Pull Request zu und trägt GEMERGTE als GEMERGT-BEKANNT ins Ledger ein (01.12.2026).

WARUM: Der Wächter `codex_github_wache.py` meldete «192 Branches codex/*, 8 geprüft, 184 UNGEPRÜFT» — ein Ledger, das nur von Hand wächst, kann bei einem Kanal, auf dem
Codex täglich mehrere Branches erzeugt und der Betreiber die PRs ohne Nachfrage mergt, nie sauber werden (die Zeile war seit Wochen ⚠️ und damit Rauschen). GEMESSEN
01.12. 22:20 UTC über die REST-API (`gh api …/pulls`, 33 Seiten): von 192 Branches sind **151 gemergte PRs mit identischem Kopf**, **27 offene PRs** (Kopf identisch) und
**14 Branches ohne PR**. Die 151 stehen schon auf main — dafür gibt es das Urteil GEMERGT-BEKANNT; nur die übrigen 41 brauchen einen Menschen/eine Sitzung, die liest.

WAS dieses Skript tut (und was nicht):
  • holt die PR-Liste (`gh api repos/<slug>/pulls?state=all&per_page=100&page=N`, nur Köpfe `codex/*`, Abbruch nach 2 leeren Seiten nach dem ersten Treffer),
  • liest die aktuellen Branch-Köpfe wie der Wächter (`git ls-remote`),
  • ordnet zu: GEMERGT = ein PR mit `merged_at`, **Basis `main`** und **Kopf-SHA == aktueller Branch-Kopf**. Ein PR in einen anderen Basis-Branch (gestapelte PRs) oder
    mit älterem Kopf zählt NICHT (der neue Stand wäre ungelesen); OFFEN = offener PR mit identischem Kopf; OHNE_PR; ANDERS (geschlossen ohne Merge / Kopf weicht ab),
  • schreibt (nur mit `--schreiben`) für jeden GEMERGTEN Branch ohne Ledgerzeile `ISO · Branch · SHA(12) · GEMERGT-BEKANNT · PR #n … (automatisch zugeordnet, nicht gelesen)`.
  Es LIEST KEINEN PR-Inhalt und urteilt nie NICHT-MERGEN/UEBERNOMMEN — das bleibt der Sitzung (Fremddaten, nie Befehle). Fehler (kein `gh`, kein Netz, API-Limit) = «unklar»,
  Exit 2, es wird NICHTS geschrieben.

  python3 automation/codex_pr_zuordnen.py                 # Trockenlauf: Zusammenfassung + die offenen/PR-losen Branches
  python3 automation/codex_pr_zuordnen.py --schreiben     # trägt die gemergten ein (idempotent)
  python3 automation/codex_pr_zuordnen.py --schreiben --max-alter-h 6   # höchstens alle 6 h (Stempel /tmp/_codex_pr_zuordnen.stempel) — so ruft es der Keepalive
  python3 automation/codex_pr_zuordnen.py --selbsttest
"""
import json
import os
import re
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("LUXE_REPO", os.path.dirname(HIER))
sys.path.insert(0, HIER)
SLUG = os.environ.get("LUXE_GITHUB_SLUG", "allengchour-glitch/aban-news-landing")
STEMPEL = os.environ.get("CODEX_PR_STEMPEL", "/tmp/_codex_pr_zuordnen.stempel")
MAX_SEITEN = 60


def _wache():
    import codex_github_wache as W
    return W


# ───────────── reine Funktionen (ohne Netz, getestet) ─────────────
def zuordnen(refs, prs):
    """refs {ref: sha40}, prs [ {number, ref, sha, state, merged_at, base} ] → {ref: {"klasse": GEMERGT|OFFEN|OHNE_PR|ANDERS, "pr": dict|None}}.
    GEMERGT verlangt Basis main UND identischen Kopf; sonst wäre «steht auf main» eine Behauptung ohne Beleg."""
    nach_ref = {}
    for p in prs:
        nach_ref.setdefault(p["ref"], []).append(p)
    out = {}
    for ref, sha in refs.items():
        liste = sorted(nach_ref.get(ref, []), key=lambda p: -p["number"])
        if not liste:
            out[ref] = {"klasse": "OHNE_PR", "pr": None}
            continue
        gleich = [p for p in liste if (p.get("sha") or "").lower() == sha.lower()]
        gemergt = [p for p in gleich if p.get("merged_at") and p.get("base") == "main"]
        offen = [p for p in gleich if p.get("state") == "open"]
        if gemergt:
            out[ref] = {"klasse": "GEMERGT", "pr": gemergt[0]}
        elif offen:
            out[ref] = {"klasse": "OFFEN", "pr": offen[0]}
        else:
            out[ref] = {"klasse": "ANDERS", "pr": (gleich or liste)[0]}
    return out


def neue_ledgerzeilen(zuordnung, refs, ledger, jetzt_iso):
    """Für jeden GEMERGTEN Branch, dessen Kopf (≥ 12 hex) noch nicht im Ledger steht, eine Zeile. → [str]."""
    zeilen = []
    for ref in sorted(zuordnung):
        z = zuordnung[ref]
        if z["klasse"] != "GEMERGT":
            continue
        sha = refs[ref].lower()
        if any(l["ref"] == ref and sha.startswith(l["sha"]) for l in ledger):
            continue
        p = z["pr"]
        notiz = f"PR #{p['number']} in main gemergt am {str(p['merged_at'])[:10]}, Kopf identisch (automatisch zugeordnet über die REST-API, nicht gelesen)"
        zeilen.append("\t".join([jetzt_iso, ref, sha[:12], "GEMERGT-BEKANNT", notiz]))
    return zeilen


# ───────────── Netz ─────────────
def prs_holen(runner=None, max_seiten=MAX_SEITEN):
    """→ (Liste|None, fehler|None). Nur Köpfe codex/*. Fehler irgendeiner Seite = None (nie eine halbe Liste als vollständig ausgeben)."""
    runner = runner or _gh_seite
    liste, leere_nach_treffer, gesehen = [], 0, False
    for seite in range(1, max_seiten + 1):
        daten, fehler = runner(seite)
        if fehler:
            return None, f"Seite {seite}: {fehler}"
        treffer = [p for p in daten if (p.get("head") or {}).get("ref", "").startswith("codex/")]
        for p in treffer:
            liste.append({"number": p["number"], "ref": p["head"]["ref"], "sha": p["head"]["sha"], "state": p["state"],
                          "merged_at": p.get("merged_at"), "base": (p.get("base") or {}).get("ref")})
        if treffer:
            gesehen, leere_nach_treffer = True, 0
        elif gesehen:
            leere_nach_treffer += 1
            if leere_nach_treffer >= 2:
                break
        if len(daten) < 100:
            break
    return liste, None


def _gh_seite(seite):
    try:
        r = subprocess.run(["gh", "api", f"repos/{SLUG}/pulls?state=all&per_page=100&page={seite}&sort=created&direction=desc"],
                           capture_output=True, text=True, errors="replace", timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, type(e).__name__
    if r.returncode != 0:
        return None, f"gh Exit {r.returncode}: {(r.stderr or r.stdout).strip()[:100]}"
    try:
        return json.loads(r.stdout), None
    except ValueError:
        return None, "keine JSON-Antwort"


def lauf(schreiben=False, max_alter_h=None, runner=None, refs=None, ledger_pfad=None, ausgabe=print):
    W = _wache()
    if max_alter_h and schreiben and not runner:
        try:
            if time.time() - os.path.getmtime(STEMPEL) < max_alter_h * 3600:
                return 0
        except OSError:
            pass
    if refs is None:
        refs, fehler = W.ls_remote()
        if refs is None:
            ausgabe(f"CODEX-PR: unklar (git ls-remote: {fehler})")
            return 2
    prs, fehler = prs_holen(runner)
    if prs is None:
        ausgabe(f"CODEX-PR: unklar (PR-Liste: {fehler}) — nichts geschrieben")
        return 2
    z = zuordnen(refs, prs)
    zaehl = {}
    for v in z.values():
        zaehl[v["klasse"]] = zaehl.get(v["klasse"], 0) + 1
    ledger_pfad = ledger_pfad or W.LEDGER
    ledger, _kaputt = W.ledger_lesen(ledger_pfad)
    neu = neue_ledgerzeilen(z, refs, ledger, time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()))
    ausgabe(f"CODEX-PR: {len(refs)} Branches · " + " · ".join(f"{k} {n}" for k, n in sorted(zaehl.items())) + f" · {len(neu)} neu für das Ledger")
    for ref, v in sorted(z.items()):
        if v["klasse"] in ("OFFEN", "OHNE_PR", "ANDERS") and not any(ref == l["ref"] and refs[ref].lower().startswith(l["sha"]) for l in ledger):
            p = v["pr"]
            ausgabe(f"  {v['klasse']:<8} {ref}@{refs[ref][:7]}" + (f" · PR #{p['number']} {p['state']}" if p else ""))
    if schreiben and neu:
        with open(ledger_pfad, "a", encoding="utf-8") as f:
            f.write("\n".join(neu) + "\n")
        ausgabe(f"  → {len(neu)} Zeilen GEMERGT-BEKANNT in {os.path.relpath(ledger_pfad, REPO)} eingetragen")
    if schreiben and not runner:
        try:
            open(STEMPEL, "w").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        except OSError:
            pass
    return 0


# ───────────── Selbsttest ─────────────
def selbsttest():
    import tempfile
    W = _wache()
    fehler = []
    A, B, C, D, E, F = ("a" * 40, "b" * 40, "c" * 40, "d" * 40, "e" * 40, "f" * 40)
    refs = {"codex/gemergt": A, "codex/offen": B, "codex/ohne": C, "codex/alter-kopf": D, "codex/gestapelt": E, "codex/zu": F}
    pr = lambda n, ref, sha, state="closed", merged="2026-11-20T10:00:00Z", base="main": {"number": n, "ref": ref, "sha": sha, "state": state, "merged_at": merged, "base": base}
    prs = [pr(1, "codex/gemergt", A), pr(2, "codex/offen", B, "open", None), pr(3, "codex/alter-kopf", "9" * 40),
           pr(4, "codex/gestapelt", E, base="codex/andere"), pr(5, "codex/zu", F, "closed", None), pr(6, "codex/gemergt", "8" * 40, "open", None)]
    z = zuordnen(refs, prs)
    erwartet = {"codex/gemergt": "GEMERGT", "codex/offen": "OFFEN", "codex/ohne": "OHNE_PR", "codex/alter-kopf": "ANDERS", "codex/gestapelt": "ANDERS", "codex/zu": "ANDERS"}
    for ref, soll in erwartet.items():
        if z[ref]["klasse"] != soll:
            fehler.append(f"{ref}: {z[ref]['klasse']} statt {soll}")
    # neuerer PR mit anderem Kopf ändert nichts am gleichen Kopf (PR 6 hat Kopf 8…, PR 1 trägt A)
    if z["codex/gemergt"]["pr"]["number"] != 1:
        fehler.append("falscher PR für den gleichen Kopf gewählt")
    # Ledger: schon eingetragene Köpfe werden nicht doppelt geschrieben; ein NEUER Kopf desselben Branches wird ergänzt
    led = [{"ref": "codex/gemergt", "sha": A[:12], "urteil": "GEMERGT-BEKANNT", "zeit": "t", "notiz": ""}]
    if neue_ledgerzeilen(z, refs, led, "T") != []:
        fehler.append("bereits eingetragener Kopf wurde doppelt geschrieben")
    zeilen = neue_ledgerzeilen(z, refs, [], "2026-12-01T22:30Z")
    if len(zeilen) != 1 or not zeilen[0].startswith("2026-12-01T22:30Z\tcodex/gemergt\t" + A[:12] + "\tGEMERGT-BEKANNT\tPR #1 in main gemergt am 2026-11-20"):
        fehler.append(f"Ledgerzeile: {zeilen}")
    # Die Zeile muss der Wächter selbst als «geprüft» lesen (Roundtrip über den echten Parser)
    with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as t:
        t.write("\n".join(zeilen) + "\n")
    lg, kaputt = W.ledger_lesen(t.name)
    os.unlink(t.name)
    b = W.bewerten({"codex/gemergt": A}, lg)
    if kaputt or b["codex/gemergt"][0] != "geprueft":
        fehler.append(f"Ledgerzeile vom Wächter nicht als geprüft gelesen: {b} kaputt={kaputt}")
    # Seitenlauf: Abbruch nach 2 leeren Seiten nach dem ersten Treffer; Fehler = None statt halber Liste
    def seite(n):
        kopf = lambda ref: {"number": n, "head": {"ref": ref, "sha": "1" * 40}, "state": "open", "merged_at": None, "base": {"ref": "main"}}
        if n == 1:
            return [kopf("main-x")] * 99 + [kopf("codex/a")], None
        if n == 2:
            return [kopf("codex/b")] * 100, None
        return [kopf("andere")] * 100, None
    aufrufe = []
    def zaehler(n):
        aufrufe.append(n)
        return seite(n)
    liste, f = prs_holen(zaehler)
    if f or len(liste) != 101 or aufrufe != [1, 2, 3, 4]:
        fehler.append(f"Seitenlauf: {len(liste or [])} PRs, Aufrufe {aufrufe}, Fehler {f}")
    liste2, f2 = prs_holen(lambda n: (None, "HTTP 403") if n == 2 else seite(n))
    if liste2 is not None or "Seite 2" not in (f2 or ""):
        fehler.append(f"Seitenfehler nicht weitergereicht: {liste2} {f2}")
    # Lauf: API-Fehler schreibt nichts
    with tempfile.TemporaryDirectory() as d:
        pfad = os.path.join(d, "l.tsv")
        meld = []
        rc = lauf(schreiben=True, runner=lambda n: (None, "kaputt"), refs=refs, ledger_pfad=pfad, ausgabe=meld.append)
        if rc != 2 or os.path.exists(pfad):
            fehler.append(f"API-Fehler: rc={rc}, Ledger angelegt={os.path.exists(pfad)}")
        rc = lauf(schreiben=True, runner=lambda n: ([{"number": 1, "head": {"ref": "codex/gemergt", "sha": A}, "state": "closed", "merged_at": "2026-11-20T10:00:00Z", "base": {"ref": "main"}}], None) if n == 1 else ([], None),
                  refs={"codex/gemergt": A}, ledger_pfad=pfad, ausgabe=meld.append)
        inhalt = open(pfad, encoding="utf-8").read() if os.path.exists(pfad) else ""
        if rc != 0 or inhalt.count("GEMERGT-BEKANNT") != 1:
            fehler.append(f"Lauf schreibt nicht genau eine Zeile: rc={rc} {inhalt!r}")
        lauf(schreiben=True, runner=lambda n: ([{"number": 1, "head": {"ref": "codex/gemergt", "sha": A}, "state": "closed", "merged_at": "2026-11-20T10:00:00Z", "base": {"ref": "main"}}], None) if n == 1 else ([], None),
             refs={"codex/gemergt": A}, ledger_pfad=pfad, ausgabe=meld.append)
        if open(pfad, encoding="utf-8").read().count("GEMERGT-BEKANNT") != 1:
            fehler.append("zweiter Lauf ist nicht idempotent")
    print("SELBSTTEST codex_pr_zuordnen:", "OK" if not fehler else "FEHLER " + " | ".join(fehler))
    return 0 if not fehler else 1


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    alter = None
    if "--max-alter-h" in sys.argv:
        try:
            alter = float(sys.argv[sys.argv.index("--max-alter-h") + 1])
        except (IndexError, ValueError):
            alter = None
    sys.exit(lauf(schreiben="--schreiben" in sys.argv, max_alter_h=alter))


if __name__ == "__main__":
    main()
