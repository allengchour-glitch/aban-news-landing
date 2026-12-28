import {hoehe,schlag,tick} from './physik.mjs?v=2';
import {farben} from './bild.mjs?v=2';
const pi=Math.PI;
export function platz(feld){
 const T=window.THREE;
 const canvas=document.createElement('canvas'),renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
 const gl=renderer.getContext(),debug=gl.getExtension('WEBGL_debug_renderer_info');
 const software=debug&&/swiftshader|llvmpipe/i.test(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL));
 feld.replaceChildren(canvas);
 const welt=new T.Scene(),cam=new T.PerspectiveCamera(53,1,.04,80);
 const licht=new T.DirectionalLight(0xffedd1,.72);licht.position.set(5,9,-2);
 welt.add(new T.HemisphereLight(0xfffaff,0xb2c8df,.76),licht);
 renderer.shadowMap.enabled=!software;renderer.shadowMap.type=T.PCFSoftShadowMap;
 licht.castShadow=true;licht.shadow.mapSize.set(1024,1024);
 Object.assign(licht.shadow.camera,{left:-9,right:9,bottom:-9,top:9,near:.2,far:26});
 licht.shadow.camera.updateProjectionMatrix();licht.shadow.bias=-.00045;licht.shadow.normalBias=.018;
 const mat=new Map(),quader=new T.BoxGeometry(),rund=new T.SphereGeometry(1,16,12),rohr=new T.CylinderGeometry(1,1,1,20);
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
 const weiss='#fff8df',dunkel='#1b263f',gold='#f8ab30',rot='#e03842',mint='#33ffcc';
 const schatten=new T.MeshBasicMaterial({color:0x102641,transparent:true,opacity:.29,depthWrite:false});
 const schirm=new T.MeshBasicMaterial({color:0xfffaca}),schwarz=new T.MeshBasicMaterial({color:0x061224});
 const holz='#904935';
 function stange(o,x,y,z,u,v,w,r,c){
  const a=new T.Vector3(u-x,v-y,w-z),m=zyl(o,c,(x+u)/2,(y+v)/2,(z+w)/2,r,a.length());
  m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),a.normalize());return m;
 }
 // Kurze Gliedmassen, Cap und Handschuh. Beide Hände und der Putter pendeln um dieselbe Schulterachse.
 const figur=gruppe(),koerper=gruppe(figur,-1.02,.69,0),kopf=gruppe(koerper,.18,.89,0),arm=gruppe(koerper,.12,.51,0);
 const haut='#c9794b',haar='#49273a',jacke=new T.MeshPhongMaterial({color:0x0dc6b8}),hose='#26355b';
 for(const d of [-1,1]){
  oval(figur,schatten,-1.09,.012,d*.245,.34,.01,.175);
  oval(figur,weiss,-1.03,.12,d*.245,.267,.12,.151);
  box(figur,hose,-1.03,.055,d*.245,.425,.054,.253);
  stange(figur,-1.08,.18,d*.245,-.94,.42,d*.21,.117,hose);
  stange(figur,-.94,.42,d*.21,-1.04,.75,d*.17,.146,hose);
  oval(kopf,haut,.02,0,d*.312,.093,.118,.082);
  oval(kopf,dunkel,.315,.004,d*.15,.036,.073,.039);
  oval(kopf,weiss,.346,.03,d*.153,.012,.018,.013);
  stange(arm,0,0,d*.255,.135,-.21,d*.18,.115,jacke);
  stange(arm,.135,-.21,d*.18,.27,-.4,d*.045,.078,haut);
  oval(arm,weiss,.27,-.4,d*.045,.107,.096,.084);
 }
 oval(koerper,jacke,.045,.285,0,.282,.398,.343).rotation.z=-.22;
 oval(koerper,rot,-.201,.32,0,.155,.25,.24);
 box(koerper,gold,-.342,.34,0,.035,.057,.34);
 zyl(koerper,weiss,.115,.572,0,.23,.1);
 oval(kopf,haut,.01,-.015,0,.35,.368,.347);
 oval(kopf,haar,-.089,.058,0,.35,.394,.374);
 oval(kopf,haut,.36,-.077,0,.063,.057,.063);
 oval(kopf,rot,-.026,.26,0,.404,.282,.401);
 oval(kopf,rot,.316,.173,0,.321,.047,.379);
 oval(kopf,weiss,-.018,.532,0,.055,.038,.055);
 oval(kopf,gold,.341,.29,0,.033,.074,.072);
 stange(arm,.22,-.34,.055,.9,-1.073,.21,.026,'#b8d6df');
 stange(arm,.18,-.29,.049,.39,-.529,.093,.048,dunkel);
 box(arm,dunkel,.9,-1.085,.251,.43,.147,.115);
 box(arm,gold,.9,-1.054,.186,.408,.09,.026);
 oval(figur,schatten,-1.21,.02,.16,.54,.012,.52);
 const marke=mesh(welt,new T.RingGeometry(.29,.326,48),schirm,0,.023,0);
 marke.rotation.x=-pi/2;
 const kugeln=farben.map(c=>oval(welt,c,0,0,0,.175,.175,.175)),schattenBall=oval(welt,schatten,0,0,0,.205,.012,.205);
 const punkte=Array.from({length:27},()=>oval(welt,schirm,0,0,0,.052,.052,.052));
 const spur=Array.from({length:7},()=>oval(welt,schirm,0,0,0,.06,.06,.06));
 const sterne=Array.from({length:42},()=>box(welt,gold,0,0,0,.06,.085,.037));
 const brett=gruppe(),neu=[],fahne=gruppe(),rad=gruppe();
 zyl(fahne,weiss,.34,.88,0,.027,1.76);
 const schild=document.createElement('canvas');schild.width=128;schild.height=80;
 const nummer=new T.CanvasTexture(schild);
 const tuch=gruppe(fahne,.34,1.56,0);
 box(tuch,rot,.34,0,0,.69,.409,.036);
 mesh(tuch,new T.PlaneGeometry(.66,.4),new T.MeshBasicMaterial({map:nummer}),.34,0,.02);
 const fahnenzahl=schild.getContext('2d');
 const muster=document.createElement('canvas');muster.width=muster.height=256;
 const ctx=muster.getContext('2d');
 ctx.fillStyle='#408c55';ctx.fillRect(0,0,256,256);
 for(let i=0;i<45000;i++){ctx.fillStyle=Math.random()<.46?'#fcffab13':'#06424824';ctx.fillRect(Math.random()*256,Math.random()*256,1,2)}
 ctx.fillStyle='#f2feae1b';ctx.fillRect(0,0,256,128);
 const gras=new T.CanvasTexture(muster);gras.wrapS=gras.wrapT=T.RepeatWrapping;gras.anisotropy=4;
 const gruen=new T.MeshLambertMaterial({map:gras,side:T.DoubleSide});
 function eigen(g){neu.push(g);return g}
 function boden(b){
  const pos=[],uv=[],index=[],reihe=32;
  for(let i=1;i<b.profil.length;i++){
   const [z0,l0,r0]=b.profil[i-1],[z1,l1,r1]=b.profil[i];
   const n=Math.ceil((z1-z0)*5);
   for(let j=0;j<=n;j++){
    const v=j/n,l=l0+(l1-l0)*v,r=r0+(r1-r0)*v,z=z0+(z1-z0)*v;
    for(let h=0;h<=reihe;h++){
     const x=l+(r-l)*h/reihe,k=pos.length/3;
     pos.push(x,hoehe(b,x,z),z);uv.push(x/2,z/2);
     if(h&&j)index.push(k-reihe-2,k-1,k,k,k-reihe-1,k-reihe-2);
    }
   }
  }
  const g=eigen(new T.BufferGeometry());
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(index);g.computeVertexNormals();
  const flaeche=mesh(brett,g,gruen,0,0,0);flaeche.receiveShadow=true;flaeche.castShadow=false;
 }
 function bande(x,z,u,v,innen=false){
  const a=gruppe(brett,(x+u)/2,0,(z+v)/2),l=Math.hypot(x-u,z-v)+.08;a.rotation.y=-Math.atan2(v-z,u-x);
  box(a,innen?rot:holz,0,innen?.16:-.22,0,l,innen?.32:.67,.21);
  box(a,innen?weiss:gold,0,innen?.33:.142,0,l,.066,.23);
  if(!innen){
   box(a,dunkel,0,-.39,0,l,.29,.232);box(a,mint,0,-.28,0,l,.048,.24);
   box(a,'#3c852f',0,.002,.0,l,.005,.43);
  }
 }
 let b,oben=false,letzteZeit,folgen=true,rotor=false;
 // Viele wiederkehrende Teile werden mit einem einzigen Zeichenaufruf pro Material gezeichnet.
 function buendeln(){
  brett.updateMatrixWorld(true);
  const alle=new Map();
  brett.traverse(m=>{
   if(!m.isMesh||m.material.transparent||![quader,rohr,rund].includes(m.geometry))return;
   const k=m.geometry.id+'-'+m.material.id;
   if(!alle.has(k))alle.set(k,[]);
   alle.get(k).push(m);
  });
  for(const teile of alle.values()){
   if(teile.length<2)continue;
   const m=teile[0],gruppe=new T.InstancedMesh(m.geometry,m.material,teile.length);
   teile.forEach((teil,i)=>{gruppe.setMatrixAt(i,teil.matrixWorld);teil.parent.remove(teil)});
   gruppe.castShadow=true;brett.add(gruppe);
  }
 }
 function bauen(bahn){
  if(b===bahn){groesse();return}
  b=bahn;folgen=true;
  fahnenzahl.fillStyle='#ca173a';fahnenzahl.fillRect(0,0,128,80);
  fahnenzahl.textAlign='center';fahnenzahl.fillStyle='white';fahnenzahl.font='bold 66px sans-serif';
  fahnenzahl.fillText(b.nr+1,65,64);nummer.needsUpdate=true;
  brett.children.forEach(m=>{if(m.isInstancedMesh)m.dispose()});brett.clear();rad.clear();rotor=false;
  neu.splice(0).forEach(g=>g.dispose());
  boden(b);for(const w of b.rand)bande(...w);
  const [x,z]=b.ziel;fahne.position.set(x,hoehe(b,x,z)+.013,z);
  zyl(brett,weiss,x,fahne.position.y,z,.369,.028);
  zyl(brett,schwarz,x,fahne.position.y+.017,z,.334,.027);
  for(const [typ,a,c,r,h] of b.teile){
   if(typ==='b'){bande(a,c,r,h,true);continue}
   if(typ==='wasser'||typ==='sand'){
    const wasser=typ==='wasser';
    oval(brett,wasser?'#00b7d5':'#edbe74',a,.015,c,r,.024,h);
    for(let j=0;j<17;j++)oval(brett,wasser?'#b1fffb':'#c48650',a+Math.sin(8*j)*r*.63,.039,c+Math.cos(3*j)*h*.72,wasser?.115:.038,.007,.012);
   }
   if(typ==='pilz'||typ==='tor'){
    oval(brett,schatten,a-.12,.015,c+.11,r+.12,.013,r+.03);
    const pilz=typ==='pilz';
    zyl(brett,pilz?rot:'#411a7e',a,pilz?.28:.03,c,r,pilz?.56:.06);
    for(const y of pilz?[.18,.44]:[.07])mesh(brett,eigen(new T.TorusGeometry(r,.052,7,32)),pilz?weiss:'#ff8bff',a,y,c).rotation.x=pi/2;
    if(pilz)for(let k=0;k<2;k++)box(brett,weiss,a,.565,c,.15,.027,r*1.25).rotation.y=k*pi/2;
   }
   if(typ==='rampe'||typ==='schub'){
    const g=gruppe(brett,a,typ==='rampe'?.24:.02,c);g.rotation.x=typ==='rampe'?.285:0;
    box(g,typ==='rampe'?gold:'#16aa87',0,0,0,2*r,.07,2*h);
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
    const m=typ==='muehle';
    for(const d of [-1,1]){
     const X=a+d*1.07;
     oval(brett,schatten,X-.21,.01,c+.14,.74,.01,.5);
     zyl(brett,m?'#fbdeb3':'#99a7c4',X,.76,c,.402,1.52);
     for(const y of [.14,.84,1.5])zyl(brett,holz,X,y,c,.425,.087);
     mesh(brett,eigen(new T.ConeGeometry(.59,.82,8)),m?rot:'#434677',X,1.95,c);
     box(brett,dunkel,X,1.17,c+.39,.23,.37,.04);
    }
    box(brett,holz,a,1.34,c,1.75,.36,.6);
    if(m){
     rotor=true;rad.position.set(a,2.03,c+.63);oval(rad,gold,0,0,.07,.19,.19,.19);
     for(let j=0;j<4;j++){
      const g=gruppe(rad);g.rotation.z=j*pi/2;
      box(g,holz,0,.72,0,.095,1.47,.084);
      box(g,weiss,.158,.935,0,.25,1.04,.052);
      box(g,rot,.158,1.38,.035,.25,.142,.04);
     }
    }
   }
  }
  for(const d of [-1,1])for(const j of [1,b.profil.length-2]){
   const [z,l,r]=b.profil[j],x=(d<0?l:r)+d*.39;
   const beet=gruppe(brett,x,-.1,z);
   zyl(beet,dunkel,0,-.09,0,.59,.42);
   zyl(beet,gold,0,.11,0,.602,.065);
   zyl(beet,'#206446',0,.18,0,.57,.11);
   for(let k=0;k<10;k++){
    const a=k*2.4,X=Math.cos(a)*.38,Z=Math.sin(a)*.38;
    oval(beet,'#398743',X,.28,Z,.2,.18,.2);
    oval(beet,[rot,weiss,gold][(k+b.nr)%3],X,.42+.044*(k%3),Z,.085,.087,.085);
   }
   if(j===1){
    zyl(beet,holz,0,.74,0,.112,1.16);
    for(let k=0;k<3;k++)oval(beet,['#167559','#268c52','#89bb44'][k],0,.99+.34*k,0,.49-k*.105,.62,.49-k*.105);
   }
  }
  buendeln();
  groesse();
 }
 function groesse(){
  const w=feld.clientWidth||1,h=feld.clientHeight||1;
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.6,Math.sqrt(1150000/(w*h))));
  renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();
 }
 function vorschau(pos,aim){
  const k=schlag(b,pos,...aim),liste=[];
  let x=k.x,z=k.z,y=0;
  while(!k.fertig&&liste.length<27){
   tick(b,k);if(k.wasser||k.tunnel)break;
   if(Math.hypot(k.x-x,k.z-z,k.y-y)>.245){x=k.x;z=k.z;y=k.y;liste.push([x,hoehe(b,x,z)+y+.12,z])}
  }
  return liste;
 }
 let cx=0,cz=0,letzterZug=-1,ruhe=0;
 function male(t,stand,ball,pfad,effekte,spuren,aim,zug,zeit){
  const i=stand.wer,p=stand.balls[i],[x,z]=p.pos,jetzt=performance.now();
  const dt=Math.min(.1,(jetzt-(letzteZeit||jetzt))/1000);letzteZeit=jetzt;
  const vx=ball?.x??x,vz=ball?.z??z;
  if(folgen||letzterZug!==i||!ball){cx=vx;cz=vz;folgen=false}
  letzterZug=i;
  const langsam=1-Math.exp(-7*dt);
  cx+=(vx-cx)*langsam;cz+=(vz-cz)*langsam;
  const breite=cam.aspect;
  if(oben){
   rad.visible=true;
   cam.position.set(0,Math.max(16.4,7.7/breite),4.3);cam.lookAt(0,0,0);
  }else{
   const weit=Math.max(1,Math.min(1.7,.55/breite));
   const f=ball?Math.min(1,Math.max(0,zeit*2.2)):0;
   cam.position.set(cx*.95,(3.72+.93*f)*weit+hoehe(b,cx,cz),cz+4.88*weit);
   cam.rotation.set(-.465-.109*f,0,0);
   // Nach dem Tor bleiben die Flügel hinter der Kameraansicht.
   rad.visible=!rotor||vz>rad.position.z-.46;
   if(rotor&&vz<rad.position.z-.46&&vz>rad.position.z-3.1){
    cam.position.y+=1.9;cam.rotation.x-=.21;
   }
  }
  if(rotor)rad.rotation.z=-t*.00092;
  tuch.rotation.y=.22*Math.sin(t*.0025);
  figur.visible=!p.aus&&(!ball||zeit<.63);
  figur.position.set(x,hoehe(b,x,z),z);figur.rotation.y=-aim[0];
  jacke.color.set(['#10ac9b','#ff742e','#2696f0','#a248e0'][i]);
  const kraft=aim[1]/100;
  const swing=ball?(zeit<0?Math.min(1,-zeit/.135):-Math.sin(Math.min(1,zeit/.55)*pi)):zug;
  arm.rotation.x=-swing*(.26+kraft*.81);
  koerper.rotation.y=swing*kraft*.16;
  kopf.rotation.z=-.22+Math.sin(t*.003)*.024;
  kopf.rotation.y=.44+.08*Math.sin(t*.002);
  if(!ball&&effekte.length>14)ruhe=jetzt;
  if(!ball&&jetzt-ruhe<600)figur.position.y+=.17*Math.sin((jetzt-ruhe)*pi/600);
  for(let j=0;j<4;j++){
   const k=kugeln[j],s=stand.balls[j];k.visible=!!s&&!s.aus;
   if(!k.visible)continue;
   const [a,c]=s.pos;
   if(j!==i&&Math.hypot(a-vx,c-vz)<.39)k.visible=false;
   if(j===i)k.position.set(vx,hoehe(b,vx,vz)+.175+(ball?.y||0),vz);
   else k.position.set(a,hoehe(b,a,c)+.175,c);
  }
  marke.visible=!p.aus&&!ball;marke.position.set(vx,hoehe(b,vx,vz)+.028,vz);
  marke.scale.setScalar(1+zug*kraft*.74+.038*Math.cos(t*.006));
  schattenBall.visible=!p.aus;schattenBall.position.set(vx,hoehe(b,vx,vz)+.018,vz);
  punkte.forEach((m,j)=>{
   m.visible=!!pfad[j];if(!m.visible)return;
   m.position.set(...pfad[j]);m.scale.setScalar(.046+.012*Math.sin(t*.009-j*.64));
  });
  spur.forEach((m,j)=>{const k=spuren[j];m.visible=!!k;if(k){m.position.set(k[0],k[2]+hoehe(b,k[0],k[1]),k[1]);m.scale.setScalar(.014+j*.011)}});
  sterne.forEach((m,j)=>{
   const k=effekte[j];m.visible=!!k;if(!k)return;
   const a=(t-k.t)/800;m.material=material(k.c);m.rotation.set(a*8,j,a*12);
   m.position.set(k.x+k.vx*a,hoehe(b,k.x,k.z)+.16+k.h*a*(1-a),k.z+k.vz*a);
  });
  renderer.render(welt,cam);
 }
 return {software,bauen,vorschau,male,kamera(){oben=!oben;return oben}};
}
