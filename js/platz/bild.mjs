import {reihen,abstand} from './ball.mjs?v=147fe07b2cda'
export function platz(canvas,tisch){
 const c=canvas.getContext('2d'),d=Math.min(2,devicePixelRatio)
 canvas.width=360*d;canvas.height=550*d
 c.scale(d,d);c.translate(180,275)
 const farbe=['#32ebd6','#ff7146']
 function box(x,y,w,h,r,f){c.fillStyle=f;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
 function punkt(x,y,r,f){c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,7);c.fill()}
 function linie(x,y,X,Y,f,w=1){c.strokeStyle=f;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.stroke()}
 function verlauf(x,y,X,Y,...farben){
  const g=c.createLinearGradient(x,y,X,Y)
  farben.forEach((f,i)=>g.addColorStop(i/(farben.length-1),f));return g
 }
 function kugel(x,y,r,f,g){
  const l=c.createRadialGradient(x-r*.34,y-r*.43,0,x,y,r)
  l.addColorStop(0,'#fff');l.addColorStop(.3,f);l.addColorStop(1,g);punkt(x,y,r,l)
 }
 const gold='#ffca78',licht='#eefffbbd'
 box(-180,-275,360,550,20,tisch?verlauf(-180,0,180,0,'#5f3224','#c58a51','#462527','#bd7447','#613329'):'#1d1733')
 for(let x=-178;x<180;x+=3)linie(x,-268,x+Math.sin(x)*4,268,tisch?'#170c0638':'#70469966')
 box(-165,-255,330,510,9,'#051624')
 box(-160,-250,320,500,4,tisch?verlauf(0,-250,0,250,'#075052','#16876b','#064649'):verlauf(-90,-250,80,250,'#5d2947','#30365e','#164c68'))
 for(let i=0;i<10;i+=2)box(-160,-250+50*i,320,50,0,'#ffffff0b')
 for(let i=0;i<10000;i++)box(Math.random()*320-160,Math.random()*500-250,1,1,0,i%2?'#ffffff17':'#02041420')
 if(!tisch){
  for(let j=0;j<22;j++)linie(-159,-224+j*22,159,-296+j*22,'#dae7ff10',2)
  c.save();c.rotate(-.22);c.textAlign='center';c.font='italic 900 55px sans-serif';c.fillStyle='#ffffff13';c.fillText('KÄFIG',0,18);c.restore()
 }
 c.lineWidth=1.7;c.strokeStyle=licht;c.strokeRect(-149,-239,298,478)
 c.beginPath();c.arc(0,0,55,0,7);c.stroke();linie(-149,0,149,0,licht,2);punkt(0,0,3,licht)
 for(const side of [0,1]){
  c.save();c.rotate(Math.PI*side)
  const f=farbe[side],g=tisch?61:72
  c.strokeStyle=licht;c.lineWidth=1.5;c.strokeRect(-94,168,188,71);c.strokeRect(-52,208,104,31)
  c.beginPath();c.arc(0,190,41,Math.PI*1.18,Math.PI*1.82);c.stroke()
  punkt(0,190,2,licht)
  c.shadowColor=f;c.shadowBlur=10
  box(-g-3,245,2*g+6,26,5,f);c.shadowBlur=0
  box(-g,245,2*g,23,3,'#081924')
  for(let i=-g;i<=g;i+=7)linie(i,246,i,267,f+'88')
  for(let i=248;i<269;i+=5)linie(-g,i,g,i,f+'88')
  for(const x of [-1,1]){
   kugel(x*g,246,4,'#ffffff',f)
   kugel(x*171,260,4,'#ddd','#201f26')
   if(!tisch){
    linie(x*159,208,x*118,249,f,4)
    for(let i=-235;i<235;i+=14){
     linie(x*164,i,x*178,i+14,'#858ab5')
     linie(x*178,i,x*164,i+14,'#858ab5')
    }
    box(x*164-2,12,4,218,2,f)
   }
  }
  c.restore()
 }
 if(tisch)for(const f of [-1,1])for(const row of reihen){
  let y=row*f
  box(-180,y+5,360,8,1,'#00172766')
  box(-180,y-4,360,8,1,verlauf(0,y-4,0,y+4,'#233548','#d0dcda','#fff','#7f939e','#263953'))
  for(const x of [-174,174])box(x-6,y-9,12,18,3,'#101925')
 }
 const fond=document.createElement('canvas');fond.width=canvas.width;fond.height=canvas.height;fond.getContext('2d').drawImage(canvas,0,0)
 let spur=[]
 function figur(x,y,i,k,run,time){
  const f=farbe[i],dunkel=i?'#831f28':'#015670'
  c.save();c.translate(x,y);c.rotate(i*Math.PI)
  punkt(2,5,16,'#07132260')
  for(const j of [-1,1]){
   box(j*6-4,-15-k*8+run*j,8,14,3,'#101931')
   box(j*6-3,-15-k*8+run*j,6,4,2,gold)
   if(!tisch)punkt(j*14,-run*j,4,'#dc9164')
  }
  box(-13,-10,26,21,6,verlauf(-13,0,13,0,dunkel,f,f,dunkel))
  for(let j=-1;j<=1;j+=2)box(j*9-1,-9,2,17,1,'#fff9da')
  kugel(0,2+k*4,9,tisch?f:'#9d6046',tisch?dunkel:'#32182b')
  if(!tisch){punkt(0,4+k*4,8,i?'#392130':'#101427');box(-8,-2+k*4,16,3,2,f)}
  c.restore()
 }
 return (s,seite,auswahl)=>{
  c.drawImage(fond,-180,-275,360,550)
  const dir=seite?-1:1
  for(let i=0;i<2;i++){
   const p=s.p[i^seite],f=i?-1:1,k=Math.sin(Math.min(Math.PI,p.k*8))
   if(tisch)reihen.forEach((y,j)=>{
    if(!i&&j===auswahl)box(-160,y-19,320,38,6,'#7fffe627')
    for(let n=0;n<=j;n++)figur(f*(p.r[j]+(n-j/2)*abstand[j]),y*f,i,k,0)
   })
   else{
    if(!i){punkt(p.x,p.y,21,farbe[0]+'50');punkt(p.x,p.y,19,'#083747')}
    figur(p.x*f,p.y*f,i,k,Math.sin((p.x+p.y)*.17)*4)
   }
  }
  const x=s.b.x*dir,y=s.b.y*dir
  if(s.pause>0)spur=[]
  spur.forEach(([a,b],i)=>punkt(a,b,2+i*.85,'#ffe68b55'))
  spur.push([x,y]);if(spur.length>6)spur.shift()
  punkt(x+2,y+4,10,'#00142488');kugel(x,y,9,'#fff','#bbb9ad')
  punkt(x,y,3,'#162436')
  for(let j=0;j<5;j++){let a=j*1.257+(x+y)/13;punkt(x+7*Math.cos(a),y+7*Math.sin(a),1.85,'#162436')}
  if(s.tor>=0&&s.pause>0)for(let j=0;j<54;j++){
   const h=(1.55-s.pause)*220
   box(Math.sin(j*43)*h,Math.cos(j)*h+h*h*.001,5,8,1,j%3?farbe[s.tor^seite]:gold)
  }
 }
}
