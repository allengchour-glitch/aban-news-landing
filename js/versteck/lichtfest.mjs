import {orte} from "./stadt.mjs?v=f9b10c4c9d5f";

// Die Spielleitung wählt die Strecke. Alle Geräte erhalten nur den aktuellen Stand.
export const ziele=orte.map(([x,z,name])=>[Math.sign(x)*1.72,z,name]).concat([[0,-8,"Stadttor"]]);
export function starten(zufall=Math.random){
  const weg=[0,1,2,3,4,5];
  for(let i=5;i>0;i--){
    const j=Math.floor(zufall()*(i+1));
    [weg[i],weg[j]]=[weg[j],weg[i]];
  }
  if(weg[0]===2||weg[0]===3)weg.reverse();
  if(weg[0]===2||weg[0]===3)[weg[0],weg[1]]=[weg[1],weg[0]];
  return {weg:[...weg,6],nr:0,zeit:0,zuletzt:"",beitrag:[],id:Date.now()};
}
export function sammeln(q,spieler,dt){
  if(!q||q.nr>=q.weg.length)return;
  q.zeit+=Math.min(1000,Math.max(0,dt));
  const da=spieler.filter(p=>p.dabei);
  const [x,z]=ziele[q.weg[q.nr]];
  const p=da.find(p=>(da.length===1||p.id!==q.zuletzt)&&Math.hypot(p.x-x,p.z-z)<.96);
  if(!p)return;
  q.nr++;
  q.zuletzt=p.id;
  if(!q.beitrag.includes(p.id))q.beitrag.push(p.id);
}
export function licht(zeit,modus){
  if(modus==="Tag")return 0;
  if(modus==="Nacht")return 1;
  const t=(zeit%240)/240;
  return Math.min(1,Math.max(0,(Math.abs(t-.5)-.15)*5));
}

// Wenige Zeichenaufrufe auch auf dem Handy. Die Laternen brauchen keine einzelnen Lichtquellen.
export function kulisse(T,sz,sonne,saum,himmel){
  const g=new T.Group(),obj=new T.Object3D(),farbe=new T.Color();
  sz.add(g);
  const material=new T.MeshStandardMaterial({roughness:.72});
  const leuchten=new T.MeshBasicMaterial({fog:false});
  const box=new T.BoxGeometry(),kugel=new T.SphereGeometry(.5,10,7);
  const teile=[];
  function satz(geo,mat,n){
    const m=new T.InstancedMesh(geo,mat,n);
    m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(n*3),3);m.frustumCulled=false;m.count=0;g.add(m);teile.push(m);return m;
  }
  const eck=satz(box,material,160),rund=satz(kugel,material,100),lampe=satz(kugel,leuchten,90),fenster=satz(box,leuchten,170);
  function teil(m,c,x,y,z,w,h,d,rz=0,ry=0,rx=0){
    obj.position.set(x,y,z);obj.scale.set(w,h,d);obj.rotation.set(rx,ry,rz);
    obj.updateMatrix();m.setMatrixAt(m.count,obj.matrix);m.setColorAt(m.count++,farbe.set(c));
  }
  function fertig(m){
    m.instanceMatrix.needsUpdate=true;
    if(m.instanceColor)m.instanceColor.needsUpdate=true;
  }
  // Drei Uferseiten außerhalb der begehbaren Fläche, in einem statischen Modell.
  const kai=satz(box,material,640);
  teil(kai,0x147698,0,-1.27,0,96,.6,96);
  for(const seite of [-1,0,1]){
    const steg=(c,x,y,z,w,h,d)=>seite
      ?teil(kai,c,z*seite,y,x,d,h,w):teil(kai,c,x,y,z,w,h,d);
    steg(0x249eb4,0,-.99,13.55,23.2,.11,4);
    steg(0x42bfc2,0,-.93,12.22,23.2,.05,1.28);
    steg(0x513f42,0,-.42,12,23.18,.24,.96);
    for(let i=-22;i<=22;i++){
      steg(i%3?0xd89960:0xe8b571,i*.51,-.21,12.01,.486,.18,1.01);
      if(i%4)continue;
      steg(0x564147,i*.51,-.42,12.47,.18,1.68,.18);
      steg(0xffcf89,i*.51,.43,12.47,.22,.08,.22);
    }
    steg(0x895744,0,.23,12.47,20.45,.09,.09);
    for(const x of [-7.8,0,7.8]){
      for(let i=0;i<9;i++)steg(i%2?0xc68a59:0xe4a56b,x,-.21,12.66+.26*i,1.42,.17,.24);
      for(const d of [-.61,.61])steg(0x573b34,x+d,-.53,14.71,.16,1.41,.16);
    }
    for(let i=0;i<48;i++){
      const z=12.8+(i*3.47)%10;
      steg(i%4?0x72cbd7:0xd4fff7,(i*7.15)%28-14,z<15.55?-.91:-.95,z,.2+(i%5)*.15,.018,.059);
    }
  }
  fertig(kai);
  const boote=satz(box,material,90);
  function hafen(zeit){
    boote.count=0;
    for(let i=0;i<5;i++){
      const x=[-9.95,-5,-2.1,3.15,9.95][i]+.18*Math.sin(.53*zeit+i),z=i%2?15.95:13.87;
      const y=-.62+.08*Math.sin(zeit*1.9+i*3);
      const farbe=[0xff7551,0x53dfaa,0xffbc42,0x7fc2fc,0xef6780][i];
      teil(boote,farbe,x,y,z,2.26,.48,1.02);
      teil(boote,0xfff7d7,x,y+.23,z,2.32,.14,1.07);
      teil(boote,0x263e5a,x,y+.31,z,1.91,.05,.86);
      teil(boote,0xffeac5,x-.17,y+.56,z,1.08,.54,.79);
      teil(boote,0x214669,x-.17,y+.6,z,1.12,.28,.82);
      teil(boote,farbe,x-.17,y+.88,z,1.22,.16,.89);
      teil(boote,0x4c3c3b,x-.36,y+1.26,z,.05,.72,.05);
      teil(boote,0xffcf59,x-.12,y+1.5,z,.46,.23,.04);
    }
    for(let i=0;i<34;i++){
      const u=zeit*.86+i*1.47;
      teil(boote,0xb6f4ef,(i*7.25)%26-13+.24*Math.sin(u),-.887,13+i%3+.15*Math.cos(u),.43+.3*Math.cos(u),.01,.046);
    }
    fertig(boote);
  }
  const cv=document.createElement("canvas");cv.width=cv.height=64;
  const ctx=cv.getContext("2d"),grad=ctx.createRadialGradient(32,32,0,32,32,32);
  grad.addColorStop(0,"#ffffff");grad.addColorStop(.36,"#ffffff60");grad.addColorStop(1,"#ffffff00");
  ctx.fillStyle=grad;ctx.fillRect(0,0,64,64);
  const map=new T.CanvasTexture(cv);
  const schein=new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,blending:T.AdditiveBlending});
  const ebene=new T.PlaneGeometry(),kegel=satz(ebene,schein,60);
  for(const seite of [-1,0,1])for(const ort of [-7.8,0,7.8]){
    const x=seite?14.71*seite:ort+.61,z=seite?ort+.61:14.71;
    teil(lampe,0xffdb81,x,.25,z,.18,.23,.18);
    teil(kegel,0xffb34f,x,.29,z,1.45,1.45,1,0,0,-.74);
  }
  for(const x of [-2,2])for(const z of [-8,-2,2,8]){
    teil(lampe,0xffefb0,x,2.29,z,.47,.56,.47);
    teil(kegel,0xffcc77,x,2.3,z+.13,1.8,1.8,1,0,0,-.65);
    teil(kegel,0xffb45b,x,.039,z,3.5,3.5,1,0,0,-Math.PI/2);
  }
  for(const z of [-8.7,-4])for(let i=-6;i<=6;i++){
    const c=[0xffdf79,0xff7784,0x64fff3][(i+6)%3];
    teil(lampe,c,i*.53,2.45+.021*i*i,z,.165,.2,.165);
    teil(kegel,c,i*.53,2.45+.021*i*i,z,.68,.68,1,0,0,-.68);
  }
  for(const [x,z,,c] of orte){
    for(let i=-1;i<=1;i++){
      teil(fenster,i===0?0xffe19e:0xffb976,x+i*.87,1.03,z+1.49,.58,.59,.022);
      teil(fenster,0xffcf89,x-Math.sign(x)*1.506,1.04,z+i*.86,.018,.58,.49);
    }
    teil(fenster,c,x,1.63,z+1.52,2.92,.07,.06);
    teil(kegel,c,x-Math.sign(x)*1.83,.05,z,2.4,2.4,1,0,0,-Math.PI/2);
  }
  for(let i=-5;i<=5;i++)for(let j=1;j<1.8+((i+6)*7%5)*.61;j++)for(let k=-1;k<=1;k++)
    teil(fenster,(i+j+k)%3?0xffd38a:0x63e2ff,i*2.55+k*.65,j,-11.53,.45,.23,.04);
  for(const m of [lampe,kegel,fenster])fertig(m);
  const gold=new T.MeshBasicMaterial({color:0xffd34a});
  const stern=new T.Shape();
  for(let i=0;i<10;i++){
    const a=i*Math.PI/5,r=i%2?.23:.48;
    stern[i?"lineTo":"moveTo"](Math.sin(a)*r,Math.cos(a)*r);
  }
  stern.closePath();
  const form=new T.ExtrudeGeometry(stern,{depth:.1,bevelThickness:.035,bevelSize:.025,bevelSegments:1});
  const funke=new T.Mesh(form,gold),ringGeo=new T.TorusGeometry(.7,.05,6,32);
  const ring=new T.Mesh(ringGeo,gold);ring.rotation.x=-Math.PI/2;g.add(funke,ring);
  const dunkel=new T.Color(0x242855),abend=new T.Color(0xff976f),tag=new T.Color(0x8edfff);
  const kalt=new T.Color(0x958cff),warm=new T.Color(0xffcf92);
  const himmelsbild=document.createElement("canvas");
  himmelsbild.width=768;himmelsbild.height=768;
  const pinsel=himmelsbild.getContext("2d"),panorama=new T.CanvasTexture(himmelsbild);
  const regen=satz(box,leuchten,200),rad=satz(box,leuchten,170),wolken=satz(kugel,material,80);
  let farbstufe=-1;
  function wetter(n,zeit,nass,schnee){
    const quer=innerWidth>innerHeight;
    const stufe=Math.round(n*32)+Number(nass)*40+Number(quer)*80+Number(schnee)*160;
    if(farbstufe!==stufe){
      farbstufe=stufe;
      const c=pinsel,verlauf=c.createLinearGradient(0,0,0,440);
      const mischen=(a,b,d)=>"#"+new T.Color(a).lerp(new T.Color(b),Math.min(1,n*2)).lerp(new T.Color(d),Math.max(0,n*2-1)).getHexString();
      verlauf.addColorStop(0,mischen(0x399bee,0x706ade,0x0c143a));
      verlauf.addColorStop(.35,mischen(0x8edfff,0xff976f,0x242855));
      verlauf.addColorStop(1,mischen(0x8edfff,0xff976f,0x242855));
      c.fillStyle=verlauf;c.fillRect(0,0,768,768);
      if(n>.53)for(let i=0;i<134;i++){
        c.fillStyle="rgba(255,250,204,"+(n-.52)*2+")";
        c.beginPath();c.arc(i*323%768,i*i*119%401,1+i%3*.7,0,7);c.fill();
      }
      c.fillStyle=n>.73?"#fcfaff":"#fff4b2";
      c.shadowColor="#ffe08d";c.shadowBlur=48;
      c.beginPath();c.ellipse(585,94+Math.sin(n*Math.PI)*24,quer?17:45,quer?35:23,0,0,7);c.fill();
      c.shadowBlur=0;
      if(schnee){c.fillStyle="#cff0ff55";c.fillRect(0,0,768,768)}
      if(nass){c.fillStyle="#35476c80";c.fillRect(0,0,768,768)}
      panorama.needsUpdate=true;
    }
    sz.background=panorama;
    regen.count=rad.count=wolken.count=0;
    if(schnee)for(let i=0;i<200;i++){
      const x=i*3.717%22-11+Math.sin(zeit*.81+i)*.46;
      const y=9-(zeit*(.74+i%7*.09)+i*1.13)%9;
      const d=.05+.018*(i%4);
      teil(regen,0xf2faff,x,y,i*4.547%22-11,d,d,d,zeit+i);
    }
    else if(nass)for(let i=0;i<200;i++)
      teil(regen,0x95c4f4,i*3.717%22-11,9-(zeit*6+i*1.13)%9,i*4.547%22-11,.013,.22,.013,-.12);
    for(let i=0;i<8;i++){
      const x=(i*13.9+zeit*.32)%46-23,y=7.5+i%3*1.45;
      for(let j=-2;j<=2;j++)teil(wolken,0xfff2e2,x+j*1.14,y-.28*Math.abs(j),-17,2.87,1.58-Math.abs(j)*.37,1.92);
    }
    // Riesenrad hinter der Hochbahn. Alle Gondeln hängen senkrecht.
    const x=-4.6,y=7,z=-14;
    for(const i of [-1,1])teil(rad,0x263b66,x+i*1.3,3.6,z,.31,7.56,.26,i*.36);
    for(let i=0;i<48;i++){
      const a=zeit*.13+i*Math.PI/24,u=Math.cos(a),v=Math.sin(a);
      teil(rad,i%2?0xffc150:0xff7c86,x+3.34*u,y+3.34*v,z,.49,.1,.11,a+Math.PI/2);
      if(i%4)continue;
      teil(rad,0xffdf99,x+1.67*u,y+1.67*v,z,3.34,.056,.08,a);
      teil(rad,0x283966,x+3.34*u,y+3.34*v-.28,z+.22,.64,.63,.58);
      teil(rad,[0xef4f79,0x39c9ce,0xffad2d][i%3],x+3.34*u,y+3.34*v-.48,z+.29,.74,.32,.61);
      teil(rad,0xffeda1,x+3.34*u,y+3.34*v-.15,z+.54,.46,.24,.035);
    }
    teil(rad,0xffecae,x,y,z+.21,.64,.64,.4,zeit*.26);
    for(let i=0;i<4;i++){
      const x=(zeit*1.45+i*1.1)%32-16,y=6+Math.cos(i*2.7)+Math.sin(zeit+i)*.33;
      for(const d of [-1,1])teil(rad,0xfff6da,x+d*.22,y,-12+i*.67,.52,.061,.12,d*Math.sin(zeit*5+i)*.6);
    }
    for(const m of [rad,wolken,regen])fertig(m);
  }
  let letztes=-1;
  function zeichne(s,t,ruhig){
    const nacht=licht(s.stadtzeit??65,s.licht);
    sonne.intensity=.47-.23*nacht;
    sonne.color.copy(warm).lerp(kalt,nacht);
    saum.intensity=.24+.12*nacht;
    himmel.intensity=.60-.16*nacht;
    himmel.color.set(0xfff6ff).lerp(kalt,nacht*.72);
    farbe.copy(tag).lerp(abend,Math.min(1,nacht*2)).lerp(dunkel,Math.max(0,nacht*2-1));
    sz.fog.color.copy(farbe);
    schein.opacity=.12+.76*nacht;
    leuchten.color.setScalar(.89+nacht*.11);
    fenster.visible=nacht>.37;
    const q=s.lauf,ziel=ziele[q?.weg?.[q.nr]];
    ring.visible=funke.visible=!!ziel;
    if(ziel){
      const [x,z]=ziel;
      funke.position.set(x,1.26+(ruhig?0:.14*Math.sin(4*t)),z);
      funke.rotation.set(-.55,ruhig?0:Math.sin(2*t)*.65,0);
      ring.position.set(x,.1,z);
      ring.scale.setScalar(ruhig?1:1+.12*Math.sin(5*t));
    }
    if(t-letztes<1/(ruhig?8:30))return;
    letztes=t;eck.count=rund.count=0;
    const zeit=ruhig?3:t;
    wetter(nacht,zeit,!!s.regen&&!ruhig,!!s.schnee&&!ruhig);
    hafen(zeit);
    // Die Hochbahn bleibt oberhalb der Fußgängerzone.
    for(const z of [-9.8,-9.14])teil(eck,0x375978,0,3.99,z,26,.12,.14);
    for(const x of [-9,-4,4,9])teil(eck,0x426a83,x,2,-9.48,.31,4,.46);
    const pos=(zeit*2.8%36)-18;
    for(let i=0;i<2;i++){
      const x=pos-3*i;
      teil(eck,0xff6154,x,4.54,-9.48,2.88,.95,1.03);
      teil(eck,0xffe6cd,x,4.98,-9.48,2.93,.18,1.06);
      teil(eck,0x182e57,x,4.61,-8.951,2.86,.48,.04);
      for(let j=-1;j<=1;j++)teil(eck,0x97edf4,x+j*.86,4.63,-8.92,.7,.32,.04);
      for(const j of [-1,1])teil(rund,0x24233c,x+j*.95,4.11,-9.48,.38,.38,.98);
    }
    // Spaziergänger bleiben auf den äußeren Wegen.
    for(let i=0;i<6;i++){
      const u=(zeit*.95+6*i)%36,z=9-Math.abs(18-u),x=(i%2?-1:1)*6.45;
      const d=u<18?1:-1,a=Math.sin(u*6),c=orte[i][3];
      teil(eck,c,x,.61,z,.41,.48,.36);
      teil(rund,0xffbe89,x,.99,z,.51,.51,.51);
      teil(rund,0x533547,x,1.15,z,.56,.32,.55);
      for(const j of [-1,1]){
        teil(eck,0x2e364e,x+j*.105,.23,z+j*a*.09,.15,.41,.15,0,0,j*a*.44);
        teil(eck,c,x+j*.26,.63,z-j*a*.1,.11,.37,.14,0,0,-j*a*.55);
        teil(rund,0x283449,x+j*.1,.98,z+d*.223,.05,.07,.05);
      }
    }
    for(const p of s.spieler)if(p.dabei&&p.pose?.i===1){
      const u=Math.min(1,1.6-p.pose.rest),v=Math.max(0,.6-p.pose.rest);
      const x=p.x+(4-p.x+p.pose.fehler)*u,z=p.z+(7.46-p.z)*u+v;
      const y=1.4+.6*u+4.8*u*(1-u)-4.9*v*v;
      teil(rund,0xff8128,x,y,z,.42,.42,.42);
      teil(rund,0x552e20,x,y,z,.435,.039,.435,zeit*5);
    }
    for(const p of s.spieler)if(p.dabei&&p.laterne){
      const x=p.x+.58,y=1.36+.08*Math.sin(3*zeit),z=p.z+.14;
      teil(rund,0xffc545,x,y,z,.34,.42,.34);
      teil(eck,0x833531,x,y+.2,z,.2,.07,.2);
      teil(eck,0xd94c35,x,y-.26,z,.04,.2,.04);
    }
    for(const m of [eck,rund])fertig(m);
  }
  function entfernen(){
    sz.remove(g);
    sz.background=new T.Color(0x8edfff);panorama.dispose();
    for(const m of teile)m.dispose();
    for(const r of [material,leuchten,box,kugel,map,schein,ebene,gold,form,ringGeo])r.dispose();
    saum.intensity=.26;himmel.intensity=.62;himmel.color.set(0xfff6ff);
  }
  return {zeichnen:zeichne,entfernen};
}
