/* th-kursfahrt.mjs — fährt jede Strecke mit jeder Auto-Klasse von einem Bot ab (echte autoFahr-Physik, ohne Bild)
 *   node spiele-dev/tools/th-kursfahrt.mjs
 * Ein «Pure-Pursuit»-Fahrer lenkt auf einen Punkt 10 m voraus und nimmt das Gas zurück, wenn die Kurve eng wird.
 * Gemessen werden Rundenzeit, Zeit abseits der Strecke (>9 m = Strafe), Wandtreffer (Tempo fällt plötzlich) und ob die
 * Strecke überhaupt fahrbar ist. Das ist KEIN Fahrgefühl am Handy, aber es zeigt, ob eine Ecke so eng ist, dass
 * jedes Auto hängen bleibt. Die Lenkrichtung (Vorzeichen von steer.x) wird nicht geraten: es wird mit beiden gefahren. */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = 'spiele-dev/tools/_kursfahrt_probe.html'
const SONDE = `function(ki,ci,vz){
  RWAHL.k=ki;RWAHL.c=ci;var k=kursHol(KURSE[ki]),kl=KLASSEN[ci];
  document.getElementById("rundenErgebnis").style.display="none";MINI_ERG.on=false;
  if(!rennenAufbau(k,kl,null))return {fehler:"kein Auto"};
  RENNEN.start=0;var dt=0.05,t=0,strafe=0,s=0,treffer=0,maxOff=0,vor=0,zu=0,L=k.pfad.length;
  for(var i=0;i<8000;i++){
    var p=spielerPos(),best=1e9,bs=s;
    for(var d=-4;d<=30;d+=1){var q=Traumstadt.sample(k.pfad,(((s+d)%L)+L)%L),e=Math.hypot(q.x-p.x,q.z-p.z);if(e<best){best=e;bs=(((s+d)%L)+L)%L;}}
    s=bs;var z=Traumstadt.sample(k.pfad,(s+13)%L),want=Math.atan2(z.x-p.x,z.z-p.z),diff=((want-carRot+Math.PI*3)%(Math.PI*2))-Math.PI;
    steer.x=Math.max(-1,Math.min(1,diff*1.5*vz));steer.z=Math.abs(diff)>0.7?0:-1;
    /* Festgefahren (Weltrand, Wand): ein Mensch setzt zurück. Der Fahrer auch: 1 s Rückwärtsgang mit Gegenlenken. */
    if(Math.abs(carSpeed)<0.5)zu++;else zu=0;if(zu>20){vor=30;zu=0;}
    if(vor>0){vor--;steer.z=1;steer.x=-steer.x;}
    var v0=carSpeed;autoFahr(dt);if(v0>6&&carSpeed<v0*0.5)treffer++;
    t+=dt;var off=Traumstadt.abstand([p.x,p.z],k.pts,true);if(off>9)strafe+=dt*2;maxOff=Math.max(maxOff,off);
    var r=RENNEN.ring.position;if(Math.hypot(p.x-r.x,p.z-r.z)<10&&off<9){RENNEN.schritte++;if(RENNEN.schritte>=k.ringe)break;rennenZiel();}
  }
  var fertig=RENNEN.schritte>=k.ringe;RENNEN.an=false;steer.x=0;steer.z=0;aussteigen();
  return {kurs:k.id,klasse:kl.id,vz:vz,fertig:fertig,zeit:+t.toFixed(1),strafe:+strafe.toFixed(1),treffer:treffer,maxOff:+maxOff.toFixed(1),ringe:RENNEN.schritte+"/"+k.ringe};}`
mitSonden('traumhaus.html', { kursfahrt: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 60000, viewport: { width: 480, height: 300 }, screen: { width: 1280, height: 900 } })
const ergebnisse = []
for (const ki of (process.env.KURSE || '0,1,2,3').split(',').map(Number)) for (const ci of [0, 1, 2]) {
  let beste = null
  for (const vz of [-1, 1]) {
    const r = await page.evaluate(([a, b, c]) => window.__th.kursfahrt(a, b, c), [ki, ci, vz])
    if (process.env.ALLE) console.log('   Versuch', JSON.stringify(r))
    if (!beste || (r.fertig && (!beste.fertig || r.strafe + r.treffer < beste.strafe + beste.treffer))) beste = r
    if (r.fertig && r.strafe < 3) break
  }
  ergebnisse.push(beste)
  console.log(JSON.stringify(beste))
}
const schlecht = ergebnisse.filter((r) => !r.fertig || r.strafe > 15 || r.treffer > 6)
console.log(`\n${ergebnisse.length - schlecht.length} von ${ergebnisse.length} Fahrten sauber (fertig, Strafe ≤ 15 s, ≤ 6 Wandtreffer), JS-Fehler: ${jsFehler.length}`)
for (const r of schlecht) console.log('  ❌', JSON.stringify(r))
await browser.close(); aufraeumen(TMP)
process.exit(schlecht.length || jsFehler.length ? 1 : 0)
