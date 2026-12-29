// Zeichnungen für den Hafen entstehen vor Ort, ohne externe Bilder oder Server.
const T=THREE;
function zufall(seed) {
  return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
}
function tafel(w,h) {
  const c=document.createElement("canvas");
  c.width=w;
  c.height=h;
  return c.getContext("2d");
}
export const bezirke=[
  ["01","KRAN","#ffae38"],["02","FRACHT","#4cdbd6"],
  ["03","SILOS","#ff765e"],["04","TURM","#90bcff"],
];
export function bezirk(x,z) {
  return Math.abs(x)>Math.abs(z) ? x<0 ? 1 : 3 : z<0 ? 0 : 2;
}

export function beton(g,r,teile) {
  const random=zufall(331), w=g.canvas.width, k=w/(r*2+1);
  g.resetTransform();
  g.fillStyle="#757e86";
  g.fillRect(0,0,w,w);
  // Betonplatten, Entwässerung und geflickte Stellen
  g.setTransform(k,0,0,k,w/2,w/2);
  for(let x=-r-2;x<r+2;x+=3) for(let z=-r-2;z<r+2;z+=2) {
    g.fillStyle=random()<.5 ? "#cbbba219" : "#24395217";
    g.fillRect(x,z,3,2);
    g.strokeStyle="#20344268";
    g.lineWidth=.022;
    g.strokeRect(x,z,3,2);
    if(random()<.4) {
      g.fillStyle="#36404a29";
      g.fillRect(x+random(),z+random(),1.2,.37);
    }
    if(random()<.08) {
      g.fillStyle="#39434a";
      g.fillRect(x+.4,z+.15,.67,.34);
      g.fillStyle="#909b9f";
      for(let j=0;j<7;j++) g.fillRect(x+.44+j*.09,z+.17,.034,.3);
    }
  }
  // Die vier Arbeitsflächen werden einmalig in die Bodentextur gezeichnet.
  for(let i=0;i<4;i++){
    g.save();
    g.rotate(-i*Math.PI/2);
    g.beginPath();
    g.moveTo(-2.2,-2.2);g.lineTo(2.2,-2.2);
    g.lineTo(r,-r);g.lineTo(-r,-r);g.closePath();g.clip();
    if(i===0){
      // Eingelassene Schienen und Stahlschwellen am Kran.
      g.fillStyle="#62544855";g.fillRect(-r,-r,2*r,r);
      for(const j of [-1,1]){
        const x=j*1.9;
        g.fillStyle="#242538";g.fillRect(x-.15,-r,.3,r);
        for(let k=2;k<r;k+=.36){
          g.fillStyle="#ab7043";g.fillRect(x-.24,-k,.48,.115);
          g.fillStyle="#312f38";g.fillRect(x+.14,-k,.055,.07);
        }
        g.fillStyle="#434050";g.fillRect(x-.078,-r,.156,r);
        g.fillStyle="#ffe3ab";g.fillRect(x-.035,-r,.056,r);
      }
    }else if(i===1){
      // Gestaffelte Ladebuchten mit weißen Ecken und gelben Sperrflächen.
      g.fillStyle="#07576b80";g.fillRect(-r,-r,2*r,r);
      for(let x=-r;x<r;x+=3) for(let z=-r;z<-2;z+=3){
        g.fillStyle="#79e5d93b";g.fillRect(x,z,2.88,2.88);
        g.fillStyle="#e9fff5ba";
        g.fillRect(x,z,.48,.06);g.fillRect(x,z,.06,.48);
        g.fillRect(x+2.4,z+2.82,.48,.06);g.fillRect(x+2.82,z+2.4,.06,.48);
      }
    }else if(i===2){
      // Rostrote Tankfelder und Abflussgitter.
      g.fillStyle="#983e3080";g.fillRect(-r,-r,2*r,r);
      for(let z=-r+2;z<-2;z+=3){
        g.fillStyle="#392935";g.fillRect(-r,z-.17,2*r,.34);
        g.fillStyle="#b98a73";
        for(let x=-r;x<r;x+=.13)g.fillRect(x,z-.16,.052,.32);
      }
      g.strokeStyle="#ffe3a9";g.lineWidth=.046;
      for(const o of teile) if(o.typ===-12){
        g.beginPath();g.arc(-o.x,-o.z,.615,0,2*Math.PI);g.stroke();
      }
    }else{
      // Am Leuchtturm liegen verschraubte, salzgebleichte Holzbohlen.
      g.fillStyle="#392a30";g.fillRect(-r,-r,2*r,r);
      for(let z=-r;z<-2;z+=.34)for(let x=-r-random()*2;x<r;x+=3.8){
        g.fillStyle=["#b77853","#c38657","#d1996d","#ab7152"][Math.floor(random()*4)];
        g.fillRect(x,z,3.775,.316);
        for(let j=0;j<6;j++){
          g.fillStyle=j%2?"#fff1b82e":"#6d31252b";
          g.fillRect(x+random()*2,z+.27*random(),.42+random(),.023);
        }
        g.fillStyle="#523636";
        for(const d of [.035,3.67])g.fillRect(x+d,z+.11,.068,.068);
      }
    }
    g.restore();
  }
  // Windrose aus Messing und blauer Emaille am Treffpunkt.
  g.save();
  for(const [mass,farbe] of [[2.09,"#2c3846"],[2.03,"#f7c579"],[1.93,"#264f65"],[1.58,"#183444"]]){
    g.fillStyle=farbe;g.beginPath();g.arc(0,0,mass,0,2*Math.PI);g.fill();
  }
  for(let i=0;i<48;i++){
    g.fillStyle=i%3?"#74aaaa":"#ffe6ad";
    g.fillRect(-.023,-1.9,.046,i%3?.11:.24);
    g.rotate(Math.PI/24);
  }
  for(let i=0;i<8;i++){
    for(const j of [-1,1]){
      g.fillStyle=j<0?"#ffda91":i===0?"#ff6848":"#5bbaba";
      g.beginPath();g.moveTo(0,0);g.lineTo(.32*j,-.56);g.lineTo(0,i%2?-1.11:-1.67);g.fill();
    }
    g.rotate(Math.PI/4);
  }
  g.restore();
  for(let i=0;i<4;i++) {
    const [nr,name,c]=bezirke[i];
    g.save();
    g.rotate(-i*Math.PI/2);
    g.fillStyle=["#57433280","#0e384d7d","#39293f80","#5f3b3140"][i];
    g.fillRect(-1.48,-r,2.96,r-2.2);
    g.fillStyle=c;
    for(const x of [-1.48,1.4]) g.fillRect(x,-r,.08,r-2.2);
    g.fillStyle="#f9eacdce";
    for(let j=6;j<r;j+=2) g.fillRect(-.044,-j,.088,.77);
    g.fillStyle=c;
    g.fillRect(-1.44,-4.65,2.85,1.25);
    g.fillStyle="#293640";
    g.textAlign="center";
    g.font="900 72px sans-serif";
    g.save();
    g.translate(0,-3.58);
    g.scale(.015,.015);
    g.fillText(nr,0,0);
    g.restore();
    g.save();
    g.translate(0,-2.65);
    g.scale(.009,.009);
    g.fillStyle="#fff1cc";
    g.fillText(name,0,0,295);
    g.restore();
    for(let j=0;j<8;j++) {
      g.fillStyle="#ffc449d0";
      g.fillRect(2+j*.28,-2.2,.14,.43);
    }
    for(let j=0;j<r-2;j++) {
      g.fillStyle=j%2?"#ffbf45":"#30383e";
      g.fillRect(-r+1+j,-r+.5,1,.26);
    }
    // Abgeriebene Reifenbögen vor den Ladeplätzen.
    g.lineWidth=.11;
    g.strokeStyle="#211d2d3a";
    for(const b of [2.88,3,3.65,3.77]) {
      g.beginPath();
      g.arc(3,-3,b,1.44,3.57);
      g.stroke();
    }
    g.restore();
  }
  g.strokeStyle="#ffe0a0ae";
  g.lineWidth=.055;
  g.beginPath();
  g.arc(0,0,1.96,0,Math.PI*2);
  g.stroke();
  for(let i=0;i<2400;i++) {
    g.fillStyle=i%2?"#a2988655":"#322b2e40";
    g.fillRect(random()*2*r-r,random()*2*r-r,.02+random()*.15,.023);
  }
  // Kontakt am Boden auch bei abgeschalteten dynamischen Schatten.
  const weich=tafel(96,96);
  const rand=weich.createRadialGradient(48,48,16,48,48,48);
  rand.addColorStop(0,"#07132994");
  rand.addColorStop(1,"#07132900");
  weich.fillStyle=rand;
  weich.fillRect(0,0,96,96);
  for (const {x,z,typ} of teile) {
    if (typ>0) continue;
    g.drawImage(weich.canvas,x-.95,z-.95,1.9,1.9);
  }
  g.resetTransform();
  // Ein wiederholbares feines Korn, auch auf Geräten ohne Schattenkarte.
  const korn=tafel(256,256), daten=korn.createImageData(256,256);
  for(let i=0;i<daten.data.length;i+=4) {
    daten.data.fill(random()<.5?255:0,i,i+3);
    daten.data[i+3]=random()*36;
  }
  korn.putImageData(daten,0,0);
  g.fillStyle=g.createPattern(korn.canvas,"repeat");
  g.fillRect(0,0,w,w);
}

const etiketten=new Map();
export function schild(gruppe,name,farbe,x,y,z,w,h,richtung=0) {
  const key=name+farbe;
  if(!etiketten.has(key)) {
    const g=tafel(256,128);
    g.fillStyle="#122e40";
    g.fillRect(0,0,256,128);
    g.fillStyle=farbe;
    g.fillRect(0,0,18,128);
    g.fillStyle="#fff3d0";
    g.textAlign="center";
    g.font="900 75px sans-serif";
    g.fillText(name,137,76,204);
    g.fillStyle=farbe;
    for(let i=0;i<14;i++) g.fillRect(38+i*14,93,8,10);
    const geo=new T.PlaneGeometry();
    const map=new T.CanvasTexture(g.canvas);
    map.anisotropy=4;
    const mat=new T.MeshBasicMaterial({map});
    etiketten.set(key,{geo,mat});
  }
  const {geo,mat}=etiketten.get(key);
  const teil=new T.Mesh(geo,mat);
  teil.position.set(x,y,z);
  teil.scale.set(w,h,1);
  teil.rotation.y=richtung;
  gruppe.add(teil);
}

function horizont() {
  const g=tafel(4096,2048), random=zufall(816);
  const farben=g.createLinearGradient(0,380,0,1050);
  for(const [t,c] of [[0,"#295497"],[.41,"#4696c7"],[.69,"#93d3e2"],[.85,"#ffe4ac"],[1,"#ffa878"]])
    farben.addColorStop(t,c);
  g.fillStyle=farben;
  g.fillRect(0,0,4096,2048);
  // Goldene Wolkenbänke und tief stehende Sonne.
  for(let j=0;j<76;j++) {
    const x=random()*4096,y=576+random()*384;
    for(let i=0;i<12;i++) {
      g.fillStyle=i<6 ? "#fff5de70" : "#e9e8de43";
      g.beginPath();
      g.ellipse(x+random()*180,y+random()*21,25+random()*73,4+random()*12,0,0,2*Math.PI);
      g.fill();
    }
  }
  const sonne=g.createRadialGradient(2930,865,17,2930,865,265);
  for(const [t,c] of [[0,"#fffdeb"],[.04,"#fffae0"],[.05,"#fff2bce0"],[.4,"#ffd28277"],[1,"#ffa87200"]])
    sonne.addColorStop(t,c);
  g.fillStyle=sonne;
  g.fillRect(2640,560,580,580);
  for(let j=0;j<3;j++) {
    g.fillStyle=["#e9a592","#b5959c","#8089a1"][j];
    g.beginPath();
    g.moveTo(0,1050);
    for(let x=0;x<=4096;x+=8) {
      const t=x*Math.PI/2048;
      g.lineTo(x,947+j*34+29*Math.sin(t*11+j)+11*Math.sin(t*39)+random()*8);
    }
    g.lineTo(4096,1050);
    g.fill();
  }
  for(let i=0;i<340;i++) {
    const x=random()*4096,y=976+random()*58;
    g.fillStyle="#566d84";
    g.fillRect(x,y,14+random()*15,1050-y);
    g.fillRect(x+4,y-6,5,8);
    g.fillStyle="#ffdf92";
    for(let j=0;j<6;j++) g.fillRect(x+2+Math.floor(random()*3)*4,y+3+Math.floor(random()*7)*5,2,2);
  }
  const dunst=g.createLinearGradient(0,965,0,1041);
  dunst.addColorStop(0,"#ffe2cc00");
  dunst.addColorStop(.9,"#ffd5b897");
  dunst.addColorStop(1,"#ffd8bdeb");
  g.fillStyle=dunst;
  g.fillRect(0,965,4096,76);
  const flut=g.createLinearGradient(0,1041,0,1090);
  flut.addColorStop(0,"#ffd6b3");
  flut.addColorStop(1,"#4597a8");
  g.fillStyle=flut;
  g.fillRect(0,1041,4096,1007);
  for(let i=0;i<3600;i++) {
    g.fillStyle=i%2 ? "#fffad931" : "#46759035";
    g.fillRect(random()*4096,1042+random()*51,random()*16,1);
  }
  const map=new T.CanvasTexture(g.canvas);
  const himmel=new T.Mesh(new T.SphereGeometry(53,64,32),new T.MeshBasicMaterial({
    map,side:T.BackSide,fog:false,depthWrite:false,
  }));
  himmel.renderOrder=-5;
  return himmel;
}

export function kueste(szene) {
  const gruppe=new T.Group(), himmel=horizont();
  const material=new T.ShaderMaterial({
    uniforms:{zeit:{value:0}},
    vertexShader:`varying vec2 p;
      void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec2 p; uniform float zeit;
      void main(){
        float w=sin(9.*p.y+2.*zeit+2.*sin(p.x*2.))+sin(p.x*4.+p.y*12.-zeit);
        vec3 farbe=mix(vec3(.045,.36,.48),vec3(.12,.67,.71),.5+w*.16);
        farbe+=vec3(.45,.38,.23)*smoothstep(1.61,1.91,w);
        vec2 delta=vec2(p.x,-p.y)-cameraPosition.xz;
        float dist=length(delta);
        float glanz=pow(max(dot(normalize(delta),vec2(.217,-.976)),0.),32.);
        farbe+=glanz*vec3(.8,.44,.21)*(.6+.3*w);
        float tiefe=atan(cameraPosition.y+.76,dist);
        vec3 ferne=mix(vec3(1.,.839,.702),vec3(.27,.592,.659),clamp((tiefe-.026)/.075,0.,1.));
        farbe=mix(farbe,ferne,smoothstep(18.,34.,dist));
        gl_FragColor=vec4(farbe,1.);
      }`
  });
  const wasser=new T.Mesh(new T.PlaneGeometry(100,100),material);
  wasser.rotation.x=-Math.PI/2;
  wasser.position.y=-.76;
  const vogel=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial({color:0x243c52}),14);
  vogel.frustumCulled=false;
  const teil=new T.Object3D();
  gruppe.add(himmel,wasser,vogel);
  szene.add(gruppe);
  return (aktiv,cam,t)=>{
    gruppe.visible=aktiv;
    if (!aktiv) return;
    himmel.position.copy(cam.position);
    material.uniforms.zeit.value=t;
    for(let j=0;j<7;j++) {
      const a=t*.085+j*.43;
      for(let i=0;i<2;i++) {
        const seite=i?1:-1;
        const winkel=.23+.52*Math.sin(t*4+j);
        teil.position.set(Math.sin(a)*17+seite*.22*Math.cos(winkel),6+j*.49,-Math.cos(a)*19);
        teil.scale.set(.45,.055,.16);
        teil.rotation.z=seite*winkel;
        teil.updateMatrix();
        vogel.setMatrixAt(2*j+i,teil.matrix);
      }
    }
    vogel.instanceMatrix.needsUpdate=true;
  };
}
