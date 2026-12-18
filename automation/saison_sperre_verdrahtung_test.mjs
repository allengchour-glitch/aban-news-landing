// Verdrahtungstest T1: Saison-Gate muss in JEDEM Poster-Kandidatenfilter haengen (Modultest allein beweist die Verdrahtung nicht).
// node automation/saison_sperre_verdrahtung_test.mjs   (Exit 1 bei Fehler)
import fs from 'fs';
const f = [];
const lies = p => fs.readFileSync(new URL('./' + p, import.meta.url), 'utf8');
// 1) socialPause ruft das Saison-Gate VOR dem Early-Return auf
const sp = lies('lib/social_pause.mjs');
const i = sp.indexOf('export function socialPause'), gate = sp.indexOf('saisonGrund(row', i), fr = sp.indexOf('if (!schluessel.size) return', i);
if (!(i > 0 && gate > i && gate < fr)) f.push('social_pause.mjs: saisonGrund(row …) muss vor «if (!schluessel.size) return» stehen');
// 2) jeder Zeilen-Poster filtert ready-Zeilen ueber socialPause(…) im Kandidatenfilter
for (const [p, muster] of [['metricool_tiktok_post.mjs', /&& !socialPause\(\{ id: get\(r, 'id'\)/], ['ig_karussell_post.mjs', /&& !socialPause\(\{ slug:/], ['story-autopost-meta.mjs', /&& !socialPause\(\{ id: r\[idx\.id\] \}/],
  ['social-autopost-meta.mjs', /!socialPause\(\{ id: r\[idx\.id\], caption:/], ['meta_reel_post.mjs', /&& !socialPause\(\{ id: r\[idx\.id\]/]])
  if (!muster.test(lies(p))) f.push(p + ': socialPause-Filter im Kandidatenfilter fehlt');
// 3) Pinterest (Shop-Kandidaten, keine Queue-Zeile): eigener Aufruf
const pin = lies('metricool_pinterest_pin.mjs');
if (!/import \{ saisonGrund, bezugsDatum \} from '\.\/lib\/saison_sperre\.mjs'/.test(pin) || !/saisonGrund\(\{ titel: p\.title/.test(pin)) f.push('metricool_pinterest_pin.mjs: saisonGrund im Kandidatenfilter fehlt');
// 4) kein Poster schreibt wegen der Saison einen Status (Zeile bleibt ready)
if (/saison[^\n]{0,80}(setzen|status\] =|writeLedger)/i.test(sp)) f.push('social_pause.mjs: Saison-Gate darf nichts schreiben');
console.log(f.length ? f.map(x => '✗ ' + x).join('\n') : '') ;
console.log(`SAISON-VERDRAHTUNG ${f.length ? 'ROT' : 'OK'} · 5 Zeilen-Poster + Pinterest + Gate-Reihenfolge`);
process.exit(f.length ? 1 : 0);
