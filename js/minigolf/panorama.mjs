// Eine wiederverwendbare Textur für die Umgebung. Die Fernkulisse und die
// kleinen Modelle teilen sich die Instanzen der jeweiligen Bahn.
export const farbenReise=[
 ['#a3d7eb','#ecf9ff','#a6d4e4','#caf5fc','#c3f1ff','#dbfaf9'],
 ['#ffcfb3','#32726b','#629c80','#ffedd1','#e5f8ba','#a6653a'],
 ['#251b50','#151939','#4b3185','#c5b7ff','#a9bbff','#465887'],
 ['#ff9a68','#371c2e','#e94119','#ffbb7b','#ffac76','#5b3635'],
 ['#0b0929','#141033','#312b77','#b5baff','#9cd8ff','#55588a'],
 ['#ffb689','#342d4c','#bf6a77','#ffdfad','#d4f1d4','#514169']
];
export function panorama({T,mesh,oval,box,zyl,stange},welt){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=768;
 const g=canvas.getContext('2d'),map=new T.CanvasTexture(canvas);
 map.anisotropy=2;
 const grund=mesh(welt,new T.PlaneGeometry(36,36),new T.MeshBasicMaterial({map}),0,-.32,0);
 grund.rotation.x=-Math.PI/2;grund.castShadow=false;grund.visible=false;
 const punkt=new T.BufferGeometry(),orte=[];
 for(let i=0;i<100;i++)orte.push(Math.sin(i*22.37)*7,((i*31)%97)/20,Math.cos(i*37.38)*9);
 punkt.setAttribute('position',new T.Float32BufferAttribute(orte,3));
 const staub=new T.Points(punkt,new T.PointsMaterial({size:.052,transparent:true,opacity:.72,depthWrite:false}));
 welt.add(staub);staub.visible=false;
 let modus;
 function bauen(brett,b,licht){
  modus=b.thema??b.welt;
  grund.scale.y=b.xxl?1.8:1;
  const versatz=b.xxl?11:0;
  grund.visible=staub.visible=modus!=null;
  if(!grund.visible)return;
  const n=b.nr,[himmel,basis,glanz,sonne,gras,rand]=farbenReise[modus];
  const tag=n%3,stein='#535262',rot='#c93e30',gold='#ffba47',weiss='#fff8df',holz='#75422d',nacht='#201e38';
  welt.background=new T.Color(himmel);licht.color.set(sonne);
  staub.material.color.set([weiss,'#ffb8da','#39fbff','#ffb03e','#e6deff','#ffdfa6'][modus]);
  let seed=97+31*n+modus*478;
  const los=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  const B=(...a)=>box(brett,...a),O=(...a)=>oval(brett,...a),Z=(...a)=>zyl(brett,...a);
  g.fillStyle=basis;g.fillRect(0,0,768,768);
  for(let j=0;j<1400;j++){
   const x=los()*768,y=los()*768;
   g.fillStyle=modus===4?weiss:glanz;g.globalAlpha=.15+los()*.65;
   if(modus===2){
    g.fillRect(Math.floor(x/27)*27,y,1,31);g.fillRect(x,Math.floor(y/27)*27,28,1);
   }else if(modus===3){
    g.beginPath();g.moveTo(x,y);for(let i=0;i<6;i++)g.lineTo(x+los()*12,y+6*i);
    g.strokeStyle=j%3?glanz:gold;g.lineWidth=.7+los()*2.1;g.stroke();
   }else{
    g.beginPath();g.ellipse(x,y,modus===4?los()*1.3:los()*12,modus===0||modus===5?los()*7:los()*1.4,los()-.5,0,6.29);g.fill();
   }
  }
  g.globalAlpha=1;map.needsUpdate=true;
  // Die Kante folgt auch den schmalen Flusskurven.
  for(const [x,z,u,v] of b.rand){
   const anzahl=Math.ceil(Math.hypot(u-x,v-z)*1.45);
   for(let j=0;j<anzahl;j++){
    const X=x+(u-x)*j/anzahl,Y=z+(v-z)*j/anzahl;
    if(modus===2||modus===4){
     B(rand,X,-.24,Y,.94,.4,.94);
     B(j%3?glanz:'#48fff6',X,-.158,Y,.96,.058,.96);
    }else O(modus===1&&j%2?'#79ac56':rand,X,-.27,Y,.56+.21*los(),.23,.71);
   }
  }
  function tanne(x,z,h){
   Z(holz,x,.38,z,.11,1.13);
   for(let j=0;j<3;j++){
    const r=h*(.33-.064*j);
    O('#1a6057',x,h*(.31+j*.22),z,r,h*.26,r);
    O('#e4fbff',x,h*(.39+j*.22),z,r*.95,h*.22,r*.96);
   }
  }
  function kirschbaum(x,z,h){
   Z(holz,x,h*.38,z,.139,h);
   for(let j=0;j<7;j++){
    const a=j*2.4,X=x+Math.cos(a)*.63,Y=h+.33*Math.cos(j),V=z+Math.sin(a)*.69;
    stange(brett,x,h*.53,z,X,Y,V,.06,holz);
    O(['#ffaccd','#f47899','#ffdfdc'][j%3],X,Y,V,.61,.46,.5);
   }
  }
  function turm(x,z,h){
   B(nacht,x,h/2-.3,z,1,h+.1,1.05);
   const c=['#35ffee','#ff55cf','#ffd855'][Math.floor(los()*3)];
   for(let j=0;j<h*2;j++){
    B(c,x,j*.46,z+.54,.8,.08,.03);B(c,x-Math.sign(x)*.51,j*.46,z,.03,.08,.78);
   }
   B(c,x,h-.12,z,1.05,.1,1.1);Z(nacht,x,h+.19,z,.045,.56);
   O('#ff4950',x,h+.49,z,.085,.085,.085);
  }
  function vulkan(x,z,h){
   for(let j=0;j<5;j++)Z(j===4?'#67282c':'#482932',x,h*(.08+j*.18),z,h*(.54-j*.077),h*.22);
   Z('#ff471f',x,h*.921,z,h*.21,.085);Z('#ffcf36',x,h*.94,z,h*.14,.089);
   for(let j=0;j<6;j++)O(j%2?gold:rot,x+.48*los()-.24,h+los()*.87,z+.21,.068,.086,.067);
  }
  function planet(x,z,r){
   const y=r*.62;
   O(['#ff9169','#6cdcf2','#bd83ff'][tag],x,y,z,r,r,r);
   for(let j=0;j<38;j++){
    const a=j*Math.PI/19;
    O(j%3?weiss:gold,x+1.56*r*Math.cos(a),y+.38*r*Math.cos(a),z+r*1.53*Math.sin(a),r*.17,.042,r*.17);
   }
  }
  for(const d of [-1,1]){
   for(let j=0;j<(b.xxl?11:5);j++){
    const x=d*(4.01+los()*1.14),z=b.xxl?-16+j*3.15+los()*.72:-6.4+j*2.84+los()*.72,h=.89+los()*1.51;
    if(modus===0||modus===5){
     if(b.xxl||j<4)tanne(x,z,h);
     O(weiss,x,-.24,z,.86,.32,.83);
    }else if(modus===1){
     O('#6a9e48',x,-.27,z,1,.32,1);
     if((n+j)%3===0&&(b.xxl||j<4))kirschbaum(x,z,h);
     else{
      Z(stein,x,.33,z,.14,.82);B(gold,x,.93,z,.38,.39,.38);
      B(nacht,x,1.18,z,.68,.12,.68);B(stein,x,1.29,z,.39,.12,.39);
      for(let k=0;k<4;k++)O('#ff98b4',x+.45*Math.sin(k*2),.07,z+.42*Math.cos(k*2),.12,.13,.12);
     }
    }else if(modus===2){
     turm(x,z,h*.73);turm(x+d*2.1,z+1,1.2+los()*3.8);
    }else if(modus===3){
     for(let k=0;k<4;k++){
      const q=los()*h;
      Z(stein,x+.4*Math.sin(k*2),q*.5-.3,z+.4*Math.cos(k*2),.31,q);
      Z(k%2?rot:gold,x+.4*Math.sin(k*2),q-.31,z+.4*Math.cos(k*2),.29,.046);
     }
    }else{
     O('#737590',x,.11,z,.56,.46,.65);
     for(let k=0;k<5;k++)O('#454964',x+.31*Math.sin(k*2),.47,z+.39*Math.cos(k*2),.13,.084,.144);
     if(j%2===0){
      Z(weiss,x,.75,z,.04,1.1);B('#41eee6',x+d*.26,1.14,z,.55,.31,.05);
     }
    }
   }
   const x=d*(2.45+.39*Math.sin(n)),z=-8.48-versatz;
   if(modus===0||modus===5){
    for(let k=0;k<5;k++){
     const a=d*(.8+k*1.5),h=1.6+los()*3.45;
     O('#7f99b5',a,.1,-13-versatz,1.84,h,1.87);O(weiss,a,h*.85,-13-versatz,1.14,h*.34,1.26);
    }
    if(d===1||tag===0){
     B(holz,x,.47,z,2.4,1.54,1.71);
     for(const k of [-1,1]){
      B(rot,x+k*.67,1.54,z,1.72,.21,2.06).rotation.z=-k*.47;
      B(weiss,x+k*.67,1.68,z,1.74,.16,2.09).rotation.z=-k*.47;
      B(gold,x+k*.71,.71,z+.87,.43,.46,.032);
     }
     B(nacht,x,.42,z+.88,.41,.88,.055);
    }else tanne(x,z,2.7);
   }else if(modus===1){
    kirschbaum(x,z,1.67+los()*.81);
    Z(rot,d*1.07,1.2,z,.13,2.95);
    Z(nacht,d*1.07,.11,z,.19,.84);
   }else if(modus===2){
    for(let j=0;j<6;j++)turm(d*(.64+j*1.21),-9-versatz-los()*2,1+los()*3.84);
   }else if(modus===3)vulkan(x,z,1.8+los()*1.66);
   else if(d<0)planet(x,z,1.41+.23*tag);
   else{
    Z(weiss,x,1.14,z,.46,2.4);Z(rot,x,.35,z,.49,.24);
    O(rot,x,2.39,z,.46,.77,.46);O('#418ace',x,1.63,z+.42,.24,.24,.091);
    for(const k of [-1,1])B(rot,x+k*.53,.46,z,.27,1.13,.29).rotation.z=k*.35;
   }
  }
  if(modus===1){
   B(rot,0,1.94,-8.48-versatz,3.25,.17,.26);B(rot,0,2.58,-8.48-versatz,3.94,.24,.39);B(nacht,0,2.76,-8.48-versatz,4.17,.16,.54);
   B(gold,0,2.27,-8.24-versatz,.34,.61,.08);
  }
  return gras;
 }
 return {bauen,zeit(t){
  if(!grund.visible)return;
  staub.rotation.y=t*.000039;staub.position.y=.39*Math.sin(t*.001);
 }};
}
