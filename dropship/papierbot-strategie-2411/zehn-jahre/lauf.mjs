// Verteilt alle Zeitfenster x Profile auf mehrere Prozesse und schreibt je Lauf eine Zeile in ergebnis.jsonl. Aufruf: node lauf.mjs <datenordner> <ergebnis.jsonl> [profile,komma] [spreadBps]
import { execFile } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const [dir, outf, profs = 'scalping-aggressiv-v1,scalping-v1,scalping-risiko-v1', sp = '2'] = process.argv.slice(2);
const here = path.dirname(fileURLToPath(import.meta.url)), MON = ['01','04','07','10'], jobs = [];
const fertig = fs.existsSync(outf) ? new Set(fs.readFileSync(outf, 'utf8').split('\n').filter(Boolean).map(l => { const j = JSON.parse(l); return j.ym + '|' + j.start + '|' + j.profile + '|' + j.spreadBps; })) : new Set();
for (let y = 2018; y <= 2026; y++) for (const m of MON) { const ym = `${y}-${m}`; if (ym < '2018-07' || ym > '2026-10') continue; for (const st of (process.env.STARTS || '0,5760').split(',')) for (const p of profs.split(',')) if (!fertig.has(`${ym}|${st}|${p}|${+sp}`)) jobs.push([ym, p, st]); }
let i = 0; const MIN = process.env.MINUTEN || '1440';
async function w() { while (i < jobs.length) { const [ym, p, st] = jobs[i++]; await new Promise(res => execFile('/opt/node22/bin/node', ['--no-warnings', path.join(here, 'fenster.mjs'), dir, ym, p, sp], { env: { ...process.env, MINUTEN: MIN, START: st }, maxBuffer: 1e7, timeout: 1800000 }, (e, so) => { if (!e && so.trim()) fs.appendFileSync(outf, so.trim().split('\n').pop() + '\n'); else console.error('Fehler', ym, p, e && e.message.slice(0, 100)); res(); })); } }
await Promise.all(Array.from({ length: 4 }, w)); console.log('FERTIG', jobs.length);
