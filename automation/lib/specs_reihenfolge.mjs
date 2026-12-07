// specs_reihenfolge.mjs — Reihenfolge der Produkte im Faktenblock-Nachtrag (cj_specs_backfill.mjs), rein und ohne Netz (07.12.2026).
//
// Anlass (Auftrag uhren_datenblatt_tempo_entscheid, Betreiber 06.12. «mach du alle aufgaben für mich»): GEMESSEN 06.12. 23:30 UTC — der Nachtrag
// schreibt ~111 Produkte am Tag (Ledger +130 Zeilen in 28 h), aber in der Reihenfolge von dropship/_cj_specs_prio.txt, und die ist hinter den
// ersten 90 besuchten Seiten beliebig (46'424 von 46'514 Zeilen tragen «0 Sitzungen»): Uhren (Vollwörterbuch uhrZeilen) kamen in 24 h auf 0
// Produkte, die übrigen Kategorien (dünne Wörterbücher: 66 % der Blöcke haben höchstens 2 Zeilen) auf ~97. Bei gleichem Punkteverbrauch
// (SPECS_ANTEIL_S bleibt 150) kommt jetzt zuerst, was in dropship/_cj_specs_vorn.txt steht (Erzeuger: automation/uhren_specs_vorn.py),
// danach die Prio-Liste wie bisher. Rückweg: Umgebungsvariable VORN=0 oder die Datei löschen — dann ist die Reihenfolge die alte.
//
// Eingabe sind Texte, nicht Dateien (Test ohne Dateizugriff). Zeilenform in beiden Listen: «Handle<TAB>Vermerk»; Leerzeilen und «#»-Zeilen zählen nicht.

// Erste Spalte jeder Nutzzeile.
export function handlesAusText(text) {
  return String(text || '').split('\n').map(l => l.trim().split('\t')[0]).filter(h => h && !h.startsWith('#'));
}

// → Handles in Arbeitsreihenfolge.
//   explizit  : HANDLES=a,b (am Ledger und an beiden Listen vorbei, wörtlich in der angegebenen Reihenfolge — unverändert wie vor der Änderung)
//   vornText  : Inhalt von dropship/_cj_specs_vorn.txt (leer = keine Vorrang-Liste)
//   prioText  : Inhalt von dropship/_cj_specs_prio.txt
//   done      : Set der schon quittierten Handles (Ledger-Spalte 1)
// Ein Handle kommt höchstens einmal vor (an der frühesten Stelle); Quittiertes kommt nie vor.
export function reihenfolge({ explizit = [], vornText = '', prioText = '', done = new Set() } = {}) {
  if (explizit.length) return [...explizit];
  const gesehen = new Set(), aus = [];
  for (const h of [...handlesAusText(vornText), ...handlesAusText(prioText)]) {
    if (done.has(h) || gesehen.has(h)) continue;
    gesehen.add(h); aus.push(h);
  }
  return aus;
}

// Wie viele der offenen Handles stehen in der Vorrang-Liste? (nur für die Logzeile beim Start)
export function vornOffen(vornText, done = new Set()) {
  return new Set(handlesAusText(vornText).filter(h => !done.has(h))).size;
}
