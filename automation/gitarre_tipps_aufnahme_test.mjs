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
ok(liste.length === 690 && ids.size === 690, 'alle 690 einmal');
ok(liste.every(a => !/BPM|ß{2}|\b3[-+]3/.test(a.text)), 'keine Zeichen übrig');
ok(liste.every(a => a.text.length > 20 && a.text.length < 200), 'Länge');
ok(paketText(10000, {10000: {audio: 'x', lip: 'y'}}).includes('window.Lehrertipps'), 'Paket');
console.log(`ok ${n} Prüfungen`);
