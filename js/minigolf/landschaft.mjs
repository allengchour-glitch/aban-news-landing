import {hoehe} from './physik.mjs?v=9fabcab20f1f';
import {farben,formen,plaene} from './landschaft-daten.mjs?v=1';
const modelle=Object.values(formen),kurse=new Map(plaene.map(([name,...rest])=>[name,rest]));
const tau=2*Math.PI;
const rasen=[
 ['#26734a','#72ae51'],['#126b67','#64b680'],['#087f56','#80be4f'],['#287983','#91cda1'],
 ['#306c49','#83b646'],['#1b3359','#3b8194'],['#5d3635','#ad7544'],['#2c2a61','#5b6ba6']
];

// Die Bauteile bleiben im Download verknüpft. Pro Bahn entsteht ein einziges Netz.
export function landschaft(T,schnitt){
 const stoff=new T.MeshLambertMaterial({vertexColors:true,flatShading:true});
 // In der Nahansicht immer das ganze Modell ausblenden, nie einzelne Flächen.
 stoff.onBeforeCompile=shader=>{
  shader.uniforms.freieSicht=schnitt;
  shader.vertexShader='attribute vec3 anker; uniform float freieSicht;\n'+shader.vertexShader.replace('#include <project_vertex>',`
   #include <project_vertex>
   if(freieSicht>0. && anker.y>.38 && -(modelViewMatrix*vec4(anker,1.)).z<freieSicht)
    gl_Position=vec4(2.,2.,2.,1.);`);
 };
 const leinwand=document.createElement('canvas');leinwand.width=512;leinwand.height=1024;
 const g=leinwand.getContext('2d'),map=new T.CanvasTexture(leinwand);
 map.anisotropy=2;
 const korn=document.createElement('canvas');korn.width=korn.height=256;
 const pinsel=korn.getContext('2d');
 let seed=42;
 const los=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 for(let j=0;j<24000;j++){
  pinsel.fillStyle=j%2?'#b0f67319':'#0830341b';
  pinsel.fillRect(los()*256,los()*256,1,1+los()*2);
 }
 const muster=g.createPattern(korn,'repeat');
 function bauen(b,brett,eigen,aufbau){
  const [thema,daten]=b.welt>=5?bergplan(b):kurse.get(b.name);
  const palette=farben[thema].map(f=>new T.Color('#'+f));
  const plan=new DataView(Uint8Array.from(atob(daten),c=>c.charCodeAt(0)).buffer);
  // Beide Türme liegen am Pufferende und blenden zusammen mit dem Querbalken aus.
  let n=0,tor=0;
  for(let i=0;i<plan.byteLength;i+=13){
   const modell=modelle[plan.getUint8(i)],zahl=modell[1].length/4;
   n+=zahl;if(modell===formen.Turm)tor+=zahl;
  }
  const anker=new Float32Array(9*n),punkte=new Float32Array(9*n),lack=new Uint8Array(9*n);
  let normal=0,turm=(n-tor)*9;
  for(let i=0;i<plan.byteLength;i+=13){
   const modell=modelle[plan.getUint8(i)],oben=modell===formen.Turm;
   let k=oben?turm:normal;
   const [p,f]=modell,wert=j=>plan.getInt16(i+j,true)/1000;
   const x=wert(1),z=wert(3),a=wert(5),w=wert(7)/1000,h=wert(9)/1000,d=wert(11)/1000;
   const c=Math.cos(a),s=Math.sin(a);
   const hoch=p.some((v,j)=>j%3===1&&v*h>.58);
   for(let j=0;j<f.length;j+=4){
    const farbe=palette[f[j+3]];
    for(let v=0;v<3;v++){
     const l=3*f[j+v],u=p[l]*w,t=p[l+2]*d;
     if(hoch){anker[k]=x;anker[k+1]=1;anker[k+2]=z}
     punkte[k]=x+c*u+s*t;lack[k++]=Math.round(farbe.r*255);
     punkte[k]=p[l+1]*h+(b.werk?hoehe(b,0,z-s*u+c*t):0);lack[k++]=Math.round(farbe.g*255);
     punkte[k]=z-s*u+c*t;lack[k++]=Math.round(farbe.b*255);
    }
   }
   if(oben)turm=k;else normal=k;
  }
  const geo=eigen(new T.BufferGeometry());
  geo.setAttribute('anker',new T.BufferAttribute(anker,3));
  geo.setAttribute('position',new T.BufferAttribute(punkte,3));
  geo.setAttribute('color',new T.BufferAttribute(lack,3,true));
  geo.computeVertexNormals();
  const m=new T.Mesh(geo,stoff);m.castShadow=true;brett.add(m);
  malen(b,thema);
  if(tor){
   geo.setDrawRange(0,normal/3);
   const oben=eigen(new T.BufferGeometry());
   for(const [name,attribut] of Object.entries(geo.attributes))oben.setAttribute(name,attribut);
   oben.setDrawRange(normal/3,tor*3);
   const tuerme=new T.Mesh(oben,stoff);tuerme.castShadow=true;aufbau.add(tuerme);
  }
 }
 function malen(b,thema){
  seed=19+thema*179+b.nr*71;
  g.setTransform(64,0,0,b.xxl?25.6:64,256,512);
  const hell=g.createRadialGradient(-1,-2,1,0,0,9);
  hell.addColorStop(0,rasen[thema][1]);hell.addColorStop(1,rasen[thema][0]);
  g.fillStyle=hell;g.fillRect(-4,-20,8,40);
  g.save();
  g.rotate([.52,-.52,0,.82][b.nr%4]);
  for(let i=-22;i<22;i+=2){
   g.fillStyle='#e1ffb817';g.fillRect(i,-22,1,44);
   g.fillStyle='#0228360d';g.fillRect(-22,i,44,1);
  }
  g.restore();
  const linie=(f,w)=>{g.strokeStyle=f;g.lineWidth=w;g.stroke()};
  // Kurze Grashalme und das Streiflicht sind Teil der statischen Textur.
  g.lineWidth=.012;
  for(let j=0;j<3500;j++){
   const x=los()*7-3.5,z=(los()-.5)*(b.xxl?36:14);
   g.strokeStyle=j%3?'#052a3026':'#e4ff993d';
   g.beginPath();g.moveTo(x,z);g.lineTo(x+.023,z-.054);g.stroke();
  }
  const strahl=g.createLinearGradient(-4,-2,4,2);
  for(const [i,c] of [[0,'#ffdb8c00'],[.32,'#fff8b82b'],[.36,'#fff8b80a'],[.44,'#ffedaf20'],[.71,'#ffdb8c00']])strahl.addColorStop(i,c);
  g.fillStyle=strahl;g.fillRect(-4,-20,8,40);
  g.lineJoin='round';g.lineCap='round';
  g.beginPath();
  b.ecken.forEach(([x,z])=>g.lineTo(x,z));g.closePath();
  linie('#012a3544',1.02);linie('#ccffb96b',.77);linie('#10362de0',.719);
  linie('#0717296e',.49);
  for(const [typ,x,z,r,h] of b.teile){
   if(typ==='b'){
    g.beginPath();g.moveTo(x,z);g.lineTo(r,h);
    linie('#00172625',.69);linie('#00172642',.48);linie('#07182599',.32);
   }
   if(!['eis','sand','wasser'].includes(typ))continue;
   g.save();g.translate(x,z);g.scale(r,h);
   const sand=typ==='sand',eis=typ==='eis',lava=thema===6&&!sand,raum=thema===7&&!sand;
   const [tief,nah,ufer]=sand?['#e5ab58','#f9ce7c','#976235']:eis?['#83d7ed','#c4f6ff','#4081af']:
    lava?['#9b2225','#ff6516','#ffbb3d']:raum?['#241143','#733eb5','#e195ff']:['#005181','#009fb5','#6feac5'];
   const verlauf=g.createRadialGradient(0,-.06,.11,0,0,1);
   verlauf.addColorStop(0,tief);verlauf.addColorStop(.78,nah);verlauf.addColorStop(1,ufer);
   g.beginPath();g.arc(0,0,1,0,tau);
   linie('#0a252c77',.104);g.fillStyle=verlauf;g.fill();g.clip();
   if(sand){
    for(let j=0;j<150;j++){
     g.fillStyle=j%2?'#99502178':'#fff4b7a8';
     g.fillRect(los()*2-1,los()*2-1,.021,.019);
    }
   }
   for(let j=0;j<75;j++){
    const u=los()*2-1,v=los()*2-1;
    g.beginPath();g.moveTo(u,v);
    if(eis)g.lineTo(u-.46,v+.67);
    else g.quadraticCurveTo(u+.042,v-.031,u+.058+los()*.113,v);
    linie(j%3?'#ffffff33':'#ffffff8c',eis?.024:.014);
   }
   for(let j=0;j<5;j++){
    g.beginPath();g.arc(0,0,.92-j*.087,j*1.72,j*1.72+1.3);
    linie(sand?'#8751285c':'#ffffff66',.018);
   }
   g.restore();
  }
  if(b.xxl){
   g.fillStyle='#ffffff77';
   for(const z of [-6,6])for(const d of [-1,1]){
    g.beginPath();g.moveTo(0,z-.32);g.lineTo(d*.7,z+.13);g.lineTo(d*.7,z+.32);g.lineTo(0,z-.13);g.fill();
   }
  }
  const [x,z]=b.ziel;
  g.beginPath();g.arc(x,z,.665,0,tau);g.fillStyle='#08263422';g.fill();linie('#fff9cd99',.021);
  g.resetTransform();g.fillStyle=muster;g.fillRect(0,0,512,1024);
  map.needsUpdate=true;
 }
 return {bauen,map};
}

// Neue Bahnen nutzen dieselben Modellbausteine direkt aus dem Kollisionsplan.
function bergplan(b){
 const teile=[];
 function teil(modell,x,z,winkel,w,h,d){
  teile.push(modelle.indexOf(modell));
  for(const wert of [x,z,winkel,w,h,d]){
   const mm=Math.round(wert*1000);
   teile.push(mm&255,(mm>>8)&255);
  }
 }
 function bande(x,z,x2,z2,innen){
  const dx=x2-x,dz=z2-z,L=Math.hypot(dx,dz),n=Math.ceil(L);
  for(let i=0;i<n;i++){
   const t=(i+.5)/n;
   teil(formen.Bande,x+dx*t,z+dz*t,Math.atan2(-dz,dx),L/n+.012,innen?2:1,1);
  }
 }
 for(const rand of b.rand)bande(...rand,false);
 for(const [art,x,z,w,d] of b.teile){
  if(art==='b')bande(x,z,w,d,true);
  if(art==='pilz')teil(formen.Puffer,x,z,0,w,1,w);
  if(art==='rampe')teil(formen.Rampe,x,z,0,w,1,d);
 }
 return [b.xxl?[4,3,5][b.welt-6]:3,btoa(String.fromCharCode(...teile))];
}
