// Test ohne Browser: node spiele-dev/tools/gitarre-stuecke.test.mjs
import fs from 'node:fs';
import vm from 'node:vm';
let ok = 0, rot = 0;
const pr = (n, w) => { if (w) ok++; else { rot++; console.log('ROT ' + n); } };
const W = {document: {readyState: 'loading', addEventListener() {}}};
W.window = W;
vm.runInNewContext(fs.readFileSync(new URL('../../gitarrenstudio-assets/stuecke.js', import.meta.url), 'utf8'), W);
const S = W.STUECKE, F = W.Stuecke;
pr('sechs Stücke, Kennungen eindeutig', S.length === 6 && new Set(S.map(s => s.id)).size === 6);
pr('alle drei Arten da', ['Eigenes Stück', 'Dein Suno-Song'].every(a => S.some(s => s.art === a)) && S.some(s => /gemeinfrei/.test(s.art)));
for (const s of S) {
  const takte = s.teile.flatMap(t => t.takte);
  pr(s.id + ': jeder Takt 8 Achtel', takte.every(k => k.length === 8));
  pr(s.id + ': nur Zeichen der Tonausgabe', takte.every(k => /^[KTgSNXFEAD0-6.]+$/.test(k)));
  pr(s.id + ': Tempo 40–160', s.bpm >= 40 && s.bpm <= 160);
  pr(s.id + ': Wiederholungen ≥ 1', s.teile.every(t => Number.isInteger(t.mal) && t.mal >= 1));
  pr(s.id + ': klingt (nicht nur Pausen)', takte.some(k => /[^.]/.test(k)));
}
const saints = S.find(s => s.id === 'saints');
pr('Saints beginnt C E F G (1 3 4 5)', saints.teile[0].takte[0] === '1.3.4.5.');
const freude = S.find(s => s.id === 'freude');
pr('Ode an die Freude beginnt E E F G', freude.teile[0].takte[0] === '3.3.4.5.');
pr('Melodien ohne Akkorde und Trommel', [saints, freude].every(s => s.teile.flatMap(t => t.takte).every(k => /^[0-6.]+$/.test(k))));
pr('Suno-Stück verlinkt die Songseite', S.find(s => s.id === 'getit').link === '/gitarrenstudio-song');
const a = S.find(s => s.id === 'auftritt');
pr('Ablauf ganzes Stück: Wiederholungen ausgeschrieben', F.ablauf(a, -1).length === 2 * 1 + 2 * 4 + 2 * 2 + 1);
pr('Ablauf einzelner Teil', F.ablauf(a, 1).length === 8 && F.ablauf(a, 1).every(k => k.teil === 1));
pr('Dauer in Sekunden', F.dauer(a, 80) === Math.round(15 * 4 * 60 / 80));
const html = fs.readFileSync(new URL('../../gitarrenstudio.html', import.meta.url), 'utf8');
pr('Seite lädt stuecke.js vor studio.js', html.indexOf('stuecke.js') > 0 && html.indexOf('stuecke.js') < html.indexOf('studio.js?'));
pr('Dialog und Knopf vorhanden', /<dialog id="stuecke"/.test(html) && /id="stueckOeffnen"/.test(html));
console.log(`${ok} bestanden, ${rot} rot`);
process.exit(rot ? 1 : 0);
