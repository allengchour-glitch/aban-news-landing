import {frei,farben} from './markt.mjs?v=0cc5ded2af13'
const tau=2*Math.PI
const klima=[['#246984','#67bb9c','#fc8466','#ffe4ae'],['#167497','#e7bb78','#ffac4e','#ffd281'],['#1a4466','#549a7a','#ff704b','#ffbb60'],['#283269','#98578e','#ff5390','#ffb7ee'],['#5186af','#e6faf9','#bb6347','#ffdf96'],['#098c95','#94cc60','#ff653e','#ffda7d'],['#247f91','#e2c390','#e37952','#ffdf9b'],['#16214c','#546493','#72effb','#d977fa']]
const icons={0:'⚓',6:'%',9:'🚆',12:'%'}
export function stadt(node,waehle){
 let n=18
 const A=i=>i*tau/n,P=(i,r)=>[Math.sin(A(i))*r,Math.cos(A(i))*r]
 const T=window.THREE
 let gl
 try{gl=new T.WebGLRenderer({canvas:node,alpha:true,antialias:devicePixelRatio<1.6&&!matchMedia('(pointer:coarse)').matches,powerPreference:'low-power'})}catch{return einfach(node,waehle)}
 const sc=new T.Scene(),cam=new T.OrthographicCamera(-10,10,10,-10,.1,125)
 const licht=new T.DirectionalLight(0xffdfa7,.8),himmel=new T.HemisphereLight(0xfffaff,0x928299,.88)
 licht.position.set(-10,16,6);sc.add(licht,himmel)
 // Die Sonne steht fest. Ein Kameraschwenk braucht keine neue Schattenkarte.
 const klein=navigator.deviceMemory<=2||gl.capabilities.maxTextureSize<2048
 const weichlicht=gl.shadowMap
 weichlicht.enabled=!klein;weichlicht.autoUpdate=false;weichlicht.type=T.PCFSoftShadowMap
 licht.castShadow=!klein
 licht.shadow.mapSize.set(1024,1024)
 Object.assign(licht.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:1,far:42})
 licht.shadow.camera.updateProjectionMatrix()
 licht.shadow.bias=-.00045;licht.shadow.normalBias=.031
 sc.fog=new T.Fog('#9cd4e6',36,54)
 const dunst=new T.Color('#93c7d7'),nachtluft=new T.Color('#313259')
 let schattenphase=-1
 function beleuchten(gruppe){
  gruppe.traverse(o=>{
   if(!o.isInstancedMesh||o.material===hell)return
   o.castShadow=true;o.receiveShadow=true
  })
  weichlicht.needsUpdate=true
 }
 const box=new T.BoxGeometry(),rund=new T.CylinderGeometry(1,1,1,32),baum=new T.IcosahedronGeometry(1,0),dach=new T.ConeGeometry(1,1,6)
 const farbe=new T.MeshLambertMaterial(),hell=new T.MeshBasicMaterial()
 // Texturen einmal zeichnen. Auch in der Nahansicht braucht ein Fenster kein eigenes Mesh.
 function muster(n,malen){
  const bild=document.createElement('canvas');bild.width=bild.height=n
  malen(bild.getContext('2d'),n)
  return new T.CanvasTexture(bild)
 }
 const glas=new T.BoxGeometry()
 const raster=muster(256,g=>{
  g.fillStyle='#182939';g.fillRect(0,0,256,256)
  for(let y=0;y<8;y++)for(let x=0;x<5;x++){
   const u=x*51+3,v=y*32+2
   const warm=(x*7+y*3+x*y)%11<3,licht=g.createLinearGradient(u,v,u+9,v+26)
   licht.addColorStop(0,warm?'#fff8af':'#84e3ed')
   licht.addColorStop(1,warm?'#ff9245':'#1f4967')
   g.fillStyle=licht;g.fillRect(u,v,46,26)
   g.fillStyle='#17304c88';g.fillRect(u+21,v,3,26)
   g.fillStyle='#ffffff59';g.fillRect(u,v,46,3)
  }
 })
 const fenster=new T.MeshPhongMaterial({specular:0x819ab5,shininess:16,map:raster,emissiveMap:raster,emissive:0xffffff,emissiveIntensity:.15})
 const becken=new T.CircleGeometry(22,80);becken.rotateX(-Math.PI/2)
 const wasserbild=muster(512,(g,n)=>{
  const rand=g.createRadialGradient(256,256,0,256,256,256)
  for(const [p,f] of [[0,'#386c8c'],[.387,'#44839a'],[.4,'#fffdfc'],[.44,'#9edbdc'],[.56,'#7297ae'],[1,'#21345b']])rand.addColorStop(p,f)
  g.fillStyle=rand;g.fillRect(0,0,n,n)
  for(let i=1;i<2000;i++){
   const x=i*153.72%n,y=i*131.17%n
   g.fillStyle=i%3?'#d9ffff28':'#051e4731';g.fillRect(x+Math.sin(y)*5,y,2+i%9,1.1)
  }
 })
 const meer=new T.Mesh(becken,new T.MeshLambertMaterial({map:wasserbild}))
 // Zwei gegenläufige Wellenmuster brechen das Sonnenlicht auf dem Wasser.
 const fluss={value:0},strahl={value:new T.Color()},richtung={value:new T.Vector2()}
 meer.material.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,{fluss,strahl,richtung})
  shader.fragmentShader='uniform float fluss;uniform vec3 strahl;uniform vec2 richtung;\n'+shader.fragmentShader
   .replace('#include <map_fragment>',`
    vec2 u=vUv-.5;
    float quer=dot(u,vec2(richtung.y,-richtung.x));
    float tiefe=dot(u,richtung);
    float w=sin(u.x*76.+u.y*271.+fluss*1.6)+sin(u.y*391.-fluss*2.2+sin(u.x*97.));
    vec2 bruch=vec2(.0015*w,.002*w);
    diffuseColor*=texture2D(map,vUv+bruch);
   `)
   .replace('#include <emissivemap_fragment>',`
    float funkeln=smoothstep(1.12,1.98,w);
    float bahn=1.-smoothstep(.01,.18,abs(quer-.096+w*.003));
    totalEmissiveRadiance+=strahl*(.042+funkeln*.49)*bahn*smoothstep(-.07,.21,tiefe);
   `)
 }
 meer.receiveShadow=true;meer.position.y=-.66;sc.add(meer)
 const tmp=new T.Object3D(),c=new T.Color(),stapel=new Map()
 // Nur die Teile des aktuell entstehenden Gebäudes werden bewegt.
 let versatz=null,feldNr=-1,bauplatz=-1
 const bauteile=[],matrix=new T.Matrix4()
 function teil(g,f,x,y,z,w,h,d,rot=0,glanz=false){
  const key=g.id*2+Number(glanz)
  if(!stapel.has(key))stapel.set(key,{g,glanz,l:[]})
  tmp.position.set(x,y,z);tmp.rotation.set(0,rot,0);tmp.scale.set(w,h,d);tmp.updateMatrix()
  if(versatz)tmp.matrix.premultiply(versatz)
  stapel.get(key).l.push([tmp.matrix.clone(),c.set(f).clone(),feldNr])
 }
 const B=(...a)=>teil(box,...a),R=(...a)=>teil(rund,...a),O=(...a)=>teil(baum,...a)
 function fertig(){
  const gruppe=new T.Group()
  for(const {g,glanz,l} of stapel.values()){
   const mesh=new T.InstancedMesh(g,g===glas?fenster:glanz?hell:farbe,l.length)
   l.forEach(([m,col,nr],j)=>{
    mesh.setMatrixAt(j,m);mesh.setColorAt(j,col)
    if(nr>=0&&nr===bauplatz)bauteile.push({mesh,j,m})
   })
   gruppe.add(mesh)
  }
  stapel.clear();return gruppe
 }
 function weg(gruppe){
  if(!gruppe)return
  sc.remove(gruppe);gruppe.traverse(m=>{if(m.isInstancedMesh)m.dispose()})
 }
 const sand='#ffe6b8',stahl='#253750',gold='#ffce62',see='#48eff1'
 let welt,insel,stufen,figuren=[],s,start=true,ziel=-.18,winkel=-.18,höhe=.9,zoom=1,letzter=0,breite=0,hoch=0,ratio=1.5,langsam=0,neu=true
 let seed,zentrum,entwicklung=0,wachstum=0,abend=0,lichtziel=0
 const sonne=new T.Color(),daemmerung=new T.Color('#ff955f'),mond=new T.Color('#8aa2ff')
 const schatten=new T.CircleGeometry(1,16)
 schatten.rotateX(-Math.PI/2)
 function schirm(x,z){
  B('#af7044',x,.58,z,.09,1.1,.09)
  for(let i=0;i<6;i++){
   const a=i*tau/6
   O(i%2?'#66c750':'#188c67',x+.26*Math.sin(a),1.16,z+.26*Math.cos(a),.15,.084,.43,a)
  }
 }
 const los=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 function haus(x,z,w,h,f,a,spitze=false){
  teil(glas,'#ffffff',x,h*.5+.12,z,w,h,w,a)
  const etagen=Math.ceil(h/.37)
  for(let i=0;i<etagen;i++){
   const y=.12+(i+.6)*h/etagen
   B(i%3?f:'#f8ebd4',x,y,z,w*1.06,.09,w*1.06,a)
   if(i%2===0&&los()>.68)B(gold,x,y-.09,z,w*1.012,.035,w*1.012,a,true)
  }
  B(f,x,h+.18,z,w*1.1,.13,w*1.1,a)
  B('#53708a',x,h+.31,z,w*.62,.18,w*.62,a)
  if(w<1.2){
   for(const k of [-1,1]){
    B('#d1ddd7',x+k*w*.16*Math.cos(a),h+.425,z-k*w*.16*Math.sin(a),w*.23,.064,w*.42,a)
    B('#314359',x+k*w*.16*Math.cos(a),h+.46,z-k*w*.16*Math.sin(a),w*.15,.016,w*.27,a)
   }
  }
  if(spitze){B(sand,x,h+.83,z,.048,1.07,.048);O('#ff624f',x,h+1.38,z,.09,.09,.09,0,true)}
 }
 function gruen(x,z,h){
  O('#256060',x+.12,.09,z+.1,h*.46,.04,h*.33)
  B('#753f31',x,h*.38,z,.09,h*.75,.09)
  const f=welt===3?'#ffa4ba':welt===4?'#e1f5fa':los()>.4?'#54b96a':'#99d956'
  if(welt===4||welt===0){
   teil(dach,'#216959',x,.59*h,z,h*.41,h*.66,h*.41)
   teil(dach,f,x,.85*h,z,h*.34,h*.72,h*.34,.48)
   teil(dach,welt===4?'#ffffff':'#8ecc70',x,1.1*h,z,h*.21,h*.45,h*.21)
  }else{
   O(f,x,h*.73,z,h*.36,h*.47,h*.36)
   O(welt===3?'#ffd9df':'#c4df6b',x-.17*h,h*.86,z+.1*h,h*.25,h*.29,h*.25)
   O(welt===3?'#dd568a':'#399366',x+.22*h,h*.62,z-.05*h,h*.26,h*.28,h*.28)
  }
 }
 // Lokale Koordinaten der Modellgruppen direkt in den Instanzpuffer übernehmen.
 function modell(x,y,z,a,skalierung,zeichnen){
  const alt=versatz
  versatz=new T.Matrix4().makeRotationY(a).scale(new T.Vector3(skalierung,skalierung,skalierung)).setPosition(x,y,z)
  zeichnen()
  versatz=alt
 }
 const tuch=new T.BufferGeometry()
 tuch.setAttribute('position',new T.Float32BufferAttribute([0,0,0,1,0,.05,0,1,0, 0,1,0,1,0,.05,0,0,0],3))
 tuch.computeVertexNormals()
 function segler(f){
  B('#152e44',0,.06,0,1.44,.17,.43)
  B(sand,0,.18,0,1.59,.105,.5)
  for(const d of [-1,1]){
   O(sand,.765*d,.183,0,.32,.09,.254)
   B(f,0,.138,d*.246,1.56,.056,.048)
  }
  B('#934729',-.36,.28,0,.49,.15,.32)
  B(stahl,0,.96,0,.045,1.58,.045)
  teil(tuch,'#fff7d8',.036,.32,0,.81,1.29,1,0,true)
  teil(tuch,f,-.036,.42,0,.71,1.04,1,Math.PI,true)
  B(f,-.14,1.71,0,.28,.145,.029,0,true)
 }
 function gondel(){
  B('#162134',0,.054,0,1.79,.16,.37)
  for(const d of [-1,1]){
   O(stahl,d*.91,.124,0,.37,.14,.18)
   B(gold,d*1.146,.238,0,.057,.36,.045)
   B('#b53241',d*.39,.216,0,.28,.155,.32)
   B(gold,0,.128,d*.18,1.73,.045,.032)
  }
  B('#b77b44',.57,.22,.27,.067,.06,1.06,-.65)
  B(sand,.72,.39,0,.16,.37,.2);O(sand,.72,.69,0,.12,.13,.12)
  R(gold,.72,.78,0,.21,.055,.21)
 }
 function faehre(f){
  B(stahl,0,.087,0,2.48,.2,.77)
  O(sand,1.17,.215,0,.49,.23,.449)
  B(sand,0,.26,0,2.58,.2,.85)
  for(let j=0;j<2;j++){
   B(f,-.13,.5+j*.39,0,2.12-.48*j,.35,.67)
   for(let k=-3+j;k<=3-j;k++)B('#22485d',k*.273-.13,.52+j*.39,0,.215,.163,.69)
   B(sand,-.13,.69+j*.39,0,2.28-.48*j,.062,.79)
  }
  B(stahl,-.59,1.22,0,.31,.28,.28);B(f,-.59,1.39,0,.31,.081,.28)
  B(stahl,.27,1.32,0,.033,.49,.033)
  B(gold,.27,1.54,0,.091,.088,.088,0,true)
 }
 function anleger(d,rot){
  B('#845338',12.78*d,-.11,0,2.46,.29,2.78)
  for(let j=-6;j<=6;j++)B(j%2?'#c89061':'#b78059',d*(12.78+j*.18),.064,0,.17,.07,2.77)
  for(const v of [-1,1])for(const k of [-1,1])B('#6a392a',d*12.78+v,-.074,k*1.26,.16,1.23,.16)
  modell(12.69*d,.106,0,d*Math.PI*.5,1,()=>{
   if(welt===3){
    for(const k of [-1,1]){
     B('#e74129',k*.65,.94,0,.16,1.86,.16)
     B(stahl,k*.65,.19,0,.2,.39,.2)
     O('#ffb542',k*.92,1.45,0,.124,.19,.124,0,true)
    }
    B('#ec3820',0,1.36,0,1.8,.115,.13);B('#ef4723',0,1.87,0,2.16,.17,.2)
    B(stahl,0,2.01,0,2.34,.134,.23);B(gold,0,1.6,0,.25,.37,.15)
   }else if(welt===7){
    for(let i=0;i<14;i++){
     const a=i*tau/14
     B(i%2?see:'#ff8bff',.88*Math.cos(a),1+.88*Math.sin(a),0,.23,.23,.41,a,true)
    }
    B(stahl,0,.12,0,1.9,.22,.82);O(see,0,1,0,.39,.39,.39,0,true)
   }else{
    B('#994737',0,.42,.22,1.42,.79,.88)
    B('#ffddae',0,.846,.22,1.6,.11,1.06)
    for(const k of [-1,1]){
     B(stahl,.646*k,1.16,.53,.079,.82,.075)
     B('#512e2c',.52*k,.29,-.65,.114,.58,.104)
     B(gold,.52*k,.59,-.65,.39,.083,.37)
    }
    for(let i=-3;i<=3;i++){
     B(i%2?sand:rot,.24*i,1.6,.23,.237,.152,1.22)
     B(i%2?sand:rot,.24*i,1.47,-.36,.238,.17,.06)
     O([gold,'#f44f41','#90d759'][Math.abs(i)%3],.18*i,1.014,0,.097,.126,.09)
    }
   }
  })
 }
 function hafen(rot){
  for(const d of [-1,1]){
   anleger(d,rot)
   // Freie Fahrrinne für das motorisierte Boot zwischen Kai und Reede.
   modell(4.64*d,-.646,10.63,-.42*d,.93,()=>{
    if(welt===6)gondel()
    else if(d===1&&[1,2,7].includes(welt))faehre(welt===2?'#ff9425':rot)
    else segler(d===1?rot:'#ef5745')
   })
   modell(3.55*d,-.646,-9.51,.51*d,.82,()=>{
    if(welt===6)gondel()
    else if(d===1)segler(rot)
    else faehre(welt===0?'#4798e1':rot)
   })
   // Markierungsbojen und unterbrochene Schaumkronen.
   for(const z of [-6,6]){
    const x=d*9.26
    R(stahl,x,-.589,z,.21,.091,.21)
    teil(dach,z<0?'#ff6846':'#50e98e',x,-.366,z,.154,.377,.154)
    O(sand,x,-.134,z,.071,.073,.071,0,true)
   }
   // Blumenrabatten an der Promenade und zwei Schwäne am Brunnen.
   for(let k=-2;k<=2;k++){
    const x=d*(2.4+.13*k),z=1.34+.25*k
    O('#287750',x,.19,z,.212,.14,.185)
    for(let j=0;j<2;j++)O(j?gold:rot,x+.083*j,.314,z+.095*j,.079,.082,.074)
   }
   const x=1.33*d,z=1.95+d*.24
   O('#fff5cd',x,.201,z,.251,.096,.136)
   B(sand,x+.151*d,.3,z,.073,.236,.071)
   O(sand,x+.165*d,.434,z,.099,.085,.082)
   B('#ff803c',x+.258*d,.412,z,.112,.059,.067)
  }
 }
 // Gezackte Silhouette mit unregelmäßiger Schneegrenze, ohne zusätzliche Texturen.
 let panorama
 const felsmaterial=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
 function gebirge(){
  const punkte=[],toene=[]
  function dreieck(a,b,c,ton){
   punkte.push(...a,...b,...c)
   const f=new T.Color(ton).multiplyScalar(.82+los()*.24)
   for(let j=0;j<3;j++)toene.push(f.r,f.g,f.b)
  }
  for(let i=0;i<21;i++){
   const x=i%11*3.28-16.4+los(),fern=i<11
   const z=fern?-17.8:-13.8-los(),h=(fern?2.7:1.35)+los()*(welt===4?4.3:3.55)
   const spitze=[x+los()*1.5-.75,h,z-.28]
   const rand=[],hang=[],schnee=[]
   for(let j=0;j<11;j++){
    const a=tau*j/11,r=2.03+los()*1.12
    const fuss=[x+Math.sin(a)*r,-.75,z+Math.cos(a)*r*.73]
    const stufe=t=>fuss.map((v,k)=>v+(spitze[k]-v)*t)
    rand.push(fuss);hang.push(stufe(.21+los()*.23));schnee.push(stufe(.56+los()*.29))
   }
   const wald=welt===5?'#206451':fern?'#4a7180':'#244959'
   const stein=welt===5?'#53925c':fern?'#8299ad':'#476b85'
   for(let j=0;j<11;j++){
    const k=(j+1)%11
    dreieck(rand[j],rand[k],hang[j],wald);dreieck(hang[j],rand[k],hang[k],wald)
    dreieck(hang[j],hang[k],schnee[k],stein);dreieck(hang[j],schnee[k],schnee[j],stein)
    dreieck(schnee[j],schnee[k],spitze,welt===5?'#93bf67':j%3?'#ffe9d0':'#cce2fa')
   }
  }
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(punkte,3))
  geo.setAttribute('color',new T.Float32BufferAttribute(toene,3))
  geo.computeVertexNormals()
  panorama=new T.Mesh(geo,felsmaterial);sc.add(panorama)
 }
 function szene(){
  weg(insel);weg(zentrum);welt=s.welt;seed=welt+876
  const [wasser,land,rot]=klima[welt]
  meer.material.color.set(wasser).lerp(new T.Color(0xffffff),.36)
  for(let j=0;j<185;j++)B(j%3?'#57bed2':'#b2f1e7',los()*32-16,-.64,los()*32-16,.14+los()*.61,.017,.043)
  R('#172d49',0,-.38,0,8.62,.63,8.62);R(sand,0,-.056,0,8.57,.09,8.57)
  R(land,0,0,0,8.43,.09,8.43);R('#546477',0,.055,0,5.8,.045,5.8)
  R(land,0,.068,0,4.95,.04,4.95)
  // Helle Messingkante und vertiefte Felder.
  R('#f8c474',0,-.19,0,8.64,.067,8.64,0,true)
  R('#162e42',0,-.41,0,8.65,.292,8.65)
  for(let i=0;i<84;i++){
   const [x,z]=P(i*n/84,5.36);B('#fff4ce',x,.09,z,.23,.018,.04,A(i*n/84))
  }
  const breite=18/n
  for(let i=0;i<n;i++){
   const a=A(i),[x,z]=P(i,7)
   B('#153043',x,.087,z,2.18*breite,.14,2.13,a)
   B('#ffdda1',x,.139,z,2.132*breite,.061,2.096,a)
   B(frei(i)?['#83b893','#79ac89','#83b2b3'][Math.floor(i/3)%3]:rot,x,.165,z,2.08*breite,.06,2.04,a)
   if(frei(i)){
    // Wege und vier eingelassene Ecksteine auf unbebauten Grundstücken.
    B('#e3d3ad',x,.198,z,.22,.006,1.99,a)
    B('#e3d3ad',x,.198,z,2.03*breite,.006,.22,a)
    B('#f6e7bb',x,.203,z,.49,.008,.49,a+Math.PI/4)
    B('#608d79',x,.209,z,.325,.008,.325,a+Math.PI/4)
   }
   // Kaimauer, Poller und Überwege an den vier Sonderfeldern.
   const [kaiX,kaiZ]=P(i,8.46)
   B('#a97857',kaiX,.062,kaiZ,2.92*breite,.11,.19,a)
   for(const d of [-1,1]){
    const [u,v]=P(i+d*.4,8.42)
    B(stahl,u,.11,v,.13,.42,.14,a)
    B(sand,u,.33,v,.16,.07,.16,a)
   }
   if(!frei(i)){
    for(let j=-3;j<=3;j++){
     const [x,z]=P(i+j*.068,5.36)
     B(sand,x,.108,z,.068,.018,.64,a)
    }
    const [x,z]=P(i,7.24)
    B('#24485f',x,.45,z,.94,.52,.57,a)
    B(sand,x,.75,z,1.13,.1,.77,a)
    for(let j=-2;j<=2;j++){
     B(j%2?rot:sand,x+j*.21*Math.cos(a),.83,z-j*.21*Math.sin(a),.21,.13,.8,a)
    }
    B(gold,x,.53,z,.75,.18,.59,a,true)
   }
   const [u,v]=P(i,8.13)
   B([gold,'#fc8966','#55e8c0','#a3a0ff','#ff98ce','#66ccff','#ffbd68','#a0de72'][Math.floor(i/3)],u,.12,v,2.12*breite,.08,.16,a,true)
   if([1,5,7].includes(welt))schirm(...P(i+.45,7.82))
   else gruen(...P(i+.45,7.82),.65+los()*.64)
   const [tx,tz]=P(i+.45,7.82)
   teil(schatten,'#43796a',tx+.08,.202,tz+.06,.31,1,.22,a)
   if(i%2===0){
    const [x,z]=P(i+.43,6.46)
    B('#613936',x,.3,z,.41,.12,.16,a)
    B('#ffaf62',x,.39,z,.42,.08,.17,a)
    B('#ca7039',x+.085*Math.sin(a),.5,z+.085*Math.cos(a),.42,.13,.038,a)
   }
   if(i%3===1){
    const [b,d]=P(i,4.89);B(stahl,b,.59,d,.064,1,.064);O(sand,b,1.12,d,.16,.18,.16,0,true);B(stahl,b,1.29,d,.27,.06,.27,a);B(stahl,b,.26,d,.17,.33,.17,a)
   }
  }
  // Zwei Kais und eine Bahntrasse durch die Mitte.
  for(const d of [-1,1]){
   B(stahl,d*11,-.13,0,5.8,.28,1.13)
   for(let i=0;i<3;i++)B(sand,d*(9+i*2),-.3,0,.32,.8,1.26)
   for(let k=0;k<3;k++)for(const v of [-1,1]){
    B('#744333',d*(8.92+k*1.14),-.19,v*.53,.15,1.15,.15)
    B(sand,d*(8.92+k*1.14),.38,v*.53,.165,.08,.165)
   }
   for(const v of [-1,1])B('#a97750',d*10.13,.25,v*.53,2.5,.054,.053)
   for(let j=0;j<23;j++)B('#a98a77',d*(8.7+j*.22),.04,0,.09,.06,1.01)
  }
  hafen(rot)
  for(let j=0;j<34;j++){
   const r=3.05+los()*1.46,[x,z]=P(j*n/34,r)
   if(Math.abs(z)>.65&&z>-.6)gruen(x,z,.74+los()*.82)
  }
  R(wasser,0,.092,1.94,1.96,.045,1.49)
  R('#ddc89b',0,.134,1.94,.88,.055,.88);R(see,0,.17,1.94,.75,.05,.75)
  for(let j=0;j<12;j++){
   const a=j*tau/12
   B('#f9d597',Math.sin(a)*.82,.21,1.94+Math.cos(a)*.82,.38,.11,.14,a)
   O('#bcfffe',Math.sin(a)*.52,.42+(j%2)*.1,1.94+Math.cos(a)*.52,.066,.17,.066,0,true)
  }
  R(sand,0,.56,1.94,.083,.78,.083);O(see,0,.98,1.94,.31,.25,.31)
  for(let j=-16;j<=16;j++)B('#9b7360',j*.28,.139,0,.16,.065,.71)
  for(const d of [-1,1])B('#d8dbe2',0,.19,d*.22,9,.08,.057)
  // Ein eigener Block wächst unabhängig vom restlichen Gelände.
  const grund=fertig()
  for(let j=0;j<10;j++){
   const x=(j%5-2)*1.1,z=j<5?-2.91:-1.87
   if(j===7)continue
   const h=.95+los()*([0,4,5,6].includes(welt)?1.72:3.36)
   const f=[rot,sand,'#68bbcd','#ee9e79'][j%4]
   if(welt===4||welt===6){
    B(f,x,h/2+.12,z,.81,h,.78)
    teil(dach,welt===4?'#ebfaff':'#bc5541',x,h+.34,z,.69,.52,.68)
    for(let k=0;k<3;k++)B(gold,x,.35+k*h*.29,z,.52,.12,.81,0,true)
   }else haus(x,z,.74,h,f,0,j===2&&welt===2)
  }
  zentrum=fertig();sc.add(zentrum)
  if(welt===4){
   B(stahl,0,3.18,-1.08,5.4,.035,.035)
   for(const d of [-1,1]){
    B(stahl,d*2.66,1.67,-1.08,.089,3.05,.089)
    B(stahl,d*1.81,2.98,-1.08,.055,.4,.055)
    B('#de342f',d*1.81,2.52,-1.08,.6,.55,.47)
    B('#a4eaf3',d*1.81,2.61,-1.08,.61,.22,.48)
    B(stahl,d*1.81,2.81,-1.08,.65,.06,.52)
   }
   for(let j=-1;j<=1;j++){
    const h=j?2.75:4.45
    teil(dach,'#648497',j*.83,h/2+.1,-1,.91,h,.59)
    teil(dach,'#f3ffff',j*.83,h*.83+.12,-1,.33,h*.35,.22)
   }
  }else if(welt===1){
   for(let i=0;i<7;i++){
    const w=1.13-i*.13
    teil(glas,i%2?'#b2effa':'#5eafcd',0,.53+i*.68,-1,w,.68,w)
    B(sand,0,.84+i*.68,-1,w+.02,.055,w+.02,0,true)
   }
   B(gold,0,5.45,-1,.048,1.14,.048)
  }else if(welt===2){
   for(let j=0;j<4;j++){
    const w=1.14-j*.23
    B('#99785e',0,1.32+j*.88,-1,w,2.4-j*.47,w)
    for(let k=-1;k<=1;k++)B('#ffe798',k*w*.28,1.32+j*.88,-1,.081,2.17-j*.47,w+.015,0,true)
   }
   for(let i=0;i<5;i++)B(i%2?sand:'#559be6',0,4.03+.13*i,-1,.49-i*.067,.083,.49-i*.067,0,true)
   B(sand,0,4.78,-1,.06,1.52,.06)
   O('#ff6042',0,5.56,-1,.084,.084,.084,0,true)
  }else if(welt===6){
   // Glockenturm am Kai mit Laterne und Kupferdach.
   B('#c66345',0,1.94,-1,.82,3.64,.82)
   for(let j=0;j<4;j++){
    const a=j*Math.PI/2
    for(let k=-1;k<=1;k++){
     const x=.415*Math.sin(a)+k*.24*Math.cos(a),z=-1+.415*Math.cos(a)-k*.24*Math.sin(a)
     B('#9b442e',x,1.92,z,.104,2.91,.041,a)
     B(stahl,x+.114*Math.sin(a),3.93,z+.114*Math.cos(a),.116,.34,.041,a)
    }
   }
   B(sand,0,3.53,-1,.96,.14,.96)
   B(sand,0,3.93,-1,1.03,.54,1.03)
   O(gold,0,5.68,-1,.09,.16,.09,0,true)
   teil(dach,'#389182',0,4.91,-1,.74,1.47,.74)
   for(let j=0;j<4;j++){
    const h=.35+.27*Math.sin(j*Math.PI/3)
    B(sand,(j-1.5)*.52,h,3.16,.52,.24,.52)
   }
  }else if(welt===7){
   for(let j=0;j<17;j++){
    const a=j*.32
    for(const d of [-1,1])B(j%3?'#776ac5':'#79ffec',Math.sin(a)*d*.9,.29+j*.29,-1+d*Math.cos(a)*.9,.63,.19,.48,a,j%3===0)
   }
   R('#4edce6',0,2.6,-1,.18,5,.18,0,true)
   for(let k=0;k<20;k++){
    const a=k*tau/20
    O(k%5?'#adeeff':'#ff68cc',.92*Math.cos(a),5.46+.36*Math.sin(a),-1+.92*Math.sin(a),.054,.058,.054,0,true)
   }
   O('#fb83da',0,5.49,-1,.55,.55,.55,0,true)
  }else if(welt===3){
   for(let j=0;j<5;j++){
    const w=1.15-j*.14;B(rot,0,.75+j*.77,-1,w,.76,w)
    teil(dach,'#304863',0,1.14+j*.77,-1,w*1.16,.49,w*1.16)
    B(gold,0,.88+j*.77,-1,w*1.46,.046,w*1.46,0,true)
    for(const d of [-1,1]){
     B('#ffe5ab',d*w*.21,.68+j*.77,-1,w*.21,.237,w+.025,0,true)
     for(const k of [-1,1])O('#ff4359',d*w*.68,.68+j*.77,-1+k*w*.68,.087,.13,.087,0,true)
    }
   }
   B(gold,0,4.55,-1,.049,.83,.049,0,true)
  }else if(welt===0){
   for(let j=0;j<2;j++){
    B('#d79263',j-.5,1.84,-1,.74,3.54,.72)
    for(let k=0;k<4;k++){
     B(sand,j-.5,.89+k*.79,-1,.79,.095,.78)
     for(const d of [-1,1])B(stahl,j-.5+d*.144,.6+k*.79,-1,.12,.34,.74)
    }
    B(gold,j-.5,5.14,-1,.035,.36,.035)
    B(gold,j-.5,5.19,-1,.204,.033,.033)
    R(sand,j-.5,3.6,-1,.47,.18,.47)
    teil(dach,'#188883',j-.5,4.29,-1,.58,1.61,.58)
   }
  }else if(welt===5){
   R('#ec5d47',0,1.6,-1,.48,3,.48);for(let j=0;j<4;j++)R(sand,0,.46+.72*j,-1,.49,.33,.49)
   R(stahl,0,3.11,-1,.73,.098,.73)
   for(let j=0;j<10;j++){
    const a=j*tau/10
    B(stahl,.66*Math.sin(a),3.27,-1+.66*Math.cos(a),.042,.29,.042)
    B(sand,.66*Math.sin(a),3.43,-1+.66*Math.cos(a),.431,.038,.038,a)
   }
   R(gold,0,3.44,-1,.4,.65,.4,0,true);teil(dach,stahl,0,3.97,-1,.76,.5,.76)
  }else haus(0,-1,1.18,welt===1?5.63:4.45,'#77d4ef',0,true)
  if(panorama){sc.remove(panorama);panorama.geometry.dispose();panorama=null}
  if([0,4,5].includes(welt))gebirge()
  else{
   // Durchgehende Uferpromenade statt frei stehender Sockel im Wasser.
   B('#375066',0,-.38,-14.8,37,.9,7.2)
   B('#59748b',0,.082,-14.8,37,.045,7.18)
   B(sand,0,.12,-11.22,37,.077,.085)
   for(let i=0;i<24;i++){
    const x=i*1.5-17.25,z=-12.8-los()*1.5,h=.82+los()*4.45
    haus(x,z,1.08+los()*.29,h,i%3?'#677591':rot,0,i%7===3)
    if(i%2)gruen(x,-11.65,.75+los()*.26)
    else{
     B(stahl,x,.49,-11.49,.057,.76,.057)
     O(gold,x,.9,-11.49,.132,.141,.132,0,true)
    }
   }
  }
  insel=fertig();insel.add(grund);beleuchten(insel);beleuchten(zentrum);sc.add(insel)
 }
 function ausbau(){
  const breite=18/n
  weg(stufen);seed=719;bauteile.length=0
  for(const q of s.land){
   if(q.id<0)continue
   const [x,z]=P(q.i,7),f=farben[q.id],a=A(q.i)
   const akzent=[f,'#fff4d8','#cc713e','#189f9e','#b5a0ff'][s.leute[q.id]?.firma?.farbe]||f
   B(f,x,.217,z,2.09*breite,.08,2.06,a,true)
   B('#284355',x,.239,z,1.94*breite,.039,1.94,a)
   B('#e2c897',x,.248,z,1.85*breite,.024,1.85,a)
   const [mx,mz]=P(q.i-.32,7.48)
   B(stahl,mx,.75,mz,.039,1,.039)
   B(f,mx+.2*Math.cos(a),1.13,mz-.2*Math.sin(a),.42,.24,.046,a,true)
   teil(schatten,'#284357',x+.08,.262,z+.08,.77,1,.69,a)
   feldNr=q.i
   function detail(f,u,y,v,w,h,d,leuchtet=false){
    B(f,x+u*Math.cos(a)+v*Math.sin(a),y,z-u*Math.sin(a)+v*Math.cos(a),w,h,d,a,leuchtet)
   }
   if(q.level>0&&q.i!==7){
    detail(sand,0,.304,.722,.59,.077,.31)
    detail(stahl,0,.487,.563,.25,.43,.061)
    detail(gold,.069,.48,.601,.036,.047,.028,true)
    for(const k of [-1,1]){
     detail('#b45d41',k*.68,.33,.57,.29,.14,.28)
     detail('#388957',k*.68,.469,.57,.27,.15,.249)
     detail(q.i%2?'#f886ae':gold,k*.68,.57,.57,.13,.081,.13,true)
    }
   }
   // Jede Ausbaustufe hat eine eigene Silhouette, auch aus der Ferne.
   if(q.i===7&&q.level>0){
    B('#41975e',x,.29,z,1.66,.05,1.58,a)
    for(const d of [-1,1])B(gold,x+d*.44*Math.cos(a),.64,z-d*.44*Math.sin(a),.058,.75,.06,a)
    B(stahl,x,.97,z,.96,.1,.11,a)
   }else if(q.i===8&&q.level>0){
    for(let j=0;j<=q.level;j++){
     const y=.51+j*.46
     B(stahl,x,y,z,1.41,.45,1.07,a)
     B(j%2?gold:f,x,y+.2,z,1.54,.09,1.16,a,true)
     for(let k=-1;k<=1;k++)B('#65d9df',x+k*.42*Math.cos(a),y,z-k*.42*Math.sin(a),.35,.23,1.09,a,true)
    }
    O(sand,x,.97+q.level*.46,z,.35,.39,.35,a)
   }else if(q.level===1){
    B(sand,x,.57,z,1.06,.61,1.05,a)
    teil(dach,akzent,x,1.08,z,.91,.58,.91,a+Math.PI/4)
    detail('#a34a39',.29,1.22,.14,.15,.55,.15)
    detail(sand,.29,1.49,.14,.21,.09,.21)
    detail(akzent,0,.76,.66,.76,.078,.24)
    for(const d of [-1,1]){
     detail('#fff3ce',d*.29,.58,.55,.042,.34,.054)
     detail('#27536b',d*.53,.6,0,.042,.28,.34)
    }
    for(const seite of [-1,1]){
     B('#5ad4e3',x+Math.sin(a)*.54*seite,.61,z+Math.cos(a)*.54*seite,.74,.27,.05,a,true)
    }
   }else if(q.level>1){
    haus(x,z,1.13,q.level===2?1.45:2.65,akzent,a,q.level===3)
    if(q.level===2){
     detail(sand,0,1.991,0,.91,.07,.81)
     detail(see,0,2.038,0,.73,.033,.67,true)
     for(const k of [-1,1])detail('#ff9561',k*.47,2.021,0,.14,.074,.59)
     for(const seite of [-1,1])B(gold,x+Math.sin(a)*.61*seite,.61,z+Math.cos(a)*.61*seite,.69,.09,.48,a,true)
    }else for(const seite of [-1,1]){
     const dx=x+Math.cos(a)*.62*seite,dz=z-Math.sin(a)*.62*seite
     B('#78d4ee',dx,1.16,dz,.32,1.82,.79,a)
     B(sand,dx,2.09,dz,.34,.1,.8,a)
    }
   }
   else{
    detail(sand,0,.4,0,.73,.35,.74)
    detail(f,0,.62,0,.97,.12,.88)
    for(let k=-2;k<=2;k++)detail(k%2?sand:f,k*.18,.72,0,.18,.09,.86)
    detail(stahl,0,.45,0,.58,.16,.76)
   }
  }
  feldNr=-1
  if(s.bahn)for(let i=0;i<2;i++)haus(2.7-i*5.4,-.8,.81,1.02,'#ff9e45',0)
  stufen=fertig();beleuchten(stufen);sc.add(stufen)
 }
 // Fester Mast, schwenkbarer Ausleger, eigenes Hubseil und Last.
 const kran=new T.Group()
 for(const x of [-.075,.075])B(gold,x,2.33,0,.05,4.66,.115)
 for(let j=1;j<=15;j++)B(stahl,0,j*.29,0,.19,.046,.12)
 kran.add(fertig())
 B(gold,.39,4.61,0,2.19,.12,.15)
 B(stahl,-.51,4.42,0,.42,.31,.34)
 B(sand,.14,4.33,0,.32,.36,.32);B('#227297',.14,4.36,0,.34,.18,.34)
 O('#ff472f',0,4.79,0,.09,.1,.09,0,true)
 const arm=fertig();kran.add(arm)
 B(stahl,0,-.5,0,.028,1,.028)
 const seil=fertig();arm.add(seil)
 B('#c17c42',0,-.12,0,.48,.24,.4)
 for(const x of [-.15,.15])B(sand,x,-.12,0,.045,.26,.42)
 const last=fertig();arm.add(last)
 kran.visible=false;sc.add(kran)
 const ring=new T.Mesh(new T.RingGeometry(.89,1,48),new T.MeshBasicMaterial({transparent:true,depthWrite:false,side:T.DoubleSide}))
 ring.rotation.x=-Math.PI/2;ring.visible=false;sc.add(ring)
 const splitter=new T.InstancedMesh(box,hell,26)
 splitter.frustumCulled=false;splitter.visible=false;sc.add(splitter)
 const weich=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
 let effekt=null,vorher=null
 function beginn(q,bau){
  const [x,z]=P(q.i,7),a=A(q.i)
  effekt={t:performance.now(),x,z,a,i:q.i,bau,h:[.78,1.42,1.96,4.02][q.level]}
  bauplatz=bau?q.i:-1
  kran.position.set(x-1.08*Math.cos(a),.2,z+1.08*Math.sin(a))
  kran.visible=bau
  ring.position.set(x,.28,z);ring.material.color.set(farben[q.id])
  for(let j=0;j<splitter.count;j++)splitter.setColorAt(j,c.set([gold,sand,farben[q.id],see][j%4]))
  splitter.instanceColor.needsUpdate=true
 }
 function ablauf(t){
  const {x,z,a,bau,h}=effekt,sek=Math.max(0,(t-effekt.t)/1000)
  if(bau){
   const hub=weich((sek-.12)/1.32),senken=weich((sek-1.41)/.32)
   kran.scale.y=Math.max(.001,weich(sek/.2)*(1-weich((sek-1.77)/.39)))
   arm.rotation.y=a+.99*(1-weich((sek-.28)/1.12))+.65*weich((sek-1.69)/.38)
   const laenge=3.78-hub*(h-.29)+senken*.22
   seil.position.set(1.08,4.56,0);seil.scale.y=laenge
   last.position.set(1.08,4.56-laenge,0);last.visible=sek<1.73
   // Einzelne Etagen vom Fundament aus aufbauen. Am Ende Originalmatrizen einsetzen.
   const dach=.24+(h+.21)*weich((sek-.22)/1.46)
   for(const teil of bauteile){
    const {mesh,j,m}=teil
    const y=m.elements[13],d=m.elements[5],unten=y-d/2
    const f=sek>=1.7?1:Math.max(.0001,Math.min(1,(dach-unten)/d))
    if(teil.stand===f)continue
    teil.stand=f
    matrix.copy(m)
    if(f<1){matrix.elements[5]=d*f;matrix.elements[13]=unten+d*f/2}
    mesh.setMatrixAt(j,matrix);mesh.instanceMatrix.needsUpdate=true
   }
  }
  const u=(sek-(bau?1.62:0))/.94
  ring.visible=splitter.visible=u>=0&&u<1
  if(ring.visible){
   ring.scale.setScalar(.55+1.48*(1-(1-u)**3));ring.material.opacity=(1-u)*.91
   for(let j=0;j<splitter.count;j++){
    const b=j*2.4,r=.45+(1.1+j%4*.22)*u
    tmp.position.set(x+r*Math.cos(b),.32+(6.8+j%5*.69)*u-9.8*u*u,z+r*Math.sin(b))
    tmp.rotation.set(b+u*9,u*13,j);tmp.scale.set(.086,.046,.19).multiplyScalar(1-weich((u-.55)/.36))
    tmp.updateMatrix();splitter.setMatrixAt(j,tmp.matrix)
   }
   splitter.instanceMatrix.needsUpdate=true
  }
  if(u>=1){weichlicht.needsUpdate=true;effekt=null;kran.visible=false;bauplatz=-1;bauteile.length=0}
 }
 // Alle Schilder teilen sich eine Textur und werden zusammen gezeichnet.
 const labels=[],atlas=document.createElement('canvas'),kachel=document.createElement('canvas')
 atlas.width=672;atlas.height=288;kachel.width=112;kachel.height=72
 const tafel=new T.CanvasTexture(atlas),flaeche=new T.BufferGeometry()
 const ecken=new T.BufferAttribute(new Float32Array(24*12),3)
 const uv=[],index=[],kante=new T.Vector3(),blick=new T.Quaternion()
 for(let i=0;i<24;i++){
  const u=i%6,v=Math.floor(i/6),n=i*4
  labels.push({u,v})
  for(let k=0;k<4;k++)uv.push((u+k%2)/6,1-(v+Math.floor(k/2))/4)
  index.push(n,n+2,n+1,n+1,n+2,n+3)
 }
 flaeche.setIndex(index);flaeche.setAttribute('position',ecken)
 flaeche.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 const schilder=new T.Mesh(flaeche,new T.MeshBasicMaterial({map:tafel,transparent:true,depthTest:false,depthWrite:false}))
 schilder.frustumCulled=false;schilder.renderOrder=5;sc.add(schilder)
 function ausrichten(){
  if(!schilder.visible||blick.equals(cam.quaternion))return
  blick.copy(cam.quaternion)
  for(let k=0;k<4;k++){
   kante.set(k%2?.765:-.765,k<2?.495:-.495,0).applyQuaternion(blick)
   for(let i=0;i<n;i++){
    const m=labels[i]
    ecken.setXYZ(i*4+k,m.x+kante.x,.45+kante.y,m.z+kante.z)
   }
  }
  ecken.needsUpdate=true
 }
 // Der ganze Verkehrskreis dreht sich als ein Objekt.
 for(let j=0;j<6;j++){
  versatz=new T.Matrix4().makeRotationY(j*tau/6).setPosition(Math.sin(j*tau/6)*5.34,0,Math.cos(j*tau/6)*5.34)
  const bus=j===0||j===3
  B(farben[j],0,.19,0,bus?.86:.48,.22,.28);B('#fff5dc',0,.34,0,bus?.8:.27,bus?.23:.12,.25)
  if(!bus)B('#1e3b55',0,.343,0,.23,.085,.27)
  else B(stahl,0,.476,0,.32,.049,.18)
  if(bus)for(let i=-2;i<=2;i++)B('#20415e',i*.15,.35,0,.12,.14,.27)
  for(const d of [-1,1]){
   for(const u of [-1,1])O(stahl,u*(bus?.29:.15),.16,d*.136,.079,.079,.043)
   B(gold,bus?.43:.231,.23,d*.075,.04,.044,.06,0,true)
   B('#ff5340',bus?-.43:-.23,.23,d*.075,.04,.044,.06,0,true)
  }
 }
 versatz=null
 const verkehr=fertig();sc.add(verkehr)
 for(let j=0;j<6;j++){
  R(stahl,0,.12,0,.4,.16,.4);R(farben[j],0,.29,0,.35,.24,.35)
  R(gold,0,.212,0,.401,.045,.401)
  R('#fff5cf',0,.405,0,.331,.042,.331)
  O(farben[j],0,.69,0,.36,.51,.35);O(sand,0,1.09,0,.32,.33,.32)
  R(farben[j],0,1.33,.04,.38,.13,.4);B(stahl,0,1.07,.28,.36,.12,.09)
  for(const d of [-1,1])O('#fff9cb',d*.088,1.09,.338,.032,.043,.03,0,true)
  for(const d of [-1,1]){
   O('#ff876a',d*.18,1.001,.248,.047,.029,.04)
   O(gold,d*.304,1.081,0,.065,.09,.073)
   B('#fff0d0',d*.078,.86,.224,.103,.07,.058,d*.27)
  }
  B('#77452e',0,.973,.295,.091,.026,.034)
  B(stahl,0,.56,0,.53,.09,.54)
  B(gold,0,.56,.28,.11,.09,.026)
  B('#f1f9e2',0,.792,.225,.13,.17,.09)
  for(const d of [-1,1]){
   O(farben[j],d*.29,.722,0,.14,.206,.168)
   O(sand,d*.32,.605,.09,.106,.108,.11)
   O(stahl,d*.13,.43,.13,.128,.088,.192)
  }
  if(j%3===0)B(gold,0,1.408,.14,.15,.09,.14)
  if(j%3===1)R(farben[j],0,1.475,0,.262,.236,.27)
  if(j%3===2)O(gold,0,1.49,0,.148,.151,.15)
  const f=fertig();sc.add(f);figuren.push(f)
 }
 for(let j=0;j<3;j++){
  B('#e7634d',j*1.12,.46,0,1.06,.54,.51);B(sand,j*1.12,.77,0,1.06,.09,.56)
  B('#334559',j*1.12,.844,0,.53,.086,.29)
  B(gold,j*1.12,.386,0,1.061,.056,.531,0,true)
  for(const d of [-1,1])B(stahl,j*1.12+d*.424,.465,0,.085,.47,.54)
  for(let k=-1;k<=1;k++)B(stahl,j*1.12+k*.31,.56,0,.25,.21,.54)
 }
 const zug=fertig();sc.add(zug)
 const rad=new T.Group(),radSitz=new T.Group()
 rad.position.set(7*Math.sin(A(7)),1.01,7*Math.cos(A(7)));rad.rotation.y=A(7)
 rad.add(radSitz);sc.add(rad)
 const reif=new T.Mesh(new T.TorusGeometry(.61,.031,5,24),new T.MeshBasicMaterial({color:0xffca78}))
 radSitz.add(reif)
 for(let j=0;j<10;j++){
  const a=j*tau/10
  O(farben[j%6],Math.cos(a)*.61,Math.sin(a)*.61,0,.12,.11,.11,0,true)
  for(let k=1;k<=4;k++)O(sand,Math.cos(a)*.128*k,Math.sin(a)*.128*k,0,.026,.026,.026)
 }
 radSitz.add(fertig())
 // Fußgänger, Wellen und Lichter in gemeinsamen Zeichenvorgängen.
 for(let j=0;j<14;j++){
  const [x,z]=P(j*18/14,4.62)
  B(farben[j%6],x,.26,z,.13,.28,.13)
  O(sand,x,.47,z,.096,.11,.096)
  B(stahl,x,.55,z,.176,.069,.153)
  for(const d of [-1,1])B(stahl,x+.04*d,.145,z,.04,.11,.044)
 }
 const leute=fertig();sc.add(leute)
 for(let j=0;j<64;j++){
  const a=j*2.4,r=8.9+los()*3.1
  B(j%3?'#98e7ef':'#fff5cc',r*Math.sin(a),-.632,r*Math.cos(a),.13+los()*.46,.015,.034,a,true)
 }
 const wellen=fertig();sc.add(wellen)
 const glanz=document.createElement('canvas');glanz.width=glanz.height=48
 const pinsel=glanz.getContext('2d'),lichtkreis=pinsel.createRadialGradient(24,24,0,24,24,24)
 for(const [r,f] of [[0,'#fff8bc'],[.23,'#ffc853ab'],[1,'#ffa62b00']])lichtkreis.addColorStop(r,f)
 pinsel.fillStyle=lichtkreis;pinsel.fillRect(0,0,48,48)
 const lampen=new T.Points(new T.BufferGeometry().setFromPoints(Array.from({length:8},(_,j)=>{
  const [x,z]=P(j*3+1,4.89);return new T.Vector3(x,1.12,z)
 })),new T.PointsMaterial({map:new T.CanvasTexture(glanz),size:36,transparent:true,depthWrite:false,blending:T.AdditiveBlending}))
 sc.add(lampen)
 const muenzen=new T.InstancedMesh(new T.CylinderGeometry(.19,.19,.07,12),new T.MeshBasicMaterial({color:0xffcf47}),8)
 muenzen.frustumCulled=false;muenzen.visible=false;sc.add(muenzen)
 let zahlung,feier=0
 const sterne=new T.InstancedMesh(baum,hell,96)
 sterne.frustumCulled=false;sterne.visible=false;sc.add(sterne)
 for(let i=0;i<96;i++)sterne.setColorAt(i,c.set(farben[i%6]))
 function fest(t){
  const sek=(t-feier)/1000
  sterne.visible=sek<5.4
  if(!sterne.visible){feier=0;if(!halt)folgen();return}
  for(let i=0;i<96;i++){
   const j=i%3,a=i*2.4,v=Math.max(0,sek-j*.4)%1.55,r=v*(.65+(i%8)*.26)
   tmp.position.set((j-1)*4+r*Math.cos(a),3.55+v*3.2+r*Math.sin(a)-3*v*v,j===1?-3:1+r*.35)
   tmp.scale.setScalar(.084*(1-weich(v/1.55)));tmp.updateMatrix();sterne.setMatrixAt(i,tmp.matrix)
  }
  sterne.instanceMatrix.needsUpdate=true
 }
 function geld(t){
  const u=(t-zahlung.t)/1000
  muenzen.visible=u>=0&&u<1.16
  if(u>=1.16){zahlung=null;return}
  if(u<0)return
  for(let j=0;j<8;j++){
   const v=weich((u-j*.06)/.74)
   tmp.position.copy(zahlung.a).lerp(zahlung.b,v);tmp.position.y+=Math.sin(Math.PI*v)*3
   tmp.rotation.set(1.4,v*10,0);tmp.scale.setScalar(Math.min(1,Math.sin(Math.PI*v)*6));tmp.updateMatrix()
   muenzen.setMatrixAt(j,tmp.matrix)
  }
  tmp.rotation.set(0,0,0);muenzen.instanceMatrix.needsUpdate=true
 }
 B('#e9674b',0,0,0,1.73,.34,.79);B(sand,0,.26,0,1.28,.31,.69);B(stahl,.1,.51,0,.76,.25,.52)
 B('#fff1ce',0,.69,0,.94,.083,.67)
 B(stahl,-.15,.99,0,.04,.57,.04)
 B('#ef5947',-.29,1.18,0,.28,.14,.04)
 for(const d of [-1,1]){
  for(let j=-2;j<=2;j++)B('#254c61',.229*j,.28,d*.355,.144,.155,.038)
  B(sand,0,.078,d*.401,1.68,.057,.045)
  B('#f6ffff',-.64,-.158,d*.45,.93,.017,.076,d*.24,true)
 }
 const boot=fertig();sc.add(boot)
 // Gischt folgt der tatsächlichen Fahrtrichtung auf der kreisförmigen Route.
 const kiel=new T.Mesh(new T.PlaneGeometry(3,1.6),new T.MeshBasicMaterial({
  transparent:true,depthWrite:false,map:muster(128,g=>{
   for(let n=0;n<156;n++){
    const x=(n*47)%128,y=64+(n%2?1:-1)*(3+x*.37+(n*13%21)-10)
    g.fillStyle='rgba(222,255,251,'+(.85*(1-x/128))+')'
    g.fillRect(x,y,3+n%8,1+n%3)
   }
  })}))
 kiel.rotation.x=-Math.PI/2;sc.add(kiel)
 const wuerfel=new T.Group();sc.add(wuerfel)
 const material=[]
 for(let i=1;i<=6;i++){
  const cv=document.createElement('canvas');cv.width=cv.height=96;const g=cv.getContext('2d')
  g.fillStyle='#ffe7ac';g.fillRect(0,0,96,96);const creme=g.createLinearGradient(4,0,90,94)
  creme.addColorStop(0,'#ffffff');creme.addColorStop(.65,'#fff1c8');creme.addColorStop(1,'#e4af64')
  g.fillStyle=creme;g.beginPath();g.roundRect(2,2,92,92,15);g.fill();g.fillStyle='#1b3151'
  for(const n of [[],[4],[0,8],[0,4,8],[0,2,6,8],[0,2,4,6,8],[0,2,3,5,6,8]][i]){
   g.beginPath();g.arc(23+n%3*25,23+Math.floor(n/3)*25,8,0,tau);g.fill()
  }
  material.push(new T.MeshBasicMaterial({map:new T.CanvasTexture(cv),depthTest:false}))
 }
 const dice=new T.Mesh(new T.BoxGeometry(2.3,2.3,2.3),[2,5,1,6,3,4].map(i=>material[i-1]))
 dice.renderOrder=10;wuerfel.add(dice)
 const regen=new T.BufferGeometry(),punkte=new Float32Array(180*3)
 regen.setAttribute('position',new T.BufferAttribute(punkte,3))
 const wetter=new T.Points(regen,new T.PointsMaterial({size:.09,color:0xffffff,opacity:.65,transparent:true}))
 wetter.frustumCulled=false;sc.add(wetter)
 let zeit=0,animation=null,besitz='',finger,halt=false
 let rueckkehr=0,zuletzt='',zoomZiel=1
 const naechsterWinkel=a=>winkel+Math.atan2(Math.sin(a-winkel),Math.cos(a-winkel))
 const kranz=new T.Mesh(new T.RingGeometry(.55,.62,36),new T.MeshBasicMaterial({color:0xffda65,side:T.DoubleSide}))
 kranz.rotation.x=-Math.PI/2
 sc.add(kranz)
 const vorlauf=new T.Vector3()
 // Bernsteinfarbener Positionszeiger, fest mit der Figur verbunden.
 const pfeil=new T.Mesh(new T.OctahedronGeometry(.145),new T.MeshBasicMaterial({color:0xffdc68}))
 sc.add(pfeil)
 function folgen(){
  halt=false;rueckkehr=0
  ziel=naechsterWinkel(-A(s.leute[s.zug].pos))
  zoomZiel=Math.min(1.49,zoom)
  if(spar){winkel=ziel;höhe=.9;zoom=zoomZiel}
  neu=true
 }
 function umsehen(){
  halt=true;rueckkehr=performance.now()+2500
  if(animation)animation.nach=null
 }
 const spar=matchMedia('(prefers-reduced-motion:reduce)').matches
 function anzeigen(state,intro,bewegung){
  // Lokale Runden ändern dasselbe Objekt, Online-Runden ersetzen es.
  // Der Vergleich braucht deshalb eine separate Momentaufnahme.
  const gleich=!intro&&!start&&n===state.land.length&&welt===state.welt&&s?.id===state.id&&vorher
  s=state;start=intro
  const wechsel=n!==s.land.length
  if(wechsel||welt!==s.welt){
   n=s.land.length
   node.setAttribute('aria-label','Stadtplan mit '+n+' Feldern. Zum Drehen und Neigen wischen.')
   for(let i=0;i<n;i++)[labels[i].x,labels[i].z]=P(i,7.92)
   flaeche.setDrawRange(0,n*6)
   blick.set(0,0,0,0)
   rad.position.set(7*Math.sin(A(7)),1.01,7*Math.cos(A(7)));rad.rotation.y=A(7)
   const pos=lampen.geometry.attributes.position
   for(let i=0;i<n/3;i++){
    const [x,z]=P(i*3+1,4.89)
    pos.setXYZ(i,x,1.12,z)
   }
   pos.needsUpdate=true;lampen.geometry.setDrawRange(0,n/3)
  }
  if(wechsel||welt!==s.welt){szene();besitz=''}
  if(!gleich){zoom=zoomZiel=1;rueckkehr=0;halt=false;höhe=.9;zahlung=null;feier=0;sterne.visible=muenzen.visible=false;fokus=0}
  wachstum=start?1:Math.min(1,.14+s.land.reduce((n,q)=>n+(q.id<0?0:1+q.level),0)/20)
  lichtziel=[.04,.18,.49,.98,.67][((s.runde||1)-1)%5]
  if(welt===3||welt===7)lichtziel=.7+.3*lichtziel
  if(!gleich||spar){entwicklung=wachstum;abend=lichtziel}
  sonne.set(klima[welt][3])
  if(bewegung&&!spar&&s.log?.[0]?.startsWith(s.leute[bewegung.id].name+' zahlt ')){
   const i=s.leute[bewegung.id].pos,inhaber=s.leute[s.land[i].id]
   const ort=i=>{const [x,z]=P(i,6.31);return new T.Vector3(x,1.5,z)}
   if(inhaber)zahlung={t:performance.now()+2460,a:ort(i),b:ort(inhaber.pos)}
  }
  const sign=s.land.map(q=>q.id+':'+q.level).join()+s.bahn+'|'+s.leute.map(p=>p.firma?.farbe).join()
  if(sign!==besitz||!gleich){
   effekt=null;bauplatz=-1;kran.visible=ring.visible=splitter.visible=false
   if(gleich&&!spar){
    const bau=s.land.find(q=>q.id>=0&&q.level>vorher[q.i].level)
    const kauf=s.land.find(q=>q.id>=0&&q.id!==vorher[q.i].id)
    if(bau||kauf)beginn(bau||kauf,!!bau)
   }
   ausbau();besitz=sign
   vorher=s.land.map(({id,level})=>({id,level}))
  }
  schilder.visible=!start
  for(let i=0;i<n;i++){
   const m=labels[i]
   const q=s.land[i]
   const logo=['◆','★','♛','♥','☀','✦'][s.leute[q.id]?.firma?.logo]||''
   if(m.besitzer===q.id&&m.logo===logo)continue
   m.logo=logo
   m.besitzer=q.id
   const g=kachel.getContext('2d')
   g.clearRect(0,0,112,72)
   const grund=g.createLinearGradient(0,0,0,72)
   grund.addColorStop(0,'#27445c');grund.addColorStop(1,'#071329')
   g.beginPath();g.roundRect(4,6,104,60,19)
   g.fillStyle=grund;g.fill();g.lineWidth=4
   g.strokeStyle=q.id<0?'#dfba7f':farben[q.id];g.stroke()
   g.fillStyle=q.id<0?'#fff3cf':farben[q.id]
   g.font=logo?'900 39px sans-serif':'900 46px sans-serif';g.textAlign='center'
   g.fillText(icons[i]||logo+String(i).padStart(2,'0'),56,logo?49:53,94)
   const ctx=atlas.getContext('2d')
   ctx.clearRect(m.u*112,m.v*72,112,72)
   ctx.drawImage(kachel,m.u*112,m.v*72);tafel.needsUpdate=true
  }
  if(bewegung&&!spar)animation={...bewegung,t:performance.now(),von:winkel}
  else animation=null
  const ort=s.zug+':'+s.leute[s.zug].pos
  if(!start&&!kontakte.size&&(!gleich||ort!==zuletzt||bewegung)){
   folgen()
   if(animation){
    // Erst zum Abwurffeld schwenken, dann exakt mit den Schritten drehen.
    animation.ab=naechsterWinkel(-A(bewegung.pos))
    animation.nach=ziel=animation.ab-A(s.wuerfel)
   }
  }
  zuletzt=ort
  neu=true
 }
 function groesse(){
  breite=node.clientWidth;hoch=node.clientHeight
  if(!breite||!hoch)return
  gl.setPixelRatio(Math.min(devicePixelRatio,ratio,Math.sqrt(770000/breite/hoch)))
  gl.setSize(breite,hoch,false);neu=true
 }
 new ResizeObserver(groesse).observe(node);groesse()
 // Weiche Kamerafahrt zur Baustelle. Handbewegungen haben Vorrang.
 let fokus=0,fx=0,fz=0,vorherAktiv=false
 document.addEventListener('visibilitychange',()=>{
  kontakte.clear();finger=null
  if(!document.hidden&&s&&!start&&!feier)folgen()
  vorherAktiv=false;langsam=0;neu=true
 })
 function bild(t){
  requestAnimationFrame(bild)
  if(!s||document.hidden||node.parentElement?.hidden||!hoch||!breite)return
  if(halt&&!kontakte.size&&t>=rueckkehr&&!start&&!feier)folgen()
  const dt=t-letzter,aktiv=(!halt&&(Math.abs(höhe-.9)>.001||Math.abs(zoom-zoomZiel)>.001))||!!feier||!!zahlung||Math.abs(entwicklung-wachstum)>.002||Math.abs(abend-lichtziel)>.002||!!effekt||fokus>.001||!!animation||Math.abs(ziel-winkel)>.001||finger
  if(!neu&&dt<(aktiv?14:spar?1000:start?45:60))return
  // Nur auf aufeinanderfolgende langsame Bewegungsbilder reagieren.
  if(aktiv&&vorherAktiv&&dt>39)langsam+=dt>80?3:1
  else langsam=Math.max(0,langsam-1)
  vorherAktiv=!!aktiv
  if(langsam>9&&ratio>.91){ratio=Math.max(.9,ratio-.2);langsam=0;groesse()}
  neu=false;letzter=t;zeit+=Math.min(dt,60)*.001
  if((start||feier&&!halt)&&!spar)ziel+=Math.min(dt,65)*(feier?.00031:.000022)
  if(animation&&t-animation.t>2700)animation=null
  const u=animation?Math.max(0,(t-animation.t)/1000):3
  const fahrt=weich((u-.72)/1.9)
  if(!halt){
   const faktor=1-Math.exp(-Math.min(dt,70)*.005)
   höhe+=(.9-höhe)*faktor;zoom+=(zoomZiel-zoom)*faktor
   if(Math.abs(zoom-zoomZiel)<.001)zoom=zoomZiel
  }
  if(animation&&!halt&&animation.nach!=null)winkel=animation.von+(animation.ab-animation.von)*weich(u/.71)+(animation.nach-animation.ab)*fahrt
  else winkel+=(ziel-winkel)*(1-Math.exp(-Math.min(dt,70)*.005))
  const nah=effekt?.bau&&effekt.i===s.leute[s.zug].pos&&!halt&&!start&&!animation&&zoom===1
  if(nah){fx=effekt.x;fz=effekt.z}
  const grad=nah?1-weich((t-effekt.t-1690)/720):0
  if(!finger)fokus+=(grad-fokus)*(1-Math.exp(-Math.min(dt,60)*.005))
  if(fokus<.001||start||spar)fokus=0
  const k=breite/hoch,h=start?Math.max(5.5,7.8/k):Math.max(8.34,9.12/k)/(zoom+1.08*fokus)
  cam.left=-h*k;cam.right=h*k;cam.top=h;cam.bottom=-h;cam.updateProjectionMatrix()
  const a=start?.59:höhe-.14*fokus
  cam.position.set(-32*Math.sin(winkel)*Math.cos(a),32*Math.sin(a),32*Math.cos(winkel)*Math.cos(a))
  cam.lookAt(0,start?1.6:.62,0)
  // Auch bei starkem Zoom bleibt die vordere Reihe im Bild.
  const versatz=Math.max(0,6.31-6.31/zoom)*(1-fokus)
  cam.position.x+=fx*fokus*.88-versatz*Math.sin(winkel)
  cam.position.z+=fz*fokus*.88+versatz*Math.cos(winkel)
  cam.position.y+=fokus*.64
  if(effekt)ablauf(t)
  const tempo=1-Math.exp(-Math.min(dt,80)*.0032)
  entwicklung+=(wachstum-entwicklung)*tempo;zentrum.scale.y=entwicklung
  const phase=Math.round(entwicklung*6)+(effekt?.bau?10+Math.min(4,Math.floor((t-effekt.t)/430))*10:0)
  if(phase!==schattenphase){weichlicht.needsUpdate=true;schattenphase=phase}
  abend+=(lichtziel-abend)*tempo
  sc.fog.color.copy(dunst).lerp(nachtluft,abend)
  fluss.value=spar?0:zeit
  strahl.value.copy(sonne).lerp(mond,abend)
  richtung.value.set(Math.sin(winkel),-Math.cos(winkel))
  himmel.intensity=.61-.21*abend;licht.intensity=.76-.35*abend
  licht.color.copy(sonne).lerp(daemmerung,Math.min(1,abend*2)).lerp(mond,Math.max(0,abend*2-1))
  fenster.emissiveIntensity=.14+.58*abend
  lampen.visible=abend>.14;lampen.material.opacity=abend
  leute.rotation.y=zeit*.135;wellen.rotation.y=zeit*.028
  if(zahlung)geld(t)
  if(feier)fest(t)
  wuerfel.visible=u<.77
  if(wuerfel.visible){
   wuerfel.quaternion.copy(cam.quaternion)
   const v=Math.min(1,u/.53)
   dice.rotation.set([[0,0],[1.571,0],[0,-1.571],[0,0],[0,Math.PI],[0,1.571],[-1.571,0]][s.wuerfel][0]+(1-v)**2*12.566,
    [0,0,-1.571,0,Math.PI,1.571,0][s.wuerfel]+(1-v)**2*18.85,0)
   dice.position.y=v<.7?1.65*4*(v/.7)*(1-v/.7):.28*4*((v-.7)/.3)*(1-(v-.7)/.3)
   dice.scale.setScalar((.55+.45*weich(u/.1))*(1-weich((u-.63)/.14)))
  }
  pfeil.visible=kranz.visible=false
  // In der orthografischen Ansicht bleibt die Projektion beim Verschieben
  // entlang der Blickachse gleich. So verdecken hohe Häuser die Figur nicht.
  vorlauf.set(0,0,6).applyQuaternion(cam.quaternion)
  figuren.forEach((f,j)=>{
   const p=s.leute[j];f.visible=!!p&&!p.aus&&!start;if(!f.visible)return
   const v=fahrt,geht=animation?.id===j&&v<1
   const pos=geht?animation.pos+s.wuerfel*v:p.pos
   let rang=0
   if(j!==s.zug){
    for(const l of s.leute)if(!l.aus&&l.pos===p.pos&&(l.id===s.zug||l.id<j))rang++
   }
   const seite=rang%2?1:-1
   const [x,z]=P(pos+seite*Math.ceil(rang/2)*.36,6.31)
   const bogen=(v*s.wuerfel)%1,hub=geht?4*bogen*(1-bogen):0
   const feder=animation?.id===j?.10*Math.exp(-Math.pow((u-2.6)/.046,2)):0
   f.position.set(x,.25+hub*.66+(j===s.zug&&!spar?.075+.065*Math.sin(zeit*4):0),z)
   if(j===s.zug){
    f.position.add(vorlauf)
    pfeil.visible=true;pfeil.position.copy(f.position)
    pfeil.position.y+=2.56+(spar?0:.077*Math.sin(zeit*3.7))
    pfeil.scale.set(1.14,1.51,1.14);pfeil.rotation.y=spar?0:zeit*2.4
    kranz.visible=true;kranz.position.set(x,.32,z).add(vorlauf)
    kranz.scale.setScalar(spar?1:1+.06*Math.sin(zeit*4))
   }
   f.rotation.set(0,-winkel,-hub*.16)
   const mass=j===s.zug?1.25:.9
   f.scale.set(1+feder,1-feder,1+feder).multiplyScalar(mass)
  })
  rad.visible=s.land[7].id>=0&&s.land[7].level>0
  if(rad.visible){radSitz.rotation.z=zeit*.6;radSitz.scale.setScalar(.79+.1*s.land[7].level)}
  verkehr.rotation.y=zeit*.47
  zug.visible=s.bahn||start;zug.position.x=3.86-(zeit*1.98)%10.1
  const kurs=1.35*Math.sin(.17*zeit)
  boot.position.set(9.81*Math.sin(kurs),-.46,9.81*Math.cos(kurs));boot.rotation.y=kurs;boot.rotation.x=spar?0:.048*Math.sin(zeit*2.7)
  const strom=Math.cos(.17*zeit),spurwinkel=kurs-Math.sign(strom)*.145
  kiel.position.set(9.81*Math.sin(spurwinkel),-.625,9.81*Math.cos(spurwinkel))
  kiel.rotation.order='YXZ';kiel.rotation.y=spurwinkel+(strom>0?Math.PI:0)
  kiel.material.opacity=Math.abs(strom)*.91
  wetter.visible=!spar&&(welt===4||s.runde%5===3)
  if(wetter.visible){
   for(let j=0;j<180;j++){
    punkte[j*3]=j*13.79%20-10+Math.sin(j+zeit)*.38;punkte[j*3+2]=j*7.24%20-10
    punkte[j*3+1]=9-(j*4.28+zeit*(welt===4?1.3:7))%9
   }
   regen.attributes.position.needsUpdate=true
  }
  ausrichten();gl.render(sc,cam)
 }
 const kontakte=new Map()
 let abstand=0
 const distanz=()=>{const [a,b]=kontakte.values();return Math.hypot(a[0]-b[0],a[1]-b[1])}
 node.onpointerdown=e=>{
  if(start||kontakte.size>=2)return
  kontakte.set(e.pointerId,[e.clientX,e.clientY]);node.setPointerCapture(e.pointerId)
  if(kontakte.size===2){finger=null;abstand=distanz();umsehen()}
  else finger=[e.clientX,e.clientY,winkel,höhe]
 }
 node.onpointermove=e=>{
  if(!kontakte.has(e.pointerId))return
  kontakte.set(e.pointerId,[e.clientX,e.clientY])
  if(kontakte.size===2){
   const d=distanz()
   if(abstand>0)zoom=Math.max(.85,Math.min(2.4,zoom*d/abstand))
   abstand=d;neu=true;return
  }
  if(!finger)return
  const dx=e.clientX-finger[0],dy=e.clientY-finger[1]
  if(Math.abs(dx)+Math.abs(dy)<6)return
  umsehen();ziel=finger[2]+dx*.009;höhe=Math.min(1.47,Math.max(.54,finger[3]+dy*.005));neu=true
 }
 node.onlostpointercapture=node.onpointercancel=e=>{if(kontakte.delete(e.pointerId)){finger=null;if(halt)umsehen()}}
 node.onpointerup=e=>{
  if(!kontakte.delete(e.pointerId))return
  if(halt)umsehen()
  if(!finger)return
  const f=finger;finger=null
  if(Math.hypot(e.clientX-f[0],e.clientY-f[1])>8)return
  const r=node.getBoundingClientRect(),ray=new T.Raycaster()
  ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},cam)
  const v=ray.ray.intersectPlane(new T.Plane(new T.Vector3(0,1,0),-.2),new T.Vector3())
  if(v&&Math.hypot(v.x,v.z)>5.5&&Math.hypot(v.x,v.z)<8.6)waehle((Math.round(Math.atan2(v.x,v.z)*n/tau)+n)%n)
 }
 node.addEventListener('webglcontextrestored',()=>{weichlicht.needsUpdate=true;neu=true})
 requestAnimationFrame(bild)
 return {anzeigen,feiern(){if(!spar){halt=false;feier=performance.now();zoom=zoomZiel=1;neu=true}},
  ansehen(i){umsehen();rueckkehr+=2000;ziel=naechsterWinkel(-A(i));zoom=2.02;höhe=.77;neu=true},
  zoom(){zoomZiel=zoom=zoom===1?1.49:1;neu=true},reset(){feier=0;sterne.visible=false;zoom=1;höhe=.9;folgen()}}
}
function einfach(node,waehle){
 const g=node.getContext('2d')
 let s,vorne=0,n=18
 const P=(i,r)=>[Math.sin(i*tau/n)*r,Math.cos(i*tau/n)*r]
 function anzeigen(state,intro){
  n=state.land.length
  node.setAttribute('aria-label','Stadtplan mit '+n+' Feldern.')
  vorne=intro?0:state.leute[state.zug].pos
  s=state;node.width=node.height=740;g.fillStyle='#16344b';g.fillRect(0,0,740,740)
  for(let i=0;i<n;i++){
   const [x,z]=P(i-vorne,303),q=s.land[i]
   g.fillStyle=farben[q.id]||'#ddcfa5';g.beginPath();g.arc(370+x,370+z,n===24?36:48,0,tau);g.fill()
   g.fillStyle='#132539';g.font='bold 26px sans-serif';g.textAlign='center';g.fillText(icons[i]||i,370+x,373+z)
   if(q.level)g.fillText('★'.repeat(q.level),370+x,400+z)
  }
  for(const p of s.leute){const [x,z]=P(p.pos-vorne,p.id===s.zug?224:178-p.id*29);g.fillStyle=farben[p.id];g.beginPath();g.arc(370+x,370+z,15,0,tau);g.fill()}
 }
 node.onclick=e=>waehle((Math.round(Math.atan2(e.offsetX/node.clientWidth-.5,e.offsetY/node.clientHeight-.5)*n/tau)+n+vorne)%n)
 return {anzeigen,zoom(){},reset(){}}
}
