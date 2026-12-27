// Test ohne Browser: node spiele-dev/tools/gitarre-stuecke.test.mjs
import fs from 'node:fs';
import vm from 'node:vm';
let ok = 0, rot = 0;
const pr = (n, w) => { if (w) ok++; else { rot++; console.log('ROT ' + n); } };
const W = {document: {readyState: 'loading', addEventListener() {}}};
W.window = W;
for (const name of ['kurs','audio','profistuecke','stueckstimme','stuecke'])
  vm.runInNewContext(fs.readFileSync(new URL('../../gitarrenstudio-assets/' + name + '.js', import.meta.url),'utf8'), W);
const S = W.STUECKE, F = W.Stuecke;
pr('Zehn Stücke, Kennungen eindeutig', S.length === 10 && new Set(S.map(s => s.id)).size === 10);
pr('Alte Zuordnung der gesprochenen Tipps', S.slice(0,6).map(s=>s.id).join() === 'auftritt,stomp,abendlied,getit,saints,freude');
pr('Profi-Titel', W.PROFISTUECKE.map(s=>s.id).join() === 'nachtfahrt,kupferregen,funkenflug,lichtermeer');
pr('alle drei Arten da', ['Eigenes Stück', 'Dein Suno-Song'].every(a => S.some(s => s.art === a)) && S.some(s => /gemeinfrei/.test(s.art)));
for (const s of S) {
  const takte = s.teile.flatMap(t => t.takte);
  pr(s.id + ': gleichmässiges Raster', [8,12,16].includes(s.steps || 8) && takte.every(k => k.length === (s.steps || 8)));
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
// Der Stückspieler und die Aufnahme verwenden dasselbe Notenraster.
const P = W.PROFISTUECKE;
for (const [i,s] of P.entries()) {
  const noten = F.ablauf(s);
  pr(s.id+' vollständige Form', noten.length>=32 && new Set(noten.map(k=>k.muster)).size>=24);
  pr(s.id+' Tempo und Übetempo', s.bpm<=140 && s.bpm/2>=30);
  pr(s.id+' jede Antwort gleich lang', F.vormachen(noten)===noten.map(k=>k.muster+'.'.repeat(s.steps)).join(''));
  pr(s.id+' absolute Nummern', s.teile.every((teil,j)=>F.ablauf(s,j).every(k=>noten[k.nr-1].muster===k.muster)));
  pr(s.id+' Abschnittstipps',s.teile.every((t,j)=>W.StueckStimme[1000+20*i+j]?.text===t.tipp && t.tipp.length>20));
  pr(s.id+' MP3 vorhanden',fs.statSync(new URL('../../gitarrenstudio-assets/'+s.id+'.mp3',import.meta.url)).size>100000);
}
pr('Nachtfahrt beginnt mit drei Kicks und einer Snare',F.ablauf(P[0])[0].muster==='K...K...K...N...');
pr('Zwei Melodiesaiten',Array.from('0123456',k=>F.spalte(k).tab).join('|')===' 0    | 1    | 3    |0     |1     |3     |5     ');
pr('Voicings',F.spalte('E').tab==='0002  ' && F.spalte('A').tab==='01220 ' && F.spalte('D').tab==='2320  ');
pr('Unabhängige Spuren',F.spur('K.1.gDA3NSX','saiten')==='..1..DA3...' && F.spur('K.1.gDA3NSX','puls')==='K...g...NSX' && F.spur('K.1.gDA3NSX','klick')==='.'.repeat(11));
pr('Achtel, Triolen und Sechzehntel', F.zaehlzeit(7,8)==='4&' && F.zaehlzeit(11,12)==='4le' && F.zaehlzeit(14,16)==='4&');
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
pr('verpasst: Stimme 40, verpasster Anschlag', u.stimme === 40 && /fehlt der Anschlag/.test(u.message) && /52 BPM/.test(u.message));
pr('Zusatzschlag verhindert Temposprung',!F.urteil([gut(0)],80,f,[.1]).nextBpm);
pr('Sechzehntel in Takt 1', /Takt 13 auf 4a/.test(F.urteil([fr(15),gut(16)],104,{von:13,steps:16}).message));
pr('Triole in Takt 2', /Takt 26 auf 1te/.test(F.urteil([gut(10),ms(13)],90,{von:25,steps:12}).message));
const html = fs.readFileSync(new URL('../../gitarrenstudio.html', import.meta.url), 'utf8');
pr('Seite lädt stuecke.js vor studio.js', html.indexOf('stuecke.js') > 0 && html.indexOf('stuecke.js') < html.indexOf('studio.js?'));
pr('Dialog und Knopf vorhanden', /<dialog id="stuecke"/.test(html) && /id="stueckOeffnen"/.test(html));
console.log(`${ok} bestanden, ${rot} rot`);
process.exit(rot ? 1 : 0);
