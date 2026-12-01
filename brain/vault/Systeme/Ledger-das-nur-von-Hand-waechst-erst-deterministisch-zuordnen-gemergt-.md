---
tags: [system]
quelle: Session 01.12.2026 «mach alles du»
gelernt: 2026-12-01
---
# Ledger, das nur von Hand wächst: erst deterministisch zuordnen (gemergt = Basis main + identischer Kopf), dann lesen

CODEX-GITHUB meldete wochenlang 184 ungeprüfte Branches. GEMESSEN über gh api: 151 waren gemergte PRs mit identischem Kopf. codex_pr_zuordnen.py trägt sie als GEMERGT-BEKANNT ein (Basis main UND Kopf-SHA gleich; gestapelte PRs und ältere Köpfe zählen nicht), codex_pr_pruefen.py belegt den Rest über Pfade/Muster (H1 geschützte Dateien, H2 schedule, H4 Ledger/Queue, H6 Schlüssel) als NICHT-MERGEN bzw. OBERFLAECHLICH. Regel: jede Wache, deren Befund Handarbeit verlangt, braucht eine deterministische Vorstufe; eine Zeile ohne Lesen heisst OBERFLAECHLICH und sagt, was gemessen wurde. Zweite Lehre: Log-Fehler nur im laufenden Abschnitt zählen und die Gegenwart direkt messen (reel_kadenz_wache: find_spec librosa).

Verwandt: [[Hypothese-mit-Datum]]
