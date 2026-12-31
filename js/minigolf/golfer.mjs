import {palette,teile} from './golfer-daten.mjs?v=1';

export function golfer({T,gruppe,mesh,oval,schatten},welt){
 const wurzel=gruppe(welt),stoff=new T.MeshPhongMaterial({vertexColors:true,shininess:21,specular:0x17151b});
 const farben=palette.map(c=>new T.Color(c)),netze=[];
 function gelenk(name,parent){
  const [ort,n,daten]=teile[name],teil=gruppe(parent,...ort);
  // Vier 16-Bit-Werte je Punkt (x, y, z, Farbe), danach die Dreiecke.
  const roh=Uint8Array.from(atob(daten),c=>c.charCodeAt(0)).buffer;
  const v=new Int16Array(roh,0,n*4),xyz=new Float32Array(n*3);
  for(let i=0;i<n;i++)for(let j=0;j<3;j++)xyz[i*3+j]=v[i*4+j]/4096;
  const g=new T.BufferGeometry(),rgb=new T.BufferAttribute(new Float32Array(n*3),3);
  g.setAttribute('position',new T.BufferAttribute(xyz,3));
  g.setAttribute('color',rgb);
  g.setIndex(new T.BufferAttribute(new Uint16Array(roh,n*8),1));
  g.computeVertexNormals();
  netze.push({v,rgb});
  mesh(teil,g,stoff,0,0,0);
  return teil;
 }
 const stand=gelenk('stand',wurzel),beine=stand.children[0];
 const rumpf=gelenk('rumpf',stand);
 const kopf=gelenk('kopf',rumpf),arm=gelenk('arm',rumpf);
 const boden=oval(stand,schatten,0,.007,0,.37,.007,.51);
 const kleidung=[
  ['#d38b60','#099e9a','#372235'],['#915941','#f26938','#291e26'],
  ['#ffcc9e','#3976cf','#8b4826'],['#f1bb8a','#ae5290','#614133']
 ];
 let zuletzt=-1;
 function wechsel(i,set=0){
  if(i+4*set===zuletzt)return;
  zuletzt=i+4*set;
  farben[8].set(['#adcdd6','#ffc252','#89edee','#e6a4ff'][set]);
  const [haut,trikot,haar]=kleidung[i];
  farben[1].set(haut);farben[3].set(trikot);farben[5].set(haar);
  for(const {v,rgb} of netze){
   for(let j=0;j<rgb.count;j++)farben[v[4*j+3]].toArray(rgb.array,j*3);
   rgb.needsUpdate=true;
  }
 }
 wechsel(0);
 return {wurzel,rumpf,kopf,arm,wechsel,schritte:[beine,boden]};
}

export function golfbaelle({T,mesh},welt,farben){
 const c=document.createElement('canvas');c.width=512;c.height=256;
 const p=c.getContext('2d');
 p.fillStyle='#fff';p.fillRect(0,0,512,256);
 for(let i=0;i<16;i++){
  const y=8+i*16,n=Math.round(32*Math.sin(Math.PI*y/256));
  for(let j=0;j<n;j++){
   const x=(j+.25+.5*(i%2))*512/n;
   for(const u of [x,x-512,x+512]){
    p.save();p.translate(u,y);p.scale(32/n,1);
    const g=p.createRadialGradient(0,0,0,0,0,7);
    g.addColorStop(0,'#333');g.addColorStop(1,'#fff');
    p.fillStyle=g;p.fillRect(-7,-7,14,14);p.restore();
   }
  }
 }
 const relief=document.createElement('canvas');relief.width=512;relief.height=256;relief.getContext('2d').drawImage(c,0,0);
 const bumpMap=new T.CanvasTexture(relief),kugel=new T.SphereGeometry(.175,32,22);
 bumpMap.wrapS=T.RepeatWrapping;
 p.fillStyle='#fff';p.fillRect(0,0,512,256);
 p.fillStyle='#445979';p.fillRect(0,119,512,5);p.fillRect(0,132,512,5);
 for(let j=0;j<6;j++){p.beginPath();p.arc(j*85,98,7,0,Math.PI*2);p.fill()}
 const muster=new T.CanvasTexture(c);

 return farben.map(color=>mesh(welt,kugel,new T.MeshPhongMaterial({
  color,map:muster,bumpMap,bumpScale:.003,shininess:69,specular:0x767676
 }),0,0,0));
}
