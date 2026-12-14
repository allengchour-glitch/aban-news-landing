/* th-autofuss.mjs — Figur zu Fuss gegen fahrende Verkehrsautos (User 14.12.2026: «durch auto laufen?»).
 *
 * Prueft zwei Dinge:
 *  1. BREMSEN: steht die Figur 12 m vor einem Wagen auf dessen Spur, haelt er an, ohne sie zu erreichen
 *     (kleinster Abstand Wagenmitte -> Figur entlang der Fahrtrichtung, ueber 160 Bilder).
 *  2. KOLLISION: von neben dem Wagen aus in acht Richtungen in den Wagenkasten laufen (steerMove);
 *     die Figur darf nie innen ankommen.
 * Mit ARG `alt` laeuft das Werkzeug gegen `git show HEAD:traumhaus.html` (Vorher-Zahl).
 * Software-Renderer: nur Logik, keine Bildrate. */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
import { writeFileSync } from 'node:fs'
import { execSync } from 'node:child_process'

const ALT = process.argv.includes('alt')
const QUELLE = ALT ? 'spiele-dev/tools/_autofuss_alt.html' : 'traumhaus.html'
if (ALT) writeFileSync(QUELLE, execSync('git show origin/main:traumhaus.html', { maxBuffer: 1 << 28 }))
const TMP = 'spiele-dev/tools/_autofuss_probe.html'
mitSonden(QUELLE, {
  autofuss: `function(){
    var out={};var si=meinSi(),s=sims[si];
    function wahl(){return verkehr.filter(function(c){return c!==driveCar&&c.route.axis!=="viertel"&&c.mesh.visible;});}
    var cs=wahl();out.sichtbareWagen=cs.length;if(!cs.length)return out;
    updVerkehr(0.05);
    var v=cs[0],fx,fz;
    if(v._fx===undefined&&!window.__altStand){ /* alter Stand kennt _fx nicht: aus der Bewegung ableiten */ }
    var p0={x:v.mesh.position.x,z:v.mesh.position.z};updVerkehr(0.05);
    var d={x:v.mesh.position.x-p0.x,z:v.mesh.position.z-p0.z},l=Math.hypot(d.x,d.z)||1;fx=d.x/l;fz=d.z/l;
    out.fahrtrichtung=[+fx.toFixed(2),+fz.toFixed(2)];
    s.x=v.mesh.position.x+fx*12;s.z=v.mesh.position.z+fz*12;
    var minAl=99,ende=0;
    for(var i=0;i<160;i++){updVerkehr(0.05);
      var dx=s.x-v.mesh.position.x,dz=s.z-v.mesh.position.z,al=dx*fx+dz*fz;
      if(al<minAl)minAl=al;ende=al;}
    out.bremsen={kleinsterAbstand:+minAl.toFixed(2),endAbstand:+ende.toFixed(2)};
    /* Kollision: Wagen anhalten (Ampel egal): Figur 2,2 m seitlich der Mitte, in 8 Richtungen in den Kasten laufen */
    var cx=v.mesh.position.x,cz=v.mesh.position.z,tief=0,reinOhneWiderstand=0;
    var qx=-fz,qz=fx; /* seitlich */
    for(var k=0;k<8;k++){
      s.x=cx+qx*2.2;s.z=cz+qz*2.2;
      var w=k*Math.PI/4,sv={x:Math.cos(w),z:Math.sin(w)};
      var innen=false;
      for(var j=0;j<40;j++){steerMove(s,sv,0.05,false);
        var dx2=s.x-cx,dz2=s.z-cz,al2=Math.abs(dx2*fx+dz2*fz),qu2=Math.abs(-dx2*fz+dz2*fx);
        if(al2<2.0&&qu2<0.9)innen=true;
        if(qu2<tief||tief===0)tief=qu2;}
      if(innen)reinOhneWiderstand++;}
    out.kollision={richtungenInnen:reinOhneWiderstand,kleinsterSeitenabstand:+tief.toFixed(2)};
    return out;}`
}, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 70000, viewport: { width: 1100, height: 620 }, screen: { width: 1920, height: 1080 } })
const r = await page.evaluate(() => window.__th.autofuss())
console.log(ALT ? 'VORHER (origin/main):' : 'NACHHER (Arbeitsstand):', JSON.stringify(r))
console.log('JS-Fehler:', jsFehler.length, jsFehler.slice(0, 2))
await browser.close()
aufraeumen(TMP, ...(ALT ? [QUELLE] : []))
