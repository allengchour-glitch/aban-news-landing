import {farbenReise} from "./panorama.mjs?v=974417734666";
// Feststehende Kamera. Gelände, Holz, Schatten und Vegetation nur beim Bahnwechsel zeichnen.
import {schlag,tick,bruecke} from './physik.mjs?v=9fabcab20f1f';
export const farben=['#fffdf4','#ff8440','#58d4ff','#f79af2'];
export function szene(feld){
 const boden=feld.querySelector('canvas'),film=feld.querySelectorAll('canvas')[1];
 let ctx,w,h,s,mitte,b,seed;
 const zuf=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const sk=z=>s/(1-z*(b.xxl?.006:.022));
 function ort(x,z,y=0){const f=sk(z);return [w/2+f*x,mitte+f*(.765*z-.655*y)]}
 function flaeche(p,c){
  ctx.beginPath();p.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fillStyle=c;ctx.fill();
 }
 function oval(x,y,a,d,c){
  ctx.beginPath();ctx.ellipse(x,y,a,d,0,0,Math.PI*2);ctx.fillStyle=c;ctx.fill();
 }
 function linie(p,c,d){
  ctx.beginPath();p.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
  ctx.lineWidth=d;ctx.lineJoin='round';ctx.lineCap='round';ctx.strokeStyle=c;ctx.stroke();
 }
 function verlauf(x,y,u,v,...farben){
  const g=ctx.createLinearGradient(x,y,u,v);
  farben.forEach((c,i)=>g.addColorStop(i/(farben.length-1),c));return g;
 }
 function kugel(x,z,y,c,r=.187){
  const d=sk(z)*r,[u,v]=ort(x,z,y+r);
  oval(...ort(x-y*.31-.05,z+.08),d*1.15,d*.77,'#00291e60');
  const gl=ctx.createRadialGradient(u+d*.37,v-.49*d,0,u,v,d);
  gl.addColorStop(0,'white');gl.addColorStop(.38,c);gl.addColorStop(.69,c);gl.addColorStop(1,'#293e52');
  oval(u,v,d,d,gl);
  for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)if(i*i+j*j<6)oval(u+i*d*.32,v+j*d*.33,d*.073,d*.074,'#32305224');
 }
 function baum(x,z,y,m){
  const [u,v]=ort(x,z,y),d=m*sk(z);
  linie([[u,v],[u,v-d*.66]],'#733c26',d*.095);
  for(let i=0;i<4;i++){
   const r=d*(.41-.061*i),l=v-d*(.14+i*.255);
   const p=[u,l-d*.72],a=[u-r,l],e=[u+r,l];
   flaeche([a,p,e,[u,l+d*.13]],['#103f42','#135546','#20704f','#3a8351'][i]);
   flaeche([[u+r*.21,l+d*.08],p,e],['#327349','#539548','#74a447','#b3c652'][i]);
   flaeche([a,p,[u-r*.34,l+d*.08]],'#0c43465a');
   for(let j=0;j<6;j++){
    const dx=(zuf()-.5)*r*1.7;
    flaeche([[u+dx-r*.17,l],[u+dx,l-d*.21],[u+dx+r*.19,l+d*.125]],dx>0?'#93c44f66':'#08364059');
   }
  }
 }
 function fels(u,v,d){
  const p=[u-d*.21,v-d*.69],q=[u+d*.58,v-d*.56],a=[u-d,v],e=[u+d*.93,v];
  flaeche([a,p,q,e,[u+.3*d,v+.32*d],[u-d*.68,v+.27*d]],'#50666a');
  flaeche([p,q,e,[u,v+.07*d]],'#adb0a0');
  flaeche([p,[u+.14*d,v-d*.82],q,[u+.26*d,v-d*.43]],'#eadebb');
  flaeche([[u,v+.07*d],e,[u+.3*d,v+.32*d]],'#708175');
 }
 function decor(x,z,n){
  const [u,v]=ort(x,z,-.36),d=sk(z);
  oval(u,v+d*.46,d*.98,d*.48,'#06434b72');
  for(let i=0;i<9;i++)fels(u+d*(zuf()-.5)*1.4,v+d*(zuf()*.6),d*(.22+.39*zuf()));
  oval(u,v,d*.73,d*.35,'#739237');
  for(let i=0;i<n;i++)baum(x+(i?-.4:.17),z+i*.32,-.26,1.15+zuf()*.54-i*.48);
  for(let i=0;i<26;i++){
   const a=u+(zuf()-.5)*d*1.43,t=v+d*zuf()*.31;
   oval(a,t,.083*d,.091*d,zuf()>.45?'#567930':'#a6bb39');
   oval(a,t-.07*d,.045*d,.047*d,['#fffab5','#ff9d2c','#ff6049','#f9efe3'][i%4]);
  }
 }
 function obstacle([art,x,z,a,c]){
  const [u,v]=ort(x,z),d=sk(z);
  if(['muehle','burg','berg','loop'].includes(art)){
   if(art==='berg')for(let j=1;j<=4;j++)oval(u,v,a*d*j/4,a*d*.77*j/4,'#ffffab24');
   if(art==='loop'){
    ctx.strokeStyle='#ffba43';ctx.lineWidth=.14*d;ctx.beginPath();ctx.ellipse(u+.55*d,v-a*d*.66,a*d*.72,a*d,0,0,Math.PI*2);ctx.stroke();
   }
   if(art==='muehle'||art==='burg')for(const dir of [-1,1]){
    const x=u+dir*1.07*d;oval(x,v,.4*d,.32*d,'#6d493c');oval(x,v-.28*d,.43*d,.39*d,'#ec6041');
   }
   return;
  }
  if(art==='b'){
   const p=[ort(x,z),ort(a,c)];
   linie(p.map(([u,v])=>[u-d*.08,v+d*.09]),'#16381a66',d*.35);
   for(const [i,col] of ['#53282a','#9f4430','#ff7545','#ffb55c'].entries())
    linie([ort(x,z,i*.105),ort(a,c,i*.105)],col,d*.26);
   return;
  }
  if(art==='pilz'||art==='tor'){
   const tor=art==='tor',h=tor?.05:.51;
   oval(u-d*.11,v+d*.08,d*(a+.08),d*a*.84,'#102c265c');
   for(let i=0;i<6;i++){
    const y=v-h*d*i/5;
    oval(u,y,a*d,a*d*.76,tor?['#240e58','#6522cc','#d26dff','#713cd9','#72eeff','#491fb8'][i]:
     ['#632b29','#b52d20','#ff582b','#fffdda','#cf3920','#ff8a32'][i]);
   }
   oval(u,v-d*h,a*d*.74,a*d*.56,tor?'#1f194c':'#f54f32');
   if(tor){for(let i=0;i<12;i++)oval(u+Math.cos(i*.524)*a*d*.85,v+Math.sin(i*.524)*a*d*.64,d*.042,d*.042,'white')}
   else{
    linie([[u-a*d*.32,v-d*h],[u+a*d*.32,v-d*h]],'#fffce2',d*.095);
    linie([[u,v-d*h-a*d*.25],[u,v-d*h+a*d*.25]],'#fffce2',d*.095);
   }
   return;
  }
  const pool=art==='wasser'||art==='sand'||art==='eis';
  if(pool){
   oval(u,v,d*a+.04*d,d*c*.77+.04*d,'#fce59a');
   oval(u,v,d*a,d*c*.77,art==='eis'?'#a3ecff':art==='wasser'&&b.welt===3?'#fa501c':art==='wasser'&&b.welt===4?'#27133f':art==='wasser'?verlauf(u,v-d*c,u,v+d*c,'#075883','#11bace','#a9ffff'):verlauf(u,v-d*c,u,v+d*c,'#bd793b','#ffdf94','#f2cd7b'));
   ctx.save();ctx.clip();
   for(let i=0;i<170;i++)oval(u+d*a*(2*zuf()-1),v+d*c*(1.6*zuf()-.8),d*(art==='wasser'?.13:.026),d*.013,i%2?'#ffffff6e':'#21392d2a');
   ctx.restore();
  }else{
   const ramp=art==='rampe';
   const p=[ort(x-a,z+c),ort(x-a,z-c,ramp?.36:0),ort(x+a,z-c,ramp?.36:0),ort(x+a,z+c)];
   flaeche(p,ramp?'#bf6129':'#088669');
   for(let i=0;i<7;i++)linie([[p[0][0]+(p[3][0]-p[0][0])*(i+.5)/7,p[0][1]],[p[1][0]+(p[2][0]-p[1][0])*(i+.5)/7,p[1][1]]],ramp?'#ffae35':'#24cb97',a*d*.24);
   for(let i=-1;i<2;i++)linie([ort(x-a*.53,z+i*.48+.20),ort(x,z+i*.48-.14),ort(x+a*.53,z+i*.48+.20)],'#fffce0',d*.105);
  }
 }
 function bauen(bahn){
  b=bahn;seed=2812+b.nr;
  w=feld.clientWidth;h=feld.clientHeight;
  const pr=Math.min(devicePixelRatio,2,Math.sqrt(1800000/Math.max(1,w*h)));
  for(const cv of [boden,film]){
   cv.width=w*pr;cv.height=h*pr;cv.getContext('2d').scale(pr,pr);
  }
  ctx=boden.getContext('2d');
  s=Math.min(w/8.82,h/(b.xxl?32:12.92));mitte=h*.5-s*(b.xxl?1.4:.94);
  if(b.titel){
   const [himmel,basis,glanz]=farbenReise[b.thema];
   ctx.fillStyle=verlauf(0,0,w,h,himmel,basis,glanz);ctx.fillRect(0,0,w,h);
   for(let i=0;i<680;i++)oval(zuf()*w,zuf()*h,1+zuf()*2,1.4,'#ffffff66');
  }
  if(b.tropen){
   const nacht=b.nr===4||b.nr===8;
   ctx.fillStyle=nacht?verlauf(0,0,w,h,'#1e295e','#2e7681','#302764'):verlauf(0,0,w,h,'#027eb6','#4ce0ca','#117a9b');
   ctx.fillRect(0,0,w,h);
   for(let i=0;i<370;i++)oval(zuf()*w,zuf()*h,s*(.03+zuf()*.21),.65,'#eaffff66');
  }
  const umriss=y=>b.ecken.map(([x,z])=>ort(x,z,y));
  const unten=umriss(-.98);
  for(let i=0;i<5;i++)linie([...unten,unten[0]],'#07515929',s*(1.24-i*.18));
  linie([...unten,unten[0]],'#76ead992',s*.46);
  for(let i=20;i>=0;i--){
   const p=umriss(-i*.054);
   flaeche(p,'#13404a');linie([...p,p[0]],i>12?'#174851':i>10?'#42746c':i>7?'#364441':i>5?'#966141':'#4a2e24',s*.36);
  }
  for(const [x,z,u,t] of b.rand){
   const n=Math.ceil(Math.hypot(x-u,z-t)*2.2);
   for(let i=0;i<n;i++){
    const f=i/n;
    linie([ort(x+(u-x)*f,z+(t-z)*f,-.86),ort(x+(u-x)*f,z+(t-z)*f,-.07)],'#0b191d66',s*.048);
   }
  }
  const p=umriss(0);
  flaeche(p,verlauf(0,0,w,h,'#9ad740','#45ae48','#7abe36','#b7dd49'));
  ctx.save();ctx.clip();
  const halb=b.xxl?18:7;
  for(let i=-halb;i<halb;i+=2)flaeche([ort(-6,i),ort(6,i),ort(6,i+1),ort(-6,i+1)],'#ffff8d24');
  for(let i=0;i<16000;i++){
   ctx.fillStyle=i%2?'#163d1926':'#fcffb529';
   ctx.fillRect(...ort(zuf()*7-3.5,zuf()*2*halb-halb),.026*s,.038*s);
  }
  for(let i=0;i<9;i++)linie([...p,p[0]],'#06412316',s*(1.12-i*.11));
  for(const o of b.teile)if(o[0]==='wasser'||o[0]==='sand'||o[0]==='eis')obstacle(o);
  const [x,z]=b.ziel,f=sk(z);
  oval(...ort(x,z),1.02*f,.77*f,'#e1ff9335');
  oval(...ort(x,z),.347*f,.27*f,'#f7f3be');
  oval(...ort(x,z),.302*f,.24*f,'#06191c');
  linie([ort(x,z),ort(x-.87,z+.55)],'#243e2952',s*.067);
  const [a,t]=b.start;
  linie([ort(a-.69,t+.34),ort(a+.69,t+.34)],'#ffffe798',s*.055);
  for(const dir of [-1,1])oval(...ort(a+dir*.69,t+.34),s*.076,s*.065,'#fff4ca');
  ctx.restore();
  for(const [i,col] of ['#662e17','#bb6732','#f6b85a','#fee5a3'].entries()){
   const q=umriss(i*.064);
   linie([...q,q[0]],col,s*(i===3?.075:.235));
  }
  for(const [x,z] of b.ecken){
   oval(...ort(x,z,.19),s*.14,s*.11,'#994324');
   oval(...ort(x,z,.24),s*.12,s*.095,'#fbd274');
   oval(...ort(x,z,.24),s*.041,s*.033,'#733620');
  }
  for(const o of b.teile)if(!['wasser','sand','eis'].includes(o[0]))obstacle(o);
  for(const dir of [-1,1]){
   decor(dir*3.7,-5.25,2);decor(dir*4.14,3.66,1);
   if(b.profil.length===8&&b.profil[3][1]===-2)decor(dir*2.95,.45,2);
  }
  ctx=film.getContext('2d');
 }
 function fahne(t){
  const [x,z]=b.ziel,[u,v]=ort(x,z),d=sk(z);
  const y=v-1.39*d;
  linie([[u,v],[u,y]],'#312724',d*.059);
  for(let i=0;i<3;i++)linie([[u,v-d*(.12+.32*i)],[u,v-d*(.28+.32*i)]],'#fff4d1',d*.061);
  const a=Math.sin(t*.003)*d*.057;
  flaeche([[u,y],[u+d*.51,y+d*.06],[u+d*1.03,y+a],[u+d*.9,y+d*.25+a],[u+d*1.04,y+d*.54+a],[u+d*.49,y+d*.62],[u,y+d*.54]],'#ef3227');
  flaeche([[u+d*.51,y+d*.06],[u+d*1.03,y+a],[u+d*.9,y+d*.25+a],[u+d*1.04,y+d*.54+a],[u+d*.49,y+d*.62]],'#c91b21');
  ctx.fillStyle='#fff9df';ctx.font='900 '+d*.41+'px sans-serif';ctx.textAlign='center';ctx.fillText(b.nr+1,u+d*.39,y+d*.45);
  oval(u,y-d*.035,d*.083,d*.083,'#fff2ab');
 }
 function vorschau(pos,aim,andere){
  const k=schlag(b,pos,...aim),pfad=[];
  let vorige=ort(...pos),dist=0;
  while(!k.fertig&&dist<s*6){
   tick(b,k);if(k.wasser||k.tunnel||andere.some(([x,z])=>k.y<.08&&Math.hypot(x-k.x,z-k.z)<.35))break;
   const pt=ort(k.x,k.z,k.y+.16),d=Math.hypot(pt[0]-vorige[0],pt[1]-vorige[1]);
   if(d>s*.27){pfad.push(pt);dist+=d;vorige=pt}
  }
  return pfad;
 }
 function male(t,stand,ball,pfad,effekte,spuren){
  ctx.clearRect(0,0,w,h);fahne(t);
  if(b.werk){
   const winkel=bruecke(ball?.t||0);
   linie([ort(-1.16,1),ort(-1.16+2.32*Math.cos(winkel),1,2.32*Math.sin(winkel))],'#924821',s*.23);
  }
  for(const [i,p] of stand.balls.entries())if(!p.aus&&i!==stand.wer){
   ctx.globalAlpha=.7;kugel(...p.pos,p.h||0,farben[i]);ctx.globalAlpha=1;
  }
  for(let i=0;i<pfad.length;i++){
   const p=pfad[i],a=s*(.063+.017*Math.sin(t*.006-i*.6));
   oval(...p,a+.86,a+.86,'#0b533fab');oval(...p,a,a,'#fffcdd');
  }
  spuren.forEach((p,i)=>{ctx.globalAlpha=.55*i/spuren.length;oval(...ort(...p),s*.135,s*.135,'#fffcb5')});
  ctx.globalAlpha=1;
  const aktiv=stand.balls[stand.wer];
  if(ball)kugel(ball.x,ball.z,ball.y,farben[stand.wer]);
  else if(!aktiv.aus){
   if(pfad.length){
    ctx.strokeStyle='#fff8bdcc';ctx.lineWidth=1.5;ctx.beginPath();ctx.ellipse(...ort(...aktiv.pos),s*.39,s*.3,0,0,Math.PI*2);ctx.stroke();
   }
   kugel(...aktiv.pos,0,farben[stand.wer]);
  }
  for(const p of effekte){
   const a=(t-p.t)/800;
   if(a<0||a>=1)continue;
   ctx.globalAlpha=1-a;
   oval(...ort(p.x+p.vx*a,p.z+p.vz*a,.16+p.h*a*(1-a)),s*.054,s*.081,p.c);
  }
  ctx.globalAlpha=1;
  const [x,y]=ort(...aktiv.pos,.175);
  return {x:2*x/w-1,y:1-2*y/h};
 }
 return {bauen,male,vorschau,ort};
}
