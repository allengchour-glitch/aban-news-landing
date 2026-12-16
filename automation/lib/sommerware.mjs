/* sommerware.mjs — Sommerware im Winterhalbjahr nicht bewerben (16.12.2026, Auftrag «Video-Nachschub + Saisonfilter»).
 *
 * ANLASS (GEMESSEN 16.12.): 11 von 23 geplanten Pinterest-Pins der nächsten 7 Tage waren Hawaii-/Eisseide-/Kurzarmhemden,
 * TikTok plante «Kühlhalsband für den Sommer» — im Dezember. Kein Poster und kein Reel-Bauer kannte eine Saison.
 * REGEL (eine Quelle: lib/sommerware_regeln.json, Python-Zwilling automation/sommerware.py, Fälle lib/sommerware_faelle.json):
 *   In den Monaten `monate` (Okt–Feb, Zürcher Kalender) ist ein Produkt Sommerware, wenn
 *   (a) der TITEL ein Muster aus `titel` trägt und keines aus `titel_ausnahme` (Wandteppich «Strandtuch», Konsole «mit Ventilator», Stiletto-Sandalen) — oder
 *   (b) die ersten `beschreibung_zeichen` Zeichen der Beschreibung ein Muster aus `beschreibung` tragen («an warmen Sommertagen», «kurzärmlig»);
 *   beides nur, wenn Titel bzw. Beschreibung KEIN Winterwort tragen («Sonnenhut für Herbst und Winter», «für jede Jahreszeit»).
 *   Rückgabe: '' = bewerbbar, sonst der Grund (Treffer-Wort).
 *   node automation/lib/sommerware.mjs --selbsttest
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const R = JSON.parse(fs.readFileSync(path.join(HIER, 'sommerware_regeln.json'), 'utf8'));
const re = q => new RegExp(q, 'iu');
const TITEL = re(R.titel), AUSNAHME = re(R.titel_ausnahme), WINTER = re(R.winter), BESCHR = re(R.beschreibung);

export function saisonAus(datum = new Date()) {
  const m = Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Zurich', month: 'numeric' }).format(datum));
  return R.monate.includes(m);
}

export function sommerGrund(titel = '', beschreibung = '') {
  const t = String(titel || ''), b = String(beschreibung || '').replace(/<[^>]+>/g, ' ').slice(0, R.beschreibung_zeichen);
  const mt = TITEL.exec(t);
  if (mt && !AUSNAHME.test(t) && !WINTER.test(t)) return `Titel «${mt[0]}»`;
  if (WINTER.test(t)) return '';
  const mb = BESCHR.exec(b);
  if (mb && !WINTER.test(b) && !AUSNAHME.test(t)) return `Beschreibung «${mb[0]}»`;
  return '';
}

export function istSommerware(titel, beschreibung = '', datum = new Date()) {
  return saisonAus(datum) ? sommerGrund(titel, beschreibung) : '';
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url) && process.argv.includes('--selbsttest')) {
  const F = JSON.parse(fs.readFileSync(path.join(HIER, 'sommerware_faelle.json'), 'utf8'));
  let f = 0;
  for (const [t, b, soll] of F.faelle) { const ist = !!sommerGrund(t, b); if (ist !== soll) { f++; console.log(`FEHLER «${t}» ${b ? '[' + b.slice(0, 40) + '…]' : ''}: ${ist} ≠ ${soll}`); } }
  for (const [d, soll] of F.monate) if (saisonAus(new Date(d)) !== soll) { f++; console.log(`FEHLER Monat ${d}: ≠ ${soll}`); }
  if (istSommerware('Hawaii-Hemd', '', new Date('2026-07-01T12:00:00Z'))) { f++; console.log('FEHLER: im Juli darf Sommerware beworben werden'); }
  console.log(f ? `${f} Fehler` : `ok — ${F.faelle.length} Fälle, ${F.monate.length} Monate`);
  process.exit(f ? 1 : 0);
}
