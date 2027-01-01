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
// Eine gemeinsame Gruppe für die beweglichen Kulissen. Das Gelände selbst
// bleibt instanziert, auch wenn die Kabine oder der Fisch vorbeizieht.
export function motive({T,gruppe,box,oval,zyl,stange},welt){
 const root=gruppe(welt),weiss='#fff5cc',gold='#ffb72b',dunkel='#173548';
 const regen=new T.BufferGeometry(),punkte=new Float32Array(96*3);
 regen.setAttribute('position',new T.BufferAttribute(punkte,3));
 const flocken=new T.Points(regen,new T.PointsMaterial({color:0xffffff,size:.07,transparent:true,opacity:.76,depthWrite:false}));
 flocken.frustumCulled=false;welt.add(flocken);
 let tag,kulisse,fisch,welle,nebel,tor,rad,teich,fall,brise;
 function bauen(b,fest){
  root.clear();tag=b.thema;teich=b.teile.find(o=>o[0]==='wasser');
  kulisse=gruppe(root);fisch=welle=nebel=tor=rad=fall=brise=null;
  const tief=b.xxl?-20:-9;
  const meer=tag===1||b.tropen;
  flocken.material.color.set(tag===1?'#ff96c0':tag===3?'#ff8a27':tag===2?'#97edff':'#fff6ca');
  flocken.material.size=tag===1?.108:tag===2?.042:.064;
  if(tag===0||tag===5||b.cup){
   stange(fest,-5,3.7,tief,5,4.9,tief,.035,dunkel);
   for(const d of [-1,1])zyl(fest,dunkel,5*d,1.92,tief,.105,4.9);
   box(kulisse,'#be3036',0,-.89,0,1.24,.94,.88);
   box(kulisse,'#91d4ef',0,-.78,.45,1.07,.46,.045);
   box(kulisse,weiss,0,-.36,0,1.39,.13,1.07);
   zyl(kulisse,dunkel,0,-.19,0,.037,.41);
   kulisse.position.z=tief;
   if(!b.werk){
    fall=gruppe(root,-4.45,0,-2);
    box(fall,'#488399',0,.6,0,1.55,2,1.44);
    for(let i=0;i<4;i++)box(fall,i%2?'#76daec':'#caf7ff',-.47+.28*i,.66,.77,.27,1.88,.15);
    for(let i=0;i<4;i++)oval(fall,weiss,-.48+.29*i,-.01,1.02,.38,.16,.41);
   }
  }else if(tag===2){
   box(kulisse,'#372274',0,0,0,1.64,.4,.68);box(kulisse,'#5bfafa',0,.26,0,.97,.23,.56);
   box(kulisse,'#ff5dab',-.95,0,0,.48,.16,.48);
   kulisse.position.set(0,2.71,tief);
  }else if(b.tropen){
   oval(kulisse,'#ff4221',0,0,0,.18,.24,.44);
   oval(kulisse,gold,0,.16,-.37,.14,.096,.17);
   for(const d of [-1,1])oval(kulisse,'#27ade7',.31*d,.06,0,.45,.06,.21);
   brise=gruppe(root,4.54,0,1.8);
   zyl(brise,'#7e4e36',0,.84,0,.13,2.39);
   for(let j=0;j<6;j++)oval(brise,'#46b65a',.6*Math.cos(j*1.047),1.97,.6*Math.sin(j*1.047),.91,.14,.29).rotation.y=-j*1.047;
  }
  if(teich||meer||tag===3){
   const [,x,z,r,d]=teich||['',-4.4,0,.73,1.19];
   welle=gruppe(root,x,teich?.032:-.16,z);
   for(let j=0;j<5;j++)oval(welle,tag===3?'#ffd356':'#c8ffff',Math.cos(j*2)*r*.5,0,Math.sin(j*2)*d*.61,r*.14,.009,.019);
   if(meer){
    fisch=gruppe(root);
    oval(fisch,'#ff7b24',0,0,0,.22,.048,.089);oval(fisch,weiss,.055,0,0,.055,.051,.094);
    oval(fisch,'#f5501c',-.23,0,0,.085,.028,.13);
   }
  }
  if(tag===3){
   nebel=gruppe(root,2.7,.7,tief);
   for(let i=0;i<6;i++)oval(nebel,i%2?'#f58542':'#a66760',0,0,0,.26,.27,.28);
  }
  if(b.werk){
   tor=gruppe(root,0,.23,1);
   for(let j=0;j<12;j++)box(tor,j%2?'#bf7341':'#f1ac61',-1.1+j*.2,.045,0,.19,.12,.15);
   rad=gruppe(root,1.36,.72,1);
   zyl(rad,gold,0,0,0,.57,.14).rotation.x=Math.PI/2;
   for(let j=0;j<10;j++)box(rad,dunkel,.58*Math.cos(j*.628),.58*Math.sin(j*.628),0,.22,.13,.16).rotation.z=j*.628;
   zyl(rad,dunkel,0,0,0,.2,.19).rotation.x=Math.PI/2;
  }
 }
 function zeit(t,b,phase,wenig){
  const s=t*.001;
  if(tor){tor.rotation.z=phase;tor.position.x=-1.16+1.16*Math.cos(phase);tor.position.y=.23+1.16*Math.sin(phase);rad.rotation.z=-phase*2}
  if(tag===0||tag===5||b.cup){kulisse.position.x=Math.sin(s*.43)*4.34;kulisse.position.y=4.3+.12*kulisse.position.x}
  if(tag===2)kulisse.position.x=(s*2.64)%17-8.5;
  if(b.tropen){
   kulisse.position.set(Math.sin(s*.62)*5,2.84+.36*Math.sin(3*s),-7+1.2*Math.cos(s*.6));
   kulisse.rotation.y=s*.62-1.57;kulisse.rotation.z=.24*Math.cos(s*3.4);brise.rotation.z=.08*Math.sin(s*1.25);
  }
  if(nebel)nebel.children.forEach((o,i)=>{
   const v=(s*.73+i*.51)%3;
   o.position.set(.38*Math.cos(s+i),v*1.44,Math.sin(s+i)*.36);
   o.scale.setScalar(Math.sin(v*1.047)*.33);
  });
  if(fall)for(let j=1;j<5;j++)fall.children[j].scale.y=1.93+.12*Math.sin(s*8+j);
  if(welle)welle.scale.z=.93+.19*Math.sin(s*2.13);
  if(fisch){
   const q=.68*s;
   fisch.position.set(welle.position.x+.53*(teich?.[3]||1)*Math.sin(q),welle.position.y+.006,welle.position.z+.36*(teich?.[4]||1)*Math.cos(q));
   fisch.rotation.y=q;
  }
  flocken.visible=!!t&&!wenig&&(tag!=null||b.nr%3===1);
  if(!flocken.visible)return;
  const feuer=tag===3;
  for(let i=0;i<96;i++){
   const y=(i*3.171+s*(feuer?1.24:tag===2?4:.58))%5;
   punkte[i*3]=(i*3.712)%13-6.5+.28*Math.sin(s+i);
   punkte[i*3+1]=feuer?y:5-y;
   punkte[i*3+2]=((i*7.39)%17-8.5)*(b.xxl?2:1);
  }
  regen.attributes.position.needsUpdate=true;
 }
 return {bauen,zeit};
}
