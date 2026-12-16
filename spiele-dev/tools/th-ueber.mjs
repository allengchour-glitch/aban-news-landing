/* th-ueber.mjs — stehen feste Dinge am BODEN ineinander, auf der Fahrbahn oder in einer Hauswand?
 *
 *   node spiele-dev/tools/th-ueber.mjs [datei.html] [--alle]
 *
 * th-echt vergleicht Netze in der Hoehe: zwei Baumkronen, die sich beruehren, zaehlen dort als Fund, sind am Bild
 * aber normal. Hier zaehlt nur der FUSS: die Kaesten, an denen die Figur wirklich anstoesst (propsBauen: Stamm,
 * Mast, am Modell ausgerichteter Kasten). Zwei solche Kaesten am selben Ort heissen: zwei feste Dinge im selben Raum.
 *   P  Paar: der Fuss des einen steckt mehr als 0,25 m im Fuss des anderen
 *   F  Fahrbahn: ein festes Ding (kein Baum, keine Lampe: die prueft th-platz) steht mit der Mitte auf der Fahrbahn
 *   W  Wand: ein kleines festes Ding steckt mehr als 0,6 m im Grundriss eines Gebaeudes ohne Tor
 *   H  Hof im Hang: ein Garten oder Parkhof eines Viertels liegt in ansteigendem Gelaende (ueber 0,4 m)
 * Rueckgabe 1, sobald P, F, W oder H einen Treffer hat. --alle druckt jede Stelle.
 */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const args = process.argv.slice(2), alle = args.includes('--alle')
const datei = args.find((a) => !a.startsWith('--')) || 'traumhaus.html', TMP = '_ueber_tmp.html'
const SONDE = `function(){
  gruenRetten();propsBauen();if(unterholzRetten()>0)propsBauen();
  var L=PROP_LISTE.map(function(e){return e[2];}),K=KOERPER;
  function nm(p){return (p.d||"?").replace(".glb","")+" @"+p.x.toFixed(1)+"|"+p.z.toFixed(1)+(p.inst?" [instanz]":"");}
  /* Punkt im Kasten von q (ohne den Koerper-Zuschlag): wie tief? <=0 heisst draussen */
  function tief(q,x,z){var dx=x-q.x,dz=z-q.z,lx=dx*q.c-dz*q.s,lz=dx*q.s+dz*q.c;return Math.min(q.hw-K-Math.abs(lx),q.hd-K-Math.abs(lz));}
  function punkte(p){var hw=p.hw-K,hd=p.hd-K,o=[];for(var i=-1;i<=1;i++)for(var j=-1;j<=1;j++){var lx=i*hw,lz=j*hd;o.push([p.x+lx*p.c+lz*p.s,p.z-lx*p.s+lz*p.c]);}return o;}
  function steckt(a,b){var m=0;punkte(a).forEach(function(P){var t=tief(b,P[0],P[1]);if(t>m)m=t;});return m;}
  var R={zahl:L.length,P:[],F:[],W:[]},gesehen={};
  Object.keys(PROP_GRID).forEach(function(k){var B=PROP_GRID[k];for(var i=0;i<B.length;i++)for(var j=i+1;j<B.length;j++){var a=B[i],b=B[j];
    var id=nm(a)<nm(b)?nm(a)+"#"+nm(b):nm(b)+"#"+nm(a);if(gesehen[id])continue;gesehen[id]=1;
    if(a.w&&a.w===b.w)continue;
    if(a.inst&&b.inst&&a.d===b.d&&a.d.indexOf("fels")>=0)continue;   /* zwei Felsbrocken, die aneinander liegen, sind eine Felsgruppe */
    var t=Math.max(steckt(a,b),steckt(b,a));if(t>0.25)R.P.push({t:+t.toFixed(2),a:nm(a),b:nm(b),x:+((a.x+b.x)/2).toFixed(1),z:+((a.z+b.z)/2).toFixed(1)});}});
  R.P.sort(function(p,q){return q.t-p.t;});
  var SZr=GH*CS/2+12;
  function fahrbahn(x,z){
    if(Math.abs(x)<RL/2+6&&(Math.abs(z-SZr)<4.2||Math.abs(z+SZr)<4.2))return "Hauptstrasse";
    if(Math.abs(z)<124&&(Math.abs(x-RX)<3.6||Math.abs(x+RX)<3.6))return "Querstrasse";
    if(z>-104&&z<122&&(Math.abs(x-112)<3.6||Math.abs(x+112)<3.6))return "Ring";
    if(Math.abs(x)<118&&(Math.abs(z-118)<3.6||Math.abs(z+100)<3.6))return "Ring";
    if(typeof STADT!=="undefined"&&STADT&&STADT.plan)for(var i=0;i<STADT.plan.roads.length;i++){var r=STADT.plan.roads[i],dx=r.b[0]-r.a[0],dz=r.b[1]-r.a[1],l2=dx*dx+dz*dz,t=Math.max(0,Math.min(1,((x-r.a[0])*dx+(z-r.a[1])*dz)/l2));
      if(Math.hypot(x-(r.a[0]+dx*t),z-(r.a[1]+dz*t))<r.w/2-0.6)return "Oststadt";}
    return null;}
  L.forEach(function(p){
    if(p.art!=="stamm"&&p.art!=="mast"){var f=fahrbahn(p.x,p.z);if(f)R.F.push(nm(p)+" ("+f+", "+p.art+")");}
    /* das Taxi parkt in der Stellreihe des Parkplatzes; die Reihe ist als Ganzes gesperrt (parkplatz()) */
    if(p.art==="klein"&&p.d.indexOf("taxi")<0&&imBau(p.x,p.z))for(var si=0;si<WORLD_SOLIDS.length;si++){var S=WORLD_SOLIDS[si];if(Math.abs(p.x-S.x)<=S.hw&&Math.abs(p.z-S.z)<=S.hd){
      var d=Math.min(S.hw-Math.abs(p.x-S.x),S.hd-Math.abs(p.z-S.z));
      /* der Kasten gehoert einem Ding oder einer Gruppe (Brunnen, Marktstand-Reihe, Containerstapel): in seiner Mitte steht eines */
      var eigen=L.some(function(o){return Math.hypot(o.x-S.x,o.z-S.z)<0.8;});if(eigen)break;
      if(!S.door&&S.hw<=15&&S.hd<=15&&d>=0.6)R.W.push(nm(p)+" ("+d.toFixed(1)+" m tief im Kasten um "+S.x.toFixed(0)+"|"+S.z.toFixed(0)+")");break;}}});
  /* H  Hof im Hang: Gaerten und Parkhoefe der Viertel (g._hoefe) duerfen nicht in ansteigendem Gelaende liegen */
  R.H=[];R.hoefe=0;var bH=window._bergHoehe;
  ((window._viertelSolver&&window._viertelSolver.VIERTEL)||[]).forEach(function(g){(g._hoefe||[]).forEach(function(h){R.hoefe++;if(!bH)return;var m=0;
    for(var i=-2;i<=2;i++)for(var j=-2;j<=2;j++){var y=bH(h.x+i*h.w/4,h.z+j*h.d/4);if(y>m)m=y;}
    if(m>0.4)R.H.push(g.name+": "+h.art+" @"+h.x.toFixed(0)+"|"+h.z.toFixed(0)+" ("+m.toFixed(1)+" m Gelaende)");});});
  R.geraeumt=window._unterholzGeraeumt|0;R.gerettet=window._gruenGerettet|0;return R;}`
mitSonden(datei, { ueber: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 60000, viewport: { width: 480, height: 300 }, screen: { width: 1280, height: 900 } })
for (let i = 0; i < 80; i++) { const z = await page.evaluate(() => ({ g: (window._gebaeude || []).length, l: window._ladeOffen | 0 })); if (z.g > 200 && z.l === 0) break; await page.waitForTimeout(3000) }
await page.waitForTimeout(40000)   /* der Entwirrer rueckt nach der letzten Ladung noch einmal */
const R = await page.evaluate(() => window.__th.ueber())
await browser.close(); aufraeumen(TMP)
const n = alle ? 999 : 25
console.log(`feste Dinge mit Kasten: ${R.zahl} · Unterholz geraeumt: ${R.geraeumt} · Baeume, Lampen, Zaunfelder gerettet: ${R.gerettet}`)
console.log(`P  Fuss in Fuss (> 0,25 m): ${R.P.length}`); R.P.slice(0, n).forEach((p) => console.log(`   ${p.t} m  ${p.a}  <->  ${p.b}`))
console.log(`F  auf der Fahrbahn: ${R.F.length}`); R.F.slice(0, n).forEach((s) => console.log('   ' + s))
console.log(`W  in einer Hauswand: ${R.W.length}`); R.W.slice(0, n).forEach((s) => console.log('   ' + s))
console.log(`H  Hof im Hang (von ${R.hoefe} Gaerten und Parkhoefen): ${R.H.length}`); R.H.slice(0, n).forEach((s) => console.log('   ' + s))
console.log(`JS-Fehler: ${jsFehler.length}`)
const rot = R.P.length + R.F.length + R.W.length + R.H.length
console.log(rot ? `ROT: ${rot} Befunde` : 'GRUEN: nichts steht ineinander')
process.exit(rot ? 1 : 0)
