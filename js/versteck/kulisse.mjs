import {reise} from "./viertel.mjs?v=10";
import {schild} from "./werft.mjs?v=8";
import {requisit} from "./requisiten.mjs?v=10";

const T=THREE, pi=Math.PI, paar=[-1,1], hell=0xfff4de, gold=0xffba32, licht=0xffed91,
  dunkel=0x23243c,holz=0x934828,rot=0xe9443b, eis=0x92e7ff,gruen=0x208663;
const titeln=["Poolvilla","Glaskuppel","Tower","Markthalle","Grandhotel","Karussell",
  "Windmühle","Forschungsstation","Observatorium","Piratenschiff","Zuckerschloss","Drachenpagode"];
export const nacht=n=>[4,7,8,11].includes(n);
const kueste=n=>[0,5,7,9].includes(n);
export function farbweg(n,i) {
  return [reise[n].farben[4],"#28cbb4","#ffbe43","#9972ed"][i];
}

// Jede Seite wird separat ausgeblendet, wenn sie zwischen Kamera und Figur liegt.
export function kulisse(welt,n,a,merken,formen) {
  const {box,rund,kegel,ball,ring}=formen, {farben,orte}=reise[n];
  const basis=parseInt(farben[3].slice(1),16), akzent=parseInt(farben[4].slice(1),16);
  for(let i=0;i<4;i++) {
    const g=new T.Group(), z=-a-2.55, c=parseInt(farbweg(n,i).slice(1),16);
    g.rotation.y=pi*i/2;
    welt.add(g);
    const b=(...v)=>box(g,...v),o=(...v)=>ball(g,...v),k=(...v)=>kegel(g,...v),u=(...v)=>rund(g,...v);
    const turm=(farbe,x,y,w,h)=>u(farbe,x,y,z,w,h,w);
    const dach=(farbe,x,y,w,h)=>k(farbe,x,y,z,w,h,w);
    const fenster=(x,y,w,zahl,t=z+1.54)=>{
      for(let j=0;j<zahl;j++) b(nacht(n) && j%3===0 ? licht : eis,x+(j-(zahl-1)/2)*w/zahl,y,t,w/zahl*.72,.72,.068);
    };
    const schildfarbe=farbweg(n,i);
    let ab=g.children.length;
    if(i===0) {
      switch(n) {
        case 0:
          for(let l=0;l<3;l++){
            b(hell,l*.83-1,1+l*1.84,z,9-l*1.24,1.88,3);
            fenster(l*.83-1,1.24+l*1.84,8-l*1.24,6);
            b(l===2?akzent:basis,l*.83-1,1.97+l*1.84,z+.32,9.6-l*1.24,.22,3.93);
          }
          b(akzent,3.8,1.51,z,2.2,3.1,3.2);break;
        case 1:
          turm(basis,0,1.8,8,3.6);o(0x81afe4,0,3.51,z,7.92,7.33,7.92);
          for(let j=0;j<8;j++)ring(g,gold,0,3.51,z,8,7.5,.47).rotation.y=j*pi/8;
          turm(akzent,0,3.55,8.4,.36);o(gold,0,7.4,z,.8,.8,.8);break;
        case 2:
          turm(hell,0,3.7,1.84,7.4);turm(basis,0,6.34,3.7,.48);
          turm(0x2f79a6,0,7.24,3.46,1.42);turm(akzent,0,8.05,3.98,.27);
          turm(dunkel,0,9,.11,1.9);o(rot,0,10,z,.32,.32,.32);
          for(const d of paar)b(akzent,d*.62,3.5,z+.73,.16,6,.13);break;
        case 3:
          b(holz,0,2,z,10,4,3);fenster(0,2.88,9.7,8);
          for(let j=-6;j<=6;j++) {
            b(j%2?rot:hell,j*.8,4.25,z,.82,.28,4.8,0,.26);
            o(j%2?rot:hell,j*.8,3.6,z+2.29,.83,.71,.36);
          }
          for(let j=-2;j<=2;j++)o(j%2?gruen:gold,j*1.2,4.89,z,1.53,1.48,1.53);break;
        case 4:
          for(let j=-2;j<=2;j++) {
            const h=10-Math.abs(j)*2;
            b(basis,j*2.2,h/2,z,2.18,h,3);b(gold,j*2.2,h,z,2.3,.24,3.18);
            for(let y=1;y<h;y+=1.44)fenster(j*2.2,y,1.9,2);
            b(akzent,j*2.2-1,h/2,z+1.55,.095,h,.09);
          }
          o(licht,0,10.67,z,1.11,1.11,1.11);break;
        case 5:
          turm(akzent,-6,.63,5.52,1.26);turm(gold,-6,2.9,.66,5.8);
          dach(rot,-6,5.57,6.4,2.25);
          for(let j=0;j<8;j++) {
            const x=-6+2.22*Math.sin(j*pi/4),t=z+2.22*Math.cos(j*pi/4);
            u(gold,x,2.88,t,.09,3.28,.09);o(j%2?hell:eis,x,2.24,t,1.1,.75,.65);
          }break;
        case 6:
          turm(0xffd697,0,2.66,3.2,5.33);dach(rot,0,6.6,4.5,2.73);
          for(let j=0;j<4;j++){
            const w=.54+j*pi/2;
            b(holz,-1.86*Math.sin(w),4.95+1.86*Math.cos(w),z+2.37,.24,3.87,.21,w);
            b(hell,-2.53*Math.sin(w),4.95+2.53*Math.cos(w),z+2.5,.83,2.48,.17,w);
          }
          o(gold,0,4.95,z+2.69,.69,.69,.52);break;
        case 7:
          b(akzent,0,2.26,z,7.3,2.82,3);fenster(0,2.53,6.94,7);
          b(hell,0,3.77,z,7.69,.39,3.53);turm(dunkel,0,4.73,.31,1.91);
          u(hell,0,5.77,z,3.94,.48,3.94,0,.73);o(eis,0,6.22,z+.59,.88,.88,.88);break;
        case 8:
          turm(hell,0,1.62,6.21,3.22);o(0xa49ade,0,3,z,6,6,6);
          for(let j=0;j<5;j++)ring(g,dunkel,0,3,z,6.2,6.2,.68).rotation.y=j*pi/5;
          turm(akzent,0,3.12,6.63,.41);
          u(dunkel,0,5.5,z+1.64,1.25,5,1.25,0,.94);break;
        case 9:
          b(holz,0,1.04,z,12.1,2.53,3);b(gold,0,1.86,z,12.3,.21,3.25);
          for(let j=-3;j<=3;j++)o(dunkel,j*1.44,1.22,z+1.54,.63,.62,.13);
          for(const d of paar){
            turm(holz,d*2.65,4.54,.22,9.08);
            b(d>0?dunkel:hell,d*2.65,5.8,z+.41,4.45,4.66,.23,0,.16);
            b(rot,d*2.65+.69,8.86,z,1.38,.74,.12);
          }
          o(hell,2.65,5.97,z+.62,2.2,1.97,.32);
          for(const d of paar)o(dunkel,2.65+d*.47,6.1,z+.81,.5,.58,.16);
          break;
        case 10:
          for(let j=-2;j<=2;j++){
            const h=j%2===0?5.55:3.9;
            turm(j%2?0xffbabc:hell,j*2,h/2,2.29,h);
            dach(j%2?eis:0xe85783,j*2,h+1.34,2.75,2.94);
            o(gold,j*2,h+2.9,z,.55,.55,.55);
            o(akzent,j*2,h-.91,z+1.08,.67,1.12,.21);
          }break;
        case 11:
          for(let j=0;j<4;j++){
            const w=8.1-j*1.53;
            b(0x9b364a,0,1+j*1.91,z,w*.7,2,3);fenster(0,1+j*1.91,w*.67,4);
            k(basis,0,2.21+j*1.91,z,w*1.34,1.22,w*.82).rotation.y=pi/4;
            b(gold,0,1.68+j*1.91,z+1.66,w,.14,.19);
          } break;
      }
      merken(g,ab,titeln[n]);
    }
    for (const d of paar) {
      const x=d*(a*.63),h=3.6+((i+n+(d+1))%3);
      ab=g.children.length;
      if ([0,5,9].includes(n)) {
        for(let j=0;j<6;j++)turm(holz,x+j*.12,j*.86,.55-j*.042,.94);
        for(let j=0;j<8;j++) {
          const w=j*pi/4;
          const blatt=o(j%2?gruen:0x5bbc57,x+.61+1.16*Math.sin(w),5.21,z+1.16*Math.cos(w),1.18,.48,3.31);
          blatt.rotation.set(.26,w,0,"YXZ");
        }
        for(const j of paar)o(holz,x+.6+j*.4,4.85,z+.38,.6,.6,.6);
        merken(g,ab,"Kokospalme");
      } else if ([6,7,11].includes(n)) {
        for(let j=-2;j<=2;j++){
          const t=x+j*1.76,hoehe=h+Math.sin(j*12.5+n)*2;
          turm(holz,t,1,.44,2);
          for(let l=0;l<3;l++)dach(l===2&&n===7?hell:[basis,gruen,0x4da782][l],t,hoehe*.52+l*1.23,3.29-l*.58,3.44);
        }
        merken(g,ab,"Wäldchen");
      } else if(n===8) {
        for(let j=-1;j<=1;j++){
          turm(0xa74937,x+j*1.69,h*.44,2.41,h+1.2*j);
          dach(0xe28d5c,x+j*1.69,h+.54*j,2.63,1.82);
        }
        merken(g,ab,"Felsnadeln");
      } else {
        b(basis,x,h/2,z,6,h,3);
        for(let y=1;y<h;y+=1.46)fenster(x,y,5.82,5);
        b(c,x,h,z,6.3,.3,3.46);
        if(n===2) o(hell,x,h,z,6.34,2.94,3.5);
        if(n===10)for(let j=-2;j<=2;j++)o(j%2?hell:akzent,x+j*1.12,h+.43,z,1.35,1.45,1.32);
        merken(g,ab,n===2?"Hangar":"Pavillon","Bau"+i+d);
      }
    }
    // Sichtbare Wegmarken mit wechselnden Ausstellungsstücken an jedem Tor.
    ab=g.children.length;
    for(const d of paar){
      b(basis,d*2,1.52,-a,.24,3.1,.28);
      b(c,d*2,.6,-a,.29,.67,.31);
      o(licht,d*2,3.24,-a,.37,.45,.37);
    }
    b(basis,0,2.79,-a,4.26,.91,.27);
    schild(g,orte[i],schildfarbe,0,2.8,-a+.16,3.85,.86);
    merken(g,ab,"Tor "+orte[i]);
    if(i!==0) {
      const modell=requisit(n,(i+n)%6,i%3,formen);
      modell.position.set(0,.01,z-1.16);
      modell.scale.setScalar(5.4);
      g.add(modell);
      merken(g,g.children.length-1,"Statue "+orte[i]);
    }
    g.traverse(o=>{if(o.isMesh)o.userData.ufer=i});
  }
}

export function panorama(szene,n) {
  const canvas=document.createElement("canvas");
  canvas.width=2048;canvas.height=1024;
  const g=canvas.getContext("2d"),f=reise[n].farben;
  let seed=n+43;
  const zufall=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  const himmel=g.createLinearGradient(0,160,0,532);
  himmel.addColorStop(0,f[0]);himmel.addColorStop(.64,f[1]);himmel.addColorStop(1,f[2]);
  g.fillStyle=himmel;g.fillRect(0,0,2048,1024);
  if(nacht(n)){
    for(let j=0;j<1700;j++){
      g.fillStyle=j%4?"#fffeeaaa":"#ffffff";
      g.fillRect(zufall()*2048,zufall()*522,1+zufall(),1+zufall());
    }
    if(n===7 || n===11){
      const licht=g.createLinearGradient(0,299,0,472);
      licht.addColorStop(0,"#a6ffe000");licht.addColorStop(.7,n===7?"#64ffbfa3":"#fd97ff96");licht.addColorStop(1,"#9ee6ea00");
      g.fillStyle=licht;
      for(let x=0;x<2048;x++){
        const dy=57*Math.sin(x/83)+21*Math.sin(x/22);
        g.globalAlpha=.65+zufall()*.35;
        g.fillRect(x,280+dy,1,120+zufall()*19);
      }
      g.globalAlpha=1;
    }
  }else{
    for(let j=0;j<48;j++){
      const x=zufall()*2048,y=255+zufall()*199;
      for(let i=0;i<7;i++){
        g.fillStyle="#fff6e960";g.beginPath();g.ellipse(x+zufall()*65,y+zufall()*14,13+zufall()*34,4+zufall()*9,0,0,2*pi);g.fill();
      }
    }
  }
  const x=1467,y=395,r=n===8?58:nacht(n)?28:16;
  const glow=g.createRadialGradient(x,y,r*.5,x,y,r*4);
  glow.addColorStop(0,"#fffadf");glow.addColorStop(.14,"#fffadc");glow.addColorStop(.15,"#ffd4896e");glow.addColorStop(1,"#ffd48900");
  g.fillStyle=glow;g.fillRect(x-r*4,y-r*4,r*8,r*8);
  if(n===8){
    g.strokeStyle="#ffe3c1bb";g.lineWidth=8;g.beginPath();g.ellipse(x,y,102,12,-.27,0,pi*2);g.stroke();
  }
  for(let j=0;j<3;j++){
    g.fillStyle=f[3]+["44","62","99"][j];g.beginPath();g.moveTo(0,530);
    for(let x=0;x<=2048;x+=8) {
      const a=x*pi/1024;
      g.lineTo(x,466+j*21+Math.sin(a*(8+n)+j)*21+Math.sin(a*32)*8+zufall()*7);
    }
    g.lineTo(2048,530);g.fill();
  }
  if([1,2,3,4,5,10].includes(n))for(let j=0;j<220;j++){
    const x=zufall()*2048,y=451+zufall()*60;
    g.fillStyle=f[3];g.fillRect(x,y,12+zufall()*13,530-y);
    g.fillStyle=n===4?"#ffce73":"#f9fcf5a6";
    for(let i=0;i<7;i++)g.fillRect(x+2+Math.floor(zufall()*3)*4,y+3+Math.floor(zufall()*8)*5,2,2);
  }
  const boden=g.createLinearGradient(0,519,0,619);
  boden.addColorStop(0,f[2]);boden.addColorStop(.37,kueste(n)?"#4daec3":f[3]);boden.addColorStop(1,f[3]);
  g.fillStyle=boden;g.fillRect(0,519,2048,505);
  if(kueste(n))for(let j=0;j<2700;j++){
    g.fillStyle="#fffcd64d";g.fillRect(zufall()*2048,525+zufall()*128,2+zufall()*15,1.4);
  }
  const map=new T.CanvasTexture(canvas);
  const kugel=new T.Mesh(new T.SphereGeometry(54,56,28),new T.MeshBasicMaterial({map,side:T.BackSide,depthWrite:false,fog:false}));
  kugel.renderOrder=-5;
  szene.add(kugel);
  return {
    folgen(cam,sichtbar=true){kugel.visible=sichtbar;kugel.position.copy(cam.position)},
    entfernen(){szene.remove(kugel);kugel.geometry.dispose();kugel.material.dispose();map.dispose()},
  };
}

export function wege(g,n,r,teile) {
  const k=g.canvas.width/(2*r+1),mitte=g.canvas.width/2;
  g.setTransform(k,0,0,k,mitte,mitte);
  const f=reise[n].farben;
  for(let i=0;i<4;i++) {
    g.save();g.rotate(-i*pi/2);
    const c=farbweg(n,i);
    g.fillStyle=f[3]+"4a";g.fillRect(-.74,-r,1.48,r-1.64);
    g.fillStyle=c;
    for(const x of [-.74,.68])g.fillRect(x,-r,.064,r-1.64);
    for(let j=5;j<r;j+=4) {
      g.strokeStyle="#fff8dfce";g.lineWidth=.078;
      g.beginPath();g.moveTo(-.25,-j);g.lineTo(0,-j-.26);g.lineTo(.25,-j);g.stroke();
    }
    // Schmale Kompassspitzen bleiben auch zwischen zwei Türpfosten lesbar.
    g.translate(0,-2.18);
    g.fillStyle=f[3];
    g.beginPath();g.moveTo(0,-.47);g.lineTo(.35,.28);g.lineTo(0,.14);g.lineTo(-.35,.28);g.closePath();
    g.fill();g.strokeStyle="#ffedc5";g.lineWidth=.044;g.stroke();
    g.fillStyle=c;g.beginPath();g.moveTo(0,-.38);g.lineTo(.29,.22);g.lineTo(0,.08);g.fill();
    g.restore();
  }
  for(const r of [1.32,1.5]){
    g.strokeStyle=f[3]+"a0";g.lineWidth=.075;g.beginPath();g.arc(0,0,r,0,pi*2);g.stroke();
  }
  g.fillStyle=f[3]+"22";
  for(const t of teile)if(t.typ<0) {
    g.beginPath();g.ellipse(t.x+.09,t.z+.12,.61,.51,0,0,pi*2);g.fill();
  }
  g.resetTransform();
}
