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
// Vormachen: jeder Takt gefolgt von einem leeren Takt.
pr('Vormachen hängt Pausentakt an', F.vormachen([{muster: 'K.T.K.T.'}, {muster: 'E...A...'}]) === 'K.T.K.T.........E...A...........');
// Zuhören: Taktpaare, Melodie als Anschlag, keine leeren Fenster.
const fs1 = F.fensterListe(saints, 0);
pr('Saints Zeile 1: gleiche Taktpaare einmal', fs1.length === 1 && fs1[0].von === 1 && fs1[0].bis === 2);
const fs2 = F.fensterListe(saints, 1);
pr('Saints Zeile 2: zwei Taktpaare', fs2.length === 2 && fs2[1].von === 3 && fs2[1].bis === 4);
pr('Melodietöne werden zu T', fs1[0].muster === 'T.T.T.T.T.......' && /^[KTgSNXEAD.]{16}$/.test(fs1[0].muster));
pr('Ganzes Stück misst im ersten Teil', F.fensterListe(a, -1)[0].muster === 'K.T.K.T.K.T.K.T.' || F.fensterListe(a, -1)[0].muster === 'K.T.K.T.');
pr('gleiche Taktpaare nur einmal', F.fensterListe(S.find(s => s.id === 'stomp'), 0).length === 1);
const f = {von: 3, bis: 4};
const gut = i => ({index: i, delta: 0, kind: 'ok'}), fr = i => ({index: i, delta: -0.08, kind: 'early'}), sp = i => ({index: i, delta: 0.08, kind: 'late'}), ms = i => ({index: i, delta: null, kind: 'miss'});
let u = F.urteil([gut(0), gut(4), gut(8), gut(12)], 80, f);
pr('alles im Takt: Lob 36, schneller', u.stimme === 36 && u.nextBpm === 84);
u = F.urteil([gut(0), gut(2), gut(4), gut(6), fr(8), gut(10), gut(12), gut(14), gut(1), gut(3)], 80, f);
pr('über 80 %: Lob 37 nennt Takt 4', u.stimme === 37 && /Takt 4/.test(u.message));
u = F.urteil([gut(0), gut(4), fr(8), fr(12)], 80, f);
pr('zu früh: Stimme 38, Takt 4, langsamer 72', u.stimme === 38 && /Takt 4/.test(u.message) && /72 BPM/.test(u.message) && /zu früh/.test(u.message));
u = F.urteil([sp(0), sp(4), gut(8), gut(12)], 80, f);
pr('zu spät: Stimme 39, Takt 3', u.stimme === 39 && /Takt 3/.test(u.message) && /zu spät/.test(u.message));
u = F.urteil([ms(0), ms(4), gut(8), gut(12)], 60, f);
pr('verpasst: Stimme 40, fehlen Schläge', u.stimme === 40 && /fehlen Schläge/.test(u.message) && /52 BPM/.test(u.message));
const html = fs.readFileSync(new URL('../../gitarrenstudio.html', import.meta.url), 'utf8');
pr('Seite lädt stuecke.js vor studio.js', html.indexOf('stuecke.js') > 0 && html.indexOf('stuecke.js') < html.indexOf('studio.js?'));
pr('Dialog und Knopf vorhanden', /<dialog id="stuecke"/.test(html) && /id="stueckOeffnen"/.test(html));
console.log(`${ok} bestanden, ${rot} rot`);
process.exit(rot ? 1 : 0);
