// Der Saum sitzt auf der äußeren Einfassung. Er braucht keine Kollisionsfelder.
const T=THREE, pi=Math.PI;
const holz=0x80402e, messing=0xf4a638, creme=0xffeed2, blau=0x285777, tief=0x192239,
  rose=0xfb718e, minze=0x65eee3, blatt=0x187352, hell=0x8bc955, eis=0xbcefff;
const farben=[0xff8057,0xff8fd3,0xffbb33,0xe85839,0xffbe62,0xfd546f,0xff9e37,0x98faff,
  0x68e8ef,0xfabb49,0xff9edb,0xbd9aff,0xffae36];

// Ein gemeinsames Netz pro Seite. Alle Vertices werden nur beim Kartenwechsel berechnet.
function werkbank(){
  const p=[],c=[],ind=[],punkt=new T.Vector3(),farbe=new T.Color(),m=new T.Matrix4();
  const formen=[new T.BoxGeometry(),new T.IcosahedronGeometry(.5,0),new T.ConeGeometry(.5,1,7),new T.CylinderGeometry(.5,.5,1,8)];
  function teil(id,col,x,y,z,w,h=w,d=w,rz=0,ry=0,rx=0){
    const geo=formen[id],pos=geo.attributes.position,start=p.length/3;
    m.makeRotationFromEuler(new T.Euler(rx,ry,rz,"YXZ")).scale(punkt.set(w,h,d)).setPosition(x,y,z);
    farbe.set(col);
    for(let i=0;i<pos.count;i++){
      punkt.fromBufferAttribute(pos,i).applyMatrix4(m);
      p.push(punkt.x,punkt.y,punkt.z);c.push(farbe.r,farbe.g,farbe.b);
    }
    if(geo.index)for(const i of geo.index.array)ind.push(i+start);
    else for(let i=0;i<pos.count;i++)ind.push(i+start);
  }
  function fertig(){
    const geo=new T.BufferGeometry();
    geo.setAttribute("position",new T.Float32BufferAttribute(p,3));
    geo.setAttribute("color",new T.Float32BufferAttribute(c,3));
    geo.setIndex(ind);geo.computeVertexNormals();
    formen.forEach(o=>o.dispose());
    return new T.Mesh(geo,new T.MeshLambertMaterial({vertexColors:true}));
  }
  return {b:teil.bind(null,0),o:teil.bind(null,1),k:teil.bind(null,2),u:teil.bind(null,3),fertig};
}

function seitenteil(n,a,seite){
  const {b,o,k,u,fertig}=werkbank(),z=-a+.13,akzent=farben[n];
  const lichter=[];
  function lampe(x,y,t,c=akzent,r=.19){
    o(0xfff4c3,x,y,t,r,r*1.24,r);
    lichter.push([x,y,t+.12,c]);
  }
  function laub(x,y,t,r,farbe,blumen){
    for(let j=0;j<7;j++){
      const w=j*2.4,h=(j%3)*r*.14;
      const xx=x+Math.cos(w)*r*.32,zz=t+Math.sin(w)*r*.29;
      o(j%3?farbe:hell,xx,y+h,zz,r*.73,r*.61,r*.69);
      if(blumen && j%2===0)o(j%4?creme:blumen,xx,y+h+r*.25,zz+.12,r*.26);
    }
  }
  function tanne(x,t,h,schnee){
    u(holz,x,.24*h,t,.14*h,.49*h,.14*h);
    for(let j=0;j<3;j++){
      const w=h*(.63-.11*j),y=h*(.45+.2*j);
      k([0x124957,0x166751,0x3d9876][j],x,y,t,w,h*.54,w);
      if(schnee)k(0xd5faff,x,y+h*.056,t,w*.93,h*.47,w*.93);
    }
  }
  for(const d of [-1,1]){
    const x=d*(3.39+.18*((seite+(d>0?1:0))%3));
    const h=3.8+((seite*3+d+2)%4)*.34;
    const t=z-.36;
    switch(n){
      case 0: // Fächerpalmen mit Kokosnüssen und Hibiskus
        u(holz,x,h/2,t,.25,h,.25,d*.044);
        for(let j=1;j<8;j++)u(0xa96741,x-d*.044*(h*j/8-h/2),h*j/8,t,.27,.085,.27);
        for(let j=0;j<9;j++){
          const w=j*2.4,xx=x+Math.cos(w)*.86,zz=t-Math.sin(w)*.86;
          o([0x118362,0x52c16a,0x229e56][j%3],xx,h+.11*(j%3),zz,2.67,.33,.82,(j%3-1)*.29,w);
        }
        for(let j=0;j<3;j++)o(0x87552b,x+.22*(j-1),h-.18+.08*(j%2),t+.16,.41);
        laub(x,1.07,t,.94,blatt,rose);break;
      case 1: // Kirschblüte über dem Boulevard
      case 3:
      case 6:
      case 11:{
        const krone=n===1?0xfb8caa:n===3?0x57ad58:n===6?0xe27936:0x8562bb;
        if(n===6)tanne(x+d*1.67,t-.8,h*1.42,false);
        u(n===11?0x413150:holz,x,h*.43,t,.35,h*.86,.35);
        for(const s of [-1,1]){
          b(holz,x+s*.46,h*.68,t,.195,1.72,.22,-s*.64);
          laub(x+s*.93,h*.82,t,1.27,krone,n===3?0xff611b:n===11?minze:creme);
        }
        laub(x,h,t,1.52,krone,n===1?creme:akzent);
        laub(x,.86,t,.88,blatt,akzent);
        if(n===11)for(let j=0;j<3;j++)k(j%2?minze:akzent,x+.36*(j-1),1.64,t+.21,.37,1.6-j*.19,.4,(1-j)*.27);
        break;
      }
      case 2: // Gestreifte Windsäcke und Positionslichter
        u(blau,x,h/2,t,.115,h,.115);
        for(let j=0;j<6;j++)u(j%2?creme:0xed4e2b,x+d*(.16+.305*j),h-.38-j*.073,t,.66-.073*j,.33,.66-.073*j,pi/2-d*.23);
        lampe(x,h+.1,t,0xff3c27,.26);
        for(let j=0;j<5;j++){b(tief,x+d*j*.59,.57,t,.17,1.12,.17);lampe(x+d*j*.59,1.18,t,minze,.21)}
        break;
      case 4: // Laternen aus Messing und beleuchtete Pflanztröge
        b(tief,x,1.46,t,.19,2.92,.19);
        u(messing,x,2.84,t,.51,.14,.51);
        b(0xffce78,x,3.27,t,.39,.79,.38);
        for(const s of [-1,1])b(tief,x+s*.187,3.27,t+.189,.035,.81,.039);
        k(messing,x,3.855,t,.8,.44,.8);lampe(x,3.29,t+.22,0xffb249,.16);
        b(0x633040,x,1.12,t,1.74,.73,.6);
        b(messing,x,1.49,t,1.8,.083,.64);laub(x,1.71,t,1.02,blatt,rose);break;
      case 5: // Ketten aus Jahrmarktwimpeln und Luftballons
      case 10:
        for(let j=0;j<10;j++)u(j%2?creme:akzent,x,.2+j*.4,t,.23,.4,.23);
        for(let j=0;j<5;j++){
          const xx=x+(j-2)*.38,y=4.45+.42*(j%2)+.16*Math.cos(j);
          if(n===5)b(creme,(x+xx)/2,(y+3)/2,t,.024,Math.hypot(xx-x,y-3),.025,-Math.atan2(xx-x,y-3));
          o([rose,minze,messing,0xc590ff,0xff6048][j],xx,y,t,.91,1.08,.91);
          o(creme,xx-.12,y+.23,t+.31,.154,.204,.117);
        }
        if(n===10)for(let j=0;j<5;j++)o(j%2?creme:rose,x+(j-2)*.41,1.05,t,.76,.88,.76);
        break;
      case 7:
        tanne(x,t-.59,h,true);tanne(x+1.37*d,t-1,h*.72,true);
        for(let j=-2;j<=2;j++)o(j%2?eis:0xeefaff,x+j*.43,.74,t,.88,1.18+.4*Math.cos(j),.72);
        break;
      case 8: // Sendemasten vor der Kraterkante
        for(let j=-1;j<=1;j++)o(j?0x984945:0xc06a45,x+j*.83,1.06,t-.9,1.64,h*(j?.7:1),1.67);
        u(tief,x,h/2,t,.17,h,.17);
        for(let j=0;j<3;j++)b(j===1?minze:blau,x,h-.8+j*.22,t,1.36-j*.23,.107,.15);
        lampe(x,h+.08,t,minze,.26);break;
      case 9: // Schiffsmaste mit geblähten Segeln
        u(holz,x,h*.59,t,.2,h*1.18,.2);
        for(let j=0;j<2;j++){
          const y=1.44+j*1.61;
          b(holz,x+d*.82,y+1.54,t,2.43,.092,.12);
          for(let i=0;i<6;i++)b(j?creme:0xc23b3f,x+d*.89,y+.14+i*.25,t+.18*Math.sin(i*.63),1.95-.11*j,.26,.074);
          b(j?0xcb403d:creme,x+d*.89,y+.76,t+.245,.19,1.38,.07);
        }
        break;
      case 12: // Hafenfeuer und orangefarbene Rettungsbaken
        for(let j=0;j<6;j++)u(j%2?creme:0xed4b28,x,.3+j*.59,t,.84-.069*j,.596,.84-.069*j);
        u(tief,x,3.58,t,.94,.19,.94);
        u(0xffcc58,x,3.99,t,.54,.68,.54);
        k(blau,x,4.53,t,1,.45,1);lampe(x,4,t+.27,0xffcc55,.25);break;
    }
    if([0,1,3,4,5,6,9,10,11].includes(n)){
      const y=n===4?3.87:3.25;
      for(let i=0;i<13;i++){
        const xx=d*(2+i*.45),yy=y-.68*Math.sin(i*pi/12);
        if(i<12)b(tief,xx+d*.225,(yy+y-.68*Math.sin((i+1)*pi/12))/2,z,.49,.035,.038,
          Math.atan2(-.68*(Math.sin((i+1)*pi/12)-Math.sin(i*pi/12)),.45)*d);
        if(i%2){
          b(holz,xx,yy-.128,z,.034,.26,.034);
          if(n===5||n===3||n===9)k(i%4===1?akzent:creme,xx,yy-.41,z,.414,.55,.07,pi);
          else lampe(xx,yy-.26,z,i%4===1?akzent:0xffda92,.179);
        }
      }
    }
  }
  return {netz:fertig(),lichter};
}

// Lichtschein und treibende Blätter in einem Durchgang. Die Tiefe bleibt erhalten.
// Kleine Gruppen an Baumstämmen, Felsen und Marktständen.
function sockel(n,plan){
  const {k,b,o,u,fertig}=werkbank();
  for(const {x,z,typ} of plan){
    if(typ===-32||typ===-33){
      const d=Math.sign(x),t=z+.39;
      if([2,8,12].includes(n)){
        for(const i of [-1,1])b(i===1?minze:messing,x+.28*i,.083,t+.019,.18,.042,.039);
      }else if([5,9].includes(n)){
        for(let j=0;j<5;j++)o(0xff8748,x+d*.396+.097*Math.cos(j*1.257),.047,t+.094*Math.sin(j*1.257),.194,.09,.081,0,-j*1.257);
      }
    }
    if(typ===-17||typ===-18||typ===-1||typ===-19)continue;
    if([0,1,3,6,11].includes(n)){
      if(![-32,-33,-24,-26,-27,-28,2,14,105].includes(typ))continue;
      const d=Math.sign(x)||1,xx=x+d*.392,t=z+.338;
      for(let j=-2;j<=2;j++){
        o(j%2?0x299352:0x79bb48,xx+j*.082,.143,t+.05*Math.cos(j),.126,.41,.167,-j*.48);
      }
      for(let j=-1;j<=1;j++){
        const y=.28+.073*Math.cos(j*2);
        o(j?rose:creme,xx+.151*j,y,t+.061,.159,.13,.14);
        o(messing,xx+.151*j,y+.048,t+.101,.068);
      }
    }
    if([7,8].includes(n)&&[-21,-23,-24,-32,-33].includes(typ)){
      const c=n===7?eis:0x944338;
      for(let j=0;j<3;j++)o(c,x+.24+j*.11,.088,z+.37-.072*j,.29,.26+.071*j,.234);
      if(n===7)for(const j of [-1,1])k(j<0?0x68c9f6:creme,x+.38+j*.088,.27,z+.33,.13,j<0?.6:.41,.15,-j*.4);
    }
    if(n===10&&[-20,-23,-25,-32,-33].includes(typ)){
      for(let j=0;j<3;j++)o([minze,rose,messing][j],x-.4+.153*j,.098,z+.39,.196);
    }
  }
  return fertig();
}

// Flugbahn außerhalb der Spielfläche. Die Silhouette bleibt auch auf kleinen Displays lesbar.
function flug(n,r,gruppe){
  const {b,o,u,k,fertig}=werkbank(),farbe=farben[n];
  const vogel=[0,7,9,12].includes(n),drache=n===11;
  const fluegel=[];
  if(vogel||drache){
    const haut=drache?0x6240aa:n===9?0xe34a31:creme;
    for(let j=0;j<(drache?1:3);j++){
      const x=j?-1.48*j:0,z=j===1?1.4:j===2?-1.4:0,y=j*.29;
      o(haut,x,y,z,1.14,.55,.49);
      o(haut,x+.42,y+.21,z,.52);
      o(messing,x+.74,y+.18,z,.35,.16,.22);
      for(const d of [-1,1]){
        o(tief,x+.51,y+.27,z+d*.207,.083);
        if(drache){
          k(messing,x+.29,y+.54,d*.144,.12,.58,.13,.43);
          b(minze,x+.38,y+.08,d*.204,.24,.068,.067);
        }
        const w=werkbank();
        const c=drache?0xb378f9:n===9?0x28bade:0xf5f8fe;
        w.o(c,.01,0,d*.48,.66,.15,1.16,0,d*.15);
        for(let i=0;i<4;i++)
          w.o(drache?i%2?minze:0x805be0:n===9?blau:0x415570,-.17-i*.133,-i*.038,d*(1.01+.135*i),.42,.104,.71,0,-d*.52);
        const fluegelteil=w.fertig();
        fluegelteil.position.set(x,y+.07,z);fluegelteil.userData.seite=d;fluegel.push(fluegelteil);
      }
    }
    if(drache)for(let i=0;i<10;i++){
      const x=-.38-i*.21,y=.14*Math.sin(i*.7)-.1;
      o(haut,x,y,0,.44,.43-.03*i,.44-.031*i);
      k(minze,x,y+.24-i*.012,0,.185,.24,.15,.42);
    }
  }else if(n===2||n===8){
    // Verkehrsflugzeug oder orbitaler Forschungsgleiter
    const mars=n===8;
    o(creme,0,0,0,5.6,1.02,1.04);
    o(blau,2.05,.13,0,1.04,.45,.71);
    for(const d of [-1,1]){
      b(mars?blau:eis,-.42,0,d*1.64,1.03,.12,3.12,0,-d*.4);
      b(farbe,-1.98,.22,d*.69,.62,.12,1.46,0,-d*.45);
      b(farbe,-1.02,.16,d*3.01,1,.4,.12);
      o(mars?minze:blau,.15,-.22,d*1.33,1.34,.52,.5);
      for(let j=-4;j<=4;j++)o(blau,j*.34,.14,d*(.503-.0048*j*j),.13,.15,.1);
    }
    b(farbe,-2.05,.6,0,.75,1.38,.14,.49);
    if(mars)for(const d of [-1,1])o(minze,-1.2,-.22,d*1.33,1.62,.22,.22);
  }else if(n===4||n===5){
    // Passagierluftschiff mit umlaufender Fensterreihe und Heckflossen
    o(creme,0,0,0,6.6,2.56,2.49);
    for(const d of [-1,1]){
      o(farbe,0,.07,d*.95,4.45,.78,.66);
      b(blau,-2.47,0,d*.83,1.31,.13,1.34,0,-d*.32);
      for(let j=-3;j<=3;j++)b(0xffdb83,j*.31,-1.26,d*.33,.214,.26,.05);
      b(farbe,-2.44,d*.85,0,1.12,1.43,.13,d*.42);
    }
    b(tief,0,-1.26,0,2.27,.62,.64);
    b(messing,0,-1.57,0,2.4,.11,.71);
  }else{
    // Stoffbahnen, Brenner und Weidenkorb
    const bunt=n===10?minze:n===3?blatt:n===6?0xa62521:0x9056cf;
    for(let j=0;j<12;j++){
      const a=j*pi/6;
      o(j%2?farbe:j%4?creme:bunt,.91*Math.cos(a),.5,.91*Math.sin(a),1.34,3.69,1.15,0,-a);
    }
    u(bunt,0,-1,0,1.43,.46,1.43);
    for(const d of [-1,1])for(const e of [-1,1])b(holz,d*.46,-1.78,e*.46,.046,1.34,.046);
    o(0xffd55f,0,-1.63,0,.29,.65,.29);
    b(holz,0,-2.47,0,1,.71,1);
    b(messing,0,-2.17,0,1.11,.15,1.11);
  }
  const modell=fertig();
  for(const w of fluegel)modell.add(w);
  gruppe.add(modell);
  const radius=r*1.43+2.8,tempo=n===2?.19:vogel?.118:drache?.086:.054;
  return (t,verdeckt)=>{
    const a=(t-5)*tempo+.21;
    const x=Math.sin(a),z=-Math.cos(a);
    modell.visible=!verdeckt[Math.abs(x)>Math.abs(z)?x<0?1:3:z<0?0:2];
    modell.position.set(radius*x,(vogel?8.6:10.4)+.61*Math.sin(t*.83),radius*z);
    modell.rotation.set(.09*Math.sin(t),-a,.073*Math.cos(t*.85),"YXZ");
    modell.scale.setScalar(drache?1.65:vogel?.83:1);
    for(const w of fluegel)w.rotation.x=w.userData.seite*(.59*Math.sin(t*(drache?3.6:6)+w.position.x)-.15);
  };
}

export function umfeld(szene,n,r,plan){
  const gruppe=new T.Group(),seiten=[],pos=[],rgb=[],art=[];
  const fliegen=flug(n,r,gruppe);
  function punkt(x,y,z,c,typ){
    pos.push(x,y,z);
    const f=new T.Color(c);rgb.push(f.r,f.g,f.b);art.push(typ);
  }
  for(let i=0;i<4;i++){
    const {netz,lichter}=seitenteil(n,r,i);
    netz.rotation.y=i*pi/2;
    gruppe.add(netz);seiten.push(netz);
    for(const [x,y,z,c] of lichter){
      const v=new T.Vector3(x,y,z).applyQuaternion(netz.quaternion);
      punkt(v.x,v.y,v.z,c,i);
    }
  }
  if(n!==4)gruppe.add(sockel(n,plan));
  let seed=n+523;
  function los(){seed=Math.imul(seed,16807)>>>0;return seed/4294967296}
  for(let j=0;j<r*(n===7?9:4);j++){
    const x=(los()*2-1)*(r-.4),z=(los()*2-1)*(r-.4);
    punkt(x,.24+los()*3.8,z,n===7?0xffffff:j%3?farben[n]:creme,4+los());
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.Float32BufferAttribute(pos,3));
  geo.setAttribute("tinte",new T.Float32BufferAttribute(rgb,3));
  geo.setAttribute("art",new T.Float32BufferAttribute(art,1));
  const weiss=n===7,fall=weiss||[0,1,3,6,10].includes(n);
  const material=new T.ShaderMaterial({
    transparent:true,depthWrite:false,
    uniforms:{zeit:{value:0},faktor:{value:1},sicht:{value:new T.Vector4()}},
    vertexShader:`
      attribute vec3 tinte;
      attribute float art;
      uniform float zeit,faktor;
      uniform vec4 sicht;
      varying vec3 ton;
      varying float schein,alpha,dreh;
      void main(){
        vec3 q=position;
        ton=tinte;
        schein=art<4.?1.:0.;
        float phase=art*271.+position.x;
        dreh=phase+zeit*.86;
        if(schein>.5){
          alpha=(art<.5?sicht.x:art<1.5?sicht.y:art<2.5?sicht.z:sicht.w)*.72;
        }else{
          float alter=fract(phase+zeit*${weiss?".113":".081"});
          q.y=(${fall?"1.-alter":"alter"})*3.9+.15;
          q.x+=.55*sin(dreh)+alter*.61;
          q.z+=.36*cos(dreh*.73);
          alpha=sin(alter*3.14159)*.83;
        }
        vec4 v=modelViewMatrix*vec4(q,1.);
        alpha*=smoothstep(1.7,4.4,-v.z)*(1.-smoothstep(16.,26.,-v.z));
        gl_Position=projectionMatrix*v;
        gl_PointSize=clamp(faktor*(schein>.5?1.48:${weiss?".083":".124"})/max(1.,-v.z),1.,140.);
      }`,
    fragmentShader:`
      varying vec3 ton;
      varying float schein,alpha,dreh;
      void main(){
        vec2 p=gl_PointCoord*2.-1.;
        if(schein>.5){
          gl_FragColor=vec4(ton,alpha*pow(max(0.,1.-length(p)),2.8));
        }else{
          float s=sin(dreh),c=cos(dreh);
          p=mat2(c,s,-s,c)*p;
          p.x*=${fall&&!weiss?"1.45+abs(s)":"1."};
          gl_FragColor=vec4(ton,alpha*(1.-smoothstep(.37,.96,length(p))));
        }
      }`
  });
  const luft=new T.Points(geo,material);
  luft.frustumCulled=false;
  gruppe.add(luft);szene.add(gruppe);
  return {
    zeichnen(verdeckt,winkel,t,hoehe,og){
      gruppe.visible=og===0||n===4&&og===1;
      gruppe.rotation.y=winkel;
      fliegen(t,verdeckt);
      for(let i=0;i<4;i++){
        seiten[i].visible=!verdeckt[i];
        material.uniforms.sicht.value.setComponent(i,verdeckt[i]?0:1);
      }
      material.uniforms.zeit.value=t;
      material.uniforms.faktor.value=hoehe;
    },
    entfernen(){
      szene.remove(gruppe);
      gruppe.traverse(o=>{if(o.geometry){o.geometry.dispose();o.material.dispose()}});
    }
  };
}

// Schatten, Streulicht und Spuren liegen direkt im Bodenbild.
export function tageslicht(g,n,a,teile,og){
  const natur=[0,1,3,6,11].includes(n);
  const kalt=[2,7,8,12].includes(n)||n===4&&og===2;
  const nacht=[4,7,8,11].includes(n);
  const licht=kalt?"#9deaff":n===11?"#c09aff":"#ffcb69";
  const schatten=nacht?"#100d38":"#242342";
  function oval(x,z,rx,rz,w,c){
    g.fillStyle=c;g.beginPath();g.ellipse(x,z,rx,rz,w,0,2*pi);g.fill();
  }
  function weich(x,z,r,c){
    const f=g.createRadialGradient(x,z,0,x,z,r);
    f.addColorStop(0,c);f.addColorStop(1,c.slice(0,7)+"00");
    g.fillStyle=f;g.fillRect(x-r,z-r,2*r,2*r);
  }
  let seed=47+n;
  const los=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  g.save();
  // Zaun- und Kronenschatten verlaufen schräg über mehrere Fliesen.
  const streif=g.createLinearGradient(-5,3,5,-3);
  for(const [x,c] of [[0,"#20214822"],[.23,"#25254c0b"],[.45,"#fff7c21e"],[.66,"#fff5cd02"],[1,"#18133a38"]])
    streif.addColorStop(x,c);
  g.fillStyle=streif;g.fillRect(-a-.5,-a-.5,a*2+1,a*2+1);
  for(let i=0;i<4;i++){
    g.rotate(pi/2);
    const rand=g.createLinearGradient(0,-a,0,-a+3.6);
    rand.addColorStop(0,schatten+"aa");rand.addColorStop(1,schatten+"00");
    g.fillStyle=rand;g.fillRect(-a,-a,a*2,3.6);
    for(const d of [-1,1]){
      weich(d*2,-a+1,2.34,licht+"74");
      if(natur)for(let j=0;j<23;j++){
        const x=d*(2.3+los()*2.7),z=-a+los()*3.1;
        oval(x,z,.66,.23,-.45,schatten+"1f");
      }
    }
  }
  // Kleinteile sitzen am Fuß der passenden Objekte, nicht auf der Laufspur.
  for(const {x,z,typ} of teile){
    if(typ===-1||typ===-19||typ===-2)continue;
    const wand=typ===-17||typ===-18;
    const h=wand?1.35:typ===-32||typ===-33?1:.66;
    const d=n===12?-1:1;
    if(!nacht||n===8){
      for(let i=1;i<=6;i++)oval(x+d*h*i*.105,z-d*h*i*.073,.48,.4,0,schatten+"0f");
    }
    if(wand)continue;
    if((typ===-32||typ===-33||typ===-31)||nacht && (x*11+z*7)%5===0)
      weich(x,z+.37,1.49,licht+(nacht?"68":"45"));
    if(natur && (x+z)%3!==0){
      const blume=n===1?"#ffe0eb":n===6?"#bd6019":n===11?"#b0f7ff":"#ffe677";
      for(let j=0;j<6;j++){
        const w=los()*pi*2,q=.4+los()*.4;
        oval(x+Math.sin(w)*q,z+Math.cos(w)*q,.092,.041,w,j%3?"#12504554":blume);
      }
    }
    if(n===7||n===8){
      for(let j=0;j<4;j++)
        oval(x+.52-los()*1.04,z+.2+los()*.41,.18+los()*.26,.11,los()*.4,n===7?"#efffffb8":"#9b402657");
    }
  }
  // Lichtkegel an Toren und unter den Marktständen.
  for(const d of [-1,1]){
    weich(d*2.74,-2.6,2.2,licht+(nacht?"44":"21"));
    if(n===4||n===8||n===2||n===12){
      for(let k=3;k<a;k+=3)for(let i=0;i<4;i++){
        g.rotate(pi/2);
        weich(1.27*d,-k,.46,licht+"8a");
        oval(1.27*d,-k,.044,.13,0,kalt?"#c0fdff":"#ffe3a6");
      }
    }
  }
  g.restore();
}
