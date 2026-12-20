// Test ohne Netz und ohne Schlüssel: node automation/gitarre_daniel_bauen_test.mjs
import fs from 'node:fs';
import vm from 'node:vm';
import { createRequire } from 'node:module';
import { auftraege, sprechtext, lippen, paketText, sauber } from './gitarre_daniel_bauen.mjs';
let ok = 0, rot = 0;
const pruefe = (n, w) => { if (w) ok++; else { rot++; console.log('ROT ' + n); } };
const req = createRequire(import.meta.url), W = globalThis.window = {};
for (const f of ['kurs', 'tipps', 'solo', 'percussion']) req('../gitarrenstudio-assets/' + f + '.js');
const L = auftraege(W.KURS, W.TIPPS, W.SOLOSTIMME, W.PERCUSSION), von = id => L.find(a => a.id === id);

pruefe('118 Aufnahmen, Kennungen eindeutig', L.length === 118 && new Set(L.map(a => a.id)).size === 118);
pruefe('Kennungen: 0–35, 46–67, 73–80, 81–132', [...Array(36).keys(), ...Array.from({length: 22}, (_, i) => 46 + i),
  ...Array.from({length: 8}, (_, i) => 73 + i), ...Array.from({length: 52}, (_, i) => 81 + i)].every(id => von(id)) );
pruefe('Gitarre: Erklärung der Lektion', von(5).text === sprechtext(W.KURS[5].speech));
pruefe('Gitarre: gesprochener Tipp ab Lektion 15', von(46).text === sprechtext(W.TIPPS[0].text) && von(67).text === sprechtext(W.TIPPS[21].text));
pruefe('Solo: Erklärung und Tipp', von(73).text === sprechtext(W.SOLOSTIMME[0].text) && von(80).text === sprechtext(W.SOLOSTIMME[7].text));
pruefe('Percussion: Erklärung und Tipp', von(81).text === sprechtext(W.PERCUSSION[0].speech) && von(132).text === sprechtext(W.PERCUSSION[25].tip));
pruefe('Snap, Snare und Drumming bleiben draussen', W.PERCUSSION.some(l => l.slug) && L.every(a => a.id < 133));
pruefe('je Lektion ein Paket, Erklärung und Tipp im selben', von(14).paket === 'g3' && von(46).paket === 'g3' && von(35).paket === 'g6' &&
  von(73).paket === 'g7' && von(77).paket === 'g7' && von(81).paket === 'p1' && von(107).paket === 'p1' && von(106).paket === 'p5' && von(132).paket === 'p5');
pruefe('zwölf Pakete', new Set(L.map(a => a.paket)).size === 12);
pruefe('unter dem Deckel 16000', L.reduce((n, a) => n + a.text.length, 0) < 16000);
pruefe('keine Ziffern, keine Klammern im Sprechtext', L.every(a => !/[\d\[\]<>«»]/.test(a.text)));

pruefe('ß für die Stimme', sprechtext('Der Fuss, des Fusses, Fussschlag, Schliesse, anschliessend, gleichmässige, grosse') ===
  'Der Fuß, des Fußes, Fußschlag, Schließe, anschließend, gleichmäßige, große');
pruefe('kurze Vokale bleiben', sprechtext('Bass, lass, dass, passt, Schluss, bewusst, lässt') === 'Bass, lass, dass, passt, Schluss, bewusst, lässt');

const lip = Buffer.from(lippen(['M', 'a', ' ', 'o'], [0, .1, .3, .4], [.1, .3, .4, .6], 1), 'base64');
pruefe('Lippen: 200 Byte je Sekunde', lip.length === 200);
pruefe('Lippen: m schliesst, a öffnet, o rundet', lip[2 * 4 + 3] === 255 && lip[10 * 4] > 200 && lip[25 * 4 + 2] > 180);
pruefe('Lippen: Pause und Ende sind Null', [0, 1, 2, 3].every(j => lip[17 * 4 + j] === 0 && lip[40 * 4 + j] === 0));

const box = {window: {Danielkurs: {1: 'alt'}}};
vm.runInNewContext(paketText('g1', {5: {audio: 'QQ==', lip: 'AA=='}}), box);
pruefe('Paket ergänzt, überschreibt nichts', box.window.Danielkurs[1] === 'alt' && box.window.Danielkurs[5].audio === 'QQ==');
pruefe('Schlüssel wird ersetzt', sauber('x geheim y', 'geheim') === 'x *** y' && sauber('abc', '') === 'abc');

// Lader im Browser: gleiche Paketwahl wie der Bau.
const lader = {window: {}, document: {}, Promise, Map, Object, Math};
vm.runInNewContext(fs.readFileSync(new URL('../gitarrenstudio-assets/daniellader.js', import.meta.url), 'utf8'), lader);
const P = lader.window.DanielLader.paket;
pruefe('Lader: Gitarre', W.KURS.every((l, nr) => P({nr}) === von(l.solo ? 73 + nr - 36 : nr).paket));
pruefe('Lader: Percussion', W.PERCUSSION.every((l, nr) => l.slug ? P({nr, perc: true, slug: l.slug}) === null : P({nr, perc: true}) === von(81 + nr).paket));
pruefe('Lader: Reise und Profi ohne Paket', P({nr: 3, reise: true}) === null && P({nr: 3, pro: true}) === null && P({nr: 40}) === null && P({nr: 26, perc: true}) === null);
const ut = fs.readFileSync(new URL('../gitarrenstudio-assets/unterricht.js', import.meta.url), 'utf8');
pruefe('Unterricht nimmt Daniel nur ausserhalb von Reise und Profi', ut.includes('(!aufReise()&&!profi()&&window.Danielkurs?.[id])'));
const html = fs.readFileSync(new URL('../gitarrenstudio.html', import.meta.url), 'utf8');
pruefe('Seite lädt den Lader vor dem Unterricht', html.indexOf('daniellader.js') > 0 && html.indexOf('daniellader.js') < html.indexOf('unterricht.js'));
const vorhanden = [...new Set(L.map(a => a.paket))].filter(p => fs.existsSync(new URL(`../gitarrenstudio-assets/daniel-${p}.js`, import.meta.url)));
for (const p of vorhanden) {
  const b = {window: {}};
  vm.runInNewContext(fs.readFileSync(new URL(`../gitarrenstudio-assets/daniel-${p}.js`, import.meta.url), 'utf8'), b);
  const soll = L.filter(a => a.paket === p);
  pruefe(`Paket ${p} vollständig`, soll.every(a => { const c = b.window.Danielkurs[a.id]; if (!c) return false;
    const sek = Buffer.from(c.audio, 'base64').length * 8 / 64000; return sek > 3 && sek < 25 && Math.abs(Buffer.from(c.lip, 'base64').length / 200 - sek) < .4; }));
}
pruefe('Pakete: keines oder alle zwölf', vorhanden.length === 0 || vorhanden.length === 12);
console.log(`${ok} bestanden, ${rot} rot`);
process.exit(rot ? 1 : 0);
