/* th-platz.mjs — stehen ALLE Baeume und Strassenlampen an einem sinnvollen Platz?
 *
 *   node spiele-dev/tools/th-platz.mjs [datei.html]
 *
 * Erfasst werden Einzelmodelle (`_gebaeude`) UND Instanzen (InstancedMesh): der groesste Teil des Waldes
 * ist instanziert und fehlt in `_gebaeude` (dieselbe Luecke, an der th-baeume und die Kollision einmal blind waren).
 * Je Baum und Lampe:
 *   A  auf einer Fahrbahn (Hauptstrassen, Querstrassen, Ring, Oststadt-Raster; nur die Fahrbahn, nicht der Gehweg)
 *   B  im Grundriss eines Gebaeudes (imBau)
 *   C  im Wasser (imWasser)
 *   D  doppelt: zwei gleichartige naeher als 0,5 m
 *   E  ohne Kollision: der Stamm oder Mast haelt die Figur nicht (imProp an seinem Fuss)
 *   G  Allee: mindestens 100 Strassenbaeume in den Vierteln, keiner im Zugangsweg eines Hauses
 *   F  Vielfalt: mindestens fuenf Baumarten, Unterholz, grosse Felsen mit Kollision
 * Ausgabe: Zahl je Befund und die ersten Stellen. Rueckgabe 1, sobald A bis E einen Treffer hat.
 */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const datei = process.argv[2] || 'traumhaus.html', TMP = '_platz_tmp.html'
const SONDE = `function(){
  /* das Spiel rueckt Baeume aus Gebaeuden, sobald die Welt steht (Spieluhr: im Container Minuten). Hier sofort ausloesen; die Regel laeuft je Objekt nur einmal. */
  gruenRetten();propsBauen();if(typeof unterholzRetten==="function"&&unterholzRetten()>0)propsBauen();
  var L=[],v=new THREE.Vector3(),q=new THREE.Quaternion(),sc=new THREE.Vector3(),M=new THREE.Matrix4();
  /* dieselbe Erkennung wie das Spiel (ganze Namensteile): sonst misst das Werkzeug etwas anderes, als die Kollision sperrt */
  function art(d){if(!d)return null;var tl=_nameTeile(d);for(var i=0;i<tl.length;i++)if(_teilPasst(tl[i],["laterne","leuchte","kandelaber"]))return "lampe";return propIstStamm(d)?"baum":null;}
  (window._gebaeude||[]).forEach(function(g){if(!g||!g.parent)return;var u=g.userData||{};if(u._kaputt)return;var a=art(u.datei||"");if(a)L.push({a:a,d:u.datei,x:g.position.x,z:g.position.z,q:"einzeln"});});
  scene.traverse(function(o){if(!o.isInstancedMesh)return;var d=(o.userData&&o.userData.datei)||"",a=art(d);if(!a)return;
    var gesehen={};for(var i=0;i<o.count;i++){o.getMatrixAt(i,M);M.premultiply(o.matrixWorld);M.decompose(v,q,sc);if(sc.x<1e-4)continue;
      var k=v.x.toFixed(1)+"|"+v.z.toFixed(1);if(gesehen[k])continue;gesehen[k]=1;L.push({a:a,d:d,x:v.x,z:v.z,q:"instanz"});}});
  /* dasselbe Modell kann als mehrere InstancedMesh vorliegen (Stamm, Krone): je Ort und Art nur einmal */
  var eind={},E=[];L.forEach(function(p){var k=p.a+"@"+p.x.toFixed(1)+"|"+p.z.toFixed(1);if(eind[k])return;eind[k]=1;E.push(p);});L=E;
  var SZr=GH*CS/2+12;
  function fahrbahn(x,z){
    if(Math.abs(x)<RL/2+6&&(Math.abs(z-SZr)<4.2||Math.abs(z+SZr)<4.2))return "Hauptstrasse";
    if(Math.abs(z)<124&&(Math.abs(x-RX)<3.6||Math.abs(x+RX)<3.6))return "Querstrasse";
    if(z>-104&&z<122&&(Math.abs(x-112)<3.6||Math.abs(x+112)<3.6))return "Ring";
    if(Math.abs(x)<118&&(Math.abs(z-118)<3.6||Math.abs(z+100)<3.6))return "Ring";
    if(typeof STADT!=="undefined"&&STADT&&STADT.plan)for(var i=0;i<STADT.plan.roads.length;i++){var r=STADT.plan.roads[i],dx=r.b[0]-r.a[0],dz=r.b[1]-r.a[1],l2=dx*dx+dz*dz,t=Math.max(0,Math.min(1,((x-r.a[0])*dx+(z-r.a[1])*dz)/l2));
      if(Math.hypot(x-(r.a[0]+dx*t),z-(r.a[1]+dz*t))<r.w/2-0.6)return "Oststadt";}
    return null;}
  var R={zahl:{baum:0,lampe:0,einzeln:0,instanz:0},A:[],B:[],C:[],D:[],E:[]};
  function eintrag(p,extra){return p.a+" "+p.d.replace(".glb","")+" @"+p.x.toFixed(1)+"|"+p.z.toFixed(1)+(extra?" ("+extra+")":"")+" ["+p.q+"]";}
  var raster={};
  L.forEach(function(p){R.zahl[p.a]++;R.zahl[p.q]++;
    var f=fahrbahn(p.x,p.z);if(f)R.A.push(eintrag(p,f));
    if(imBau(p.x,p.z)){var wo="?",ernst=false;for(var si=0;si<WORLD_SOLIDS.length;si++){var S=WORLD_SOLIDS[si];if(Math.abs(p.x-S.x)<=S.hw&&Math.abs(p.z-S.z)<=S.hd){wo="Kasten "+(S.hw*2).toFixed(0)+"x"+(S.hd*2).toFixed(0)+" um "+S.x.toFixed(0)+"|"+S.z.toFixed(0)+", "+Math.min(S.hw-Math.abs(p.x-S.x),S.hd-Math.abs(p.z-S.z)).toFixed(1)+" m tief"+(S.door?", mit Tuer":"");ernst=!S.door&&S.hw<=15&&S.hd<=15&&Math.min(S.hw-Math.abs(p.x-S.x),S.hd-Math.abs(p.z-S.z))>=0.6;break;}}
      /* gewertet wird wie im Spiel (gruenRetten): mehr als 0,6 m tief, Gebaeude ohne Tor, keine Gehege */
      if(ernst)R.B.push(eintrag(p,wo));else R.rand=(R.rand||0)+1;}
    /* Die Pirateninsel (Sand, um -250|92) kennt imWasser nur grob: ihre Palmen stehen laut Bild p3 auf Land. */
    if(imWasser(p.x,p.z)&&!(Math.hypot(p.x+250,p.z-92)<34&&p.d.indexOf("palm")>=0))R.C.push(eintrag(p));
    var k=p.a+Math.round(p.x*2)+"_"+Math.round(p.z*2),nb=raster[k];
    if(nb&&Math.hypot(nb.x-p.x,nb.z-p.z)<0.5)R.D.push(eintrag(p,"neben "+nb.x.toFixed(1)+"|"+nb.z.toFixed(1)));else raster[k]=p;
    var aufLot=Math.abs(p.x)<GW*CS/2&&Math.abs(p.z)<GH*CS/2;
    if(!aufLot&&!imProp(p.x,p.z))R.E.push(eintrag(p));});
  /* G  Allee: Zahl je Welt, und kein Alleebaum im Zugangsweg eines Hauses (Viertel fuehren ihre Wege in g._wege) */
  R.G=[];R.allee=0;var V=(window._viertelSolver&&window._viertelSolver.VIERTEL)||[];
  L.forEach(function(p){if(p.d.indexOf("allee_")!==0)return;R.allee++;
    V.forEach(function(g){(g._wege||[]).forEach(function(w){var la=g.laengs?p.x:p.z,qu=g.laengs?p.z-g.z:p.x-g.x;
      if(Math.abs(la-w[1])<1.3&&qu*w[0]>4&&Math.abs(qu)<14)R.G.push(eintrag(p,"im Zugangsweg, "+g.name));});});});
  R.gerettet=window._gruenGerettet|0;R.wald=window._waldZahl||null;
  /* grosse Felsbrocken sollen sperren: zaehlen, wie viele Fels-Instanzen einen Kasten haben */
  R.felsFest=PROP_LISTE.filter(function(e){return e[0].indexOf("wald_fels")===0;}).length;return R;}`
mitSonden(datei, { platz: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 60000, viewport: { width: 480, height: 300 }, screen: { width: 1280, height: 900 } })
for (let i = 0; i < 80; i++) { const z = await page.evaluate(() => ({ g: (window._gebaeude || []).length, l: window._ladeOffen | 0 })); if (z.g > 200 && z.l === 0) break; await page.waitForTimeout(3000) }
await page.waitForTimeout(40000)   /* der Entwirrer rueckt nach der letzten Ladung noch einmal */
const R = await page.evaluate(() => window.__th.platz())
await browser.close(); aufraeumen(TMP)
console.log(`${R.zahl.baum} Baeume, ${R.zahl.lampe} Lampen geprueft (${R.zahl.einzeln} Einzelmodelle, ${R.zahl.instanz} Instanzen) · ${R.rand || 0} am Rand eines Kollisionskastens oder in einer Halle (kein Befund) · vom Spiel herausgerueckt: ${R.gerettet}\n`)
let rot = 0
for (const [k, name] of [['A', 'auf der Fahrbahn'], ['B', 'im Gebaeude'], ['C', 'im Wasser'], ['D', 'doppelt'], ['E', 'ohne Kollision'], ['G', 'Alleebaum im Zugangsweg']]) {
  const n = R[k].length; if (n) rot++
  console.log(`${n ? '❌' : '✅'} ${name}: ${n}`)
  R[k].slice(0, 14).forEach((e) => console.log('     ' + e)); if (n > 14) console.log(`     … und ${n - 14} weitere`)
}
/* F  Vielfalt des Waldes: mindestens fuenf Baumarten mit je mindestens fuenf Baeumen, Unterholz vorhanden, grosse Felsen fest */
const W = R.wald, arten = W ? Object.entries(W.arten).filter(([, n]) => n >= 5) : [], uh = W ? Object.values(W.unterholz).reduce((a, b) => a + b, 0) : 0
const fOk = arten.length >= 5 && uh >= 100 && R.felsFest >= 3
if (!fOk) rot++
console.log(`${fOk ? '✅' : '❌'} Vielfalt: ${arten.length} Baumarten (${W ? Object.entries(W.arten).map(([k, n]) => k + ' ' + n).join(', ') : 'keine Angabe'}) · Unterholz ${uh} (${W ? Object.entries(W.unterholz).map(([k, n]) => k + ' ' + n).join(', ') : ''}) · ${R.felsFest} Felsen mit Kollision`)
const aOk = R.allee >= 100; if (!aOk) rot++
console.log(`${aOk ? '✅' : '❌'} Allee: ${R.allee} Strassenbaeume in den Vierteln (Soll mindestens 100)`)
if (R.zahl.baum + R.zahl.lampe < 50) { console.log('⚠️ zu wenig erfasst: das Werkzeug misst nichts'); rot++ }
console.log('\nJS-Fehler:', jsFehler.length)
process.exit(rot ? 1 : 0)
