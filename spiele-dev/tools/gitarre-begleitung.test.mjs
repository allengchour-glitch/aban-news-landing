// Begleitung des Gitarrenstudios: reine Rechnung (ohne Browser) und Verdrahtung.
// Aufruf: node spiele-dev/tools/gitarre-begleitung.test.mjs
import { createRequire } from 'node:module';
import fs from 'node:fs';
const B = createRequire(import.meta.url)('../../gitarrenstudio-assets/begleitung.js');
let ok = 0, rot = 0;
const pruefe = (name, wahr) => { if (wahr) ok++; else { rot++; console.log('ROT ' + name); } };
const bass = (p, s) => B.takte(p, s).map(x => x[0]);

pruefe('Art: Schläge', B.art('K.T.K.T.') === 'perc');
pruefe('Art: Akkorde', B.art('K.E.K.A.') === 'akkord');
pruefe('Art: Solo', B.art('0.2.4.6.') === 'solo');
pruefe('Art: Akkord geht vor Solo', B.art('E.0.2...') === 'akkord');
pruefe('Schläge: vier Takte Em C G D', bass('K.T.', 8).join() === [40,40,40,40,36,36,36,36,43,43,43,43,38,38,38,38].join());
pruefe('Solo: Am F C G', bass('0.1.', 8).filter((_, i) => i % 4 === 0).join() === '45,41,36,43');
pruefe('Akkord: Bass folgt je Viertel', bass('E...A...D.......', 8).join() === '40,40,45,45,38,38,38,38');
pruefe('Akkord: vor dem ersten Akkord gilt der letzte der Schleife', bass('K.K.A.....D.....', 8).join() === '38,38,45,45,45,38,38,38');
pruefe('Akkord: Sechzehntel', bass('E.......A.......', 16).join() === '40,40,45,45');
pruefe('Akkord: Triolen', bass('E..A..D..E..', 12).join() === '40,45,38,40');
pruefe('Akkordtöne E-Moll', B.takte('E.......', 8)[0][1].join() === '52,55,59');
pruefe('Akkordtöne A-Moll', B.takte('A.......', 8)[0][1].join() === '57,60,64');
pruefe('Akkordtöne D-Dur', B.takte('D.......', 8)[0][1].join() === '50,54,57');

function wechsel(pattern, steps, runden = 1) {
  const plan = {kind: 'akkord', takte: B.takte(pattern, steps)};
  return Array.from({length: plan.takte.length * runden}, (_, i) => B.viertel(i, plan)).flat();
}
const gerade = wechsel('E.A...D.', 8);
pruefe('Wechsel auf zwei und vier', gerade.filter(e => e.art === 'bass').map(e => [e.at, e.midi].join('/')).join() === '0/40,1/45,2/45,3/38');
const achtel = wechsel('E..A.D..', 8, 2);
pruefe('Wechsel beginnt auf dem Und, auch beim zweiten Durchgang', achtel.filter(e => e.art === 'flaeche').map(e => e.at).join() === '0,1.5,2.5,4,5.5,6.5');
pruefe('Vor dem Und klingt noch der vorige Akkord', bass('E..A.D..', 8).join() === '40,40,45,38');
const eng = wechsel('EA.D....A...D...', 16);
pruefe('Mehrere Akkorde im ersten Viertel', eng.filter(e => e.art === 'bass' && e.at < 1).map(e => e.at).join() === '0,0.25,0.75');
const triolen = wechsel('E.A.D.......', 12);
pruefe('Wechsel auf dem dritten Triolenschlag', triolen.some(e => e.art === 'bass' && e.at === 2 / 3 && e.midi === 45));
for (const art of ['bass', 'flaeche']) {
  pruefe(art + ' blendet vor dem nächsten Akkord aus', [gerade, achtel, eng, triolen].every(folge =>
    folge.filter(e => e.art === art).every((e, i, liste) => e.dauer > 0 && (!i || liste[i - 1].at + liste[i - 1].dauer <= e.at))));
}

const perc = { takte: B.takte('K.T.K.T.', 8), kind: 'perc' };
const akk = { takte: B.takte('E...A...', 8), kind: 'akkord' };
const solo = { takte: B.takte('0.2.4.6.', 8), kind: 'solo' };
const arten = (k, p) => B.viertel(k, p).map(e => e.art).join();
pruefe('Schläge: Bass und Fläche auf 1', arten(0, perc) === 'bass,flaeche');
pruefe('Schläge: nichts auf 2 (kein Becken)', arten(1, perc) === '');
pruefe('Schläge: Bass auf 3 eine Quinte höher', B.viertel(2, perc)[0].midi === 47);
pruefe('Schläge: Takt 2 ist C', B.viertel(4, perc)[0].midi === 36);
pruefe('Schläge: nach vier Takten von vorn', B.viertel(16, perc)[0].midi === 40);
pruefe('Solo: Becken auf jedem Und', [0, 1, 2, 3].every(k => B.viertel(k, solo).some(e => e.art === 'becken' && e.at === k + .5)));
pruefe('Akkord: Bass auf 3 folgt dem Akkord (A)', B.viertel(2, akk)[0].midi === 45);
pruefe('Akkord: Fläche auf 1 und 3, je kürzer als zwei Viertel', [0, 2].every(k => B.viertel(k, akk).some(e => e.art === 'flaeche' && e.dauer < 2)));
pruefe('Kein Ereignis vor seinem Viertel', [perc, akk, solo].every(p => Array.from({length: 32}, (_, k) => k).every(k => B.viertel(k, p).every(e => e.at >= k && e.at < k + 1))));
// Tonvorrat: Solo-Begleitung nur mit Tönen der C-Dur-Leiter (H C D E F G A der Soli).
const leiter = new Set([0, 2, 4, 5, 7, 9, 11]);
pruefe('Solo: nur leitereigene Töne', B.takte('0.', 8).every(([b, a]) => [b, ...a].every(m => leiter.has(m % 12))));

const audio = fs.readFileSync(new URL('../../gitarrenstudio-assets/audio.js', import.meta.url), 'utf8');
const studio = fs.readFileSync(new URL('../../gitarrenstudio-assets/studio.js', import.meta.url), 'utf8');
const seite = fs.readFileSync(new URL('../../gitarrenstudio.html', import.meta.url), 'utf8');
pruefe('audio.js: nie im Takt-Test und nie über einem Song', /if \(backing && !song && !practice && window\.Begleitung\)/.test(audio));
pruefe('audio.js: stop() beendet die Begleitung', /function stop\(\) \{[\s\S]{0,200}window\.Begleitung\.stop\(\)/.test(audio));
pruefe('studio.js: nur beim Mitspielen', /backing:!practice&&!echo,/.test(studio));
pruefe('Seite lädt begleitung.js vor audio.js', seite.indexOf('begleitung.js') > 0 && seite.indexOf('begleitung.js') < seite.indexOf('assets/audio.js'));
console.log(`${ok} bestanden, ${rot} rot`);
process.exit(rot ? 1 : 0);
