// gefahrgut_regel.mjs — Importer-Zwilling von automation/gefahrgut_regel.py (17.12.2026, Folgeaufgabe 34).
//
// ANLASS: Neuimporte aus der CJ-Kategorie «Werkzeug & Heimwerken» vom 07.12.: ein Butan-Feuerzeug (CJ: KEINE Linie CN→CH,
// gemessen 17.12. — wie drei weitere Brennstoff-Feuerzeuge im Bestand), eine offene 1-W-Lasergravurmaschine (Klasse 4),
// zwei Kettensägen. Regel + Kanarien EINMAL in automation/data/gefahrgut_regel.json; Bericht dropship/GEFAHRGUT-WERKZEUG-1712.md.
// Folge im Importer (VOR dem Anlegen): aktion «sperre» UND «google» → nicht anlegen (Ledger-Eintrag, kommt nicht wieder).
//   Brennstoff-Feuerzeug auch ohne Beleg-Wort (stufe «verdacht»): das Standard-Feuerzeug ist gasbetrieben, ein verlorener
//   Import kostet nichts, eine unzustellbare Bestellung eine Rückerstattung (#1017-Klasse).
// Gleichlauf + Mutationsprobe: node automation/gefahrgut_regel_test.mjs
import { readFileSync } from 'node:fs';

const R = JSON.parse(readFileSync(new URL('./data/gefahrgut_regel.json', import.meta.url), 'utf8'));
export const KANARIEN = R.kanarien;
export const SCHUTZ = ['feuerzeug', 'feuerzeug_nicht', 'elektrisch', 'brennstoff_beleg', 'brennstoff_stark', 'nachfuell', 'nachfuell_nicht',
  'verbrenner', 'laser_geraet', 'laser_nicht', 'laser_frei', 'laser_hand', 'haut_entferner', 'haut_entferner_nicht'];
const NIE = /(?!x)x/;
const bau = (aus = new Set()) => Object.fromEntries(SCHUTZ.map(k => [k, aus.has(k) ? NIE : new RegExp(R[k], 'i')]));
const RX = bau();

function urteil(klasse, stufe) {
  const k = R.klassen[klasse];
  return { klasse, stufe, aktion: k.stufe, tag: k.tag, grund: k.grund };
}
const LEER = { klasse: '', stufe: '', aktion: '', tag: '', grund: '' };

// titel = deutscher Titel, en = CJ-Englischname, text = Beschreibung (nur für Brennstoff-Belege).
export function gefahrgut(titel, en = '', text = '', rx = RX) {
  const kopf = (String(titel || '') + ' \n ' + String(en || '')).toLowerCase();
  const alles = kopf + ' \n ' + String(text || '').replace(/<[^>]+>/g, ' ').toLowerCase();
  if (rx.haut_entferner.test(kopf) && !rx.haut_entferner_nicht.test(kopf)) return urteil('haut_entferner', 'stark');   // 23.12.2026
  if (rx.verbrenner.test(kopf)) return urteil('verbrenner', 'stark');
  if (rx.nachfuell.test(kopf) && !rx.nachfuell_nicht.test(kopf)) return urteil('brennstoff_nachfuell', 'stark');
  if (rx.feuerzeug.test(kopf) && !rx.feuerzeug_nicht.test(kopf)) {
    if (!rx.elektrisch.test(kopf) || rx.brennstoff_stark.test(kopf))
      return urteil('brennstoff_feuerzeug', rx.brennstoff_beleg.test(alles) ? 'stark' : 'verdacht');
  }
  if (rx.laser_geraet.test(kopf) && !rx.laser_nicht.test(kopf) && !rx.laser_frei.test(kopf))
    return rx.laser_hand.test(kopf) ? urteil('laser_hand', 'stark') : urteil('laser_geraet', 'google');
  return { ...LEER };
}

// Importer-Frage: true = nicht anlegen.
export function gefahrgutSperre(titel, en = '', text = '') {
  const u = gefahrgut(titel, en, text);
  return u.aktion ? u : null;
}

export function kanarienFehler(aus = new Set()) {
  const rx = aus.size ? bau(aus) : RX;
  const f = [];
  for (const [t, en, tx, kl, st] of KANARIEN) {
    const u = gefahrgut(t, en, tx, rx);
    if (u.klasse !== kl || u.stufe !== st) f.push([t, en, kl, st, u.klasse, u.stufe]);
  }
  return f;
}
