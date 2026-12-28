// Geschützte Figuren, Filme, Spiele und Vereine im Namen einer Ausführung (28.12.2026). Regel data/figuren_regel.json, Zwilling automation/figuren.py (dessen Selbsttest vergleicht beide).
import fs from 'node:fs';
let FIGUR = null;
/** Nennt der Ausführungsname eine geschützte Figur («Travel Snoopy», «Blue Stitch»)? «Mickey color» ist ein Farbton und zählt nicht. */
export function figur(t) {
  FIGUR ||= (r => ({ ja: new RegExp(`(?<![a-zäöü])(?:${r.figur})(?![a-zäöü])|${r.stitch}`, 'i'), frei: new RegExp(r.frei, 'i') }))(JSON.parse(fs.readFileSync(new URL('../data/figuren_regel.json', import.meta.url), 'utf8')));
  return FIGUR.ja.test(t) && !FIGUR.frei.test(t);
}
