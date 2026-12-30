// Rift Rush v2.1 – kopflose Prüfungen: Verdrahtung, Daten, Kampfmechanik,
// CPU-Kalibrierung, Rin-Balance-Korridor, Portrait-Verdrahtung und CSS-Audit
// (Keyframes-Abgleich über alle 7 CSS-Dateien, Touch-Masse). Keine Browser nötig.
// Aufruf aus dem Repo-Wurzelverzeichnis: node spiele-dev/rift-rush/v21-test.cjs
// Enthält alle Prüfungen der v2-Suite (Cache-Parameter auf v2.1-Stand
// nachgezogen) plus die v2.1-Neuerungen.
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
  // --- v2.1: Rundlauf (gleiches Setup wie im v2-Bericht): 7 Helden,
  // Stufe 3, jede Paarung in beiden Richtungen, 2 Samen = 24 Kämpfe je Held.
  const feld=[0,1,2,3,5,8,36];
  const siege={};for(const h of feld)siege[h]=0;
  for(let i=0;i<feld.length;i++)for(let j=0;j<feld.length;j++){
    if(i===j)continue;
    for(const seed of [11,22]){
      const w=match(feld[i],feld[j],3,3,seed).winner;
      if(w===0)siege[feld[i]]++;else if(w===1)siege[feld[j]]++;
    }
  }
  out.rundlauf=feld.map(h=>({h,siege:siege[h]})).sort((a,b)=>b.siege-a.siege);
  // --- v2.1: Grosse Alptraum-Kalibrierung (96 Kämpfe, 12 Samen je
  // Paar/Richtung) – Zielkorridor um den v2-Wert 64:32.
  let g4=0,g3=0;
  for(const [ha,hb] of paare)for(const seed of [11,22,33,44,55,66,77,88,99,110,121,132]){
    let r=match(ha,hb,4,3,seed);if(r.winner===0)g4++;else if(r.winner===1)g3++;
    r=match(hb,ha,3,4,seed);if(r.winner===1)g4++;else if(r.winner===0)g3++;
  }
  out.kalibGross={s4:g4,s3:g3};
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
// --- v2.1: Rin-Balance-Korridor im Rundlauf ---
const rinSiege = (R.rundlauf.find(z => z.h === 36) || {}).siege;
const feldWerte = R.rundlauf.map(z => z.siege).sort((a, b) => a - b);
const feldMedian = feldWerte[Math.floor(feldWerte.length / 2)];
const feldMax = feldWerte[feldWerte.length - 1];
console.log('Rundlauf: ' + R.rundlauf.map(z => rosterName(z.h) + ' ' + z.siege).join(' | ') +
  ' (Median ' + feldMedian + ')');
function rosterName(h) { return ['Kuro','Ryujin','Sora','Vex','?','Yuki','?','?','Raiko'][h] || ('Held ' + h); }
ok(rinSiege >= 10 && rinSiege <= 16, 'Rin im Balance-Korridor 10–16 Siege (ist ' + rinSiege + ')');
ok(rinSiege >= feldMedian, 'Rin mindestens auf Feld-Median (' + rinSiege + ' >= ' + feldMedian + ')');
ok(rinSiege < feldMax, 'Rin nicht an der Feldspitze (' + rinSiege + ' < ' + feldMax + ')');
// --- v2.1: Grosse Kalibrierung bleibt im Korridor um 64:32 ---
console.log('Kalibrierung gross (96 Kämpfe): Stufe 4 : Stufe 3 = ' + R.kalibGross.s4 + ' : ' + R.kalibGross.s3);
ok(R.kalibGross.s4 > R.kalibGross.s3, 'Stufe 4 schlägt Stufe 3 auch in der grossen Messung');
ok(R.kalibGross.s4 >= 56 && R.kalibGross.s4 <= 74,
  'Stufe-4-Siege im Korridor um 64:32 (ist ' + R.kalibGross.s4 + ' von 96)');

// ---------- 4. HTML-Abgleich ----------
const html = fs.readFileSync(path.join(root, 'rift-rush.html'), 'utf8');
ok(html.includes('37 Helden'), 'HTML nennt 37 Helden');
ok(!html.includes('<style'), 'kein Inline-CSS in der HTML (Keyframes liegen in externen CSS-Dateien)');
for (const param of ['spielton=11', 'mobil=3', 'bruch=5', 'menu.js?vierkampf='+require('node:crypto').createHash('sha256').update(fs.readFileSync(path.join(dir,'menu.js'))).digest('hex').slice(0,12), 'bilanz=6', 'fortschritt=1', 'mobile.css?handy=1'])
  ok(html.includes(param), 'Cache-Parameter ' + param + ' gesetzt');
for (const m of html.matchAll(/src="\/assets\/rift-rush\/v1\/([a-z]+)\.js/g))
  ok(fs.existsSync(path.join(dir, m[1] + '.js')), 'Modul ' + m[1] + '.js vorhanden');

// ---------- 5. v2.1: Rin-Portrait statt Emblem-Platzhalter ----------
const dataJs = lade('data');
ok(!dataJs.includes('rinEmblem'), 'data.js: Emblem-Platzhalter (rinEmblem) entfernt');
ok(!dataJs.includes('data:image/svg'), 'data.js: kein eingebettetes SVG-Portrait mehr');
ok(dataJs.includes("image.src='/assets/rift-rush/v1/'+key+'.webp?stil=2'"),
  'data.js: artImage lädt alle Portraits generisch als .webp?stil=2 (auch hero36; ?stil=2 = Cache-Zähler für die neuen Portraits, gleiche Prüfung wie v2.1-Ursprung, nur an die versionierte Adresse angepasst)');
const portraitPfad = path.join(dir, 'hero36.webp');
ok(fs.existsSync(portraitPfad), 'hero36.webp liegt im Asset-Ordner');
if (fs.existsSync(portraitPfad)) {
  const kopf = Buffer.alloc(16);
  const fd = fs.openSync(portraitPfad, 'r'); fs.readSync(fd, kopf, 0, 16, 0); fs.closeSync(fd);
  ok(kopf.toString('ascii', 0, 4) === 'RIFF' && kopf.toString('ascii', 8, 12) === 'WEBP',
    'hero36.webp ist eine echte WebP-Datei (RIFF/WEBP-Kopf)');
  const groesse = fs.statSync(portraitPfad).size;
  ok(groesse > 50000 && groesse < 500000, 'hero36.webp hat plausible Dateigrösse (' + groesse + ' Bytes)');
}

// ---------- 6. v2.1: CSS-Audit (alle 7 Dateien) ----------
const cssDateien = ['style.css', 'party.css', 'mobile.css', 'phonefight.css', 'battlehud.css', 'progress.css', 'career.css'];
const cssTexte = {};
for (const f of cssDateien) {
  const p = path.join(dir, f);
  ok(fs.existsSync(p), 'CSS-Datei vorhanden: ' + f);
  cssTexte[f] = fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : '';
}
const alleCss = Object.values(cssTexte).join('\n');
// Keyframes-Abgleich: jede referenzierte Animation braucht ein @keyframes,
// jedes @keyframes muss referenziert sein (CSS- und JS-Referenzen).
const definiert = new Set();
for (const m of alleCss.matchAll(/@keyframes\s+([A-Za-z0-9_-]+)/g)) definiert.add(m[1]);
const reserviert = new Set(['none', 'initial', 'inherit', 'unset', 'revert', 'ease', 'ease-in', 'ease-out', 'ease-in-out', 'linear', 'infinite', 'alternate', 'alternate-reverse', 'normal', 'reverse', 'forwards', 'backwards', 'both', 'running', 'paused', 'step-start', 'step-end']);
const referenziert = new Set();
for (const text of Object.values(cssTexte)) {
  for (const m of text.matchAll(/animation(?:-name)?\s*:\s*([^;}]+)/g))
    for (const token of m[1].replace(/!important/g, '').split(/[\s,]+/))
      if (/^[A-Za-z_-][A-Za-z0-9_-]*$/.test(token) && !reserviert.has(token)) referenziert.add(token);
}
for (const name of module26) {
  const p = path.join(dir, name + '.js');
  if (!fs.existsSync(p)) continue;
  const text = fs.readFileSync(p, 'utf8');
  if (text.slice(0, 400).includes('503 Backend')) continue;
  for (const m of text.matchAll(/animation(?:Name)?\s*[:=]\s*['"`]([^'"`]+)['"`]/g))
    for (const token of m[1].split(/[\s,]+/))
      if (/^[A-Za-z_-][A-Za-z0-9_-]*$/.test(token) && !reserviert.has(token)) referenziert.add(token);
}
for (const n of referenziert) ok(definiert.has(n), 'Keyframes vorhanden für Animation «' + n + '»');
for (const n of definiert) ok(referenziert.has(n), 'Keyframes «' + n + '» wird auch verwendet');
// Touch-Masse: die in v2.1 angehobenen Regeln in mobile.css (Haupt-Touch-Layouts).
const mobile = cssTexte['mobile.css'];
ok(/#lobby \.tools button\{[^}]*min-height:44px/.test(mobile), 'mobile.css: Kopf-Knöpfe mindestens 44 px hoch');
ok(/#players button,#pages button,#lobby \.right button\{height:44px\}/.test(mobile), 'mobile.css: Spieler-/Seiten-Knöpfe 44 px hoch');
ok(/#lobby \.player\{min-height:44px/.test(mobile), 'mobile.css: Spieler-Chip (Knopf) mindestens 44 px hoch');
// Kampf-Tasten in phonefight.css sind per --key-Klemme auf >= 44 px gefloort.
ok(cssTexte['phonefight.css'].includes('clamp(44px'), 'phonefight.css: Kampf-Tasten mit 44-px-Untergrenze (--key)');

console.log('---');
console.log('gut: ' + gut + ', schlecht: ' + schlecht + ', Warnungen: ' + warnungen.length);
process.exit(schlecht ? 1 : 0);
