// Test ohne Netz und ohne Schlüssel: node automation/gitarre_stimme_probe_test.mjs
import fs from 'node:fs';
import { plan, zeichen, sauber } from './gitarre_stimme_probe.mjs';
let ok = 0, rot = 0;
const pruefe = (n, w) => { if (w) ok++; else { rot++; console.log('ROT ' + n); } };
const { saetze } = JSON.parse(fs.readFileSync(new URL('./gitarre_stimme_probe.json', import.meta.url), 'utf8'));
const voll = plan(saetze, ['eleven_multilingual_v2', 'eleven_v3']);
pruefe('drei Sätze, je drei Aufnahmen', saetze.length === 3 && voll.length === 9);
pruefe('ohne Regie-Modell nur zwei je Satz', plan(saetze, ['eleven_multilingual_v2']).length === 6);
pruefe('v4 geht vor v3', plan(saetze, ['eleven_v3', 'eleven_v4'])[2].model === 'eleven_v4');
pruefe('Regie-Fassung trägt Tags und die Sprache', voll[2].text.includes('[') && voll[2].sprache === 'de');
pruefe('«wie bisher» ohne Stil, «lebendig» mit Stil', voll[0].settings.style === 0 && voll[1].settings.style > .3 && voll[1].settings.stability < voll[0].settings.stability);
pruefe('multilingual_v2 ohne language_code', voll.filter(a => a.model === 'eleven_multilingual_v2').every(a => !a.sprache));
pruefe('Dateinamen eindeutig', new Set(voll.map(a => a.datei)).size === voll.length);
pruefe('Zeichen gezählt und unter dem Deckel 1500', zeichen(voll) === voll.reduce((n, a) => n + a.text.length, 0) && zeichen(voll) < 1500);
pruefe('Schlüssel wird ersetzt', sauber('x geheim y geheim', 'geheim') === 'x *** y ***' && sauber('abc', '') === 'abc');
pruefe('keine Tags in den Fassungen ohne Regie', saetze.every(s => !/\[/.test(s.alt + s.neu)));
console.log(`${ok} bestanden, ${rot} rot`);
process.exit(rot ? 1 : 0);
