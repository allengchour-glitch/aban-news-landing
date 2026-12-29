// Farben der Bewohner und kantige Silhouetten wie in Feuerhain.
const farben=[
 ['#c58359','#392520','#197c7b'],
 ['#915941','#281f21','#e97a46'],
 ['#ffcc9e','#8b4826','#416689'],
 ['#f1bb8a','#614133','#8f526c']
];
export function bewohner({T,gruppe,box,stange,schatten,oval,quader},eltern,index,golf=false){
 const wurzel=gruppe(eltern),figur=gruppe(wurzel),rumpf=gruppe(figur,0,.71,0),kopf=gruppe(rumpf,.06,.89,0);
 const arm=gruppe(rumpf,.12,.49,0),schritte=[],haende=[];
 const [haut,haar,hemd]=farben[index%4],leder='#684029',sohle='#382822',leinen='#ffedc0',hose='#554239';
 const kleid=golf?new T.MeshLambertMaterial({color:hemd}):hemd;
 const gesicht=golf?new T.MeshLambertMaterial({color:haut}):haut;
 const frisur=golf?new T.MeshLambertMaterial({color:haar}):haar;
 oval(figur,schatten,-.07,.006,.045,.44,.008,.35);
 for(const d of [-1,1]){
  const bein=gruppe(figur,golf?d*.065:0,.75,d*(golf?.226:.16));
  schritte.push(bein);
  box(bein,hose,0,-.19,0,.224,.38,.235);
  box(bein,gesicht,.006,-.442,0,.172,.25,.173);
  box(bein,leder,0,-.59,0,.197,.19,.203);
  box(bein,sohle,.038,-.695,0,.284,.105,.211);
  box(bein,'#b17943',0,-.527,0,.203,.048,.214);
  // Gesicht zeigt in lokaler +X-Richtung.
  box(kopf,gesicht,-.01,-.015,d*.262,.135,.141,.071);
  box(kopf,'#301f20',.257,.018,d*.116,.021,.069,.042);
  box(kopf,frisur,.255,.081,d*.12,.022,.026,.091);
  box(kopf,frisur,.034,.16,d*.25,.325,.169,.058);
  box(kopf,frisur,-.086,.035,d*.251,.161,.184,.052);
  const hand=gruppe(arm,0,0,d*.266);
  haende.push(hand);
  if(golf){
   box(hand,kleid,.046,-.089,0,.187,.224,.177).rotation.z=.35;
   stange(hand,.077,-.148,0,.182,-.342,-d*.135,.082,gesicht);
   stange(hand,.182,-.342,-d*.135,.27,-.415,-d*.228,.074,leder);
   box(hand,gesicht,.267,-.424,-d*.228,.156,.152,.14);
  }else{
   box(hand,kleid,0,-.12,0,.176,.254,.168);
   box(hand,gesicht,0,-.354,0,.142,.252,.14);
   box(hand,leder,0,-.447,0,.156,.067,.161);
   box(hand,gesicht,0,-.547,0,.153,.13,.145);
  }
 }
 box(rumpf,kleid,0,.255,0,.345,.542,.457);
 box(rumpf,leder,0,.068,0,.37,.084,.47);
 box(rumpf,'#dda147',.194,.067,0,.022,.072,.096);
 box(rumpf,leinen,0,.524,0,.371,.076,.466);
 box(rumpf,gesicht,0,.593,0,.213,.19,.226);
 box(rumpf,leinen,.175,.378,.02,.019,.191,.054).rotation.x=.75;
 box(rumpf,leder,-.181,.308,0,.031,.524,.084).rotation.x=.65;
 box(rumpf,'#aa6233',-.245,.224,.11,.147,.237,.224);
 box(rumpf,leder,-.322,.271,.11,.03,.1,.24);
 box(rumpf,'#ffcb6d',-.34,.229,.11,.024,.059,.061);
 box(kopf,gesicht,.008,0,0,.488,.494,.489);
 box(kopf,gesicht,.269,-.047,0,.071,.065,.065);
 box(kopf,'#884631',.256,-.142,0,.017,.023,.079);
 box(kopf,frisur,-.022,.239,0,.54,.158,.556);
 box(kopf,frisur,-.211,.068,0,.158,.379,.527);
 for(let j=0;j<5;j++){
  box(kopf,frisur,.174,.223,.206-j*.104,.219,.151+.08*Math.sin(j+1),.106);
  box(kopf,frisur,-.141+j*.063,.317,.071,.112,.063+.026*(j%3),.332);
 }
 box(kopf,kleid,-.026,.187,0,.567,.054,.584);
 box(kopf,leinen,-.042,.186,.294,.089,.072,.017);
 if(index%2)box(kopf,frisur,-.323,-.018,0,.171,.357,.22).rotation.z=-.29;
 if(golf){
  figur.position.x=-1.02;
  stange(arm,.21,-.351,.038,.90,-1.066,.223,.024,'#b4c5c1');
  stange(arm,.166,-.304,.038,.36,-.51,.086,.044,sohle);
  box(arm,'#34444e',.9,-1.085,.251,.43,.147,.115);
  box(arm,'#f1bd76',.9,-1.051,.185,.408,.083,.029);
 }
 // Pro Gelenk eine Instanzgruppe. Farben nur beim Spielerwechsel aktualisieren.
 const gruppen=[];
 if(golf){
  const stoff=new T.MeshLambertMaterial();
  for(const teil of [kopf,rumpf,arm,...schritte,...haende]){
   const teile=teil.children.filter(m=>m.geometry===quader);
   const inst=new T.InstancedMesh(quader,stoff,teile.length);
   teile.forEach((m,j)=>{m.updateMatrix();inst.setMatrixAt(j,m.matrix);teil.remove(m)});
   inst.castShadow=true;teil.add(inst);
   gruppen.push([inst,teile.map(m=>m.material.color)]);
  }
 }
 let zuletzt=-1;
 return {wurzel,rumpf,kopf,arm,schritte,haende,wechsel(i){
  if(i===zuletzt)return;zuletzt=i;
  const [h,f,k]=farben[i];gesicht.color.set(h);frisur.color.set(f);kleid.color.set(k);
  for(const [inst,palette] of gruppen){
   palette.forEach((farbe,j)=>inst.setColorAt(j,farbe));inst.instanceColor.needsUpdate=true;
  }
 }};
}

// Ein lokaler Wiesenstreifen verbindet jede Bahn mit der dahinter laufenden Simulation.
export function siedlung(werkzeug){
 const {T,gruppe,mesh}=werkzeug;
 const fels=new T.DodecahedronGeometry(1),laub=new T.IcosahedronGeometry(1,0);
 const pal=['#758541','#858f43','#526d39','#9fa247','#485d2c','#955b35','#645743','#b5a28b','#899093','#e9ab5b','#f4dfa6','#ac5631'];
 const g=gruppe(),feuer=gruppe(g,2.1,.01,-8.22),leute=[];
 const zufall=(()=>{let seed=416;return ()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)})();
 const stoff=new T.MeshLambertMaterial();
 const objekte=new Map();
 function teil(geo,c,x,y,z,w,h,d,ry=0,rz=0,rx=0){
  const a=new T.Object3D();a.position.set(x,y,z);a.scale.set(w,h,d);a.rotation.set(rx,ry,rz);a.updateMatrix();
  if(!objekte.has(geo))objekte.set(geo,[]);
  objekte.get(geo).push([a.matrix,new T.Color(c)]);
 }
 const balken=(...a)=>teil(werkzeug.quader,...a);
 const erde=document.createElement('canvas');erde.width=erde.height=768;
 const c=erde.getContext('2d');
 c.fillStyle='#768045';c.fillRect(0,0,768,768);
 for(let n=0;n<3400;n++){
  c.fillStyle=['#bfad6844','#415e3833','#93835155'][n%3];
  c.beginPath();c.arc(zufall()*768,zufall()*768,2+zufall()*19,0,7);c.fill();
 }
 c.strokeStyle='#b39568';c.lineWidth=42;c.lineJoin='round';
 c.beginPath();c.roundRect(190,92,386,583,67);c.stroke();
 for(let i=0;i<99000;i++){
  c.fillStyle=i%3?'#f5e2922b':'#33251537';c.fillRect(zufall()*768,zufall()*768,1+zufall()*3,1+zufall()*2);
 }
 const karte=new T.CanvasTexture(erde);
 const flur=mesh(g,new T.PlaneGeometry(16,20),new T.MeshLambertMaterial({map:karte}),0,-.075,0);
 flur.rotation.x=-Math.PI/2;flur.receiveShadow=true;
 // Weicher Übergang am Stadtrand statt einer rechteckigen Plattform.
 const maske=document.createElement('canvas');maske.width=maske.height=256;
 const m=maske.getContext('2d');
 for(let i=0;i<26;i++){m.fillStyle='rgb('+[i*10,i*10,i*10].join(',')+')';m.fillRect(i,i,256-2*i,256-2*i)}
 flur.material.alphaMap=new T.CanvasTexture(maske);flur.material.transparent=true;flur.material.depthWrite=false;flur.renderOrder=-2;
 function baum(x,z,s){
  balken('#65412d',x,.7*s,z,.21*s,1.54*s,.207*s,.45,.07);
  for(let i=0;i<13;i++){
   const a=i*2.4,l=s*(.15+zufall()*.59);
   teil(laub,pal[i%5],x+Math.cos(a)*l,(1.45+zufall()*.92)*s,z+Math.sin(a)*l,.55*s,.63*s,.53*s,a,.58);
  }
 }
 for(const d of [-1,1]){
  baum(d*4.96,-4.62,.79);
  baum(d*5.09,-6.9,.63);
  for(let j=0;j<7;j++){
   const z=-7.8+j*2.53;
   if(j%2===0)baum(d*(5.48+zufall()*.36),z,.78+zufall()*.45);
   for(let k=0;k<4;k++)teil(fels,pal[6+k%3],d*(4.81+zufall()*.59),.035,z+zufall(),.22,.135+zufall()*.19,.21,z+k,.12);
  }
  for(let j=0;j<12;j++){
   const z=-6.6+j*1.2;
   balken('#6e472b',d*4.8,.25,z,.123,.68,.123,.16);
   if(j!==11&&j%4!==2)for(const y of [.19,.43])balken('#af7943',d*4.8,y,z+.6,.083,.09,1.27);
  }
  for(let j=0;j<9;j++){
   const z=-6.6+j*.56,x=d*(3.43+.12*zufall());
   teil(fels,pal[j%3+6],x,.05,z,.084+zufall()*.12,.072+zufall()*.105,.13,j);
  }
  for(let j=0;j<185;j++){
   const x=d*(3.58+zufall()*2.43),z=zufall()*15.8-7.9;
   if(Math.abs(x)>3.81&&Math.abs(x)<4.45)continue;
   for(let k=0;k<3;k++)teil(werkzeug.halm,pal[(j+k)%5],x,.045,z,.038,.11+zufall()*.19,.032,k*.9,k*.48-.48);
   if(j%3===0)teil(laub,pal[9+j%3],x,.182,z,.057,.052,.061);
  }
 }
 const wiese=new Map([...objekte].map(([geo,teile])=>[geo,teile.length])),bauten=[];
 // Feuerhain mit Tuchdach, Vorratskisten und einer kleinen Feuerstelle.
 for(const d of [-1,1]){
  const x=-2.1+d*.81;
  for(const z of [-8.95,-7.56])balken('#644425',x,.63,z,.12,1.45,.12,.18);
  for(let i=0;i<9;i++)balken(['#ac6837','#ca8f54','#ebbf7a'][i%3],-2.1+d*.64,1.51,-9.33+i*.24,1.65,.135,.255,0,-d*.59);
  for(let i=0;i<3;i++)balken('#825239',-2.1+d*.78,.19+i*.23,-8.34,.19,.212,1.49);
 }
 balken('#794529',-2.1,1.99,-8.36,.18,.19,2.36);
 for(let i=0;i<9;i++){
  const x=-2.78+.17*i;
  balken('#ae7840',x,.63,-9.04,.176,1.4,.084);
  balken('#d69a57',x,1.27,-7.39,.177,.31+.137*zufall(),.085);
 }
 for(const x of [-3.22,-2.76,-1.37]){
  balken('#995627',x,.175,-7.41,.392,.434,.41);
  for(const y of [.074,.32])balken('#dc9a50',x,y,-7.41,.412,.061,.427);
 }
 for(let i=0;i<3;i++)balken('#5b3626',2.1,.128,-8.22,.81,.125,.112,i*1.05);

 for(let j=0;j<11;j++){
  const a=j*6.283/11;
  teil(fels,pal[6+j%3],2.1+.49*Math.cos(a),.064,-8.22+.46*Math.sin(a),.183,.15,.168,a);
 }
 for(let i=0;i<5;i++)mesh(feuer,laub,i%2?'#ffb320':'#e8541a',.12*Math.sin(i*2),.26,.12*Math.cos(i*2),.14,.31,.156);
 for(const [geo,teile] of objekte){
  const inst=new T.InstancedMesh(geo,stoff,teile.length);
  teile.forEach(([matrix,farbe],i)=>{inst.setMatrixAt(i,matrix);inst.setColorAt(i,farbe)});
  inst.castShadow=true;inst.receiveShadow=true;g.add(inst);
  bauten.push([inst,wiese.get(geo)||0,teile.length]);
 }
 for(let j=0;j<4;j++){
  const mensch=bewohner(werkzeug,g,j);

  mensch.wurzel.scale.setScalar(.73);leute.push(mensch);
 }
 // Alle Bewohner teilen sich einen Würfelsatz. Die Gelenke bleiben beweglich.
 const teile=[];
 for(const {wurzel} of leute)wurzel.traverse(m=>{
  if(m.geometry===werkzeug.quader){teile.push(m);m.visible=false}
 });
 const menge=new T.InstancedMesh(werkzeug.quader,stoff,teile.length);
 teile.forEach((m,i)=>menge.setColorAt(i,m.material.color));
 menge.frustumCulled=false;menge.castShadow=true;g.add(menge);
 let thema,naechsteBewegung=0;
 return function leben(t,platz){
  g.visible=!platz.tropen&&!platz.titel;if(!g.visible)return;
  const n=platz.cup?platz.nr:-1;
  if(n!==thema){
   thema=n;naechsteBewegung=0;feuer.visible=n<1;
   for(const [inst,frei,gesamt] of bauten)inst.count=n<1?gesamt:frei;
   flur.material.color.set(n===1?'#b5eeff':n===2?'#7168be':'#ffffff');
   stoff.color.set(n===1?'#a6ddff':n===2?'#8e80bd':'#ffffff');
  }
  if(t<naechsteBewegung)return;
  naechsteBewegung=t+33;
  const u=t*.001;
  feuer.scale.y=1+.15*Math.sin(14*u)+.08*Math.cos(31*u);
  leute.forEach(({wurzel,kopf,schritte,haende},i)=>{
   const d=i%2?1:-1,f=u*.28+i*2.3;
   const geht=i<2,weg=geht?(n===0?2.97+1.09*Math.sin(f):4.4*Math.sin(f)):i===2?-7.62:-7.91;
   wurzel.position.set(geht?d*(n>0?4.48:4.07):i===2?-.72:n>0?.81:3.06,.001,weg);
   wurzel.rotation.y=geht?-1.57*Math.tanh(7*Math.cos(f)):i===2?-.78:-2.05;
   kopf.rotation.y=Math.sin(f)*.32;
   const schritt=geht?.51*Math.cos(7*u+i)*Math.cos(f):0;
   schritte[0].rotation.z=schritt;schritte[1].rotation.z=-schritt;
   haende[0].rotation.z=-schritt;haende[1].rotation.z=schritt;
  });
  for(const {wurzel} of leute)wurzel.updateMatrixWorld(true);
  teile.forEach((m,i)=>menge.setMatrixAt(i,m.matrixWorld));
  menge.instanceMatrix.needsUpdate=true;
 };
}
