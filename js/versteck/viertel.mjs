// Je vier Blickrichtungen, sechs Requisiten und ein eigener Grundriss.
// Die Buchstaben a–d werden mit den klassischen Kostümen der Welt besetzt.
const daten=[
  ["POOL BAR|MARINA|SPA|GARTEN","Liege|Eisbecher|Surfbrett|Kühlbox|Kaktus|Wasserspiel","..1.2/.5.a./...b3/.44../d..6c","277dbc 78dcea ffe7aa 227e90 ff7654"],
  ["ATELIER|VOGUE|JUWEL|BÜHNE","Kleid|Hutständer|Parfüm|High Heel|Geschenk|Spiegel",".2..b/.1.34/5...c/.66../a..d2","553c96 e890c2 ffdaca 613282 fa5996"],
  ["GATE 7|CHECK-IN|CARGO|TOWER","Check-in|Rollkoffer|Flugkiste|Radar|Lotsenlicht|Ticketautomat","..a11/3...b/.5.3./.2.3./4.d6c","2676bc 86dafa ffe7b1 235271 f59230"],
  ["ERNTE|BÄCKER|BASAR|BLUMEN","Obstkorb|Brotregal|Marktstand|Waage|Blumenkübel|Honigtopf","..33b/.1.../2..d5/c.a../6.4.1","227fac 82deb9 fff2bc 24674f e95439"],
  ["LOBBY|SALON|BAR|SUITEN","Gepäckwagen|Pendeluhr|Glocke|Kronleuchter|Tresor|Samtstuhl","..25a/.b.../1..c./.6..4/d..3.","100f35 463d87 e58492 351e45 d89b48"],
  ["PIER|ARCADE|KIOSK|STRAND","Eisstand|Spielautomat|Ballons|Rettungsboje|Zielscheibe|Softeis",".3..4/.1.b./a..52/.6.../d.cc3","5456ad f98287 ffe393 195a86 f14652"],
  ["BURGTOR|SCHMIEDE|MÜHLE|FORST","Amboss|Brunnen|Holzstoß|Bienenkorb|Feuerschale|Wegweiser","..14b/.5.../3..d3/.a.6./2.c..","477eb3 f4aa65 fff0bb 486034 d56229"],
  ["POLAR|FUNK|LAGER|EISSEE","Iglu|Eiskristall|Schlitten|Pinguin|Kanister|Heizfass",".2..c/.1.a./3..45/b.6../..d22","112d5a 418ba5 96ffdc 1e5376 f75b32"],
  ["ORBIT|LABOR|ROVER|KRATER","Rover|Satellit|Sauerstoff|Marsstein|Roboter|Solarfeld","..2.3/.1.6./4..ab/.5.../c.4d6","120e39 7c457a ff976b 492652 ff813c"],
  ["FORT|DOCK|WRACK|LAGUNE","Kanone|Steuerrad|Fischkorb|Schädel|Rumflasche|Schatzkarte",".1..2/..b.3/4..5./.a.d./6.c..","166b99 51ccc2 ffe69e 6b3829 f74138"],
  ["BONBON|BACKSTUBE|SODA|KARAMELL","Cupcake|Donut|Torte|Kaugummiautomat|Milchshake|Praline","..31a/.2..4/b..d./.6.5./c...2","7970d2 f298ca ffe8ca 9b417d 38cdca"],
  ["HORT|TEMPEL|QUELLE|RUINEN","Drachenei|Runenstein|Kristall|Zauberbuch|Laterne|Kessel",".3..6/..2.b/1..5./.4..c/a.3d.","130f36 604086 d698bd 342954 83eec4"],
];
export const reise=daten.map(([orte,dinge,feld,farben])=>({
  orte:orte.split("|"), dinge:dinge.split("|"), feld:feld.split("/"),
  farben:farben.split(" ").map(c=>"#"+c),
}));
export function lage(n,x,z,innen,arten) {
  const u=Math.abs(x),v=Math.abs(z);
  if(!u || !v || Math.max(u,v)===innen || u%6===0 || v%6===0 || (u%3===0 && v%3===0)) return;
  const i=Math.floor(u/6),j=Math.floor(v/6);
  const d=(x<0?1:0)+(z<0?2:0);
  let a=u%6-1,b=v%6-1;
  // Bei jedem Wechsel des Hofs drehen sich die Verstecke.
  for(let k=0;k<(i+2*j+d)%4;k++) [a,b]=[4-b,a];
  if(n===0 && x< -3 && x> -6 && z< -3 && z> -6) return -2;
  if(n===6 && u===5 && v===5) return -3;
  if(Math.max(u,v)<2) return;
  const zeichen=reise[n].feld[b][a];
  if(zeichen===".") return;
  if(zeichen>="a") return arten[(zeichen.charCodeAt(0)-97+i+j)%4];
  return -20-((Number(zeichen)-1+i+j)%6);
}

// Flächen mit Decke, Trennwände und freie Türöffnungen.
// Jede Linie läuft auf einer Achse von Anfang bis Ende.
export function architektur(n,r) {
  const dach=[],wand=new Map(),tuer=new Set();
  function linie(quer,k,von,bis,...offen){
    for(let i=von;i<=bis;i++){
      const x=quer?i:k,z=quer?k:i,id=x+","+z;
      if((Math.abs(x)===7 && z===0) || offen.includes(i) || (!(x%3)&&!(z%3))) {
        tuer.add(id); wand.delete(id);
      } else if(!tuer.has(id)) wand.set(id,quer?-17:-18);
    }
  }
  const h=(...a)=>linie(true,...a),v=(...a)=>linie(false,...a);
  function raum(x,z,X,Z){
    dach.push([x,z,X,Z]);
    const a=Math.floor((x+X)/2),b=Math.floor((z+Z)/2);
    if(z>-r) h(z,x,X,a);
    if(Z<r) h(Z,x,X,a);
    if(x>-r) v(x,z,Z,b);
    if(X<r) v(X,z,Z,b);
  }
  switch(n){
    case 0: // Gartenhof zwischen zwei Flügeln
      raum(-r,-r,r,-3);raum(4,-3,r,r);v(-2,-r,-3,-7);h(4,4,r,7);break;
    case 1: // Galerie mit versetzten Ausstellungswänden
      raum(-r,-r,r,r);
      for(let i=-r+4;i<r-2;i+=5) {
        if(Math.abs(i)<2)continue;
        v(i,-r,r,i<0?-4:4,i<0?7:-7,0);
      }
      h(-4,-3,3,-1);h(6,-4,4,2);break;
    case 2:
      raum(-r,-2,r,r);v(-5,-2,r,2,8);v(7,-2,r,4,9);h(6,-5,7,0,4);break;
    case 3:
      raum(-r,-r,-2,5);raum(3,-6,r,r);h(-2,-r,-2,-5);v(7,-6,r,-2,4);break;
    case 4: // Große Lobby und Suiten beiderseits des Flurs
      raum(-r,-r,r,r);
      for(const k of [-4,4]) {
        v(k,-r,r,-8,-2,2,8);
        for(const i of [-5,0,5]) h(i,k<0?-r:k,k<0?k:r,k*2);
      }
      h(-5,-4,4,0);h(5,-4,4,-2,2);break;
    case 5:
      raum(-r,-8,-3,-2);raum(2,3,r,r);v(4,-r,0,-4);h(5,-r,-3,-6);break;
    case 6:
      raum(-5,-r,5,-4);raum(-r,2,-4,r);h(3,1,r,5);v(8,-r,3,-5,0);break;
    case 7:
      raum(-r,-r,-3,-3);raum(3,3,r,r);v(2,-r,-3,-7);h(-3,2,r,6);v(-5,2,r,6);h(2,-5,0,-2);break;
    case 8: // Kreuzförmige Station mit Luftschleusen
      raum(-r,-3,r,3);raum(-3,-r,3,-3);raum(-3,3,3,r);
      v(-7,-3,3,1);v(7,-3,3,-1);h(-7,-3,3,0);h(7,-3,3,0);break;
    case 9:
      raum(-r,-r,-2,r);h(-4,-r,-2,-6);h(4,-r,-2,-8);v(4,-r,3,-4);h(3,4,r,8);break;
    case 10:
      raum(-r,-r,r,r);
      for(const k of [-8,-4,4,8])h(k,-r,r,k%8?-6:6,k%8?3:-3,k%8?9:-9);
      v(4,-4,4,1);v(-4,-4,4,-1);break;
    case 11:
      raum(-5,-5,5,5);v(-8,-r,4,-6,2);v(8,-4,r,-2,6);h(8,-r,2,-6);h(-8,-2,r,6);break;
  }
  return {dach,wand,tuer};
}

// Spieler und Computergegner verwenden die gleiche Farbvariante wie das Vorbild.
export function kostuem({x,z,typ}){
  const id=-20-typ;
  if(id>=6)return 200+3*id;
  return 200+3*id+(Math.abs(x*7+z*5)+id)%3;
}
