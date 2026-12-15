/* Unabhaengige Probe der Schiebe-/Bruch-Physik mit Bildern (Thread «Physik der Spielszene testen»). */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = '_physik_tmp.html', OUT = process.argv[2] || '/mnt/project-files/physik/'
const SONDE = `function(was,arg){
  var s=sims[0];
  function frei(x,z){return !imBau(x,z)&&!inSolid(x,z)&&!imWasser(x,z)&&!imHindernis(x,z);}
  function such(test,nr,R){R=R||8;var n=0;for(var i=0;i<PROP_LISTE.length;i++){var p=PROP_LISTE[i][2];if(!test(p))continue;var ok=true;
      for(var dx=-R;dx<=R&&ok;dx+=0.5)for(var dz=-2;dz<=2&&ok;dz+=0.5){if(Math.abs(dx)<=p.hw+0.3&&Math.abs(dz)<=p.hd+0.3)continue;if(!frei(p.x+dx,p.z+dz))ok=false;}
      if(ok&&n++===(nr||0))return p;}return null;}
  var T={schieb:function(p){return p.schieb&&!p.bruch;},bruch:function(p){return p.bruch&&!p.schieb;},beides:function(p){return p.schieb&&p.bruch;},
         mast:function(p){return p.art==="mast"&&!p.schieb&&!p.bruch;},stamm:function(p){return p.art==="stamm";}};
  function info(p){return p?{key:p.key,d:p.d,x:+p.x.toFixed(2),z:+p.z.toFixed(2),hw:+p.hw.toFixed(2),hd:+p.hd.toFixed(2),wy:+p.w.position.y.toFixed(1),kaputt:!!p.w.userData._kaputt}:null;}
  if(was==="bauen"){propsBauen();var z={n:PROP_LISTE.length};Object.keys(T).forEach(function(k){z[k]=PROP_LISTE.filter(function(e){return T[k](e[2]);}).length;});return z;}
  if(was==="such")return info(such(T[arg[0]],arg[1],arg[2]));
  if(was==="lies"){var p=PROP_KEY[arg],w=PROP_W[arg];return p?info(p):(w?{key:arg,kaputt:!!w.userData._kaputt,wy:+w.position.y.toFixed(1),weg:true,T:+(w.userData._kaputtT||0).toFixed(1)}:null);}
  if(was==="geh"){camA=0;s.x=arg[0];s.z=arg[1];s.state="steer";var x1=arg[2],z1=arg[3];
    for(var n=0;n<400;n++){var dx=x1-s.x,dz=z1-s.z,d=Math.hypot(dx,dz);if(d<0.3)break;steerMove(s,{x:dx/d,z:dz/d},0.05,!!arg[4]);propsDyn(0.05);}
    return {rest:+Math.hypot(x1-s.x,z1-s.z).toFixed(2),x:+s.x.toFixed(2),z:+s.z.toFixed(2),inProp:!!imHindernis(s.x,s.z)};}
  if(was==="auto"){ /* [x,z,rot,schritte,gas(-1 vor,+1 zurueck),bleib] */
    var a=RENNEN.auto;if(fahren)aussteigen();a.mesh.position.set(arg[0],.05,arg[1]);a.mesh.rotation.y=arg[2];einsteigen(a,false);if(!fahren)return {fehler:"kein Auto"};
    carRot=arg[2];carSpeed=0;RENNEN.an=false;var vmax=0,vmin=99,spur=[];
    for(var i=0;i<arg[3];i++){steer.x=0;steer.z=arg[4]||-1;autoFahr(0.05);propsDyn(0.05);vmax=Math.max(vmax,Math.abs(carSpeed));if(i>20)vmin=Math.min(vmin,Math.abs(carSpeed));if(i%10===9)spur.push(+driveCar.mesh.position.x.toFixed(1));}
    steer.z=0;var r={x:+driveCar.mesh.position.x.toFixed(2),z:+driveCar.mesh.position.z.toFixed(2),v:+carSpeed.toFixed(2),vmax:+vmax.toFixed(2),vmin:+vmin.toFixed(2),spur:spur};
    for(var j=0;j<120;j++)propsDyn(0.05);carSpeed=0;if(!arg[5])aussteigen();return r;}
  if(was==="raus"){if(fahren){carSpeed=0;aussteigen();}return 1;}
  if(was==="zeit"){ /* [sekunden] echte Frist durchlaufen lassen */ for(var k=0;k<arg[0]*20;k++)propsDyn(0.05);return 1;}
  if(was==="setz"){s.x=arg[0];s.z=arg[1];return 1;}
  if(was==="auto0"){var b0=new THREE.Box3().setFromObject(RENNEN.auto.mesh);return {bx:+(b0.max.x-b0.min.x).toFixed(2),bz:+(b0.max.z-b0.min.z).toFixed(2),rot:RENNEN.auto.mesh.rotation.y};}
  return {kaputt:stats.kaputt|0,truemmer:TRUEMMER.filter(function(t){return t.t>0;}).length,wanted:wanted|0,dyn:PROP_DYN.length,lade:window._ladeOffen|0,geb:(window._gebaeude||[]).length};}`
mitSonden('traumhaus.html', { ph: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 60000, viewport: { width: 900, height: 560 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.ph(w, a), [w, a])
const bild = async (name, x, z, r = 11, n = 0.75) => { await page.evaluate((v) => window.__CAM(v[0], v[1], v[2], v[3]), [x, z, r, n]); await page.waitForTimeout(4500); await page.screenshot({ path: OUT + name + '.png', timeout: 90000 }) }
const J = (o) => JSON.stringify(o)
for (let i = 0; i < 80; i++) { const z = await tu(); if (z.geb > 200 && z.lade === 0) break; await page.waitForTimeout(3000) }
await page.waitForTimeout(15000)
console.log('Bestand', J(await tu('bauen')), 'Auto', J(await tu('auto0')))

console.log('\nA SCHIEBEN zu Fuss')
const m = await tu('such', ['beides', 0]) || await tu('such', ['schieb', 0])
console.log(' Gegenstand', J(m))
await tu('setz', [m.x - 3, m.z]); await bild('1a_schieben_vorher', m.x, m.z)
const g1 = await tu('geh', [m.x - 3, m.z, m.x + 3, m.z, false]); const m1 = await tu('lies', m.key)
console.log(' gerade gehen:', J(g1), '->', J(m1), 'Weg', (m1.x - m.x).toFixed(2))
await bild('1b_schieben_nachher', m1.x, m1.z)
const g2 = await tu('geh', [m1.x - 2, m1.z - 2, m1.x + 2, m1.z + 2, false]); const m2 = await tu('lies', m.key)
console.log(' schraeg gehen:', J(g2), '->', J(m2))

console.log('\nB SPRINT-BRUCH und WIEDERAUFBAU')
const b = await tu('such', ['bruch', 0])
console.log(' Gegenstand', J(b))
await tu('setz', [b.x - 3, b.z]); await bild('2a_bruch_vorher', b.x, b.z)
const gb0 = await tu('geh', [b.x - 3, b.z, b.x + 3, b.z, false]); console.log(' gehen:', J(gb0), J(await tu('lies', b.key)))
const gb1 = await tu('geh', [b.x - 3, b.z, b.x + 1.2, b.z, true]); console.log(' Sprint:', J(gb1), J(await tu('lies', b.key)), J(await tu()))
await bild('2b_bruch_nachher', b.x, b.z)
await tu('setz', [b.x + 3, b.z]); await tu('zeit', [100]); console.log(' 100 s, Figur 3 m daneben:', J(await tu('lies', b.key)))
await tu('setz', [b.x + 40, b.z]); await tu('zeit', [6]); const bh = await tu('lies', b.key); console.log(' Figur 40 m weg, +6 s:', J(bh))
await tu('setz', [b.x - 3, b.z]); await bild('2c_wiederaufbau', b.x, b.z)
console.log(' sperrt wieder:', J(await tu('geh', [b.x - 3, b.z, b.x + 3, b.z, false])))

console.log('\nC AUTO')
const kb = await tu('such', ['bruch', 1])
if (kb) { await tu('setz', [kb.x - 6, kb.z + 3]); const f = await tu('auto', [kb.x - 6.5, kb.z, Math.PI / 2, 60, -1, 1]); console.log(' Bruch:', kb.d, J(f), J(await tu('lies', kb.key))); await bild('3a_auto_bruch', f.x - 3, f.z, 13); await tu('raus') }
const ks = await tu('such', ['schieb', 0]) || await tu('such', ['beides', 1])
if (ks) { const f = await tu('auto', [ks.x - 6.5, ks.z, Math.PI / 2, 44]); const n = await tu('lies', ks.key); console.log(' Stoss:', ks.d, J(f), J(n), 'Weg', n && !n.weg ? (n.x - ks.x).toFixed(1) : '-')
  /* H1: Wagen steht direkt davor und gibt Gas */
  const k2 = await tu('lies', ks.key); if (k2 && !k2.weg) { const f2 = await tu('auto', [k2.x - k2.hw - 1.95, k2.z, Math.PI / 2, 60]); const n2 = await tu('lies', ks.key); console.log(' H1 aus dem Stand direkt davor:', J(f2), J(n2), 'Weg', n2 && !n2.weg ? (n2.x - k2.x).toFixed(1) : '-') } }
const kb3 = await tu('such', ['bruch', 2])
if (kb3) { const f = await tu('auto', [kb3.x - kb3.hw - 1.95, kb3.z, Math.PI / 2, 60]); console.log(' H1 Zerbrechliches aus dem Stand direkt davor:', kb3.d, J(f), J(await tu('lies', kb3.key))) }
for (const art of ['stamm', 'mast']) {
  const ba = await tu('such', [art, 0]); if (!ba) { console.log(' kein', art); continue }
  console.log(' ' + art, J(ba))
  await tu('setz', [ba.x - 6, ba.z + 3])
  const f = await tu('auto', [ba.x - 6.5, ba.z, Math.PI / 2, 70, -1, 1]); console.log('  frontal:', J(f)); await bild('4_' + art + '_haelt_auto', ba.x - 1.5, ba.z, 12); await tu('raus')
  for (const off of [0.4, 0.7, 0.9]) { const f2 = await tu('auto', [ba.x - 6.5, ba.z + off, Math.PI / 2, 70, -1, off === 0.7 ? 1 : 0]); console.log('  seitlich ' + off + ' m:', J(f2), f2.x > ba.x ? 'DURCH' : 'gehalten'); if (off === 0.7) { await bild('4_' + art + '_seitlich_0.7', f2.x, f2.z, 9, 1.2); await tu('raus') } }
  const f3 = await tu('auto', [ba.x + 6.5, ba.z, Math.PI / 2, 70, 1]); console.log('  rueckwaerts:', J(f3), f3.x < ba.x ? 'DURCH' : 'gehalten')
}
console.log('\nSchluss', J(await tu()), 'JS-Fehler', jsFehler.length, jsFehler.slice(0, 3).join(' | '))
await browser.close(); aufraeumen(TMP)
