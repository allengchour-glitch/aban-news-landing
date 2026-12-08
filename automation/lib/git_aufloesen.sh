# git_aufloesen.sh — gemeinsame Konfliktregeln fuer alle automatischen git-Schreiber (autocommit.sh, git_sichern.sh).
# 23.09.2026: (1) ein gescheiterter Merge blieb offen und der naechste `add -A` committete die Marker; (2) ein
# `rebase.autoStash` konnte seinen Stash nicht zurueckspielen und liess «unmerged» Dateien ohne MERGE_HEAD zurueck.
# Regeln je Dateiart: Ledger (.txt/.tsv/.jsonl) = Union; Zustand (Cursor/.json/.md/.csv) = eigene Fassung;
# alles ausserhalb dropship/ = Abbruch (Code wird nie automatisch zusammengefuehrt).
aufloesen() {
  local f b o t
  for f in $(git diff --name-only --diff-filter=U); do
    case "$f" in
      dropship/*cursor*|dropship/*.json|dropship/*.md|dropship/*.csv|dropship/*/*.json)
        git checkout --ours -- "$f" 2>/dev/null || git checkout --theirs -- "$f" ;;
      dropship/*.txt|dropship/*.tsv|dropship/*.jsonl|dropship/*/*.txt)
        b=$(mktemp); o=$(mktemp); t=$(mktemp)
        # 15.10.2026: Fehlt eine Seite (geändert/gelöscht, oder ein anderer Prozess hat schon aufgelöst), wurde sie bisher
        # als LEERE Datei vereinigt und das Ergebnis über das Ledger kopiert. Jetzt: nur mit beiden Seiten vereinigen,
        # sonst die vorhandene Seite nehmen — nie eine leere Fassung schreiben.
        if git show ":2:$f" > "$o" 2>/dev/null && git show ":3:$f" > "$t" 2>/dev/null; then
          git show ":1:$f" > "$b" 2>/dev/null || : > "$b"
          git merge-file --union "$o" "$b" "$t"; cp "$o" "$f"
        else
          git checkout --ours -- "$f" 2>/dev/null || git checkout --theirs -- "$f" 2>/dev/null || true
        fi
        rm -f "$b" "$o" "$t" ;;
      *)
        echo "$(date -u +%H:%M) Konflikt ausserhalb der Ledger ($f) — abgebrochen"
        [ -f .git/MERGE_HEAD ] && git merge --abort
        return 1 ;;
    esac
    git add -- "$f"
  done
  # 15.10.2026: Ledger-Schrumpf-Tor auch vor dem Merge-Commit (Vergleich gegen HEAD UND MERGE_HEAD).
  [ -f .git/MERGE_HEAD ] && python3 "$(git rev-parse --show-toplevel)/automation/ledger_schrumpf_tor.py" --merge >> /tmp/ledger_schrumpf.log 2>&1
  [ -f .git/MERGE_HEAD ] && git commit -q --no-edit 2>/dev/null
  return 0
}
marker() { git grep -l -E "^(<<<<<<< |>>>>>>> )" HEAD -- dropship/ 2>/dev/null | head -5; }

# 08.12.2026: GitHub Push Protection («GH013 Push cannot contain secrets») blockt den GANZEN Push, sobald EIN Commit ein Token-Muster
# trägt — auch einen erfundenen Test-Wert. Gemessen 08.12. 01:25 UTC: ein Selbsttest eines Agenten enthielt «shpat_» + 32 Hex als Attrappe,
# zwei Commits blieben lokal liegen (Neustart = verloren), jeder weitere Push scheiterte. Darum: vor jedem Commit die gestagten ZEILEN auf
# die Muster der hier benutzten Dienste prüfen und betroffene Dateien aus dem Index nehmen (der Arbeitsbaum bleibt, nichts geht verloren).
# Ausgabe: je Datei eine Zeile. Gegenprobe + Mutationsprobe: automation/test_token_muster_gate.sh.
token_muster() {
  echo 'shp(at|ss|ca|pa)_[0-9a-fA-F]{32}|(^|[^A-Za-z0-9])sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{35}|gh[pousr]_[A-Za-z0-9]{36}|gsk_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|(sk|rk)_live_[A-Za-z0-9]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY-----'
}
token_staged_entfernen() {
  local m f
  m=$(token_muster)
  git diff --cached -U0 2>/dev/null | grep -E '^\+' | grep -Eq "$m" || return 0     # schneller Weg: nichts im Index trägt ein Muster
  git diff --cached --name-only -z 2>/dev/null | while IFS= read -r -d '' f; do
    if git diff --cached -U0 -- "$f" 2>/dev/null | grep -E '^\+' | grep -Eq "$m"; then
      git reset -q -- "$f" 2>/dev/null
      echo "$f"
    fi
  done
  return 0
}
