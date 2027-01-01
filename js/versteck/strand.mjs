// Freie Wege und Aktionen verwenden dieselben Koordinaten auf allen Geräten.
export const stationen=[
  [-4,8.4,"Café","Hinsetzen"],[4,9.2,"Basketball","Werfen"],
  [-8,-7.5,"Trampolin","Springen"],[-9.1,4.5,"Strand","Sonnenbad"],
  [-2,5,"Dachterrasse","Aufs Dach"]
];
export const amOrt=p=>p?stationen.findIndex(([x,z])=>Math.hypot(p.x-x,p.z-z)<1.28):-1;
export function ferien(g,{box,rund,ball,kegel,ring},schild){
  const d=0x173956,holz=0xb9693f,rot=0xff654c,sand=0xffdc9d,mint=0x29c6b3,gold=0xffbf2d,w=0xfff2ce;
  const b=(...a)=>box(g,...a),r=(...a)=>rund(g,...a),o=(...a)=>ball(g,...a);
  function palme(x,z,h){
    for(let i=0;i<7;i++)r(i%2?holz:0x965336,x+.17*Math.sin(i*.5),h*(i+.5)/7,z,.27-i*.014,h/6,.27-i*.014);
    for(let i=0;i<9;i++){
      const a=i*2.4,u=Math.cos(a),v=Math.sin(a);
      const blatt=o([0x26a973,0x57cd70,0x198e73][i%3],x+.59*u,h+.13+(i%3)*.16,z+.59*v,1.57,.17,.43);
      blatt.rotation.order="YXZ";blatt.rotation.y=-a;blatt.rotation.z=(i%3-1)*.39;
    }
    for(const i of [-1,1])o(0x814135,x+.14*i,h-.1,z+.18,.26,.31,.26);
  }
  function schirm(x,z,c,h){
    r(holz,x,h+.7,z,.055,1.4,.055);
    kegel(g,c,x,h+1.43,z,1.92,.54,1.92);
    for(let j=0;j<10;j++)o(j%2?w:c,x+.82*Math.cos(j*.628),h+1.2,z+.82*Math.sin(j*.628),.53,.19,.53);
    o(gold,x,h+1.72,z,.13,.17,.13);
  }
  // Badestrand mit gestreiften Liegen, Muscheln und einem kleinen Segelboot.
  b(sand,-9.04,.019,2.6,2.78,.035,14.8);
  for(const z of [-3,0,3,6,9])palme(-8,z,z===3?2.86:2.25);
  for(const z of [-1.6,4.5,8]){
    schirm(-9.97,z-.6,z===8?mint:rot,0);
    for(let j=-2;j<=2;j++){
      b(j%2?w:mint,-9.1+j*.127,.071,z,.125,.05,1.38);
      b(j%2?w:mint,-9.1+j*.127,.23,z-.7,.125,.057,.63,0,.54);
    }
    for(let i=0;i<7;i++)o(i%2?0xff9d7e:w,-10.16+.23*i,.07,z+.87+.16*Math.sin(i*3),.096,.069,.13);
  }
  // Café am Ufer. Teller, Gebäck, Eisvitrine und Markise.
  for(let i=0;i<16;i++)b(i%2?0xd5945a:0xe2aa6b,-5.87+i*.25,.025,8.52,.241,.04,3.48);
  b(holz,-4,.45,7.22,3.13,.86,.64);b(w,-4,.91,7.22,3.28,.09,.75);
  for(const i of [-1,1])r(d,-4+i*1.49,1.16,7.22,.09,2.31,.09);
  for(let i=0;i<11;i++){
    b(i%2?rot:w,-5.55+i*.31,2.2,7.23,.315,.091,1.3,0,.2);
    o(i%2?rot:w,-5.55+i*.31,2.01,7.86,.32,.29,.16);
    b(i%2?mint:0x128985,-5.42+i*.285,.42,7.55,.274,.72,.045);
  }
  schild(g,"CAFÉ","#ff8b72",-4,2.47,7.7,1.83,.67);
  for(let i=0;i<6;i++){
    r(w,-5.1+i*.43,.98,7.33,.34,.04,.34);
    o([0x663329,gold,0xf698af][i%3],-5.1+i*.43,1.08,7.33,.29,.17,.24);
  }
  for(const x of [-5.24,-2.76]){
    r(d,x,.34,9,.09,.68,.09);r(w,x,.68,9,.97,.08,.97);
    r(mint,x,.81,9,.19,.22,.19);r(holz,x,.93,9,.144,.02,.144);
    for(const i of [-1,1]){r(rot,x,.28,9+i*.7,.52,.1,.52);r(d,x,.14,9+i*.7,.17,.28,.17)}
  }
  // Dachgarten mit Blick aufs Wasser.
  b(0x548c75,-4,2.62,5,2.86,.11,2.8);
  for(const i of [-1,1]){
    b(w,-4,2.92,5+1.34*i,2.88,.074,.08);
    for(let j=-2;j<=2;j++)b(d,-4+j*.65,2.79,5+i*1.34,.044,.34,.044);
  }
  schirm(-4.55,4.6,gold,2.7);
  b(holz,-3.51,2.86,5.4,1.14,.4,.54);b(w,-3.51,3.1,5.4,1.1,.11,.55);
  // Freiwurfzone mit Rückwand und Netz.
  b(0xd06b4c,4,.028,8.63,3.8,.046,3.62);
  b(0x257997,4,.056,7.96,1.91,.019,2.11);
  for(const i of [-1,1])b(w,4+i*.96,.07,7.96,.047,.015,2.13);
  for(let i=0;i<32;i++){
    const a=i*Math.PI/16;
    b(w,4+.94*Math.sin(a),.082,9+.94*Math.cos(a),.19,.019,.048).rotation.y=a;
  }
  b(d,4,1.18,6.88,.14,2.37,.15);b(w,4,2.22,7,1.55,1.04,.095);
  b(rot,4,2.21,7.06,.69,.51,.023);b(w,4,2.21,7.08,.58,.4,.02);
  ring(g,rot,4,1.99,7.46,.74,.74,.16,0,Math.PI/2);
  for(let i=0;i<9;i++)r(w,4+.28*Math.cos(i*.698),1.82,7.46+.28*Math.sin(i*.698),.027,.35,.027);
  // Federfeld.
  r(d,-8,.08,-7.5,2.15,.16,2.15);
  ring(g,mint,-8,.18,-7.5,2.09,2.09,.58,0,Math.PI/2);
  for(const i of [-1,1])b(gold,-8,.18,-7.5,i===1?.61:.13,.04,i===1?.13:.61);
  // Fensterläden, Blumenkästen, Arkaden, Leuchtstreifen und Wegmosaike.
  for(const x of [-4,4])for(const z of [-5,0,5]){
    const f=x<0?mint:rot;
    for(const i of [-1,1]){
      b(d,x+1.32*i,.81,z+1.48,.1,1.46,.14);
      b(holz,x+.86*i,.66,z+1.53,.73,.21,.24);
      for(let j=-1;j<=1;j++)o(j?gold:f,x+.86*i+j*.22,.81,z+1.54,.22,.24,.21);
      b(w,x+.86*i,1.08,z+1.502,.034,.58,.04);
    }
    b(d,x,.84,z+1.5,.69,1.16,.07);b(f,x,1,z+1.55,.53,.69,.04);
    o(gold,x+.21,.66,z+1.57,.08,.08,.08);
  }
  for(const i of [-1,1])for(let j=0;j<38;j++){
    b(j%4?0x905945:gold,i*1.43,.039,-9.4+j*.51,.1,.018,.42);
    b(j%4?w:mint,i*1.29,.04,-9.4+j*.51,.08,.021,.31);
  }
}

export function ausflug(s,p,m){
  if(!p?.dabei||s.phase!=="platz"||s.haus||s.mix||s.fest||s.lauf?.nr<7)return;
  if(m.ziel!==undefined){
    if(!Number.isInteger(m.ziel)||!stationen[m.ziel])return;
    [p.x,p.z]=stationen[m.ziel];
    p.pose=null;
    return;
  }
  const i=amOrt(p);
  if(i===-1||p.pose?.rest>0)return;
  if(p.pose){p.pose=null;return}
  if(i===1){
    if(!Number.isFinite(m.wurf)||Math.abs(m.wurf)>1)return;
    const treffer=Math.abs(m.wurf)<.22;
    p.pose={i,rest:1.6,treffer,fehler:treffer?0:m.wurf};
    p.korb=treffer?(p.korb||0)+1:0;
    p.best=Math.max(p.best||0,p.korb);
  }else p.pose={i,rest:i===2?2.4:0};
  p.w=i===1?Math.PI:0;
}
export function bewegen(s,dt){
  for(const p of s.spieler){
    if(!p.pose)continue;
    if(s.phase!=="platz"||s.mix||s.haus||s.lauf?.nr<7||amOrt(p)!==p.pose.i){p.pose=null;continue}
    if(p.pose.rest>0&&(p.pose.rest-=dt)<=0)p.pose=null;
  }
}
