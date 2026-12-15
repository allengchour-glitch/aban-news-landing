const View=(()=>{
  const canvas=document.querySelector('#world');let ctx=canvas.getContext('2d',{alpha:false});
  const TAU=Math.PI*2,{sin,cos}=Math;
  let detail=0;
  const lights=new Map(),portraits=new Map();
  function poly(color,...xy){
    ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(xy[0],xy[1]);
    for(let i=2;i<xy.length;i+=2)ctx.lineTo(xy[i],xy[i+1]);
    ctx.fill();
  }
  function box(x,y,w,h,c,slant=0){if(!slant){ctx.fillStyle=c;ctx.fillRect(x,y,w,h);return}poly(c,x+slant,y,x+w+slant,y,x+w,y+h,x,y+h)}
  function round(x,y,r,c,line=0,ry=r){
    ctx.beginPath();ctx.ellipse(x,y,Math.max(.01,r),Math.max(.01,ry),0,0,TAU);
    if(line){ctx.lineWidth=line;ctx.strokeStyle=c;ctx.stroke()}
    else{ctx.fillStyle=c;ctx.fill()}
  }
  function glow(x,y,r,c,alpha=.5){
    let sprite=lights.get(c);
    if(!sprite){
      sprite=document.createElement('canvas');sprite.width=sprite.height=96;
      const cc=sprite.getContext('2d'),g=cc.createRadialGradient(48,48,0,48,48,48);
      g.addColorStop(0,c);g.addColorStop(1,c+(c.length===4?'0':'00'));
      cc.fillStyle=g;cc.fillRect(0,0,96,96);lights.set(c,sprite)
    }
    const a=ctx.globalAlpha;
    ctx.globalAlpha=a*alpha;
    if(detail<2)ctx.globalCompositeOperation='lighter';
    else r=Math.min(r,detail===3?145:202);
    ctx.drawImage(sprite,x-r,y-r,2*r,2*r);
    if(detail<2)ctx.globalCompositeOperation='source-over';
    ctx.globalAlpha=a
  }
  // Stroke paths for steady HUD captions can be more expensive than the
  // lettering itself. Reuse their glyphs, retaining live positions and scale.
  const captions=new Map();
  let captionPixels=0;
  function stamp(text,x,y,size,color,align,stroke,family,width){
    const id=[text,size,color,align,stroke,family,width].join('|');
    let entry=captions.get(id);
    if(!entry){
      const font=(family==='Barlow'?'700 ':'')+size+'px '+family+', sans-serif';
      ctx.font=font;
      const pad=stroke+Math.ceil(.25*size);
      const w=Math.ceil(Math.min(width,ctx.measureText(text).width))+2*pad;
      const h=Math.ceil(size*1.5)+pad*2;
      const tile=document.createElement('canvas');
      tile.width=Math.ceil(w*1.25);tile.height=Math.ceil(h*1.25);
      const c=tile.getContext('2d');
      c.scale(tile.width/w,tile.height/h);
      c.font=font;c.textAlign=align;c.textBaseline='middle';c.lineJoin='round';
      const dx=align==='left'?pad:align==='right'?w-pad:w/2;
      c.strokeStyle='#080916';c.lineWidth=stroke;c.strokeText(text,dx,h/2,width);
      c.fillStyle=color;c.fillText(text,dx,h/2,width);
      if(captionPixels+tile.width*tile.height>1048576||captions.size>172){
        captions.clear();captionPixels=0
      }
      captions.set(id,entry={tile,w,h,dx});captionPixels+=tile.width*tile.height
    }
    ctx.drawImage(entry.tile,x-entry.dx,y-entry.h/2,entry.w,entry.h)
  }
  function label(text,x,y,size,color='#fff',align='center',stroke=0,family='Drive',width=1250){
    if(detail&&stroke&&size<=22&&document.fonts.status==='loaded'){
      stamp(text,x,y,size,color,align,stroke,family,width);return
    }
    ctx.font=(family==='Barlow'?'700 ':'')+size+'px '+family+', sans-serif';
    ctx.textAlign=align;ctx.textBaseline='middle';ctx.lineJoin='round';
    if(stroke){ctx.strokeStyle='#080916';ctx.lineWidth=stroke;ctx.strokeText(text,x,y,width)}
    ctx.fillStyle=color;ctx.fillText(text,x,y,width)
  }
  function ray(x,y,x2,y2,c,size,lightning=false,t=0){
    const d=Math.hypot(x2-x,y2-y);
    ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(y2-y,x2-x));
    ctx.beginPath();ctx.moveTo(0,0);
    if(lightning)for(let i=1;i<17;i+=detail>1?2:1)ctx.lineTo(d*i/17,(sin(i*344.4+t*44)*14+cos(67*i)*9)*Math.min(1,d/265));
    ctx.lineTo(d,0);
    ctx.lineJoin='miter';
    for(const [k,col] of [[2.8,c+(c.length===4?'4':'42')],[1,c],[.37,'#fff']]){
      if(detail>=2&&k>1)continue;
      ctx.lineWidth=size*k;ctx.strokeStyle=col;ctx.stroke()
    }
    ctx.restore()
  }
  function star(x,y,r,angle,c,n=4){
    ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.beginPath();
    for(let i=0;i<n;i++){
      ctx.rotate(TAU/n);ctx.moveTo(0,-r*.14);ctx.lineTo(r*(1+(i%2)*.45),0);ctx.lineTo(0,r*.14);ctx.closePath()
    }
    ctx.fillStyle=c;ctx.fill();
    ctx.restore()
  }
  function sigil(x,y,r,t,c){
    ctx.save();ctx.translate(x,y);ctx.rotate(t);
    round(0,0,r,c,3);
    if(detail===3){
      poly(c,0,-r*.97,r*.17,-r*.25,r*.96,0,r*.17,r*.25,0,r*.96,-r*.18,r*.25,-r*.97,0,-r*.18,-r*.25);
      round(0,0,r*.55,'#fff',2);ctx.restore();return
    }
    round(0,0,r*.93,c,1);
    for(let i=0;i<12;i++){
      ctx.rotate(TAU/12);
      box(-1,-r,2,r*.14,'#fff');
      if(i%2)poly(c,0,-r*.94,r*.54,0,0,-r*.83,-r*.54,0);
    }
    round(0,0,r*.55,'#fff',2);ctx.restore()
  }
  function shot(s,t){
    const {x,y,r,color:c,kind}=s;
    ctx.save();
    if(kind==='beam'){
      const q=Math.min(1,s.life*8);
      ctx.globalAlpha=q;
      ray(s.start,y,x,y,c,2*r*q);
      for(let i=0;i<6;i++){
        const dy=sin(i*17+t*29)*r*1.4;
        ray(s.start,y+dy*.43,x,y+dy,c,2+i%3,true,t+i)
      }
      glow(s.start,y,r*3,c);round(s.start,y,r*.92,'#fff');
    }else{
      ctx.translate(x,y);ctx.rotate(Math.atan2(s.vy,s.vx));
      glow(0,0,r*2.7,c,.9);
      const length=r*2+Math.hypot(s.vx,s.vy)*.076;
      poly(c+'77',-length,-r*.2,0,-r*.78,6,r*.7);
      for(let i=0;i<6;i++){
        const off=sin(t*22+i*33)*r;
        poly(c,-length*(.68+cos(i*9+t*20)*.32),off,0,off-3,0,off+2);
      }
      if(kind==='wave'){
        for(let i=0;i<3;i++){
          ctx.beginPath();ctx.moveTo(-r*.91,-r*1.46);
          ctx.quadraticCurveTo(r*1.52-i*r*.13,0,-r*.91,r*1.46);
          ctx.quadraticCurveTo(r*(i===0?.39:1.01-i*.08),0,-r*.91,-r*1.46);
          ctx.fillStyle=i===1?'#fff':c;ctx.fill();
        }
      }else if(kind==='ice'||kind==='bolt'){
        poly(c,r*1.65,0,0,-r,-r*1.9,0,0,r);
        poly('#fff',r*1.65,0,-r*.35,-r*.68,-r*1.7,0,0,r*.38);
      }else{
        if(kind!=='ring')round(0,0,r*.94,c);
        star(0,0,r*1.3,t*11,c,kind==='star'?5:7);
        for(let i=0;i<3;i++){
          ctx.rotate(t*8+i);round(0,0,r*1.13,'#fff',2,r*.56)
        }
        round(0,0,r*.68,'#fff',kind==='ring'?4:0);
      }
    }
    ctx.restore()
  }
  const behind=new Set(['recoil','fault','shock','rifts','pillar','danger','pull','sigil','trail','puff','union','crater','spectacle']);
  function effect(e,t){
    if(detail && (e.type==='chip'||e.type==='debris') && (Math.abs(e.vx)|0)%(detail+1))return;
    const p=clamp(1-e.life/e.duration,0,1),q=1-p,o=1-q*q;
    // Keep the entire timing of attack indicators. Curtailed trails, flashes
    // and dust only affect the dissipating tail of decorative impact effects.
    if(detail===3&&p>.69&&(e.type==='puff'||e.type==='spark'||e.type==='ring'||e.type==='fracture'||e.type==='chip'))return;
    const {x,y,color:c,size:r=60}=e,age=e.duration-e.life;
    ctx.save();
    ctx.globalAlpha=Math.min(1,q*2);
    switch(e.type){
      case 'recoil':{
        // Harte Schlagsilhouette und kurze, gerichtete Energiespur.
        ctx.translate(x,y);ctx.scale(e.dir,1);ctx.rotate(-.19);
        const z=(e.ko?1.72:1)*(.4+.6*o);
        ctx.scale(z,z);
        ctx.globalAlpha=Math.min(1,q*1.65);
        const n=20-detail*4;
        for(let i=0;i<n;i++){
          const k=sin(14*i+.8),l=(124+Math.abs(sin(i*189))*208)*(.9+p*.3);
          const d=i%4?1:-1,h=k*(22+94*o),w=(5+i%7)*q;
          poly('#0a0715',d*18,h*.2,d*l,h*1.38,d*128,h*.6+w*2);
          poly(i%3?c:'#fff6c7',d*9,0,d*l*.94,h*1.3,d*88,h*.47+w)
        }
        if(e.ko)star(0,0,135*q,.46,'#fff4c8',8);
        break
      }
      case 'shock':{
        ctx.translate(x,y);ctx.scale(e.dir,1);
        if(e.ground)ctx.rotate(-Math.PI/2);
        const z=e.ko?1.53:1;
        ctx.scale(z,z);
        // Versetzte Druckfronten mit weissem Kern.
        for(let i=0;i<(detail>=2?2:3);i++){
          const k=Math.min(1,Math.max(0,(p-i*.073)*1.39));
          if(k<=0||k>=1)continue;
          ctx.globalAlpha=(1-k)*.97;
          const r=(1-(1-k)**3)*167;
          ctx.beginPath();ctx.ellipse(21+k*145,0,9+r*.44,11+r*1.18,0,-1.86,1.86);
          ctx.lineWidth=(1-k)*17;ctx.strokeStyle=i===1?'#151020':c;ctx.stroke();
          ctx.lineWidth=(1-k)*6;ctx.strokeStyle='#fff';ctx.stroke()
        }
        break
      }
      case 'fault':{
        ctx.translate(x,y);
        const k=Math.min(1,p*6);
        ctx.globalAlpha=Math.min(1,q*2);
        round(0,5,201*k,'#090610c4',0,18*k);
        for(let i=0;i<16-detail*3;i++){
          const d=i%2?1:-1,l=(77+Math.abs(cos(i*87))*158)*k;
          const a=d*l,v=sin(i*28)*27;
          poly('#100c1d',0,0,a*.5,v-9,a*.71,v*.33,a,1.6*v,a*.7,v*.5,a*.54,v+6);
          poly(c,0,2,a*.5,v-4,a*.71,v*.33,a*.49,v+2);
          const u=p*(1.14+(i%5)*.21);
          if(u>1)continue;
          const ox=a*(.22+u*.8),oy=-4*u*(1-u)*(38+Math.abs(sin(i*66))*122);
          ctx.save();ctx.translate(ox,oy);ctx.rotate(d*u*6+i);
          const r=(4+i%8)*(1-u*.41);
          poly('#120d20',-r,-r,0,-1.6*r,1.4*r,-r,r,r,-r*.7,r*.8);
          poly(c,-r,-r,0,-1.6*r,1.4*r,-r,0,-.78*r);
          ctx.restore()
        }
        break
      }
      case 'rifts':{
        ctx.translate(x,y);ctx.scale(e.dir,1);
        if(e.ground)ctx.rotate(-Math.PI/2);
        const span=e.finisher?Math.PI:1.34;
        ctx.globalAlpha=Math.min(1,q*2.8);
        for(let i=0;i<15-detail*2;i++){
          const a=span*sin(45*i+.3),l=(69+(i*47)%112)*Math.min(1,.1+7*p);
          ctx.save();ctx.rotate(a);
          poly('#070716',0,0,l*.48,-6,l*.39,4,l,-11,l*.43,11,l*.51,2);
          poly(c,1,0,l*.44,-3,l*.41,5,l*.84,-6,l*.39,9,l*.47,1);
          ctx.restore()
        }
        break;
      }
      case 'comic':{
        const r=e.finisher?1.25:1;
        const w=clamp(x+e.dir*52,130,1150);
        ctx.translate(w,clamp(y-44*o,160,550)+q*9*sin(24*p));
        ctx.rotate(-.16+.07*sin(p*6));const k=r*Math.min(1+.24*Math.exp(-6*p)*sin(18*p),p*19,q*6);
        ctx.scale(k,k);ctx.transform(1,0,-.09,1,0,0);
        poly('#0b0a1a',-113,25,-70,-4,-103,-32,-42,-28,-18,-51,9,-26,82,-43,65,-18,112,-20,77,4,105,33,48,21,40,41,14,24,-39,44,-34,25);
        poly(c,-82,18,-48,-3,-88,-22,-25,-13,-15,-38,0,-16,67,-35,41,-11,96,-17,58,5,91,24,28,14,37,29,9,12,-32,35,-14,14);
        label(e.text,0,0,47,'#fff','center',9,'Racing',174);
        for(let j=0;j<3;j++){
          const a=p*7+j*2.094,xx=107*cos(a),yy=50*sin(a);
          star(xx,yy,14,a,'#0a0b12');star(xx,yy,11,a,'#ffe525')
        }
        break;
      }
      case 'nova':ctx.globalAlpha=1;Nova.draw(ctx,e,t);break;
      case 'spectacle':if(!prefs.low){ctx.globalAlpha=1;Spectacle.ultimate(ctx,e,t,false,detail)}break;
      case 'signature':{
        const xx=clamp(x,149,1131),yy=clamp(y-54-o*18,148,555);
        ctx.globalAlpha=Math.min(1,q*4,p*18);
        box(xx-133,yy,264,32,'#080a15ed',10);
        box(xx-133,yy+30,264,2,c,1);
        box(xx-133,yy,72,32,c,10);
        label(e.kind?'KONTER':'NOVA',xx-92,yy+16,18,'#090a13','center',0,'Drive',60);
        label(e.move.toUpperCase(),xx+41,yy+16,21,'#fff','center',0,'Drive',171);
        break;
      }
      case 'fracture':{
        if(prefs.low)break;
        ctx.translate(x,y);ctx.scale(e.dir*r,r);ctx.rotate(-.19);
        // Parallel ribbons sweep off the impact vector. A clash sends a second fan back.
        for(let side=0;side<(e.second?2:1);side++){
          if(side)ctx.rotate(Math.PI);
          const hue=side?e.second:c;
          ctx.globalAlpha=q*.76;
          for(let n=0;n<12-detail*2;n++){
            const a=sin(n*54+2.3),h=a*(9+38*o),length=85+(n*73%129);
            const x1=length*o*.86,x2=length*(.63+.56*o),w=(2+n%4)*q;
            poly(n%4?hue:'#fff',x1,h,x1*.97+14,h+w,x2,h*2.2+7*a,x1+22,h-w)
          }
          ctx.globalAlpha=q*q;
          for(let j=0;j<(detail>1?1:3);j++){
            ctx.beginPath();ctx.ellipse((83+j*24)*o,0,(19+j*8)*o,(60+j*26)*o,.03,-1.44,1.44);
            ctx.strokeStyle=j===1?'#fff':hue;ctx.lineWidth=(6-j)*q;ctx.stroke()
          }
        }
        break;
      }
      case 'crater':{
        if(prefs.low)break;
        ctx.translate(x,y);ctx.scale(r,r*.29);ctx.globalAlpha=Math.min(1,q*1.8);
        round(0,0,59*o,'#05061099');
        const reach=Math.min(1,p*5);
        for(let j=0;j<12;j++){
          ctx.rotate(2.4);const l=reach*(82+j*39%93);
          poly('#110f1a',0,0,l*.51,-11,l*.43,0,l,4,l*.37,13,l*.39,3);
          poly(c,0,1,l*.43,-4,l*.4,4,l*.7,5,l*.39,7,l*.41,0);
        }
        round(0,0,185*o,c,5*q);break;
      }
      case 'tech':ctx.globalAlpha=1;Techniques.draw(ctx,e,p);break;
      case 'pull':case 'ring':case 'puff':{
        const size=e.type==='pull'?r*q:r*o;
        const height=e.type==='puff'?size*.22:size;
        round(x,y,size,c,Math.max(.2,q*6),height);
        if(detail<2)round(x,y,size*.86,'#fff',1.3*q,height*.86);
        if(e.type==='pull')sigil(x,y,size,p*3,c);
        break
      }
      case 'chip':case 'debris':{
        const xx=x+e.vx*age,yy=y+e.vy*age+age*age*(e.type==='chip'?365:780);
        ctx.translate(xx,yy);ctx.rotate(e.type==='chip'?Math.atan2(e.vy+age*730,e.vx):age*7);
        if(e.type==='chip')poly(c,-12*r*q,0,0,-r,r*2,0,0,r);
        else{poly(c,-r,-r*.5,r,-r,r,r*.65,0,r);box(-r,-r*.6,r*2,2,'#ffba6d')}
        break
      }
      case 'spark':
        if(detail<3)glow(x,y,r*125,c,.86);
        star(x,y,82*q*r,e.angle,c,detail>=2?5:9);
        star(x,y,54*q*r,e.angle,'#fff',detail>=2?5:9);break;
      case 'sigil':sigil(x,y,r*(.6+.4*o),p*2,c);break;
      case 'slash':ctx.translate(x,y);ctx.rotate((e.dir||1)*(.57+.44*p));
        poly(c,-r,0,0,-20*q,r,0,0,20*q);poly('#fff',-r,0,0,-8*q,r,0,0,7*q);break;
      case 'union':{
        const k=Math.min(1,1.48*p);
        const radius=31+sin(p*18)*5+40*k;
        const a=k*TAU;
        for(const [i,col] of [c,e.second].entries()){
          const d=i?-1:1,ox=x+cos(a)*d*(1-k)*143,oy=y+sin(a)*d*(1-k)*143;
          ctx.globalAlpha=q*.7;ray(i?e.ax:e.bx,i?e.ay:e.by,ox,oy,col,5,true,t);
          ctx.globalAlpha=Math.min(1,q*3);
          glow(ox,oy,radius*1.55,col,.94);sigil(ox,oy,radius*1.3,d*a,col);
          star(ox,oy,radius*.9,d*a*.5,'#fff',4);
        }
        break;
      }
      case 'danger':{
        const a=.2+.15*sin(t*30);ctx.globalAlpha=a;box(x-r,80,r*2,y-80,c);ctx.globalAlpha=1;
        box(x-r,y-6,2*r,6,c);box(x-r,y-12,2*r*p,6,'#ffed68');
        label('!',x,183,52,'#ffe931','center',6);break
      }
      case 'pillar':{
        const h=e.height*Math.min(1,p*5+.04);
        if(detail<3)glow(x,y-h*.5,h*.68,c,.36);
        for(let i=0;i<17-4*detail;i++){
          const k=sin(i*21+p)*r*.86;
          poly(i%4?c+'a0':'#fff',x+k-r*.19*q,y,x+k+r*.19*q,y,x+k*.74,y-h*(.81+sin(i*44)*.19))
        }
        // Taper the energy into a broken, glowing edge.
        const shaft=r*.7*q;
        poly(c+'a0',x-shaft,y,x-shaft*.47,y-h*.61,x-shaft*.61,y-h*.52,x,y-h,x+shaft*.87,y-h*.63,x+shaft*.61,y-h*.66,x+shaft,y);
        poly('#fff',x-shaft*.51,y,x-shaft*.27,y-h*.59,x-shaft*.12,y-h*.4,x+shaft*.12,y-h*.91,x+shaft*.47,y);
        for(let i=0;i<6-detail;i++){
          const k=(i%2===0?1:-1)*(r*.72+i*3);
          const z=h*((p*1.44+i*.18)%1);
          poly('#ffffffcf',x+k-2,y-z,x+k+2,y-z,x+k*1.24,y-z-58)
        }
        if(!prefs.low&&detail<2)ray(x-.8*shaft,y,x+shaft*1.1,y-h*.77,c,4,true,t);
        round(x,y,r*1.62*o,c,5*q,r*o*.33);break
      }
      case 'bolt':case 'trail':
        ray(x,y,e.x2,e.y2,c,(e.size||13)*q,!e.straight&&e.type==='bolt',t);break;
      case 'number':label(e.text,x+e.dir*42*o,y-55*o+23*p*p,(e.hard?34:26)*(1+.23*sin(p*5)),c,'center',5);break;
      case 'text':label(e.text,clamp(x,80,1200),Math.max(127,y-o*36-37),27,c,'center',5);break
    }
    ctx.restore()
  }
  function fighter(f,t,injury){
    if(f.dismembered||f.death>1.5)return;
    const {x,y,color:c}=f;
    ctx.save();
    if(f.death)ctx.globalAlpha=clamp(1.6-f.death,0,1);
    if(f.ground)round(x,y,43,'#0607128a',0,7);
    if(f.boost&&f.hp&&!prefs.low)Spectacle.aura(ctx,f,t,detail);
    if(f.hp&&Math.abs(f.vx)>330&&f.ground&&!prefs.low){
      for(let i=0;i<7;i++){
        const p=(i*.34+t*4.3)%1,xo=x-f.dir*(25+p*82),yo=y-11*sin(p*3.14)-3;
        poly('#fff8',xo,yo-2,xo+26*f.dir,yo,xo,yo+1)
      }
    }
    if(f.boost||f.boss||f.energy>=100&&f.hp){
      glow(x,y-54,f.boost?127:92,c,f.boost?.68:.39);
      const n=f.boost?25-6*detail:9-2*detail;
      for(let i=0;i<n;i++){
        const p=(t*(.9+i%3*.33)+i*.413)%1,dx=x+sin(i*39.22)*45;
        poly(c+'97',dx-3,y-p*103,dx+4,y-p*103,dx+8*cos(i+t*12),y-p*133-17)
      }
    }
    if(f.clones&&f.hp)for(const sign of [-1,1]){
      ctx.save();ctx.globalAlpha=.54;ctx.translate(sign*85,-9+sin(t*9)*5);drawFighter(ctx,f,t+sign*.1,true);ctx.restore()
    }
    if(f.boss){ctx.save();ctx.translate(x,y);ctx.scale(1.27,1.27);ctx.translate(-x,-y)}
    drawFighter(ctx,f,t,false,injury);
    if(f.boss){ctx.restore();if(f.armor){round(x,y-65,78,"#ffc132",3)}}
    if(f.frozen){
      poly('#9afcff80',x-45,y,x-38,y-98,x,y-136,x+32,y-95,x+47,y);
      poly('#d5ffffb5',x-38,y-98,x,y-136,x-9,y-76,x+32,y-95,x+47,y,x+20,y-82)
    }
    if(f.action?.pose==='charge'){
      const r=10+f.progress*33,xx=x+f.dir*42;
      sigil(xx,y-52,r*1.53,t*6,c);glow(xx,y-52,r*3,c);round(xx,y-52,r,c);round(xx,y-52,r*.63,'#fff');
    }
    if(f.block){
      round(x,y-53,56,c+'30');round(x,y-53,56,f.parry?'#fff':c,3);
      box(x-28,y+4,56,5,'#070811');box(x-28,y+4,56*(1-f.guard),5,'#fff')
    }
    ctx.restore()
  }
  function frontEffects(game,t){
    for(const e of game.fx){
      if(e.type==='spectacle'&&!prefs.low)Spectacle.ultimate(ctx,e,t,true,detail);
      else if(!behind.has(e.type))effect(e,t);
    }
  }
  function markers(game){
    const used=[];
    for(const f of game.units)if(f.hp){
      const text=f.seat.display,c=f.seat.tint;
      ctx.font='700 15px Barlow';
      const w=Math.min(140,Math.ceil(ctx.measureText(text).width)+19);
      const x=clamp(f.x,game.cameraX-634/game.zoom+w/2,game.cameraX+634/game.zoom-w/2);
      let y=f.y-(f.boss?184:152);
      while(used.some(o=>Math.abs(o.y-y)<25&&Math.abs(o.x-x)<(o.w+w)/2))y-=28;
      used.push({x,y,w});
      if(y<game.cameraY-244/game.zoom)continue;
      box(x-w/2,y,w,21,'#090b13ec',4);
      label(text,x+2,y+10,15,c,'center',0,'Barlow',w-8);
      poly(c,x-7,y+23,x+7,y+23,x,y+30)
    }
  }
  function portrait(h,x,y,w,height,flip){
    const img=heroImage(h.index);if(!img.naturalWidth)return;
    ctx.save();ctx.translate(x,y);
    if(flip){ctx.translate(w,0);ctx.scale(-1,1)}
    const scale=Math.max(w/img.width,height/img.height),sw=w/scale,sh=height/scale;
    const id=h.index*2+(w>70?1:0);
    let tile=portraits.get(id);
    if(!tile){
      tile=document.createElement('canvas');tile.width=w*2;tile.height=height*2;
      tile.getContext('2d').drawImage(img,(img.width-sw)/2,(img.height-sh)/2,sw,sh,0,0,w*2,height*2);
      portraits.set(id,tile)
    }
    ctx.drawImage(tile,0,0,w,height);
    ctx.restore()
  }
  function meter(f,x,w,mirror,game){
    const right=mirror?-1:1,c=f.seat.tint,small=w<350,s=small?54:68;
    ctx.save();
    if(!f.hp)ctx.globalAlpha=.5;
    ctx.translate(x,17);
    ctx.save();ctx.scale(right,1);
    box(0,0,w,s+2,'#0a0b13ed',-11);
    box(0,0,s+4,s+2,c,-11);
    ctx.beginPath();ctx.moveTo(-9,2);ctx.lineTo(s-10,2);ctx.lineTo(s+2,s);ctx.lineTo(2,s);ctx.closePath();ctx.clip();
    ctx.scale(right,1);
    portrait(f.hero,mirror?-s-4:-9,-1,s+14,s+3,f.hero.flip!==Number(mirror));
    ctx.restore();
    const left=mirror?'right':'left';
    const a=s+8,b=w-a-14,h=small?25:31;
    label((game.options.online?f.seat.profile:f.hero.name).toUpperCase(),a*right,h*.5,small?20:26,'#fff',left,0,'Drive',b*(small?.62:.44));
    label(game.options.online&&game.options.localSeat===f.i?'DU':f.seat.tag,(w-21)*right,h*.5,small?17:21,c,mirror?'left':'right');
    ctx.save();ctx.scale(right,1);
    box(a,h,b,small?13:17,'#342735',-3);
    box(a,h,b*f.red/f.maxHP,small?13:17,'#fff5df',-3);
    box(a,h,b*f.hp/f.maxHP,small?13:17,c,-3);
    box(a-1,h,b*f.hp/f.maxHP,3,'#fff6',-2);
    for(let i=1;i<10;i++)box(a+b*i/10,h,2,small?13:17,'#080a1236',-3);
    box(a+3,s-14,b,8,'#38394b',-2);
    box(a+3,s-14,b*f.energy/100,8,f.energy>=100?'#ffdf25':f.color,-2);
    for(let i=0;i<game.goal;i++)if(game.goal>1)box(w-25-i*15,s+6,10,8,game.wins[f.team]>i?'#ffdf25':'#0d101c',-3);
    ctx.restore();
    label(f.hp,right*(w-21),h+(small?6:8),small?12:14,'#fff',mirror?'left':'right',3,'Barlow');
    if(f.escape>0){
      const p=1-f.escape/9;
      box(right*(w-92)-(mirror?66:0),s+17,66,5,'#0e0f19');
      box(right*(w-92)-(mirror?66:0),s+17,66*p,5,c);
    }
    if(f.energy>=100){
      const link=game.links[f.team];
      label(link&&link.ally.i!==f.i?'TEAM-FINALE!':'ULT BEREIT',(a+4)*right,s+13,17,'#ffe335',left,4);
    }
    if(f.chain&&f.combo>=2){
      const level=f.combo>=15?4:f.combo>=10?3:f.combo>=7?2:f.combo>=4?1:0;
      const grade=['','A','S','SS','SSS'][level];
      const color=['#fff','#ffe024','#ffb52c','#ff7452','#fc5dfc'][level];
      const pop=1+Math.max(0,f.chain-.68)*1.12;
      ctx.save();ctx.translate(right*7,s+54);ctx.rotate(-.046*right);
      if(grade){
        const w=135+grade.length*25;
        poly('#070914cb',-6*right,-18,w*right,-24,(w-28)*right,-3,(w+6)*right,10,4*right,21);
        box(mirror?-w+13:0,20,(w-13)*f.chain/.83,3,color,4);
        label(grade,119*right,0,37*pop,color,left,5,'Racing',grade.length*26);
      }
      label(f.combo+' HITS',0,0,40*pop,'#ffe22e',left,5,'Drive',110);
      ctx.restore()
    }
    ctx.restore()
  }
  function hud(game){
    const n=game.units.length;
    const grad=ctx.createLinearGradient(0,0,0,151);grad.addColorStop(0,'#050511bf');grad.addColorStop(1,'#06091100');box(0,0,1280,151,grad);
    const positions=n===2?[[40,509,0],[1240,509,1]]:n===3?[[36,258,0],[310,258,0],[1243,430,1]]:[[36,258,0],[310,258,0],[970,258,1],[1244,258,1]];
    game.units.forEach((f,i)=>meter(f,...positions[i],game));
    poly('#080a11f5',583,0,697,0,680,69,600,69);
    box(602,68,76,3,'#ffe136');
    label(game.practice||!isFinite(game.time)?'∞':Math.max(0,Math.ceil(game.time)),640,32,47,game.time<11?'#ff5149':'#fff');
    label(game.practice?'TRAINING':game.arcade?'ARCADE '+(game.options.arc+1)+'/5':'RUNDE '+game.round,640,86,18,'white','center',4);
    if(game.practice){
      const f=game.units[0],last=game.lastTechnique;
      const moves=allMoves(f.hero),next=moves.findIndex((_,i)=>!game.attempts.has(i));
      const recent=last&&game.t-last.t<1.65;
      const text=recent?moves[last.index].name:next<0?'Alle Techniken':moves[next].name;
      box(493,108,285,40,'#080a11d9',8);
      label(text.toUpperCase(),513,127,22,'#fff','left',0,'Drive',179);
      label(game.attempts.size+' / '+moves.length,751,127,22,'#ffe239','right');
      for(let i=0;i<moves.length;i++)box(497+i*31,144,27,3,game.attempts.has(i)?f.color:'#51515d',2);
      if(!recent){
        const command=moveCommands(game.options.touch?touchKeys:f.seat.keys)[next];
        const hint=next<0?'Geschafft!':next===8&&game.options.dummy?'Parade  '+command:next>=7&&f.cd.nova?'Bereit in '+Math.ceil(f.cd.nova)+' s':'Probiere  '+command;
        label(hint,640,165,20,'#fff','center',5,'Barlow',282)
      }
    }
    const humans=game.options.online?[game.units[game.options.localSeat]]:game.units.filter(f=>f.device>=0);
    const bottom=ctx.createLinearGradient(0,640,0,720);bottom.addColorStop(0,'#07081200');bottom.addColorStop(1,'#070812ed');box(0,640,1280,80,bottom);
    if(!game.options.touch){
      if(humans.length===1){
        const f=humans[0],keys=f.seat.keys;
        const specials=!f.ground?Techniques.list(f.hero).slice(2):f.inputs.down?Techniques.list(f.hero):f.hero.moves;
        const tips=[[4,'Dash','dash'],[5,'Kombo'],[6,game.options.chaos&&f.ground&&f.inputs.down&&!f.cd.dash?'Titanenfaust':'Schwer'],[10,'Block'],[7,specials[0].name,'skill'],[8,specials[1].name,'range'],[-1,f.block?'Konter':'Nova','nova'],[9,'Ultimate','ult']];
        let pos=40;
        for(const [k,name,cd] of tips){
          const w=cd==='skill'||cd==='range'?213:cd==='ult'?142:cd==='nova'?150:118;
          const key=k===-1?(f.block?keys[10]:keys[7])+'+'+keys[f.block?7:8]:keys[k];
          const keyw=key.length>2?k===-1?70:54:33;
          const value=f.cd[cd]||0;
          const ready=cd==='ult'&&f.energy>=100||cd==='nova'&&!f.cd.nova;
          box(pos,669,keyw,31,ready?'#ffe331':'#eaeaf2',5);
          label(key,pos+keyw/2+2,684,18,'#090a11','center',0,'Drive',keyw-5);
          label(name,pos+keyw+12,684,17,value?'#adb1c2':'#fff','left',2,'Barlow',w-keyw-19);
          if(cd)box(pos+keyw+10,700,(w-keyw-25)*(cd==='ult'?f.energy/100:1-value/cooldowns[cd]),3,ready?'#ffe331':f.color);
          pos+=w
        }
      }else{
        humans.forEach((f,i)=>{
          const width=1200/humans.length,x=48+i*width;
          label(f.seat.tag,x,685,22,f.seat.tint,'left',4);
          ['skill','range','nova','ult'].forEach((key,k)=>{
            const xx=x+45+60*k;
            const keys=f.seat.keys;
            const hint=k===2?(f.block?keys[10]:keys[7])+'+'+keys[f.block?7:8]:keys[k===3?9:k+7];
            label(hint,xx+24,680,18,'#fff','center',3,'Drive',54);
            box(xx,695,48,5,'#343848');box(xx,695,48*(k===3?f.energy/100:1-f.cd[key]/cooldowns[key]),5,k===3?'#ffdf25':k===2?'#fff':f.color)
          })
        });
      }
    }
  }
  function impactLines(strength,t,c='#fff'){
    ctx.save();ctx.translate(640,365);
    for(let i=0;i<[115,62,35,19][detail];i++){
      ctx.rotate(2.394);
      const r=261+sin(61*i+Math.floor(t*19))*149;
      ctx.globalAlpha=strength*(.28+.18*cos(i));
      poly(i%4?c:'#080912',r,0,800,-3-i%9,800,6+i%7)
    }
    ctx.restore()
  }
  function cutin({f,move,life,ally}){
    const p=1-life/.86,q=Math.min(1,p*9,(1-p)*5);
    const c=f.color;
    ctx.save();ctx.globalAlpha=q;
    ctx.translate((1-q)*730,0);
    ctx.transform(1,-.072,0,1,0,76);
    box(0,83,1280,151,'#070916');
    box(0,80,1280,3,c);box(0,232,1280,5,c);
    ctx.save();ctx.beginPath();ctx.rect(0,83,1280,149);ctx.clip();
    const image=heroImage(f.hero.index);
    ctx.translate(p*98-53,0);
    if(image.naturalWidth)ctx.drawImage(image,0,image.height*.38,image.width,image.height*.28,ally?188-816*eyeX[f.hero.index]/100:0,79,816,159);
    if(ally){
      ctx.save();ctx.beginPath();ctx.moveTo(386,80);ctx.lineTo(781,80);ctx.lineTo(742,237);ctx.lineTo(320,237);ctx.clip();
      const mate=heroImage(ally.hero.index);
      if(mate.naturalWidth)ctx.drawImage(mate,0,mate.height*.35,mate.width,mate.height*.33,476-540*eyeX[ally.hero.index]/100,80,540,155);
      box(319,80,9,156,ally.color,66);ctx.restore()
    }
    const grad=ctx.createLinearGradient(ally?563:455,0,819,0);grad.addColorStop(0,'#06081200');grad.addColorStop(1,'#060812');
    box(455,80,500,160,grad);
    for(let i=0;i<24;i++){
      const x=(81*i+1600*p)%1400-128,y=i*113%155;
      box(x,80+y,32+i*3,2,c+'88',32)
    }
    ctx.restore();
    label(ally?(ally.hero.name+' + '+f.hero.name).toUpperCase():f.hero.name.toUpperCase()+'   /   ULTIMATE',1215-p*90,126,24,c,'right',4);
    label(ally?'TEAM-FINALE':move.name.toUpperCase(),1215-p*90,182,68,'#fff','right',6,'Drive',624);
    ctx.restore()
  }
  function demo(game,target){
    const main=ctx;detail=0;
    ctx=target.getContext('2d');
    try{
      const [a,b]=game.units;
      const focusX=clamp((a.x+b.x)/2,350,930);
      const zoom=clamp(620/(Math.abs(a.x-b.x)+222),.61,1.26);
      ctx.setTransform(zoom,0,0,zoom,clamp(360-focusX*zoom,720-1280*zoom,0),405-696*zoom);
      Stage.draw(ctx,game.stage,stageImage(game.stage),[],game.t,true);
      box(0,0,1280,720,'#06071632');
      for(const e of game.fx)if(behind.has(e.type))effect(e,game.t);
      for(const f of game.units)fighter(f,game.t);
      for(const s of game.shots)shot(s,game.t);
      frontEffects(game,game.t)
    }finally{ctx=main}
  }
  function draw(game){
    const largeParty=game.units.length>2;
    detail=FramePacer.detail(game);
    const scale=prefs.full?clamp(canvas.clientWidth*(devicePixelRatio||1)/1280,1,largeParty?1.18:1.5):FramePacer.scale;
    if(canvas.width!==Math.round(1280*scale)){canvas.width=Math.round(1280*scale);canvas.height=Math.round(720*scale)}
    ctx.setTransform(canvas.width/1280,0,0,canvas.height/720,0,0);
    const t=game.t;
    const shake=prefs.shake?game.shake:0;
    ctx.save();
    ctx.translate(640+sin(t*277)*shake,360+cos(t*191)*shake*.65);
    // Zoom bleibt innerhalb der Arena. Die Wiederholung benutzt dieselbe Effektzeit.
    const strike=prefs.shake&&!prefs.low&&game.fx.find(e=>e.type==='recoil'&&e.ko);
    const punch=strike?Math.sin(Math.PI*(strike.life/strike.duration)**2)*.23:0;
    const zoom=game.zoom+shake*.0018+punch;
    const focusX=strike?clamp(game.cameraX+(strike.x-game.cameraX)*punch*2,640/zoom,1280-640/zoom):game.cameraX;
    const focusY=strike?clamp(game.cameraY+(strike.y-game.cameraY)*punch*2,360/zoom,720-360/zoom):game.cameraY;
    ctx.scale(zoom,zoom);
    ctx.translate(-focusX,-focusY);
    Stage.draw(ctx,game.stage,stageImage(game.stage),game.platforms,t,prefs.low||detail>=2);
    if(game.dark){ctx.globalAlpha=game.dark*.71;box(0,0,1280,720,'#08071b');ctx.globalAlpha=1}
    if(game.options.blood&&game.ink)InkFX.draw(ctx,game,false,detail);
    for(const e of game.fx)if(behind.has(e.type))effect(e,t);
    if(!prefs.low)for(const e of game.ghosts){
      if(detail>=2&&e.life<(detail===3?.10:.06))continue;
      ctx.globalAlpha=e.life*2.25;drawFighter(ctx,e.f,t-e.life,true);ctx.globalAlpha=1;
    }
    const breaks=game.options.blood&&game.options.fractures!==false?game.fractures:null;
    for(const f of game.units)fighter(f,t,breaks?.length?breaks.find(e=>e.i===f.i):null);
    for(const s of game.shots)shot(s,t);
    if(game.options.blood&&game.ink)InkFX.draw(ctx,game,true,detail);
    frontEffects(game,t);
    markers(game);
    ctx.restore();
    if(!prefs.low){
      if(game.dark>.12||game.light>.07)impactLines(Math.max(game.light*3,game.dark),t,game.callout?.f.color);
      if(game.light){ctx.globalAlpha=game.light;box(0,0,1280,720,'#fff');ctx.globalAlpha=1}
    }
    if(breaks?.length&&!game.callout){
      const e=breaks.find(b=>b.focus);
      if(e)FractureFX.closeup(ctx,e,detail)
    }
    hud(game);
    if(game.callout)cutin(game.callout);
    if(game.phase==='intro'||game.phase==='end'||!game.practice&&game.elapsed<.41){
      const intro=game.phase==='intro',end=game.phase==='end';
      // Erst den letzten Treffer zeigen. Das K.-o.-Banner folgt nach dem Comic-Effekt.
      if(end&&game.time>0&&game.fx.some(e=>e.type==='comic'&&e.finisher))return;
      if(intro&&prefs.music&&!prefs.mute){
        const title=AudioFX.songName(game.stage);
        ctx.save();
        ctx.globalAlpha=clamp(Math.min(2.4-game.count,game.count)*5,0,1);
        box(510,438,260,36,'#080a13e8',10);
        for(let i=0;i<6;i++){
          const height=5+13*(.5+.5*sin(15*t+2*i));
          box(543+5*i,456-height/2,3,height,'#ffe335',1)
        }
        label(title.toUpperCase(),661,456,23,'#fff','center',0,'Drive',150);
        ctx.restore()
      }
      const msg=intro?Math.ceil(game.count/.8):end?game.time<=0?'ZEIT!':'K.O.!':'FIGHT!';
      const bannerTime=game.time>0&&prefs.chaos?1.74-.79:1.74;
      const h=intro?1-game.count%.8/.8:end?Math.max(0,1-game.count/bannerTime):game.elapsed/.41;
      ctx.save();ctx.translate(640,330);ctx.rotate(-.065);
      const z=1+Math.max(0,.25-h)*1.38;ctx.scale(z,z);
      poly('#090a10ef',-224,-38,244,-64,142,2,215,45,-225,58,-130,25);
      label(msg,0,-5,intro?146:108,'#ffe12a','center',10);
      ctx.restore();
    }
  }
  return {draw,demo}
})();
