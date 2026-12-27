/* Haus-Liste: welche Modelldateien stehen als Gebaeude (ab 4 m Hoehe) in der Welt, wie oft, wie gross, wo.
   Dazu Bilder von mehreren Orten bei Sonne am Mittag. Das Werkzeug urteilt nicht, die Bilder werden angeschaut.
   Aufruf: node th-hausliste.mjs [ordner] [vorsilbe] ["x,z,r,neigung" ...] */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = '_hausliste_tmp.html', OUT = process.argv[2] || '/mnt/project-files/haeuser/', VS = process.argv[3] || 'alt'
const SONDE = `function(was){
  if(was==="sonne"){setWetter("sonne");return wetter;}
  if(was==="halt"){for(var i=0;i<verkehr.length;i++)verkehr[i].speed=1e-9;return verkehr.length;}
  if(was==="liste"){var G=window._gebaeude||[],bb=new THREE.Box3(),M={};
    G.forEach(function(g){if(!g.parent)return;bb.setFromObject(g);if(bb.isEmpty())return;var h=bb.max.y-bb.min.y;if(h<4)return;
      var d=(g.userData&&g.userData.datei)||"(ohne Datei)",e=M[d]||(M[d]={n:0,h:0,b:0,t:0,orte:[]});
      e.n++;e.h=Math.max(e.h,h);e.b=Math.max(e.b,bb.max.x-bb.min.x);e.t=Math.max(e.t,bb.max.z-bb.min.z);
      if(e.orte.length<3)e.orte.push(Math.round((bb.min.x+bb.max.x)/2)+"|"+Math.round((bb.min.z+bb.max.z)/2));});
    return {alle:G.length,M:M};}
  if(was&&was.nah){var P=was.nah,R=[],b2=new THREE.Box3();
    scene.traverse(function(o){if(!o.isMesh&&!(o.userData&&o.userData.datei))return;if(o.isMesh&&o.parent&&o.parent!==scene&&!(o.userData&&o.userData.datei)){var q=o.parent;while(q&&q!==scene){if(q.userData&&q.userData.datei)return;q=q.parent;}}
      b2.setFromObject(o);if(b2.isEmpty())return;if(P[0]<b2.min.x||P[0]>b2.max.x||P[1]<b2.min.z||P[1]>b2.max.z)return;var h=b2.max.y-b2.min.y;if(h<2||b2.max.x-b2.min.x>40)return;
      R.push([(o.userData&&o.userData.datei)||o.name||o.type,+h.toFixed(1),+b2.min.x.toFixed(1),+b2.max.x.toFixed(1),+b2.min.z.toFixed(1),+b2.max.z.toFixed(1),o.isInstancedMesh?"inst":"",o.material&&o.material.color?o.material.color.getHexString():""]);});
    return R.slice(0,25);}
  if(was&&was.fest){return was.fest.map(function(p){return inSolid(p[0],p[1])?1:0;});}
  return 0;}`
mitSonden('traumhaus.html', { hl: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 70000, viewport: { width: 900, height: 560 }, screen: { width: 1280, height: 900 } })
const tu = (w) => page.evaluate((w) => window.__th.hl(w), w)
await tu("halt")
const L = await tu("liste")
console.log('Modelle in _gebaeude:', L.alle)
for (const [d, e] of Object.entries(L.M).sort((a, b) => b[1].n - a[1].n))
  console.log(String(e.n).padStart(4), d.padEnd(34), 'h', e.h.toFixed(1).padStart(5), 'b', e.b.toFixed(1).padStart(5), 't', e.t.toFixed(1).padStart(5), e.orte.join(' '))
const eig = process.argv.slice(4).map((s, i) => ['e' + (i + 1), ...s.split(',').map(Number)])
const BLICKE = eig.length ? eig : [['zentrum', 0, 0, 34, 0.5], ['altstadt', -33, 86, 30, 0.45], ['bahnhof', 0, 102, 32, 0.45], ['markt', 26, 67, 30, 0.45],
  ['west', -67, 39, 30, 0.45], ['ost', 640, 120, 36, 0.45], ['kurs', 758, 322, 34, 0.45], ['sued', -60, 72, 30, 0.45]]
for (const [n, x, z, r, ng] of BLICKE) {
  await page.evaluate((v) => { window.__th.hl("sonne"); window.__ZEIT(13 * 60); window.__CAM(v[0], v[1], v[2], v[3]) }, [x, z, r, ng]); await page.waitForTimeout(4500)
  await page.screenshot({ path: OUT + VS + '_' + n + '.png', timeout: 90000 }); console.log('Bild', n)
}
if (process.env.NAH) for (const q of process.env.NAH.split(' ')) console.log('nah', q, JSON.stringify(await tu({ nah: q.split(',').map(Number) })))
if (process.env.FEST) console.log('fest', process.env.FEST, JSON.stringify(await tu({ fest: process.env.FEST.split(' ').map((q) => q.split(',').map(Number)) })))
console.log('JS-Fehler', jsFehler.length, jsFehler.slice(0, 3))
await browser.close(); aufraeumen(TMP)
