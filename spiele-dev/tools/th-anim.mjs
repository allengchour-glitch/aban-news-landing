/* th-anim.mjs — Figuren-Animation: Stehen (atmen), Gehen, Rennen, weich ueberblendet.
 *
 *   node spiele-dev/tools/th-anim.mjs [datei.html] [bildvorsatz]
 *
 * Misst an der gesteuerten Figur, nicht am Quelltext:
 *   1  die Bibliothek ist geladen und an der Figur angemeldet
 *   2  im Stand fuehrt «idle», und die Knochen bewegen sich wirklich (kein eingefrorenes Bild)
 *   3  langsam gesteuert fuehrt «walk», schnell gesteuert «run»
 *   4  beim Wechsel liegen die Gewichte zwischendurch gemischt vor (Ueberblenden, kein Sprung)
 *   5  die Summe der Gewichte bleibt bei 1
 * Mit bildvorsatz entstehen Nahaufnahmen <vorsatz>_stand.png / _geh.png / _renn.png zum Ansehen.
 * ⚠️ Ob die Pose GUT aussieht, kann nur das Bild zeigen: gleiche Knochennamen heissen nicht
 * gleiche Ruhelage.
 */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const datei = process.argv[2] || 'traumhaus.html', bild = process.argv[3] || '', TMP = '_anim_tmp.html'
const SONDE = `function(was,arg){
  var s=sims[0];
  if(was==="steer"){steer.x=arg[0];steer.z=arg[1];return 1;}
  if(was==="spur"){window._animSpur=0;(function f(){if(s._gw&&s._gw.walk>0.12&&s._gw.walk<0.88)window._animSpur++;requestAnimationFrame(f);})();return 1;}
  if(was==="spurLies"){return window._animSpur|0;}
  if(was==="ort"){s.x=arg[0];s.z=arg[1];s.state="idle";s.path=[];s.target=null;followSim=s;return 1;}
  var q=function(n){var b=null;if(s.glb)s.glb.traverse(function(o){if(o.isBone&&o.name===n)b=o;});return b?[+b.quaternion.x.toFixed(4),+b.quaternion.y.toFixed(4),+b.quaternion.z.toFixed(4),+b.quaternion.w.toFixed(4)]:null;};
  return {bib:(typeof ANIM_BIB!=="undefined")&&!!ANIM_BIB,akt:!!s.akt,gw:s._gw?{walk:+s._gw.walk.toFixed(3),idle:+s._gw.idle.toFixed(3),run:+s._gw.run.toFixed(3)}:null,
          v:+(s._vg||0).toFixed(2),state:s.state,glb:!!s.glb,arm:q("LeftArm"),spine:q("Spine"),bein:q("LeftUpLeg"),x:+s.x.toFixed(1),z:+s.z.toFixed(1)};}`
mitSonden(datei, { anim: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 40000, viewport: { width: 640, height: 480 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.anim(w, a), [w, a])
let ok = 0, rot = 0
const pruef = (n, g, i = '') => { if (g) { ok++; console.log('  OK   ' + n) } else { rot++; console.log('  ROT  ' + n + (i ? '  -> ' + i : '')) } }
const bis = async (test, runden = 80) => { let z; for (let i = 0; i < runden; i++) { z = await tu(); if (test(z)) return z; await page.waitForTimeout(700) } return null }
const diff = (a, b) => (a && b) ? Math.max(...a.map((v, i) => Math.abs(v - b[i]))) : -1
const foto = async (name) => { if (!bild) return; const z = await tu(); await page.evaluate((v) => window.__CAM(v[0], v[1], 4.2, 0.3), [z.x, z.z]); await page.waitForTimeout(1500); await page.screenshot({ path: `${bild}_${name}.png`, timeout: 90000 }) }

await bis((z) => z.glb, 60)
await tu('ort', [-40, 58])                     /* Mitte der Suedstrasse: dort steht nichts (th-hindernis prueft die Fahrbahnen) */
await tu('spur')
const neu = !!(await bis((z) => z.bib && z.akt, 40))
pruef('1  Bibliothek geladen und an der Figur angemeldet', neu, JSON.stringify(await tu()))
const st = await bis((z) => !z.gw || z.gw.idle > 0.95, 60)
pruef('2  im Stand fuehrt «idle»', !!st && !!st.gw && st.gw.idle > 0.95, JSON.stringify(st && st.gw))
/* ⚠️ erst messen, wenn die Ueberblendung GANZ abgeklungen ist: bei idle 0,95 bewegt der Rest des Geh-Clips die
   Knochen noch, und die Pruefung blieb gruen, obwohl das Atmen per Gegenprobe ausgeschaltet war. */
await bis((z) => z.gw && z.gw.idle > 0.9995, 60)
const a = await tu(); await page.waitForTimeout(7000); const b = await tu()
console.log('     Aenderung Arm ' + diff(a.arm, b.arm).toFixed(4) + ' · Rumpf ' + diff(a.spine, b.spine).toFixed(4) + ' · Gewichte ' + JSON.stringify(b.gw))
pruef('2  die Knochen bewegen sich im Stand (Atmen)', Math.max(diff(a.arm, b.arm), diff(a.spine, b.spine)) > 0.002, 'groesste Aenderung ' + Math.max(diff(a.arm, b.arm), diff(a.spine, b.spine)))
await tu('steer', [0.45, 0])
const geh = await bis((z) => !z.gw || z.gw.walk > 0.9, 60)
pruef('3  langsam gesteuert fuehrt «walk»', !!geh && !!geh.gw && geh.gw.walk > 0.9 && geh.v > 0.5 && geh.v < 3.3, JSON.stringify(geh && [geh.gw, geh.v]))
const misch = await tu('spurLies')   /* in der Seite je Bild gezaehlt: von aussen abgefragt verpasst man die 0,25 s */
pruef('4  beim Wechsel lagen die Gewichte in mindestens zwei Bildern gemischt vor', misch >= 2, 'Bilder mit gemischtem Gewicht: ' + misch)
await foto('geh')
await tu('steer', [1, 0])
const renn = await bis((z) => !z.gw || z.gw.run > 0.9, 60)
pruef('3  schnell gesteuert fuehrt «run»', !!renn && !!renn.gw && renn.gw.run > 0.9 && renn.v > 3.3, JSON.stringify(renn && [renn.gw, renn.v]))
await foto('renn')
const z = await tu()
pruef('5  Summe der Gewichte bleibt 1', !!z.gw && Math.abs(z.gw.walk + z.gw.idle + z.gw.run - 1) < 0.02, JSON.stringify(z.gw))
await tu('steer', [0, 0])
const zur = await bis((y) => !y.gw || y.gw.idle > 0.95, 60)
pruef('2  nach dem Anhalten wieder «idle»', !!zur && !!zur.gw && zur.gw.idle > 0.95, JSON.stringify(zur && zur.gw))
await page.waitForTimeout(2500); await foto('stand')   /* am Ende: dort steht die Figur frei */
pruef('keine JavaScript-Fehler', jsFehler.length === 0, jsFehler.slice(0, 3).join(' | '))
console.log(`\n${ok} gruen, ${rot} rot`)
await browser.close(); aufraeumen(TMP); process.exit(rot ? 1 : 0)
