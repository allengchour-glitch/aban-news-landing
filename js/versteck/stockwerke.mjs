import {treppenhaus,geländer,lauf} from "./etagen.mjs?v=14";
import {platzplan,einrichten} from "./plaetze.mjs?v=20";
import {bereiche,zimmer} from "./hotel.mjs?v=20";

// Grundriss je Flügel im Uhrzeigersinn ab Nordwest, Material, Boden, Wand,
// Akzent, Etagenname und die vier Wegweiser Nord, West, Süd, Ost.
const plaene=[
[
"LGHP mosaik 68cabe 167d86 ffc659 Poolhof|Poolbar|Marina|Spa|Garten",
"TPSB holz cc9464 f8e1b4 008f97 Sonnendeck|Panorama|Frühstück|Dachgarten|Solarium",
"UFKD wasser 225271 193856 60ffdc Meeresaquarium|Korallen|Filterraum|Lagune|Tauchstation"],
[
"FPKL stein b48cb9 704578 f7abde Laufsteg|Atelier|Vogue|Juwel|Bühne",
"RGLS stoff e5ae9e 802842 ffd989 Opernloge|Vorhang|Kostüme|Maske|Balkon",
"DCUU raster 364667 293152 a9a6ff Kunstdepot|Tresor|Rahmen|Restaurierung|Archiv"],
[
"HHFB raster 859eab 255575 ffb633 Abflug|Gate 7|Check-In|Cargo|Tower",
"PKTG kreis 517890 163d62 63f4ff Tower|Radar|Funk|Cockpit|Wetter",
"SSFD streifen 464e55 302f39 ff9330 Gepäckband|Sortierung|Sperrgepäck|Fracht|Werkstatt"],
[
"SSGH mosaik d6ba87 287855 f15332 Markthalle|Ernte|Bäcker|Basar|Blumen",
"GBBT erde 689256 205641 e1ff81 Gewächshaus|Tomaten|Kräuter|Gießraum|Orangen",
"CLFS eis 93c6cf 38628c c5fff9 Kühlhaus|Eisfach|Gemüse|Milchküche|Versand"],
null,
[
"BPPT holz b67852 236879 ff5463 Seebrücke|Pier|Arcade|Kiosk|Strand",
"KRTF kreis 803991 381658 5affdb Spielpalast|Jackpot|Arcade|Riesenrad|Tickets",
"LGDU wasser 22435b 174f5c fcbe52 Unter dem Pier|Muscheln|Pumpen|Boote|Treibgut"],
[
"URDG stein 927457 624234 e89a3b Burghof|Burgtor|Schmiede|Mühle|Forst",
"TLLT holz 95543a 531e26 ffdc82 Rittersaal|Thron|Wappen|Tafel|Zinnen",
"FKUC lava 49373a 322033 ff7029 Feuermine|Stollen|Kohle|Schmelze|Erz"],
[
"CGTL eis a5d6eb 297092 ffa63c Polarbasis|Polar|Funk|Lager|Eissee",
"PBKR raster b7cad9 253051 b8ffb5 Sternwarte|Teleskop|Messfeld|Nordlicht|Wind",
"DGPG kristall 47669e 283971 63efff Gletscherhöhle|Eiszapfen|Kristalle|Spalte|Quelle"],
[
"KRFC erde bc6950 5b3039 6de9e8 Landestation|Orbit|Labor|Rover|Krater",
"FGTB mosaik 417c72 22425d 9eff77 Biosphäre|Saatgut|Algen|Hydrokultur|Sauerstoff",
"UUDS kreis 302952 1b203e fe5a93 Reaktorkern|Turbinen|Kühlung|Schleuse|Generator"],
[
"PLGB holz b77b49 683124 ffd66e Hauptdeck|Fort|Dock|Wrack|Lagune",
"TBUR stoff 975338 402942 fdbd5b Kapitänsquartier|Karten|Fernrohr|Kajüte|Ruder",
"SUSD streifen 583c33 382637 5de3ca Frachtraum|Beute|Pulver|Proviant|Anker"],
[
"GBHR mosaik f3b8a1 ba4072 ffffac Konditorei|Bonbon|Backstube|Soda|Karamell",
"TKBP kreis af81d2 784998 8fffee Wolkenbar|Zuckerwolken|Limonade|Windspiel|Konfekt",
"HSCF raster 895139 502632 ffbe62 Schokofabrik|Kakao|Mühle|Guss|Verpackung"],
[
"DPRB erde 537867 405163 ffcd55 Tempelgarten|Hort|Tempel|Quelle|Ruinen",
"RKTT kristall 65569b 371d62 9bfafa Himmelsaltar|Orakel|Runen|Mondtor|Sternenpfad",
"LCGD lava 54354b 291d31 ff8844 Drachenhöhle|Gelege|Glut|Schuppen|Gold"],
[
"HDDL streifen 718a98 234160 ff9b29 Containerkai|Kran|Fracht|Silos|Turm",
"BRFT holz 986854 203b5a ffe6a4 Leuchtturm|Laterne|Seekarten|Aussicht|Signal",
"CFHS wasser 28516a 243344 75eee8 Trockendock|Schleuse|Propeller|Werft|Ballast"]
].map(l=>l?.map(s=>{
  const [plan,muster,b,w,a,...rest]=s.split(" "),[name,...orte]=rest.join(" ").split("|");
  return {plan,muster,boden:parseInt(b,16),wand:parseInt(w,16),akzent:parseInt(a,16),name,orte};
}));
export const stock=(n,og)=>n===4?{name:["Rezeption","Suiten","Keller"][og],orte:bereiche[og]}:plaene[n][og];
export function liftort(n){
  const seite=[1,0,3,2,0,1,2,0,3,1,2,3,0][n];
  return {x:[0,-5,0,5][seite],z:[-5,0,5,0][seite],quer:seite%2===0};
}
export function raum(n,p){
  if(n===4)return zimmer(p);
  const {x,z,og}=p,f=stock(n,og);
  const lift=liftort(n);
  if(Math.hypot(x-lift.x,z-lift.z)<1.5)return "Lift";
  return Math.max(Math.abs(x),Math.abs(z))<=4?f.name:f.orte[Math.abs(x)>Math.abs(z)?x<0?1:3:z<0?0:2];
}

// In Vierteln stehen verschiedene Bautypen. Die Maße wachsen mit der Karte.
// Jede Linie wird nur gebaut, wenn alle begehbaren Zellen erreichbar bleiben.
const bau={
  L:[[2,3,2,8],[2,8,7,8]],G:[[2,8,4,8],[6,8,8,8],[8,4,8,8]],
  H:[[2,4,8,4],[2,8,5,8],[7,8,8,8]],P:[[3,3,3,3],[8,3,8,3],[3,8,3,8],[8,8,8,8]],
  T:[[2,7,8,7],[5,3,5,7]],S:[[3,3,3,8],[7,2,7,7]],
  B:[[2,8,4,8],[6,2,8,2],[7,5,7,6]],U:[[2,4,2,8],[2,8,8,8],[8,4,8,8]],
  F:[[3,2,3,8],[3,2,8,2],[3,5,6,5]],K:[[2,5,4,5],[6,5,8,5],[5,2,5,4],[5,6,5,8]],
  D:[[2,4,4,4],[4,5,4,6],[6,7,6,8],[7,8,8,8]],R:[[2,3,4,3],[5,4,5,5],[6,6,8,6],[2,8,4,8]],
  C:[[2,2,8,2],[8,2,8,7],[2,7,8,7]]
};
const cache=[];
export function grundriss(n,r,og,nr,arten){
  const id=n+"/"+r+"/"+nr;
  if(cache[og]?.id===id)return cache[og].teile.map(t=>({...t}));
  const teile=[],breite=2*r+1,nummer=(x,z)=>x+r+(z+r)*breite;
  const belegt=new Uint8Array(breite*breite),schritt=[1,-1,breite,-breite];
  const stapel=new Int32Array(belegt.length),gesehen=new Int32Array(belegt.length);
  let frei=belegt.length,marke=0;
  function verbunden(){
    const start=nummer(0,0);
    stapel[0]=start;gesehen[start]=++marke;
    let ende=1;
    for(let i=0;i<ende;i++)for(const d of schritt){
      const j=stapel[i]+d;
      if(!belegt[j]&&gesehen[j]!==marke){gesehen[j]=marke;stapel[ende++]=j}
    }
    return ende===frei;
  }
  const setze=(x,z,typ,winkel)=>{
    const i=nummer(x,z);
    if(belegt[i])return;
    belegt[i]=1;frei--;teile.push({x,z,typ,winkel});
  };
  for(let i=-r;i<=r;i++)for(const d of [-r,r]){setze(d,i,-1);setze(i,d,-1)}
  for(let x=-8;x<=8;x++)for(let z=-5;z<=5;z++){
    if(lauf(x,z)){
      if(og===2)setze(x,z,-17);
      else{belegt[nummer(x,z)]=1;frei--;}
    }else if(og!==2&&geländer(x,z))setze(x,z,-19);
  }
  const ausgaenge=i=>schritt.filter(d=>!belegt[i+d]).length;
  function stelle(x,z,typ,winkel,feste=false){
    const i=nummer(x,z);
    if(Math.abs(x)>=r||Math.abs(z)>=r||Math.min(Math.abs(x),Math.abs(z))<2||
      belegt[i]||treppenhaus(x,z)||Math.abs(z)===6&&Math.abs(x)<=8||
      (Math.abs(x)===6&&Math.abs(z)>=6))return false;
    if(!feste&&schritt.some(d=>!belegt[i+d]&&ausgaenge(i+d)<=2))return false;
    setze(x,z,typ,winkel);
    if(verbunden())return true;
    teile.pop();belegt[i]=0;frei++;
    return false;
  }
  const lift=liftort(n);
  for(const d of [-1,1])stelle(lift.x+(lift.quer?2*d:0),lift.z+(lift.quer?0:2*d),lift.quer?-17:-18,0,true);
  const figur=-34-og;
  if(!og){
    for(const [ort,t] of platzplan(n)){
      const [x,z]=ort.split(",").map(Number);
      stelle(x,z,t.typ,t.winkel,true);
    }
    for(const [x,z] of [[-2,-2],[2,-2],[-3,-2],[3,-2],[-2,-4],[3,-4],[-3,3],[2,4]]){
      if(stelle(x,z,figur,x>0?-15:15))break;
    }
  }else{
    // Die zwei neuen Leitobjekte rahmen den Weg zum Lift ein.
    const links=n===12?-7:-20-(n+og)%6,rechts=n===12?-11:-20-(n+og+3)%6;
    const formen=[
      [[-3,-3],[-2,-2],[2,-4],[3,-3],[-2,4],[3,2]],
      [[-2,-4],[-3,-4],[3,-2],[3,-3],[-3,2],[2,4]],
      [[-3,-2],[-3,-3],[2,-2],[2,-3],[-4,3],[3,3]],
      [[-2,-3],[-3,-3],[3,-4],[2,-4],[-2,2],[2,3]]
    ][(n+og)%4];
    formen.forEach(([x,z],i)=>stelle(x,z,[figur,links,figur,rechts,links,rechts][i],i%2?0:x<0?18:-18,true));
  }
  const signatur=stock(n,og).plan;
  for(let q=0;q<4;q++){
    const sx=q===0||q===3?-1:1,sz=q<2?-1:1;
    for(const [x,z,X,Z] of bau[signatur[q]]){
      const skal=i=>2+Math.round((i-2)*(r-4)/6);
      const a=skal(x),b=skal(z),u=skal(X),v=skal(Z);
      for(let j=0;j<=u-a+v-b;j++){
        const h=x!==X,i=sx*(a+(h?j:0)),k=sz*(b+(h?0:j));
        if(Math.abs(i)<=4&&Math.abs(k)<=5||j===3||j===4)continue;
        stelle(i,k,h?-17:-18,0);
      }
    }
  }
  let seed=(nr||1)+n*113+og*277;
  const los=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  const ziele=[];
  for(let x=1-r;x<r;x++)for(let z=1-r;z<r;z++){
    const i=nummer(x,z);
    if(belegt[i]||Math.abs(x)<=4&&Math.abs(z)<=5||!(x%3)&&!(z%3))continue;
    ziele.push({x,z,wert:los()+.48*(ausgaenge(i)===4)});
  }
  ziele.sort((a,b)=>a.wert-b.wert);
  const lokal=n===12?[-4,-5,-6,-7,-8,-9,-10,-11,-12,-13,-14,-15,-16]:[-20,-21,-22,-23,-24,-25];
  const pflicht=[figur,figur,...arten,-31,-31,-32,-33,-26,-27,-28,...lokal];
  const inventar=[...lokal,...arten,...arten,-26,-27,-28,-31,-32,-33,figur,figur,figur];
  let i=0;
  for(const {x,z} of ziele){
    if(i>=Math.round(r*r*.42))break;
    const typ=pflicht[i]??inventar[Math.floor(los()*inventar.length)];
    if(stelle(x,z,typ,undefined))i++;
  }
  einrichten(n,teile);
  cache[og]={id,teile:teile.map(t=>({...t}))};
  return teile;
}
