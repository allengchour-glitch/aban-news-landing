// Zeichnet ausschließlich Körperhaltung und Röntgenbilder. Die Simulation
// arbeitet weiter mit den unveränderten Positionen der Kämpfer.
const FractureFX=(()=>{
  const {sin,cos,PI,min,max,exp}=Math, paths=new Map();
  const ice='#dcfeff',blue='#6beaff',edge='#277896',hot='#ff2746',deep='#071327';
  const names={arm:'ARMBRUCH',leg:'BEINBRUCH',ribs:'RIPPENBRUCH',skull:'SCHÄDELBRUCH'};
  const unit=x=>min(1,max(0,x));
  function path(c,d,fill,stroke,width=1){
    let p=paths.get(d);
    if(!p){p=new Path2D(d);paths.set(d,p)}
    if(fill){c.fillStyle=fill;c.fill(p)}
    if(stroke){c.strokeStyle=stroke;c.lineWidth=width;c.stroke(p)}
  }
  function line(c,x,y,x2,y2,w,color){
    c.beginPath();c.moveTo(x,y);c.lineTo(x2,y2);
    c.lineWidth=w;c.strokeStyle=color;c.stroke()
  }
  function oval(c,x,y,a,b,color){
    c.fillStyle=color;c.beginPath();c.ellipse(x,y,a,b,0,0,PI*2);c.fill()
  }
  function recoil(body,e){
    const b=body.slice(),t=e.age,release=unit(1-t/.34);
    const kick=release*(1+sin(t*46)*exp(-9*t)*.65);
    b[1]-=kick*2;
    if(e.part==='skull'){
      b[3]-=kick*.59;b[2]-=kick*.19;b[8]-=kick*11;b[11]+=kick*8
    }else if(e.part==='ribs'){
      b[2]+=kick*.78;b[3]+=kick*.44;
      b[8]=b[8]*(1-release)+13*release;b[9]+=kick*7;
      b[10]+=kick*33;b[11]+=kick*12
    }else if(e.part==='arm'){
      b[10]+=kick*14;b[11]+=kick*28;b[8]-=kick*9;b[2]-=kick*.15
    }else{
      b[4]-=kick*11;b[5]-=kick*18;b[6]-=kick*9;b[2]+=kick*.58
    }
    return b
  }
  // Lesbare kleine Silhouette direkt am Skelett des getroffenen Helden.
  function skeleton(c,e,h,s,head,tilt,knee,foot,elbow,hand){
    c.save();c.globalAlpha*=.93*unit((.32-e.age)/.16);
    const arm=e.part==='arm',leg=e.part==='leg';
    function link(a,b,broken){
      line(c,...a,...b,8,deep);
      if(broken){
        const x=(a[0]+b[0])*.5,y=(a[1]+b[1])*.5;
        line(c,...a,x+2,y-1,3,ice);line(c,x-2,y+2,...b,3,ice);
        oval(c,x,y,4,4,hot);line(c,x-5,y+4,x+5,y-4,1.5,'white')
      }else line(c,...a,...b,2.7,blue);
      oval(c,b[0],b[1],1.9,1.9,ice)
    }
    link(h,knee);link(knee,foot,leg);link(h,s);
    link(s,elbow);link(elbow,hand,arm);
    c.save();c.translate(...s);c.rotate(Math.atan2(h[1]-s[1],h[0]-s[0])-PI/2);
    oval(c,0,10,11,13,deep);
    for(let i=0;i<5;i++){
      c.beginPath();c.ellipse(0,4+i*3.7,8+2*sin(i),3.6,0,0,PI);
      c.lineWidth=1.6;c.strokeStyle=e.part==='ribs'&&i===2?hot:ice;c.stroke()
    }
    line(c,0,0,0,19,2,blue);c.restore();
    c.translate(...head);c.rotate(tilt);
    oval(c,0,0,13,14,deep);oval(c,1,-1,11,10,ice);oval(c,4,7,6,5,ice);
    oval(c,6,0,4.6,3,deep);oval(c,-4,0,2.3,3,deep);
    if(e.part==='skull')path(c,'M-4 -11 L2 -6 L-1 -4 L7 5',null,hot,2.7);
    c.restore()
  }
  // Beide Hälften haben komplementäre Bruchkanten und eigene Drehpunkte.
  function shaft(c,opening,leg){
    c.save();
    c.rotate(leg?-.43:.29);
    const split=opening*(leg?18:15);
    for(const far of [true,false]){
      c.save();
      if(far)c.translate(0,leg?31:26);
      c.scale(1,far?(leg?.37:.54):leg?1.16:.94);
      const base=far?'#4c92b1':'#97def0';
      for(const side of [-1,1]){
        c.save();
        c.translate(side*split*.52,side*split*(far?-.37:.64));
        c.rotate(-opening*(side>0?.24:-.14));
        if(side<0){
          path(c,'M-190 -19 Q-170 -35 -145 -20 C-119 -12 -55 -14 -8 -17 L6 -8 L-7 -4 L1 5 L-10 6 L1 16 Q-97 11 -148 22 Q-176 33 -190 13Z',base,ice,2.8);
          path(c,'M-185 6 Q-160 19 -130 11 L-16 7 L-6 13 Q-108 9 -153 22 Q-174 31 -185 6',edge);
          path(c,'M-171 -17 Q-147 -13 -113 -11 L-20 -12 L-53 -6 L-146 -8Z',ice);
          path(c,'M-66 -6 L-10 -9 L-22 -3 L-4 4 L-45 3 L-93 1Z','#1a5879');
          path(c,'M-8 -17 L6 -8 L-7 -4 L1 5 L-10 6 L1 16',null,hot,3)
        }else{
          path(c,'M-8 -17 L6 -8 L-7 -4 L1 5 L-10 6 L1 16 Q97 11 148 22 Q176 33 190 13 L190 -19 Q170 -35 145 -20 Q111 -13 -8 -17Z',base,ice,2.8);
          path(c,'M9 8 Q95 8 167 18 Q132 20 94 15 L5 14Z',edge);
          path(c,'M10 -14 Q113 -12 159 -21 L129 -11 L68 -8 L22 -8Z',ice);
          path(c,'M6 -3 L83 -5 L126 0 L54 3 L9 4 L19 0Z','#1a5879');
          path(c,'M-8 -17 L6 -8 L-7 -4 L1 5 L-10 6 L1 16',null,'#ff8292',2.6)
        }
        c.restore()
      }
      c.restore()
    }
    c.restore()
  }
  function ribs(c,k){
    c.save();c.translate(-33,-6);c.rotate(-.16);
    for(let i=-5;i<=5;i++){
      const shift=i*i*.48;
      c.save();c.translate(shift,i*18);
      path(c,'M-10 -7 Q-6 -11 9 -8 L13 -2 L11 6 Q0 10 -12 6 L-14 -1Z','#4388a7',blue,2);
      line(c,-7,4,8,4,2,ice);c.restore()
    }
    for(const side of [-1,1]){
      c.save();c.scale(side,1);
      for(let i=-4;i<5;i++){
        c.save();c.translate(0,i*21);c.scale(1-i*i*.023,1);
        const broken=side===1&&Math.abs(i)<2;
        const skin=side===1?ice:'#80cbe1';
        const segment=d=>{path(c,d,null,edge,13);path(c,d,null,skin,8);path(c,d,null,'#fff9',2)};
        if(!broken)segment('M10 4 Q67 -26 106 15 Q129 39 92 59');
        else{
          const force=k*(1-.19*Math.abs(i));
          c.save();c.rotate(-.27*force);segment('M10 4 Q33 -7 54 -7');
          path(c,'M53 -12 L67 -14 L58 -7 L65 -4 L53 -3Z',ice,hot,1.6);c.restore();
          c.translate(13*force,15*force);c.rotate(.12*force);
          segment('M73 -5 Q96 0 106 15 Q129 39 92 59');
          path(c,'M74 -9 L63 -8 L69 -4 L61 -2 L73 0Z',ice,hot,1.6)
        }
        c.restore()
      }
      c.restore()
    }
    c.restore()
  }
  function skull(c,k){
    c.save();c.rotate(-.13-k*.17);
    // Die Stirnplatte gleitet entlang einer gezackten Bruchlinie nach außen.
    c.save();c.translate(8*k,-12*k);c.rotate(k*.09);
    path(c,'M-73 -17 C-82 -106 53 -118 77 -47 Q84 -31 75 -15 L39 -12 L47 -23 L16 -14 L24 -27 L-1 -18 L-18 -28 L-39 -17Z','#80c4dd',ice,3);
    path(c,'M-65 -29 Q-39 -109 49 -62 Q-24 -85 -65 -29','#c8faff');
    path(c,'M-73 -17 L-39 -17 L-18 -28 L-1 -18 L24 -27 L16 -14 L47 -23 L39 -12 L75 -15',null,hot,3);
    path(c,'M-1 -19 L-17 -39 L-11 -38 L-26 -54 L-13 -47 L-7 -34 L-10 -34Z M-10 -37 L12 -46 L3 -37Z',deep);
    c.restore();
    c.save();c.translate(-7*k,k*6);
    path(c,'M-73 -17 L-39 -17 L-18 -28 L-1 -18 L24 -27 L16 -14 L47 -23 L39 -12 L75 -15 Q73 4 62 22 L63 33 L46 41 L33 56 L-18 55 L-32 36 L-51 28 Q-69 23 -73 -17Z','#9edced',ice,3);
    for(const sign of [-1,1]){
      c.save();c.translate(6,0);c.scale(sign,1);
      path(c,'M10 2 Q30 -11 54 -3 C63 15 42 32 23 25 Q11 23 10 2Z',deep,'#4184a1',3);
      path(c,'M9 -2 L56 -10 L18 0Z',ice);
      path(c,'M19 28 L37 31 L29 43 L23 35Z',edge);
      c.restore()
    }
    path(c,'M6 17 L-5 37 L5 33 L14 37Z',deep);
    c.translate(5*k,10*k);
    path(c,'M-49 33 L-22 50 L33 52 L54 34 L41 62 Q35 82 2 82 Q-19 82 -32 68Z','#5592af',ice,3);
    for(let i=0;i<8;i++)line(c,-19+i*7,48,-18+i*7,60,5,ice);
    path(c,'M-19 71 L-4 66 L-8 74 L4 74 L13 67',null,blue,2);
    c.restore();c.restore()
  }
  function debris(c,e,p,detail){
    const count=detail>=2?9:e.ko?34:22;
    c.save();c.globalAlpha*=unit((1-p)*2);
    for(let i=0;i<count;i++){
      const a=i*2.4+e.seed,spread=28+i*47%136;
      const d=spread*(1-(1-p)**3);
      const dx=cos(a),dy=sin(a);
      const x=dx*d,y=dy*d+p*p*39;
      const len=(i%6+4)*(1.3-p*.75);
      const ca=cos(a+p*(6+i%4)),sa=sin(a+p*(6+i%4));
      c.fillStyle=i%3===0?hot:i%2?ice:'#89cadf';
      c.beginPath();c.moveTo(x+ca*len,y+sa*len);
      c.lineTo(x-sa*len*.43,y+ca*len*.43);c.lineTo(x-ca*len,y-sa*len);
      c.lineTo(x+sa*len*.28,y-ca*len*.28);c.fill()
    }
    c.restore()
  }
  const frame='M-176 -67 L196 -85 L160 65 L-193 85Z';
  function closeup(c,e,detail){
    const t=e.age,p=unit(t/e.duration);
    const fade=unit((1-p)*4),snap=unit((t-.018)/.074);
    const k=1-(1-snap)**3+.19*sin(snap*PI);
    const size=e.size,cx=e.panelX,cy=166+112*size;
    const movement=prefs.shake?sin(t*150)*exp(-t*16)*8:0;
    c.save();
    c.globalAlpha=fade;
    c.translate(cx+movement,cy+movement*.4);
    const z=size*(.87+.13*unit(t*40)+.09*sin(p*PI));
    c.scale(z,z);
    c.lineCap='round';c.lineJoin='round';
    // Versetzte Farbkanten und nur eine lokale Lichtspitze am Riss.
    path(c,'M-197 -60 L219 -99 L172 70 L-216 98Z','#080812');
    path(c,'M-191 -79 L159 -84 L-148 -53 L-201 65 L-162 -38Z',hot);
    path(c,'M211 -64 L164 80 L-121 87 L149 57Z',hot);
    path(c,frame,deep,ice,3.5);
    c.save();c.clip(paths.get(frame));
    const light=c.createRadialGradient(0,-7,2,0,0,182);
    light.addColorStop(0,'#83142e');light.addColorStop(.45,'#173448');light.addColorStop(1,'#040919');
    c.fillStyle=light;c.fillRect(-202,-96,404,192);
    if(detail<2){
      for(let i=0;i<35;i++){
        const a=i*2.399,s=sin(a),b=cos(a),r=63+(i*13%61)-p*24;
        line(c,b*r,s*r,b*235,s*235,1+i%3,i%3?'#47e4ff40':'#ff3a5d8a')
      }
    }
    c.save();c.scale(e.dir*(1.25-.25*k+p*.15),1.25-.25*k+p*.15);
    c.rotate(.07*(1-2*p));
    if(e.part==='ribs')ribs(c,k);
    else if(e.part==='skull')skull(c,k);
    else shaft(c,k,e.part==='leg');
    c.restore();
    const flash=unit(1-t/.22);
    if(flash){
      c.save();c.globalAlpha*=flash;
      const burst=c.createRadialGradient(0,0,0,0,0,86);
      burst.addColorStop(0,'white');burst.addColorStop(.15,'#ffb685');burst.addColorStop(.43,'#ff253ebf');burst.addColorStop(1,'#ff243900');
      c.fillStyle=burst;c.fillRect(-90,-90,180,180);
      c.restore()
    }
    if(detail<2){
      c.fillStyle='#a4edff19';
      for(let i=-83;i<85;i+=5)c.fillRect(-196,i+(t*59)%5,392,1)
    }
    c.restore();
    c.save();c.scale(e.dir,1);c.translate(e.part==='ribs'?19:0,e.part==='skull'?-18:0);
    const alpha=c.globalAlpha;
    c.globalAlpha*=unit(1.3-2.8*p);
    path(c,'M-5 3 L-92 -34 L-23 -12 L-52 -62 L-3 -23 L21 -96 L14 -15 L65 -34 L25 -5 L112 27 L12 6 L26 55 L2 21 L-37 90 L-17 12 L-70 30Z','#ff173bca');
    path(c,'M-5 3 L-32 -14 L-4 -7 L5 -36 L7 -5 L37 6 L10 4 L-10 43 L-5 10 L-33 17Z','#fff3bf');
    c.globalAlpha=alpha;
    debris(c,e,p,detail);
    c.restore();
    c.rotate(-.075);
    path(c,'M-172 44 H49 L32 88 H-192Z','#090a16',hot,2.5);
    path(c,'M-170 45 H-118 L-133 87 H-190Z',e.tint);
    c.font='28px Drive,sans-serif';c.textAlign='center';c.textBaseline='middle';
    c.fillStyle='#090a16';c.fillText('P'+(e.i+1),-154,67,38);
    c.fillStyle='#fff';c.fillText(names[e.part],-42,67,148);
    c.restore()
  }
  return {recoil,skeleton,closeup}
})();
