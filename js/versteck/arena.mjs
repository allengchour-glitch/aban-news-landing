// Kurze Gruppenvarianten. Nur die Leitung simuliert die Welt, alle Geräte zeichnen sie.
const farben=["#5cfad3","#ff899c","#ffd46c","#85baff","#d8a1ff","#ff995c","#e7ff80","#79f1ff","#fc9ad4","#bca999","#91ed8b","#eee"];
const themen={
 minigolf:["Alpengolf","Tippe in Schlagrichtung. Je weiter entfernt, desto stärker der Schlag.","#187f68","#115442"],
 kritzelblitz:["Kritzelblitz","Zeichnen und raten","#faf3db","#e5ecfd"],
 menschheit:["Siedlung","Ernährt euer Dorf und baut Häuser für 24 Menschen.","#488f84","#174c59"],
 tempel:["Sonnenkammer","Besetzt gleichzeitig alle goldenen Platten. Tippe zum Laufen.","#614375","#281f45"],
 zusammen:["Tempel · Kristalle","Sammelt alle Kristalle in eurer Farbe. Meidet das Feuer!","#245a7e","#14204a"],
 wildnis:["Nachtlager","Holz holen und zur Feuerstelle bringen. Haltet das Feuer am Leben!","#27594a","#0b2930"],
 dungeon:["Katakomben","Besiegt gemeinsam 25 Wächter. Geht zum Angriff in ihre Nähe.","#513857","#1a1833"],
 survivor:["Neon Survivor","Überlebt die Wellen! Tippe zum Laufen. Du feuerst automatisch.","#16395a","#150d30"],
 park:["Sternenbahn","Wählt eine Spur per Tipp. Sammelt Sterne und weicht Schranken aus.","#643988","#11295a"],
 flug:["Aether Run","Tippt auf eine Flugbahn und sammelt gemeinsam 35 Sterne.","#276d9f","#33245e"],
 orbital:["Orbitalduell","Tippe zum Fliegen. Schüsse zielen automatisch. Wer trifft am häufigsten?","#252757","#070b27"]
};
const woerter="Mond Baum Palme Pizza Fisch Katze Sonne Brille Schuh Rakete Haus Auto Schiff Blume Schneemann Elefant Krone Stern Regenbogen Eis Fahrrad Ball Apfel Kerze Frosch Hut Wolke Herz Uhr Berg Kamera Wurm Regenschirm Zelt Schlüssel Pilz".split(" ");
const pi=Math.PI,rand=n=>Math.random()*n,dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const punkt=(x,y)=>({x,y}),zufall=()=>punkt(25+rand(310),40+rand(370));
const begrenze=(v,min,max)=>Math.min(max,Math.max(min,v));
function schritt(p,z,s){
 const d=dist(p,z)||1,f=Math.min(s/d,1);
 p.x+=(z.x-p.x)*f;p.y+=(z.y-p.y)*f;
}
const loch=[punkt(180,47),punkt(56,60),punkt(295,55)];
const banden=[[[16,224,212,18]],[[104,128,240,17],[16,288,218,17]],[[16,157,188,18],[160,302,184,18]]];
const mitte=punkt(180,222);
function kreis(i,n,r=137){const a=i*2*pi/n;return punkt(180+r*Math.sin(a),220+r*Math.cos(a))}
function modell(key,n){
 const z={t:0,rest:75,stufe:0,teile:[],kugeln:[],punkte:0,feuer:60,holz:0,essen:16,haus:2,volk:6,
  leute:Array.from({length:n},(_,i)=>({...kreis(i,n),ziel:null,wert:0,ladung:false,zeit:0,schutz:0,leben:4,vx:0,vy:0}))};
 if(key==="minigolf")golfstart(z);
 if(key==="wildnis")z.teile=Array.from({length:12},(_,i)=>kreis(i,12,147));
 if(key==="tempel")platten(z,z.leute.map((_,i)=>i));
 if(key==="zusammen")z.leute.forEach((p,i)=>{for(let j=0;j<4;j++)z.teile.push({...zufall(),i})});
 if(key==="kritzelblitz"){z.linien=[];z.runde=0;zeichnung(z,z.leute.map((_,i)=>i))}
 if(key==="park"||key==="flug")z.leute.forEach((p,i)=>Object.assign(p,{x:36+72*(i%5),y:388-Math.floor(i/5)*29}));
 return z;
}
function golfstart(z){
 z.leute.forEach((p,i)=>Object.assign(p,{x:180+(i-(z.leute.length-1)/2)*17,y:400,vx:0,vy:0,drin:false,schlag:0}));
}
function platten(z,ids){z.teile=ids.map((_,i)=>kreis(i+.33+z.stufe*.21,ids.length,105+rand(43)));z.halt=0}
function zeichnung(z,ids){
 z.von=0;z.maler=ids[z.runde%ids.length];z.rest=28;z.linien=[];
 z.wahl=[];while(z.wahl.length<6){const wort=woerter[Math.floor(rand(woerter.length))];if(!z.wahl.includes(wort))z.wahl.push(wort)}
 z.loesung=Math.floor(rand(6));z.leute.forEach(p=>{p.richtig=false;p.zeit=0});
}
function befehl(z,key,i,a){
 if(z.ende||!Array.isArray(a)||a.length!==3||!a.every(Number.isFinite))return;
 const p=z.leute[i],[x,y,k]=a;
 if(x<0||x>360||y<0||y>440||!Number.isInteger(k))return;
 if(key==="kritzelblitz"){
  if(i===z.maler){
   if(k===-2){z.linien=[];z.von=0}
   else if(k>=0&&k<8&&z.linien.length<800)z.linien.push([Math.round(x),Math.round(y),k]);
  }else if(!p.richtig&&p.zeit<=0&&k>=0&&k<6){
   if(k===z.loesung){p.wert+=Math.ceil(z.rest)+10;p.richtig=true;z.leute[z.maler].wert+=10}
   else p.zeit=2;
  }
  return;
 }
 if(key==="menschheit"){
  if(p.zeit>0)return;
  if(k===0)z.holz+=2;
  else if(k===1)z.essen+=3;
  else if(k===2&&z.holz>=6&&z.haus<8){z.holz-=6;z.haus++}
  else if(k===3&&z.essen>=4&&z.volk<z.haus*3){z.essen-=4;z.volk++}
  else return;
  p.wert++;p.zeit=.85;return;
 }
 if(key==="minigolf"){
  if(p.drin||Math.hypot(p.vx,p.vy)>0||p.schlag>=10)return;
  const f=Math.min(2.8,550/(dist(p,{x,y})||1));
  p.vx=(x-p.x)*f;p.vy=(y-p.y)*f;p.schlag++;return;
 }
 if(key==="park"){p.ziel=punkt(36+72*Math.min(4,Math.floor(x/72)),p.y);return}
 p.ziel=punkt(begrenze(x,13,347),key==="flug"?p.y:begrenze(y,18,421));
}
function golf(z,ids,dt){
 for(const i of ids){
  const p=z.leute[i];
  if(p.drin)continue;
  const alt={...p};
  p.x+=dt*p.vx;p.y+=dt*p.vy;
  for(const [x,y,b,h] of banden[z.stufe]){
   if(p.x>x-7&&p.x<x+b+7&&p.y>y-7&&p.y<y+h+7){
    if(alt.x<=x-7||alt.x>=x+b+7){p.vx*=-.8;p.x=alt.x}
    else{p.vy*=-.8;p.y=alt.y}
   }
  }
  if(p.x<15||p.x>345){p.vx*=-.8;p.x=begrenze(p.x,15,345)}
  if(p.y<15||p.y>425){p.vy*=-.8;p.y=begrenze(p.y,15,425)}
  p.vx*=.97;p.vy*=.97;
  if(Math.hypot(p.vx,p.vy)<9)p.vx=p.vy=0;
  if(dist(p,loch[z.stufe])<14){p.drin=true;p.wert+=11-p.schlag}
 }
 if(ids.every(i=>{const p=z.leute[i];return p.drin||p.schlag===10&&!p.vx&&!p.vy})){
  if(z.stufe===2)z.ende="Drei Bahnen geschafft";
  else{z.stufe++;golfstart(z)}
 }
}
function gegner(z,key,ids,dt){
 const pvp=key==="orbital",nah=key==="dungeon";
 if(!pvp&&z.teile.length<20&&z.t%Math.max(7,Math.floor((nah?65:39)/ids.length))===1){
  const e=kreis(rand(1),1,201);e.x=begrenze(e.x,7,353);z.teile.push(e);
 }
 for(const e of z.teile){
  const p=ids.map(i=>z.leute[i]).sort((a,b)=>dist(e,a)-dist(e,b))[0];
  schritt(e,p,(nah?25:38+z.t/125)*dt);
  if(dist(p,e)<17&&p.schutz<=0){p.leben--;p.schutz=1.4;e.tot=true}
 }
 for(const i of ids){
  const p=z.leute[i];
  const ziele=pvp?ids.filter(j=>j!==i).map(j=>z.leute[j]):z.teile.filter(e=>!e.tot);
  const e=ziele.sort((a,b)=>dist(p,a)-dist(p,b))[0];
  if(!e||p.zeit>0||dist(p,e)>(nah?49:pvp?295:155))continue;
  if(nah){e.tot=true;p.wert++;z.punkte++;p.zeit=.42}
  else{
   const d=dist(p,e)||1;
   z.kugeln.push({x:p.x,y:p.y,vx:(e.x-p.x)*218/d,vy:(e.y-p.y)*218/d,i});
   p.zeit=pvp?.64:.48;
  }
 }
 z.kugeln=z.kugeln.filter(k=>{
  k.x+=k.vx*dt;k.y+=k.vy*dt;
  const e=(pvp?ids.filter(i=>i!==k.i).map(i=>z.leute[i]):z.teile).find(e=>!e.tot&&!(e.schutz>0)&&dist(e,k)<14);
  if(e){
   if(pvp){e.schutz=.7;Object.assign(e,zufall(),{ziel:null})}else e.tot=true;
   z.leute[k.i].wert++;z.punkte++;return false;
  }
  return k.x>0&&k.x<360&&k.y>0&&k.y<440;
 });
 z.teile=z.teile.filter(e=>!e.tot);
 if(nah&&z.punkte>=25)z.ende="Katakomben befreit!";
 if(!pvp&&ids.some(i=>z.leute[i].leben<=0))z.ende="Team gefallen";
}
function tick(z,key,ids){
 if(z.ende||!ids.length)return;
 const dt=1/40;z.t++;z.rest-=dt;
 for(const i of ids){
  const p=z.leute[i];p.zeit=Math.max(0,p.zeit-dt);p.schutz=Math.max(0,p.schutz-dt);
  if(p.ziel)schritt(p,p.ziel,(key==="flug"||key==="park"?270:109)*dt);
 }
 if(key==="kritzelblitz"){
  if(z.rest<=0||!ids.includes(z.maler)||ids.every(i=>i===z.maler||z.leute[i].richtig)){
   if(++z.runde>=z.leute.length)z.ende="Alle Zeichnungen fertig";
   else zeichnung(z,ids);
  }
  return;
 }
 if(key==="minigolf")golf(z,ids,dt);
 if(key==="menschheit"){
  if(z.t%200===0)z.essen-=Math.ceil(z.volk/4);
  if(z.volk>=24)z.ende="Euer Dorf blüht!";
  if(z.essen<0)z.ende="Die Vorräte sind leer";
 }
 if(key==="wildnis"){
  z.feuer-=dt*3;
  for(const i of ids){
   const p=z.leute[i];
   if(p.ladung&&dist(p,mitte)<34){p.ladung=false;z.feuer=Math.min(100,z.feuer+10);p.wert++;z.teile.push(kreis(rand(1),1,150))}
   else if(!p.ladung){const j=z.teile.findIndex(e=>dist(e,p)<25);if(j>=0){p.ladung=true;z.teile.splice(j,1)}}
  }
  if(z.feuer<=0)z.ende="Das Feuer ist erloschen";
 }
 if(key==="tempel"){
  if(ids.length!==z.teile.length)platten(z,ids);
  const frei=new Set(ids);
  const alle=z.teile.map(e=>{
   const i=[...frei].sort((a,b)=>dist(e,z.leute[a])-dist(e,z.leute[b])).find(i=>dist(e,z.leute[i])<23);
   e.an=i!==undefined;frei.delete(i);return e.an;
  }).every(Boolean);
  z.halt=alle?z.halt+dt:0;
  if(z.halt>1.25){if(++z.stufe===6)z.ende="Tempel geöffnet!";else platten(z,ids)}
 }
 if(key==="zusammen"){
  z.teile=z.teile.filter(e=>{
   if(!ids.includes(e.i))return false;
   const p=z.leute[e.i];
   if(dist(p,e)<20){p.wert++;return false}
   return true;
  });
  z.feuerstellen=[0,1,2].map(i=>punkt(180+139*Math.sin(z.t/31+i*2),95+i*122));
  for(const i of ids){
   const p=z.leute[i];
   if(!p.schutz&&z.feuerstellen.some(e=>dist(e,p)<20)){Object.assign(p,kreis(i,z.leute.length),{ziel:null,schutz:1.5})}
  }
  if(!z.teile.length)z.ende="Alle Kristalle gefunden!";
 }
 if(key==="park"||key==="flug"){
  if(z.t%22===1)z.teile.push({x:36+72*Math.floor(rand(5)),y:0,stern:rand(1)<.65,getroffen:[]});
  for(const e of z.teile){
   e.y+=(110+z.t/38)*dt;
   for(const i of ids){
    const p=z.leute[i];
    if(!e.getroffen.includes(i)&&dist(p,e)<25){
     e.getroffen.push(i);
     if(e.stern){p.wert++;z.punkte++}
     else{p.wert=Math.max(0,p.wert-2);p.schutz=.5}
    }
   }
  }
  z.teile=z.teile.filter(e=>e.y<465);
  if(key==="flug"&&z.punkte>=35)z.ende="35 Sterne gesammelt!";
 }
 if(["dungeon","survivor","orbital"].includes(key))gegner(z,key,ids,dt);
 if(z.rest<=0)z.ende=key==="wildnis"?"Das Feuer brennt!":key==="survivor"?"Ihr habt überlebt!":"Zeit vorbei";
}

const tinte=["#1c2549","#dc3954","#026fc7","#009969"];
function zeichnen(c,key,z,ids,ich){
 const [, ,oben,unten]=themen[key];
 const g=c.createLinearGradient(0,0,120,440);g.addColorStop(0,oben);g.addColorStop(1,unten);
 function box(x,y,b,h,f,r=0){c.fillStyle=f;c.beginPath();c.roundRect(x,y,b,h,r);c.fill()}
 function kreis(x,y,r,f){c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,pi*2);c.fill()}
 function schrift(t,x,y,g=16,f="#fff"){c.fillStyle=f;c.textAlign="center";c.textBaseline="middle";c.font="800 "+g+"px system-ui";c.fillText(t,x,y,348)}
 function strich(x,y,u,v,f,b=2){c.strokeStyle=f;c.lineWidth=b;c.lineCap="round";c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke()}
 function baum(x,y){box(x-3,y,6,16,"#874731");for(let j=0;j<3;j++){kreis(x,y-j*8,12-j*2,["#096252","#2f9970","#77d67e"][j])}}
 function stern(x,y,f){
  c.beginPath();
  for(let j=0;j<10;j++){const r=j%2?6:13;c.lineTo(x+r*Math.sin(j*pi/5),y-r*Math.cos(j*pi/5))}
  c.closePath();c.fillStyle=f;c.fill();
 }
 box(0,0,360,440,g);
 if(key==="kritzelblitz"){
  for(let x=10;x<360;x+=18)for(let y=10;y<440;y+=18)kreis(x,y,1,"#899abf44");
  let alt;
  for(const [x,y,k] of z.linien){
   const [u,v]=k>=4||!alt?[x,y]:alt;
   strich(u,v,x,y,tinte[k%4],5);alt=[x,y];
  }
  return;
 }
 const golf=key==="minigolf",flug=key==="flug",park=key==="park",dorf=key==="menschheit";
 if(golf||dorf||key==="wildnis"){
  for(let i=0;i<110;i++)kreis(i*137%360,i*277%440,1+i%3,"#b2f6a81a");
  for(let i=0;i<12;i++){baum(i%2*348+6,i*37+13)}
 }else if(["tempel","zusammen","dungeon"].includes(key)){
  for(let x=0;x<360;x+=40)for(let y=0;y<440;y+=40)box(x+1,y+1,38,38,"#ffffff09",6);
  for(let j=0;j<8;j++){
   const x=j%2*337+11,y=40+Math.floor(j/2)*115;
   box(x-7,y-19,14,40,"#482b52",5);box(x-10,y-10,20,7,"#dc9555",3);kreis(x,y-18,9,"#ff6349");kreis(x,y-20,5,"#ffdf63");
  }
 }else{
  for(let i=0;i<100;i++)kreis(i*137%360,(i*227+z.t*(i%4+1)*.25)%440,i%3*.7,"#dbf5ff99");
  if(park||flug){
   for(let i=1;i<5;i++)for(let y=z.t*4%32-32;y<440;y+=32)box(72*i-2,y,4,park?25:12,"#b0d8ff55",2);
  }else{kreis(263,95,53,"#c9b3ff15");kreis(270,91,48,"#ecaaff17")}
 }
 if(dorf){
  for(let i=0;i<z.haus;i++){
   const x=59+i%3*118,y=90+Math.floor(i/3)*104;
   box(x-28,y-18,56,39,"#ffe1ac",4);box(x-7,y,14,21,"#885351",2);
   for(const a of [-16,16])box(x+a-5,y-9,10,12,"#558bab",2);
   c.fillStyle="#fa8653";c.beginPath();c.moveTo(x-36,y-14);c.lineTo(x,y-45);c.lineTo(x+36,y-14);c.fill();
   for(let j=0;j<3&&i*3+j<z.volk;j++)kreis(x+j*16-16,y+32,6,farben[(i*3+j)%12]);
  }
  schrift("Holz "+z.holz+"   ·   Essen "+z.essen,180,365,19);
  schrift(z.volk+" / 24 Menschen   ·   "+z.haus*3+" Plätze",180,400);
  return;
 }
 if(golf){
  const h=loch[z.stufe];
  for(let j=0;j<11;j++)box(9,j*40,342,20,"#ffffff09");
  for(const b of banden[z.stufe]){box(...b,"#85472a",6);box(b[0],b[1],b[2],10,"#ffd97f",5)}
  kreis(h.x,h.y,15,"#b0de9a");kreis(h.x,h.y,12,"#102530");box(h.x-1,h.y-32,3,31,"white");box(h.x+1,h.y-32,24,14,"#ff5757",3);
  schrift(z.stufe+1,h.x+12,h.y-25,11);
 }
 if(key==="wildnis"){
  kreis(180,222,41,"#ffc44933");kreis(180,222,26,"#67372d");
  schrift("🔥",180,216,36);box(140,254,80,7,"#102237",4);box(140,254,z.feuer*.8,7,"#ffc747",4);
 }
 for(const e of z.teile){
  const {x,y}=e;
  if(key==="wildnis") {strich(x-10,y+6,x+10,y-6,"#e29545",12);kreis(x-10,y+6,5,"#ffe79e")}
  else if(key==="tempel"){kreis(x,y,24,e.an?"#77ffbc":"#ffbc42");kreis(x,y,18,"#584468");stern(x,y,e.an?"#77ffbc":"#ffdb69")}
  else if(key==="zusammen"){stern(x,y,farben[e.i]);schrift(e.i+1,x,y,10,"#132345")}
  else if(flug||park){if(e.stern)stern(x,y,"#ffdf64");else{box(x-23,y-7,46,14,"#ff525c",5);schrift("×",x,y,17)}}
  else {kreis(x,y,12,"#fe527f");box(x-8,y-4,16,8,"#491b3b",4);kreis(x,y,3,"#ffec77")}
 }
 for(const e of z.feuerstellen||[])schrift("🔥",e.x,e.y,22);
 for(const k of z.kugeln)kreis(k.x,k.y,4,farben[k.i]);
 for(const i of [...ids.filter(i=>i!==ich),ich]){
  const p=z.leute[i],{x,y}=p,r=golf?8:12;
  if(p.drin)continue;
  if(i===ich&&p.ziel&&dist(p,p.ziel)>10)strich(x,y,p.ziel.x,p.ziel.y,"#ffffff70");
  if(p.schutz>0)kreis(x,y,21,"#ff8b9c77");
  kreis(x,y+3,r+2,"#07173199");kreis(x,y,r+2,i===ich?"#fff":"#142037");kreis(x,y,r,farben[i]);
  if(park)box(x-12,y+7,24,10,farben[i],4);
  if(flug||key==="orbital"){strich(x-15,y+9,x,y-15,farben[i],5);strich(x+15,y+9,x,y-15,farben[i],5)}
  schrift(i+1,x,y,11,"#092239");
  if(i===ich||p.ladung){box(x-16,y-33,32,16,"#0b1732e0",7);schrift(p.ladung?"Holz":"Du",x,y-25,11)}
  if(["dungeon","survivor"].includes(key)){
   box(x-14,y+14,28,4,"#241a37",2);box(x-14,y+14,Math.max(0,p.leben)*7,4,"#98ffc0",2);
  }
 }
}
export function arena(feld,key,ich,host,aktiv,namen,senden,teilen){
 const ziel=document.createElement("div"),platz=document.createElement("div"),werte=document.createElement("div"),wahl=document.createElement("div");
 ziel.className="ziel";platz.className="platz";werte.className="werte";wahl.className="wahl";
 const canvas=document.createElement("canvas");canvas.width=720;canvas.height=880;
 const c=canvas.getContext("2d");c.scale(2,2);platz.append(canvas);feld.append(werte,platz,ziel,wahl);
 const z=modell(key,namen.length),kritzel=key==="kritzelblitz",dorf=key==="menschheit";
 let stand=z,farbe=0,timer,zuletzt="",signatur="",finger,letzteZeit=0,aktiviert=false;
 function zeigen(){
  const s=stand,p=s.leute[ich],ids=aktiv(),malen=s.maler===ich;
  const liste=ids.map(i=>[i,s.leute[i].wert]).sort((a,b)=>b[1]-a[1]);
  const neu=JSON.stringify(liste);
  if(neu!==zuletzt){
   zuletzt=neu;
   werte.replaceChildren(...liste.map(([i,v])=>{
    const el=document.createElement("span");el.style.setProperty("--farbe",farben[i]);
    el.textContent=(i+1)+" "+(i===ich?"Du":namen[i].slice(0,9))+" · "+v;
    return el;
   }));
  }
  const tipp=kritzel?(malen?"Zeichne "+s.wahl[s.loesung]:p.richtig?"Richtig!":p.zeit>0?"Kurz warten …":namen[s.maler]+" zeichnet · Was ist es?"):
   key==="minigolf"?(p.drin?"Eingelocht!":p.schlag+"/10 · "+themen[key][1]):key==="dungeon"?s.punkte+"/25 · "+themen[key][1]:themen[key][1];
  const sieg=["minigolf","orbital","park","kritzelblitz"].includes(key);
  if(s.ende&&sieg){
   const erste=liste.filter(([,v])=>v===liste[0][1]).map(([i])=>i===ich?"Du":namen[i]);
   ziel.textContent=erste.length===ids.length?"Unentschieden":"Platz 1 · "+erste.join(", ");
  }else ziel.textContent=s.ende||Math.ceil(s.rest)+" s · "+tipp;
  zeichnen(c,key,s,ids,ich);
  const sig=[s.runde,s.ende,p.richtig,p.zeit>0,farbe].join("/");
  if(sig===signatur)return;
  signatur=sig;wahl.replaceChildren();
  function taste(name,k){
   const b=document.createElement("button");b.textContent=name;
   b.onclick=()=>senden([0,0,k]);wahl.append(b);return b;
  }
  if(s.ende){
   if(host)taste("Nochmal",99).className="gold";
   return;
  }
  if(dorf)for(const [i,t] of ["Holz +2","Essen +3","Haus · 6 Holz","Zuzug · 4 Essen"].entries())taste(t,i).disabled=p.zeit>0;
  if(kritzel&&malen){
   tinte.forEach((f,i)=>{
    const b=taste(i===farbe?"✓":"",i);b.style.background=f;b.setAttribute("aria-label",["Blau","Rot","Hellblau","Grün"][i]);
    b.onclick=()=>{farbe=i;zeigen()};
   });
   taste("Löschen",-2);
  }else if(kritzel&&!p.richtig)s.wahl.forEach((w,i)=>taste(w,i).disabled=p.zeit>0);
 }
 function tippen(e){
  const anfang=e.type==="pointerdown";
  if(anfang){finger=e.pointerId;canvas.setPointerCapture(finger)}
  if(e.pointerId!==finger||!aktiviert||stand.ende||dorf||(kritzel&&ich!==stand.maler))return;
  if(!anfang&&(key==="minigolf"||performance.now()-letzteZeit<33))return;
  letzteZeit=performance.now();
  const r=canvas.getBoundingClientRect();
  senden([begrenze((e.clientX-r.left)*360/r.width,0,360),begrenze((e.clientY-r.top)*440/r.height,0,440),kritzel?farbe+(anfang?4:0):0]);
 }
 canvas.onpointerdown=canvas.onpointermove=tippen;
 canvas.onlostpointercapture=()=>finger=null;
 let budget=[];
 return {
  start(){
   aktiviert=true;
   if(!host)return;
   let n=0;
   timer=setInterval(()=>{
    tick(z,key,aktiv());
    if(++n%3)return;
    budget=[];
    // Sende nur die jeweils neuen Linienpunkte mit dem aktuellen Stand.
    const paket={...z};
    if(z.ende && z.gemeldet)return;
    if(z.ende)z.gemeldet=true;
    if(kritzel){
     paket.von=z.von||0;
     paket.linien=z.linien.slice(paket.von);
     z.von=z.linien.length;
     delete paket.loesung;
    }
    if(kritzel){for(const i of aktiv())if(i)teilen(i===z.maler?{...paket,loesung:z.loesung}:paket,i)}
    else teilen(paket);
    zeigen();
   },25);
  },
  eingabe(i,a){
   if(!host||!aktiviert||!Array.isArray(a)||budget[i]>=6)return;
   budget[i]=(budget[i]||0)+1;
   if(i===0&&z.ende&&a[2]===99){
    Object.assign(z,modell(key,namen.length),{ende:null,von:0,gemeldet:false});
    if(kritzel)zeichnung(z,aktiv());
    signatur="";return;
   }
   befehl(z,key,i,a);
  },
  lesen(d){
   if(!d||!Array.isArray(d.leute)||!d.leute[ich])return;
   if(kritzel&&d.von)d.linien=stand.linien.slice(0,d.von).concat(d.linien);
   stand=d;zeigen();
  },
  ende(){clearInterval(timer)}
 };
}
