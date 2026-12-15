// Drawn entirely from match time and event lifetime, including slow-motion replays.
const Spectacle = (() => {
  const {PI,cos,sin}=Math, TAU=2*PI, white='#fff9dc', ink='#100e2c';
  const sat=v=>Math.max(0,Math.min(1,v));
  const out=v=>1-(1-sat(v))**3;
  // Both public draws set this before entering any of the helpers. Keep the
  // original angle, orbit and phase for every retained element at every tier.
  let tier=0;
  const fragmentCounts=[19,13,7,4],teamCounts=[27,18,10,5];
  // Secondary light, foreground fragments and the pivot of the signature artwork.
  const motifs={
    kuro:['#bbffff','bolt',1], ryujin:['#ffb22e','blade',1], sora:['#fff2a0','star',1],
    vex:['#fc78ff','star'], ren:['#aff572','leaf'], yuki:['#d3faff','gem'],
    onyx:['#ffde62','coal',1], mika:['#ffbecf','petal',1], raiko:['#b4fffd','bolt'],
    nami:['#69fdea','crest'], akari:['#ffba36','leaf'], zero:['#baffcf','gem'],
    wukong:['#fff6b4','star'], anubis:['#ffcc56','gem',1], thor:['#e5ffff','bolt',1],
    medusa:['#efe656','gem'], hades:['#ff4c92','coal',1], athena:['#fffdf2','star'],
    susanoo:['#a9ffef','crest'], amaterasu:['#ffee52','star'], merlin:['#ebacff','star'],
    arthur:['#fffba9','blade',1], loki:['#aff772','feather',1], ra:['#fff167','feather'],
    hayate:['#97eaff','feather',1], hikari:['#ffe6a3','star'], shin:['#ff931f','blade',1],
    hotaru:['#ff99ed','petal',1], rei:['#f6fdff','gem'], daichi:['#ffc34c','coal',1],
    tsubaki:['#ffcb80','petal',1], riku:['#8cf9ff','bolt',1], kaede:['#ffc536','leaf',1],
    shiro:['#a8fffb','bolt'], aoi:['#d7ff7a','leaf',1], yoru:['#fd85ff','star']
  };
  function poly(c,col,...xy){
    c.fillStyle=col;c.beginPath();c.moveTo(xy[0],xy[1]);
    for(let i=2;i<xy.length;i+=2)c.lineTo(xy[i],xy[i+1]);
    c.fill();
  }
  function rim(c,col,width=3){
    if(!tier||(tier===1&&width>=3)){
      c.strokeStyle=col+'46';c.lineWidth=width*3.1;c.stroke();
    }
    c.strokeStyle=col;c.lineWidth=tier>=2?width+.45:width;c.stroke();
    if(width>=3&&(tier<2||width>=6)){c.strokeStyle=white;c.lineWidth=width*.26;c.stroke()}
  }
  function orb(c,col,x,y,r){
    c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=col;c.fill();
  }
  function ring(c,col,r,w=2,h=r,start=0,len=TAU){
    c.beginPath();c.ellipse(0,0,r,h,0,start,start+len);rim(c,col,w);
  }
  function spark(c,x,y,r,col){
    poly(c,col,x-r,y,x-r*.18,y-r*.14,x,y-r*1.36,x+r*.18,y-r*.14,x+r,y,x+r*.18,y+r*.14,x,y+r*1.36,x-r*.18,y+r*.14);
  }
  function spoke(c,n,angle,fn){
    c.save();c.rotate(angle);
    const step=TAU/n;
    for(let i=0;i<n;i++){fn(i);if(i+1<n)c.rotate(step)}
    c.restore();
  }
  // Curved pinions taper along two independent arcs. The shorter row opens last.
  function wings(c,col,light,u,raven=false){
    for(const side of [-1,1]){
      c.save();c.scale(side,1);
      c.rotate(-.21*sin(u*4.1)-.15);
      for(let j=0;j<8;j++){
        if(tier>=2&&(j===3||j===5)||tier===3&&(j===1||j===6))continue;
        const y=-162+j*30, x=312-j*19;
        const tipY=y+16*sin(u*5+j*.59);
        c.beginPath();c.moveTo(7,4);
        c.bezierCurveTo(78,-64,152,y*.29-28,x,tipY);
        c.quadraticCurveTo(x-70,tipY+77,60,20-j*2);
        c.lineTo(32,20);c.closePath();
        c.fillStyle=raven?ink+'d9':j%2?col+'83':col+'c9';c.fill();
        rim(c,j%2?col:light,1.5);
        if(tier<2)poly(c,light+'a2',44,9,x-20,tipY+12,x*.47,y*.45+19);
      }
      c.restore();
    }
  }
  function sun(c,col,b,u,eclipse){
    if(tier<2)orb(c,col+'43',0,0,124);
    // Submit the rays as compound paths. Long rays are the odd spokes in
    // every version, including the cheaper twelve-ray silhouette.
    c.save();c.rotate(.11*u);
    for(let j=0;j<(tier===3?1:2);j++){
      const step=tier===3||j===1&&tier>=1?2:1;
      c.beginPath();
      for(let i=step-1;i<24;i+=step){
        const h=(156+(i%2)*64+22*sin(u*4+i))*(j?.9:1);
        const x=sin(i*PI/12),y=cos(i*PI/12);
        const left=j?4:15,right=j?8:16;
        c.moveTo(88*x-left*y,-88*y-left*x);
        c.lineTo(h*x,-h*y);
        c.lineTo(88*x+right*y,-88*y+right*x);c.closePath();
      }
      c.fillStyle=j?b:col+'bb';c.fill();
    }
    c.restore();
    orb(c,eclipse?ink:col,0,0,91);
    orb(c,eclipse?'#10091b':b,0,0,78);
    ring(c,b,95,5);if(tier<3)ring(c,white,112,1.4);
    if(eclipse)spark(c,77,-56,28,white);
  }
  function orbit(c,col,b,u,num,flat,beads){
    for(let j=0;j<num;j++){
      c.save();c.rotate(j*PI/num+u*.7);
      const r=127+j*23,h=flat?r*.23:r*.54;
      ring(c,j%2?b:col,r,2,h);
      const step=beads?(tier===3?4:tier===2?2:1):tier===3?2:1;
      for(let k=0;k<(beads?8:2);k+=step){
        const a=u*(j+1)*2+k*(beads?PI/4:PI),x=r*cos(a),y=h*sin(a);
        if(!tier)orb(c,col+'55',x,y,13);
        orb(c,b,x,y,6);if(tier<2)orb(c,white,x-1,y-2,3);
      }
      c.restore();
    }
  }
  function rose(c,col,b,u,n){
    for(let j=0;j<(tier===3?1:2);j++)spoke(c,n,(j?1:-1)*u*.48,i=>{
      const h=189-j*58+sin(i+u*5)*8, w=n===5?92:44;
      c.beginPath();c.moveTo(0,0);
      c.bezierCurveTo(-w,-h*.67,-w*.5,-h-14,0,-h+7);
      c.bezierCurveTo(w*.5,-h-14,w,-h*.68,0,0);
      c.fillStyle=j?b+'4e':col+'85';c.fill();if(tier<2||!j)rim(c,j?col:b,2.2);
      if(tier<2)poly(c,b+'ac',-7,-42,0,-h+33,9,-54);
    });
  }
  function frost(c,col,b,u){
    spoke(c,6,u*.33,()=>{
      poly(c,col+'cc',-11,-71,0,-208,12,-71,0,-25);
      poly(c,white,-5,-74,0,-185,0,-36);
      for(const side of [-1,1])for(let y=-82;y>=-117;y-=35){
        if(tier>=2&&y===-82)continue;
        poly(c,b,0,y,58*side,y-49,10*side,y+9);
        if(tier<2)poly(c,col,0,y+26,39*side,y+6,0,y+48);
      }
      if(tier<3)spark(c,0,-213,9,white);
    });
  }
  function lightning(c,col,b,u,n){
    spoke(c,n,u*.42,i=>{
      const a=32*sin(i*9+u*7);
      c.beginPath();c.moveTo(0,-41);c.lineTo(a,-94);c.lineTo(a+25,-84);
      c.lineTo(-6,-158);c.lineTo(a-5,-141);c.lineTo(-11,-224-31*cos(i));
      rim(c,i%2?col:b,i%2?4:2);
      if(tier<2)poly(c,col+'80',-12,-83,8,-110,a+24,-201,1,-152);
    });
  }
  function cyclone(c,col,b,u,n){
    for(let i=0;i<n;i+=tier>=2?2:1){
      c.save();
      const p=(i/n+u*.47)%1;
      c.globalAlpha*=sat(p*17)*sat((1-p)*17);
      c.translate(25*sin(u*4+p*6),41-p*298);
      c.rotate(.12*cos(p*7+u*6));
      const r=79+169*p;
      ring(c,i%2?col:b,r,2+3*p,17+25*p,i+u*6,4.1);
      c.restore();
    }
  }
  function tails(c,col,b,u,n){
    for(let i=0;i<n;i++){
      c.save();const a=(i-(n-1)/2)*2.86/(n-1);
      c.rotate(a+.08*sin(u*6+i));const h=175+52*cos(a)+15*sin(u*5+i*1.2);
      c.beginPath();c.moveTo(0,32);c.bezierCurveTo(-31,-70,67,-113,-15,-h);
      c.bezierCurveTo(104,-137,12,-70,0,32);c.fillStyle=col+'a1';c.fill();rim(c,b,2.5);
      if(tier<2)spark(c,-15,-h,11,white);
      c.restore();
    }
  }
  function eruption(c,col,b,u,lava){
    for(let i=-6;i<=6;i+=tier>=2?2:1){
      const x=i*36, h=(lava?107:62)+82*cos(i*17+2*u)**2+42*sin(u*3);
      const sway=x*.36+15*cos(u*8+i);
      const w=tier>=2?40:26;
      poly(c,col+'a4',x-w,56,x+sway*.7,-h*.32,x+sway,-h,x+16,-h*.21,x+w+4,56);
      if(tier<3||lava)poly(c,b+'da',x-11,56,x+sway*.66,-h*.6,x+14,56);
      if(!lava)poly(c,ink+'d6',x-20,60,x+sway*.6,-h*.65,x+23,-h*.27,x+31,60);
    }
  }
  function arch(c,col,b,u,pyramid){
    if(pyramid){
      const x=216,y=55;
      for(let i=0;i<3;i++){
        const h=-269+65*i;
        if(!i||tier<2)poly(c,col+'35',-x,y,0,h,x,y);
        c.beginPath();c.moveTo(-x,y);c.lineTo(0,h);c.lineTo(x,y);c.closePath();rim(c,i===0?b:col,3.6);
      }
      spark(c,0,-269,24+7*sin(u*4),white);
    }else{
      for(const sign of [-1,1]){
        poly(c,col+'d0',sign*131,51,sign*115,-213,sign*145,-213,sign*170,51);
        poly(c,b,sign*162,51,sign*143,-213,sign*138,-213);
      }
      c.beginPath();c.moveTo(-221,-241);c.quadraticCurveTo(0,-185,221,-241);rim(c,b,13);
      poly(c,col,-188,-166,188,-166,183,-155,-183,-155);
      poly(c,col,-18,-215,18,-215,18,-159,-18,-159);
      spark(c,0,-186,17,white);
    }
  }
  function sigil(c,col,b,u,n){
    spoke(c,n,u*.42,()=>{
      const x=150*sin(PI/n), y=150*cos(PI/n);
      c.beginPath();c.moveTo(-x,-y);c.lineTo(0,-179);c.lineTo(x,-y);rim(c,col,4);
      poly(c,b+'bb',-12,-y,0,-204,12,-y,0,-118);
      if(tier<2)spark(c,0,-183,8,white);
    });
  }
  // Art is centered on the caster or the marked point. Aim stays fixed during a dodge.
  function signature(c,id,col,b,u){
    switch(id){
      case 'kuro':lightning(c,col,b,u,9);break;
      case 'ryujin':
        c.translate(0,-93);sun(c,col,b,u,true);
        spoke(c,10,-u*1.25,i=>poly(c,i%2?col:b,-133,-36,94,-68,241,-133,113,-73));
        break;
      case 'sora':c.translate(0,-107);sun(c,col,b,u,false);break;
      case 'vex':
        orb(c,'#140325ed',0,0,100);ring(c,b,96,7);orbit(c,col,b,u,3,true,false);break;
      case 'ren':tails(c,col,b,u,5);break;
      case 'yuki':frost(c,col,b,u);break;
      case 'onyx':eruption(c,col,b,u,true);break;
      case 'mika':rose(c,col,b,u,5);break;
      case 'raiko':
        for(let j=-3;j<=3;j++){
          if(tier===3&&Math.abs(j)===2)continue;
          c.save();c.translate(j*56,0);c.rotate(j*.045);
          ring(c,j%2?col:b,37,3,135-21*Math.abs(j),j+u*6,5);c.restore();
        }break;
      case 'nami':
        for(const s of [-1,1]){
          c.save();c.scale(s,1);
          for(let i=0;i<6;i++){
            if(tier>=2&&(i===1||i===3)||tier===3&&i===4)continue;
            const x=i*24+78+18*sin(u*6+i*.37),y=-64-i*14+11*cos(u*6+i*.37);
            c.beginPath();c.moveTo(0,52);c.bezierCurveTo(x,47,x-40,y-128,x+93,y-30);
            c.bezierCurveTo(x+35,y-53,x+23,16,x+106,53);
            c.fillStyle=col+'53';c.fill();rim(c,i%2?b:col,2.6);
          }
          c.restore();
        }break;
      case 'akari':wings(c,col,b,u);break;
      case 'zero':sigil(c,col,b,u,6);sigil(c,b,col,-u,3);break;
      case 'wukong':
        c.translate(0,-100);ring(c,col,149,6);ring(c,b,140,2);
        spoke(c,8,-u*.43,()=>{orb(c,col,0,-146,14);if(tier<2)orb(c,b,0,-149,8)});
        for(const side of [-1,1]){
          c.save();c.scale(side,1);
          for(let j=0;j<(tier>=2?1:3);j++){
            c.save();c.translate(158+j*35,31+j*19+sin(5*u+j)*7);
            ring(c,j%2?b:col,31-j*4,5,27-j*3,1.6,4.75);c.restore();
          }
          c.restore();
        }
        c.rotate(-.12+.17*cos(u*4));
        poly(c,col,-219,-31,219,-31,219,-18,-219,-18);
        poly(c,white,-219,-31,219,-31,219,-27,-219,-26);
        for(const x of [-209,-196,196,209]){
          poly(c,b,x-4,-38,x+5,-38,x+5,-11,x-4,-11);
          if(tier<2)spark(c,x,-33,9,white);
        }
        break;
      case 'anubis':arch(c,col,b,u,true);break;
      case 'thor':lightning(c,col,b,u,6);sigil(c,col,b,-u,3);break;
      case 'medusa':
        c.translate(0,-141);
        c.beginPath();c.moveTo(-223,0);c.quadraticCurveTo(0,-167,223,0);c.quadraticCurveTo(0,167,-223,0);
        c.fillStyle=ink+'ce';c.fill();rim(c,col,6);
        orb(c,col,0,0,67);ring(c,b,67,4);
        poly(c,ink,0,-66,14,0,0,66,-14,0);spark(c,-26,-15,17,white);break;
      case 'hades':
        eruption(c,col,b,u,false);
        // The reflected chain lies directly over the first. Its two outlines
        // merge into one on the reduced-detail pass.
        for(let side=-1;side<=(tier>=2?-1:1);side+=2)for(let i=0;i<12;i++){
          const x=(i*34-182)*side,y=-140+131*sin(i*PI/11);
          c.save();c.translate(x,y);c.rotate(side*.85*cos(i*PI/11));
          ring(c,i%2?b:col,29,3,7+3*cos(6*u+i));c.restore();
        }
        break;
      case 'athena':
        wings(c,col,b,u*.55);
        poly(c,col+'a2',-91,-151,0,-181,91,-151,74,0,0,66,-74,0);
        c.translate(0,-99);ring(c,b,54,4);spark(c,0,0,41,b);break;
      case 'susanoo':cyclone(c,col,b,u,9);break;
      case 'amaterasu':c.translate(0,-86-121*out(u));sun(c,col,b,u,false);break;
      case 'merlin':
        c.translate(0,-101);sigil(c,col,b,u,5);orbit(c,col,b,u,2,false,false);break;
      case 'arthur':
        c.translate(0,-146);
        poly(c,col+'cd',-157,-83,-59,-28,0,-164,59,-28,157,-83,103,53,-103,53);
        poly(c,'#ff9805c9',-138,-62,-51,-16,0,-137,53,-17,139,-62,99,35,-99,35);
        poly(c,col,0,-129,43,-23,0,35,-43,-23);
        poly(c,ink,0,-81,21,-22,0,19,-21,-22);
        spark(c,0,-28,19,white);
        for(const s of [-1,1]){
          spark(c,157*s,-83,19,white);spark(c,57*s,9,19,b);
        }
        spark(c,0,-164,28,white);ring(c,b,147,4,19);break;
      case 'loki':
        c.translate(0,-63);wings(c,col,b,-u,true);
        ring(c,col,83,3,95);
        for(const side of [-1,1]){
          c.save();c.scale(side,1);
          poly(c,b,8,-28,49,-66,64,-127,65,-61,19,-4);
          poly(c,col,0,-33,47,-28,69,9,44,52,11,33,0,74);
          poly(c,ink,7,3,50,-11,27,13);
          c.restore();
        }
        break;
      case 'ra':
        c.translate(0,-64);wings(c,col,b,u*.43);c.scale(.66,.66);sun(c,col,b,u,true);break;
      case 'hayate':wings(c,col,b,u*1.57,true);break;
      case 'hikari':arch(c,col,b,u,false);break;
      case 'shin':
        sigil(c,col,b,-u,4);
        spoke(c,4,u*.22,i=>poly(c,i%2?col:b,-40,-204,-12,50,59,185,-32,25));break;
      case 'hotaru':
        for(const s of [-1,1]){
          c.save();c.scale(s*(.78+sin(u*8)*.21),1);
          for(let i=0;i<2;i++){
            c.save();c.rotate(i*1.2-.64);
            c.beginPath();c.moveTo(0,0);c.bezierCurveTo(68,-90,288,-122,253,-51);
            c.bezierCurveTo(236,49,103,77,0,0);c.fillStyle=col+'84';c.fill();rim(c,b,4);
            for(let j=0;j<5;j+=tier>=2?4:tier===1?2:1)spark(c,216-j*15,-27+j*17,16-j*2,white);
            c.restore();
          }c.restore();
        }break;
      case 'rei':tails(c,col,b,u,9);break;
      case 'daichi':
        c.translate(0,51);for(let i=0;i<4;i++)ring(c,i%2?b:col,121+i*52,5,40+i*14,u*5+i,4.85);break;
      case 'tsubaki':rose(c,col,b,u,10);break;
      case 'riku':
        for(let i=0;i<13;i+=tier>=2?2:1){
          const p=i/12,x=-188+392*p,y=-121+79*sin(8*p+u*5);
          c.save();c.translate(x,y);ring(c,i%2?b:col,20+i*1.5,4,42,2*p+u,4.89);c.restore();
        }break;
      case 'kaede':cyclone(c,col,b,u,5);break;
      case 'shiro':c.translate(0,-74);orbit(c,col,b,u,3,false,true);break;
      case 'aoi':
        for(let j=-4;j<=4;j+=tier===3?2:1){
          const x=j*53,top=-156-69*sin(j*13+u);
          poly(c,col+'99',x-10,55,x*1.31,top,x+10,55);
          for(let k=0;k<3;k+=tier>=2?2:1){
            const y=top+63*k,side=(j+k)%2?1:-1;
            poly(c,b+'d0',x*1.18,y+42,x*1.18+56*side,y,x*1.18+20*side,y+34);
          }
        }break;
      case 'yoru':
        c.translate(0,-171);orb(c,col,0,0,98);orb(c,'#110d23',25,-9,96);
        ring(c,b,104,3,104,.88,3.6);spark(c,-72,-61,27,white);
        break;
    }
  }
  function fragment(c,kind,col,b){
    if(tier>=2){
      // Keep the element's silhouette, collapse its inlay and rim to one fill.
      switch(kind){
        case 'blade':poly(c,b,-23,1,14,-5,35,-6,16,-2);return;
        case 'crest':ring(c,b,9,3,8,1,4.6);return;
        case 'bolt':poly(c,b,-17,6,3,-8,1,-2,21,-7,-6,9,-3,3);return;
        case 'leaf':case 'petal':poly(c,col,-12,3,-5,-5,12,-4,5,3);return;
        case 'feather':poly(c,b,-17,4,-2,-8,15,-6,10,-1,17,-1,8,6);return;
        case 'coal':poly(c,col,-9,0,1,-7,8,-4,11,6,-3,7);return;
        case 'gem':poly(c,b,-14,0,0,-6,16,0,-1,7);return;
        default:spark(c,0,0,14,col);return;
      }
    }
    switch(kind){
      case 'blade':
        poly(c,col,-23,1,14,-5,35,-6,16,-2);
        poly(c,b,-20,2,13,-2,25,-3,11,1);break;
      case 'crest':
        ring(c,col,9,3,8,1,4.6);orb(c,b,13,4,3);break;
      case 'bolt':
        poly(c,col,-17,6,3,-8,1,-2,21,-7,-6,9,-3,3);
        poly(c,white,-7,3,0,-3,-1,0,11,-3,-3,5,-1,2);break;
      case 'leaf':
      case 'petal':
        c.beginPath();c.moveTo(-11,1);c.bezierCurveTo(-7,-8,14,-10,11,-2);c.quadraticCurveTo(11,8,-11,1);
        c.fillStyle=col;c.fill();poly(c,b,-10,1,9,-4,0,2);break;
      case 'feather':
        poly(c,ink,-17,4,-2,-8,15,-6,10,-1,17,-1,8,6);
        poly(c,b,-21,7,15,-5,0,2);break;
      case 'coal':
        poly(c,ink,-9,0,1,-7,8,-4,11,6,-3,7);poly(c,col,-9,0,1,-8,10,-4,1,-3);break;
      case 'gem':
        poly(c,col,-14,0,0,-6,16,0,-1,7);poly(c,b,-12,0,0,-5,5,0);break;
      default:spark(c,0,0,14,col);spark(c,0,0,7,white);
    }
  }
  // The shower follows a deterministic spiral. Drawing a prefix keeps each
  // surviving fragment on its original path when frame load changes.
  const trajectories=Array.from({length:27},(_,i)=>{
    const a=-PI*(.08+.84*((i*.618)%1));
    return {a,dx:cos(a),dy:sin(a),delay:(i%6)*.064,r:116+249*(i*.377%1),size:.43+.65*(i*.747%1)};
  });
  function shower(c,kind,col,b,age,e){
    const heavy=kind==='coal', count=(e.ally?teamCounts:fragmentCounts)[tier];
    const fixed=kind==='blade'||kind==='bolt';
    const start=age-(e.ally?.54:.28);
    for(let i=0;i<count;i++){
      const tr=trajectories[i],dt=start-tr.delay;
      if(dt<0||dt>1.02)continue;
      const d=74+(1-Math.exp(-2.8*dt))*tr.r;
      const x=d*tr.dx, y=d*tr.dy+(heavy?288:181)*dt*dt;
      const size=tr.size*sat(dt*12)*sat((1.02-dt)*3);
      if(size<=.02)continue;
      const angle=tr.a+(i%2?-1:1)*dt*5;
      const dx=(fixed?tr.dx:cos(angle))*size,dy=(fixed?tr.dy:sin(angle))*size;
      c.save();c.transform(dx,dy,-dy,dx,x,y);
      const tint=e.ally&&i%2?e.ally:col;
      fragment(c,kind,tint,b);c.restore();
    }
  }
  // A double helix meets at the team marker as the two strikes land at 740 ms.
  function fusion(c,e,age){
    const p=sat(age/.74), pulse=out((age-.74)/.72);
    c.save();c.translate(e.tx,e.ty);
    for(const s of [-1,1]){
      const col=s<0?e.ally:e.color;
      const a=s*PI*.5+(1-p)*3.6+pulse*3;
      c.save();c.rotate(a);
      const r=75+144*(1-p)+pulse*271;
      ring(c,col,r,6,r*.83,0,2.27);
      if(tier<2)ring(c,col,r+13,1.6,r*.83+15,.22,2.55);
      spark(c,r,0,25,white);
      c.restore();
      if(p<1){
        c.save();c.globalAlpha*=sat((1-p)*5);
        c.beginPath();
        const x=326*(1-p)*s,y=-212*(1-p)+44*Math.sin(3*PI*p)*s;
        c.moveTo(x,y);c.bezierCurveTo(122*s,y-114,-63*s,-236,258*s,-274);
        rim(c,col,4);c.restore();
      }
    }
    c.restore();
  }
  function ultimate(ctx,e,t,front,detail=0){
    const key=e.hero.id, style=motifs[key];
    if(!style || e.life<=0)return;
    const [b,kind,target]=style;
    const x=target?e.tx:e.x,y=target?e.ty:e.y;
    const age=1.75-e.life, grow=out(age/.5);
    const alpha=sat(age/.21)*sat((e.life-.12)/.7);
    if(alpha<=0||front&&age<(e.ally?.54:.28))return;
    tier=Math.max(0,Math.min(3,detail|0));
    ctx.save();ctx.lineJoin='round';
    ctx.globalAlpha*=alpha;
    if(!front&&e.ally)fusion(ctx,e,age);
    ctx.translate(front&&e.ally?e.tx:x,front&&e.ally?e.ty:y);ctx.scale(e.dir||1,1);
    if(front){
      ctx.globalAlpha*=.88;
      shower(ctx,kind,e.color,b,age,e);
    }else{
      const s=.14+.76*grow+.24*out((age-.47)/1.15);
      ctx.scale(s,s);
      ctx.globalAlpha*=e.ally ? .65 : .81;
      signature(ctx,key,e.color,b,age);
    }
    ctx.restore();
  }
  function aura(ctx,f,t,detail=0){
    const style=motifs[f.hero.id];
    if(!style||f.hp<=0)return;
    tier=Math.max(0,Math.min(3,detail|0));
    const col=f.color||f.hero.color,b=style[0],kind=style[1];
    const life=f.boost?Math.min(1,f.boost*4):.51;
    const phase=t*3.6+(f.hero.index||0)*.58;
    const width=f.boss?1.3:1;
    ctx.save();ctx.translate(f.x,f.y-53*width);ctx.scale(width,width);
    ctx.globalAlpha*=life*.84;
    ctx.lineJoin='round';
    // Streamers lean against movement. Smaller orbit fragments trace the rear arc.
    const drift=Math.max(-49,Math.min(49,-(f.vx||0)*.047));
    ctx.beginPath();
    for(const side of [-1,1]){
      ctx.moveTo(25*side,48);
      ctx.bezierCurveTo(73*side,22,48*side+drift,-34,34*side+drift,-78+11*sin(phase+side));
      ctx.quadraticCurveTo(50*side+drift,-19,25*side,48);
    }
    ctx.fillStyle=tier===3?col+'91':col+'44';ctx.fill();
    if(tier<3)rim(ctx,col,1.5);
    const radius=61+4*Math.sin(phase*1.6);
    ctx.rotate(-.27);
    for(let i=0;i<(tier===3?1:tier===2?2:3);i++){
      const a=phase+i*TAU/3;
      const ca=cos(a),sa=sin(a),x=radius*ca,y=radius*.52*sa;
      ring(ctx,i===1?b:col,radius,2,radius*.52,a-.91,.93);
      ctx.save();ctx.transform(.52*ca,.52*sa,-.52*sa,.52*ca,x,y);
      fragment(ctx,kind,i===1?b:col,b);ctx.restore();
    }
    ctx.restore();
  }
  return {ultimate,aura};
})();
