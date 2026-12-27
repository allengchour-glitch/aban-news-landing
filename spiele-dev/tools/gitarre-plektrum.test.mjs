// node --test spiele-dev/tools/gitarre-plektrum.test.mjs
// Plektrum und Zupfhand: Die Spitze trifft jede Saite im Moment des Tons
// (15 ms je Saite wie in audio.js), bleibt sonst über den Saiten, die Hand
// springt nicht und die Kuppen ziehen nach dem Lösen sichtbar durch.
import { readFileSync } from 'node:fs';
import { createContext, runInContext } from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';

const ordner=new URL('../../gitarrenstudio-assets/',import.meta.url);
const w={atob};w.window=w;createContext(w);
for(const f of ['links','rechts'])runInContext(readFileSync(new URL(f+'.js',ordner),'utf8'),w);
const {plektrum,zupfen}=w.Rechts;
const ort=(nr,x)=>(nr-3.5)*(1.10-.40*x/64.8);
const HOCH=1.1;
const ab=(von,bis)=>({von,bis}),auf=(von,bis)=>({von,bis,auf:true});

test('Die Spitze steht beim Ton jeder Saite genau auf dieser Saite',()=>{
  for(const [k,saiten] of [[ab(6,1),[6,5,4,3,2,1]],[ab(5,1),[5,4,3,2,1]],[auf(1,6),[1,2,3,4,5,6]],[ab(4,4),[4]],[auf(2,2),[2]]]){
    saiten.forEach((nr,i)=>{
      const [x,y,z]=plektrum(k,ab(6,1),i*.015,.5).plektrum.spitze;
      assert.ok(Math.abs(y-ort(nr,x))<.03,`Saite ${nr}: ${y} statt ${ort(nr,x)}`);
      assert.ok(z<HOCH&&z>.85,`Saite ${nr}: Tiefe ${z}`);
    });
  }
});

test('Abschlag läuft zu den dünnen Saiten, Aufschlag zurück',()=>{
  const y=(k,t)=>plektrum(k,null,t,9).plektrum.spitze[1];
  assert.ok(y(ab(3,3),.03)<y(ab(3,3),0)-.2);
  assert.ok(y(auf(3,3),.03)>y(auf(3,3),0)+.2);
});

test('Der Rückweg liegt über den Saiten, die Hand springt nirgends',()=>{
  const folgen=[[ab(6,1),ab(5,1),1.2],[ab(5,5),auf(3,3),.375],[auf(3,3),ab(2,2),.25],[ab(1,1),auf(5,5),.21],[auf(1,1),ab(6,6),.15]];
  for(const [k,n,dauer] of folgen){
    let vor=null;
    const lauf=.015*Math.abs(k.von-k.bis);
    for(let i=0;i<=600;i++){
      const t=dauer*i/600,v=plektrum(k,n,t,dauer-t),[x,y,z]=v.plektrum.spitze;
      if(t>lauf+.05&&dauer-t>.045)for(let nr=1;nr<=6;nr++)
        if(Math.abs(y-ort(nr,x))<.1)assert.ok(z>HOCH+.09,`${k.von}→${n.von} bei ${t.toFixed(3)} s streift Saite ${nr} (${z.toFixed(2)})`);
      assert.ok(v.plektrum.hub<.02,`Hand wird um ${v.plektrum.hub} angehoben`);
      if(vor){
        const s=Math.hypot(x-vor[0],y-vor[1],z-vor[2])/(dauer/600);
        assert.ok(s<150,`Sprung bei ${t.toFixed(3)} s: ${s.toFixed(0)} cm/s`);
      }
      vor=[x,y,z];
    }
    // Der nächste Schlag beginnt dort, wo dieser Weg endet.
    const a=plektrum(k,n,dauer,0).plektrum.spitze,b=plektrum(n,null,0,9).plektrum.spitze;
    assert.ok(Math.hypot(...a.map((q,i)=>q-b[i]))<.12);
  }
});

test('Das Blatt steht quer zum Schlag und bleibt im Griff',()=>{
  for(const t of [0,.03,.075,.3,.8]){
    const {n,ab:zur,mitte,spitze}=plektrum(ab(6,1),ab(6,1),t,1-t).plektrum;
    assert.ok(n[1]>.75,'Blattfläche quer zur Schlagrichtung');
    assert.ok(zur[2]<-.75,'Spitze zeigt zu den Saiten');
    assert.ok(Math.abs(Math.hypot(...mitte.map((x,i)=>x-spitze[i]))-1.75)<1e-6);
  }
});

test('Finger: Die Kuppe zieht nach dem Ton sichtbar durch, die Hand bleibt ruhig',()=>{
  for(const nr of [1,2,3,4,5,6]){
    const a=zupfen({string:nr,nextString:nr},0,1);
    let weg=0;
    for(const ph of [.1,.2,.3,.37,.5]){
      const b=zupfen({string:nr,nextString:nr},ph,1);
      let m=0;
      for(let i=0;i<b.length;i+=3)m=Math.max(m,Math.hypot(b[i]-a[i],b[i+1]-a[i+1],b[i+2]-a[i+2]));
      weg=Math.max(weg,m);
      assert.ok(Math.abs(b[2]-a[2])<.2,`Saite ${nr}: Hand hüpft um ${b[2]-a[2]} cm`);
    }
    assert.ok(weg>(nr<4?1.6:1.2)&&weg<2.9,`Saite ${nr}: Weg der Kuppe ${weg.toFixed(2)} cm`);
  }
});

test('Akkordtrainer: beide Spielweisen stehen zur Wahl, Zupfhand nur nicht in der Zeitlupe',()=>{
  const html=readFileSync(new URL('../gitarrenstudio.html',ordner),'utf8');
  for(const v of ['zupfen','plektrum','schlag','pop','lupe'])assert.match(html,new RegExp(`<option value="${v}"`));
  const js=readFileSync(new URL('grifftrainer.js',ordner),'utf8');
  assert.match(js,/gRechte'\)\.hidden=!griffe\|\|art\.value==='lupe'/);
});
