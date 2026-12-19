// sport_tag_test.mjs — Kanarien, Mutationsprobe, Gleichlauf JS=PY, Typ-Tor und Verdrahtung der Sport-Tag-Regel (19.12.2026).
// NUR LESEN, kein Netz. node automation/sport_tag_test.mjs   (PROBE=<datei.json> mit ["titel",…] fuer weitere Gleichlauf-Proben)
// Exit 0 nur bei 0 falschen Kanarien, jeder Regelgruppe bewacht (JS und PY), 0 Abweichungen JS≠PY, Typ-Tor ok, Importer + Aufseher verdrahtet.
import { sportVerdient, sportTagsPruefen, REGEL, SCHUTZ, kanarienFehler } from './sport_tag.mjs';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const hier = path.dirname(new URL(import.meta.url).pathname);
const f = kanarienFehler();
for (const k of f) console.log(`  ✗ «${k[0]}» soll ${k[1]}`);
console.log(`JS-Kanarien ${REGEL.kanarien.length - f.length}/${REGEL.kanarien.length}`);
// Mutationsprobe: jede Gruppe einzeln abschalten — mindestens ein Kanarienvogel MUSS kippen, sonst ist die Gruppe unbewacht.
const tot = f.length ? SCHUTZ : SCHUTZ.filter((s) => kanarienFehler(new Set([s])).length === 0);
console.log(`JS-Mutationsprobe ${SCHUTZ.length - tot.length}/${SCHUTZ.length}${tot.length ? ' — unbewacht: ' + tot.join(', ') : ''}`);
// Typ-Tor: nur «Sport & Outdoor» wird geprueft; Sneaker-Typ behaelt sport; verdiente Tags bleiben; fremde Tags bleiben.
const tor = [];
const T = ['sport', 'outdoor', 'fitness', 'cj-real', 'dropship', 'neuheit'];
const a = sportTagsPruefen('Babyphone mit 4,3-Zoll-Monitor', 'Sport & Outdoor', T);
if (a.join() !== 'cj-real,dropship,neuheit') tor.push('Babyphone behält Sport-Tags: ' + a.join());
const b = sportTagsPruefen('Wanderrucksack 60 Liter aus Nylon', 'Sport & Outdoor', T);
if (b.join() !== T.join()) tor.push('Wanderrucksack verliert Tags: ' + b.join());
const c = sportTagsPruefen('Babyphone mit 4,3-Zoll-Monitor', 'Sportschuhe', T);
if (c.join() !== T.join()) tor.push('Fremdtyp wird angefasst: ' + c.join());
const d = sportTagsPruefen('Babyphone', 'Sport & Outdoor', ['cj-real', 'dropship']);
if (d.join() !== 'cj-real,dropship') tor.push('Liste ohne Sport-Tags verändert');
console.log(`Typ-Tor ${4 - tor.length}/4${tor.length ? ' — ' + tor.join('; ') : ''}`);
// Gleichlauf JS=PY
const proben = REGEL.kanarien.map((k) => k[0]);
proben.push('Fahrrad-Rücklicht', 'FAHRRAD-RÜCKLICHT', 'Grösse Wanderschuhe', 'Straße Passport Transportbox', 'Rucksack für Ärzte', 'Sport-Büstenhalter', 'Rädertasche', 'Sprungseil ÖKO');
if (process.env.PROBE && fs.existsSync(process.env.PROBE)) proben.push(...JSON.parse(fs.readFileSync(process.env.PROBE, 'utf8')));
const tmp = path.join(os.tmpdir(), `sport_tag_gleichlauf_${process.pid}.json`);
fs.writeFileSync(tmp, JSON.stringify(proben));
let py;
try {
  py = JSON.parse(execFileSync('python3', ['-c', `
import json,sys
sys.path.insert(0, ${JSON.stringify(hier)})
import sport_tag_wache as W
P=json.load(open(${JSON.stringify(tmp)}, encoding='utf-8'))
out=[W.verdient(t) for t in P]
mut=[]
for g in list(W.REGEL['ja'])+list(W.REGEL['nein']):
    rx=W.baue(ausser={g})
    if all(W.verdient(t,rx)==s for t,s in W.REGEL['kanarien']): mut.append(g)
fr=[t for t,sl in W.REGEL['fremd_kanarien'] if W.klar_falsch(t)!=sl]
print(json.dumps({"out":out,"mut":mut,"fremd":fr}))`], { maxBuffer: 1 << 28 }).toString());
} finally { fs.unlinkSync(tmp); }
console.log(`PY-Mutationsprobe ${SCHUTZ.length - py.mut.length}/${SCHUTZ.length}${py.mut.length ? ' — unbewacht: ' + py.mut.join(', ') : ''}`);
console.log(`PY-Fremd-Kanarien ${REGEL.fremd_kanarien.length - py.fremd.length}/${REGEL.fremd_kanarien.length}${py.fremd.length ? ' — falsch: ' + py.fremd.join('; ') : ''}`);
let ab = 0;
proben.forEach((t, i) => { if (sportVerdient(t) !== py.out[i]) { ab++; if (ab <= 10) console.log(`  ≠ «${t}» JS ${sportVerdient(t)} PY ${py.out[i]}`); } });
console.log(`Gleichlauf ${proben.length - ab}/${proben.length} (Abweichungen ${ab})`);
// Verdrahtung: Importer ruft das Tor NACH der Tag-Bildung und VOR dem Anlegen; Aufseher startet die Wache.
const v = [];
const cf = fs.readFileSync(path.join(hier, 'cj_category_fill.mjs'), 'utf8');
const iImp = cf.indexOf("from './sport_tag.mjs'"), iRuf = cf.indexOf('tagsFinal=sportTagsPruefen('), iBau = cf.indexOf("let tagsFinal=[...(process.env.WAREHOUSE");
const iSet = Math.max(cf.indexOf('sgql(st,SET,'), cf.indexOf('sgql(t, SET,'));
if (iImp < 0 || iRuf < 0) v.push('cj_category_fill.mjs: Tor fehlt');
else {
  if (iRuf < iBau) v.push('Tor steht VOR der Tag-Bildung');
  if (iSet >= 0 && iRuf > iSet) v.push('Tor steht NACH dem Anlegen');
}
const ak = fs.readFileSync(path.join(hier, 'fixer_keepalive.sh'), 'utf8');
if (!/sport_tag_wache\.py --kanarien/.test(ak)) v.push('fixer_keepalive.sh: Wache-Start (--kanarien) fehlt');
if (/^[^#\n]*SCHARF=1[^\n]*sport_tag_wache/m.test(ak)) v.push('fixer_keepalive.sh: Wache darf im Aufseher NICHT scharf laufen');
console.log(`Verdrahtung ${3 - v.length}/3${v.length ? ' — ' + v.join('; ') : ''}`);
process.exit(f.length || tot.length || tor.length || py.mut.length || py.fremd.length || ab || v.length ? 1 : 0);
