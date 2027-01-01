import { kennungen, zug, nachPruefen, zugZurueck } from './lib.mjs';
let n = 0, schlecht = 0;
const gleich = (a, b, was) => { n++; const x = JSON.stringify(a), y = JSON.stringify(b);
  if (x !== y) { schlecht++; console.error(`FEHLER ${was}: ${x} statt ${y}`); } };
const wirft = (f, was, teil) => { n++;
  try { f(); schlecht++; console.error('FEHLER, hätte werfen müssen: ' + was); }
  catch (e) { if (teil && !e.message.includes(teil)) { schlecht++; console.error(`FEHLER, falsche Meldung bei ${was}: «${e.message}»`); } } };

const m = (...ids) => ids.map((id) => ({ id, image: { url: 'u' } }));

gleich(kennungen(m('a', 'b', 'c')), ['a', 'b', 'c'], 'kennungen');
gleich(kennungen([{ id: 'a' }, {}, { id: '' }, null]), ['a'], 'kennungen lässt Leeres weg');
gleich(kennungen(), [], 'kennungen ohne Argument');

gleich(zug(m('a', 'b', 'c'), 'b', 'a'), { id: 'b', newPosition: '0' }, 'zug holt b nach vorn');
gleich(zug(m('a', 'b', 'c'), 'c', 'a'), { id: 'c', newPosition: '0' }, 'zug holt c nach vorn');
gleich(zug(m('b', 'a', 'c'), 'b', 'a'), null, 'schon erledigt gibt null');
wirft(() => zug(m('a'), 'a', 'a'), 'nur ein Bild', 'weniger als zwei');
wirft(() => zug(m('a', 'b'), '', 'a'), 'kein Ziel', 'kein neues erstes');
wirft(() => zug(m('a', 'b'), 'x', 'a'), 'Ziel fehlt', 'hängt nicht mehr');
wirft(() => zug(m('x', 'b'), 'b', 'a'), 'fremdes erstes Bild', 'anderes Bild als geplant');
gleich(zug(m('x', 'b'), 'b', null), { id: 'b', newPosition: '0' }, 'ohne altesErstes kein Vergleich');

gleich(nachPruefen(m('b', 'a', 'c'), 'b', 3), null, 'nachPruefen ok');
gleich(nachPruefen(m('a', 'b', 'c'), 'b', 3), 'das gewählte Bild steht nicht an Position 1', 'nachPruefen Reihenfolge');
gleich(nachPruefen(m('b', 'a'), 'b', 3), 'Bildzahl hat sich geändert: 3 vorher, 2 jetzt', 'nachPruefen Verlust');
gleich(nachPruefen(m('b', 'a', 'c', 'd'), 'b', 3), 'Bildzahl hat sich geändert: 3 vorher, 4 jetzt', 'nachPruefen Zuwachs');

gleich(zugZurueck(m('b', 'a', 'c'), ['a', 'b', 'c']),
  [{ id: 'a', newPosition: '0' }, { id: 'b', newPosition: '1' }, { id: 'c', newPosition: '2' }], 'zurück');
gleich(zugZurueck(m('b', 'a'), ['a', 'b', 'weg']),
  [{ id: 'a', newPosition: '0' }, { id: 'b', newPosition: '1' }], 'zurück lässt fehlende Bilder aus');
wirft(() => zugZurueck(m('a', 'b'), ['x', 'y']), 'Sicherung passt nicht', 'passt nicht mehr');
wirft(() => zugZurueck(m('a', 'b'), []), 'leere Sicherung', 'passt nicht mehr');

console.log(`${n} Prüfungen, ${schlecht} Fehler`);
process.exit(schlecht ? 1 : 0);
