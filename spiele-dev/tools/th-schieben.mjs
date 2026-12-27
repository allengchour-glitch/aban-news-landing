/* th-schieben.mjs — Gegenstaende schieben und kaputt machen, zu Fuss und mit dem Auto.
 *
 *   node spiele-dev/tools/th-schieben.mjs [datei.html]
 *
 * Echte Laufphysik (`steerMove`) und echte Fahrphysik (`autoFahr`), kein Quelltextvergleich.
 *   1  Schieben: die Figur drueckt einen Muelleimer weg; Kasten UND Modell wandern gleich weit
 *   2  im Gehen bleibt Zerbrechliches heil, im Sprint zerbricht es (Truemmer, Zaehler, Weg frei)
 *   3  Festes (Laterne) gibt weder im Gehen noch im Sprint nach
 *   4  nichts laesst sich in ein Gebaeude schieben
 *   5  Auto: Zerbrechliches splittert, Schiebbares rutscht weg und kommt zur Ruhe, ein Baum haelt den Wagen auf
 *   6  Zerbrochenes steht nach Ablauf der Frist wieder an seinem Platz und sperrt wieder
 *   7  drei Brueche in einer Minute melden die Polizei
 *   8  Koop: was der Host sendet, stellt beim Gast denselben Zustand her (eine Seite, beide Rollen nacheinander)
 */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const datei = process.argv[2] || 'traumhaus.html', TMP = '_schieb_tmp.html'
const SONDE = `function(was,arg){
  var s=sims[0];
  function geh(x0,z0,x1,z1,sprint){camA=0;s.x=x0;s.z=z0;s.state="steer";
    for(var n=0;n<300;n++){var dx=x1-s.x,dz=z1-s.z,d=Math.hypot(dx,dz);if(d<0.3)break;steerMove(s,{x:dx/d,z:dz/d},0.05,!!sprint);}
    return +Math.hypot(x1-s.x,z1-s.z).toFixed(2);}
  function frei(x,z){return !imBau(x,z)&&!inSolid(x,z)&&!imWasser(x,z)&&!imHindernis(x,z);}
  /* ein Gegenstand der Art, dessen Anlauf (Westen) und Auslauf (Osten) auf 7 m frei sind, ausser ihm selbst */
  function such(test,nr){var n=0;for(var i=0;i<PROP_LISTE.length;i++){var p=PROP_LISTE[i][2];if(!p.w||!test(p))continue;var ok=true;   /* Instanzen (Wald) haben kein eigenes Objekt */
      for(var d=-7;d<=7&&ok;d+=0.5){if(Math.abs(d)<=p.hw+0.3)continue;if(!frei(p.x+d,p.z))ok=false;}
      for(var q=0;q<PROP_LISTE.length&&ok;q++){var o=PROP_LISTE[q][2];if(o!==p&&Math.abs(o.z-p.z)<3&&Math.abs(o.x-p.x)<9)ok=false;}
      if(ok&&n++===(nr||0))return p;}return null;}
  var T={schieb:function(p){return p.schieb&&!p.bruch;},bruch:function(p){return p.bruch&&!p.schieb;},beides:function(p){return p.schieb&&p.bruch;},
         mast:function(p){return p.art==="mast"&&!p.schieb&&!p.bruch;},stamm:function(p){return p.art==="stamm";}};   /* such() nimmt nur Einzelmodelle */
  function info(p){return p?{key:p.key,d:p.d,x:+p.x.toFixed(2),z:+p.z.toFixed(2),hw:+p.hw.toFixed(2),wx:+p.w.position.x.toFixed(2),wy:+p.w.position.y.toFixed(1),kaputt:!!p.w.userData._kaputt}:null;}
  if(was==="bauen"){propsBauen();var z={};Object.keys(T).forEach(function(k){z[k]=PROP_LISTE.filter(function(e){return T[k](e[2]);}).length;});return z;}
  if(was==="such"){return info(such(T[arg[0]],arg[1]));}
  if(was==="lies"){var p=PROP_KEY[arg],w=PROP_W[arg];return p?info(p):(w?{key:arg,kaputt:!!w.userData._kaputt,wy:+w.position.y.toFixed(1),wx:+w.position.x.toFixed(2),weg:true}:null);}
  if(was==="geh"){return {rest:geh(arg[0],arg[1],arg[2],arg[3],arg[4]),x:+s.x.toFixed(2)};}
  if(was==="wand"){var p2=PROP_KEY[arg],S0=WORLD_SOLIDS[0];return {inBau:propFrei(p2,S0.x,S0.z),hier:propFrei(p2,p2.x,p2.z)};}
  if(was==="auto"){ /* arg: [x,z,Richtung in rad,Schritte] — Leihwagen dort hinstellen und Vollgas geradeaus */
    var a=RENNEN.auto;if(fahren)aussteigen();a.mesh.position.set(arg[0],.05,arg[1]);a.mesh.rotation.y=arg[2];einsteigen(a,false);if(!fahren)return {fehler:"kein Auto"};
    carRot=arg[2];carSpeed=0;RENNEN.an=false;var vmax=0,vmin=99;
    for(var i=0;i<arg[3];i++){steer.x=0;steer.z=-1;autoFahr(0.05);propsDyn(0.05);vmax=Math.max(vmax,carSpeed);if(i>20)vmin=Math.min(vmin,carSpeed);}
    steer.z=0;var r={x:+driveCar.mesh.position.x.toFixed(2),z:+driveCar.mesh.position.z.toFixed(2),v:+carSpeed.toFixed(2),vmax:+vmax.toFixed(2),vmin:+vmin.toFixed(2)};
    for(var j=0;j<120;j++)propsDyn(0.05);carSpeed=0;aussteigen();return r;}
  if(was==="frist"){var w3=PROP_W[arg];w3.userData._kaputtT=0.01;s.x=w3.userData._heim[0]+40;s.z=w3.userData._heim[2];for(var k=0;k<3;k++)propsDyn(0.05);return 1;}
  if(was==="netz"){ /* Sendeseite: Host schiebt, was geht raus? Empfangsseite: dieselbe Nachricht als Gast annehmen. */
    var p9=such(T.beides,0)||such(T.schieb,0);if(!p9)return {fehler:"kein Gegenstand"};
    var raus=[],altM=MPs,altH=mpHost;MPs={send:function(o){raus.push(o);},sendFast:function(){}};mpHost=true;
    var x0=p9.x,w9=p9.w,key=p9.key;propSetz(p9,p9.x+2,p9.z);for(var i9=0;i9<4;i9++)propsDyn(0.05);
    var p8=such(T.bruch,0);var k8=p8?p8.key:null;if(p8)propBruch(p8,1,0);
    /* jetzt Gast: alles zuruecksetzen und nur aus den Nachrichten wiederherstellen */
    w9.position.x-=2;if(!w9.matrixAutoUpdate)w9.updateMatrix();w9.userData._pk=null;if(p8){p8.w.userData._kaputt=0;p8.w.position.y=p8.w.userData._heim[1];}propsBauen();
    var vorGast=PROP_KEY[key]?+PROP_KEY[key].x.toFixed(2):null;
    mpHost=false;MPs={send:function(){},sendFast:function(){}};raus.forEach(function(m9){propNetzAn(m9);});for(var j9=0;j9<8;j9++)propsDyn(0.05);
    var erg={raus:raus.map(function(m9){return m9.t+":"+m9.k+":"+m9.x+":"+m9.b;}),x0:+x0.toFixed(2),vorGast:vorGast,
             nachGast:PROP_KEY[key]?+PROP_KEY[key].x.toFixed(2):null,bruchKey:k8,bruchBeimGast:k8?!!PROP_W[k8].userData._kaputt:null,bruchSperrt:k8?!!PROP_KEY[k8]:null};
    MPs=altM;mpHost=altH;return erg;}
  if(was==="fern"){s.x=arg[0];s.z=arg[1];return 1;}
  return {kaputt:stats.kaputt|0,truemmer:TRUEMMER.filter(function(t){return t.t>0;}).length,wanted:wanted|0,dyn:PROP_DYN.length,lade:window._ladeOffen|0,geb:(window._gebaeude||[]).length};}`
mitSonden(datei, { sch: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 60000, viewport: { width: 480, height: 300 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.sch(w, a), [w, a])
let ok = 0, rot = 0
const pruef = (n, g, i = '') => { if (g) { ok++; console.log('  OK   ' + n) } else { rot++; console.log('  ROT  ' + n + (i ? '  -> ' + i : '')) } }
for (let i = 0; i < 80; i++) { const z = await tu(); if (z.geb > 200 && z.lade === 0) break; await page.waitForTimeout(3000) }
await page.waitForTimeout(15000)
console.log('Bestand:', JSON.stringify(await tu('bauen')))

console.log('\n1  Schieben')
const m = await tu('such', ['beides', 0]) || await tu('such', ['schieb', 0])
pruef('schiebbarer Gegenstand mit freiem Umfeld gefunden', !!m, 'keiner')
if (m) {
  const g = await tu('geh', [m.x - 3, m.z, m.x + 2.5, m.z, false])
  const n = await tu('lies', m.key)
  pruef(`${m.d}: weicht nach Osten (${(n.x - m.x).toFixed(2)} m)`, n.x - m.x > 0.8, JSON.stringify([m, n, g]))
  pruef('Modell und Kasten sind gleich weit gewandert', Math.abs((n.wx - m.wx) - (n.x - m.x)) < 0.02, JSON.stringify([n.wx - m.wx, n.x - m.x]))
  pruef('die Figur steht hinter dem Gegenstand, nicht darin', g.x < n.x - n.hw + 0.05 || g.x > n.x + n.hw - 0.05, JSON.stringify([g.x, n.x, n.hw]))
  pruef('im Gehen zerbricht er nicht', n.kaputt === false && (await tu()).kaputt === 0)
  const w = await tu('wand', m.key)
  pruef('4  in ein Gebaeude laesst er sich nicht stellen', w.inBau === false && w.hier === true, JSON.stringify(w))
}
console.log('\n2  Zerbrechen im Sprint')
const b = await tu('such', ['bruch', 0]) || await tu('such', ['beides', 1])
pruef('zerbrechlicher Gegenstand gefunden', !!b, 'keiner')
if (b) {
  if (!b.d || !/muell|papier/.test(b.d)) {
    const lang = await tu('geh', [b.x - 3, b.z, b.x + 3, b.z, false])
    pruef(`${b.d}: im Gehen haelt er`, lang.rest > 1 && (await tu('lies', b.key)).kaputt === false, JSON.stringify(lang))
  }
  const sp = await tu('geh', [b.x - 3, b.z, b.x + 3, b.z, true])
  const n = await tu('lies', b.key), z = await tu()
  pruef('im Sprint zerbricht er, der Weg ist frei', n && n.kaputt === true && sp.rest < 0.4, JSON.stringify([n, sp]))
  pruef('Modell ist aus der Welt genommen, Truemmer fliegen, Zaehler steht auf 1', n.wy < -20 && z.truemmer >= 5 && z.kaputt === 1, JSON.stringify([n.wy, z]))
  await tu('frist', b.key)
  const h = await tu('lies', b.key)
  pruef('6  nach der Frist steht er wieder am alten Platz', !!h && h.kaputt === false && Math.abs(h.x - b.x) < 0.05 && h.wy > -1, JSON.stringify(h))
  pruef('6  und sperrt wieder', (await tu('geh', [b.x - 3, b.z, b.x + 3, b.z, false])).rest > 1)
}
console.log('\n3  Festes')
const la = await tu('such', ['mast', 0])
if (la) {
  const a1 = await tu('geh', [la.x - 3, la.z, la.x + 3, la.z, false]), a2 = await tu('geh', [la.x - 3, la.z, la.x + 3, la.z, true]), n = await tu('lies', la.key)
  pruef(`${la.d}: haelt im Gehen und im Sprint, bleibt stehen`, a1.rest > 1 && a2.rest > 1 && n.kaputt === false && Math.abs(n.x - la.x) < 0.01, JSON.stringify([a1, a2, n]))
} else pruef('Mast mit freiem Umfeld gefunden', false)
console.log('\n5  Auto')
const kb = await tu('such', ['bruch', 1]) || await tu('such', ['beides', 2])
if (kb) {
  const f = await tu('auto', [kb.x - 6.5, kb.z, Math.PI / 2, 60]), n = await tu('lies', kb.key)
  pruef(`${kb.d}: das Auto zertruemmert ihn und faehrt weiter`, n.kaputt === true && f.x > kb.x + 1 && f.v > 3, JSON.stringify([f, n]))
} else pruef('zweiter zerbrechlicher Gegenstand gefunden', false)
const ks = await tu('such', ['schieb', 0])
if (ks) {
  const f = await tu('auto', [ks.x - 6.5, ks.z, Math.PI / 2, 44]), n = await tu('lies', ks.key), z = await tu()
  pruef(`${ks.d}: wird vom Auto weggestossen (${n ? (n.x - ks.x).toFixed(1) : '?'} m) und bleibt heil`, !!n && n.kaputt === false && n.x - ks.x > 1.5, JSON.stringify([f, n]))
  pruef('und kommt zur Ruhe (keine bewegten Gegenstaende mehr)', z.dyn === 0, 'bewegt: ' + z.dyn)
} else console.log('  (kein nur schiebbarer Gegenstand mit freiem Umfeld: Auto-Stoss nicht geprueft)')
const ba = await tu('such', ['stamm', 0]) || await tu('such', ['mast', 1])
if (ba) {
  const f = await tu('auto', [ba.x - 6.5, ba.z, Math.PI / 2, 70]), n = await tu('lies', ba.key)
  pruef(`${ba.d}: haelt den Wagen auf (Wagen bleibt davor)`, f.x < ba.x && f.vmin < 0.5 && n.kaputt === false && Math.abs(n.x - ba.x) < 0.01, JSON.stringify([f, n]))
} else pruef('Baum oder Mast mit freiem Umfeld gefunden', false)
console.log('\n8  Koop-Abgleich (Host sendet, Gast uebernimmt)')
const nz = await tu('netz')
pruef('der Host meldet den verschobenen und den zerbrochenen Gegenstand', !nz.fehler && nz.raus.some((r) => r.endsWith(':0')) && (!nz.bruchKey || nz.raus.some((r) => r.endsWith(':1'))), JSON.stringify(nz))
pruef('der Gast stellt den Gegenstand an den neuen Ort (Kasten folgt)', Math.abs(nz.vorGast - nz.x0) < 0.05 && Math.abs(nz.nachGast - (nz.x0 + 2)) < 0.05, JSON.stringify([nz.x0, nz.vorGast, nz.nachGast]))
pruef('der Gast nimmt das Zerbrochene aus der Welt', nz.bruchKey === null || (nz.bruchBeimGast === true && nz.bruchSperrt === false), JSON.stringify(nz))
console.log('\n7  Polizei')
let br = (await tu()).kaputt, i = 0
while (br < 3 + ((await tu()).wanted ? 0 : 0) && i < 8) { const x = await tu('such', ['bruch', 0]) || await tu('such', ['beides', 0]); if (!x) break; await tu('geh', [x.x - 3, x.z, x.x + 3, x.z, true]); br = (await tu()).kaputt; i++ }
const pz = await tu()
pruef(`nach ${pz.kaputt} Bruechen: Fahndung mindestens Stufe 1`, pz.kaputt >= 3 && pz.wanted >= 1, JSON.stringify(pz))
pruef('keine JavaScript-Fehler', jsFehler.length === 0, jsFehler.slice(0, 3).join(' | '))
console.log(`\n${ok} gruen, ${rot} rot`)
await browser.close(); aufraeumen(TMP); process.exit(rot ? 1 : 0)
