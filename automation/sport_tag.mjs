// sport_tag.mjs — die Gruppen-Tags sport/outdoor/fitness muessen am TITEL verdient sein (19.12.2026).
// EINE Regelquelle: data/sport_tag_regel.json (liest auch automation/sport_tag_wache.py). Nur der Titel zaehlt, nie die Beschreibung.
// Anlass: Gruppe «sport» in cj_category_fill.mjs stempelt sport/outdoor/fitness auf alle fuenf CJ-Kategorien →
// Babyphone, Webcam, Kostuem, Abendkleid, Handbrause in Sport-Karten (dropship/SPORT-TAGS-1912.md).
import fs from 'node:fs';
export const REGEL = JSON.parse(fs.readFileSync(new URL('../data/sport_tag_regel.json', import.meta.url), 'utf8'));
export const SPORT_TAGS = REGEL.tags;
// Titel gleich vorbereiten wie Python: klein, ss statt Eszett, Akzente/Umlaute abgezogen.
export function normSport(t) {
  return String(t || '').toLowerCase().replace(/ß/g, 'ss').normalize('NFD').replace(/[̀-ͯ]/g, '');
}
// ausser: Namen von Gruppen, die fuer die Mutationsprobe abgeschaltet werden duerfen (nie im Betrieb benutzt).
export function baue(ausser = new Set()) {
  const teil = (o) => Object.entries(o).filter(([k]) => !ausser.has(k)).map(([, v]) => v).join('|');
  return { ja: new RegExp(teil(REGEL.ja)), nein: new RegExp(teil(REGEL.nein)) };
}
const STD = baue();
export function sportVerdient(titel, rx = STD) {
  const n = normSport(titel);
  return rx.ja.test(n) && !rx.nein.test(n);
}
// Tor fuer den Importer: nimmt sport/outdoor/fitness weg, wenn der Titel sie nicht verdient (nur Gruppentyp «Sport & Outdoor»).
export function sportTagsPruefen(titel, typ, tags) {
  if (!REGEL.nur_gruppen_typen.includes(typ)) return tags;
  if (!tags.some((t) => SPORT_TAGS.includes(t))) return tags;
  return sportVerdient(titel) ? tags : tags.filter((t) => !SPORT_TAGS.includes(t));
}
export const SCHUTZ = [...Object.keys(REGEL.ja), ...Object.keys(REGEL.nein)];
export function kanarienFehler(ausser = new Set()) {
  const rx = baue(ausser);
  return REGEL.kanarien.filter(([t, soll]) => sportVerdient(t, rx) !== soll);
}
