import {parkSzene} from './park.mjs?v=e914ee581259';
import {landschaft} from './landschaft.mjs?v=a4f8193ccac9';
import {panorama,motive} from "./panorama.mjs?v=974417734666";
import {inselwelt} from "./tropen.mjs?v=1";
import {golfer,golfbaelle} from './golfer.mjs?v=5c70c4524f8f';
import {siedlung} from './siedlung.mjs?v=6';
import {hoehe,bruecke,schlag,tick} from './physik.mjs?v=9fabcab20f1f';
import {farben} from './bild.mjs?v=97aafbee3945';
const pi=Math.PI;
export function platz(feld){
 const T=window.THREE;
 const klein=navigator.deviceMemory<=4||navigator.hardwareConcurrency<=4;
 const canvas=document.createElement('canvas'),renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:devicePixelRatio<1.5&&!klein});
 const gl=renderer.getContext(),debug=gl.getExtension('WEBGL_debug_renderer_info');
 const software=debug&&/swiftshader|llvmpipe/i.test(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL));
 feld.replaceChildren(canvas);
 const welt=new T.Scene(),cam=new T.PerspectiveCamera(53,1,.04,80);
 const licht=new T.DirectionalLight(0xffedd1,.72);licht.position.set(5,9,-2);
 welt.add(new T.HemisphereLight(0xfffaff,0xb2c8df,.76),licht);
 renderer.shadowMap.enabled=!software;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
 licht.castShadow=true;licht.shadow.mapSize.setScalar(klein?512:1024);
 Object.assign(licht.shadow.camera,{left:-9,right:9,bottom:-9,top:9,near:.2,far:26});
 licht.shadow.camera.updateProjectionMatrix();licht.shadow.bias=-.00045;licht.shadow.normalBias=.018;
 const mat=new Map(),quader=new T.BoxGeometry(),rund=new T.SphereGeometry(1,12,8),rohr=new T.CylinderGeometry(1,1,1,12);
 function gruppe(p=welt,x=0,y=0,z=0){const o=new T.Group();p.add(o);o.position.set(x,y,z);return o}
 function material(c){
  if(typeof c!=='string')return c;
  if(!mat.has(c))mat.set(c,new T.MeshPhongMaterial({color:c,shininess:19,specular:0x18171c}));
  return mat.get(c);
 }
 function mesh(p,g,c,x,y,z,w=1,h=1,d=1){
  const m=new T.Mesh(g,material(c));m.castShadow=!m.material.transparent;m.position.set(x,y,z);m.scale.set(w,h,d);p.add(m);return m;
 }
 const box=(p,c,...a)=>mesh(p,quader,c,...a),oval=(p,c,...a)=>mesh(p,rund,c,...a);
 const zyl=(p,c,x,y,z,r,h)=>mesh(p,rohr,c,x,y,z,r,h,r);
 const weiss='#fff8df',dunkel='#1b263f',gold='#d69b4a',rot='#ad4431';
 const schatten=new T.MeshBasicMaterial({color:0x102641,transparent:true,opacity:.29,depthWrite:false});
 const schirm=new T.MeshBasicMaterial({color:0xfffaca}),schwarz=new T.MeshBasicMaterial({color:0x061224});
 const holz='#68422c';
 function stange(o,x,y,z,u,v,w,r,c){
  const a=new T.Vector3(u-x,v-y,w-z),m=zyl(o,c,(x+u)/2,(y+v)/2,(z+w)/2,r,a.length());
  m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),a.normalize());return m;
 }
 // Vier Flächen pro Grashalm, auch aus Bodennähe beidseitig sichtbar.
 const halm=new T.TetrahedronGeometry(.87);
 const werkzeug={halm,T,gruppe,box,stange,schatten,oval,mesh,zyl,quader};
 const spieler=golfer(werkzeug,welt);
 const {wurzel:figur,rumpf:koerper,kopf,arm}=spieler;
 const kiesel=new T.IcosahedronGeometry(1,0),pfosten=new T.CylinderGeometry(1,1,1,8);
 const kulisse={...werkzeug,zyl:(p,c,x,y,z,r,h)=>mesh(p,pfosten,c,x,y,z,r,h,r),oval:(p,c,...a)=>mesh(p,kiesel,c,...a)};
 const leben=siedlung(werkzeug),insel=inselwelt(kulisse,welt),reise=panorama(kulisse,welt);
 const extras=motive(kulisse,welt);
 const sets=[0,0,0,0],randweg=[],mitspieler=[],outfits=[0,1,2,3];
 let einflug=0,zoom=0;
 const ansichten=['stadt','person','ego','karte'];
 let sicht='stadt';
 const marke=mesh(welt,new T.RingGeometry(.29,.326,48),schirm,0,.023,0);
 marke.rotation.x=-pi/2;
 // Gezahnte Kraftskala. Nur der sichtbare Ausschnitt ändert sich beim Aufziehen.
 const skala=new T.RingGeometry(.425,.52,64)
 const dosierung=mesh(welt,skala,new T.MeshBasicMaterial({color:0xffda65,side:T.DoubleSide}),0,0,0)
 dosierung.rotation.x=-pi/2
 const golfRuhe=matchMedia('(prefers-reduced-motion: reduce)')
 const kugeln=golfbaelle(werkzeug,welt,farben),achse=new T.Vector3();
 // Der Halbschatten öffnet sich mit der Flughöhe. Eine Textur für alle Bahnen.
 const kontakt=document.createElement('canvas');kontakt.width=kontakt.height=64;
 const pinsel=kontakt.getContext('2d'),verlauf=pinsel.createRadialGradient(32,32,0,32,32,32);
 verlauf.addColorStop(0,'#061919');verlauf.addColorStop(.44,'#0a201ccc');verlauf.addColorStop(1,'#081c1600');
 pinsel.fillStyle=verlauf;pinsel.fillRect(0,0,64,64);
 const schattenBall=mesh(welt,new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({
  map:new T.CanvasTexture(kontakt),transparent:true,depthWrite:false
 }),0,0,0);
 schattenBall.rotation.x=-pi/2;
 // Zielpunkte und Schweif nutzen dasselbe unbeleuchtete Material.
 const dots=new T.InstancedMesh(new T.SphereGeometry(1,8,6),schirm,34);
 const matrix=new T.Matrix4();
 welt.add(dots);
 function dot(x,y,z,r){
  matrix.makeScale(r,r,r).setPosition(x,y,z);
  dots.setMatrixAt(dots.count++,matrix);
 }
 const kreis=new T.RingGeometry(.88,1,48);
 const wellen=Array.from({length:4},()=>{
  const m=mesh(welt,kreis,new T.MeshBasicMaterial({transparent:true,depthWrite:false,side:T.DoubleSide}),0,0,0);
  m.rotation.x=-pi/2;return m;
 });
 const sterne=new T.InstancedMesh(quader,new T.MeshLambertMaterial(),42);
 const splitter=new T.Object3D(),farbe=new T.Color();
 welt.add(sterne);
 const brett=gruppe(),neu=[],fahne=gruppe(),aufbau=gruppe(),tor=gruppe(aufbau),rad=gruppe(tor);
 const torFarben=new Map();
 zyl(fahne,weiss,.34,.88,0,.027,1.76);
 for(let i=0;i<4;i++)zyl(fahne,rot,.34,.21+i*.324,0,.029,.162);
 oval(fahne,gold,.34,1.83,0,.064,.065,.064);
 const schild=document.createElement('canvas');schild.width=128;schild.height=80;
 const nummer=new T.CanvasTexture(schild);
 const tuch=gruppe(fahne,.34,1.56,0);
 const stoff=new T.PlaneGeometry(.72,.43,12,2);
 mesh(tuch,stoff,new T.MeshBasicMaterial({map:nummer,side:T.DoubleSide}),.36,0,0);
 const saum=stoff.attributes.position;
 const fahnenzahl=schild.getContext('2d');
 const schnitt={value:0},szene=landschaft(T,schnitt);
 const gruen=new T.MeshLambertMaterial({map:szene.map,side:T.DoubleSide});
 function eigen(g){neu.push(g);return g}
 function boden(b){
  const pos=[],uv=[],index=[],reihe=b.berg?32:1;
  for(let i=1;i<b.profil.length;i++){
   const [z0,l0,r0]=b.profil[i-1],[z1,l1,r1]=b.profil[i];
   const n=b.berg?Math.ceil((z1-z0)*5):1;
   for(let j=0;j<=n;j++){
    const v=j/n,l=l0+(l1-l0)*v,r=r0+(r1-r0)*v,z=z0+(z1-z0)*v;
    for(let h=0;h<=reihe;h++){
     const x=l+(r-l)*h/reihe,k=pos.length/3;
     pos.push(x,hoehe(b,x,z),z);uv.push(.5+x/8,.5-z/(b.xxl?40:16));
     if(h&&j)index.push(k-reihe-2,k-1,k,k,k-reihe-1,k-reihe-2);
    }
   }
  }
  const g=eigen(new T.BufferGeometry());
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(index);g.computeVertexNormals();
  const flaeche=mesh(brett,g,gruen,0,0,0);flaeche.receiveShadow=true;flaeche.castShadow=false;
  // Erst den Rasen zeichnen. Das verdeckte Meer braucht keine Wellenberechnung.
  flaeche.renderOrder=-1;
 }
 let b,letzteZeit,folgen=true,rotor=false,torTiefe=null;
 // Viele wiederkehrende Teile werden mit einem einzigen Zeichenaufruf pro Material gezeichnet.
 const farbig=new T.MeshPhongMaterial({shininess:19,specular:0x18171c});
 // Hohe Kulissen auf der Kameraseite dürfen die Kugel nicht verdecken.
 farbig.onBeforeCompile=shader=>{
  shader.uniforms.freieSicht=schnitt;
  shader.vertexShader='uniform float freieSicht;\n'+shader.vertexShader.replace('#include <project_vertex>',`
   #include <project_vertex>
   #ifdef USE_INSTANCING
    vec3 mitte=(modelViewMatrix*instanceMatrix[3]).xyz;
    if(freieSicht>0. && -mitte.z<freieSicht && instanceMatrix[3].y>.38)gl_Position=vec4(2.,2.,2.,1.);
   #endif`);
 };
 function buendeln(brett){
  brett.updateMatrixWorld(true);
  const alle=new Map();
  brett.traverse(m=>{
   if(!m.isMesh||m.material.transparent||!m.material.isMeshPhongMaterial||![quader,rohr,rund,halm,kiesel,pfosten].includes(m.geometry))return;
   const k=m.geometry.id;
   if(!alle.has(k))alle.set(k,[]);
   alle.get(k).push(m);
  });
  for(const teile of alle.values()){
   if(teile.length<2)continue;
   const m=teile[0],gruppe=new T.InstancedMesh(m.geometry,farbig,teile.length);
   teile.forEach((teil,i)=>{gruppe.setMatrixAt(i,teil.matrixWorld);gruppe.setColorAt(i,teil.material.color);teil.parent.remove(teil)});
   gruppe.castShadow=true;brett.add(gruppe);
  }
 }
 // Fest verankerte Kulissen außerhalb der spielbaren Banden. Alle Teile
 // verwenden dieselben Geometrien wie die Bahn und werden mit ihr gebündelt.
 function gipfelwelt(n){
  const kupfer='#db8544',mint='#70eddf',schiefer='#304062',schnee='#e3fbff';
  for(const d of [-1,1]){
   const x=d*(n===1?3.66:3.85);
   if(n===0){
    // Zwei Hängestege mit Kreuzstreben und Messinglaternen am See.
    box(brett,holz,x,.08,0,.66,.16,4.1);
    for(let j=-9;j<=9;j++)box(brett,j%3?gold:kupfer,x,.18,j*.214,.7,.075,.197);
    for(let i=-1;i<=1;i++){
     const z=i*1.9;
     zyl(brett,holz,x,.71,z,.093,1.56);
     zyl(brett,kupfer,x,1.51,z,.158,.13);
     zyl(brett,'#ffdf78',x,1.71,z,.122,.28);
     zyl(brett,schiefer,x,1.9,z,.186,.09);
     if(i<1)for(const s of [-1,1])stange(brett,x,.7+s*.4,z,x,.7-s*.4,z+1.9,.036,holz);
    }
    for(let j=0;j<4;j++){
     const a=x+.26*d,c=-3.72-j*.58;
     zyl(brett,holz,a,.42,c,.078,.84);
     for(let k=0;k<3;k++)oval(brett,k===2?'#579b69':'#1b654f',a,.7+k*.39,c,.53-.089*k,.59,.47-.08*k);
    }
   }else if(n===1){
    for(let j=0;j<6;j++){
     const z=-5.9+1.85*j+.32*d;
     oval(brett,schnee,x,.09,z,.59,.25,.77);
     for(let i=0;i<3;i++){
      const h=.67+.48*Math.cos(j*7+d+i)+.55*(j<3);
      const q=box(brett,[mint,'#5693d2','#bab2ff'][i],x+(i-1)*.29,h*.46,z+.13*i,.29,h,.29);
      q.rotation.z=(1-i)*.23;q.rotation.y=.67;
      box(brett,schnee,q.position.x+.09,h*.75,z+.13*i+.18,.05,h*.39,.042).rotation.z=q.rotation.z;
     }
    }
   }else{
    // Kuppeln mit goldenen Meridianen und nach außen gerichteten Fernrohren
    const a=d*2.41,c=-7.94;
    zyl(brett,schiefer,a,.81,c,1.02,1.62);
    oval(brett,'#4e789a',a,1.6,c,1.03,1.02,1.03);
    for(const y of [.17,1.49,1.67])zyl(brett,kupfer,a,y,c,1.08,.084);
    for(let j=-3;j<=3;j++){
     const w=j*.39;
     box(brett,'#ffe898',a+.999*Math.sin(w),.9,c+.999*Math.cos(w),.16,.41,.08).rotation.y=w;
    }
    stange(brett,a,2,c,a+d*1.26,3.22,c,.22,schiefer);
    stange(brett,a+d*1.16,3.12,c,a+d*1.32,3.28,c,.274,gold);
    for(let j=-5;j<=5;j++){
     zyl(brett,schiefer,x,.22,j,.083,.44);
     oval(brett,j%2?mint:'#f8d36c',x,.52,j,.12,.12,.12);
    }
   }
  }
 }
 function bauen(bahn){
  if(b===bahn){groesse();return}
  randweg.length=0;b=bahn;folgen=true;schattenAb=0;
  // Das Schattenfeld muss auch Abschlag und Grün der langen Bahnen erreichen.
  const radius=b.xxl?21:9;
  licht.position.set(5,9,-2).multiplyScalar(b.xxl?2:1);
  Object.assign(licht.shadow.camera,{left:-radius,right:radius,bottom:-radius,top:radius,far:b.xxl?46:26});
  licht.shadow.camera.updateProjectionMatrix();
  fahnenzahl.fillStyle='#ca173a';fahnenzahl.fillRect(0,0,128,80);
  fahnenzahl.fillStyle='#ffe5a5';fahnenzahl.fillRect(0,0,128,5);fahnenzahl.fillRect(0,75,128,5);
  fahnenzahl.fillRect(0,0,7,80);
  fahnenzahl.textAlign='center';fahnenzahl.fillStyle='white';fahnenzahl.font='bold 66px sans-serif';
  fahnenzahl.fillText(b.nr+1,65,64);nummer.needsUpdate=true;
  brett.children.forEach(m=>{if(m.isInstancedMesh)m.dispose()});brett.clear();
  aufbau.clear();tor.clear();rad.clear();aufbau.add(tor);tor.add(rad);
  rotor=false;torTiefe=null;
  neu.splice(0).forEach(g=>g.dispose());
  licht.color.set(b.tropen?['#fff1cd','#fcdfac','#cbeffe','#f3e4ac','#bbd8ff','#ffaa69','#ffe8bd','#ffbc90','#c5adff'][b.nr]:b.cup?['#fff1d3','#dbfbff','#ffd6e7'][b.nr]:'#ffedd1');
  insel.bauen(brett,b);reise.bauen(brett,b,licht);
  szene.bauen(b,brett,eigen,aufbau);
  if(b.cup)gipfelwelt(b.nr);
  // Je nach Loch wandert die Sonne von der Morgen- auf die Abendseite.
  if(b.nr%3===2)licht.color.lerp(new T.Color('#ffac79'),.34);
  licht.position.x*=b.nr%3===1?-1:1;
  extras.bauen(b,brett);einflug=performance.now();zoom=0;
  boden(b);
  // Schotter, Blüten und Gras entlang der tatsächlichen Außenkante.
  const bluete=['#ffe069','#ffa4cf','#67e6fa','#ff8354','#cfafff','#ffba43','#ff87ab','#edfaff','#00f9da'][b.welt]||'#ffe7af';
  for(const [z,l,r] of b.profil){
   for(const d of [-1,1]){
    const a=d<0?l-.37:r+.37;
    for(let j=0;j<5;j++){
     const x=a+d*.19*Math.sin(j*7.1),v=z+.18*(j-2);
     const y=hoehe(b,x,v);
     if(j%2)mesh(brett,kiesel,'#a99787',x,y+.043,v,.09,.092,.13);
     else{
      mesh(brett,halm,'#528644',x,y+.11,v,.102,.32,.1).rotation.z=Math.sin(j+v)*.51;
      mesh(brett,kiesel,bluete,x,y+.23,v,.082,.066,.074);
     }
    }
   }
  }
  const [x,z]=b.ziel;fahne.position.set(x,hoehe(b,x,z)+.013,z);
  zyl(brett,weiss,x,fahne.position.y,z,.369,.028);
  zyl(brett,schwarz,x,fahne.position.y+.017,z,.334,.027);
  for(const [typ,a,c,r,h] of b.teile){
   if(typ==='pilz'||typ==='tor'){
    oval(brett,schatten,a-.12,.015,c+.11,r+.12,.013,r+.03);
    if(typ==='tor'){
     zyl(brett,'#411a7e',a,.03,c,r,.06);
     mesh(brett,eigen(new T.TorusGeometry(r,.052,7,32)),'#ff8bff',a,.07,c).rotation.x=pi/2;
    }
   }
   if(typ==='schub'){
    const g=gruppe(brett,a,.02,c);
    box(g,'#075760',0,0,0,2*r,.07,2*h);
    for(const d of [-1,1])box(g,'#2de7a3',d*(r-.06),.04,0,.088,.035,2*h);
    for(let i=-1;i<=1;i++)for(const d of [-1,1])box(g,weiss,d*.23,.05,i*.42,.56,.03,.096).rotation.y=-d*.48;
   }
   if(typ==='loop'){
    for(let i=0;i<42;i++){
     const angle=(i+.5)*2*pi/42;
     const g=gruppe(brett,a+1.1*(i+.5)/42,r-(r+.157)*Math.cos(angle),c-(r+.157)*Math.sin(angle));
     g.rotation.x=angle;
     box(g,i%7===0?weiss:'#187e89',0,0,0,.98,.066,.163);
     for(const j of [-1,1])box(g,gold,j*.49,.043,0,.047,.14,.17);
    }
   }
   if(typ==='muehle'||typ==='burg'){
    tor.position.set(a,0,c);torTiefe=c;
    const m=typ==='muehle';
    for(const d of [-1,1]){
     oval(tor,schatten,d*1.07-.21,.01,.14,.74,.01,.5);
    }
    box(tor,holz,0,1.34,0,1.75,.36,.6);
    if(m){
     rotor=true;rad.position.set(0,2.27,.63);oval(rad,gold,0,0,.07,.19,.19,.19);
     for(let j=0;j<4;j++){
      const g=gruppe(rad);g.rotation.z=j*pi/2;
      box(g,holz,0,.72,0,.095,1.47,.084);
      box(g,weiss,.158,.935,0,.25,1.04,.052);
      box(g,rot,.158,1.38,.035,.25,.142,.04);
     }
    }
   }
  }
  // Eigene Materialien, damit beim Ausblenden die Banden deckend bleiben.
  if(torTiefe!==null)aufbau.traverse(m=>{
   if(!m.isMesh)return;
   const alt=m.material;
   if(!torFarben.has(alt)){
    const farbe=alt.clone();farbe.transparent=true;
    torFarben.set(alt,farbe);
   }
   m.material=torFarben.get(alt);
  });
  buendeln(brett);
  groesse();
 }
 let faktor=software?.875:1,w=0,h=0,schattenAb=0,langsamSeit=0,schnellSeit=0;
 function groesse(){
  const breite=feld.clientWidth||1,hoehe=feld.clientHeight||1;
  const ratio=Math.min(devicePixelRatio,klein?1.35:1.6,Math.sqrt((klein?720000:1150000)/(breite*hoehe)))*faktor;
  if(w===breite&&h===hoehe&&renderer.getPixelRatio()===ratio)return;
  w=breite;h=hoehe;
  renderer.setDrawingBufferSize(w,h,ratio);
  cam.aspect=w/h;cam.updateProjectionMatrix();
 }
 // Nur im aktiven Spiel messen. Menüpausen und App-Wechsel zählen nicht.
 function budget(dt,aktiv){
  if(!aktiv||dt>1){langsamSeit=schnellSeit=0;return}
  dt=Math.min(dt,.15);
  langsamSeit=dt>.025?langsamSeit+dt:Math.max(0,langsamSeit-2*dt);
  schnellSeit=dt<.019?schnellSeit+dt:0;
  if(langsamSeit>.42&&faktor>(dt>.045?.625:.75)){faktor-=.125;langsamSeit=0;groesse()}
  else if(schnellSeit>2.5&&faktor<1){faktor+=.125;schnellSeit=0;groesse()}
 }
 function vorschau(pos,aim,andere){
  const k=schlag(b,pos,...aim),liste=[];
  let x=k.x,z=k.z,y=0;
  while(!k.fertig&&liste.length<27){
   tick(b,k);if(k.wasser||k.tunnel||andere.some(([x,z])=>k.y<.08&&Math.hypot(x-k.x,z-k.z)<.35))break;
   if(Math.hypot(k.x-x,k.z-z,k.y-y)>.245){x=k.x;z=k.z;y=k.y;liste.push([x,hoehe(b,x,z)+y+.12,z])}
  }
  return liste;
 }
 let naehe=0;
 let cx=0,cz=0,letzterZug=-1,ruhe=0;
 const punkt=new T.Vector3(),normalZ=new T.Vector3(0,0,1),hang=new T.Vector3();
 function male(t,stand,ball,pfad,effekte,spuren,aim,zug,zeit){
  const i=stand.wer,p=stand.balls[i],[x,z]=p.pos,jetzt=performance.now();
  const delta=(jetzt-(letzteZeit||jetzt))/1000;letzteZeit=jetzt;
  budget(delta,ball||zug||effekte.length);
  const dt=Math.min(.1,delta);
  const vx=ball?.x??x,vz=ball?.z??z;
  if(folgen||letzterZug!==i||!ball){cx=vx;cz=vz;folgen=false}
  letzterZug=i;
  const langsam=1-Math.exp(-7*dt);
  cx+=(vx-cx)*langsam;cz+=(vz-cz)*langsam;
  const breite=cam.aspect;
  const start=feld.parentElement.classList.contains('start');
  const modus=ball?.film?'person':start?'person':sicht;
  const ego=modus==='ego'&&(!ball||zeit<.25);
  // Den Ball beim Landen begleiten, vor der Fahne sanft näher kommen.
  const distanz=Math.hypot(vx-b.ziel[0],vz-b.ziel[1]);
  const zielZoom=t&&ball&&modus==='person'?Math.max(0,1-distanz/3.6):0;
  naehe+=(zielZoom-naehe)*(1-Math.exp(-6*dt));
  if(ball||zug||!t)einflug=-1000;
  const anflug=!start&&modus==='stadt'?Math.max(0,1-(jetzt-einflug)/1100)**2:0;
  zoom+=((t&&zug?1:0)-zoom)*(1-Math.exp(-10*dt));
  const fov=ego?73:53-zoom*3;
  if(cam.fov!==fov){cam.fov=fov;cam.updateProjectionMatrix()}
  // Im Durchgang bleiben nur die kollidierenden Banden stehen.
  if(torTiefe!==null){
   const abstand=Math.abs(vz-torTiefe),grenze=modus==='stadt'?2.55:3.45;
   const deckung=T.MathUtils.smoothstep(abstand,grenze,grenze+1.15);
   if(aufbau.visible!==(deckung>0))schattenAb=0;
   aufbau.visible=deckung>0;
   for(const [original,farbe] of torFarben){
    farbe.opacity=original.opacity*deckung;
    farbe.depthWrite=original.depthWrite&&deckung===1;
   }
  }
  schnitt.value=0;
  if(modus==='karte'&&b.xxl){
   cam.position.set(0,Math.max(54,10/breite),4.5);
   cam.lookAt(0,0,2.4);
  }else if(modus==='stadt'||modus==='karte'){
   const abstand=Math.max(b.titel?20.5:b.tropen?19.3:18.5,9.42/breite),mitte=b.xxl?Math.max(-11,Math.min(11,cz-2.1)):b.titel?.92:b.tropen?.44:1.15;
   cam.position.set(anflug*3,abstand*(.785+.19*anflug),abstand*.621+mitte-anflug*(b.xxl?8:2));
   cam.lookAt(0,0,mitte);
  }else if(ego){
   schnitt.value=1.06;
   const a=aim[0],c=Math.cos(a),s=Math.sin(a),h=hoehe(b,x,z);
   cam.position.set(x-.66*c-1.08*s,h+1.61,z-.66*s+1.08*c);
   cam.lookAt(x+.90*s+.092*c,h,z-.90*c+.092*s);
  }else{
   const weit=Math.max(1,Math.min(1.8,.56/breite));
   const f=ball?Math.min(1,Math.max(0,zeit*2.2)):0;
   const sprung=Math.min(2,Math.max(0,ball?.y||0));
   const winkel=start?0:ball?.film?0:aim[0],h=(4.25+.85*f-.94*naehe)*weit+sprung*.57;
   const dist=(5.08-1.24*naehe)*weit;
   cam.position.set(cx-Math.sin(winkel)*dist,h+hoehe(b,cx,cz),cz+Math.cos(winkel)*dist);
   cam.rotation.set((b.tropen||b.titel?-.449:-.507)-.109*f-.102*naehe,-winkel,0,'YXZ');
   if(!start)schnitt.value=Math.hypot(h,dist)-1.27;
  }
  const jubel=effekte.find(e=>e.anfang&&e.art==='loch');
  const pech=effekte.find(e=>e.anfang&&e.art==='wasser');
  if(t&&jubel&&!ball&&stand.balls.every(q=>q.aus)&&modus!=='karte'){
   const a=Math.min(1,(jetzt-jubel.t)/610),u=a*a*(3-2*a);
   const [x,z]=b.ziel;
   cam.position.lerp(hang.set(x+3.4*Math.sin(a),hoehe(b,x,z)+3.6,z+4*Math.cos(a)),u);
   const ziel=cam.quaternion.clone();
   cam.lookAt(x,hoehe(b,x,z)+.3,z);
   cam.quaternion.slerp(ziel,1-u);
  }
  extras.zeit(t,b,bruecke(ball?.t||0),faktor<.8);
  leben(t,b);insel.zeit(t);reise.zeit(t);
  kopf.visible=!ego;
  for(const bein of spieler.schritte)bein.visible=!ego;
  koerper.children.forEach(o=>{if(o!==arm&&o!==kopf)o.visible=!ego});
  if(rotor)rad.rotation.z=-t*.00092;
  tuch.rotation.y=.22*Math.sin(t*.0025);
  for(let j=0;j<saum.count;j++){
   const u=stoff.attributes.uv.getX(j);
   saum.setZ(j,u*(.085*Math.sin(8*u-t*.006)+.035*Math.sin(13*u-t*.009)));
  }
  saum.needsUpdate=true;
  figur.visible=!p.aus&&(modus==="stadt"||!ball||zeit<.63);
  figur.position.set(x,hoehe(b,x,z),z);figur.rotation.y=-aim[0];
  spieler.wechsel(outfits[i],sets[i]);
  const kraft=aim[1]/100;
  const swing=ball?(zeit<0?Math.min(1,-zeit/.135):-Math.sin(Math.min(1,zeit/.55)*pi)):zug;
  arm.rotation.x=-swing*(.26+kraft*.81);
  koerper.rotation.y=swing*kraft*.29;
  figur.position.x+=swing*.085*Math.cos(aim[0]);
  figur.position.z+=swing*.085*Math.sin(aim[0]);
  figur.position.y-=Math.abs(swing)*.051;
  kopf.rotation.x=start?-.45:0;
  kopf.rotation.z=(start?.12:-.22)+Math.sin(t*.003)*.024;
  kopf.rotation.y=(start?-1.21:-.23)+.08*Math.sin(t*.002);
  if(jubel&&t){ruhe=jubel.t;arm.rotation.x=-1.3;kopf.rotation.x=-.37;figur.visible=true}
  if(pech&&t){kopf.rotation.x=.51;koerper.rotation.z=.1*Math.sin(t*.02)}else koerper.rotation.z=0;
  for(let j=0;j<Math.max(stand.balls.length,mitspieler.length);j++){
   if(!mitspieler[j]&&stand.balls.length>1){
    const gast=golfer(werkzeug,welt);mitspieler[j]=gast;
   }
   const gast=mitspieler[j];if(!gast)continue;
   gast.wechsel(outfits[j],sets[j]);gast.wurzel.visible=!!stand.balls[j]&&j!==i&&modus!=='ego';
   if(!gast.wurzel.visible)continue;
   const seite=j%2?1:-1;
   gast.wurzel.position.set(seite*3.98,.04,Math.max(b.xxl?-16:-5,Math.min(b.xxl?16:5,cz+Math.floor(j/2)*1.46)));
   if(randweg[j]){
    const r=randweg[j],weg=r.ziel-r.z;
    r.z+=Math.sign(weg)*Math.min(Math.abs(weg),dt*3.8);
    gast.wurzel.position.z=r.z;
    if(Math.abs(weg)>.05)gast.wurzel.position.y+=.11*Math.abs(Math.sin(t*.013));
   }
   gast.wurzel.rotation.y=-seite*1.56;
   gast.kopf.rotation.x=.13*Math.cos(t*.002+j);
   gast.arm.rotation.x=jubel&&t?-1.37+.35*Math.sin(t*.023):0;
  }
  if(t&&!ball&&ruhe>0&&jetzt-ruhe<600)figur.position.y+=.17*Math.sin((jetzt-ruhe)*pi/600);
  for(let j=0;j<4;j++){
   const k=kugeln[j],s=stand.balls[j];k.visible=!!s&&!s.aus;
   if(!k.visible)continue;
   const [a,c]=s.pos;
   if(j!==i&&Math.hypot(a-vx,c-vz)<.39)k.visible=false;
   const dx=(j===i?vx:a)-k.position.x,dz=(j===i?vz:c)-k.position.z,weg=Math.hypot(dx,dz);
   if(ball&&weg>0&&weg<1)k.rotateOnWorldAxis(achse.set(dz,0,-dx).normalize(),weg/.175);
   if(j===i)k.position.set(vx,hoehe(b,vx,vz)+.175+(ball?.y||0),vz);
   else k.position.set(a,hoehe(b,a,c)+.175+(s.h||0),c);
  }
  marke.visible=!p.aus&&!ball;marke.position.set(vx,hoehe(b,vx,vz)+.028,vz);
  marke.scale.setScalar(1+zug*kraft*.74+.038*Math.cos(t*.006));
  dosierung.visible=marke.visible
  if(dosierung.visible){
   dosierung.position.copy(marke.position);dosierung.position.y+=.01
   dosierung.rotation.z=pi/2-aim[0]+(zug||golfRuhe.matches?0:.08*Math.sin(t*.004))
   dosierung.scale.copy(marke.scale)
   skala.setDrawRange(0,6*Math.max(3,Math.round(64*Math.min(1,zug?kraft:0))))
   dosierung.material.color.set(!zug?0xfdfbd4:kraft>.85?0xff8054:kraft>.5?0xffd158:0x55ffcd)
  }
  const flug=Math.min(2,Math.max(0,ball?.y||0)),sx=vx-.045-.09*flug,sz=vz+.026;
  schattenBall.visible=!p.aus;
  schattenBall.position.set(sx,hoehe(b,sx,sz)+.019,sz);
  schattenBall.scale.set(.65+flug*.29,.55+flug*.25,1);
  schattenBall.material.opacity=.76/(1+flug*1.7);
  if(b.berg){
   const dx=hoehe(b,sx+.05,sz)-hoehe(b,sx-.05,sz);
   const dz=hoehe(b,sx,sz+.05)-hoehe(b,sx,sz-.05);
   schattenBall.quaternion.setFromUnitVectors(normalZ,hang.set(-dx,.1,-dz).normalize());
  }else schattenBall.rotation.x=-pi/2;
  dots.count=0;
  for(let j=0;j<pfad.length;j++){
   const p=pfad[j];dot(p[0],p[1],p[2],.046+.012*Math.sin(t*.009-j*.64));
  }
  for(let j=0;j<spuren.length;j++){
   const k=spuren[j];dot(k[0],k[2]+hoehe(b,k[0],k[1]),k[1],.014+j*.011);
  }
  dots.visible=dots.count>0;
  if(dots.visible)dots.instanceMatrix.needsUpdate=true;
  let index=0;
  for(const k of effekte){
   if(!k.anfang||index>=wellen.length)continue;
   const ziel=k.art==='loch',wasser=k.art==='wasser';
   for(let j=0;j<(ziel||wasser?2:1)&&index<wellen.length;j++){
    const w=wellen[index++],u=(t-k.t-j*105)/(ziel?625:wasser?545:270);
    w.visible=u>=0&&u<1;
    if(!w.visible)continue;
    w.position.set(k.x,hoehe(b,k.x,k.z)+.052,k.z);
    w.material.color.set(ziel?'#ffda58':wasser?'#9bfaff':k.art==='tor'?'#c684ff':'#fff7c9');
    w.material.opacity=.86*(1-u);
    w.scale.setScalar(.15+(ziel?1.6:wasser?1.14:.64)*(1-(1-u)**2));
   }
  }
  for(;index<wellen.length;index++)wellen[index].visible=false;
  sterne.count=Math.min(42,effekte.length);
  sterne.visible=sterne.count>0;
  for(let j=0;j<sterne.count;j++){
   const k=effekte[j],a=(t-k.t)/800;
   splitter.rotation.set(a*8,j,a*12);
   const groesse=(k.art==='loch'?1.85:k.art==='wasser'?1.4:1.14)*Math.max(0,1-a*a);
   splitter.scale.set(.06*groesse,(k.art==='bande'?.175:.1)*groesse,.045*groesse);
   splitter.position.set(k.x+k.vx*a,hoehe(b,k.x,k.z)+.16+k.h*a*(1-a),k.z+k.vz*a);
   splitter.updateMatrix();sterne.setMatrixAt(j,splitter.matrix);sterne.setColorAt(j,farbe.set(k.c));
  }
  if(sterne.visible){sterne.instanceColor.needsUpdate=true;sterne.instanceMatrix.needsUpdate=true}
  if(jetzt>=schattenAb){
   renderer.shadowMap.needsUpdate=true;
   schattenAb=jetzt+(faktor<1?125:ball||zug?48:96);
  }
  renderer.render(welt,cam);
  return punkt.copy(kugeln[i].position).project(cam);
 }
 function zuschauen(i,z){
  const limit=b.xxl?16:5;
  randweg[i]={z:randweg[i]?.z??Math.max(-limit,Math.min(limit,cz)),ziel:z*limit};
 }
 function trikot(i,j,set){
  outfits[i]=j;sets[i]=set;
  kugeln[i].material.color.set(set?['','#ffcf4e','#6dfff4','#eda5ff'][set]:farben[i]);
 }
 return {groesse,zuschauen,trikot,ueberspringen:()=>{einflug=-2000},park:(titel,bezirke)=>{groesse();schnitt.value=0;
  const park=parkSzene(kulisse,renderer,buendeln,titel,bezirke);
  let vorher=0;
  return {ziel:park.ziel,male(t,orte,ich,stunde){
   const dt=(t-vorher)*.001;vorher=t;
   budget(dt,orte.some(p=>p.lauf));schnitt.value=0;park.male(t,orte,ich,stunde);
  }}},software,klein,bauen,vorschau,male,get ego(){return sicht==="ego"},kamera(wahl){if(ansichten.includes(wahl))sicht=wahl}};
}
