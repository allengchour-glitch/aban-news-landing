import {golfer} from './golfer.mjs?v=5c70c4524f8f';

// Die Allee verbindet jeweils zwei Abschläge. Nur sichtbare Schilder zeichnen.
export function parkSzene(werkzeug,renderer,buendeln,titel,bezirke){
 const {T,gruppe,box,oval,zyl,stange}=werkzeug;
 const scene=new T.Scene(),boden=gruppe(scene),kamera=new T.OrthographicCamera(-7,7,10,-10,.1,100);
 scene.background=new T.Color('#79cfd1');
 const himmel=new T.HemisphereLight(0xfff7db,0x9794a3,.68);scene.add(himmel);
 const sonne=new T.DirectionalLight(0xffdfac,.47);sonne.position.set(6,9,3);scene.add(sonne);
 const creme='#fff3cd',tanne='#115953',holz='#8e4936',stein='#364061',honig='#ffbc42';
 const farben=['#e76342','#3367a2','#4387b3','#dc6688','#765cc8','#ab3e2b','#384897','#047d79','#c0544a','#da5481','#406b9e','#863ed1'];
 const B=(...a)=>box(boden,...a),O=(...a)=>oval(boden,...a);
 B('#74b878',0,-.33,-.22,145,.62,36);
 for(let j=-3;j<=3;j++){
  if(!j)continue;
  const z=j*6;
  for(const d of [-1,1]){
   const x=d*2.43;
   B('#745449',x,.18,z,.58,.31,2.41);
   B('#ffcc87',x,.34,z,.62,.09,2.47);
   for(let n=-4;n<=4;n++){
    const f=z+n*.25;
    O(n%2?'#227351':'#53a442',x,.48,f,.36,.31,.24);
    O([honig,creme,'#ff6767'][Math.abs(n)%3],x+.11*Math.sin(n),.77,f,.116,.11,.113);
   }
   zyl(boden,stein,x,1.18,z,.064,2.32);
   B('#ffdf86',x,2.26,z,.27,.42,.27);
   B(stein,x,2.53,z,.51,.12,.5);
   O(stein,x,2.63,z,.21,.17,.22);
   B('#234756',x-d*.32,1.63,z,.53,.89,.081);
   B(honig,x-d*.32,1.61,z+.05,.21,.21,.036).rotation.z=.785;
  }
 }
 for(const d of [-1,1]){
  for(let n=-19;n<=19;n++)B('#f2c67f',d*1.86,.028,n,.055,.009,.99);
 }
 B('#ffdfac',0,-.04,0,5.2,.08,43);
 for(let i=-20;i<=20;i++){
  for(let k=-2;k<=2;k++){
   B(['#deb78d','#e7c49d','#e4bd94'][Math.abs(i+k)%3],.84*k,.004,i,.82,.012,.98);
   if(k===0&&i%3===0)B(creme,0,.019,i,.23,.009,.23).rotation.y=.785;
  }
  for(const d of [-1,1]){
   B(creme,d*2.39,.009,i,.31,.021,.9);
   if(Math.abs(i)>18){
    const x=d*(9.1+.8*Math.cos(i)),h=1.6+.44*Math.sin(i);
    O('#479570',x,-.06,i,1.4,.16,1.52);
    zyl(boden,holz,x,.6,i,.16,1.34);
    for(let k=0;k<3;k++)O(k===2?'#83c958':k?'#3f9e64':tanne,x,h*(.54+k*.32),i,1.12-.21*k,.96,1.12-.21*k);
   }
  }
 }
 const schilder=[];
 function schild(text,x,y,z,c,breite=4.2){
  const cv=document.createElement('canvas');cv.width=384;cv.height=88;
  const g=cv.getContext('2d');g.fillStyle=creme;g.beginPath();g.roundRect(0,0,384,88,26);g.fill();
  g.fillStyle=c;g.beginPath();g.roundRect(5,5,374,78,22);g.fill();
  g.fillStyle='white';g.font='bold 42px system-ui';g.textAlign='center';g.fillText(text,192,59,352);
  const m=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(cv),transparent:true,depthTest:false}));
  m.scale.set(breite,breite*88/384,1);m.position.set(x,y,z);m.renderOrder=2;scene.add(m);schilder.push(m);
 }
 // Eine Textur pro Tal. Die Miniaturen verwenden die Kollisionspläne der echten Bahnen.
 const taeler=[],lichter=[],laternen=new T.MeshBasicMaterial({color:0xffec91});
 const wiese=['#56936c','#679186','#92b6aa','#819b64','#324875','#813d39','#50518b','#44af9c','#749471','#729459','#a2cfde','#373774'];
 for(let i=0;i<bezirke.length;i++){
  const d=i%2?1:-1,z=15-6*Math.floor(i/2),c=farben[i],liste=bezirke[i],laenge=liste.length*3.5;
  const tal=gruppe(scene);taeler.push({tal,d,z});
  const cv=document.createElement('canvas');cv.width=liste.length*108;cv.height=192;
  const g=cv.getContext('2d');
  g.scale(cv.width/laenge,32);
  g.fillStyle=wiese[i];g.fillRect(0,0,laenge,6);
  g.fillStyle='#183f5555';g.fillRect(0,2.18,laenge,2.15);
  g.fillStyle=i===11?'#405593':'#d7b58b';g.fillRect(0,2.25,laenge,1.95);
  for(let k=0;k<liste.length*5;k++){
   g.fillStyle=k%2?'#fff1ca49':'#fffbe12e';g.fillRect(.7*k,2.38,.67,1.68);
   g.fillStyle='#fff4d9';g.fillRect(.7*k,3.2,.42,.06);
  }
  liste.forEach((b,j)=>{
   const x=d*(4.5+j*3.5),u=1.75+3.5*(d>0?j:liste.length-1-j),v=j%2?5.05:1.07;
   const zz=z+v-3.22,scale=2.68/(b.profil.at(-1)[0]-b.profil[0][0]);
   g.save();g.translate(u,v);g.scale(scale,.19);g.rotate(Math.PI/2);
   g.beginPath();
   for(const [a,l] of b.profil)g.lineTo(l,a);
   for(const [a,,r] of [...b.profil].reverse())g.lineTo(r,a);
   g.closePath();g.strokeStyle='#203d44';g.lineWidth=1.25;g.stroke();
   g.strokeStyle='#ffdfa3';g.lineWidth=.72;g.stroke();g.fillStyle=i===10?'#cbffff':'#85d860';g.fill();
   g.clip();
   for(const [art,a,h,w,r] of b.teile){
    g.beginPath();
    if(art==='b'){g.moveTo(a,h);g.lineTo(w,r);g.lineWidth=.42;g.strokeStyle='#643233';g.stroke();continue}
    g.fillStyle=({wasser:'#2798d9',sand:'#ffda83',eis:'#cef8ff',tor:'#9f3fee',pilz:'#e34744'})[art]||'#ff9044';
    g.ellipse(a,h,Math.abs(w)||.4,Math.abs(r)||.4,0,0,Math.PI*2);g.fill();
   }
   g.restore();
   const fx=x-b.ziel[1]*scale,fz=zz+b.ziel[0]*.19;
   zyl(tal,stein,fx,.075,fz,.105,.05);
   zyl(tal,creme,fx,.47,fz,.026,.81);box(tal,c,fx+.19,.762,fz,.39,.24,.042);
   const q=j%2?4.1:2.33;
   g.fillStyle='#123c43';g.beginPath();g.arc(u,q,.45,0,Math.PI*2);g.fill();
   g.fillStyle='#fff9cc';g.font='bold 0.56px sans-serif';g.textAlign='center';g.fillText(String(j+1),u,q+.2);
   const tx=x+1.45*d,tz=z+(j%2?-1.82:1.8);
   oval(tal,'#264f50',tx,.04,tz,.72,.055,.61);
   zyl(tal,holz,tx,.62,tz,.1,1.18);
   if([1,2,8,10].includes(i)){
    for(let k=0;k<3;k++){
     const r=.66-k*.126;
     oval(tal,tanne,tx,.86+k*.45,tz,r,.76,r);
     oval(tal,creme,tx,1.08+k*.45,tz,r*.86,.58,r*.86);
    }
   }else if([4,6,11].includes(i)){
    box(tal,stein,tx,.82,tz,.76,1.67,.76);
    for(let k=0;k<4;k++)box(tal,k%2?honig:'#63e6ff',tx,.39+k*.41,tz,.79,.11,.79);
   }else if(i===7){
    for(let k=0;k<6;k++)oval(tal,k%2?'#0a9556':'#77c858',tx+.43*Math.sin(k),1.36,tz+.43*Math.cos(k),.24,.19,.68).rotation.y=k;
   }else{
    for(let k=0;k<4;k++)oval(tal,i===5?'#ec6541':i===9||i===3?k%2?'#fa88ab':'#ffd0e4':k%2?'#9abe47':'#3fa26b',tx+.33*Math.sin(k*1.57),1.17+.21*k,tz+.33*Math.cos(k*1.57),.56,.58,.61);
   }
   for(let k=0;k<7;k++){
    const a=tx+.54*Math.sin(k*4),h=tz+.44*Math.cos(k*4);
    oval(tal,k%2?honig:creme,a,.17,h,.09,.13,.1);
   }
   if(j%2===0){
    zyl(tal,stein,tx,.78,z-1.02,.046,1.46);
    lichter.push([tx,1.58,z-1.02]);
   }
  });
  const map=new T.CanvasTexture(cv);map.anisotropy=2;
  const weg=new T.Mesh(new T.PlaneGeometry(laenge,6),new T.MeshLambertMaterial({map}));
  weg.rotation.x=-Math.PI/2;weg.position.set(d*(2.75+laenge/2),.036,z-.22);tal.add(weg);
  box(tal,wiese[i],d*(2.75+laenge/2),-.34,z-.22,laenge,.72,5.98);
  // Die Asphaltdecke muss über dem Unterbau bleiben.
  weg.position.y=.055;
  box(tal,creme,d*2.64,.03,z,.29,.055,1.83);
  for(const k of [-1,1]){
   const a=2.93*d;
   box(tal,holz,a,.82,z+1.19*k,.18,1.6,.2);
   box(tal,c,a,1.68,z+1.19*k,.42,.18,.44);
   oval(tal,creme,a,1.89,z+1.19*k,.14,.18,.14);
  }
  schild(titel[i],d*4.57,1.64,z-2.67,'#163f45',4.36);
  buendeln(tal);
 }
 const lampen=new T.InstancedMesh(new T.SphereGeometry(.144,7,5),laternen,lichter.length);
 lichter.forEach(([x,y,z],i)=>lampen.setMatrixAt(i,new T.Matrix4().makeTranslation(x,y,z)));
 scene.add(lampen);
 // Alle Lichtkegel teilen sich eine einzige weiche Textur und einen Draw Call.
 const glanz=document.createElement('canvas');glanz.width=glanz.height=64;
 const pinsel=glanz.getContext('2d'),verlauf=pinsel.createRadialGradient(32,32,0,32,32,32);
 verlauf.addColorStop(0,'#ffe095');verlauf.addColorStop(.46,'#ffb63a66');verlauf.addColorStop(1,'#ffaf2800');
 pinsel.fillStyle=verlauf;pinsel.fillRect(0,0,64,64);
 const lichte=new T.MeshBasicMaterial({map:new T.CanvasTexture(glanz),transparent:true,blending:T.AdditiveBlending,depthWrite:false});
 for(let j=-3;j<=3;j++)if(j)for(const d of [-1,1])lichter.push([d*1.85,0,j*6]);
 const lichtfeld=new T.InstancedMesh(new T.PlaneGeometry(4.3,4.3),lichte,lichter.length);
 lichter.forEach(([x,,z],i)=>lichtfeld.setMatrixAt(i,new T.Matrix4().makeRotationX(-Math.PI/2).setPosition(x,.098,z+.22)));
 scene.add(lichtfeld);
 // Clubhaus mit Veranda, Mansardendach und Übungsgrün.
 B(holz,0,1.26,-21,10,2.6,4.6);
 for(let i=-4;i<=4;i++){
  B(i===0?stein:'#8ddadc',i,1.25,-18.66,.83,i===0?2.49:1.3,.13);
  B(creme,i,1.27,-18.55,.055,1.3,.05);
 }
 for(const d of [-1,1]){
  B('#943743',d*2.65,3.26,-21,5.81,.33,5.82).rotation.z=-d*.3;
  B(creme,d*2.65,3.11,-21,5.85,.14,5.92).rotation.z=-d*.3;
 }
 schild('Clubhaus',0,2.85,-18.37,'#713338',5);
 B('#258a64',0,.018,19.65,8,.08,4.7);
 for(let j=-1;j<=1;j++){O(stein,j*2,.064,20,.23,.02,.23);zyl(boden,creme,j*2,.62,20,.032,1.15);B(honig,j*2+.27,1.1,20,.54,.34,.04)}
 schild('Training',0,1.62,20.8,tanne,3.5);
 // Hinter dem Wasserfall verläuft ein Steg quer durch den Park.
 for(const d of [-1,1]){
  for(let k=0;k<8;k++)B(k%2?'#c28756':'#dfaa72',d*(2.65+k*.51),.06,0,.48,.17,1.17);
  for(const j of [-1,1])O('#647487',d*6.25,.87,j*.76,.8,1.03,.54);
  B('#74eeef',d*6.25,1.29,0,.25,2.7,1.65);
  for(let j=0;j<11;j++)O('#c5ffff',d*(5.82+.36*Math.sin(j)),.25,.77*Math.cos(j*6.9),.4,.23,.34);
 }
 // Zuschauer am Clubhaus.
 for(let j=0;j<6;j++){
  const x=(j<3?-1:1)*(2.95+j%3*.87);
  zyl(boden,farben[j],x,.62,-17.96,.29,.84);
  O(j%2?'#a76346':'#ffc997',x,1.29,-17.96,.31,.34,.31);
  O(stein,x,1.49,-17.96,.34,.19,.35);
 }
 // Die Uferpromenade liegt jenseits des Trainingsgrüns.
 B('#42afbe',0,-.09,25,152,.15,16);
 for(let j=0;j<112;j++){
  const x=76*Math.sin(12.67*j),z=18+12*((j*.617)%1);
  B(j%3?'#7ddfe0':'#b7f7f1',x,.004,z,.38+j%6*.18,.012,.052);
 }
 for(const d of [-1,1]){
  for(let j=0;j<19;j++){
   const h=2+3.1*Math.abs(Math.sin(j*2.6)),x=d*(6+j*3.4);
   O('#416173',x,.5,-22,3.7,h,3.62);
   O('#e1f4ee',x,.5+h*.61,-22,2.26,h*.43,2.11);
  }
  for(let k=0;k<6;k++)B(k%2?'#b7734d':'#cb875f',d*1.18,.048,-17.05-.27*k,2.35,.081,.255);
  const x=d*1.57;
  zyl(boden,stein,x,.57,-17.68,.05,1.11);
  zyl(boden,creme,x,.65,-17.68,.46,.08);
  O('#d45244',x,1.61,-17.68,.89,.31,.89);
  zyl(boden,creme,x,1.88,-17.68,.09,.15);
 }
 const boot=gruppe(scene);
 oval(boot,holz,0,0,0,1.4,.36,.48);
 box(boot,creme,0,.19,0,2.23,.14,.72);
 zyl(boot,stein,.12,1.29,0,.034,2.31);
 for(let j=0;j<9;j++)box(boot,j%3?creme:'#f25449',.05-j*.061,2.27-.205*j,0,.18+.122*j,.215,.05);
 const korb=gruppe(scene);
 box(korb,holz,0,0,0,.85,.57,.78);
 for(const d of [-1,1])stange(korb,d*.32,.2,0,d*.72,1.64,0,.027,stein);
 for(let k=0;k<10;k++)oval(korb,k%2?creme:'#eb5041',.83*Math.sin(.628*k),2.65,.83*Math.cos(.628*k),.73,1.98,.73);
 const rad=gruppe(scene,-9,2.44,19.6);
 for(let j=0;j<10;j++){
  const a=j*.628,x=2.1*Math.sin(a),y=2.1*Math.cos(a);
  stange(rad,0,0,0,x,y,0,.051,creme);
  stange(rad,x,y,0,2.1*Math.sin(a+.628),2.1*Math.cos(a+.628),0,.075,stein);
  oval(rad,farben[j],x,y,0,.32,.35,.36);
 }
 for(const d of [-1,1])stange(boden,-9+d*1.15,.1,19.6,-9,2.44,19.6,.12,holz);
 const bahn=gruppe(scene);
 for(let j=0;j<4;j++){
  const x=1.94*j;
  box(bahn,j?honig:'#d53a3f',x,.54,0,1.85,.89,.86);
  box(bahn,stein,x,1.04,0,1.89,.14,.94);
  for(let k=-1;k<=1;k++)box(bahn,'#a4e6f4',x+.55*k,.71,0,.44,.36,.87);
 }
 for(const d of [-1,1])B(stein,d*38,.09,-18.07,65,.1,.64);
 for(const g of [boot,korb,rad,bahn]){
  const pos=g.position.clone();g.position.set(0,0,0);buendeln(g);g.position.copy(pos);
 }
 const spuren=new T.InstancedMesh(new T.BoxGeometry(.1,.018,.21),new T.MeshBasicMaterial({color:0x976947}),32);
 const stamp=new T.Object3D();scene.add(spuren);spuren.count=0;
 let spur=0,altX=0,altZ=0;
 buendeln(boden);
 const figuren=[0,1,2,3].map(i=>{
  const gruppeSpieler=gruppe(scene),figur=golfer(werkzeug,gruppeSpieler);figur.wechsel(i);
  const beine=figur.schritte[0];
  const gang={value:0};
  beine.material=beine.material.clone();
  beine.material.onBeforeCompile=shader=>{
   shader.uniforms.schritt=gang;
   shader.vertexShader='uniform float schritt;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
    #include <begin_vertex>
    float f=1.-smoothstep(.09,.66,position.y);
    transformed.x+=sign(position.z)*schritt*f;
    transformed.y+=max(0.,sign(position.z)*schritt)*f*.42;
   `);
  };
  const wagen=gruppe(gruppeSpieler);
  oval(gruppeSpieler,'#856857',-.07,-.077,.12,.56,.032,.42);
  box(wagen,farben[i],0,.34,0,1.35,.46,1.8);box(wagen,creme,0,1.99,0,1.49,.11,1.43);
  box(wagen,stein,0,.67,-.82,1.3,.14,.18);
  for(const d of [-1,1])box(wagen,creme,d*.42,.49,.92,.24,.16,.05);
  for(const d of [-1,1])for(const k of [-1,1]){
   zyl(wagen,stein,d*.69,.28,k*.61,.26,.19).rotation.z=Math.PI/2;
   stange(wagen,d*.61,.5,k*.8,d*.61,1.9,k*.8,.031,stein);
  }
  box(wagen,stein,0,.85,-.48,1.14,.58,.18);
  for(const d of [-1,1])box(wagen,'#ed4738',d*.42,.56,-.91,.21,.13,.06);
  const ring=new T.Mesh(new T.RingGeometry(.75,.85,36),new T.MeshBasicMaterial({color:0xffe265,side:T.DoubleSide}));
  ring.rotation.x=-Math.PI/2;ring.position.y=.042;gruppeSpieler.add(ring);
  return {gruppeSpieler,figur,wagen,ring,gang};
 });
 const strahl=new T.Raycaster(),ebene=new T.Plane(new T.Vector3(0,1,0),0);
 function ziel(x,y){
  strahl.setFromCamera({x,y},kamera);
  return strahl.ray.intersectPlane(ebene,new T.Vector3());
 }
 function male(t,orte,ich,stunde){
  const a=orte[ich],ratio=renderer.domElement.clientWidth/Math.max(1,renderer.domElement.clientHeight);
  const h=Math.max(7.15,6.27*ratio),sec=t/1000;
  himmel.intensity=[.71,.56,.49][stunde];
  himmel.color.set([0xfff8ed,0xffb896,0x97bfff][stunde]);
  sonne.color.set([0xffe9c5,0xff9864,0xa0afff][stunde]);
  sonne.intensity=[.53,.57,.43][stunde];
  lichtfeld.visible=stunde!==0;lichte.opacity=stunde===1?.33:.69;
  laternen.color.set(stunde===0?0xffe9ba:0xffda54);
  for(const {tal,d,z} of taeler)tal.visible=Math.abs(z-a.z)<h/ratio*1.42+5&&a.x*d>-h;
  boot.position.set(14*Math.sin(sec*.12),.26+.08*Math.sin(sec*2.6),21.6);
  boot.rotation.z=.065*Math.sin(sec*1.3);rad.rotation.z=.28*sec;
  korb.position.set(8*Math.cos(sec*.16),4+.5*Math.sin(sec),-20);
  bahn.position.set(53*Math.sin(sec*.123),.19,-18.07);bahn.visible=bahn.position.x>5.8||bahn.position.x<-12;
  if(a.cart&&a.lauf&&Math.hypot(a.x-altX,a.z-altZ)>.38){
   altX=a.x;altZ=a.z;
   for(const d of [-1,1]){
    stamp.rotation.y=a.winkel;stamp.position.set(a.x+d*.58*Math.cos(a.winkel),.086,a.z-d*.58*Math.sin(a.winkel));
    stamp.updateMatrix();spuren.setMatrixAt(spur++%32,stamp.matrix);
   }
   spuren.count=Math.min(spur,32);spuren.instanceMatrix.needsUpdate=true;
  }
  kamera.left=-h;kamera.right=h;kamera.top=h/ratio;kamera.bottom=-h/ratio;kamera.updateProjectionMatrix();
  kamera.position.set(a.x,17,a.z+14.8);kamera.lookAt(a.x,0,a.z-1.1);
  for(const s of schilder)s.visible=(Math.abs(a.x)<2.6||Math.abs(s.position.z-a.z)>4.7)&&Math.abs(s.position.x-a.x)<h-s.scale.x*.47&&Math.abs(s.position.z-a.z)<h/ratio*1.42+3;
  figuren.forEach(({gruppeSpieler:g,figur:f,wagen:w,ring,gang},i)=>{
   const p=orte[i];g.visible=!!p;if(!p)return;
   gang.value=p.lauf&&!p.cart?.23*Math.sin(t*.012):0;
   f.wechsel(p.look,p.set);ring.visible=i===ich;w.visible=p.cart;w.rotation.z=p.cart&&p.lauf?.03*Math.sin(t*.021):0;w.position.y=p.lauf?.036*Math.sin(t*.029):0;
   g.position.set(p.x,.18,p.z);g.rotation.y=p.winkel;
   f.wurzel.scale.setScalar(p.cart?.65:1.06);
   f.wurzel.position.x=p.cart?.66:1.08;f.wurzel.position.y=p.cart?.55:p.lauf?.11*Math.abs(Math.sin(t*.012)):0;
   f.rumpf.rotation.z=p.lauf&&!p.cart?.09*Math.cos(t*.012):0;
   f.arm.rotation.x=p.lauf&&!p.cart?.28*Math.cos(t*.012):0;
  });
  renderer.render(scene,kamera);
 }
 return {male,ziel};
}
