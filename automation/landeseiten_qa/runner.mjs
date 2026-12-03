// runner.mjs — arbeitet seiten.json mit höchstens 2 Browsern ab (wiederaufnehmbar: Ordner mit DONE werden übersprungen).
//   nohup /opt/node22/bin/node runner.mjs > runner.log 2>&1 &
// Schutz der Shop-IP: höchstens 2 gleichzeitig, 4 s Abstand zwischen Starts, bei HTTP 403/429 5 Minuten Pause und ein zweiter Versuch, nach 3 Sperren in Folge Abbruch.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';

const HIER = path.dirname(new URL(import.meta.url).pathname);
const LISTE = JSON.parse(fs.readFileSync(path.join(HIER, 'seiten.json'), 'utf8'));
const OUT = path.join(HIER, 'out');
const PARALLEL = +process.env.PARALLEL || 2;
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const schlafen = (ms) => new Promise((r) => setTimeout(r, ms));

const fertig = (dir) => fs.existsSync(path.join(dir, 'DONE'));
const lauf = (job) => new Promise((resolve) => {
  const dir = path.join(OUT, job.batch, job.slug);
  fs.mkdirSync(dir, { recursive: true });
  const args = [path.join(HIER, 'seite_qa.mjs'), job.url, dir];
  if (job.kaufweg) args.push('--kaufweg');
  const p = spawn('/opt/node22/bin/node', args, { stdio: ['ignore', 'pipe', 'pipe'] });
  let err = '';
  p.stderr.on('data', (d) => { err += d; });
  const t = setTimeout(() => { p.kill('SIGKILL'); }, 300000);
  p.on('close', (code) => { clearTimeout(t); resolve({ code, err: err.slice(0, 300) }); });
});
const status = (job) => {
  try { const m = JSON.parse(fs.readFileSync(path.join(OUT, job.batch, job.slug, 'm.json'), 'utf8')); return m.status; } catch (e) { return null; }
};

const offen = LISTE.jobs.filter((j) => !fertig(path.join(OUT, j.batch, j.slug)));
log(`${LISTE.jobs.length} Seiten, ${offen.length} offen, parallel ${PARALLEL}`);
let idx = 0, aktiv = 0, gesperrtInFolge = 0, abbruch = false, erledigt = 0;
await new Promise((fertigAlle) => {
  const naechster = async () => {
    if (abbruch) { if (aktiv === 0) fertigAlle(); return; }
    if (idx >= offen.length) { if (aktiv === 0) fertigAlle(); return; }
    const job = offen[idx++]; aktiv++;
    (async () => {
      await schlafen(4000);
      let r = await lauf(job); let s = status(job);
      if (s === 403 || s === 429) {
        log(`SPERRE ${s} bei ${job.slug} — 5 min Pause`); await schlafen(300000);
        r = await lauf(job); s = status(job);
        if (s === 403 || s === 429) { gesperrtInFolge++; log(`weiter gesperrt (${gesperrtInFolge} in Folge)`); if (gesperrtInFolge >= 3) { abbruch = true; log('ABBRUCH: 3 Sperren in Folge'); } }
        else gesperrtInFolge = 0;
      } else gesperrtInFolge = 0;
      const dir = path.join(OUT, job.batch, job.slug);
      if (fs.existsSync(path.join(dir, 'm.json')) && fs.existsSync(path.join(dir, 'd.json')) && !(s === 403 || s === 429)) fs.writeFileSync(path.join(dir, 'DONE'), new Date().toISOString());
      erledigt++;
      log(`[${erledigt}/${offen.length}] ${job.batch} ${job.slug} status=${s} rc=${r.code}${r.err ? ' err=' + r.err.replace(/\s+/g, ' ').slice(0, 120) : ''}`);
      aktiv--; naechster();
    })();
  };
  for (let i = 0; i < PARALLEL; i++) naechster();
});
log('FERTIG', fs.readdirSync(OUT).map((b) => `${b}: ${fs.readdirSync(path.join(OUT, b)).filter((s) => fertig(path.join(OUT, b, s))).length}`).join(' | '));
