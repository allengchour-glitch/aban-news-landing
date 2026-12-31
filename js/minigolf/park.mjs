import {golfer} from './golfer.mjs?v=d526162a20a2';

// Die Allee verbindet jeweils zwei Abschläge. Nur sichtbare Schilder zeichnen.
export function parkSzene(werkzeug,renderer,buendeln,titel){
 const {T,gruppe,box,oval,zyl,stange}=werkzeug;
 const scene=new T.Scene(),boden=gruppe(scene),kamera=new T.OrthographicCamera(-7,7,10,-10,.1,100);
 scene.background=new T.Color('#79cfd1');
 scene.add(new T.HemisphereLight(0xfff7db,0x9794a3,.56));
 const sonne=new T.DirectionalLight(0xffdfac,.47);sonne.position.set(6,9,3);scene.add(sonne);
 const creme='#fff3cd',tanne='#115953',holz='#8e4936',stein='#364061',honig='#ffbc42';
 const farben=['#e76342','#3367a2','#4387b3','#dc6688','#765cc8','#ab3e2b','#384897','#047d79','#c0544a','#da5481','#406b9e','#863ed1'];
 const B=(...a)=>box(boden,...a),O=(...a)=>oval(boden,...a);
 B('#74b878',0,-.33,0,25,.62,51);
 B('#ffdfac',0,-.04,0,5.2,.08,43);
 for(let i=-20;i<=20;i++){
  for(let k=-2;k<=2;k++){
   B(['#deb78d','#e7c49d','#e4bd94'][Math.abs(i+k)%3],.84*k,.004,i,.82,.012,.98);
   if(k===0&&i%3===0)B(creme,0,.019,i,.23,.009,.23).rotation.y=.785;
  }
  for(const d of [-1,1]){
   B(creme,d*2.39,.009,i,.31,.021,.9);
   if(i%3===0){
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
 for(let i=0;i<12;i++){
  const d=i%2?1:-1,x=d*5.12,z=15-Math.floor(i/2)*6,c=farben[i];
  B('#417b54',x,-.02,z,5.11,.12,5.35);
  B(c,x,.065,z,4.82,.13,5.04);
  B(i===11?'#303065':i===10?'#b9e7eb':'#96d567',x,.15,z,4.53,.09,4.75);
  B(creme,2.76*d,.09,z,1.65,.2,1.61);
  O('#1d4540',x,.2,z-.42,.32,.026,.32);zyl(boden,creme,x,1.06,z-.42,.045,1.78);
  B(c,x+.4*d,1.76,z-.42,.79,.48,.06);
  O(i%3?'#47cfe4':'#f6dc8b',x+d*1.18,.18,z+1,.87,.077,1.15);
  for(const k of [-1,1]){
   for(let n=0;n<5;n++)O(n%2?honig:'#ff8371',x+d*(n*.36-.75),.23,z+2.26*k,.16,.18,.17);
   if(i%3===0)O('#f6faf4',x+k*1.55,.48,z-1.34,.71,.65,.74);
   if(i%3===1)B(holz,x+k*1.38,.59,z+.77,.28,.79,1.45).rotation.y=k*.4;
   if(i%3===2)zyl(boden,c,x+k*1.47,.56,z-1.16,.37,.88);
  }
  // Jedes Tor hat ein farbiges Dach und einen kleinen bepflanzten Vorplatz.
  const px=d*3.68;
  for(const k of [-1,1]){
   const tz=z+k*1.64;
   B('#317552',px,.2,tz,1.48,.027,1.17);
   B(holz,px,.43,tz,.86,.46,.9);
   B('#ffce8a',px,.68,tz,.95,.12,.96);
   O(tanne,px,.99,tz,.62,.52,.6);
   for(let j=0;j<3;j++)O(j===1?honig:creme,px+.28*Math.sin(2*j),1.37,tz+.23*Math.cos(j*2),.16,.14,.16);
  }
  const tx=d*5.92;
  O('#36784d',tx-.27,.2,z+1.36,1.05,.045,.93);
  zyl(boden,holz,tx,.89,z+1.36,.14,1.57);
  if([0,1,2,10].includes(i)){
   for(let j=0;j<3;j++){
    const r=.87-j*.15;
    O(tanne,tx,1.24+j*.52,z+1.36,r,.84,r);
    O(i===0?'#81be5b':'#ecf9ff',tx,1.42+j*.52,z+1.36,r*.91,.73,r*.91);
   }
  }else for(let j=0;j<4;j++)O([3,9].includes(i)?['#ff9cbb','#ffc3db'][j%2]:[4,11].includes(i)?'#7785fd':['#52b759','#97d662'][j%2],tx+.37*Math.sin(j*1.57),1.61+j*.21,z+1.36+.37*Math.cos(j*1.57),.71,.64,.75);
  schild(titel[i],d*3.99,1.31,z-1.48,'#163f45',3.95);
  const a=d*3.24;
  if(Math.abs(z+3)>1){
   zyl(boden,stein,a,.84,z+2.86,.07,1.78);O('#fff3ae',a,1.89,z+2.86,.23,.34,.23);
  }
 }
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
  for(let k=0;k<11;k++)B(k%2?'#c28756':'#dfaa72',d*(2.65+k*.51),.06,0,.48,.17,1.17);
  for(const j of [-1,1])O('#647487',d*7.93,.87,j*1.07,1.22,1.56,1.14);
  B('#74eeef',d*7.81,1.29,0,.25,2.7,1.65);
  for(let j=0;j<11;j++)O('#c5ffff',d*(7.31+.36*Math.sin(j)),.25,.77*Math.cos(j*6.9),.4,.23,.34);
 }
 // Zuschauer am Clubhaus.
 for(let j=0;j<6;j++){
  const x=(j<3?-1:1)*(2.95+j%3*.87);
  zyl(boden,farben[j],x,.62,-17.96,.29,.84);
  O(j%2?'#a76346':'#ffc997',x,1.29,-17.96,.31,.34,.31);
  O(stein,x,1.49,-17.96,.34,.19,.35);
 }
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
  box(wagen,farben[i],0,.34,0,1.35,.46,1.8);box(wagen,creme,0,1.99,0,1.49,.11,1.43);
  box(wagen,stein,0,.67,-.82,1.3,.14,.18);
  for(const d of [-1,1])box(wagen,creme,d*.42,.49,.92,.24,.16,.05);
  for(const d of [-1,1])for(const k of [-1,1]){
   zyl(wagen,stein,d*.69,.28,k*.61,.26,.19).rotation.z=Math.PI/2;
   stange(wagen,d*.61,.5,k*.8,d*.61,1.9,k*.8,.031,stein);
  }
  const ring=new T.Mesh(new T.RingGeometry(.75,.85,36),new T.MeshBasicMaterial({color:0xffe265,side:T.DoubleSide}));
  ring.rotation.x=-Math.PI/2;ring.position.y=.042;gruppeSpieler.add(ring);
  return {gruppeSpieler,figur,wagen,ring,gang};
 });
 const strahl=new T.Raycaster(),ebene=new T.Plane(new T.Vector3(0,1,0),0);
 function ziel(x,y){
  strahl.setFromCamera({x,y},kamera);
  return strahl.ray.intersectPlane(ebene,new T.Vector3());
 }
 function male(t,orte,ich){
  const a=orte[ich],ratio=renderer.domElement.clientWidth/Math.max(1,renderer.domElement.clientHeight);
  const h=Math.max(6.25,5.2*ratio);
  kamera.left=-h;kamera.right=h;kamera.top=h/ratio;kamera.bottom=-h/ratio;kamera.updateProjectionMatrix();
  kamera.position.set(a.x*.45,17,a.z+12.1);kamera.lookAt(a.x*.45,0,a.z-1.1);
  for(const s of schilder)s.visible=Math.abs(s.position.z-a.z)<h/ratio*1.42+3;
  figuren.forEach(({gruppeSpieler:g,figur:f,wagen:w,ring,gang},i)=>{
   const p=orte[i];g.visible=!!p;if(!p)return;
   gang.value=p.lauf&&!p.cart?.23*Math.sin(t*.012):0;
   f.wechsel(p.look);ring.visible=i===ich;w.visible=p.cart;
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
