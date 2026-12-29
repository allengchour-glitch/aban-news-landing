// Die Küstenlinie folgt der spielbaren Kontur. Felsen, Pflanzen und Bauwerke
// werden mit dem Bahnmodell gebündelt. Nur die Brandung bewegt sich pro Bild.
export function inselwelt({T,box,oval,stange,zyl,mesh,gruppe},welt){
 const wasser=new T.ShaderMaterial({
  uniforms:{zeit:{value:0},tief:{value:new T.Color()},nah:{value:new T.Color()}},
  vertexShader:`varying vec2 p;
  void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 p;uniform float zeit;uniform vec3 nah,tief;
  void main(){
   float a=sin(p.y*4.+zeit+p.x*.91)+.6*cos(p.x*2.-zeit+p.y);
   float b=sin(p.y*15.-zeit*1.41+a)*cos(p.x*4.+a);
   float rand=length(p*vec2(.192,.12))+.024*a;
   vec3 farbe=mix(nah,tief,smoothstep(.83,1.72,rand));
   farbe+=.052*a+.24*smoothstep(.81,.98,b)+.46*(1.-smoothstep(.0,.048,abs(rand-1.)));
   gl_FragColor=vec4(farbe,1.);
  }`
 });
 const meer=mesh(welt,new T.PlaneGeometry(108,108),wasser,0,-.27,0);
 meer.rotation.x=-Math.PI/2;meer.castShadow=false;meer.visible=false;
 const holz='#78402c',sand='#ffda88',creme='#fff6cf',blau='#173353',rot='#e84831',jade='#0a7961',gold='#ffb53c';
 const paletten=[
  [0x0875a4,0x38e8cf,'#d5ffc5'],[0x006b92,0x16ccb6,'#c4ffe2'],[0x2546a5,0x41caff,'#daffba'],
  [0x0e554d,0x49ab83,'#a7e393'],[0x262958,0x27cbcc,'#80d8ff'],[0x401d40,0xff7133,'#ffba87'],
  [0x175494,0x5aeeed,'#fffabb'],[0x4c4994,0xe69169,'#ffd19d'],[0x170f40,0x774fbf,'#b6bbff']
 ];
 function bauen(g,b){
  meer.visible=!!b.tropen;
  if(!b.tropen){welt.background=null;return}
  welt.background=new T.Color(['#a6e9ff','#ffce92','#bcefff','#96cdb6','#34385e','#eb865a','#b8ebff','#ffbd91','#361d5c'][b.nr]);
  const n=b.nr,[a,c,tinte]=paletten[n];
  wasser.uniforms.tief.value.setHex(a);wasser.uniforms.nah.value.setHex(c);
  let seed=103+n;
  const los=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  const kugel=(...p)=>oval(g,...p),block=(...p)=>box(g,...p),mast=(...p)=>zyl(g,...p);
  const fels=n===5?'#493136':n===4?'#374668':'#926658';
  const strand=n===5||n===4?fels:n===8?'#82679d':sand;
  function palme(x,z,h){
   const s=Math.sign(x),a=x+.42*s;
   stange(g,x,-.24,z,a,h,z,.113,holz);
   for(let i=1;i<8;i++)mast('#b4723b',x+.42*s*i/8,h*i/8,z,.124,.055);
   for(let i=0;i<9;i++){
    const w=i*2.4;
    for(let j=0;j<2;j++){
     const r=j?.92:.38;
     const m=kugel([jade,'#70bc43','#129b74'][i%3],a+Math.cos(w)*r,h+.14*(i%2)-j*.11,z-Math.sin(w)*r,.51,.087,j?.17:.24);
     m.rotation.order='YXZ';m.rotation.y=w;m.rotation.z=j?-.55:.31;
    }
   }
   for(let i=0;i<3;i++)kugel('#a45728',a+.17*Math.cos(i*2),h-.21,z+.17*Math.sin(i*2),.155,.175,.155);
  }
  function fackel(x,z){
   mast(holz,x,.53,z,.07,1.15);mast(gold,x,1.08,z,.16,.15);
   kugel('#ff641e',x,1.28,z,.154,.31,.15);kugel('#fff9a4',x,1.28,z+.087,.102,.21,.101);
  }
  function koralle(x,z,h){
   for(let i=-1;i<=1;i++){
    const farbe=i?'#ff6462':'#ffab63';
    stange(g,x,-.2,z,x+i*.36,h*.57,z,.09,farbe);
    stange(g,x+i*.36,h*.57,z,x+i*.36,h-.23*Math.abs(i),z,.095,farbe);
    kugel(creme,x+i*.36,h-.23*Math.abs(i),z,.098,.121,.099);
   }
  }
  for(const [x,z,u,v] of b.rand){
   const l=Math.ceil(Math.hypot(u-x,v-z)*1.8);
   for(let i=0;i<l;i++){
    const X=x+(u-x)*i/l,Z=z+(v-z)*i/l;
    kugel(strand,X,-.24,Z,.78+los()*.23,.196,.96);
    for(let j=0;j<2;j++)kugel(j?creme:gold,X+(los()-.5)*1.23,-.058,Z+(los()-.5)*1.17,.064,.049,.054);
   }
  }
  for(const d of [-1,1]){
   for(let j=0;j<6;j++){
    const x=d*(4.08+los()*.83),z=-6.5+j*2.38+.73*los();
    kugel(strand,x,-.38,z,.58+los()*.53,.42,.64+los()*.79);
    for(let k=0;k<5;k++){
     const w=k*2.4,r=.36+los()*.45;
     kugel(k%2?fels:strand,x+r*Math.sin(w),-.15,z+r*Math.cos(w),.22,.18+los()*.16,.29);
    }
    if(j===0||j===2&&n!==5||j===4&&n===3)palme(x,z,1.6+los()*1.23);
    if(n===0||n===2||n===7)koralle(x,z+.37,.52+los()*.41);
    if(n===8||n===5)fackel(x,z);
    for(let i=-2;i<=2;i++){
     kugel(i%2?jade:'#6fba38',x+i*.14,.19,z,.12,.47,.13).rotation.z=-i*.53;
     if(i%2)kugel(n===4?'#74f2ff':rot,x+i*.2,.48,z+.08,.09,.09,.1);
    }
   }
   for(let i=0;i<6;i++){
    const x=d*(5+los()*6),z=-12-los()*7,h=.83+los()*3.4;
    kugel('#397c79',x,-.76,z,2.25,h,1.89);
    kugel('#76a649',x,h*.69-.55,z,1.62,h*.34,1.39);
   }
   const x=d*2.32,z=-8.24;
   kugel(strand,x,-.38,z,2.38,.54,1.13);
   if(n===0){
    for(let j=0;j<6;j++)koralle(x+.59*(j-3),z+los()*.38,.52+los()*1.43);
   }else if(n===1){
    stange(g,x,0,z,x,1.88,z,.112,holz);block(holz,x,1.81,z,1.52,.12,.21);
    for(const k of [-1,1]){
     const a=x+k*.4;
     kugel(k===1?rot:gold,a,2.16,z,.26,.39,.24);
     kugel(k===1?gold:jade,a,2.5,z,.224,.22,.21);
     kugel(blau,a+.14*d,2.47,z+.16,.116,.105,.107);
     kugel(blau,a,2.57,z+.202,.039,.04,.045);
     kugel('#166faf',a-.13*d,2.12,z+.13,.17,.28,.12);
    }
   }else if(n===2||n===4){
    for(let j=-2;j<=2;j++){
     const h=2.4+los()*1.14;
     kugel(fels,x+j*.57,.04,z,.75,h,.81);
     if(n===2){
      block(j%2?'#5addea':'#a7fcff',x+.37*j,1.16,z+.71,.37,2.39,.28);
      kugel(creme,x+.37*j,.18,z+.88,.41,.22,.34);
     }else block(j%2?'#24e1bb':'#75e9f3',x+.48*j,.71,z+.73,.29,1.6+los(),.29).rotation.z=-j*.21;
    }
   }else if(n===3){
    for(let j=-1;j<=1;j++){
     for(let k=-1;k<=1;k++)stange(g,x+j+k*.48,.04,z+.6,x+j,1.58,z,.086,holz);
     kugel(j?jade:'#78ad32',x+j,1.97,z,1.15,.84,.86);
    }
   }else if(n===5){
    for(let j=0;j<7;j++)mast(j===6?'#ff5019':fels,x,.28+j*.38,z,2.05-j*.22,.49);
    mast(gold,x,2.87,z,.49,.12);
    for(let j=0;j<10;j++)kugel('#ff9e39',x+los()-.5,2.96+los(),z,.067,.09,.068);
   }else if(n===6){
    mast(holz,x,1.5,z,.068,3);
    for(let j=0;j<8;j++)block(j%2?creme:'#ff704d',x+d*(j+1)*.094,1.6+j*.16,z,(8-j)*.187,.16,.062);
    kugel(rot,x,.27,z,1.39,.28,.41);
   }else if(n===7){
    for(let j=0;j<4;j++)block(j%2?holz:'#aa6940',x,.2+.21*j,z,2.35+j*.34,.2,1.09).rotation.z=d*.18;
    stange(g,x,0,z,x+d*.42,3.7,z,.093,holz);
    block(blau,x+.91*d,3.17,z,1.31,.84,.065);kugel(creme,x+.91*d,3.18,z+.05,.22,.24,.044);
    for(const k of [-1,1])kugel(blau,x+.91*d+k*.087,3.21,z+.097,.046,.06,.034);
   }else{
    for(let j=0;j<6;j++)block(j%2?'#573966':'#704584',x,.2+.32*j,z,3.01-j*.36,.32,1.8-j*.17);
    mast(gold,x,2.19,z,.37,.58);fackel(x-d*.97,z+.84);
   }
  }
  if(n===8){
   kugel(gold,0,2.63,-9,1.22,1.22,.13);
   kugel('#281a49',0,2.69,-8.8,1.11,1.11,.14);
  }
  return tinte;
 }
 return {bauen,zeit:t=>{wasser.uniforms.zeit.value=t*.001}};
}
