import { zug, nachPruefen, zugZurueck } from './lib.mjs';
let n = 0, schlecht = 0;
const gleich = (a, b, was) => { n++; const x = JSON.stringify(a), y = JSON.stringify(b);
  if (x !== y) { schlecht++; console.error(`FEHLER ${was}: ${x} statt ${y}`); } };
const wirft = (f, was, teil) => { n++;
  try { f(); schlecht++; console.error('FEHLER, hätte werfen müssen: ' + was); }
  catch (e) { if (teil && !e.message.includes(teil)) { schlecht++; console.error(`FEHLER, falsche Meldung bei ${was}: «${e.message}»`); } } };

const T = 'recht-0101';
gleich(zug({ status: 'ACTIVE', tags: ['a'] }, T), { status: 'DRAFT', tags: ['a', T] }, 'zug setzt Entwurf und Tag');
gleich(zug({ status: 'ACTIVE', tags: [] }, T), { status: 'DRAFT', tags: [T] }, 'zug ohne vorhandene Tags');
gleich(zug({ status: 'ACTIVE' }, T), { status: 'DRAFT', tags: [T] }, 'zug ohne Tags-Feld');
gleich(zug({ status: 'ACTIVE', tags: [T] }, T), { status: 'DRAFT', tags: [T] }, 'Tag nicht doppelt');
gleich(zug({ status: 'DRAFT', tags: [] }, T), null, 'schon Entwurf gibt null');
wirft(() => zug(null, T), 'kein Produkt', 'nicht gefunden');
wirft(() => zug({ status: 'ACTIVE' }, ''), 'kein Tag', 'keinen Arbeits-Tag');
wirft(() => zug({ status: 'ARCHIVED', tags: [] }, T), 'archiviert', 'unerwarteter Status');

gleich(nachPruefen({ status: 'DRAFT', tags: [T] }, T), null, 'nachPruefen ok');
gleich(nachPruefen({ status: 'ACTIVE', tags: [T] }, T), 'Status ist ACTIVE, nicht DRAFT', 'nachPruefen Status');
gleich(nachPruefen({ status: 'DRAFT', tags: [] }, T), 'Arbeits-Tag fehlt', 'nachPruefen Tag');
gleich(nachPruefen(null, T), 'Produkt nach dem Schreiben nicht lesbar', 'nachPruefen ohne Produkt');

gleich(zugZurueck({ status: 'DRAFT', tags: ['a', T] }, { status: 'ACTIVE', tags: ['a', T] }, T), { status: 'ACTIVE', tags: ['a'] }, 'zurück entfernt den Arbeits-Tag');
gleich(zugZurueck({ status: 'ACTIVE', tags: ['a'] }, { status: 'ACTIVE', tags: ['a'] }, T), null, 'zurück schon erledigt');
gleich(zugZurueck({ status: 'ACTIVE', tags: ['a', T] }, { status: 'ACTIVE', tags: ['a'] }, T), { status: 'ACTIVE', tags: ['a'] }, 'Tag haengt noch: zurueck laeuft');
wirft(() => zugZurueck({ status: 'DRAFT' }, null, T), 'keine Sicherung', 'keine Sicherung');

console.log(`${n} Prüfungen, ${schlecht} Fehler`);
process.exit(schlecht ? 1 : 0);
