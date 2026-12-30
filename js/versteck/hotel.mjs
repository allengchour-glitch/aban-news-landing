import {lauf,treppenhaus,geländer} from "./etagen.mjs?v=14";

export const ebene=(f,p)=>p.og===2?f.keller:p.og?f.oben:f;
export const etage=["EG","OG","UG"];
export const bereiche=[
  ["Restaurant","Küche","Concierge","Pianobar"],
  ["Dachterrasse","Suite 201","Bäder","Suite 202"],
  ["Weinkeller","Wäscherei","Archiv","Heizung"]
];
export function zimmer({x,z,og}){
  if(Math.abs(x)<1.7 && Math.abs(z+5)<1.7)return "Lift";
  if(og===1 && z< -5)return "Dachterrasse";
  if(Math.max(Math.abs(x),Math.abs(z))<4.6)return ["Rezeption","Galerie","Maschinenraum"][og];
  return bereiche[og][Math.abs(x)>Math.abs(z)?x<0?1:3:z<0?0:2];
}

// Eigene Grundrisse in Weltkoordinaten. Die beiden Treppen und der
// Aufzug bleiben beim Ebenenwechsel am selben Ort.
const plaene=[];
export function hotelplan(r,og,nr){
  const alt=plaene[og];
  if(alt?.r===r && alt.nr===nr)return alt.teile.map(t=>({...t}));
  const teile=[],belegt=new Set(),k=(x,z)=>x+64*z;
  function setze(x,z,typ,w=0){
    if(belegt.has(k(x,z)))return;
    belegt.add(k(x,z));teile.push({x,z,typ,w});
  }
  for(let i=-r;i<=r;i++)for(const d of [-r,r]){
    setze(i,d,-1);setze(d,i,-1);
  }
  for(let x=-9;x<=9;x++)for(let z=-6;z<=6;z++){
    if(og!==2 && geländer(x,z))setze(x,z,-19);
    if(og===2 && lauf(x,z))setze(x,z,-44);
  }
  const frei=(x,z)=>Math.abs(x)<r && Math.abs(z)<r && Math.abs(x)>1 && Math.abs(z)>1 &&
    !(Math.abs(x)===6 && Math.abs(z)===6) && (og===2||!treppenhaus(x,z));
  function wand(h,b,a,c,...offen){
    for(let i=a;i<=c;i++){
      const x=h?i:b,z=h?b:i;
      if(frei(x,z)&&!offen.includes(i))setze(x,z,h?-17:-18);
    }
  }
  const H=(...v)=>wand(true,...v),V=(...v)=>wand(false,...v);
  H(-5,-3,3);
  const rand=r-1;
  if(!og){
    V(-4,-r,r,3,4,8,9);V(4,-r,r,-8,-7,-3,-2);
    H(5,-3,3);H(5,-r,-5,-8,-7);H(-5,5,r,7,8);
    for(const d of [-1,1])V(d*5,d<0?7:-r,d<0?r:-6,8,-8);
  }else if(og===1){
    H(-5,-r,r,-9,-8,6,7);
    H(4,-r,3,-8,-7,-4,-3);
    for(const d of [-1,1]){
      V(4*d,5,r,7,8);
      V(5*d,-4,3,-3,2);
    }
  }else{
    V(-4,-r,r,-8,-7,3,4);H(6,-3,r,5,6,7);
    H(-5,-r,r,-8,-7,7,8);V(9,-5,6,-3,-2,3,4);
    H(6,-r,-5,-8,-7);
  }
  const schritte=[1,-1,64,-64];
  function erreichbar(){
    const q=[0],seen=new Set(q);
    for(const i of q)for(const d of schritte){
      const j=i+d;
      if(!seen.has(j)&&!belegt.has(j)&&!(og!==2&&treppen.has(j))){q.push(j);seen.add(j)}
    }
    return seen;
  }
  const treppen=new Set();
  for(const d of [-1,1])for(const x of [6,7])for(let z=2;z<=5;z++)treppen.add(k(d*x,d*z));
  // Keine Kammer ohne Ausgang, auch wenn ein Flügel kleiner ausfällt.
  function verbunden(){
    return erreichbar().size+belegt.size+(og===2?0:treppen.size)===(2*r+1)**2;
  }
  while(!verbunden()){
    const gesehen=erreichbar();
    const i=teile.findIndex(t=>(t.typ===-17||t.typ===-18)&&schritte.some(d=>gesehen.has(k(t.x,t.z)+d)));
    if(i<0)break;
    const [t]=teile.splice(i,1);belegt.delete(k(t.x,t.z));
  }
  function moebel(x,z,typ,w=0){
    if(!frei(x,z)||belegt.has(k(x,z))||lauf(x,z))return;
    setze(x,z,typ,w);
    if(!verbunden()){belegt.delete(k(x,z));teile.pop();}
  }
  const M=moebel;
  if(!og){
    M(2,-3,-29);M(3,-3,-30);M(2,-4,-21);M(3,-2,-31);
    M(-3,-3,-32);M(-2,-3,-25,1);M(-3,-2,-25);
    M(-2,3,-20);M(-3,3,7);M(2,2,1);M(3,2,3);M(2,4,11);
    M(-2,-4,-28);M(3,4,-24);
    for(let z=-8;z<=r-2;z+=4){
      M(-rand,z,-33,1);M(-rand,z+1,-34,1);
      M(rand,z,-35,-1);M(rand,z+1,-36,-1);
    }
    for(let x=-rand+2;x<rand;x+=4){
      M(x,-8,-32);M(x-1,-8,-25,1);M(x+1,-8,-25,-1);
    }
    for(const d of [-1,1]){
      M(d*2,-8,-32);M(d*3,-8,-25,-d);M(d*2,-9,-25);
      M(d*3,rand,-20,2);M(d*2,rand,7);M(d*2,7,-31);
    }
  }else if(og===1){
    for(const d of [-1,1]){
      M(d*3,-3,-37);M(d*2,-3,-38);M(d*2,2,-39,2);M(d*3,2,-40);
      M(d*8,rand,-37,2);M(d*9,rand,-38,2);
      M(d*2,rand,-39,2);M(d*3,rand,-40,2);
      for(let x=3;x<rand;x+=4){
        M(d*x,-rand,-41);M(d*(x+1),-rand,-42);M(d*x,-8,-32);
      }
      M(d*9,-3,-37);M(d*9,3,-38,2);
    }
  }else{
    for(let z=-rand;z<=rand;z+=3){
      M(-rand,z,-43,1);M(-rand+1,z,-43,1);
      M(rand,z,-44,-1);M(rand,z+1,-45,-1);
    }
    for(let x=-rand;x<=rand;x+=3){
      M(x,-rand,-46);M(x,-rand+1,-47);M(x,rand,-48,2);
    }
    for(const d of [-1,1]){
      M(d*2,-3,-45);M(d*3,-3,-44);M(d*3,3,-48);M(d*2,3,-47);
    }
  }
  const katalog=[
    [-20,7,-21,-22,-23,-24,-25,-26,-27,-28,-31,104,107,106,-32,-33,-34,-35,-36],
    [-37,-38,-39,-40,-41,-42,-25,7,-31,3,1,-23,-24,107,104],
    [-43,-44,-45,-46,-47,-48,7,11,106,-24,-20]
  ][og];
  let seed=(nr||5)>>>0;
  const los=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  const ort=[];
  for(let x=-rand;x<=rand;x++)for(let z=-rand;z<=rand;z++){
    if(!frei(x,z)||belegt.has(k(x,z))||Math.max(Math.abs(x),Math.abs(z))<5||Math.abs(z)===6||Math.abs(x)===6)continue;
    const anWand=schritte.some(d=>belegt.has(k(x,z)+d));
    ort.push({x,z,wert:los()+(anWand?0:.48)});
  }
  const gruppen=[
    [[-32,-25,-22,104],[-33,-34,-26,104],[-20,7,-21,-24,107,-31],[-35,-36,-27,-23,-25,106]],
    [[-41,-42,-32,-25],[-37,-38,7,-31,3,1,-23,-24,107],[-39,-40],[-37,-38,104,-25,107,7]],
    [[-46,-47],[-43,7,107],[-48,106,-24,-20],[-44,-45]]
  ][og];
  const bekannt=new Set(teile.map(t=>t.typ));
  const eng=j=>!belegt.has(j)&&schritte.filter(d=>!belegt.has(j+d)).length<=2;
  let i=0;
  for(const {x,z} of ort.sort((a,b)=>a.wert-b.wert)){
    if(i>=Math.round(r*r*.26))break;
    const vorher=teile.length;
    if(schritte.some(d=>eng(k(x,z)+d)))continue;
    const raum=zimmer({x,z,og});
    const gruppe=gruppen[bereiche[og].indexOf(raum)]||katalog;
    const typ=gruppe.find(t=>!bekannt.has(t))??gruppe[Math.floor(los()*gruppe.length)];
    M(x,z,typ,Math.abs(x)>Math.abs(z)?-Math.sign(x):z>0?2:0);
    if(teile.length>vorher){bekannt.add(typ);i++;}
  }
  plaene[og]={r,nr,teile:teile.map(t=>({...t}))};
  return teile;
}
