// Static scene painting and platforms are cached. Weather runs on the match clock.
const Stage = (() => {
  const W = 1280, H = 720, floor = 622;
  const maps = [
    [[110,470,306],[480,391,320],[864,470,306]],
    [[122,326,258],[452,464,376],[900,326,258]],
    [[68,458,222],[350,333,244],[686,333,244],[990,458,222]],
    [[180,450,324],[776,450,324]],
    [],
    [[84,464,256],[425,384,298],[814,305,341]],
    [[359,449,562]],
    [[84,451,224],[300,286,190],[519,451,242],[790,286,190],[972,451,224]]
  ];
  // Sky fallback, mid-distance haze and ground reflection.
  const colors=[
    ['#e66845','#ffc5ac40','#ff914a43'],
    ['#175baf','#677be656','#23dffd3d'],
    ['#91d4f1','#769fed35','#ddfeff5a'],
    ['#fe521c','#ffac7840','#ff4f0a67'],
    ['#983f85','#bb7e9355','#ff96396e'],
    ['#479e74','#c9ffc638','#fff99550'],
    ['#70265a','#99549066','#fe34664a'],
    ['#154e92','#6394c144','#7bffdc5a']
  ];
  function layout(index) {
    return maps[index].map(([x,y,w]) => ({x,y,w,hp:3,maxHp:3}));
  }

  // Deterministic surface textures. Restarting or rewinding a round is seamless.
  function rng(seed) {
    return () => ((seed = Math.imul(1664525, seed) + 1013904223 >>> 0) / 4294967296);
  }
  function paint(w,h,fn) {
    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = h;
    fn(canvas.getContext('2d'));
    return canvas;
  }
  function path(c,xy) {
    c.beginPath();
    c.moveTo(xy[0],xy[1]);
    for(let i=2;i<xy.length;i+=2) c.lineTo(xy[i],xy[i+1]);
  }
  function poly(c,color,...xy) {
    path(c,xy); c.closePath();
    c.fillStyle = color; c.fill();
  }
  function line(c,color,width,...xy) {
    path(c,xy); c.lineWidth=width; c.strokeStyle=color; c.stroke();
  }
  function box(c,color,x,y,w,h) {
    c.fillStyle=color; c.fillRect(x,y,w,h);
  }
  function oval(c,color,x,y,rx,ry=rx,angle=0) {
    c.beginPath(); c.ellipse(x,y,rx,ry,angle,0,Math.PI*2);
    c.fillStyle=color; c.fill();
  }
  function grad(c,y,h,...stops) {
    const g=c.createLinearGradient(0,y,0,y+h);
    stops.forEach((s,i)=>g.addColorStop(i/(stops.length-1),s));
    return g;
  }
  function light(c,x,y,rx,ry,color) {
    c.save();
    c.translate(x,y); c.scale(rx,ry);
    const g=c.createRadialGradient(0,0,0,0,0,1);
    g.addColorStop(0,color); g.addColorStop(1,color.slice(0,7)+'00');
    box(c,g,-1,-1,2,2);
    c.restore();
  }
  function ends(c,w,fn) {
    c.save(); fn(0); c.translate(w,0); c.scale(-1,1); fn(1); c.restore();
  }
  function diamond(c,x,y,r,color) {
    poly(c,color,x,y-r,x+r,y,x,y+r,x-r,y);
  }
  function texture(c,r,w,depth,n) {
    for(let i=0;i<n;i++) {
      const x=r()*w, y=r()*depth, h=r()*1.8, dx=1+r()**3*30;
      poly(c,r()<.55?'#00000f55':'#ffffff20',x,y,x+dx,y+h/2,x+dx*.27,y+h);
    }
  }

  // Shrine. Burnished roof tiles, red lacquer, engraved brass and silk tassels.
  function crest(c,x,y) {
    diamond(c,x,y,7,'#411a22'); diamond(c,x,y,5,'#ffc27b');
    diamond(c,x,y,3,'#8d2e29'); diamond(c,x,y,1.5,'#ffedaf');
  }
  function roof(c,w,r,ground) {
    if(ground) {
      box(c,grad(c,0,98,'#380e1c','#180d23','#0d0918'),0,0,w,98);
      for(let x=0;x<=w;x+=128) {
        box(c,'#632031',x+9,27,110,42);
        box(c,'#250f23',x+12,31,104,35);
        for(let j=0;j<5;j++) box(c,'#401627',x+24+j*20,30,3,37);
        box(c,'#301124',x-14,30,28,68);
        box(c,'#5e1a2b',x-8,30,16,68);
        box(c,'#451023',x-22,43,44,8);
        box(c,'#962c2e',x-22,44,44,2);
        crest(c,x,47);
      }
      box(c,'#411428',0,67,w,6); box(c,'#702531',0,67,w,1);
      box(c,'#170b1b',0,73,w,25);
    } else {
      poly(c,'#210f21',0,2,w,2,w-8,18,w-22,20,w-26,27,26,27,22,20,8,18);
      box(c,'#a53531',18,13,w-36,8);
      box(c,'#501027',22,17,w-44,6);
      box(c,'#ee8550',22,20,w-44,1);
      ends(c,w,()=>{
        poly(c,'#35111f',8,10,49,14,44,27,37,27,33,33,21,33,17,22,11,21);
        poly(c,'#a3312c',17,17,42,17,40,24,32,24,31,29,23,29);
        box(c,'#dd5940',12,17,34,2);
        crest(c,28,21);
        line(c,'#e7aa5c',1,28,29,28,40);
        diamond(c,28,40,3,'#ffbc65');
        poly(c,'#8b1624',27,42,30,42,32,57,28,54,25,55);
        box(c,'#fe583a',27,43,2,10);
      });
      crest(c,w/2,21);
    }
    const h=ground?29:12;
    box(c,'#160c20',0,h,w,4);
    box(c,'#ee9256',0,h,w,1.5);
    box(c,grad(c,0,h,'#f98b4c','#602946','#241729'),0,0,w,h);
    const count=ground?42:Math.round(w/19), d=w/count;
    for(let i=0;i<=count;i++) {
      const x=i*d, u=ground?(x-W/2)*.083:0;
      const v=ground?5:2;
      poly(c,'#1d1227',x-v,1,x+v,1,x+u+v,h,x+u-v-2,h);
      line(c,'#f19968',1.4,x,1,x+u,h-2);
      oval(c,'#170e20',x+u,h,v+1);
      oval(c,'#743248',x+u,h-1,v);
      if(ground) oval(c,'#df835e',x+u,h-2,2);
    }
    texture(c,r,w,h,Math.floor(w*.55));
    box(c,'#ffa45d',0,-1,w,3);
    box(c,'#fff4cb',0,-1,w,1.8);
    if(!ground) ends(c,w,()=>{
      poly(c,'#321321',-3,-7,3,-6,10,1,5,12,0,9);
      line(c,'#ffbe70',1.5,-2,-7,4,0,13,1);
      oval(c,'#ffdb93',-1,-7,2);
    });
  }
  function rail(c) {
    ends(c,W,()=>{
      const y=floor-44;
      for(let i=0;i<11;i++) {
        box(c,'#491322',i*15,y,6,44);
        box(c,'#aa2533',i*15,y,2,44);
      }
      for(const y0 of [y,y+26]) {
        box(c,'#491328',0,y0,155,9);
        box(c,'#bd3633',0,y0,155,5);
        box(c,'#ff9353',0,y0,155,1);
      }
      for(const x of [21,82,146]) {
        box(c,'#44132a',x-6,y-11,12,55);
        box(c,'#b83333',x-3,y-11,7,55);
        box(c,'#ff9962',x+3,y-11,1,55);
        box(c,'#401730',x-7,y-10,14,6);
        box(c,'#e38f54',x-7,y-10,14,2);
        oval(c,'#521f33',x,y-14,6,6);
        oval(c,'#e18147',x+2,y-16,3,3);
        diamond(c,x,y-20,3,'#fbac64');
      }
    });
  }
  function lantern(c) {
    c.translate(70,70);
    light(c,0,0,69,66,'#ff5b1dc9');
    const g=c.createRadialGradient(4,-2,0,0,0,25);
    g.addColorStop(0,'#ffed96'); g.addColorStop(.5,'#ff782a'); g.addColorStop(1,'#ae1124');
    oval(c,g,0,0,19,25);
    for(let y=-20;y<=20;y+=5) {
      const x=19*Math.sqrt(1-y*y/625);
      line(c,'#741a2155',1,-x,y,x,y);
    }
    for(const y of [-26,22]) {
      box(c,'#261025',-11,y,22,5);
      box(c,'#e79948',-10,y+3,20,1);
    }
    box(c,'#551728',-1,26,2,8);
    diamond(c,0,34,4,'#df4429');
    poly(c,'#8f1921',-2,37,2,37,4,54,-3,53);
    line(c,'#e44025',1.6,0,37,1,55);
    crest(c,0,0);
  }

  // Neon. Layered trusses, rain-slick metal and recessed light strips.
  function steel(c,w,r,ground) {
    const cyan='#21eaff', violet='#fb3bad', ink='#080c22';
    if(ground) {
      box(c,grad(c,0,98,'#2d3660','#111a37',ink),0,0,w,98);
      for(let x=0;x<=w;x+=160) {
        const color=x%320?cyan:violet;
        poly(c,ink,x+12,40,x+148,40,x+132,74,x+28,74);
        for(let j=0;j<4;j++) box(c,'#283558',x+26+4*j,43+7*j,108-8*j,3);
        poly(c,'#31335b',x-23,35,x+23,35,x+30,77,x+15,77,x+15,96,x-15,96,x-15,77,x-30,77);
        poly(c,ink,x-14,35,x+14,35,x+10,58,x-10,58);
        box(c,color,x-7,46,14,2);
        light(c,x,47,30,19,color+'73');
      }
      box(c,'#11112a',0,74,w,24);
      box(c,'#563561',0,74,w,2);
      for(let i=0;i<80;i++) {
        const x=r()*w;
        box(c,i%2?cyan+'33':violet+'39',x,2,r()*9,8+r()*18);
      }
      for(let x=0;x<=w;x+=96) {
        const u=(x-w/2)*.17;
        line(c,ink,3,x,1,x+u,27);
        line(c,'#72b3e9',1,x+1,2,x+u+2,24);
        box(c,ink,x+u-15,21,30,3);
      }
      texture(c,r,w,25,w);
      box(c,ink,0,26,w,12);
      for(let x=0;x<=w;x+=320) {
        box(c,cyan,x-102,29,204,3); box(c,'#caffff',x-102,29,204,1);
        light(c,x,30,150,18,cyan+'69');
        for(let k=-3;k<=3;k++) {
          const a=x+160+k*13;
          poly(c,'#c53997',a,28,a+8,28,a+3,35,a-5,35);
        }
      }
    } else {
      poly(c,ink,0,0,w,0,w,14,w-12,23,w-43,23,w-47,27,47,27,43,23,12,23,0,14);
      poly(c,grad(c,0,17,'#457ba0','#282e55','#1c2441'),2,2,w-2,2,w-14,16,14,16);
      poly(c,ink,39,5,w-39,5,w-53,17,53,17);
      box(c,'#323251',60,7,w-120,6);
      texture(c,r,w,14,w/3);
      line(c,'#687daa',1,47,22,w-47,22);
      line(c,violet,2,w/2-36,19,w/2+36,19);
      light(c,w/2,19,58,14,violet+'83');
      ends(c,w,()=>{
        for(let i=0;i<3;i++) {
          const x=12+i*8;
          poly(c,cyan,x,5,x+5,5,x+10,12,x+5,12);
        }
        poly(c,ink,25,16,72,16,63,31,36,31);
        poly(c,'#303a65',34,19,65,19,60,26,39,26);
        box(c,cyan,37,28,25,3);
        light(c,49,30,39,15,cyan+'a8');
        poly(c,grad(c,31,27,'#11d5ff8a','#159bff00'),37,31,62,31,57,57,42,57);
      });
    }
    box(c,cyan,0,-1,w,4);
    box(c,'#e4ffff',0,-1,w,1.8);
    light(c,w/2,0,w*.65,14,cyan+'8f');
  }

  // Floating shelves of ice and fractured basalt share a faceted silhouette.
  function rock(c,w,r,ground,ice) {
    const depth=ground?98:31;
    const lip=ground?22:7;
    const deep=ice?'#101d43':'#170d1a';
    const glow=ice?'#61faff':'#ff550c';
    const colors=ice?['#296497','#4782b6','#213c72','#132b58']:['#6c3133','#884039','#472533','#2c1926'];
    if(ground) box(c,grad(c,0,98,glow,ice?'#355db0':'#7e150f',deep),0,0,w,98);
    const n=Math.round(w/(ground?69:31));
    let x=0,y=depth*.66;
    for(let i=0;i<n;i++) {
      const x1=i===n-1?w:(i+1+r()*.66-.33)*w/n;
      const y1=depth*(.64+r()*.42), mid=x+(x1-x)*(.19+r()*.62);
      const d=depth*(ground?1.23:.78+r()*.59);
      const p=r()<.55?0:1, toe=ground?mid+r()*39-19:mid;
      const u=x+2+(x1-x-4)*r(), v=lip+(d-lip)*(.18+r()*.43);
      poly(c,deep,x,0,x1,0,x1,y1,toe,d,x,y);
      poly(c,colors[2+p],x+1,lip-2,x1,lip-2,x1,y1-2,toe,d-3,x,y-1);
      poly(c,colors[p],x+1,lip-2,mid,lip,u,v,toe,d-3,x,y-1);
      poly(c,colors[1-p],mid,lip,x1,lip,x1,lip+4,u,v);
      poly(c,colors[2+p],x+1,y-2,x,lip+5,u,v);
      poly(c,deep+'a9',x1,y1-3,u,v,toe,d-4);
      line(c,glow+'ad',1.1,x,lip,x+2,y*.52,x+1,y-2);
      line(c,'#ffffff32',1,mid,lip,u,v,toe,d-5);
      for(let j=0;j<(ground?10:4);j++) {
        const b=x+r()*(x1-x), a=lip+r()*(v-lip);
        poly(c,r()<.5?'#0000295f':'#ffffff20',b,a,x+(x1-x)*r(),a+r()*6,b+r()*8,a-3);
      }
      if(ice && !ground && r()<.83) {
        const dy=y+5+r()*13;
        poly(c,'#3777b6',x,lip+1,x+10,lip+3,x+5,dy);
        poly(c,'#75f2ff',x,lip+1,x+4,lip+3,x+5,dy);
        poly(c,'#ffffff',x,lip,x+2,lip+1,x+5,dy-5);
      }
      x=x1; y=y1;
    }
    box(c,grad(c,0,lip,ice?'#ffffff':'#f68d42',ice?'#88b7ed':'#55222c'),0,0,w,lip);
    for(let i=0;i<w*.19;i++) {
      const x=r()*w, len=Math.min(r()*41,w-x);
      if(ice) {
        const dy=r()*6;
        poly(c,'#7abdee',x,lip-3,x+len*.45,lip+dy+2,x+len,lip+2);
        poly(c,'#effeff',x,lip-1,x+len*.25,lip-5,x+len,lip-2,x+len*.75,lip+dy);
      } else {
        const dy=r()*lip*.7;
        poly(c,'#461623',x,lip,x+len*.4,lip-dy,x+len,lip+2);
        poly(c,'#fe8808',x,lip,x+len*.3,lip+2,x+len,lip-dy*.6);
      }
    }
    texture(c,r,w,depth*.7,w*1.7);
    box(c,ice?'#103980':'#26091b',0,-3,w,7);
    box(c,ice?'#c5f8ff':'#ff6410',0,-2,w,5);
    box(c,ice?'#ffffff':'#fff695',0,-1,w,2);
    if(!ice) {
      const count=Math.floor(w/(ground?86:72));
      for(let i=0;i<count;i++) {
        const a=(i+.31+r()*.38)*w/count;
        const b=depth*(r()-.52)*.42, d=depth*(.35+r()*.46);
        const u=a+r()*14-7, v=d*(.3+r()*.24);
        const fissure=[a,1,u,v,u+b,v*1.4,u+b*.28,d];
        line(c,'#fe3300bc',ground?6:3.4,...fissure);
        line(c,'#ffb61a',ground?2:1.3,...fissure);
        line(c,'#ff5f0d',1.2,u,v,u-b,v*1.4,u-b*.72,d*.79,u-b*1.5,d);
        light(c,a,depth*.25,32,depth*.54,'#ff420099');
      }
    }
    light(c,w/2,0,w*.78,17,glow+'88');
  }
  // Festival. Gilt wood and dark red swags embroidered with plum blossoms.
  function festival(c,w,r) {
    box(c,grad(c,0,98,'#ffa933','#713137','#42132b','#261123'),0,0,w,98);
    for(let x=0;x<w;x+=40) {
      const tilt=(x-w/2)*.14;
      line(c,'#501b30',3,x,0,x+tilt,26);
      line(c,'#ffbe67',1,x+2,0,x+tilt+2,26);
    }
    texture(c,r,w,26,w);
    box(c,'#ffdc81',0,-1,w,3);
    box(c,'#fff7d4',0,-1,w,1);
    box(c,'#2e1123',0,26,w,10);
    box(c,'#d48733',0,27,w,2);
    for(let x=-80;x<w;x+=160) {
      const red=grad(c,34,54,'#cd1633','#701033','#c12633');
      c.beginPath(); c.moveTo(x,34); c.lineTo(x+160,34);
      c.bezierCurveTo(x+144,100,x+16,100,x,34);
      c.fillStyle=red; c.fill();
      c.lineWidth=2; c.strokeStyle='#ffc04c'; c.stroke();
      for(let j=0;j<7;j++) {
        const offset=j%2?1:-1, m=x+offset*7;
        poly(c,'#4d0c2f8f',m,36,m+offset*6,35,m+offset*(23+j*5),56+j*3);
      }
      diamond(c,x,37,11,'#562034');
      crest(c,x,37);
      line(c,'#ffc459',2,x,46,x,55);
      poly(c,'#fb752d',x,51,x+4,57,x+5,74,x,71,x-5,74,x-3,57);
      line(c,'#ffca66',1.8,x-1,53,x-2,72);
      for(let i=0;i<5;i++) {
        const a=i*2*Math.PI/5;
        oval(c,'#ffcb61',x+80+Math.sin(a)*7,58-Math.cos(a)*7,4,5,a);
      }
      oval(c,'#ffca66',x+80,58,2);
      light(c,x+80,33,55,81,'#ff70283c');
    }
  }

  // A scaffold of bundled bamboo culms tied with hemp.
  function bamboo(c,w,r,ground) {
    const h=ground?13:12, count=ground?8:2;
    for(let i=0;i<count;i++) {
      const y=i*h, side=i%2;
      const cane=side?['#c5df61','#689736','#274c28','#122b28']:['#e4e97d','#8aad42','#416127','#192c2f'];
      box(c,grad(c,y,h,...cane),0,y,w,h);
      box(c,'#fff9ac81',0,y+2,w,.8);
      box(c,'#2c38288d',0,y+h-2,w,2);
      for(let x=r()*85+22;x<w-5;x+=81+53*r()) {
        poly(c,'#243b26',x-2,y,x+5,y,x+3,y+h*.6,x+5,y+h,x-1,y+h,x,y+h*.53);
        line(c,'#cad26a',2,x-1,y,x+1,y+5,x,y+h-1);
      }
    }
    texture(c,r,w,h*count,w*.6);
    const wraps=ground?8:2;
    for(let i=0;i<wraps;i++) {
      const x=ground?80+160*i:i?w-25:18;
      const end=ground?98:27;
      box(c,'#1d2c20c9',x-3,0,20,end);
      for(let j=0;j<3;j++) {
        const u=x+j*5;
        for(let y=0;y<end;y+=4) {
          line(c,'#97713f',5,u,y,u-1,y+4);
          line(c,'#e0b669',2.4,u-2,y+3,u+1,y+1);
        }
      }
      line(c,'#40341d',5,x-2,6,x+14,17);
      line(c,'#cdb160',2,x-2,6,x+14,17);
      if(!ground) {
        line(c,'#254823',1.5,x+7,25,x+3,37,x-16,42);
        poly(c,'#57ab34',x+6,30,x+17,30,x+26,40,x+14,36);
        poly(c,'#7eae23',x+5,34,x+7,41,x+3,54,x+1,45);
        poly(c,'#408735',x-1,39,x-8,45,x-22,46,x-16,41);
      }
    }
    if(ground) {
      box(c,grad(c,31,67,'#0a2d1800','#03150ceb'),0,31,w,67);
      for(let x=0;x<w;x+=16) {
        const y=49+r()*39, dx=31*r()-16;
        const shade=r()<.5?'#123629':'#051f20';
        poly(c,shade,x-8,100,x+dx*.5-6,y+12,x+dx,y,x+dx*.5+5,y+9,x+6,100);
        poly(c,'#5394386e',x-1,100,x+dx*.5-6,y+12,x+dx,y);
      }
    }
    box(c,'#19372e',0,-3,w,2);
    box(c,'#fffec6',0,-1,w,2);
    light(c,w/2,0,w*.6,16,'#ffef818f');
  }

  // Night and starlight. Masonry, inlaid gems and hanging spirit seals.
  function shrineRope(c,x1,x2) {
    const mid=(x1+x2)*.5;
    for(const [w,stroke,y] of [[5,'#21071e',27],[3,'#7b0d34',26],[1,'#f54b57',25]]) {
      c.beginPath(); c.moveTo(x1,y);
      c.quadraticCurveTo(mid,64,x2,y);
      c.lineWidth=w; c.strokeStyle=stroke; c.stroke();
    }
    for(const f of [.33,.67]) {
      const x=x1+(x2-x1)*f,y=26+76*f*(1-f);
      poly(c,'#e6c6be',x,y-2,x+5,y-1,x+1,y+5,x+6,y+5,x,y+12,x+2,y+7,x-3,y+6);
    }
  }
  function nightBridge(c,w,r) {
    for(let i=0;i<13;i++) {
      const x=i*w/13, x1=(i+1)*w/13;
      const h=22+9*r(), d=21+r()*9;
      poly(c,'#1c112b',x,11,x1,11,x1,h,x1-6,h+2,x+8,d+2,x,d);
      poly(c,'#533755',x+1,12,x1-1,12,x1-1,h-4,x+1,d-6);
      poly(c,'#30213e',x+3,13,x1-2,h-4,x+1,d-3);
      line(c,'#a75773',1.2,x+2,14,x1-2,14);
      line(c,'#160a2e',1.5,x+14,12,x+24,17,x+19,h-4);
    }
    for(let i=0;i<4;i++) shrineRope(c,Math.max(5,(i-.5)*w/3),Math.min(w-5,(i+.5)*w/3));
    ends(c,w,()=>{
      box(c,'#32142c',0,10,10,20);
      oval(c,'#a62539',5,23,4);
      poly(c,'#bf1a39',3,27,7,27,9,44,5,42,1,45);
      line(c,'#ff7b66',1,4,28,4,41);
    });
  }
  function celestialWings(c,w,ground) {
    const count=ground?8:1;
    const d=w/count;
    for(let i=0;i<count;i++) {
      const x=(i+.5)*d;
      c.save();
      c.translate(x,ground?45:21);
      if(ground) c.scale(.93,2.25);
      for(const flip of [1,-1]) {
        c.scale(flip,1);
        const b=d*.39;
        poly(c,'#4e5364',8,0,b,-4,b-11,4,8,4);
        poly(c,'#ffcb6e',9,0,b,-5,b-10,1,9,3);
        poly(c,'#fff6ca',10,-1,b,-5,b-10,-3);
        for(let j=0;j<5;j++) {
          const u=(b-18)/5*j;
          line(c,'#704121',1.2,u+16,4,u+21,-1);
        }
        if(ground) line(c,'#ebb153',1,17,8,49,8,59,4);
      }
      c.restore();
    }
  }
  function stone(c,w,r,ground,moon) {
    const edge=moon?'#ff4a68':'#ffc76a', gem=moon?'#ff6990':'#51ffdc';
    const ink=moon?'#180e28':'#14244b', face=moon?'#5b4668':'#adc7e1';
    const h=ground?29:10, base=ground?93:26;
    box(c,ink,0,0,w,ground?base:h);
    const count=ground?14:Math.round(w/52);
    for(let i=0;i<count;i++) {
      const x=w*i/count, d=w/count;
      const tilt=ground?(x-w/2)*.08:0;
      const end=x+d+tilt+(ground?d*.08:0)-2;
      poly(c,grad(c,0,h,moon?'#ba6d85':'#fff9dd',face),x,0,x+d-2,0,end,h,x+tilt,h);
      poly(c,'#21213a4f',x+tilt,h,x+d*.66+tilt,h-5*r(),x+d-3+tilt,h);
      line(c,'#ffffff4c',1.3,x+2,0,x+tilt+2,h);
      if(ground) {
        box(c,grad(c,h,70,face,ink),x+1,h+6,d-3,65);
        poly(c,'#07072a59',x+2,h+7,x+d,h+33,x+d-3,h+65,x+2,h+65);
        if(moon) {
          line(c,ink,1.8,x+32,h+4,x+40,h+18,x+29,h+23,x+53,h+40,x+42,88);
          line(c,'#7c486e',1,x+33,h+4,x+41,h+18,x+29,h+23);
          line(c,ink,1.3,x+35,h+26,x+18,h+21,x+4,h+27);
        }
      }
    }
    texture(c,r,w,base,w*.71);
    if(moon && !ground) nightBridge(c,w,r);
    if(!moon && !ground) {
      poly(c,ink,0,h,w,h,w-15,base+6,15,base+6);
      poly(c,face+'b9',7,h,w-7,h,w-19,base+2,19,base+2);
      line(c,edge,2,10,h+5,23,base+2,w-23,base+2,w-10,h+5);
      line(c,ink,4,20,h+5,w-20,h+5);
    }
    if(!moon) celestialWings(c,w,ground);
    box(c,edge,0,h,w,2);
    const icons=ground?8:moon?3:1;
    for(let i=0;i<icons;i++) {
      const x=(i+.5)*w/icons, y=h+(ground?18:10);
      diamond(c,x,y,ground?20:15,ink);
      diamond(c,x,y,ground?16:12,edge);
      diamond(c,x,y,ground?13:10,ink);
      if(moon) {
        oval(c,gem,x,y,7); oval(c,ink,x+3,y-2,6);
        if(!ground) {
          line(c,'#7c173e',2,x,y+12,x,y+20);
          poly(c,'#ffdbbc',x-4,y+18,x+6,y+18,x+3,y+37,x-6,y+38);
          diamond(c,x,y+24,3,'#af1447'); line(c,'#af1447',1.5,x,y+25,x-1,y+34);
        }
      } else {
        diamond(c,x,y,7,gem);
        poly(c,'#faffcd',x,y-7,x+2,y-1,x+7,y,x+1,y+1,x,y+7,x-2,y+1,x-6,y,x-1,y-1);
      }
      light(c,x,y,35,28,gem+'65');
    }
    box(c,edge,0,-2,w,4); box(c,moon?'#ffcad9':'#ffffd4',0,-1,w,2);
    light(c,w/2,0,w*.65,17,gem+'aa');
  }
  function surface(c,k,w,r,ground) {
    if(k===0) roof(c,w,r,ground);
    if(k===1) steel(c,w,r,ground);
    if(k===2 || k===3) rock(c,w,r,ground,k===2);
    if(k===4) festival(c,w,r);
    if(k===5) bamboo(c,w,r,ground);
    if(k===6 || k===7) stone(c,w,r,ground,k===6);
  }

  const platforms=new Map();
  let lastScene,lamp,leaf,sunbeams;
  function scenery(k,img) {
    const iw=img?.naturalWidth ?? img?.width, ih=img?.naturalHeight ?? img?.height;
    const cached=lastScene;
    if(cached && cached.k===k && cached.img===img && cached.iw===iw && cached.ih===ih) return cached.base;
    const [hue,haze,bloom]=colors[k];
    const base=paint(W,H,c=>{
      if(iw && ih) {
        const s=Math.max(W/iw,H/ih);
        c.drawImage(img,(W-iw*s)/2,(H-ih*s)/2,iw*s,ih*s);
      } else {
        box(c,grad(c,0,H,'#141331',hue,'#392843'),0,0,W,H);
      }
      // Break the background contrast behind the silhouettes.
      box(c,grad(c,0,H,'#08061f88','#130e270d','#0605220a',haze,'#09051b'),0,0,W,H);
      const vignette=c.createLinearGradient(0,0,W,0);
      for(const p of [0,.22,.78,1]) vignette.addColorStop(p,p===0 || p===1?'#06062051':'#06062000');
      box(c,vignette,0,0,W,H);
      const r=rng(76543+k);
      // Pro Arena ein eigener Lichteinfall. Strahlen und Staub bleiben im Kulissen-Cache.
      const lightX=[960,244,1010,600,227,950,399,842][k];
      const tint=['#ffeaaa','#50cfff','#ffa83a','#acfaff','#fe94d4','#fff9a4','#ade4de','#cf9bff'][k];
      const dust=rng(4729+k);
      c.save();
      c.globalCompositeOperation='lighter';
      light(c,lightX,80,350,230,tint+'41');
      for(let i=0;i<18;i++){
        const start=lightX+dust()*190-95;
        const end=start+(640-lightX)*.73+dust()*540-270;
        const beam=c.createLinearGradient(start,0,end,floor);
        beam.addColorStop(0,tint+'12');beam.addColorStop(1,tint+'00');
        c.fillStyle=beam;c.beginPath();c.moveTo(start,0);c.lineTo(start+8,0);
        c.lineTo(end+14+dust()*80,floor);c.lineTo(end,floor);c.fill();
      }
      for(let i=0;i<88;i++){
        const y=dust()*floor,x=lightX+(dust()-.5)*(190+y*.55)+(640-lightX)*y/floor;
        box(c,tint+'65',x,y,1+dust()*2,1);
      }
      c.restore();
      if(k===0) rail(c);
      light(c,W/2,floor,970,108,bloom);
      c.translate(0,floor); surface(c,k,W,r,true);
      box(c,grad(c,18,80,'#09072200','#07051b9b'),0,18,W,80);
    });
    // Keep only the active 1280 × 720 backing store as arcade rounds change maps.
    lastScene={k,img,iw,ih,base};
    return base;
  }
  function platform(c,k,p,t,low) {
    const {x,y,w,hp}=p;
    if(hp<=0) return;
    const variation=k>=2 && x>W/2?1:0;
    const key=k+'_'+w+'_'+variation;
    if(!platforms.has(key)) {
      platforms.set(key,paint(w+60,88,a=>{
        a.translate(30,20);
        light(a,w/2,10,w*.62,27,'#06031672');
        surface(a,k,w,rng(619+w+k+variation*813),false);
      }));
    }
    c.drawImage(platforms.get(key),x-30,y-20);
    if(k===1 && !low) {
      const power=15+3*Math.sin(t*11+x)+Math.cos(t*24);
      light(c,x+49,y+35,22,power,'#54ffff9a');
      light(c,x+w-49,y+35,22,power,'#54ffff9a');
    }
    if(hp>=p.maxHp) return;
    // Revealed fracture lines become more visible as the surface weakens.
    const damaged=hp<=1, depth=k===0?23:k===1?21:26;
    const r=rng(x+1407);
    if(damaged) {
      c.save();
      c.globalAlpha*=low ? .66 : .66+.25*Math.sin(t*6);
      box(c,'#bd0023',x,y-2,w,6);
      box(c,'#ffda6f',x,y-2,w,1.5);
      c.restore();
    }
    const offsets=damaged?[.28,.69,.49,.12,.85]:[.28,.69];
    for(const off of offsets) {
      const xx=x+w*off+r()*20-10;
      const a=r()*18-9, b=r()*15-7;
      const crack=[xx,y-1,xx+a,y+6,xx+b,y+11,xx+b*2,y+depth];
      poly(c,'#14091a',xx-6,y-1,xx+5,y-1,xx+a,y+6,xx+b,y+11);
      line(c,'#14091a',4,...crack);
      line(c,'#1a071b',2,xx+b,y+11,xx-b*1.5,y+16,xx-a*1.8,y+depth*.8);
      line(c,damaged?'#ff8935':'#ffebbb',1.4,...crack);
    }
  }

  const random=rng(1234);
  const motes=Array.from({length:126},()=>[random()*1512,random()*738,random()*6.28,.18+random()*.82]);
  function maple(c) {
    c.translate(12,12);
    poly(c,'#c52112',0,4,-7,5,-4,2,-10,-2,-4,-1,-7,-8,-2,-3,0,-11,2,-3,7,-8,4,-1,10,-2,4,2,7,5);
    line(c,'#ff7133',1.4,0,-8,0,4,2,9);
    line(c,'#ff9340',1,-5,-5,0,2,6,-5);
  }
  function eruption(c,t) {
    const flare=1+.21*Math.cos(6*t)+.11*Math.sin(13*t);
    light(c,969,188,93*flare,87*flare,'#ff9110aa');
    light(c,969,188,57*flare,21*flare,'#fff77d9c');
    for(let i=0;i<36;i++) {
      const [,v,a,s]=motes[i], q=(a+t*(.4+s*.6))%1;
      const x=969+Math.cos(v)*q*(40+42*s), y=188-4*q*(1-q)*(12+s*71)+25*q;
      line(c,i%2?'#ffc52cce':'#ff813296',.5+s,x,y,x+Math.cos(v)*s*3,y+(q-.5)*s*16);
    }
  }
  function iceGlints(c,t) {
    for(const [x,y] of [[343,476],[33,213],[958,581],[1012,268],[1046,435],[1212,395]]) {
      const a=Math.max(0,Math.cos(2.6*t+x))**8;
      if(a<.01) continue;
      light(c,x,y,48*a,48*a,'#5fffee99');
      light(c,x,y,36*a,3,'#ffffffff');
      light(c,x,y,3,22*a,'#ffffffff');
    }
  }
  // Sky effects run behind the platforms so even the brightest sparks never
  // obscure the landing edges. Coordinates track the background illustrations.
  const bursts=[
    [620,118,160,'#ff6098'],[923,160,88,'#af8aff'],[392,211,94,'#ffaa6a'],
    [1019,100,70,'#ffce82'],[490,275,75,'#ff739b'],[750,175,82,'#ff9ce6']
  ];
  function festivalSky(c,t) {
    light(c,150,325,114,152+18*Math.sin(t*2.4),'#ffbc36a4');
    light(c,1123,346,140,64+12*Math.sin(t*2.2),'#ff8112a4');
    for(let b=0;b<bursts.length;b++) {
      const [x,y,r,color]=bursts[b];
      const p=(t*.46+6-b*.67)%4.02;
      if(p>=1) continue;
      c.save();
      c.globalAlpha*=Math.sin(Math.PI*p);
      light(c,x,y,r*1.2,r,color+'70');
      const radius=r*(1-(1-p)**3);
      for(let j=0;j<56;j++) {
        const angle=j*Math.PI/28, m=motes[j][3]*.54+.48;
        const dx=Math.sin(angle)*m, dy=Math.cos(angle)*m;
        const x1=x+radius*dx, y1=y+radius*dy+r*p*p*.64;
        const trail=r*(1-p)*.21;
        line(c,color+'d2',1.6,x1,y1,x1-dx*trail,y1-dy*trail-r*p*.12);
        oval(c,'#fff4cd',x1,y1,1.8*m);
      }
      c.restore();
    }
  }
  function canopy(c) {
    const rays=grad(c,0,542,'#fff9b959','#f6ffd021','#ecffd000');
    for(let i=0;i<8;i++) {
      const x=435+i*38+Math.sin(i)*18;
      const length=10+19*Math.cos(i*4)**2;
      poly(c,rays,x,0,x+length,0,x-305+length*4,540,x-400,540);
    }
  }
  function forestSky(c,t) {
    light(c,227,400,68,63+11*Math.sin(2*t),'#ffe56c8e');
    light(c,1164,440,74,83+12*Math.cos(t*2.5),'#ffe7829e');
    if(!sunbeams) sunbeams=paint(760,542,canopy);
    c.save();
    c.globalAlpha*=.84+.16*Math.sin(t*.83);
    c.drawImage(sunbeams,Math.round(155+18*Math.sin(t*.41)),0);
    c.restore();
  }
  function graveyard(c,t) {
    light(c,537,184,209,192,'#ff082543');
    for(let i=0;i<7;i++) {
      const x=(t*48+1420+128-i*43)%1420-70;
      const y=207+Math.sin(x*.017+i)*24-i*9;
      const wing=Math.sin(8*t+2*i)*5-1;
      poly(c,'#190e29cb',x-10,y+wing,x-4,y-2,x,y,x+4,y-2,x+10,y+wing,x+4,y,x,y+3,x-4,y);
      const fogX=115+i*180+Math.sin(t*.42+i)*67;
      const fogY=569+Math.sin(t*.63+i)*30;
      light(c,fogX,fogY,263,39+14*Math.cos(i+t),'#bc80f44f');
    }
  }
  function nightSky(c,t) {
    // Soft matching glints travel along the painted aurora.
    for(let i=0;i<22;i++) {
      const x=135+44*i, y=i<13?69+16*i:299-(i-12)*30;
      const h=55+24*Math.sin(x+t*1.76);
      light(c,x,y,54,h,'#30ffd357');
    }
    const p=(t*.2+.34)%1;
    if(p<.22) {
      const x=787-1500*p, y=-18+641*p;
      c.save(); c.globalAlpha*=Math.sin(p*Math.PI/.22);
      line(c,'#cefffecb',1.5,x,y,x+62,y-26);
      line(c,'#ccfcff55',1,x+62,y-26,x+111,y-47);
      light(c,x,y,18,15,'#9fffffbc');
      oval(c,'#ffffff',x,y,2.5); c.restore();
    }
  }
  function driftingParticles(c,k,t) {
    const n=k===7?73:48;
    for(let i=0;i<n;i++) {
      const [u,v,a,s]=motes[i];
      const phase=t*(.8+s)+a;
      if(k===4 || k===7) {
        const x=u-116+Math.cos(phase)*8;
        const y=k===4?(v+734-(t*(14+33*s))%734)%734-66:v*.73+13*Math.sin(phase);
        const size=s*(1.4+Math.sin(phase*1.5));
        if(k===7 && size>1.25) {
          const h=size*3;
          poly(c,'#fff5afde',x-h,y,x-1,y-1,x,y-h*1.33,x+1,y-1,x+h,y,x+1,y+1,x,y+h*1.33,x-1,y+1);
        } else oval(c,i%2?'#ffeb82c6':'#fff7d6ae',x,y,size);
      } else {
        const x=(u+t*(28+54*s))%1512-113+31*Math.sin(phase);
        const y=(v+t*(24+30*s))%687-32+19*Math.cos(phase);
        if(k===5 && i%2===0) {
          oval(c,'#fffdb1cc',x,y,s*2.7);
          light(c,x,y,13*s,13*s,'#fff4627f');
        } else {
          const dx=Math.cos(phase)*s*11, dy=Math.sin(phase)*s*8;
          const tint=k===5?i%3?'#86bc32e0':'#325e22de':i%3?'#d72250d3':'#ff5679e4';
          poly(c,tint,x-dx,y-dy,x+1,y-s*3,x+dx,y+dy,x-3,y+s*3);
        }
      }
    }
  }
  function weather(c,k,t,low,sky) {
    if(k>=4) {
      if(!low) driftingParticles(c,k,t);
      return;
    }
    const count=[47,126,104,83][k];
    if(k===0) {
      if(!lamp) lamp=paint(140,140,lantern);
      if(!leaf) leaf=paint(24,24,maple);
      ends(c,W,i=>{
        const x=49+(low?0:Math.sin(t*1.6+i)*4), y=i?180:211;
        line(c,'#391124',2,45,-sky,x,y-26);
        c.drawImage(lamp,x-70,y-70);
      });
    }
    if(low) return;
    if(k===2) iceGlints(c,t);
    if(k===3) eruption(c,t);
    if(k>=2) {
      for(let j=0;j<4;j++) {
        const x=135+334*j+83*Math.sin(t*.49+j);
        const y=floor-11+8*Math.sin(t*1.2+j);
        light(c,x,y,255,26+11*Math.sin(t*1.31+j*4),k===2?'#cef9ff73':'#f84d0d70');
      }
    }
    for(let i=0;i<count;i++) {
      const [u,v,a,s]=motes[i];
      if(k===0) {
        const x=(u+t*(21+58*s))%1512-113+43*Math.sin(t*1.27+a);
        const y=(v+t*(21+42*s))%682-35+12*Math.cos(t*1.12+a);
        const f=Math.sin(t*2+a);
        if(i%3) oval(c,i%2?'#f99643ed':'#ffa7acdc',x,y,s*6,s*(1+Math.abs(f)*2),f*1.8);
        else {
          c.save();
          c.translate(x,y); c.rotate(t+a);
          c.scale(s,s*f); c.drawImage(leaf,-12,-12);
          c.restore();
        }
      } else if(k===1) {
        const x=(u+1512-(t*(49+66*s))%1512)%1512-116;
        const y=(v+t*(370+495*s))%738-30;
        if(y<floor-12) line(c,'#9ce9ff51',.4+s*.69,x,y,x-2*s,y+15*s);
        else if(y<floor+15) oval(c,'#aaeaff80',x,y,4*s,.86);
      } else if(k===2) {
        const x=(u+t*(16+32*s))%1512-116+21*Math.cos(t+a);
        const y=(v+t*(27+58*s))%675-35;
        oval(c,'#ffffffbd',x,y,s*2.2);
      } else {
        const x=u-116+31*Math.sin(t+a);
        const y=floor+10-(v+t*(40+65*s))%738;
        if(y<0) continue;
        line(c,i%3?'#ff7029bc':'#fff171ce',s*2.4,x,y,x+s*2,y-s*7);
        if(i%4===0) light(c,x,y,s*13,s*14,'#ff4f0a9b');
      }
    }
  }
  const reduziert=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function draw(ctx,index,img,pieces,t,low,sky=0) {
    ctx.save();
    const scene=scenery(index,img);
    if(sky>0){
      // Hintergrund proportional bis zur Bodenlinie aufziehen.
      const span=W*floor/(floor+sky);
      ctx.drawImage(scene,(W-span)/2,0,span,floor,0,-sky,W,floor+sky);
      ctx.drawImage(scene,0,floor-1,W,H-floor+1,0,floor-1,W,H-floor+1);
    }else ctx.drawImage(scene,0,0);
    if(!low) {
      if(index===4) festivalSky(ctx,t);
      if(index===5) forestSky(ctx,t);
      if(index===6) graveyard(ctx,t);
      if(index===7) nightSky(ctx,t);
    }
    // Gebrochene Spiegelung der Kulisse auf dem Arenaboden.
    if(!low){
      ctx.save();
      for(let y=0;y<H-floor;y+=4){
        const d=y/(H-floor);
        ctx.globalAlpha=.29*(1-d)*(index===3?1:.62);
        ctx.drawImage(scene,0,floor-y*2-8,W,8,Math.sin(y*32+t*.8)*d*9,floor+y,W,4);
      }
      ctx.restore();
    }
    if(!low){
      // Licht der schwebenden Plattformen auf dem Boden der jeweiligen Arena.
      const tint=['#53cfff55','#ff466455','#ffae4855','#4dfbfa55','#b895ff55','#a7ff7555','#95ace855','#f780e755'][index];
      ctx.save();
      ctx.globalCompositeOperation='lighter';
      for(const p of pieces){
        if(p.hp<=0 || p.y>=floor) continue;
        ctx.globalAlpha=Math.max(.16,1-(floor-p.y)/H)*(.84+.16*Math.sin(t*2+p.x));
        light(ctx,p.x+p.w*.5,floor+9,p.w*.68,16,tint);
        light(ctx,p.x+p.w*.5,p.y+10,p.w*.58,20,tint);
      }
      ctx.restore();
    }
    // Dünne Reflexe folgen den Kanten der schwebenden Plattformen.
    if(!low && !reduziert){
      ctx.save();ctx.globalCompositeOperation='lighter';
      for(const p of pieces){
        const x=p.x+p.w*(.5+.42*Math.sin(t*1.7+p.x));
        const y=floor+5+(floor-p.y)*.065;
        for(let i=0;i<6;i++){
          ctx.globalAlpha=(6-i)*.058;
          ctx.fillStyle=index===2?'#ffe78e':'#bdecff';
          const w=(7-i)*5;
          ctx.fillRect(x-w/2+Math.sin(i*12+t*4)*8,y+i*4,w,1.5);
        }
      }
      ctx.restore()
    }
    for(const p of pieces) platform(ctx,index,p,t,low);
    weather(ctx,index,t,low,sky);
    ctx.restore();
  }
  return {layout,draw};
})();
