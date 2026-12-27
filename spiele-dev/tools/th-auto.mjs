/* th-auto.mjs — das Auto: Tank, Schaden mit Dellen, Reparatur, Rutschen, Nicken, Einsteigen, Kofferraum.
 *
 *   node spiele-dev/tools/th-auto.mjs [datei.html]
 *
 * Gefahren wird mit der echten Fahrphysik (`autoFahr`) auf der Oststadt-Achse x = 560 (12 m breit, frei).
 *   1  Tank: Verbrauch nach Strecke, leer = kein Antrieb, Kanister fuellt nach, Tankstelle rechnet richtig ab
 *   2  Unfall: Schaden steigt, das Blech ist wirklich verformt (Punkte verschoben, hoechstens 0,38 m), Raeder nicht
 *   3  Schaden kostet Hoechsttempo, Totalschaden = Schritttempo, Werkstatt macht das Blech wieder glatt
 *   4  Leihwagen im Rennen: weder Verbrauch noch Schaden
 *   5  Rutschen: schnell und voll eingelenkt schiebt der Wagen nach aussen, langsam nicht, bei Regen staerker
 *   6  Nicken: Nase hebt sich beim Anfahren und taucht beim Bremsen
 *   7  Einsteigen: die Figur laeuft erst zur Fahrertuer; Kofferraum laedt um und merkt es sich
 */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const datei = process.argv[2] || 'traumhaus.html', TMP = '_auto_tmp.html'
const SONDE = `function(was,arg){
  var A=RENNEN.auto,s=sims[0];
  function rein(x,z,rot){if(fahren)aussteigen();A.mesh.position.set(x,.05,z);A.mesh.rotation.y=rot;einsteigen(A,false);carRot=rot;carSpeed=0;carQuer=0;RENNEN.an=false;return fahren;}
  function fahr(n,gas,lenk,brems){var d=0,vmax=0,qmax=0,pmin=9,pmax=-9;for(var i=0;i<n;i++){steer.x=lenk||0;steer.z=brems?1:(gas?-1:0);var x=A.mesh.position.x,z=A.mesh.position.z;autoFahr(0.05);
      d+=Math.hypot(A.mesh.position.x-x,A.mesh.position.z-z);vmax=Math.max(vmax,carSpeed);qmax=Math.max(qmax,Math.abs(carQuer));pmin=Math.min(pmin,carPitch);pmax=Math.max(pmax,carPitch);}
    steer.x=0;steer.z=0;return {weg:+d.toFixed(1),v:+carSpeed.toFixed(2),vmax:+vmax.toFixed(2),quer:+qmax.toFixed(2),pmin:+pmin.toFixed(4),pmax:+pmax.toFixed(4)};}
  function blech(){var mx=0,n=0,rad=0,R=(A.raeder||[]).concat(A.wheels||[]),v=new THREE.Vector3(),w=new THREE.Vector3();A.mesh.updateMatrixWorld(true);
    (A._blech||[]).forEach(function(o){var a=o.geometry.attributes.position.array,u=o.userData._urform;   /* Abstand in WELT-Metern, nicht im Netz */
      for(var i=0;i<a.length;i+=3){v.set(a[i],a[i+1],a[i+2]).applyMatrix4(o.matrixWorld);w.set(u[i],u[i+1],u[i+2]).applyMatrix4(o.matrixWorld);var d=v.distanceTo(w);if(d>1e-4)n++;if(d>mx)mx=d;}
      for(var p=o;p;p=p.parent)if(R.indexOf(p)>=0)rad++;});
    return {max:+mx.toFixed(3),punkte:n,netze:(A._blech||[]).length,radNetze:rad,raeder:R.length};}
  if(was==="neu"){autoZustand(A);A.tank=arg[0];A.schaden=arg[1];A.dellen=[];A._totalGemeldet=0;if(A._blech)autoDellenAnwenden(A);return 1;}
  if(was==="strecke"){rein(560,arg[2]||-280,0);return fahr(arg[0],1,arg[1]||0);}
  if(was==="weiter"){return fahr(arg[0],arg[1],arg[2],arg[3]);}
  if(was==="inv"){if(!stats.inv)stats.inv={};stats.inv[arg[0]]=arg[1];return 1;}
  if(was==="tankstelle"){rein(TANKSTELLE.x,TANKSTELLE.z+1,0);autoKnoepfe();var b=document.getElementById("tankBtn"),g0=geld,t0=A.tank,sicht=b.style.display,txt=b.textContent;geld=arg;geldLast=arg;b.click();
    return {sicht:sicht,txt:txt,getankt:+(A.tank-t0).toFixed(1),kostet:arg-geld,tank:+A.tank.toFixed(1)};}
  if(was==="knopfFern"){rein(560,-280,0);autoKnoepfe();return document.getElementById("tankBtn").style.display;}
  if(was==="baum"){var best=null;for(var i=0;i<PROP_LISTE.length;i++){var p=PROP_LISTE[i][2];if(p.art!=="stamm"||!p.w)continue;var ok=true;for(var d=-12;d<-0.8&&ok;d+=0.5)if(imBau(p.x+d,p.z)||inSolid(p.x+d,p.z)||imWasser(p.x+d,p.z)||imProp(p.x+d,p.z))ok=false;if(ok){best=p;break;}}
    if(!best)return {fehler:"kein Baum"};rein(best.x-11,best.z,Math.PI/2);var f=fahr(70,1,0);return {f:f,schaden:+A.schaden.toFixed(1),dellen:A.dellen.length,blech:blech(),x:+A.mesh.position.x.toFixed(1),bx:+best.x.toFixed(1)};}
  if(was==="werkstatt"){rein(-6,88,0);geld=arg;geldLast=arg;var w=document.getElementById("werkBtn"),vor=A.schaden;w.click();return {kostet:arg-geld,schaden:A.schaden,blech:blech(),soll:50+Math.round(vor*3)};}
  if(was==="rennen"){rein(560,-280,0);RENNEN.an=true;RENNEN.start=0;RENNEN.kl=null;var t0=A.tank,s0=A.schaden;var f=fahr(120,1,0);var r=autoRumms(A,12,A.mesh.position.x,A.mesh.position.z+2,0,-1);RENNEN.an=false;return {tank:t0-A.tank,schaden:A.schaden-s0,rumms:r,weg:f.weg};}
  if(was==="wetter"){wetter=arg;return wetter;}
  if(was==="einstieg"){if(fahren)aussteigen();A.mesh.position.set(560,.05,-200);A.mesh.rotation.y=0;s.x=560+arg;s.z=-197;s.state="idle";steer.x=0;steer.z=0;einsteigenGehen(A,false);
    var sofort=fahren,n=0,dmin=99;while(!fahren&&n<200){einstiegTakt(0.05);n++;dmin=Math.min(dmin,Math.hypot(s.x-(560+1.35),s.z-(-200)));}
    var r={sofort:sofort,schritte:n,fahren:fahren,tuerAbstand:+dmin.toFixed(2)};if(fahren)aussteigen();return r;}
  if(was==="koffer"){if(fahren)aussteigen();var E=window.autoRec||stadtAutos.filter(function(c){return c!==A&&c.mesh;})[0];if(!E)return {fehler:"kein Wagen"};E.mesh.visible=true;if(E!==window.autoRec){E.parked=true;}   /* der Leihwagen hat keinen Kofferraum */
    var r0=E.mesh.rotation.y;s.x=E.mesh.position.x-Math.sin(r0)*2.8;s.z=E.mesh.position.z-Math.cos(r0)*2.8;autoZustand(E);stats.inv={dietrich:2};E.koffer={};
    var hinten=kofferWagen()===E;s.x=E.mesh.position.x+Math.sin(r0)*6;s.z=E.mesh.position.z+Math.cos(r0)*6;var vorn=kofferWagen()===E;
    s.x=E.mesh.position.x-Math.sin(r0)*2.8;s.z=E.mesh.position.z-Math.cos(r0)*2.8;autoKnoepfe();var knopf=document.getElementById("kofferBtn").style.display;
    kofferMenue(E);var b=document.querySelector('#kofferMenue button[data-koffer="rein:dietrich"]');if(b)b.click();
    var r={hinten:hinten,vorn:vorn,knopf:knopf,tasche:stats.inv.dietrich,wagen:E.koffer.dietrich|0,eigen:E===window.autoRec,gemerkt:stats.auto&&stats.auto.koffer?stats.auto.koffer.dietrich|0:null};
    var m=document.getElementById("kofferMenue");if(m)m.remove();return r;}
  return {tank:+A.tank.toFixed(2),schaden:+A.schaden.toFixed(1),inv:stats.inv||{},geb:(window._gebaeude||[]).length,lade:window._ladeOffen|0,stadt:!!STADT,auto:!!RENNEN.auto};}`
mitSonden(datei, { au: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 60000, viewport: { width: 480, height: 300 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.au(w, a), [w, a])
let ok = 0, rot = 0
const pruef = (n, g, i = '') => { if (g) { ok++; console.log('  OK   ' + n) } else { rot++; console.log('  ROT  ' + n + (i ? '  -> ' + i : '')) } }
for (let i = 0; i < 80; i++) { const z = await page.evaluate(() => { try { return window.__th.au() } catch (e) { return {} } }); if (z.geb > 200 && z.lade === 0 && z.auto) break; await page.waitForTimeout(3000) }
await page.waitForTimeout(12000)

console.log('1  Tank')
await tu('neu', [50, 0])
const f1 = await tu('strecke', [500, 0]), z1 = await tu()
pruef(`${f1.weg} m gefahren, Verbrauch ${(50 - z1.tank).toFixed(2)} l (Soll 1,2 l je 100 m)`, f1.weg > 250 && Math.abs((50 - z1.tank) - f1.weg * 0.012) < 0.15, JSON.stringify([f1, z1.tank]))
await tu('neu', [0, 0]); await tu('inv', ['kanister', 0])
const leer = await tu('strecke', [80, 0])
pruef('leerer Tank: der Wagen kommt nicht vom Fleck', leer.weg < 1 && leer.vmax < 0.5, JSON.stringify(leer))
await tu('inv', ['kanister', 1])
const kan = await tu('strecke', [80, 0]), zk = await tu()
pruef('mit Kanister im Gepaeck: 15 l eingefuellt, Kanister weg, der Wagen faehrt', kan.weg > 20 && zk.tank > 14 && zk.tank <= 15 && !zk.inv.kanister, JSON.stringify([kan, zk]))
pruef('fern der Tankstelle kein Tankknopf', (await tu('knopfFern')) === 'none')
await tu('neu', [10, 0])
const tk = await tu('tankstelle', 1000)
pruef('an der Zapfsaeule: Knopf mit Preis, 40 l fuer 80 $, Tank voll', tk.sicht === 'block' && /80 \$/.test(tk.txt) && tk.getankt === 40 && tk.kostet === 80 && tk.tank === 50, JSON.stringify(tk))
await tu('neu', [10, 0])
const arm = await tu('tankstelle', 30)
pruef('mit 30 $: 15 l, nicht mehr', arm.getankt === 15 && arm.kostet === 30, JSON.stringify(arm))

console.log('2  Unfall')
await tu('neu', [50, 0])
const un = await tu('baum')
pruef('Baum haelt den Wagen, Schaden steigt, eine Delle gemerkt', !un.fehler && un.x < un.bx && un.schaden > 10 && un.dellen >= 1, JSON.stringify(un))
pruef(`das Blech ist verformt (${un.blech.punkte} Punkte, groesste Verschiebung ${un.blech.max} m, Grenze 0,38)`, un.blech.punkte >= 4 && un.blech.max > 0.03 && un.blech.max <= 0.385, JSON.stringify(un.blech))
pruef(`kein Rad im Blech (${un.blech.raeder} Raeder am Wagen)`, un.blech.radNetze === 0 && un.blech.raeder >= 2, JSON.stringify(un.blech))
console.log('3  Folgen und Reparatur')
await tu('neu', [50, 50])
const lahm = await tu('strecke', [200, 0])
pruef(`50 % Schaden: Hoechsttempo ${lahm.vmax} statt 13 m/s (Soll 10,4)`, Math.abs(lahm.vmax - 10.4) < 0.15, JSON.stringify(lahm))
await tu('neu', [50, 100])
const tot = await tu('strecke', [200, 0])
pruef(`Totalschaden: nur noch ${tot.vmax} m/s`, tot.vmax < 2.3 && tot.vmax > 1, JSON.stringify(tot))
await tu('neu', [50, 0]); const un2 = await tu('baum')
const wk = await tu('werkstatt', 2000)
pruef(`Werkstatt: ${wk.kostet} $ (Soll ${wk.soll}), Schaden 0, Blech wieder in Urform`, wk.kostet === wk.soll && wk.schaden === 0 && wk.blech.punkte === 0 && un2.blech.punkte > 0, JSON.stringify([wk, un2.blech]))
console.log('4  Leihwagen im Rennen')
await tu('neu', [50, 0])
const rn = await tu('rennen')
pruef('im Rennen: kein Verbrauch, kein Schaden', rn.weg > 50 && rn.tank === 0 && rn.schaden === 0 && rn.rumms === 0, JSON.stringify(rn))
console.log('5  Rutschen')
await tu('neu', [50, 0]); await tu('wetter', 'sonne')
await tu('strecke', [60, 0, -100]); const schnell = await tu('weiter', [14, 1, 1, 0])
await tu('strecke', [12, 0, -100]); const langsam = await tu('weiter', [14, 0, 1, 0])
pruef(`voll eingelenkt bei 13 m/s: Wagen schiebt (${schnell.quer} m/s quer), bei Anfahrtempo nicht (${langsam.quer})`, schnell.quer > 0.5 && langsam.quer < 0.05, JSON.stringify([schnell, langsam]))
await tu('wetter', 'regen'); await tu('strecke', [60, 0, -100]); const nass = await tu('weiter', [14, 1, 1, 0]); await tu('wetter', 'sonne')
pruef(`bei Regen rutscht er staerker (${nass.quer} gegen ${schnell.quer})`, nass.quer > schnell.quer * 1.2, JSON.stringify(nass))
console.log('6  Nicken')
await tu('neu', [50, 0]); const an = await tu('strecke', [25, 0, -100]); const br = await tu('weiter', [12, 0, 0, 1])
pruef(`Anfahren hebt die Nase (${an.pmin}), Bremsen senkt sie (${br.pmax})`, an.pmin < -0.008 && br.pmax > 0.02, JSON.stringify([an, br]))
console.log('7  Einsteigen und Kofferraum')
const e1 = await tu('einstieg', 5.5), e2 = await tu('einstieg', 30)
pruef(`aus 5 m: erst gehen (${e1.schritte} Schritte bis zur Tuer, Abstand ${e1.tuerAbstand} m), dann fahren`, e1.sofort === false && e1.schritte > 10 && e1.fahren === true && e1.tuerAbstand < 0.4, JSON.stringify(e1))
pruef('aus 30 m (Knopf im Menue): sofort', e2.sofort === true, JSON.stringify(e2))
const ko = await tu('koffer')
pruef('Kofferraum nur am Heck, Knopf da, ein Dietrich wandert in den Wagen', ko.hinten === true && ko.vorn === false && ko.knopf === 'block' && ko.tasche === 1 && ko.wagen === 1, JSON.stringify(ko))
if (ko.eigen) pruef('der eigene Wagen merkt sich den Inhalt', ko.gemerkt === 1, JSON.stringify(ko))
pruef('keine JavaScript-Fehler', jsFehler.length === 0, jsFehler.slice(0, 3).join(' | '))
console.log(`\n${ok} gruen, ${rot} rot`)
await browser.close(); aufraeumen(TMP); process.exit(rot ? 1 : 0)
