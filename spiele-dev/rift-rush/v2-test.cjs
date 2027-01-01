// Rift Rush v2 – kopflose Prüfungen: Verdrahtung, Daten, Kampfmechanik,
// CPU-Kalibrierung (Simulation mit der echten Engine). Keine Browser nötig.
// Aufruf aus dem Repo-Wurzelverzeichnis: node spiele-dev/rift-rush/v2-test.cjs
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const root = path.join(__dirname, '..', '..');
const dir = path.join(root, 'assets', 'rift-rush', 'v1');
let gut = 0, schlecht = 0;
const warnungen = [];
function ok(bedingung, name) {
  if (bedingung) { gut++; }
  else { schlecht++; console.log('ROT: ' + name); }
}
function warn(text) { warnungen.push(text); console.log('WARNUNG: ' + text); }

// ---------- 1. Syntax aller Module ----------
const module26 = ['arena','audio','battlehud','benchmark','blood','career','cloudsave','data',
  'engine','fighters','fractures','input','inviteqr','japan','link','menu','motion','nova',
  'online','party','profiles','progress','render','replay','spectacle','techniques'];
for (const name of module26) {
  const file = path.join(dir, name + '.js');
  const head = fs.readFileSync(file, 'utf8').slice(0, 400);
  if (head.includes('503 Backend')) { warn(name + '.js ist in der Arbeitskopie eine 503-Fehlerseite (Download-Artefakt der Baseline), nicht geprüft'); continue; }
  try { execFileSync(process.execPath, ['--check', file], { stdio: 'pipe' }); gut++; }
  catch { schlecht++; console.log('ROT: node --check ' + name + '.js'); }
}

// ---------- 2. Module kopflos laden (Stubs nur für Audio/Tinte) ----------
const lade = name => fs.readFileSync(path.join(dir, name + '.js'), 'utf8');
const quelle = [
  'const AudioFX={play(){},scene(){},track(){}};',
  'const InkFX={hit(){},crush(){},step(){}};',
  lade('data'), lade('japan'), lade('arena'), lade('techniques'), lade('nova'), lade('progress'), lade('engine'),
].join('\n;\n');
const testcode = `
;(function(){
  const out={};
  // --- Daten & Verdrahtung ---
  out.rosterLen=roster.length;
  out.rin=roster[36]&&roster[36].id;
  out.rinIndex=roster[36]&&roster[36].index;
  out.rinMoves=roster[36]&&roster[36].moves.map(m=>m.id).join(',');
  out.japanIds=roster.slice(24,36).map(h=>h.id).join(',');
  out.idsUnique=new Set(roster.map(h=>h.id)).size;
  out.eyeXLen=eyeX.length;
  out.diffs=diffs.join('|');
  out.botLevels=botLevels.map(p=>p.delay);
  out.techCounts=roster.map(h=>{const l=Techniques.list(h);return l?l.length:0});
  out.novaCounts=roster.map(h=>{const l=Nova.list(h);return l?l.length:0});
  out.moveCounts=roster.map(h=>h.moves.length);
  out.rinTech=Techniques.list(roster[36]).map(m=>m.name).join('|');
  out.rinNova=Nova.list(roster[36]).map(m=>m.name).join('|');
  out.goal36=Progress.rank({heroes:Array.from({length:36},(_,i)=>i)}).earned;
  out.goal37=Progress.rank({heroes:Array.from({length:37},(_,i)=>i)}).earned;
  // --- Kampfmechanik ---
  const slot=(hero,level)=>({hero,device:-1,level,tag:'CPU',display:roster[hero].name,tint:'#ffffff'});
  const duel=(a,b,extra={})=>new Fight({tab:0,mode:0,stage:0,rounds:1,hp:850,time:0,power:0,speed:1,
    breakable:false,smooth:true,chaos:true,low:true,blood:false,fractures:false,numbers:false,
    seed:7,...extra,slots:[slot(a[0],a[1]),slot(b[0],b[1])]});
  // Rin kämpft: Fertigkeit, Fernkampf und Ultimate über die Engine auslösen.
  const f1=duel([36,3],[0,3]);
  f1.phase='play';
  const [rin,gegner]=f1.units;
  rin.energy=100;
  let fehler='';
  try{
    f1.skill(rin,gegner); for(let i=0;i<240;i++)f1.step(1/60,()=>({}));
    f1.ranged(rin,gegner); for(let i=0;i<240;i++)f1.step(1/60,()=>({}));
    rin.energy=100; f1.ultimate(rin,gegner); for(let i=0;i<300;i++)f1.step(1/60,()=>({}));
  }catch(e){fehler=String(e&&e.message||e)}
  out.rinFehler=fehler;
  out.rinSchaden=850-gegner.hp;
  // K.-o.-Zeitlupe
  const f2=duel([0,3],[1,3]); f2.phase='play';
  const [a2,b2]=f2.units; b2.hp=5;
  f2.hit(a2,b2,10,100,-100,{});
  out.slowmo=f2.slowmo;
  out.stopWert=f2.stop;
  // --- CPU-Kalibrierung: Stufe 4 gegen Stufe 3 ---
  function match(hA,hB,lvA,lvB,seed){
    const g=duel([hA,lvA],[hB,lvB],{seed});
    let steps=0;
    while(g.phase!=='done'&&steps<14400){g.step(1/60,()=>({}));steps++}
    return {winner:g.phase==='done'?g.winner:-1,steps};
  }
  const paare=[[0,1],[2,3],[5,8],[36,0]];
  let s4=0,s3=0,remis=0,runden=0;
  for(const [ha,hb] of paare)for(const seed of [11,22,33,44]){
    let r=match(ha,hb,4,3,seed); runden++;
    if(r.winner===0)s4++;else if(r.winner===1)s3++;else remis++;
    r=match(hb,ha,3,4,seed); runden++;
    if(r.winner===1)s4++;else if(r.winner===0)s3++;else remis++;
  }
  out.kalib={s4,s3,remis,runden};
  // Spiegel-Sanity: Stufe 3 gegen Stufe 3, drei Helden, beide Seiten
  // müssen vorkommen (einzelne Helden haben richtungsabhängige Eigenheiten).
  let links=0,rechts=0;
  for(const h of [0,2,5])for(const seed of [3,5,7,9]){
    const r=match(h,h,3,3,seed);if(r.winner===0)links++;else if(r.winner===1)rechts++;
  }
  out.spiegel={links,rechts};
  return out;
})()`;
let R;
try {
  R = eval(quelle + testcode);
} catch (e) {
  console.log('ROT: Module laden/Simulation: ' + (e && e.stack || e));
  process.exit(1);
}

// ---------- 3. Auswertung ----------
ok(R.rosterLen === 37, 'roster hat 37 Kämpfer (ist ' + R.rosterLen + ')');
ok(R.rin === 'rin' && R.rinIndex === 36, 'Rin liegt auf Index 36');
ok(R.rinMoves === 'rin-0,rin-1,rin-2', 'Rin-Moves verdrahtet (' + R.rinMoves + ')');
ok(R.japanIds === 'hayate,hikari,shin,hotaru,rei,daichi,tsubaki,riku,kaede,shiro,aoi,yoru',
  'Japan-Helden unverändert auf 24–35 (' + R.japanIds + ')');
ok(R.idsUnique === 37, 'alle Helden-IDs eindeutig');
ok(R.eyeXLen === 37, 'eyeX hat 37 Einträge');
ok(R.diffs === 'Leicht|Mittel|Schwer|Extrem|Alptraum', 'diffs mit Alptraum (' + R.diffs + ')');
ok(R.botLevels.length === 5 && R.botLevels[4] < R.botLevels[3], 'botLevels: Stufe 4 reagiert schneller als Stufe 3');
ok(JSON.stringify(R.botLevels.slice(0, 4)) === JSON.stringify([0.255, 0.31, 0.125, 0.082]),
  'botLevels 0–3 unverändert');
ok(R.techCounts.every(n => n === 4), 'jeder Held hat 4 Techniken');
ok(R.novaCounts.every(n => n === 2), 'jeder Held hat 2 Nova-Moves');
ok(R.moveCounts.every(n => n === 3), 'jeder Held hat 3 Roster-Moves');
ok(R.rinTech.includes('Kettenhaken') && R.rinNova.includes('Ankerwurf'), 'Rin-Techniken/Nova benannt');
ok(!R.goal36.some(n => n.startsWith('Meister')), 'Ziel «Meister» mit 36 Helden noch offen');
ok(R.goal37.some(n => n.startsWith('Meister')), 'Ziel «Meister» mit 37 Helden erreicht');
ok(R.rinFehler === '', 'Rin-Angriffe laufen fehlerfrei (' + R.rinFehler + ')');
ok(R.rinSchaden > 0, 'Rin verursacht Schaden (' + R.rinSchaden + ')');
ok(R.slowmo > 0, 'K. o. löst Zeitlupe aus (' + R.slowmo + ')');
console.log('Kalibrierung Stufe 4 vs 3: ' + R.kalib.s4 + ' : ' + R.kalib.s3 +
  ' (Remis ' + R.kalib.remis + ', ' + R.kalib.runden + ' Kämpfe)');
ok(R.kalib.s4 > R.kalib.s3, 'Stufe 4 schlägt Stufe 3 in der Simulation');
console.log('Spiegel Stufe 3 vs 3: links ' + R.spiegel.links + ', rechts ' + R.spiegel.rechts);
ok(R.spiegel.links >= 2 && R.spiegel.rechts >= 2, 'Spiegelduelle nicht einseitig');

// ---------- 4. HTML-Abgleich ----------
const html = fs.readFileSync(path.join(root, 'rift-rush.html'), 'utf8');
ok(html.includes('37 Helden'), 'HTML nennt 37 Helden');
ok(!html.includes('<style'), 'kein Inline-CSS in der HTML (Keyframes liegen in externen CSS-Dateien)');
for (const param of ['spielton=11', 'mobil=3', 'bruch=5', 'menu.js?vierkampf='+require('node:crypto').createHash('sha256').update(fs.readFileSync(path.join(dir,'menu.js'))).digest('hex').slice(0,12), 'bilanz=6', 'fortschritt=1'])
  ok(html.includes(param), 'Cache-Parameter ' + param + ' gesetzt');
for (const m of html.matchAll(/src="\/assets\/rift-rush\/v1\/([a-z]+)\.js/g))
  ok(fs.existsSync(path.join(dir, m[1] + '.js')), 'Modul ' + m[1] + '.js vorhanden');

console.log('---');
console.log('gut: ' + gut + ', schlecht: ' + schlecht + ', Warnungen: ' + warnungen.length);
process.exit(schlecht ? 1 : 0);
