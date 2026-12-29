import {stock} from "./stockwerke.mjs?v=22";
import {schild} from "./werft.mjs?v=8";
const pi=Math.PI,dunkel=0x192539,hell=0xfff5d8,bronze=0xc78d57;
const hex=c=>"#"+c.toString(16).padStart(6,"0");
export function muster(g,n,og,r){
  const f=stock(n,og),farbe=hex(f.akzent);
  g.save();
  const linie=(x,y,u,v,c,w=.035)=>{
    g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke();
  };
  const kreis=(x,y,a,c,w=.05)=>{
    g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.arc(x,y,a,0,2*pi);g.stroke();
  };
  for(let x=-r;x<=r;x++)for(let z=-r;z<=r;z++){
    const u=x-.5,v=z-.5;
    const d=(x*7+z*11+73*r)%7;
    g.fillStyle=hex(f.boden);g.fillRect(u-.01,v-.01,1.02,1.02);
    g.fillStyle=(x+z)%2?"#fff8c411":"#04153314";g.fillRect(u,v,1,1);
    if(f.muster==="holz"||f.muster==="streifen"){
      for(let j=0;j<4;j++){
        const y=v+j*.25;
        linie(u,y,u+1,y,"#120c2477",.026);
        linie(u+.07,y+.06,x+.44,y+.067,"#ffefaf5a",.016);
        linie(u+(d+j)%4*.25,y,u+(d+j)%4*.25,y+.25,"#160f2444",.024);
      }
    }else if(["wasser","eis","kristall","erde","lava"].includes(f.muster)){
      const c=f.muster==="erde"?"#38202229":farbe+"88";
      for(let j=0;j<3;j++){
        const a=u+((d+2*j)%7)/8,b=v+(j+.7)/4;
        linie(a,b,a+.15,b-.09,c,.026);linie(a+.15,b-.09,a+.3,b+.025,c,.016);
      }
      if(f.muster==="lava"&&(x-z)%4===0){
        linie(u,v,x+.19,z-.13,farbe,.066);linie(x+.19,z-.13,u+1,v+1,farbe,.036);
      }
    }else if(f.muster==="stoff"){
      for(const d of [-1,1])linie(u,z+d*.5,u+1,z-d*.5,"#ffde8944");
      kreis(x,z,.067,farbe);
    }else{
      linie(u,v,u+1,v,"#14243855");linie(u,v,u,v+1,"#14243855");
      if(f.muster==="mosaik")for(const j of [-.25,0,.25]){
        linie(u,z+j,u+1,z+j,"#fffcec69",.02);linie(x+j,v,x+j,v+1,"#fffcec69",.02);
      }else for(const a of [-.39,.39])for(const b of [-.39,.39])kreis(x+a,z+b,.025,"#12213566",.024);
    }
  }
  if(["kreis","kristall","wasser"].includes(f.muster)){
    for(let a=2;a<=r;a+=3){kreis(0,0,a,farbe,.065);kreis(0,0,a+.15,"#fffaec80")}
  }
  for(let i=0;i<4;i++){
    g.rotate(pi/2);
    g.fillStyle=hex(f.wand)+"9c";g.fillRect(-1.06,-r,2.12,r-1.06);
    for(const x of [-1,1]){
      linie(x,-r,x,-1,farbe,.07);
      for(let j=2;j<r;j+=2)linie(x*.86,-j,x*.86,-j-.58,"#fff5d995",.082);
    }
    for(let j=3;j<r;j+=4)for(const d of [-1,1])linie(0,-j-.24,d*.22,-j+.01,farbe,.073);
  }
  g.fillStyle=hex(f.wand);g.beginPath();g.arc(0,0,1.52,0,2*pi);g.fill();
  kreis(0,0,1.45,farbe,.093);kreis(0,0,1.23,"#fffbe8bc");
  g.font="bold .48px sans-serif";g.textAlign="center";g.fillStyle="#fff6cd";
  g.fillText(["EG","OG","UG"][og],0,.174);
  g.restore();
}

export function innenwand(g,n,r,og,{box,rund,kegel,ball}){
  const f=stock(n,og),c=f.wand,a=f.akzent;
  return (x,z,typ)=>{
    const quer=typ===-17||typ===-1&&Math.abs(z)===r;
    const platte=(farbe,y,w,h,t)=>box(g,farbe,x,y,z,quer?w:t,h,quer?t:w);
    const i=quer?x:z;
    const h=typ===-1?(og===2?3.6:.92):1.96;
    platte(c,h*.5,1,h,.85);platte(dunkel,.157,1,.31,.91);
    platte(a,h-.057,1,.114,.938);
    if(h<1)return true;
    if(["erde","eis","lava","kristall","stein"].includes(f.muster)){
      for(let j=0;j<4;j++)platte(j%2?c:f.boden,.52+j*.31,.934,.27,.92);
      if(i%2===0){
        if(f.muster==="erde")ball(g,0x57a457,x,h+.08,z,.96,.72,.89);
        else kegel(g,a,x,h+.2,z,.52,.95,.52);
      }
    }else if(f.muster==="holz"||f.muster==="streifen"){
      for(let j=0;j<6;j++)platte(j%2?bronze:f.boden,.42+j*.235,.987,.206,.886);
      if(i%2===0)platte(dunkel,.93,.16,1.85,.99);
    }else if(f.muster==="wasser"||f.muster==="kreis"){
      for(const [farbe,d] of [[dunkel,.83],[a,.675],[0x246491,.54]]){
        const o=rund(g,farbe,x,1.09,z,d,1.08-d*.17,d);
        if(quer)o.rotation.x=pi/2;else o.rotation.z=pi/2;
      }
    }else{
      platte(dunkel,1.12,.84,1.13,.91);platte(f.boden,1.12,.77,1.025,.94);
      if(i%2)for(let j=0;j<4;j++)platte(a,.81+j*.135,.58,.044,.969);
      else platte(hell,1.07,.095,.85,.96);
    }
    return true;
  };
}

// Jede Ebene hat ihre eigene Silhouette außerhalb der begehbaren Fläche.
export function horizont(g,n,r,og,{box,rund,kegel,ball,ring}){
  const f=stock(n,og),c=f.wand,a=f.akzent;
  for(let i=0;i<4;i++){
    const seite=new THREE.Group();g.add(seite);seite.rotation.y=pi*i/2;
    const z=-r-2,b=(...v)=>box(seite,...v),o=(...v)=>ball(seite,...v),u=(...v)=>rund(seite,...v);
    if(og===2){
      b(dunkel,0,2.2,z-1,2*r+5,6.4,2);
      for(let j=-r;j<=r;j+=3){
        const h=3.1+Math.cos(j+3*i);
        // An den Außenwänden bleiben die Hinweise auch über den Verstecken sichtbar.
        if(n===1){
          b(bronze,j,3.84,z,2.69,2.44,.26);
          b(hell,j,3.84,z+.15,2.43,2.2,.09);
          b(j%2?0x584286:0xe08673,j,3.84,z+.21,2.16,1.95,.09);
          o(a,j+.42,4.28,z+.28,.72,.72,.1);
          b(0x2c6676,j,3.53,z+.31,1.6,.41,.08).rotation.z=.43;
        }else if(n===2){
          b(c,j,3.6,z,3,.28,1.4);
          for(let t=-1;t<=1;t++)u(dunkel,j+t,3.68,z+.59,.4,1,.4).rotation.x=pi/2;
          b(j%2?a:0x219899,j,4.24,z,1.76,.98,.78);
          b(hell,j+.41,4.24,z,.17,1, .81);
          b(bronze,j,4.79,z,.65,.19,.22);
        }else if(n===5){
          b(0x935c42,j,2.54,z,.64,5.66,.7);
          b(bronze,j,4.77,z+.17,3.15,.57,.71);
          b(0x75442d,j+.81,4.03,z+.18,.28,2.21,.3).rotation.z=-.81;
          o(hell,j,4.8,z+.57,.23,.23,.12);
          for(const d of [-1,1])o(0x5ddaca,j+1.44+d*.38,h+.49,z+.11,.33,.33,.33);
        }else if(n===6){
          b(bronze,j,2.63,z,.47,5.36,.59);
          b(0x76412b,j,5.1,z,3.18,.48,.8);
          b(dunkel,j+1.42,4.69,z,.08,1.07,.08);
          u(a,j+1.42,4.06,z,.58,.81,.58);
          for(const d of [-1,1])b(c,j+d*.55,4.39,z,.32,1.96,.59).rotation.z=-d*.78;
        }else if(n===8){
          for(const [farbe,d] of [[c,2.9],[a,2.5],[dunkel,2],[0x54d8ef,1.3]])
            u(farbe,j,4.12,z,d,1.12-d*.25,d).rotation.x=pi/2;
        }else if(n===9){
          for(const d of [-1,1]){
            b(j%2?bronze:c,j+.69*d,4,z,1.34,1.46,1.3);
            for(const v of [-1,1])b(0xb88654,j+.69*d,4,z+.69,.17,1.72,.11).rotation.z=v*.78;
          }
        }else if(n===10){
          u(bronze,j,3.4,z,2.57,3.54,2.57);
          for(const y of [3.55,4.73,5.15])u(0x6b3026,j,y,z,2.65,.19,2.65);
          u(a,j,5.5,z,.69,.91,.69);
        }else if(n===12){
          b(c,j,2.55,z,.78,5.69,.78);
          for(const y of [3.54,4.22,4.9])b(a,j,y,z+.42,.78,.33,.08).rotation.z=.36;
          u(0x93b3bf,j,4.37,z,1.04,3.09,1.04).rotation.z=pi/2;
          u(dunkel,j,4.37,z,1.37,.36,1.37).rotation.z=pi/2;
        }else if(["eis","kristall","lava"].includes(f.muster)){
          kegel(seite,c,j,h-1,z,4,h*2.8,3);
          kegel(seite,a,j+.6,h-.74,z+.75,1.65,h*1.73,1.5);
        }else if(f.muster==="wasser"){
          b(0x164676,j,2,z,2.9,3.94,.42);
          for(let k=0;k<5;k++){
            const x=j+Math.sin(k*3.8+j),y=1.2+k*.54;
            o(k%2?a:0x62c8ff,x,y,z+.3,.56,.29,.21);
            o(hell,x+.16,y+.036,z+.39,.075,.075,.059);
            o(a,x-.29,y,z+.34,.2,.3,.09);
          }
          b(c,j+1.5,2,z,.2,4.14,.79);
        }else{
          b(c,j,2,z,.49,4.3,.65);b(a,j,2.36,z+.372,.19,1.52,.13);
          for(const d of [-1,1])b(f.boden,j+d*.65,2,z,.14,4.15,.41);
        }
      }
      for(const y of [1.43,4.12])b(a,0,y,z+.23,r*2+.5,.1,.13);
    }else for(const d of [-1,1]){
      const x=d*r*.59;
      if(n===0||n===3){
        for(let j=-2;j<=2;j++){
          const X=x+j*1.48;
          b(c,X,1.75,z,.13,3.47,.17);
          if(n===3)b(0x9be6bc,X,2.63,z-.12,1.4,2.26,.09);
          o(0x27814b,X,1.65,z+.34,1.27,1.65,1.28);
          for(let k=0;k<6;k++)o(k%2?a:0xff9147,X+.48*Math.cos(k),1.5+.61*Math.sin(k),z+.78,.26,.26,.27);
        }
        b(c,x,3.64,z,7.5,.24,1.52);
        for(let j=-5;j<=5;j++)b(j%2?hell:a,x+j*.68,3.44,z+.75,.69,.44,.58);
      }else if(n===1||n===10){
        for(let j=-3;j<=3;j++){
          const y=3.41+Math.cos(j*.9);
          u(j%2?c:f.boden,x+j*.94,y*.5,z,1,y,.94);
          o(j%2?a:hell,x+j*.94,y,z,1.06,1.19,1.1);
        }
        if(n===1)for(let j=0;j<8;j++)b(a,x-2.8+j*.8,2.46,z+.51,.64,.19,.1);
      }else if(n===2||n===12||n===7){
        u(c,x,1.63,z,2.1,3.52,2.1);
        for(let j=0;j<4;j++)u(j%2?hell:a,x,1+j*.63,z,2.15,.17,2.15);
        if(n===2){u(dunkel,x,3.8,z,4.36,1.16,4.36);u(0x62cad5,x,3.8,z,4.4,.74,4.4)}
        if(n===7)o(hell,x,3.41,z,3.73,3.7,3.73);
        if(n===12){u(a,x,3.8,z,2.87,1.02,2.87);kegel(seite,c,x,4.93,z,3.38,1.39,3.38)}
        u(dunkel,x,5.11,z,.09,3,.09);o(a,x,6.61,z,.21,.21,.21);
      }else if(n===9){
        u(bronze,x,2.68,z,.2,5.7,.2);
        for(let j=0;j<4;j++)b(j%2?hell:a,x,1.81+j*.87,z+.23,4.4-j*.58,.87,.19);
        b(c,x+.54,5.37,z+.12,1.19,.61,.061);
      }else if(n===6||n===11){
        u(c,x,1.78,z,3.84,4.3,3.84);
        kegel(seite,n===6?0x85333b:c,x,5,z,4.95,2.93,4.95);
        for(let j=-1;j<=1;j++)b(a,x+j*.93,2.48,z+1.77-j*j*.2,.26,1,.24);
        if(n===11)for(let j=0;j<3;j++)u(a,x,3.38+j*.7,z,5-j,.15,5-j);
      }else{
        ring(seite,a,x,3,z,5.4,5.4,.76);
        for(let j=0;j<12;j++){
          const t=j*pi/6;
          o(j%2?hell:c,x+2.47*Math.cos(t),3+2.47*Math.sin(t),z,1,1,1);
          if(n===5)b(c,x,3,z,.084,4.8,.2,t);
        }
        if(n===8)o(0x52e3ac,x,3,z,3,3,3);
      }
    }
    b(c,0,2.57,-r,4.4,1.08,.36);
    schild(seite,f.orte[i].toUpperCase(),hex(a),0,2.57,-r+.19,4.21,.99);
    for(const d of [-1,1]){b(dunkel,d*2.07,1.36,-r,.2,2.66,.34);o(a,d*2.07,3.25,-r,.26,.26,.26)}
    seite.traverse(t=>{if(t.isMesh)t.userData.ufer=i});
  }
}
