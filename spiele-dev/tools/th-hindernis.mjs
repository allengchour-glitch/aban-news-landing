/* th-hindernis.mjs — laeuft man zu Fuss durch Waende, Moebel und Stadtmoebel?
 *
 *   node spiele-dev/tools/th-hindernis.mjs [datei.html]
 *
 * Gemessen wird mit der echten Laufphysik (`steerMove`), je Gegenstand ZWEIMAL:
 * einmal mit ausgeschalteten Hindernissen (Gegenprobe: der Weg ist sonst frei) und einmal
 * mit. Nur wer ohne durchkommt und mit haengen bleibt, zaehlt als "haelt". So kann kein
 * Nachbarhaus und kein Ufer das Ergebnis schoenen.
 *
 *   1  Stadt: Baeume, Masten, kleine Dinge, gebaeudegrosse Modelle ohne eigenen Kollider
 *   2  niemand wird eingesperrt: aus der Mitte jedes geprueften Kastens kommt man heraus
 *   3  Haus: Wand haelt, Fenster haelt, Tuer und offene Kante lassen durch (bestehende Regel, hier als Regression)
 *   4  Haus: Sofa haelt, Gemaelde (an der Wand) nicht
 *   5  Fahrbahnen bleiben frei (kein Hindernis auf einer Strassenachse)
 */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const datei = process.argv[2] || 'traumhaus.html', TMP = '_hind_tmp.html'
const SONDE = `function(was,arg){
  var s=sims[0];
  function geh(x0,z0,x1,z1){camA=0;s.x=x0;s.z=z0;s.state="steer";
    for(var n=0;n<400;n++){var dx=x1-s.x,dz=z1-s.z,d=Math.hypot(dx,dz);if(d<0.3)break;steerMove(s,{x:dx/d,z:dz/d},0.05,false);}
    return +Math.hypot(x1-s.x,z1-s.z).toFixed(2);}
  if(was==="bauen"){gruenRetten();propsBauen();if(unterholzRetten()>0)propsBauen();return PROP_ZAHL;}
  if(was==="stadt"){gruenRetten();propsBauen();if(unterholzRetten()>0)propsBauen();var out={stamm:[],mast:[],klein:[],gross:[]};
    PROP_LISTE.forEach(function(e){out[e[1]].push(e);});
    var erg={namen:{}};PROP_LISTE.forEach(function(e){if(e[1]==="gross")erg.namen[e[0]]=1;});erg.namen=Object.keys(erg.namen);
    Object.keys(out).forEach(function(art){var L=out[art],schritt=Math.max(1,Math.floor(L.length/(arg*1.6))),r={zahl:L.length,geprueft:0,haelt:0,durch:[],raus:0,rausRot:[]};
      for(var i=0;i<L.length&&r.geprueft<arg;i+=schritt){var e=L[i],q=e[2];
        if(q.schieb){r.schiebbar=(r.schiebbar||0)+1;continue;}   /* weicht mit Absicht (th-schieben prueft das); hier zaehlt nur, was FEST ist */
        var weit=q.hd+2.5,nx=q.s,nz=q.c,alt=PROP_GRID;
        /* quer durch die Mitte, entlang der kurzen Achse des Modells */
        var ax=q.x-nx*weit,az=q.z-nz*weit,bx=q.x+nx*weit,bz=q.z+nz*weit;
        PROP_GRID={};var frei=geh(ax,az,bx,bz)<0.4;PROP_GRID=alt;
        if(!frei)continue;r.geprueft++;
        var rest=geh(ax,az,bx,bz);
        if(rest>1)r.haelt++;else r.durch.push(e[0]+"@"+q.x.toFixed(0)+"|"+q.z.toFixed(0));
        geh(q.x,q.z,ax,az);var draussen=Math.hypot(s.x-q.x,s.z-q.z)>q.hd+0.3;   /* aus dem Kasten heraus, auch wenn danach ein Nachbar steht */
        if(draussen)r.raus++;else r.rausRot.push(e[0]+"@"+q.x.toFixed(0)+"|"+q.z.toFixed(0));}
      erg[art]=r;});
    return erg;}
  if(was==="wand"){ /* arg: Typ oder null; Kante rechts der Zelle (gx,gy) */
    var gx=arg[1],gy=arg[2];applyWall(gx,gy,1,arg[0]);return geh(cx(gx),cz(gy),cx(gx+1),cz(gy));}
  if(was==="moebel"){doPlaceFurn(arg[0],arg[1],arg[2],0,true);return furn.length;}
  if(was==="weg"){doDelete(arg[0],arg[1],true);return furn.length;}
  if(was==="quer"){var f=furnAt(arg[0],arg[1]);var k=f?moebelKasten(f):null;
    return {kasten:k?[+k.hw.toFixed(2),+k.hd.toFixed(2)]:null,rest:geh(cx(arg[0])-3,cz(arg[1]),cx(arg[0])+3,cz(arg[1])),raus:geh(cx(arg[0]),cz(arg[1]),cx(arg[0])-3,cz(arg[1]))};}
  if(was==="frei"){ /* erste leere 3x1-Zeile ohne Waende und Moebel im Grundstueck */
    for(var y=2;y<GH-2;y++)for(var x=4;x<GW-6;x++){var ok=true;
      for(var i=-1;i<=3&&ok;i++){if(furnAt(x+i,y))ok=false;["0","1"].forEach(function(dd){if(walls[(x+i)+","+y+","+dd]||walls[(x+i)+","+(y+1)+","+dd])ok=false;});}
      if(ok&&!inSolid(cx(x),cz(y))&&!imWasser(cx(x),cz(y)))return [x,y];}
    return null;}
  if(was==="strasse"){gruenRetten();propsBauen();if(unterholzRetten()>0)propsBauen();var n=0,rot=[];
    STADT.plan.roads.forEach(function(r,ri){var dx=r.b[0]-r.a[0],dz=r.b[1]-r.a[1],len=Math.hypot(dx,dz),ux=dx/len,uz=dz/len;
      /* Achse und beide Spurmitten, alle 3 m */
      [0,-r.w/4,r.w/4].forEach(function(o){for(var t=0;t<=len;t+=3){var x=r.a[0]+ux*t-uz*o,z=r.a[1]+uz*t+ux*o;n++;if(imProp(x,z))rot.push(ri+"@"+x.toFixed(0)+"|"+z.toFixed(0));}});});
    return {punkte:n,rot:rot.slice(0,8),rotZahl:rot.length};}
  return {props:PROP_ZAHL,lade:window._ladeOffen|0,geb:(window._gebaeude||[]).length};}`
mitSonden(datei, { hind: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 60000, viewport: { width: 480, height: 300 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.hind(w, a), [w, a])
let ok = 0, rot = 0
const pruef = (n, g, i = '') => { if (g) { ok++; console.log('  OK   ' + n) } else { rot++; console.log('  ROT  ' + n + (i ? '  -> ' + i : '')) } }
/* warten, bis die Welt geladen ist (Signal des Spiels, keine Frist) */
for (let i = 0; i < 80; i++) { const z = await tu(); if (z.geb > 200 && z.lade === 0) break; await page.waitForTimeout(3000) }
await page.waitForTimeout(12000)
console.log('Stand:', JSON.stringify(await tu()))
console.log('\n1+2  Stadt')
const S = await tu('stadt', 14)
console.log('  gebaeudegross, voll gesperrt:', S.namen.join(', '))
for (const [art, name] of [['stamm', 'Baeume (Stamm)'], ['mast', 'Masten und Laternen'], ['klein', 'kleine Dinge (Bank, Kiste, Bude …)'], ['gross', 'gebaeudegross ohne eigenen Kollider']]) {
  const r = S[art]
  pruef(`${name}: ${r.haelt} von ${r.geprueft} halten (vorhanden ${r.zahl})`, r.geprueft > 0 && r.haelt === r.geprueft, 'durchlaufen: ' + r.durch.slice(0, 5).join(', '))
  pruef(`${name}: aus der Mitte kommt man heraus (${r.raus} von ${r.geprueft})`, r.raus === r.geprueft, r.rausRot.slice(0, 4).join(', '))
}
console.log('\n3  Hauswaende')
const z = await tu('frei')
pruef('freie Stelle im Grundstueck gefunden', !!z, JSON.stringify(z))
if (z) {
  pruef('ohne Wand: frei', (await tu('wand', [null, z[0], z[1]])) < 0.4)
  const w = await tu('wand', ['wand', z[0], z[1]]); pruef('Wand haelt', w > 0.9, 'rest ' + w)
  const f = await tu('wand', ['fenster', z[0], z[1]]); pruef('Fenster haelt', f > 0.9, 'rest ' + f)
  const t = await tu('wand', ['tuer', z[0], z[1]]); pruef('Tuer laesst durch', t < 0.4, 'rest ' + t)
  await tu('wand', [null, z[0], z[1]])
  console.log('\n4  Moebel')
  await tu('moebel', ['sofa', z[0] + 1, z[1]]); await page.waitForTimeout(9000)
  const so = await tu('quer', [z[0] + 1, z[1]])
  pruef('Sofa haelt (Kasten aus dem Modell)', !!so.kasten && so.rest > 1, JSON.stringify(so))
  pruef('vom Sofa kommt man wieder weg', so.raus < 0.4, JSON.stringify(so))
  await tu('weg', [z[0] + 1, z[1]])
  pruef('Sofa entfernt: wieder frei', (await tu('quer', [z[0] + 1, z[1]])).rest < 0.4)
  await tu('moebel', ['gemaelde', z[0] + 1, z[1]]); await page.waitForTimeout(6000)
  const ge = await tu('quer', [z[0] + 1, z[1]])
  pruef('Gemaelde sperrt nicht', ge.rest < 0.4, JSON.stringify(ge))
  await tu('weg', [z[0] + 1, z[1]])
}
console.log('\n5  Fahrbahnen')
const st = await tu('strasse')
pruef(`kein Hindernis auf einer Strassenachse (${st.punkte} Punkte)`, st.punkte > 50 && st.rotZahl === 0, JSON.stringify(st))
pruef('keine JavaScript-Fehler', jsFehler.length === 0, jsFehler.slice(0, 3).join(' | '))
console.log(`\n${ok} gruen, ${rot} rot`)
await browser.close(); aufraeumen(TMP); process.exit(rot ? 1 : 0)
