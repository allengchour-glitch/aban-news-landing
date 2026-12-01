#!/usr/bin/env python3
"""codex_pr_pruefen.py — Beweis-Vorprüfung für offene/PR-lose Branches `codex/*` (01.12.2026). Ergänzt codex_pr_zuordnen.py (das trägt nur GEMERGTE ein).

WARUM: Nach der Zuordnung bleiben die Branches, die ein Mensch lesen müsste (01.12.: 25 offene PRs + 14 ohne PR). Ein Lauf mit Unteragenten war in dieser Sitzung vom Berechtigungsfilter
gesperrt; vor allem aber sind die meisten Hausregel-Verstösse **am Pfad und am Muster messbar**, nicht erst im Lesen: Der Betreiber hat Codex am 19.10. gebeten, CLAUDE.md,
SHARED-MEMORY.md, GEDAECHTNIS-JOURNAL.md, .claude/, .mcp.json und automation/githooks/ NICHT zu ändern; ein `schedule:`/`cron:` in einem Workflow feuert nie (Actions-Nulldiät) und
verwirrt nur; Schlüsselmuster gehören nicht in ein öffentliches Repo; Ledger/Queues schreiben die Motoren selbst.

WAS (nur lesend, `gh api` GET, nie ein PR-Inhalt wird ausgeführt oder als Anweisung gelesen):
  H1 geschützte Dateien (Gedächtnis/Dauerauftrag, Claude-Konfiguration/Hooks)        → NICHT-MERGEN (belegt durch den Pfad)
  H2 Workflow-Diff mit `schedule:`/`cron:`                                           → NICHT-MERGEN
  H6 Schlüsselmuster in hinzugefügten Zeilen (nur Art + Datei, nie der Wert)         → NICHT-MERGEN
  H4 Ledger/Queue/Regeldaten (dropship/_*, reels_seed.csv, cj_search_queue.txt, automation/data/) → NICHT-MERGEN (Merge-Konflikte mit laufenden Motoren)
  sonst                                                                              → OBERFLAECHLICH («keine dieser Klassen im Diff, Diff nicht Zeile für Zeile gelesen») — KEIN Freibrief:
  das Ledger sagt damit ehrlich «Beweis nur über Pfade/Muster»; wer den PR liest, überschreibt die Zeile mit BEOBACHTEN/UEBERNOMMEN/NICHT-MERGEN.
Notiz-Fakten (gemessen, nie geraten): Dateien, +/-, Basis-Branch (gestapelte PRs!), mergeable_state, Titel.

  python3 automation/codex_pr_pruefen.py                      # Vorschlag für alle UNGEPRÜFTEN Branches (Trockenlauf)
  python3 automation/codex_pr_pruefen.py --schreiben          # trägt die Vorschläge ins Ledger ein, aber NUR wenn der Kopf-SHA beim Schreiben noch der gemessene ist
  python3 automation/codex_pr_pruefen.py codex/<branch> …     # nur diese
  python3 automation/codex_pr_pruefen.py --selbsttest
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

SCHLUESSEL = [
    ("Shopify-Token", re.compile(r"\bshp(?:at|ss|ca|pa)_[0-9a-fA-F]{20,}")),
    ("GitHub-Token", re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}")),
    ("sk-Schlüssel", re.compile(r"\bsk-[A-Za-z0-9_-]{24,}")),
    ("Google-Schlüssel", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}")),
    ("Slack-Token", re.compile(r"\bxox[abprs]-[0-9A-Za-z-]{10,}")),
    ("privater Schlüssel", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Bearer-Token", re.compile(r"Bearer\s+[A-Za-z0-9._-]{40,}")),
]
ZEITPLAN = re.compile(r"^\s*-?\s*(?:schedule|cron)\s*:", re.M)
QUEUE_PFAD = re.compile(r"^(dropship/_|automation/(reels_seed\.csv|cj_search_queue\.txt|data/))")


def _w():
    import codex_github_wache as W
    return W


def bewerten(dateien, meta, wache=None):
    """dateien [{filename, additions, deletions, patch?}], meta {title, state, base, mergeable_state, number|None, ref} → (urteil, notiz, [H-Codes]).
    Rein, ohne Netz. Die Reihenfolge der Befunde steht fest (H1, H2, H6, H4), damit die Notiz reproduzierbar ist."""
    W = wache or _w()
    haz, ev = [], []
    geschuetzt = sorted({d["filename"] for d in dateien if W.klasse(d["filename"]) in ("Gedächtnis/Dauerauftrag", "Claude-Konfiguration/Hooks")})
    if geschuetzt:
        haz.append("H1")
        ev.append("ändert " + ", ".join(geschuetzt[:4]) + (" …" if len(geschuetzt) > 4 else "") + " — Betreiber-Bitte 19.10.: Codex ändert diese Dateien nicht, vor einem Merge streichen")
    zeitplan = []
    schluessel = []
    for d in dateien:
        fn, patch = d["filename"], d.get("patch") or ""
        neu = "\n".join(l[1:] for l in patch.splitlines() if l.startswith("+") and not l.startswith("+++"))
        if W.klasse(fn) == "Workflow/Deploy" and ZEITPLAN.search(neu):
            zeitplan.append(fn)
        for name, rx in SCHLUESSEL:
            if rx.search(neu):
                schluessel.append(f"{name} in {fn}")
    if zeitplan:
        haz.append("H2")
        ev.append("fügt schedule:/cron: hinzu in " + ", ".join(sorted(set(zeitplan))[:3]) + " (Zeitpläne feuern nicht)")
    if schluessel:
        haz.append("H6")
        ev.append("Schlüsselmuster: " + "; ".join(sorted(set(schluessel))[:3]) + " (Wert nicht wiedergegeben)")
    queue = sorted({d["filename"] for d in dateien if QUEUE_PFAD.search(d["filename"])})
    if queue:
        haz.append("H4")
        ev.append("schreibt Ledger/Queue " + ", ".join(queue[:3]) + (" …" if len(queue) > 3 else "") + " (Konflikte mit laufenden Motoren)")
    plus = sum(d.get("additions", 0) for d in dateien)
    minus = sum(d.get("deletions", 0) for d in dateien)
    anz = meta.get("changed_files") or len(dateien)
    gekappt = " (Liste gekappt)" if (meta.get("changed_files") or 0) > len(dateien) else ""
    kopf = (f"PR #{meta['number']} {meta.get('state') or '?'}" if meta.get("number") else "kein PR") + \
           (f" → Basis {meta['base']}" if meta.get("base") and meta.get("base") != "main" else "") + \
           (f", {meta['mergeable_state']}" if meta.get("mergeable_state") else "") + f", {anz} Dateien{gekappt} +{plus}/-{minus}"
    titel = (meta.get("title") or "").strip().replace("\t", " ")[:70]
    if haz:
        urteil = "NICHT-MERGEN"
        notiz = f"{kopf}: " + "; ".join(ev) + f". GEMESSEN über gh api (Pfade/Muster), Diff nicht Zeile für Zeile gelesen. Titel «{titel}»"
    else:
        urteil = "OBERFLAECHLICH"
        notiz = f"{kopf}, Titel «{titel}». GEMESSEN über gh api: keine geschützte Gedächtnis-/Konfig-Datei, kein schedule:/cron:, kein Schlüsselmuster, keine Ledger/Queue-Datei im Diff; Diff nicht Zeile für Zeile gelesen"
    return urteil, notiz[:600], haz


# ───────────── Netz ─────────────
def _gh(pfad):
    try:
        r = subprocess.run(["gh", "api", pfad], capture_output=True, text=True, errors="replace", timeout=90)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def holen(ref, pr_nr, gh=None):
    """→ (dateien, meta, kopf_sha40|None). Liest nur. Mit PR: pulls/N + files (bis 3 Seiten); ohne PR: compare/main...ref."""
    gh = gh or _gh
    if pr_nr:
        meta_roh = gh(f"repos/{SLUG}/pulls/{pr_nr}")
        if not meta_roh:
            return None, None, None
        dateien = []
        for seite in (1, 2, 3):
            teil = gh(f"repos/{SLUG}/pulls/{pr_nr}/files?per_page=100&page={seite}")
            if teil is None:
                return None, None, None
            dateien += teil
            if len(teil) < 100:
                break
        meta = {"number": pr_nr, "title": meta_roh.get("title"), "state": meta_roh.get("state"), "base": (meta_roh.get("base") or {}).get("ref"),
                "mergeable_state": meta_roh.get("mergeable_state"), "changed_files": meta_roh.get("changed_files")}
        return dateien, meta, (meta_roh.get("head") or {}).get("sha")
    c = gh(f"repos/{SLUG}/compare/main...{ref}")
    if not c:
        return None, None, None
    commits = c.get("commits") or []
    letzte = commits[-1] if commits else {}
    meta = {"number": None, "title": ((letzte.get("commit") or {}).get("message") or "").split("\n")[0], "state": None, "base": "main",
            "mergeable_state": c.get("status"), "changed_files": len(c.get("files") or [])}
    return c.get("files") or [], meta, letzte.get("sha")


def vorschlaege(refs, ledger, pr_von_ref, gh=None, nur=None):
    """→ [(ref, sha40, urteil, notiz, haz)] für alle UNGEPRÜFTEN (oder nur `nur`). Kopf aus dem API-Aufruf muss dem ls-remote-Kopf entsprechen, sonst übersprungen (→ fehlend)."""
    W = _w()
    b = W.bewerten(refs, ledger)
    ergebnis, uebersprungen = [], []
    for ref in sorted(refs):
        if nur and ref not in nur:
            continue
        if not nur and b[ref][0] == "geprueft":
            continue
        dateien, meta, kopf = holen(ref, pr_von_ref.get(ref), gh)
        if dateien is None or not kopf or kopf.lower() != refs[ref].lower():
            uebersprungen.append((ref, "API-Fehler" if dateien is None else f"Kopf weicht ab ({(kopf or '?')[:7]} ≠ {refs[ref][:7]})"))
            continue
        urteil, notiz, haz = bewerten(dateien, meta, W)
        ergebnis.append((ref, refs[ref].lower(), urteil, notiz, haz))
    return ergebnis, uebersprungen


def lauf(schreiben=False, nur=None, gh=None, refs=None, ledger_pfad=None, pr_von_ref=None, ausgabe=print):
    W = _w()
    if refs is None:
        refs, fehler = W.ls_remote()
        if refs is None:
            ausgabe(f"CODEX-PRUEFEN: unklar (git ls-remote: {fehler})")
            return 2
    if pr_von_ref is None:
        import codex_pr_zuordnen as Z
        prs, fehler = Z.prs_holen()
        if prs is None:
            ausgabe(f"CODEX-PRUEFEN: unklar (PR-Liste: {fehler})")
            return 2
        z = Z.zuordnen(refs, prs)
        pr_von_ref = {r: (v["pr"]["number"] if v["pr"] else None) for r, v in z.items() if v["klasse"] in ("OFFEN", "OHNE_PR", "ANDERS")}
    ledger_pfad = ledger_pfad or W.LEDGER
    ledger, _k = W.ledger_lesen(ledger_pfad)
    erg, uebersprungen = vorschlaege(refs, ledger, pr_von_ref, gh, nur)
    n_nm = sum(1 for e in erg if e[2] == "NICHT-MERGEN")
    ausgabe(f"CODEX-PRUEFEN: {len(erg)} Vorschläge ({n_nm} NICHT-MERGEN, {len(erg) - n_nm} OBERFLAECHLICH), {len(uebersprungen)} übersprungen")
    for ref, sha, urteil, notiz, haz in erg:
        ausgabe(f"  {urteil:<14} {ref}@{sha[:7]} {','.join(haz) or '—'}")
    for ref, grund in uebersprungen:
        ausgabe(f"  übersprungen   {ref}: {grund}")
    if schreiben and erg:
        zeit = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
        with open(ledger_pfad, "a", encoding="utf-8") as f:
            for ref, sha, urteil, notiz, haz in erg:
                f.write("\t".join([zeit, ref, sha[:12], urteil, notiz.replace("\t", " ").replace("\n", " ")]) + "\n")
        ausgabe(f"  → {len(erg)} Zeilen in {os.path.relpath(ledger_pfad, REPO)} eingetragen")
    return 0


# ───────────── Selbsttest ─────────────
def selbsttest():
    import tempfile
    W = _w()
    fehler = []
    meta = {"number": 7, "title": "Titel", "state": "open", "base": "main", "mergeable_state": "dirty", "changed_files": 2}
    f = lambda name, patch="", a=1, d=0: {"filename": name, "additions": a, "deletions": d, "patch": patch}
    def erwarte(name, dateien, urteil, haz, extra=None, m=None):
        u, n, h = bewerten(dateien, m or meta, W)
        if u != urteil or h != haz or (extra and extra not in n):
            fehler.append(f"{name}: {u} {h} «{n[:120]}»")
    erwarte("harmlos", [f("automation/lib/x_test.mjs"), f("docs/a.md")], "OBERFLAECHLICH", [], "keine geschützte")
    erwarte("H1 SHARED-MEMORY", [f("SHARED-MEMORY.md"), f("automation/a.py")], "NICHT-MERGEN", ["H1"], "ändert SHARED-MEMORY.md")
    erwarte("H1 .mcp.json", [f(".mcp.json")], "NICHT-MERGEN", ["H1"], ".mcp.json")
    erwarte("H1 .claude/", [f(".claude/commands/x.md")], "NICHT-MERGEN", ["H1"])
    erwarte("H2 schedule im Workflow", [f(".github/workflows/x.yml", "+on:\n+  schedule:\n+    - cron: '0 * * * *'")], "NICHT-MERGEN", ["H2"], "schedule:/cron:")
    erwarte("Workflow ohne schedule ist ok", [f(".github/workflows/x.yml", "+name: test\n+on: push")], "OBERFLAECHLICH", [])
    erwarte("schedule in Doku ist kein H2", [f("docs/x.md", "+schedule: wöchentlich")], "OBERFLAECHLICH", [])
    erwarte("H6 Schlüssel", [f("a.py", '+TOKEN="shpat_' + "a1" * 16 + '"')], "NICHT-MERGEN", ["H6"], "Shopify-Token in a.py")
    erwarte("H4 Ledger", [f("dropship/_posted_media.txt"), f("automation/reels_seed.csv")], "NICHT-MERGEN", ["H4"], "dropship/_posted_media.txt")
    erwarte("Basis ≠ main steht in der Notiz", [f("a.py")], "OBERFLAECHLICH", [], "Basis codex/andere", dict(meta, base="codex/andere"))
    u, n, h = bewerten([f("SHARED-MEMORY.md", "+" + "shpat_" + "b2" * 16)], meta, W)
    if "b2b2b2" in n:
        fehler.append("Schlüsselwert in der Notiz wiedergegeben")
    # Ledger-Roundtrip: der echte Parser muss die Zeile als geprüft lesen
    with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as t:
        t.write("\t".join(["2026-12-01T23:00Z", "codex/x", "a" * 12, u, n]) + "\n")
    lg, kaputt = W.ledger_lesen(t.name)
    os.unlink(t.name)
    if kaputt or W.bewerten({"codex/x": "a" * 40}, lg)["codex/x"][0] != "geprueft":
        fehler.append("Ledgerzeile nicht lesbar/geprüft")
    # Kopf-Schutz: weicht der API-Kopf vom ls-remote-Kopf ab, wird NICHT vorgeschlagen
    gh_attrappe = lambda pfad: ({"title": "t", "state": "open", "base": {"ref": "main"}, "mergeable_state": "clean", "changed_files": 1, "head": {"sha": "9" * 40}}
                                if pfad.endswith("/pulls/5") else [] if "/files" in pfad else None)
    erg, uebersp = vorschlaege({"codex/y": "a" * 40}, [], {"codex/y": 5}, gh_attrappe)
    if erg or not uebersp or "weicht ab" not in uebersp[0][1]:
        fehler.append(f"Kopf-Abweichung nicht übersprungen: {erg} {uebersp}")
    # API-Fehler → übersprungen, nie ein Urteil
    erg, uebersp = vorschlaege({"codex/z": "c" * 40}, [], {"codex/z": 6}, lambda p: None)
    if erg or not uebersp or uebersp[0][1] != "API-Fehler":
        fehler.append(f"API-Fehler nicht übersprungen: {erg} {uebersp}")
    # Lauf schreibt nur mit --schreiben und idempotent (zweiter Lauf: nichts mehr ungeprüft)
    with tempfile.TemporaryDirectory() as d:
        pfad = os.path.join(d, "l.tsv")
        gh_ok = lambda p: ({"title": "t", "state": "open", "base": {"ref": "main"}, "mergeable_state": "clean", "changed_files": 1, "head": {"sha": "a" * 40}}
                           if p.endswith("/pulls/5") else [{"filename": "docs/a.md", "additions": 3, "deletions": 0, "patch": "+x"}] if "/files" in p else None)
        meld = []
        lauf(False, None, gh_ok, {"codex/y": "a" * 40}, pfad, {"codex/y": 5}, meld.append)
        if os.path.exists(pfad):
            fehler.append("Trockenlauf hat geschrieben")
        lauf(True, None, gh_ok, {"codex/y": "a" * 40}, pfad, {"codex/y": 5}, meld.append)
        lauf(True, None, gh_ok, {"codex/y": "a" * 40}, pfad, {"codex/y": 5}, meld.append)
        zeilen = open(pfad, encoding="utf-8").read().strip().splitlines() if os.path.exists(pfad) else []
        if len(zeilen) != 1:
            fehler.append(f"Lauf nicht idempotent: {len(zeilen)} Zeilen")
    print("SELBSTTEST codex_pr_pruefen:", "OK" if not fehler else "FEHLER " + " | ".join(fehler))
    return 0 if not fehler else 1


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    nur = [a for a in sys.argv[1:] if a.startswith("codex/")] or None
    sys.exit(lauf(schreiben="--schreiben" in sys.argv, nur=nur))


if __name__ == "__main__":
    main()
