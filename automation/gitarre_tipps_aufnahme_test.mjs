// Prüfregeln der Tipp-Aufnahme ohne Netz.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { sprechTipp, tippId, auftraege, paketText, KURSE } from './gitarre_tipps_aufnahme.mjs';
let n = 0; const ok = (a, m) => { assert.ok(a, m); n++; };
ok(sprechTipp('Beginne bei 64 BPM.') === 'Beginne bei Tempo 64.', 'BPM');
ok(sprechTipp('Die Gruppen 3-3-2 und 3+3+2') === 'Die Gruppen drei, drei, zwei und drei, drei, zwei', '332');
ok(sprechTipp('in 5er-Schritten') === 'in Fünferschritten', '5er');
ok(sprechTipp('sprich «1 tri o»') === 'sprich "eins tri o"', 'tri o');
ok(sprechTipp('auf H1, D2 und G2') === 'auf H 1, D 2 und G 2', 'Bund');
ok(sprechTipp('den Fuss') === 'den Fuß', 'Eszett');
ok(tippId(0, 0, 0) === 10000 && tippId(3, 35, 5) === 13355, 'Kennung');
const daten = KURSE.map(k => JSON.parse(fs.readFileSync(new URL(`../gitarrenstudio-assets/tipps-${k}.json`, import.meta.url), 'utf8')));
const liste = auftraege(daten), ids = new Set(liste.map(a => a.id));
ok(liste.length === 726 && ids.size === 726, 'alle 726 einmal');
ok(liste.some(a => a.id === 14055), 'Stücke als Kurs 4');
ok(liste.every(a => !/BPM|ß{2}|\b3[-+]3/.test(a.text)), 'keine Zeichen übrig');
ok(liste.every(a => a.text.length > 20 && a.text.length < 200), 'Länge');
ok(paketText(10000, {10000: {audio: 'x', lip: 'y'}}).includes('window.Lehrertipps'), 'Paket');
// Wenn die Pakete im Repo liegen: jeder Tipp hat genau eine Aufnahme mit Lippenkurve.
const ORD = new URL('../gitarrenstudio-assets/tipps/', import.meta.url);
if (fs.existsSync(ORD)) {
  const vm = await import('node:vm'), w = {};
  for (const f of fs.readdirSync(ORD)) vm.runInNewContext(fs.readFileSync(new URL(f, ORD), 'utf8'), {window: w});
  const soll = liste.filter(a => a.id < 14000 || fs.existsSync(new URL(`t${a.basis}.js`, ORD)));
  ok(Object.keys(w.Lehrertipps || {}).length === soll.length, 'Pakete: alle Aufnahmen');
  ok(soll.every(a => w.Lehrertipps[a.id]?.audio?.length > 3000 && Buffer.from(w.Lehrertipps[a.id].lip, 'base64').length % 4 === 0), 'jede Aufnahme mit Ton und Lippen');
  ok(fs.readdirSync(ORD).length === new Set(soll.map(a => a.basis)).size, 'ein Paket je Lektion');
}
console.log(`ok ${n} Prüfungen`);
