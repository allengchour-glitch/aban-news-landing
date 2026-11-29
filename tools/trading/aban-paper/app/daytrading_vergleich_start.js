// Offline-CLI: node daytrading_vergleich_start.js daten.json neuer-bericht.json
import fs from 'node:fs';
import crypto from 'node:crypto';
import {compareMarkets} from './daytrading_vergleich.js';
const [, , input, output] = process.argv;
if (!input || !output) throw Error('Aufruf: node daytrading_vergleich_start.js daten.json neuer-bericht.json');
const bytes = fs.readFileSync(input), data = JSON.parse(bytes);
const report = compareMarkets(data.markets);
report.protocolVersion = 1;
report.codeSha256 = Object.fromEntries(['daytrading_kern.js', 'daytrading_vergleich.js'].map(name =>
  [name, crypto.createHash('sha256').update(fs.readFileSync(new URL(name, import.meta.url))).digest('hex')]));
report.source = data.source;
report.fetchedAt = data.fetched_at;
report.inputSha256 = crypto.createHash('sha256').update(bytes).digest('hex');
fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n', {flag: 'wx'});
console.log(JSON.stringify({from: report.from, to: report.to, rows: report.rowsPerMarket,
  results: report.results.map(({symbol, name, count, net, fees, winRate, drawdownAtCloses}) => ({symbol, name, count, net, fees, winRate, drawdownAtCloses}))}, null, 2));
