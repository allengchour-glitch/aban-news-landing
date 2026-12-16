/* Abstand halten: Figuren, Begleiter, Autos und feste Dekoration durchdringen sich nicht.
   Prüft (1) Standbilder mit 4 Figuren, Familien und Autos, (2) fremde Geometrie im Standraum jedes Feldes
   und im Laufweg zwischen den Feldern, (3) die Münze über den Meilensteinen, (4) echte Züge mit vier
   Spielenden: kleinster Abstand in jedem Bild, (5) Wahrzeichen der Felder und neue Gesten. Standbilder nutzen die Test-Hilfen __lp.family/__lp.state;
   Teil 4 bedient nur die Knöpfe.  LP_BASE, LP_OUT, LP_CHROME, LP_TURNS */
const fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const base=process.env.LP_BASE||'http://localhost:8150',out=process.env.LP_OUT||'/tmp/lebenspfad-abstand';
const TOL=0.02,TURNS=+(process.env.LP_TURNS||10);
(async()=>{
  fs.mkdirSync(out,{recursive:true});
  const browser=await chromium.launch({executablePath:process.env.LP_CHROME||undefined,args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
  const res={checks:[],fails:[],errors:[]};
  const ok=(c,name,info)=>{(c?res.checks:res.fails).push(name+(info?' — '+info:''));if(!c)console.log('FEHLER',name,info||'');};
  async function start(n,motion){
    const ctx=await browser.newContext({viewport:{width:960,height:680}});
    await ctx.addInitScript((m)=>{localStorage.setItem('lp_tut_seen','1');localStorage.setItem('lp_opt',JSON.stringify({tempo:1.7,motion:m,music:false,sfx:false,graphics:'light'}));},motion);
    const p=await ctx.newPage();p.setDefaultTimeout(30000);p.on('pageerror',e=>res.errors.push(e.message));
    await p.goto(base+'/lebenspfad.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.__lp);
    await p.locator('#pselect button').nth(n-1).click();if(n===1)await p.locator('#botChk').uncheck();
    await p.locator('#startBtn').click();await p.waitForFunction(()=>__lp.state()&&__lp.world().pawns.length>0);await p.waitForTimeout(2500);
    return {ctx,p};
  }
  const clearance=p=>p.evaluate(()=>{const A=__lp.bodies(),B=A.filter(b=>!b.fest).concat(A.filter(b=>b.fest)),nb=A.filter(b=>!b.fest).length;let min=9,pair='';for(let i=0;i<nb;i++)for(let j=i+1;j<B.length;j++){const c=Math.hypot(B[i].x-B[j].x,B[i].z-B[j].z)-B[i].r-B[j].r;if(c<min){min=c;pair=B[i].id+'/'+B[j].id;}}return {n:nb,fest:B.length-nb,min:+min.toFixed(3),pair};});
  try{
    // ---------- 1) Standbilder ----------
    let {ctx,p}=await start(4,false);
    for(const tile of [0,5,17,143]){
      await p.evaluate(t=>{const g=__lp.state();g.players.forEach(pl=>pl.tile=t);for(let i=0;i<4;i++)__lp.family(i,0,0,0,0);},tile);
      await p.waitForTimeout(2200);let c=await clearance(p);ok(c.n===4&&c.min>=-TOL,'Feld '+tile+': vier Figuren ohne Überschneidung',JSON.stringify(c));
      const onDisc=await p.evaluate(t=>{const W=__lp.world(),f=W.fields[t],r=f.disc.geometry.parameters.radiusTop;return W.pawns.map(q=>+(Math.hypot(q.position.x-f.x,q.position.z-f.z)).toFixed(2)).every(d=>d<r);},tile);
      ok(onDisc,'Feld '+tile+': alle vier Figuren stehen mit den Füssen auf dem Deckel');
      await p.evaluate(()=>{__lp.family(0,1,2,1,0);__lp.family(1,1,1,1,0);__lp.family(2,1,2,0,0);__lp.family(3,0,0,1,0);});
      await p.waitForTimeout(3500);c=await clearance(p);ok(c.n===15&&c.min>=-TOL,'Feld '+tile+': vier Figuren mit Familie und Hund (15 Körper)',JSON.stringify(c));
      if(tile===5)await p.screenshot({path:path.join(out,'stand-familie.png')});
    }
    await p.evaluate(()=>{const g=__lp.state();g.players.forEach(pl=>pl.tile=23);for(let i=0;i<4;i++)__lp.family(i,1,1,1,1);});
    await p.waitForTimeout(3500);let c=await clearance(p);ok(c.n===4&&c.min>=-TOL,'vier Autos auf einem Feld',JSON.stringify(c));
    const carY=await p.evaluate(()=>{const W=__lp.world(),f=W.fields[23],top=f.disc.position.y+.13,r=f.disc.geometry.parameters.radiusTop+.08;return W.pawns.map(q=>({d:+Math.hypot(q.position.x-f.x,q.position.z-f.z).toFixed(2),y:+q.position.y.toFixed(2),top:+top.toFixed(2),r}));});
    ok(carY.every(a=>a.d<=a.r?Math.abs(a.y-a.top)<0.05:a.y<a.top+0.02),'Autos neben dem Deckel stehen nicht in der Luft',JSON.stringify(carY));
    await p.screenshot({path:path.join(out,'stand-autos.png')});
    // ---------- 3) Münze über den Meilensteinen ----------
    const coin=await p.evaluate(async()=>{const W=__lp.world(),g=__lp.state(),T=THREE,r=[];
      for(const c of W.coins.slice(0,3)){g.players.forEach(pl=>pl.tile=c.tile);for(let i=0;i<4;i++)__lp.family(i,0,0,0,0);await new Promise(s=>setTimeout(s,2600));
        let top=-9;W.pawns.forEach(q=>{q.updateMatrixWorld(true);q.traverseVisible(n=>{if(n.isMesh&&n.geometry){if(!n.geometry.boundingBox)n.geometry.computeBoundingBox();const b=n.geometry.boundingBox.clone().applyMatrix4(n.matrixWorld);top=Math.max(top,b.max.y);}});});
        r.push({tile:c.tile,coinBottom:+(c.m.position.y-0.6).toFixed(2),figureTop:+top.toFixed(2)});}return r;});
    ok(coin.length===3&&coin.every(a=>a.coinBottom>a.figureTop+0.1),'Münze schwebt über den Köpfen auf dem Meilenstein',JSON.stringify(coin));
    await ctx.close();
    // ---------- 2) fremde Geometrie im Standraum und im Laufweg ----------
    ({ctx,p}=await start(1,false));await p.waitForTimeout(3500);
    const geo=await p.evaluate(()=>{
      const W=__lp.world(),T=THREE,F=W.fields;W.scene.updateMatrixWorld(true);
      const zones=[];F.forEach((f,i)=>zones.push({k:'Feld '+i,x:f.x,z:f.z,r:1.0,y0:(f.disc?f.disc.position.y:0)+.13}));
      const lane=(a,b,name)=>{const d=Math.hypot(b.x-a.x,b.z-a.z);if(d>12)return;const n=Math.ceil(d/0.5);for(let s=1;s<n;s++){const t=s/n;zones.push({k:name,x:a.x+(b.x-a.x)*t,z:a.z+(b.z-a.z)*t,r:0.55,y0:Math.max((a.disc?a.disc.position.y:0),(b.disc?b.disc.position.y:0))+.13});}};
      const MAIN=144; // Hauptpfad 0..143, danach Nebenrouten mit eigenem nxt
      for(let i=0;i<F.length;i++){const f=F[i];
        if(f.nxt!==undefined){if(F[f.nxt])lane(f,F[f.nxt],'Weg '+i+'→'+f.nxt);}else if(i<MAIN-1)lane(f,F[i+1],'Weg '+i+'→'+(i+1));
        if(f.fork&&F[f.fork.b])lane(f,F[f.fork.b],'Weg '+i+'→'+f.fork.b);}
      const cell=3,grid=new Map();zones.forEach((zo,i)=>{const k=Math.floor(zo.x/cell)+','+Math.floor(zo.z/cell);(grid.get(k)||grid.set(k,[]).get(k)).push(i);});
      const skip=o=>{for(let q=o;q;q=q.parent){if(W.pawns.includes(q))return true;}return false;},discs=new Set(F.map(f=>f.disc));
      const hits={},v=new T.Vector3(),m=new T.Matrix4();let verts=0;
      function test(o,mat,label){const pos=o.geometry.attributes.position;if(!pos)return;
        for(let i=0;i<pos.count;i++){v.fromBufferAttribute(pos,i).applyMatrix4(mat);verts++;const gx=Math.floor(v.x/cell),gz=Math.floor(v.z/cell);
          for(let a=-1;a<=1;a++)for(let c=-1;c<=1;c++){const L=grid.get((gx+a)+','+(gz+c));if(!L)continue;
            for(const zi of L){const zo=zones[zi],dx=v.x-zo.x,dz=v.z-zo.z;if(dx*dx+dz*dz>zo.r*zo.r)continue;const h=v.y-zo.y0;if(h<0.35||h>2.6)continue;
              const key=zo.k+'|'+label;hits[key]=(hits[key]||0)+1;}}}}
      W.scene.traverse(o=>{if(!o.isMesh||!o.geometry||skip(o)||discs.has(o))return;for(let q=o;q;q=q.parent)if(!q.visible)return;
        let nm=o.name||'';for(let q=o.parent;q&&!nm;q=q.parent)nm=q.name||'';nm=(nm||o.geometry.type).replace(/:-?\d+,-?\d+$/,'');
        if(o.isInstancedMesh){for(let k=0;k<o.count;k++){o.getMatrixAt(k,m);m.premultiply(o.matrixWorld);test(o,m,nm);}}else test(o,o.matrixWorld,nm);});
      return {zones:zones.length,lanes:zones.filter(z=>z.k[0]==='W').length,verts,hits};});
    const hk=Object.keys(geo.hits);
    ok(geo.zones>300&&geo.verts>100000,'Geometrieprüfung hat gemessen',geo.zones+' Zonen ('+geo.lanes+' Wegpunkte), '+geo.verts+' Eckpunkte');
    ok(hk.length===0,'keine fremde Geometrie im Standraum der Felder und im Laufweg',hk.slice(0,12).map(k=>k+'×'+geo.hits[k]).join('; ')+(hk.length>12?' … '+hk.length:''));
    res.geometrie={zonen:geo.zones,wegpunkte:geo.lanes,eckpunkte:geo.verts,treffer:geo.hits};
    // ---------- 2b) Bodendetails: Abstandsregeln und keine Überschneidung mit anderen Dingen ----------
    const gd=await p.evaluate(()=>{
      const D=window._lpGroundDetail;if(!D)return null;const W=__lp.world(),T=THREE,F=W.fields;
      const seg=(px,pz,a,b)=>{const dx=b.x-a.x,dz=b.z-a.z;let t=((px-a.x)*dx+(pz-a.z)*dz)/(dx*dx+dz*dz||1);t=Math.max(0,Math.min(1,t));return Math.hypot(px-a.x-dx*t,pz-a.z-dz*t);};
      const lanes=[];for(let i=0;i<F.length;i++){const f=F[i];const add=j=>{if(F[j]&&Math.hypot(F[j].x-f.x,F[j].z-f.z)<12)lanes.push([f,F[j]]);};if(f.nxt!==undefined)add(f.nxt);else if(i<143)add(i+1);if(f.fork)add(f.fork.b);}
      let minField=9,minLane=9;D.placements.forEach(q=>{F.forEach(f=>{minField=Math.min(minField,Math.hypot(q.x-f.x,q.z-f.z));});lanes.forEach(l=>{minLane=Math.min(minLane,seg(q.x,q.z,l[0],l[1]));});});
      // niedriger Bewuchs: kleinster Abstand zu Feldmitte und Wegmitte
      let lowField=9,lowLane=9,n=0;const m=new T.Matrix4(),v=new T.Vector3();
      D.roots.forEach(r=>{if(!/tuft|head|pebble/.test(r.name))return;for(let k=0;k<r.count;k+=3){r.getMatrixAt(k,m);v.setFromMatrixPosition(m);n++;F.forEach(f=>{const d=Math.hypot(v.x-f.x,v.z-f.z);if(d<lowField)lowField=d;});}});
      // fremde Geometrie im Fussabdruck der grösseren Dinge
      W.scene.updateMatrixWorld(true);const own=o=>{for(let q=o;q;q=q.parent)if(/LPGroundDetail/.test(q.name||''))return true;return false;};
      const cell=4,grid=new Map();D.placements.forEach((q,i)=>{const k=Math.floor(q.x/cell)+','+Math.floor(q.z/cell);(grid.get(k)||grid.set(k,[]).get(k)).push(i);});
      const hit={};let verts=0;
      function test(o,mat,label){const pos=o.geometry.attributes.position;if(!pos)return;for(let i=0;i<pos.count;i++){v.fromBufferAttribute(pos,i).applyMatrix4(mat);verts++;const gx=Math.floor(v.x/cell),gz=Math.floor(v.z/cell);
        for(let a=-1;a<=1;a++)for(let c=-1;c<=1;c++){const L=grid.get((gx+a)+','+(gz+c));if(!L)continue;for(const qi of L){const q=D.placements[qi];const dx=v.x-q.x,dz=v.z-q.z;if(dx*dx+dz*dz>q.r*q.r)continue;
          if(q.y0===undefined){q.y0=0;}const h=v.y;if(h<q.gy+0.12||h>q.gy+1.4)continue;hit[qi+'|'+label]=(hit[qi+'|'+label]||0)+1;}}}}
      D.placements.forEach(q=>{q.gy=W.ground(q.x,q.z);});
      W.scene.traverse(o=>{if(!o.isMesh||!o.geometry||own(o)||W.pawns.some(pw=>{for(let q=o;q;q=q.parent)if(q===pw)return true;return false;}))return;for(let q=o;q;q=q.parent)if(!q.visible)return;
        let nm=o.name||'';for(let q=o.parent;q&&!nm;q=q.parent)nm=q.name||'';nm=(nm||o.geometry.type).replace(/:-?\d+,-?\d+$/,'');if(/terrain|Terrain/.test(nm))return;
        const big=o.geometry.boundingSphere&&o.geometry.boundingSphere.radius>60&&!o.isInstancedMesh;if(big&&/Plane|lp-terrain/.test(nm+o.geometry.type))return;
        if(o.isInstancedMesh){for(let k=0;k<o.count;k++){o.getMatrixAt(k,m);m.premultiply(o.matrixWorld);test(o,m,nm);}}else test(o,o.matrixWorld,nm);});
      return {stats:D.stats,rules:D.rules,minField:+minField.toFixed(2),minLane:+minLane.toFixed(2),lowField:+lowField.toFixed(2),lowN:n,hit,verts};});
    if(gd){
      ok(gd.stats.instances>1500&&gd.stats.props>40,'Bodendetails vorhanden',JSON.stringify(gd.stats.types)+' · '+gd.stats.props+' grössere Dinge');
      ok(gd.minField>=gd.rules.prop.field-0.7&&gd.minLane>=gd.rules.prop.lane-0.01,'grössere Dinge halten Abstand zu Feldern und Wegen','Feld '+gd.minField+' · Weg '+gd.minLane);
      ok(gd.lowField>=gd.rules.tuft.field-0.9,'niedriger Bewuchs bleibt ausserhalb der Feldringe','kleinster Abstand zur Feldmitte '+gd.lowField+' ('+gd.lowN+' Stichproben)');
      const hk2=Object.keys(gd.hit);ok(hk2.length===0,'grössere Bodendinge stehen nicht in anderer Geometrie',hk2.slice(0,10).map(k=>k+'×'+gd.hit[k]).join('; ')+(hk2.length>10?' … '+hk2.length:''));
      res.bodendetails={stats:gd.stats,minField:gd.minField,minLane:gd.minLane,treffer:gd.hit};
    }else ok(false,'Bodendetails vorhanden','window._lpGroundDetail fehlt');
    // ---------- 2c) Wahrzeichen der Felder: neben dem Weg, nicht in anderer Geometrie ----------
    const fd=await p.evaluate(()=>{
      const D=window._lpFieldDetail;if(!D)return null;const W=__lp.world(),T=THREE,F=W.fields;
      const seg=(px,pz,a,b)=>{const dx=b.x-a.x,dz=b.z-a.z;let t=((px-a.x)*dx+(pz-a.z)*dz)/(dx*dx+dz*dz||1);t=Math.max(0,Math.min(1,t));return Math.hypot(px-a.x-dx*t,pz-a.z-dz*t);};
      const lanes=[];for(let i=0;i<F.length;i++){const f=F[i];const add=j=>{if(F[j]&&Math.hypot(F[j].x-f.x,F[j].z-f.z)<12)lanes.push([f,F[j]]);};if(f.nxt!==undefined)add(f.nxt);else if(i<143)add(i+1);if(f.fork)add(f.fork.b);}
      let minLane=9,minDisc=9,minOwn=9,minPair=9;const P=D.placements;
      P.forEach((q,a)=>{lanes.forEach(l=>{minLane=Math.min(minLane,seg(q.x,q.z,l[0],l[1])-q.r);});
        F.forEach((f,i)=>{const rr=f.disc.geometry.parameters.radiusTop,d=Math.hypot(q.x-f.x,q.z-f.z)-q.r-rr;if(d<minDisc)minDisc=d;if(i===q.field)minOwn=Math.min(minOwn,Math.hypot(q.x-f.x,q.z-f.z));});
        for(let b=a+1;b<P.length;b++)minPair=Math.min(minPair,Math.hypot(q.x-P[b].x,q.z-P[b].z)-q.r-P[b].r);});
      W.scene.updateMatrixWorld(true);const own=o=>{for(let q=o;q;q=q.parent)if(/LPFieldDetail/.test(q.name||''))return true;return false;};
      const cell=4,grid=new Map();P.forEach((q,i)=>{const k=Math.floor(q.x/cell)+','+Math.floor(q.z/cell);(grid.get(k)||grid.set(k,[]).get(k)).push(i);});
      const hit={},v=new T.Vector3(),m=new T.Matrix4();let verts=0;
      function test(o,mat,label){const pos=o.geometry.attributes.position;if(!pos)return;for(let i=0;i<pos.count;i++){v.fromBufferAttribute(pos,i).applyMatrix4(mat);verts++;const gx=Math.floor(v.x/cell),gz=Math.floor(v.z/cell);
        for(let a=-1;a<=1;a++)for(let c=-1;c<=1;c++){const L=grid.get((gx+a)+','+(gz+c));if(!L)continue;for(const qi of L){const q=P[qi],dx=v.x-q.x,dz=v.z-q.z;if(dx*dx+dz*dz>q.r*q.r)continue;
          if(v.y<q.y+0.14||v.y>q.y+q.h)continue;hit['Feld '+q.field+' ('+q.type+')|'+label]=(hit['Feld '+q.field+' ('+q.type+')|'+label]||0)+1;}}}}
      W.scene.traverse(o=>{if(!o.isMesh||!o.geometry||own(o)||W.pawns.some(pw=>{for(let q=o;q;q=q.parent)if(q===pw)return true;return false;}))return;for(let q=o;q;q=q.parent)if(!q.visible)return;
        let nm=o.name||'';for(let q=o.parent;q&&!nm;q=q.parent)nm=q.name||'';nm=(nm||o.geometry.type).replace(/:-?\d+,-?\d+$/,'');if(/terrain|Terrain/.test(nm))return;
        const big=o.geometry.boundingSphere&&o.geometry.boundingSphere.radius>60&&!o.isInstancedMesh;if(big&&/Plane|lp-terrain/.test(nm+o.geometry.type))return;
        if(o.isInstancedMesh){for(let k=0;k<o.count;k++){o.getMatrixAt(k,m);m.premultiply(o.matrixWorld);test(o,m,nm);}}else test(o,o.matrixWorld,nm);});
      const types={};P.forEach(q=>{types[q.type]=(types[q.type]||0)+1;});
      return {stats:D.stats,laneClear:D.laneClear,n:P.length,types,minLane:+minLane.toFixed(2),minDisc:+minDisc.toFixed(2),minOwn:+minOwn.toFixed(2),minPair:+minPair.toFixed(2),hit,verts};});
    if(fd){
      ok(fd.n>=120&&Object.keys(fd.types).length>=10&&fd.stats.stones>3000,'Felddetails vorhanden',fd.n+' Wahrzeichen in '+Object.keys(fd.types).length+' Arten, '+fd.stats.stones+' Pflastersteine');
      ok(fd.minLane>=1.4,'Wahrzeichen lassen den Laufweg frei (auch für Autos)','kleinster Abstand Rand zu Wegmitte '+fd.minLane);
      ok(fd.minDisc>=0.1&&fd.minPair>=0,'Wahrzeichen stehen neben den Deckeln und nicht ineinander','Deckelrand '+fd.minDisc+' · untereinander '+fd.minPair);
      const hk3=Object.keys(fd.hit);ok(hk3.length===0,'Wahrzeichen stehen nicht in anderer Geometrie',hk3.slice(0,10).map(k=>k+'×'+fd.hit[k]).join('; ')+(hk3.length>10?' … '+hk3.length:''));
      res.felddetails={stats:fd.stats,arten:fd.types,minLane:fd.minLane,minDisc:fd.minDisc,minPair:fd.minPair,treffer:fd.hit};
    }else ok(false,'Felddetails vorhanden','window._lpFieldDetail fehlt');
    await ctx.close();
    // ---------- 5) Gesten: jede neue Geste startet, bewegt die Figur und stellt alles zurück ----------
    ({ctx,p}=await start(1,true));await p.evaluate(()=>__lp.chapter(3));await p.waitForTimeout(1500);
    const ruhe=await p.evaluate(()=>__lp.face(0)),gest={};
    for(const k of ['denken','staunen','stolz','pirouette','klatschen','seufzen','faust','strecken','uhr','umschauen','huepfer']){
      await p.waitForFunction(()=>!__lp.face(0).emote,null,{timeout:9000}).catch(()=>{});
      const st=await p.evaluate(k=>__lp.emote(0,k,0.5),k);await p.waitForTimeout(350);const mid=await p.evaluate(()=>__lp.face(0));
      await p.evaluate(()=>{const u=__lp.world().pawns[0].userData;if(u.emote)u.emote.hold=undefined,u.emote.t=9;});await p.waitForTimeout(450);const end=await p.evaluate(()=>__lp.face(0));
      const moved=Math.abs(mid.armL)+Math.abs(mid.armR)+Math.abs(mid.eyeMood-1)+Math.abs(mid.headNod)+Math.abs(mid.y-mid.stand)>0.05;
      const back=!end.emote&&end.eyeMood===1&&Math.abs(end.armL)<0.01&&Math.abs(end.armR)<0.01&&Math.abs(end.rotX)<0.01&&Math.abs(end.rotZ)<0.01&&Math.abs(end.y-end.stand)<0.02;
      gest[k]={start:st===k,moved,back};}
    const gk=Object.keys(gest).filter(k=>!(gest[k].start&&gest[k].moved&&gest[k].back));
    ok(gk.length===0,'elf neue Gesten starten, bewegen die Figur und stellen sie zurück',gk.map(k=>k+':'+JSON.stringify(gest[k])).join(' '));
    const fxn=await p.evaluate(async()=>{const a=__lp.statFx(0,'+3 💰'),b=__lp.aura(0);await new Promise(s=>setTimeout(s,3500));return {plus:a,aura:b-a,rest:__lp.particles()};});
    ok(fxn.plus>=8&&fxn.aura>=20&&fxn.rest===0,'Werte-Wirbel und Funkenspirale entstehen und räumen sich wieder auf',JSON.stringify(fxn));
    res.gesten=gest;
    await ctx.close();
    // ---------- 4) echte Züge mit vier Spielenden ----------
    ({ctx,p}=await start(4,true));
    await p.evaluate(()=>{__lp.family(0,1,1,1,0);__lp.family(2,1,2,0,0);
      window.__abst={min:9,pair:'',n:0,moving:0,worst:[]};(function loop(){const B=__lp.bodies(),g=__lp.state();if(g&&B.length){window.__abst.n++;if(g.phase==='moving')window.__abst.moving++;
        for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){if(B[i].fest&&B[j].fest)continue;const c=Math.hypot(B[i].x-B[j].x,B[i].z-B[j].z)-B[i].r-B[j].r;if(c<window.__abst.min){window.__abst.min=c;window.__abst.pair=B[i].id+'/'+B[j].id+' '+g.phase;}}}requestAnimationFrame(loop);})();});
    let turns=0,lastKey='',lastWheel='',lastCard='';const dl=Date.now()+420000;let shot=false;
    while(Date.now()<dl&&turns<TURNS){
      const s=await p.evaluate(()=>{const g=__lp.state(),roll=document.getElementById('rollBtn'),rad=document.getElementById('rad');return {phase:g.phase,round:g.round,turn:g.turn,roll:!roll.disabled&&!roll.classList.contains('hide'),rad:!!rad&&getComputedStyle(rad).display!=='none',card:document.getElementById('card').classList.contains('on'),seq:window._cardSeq,title:document.getElementById('cTitle').textContent,end:!document.getElementById('endO').classList.contains('hide'),tiles:g.players.map(x=>x.tile)};});
      if(s.end)break;const key=s.round+':'+s.turn;
      if(s.card){const k=s.seq+':'+s.title;if(k!==lastCard){lastCard=k;await p.locator('#cOpts button').first().click().catch(()=>{});}}
      else if(s.phase==='idle'&&s.roll&&key!==lastKey){lastKey=key;turns++;await p.locator('#rollBtn').click().catch(()=>{});}
      else if(s.rad&&s.phase==='rolling'&&key!==lastWheel){const hit=await p.locator('#rad').evaluate(el=>{const r=el.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;return el.contains(document.elementFromPoint(x,y))?{x,y}:null;});if(hit){lastWheel=key;await p.mouse.click(hit.x,hit.y);}}
      else if(s.phase==='moving'&&!shot&&turns>=3){shot=true;await p.screenshot({path:path.join(out,'zug.png')}).catch(()=>{});}
      const mp=p.locator('#meetPick:not(.hide) button').first();if(await mp.count())await mp.click().catch(()=>{});
      await p.waitForTimeout(160);
    }
    const a=await p.evaluate(()=>window.__abst);res.zuege={turns,bilder:a.n,davonImLauf:a.moving,kleinsterAbstand:+a.min.toFixed(3),paar:a.pair};
    ok(turns>=Math.min(TURNS,8)&&a.moving>40,'echte Züge gemessen',JSON.stringify(res.zuege));
    ok(a.min>=-0.06,'in keinem Bild überschneiden sich Körper (Toleranz 6 cm im Lauf)',JSON.stringify(res.zuege));
    await ctx.close();
    ok(res.errors.length===0,'keine Browserfehler',res.errors.slice(0,3).join(' | '));
  }catch(e){res.failure=e.stack;}
  finally{fs.writeFileSync(path.join(out,'ergebnis.json'),JSON.stringify(res,null,1));
    console.log(JSON.stringify({ok:res.checks.length,fehler:res.fails,failure:res.failure&&res.failure.split('\n').slice(0,3).join(' '),zuege:res.zuege}));
    process.exitCode=(res.fails.length||res.failure)?1:0;await browser.close();}
})();
